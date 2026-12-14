"""v810 (#774, anh Việt duyệt 14/12/2026): nâng cấp Trợ lý trả lời khách, PR 1.

Ca kiểm tầng khung:
  - phép thuần: lý do chờ duyệt, câu "muốn đặt" (xét mọi tin của yêu cầu), câu hỏi anh hay chị và
    đọc câu khách trả lời, chia lượt theo quãng im 24 giờ, dòng trạng thái trợ lý, Gợi ý không
    hiện tóm tắt cũ khi khách đã nhắn mới;
  - đường chạm hệ trên kho giả (thu_hop_thu_729.Kho): trợ lý tự hỏi anh hay chị rồi tự gán chip
    Gọi; câu muốn đặt tự gửi ở Duyệt tin quan trọng kèm thẻ món; câu có ngày nhận ở tin trước thì
    chờ duyệt và ghi lý do; Sales duyệt câu có thẻ món thì thẻ đi theo, bấm lại không gửi trùng.

Dữ liệu giả cùng dạng, không đụng site.
"""

import datetime as dt
import json
import unittest.mock as um

from vagabond.khung.kiem_thu.nen import Doi, ca, dung, gia_lap, la

frappe = gia_lap()

from vagabond import goi_y_sales_thuan as G  # noqa: E402
from vagabond import hop_thu_thuan as t  # noqa: E402

N = dt.datetime(2026, 12, 14, 13, 57, 0)


# ================================================================ phép thuần

@ca("v810 lý do chờ duyệt: mỗi nhánh có câu cho Sales đọc; Duyệt tin quan trọng chặn đặt đơn, tha câu muốn đặt đã kiểm")
def _ly_do():
	q = t.quyet_va_ly_do
	la("duyệt từng tin", q("duyet_tung_tin", True, [], [], 0, "hoi_gia", True), ("cho_duyet", "Chế độ Duyệt từng tin"))
	la("kênh chưa bật", q("tu_dong", False, [], [], 0, "hoi_gia", True), ("cho_duyet", "Kênh này chưa bật tự gửi"))
	la("ngoài giờ", q("tu_dong", True, [], [], 0, "hoi_gia", False), ("hen", "Ngoài giờ trợ lý làm việc"))
	la("cần người", q("tu_dong", True, [], [], 1, "hoi_gia", True), ("cho_duyet", "Trợ lý báo cần Sales xem"))
	r = q("duyet_quan_trong", True, ["nhan_don"], ["nhan_don"], 0, "dat_don", True)
	dung("đặt đơn: nói nhóm Nhận đơn (%s)" % r[1], r[0] == "cho_duyet" and r[1].startswith("Nhóm "))
	la("muốn đặt chưa đạt kiểm", q("duyet_quan_trong", True, ["nhan_don"], ["nhan_don"], 0, "muon_dat", True, False),
		("cho_duyet", "Khách đã nói món, ngày hoặc chốt đơn"))
	la("muốn đặt đạt kiểm: tự gửi dù nhóm Nhận đơn", q("duyet_quan_trong", True, ["nhan_don"], ["nhan_don"], 0, "muon_dat", True, True),
		("tu_gui", ""))
	r = q("duyet_quan_trong", True, ["nhan_don", "giam_gia"], ["nhan_don"], 0, "muon_dat", True, True)
	dung("muốn đặt có giảm giá vẫn chờ (%s)" % r[1], r[0] == "cho_duyet" and "Giảm giá" in r[1])
	la("chủ đề khác ở Duyệt quan trọng", q("duyet_quan_trong", True, [], [], 0, "khac", True),
		("cho_duyet", "Chủ đề Câu khác chỉ tự gửi ở chế độ Tự động"))
	la("hỏi vị tự gửi", q("duyet_quan_trong", True, [], [], 0, "hoi_vi", True), ("tu_gui", ""))
	la("quyet_gui một nguồn", t.quyet_gui("duyet_quan_trong", True, ["nhan_don"], ["nhan_don"], 0, "muon_dat", True, True), "tu_gui")


@ca("v810 câu muốn đặt: chỉ tự gửi khi MỌI tin khách của yêu cầu chưa có món, ngày, số lượng, chữ chốt; câu trả lời không nhận đơn, không số")
def _muon_dat():
	mon = ["Panettone Classic", "Bûche Noël Chocolat", "Hũ Flan Kasutera Verrine", "Bánh Su Kem", "Bánh Anh Đào Thử"]
	ok = "Dạ anh muốn nhận bánh ngày nào và chọn món nào ạ? Anh xem menu và đặt trên web giúp em nha."
	la("chỉ nói muốn đặt", t.muon_dat_hop_le(["Anh muốn đặt bánh"], ok, mon), True)
	la("chữ chung (bánh, anh, đặt) có trong tên món không tính là nói món", t.muon_dat_hop_le(["Anh muốn đặt bánh nha shop"], ok, mon), True)
	la("đặt một cái (không nhầm với mốt)", t.muon_dat_hop_le(["Chị muốn đặt một cái bánh"], ok, mon), True)
	for tin, ten in ((["Panettone còn không em", "Anh muốn đặt bánh"], "món ở tin trước"),
			(["Mai chị lấy", "muốn đặt bánh"], "ngày ở tin trước"), (["đặt bánh ngày 24/12"], "ngày dạng số"),
			(["mốt anh qua lấy"], "mốt"), (["anh muốn đặt 2 hộp"], "số lượng"), (["chốt đơn nha em"], "chữ chốt"),
			(["muốn đặt buche"], "món không dấu"), (["Anh muốn đặt flan"], "món tên ngắn (Codex #775)"),
			(["muốn đặt su kem"], "món hai chữ ngắn")):
		la("chặn: " + ten, t.muon_dat_hop_le(tin, ok, mon), False)
	la("trả lời có số tiền", t.muon_dat_hop_le(["muốn đặt bánh"], "Dạ bánh 780.000 đ ạ", mon), False)
	la("trả lời nói đã lên đơn", t.muon_dat_hop_le(["muốn đặt bánh"], "Dạ em đã lên đơn cho anh ạ", mon), False)
	la("trả lời giữ chỗ", t.muon_dat_hop_le(["muốn đặt bánh"], "Dạ em giữ chỗ cho anh nha", mon), False)


@ca("v810 xưng hô: câu hỏi anh hay chị kèm tên kênh (bỏ số), đọc câu khách trả lời; không đoán bừa câu dài không dấu")
def _xung():
	la("có tên", t.cau_hoi_xung("Khách Thử 0900"), "Dạ em đang nói chuyện với anh hay chị Khách Thử ạ?")
	la("không tên", t.cau_hoi_xung(""), "Dạ em đang nói chuyện với anh hay chị ạ?")
	dung("tên dài cắt 40 ký tự", len(t.cau_hoi_xung("x" * 90)) < 90)
	for chu, mong in (("anh ạ", "Anh"), ("Dạ chị", "Chị"), ("c", "Chị"), ("a nha", "Anh"), ("chi", "Chị"), ("nam", "Anh"),
			("Dạ em là chị Hà, chị muốn hỏi giá", "Chị"), ("anh chị gì cũng được", ""), ("ok em", ""), ("chị ạ", "Chị"), ("vâng ạ", ""), ("dạ", ""),
			("chi muon hoi gia banh sinh nhat cho be", ""), ("", "")):
		la("đọc: %r" % chu, t.doc_xung_tra_loi(chu), mong)


@ca("v810 lượt: khách im hơn 24 giờ rồi nhắn lại là lượt mới; tin cũ vẫn gửi kèm để nhớ, có nhãn")
def _luot():
	a = [N - dt.timedelta(days=3), N - dt.timedelta(days=3) + dt.timedelta(minutes=5), N - dt.timedelta(minutes=2), N]
	la("đầu lượt", t.dau_luot(a), 2)
	la("không có quãng im", t.dau_luot([N, N + dt.timedelta(hours=23)]), 0)
	la("rỗng", t.dau_luot([]), 0)
	tin = [{"chieu": "Vào", "noi_dung": "Test Codex lấy 1 Panettone", "luc": a[0]}, {"chieu": "Ra", "noi_dung": "Dạ", "luc": a[1]},
		{"chieu": "Vào", "noi_dung": "Anh muốn đặt bánh", "luc": a[3]}]
	s = t.hoi_thoai_theo_luot(tin)
	dung("có nhãn trước lượt và lượt hiện tại", "TRƯỚC LƯỢT NÀY" in s and "LƯỢT HIỆN TẠI" in s)
	dung("tin cũ vẫn có để nhớ", s.index("Test Codex") < s.index("LƯỢT HIỆN TẠI") < s.index("Anh muốn đặt bánh"))
	dung("một lượt thì không nhãn", "LƯỢT" not in t.hoi_thoai_theo_luot(tin[2:]))


@ca("v810 dòng trạng thái trợ lý: đang soạn, chưa soạn, chờ duyệt kèm lý do, tự gửi trễ; Sales đã trả lời thì không báo chưa soạn")
def _nhat_ky():
	nk = t.nhat_ky("cho_duyet", "Nhóm Nhận đơn", "T1", N, N + dt.timedelta(seconds=30))
	la("chờ duyệt", t.chu_nhat_ky(nk, N, N + dt.timedelta(minutes=1)), "Trợ lý: Chờ Sales duyệt (Nhóm Nhận đơn).")
	nk = t.nhat_ky("tu_gui", "", "T1", N, N + dt.timedelta(minutes=12))
	la("tự gửi trễ", t.chu_nhat_ky(nk, N, N + dt.timedelta(minutes=13)), "Trợ lý: Đã tự gửi, trễ 12 phút so với tin khách.")
	moi = N + dt.timedelta(minutes=5)
	la("tin mới, đang soạn", t.chu_nhat_ky(nk, moi, moi + dt.timedelta(seconds=60)), "Trợ lý đang soạn câu trả lời.")
	dung("tin mới, quá 3 phút: báo Sales làm tay", "Sales trả lời tay" in t.chu_nhat_ky(nk, moi, moi + dt.timedelta(minutes=4)))
	la("Sales đã trả lời", t.chu_nhat_ky(nk, moi, moi + dt.timedelta(minutes=4), cho_tra_loi=0), "")
	la("trợ lý tắt", t.chu_nhat_ky(nk, moi, moi, tro_ly_bat=0), "")
	la("chưa từng có", t.chu_nhat_ky({}, None, N), "")
	la("chọn mã món: bỏ rỗng, trùng, tối đa 3", t.chon_mon_tro_ly(["A", "", "A", "B", "C", "D"]), ["A", "B", "C"])
	la("mã món không phải danh sách", t.chon_mon_tro_ly("A"), [])
	la("muốn đặt không kèm thẻ", t.mon_theo_chu_de("muon_dat", ["A"]), [])
	la("hỏi vị kèm thẻ", t.mon_theo_chu_de("hoi_vi", ["A"]), ["A"])
	for cd in ("chao_hoi", "gio_giao", "khieu_nai", "dat_don"):
		la("%s không kèm thẻ" % cd, t.mon_theo_chu_de(cd, ["A"]), [])
	la("đọc JSON trợ lý có mon", t.doc_tra_loi_tro_ly(json.dumps({"tra_loi": "Dạ", "chu_de": "hoi_vi", "mon": ["P1"]}))["mon"], ["P1"])


@ca("v810 Gợi ý cho Sales: khách nhắn mới hơn tin đã đọc thì không hiện tóm tắt cũ (kể cả quá 10 phút); quá 3 phút nói lý do")
def _goi_y_cu():
	cu = N - dt.timedelta(days=3)
	la("gợi ý theo tin mới nhất", G.goi_y_cu(N, N, N + dt.timedelta(hours=1)), (0, ""))
	la("vừa nhắn", G.goi_y_cu(N, cu, N + dt.timedelta(seconds=30)), (1, ""))
	r = G.goi_y_cu(N, cu, N + dt.timedelta(minutes=30))
	dung("30 phút vẫn ẩn tóm tắt cũ, có lý do chung", r[0] == 1 and "Sales làm tay" in r[1])
	r = G.goi_y_cu(N, cu, N + dt.timedelta(minutes=5), {"luc_tin": str(N), "ly_do": "hết lượt đọc tự động trong ngày"})
	la("lý do đúng tin", r, (1, "Trợ lý chưa đọc được tin mới: hết lượt đọc tự động trong ngày. Sales làm tay."))
	r = G.goi_y_cu(N, cu, N + dt.timedelta(minutes=5), {"luc_tin": str(cu), "ly_do": "lỗi cũ"})
	dung("lý do của tin cũ không dùng", "lỗi cũ" not in r[1])
	la("chưa có tin khách", G.goi_y_cu(None, None, N), (0, ""))
	la("chưa có gợi ý nào, khách nhắn lâu rồi", G.goi_y_cu(N, None, N + dt.timedelta(minutes=4))[0], 1)
	la("muốn đặt xếp Hỏi mua", G.LOAI_TU_CHU_DE.get("muon_dat"), "Hỏi mua")


# ================================================================ đường chạm hệ


def _kho(che_do="Duyệt tin quan trọng"):
	from vagabond.khung.kiem_thu.thu_hop_thu_729 import CD_BAT, Kho, _ht_mo

	kho = Kho(dict(CD_BAT, tro_ly_bat=1, che_do=che_do, tu_dong_kenh=json.dumps(["facebook"]), gio_tu="00:00", gio_den="23:59"))
	_ht_mo(kho)
	kho.bang["Vagabond Hoi Thoai"]["HT-1"]["ten_kenh_khach"] = "Khách Thử"
	return kho


THE = [{"ma": "P1", "ten": "Panettone Thử", "gia": 780000, "anh": "https://vd.thu/a.jpg", "mo_ta": "Bánh mùa lễ.",
	"link": "https://vd.thu/mon/P1"}]


def _soan(kho, cau, tin_khach, xung="anh/chị", sau_goi=None, hen_bat=1):
	"""Chạy hop_thu_tro_ly.soan trên kho giả. cau: JSON trợ lý trả. Trả danh sách chữ đã gửi kênh."""
	from vagabond import hop_thu_don as hd
	from vagabond import hop_thu_goi_y
	from vagabond import hop_thu_tro_ly as tl
	from vagabond.khung.kiem_thu.thu_hop_thu_729 import BAY_GIO, Moi

	for i, chu in enumerate(tin_khach):
		kho.bang["Vagabond Tin Nhan"]["T%d" % i] = {"name": "T%d" % i, "hoi_thoai": "HT-1", "chieu": "Vào", "noi_dung": chu,
			"luc": BAY_GIO - dt.timedelta(minutes=10 - i), "trang_thai": "Đã nhận"}
	goi = []
	with Moi(kho) as hk, um.patch.object(tl, "now_datetime", lambda: BAY_GIO), um.patch.object(tl, "_dem_hom_nay", lambda: 0), \
			um.patch.object(tl, "_mon_tro_ly", lambda: [Doi(ma="P1", ten="Panettone Thử", gia=780000)]), \
			um.patch.object(tl, "_goi", lambda *a: json.dumps(cau)), um.patch("vagabond.lib.cfg", lambda: Doi(), create=True), \
			um.patch("vagabond.tin_tu_dong.xung_cua", lambda ht: xung), um.patch.object(hop_thu_goi_y, "ghi_loai_tu_chu_de", lambda *a: None), \
			um.patch.object(hd, "moc_don_cua", lambda ht: None), um.patch.object(hd, "la_ma_si", lambda m: False), \
			um.patch.object(hd, "the_mon_cua", lambda ds: [m for m in THE if m["ma"] in ds]), \
			um.patch.object(hk, "_gui_kenh", lambda h, c, msg=None: goi.append(c) or (sau_goi and sau_goi(kho, c)) or "mid-%d" % len(goi)), \
			um.patch("vagabond.tin_tu_dong.cai", lambda c=None: {"tin": {"hen": {"bat": hen_bat, "chu": "Dạ tiệm sẽ trả lời sớm ạ."}}}), \
			um.patch("vagabond.tin_tu_dong.soan", lambda ma, ht, gt, k=None: "Dạ tiệm sẽ trả lời sớm ạ."):
		tl.soan("HT-1")
	return goi


@ca("v810 trợ lý ở Duyệt tin quan trọng: khách mới hỏi anh hay chị trước; câu muốn đặt tự gửi đúng MỘT câu chữ, KHÔNG kèm thẻ món dù mô hình trả mã (#774 mục 3.3); câu hỏi món có thẻ")
def _muon_dat_tu_gui():
	kho = _kho()
	cau = {"tra_loi": "Dạ anh muốn nhận bánh ngày nào ạ? Anh xem và đặt trên web giúp em nha.", "chu_de": "muon_dat",
		"can_nguoi": False, "mon": ["P1", "LA"]}
	goi = _soan(kho, cau, ["Anh muốn đặt bánh"])
	la("hỏi anh/chị rồi đúng một câu trả lời, không thẻ món", goi, ["Dạ em đang nói chuyện với anh hay chị Khách Thử ạ?", cau["tra_loi"]])
	khoa = sorted(r.get("khoa_gui") or "" for r in kho.bang["Vagabond Tin Nhan"].values())
	dung("câu hỏi anh/chị có khoá riêng của hội thoại", "xh:HT-1" in khoa)
	nk = json.loads(kho.bang["Vagabond Hoi Thoai"]["HT-1"]["tl_trang_thai"])
	la("trạng thái: đã tự gửi", (nk["buoc"], nk["ly_do"]), ("tu_gui", ""))
	soan = [r for r in kho.bang["Vagabond Tin Nhan"].values() if r.get("noi_dung") == cau["tra_loi"]][0]
	la("câu muốn đặt không giữ thẻ kèm", soan["mon_kem"] or "", "")
	# Câu hỏi món ở chế độ Tự động: thẻ đi theo, chỉ mã máy chủ kiểm được, khoá theo câu soạn.
	kho2 = _kho("Tự động")
	cau2 = {"tra_loi": "Dạ Panettone mềm thơm bơ ạ.", "chu_de": "hoi_vi", "can_nguoi": False, "mon": ["P1", "LA"]}
	goi2 = _soan(kho2, cau2, ["Panettone vị gì em"], xung="anh")
	dung("hỏi món: câu trả lời rồi thẻ (%d tin)" % len(goi2), goi2[0] == cau2["tra_loi"] and len(goi2) >= 2)
	soan2 = [r for r in kho2.bang["Vagabond Tin Nhan"].values() if r.get("noi_dung") == cau2["tra_loi"]][0]
	la("thẻ kèm chỉ giữ mã máy chủ kiểm được", json.loads(soan2["mon_kem"]), [{"ma": "P1", "ten": "Panettone Thử"}])
	dung("thẻ món khoá theo câu soạn", any(":mon:" in (r.get("khoa_gui") or "") for r in kho2.bang["Vagabond Tin Nhan"].values()))
	# Lượt sau: không hỏi anh/chị lần hai.
	kho.bang["Vagabond Hoi Thoai"]["HT-1"]["cho_tra_loi"] = 1
	goi2 = _soan(kho, dict(cau, tra_loi="Dạ vâng ạ", chu_de="hoi_vi", mon=[]), ["Anh muốn đặt bánh", "Vị gì vậy em"])
	dung("không hỏi anh/chị lần hai", not any("anh hay chị" in c for c in goi2))


@ca("v810 câu muốn đặt nhưng khách đã nói ngày ở tin trước: chờ duyệt, ghi lý do lên câu soạn và hội thoại; Duyệt từng tin không hỏi anh/chị")
def _muon_dat_cho():
	kho = _kho()
	cau = {"tra_loi": "Dạ anh chọn món nào ạ?", "chu_de": "muon_dat", "can_nguoi": False}
	goi = _soan(kho, cau, ["Mai anh lấy", "Anh muốn đặt bánh"], xung="anh")
	la("không tự gửi câu soạn", [c for c in goi if c == cau["tra_loi"]], [])
	cho = [r for r in kho.bang["Vagabond Tin Nhan"].values() if r.get("trang_thai") == "Chờ duyệt"]
	la("một câu chờ duyệt có lý do", [r["ly_do_cho"] for r in cho], ["Khách đã nói món, ngày hoặc chốt đơn"])
	la("hội thoại ghi chờ duyệt", json.loads(kho.bang["Vagabond Hoi Thoai"]["HT-1"]["tl_trang_thai"])["buoc"], "cho_duyet")
	kho = _kho("Duyệt từng tin")
	goi = _soan(kho, dict(cau, chu_de="hoi_vi"), ["Bánh vị gì em"])
	la("Duyệt từng tin: không gửi gì", goi, [])


@ca("v810 khách trả lời câu hỏi anh/chị: tự gán chip Gọi; Sales đã chọn thì giữ; chưa hỏi thì không đoán")
def _tu_gan():
	from vagabond.khung.kiem_thu.thu_hop_thu_729 import BAY_GIO, CD_BAT, Kho, Moi

	def chay(hoi, xung_co, chu):
		kho = Kho(CD_BAT)
		with Moi(kho) as hk:
			hk.ghi_tin(t._tin("facebook", "PAGE1", "U1", "m1", "Vào", int(BAY_GIO.timestamp() * 1000) - 7 * 3600000 - 120000, "Shop ơi"))
			ht = list(kho.bang["Vagabond Hoi Thoai"])[0]
			kho.bang["Vagabond Hoi Thoai"][ht]["xung_ho"] = xung_co
			if hoi:
				kho.bang["Vagabond Tin Nhan"]["X"] = {"name": "X", "hoi_thoai": ht, "chieu": "Ra", "khoa_gui": "xh:" + ht,
					"trang_thai": "Đã gửi", "noi_dung": t.cau_hoi_xung("")}
			hk.ghi_tin(t._tin("facebook", "PAGE1", "U1", "m2", "Vào", int(BAY_GIO.timestamp() * 1000) - 7 * 3600000 - 60000, chu))
			return kho.bang["Vagabond Hoi Thoai"][ht].get("xung_ho")
	la("đã hỏi, khách nói chị", chay(True, "", "chị ạ"), "Chị")
	la("đã hỏi, khách nói a", chay(True, None, "a"), "Anh")
	la("Sales đã chọn Anh: giữ", chay(True, "Anh", "chị"), "Anh")
	dung("chưa hỏi: không gán", not chay(False, "", "chị ạ"))
	dung("câu không rõ: không gán", not chay(True, "", "ok em"))


@ca("v810 Sales duyệt câu trợ lý có thẻ món: thẻ đi theo, khoá theo câu; bấm lại không gửi trùng; thẻ lỗi thì báo đã gửi câu")
def _duyet_kem_the():
	from vagabond import hop_thu_don as hd
	from vagabond.khung.kiem_thu.thu_hop_thu_729 import BAY_GIO, CD_BAT, Kho, Moi, _ht_mo

	kho = Kho(CD_BAT)
	_ht_mo(kho)
	kho.bang["Vagabond Tin Nhan"]["D1"] = {"doctype": "Vagabond Tin Nhan", "name": "D1", "hoi_thoai": "HT-1", "chieu": "Ra", "noi_dung": "Dạ Panettone mềm ạ",
		"trang_thai": "Chờ duyệt", "nguon": "Trợ lý", "luc": BAY_GIO, "mon_kem": json.dumps([{"ma": "P1", "ten": "Panettone Thử"}])}
	goi = []
	the = list(THE)
	with Moi(kho) as hk, um.patch.object(hd, "la_ma_si", lambda m: False), \
			um.patch.object(hd, "the_mon_cua", lambda ds: [m for m in the if m["ma"] in ds]), \
			um.patch.object(hk, "_gui_kenh", lambda h, c, msg=None: goi.append(c) or "mid-%d" % len(goi)):
		hk.gui("HT-1", "Dạ Panettone mềm ạ", "k1", "D1")
		n = len(goi)
		dung("câu và thẻ đã gửi (%d tin)" % n, n >= 2 and goi[0] == "Dạ Panettone mềm ạ")
		try:
			hk.gui("HT-1", "Dạ Panettone mềm ạ", "k1", "D1")
		except Exception:
			pass
		la("bấm lại: không gửi thêm tin nào", len(goi), n)
		# Món hết bán giữa lúc soạn và lúc duyệt: câu vẫn đi, báo thẻ chưa gửi.
		kho.bang["Vagabond Tin Nhan"]["D2"] = dict(kho.bang["Vagabond Tin Nhan"]["D1"], name="D2", trang_thai="Chờ duyệt",
			khoa_gui="", noi_dung="Dạ câu hai ạ")
		the.clear()
		try:
			hk.gui("HT-1", "Dạ câu hai ạ", "k2", "D2")
			loi = ""
		except Exception as e:
			loi = str(e)
		dung("báo đã gửi câu, thẻ chưa gửi (%s)" % loi[:80], "Đã gửi câu trả lời. Thẻ món chưa gửi được" in loi)
		la("câu hai đã tới khách", goi[-1], "Dạ câu hai ạ")


@ca("v810 khung chat chạy thật trong node: dòng trạng thái trợ lý, Chờ duyệt vì, Gửi kèm thẻ món; Gợi ý không hiện tóm tắt cũ khi đang đọc")
def _hanh_vi():
	import os
	import subprocess

	tep = os.path.join(os.path.dirname(os.path.abspath(__file__)), "hanh_vi", "tro_ly_810.js")
	r = subprocess.run(["node", tep], capture_output=True, text=True, timeout=90)
	try:
		kq = json.loads(r.stdout.strip().splitlines()[-1])
	except Exception:
		kq = {"loi": (r.stdout + r.stderr)[-1200:]}
	la("không lỗi", kq.get("loi"), None)
	for k, v in sorted(kq.items()):
		if k != "loi":
			la(k, v, True)
	dung("có ca hành vi", len(kq) >= 10)


@ca("v810 Codex #775: khách nhắn thêm (huỷ, khiếu nại) giữa câu trả lời và thẻ món thì KHÔNG gửi thẻ, hội thoại vẫn Chưa trả lời")
def _the_sau_tin_moi():
	from vagabond.khung.kiem_thu.thu_hop_thu_729 import BAY_GIO

	def chen(kho, chu):
		if chu.startswith("Dạ anh muốn nhận"):
			kho.bang["Vagabond Tin Nhan"]["T9"] = {"name": "T9", "hoi_thoai": "HT-1", "chieu": "Vào", "noi_dung": "Hủy đơn, hoàn tiền",
				"luc": BAY_GIO + dt.timedelta(seconds=1), "trang_thai": "Đã nhận"}
			kho.bang["Vagabond Hoi Thoai"]["HT-1"].update({"khach_nhan_cuoi": BAY_GIO + dt.timedelta(seconds=1), "cho_tra_loi": 1,
				"loai_chat": "Khiếu nại"})
		return None
	kho = _kho("Tự động")
	cau = {"tra_loi": "Dạ anh muốn nhận bánh ngày nào ạ?", "chu_de": "hoi_vi", "can_nguoi": False, "mon": ["P1"]}
	goi = _soan(kho, cau, ["Panettone vị gì em"], xung="anh", sau_goi=chen)
	la("chỉ câu trả lời tới khách, không có thẻ", goi, [cau["tra_loi"]])
	la("hội thoại vẫn Chưa trả lời", kho.bang["Vagabond Hoi Thoai"]["HT-1"]["cho_tra_loi"], 1)
	nk = json.loads(kho.bang["Vagabond Hoi Thoai"]["HT-1"]["tl_trang_thai"])
	dung("trạng thái nói thẻ chưa gửi (%s)" % nk["ly_do"], nk["buoc"] == "tu_gui" and "Thẻ món chưa gửi" in nk["ly_do"])


@ca("v810 Codex #775: ngoài giờ mà câu hẹn tắt thì trạng thái KHÔNG ghi đã gửi câu hẹn; bật thì ghi đã gửi")
def _hen_that():
	for bat, mong in ((0, "cho_duyet"), (1, "hen")):
		kho = _kho("Tự động")
		kho.cd["gio_tu"], kho.cd["gio_den"] = "23:58", "23:59"
		goi = _soan(kho, {"tra_loi": "Dạ vâng ạ", "chu_de": "hoi_vi", "can_nguoi": False}, ["Bánh vị gì em"], xung="anh", hen_bat=bat)
		nk = json.loads(kho.bang["Vagabond Hoi Thoai"]["HT-1"]["tl_trang_thai"])
		la("câu hẹn bật=%d: bước" % bat, nk["buoc"], mong)
		la("câu hẹn bật=%d: số tin tới khách" % bat, len(goi), bat)
		if not bat:
			dung("lý do nói câu hẹn không gửi (%s)" % nk["ly_do"], "câu hẹn" in nk["ly_do"])
