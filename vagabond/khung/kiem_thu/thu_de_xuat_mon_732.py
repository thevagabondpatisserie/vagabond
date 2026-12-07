# -*- coding: utf-8 -*-
"""v732: đề xuất món mới, Kế toán duyệt là máy cấp mã (anh Việt 07/12/2026).

Mọi tài khoản gửi được, người đề xuất chốt giá, máy gợi ý giá. Dữ liệu giả.
"""
import re

from vagabond import de_xuat_mon as dx
from vagabond.khung.kiem_thu.nen import ca, dung, la, nem


@ca("v732 đọc giá: chấm, đ, vnd, ô trống là None, chữ lạ thì lỗi")
def _doc_gia():
	la("85.000", dx.doc_gia("85.000"), 85000)
	la("85000 đ", dx.doc_gia("85000 đ"), 85000)
	la("85,000vnd", dx.doc_gia("85,000vnd"), 85000)
	la("số", dx.doc_gia(85000), 85000)
	la("số 0 giữ là 0", dx.doc_gia(0), 0)
	la("chuỗi 0 giữ là 0", dx.doc_gia("0"), 0)
	la("trống", dx.doc_gia(""), None)
	la("None", dx.doc_gia(None), None)
	nem("có chữ", lambda: dx.doc_gia("85k"), ValueError)


@ca("v732 chuẩn phiếu: giá 0 và giá trống đều là lỗi, không bị thay mặc định")
def _chuan():
	tot = {"ten_mon": "Bánh thử nghiệm", "nhom": "Bánh lạnh", "gia_ban": "95.000"}
	s, loi = dx.chuan_phieu(tot)
	la("phiếu đủ không lỗi", loi, [])
	la("giá đọc ra số", s["gia_ban"], 95000)
	s, loi = dx.chuan_phieu(dict(tot, gia_ban=0))
	dung("giá 0 là lỗi", any("lớn hơn 0" in x for x in loi))
	la("giá 0 không bị đổi", s["gia_ban"], 0)
	s, loi = dx.chuan_phieu(dict(tot, gia_ban=None))
	dung("thiếu giá là lỗi", any("Ghi giá bán" in x for x in loi))
	s, loi = dx.chuan_phieu(dict(tot, gia_ban="abc"))
	dung("giá chữ là lỗi", any("chữ số" in x for x in loi))
	s, loi = dx.chuan_phieu(dict(tot, ten_mon="ab", nhom=""))
	la("tên ngắn và thiếu nhóm", len(loi), 2)
	s, loi = dx.chuan_phieu(dict(tot, ten_mon="  Bánh   có   cách  "))
	la("gọn khoảng trắng", s["ten_mon"], "Bánh có cách")
	s, loi = dx.chuan_phieu(None)
	la("dữ liệu rỗng đủ ba lỗi", len(loi), 3)


@ca("v732 gợi ý giá: món gần tên trước, rồi trung vị nhóm, làm tròn 5.000, không có dữ liệu thì None")
def _goi_y():
	la("không dữ liệu", dx.goi_y_gia([], []), None)
	la("giá 0 bị bỏ", dx.goi_y_gia([0, None], [{"gia": 0}]), None)
	g = dx.goi_y_gia([50000, 60000, 70000, 80000, 90000])
	la("theo nhóm", (g["gia"], g["nguon"]), (70000, "nhom"))
	la("khoảng p25 p75", (g["thap"], g["cao"]), (60000, 80000))
	gan = [{"ma": "A1", "ten": "Bánh A", "gia": 85000, "muc": 3},
		{"ma": "A2", "ten": "Bánh B", "gia": 85000, "muc": 2},
		{"ma": "A3", "ten": "Bánh C", "gia": 120000, "muc": 2},
		{"ma": "A4", "ten": "Bánh D", "gia": 10000, "muc": 1}]
	g = dx.goi_y_gia([50000, 60000, 70000], gan)
	la("theo món gần, lấy 3 món giống nhất", (g["gia"], g["nguon"], len(g["mon_gan"])), (85000, "gan", 3))
	dung("món giống ít nhất bị bỏ", "A4" not in [m["ma"] for m in g["mon_gan"]])
	g = dx.goi_y_gia([], [{"ma": "B1", "ten": "X", "gia": 72000, "muc": 1}])
	la("chỉ có món gần, làm tròn", (g["gia"], g["thap"], g["cao"]), (70000, None, None))
	g = dx.goi_y_gia([40000, 90000])
	la("dưới 3 món lấy thấp cao", (g["thap"], g["cao"]), (40000, 90000))
	la("làm tròn nửa lên", dx.lam_tron(72500), 75000)
	la("làm tròn xuống", dx.lam_tron(72400), 70000)


@ca("v732 quyền nút theo trạng thái và người xem")
def _quyen():
	q = dx.quyen(None, False, False)
	la("phiếu mới", (q["sua"], q["gui"], q["huy"], q["duyet"]), (True, True, False, False))
	q = dx.quyen(dx.TT_CHO, False, True)
	la("chủ phiếu khi chờ", (q["sua"], q["huy"], q["duyet"]), (False, True, False))
	q = dx.quyen(dx.TT_CHO, True, False)
	la("kế toán khi chờ", (q["duyet"], q["tra"], q["sua"]), (True, True, False))
	q = dx.quyen(dx.TT_TRA, False, True)
	la("chủ phiếu khi bị trả", (q["sua"], q["gui"], q["huy"]), (True, True, True))
	q = dx.quyen(dx.TT_TRA, False, False)
	la("người khác khi bị trả", (q["sua"], q["gui"], q["huy"]), (False, False, False))
	for tt in (dx.TT_XONG, dx.TT_HUY):
		q = dx.quyen(tt, True, True)
		la("đã xong hoặc huỷ không còn nút: " + tt, any(q.values()), False)


@ca("v732 việc cần làm: chờ thì về Kế toán, trả lại thì về người gửi")
def _viec():
	la("chờ, kế toán", dx.ma_viec(dx.TT_CHO, True, False), True)
	la("chờ, người gửi", dx.ma_viec(dx.TT_CHO, False, True), False)
	la("trả lại, người gửi", dx.ma_viec(dx.TT_TRA, False, True), True)
	la("trả lại, kế toán", dx.ma_viec(dx.TT_TRA, True, False), False)
	la("xong", dx.ma_viec(dx.TT_XONG, True, True), False)


@ca("v732 tin Zalo: đúng nhóm, không trùng, tin bộ phận không mang tiền")
def _tin():
	la("bếp", dx.tin_da_duyet(("Bếp",)), ["bh_mon_moi", "mkt_mon_moi", "bep_mon_moi"])
	la("marketing không trùng", dx.tin_da_duyet(("Marketing",)), ["bh_mon_moi", "mkt_mon_moi"])
	la("bộ phận lạ về bán hàng", dx.tin_da_duyet(("Kho",)), ["bh_mon_moi", "mkt_mon_moi"])
	la("chuỗi đơn", dx.tin_cho_bo_phan("Bếp"), "bep_mon_moi")
	la("rỗng", dx.tin_cho_bo_phan(()), "bh_mon_moi")
	p = {"ten_mon": "Bánh thử", "nhom": "Bánh lạnh", "gia_ban": 95000, "quy_cach": "size 16"}
	xong = " ".join(dx.dong_tin_xong(p, "BANU00099", "Người thử"))
	dung("tin xong không có số tiền", "95" not in xong and not re.search(r"\d đ\b|\d+\.\d{3}", xong))
	dung("tin xong có mã", "BANU00099" in xong)
	cho = " ".join(dx.dong_tin_cho(p, "Người thử"))
	dung("tin cho kế toán có giá", "95.000 đ" in cho)
	from vagabond import kenh_zalo as kz
	for m in ("kt_mon_moi_cho", "bh_mon_moi", "mkt_mon_moi", "bep_mon_moi"):
		dung("mã tin đã đăng ký: " + m, m in kz.TIN)


@ca("v732 tiền và json")
def _phu():
	la("tiền", dx.tien(1234567), "1.234.567")
	la("tiền rỗng", dx.tien(None), "0")
	la("json chuỗi", dx.doc_json('{"a": 1}'), {"a": 1})
	la("json hỏng", dx.doc_json("{x"), {})


@ca("v732 Codex #672 P1: tải lại app rồi mở đề xuất từ Phiếu đang soạn dở: phiếu mới ghép nháp; phiếu Trả lại đọc lại máy chủ rồi ghép; phiếu đã gửi lại thì giữ bản máy chủ")
def _mo_lai_nhap():
	import json
	import os
	import subprocess
	goi = os.path.normpath(os.path.join(os.path.dirname(__file__), "hanh_vi", "de_xuat_mon_ban_nhap_732.js"))
	r = subprocess.run(["node", goi], capture_output=True)
	la("node chạy được: " + r.stderr.decode("utf-8")[:300], r.returncode, 0)
	k = json.loads(r.stdout.decode("utf-8"))
	la("không nổ ngầm", k["no_nen"], [])
	m = k["moi"]
	la("phiếu mới: mở lại đúng màn với chữ đã gõ, không đọc máy chủ",
		(m["so_nhap"], m["loai"], m["co_phieu"], m["ten"], m["gia"], m["sua"], m["ve_ten"], "de_xuat_mon.chi_tiet" in m["goi"]),
		(1, "de_xuat_mon", True, "Bánh Giả Nháp Mới", "85.000", True, True, False))
	t = k["tra_lai"]
	la("phiếu Trả lại: đọc lại máy chủ, ghép chữ đã sửa; mã phiếu, trạng thái lấy từ máy chủ",
		(t["co_phieu"], t["name"], t["tt"], t["ten"], t["gia"], t["sua"], "de_xuat_mon.chi_tiet" in t["goi"]),
		(True, "DXM-GIA-0001", "Trả lại", "Bánh Giả Đã Sửa", "95.000", True, True))
	d = k["da_gui"]
	la("phiếu đã gửi lại ở máy khác: không ghép nháp, giữ bản máy chủ, không sửa được",
		(d["name"], d["tt"], d["ten"], d["sua"]), ("DXM-GIA-0001", "Chờ Kế toán", "Bánh Giả Trên Máy Chủ", False))
	c = k["cham_moi"]
	la("Codex #672 vòng 2: mở nháp trên mạng chậm rồi lập đề xuất mới: trả lời cũ không đè phiếu đang gõ, không vẽ lại",
		(c["ve_them"], c["name"], c["ten"], c["tt"], c["sua"]), (0, "", "Bánh Giả Mới Đang Gõ", None, True))
	r = k["cham_roi"]
	la("Codex #672 vòng 2: mở phiếu trên mạng chậm rồi về trang chủ: không vẽ phiếu lên trang chủ, không đặt phiếu",
		(r["ve_them"], r["co_phieu"], r["dinh_la_trang_chu"]), (0, False, True))
