"""v747 Lên đơn chat thẳng vào ERP (anh Việt duyệt 08/12/2026, bật sau Noel).

Ca kiểm tầng khung:
  - phép thuần của don_chat_erp: mã CHT theo tháng, cách trả (thẻ chưa mở),
    dòng phiếu đặt và tổng từ MỘT nơi tính (hop_thu_thuan.tinh_tong), ghi chú;
  - hop_thu_don.len_don trên kho giả: công tắc tắt thì không đụng đường ERP;
    bật thì lập phiếu đặt, KHÔNG gọi Pancake, bấm lại trả đơn cũ, thẻ qua link
    và nháp đang ở Pancake bị chặn trước khi lập phiếu;
  - gui_qr đơn ERP đi đường yeu_cau_qr (mã QR tại máy), không xin QR Pancake,
    câu gửi khách không có số tài khoản.
Dữ liệu giả cùng dạng, không đụng site.
"""

import datetime as dt
import json
import unittest.mock as um

from vagabond.khung.kiem_thu.nen import Doi, ca, dung, la, nem
from vagabond.khung.kiem_thu.thu_hop_thu_729 import BAY_GIO, CD_BAT, Kho, Moi, _ht_mo, _mo_dun_gia, frappe

from vagabond import don_chat_erp as dce  # noqa: E402
from vagabond import hop_thu_thuan as t  # noqa: E402


def _p(**k):
	p = {"ten": "Chị Thử", "sdt": "0900000747", "nguoi_nhan_la_nguoi_dat": 1, "tai_quay": 0, "dia_chi": "12 Đường Thử, Phường Kiểm",
		"cua_hang": "D1", "ngay": "2026-12-24", "khung_gio": "13h - 15h", "thanh_toan": "chuyen_khoan", "sales": "sales@thu.vn",
		"mon": [{"ma": "M1", "sl": 2, "gia": 390000}], "phi_giao": 35000, "mien_phi": 0, "giam": 20000, "ly_do_giam": "Khách quen",
		"the": ["Quà tặng"]}
	p.update(k)
	return p


@ca("v747 mã đơn CHT: CHT + yymm + D + 4 số, tăng trong tháng, sang tháng mới về 0001; mã tháng khác hay rác không làm nhảy số")
def _ma():
	la("đầu tháng", dce.ma_tiep_theo("", "2026-12-08"), "CHT2612D0001")
	la("tăng", dce.ma_tiep_theo("CHT2612D0041", "2026-12-31"), "CHT2612D0042")
	la("sang tháng", dce.ma_tiep_theo("CHT2612D9999", "2027-01-01"), "CHT2701D0001")
	la("mã rác", dce.ma_tiep_theo("CHT2612DAB", "2026-12-08"), "CHT2612D0001")
	dung("khớp mẫu mã", bool(dce.RE_MA.fullmatch(dce.ma_tiep_theo("", "2026-12-08"))))
	# Bẫy thật: mã tám chữ số liền (CHT26120008) bị cửa gửi chặn như số tài khoản.
	dung("câu gửi QR với mã CHT không bị chặn như số tài khoản",
		not t.so_tai_khoan_trong(t.cau_gui_qr(dce.ma_tiep_theo("CHT2612D0041", "2026-12-08"), 1175000, "https://order.thevagabondpatisserie.com/tt?m=ab12cd")))


@ca("v747 cách trả: Chuyển khoản QR và Tiền mặt mở; Thẻ qua link chưa mở cho đơn ERP có câu nói chọn cách khác; trống thì báo chưa chọn")
def _cach_tra():
	la("chuyển khoản", dce.cach_tra("chuyen_khoan"), ("Chuyển khoản", ""))
	la("tiền mặt", dce.cach_tra("tien_mat"), ("Tiền mặt", ""))
	dung("thẻ bị chặn có câu", "Thẻ qua link chưa mở" in dce.cach_tra("the")[1])
	la("trống", dce.cach_tra(None), ("", "Chưa chọn cách thanh toán."))


@ca("v747 dòng phiếu đặt: tổng = tinh_tong (một nơi tính); phí giao là một dòng dịch vụ khi khách trả phí; miễn phí hay nhận tại quầy thì không có dòng phí; giảm đi riêng, không nuốt vào giá món")
def _dong():
	p = _p()
	d = dce.dong_phieu_dat(p, "PHI")
	mong = t.tinh_tong(p["mon"], p["phi_giao"], p["mien_phi"], p["giam"], 0)
	la("tổng một nguồn", (d["tong"], d["giam"], d["phi"]), (mong["tong"], 20000, 35000))
	la("dòng", [(x["item_code"], x["qty"], x["rate"], x["price_list_rate"], x["delivery_date"]) for x in d["dong"]],
		[("M1", 2, 390000, 390000, "2026-12-24"), ("PHI", 1, 35000, 35000, "2026-12-24")])
	dung("cộng dòng trừ giảm ra đúng tổng", sum(x["qty"] * x["rate"] for x in d["dong"]) - d["giam"] == d["tong"])
	la("miễn phí: không dòng phí", [x["item_code"] for x in dce.dong_phieu_dat(_p(mien_phi=1), "PHI")["dong"]], ["M1"])
	tq = t.chuan_nhap(_p(tai_quay=1), {"M1"}, {"sales@thu.vn"}, {"D1"})[0]
	tq["mon"] = [{"ma": "M1", "sl": 2, "gia": 390000}]
	la("tại quầy: phí về 0 ở cửa chuẩn hoá, không dòng phí", [x["item_code"] for x in dce.dong_phieu_dat(tq, "PHI")["dong"]], ["M1"])
	la("món sl 0 bị bỏ", dce.dong_phieu_dat(_p(mon=[{"ma": "M1", "sl": 0, "gia": 1}], phi_giao=0), "PHI")["dong"], [])


@ca("v747 ghi chú phiếu đặt: mang mã nháp, cửa hàng, Sales, thẻ, người nhận riêng, địa chỉ giao, ngày và khung giờ; không có dãy giống số tài khoản")
def _ghi_chu():
	g = dce.ghi_chu(_p(nguoi_nhan_la_nguoi_dat=0, ten_nhan="Anh Nhận", sdt_nhan="0911000747"), "DHT-9", "Sales Thử", "Facebook", "Điểm D1")
	for chu in ("Mã nháp chat tư vấn: DHT-9", "Điểm D1", "Sales chốt đơn: Sales Thử", "Thẻ: Quà tặng", "Người nhận: Anh Nhận 0911000747",
			"Giao tới: 12 Đường Thử", "Nhận ngày 2026-12-24, khung 13h - 15h"):
		dung("có: " + chu, chu in g)
	dung("không có số tài khoản", not t.so_tai_khoan_trong(g))
	dung("tại quầy: không dòng Giao tới", "Giao tới" not in dce.ghi_chu(_p(tai_quay=1), "DHT-9", "", ""))
	# Codex #683: lời chúc không được rơi mất khi lên đơn ERP.
	dung("có lời chúc", "Lời chúc in trên cờ: Chúc mừng sinh nhật Bé Na" in dce.ghi_chu(_p(loi_chuc=" Chúc mừng sinh nhật Bé Na "), "DHT-9", "", ""))
	dung("không lời chúc thì không dòng", "Lời chúc" not in dce.ghi_chu(_p(), "DHT-9", "", ""))
	la("ô lời chúc", (dce.loi_chuc(_p(loi_chuc="  Chúc mừng ")), dce.loi_chuc(_p()), len(dce.loi_chuc(_p(loi_chuc="a" * 300)))), ("Chúc mừng", "", 200))


@ca("v747 tiền của đơn: phiếu nháp đã chiếm sao kê tính là đã chuyển nhưng chưa ghi sổ; phiếu huỷ không tính; còn phải thu không âm")
def _tien():
	ds = [{"so_tien": 300000, "docstatus": 1}, {"so_tien": 200000, "docstatus": 0}, {"so_tien": 999, "docstatus": 2}]
	la("tóm tắt", dce.tom_tat_tien(800000, ds), {"tong": 800000, "da_chuyen": 500000, "da_ghi_so": 300000, "phieu_nhap": 1,
		"con_lai": 300000.0})
	la("dư không âm", dce.tom_tat_tien(100000, ds)["con_lai"], 0.0)


def _don(kho, ten, trang_thai="Nháp", **p):
	kho.bang["Vagabond Don Hop Thu"][ten] = {"name": ten, "doctype": "Vagabond Don Hop Thu", "hoi_thoai": "HT-1",
		"trang_thai": trang_thai, "du_lieu": json.dumps(_p(**p)), "tong": 0, "khach": "KH-1"}


def _chay_len_don(kho, ten, bat=1):
	from vagabond import hop_thu_don as hd

	lap, gui = [], []

	def lap_phieu(ma_nhap, p, khach, ten_sales, nguon, ch):
		lap.append((ma_nhap, khach, p["thanh_toan"]))
		return Doi(name="SAL-ORD-1", vgb_cht_ma="CHT2612D0007", rounded_total=1175000, grand_total=1175000)

	gan = []
	with Moi(kho), um.patch.object(dce, "bat", lambda: bat), um.patch.object(dce, "lap_phieu_dat", lap_phieu), \
			um.patch.object(dce, "khach_cua", lambda k, s, n: k or "KH-MOI"), \
			um.patch.object(hd, "_sach", lambda p: (p, [])), um.patch.object(hd, "_them_gia", lambda x: x), \
			um.patch.object(hd, "_gan_don", lambda d, ht, p, pid, did, phieu_dat=None: gan.append((d.name, pid, did, phieu_dat))), \
			um.patch("vagabond.pickup.ds", lambda: [{"ma": "D1", "nhan": "Điểm D1"}], create=True), \
			um.patch.object(frappe.db, "get_value", kho.get_value, create=True), \
			_mo_dun_gia("don_hang", _gui_pancake=lambda *a: gui.append(a) or (200, {}, None)), \
			_mo_dun_gia("don_web", phan_loai_pancake=lambda *a: {"ket_qua": "da_nhan"}), \
			_mo_dun_gia("tang_qua_don", con_phai_cho=lambda s: False):
		try:
			r = hd.len_don(ten)
		except Exception as e:  # noqa: BLE001
			r = {"loi": str(e)}
	return r, lap, gui, gan


@ca("v747 Tạo đơn khi bật Lên đơn chat vào ERP: lập phiếu đặt CHT cho đúng bản nháp, KHÔNG gửi Pancake, gắn mã CHT và phiếu đặt vào bản nháp; bấm lại khi đã lên trả đơn cũ, không lập thêm")
def _len_don_erp():
	kho = Kho(CD_BAT)
	_ht_mo(kho)
	_don(kho, "DHT-1")
	r, lap, gui, gan = _chay_len_don(kho, "DHT-1")
	la("kết quả", (r.get("ok"), r.get("ma_don"), r.get("erp")), (1, "CHT2612D0007", 1))
	la("lập đúng một phiếu cho bản nháp", lap, [("DHT-1", "KH-1", "chuyen_khoan")])
	la("gắn mã CHT và phiếu đặt", gan, [("DHT-1", "", "CHT2612D0007", "SAL-ORD-1")])
	la("không gửi Pancake", gui, [])
	_don(kho, "DHT-2", "Đã lên đơn")
	kho.bang["Vagabond Don Hop Thu"]["DHT-2"]["ma_don"] = "CHT2612D0003"
	r2, lap2, gui2, _g = _chay_len_don(kho, "DHT-2")
	la("bấm lại: trả đơn cũ", (r2.get("ma_don"), r2.get("lap"), lap2, gui2), ("CHT2612D0003", 1, [], []))


@ca("v747 Tạo đơn ERP bị chặn TRƯỚC khi lập phiếu: thẻ qua link chưa mở; nháp đang gửi Pancake từ lúc chưa bật; thiếu thông tin báo một lượt")
def _len_don_chan():
	kho = Kho(CD_BAT)
	_ht_mo(kho)
	_don(kho, "DHT-3", thanh_toan="the")
	r, lap, gui, _g = _chay_len_don(kho, "DHT-3")
	dung("thẻ bị chặn: " + r.get("loi", ""), "Thẻ qua link chưa mở" in r.get("loi", "") and not lap and not gui)
	_don(kho, "DHT-4", "Đang gửi")
	r, lap, gui, _g = _chay_len_don(kho, "DHT-4")
	dung("nháp đang ở Pancake: " + r.get("loi", ""), "đã gửi sang Pancake" in r.get("loi", "") and not lap and not gui)
	_don(kho, "DHT-5", ngay="", khung_gio="")
	r, lap, gui, _g = _chay_len_don(kho, "DHT-5")
	dung("thiếu ngày và khung giờ báo một lượt", "Chưa chọn ngày nhận" in r.get("loi", "") and "Chưa chọn khung giờ" in r.get("loi", "") and not lap)


@ca("v747 công tắc TẮT (mặc định): Tạo đơn đi đường Pancake cũ, không lập phiếu đặt ERP")
def _cong_tac_tat():
	kho = Kho(CD_BAT)
	_ht_mo(kho)
	_don(kho, "DHT-6", "Đã lên đơn")
	kho.bang["Vagabond Don Hop Thu"]["DHT-6"]["ma_don"] = "9003"
	c = Doi(pancake_shop_id="67")
	with um.patch("vagabond.lib.cfg", lambda: c, create=True), um.patch("vagabond.lib.key", lambda *a: "khoa-gia", create=True):
		r, lap, gui, _g = _chay_len_don(kho, "DHT-6", bat=0)
	la("đi đường Pancake (đơn cũ đã lên)", (r.get("ma_don"), r.get("erp"), lap), ("9003", None, []))
	la("chưa từng lưu công tắc là tắt", _bat_khi_singles([]), 0)
	la("đã bật", _bat_khi_singles([("1",)]), 1)


def _bat_khi_singles(hang):
	db = Doi(sql=lambda *a, **k: hang)
	with um.patch.object(frappe, "db", db, create=True):
		return dce.bat()


@ca("v747 Gửi QR đơn ERP: đi đường yeu_cau_qr (mã QR tại máy, mã CHT), không xin QR Pancake; câu gửi khách có link, không có số tài khoản")
def _gui_qr_erp():
	from vagabond import hop_thu_don as hd

	kho = Kho(CD_BAT)
	_ht_mo(kho)
	_don(kho, "DHT-7", "Đã lên đơn")
	kho.bang["Vagabond Don Hop Thu"]["DHT-7"].update({"ma_don": "CHT2612D0008", "phieu_dat": "SAL-ORD-8", "tong": 1175000})
	gui, pancake = [], []
	yc = Doi(name="YC-1", so_tien=1175000, ma_bam="ab12cd")
	with Moi(kho) as hk, um.patch.object(dce, "yeu_cau_qr", lambda so, sdt, ten: yc if so == "SAL-ORD-8" else None), \
			um.patch.object(hk, "gui_trong_khoa", lambda ht, chu, *a: gui.append(chu) or {"ok": 1}), \
			um.patch("vagabond.lib.cfg", lambda: Doi(), create=True), \
			_mo_dun_gia("thanh_toan", chuan_bi_yeu_cau=lambda *a: pancake.append(a),
				link_yeu_cau=lambda c, y: "https://order.thevagabondpatisserie.com/tt?m=" + y.ma_bam):
		r = hd.gui_qr("DHT-7")
	la("không xin QR Pancake", pancake, [])
	la("link của yêu cầu", (r["link"], r["so_tien"], r["lech"]), ("https://order.thevagabondpatisserie.com/tt?m=ab12cd", 1175000, 0))
	dung("câu gửi có mã đơn CHT", gui and "CHT2612D0008" in gui[0])
	dung("câu gửi không có số tài khoản", gui and not t.so_tai_khoan_trong(gui[0]))


@ca("v747 nhịp quét: chỉ phiếu đặt chuyển khoản còn phải thu; ca bench truyền chi_phieu thì chỉ đụng phiếu của ca; một phiếu hỏng không chặn phiếu sau")
def _quet():
	hoi, khop = [], []

	def get_all(dtp, filters=None, **k):
		hoi.append(filters)
		return [x for x in ("SO-A", "SO-B") if x in filters.get("name", ["in", ["SO-A", "SO-B"]])[1]]

	def khop_don(ten):
		khop.append(ten)
		if ten == "SO-A":
			raise ValueError("hỏng")
	db = Doi(commit=lambda: None, rollback=lambda: None)
	with um.patch.object(frappe, "get_all", get_all, create=True), um.patch.object(frappe, "db", db, create=True), \
			um.patch.object(frappe, "log_error", lambda *a, **k: None, create=True), \
			um.patch.object(frappe, "get_traceback", lambda: "", create=True), um.patch.object(dce, "khop_don", khop_don), \
			_mo_dun_gia("loi_csdl", chet_giao_dich=lambda e: False):
		dce.quet()
		dce.quet(chi_phieu=["SO-B"])
		dce.quet(chi_phieu=[])
	la("lọc chuyển khoản còn phải thu", (hoi[0]["vgb_cht_tt"], hoi[0]["docstatus"], hoi[0]["per_billed"]), ("Chuyển khoản", 1, ["<", 100]))
	la("phiếu hỏng không chặn phiếu sau; chi_phieu chỉ đụng phiếu ca", khop, ["SO-A", "SO-B", "SO-B"])
	la("chi_phieu rỗng không đụng phiếu nào", hoi[2]["name"], ["in", ["__khong__"]])


@ca("v747 tài khoản ảo SePay: mã đơn gửi SePay (lần sau thêm L<lần>, vẫn thấy mã CHT, đủ 6-15 ký tự); dùng lại yêu cầu cùng số tiền còn hạn; phản hồi SePay đọc thành câu cho Sales, không lộ số tài khoản")
def _va_thuan():
	from vagabond.khop_sao_ke import co_ma

	ma = "CHT2612D0008"
	la("lần 1", dce.ma_don_sepay(ma, 1), ma)
	la("lần 3", dce.ma_don_sepay(ma, 3), "CHT2612D0008L3")
	dung("mã lần sau vẫn khớp mã CHT", co_ma("NHAN TIEN " + dce.ma_don_sepay(ma, 12), ma))
	dung("không khớp nhầm đơn khác", not co_ma(dce.ma_don_sepay("CHT2612D0081", 2), ma))
	dung("Shinhan 6-15 ký tự chữ số", all(6 <= len(dce.ma_don_sepay(ma, n)) <= 15 and dce.ma_don_sepay(ma, n).isalnum() for n in (1, 2, 99)))
	bg = dt.datetime(2026, 12, 8, 10, 0)
	cu = [{"name": "YC-A", "so_tien": 500000, "vgb_het_han": bg + dt.timedelta(days=2)},
		{"name": "YC-B", "so_tien": 1175000, "vgb_het_han": bg + dt.timedelta(minutes=5)},
		{"name": "YC-C", "so_tien": 1175000, "vgb_het_han": bg + dt.timedelta(days=1)}]
	la("cùng số tiền, còn hạn", dce.dung_lai_yeu_cau(cu, 1175000, bg), "YC-C")
	la("sắp hết hạn thì không dùng lại", dce.dung_lai_yeu_cau(cu[:2], 1175000, bg), "")
	la("số tiền đổi thì không dùng lại", dce.dung_lai_yeu_cau(cu, 900000, bg), "")
	la("yêu cầu cũ chưa có hạn vẫn dùng lại", dce.dung_lai_yeu_cau([{"name": "YC-D", "so_tien": 1, "vgb_het_han": None}], 1, bg), "YC-D")
	ok = {"status": "success", "data": {"order_code": ma, "va_number": "963NQD0001", "amount": 1175000}}
	la("thành công", dce.doc_tra_loi_sepay(201, ok)[0]["va_number"], "963NQD0001")
	for ma_http, j, chu in ((400, {"code": "bank_account_not_enterprise"}, "chưa được SePay bật"), (409, {}, "trùng mã"),
			(503, {"code": "shinhan_connection_error"}, "Shinhan chưa trả lời"), (401, {}, "khoá API"), (0, {}, "mã 0"),
			(200, {"data": {"order_code": ma}}, "chưa cấp")):
		d, loi = dce.doc_tra_loi_sepay(ma_http, j)
		dung("lỗi %s có câu" % ma_http, not d and chu in loi and not t.so_tai_khoan_trong(loi))


@ca("v747 tiền vào tài khoản ảo: webhook giữ trường code của SePay (chỉ chữ số); bộ khớp đọc cả ô mã SePay nên nội dung khách sửa mất mã vẫn khớp đúng đơn")
def _va_sao_ke():
	from vagabond import sepay
	from vagabond import ung_truoc_don as utd
	from vagabond.khop_sao_ke import co_ma

	la("giữ chữ số", sepay.ma_sepay_cua(" CHT2612D0008-L2 "), "CHT2612D0008L2")
	la("rỗng", (sepay.ma_sepay_cua(None), sepay.ma_sepay_cua("")), ("", ""))
	g = utd.dien_dong({"description": "chuyen tien banh", "reference_number": "FT1", "deposit": 100, "vgb_ma_sepay": "CHT2612D0008L2"})
	dung("mô tả có mã SePay", co_ma(g["mo_ta"], "CHT2612D0008"))
	g = utd.dien_dong({"description": "chuyen tien banh", "reference_number": "FT1", "deposit": 100})
	dung("dòng cũ không có ô vẫn đọc được", not co_ma(g["mo_ta"], "CHT2612D0008"))


@ca("v747 xin tài khoản ảo: chưa khai mã tài khoản Shinhan trên SePay thì chặn có câu, không gọi SePay; SePay báo trùng mã thì tự lấy lần kế tiếp")
def _va_xin():
	goi = []
	with um.patch.object(dce, "_tk_va", lambda: ""), um.patch.object(dce, "_tao_don_sepay", lambda *a: goi.append(a)), \
			um.patch.object(frappe, "throw", lambda m, *a, **k: (_ for _ in ()).throw(ValueError(m)), create=True):
		try:
			dce.yeu_cau_qr("SO-1", "0900000747", "Chị Thử")
			dung("phải chặn", False)
		except ValueError as e:
			dung("câu chặn", "Chưa khai tài khoản ảo" in str(e))
	la("không gọi SePay", goi, [])
	tl = [(409, {}), (409, {}), (200, {"data": {"order_code": "CHT2612D0008L3", "va_number": "963NQD3", "amount": 1175000,
		"expired_at": "2026-12-11 10:00:00"}})]

	def tao(ba, ma, tien):
		goi.append(ma)
		return tl.pop(0)
	luu = []
	db = Doi(sql=lambda *a, **k: [], count=lambda *a, **k: 0, set_value=lambda *a, **k: None)
	moi = Doi(insert=lambda **k: luu.append(1))
	with um.patch.object(dce, "_tk_va", lambda: "ba-1"), um.patch.object(dce, "_tao_don_sepay", tao), \
			um.patch.object(dce, "tom_tat", lambda *a, **k: {"huy": 0, "cach": dce.PT_CK, "con_lai": 1175000, "ma": "CHT2612D0008",
				"tong": 1175000, "da_chuyen": 0}), \
			um.patch.object(frappe, "db", db, create=True), um.patch.object(frappe, "get_all", lambda *a, **k: [], create=True), \
			um.patch.object(frappe, "new_doc", lambda dtp: moi, create=True), um.patch.object(dce, "now_datetime", lambda: BAY_GIO), \
			_mo_dun_gia("lib", sdt84=lambda s: s, cfg=lambda: Doi()):
		r = dce.yeu_cau_qr("SO-1", "0900000747", "Chị Thử")
	la("tự lấy lần kế tiếp khi trùng", goi, ["CHT2612D0008", "CHT2612D0008L2", "CHT2612D0008L3"])
	la("lưu yêu cầu với mã SePay lần 3", (r.vgb_sepay_don, r.stk_ao, r.so_tien, luu), ("CHT2612D0008L3", "963NQD3", 1175000, [1]))


_ = (dt, nem, BAY_GIO)
