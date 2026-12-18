# -*- coding: utf-8 -*-
"""v889 Vagabond Atelier Core (#825): phần thuần của atelier_core.py và atelier_thu_mua.py.

Đọc câu tiếng Việt thành cấu hình, cửa kiểm cấu hình, từ chối việc ngoài phạm vi,
so giá tới kho (gói, phí giao, VAT, hạn), theo dõi giá, ngưỡng đúng 5% và trên 5%,
dấu cảnh báo không lặp. Dữ liệu giả.
"""
from vagabond.khung.kiem_thu.nen import ca, dung, la, gia_lap

gia_lap()

from vagabond import atelier_core as ac  # noqa: E402
from vagabond import atelier_thu_mua as tm  # noqa: E402

HN = "2026-12-17"
MON = {"ma": "NVL-BO-GIA", "ten": "Bơ lạt giả 82%", "dvt_kho": "Gram", "he_so": {"Kg": 1000.0, "Thùng": 10000.0}}


def _bg(ncc, gia, uom="Kg", he_so=1000.0, phi=None, han="2026-12-31", xac_nhan=True, ngay="2026-12-10", bao_gia=None):
	return {"bao_gia": bao_gia or ("BG-" + ncc), "ncc": ncc, "ten_ncc": "Nhà cung cấp " + ncc, "ngay": ngay, "han": han,
		"xac_nhan": xac_nhan, "uom": uom, "he_so": he_so, "gia": gia, "phi_giao": phi}


def _cau_hinh(cau, cu=None, **them):
	d = ac.doc_cau(cau, cu)
	ch = ac.gop(cu or {}, d["doi"])
	ch.update({"mat_hang": MON["ma"], "mat_hang_ten": MON["ten"]})
	ch.update(them)
	if not ch.get("ten"):
		ch["ten"] = ac.ten_mac_dinh(ch)
	return ch, d


@ca("v889 Atelier đọc câu mẫu #825: so giá 48 kg, cả phí giao, báo khi giảm hơn 5%; sửa bằng lời đổi 60 kg, chỉ báo giá còn hạn")
def _doc_cau_mau():
	ch, d = _cau_hinh("So giá bơ Échiré cho 48 kg, tính cả phí giao. Báo tôi khi giá giảm hơn 5%.")
	la("cụm mặt hàng giữ dấu", d["mat_hang_chu"], "bơ Échiré")
	sach, loi = ac.kiem_cau_hinh(ch)
	la("cấu hình hợp lệ", loi, [])
	la("đọc đúng thành phần", {k: sach[k] for k in ("loai", "so_luong", "don_vi", "phi_giao", "nguong", "chieu", "canh_bao", "moc")},
		{"loai": "so_gia", "so_luong": 48.0, "don_vi": "Kg", "phi_giao": True, "nguong": 5.0, "chieu": "giam",
		"canh_bao": True, "moc": "gia_dang_mua"})
	moi, d2 = _cau_hinh("Đổi thành 60 kg, chỉ lấy báo giá còn hạn", sach)
	s2, loi = ac.kiem_cau_hinh(moi)
	la("sửa hợp lệ", loi, [])
	la("chỉ đổi số lượng và hạn", (s2["so_luong"], s2["chi_con_han"], s2["phi_giao"], s2["nguong"], s2["loai"]),
		(60.0, True, True, 5.0, "so_gia"))
	td = ac.thay_doi(sach, s2)
	la("cho xem thay đổi trước khi lưu", td, ["Số lượng: 48 Kg → 60 Kg", "Hạn báo giá: Gồm cả báo giá hết hạn, có ghi hết hạn → Chỉ báo giá còn hạn"])
	nhan = [n for n, _v in ac.mo_ta(s2)]
	for k in ("Tên app", "Nguồn", "Quyền", "Quy cách", "VAT", "Phí giao", "Mốc so sánh", "Cảnh báo"):
		dung("xem trước có dòng " + k, k in nhan)


@ca("v889 Atelier hai app khác nhau không sửa mã: so giá và theo dõi một mặt hàng, tên mặc định, mốc riêng")
def _hai_loai():
	a, _d = _cau_hinh("So giá bơ cho 48 kg")
	b, d = _cau_hinh("Theo dõi giá bột mì T55, báo khi giá tăng hơn 3%")
	la("cụm có số trong tên giữ nguyên", d["mat_hang_chu"], "bột mì T55")
	sa, la_ = ac.kiem_cau_hinh(a)
	sb, lb = ac.kiem_cau_hinh(b)
	la("cả hai hợp lệ", (la_, lb), ([], []))
	la("hai loại khác nhau", (sa["loai"], sb["loai"]), ("so_gia", "theo_doi_gia"))
	la("theo dõi: mốc giá lúc lưu, chiều tăng", (sb["moc"], sb["chieu"], sb["nguong"]), ("gia_luc_luu", "tang", 3.0))
	la("tên mặc định theo loại", (sa["ten"], sb["ten"]), ("So giá Bơ lạt giả 82%", "Theo dõi giá Bơ lạt giả 82%"))
	c, _d = _cau_hinh("Theo dõi giá kem tươi, báo khi xuống dưới 250k/kg")
	sc, lc = ac.kiem_cau_hinh(c)
	la("giá bạn đặt", (lc, sc["moc"], sc["moc_gia"], sc["moc_don_vi"], sc["nguong"], sc["chieu"]),
		([], "so_cu_the", 250000.0, "Kg", 0.0, "giam"))
	d = ac.doc_cau("theo dõi bơ, báo khi giá 5%")
	dung("thiếu chiều thì hỏi lại", any("giảm hay tăng" in x for x in d["hoi_lai"]))
	la("thiếu loại thì hỏi lại", ac.hoi_lai({}), ["Bạn muốn so giá nhiều nhà cung cấp, hay theo dõi giá một mặt hàng?"])
	la("so giá thiếu số lượng thì hỏi lại", ac.hoi_lai({"loai": "so_gia", "mat_hang": "X"}), ["Cần mua bao nhiêu, đơn vị gì? Ví dụ: 48 kg."])


@ca("v889 Atelier từ chối việc ngoài phạm vi: đặt hàng, gửi tin, ghi sổ, sửa giá, xoá, mã và SQL")
def _ngoai_pham_vi():
	for cau in ("Đặt hàng 10 kg bơ luôn", "So giá bơ rồi gửi email cho nhà cung cấp rẻ nhất",
			"Tạo đơn mua cho nhà cung cấp A", "Thanh toán luôn cho nhà rẻ nhất", "Sửa giá bơ thành 200k",
			"Xoá báo giá hết hạn", "select * from tabItem", "theo dõi {{ frappe.db }}", "so giá bơ; drop table tabItem",
			"import os và so giá", "<script>alert(1)</script> so giá bơ"):
		d = ac.doc_cau(cau)
		dung("từ chối: " + cau, bool(d["tu_choi"]) and not d["doi"])
	dung("câu thường không bị từ chối", not ac.doc_cau("So giá bơ cho 48 kg, báo khi giảm hơn 5%")["tu_choi"])
	dung("đặt tên không bị coi là đặt hàng", not ac.doc_cau("Đặt tên là So giá bơ tuần")["tu_choi"])
	la("câu quá dài bị chặn", bool(ac.doc_cau("so giá bơ " * 60)["tu_choi"]), True)


@ca("v889 Atelier cửa kiểm cấu hình: khoá lạ, nguồn ngoài danh sách, mốc sai loại, ngưỡng ngoài 0-90, tên có thẻ, bật báo không ngưỡng")
def _kiem_cau_hinh():
	goc, _l = ac.kiem_cau_hinh(_cau_hinh("So giá bơ cho 48 kg, báo khi giảm hơn 5%")[0])

	def loi(**doi):
		return ac.kiem_cau_hinh(dict(goc, **doi))[1]

	dung("khoá lạ (mã, SQL) bị chặn", any("không được phép" in x for x in loi(sql="select 1", ma_python="x")))
	dung("nguồn lạ bị chặn", any("Nguồn không được phép" in x for x in loi(nguon=["bao_gia_xac_nhan", "tabUser"])))
	dung("so giá không có báo giá bị chặn", any("ít nhất một loại báo giá" in x for x in loi(nguon=["gia_dang_mua"])))
	dung("loại lạ bị chặn", bool(ac.kiem_cau_hinh(dict(goc, loai="chay_ma"))[1]))
	dung("mốc sai loại bị chặn", any("Mốc" in x for x in ac.kiem_cau_hinh(dict(goc, loai="theo_doi_gia", moc="gia_dang_mua"))[1]))
	dung("ngưỡng 91 bị chặn", bool(loi(nguong=91)))
	dung("ngưỡng âm bị chặn", bool(loi(nguong=-1)))
	dung("ngưỡng 0 chỉ khi giá bạn đặt", bool(loi(nguong=0)))
	dung("tên có thẻ bị chặn", bool(loi(ten="<b>x</b>")))
	dung("bật báo mà không ngưỡng bị chặn", bool(loi(nguong=None, canh_bao=True)))
	dung("số lượng chữ bị chặn", bool(loi(so_luong="nhiều")))
	dung("số lượng 0 bị chặn", bool(loi(so_luong=0)))
	dung("ô có không nhận chữ lạ", bool(loi(phi_giao="có")))
	s, l2 = ac.kiem_cau_hinh(dict(goc, phi_giao=0, chi_con_han=1))
	la("0 và 1 là lựa chọn của người dùng, không bị thay mặc định", (l2, s["phi_giao"], s["chi_con_han"]), ([], False, True))
	dung("không phải dict", ac.kiem_cau_hinh("x")[1] == ["Cấu hình không đúng dạng."])


@ca("v889 Atelier ngưỡng: giảm đúng 5% chưa báo, trên 5% báo; chiều tăng, cả hai chiều; thiếu mốc không báo")
def _nguong():
	la("đúng 5%", ac.vuot_nguong(100000, 95000, "giam", 5), False)
	la("trên 5%", ac.vuot_nguong(100000, 94990, "giam", 5), True)
	la("đúng 5% với số lẻ", ac.vuot_nguong(19200000, 18240000, "giam", 5), False)
	la("tăng đúng 3%", ac.vuot_nguong(100, 103, "tang", 3), False)
	la("tăng trên 3%", ac.vuot_nguong(100, 103.5, "tang", 3), True)
	la("giảm không báo khi theo dõi tăng", ac.vuot_nguong(100, 50, "tang", 3), False)
	la("cả hai chiều", (ac.vuot_nguong(100, 94, "ca_hai", 5), ac.vuot_nguong(100, 106, "ca_hai", 5)), (True, True))
	la("thiếu mốc", ac.vuot_nguong(None, 10, "giam", 5), False)
	la("giá bạn đặt, ngưỡng 0: bằng mốc chưa báo, dưới mốc báo", (ac.vuot_nguong(250, 250, "giam", 0), ac.vuot_nguong(250, 249, "giam", 0)),
		(False, True))


@ca("v889 Atelier so giá tới kho: làm tròn gói, phí giao, thiếu phí không xếp, hết hạn, khác đơn vị, VAT chưa rõ, thanh đúng tỷ lệ")
def _so_gia():
	ch, _d = _cau_hinh("So giá bơ cho 48 kg, tính cả phí giao. Báo tôi khi giá giảm hơn 5%.")
	ch, _l = ac.kiem_cau_hinh(ch)
	bg = [
		_bg("A", 370000, phi=480000),                              # 48 kg x 370.000 + 480.000 = 18.240.000
		_bg("B", 3900000, uom="Thùng", he_so=10000.0, phi=0),      # 5 thùng (50 kg) = 19.500.000
		_bg("C", 300000, phi=None),                                # chưa có phí giao
		_bg("D", 200000, phi=0, han="2026-12-01"),                 # hết hạn (vẫn xếp khi không chỉ lấy còn hạn)
		_bg("E", 100000, uom="Hộp", he_so=0, phi=0),               # khác đơn vị chưa quy đổi
		_bg("A", 380000, phi=480000, bao_gia="BG-A2"),             # cùng nhà A, đắt hơn
	]
	kq = tm.so_gia(ch, bg, MON, 400.0, 8.0, HN)
	la("cần 48.000 gram", kq["can_kho"], 48000.0)
	la("xếp hạng: D (hết hạn nhưng chưa lọc) rồi A rồi B", [d["ncc"] for d in kq["dong"]], ["D", "A", "B"])
	a = [d for d in kq["dong"] if d["ncc"] == "A"][0]
	b = [d for d in kq["dong"] if d["ncc"] == "B"][0]
	la("A tới kho", (a["tien_hang"], a["phi_giao"], a["tong"], a["bao_gia"]), (17760000.0, 480000, 18240000.0, "BG-A"))
	la("B làm tròn lên 5 thùng", (b["so_goi"], b["sl_kho"], b["tong"]), (5, 50000.0, 19500000.0))
	ly_do = {d["ncc"] + d["bao_gia"]: d["ly_do"] for d in kq["loai"]}
	la("không xếp kèm lý do", ly_do, {"CBG-C": "Báo giá chưa có phí giao", "EBG-E": "Khác đơn vị, chưa có quy đổi về đơn vị kho",
		"ABG-A2": "Cùng nhà cung cấp có báo giá rẻ hơn"})
	la("mốc giá đang mua 400 đ/gram x 48.000", kq["moc"], 19200000.0)
	dung("thanh dài nhất là 1, các thanh theo tỷ lệ tổng tiền", kq["dong"][-1]["ty_le"] == 1 and abs(a["ty_le"] - 18240000 / 19500000) < 1e-4)

	ch2 = dict(ch, chi_con_han=True)
	kq2 = tm.so_gia(ch2, bg, MON, 400.0, 8.0, HN)
	la("chỉ lấy còn hạn: A rẻ nhất", kq2["tot_nhat"]["ncc"], "A")
	la("chênh với mốc", (kq2["chenh"], kq2["phan_tram"]), (960000.0, 5.0))
	la("đúng 5% chưa báo", kq2["vuot"], False)
	bg3 = [dict(x, gia=369990) if x["bao_gia"] == "BG-A" else x for x in bg]
	la("rẻ hơn 5% một chút thì báo", tm.so_gia(ch2, bg3, MON, 400.0, 8.0, HN)["vuot"], True)

	ch3 = dict(ch2, vat="sau_vat")
	la("VAT chưa rõ thì không xếp", [d["ly_do"] for d in tm.so_gia(ch3, bg[:1], MON, 400.0, None, HN)["loai"]],
		["VAT của mặt hàng chưa rõ"])
	k4 = tm.so_gia(ch3, bg[:1], MON, 400.0, 8.0, HN)
	la("sau VAT 8%", round(k4["tot_nhat"]["tong"]), round(18240000 * 1.08))
	la("không cộng phí khi không chọn", tm.so_gia(dict(ch2, phi_giao=False), bg[:1], MON, 400.0, 8.0, HN)["tot_nhat"]["tong"], 17760000.0)
	la("chỉ báo giá xác nhận: nháp bị bỏ", tm.so_gia(dict(ch2, nguon=["bao_gia_xac_nhan"]), [_bg("A", 370000, phi=1, xac_nhan=False)],
		MON, 400.0, 8.0, HN)["dong"], [])
	k5 = tm.so_gia(dict(ch2, don_vi="Hộp"), bg, MON, 400.0, 8.0, HN)
	dung("đơn vị không quy được thì hỏi lại", bool(k5["hoi_lai"]) and not k5["dong"])
	k6 = tm.so_gia(ch2, bg, MON, None, 8.0, HN)
	la("thiếu giá đang mua: không mốc, không báo", (k6["moc"], k6["vuot"]), (None, False))


@ca("v889 bench lượt 2: số dính trong tên mặt hàng (mã như a3f9d, 4c7e2k, b12g) không bị đọc thành giá hay số lượng")
def _so_dinh_trong_ten():
	for duoi in ("a3f9d", "4c7e2k", "b12g", "x5tr"):
		d = ac.doc_cau("So giá Bơ kiểm Atelier %s cho 48 kg, tính cả phí giao. Báo tôi khi giá giảm hơn 5%%." % duoi)
		la("%s: không có giá đặt" % duoi, repr(d["doi"].get("moc_gia")), "None")
		la("%s: số lượng 48 kg" % duoi, (d["doi"].get("so_luong"), d["doi"].get("don_vi")), (48.0, "Kg"))
		la("%s: tên giữ nguyên" % duoi, d["mat_hang_chu"], "Bơ kiểm Atelier " + duoi)
	la("số đứng riêng vẫn đọc: dưới 250k/kg", ac.doc_cau("Báo khi giá bơ xuống dưới 250k/kg")["doi"].get("moc_gia"), 250000.0)


@ca("v889 Codex #848: mốc Giá lúc lưu chốt theo đúng số cần mua; lưu xong mở lại, báo giá không đổi thì chênh 0, không báo")
def _moc_luc_luu_lam_tron_goi():
	ch, _d = _cau_hinh("So giá bơ cho 48 kg, tính cả phí giao. Báo tôi khi giá tăng hơn 3% so với giá lúc lưu.")
	ch, _l = ac.kiem_cau_hinh(ch)
	ch = dict(ch, moc="gia_luc_luu", chieu="tang", nguong=3, canh_bao=1)
	bg = [_bg("B", 3900000, uom="Thùng", he_so=10000.0, phi=0)]       # 48 kg phải mua 5 thùng = 19.500.000
	kq = tm.so_gia(ch, bg, MON, None, 8.0, HN)
	g, dv = tm.gia_chot_moc(ch, kq)
	la("mốc chốt = tổng / 48 kg", (g, dv), (406250.0, "Kg"))
	mo_lai = tm.so_gia(dict(ch, moc_gia=g, moc_don_vi=dv, moc_ngay="2026-12-17"), bg, MON, None, 8.0, HN)
	la("mở lại cùng báo giá: mốc bằng tổng, chênh 0, không báo", (mo_lai["moc"], mo_lai["chenh"], mo_lai["vuot"]), (19500000.0, 0.0, False))


@ca("v889 Atelier sửa 48 kg thành 60 kg đổi kết quả; theo dõi giá theo đơn vị, giá bạn đặt; chốt mốc lúc lưu")
def _sua_va_theo_doi():
	ch, _l = ac.kiem_cau_hinh(_cau_hinh("So giá bơ cho 48 kg, tính cả phí giao")[0])
	bg = [_bg("A", 370000, phi=480000), _bg("B", 3900000, uom="Thùng", he_so=10000.0, phi=0)]
	a = tm.so_gia(ch, bg, MON, 400.0, 8.0, HN)
	b = tm.so_gia(dict(ch, so_luong=60.0), bg, MON, 400.0, 8.0, HN)
	la("48 kg: A rẻ hơn", a["tot_nhat"]["ncc"], "A")
	la("60 kg: tổng mới, B đủ 6 thùng vừa khít", ([d["tong"] for d in a["dong"]], [d["tong"] for d in b["dong"]], b["dong"][1]["so_goi"]),
		([18240000.0, 19500000.0], [22680000.0, 23400000.0], 6))
	g, dv = tm.gia_chot_moc(ch, a)
	la("mốc lúc lưu mỗi kg tới kho", (g, dv), (380000.0, "Kg"))

	td, _l = ac.kiem_cau_hinh(_cau_hinh("Theo dõi giá bơ, báo khi giá giảm hơn 5%", moc_gia=400000.0, moc_don_vi="Kg",
		moc_ngay="2026-12-10")[0])
	chi_b = [bg[1]]
	k = tm.theo_doi(td, chi_b, MON, 395.0, 8.0, HN)
	la("theo dõi theo đơn vị của mốc: báo giá B 390.000/kg rẻ hơn giá đang mua 395.000/kg",
		(k["don_vi"], k["tot_nhat"]["ten_ncc"], k["tot_nhat"]["gia_don_vi"], k["moc"], k["phan_tram"]), ("Kg", "Nhà cung cấp B", 390000.0, 400000.0, 2.5))
	la("giảm 2,5% chưa tới 5%", k["vuot"], False)
	k2 = tm.theo_doi(td, chi_b, MON, 370.0, 8.0, HN)
	la("giá đang mua 370.000/kg: giảm 7,5% thì báo", (k2["tot_nhat"]["ten_ncc"], k2["vuot"]), ("Giá đang mua", True))
	la("bỏ nguồn giá đang mua thì chỉ còn báo giá", tm.theo_doi(dict(td, nguon=["bao_gia_xac_nhan"]), chi_b, MON, 370.0, 8.0, HN)["vuot"], False)
	cu, _l = ac.kiem_cau_hinh(_cau_hinh("Theo dõi giá bơ, báo khi giá xuống dưới 380k/kg")[0])
	la("giá bạn đặt 380.000/kg: 370.000 là dưới mốc", tm.theo_doi(dict(cu, don_vi="Kg"), [], MON, 370.0, 8.0, HN)["vuot"], True)


@ca("v889 Atelier dấu cảnh báo: dữ liệu giữ nguyên thì cùng dấu (không báo lặp), đổi giá thì dấu mới")
def _dau():
	ch, _l = ac.kiem_cau_hinh(_cau_hinh("So giá bơ cho 48 kg, báo khi giảm hơn 5%")[0])
	bg = [_bg("A", 300000, phi=0)]
	a = tm.so_gia(ch, bg, MON, 400.0, 8.0, HN)
	b = tm.so_gia(ch, list(bg), MON, 400.0, 8.0, HN)
	c = tm.so_gia(ch, [_bg("A", 290000, phi=0)], MON, 400.0, 8.0, HN)
	la("cùng dữ liệu cùng dấu", tm.dau_ket_qua(ch, a), tm.dau_ket_qua(ch, b))
	dung("đổi giá thì dấu mới", tm.dau_ket_qua(ch, a) != tm.dau_ket_qua(ch, c))
	chu = tm.chu_canh_bao(ch, a)
	dung("câu báo có tên app, nhà cung cấp, phần trăm", "Nhà cung cấp A" in chu and "25%" in chu and chu.startswith(ch["ten"]))


@ca("v889 Atelier phép phụ: phí giao bỏ dòng thuế 133 và dòng trừ, hạn mức 0 là chặn, bỏ dấu giữ độ dài, quy đổi đơn vị")
def _phu():
	la("phí giao", tm.phi_giao_bao_gia([
		{"charge_type": "Actual", "account_head": "6421 - Phí vận chuyển - X", "tax_amount": 300000, "add_deduct_tax": "Add"},
		{"charge_type": "Actual", "account_head": "1331 - Thuế GTGT - X", "tax_amount": 99000, "add_deduct_tax": "Add"},
		{"charge_type": "On Net Total", "account_head": "1331 - Thuế GTGT - X", "tax_amount": 1, "add_deduct_tax": "Add"},
		{"charge_type": "Actual", "account_head": "711 - Chiết khấu - X", "tax_amount": 50000, "add_deduct_tax": "Deduct"}]), 300000.0)
	la("không có dòng phí là chưa có phí", tm.phi_giao_bao_gia([]), None)
	la("phí 0 đ vẫn là có phí", tm.phi_giao_bao_gia([{"charge_type": "Actual", "account_head": "6421", "tax_amount": 0}]), 0.0)
	la("hạn mức", (ac.con_luot(5, 0), ac.con_luot(99, None), ac.con_luot(19, 20), ac.con_luot(20, 20)), (False, True, True, False))
	s = "Bơ Échiré đặc biệt"
	la("bỏ dấu giữ độ dài", (ac.bo_dau(s), len(ac.bo_dau(s)) == len(s)), ("bo echire dac biet", True))
	la("quy đổi", (tm.he_so_don_vi("kg", "Gram", {}), tm.he_so_don_vi("Gram", "Kg", {}), tm.he_so_don_vi("Thùng", "Gram", MON["he_so"]),
		tm.he_so_don_vi("Hộp", "Gram", {})), (1000.0, 0.001, 10000.0, None))
	la("số kiểu Việt", (ac.so_vn("48,5"), ac.so_vn("1.000"), ac.so_vn("2.5"), ac.so_vn("abc")), (48.5, 1000.0, 2.5, None))
	la("làm tròn gói", (tm.lam_tron_goi(48000, 10000), tm.lam_tron_goi(50000, 10000), tm.lam_tron_goi(1, 0)), (5, 5, None))


@ca("v898 anh Việt thử 18/12: câu không nói \"so giá X\" vẫn lấy ra tên mặt hàng; câu nói tới giá mà chưa có loại thì hiểu là so giá")
def _cau_khong_tu_khoa():
	bang = [
		("Chỉ tìm whipping thôi", None, "whipping"),
		("Whipping cream rẻ nhất", "so_gia", "Whipping cream"),
		("Giá kem whipping 10 lít", "so_gia", "kem whipping"),
		("Tìm giá whipping cream Anchor giữa các nhà cung cấp", "so_gia", "whipping cream Anchor"),
		("Mua whipping 48kg", None, "whipping"),
		("Chỉ tìm Bơ kiểm Atelier a3f9d thôi", None, "Bơ kiểm Atelier a3f9d"),
		("Đổi thành 60 kg", None, ""),
		("So giá bơ cho 48 kg, tính cả phí giao.", "so_gia", "bơ"),
	]
	for cau, loai, mh in bang:
		d = ac.doc_cau(cau, {})
		la(cau, (d["doi"].get("loai"), d["mat_hang_chu"], d["hoi_lai"]), (loai, mh, []))
	# Đang sửa app đã có mặt hàng và loại: câu nói tới giá không đổi loại, không đoán mặt hàng mới.
	d = ac.doc_cau("báo khi giá giảm hơn 5%", {"loai": "theo_doi_gia", "mat_hang": "MH-GIA-1"})
	la("app theo dõi giá giữ loại, không đoán mặt hàng", ("loai" in d["doi"], d["mat_hang_chu"]), (False, ""))
	# Codex #859: câu sửa nguồn giá không bị hiểu là tên mặt hàng, cả khi app đã có mặt hàng lẫn khi chưa có.
	cu = {"loai": "so_gia", "mat_hang": "MH-GIA-1", "nguon": ["bao_gia_xac_nhan", "gia_dang_mua"]}
	for cau in ("Bỏ giá đang mua và chỉ lấy báo giá còn hạn", "Thêm giá đang mua vào nguồn", "So với giá đang mua",
			"Chỉ lấy báo giá đã xác nhận", "Bỏ giá tham khảo"):
		la("sửa nguồn, app có mặt hàng: " + cau, ac.doc_cau(cau, cu)["mat_hang_chu"], "")
		la("sửa nguồn, chưa có mặt hàng: " + cau, ac.doc_cau(cau, {})["mat_hang_chu"], "")
	d = ac.doc_cau("Bỏ giá đang mua và chỉ lấy báo giá còn hạn", cu)
	la("sửa nguồn vẫn đổi đúng nguồn và hạn", (d["doi"].get("nguon"), d["doi"].get("chi_con_han")), (["bao_gia_xac_nhan"], True))
	la("câu toàn từ lệnh: không đoán tên", ac.cum_mat_hang_con_lai("so giá cho tôi nhé", ac.bo_dau("so giá cho tôi nhé")), "")
	la("quá năm tiếng: không đoán", ac.cum_mat_hang_con_lai("trái cây tươi miền nam đặc biệt", ac.bo_dau("trái cây tươi miền nam đặc biệt")), "")
