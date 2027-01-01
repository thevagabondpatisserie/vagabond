# -*- coding: utf-8 -*-
"""v1305 (anh Việt 31/12/2026: "Còn lọc gì nữa không"): Bảng chấm công xuất Excel theo đúng bộ lọc đang áp. Dữ liệu giả."""
import json
from unittest.mock import patch

from vagabond.khung.kiem_thu.nen import ca, dung, gia_lap, la

gia_lap()
import frappe  # noqa: E402

from vagabond import bao_cao_ns as bc  # noqa: E402
from vagabond import cham_cong as cc  # noqa: E402


@ca("v1305 dòng đầu tệp ghi đủ bộ lọc đang áp bằng chữ người đọc hiểu, mã lạ không bị chép vào tệp, không lọc thì chữ cũ giữ nguyên")
def _chu():
	loc = {"bo_phan": "PHA|THU", "loai": "!_trong", "ca": "s|_ps|la", "tinh_trang": "di_muon", "van_de": "tang_ca", "ten": " an ", "x": "y"}
	la("đủ mục", cc.chu_bo_loc(loc, {"s": "Ca Sáng"}, {"PHA": "Pha chế", "THU": "Thu ngân"}.get),
		'Bộ phận: Pha chế, Thu ngân; Loại nhân viên: Trừ Chưa ghi loại; Ca: Ca Sáng, Ca phát sinh, mục khác; Tình trạng: Đi muộn; Vấn đề: Tăng ca; Tên có chữ "an"')
	la("rỗng, sai dạng", [cc.chu_bo_loc(x) for x in (None, {}, [], "a", {"ten": " "})], [""] * 5)
	la("tháng đang lọc", cc.ghi_chu_ky("2027-01", {"khoa": 1}, loc="Vấn đề: Đi muộn"),
		"Bảng công tháng 01/2027. Đã khoá kỳ. Đang lọc: Vấn đề: Đi muộn. Tệp chỉ gồm người qua bộ lọc, không phải bảng công đủ.")
	dung("tuần không nhận là số chốt", cc.ghi_chu_ky("2027-01", {}, tuan=("04/01/2027", "10/01/2027")).startswith("Bảng công tuần 04/01/2027 tới 10/01/2027. Số theo tuần để xem"))
	la("ngày", (bc.bang_ngay_xuat([], "2027-01-04", "", "Ca: Ca Sáng")[0][0], bc.bang_ngay_xuat([], "2027-01-04")[0][0]),
		("Bảng chấm công ngày 04/01/2027. Đang lọc: Ca: Ca Sáng. Tệp chỉ gồm ca qua bộ lọc", "Bảng chấm công ngày 04/01/2027"))


@ca("v1305 xuất tháng, tuần: chỉ gồm người gửi kèm và chỉ trong phạm vi đã lọc theo quyền; tên tệp ghi đang lọc; không lọc thì đủ người")
def _xuat():
	ghi, hoi = [], []

	def bang(che_do, ngay_xem=None, thang=None, diem=None):
		hoi.append((che_do, ngay_xem, thang))
		return {"thang": "2027-01", "tu": "2027-01-04", "den": "2027-01-10", "ky": {}, "ten_diem": "", "diem": "", "nguoi": [
			{"nhan_vien": x, "ho_ten": x, "bo_phan": "PHA", "tong": {}, "mot_phan": 0} for x in "ABC"]}

	def lam(kq, tong_hop, ghi_chu, du_nguoi=False):
		ghi.append([d[1] for d in tong_hop[1:]])
		la("trang theo ngày và trang số tổng cùng người", [n["ho_ten"] for n in kq["nguoi"]], ghi[-1])
		du.append(du_nguoi)
		return b"x"
	from vagabond import bang_cong_ngay, onboard
	du = []
	with patch.object(cc, "lam_bang_cong", bang), patch.object(cc, "la_ke_toan_gd", lambda *a: True), patch.object(onboard, "_ten_bp", lambda b: "Pha chế"), \
			patch.object(frappe, "get_all", lambda *a, **k: [], create=True), patch.object(bang_cong_ngay, "lam_tep", lam), \
			patch.object(cc, "quan_ly_cua", lambda *a, **k: (True, set(), set())):
		het = cc.xuat("2027-01")
		loc = cc.xuat("2027-01", chi=json.dumps(["B", "NGOAI"]), loc=json.dumps({"van_de": "di_muon"}))
		tuan = cc.xuat(tuan="2027-01-06", chi="[]", loc='{"ten":"zz"}')
		la("tên tệp", [x["ten"] for x in (het, loc, tuan)], ["bang-cong-2027-01.xlsx", "bang-cong-2027-01-da-loc.xlsx", "bang-cong-tuan-2027-01-04-da-loc.xlsx"])
		la("dòng trong tệp: người ngoài phạm vi gửi kèm không lọt", ghi, [["A", "B", "C"], ["B"], []])
		la("chỉ tệp không lọc mới thêm người nghỉ cả kỳ", du, [True, False, False])
		la("đọc đúng kỳ", hoi, [("thang", None, "2027-01")] * 2 + [("tuan", "2027-01-06", None)])
		cc.xuat("2027-01", chi=[], loc={"ten": "zz"})
		la("danh sách rỗng gửi dạng danh sách: tệp rỗng, không thành đủ người", ghi[-1], [])
		for sai in ({"chi": "{"}, {"chi": '"A"'}, {"tuan": "hôm qua"}):
			try:
				cc.xuat("2027-01", **sai)
				dung("phải chặn %s" % sai, False)
			except frappe.ValidationError:
				pass
