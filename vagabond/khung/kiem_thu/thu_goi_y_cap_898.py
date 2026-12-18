# -*- coding: utf-8 -*-
"""v898 Máy gợi ý cấp cho thành phần trên phiếu Đề xuất công thức (anh Việt 18/12/2026).

Bếp ghi sổ theo mẻ, không biết cấp 1, cấp 2. Máy xếp sẵn theo công thức cũ; dòng
chưa chắc tô vàng, phải bấm chọn mới Tạo mã được; máy không ghi đè cấp người chọn.

Dữ liệu dưới đây là GIẢ cùng dạng (mã, tên).
"""

from vagabond.khung.kiem_thu.nen import ca, dung, gia_lap, la

gia_lap()

from vagabond import de_xuat_cong_thuc as dx  # noqa: E402
from vagabond import goi_y_cap as g  # noqa: E402

C1, C2, TP = dx.CAP1, dx.CAP2, dx.THANH_PHAM


@ca("v898 nhãn chặng công thức ra đúng cấp; chặng BTP thành phần, Sơ chế không đếm")
def _chang():
	la("Ruột bánh (C1)", g.dich_cua_chang("Ruột bánh (C1)"), C1)
	la("Bánh khuôn (C2)", g.dich_cua_chang("Bánh khuôn (C2)"), C2)
	la("Thành phẩm", g.dich_cua_chang("Thành phẩm"), TP)
	la("BTP thành phần không phải cấp", g.dich_cua_chang("BTP thành phần"), "")
	la("Sơ chế không phải cấp", g.dich_cua_chang("Sơ chế"), "")
	la("trống", g.dich_cua_chang(None), "")


@ca("v898 đếm lịch sử: một thành phẩm có hai dòng cùng mã chỉ đếm một lần, bỏ chặng lạ")
def _dem():
	rows = [
		("BTPB90001", "Ruột bánh (C1)", "NBTP90001"),
		("BTPB90001", "Ruột bánh (C1)", "NBTP90001"),
		("BTPB90001", "Ruột bánh (C1)", "NBTP90002"),
		("BTPB90001", "Bánh khuôn (C2)", "NBTP90003"),
		("BTPB90002", "BTP thành phần", "BTPB90009"),
		(None, "Thành phẩm", "BANU90001"),
	]
	la("đếm theo mã, theo cấp", g.dem_lich_su(rows), {"BTPB90001": {C1: 2, C2: 1}})


@ca("v898 chắc khi ít nhất 2 công thức và 80% cùng cấp; 1 công thức hay chia đôi là chưa chắc")
def _chac():
	r = g.goi_y_mot("Bông lan", {C1: 4, C2: 1})
	la("4/5 ruột: chắc", (r["dich"], r["chac"]), (C1, True))
	dung("lý do nói số công thức", "4/5" in r["ly_do"] and "ruột" in r["ly_do"])
	la("1 công thức: chưa chắc", g.goi_y_mot("X", {C2: 1})["chac"], False)
	r = g.goi_y_mot("X", {C1: 3, C2: 2})
	la("3/5: chưa chắc, vẫn gợi ý cấp nhiều nhất", (r["dich"], r["chac"]), (C1, False))
	r = g.goi_y_mot("X", {C2: 1, TP: 1})
	la("hoà: theo thứ tự cấp 1, cấp 2, thành phẩm", r["dich"], C2)


@ca("v898 không lịch sử riêng: lấy mã gần giống rồi tới chữ trong tên, luôn chưa chắc")
def _du_phong():
	r = g.goi_y_mot("Mousse đào", None, {C2: 5})
	la("mã gần giống: chưa chắc", (r["dich"], r["chac"]), (C2, False))
	la("lịch sử riêng thắng mã gần giống", g.goi_y_mot("Mousse đào", {TP: 2}, {C2: 9})["dich"], TP)
	la("theo tên: mousse vào khuôn", g.goi_y_mot("Mousse xoài", None, {})["dich"], C2)
	la("theo tên: glaze vào thành phẩm", g.goi_y_mot("Glaze gương", None, {})["dich"], TP)
	la("theo tên: confit vào ruột", g.goi_y_mot("Xuân đào confit", None, {})["dich"], C1)
	la("theo tên có dấu: bông lan vào ruột", g.goi_y_mot("Cốt bông lan vani", None, {})["dich"], C1)
	la("kem trang trí vào thành phẩm, không rơi vào chữ khác", g.goi_y_mot("Kem trang trí", None, {})["dich"], TP)
	la("chữ nằm giữa chữ khác không tính (mousseline không phải mousse)", g.doan_theo_ten("Kem mousseline"), "")
	r = g.goi_y_mot("Bơ lạt", None, {})
	la("không đoán được: trống, chưa chắc", (r["dich"], r["chac"]), ("", False))


def _phieu():
	return {"sizes": ["16"], "dong": [
		{"id": "a", "ma": "BTPB90001", "ten": "Cốt bánh", "gram": {"16": 100}},
		{"id": "b", "ten": "Mousse đào thử", "gram": {"16": 200}},
		{"id": "c", "ma": "NVLT90003", "ten": "Bơ lạt", "gram": {"16": 5}},
		{"id": "d", "ma": "BTPB90002", "ten": "Glaze", "dich": C2, "gram": {"16": 30}},
	]}


@ca("v898 điền phiếu: chắc thì chọn sẵn không cờ; chưa chắc có cờ xem_cap; KHÔNG ghi đè cấp người đã chọn")
def _dien():
	d = _phieu()
	ls = {"BTPB90001": {C1: 3}, "BTPB90002": {TP: 9}, "BTPB90009": {C2: 2}}
	g.dien_goi_y(d, ls, {"b": ["BTPB90009"]})
	a, b, c, e = d["dong"]
	la("dòng có lịch sử chắc: chọn sẵn, không cờ", (a["dich"], a.get("xem_cap")), (C1, None))
	la("dòng chắc ghi máy chọn và cấp máy chọn", (a["dich_may"]["chac"], a["dich_may"]["dich"]), (1, C1))
	la("thành phần mới: theo mã gần giống, có cờ", (b["dich"], b.get("xem_cap")), (C2, 1))
	la("không đoán được: để trống, có cờ", (c.get("dich"), c.get("xem_cap")), (None, 1))
	la("người đã chọn cấp 2 cho Glaze: giữ nguyên dù lịch sử nói thành phẩm", (e["dich"], "dich_may" in e), (C2, False))
	dung("còn dòng chưa có cấp", g.can_dien(d))
	g.dien_goi_y(d, {}, {})
	la("điền lần hai không đổi dòng máy đã điền", (a["dich"], b["dich"], b.get("xem_cap")), (C1, C2, 1))


@ca("v898 Tạo mã: dòng cờ xem_cap chặn; bấm chip (gỡ cờ) thì qua; lúc Bếp gửi không chặn")
def _chan_tao():
	d = _phieu()
	for x in d["dong"]:
		x["dich"] = x.get("dich") or C1
	d["dong"][1]["con"] = {"me": 200, "dong": [{"ma": "NVLT90002", "ten": "Đường", "sl": 200}]}
	d["dong"][1]["xem_cap"] = 1
	loi = dx.kiem_phieu(dx.LOAI_MOI, "Bánh thử", d)
	dung("chưa chắc: chặn Tạo mã, nêu tên thành phần", any("Mousse đào thử" in s and "chưa chắc" in s for s in loi))
	la("chỉ một lỗi cho dòng đó", len([s for s in loi if "Mousse đào thử" in s]), 1)
	la("lúc Bếp gửi không bắt chọn cấp", dx.kiem_phieu(dx.LOAI_MOI, "Bánh thử", d, buoc=dx.BUOC_GUI), [])
	d["dong"][1]["dich_may"] = {"dich": C1, "chac": 0, "ly_do": ""}
	d["dong"][1]["dich"] = C2
	la("đổi sang cấp khác máy đoán (app bản cũ không gỡ cờ): không chặn", dx.kiem_phieu(dx.LOAI_MOI, "Bánh thử", d), [])
	d["dong"][1]["dich"] = C1
	dung("giữ đúng cấp máy đoán mà không bấm: vẫn chặn", any("Mousse đào thử" in s for s in dx.kiem_phieu(dx.LOAI_MOI, "Bánh thử", d)))
	del d["dong"][1]["xem_cap"]
	la("gỡ cờ thì Tạo mã được", dx.kiem_phieu(dx.LOAI_MOI, "Bánh thử", d), [])
	d["dong"][2].pop("dich")
	d["dong"][2]["xem_cap"] = 1
	loi = dx.kiem_phieu(dx.LOAI_MOI, "Bánh thử", d)
	la("dòng trống cấp có cờ: báo chọn cấp, không báo trùng", len([s for s in loi if "Bơ lạt" in s]), 1)


@ca("v898 màn chạy thật trong node: dòng vàng chặn Tạo, bấm chip gỡ cờ, lưu trước tạo và payload sạch cờ (Codex #860)")
def _man():
	import os
	import subprocess

	goc = os.path.dirname(os.path.abspath(__file__))
	r = subprocess.run(["node", os.path.join(goc, "hanh_vi", "goi_y_cap_898.js")], capture_output=True, text=True, timeout=120)
	la("goi_y_cap_898.js chạy xanh", (r.returncode, (r.stderr or "")[-400:]), (0, ""))
