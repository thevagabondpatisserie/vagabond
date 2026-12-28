# -*- coding: utf-8 -*-
"""v1085 Một link cho cả đơn chat: phần chạm hệ thống. Phần quyết định ở trang_don_thuan.

Trang phát ra là trang/tt.html (route /don-hang/<mã>), dữ liệu qua thanh_toan.xem. Link cũ khách đã nhận
(/thanh-toan-don/<mã>, /tt?m=<mã>) tìm ra yêu cầu thanh toán rồi ra ĐƠN, nên cũng thành trang trạng thái.
"""

import json

import frappe
from frappe.utils import add_to_date, get_datetime, now_datetime

from vagabond import link_ngan
from vagabond import theo_doi_giao_thuan as G
from vagabond import trang_don_thuan as T

YC = "Vagabond Yeu Cau TT"
GIAY_NHO_TIEN = 15
COT_VD = ["name", "trang_thai", "kenh", "shipper", "diem_pickup", "roi_bep_luc", "giao_luc", "anh_giao", "tracking_url", "ma_theo_doi"]


def _dt():
	from vagabond import hop_thu_don

	return hop_thu_don.DT


def ma_link(ten, ma_don):
	"""Mã link của đơn, tạo khi chưa có. Đọc có khoá: hai tin dựng cùng lúc vẫn ra một link."""
	ma = frappe.db.get_value(_dt(), ten, "ma_link", for_update=True)
	if T.ma_hop_le(ma):
		return ma
	# v1139: bản nháp khách gửi qua form chưa có mã đơn: đầu "DH" để mã vẫn đúng dạng link của đơn, lên đơn giữ nguyên link.
	ma = link_ngan.ma_thanh_toan(ma_don or "DH")
	frappe.db.set_value(_dt(), ten, "ma_link", ma, update_modified=False)
	return ma


CHU_HAN = "%d tiếng" % T.HAN_TRA_GIO  # ô [Hạn link] trong tin gửi khách


def link_don(d, de_tra=False):
	"""de_tra: link gửi để khách thanh toán, mở lại hạn 24 giờ kể từ bây giờ."""
	from vagabond.ten_mien import link_gui_khach

	if de_tra:
		frappe.db.set_value(_dt(), d.name, "han_tra", add_to_date(now_datetime(), hours=T.HAN_TRA_GIO), update_modified=False)
	return "%s/%s" % (link_gui_khach(T.DUONG), ma_link(d.name, d.ma_don))


def don_cua_ma(ma_don):
	"""Đơn lên từ thẻ Tạo đơn theo mã đơn, None khi là đơn web, đơn tặng."""
	r = frappe.get_all(_dt(), filters={"ma_don": ma_don, "trang_thai": "Đã lên đơn"}, fields=["name", "ma_don", "phieu_dat", "du_lieu"], order_by="gui_luc desc", limit_page_length=1)
	return r[0] if r else None


def link_cua_ma(ma_don):
	"""Link trang của đơn theo mã đơn, "" khi đơn không lên từ thẻ Tạo đơn."""
	d = don_cua_ma(ma_don)
	return link_don(d) if d else ""


def link_giao_cua(vd):
	"""Link delivery của một Vận đơn lên từ chat, "" khi đơn không từ chat. Đơn khách tự gửi qua form là đơn web:
	đã có trang biên nhận riêng, giữ trang theo dõi cũ."""
	from vagabond import hop_thu_don, tin_tu_dong

	d = tin_tu_dong.don_cua_van_don(vd)
	if not d or hop_thu_don._du_lieu(d).get("don_web"):
		return ""
	return T.link_giao(ma_link(d.name, d.ma_don))


# ---------------------------------------------------------------- dữ liệu trang

def _cot():
	from vagabond import hop_thu_don

	return list(hop_thu_don.COT_DON) + ["don_pancake", "ma_link", "han_tra", "trang_thai"]


def tim(ma):
	"""Đơn chat của một mã trên link: mã của đơn, hoặc mã cũ của một yêu cầu thanh toán."""
	if T.ma_hop_le(ma):
		# v1139: bản nháp khách đã gửi thông tin qua form cũng có link (chờ Sales xác nhận); lên đơn thì giữ nguyên link.
		r = frappe.get_all(_dt(), filters={"ma_link": ma, "trang_thai": ["in", ["Đã lên đơn", "Nháp"]]}, fields=_cot(), limit_page_length=1)
		if r:
			return r[0]
	ma_don = frappe.db.get_value(YC, {"ma_bam": ma}, "ma_don")
	if not ma_don:
		return None
	r = frappe.get_all(_dt(), filters={"ma_don": ma_don, "trang_thai": "Đã lên đơn"}, fields=_cot(),
		order_by="gui_luc desc", limit_page_length=1)
	return r[0] if r else None


def van_don_cua(d):
	"""Vận đơn còn hiệu lực mới nhất của đơn chat, ngược chiều tin_tu_dong.don_cua_van_don."""
	for o, gt in (("pancake_id", d.get("don_pancake")), ("ma_don", d.get("ma_don"))):
		if str(gt or "").strip():
			r = frappe.get_all("Van Don", filters={o: str(gt).strip(), "trang_thai": ["!=", "Huỷ"], "la_dieu_chuyen": 0},
				fields=COT_VD, order_by="creation desc", limit_page_length=1)
			if r:
				return r[0]
	return None


def _khoa_tien(ma_don):
	return "vgb_trang_don_tien:%s" % ma_don


def quen_tien(ma_don):
	"""Tiền vừa vào: khách từ trang thẻ quay về phải thấy Đã thanh toán ngay."""
	frappe.cache().delete_value(_khoa_tien(ma_don))


def _tien(d, p):
	"""Trạng thái tiền theo một nguồn hop_thu_don.tien_cac_don, nhớ 15 giây (trang khách tự hỏi lại liên tục)."""
	from vagabond import hop_thu_don

	khoa = _khoa_tien(d.ma_don)
	cu = frappe.cache().get_value(khoa)
	if cu is None:
		x = frappe._dict(d)
		x["_p"] = p
		cu = (hop_thu_don.tien_cac_don([x]).get(d.name) or {}).get("ma") or ""
		frappe.cache().set_value(khoa, cu, expires_in_sec=GIAY_NHO_TIEN)
	return cu.decode() if isinstance(cu, bytes) else str(cu)


def _link_the(d, p):
	"""(số còn phải trả, link trang trả thẻ), (0, "") khi không trả thẻ được."""
	from vagabond import hop_thu_don

	if p.get("thanh_toan") not in T.TRA_TRUOC or not hop_thu_don.co_link_the(d):
		return 0, ""
	try:
		return hop_thu_don.link_the_cua(d)
	except frappe.ValidationError:
		frappe.clear_messages()
		return 0, ""  # thẻ đang tắt hay vừa trả đủ: không có nút, trang vẫn chạy


def doi_cach_tra(ma_don):
	"""Việc nền sau khi đơn nhận đủ tiền: cách trả trên thẻ đơn theo đúng kênh khách đã trả (anh Việt 27/12/2026).
	Chạy riêng vì nơi ghi tiền đang khoá sổ đơn, còn Sửa đơn khoá thẻ đơn trước."""
	from vagabond import cua_don

	cach, d = T.cach_da_tra(cua_don.doc(ma_don)), don_cua_ma(ma_don)
	if not cach or not d:
		return ""
	p = json.loads(frappe.db.get_value(_dt(), d.name, "du_lieu", for_update=True) or "{}")
	if p.get("thanh_toan") not in T.TRA_TRUOC or p["thanh_toan"] == cach:
		return ""
	frappe.db.set_value(_dt(), d.name, "du_lieu", json.dumps(dict(p, thanh_toan=cach), ensure_ascii=False))
	return cach


def _ma_qr_cu(d, yc):
	"""Đơn vừa đổi tiền (trả một phần, Sales sửa món) mà mã QR còn mang số cũ: xếp việc lập mã mới, trang tự hỏi lại là thấy."""
	from vagabond import cua_don

	o = cua_don.doc(d.ma_don) if cua_don.la_ma(d.ma_don) else None
	if o and int(o.get("con_thu") or 0) != int(yc.get("so_tien") or 0):
		frappe.enqueue("vagabond.diem_don._ma_qr_moi", queue="short", job_id="qr_moi_%s" % d.ma_don, deduplicate=True, ma=d.ma_don)


def _nguoi_giao(vd):
	"""(tên nhân viên giao hàng của tiệm, đang có vị trí để xem bản đồ)."""
	from vagabond import theo_doi_giao as td

	if not vd or not vd.shipper or vd.kenh in G.KENH_HANG_XE or not T.dang_giao(vd):
		return "", False
	ten = frappe.db.get_value("User", vd.shipper, "full_name") or ""
	return ten, bool(G.la_diem_ke_tiep(vd.name, td._dang_cho(vd.shipper)) and td._vi_tri(vd.shipper))


def _noi_nhan(p):
	if p.get("tai_quay"):
		from vagabond import pickup

		return ({x["ma"]: x for x in pickup.ds()}.get(p.get("cua_hang")) or {}).get("nhan") or ""
	return ", ".join(str(p.get(k)).strip() for k in ("phuong", "tinh") if str(p.get(k) or "").strip())


def xem(ma):
	"""Dữ liệu trang của một đơn chat, None khi mã không ra đơn chat nào (thanh_toan.xem đi đường cũ)."""
	from vagabond import cua_don, diem_don, hop_thu_don, thanh_toan

	d = tim(str(ma or "")[:64])
	if not d:
		return None
	p = hop_thu_don._du_lieu(d)
	if p.get("don_web"):
		return None
	if d.get("trang_thai") == "Nháp":
		return _xem_cho(d, p)
	ds = frappe.get_all(YC, filters={"ma_don": d.ma_don, "tinh_trang": ["!=", "Da huy"]}, fields=thanh_toan.COT_XEM,
		order_by="creation desc", limit_page_length=1)
	yc = ds[0] if ds else None
	huy = hop_thu_don.da_huy(d)
	vua = bool(yc and not huy and thanh_toan._tien_vua_ve(yc))
	da_tra = vua or (not huy and _tien(d, p) == "da_tra")
	con_qr = bool(yc and yc.tinh_trang == "Cho thanh toan" and not da_tra and not huy)
	vd = van_don_cua(d)
	nguoi, ban_do = _nguoi_giao(vd)
	han = d.get("han_tra")
	con_the, link_the = (0, "") if da_tra or huy else _link_the(d, p)
	hanh = T.dung_hanh({"con_giay": T.con_giay(get_datetime(han) if han else None, now_datetime()), "tong": frappe.db.get_value(cua_don.DT, d.ma_don, "phai_tra") if cua_don.la_ma(d.ma_don) else d.tong, "thanh_toan": p.get("thanh_toan"), "da_tra": da_tra, "huy": huy, "tam": d.tam,
		"tai_quay": p.get("tai_quay"), "ngay": p.get("ngay"), "khung_gio": p.get("khung_gio"), "ma_don": d.ma_don,
		"khach_da_gui": p.get("khach_da_gui"), "con_ma_qr": con_qr, "link_the": link_the, "con_the": con_the}, vd, now_datetime(), nguoi, ban_do)
	# Hết phải trả, hay link đã hết hạn, thì không phát số tài khoản và mã QR ra trang nữa.
	if con_qr and hanh["con_tra"]:
		ra = thanh_toan.thong_tin_tra(yc)
		_ma_qr_cu(d, yc)
	else:
		ra = {"ok": 1, "ma_don": d.ma_don, "so_tien": (hanh["tra_the"] or {}).get("so") or 0}
	ra["cach"] = "the" if hanh["tra_the"] and (p.get("thanh_toan") == "the" or not con_qr) else "chuyen_khoan"
	ra.update(hanh=hanh, ten_khach=(yc or {}).get("ten_khach") or p.get("ten") or "",
		tinh_trang="Da thanh toan" if hanh["man"] == "hanh" else "Cho thanh toan")
	ra["diem"] = None if huy else diem_don.cho_trang(d, da_tra, hanh["het_han"])
	ra["don"] = dict(thanh_toan.mon_cua(p), noi_nhan=_noi_nhan(p), khung_gio=G.khung_gio(p.get("khung_gio")).replace("khung giờ ", ""))
	return ra


def _xem_cho(d, p):
	"""v1139: bản nháp khách vừa gửi thông tin qua form, Sales chưa bấm Tạo đơn: trang Đang chờ xác nhận.
	Không có mã đơn, không có tiền phải trả, không phát mã QR. Nháp chưa có thông tin khách thì không có trang."""
	from vagabond import thanh_toan

	if not p.get("khach_da_gui"):
		return None
	hanh = T.dung_hanh({"tong": d.tong, "thanh_toan": p.get("thanh_toan"), "tam": 1, "khach_da_gui": 1, "tai_quay": p.get("tai_quay"),
		"ngay": p.get("ngay"), "khung_gio": p.get("khung_gio"), "ma_don": ""}, None, now_datetime())
	return {"ok": 1, "ma_don": "", "so_tien": 0, "cach": "chuyen_khoan", "hanh": hanh, "ten_khach": p.get("ten") or "",
		"tinh_trang": "Cho xac nhan", "diem": None,
		"don": dict(thanh_toan.mon_cua(p), noi_nhan=_noi_nhan(p), khung_gio=G.khung_gio(p.get("khung_gio")).replace("khung giờ ", ""))}
