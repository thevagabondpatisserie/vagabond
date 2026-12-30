"""v1269 Kịch bản quay trong brief Video: phép thuần và màn /bep chạy thật trong node (dữ liệu giả)."""
import json
import os
import subprocess

from vagabond import brief_thiet_ke as B
from vagabond import kich_ban_video as K
from vagabond.khung.kiem_thu.nen import ca, dung, la

HN = "2026-12-30"


def _kb(**x):
	return dict({"tham_khao": [{"link": "https://www.instagram.com/reel/GIA/?igsh=abc", "hoc": ["Nhạc"], "ghi": "nhịp nhanh"}],
		"nhac": {"bai": "", "doan": "0:15 tới 0:45", "cach": K.CACH_NHAC[0]}, "giong": K.GIONG[0], "quay": {"noi": "Bếp", "mon": "1 khúc cây"},
		"canh": [{"id": "a1", "hinh": "Dao cắt bánh", "goc": "Cận", "loi": "Từng lớp", "chu": "", "giay": "4"}, {"id": "a2", "hinh": "Lớp bánh lộ ra", "giay": 6}]}, **x)


def _d(**x):
	return B.chuan(dict({"loai": B.L_VIDEO, "ten": "Reel mẫu", "co": ["v916"], "han": "2027-01-02", "thoi_luong": "30", "kenh": K.KENH_TED, "kich_ban": _kb()}, **x))


@ca("v1269 link tham khảo bỏ phần theo dõi, giữ tham số cần để mở đúng video")
def _link():
	la("instagram", K.gon_link("https://www.instagram.com/reel/GIA/?igsh=abc&utm_source=x"), "https://www.instagram.com/reel/GIA/")
	la("youtube giữ v", K.gon_link("https://www.youtube.com/watch?v=GIA&si=abc&t=10"), "https://www.youtube.com/watch?v=GIA&t=10")
	la("link xấu", [K.gon_link(x) for x in ("javascript:alert(1)", "https://a b", "", None)], [""] * 4)


@ca("v1269 kịch bản được chuẩn: cắt trần, bỏ rác, không nhận phần của người quay từ form")
def _chuan():
	d = _d()
	kb = json.loads(d["kich_ban"])
	la("kênh", d["kenh"], K.KENH_TED)
	la("link gọn", kb["tham_khao"][0]["link"], "https://www.instagram.com/reel/GIA/")
	la("giây là số", [x["giay"] for x in kb["canh"]], [4, 6])
	la("loại khác không giữ kịch bản", (_d(loai=B.L_IN)["kich_ban"], _d(loai=B.L_IN)["kenh"]), ("", ""))
	la("kênh lạ bị bỏ", _d(kenh="Kênh lạ")["kenh"], "")
	for rac in (None, "", "{hỏng", "[]", [], 5, {"canh": "x", "nhac": [], "tham_khao": {}, "quay": 3}, {"canh": [None, 1, {}]}):
		la("rác %r thành trống" % (rac,), K.chuoi(rac), "")
	n = K.chuan({"canh": [{"id": "x", "hinh": "Cảnh %d" % i} for i in range(30)], "tham_khao": [{"link": "https://a.example/%d" % i} for i in range(9)] })
	la("trần cảnh, trần link", (len(n["canh"]), len(n["tham_khao"])), (K.TRAN_CANH, K.TRAN_THAM_KHAO))
	la("mã cảnh không trùng", len({x["id"] for x in n["canh"]}), K.TRAN_CANH)
	f = K.chuan(_kb(canh=[{"id": "a1", "hinh": "H", "xong": 1, "y_quay": "chen"}], canh_them=[{"id": "c1", "hinh": "chen"}]))
	dung("form không ghi được dấu đã quay, góc hay cảnh của người quay", "xong" not in f["canh"][0] and "y_quay" not in f["canh"][0] and "canh_them" not in f)


@ca("v1269 người giao lưu form cũ không làm mất dấu đã quay, góc quay và cảnh thêm")
def _ghep():
	cu = K.day_du(json.loads(_d()["kich_ban"]))
	la("ghi", [K.ghi_vao(cu, "xong", "a1", "1"), K.ghi_vao(cu, "goc", "a2", "máy sát mặt bánh"), K.ghi_vao(cu, "them", "", "Hơi nóng bay lên")], ["", "", ""])
	form = _kb()
	form["canh"][1]["hinh"], form["canh"][0]["goc"] = "Lớp bánh nhìn từ trên", "Toàn cảnh"
	form["canh"].append({"id": "a3", "hinh": "Cảnh mới"})
	m = K.day_du(K.giu_phan_quay(json.dumps(cu), form))
	la("phần giao lấy bản mới", [(x["id"], x["hinh"], x["goc"]) for x in m["canh"]], [("a1", "Dao cắt bánh", "Toàn cảnh"), ("a2", "Lớp bánh nhìn từ trên", ""), ("a3", "Cảnh mới", "")])
	la("dấu và góc còn", [(x["xong"], x["y_quay"]) for x in m["canh"]], [(1, ""), (0, "máy sát mặt bánh"), (0, "")])
	la("cảnh thêm còn", [x["hinh"] for x in m["canh_them"]], ["Hơi nóng bay lên"])
	K.ghi_vao(cu, "xong", "a2", 1)
	la("đổi hình thì phải quay lại", [x["xong"] for x in K.day_du(K.giu_phan_quay(json.dumps(cu), form))["canh"]], [1, 0, 0])
	la("xoá hết phần giao vẫn giữ cảnh thêm", [x["hinh"] for x in K.day_du(K.giu_phan_quay(json.dumps(cu), {}))["canh_them"]], ["Hơi nóng bay lên"])
	la("dấu đã quay không phải yêu cầu đổi", B.khac(dict(_d(), kich_ban=json.dumps(cu)), dict(_d(), kich_ban=K.giu_phan_quay(json.dumps(cu), _kb()))), [])
	la("đổi cảnh thì báo", B.khac(dict(_d(), kich_ban=json.dumps(cu)), dict(_d(), kich_ban=K.giu_phan_quay(json.dumps(cu), form))), ["Kịch bản quay"])
	la("brief cũ chưa có kịch bản", B.khac(dict(_d(), kich_ban=None, kenh=None), _d(kich_ban=None, kenh="")), [])


@ca("v1269 thao tác của người quay: đúng một cảnh, cảnh lạ thì báo lại, thêm và bỏ cảnh có trần")
def _ghi():
	kb = K.day_du(_kb())
	dung("cảnh lạ", "vừa được đổi" in K.ghi_vao(kb, "xong", "khong-co", 1))
	dung("góc của cảnh lạ", "vừa được đổi" in K.ghi_vao(kb, "goc", "khong-co", "x"))
	dung("việc lạ", K.ghi_vao(kb, "hinh", "a1", "x"))
	K.ghi_vao(kb, "xong", "a1", "1"); K.ghi_vao(kb, "xong", "a1", "0")
	la("bỏ dấu được", kb["canh"][0]["xong"], 0)
	dung("thêm cảnh trống", K.ghi_vao(kb, "them", "", "  "))
	for i in range(K.TRAN_CANH_THEM):
		K.ghi_vao(kb, "them", "", "Cảnh %d" % i)
	dung("quá trần", "Tối đa" in K.ghi_vao(kb, "them", "", "Thừa"))
	ma = kb["canh_them"][3]["id"]
	K.ghi_vao(kb, "them", ma, "")
	la("bỏ đúng cảnh", (len(kb["canh_them"]), ma in [x["id"] for x in kb["canh_them"]]), (K.TRAN_CANH_THEM - 1, False))
	# Codex #1311: máy B còn hiện cảnh đã bỏ, thao tác của nó không được rơi vào cảnh mới thêm sau.
	hai = K.day_du(_kb())
	K.ghi_vao(hai, "them", "", "Cảnh cũ")
	cu = hai["canh_them"][0]["id"]
	K.ghi_vao(hai, "them", cu, "")
	K.ghi_vao(hai, "them", "", "Cảnh mới")
	dung("mã cảnh đã bỏ không cấp lại", all("vừa được đổi" in K.ghi_vao(hai, v, cu, g) for v, g in (("xong_them", 1), ("them", "x"), ("them", ""))))
	la("cảnh mới còn nguyên", [(x["hinh"], x["xong"]) for x in hai["canh_them"]], [("Cảnh mới", 0)])
	dung("cảnh vừa đổi hình thì máy cũ không đánh dấu được", "vừa được đổi" in K.ghi_vao(hai, "xong", "a1", 1, "Hình cũ") and not hai["canh"][0]["xong"])
	la("đúng hình đang thấy thì đánh dấu", (K.ghi_vao(hai, "xong", "a1", 1, "Dao cắt bánh"), hai["canh"][0]["xong"]), ("", 1))
	# Codex #1311: cảnh tự thêm đã quay mà đổi sang nội dung khác thì phải quay lại, lưu y nguyên thì giữ dấu.
	moi = hai["canh_them"][0]
	K.ghi_vao(hai, "xong_them", moi["id"], 1, "Cảnh mới")
	K.ghi_vao(hai, "them", moi["id"], " Cảnh mới ")
	la("lưu y nguyên giữ dấu", (moi["hinh"], moi["xong"]), ("Cảnh mới", 1))
	K.ghi_vao(hai, "them", moi["id"], "Mở lò lấy bánh")
	la("đổi hình cảnh thêm thì bỏ dấu đã quay", (moi["hinh"], moi["xong"]), ("Mở lò lấy bánh", 0))
	la("tóm góc", K.tom_goc(K.day_du(_kb())), "")
	K.ghi_vao(kb, "goc", "a2", "từ trên")
	dung("tóm góc nói cảnh mấy", K.tom_goc(kb).startswith("Cảnh 2: từ trên; Thêm: Cảnh 0"))


@ca("v1269 thiếu nhạc, nơi quay chỉ nhắc, không chặn gửi; lời dài hơn video thì nhắc")
def _nhac():
	la("video không bắt chữ", B.thieu(_d(), HN), [])
	la("video chưa có kịch bản vẫn gửi được", B.thieu(_d(kich_ban=None, kenh=""), HN), [])
	la("loại khác vẫn cần chữ", len(B.thieu(B.chuan({"loai": B.L_MXH, "ten": "A", "co": ["post"], "han": "2027-01-02"}), HN)), 1)
	la("đủ thì không nhắc", K.nhac_them(K.day_du(_kb()), 30), [])
	la("trống thì nhắc đủ", len(K.nhac_them(K.day_du({}), 30)), 5)
	dai = K.day_du(_kb(canh=[{"hinh": "H", "loi": "một hai ba " * 20, "giay": 20}, {"hinh": "I", "loi": "một hai ba " * 20, "giay": 20}]))
	la("lời và cảnh dài hơn", K.nhac_them(dai, 30), ["Lời đọc cần khoảng 40 giây, dài hơn video 30 giây", "Các cảnh cộng lại 40 giây, dài hơn video 30 giây"])
	la("không giọng đọc thì không tính lời", K.nhac_them(dict(dai, giong=K.KHONG_GIONG), 60), [])


@ca("v1269 quyền quay, chỗ đang giữ và chữ thông báo của brief Video")
def _quyen():
	def q(user, tt, loai=B.L_VIDEO):
		return B.quyen({"trang_thai": tt, "nguoi_lam": "quay", "loai": loai}, user, user == "mkt", user == "mkt", False)["quay"]
	la("người quay ghi ở mọi bước còn ở tay mình", [q("quay", t) for t in B.TRANG_THAI], [True, True, False, True, False, False, False])
	la("Marketing, người ngoài, loại khác thì không", [q("mkt", B.TT_LAM), q("khac", B.TT_LAM), q("quay", B.TT_LAM, B.L_MXH)], [False] * 3)
	la("đang ở", [B.giu(B.TT_LAM, B.L_VIDEO), B.giu(B.TT_LAM, B.L_BAO_BI), B.giu(B.TT_DUYET, B.L_VIDEO)], ["Người quay", "Designer", "Marketing"])
	td, dong = B.tin("giao", _d())
	la("tin giao", (td, dong[0]), ("Brief quay video mới: Reel mẫu", "Pastry Monk Ted, Video dọc 9:16 1080 x 1920 px, dài 30 giây"))
	dung("tin góc quay", B.tin("goc", _d(), "Cảnh 1: x") == ("Góc quay cần xem: Reel mẫu", ["Cảnh 1: x"]))


@ca("v1269 AI soạn cảnh: chỉ gửi điều trong brief, bỏ cảnh hỏng, không giọng đọc thì không có lời")
def _ai():
	c = K.cau_hoi(_d(ten="Reel <b>mẫu"), "Video dọc")
	dung("đủ dữ kiện, không thẻ lạ", all(x in c for x in ("Pastry Monk Ted", "học: Nhạc", "nhịp nhanh", "0:15 tới 0:45", "Dao cắt bánh", "30 giây")) and "<b>" not in c)
	dung("kênh trống dùng kênh tiệm", K.KENH_VGB in K.cau_hoi(_d(kenh="")))
	tra = 'Đây: {"canh":[{"hinh":"Tay miết sô cô la","goc":"Cận","loi":"Chậm lại","chu":"","giay":3},{"hinh":"","loi":"mất hình"},{"hinh":"Giá [giá]"},5],"hoi":["Ai đọc?","",3]}'
	r = K.doc_ai(tra)
	la("một cảnh dùng được", ([x["hinh"] for x in r["canh"]], r["hoi"]), (["Tay miết sô cô la"], ["Ai đọc?"]))
	la("không giọng đọc", K.doc_ai(tra, K.KHONG_GIONG)["canh"][0]["loi"], "")
	la("trả rác", [K.doc_ai(x) for x in ("", "xin lỗi", "{hỏng}", '{"canh":5}')], [{"canh": [], "hoi": []}] * 4)
	dung("lời dặn cấm bịa câu nói", "Không gán câu nói" in K.HE and "KHÔNG xem được video" in K.HE)


@ca("v1269 màn /bep: form Quay video, AI soạn cảnh, phiếu của người quay, ghép khi hai bên cùng đổi")
def _man():
	r = subprocess.run(["node", os.path.join(os.path.dirname(__file__), "hanh_vi", "kich_ban_video_1269.js")], capture_output=True, text=True, timeout=120)
	dung("chạy được: %s" % r.stderr[-900:], r.returncode == 0)
	k = json.loads(r.stdout)
	la("có nút Quay video; Thu mua, người quay thì không", k["nut"], [True, False, False])
	la("mặc định của form", k["mac_dinh"], ["Video", "The Vagabond", ["v916"], "30", "quay@vagabond.invalid"])
	la("đổi sang loại khác thì về Designer", k["doi_loai"], ["ds@vagabond.invalid", "quay@vagabond.invalid"])
	la("tự chọn người rồi thì giữ", k["giu_nguoi"], "a@vagabond.invalid")
	la("bỏ cảnh đầu, chữ gõ dở của cảnh sau còn nguyên", k["bo_canh"], ["Cảnh hai đang gõ"])
	la("gửi đủ kịch bản, không cần Chữ bắt buộc", k["gui"], [1, "Pastry Monk Ted", ["Nhạc", "Ý tưởng"], "0:15", "Tay miết sô cô la"])
	la("AI không thay cảnh khi bấm Thôi", k["ai_thoi"], [0, 1])
	la("cảnh AI mang mã mới, chữ gõ trong lúc chờ còn", k["ai"], [True, "Bếp vừa gõ"])
	la("link trùng, link hỏng", k["link_trung"], 1)
	dung("ghép: kịch bản mình chưa đụng lấy bản mới", k["ghep_moi"] == ["Hình mới", []])
	la("ghép: cùng đổi thì giữ của mình và báo", k["ghep_chung"], ["Hình của tôi", ["Kịch bản quay"]])
	dung("phiếu quay có đủ nút", all(x in k["phieu"] for x in ("Mở video", "Đánh dấu đã quay", "Ghi góc quay", "Chép lời đọc", "Quay, dựng", "đã quay 1 trên 2", "Nộp bản 1")))
	dung("người giao thấy góc, không có nút quay", "Góc của người quay: sát mặt bánh" in k["phieu_giao"] and "data-kbvxong" not in k["phieu_giao"])
	la("tích đúng cảnh", k["tich"], {"ma": "BTK-26-12-0001", "viec": "xong", "canh": "a2", "gia_tri": "1", "thay": "Cảnh hai"})
	la("ghi góc hỏng mạng thì chữ còn", k["goc"], ["quay từ trên", ""])
	la("gửi góc", k["gui_goc"], 1)
	dung("không vẽ chữ của người khác thành HTML", k["thoat"])
	la("nháp cũ không có kịch bản vẫn mở được", k["nhap_cu"], True)
	la("độ dài", k["do_dai"], [[10, 2, False], [40, 40, True], [40, 0, True]])
