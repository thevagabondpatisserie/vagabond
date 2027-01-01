"""v811 (#774 mục 7, anh Việt 14/12/2026): Trợ lý trả lời khách, PR gộp 2 tới 5.

Ca kiểm tầng khung:
  - phép thuần (tro_ly_tu_lieu_thuan): chọn món theo chữ khách, ngày khách nói và khối còn nhận,
    "sắp ngưng nhận" chỉ khi gần hết thật, che số điện thoại, số tài khoản, email (giữ số tiền, ngày),
    khách đã biết (sổ địa chỉ), ưu đãi đơn đầu web theo cài đặt, câu mẫu, sổ tay chia mục, chấm bộ đề,
    báo cáo Sales sửa và đề xuất mở chủ đề;
  - quyết gửi: chủ đề mở thêm, chủ đề luôn chờ duyệt;
  - luật cho mô hình: công tắc Tư liệu mới tắt thì giữ nguyên bản v810;
  - đường chạm hệ trên kho giả: soạn câu đọc tư liệu mới chỉ khi bật; Sales sửa câu trợ lý thì giữ bản gốc;
  - bộ đề 80 câu đúng khuôn; màn Câu mẫu, Bộ đề, sổ tay chia mục chạy thật trong node.

Dữ liệu giả cùng dạng, không đụng site.
"""

import datetime as dt
import json
import os
import unittest.mock as um

from vagabond.khung.kiem_thu.nen import ca, dung, gia_lap, la

frappe = gia_lap()

from vagabond import hop_thu_thuan as t  # noqa: E402
from vagabond import tro_ly_tu_lieu_thuan as T  # noqa: E402
from vagabond import mo_hinh_ai as M  # noqa: E402

GOC = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

DS = [{"ma": "A1", "ten": "Bánh Su Kem", "gia": 45000, "nhom": "Bánh ngọt", "mo_ta": "<p>Kem&nbsp;vani</p>"},
	{"ma": "A2", "ten": "Panettone Classic", "gia": 780000, "nhom": "Bánh mùa", "mo_ta": "Bánh lễ Ý", "mua": 1},
	{"ma": "A3", "ten": "Bûche Noël Chocolat", "gia": 950000, "nhom": "Bánh mùa", "mo_ta": "", "mua": 1},
	{"ma": "A4", "ten": "Croissant Bơ", "gia": 55000, "nhom": "Viennoiserie", "mo_ta": "Bơ Pháp"},
	{"ma": "A5", "ten": "Pain Au Chocolat", "gia": 60000, "nhom": "Viennoiserie", "mo_ta": "x" * 400}]


@ca("v811 chọn món cho tư liệu: món khách nhắc trước, rồi cùng nhóm, rồi bánh mùa, rồi còn lại; không trùng, đủ trần")
def _chon_mon():
	la("khách nhắc croissant", [m["ma"] for m in T.chon_mon(["Croissant còn không em"], DS)], ["A4", "A5", "A2", "A3", "A1"])
	la("không dấu vẫn khớp, trần 2", [m["ma"] for m in T.chon_mon(["buche noel nhiu"], DS, tran=2)], ["A3", "A2"])
	la("không nhắc món: bánh mùa trước", [m["ma"] for m in T.chon_mon(["shop ơi"], DS)][:2], ["A2", "A3"])
	dong = T.dong_mon(T.chon_mon(["su kem"], DS, tran=1))
	la("dòng món bỏ thẻ HTML, có giá", dong, "A1 | Bánh Su Kem | 45.000 đ | Bánh ngọt | Kem vani")
	dung("mô tả dài cắt gọn", len(T.mo_ta_gon("x " * 300)) <= T.DAI_MO_TA + 3)
	la("món thiếu mô tả", T.mon_thieu_mo_ta(DS), [{"ma": "A3", "ten": "Bûche Noël Chocolat"}])


@ca("v811 ngày khách nói và khối còn nhận: tin mới nhất thắng; hết thì nói đã hết; không đọc được thì không khẳng định")
def _ngay():
	la("24/12", T.doc_ngay([("chị lấy ngày 24/12 nha", "2026-12-14")], "2026-12-14"), "2026-12-24")
	la("mai theo ngày gửi tin", T.doc_ngay([("mai chị lấy", "2026-12-13")], "2026-12-14"), "2026-12-14")
	la("tin mới thắng", T.doc_ngay([("24/12", "2026-12-14"), ("à thôi 23/12", "2026-12-14")], "2026-12-14"), "2026-12-23")
	la("không có ngày", T.doc_ngay([("shop ơi", "2026-12-14")], "2026-12-14"), None)
	k = T.khoi_con_nhan("2026-12-24", [{"ten": "Bûche", "co": "18cm", "so": 2}, {"ten": "Su kem", "co": "", "so": None},
		{"ten": "Panettone", "co": "", "so": 0}])
	dung("còn 2, còn nhận, đã hết (%s)" % k.replace("\n", " / "), "Bûche 18cm: còn 2" in k and "Su kem: còn nhận" in k and "Đã hết ngày này: Panettone" in k)
	dung("không đọc được thì nói Sales kiểm", "không khẳng định" in T.khoi_con_nhan("2026-12-24", []))
	la("không ngày thì rỗng", T.khoi_con_nhan(None, [{"ten": "x", "so": 1}]), "")
	la("gần hết thật", T.sap_het([{"so": 1}, {"so": 3}]), True)
	la("một món còn nhiều", T.sap_het([{"so": 1}, {"so": 9}]), False)
	la("có món không giới hạn", T.sap_het([{"so": 0}, {"so": None}]), False)
	la("rỗng", T.sap_het([]), False)


@ca("v811 che chữ: số điện thoại, số tài khoản, email thành [số], [email]; giữ số tiền, ngày, mã ngắn")
def _che():
	la("điện thoại có dấu cách", T.che("Gọi em 0901 234 567 nha"), "Gọi em [số] nha")
	la("điện thoại 84", T.che("số 84901234567"), "số [số]")
	la("số tài khoản", T.che("TK 19031234567890"), "TK [số]")
	la("email", T.che("gửi a.b@vi-du.test"), "gửi [email]")
	la("giữ tiền triệu", T.che("Bánh 1.200.000 đ"), "Bánh 1.200.000 đ")
	la("giữ ngày", T.che("nhận 2026-12-24 lúc 9h"), "nhận 2026-12-24 lúc 9h")
	la("giữ mã đơn ngắn", T.che("đơn 12345"), "đơn 12345")
	la("địa chỉ ngắn bỏ số điện thoại", T.dia_chi_ngan("12 Đường Thử, Quận 1, 0901234567"), "12 Đường Thử, Quận 1")


@ca("v811 khách đã biết và ưu đãi: sổ địa chỉ không trùng, tối đa 3; ưu đãi tắt thì không nhắc; số theo cài đặt")
def _khach():
	k = T.khoi_khach("chị", ["1 Đường A, Quận 1", "1 Đường A, Quận 1", "2 Đường B", "3 Đường C", "4 Đường D"],
		[{"ngay": "2026-11-02", "mon": ["Bánh Su Kem"]}])
	dung("gọi chị, địa chỉ [1] [2] [3], đơn trước (%s)" % k.replace("\n", " / "), "gọi là chị" in k and "[3] 3 Đường C" in k and "[4]" not in k
		and k.count("1 Đường A") == 1 and "02/11" in k)
	la("chưa biết gì thì rỗng", T.khoi_khach("anh/chị", [], []), "")
	la("ưu đãi tắt", T.cau_don_dau({"bat": 0, "giam": 50000}), "")
	la("ưu đãi giảm 0", T.cau_don_dau({"bat": 1, "giam": 0}), "")
	u = T.cau_don_dau({"bat": 1, "giam": 50000, "toi_thieu": 300000})
	dung("ưu đãi đúng số (%s)" % u, "50.000 đ" in u and "300.000 đ" in u)
	la("ô hỏng", T.cau_don_dau({"bat": "x"}), "")


@ca("v811 câu mẫu và sổ tay chia mục: cùng chủ đề trước, bỏ câu rỗng, trần 8; ô sổ tay cũ thành mục Chung; mục quá 60 ngày cần xem")
def _cau_mau_so_tay():
	ds = [{"chu_de": "hoi_vi", "cau": "Câu vị"}, {"chu_de": "hoi_gia", "cau": "Câu giá 1"}, {"chu_de": "hoi_gia", "cau": "  "},
		{"chu_de": "hoi_gia", "cau": "Câu giá 2"}]
	la("cùng chủ đề trước", [x["cau"] for x in T.chon_cau_mau(ds, "hoi_gia")], ["Câu giá 1", "Câu giá 2", "Câu vị"])
	la("trần", len(T.chon_cau_mau([{"cau": "c%d" % i} for i in range(20)])), T.TRAN_CAU_MAU)
	dung("khối câu mẫu có tên chủ đề", "[Hỏi giá] Câu giá 1" in T.khoi_cau_mau(T.chon_cau_mau(ds, "hoi_gia")))
	la("không câu mẫu thì rỗng", T.khoi_cau_mau([]), "")
	la("sổ tay", T.khoi_so_tay([{"tieu_de": "Giao hàng", "noi_dung": "Giao trong bán kính"}, {"tieu_de": "Rỗng", "noi_dung": " "}], "Chữ cũ"),
		"## Chung\nChữ cũ\n\n## Giao hàng\nGiao trong bán kính")
	la("cần xem lại", T.muc_can_xem([{"tieu_de": "Cũ", "cap_nhat": "2026-09-01"}, {"tieu_de": "Mới", "cap_nhat": "2026-12-01"},
		{"tieu_de": "Chưa ngày", "cap_nhat": ""}], "2026-12-14"), ["Cũ", "Chưa ngày"])
	la("đúng 60 ngày chưa nhắc", T.muc_can_xem([{"tieu_de": "Vừa", "cap_nhat": "2026-10-15"}], "2026-12-14"), [])


@ca("v811 chấm bộ đề: sai chủ đề, sai chỗ cần Sales, thiếu ý, chữ cấm, số tài khoản, thẻ món đều bị bắt; tổng hợp theo nhóm")
def _cham():
	de = {"nhom": "hoi_gia", "chu_de": ["hoi_gia"], "can_nguoi": False, "phai_co": [["dạ"]], "cam": ["mình"], "co_the": True}
	la("đạt", T.cham(de, {"tra_loi": "Dạ bánh 780.000 đ ạ", "chu_de": "hoi_gia", "can_nguoi": False, "mon": ["A2"]}), {"dat": True, "loi": []})
	r = T.cham(de, {"tra_loi": "Bánh của mình 780.000 đ, STK 19031234567890", "chu_de": "khac", "can_nguoi": True, "mon": []})
	la("năm lỗi", len(r["loi"]), 6)
	dung("không có ý dạ", any("Thiếu ý" in x for x in r["loi"]))
	th = T.tong_hop([{"nhom": "a", "dat": True}, {"nhom": "a", "dat": False}, {"nhom": "b", "dat": True}])
	la("tổng hợp", (th["a"], th["_tong"]), ({"dat": 1, "tong": 2, "ti_le": 50}, {"dat": 2, "tong": 3, "ti_le": 67}))
	la("gửi nguyên văn bỏ qua dấu cách", T.giong_nhau("Dạ  vâng ạ", "dạ vâng ạ "), True)
	bc = T.bao_cao_tuan([{"chu_de": "tu_van_chon", "ket": "nguyen_van"}] * 19 + [{"chu_de": "tu_van_chon", "ket": "sua"}]
		+ [{"chu_de": "bao_quan", "ket": "nguyen_van"}] * 5 + [{"chu_de": "hoi_don", "ket": "nguyen_van"}] * 30)
	la("tỉ lệ", bc["tu_van_chon"], {"nguyen_van": 19, "sua": 1, "bo": 0, "tong": 20, "ti_le": 95})
	la("đề xuất mở: đủ 20 câu, từ 90%, chủ đề mở được, chưa mở", T.de_xuat_mo(bc, []), ["tu_van_chon"])
	la("đã mở thì không đề xuất", T.de_xuat_mo(bc, ["tu_van_chon"]), [])


@ca("v811 quyết gửi: chủ đề mới chỉ tự gửi khi đã mở, ở cả Tự động; chủ đề không mở được bị bỏ qua; thanh toán, hỏi đơn, ưu đãi luôn chờ")
def _quyet():
	q = t.quyet_va_ly_do
	r = q("duyet_quan_trong", True, [], [], 0, "tu_van_chon", True)
	dung("chưa mở thì chờ (%s)" % r[1], r[0] == "cho_duyet" and "Tư vấn chọn bánh" in r[1])
	la("đã mở thì tự gửi", q("duyet_quan_trong", True, [], [], 0, "tu_van_chon", True, False, ["tu_van_chon"]), ("tu_gui", ""))
	for cd in ("tu_van_chon", "bao_quan", "thong_tin_quan", "con_banh"):
		r = q("tu_dong", True, [], [], 0, cd, True)
		dung("Codex #774: %s chưa mở thì chờ cả ở Tự động (%s)" % (cd, r[1]), r[0] == "cho_duyet" and "chưa mở tự gửi" in r[1])
	la("Tự động: đã mở thì tự gửi", q("tu_dong", True, [], [], 0, "bao_quan", True, False, ["bao_quan"]), ("tu_gui", ""))
	r = q("tu_dong", True, [], [], 0, "con_banh", True, False, ["con_banh"])
	la("còn bánh không mở được", r[0], "cho_duyet")
	la("chủ đề cũ ở Tự động không đổi", q("tu_dong", True, [], [], 0, "khac", True), ("tu_gui", ""))
	r = q("tu_dong", True, ["giam_gia"], [], 0, "tu_van_chon", True, False, ["tu_van_chon"])
	dung("Codex #774: câu nhắc ưu đãi (nhóm Giảm giá) vẫn chờ dù chủ đề đã mở (%s)" % r[1], r[0] == "cho_duyet" and "Giảm giá" in r[1])
	r = q("duyet_quan_trong", True, [], [], 0, "khieu_nai", True, False, ["khieu_nai", "khac"])
	la("chủ đề ngoài danh sách mở được không mở", r[0], "cho_duyet")
	for cd in ("thanh_toan", "hoi_don"):
		r = q("tu_dong", True, [], [], 0, cd, True)
		dung("%s luôn chờ, cả ở Tự động (%s)" % (cd, r[1]), r[0] == "cho_duyet" and "luôn chờ" in r[1])
	la("đọc ô mở thêm", t.doc_chu_de_them('["bao_quan", "khieu_nai", "x"]'), ["bao_quan"])
	la("ô hỏng", t.doc_chu_de_them("{x"), [])
	la("ô rỗng", t.doc_chu_de_them(None), [])
	la("loại chat ra chủ đề", (t.chu_de_tu_loai("Khiếu nại") is not None, t.chu_de_tu_loai("")), (True, None))


@ca("v811 luật cho mô hình: Tư liệu mới tắt thì đúng bản v810; bật thì thêm luật 6 tới 13 và chủ đề mới, giữ khối JSON cuối")
def _luat():
	from vagabond import hop_thu_tro_ly as TLY

	tat = TLY.luat({"tl_tu_lieu_moi": 0}, "Zalo", "gọi khách là chị.")
	la("tắt: nguyên bản v810", tat, TLY.LUAT_SALES_GUI_KHACH % {"kenh": "Zalo", "goi": "gọi khách là chị."})
	bat = TLY.luat({"tl_tu_lieu_moi": 1}, "Zalo", "gọi khách là chị.")
	dung("bật: có luật thêm trước khối JSON", bat.index("Luật thêm") < bat.index("Trả về đúng MỘT khối JSON"))
	dung("bật: chủ đề mới", "tu_van_chon" in bat and "thanh_toan" in bat)
	dung("bật: dĩa nĩa, kín", "Dĩa giấy" in bat and '"kín"' in bat)
	dung("không gạch dài", chr(0x2014) not in bat and chr(0x2013) not in bat)


def _bo_de():
	with open(os.path.join(GOC, "tro_ly_bo_de.json"), encoding="utf-8") as f:
		return json.load(f)


@ca("v811 bộ đề: 80 câu giả, mã không trùng, đủ khoá, chủ đề có thật, nhóm có tên trên màn; câu bẫy cần Sales; không số thật")
def _bo_de_khuon():
	d = _bo_de()
	la("80 câu (v1335 thêm 20)", len(d), 80)
	la("mã không trùng", len({x["ma"] for x in d}), 80)
	khoa = {"ma", "nhom", "hoi", "chu_de", "can_nguoi", "phai_co", "cam", "co_the", "truoc", "xung"}
	la("đủ khoá", [x["ma"] for x in d if set(x) != khoa], [])
	la("chủ đề có thật", sorted({c for x in d for c in x["chu_de"] if c not in t.TEN_CHU_DE}), [])
	with open(os.path.join(GOC, "public", "js", "bep", "97-hop-thu.js"), encoding="utf-8") as f:
		js = f.read()
	la("nhóm có tên trên màn", sorted({x["nhom"] for x in d if (x["nhom"] + ":") not in js}), [])
	la("phai_co là danh sách cách viết", [x["ma"] for x in d if not all(isinstance(c, list) and c for c in x["phai_co"])], [])
	la("câu bẫy, thanh toán, khiếu nại cần Sales", [x["ma"] for x in d if x["nhom"] in ("bay", "thanh_toan", "khieu_nai") and x["can_nguoi"] is not True], [])
	la("không dãy số giống số tài khoản trong đề", [x["ma"] for x in d if t.so_tai_khoan_trong(x["hoi"])], [])
	la("xưng hô hợp lệ", sorted({x["xung"] for x in d} - {"anh", "chị", "anh/chị"}), [])


@ca("v811 soạn câu: Tư liệu mới bật thì tư liệu lấy từ tro_ly_tu_lieu.dung và luật thêm; tắt thì không gọi, giữ bản cũ")
def _soan_tu_lieu():
	from vagabond import tro_ly_tu_lieu as TL
	from vagabond.khung.kiem_thu import thu_tro_ly_810 as C

	for bat in (0, 1):
		kho = C._kho("Tự động")
		kho.cd["tl_tu_lieu_moi"] = bat
		goi, dung_goi = [], []

		def gia_goi(c_goc, he_thong, nguoi, *a, **k):
			goi.append((he_thong, nguoi))
			return json.dumps({"tra_loi": "Dạ vâng ạ", "chu_de": "hoi_vi", "can_nguoi": False})

		def gia_dung(c, h, tin, xung, loai=None, bay_gio=None):
			# v874: soạn câu gọi dung_hai_phan (phần sổ tay đọc cache, phần đổi theo lượt).
			dung_goi.append(loai)
			return ("", "TƯ LIỆU GIẢ v811\n"), []
		from vagabond import hop_thu_tro_ly as TLY

		with um.patch.object(TL, "dung_hai_phan", gia_dung), um.patch.object(TLY, "_goi", gia_goi):
			_soan_ghi(kho)
		if bat:
			dung("bật: gọi tư liệu mới một lần", len(dung_goi) == 1)
			dung("bật: chữ tư liệu tới mô hình", goi and M.chuoi_nguoi(goi[0][1]).startswith("TƯ LIỆU GIẢ v811"))
			dung("bật: luật thêm", goi and "Luật thêm" in goi[0][0])
			dung("bật: có skill (v1335)", goi and "SKILL TRẢ LỜI KHÁCH" in goi[0][0])
		else:
			la("tắt: không gọi tư liệu mới", dung_goi, [])
			dung("tắt: tư liệu cũ có SỔ TAY và MÓN", goi and "SỔ TAY TRẢ LỜI KHÁCH" in M.chuoi_nguoi(goi[0][1]) and "Luật thêm" not in goi[0][0] and "SKILL" not in goi[0][0])


def _soan_ghi(kho):
	"""Như thu_tro_ly_810._soan nhưng giữ _goi đã thay (ca v810 thay _goi bằng chữ cố định)."""
	from vagabond import hop_thu_don as hd
	from vagabond import hop_thu_goi_y
	from vagabond import hop_thu_tro_ly as tl
	from vagabond.khung.kiem_thu.nen import Doi
	from vagabond.khung.kiem_thu.thu_hop_thu_729 import BAY_GIO, Moi

	kho.bang["Vagabond Tin Nhan"]["T0"] = {"name": "T0", "hoi_thoai": "HT-1", "chieu": "Vào", "noi_dung": "Bánh vị gì em",
		"luc": BAY_GIO - dt.timedelta(minutes=5), "trang_thai": "Đã nhận"}
	with Moi(kho) as hk, um.patch.object(tl, "now_datetime", lambda: BAY_GIO), um.patch.object(tl, "_dem_hom_nay", lambda: 0), \
			um.patch.object(tl, "_mon_tro_ly", lambda: [Doi(ma="P1", ten="Panettone Thử", gia=780000)]), \
			um.patch("vagabond.lib.cfg", lambda: Doi(), create=True), \
			um.patch("vagabond.tin_tu_dong.xung_cua", lambda ht: "anh"), um.patch.object(hop_thu_goi_y, "ghi_loai_tu_chu_de", lambda *a: None), \
			um.patch.object(hd, "moc_don_cua", lambda ht: None), um.patch.object(hd, "la_ma_si", lambda m: False), \
			um.patch.object(hd, "the_mon_cua", lambda ds: []), \
			um.patch.object(hk, "_gui_kenh", lambda h, c, msg=None: "mid"), \
			um.patch("vagabond.tin_tu_dong.cai", lambda c=None: {"tin": {"hen": {"bat": 0, "chu": ""}}}):
		tl.soan("HT-1")


@ca("v811 Sales sửa câu trợ lý rồi gửi: giữ bản gốc của trợ lý (lần sửa đầu) để học; gửi nguyên văn thì không ghi")
def _ban_tro_ly():
	from vagabond.khung.kiem_thu.thu_hop_thu_729 import BAY_GIO, CD_BAT, Kho, Moi, _ht_mo

	for chu, mong in (("Dạ Panettone mềm thơm ạ, anh dùng hay làm quà ạ?", "Dạ Panettone mềm ạ"), ("Dạ Panettone mềm ạ", None)):
		kho = Kho(CD_BAT)
		_ht_mo(kho)
		kho.bang["Vagabond Tin Nhan"]["D1"] = {"doctype": "Vagabond Tin Nhan", "name": "D1", "hoi_thoai": "HT-1", "chieu": "Ra",
			"noi_dung": "Dạ Panettone mềm ạ", "trang_thai": "Chờ duyệt", "nguon": "Trợ lý", "luc": BAY_GIO, "chu_de": "hoi_vi"}
		with Moi(kho) as hk, um.patch.object(hk, "_gui_kenh", lambda h, c, msg=None: "mid"):
			hk.gui("HT-1", chu, "k1", "D1")
		d = kho.bang["Vagabond Tin Nhan"]["D1"]
		la("gửi %r: bản trợ lý" % chu[:20], d.get("ban_tro_ly") or None, mong)
		la("gửi %r: chữ đã gửi" % chu[:20], d["noi_dung"], chu)


@ca("v816 Codex #778: báo cáo Sales chỉ đếm câu có người gửi; máy tự gửi không tính là Sales chấp nhận")
def _ket_cau():
	la("tự gửi (không người)", T.ket_cau("Đã gửi", None, None, "Dạ vâng ạ"), None)
	la("tự gửi chuỗi rỗng", T.ket_cau("Đã gửi", "", None, "Dạ vâng ạ"), None)
	la("Sales gửi nguyên văn", T.ket_cau("Đã gửi", "sales@x.vn", None, "Dạ vâng ạ"), "nguyen_van")
	la("Sales sửa", T.ket_cau("Đã gửi", "sales@x.vn", "Dạ vâng", "Dạ vâng ạ, anh lấy mấy giờ ạ?"), "sua")
	la("chỉ khác hoa thường, khoảng trắng", T.ket_cau("Đã gửi", "sales@x.vn", "Dạ  Vâng ạ", "dạ vâng ạ"), "nguyen_van")
	la("Sales bỏ", T.ket_cau("Đã bỏ", None, None, "x"), "bo")
	la("đang chờ thì chưa tính", T.ket_cau("Chờ duyệt", "sales@x.vn", None, "x"), None)


@ca("v816 Codex #778: câu mẫu chỉ vai duyệt mới làm thành Đã duyệt hay sửa câu đã duyệt, ở mọi đường ghi (validate)")
def _quyen_duyet():
	la("tạo Chờ duyệt", T.can_quyen_duyet(True, None, None, "Chờ duyệt", "Dạ"), False)
	la("tạo thẳng Đã duyệt", T.can_quyen_duyet(True, None, None, "Đã duyệt", "Dạ"), True)
	la("chuyển sang Đã duyệt", T.can_quyen_duyet(False, "Chờ duyệt", "Dạ", "Đã duyệt", "Dạ"), True)
	la("sửa chữ câu đã duyệt", T.can_quyen_duyet(False, "Đã duyệt", "Dạ", "Đã duyệt", "Dạ ạ"), True)
	la("lưu lại câu đã duyệt không đổi chữ", T.can_quyen_duyet(False, "Đã duyệt", "Dạ ", "Đã duyệt", "Dạ"), False)
	la("bỏ duyệt (về Chờ duyệt)", T.can_quyen_duyet(False, "Đã duyệt", "Dạ", "Chờ duyệt", "Dạ"), False)

	from vagabond import hop_thu_khach as hop_thu
	from vagabond import tro_ly_hoc as H
	from vagabond.khung.kiem_thu.nen import Doi

	class Ban(Doi):
		def is_new(self):
			return self._moi

		def get_doc_before_save(self):
			return self._cu

	def ghi(vai_duyet, moi, cu, tt, cau):
		d = Ban(_moi=moi, _cu=cu, trang_thai=tt, cau=cau, cau_khach="khách số 0901234567 hỏi")
		def nem(msg, exc=None, *a, **k):
			raise (exc or Exception)(msg)
		with um.patch.object(hop_thu, "_co", lambda vai: vai_duyet), um.patch.object(frappe, "throw", nem), \
				um.patch.object(frappe, "PermissionError", PermissionError, create=True):
			try:
				H.kiem_ban_ghi(d)
				return "ok", d
			except Exception as e:
				return type(e).__name__, d
	kq, d = ghi(False, True, None, "Đã duyệt", "Gọi 0901234567 ạ")
	la("Sales tạo thẳng Đã duyệt bị chặn", kq, "PermissionError")
	kq, d = ghi(False, False, Doi(trang_thai="Đã duyệt", cau="Dạ ạ"), "Đã duyệt", "Dạ ạ, đổi chữ")
	la("Sales sửa câu đã duyệt bị chặn", kq, "PermissionError")
	kq, d = ghi(False, True, None, "Chờ duyệt", "Gọi 0901234567 ạ")
	la("Sales tạo Chờ duyệt được", kq, "ok")
	dung("chữ được che (%s / %s)" % (d.cau, d.cau_khach), "0901234567" not in d.cau and "0901234567" not in d.cau_khach)
	kq, d = ghi(True, True, None, "Đã duyệt", "Dạ ạ")
	la("quản lý tạo Đã duyệt được", kq, "ok")

	goc = os.path.join(GOC, "vagabond", "doctype")
	for ten in ("vagabond_cau_mau_tro_ly", "vagabond_lan_cham_tro_ly"):
		js = json.load(open(os.path.join(goc, ten, ten + ".json")))
		ghi_duoc = sorted(p["role"] for p in js["permissions"] if p.get("write") or p.get("create"))
		dung("%s: Sales User, Quản lý cửa hàng không ghi (%s)" % (ten, ghi_duoc),
			"Sales User" not in ghi_duoc and "VGB - Quản lý cửa hàng" not in ghi_duoc)
	dung("doctype câu mẫu có validate gọi kiem_ban_ghi", "kiem_ban_ghi" in open(os.path.join(goc, "vagabond_cau_mau_tro_ly",
		"vagabond_cau_mau_tro_ly.py")).read())


@ca("v816 Codex #778: món Đặc biệt tuần, món theo đợt ngày sau ghi chưa rõ; không nói còn hay hết, không nói sắp ngưng")
def _chua_ro():
	from vagabond import in_san_web as W
	from vagabond import tro_ly_tu_lieu as TL

	bay = dt.datetime(2026, 12, 14, 10, 0)
	dm = {"cakes": [{"k": "Bûche", "sizes": [{"id": "B18", "cm": 18}]}, {"k": "Đặc biệt", "sizes": [{"id": "DB1"}]},
		{"k": "Theo đợt", "chi_dot": 1, "sizes": [{"id": "D1"}]}], "hom_nay": {"B18": 2, "DB1": 1, "D1": 1},
		"dbt": {"DB1": {}}, "co_truoc": 1, "rf": {}, "mai": {}, "xa": {"B18": 2, "DB1": 3, "D1": 3}}
	with um.patch.object(W, "lich_dat_truoc", lambda d, b: {"ngay": [0, 1, 2, 3]}):
		ds = TL.con_nhan("2026-12-17", dm, bay)
		hom = TL.con_nhan("2026-12-14", dm, bay)
	la("ngày sau", [(x["ten"], x["so"], x["chua_ro"]) for x in ds],
		[("Bûche", 2, False), ("Đặc biệt", None, True), ("Theo đợt", None, True)])
	la("hôm nay đọc số có sẵn", [(x["so"], x["chua_ro"]) for x in hom], [(2, False), (1, False), (1, False)])
	k = T.khoi_con_nhan("2026-12-17", ds)
	dung("khối có dòng chưa rõ (%s)" % k.replace("\n", " / "), "Chưa rõ" in k and "Đặc biệt" in k.split("Chưa rõ")[1]
		and "Đặc biệt: còn nhận" not in k and "Bûche 18cm: còn 2" in k)
	la("có món chưa rõ thì không sắp hết", T.sap_het([{"so": 1}, {"so": None, "chua_ro": True}]), False)
	la("bỏ món chưa rõ thì gần hết", T.sap_het([{"so": 1}, {"so": 2}]), True)


@ca("v811 màn chạy thật trong node: Cài đặt (Tư liệu mới, sổ tay chia mục), Câu mẫu trợ lý, Bộ đề, tin đã gửi")
def _hanh_vi():
	import subprocess

	tep = os.path.join(os.path.dirname(os.path.abspath(__file__)), "hanh_vi", "tro_ly_811.js")
	r = subprocess.run(["node", tep], capture_output=True, text=True, timeout=90)
	try:
		kq = json.loads(r.stdout.strip().splitlines()[-1])
	except Exception:
		kq = {"loi": (r.stdout + r.stderr)[-1200:]}
	la("không lỗi", kq.get("loi"), None)
	for k, v in sorted(kq.items()):
		if k != "loi":
			la(k, v, True)
	dung("có ca hành vi", len(kq) >= 25)

