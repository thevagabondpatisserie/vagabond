# -*- coding: utf-8 -*-
"""v1091: in tem hộp bánh lúc nhận bánh, nơi nào nhận nơi đó in (anh Việt chọn 27/12/2026)."""

import datetime
import json
import os
import subprocess

from vagabond.khung.kiem_thu.nen import ca, dung, la

GOI = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


@ca("v1091 số tem gợi ý: bánh đóng hộp mỗi bánh một tem, bánh lẻ một tem cho cả khay")
def _so_tem():
	from vagabond import nhan_banh as nb

	la("bánh ổ", nb.so_tem_goi_y("Bánh ổ sinh nhật", 4), 4)
	la("hộp mùa", nb.so_tem_goi_y("Hộp bánh theo mùa", 6), 6)
	la("bánh lạnh", nb.so_tem_goi_y("Bánh lạnh", 12), 1)
	la("nhóm trống", nb.so_tem_goi_y(None, 3), 1)
	la("không có bánh thì không có tem", nb.so_tem_goi_y("Bánh lạnh", 0), 0)


@ca("v1091 hạn dùng theo ngày đóng gói: có số giờ thì theo giờ, chưa khai thì để trống chứ không đoán")
def _han():
	from vagabond import nhan_banh as nb

	la("3 ngày", nb.so_ngay_han(0, 3), 3)
	la("72 giờ thắng số ngày", nb.so_ngay_han(72, 30), 3)
	la("36 giờ ghi trọn một ngày, không cộng lố", nb.so_ngay_han(36, 0), 1)
	la("chưa khai", nb.so_ngay_han(None, 0), None)
	la("dưới một ngày vẫn là đã khai", nb.so_ngay_han(12, 0), 0)


@ca("v1091 bánh chờ nhận: điền sẵn đủ số yêu cầu, món nhận dở thì để trống phần thiếu")
def _cho_nhan():
	from vagabond import nhan_banh as nb

	yc = [{"ma_hang": m, "ten_banh": m, "nhom": "", "so_luong": s} for m, s in (("A", 5), ("B", 8), ("C", 4), ("D", 0))]
	ra = nb.ghep_cho_nhan(yc, [{"ma_hang": "B", "tong_nhan": 3}, {"ma_hang": "C", "tong_nhan": 6}])
	la("A đủ số, B còn thiếu 5, C nhận dư thì thôi, D không có số", [(x["ma_hang"], x["da_nhan"], x["dien_san"]) for x in ra],
		[("A", 0, 5), ("B", 3, 0)])
	la("chưa có sổ", len(nb.ghep_cho_nhan(yc, None)), 3)


@ca("v1091 bảng gộp đếm tem chờ in, kể cả lần nhận chưa khai tem, và không nhắc lại tem đã in")
def _tem_cho():
	from vagabond import nhan_banh as nb

	dong, _dot = nb.gop_bang([], [
		{"ma_hang": "A", "ten_banh": "A", "so_luong": 2, "dot": 1, "so_tem": 2, "da_in": 1, "han_dung": "2026-11-23"},
		{"ma_hang": "A", "ten_banh": "A", "so_luong": 3, "dot": 2, "so_tem": 0, "da_in": 0},
		{"ma_hang": "B", "ten_banh": "B", "so_luong": 9, "dot": 2, "so_tem": 0, "da_in": 0},
		{"ma_hang": "C", "ten_banh": "C", "so_luong": 9, "dot": 2, "so_tem": 0, "da_in": 1},
	], {"A": "Bánh ổ sinh nhật", "B": "Bánh lạnh"})
	la("tem", {d["ma_hang"]: (d["so_tem"], d["tem_cho"], d["han_dung"]) for d in dong},
		{"A": (5, 3, "2026-11-23"), "B": (1, 1, ""), "C": (0, 0, "")})


@ca("v1091 mã vạch EAN-13: đủ 95 ô, sai số kiểm tra hay không đủ 13 số thì không vẽ")
def _ean():
	from vagabond import tem_lenh as T

	o = T.ean13_vach("4006381333931")
	la("mã mẫu của chuẩn EAN", o, "10100011010100111010111101111010001001011001101010100001010000101000010111010010000101100110101")
	la("sai số kiểm tra", T.ean13_vach("4006381333932"), "")
	la("mã món thường", T.ean13_vach("BAWC00001"), "")
	la("trống", (T.ean13_svg(None), T.ean13_svg("")), ("", ""))
	la("số ô đen vẽ ra", T.ean13_svg("4006381333931").count("<rect"), o.count("1"))


@ca("v1091 chữ bảo quản: tủ mát 2 - 4°C, không nơi nào còn 0 - 5°C; ô cũ và lựa chọn mới ra cùng một câu, có icon")
def _bao_quan():
	from vagabond import an_toan_mon as A
	from vagabond import tem_lenh as T

	for cu, moi, chu in (("Freeze", "dong", "BẢO QUẢN TỦ ĐÔNG -18°C"), ("Chill", "mat", "BẢO QUẢN TỦ MÁT 2 - 4°C"),
			("Room Temp", "phong", "BẢO QUẢN NHIỆT ĐỘ PHÒNG")):
		la(cu, (T.chu_bao_quan(cu), A.chu_tem_bao_quan({"bao_quan": moi}), A.ma_bao_quan(None, cu)), (chu, chu, moi))
	la("chưa khai", (T.chu_bao_quan(None), T.hinh_bao_quan(A.ma_bao_quan(None, None))), ("", ""))
	la("chọn Khác thì không lấy icon của ô cũ", A.ma_bao_quan({"bao_quan": A.KHAC}, "Chill"), "")
	la("cách nào cũng có icon", [m[0] for m in A.BAO_QUAN if "<path" not in T.hinh_bao_quan(m[0])], [])
	sot = [(m[0], c) for m in A.BAO_QUAN for c in m[1:3] + (A.BAO_QUAN_KHACH[m[0]],) if "0 - 5" in c]
	la("không còn 0 - 5°C", sot, [])
	js = open(os.path.join(GOI, "public", "js", "bep", "05-san-xuat.js"), encoding="utf-8").read()
	js = js[js.index("function mfgBqText"):][:400]
	la("màn xem trước tem bếp cùng chữ", [T.chu_bao_quan(k) in js for k in ("Freeze", "Chill", "Room Temp")], [True] * 3)
	h = T.html_tem(T.du_lieu_tem({"name": "THU1", "item_name": "Bánh Thử", "custom_dieu_kien_bao_quan": "Chill"},
		datetime.datetime(2026, 11, 20, 8), "", 1))
	dung("tem bếp có icon cạnh chữ", 'class="ic"' in h.split("BẢO QUẢN TỦ MÁT 2 - 4°C")[0].split('class="bq"')[1])


@ca("v1091 khổ 62 x 45 của máy Brother không dính số căn tem đo cho 40 x 30")
def _kho():
	from vagabond import may_in

	cu = (may_in.ds, may_in.can_tem)
	try:
		may_in.can_tem = lambda: dict(may_in.CAN_MAC_DINH, rong=38, cao=28, ngang=2, doc=1)
		for kho, mong in (("tem_62x45", (62, 45, 0, 0)), ("tem_40x30", (38, 28, 2, 1))):
			may_in.ds = lambda chi_bat=False, kho=kho: [{"diem": "THU", "vai_tro": ["tem"], "kho": kho}]
			t = may_in.kho_theo_vai_tro("THU")["tem"]
			la(kho, (t["rong"], t["cao"], t.get("ngang", 0), t.get("doc", 0)), mong)
	finally:
		may_in.ds, may_in.can_tem = cu


@ca("v1091 màn Nhận bánh chạy thật: một nút ghi sổ và in, cửa sổ in mở trước lượt chờ, ghi hỏng thì không in (hanh_vi/tem_nhan_banh_1091.js)")
def _man():
	r = subprocess.run(["node", os.path.join(GOI, "khung", "kiem_thu", "hanh_vi", "tem_nhan_banh_1091.js")],
		capture_output=True, text=True, timeout=60)
	la("node chạy được " + r.stderr[-600:], r.returncode, 0)
	k = json.loads(r.stdout)
	la("ghi hai món chờ, in kèm tem chưa in của lần trước", [[d["ma_hang"] for d in k["viec"][0]]] + k["viec"][1:],
		[["A", "B"], ["D"], 4, "Đã nhận, in 4 tem"])
	la("sửa số bánh, số tem; món để 0 thì không ghi", k["sua_so"], [{"ma_hang": "B", "so_luong": 3, "so_tem": 2, "da_nhan": 0}])
	la("đang lọc nhóm nào thì chỉ ghi, in nhóm đó", k["loc"], [["A"], []])
	la("xoá hết số", k["xoa_so"], 0)
	la("sổ đã chốt chỉ in lại", k["da_chot"], [0, "In 1 tem"])
	la("mở cửa sổ in, ghi, rồi in; ngày đóng gói hôm qua", [k["in_luon"][0][:4], k["in_luon"][1]],
		[["mo", "ghi_nhan:1", "in_tem", "in:4"], "2026-11-19"])
	la("ghi trước in sau: không đụng máy in", k["in_sau"][0], "ghi_nhan:0")
	la("ghi hỏng: đóng cửa sổ, tải lại, không in", k["hong"], ["mo", "ghi_nhan:1", "bao:Có người vừa ghi", "dong", "bang"])
	la("rớt mạng sau khi sổ đã ghi 5 bánh: báo rõ, bỏ số vừa gõ, bấm lại không ghi thêm", k["rot_mang"], ["bao:Sổ đã có số bánh v", []])
	la("sổ chưa đổi thì giữ số vừa gõ", k["hong_that"], 5)
	la("in tem chờ và in lại là hai ý khác nhau", k["y_in"], [0, 1])
	la("trình duyệt chặn cửa sổ thì chưa ghi gì", k["chan"], ["mo"])
	la("màn mở qua đêm: tải lại, không ghi vào sổ hôm qua", [k["qua_dem"][0][1], k["qua_dem"][1]], ["bang", "2026-11-20"])
	la("rách một tem in một tem", k["in_mot"][-1], "in:1")
	la("in ngầm nhiều tem chia lượt vừa khổ ảnh", k["chia_lo"], ["in:40", "in:40", "in:10"])
	la("tờ tem", k["to"], {"trang": True, "chu": True, "goi": True, "thoat": True, "size": True, "vach": 1, "hinh": 1, "le": False})
	dung("chưa có hạn thì chừa chỗ viết tay", k["thieu"])


@ca("v1091 đổi điểm nhận giữa lúc dò máy in: không in sang máy của điểm cũ (Codex #1074, hanh_vi/doi_diem_do_may_1091.js)")
def _doi_diem():
	r = subprocess.run(["node", os.path.join(GOI, "khung", "kiem_thu", "hanh_vi", "doi_diem_do_may_1091.js")],
		capture_output=True, text=True, timeout=60)
	la("node chạy được " + r.stderr[-600:], r.returncode, 0)
	k = json.loads(r.stdout)
	la("dò xong điểm cũ thì chưa in ngầm", k["do_xong_diem_cu"], "")
	la("dò xong điểm đang chọn thì ra đúng máy", k["do_xong_diem_moi"], "Tem B")
	la("vừa đổi điểm thì chưa in ngầm", k["vua_doi"], "")
	la("đổi qua rồi đổi lại chỉ dò một lần", k["doi_qua_doi_lai"], ["Tem A", 0])
	la("không truyền điểm thì giữ điểm đang dùng", k["khong_doi"], ["Tem A", 0])
	la("kho không thuộc điểm nào thì không mượn máy của điểm cũ", k["kho_khong_diem"], ["", ""])
