# -*- coding: utf-8 -*-
"""Financier Kiểm Kế tự ghi sổ mỗi sáng các khoản giám đốc đã duyệt chi (v1397).

Anh Việt chọn trên thẻ 02/01/2027 10:12 cho câu "Cho Financier Kiểm Kế tự ghi sổ hằng ngày khoản nào?":
"Chỉ khoản anh đã duyệt chi". Gồm hồ sơ thanh toán, phiếu trả trước nhà cung cấp và dòng của lô chi mà giám đốc
đã ký. Phí ngân hàng, thẻ Visa, hoá đơn mua, tiền khách trả: Kế toán vẫn bấm Duyệt.

CỔNG KẾ TOÁN (H10.5): không có bút toán kiểu mới. Máy chỉ bấm thay đúng hai nút Kế toán đang bấm, "Ghi nhận đã
thanh toán" và "Ghi nhận các dòng đã khớp", nên mọi điều kiện của hai nút giữ nguyên: uỷ nhiệm chi, dòng sao kê
đúng mã, đúng số tiền, đúng tài khoản. Máy còn chặt hơn người:
- phải có chữ ký giám đốc trên chính hồ sơ (Duyệt chi trước chỉ qua kế toán thì không tính);
- hồ sơ từng bị huỷ bút toán thì để Kế toán, máy không ghi lại thứ người vừa gỡ;
- tiền ra trước MOC thì để Kế toán: máy không ghi lùi vào kỳ cũ;
- phiếu hoàn tiền khách, dòng lô đi từ tài khoản khác tài khoản khai: để Kế toán xem.

Trước bản này máy chỉ thử lúc giám đốc duyệt và lúc đính uỷ nhiệm chi, nên sao kê về sau thì Kế toán phải nhớ bấm.
"""

# Tiền ra trước ngày này máy không tự ghi: năm 2026 đang khoá sổ, Kế toán ghi tay nếu còn.
MOC = "2027-01-01"
LUC_CHUA = "ở lượt buổi sáng"
LUC_XONG = "ở lượt buổi sáng của Financier Kiểm Kế, giám đốc đã duyệt trước"


def du_moc(ngay, moc=MOC):
	"""THUẦN. Ngày tiền ra có từ mốc trở đi không. Không rõ ngày thì không."""
	n = str(ngay or "")[:10]
	return len(n) == 10 and n >= moc


def duoc_xet(ho_so, da_huy):
	"""THUẦN. Mã các hồ sơ giám đốc đã ký và chưa từng bị huỷ bút toán.

	ho_so: [{name, gd_boi}] đang ở Đã duyệt; da_huy: tập mã có bút toán đã huỷ."""
	return [h["name"] for h in ho_so if str(h.get("gd_boi") or "").strip() and h["name"] not in da_huy]


# ================================================================== CHẠM HỆ

import frappe  # noqa: E402

DT_HS = "Vagabond Ho So TT"
PE = "Payment Entry"


def _ho_so(trong=None):
	from vagabond import ho_so_tt as hs

	loc = {"trang_thai": hs.TT_DA_DUYET}
	if trong is not None:
		loc["name"] = ["in", list(trong) or [""]]
	ds = frappe.get_all(DT_HS, filters=loc, fields=["name", "gd_boi"], order_by="creation asc, name asc", limit_page_length=0)
	if not ds:
		return []
	huy = set()
	for dt in hs.DT_BUT_TOAN:
		huy.update(frappe.get_all(dt, filters={"vgb_ho_so_tt": ["in", [h["name"] for h in ds]], "docstatus": 2},
			pluck="vgb_ho_so_tt", limit_page_length=0))
	return duoc_xet(ds, huy)


def _phieu(trong=None):
	from vagabond import lo_chi as lc
	from vagabond import lo_chi_tra_truoc as tt

	return [x["ho_so"] for x in tt.ung_vien() if x["trang_thai"] == lc.HS_DA_DUYET and (trong is None or x["ho_so"] in trong)]


def _ngay_gd(ten):
	return frappe.db.get_value("Bank Transaction", ten, "date") if ten else None


def _san_sang(name, phieu):
	"""Chỉ ĐỌC: hồ sơ hay phiếu này có đúng một dòng sao kê riêng, từ mốc, để thử ghi chưa.

	Chưa thì im: lý do đã nằm ở màn Sao kê chưa có chứng từ, ghi lên dòng thời gian mỗi sáng là rác."""
	from vagabond import tu_ghi_nhan_app as tg

	if phieu:
		from vagabond import duyet_chi as dc

		if not dc._so_unc(frappe.get_doc(PE, name)):
			return False
		bc = dc.tien_ra(name)
		return bc["so_gd"] == 1 and not bc["lo"] and du_moc(_ngay_gd(bc["ma_gd"]))
	from vagabond.tra_tien_app import dem_unc

	if not dem_unc(name):
		return False
	tin_cu = list(getattr(frappe.local, "message_log", None) or [])
	try:
		return not tg._xet(name) and du_moc(_ngay_gd(frappe.flags.get("vgb_tu_ghi_nhan_gd")))
	except frappe.ValidationError:
		frappe.local.message_log = tin_cu
		return False
	finally:
		frappe.flags.pop("vgb_tu_ghi_nhan_gd", None)


def _mot(name, phieu):
	"""Thử một hồ sơ hay phiếu. Trả 1 khi lượt này ghi được."""
	from vagabond import tu_ghi_nhan_app as tg
	from vagabond.lo_chi import _lo_khac, dong_lo_xong

	if not _san_sang(name, phieu):
		return 0
	kq = tg._thu(name, LUC_CHUA, LUC_XONG, mot_lan=True)
	frappe.db.commit()
	if not kq.get("ok") or kq.get("da_lam_roi"):
		return 0
	lo = _lo_khac(name)
	if lo:
		dong_lo_xong(lo)
	return 1


def _lo(trong=None):
	from vagabond import lo_chi as lc

	loc = {"trang_thai": ["in", list(lc.TT_SONG)]}
	if trong is not None:
		loc["name"] = ["in", list(trong) or [""]]
	return frappe.get_all(lc.DT, filters=loc, pluck="name", order_by="creation asc, name asc", limit_page_length=0)


def _mot_lo(ma, duoc):
	"""Ghi phần của các dòng đã ký nằm trên dòng sao kê gộp cả lô. Trả số dòng ghi được."""
	from vagabond import lo_chi as lc

	chon = [t for t in frappe.get_all(lc.DT_DONG, filters={"parent": ma, "parenttype": lc.DT}, pluck="ho_so",
		order_by="idx asc", limit_page_length=0) if t in duoc]
	return sum(1 for x in lc.may_ghi_khop(ma, chon, lambda bt: du_moc(_ngay_gd(bt))) if x["ok"]) if chon else 0


def chay(ds_ho_so=None, ds_phieu=None, ds_lo=None):
	"""Lịch 07:50 mỗi ngày, trước tin buổi sáng của Kế toán. Trả {"rieng": số khoản, "lo": số dòng lô}.

	Mỗi khoản một lượt lưu riêng: khoản hỏng lùi riêng nó, khoản sau vẫn chạy. Chạy lại không ghi hai lần vì
	khoản đã ghi không còn ở Đã duyệt. Không đặt trần số khoản: khoản cũ chưa ghi được không chặn khoản mới.
	Ba danh sách: chỉ xét đúng các mã này (ca kiểm tích hợp, không đụng chứng từ thật); None là tất cả."""
	kq = {"rieng": 0, "lo": 0}

	def thu(ma, ham):
		try:
			so = ham()
			frappe.db.commit()
			return so
		except Exception:
			frappe.db.rollback()
			frappe.log_error(frappe.get_traceback(), "may_ghi_khoan_duyet: %s" % ma)
			return 0

	ho_so = _ho_so(ds_ho_so)
	phieu = _phieu(ds_phieu)
	for ten in ho_so:
		kq["rieng"] += thu(ten, lambda: _mot(ten, False))
	for ten in phieu:
		kq["rieng"] += thu(ten, lambda: _mot(ten, True))
	duoc = set(ho_so) | set(phieu)
	for ma in _lo(ds_lo) if duoc else []:
		kq["lo"] += thu(ma, lambda: _mot_lo(ma, duoc))
	return kq
