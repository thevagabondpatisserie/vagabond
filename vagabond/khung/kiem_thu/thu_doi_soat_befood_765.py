"""v765 (chị Dung 09/12/2026): tệp "Báo cáo kinh doanh" beFood tải tay vào màn
Nhận file đối soát bị ghi "Mẫu chưa nhận". Ca dựng tệp GIẢ cùng hình dạng tệp
thật (mã nhà hàng, mã cửa hàng, mã đơn, tên pháp nhân đều giả): phần thông tin
nhà hàng, phần Chi tiết doanh thu (dòng Đơn thành công, các khoản tổng), rồi
bảng Chi tiết đơn hàng, ô tiền là chữ số đồng nguyên.

Bản chạy trên tệp thật (không đưa vào repo): 3 đơn, 0 dòng lỗi, tổng khớp.
"""
from vagabond import can_tru_phi as P
from vagabond import doi_soat_khop as K
from vagabond import doi_soat_mau as M
from vagabond import tien_chua_chung_tu as T
from vagabond.khung.kiem_thu.nen import ca, dung, la, nem

N = None
CH = "Cửa hàng Mẫu - Trần Cao Vân"
TIEU_DE = ["Thời gian đặt hàng", "ID cửa hàng", "Tên cửa hàng", "Mã đơn hàng", "Trạng thái đơn hàng",
	"Giá trị đơn hàng theo giá niêm yết", "GIá trị đơn hàng (Trước KM)", "KM từ người bán", "Đồng tài trợ",
	"Phí thúc đẩy hiển thị", "Tài trợ bePoint", "Lấy tại quán", "Giá trị đơn hàng sau KM", "Phí DV TMĐT",
	"Thuế VAT", "Thuế PIT", "Thu nhập tạm tính"]


def _don(gio, ma, niem_yet, truoc, sau, phi, nhan, tt="Thành công", km="0", vat="0", pit="0", ch=CH):
	return ["2026-12-07 " + gio, "10001", ch, ma, tt, niem_yet, truoc, km, "", "0", "0", "", sau, phi, vat, pit, nhan]


DON = [
	_don("12:49:03", "10000001", "165000", "135000", "135000", "20250", "114750"),
	_don("12:53:33", "10000002", "130000", "130000", "130000", "19500", "110500"),
	_don("19:10:51", "10000003", "115000", "115000", "115000", "17250", "97750"),
]


def _tep(don=None, thanh_cong=("3", "410000", "380000", "0", "380000", "57000", "323000"), can_tru="- 0",
		thoi_gian="2026-12-07 đến 2026-12-07"):
	rong = [N] * 17
	o = [
		["THÔNG TIN NHÀ HÀNG"] + [N] * 16,
		["ID Nhà hàng", "20002"] + [N] * 15,
		["Tên Nhà hàng", "CÔNG TY MẪU"] + [N] * 15,
		["Thời gian", thoi_gian] + [N] * 15,
		rong, ["BÁO CÁO KINH DOANH"] + [N] * 16, rong,
		["Chi tiết doanh thu (VND)"] + [N] * 16,
		["Trạng thái đơn ", "Tổng số đơn", "Giá trị đơn hàng theo giá niêm yết", "Giá trị đơn", "Khuyến mại từ người bán",
			"Giá trị đơn hàng sau khuyến mại", "Phí DV TMĐT", "Thu nhập"] + [N] * 9,
		["Đơn thành công"] + list(thanh_cong) + [N] * 9,
		["Đơn thất bại", "0", "0", "0", "0", "0", "0", "0"] + [N] * 9,
		["Khoản cộng thêm", N, N, N, N, N, N, "0"] + [N] * 9,
		["Khoản cấn trừ", N, N, N, N, N, N, can_tru] + [N] * 9,
		["Thuế VAT", N, N, N, N, N, N, "- 0"] + [N] * 9,
		["Thuế PIT", N, N, N, N, N, N, "- 0"] + [N] * 9,
		["Tổng thu nhập", N, N, N, N, N, N, "323000"] + [N] * 9,
		rong, ["Chi tiết đơn hàng"] + [N] * 16, TIEU_DE,
	] + [list(d) for d in (DON if don is None else don)]
	return dict(ten="beFood_1_2_3_BaoCaoKinhDoanh_2026-12-07_2026-12-07.xlsx", loai="xlsx", sha256="x",
		trang=[dict(ten="Báo Cáo", o=o)])


@ca("v765 beFood: nhận mẫu, đọc ba đơn đúng tiền, điểm bán theo tên cửa hàng, kỳ theo dòng Thời gian, tổng khớp")
def _():
	t = _tep()
	la("nhận mẫu", M.nhan_dien(t), "befood")
	la("không lẫn mẫu sàn khác", (M.nhan_shopee(t), M.nhan_greensm(t), M.nhan_be(t)), (None, None, None))
	kq = M.doc(t)
	la("không lỗi", (kq["loi"], kq["dong_loi"]), ([], []))
	la("nhóm, nguồn, tài khoản", (kq["nhom"], kq["vendor"], kq["tai_khoan"]), ("ban", "beFood", "BEFOOD"))
	la("tiền hàng sau KM, giảm so giá niêm yết, phí, thực nhận",
		[(d["tien_hang"], d["giam_gia"], d["phi"], d["thuc_nhan"]) for d in kq["dong"]],
		[(135000, 30000, 20250, 114750), (130000, 0, 19500, 110500), (115000, 0, 17250, 97750)])
	la("mã đơn giữ nguyên làm mã tham chiếu", [d["ma_tham_chieu"] for d in kq["dong"]], ["10000001", "10000002", "10000003"])
	la("điểm bán", {d["diem_ban"] for d in kq["dong"]}, {"TCV"})
	la("ngày giờ", (kq["dong"][0]["ngay"], kq["dong"][0]["gio"]), ("2026-12-07", "12:49:03"))
	la("kỳ", (kq["tu_ngay"], kq["den_ngay"]), ("2026-12-07", "2026-12-07"))
	la("tổng kiểm", kq["tong"], dict(so_dong=3, tien_hang=380000, thuc_nhan=323000))
	la("tên mẫu hiện trên màn", M.TEN_MAU["befood"], "beFood")


@ca("v765 beFood: ô tiền có dấu phân cách nghìn đọc đúng đồng (165,000 không thành 165); cửa hàng lạ không đoán điểm bán")
def _():
	don = [_don("12:49:03", "10000001", "165,000", "135.000", "135,000", "20,250", "114,750")]
	kq = M.doc(_tep(don, thanh_cong=("1", "165000", "135000", "0", "135000", "20250", "114750")))
	la("đọc đồng", [(d["tien_hang"], d["thuc_nhan"]) for d in kq["dong"]], [(135000, 114750)])
	la("không lỗi", (kq["loi"], kq["dong_loi"]), ([], []))
	la("điểm bán theo tên", (M.diem_befood(CH), M.diem_befood("Cửa hàng Mẫu - Quận 9"), M.diem_befood("")), ("TCV", "", ""))
	nem("số lẻ đồng không đoán", lambda: M.tien_dong_shopee("165,00"), M.LoiDong)


@ca("v765 beFood: đơn không thành công thu nhập 0 bỏ qua có cảnh báo; v1375 có in thu nhập cũng bỏ qua, cảnh báo nói số tiền; phép trừ phí sai là lỗi dòng")
def _():
	that_bai = _don("20:00:00", "10000004", "90000", "90000", "90000", "0", "0", tt="Thất bại")
	kq = M.doc(_tep(DON + [that_bai]))
	la("ba đơn, không lỗi", (len(kq["dong"]), kq["dong_loi"], kq["loi"]), (3, [], []))
	dung("cảnh báo bỏ qua", any("Bỏ qua 1 đơn" in c for c in kq["canh_bao"]))
	co_tien = _don("20:00:00", "10000004", "90000", "90000", "90000", "0", "76500", tt="Thất bại")
	kq = M.doc(_tep(DON + [co_tien]))
	la("đơn thất bại có in tiền: bỏ qua, tổng vẫn đúng", (len(kq["dong"]), kq["dong_loi"], kq["loi"]), (3, [], []))
	dung("cảnh báo nói số tiền beFood không trả", any("76.500" in c for c in kq["canh_bao"]))
	sai = [DON[0][:16] + ["114000"]] + DON[1:]
	kq = M.doc(_tep(sai))
	la("một dòng lỗi", len(kq["dong_loi"]), 1)
	dung("lý do nói thu nhập", "thu nhập tạm tính" in kq["dong_loi"][0]["ly_do"])
	sai_km = [_don("12:49:03", "10000001", "165000", "135000", "120000", "18000", "102000")]
	kq = M.doc(_tep(sai_km, thanh_cong=("1", "165000", "135000", "0", "120000", "18000", "102000")))
	dung("sau KM không khớp trước KM trừ KM là lỗi", kq["dong_loi"] and "KM" in kq["dong_loi"][0]["ly_do"])
	vat = [_don("12:49:03", "10000001", "165000", "135000", "135000", "20250", "113400", vat="1350")]
	kq = M.doc(_tep(vat, thanh_cong=("1", "165000", "135000", "0", "135000", "20250", "113400")))
	la("VAT trên dòng vào phí và thuế", [(d["phi"], d["thue"]) for d in kq["dong"]], [(21600, 1350)])


@ca("v765 beFood: tổng lệch, thiếu dòng Đơn thành công, khoản cấn trừ khác 0 là lỗi tệp có lý do, không coi là đủ")
def _():
	kq = M.doc(_tep(DON[:2]))
	dung("thiếu một đơn so dòng tổng", any("Tệp ghi 3 giao dịch" in x for x in kq["loi"]))
	dung("tổng thu nhập lệch", any("thực nhận" in x for x in kq["loi"]))
	t = _tep()
	t["trang"][0]["o"][9][0] = "Đơn khác"
	kq = M.doc(t)
	dung("thiếu dòng Đơn thành công", any("Đơn thành công" in x for x in kq["loi"]))
	kq = M.doc(_tep(can_tru="- 15000"))
	dung("khoản cấn trừ chưa có mẫu", any("Khoản cấn trừ 15.000" in x for x in kq["loi"]))


@ca("v765 beFood: nối bill theo đủ 8 số mã đơn; bill giá niêm yết, giá đã giảm hay thực nhận đều cùng tiền; ngày lệch không nối")
def _():
	la("kiểu theo mẫu", K.KIEU_THEO_MAU["befood"], "befood")
	dung("là sàn", "befood" in K.SAN)
	dung("mã đủ 8 số khớp", K._ma_khop("befood", "10000001", "10000001"))
	dung("mã thiếu số không khớp", not K._ma_khop("befood", "10000001", "0001"))
	dung("mã rỗng không khớp", not K._ma_khop("befood", "", ""))
	d = dict(loai="ban", ngay="2026-12-07", ma_tham_chieu="10000001", tien_hang=135000, giam_gia=30000, thuc_nhan=114750)
	la("tiền so là giá niêm yết", K.tien_so_sanh("befood", d), 165000)
	for nhan, tien in (("giá niêm yết", 165000), ("giá đã giảm", 135000), ("thực nhận", 114750)):
		dung("cùng tiền: " + nhan, K.cung_tien("befood", d, dict(tien=tien, tien_goc=tien)))
	dung("tiền khác không cùng", not K.cung_tien("befood", d, dict(tien=150000, tien_goc=150000)))
	uv = [dict(name="SI-1", ngay="2026-12-07", tien=165000, tien_goc=165000, ma=["10000001"]),
		dict(name="SI-2", ngay="2026-12-08", tien=130000, tien_goc=130000, ma=["10000002"])]
	d2 = dict(d, ma_tham_chieu="10000002", tien_hang=130000, giam_gia=0, thuc_nhan=110500)
	kq = K.khop_hoa_don("befood", [d, d2], uv)
	la("nối theo mã cùng ngày; khác ngày không nối", (kq[0]["trang_thai"], kq[0]["hoa_don"], kq[1]["trang_thai"]),
		("Đã nối", "SI-1", "Không thấy chứng từ"))
	la("tên kênh trên màn Bill chưa khớp đối tác", K.TEN_KIEU["befood"], "beFood")


@ca("v765 beFood: tiền về theo nội dung 'beFood thanh toan ky', kỳ trong nội dung quyết ứng viên; sao kê ra đối tác befood, hình thức BeFood")
def _():
	nd = "1000001 beFood thanh toan ky 05112026 06112026"
	la("kỳ trong nội dung", K.khoang_ky_noi_dung("befood", nd), ("2026-11-05", "2026-11-06"))
	la("một ngày", K.khoang_ky_noi_dung("befood", "1000001 beFood thanh toan ky 07122026"), ("2026-12-07", "2026-12-07"))
	la("ngày sai không đoán", K.khoang_ky_noi_dung("befood", "beFood thanh toan ky 31022026 01032026"), None)
	la("đúng kỳ", K.thuoc_ky("befood", nd, ("2026-11-05", "2026-11-05")), True)
	la("kỳ khác không bao giờ là ứng viên", K.thuoc_ky("befood", nd, ("2026-11-07", "2026-11-07")), False)
	gd = [dict(name="G1", ngay="2026-11-07", mo_ta=nd), dict(name="G2", ngay="2026-11-07", mo_ta="Grab TT 1 Tran Cao Van")]
	dung_ky, khong_ngay, mau = K._ung_vien_tien_ve("befood", "2026-11-05", "2026-11-09", gd, ky=("2026-11-05", "2026-11-06"))
	la("chỉ tiền beFood đúng kỳ là ứng viên", ([g["name"] for g in dung_ky], khong_ngay), (["G1"], []))
	la("tự nhận được (có mẫu nội dung)", K.ly_do_khong_tu_nhan("befood"), "")
	la("sao kê: nhóm đối tác, đối tác beFood", (T.nhom_cua(nd, T.NHOM_VAO), T.doi_tac_cua(nd)), ("doi_tac", "befood"))
	la("hình thức thanh toán của đối tác", P.DOI_TAC["befood"][3], "BeFood")
	la("nguồn đối soát của phí trùng tên nguồn của mẫu", P.DOI_TAC["befood"][1], M.doc(_tep())["vendor"])
	dung("có trong danh sách chọn đối tác của phí", "befood" in P.THU_TU)
	la("hoá đơn phí beFood đoán đúng đối tác", P.doan_doi_tac("Công ty Mẫu", "Phí dịch vụ beFood tháng 11"), "befood")
	la("cước Be for Business không phải beFood", P.doan_doi_tac("Công ty Be Mẫu", "Cước vận chuyển tháng 11"), None)


@ca("v765 Codex #701: nội dung ghi kỳ mà ngày không tồn tại hay khoảng đảo thì không tự nhận tiền về (mọi nguồn có kỳ trong nội dung), khác nội dung không ghi kỳ")
def _():
	ky = ("2026-12-07", "2026-12-07")
	sai = [("befood", "1000001 beFood thanh toan ky 31022026 01032026"), ("befood", "1000001 beFood thanh toan ky 08122026 07122026"),
		("shopeefood", "SHOPEEPAY ShopeeFood thanh toan tu dong 31 02 2026"),
		("payoo_the", "Payoo TT TD ngay 30.02 31.02.2026.VAGABOND TONG"), ("payoo_qr", "PAYOO TT TD NGAY 31.02.2026.VAGABOND TONG"),
		("onepay_ngay", "PVS0000001 OnePay tam ung VAGABOND QT 17h 31 02 26 den 17h 01 03 26"),
		("onepay_ngay", "PVS0000001 OnePay tam ung VAGABOND QT 17h 06 12 26 den 17h 31 02 26")]
	for mau, nd in sai:
		la("kỳ sai %s: không thuộc kỳ" % mau, (K.ky_sai_noi_dung(mau, nd), K.thuoc_ky(mau, nd, ky)), (True, False))
		gd = [dict(name="G1", ngay="2026-12-08", tien=323000, mo_ta=nd)]
		tt, ds, _gc = K.khop_ngan_hang(mau, 323000, "2026-12-07", "2026-12-10", gd, ky=ky)
		la("kỳ sai %s: không tự nhận dù trùng tiền" % mau, (tt, ds), ("Chưa thấy tiền về", []))
	khong = [("befood", "1000001 beFood chuyen tien"), ("shopeefood", "SHOPEEPAY ShopeeFood thanh toan tu dong"),
		("onepay_ngay", "PVS0000001 OnePay tam ung VAGABOND QT 17h 06 12 26 den 17")]
	for mau, nd in khong:
		la("không ghi kỳ (hay kỳ bị cắt) %s: không phải kỳ sai" % mau, K.ky_sai_noi_dung(mau, nd), False)
	gd = [dict(name="G1", ngay="2026-12-08", tien=323000, mo_ta="1000001 beFood chuyen tien")]
	la("beFood không ghi kỳ, trùng tiền: luật cũ vẫn nhận", K.khop_ngan_hang("befood", 323000, "2026-12-07", "2026-12-10", gd, ky=ky)[:2],
		("Đã thấy tiền về", ["G1"]))
	gd = [dict(name="G1", ngay="2026-12-08", tien=323000, mo_ta="1000001 beFood thanh toan ky 07122026 07122026")]
	la("beFood đúng kỳ, trùng tiền: nhận", K.khop_ngan_hang("befood", 323000, "2026-12-07", "2026-12-10", gd, ky=ky)[:2],
		("Đã thấy tiền về", ["G1"]))
