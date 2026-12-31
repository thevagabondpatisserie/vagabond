"""Đổi điện thoại chấm công: máy CŨ xác nhận thì hệ thống duyệt máy mới luôn (anh Việt 30/12/2026: "Máy duyệt là chính").

Mã app chỉ nhận ra trình duyệt và ảnh không được so khuôn mặt, nên căn cứ duy nhất là chiếc máy đã duyệt đang mở app bằng đúng tài
khoản đó. Xác nhận xong thì máy cũ ngưng chấm: một người không giữ hai máy, nếu không thì đưa máy mới cho người khác là chấm hộ được.
Máy cũ mất, hỏng, không trả lời trong CHO_PHUT; đổi lần nữa trong LAI_NGAY ngày; máy từng dùng cho người khác: về người phụ trách,
không tự từ chối. Cùng công tắc may_duyet_don với các đơn khác.
"""

import datetime

import frappe

from vagabond import cham_cong as cc

CHO_PHUT, LAI_NGAY = 30, 90
CHO_MAY_CU = "Đang chờ điện thoại cũ xác nhận trong %d phút." % CHO_PHUT
KHONG_PHAI = "Điện thoại cũ báo: không phải người này đổi máy. Hỏi lại trước khi duyệt."
DA_THAY = "Đã thay"


def dang_cho(r, bay_gio):
	"""THUẦN: đơn còn trong thời gian chờ máy cũ, chưa phải nhắc người duyệt."""
	return r.get("loai") == "thiet_bi" and r.get("thong_tin") == CHO_MAY_CU and \
		cc.luc(bay_gio) - cc.luc(r.get("creation")) < datetime.timedelta(minutes=CHO_PHUT)


def _hoi_duoc(cd, nv, ma, bg):
	"""Có hỏi máy cũ được không. ma: mã băm của máy mới. Gọi SAU khi khoá người."""
	from vagabond import yeu_cau_ns as yc
	if not cd.get("may_duyet_don") or not cd.get("chi_thiet_bi"):
		return False
	if not frappe.db.exists(cc.DT_TB, {"nhan_vien": nv, "trang_thai": "Đã duyệt", "ma": ["!=", ma]}):
		return False
	if frappe.db.exists(cc.DT_TB, {"ma": ma, "nhan_vien": ["!=", nv]}) or frappe.db.exists(cc.DT_LUOT, {"thiet_bi": ma, "nhan_vien": ["!=", nv]}):
		return False
	return not frappe.db.exists(yc.DT, {"nhan_vien": nv, "loai": "thiet_bi", "trang_thai": yc.DA_DUYET, "ngay": [">", bg.date() - datetime.timedelta(days=LAI_NGAY)]})


def khi_tao(doc, ma, cd, bg):
	"""Đơn Thiết bị mới vừa tạo: hỏi được máy cũ thì ghi dấu và báo điện thoại. Trả True khi có hỏi."""
	if not _hoi_duoc(cd, doc.nhan_vien, ma, bg):
		return False
	frappe.db.set_value(doc.doctype, doc.name, "thong_tin", CHO_MAY_CU, update_modified=False)
	if not frappe.flags.get("vagabond_kiem_that"):
		nguoi = doc.nguoi_gui

		def bao():
			try:
				frappe.enqueue("vagabond.thong_bao.gui", queue="short", nguoi=nguoi, tieu_de="Bạn đang đổi điện thoại?",
					than="Mở Chấm công trên điện thoại CŨ và bấm xác nhận trong %d phút là máy mới dùng được ngay." % CHO_PHUT, duong_dan="/cham-cong", tag="doimay", giu_phut=CHO_PHUT)
			except Exception:
				frappe.log_error(frappe.get_traceback(), "doi_may: bao")
		frappe.db.after_commit.add(bao)
	return True


def cho_man(hs, tb_tt, cd, bg):
	"""Thẻ hỏi trên máy ĐÃ DUYỆT của chính người đó: {"ma"} của đơn đang chờ, hoặc None."""
	from vagabond import yeu_cau_ns as yc
	if tb_tt != "dung" or not cd.get("may_duyet_don"):
		return None
	r = frappe.get_all(yc.DT, filters={"nhan_vien": hs.nhan_vien, "loai": "thiet_bi", "trang_thai": yc.CHO_DUYET, "thong_tin": CHO_MAY_CU},
		fields=["name", "loai", "thong_tin", "creation"], order_by="creation desc", limit_page_length=1)
	return {"ma": r[0].name, "luc": str(r[0].creation)[11:16]} if r and dang_cho(r[0], bg) else None


@frappe.whitelist(methods=["POST"])
def tra_loi(ma=None, dung=None, tb=None):
	"""Máy cũ trả lời. dung=1: đúng là đổi máy, duyệt máy mới và ngưng máy này. dung=0: không phải, để người phụ trách xem."""
	hs = cc.toi()
	if not hs:
		frappe.throw("Tài khoản chưa nối với hồ sơ nhân viên. Báo Kế toán.")
	if not frappe.flags.get("vagabond_kiem_that"):
		frappe.db.rollback()     # chưa ghi gì; bỏ ảnh chụp cũ để đọc được số mới nhất sau khi có khoá
	return _tra_loi(hs, ma, int(dung or 0), tb)


def _tra_loi(hs, ma, dung, tb, bay_gio=None):
	from vagabond import may_duyet_ns, tang_ca
	from vagabond import yeu_cau_ns as yc
	tang_ca._khoa_nguoi(hs.nhan_vien)
	doc = yc._doc_khoa(ma)
	cd, bg = cc._cd(), cc.luc(bay_gio) or cc._bay_gio()
	if doc.loai != "thiet_bi" or doc.nhan_vien != hs.nhan_vien:
		frappe.throw("Yêu cầu này không phải của bạn.", frappe.PermissionError)
	if doc.trang_thai != yc.CHO_DUYET:
		return {"xong": 0, "cau": "Yêu cầu đổi máy này đã xử lý xong: %s." % doc.trang_thai.lower()}
	ds_tb = frappe.get_all(cc.DT_TB, filters={"nhan_vien": hs.nhan_vien}, fields=["name", "ma", "trang_thai"], limit_page_length=0)
	_goc, ma_nay, tt = cc.chon_ma_tb(tb, cc._ck_tb(), ds_tb)
	nay = next((x.name for x in ds_tb if x.ma == ma_nay), None)
	if tt != "dung" or not nay or nay == doc.thiet_bi:
		frappe.throw("Mở trên điện thoại cũ đã đăng ký rồi mới xác nhận được.", frappe.PermissionError)
	if not dang_cho(doc, bg):
		frappe.throw("Đã quá %d phút. Người phụ trách sẽ duyệt điện thoại mới." % CHO_PHUT)
	if not dung:
		doc.thong_tin = KHONG_PHAI
		yc._nk(doc, "Báo không phải mình đổi máy", "Trả lời từ điện thoại cũ")
	else:
		if not _hoi_duoc(cd, hs.nhan_vien, next((x.ma for x in ds_tb if x.name == doc.thiet_bi), ""), bg):
			frappe.throw("Điện thoại mới này phải do người phụ trách duyệt.")
		yc._ap_dung(doc)
		frappe.db.set_value(cc.DT_TB, nay, "trang_thai", DA_THAY)
		doc.trang_thai = yc.DA_DUYET
		doc.thong_tin = may_duyet_ns.DAU_DUYET + "điện thoại cũ đã xác nhận."
		yc._nk(doc, "Duyệt", doc.thong_tin, "Hệ thống")
	doc.ban_luu = int(doc.ban_luu or 0) + 1
	doc.flags.vgb_yc = True
	doc.save(ignore_permissions=True)
	if not dung:
		from vagabond import nhac_duyet_ns
		nhac_duyet_ns.xep(doc.name)
	return {"xong": 1, "cau": "Điện thoại mới đã dùng được. Máy này ngưng chấm công." if dung else "Đã báo người phụ trách. Điện thoại kia chưa chấm công được."}
