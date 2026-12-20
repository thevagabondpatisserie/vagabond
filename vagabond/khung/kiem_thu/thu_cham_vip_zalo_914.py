# -*- coding: utf-8 -*-
"""v914: đợt Món mới trong Tặng quà khách VIP, nhắn khách qua Zalo cá nhân của tiệm.

Anh Việt 19/12/2026: "sales làm sao để chăm được kênh khách vip như các madame già, lớn tuổi, ít khi vào
web mà vẫn cần người chủ động nhắn tin giới thiệu món mới? anh muốn nhắn qua zalo cá nhân của shop ấy em".
Anh chọn A: thêm dịp Món mới vào đợt VIP sẵn có, nút Nhắn Zalo soạn sẵn câu chào và ảnh món.

Zalo cá nhân không có cổng cho phần mềm, nên máy chỉ soạn; người cầm điện thoại tiệm gửi. Dữ liệu giả.
"""

import json
import os
import subprocess

from vagabond.khung.kiem_thu.nen import ca, gia_lap, la

GOI = os.path.normpath(os.path.join(os.path.dirname(__file__), "..", ".."))


def _node():
	r = subprocess.run(["node", os.path.join(GOI, "khung", "kiem_thu", "hanh_vi", "cham_vip_zalo_914.js")],
		capture_output=True)
	la("node chạy được: " + r.stderr.decode("utf-8")[:300], r.returncode, 0)
	return json.loads(r.stdout.decode("utf-8"))


@ca("v914: đợt Món mới không phải đợt tặng: không lên đơn tặng, không gắn Hàng tặng, không lập hoá đơn quà")
def _khong_tang():
	gia_lap()
	from vagabond import qua_tang_hoa_don as q
	from vagabond.tang_qua_don import dot_la_tang
	la("chỉ Món mới không phải tặng", [dot_la_tang(d) for d in ("Mon moi", " Mon moi ", "Giang sinh", "Khac", "", None)],
		[False, False, True, True, True, True])
	p = {"name": "TQV-GIA-9", "dot": "MONMOI-GIA", "dot_trang_thai": "Dang chay", "khach": "KH-GIA", "tt_tang": "Chua tang"}
	la("hoá đơn quà tay: phiếu đợt thường hợp lệ", q.loi_phieu(dict(p, dot_dip="Giang sinh"), "KH-GIA"), [])
	loi = q.loi_phieu(dict(p, dot_dip="Mon moi"), "KH-GIA")
	la("hoá đơn quà tay: phiếu đợt Món mới bị chặn, chỉ đường lên đơn bán", (len(loi), "Chat tư vấn khách" in (loi or [""])[0]), (1, True))


@ca("v914: số Zalo chỉ khi là số chính chủ của khách; số trợ lý thì không trả số, không link, có cảnh báo")
def _chinh_chu():
	gia_lap()
	from vagabond.tang_qua import CANH_BAO_KHONG_CHINH_CHU, so_zalo_khach
	la("số chính chủ", so_zalo_khach({"sdt_khach": " 0900000914 ", "chinh_chu": 1}), ("0900000914", ""))
	la("số trợ lý (chinh_chu 0): không số, có cảnh báo", so_zalo_khach({"sdt_khach": "0900000914", "chinh_chu": 0}),
		("", CANH_BAO_KHONG_CHINH_CHU))
	la("cờ để trống coi như chưa chắc", so_zalo_khach({"sdt_khach": "0900000914", "chinh_chu": None})[0], "")
	la("chưa có số: không cảnh báo thêm", so_zalo_khach({"sdt_khach": "", "chinh_chu": 0}), ("", ""))


@ca("v914: câu chào món mới đúng xưng hô, tên có sẵn xưng hô thì không ghép thêm, nhiều món thì đếm")
def _cau():
	gia_lap()
	from vagabond.tang_qua import cau_mon_moi, goi_ten, ten_cac_mon

	la("ghép xưng hô với tên", goi_ten("Cô", "Lan Giả"), "Cô Lan Giả")
	la("tên đã có xưng hô thì giữ nguyên", [goi_ten("Anh/Chị", x) for x in ("Anh Bình Giả", "cô Hoa Giả", "Madame Giả")],
		["Anh Bình Giả", "cô Hoa Giả", "Madame Giả"])
	la("không có tên thì chỉ xưng hô; không có xưng hô thì Anh/Chị", (goi_ten("Cô", ""), goi_ten("", "Giả")), ("Cô", "Anh/Chị Giả"))
	la("tối đa ba tên món, còn lại đếm", ten_cac_mon(["A", "B", "C", "D", "E"]), "A, B, C và 2 món nữa")
	la("ba món trở xuống ghép đủ, bỏ ô rỗng", ten_cac_mon(["A", "", None, "B"]), "A, B")
	c = cau_mon_moi("Cô", "Lan Giả", ["Bánh Giả"])
	la("câu có chào đúng người, tên món, hỏi giữ bánh", c,
		"Dạ em chào Cô Lan Giả ạ.\nVagabond vừa ra Bánh Giả, em gửi Cô xem ảnh trước ạ.\n"
		"Cô thích thì nhắn em giữ bánh, tiệm giao tận nơi cho Cô nhé.")
	la("chưa có món vẫn ra câu", "Vagabond vừa ra món mới, em gửi" in cau_mon_moi("", "", []), True)


@ca("v914: link Zalo chỉ cho số di động Việt Nam của chính khách; số bàn, số sai trả rỗng")
def _link():
	gia_lap()
	from vagabond.tang_qua import link_zalo

	la("số 10 số", link_zalo("0900 000 123"), "https://zalo.me/0900000123")
	la("+84 đổi về 0", link_zalo("+84 900000123"), "https://zalo.me/0900000123")
	la("số bàn, số thiếu, rỗng", [link_zalo(x) for x in ("02838000000", "090000012", "", None)], ["", "", "", ""])


@ca("v914: dịp Món mới có trong danh mục, mã đợt theo ngày để một năm mở nhiều đợt, trùng ngày thêm số")
def _dip():
	gia_lap()
	from vagabond.tang_qua import DIP, TEN_DIP, ma_dot_mon_moi, ten_dot_goi_y

	la("dịp Món mới", ("Mon moi" in DIP, TEN_DIP.get("Mon moi"), ten_dot_goi_y("Mon moi", 2026)), (True, "Món mới", "Món mới 2026"))
	la("mã theo ngày", ma_dot_mon_moi("2026-12-19"), "MONMOI-20261219")
	la("trùng ngày thêm -2, -3", (ma_dot_mon_moi("2026-12-19", ["MONMOI-20261219"]),
		ma_dot_mon_moi("2026-12-19", ["MONMOI-20261219", "MONMOI-20261219-2"])), ("MONMOI-20261219-2", "MONMOI-20261219-3"))
	for dt in ("vagabond_dot_tang_qua", "vagabond_mau_loi_chuc"):
		p = os.path.join(GOI, "vagabond", "doctype", dt, dt + ".json")
		d = json.load(open(p, encoding="utf-8"))
		o = [f for f in d["fields"] if f["fieldname"] == "dip"][0]["options"].split("\n")
		la("ô Dịp của %s có Món mới, khớp danh mục máy chủ" % dt, sorted(o), sorted(DIP))


@ca("v914: nạp nguyên app: đợt Món mới có nút Nhắn Zalo, bỏ chip tặng; hộp Nhắn Zalo chia sẻ ảnh + câu; máy tính mở đúng khung chat; Đã nhắn xong đổi liên hệ")
def _man():
	k = _node()
	la("không nổ ngầm", k["no_nen"], [])
	m = k["mon_moi"]
	la("Nhắn Zalo trên mọi dòng, dòng đã nhắn ghi Nhắn lại", m["zalo"], ["💬 Nhắn Zalo"] + ["💬 Nhắn lại Zalo"] * 3)
	# Codex #875 P1: khách mua món mới là đơn bán; nút Lên đơn tặng đi luồng Hàng tặng, gạt công nợ sang chi phí.
	la("không nút Lên đơn tặng; dòng khách đồng ý nhắc lên đơn bán ở Chat tư vấn khách", (m["len"], m["nhac_ban"]),
		([False] * 4, [False, False, True, False]))
	la("không chip tặng, không Sao chép đơn tặng, Huỷ tặng, Chờ lên đơn", (m["chip_tang"], m["sao_huy"], m["chip_cho_len"]),
		([False] * 4, False, [False] * 4))
	la("phiếu đã lên đơn vẫn có chip đơn; không chip lọc tặng; tóm tắt đếm khách chưa nhắn",
		(m["chip_don"], m["chip_loc_tang"], m["tom_tat"]), (True, False, True))
	t = k["thuong"]
	la("đợt tặng quà thường giữ nguyên", (t["zalo"], t["chip_tang"], t["chip_loc_tang"]), (False, True, True))
	la("hộp đọc tin đúng phiếu, hiện câu sửa được, đủ hai nút", (k["hop"]["goi"], k["hop"]["ma"], k["hop"]["chu"], k["hop"]["nut"]),
		(["tang_qua.tin_zalo"], "TQV-GIA-1", "Dạ em chào Cô Khách Giả Một ạ.", True))
	la("điện thoại: bảng chia sẻ có ảnh món và câu", k["chia_se"], [{"so_tep": 1, "text": "Dạ em chào Cô Khách Giả Một ạ."}])
	la("Đã nhắn xong: gọi cửa da_nhan_zalo (máy chủ khoá, chỉ đổi phiếu còn Chưa liên hệ), không gửi giá trị trạng thái, vẽ lại",
		(k["xong"]["doi"], k["xong"]["khong_doi_truc"], k["xong"]["ve_lai"], k["xong"]["bao"]),
		(["TQV-GIA-1"], 0, True, "Đã ghi: đã nhắn khách"))
	la("máy tính: mở khung chat Zalo đúng số khách; phiếu máy chủ không đổi thì không báo đã ghi",
		(k["may_tinh"]["mo"], k["may_tinh"]["goi"], k["may_tinh"]["bao"]), (["https://zalo.me/0900000002"], ["TQV-GIA-2"], 0))
	la("thẻ đợt: Món mới đếm khách đồng ý, đợt thường đếm đã tặng", k["dot"], ["dong_y", "da_tang"])
