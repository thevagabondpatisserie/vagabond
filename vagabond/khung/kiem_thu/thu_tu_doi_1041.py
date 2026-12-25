# -*- coding: utf-8 -*-
"""v1041: phiếu Thanh toán nội bộ chỉ đổi trạng thái qua các bước trong app. Dữ liệu giả."""
import datetime

from vagabond import de_nghi_chi as dc
from vagabond.khung.kiem_thu.nen import ca, dung, la

LAP, KHAC = "lap@example.invalid", "khac@example.invalid"
THUONG, DUYET = {"Employee"}, {"AP Officer"}


def _p(**k):
	return dict({"trang_thai": dc.TT_CHO_DUYET, "nguoi_tao": LAP, "hinh_thuc": dc.HT_NHAN_VIEN, "so_tk": "000111",
		"gui_luc": datetime.datetime(2027, 1, 5, 9, 30, 1, 250), "cac_khoan": [{"noi_dung": "Mua đá", "so_tien": 320000.0, "tep": "[]"}]}, **k)


def _hoi(cu, moi, nguoi=LAP, vai=THUONG):
	return dc.ly_do_chan_sua_thang(cu, moi, nguoi, vai)


@ca("v1041 ô của máy: người lập, người duyệt hay quản trị đều không đổi thẳng được, ở mọi trạng thái")
def _o_may():
	for tt in (dc.TT_NHAP, dc.TT_TRA_LAI, dc.TT_CHO_DUYET, dc.TT_HOAN_TAT):
		for vai in (THUONG, DUYET, {"System Manager"}):
			for o in dc.O_MAY:
				dung("%s %s" % (tt, o), "chỉ đổi bằng nút" in _hoi(_p(trang_thai=tt), _p(**dict({"trang_thai": tt}, **{o: "khac"})), KHAC, vai))
	la("xoá dấu duyệt cũng là đổi", bool(_hoi(_p(duyet_boi=KHAC), _p(duyet_boi=None))), True)


@ca("v1041 lưu lại không đổi gì thì không chặn nhầm: ngày giờ dạng chữ, ô trống, số tiền dạng chữ")
def _khong_nham():
	la("màn Desk gửi lại", _hoi(_p(), _p(gui_luc="2027-01-05 09:30:01", ma_gd="", ly_do_huy=None,
		cac_khoan=[{"noi_dung": "Mua đá", "so_tien": "320000", "tep": "[]", "ghi_chu": "xem"}])), "")
	la("giây khác thì vẫn thấy", bool(_hoi(_p(), _p(gui_luc="2027-01-05 09:30:02"))), True)


@ca("v1041 nội dung: Nháp, bị trả lại thì sửa được; đã gửi thì người lập không sửa, người duyệt khác vẫn chỉnh được")
def _noi_dung():
	moi = [{"noi_dung": "Mua đá", "so_tien": 9000000, "tep": "[]"}]
	for tt in (dc.TT_NHAP, dc.TT_TRA_LAI):
		la(tt, _hoi(_p(trang_thai=tt), _p(trang_thai=tt, cac_khoan=moi, so_tk="999")), "")
	for ten, k in (("số tiền", {"cac_khoan": moi}), ("thêm dòng", {"cac_khoan": _p()["cac_khoan"] * 2}), ("tài khoản nhận", {"so_tk": "999"}),
			("cách trả", {"hinh_thuc": dc.HT_NCC}), ("loại", {"loai_nghiep_vu": dc.NV_TAM_UNG})):
		dung(ten, "đã gửi duyệt" in _hoi(_p(), _p(**k)))
		dung(ten + ", người lập có vai duyệt", "đã gửi duyệt" in _hoi(_p(), _p(**k), LAP, DUYET))
		dung(ten + ", người ngoài", "đã gửi duyệt" in _hoi(_p(), _p(**k), KHAC, THUONG))
		la(ten + ", người duyệt chỉnh phiếu người khác", _hoi(_p(), _p(**k), KHAC, DUYET), "")
	dung("phiếu xong", "đã xong" in _hoi(_p(trang_thai=dc.TT_DA_CHI), _p(trang_thai=dc.TT_DA_CHI, cac_khoan=moi)))


@ca("v1041 phiếu mới: chỉ là Nháp, đứng tên người đang đăng nhập, chưa có dấu duyệt")
def _moi():
	la("hợp lệ", _hoi(None, {"trang_thai": dc.TT_NHAP, "nguoi_tao": LAP}), "")
	dung("đã duyệt sẵn", "phải là Nháp" in _hoi(None, {"trang_thai": dc.TT_HOAN_TAT, "nguoi_tao": LAP}))
	dung("đứng tên người khác", "đang đăng nhập" in _hoi(None, {"nguoi_tao": KHAC}))
	dung("dấu duyệt giả", "dấu duyệt" in _hoi(None, {"nguoi_tao": LAP, "kt_boi": KHAC}))
