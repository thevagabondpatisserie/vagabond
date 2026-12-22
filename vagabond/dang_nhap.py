"""Dang nhap cho khach tren trang dat banh: so dien thoai + ma OTP qua Zalo ZNS.

Vi sao khong dung email va mat khau (chot voi anh Viet 06/08/2026):
danh sach 50.000 khach xuat tu iPOS CRM chi co DUNG 22 email. So dien thoai
thi 100% khach co, iPOS khoa theo so dien thoai, don Pancake cung khoa theo so
dien thoai. Lay so dien thoai lam khoa thi ghep duoc lich su ngay tu ngay dau,
khach khong phai khai lai gi.

Vi sao ZNS chu khong phai SMS: ZNS gui duoc toi moi so, khach KHONG can quan
tam OA, gia khoang 300d mot tin da gui thanh cong, re hon SMS brandname.

Bao mat:
- Ma OTP KHONG luu dang chu, chi luu bam sha256 kem muoi cua site.
- Ma song 5 phut, sai 5 lan la khoa ma do.
- Moi so dien thoai toi da 5 ma moi 30 phut; endpoint co rate_limit theo IP.
- Phien khach la mot chuoi ngau nhien 48 byte, luu ban bam, song 30 ngay.
  KHONG tao User trong Frappe cho tung khach - 50.000 User se lam nang he
  thong va lam ro ret danh sach nguoi dung that.
"""

import hashlib
import json
import re
import secrets
from datetime import timedelta

import frappe
try:  # CI tay không có requests (mục E): nạp mềm, chỉ tra đơn Pancake mới cần.
	import requests
except ImportError:  # pragma: no cover
	requests = None
from frappe.rate_limiter import rate_limit
from frappe.utils import add_days, now_datetime

from vagabond import cua_don, zalo, chon_mon
from vagabond.ngay_pancake import ngay_tu_iso
from vagabond.lib import PANCAKE, TIMEOUT, cfg, key, sdt, sdt84, nhan_trang_thai_pancake

OTP_SONG_PHUT = 5
OTP_SAI_TOI_DA = 5
OTP_MOI_30_PHUT = 5
PHIEN_SONG_NGAY = 30


def _so(s):
	return "".join(ch for ch in str(s or "") if ch.isdigit())


# Chuan hoa so dien thoai gio nam o vagabond/lib.py, dung chung ca he
# (anh Viet 12/08/2026). Sau mo dun tung tu viet mot ham, hieu khac nhau,
# nen cung mot nguoi vao he hai lan thanh hai khach.
#
# _chuan_sdt tra dang 84xxxxxxxxx vi Zalo ZNS va iPOS doi dang do; con
# _sdt_noi_dia tra dang 0xxxxxxxxx la dang CAT TRONG CO SO DU LIEU.
_chuan_sdt = sdt84
_sdt_noi_dia = sdt


def _bam(chuoi):
	"""Bam kem muoi rieng cua site, de lo bang cung khong doi nguoc ra ma."""
	muoi = frappe.local.conf.get("encryption_key") or frappe.local.site
	return hashlib.sha256(("vgb:" + str(muoi) + ":" + str(chuoi)).encode()).hexdigest()


# ---------------------------------------------------------------- Zalo ZNS


def _gui_zns(c, sdt84, ma):
	"""Gui ma xac thuc. Ham gui chung nam o vagabond/zalo.py."""
	return zalo.gui_tin(
		c,
		sdt84,
		(c.get("zns_template_otp") or "").strip(),
		{"otp": ma},
		dau_vet="vgb-otp-%s" % sdt84,
	)


# ---------------------------------------------------------------- OTP


@frappe.whitelist(allow_guest=True)
@rate_limit(limit=12, seconds=600)
def gui_ma(sdt=None, kenh=None):
	"""Sinh mã 6 số, gửi qua kênh khách chọn (Zalo mặc định, hoặc WhatsApp).
	Không bao giờ trả mã về trình duyệt."""
	s = _chuan_sdt(sdt)
	if not re.match(r"^84\d{9}$", s):
		return {"ok": 0, "ly_do": "so_dien_thoai_khong_dung"}
	return phat_ma(s, kenh)


def phat_ma(s, kenh=None):
	"""Sinh và gửi mã cho số s (dạng 84...). Dùng chung cho khách và nhân viên đăng nhập
	bằng mã (v891, dang_nhap_nv): một bảng mã, một bộ đếm lượt gửi theo số điện thoại."""
	tu = now_datetime() - timedelta(minutes=30)
	da_gui = frappe.db.count("Vagabond OTP", {"sdt": s, "creation": [">", tu]})
	if da_gui >= OTP_MOI_30_PHUT:
		return {"ok": 0, "ly_do": "gui_qua_nhieu"}

	ma = "".join(secrets.choice("0123456789") for _ in range(6))
	doc = frappe.new_doc("Vagabond OTP")
	doc.sdt = s
	doc.ma_bam = _bam(ma)
	doc.het_han = now_datetime() + timedelta(minutes=OTP_SONG_PHUT)
	doc.insert(ignore_permissions=True)
	frappe.db.commit()

	c = cfg()
	# v767: gửi đúng kênh khách chọn, không tự rơi sang kênh kia (kenh_khach).
	# Lượt gửi đếm theo bản ghi Vagabond OTP ở trên nên chung cho cả hai kênh.
	from vagabond import kenh_khach

	chon = kenh_khach.chuan_kenh(kenh)
	kenh, loi_z, loi_w = kenh_khach.gui_otp(c, s, ma, lambda: _gui_zns(c, s, ma), chon)
	if kenh == kenh_khach.KHONG:
		# Không lộ mã lỗi kỹ thuật ra màn khách; lỗi đã ghi Error Log. Trả kênh
		# đã thử để màn mời khách thử kênh còn lại.
		return {"ok": 0, "ly_do": "khong_gui_duoc", "kenh": chon}
	return {"ok": 1, "song_giay": OTP_SONG_PHUT * 60, "kenh": kenh,
		"so": kenh_khach.che_so(s) if kenh == kenh_khach.WHATSAPP else ""}


def _tao_phien(sdt84):
	tok = secrets.token_urlsafe(48)
	doc = frappe.new_doc("Vagabond Phien Khach")
	doc.sdt = sdt84
	doc.token_bam = _bam(tok)
	doc.het_han = add_days(now_datetime(), PHIEN_SONG_NGAY)
	doc.insert(ignore_permissions=True)
	frappe.db.commit()
	return tok


@frappe.whitelist(allow_guest=True)
@rate_limit(limit=30, seconds=600)
def xac_thuc(sdt=None, ma=None):
	s = _chuan_sdt(sdt)
	ma = _so(ma)
	if not (re.match(r"^84\d{9}$", s) and len(ma) == 6):
		return {"ok": 0, "ly_do": "thieu_du_lieu"}
	ly_do = kiem_ma(s, ma)
	if ly_do:
		return {"ok": 0, "ly_do": ly_do}
	return {"ok": 1, "token": _tao_phien(s), "sdt": _sdt_noi_dia(s)}


def kiem_ma(s, ma):
	"""Đối mã với mã còn hạn mới nhất của số s. Đúng thì đánh dấu đã dùng và trả chuỗi
	rỗng; sai trả lý do. Dùng chung cho khách và nhân viên (v891)."""
	ds = frappe.get_all(
		"Vagabond OTP",
		filters={"sdt": s, "da_dung": 0, "het_han": [">", now_datetime()]},
		fields=["name", "ma_bam", "so_lan_sai"],
		order_by="creation desc",
		limit_page_length=1,
	)
	if not ds:
		return "ma_het_han"
	# Khóa rồi đọc lại: hai lượt xác thực đồng thời không dùng cùng OTP,
	# và các lần sai không ghi đè bộ đếm của nhau.
	da_khoa = frappe.db.sql(
		"select name, ma_bam, so_lan_sai, da_dung, het_han from `tabVagabond OTP` where name=%s for update",
		(ds[0]["name"],), as_dict=True)
	if not da_khoa or da_khoa[0].da_dung or da_khoa[0].het_han <= now_datetime():
		return "ma_het_han"
	o = da_khoa[0]
	if (o.get("so_lan_sai") or 0) >= OTP_SAI_TOI_DA:
		return "sai_qua_nhieu"
	if o["ma_bam"] != _bam(ma):
		frappe.db.set_value("Vagabond OTP", o["name"], "so_lan_sai", (o.get("so_lan_sai") or 0) + 1)
		frappe.db.commit()
		return "ma_khong_dung"

	frappe.db.set_value("Vagabond OTP", o["name"], "da_dung", 1)
	frappe.db.commit()
	return ""


def _phien(token):
	"""Tra so dien thoai cua phien con han, khong thi tra None."""
	if not token:
		return None
	ds = frappe.get_all(
		"Vagabond Phien Khach",
		filters={"token_bam": _bam(token), "het_han": [">", now_datetime()]},
		fields=["name", "sdt"],
		limit_page_length=1,
	)
	return ds[0]["sdt"] if ds else None


@frappe.whitelist(allow_guest=True)
def thoat(token=None):
	if not token:
		return {"ok": 1}
	for d in frappe.get_all("Vagabond Phien Khach", filters={"token_bam": _bam(token)}, pluck="name"):
		frappe.delete_doc("Vagabond Phien Khach", d, ignore_permissions=True, force=True)
	frappe.db.commit()
	return {"ok": 1}


# ---------------------------------------------------------------- Cong khach


def _don_pancake(c, k, sdt_noi_dia, gioi_han=30, bao_loi=False):
	"""Lich su don cua mot so dien thoai, doc thang tu Pancake."""
	try:
		r = cua_don.qua(requests).get(
			"%s/shops/%s/orders" % (PANCAKE, c.pancake_shop_id),
			params={"api_key": k, "search": sdt_noi_dia, "page_size": gioi_han, "page_number": 1},
			timeout=TIMEOUT,
		)
		if bao_loi:
			r.raise_for_status()
		goi = r.json()
		if bao_loi and (not isinstance(goi, dict) or not isinstance(goi.get("data"), list) or goi.get("success") is False):
			raise ValueError("Pancake trả dữ liệu lịch sử không hợp lệ")
		ds = (goi or {}).get("data") or []
	except Exception:
		frappe.log_error(title="Vagabond: khong doc duoc don cua khach", message=frappe.get_traceback())
		if bao_loi:
			raise
		return []

	ra = []
	for o in ds:
		# Pancake tim theo chuoi nen co the tra ve don cua so khac gan giong.
		#
		# So khong doc ra thi _chuan_sdt tra RONG. Hai so rac khac nhau deu
		# thanh rong, so ra bang nhau la khach nay nhin thay don cua nguoi
		# kia. Phai doi CA HAI ben co gia tri thi moi cho qua.
		sdt_don = _so((o.get("shipping_address") or {}).get("phone_number")) or _so(o.get("bill_phone_number"))
		a, b = _chuan_sdt(sdt_don), _chuan_sdt(sdt_noi_dia)
		if not a or not b or a != b:
			continue
		mon = []
		for it in o.get("items") or []:
			v = it.get("variation_info") or {}
			mon.append(
				{
					"ma": v.get("display_id") or "",
					"ten": v.get("name") or "",
					"sl": it.get("quantity") or 0,
				}
			)
		nhan = nhan_trang_thai_pancake(o.get("status"), o.get("status_name"))
		ra.append(
			{
				"ma_don": str(o.get("id") or o.get("system_id") or ""),
				# v731: số đơn nhân viên và khách nhìn thấy, cùng cách lấy với hoá đơn
				# (ban_hang._upsert_hoa_don) để lịch sử thành viên ghép đúng hoá đơn.
				"ma_hien": str(o.get("display_id") or o.get("id") or ""),
				"luc_tao": o.get("inserted_at") or "",
				"ngay_dat": ngay_tu_iso(o.get("inserted_at")),
				"ngay_giao": o.get("estimate_delivery_date") or "",
				"trang_thai": nhan["nhan"],
				"mau_trang_thai": nhan["mau"],
				"tong": int(o.get("total_price") or 0),
				"dia_chi": (o.get("shipping_address") or {}).get("full_address") or "",
				"mon": mon,
			}
		)
	anh = chon_mon.anh_theo_ma(m["ma"] for o in ra for m in o["mon"])
	for o in ra:
		for m in o["mon"]:
			m["hinh"] = anh.get(m["ma"], "")
	return ra


@frappe.whitelist(allow_guest=True)
def toi(token=None):
	"""Cong khach: ho ten, diem, lich su don. Chi tra khi phien con han."""
	sdt = _phien(token)
	if not sdt:
		return {"ok": 0, "ly_do": "chua_dang_nhap"}
	noi_dia = _sdt_noi_dia(sdt)

	kh = frappe.db.get_value(
		"Customer",
		{"mobile_no": noi_dia},
		["name", "customer_name", "loyalty_program"],
		as_dict=True,
	)
	diem = 0
	if kh:
		diem = (
			frappe.db.sql(
				"""select sum(loyalty_points) from `tabLoyalty Point Entry`
				where customer = %s and (expiry_date is null or expiry_date >= curdate())""",
				kh["name"],
			)[0][0]
			or 0
		)

	c = cfg()
	k = key(c, "pancake_api_key")
	# API tương thích cũ; trang thành viên hiện dùng thanh_vien.toi để phân
	# biệt lỗi nguồn và lịch sử rỗng. Không nối trang mới vào cửa cũ này.
	don = _don_pancake(c, k, noi_dia) if (k and c.pancake_shop_id) else []
	return {
		"ok": 1,
		"sdt": noi_dia,
		"ten": (kh or {}).get("customer_name") or "",
		"khach": (kh or {}).get("name") or "",
		"diem": int(diem),
		"don": don,
	}


def don_dep_phien():
	"""3h sang moi ngay: xoa ma OTP het han va phien khach het han.

	Bang OTP moi ngay se phinh ra rat nhanh (moi lan bam gui la mot ban ghi),
	giu lai khong de lam gi vi ma da bam roi.
	"""
	moc = now_datetime()
	for dt in ("Vagabond OTP", "Vagabond Phien Khach"):
		for ten in frappe.get_all(dt, filters={"het_han": ["<", moc]}, pluck="name", limit_page_length=5000):
			frappe.delete_doc(dt, ten, ignore_permissions=True, force=True, delete_permanently=True)
	frappe.db.commit()
