# -*- coding: utf-8 -*-
"""v890 Vagabond Atelier (#825): màn Thu mua (nhóm Vagabond Atelier, + Tạo app, xem trước,
sửa bằng lời, Lưu và ghim, mở từ ô ghim, tắt app). Nạp nguyên app_bep.js vào node, máy chủ giả.
Dữ liệu giả.
"""
import json
import os
import subprocess

from vagabond.khung.kiem_thu.nen import ca, la


@ca("v890 Atelier màn app: nhóm trong Thu mua, tạo, sửa bằng lời, đủ 5 ô ghim thì hỏi, mở từ ô ghim, tắt, không vẽ đè")
def _hanh_vi():
	goi = os.path.normpath(os.path.join(os.path.dirname(__file__), "hanh_vi", "atelier_890.js"))
	r = subprocess.run(["node", goi], capture_output=True)
	la("node chạy được: " + r.stderr.decode("utf-8")[:300], r.returncode, 0)
	k = json.loads(r.stdout.decode("utf-8") or "{}")
	la("không lỗi", k.get("loi"), None)
	la("không nổ ngầm", k.get("no_nen"), [])
	la("Thu mua có nhóm Vagabond Atelier, nút + Tạo app, hai app, ghim đúng app đang ghim, chip Vượt ngưỡng", k.get("nhom"),
		{"sec": True, "nut": True, "app": ["AT:ATL-00001", "AT:ATL-00002"], "ghim_bat": ["AT:ATL-00002"], "vuot": True})
	la("ô ghim AT: từ máy chủ vào VGB_HUB, không bị lọc mất", k.get("o_ghim"), {"hub": True, "ghim": ["GOMMUA", "AT:ATL-00002"]})
	la("bấm ghim khi còn chỗ: giữ ô cũ, thêm app", k.get("ghim_them"), ["GOMMUA", "AT:ATL-00002", "AT:ATL-00001"])
	la("+ Tạo app mở màn Tạo app", k.get("tao_man"), True)
	la("Xem trước gửi đúng câu, hiện bản xem trước, Lưu và ghim bật, có Lưu riêng, dòng rẻ nhất, báo giá không xếp hạng",
		k.get("xem"), {"cau": "So giá bơ giả cho 48 kg, tính cả phí giao", "ban": True, "ten": True, "luu_ghim": True,
		"rieng": True, "re_nhat": True, "khong_xep": True})
	la("Sửa bằng lời gửi câu kèm cấu hình đang xem, hiện khung Thay đổi", k.get("sua"),
		{"cau": "Đổi thành 60 kg", "co_cfg": 48, "thay": True})
	lr = k.get("luu_rieng") or {}
	la("đủ 5 ô: hỏi, lựa chọn đầu là Lưu riêng", lr.get("hoi"), ["__rieng", "GOMMUA"])
	la("chọn Lưu riêng: không gửi ghim, 5 ô giữ nguyên", [lr.get("ghim_gui"), lr.get("ghim")],
		[0, ["GOMMUA", "AT:ATL-00002", "AT:ATL-00001", "PO", "NCC"]])
	la("lưu gửi đủ các câu đã gõ, thay màn Tạo bằng app vừa lưu (không chồng màn)", [lr.get("cau_goc"), lr.get("mo"), lr.get("dai"), lr.get("tren_cung_mo")],
		["So giá bơ giả cho 48 kg, tính cả phí giao\nĐổi thành 60 kg", ["ATL-00009"], 0, True])
	la("chọn bỏ ghim PO: chỉ bỏ đúng PO, app mới vào cuối", k.get("luu_bo_po"),
		["GOMMUA", "AT:ATL-00002", "AT:ATL-00001", "NCC", "AT:ATL-00009"])
	la("xem trước chậm, đã lùi về: không vẽ đè", k.get("cham"), {"ve_them": 0, "kq": True})
	la("mở từ ô ghim hỏi đúng app, có nút Tắt app", k.get("mo_ghim"), {"mo": ["ATL-00002"], "ten": True, "nut_tat": True})
	la("Tắt app: gọi máy chủ, bỏ ghim, rời VGB_HUB", k.get("tat"), {"goi": ["ATL-00002"], "ghim": [], "hub": False})
	la("không vai Thu mua: ẩn + Tạo app, nói rõ lý do", k.get("khong_quyen"), {"an_nut": True, "chu": True})
	# Codex #849 vòng 1.
	la("bấm Lưu riêng rồi Lưu và ghim khi chưa trả lời: một lần lưu, hai nút cùng khoá", k.get("luu_hai_nut"), {"so_lan": 1, "khoa": [True, True]})
	la("Xem trước chậm, mở lại Tạo app gõ câu mới: lời đáp cũ bị bỏ, câu mới còn nguyên", k.get("mo_lai_tao"),
		{"kq": True, "ve_them": 0, "cau": "Câu mới đang gõ"})
	la("không nhận ra mặt hàng: có nút Tìm trong danh mục mặt hàng", k.get("khong_thay_mon"), {"hoi": True, "nut_tim": True})
	# v898 nói thay gõ.
	la("micro cạnh ô Tạo app: nghe tiếng Việt, hiện chữ đang nói, bấm lại thì dừng, chữ chốt vào ô, nút hết đỏ", k.get("noi_tao"),
		{"mic": True, "lang": "vi-VN", "bat": 1, "dang_nghe": True, "tam": "So giá bơ", "dung": 1,
		"gia_tri": "So giá bơ cho 48 kg", "tat_den": False})
	la("nói tiếp nối vào sau chữ cũ, Xem trước gửi đúng câu đã nói, ô sửa cũng có micro", k.get("noi_noi"),
		{"gia_tri": "So giá bơ cho 48 kg tính cả phí giao", "gui": "So giá bơ cho 48 kg tính cả phí giao", "mic_sua": True})
	la("bị chặn micro thì chỉ cách cho phép; máy không nghe được thì chỉ micro bàn phím", k.get("noi_loi"),
		{"chan": ["Chưa dùng được micro"], "sua_tat": False, "khong_co": ["Nói thay vì gõ"]})
	la("màn app đã lưu: micro ghi vào ô Mô tả điều muốn sửa", k.get("noi_mo"), "Đổi thành 60 kg")
	la("máy hỏi loại app: có hai nút, bấm Theo dõi giá là gửi loại, không bắt gõ", k.get("chip_loai"),
		{"co_chip": True, "loai": "theo_doi_gia", "cau": "", "het_chip": True})
	la("Tìm trong danh mục: tìm trên máy chủ theo chữ gõ, ra cả mặt hàng ngoài 500 dòng đầu, chọn là gửi đúng mã", k.get("tim_danh_muc"),
		{"dau": 50, "tu_khoa": ["", "whipping"], "dong": ["Kem Whipping giả"], "chon": "MH-GIA-550", "dong_sheet": True})
	la("tìm bị lỗi mạng: báo bằng chữ", k.get("tim_loi"), True)
	td = k.get("tim_dong_cu") or {}
	la("đóng ô chọn trong lúc chờ: bộ hẹn cũ không gọi tìm", td.get("goi_them"), 0)
	la("ô mới không đứng ở Đang tìm", td.get("dang_tim"), False)
	la("ô mới có dòng", (td.get("so_dong") or 0) > 0, True)
	la("hàng chip trạng thái có đếm trên danh sách báo giá; bấm Không xếp hạng chỉ hiện báo giá không xếp, bấm Xếp hạng trở lại", k.get("chip_loc"),
		{"chips": ["Xếp hạng 2", "Còn hạn 2", "Không xếp hạng 1"], "khong": "con:0,con:0,khong:1|", "tat": "con:1,con:1,khong:1|none"})
	la("mở app vượt ngưỡng: chỉ một dòng Vượt ngưỡng, không lặp", k.get("mo_mot_vuot"), 1)
