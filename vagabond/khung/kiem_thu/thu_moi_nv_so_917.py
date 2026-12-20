# -*- coding: utf-8 -*-
"""v917 mời nhân viên chỉ bằng số điện thoại (anh Việt 19/12/2026).

Người mời chỉ nhập số; máy tạo tài khoản theo số, gửi link qua Zalo; người được mời đăng nhập
bằng mã Zalo, tự điền phần Công việc ở tiệm cùng hồ sơ, người duyệt bấm Duyệt một lần. Ca ở đây giữ:
- số mọi dạng về một dạng 10 số, khớp cách đọc của đăng nhập bằng mã Zalo;
- tài khoản theo số mở được bằng mã Zalo (tai_khoan_moi = 1), mời vào tài khoản có sẵn thì không;
- phần Công việc ở tiệm kiểm lại mã bộ phận, nơi làm, loại nhân viên, ngày, email;
- danh sách còn thiếu một nguồn, có phần Công việc khi hồ sơ là người mời bằng số.
Dữ liệu giả cùng dạng.
"""

from datetime import date

from vagabond.khung.kiem_thu.nen import ca, dung, la
from vagabond import dang_nhap_nv as nv
from vagabond import moi_nhan_vien as m
from vagabond import ho_so_nhan_su as hs


@ca("v917 số mời về dạng 10 số như đăng nhập mã Zalo; số lạ trả rỗng")
def _so_10():
	for s in ("0900 000 412", "84900000412", "+84 900 000 412", "900000412"):
		la(s, m.so_10(s), "0900000412")
		# Mời và đăng nhập đọc cùng một cách: chín số cuối khớp nhau.
		la("khớp đăng nhập " + s, nv.chin_so(m.so_10(s)), nv.chin_so(s))
	for s in ("", None, "0900", "abc", "12345678901234"):
		la("số lạ %r" % (s,), m.so_10(s), "")


@ca("v917 tài khoản theo số: tên dạng email ảo, nhận ra được, số lạ không tạo tên")
def _email_ao():
	la("tên", m.email_ao("+84 900 000 412"), "0900000412@nv.thevagabondpatisserie.com")
	la("số lạ", m.email_ao("12"), "")
	dung("nhận ra", m.la_email_ao("0900000412@NV.thevagabondpatisserie.com "))
	dung("email thường không phải", not m.la_email_ao("a@vi-du.vn"))
	dung("rỗng không phải", not m.la_email_ao(None))
	# Đuôi giống một phần nhưng khác miền thì không nhận.
	dung("miền giả", not m.la_email_ao("a@xnv.thevagabondpatisserie.com"))


@ca("v917 form mời bằng số: bắt buộc số đúng, họ tên bỏ trống được")
def _kiem_moi_so():
	loi, gt = m.kiem_moi_so({"sdt": "", "ho_ten": "Nguyễn Văn A"})
	dung("thiếu số bị chặn", loi and gt is None)
	loi, gt = m.kiem_moi_so({"sdt": "0900"})
	dung("số ngắn bị chặn", loi and gt is None)
	loi, gt = m.kiem_moi_so({"sdt": "+84 900 000 412", "ho_ten": "  Nguyễn   Văn A "})
	la("được", (loi, gt), ("", {"sdt": "0900000412", "ho_ten": "Nguyễn Văn A"}))
	loi, gt = m.kiem_moi_so({"sdt": "0900000412"})
	la("không tên vẫn được", (loi, gt["ho_ten"]), ("", ""))
	loi, gt = m.kiem_moi_so(None)
	dung("dữ liệu rỗng bị chặn", bool(loi))


@ca("v917 lời mời chữ dán Zalo có link app, số đăng nhập, ba bước; tham số mẫu Zalo cắt 30 ký tự")
def _loi_moi():
	t = m.van_ban_zalo_so("Nguyễn Văn A", "0900000412", "https://app.vi-du.vn/bep")
	dung("có link", "https://app.vi-du.vn/bep" in t)
	dung("có số", "0900000412" in t)
	dung("nói mã Zalo", "mã Zalo" in t)
	dung("nói Gửi duyệt", "Gửi duyệt" in t)
	dung("không tên vẫn có lời chào", "Chào bạn" in m.van_ban_zalo_so("", "", "x"))
	p = m.tham_so_zns_moi("  Nguyễn   Văn " + "A" * 40, "https://app.vi-du.vn/ho-so-nhan-su")
	la("tên 30 ký tự", len(p["ten_nhan_vien"]), 30)
	dung("tên gọn khoảng trắng", p["ten_nhan_vien"].startswith("Nguyễn Văn A"))
	la("link chỉ phần sau tên miền (nút mẫu ghi sẵn tên miền)", p["link"], "ho-so-nhan-su")
	la("giữ tham số truy vấn", m.tham_so_zns_moi("A", "https://app.vi-du.vn/bep?x=1")["link"], "bep?x=1")
	la("không tên", m.tham_so_zns_moi(None, None), {"ten_nhan_vien": "bạn", "ngay_moi": "", "link": ""})
	la("ngày mời dạng dd/mm/yyyy từ chuỗi", m.tham_so_zns_moi("A", "", "2026-02-28")["ngay_moi"], "28/02/2026")
	import datetime
	la("ngày mời từ date", m.tham_so_zns_moi("A", "", datetime.date(2026, 12, 31))["ngay_moi"], "31/12/2026")
	la("đủ đúng 3 khoá như mẫu Zalo", sorted(p), ["link", "ngay_moi", "ten_nhan_vien"])


@ca("v917 tài khoản theo số mở được bằng mã Zalo khi lời mời tạo tài khoản; tài khoản có sẵn thì không")
def _dang_nhap_duoc():
	tk = m.email_ao("0900000412")
	# Tài khoản theo số: User.mobile_no đặt ngay khi mời, hồ sơ tai_khoan_moi = 1.
	cap = nv.cap_tin_duoc([("0900000412", tk)], [("0900000412", tk, 1)])
	la("tìm thấy", nv.tai_khoan_theo_so(nv.chin_so("+84900000412"), cap), {tk})
	# Mời vào tài khoản có sẵn chưa có số trong User: số người mời gõ không mở được.
	cap = nv.cap_tin_duoc([("", "a@vi-du.vn")], [("0900000413", "a@vi-du.vn", 0)])
	la("tài khoản có sẵn không mở", nv.tai_khoan_theo_so("900000413", cap), set())


LOAI = m.LOAI_NV
BP = ("BP-SALES", "BP-BEP")
DIEM = {"DIEM-1": "Cửa hàng Một", "DIEM-2": "Cửa hàng Hai"}
HOM = date(2026, 12, 19)


def _cv(**k):
	d = {"ho_ten": "Nguyễn Văn A", "bo_phan": "BP-SALES", "diem": "DIEM-1", "ngay_bat_dau": "2026-12-22",
		"loai_nv": LOAI[0], "email": ""}
	d.update(k)
	return hs.kiem_cong_viec(d, BP, DIEM, LOAI, HOM)


@ca("v917 Công việc ở tiệm: kiểm lại bộ phận, nơi làm, loại nhân viên ở cửa lưu; nơi làm lưu tên điểm")
def _kiem_cong_viec():
	loi, gt = _cv()
	la("được", loi, "")
	la("nơi làm lưu tên", gt["chi_nhanh"], "Cửa hàng Một")
	la("ngày", gt["ngay_bat_dau"], "2026-12-22")
	dung("bộ phận lạ", _cv(bo_phan="BP-GIA")[0])
	dung("nơi làm lạ", _cv(diem="DIEM-9")[0])
	dung("loại lạ", _cv(loai_nv="Thời vụ")[0])
	dung("email sai", _cv(email="abc@")[0])
	la("email thường hoá", _cv(email=" A@Vi-Du.VN ")[1]["email"], "a@vi-du.vn")
	# Lưu dở: ô trống hợp lệ.
	loi, gt = _cv(bo_phan="", diem="", ngay_bat_dau="", loai_nv="")
	la("lưu dở", (loi, gt["bo_phan"], gt["chi_nhanh"], gt["ngay_bat_dau"]), ("", "", "", ""))


@ca("v917 Công việc ở tiệm: ngày bắt đầu từ năm 2000 tới trong một năm tới, sát mốc")
def _ngay_cv():
	la("năm 2000 được", _cv(ngay_bat_dau="2000-01-01")[0], "")
	dung("1999 bị chặn", _cv(ngay_bat_dau="1999-12-31")[0])
	la("đúng 366 ngày được", _cv(ngay_bat_dau="2027-12-20")[0], "")
	dung("367 ngày bị chặn", _cv(ngay_bat_dau="2027-12-21")[0])
	dung("ngày sai dạng", _cv(ngay_bat_dau="31/02/2026")[0])
	la("29/02 năm nhuận", _cv(ngay_bat_dau="2024-02-29")[1]["ngay_bat_dau"], "2024-02-29")


@ca("v917 còn thiếu một nguồn: có phần Công việc khi hồ sơ người mời bằng số, đứng sau Đồng ý")
def _con_thieu():
	la("đủ thì không thiếu", hs.thieu_cong_viec({"ho_ten": "A", "bo_phan": "B", "ngay_bat_dau": "2026-12-22",
		"loai_nv": LOAI[0]}), [])
	la("thiếu đủ bốn ô", hs.thieu_cong_viec({}), ["Họ và tên", "Bộ phận", "Ngày bắt đầu làm", "Loại nhân viên"])
	md = hs.che_do_muc(None)
	goc = hs.con_thieu({}, md, False)
	la("không có phần thì như cũ", hs.con_thieu_du({}, md, False, None), goc)
	du = hs.con_thieu_du({}, md, False, {"ho_ten": "A"})
	la("Đồng ý đứng đầu", du[0], "Đồng ý cho dùng thông tin hồ sơ")
	dung("Công việc ngay sau", du[1].startswith("Công việc ở tiệm: "))
	la("cộng đủ", len(du), len(goc) + 3)
	du = hs.con_thieu_du({}, md, True, {})
	dung("đã đồng ý thì Công việc đứng đầu", du[0].startswith("Công việc ở tiệm: "))


@ca("v917 Codex #882: phiếu onboard sửa số của lời mời bằng số thì đổi tài khoản; số giống, số sai, tài khoản email thì không")
def _doi_so_onboard():
	tk = m.email_ao("0900000412")
	la("sửa số", hs.doi_so_onboard(tk, 1, "0900000412", "+84 900 000 413"), "0900000413")
	la("cùng số khác dạng", hs.doi_so_onboard(tk, 1, "0900000412", "84900000412"), "")
	la("số mới sai dạng", hs.doi_so_onboard(tk, 1, "0900000412", "0900"), "")
	la("tài khoản email", hs.doi_so_onboard("a@vi-du.vn", 1, "0900000412", "0900000413"), "")
	la("tài khoản có sẵn", hs.doi_so_onboard(tk, 0, "0900000412", "0900000413"), "")


@ca("v917 Codex #882 vòng 2: danh sách Mời nhân viên lấy cả lời mời bằng số từ đề xuất onboard (có dấu tin Zalo mời)")
def _loc_danh_sach():
	dung("có ô zalo_moi", ["zalo_moi", "is", "set"] in m.LOC_DANH_SACH)
	dung("giữ hai điều kiện cũ", ["email_moi", "is", "set"] in m.LOC_DANH_SACH and ["nguon", "=", m.NGUON_MOI] in m.LOC_DANH_SACH)
