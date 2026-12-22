"""Màn Đơn đặt bánh của sổ đơn ERP (v965): Sales lên đơn, sửa, xác nhận, huỷ, ghi đã trả, gửi mã QR.

Thay phần Sales từng làm trên Pancake POS. Mọi bước ghi đi qua cua_don.tao / cua_don.sua. Không lập
chứng từ nào: "Ghi đã trả" chỉ ghi số lên đơn như ô tiền của Pancake, hoá đơn vẫn do kế toán chốt."""

import json

import frappe
from frappe.utils import cint, get_datetime, nowdate

from vagabond import cua_don
from vagabond import don_erp_thuan as t
from vagabond import so_don_erp_thuan as S

QUYEN_GHI = ("Sales User", "Sales Manager", "System Manager", "VGB - Quản lý cửa hàng")


def _duoc_ghi():
	return bool(set(QUYEN_GHI) & set(frappe.get_roles()))


def _kiem_ghi():
	if not _duoc_ghi():
		frappe.throw("Chỉ Sales và quản lý cửa hàng lên đơn, sửa đơn được.", frappe.PermissionError)


def _ma(ma):
	ma = str(ma or "").strip().upper()
	if not cua_don.la_ma(ma):
		frappe.throw("Đơn này không nằm trong sổ đơn ERP.")
	return ma


def _doc(ma, khoa=False):
	ma = _ma(ma)
	if khoa:
		frappe.db.sql("select name from `tab%s` where name=%%s for update" % cua_don.DT, (ma,))
	r = frappe.db.get_value(cua_don.DT, ma, ["name", "giao_luc", "modified", "nguon", "owner", "huy_ly_do", "creation"], as_dict=True)
	if not r:
		frappe.throw("Không tìm thấy đơn %s." % ma)
	return r, cua_don.doc(ma)


def _ly_do_khoa(o):
	vd = frappe.db.get_value("Van Don", {"pancake_id": o["id"]}, "trang_thai") or ""
	hd = frappe.db.exists("Sales Invoice", {"custom_pancake_id": o["id"], "docstatus": 1})
	return t.ly_do_khoa(o["status"], vd, 1 if hd else 0)


def _ds_ch():
	"""Cửa hàng đang bật, đúng danh sách màn Quản lý đơn hàng đặt trước dùng để đọc điểm từ ghi chú."""
	from vagabond import so_don

	return so_don._ds_diem()


def _erp(o):
	"""Số đơn đặt trước ERP, tình trạng yêu cầu sản xuất, lỗi chưa vào ERP: cùng nguồn với thẻ ở danh sách."""
	from vagabond import so_don

	tt = o["status"]
	r = {"pancake_id": o["id"], "tt": "da_huy" if tt in S.DA_HUY else "da_giao" if tt == S.TT_DA_NHAN else "cho_giao"}
	so_don._gan_erp([r])
	return {k: r.get(k) or "" for k in ("tt", "so", "erp_loi", "ycsx")} | {"ycsx_phieu": r.get("ycsx_phieu") or []}


def _xem(ma):
	r, o = _doc(ma)
	giao = get_datetime(r.giao_luc) if r.giao_luc else None
	khoa = _ly_do_khoa(o)
	return {"ma": r.name, "p": t.ra_man(o, giao, _ds_ch()), "tt": o["status"], "tt_ten": S.CHU_TT[o["status"]], "khoa": khoa,
		"phien_ban": str(get_datetime(r.modified)), "nguon": r.nguon or "", "huy_ly_do": r.huy_ly_do or "", "len_luc": str(r.creation)[:16],
		"tien": {"hang": o["total_price"], "giam": sum(int(S.so(x.get("total_discount"))) for x in o["items"]) + int(S.so(o.get("total_discount"))),
			"phi": int(S.so(o.get("shipping_fee"))), "tong": o["total_price_after_sub_discount"], "da_tra": o["prepaid"], "con": o["con_thu"]},
		"tra": [{"k": k, "ten": ten, "so": t.da_tra_cach(o, k)} for k, (_o, ten) in t.CACH_TRA.items()],
		"tu_ngan_hang": int(S.tu_ngan_hang(o)), "erp": _erp(o)}


@frappe.whitelist()
def mo(ma=None):
	"""Mở màn lên đơn mới (ma trống) hoặc một đơn đã có."""
	from vagabond import diem_ban, so_don
	from vagabond.tang_qua_don import KHUNG_GIO

	so_don._kiem_quyen()
	don = _xem(ma) if ma else None
	# Cửa hàng đã đóng không cho chọn mới, trừ khi đơn đang nằm ở đó.
	mo_cua = {c["ma"] for c in diem_ban.ds(chi_bat=True)} | {don["p"]["cua_hang"] if don else ""}
	ra = {"khung_gio": list(KHUNG_GIO), "cua_hang": [{"ma": c["ma"], "ten": c.get("ten_ngan") or c.get("ngan") or c.get("ten") or c["ma"], "dia_chi": c.get("dia_chi") or ""} for c in _ds_ch() if c["ma"] in mo_cua],
		"the": [{"k": k, "ten": t.TEN_CHIP[k]} for k in t.THE_CHON], "hom_nay": nowdate(), "duoc_ghi": 1 if _duoc_ghi() else 0, "bat": 1 if cua_don.bat() else 0}
	if don:
		ra["don"] = don
	return ra


@frappe.whitelist()
def tim_mon(tim=None):
	from vagabond import hop_thu_don

	_kiem_ghi()
	return hop_thu_don._tim_mon(tim, 30)


def _doc_p(du_lieu):
	p = json.loads(du_lieu) if isinstance(du_lieu, str) else du_lieu
	if not isinstance(p, dict):
		frappe.throw("Nội dung đơn không đọc được. Mở lại màn rồi thử lại.")
	return p


def _than(p, cu, ngay_cu=""):
	from vagabond.don_hang import _hoa_don_pancake

	ds_ch = _ds_ch()
	loi = t.loi_o(p, ds_ch, nowdate(), ngay_cu)
	if loi:
		frappe.throw("<br>".join("- " + x for x in loi), title="Đơn chưa đủ")
	hd = _hoa_don_pancake({"tax_code": p.get("mst"), "name": p.get("ten_cty"), "address": p.get("dia_chi_cty"), "email": p.get("email_hd")}) if p.get("hd") else None
	return t.than_don(p, cu, ds_ch, hd)


def _ghi(ham):
	try:
		return ham()
	except S.LoiDon as e:
		frappe.throw(str(e), title="Chưa lưu được đơn")


def _vet(ma, chu):
	frappe.get_doc({"doctype": "Comment", "comment_type": "Info", "reference_doctype": cua_don.DT, "reference_name": ma,
		"content": frappe.utils.escape_html(chu)}).insert(ignore_permissions=True)


@frappe.whitelist(methods=["POST"])
def luu(ma=None, du_lieu=None, phien_ban=None, khoa_gui=None, xac_nhan=0):
	"""Lưu đơn mới hoặc bản sửa. khoa_gui: khoá riêng của lần lên đơn, bấm hai lần chỉ ra một đơn."""
	_kiem_ghi()
	p = _doc_p(du_lieu)
	if not ma:
		if not cua_don.bat():
			frappe.throw("Sổ đơn ERP chưa bật. Lên đơn trên Pancake như cũ.")
		khoa_gui = str(khoa_gui or "").strip()[:60]
		if len(khoa_gui) < 12:
			frappe.throw("Mở lại màn Lên đơn rồi thử lại.")
		than = _than(p, {})
		than["account_name"] = frappe.db.get_value("User", frappe.session.user, "full_name") or frappe.session.user
		o = _ghi(lambda: cua_don.tao(than, nguon="Sales lên đơn", trang_thai=S.TT_XAC_NHAN if cint(xac_nhan) else S.TT_MOI, khoa_gui=khoa_gui))
		return dict(_xem(o["id"]), loi_nhan="Đã lên đơn %s." % o["id"])
	r, o = _doc(ma, khoa=True)
	khoa = _ly_do_khoa(o)
	if khoa:
		frappe.throw(khoa, title="Chưa sửa được")
	if str(phien_ban or "") != str(get_datetime(r.modified)):
		frappe.throw("Đơn vừa được đổi ở máy khác. Mở lại đơn để xem bản mới rồi sửa.", title="Đơn đã đổi")
	giao = get_datetime(r.giao_luc) if r.giao_luc else None
	cu = t.ra_man(o, giao, _ds_ch())
	thay = t.thay_doi(cu, p)
	than = _than(p, o, cu["ngay"])
	_ghi(lambda: cua_don.sua(r.name, than))
	if thay:
		_vet(r.name, "Sửa đơn: " + "; ".join(thay))
	return dict(_xem(r.name), loi_nhan="Đã lưu đơn %s." % r.name)


@frappe.whitelist(methods=["POST"])
def doi_trang_thai(ma=None, tt=None, ly_do=None):
	"""Xác nhận hoặc huỷ đơn. Đơn huỷ đã có tiền thì vào màn Đơn huỷ để hoàn cho khách."""
	_kiem_ghi()
	r, o = _doc(ma, khoa=True)
	sang = cint(tt)
	loi = t.loi_doi_tt(o["status"], sang, ly_do, _ly_do_khoa(o))
	if loi:
		frappe.throw(loi, title="Chưa đổi được")
	_ghi(lambda: cua_don.sua(r.name, {"status": sang}, ly_do=ly_do if sang == S.TT_HUY else None))
	_vet(r.name, "Huỷ đơn: %s" % ly_do if sang == S.TT_HUY else "Xác nhận đơn")
	chu = "Đã huỷ đơn %s." % r.name if sang == S.TT_HUY else "Đã xác nhận đơn %s." % r.name
	if sang == S.TT_HUY and o["prepaid"] > 0:
		chu += " Khách đã trả %s, làm hoàn tiền ở màn Đơn huỷ." % S.vnd(o["prepaid"])
	return dict(_xem(r.name), loi_nhan=chu)


@frappe.whitelist(methods=["POST"])
def ghi_da_tra(ma=None, cach=None, so=None):
	"""Ghi tổng số khách đã trả bằng MỘT cách (thay số cũ của cách đó). Tiền chuyển khoản có mã đơn thì
	hệ thống tự ghi, không ghi ở đây."""
	_kiem_ghi()
	if cach not in t.CACH_TRA:
		frappe.throw("Chọn cách khách trả tiền.")
	r, o = _doc(ma, khoa=True)
	khoa = _ly_do_khoa(o)
	if khoa:
		frappe.throw(khoa, title="Chưa ghi được")
	ten, so = t.CACH_TRA[cach][1], int(S.so(so))
	than, loi = t.ghi_tra(o, cach, so)
	if loi:
		frappe.throw(loi, title="Chưa ghi được")
	_ghi(lambda: cua_don.sua(r.name, than))
	_vet(r.name, "Ghi khách đã trả %s: %s" % (ten, S.vnd(so)))
	return dict(_xem(r.name), loi_nhan="Đã ghi %s %s." % (ten.lower(), S.vnd(so)))


@frappe.whitelist(methods=["POST"])
def lay_qr(ma=None, gui_zalo=0):
	"""Link trang mã QR của đơn, theo số còn thiếu. gui_zalo=1 thì gửi luôn tin Zalo cho khách."""
	from vagabond import qr_chuyen_khoan, thanh_toan

	_kiem_ghi()
	ma = _ma(ma)
	c, yc, minh_tinh, s84, ten = thanh_toan.chuan_bi_yeu_cau(ma)
	ra = {"link": thanh_toan.link_yeu_cau(c, yc), "so_tien": int(yc.so_tien or 0), "noi_dung": yc.noi_dung_ck or ma, "anh": qr_chuyen_khoan.anh_tu_chuoi(yc.qr_text)}
	if cint(gui_zalo):
		kq = thanh_toan._gui_yeu_cau(c, yc, ma, "zalo", minh_tinh, s84, ten)
		ra.update({"da_gui": kq["ok"], "loi_gui": "" if kq["ok"] else (kq["kenh"].get("zalo") or {}).get("loi") or "Zalo chưa nhận tin."})
	return ra
