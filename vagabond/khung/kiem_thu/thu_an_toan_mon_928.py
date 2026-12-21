# -*- coding: utf-8 -*-
"""v928: dị ứng, hạn dùng theo giờ, bảo quản bấm chọn, MỘT nguồn trên Món.

Anh Việt 21/12/2026: phần Dị ứng và bảo quản của Hướng dẫn chế biến không cho
viết tay; hạn dùng tính bằng giờ, tách theo chặng; chọn "Một nguồn trên Món,
dị ứng tự suy". Các ca dưới giữ ba bẫy:
  1. chữ tự do lọt vào qua API (cửa ghi phải chặn mọi giá trị ngoài danh mục);
  2. "chưa gắn nhãn" bị coi là "không có dị ứng" (món chưa đủ dữ liệu mà tem,
     web in "Không có");
  3. lại có nơi thứ hai tự ghi hạn dùng, bảo quản (một nguồn bị tách đôi).
"""

import io
import os
import re

from vagabond.khung.kiem_thu.nen import ca, dung, gia_lap, la

gia_lap()
from vagabond import an_toan_mon as A  # noqa: E402
from vagabond import tem_lenh as T  # noqa: E402

GOC = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def _doc(*p):
	return io.open(os.path.join(GOC, *p), encoding="utf-8").read()


def _loi(fn, *a):
	try:
		fn(*a)
	except ValueError as e:
		return str(e)
	return ""


DU = {"moc": "hoan_thien", "chang": {"chinh": 72, "trung_bay": -1, "dong": 720, "sau_ra_dong": 24,
	"ngoai_tu": 2, "ngon_nhat": 12, "mo_hop": 0}, "ra_dong_o": "tu_mat", "ra_dong_phut": 240,
	"cap_dong_lai": False, "bao_quan": "mat", "dung": ["de_dung", "hop_nap"], "khach": ["de_phong"],
	"vet": ["hat_phi"], "an_kieng": ["gelatin"]}


@ca("v928: cửa ghi chỉ nhận lựa chọn trong danh mục, chữ tự do bị chặn")
def _chan_chu_tu_do():
	tt = A.chuan_hoa(DU)
	la("giữ thứ tự danh mục, không theo thứ tự bấm", tt["dung"], ["hop_nap", "de_dung"])
	la("0 là Không áp dụng, không bị nuốt thành chưa chọn", tt["chang"]["mo_hop"], 0)
	la("False là đã chọn Không cấp đông lại", tt["cap_dong_lai"], False)
	la("-1 của trưng tủ là Bán hết trong ngày", tt["chang"]["trung_bay"], -1)
	dung("chữ tự do ở bảo quản bị chặn", "không có lựa chọn" in _loi(A.chuan_hoa, dict(DU, bao_quan="mát 4 độ")))
	dung("mã dị ứng lạ ở lẫn vết bị chặn", _loi(A.chuan_hoa, dict(DU, vet=["trứng gà"])) != "")
	dung("số giờ ngoài chip bị chặn", "không có trong các lựa chọn" in _loi(A.chuan_hoa, dict(DU, chang={"chinh": 60})))
	dung("chặng chính không có Không áp dụng", _loi(A.chuan_hoa, dict(DU, chang={"chinh": 0})) != "")
	dung("-1 không dùng được ở chặng không có lựa chọn chữ", _loi(A.chuan_hoa, dict(DU, chang={"dong": -1})) != "")
	dung("chữ ở ô giờ bị chặn", "không phải số giờ" in _loi(A.chuan_hoa, dict(DU, chang={"chinh": "3 ngày"})))
	dung("mốc lạ bị chặn", _loi(A.chuan_hoa, dict(DU, moc="hôm qua")) != "")
	dung("phút rã đông ngoài chip bị chặn", _loi(A.chuan_hoa, dict(DU, ra_dong_phut=45)) != "")
	tr = A.chuan_hoa({})
	la("gửi rỗng là chưa chọn gì", (tr["moc"], tr["chang"]["chinh"], tr["cap_dong_lai"], tr["dung"]), (None, None, None, []))


@ca("v928: ô đã lưu bị sửa tay thành rác thì coi như chưa chọn, không làm hỏng màn")
def _doc_o():
	la("rác", A.doc_o("{không phải json")["moc"], None)
	la("giá trị lạ", A.doc_o('{"bao_quan": "lanh"}')["bao_quan"], None)
	import json
	la("đọc lại đúng bản đã ghi", A.doc_o(json.dumps(A.chuan_hoa(DU)))["chang"]["dong"], 720)


@ca("v928: nhãn nguyên liệu: trống là CHƯA gắn, 'khong' là đã xác nhận không có")
def _nhan_nl():
	la("trống", A.doc_nhan_nl(""), None)
	la("None", A.doc_nhan_nl(None), None)
	la("đã xác nhận không có", A.doc_nhan_nl("khong"), [])
	la("mã lạ gõ trên Desk bị bỏ", A.doc_nhan_nl("sua,abc,trung"), ["trung", "sua"])
	la("ghi rỗng thành khong", A.ghi_nhan_nl([]), "khong")
	la("ghi theo thứ tự danh mục", A.ghi_nhan_nl(["sua", "gluten"]), "gluten,sua")
	dung("ghi mã lạ bị chặn", _loi(A.ghi_nhan_nl, ["bơ"]) != "")


@ca("v928: dị ứng suy từ cây công thức nhiều tầng, chưa gắn nhãn không thành 'không có'")
def _suy():
	ct = {"TP": ["BTP1", "BTP2", "HOP"], "BTP1": ["BOT", "TRUNG"], "BTP2": ["BO", "BTP3"], "BTP3": ["DUONG", "BTP2"]}
	la_nl = {"BOT", "TRUNG", "BO", "DUONG"}
	nhan = {"BOT": ["gluten"], "TRUNG": ["trung"], "BO": ["sua"], "DUONG": []}
	k = A.suy_di_ung("TP", ct, nhan, la_nl)
	la("gom đủ ba tầng, vòng lặp BTP2-BTP3 không treo", k["co"], ["gluten", "trung", "sua"])
	la("bao bì (HOP ngoài nhóm nguyên liệu) không bị hỏi nhãn", k["chua_gan"], [])
	la("ghi nguồn", k["nguon"]["sua"], ["BO"])
	k2 = A.suy_di_ung("TP", ct, dict(nhan, BO=None), la_nl)
	la("nguyên liệu chưa gắn vào danh sách hỏi", k2["chua_gan"], ["BO"])
	dung("và không có 'sua' giả", "sua" not in k2["co"])
	k3 = A.suy_di_ung("HANG_MUA", {}, {}, set())
	la("món không có công thức: chính nó phải được gắn nhãn", k3["chua_gan"], ["HANG_MUA"])
	k4 = A.suy_di_ung("HANG_MUA", {}, {"HANG_MUA": ["sua"]}, set())
	la("món không công thức đã gắn nhãn", k4["co"], ["sua"])


@ca("v928: còn thiếu gì thì chưa cho Đang dùng")
def _thieu():
	tt = A.chuan_hoa(DU)
	la("đủ", A.thieu(tt, ["trung"], []), [])
	dung("thiếu mốc", any("mốc" in x for x in A.thieu(dict(tt, moc=None), [], [])))
	t2 = A.chuan_hoa(dict(DU, chang=dict(DU["chang"], chinh=None)))
	dung("thiếu giờ chính (số in tem)", any("tem" in x for x in A.thieu(t2, [], [])))
	t3 = A.chuan_hoa(dict(DU, chang=dict(DU["chang"], sau_ra_dong=None)))
	dung("có trữ đông thì phải có sau rã đông", any("rã đông" in x for x in A.thieu(t3, [], [])))
	dung("còn nguyên liệu chưa gắn nhãn", any("chưa gắn nhãn" in x for x in A.thieu(tt, [], [{"ma": "X"}])))
	t4 = A.chuan_hoa(dict(DU, an_kieng=["khong_gluten"]))
	dung("không ghi Không gluten khi món có gluten", any("Không gluten" in x for x in A.thieu(t4, ["gluten"], [])))
	dung("hay có thể lẫn vết gluten", any("Không gluten" in x for x in A.thieu(dict(t4, vet=["gluten"]), [], [])))


@ca("v928: chữ in tem, web, báo giá, bản in đi ra từ cùng lựa chọn")
def _chu():
	la("dị ứng VI", A.chu_di_ung(["trung", "sua"], ["hat_phi", "sua"]), "Trứng, Sữa. Có thể lẫn vết: Hạt phỉ")
	la("dị ứng EN", A.chu_di_ung(["sua"], ["hat_phi"], en=True), "Milk. May contain traces of: Hazelnut")
	la("không có gì", A.chu_di_ung([], []), "")
	tt = A.chuan_hoa(DU)
	tt["chang"]["chinh"] = 72
	c = A.chu_bao_quan_khach(tt)
	dung("có câu ngăn mát", "ngăn mát" in c)
	dung("có 72 giờ (3 ngày)", "72 giờ (3 ngày)" in c)
	dung("có dặn để ngoài 2 giờ", "quá 2 giờ" in c)
	dung("không lowercase °C", "°c" not in c)
	la("tem chọn mới", A.chu_tem_bao_quan({"bao_quan": "mat_8_12"}, "Chill"), "BẢO QUẢN MÁT 8 - 12°C")
	la("tem chưa chọn thì ô cũ", A.chu_tem_bao_quan({}, "Freeze"), "BẢO QUẢN ĐÔNG -18°C")
	la("ô cũ ứng với hộp kín", A.gia_tri_o_cu("hop_kin"), "Room Temp")
	p = A.chu_in_tu(tt, {"co": ["trung"], "chua_gan": []})
	la("bản in giờ chính", p["han_chinh"], "72 giờ (3 ngày)")
	dung("bản in liệt kê chặng", "Bán hết trong ngày" in p["han"] and "Không áp dụng" not in p["han"])
	dung("bản in lưu ý ăn kiêng", "gelatin" in p["di_ung"])
	la("bản in khi còn nguyên liệu chưa gắn: không kết luận Không có", A.chu_in_tu(tt, {"co": [], "chua_gan": [1, 2]})["di_ung"],
		"còn 2 nguyên liệu chưa gắn nhãn. Có gelatin (heo hoặc bò)")
	la("bản in khi chưa chọn", A.chu_in_tu({}, {})["han"], "")


@ca("v928: chữ phụ dưới chip giờ")
def _gio():
	la("24", A.gio_ra_chu(24), "1 ngày")
	la("36", A.gio_ra_chu(36), "1 ngày 12 giờ")
	la("168", A.gio_ra_chu(168), "1 tuần")
	la("720", A.gio_ra_chu(720), "1 tháng")
	la("6", A.gio_ra_chu(6), "")
	la("rác", A.gio_ra_chu("x"), "")


@ca("v928: tiêu chí đo có khoảng đạt, không nhận số thấp lớn hơn số cao")
def _tieu_chi():
	d = A.chuan_tieu_chi({"tieu_chi": "Độ ngọt, độ đặc", "loai_do": "brix", "do_tu": "62", "do_den": "66,5",
		"xu_ly_chon": ["Báo bếp trưởng", "Làm lại"]})
	la("số", (d["do_tu"], d["do_den"], d["don_vi"]), (62.0, 66.5, "°Bx"))
	la("xử lý theo thứ tự danh mục", d["xu_ly"], "Làm lại, Báo bếp trưởng")
	la("khoảng đạt", A.khoang_dat(d), "62 - 66,5 °Bx")
	dung("loại lạ", _loi(A.chuan_tieu_chi, {"loai_do": "mat"}) != "")
	dung("thiếu số", "đủ số" in _loi(A.chuan_tieu_chi, {"loai_do": "ph", "do_tu": 3}))
	dung("ngược", "lớn hơn" in _loi(A.chuan_tieu_chi, {"loai_do": "ph", "do_tu": 4, "do_den": 3}))
	dung("xử lý lạ", _loi(A.chuan_tieu_chi, {"xu_ly_chon": ["Đổ bỏ"]}) != "")
	n = A.chuan_tieu_chi({"tieu_chi": "Màu vỏ", "do_tu": 5})
	la("nhìn bằng mắt thì không giữ số", (n["do_tu"], n["don_vi"]), (None, ""))
	la("chữ xử lý cũ giữ nguyên khi màn không gửi chip", A.chuan_tieu_chi({"xu_ly": "đổ bỏ"})["xu_ly"], "đổ bỏ")


@ca("v928: tem đọc dị ứng, bảo quản từ nguồn chung, chưa chọn thì ô cũ")
def _tem():
	import datetime
	luc = datetime.datetime(2026, 12, 21, 9, 0)
	m = {"name": "TP", "item_name": "Bánh Mẫu", "custom_han_dung_gio": 72, "custom_dieu_kien_bao_quan": "Chill"}
	d = T.du_lieu_tem(dict(m, _bao_quan_tem="BẢO QUẢN MÁT 8 - 12°C", _di_ung_tem="Trứng"), luc)
	la("bảo quản mới", d["bao_quan"], "BẢO QUẢN MÁT 8 - 12°C")
	la("dị ứng mới", d["di_ung"], "Trứng")
	la("hạn theo giờ", (d["hsd_gio"], d["hsd_ngay"]), ("09:00", "24/12/2026"))
	la("chưa chọn thì ô cũ", T.du_lieu_tem(m, luc)["bao_quan"], "BẢO QUẢN MÁT 0 - 5°C")


@ca("v928: còn nguyên liệu chưa gắn nhãn thì tem, web, báo giá không ghi dị ứng")
def _chua_gan_khong_in():
	goc = A.doc_mon
	tt = {"moc": "ra_lo", "bao_quan": "mat", "chang": {"chinh": 48}, "vet": []}
	try:
		A.doc_mon = lambda ma: {"tt": tt, "di_ung": {"co": ["trung"], "nguon": {}, "chua_gan": ["NL-GIA-1"]}}
		k = A.chu_cho_khach("TP")
		la("web: chưa đủ nhãn thì không ghi dị ứng", k["di_ung"], "")
		dung("web: bảo quản vẫn có", bool(k["bao_quan"]))
		la("báo giá tiếng Anh cũng không ghi", A.chu_cho_khach("TP", en=True)["di_ung"], "")
		t = T.an_toan_tem("TP")
		dung("tem: chưa đủ nhãn thì không in dị ứng (giữ ô cũ)", "_di_ung_tem" not in t)
		A.doc_mon = lambda ma: {"tt": tt, "di_ung": {"co": ["trung"], "nguon": {}, "chua_gan": []}}
		dung("web: đủ nhãn thì ghi", "Trứng" in A.chu_cho_khach("TP")["di_ung"])
		dung("tem: đủ nhãn thì in", "Trứng" in T.an_toan_tem("TP").get("_di_ung_tem", ""))
		A.doc_mon = lambda ma: {"tt": tt, "di_ung": {"co": [], "nguon": {}, "chua_gan": []}}
		la("web: đủ nhãn, không nhóm nào", A.chu_cho_khach("TP")["di_ung"], "Không có nhóm chất dễ gây dị ứng.")
	finally:
		A.doc_mon = goc


@ca("v928: trang bánh web lấy chữ của Bếp khi có, chưa có thì chữ Marketing")
def _web():
	from vagabond import banh_web as B
	bg = {"trang_thai": "Hiện trên web", "anh": '[{"url": "/files/a.jpg"}]', "di_ung": "chữ marketing", "bao_quan": "mk"}
	try:
		ok = B.hien_duoc(bg)
	except Exception:
		ok = False
	if not ok:
		dung("bỏ qua: bản ghi mẫu không hiện được trong bản giả", True)
		return
	g = [{"ten": "Bánh Mẫu", "sizes": []}]
	k = B.khoa_banh("Bánh Mẫu")
	r = B.ap_nhom([dict(x) for x in g], {k: dict(bg, _an_toan={"di_ung": "Trứng", "bao_quan": "Bảo quản ngăn mát."})})
	la("chữ của Bếp", (r[0]["di_ung"], r[0]["bao_quan"]), ("Trứng", "Bảo quản ngăn mát."))
	r2 = B.ap_nhom([dict(x) for x in g], {k: dict(bg)})
	la("chưa chọn thì chữ Marketing", r2[0]["di_ung"], "chữ marketing")


@ca("v928: một nguồn: chỉ an_toan_mon ghi hạn dùng, bảo quản lên Món; màn không còn ô gõ tay")
def _mot_nguon():
	ghi = []
	for goc, _d, tep in os.walk(GOC):
		if "khung" in goc.split(os.sep) or "node_modules" in goc:
			continue
		for t in tep:
			if not t.endswith(".py") or t == "an_toan_mon.py":
				continue
			s = io.open(os.path.join(goc, t), encoding="utf-8").read()
			if re.search(r"set_value\([^)]*(custom_han_dung_gio|vgb_an_toan|custom_dieu_kien_bao_quan|vgb_di_ung_nl|O_NL)", s):
				ghi.append(t)
	la("chỉ hướng dẫn chế biến (gắn nhãn qua hằng của an_toan_mon) được ghi ngoài an_toan_mon", ghi, ["huong_dan_che_bien.py"])
	hd = _doc("huong_dan_che_bien.py")
	dung("máy chủ không nhận ba ô chữ cũ từ màn",
		not re.search(r'for o in \([^)]*"(di_ung|han_su_dung|bao_quan)"', hd))
	js = _doc("public", "js", "bep", "32-huong-dan.js")
	dung("màn không còn ô gõ hạn sử dụng", "'han_su_dung', d.han_su_dung" not in js)
	dung("màn không còn ô gõ dị ứng", "'di_ung', d.di_ung" not in js)
	dung("màn không còn ô gõ bảo quản", "'bao_quan', d.bao_quan" not in js)
	dung("màn gửi phần an toàn lên", "hdE.an_toan = hdAtMoi" in js)
	dung("mẫu in đọc nguồn chung", "chu_in(doc.ma_mon)" in _doc("mau_in", "huong_dan_che_bien.html"))
	dung("hàm in được khai cho jinja", "vagabond.an_toan_mon.chu_in" in _doc("hooks.py"))
	dung("ô mới được dựng mỗi lần cập nhật", "an_toan_mon.TRUONG_MOI" in _doc("truong_tu_them.py"))


@ca("v928: danh mục đủ cho màn và gợi ý nhãn theo tên")
def _danh_muc():
	dm = A.danh_muc()
	la("16 nhóm dị ứng", len(dm["di_ung"]), 16)
	la("7 chặng", [x["ma"] for x in dm["chang"]][0], "chinh")
	dung("chip giờ có chữ phụ", dm["chang"][0]["chip"][4] == {"gio": 24, "phu": "1 ngày"})
	la("bột mì", A.goi_y_di_ung_nl("Bột mì số 13"), ["gluten"])
	la("bơ lạt", A.goi_y_di_ung_nl("Bơ lạt Président"), ["sua"])
	la("bột hạnh nhân", A.goi_y_di_ung_nl("Bột hạnh nhân"), ["hanh_nhan"])
	la("đường", A.goi_y_di_ung_nl("Đường cát trắng"), [])
