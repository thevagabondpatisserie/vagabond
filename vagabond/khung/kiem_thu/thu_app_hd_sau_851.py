# -*- coding: utf-8 -*-
"""v858: hồ sơ APP Chi từ TK công ty trả trước nhà cung cấp, chờ hoá đơn đến sau.

Chị Dung báo 16/12/2026 (hồ sơ máy trộn bột, số liệu dưới đây là số GIẢ cùng
dạng):
- khoản Nợ 331 đánh dấu hoá đơn đến sau, máy chi bằng phiếu trả trước NCC.
  Màn chi tiết coi khoản Nợ 331 là trả nợ nên mức phủ cần 0 đ, khối "Hóa đơn
  đến sau thanh toán" và nút nối hoá đơn biến mất, trong khi danh sách vẫn
  gắn chip "Chờ hóa đơn đến sau";
- tiền ra ngày 14/12, giám đốc duyệt 16/12, máy ghi nhận ngày 16/12. Ngày chi
  phải là ngày tiền ra trên sao kê đã đối chiếu.
"""
from vagabond import hoa_don_sau as hs
from vagabond import tu_ghi_nhan_app as tg
from vagabond.khung.kiem_thu.nen import ca, dung, la

TRA_TRUOC = {"so_tien": 9876500, "hoa_don": "", "hoa_don_bo_sung": "", "tk_no": "331 - Phải trả - X",
	"cong_no": True, "cho_hoa_don": 1, "tra_truoc": 1}


@ca("v858 khoản Nợ 331 trả trước NCC chờ hoá đơn: màn chi tiết cần hoá đơn đúng số tiền, khớp chip danh sách")
def _phu_tra_truoc():
	p = hs.do_phu([dict(TRA_TRUOC)], [])
	la("cần đủ số tiền khoản", p["can"], 9876500)
	la("chưa đủ", p["du"], False)
	cho, da = hs.dem_theo_ho_so({"HS-1": [dict(TRA_TRUOC)]}, {})
	la("danh sách đếm một khoản chờ", cho, {"HS-1": 1})
	p = hs.do_phu([dict(TRA_TRUOC)], [{"tien_khop": 9876500}])
	la("nối đủ thì đủ", p["du"], True)
	cho, da = hs.dem_theo_ho_so({"HS-1": [dict(TRA_TRUOC)]}, {"HS-1": [{"tien_khop": 9876500}]})
	la("danh sách chuyển sang đã nối", (cho, da), ({}, {"HS-1": 1}))
	# Chỉ dấu tra_truoc (máy đặt lúc chi), cờ chờ hoá đơn đã tắt: vẫn là trả trước.
	k = dict(TRA_TRUOC, cho_hoa_don=0)
	la("chỉ dấu trả trước vẫn cần hoá đơn", hs.do_phu([k], [])["can"], 9876500)
	la("điều kiện hợp lệ tính thuế xét khoản này", hs.du_dieu_kien([k]), False)
	la("hợp lệ chỉ khi nối đủ", hs.nen_hop_le([dict(TRA_TRUOC)], [{"tien_khop": 9876500}]), True)
	la("chưa nối thì không hợp lệ", hs.nen_hop_le([dict(TRA_TRUOC)], []), False)


@ca("v858 khoản Nợ 331 trả nợ thật (không chờ hoá đơn, không trả trước) vẫn không tính vào số cần")
def _tra_no_that():
	k = dict(TRA_TRUOC, cho_hoa_don=0, tra_truoc=0)
	la("trả nợ không cần hoá đơn", hs.do_phu([k], [])["can"], 0)
	la("trả nợ", hs.la_tra_no(k), True)
	la("khoản chi phí không phải trả nợ", hs.la_tra_no(dict(k, cong_no=False)), False)
	la("hồ sơ lẫn chi phí chờ và trả nợ: chỉ tính chi phí",
		hs.do_phu([k, {"so_tien": 500000, "cho_hoa_don": 1}], [])["can"], 500000)


@ca("v858 ngày chi: lấy ngày tiền ra trên sao kê, không lấy ngày bấm; người bấm nhập ngày thì giữ")
def _ngay_chi():
	la("sao kê 14/12", tg.ngay_chi_that(None, "2026-12-14"), "2026-12-14")
	la("sao kê kiểu ngày", tg.ngay_chi_that(None, __import__("datetime").date(2026, 2, 28)), "2026-02-28")
	la("người nhập ngày thắng", tg.ngay_chi_that("2026-12-15", "2026-12-14"), "2026-12-15")
	la("không có sao kê: để nơi gọi dùng hôm nay", tg.ngay_chi_that(None, None), None)
	la("chuỗi rỗng là không có", tg.ngay_chi_that("", ""), None)


@ca("v858 sửa ngày hồ sơ cũ: lấy ngày dòng sao kê cuối, đã đúng thì không sửa, không có dòng thì không đoán")
def _ngay_sua_lai():
	d = __import__("datetime").date
	la("một dòng 14/12, ghi 16/12", tg.ngay_sua_lai("2026-12-16", ["2026-12-14"]), "2026-12-14")
	la("bộ 7 dòng lấy dòng cuối", tg.ngay_sua_lai(d(2026, 11, 3), [d(2026, 10, 1), d(2026, 10, 15), d(2026, 10, 7)]), "2026-10-15")
	la("đã đúng thì None", tg.ngay_sua_lai(d(2026, 12, 9), [d(2026, 12, 9)]), None)
	la("không dòng thì None", tg.ngay_sua_lai("2026-12-16", []), None)
	la("ô ngày trống vẫn sửa", tg.ngay_sua_lai(None, ["2026-02-28"]), "2026-02-28")


@ca("v858 ghi nhận đã thanh toán: ngày phiếu chi và ô ngày thanh toán cùng đi qua ngay_chi_that, sau khi chọn sao kê")
def _mot_nguon_ngay():
	from pathlib import Path
	src = (Path(__file__).resolve().parents[2] / "ho_so_tt.py").read_text(encoding="utf-8")
	than = src[src.index("def _ghi_nhan_da_tra("):]
	than = than[:than.index("\ndef ", 10)]
	i_chon = than.index("gd_doi_chieu = doi_chieu_app.chon(")
	i_ngay = than.index("ngay = ngay_chi_that(")
	i_but = than.index("_tao_but_toan(doc, ngay")
	i_o = than.index("doc.ngay_thanh_toan = ngay")
	dung("chọn sao kê trước, đặt ngày, rồi mới lập bút toán và ghi ô ngày", i_chon < i_ngay < i_but < i_o)
	la("chỉ một chỗ tính ngày", than.count("ngay_chi_that("), 1)
