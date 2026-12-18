# -*- coding: utf-8 -*-
"""v741 Mời nhân viên (anh Việt 08/12/2026, PR 678).

Ca ở đây chạy phép THUẦN của vagabond/moi_nhan_vien.py: đọc form mời (mã bộ phận, điểm làm
người dùng chọn được kiểm lại, sổ mẫu lỗi loại 12), máy trạng thái lời mời, luật huỷ lời mời,
lời mời dán Zalo và email mời. Hành vi màn app ở hanh_vi/moi_nhan_vien_741.js.
Dữ liệu giả cùng dạng.
"""

from datetime import date

from vagabond.khung.kiem_thu.nen import ca, dung, la
from vagabond import moi_nhan_vien as m

BP = {"BEP", "QUAY"}
DIEM = {"D1": "Quầy Giả Một"}
NV = {"loai": "nhan_vien", "ho_ten": "  Phan   Gia Huy ", "email": "Huy.Gia@Vi-du.vn", "sdt": "090 000 0412",
	"bo_phan": "BEP", "diem": "D1", "ngay_bat_dau": "2026-12-15", "loai_nv": "Toàn thời gian"}


@ca("v741 form mời nhân viên: đủ ô thì sạch, họ tên gọn khoảng trắng, email viết thường, số điện thoại bỏ dấu cách")
def _form_du():
	loi, ra = m.kiem_moi(NV, BP, DIEM)
	la("không lỗi", loi, "")
	la("họ tên", ra["ho_ten"], "Phan Gia Huy")
	la("email", ra["email"], "huy.gia@vi-du.vn")
	la("sdt", ra["sdt"], "0900000412")
	la("bộ phận", ra["bo_phan"], "BEP")
	la("điểm và tên điểm", (ra["diem"], ra["ten_diem"]), ("D1", "Quầy Giả Một"))
	la("ngày bắt đầu", ra["ngay_bat_dau"], date(2026, 12, 15))


@ca("v741 form mời: thiếu họ tên, email sai, loại lạ, số điện thoại ngắn đều bị chặn kèm câu chữ")
def _form_sai():
	def loi(**k):
		d = dict(NV)
		d.update(k)
		return m.kiem_moi(d, BP, DIEM)[0]
	la("thiếu họ tên", loi(ho_ten="  "), "Chưa nhập họ tên.")
	dung("email thiếu @", loi(email="huy.vi-du.vn").startswith("Email chưa đúng"))
	dung("email có khoảng trắng", loi(email="huy gia@vi-du.vn").startswith("Email chưa đúng"))
	dung("loại lạ", loi(loai="quan_tri").startswith("Loại tài khoản không hợp lệ"))
	la("số điện thoại ngắn", loi(sdt="0901"), "Số điện thoại chưa đúng.")
	la("số điện thoại trống thì được", loi(sdt=""), "")
	la("ngày sai", loi(ngay_bat_dau="15/12/2026"), "Ngày bắt đầu chưa đúng.")
	la("ngày trống thì được", loi(ngay_bat_dau=""), "")
	la("không phải dict", m.kiem_moi("chuỗi", BP, DIEM)[0], "Chưa nhập họ tên.")


@ca("v741 loại 12: bộ phận, điểm làm gửi lên phải có trong danh mục, không tin mã từ màn")
def _danh_muc():
	def loi(**k):
		d = dict(NV)
		d.update(k)
		return m.kiem_moi(d, BP, DIEM)[0]
	la("thiếu bộ phận", loi(bo_phan=""), "Chưa chọn bộ phận.")
	dung("bộ phận không có", loi(bo_phan="KHO").startswith("Bộ phận đã chọn không còn"))
	dung("điểm không có", loi(diem="D9").startswith("Điểm làm đã chọn không còn"))
	la("điểm để trống thì được", loi(diem=""), "")
	la("danh mục rỗng thì chặn", m.kiem_moi(NV, set(), {})[0][:20], "Bộ phận đã chọn khôn")


@ca("v741 mời Phòng Nhân sự: không cần bộ phận, điểm, ngày; có gửi lên cũng bỏ")
def _pns():
	loi, ra = m.kiem_moi({"loai": "pns", "ho_ten": "Phòng Nhân sự Giả", "email": "ns@doi-tac.vn",
		"bo_phan": "KHO", "diem": "D9"}, BP, DIEM)
	la("không lỗi", loi, "")
	la("bỏ bộ phận, điểm", (ra["bo_phan"], ra["diem"], ra["ngay_bat_dau"]), ("", "", None))


@ca("v741 trạng thái lời mời: tắt, Phòng Nhân sự, hồ sơ đã duyệt, chờ duyệt, chưa đăng nhập, đã đăng nhập")
def _trang_thai():
	la("tài khoản tắt thắng mọi thứ", m.trang_thai("Đã duyệt", True, False), "tat")
	la("PNS chưa đăng nhập", m.trang_thai(None, False, True, la_pns=True), "cho_mk")
	la("PNS đã đăng nhập", m.trang_thai(None, True, True, la_pns=True), "vao_lam")
	la("hồ sơ đã duyệt dù chưa đăng nhập", m.trang_thai("Đã duyệt", False, True), "vao_lam")
	la("chờ duyệt", m.trang_thai("Chờ duyệt", True, True), "cho_duyet")
	la("trả lại, đã đăng nhập", m.trang_thai("Trả lại", True, True), "cho_hs")
	la("chưa gửi, chưa đăng nhập", m.trang_thai("Chưa gửi", False, True), "cho_mk")
	la("chưa gửi, đã đăng nhập", m.trang_thai("Chưa gửi", True, True), "cho_hs")
	la("mọi khoá đều có chữ và màu", sorted(m.TEN_TT), sorted(k for k, _, _ in m.TRANG_THAI))


@ca("v741 huỷ lời mời: chỉ khi hồ sơ chưa gửi và người được mời chưa vào app")
def _huy():
	la("chưa gửi, chưa vào, tài khoản mới", m.huy_duoc("Chưa gửi", False, True), (True, ""))
	ok, ly_do = m.huy_duoc("Chưa gửi", False, False)
	dung("tài khoản cũ: huỷ được, báo không tắt", ok and "không tắt tài khoản" in ly_do)
	dung("đã gửi duyệt thì không", not m.huy_duoc("Chờ duyệt", False, True)[0])
	dung("đã duyệt thì không", not m.huy_duoc("Đã duyệt", False, True)[0])
	dung("trả lại thì không", not m.huy_duoc("Trả lại", False, True)[0])
	dung("đã vào app thì không", not m.huy_duoc("Chưa gửi", True, True)[0])
	la("PNS chưa vào app thì được", m.huy_duoc(None, False, True)[0], True)


@ca("v741 Codex #678: chip email: lời mời trực tiếp chưa có thư trong hàng đợi là lỗi, không im lặng")
def _email_tt():
	la("mời trực tiếp, chưa có thư", m.email_tt(m.NGUON_MOI, "", None), "loi")
	la("onboard chưa có thư thì để trống", m.email_tt("", "", None), "")
	la("đã gửi", m.email_tt(m.NGUON_MOI, "EQ-1", "Sent"), "da_gui")
	la("hàng đợi báo lỗi", m.email_tt(m.NGUON_MOI, "EQ-1", "Error"), "loi")
	la("đang gửi", m.email_tt(m.NGUON_MOI, "EQ-1", "Not Sent"), "dang_gui")


@ca("v741 lời mời dán Zalo: có link đặt mật khẩu thì 3 bước; tài khoản có sẵn thì không có link")
def _zalo():
	t = m.van_ban_zalo("Phan Gia Huy", "Bếp", "2026-12-15", "https://app.vi-du.vn/dat-mk?k=abc", "https://app.vi-du.vn")
	dung("chào đúng tên, bộ phận, ngày", "Chào Phan Gia Huy" in t and "bộ phận Bếp" in t and "bắt đầu 15/12/2026" in t)
	dung("bước 1 là link", "1. Đặt mật khẩu: https://app.vi-du.vn/dat-mk?k=abc" in t)
	dung("bước 3 chấm công", any(d.startswith("3. Hồ sơ được duyệt") for d in t.splitlines()))
	t2 = m.van_ban_zalo("Phan Gia Huy", "", None, "", "https://app.vi-du.vn")
	dung("không link thì không có đặt mật khẩu", "Đặt mật khẩu" not in t2 and "tài khoản bạn đang có" in t2)
	dung("không link thì bước cuối là 2", any(d.startswith("2. Hồ sơ được duyệt") for d in t2.splitlines()) and "3. " not in t2)
	t3 = m.van_ban_zalo("NS Giả", "", None, "https://x.vn/k", "https://app.vi-du.vn", la_pns=True)
	dung("PNS không nói hồ sơ, chấm công", "vai Phòng Nhân sự" in t3 and "chấm công" not in t3 and "hồ sơ" not in t3)
	dung("không gạch dài", chr(0x2013) not in t + t2 + t3 and chr(0x2014) not in t + t2 + t3)


@ca("v741 email mời: đủ hai nút, tên được thoát HTML, PNS không có bước chấm công")
def _email():
	e = m.thu_html("<b>Huy</b>", "Bếp", "Quầy Giả Một", "2026-12-15", "https://x.vn/dat", "https://app.vi-du.vn", goc_anh="")
	dung("thoát tên", "&lt;b&gt;Huy&lt;/b&gt;" in e and "<b><b>Huy" not in e)
	dung("nút đặt mật khẩu và mở app", "Đặt mật khẩu" in e and "Mở app và điền hồ sơ" in e)
	dung("link đúng", 'href="https://x.vn/dat"' in e and 'href="https://app.vi-du.vn"' in e)
	dung("bộ phận, điểm, ngày", "Bếp" in e and "Quầy Giả Một" in e and "15/12/2026" in e)
	dung("bước 3 chấm công", "Bước 3." in e)
	e2 = m.thu_html("NS Giả", "", "", None, "", "https://app.vi-du.vn", la_pns=True, goc_anh="")
	dung("PNS không link thì không nút đặt mật khẩu", "Đặt mật khẩu" not in e2 and "Bước 1." in e2 and "Bước 2." not in e2)
	dung("PNS nói vai", "Phòng Nhân sự" in e2 and "chấm công" not in e2)
	dung("không gạch dài", chr(0x2013) not in e + e2 and chr(0x2014) not in e + e2)


@ca("v741 màn Mời nhân viên trên app chạy thật trong DOM giả (hanh_vi/moi_nhan_vien_741.js)")
def _app():
	import re
	import subprocess
	from pathlib import Path
	goc = Path(__file__).resolve().parents[3]
	r = subprocess.run(["node", "vagabond/khung/kiem_thu/hanh_vi/moi_nhan_vien_741.js"], cwd=goc, capture_output=True, text=True, timeout=120)
	la(r.stdout[-1500:] + r.stderr[-1500:], r.returncode, 0)
	so = re.search(r"(\d+) ca dat, 0 ca hong", r.stdout)
	dung("đủ số ca", so and int(so.group(1)) >= 18)
