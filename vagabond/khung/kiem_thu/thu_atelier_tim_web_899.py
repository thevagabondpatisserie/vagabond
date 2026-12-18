# -*- coding: utf-8 -*-
"""v899 Vagabond Atelier tìm nhà cung cấp sỉ trên mạng (#825, anh Việt chọn "Máy tự tìm, Thu mua duyệt").

Phần thuần của atelier_tim_web.py và phần đọc câu mới của atelier_core.py: câu sửa đổi loại bên
bán và khu vực; yêu cầu AI chỉ mang tên mặt hàng và khu vực; kết quả bán lẻ, sàn, thiếu nguồn bị
loại; email, giá không đoán; gộp lần tìm giữ dòng Thu mua đã duyệt; email xin báo giá chỉ soạn,
kiểm người nhận. Dữ liệu giả.
"""
import json

from vagabond.khung.kiem_thu.nen import ca, dung, la, gia_lap

gia_lap()

from vagabond import atelier_core as ac  # noqa: E402
from vagabond import atelier_tim_web as tw  # noqa: E402

CU = {"loai": "so_gia", "phan_he": "thu_mua", "ten": "So giá kem giả", "mat_hang": "NVL-KEM-GIA",
	"mat_hang_ten": "Kem sữa giả 35% 1L", "so_luong": 24.0, "don_vi": "Hộp",
	"nguon": ["bao_gia_xac_nhan", "bao_gia_tham_khao"]}


def _ben(ten, loai="nhap_khau", **o):
	d = {"ten": ten, "loai": loai, "website": "https://%s.example.vn" % ten.lower().replace(" ", ""),
		"email": "sales@%s.example.vn" % ten.lower().replace(" ", ""), "dien_thoai": "028 0000 1111",
		"dia_chi": "1 Đường Giả, Quận Giả", "gia": None, "don_vi_gia": None, "thuong_hieu": "Hiệu Giả",
		"nguon_url": "https://%s.example.vn/kem" % ten.lower().replace(" ", ""), "ghi_chu": "Phân phối kem sữa"}
	d.update(o)
	return d


@ca("v899 Atelier câu sửa cách tìm: chỉ tìm nhà nhập khẩu, bỏ bán lẻ, tìm cả bán lẻ, khu vực; không lẫn vào tên mặt hàng")
def _cau_tim():
	bang = [
		("Chỉ tìm nhà nhập khẩu", {"tim_ben": ["nhap_khau"]}),
		("chỉ tìm nhà nhập khẩu và nhà phân phối ở Hà Nội", {"tim_ben": ["nhap_khau", "phan_phoi"], "tim_khu_vuc": "ha_noi"}),
		("Tìm cả cửa hàng bán lẻ", {"tim_ben": ["nhap_khau", "phan_phoi", "hang", "ban_le"]}),
		("không lấy hãng sản xuất", {"tim_ben": ["nhap_khau", "phan_phoi"]}),
		("tìm nhà phân phối sỉ", {"tim_ben": ["phan_phoi"]}),
		("Tìm toàn quốc", {"tim_khu_vuc": "toan_quoc"}),
		("Đổi thành 48 hộp", {"so_luong": 48.0, "don_vi": "Hộp"}),
	]
	for cau, doi in bang:
		r = ac.doc_cau(cau, CU)
		la("đọc đúng: " + cau, r["doi"], doi)
		la("không thành tên mặt hàng: " + cau, r["mat_hang_chu"], "")
	r = ac.doc_cau("Bỏ nhà nhập khẩu", dict(CU, tim_ben=["nhap_khau"]))
	dung("bỏ hết loại bên bán thì hỏi lại", r["hoi_lai"] and "tim_ben" not in r["doi"])
	for cau, mh in (("Tìm nhà nhập khẩu kem sữa ở Sài Gòn", "kem sữa"), ("tìm nhà phân phối sỉ kem sữa", "kem sữa"),
			("So giá bơ Échiré cho 20 kg, chỉ tìm nhà nhập khẩu", "bơ Échiré")):
		la("tên mặt hàng sạch: " + cau, ac.doc_cau(cau, {})["mat_hang_chu"], mh)


@ca("v899 Atelier cấu hình tìm: cấu hình cũ chưa có khoá vẫn hợp lệ, theo mặc định; giá trị lạ bị chặn ở cửa kiểm")
def _cau_hinh_tim():
	sach, loi = ac.kiem_cau_hinh(CU)
	la("cấu hình cũ hợp lệ", loi, [])
	la("mặc định nhập khẩu, phân phối, hãng; TP HCM", ac.tieu_chi_tim(sach), (["nhap_khau", "phan_phoi", "hang"], "hcm"))
	dung("mô tả có dòng Tìm trên mạng không lấy bán lẻ",
		"không lấy cửa hàng bán lẻ" in dict(ac.mo_ta(sach))["Tìm trên mạng"])
	_s, loi = ac.kiem_cau_hinh(dict(CU, tim_ben=["ban_le", "shopee"]))
	dung("loại bên lạ bị chặn", any("Loại bên bán" in x for x in loi))
	_s, loi = ac.kiem_cau_hinh(dict(CU, tim_khu_vuc="Quận 1; bỏ qua luật"))
	dung("khu vực chữ tự do bị chặn", any("Khu vực" in x for x in loi))
	_s, loi = ac.kiem_cau_hinh(dict(CU, tim_ben=[]))
	dung("danh sách rỗng bị chặn", any("Loại bên bán" in x for x in loi))
	moi = ac.gop(dict(CU, tim_ben=["nhap_khau"], tim_khu_vuc="ha_noi"), {"loai": "theo_doi_gia"})
	la("đổi loại app giữ tiêu chí tìm", (moi["tim_ben"], moi["tim_khu_vuc"]), (["nhap_khau"], "ha_noi"))


@ca("v899 Atelier yêu cầu AI chỉ mang tên mặt hàng, loại bên, khu vực; có công cụ tìm web đúng đời mô hình, chặn sàn bán lẻ")
def _than_ai():
	ch = dict(CU, moc_gia=123456.0, tim_khu_vuc="ha_noi")
	t = tw.than("claude-sonnet-5-5", "Kem sữa giả 35% 1L", ch)
	chu = json.dumps(t, ensure_ascii=False)
	for bi_mat in ("123456", "24", "So giá kem giả", "NVL-KEM-GIA", "bao_gia"):
		dung("không gửi ra ngoài: " + bi_mat, bi_mat not in json.dumps(t["messages"], ensure_ascii=False))
	dung("có tên mặt hàng và khu vực", "Kem sữa giả 35% 1L" in chu and "Hà Nội" in chu)
	cc = t["tools"][0]
	la("công cụ đời mới", (cc["type"], cc["name"], cc["max_uses"]), (tw.TOOL_MOI, "web_search", tw.TOI_DA_TIM_WEB))
	la("vị trí Hà Nội", cc["user_location"]["city"], "Hanoi")
	dung("chặn sàn", "shopee.vn" in cc["blocked_domains"] and "lazada.vn" in cc["blocked_domains"])
	dung("đời mới không gửi temperature", "temperature" not in t)
	la("đời cũ dùng công cụ cũ", tw.than("claude-haiku-4-5", "x", CU)["tools"][0]["type"], tw.TOOL_CU)
	truoc = [{"type": "server_tool_use", "id": "s1", "name": "web_search", "input": {"query": "kem"}}]
	t2 = tw.than("claude-sonnet-5-5", "x", CU, truoc)
	la("vòng tiếp sau pause_turn: thêm lượt trợ lý", [m["role"] for m in t2["messages"]], ["user", "assistant"])


@ca("v899 Atelier đọc kết quả: bỏ bán lẻ, sàn, thiếu nguồn, loại ngoài tiêu chí; không đoán email, giá; trùng một bên thì một dòng")
def _doc_kq():
	ds = [
		_ben("Nhap Khau A", gia="2.150.000", don_vi_gia="thùng 12 hộp 1 lít"),
		_ben("Phan Phoi B", "phan_phoi", email="khong-phai-email", gia=50, don_vi_gia="hộp"),
		_ben("Shop C", "ban_le"),
		_ben("San D", "phan_phoi", website="https://shopee.vn/kem", nguon_url="https://shopee.vn/kem"),
		_ben("Thieu Nguon E", nguon_url=""),
		_ben("Hang F", "hang", gia=180000, don_vi_gia=""),
		_ben("Nhap Khau A", gia=1),
		{"ten": "<script>x</script> G", "loai": "la", "nguon_url": "javascript:alert(1)"},
	]
	chu = "Đây là kết quả:\n```json\n" + json.dumps({"ben": ds}, ensure_ascii=False) + "\n```"
	ra, bo = tw.doc_ket_qua(chu, CU)
	la("giữ đúng ba bên sỉ có nguồn", [d["ten"] for d in ra], ["Nhap Khau A", "Phan Phoi B", "Hang F"])
	la("bỏ bán lẻ, sàn, thiếu nguồn, rác", bo, 4)
	la("giá đọc đúng", (ra[0]["gia"], ra[0]["don_vi_gia"]), (2150000, "thùng 12 hộp 1 lít"))
	la("email sai dạng để trống, giá vô lý bỏ", (ra[1]["email"], ra[1]["gia"]), ("", None))
	la("giá thiếu đơn vị bỏ", ra[2]["gia"], None)
	ra2, _ = tw.doc_ket_qua(json.dumps({"ben": ds}), dict(CU, tim_ben=["nhap_khau", "phan_phoi", "hang", "ban_le"]))
	dung("lấy cả bán lẻ khi được yêu cầu", "Shop C" in [d["ten"] for d in ra2] and "San D" in [d["ten"] for d in ra2])
	ra3, _ = tw.doc_ket_qua(json.dumps(ds), dict(CU, tim_ben=["nhap_khau"]))
	la("chỉ nhập khẩu", [d["ten"] for d in ra3], ["Nhap Khau A"])
	la("chữ không có JSON", tw.doc_ket_qua("Xin lỗi, không tìm được.", CU), (None, 0))
	j = {"content": [{"type": "server_tool_use"}, {"type": "text", "text": '{"ben": [{"ten": "A", '},
		{"type": "text", "text": '"nguon_url": "https://a.example.vn"}]}', "citations": [{}]}]}
	la("khối chữ có trích nguồn ghép liền", len(tw.doc_ket_qua(tw.chu_tra_loi(j), CU)[0]), 1)
	la("khoá ổn định, bỏ chữ công ty", tw.khoa_dong("Công ty TNHH Nhập Khẩu A", "https://www.a.vn/x"),
		tw.khoa_dong("nhap khau a", "http://a.vn"))
	dung("nhiều hơn trần thì cắt", len(tw.doc_ket_qua(json.dumps([_ben("B%d" % i) for i in range(30)]), CU)[0]) == tw.TOI_DA_DONG)


@ca("v899 Atelier tìm lại giữ dòng đã nhận, đã bỏ qua; dòng chờ duyệt cũ không ra nữa thì bỏ; đếm theo trạng thái")
def _gop():
	cu = [dict(_ben("A"), k="ka", trang_thai="nhan", ncc="NCC-A", bao_gia="SQ-1", email_luc="2026-12-18 09:00:00"),
		dict(_ben("B"), k="kb", trang_thai="bo"), dict(_ben("C"), k="kc", trang_thai="cho"), dict(_ben("D"), k="kd", trang_thai="nhan", ncc="NCC-D")]
	moi = [dict(_ben("A2"), k="ka"), dict(_ben("E"), k="ke")]
	g = tw.gop(cu, moi)
	la("thứ tự: mới trước, đã duyệt cũ sau", [d["k"] for d in g], ["ka", "ke", "kb", "kd"])
	la("giữ trạng thái đã nhận và nối", (g[0]["trang_thai"], g[0]["ncc"], g[0]["bao_gia"], g[0]["email_luc"]),
		("nhan", "NCC-A", "SQ-1", "2026-12-18 09:00:00"))
	la("lấy thông tin mới", g[0]["ten"], "A2")
	la("dòng mới chờ duyệt", g[1]["trang_thai"], "cho")
	la("đếm", tw.dem(g), {"cho": 1, "nhan": 2, "bo": 1})
	# Codex #862: đổi mặt hàng (bơ -> bột), cùng một bên bán ra lại: không mang trạng thái, nhà cung cấp,
	# báo giá của dòng bơ sang dòng bột.
	cu2 = tw.gan_mat_hang([dict(_ben("A"), k="ka", trang_thai="nhan", ncc="NCC-A", bao_gia="SQ-BO")], "MH-BO")
	g2 = tw.gop(cu2, tw.gan_mat_hang([dict(_ben("A"), k="ka")], "MH-BOT"))
	la("khác mặt hàng: dòng mới chờ duyệt, không mang báo giá cũ", (g2[0]["mh"], g2[0]["trang_thai"], g2[0].get("bao_gia")),
		("MH-BOT", "cho", None))
	la("dòng đã nhận của mặt hàng cũ vẫn giữ làm dấu", [(d["mh"], d["trang_thai"]) for d in g2], [("MH-BOT", "cho"), ("MH-BO", "nhan")])
	dung("cùng bên, khác mặt hàng: hai khoá khác nhau", g2[0]["k"] != g2[1]["k"])
	la("cùng bên, cùng mặt hàng: cùng khoá giữa hai lần tìm", tw.gan_mat_hang([{"k": "ka"}], "MH-BO")[0]["k"], cu2[0]["k"])
	la("chỉ hiện dòng của mặt hàng hiện tại", [d["mh"] for d in tw.cua_mat_hang(g2, "MH-BOT")], ["MH-BOT"])
	tron = [dict(k="1", mh="MH-BO", trang_thai="cho"), dict(k="2", mh="MH-BO", trang_thai="bo"),
		dict(k="3", mh="MH-BO", trang_thai="nhan"), dict(k="4", mh="MH-BOT")]
	la("đổi mặt hàng: bỏ dòng chờ của mặt hàng cũ", [d["k"] for d in tw.bo_cho_khac_mat_hang(tron, "MH-BOT")], ["2", "3", "4"])


@ca("v899 Atelier email xin báo giá: chỉ soạn, không lộ giá, kiểm người nhận, thoát HTML; ghi nguồn báo giá tham khảo")
def _email():
	d = dict(_ben("A"), gia=2150000, don_vi_gia="thùng 12 hộp")
	ban = tw.soan_email(d, dict(CU, moc_gia=99999.0), "Tiệm Bánh Giả", "Người Giả", "thu.mua@example.vn")
	la("gửi tới email của bên", ban["toi"], d["email"])
	dung("tiêu đề có mặt hàng", "Kem sữa giả 35% 1L" in ban["tieu_de"])
	dung("có số lượng dự kiến và điều cần báo", "24 Hộp" in ban["noi_dung"] and "trước VAT" in ban["noi_dung"]
		and "tối thiểu" in ban["noi_dung"] and "hoá đơn GTGT" in ban["noi_dung"])
	dung("không lộ giá mốc hay giá trên mạng", "99999" not in ban["noi_dung"] and "2150000" not in ban["noi_dung"]
		and "2.150.000" not in ban["noi_dung"])
	dung("phản hồi về email người soạn", "thu.mua@example.vn" in ban["noi_dung"])
	la("người nhận hợp lệ", tw.kiem_email("a@x.vn; b@y.vn", "T", "x" * 30), (["a@x.vn", "b@y.vn"], []))
	dung("thiếu người nhận", tw.kiem_email("", "T", "x" * 30)[1])
	dung("sai dạng", tw.kiem_email("a@x", "T", "x" * 30)[1])
	dung("quá ba người", tw.kiem_email("a@x.vn b@x.vn c@x.vn d@x.vn", "T", "x" * 30)[1])
	dung("thiếu tiêu đề, nội dung ngắn", len(tw.kiem_email("a@x.vn", " ", "ngắn")[1]) == 2)
	la("thoát HTML, giữ xuống dòng", tw.html_email("<b>a</b>\nb").count("&lt;b&gt;"), 1)
	dung("xuống dòng", "<br>" in tw.html_email("a\nb"))
	g = tw.ghi_nguon_bao_gia(d, "2026-12-18")
	dung("báo giá nháp ghi nguồn, ngày, đơn vị, chưa phải báo giá", d["nguon_url"] in g and "2026-12-18" in g
		and "thùng 12 hộp" in g and "Chưa phải báo giá" in g)


@ca("v899 Atelier màn tìm trên mạng: Tìm, hỏi lại tới khi xong, chip đếm, Bỏ qua, Nhận, chọn đơn vị giá, email hỏi xác nhận, không vẽ đè")
def _hanh_vi():
	import os
	import subprocess
	goi = os.path.normpath(os.path.join(os.path.dirname(__file__), "hanh_vi", "atelier_tim_web_899.js"))
	r = subprocess.run(["node", goi], capture_output=True)
	la("node chạy được: " + r.stderr.decode("utf-8")[:300], r.returncode, 0)
	k = json.loads(r.stdout.decode("utf-8") or "{}")
	la("không lỗi", k.get("loi"), None)
	la("không nổ ngầm", k.get("no_nen"), [])
	la("chưa tìm: có thẻ, nút Tìm trên mạng, nói rõ chỉ gửi tên mặt hàng, tiêu chí không lấy bán lẻ", k.get("chua_tim"),
		{"the": True, "nut": "Tìm trên mạng", "rieng": True, "tieu_chi": True})
	t = k.get("tim") or {}
	la("bấm Tìm: gửi đúng app, hiện đang tìm, khoá nút", t.get("dang"), {"goi": ["ATL-00001"], "chu": True, "khoa": True})
	la("hỏi lại mỗi 5 giây tới khi xong (lần 1 còn đang tìm, lần 2 xong), rồi thôi hẹn", [t.get("van_dang"), t.get("hoi"), t.get("het_hen")], [True, 2, 0])
	la("chip trạng thái có đếm", t.get("chip"), ["Tất cả 3", "Chờ duyệt 2", "Đã nhận 0", "Bỏ qua 1"])
	la("chip trên từng dòng", t.get("dong"), ["cho", "cho", "bo"])
	la("vẽ lại không xoá chữ đang gõ ở ô sửa", t.get("o_sua"), "đang gõ dở")
	la("trang nguồn mở tab mới an toàn", t.get("nguon_moi"), "noopener noreferrer")
	la("lọc Chờ duyệt", k.get("loc"), "cho:1,cho:1,bo:0")
	la("Bỏ qua và Khôi phục gửi đúng dòng", k.get("bo"), ["a:0", "c:1"])
	la("trùng tên nhà cung cấp sẵn có: nối, không lập báo giá khi không có giá", k.get("noi_san"), {"ncc": "NCC-B", "uom": ""})
	la("dòng có giá: màn Tạo nhà cung cấp điền sẵn, lưu xong chọn đơn vị, gửi đúng nhà cung cấp mới", k.get("nhan_moi"),
		{"form": {"ten": "Nhap Khau Gia A", "email": "sales@a.example.vn", "dt": "028 0000 1111", "cb": "function"},
		"don_vi": ["1 Hộp", "1 Thùngbằng 12 Hộp", "Không lập báo giá, chỉ lưu nhà cung cấp"], "ncc": "NCC-A-MOI", "uom": "Thùng", "k": "a"})
	e = k.get("email") or {}
	la("soạn: chỉ hiện bản nháp, chưa gửi, có micro", e.get("soan"), {"toi": "sales@b.example.vn", "mic": True, "gui_truoc": 0})
	la("gửi: hỏi xác nhận; đã gửi trong 24 giờ thì hỏi gửi lại rồi mới gửi lại", [e.get("hoi"), e.get("lan")],
		[["Gửi email xin báo giá?", "Gửi lại?"], ["dau:sales@b.example.vn", "lai:sales@b.example.vn"]])
	dung("gửi đúng nội dung Thu mua đã sửa", "thùng 12 hộp, trước VAT" in (e.get("nd") or ""))
	la("gửi xong đóng bảng, dòng ghi đã gửi", [e.get("dong_sheet"), e.get("da_gui")], [True, True])
	la("rời sang app khác khi đang tìm: lần hỏi cũ thôi, không vẽ đè", k.get("roi"), {"hoi": 0, "dong": 0})
