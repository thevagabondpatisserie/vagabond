# -*- coding: utf-8 -*-
"""v727: giám đốc duyệt hồ sơ APP mà tiền đã đi thì máy tự ghi nhận Đã thanh toán.

Anh Việt chọn 07/12/2026: hồ sơ đã có uỷ nhiệm chi và dòng sao kê SePay mang
mã hồ sơ, đúng số tiền, thì lúc giám đốc bấm Duyệt máy ghi nhận luôn. Thiếu gì
thì hồ sơ giữ Đã duyệt, lý do ghi lên hồ sơ, lượt duyệt không hỏng.
"""
from unittest.mock import patch

import frappe

from vagabond import ho_so_tt as hs
from vagabond import tu_ghi_nhan_app as tg
from vagabond.khung.kiem_thu.nen import ca, dung, la

DU = dict(da_duyet=True, phai_chuyen=4830000, tam_ung=0, co_can_ung=False, so_unc=1,
	co_gd=True, theo_mau=False, so_dong=1, tien_gd=4830000)


def _xet(**doi):
	k = dict(DU)
	k.update(doi)
	return tg.ly_do_chua_tu_ghi(**k)


@ca("v727 tự ghi nhận: chỉ khi đủ UNC, sao kê mang mã, một dòng, đúng số tiền, không tạm ứng")
def _dieu_kien():
	la("đủ điều kiện", _xet(), "")
	la("lệch đúng 1 đồng vẫn đủ", _xet(tien_gd=4830001), "")
	la("dòng còn nguyên đủ", _xet(tien_con_lai=4830000), "")
	for ten, doi, chu in [
		("chưa duyệt", dict(da_duyet=False), "chưa ở bước Đã duyệt"),
		("thiếu UNC", dict(so_unc=0), "uỷ nhiệm chi"),
		("chưa có sao kê", dict(co_gd=False, tien_gd=0), "Chưa thấy dòng sao kê"),
		("khớp theo mẫu NCC", dict(theo_mau=True), "mẫu nhà cung cấp"),
		("tách hai dòng", dict(so_dong=2), "nhiều dòng sao kê"),
		("lệch 2 đồng", dict(tien_gd=4830002), "khác số phải chuyển"),
		("chuyển thiếu", dict(tien_gd=4000000), "khác số phải chuyển"),
		("có tạm ứng", dict(tam_ung=100000), "tạm ứng"),
		("cấn ứng", dict(co_can_ung=True), "tạm ứng"),
		("không còn phải chuyển", dict(phai_chuyen=0), "không còn số phải chuyển"),
		("số phải chuyển hỏng", dict(phai_chuyen=None), "Chưa tính được"),
		# Codex #665, bench 23a2601: ERPNext chặn đọc tài khoản kế toán dưới vai giám đốc.
		("người duyệt không có vai kế toán", dict(co_vai_ke_toan=False), "không có quyền kế toán"),
		# Codex #665 vòng 2: dòng đã có phần dùng cho chứng từ khác.
		("dòng còn thiếu phần", dict(tien_con_lai=2000000), "phần dùng cho chứng từ khác"),
	]:
		ly = _xet(**doi)
		dung("%s: phải chặn, nhận '%s'" % (ten, ly), chu in ly)


class _Loi(frappe.ValidationError):
	pass


@ca("v727 tự ghi nhận: đủ điều kiện thì đi đúng thân ghi nhận của kế toán, đúng dòng sao kê, có thư báo")
def _di_than():
	goi = {}

	def xet(name):
		frappe.flags["vgb_tu_ghi_nhan_gd"] = "BT-GIA-01"
		return ""

	def ghi(name, **k):
		goi.update(k, name=name)
		return {"ok": 1, "but_toan": "PE-GIA-01", "thu": {"gui": 1}}

	with patch.object(tg, "_xet", side_effect=xet), patch.object(hs, "_ghi_nhan_da_tra", side_effect=ghi), \
			patch.object(hs, "_ghi_vet") as vet, patch.object(frappe.db, "rollback") as lui:
		kq = tg.thu_sau_duyet("APP-GIA-01")
	la("ghi nhận", kq["ok"], 1)
	la("bút toán trả về", kq["but_toan"], "PE-GIA-01")
	la("đúng dòng sao kê", goi.get("ma_giao_dich"), "BT-GIA-01")
	la("thư báo NCC tự đi như nút tay", goi.get("gui_thu"), 1)
	dung("không có đường ghi sổ sớm", not goi.get("ly_do_som"))
	la("không lùi", lui.call_count, 0)
	dung("ghi vết tự ghi nhận", "Tự ghi nhận" in vet.call_args[0][1])
	dung("dọn cờ dòng sao kê", "vgb_tu_ghi_nhan_gd" not in frappe.flags)


@ca("v727 tự ghi nhận: hàng rào cũ ném lỗi thì lùi điểm lưu, hồ sơ giữ Đã duyệt, không nổi lỗi lên lượt duyệt")
def _hong():
	frappe.local.message_log = ["tin cũ"]

	def xet(name):
		frappe.flags["vgb_tu_ghi_nhan_gd"] = "BT-GIA-02"
		return ""

	def ghi(name, **k):
		frappe.local.message_log.append("tin của lượt hỏng")
		raise _Loi("Bút toán vừa sinh chưa khớp")

	with patch.object(tg, "_xet", side_effect=xet), patch.object(hs, "_ghi_nhan_da_tra", side_effect=ghi), \
			patch.object(hs, "_ghi_vet") as vet, patch.object(frappe.db, "rollback") as lui:
		kq = tg.thu_sau_duyet("APP-GIA-02")
	la("không ghi nhận", kq["ok"], 0)
	dung("nói lý do", "chưa khớp" in kq["vi_sao"])
	la("lùi đúng điểm lưu", lui.call_args[1].get("save_point"), "vgb_tu_ghi_nhan_app")
	la("trả lại tin cũ, bỏ tin lượt hỏng", frappe.local.message_log, ["tin cũ"])
	dung("ghi vết chưa tự ghi", "Chưa tự ghi nhận" in vet.call_args[0][1])
	dung("dọn cờ dòng sao kê", "vgb_tu_ghi_nhan_gd" not in frappe.flags)

	with patch.object(tg, "_xet", return_value="Chưa đính uỷ nhiệm chi."), \
			patch.object(hs, "_ghi_nhan_da_tra") as ghi2, patch.object(hs, "_ghi_vet"), patch.object(frappe.db, "rollback"):
		kq = tg.thu_sau_duyet("APP-GIA-03")
	la("thiếu điều kiện thì không gọi thân ghi sổ", ghi2.call_count, 0)
	la("lý do về màn hình", kq["vi_sao"], "Chưa đính uỷ nhiệm chi.")


class _Ho(frappe._dict):
	def __getattr__(self, k):
		return self.get(k)

	def __setattr__(self, k, v):
		self[k] = v

	def save(self, **k):
		self["da_luu"] = 1

	def reload(self):
		pass


@ca("v727 tự ghi nhận chỉ chạy sau bước giám đốc, không chạy ở bước kế toán; cửa kế toán vẫn kiểm vai")
def _chi_buoc_gd():
	for buoc, tt, goi_tu in [("gd", hs.TT_CHO_GD, 1), ("fin", hs.TT_CHO_FIN, 0)]:
		doc = _Ho(name="APP-GIA-04", trang_thai=tt, nguoi_tao="nguoi-lap@gia", fin_boi="ke-toan@gia",
			loai="NCC", flags=frappe._dict())
		with patch.object(frappe, "get_doc", return_value=doc), patch.object(hs, "_kiem"), \
				patch.object(hs, "_vai", return_value={"System Manager"}), patch.object(hs, "_ghi_vet"), \
				patch.object(frappe.db, "commit"), patch.object(hs, "_dat_buoc_gui", create=True), \
				patch.object(tg, "thu_sau_duyet", return_value={"ok": 1, "but_toan": "PE-GIA"}) as tu:
			kq = hs.duyet("APP-GIA-04", buoc)
		la("%s: số lần gọi tự ghi nhận" % buoc, tu.call_count, goi_tu)
		if goi_tu:
			la("trả trạng thái đã thanh toán cho màn hình", kq["trang_thai"], hs.TT_DA_TRA)
			la("kèm kết quả tự ghi nhận", kq["tu_ghi_nhan"]["but_toan"], "PE-GIA")

	def cam(*a, **k):
		raise _Loi("Bạn không có quyền ghi nhận thanh toán")

	with patch.object(hs, "_kiem", side_effect=cam), patch.object(hs, "_ghi_nhan_da_tra") as than:
		try:
			hs.danh_dau_da_tra("APP-GIA-05")
		except _Loi:
			pass
	la("không vai kế toán thì không vào thân", than.call_count, 0)



@ca("v727 Codex #665 vòng 2: so số tiền GỐC của dòng sao kê, không so tổng phần phân bổ của bộ")
def _tien_goc():
	from vagabond import bo_sao_ke_db as bs
	from vagabond import doi_chieu_app as dc
	from vagabond import tra_tien_app as tt

	def thu(goc_rut, con):
		goc = _Ho(name="BT-GIA-10", withdrawal=goc_rut)
		tong = _Ho(name="BT-GIA-10", withdrawal=5000000, flags=frappe._dict(bo_sao_ke=[goc], theo_mau=False))
		doc = _Ho(name="APP-GIA-10", trang_thai=hs.TT_DA_DUYET, flags=frappe._dict())
		with patch.object(frappe, "get_doc", return_value=doc), \
				patch.object(hs, "_so_phai_chuyen", return_value={"tong": 5000000, "tam_ung": 0, "con": 5000000}), \
				patch.object(hs, "_do_chinh_xac", return_value=0), patch.object(dc, "chon", return_value=tong), \
				patch.object(tt, "dem_unc", return_value=1), patch.object(bs, "con_lai", return_value=con), \
				patch.object(frappe, "get_roles", return_value=["Accounts User"]):
			ly = tg._xet("APP-GIA-10")
		frappe.flags.pop("vgb_tu_ghi_nhan_gd", None)
		return ly

	dung("dòng gốc 10 triệu, bộ phân bổ 5 triệu: phải chặn", "khác số phải chuyển" in thu(10000000, 5000000))
	la("dòng gốc 5 triệu còn nguyên: cho", thu(5000000, 5000000), "")
	dung("dòng gốc 5 triệu, chứng từ khác đã giữ 1 triệu: chặn", "chứng từ khác" in thu(5000000, 4000000))
