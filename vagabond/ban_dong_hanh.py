"""Bạn đồng hành trên màn Chấm công (v874, anh Việt duyệt 16/12/2026, PR 808).

Mỗi nhân viên chọn một trong 8 bạn nhỏ. Bạn lớn dần theo số ca đã đi làm (mốc cỡ nằm ở app,
BDH_CAP trong bep/87-cham-cong.js), không phạt: nghỉ phép, ốm, đi muộn không làm tụt cỡ.
Máy chủ chỉ lưu mã bạn đã chọn trên hồ sơ nhân sự và đếm số ca."""
import frappe

# Cùng thứ tự, cùng mã với BDH_DS trong bep/87-cham-cong.js (ca thu_ban_dong_hanh_874 chốt hai nơi khớp).
DS_MA = ("chu-tieu", "be-sen", "meo-muop", "banh-sung-bo", "rua-cham-rai", "gau-truc", "than-den", "canh-cut-dau-bep")


def ma_hop_le(ma):
	"""THUẦN: mã bạn đồng hành người dùng gửi lên, đã cắt khoảng trắng; mã lạ thì None."""
	ma = str(ma or "").strip()
	return ma if ma in DS_MA else None


def dem_ca(nhan_vien):
	"""Số ca đã đi làm: dòng lịch đã gửi (hoặc ca phát sinh chờ duyệt) có giờ vào thật."""
	from vagabond import cham_cong as cc
	if not nhan_vien:
		return 0
	return frappe.db.count(cc.DT_LICH, {"nhan_vien": nhan_vien, "vao_luc": ["is", "set"],
		"trang_thai": ["in", [cc.DA_GUI, cc.CHO_DUYET]]})


def cho_man(hs):
	"""Phần Bạn đồng hành trong cham_cong.cua_toi: mã đã chọn (trống là chưa chọn) và số ca."""
	ma = frappe.db.get_value("Vagabond Ho So Nhan Su", hs.name, "ban_dong_hanh") or ""
	return {"ma": ma_hop_le(ma) or "", "so_ca": dem_ca(hs.nhan_vien)}


@frappe.whitelist(methods=["POST"])
def chon(ma=None):
	"""Chọn hoặc đổi bạn đồng hành của chính mình. Đổi bạn không mất số ca."""
	from vagabond import cham_cong as cc
	m = ma_hop_le(ma)
	if not m:
		frappe.throw("Bạn đồng hành này không có trong danh sách. Tải lại app rồi chọn lại.")
	hs = cc.toi()
	if not hs:
		frappe.throw("Tài khoản chưa nối với hồ sơ nhân viên nên chưa chọn được bạn đồng hành. Báo Kế toán.")
	frappe.db.set_value("Vagabond Ho So Nhan Su", hs.name, "ban_dong_hanh", m, update_modified=False)
	return {"ma": m}
