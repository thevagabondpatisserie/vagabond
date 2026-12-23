# -*- coding: utf-8 -*-
"""v917 Vagabond Atelier App AI tự do (#825 đợt 2, anh Việt duyệt 19/12/2026).

Phần thuần ở atelier_ai_thuan: câu nào là App AI, kiểm cấu hình, lịch, tiền giữ trước mỗi lần gọi,
đọc kết quả (link chỉ từ trang công cụ tìm trả về). Màn nạp nguyên app_bep.js vào node, máy chủ giả
(hanh_vi/atelier_ai_917.js). Khoá tiền, quyền người chạy, lịch chạy thật kiểm ở bench
khung/kiem_that/thu_atelier_ai_917.py. Dữ liệu giả.
"""
import json
import os
import subprocess
from datetime import datetime

from vagabond import atelier_ai_thuan as ai
from vagabond.khung.kiem_thu.nen import ca, la


@ca("v917 App AI: câu nói thẳng so giá, theo dõi giá đi app dựng sẵn; câu tự do (tìm nguồn theo mùa) là App AI")
def _phan_loai():
	ro = ["Tạo app so giá bơ lạt cho 48 kg", "Theo dõi giá whipping, báo tôi khi tăng 5%", "So sánh giá bột mì giữa các bên"]
	tu_do = ["Tìm trên internet nguồn trái cây tươi theo mùa", "Đầu mỗi tháng tìm nguồn trái cây theo mùa ở Đà Lạt",
		"Mỗi sáng xem nhà cung cấp nào mới có báo giá", "Tìm nhà nhập khẩu bơ Pháp ở Hà Nội"]
	la("câu nói thẳng việc giá", [c for c in ro if not ai.la_viec_gia_ro(c)], [])
	la("câu tự do không bị coi là so giá", [c for c in tu_do if ai.la_viec_gia_ro(c)], [])
	ch = ai.mac_dinh("Tạo app đầu mỗi tháng tìm nguồn trái cây theo mùa trên internet, so với nhà cung cấp đang mua")
	la("cấu hình máy đề xuất: lịch tháng, bật tìm web và nhà cung cấp, tên bỏ chữ tạo app và cụm lịch",
		[ch["loai"], ch["lich"], "web" in ch["cong_cu"], "ncc" in ch["cong_cu"], ch["ten"]],
		["app_ai", "thang", True, True, "Tìm nguồn trái cây theo mùa trên internet"])
	# v941: câu không gợi ý nguồn nào thì bật món đang bán và sổ tay (không còn mặc định danh mục mặt hàng mua).
	la("câu không gợi ý công cụ nào thì bật món và sổ tay", ai.goi_y_cong_cu("Làm giúp tôi một việc"), ["mon", "so_tay"])
	la("lịch theo câu", [ai.goi_y_lich("Mỗi sáng báo tôi"), ai.goi_y_lich("hằng tuần xem"), ai.goi_y_lich("Tìm nguồn")],
		["sang", "tuan", "tay"])


@ca("v917 App AI: kiểm cấu hình máy khách gửi lên ở mọi cửa (lời dặn, công cụ theo quyền, lịch, việc ngoài phạm vi)")
def _kiem_cau_hinh():
	tot = {"ten": " Nguồn  giả ", "loi_dan": "Tìm nguồn trái cây", "cong_cu": ["web", "ncc", "la"], "lich": "sang", "mat_hang": "X"}
	sach, loi = ai.kiem_cau_hinh(tot, duoc=["ncc", "web"])
	la("cấu hình tốt: sạch, thứ tự công cụ cố định, bỏ khoá lạ", [loi, sach["ten"], sach["cong_cu"], sach["lich"], "mat_hang" in sach],
		[[], "Nguồn giả", ["ncc", "web"], "sang", False])
	_s, loi = ai.kiem_cau_hinh(dict(tot, cong_cu=["bao_gia", "web"]), duoc=["web"])
	la("công cụ tài khoản không được xem thì báo, không lưu", any("Báo giá" in x for x in loi), True)
	la("lời dặn rỗng, không công cụ, lịch lạ: ba câu báo", len(ai.kiem_cau_hinh({"loi_dan": " ", "cong_cu": [], "lich": "x"})[1]), 3)
	la("lời dặn quá dài", any("dài quá" in x for x in ai.kiem_cau_hinh(dict(tot, loi_dan="a" * 601))[1]), True)
	la("lời dặn đòi đặt hàng thì chặn", bool(ai.kiem_cau_hinh(dict(tot, loi_dan="Tìm giá rồi đặt hàng luôn với bên rẻ nhất"))[1]), True)
	la("lời dặn nói gửi tin không chặn (App AI không có công cụ gửi)", ai.kiem_cau_hinh(dict(tot, loi_dan="Tìm nguồn rồi gửi tin cho tôi"))[1], [])
	la("không phải dict", ai.kiem_cau_hinh("x")[1], ["Cấu hình không đúng dạng."])


@ca("v917 App AI: lịch chạy kế, khoá kỳ (mỗi kỳ chạy một lần), cuối tháng, cuối năm, đúng giờ chạy")
def _lich():
	d = datetime
	la("mỗi sáng: trước 7 giờ là hôm nay, sau là mai", [ai.lan_ke("sang", d(2026, 2, 28, 6, 59)), ai.lan_ke("sang", d(2026, 2, 28, 7, 0))],
		[d(2026, 2, 28, 7), d(2026, 3, 1, 7)])
	la("mỗi tuần: thứ Hai 7 giờ", [ai.lan_ke("tuan", d(2026, 12, 19, 10)), ai.lan_ke("tuan", d(2026, 12, 21, 6))],
		[d(2026, 12, 21, 7), d(2026, 12, 21, 7)])
	la("hằng tháng: ngày 1, qua năm mới", [ai.lan_ke("thang", d(2026, 12, 31, 23, 59)), ai.lan_ke("thang", d(2026, 1, 1, 6))],
		[d(2027, 1, 1, 7), d(2026, 1, 1, 7)])
	la("bấm nút: không có lần kế", ai.lan_ke("tay", d(2026, 12, 19)), None)
	la("khoá kỳ", [ai.ky_cua("sang", d(2026, 12, 19, 7)), ai.ky_cua("tuan", d(2026, 12, 21, 7)), ai.ky_cua("thang", d(2026, 12, 1, 7))],
		["2026-12-19", "2026-T52", "2026-12"])


@ca("v917 App AI: tiền giữ trước mỗi lần gọi là mức tối đa (token vào, tìm web, token ra); trần đọc đúng 0 và ô trống")
def _tien():
	gia = (2.0, 10.0)
	khong_tim = ai.usd_toi_da(gia, 10000, 3000, 0)
	la("không tìm web: (byte + khung) x giá vào + max_tokens x giá ra", khong_tim, (12000 * 2.0 + 3000 * 10.0) / 1e6)
	co_tim = ai.usd_toi_da(gia, 10000, 3000, 2)
	mong = ((12000 * 3 + 25000 * 3) * 2.0 + 3000 * 10.0) / 1e6 + 2 * 0.01
	la("tìm web 2 lần: thân đọc lại mỗi lần, kết quả tìm cộng dồn, cộng phí mỗi lần tìm", co_tim, mong)
	la("tìm nhiều luôn đắt hơn", ai.usd_toi_da(gia, 10000, 3000, 5) > co_tim > khong_tim, True)
	la("đổi ra đồng làm tròn lên", ai.vnd(0.0001), 3)
	la("trần: trống là mặc định, 0 là chặn hẳn, chữ lạ là mặc định", [ai.tran_hieu_luc(None, 50000), ai.tran_hieu_luc("", 50000),
		ai.tran_hieu_luc(0, 50000), ai.tran_hieu_luc("0", 50000), ai.tran_hieu_luc("abc", 50000), ai.tran_hieu_luc(-5, 50000)],
		[50000, 50000, 0, 0, 50000, 0])


@ca("v917 App AI: tiền đang tính vào trần gồm khoản đã gửi (không tự hoàn) và khoản chưa gửi còn trong 10 phút")
def _dang_tinh():
	bg = datetime(2026, 12, 19, 12, 0)
	dong = [{"tien_that": 1000, "giu": 0}, {"tien_that": 0, "giu": 500, "giu_tt": ai.GIU_DA, "giu_luc": "2026-12-01 00:00:00"},
		{"tien_that": 0, "giu": 300, "giu_tt": ai.GIU_CHUA, "giu_luc": datetime(2026, 12, 19, 11, 55)},
		{"tien_that": 0, "giu": 200, "giu_tt": ai.GIU_CHUA, "giu_luc": "2026-12-19 11:49:59"},
		{"tien_that": 0, "giu": 100, "giu_tt": ai.GIU_CHUA, "giu_luc": None}]
	la("tiền thật + đã gửi (cũ cũng tính) + chưa gửi trong hạn + chưa gửi không rõ giờ; bỏ chưa gửi quá 10 phút",
		ai.dang_tinh(dong, bg), 1000 + 500 + 300 + 100)
	la("đủ cả hai trần thì giữ được", ai.ly_do_khong_giu(1000, 5000, 2000, 50000, 300000), "")
	la("đúng bằng trần vẫn giữ được", ai.ly_do_khong_giu(48000, 48000, 2000, 50000, 300000), "")
	la("quá trần app", "App này" in ai.ly_do_khong_giu(49000, 1000, 2000, 50000, 300000), True)
	la("quá trần tiệm", "Cả tiệm" in ai.ly_do_khong_giu(1000, 299000, 2000, 50000, 300000), True)
	la("trần 0 chặn mọi lần gọi", bool(ai.ly_do_khong_giu(0, 0, 1, 0, 300000)), True)


@ca("v917 App AI: lần chạy chết tính từ lúc máy nhận (Codex #881), chờ hàng đợi lâu chưa phải chết")
def _lan_chet():
	t0 = datetime(2026, 12, 19, 7, 0)

	def sau(giay):
		return datetime.fromtimestamp(t0.timestamp() + giay)

	la("chờ hàng đợi 20 phút, máy chưa nhận: chưa chết", ai.lan_chet(ai.TT_CHAY, t0, None, sau(1200)), "")
	la("máy nhận lúc phút 20, chạy 10 phút: chưa chết", ai.lan_chet(ai.TT_CHAY, t0, sau(1200), sau(1800)), "")
	la("máy nhận rồi chạy quá 15 phút: chết", ai.lan_chet(ai.TT_CHAY, t0, sau(1200), sau(1200 + 901)), ai.CAU_CHET)
	la("đúng 15 phút: chưa chết", ai.lan_chet(ai.TT_CHAY, t0, sau(0), sau(900)), "")
	la("chờ hàng đợi quá 2 giờ: báo kẹt", ai.lan_chet(ai.TT_CHAY, t0, None, sau(7201)), ai.CAU_KET_HANG)
	la("đã xong thì không bao giờ chết", ai.lan_chet(ai.TT_XONG, t0, sau(0), sau(99999)), "")


@ca("v917 App AI: bước web chỉ có lời dặn; bước nội bộ không có công cụ tìm web; link kết quả chỉ từ trang công cụ tìm trả về")
def _tach_buoc_va_link():
	la("câu bước web không chứa gì ngoài lời dặn", ai.cau_web("Tìm nguồn"), "Lời dặn của nhân viên:\nTìm nguồn")
	la("công cụ nội bộ không bao giờ có tìm web", [c["name"] for c in ai.khai_cong_cu(["web", "bao_gia", "mat_hang"])],
		["doc_mat_hang", "doc_bao_gia"])
	khoi = [{"type": "text", "text": "x"}, {"type": "web_search_tool_result", "content": [{"url": "https://a.example/1"},
		{"url": "javascript:alert(1)"}, {"url": "https://b.example/2"}]}, {"type": "web_search_tool_result", "content": {"error": "x"}}]
	cho = ai.link_web(khoi)
	la("link công cụ tìm trả về, bỏ địa chỉ lạ", sorted(cho), ["https://a.example/1", "https://b.example/2"])
	gc = ai.doc_ghi_chep(json.dumps({"ghi_chep": [{"chu": "Dâu tây chính vụ", "nguon": "https://a.example/1"},
		{"chu": "Bịa", "nguon": "https://bia.example/"}, {"chu": "", "nguon": "https://b.example/2"}]}), cho)
	la("ghi chép web chỉ giữ dòng có nguồn đã tìm", gc, [{"chu": "Dâu tây chính vụ", "nguon": "https://a.example/1"}])
	la("ghi chép web chỉ là thông tin trong thẻ riêng", "<ghi_chep_web>" in ai.cau_noi_bo("x", gc, "19/12/2026"), True)
	kq = ai.doc_ket_qua("Đây: " + json.dumps({"tom_tat": "Ok", "muc": [{"tieu_de": "Mùa", "dong": [
		{"ten": "Dâu", "nhan": "T12", "chu": "c", "nguon": "https://bia.example/"}, {"ten": "Quýt", "nguon": "https://a.example/1"}]}] * 6,
		"viec_de_xuat": ["a", "", "b"]}), cho)
	la("kết quả: tối đa 4 mục, link ngoài danh sách bị bỏ, việc rỗng bị bỏ",
		[len(kq["muc"]), kq["muc"][0]["dong"][0]["nguon"], kq["muc"][0]["dong"][1]["nguon"], kq["viec_de_xuat"]],
		[4, "", "https://a.example/1", ["a", "b"]])
	la("trả lời không có JSON thì không có kết quả", ai.doc_ket_qua("Xin lỗi", cho), None)
	la("chữ cuối bỏ khối suy nghĩ", ai.chu_cuoi({"content": [{"type": "thinking", "thinking": "x"}, {"type": "text", "text": "A"},
		{"type": "tool_use"}, {"type": "text", "text": "B"}]}), "AB")
	dai = {"dong": [{"ten": "x" * 200}] * 200}
	s = ai.cat_json(dai, 4000)
	la("kết quả công cụ cắt cho vừa trần byte, có cờ đã cắt", [len(s.encode("utf-8")) <= 4000, json.loads(s).get("da_cat")], [True, True])


@ca("v917 App AI màn: câu tự do chuyển màn App AI, chip công cụ và lịch, lưu và chạy thử, kết quả nháp, hỏi lại, người dùng chung")
def _hanh_vi():
	goi = os.path.normpath(os.path.join(os.path.dirname(__file__), "hanh_vi", "atelier_ai_917.js"))
	r = subprocess.run(["node", goi], capture_output=True)
	la("node chạy được: " + r.stderr.decode("utf-8")[:300], r.returncode, 0)
	k = json.loads(r.stdout.decode("utf-8") or "{}")
	la("không lỗi", k.get("loi"), None)
	la("không nổ ngầm", k.get("no_nen"), [])
	la("câu tự do ở màn Tạo app: thay sang màn App AI, không hỏi mặt hàng, 4 chip công cụ (1 khoá), 4 chip lịch, tiền ước và trần",
		k.get("chuyen"), {"man": True, "thay": True, "cau": "Tìm nguồn trái cây theo mùa", "mat_hang": False, "chip": 4, "khoa": 1, "lich": 4, "tien": True})
	la("bấm chip khoá không gọi máy chủ", k.get("khoa_khong_goi"), True)
	la("bỏ chip Nhà cung cấp giữ chữ đang gõ", k.get("bo_ncc"), {"cc": ["mat_hang", "web"], "ten": "Tên tôi gõ", "dan": "Lời dặn tôi gõ", "o": "Lời dặn tôi gõ"})
	la("chọn lịch tháng", [k.get("lich"), k.get("lich_on")], ["thang", True])
	la("bấm lịch lúc mạng chậm rồi gõ thêm: chữ vừa gõ còn nguyên, lịch đổi", k.get("go_cho"),
		{"dan": "Lời dặn gõ thêm lúc chờ", "ten": "Tên tôi gõ", "lich": True})
	l = k.get("luu") or {}
	la("lưu và chạy thử: bấm hai lần một lần lưu, chạy đúng app, mở màn app đang chạy, nút khoá, hẹn hỏi lại",
		[l.get("luu"), l.get("chay"), l.get("mo"), l.get("dang"), l.get("khoa"), (l.get("hen") or 0) >= 1], [1, ["ATL-AI1"], 1, True, True, True])
	la("lần chạy xong: mở lại app, kết quả nháp, nguồn, việc đề xuất, chữ lạ đã thoát, tiền tháng, các lần chạy, nút của chủ",
		k.get("xong"), {"hoi": ["LAN-1"], "mo": 2, "nhap": True, "muc": True, "nguon": True, "viec": True, "thoat": True, "tien": True,
			"cac_lan": True, "sua": True, "tat": True, "chay": True})
	la("rời màn khi đang hỏi lại: không hỏi, không vẽ", k.get("roi"), {"hoi": 0, "ve": True})
	la("ô App: chip Có kết quả mới, dòng phụ App AI + lịch", k.get("o_app"), {"chip": True, "phu": True})
	la("gợi ý App AI mở thẳng màn App AI, không qua đọc câu so giá", k.get("goi_y"), {"man": True, "ai": 1, "cu": 0})
	la("app người khác chia sẻ: chạy được, không sửa, không tắt, không thấy tiền tháng của app; lỗi lần chạy có chữ",
		k.get("chung"), {"sua": False, "tat": False, "chay": True, "chu": True, "loi": True, "tien": False})
	la("lưu trả lời muộn sau khi rời màn: không kéo về", k.get("tre"), {"man": True, "mo": 0})
