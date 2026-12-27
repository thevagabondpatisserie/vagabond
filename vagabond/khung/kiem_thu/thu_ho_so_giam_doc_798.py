"""Ca kiểm v798: hồ sơ của giám đốc không bắt buộc bằng THPT và sơ yếu lý lịch (anh Việt 12/12/2026,
"Giám đốc mà nộp mấy cái đó làm gì"). Nhân viên khác giữ cài đặt chung. Dữ liệu giả."""

from pathlib import Path
from types import SimpleNamespace as NS
from unittest.mock import patch

from vagabond.khung.kiem_thu.nen import ca, dung, la
from vagabond import ho_so_nhan_su as hs_m

GOC = Path(__file__).resolve().parents[3]


def _hs_thieu_hoc_van():
	"""Hồ sơ đủ mọi mục bắt buộc trừ bằng THPT và sơ yếu lý lịch."""
	return {"ngay_sinh": "1990-01-01", "gioi_tinh": "Nam", "thuong_tru": "Phường Giả, TP HCM", "noi_o": "Phường Giả, TP HCM",
		"so_cccd": "079000000001", "ngay_cap": "2021-01-01", "ngan_hang": "Ngân hàng Giả", "so_tai_khoan": "0000001234",
		"chu_tai_khoan": "NGUYEN VAN GIA", "trinh_do": "", "bang_cap": [], "chung_chi": [],
		"tep": {"cccd_1": {"ten": "a.jpg"}, "cccd_2": {"ten": "b.jpg"}}}


@ca("v798, v1101 hồ sơ giám đốc: mọi mục thành Không bắt buộc, chỉ còn ngày sinh; mục Ẩn vẫn ẩn; nhân viên khác giữ Bắt buộc")
def _che_do():
	chung = {"bang_thpt": "bb", "syll": "bb", "so_cccd": "bb"}
	gd = hs_m.che_do_cua(chung, True)
	la("giám đốc", (gd["bang_thpt"], gd["syll"], gd["so_cccd"]), ("khong",) * 3)
	la("chỉ còn ngày sinh", [k for k, v in hs_m.che_do_cua({k: "bb" for k in hs_m.MUC_THEO_KHOA}, True).items() if v != "khong"], ["ngay_sinh"])
	la("mục 30 ngày cũng thôi", hs_m.che_do_cua({"khan_cap": "han"}, True)["khan_cap"], "khong")
	la("nhân viên", hs_m.che_do_cua(chung, False), chung)
	la("không đổi cài đặt chung", chung["syll"], "bb")
	la("mục đang ẩn vẫn ẩn", hs_m.che_do_cua({"syll": "an"}, True)["syll"], "an")
	la("cài đặt trống thì theo mặc định Bắt buộc rồi miễn", hs_m.che_do_cua({}, True).get("bang_thpt"), "khong")
	hs = _hs_thieu_hoc_van()
	thieu_nv = hs_m.con_thieu(hs, hs_m.che_do_cua({}, False), True)
	dung("nhân viên còn thiếu bằng THPT và sơ yếu lý lịch", len(thieu_nv) == 2 and all("Học vấn" in t for t in thieu_nv))
	la("giám đốc không còn thiếu", hs_m.con_thieu(hs, hs_m.che_do_cua({}, True), True), [])


@ca("v798 hồ sơ giám đốc: nhận ra theo vai của tài khoản đứng tên hồ sơ (Giám đốc, AP Giám đốc), không theo người đang xem")
def _theo_chu():
	vai = {"gd@example.com": ["Giám đốc"], "ap@example.com": ["AP Giám đốc"], "nv@example.com": ["Sales User"],
		"qt@example.com": ["System Manager"]}
	with patch.object(hs_m.frappe, "get_roles", lambda u=None: vai.get(u, [])), \
			patch.object(hs_m, "_cd", lambda: {"muc": {"bang_thpt": "bb", "syll": "bb"}}):
		la("giám đốc", hs_m.muc_cua(NS(nguoi_dung="gd@example.com"))["syll"], "khong")
		la("AP Giám đốc", hs_m.muc_cua(NS(nguoi_dung="ap@example.com"))["syll"], "khong")
		la("nhân viên", hs_m.muc_cua(NS(nguoi_dung="nv@example.com"))["syll"], "bb")
		la("quản trị kỹ thuật không được miễn", hs_m.muc_cua(NS(nguoi_dung="qt@example.com"))["syll"], "bb")
		la("hồ sơ chưa có tài khoản", hs_m.muc_cua(NS(nguoi_dung=None))["syll"], "bb")


@ca("v1101 giám đốc không bị nhắc hồ sơ ở đâu cả, kể cả chưa xác nhận bản đồng ý mới; nhân viên y như vậy vẫn bị nhắc")
def _khong_nhac():
	vai = {"gd@example.com": ["AP Giám đốc"], "nv@example.com": ["Sales User"]}
	with patch.object(hs_m.frappe, "get_roles", lambda u=None: vai.get(u, [])), \
			patch.object(hs_m, "_con_bo_sung", lambda d, cd=None: {"so": 2}):
		la("giám đốc, nhân viên", [hs_m.nhac_cua(NS(nguoi_dung=u)) for u in ("gd@example.com", "nv@example.com")], [None, {"so": 2}])


@ca("v798 mọi đường đọc mục bắt buộc của một hồ sơ đi qua muc_cua (gửi duyệt, màn hồ sơ, bổ sung, tóm tắt onboard, duyệt theo iPOS)")
def _mot_nguon():
	for tep in ("vagabond/ho_so_nhan_su.py", "vagabond/chuyen_ho_so.py"):
		src = (GOC / tep).read_text()
		la(tep + ": không còn con_thieu/tinh_phan đọc thẳng cài đặt chung", [d for d in src.splitlines()
			if ("con_thieu(" in d or "tinh_phan(" in d) and '["muc"]' in d], [])


class _Doc(NS):
	def get(self, k, d=None):
		return getattr(self, k, d)


def _gui_thu(nguoi, vai_chu):
	"""Chạy THẬT ho_so_nhan_su.gui với hồ sơ thiếu bằng THPT và sơ yếu lý lịch (đủ mọi mục khác)."""
	doc = _Doc(name="HSNS-GIA-1", nguoi_dung=nguoi, trang_thai=hs_m.CHUA_GUI, flags=NS())
	ghi = []

	class Loi(Exception):
		pass

	def throw(m, *a, **k):
		raise Loi(m)
	cd = {"muc": {"bang_thpt": "bb", "syll": "bb"}}
	with patch.object(hs_m.frappe, "get_roles", lambda u=None: vai_chu if u == nguoi else []), \
			patch.object(hs_m.frappe, "throw", throw), \
			patch.object(hs_m.frappe, "session", NS(user=nguoi), create=True), \
			patch.object(hs_m, "_mo_de_sua", lambda ma, b, v: (doc, None)), \
			patch.object(hs_m, "_hs", lambda d: _hs_thieu_hoc_van()), \
			patch.object(hs_m, "_cd", lambda: cd), \
			patch.object(hs_m, "_da_dong_y", lambda d: True), \
			patch.object(hs_m, "_tu_kiem", lambda d: {}), \
			patch.object(hs_m.tk, "chan_gui", lambda kq: ""), \
			patch.object(hs_m, "_vai", lambda: set(vai_chu)), \
			patch.object(hs_m, "_la_chu", lambda d: True), \
			patch.object(hs_m, "_tao_nhan_vien", lambda d: "HR-EMP-GIA-1"), \
			patch.object(hs_m, "_bay_gio", lambda: "2026-12-13 08:00:00"), \
			patch.object(hs_m, "_ghi_nk", lambda d, t, c="": ghi.append(t)), \
			patch.object(hs_m, "_luu", lambda d: ghi.append("luu")), \
			patch.object(hs_m, "_cho_man", lambda d: {"tt": d.trang_thai}):
		try:
			kq = hs_m.gui("HSNS-GIA-1", 1)
		except Loi as e:
			return "loi", str(e), ghi
		thieu_bs = hs_m._thieu_cua(doc)
	return kq["tt"], thieu_bs, ghi


@ca("v798 Codex #747: chạy THẬT nút Gửi duyệt: giám đốc thiếu bằng THPT và sơ yếu lý lịch vẫn gửi được và tự duyệt; nhân viên thiếu y như vậy bị chặn, không lưu")
def _gui_that():
	tt, thieu, ghi = _gui_thu("gd@example.com", ["Giám đốc"])
	la("giám đốc gửi được, tự duyệt", tt, hs_m.DA_DUYET)
	la("không còn thiếu để bổ sung", thieu, [])
	dung("đã lưu, có nhật ký tự duyệt", "luu" in ghi and "Tự duyệt hồ sơ của giám đốc" in ghi)
	tt, cau, ghi = _gui_thu("nv@example.com", ["Sales User"])
	la("nhân viên bị chặn", tt, "loi")
	dung("câu báo nêu đúng hai mục", "bằng tốt nghiệp thpt" in cau and "sơ yếu lý lịch" in cau)
	la("nhân viên không lưu gì", ghi, [])
