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
	# Anh Việt 21/12 (sau bản chip đầu): có ô Khác, số giờ tự gõ được nhận trong 1 tới 8760.
	la("số giờ Khác (ngoài chip) được nhận", A.chuan_hoa(dict(DU, chang={"chinh": 60}))["chang"]["chinh"], 60)
	dung("số giờ quá một năm bị chặn", "nằm ngoài" in _loi(A.chuan_hoa, dict(DU, chang={"chinh": 9000})))
	dung("số giờ âm bị chặn", "nằm ngoài" in _loi(A.chuan_hoa, dict(DU, chang={"dong": -5})))
	dung("chặng chính không có Không áp dụng", _loi(A.chuan_hoa, dict(DU, chang={"chinh": 0})) != "")
	dung("-1 không dùng được ở chặng không có lựa chọn chữ", _loi(A.chuan_hoa, dict(DU, chang={"dong": -1})) != "")
	dung("chữ ở ô giờ bị chặn", "không phải số giờ" in _loi(A.chuan_hoa, dict(DU, chang={"chinh": "3 ngày"})))
	dung("mốc lạ bị chặn", _loi(A.chuan_hoa, dict(DU, moc="hôm qua")) != "")
	la("phút rã đông Khác được nhận", A.chuan_hoa(dict(DU, ra_dong_phut=45))["ra_dong_phut"], 45)
	dung("phút rã đông quá 2 ngày bị chặn", _loi(A.chuan_hoa, dict(DU, ra_dong_phut=3000)) != "")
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
	la("tem chọn mới", A.chu_tem_bao_quan({"bao_quan": "mat_8_12"}, "Chill"), "BẢO QUẢN TỦ MÁT 8 - 12°C")
	la("tem chưa chọn thì ô cũ", A.chu_tem_bao_quan({}, "Freeze"), "BẢO QUẢN TỦ ĐÔNG -18°C")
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
	d = T.du_lieu_tem(dict(m, _bao_quan_tem="BẢO QUẢN TỦ MÁT 8 - 12°C", _di_ung_tem="Trứng"), luc)
	la("bảo quản mới", d["bao_quan"], "BẢO QUẢN TỦ MÁT 8 - 12°C")
	la("dị ứng mới", d["di_ung"], "Trứng")
	la("hạn theo giờ", (d["hsd_gio"], d["hsd_ngay"]), ("09:00", "24/12/2026"))
	la("chưa chọn thì ô cũ", T.du_lieu_tem(m, luc)["bao_quan"], "BẢO QUẢN TỦ MÁT 2 - 4°C")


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


@ca("v928 Codex #904: hạn cho khách tính từ mốc sản xuất Bếp chọn, không từ lúc nhận")
def _han_khach_theo_moc():
	tt = A.chuan_hoa(DU)
	tt["chang"]["chinh"] = 24
	c = A.chu_bao_quan_khach(tt)
	dung("không nói kể từ lúc nhận", "lúc nhận" not in c)
	moc = dict(A.MOC_HAN)[tt["moc"]].lower()
	dung("nói đúng mốc đã chọn (%s)" % moc, ("tính từ lúc " + moc) in c)
	dung("trỏ khách xem giờ hết hạn trên tem", "trên tem" in c)
	t2 = dict(tt, moc=None)
	dung("chưa chọn mốc thì không nói số giờ", "24 giờ" not in A.chu_bao_quan_khach(t2))


@ca("v928 Codex #904: nguyên liệu ngưng dùng, ngoài nhóm vẫn phải có nhãn; chỉ bỏ bao bì")
def _la_ngung_dung():
	la("bao bì bị bỏ, mã ngưng/ngoài nhóm giữ", sorted(A.la_can_nhan({"SUA", "HOP", "LA"}, {"SUA"}, {"HOP"})), ["LA", "SUA"])
	la("mã vừa thực phẩm vừa trong tập bao bì vẫn giữ", sorted(A.la_can_nhan({"X"}, {"X"}, {"X"})), ["X"])
	import frappe
	from vagabond import de_xuat_cong_thuc as dx
	# Cây giả: TP -> [SUA (đã ngưng dùng), HOP (bao bì)]. Hàm lọc nhóm giả trả mã
	# ngưng dùng CHỈ khi được xin ca_ngung, đúng như câu SQL thật.
	goi = []

	def nhom_gia(ds, bao_bi=False, ca_ngung=False):
		goi.append(ca_ngung)
		ra = [{"ma": "SUA", "ten": "Sữa ngưng"}] if ca_ngung and "SUA" in ds else []
		if bao_bi and "HOP" in ds:
			ra.append({"ma": "HOP", "ten": "Hộp"})
		return ra

	class R(dict):
		__getattr__ = dict.get

	def get_all_gia(dt, filters=None, fields=None, **k):
		ma = filters["name"][1]
		if A.O_NL in (fields or []):
			return [R(name=m, **{A.O_NL: "sua" if m == "SUA" else ""}) for m in ma]
		return [R(name=m, item_name="Tên " + m) for m in ma]

	cu = (A.doc_cong_thuc, dx.ma_trong_nhom, frappe.get_all, A._co_o)
	try:
		A.doc_cong_thuc = lambda ma: {"TP": ["SUA", "HOP"]}
		dx.ma_trong_nhom = nhom_gia
		frappe.get_all = get_all_gia
		A._co_o = lambda o: True
		kq = A.di_ung_mon("TP")
		la("sữa của mã ngưng dùng vẫn được tính", kq["co"], ["sua"])
		dung("đã xin cả mã ngưng dùng", all(goi))
		la("hộp không vào danh sách nhãn", [x["ma"] for x in kq["la"]], ["SUA"])
		la("nhãn hiện tại có trong danh sách để sửa lại", kq["la"][0]["nhan"], ["sua"])
		ct, nl = A.la_cua_mon("TP")
		la("cửa ghi nhãn dùng cùng tập lá", sorted(nl), ["SUA"])
	finally:
		A.doc_cong_thuc, dx.ma_trong_nhom, frappe.get_all, A._co_o = cu


@ca("v928 Codex #904: hộp nhãn liệt kê mọi nguyên liệu, chưa gắn lên đầu, đã gắn hiện nhãn đang lưu")
def _ds_la_nhan():
	ds = A.ds_la_nhan({"A": {"ten": "Bơ lạt"}, "B": {"ten": "Bột mì"}, "C": {"ten": "Đường"}},
		{"A": [], "B": None, "C": ["sua"]})
	la("chưa gắn lên đầu", [x["ma"] for x in ds], ["B", "A", "C"])
	la("đã xác nhận không có giữ là rỗng (không bị gợi ý đè)", ds[1]["nhan"], [])
	la("chưa gắn có gợi ý", ds[0]["goi_y"], ["gluten"])
	js = _doc("public", "js", "bep", "32-huong-dan.js")
	dung("hộp nhãn đọc toàn bộ lá, không chỉ chưa gắn", "hdDu.la" in js and "(hdDu && hdDu.chua_gan) || []).slice" not in js)
	dung("đủ nhãn vẫn có nút mở lại", "Xem, sửa nhãn" in js)


@ca("v928 ô Khác: chữ tự gõ nằm riêng, không lẫn vào mã; tem, web, bản in đọc được")
def _o_khac():
	tt = A.chuan_hoa(dict(DU, moc="khac", bao_quan="khac", khac={
		"moc": "  Lúc phết\nkem xong ", "bao_quan": "Tủ mát 10 - 12°C", "vet": "Hạt thông",
		"khach": "Cắt bằng dao nóng", "dung": "Khay inox", "an_kieng": "Có cà phê", "la": "bỏ"}))
	la("mốc Khác", (tt["moc"], tt["khac"]["moc"]), ("khac", "Lúc phết kem xong"))
	dung("nhóm không có Khác bị bỏ", "la" not in tt["khac"])
	la("chữ Khác cắt ở 120 ký tự", len(A.chuan_hoa({"khac": {"vet": "x" * 300}})["khac"]["vet"]), 120)
	dung("mốc Khác vẫn không nhận mã lạ khác", _loi(A.chuan_hoa, dict(DU, moc="hôm qua")) != "")
	la("bảo quản Khác không đổi ô cũ của tem", A.gia_tri_o_cu("khac"), None)
	la("tem in chữ Khác", A.chu_tem_bao_quan(tt, "Chill"), "BẢO QUẢN TỦ MÁT 10 - 12°C")
	tt["chang"]["chinh"] = 24
	c = A.chu_bao_quan_khach(tt)
	dung("web: bảo quản Khác", "Tủ mát 10 - 12°C." in c)
	dung("web: mốc Khác", "tính từ lúc phết kem xong" in c)
	dung("web: dặn khách Khác", "Cắt bằng dao nóng." in c)
	la("dị ứng có lẫn vết Khác", A.chu_di_ung(["trung"], ["sua"], vet_khac=A.vet_khac(tt)), "Trứng. Có thể lẫn vết: Sữa, Hạt thông")
	p = A.chu_in_tu(tt, {"co": [], "chua_gan": []})
	dung("bản in: cách đựng Khác", "Khay inox" in p["bao_quan"] and "Tủ mát 10 - 12°C" in p["bao_quan"])
	dung("bản in: ăn kiêng Khác", "Có cà phê" in p["di_ung"])
	dung("bản in: mốc Khác", "từ lúc phết kem xong" in p["han"])
	t2 = A.chuan_hoa(dict(DU, moc="khac", bao_quan="khac"))
	t2["chang"]["chinh"] = 24
	nhac = " ".join(A.thieu(t2, [], []))
	dung("chọn Khác mà chưa gõ thì nhắc (mốc)", "gõ mốc" in nhac)
	dung("chọn Khác mà chưa gõ thì nhắc (bảo quản)", "gõ điều kiện" in nhac)
	d = A.chuan_tieu_chi({"tieu_chi": "Độ dẻo của vỏ", "xu_ly_chon": ["Làm lại"], "xu_ly_khac": "Đưa ra bán giảm giá"})
	la("tiêu chí QC: xử lý Khác ghép sau chip", d["xu_ly"], "Làm lại, Đưa ra bán giảm giá")
	dung("tiêu chí QC: không giữ ô phụ", "xu_ly_khac" not in d and "xu_ly_chon" not in d)
	la("tiêu chí QC: tiêu chí Khác giữ chữ", d["tieu_chi"], "Độ dẻo của vỏ")
	js = _doc("public", "js", "bep", "32-huong-dan.js")
	dung("màn gộp nhóm một dòng, bấm mới xổ", "data-hdmo" in js and "function hdGon" in js)


@ca("v928 Codex #904 vòng 2: ghi lên Món không xoá ô cũ của tem khi chọn Khác hay chưa chọn giờ")
def _giu_o_cu():
	import frappe
	ghi = []
	cu = (frappe.db.set_value, A._co_o)
	try:
		frappe.db.set_value = lambda dt, ma, vao, *a, **k: ghi.append(vao)
		A._co_o = lambda o: True
		A.ghi_mon("TP", dict(DU, bao_quan="khac", khac={"bao_quan": "Tủ 10°C"}, chang={"chinh": 48}))
		dung("bảo quản Khác: không đụng ô Freeze/Chill/Room Temp", A.O_BQ_CU not in ghi[-1])
		la("giờ chính vẫn ghi", ghi[-1].get(A.O_GIO), 48)
		A.ghi_mon("TP", dict(DU, chang={}))
		dung("chưa chọn giờ: không ghi 0 đè giờ cũ của tem", A.O_GIO not in ghi[-1])
		la("bảo quản trong danh mục thì ghi ô cũ", ghi[-1].get(A.O_BQ_CU), A.gia_tri_o_cu(DU["bao_quan"]))
	finally:
		frappe.db.set_value, A._co_o = cu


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


@ca("v930 Codex #914: bấm thật trên màn (gộp dòng, Khác, gắn và sửa nhãn, QC), lưu, mở lại, dữ liệu gửi đi qua được cửa ghi")
def _hanh_vi_man():
	import json
	import subprocess
	import tempfile
	with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False, encoding="utf-8") as f:
		json.dump(A.danh_muc(), f, ensure_ascii=False)
		dm = f.name
	try:
		goi = os.path.join(os.path.dirname(os.path.abspath(__file__)), "hanh_vi", "huong_dan_an_toan_930.js")
		r = subprocess.run(["node", goi, dm], capture_output=True, timeout=60)
	finally:
		os.unlink(dm)
	ra = r.stdout.decode("utf-8").strip().splitlines()
	la("node chạy được: " + r.stderr.decode("utf-8")[-400:], r.returncode, 0)
	dung("node báo đạt", any(d.startswith("PASS") for d in ra))
	gui = json.loads(ra[-1])
	tt = A.chuan_hoa(gui["an_toan"])
	la("mốc, giờ chính, trưng bày Khác 5 giờ qua cửa ghi", (tt["moc"], tt["chang"]["chinh"], tt["chang"]["trung_bay"]), ("ra_lo", 72, 5))
	la("bảo quản Khác giữ chữ đã gõ", (tt["bao_quan"], tt["khac"]["bao_quan"]), ("khac", "Tủ 10°C, tránh gió"))
	la("vết Khác giữ chữ", tt["khac"]["vet"], "Hạt thông")
	d = A.chuan_tieu_chi(gui["tieu_chi"][0])
	la("QC: chip + Khác ghép đúng thứ tự", d["xu_ly"], "Làm lại, Báo bếp trưởng, đổ bỏ")


@ca("v930 Codex #914: tem tính hạn từ giờ lệnh sản xuất xong (ra lò 08:00, 4 giờ, in 10:00 thì 12:00), không từ lúc in")
def _tem_theo_gio_san_xuat():
	import datetime as dt
	import frappe
	in_luc = dt.datetime(2026, 12, 21, 10, 0)
	ra_lo = dt.datetime(2026, 12, 21, 8, 0)
	la("có giờ lệnh xong thì lấy giờ đó", T.moc_tem(in_luc, ra_lo), ra_lo)
	la("giờ dạng chuỗi từ SQL", T.moc_tem(in_luc, "2026-12-21 08:00:00"), ra_lo)
	la("chưa hoàn tất (in trước) thì lúc in", T.moc_tem(in_luc, None), in_luc)
	la("giờ ghi sau lúc in (đồng hồ lệch) thì lúc in", T.moc_tem(in_luc, dt.datetime(2026, 12, 21, 11, 0)), in_luc)
	la("chuỗi rác thì lúc in", T.moc_tem(in_luc, "hôm qua"), in_luc)
	d = T.du_lieu_tem({"name": "TP", "custom_han_dung_gio": 4}, T.moc_tem(in_luc, ra_lo))
	la("tem: NSX 08:00, HSD 12:00", (d["nsx_gio"], d["hsd_gio"], d["hsd_ngay"]), ("08:00", "12:00", "21/12/2026"))
	# trang() thật: lệnh có phiếu Manufacture lúc 08:00 thì tem in 12:00.
	import sys
	import types
	bat = []
	KHONG = object()
	gia_wz = types.ModuleType("werkzeug.wrappers")
	gia_wz.Response = lambda html, mimetype=None: html
	gia_fu = sys.modules.get("frappe.utils") or types.ModuleType("frappe.utils")
	thay = [
		(sys.modules, "werkzeug.wrappers", gia_wz),
		(sys.modules, "frappe.utils", gia_fu),
		(gia_fu, "now_datetime", lambda: in_luc),
		(T, "luc_san_xuat", lambda lenh: bat.append(lenh) or ra_lo),
		(T, "an_toan_tem", lambda ma: {"_bao_quan_tem": "BẢO QUẢN TỦ MÁT 8 - 12°C"}),
		(frappe, "has_permission", lambda *a, **k: True),
		(frappe, "session", types.SimpleNamespace(user="bep@vd.test")),
		(frappe.db, "exists", lambda *a, **k: True),
		(frappe, "get_meta", lambda dt_: types.SimpleNamespace(has_field=lambda f: True)),
		(frappe.db, "get_value", lambda dt_, ma, f=None, as_dict=False, **k: (
			"TP" if dt_ == "Work Order" else {"name": "TP", "item_name": "Bánh thử", "custom_han_dung_gio": 4})),
	]
	cu = []
	for o, k, v in thay:
		if o is sys.modules:
			cu.append((o, k, o.get(k, KHONG)))
			o[k] = v
		else:
			cu.append((o, k, getattr(o, k, KHONG)))
			setattr(o, k, v)
	try:
		html = T.trang(lenh="WO-GIA-1")
		la("trang() hỏi giờ của đúng lệnh", bat, ["WO-GIA-1"])
		dung("trang() in HSD 12:00, không 14:00", "12:00" in html and "14:00" not in html)
		bat[:] = []
		html = T.trang(ma="TP")
		la("in theo món (không lệnh) thì không hỏi giờ lệnh", bat, [])
		dung("in theo món: HSD tính từ lúc in", "14:00" in html)
		# Codex #904: lệnh làm nhiều đợt, in trước phần còn lại thì lấy lúc in, không lấy đợt trước.
		html = T.trang(lenh="WO-GIA-1", truoc="1")
		la("in trước: không hỏi giờ đợt trước", bat, [])
		dung("in trước: HSD tính từ lúc in", "14:00" in html)
		# Màn xem trước đọc cùng đường dữ liệu với trang in: giờ và dòng bảo quản.
		la("xem trước lệnh đã xong", T.xem_tem(lenh="WO-GIA-1"),
			{"luc": "2026-12-21 08:00:00", "bao_quan": "BẢO QUẢN TỦ MÁT 8 - 12°C", "phu": 0})
		la("xem trước in trước", T.xem_tem(lenh="WO-GIA-1", truoc=1)["luc"], "2026-12-21 10:00:00")
		dung("tem in cùng dòng bảo quản", "BẢO QUẢN TỦ MÁT 8 - 12°C" in T.trang(lenh="WO-GIA-1"))
	finally:
		for o, k, v in reversed(cu):
			if o is sys.modules:
				if v is KHONG:
					o.pop(k, None)
				else:
					o[k] = v
			elif v is KHONG:
				delattr(o, k)
			else:
				setattr(o, k, v)
