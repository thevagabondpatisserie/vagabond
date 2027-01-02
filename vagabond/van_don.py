"""Van don giao banh: sales phan don, shipper giao va bao ket qua, book xe app ngoai.

Chot voi anh Viet 02/08/2026:
- Shipper bam "Da giao" kem ANH chup tai cho (client nen anh truoc khi
  upload, luu private). Cron xoa anh giao sau 30 ngay cho nhe he thong;
  anh hoa don chi phi (chung tu) thi giu nguyen.
- Giao xong tu day trang thai "da nhan" (status 3) sang Pancake.
- Book xe: Ahamove chay that (dung san client giao_hang). v612: GreenSM
  xem gia roi goi xe theo tai lieu cong khai (greensm.py); dang moi truong
  thu thi chi xem gia gia, khong goi xe cho van don that. BE, Grab khong co
  API: dat tren app cua hang roi ghi lai cuoc (cuoc_ngoai.py, 01/01/2027).
- Chi phi shipper (xang, bao tri...): shipper khai kem anh hoa don,
  Thu mua / Ke toan duyet roi danh dau hoan ung.
"""

import json
import math
import time
import re

import frappe
from frappe.utils import add_days, cint, flt, now_datetime, nowdate

from vagabond import chong_nham
from vagabond import gia_pancake
from vagabond import hoi_truoc_giao_thuan
from vagabond import nhat_ky_dong_bo as nhat_ky
from vagabond.kiem_banh import BO_QUA_TT, _keo_don, _khoang_unix
from vagabond import pickup
from vagabond import so_don_thuan
from vagabond import van_don_quyen
from vagabond.lib import PANCAKE, TIMEOUT, aha_url, cache_get, cache_set, cfg, key
from vagabond.vai_cua_hang import VAI_QLCH

from vagabond.bo_loc_luu import chu_loc, khop_loc, tri

QUYEN_SALES = {"System Manager", "Sales User", "Sales Manager"}  # 01/10: gỡ Bộ phận đặt hàng (vai thu mua)
QUYEN_KE_TOAN = {"System Manager", "Accounts User", "Purchase User"}


def _roles():
	return set(frappe.get_roles())


def _la_sales():
	return bool(QUYEN_SALES & _roles())


def _la_shipper():
	return "Shipper" in _roles()


def _la_ke_toan():
	return bool(QUYEN_KE_TOAN & _roles())


def _la_quan_ly_diem():
	"""Quan ly cua hang. Ho truc quay, nen phai thay duoc don khach tu lay.

	Truoc 05/09/2026 vai nay khong nam trong cong nao cua phan he van don,
	nen mot quan ly khong kiem vai Sales User thi mo man ra bi chan, du don
	pickup dang nam ngay tren quay cua ho.
	"""
	return VAI_QLCH in _roles()


def _kiem_quyen_xem():
	if not (_la_sales() or _la_shipper() or _la_ke_toan() or _la_quan_ly_diem()):
		frappe.throw("Tài khoản chưa được cấp quyền dùng phân hệ vận đơn.")


def _chi_shipper():
	return van_don_quyen.chi_shipper(_la_shipper(), _la_sales())


def _kiem_don(doc):
	"""Nhân viên giao hàng chỉ đụng đơn của mình hoặc đơn nội bộ chưa ai nhận (22/12/2026)."""
	if _chi_shipper() and not van_don_quyen.don_duoc_mo(doc, frappe.session.user, KENH_NGOAI):
		frappe.throw("Đơn này không phân công cho bạn. Hỏi Sales nếu cần đổi người giao.",
			frappe.PermissionError)


def _kiem_ten(name):
	"""Như _kiem_don, cho chỗ chỉ có tên đơn. Đơn không có thì để chỗ gọi tự báo."""
	if not _chi_shipper():
		return
	d = frappe.db.get_value("Van Don", name, ["shipper", "trang_thai", "kenh"], as_dict=True)
	if d:
		_kiem_don(d)


def _chi_shipper_cua(user):
	vai = set(frappe.get_roles(user))
	return van_don_quyen.chi_shipper("Shipper" in vai, QUYEN_SALES & vai)


def dieu_kien_doc(user=None):
	"""permission_query_conditions: danh sách Van Don qua /api/resource, frappe.client của nhân
	viên giao hàng chỉ có đơn của mình. frappe.get_all của các hàm trong tệp này không đi qua đây."""
	user = user or frappe.session.user
	if not _chi_shipper_cua(user):
		return ""
	return "`tabVan Don`.shipper = %s" % frappe.db.escape(user)


def co_quyen_doc(doc, ptype=None, user=None):
	"""has_permission: mở từng đơn. Trả False là chặn; True không cấp thêm quyền vai."""
	user = user or frappe.session.user
	if not _chi_shipper_cua(user):
		return True
	return van_don_quyen.don_duoc_mo(doc, user, KENH_NGOAI)


# ---------------------------------------------------------------- Pancake

def _don_pancake(pid):
	"""Doc mot don Pancake de lay dia chi giao, ten, sdt, COD."""
	c = cfg()
	k = key(c, "pancake_api_key")
	if not (k and c.pancake_shop_id and pid):
		return {}
	try:
		r = _mang().get(
			"%s/shops/%s/orders/%s" % (PANCAKE, c.pancake_shop_id, pid),
			params={"api_key": k},
			timeout=TIMEOUT,
		)
		return (r.json() or {}).get("data") or {}
	except Exception:
		return {}


def _day_trang_thai_pancake(pid, status=3):
	"""Day trang thai don sang Pancake (3 = da nhan). Tra True/False."""
	c = cfg()
	k = key(c, "pancake_api_key")
	if not (k and c.pancake_shop_id and pid):
		return False
	try:
		r = _mang().put(
			"%s/shops/%s/orders/%s" % (PANCAKE, c.pancake_shop_id, pid),
			params={"api_key": k},
			json={"status": status},
			timeout=TIMEOUT,
		)
		return r.status_code == 200
	except Exception:
		frappe.log_error(title="Vagabond: day trang thai Pancake loi", message=frappe.get_traceback())
		return False


# ---------------------------------------------------------------- Van don

@frappe.whitelist()
def tao_van_don(si_name=None, ma_don=None, khach=None, sdt=None, dia_chi=None,
	ngay_giao=None, gio_giao=None, kenh=None, tien_thu_ho=0, ghi_chu=None,
	nguoi_nhan=None, sdt_nhan=None, tag_gio=None, lat=None, lng=None):
	"""Tao van don, uu tien keo thong tin tu hoa don + don Pancake goc.

	tag_gio la khung gio sales chon tren app, dang "9h - 11h". Ghi luon vao
	tag_gio va buoi de don tay vao duoc xep tuyen ngay, khong phai cho the
	ben Pancake. lat/lng la toa do Goong tra ve luc sales chon dia chi goi y,
	co san thi xep tuyen khoi ton mot luot geocode.
	"""
	if not _la_sales():
		frappe.throw("Chỉ sales tạo được vận đơn.")
	pid = ""
	if si_name:
		si = frappe.db.get_value(
			"Sales Invoice", si_name,
			["custom_pancake_id", "custom_pancake_display_id", "remarks"] + COT_HOA_DON_THU,
			as_dict=True,
		)
		if not si:
			frappe.throw("Không thấy hoá đơn %s" % si_name)
		pid = si.custom_pancake_id or ""
		ma_don = ma_don or si.custom_pancake_display_id
		kh = (si.remarks or "").split(" - ")
		khach = khach or (kh[1] if len(kh) > 1 else "")
		sdt = sdt or (kh[2] if len(kh) > 2 else "")
		o = _don_pancake(pid) if pid and not (tien_thu_ho and dia_chi) else {}
		if not flt(tien_thu_ho):
			tien_thu_ho = _thu_theo_hoa_don(o, si, pid)
		if pid and not dia_chi:
			sa = o.get("shipping_address") or {}
			dia_chi = sa.get("full_address") or sa.get("address") or ""
			khach = khach or (o.get("bill_full_name") or "")
			sdt = sdt or (o.get("bill_phone_number") or "")
			nguoi_nhan, sdt_nhan = _nguoi_nhan(o)
	from vagabond.xep_tuyen import buoi_tu_khung

	tag_gio = (tag_gio or "").strip()
	if not tag_gio and RE_TAG_GIO.match(str(gio_giao or "")):
		tag_gio = str(gio_giao).strip()
	doc = frappe.get_doc(
		{
			"doctype": "Van Don",
			"hoa_don": si_name or None,
			"ma_don": ma_don,
			"khach": khach,
			"sdt": sdt,
			"nguoi_nhan": nguoi_nhan,
			"sdt_nhan": sdt_nhan,
			"dia_chi": dia_chi,
			"ngay_giao": ngay_giao or nowdate(),
			"gio_giao": gio_giao,
			"tag_gio": tag_gio or None,
			"buoi": buoi_tu_khung(tag_gio) if tag_gio else None,
			"lat": flt(lat) or None,
			"lng": flt(lng) or None,
			"kenh": kenh or "Shipper nội bộ",
			"tien_thu_ho": flt(tien_thu_ho),
			"ghi_chu": ghi_chu,
			"pancake_id": pid,
		}
	)
	doc.insert(ignore_permissions=True)
	mon = _mon_tu_pancake(_don_pancake(pid)) if pid else []
	if not mon:
		mon = _mon_tu_hoa_don(si_name)
	if mon:
		_ghi_mon(doc.name, mon)
	return doc.name


def _gio_tu_iso(s):
	"""Giờ giao theo giờ Việt Nam. Một nguồn: vagabond/ngay_pancake.py."""
	from vagabond.ngay_pancake import gio_tu_iso

	return gio_tu_iso(s)


def _mang():
	"""Thư viện gọi mạng, nạp KHI CẦN chứ không nạp ở đầu tệp.

	Máy chạy CI của GitHub tay không, không có `requests`. Bộ kiểm thử tầng
	khung có import mô đun này để đối chiếu phép đọc ngày với `mua_vu`, nên
	đầu tệp mà kéo `requests` là CI đỏ. Đã đỏ ba ca hôm 20/08 vì đúng lý do
	này ở một tệp khác.
	"""
	import requests

	from vagabond import cua_don

	# v965: API đơn đi qua cửa đơn; công tắc bỏ Pancake tắt thì cửa trả lại đúng requests.
	return cua_don.qua(requests)


def _lech_mui(duoi):
	"""Giữ tên cũ, gọi hàm chung. Xem vagabond/ngay_pancake.py."""
	from vagabond.ngay_pancake import _lech_mui as _f

	return _f(duoi)


def _ngay_tu_iso(s):
	"""Ngày giao THEO GIỜ VIỆT NAM. Nay do vagabond/ngay_pancake.py lo.

	VÌ SAO DỜI ĐI CHỖ KHÁC (23/08/2026)
	Hàm này từng nằm ngay đây và đã sửa đúng hôm 19/08, sau khi 75 vận đơn bị
	đẩy lùi một ngày. Nhưng `mua_vu.py` có một hàm đọc ngày RIÊNG và vẫn cắt
	thẳng t[:10], nên ngày 23/08 lỗi y hệt lặp lại ở màn Có thể bán: đơn giao
	24/08 hiện ở tab 23/08.

	Sửa tại chỗ lần nữa thì lần thứ ba sẽ lại xảy ra ở tệp thứ ba. Nên phép
	đọc ngày Pancake nay chỉ còn MỘT bản, và có ca kiểm quét chặn tệp khác tự
	viết lại. Tên hàm ở đây giữ nguyên để mọi chỗ gọi cũ không phải sửa.
	"""
	from vagabond.ngay_pancake import ngay_tu_iso

	return ngay_tu_iso(s)


def _ngay_hop_le(ngay):
	"""Giữ tên cũ, gọi hàm chung. Xem vagabond/ngay_pancake.py."""
	from vagabond.ngay_pancake import ngay_hop_le

	return ngay_hop_le(ngay)


# Luat doi ngay giao theo Pancake. Anh Viet duyet 19/08/2026.
#
# Cau chuyen: don 91928 khach doi ngay giao tu 17/08 sang 18/08 tren Pancake.
# Nhip dong bo CO chay qua don do, CO ghi de gio giao thanh 08:00 cua ban
# moi, nhung khong he dung toi ngay giao - vi dict cac o duoc cap nhat khong
# he co khoa ngay_giao. Van don ket lai o 17/08, loc danh sach ngay 18/08
# khong thay don, bep va shipper deu khong biet.
#
# Nguyen tac: cai gi khach quyet thi Pancake duoc de, cai gi ben minh van
# hanh quyet thi Pancake khong duoc de nhung PHAI BAO. Im lang chinh la thu
# lam mat don 91928.
DOI_NGAY_DUOC = "de"  # de thang, chi ghi nhat ky
DOI_NGAY_CANH_BAO = "de_va_bao"  # van de, nhung go khoi chuyen va bao nguoi
DOI_NGAY_CHAN = "chan"  # khong de, chi bao


def luat_doi_ngay(trang_thai, co_chuyen, qua_han=0):
	"""Pancake doi ngay giao thi lam gi. THUAN, khong doc co so du lieu.

	trang_thai  trang thai hien tai cua van don ben minh
	co_chuyen   van don da duoc gan chuyen hoac shipper chua
	qua_han     ngay giao dang luu da troi qua chua (1 la roi)

	Van don da xong viec (Da giao, Khong giao duoc, Huy) thi khong tra ve
	nhanh nao ca: viec da xong roi, doi ngay khong con nghia gi.

	VI SAO CO THAM SO qua_han
	Don 91842 day ra bai hoc nay. Ben sales tra loi: "hien tren app se
	khong co thao tac doi trang thai gi het, ben em chi thao tac chuyen doi
	lai ngay nhan, don hang 14.8 thi trong ngay 14.8 moi cap nhat lai sang
	ngay 18/8". Nghia la don do doi ngay tu 14/08, ma van don ben minh van
	nam o "Dang giao" tu hom do toi gio.

	"Dang giao" ma ngay giao da troi qua thi khong con nghia la shipper
	dang cam banh tren duong nua, no chi la trang thai bo quen. Chan cap
	nhat vi mot trang thai bo quen thi don ket lai vinh vien o ngay sai.
	Nen truong hop do van de, nhung PHAI bao cho nguoi biet.
	"""
	tt = (trang_thai or "").strip()
	if tt in ("Chờ giao", "Chờ khách lấy"):
		return DOI_NGAY_CANH_BAO if co_chuyen else DOI_NGAY_DUOC
	if tt == "Đang giao":
		if cint(qua_han):
			return DOI_NGAY_CANH_BAO
		# Ngay giao la hom nay hoac mai: shipper co the dang cam banh tren
		# duong that. Doi ngay luc nay la chuyen NGUOI phai xu, may khong
		# duoc tu quyet.
		return DOI_NGAY_CHAN
	return ""


# The khung gio cua tiem co dang "15h - 17h"; the con lai la the van hanh
# (Goi truoc khi giao, Chup anh gui truoc khi giao, Cho banh, Xuat hoa don...).
RE_TAG_GIO = re.compile(r"^\s*\d{1,2}\s*h")
THE_GOI_TRUOC = "Gọi trước khi giao"
THE_CHUP_TRUOC = "Chụp ảnh gửi trước khi giao"


def _tach_the(o):
	"""Tra (khung_gio, danh_sach_the_van_hanh).

	Luu y: luc GHI sang Pancake thi tags la mang so; luc DOC ve thi Pancake
	tra mang object {id, name}. Ham nay chiu ca hai kieu.
	"""
	gio, khac = "", []
	for t in (o.get("tags") or []):
		ten = (t.get("name") if isinstance(t, dict) else str(t)) or ""
		ten = ten.strip()
		if not ten:
			continue
		if RE_TAG_GIO.match(ten):
			if not gio:
				gio = ten
		elif ten not in khac:
			khac.append(ten)
	return gio, khac


def _phuong(sa):
	"""Ten phuong / xa theo dia gioi MOI. Pancake da cap nhat sau khi bo cap
	quan huyen nen commune_name la ten moi (vd 'Phuong An Khanh'), dung duoc
	ngay - khong phai tu dung bang doi ten cu sang moi.
	"""
	return (sa.get("commune_name") or sa.get("commnue_name") or "").strip()


def _nguoi_nhan(o):
	"""(tên, số) người nhận của đơn gốc, MỘT nơi cho mọi vận đơn. Người nhận gõ trong ô địa chỉ thì máy tự lấy, trừ khi
	Sales đã tự chọn người nhận là người đặt: dấu trên sổ đơn ERP, hay lựa chọn lưu ở thẻ Tạo đơn (Codex #1347)."""
	from vagabond.hoi_truoc_giao_thuan import nguoi_trong_dia_chi, sales_da_chon

	sa = o.get("shipping_address") or {}
	giu = (sa.get("full_name") or "").strip(), (sa.get("phone_number") or "").strip()
	tach = nguoi_trong_dia_chi(sa.get("full_address") or sa.get("address"), o.get("bill_phone_number"), *giu)
	if tach == giu or sa.get("nhan_chac"):
		return giu
	luu = frappe.db.get_value("Vagabond Don Hop Thu", {"don_pancake": str(o["id"])}, "du_lieu") if o.get("id") else ""
	try:
		return giu if sales_da_chon(json.loads(luu or "{}")) else tach
	except ValueError:
		return tach


def _tu_pancake(o):
	"""Gom cac truong lay tu don Pancake ve dang truong cua Van Don.

	Nguoi DAT va nguoi NHAN hay la hai nguoi khac nhau (banh sinh nhat, banh
	tang). Pancake tach san: bill_full_name / bill_phone_number la nguoi dat
	(nguoi tra tien, nguoi sales noi chuyen), con shipping_address.full_name /
	phone_number la nguoi nhan tai dia chi giao. Goi nguoi nhan khong duoc thi
	shipper goi nguoi dat de thuong luong, nen phai giu ca hai.
	"""
	from vagabond.xep_tuyen import buoi_tu_khung

	sa = o.get("shipping_address") or {}
	gio, the = _tach_the(o)
	ten_nhan, sdt_nhan = _nguoi_nhan(o)
	return {
		"khach": (o.get("bill_full_name") or sa.get("full_name") or "").strip(),
		"sdt": (o.get("bill_phone_number") or sa.get("phone_number") or "").strip(),
		# Số người đặt đúng như đơn gốc, trống là đơn không ghi. Ô sdt ở trên có lúc là số người nhận.
		"sdt_dat": (o.get("bill_phone_number") or "").strip(),
		"nguoi_nhan": ten_nhan,
		"sdt_nhan": sdt_nhan,
		"tag_gio": gio,
		"buoi": buoi_tu_khung(gio),
		"phuong": _phuong(sa),
		"the_don": ", ".join(the),
		"goi_truoc": 1 if THE_GOI_TRUOC in the else 0,
		"chup_truoc": 1 if THE_CHUP_TRUOC in the else 0,
		"ghi_chu_in": (o.get("note_print") or "").strip(),
	}


# Pancake ghi phi giao hang thanh mot "mon" trong don (vd PHI-GIAO-HANG,
# 60 x 1.000d). Do khong phai hang de shipper cam di, hien ra chi tro roi mat.
MA_KHONG_PHAI_HANG = ("PHI-", "PHU-THU", "PHUTHU")


def _la_hang_that(ma, ten):
	ma = (ma or "").upper()
	for tien_to in MA_KHONG_PHAI_HANG:
		if ma.startswith(tien_to):
			return False
	return bool(ma or ten)


def _mon_tu_pancake(o):
	"""Danh sach mon trong don Pancake, dua ve dang dong cua bang Van Don Mon.

	Ma hang nam o variation_info.display_id (dung ma tiem dat, khop voi Item
	ben ERPNext), ten mon o variation_info.name. note_product la loi nhan cho
	tung banh - shipper can doc nen phai giu.
	"""
	ra = []
	for it in (o.get("items") or []):
		vi = it.get("variation_info") or {}
		ten = (vi.get("name") or "").strip()
		ma = (vi.get("display_id") or "").strip()
		if not _la_hang_that(ma, ten):
			continue
		ra.append({
			"ma_hang": ma,
			"ten": ten,
			"so_luong": flt(it.get("quantity") or 0),
			"gia": flt(vi.get("retail_price") or 0),
			"tang": 1 if it.get("is_bonus_product") else 0,
			"ghi_chu": (it.get("note_product") or "").strip(),
		})
	if ra:
		from vagabond import qua_tang_don

		ra += qua_tang_don.mon_van_don(o)
	return ra


def _mon_tu_hoa_don(si_name):
	"""Danh sach mon lay tu hoa don ban hang, dung khi don khong co ben Pancake."""
	if not si_name:
		return []
	return [
		{
			"ma_hang": r.item_code,
			"ten": r.item_name,
			"so_luong": flt(r.qty),
			"gia": flt(r.rate),
			"tang": 0,
			"ghi_chu": "",
		}
		for r in frappe.get_all(
			"Sales Invoice Item",
			filters={"parent": si_name},
			fields=["item_code", "item_name", "qty", "rate"],
			order_by="idx asc",
			limit_page_length=100,
		)
	]


def _mon_khac(doc_name, dong):
	"""Bang mon hien tai co khac voi ben Pancake khong.

	So ma hang - so luong - ghi chu tung dong. Khach them banh, bot banh hay
	sua loi chuc tren Pancake thi phai thay o day (Loan Anh 10/08/2026).
	"""
	cu = frappe.get_all(
		"Van Don Mon",
		filters={"parent": doc_name},
		fields=["ma_hang", "ten", "so_luong", "ghi_chu", "gia", "tang"],
		order_by="idx asc",
		limit_page_length=200,
	)
	def gon(ds):
		return [
			(
				str(d.get("ma_hang") or "").strip().upper(),
				str(d.get("ten") or "").strip(),
				flt(d.get("so_luong")), flt(d.get("gia")), cint(d.get("tang")),
				str(d.get("ghi_chu") or "").strip(),
			)
			for d in ds
		]
	return gon(cu) != gon(dong or [])


def _ghi_mon(doc_name, dong):
	"""Thay toàn bộ bảng món, kể cả danh sách rỗng đã xác minh từ nguồn."""
	doc = frappe.get_doc("Van Don", doc_name)
	doc.set("mon", [])
	for d in dong:
		doc.append("mon", d)
	doc.flags.ignore_permissions = True
	doc.save(ignore_permissions=True)
	return len(dong)


def _pt_thu_tien_mat(ten_pt):
	"""Phuong thuc nay shipper co phai thu tien mat luc giao khong.

	Tra ve True (co thu), False (khong thu), None (chua chon nen chua biet).

	Viet theo chieu CHO PHEP: chi Mode of Payment kieu Cash moi sinh COD.
	Bam vao truong type cua ERPNext chu khong viet cung ten tieng Viet - hom
	nao chi Dung them mot phuong thuc moi la khoi phai sua ma. Bai hoc tu
	guard _khong_duoc_huy: viet theo chieu cam thi som muon cung lot.
	"""
	t = (ten_pt or "").strip()
	if not t:
		return None
	kieu = frappe.db.get_value("Mode of Payment", t, "type")
	if not kieu:
		return None
	return kieu == "Cash"


# Cac o cua hoa don ma phep tinh tien thu khi giao can.
COT_HOA_DON_THU = ["name", "docstatus", "grand_total", "outstanding_amount", "vgb_pt_thanh_toan", "vgb_pt_do_may",
	"vgb_tien_doi_tac"]


def _may_dien_theo_coc(o, si, web=0):
	"""Phuong thuc may tu dien tu khoan COC, khach con no phan con lai. Nguoi da chon thi theo nguoi.

	`web` la so khach da tra online tren ban ghi don web: tra du roi thi khong con la coc, du Pancake moi mang
	mot phan. Khong noi nao ghi da tra ma may dien duoc phuong thuc thi khong tinh la coc."""
	if not cint(si.get("vgb_pt_do_may")) or (si.get("vgb_pt_thanh_toan") or "").strip() == "Hàng tặng":
		return False
	return max(gia_pancake.da_tra(o), flt(web)) > 0 and gia_pancake.con_phai_thu(o, web) > 1


# Van don da dong so thi khong noi hoa don nua. Noi vao mot to da huy chi
# lam no hien lai trong cac man soi theo hoa don, khong duoc gi.
TT_KHONG_NOI_HOA_DON = ("Huỷ", "Huy", "Đã huỷ", "Da huy")


def nen_tim_hoa_don(hoa_don_cu, trang_thai=""):
	"""Co dang cong di tim hoa don cho van don nay khong. THUAN.

	Tach rieng khoi nen_noi_hoa_don de ben goi biet co can chay cau truy van
	Sales Invoice hay khong. Nhip van don chay 5 phut mot lan tren ca tram
	don, hoi them mot cau cho moi don la hoi khong can thiet.
	"""
	if str(hoa_don_cu or "").strip():
		return False
	if str(trang_thai or "").strip() in TT_KHONG_NOI_HOA_DON:
		return False
	return True


def nen_noi_hoa_don(hoa_don_cu, si_name, trang_thai=""):
	"""Co duoc lap o hoa_don bang si_name khong. THUAN.

	Ba dieu, phai du ca ba:

	  1. O hoa_don dang TRONG. Da co gia tri thi khong dong toi, du gia tri
	     do khac voi hoa don vua tim thay. Nguoi va may deu co the da gan
	     tay o do, va gan tay thi thang.
	  2. Van don chua dong so.
	  3. Tim duoc mot hoa don that.
	"""
	if not nen_tim_hoa_don(hoa_don_cu, trang_thai):
		return False
	return bool(str(si_name or "").strip())


def _noi_lai_hoa_don(cu, pid, ma_don):
	"""Lap o hoa_don cho van don DA TON TAI khi o do dang trong.

	VI SAO PHAI CO BUOC NAY (chan doan 05/09/2026, issue 201)
	----------------------------------------------------------
	Dem tam ngay lien tu 29/08 toi 05/09: 391 van don, KHONG MOT CAI NAO noi
	duoc hoa don, ke ca nhung don thuc su co hoa don trong he.

	Ly do: o hoa_don truoc day chi duoc gan DUNG MOT LAN, luc tao van don
	moi. Ma nhip van don chay 5 phut mot lan con nhip hoa don chay 30 phut
	mot lan, nen van don gan nhu LUON ra doi truoc hoa don. Luc tao thi
	khong tim thay gi, o de trong, va khong co duong nao quay lai lap.

	Sales goi do la "thieu thong tin ben van don".

	MOT DIEU CAM, doc ky truoc khi sua ham nay
	------------------------------------------
	Ham nay lap DUY NHAT o hoa_don. KHONG duoc dung toi tien_thu_ho.

	Trong ban chan doan dau tien phien nay da de xuat: lap hoa_don xong thi
	tinh lai tien_thu_ho theo hoa don, vi 51 tren 57 van don ngay 05/09 co
	tien thu ho bang 0 va trong nhu la sai. Codex phan doi, va Codex dung.

	Soi lai 42 don co COD bang 0 va co hoa don khop: ca 42 hoa don deu con
	docstatus 0, tuc chua ghi so, nen so con lai tren hoa don mac dinh bang
	tong tien va khong noi len dieu gi. Phuong thuc thanh toan cua chung la
	chuyen khoan 33, OnePay 5, the 2, cong no 1, hang tang 1. Khong mot don
	nao la tien mat. Shipper khong phai thu dong nao la DUNG.

	_thu_khi_giao da chan viec nay tu truoc bang _pt_thu_tien_mat,
	va docstring cua no ghi lai su co 13/08/2026: don chi Hau 700.000 va don
	Oshima 1.480.000 hien trong doi soat COD du khach da chuyen khoan. Tinh
	lai tien_thu_ho theo hoa don la dung lai dung cai bay do, va lan nay tren
	42 don cung mot luc.

	Ca kiem "lap hoa don khong duoc lam doi tien thu ho" trong
	thu_noi_hoa_don_van_don.py dung de chot dieu cam nay lai.
	"""
	if not nen_tim_hoa_don(cu.get("hoa_don"), cu.get("trang_thai")):
		return None
	si_name = frappe.db.get_value(
		"Sales Invoice",
		{"custom_pancake_id": pid, "docstatus": ["<", 2]},
		"name",
	)
	if not nen_noi_hoa_don(cu.get("hoa_don"), si_name, cu.get("trang_thai")):
		return None
	frappe.db.set_value("Van Don", cu.name, "hoa_don", si_name, update_modified=False)
	# Cap nhat luon ban trong tay de doan ma phia duoi khong doc phai gia tri cu.
	# cu co the la Document (duong dong bo) hoac dict (duong cu): Document
	# khong nhan phep gan theo khoa, nen phai tach hai loi ra.
	if hasattr(cu, "set"):
		cu.set("hoa_don", si_name)
	else:
		cu["hoa_don"] = si_name
	nhat_ky.ghi_nhieu(
		"van_don", ma_don, "Van Don", cu.name, "Noi lai hoa don",
		{"hoa_don": (None, si_name)},
	)
	return si_name


@frappe.whitelist()
def dong_bo_pancake(ngay=None):
	"""Keo don Pancake giao trong NGAY ve thanh van don de sales phan shipper.

	Loc theo ngay giao du kien (updateStatus=estimate_delivery_date, moc thoi
	gian phai la UNIX GIAY - truyen ISO thi Pancake tra 0 don ma khong bao
	loi). Bo don da huy (6) va da xoa (7). Chong trung theo pancake_id: don
	đã có thì cập nhật dữ liệu nguồn, giữ phần phân công và đối soát.
	"""
	if not (_la_sales() or _la_ke_toan()):
		frappe.throw("Chỉ sales và kế toán đồng bộ được vận đơn.")
	from frappe.utils.file_lock import LockTimeoutError

	try:
		return _dong_bo_pancake(ngay)
	except LockTimeoutError:
		# v872: lượt kéo tự động đang chạy. Dịch câu lõi thành việc cần làm, giữ lớp lỗi gốc.
		frappe.throw("Máy đang tự kéo đơn (mỗi 5 phút). Chờ khoảng 1 phút rồi bấm Kéo đơn lại.",
			LockTimeoutError)


def _theo_ngay_giao(o, cu, pid):
	"""Áp luật đổi ngày giao; lỗi phải tới savepoint của từng vận đơn.

	Tach rieng khoi vong so sanh chung vi ba le. Mot, quyet dinh phu thuoc
	trang thai van don chu khong chi phu thuoc gia tri lech. Hai, doi ngay
	con keo theo viec go khoi chuyen cu. Ba, day la o duy nhat ma may KHONG
	duoc phep tu quyet trong moi tinh huong.
	"""
	try:
		ngay_moi = _ngay_tu_iso(o.get("estimate_delivery_date"))
		if not ngay_moi:
			return
		ngay_cu = str(cu.get("ngay_giao") or "")[:10]
		if not ngay_cu or ngay_cu == ngay_moi:
			return
		ma = str(o.get("display_id") or pid)
		co_chuyen = bool((cu.get("chuyen") or "").strip() or (cu.get("shipper") or "").strip())
		qua_han = 1 if ngay_cu < nowdate() else 0
		luat = luat_doi_ngay(cu.get("trang_thai"), co_chuyen, qua_han)
		if luat == DOI_NGAY_CHAN:
			nhat_ky.ghi(
				"van_don", ma, "Van Don", cu.name, "don doi ngay giao khi dang giao",
				"ngay_giao", ngay_cu, ngay_moi, can_nguoi_xem=1,
				ghi_chu=("Shipper dang cam hang tren duong nen may KHONG tu doi ngay. "
				         "Nho dieu phoi goi shipper roi tu doi tay."),
			)
			return
		if not luat:
			# Van don da giao xong, khong giao duoc, hoac da huy. Viec xong roi.
			return
		doi = {"ngay_giao": ngay_moi}
		can_xem = 0
		ghi_chu = ""
		if luat == DOI_NGAY_CANH_BAO:
			# Chuyen duoc xep theo NGAY. Don da doi sang ngay khac ma con
			# nam trong chuyen cu thi chuyen do sai, va thu tu diem dung cua
			# ca chuyen sai theo.
			doi["chuyen"] = ""
			doi["thu_tu"] = 0
			can_xem = 1
			if (cu.get("trang_thai") or "").strip() == "Đang giao":
				ghi_chu = ("Van don nay nam o trang thai Dang giao ma ngay giao da "
				           "troi qua, nen may hieu la trang thai bo quen chu khong "
				           "phai nhan vien giao hang dang tren duong. Da doi ngay theo don. "
				           "Nho dieu phoi soat lai trang thai giup.")
			else:
				ghi_chu = ("Don da duoc go khoi chuyen %s vi doi sang ngay khac. "
				           "Nho dieu phoi xep lai tuyen cho ngay moi."
				           % ((cu.get("chuyen") or "").strip() or "(chua dat ten)"))
		frappe.db.set_value("Van Don", cu.name, doi, update_modified=False)
		nhat_ky.ghi(
			"van_don", ma, "Van Don", cu.name, "doi ngay giao theo don",
			"ngay_giao", ngay_cu, ngay_moi, can_nguoi_xem=can_xem, ghi_chu=ghi_chu,
		)
		return True
	except Exception:
		# Hoàn nguyên cả vận đơn nếu lưu ngày lỗi; lượt đồng bộ tiếp tục đơn khác.
		frappe.log_error(frappe.get_traceback(), "van_don: theo ngay giao")
		raise


def _theo_don_huy(o, ly_do=None):
	"""Pancake bao don da huy hoac da xoa thi van don ben minh phai biet.
	ly_do (v1149): lý do Sales chọn khi huỷ đơn trong app, ghi lên vận đơn.

	Khong dung "xoa" bao gio, chi chuyen trang thai va ghi vet - QT-20.
	"""
	try:
		pid = str(o.get("id") or "")
		if not pid:
			return
		# Kiểm thử Sales 11/12 (BL-14): đơn chat tự lấy chưa có vận đơn vẫn phải biết huỷ.
		# Ghi trước khi tìm Van Don, lỗi ở đây không chặn phần vận đơn.
		from vagabond import huy_don_chat

		huy_don_chat.ap_huy_an_toan(o, "van_don")
		cu = frappe.db.get_value(
			"Van Don", {"pancake_id": pid}, ["name", "trang_thai", "chuyen"], as_dict=True
		)
		if not cu:
			return
		cu = frappe.get_doc("Van Don", cu.name, for_update=True)
		ma = str(o.get("display_id") or pid)
		tt = (cu.get("trang_thai") or "").strip()
		if tt in ("Chờ giao", "Chờ khách lấy"):
			frappe.db.set_value(
				"Van Don", cu.name,
				{"trang_thai": "Huỷ", "chuyen": "", "thu_tu": 0,
				 "ly_do_loi": "Đơn đã huỷ: %s" % str(ly_do).strip()[:100] if ly_do else "Đơn đã huỷ trong sổ đơn"},
				update_modified=False,
			)
			nhat_ky.ghi(
				"van_don", ma, "Van Don", cu.name, "huy van don theo don",
				"trang_thai", tt, "Huỷ", can_nguoi_xem=0,
				ghi_chu="Don chua roi tiem nen may tu huy van don.",
			)
			return
		if tt == "Đang giao":
			nhat_ky.ghi(
				"van_don", ma, "Van Don", cu.name, "huy don khi dang giao",
				"trang_thai", tt, "Huỷ", can_nguoi_xem=1,
				ghi_chu=("Shipper dang cam hang tren duong. May KHONG tu huy. "
				         "Nho dieu phoi goi shipper ngay."),
			)
			return
		# Da giao, khong giao duoc, hoac da huy san: khong dung toi.
	except Exception:
		frappe.log_error(frappe.get_traceback(), "van_don: theo don huy")
		raise


def _o_tien(o):
	"""(co o tong, co it nhat mot o da tra) trong phan hoi. Thieu o thi khong duoc hieu la 0."""
	return (any(k in o for k in ("total_price_after_sub_discount", "total_price")),
		any(k in o for k in ("prepaid",) + gia_pancake.O_KENH))


def _giu_truong_thieu(o, moi, co_si):
	"""Thiếu khoá trong phản hồi khác với giá trị rỗng do khách xoá."""
	sa = o.get("shipping_address") or {}
	nguon = {"khach": "bill_full_name", "sdt": "bill_phone_number", "sdt_dat": "bill_phone_number",
		"ghi_chu": "note", "ghi_chu_in": "note_print", "gio_giao": "estimate_delivery_date"}
	for dich, goc in nguon.items():
		if goc not in o:
			moi.pop(dich, None)
	for dich, khoa in {"nguoi_nhan": ("full_name",), "sdt_nhan": ("phone_number",),
		"dia_chi": ("full_address", "address"), "phuong": ("commune_name", "commnue_name")}.items():
		if not any(k in sa for k in khoa):
			moi.pop(dich, None)
	if "tags" not in o:
		for k in ("tag_gio", "buoi", "the_don", "goi_truoc", "chup_truoc"):
			moi.pop(k, None)
	# v1010: None la khong nguon nao biet khach no bao nhieu, xem _thu_cap_nhat.
	if moi.get("tien_thu_ho", 0) is None:
		moi.pop("tien_thu_ho")
	return moi


def _kiem_don_dong_bo(o, pid=None):
	"""Không coi phản hồi lỗi/thiếu items là khách xoá hết món."""
	if not isinstance(o, dict) or not str(o.get("id") or "").strip():
		raise ValueError("Sổ đơn trả đơn thiếu ID; chưa cập nhật vận đơn.")
	if pid is not None and str(o["id"]) != str(pid):
		raise ValueError("Sổ đơn trả sai ID đơn; chưa cập nhật vận đơn.")
	if not str(o.get("status", "")).isdigit():
		raise ValueError("Sổ đơn trả thiếu trạng thái đơn; chưa cập nhật vận đơn.")
	if int(o["status"]) not in BO_QUA_TT:
		if not isinstance(o.get("items"), list) or any(not isinstance(d, dict) for d in o["items"]):
			raise ValueError("Sổ đơn trả thiếu bảng món; chưa cập nhật vận đơn.")
		for d in o["items"]:
			vi = d.get("variation_info")
			try:
				so_luong = float(d.get("quantity"))
			except (TypeError, ValueError):
				raise ValueError("Sổ đơn trả số lượng không hợp lệ; chưa cập nhật vận đơn.")
			if (not isinstance(vi, dict) or not str(vi.get("name") or vi.get("display_id") or "").strip()
				or isinstance(d.get("quantity"), bool) or not math.isfinite(so_luong) or so_luong < 0):
				raise ValueError("Sổ đơn trả dòng món không đầy đủ; chưa cập nhật vận đơn.")
		if not _ngay_tu_iso(o.get("estimate_delivery_date")):
			raise ValueError("Sổ đơn trả thiếu ngày giao; chưa cập nhật vận đơn.")
	return o


def _vong_id(ids, moc):
	"""Đi tiếp sau ID đã thử, rồi quay vòng; lỗi một ID không giữ cả hàng."""
	ids = sorted(set(ids))
	return [pid for pid in ids if pid > moc] + [pid for pid in ids if pid <= moc]


def loi_tam_pancake(ma_http):
	"""THUẦN: Pancake bận hay mất mạng (nhịp sau tự hết), không phải lỗi của riêng đơn đó."""
	return ma_http is None or ma_http == 429 or ma_http >= 500


def vi_sao_khong_doc(ma_http, e):
	"""THUẦN: lý do ngắn, không chứa địa chỉ gọi."""
	if ma_http is None:
		return "không gọi được sổ đơn (%s)" % type(e).__name__
	if ma_http != 200:
		return "Sổ đơn trả mã %d" % ma_http
	return str(e)[:140] if type(e) is ValueError else "Sổ đơn trả dữ liệu không đọc được"


def loi_can_ghi(loi):
	"""THUẦN: (lỗi ghi ngay, lỗi đơn cũ ghi thưa) từ danh sách lỗi một lượt kéo.

	v1214: vài đơn đã quá ngày giao mà Vận đơn vẫn để mở, Pancake không trả thông tin nữa, nên cứ đọc lại là lỗi, ngày nào
	cũng thêm dòng. Đơn cũ thì một dòng mỗi 24 giờ, kèm mã để Sales đóng; Pancake bận lúc đọc đơn cũ thì bỏ, vòng sau đọc lại."""
	ngay, cu = [], []
	for x in loi or []:
		if not x.get("qua_han"):
			ngay.append(x)
		elif not x.get("tam"):
			cu.append(x)
	return ngay, cu


def _doc_hang_doi(ids, khoa, ttl, gioi_han, han, c, k, bang, loi, qua_han=False):
	"""Giới hạn lượt HTTP, trả số đã đọc riêng với số chưa tới lượt.

	Đây là số của MỘT lượt, không phải số đơn đã hoàn tất trong cả vòng.
	Đơn cũ vẫn mở sau khi đọc là hợp lệ; không tự đóng để làm đẹp hàng đợi.
	"""
	moc = str(cache_get(khoa) or "")
	ids = _vong_id(ids, moc)
	kq = {"can_kiem": len(ids), "da_thu": 0, "doc_duoc": 0, "loi_doc": 0, "chua_kiem": len(ids), "moc_cu": moc, "moc_moi": moc}
	for pid in ids:
		con_giay = han - time.monotonic()
		if kq["da_thu"] >= gioi_han or con_giay <= 0:
			break
		kq["da_thu"] += 1
		# Khoá file ở caller dùng chung cho cron và nút tay. Tiến sau mỗi
		# lần thử, kể cả lỗi; không để một HTTP lỗi chiếm mọi lượt sau.
		cache_set(khoa, pid, ttl)
		kq["moc_moi"] = pid
		ma_http = None
		try:
			r = _mang().get("%s/shops/%s/orders/%s" % (PANCAKE, c.pancake_shop_id, pid),
				params={"api_key": k}, timeout=min(TIMEOUT, 5, con_giay))
			ma_http = r.status_code
			if r.status_code != 200:
				raise ValueError("Sổ đơn chưa trả đơn thành công.")
			body = r.json()
			if isinstance(body, dict) and body.get("success") is False:
				raise ValueError("Sổ đơn chưa trả đơn thành công.")
			bang[pid] = _kiem_don_dong_bo(body.get("data") if isinstance(body, dict) else None, pid)
			kq["doc_duoc"] += 1
		except Exception as e:
			kq["loi_doc"] += 1
			# Không đưa exception mạng ra ngoài vì URL có thể chứa API key: chỉ mã HTTP, tên lớp lỗi, hoặc câu của chính app.
			loi.append({"ma_don": pid, "loi": "Chưa đọc được đầy đủ đúng đơn; giữ dữ liệu cũ, thử lại.",
				"vi_sao": vi_sao_khong_doc(ma_http, e), "tam": loi_tam_pancake(ma_http), "qua_han": bool(qua_han)})
	kq["chua_kiem"] = len(ids) - kq["da_thu"]
	return kq


def _bo_sung_don_da_co(ds, ngay, c, k, loi, doi_chieu=None, den=None):
	"""#237/93405: 1.325 đơn quá hạn không được đứng trước ngày Sales xem.

	Hai hàng có cursor riêng. Ngày đang xem được ưu tiên 16 lượt/12 giây;
	quá hạn được dành sức chứa 4 lượt và 3 giây nếu cả hai hàng còn việc.
	Phần ngày không dùng hết được nhường lại cho quá hạn, tổng tối đa20 lượt.
	Hạn thời gian là hạn bắt đầu request; timeout mạng cũng bị giới hạn theo
	phần còn lại. Không coi đây là hạn cứng cho toàn bộ giao dịch/mạng.

	v745: den là ngày cuối của khúc nhiều ngày (so_don.dong_bo_xa). Hàng đối
	chiếu đọc lại theo ID MỌI vận đơn trong cả khúc, không chỉ ngày đầu: đơn đã
	dời ra ngoài cửa sổ kéo thì danh sách Pancake không còn trả về nữa.
	"""
	if not isinstance(ds, list):
		raise ValueError("Sổ đơn trả sai danh sách đơn.")
	bang, loi_id = {}, set()
	for o in ds:
		pid = str(o.get("id") or "") if isinstance(o, dict) else ""
		try:
			_kiem_don_dong_bo(o)
			if pid in bang and bang[pid] != o:
				raise ValueError("Hai bản khác nhau của cùng đơn; cần đồng bộ lại.")
			if pid not in loi_id:
				bang[pid] = o
		except ValueError as e:
			bang.pop(pid, None)
			loi_id.add(pid)
			loi.append({"ma_don": pid, "loi": str(e)})
	ngay = str(ngay)
	hom_nay = nowdate()
	loc = {"trang_thai": ["in", ["Chờ giao", "Đang giao", "Chờ khách lấy"]],
		"pancake_id": ["is", "set"]}
	def lay_ids(dieu_kien):
		cu = frappe.get_all("Van Don", filters={**loc, "ngay_giao": dieu_kien},
			fields=["pancake_id"], limit_page_length=0)
		return {str(d.pancake_id).strip() for d in cu if d.pancake_id} - set(bang) - loi_id
	nhieu_ngay = bool(den) and str(den) > ngay
	trong_ngay = lay_ids(["between", [ngay, str(den)]] if nhieu_ngay else ngay)
	# Xem một ngày khác không chen vào tiến độ hàng quá hạn của cron hôm nay.
	qua_han = (lay_ids(["<", hom_nay]) - trong_ngay) if ngay == hom_nay else set()
	if qua_han:
		from vagabond import cua_don

		if not cua_don.doc_pancake():
			# v1350: vận đơn cũ từ trước đợt chép đơn về ERP không còn nơi nào để hỏi lại; người đóng tay trên Vận đơn.
			qua_han = {x for x in qua_han if cua_don.la_ma(x)}
	bat_dau = time.monotonic()
	khoa = "van_don_237_v2:" + str(c.pancake_shop_id) + ":"
	kq_ngay = _doc_hang_doi(trong_ngay, khoa + "ngay:" + ngay + ((".." + str(den)) if nhieu_ngay else ""), 30 * 86400,
		16 if qua_han else 20, bat_dau + (12 if qua_han else 15), c, k, bang, loi)
	# Không gắn ngày/TTL cho cursor quá hạn. Frappe Redis set_value nhận
	# expires_in_sec=None: qua nửa đêm vẫn tiếp tục đúng vòng đang đọc.
	kq_cu = _doc_hang_doi(qua_han, khoa + "qua_han", None,
		20 - kq_ngay["da_thu"], max(bat_dau + 15, time.monotonic() + 3) if qua_han else bat_dau,
		c, k, bang, loi, qua_han=True)
	if doi_chieu is not None:
		doi_chieu.update(ngay=kq_ngay, qua_han=kq_cu)
	return list(bang.values())


KHOA_PANCAKE = "vagabond_van_don_pancake"
# v872: lịch 5 phút chờ khoá tối đa ngần này giây rồi bỏ lượt êm (lượt sau kéo lại).
CHO_KHOA_LICH = 20
# Bỏ lượt liền nhau tới ngần này lần (khoảng 20 phút không kéo được) thì ghi MỘT dòng Error Log.
BAO_KHI_BO_LIEN = 4
KHOA_DEM_BO_LUOT = "vgb_van_don_bo_luot"


def _khoa_pancake(cho):
	"""v872: khoá chung của mọi lượt kéo đơn Pancake về Van Don (lịch 5 phút, lịch đơn xa, nút tay).

	Cùng tệp khoá sites/<site>/locks/vagabond_van_don_pancake.lock với frappe filelock (đường cũ),
	nhưng KHÔNG ghi Error Log "Filelock: Failed to aquire" mỗi lần bận: khoá bận ở đây là chuyện
	bình thường (hai lịch chạy chồng), không phải lỗi. Ngày 16/12/2026 có 34 dòng như vậy, cộng
	15 dòng LockTimeoutError của lịch 5 phút đụng lịch đơn xa phút 18, 48.
	Bận quá `cho` giây thì ném frappe LockTimeoutError như cũ để người gọi tự quyết."""
	import contextlib
	import os

	from filelock import FileLock, Timeout
	from frappe.utils import get_site_path
	from frappe.utils.file_lock import LockTimeoutError

	@contextlib.contextmanager
	def _giu():
		k = FileLock(os.path.abspath(get_site_path("locks", KHOA_PANCAKE + ".lock")), timeout=cho)
		try:
			k.acquire()
		except Timeout as e:
			raise LockTimeoutError("Khoá %s đang bận (lượt kéo đơn khác đang chạy)." % KHOA_PANCAKE) from e
		try:
			yield
		finally:
			k.release()

	return _giu()


def _dong_bo_pancake(ngay=None, den=None, cho=1):
	# Cùng khoá giữa cron và nút tay; savepoint từng đơn bảo vệ cả ngày lẫn bảng món.
	# v745: den là ngày cuối của một khúc nhiều ngày (so_don.dong_bo_xa kéo đơn xa).
	# v872: cho là số giây chờ khoá (lịch 5 phút chờ lâu hơn nút tay).
	# v1047: lưu xong đơn nào nhả khoá đơn đó. Trước đây một giao dịch ôm cả lượt, người bấm Gán người giao
	# hay Giao xong phải chờ tới khi mọi đơn trong lượt kéo xong (đo 25/12/2026: 25 tới 50 giây).
	with _khoa_pancake(cho):
		try:
			don = []
			ra = _dong_bo_pancake_ruot(ngay, den, don=don, nha_khoa=frappe.db.commit)
			frappe.db.commit()
		except Exception:
			# Lùi hẳn, không lùi về điểm lưu: điểm lưu đặt trước vòng đơn đã mất sau lần commit đầu.
			frappe.db.rollback()
			raise
		# v964: mọi đơn thành đơn đặt trước ERP. Chạy sau khi Vận đơn đã lưu, hỏng ở đây không mất Vận đơn.
		try:
			from vagabond import don_ve_erp

			don_ve_erp.dong_bo(don)
		except Exception:
			frappe.db.rollback()
			frappe.log_error(title="Đơn đặt trước ERP: lượt đồng bộ", message=frappe.get_traceback())
		return ra


def _keo_don_giao(c, k, dau, cuoi, loi):
	"""Đơn giao trong khoảng, từ Pancake và sổ đơn ERP. v965: Pancake hỏng thì đơn nằm trong ERP vẫn sang
	Vận đơn; đơn Pancake vắng ở lượt này không bị coi là huỷ (hàng đối chiếu theo mã lo)."""
	from vagabond import cua_don

	try:
		return _keo_don(c, k, "estimate_delivery_date", dau, cuoi)
	except Exception:
		erp = cua_don.tim({"updateStatus": "estimate_delivery_date", "startDateTime": dau, "endDateTime": cuoi}) if cua_don.co_don() else []
		if not erp:
			raise
		frappe.log_error(frappe.get_traceback().replace(k, "***"), "van_don: dong bo Pancake")
		loi.append({"ma_don": "", "loi": "Sổ đơn chưa trả dữ liệu. Lượt này chỉ lấy đơn nằm trong ERP."})
		return erp


def _quay_da_thu(ds):
	"""v1010: {mã đơn: khoản quầy đã thu hộ}, để nhân viên giao hàng không thu khách lần hai."""
	from vagabond import thu_ho_quay

	return thu_ho_quay.da_thu_theo_don([o.get("id") for o in ds])


def _web_da_tra(ds):
	"""v1010: {ma don: so khach da tra online tren ban ghi don web}."""
	from vagabond import thanh_toan_web

	return thanh_toan_web.da_tra_online([o.get("id") for o in ds])


def _thu_khi_giao(o, si, thu, web=0):
	"""Tien nhan vien giao hang phai thu cua mot don. MOT phep cho moi duong ghi `tien_thu_ho`: nhip dong bo
	(don moi, don da co) va lap van don tay. Bon nguon, thieu nguon nao cung khong duoc hieu la 0:

	  o     don Pancake hay don so ERP, co the rong hoac thieu o tien
	  si    hoa don, co the chua co
	  thu   khoan quay da thu ho (thu_ho_quay.da_thu_theo_don)
	  web   so khach da tra online tren don web

	Khach da chuyen khoan thi KHONG thu gi, du hoa don con nhap va so con no van bang tong: so con no chi ve 0
	khi hoa don ghi so VA co but toan thu tien, ca hai xay ra sau luc giao. Bat duoc 13/08/2026: hai don doi
	thu lai du khach da chuyen khoan (Sales bao).

	v1010 (anh Viet 24/12/2026): khach coc mot phan thi thu DUNG phan con lai. Tra None khi khong nguon nao
	cho biet khach no bao nhieu."""
	o, thu = dict(o or {}), thu or {}
	co_tong, co_tra = _o_tien(o)
	if not co_tong:
		if not si:
			return None
		o["total_price_after_sub_discount"] = flt(si.get("grand_total"))
	moc = max(flt(web), flt(thu.get("moc")))
	pt = (si.get("vgb_pt_thanh_toan") or "").strip() if si else ""
	if o.get("hang_tang") and pt and pt != "Hàng tặng":
		# Bị từ chối tặng, Sales đổi hoá đơn sang cách trả khác: đơn thành đơn bán, phải thu như thường.
		o["con_thu"] = max(0.0, gia_pancake.tong_khach_tra(o) - gia_pancake.da_tra(o))
	# Hoa don mang dung cach quay thu (vi du the) chi noi ve khoan quay cam: don tang tien thi phan them van
	# phai thu. Sales da chon cach tra khac khong phai tien mat thi theo Sales.
	if pt and pt != thu.get("pt") and _pt_thu_tien_mat(pt) is False and not _may_dien_theo_coc(o, si, web if co_tra else moc):
		# May dien ma khong noi nao biet khach da tra bao nhieu: co the la khoan coc, khong doan la het no.
		return None if not co_tra and moc <= 0 and cint(si.get("vgb_pt_do_may")) and pt != "Hàng tặng" else 0.0
	if thu:
		from vagabond import thu_ho_quay

		con = thu_ho_quay.con_sau_quay(o, thu)
		if not co_tra:
			# `moc` la tong khach da tra tinh toi luc quay thu, gom ca khoan coc ma phan hoi nay thieu.
			con = min(con, max(0.0, gia_pancake.tong_khach_tra(o) - moc))
	else:
		con = gia_pancake.con_phai_thu(o, web)
	if si and cint(si.get("docstatus")):
		# Da ghi so thi so con no la that (ke toan ghi thu trong ERP khong sua don Pancake). Don tang tien sau
		# khi ghi so thi phan tang chua nam trong hoa don.
		from vagabond.hach_toan_ban import con_no_ke_ca_doi_tac

		tang = max(0.0, gia_pancake.tong_khach_tra(o) - flt(si.get("grand_total")))
		con = min(con, max(0.0, con_no_ke_ca_doi_tac(si)) + tang)
	return con


def _thu_cap_nhat(o, si, thu, web, dang_ghi):
	"""Van don da co. Phan hoi thieu o tien thi so tinh duoc la muc tran (co the thieu khoan coc), nen chi duoc
	ha so dang ghi, khong nang. None la giu so dang ghi."""
	con = _thu_khi_giao(o, si, thu, web)
	return con if con is None or all(_o_tien(o)) else min(con, flt(dang_ghi))


def cap_nhat_thu(o):
	"""v1162: số tiền trên đơn vừa đổi thì số phải thu khi giao đổi NGAY trong cùng giao dịch, không chờ nhịp đồng bộ: chờ thì
	nhân viên giao hàng còn thấy số cũ và thu khách lần hai; bấm Đã giao trước nhịp đó thì số cũ nằm lại luôn (QA #1154).
	Đẩy cả mốc sửa: ai đang cầm bản vận đơn cũ mà lưu thì bị báo tải lại, không ghi đè số mới."""
	pid = str(o.get("id") or "")
	v = frappe.db.get_value("Van Don", {"pancake_id": pid, "trang_thai": ["not in", ["Đã giao", "Huỷ"]]}, ["name", "tien_thu_ho", "shipper", "ma_don", "ban_chup"], as_dict=True, for_update=True) if pid else None
	if not v:
		return
	si = frappe.db.get_value("Sales Invoice", {"custom_pancake_id": pid, "docstatus": ["<", 2]}, COT_HOA_DON_THU, as_dict=True)
	con = _thu_cap_nhat(o, si, _quay_da_thu([o]).get(pid.upper()), _web_da_tra([o]).get(pid.upper(), 0), v.tien_thu_ho)
	if con is None or abs(flt(con) - flt(v.tien_thu_ho)) < 1:
		return
	frappe.db.set_value("Van Don", v.name, "tien_thu_ho", con)
	nhat_ky.ghi_nhieu("van_don", str(o.get("display_id") or pid), "Van Don", v.name, "Ghi khách đã trả", {"tien_thu_ho": (v.tien_thu_ho, con)})
	_tra_loi_tien(v.name, v.shipper, v.ma_don, v.ban_chup, con)


def _thu_theo_hoa_don(o, si, pid):
	"""Tien thu khi lap van don tay tu hoa don: cung mot phep voi nhip dong bo, ke ca khi khong doc duoc Pancake."""
	ma, don = str(pid or "").upper(), [{"id": pid}]
	web, quay = (_web_da_tra(don).get(ma, 0), _quay_da_thu(don).get(ma)) if ma else (0, None)
	con = _thu_khi_giao(o, si, quay, web)
	if con is None:
		frappe.throw("Chưa đọc được đơn trong sổ đơn nên chưa biết khách còn nợ bao nhiêu. Chờ một phút rồi lập lại, hoặc gõ số "
			"tiền thu hộ. Khách đã trả đủ thì chọn lại phương thức thanh toán trên hoá đơn rồi lập vận đơn.")
	return con


def con_phai_thu_luc_nay(pid):
	"""Khach con phai tra bao nhieu theo don NGAY LUC NAY, cung mot phep voi nhip dong bo. Cho man Thu tai quay
	(v1024): don tang tien sau khi quay thu hay sau khi khach tra online thi van con phan phai thu. None khi
	khong doc du o tien cua dung don do."""
	pid = str(pid or "").strip().upper()
	o = _don_pancake(pid) if pid else {}
	if str(o.get("id") or "").upper() != pid or not all(_o_tien(o)):
		return None
	si = frappe.db.get_value("Sales Invoice", {"custom_pancake_id": pid, "docstatus": ["<", 2]}, COT_HOA_DON_THU, as_dict=True)
	return _thu_khi_giao(o, si, _quay_da_thu([o]).get(pid), _web_da_tra([o]).get(pid, 0))


def _thu_don_moi(o, si, thu, web):
	"""Van don moi khong co so cu de giu: khong biet khach no bao nhieu thi hoan toi nhip sau, khong ghi 0."""
	con = _thu_khi_giao(o, si, thu, web)
	if con is None:
		frappe.throw("Sổ đơn trả đơn thiếu số tiền. Máy thử lại ở nhịp sau, chưa tạo vận đơn.")
	return con


def _khach_tu_lay(o):
	return str(o.get("received_at_shop") or "").lower() in ("true", "1")


def _dong_bo_pancake_ruot(ngay=None, den=None, don=None, nha_khoa=None):
	"""Ruot cua dong_bo_pancake, khong kiem quyen - de scheduler goi duoc.

	v745: den (tuỳ chọn) kéo cả khúc từ ngay tới hết ngày den trong MỘT lượt
	hỏi Pancake. Đơn đã có trong Van Don vẫn đi đúng luật đổi ngày, huỷ.
	v964: don (danh sách rỗng của bên gọi) nhận nguyên các đơn vừa đọc, cho don_ve_erp.
	v1047: nha_khoa (hàm commit của bên gọi) chạy trước mỗi đơn, chốt đơn vừa xong. Bỏ trống thì cả lượt
	nằm trong giao dịch của bên gọi (ca bench)."""
	from vagabond import cua_don

	ngay = str(ngay or nowdate())
	c = cfg()
	k = key(c, "pancake_api_key")
	if not (k and c.pancake_shop_id):
		frappe.throw("Chưa đọc được sổ đơn cũ vì thiếu khoá trong Cài đặt. Báo quản trị hệ thống.")

	dau, cuoi = _khoang_unix(ngay)
	if den and str(den) > ngay:
		cuoi = _khoang_unix(str(den))[1]
	loi, doi_chieu = [], {}
	try:
		ds = _bo_sung_don_da_co(_keo_don_giao(c, k, dau, cuoi, loi), ngay, c, k, loi, doi_chieu,
			den=den if den and str(den) > ngay else None)
	except Exception:
		frappe.log_error(frappe.get_traceback().replace(k, "***"), "van_don: dong bo Pancake")
		frappe.throw("Sổ đơn chưa trả dữ liệu. Thử lại sau ít phút.")

	if don is not None:
		don.extend(ds)
	them, da_co, bo_qua, lam_moi, noi_hd = 0, 0, 0, 0, 0
	da_quay, da_web = _quay_da_thu(ds), _web_da_tra(ds)
	for o in ds:
		if nha_khoa:
			nha_khoa()
		frappe.db.savepoint("van_don_mot_don")
		dem_cu = (them, da_co, bo_qua, lam_moi, noi_hd)
		try:
			if cua_don.la_ma(o.get("id")):
				# v1162: khoá đơn rồi vận đơn, cùng thứ tự với lúc ghi tiền và lúc bấm Đã giao. Danh sách đọc từ đầu lượt
				# có thể cũ hơn khoản khách vừa trả; ghi theo bản cũ là nhân viên giao hàng thu khách lần hai.
				o = cua_don.ban_moi(o)
				ma_o = str(o.get("id") or "").upper()
				da_quay[ma_o], da_web[ma_o] = _quay_da_thu([o]).get(ma_o), _web_da_tra([o]).get(ma_o, 0)
			if cint(o.get("status")) in BO_QUA_TT:
				bo_qua += 1
				# Truoc 19/08/2026 cho nay bo qua HOAN TOAN, ke ca khi ben minh
				# da co van don. Hau qua: khach huy don tren Pancake ma shipper
				# van thay don cho giao, van xep tuyen, van chay di giao mot don
				# khong con ton tai.
				_theo_don_huy(o)
				continue
			pid = str(o.get("id") or "")
			if not pid:
				bo_qua += 1
				continue
			cu = frappe.db.get_value(
				"Van Don", {"pancake_id": pid},
				# Phai doc DU moi truong se so sanh ben duoi. Thieu mot truong la
				# lan nao chay cung thay "khac" roi ghi lai ca don, 5 phut mot lan
				# (bat duoc 10/08/2026: thieu buoi, goi_truoc, chup_truoc nen
				# 12/15 don bi ghi lai moi vong du khong ai sua gi).
				[
					"name", "trang_thai", "tag_gio", "phuong", "ghi_chu_in", "the_don",
					"khach", "sdt", "nguoi_nhan", "sdt_nhan",
					"buoi", "goi_truoc", "chup_truoc",
					"dia_chi", "gio_giao", "ghi_chu", "tien_thu_ho",
					# hoa_don KHONG nam trong vong so sanh chung (moi khong bao
					# gio sinh ra o nay), doc ve chi de biet o dang trong hay da
					# co ma quyet dinh co noi lai khong. Xem nen_noi_hoa_don.
					"hoa_don",
					# Ba o duoi day KHONG nam trong vong so sanh chung ma danh
					# rieng cho luat doi ngay giao, xem luat_doi_ngay().
					"ngay_giao", "chuyen", "shipper",
				],
				as_dict=True,
			)
			if cu:
				cu = frappe.get_doc("Van Don", cu.name, for_update=True)
				da_co += 1
				# Van don da ton tai ma o hoa don con trong thi noi lai o day.
				# Doc dau ham _noi_lai_hoa_don de biet vi sao phai co buoc nay.
				if _noi_lai_hoa_don(cu, pid, str(o.get("display_id") or pid)):
					noi_hd += 1
				# Don da keo ve van phai bam theo Pancake: khach doi dia chi, doi
				# gio, them bot banh, chuyen khoan truoc... deu phai sang day
				# (Loan Anh 10/08/2026). KHONG dung toi nhung gi sales va shipper
				# da dat: shipper, chuyen, trang thai, anh giao, doi soat.
				if cu.trang_thai in ("Chờ giao", "Đang giao", "Chờ khách lấy"):
					si_cu = frappe.db.get_value(
						"Sales Invoice",
						{"custom_pancake_id": pid, "docstatus": ["<", 2]},
						COT_HOA_DON_THU,
						as_dict=True,
					)
					sa2 = o.get("shipping_address") or {}
					moi = _tu_pancake(o)
					moi["dia_chi"] = (sa2.get("full_address") or sa2.get("address") or "").strip()
					moi["gio_giao"] = _gio_tu_iso(o.get("estimate_delivery_date"))
					moi["ghi_chu"] = (o.get("note") or "").strip()
					moi["tien_thu_ho"] = _thu_cap_nhat(o, si_cu, da_quay.get(pid.upper()), da_web.get(pid.upper(), 0), cu.get("tien_thu_ho"))
					_giu_truong_thieu(o, moi, bool(si_cu))
					if "received_at_shop" in o:
						moi.update(so_don_thuan.theo_cach_nhan(cu, _khach_tu_lay(o)))
						if cu.get("diem_pickup"):
							from vagabond import so_don

							moi.update(so_don_thuan.theo_diem_lay(cu.as_dict(), moi, so_don._ds_diem()))
					# NGAY GIAO di duong rieng, khong tha vao vong so sanh chung.
					# Vong chung chi biet "khac thi ghi de", ma ngay giao thi tuy
					# trang thai van don moi biet duoc phep de hay khong.
					doi_ngay = _theo_ngay_giao(o, cu, pid)
					if doi_ngay:
						lam_moi += 1
					doi = {}
					for k2, v2 in moi.items():
						if not cu.meta.has_field(k2):
							continue
						if k2 == "tien_thu_ho":
							if abs(flt(cu.get(k2)) - flt(v2)) >= 1:
								doi[k2] = v2
							continue
						if k2 in ("goi_truoc", "chup_truoc"):
							if cint(cu.get(k2)) != cint(v2):
								doi[k2] = v2
							continue
						if str(cu.get(k2) or "").strip() != str(v2 or "").strip():
							doi[k2] = v2
					if doi:
						frappe.db.set_value("Van Don", cu.name, doi, update_modified=False)
						if "tien_thu_ho" in doi:
							_tra_loi_tien(cu.name, cu.get("shipper"), cu.get("ma_don"), cu.get("ban_chup"), doi["tien_thu_ho"])
						if not doi_ngay:
							lam_moi += 1
						nhat_ky.ghi_nhieu(
							"van_don", str(o.get("display_id") or pid), "Van Don",
							cu.name, "sua theo don",
							{k3: (cu.get(k3), v3) for k3, v3 in doi.items()},
						)
					# Bang mon: khach them banh hay doi loi chuc thi ghi lai.
					mon_moi = _mon_tu_pancake(o)
					if _mon_khac(cu.name, mon_moi):
						_ghi_mon(cu.name, mon_moi)
						if not doi and not doi_ngay:
							lam_moi += 1
				# Don keo ve truoc luc co bang mon thi nap bu ngay o day.
				elif not frappe.db.exists("Van Don Mon", {"parent": cu.name}):
					_ghi_mon(cu.name, _mon_tu_pancake(o))
				continue
			sa = o.get("shipping_address") or {}
			if _khach_tu_lay(o):
				kenh = "Khách tự lấy"
			else:
				kenh = "Shipper nội bộ"
			si = frappe.db.get_value(
				"Sales Invoice",
				{"custom_pancake_id": pid, "docstatus": ["<", 2]},
				COT_HOA_DON_THU,
				as_dict=True,
			)
			moi_vd = frappe.get_doc(
				dict(
					{
						"doctype": "Van Don",
						"hoa_don": si.name if si else None,
						"ma_don": str(o.get("display_id") or pid),
						"dia_chi": (sa.get("full_address") or sa.get("address") or "").strip(),
						"ngay_giao": _ngay_tu_iso(o.get("estimate_delivery_date")),
						"gio_giao": _gio_tu_iso(o.get("estimate_delivery_date")),
						"kenh": kenh,
						"cach_nhan": so_don_thuan.TU_LAY if _khach_tu_lay(o) else so_don_thuan.GIAO_TAN_NOI,
						"tien_thu_ho": _thu_don_moi(o, si, da_quay.get(pid.upper()), da_web.get(pid.upper(), 0)),
						"ghi_chu": (o.get("note") or "").strip(),
						"pancake_id": pid,
					},
					**_tu_pancake(o)
				)
			)
			moi_vd.insert(ignore_permissions=True)
			mon = _mon_tu_pancake(o)
			if mon:
				_ghi_mon(moi_vd.name, mon)
			them += 1
		except Exception:
			frappe.db.rollback(save_point="van_don_mot_don")
			them, da_co, bo_qua, lam_moi, noi_hd = dem_cu
			ma = str(o.get("display_id") or o.get("id") or "")
			loi.append({"ma_don": ma, "loi": "Chưa lưu được vận đơn; đã trả lại dữ liệu trước lần sửa này."})
			frappe.log_error(frappe.get_traceback().replace(k, "***"), "van_don: lưu đơn " + ma)
	for nhom, thong_ke in doi_chieu.items():
		if thong_ke["can_kiem"]:
			nhat_ky.ghi("van_don", "Đối chiếu " + ngay, "Van Don", "",
				"đối chiếu " + ("ngày đang xem" if nhom == "ngay" else "quá hạn"),
				moi=json.dumps(thong_ke, ensure_ascii=False, separators=(",", ":")),
				ghi_chu="Số của lượt này, không phải tiến độ hoàn tất cả hàng đợi. Đơn còn mở sẽ được đọc lại ở vòng sau.")
	return {"them": them, "da_co": da_co, "lam_moi": lam_moi, "bo_qua": bo_qua,
		"noi_hoa_don": noi_hd, "tong": len(ds), "ngay": str(ngay), "loi": loi, "doi_chieu": doi_chieu}


def dong_bo_tu_dong():
	"""Scheduler goi 5 phut mot lan: keo don hom nay va ngay mai.

	Khach sua don tren Pancake luc nao cung duoc, nen ben app phai tu bam
	theo chu khong doi sales bam nut (Loan Anh 10/08/2026). Ngay mai cung
	keo vi sales chot don giao hom sau tu chieu hom truoc.
	"""
	from frappe.utils.file_lock import LockTimeoutError

	for ngay in (nowdate(), add_days(nowdate(), 1)):
		try:
			ra = _dong_bo_pancake(ngay, cho=CHO_KHOA_LICH)
			moi, cu = loi_can_ghi(ra.get("loi"))
			if moi:
				frappe.log_error(frappe.as_json(moi), "van_don: đơn cần đồng bộ lại")
			if cu:
				from vagabond import loi_gian

				loi_gian.ghi("van_don: đơn cũ không đọc được từ sổ đơn", frappe.as_json(cu), gio=24, fr=frappe)
		except LockTimeoutError:
			# v872: lượt khác (lịch đơn xa phút 18, 48 hay nút tay) đang giữ khoá. Bỏ lượt này, 5 phút
			# sau kéo lại; chỉ báo khi bỏ liền nhiều lượt (khoá kẹt thật).
			_dem_bo_luot(bo=True)
			return
		except Exception:
			frappe.log_error(frappe.get_traceback(), "van_don: dong bo tu dong %s" % ngay)
	_dem_bo_luot(bo=False)


def dem_bo_luot_moi(cu, bo):
	"""v872 THUẦN: số lượt bỏ liền nhau sau lượt này, và có phải ghi Error Log không.
	Chỉ báo đúng một lần khi chạm BAO_KHI_BO_LIEN; kéo được thì về 0."""
	if not bo:
		return 0, False
	moi = max(0, cint(cu)) + 1
	return moi, moi == BAO_KHI_BO_LIEN


def _dem_bo_luot(bo):
	try:
		ca = frappe.cache()
		moi, bao = dem_bo_luot_moi(ca.get_value(KHOA_DEM_BO_LUOT), bo)
		ca.set_value(KHOA_DEM_BO_LUOT, moi, expires_in_sec=86400)
	except Exception:
		return
	if bao:
		frappe.log_error(title="van_don: khoa keo don Pancake bi giu lien tuc",
			message="Lịch kéo đơn 5 phút đã bỏ %d lượt liền vì khoá %s đang bị giữ (khoảng %d phút chưa "
			"kéo được đơn hôm nay, ngày mai). Xem lịch so_don.dong_bo_xa hoặc tác vụ nền đang treo."
			% (moi, KHOA_PANCAKE, moi * 5))


TRUONG_DS = [
	"name", "creation", "ma_don", "khach", "sdt", "dia_chi", "gio_giao", "trang_thai",
	"kenh", "cach_nhan", "shipper", "diem_pickup", "nguoi_trao", "tien_thu_ho", "phi_giao", "anh_giao", "booking_id", "tracking_url",
	"ly_do_loi", "chuyen", "da_doi_soat", "nguoi_nhan", "sdt_nhan",
	"tag_gio", "buoi", "phuong", "the_don", "goi_truoc", "chup_truoc", "ghi_chu_in",
	"thu_tu", "gio_du_kien", "km_chang", "tre_khung_gio", "lat", "lng",
	# Dieu chuyen kho noi bo (04/09/2026). Phai nam trong danh sach nay thi
	# dong tren man Van don moi bay duoc chieu di va dieu kien bao quan; thieu
	# thi lai quay ve canh chi thay ten kho nhan tro tren nhu truoc.
	"la_dieu_chuyen", "chung_tu_goc", "tt_chung_tu", "kho_xuat", "kho_nhan",
	"dia_chi_lay", "nguoi_giao", "sdt_giao", "so_kien", "bao_quan", "phut_ngoai_lanh",
	# Khách xác nhận trước khi giao (hoi_truoc_giao.gan tính thành ô xn rồi bỏ ô thô).
	"ngay_giao", "don_si", "don_event",
] + list(hoi_truoc_giao_thuan.O_DOC)


@frappe.whitelist()
def danh_sach(ngay=None, trang_thai=None, phuong=None, tag_gio=None, buoi=None,
	chuyen=None, shipper=None, chua_gan=None):
	"""Danh sach van don theo ngay, loc them theo phuong / khung gio / buoi /
	chuyen de sales xep tuyen. Shipper (khong phai sales) chi thay don da
	phan cong cho minh."""
	_kiem_quyen_xem()
	loc = {"ngay_giao": ngay or nowdate()}
	for truong, gt in (("trang_thai", trang_thai), ("phuong", phuong),
		("tag_gio", tag_gio), ("buoi", buoi), ("chuyen", chuyen), ("shipper", shipper)):
		if gt:
			loc[truong] = gt
	if cint(chua_gan):
		loc["shipper"] = ["in", ["", None]]
	if not _chi_shipper():
		# Người giao vẫn thấy mọi tờ đã phân công cho mình, kể cả vận đơn kho cũ.
		loc = loc_don_khach(loc)
	ds = frappe.get_all(
		"Van Don",
		filters=loc,
		fields=TRUONG_DS,
		order_by="thu_tu asc, tag_gio asc, gio_giao asc, creation asc",
		limit_page_length=0,
	)
	if _chi_shipper():
		# Anh Viet 03/08/2026: man hinh shipper chi hien dung don duoc phan cong,
		# khong hien don chua ai nhan nua cho do roi.
		toi = frappe.session.user
		ds = [d for d in ds if d.shipper == toi]
	_gan_tom_tat_mon(ds)
	lay = [d for d in ds if so_don_thuan.hen_tu_lay(d)]
	if lay:
		ghi_chu = dict(frappe.get_all("Van Don", filters={"name": ["in", [d.name for d in lay]]}, fields=["name", "ghi_chu"], as_list=True, limit_page_length=0))
		cua = _diem_hen()
		for d in lay:
			d["diem_hen"] = cua(dict(d, ghi_chu=ghi_chu.get(d.name)))
	return _gan_xn(ds)


def _diem_hen():
	"""Hàm đọc cửa hàng khách hẹn lấy theo ĐƠN, để bảng phân công đưa đúng nơi lên đầu và hỏi lại khi chọn nơi khác."""
	from vagabond import so_don

	ds = so_don._ds_diem()
	return lambda d: so_don_thuan.diem_cua_don(d, ds) if so_don_thuan.hen_tu_lay(d) else ""


def _gan_xn(ds):
	from vagabond import hoi_truoc_giao

	return hoi_truoc_giao.gan(ds)


def _gan_tom_tat_mon(ds):
	"""Gan so mon va dong tom tat mon vao tung van don trong danh sach.

	Doc mot lan cho ca danh sach chu khong doc tung don - danh sach mot ngay
	co the toi 500 don, doc tung don la app dung hinh.
	"""
	if not ds:
		return
	ten = [d["name"] for d in ds]
	rows = frappe.get_all(
		"Van Don Mon",
		filters={"parent": ["in", ten]},
		fields=["parent", "ten", "ma_hang", "so_luong", "tang"],
		order_by="parent asc, idx asc",
		limit_page_length=0,
	)
	theo_don = {}
	for r in rows:
		theo_don.setdefault(r.parent, []).append(r)

	# Anh mon, de shipper nhin mat banh la nhan ra don, khoi doc ten mon.
	# Doc mot lan cho ca danh sach giong nhu doc mon o tren.
	ma_hang = set()
	for mon in theo_don.values():
		for m in mon:
			if m.ma_hang:
				ma_hang.add(m.ma_hang)
	anh = {}
	if ma_hang:
		for it in frappe.get_all(
			"Item",
			filters={"name": ["in", sorted(ma_hang)]},
			fields=["name", "image"],
			limit_page_length=0,
		):
			if it.image:
				anh[it.name] = it.image

	for d in ds:
		mon = theo_don.get(d["name"], [])
		d["so_mon"] = len(mon)
		d["so_luong_mon"] = sum(flt(m.so_luong) for m in mon)
		d["anh"] = ""
		for m in mon:
			if anh.get(m.ma_hang):
				d["anh"] = anh[m.ma_hang]
				break
		d["mon_chinh"] = (mon[0].ten or mon[0].ma_hang or "") if mon else ""
		d["mon_tat"] = " · ".join(
			"%s%s%s" % (
				("%g× " % flt(m.so_luong)) if flt(m.so_luong) != 1 else "",
				m.ten or m.ma_hang or "",
				" (tặng)" if m.tang else "",
			)
			for m in mon[:6]
		) + (" ..." if len(mon) > 6 else "")


@frappe.whitelist()
def bo_loc(ngay=None):
	"""Cac gia tri co that trong ngay de dung menu loc: khung gio, phuong,
	chuyen, va so don con thieu the khung gio (sales phai gan them ben Pancake).
	"""
	_kiem_quyen_xem()
	loc = {"ngay_giao": ngay or nowdate()}
	if _chi_shipper():
		loc["shipper"] = frappe.session.user
	else:
		loc = loc_don_khach(loc)
	ds = frappe.get_all(
		"Van Don",
		filters=loc,
		fields=["tag_gio", "buoi", "phuong", "chuyen", "shipper", "trang_thai", "ma_don"],
		limit_page_length=500,
	)
	gio, phuong, chuyen, thieu = {}, {}, {}, []
	for d in ds:
		if d.trang_thai in ("Huỷ",):
			continue
		if (d.tag_gio or "").strip():
			gio[d.tag_gio] = gio.get(d.tag_gio, 0) + 1
		elif d.trang_thai == "Chờ giao":
			thieu.append(d.ma_don)
		if (d.phuong or "").strip():
			phuong[d.phuong] = phuong.get(d.phuong, 0) + 1
		if (d.chuyen or "").strip():
			chuyen[d.chuyen] = chuyen.get(d.chuyen, 0) + 1
	sxg = sorted(gio.items(), key=lambda x: x[0])
	return {
		"khung_gio": [{"v": k, "n": v} for k, v in sxg],
		"phuong": [{"v": k, "n": v} for k, v in sorted(phuong.items(), key=lambda x: -x[1])],
		"chuyen": [{"v": k, "n": v} for k, v in sorted(chuyen.items(), reverse=True)],
		"thieu_the_gio": thieu[:80],
		"so_thieu_the_gio": len(thieu),
		"tong": len(ds),
	}


def _qr_svg(noi_dung):
	"""Ma QR dang SVG noi thang vao HTML - khong can tep anh, in ra net.

	Dung pyqrcode co san trong Frappe (module xac thuc hai lop dung no).
	Khong co thi tra chuoi rong, phieu van in binh thuong.
	"""
	try:
		import pyqrcode
	except Exception:
		return ""
	try:
		qr = pyqrcode.create(noi_dung, error="M")
		luoi = qr.code  # list cac hang, 1 la o den
	except Exception:
		frappe.log_error(frappe.get_traceback(), "van_don: dung ma QR loi")
		return ""
	vien = 2
	n = len(luoi) + vien * 2
	o = []
	for y, hang in enumerate(luoi):
		x = 0
		while x < len(hang):
			if hang[x]:
				x2 = x
				while x2 + 1 < len(hang) and hang[x2 + 1]:
					x2 += 1
				o.append('<rect x="%d" y="%d" width="%d" height="1"/>' % (x + vien, y + vien, x2 - x + 1))
				x = x2 + 1
			else:
				x += 1
	return (
		'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d %d" shape-rendering="crispEdges">'
		'<rect width="%d" height="%d" fill="#ffffff"/><g fill="#000000">%s</g></svg>'
	) % (n, n, n, n, "".join(o))


@frappe.whitelist()
def phieu_in(names):
	"""Du lieu day du de in phieu giao hang cho cac van don duoc chon.

	Ngoai truong cua van don, keo them danh sach mon tu hoa don ban hang de
	shipper doi chieu hop banh truoc khi roi tiem, va ten nguoi tao don.
	"""
	_kiem_quyen_xem()
	if isinstance(names, str):
		names = json.loads(names)
	if not names:
		frappe.throw("Chưa chọn vận đơn nào để in.")
	ra, da_in = [], {}
	for nm in names[:60]:
		_kiem_ten(nm)
		d = frappe.db.get_value(
			"Van Don", nm,
			TRUONG_DS + ["hoa_don", "ngay_giao", "ghi_chu", "owner", "la_dieu_chuyen",
				"chung_tu_goc", "tt_chung_tu", "kho_xuat", "kho_nhan", "dia_chi_lay",
				"nguoi_giao", "sdt_giao", "so_kien", "bao_quan", "phut_ngoai_lanh"],
			as_dict=True)
		if not d:
			continue
		# To in cua don dieu chuyen phai mang duoc ma vach so phieu, de kho
		# nhan quet thay vi go tay. Dung lai ham da co cua phieu nhap kho,
		# da kiem bang may quet that hoi 23/08 - dung khai @font-face.
		if cint(d.get("la_dieu_chuyen")) and d.get("chung_tu_goc"):
			d["ten_kho_xuat"] = _ten_kho_ngan(d.get("kho_xuat"))
			d["ten_kho_nhan"] = _ten_kho_ngan(d.get("kho_nhan"))
			try:
				from vagabond.ma_vach import code39_img

				d["ma_vach"] = code39_img(d["chung_tu_goc"], cao_mm=11, don_vi_mm=0.26)
			except Exception:
				d["ma_vach"] = ""
		d["ten_shipper"] = frappe.db.get_value("User", d.shipper, "full_name") if d.shipper else ""
		d["nguoi_tao"] = frappe.db.get_value("User", d.owner, "full_name") or d.owner or ""
		# Uu tien bang mon cua chinh van don: don keo tu Pancake ve thuong chua
		# co hoa don ban hang, lay theo hoa don la phieu in ra trang tron.
		d["mon"] = [
			{"item_code": m.ma_hang, "item_name": m.ten, "qty": m.so_luong,
				"amount": flt(m.so_luong) * flt(m.gia), "ghi_chu": m.ghi_chu,
				"tang": m.tang}
			for m in frappe.get_all(
				"Van Don Mon",
				filters={"parent": d.name},
				fields=["ma_hang", "ten", "so_luong", "gia", "ghi_chu", "tang"],
				order_by="idx asc",
				limit_page_length=100,
			)
		]
		# Bản chụp lấy từ chính dữ liệu đang dựng phiếu, không đọc lại: đơn đổi giữa chừng thì dấu nhắc vẫn hiện.
		da_in[d.name] = chong_nham.chup(d, [{"ma": m["item_code"], "ten": m["item_name"], "sl": m["qty"]} for m in d["mon"]])
		if not d["mon"] and d.hoa_don:
			d["mon"] = frappe.get_all(
				"Sales Invoice Item",
				filters={"parent": d.hoa_don},
				fields=["item_code", "item_name", "qty", "amount"],
				order_by="idx asc",
				limit_page_length=100,
			)
		d["duong_dan"] = "%s/bep?vd=%s" % (frappe.utils.get_url().rstrip("/"), d.name)
		d["qr"] = _qr_svg(d["duong_dan"])
		ra.append(d)
	_chup_in(da_in)
	# giu dung thu tu tuyen de shipper cam xap giay la chay theo thu tu
	ra.sort(key=lambda x: (x.get("chuyen") or "", x.get("thu_tu") or 999, x.get("tag_gio") or ""))
	from vagabond import giay_ban_hang, mau_giay

	logo = mau_giay.logo_uri()
	for i, d in enumerate(ra):
		d["html"] = giay_ban_hang.phieu_giao(d, _ngay_vn_in, logo, dau=not i)
	return ra


def _ngay_vn_in(ngay):
	return "/".join(reversed(str(ngay or "")[:10].split("-")))


@frappe.whitelist()
def chuyen_cua_toi(ngay=None):
	"""Man hinh cua shipper: chuyen duoc giao hom nay, da sap dung thu tu.

	Thay cho to A4 in san dau ngay - shipper mo dien thoai la thay het."""
	_kiem_quyen_xem()
	toi = frappe.session.user
	ds = frappe.get_all(
		"Van Don",
		filters={"ngay_giao": ngay or nowdate(), "shipper": toi},
		fields=TRUONG_DS,
		order_by="thu_tu asc, tag_gio asc, creation asc",
		limit_page_length=200,
	)
	_gan_xn(ds)
	gom = {}
	for d in ds:
		g = gom.setdefault(d.chuyen or "(chưa gộp chuyến)", {"chuyen": d.chuyen or "", "don": []})
		g["don"].append(d)
	ra = []
	for ten, g in gom.items():
		don = g["don"]
		ra.append({
			"chuyen": ten,
			"so_don": len(don),
			"con_lai": len([x for x in don if x.trang_thai in ("Chờ giao", "Đang giao")]),
			"tong_cod": sum(flt(x.tien_thu_ho) for x in don if x.trang_thai != "Đã giao"),
			"link_chi_duong": _maps_tu_don(don),
			"don": don,
		})
	return sorted(ra, key=lambda x: x["chuyen"])


def _maps_tu_don(don):
	"""Link Google Maps ca chuyen theo dung thu tu, mo mot phat di het tuyen."""
	from vagabond.xep_tuyen import _diem_lay_cf

	toa = [d for d in don if flt(d.lat) and flt(d.lng) and d.trang_thai in ("Chờ giao", "Đang giao")]
	if not toa:
		return ""
	c = cfg()
	d0 = _diem_lay_cf(c, "Bếp")
	diem = ["%s,%s" % (d0["lat"], d0["lng"])] + ["%s,%s" % (d.lat, d.lng) for d in toa]
	u = "https://www.google.com/maps/dir/?api=1&travelmode=driving&origin=%s&destination=%s" % (diem[0], diem[-1])
	giua = diem[1:-1]
	if giua:
		u += "&waypoints=" + "|".join(giua)
	return u


@frappe.whitelist()
def nhan_don(name, thay=None):
	"""Shipper nhan don ve minh, chuyen Dang giao."""
	_kiem_quyen_xem()
	# Khoá dòng trước khi đọc: hai người cùng bấm Nhận đơn thì người sau thấy đơn đã có chủ.
	doc = frappe.get_doc("Van Don", name, for_update=True)
	_kiem_don(doc)
	if doc.trang_thai not in ("Chờ giao", "Đang giao"):
		frappe.throw("Đơn đang ở trạng thái %s, không nhận được." % doc.trang_thai)
	xung = _so_thay([doc], {doc.name: chong_nham.doc_thay(thay)})
	if xung:
		return dict(xung, thay=xung["thay"][doc.name])
	doc.shipper = frappe.session.user
	doc.trang_thai = "Đang giao"
	chup_gan(doc)
	doc.flags.ignore_permissions = True
	doc.save()
	return doc.name


@frappe.whitelist()
def giao_xong(name, file_url=None, khach_lay=None):
	"""Shipper bao giao thanh cong, kem anh da upload (file_url).
	Tu day trang thai da nhan sang Pancake neu co pancake_id.
	khach_lay=1: quầy ghi khách tự lấy (v1298). Khoá dòng rồi kiểm lại đơn còn trao tại quầy, vì Sales có thể
	vừa đổi sang giao tận nơi trong lúc quầy đang đối chiếu bánh."""
	_kiem_quyen_xem()
	khach_lay = cint(khach_lay)
	doc = frappe.get_doc("Van Don", name, for_update=True) if khach_lay else frappe.get_doc("Van Don", name)
	_kiem_don(doc)
	if doc.trang_thai in ("Đã giao", "Huỷ"):
		frappe.throw("Đơn đã ở trạng thái %s." % doc.trang_thai)
	if khach_lay:
		from vagabond import thu_ho_quay

		if not thu_ho_quay.trao_banh(doc, nowdate()):
			frappe.throw("Đơn đã đổi, không còn là đơn khách tự lấy. Hỏi Sales trước khi trao bánh.")
	# Chang noi bo cua don pickup: banh lam o 307 duoc cho ra quay, khach
	# CHUA cam duoc hop nao ca. Truoc day ban shipper bam "Da giao" luc bo
	# hang xuong quay la don dong lai va Pancake bao khach da nhan, trong
	# khi khach con chua toi. Nen chang nay chi ket thuc phan cua bac tai:
	# go nguoi cho ra, don ve lai hang cho o quay, khong day Pancake.
	if doc.diem_pickup and _la_shipper() and not (_la_sales() or _la_ke_toan()):
		if file_url:
			doc.anh_giao = file_url
		return _toi_quay(doc)
	if not doc.shipper and _la_shipper():
		doc.shipper = frappe.session.user
	# Don pickup khong co shipper nao ca. Nguoi bam hoan tat chinh la nguoi
	# dung tai quay trao hop banh cho khach, va do la nguoi duy nhat tra loi
	# duoc "ai dua hang cho khach" khi sau nay co khieu nai.
	if doc.diem_pickup and not doc.nguoi_trao:
		doc.nguoi_trao = frappe.session.user
	if file_url:
		doc.anh_giao = file_url
	return _ghi_da_giao(doc, now_datetime())


def _toi_quay(doc, bao_khach=True):
	"""Bánh của đơn khách tự lấy vừa tới quầy: gỡ người chở, chờ khách."""
	doc.shipper = None
	doc.chuyen = ""
	doc.thu_tu = 0
	doc.trang_thai = pickup.TRANG_THAI
	doc.flags.ignore_permissions = True
	doc.save()
	# v757: tin Bánh sẵn sàng tại cửa hàng (nếu bật) cho đơn lên từ Chat tư vấn khách.
	from vagabond import tin_tu_dong

	if bao_khach:
		tin_tu_dong.sau_van_don(doc, "san_sang")
	return {"name": doc.name, "da_bao_pancake": False, "toi_quay": 1, "diem_pickup": doc.diem_pickup}


def _ghi_da_giao(doc, luc, bao_khach=True):
	"""Một đường ghi Đã giao cho nút bấm và cho hãng xe báo giao xong (tai_xe_gsm). luc: giờ giao thật."""
	doc.trang_thai = "Đã giao"
	doc.giao_luc = luc
	bao = False
	if doc.pancake_id:
		bao = _day_trang_thai_pancake(doc.pancake_id, 3)
		doc.da_bao_pancake = 1 if bao else 0
		if not bao:
			doc.ghi_chu = ((doc.ghi_chu or "") + "\nChưa đẩy được trạng thái vào sổ đơn, sales kiểm lại.").strip()
	doc.flags.ignore_permissions = True
	doc.save()
	# v757: tin Đã giao xong (nếu bật) cho đơn lên từ Chat tư vấn khách.
	from vagabond import theo_doi_giao, tin_tu_dong

	if bao_khach:
		tin_tu_dong.sau_van_don(doc, "giao_xong")
	# v930: đơn kế tiếp của cùng người giao nhận tin Bánh sắp tới kèm link theo dõi.
	theo_doi_giao.bao_diem_ke_tiep(doc)
	return {"name": doc.name, "da_bao_pancake": bao}


def xe_giao_xong(doc, luc, bao_khach=True):
	"""Hãng xe báo đã giao. Đơn khách tự lấy thì xe chỉ chở bánh ra quầy, khách chưa cầm hộp nào."""
	return _toi_quay(doc, bao_khach) if doc.diem_pickup else _ghi_da_giao(doc, luc, bao_khach)


def xe_giao_hong(doc, ly_do):
	"""Hãng xe báo không giao được: như nút Không giao được, kèm chuông Sales."""
	_ghi_giao_loi(doc, ly_do)


def xe_huy(doc, hang, bao_khach=True):
	"""Hãng xe báo chuyến đã huỷ: gỡ mã chuyến, đơn về Chờ giao, báo Sales gọi xe khác."""
	from vagabond import tin_tu_dong

	doc.booking_id = ""
	doc.tracking_url = ""
	doc.trang_thai = "Chờ giao"
	doc.ly_do_loi = "Tài xế %s huỷ đơn" % hang
	doc.flags.ignore_permissions = True
	doc.save()
	# v757: tin Tài xế huỷ (nếu bật) cho đơn lên từ Chat tư vấn khách; xếp trước commit.
	if bao_khach:
		tin_tu_dong.sau_van_don(doc, "tai_xe_huy")
	frappe.db.commit()
	_bao_tai_xe_huy(doc)


@frappe.whitelist()
def giao_loi(name, ly_do):
	"""Danh dau KHONG GIAO DUOC (khach khong nghe may, sai dia chi...).
	Khong dung den trang thai Pancake - sales tu xu ly don goc."""
	_kiem_quyen_xem()
	doc = frappe.get_doc("Van Don", name, for_update=True)
	_kiem_don(doc)
	if doc.trang_thai == "Huỷ":
		frappe.throw("Đơn đã ở trạng thái Huỷ, không báo giao lỗi được.")
	_ghi_giao_loi(doc, ly_do)
	return doc.name


def _ghi_giao_loi(doc, ly_do):
	"""Một đường ghi Không giao được cho nút bấm và cho hãng xe báo. Chuông Sales chỉ kêu lần đầu."""
	moi = doc.trang_thai != "Không giao được"
	doc.trang_thai = "Không giao được"
	doc.ly_do_loi = ly_do
	doc.flags.ignore_permissions = True
	doc.save()
	if moi and not cint(doc.get("la_dieu_chuyen")):
		_chuong_sales(doc, "Không giao được", "Đơn %s: %s. Mở để hẹn khách giao lại." % (doc.ma_don or doc.name, " ".join(str(ly_do or "").split())[:80]), "loi-")


def _chuong_sales(doc, tieu_de, than, tag):
	"""Báo Sales trong ca sau khi ghi xong, bấm vào mở thẳng vận đơn. Không ghi tên khách: tin hiện cả khi khoá màn hình."""
	frappe.enqueue("vagabond.chuong_chat.bao_ca", queue="short", enqueue_after_commit=True, tieu_de=tieu_de, than=than,
		duong="/bep?vd=" + doc.name, tag=tag + doc.name, tru=frappe.session.user)


def hen_lai_duoc(doc):
	"""Đơn nào hẹn giao lại được ngay trên vận đơn: không giao được, đơn khách nằm trong sổ đơn ERP. Đơn sỉ, đơn event có lịch riêng."""
	from vagabond import cua_don

	return doc.trang_thai == "Không giao được" and cua_don.la_ma(doc.get("pancake_id"))


@frappe.whitelist(methods=["POST"])
def hen_giao_lai(name, ngay, khung_gio):
	"""Đơn không giao được, khách hẹn ngày khác. Lịch ghi ở ĐƠN trước vì nhịp đồng bộ lấy ngày từ đơn; rồi vận đơn về hàng chờ
	như chưa phân công. Tiền, món, địa chỉ giữ nguyên nên đơn đã ghi sổ hoá đơn vẫn hẹn lại được. Khoá đơn chat, đơn, vận đơn theo
	đúng thứ tự các đường khác."""
	from vagabond import cua_don, don_erp, don_erp_thuan, huy_don, sua_don_thuan, tin_giao_web
	from vagabond import so_don_erp_thuan as S
	from vagabond import thanh_toan_web as tw
	from vagabond.xep_tuyen import buoi_tu_khung

	if not _la_sales():
		frappe.throw("Chỉ Sales hẹn giao lại được.", frappe.PermissionError)
	ngay, khung = str(ngay or "")[:10], str(khung_gio or "").strip()
	loi = chong_nham.loi_hen_lai(ngay, khung, now_datetime(), S.THE_GIO.values())
	if loi:
		frappe.throw(loi, title="Chưa hẹn được")
	pid = str(frappe.db.get_value("Van Don", name, "pancake_id") or "").upper()
	if not cua_don.la_ma(pid):
		frappe.throw("Đơn này không nằm trong sổ đơn ERP. Đổi ngày ở nơi lên đơn.", title="Chưa hẹn được")
	huy_don.khoa_don_chat(pid)
	don_erp._doc(pid, khoa=True)
	doc = frappe.get_doc("Van Don", name, for_update=True)
	if not hen_lai_duoc(doc):
		frappe.throw("Đơn đang ở trạng thái %s, tải lại màn để xem bản mới." % doc.trang_thai, title="Chưa hẹn được")
	giao = don_erp_thuan.moc_giao(ngay, khung)

	def lich(o):
		if cint(o["status"]) in S.DA_HUY:
			raise S.LoiDon("Đơn đã huỷ, không hẹn giao lại được.")
		return {"estimate_delivery_date": S.utc_iso(giao)}

	don_erp._ghi(lambda: cua_don.sua(pid, lich))
	# Đọc CÓ khoá: Sales khác vừa sửa đơn chat thì chỉ đổi ngày, khung giờ trên bản mới đó.
	d = frappe.db.get_value("Vagabond Don Hop Thu", {"don_pancake": pid}, ["name", "du_lieu", "tong"], as_dict=True, for_update=True)
	if d:
		cu = json.loads(d.du_lieu or "{}")
		p = sua_don_thuan.ghi_lich_su(dict(cu, ngay=ngay, khung_gio=khung), cu, now_datetime(), frappe.session.user, d.tong, d.tong)
		frappe.db.set_value("Vagabond Don Hop Thu", d.name, "du_lieu", json.dumps(p, ensure_ascii=False))
	web = tw.ten_cua_don(pid)
	if web:
		frappe.db.set_value(tw.DT, web, {tin_giao_web.O_TT: "", tin_giao_web.O_LUC: None, tin_giao_web.O_LOI: ""}, update_modified=False)
	vet = "Hẹn giao lại %s, %s. Lần trước không giao được: %s%s%s" % ("/".join(reversed(ngay.split("-"))), khung, doc.ly_do_loi or "không ghi lý do",
		", người giao %s" % _ten_nguoi(doc.shipper) if doc.shipper else "",
		", chuyến xe %s %s, phí %s đ" % (doc.kenh, doc.booking_id, "{:,.0f}".format(flt(doc.phi_giao)).replace(",", ".")) if doc.booking_id else "")
	doc.update({"ngay_giao": ngay, "gio_giao": _gio_tu_iso(S.utc_iso(giao)), "tag_gio": khung, "buoi": buoi_tu_khung(khung),
		"shipper": None, "kenh": "Khách tự lấy" if doc.cach_nhan == so_don_thuan.TU_LAY else "Shipper nội bộ", "chuyen": "", "thu_tu": 0,
		"gio_du_kien": "", "km_chang": 0, "tre_khung_gio": 0, "booking_id": "", "tracking_url": "", "ly_do_loi": "", "ban_chup": "",
		"roi_bep_luc": None, "kiem_hop_luc": None, "kiem_hop_boi": None, "giao_lai": cint(doc.get("giao_lai")) + 1,
		"xn_tt": "", "xn_hoi_luc": None, "xn_luc": None, "xn_noi_dung": "", "xn_ten": "", "xn_sdt": "", "xn_so_lan": 0, "xn_dau": "", "xn_loi": "", "xn_kenh": "",
		"tg_tt": "", "tg_luc": None, "tg_loi": ""})
	doc.trang_thai = _tt_theo_gan(doc)
	doc.flags.ignore_permissions = True
	doc.save()
	doc.add_comment("Comment", frappe.utils.escape_html(vet))
	don_erp._vet(pid, vet)
	return {"ok": 1, "ngay": ngay, "khung_gio": khung}


@frappe.whitelist(methods=["POST"])
def nho_kiem_tien(name):
	"""Người giao thấy số phải thu chưa đúng: chuông cho Sales trong ca. Bấm nhiều lần khi Sales chưa trả lời thì chỉ báo một lần."""
	_kiem_quyen_xem()
	doc = frappe.get_doc("Van Don", name, for_update=True)
	_kiem_don(doc)
	if doc.trang_thai in ("Đã giao", "Huỷ"):
		frappe.throw("Đơn đã ở trạng thái %s. Số tiền chưa đúng thì báo Kế toán." % doc.trang_thai)
	x = chong_nham.tien(doc.get("ban_chup"), doc.tien_thu_ho)
	if x and x["tt"] == "cho":
		return {"da_nho": 1}
	frappe.db.set_value("Van Don", name, "ban_chup",
		chong_nham.nho_tien(doc.get("ban_chup"), now_datetime(), _ten_nguoi(frappe.session.user), doc.tien_thu_ho), update_modified=False)
	_chuong_sales(doc, "Kiểm lại số thu", "Đơn %s: người giao báo số phải thu %s đ chưa đúng. Mở để kiểm." % (
		doc.ma_don or name, "{:,.0f}".format(flt(doc.tien_thu_ho)).replace(",", ".")), "tien-")
	return {"ok": 1}


@frappe.whitelist(methods=["POST"])
def da_kiem_tien(name):
	"""Sales đã xem, số phải thu đang đúng: báo lại người giao."""
	if not _la_sales():
		frappe.throw("Chỉ Sales trả lời được việc này.", frappe.PermissionError)
	doc = frappe.get_doc("Van Don", name, for_update=True)
	x = chong_nham.tien(doc.get("ban_chup"), doc.tien_thu_ho)
	if x and not x["xong"]:
		_tra_loi_tien(doc.name, doc.shipper, doc.ma_don, doc.ban_chup, doc.tien_thu_ho)
	return {"ok": 1}


def _tra_loi_tien(name, shipper, ma_don, ban_chup, thu):
	"""Ghi đã trả lời và báo người giao số phải thu lúc này. Người gọi đang giữ khoá dòng vận đơn."""
	x = chong_nham.tien(ban_chup, thu)
	if not x or x["xong"]:
		return
	frappe.db.set_value("Van Don", name, "ban_chup", chong_nham.xong_tien(ban_chup), update_modified=False)
	if shipper:
		so = "{:,.0f}".format(flt(thu)).replace(",", ".")
		frappe.enqueue("vagabond.thong_bao.gui", queue="short", enqueue_after_commit=True, nguoi=shipper, tieu_de="Số phải thu",
			than="Đơn %s: %s" % (ma_don or name, "thu %s đ." % so if flt(thu) else "không thu tiền khách."), duong_dan="/bep?vd=" + name, tag="tien-" + name)


def lich_su_gan(doc):
	"""Lịch sử gắn người giao, xe, điểm lấy của một vận đơn (Sales báo 01/01/2027: thấy vận đơn tự có nhãn mà không biết ai gắn).
	Chỉ đọc: Version là lần lưu có người bấm, sổ nhật ký đồng bộ là phần hệ thống đổi theo đơn."""
	from html import unescape

	from vagabond import so_don

	sua = []
	for v in frappe.get_all("Version", filters={"ref_doctype": "Van Don", "docname": doc.name}, fields=["owner", "creation", "data"],
			order_by="creation asc, name asc", limit_page_length=0):
		doi = {d[0]: (d[1], d[2]) for d in (json.loads(v.data or "{}") or {}).get("changed") or [] if d[0] in so_don_thuan.O_GAN}
		if doi:
			sua.append({"luc": str(v.creation), "ai": "" if v.owner in ("Administrator", "Guest") else v.owner, "doi": doi})
	may = [{"luc": str(n.creation), "o": n.truong, "cu": n.gia_tri_cu, "moi": n.gia_tri_moi, "ai": n.owner} for n in frappe.get_all(nhat_ky.DT,
		# Việc "... khi dang giao" chỉ là lời báo có đơn huỷ giữa đường, vận đơn không đổi.
		filters={"doi_tuong": "Van Don", "ten_doi_tuong": doc.name, "truong": ["in", list(so_don_thuan.O_GAN) + ["cach_nhan"]], "viec": ["not like", "%khi dang giao"]},
		fields=["creation", "owner", "truong", "gia_tri_cu", "gia_tri_moi"], order_by="creation asc", limit_page_length=0)]
	ten = {x["ma"]: x["ten_ngan"] or x["ten"] for x in so_don._ds_diem()}
	vet = [{"luc": str(c.creation), "ai": "" if c.owner in ("Administrator", "Guest") else c.owner, "chu": unescape(c.content or "")} for c in frappe.get_all("Comment",
		filters={"reference_doctype": "Vagabond So Don", "reference_name": doc.pancake_id, "comment_type": "Info"}, fields=["creation", "owner", "content"],
		limit_page_length=0)] if may and doc.get("pancake_id") else []
	return so_don_thuan.lich_su_gan(doc, sua, may, _ten_nguoi, lambda m: ten.get(str(m).upper(), m), vet)


@frappe.whitelist()
def huy_van_don(name):
	if not _la_sales():
		frappe.throw("Chỉ sales huỷ được vận đơn.")
	frappe.db.set_value("Van Don", name, "trang_thai", "Huỷ")
	return name


# ---------------------------------------------------------------- Gop chuyen

@frappe.whitelist()
def ds_shipper():
	"""Danh sach user co role Shipper de gan chuyen."""
	_kiem_quyen_xem()
	ds = frappe.get_all(
		"Has Role",
		filters={"role": "Shipper", "parenttype": "User"},
		fields=["parent"],
	)
	ra = []
	for r in ds:
		if r.parent in ("Administrator", "Guest"):
			continue
		if not frappe.db.get_value("User", r.parent, "enabled"):
			continue
		ra.append({"user": r.parent, "ten": frappe.db.get_value("User", r.parent, "full_name") or r.parent})
	return ra


# Don vi giao hang ngoai. Co API thi app tu goi xe duoc, khong co API thi
# chi danh dau de nhan vien tu dat tren app cua ho roi ghi nhan lai.
def _tt_theo_gan(doc):
	"""Trang thai suy ra tu hai thu da gan. Mot cho tinh (QT-19).

	Don khong con ai cho ma van co diem thi ve "Cho khach lay" chu khong ve
	"Cho giao": hop banh dang nam san o quay, khong con viec gi phai phan
	cong nua.
	"""
	if doc.get("shipper") or doc.get("kenh") in KENH_NGOAI:
		return "Đang giao"
	if doc.get("diem_pickup"):
		return pickup.TRANG_THAI
	return "Chờ giao"


def _noi_giao(doc):
	"""Xe cho hang TOI DAU, va thu ho bao nhieu.

	Anh Viet 05/09/2026: don pickup VAN book xe duoc, va do la truong hop
	thuong gap nhat. Banh lam o 307/1, book xe cho ra 9TCV, khach den quay
	do lay. Tuc la mot don co the vua co nguoi cho vua co diem khach lay -
	hai viec khac nhau, khong loai tru nhau.

	Cho nay quan trong vi ba duong goi xe (Ahamove dat don, Ahamove bao gia,
	GreenSM) deu tung lay thang `doc.dia_chi`, tuc DIA CHI KHACH. Voi don
	pickup thi bac tai se cho hop banh toi nha khach trong khi khach dang
	ngoi cho o quay - mat tien cuoc xe va mat luon hop banh. Nen gom ve mot
	ham (QT-19), ba duong deu goi cho nay.

	Hai thu doi theo, khong chi dia chi:
	  - Ten va so dien thoai nguoi nhan la CUA QUAY, khong phai cua khach.
	    Bac tai goi cho khach thi khach khong biet gi.
	  - COD ve 0. Khach tra tien tai quay chu khong tra cho bac tai.
	"""
	from vagabond import pickup

	if doc.get("diem_pickup"):
		d = pickup.tim(doc.diem_pickup, pickup.ds())
		if d and d.get("dia_chi"):
			from vagabond.giao_hang import so_lien_he

			c = cfg()
			return {
				"dia_chi": d["dia_chi"],
				"ten": "The Vagabond %s" % (d.get("ngan") or ""),
				"sdt": so_lien_he(c),
				"cod": 0.0,
				"toi_diem": 1,
			}
	return {
		"dia_chi": doc.dia_chi or "",
		"ten": doc.khach or "Khách",
		"sdt": doc.sdt or "",
		"cod": flt(doc.tien_thu_ho) or 0,
		"toi_diem": 0,
	}


# ---------------------------------------------------------------- Chống nhầm đơn (v1097)

def _ten_nguoi(user):
	return (frappe.db.get_value("User", user, "full_name") or user) if user else ""


def _mon_doc(doc):
	return [{"ma": m.ma_hang, "ten": m.ten, "sl": m.so_luong} for m in doc.get("mon") or []]


def _so_thay(docs, thay):
	"""Một chỗ so cho mọi đường phân công (một đơn, gộp chuyến, xếp tuyến, gọi xe, tự nhận).
	docs phải đọc SAU khi khoá dòng. Trả None khi không đơn nào đổi, hoặc việc màn cần để hỏi lại."""
	doi = [d for d in docs if chong_nham.lech(d, thay.get(d.name))]
	if not doi:
		return None
	return {
		"xung_dot": [{"ten": " · ".join(x for x in (d.khach or "Khách", d.ma_don or "") if x),
			"nay": chong_nham.mo_ta_giu(d, _ten_nguoi(d.shipper), chong_nham.doc_chup(d.get("ban_chup")).get("gan"))} for d in doi],
		"thay": {d.name: chong_nham.thay_cua(d) for d in docs},
	}


def chup_gan(doc):
	"""Ghi bản chụp lúc phân công vào doc (người gọi tự save). Đơn không còn ai chở thì bỏ bản chụp đó."""
	cho = doc.get("shipper") or (doc.kenh if doc.get("kenh") in KENH_NGOAI else "")
	doc.ban_chup = chong_nham.ghi_chup(doc.get("ban_chup"), "gan", chong_nham.chup(doc, _mon_doc(doc)) if cho else None,
		boi=_ten_nguoi(frappe.session.user), cho=cho, luc=str(now_datetime())[:19])


def _chup_in(da_in):
	"""Ghi bản chụp lúc in phiếu. da_in: {vận đơn: nội dung đã lên phiếu}. Hỏng thì vẫn in được, chỉ mất dấu nhắc đổi."""
	try:
		for nm in sorted(da_in):
			cu = frappe.db.get_value("Van Don", nm, "ban_chup", for_update=True)
			frappe.db.set_value("Van Don", nm, "ban_chup",
				chong_nham.ghi_chup(cu, "in", da_in[nm], luc=str(now_datetime())[:19]), update_modified=False)
	except Exception:
		frappe.log_error(title="van_don: bản chụp lúc in phiếu", message=frappe.get_traceback())


@frappe.whitelist()
def dau_chong_nham(name):
	"""Chi tiết vận đơn: đơn đổi gì sau khi phân công, in phiếu; hộp đã kiểm chưa.
	Kèm món, lời chúc để đối chiếu hộp và dấu của đúng nội dung đó: bấm lưu ảnh thì gửi lại dấu."""
	from vagabond.don_ve_erp import gc_cua

	_kiem_quyen_xem()
	doc = frappe.get_doc("Van Don", name)
	_kiem_don(doc)
	nay = chong_nham.chup(doc, _mon_doc(doc))
	con = doc.trang_thai not in ("Đã giao", "Huỷ")
	ma = sorted({m.ma_hang for m in doc.get("mon") or [] if m.ma_hang})
	anh = {i.name: i.image for i in frappe.get_all("Item", filters={"name": ["in", ma]}, fields=["name", "image"],
		ignore_permissions=True) if i.image} if ma else {}
	return {"doi": chong_nham.doi(doc.get("ban_chup"), nay) if con else None, "hop": chong_nham.hop(doc.get("ban_chup"), nay),
		"gc": gc_cua([{"ma": m.ma_hang, "ten": m.ten or m.ma_hang, "sl": m.so_luong} for m in doc.get("mon") or []], doc.get("ghi_chu_in")),
		"loi_chuc": nay["loi_chuc"], "mon": [{"ten": m.ten or m.ma_hang, "sl": m.so_luong, "anh": anh.get(m.ma_hang) or ""} for m in doc.get("mon") or []],
		"dau_hop": chong_nham.dau_hop(nay), "xn": hoi_truoc_giao_thuan.kem_xn(doc),
		"tien": chong_nham.tien(doc.get("ban_chup"), doc.tien_thu_ho) if con else None, "hen_lai": 1 if _la_sales() and hen_lai_duoc(doc) else 0,
		"diem_hen": _diem_hen()(doc), "lan_gan": lich_su_gan(doc)}


@frappe.whitelist(methods=["POST"])
def da_bao_doi(name, dau):
	"""Sales đã báo người giao về thay đổi. dau: dấu của bản đang hiện trên màn; đơn vừa đổi tiếp
	thì chưa ghi, màn đọc lại để người bấm thấy thay đổi mới nhất."""
	if not _la_sales():
		frappe.throw("Chỉ Sales bấm được Đã báo người giao.")
	doc = frappe.get_doc("Van Don", name, for_update=True)
	nay = chong_nham.chup(doc, _mon_doc(doc))
	if chong_nham.dau(nay) != str(dau or ""):
		return {"doi_tiep": 1}
	frappe.db.set_value("Van Don", name, "ban_chup", chong_nham.da_bao(doc.get("ban_chup"), nay), update_modified=False)
	return {"ok": 1}


@frappe.whitelist(methods=["POST"])
def kiem_hop(name, file_url=None, dau=None):
	"""Đã mở hộp đối chiếu món, lời chúc và chụp một ảnh trước khi bánh rời tiệm.
	dau: dấu của nội dung đã hiện trong bảng (dau_chong_nham). Món hay lời chúc đổi lúc đang kiểm
	thì chưa ghi, màn mở lại bảng với nội dung mới."""
	_kiem_quyen_xem()
	doc = frappe.get_doc("Van Don", name, for_update=True)
	_kiem_don(doc)
	if doc.trang_thai in ("Đã giao", "Huỷ"):
		frappe.throw("Đơn đã ở trạng thái %s, không kiểm hộp được nữa." % doc.trang_thai)
	if not file_url or not frappe.db.exists("File", {"file_url": file_url, "attached_to_doctype": "Van Don",
			"attached_to_name": name, "attached_to_field": "anh_kiem_hop"}):
		frappe.throw("Chưa có ảnh hộp bánh của đơn này. Chụp lại rồi bấm lưu.")
	nay = chong_nham.chup(doc, _mon_doc(doc))
	if chong_nham.dau_hop(nay) != str(dau or ""):
		return {"doi_tiep": 1}
	doc.anh_kiem_hop = file_url
	doc.kiem_hop_luc = now_datetime()
	doc.kiem_hop_boi = frappe.session.user
	doc.ban_chup = chong_nham.ghi_chup(doc.get("ban_chup"), "hop", nay)
	doc.flags.ignore_permissions = True
	doc.save()
	return {"name": doc.name, "kiem_hop_luc": str(doc.kiem_hop_luc)[:19]}


KENH_NGOAI = {
	"Ahamove": {"api": 1},
	"GreenSM": {"api": 1},
	"Grab": {"api": 0},
	"BE": {"api": 0},
	"Lalamove": {"api": 0},
}


@frappe.whitelist(methods=["POST"])
def luu_phi_book(name, phi):
	"""Chi phí thực tế book app; không phải tiền COD hay phí thu của khách."""
	if not (_la_sales() or _la_ke_toan()):
		frappe.throw("Chỉ sales và kế toán cập nhật phí book app.")
	try:
		so = float(phi)
	except (TypeError, ValueError):
		frappe.throw("Nhập chi phí book app bằng số đồng không âm.")
	if not math.isfinite(so) or so < 0 or so != int(so):
		frappe.throw("Nhập chi phí book app bằng số đồng không âm.")
	doc = frappe.get_doc("Van Don", name, for_update=True)
	if doc.kenh not in KENH_NGOAI or doc.get("da_doi_soat") or doc.trang_thai == "Huỷ":
		frappe.throw("Chỉ sửa phí đơn book app chưa đối soát và chưa huỷ.")
	if doc.get("cuoc_ngoai"):
		# Cước của cuốc là một số chung cho mọi đơn đi cùng, sửa lẻ một đơn là tổng sai.
		frappe.throw("Đơn này nằm trong một cuốc xe đã ghi. Sửa cước ở nút Ghi cuốc xe.")
	cu = flt(doc.phi_giao)
	doc.phi_giao = so
	doc.save(ignore_permissions=True)
	if cu != so:
		doc.add_comment("Comment", "Chi phí book app: %s -> %s VND." % (cu, so))
	return {"name": doc.name, "phi_giao": doc.phi_giao}


@frappe.whitelist()
def gan_shipper(name, shipper=None, kenh=None, diem=None, bo_diem=0, thay=None):
	"""Sales chi dinh NGUOI CHO va NOI KHACH LAY cho mot van don.

	Day la hai viec khac nhau, khong loai tru nhau. Anh Viet 05/09/2026:
	"banh san xuat o 307 roi can book xe cho ra 9TCV roi khach moi den pickup
	o do la phan nhieu, vi day la cua hang". Tuc mot don rat hay co CA HAI:
	mot bac tai cho hop banh giua hai co so cua minh, va mot cai quay noi
	khach den nhan. Ban dau (v424) cho nay bat hai thu loai tru nhau, sai.

	NGUOI CHO, chon mot trong hai:
	- shipper = email nhan vien: don hien ngay tren man hinh shipper do, va
	  he thong gui email bao cho ban ay.
	- kenh = don vi ngoai (Ahamove, GreenSM, Grab, BE, Lalamove). Don vi co
	  API thi de trang thai Cho giao cho sales bam Goi xe; don vi khong co
	  API thi chuyen thang Dang giao vi nhan vien tu dat tren app cua ho.
	- ca hai rong: go nguoi cho ra.

	NOI KHACH LAY, doc lap voi tren:
	- diem = ma diem pickup (SALES / TCV / NVHTN). Xem vagabond/pickup.py.
	- bo_diem = 1: go diem ra, don quay ve giao tan noi cho khach.

	Trang thai suy ra tu hai thu do, khong dat tay o hai cho:
	  co nguoi cho  -> Dang giao (hoac Cho giao neu doi bam Goi xe)
	  khong nguoi cho, co diem -> Cho khach lay
	  khong ca hai  -> Cho giao

	thay: ai đang giữ đơn theo màn của người bấm (chong_nham.O_THAY). Đơn vừa có người khác
	đổi thì chưa ghi gì, trả về xung_dot để màn hỏi lại (anh Việt 27/12/2026).
	"""
	if not _la_sales():
		frappe.throw("Chỉ sales chỉ định người giao được.")
	# Khoá dòng rồi mới đọc và so: hai người cùng bấm thì người sau thấy đúng việc người trước vừa làm.
	doc = frappe.get_doc("Van Don", name, for_update=True)
	xung = _so_thay([doc], {name: chong_nham.doc_thay(thay)})
	if xung:
		return dict(xung, thay=xung["thay"][name])
	if doc.trang_thai in ("Đã giao", "Huỷ"):
		frappe.throw("Đơn đã ở trạng thái %s, không đổi người giao được." % doc.trang_thai)
	# Van don dieu chuyen: doc lai phieu goc NGAY LUC gan nguoi giao, khong
	# tin o `tt_chung_tu` da luu. Phieu co the bi huy sau luc lap van don, va
	# cho nay la cai cong cuoi truoc khi mot nguoi that su chay xe di lay hang.
	if cint(doc.get("la_dieu_chuyen")) and doc.get("chung_tu_goc"):
		ds_goc = frappe.db.get_value("Stock Entry", doc.chung_tu_goc, "docstatus")
		if ds_goc is None or cint(ds_goc) == 2:
			frappe.db.set_value("Van Don", doc.name, "tt_chung_tu", "Đã huỷ", update_modified=False)
			frappe.throw(
				"Phiếu điều chuyển %s đã bị huỷ nên không phân công giao được. "
				"Hàng không còn rời kho theo phiếu này nữa." % doc.chung_tu_goc)
	# v611: bỏ thư "Đơn giao mới" cho shipper (anh Việt 25/10/2026 tắt thư nội bộ;
	# shipper mở app là thấy đơn được giao).
	# --- Noi khach lay, doc lap voi nguoi cho ---
	if cint(bo_diem):
		doc.diem_pickup = ""
		# Gỡ điểm của đơn giao tận nơi thì kênh cũng về giao hàng, không thì màn vẫn đọc là khách tự lấy.
		if doc.kenh == "Khách tự lấy" and doc.get("cach_nhan") != so_don_thuan.TU_LAY:
			doc.kenh = "Shipper nội bộ"
	elif diem:
		ds_pk = pickup.ds()
		if not pickup.hop_le(diem, ds_pk):
			frappe.throw(pickup.loi_ma_la(diem, ds_pk))
		doc.diem_pickup = pickup.chuan_ma(diem)
	# --- Nguoi cho ---
	if kenh:
		if kenh not in KENH_NGOAI:
			frappe.throw("Không biết đơn vị giao hàng %s." % kenh)
		doc.shipper = None
		doc.chuyen = ""
		doc.thu_tu = 0
		doc.kenh = kenh
		doc.trang_thai = "Chờ giao" if KENH_NGOAI[kenh]["api"] else "Đang giao"
	elif shipper:
		doc.shipper = shipper
		doc.trang_thai = "Đang giao"
		if doc.kenh != "Shipper nội bộ":
			doc.kenh = "Shipper nội bộ"
	elif diem or cint(bo_diem):
		# Chi dong den diem, khong dong den nguoi cho. Giu nguyen bac tai
		# dang chay, chi tinh lai trang thai.
		doc.trang_thai = _tt_theo_gan(doc)
		if doc.diem_pickup and not doc.shipper and doc.kenh not in KENH_NGOAI:
			doc.kenh = "Khách tự lấy"
	else:
		doc.shipper = None
		doc.chuyen = ""
		doc.thu_tu = 0
		doc.trang_thai = _tt_theo_gan(doc)
	chup_gan(doc)
	doc.flags.ignore_permissions = True
	doc.save()
	return {"name": doc.name, "shipper": doc.shipper, "kenh": doc.kenh,
		"diem_pickup": doc.diem_pickup, "trang_thai": doc.trang_thai}


@frappe.whitelist()
def ds_diem_pickup():
	"""Ba diem khach ra lay hang, cho o Phan cong tren app."""
	_kiem_quyen_xem()
	return pickup.ds()


@frappe.whitelist()
def chuyen_dang_chay(ngay=None):
	"""Cac chuyen con don Dang giao trong ngay - de chen don moi vao
	chuyen dang chay thay vi tao chuyen moi."""
	_kiem_quyen_xem()
	rows = frappe.get_all(
		"Van Don",
		filters=loc_don_khach({"ngay_giao": ngay or nowdate(), "trang_thai": "Đang giao", "chuyen": ["!=", ""]}),
		fields=["chuyen", "shipper"],
		limit_page_length=300,
	)
	gom = {}
	for r in rows:
		g = gom.setdefault(r.chuyen, {"chuyen": r.chuyen, "shipper": r.shipper, "so_don": 0})
		g["so_don"] += 1
	ra = sorted(gom.values(), key=lambda x: x["chuyen"], reverse=True)
	for g in ra:
		g["ten_shipper"] = frappe.db.get_value("User", g["shipper"], "full_name") or g["shipper"] or ""
	return ra


@frappe.whitelist()
def gop_chuyen(names, shipper, chuyen=None, thay=None):
	"""Gop nhieu van don thanh mot chuyen cho shipper noi bo - thao tac
	mot phat cho nhanh vi don hay phat sinh chen ngang (y Loan Anh).

	names: json list ten Van Don. chuyen bo trong = tao chuyen moi;
	truyen ma chuyen dang chay = chen them don vao chuyen do.
	thay: {tên vận đơn: ai đang giữ theo màn}. Một đơn vừa có người khác đổi thì chưa ghi đơn nào."""
	if not _la_sales():
		frappe.throw("Chỉ sales gộp chuyến được.")
	if isinstance(names, str):
		names = json.loads(names)
	if not names:
		frappe.throw("Chưa chọn đơn nào.")
	if not shipper:
		frappe.throw("Chưa chọn shipper.")
	# Khoá mọi đơn theo một thứ tự (hai người gộp chồng nhau không khoá chéo), so xong hết rồi mới ghi.
	docs = {nm: frappe.get_doc("Van Don", nm, for_update=True) for nm in sorted(set(names))}
	xung = _so_thay(list(docs.values()), chong_nham.doc_thay(thay) or {})
	if xung:
		return xung
	if not chuyen:
		d = now_datetime().strftime("%d%m")
		n = 1
		while True:
			chuyen = "CH-%s-%d" % (d, n)
			if not frappe.db.exists("Van Don", {"chuyen": chuyen}):
				break
			n += 1
	bo_qua = []
	gan = 0
	for nm in names:
		doc = docs[nm]
		if doc.trang_thai not in ("Chờ giao", "Đang giao", pickup.TRANG_THAI):
			bo_qua.append("%s (%s)" % (doc.ma_don or nm, doc.trang_thai))
			continue
		doc.shipper = shipper
		doc.chuyen = chuyen
		doc.trang_thai = "Đang giao"
		if doc.kenh != "Shipper nội bộ":
			doc.kenh = "Shipper nội bộ"
		chup_gan(doc)
		doc.flags.ignore_permissions = True
		doc.save()
		gan += 1
	return {"chuyen": chuyen, "so_don": gan, "bo_qua": bo_qua}


# ---------------------------------------------------------------- Doi soat COD

def _nghi_thu_phan_con_lai(tren_vd, hd):
	"""Phuong thuc may dien khong phai tien mat, nhung van don chi thu MOT PHAN hoa don: khach coc truoc,
	nhan vien giao hang co the dang cam phan con lai. Van don thu ca tong thi la so cu, khach tra sau."""
	tren_vd = flt(tren_vd)
	return bool(hd) and _pt_thu_tien_mat(hd.get("vgb_pt_thanh_toan")) is False and bool(cint(hd.get("vgb_pt_do_may"))) \
		and 0 < tren_vd < flt(hd.get("grand_total")) - 1


def _cod_doi_soat(tren_vd, hd):
	"""So nhan vien giao hang phai nop cua mot don da giao. MOT phep cho man Doi soat COD va nut Da nhan du."""
	if _pt_thu_tien_mat((hd or {}).get("vgb_pt_thanh_toan")) is False and not _nghi_thu_phan_con_lai(tren_vd, hd):
		return 0.0
	return flt(tren_vd)


@frappe.whitelist()
def doi_soat_cod(ngay=None):
	"""Tong COD da giao theo tung shipper trong ngay, tach phan chua
	doi soat de ke toan thu tien shipper nop ve cuoi ngay."""
	if not (_la_sales() or _la_ke_toan()):
		frappe.throw("Chỉ sales hoặc kế toán xem đối soát COD.")
	rows = frappe.get_all(
		"Van Don",
		filters={"ngay_giao": ngay or nowdate(), "trang_thai": "Đã giao"},
		fields=["name", "ma_don", "khach", "shipper", "kenh", "tien_thu_ho",
			"da_doi_soat", "chuyen", "pancake_id", "hoa_don"],
		order_by="shipper asc, creation asc",
		limit_page_length=500,
	)

	# Doc phuong thuc thanh toan cua tung don MOT LAN roi tra cuu trong bo nho,
	# chu khong hoi co so du lieu trong vong lap: 500 don la 500 luot hoi.
	ma_pancake = [r.pancake_id for r in rows if r.pancake_id]
	hd_theo_don = {}
	if ma_pancake:
		for si in frappe.get_all(
			"Sales Invoice",
			filters={"custom_pancake_id": ["in", ma_pancake], "docstatus": ["<", 2]},
			fields=["custom_pancake_id"] + COT_HOA_DON_THU,
			limit_page_length=0,
		):
			hd_theo_don[si.custom_pancake_id] = si

	gom = {}
	for r in rows:
		ai = r.shipper or ("(app ngoài: %s)" % (r.kenh or "?") if r.kenh != "Shipper nội bộ" else "(chưa gán shipper)")
		g = gom.setdefault(ai, {
			"shipper": ai, "ten": "", "so_don": 0, "tong_cod": 0,
			"chua_doi_soat": 0, "so_don_chua": 0, "so_don_chua_ro": 0, "don": [],
		})
		hd = hd_theo_don.get(r.pancake_id or "") or {}
		pt = hd.get("vgb_pt_thanh_toan") or ""
		thu = _pt_thu_tien_mat(pt)
		coc = _nghi_thu_phan_con_lai(r.tien_thu_ho, hd)
		# Chua chon phuong thuc thi KHONG ket luan ho: bay co vang de sales
		# vao sua hoa don, chu doan bua rang do la COD la lai dung cai loi
		# vua sua (anh Viet 13/08/2026).
		chua_ro = thu is None or coc

		# Tinh COD DONG chu khong tin so da luu tren van don. Nhip dong bo chi
		# cap nhat don con "Cho giao" hay "Dang giao", nen don da giao hom nay
		# se giu mai so cu sai. Tinh lai o day thi man doi soat dung ngay, khoi
		# phai di sua du lieu cu - va sua du lieu cu la viec anh Viet da dan
		# khong dung toi.
		cod = _cod_doi_soat(r.tien_thu_ho, hd)
		lech = abs(cod - flt(r.tien_thu_ho)) >= 1

		g["so_don"] += 1
		g["tong_cod"] += cod
		if chua_ro:
			g["so_don_chua_ro"] += 1
		if not r.da_doi_soat:
			g["chua_doi_soat"] += cod
			g["so_don_chua"] += 1
		g["don"].append({
			"name": r.name, "ma_don": r.ma_don, "khach": r.khach,
			"cod": cod, "cod_tren_van_don": flt(r.tien_thu_ho), "lech": 1 if lech else 0,
			"da_doi_soat": r.da_doi_soat, "chuyen": r.chuyen,
			"pt": pt, "chua_ro": 1 if chua_ro else 0, "coc": 1 if coc else 0,
			"thu_tien_mat": 1 if thu else 0,
		})
	for ai, g in gom.items():
		if "@" in ai:
			g["ten"] = frappe.db.get_value("User", ai, "full_name") or ai
		else:
			g["ten"] = ai
	return sorted(gom.values(), key=lambda x: -x["tong_cod"])


@frappe.whitelist()
def xac_nhan_cod(shipper, ngay=None):
	"""Xac nhan DA NHAN DU tien COD shipper nop ve cho ngay do.
	Danh dau da_doi_soat len toan bo don Da giao cua shipper trong ngay.

	Sales duoc bam tu 13/08/2026 (anh Viet): cuoi ngay chinh cac ban Sales
	ngoi dem tien shipper nop ve, bat cho ke toan bam la viec ket lai den
	hom sau. Dau vet ai bam van luu trong nhat ky chung tu.
	"""
	if not (_la_sales() or _la_ke_toan()):
		frappe.throw("Chỉ sales hoặc kế toán xác nhận được tiền COD.")
	rows = frappe.get_all(
		"Van Don",
		filters={
			"ngay_giao": ngay or nowdate(), "trang_thai": "Đã giao",
			"shipper": shipper, "da_doi_soat": 0,
		},
		fields=["name", "tien_thu_ho", "pancake_id"],
		limit_page_length=500,
	)
	tong = 0
	for r in rows:
		frappe.db.set_value("Van Don", r.name, "da_doi_soat", 1)
		# Cong dung so ma man doi soat bay ra, khong cong so cu tren van don.
		hd = frappe.db.get_value(
			"Sales Invoice",
			{"custom_pancake_id": r.pancake_id or "", "docstatus": ["<", 2]},
			COT_HOA_DON_THU, as_dict=True,
		) if r.pancake_id else None
		tong += _cod_doi_soat(r.tien_thu_ho, hd)
	# Dau vet ai xac nhan: tien mat qua tay nguoi nen phai biet ai chot.
	if rows:
		try:
			frappe.get_doc({
				"doctype": "Comment", "comment_type": "Info",
				"reference_doctype": "Van Don", "reference_name": rows[0].name,
				"content": "Xác nhận đủ COD %s đ của %s ngày %s, bởi %s"
				% (tong, shipper, ngay or nowdate(), frappe.session.user),
			}).insert(ignore_permissions=True)
		except Exception:
			pass
	return {"so_don": len(rows), "tong": tong}


# ---------------------------------------------------------------- Book xe

DIEM_BEP = "SALES"


def _diem_lay(c, ma=None):
	"""Xe tới đâu lấy bánh. Trống là bếp 307/1; Sales chọn điểm khác (9 Trần Cao Vân...) thì lấy toạ độ của
	điểm đó (anh Việt 01/01/2027: trước đây mọi cuốc gọi từ đây đều lấy ở bếp)."""
	ma = pickup.chuan_ma(ma)
	if ma and ma != DIEM_BEP:
		from vagabond import diem_ban, don_quay

		d = next((x for x in diem_ban.ds(chi_bat=True) if pickup.chuan_ma(x.get("ma")) == ma), None)
		if not d:
			frappe.throw("Điểm lấy hàng vừa chọn không còn bật. Vui lòng chọn lại.")
		t = don_quay.toa_do_diem(d)
		if not t:
			frappe.throw("Chưa tìm được vị trí của %s trên bản đồ. Kiểm địa chỉ của điểm này trong Cài đặt, mục Điểm bán." % (d.get("ten") or ma))
		return {"lat": flt(t["lat"]), "lng": flt(t["lng"]), "dia_chi": t["dia_chi"], "ten": "The Vagabond Patisserie"}
	return {
		"lat": flt(c.kitchen_lat), "lng": flt(c.kitchen_lng),
		"dia_chi": c.kitchen_address or "", "ten": "The Vagabond Patisserie",
	}


def _kiem_diem_lay(doc, diem_lay):
	"""Lấy ở đúng quầy mà đơn cần chở tới thì xe không chạy đi đâu cả."""
	if doc.get("diem_pickup") and pickup.chuan_ma(doc.diem_pickup) == (pickup.chuan_ma(diem_lay) or DIEM_BEP):
		frappe.throw("Điểm lấy hàng và nơi giao đang là cùng một chỗ. Chọn điểm lấy hàng khác.")


def _ahamove_dat_don(doc, service_id=None, them_reqs=None, diem_lay=None):
	from vagabond.dia_chi import geocode
	from vagabond.giao_hang import _token as _aha_token, so_lien_he

	c = cfg()
	if not (key(c, "ahamove_api_key") and c.ahamove_base and c.ahamove_mobile):
		frappe.throw("Chưa cấu hình Ahamove trong Vagabond Settings.")
	noi = _noi_giao(doc)
	if not (noi["dia_chi"] or "").strip():
		frappe.throw("Vận đơn chưa có địa chỉ giao.")
	toa = geocode(c, noi["dia_chi"])
	if not toa or not toa.get("lat"):
		frappe.throw("Không tìm được toạ độ cho địa chỉ này, vui lòng sửa lại địa chỉ.")
	dv = (service_id or c.ma_dich_vu or "").strip()
	lay = _diem_lay(c, diem_lay)
	if them_reqs is None:
		reqs = []
		if c.dung_dich_vu_de_vo:
			reqs.append({"_id": dv + "-FRAGILE"})
	else:
		reqs = [{"_id": r} for r in them_reqs if r]
	body = {
		"order_time": 0,
		"path": [
			dict(lay, mobile=so_lien_he(c), name="The Vagabond", address=lay["dia_chi"]),
			{
				"lat": toa["lat"], "lng": toa["lng"], "address": noi["dia_chi"],
				"name": noi["ten"], "mobile": noi["sdt"] or so_lien_he(c),
				"cod": noi["cod"],
			},
		],
		# TAO don dung service_id (chuoi) + requests o cap cao nhat.
		# HOI PHI (/v3/orders/estimates) moi dung services: [{_id, requests}].
		# Truyen nham kieu cua endpoint hoi phi sang endpoint tao don thi Ahamove
		# tra 404 SERVICE_NOT_FOUND "Service does not exist" - loi anh Viet gap
		# 02/08/2026, du ma SGN-BIKE hoan toan hop le.
		"service_id": dv,
		"requests": reqs,
		"payment_method": "BALANCE",
		"remarks": "Đơn %s - %s" % (doc.ma_don or doc.name, doc.tag_gio or doc.gio_giao or ""),
	}
	body["path"][0].pop("dia_chi", None)
	body["path"][0].pop("ten", None)
	r = _mang().post(
		aha_url(c.ahamove_base, "/orders"),
		json=body,
		headers={"Authorization": "Bearer " + _aha_token(c)},
		timeout=TIMEOUT,
	)
	if r.status_code != 200:
		frappe.log_error(title="Vagabond: Ahamove dat don loi", message=r.text[:1000])
		frappe.throw("Ahamove từ chối đơn: %s" % r.text[:200])
	d = r.json() or {}
	oid = d.get("order_id") or (d.get("order") or {}).get("_id") or ""
	don = d.get("order") or {}
	phi = flt(don.get("total_fee") or don.get("total_pay") or 0)
	return oid, ("https://cloud.ahamove.com/share-order/%s" % oid if oid else ""), phi


def _gsm_diem(c, doc, diem_lay=None):
	"""Hai điểm GreenSM cho một vận đơn: bếp và nơi giao (một nguồn _noi_giao)."""
	from vagabond import greensm
	from vagabond.dia_chi import geocode
	from vagabond.giao_hang import so_lien_he

	noi = _noi_giao(doc)
	if not (noi["dia_chi"] or "").strip():
		frappe.throw("Vận đơn chưa có địa chỉ giao.")
	if not greensm.so_quoc_te(noi["sdt"]):
		frappe.throw("Vận đơn chưa có số điện thoại người nhận hợp lệ, GreenSM bắt buộc có.")
	toa = geocode(c, noi["dia_chi"])
	if not toa or not toa.get("lat"):
		frappe.throw("Không tìm được toạ độ cho địa chỉ này, vui lòng sửa lại địa chỉ.")
	bep = _diem_lay(c, diem_lay)
	ma = doc.ma_don or doc.name
	lay = greensm.diem("PICK UP", bep["lat"], bep["lng"], bep["ten"], so_lien_he(c), bep["dia_chi"],
		ghi_chu="Mã đơn %s" % ma, hang=True)
	giao = greensm.diem("DROP OFF", toa["lat"], toa["lng"], noi["ten"], noi["sdt"], noi["dia_chi"],
		ghi_chu=("Đơn %s %s" % (ma, doc.gio_giao or "")).strip())
	return lay, giao, flt(noi["cod"])


def _gsm_khoa_gia(name):
	return "vgb:gsm:gia:%s" % name


def _gsm_can_khoa(c):
	from vagabond import greensm

	if not greensm.co_khoa(c):
		frappe.throw("Chưa khai khoá GreenSM trong Cài đặt, mục GreenSM Express.")


@frappe.whitelist()
def gsm_dich_vu():
	"""Loại xe và dịch vụ thêm GreenSM mở cho tiệm, cho màn gọi xe."""
	from vagabond import greensm

	if not _la_sales():
		frappe.throw("Chỉ sales gọi xe được.")
	c = cfg()
	_gsm_can_khoa(c)
	bep = _diem_lay(c)
	try:
		ds = greensm.dich_vu(c, bep["lat"], bep["lng"])
	except greensm.LoiGsm as e:
		frappe.throw(str(e))
	return {"dich_vu": ds, "mac_dinh": ds[0]["id"] if ds else None, "dang_thu": greensm.dang_thu(c)}


@frappe.whitelist()
def gsm_bao_gia(name, service_id=None, addon_ids=None, diem_lay=None):
	"""Giá GreenSM cho đúng vận đơn này. Bản giá (fee_id, order_time, điểm,
	add-on) được giữ ở máy chủ để Gọi xe tạo đơn từ chính bản đó."""
	from vagabond import greensm

	if not _la_sales():
		frappe.throw("Chỉ sales gọi xe được.")
	if isinstance(addon_ids, str):
		addon_ids = json.loads(addon_ids or "[]")
	c = cfg()
	_gsm_can_khoa(c)
	doc = frappe.get_doc("Van Don", name)
	_kiem_diem_lay(doc, diem_lay)
	lay, giao, cod = _gsm_diem(c, doc, diem_lay)
	try:
		bg, than = greensm.bao_gia(c, lay, giao, int(time.time()), service_id, addon_ids or [], cod)
	except greensm.LoiGsm as e:
		frappe.throw(str(e))
	con = max(60, int(bg["het_han"] or 0) - int(time.time()) - 30) if bg.get("het_han") else 600
	dau = greensm.dau_giao(_noi_giao(doc), _diem_lay(c, diem_lay))
	cache_set(_gsm_khoa_gia(name), json.dumps({"bg": bg, "than": than, "dau": dau}), min(con, 1800))
	return {
		"tong": bg["tong"], "km": bg["km"], "phut": bg["phut"], "ten_xe": bg["ten_xe"],
		"phi_them": bg["phi_them"], "cod": cod, "dang_thu": greensm.dang_thu(c),
		# Mã bản giá: màn giữ lại và gửi kèm Gọi xe, để máy chủ biết người bấm
		# đã xác nhận đúng bản giá nào (Codex #499 4395850127).
		"ma_gia": bg["fee_id"],
	}


def _greensm_dat_don(doc, service_id=None, addon_ids=None, ma_gia=None, diem_lay=None):
	"""Tạo đơn GreenSM từ bản giá đã giữ lúc bấm Xem giá. `ma_gia` là mã bản
	giá màn đã hiện cho người bấm; thiếu hoặc khác bản đang giữ thì không đặt."""
	from vagabond import greensm

	c = cfg()
	_gsm_can_khoa(c)
	if greensm.dang_thu(c):
		frappe.throw("GreenSM đang ở môi trường thử, gọi xe sẽ không có tài xế thật. "
			"Tắt môi trường thử trong Cài đặt khi GreenSM cấp khoá thật.")
	hit = cache_get(_gsm_khoa_gia(doc.name))
	if not hit:
		frappe.throw("Giá GreenSM đã hết hạn. Bấm Xem giá lại rồi Gọi xe.")
	giu = json.loads(hit)
	bg, than = giu["bg"], giu["than"]
	if not ma_gia or str(ma_gia) != str(bg.get("fee_id") or ""):
		# Hai người (hoặc hai tab) cùng Xem giá: lần sau ghi đè bản giá dùng
		# chung. Người bấm Gọi xe ở màn cũ đã xác nhận cước khác, nên không
		# đặt âm thầm theo cước mới. Không xoá bản giá: nó là của màn kia.
		frappe.throw("Giá GreenSM của đơn này vừa được xem lại ở màn khác, cước có thể đã đổi. "
			"Bấm Xem giá lại rồi Gọi xe.")
	if giu.get("dau") != greensm.dau_giao(_noi_giao(doc), _diem_lay(c, diem_lay)):
		# Vận đơn đổi sau khi xem giá (đồng bộ Pancake đổi địa chỉ hoặc tiền
		# thu hộ, gán điểm khách lấy). Tạo đơn từ bản cũ là gọi tài xế giao
		# sai nơi hoặc thu tiền khách đã trả (Codex #499).
		cache_set(_gsm_khoa_gia(doc.name), "", 1)
		frappe.throw("Địa chỉ, người nhận, tiền thu hộ hoặc điểm lấy hàng đã đổi sau khi xem giá. "
			"Bấm Xem giá lại rồi Gọi xe.")
	da_chon = sorted(int(a) for a in (addon_ids or []))
	da_bao = sorted(int(a["id"]) for a in (than["service_ids"][0].get("addons") or []) if int(a["id"]) != greensm.ADDON_COD)
	if (service_id and str(service_id) != str(bg["service_id"])) or da_chon != da_bao:
		frappe.throw("Loại xe hoặc dịch vụ thêm đã đổi sau khi xem giá. Bấm Xem giá lại.")
	try:
		d = greensm.goi(c, "/create-order", greensm.than_tao_don(bg, than, doc.name))
	except greensm.LoiGsm as e:
		frappe.log_error(title="Vagabond: GreenSM dat don loi", message=str(e)[:1000])
		frappe.throw("GreenSM từ chối đơn: %s" % str(e)[:200])
	cache_set(_gsm_khoa_gia(doc.name), "", 1)
	don = d.get("data") or {}
	return str(don.get("id") or ""), str(don.get("tracking_url") or ""), flt(bg["tong"])


@frappe.whitelist()
def book_xe(name, kenh, service_id=None, requests_them=None, ma_gia=None, thay=None, diem_lay=None):
	"""Dat xe cho van don qua app ngoai.

	service_id va requests_them den tu man xac nhan trong app: nhan vien chon
	loai xe va tick add-on (giao tan tay, hang de vo...) roi moi bam Goi xe.
	"""
	if not _la_sales():
		frappe.throw("Chỉ sales book xe được.")
	# Khoá tới khi ghi xong mã chuyến: hai người cùng bấm Gọi xe thì chỉ một xe được đặt.
	doc = frappe.get_doc("Van Don", name, for_update=True)
	if doc.booking_id:
		frappe.throw("Đơn này đã book rồi (%s). Huỷ bên app kia trước nếu muốn book lại." % doc.booking_id)
	if doc.trang_thai in ("Đã giao", "Huỷ"):
		frappe.throw("Đơn đã ở trạng thái %s, không gọi xe được." % doc.trang_thai)
	xung = _so_thay([doc], {name: chong_nham.doc_thay(thay)})
	if xung:
		return dict(xung, thay=xung["thay"][name])
	if isinstance(requests_them, str):
		requests_them = json.loads(requests_them or "[]")
	if doc.get("cuoc_ngoai"):
		frappe.throw("Đơn này đã ghi một cuốc xe đặt bên ngoài. Bỏ đơn khỏi cuốc đó trước khi gọi xe mới.")
	if kenh not in ("Ahamove", "GreenSM"):
		frappe.throw("%s không gọi xe từ đây được. Đặt xe trên app của hãng rồi bấm Ghi cuốc xe." % kenh)
	_kiem_diem_lay(doc, diem_lay)
	if kenh == "Ahamove":
		oid, link, phi = _ahamove_dat_don(doc, service_id, requests_them, diem_lay)
	else:
		oid, link, phi = _greensm_dat_don(doc, service_id, requests_them, ma_gia, diem_lay)
	doc.diem_lay = pickup.chuan_ma(diem_lay) or DIEM_BEP
	doc.kenh = kenh
	doc.booking_id = oid
	doc.tracking_url = link
	if phi:
		doc.phi_giao = phi
	doc.trang_thai = "Đang giao"
	chup_gan(doc)
	doc.flags.ignore_permissions = True
	doc.save()
	# v757: tin Đã gọi xe kèm link theo dõi (nếu bật) cho đơn lên từ Chat tư vấn khách.
	from vagabond import tin_tu_dong

	tin_tu_dong.sau_van_don(doc, "goi_xe")
	return {"booking_id": oid, "tracking_url": link, "phi_giao": phi}


# ------------------------------------------------- Man xac nhan goi xe Ahamove

# Add-on bay ra nhieu, nhan vien khong can thay het. Day la nhung cai thuc su
# dung khi giao banh; con lai (SMS, khai gia, chung tu, quay dau...) an di.
AHA_ADDON_HIEN = ("D2D", "FRAGILE", "BULKY", "BAGA", "TIP")


def _aha_goi(c, duong_dan, phuong_thuc="GET", body=None):
	from vagabond.giao_hang import _token as _aha_token

	url = aha_url(c.ahamove_base, duong_dan)
	dau = {"Authorization": "Bearer " + _aha_token(c)}
	if phuong_thuc == "POST":
		r = _mang().post(url, json=body or {}, headers=dau, timeout=TIMEOUT)
	else:
		r = _mang().get(url, headers=dau, timeout=TIMEOUT)
	if r.status_code != 200:
		frappe.log_error(title="Vagabond: Ahamove %s loi" % duong_dan, message=r.text[:1000])
		frappe.throw("Ahamove trả lỗi: %s" % r.text[:200])
	return r.json()


@frappe.whitelist()
def aha_dich_vu():
	"""Loai xe va add-on that cua Ahamove tai TPHCM, de app dung man goi xe."""
	if not _la_sales():
		frappe.throw("Chỉ sales gọi xe được.")
	c = cfg()
	if not (key(c, "ahamove_api_key") and c.ahamove_base):
		frappe.throw("Chưa cấu hình Ahamove trong Vagabond Settings.")
	ck = "vgb:aha:dichvu2"
	hit = cache_get(ck)
	if hit:
		# Phai nho ca goi {dich_vu, mac_dinh}, khong nho moi danh sach dich vu:
		# nho thieu thi lan goi sau app nhan ve mang tran, doc .dich_vu ra rong
		# va bao "Ahamove khong tra ve loai xe nao".
		return json.loads(hit)
	ds = _aha_goi(c, "/v3/services?city_id=SGN") or []
	ra = []
	for sv in ds:
		ma = sv.get("_id") or ""
		if "TRUCK" in ma:
			continue
		addon = []
		for rq in sv.get("requests") or []:
			duoi = (rq.get("_id") or "").replace(ma + "-", "")
			if duoi not in AHA_ADDON_HIEN:
				continue
			addon.append({
				"id": rq.get("_id"),
				"ten": (rq.get("name") or "").strip(),
				"gia": flt(rq.get("price") or 0),
			})
		ra.append({"id": ma, "ten": sv.get("name") or ma, "addon": addon})
	mac_dinh = (c.ma_dich_vu or "SGN-BIKE").strip()
	ra.sort(key=lambda x: 0 if x["id"] == mac_dinh else 1)
	goi = {"dich_vu": ra, "mac_dinh": mac_dinh}
	cache_set(ck, json.dumps(goi), 3600)
	return goi


@frappe.whitelist()
def aha_bao_gia(name, service_id=None, requests_them=None, diem_lay=None):
	"""Gia that cua Ahamove cho dung don nay, kem add-on da tick.

	Endpoint hoi phi dung `services: [{_id, requests}]`, KHAC endpoint tao don
	(dung service_id + requests o cap cao nhat). Truyen nham la 404.
	"""
	if not _la_sales():
		frappe.throw("Chỉ sales gọi xe được.")
	from vagabond.dia_chi import geocode

	if isinstance(requests_them, str):
		requests_them = json.loads(requests_them or "[]")
	c = cfg()
	doc = frappe.get_doc("Van Don", name)
	noi = _noi_giao(doc)
	if not (noi["dia_chi"] or "").strip():
		frappe.throw("Vận đơn chưa có địa chỉ giao.")
	toa = geocode(c, noi["dia_chi"])
	if not toa or not toa.get("lat"):
		frappe.throw("Không tìm được toạ độ cho địa chỉ này, vui lòng sửa lại địa chỉ.")
	_kiem_diem_lay(doc, diem_lay)
	diem = _diem_lay(c, diem_lay)
	body = {
		"order_time": 0,
		"path": [
			{"lat": diem["lat"], "lng": diem["lng"], "address": diem["dia_chi"]},
			{"lat": toa["lat"], "lng": toa["lng"], "address": noi["dia_chi"],
				"cod": noi["cod"]},
		],
		"services": [{
			"_id": (service_id or c.ma_dich_vu or "SGN-BIKE").strip(),
			"requests": [{"_id": r} for r in (requests_them or []) if r],
		}],
		"payment_method": "BALANCE",
	}
	kq = _aha_goi(c, "/v3/orders/estimates", "POST", body)
	# Endpoint nay tra ve MANG: [{service_id, data:{...}, error}].
	# Truoc day doc thang .get() nen no van ra AttributeError 'list' object.
	if isinstance(kq, list):
		dau = (kq[0] if kq else {}) or {}
		loi = dau.get("error")
		if loi:
			frappe.throw("Ahamove: %s" % (loi if isinstance(loi, str) else str(loi))[:200])
		d = dau.get("data") or {}
	else:
		d = (kq or {}).get("data") or kq or {}
	# total_pay bang 0 khi tai khoan tra sau, nen lay total_fee lam gia chinh.
	tong = flt(d.get("total_fee") or d.get("total_pay") or 0)
	return {
		"tong": tong,
		"km": flt(d.get("distance") or 0),
		"phut": int(flt(d.get("duration") or 0) / 60),
		"phi_duong": flt(d.get("distance_fee") or 0),
		"phi_them": flt(d.get("request_fee") or 0),
		"giam": flt(d.get("discount") or 0),
	}


@frappe.whitelist(allow_guest=True)
def aha_webhook():
	"""Ahamove bao trang thai don. Quan tam nhat la tai xe huy.

	Khong xac thuc duoc bang chu ky nen chi tin phan doc: tra cuu lai don theo
	booking_id da luu, khong lay so lieu tien tu webhook.
	"""
	try:
		d = frappe.local.form_dict or {}
		if isinstance(d.get("data"), dict):
			d = d["data"]
		oid = str(d.get("_id") or d.get("order_id") or "").strip()
		tt = (d.get("status") or "").upper()
		if not oid:
			return {"ok": 0}
		name = frappe.db.get_value("Van Don", {"booking_id": oid}, "name")
		if not name:
			return {"ok": 0}
		if tt in ("CANCELLED", "CANCELED", "FAILED"):
			doc = frappe.get_doc("Van Don", name)
			if doc.trang_thai in ("Đã giao", "Huỷ"):
				return {"ok": 1}
			xe_huy(doc, "Ahamove")
		return {"ok": 1}
	except Exception:
		frappe.log_error(frappe.get_traceback(), "vagabond: aha webhook loi")
		return {"ok": 0}


def _bao_tai_xe_huy(doc):
	"""Bao sales de phan cong lai ngay, khong de don nam im.

	v604: anh Việt 18/10/2026 bỏ email, báo Zalo (tin "Tài xế Ahamove huỷ hoặc
	giao thất bại"); trước đây thư gửi mọi tài khoản Sales User."""
	try:
		from vagabond import kenh_zalo

		# Cùng một nguồn nơi giao với ba đường gọi xe: đơn pickup thì xe tới quầy.
		ng = _noi_giao(doc)
		dong = ["Giao tới: %s" % (ng.get("dia_chi") or "chưa có địa chỉ")]
		if doc.tag_gio:
			dong.append("Khung giờ: %s" % doc.tag_gio)
		if flt(ng.get("cod")):
			# v613: tin đơn hàng không hiện số tiền (anh Việt 27/10/2026).
			dong.append("Có thu hộ (COD), số tiền xem trên vận đơn")
		dong.append("Máy đã gỡ mã đặt xe, vận đơn về Chờ giao. Nhờ Sales phân công lại.")
		kenh_zalo.bao_hoac_ghi_loi(
			"viec", "ban_hang", "Tài xế huỷ đơn %s - %s" % (doc.ma_don or doc.name, doc.khach or ""), dong,
			link="%s/bep?vd=%s" % (frappe.utils.get_url().rstrip("/"), doc.name),
			khoa="tai-xe-huy:%s:%s" % (doc.name, str(doc.get("modified") or "")[:19]),
			nguon=doc.name, ma_tin="bh_ahamove_huy")
		frappe.db.commit()
	except Exception:
		frappe.log_error(frappe.get_traceback(), "vagabond: bao zalo tai xe huy loi")


# ---------------------------------------------------------------- Chi phi shipper

@frappe.whitelist()
def tao_chi_phi(loai, so_tien, ngay=None, so_hoa_don=None, nha_cung_cap=None, ghi_chu=None, file_url=None, xe=None, so_km=None,
		so_lit=None, hang_muc=None, anh_km=None):
	if not _khai_chi_phi_duoc():
		frappe.throw("Tài khoản chưa được cấp quyền khai chi phí.")
	from vagabond import so_xe

	hm = frappe.parse_json(hang_muc) if str(hang_muc or "").startswith("[") else hang_muc
	sach, loi = so_xe.chuan_khoan({"loai": loai, "xe": xe, "so_km": so_km, "so_lit": so_lit, "hang_muc": hm})
	if loi:
		frappe.throw("<br>".join(frappe.utils.escape_html(x) for x in loi))
	so_xe.kiem_xe(sach["xe"])
	if file_url:
		# Bấm hai lần trên mạng chậm: khoá dòng người khai rồi mới tìm, lần sau trả lại đúng khoản của lần trước.
		frappe.db.sql("select name from `tabUser` where name=%s for update", (frappe.session.user,))
		cu = frappe.db.get_value("Chi Phi Shipper", {"shipper": frappe.session.user, "anh_hoa_don": file_url, "loai": loai, "so_tien": flt(so_tien),
			"trang_thai": ["!=", "Từ chối"]}, "name", for_update=True)
		if cu:
			return cu
	for u in (file_url, anh_km if sach["so_km"] is not None else None):
		so_xe.kiem_anh(u)
	doc = frappe.get_doc(
		{
			"doctype": "Chi Phi Shipper",
			"shipper": frappe.session.user,
			"ngay": ngay or nowdate(),
			"loai": loai,
			"so_tien": flt(so_tien),
			"so_hoa_don": so_hoa_don,
			"nha_cung_cap": nha_cung_cap,
			"ghi_chu": ghi_chu,
			"anh_hoa_don": file_url,
			"anh_km": anh_km if sach["so_km"] is not None else None,
			**sach,
		}
	)
	doc.insert(ignore_permissions=True)
	return doc.name


@frappe.whitelist()
def gan_anh(doctype, name, fieldname, file_url):
	"""Gan anh vua upload vao truong Attach (anh_giao / anh_hoa_don)."""
	_kiem_quyen_xem()
	if doctype not in ("Van Don", "Chi Phi Shipper") or fieldname not in ("anh_giao", "anh_hoa_don", "chu_ky"):
		frappe.throw("Không hợp lệ.")
	if doctype == "Van Don":
		_kiem_ten(name)
	frappe.db.set_value(doctype, name, fieldname, file_url)
	return name


# ------------------------------------------------- go tep dinh nham


# Truoc buoc nao thi con go duoc anh ra. Da doi soat COD roi thi to anh giao
# la can cu cua mot lan doi tien that, va chu ky la bang chung khach da nhan
# hang - go ra la lam thung ho so (QT-20, va luat khong dung vao du lieu qua
# khu anh Viet chot 13/08/2026).
TT_GO_DUOC_ANH = ("Chờ giao", "Đang giao")


def _xoa_o_anh(name, truong):
	"""Xoá đường dẫn ảnh và mọi thứ đi kèm ô đó trên vận đơn."""
	dat = {truong: None}
	if truong == "chu_ky":
		dat["ky_luc"] = None
	if truong == "anh_kiem_hop":
		bc = frappe.db.get_value("Van Don", name, "ban_chup", for_update=True)
		dat.update(kiem_hop_luc=None, kiem_hop_boi=None, ban_chup=chong_nham.ghi_chup(bc, "hop", None))
	frappe.db.set_value("Van Don", name, dat, update_modified=False)


@frappe.whitelist()
def go_anh(name=None, truong=None, tep=None):
	"""Go anh giao hang hoac chu ky dinh nham khoi van don. KHONG xoa tep.

	Anh Viet 24/08/2026 yeu cau moi hinh thu nho phai co nut X. Man nay
	truoc do khong go duoc gi: shipper chup nham don khac la tam anh do nam
	lai vinh vien, va sales van tai dung tam do gui khach.

	`truong` chi nhan hai o that: anh_giao va chu_ky. Nhan rong hon la mo
	duong cho mot cai bam nham xoa mat o khac tren cung van don.
	"""
	_kiem_quyen_xem()
	truong = str(truong or "").strip()
	if truong not in ("anh_giao", "chu_ky", "anh_kiem_hop"):
		frappe.throw("Chỉ gỡ được ảnh giao hàng, ảnh kiểm hộp hoặc chữ ký.")
	if not frappe.db.exists("Van Don", name):
		frappe.throw("Không tìm thấy vận đơn %s. Vui lòng tải lại danh sách." % name)
	_kiem_ten(name)

	d = frappe.db.get_value(
		"Van Don", name, ["trang_thai", "da_doi_soat", "anh_giao", "chu_ky", "anh_kiem_hop"], as_dict=True
	)
	if cint(d.get("da_doi_soat")):
		frappe.throw(
			"Vận đơn %s đã đối soát COD nên không gỡ ảnh ra được nữa. Tấm này là "
			"căn cứ của một lần đối tiền thật." % name
		)
	if truong == "chu_ky" and (d.get("trang_thai") or "") not in TT_GO_DUOC_ANH:
		frappe.throw(
			"Vận đơn %s đang ở \"%s\" nên không gỡ chữ ký ra được. Chữ ký là bằng "
			"chứng khách đã nhận hàng. Ký nhầm thì mời khách ký lại, bản mới đè lên "
			"bản cũ." % (name, d.get("trang_thai") or "")
		)

	# Man hinh chi giu duong dan chu khong giu ma File, nen cho phep tim theo
	# duong dan dang nam trong chinh o do. Van khoa theo dung van don nay, nen
	# khong mo duong doc chui sang don khac.
	loc = {"attached_to_doctype": "Van Don", "attached_to_name": name}
	if tep:
		loc["name"] = tep
	else:
		if not (d.get(truong) or "").strip():
			frappe.throw("Vận đơn %s chưa có %s nào để gỡ." % (name, truong))
		loc["file_url"] = d.get(truong)
	f = frappe.db.get_value("File", loc, ["name", "file_name", "file_url"], as_dict=True)
	if not f:
		# Tep cu tai len truoc khi co o attached_to co the khong con ban ghi
		# File nao. Van phai xoa duong dan trong o, khong thi man hinh ve mai
		# mot tam anh khong ai go duoc.
		if (d.get(truong) or "").strip():
			_xoa_o_anh(name, truong)
			frappe.db.commit()
			return {"ok": 1, "name": name, "truong": truong, "khong_thay_tep": 1}
		frappe.throw(
			"Tệp này không nằm trên vận đơn %s. Vui lòng tải lại trang rồi bấm lại." % name
		)
	frappe.db.set_value("File", f.name, {
		"attached_to_doctype": None, "attached_to_name": None,
	}, update_modified=False)
	# O tren van don tro toi tep vua go thi phai xoa theo, khong thi man hinh
	# van ve mot duong dan khong con ai giu.
	if (d.get(truong) or "") == (f.get("file_url") or ""):
		_xoa_o_anh(name, truong)
	try:
		frappe.get_doc("Van Don", name).add_comment(
			"Comment", "Gỡ %s (%s) khỏi vận đơn." % (truong, f.file_name or f.name)
		)
	except Exception:
		frappe.log_error(frappe.get_traceback(), "van_don: ghi vet go anh")
	frappe.db.commit()
	return {"ok": 1, "name": name, "truong": truong}


CP_TRUONG = [
	"name", "shipper", "ngay", "loai", "so_tien", "so_hoa_don", "nha_cung_cap",
	"anh_hoa_don", "ghi_chu", "trang_thai", "ghi_chu_duyet", "ngay_hoan_ung",
	"xe", "so_km", "so_lit", "hang_muc", "anh_km",
]
CP_TRANG_THAI = ["Chờ duyệt", "Đã duyệt", "Từ chối", "Đã hoàn ứng"]
CP_LOAI = ["Đổ xăng", "Bảo trì xe", "Gửi xe", "Rửa xe", "Vá/thay vỏ xe", "Khác"]


def _chi_phi_quet(tu_ngay=None, den_ngay=None):
	"""Doc tho theo khoang ngay. Loc theo trang thai va loai lam o tren app
	de con so tren tung chip la con so that cua ca khoang."""
	loc = {}
	if tu_ngay and den_ngay:
		loc["ngay"] = ["between", [str(tu_ngay), str(den_ngay)]]
	elif tu_ngay:
		loc["ngay"] = [">=", str(tu_ngay)]
	elif den_ngay:
		loc["ngay"] = ["<=", str(den_ngay)]
	if not _la_ke_toan() and (_la_shipper() or not _la_sales()):
		loc["shipper"] = frappe.session.user
	return frappe.get_all(
		"Chi Phi Shipper",
		filters=loc,
		fields=CP_TRUONG,
		order_by="ngay desc, creation desc",
		limit_page_length=0,
	)


def _khai_chi_phi_duoc():
	"""Ai khai và xem chi phí xe của mình: nhân viên giao hàng, Sales, Kế toán, Thu mua, và người đang giữ xe của tiệm."""
	from vagabond import so_xe

	return _la_shipper() or _la_sales() or _la_ke_toan() or so_xe.co_viec(frappe.session.user)


def _phan_xe(ds):
	"""Xe và điều cần nhìn lại trên từng khoản (so_xe.py). Hỏng phần này thì màn khai, duyệt tiền vẫn phải mở được."""
	from vagabond import so_xe

	try:
		return so_xe.cho_man_chi_phi(ds)
	except Exception:
		frappe.log_error(frappe.get_traceback(), "van_don: phan xe cua chi phi")
		return {"xe": [], "hang_muc": list(so_xe.HANG_MUC), "loai_sua": list(so_xe.LOAI_SUA)}


@frappe.whitelist()
def chi_phi_danh_sach(trang_thai=None, tu_ngay=None, den_ngay=None, loai=None):
	"""Ke toan / thu mua thay het; shipper chi thay cua minh.

	Chi Dung 13/08/2026 xin chip loc, chip trang thai va nut xuat Excel cho
	man nay de theo doi. Nen ham tra ve them phan DEM theo trang thai, theo
	loai va theo nguoi khai - de moi chip mang dung con so cua no.
	"""
	if not _khai_chi_phi_duoc():
		frappe.throw("Không có quyền.")
	ds = _chi_phi_quet(tu_ngay, den_ngay)
	dem_tt, dem_loai, dem_nguoi = {}, {}, {}
	tien_tt, tien_loai = {}, {}
	for r in ds:
		tt = (r.trang_thai or "Chờ duyệt").strip()
		lo = (r.loai or "Khác").strip()
		ng = (r.shipper or "").strip()
		dem_tt[tt] = dem_tt.get(tt, 0) + 1
		tien_tt[tt] = tien_tt.get(tt, 0) + flt(r.so_tien)
		dem_loai[lo] = dem_loai.get(lo, 0) + 1
		tien_loai[lo] = tien_loai.get(lo, 0) + flt(r.so_tien)
		if ng:
			dem_nguoi[ng] = dem_nguoi.get(ng, 0) + 1

	ra = ds
	if trang_thai:
		ra = [r for r in ra if (r.trang_thai or "") == trang_thai]
	if loai:
		ra = [r for r in ra if (r.loai or "") == loai]
	return {
		**_phan_xe(ra),
		"rows": ra,
		"tong_dong": len(ra),
		"tong_tien": sum(flt(r.so_tien) for r in ra),
		"tat_ca": len(ds),
		"dem_trang_thai": dem_tt,
		"tien_trang_thai": tien_tt,
		"dem_loai": dem_loai,
		"tien_loai": tien_loai,
		"nguoi": sorted(dem_nguoi.keys()),
		"trang_thai_co": CP_TRANG_THAI,
		"loai_co": CP_LOAI,
		"la_ke_toan": 1 if _la_ke_toan() else 0,
	}


@frappe.whitelist()
def chi_phi_xuat_excel(tu_ngay=None, den_ngay=None, trang_thai=None, loai=None):
	"""Xuat danh sach chi phi ra .xlsx cho chi Dung theo doi.

	Tra base64 chu khong ghi file len may chu: so lieu song, luu file lai
	chi to cho nham lan giua ban cu va ban moi.
	"""
	if not (_la_ke_toan() or _la_sales()):
		frappe.throw("Chỉ kế toán, thu mua hoặc sales xuất được.")
	ds = _chi_phi_quet(tu_ngay, den_ngay)
	ds = [r for r in ds if khop_loc(trang_thai, r.trang_thai) and khop_loc(loai, r.loai)]

	bang = [
		["CHI PHÍ XĂNG XE - SỬA XE"],
		["Từ %s đến %s%s%s" % (
			tu_ngay or "đầu kỳ", den_ngay or "hôm nay",
			(" · %s" % chu_loc(trang_thai)) if trang_thai else "",
			(" · %s" % chu_loc(loai)) if loai else "",
		)],
		["Số khoản", len(ds), "Tổng tiền", sum(flt(r.so_tien) for r in ds)],
		[],
		["Mã", "Ngày", "Người khai", "Loại", "Số tiền", "Số hoá đơn",
		 "Nơi chi", "Trạng thái", "Ngày hoàn ứng", "Ghi chú", "Ghi chú duyệt",
		 "Xe", "Số km", "Số lít", "Hạng mục", "Cần xem lại"],
	]
	from vagabond import so_xe
	_phan_xe(ds)
	for r in ds:
		bang.append([
			r.name, str(r.ngay or ""), r.shipper or "", r.loai or "",
			flt(r.so_tien), r.so_hoa_don or "", r.nha_cung_cap or "",
			r.trang_thai or "", str(r.ngay_hoan_ung or ""),
			r.ghi_chu or "", r.ghi_chu_duyet or "",
			r.get("ten_xe") or "", "" if so_xe.km_da_luu(r.so_km) is None else so_xe.km_da_luu(r.so_km), r.so_lit or "", r.hang_muc or "", " ".join(r.get("canh_bao") or []),
		])
	bang.append([])
	bang.append(["TỔNG", "", "", "", sum(flt(r.so_tien) for r in ds)])

	import base64
	import io

	from frappe.utils.xlsxutils import make_xlsx

	tep = make_xlsx(bang, "Chi phi xe")
	noi_dung = tep.getvalue() if isinstance(tep, io.BytesIO) else tep
	return {
		"ten_file": "chi-phi-xe-%s-%s.xlsx" % (tu_ngay or "dau", den_ngay or nowdate()),
		"b64": base64.b64encode(noi_dung).decode(),
	}


@frappe.whitelist()
def duyet_chi_phi(name, hanh_dong, ghi_chu=None):
	"""hanh_dong: duyet / tu_choi / hoan_ung. Chi Thu mua / Ke toan."""
	if not _la_ke_toan():
		frappe.throw("Chỉ Thu mua hoặc Kế toán duyệt được.")
	doc = frappe.get_doc("Chi Phi Shipper", name)
	if hanh_dong == "duyet":
		doc.trang_thai = "Đã duyệt"
	elif hanh_dong == "tu_choi":
		doc.trang_thai = "Từ chối"
	elif hanh_dong == "hoan_ung":
		doc.trang_thai = "Đã hoàn ứng"
		doc.ngay_hoan_ung = nowdate()
	else:
		frappe.throw("Hành động không hợp lệ.")
	doc.nguoi_duyet = frappe.session.user
	if ghi_chu:
		doc.ghi_chu_duyet = ghi_chu
	doc.flags.ignore_permissions = True
	doc.save()
	return doc.trang_thai


# ---------------------------------------------------------------- Don dep anh

def don_dep_anh_giao():
	"""Cron chay hang ngay: xoa anh giao hang cua van don qua 30 ngay.

	CHI dong vao o `anh_giao`. Anh hoa don chi phi nam o doctype khac nen
	khong lien quan.

	SUA NGAY 24/08/2026 - nhip nay dang xoa ca CHU KY
	-------------------------------------------------
	Bo loc cu chi co `attached_to_doctype = "Van Don"`, khong loc theo o. Ma
	chu ky khach ky tay cung la mot tep dinh vao Van Don (xem luu_chu_ky),
	nen moi chu ky qua 30 ngay deu bi `delete_doc(force=True)` xoa VAT LY.

	Chinh docstring cua luu_chu_ky viet "Chu ky la chung tu giao nhan nen
	KHONG nam trong dien don dep anh sau 30 ngay" - loi hua do da bi chinh
	ham nay pha, im lang, suot tu luc dat nhip.

	Chu ky la chung tu giao nhan: mat no la mat bang chung khach da nhan
	hang, dung dieu QT-20 cam. Nay loc theo dung o `anh_giao`, va con mot
	lop chan thu hai o vong lap phong khi tep cu chua kip mang ten o.
	"""
	moc = add_days(nowdate(), -30)
	files = frappe.get_all(
		"File",
		filters={
			"attached_to_doctype": "Van Don",
			"attached_to_field": ["in", ["anh_giao", "anh_kiem_hop"]],
			"creation": ["<", moc],
		},
		fields=["name", "attached_to_name", "attached_to_field", "file_url"],
		limit_page_length=500,
	)
	for f in files:
		try:
			o_anh = f.get("attached_to_field") or "anh_giao"
			vd, ky = frappe.db.get_value(
				"Van Don", f.attached_to_name, [o_anh, "chu_ky"]
			) or (None, None)
			# Lop chan thu hai: tep dang la chu ky cua don thi khong dung toi,
			# du bo loc tren da le ra loai no ra roi.
			if ky and ky == f.file_url:
				continue
			frappe.delete_doc("File", f.name, ignore_permissions=True, force=True)
			if vd and vd == f.file_url:
				frappe.db.set_value("Van Don", f.attached_to_name, o_anh, None)
		except Exception:
			frappe.log_error(title="Vagabond: don dep anh giao loi", message=frappe.get_traceback())
	frappe.db.commit()


@frappe.whitelist()
def mon_van_don(name=None):
	"""Danh sach mon day du cua mot van don, cho man chi tiet.

	Bang mon trong van don la nguon chinh. Chua co dong nao (van don keo ve
	tu truoc khi co bang nay) thi tu nap mot lan tu Pancake roi luu lai, lan
	sau khoi phai goi ra ngoai nua.
	"""
	_kiem_quyen_xem()
	_kiem_ten(name)
	d = frappe.db.get_value("Van Don", name, ["name", "pancake_id", "hoa_don"], as_dict=True)
	if not d:
		frappe.throw("Không thấy vận đơn %s" % name)
	mon = frappe.get_all(
		"Van Don Mon",
		filters={"parent": d.name},
		fields=["ma_hang", "ten", "so_luong", "gia", "tang", "ghi_chu"],
		order_by="idx asc",
		limit_page_length=0,
	)
	if mon:
		return mon
	nap = _mon_tu_pancake(_don_pancake(d.pancake_id)) if d.pancake_id else []
	if not nap:
		nap = _mon_tu_hoa_don(d.hoa_don)
	if nap:
		_ghi_mon(d.name, nap)
	return nap


@frappe.whitelist()
def nap_mon_thieu(ngay=None, gioi_han=60, lam_lai=0):
	"""Nap bu danh sach mon cho cac van don cu chua co.

	Chay tay mot lan cho du lieu cu. Moi don goi Pancake mot lan nen co gioi
	han so don moi luot, chay lai vai luot la het.
	"""
	if not (_la_sales() or _la_ke_toan()):
		frappe.throw("Chỉ sales và kế toán nạp được danh sách món.")
	loc = {}
	if ngay:
		loc["ngay_giao"] = ngay
	ds = frappe.get_all("Van Don", filters=loc, fields=["name", "pancake_id", "hoa_don"],
		order_by="ngay_giao desc", limit_page_length=500)
	xong, bo_qua = 0, 0
	for d in ds:
		if xong >= int(gioi_han or 60):
			break
		if not cint(lam_lai) and frappe.db.exists("Van Don Mon", {"parent": d.name}):
			continue
		nap = _mon_tu_pancake(_don_pancake(d.pancake_id)) if d.pancake_id else []
		if not nap:
			nap = _mon_tu_hoa_don(d.hoa_don)
		if nap:
			_ghi_mon(d.name, nap)
			xong += 1
		else:
			bo_qua += 1
	frappe.db.commit()
	return {"da_nap": xong, "khong_co_du_lieu": bo_qua, "tong_xet": len(ds)}


@frappe.whitelist()
def luu_chu_ky(name=None, anh=None, nguoi_ky=None):
	"""Luu chu ky khach ky tay tren man hinh cam ung vao van don.

	Anh gui len la data URL PNG cua the canvas. Luu thanh TEP dinh kem chu
	khong nhet chuoi base64 vao truong Data - de con mo lai, in ra, va de
	khong phinh bang du lieu.

	Chu ky la chung tu giao nhan nen KHONG nam trong dien don dep anh sau 30
	ngay (cron chi dong vao anh_giao).
	"""
	_kiem_quyen_xem()
	doc = frappe.get_doc("Van Don", name)
	_kiem_don(doc)
	if not anh or "," not in anh:
		frappe.throw("Chưa có nét ký nào.")
	dau, phan = anh.split(",", 1)
	if "image/png" not in dau:
		frappe.throw("Chữ ký phải là ảnh PNG.")
	if len(phan) > 900000:
		frappe.throw("Chữ ký nặng quá, vui lòng ký lại.")

	tep = frappe.get_doc({
		"doctype": "File",
		"file_name": "chu-ky-%s.png" % doc.name,
		"attached_to_doctype": "Van Don",
		"attached_to_name": doc.name,
		"attached_to_field": "chu_ky",
		"is_private": 0,
		"content": phan,
		"decode": True,
	})
	tep.flags.ignore_permissions = True
	tep.insert(ignore_permissions=True)

	doc.chu_ky = tep.file_url
	doc.nguoi_ky = (nguoi_ky or doc.nguoi_nhan or doc.khach or "").strip()
	doc.ky_luc = now_datetime()
	doc.khong_ky = ""
	doc.flags.ignore_permissions = True
	doc.save(ignore_permissions=True)
	frappe.db.commit()
	return {"ok": 1, "chu_ky": doc.chu_ky, "nguoi_ky": doc.nguoi_ky, "ky_luc": str(doc.ky_luc)}


@frappe.whitelist()
def khach_khong_ky(name=None, ly_do=None):
	"""Khach khong ky duoc (gui bao ve, giao qua cua, khach ban tay).

	Van cho hoan thanh don - chan shipper lai vi mot chu ky la ket ca tuyen.
	Chi ghi lai ly do de sau con doi chieu.
	"""
	_kiem_quyen_xem()
	doc = frappe.get_doc("Van Don", name)
	_kiem_don(doc)
	doc.khong_ky = (ly_do or "Khách không ký").strip()
	doc.flags.ignore_permissions = True
	doc.save(ignore_permissions=True)
	frappe.db.commit()
	return {"ok": 1, "khong_ky": doc.khong_ky}


# ------------------------------------------ Canh bao phuong thuc thanh toan


@frappe.whitelist()
def canh_bao_thanh_toan(so_ngay=7, ke_ca_nhap_lieu=0):
	"""Soát hoá đơn ghi sai hoặc thiếu phương thức thanh toán.

	Anh Việt 14/08/2026 hỏi: *"em có biện pháp gì cảnh báo với các hoá đơn
	chọn sai phương thức thanh toán chưa?"*

	Trước đây lỗi này chỉ lộ ra lúc đối soát COD cuối ngày, tức là sau khi
	shipper đã đi rồi. Đơn Oshima 1.480.000 hôm 13/08 là đúng kiểu đó: hoá
	đơn chưa chọn phương thức nên máy mặc định coi là thu tiền mặt, vận đơn
	mang COD, shipper đi đòi tiền của khách đã hẹn chuyển khoản.

	Ba loại lỗi soát ở đây, xếp theo mức nguy hiểm:
	  1. chua_chon  - hoá đơn chưa chọn phương thức. Nguy nhất vì máy đoán.
	  2. lech_cod   - hoá đơn ghi không thu tiền mặt mà vận đơn vẫn treo COD.
	  3. no_khong_khach - ghi Công nợ mà không gán khách, sau này không đòi ai.
	"""
	if not (_la_sales() or _la_ke_toan()):
		frappe.throw("Chỉ Sales và kế toán xem được cảnh báo thanh toán.")
	tu = add_days(nowdate(), -int(so_ngay or 7))
	hd = frappe.get_all(
		"Sales Invoice",
		filters={"docstatus": 1, "posting_date": [">=", tu]},
		fields=[
			"name", "posting_date", "customer", "grand_total", "outstanding_amount",
			"vgb_pt_thanh_toan", "vgb_khach_no", "custom_nguon", "owner",
		],
		limit_page_length=0,
		order_by="posting_date desc",
	)
	if not hd:
		return {"rows": [], "dem": {}, "tong": 0, "so_ngay": int(so_ngay or 7)}

	# COD dang treo tren van don, tra mot lan cho ca lo.
	cod = {}
	for v in frappe.get_all(
		"Van Don",
		filters={"hoa_don": ["in", [x["name"] for x in hd]], "docstatus": ["<", 2]},
		fields=["name", "hoa_don", "tien_thu_ho", "trang_thai"],
		limit_page_length=0,
	):
		if (v.get("trang_thai") or "") in ("Da huy", "Huy"):
			continue
		o = cod.setdefault(v["hoa_don"], {"tien": 0.0, "vd": []})
		o["tien"] += flt(v.get("tien_thu_ho"))
		o["vd"].append(v["name"])

	rows = []
	dem = {"chua_chon": 0, "lech_cod": 0, "no_khong_khach": 0}
	bo_qua_nhap = 0
	for r in hd:
		# Bo qua to nhap tu dot chuyen du lieu Fabi/m-invoice: 366 to trong
		# thang deu do Administrator dung len ngay 06 va 07/08, khong co
		# nguon don, va tat nhien khong co phuong thuc vi ben Fabi khong co
		# truong do. De chung vao thi man canh bao ra 368 dong, Sales mo len
		# mot lan roi thoi - canh bao ma keu suot thi thanh khong canh bao.
		if not cint(ke_ca_nhap_lieu):
			if r.get("owner") == "Administrator" and not (r.get("custom_nguon") or ""):
				bo_qua_nhap += 1
				continue
		pt = (r.get("vgb_pt_thanh_toan") or "").strip()
		c = cod.get(r["name"]) or {}
		tien_cod = flt(c.get("tien"))
		loi = None
		nhac = ""
		if not pt:
			loi = "chua_chon"
			nhac = (
				"Chưa chọn phương thức. Máy đang coi như thu tiền mặt, "
				"vận đơn sẽ mang COD %s đ." % "{:,.0f}".format(tien_cod)
			) if tien_cod else "Chưa chọn phương thức thanh toán."
		elif pt == "Công nợ" and not (r.get("vgb_khach_no") or r.get("customer")):
			loi = "no_khong_khach"
			nhac = "Ghi Công nợ mà chưa gán khách, sau này không biết đòi ai."
		elif tien_cod > 0 and _pt_thu_tien_mat(pt) is False:
			loi = "lech_cod"
			nhac = (
				"Hoá đơn ghi %s nhưng vận đơn vẫn treo COD %s đ. "
				"Shipper sẽ đi đòi tiền khách đã trả rồi." % (pt, "{:,.0f}".format(tien_cod))
			)
		if not loi:
			continue
		dem[loi] += 1
		rows.append({
			"hoa_don": r["name"],
			"ngay": str(r["posting_date"] or ""),
			"khach": r.get("vgb_khach_no") or r.get("customer") or "",
			"tong": flt(r["grand_total"]),
			"con_no": flt(r.get("outstanding_amount")),
			"pt": pt,
			"nguon": r.get("custom_nguon") or "",
			"cod": tien_cod,
			"van_don": ", ".join(c.get("vd") or []),
			"loi": loi,
			"nhac": nhac,
		})
	uu_tien = {"chua_chon": 0, "lech_cod": 1, "no_khong_khach": 2}
	rows.sort(key=lambda x: (uu_tien.get(x["loi"], 9), x["ngay"]), reverse=False)
	return {
		"rows": rows,
		"dem": dem,
		"tong": len(rows),
		"so_ngay": int(so_ngay or 7),
		"so_hoa_don_soat": len(hd),
		"bo_qua_nhap_lieu": bo_qua_nhap,
	}


# =====================================================================
# VAN DON DIEU CHUYEN NOI BO (anh Viet 04/09/2026)
# =====================================================================
#
# Anh Viet: *"Phan PDC va YCDC khi tao ben man Van Don bi thieu cac truong
# thong tin, dieu chuyen tu kho nao den kho nao, hang hoa la gi, noi file
# phieu dieu chuyen sang van don de in an ra"*.
#
# HIEN TRANG TRUOC BAN NAY. Khong he co duong noi nao giua phieu dieu chuyen
# va van don. Nguoi ta mo man Van don, bam dau cong, GO TAY so phieu vao o
# "So don" va go ten kho vao o "Khach". Ket qua do duoc tren du lieu that
# ngay 04/09:
#
#   - 146 van don dieu chuyen, TAT CA deu dang "Cho giao", KHONG to nao co
#     shipper. Man do la mot cho chua giay chu khong phai hang doi viec.
#   - Hai to tro vao phieu DA BI HUY (PDC-2026-00151, PDC-2026-00154). Phieu
#     goc huy roi ma van don van nam cho giao.
#   - O "Khach" va o "Dia chi" cung mang mot chuoi la ten kho NHAN. Kho XUAT
#     khong nam o dau ca, nen shipper khong biet di lay hang cho nao.
#   - Bang hang rong, nen to in ra khong co gi de doi chieu.
#
# QUYET DINH CUA ANH VIET 04/09/2026:
#   - CHI phieu dieu chuyen (Stock Entry) moi sinh van don. Yeu cau dieu
#     chuyen (Material Request) thi KHONG: no moi la loi de nghi, hang chua
#     roi kho. Ca 19 yeu cau dang co van don deu da "Transferred" bang phieu
#     khac roi, tuc van don do vua thieu tin vua het han dung.
#   - 146 to cu bo qua, chi lam cho tuong lai.
#
# v1102, ANH VIET CHOT LAI 27/12/2026: phieu dieu chuyen di thang tu kho giao
# sang kho nhan, KHONG qua Sales, KHONG sinh van don nua (30 ngay gan nhat
# khong to nao co nguoi giao). Bo cua lap van don tu phieu; to cu giu nguyen
# trong he, chi an khoi moi man cua Sales qua `loc_don_khach`. Phan duoi day
# con lai de xem, in va dong cac to cu.

DC_BAO_QUAN = ("Thường", "Mát", "Đông")

# Tran thoi gian ngoai lanh, phut. Con so nay khong phai de trang tri: bo
# ghi len to in de shipper biet minh co bao lau, va de nguoi nhan biet luc
# nao thi phai tu choi lo hang.
DC_PHUT_NGOAI_LANH = {"Thường": 0, "Mát": 120, "Đông": 45}

def loc_don_khach(loc):
	"""Bộ lọc Van Don chỉ còn đơn của KHÁCH, dùng chung cho mọi màn của Sales.

	Hai loại vận đơn kho cũ phải bỏ: tờ lập từ phiếu (la_dieu_chuyen) và tờ do Server Script
	trên site tự sinh (loai_van_don là Nội bộ, ô này chỉ có trên site nên phải dò cột)."""
	ra = dict(loc or {})
	ra["la_dieu_chuyen"] = ["in", [0, None]]
	if frappe.db.has_column("Van Don", "loai_van_don"):
		ra["loai_van_don"] = ["!=", "Nội bộ"]
	return ra


def _ten_kho_ngan(ten):
	"""Bo duoi cong ty cho ten kho ngan lai. THUAN."""
	t = str(ten or "").strip()
	for duoi in (" - TVD", " - TV"):
		if t.endswith(duoi):
			return t[: -len(duoi)]
	return t


def dong_van_don_khi_huy_phieu(doc, method=None):
	"""Phieu dieu chuyen bi huy thi van don di kem phai tat theo.

	Hai to PDC-2026-00151 va PDC-2026-00154 dang nam "Cho giao" trong khi
	phieu goc da huy tu truoc. Khong ai bat duoc chuyen do vi van don khong
	biet gi ve phieu goc. Nay biet roi thi phai tu tat.

	Khong bao gio nem loi: huy mot phieu kho ma chet vi cai van don thi mat
	mot thao tac kho that vi mot to giay.
	"""
	try:
		for nm in frappe.get_all(
			"Van Don",
			filters={"chung_tu_goc": doc.name, "trang_thai": ["in", ["Chờ giao", "Đang giao"]]},
			pluck="name",
		):
			frappe.db.set_value("Van Don", nm, {
				"trang_thai": "Huỷ",
				"tt_chung_tu": "Đã huỷ",
				"ly_do_loi": "Phiếu điều chuyển %s đã bị huỷ nên vận đơn tự đóng." % doc.name,
			}, update_modified=False)
	except Exception:
		frappe.log_error(frappe.get_traceback(), "van_don: dong van don khi huy phieu loi")


@frappe.whitelist()
def luu_dieu_chuyen(name=None, so_kien=None, nguoi_giao=None, sdt_giao=None,
		nguoi_nhan=None, sdt_nhan=None, bao_quan=None, phut_ngoai_lanh=None):
	"""Sua cac o rieng cua van don dieu chuyen ngay tren app.

	May doan dieu kien bao quan theo tien to ma hang, doan sai mot lo bo la
	mat tien that, nen nguoi lap luon sua duoc. So kien thi may khong bao gio
	biet: dem thung la viec cua nguoi dong hang.
	"""
	if not _la_sales():
		frappe.throw("Chỉ sales hoặc quản lý kho sửa được vận đơn điều chuyển.")
	doc = frappe.get_doc("Van Don", name)
	if not cint(doc.get("la_dieu_chuyen")):
		frappe.throw("Vận đơn %s không phải vận đơn điều chuyển nội bộ." % name)
	if doc.trang_thai in ("Đã giao", "Huỷ"):
		frappe.throw("Đơn đã ở trạng thái %s, không sửa được nữa." % doc.trang_thai)

	if so_kien is not None:
		doc.so_kien = max(0, cint(so_kien))
	if bao_quan is not None:
		bq = str(bao_quan).strip()
		if bq not in DC_BAO_QUAN:
			frappe.throw("Điều kiện bảo quản phải là một trong: %s." % ", ".join(DC_BAO_QUAN))
		doc.bao_quan = bq
		# Doi kieu bao quan ma quen doi tran thoi gian thi to in noi doi. Chi
		# tu dat lai khi nguoi dung KHONG go tay so phut trong cung lan luu.
		if phut_ngoai_lanh is None:
			doc.phut_ngoai_lanh = DC_PHUT_NGOAI_LANH.get(bq, 0)
	if phut_ngoai_lanh is not None:
		doc.phut_ngoai_lanh = max(0, cint(phut_ngoai_lanh))
	for o, v in (("nguoi_giao", nguoi_giao), ("sdt_giao", sdt_giao),
			("nguoi_nhan", nguoi_nhan), ("sdt_nhan", sdt_nhan)):
		if v is not None:
			doc.set(o, str(v).strip())

	doc.flags.ignore_permissions = True
	doc.save()
	return {"name": doc.name, "so_kien": cint(doc.so_kien), "bao_quan": doc.bao_quan,
		"phut_ngoai_lanh": cint(doc.phut_ngoai_lanh)}


# ---------------------------------------------------------------- phi book app
# Anh Viet 03/10/2026: man "Phi giao hang book app" gop phi tra cho cac app
# giao ngoai, chia theo app va theo thang, co nut xuat Excel.
#
# Hai quyet dinh pham vi do anh Viet chot, dung doi khi chua hoi lai:
#   1. CHI dem van don trang thai "Da giao". Don huy hay giao khong duoc thi
#      ben app khong thu tien, cong vao la so khong khop voi tien that phai tra.
#   2. CHI dem KENH_NGOAI. "Shipper noi bo" va "Khach tu lay" khong phai tien
#      tra ra ngoai nen khong thuoc man nay.

PHI_APP_TT = "Đã giao"


def _phi_app_quet(tu_ngay=None, den_ngay=None, app=None):
	"""Doc van don da giao qua app ngoai trong khoang ngay. Doc, khong ghi."""
	loc = {
		"trang_thai": PHI_APP_TT,
		"kenh": ["in", sorted(KENH_NGOAI.keys())],
	}
	if tu_ngay and den_ngay:
		loc["ngay_giao"] = ["between", [tu_ngay, den_ngay]]
	elif tu_ngay:
		loc["ngay_giao"] = [">=", tu_ngay]
	elif den_ngay:
		loc["ngay_giao"] = ["<=", den_ngay]
	if app:
		tru, chon = tri(app)
		loc["kenh"] = ["in", [k for k in sorted(KENH_NGOAI) if (k in chon) != tru] or [""]] if tru or len(chon) > 1 else app
	return frappe.get_all(
		"Van Don", filters=loc,
		fields=["name", "ngay_giao", "kenh", "phi_giao", "booking_id",
		        "ma_don", "khach", "shipper", "tien_thu_ho"],
		order_by="ngay_giao desc, name desc", limit_page_length=0,
	)


def _phi_app_thang(ds):
	"""Gom theo (thang, app). THUAN: khong cham Frappe, kiem thu duoc.

	Tra ve ba thu: ma tran thang x app, cong theo app, cong theo thang. Moi
	o giu ca SO DON va SO TIEN - chi tien khong du de biet gia binh quan mot
	chuyen, ma gia binh quan moi la cai noi len app nao dang dat len.
	"""
	o, theo_app, theo_thang = {}, {}, {}
	tong_don, tong_tien = 0, 0.0
	for r in ds:
		ngay = str(r.get("ngay_giao") or "")[:10]
		if not ngay:
			continue
		thang = ngay[:7]
		app = (r.get("kenh") or "").strip() or "Không rõ"
		tien = flt(r.get("phi_giao"))
		k = (thang, app)
		cu = o.get(k) or {"don": 0, "tien": 0.0}
		o[k] = {"don": cu["don"] + 1, "tien": cu["tien"] + tien}
		a = theo_app.get(app) or {"don": 0, "tien": 0.0}
		theo_app[app] = {"don": a["don"] + 1, "tien": a["tien"] + tien}
		t = theo_thang.get(thang) or {"don": 0, "tien": 0.0}
		theo_thang[thang] = {"don": t["don"] + 1, "tien": t["tien"] + tien}
		tong_don += 1
		tong_tien += tien

	def _bq(d):
		return round(d["tien"] / d["don"], 0) if d["don"] else 0.0

	thangs = sorted(theo_thang.keys(), reverse=True)
	apps = sorted(theo_app.keys(), key=lambda x: -theo_app[x]["tien"])
	bang = []
	for th in thangs:
		dong = {"thang": th, "o": [], "don": theo_thang[th]["don"],
			"tien": theo_thang[th]["tien"], "bq": _bq(theo_thang[th])}
		for ap in apps:
			d = o.get((th, ap)) or {"don": 0, "tien": 0.0}
			dong["o"].append({"app": ap, "don": d["don"], "tien": d["tien"], "bq": _bq(d)})
		bang.append(dong)
	return {
		"apps": [{"app": a, "don": theo_app[a]["don"], "tien": theo_app[a]["tien"],
			"bq": _bq(theo_app[a])} for a in apps],
		"bang": bang,
		"tong_don": tong_don,
		"tong_tien": tong_tien,
		"bq_chung": round(tong_tien / tong_don, 0) if tong_don else 0.0,
		"khong_khai_phi": sum(1 for r in ds if not flt(r.get("phi_giao"))),
	}


@frappe.whitelist()
def phi_book_app(tu_ngay=None, den_ngay=None, app=None, chi_tiet=0):
	"""Tong hop phi giao hang book qua app ngoai, chia theo app va theo thang."""
	if not (_la_ke_toan() or _la_sales()):
		frappe.throw("Chỉ kế toán, thu mua hoặc sales xem được phí book app.")
	ds = _phi_app_quet(tu_ngay, den_ngay, app)
	ra = _phi_app_thang(ds)
	ra["app_co"] = sorted(KENH_NGOAI.keys())
	ra["tu_ngay"] = tu_ngay or ""
	ra["den_ngay"] = den_ngay or ""
	ra["app"] = app or ""
	# Danh sach don chi tra khi nguoi dung bam vao mot o, de khong keo ca
	# nghin dong ve may khi ho chi muon xem con so thang.
	ra["don"] = [dict(r) for r in ds[:400]] if cint(chi_tiet) else []
	ra["con_nua"] = 1 if (cint(chi_tiet) and len(ds) > 400) else 0
	return ra


@frappe.whitelist()
def phi_book_app_xuat_excel(tu_ngay=None, den_ngay=None, app=None):
	"""Xuat hai sheet: bang thang x app, va danh sach tung van don."""
	if not (_la_ke_toan() or _la_sales()):
		frappe.throw("Chỉ kế toán, thu mua hoặc sales xuất được.")
	ds = _phi_app_quet(tu_ngay, den_ngay, app)
	tt = _phi_app_thang(ds)
	apps = [x["app"] for x in tt["apps"]]

	bang = [
		["PHÍ GIAO HÀNG BOOK APP"],
		["Từ %s đến %s%s" % (tu_ngay or "đầu kỳ", den_ngay or "hôm nay",
			(" · %s" % chu_loc(app)) if app else "")],
		["Chỉ tính vận đơn trạng thái Đã giao, kênh giao là app ngoài"],
		["Số chuyến", tt["tong_don"], "Tổng phí", tt["tong_tien"],
		 "Bình quân một chuyến", tt["bq_chung"]],
		[],
	]
	tieu_de = ["Tháng"]
	for a in apps:
		tieu_de += [a + " - số chuyến", a + " - phí"]
	tieu_de += ["Tổng chuyến", "Tổng phí", "Bình quân một chuyến"]
	bang.append(tieu_de)
	for d in tt["bang"]:
		dong = [d["thang"]]
		for x in d["o"]:
			dong += [x["don"], x["tien"]]
		dong += [d["don"], d["tien"], d["bq"]]
		bang.append(dong)
	cong = ["TỔNG"]
	for a in tt["apps"]:
		cong += [a["don"], a["tien"]]
	cong += [tt["tong_don"], tt["tong_tien"], tt["bq_chung"]]
	bang.append(cong)

	bang.append([])
	bang.append(["CHI TIẾT TỪNG VẬN ĐƠN"])
	bang.append(["Mã vận đơn", "Ngày giao", "App", "Phí giao",
		"Mã booking bên app", "Mã đơn", "Khách", "Người book", "Thu hộ COD"])
	for r in ds:
		bang.append([
			r.get("name") or "", str(r.get("ngay_giao") or ""), r.get("kenh") or "",
			flt(r.get("phi_giao")), r.get("booking_id") or "", r.get("ma_don") or "",
			r.get("khach") or "", r.get("shipper") or "", flt(r.get("tien_thu_ho")),
		])

	import base64
	import io

	from frappe.utils.xlsxutils import make_xlsx

	tep = make_xlsx(bang, "Phi book app")
	noi_dung = tep.getvalue() if isinstance(tep, io.BytesIO) else tep
	return {
		"ten_file": "phi-book-app-%s-%s.xlsx" % (tu_ngay or "dau", den_ngay or nowdate()),
		"b64": base64.b64encode(noi_dung).decode(),
	}
