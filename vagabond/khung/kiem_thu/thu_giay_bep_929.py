from vagabond.danh_ba_o import bo_cuc
# -*- coding: utf-8 -*-
"""v929 In giấy cho bếp (anh Việt 21/12/2026).

Bếp ghi giấy, chụp gửi quản lý, máy nhập. Năm mẫu A4 in ngay từ app, theo dữ
liệu mới nhất. Ca kiểm phép dựng HTML (THUẦN) và màn chạy thật trong node.
Mã, tên dưới đây là GIẢ cùng dạng.
"""

from vagabond.khung.kiem_thu.nen import ca, dung, gia_lap, la

gia_lap()

from vagabond import giay_bep_thuan as g  # noqa: E402


@ca("v929 tên gọn: bỏ mã dính đầu tên, chữ BTP đầu tên, khoảng trắng thừa")
def _ten():
	la("mã dính đầu", g.ten_gon("BTPB90180 BTP Bailey Glaze"), "Bailey Glaze")
	la("mã có khoảng đầu", g.ten_gon(" BTPB90215 BTP Compote Pomelo, Bưởi"), "Compote Pomelo, Bưởi")
	la("chữ BTP", g.ten_gon("BTP  Dough   Croissant"), "Dough Croissant")
	la("không có BTP giữ nguyên", g.ten_gon("Neutral gel"), "Neutral gel")
	la("rỗng", g.ten_gon(None), "")
	la("nguyên liệu bỏ quy cách", g.ten_nguyen_lieu("Bột mì số 13, Bao 25 kg, Hãng X"), "Bột mì số 13")


@ca("v929 nhóm in danh mục: nhân trước kem, crumble trước cream, mã BTPN là Lab, lạ thì vào Mứt")
def _nhom():
	la("Nhân kem là nhân", g.nhom_cua("BTPB1", "BTP Nhân kem Cherry"), "N")
	la("Crunchy (Crumble butter)", g.nhom_cua("BTPB1", "BTP Crunchy ( CRUMBLE BUTTER )"), "G")
	la("Dough", g.nhom_cua("BTPB1", "BTP Dough Brioche"), "D")
	la("Men tự nhiên", g.nhom_cua("BTPB1", "BTP Men tự nhiên"), "D")
	la("Sponge", g.nhom_cua("BTPB1", "BTPB90239 BTP Pistachio Sponge, bông lan"), "C")
	la("Ganache", g.nhom_cua("BTPB1", "BTP Matcha ganache"), "K")
	la("Xốt", g.nhom_cua("BTPB1", "BTP Xốt Phô Mai"), "N")
	la("BTPN là Lab dù tên có Sauce", g.nhom_cua("BTPN90001", "BTP Sauce Cherry, Túi 620gr"), "L")
	la("lạ vào Mứt", g.nhom_cua("BTPB1", "BTP Thịt dứa"), "M")
	la("chữ 'men' trong từ khác không phải dough", g.nhom_cua("BTPB1", "BTP Lemon curd cream"), "K")


@ca("v929 chỉ bán thành phẩm gram đang dùng; bỏ mã cấp theo cái, mã quy đổi trứng, mã ngưng")
def _loc():
	dung("BTPB gram", g.la_btp_can("BTPB90001", "BTP Cốt", "Gram", 0))
	dung("BTPN gram", g.la_btp_can("BTPN90001", "BTP Sauce", "Gram", 0))
	dung("không: cấp 2 theo cái", not g.la_btp_can("BTPB90207", "BTP CAP2 Bánh X", "PCS", 0))
	dung("không: mã ngưng", not g.la_btp_can("BTPB90001", "BTP Cốt", "Gram", 1))
	dung("không: quy đổi trứng", not g.la_btp_can("BTPB90226", "BTP Lòng trắng trứng NVLT90041 chiếm 36gr", "Gram", 0))
	# Tên theo khuôn v994: mã nguyên liệu không còn trong tên, "hạnh nhân" có chữ nhân.
	dung("không: quy đổi trứng, tên mới", not g.la_btp_can("BTPB90226", "Egg white, lòng trắng trứng (1 quả 36 gram)", "Gram", 0))
	dung("có: túi 40 gram không phải quy đổi trứng", g.la_btp_can("BTPN90014", "Jasmine tea blend, trà lài trộn (túi 40 gram)", "Gram", 0))
	la("nhóm in theo tên song ngữ", [g.nhom_cua("BTPB1", t) for t in ("Almond biscuit, bông lan hạnh nhân", "Almond cream, kem hạnh nhân",
		"Matcha sablé, bánh quy bơ matcha", "Ladyfinger, bánh sâm panh", "Canelé batter, bột canelé", "Fruit puff tart shell, đế tart ngàn lớp",
		"Tiramisu cream filling, nhân kem tiramisu", "Raspberry gel, gel mâm xôi")], ["C", "K", "C", "C", "D", "C", "N", "M"])
	la("dòng công thức: BTP in cả tên Việt, nguyên liệu vẫn bỏ quy cách", g.ten_dong_in([{"ma": "BTPB90001", "ten": "White crumble, crumble trắng"},
		{"ma": "NVLT90001", "ten": "Bột mì, bao 25kg"}]), ["White crumble, crumble trắng", "Bột mì"])
	dung("không: mã NBTP", not g.la_btp_can("NBTP90009", "BTP Cấp 1", "Gram", 0))
	dung("không: mã lạ có hậu tố", not g.la_btp_can("BTPB90001X", "BTP Cốt", "Gram", 0))


@ca("v929 số in kiểu Việt: chấm nghìn, phẩy lẻ, bỏ số 0 thừa")
def _so():
	la("nghìn", g.so_vn(1156), "1.156")
	la("lẻ", g.so_vn(1584.5), "1.584,5")
	la("lẻ nhỏ", g.so_vn(0.2333), "0,23")
	la("không", g.so_vn(0), "0")
	la("triệu", g.so_vn(1234567), "1.234.567")
	la("chuỗi hỏng", g.so_vn("x"), "")


DS = [
	{"ma": "BTPB90003", "ten": "BTP Mứt dứa"},
	{"ma": "BTPB90001", "ten": "BTPB90001 BTP Cốt vani"},
	{"ma": "BTPB90002", "ten": "BTP Almond sponge"},
	{"ma": "BTPN90001", "ten": "BTP Sauce Cherry, Túi 620gr"},
	{"ma": "BTPB90009", "ten": "BTP <b>Kem</b> & cream"},
]


@ca("v929 danh mục: đủ mọi mã, xếp theo nhóm rồi tên A-Z, đếm đúng, chữ được thoát, có lệnh in")
def _danh_muc():
	nhom = g.sap_danh_muc(DS)
	la("thứ tự nhóm", [x[0] for x in nhom], ["C", "K", "M", "L"])
	la("nhóm cốt A-Z", [d["ma"] for d in nhom[0][2]], ["BTPB90002", "BTPB90001"])
	h = g.html_danh_muc(DS, "21/12/2026")
	for d in DS:
		dung("có mã " + d["ma"], ">%s<" % d["ma"] in h)
	dung("đếm 5 BTP", "5 BTP đang có công thức" in h)
	dung("ngày in", "in ngày 21/12/2026" in h)
	dung("thoát chữ", "<b>Kem</b>" not in h and "&lt;b&gt;Kem&lt;/b&gt; &amp; cream" in h)
	la("gọi in một lần", h.count("window.print()"), 1)


BTP = [
	{"ma": "BTPB90001", "ten": "BTP Cốt vani", "dong": [
		{"ma": "NVLT90001", "ten": "Bột mì số 8, Bao 25 kg", "sl": 400, "dvt": "Gram"},
		{"ma": "NVLT90041", "ten": "Trứng gà tươi, 60 gr", "sl": 0.2333, "dvt": "Quả"},
		{"ma": "BTPB90002", "ten": "BTP Almond sponge", "sl": 1584.5, "dvt": "Gram"}]},
	{"ma": "BTPB90003", "ten": "BTP <Mứt>", "dong": []},
]


NVL = [
	{"ma": "NVLT90001", "ten": "Bột mì số 8, Bao 25 kg, Hãng X"},
	{"ma": "NVLT90002", "ten": "Bột mì số 8, Bao 1 kg, Hãng Y"},
	{"ma": "NVLT90003", "ten": "Trái Bơ, Avocado"},
	{"ma": "NVLT90004", "ten": "Bơ lạt, Khối 1 kg"},
	{"ma": "NVLT90005", "ten": "Dark chocolate 70%, Túi 1 kg"},
	{"ma": "NVLT90006", "ten": "Bột cacao, Túi 1 kg"},
	{"ma": "NVLT90007", "ten": "Muối <hồng>"},
]


@ca("v929 danh mục nguyên liệu: nhóm theo tên (trái bơ khác bơ lạt, bột cacao vào chocolate), trùng tên gọn thì in tên đủ, chữ được thoát")
def _danh_muc_nvl():
	la("trái bơ là trái cây", g.nhom_nvl("Trái Bơ, Avocado"), "T")
	la("bơ lạt là bơ sữa", g.nhom_nvl("Bơ lạt, Khối 1 kg"), "S")
	la("bột cacao là chocolate", g.nhom_nvl("Bột cacao"), "C")
	la("bột mì là bột", g.nhom_nvl("Bột mì số 8"), "B")
	la("lạ thì vào khác", g.nhom_nvl("Muối"), "K")
	nhom = dict((k, [d["ten"] for d in ds]) for k, _t, ds in g.sap_danh_muc_nvl(NVL))
	la("trùng tên gọn thì in tên đủ", nhom["B"], ["Bột mì số 8, Bao 1 kg, Hãng Y", "Bột mì số 8, Bao 25 kg, Hãng X"])
	la("không trùng thì tên gọn", nhom["S"], ["Bơ lạt"])
	h = g.html_danh_muc_nvl(NVL, "21/12/2026")
	for d in NVL:
		dung("có mã " + d["ma"], ">%s<" % d["ma"] in h)
	dung("đếm 7", "7 nguyên liệu" in h)
	dung("luật không viết tắt", "không viết tắt" in h)
	dung("thoát chữ", "&lt;hồng&gt;" in h and "<hồng>" not in h)
	la("gọi in một lần", h.count("window.print()"), 1)
	dung("có trong LOAI_MAU", "danh_muc_nvl" in g.LOAI_MAU)


@ca("v1092 danh mục nguyên liệu chỉ in mã chung: mã theo hãng đã gom không thành dòng riêng")
def _danh_muc_ma_chung():
	ds = [{"ma": "NVLT90011", "ten": "Bơ thử, Hãng X"}, {"ma": "NVLT90010", "ten": "Bơ thử"},
		{"ma": "NVLT90012", "ten": "Bơ thử, Hãng Y"}, {"ma": "NVLT90021", "ten": "Kem thử, Hãng X"}, {"ma": "NVLT90031", "ten": "Mứt thử, Hãng X"},
		{"ma": "NVLT90040", "ten": "Muối thử"}]
	ve = {"NVLT90011": "NVLT90010", "NVLT90012": "NVLT90010", "NVLT90021": "NVLT90020", "NVLT90031": "NVLT90030"}
	ra = g.gom_ma_chung(ds, ve, {"NVLT90010": "Bơ thử", "NVLT90020": "Kem thử"})
	la("ba mã bơ còn một dòng mã chung; kem chỉ có mã hãng thì hiện mã chung; mã chung đang ngừng thì giữ mã hãng",
		sorted((d["ma"], d["ten"]) for d in ra),
		[("NVLT90010", "Bơ thử"), ("NVLT90020", "Kem thử"), ("NVLT90031", "Mứt thử, Hãng X"), ("NVLT90040", "Muối thử")])
	h = g.html_danh_muc_nvl(ra, "27/12/2026")
	dung("tờ in đếm 4 nguyên liệu, không còn mã theo hãng", "4 nguyên liệu" in h and "NVLT90011" not in h and "NVLT90012" not in h)
	la("không có mã gom thì giữ nguyên", g.gom_ma_chung(ds[:2], {}, {}), ds[:2])


@ca("v929 phiếu cân mẻ in sẵn: mỗi món đủ số tờ, có ô Bếp, không hỏi kho, luật 3 lần cân, số công thức đúng")
def _in_san():
	h = g.html_can_me_in_san(BTP, 3)
	la("2 món x 3 tờ", h.count('<div class="trang">'), 6)
	dung("không còn ô hỏi kho (bếp hiểu nhầm là tờ giao hàng, 01/01/2027)", "Nhập kho" not in h)
	la("ô Bếp mỗi tờ", h.count('<td class="n">Bếp</td>'), 6)
	la("luật 3 lần cân ở mọi tờ, hết câu mỗi mẻ một tờ", (h.count("Mỗi món chỉ cân 3 lần"), "Mỗi mẻ BTP làm là một tờ" in h), (6, False))
	la("đầu tờ ghi đang cân lần mấy", [h.count("<b>Lần cân %d trên 3</b>" % i) for i in (1, 2, 3)], [2, 2, 2])
	dung("số công thức", ">400 gram<" in h and ">1.584,5 gram<" in h and ">0,23 quả<" in h)
	dung("dòng BTP ghi mã", "Almond sponge <small>(mã BTPB90002)</small>" in h)
	dung("tên nguyên liệu gọn", ">Bột mì số 8<" in h)
	dung("thoát tên", "&lt;Mứt&gt;" in h and "<Mứt>" not in h)
	la("mã in to đủ", h.count('<span class="mato">BTPB90001</span>'), 3)
	la("không in quá 3 tờ cân một món", g.html_can_me_in_san(BTP[:1], 9).count('<div class="trang">'), 3)
	la("số tờ 0 thành 1", g.html_can_me_in_san(BTP[:1], 0).count('<div class="trang">'), 1)
	la("gọi in một lần", h.count("window.print()"), 1)


@ca("v929 phiếu in sẵn (Codex #909): hai dòng trùng tên gọn thì in tên đủ; ghi chú dòng công thức in sẵn, được thoát")
def _in_san_ro():
	btp = [{"ma": "BTPB90001", "ten": "BTP Cốt vani", "dong": [
		{"ma": "NVLT90001", "ten": "Bột mì số 8, Bao 25 kg, Hãng X", "sl": 300, "dvt": "Gram"},
		{"ma": "NVLT90002", "ten": "Bột mì số 8, Bao 1 kg, Hãng Y", "sl": 100, "dvt": "Gram"},
		{"ma": "NVLT90041", "ten": "Trứng gà tươi", "sl": 2, "dvt": "Quả", "note": "chỉ lấy <lòng trắng>"},
		{"ma": "NVLT90005", "ten": "Đường cát, Bao 50 kg", "sl": 80, "dvt": "Gram", "note": "  "}]}]
	la("tên in từng dòng", g.ten_dong_in(btp[0]["dong"]),
		["Bột mì số 8, Bao 25 kg, Hãng X", "Bột mì số 8, Bao 1 kg, Hãng Y", "Trứng gà tươi", "Đường cát"])
	h = g.html_can_me_in_san(btp, 1)
	dung("hai bột mì in tên đủ", ">Bột mì số 8, Bao 25 kg, Hãng X<" in h and ">Bột mì số 8, Bao 1 kg, Hãng Y<" in h)
	dung("ghi chú in sẵn, thoát chữ", '<small class="note">chỉ lấy &lt;lòng trắng&gt;</small>' in h)
	la("ghi chú trắng không in", h.count('class="note"'), 1)


@ca("v1048 phiếu cân mẻ in sẵn: ô ★ có số mẻ ra của công thức để so với cân thật; thiếu số, khác gram, phiếu trống thì giữ ô cũ")
def _me_cong_thuc_1048():
	def _in(**them):
		return g.html_can_me_in_san([dict(BTP[0], **them)], 1)
	h = _in(me=1220.5, dvt="Gram")
	hang = h[h.index("★ Cân phần dùng được"):]
	hang = hang[:hang.index("</tr>")]
	dung("số công thức nằm đúng ô ★", "Công thức một mẻ: <b>1.220,5 gram</b>" in hang)
	dung("nhiều mẻ thì ghi tổng", "Làm nhiều mẻ thì ghi tổng" in hang)
	dung("bỏ số ví dụ để không lẫn", "vd 3.450" not in hang)
	dung("nhắc ghi số cân thật", "ghi số cân thật bên dưới" in hang)
	la("chỉ in một lần, không thêm dòng", (h.count("Công thức một mẻ: <b>"), h.count("★ Cân phần dùng được")), (1, 1))
	for ten, them in (("không có số", {}), ("số 0", {"me": 0, "dvt": "Gram"}), ("số trống", {"me": None}), ("đếm cái", {"me": 6, "dvt": "PCS"})):
		h = _in(**them)
		dung(ten + ": giữ ô cũ", "Công thức một mẻ: <b>" not in h and "vd 3.450" in h)
	dung("phiếu trống không đổi", "Công thức một mẻ: <b>" not in g.html_can_me_trong(1))


@ca("v929 bốn mẫu tĩnh có ô vàng bắt buộc và gọi in đúng một lần")
def _tinh():
	for ten, mau, can in (("cân mẻ trống", g.MAU_CAN_ME, "MỘT MẺ RA ĐƯỢC"), ("sổ lệnh", g.MAU_SO_LENH, "LÀM XONG"),
			("sổ kho", g.MAU_SO_KHO, "Bữa ăn nhân viên"), ("xuất event", g.MAU_XUAT_EVENT, "Dư trả lại kho")):
		h = g.html_tinh(mau)
		dung(ten + " có " + can, can in h)
		la(ten + " gọi in một lần", h.count("window.print()"), 1)
		dung(ten + " không em dash", "\u2014" not in h and "\u2013" not in h)


@ca("v929 phiếu xuất event: ô tên event, ngày, mã đơn; ba phần món, nguyên liệu lấy ra, dư trả kho; loại có trong LOAI_MAU")
def _event():
	h = g.MAU_XUAT_EVENT
	for o in ("Tên event, khách:", "Ngày tổ chức:", "Mã đơn event (nếu Sales báo):", "1. Món làm cho event",
			"2. Nguyên liệu lấy ra để làm", "3. Dư trả lại kho", "Lấy từ kho"):
		dung("có " + o, o in h)
	la("phần 1 đủ 7 dòng trống, phần 2 đủ 12, phần 3 đủ 4", h.count('<td class="stt">'), 7 + 12 + 4 + 2)
	dung("có trong LOAI_MAU", "xuat_event" in g.LOAI_MAU)


@ca("v929 ô mã từ app: JSON danh sách, một mã, rỗng, trùng thì bỏ trùng giữ thứ tự")
def _ma():
	la("JSON", g.doc_danh_sach_ma('["BTPB90001","BTPB90003","BTPB90001"]'), ["BTPB90001", "BTPB90003"])
	la("một mã", g.doc_danh_sach_ma("BTPB90001"), ["BTPB90001"])
	la("rỗng", g.doc_danh_sach_ma(""), [])
	la("None", g.doc_danh_sach_ma(None), [])
	la("list", g.doc_danh_sach_ma(["A", " ", "B"]), ["A", "B"])
	la("JSON hỏng thành một chuỗi", g.doc_danh_sach_ma("[abc"), ["[abc"])


@ca("v929 máy soạn từ Yêu cầu sản xuất: bung công thức lồng nhau, cộng dồn hai món, món không công thức, công thức tự gọi vòng")
def _bung_ycsx():
	bom = {
		"BAEN90001": {"me": 1, "dong": [{"ma": "BTPB90207", "sl": 1}, {"ma": "NVLT90001", "sl": 30}]},
		"BAEN90002": {"me": 2, "dong": [{"ma": "BTPB90022", "sl": 100}]},
		"BTPB90207": {"me": 1, "dong": [{"ma": "BTPB90022", "sl": 150}, {"ma": "BTPB90077", "sl": 200}]},
		"BTPB90022": {"me": 282, "dong": [{"ma": "BTPB90059", "sl": 20}, {"ma": "NVLT90002", "sl": 200}]},
		"BTPB90059": {"me": 6000, "dong": [{"ma": "NVLT90003", "sl": 1000}]},
		"BTPB90901": {"me": 10, "dong": [{"ma": "BTPB90902", "sl": 10}]},
		"BTPB90902": {"me": 10, "dong": [{"ma": "BTPB90901", "sl": 10}]},
	}
	can, khong = g.bung_ycsx({"BAEN90001": 4, "BAEN90002": 6, "BAEN90099": 3, "BAEN90098": 0}, bom)
	la("cấp 2 theo cái", can["BTPB90207"]["can"], 4.0)
	la("kem: 4 x 150 qua cấp 2 + 6 x 100 / 2", round(can["BTPB90022"]["can"], 6), 900.0)
	la("cốt chỉ từ cấp 2", can["BTPB90077"]["can"], 800.0)
	la("gelatine tầng ba tính theo mẻ kem", round(can["BTPB90059"]["can"], 4), round(900 * 20 / 282, 4))
	la("kem ghi đủ hai món dùng tới", sorted(can["BTPB90022"]["mon"]), ["BAEN90001", "BAEN90002"])
	dung("nguyên liệu không vào danh sách", not any(m.startswith("NVLT") for m in can))
	la("món không có công thức, bỏ món số lượng 0", khong, ["BAEN90099"])
	can2, _ = g.bung_ycsx({"BTPB90901": 1}, bom)
	dung("công thức tự gọi vòng vẫn dừng", can2["BTPB90901"]["can"] > 0 and len(can2) == 2)
	la("rỗng", g.bung_ycsx({}, bom), ({}, []))
	# Codex #919: phiếu đặt thẳng một BTP (1.000 g kem) thì chính BTP đó vào danh sách, cộng với phần đến từ bánh.
	can3, khong3 = g.bung_ycsx({"BTPB90022": 1000, "BAEN90002": 6, "BTPB90555": 50}, bom)
	la("BTP đặt thẳng: 1.000 + 6 x 100 / 2", round(can3["BTPB90022"]["can"], 6), 1300.0)
	la("BTP đặt thẳng ghi chính nó là món dùng tới", sorted(can3["BTPB90022"]["mon"]), ["BAEN90002", "BTPB90022"])
	la("tầng con của BTP đặt thẳng vẫn bung", round(can3["BTPB90059"]["can"], 4), round(1300 * 20 / 282, 4))
	la("BTP đặt thẳng chưa công thức vào danh sách thiếu, không vào danh sách cần", (khong3, "BTPB90555" in can3), (["BTPB90555"], False))


@ca("v929 máy soạn từ Yêu cầu sản xuất: chia chắc làm / lượng nhỏ đúng ngưỡng 30%, danh sách in đủ ba phần, chữ được thoát; phiếu trống đủ tờ")
def _ycsx_in():
	ds = [{"ma": "BTPB90001", "ten": "BTP Kem <thử>", "me": 1000, "can": 300},
		{"ma": "BTPB90002", "ten": "BTP Cốt thử", "me": 1000, "can": 299.9},
		{"ma": "BTPB90003", "ten": "BTP Mứt thử", "me": 0, "can": 5}]
	chac, nho = g.chia_ycsx(ds)
	la("đúng 30% là chắc làm, mẻ 0 không chia được cũng in", [b["ma"] for b in chac], ["BTPB90001", "BTPB90003"])
	la("dưới 30% là lượng nhỏ", [b["ma"] for b in nho], ["BTPB90002"])
	la("xếp theo nhóm bếp: cốt trước kem trước mứt", [b["ma"] for b in g.sap_ycsx(ds)], ["BTPB90002", "BTPB90001", "BTPB90003"])
	ht = g.html_so_kho_ycsx("22/12/2026", 7, 42, chac, nho, ["Bánh <Noel> thử"])
	for c in ("ngày 22/12/2026", "7 phiếu Yêu cầu sản xuất (42 món)", "Kem &lt;thử&gt;", "Bánh &lt;Noel&gt; thử",
			"3a. Cần nhiều", "3b. Lượng nhỏ", "Món trên phiếu chưa có công thức", "Tồn trong tủ (gram)", "Làm hôm nay",
			"1. Hàng huỷ", "2. Dùng nội bộ", "Món đếm theo tin Zalo"):
		dung("danh sách có " + c, c in ht)
	dung("không còn chữ chưa thoát", "<thử>" not in ht and "<Noel>" not in ht)
	la("gọi in một lần", ht.count("window.print"), 1)
	rong = g.html_so_kho_ycsx("22/12/2026", 0, 0, [], [], [])
	dung("ngày không có phiếu có câu chữ", "Không có bán thành phẩm nào cần cân" in rong)
	dung("Sổ kho gộp vẫn đủ 10 dòng theo tin Zalo", rong.count('<td class="stt">10</td>') >= 1)
	than = lambda ht: ht[ht.index("<body>"):ht.index("<h2>3.")]
	la("Sổ kho gộp: phần 1, 2 giữ nguyên", than(rong), than(g.MAU_SO_KHO) + '<div style="page-break-before:always"></div>')
	tr = g.html_can_me_trong(3)
	la("phiếu trống 3 tờ: 2 ngắt trang", tr.count("page-break-after:always"), 2)
	la("phiếu trống 3 tờ: 3 ô mẻ ra", tr.count("MỘT MẺ RA ĐƯỢC"), 3 * g.MAU_CAN_ME.count("MỘT MẺ RA ĐƯỢC"))
	la("phiếu trống gọi in một lần", tr.count("window.print"), 1)
	la("phiếu trống kẹp số tờ", g.html_can_me_trong(99).count("page-break-after:always"), g.TOI_DA_MON - 1)
	la("năm phần", g.PHAN_YCSX, ("danh_sach", "chac", "nho", "trong", "so_lenh"))


@ca("v942 tờ tồn trong tủ: mỗi dòng BTP có ô Tồn và ô Làm hôm nay để trống; in phiếu cân mẻ món đã chọn kèm tờ trống một lần")
def _ycsx_ton_942():
	ds = [{"ma": "BTPB90001", "ten": "BTP Kem thử", "me": 1000, "can": 300},
		{"ma": "BTPB90002", "ten": "BTP Cốt thử", "me": 1000, "can": 20}]
	chac, nho = g.chia_ycsx(ds)
	ht = g.html_so_kho_ycsx("22/12/2026", 2, 3, chac, nho, [])
	la("mỗi dòng BTP hai ô trống", ht.count('<td class="s">1.000</td><td class="o g"></td><td class="o"></td>'), 2)
	dung("có chỗ ghi giờ cân, người cân để làm phiếu kiểm kê", "Giờ cân tủ" in ht and "Người cân" in ht)
	dung("tờ tồn gộp vào phần 3 Đếm kho buổi sáng của Sổ kho (anh Việt 22/12)", ht.index("2. Dùng nội bộ") < ht.index("3a. Cần nhiều") < ht.index("Món đếm theo tin Zalo"))
	dung("không in sẵn số tồn (máy chưa biết tồn)", "Tồn trong tủ (gram)</th>" in ht)
	la("có dòng ghi tay cho món ngoài phiếu", ht.count('<tr class="tay">'), g.SO_DONG_TAY)
	btp = [{"ma": "BTPB90001", "ten": "BTP Kem thử", "dong": [{"ma": "NVL90001", "ten": "Đường", "sl": 100, "dvt": "Gram"}]},
		{"ma": "BTPB90002", "ten": "BTP Cốt thử", "dong": [{"ma": "NVL90002", "ten": "Bột", "sl": 200, "dvt": "Gram"}]}]
	mot = g.MAU_CAN_ME.count("MỘT MẺ RA ĐƯỢC")
	for so_trong in (0, 3, 10, 99):
		ht2 = g.html_can_me_chon(btp, so_trong)
		n = min(so_trong, g.TOI_DA_MON)
		la("2 món + %d tờ trống: số tờ trống" % so_trong, ht2.count("page-break-before:always"), n)
		dung("2 món + %d tờ trống: đủ hai tờ in sẵn" % so_trong, "Kem thử" in ht2 and "Cốt thử" in ht2)
		la("2 món + %d tờ trống: gọi in một lần" % so_trong, ht2.count("window.print"), 1)
		dung("2 món + %d tờ trống: tờ trống có ô mẻ ra" % so_trong, ht2.count("MỘT MẺ RA ĐƯỢC") >= n * mot)
	# Nút Chọn tất cả (27/12/2026): ngày nhiều món vẫn in được một lần.
	dung("trần một lần in chứa đủ 120 bán thành phẩm và 50 bánh", g.TOI_DA_CHON >= 200)
	nhieu = [dict(btp[0], ma="BTPB9%04d" % i) for i in range(170)]
	la("170 món ra 170 tờ", g.html_can_me_chon(nhieu, 0).count('<div class="trang">'), 170)
	chi_trong = g.html_can_me_chon([], 10)
	la("không chọn món, chỉ tờ trống", chi_trong.count("MỘT MẺ RA ĐƯỢC"), 10 * mot)


@ca("v929 máy soạn (Codex #909): dòng công thức ghi đơn vị khác đơn vị kho thì quy về đơn vị kho; số tờ phiếu trống màn báo bằng số tờ in")
def _ycsx_codex():
	la("có stock_qty thì dùng", g.so_luong_kho(150, 0.15, 1000), 150.0)
	la("bản ghi cũ thiếu stock_qty: qty x hệ số", g.so_luong_kho(None, 0.15, 1000), 150.0)
	la("stock_qty 0: qty x hệ số", g.so_luong_kho(0, 2, 500), 1000.0)
	la("thiếu hệ số thì 1", g.so_luong_kho(None, 7, None), 7.0)
	can, _ = g.bung_ycsx({"BAEN90001": 8}, {"BAEN90001": {"me": 1, "dong": [{"ma": "BTPB90022", "sl": g.so_luong_kho(None, 0.15, 1000)}]}})
	la("8 món x 0,15 kg = 1.200 g", round(can["BTPB90022"]["can"], 6), 1200.0)
	for n in (0, 1, 30, 35):
		so = g.so_to_trong(n)
		la("%d món chưa công thức: số tờ" % n, so, min(n, g.TOI_DA_MON))
		if so:
			la("%d món: bản in đúng số tờ báo" % n, g.html_can_me_trong(so).count("MỘT MẺ RA ĐƯỢC"), so * g.MAU_CAN_ME.count("MỘT MẺ RA ĐƯỢC"))


@ca("v929 màn In giấy cho bếp chạy thật trong node: in ba giấy, chọn món, số tờ, cửa sổ bị chặn, lỗi máy chủ")
def _man():
	import os
	import subprocess

	goc = os.path.dirname(os.path.abspath(__file__))
	r = subprocess.run(["node", os.path.join(goc, "hanh_vi", "in_giay_929.js")], capture_output=True, text=True, timeout=120)
	la("in_giay_929.js chạy xanh", (r.returncode, (r.stderr or "")[-400:]), (0, ""))
	r = subprocess.run(["node", os.path.join(goc, "hanh_vi", "in_giay_929_trang_chu.js")], capture_output=True, text=True, timeout=120)
	la("in_giay_929_trang_chu.js chạy xanh (vai chỉ xem công thức có lối vào)", (r.returncode, (r.stdout or "")[-300:] if r.returncode else ""), (0, ""))


@ca("v929 ô In giấy cho bếp: có trong danh mục màn, nhánh mở màn, phân hệ Sản xuất, địa chỉ riêng")
def _o():
	import os

	from vagabond.duong_app import MAN

	goc = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "public", "js", "bep", "02-trang-chu.js")
	with open(goc, encoding="utf-8") as f:
		m = f.read()
	dung("có trong danh mục màn", ("INGIAY", "In giấy cho bếp", None) in MAN)
	dung("có nhánh mở màn", "if (k === 'INGIAY') return go(scrInGiay);" in m)
	dung("nằm trong nhóm Việc bếp hôm nay", 'INGIAY' in next(n for n in bo_cuc() if n['k']=='SX')['nhom'][0]['keys'])
	dung("có địa chỉ riêng", "'in-giay-cho-bep': 'INGIAY'" in m)


@ca("v975 giấy bếp in đen trắng: không mẫu nào dựa vào nền vàng, ô bắt buộc viền đậm ★, lời dặn cách điền ngay trong ô")
def _den_trang_975():
	btp = [{"ma": "BTPB90001", "ten": "Kem thử", "dong": [{"ma": "NVL90001", "ten": "Đường thử", "sl": 100, "dvt": "Gram"}]}]
	to = {
		"cân mẻ trống": g.html_tinh(g.MAU_CAN_ME), "cân mẻ in sẵn": g.html_can_me_in_san(btp, 1),
		"sổ lệnh": g.html_tinh(g.MAU_SO_LENH), "sổ kho": g.html_tinh(g.MAU_SO_KHO),
		"xuất event": g.html_tinh(g.MAU_XUAT_EVENT), "danh mục BTP": g.html_danh_muc([{"ma": "BTPB90001", "ten": "Kem thử"}], "22/12/2026"),
		"sổ kho máy soạn": g.html_so_kho_ycsx("23/12/2026", 1, 1, [{"ma": "BTPB90001", "ten": "Kem thử", "can": 1000, "me": 2000}], [], []),
	}
	for ten, h in to.items():
		dung(ten + ": có CSS in đen trắng", g._CSS_DEN_TRANG.strip() in h)
		dung(ten + ": không còn chữ ô vàng", "vàng" not in h.lower())
		dung(ten + ": CSS đen trắng ở cuối CSS (thắng CSS gốc)", h.split("</style>", 1)[0].rstrip().endswith(g._CSS_DEN_TRANG.strip()))
	dung("ô bắt buộc viền đậm, nền trắng", "border:3px solid #1d2324 !important" in g._CSS_DEN_TRANG
		and "th, .nh { background:#fff !important; color:#1d2324 !important" in g._CSS_DEN_TRANG)
	dung("sổ kho máy soạn: ô Tồn viền đậm, không nền vàng", ".ton td.o{width:15%;border:2.4px solid #1d2324}" in to["sổ kho máy soạn"]
		and "#fffbe6" not in to["sổ kho máy soạn"])
	la("đủ các size bếp dùng (anh Việt 22/12: 12, 14, 16...)", g.CAC_SIZE, ("12", "14", "16", "18", "20"))
	for ten in ("cân mẻ trống", "cân mẻ in sẵn"):
		h = to[ten]
		la(ten + ": ô ★ phần dùng được", h.count("★ Cân phần dùng được"), 1)
		dung(ten + ": dặn chỉ sử dụng đơn vị gram, không ghi số cái", "Chỉ sử dụng đơn vị gram, không ghi số cái" in h and "<b>đơn vị gram</b> cho phần dùng được" in h)
		dung(ten + ": đơn vị viết đủ chữ gram, không còn chữ g đứng riêng", '<td class="dv">g</td>' not in h and "(g)" not in h and '<td class="dv">gram</td>' in h)
		dung(ten + ": dặn phần bỏ đi không có ghi 0", "Không có thì ghi 0" in h)
		la(ten + ": một ô số cái cho từng size, đơn vị in sẵn", [h.count("<td>Size %s</td>" % z) for z in g.CAC_SIZE], [1] * len(g.CAC_SIZE))
		la(ten + ": ô số size đủ (5 size + size khác)", h.count('<td class="so"></td>'), len(g.CAC_SIZE) + 1)
		dung(ten + ": không theo size thì đánh dấu đơn vị", "Không theo size:" in h and '<span class="gach"></span> cái</div>' in h)
		dung(ten + ": CSS in chữ gram trong ô cân", 'td.g::after { content:"gram"' in h)
		la(ten + ": mọi ô cân lấy ra có đơn vị g", h.count('<td class="g"></td>') + h.count('<td class="moi g"></td>'), 11 if ten == "cân mẻ trống" else 1 + 3)
		dung(ten + ": không còn ô gõ tay số cái chung", "ghi theo từng size, khuôn" not in h)
		dung(ten + ": dặn người làm, không hỏi kho", '<span class="goi">họ tên người cân</span>' in h and "Nhập kho" not in h)
		dung(ten + ": ký ghi tên, bếp trưởng cân lại ô ★", "Người làm ký, ghi rõ tên" in h and "đã cân lại ô ★" in h)
	h = to["cân mẻ trống"]
	dung("cân mẻ trống: Bếp chọn ô đánh dấu", "&#9744; Pastry &#9744; Baker &#9744; Lab &#9744; D1" in h)
	dung("cân mẻ trống: tên nguyên liệu không viết tắt", "không viết tắt" in h)
	h = to["sổ lệnh"]
	dung("sổ lệnh: cột ★ làm xong, đủ ba ô Giao, không hỏi kho", "★ LÀM XONG" in h and all(x in h for x in (">Giao D1<", ">Giao Sales<", ">Giao NVHTN<", "không giao nơi nào thì ghi 0")) and "Nhập kho" not in h and "Thành phẩm D1" not in h)
	la("sổ lệnh: 14 dòng trống đều có ô tích Thiếu vì, cùng một khuôn với tờ in sẵn", h.count(g.O_THIEU), 14)
	dung("sổ lệnh: vẫn còn chỗ ghi thay nguyên liệu", "thay nguyên liệu, làm khác công thức" in h)
	la("event: 12 dòng lấy, 4 dòng trả đều đánh dấu kho, không phải tự nghĩ tên", to["xuất event"].count("&#9744; bếp &#9744; kho tổng"), 16)
	# Anh Việt 22/12: mọi ô bếp viết đều có đơn vị in sẵn.
	h = g.html_can_me_in_san([{"ma": "BTPB90001", "ten": "Kem thử", "dong": [
		{"ma": "NVL90001", "ten": "Đường thử", "sl": 100, "dvt": "Gram"}, {"ma": "NVL90002", "ten": "Trứng thử", "sl": 2, "dvt": "Quả"}]}], 1)
	dung("in sẵn: số công thức kèm đơn vị", '<td class="cu">100 gram</td>' in h and '<td class="cu">2 quả</td>' in h)
	dung("in sẵn: dòng tính theo quả thì ô cân thật in sẵn quả, không in gram", '<td class="moi"><span class="dvr">quả</span></td>' in h)
	la("in sẵn: dòng gram và 3 dòng thêm có ô gram", h.count('<td class="moi g"></td>'), 1 + 3)
	dung("in sẵn: ô Làm mấy mẻ in sẵn chữ mẻ", '<td class="me">' in h and 'td.me::after { content:"mẻ"' in h)
	ht = to["sổ kho máy soạn"]
	la("sổ kho máy soạn: ô Tồn mỗi dòng in sẵn gram (1 BTP + dòng ghi tay)", ht.count('<td class="o g"></td>'), 1 + g.SO_DONG_TAY)
	dung("ví dụ cũng ghi đơn vị", "1.500 gram" in to["cân mẻ trống"] and "<td>4 cái</td>" in to["sổ lệnh"])
	la("sổ lệnh: ba cột đếm in sẵn chữ cái, 14 dòng", to["sổ lệnh"].count('<td class="cai"></td><td class="vang cai"></td><td class="cai"></td>'), 14)
	dung("CSS in chữ cái trong ô đếm", 'td.cai::after { content:"cái"' in to["sổ lệnh"])
	dung("chỉ đếm gram hoặc cái, không còn đơn vị hộp (anh Việt 22/12)", all("hộp" not in h for h in to.values()))
	for ten, so in (("sổ kho", 6 + 5 + 10), ("xuất event", 7 + 12 + 4)):
		h = to[ten]
		la(ten + ": mọi dòng trống có ô đánh dấu đơn vị", h.count('<td class="dvc">&#9744; gram &#9744; cái</td>'), so)
		la(ten + ": đầu cột đơn vị dặn đánh dấu một ô", h.count("Đơn vị<small>đánh dấu một ô</small>"), 3)
		dung(ten + ": không còn cột đơn vị viết tay", 'Đơn vị</th>' not in h)


@ca("v1036 phiếu cân mẻ thành phẩm: lọc đúng mã bánh, mở ruột bánh và bánh khuôn đúng lượng, giữ dòng BTP gram, vòng thì dừng")
def _thanh_pham_1036():
	la("mã thành phẩm", [m for m in ("BAWC90001", "BASS90001", "BTPB90001", "BTPN90001", "NBTP90001", "NVLT90001", "BPKG90001", "CCDC90001", "", None)
		if g.la_thanh_pham(m)], ["BAWC90001", "BASS90001"])
	la("đơn vị đếm cái", [d for d in ("Cái", "PCS", "Ổ", "Gram", "Kg", "ML", "", None) if g.la_dem_cai(d)], ["Cái", "PCS", "Ổ"])
	d = lambda ma, ten, sl, dvt="Gram", kho=None, note="": {"ma": ma, "ten": ten, "sl": sl, "dvt": dvt, "note": note, "sl_kho": sl if kho is None else kho}
	bom = {
		# Bánh khuôn: một mẻ công thức ra 2 cái; ruột bánh: một mẻ ra 4 cái, dòng cha ghi theo gram nhưng quy kho là 1 cái.
		"BTPB90207": {"me": 2, "dong": [d("NBTP90001", "BTP Cấp 1 Ruột thử", 800, kho=2), d("BTPB90002", "Cream, kem thử", 500)]},
		"NBTP90001": {"me": 4, "dong": [d("BTPB90003", "Sponge, cốt thử", 1200), d("BTPB90002", "Cream, kem thử", 0.01, note="phết mỏng")]},
	}
	goc = [d("BTPB90207", "BTP CAP2 Bánh thử Size 16", 1, "Cái", note="rã đông <ngăn mát>"), d("NVLT90001", "Dâu tươi, Hộp 1 kg", 30), d("BPKG90001", "Hộp bánh 16", 1, "Cái")]
	ra = g.mo_cong_thuc(goc, bom)
	la("thứ tự, tầng, lượng cho một bánh", [(x["ma"], x["cap"], x.get("nhom", 0), round(x["sl"], 6)) for x in ra], [
		("BTPB90207", 0, 1, 1.0), ("NBTP90001", 1, 1, 1.0), ("BTPB90003", 2, 0, 300.0), ("BTPB90002", 2, 0, 0.0025),
		("BTPB90002", 1, 0, 250.0), ("NVLT90001", 0, 0, 30.0), ("BPKG90001", 0, 0, 1.0)])
	la("dữ liệu gốc không bị sửa", (goc[0]["sl"], bom["BTPB90207"]["dong"][1]["sl"]), (1, 500))
	vong = {"NBTP1": {"me": 1, "dong": [d("NBTP2", "B", 1, "Cái")]}, "NBTP2": {"me": 1, "dong": [d("NBTP1", "A", 1, "Cái")]}}
	la("công thức tự gọi vòng thì dừng", [x["ma"] for x in g.mo_cong_thuc([d("NBTP1", "A", 1, "Cái")], vong)], ["NBTP1", "NBTP2", "NBTP1"])
	tp = {"ma": "BAWC90001", "ten": "Bánh <thử> size 16", "tp": 1, "bom": "BOM-BAWC90001-001", "me": 1, "dvt": "Cái", "dong": ra}
	h = g.html_can_me_in_san([tp, BTP[0]], 2)
	la("2 món x 2 tờ, thành phẩm và BTP chung một lần in", (h.count('<div class="trang'), h.count('<div class="trang tp">')), (4, 2))
	la("chỉ tờ thành phẩm có dải đen THÀNH PHẨM bằng hình (bỏ màu nền khi in vẫn còn)", (h.count("<svg"), h.count(">THÀNH PHẨM</text>"), g.html_can_me_in_san([BTP[0]], 1).count("<svg")), (2, 2, 0))
	h = g.html_can_me_in_san([tp], 1)
	dung("dặn số bánh ghi ở Sổ lệnh, không ghi hai lần", "Số bánh làm ra vẫn ghi ở <b>Sổ lệnh sản xuất</b>" in h and "không ghi lần nữa từ tờ này" in h)
	dung("không có ô khiến ghi sản xuất lần hai", all(c not in h for c in ("MỘT MẺ RA ĐƯỢC", "Nhập kho nào", "Ra được bao nhiêu", "Size 16</td>")))
	dung("ghi đúng bản công thức, cho mấy cái", "<th>Công thức cho 1 cái</th>" in h and "theo công thức BOM-BAWC90001-001 đang dùng" in h)
	dung("ô số bánh nói rõ là cân cho mấy bánh; chưa chọn ngày thì không in số phiếu", "★ Cân cho mấy bánh" in h and "phiếu ngày" not in h)
	dung("có phiếu Yêu cầu thì in số cần", "phiếu ngày 26/12 cần 5</span>" in g.html_can_me_in_san([dict(tp, can=5, can_ngay="26/12")], 1))
	la("hai dòng cụm có ô ghi số cái lấy sẵn", h.count('<tr class="cum">'), 2)
	dung("đánh số chỉ dòng cân", '<td class="stt">5</td>' in h and '<td class="stt">6</td>' not in h)
	dung("lượng rất nhỏ không in thành 0", ">dưới 0,01 gram<" in h and ">0 gram<" not in h)
	dung("ghi chú dòng con còn in", "phết mỏng" in h)
	dung("dòng cụm in cả ghi chú công thức lẫn lời dặn lấy sẵn (Codex #1011)", '<small class="note">rã đông &lt;ngăn mát&gt;</small><small class="note">có bánh làm sẵn' in h)
	la("đơn vị in", [g.don_vi_in(x) for x in ("PCS", "Gram", "Kg", None)], ["cái", "gram", "kg", "gram"])
	dung("một mã nằm hai lớp không bị coi là trùng tên", ">Dâu tươi<" in h)
	la("dòng con thụt theo tầng", (h.count('">&#8627; &#8627; '), h.count('">&#8627; ')), (2, 4))
	dung("thoát tên", "Bánh &lt;thử&gt; size 16" in h)
	dung("không em dash", "\u2014" not in h and "\u2013" not in h)
	hai = [d("NVLT90002", "Bột mì, Bao 25 kg", 10), d("NVLT90002", "Bột mì, Bao 25 kg", 20)]
	la("cùng mã hai dòng vẫn tên gọn", g.ten_dong_in(hai), ["Bột mì", "Bột mì"])


@ca("v1036 danh mục thành phẩm theo nhóm hàng; Sổ lệnh sản xuất có sẵn thành phẩm trên phiếu, mỗi bếp tờ riêng")
def _so_lenh_1036():
	mon = [{"ma": "BAWC9%04d" % i, "ten": "Bánh thử %02d" % i, "nhom": "Tart" if i % 2 else "", "can": i + 1, "dvt": "cái",
		"bep": "Bếp Pastry" if i < 15 else "Bếp Baker" if i < 17 else "", "noi": [("Kho Quầy thử - TV", 1), ("Kho B <x> - TV", i)]} for i in range(18)]
	h = g.html_danh_muc_tp(mon, "25/12/2026")
	dung("đủ mã, nhóm có số đếm, món chưa có nhóm vẫn in", all(m["ma"] in h for m in mon) and "Tart <span>(9)" in h and "Chưa có nhóm <span>(9)" in h)
	dung("18 món, có trong LOAI_MAU", "18 món đang có công thức" in h and "danh_muc_tp" in g.LOAI_MAU)
	to = g.chia_so_lenh(mon)
	la("mỗi bếp tờ riêng, quá 14 món sang tờ, chưa khai bếp ở cuối", [(b, len(d)) for b, d in to],
		[("Bếp Baker", 2), ("Bếp Pastry", 14), ("Bếp Pastry", 1), (g.CHUA_KHAI_BEP, 1)])
	la("không sót, không lặp món", sorted(m["ma"] for _b, d in to for m in d), sorted(m["ma"] for m in mon))
	h = g.html_so_lenh_ycsx("26/12/2026", 7, mon + [{"ma": "BAWC99999", "ten": "Bánh <cân>", "can": 2.5, "dvt": "kg", "bep": "Bếp Baker"}])
	la("bốn tờ, mỗi tờ 16 dòng", (h.count('<div class="to">'), h.count('<td class="stt">')), (4, 64))
	dung("số trên phiếu vào Yêu cầu, ô đếm thật để trống", '<td class="">18<span class="dvr">cái</span></td><td class="vang"><span class="dvr">cái</span></td>' in h)
	dung("đơn vị khác cái in đúng, thoát tên", '2,5<span class="dvr">kg</span>' in h and "Bánh &lt;cân&gt;" in h)
	dung("ghi ngày cần, ngày làm để bếp ghi", "Bánh cần cho ngày 26/12/2026, từ 7 phiếu" in h and "Ngày làm:" in h)
	la("tờ in sẵn: nơi nhận in dưới tên món, số nhiều trước, bỏ số 0", (h.count("<small>Cho B &lt;x&gt;: 17, Quầy thử: 1</small>"), h.count("<small>Cho Quầy thử: 1</small>"), h.count("<small>Cho ")), (1, 1, 18))
	la("tờ in sẵn: mọi dòng có ô tích, cột yêu cầu ghi ngày cần", (h.count(g.O_THIEU), h.count("Yêu cầu<small>cho 26/12</small>"), h.count("Cần làm<small>")), (64, 4, 0))
	la("chưa biết kho của ô Giao: tờ Pastry vẫn đủ ba cột, bếp khác không có", (h.count(">Giao D1<"), h.count('class="yc"')), (3, 0))
	s = g.html_so_lenh_ycsx("26/12/2026", 1, [
		{"ma": "P1", "ten": "Tart thử", "can": 9, "dvt": "cái", "bep": "Bếp Pastry", "noi": [("K1", 5), ("K2", 3), ("Kho Khác - TV", 1), ("K1", 0)]},
		{"ma": "B1", "ten": "Bánh mì thử", "can": 4, "dvt": "cái", "bep": "Bếp Baker", "noi": [("K1", 4)]}], {"K1": "D1", "K2": "NVHTN"})
	baker, pastry = s.split('<div class="to">')[1:]
	o = lambda lop, yc: '<td class="%s">%s<span class="dvr">cái</span></td>' % (lop, '<span class="yc">cần %d</span>' % yc if yc else "")
	dung("tờ Pastry: ô Giao in số nơi đó cần, nơi không xin thì xám, đúng thứ tự cột", '<td class="vang"><span class="dvr">cái</span></td>' + o("", 5) + o("xam", 0) + o("", 3) + o("", 0) in pastry)
	dung("kho không có ô Giao vẫn in dưới tên món", "<small>Cho Khác: 1</small>" in pastry)
	dung("tờ Baker: không cột, không lời dặn Giao, vẫn in nơi nhận", "Giao" not in baker and "<small>Cho K1: 4</small>" in baker and 'class="yc"' not in baker)
	la("đầu cột và ô mỗi dòng bằng nhau", [(t.count("<th"), t.split("</tr>")[1].count("<td")) for t in (baker, pastry)], [(8, 8), (11, 11)])
	la("tên nơi nhận gọn", [g.ten_noi_nhan(x) for x in ("Kho Cửa hàng A - TV", "Bếp - Lab - TV", "", None)], ["Cửa hàng A", "Bếp - Lab", "", ""])
	la("chỉ tờ chưa khai bếp còn ô đánh dấu bếp", (h.count("☐ Pastry"), h.count("Món chưa khai bếp phụ trách")), (1, 1))
	la("gọi in một lần, một trang HTML, không dòng ví dụ", (h.count("window.print"), h.count("</html>"), h.count('class="vd"')), (1, 1, 0))
	dung("không em dash", "\u2014" not in h and "\u2013" not in h)
