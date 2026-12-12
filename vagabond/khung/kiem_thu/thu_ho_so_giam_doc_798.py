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


@ca("v798 hồ sơ giám đốc: bằng THPT, sơ yếu lý lịch thành Không bắt buộc; mục Ẩn vẫn ẩn; nhân viên khác giữ Bắt buộc")
def _che_do():
	chung = {"bang_thpt": "bb", "syll": "bb", "so_cccd": "bb"}
	gd = hs_m.che_do_cua(chung, True)
	la("giám đốc", (gd["bang_thpt"], gd["syll"], gd["so_cccd"]), ("khong", "khong", "bb"))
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


@ca("v798 mọi đường đọc mục bắt buộc của một hồ sơ đi qua muc_cua (gửi duyệt, màn hồ sơ, bổ sung, tóm tắt onboard, duyệt theo iPOS)")
def _mot_nguon():
	for tep in ("vagabond/ho_so_nhan_su.py", "vagabond/chuyen_ho_so.py"):
		src = (GOC / tep).read_text()
		la(tep + ": không còn con_thieu/tinh_phan đọc thẳng cài đặt chung", [d for d in src.splitlines()
			if ("con_thieu(" in d or "tinh_phan(" in d) and '["muc"]' in d], [])
