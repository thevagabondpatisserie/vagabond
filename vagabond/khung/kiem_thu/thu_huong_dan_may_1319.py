# -*- coding: utf-8 -*-
"""v1319: hướng dẫn máy dạng bài có hình từng bước; người nhận xem trước khi bấm Nhận tài sản.

Phần THUẦN của huong_dan_may và màn thật trong app_bep.js với máy chủ giả. Dữ liệu giả.
"""
import json
import os
import subprocess
import sys

from vagabond.khung.kiem_thu.nen import ca, dung, la, gia_lap

gia_lap()

from vagabond import huong_dan_may as hd  # noqa: E402

O = os.path.dirname(os.path.abspath(__file__))
CAN = {"name": "TB-GIA-1", "hang": "VIBRA", "model": "ALC-30", "ten_may": "Cân đếm giả"}
_NHO = {}


def _js():
	if not _NHO:
		r = subprocess.run(["node", os.path.join(O, "hanh_vi", "tai_san_889.js"), "huong_dan"], capture_output=True, text=True, timeout=120)
		dung("node chạy được: " + (r.stderr or r.stdout or "")[-400:], r.returncode == 0)
		_NHO.update(json.loads(r.stdout)["huong_dan"])
	return _NHO


@ca("v1319 hướng dẫn: đúng model thì có ba bài soạn sẵn, bước nào cũng có hình; model khác chỉ có bài vệ sinh theo loại máy")
def _bai():
	r = hd.bai_san(CAN, ("Lau.",))
	la("chia theo việc", [x["ten"] for x in r], ["Đếm hàng", "Kiểm cân đầu ca", "Lau cân cuối ca"])
	la("bài soạn sẵn tự qua được cửa lưu", hd.loi_bai(r), [])
	la("bước thiếu hình", [b["ten"] for x in r for b in x["buoc"] if b["hinh"] not in _js()["hinh"]], [])
	la("tên hình máy chủ và màn khớp nhau", sorted(hd.HINH), sorted(_js()["hinh"]))
	la("bài nào cũng có Khi nào, Cần có, Đạt khi, Nếu gặp", [x["ten"] for x in r if not (x["khi"] and x["can"] and x["dat"] and x["loi"])], [])
	dung("không ghi cứng sức cân: cùng dòng ALC có nhiều cỡ", "30 kg" not in json.dumps(r, ensure_ascii=False))
	la("tên máy ghi đủ cũng nhận ra", len(hd.bai_san({"ten_may": "Cân đếm Vibra ALC 30 kg"})), 3)
	k = hd.bai_san({"hang": "HÃNG GIẢ", "model": "ALC-30"}, ("Lau.", "Che."))
	la("hãng khác", [(x["k"], [b["ten"] for b in x["buoc"]]) for x in k], [("ve_sinh", ["Lau", "Che"])])
	la("bước cho phiếu Đã vệ sinh", hd.buoc_ve_sinh_cua(k), ["Lau.", "Che."])
	la("không có gì thì rỗng", (hd.bai_san({}), hd.buoc_ve_sinh_cua([])), ([], []))


@ca("v1319 tủ đông, tủ mát: hãng nào cũng có bốn bài theo nhịp làm, đủ hình, có cảnh báo của hãng; Kho sửa thì bài Kho thắng")
def _tu():
	for loai, muc, sai in (("Tủ đông", "-18 độ", "2 tới 4 độ"), ("Tủ mát", "2 tới 4 độ", "-18 độ")):
		r = hd.bai_san({"loai": loai, "hang": "HÃNG GIẢ"}, ("Lau.",))
		chu = json.dumps(r, ensure_ascii=False)
		la(loai, [x["k"] for x in r], ["hang_ngay", "moi_tuan", "luoi_loc", "ve_sinh"])
		la(loai + " qua được cửa lưu", hd.loi_bai(r), [])
		la(loai + " bước thiếu hình", [b["ten"] for x in r for b in x["buoc"] if b["hinh"] not in _js()["hinh"]], [])
		la(loai + " đúng mức lạnh của loại mình", (muc in chu, sai in chu), (True, False))
		for x in r[2:]:
			ten = [b["ten"] for b in x["buoc"]]
			dung(x["ten"] + ": ngắt điện trước khi đụng khoang máy", ten.index("Tắt tủ, rút điện") < min(i for i, t in enumerate(ten) if "lưới" in t.lower() or "dàn nóng" in t))
		dung("cảnh báo của hãng", all(c in chu for c in ("trên 40 độ", "thiếu lưới", "Không xịt nước vào khoang máy", "cH")))
		la("đá bám chỉ ở tủ đông", "Để đá bám tự tan" in chu, loai == "Tủ đông")
	la("tủ trưng bày vẫn dùng bước theo loại", len(hd.bai_san({"loai": "Tủ trưng bày bánh"}, ("Lau.",))), 1)
	la("hai lần gọi không dùng chung danh sách", hd.bai_san({"loai": "Tủ mát"}) is hd.bai_san({"loai": "Tủ mát"}), False)


@ca("v1319 an toàn: mùi khét, khói là ngừng hẳn, không bảo chạy thử lại; không ghi cứng thời gian chưa có nguồn; bài máy soạn ghi rõ chưa đối chiếu")
def _an_toan():
	for may in [dict(CAN)] + [{"loai": l} for l in hd.BAI_LOAI]:
		r, ten = hd.bai_san(may, ("Lau.",)), may.get("loai") or "cân"
		khet = [d for x in r for d in x["loi"] if "khét" in d["gap"].lower() or "khói" in d["gap"].lower()]
		dung(ten + ": có dòng mùi khét, khói", khet)
		for d in khet:
			dung(ten + ": ngừng, báo hỏng, không chạy lại khi chưa kiểm: " + d["lam"], all(c in d["lam"] for c in ("an toàn", "ngắt", "Báo hỏng", "Không", "lại khi thợ chưa kiểm")) and "bớt" not in d["lam"] and "ì" not in d["gap"].split())
		la(ten + ": bài nào cũng là bản chưa đối chiếu", [x["nhap"] for x in r], [1] * len(r))
		chu = json.dumps(r, ensure_ascii=False)
		la(ten + ": thời gian, liều chưa có nguồn", [c for c in ("10 phút", "một phút", "100 ml") if c in chu], [])
	for loai in hd.BAI_LOAI:
		r = hd.bai_san({"loai": loai})
		phieu, bai = hd.buoc_ve_sinh_cua(r), next(x for x in r if x["k"] == hd.VE_SINH)
		la(loai + ": phiếu Đã vệ sinh mất lời cẩn thận", [b["ten"] for b, p in zip(bai["buoc"], phieu) if b["can_than"] and "Cẩn thận: " + b["can_than"] not in p], [])
	la("phiếu Đã vệ sinh trên màn: có lời cẩn thận; có dấu chưa đối chiếu, đối chiếu rồi thì không", _js()["phieu"], [[True, True], [True, False]])
	la("Kho xác nhận rồi thì giữ, bài tự thêm không bị gắn", [x["nhap"] for x in hd.chuan_bai([{"ten": "A", "nhap": 0, "buoc": [{"ten": "a"}]}, {"ten": "B", "buoc": [{"ten": "b"}]}, {"ten": "C", "nhap": 1, "buoc": [{"ten": "c"}]}])], [0, 0, 1])
	la("màn: danh sách, từng bước, cả bài, bài đã đối chiếu, ô tích, lưu, tài khoản web", _js()["chua"], [True, True, True, False, False, 0, True])


@ca("v1319 lò nướng, máy trộn, máy cán: đủ bài có hình, ngắt điện trước khi lau; máy khai theo tên cũng nhận ra; máy khác không nhận nhầm")
def _bep():
	bon = {"Lò đối lưu": "Tắt lò", "Lò tầng": "Tắt lò", "Máy trộn bột": "Tắt máy", "Máy cán bột": "Tắt máy"}
	for loai, tat in bon.items():
		r = hd.bai_san({"loai": loai, "hang": "HÃNG GIẢ"}, ("Lau.",))
		la(loai + " số bài", (len(r), r[1]["k"], r[2]["k"]), (3, "cuoi_ca", "ve_sinh"))
		la(loai + " qua được cửa lưu", hd.loi_bai(r), [])
		la(loai + " bước thiếu hình", [b["ten"] for x in r for b in x["buoc"] if b["hinh"] not in _js()["hinh"]], [])
		for x in r[1:]:
			dung(loai + ", " + x["ten"] + ": bước đầu là tắt và ngắt điện", x["buoc"][0]["ten"].startswith(tat) and "điện" in x["buoc"][0]["ten"])
	def bai(loai, ten):
		return [x["ten"] for x in hd.bai_san({"loai": loai, "ten_may": ten}, ("Lau.",), ("Tủ ủ bột", "Lò vi sóng"))]
	for ten, loai in (("Lò Nướng Sàn", "Lò tầng"), ("Lò Nướng  Đối Lưu", "Lò đối lưu"), ("Lò Nướng Xoay", "Lò đối lưu"), ("Máy Trộn Bột", "Máy trộn bột"), ("Cối Đánh Trứng", "Máy trộn bột"), ("Máy Cán Bột", "Máy cán bột")):
		la(ten, bai("Khác", ten), [x["ten"] for x in hd.bai_san({"loai": loai})])
	la("loại tự gõ", len(bai("Lò nướng sàn 2 tầng", "Lò số 1")), 3)
	la("loại có sẵn khác thì theo loại", bai("Tủ ủ bột", "Tủ ủ cạnh máy trộn bột"), ["Vệ sinh máy"])
	la("máy khác", (bai("Khác", "Máy đánh trứng cầm tay"), bai("Khác", "Máy cán cắt mì")), (["Vệ sinh máy"], ["Vệ sinh máy"]))


@ca("v1319 chất tẩy rửa: mọi bài ghi Nước tẩy rửa trung tính kèm mã; hoá chất mạnh chỉ xuất hiện trong câu cấm")
def _chat():
	for loai, ds in hd.BAI_LOAI.items():
		co = 0
		for x in ds:
			chu = json.dumps([x["can"], [(b["ten"], b["mo_ta"]) for b in x["buoc"]], x["dat"]], ensure_ascii=False).lower()
			la(loai + ", " + x["ten"] + ": không bảo dùng", [c for c in ("nước rửa chén", "javel", "bồn cầu", "cồn", "dầu mỡ") if c in chu], [])
			co += "Nước tẩy rửa trung tính (CCDC00257)" in x["can"]
		dung(loai + " có ghi mã", co >= 2)


@ca("v1319 hướng dẫn: cùng hãng và model là một khoá, thiếu model thì riêng từng máy; bản đổi khi nội dung đổi; chữ hỏng thì về rỗng")
def _khoa():
	la("không phân biệt hoa thường, khoảng trắng", hd.khoa_cua(CAN), hd.khoa_cua({"name": "TB-GIA-2", "hang": " Vibra ", "model": "alc-30"}))
	dung("thiếu model thì hai máy không chung bài", hd.khoa_cua({"name": "A", "hang": "X"}) != hd.khoa_cua({"name": "B", "hang": "X"}))
	dung("đổi tủ mát thành tủ đông thì khác khoá, có hay không có model", all(hd.khoa_cua(dict(m, loai="Tủ mát")) != hd.khoa_cua(dict(m, loai="Tủ đông")) for m in (CAN, {"name": "A"})))
	la("mã bản ghi theo khoá", (hd.ma_cua("a|b|c") == hd.ma_cua("a|b|c"), hd.ma_cua("a|b|c") != hd.ma_cua("a|b|d")), (True, True))
	a = hd.bai_san(CAN)
	b = json.loads(json.dumps(a))
	la("đọc lại cùng bản", hd.ban_cua(hd.doc_bai(json.dumps(b)), "k"), hd.ban_cua(a, "k"))
	b[0]["buoc"][0]["dau"][0]["chu"] = "Khác"
	dung("đổi một chữ thì khác bản", hd.ban_cua(b, "k") != hd.ban_cua(a, "k"))
	dung("cùng bài mà khác model thì khác bản", hd.ban_cua(a, "x|m1|l") != hd.ban_cua(a, "x|m2|l"))
	la("chữ hỏng", (hd.doc_bai("{hỏng"), hd.doc_bai(None), hd.doc_bai('{"a":1}')), ([], [], []))


@ca("v1319 hướng dẫn: thêm bài, bỏ bài đầu rồi thêm nữa vẫn cấp mã mới, bài cũ giữ mã")
def _ma_bai():
	moi, bai = {"k": "", "ten": "Bài thêm", "buoc": [{"ten": "Lau"}]}, hd.bai_san(CAN)
	for lan in range(8):
		cu = [x["k"] for x in bai]
		# Đứng yên trong vòng lặp thì ca chết theo hạn giờ của khung, nên kiểm bằng tiến trình riêng.
		r = subprocess.run([sys.executable, "-B", "-c", "import json,sys\nfrom vagabond import huong_dan_may as h\nprint(json.dumps(h.chuan_bai(json.loads(sys.argv[1]))))",
			json.dumps(bai + [moi])], capture_output=True, text=True, timeout=20, cwd=os.path.abspath(os.path.join(O, "..", "..", "..")))
		bai = json.loads(r.stdout)
		la("lần %d: bài cũ giữ mã" % lan, [x["k"] for x in bai[:-1]], cu)
		la("lần %d: mã không trùng" % lan, len({x["k"] for x in bai}), len(bai))
		bai = bai[1:]
	la("bài mới đứng trước không lấy mã của bài sau", [x["k"] for x in hd.chuan_bai([moi, dict(moi, k="bai_1")])], ["bai_2", "bai_1"])
	la("mã trùng gửi lên", len({x["k"] for x in hd.chuan_bai([dict(moi, k="a"), dict(moi, k="a"), moi, dict(moi, k="bai_1")])}), 4)


@ca("v1319 hướng dẫn: dài quá, nhiều quá, thiếu tên thì báo đúng chỗ, không tự cắt chữ người dùng gõ")
def _loi():
	def bai(**k):
		return dict({"ten": "Bài giả", "buoc": [{"ten": "Lau"}]}, **k)
	la("đúng thì không lỗi", hd.loi_bai([bai()]), [])
	la("vừa đủ trần vẫn qua", hd.loi_bai([bai(buoc=[{"ten": "a" * 80, "mo_ta": "b" * 300}] * hd.TOI_DA["buoc"])]), [])
	for ten, x, chu in (("cách làm dài", bai(buoc=[{"ten": "Lau", "mo_ta": "b" * 301}]), "bước 1, cách làm dài quá 300"),
			("nhiều bước", bai(buoc=[{"ten": "a"}] * (hd.TOI_DA["buoc"] + 1)), "tách thành hai bài"),
			("nhiều số trên hình", bai(buoc=[{"ten": "a", "dau": [{"chu": "x"}] * 5}]), "tối đa 4 số"),
			("thiếu tên bài", bai(ten=" "), "chưa có tên"), ("không bước", bai(buoc=[{}]), "chưa có bước nào"),
			("lỗi thiếu cách làm", bai(loi=[{"gap": "Kêu", "lam": ""}]), "dấu hai chấm")):
		dung(ten + ": " + str(hd.loi_bai([x])), any(chu in c for c in hd.loi_bai([x])))
	la("không phải danh sách", len(hd.loi_bai({"a": 1})), 1)


@ca("v1319 màn: Nhận tài sản xem được bài có hình, vuốt ngang từng bước hoặc cuộn dọc, quay lại không mất dấu tích; máy không có bài thì như cũ")
def _man():
	k = _js()
	la("ba bước", k["buoc"], ["Bước 1 · Kiểm đủ món", "Bước 2 · Xem cách dùng, vệ sinh", "Bước 3 · Cam kết khi nhận"])
	la("chữ được thoát", k["thoat"], [True, False])
	la("câu cam kết giữ như cũ", k["tich"], True)
	la("cả bài thiếu gì", k["ca_bai"], [])
	la("hình nét, ảnh thật, ảnh lúc bẩn, dấu số; người nhận không có nút chụp", k["anh"], [True, True, True, True, False])
	la("vuốt ngang: bấm tới, lùi, tới trang kiểm lại, không vẽ lại màn, vuốt tay về bước 2", k["ngang"],
		[True, "Bước 1 trên 2", "Bước tiếp", "Bước 2 trên 2", "Kiểm lại", "Bước 1 trên 2", "Kiểm lại", "Xong", True, "Bước 2 trên 2"])
	la("tới trang kiểm lại mới ghi Đã xem", k["xem_do"], [0, 1])
	la("về danh sách: đã xem 1 trên 2, dấu tích còn", k["ve"], [True, 1])
	la("nhớ cách xem", k["nho"], True)
	la("không có hướng dẫn", k["khong"], [["Bước 1 · Kiểm đủ món", "Bước 2 · Cam kết khi nhận"], False])
	la("tài khoản web mở lại được biên bản và bài", k["web"], ["bb", 0, 1, True])


@ca("v1319 màn Kho: chụp ảnh thật ngay lúc xem; sửa bài đổi thứ tự, đánh số trên ảnh, thêm bước, bỏ bài; gửi kèm bản đang xem")
def _kho():
	k = _js()
	la("chi tiết máy; người không có quyền sửa không thấy nút chụp", k["may"], [True, True, False, False])
	la("chụp lưu luôn, chữ của số cũ dồn vào cách làm", k["chup"], ["TB-00004", "B1", 2, "/files/tem-gia.jpg", "Chờ số. Màn hình", [], True, "B2"])
	la("chụp lại ảnh thật không mất chữ của số", k["chup_lai"], [["/files/moi.jpg", 3, []], ["/files/moi.jpg", 296, ["chữ dài"]]])
	la("chọn bài", k["chon"], [0, 1, -1])
	la("sửa", k["sua"], ["B1", "Đếm hàng", ["Lau khe", "Bật máy", "Cất máy"], [{"x": 60, "y": 70, "chu": "Góc mới"}, {"x": 25, "y": 30, "chu": "Chỗ hai"}],
		["Một", "Hai"], [{"gap": "Kêu bíp", "lam": "tháo bớt: nhẹ tay"}], 2])
	la("bỏ bài", k["bo_bai"], ["dem"])
	la("nháp khôi phục", k["nhap"], True)
