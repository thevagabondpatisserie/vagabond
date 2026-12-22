# -*- coding: utf-8 -*-
"""v941 App AI cho mọi bộ phận (anh Việt 22/12/2026: "chỉ mang tính làm được cho thu mua thôi à. Các bộ phận
khác có làm được đâu mà em kêu là tự do"). App "viết content theo chuẩn vagabond" từng đọc danh mục mặt hàng
mua rồi trả băng keo logo và đòi gửi quy chuẩn.

Phần thuần ở atelier_ai_thuan: nguồn theo loại việc, hỏi lại trước khi chạy, ô Lần này làm gì, bài viết có ảnh
món. Màn nạp nguyên app_bep.js vào node, máy chủ giả (hanh_vi/atelier_ai_941.js). Quyền từng nguồn, doanh số
không có cột khách, bản vá chuyển phân hệ: bench khung/kiem_that/thu_atelier_ai_941.py. Dữ liệu giả.
"""
import json
import os
import subprocess

from vagabond import atelier_ai_thuan as ai
from vagabond import atelier_core as ac
from vagabond.khung.kiem_thu.nen import ca, la

CAU_ANH = "App viết content theo chuẩn vagabond"


@ca("v941 App AI: nguồn bật sẵn theo loại việc; câu anh Việt (viết content) đọc giọng văn và món, không đọc mặt hàng mua")
def _nguon_theo_viec():
	la("câu anh Việt thử 22/12", ai.goi_y_cong_cu(CAU_ANH), ["giong_van", "mon"])
	la("viết caption món bán chạy: giọng văn, món, doanh số", ai.goi_y_cong_cu("Mỗi thứ Hai viết 3 caption Instagram cho món bán chạy tuần qua"),
		["giong_van", "mon", "doanh_so"])
	la("việc viết nói giá (giá bán) không bật báo giá mua", "bao_gia" in ai.goi_y_cong_cu("Viết bài giới thiệu bánh Noel kèm giá"), False)
	la("việc viết nói rõ báo giá nhà cung cấp thì vẫn bật", "bao_gia" in ai.goi_y_cong_cu("Viết email hỏi báo giá nhà cung cấp bơ"), True)
	la("tồn kho", ai.goi_y_cong_cu("Mỗi sáng liệt kê nguyên liệu sắp hết hàng trong kho"), ["ton_kho", "mat_hang"])
	la("sổ tay", ai.goi_y_cong_cu("Tóm tắt quy trình đóng ca cho nhân viên mới"), ["so_tay"])
	la("doanh số", ai.goi_y_cong_cu("Món nào bán chạy nhất 7 ngày qua"), ["mon", "doanh_so"])
	la("Thu mua cũ giữ nguyên", ai.goi_y_cong_cu("Đầu mỗi tháng tìm nguồn trái cây theo mùa trên internet, so với nhà cung cấp đang mua"),
		["ncc", "bao_gia", "web"])
	la("câu không gợi ý gì: món và sổ tay, không phải danh mục mặt hàng mua", ai.goi_y_cong_cu("Làm giúp tôi một việc"), ["mon", "so_tay"])
	la("việc viết nhận ra", [ai.la_viec_viet(CAU_ANH), ai.la_viec_viet("Soạn tin nhắn chúc Tết khách"), ai.la_viec_viet("Báo tồn kho")],
		[True, True, False])


@ca("v941 Codex #924: câu gợi ý và lời dặn nói ngày trong tuần ra lịch Mỗi tuần; mọi gợi ý App AI ra đúng lịch câu nói")
def _lich_theo_cau():
	from vagabond import atelier_core as ac
	la("Mỗi thứ Hai, thứ Hai hằng tuần, mỗi tuần: Mỗi tuần (sáng thứ Hai)", [ai.goi_y_lich("Mỗi thứ Hai viết caption"),
		ai.goi_y_lich("Thứ Hai hằng tuần báo món bán ít"), ai.goi_y_lich("Mỗi tuần tóm tắt")], ["tuan", "tuan", "tuan"])
	# Codex #924 vòng 3: ngày khác trong tuần không tự đổi thành thứ Hai; để Khi bấm nút và hỏi lại lúc tạo.
	khac = ["Mỗi thứ Sáu viết caption Instagram cho bánh Noel", "Mỗi chủ nhật tóm tắt món bán chạy", "Thứ Tư hằng tuần báo tồn kho",
		"Cuối tuần tổng kết doanh số"]
	la("thứ Sáu, chủ nhật, thứ Tư, cuối tuần: Khi bấm nút, có câu hỏi lịch", [(ai.goi_y_lich(c), len(ai.hoi_lich(c))) for c in khac],
		[("tay", 1)] * 4)
	la("thứ Hai, không nói lịch: không hỏi lịch", [ai.hoi_lich("Mỗi thứ Hai viết caption"), ai.hoi_lich("Viết bài cho bánh Noel")], [[], []])
	la("nói thứ Hai tuần trước (không phải lịch): khi bấm nút", ai.goi_y_lich("Thứ hai tuần trước bán gì"), "tay")
	mong = {"Caption món bán chạy": "tuan", "Món bán chạy, món bán ít": "sang", "Nguyên liệu sắp hết": "sang",
		"Nguồn trái cây theo mùa": "thang"}
	la("bốn gợi ý App AI: lịch lưu theo câu gợi ý", {g["ten"]: ai.mac_dinh(g["cau"])["lich"] for g in ac.GOI_Y
		if g.get("loai") == ai.LOAI}, mong)


@ca("v941 App AI: lời dặn thiếu thì máy hỏi lại trước khi chạy (món nào, đăng ở đâu, lời dặn quá ngắn); đủ thì không hỏi")
def _hoi_lai():
	h = ai.hoi_lai(CAU_ANH)
	la("câu anh Việt: hỏi món và nơi đăng", [len(h), "món nào" in h[0], "Facebook" in h[1]], [2, True, True])
	la("đã nói món và kênh: không hỏi", ai.hoi_lai("Viết 3 caption Instagram cho bánh Noel"), [])
	la("nói món bán chạy, chưa nói kênh: chỉ hỏi kênh", len(ai.hoi_lai("Viết bài cho món bán chạy tuần qua")), 1)
	la("lời dặn quá ngắn: hỏi rõ việc", len(ai.hoi_lai("Viết content")), 1)
	la("việc không phải viết: không hỏi món, kênh", ai.hoi_lai("Mỗi sáng liệt kê nguyên liệu sắp hết hàng trong kho"), [])
	la("lời dặn rỗng: không hỏi (cửa kiểm cấu hình báo trống)", ai.hoi_lai(""), [])


@ca("v941 App AI: ô Lần này làm gì kiểm ở cửa máy chủ (dài, việc ngoài phạm vi) và đi vào cả hai lượt AI")
def _lan_nay():
	la("chữ sạch", ai.kiem_lan_nay("  bài cho   bánh Noel "), ("bài cho bánh Noel", ""))
	la("rỗng hợp lệ", ai.kiem_lan_nay(None), ("", ""))
	la("dài quá", bool(ai.kiem_lan_nay("a" * 301)[1]), True)
	la("đòi đặt hàng thì chặn", bool(ai.kiem_lan_nay("rồi đặt hàng luôn")[1]), True)
	la("lượt web có lần này", ai.cau_web("Tìm nguồn", "ở Đà Lạt").endswith("Lần này người chạy dặn thêm:\nở Đà Lạt"), True)
	la("lượt nội bộ có lần này", "Lần này người chạy dặn thêm:\nbánh Noel" in ai.cau_noi_bo("Viết bài", [], "22/12/2026", "bánh Noel"), True)
	la("không có lần này thì câu như cũ", ai.cau_web("Tìm nguồn"), "Lời dặn của nhân viên:\nTìm nguồn")


@ca("v941 App AI: phân hệ chung cho mọi bộ phận; 9 nguồn chia 4 nhóm; công cụ nội bộ không có tìm web; không nguồn nào về khách")
def _phan_he_nguon():
	la("cấu hình máy đề xuất thuộc phân hệ chung", ai.mac_dinh(CAU_ANH)["phan_he"], "chung")
	la("cửa kiểm cấu hình luôn ghi phân hệ chung", ai.kiem_cau_hinh({"phan_he": "thu_mua", "loi_dan": "x y z w", "cong_cu": ["mon"],
		"lich": "tay"})[0]["phan_he"], "chung")
	la("phân hệ chung có tên", ac.PHAN_HE["chung"]["ten"], "Mọi bộ phận")
	la("nhóm chip", sorted({v["nhom"] for v in ai.CONG_CU.values()}), ["Mạng", "Thu mua", "Thương hiệu và món", "Vận hành"])
	la("mọi nguồn nội bộ có khai công cụ, không có tìm web", [c["name"] for c in ai.khai_cong_cu(list(ai.CONG_CU))],
		["doc_giong_van", "doc_mon", "doc_so_tay", "doc_ton_kho", "doc_doanh_so", "doc_mat_hang", "doc_ncc", "doc_bao_gia"])
	la("tên công cụ đọc ngược đúng khoá", ai.TEN_CONG_CU["doc_doanh_so"], "doanh_so")
	tham = json.dumps([c["input_schema"] for c in ai.khai_cong_cu(list(ai.CONG_CU))], ensure_ascii=False)
	la("không công cụ nào nhận tham số khách, lương, công nợ", [x for x in ("khach", "customer", "luong", "cong_no") if x in tham], [])
	la("gợi ý App AI ở phân hệ chung, có việc cho Marketing, Sales, Kho", [g["ten"] for g in ac.GOI_Y if g["phan_he"] == "chung"][:3],
		["Caption món bán chạy", "Món bán chạy, món bán ít", "Nguyên liệu sắp hết"])


@ca("v941 App AI: kết quả có bài viết hoàn chỉnh (giữ xuống dòng, tối đa 3 bài), ảnh chỉ nhận ảnh doc_mon trả về")
def _bai_viet():
	anh = ai.anh_tu_ket_qua({"dong": [{"anh": "https://anh.example/a.jpg"}, {"anh": "javascript:x"}, {"anh": ""}, "x"]})
	la("ảnh từ kết quả doc_mon, bỏ địa chỉ lạ", anh, {"https://anh.example/a.jpg"})
	bai = [{"tieu_de": "Bài %d" % i, "noi_dung": "Dòng 1  \r\n\r\n\r\n  Dòng   2", "anh": "https://anh.example/a.jpg"} for i in range(5)]
	bai[1]["anh"] = "https://bia.example/b.jpg"
	kq = ai.doc_ket_qua(json.dumps({"tom_tat": "Đã chọn bánh giả", "bai_viet": bai + [{"noi_dung": ""}, "x"]}, ensure_ascii=False), set(), anh)
	la("tối đa 3 bài, giữ xuống dòng, gọn khoảng trắng", [len(kq["bai_viet"]), kq["bai_viet"][0]["noi_dung"]], [3, "Dòng 1\n\nDòng 2"])
	la("ảnh ngoài danh sách bị bỏ", [b["anh"] for b in kq["bai_viet"]], ["https://anh.example/a.jpg", "", "https://anh.example/a.jpg"])
	chi_bai = ai.doc_ket_qua(json.dumps({"bai_viet": [{"tieu_de": "A", "noi_dung": "Nội dung"}]}), set())
	la("chỉ có bài viết vẫn là kết quả", [chi_bai["tom_tat"], len(chi_bai["bai_viet"]), chi_bai["muc"]], ["", 1, []])
	la("bài dài cắt ở trần", len(ai.doc_ket_qua(json.dumps({"bai_viet": [{"noi_dung": "a" * 5000}]}), set())["bai_viet"][0]["noi_dung"]),
		ai.DAI_BAI)
	la("khuôn trả lời dặn tự chọn khi thiếu, viết bài thật vào bai_viet",
		["TỰ CHỌN" in ai.HE_THONG_NOI_BO, '"bai_viet"' in ai.HE_THONG_NOI_BO, "doc_giong_van" in ai.HE_THONG_NOI_BO], [True, True, True])


@ca("v941 App AI: giọng văn thật (13 KB) đi trọn trong một kết quả công cụ; bài dài hơn trần thì cắt đuôi, không bỏ cả bài")
def _tran_bai_chu():
	p = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "giong_van_bai_dang.md")
	gv = open(p, encoding="utf-8").read()
	s = ai.cat_json({"giong_van": ai.cat_byte(gv, ai.tran_ket_qua("giong_van") - 400)}, ai.tran_ket_qua("giong_van"))
	la("giọng văn đi trọn, không bị cắt", [json.loads(s).get("giong_van") == gv, "da_cat" in json.loads(s)], [True, False])
	dai = "Dòng có \"ngoặc\" và xuống dòng\n" * 2000
	s2 = ai.cat_json({"so_tay": dai}, 12000)
	j = json.loads(s2)
	la("bài quá trần: cắt đuôi cho vừa, có cờ đã cắt", [len(s2.encode("utf-8")) <= 12000, j.get("da_cat"), len(j.get("so_tay", "")) > 5000],
		[True, True, True])
	la("cắt theo byte không vỡ chữ có dấu", ai.cat_byte("Bánh ngọt", 3), "B\u00e1")


@ca("v941 App AI màn: chip nhóm, Máy cần biết thêm, ô Lần này làm gì, hỏi lại không tốn tiền, Chạy luôn, bài viết có ảnh và nút Chép")
def _hanh_vi():
	goi = os.path.normpath(os.path.join(os.path.dirname(__file__), "hanh_vi", "atelier_ai_941.js"))
	r = subprocess.run(["node", goi], capture_output=True)
	la("node chạy được: " + r.stderr.decode("utf-8")[:300], r.returncode, 0)
	k = json.loads(r.stdout.decode("utf-8") or "{}")
	la("không lỗi", k.get("loi"), None)
	la("không nổ ngầm", k.get("no_nen"), [])
	la("màn tạo app viết content: 4 nhóm chip, 9 nguồn, khung Máy cần biết thêm, chưa tốn tiền, chưa có nút chạy",
		k.get("tao"), {"nhom": 4, "chip": 9, "can": True, "chua_ton": True, "chay_luon": False})
	la("ô Lần này trống, bấm Chạy ngay: máy chủ hỏi lại, không mở lại app, khung có nút Chạy luôn, nút chạy bấm lại được",
		k.get("hoi"), {"o": True, "goi": [["", 0]], "mo": 0, "khung": True, "nut": True})
	la("chữ đang gõ ở ô Lần này còn sau khi màn vẽ lại", k.get("giu_chu"), "bài cho bánh Noel giả, đăng Facebook")
	la("Chạy ngay gửi kèm lần này, xong thì ô trống, kết quả ghi Lần này", k.get("chay"),
		{"goi": ["bài cho bánh Noel giả, đăng Facebook", 0], "o_trong": "", "lan_nay": True})
	la("bài viết: tiêu đề, ảnh món, giữ xuống dòng, chữ lạ đã thoát, có nút Chép", k.get("bai"),
		{"tieu": True, "anh": True, "dong": True, "thoat": True, "nut": True})
	la("bấm Chép: chép đúng bài, nút đổi Đã chép", k.get("chep"), {"chu": True, "nut": "Đã chép"})
	la("Chạy luôn từ khung hỏi gửi bỏ hỏi", k.get("chay_luon"), [["", 0], ["", 1]])
	la("Codex #924: Lưu và chạy thử khi máy hỏi lại: không báo AI đang làm, trang app có khung hỏi và nút Chạy luôn", k.get("luu_hoi"),
		{"goi": [["", 0]], "toast": "Đã lưu. Máy cần biết thêm trước khi chạy, xem khung vàng.", "khung": True})
