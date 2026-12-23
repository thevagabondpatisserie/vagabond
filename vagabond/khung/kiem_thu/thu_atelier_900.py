# -*- coding: utf-8 -*-
"""v900 Vagabond Atelier: trợ lý ở mọi màn hiểu câu xin tạo app, ô App trên trang chủ (Của tôi,
Của bộ phận, Gợi ý), chủ app bấm Chia sẻ cho bộ phận, người khác chỉ xem và ghim.
Anh Việt chọn 18/12/2026 ("A và A"). Phần thuần ở atelier_core; màn nạp nguyên app_bep.js vào node,
máy chủ giả. Quyền và bộ phận thật kiểm ở bench khung/kiem_that/thu_atelier_889.py. Dữ liệu giả.
"""
import json
import os
import subprocess

from vagabond import atelier_core as ac
from vagabond.khung.kiem_thu.nen import ca, la


@ca("v900 Atelier: câu nào là xin tạo app, câu nào là hỏi cách dùng, câu nào xin loại app chưa có")
def _hieu_cau():
	tao = ["Tạo app so giá bơ lạt cho 48 kg", "So giá whipping", "Tạo cho tôi một app theo dõi giá bơ",
		"Hãy tạo app: theo dõi giá bơ", "Báo tôi khi giá bơ tăng 5%", "Tạo app giá bơ", "nhà cung cấp nào rẻ nhất cho bột mì"]
	hoi = ["Cách tạo app thế nào?", "Làm sao để duyệt phiếu chi", "Phiếu nhập kho ở đâu", "So giá ở đâu?",
		"Khi nào bánh hết thì báo tôi?", "", "x" * 500]
	chua = ["Mỗi sáng báo tôi hàng sắp hết mà chưa có đơn mua", "Nhắc tôi gọi nhà cung cấp", "Tạo app chấm công"]
	la("câu xin tạo app (có việc so giá, theo dõi giá)", [c for c in tao if not ac.la_cau_tao_app(c)], [])
	la("câu hỏi cách dùng, câu rỗng, câu quá dài: không phải xin tạo app", [c for c in hoi if ac.la_cau_tao_app(c)], [])
	la("câu hỏi không bị coi là xin loại app chưa có", [c for c in hoi if ac.xin_app_chua_co(c)], [])
	la("xin app tự nhắc, app không về giá: báo chưa có, không mở màn tạo", [(c, ac.la_cau_tao_app(c), ac.xin_app_chua_co(c)) for c in chua],
		[(c, False, True) for c in chua])
	la("xin tạo app thì không đồng thời là loại chưa có", [c for c in tao if ac.xin_app_chua_co(c)], [])
	la("bỏ chữ Tạo app ở đầu câu, viết hoa chữ đầu", [ac.bo_chu_tao_app(c) for c in tao[:4]],
		["So giá bơ lạt cho 48 kg", "So giá whipping", "Theo dõi giá bơ", "Theo dõi giá bơ"])
	r = ac.doc_cau(ac.bo_chu_tao_app("Tạo app so giá bơ lạt cho 48 kg"))
	la("câu đã bỏ chữ Tạo app đọc ra đúng loại, số lượng, mặt hàng", [r["doi"].get("loai"), r["doi"].get("so_luong"), r["mat_hang_chu"]],
		["so_gia", 48.0, "bơ lạt"])


@ca("v900 Atelier: mỗi câu gợi ý đọc ra đúng loại app và mặt hàng, không hỏi lại, chỉ hiện cho phân hệ có quyền")
def _goi_y():
	for g in ac.GOI_Y:
		if g["loai"] == "app_ai":
			# v917: gợi ý App AI đi thẳng màn App AI (data-atlloai), không qua đọc câu so giá.
			continue
		r = ac.doc_cau(g["cau"])
		la("gợi ý " + g["ten"], [r["doi"].get("loai"), bool(r["mat_hang_chu"]), r["hoi_lai"], r["tu_choi"], ac.la_cau_tao_app(g["cau"])],
			[g["loai"], True, [], "", True])
	la("không có phân hệ thì không gợi ý", ac.goi_y([]), [])
	# v941: gợi ý App AI thuộc phân hệ chung (mọi bộ phận); Thu mua thấy thêm gợi ý So giá, Theo dõi giá.
	la("Thu mua cộng phân hệ chung có đủ gợi ý", len(ac.goi_y(["thu_mua", "chung"])), len(ac.GOI_Y))
	la("người ngoài Thu mua chỉ thấy gợi ý App AI", sorted({g["loai"] for g in ac.goi_y(["chung"])}), ["app_ai"])
	la("gợi ý So giá chỉ cho Thu mua", sorted({g["loai"] for g in ac.goi_y(["thu_mua"])}), ["so_gia", "theo_doi_gia"])
	la("phân hệ khác không lấy gợi ý Thu mua", ac.goi_y(["marketing"]), [])


@ca("v900 Atelier màn: trợ lý mở màn tạo app, ô App ba chip có đếm, lọc, tìm, gợi ý, chia sẻ, người dùng chung chỉ xem")
def _hanh_vi():
	goi = os.path.normpath(os.path.join(os.path.dirname(__file__), "hanh_vi", "atelier_900.js"))
	r = subprocess.run(["node", goi], capture_output=True)
	la("node chạy được: " + r.stderr.decode("utf-8")[:300], r.returncode, 0)
	k = json.loads(r.stdout.decode("utf-8") or "{}")
	la("không lỗi", k.get("loi"), None)
	la("không nổ ngầm", k.get("no_nen"), [])
	la("nhân viên tạo được app: có trợ lý, ô App ngay dưới Việc cần làm, lời mở đầu chỉ cách tạo app", k.get("co_tro_ly"),
		{"co": True, "duoc": 1, "o_app": ["VCL", "ATAPP"], "goi": True})
	la("không tạo được app, không phải quản lý: không trợ lý, không ô App", k.get("khong_tao"), {"co": False, "html": ""})
	t = k.get("tao") or {}
	la("câu xin tạo app: mở màn Tạo app, xem trước đúng câu, đóng khung, không hỏi sổ tay", [t.get("man"), bool(t.get("cau")), t.get("hoi"), t.get("dong"), t.get("ban")],
		[True, True, 0, 0, True])
	la("loại app chưa có: nói thật, có nút mở màn tạo app, không hỏi sổ tay", k.get("chua_co"), {"chu": True, "nut": True, "hoi": 0})
	la("nhân viên hỏi cách dùng: không gọi sổ tay (chỉ quản lý), có câu chỉ cách", k.get("nv_hoi"), {"hoi": 0, "chu": True})
	la("quản lý không tạo được app: đi thẳng sổ tay như cũ", k.get("ql"), {"hieu": 0, "hoi": 1})
	la("quản lý tạo được app, câu thường: hỏi hiểu câu rồi vẫn tới sổ tay", k.get("ql_tao"), {"hieu": 1, "hoi": 1})
	m = k.get("man_app") or {}
	la("ô App: chip nguồn và chip trạng thái có đếm, chip từng dòng, ảnh mặt hàng, ô tìm, nút Tạo app", m,
		{"chip": ["Của tôi 2*", "Của bộ phận 1", "Gợi ý 2", "Tất cả 2*", "Vượt ngưỡng 1", "Chia sẻ 1",
			"Mọi ngày 2*", "7 ngày 1", "30 ngày 1"],
		"ds": ["So giá Bơ giả|Đang chia sẻ", "Theo dõi giá Kem giả|Vượt ngưỡng"], "anh": True, "tim": True, "tao": True})
	la("hàng khoảng ngày: chip 7 ngày chỉ còn app sửa trong 7 ngày, đếm theo ngày", k.get("ngay_7"),
		{"chip": ["Của tôi 2*", "Của bộ phận 1", "Gợi ý 2", "Tất cả 2*", "Vượt ngưỡng 1", "Chia sẻ 1",
			"Mọi ngày 2", "7 ngày 1*", "30 ngày 1"], "ds": ["So giá Bơ giả|Đang chia sẻ"]})
	la("7 ngày + Vượt ngưỡng không còn app: nói bằng chữ; bỏ lọc trạng thái thì lại có app", [k.get("ngay_rong"), k.get("ngay_rong2")], [True, False])
	la("chip Vượt ngưỡng chỉ còn app vượt", k.get("loc_vuot"), ["Theo dõi giá Kem giả|Vượt ngưỡng"])
	la("lọc ngày thuần: từ ngày, mọi ngày, gợi ý không lọc ngày, lùi ngày qua tháng", k.get("loc_ngay"), [1, 3, 1, "2026-02-24"])
	la("đóng trợ lý, chuyển màn rồi máy mới trả lời: giữ màn App, không mở màn tạo app, trợ lý gửi tiếp được", k.get("tra_muon"),
		{"man": True, "xem": 0, "ban": 0, "nut": False})
	la("chip Của bộ phận: app đồng nghiệp chia sẻ, ghi người tạo", k.get("bo_phan"),
		{"chip": ["Của tôi 2", "Của bộ phận 1*", "Gợi ý 2", "Tất cả 1*", "Mọi ngày 1*", "7 ngày 1", "30 ngày 1"],
		"ds": ["So giá Bột giả|Dùng chung"], "chu": True})
	la("tìm theo chữ không dấu", k.get("tim_kem"), ["Theo dõi giá Kem giả|Vượt ngưỡng"])
	la("tìm không ra: nói bằng chữ", k.get("tim_rong"), True)
	la("chip Gợi ý: câu mẫu có chip Gợi ý", k.get("goi_y"),
		{"chip": ["Của tôi 2", "Của bộ phận 1", "Gợi ý 2*"], "ds": ["So giá bơ lạt|Gợi ý", "Theo dõi giá whipping cream|Gợi ý"]})
	la("bấm gợi ý: mở màn Tạo app, xem trước đúng câu mẫu", k.get("bam_goi_y"),
		{"man": True, "cau": "So giá bơ lạt giữa các nhà cung cấp cho 48 kg"})
	la("chưa ghi bộ phận: nói rõ nhờ quản trị ghi", k.get("rong_bo_phan"), True)
	la("bộ phận có app nhưng ngoài khoảng ngày: chỉ cách bỏ lọc, không nói chưa ai chia sẻ; bỏ lọc thấy lại app", k.get("bo_phan_loc"),
		{"loc": True, "chua_ai": False, "het_loc": 1})
	la("lỗi tải: câu chữ và nút Thử lại", k.get("loi_tai"), {"chu": True, "nut": True})
	la("mở app người khác chia sẻ: không Sửa, Tắt, Chia sẻ; có dòng App của ai chia sẻ; vẫn ghim; ô ghim ghi app bộ phận", k.get("xem_chung"),
		{"sua": False, "tat": False, "chia": False, "chu": True, "ghim": True, "hub": 1})
	la("chủ app bấm Chia sẻ: gọi máy chủ bật, mở lại thấy Đang chia sẻ, Thôi chia sẻ, vẫn sửa được", k.get("chia_se"),
		{"truoc": True, "goi": [["ATL-00001", 1]], "sau": True, "sua": True})
	la("lọc thuần: Đang chia sẻ, Vượt ngưỡng, tìm không dấu, tìm theo người tạo, gợi ý bỏ qua chip trạng thái", k.get("loc"), [1, 1, 1, 1, 1])
