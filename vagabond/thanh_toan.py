"""Yeu cau thanh toan: sales chot duoc don roi moi gui link cho khach.

Anh Viet 07/08/2026 bac phuong an bat khach chuyen khoan ngay khi dat: phi
giao nhieu khi chi la so uoc luong, chua ke phu thu hang de vo; khach xa qua
15km thi khong giao duoc. Khach chuyen tien xong ma khong giao duoc thi phai
hoan tien, mat thoi gio hon.

Luong dung la:
  khach dat -> sales xem co giao duoc khong -> BAM MOT NUT
  -> he thong gui tin Zalo ZNS kem link trang QR -> khach quet, chuyen khoan

MA QR LAY TU PANCAKE, KHONG TU SINH. Ly do do that ngay 07/08: MB cap cho
moi don MOT SO TAI KHOAN AO khac nhau (don 91429 ra VQRQALAFY2856, don 91432
ra VQRQALAFZ3966). Chinh nho vay MB bao co la Pancake tu khop dung don nao da
tra. Tu sinh QR vao tai khoan that thi mat het phan doi soat tu dong do.

Endpoint Pancake dung (khong co trong tai lieu, do lai tu giao dien POS):
  POST {PANCAKE}/shops/{shop}/orders/payment_qr?api_key=...
  {"provider":"mbbank","display_id":91429,"account_id":1290000210,"bin":"970422"}
  -> {"success":true,"account_number":"VQRQALAGD7534","qr_text":"0002010102123857..."}

qr_text la chuoi EMVCo chuan VietQR, trong do co san so tien va noi dung
chuyen khoan do Pancake quyet dinh.

Luu y: MOI LAN goi la Pancake cap mot so tai khoan ao MOI. Nen chi goi mot
lan cho moi don, cat lai, so tien doi moi goi lai.
"""

import json
import re

import frappe
from frappe.utils import now_datetime

try:
	import requests
except ImportError:  # máy CI không có requests (ca kiểm v787 nạp mô đun này)
	requests = None

from vagabond import cua_don, gia_pancake, link_ngan, whatsapp, zalo
try:
	from frappe.rate_limiter import rate_limit
except ImportError:  # Frappe giả của bộ kiểm tầng khung
	def rate_limit(**_kw):
		return lambda f: f

from vagabond.lib import PANCAKE, TIMEOUT, cfg, key, sdt84 as lib_sdt84



def _so(s):
	return "".join(ch for ch in str(s or "") if ch.isdigit())


# Chuan hoa so dien thoai nay o vagabond/lib.py, dung chung ca he
# (anh Viet 12/08/2026). Zalo ZNS doi dang 84xxxxxxxxx nen dung sdt84.
_sdt84 = lib_sdt84


def _vnd(n):
	return "{:,.0f}".format(int(n or 0)).replace(",", ".")


def _tlv(chuoi):
	"""Tach chuoi EMVCo thanh tu dien tag -> gia tri."""
	ra, i = {}, 0
	x = str(chuoi or "")
	while i + 4 <= len(x):
		tag = x[i : i + 2]
		try:
			dai = int(x[i + 2 : i + 4])
		except ValueError:
			break
		ra[tag] = x[i + 4 : i + 4 + dai]
		i += 4 + dai
	return ra


def _doc_qr(qr_text):
	"""Boc so tien, noi dung, ma BIN va so tai khoan ao ra khoi chuoi VietQR."""
	g = _tlv(qr_text)
	t38 = _tlv(g.get("38", ""))
	t62 = _tlv(g.get("62", ""))
	# Tag 38 truong 01 la "0006<BIN>0113<so tai khoan>", lai la TLV long nhau.
	nh = _tlv(t38.get("01", ""))
	try:
		tien = int(g.get("54") or 0)
	except ValueError:
		tien = 0
	return {
		"bin": nh.get("00", ""),
		"stk": nh.get("01", ""),
		"so_tien": tien,
		"noi_dung": t62.get("08", ""),
	}


def _don_pancake(c, k, ma_don):
	r = cua_don.qua(requests).get(
		"%s/shops/%s/orders" % (PANCAKE, c.pancake_shop_id),
		params={"api_key": k, "search": str(ma_don), "page_size": 5, "page_number": 1},
		timeout=TIMEOUT,
	)
	for o in (r.json() or {}).get("data") or []:
		if str(o.get("id")) == str(ma_don) or str(o.get("system_id")) == str(ma_don):
			return o
	return None


def _minh_tinh(o):
	"""So tien minh tu tinh, chi de doi chieu voi so Pancake dua ra.

	Phan biet hai truong de khong tinh nham:
	  shipping_fee  tien tiem THU cua khach
	  partner_fee   tien tiem TRA cho ben giao (chi phi cua tiem)
	Chi shipping_fee moi duoc cong vao so khach phai tra. Don len truoc
	07/08/2026 chua co shipping_fee nhung van thu phi giao, nen lay tam
	partner_fee - tru khi don duoc danh dau mien phi giao.
	"""
	if o.get("so_don_erp"):
		phi = int(o.get("shipping_fee") or 0)
		return int(o["con_thu"]), int(o["total_price_after_sub_discount"]) - phi, phi, int(o["prepaid"])
	tong = int(o.get("total_price") or 0)
	phi = int(gia_pancake.phi_thu_khach(o))
	if not phi and not o.get("is_free_shipping"):
		phi = int(o.get("partner_fee") or 0)
	da = int(o.get("prepaid") or 0)
	return max(0, tong + phi - da), tong, phi, da


def _xin_qr(c, k, ma_don):
	"""Xin Pancake cap ma QR cho mot don. Tra (du_lieu, loi)."""
	tk = str(c.get("pancake_qr_account_id") or "").strip()
	if not tk:
		return None, "Chưa điền Account ID tài khoản nhận tiền của Pancake trong Vagabond Settings"
	than = {
		"provider": (c.get("pancake_qr_provider") or "mbbank").strip(),
		"display_id": int(_so(ma_don) or 0),
		"account_id": int(tk),
		"bin": (c.get("ngan_hang_bin") or "970422").strip(),
	}
	try:
		r = requests.post(
			"%s/shops/%s/orders/payment_qr" % (PANCAKE, c.pancake_shop_id),
			params={"api_key": k},
			json=than,
			timeout=TIMEOUT,
		)
		j = r.json() if r.content else {}
	except Exception:
		frappe.log_error(title="Vagabond: xin QR Pancake loi mang", message=frappe.get_traceback())
		return None, "Không gọi được Pancake"
	if not j.get("success") or not j.get("qr_text"):
		frappe.log_error(title="Vagabond: Pancake khong cap QR", message=json.dumps(j)[:1000])
		return None, j.get("message") or "Pancake không cấp được mã QR"
	return j, ""


def _qr_erp(ma_don, tien):
	"""v965: mã QR của đơn ERP vào tài khoản nhận tiền của tiệm, nội dung là mã đơn. Trả như _xin_qr."""
	from vagabond import qr_chuyen_khoan, tai_khoan, tk_rieng

	if tien <= 0:
		return None, "Đơn %s đã trả đủ, không cần mã QR." % ma_don
	tk = tk_rieng.ap(tai_khoan.tk_cho("Pancake") or {}, ma_don, cap_moi=True)
	try:
		chuoi = qr_chuyen_khoan.ma_qr(tk, tien, ma_don)
	except ValueError as e:
		return None, "Chưa dựng được mã QR: %s" % e
	return {"qr_text": chuoi, "account_number": tk.get("stk") or "", "ngan_hang": tk.get("bank") or "", "chu_tk": tk.get("ten") or "",
		"so_tien": tien, "noi_dung": ma_don}, ""


# Ô Trang thanh toán ở Cài đặt có thể đang ghi sẵn địa chỉ cũ của chính trang này: coi như để trống, dùng link ngắn.
TRANG_TT_CU = tuple("https://%s/tt" % m for m in ("order.thevagabondpatisserie.com", "thevagabondpatisserie.com", "app.thevagabondpatisserie.com"))


def _link(c, ma_bam):
	goc = (c.get("trang_thanh_toan") or "").strip().rstrip("/")
	if not goc or goc in TRANG_TT_CU:
		# v1082: link ngắn, đọc được mã đơn.
		from vagabond.ten_mien import link_gui_khach

		return "%s/%s" % (link_gui_khach(link_ngan.DUONG_TT), ma_bam)
	return "%s?m=%s" % (goc, ma_bam)


@frappe.whitelist()
def tao_va_gui(ma_don, kenh="zalo", sdt=None):
	"""Sales bam nut: xin QR tu Pancake roi gui cho khach.

	kenh: "zalo" (mac dinh), "whatsapp", hoac "ca_hai".
	"""
	c, doc, minh_tinh, s84, ten_khach = chuan_bi_yeu_cau(ma_don, sdt)
	return _gui_yeu_cau(c, doc, ma_don, kenh, minh_tinh, s84, ten_khach)


def chuan_bi_yeu_cau(ma_don, sdt=None):
	"""v729: phan dung chung cua tao_va_gui va Hop thu khach (gui link QR vao hoi
	thoai): doc don Pancake, dung lai hoac xin moi ma QR, ghi Yeu Cau TT. KHONG
	gui tin nao. Tra (cai dat, yeu cau, so minh tinh, so 84 nhan tin, ten khach)."""
	c = cfg()
	k = key(c, "pancake_api_key")
	if not (k and c.pancake_shop_id):
		frappe.throw("Chưa điền khoá Pancake trong Vagabond Settings")

	o = _don_pancake(c, k, ma_don)
	if not o:
		frappe.throw(cua_don.chu("Không tìm thấy đơn %s bên Pancake", ma_don) % ma_don)
	# BL-13 (kiểm thử Sales 11/12): đơn đã huỷ trên Pancake thì không phát, không dùng lại
	# mã QR nào. Đọc trạng thái mới nhất ngay lúc gửi, không tin bản ghi cũ.
	from vagabond import huy_don_chat

	if huy_don_chat.la_huy(o):
		frappe.throw(cua_don.chu("Đơn %s đã huỷ trên Pancake. Không gửi mã QR cho đơn đã huỷ.", ma_don) % ma_don, title="Đơn đã huỷ")

	minh_tinh, tong, phi, da = _minh_tinh(o)
	sdt_don = (o.get("shipping_address") or {}).get("phone_number") or o.get("bill_phone_number")
	s84 = _sdt84(sdt or sdt_don)
	if not re.match(r"^84\d{9}$", s84):
		frappe.throw("Đơn %s không có số điện thoại hợp lệ để gửi" % ma_don)
	ten_khach = (o.get("shipping_address") or {}).get("full_name") or o.get("bill_full_name") or ""

	# Moi lan goi Pancake la mot so tai khoan ao moi, nen dung lai ban cu neu
	# van con hieu luc va so tien khong doi.
	cu = frappe.get_all(
		"Vagabond Yeu Cau TT",
		filters={"ma_don": str(ma_don), "tinh_trang": "Cho thanh toan"},
		fields=["name", "so_tien"],
		order_by="creation desc",
		limit_page_length=1,
	)
	doc = None
	if cu:
		doc = frappe.get_doc("Vagabond Yeu Cau TT", cu[0]["name"])
		if not doc.qr_text:
			doc = None
		elif o.get("so_don_erp") and int(doc.so_tien or 0) != minh_tinh:
			# Đơn đổi món hay đã trả một phần: mã cũ mang số tiền cũ.
			doc = None

	if doc is None:
		j, loi = _qr_erp(str(o["id"]), minh_tinh) if o.get("so_don_erp") else _xin_qr(c, k, ma_don)
		if not j:
			frappe.throw(loi)
		q = _doc_qr(j.get("qr_text"))
		for x in cu:
			frappe.db.set_value("Vagabond Yeu Cau TT", x["name"], "tinh_trang", "Da huy")
		doc = frappe.new_doc("Vagabond Yeu Cau TT")
		doc.ma_don = str(ma_don)
		doc.ma_bam = link_ngan.ma_thanh_toan(ma_don)
		doc.sdt = s84
		doc.ten_khach = ten_khach
		doc.so_tien = j.get("so_tien") or q["so_tien"]
		doc.tien_hang = tong
		doc.phi_giao = phi
		doc.da_tra = da
		doc.noi_dung_ck = j.get("noi_dung") or q["noi_dung"]
		if j.get("ngan_hang"):
			doc.vgb_ngan_hang, doc.vgb_chu_tk = j["ngan_hang"], j["chu_tk"]
		doc.stk_ao = j.get("account_number") or q["stk"]
		doc.qr_text = j.get("qr_text")
		doc.tinh_trang = "Cho thanh toan"
		doc.insert(ignore_permissions=True)
		frappe.db.commit()
	return c, doc, minh_tinh, s84, ten_khach


def link_yeu_cau(c, doc):
	"""Duong dan trang QR cua mot yeu cau thanh toan."""
	return _link(c, doc.ma_bam)


def _gui_yeu_cau(c, doc, ma_don, kenh, minh_tinh, s84, ten_khach):
	link = _link(c, doc.ma_bam)
	ket = {}

	if kenh in ("zalo", "ca_hai"):
		xong, loi = zalo.gui_tin(
			c,
			s84,
			(c.get("zns_template_thanh_toan") or "").strip(),
			{
				"ma_don": str(ma_don),
				"so_tien": _vnd(doc.so_tien),
				"link": link,
				"ten_khach": ten_khach,
			},
			dau_vet="vgb-tt-%s" % ma_don,
		)
		ket["zalo"] = {"ok": 1 if xong else 0, "loi": loi}

	if kenh in ("whatsapp", "ca_hai"):
		xong, loi = whatsapp.gui_mau(
			c,
			s84,
			(c.get("wa_template_thanh_toan") or "").strip(),
			[str(ma_don), _vnd(doc.so_tien) + " d", link],
		)
		ket["whatsapp"] = {"ok": 1 if xong else 0, "loi": loi}

	if any(v.get("ok") for v in ket.values()):
		doc.db_set("gui_luc", now_datetime())
		frappe.db.commit()

	return {
		"ok": 1 if any(v.get("ok") for v in ket.values()) else 0,
		"link": link,
		"so_tien": int(doc.so_tien or 0),
		"noi_dung_ck": doc.noi_dung_ck,
		"stk_ao": doc.stk_ao,
		# Pancake tu quyet so tien. Neu lech voi cach minh tinh thi bao ra cho
		# sales biet chu khong im lang - co don Pancake chi thu tien hang, chua
		# gom phi giao.
		"minh_tinh": minh_tinh,
		"lech": minh_tinh - int(doc.so_tien or 0),
		"kenh": ket,
	}


def mon_cua(p):
	return {"mon": [{"ten": m.get("ten") or "", "sl": int(m.get("sl") or 0), "anh": m.get("anh") or ""} for m in p.get("mon") or []],
		"ngay": str(p.get("ngay") or "")[:10], "khung_gio": p.get("khung_gio") or "", "tai_quay": 1 if p.get("tai_quay") else 0}


def them_qua(don, ma_don):
	"""v1161: món quà máy thêm vào đơn ERP (chương trình tặng kèm) cũng hiện cho khách soát. Đọc hỏng thì khách vẫn trả tiền
	được, chỉ thiếu dòng quà."""
	from vagabond import qua_tang_don

	try:
		don["mon"] += [{k: m[k] for k in ("ten", "sl", "anh")} for m in qua_tang_don.mon_theo_don([ma_don]).get(ma_don) or []]
	except Exception:
		frappe.log_error(title="Trang đơn: chưa đọc được món quà của đơn", message=frappe.get_traceback())
	return don


def _don_cua_chat(ma_don):
	"""Món và giờ nhận của đơn lên từ Chat tư vấn khách, cho khách soát lại trên trang thanh toán.
	Không trả địa chỉ, số điện thoại. Đơn không từ chat hoặc đọc hỏng thì rỗng, trang vẫn chạy."""
	try:
		from vagabond import hop_thu_don

		x = frappe.get_all(hop_thu_don.DT, filters={"ma_don": str(ma_don or ""), "trang_thai": "Đã lên đơn"},
			fields=["name", "du_lieu"], order_by="gui_luc desc", limit_page_length=1)
		p = hop_thu_don._du_lieu(x[0]) if ma_don and x else {}
		return them_qua(mon_cua(p), ma_don) if p else mon_cua(p)
	except Exception:
		frappe.log_error(title="Trang thanh toán: chưa đọc được món của đơn", message=frappe.get_traceback())
		return {}


COT_XEM = ["name", "ma_don", "ten_khach", "so_tien", "tien_hang", "phi_giao", "da_tra", "noi_dung_ck", "stk_ao", "qr_text",
	"tinh_trang", "creation"]


@frappe.whitelist(allow_guest=True)
@rate_limit(limit=60, seconds=60)
def xem(m=None):
	"""Trang thanh toan cua khach doc o day."""
	if not m:
		return {"ok": 0, "ly_do": "thieu_ma"}
	# v1085: đơn chat có một link cho cả đơn, tự đổi theo trạng thái (trang_don.py).
	from vagabond import trang_don

	don = trang_don.xem(m)
	if don:
		return don
	ds = frappe.get_all("Vagabond Yeu Cau TT", filters={"ma_bam": m}, fields=COT_XEM, limit_page_length=1)
	if not ds:
		return {"ok": 0, "ly_do": "khong_thay"}
	return dict(thong_tin_tra(ds[0]), don=_don_cua_chat(ds[0]["ma_don"]))


def thong_tin_tra(d):
	"""Phần thanh toán của trang khách từ một yêu cầu thanh toán (COT_XEM)."""
	c = cfg()
	q = _doc_qr(d.get("qr_text") or "")
	stk = d.get("stk_ao") or q.get("stk") or ""
	# v747 đơn chat lên thẳng ERP: mã QR vào tài khoản công ty (không phải tài
	# khoản ảo Pancake), tên ngân hàng và chủ tài khoản ghi ngay trên yêu cầu.
	rieng = frappe.db.get_value("Vagabond Yeu Cau TT", d["name"], ["vgb_ngan_hang", "vgb_chu_tk"], as_dict=True) \
		if frappe.db.has_column("Vagabond Yeu Cau TT", "vgb_ngan_hang") else None
	return {
		"ok": 1,
		"ma_don": d["ma_don"],
		"ten_khach": d["ten_khach"],
		"so_tien": int(d["so_tien"] or 0),
		"tien_hang": int(d["tien_hang"] or 0),
		"phi_giao": int(d["phi_giao"] or 0),
		"da_tra": int(d["da_tra"] or 0),
		"noi_dung_ck": d["noi_dung_ck"],
		"tinh_trang": "Da thanh toan" if _tien_vua_ve(d) else d["tinh_trang"],
		"ngan_hang": {
			"ten": ((rieng or {}).get("vgb_ngan_hang") or c.get("ngan_hang_hien_thi") or "").strip(),
			"stk": stk,
			"chu_tk": ((rieng or {}).get("vgb_chu_tk") or c.get("ngan_hang_ten") or "").strip(),
		},
		"qr_text": d.get("qr_text") or "",
		# v751 (anh Việt 08/12): nút mở thẳng app ngân hàng, điền sẵn số tiền và
		# nội dung (cùng bảng app và đường dẫn với trang đặt bánh, pt_ck.link_app).
		"app": cac_app(q.get("bin"), stk, int(d["so_tien"] or 0), d["noi_dung_ck"]),
	}


def _tien_vua_ve(yc):
	"""v1082: khách đang mở trang mà sao kê đã có tiền thì báo ngay, không chờ nhịp 5 phút. Trang chỉ ĐỌC sao kê;
	việc ghi Đã thanh toán, chuyển giai đoạn, báo khách vẫn do quet_tien_chat làm, xếp chạy ngay cho đúng hội thoại.
	Hỏi sao kê nhiều nhất 15 giây một lần cho mỗi yêu cầu."""
	if yc.get("tinh_trang") != "Cho thanh toan":
		return False
	khoa = "vgb_tt_vua_ve:%s" % yc["name"]
	try:
		cu = frappe.cache().get_value(khoa)
		if cu is not None:
			return str(cu) == "1"
		from vagabond import hop_thu_don

		co = bool(hop_thu_don._sao_ke_khop(yc))
		frappe.cache().set_value(khoa, "1" if co else "0", expires_in_sec=15)
		ht = frappe.db.get_value(hop_thu_don.DT, {"ma_don": yc["ma_don"], "trang_thai": "Đã lên đơn"}, "hoi_thoai") if co else None
		if ht:
			frappe.enqueue("vagabond.hop_thu_don.quet_tien_chat", queue="short", job_id="tien_chat_%s" % ht, deduplicate=True, chi_ht=[ht])
		return co
	except Exception:
		frappe.log_error(title="Trang thanh toán: chưa soát được sao kê", message=frappe.get_traceback())
		return False


def cac_app(bin_, stk, tien, noi_dung):
	"""Nút mở app ngân hàng cho trang /tt (một nguồn: ck_ban.app_theo_bin)."""
	from vagabond.ck_ban import app_theo_bin

	return app_theo_bin(bin_, stk, tien, noi_dung)


@frappe.whitelist()
def danh_dau_da_tra(ma_don=None, ghi_chu=None):
	"""Ke toan xac nhan da nhan tien.

	Thuong thi khong phai bam tay: MB bao co ve Pancake theo so tai khoan ao,
	Pancake tu danh dau don da tra. Ham nay de danh cho truong hop khach tra
	kieu khac hoac Pancake khong nhan duoc.
	"""
	ds = frappe.get_all(
		"Vagabond Yeu Cau TT",
		filters={"ma_don": str(ma_don or ""), "tinh_trang": "Cho thanh toan"},
		pluck="name",
	)
	if not ds:
		frappe.throw("Không có yêu cầu thanh toán nào đang chờ cho đơn %s" % ma_don)
	for n in ds:
		d = frappe.get_doc("Vagabond Yeu Cau TT", n)
		d.tinh_trang = "Da thanh toan"
		d.tra_luc = now_datetime()
		d.ghi_chu = ghi_chu
		d.save(ignore_permissions=True)
	frappe.db.commit()
	return {"ok": 1, "so_yeu_cau": len(ds)}


@frappe.whitelist()
def ds_cho_thu(gioi_han=100):
	"""Danh sach yeu cau dang cho khach chuyen, cho man hinh ke toan."""
	return frappe.get_all(
		"Vagabond Yeu Cau TT",
		filters={"tinh_trang": "Cho thanh toan"},
		fields=[
			"name",
			"ma_don",
			"ten_khach",
			"sdt",
			"so_tien",
			"noi_dung_ck",
			"stk_ao",
			"gui_luc",
			"creation",
		],
		order_by="creation desc",
		limit_page_length=int(gioi_han or 100),
	)
