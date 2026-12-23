# -*- coding: utf-8 -*-
"""v674 Chi phí quảng cáo Meta: đọc số đã tiêu (quang_cao_meta) và bút toán tháng theo
sao kê thẻ (chi_phi_meta).

Ca chốt theo danh sách tối thiểu trong prompt anh Việt dán 18/11/2026 (mục 5):
nhiều trang và lỗi trang cuối; qua ngày, qua tháng theo múi giờ tài khoản; giá trị 0,
rỗng, None; chạy lại; mã lỗi và che bí mật; hai tiền tệ; hoàn tiền và phí thẻ; một
giao dịch ở cả hai định dạng sao kê; sao kê lệch tháng; thiếu sao kê; chống ghi chi
phí hai lần. Phần quyền và bút toán sửa tay nằm ở thu_chi_phi_242_674 (khuôn chung).
"""

import unittest.mock as um
from datetime import date, datetime, timezone

from vagabond.khung.kiem_thu.nen import ca, dung, gia_lap, la, nem

gia_lap()

from vagabond import chi_phi_meta as M  # noqa: E402
from vagabond import quang_cao_meta as Q  # noqa: E402
from vagabond.patches import v674_meta_doc_lai as P  # noqa: E402


# ------------------------------------------------------------ đọc số đã tiêu


@ca("v674 Meta cài đặt: 0 ở Đọc lại hợp lệ, None và rỗng báo thiếu, tắt thì không đòi gì, mã tài khoản sai dạng nêu đúng mã")
def _cai_dat():
	cfg, loi = Q.doc_cai_dat({"bat": 1, "co_ma": True, "tai_khoan": "act_123456\n 7654321 ,act_123456", "tu_ngay": "2026-11-01", "doc_lai": 0})
	la("không lỗi", loi, [])
	la("doc_lai 0 giữ là 0", cfg["doc_lai"], 0)
	la("tài khoản chuẩn hoá, bỏ trùng, giữ thứ tự", cfg["tai_khoan"], ["act_123456", "act_7654321"])
	_c, loi = Q.doc_cai_dat({"bat": 1, "co_ma": True, "tai_khoan": "act_123456", "tu_ngay": "2026-11-01", "doc_lai": None})
	dung("None báo thiếu", any("đọc lại" in x for x in loi))
	_c, loi = Q.doc_cai_dat({"bat": 1, "co_ma": True, "tai_khoan": "act_123456", "tu_ngay": "2026-11-01", "doc_lai": ""})
	dung("rỗng báo thiếu", any("đọc lại" in x for x in loi))
	_c, loi = Q.doc_cai_dat({"bat": 1, "co_ma": False, "tai_khoan": "abc", "tu_ngay": None, "doc_lai": 40})
	la("bốn lỗi", len(loi), 4)
	dung("nêu mã sai", any("abc" in x for x in loi))
	cfg, loi = Q.doc_cai_dat({"bat": 0})
	la("tắt thì không lỗi", (cfg["bat"], loi), (0, []))
	la("patch gieo 3 khi trống", (P.gia_tri_gieo(None), P.gia_tri_gieo("")), (3, 3))
	la("patch giữ 0", P.gia_tri_gieo("0"), None)
	la("patch giữ 7", P.gia_tri_gieo(7), None)


@ca("v674 Meta múi giờ: ngày đã xong cắt theo múi giờ tài khoản, qua ngày và qua tháng; múi giờ sai thì ném")
def _mui_gio():
	luc = datetime(2026, 12, 1, 3, 0, tzinfo=timezone.utc)  # 10:00 ngày 1/12 ở Sài Gòn, 19:00 ngày 30/11 ở Los Angeles
	la("Sài Gòn: hôm qua là 30/11", Q.ngay_da_xong(luc, "Asia/Ho_Chi_Minh"), date(2026, 11, 30))
	la("Los Angeles: hôm qua là 29/11", Q.ngay_da_xong(luc, "America/Los_Angeles"), date(2026, 11, 29))
	nem("múi giờ sai", lambda: Q.ngay_da_xong(luc, "Sao/Hoa"), ValueError)
	nem("giờ không có múi", lambda: Q.ngay_da_xong(datetime(2026, 12, 1), "Asia/Ho_Chi_Minh"), ValueError)


@ca("v674 Meta khoảng đọc: lần đầu từ ngày bắt đầu, đọc lại N ngày gần nhất, đọc bù ngày lỡ, không đọc trước ngày bắt đầu")
def _khoang():
	tn = date(2026, 11, 1)
	la("lần đầu", Q.khoang_doc(date(2026, 11, 17), tn, 3, None), (tn, date(2026, 11, 17)))
	la("đọc lại 3 ngày", Q.khoang_doc(date(2026, 11, 17), tn, 3, date(2026, 11, 16)), (date(2026, 11, 14), date(2026, 11, 17)))
	la("0 ngày: chỉ hôm qua", Q.khoang_doc(date(2026, 11, 17), tn, 0, date(2026, 11, 16)), (date(2026, 11, 17), date(2026, 11, 17)))
	la("lỡ 5 ngày: đọc bù", Q.khoang_doc(date(2026, 11, 17), tn, 1, date(2026, 11, 10)), (date(2026, 11, 11), date(2026, 11, 17)))
	la("chưa tới ngày bắt đầu", Q.khoang_doc(date(2026, 10, 31), tn, 3, None), None)
	la("đọc lại không lùi quá ngày bắt đầu", Q.khoang_doc(date(2026, 11, 2), tn, 5, date(2026, 11, 1)), (tn, date(2026, 11, 2)))
	la("cửa sổ 31 ngày", [(str(a), str(b)) for a, b in Q.chia_cua_so(date(2026, 10, 1), date(2026, 11, 5))],
		[("2026-10-01", "2026-10-31"), ("2026-11-01", "2026-11-05")])


def _trang(du_lieu, tiep=None):
	return {"data": du_lieu, "paging": ({"next": tiep} if tiep else {})}


def _dong(ngay, cd, tien, tt="VND"):
	return {"date_start": ngay, "date_stop": ngay, "campaign_id": cd, "campaign_name": "Chiến dịch " + cd, "spend": tien, "account_currency": tt}


@ca("v674 Meta nhiều trang: đọc hết mọi trang; trang cuối lỗi thì ném, không trả số một phần; trang kế ngoài máy chủ Meta thì dừng")
def _trang_meta():
	t1 = _trang([_dong("2026-11-16", "1", "100000")], "https://graph.facebook.com/v23.0/act_1/insights?after=X&access_token=EAAbimat")
	t2 = _trang([_dong("2026-11-17", "1", "0")])
	goi = []
	with um.patch.object(Q, "_goi", lambda url, params, ma: goi.append(url) or (t1 if len(goi) == 1 else t2)):
		d = Q.doc_insights("act_1", "EAAbimat", "v23.0", date(2026, 11, 16), date(2026, 11, 17))
	la("đủ hai trang", [(str(x["ngay"]), x["so_tien"]) for x in d], [("2026-11-16", 100000.0), ("2026-11-17", 0.0)])
	la("số 0 thật được giữ", d[1]["so_tien"], 0.0)

	def loi_trang_2(url, params, ma):
		goi.append(url)
		if len(goi) > 1:
			raise Q.LoiMeta(Q.LOI_MAY_CHU, "HTTP 500")
		return t1
	goi.clear()
	with um.patch.object(Q, "_goi", loi_trang_2):
		nem("trang cuối lỗi thì ném", lambda: Q.doc_insights("act_1", "m", "v23.0", date(2026, 11, 16), date(2026, 11, 17)), Q.LoiMeta)
	xau = _trang([_dong("2026-11-16", "1", "100")], "https://evil.example.com/x?access_token=m")
	with um.patch.object(Q, "_goi", lambda url, params, ma: xau):
		nem("trang kế ngoài máy chủ Meta", lambda: Q.doc_insights("act_1", "m", "v23.0", date(2026, 11, 16), date(2026, 11, 16)), Q.LoiMeta)
	la("url hợp lệ", Q.url_ke_hop_le("https://graph.facebook.com/v23.0/act_1/insights?after=1"), True)
	la("http thường", Q.url_ke_hop_le("http://graph.facebook.com/x"), False)
	la("máy chủ giả mạo", Q.url_ke_hop_le("https://graph.facebook.com.evil.com/x"), False)
	la("có tên đăng nhập", Q.url_ke_hop_le("https://u:p@graph.facebook.com/x"), False)


@ca("v674 Meta dòng dữ liệu: ngày bắt đầu khác ngày kết thúc, thiếu chiến dịch, số sai dạng hay âm đều ném; không đoán số")
def _dong_du_lieu():
	nem("hai ngày", lambda: Q.doc_dong({"date_start": "2026-11-16", "date_stop": "2026-11-17", "campaign_id": "1", "spend": "1"}), Q.LoiMeta)
	nem("thiếu chiến dịch", lambda: Q.doc_dong(_dong("2026-11-16", "", "1")), Q.LoiMeta)
	nem("số sai", lambda: Q.doc_dong(_dong("2026-11-16", "1", "abc")), Q.LoiMeta)
	nem("số âm", lambda: Q.doc_dong(_dong("2026-11-16", "1", "-5")), Q.LoiMeta)
	nem("thiếu số", lambda: Q.doc_dong({"date_start": "2026-11-16", "date_stop": "2026-11-16", "campaign_id": "1"}), Q.LoiMeta)
	la("làm tròn hai số lẻ", Q.doc_dong(_dong("2026-11-16", "1", "12.345"))["so_tien"], 12.35)


@ca("v674 Meta ghi lại: đọc lại cùng số thì không ghi gì; Meta điều chỉnh thì ghi thay; chiến dịch biến mất về 0; hai tiền tệ một chiến dịch thì ném")
def _ghi_lai():
	moi = [Q.doc_dong(_dong("2026-11-16", "1", "100")), Q.doc_dong(_dong("2026-11-16", "2", "50"))]
	# v805: dòng đã đọc đủ số kết quả (hội thoại, lượt mua, doanh thu theo Meta). Dòng cũ
	# chỉ có tiền thì lượt sau ghi lại một lần (ca thu_bao_cao_sang_805).
	kq = {"hoi_thoai": 0, "luot_mua": 0, "doanh_thu_meta": 0, "co_ket_qua": 1}
	cu = {"act_1:2026-11-16:1": (100.0, "VND", kq), "act_1:2026-11-16:2": (50.0, "VND", kq)}
	ghi, ve0 = Q.ke_hoach_ghi(cu, moi, "act_1", date(2026, 11, 16), date(2026, 11, 16))
	la("chạy lại không đổi", (ghi, ve0), ([], []))
	moi2 = [Q.doc_dong(_dong("2026-11-16", "1", "120"))]
	ghi, ve0 = Q.ke_hoach_ghi(cu, moi2, "act_1", date(2026, 11, 16), date(2026, 11, 16))
	la("ghi thay số mới, không cộng dồn", [(g["khoa"], g["so_tien"]) for g in ghi], [("act_1:2026-11-16:1", 120.0)])
	la("chiến dịch Meta không còn trả về 0", ve0, ["act_1:2026-11-16:2"])
	hai = [Q.doc_dong(_dong("2026-11-16", "1", "100")), Q.doc_dong(_dong("2026-11-16", "1", "5", "USD"))]
	nem("hai tiền tệ", lambda: Q.ke_hoach_ghi({}, hai, "act_1", date(2026, 11, 16), date(2026, 11, 16)), Q.LoiMeta)
	g = Q.gop_theo_ngay([{"ngay": "2026-11-16", "tien_te": "VND", "so_tien": 100}, {"ngay": "2026-11-16", "tien_te": "USD", "so_tien": 5},
		{"ngay": "2026-11-16", "tien_te": "VND", "so_tien": 20}], date(2026, 11, 15), date(2026, 11, 16))
	la("không cộng hai tiền tệ, đủ mọi ngày", g, {"2026-11-15": {}, "2026-11-16": {"VND": 120.0, "USD": 5.0}})


@ca("v674 Meta lỗi: phân loại mã Graph API; che mã truy cập ở mọi chuỗi")
def _loi():
	la("190 hết hạn", Q.phan_loai_loi(190), Q.LOI_HET_HAN)
	la("200 thiếu quyền", Q.phan_loai_loi(200), Q.LOI_QUYEN)
	la("10 thiếu quyền", Q.phan_loai_loi(10), Q.LOI_QUYEN)
	la("17 giới hạn", Q.phan_loai_loi(17), Q.LOI_GIOI_HAN)
	la("mạng 503 không mã", Q.phan_loai_loi(None, None, 503), Q.LOI_MAY_CHU)
	la("100 từ chối", Q.phan_loai_loi(100), Q.LOI_TU_CHOI)
	dung("lỗi tạm tự thử lại", Q.LOI_GIOI_HAN in Q.LOI_TU_THU_LAI and Q.LOI_HET_HAN not in Q.LOI_TU_THU_LAI)
	s = Q.che("GET https://graph.facebook.com/x?access_token=EAAbimatdai123&after=1 lỗi với mã EAAbimatdai123 và EAA" + "x" * 30, "EAAbimatdai123")
	dung("không còn mã", "EAAbimatdai123" not in s and "EAAxxxx" not in s)
	dung("còn phần còn lại", "after=1" in s)
	s2 = Q.che("lỗi khi gọi https://graph.facebook.com/x?after=2&access_token=ABCxyz123")
	dung("không biết trước mã vẫn che tham số access_token", "ABCxyz123" not in s2 and "access_token=***" in s2)


@ca("v674 Meta trạng thái ngày: Chưa đọc, Còn điều chỉnh trong N ngày gần nhất, Đã chốt, Không chi")
def _tt_ngay():
	la("chưa đọc", Q.trang_thai_ngay("2026-11-18", "2026-11-17", 3, True), "Chưa đọc")
	la("còn điều chỉnh", Q.trang_thai_ngay("2026-11-15", "2026-11-17", 3, True), "Meta còn điều chỉnh")
	la("đã chốt", Q.trang_thai_ngay("2026-11-14", "2026-11-17", 3, True), "Đã chốt")
	la("không chi", Q.trang_thai_ngay("2026-11-10", "2026-11-17", 3, False), "Không chi")
	la("chưa đọc lần nào", Q.trang_thai_ngay("2026-11-10", None, 3, True), "Chưa đọc")


# ------------------------------------------------------------ bút toán theo sao kê thẻ


def _sk(nguon, the4, ngd, nbt, dv, tien, n=1, loai="phat_sinh", pi=""):
	ma = "%s:%s:%s:%s:%s:%d" % (the4, ngd, nbt, dv, tien, n)
	s = M.tach_su_kien(ma)
	return {"name": "%s-%s-%d-%s" % (nguon, ngd, n, dv[-4:]), "nguon": nguon, "the4": s["the4"], "ngay_gd": s["ngay_gd"], "ngay_bt": s["ngay_bt"],
		"dv": s["dv"], "tien": tien, "n": n, "phan_loai": M.phan_loai(loai, dv), "purchase_invoice": pi}


@ca("v674 Meta phân loại dòng thẻ: FACEBK là chi Meta; phí ghi FACEBK đi kèm; phí ngoại tệ không rõ để kế toán chọn; lãi, phí thường niên, chi khác không thuộc Meta")
def _phan_loai():
	la("chi", M.phan_loai("phat_sinh", "FACEBK *VKZTV66PJ4"), "meta")
	la("hoàn", M.phan_loai("hoan", "FACEBK *VKZTV66PJ4"), "meta")
	la("chi khác", M.phan_loai("phat_sinh", "ZaloPay*ZALOBUSINESSSO"), "khong")
	la("phí ghi FACEBK", M.phan_loai("phi", "FACEBK FOREIGN FEE"), "phi_meta")
	la("phí ngoại tệ không rõ", M.phan_loai("phi", "FOREIGN TRANSACTION FEE"), "phi_chua_ro")
	la("phí thường niên", M.phan_loai("phi", "Annual Fee"), "khong")
	la("lãi", M.phan_loai("lai", "Interest"), "khong")
	la("tách sự kiện có hai chấm trong đơn vị", M.tach_su_kien("0000:2026-11-01:2026-11-03:A:B:100:2")["dv"], "A:B")
	la("sự kiện hỏng", M.tach_su_kien("0000:abc"), None)


@ca("v674 Meta loại trùng: một giao dịch ở cả PDF lẫn bảng gõ tay tính MỘT lần, giữ cả hai bằng chứng; hai dòng thật trong một bản là hai giao dịch")
def _trung():
	d = [_sk("PDF", "0000", "2026-11-03", "2026-11-05", "FACEBK *A1", 16500000), _sk("XLS", "0000", "2026-11-03", "2026-11-05", "FACEBK *A1", 16500000),
		_sk("PDF", "0000", "2026-11-03", "2026-11-05", "FACEBK *B2", 4000000, 1), _sk("PDF", "0000", "2026-11-03", "2026-11-05", "FACEBK *B2", 4000000, 2),
		_sk("XLS", "0000", "2026-11-03", "2026-11-05", "FACEBK *B2", 4000000, 1), _sk("XLS", "0000", "2026-11-03", "2026-11-05", "FACEBK *B2", 4000000, 2)]
	g = M.gop_giao_dich(d)
	la("ba giao dịch", len(g), 3)
	la("A1 giữ hai bằng chứng", len([x for x in g if "A1" in x["dv"]][0]["bang_chung"]), 2)
	la("B2 hai giao dịch thật", len([x for x in g if "B2" in x["dv"]]), 2)
	dung("không dòng nào chờ chọn", not any(x["can_quyet"] for x in g))


@ca("v674 Meta loại trùng: hai bản đếm lệch nhau thì phần thừa chờ kế toán chọn; chọn xong theo số kế toán")
def _dem_lech():
	d = [_sk("PDF", "0000", "2026-11-03", "2026-11-05", "FACEBK *B2", 4000000, 1), _sk("PDF", "0000", "2026-11-03", "2026-11-05", "FACEBK *B2", 4000000, 2),
		_sk("XLS", "0000", "2026-11-03", "2026-11-05", "FACEBK *B2", 4000000, 1)]
	g = M.gop_giao_dich(d)
	la("hai dòng, dòng hai chờ chọn", [bool(x["can_quyet"]) for x in g], [False, True])
	k = g[1]["can_quyet"]["khoa_quyet"]
	g = M.gop_giao_dich(d, {k: {"gia_tri": "1"}})
	la("kế toán chọn 1", len(g), 1)
	g = M.gop_giao_dich(d, {k: {"gia_tri": "2"}})
	la("kế toán chọn 2", (len(g), any(x["can_quyet"] for x in g)), (2, False))


@ca("v674 Meta nghi trùng khác chữ: cùng thẻ, ngày, số tiền mà chữ đơn vị khác giữa hai bản thì chờ chọn; chọn một thì tính một lần")
def _khac_chu():
	d = [_sk("PDF", "0000", "2026-11-03", "2026-11-05", "FACEBK *A1B2", 900000), _sk("XLS", "0000", "2026-11-03", "2026-11-05", "FACEBK *AIB2", 900000)]
	g = M.gop_giao_dich(d)
	la("hai dòng đều chờ chọn", [x["can_quyet"]["loai"] for x in g], ["trung", "trung"])
	k = g[0]["can_quyet"]["khoa_quyet"]
	g1 = M.gop_giao_dich(d, {k: {"gia_tri": "mot"}})
	la("một giao dịch", (len(g1), len(g1[0]["bang_chung"])), (1, 2))
	g2 = M.gop_giao_dich(d, {k: {"gia_tri": "hai"}})
	la("hai giao dịch", (len(g2), any(x["can_quyet"] for x in g2)), (2, False))


@ca("v674 Meta chọn dòng: đã ghi sổ không lấy lại; đã có hoá đơn mua không lấy; phí không rõ chờ chọn; kế toán bỏ thì không vào")
def _chon():
	d = [_sk("PDF", "0000", "2026-11-03", "2026-11-05", "FACEBK *A1", 1000000), _sk("PDF", "0000", "2026-11-04", "2026-11-06", "FACEBK *C3", 2000000, pi="ACC-PINV-1"),
		_sk("PDF", "0000", "2026-11-05", "2026-11-07", "FACEBK *D4", 3000000), _sk("PDF", "0000", "2026-11-05", "2026-11-07", "FOREIGN TRANSACTION FEE", 30000, loai="phi")]
	g = M.gop_giao_dich(d)
	da = {[x for x in g if "D4" in x["dv"]][0]["khoa"]}
	vao = M.chon_giao_dich(g, {}, da)
	la("chỉ A1 vào", [x["dv"] for x in vao], ["FACEBK *A1"])
	la("trạng thái", sorted(x["trang_thai"] for x in g), sorted([M.GD_VAO, M.GD_CT_KHAC, M.GD_DA_GHI, M.GD_CHO]))
	phi = [x for x in g if x["phan_loai"] == "phi_chua_ro"][0]
	g = M.gop_giao_dich(d)
	vao = M.chon_giao_dich(g, {"chon:" + phi["khoa"]: {"gia_tri": "vao"}}, da)
	la("kế toán chọn phí vào", sorted(x["dv"] for x in vao), ["FACEBK *A1", "FOREIGN TRANSACTION FEE"])
	g = M.gop_giao_dich(d)
	vao = M.chon_giao_dich(g, {"chon:" + phi["khoa"]: {"gia_tri": "bo"}}, da)
	la("kế toán bỏ phí", [x["dv"] for x in vao], ["FACEBK *A1"])


@ca("v674 Meta bút toán: Nợ 6417 chi trừ hoàn, Nợ 6427 phí, Có 3411 tổng; tháng hoàn nhiều hơn chi thì đảo chiều đúng")
def _but_toan():
	vao = [{"phan_loai": "meta", "tien": 16500000}, {"phan_loai": "meta", "tien": -500000}, {"phan_loai": "phi_meta", "tien": 33000}]
	d, qc, phi = M.dong_but_toan(vao, "6417 - TV", "6427 - TV", "3411 - TV", "Marketing - TV", "2026-11")
	la("số", (qc, phi), (16000000, 33000))
	la("dòng", [(x["account"], x["debit"], x["credit"]) for x in d], [("6417 - TV", 16000000, 0), ("6427 - TV", 33000, 0), ("3411 - TV", 0, 16033000)])
	from vagabond import but_toan_nhap as BN

	la("cân", BN.kiem_can(d), "")
	d, qc, phi = M.dong_but_toan([{"phan_loai": "meta", "tien": -200000}], "6417", "6427", "3411", "", "2026-11")
	la("hoàn nhiều hơn chi", [(x["account"], x["debit"], x["credit"]) for x in d], [("6417", 0, 200000), ("3411", 200000, 0)])


@ca("v674 Meta thiếu sao kê: phủ theo chu kỳ ngân hàng, giao dịch tháng 11 cần sao kê tới 10 ngày sau cuối tháng; lệch tháng; chưa tới ngày thì thiếu")
def _thieu():
	ck = [(date(2026, 10, 1), date(2026, 10, 29)), (date(2026, 10, 30), date(2026, 11, 29)), (date(2026, 11, 30), date(2026, 12, 30))]
	la("tháng 11 đủ", M.thieu_sao_ke(ck, "2026-11", date(2027, 1, 5)), [])
	ck2 = ck[:2]
	la("thiếu từ 30/11 tới 10/12", [(str(a), str(b)) for a, b in M.thieu_sao_ke(ck2, "2026-11", date(2027, 1, 5))], [("2026-11-30", "2026-12-10")])
	la("tháng chưa qua đủ thì thiếu", bool(M.thieu_sao_ke(ck, "2026-11", date(2026, 12, 5))), True)
	ck3 = [(date(2026, 7, 31), date(2026, 9, 2)), (date(2026, 9, 3), date(2026, 9, 30))]
	la("sao kê lệch tháng vẫn phủ tháng 8", M.thieu_sao_ke(ck3, "2026-08", date(2026, 11, 18)), [])
	la("lỗ giữa hai sao kê", [(str(a), str(b)) for a, b in M.thieu_sao_ke([(date(2026, 9, 1), date(2026, 9, 10)), (date(2026, 9, 15), date(2026, 10, 31))], "2026-09", date(2026, 11, 18))],
		[("2026-09-11", "2026-09-14")])


def _thang(ck, hom_nay, gd, da_ghi=()):
	"""tinh_thang THẬT với nguồn giả: chỉ thay phần đọc cơ sở dữ liệu."""
	from vagabond import but_toan_nhap as BN

	with um.patch.object(M, "_tk", lambda c, so: so), um.patch.object(M, "_doc_dong_the", lambda c: [x for x in gd if not x.get("mb")]), \
			um.patch.object(M, "_doc_dong_mb", lambda c, ky: [x for x in gd if x.get("mb")]), um.patch.object(M, "_chu_ky", lambda c: ck), \
			um.patch.object(M, "_chung_tu_khac", lambda *a: []), um.patch.object(M, "_da_tieu_meta", lambda ky: {}), \
			um.patch.object(M, "_je_da_ghi", lambda ls: {"JE1"} if da_ghi else set()), \
			um.patch.object(M, "_so_da_ghi", lambda *a: sum(x["tien"] for x in gd) if da_ghi else 0), \
			um.patch.object(M, "_lich_su", lambda bg: [{"je": "JE1", "khoa": list(da_ghi)}] if da_ghi else []), \
			um.patch.object(M, "nowdate", lambda: hom_nay), um.patch.object(M, "getdate", lambda x: x), um.patch.object(BN, "getdate", lambda x: x, create=True):
		return M.tinh_thang("TV", "2026-11", None)


@ca("v947 Meta: sao kê Shinhan đủ tới hết tháng thì lập được, không chờ sao kê tháng sau; thiếu ngày của tháng thì chỉ chặn phần Shinhan, phần thẻ MB vẫn lập")
def _du_thang():
	ck = [(date(2026, 11, 1), date(2026, 11, 30))]
	gd = [_sk("A", "0000", "2026-11-27", "2026-11-30", "FACEBK *GIA1", 5000000),
		{"mb": 1, "name": "BT-GIA", "ngay": "2026-11-30", "tien": 700000, "tk_gl": "1121", "da_doi_chieu": 0,
			"mo_ta": "RetailVISADN-111111-700,000-VND-222222-FACEBK GIA2-The 0000000000001111"}]
	t = _thang(ck, date(2026, 12, 22), gd)
	la("tháng không thiếu", t["thieu"], [])
	la("phần sang tháng sau chỉ để báo", t["cho_ky_sau"], [("2026-12-01", "2026-12-10")])
	la("lập được", M.dieu_kien_lap(t, "2026-11"), "")
	la("cả hai thẻ vào bút toán", sum(g["tien"] for g in t["vao_lap"]), 5700000)
	la("chưa ghi sổ là Lệch, không phải thiếu chứng từ", t["trang_thai"], M.TH_LECH)
	t = _thang(ck, date(2026, 12, 22), gd, [g["khoa"] for g in t["vao_lap"]])
	la("ghi sổ xong là Khớp", t["trang_thai"], M.TH_KHOP)
	t = _thang([(date(2026, 11, 1), date(2026, 11, 29))], date(2026, 12, 22), gd)
	la("thiếu đúng ngày 30/11", t["thieu"], [("2026-11-30", "2026-11-30")])
	la("chỉ thẻ MB vào bút toán", [g["tien"] for g in t["vao_lap"]], [700000])
	la("thẻ MB lập được dù tháng còn thiếu", (t["trang_thai"], M.dieu_kien_lap(t, "2026-11")), (M.TH_CHUA_DU, ""))
	t = _thang([(date(2026, 11, 1), date(2026, 11, 29))], date(2026, 12, 22), gd[:1])
	dung("không có thẻ MB thì chặn, nêu đúng ngày", "30/11/2026 tới 30/11/2026" in M.dieu_kien_lap(t, "2026-11"))
	t = _thang(ck, date(2026, 11, 30), gd)
	la("tháng chưa hết thì chưa lập gì", (bool(t["thieu"]), t["vao_lap"]), (True, []))


@ca("v947 màn Chi phí Meta tháng (app thật trong node): nút Lập theo điều kiện lập của máy chủ, không theo chip Thiếu chứng từ; câu sao kê phân biệt thiếu và chờ kỳ sau")
def _man_thang():
	import json
	import os
	import subprocess

	r = subprocess.run(["node", os.path.join(os.path.dirname(os.path.abspath(__file__)), "hanh_vi", "chi_phi_meta_947.js")], capture_output=True)
	dung("chạy được: " + r.stderr.decode("utf8")[-400:], r.returncode == 0)
	k = json.loads(r.stdout.decode("utf8"))
	la("đủ tháng, còn chờ kỳ sau: có nút Lập, báo vàng", (k["du"]["nut"], "đã đủ tháng này" in k["du"]["chu"], "Thiếu sao kê" in k["du"]["chu"]), (True, True, False))
	chu = k["du"]["chu"]
	dung("giải thích kỳ sau nằm dưới nút Lập, thu gọn (Codex #928)", chu.index('id="dsmLap"') < chu.index("<details") < chu.index("bút toán bổ sung"))
	la("thiếu ngày của tháng thì không có khối giải thích", "<details" in k["mb"]["chu"], False)
	la("bấm Lập gửi đúng tháng", k["du"]["goi"], [{"ky": "2026-11"}])
	la("thiếu Shinhan, có thẻ MB: vẫn có nút Lập", (k["mb"]["nut"], "Phần thẻ MB lập được trước" in k["mb"]["chu"]), (True, True))
	la("bị chặn: không nút, có lý do", (k["chan"]["nut"], "Còn 1 dòng chờ kế toán chọn" in k["chan"]["chu"], "lập được trước" in k["chan"]["chu"]), (False, True, False))


@ca("v674 Meta trạng thái tháng: chưa có sao kê, thiếu chứng từ, khớp, lệch; đã ghi sổ không lấy lại")
def _tt_thang():
	la("chưa có sao kê", M.trang_thai_thang(False, [], [], [], 0, 0), M.TH_CHUA_SK)
	la("thiếu sao kê", M.trang_thai_thang(True, [("a", "b")], [], [], 0, 0), M.TH_CHUA_DU)
	la("còn dòng chờ", M.trang_thai_thang(True, [], [1], [], 0, 0), M.TH_CHUA_DU)
	la("chứng từ khác chưa xem", M.trang_thai_thang(True, [], [], [1], 0, 0), M.TH_CHUA_DU)
	la("khớp", M.trang_thai_thang(True, [], [], [], 100, 100), M.TH_KHOP)
	la("lệch", M.trang_thai_thang(True, [], [], [], 100, 0), M.TH_LECH)
	la("khoá đã ghi chỉ từ bút toán đã ghi sổ", M.khoa_da_ghi([{"je": "JE1", "khoa": ["a"]}, {"je": "JE2", "khoa": ["b"]}], {"JE1"}), {"a"})


# ------------------------------------------------------------ Codex #590 vòng 1


class _Hang(dict):
	def __getattr__(self, k):
		return self.get(k)


class _JeGia(object):
	"""Bút toán nháp giả: chỉ giữ dòng và tên, đủ cho lap_hoac_cap_nhat."""

	dem = [0]

	def __init__(self):
		self.name = None
		self.accounts = []
		self.flags = _Hang()

	def get(self, k, d=None):
		return getattr(self, k, d)

	def set(self, k, v):
		setattr(self, k, v)

	def append(self, k, v):
		getattr(self, k).append(_Hang(v))

	def is_new(self):
		return self.name is None

	def insert(self, **k):
		_JeGia.dem[0] += 1
		self.name = "JE-GIA-%d" % _JeGia.dem[0]

	def save(self, **k):
		pass

	def submit(self):
		# Như Frappe thật: doc_events before_submit (hooks.py) chạy trước khi ghi sổ.
		from vagabond import but_toan_nhap as BN

		BN.kiem_je_tu_lap(self)
		self.docstatus = 1
		_JeGia.da_ghi.append(self.name)


_JeGia.da_ghi = []


class _BgGia(_Hang):
	def __init__(self, **k):
		super(_BgGia, self).__init__(**k)
		self["flags"] = _Hang()

	def __setattr__(self, k, v):
		self[k] = v

	def save(self, **k):
		pass


def _co_lap(t):
	"""v675: tinh_thang thật trả thêm phần được lập lần bấm này (tháng đã hết)."""
	t.setdefault("het_thang", True)
	t.setdefault("vao_lap", M.chon_lap(t["vao"], t["thieu"], t["het_thang"]))
	return t


def _kho_gia(bg, tinh):
	"""Bộ vá dùng chung: bản ghi khoá giả, phép tính tháng do ca quyết, bút toán giả.
	Gọi đúng M.lap thật và BN.lap_hoac_cap_nhat thật (không gọi thêm hàm nào khác)."""
	from vagabond import but_toan_nhap as BN

	trang = {"je": None}

	def tinh_trang(b):
		if not trang["je"]:
			return BN.TT_CHUA, None
		return trang["tt"], {"doc": trang["je"]}

	def new_doc(dt):
		je = _JeGia()
		trang["je"] = je
		trang["tt"] = BN.TT_NHAP
		return je

	vá = [
		um.patch.object(M, "_cty", lambda cty=None: "TV"),
		um.patch.object(M, "_tk", lambda cty, so: so),
		um.patch.object(M, "_bo_phan_marketing", lambda cty: ""),
		um.patch.object(M, "tinh_thang", lambda cty, ky, b=None: _co_lap(tinh(b))),
		um.patch.object(BN, "kiem_quyen", lambda *a, **k: None),
		um.patch.object(BN, "khoa_ban_ghi", lambda *a: bg),
		um.patch.object(BN, "chan_khoa_so", lambda ngay: None),
		um.patch.object(BN, "tinh_trang", tinh_trang),
		um.patch.object(BN, "la_thang_tuong_lai", lambda ky: False),
		um.patch.object(BN.frappe, "new_doc", new_doc, create=True),
		um.patch.object(BN.frappe, "get_doc", lambda *a: bg, create=True),
		um.patch.object(BN.frappe, "db", _Hang(get_value=lambda *a, **k: "TV"), create=True),
		um.patch.object(BN.frappe, "session", _Hang(user="ketoan@tv"), create=True),
		um.patch.object(BN, "_ban_ghi_cua_je", lambda ten: bg if ten and bg.get("journal_entry") == ten else None),
	]
	return vá, trang


@ca("Codex #590 P1: lập nháp Meta bổ sung sau khi tháng đã ghi sổ giữ nguyên lịch sử bút toán trước; lập lại nháp bổ sung không lấy lại giao dịch đã ghi")
def _lich_su_bo_sung():
	import contextlib

	from vagabond import but_toan_nhap as BN

	A = {"khoa": "A", "phan_loai": "meta", "tien": 1000, "bang_chung": ["pdf1"]}
	B = {"khoa": "B", "phan_loai": "meta", "tien": 300, "bang_chung": ["pdf2"]}
	bg = _BgGia(name="BG", journal_entry=None, ban_ke=None, quyet_dinh=None, dau_ban_may=None)

	def tinh(b):
		# Đúng như tinh_thang thật: giao dịch đã nằm trong bút toán đã ghi sổ thì không vào nữa.
		da = M.khoa_da_ghi(M._lich_su(b), set(trang["da_ghi"]))
		return {"thieu": [], "con_quyet": [], "ct_chua_xem": [], "vao": [g for g in trang["gd"] if g["khoa"] not in da]}

	vá, trang = _kho_gia(bg, tinh)
	trang["gd"] = [A]
	trang["da_ghi"] = []
	with contextlib.ExitStack() as st:
		for v in vá:
			st.enter_context(v)
		kq1 = M.lap("2026-10")
		trang["da_ghi"] = [kq1["journal_entry"]]
		trang["je"] = None  # đã ghi sổ: lần lập sau là tờ bổ sung mới
		trang["gd"] = [A, B]
		kq2 = M.lap("2026-10")
		la("tờ bổ sung chỉ phần mới", [r.debit_in_account_currency for r in trang["je"].accounts if r.debit_in_account_currency], [300])
		la("lịch sử giữ cả hai tờ", [l["je"] for l in M._lich_su(bg)], [kq1["journal_entry"], kq2["journal_entry"]])
		M.lap("2026-10")  # bấm lập lại tờ bổ sung
		la("lập lại tờ bổ sung vẫn chỉ phần mới", [r.debit_in_account_currency for r in trang["je"].accounts if r.debit_in_account_currency], [300])
		la("lịch sử không nhân đôi tờ bổ sung", [l["je"] for l in M._lich_su(bg)], [kq1["journal_entry"], kq2["journal_entry"]])
		# Hàm chung: không truyền bản kê thì giữ bản kê cũ, không xoá về rỗng.
		bg.ban_ke = '{"giu": 1}'
		trang["je"] = None
		BN.lap_hoac_cap_nhat(BN.LOAI_META, "TV", "2026-10", [{"account": "6417", "debit": 5, "credit": 0}, {"account": "3411", "debit": 0, "credit": 5}], "x")
		la("hàm chung giữ bản kê khi không truyền", bg.ban_ke, '{"giu": 1}')


@ca("Codex #590 P1: giao dịch đang vào bút toán có đường tay 'Đã ghi ở chứng từ khác' (bắt lý do); giao dịch kế toán đã bỏ có đường đưa lại; giao dịch đã ghi sổ thì không")
def _bo_vi_ct_khac():
	g = [{"khoa": "A", "phan_loai": "meta", "tien": 100}, {"khoa": "B", "phan_loai": "meta", "tien": 200},
		{"khoa": "C", "phan_loai": "meta", "tien": 300}]
	qd = {"chon:B": {"gia_tri": "bo", "ly_do": "Đã ghi ở hoá đơn mua HD-1"}}
	vao = M.chon_giao_dich(g, qd, {"C"})
	la("chỉ A vào bút toán", [x["khoa"] for x in vao], ["A"])
	nA, nB, nC = (M.nut_tay(x, qd) for x in g)
	la("A: nút bỏ có lý do", (nA or {}).get("khoa_quyet"), "chon:A")
	la("A: bỏ", ((nA or {}).get("gia_tri"), (nA or {}).get("ly_do")), ("bo", 1))
	la("B: đưa lại vào bút toán", ((nB or {}).get("gia_tri"), (nB or {}).get("ly_do_bo")), ("vao", "Đã ghi ở hoá đơn mua HD-1"))
	la("C đã ghi sổ: không có nút", nC, None)
	# Máy chủ bắt lý do khi bỏ, kể cả khi app quên hỏi.
	import contextlib

	from vagabond import but_toan_nhap as BN

	bg = _BgGia(name="BG", journal_entry=None, ban_ke=None, quyet_dinh=None, dau_ban_may=None)
	vá, _ = _kho_gia(bg, lambda b: {})
	with contextlib.ExitStack() as st:
		for v in vá:
			st.enter_context(v)
		nem("bỏ không lý do bị chặn", lambda: M.quyet("2026-10", "chon:A", "bo"))
		M.quyet("2026-10", "chon:A", "bo", "Đã ghi ở bút toán tay BT-9")
		la("lưu lý do", M._quyet_dinh(bg)["chon:A"]["ly_do"], "Đã ghi ở bút toán tay BT-9")
		M.quyet("2026-10", "chon:A", "vao")
		la("đưa lại không cần lý do", M._quyet_dinh(bg)["chon:A"]["gia_tri"], "vao")
	del BN


@ca("Codex #590 vòng 2: lập nháp Meta rồi bấm Đã ghi ở chứng từ khác: Ghi sổ bị chặn vì nháp đã cũ; Lập lại rồi mới ghi được (cả bản nháp kế toán sửa tay)")
def _nhap_cu_meta():
	import contextlib

	from vagabond import but_toan_nhap as BN

	A = {"khoa": "A", "phan_loai": "meta", "tien": 1000, "bang_chung": ["pdf1"]}
	B = {"khoa": "B", "phan_loai": "meta", "tien": 400, "bang_chung": ["pdf1"]}
	bg = _BgGia(name="BG", loai=BN.LOAI_META, company="TV", ky="2026-10", journal_entry=None, ban_ke=None, quyet_dinh=None, dau_ban_may=None)

	def tinh(b):
		g = [dict(x) for x in trang["gd"]]
		vao = M.chon_giao_dich(g, M._quyet_dinh(b), set())
		return {"thieu": [], "con_quyet": [], "ct_chua_xem": [], "vao": vao}

	vá, trang = _kho_gia(bg, tinh)
	trang["gd"] = [A, B]
	with contextlib.ExitStack() as st:
		for v in vá:
			st.enter_context(v)
		st.enter_context(um.patch.object(BN, "tinh_trang", lambda b: (trang["tt"], {"doc": trang["je"]}) if trang["je"] else (BN.TT_CHUA, None)))
		M.lap("2026-10")
		M.quyet("2026-10", "chon:A", "bo", "Đã ghi ở hoá đơn mua HD-1")
		_JeGia.da_ghi[:] = []
		try:
			M.ghi_so("2026-10")
			dung("ghi sổ nháp cũ phải bị chặn", False)
		except Exception as e:
			dung("chặn vì nháp đã cũ, nói đúng giao dịch bị bỏ: %s" % e, "đã cũ" in str(e) and "1 giao dịch không còn vào bút toán" in str(e))
		la("không submit gì", _JeGia.da_ghi, [])
		trang["tt"] = BN.TT_SUA_TAY
		nem("nháp sửa tay cũng chặn", lambda: M.ghi_so("2026-10"))
		trang["tt"] = BN.TT_NHAP
		M.lap("2026-10")
		la("lập lại chỉ còn B", [r.debit_in_account_currency for r in trang["je"].accounts if r.debit_in_account_currency], [400])
		M.ghi_so("2026-10")
		la("ghi sổ được sau khi lập lại", len(_JeGia.da_ghi), 1)


@ca("Codex #590 vòng 2 lần 2: nháp Meta đã cũ không ghi sổ được qua MỌI đường: submit thẳng bút toán (Hạch toán tay, Desk) cũng bị chặn ở hook trước ghi sổ")
def _nhap_cu_moi_duong():
	import contextlib

	from vagabond import but_toan_nhap as BN

	A = {"khoa": "A", "phan_loai": "meta", "tien": 1000, "bang_chung": ["pdf1"]}
	bg = _BgGia(name="BG", loai=BN.LOAI_META, company="TV", ky="2026-10", journal_entry=None, ban_ke=None, quyet_dinh=None, dau_ban_may=None)

	def tinh(b):
		g = [dict(x) for x in trang["gd"]]
		return {"thieu": [], "con_quyet": [], "ct_chua_xem": [], "vao": M.chon_giao_dich(g, M._quyet_dinh(b), set())}

	vá, trang = _kho_gia(bg, tinh)
	trang["gd"] = [A]
	with contextlib.ExitStack() as st:
		for v in vá:
			st.enter_context(v)
		st.enter_context(um.patch.object(BN, "tinh_trang", lambda b: (trang["tt"], {"doc": trang["je"]}) if trang["je"] else (BN.TT_CHUA, None)))
		M.lap("2026-10")
		je = trang["je"]
		je.vgb_tu_lap = "META:TV:2026-10"
		BN.kiem_je_tu_lap(je)  # còn đúng thì qua
		M.quyet("2026-10", "chon:A", "bo", "Đã ghi ở hoá đơn mua HD-1")
		try:
			BN.kiem_je_tu_lap(je)  # đúng như submit từ Hạch toán tay hay Desk
			dung("submit thẳng nháp cũ phải bị chặn", False)
		except Exception as e:
			dung("hook chặn vì nháp đã cũ: %s" % e, "đã cũ" in str(e))
		khac = _JeGia()
		khac.name, khac.vgb_tu_lap = "JE-KHAC", ""
		BN.kiem_je_tu_lap(khac)  # bút toán không do máy lập: không đụng


@ca("Codex #590 vòng 2: hook kiểm nháp cũ đã gắn vào bước ghi sổ của Journal Entry (đọc hooks.py thật), cùng hook chặn vượt 242")
def _hook_dang_ky():
	import os
	import runpy

	from vagabond import but_toan_nhap as BN

	ev = runpy.run_path(os.path.join(os.path.dirname(BN.__file__), "hooks.py"))["doc_events"]["Journal Entry"]
	bs = ev["before_submit"]
	bs = [bs] if isinstance(bs, str) else list(bs)
	dung("hook nháp cũ gắn trước ghi sổ", "vagabond.but_toan_nhap.kiem_je_tu_lap" in bs)
	dung("hook chặn vượt 242 vẫn còn", "vagabond.chi_phi_242.kiem_je" in bs)
	for duong in BN.KIEM_CU.values():
		mo, ham = duong.rsplit(".", 1)
		dung("phép đọc lại %s có thật" % duong, callable(getattr(__import__(mo, fromlist=[ham]), ham, None)))


@ca("Codex #590 vòng 3: lập nháp Meta rồi kế toán ghi cùng giao dịch bằng bút toán tay FACEBK: ghi sổ nháp bị chặn vì còn chứng từ chưa đối chiếu (mọi điều kiện lúc lập được kiểm lại)")
def _ct_moi_sau_lap():
	import contextlib

	from vagabond import but_toan_nhap as BN

	A = {"khoa": "A", "phan_loai": "meta", "tien": 1000, "bang_chung": ["pdf1"]}
	bg = _BgGia(name="BG", loai=BN.LOAI_META, company="TV", ky="2026-10", journal_entry=None, ban_ke=None, quyet_dinh=None, dau_ban_may=None)

	def tinh(b):
		g = [dict(x) for x in trang["gd"]]
		return {"thieu": [], "con_quyet": [], "ct_chua_xem": list(trang["ct"]), "vao": M.chon_giao_dich(g, M._quyet_dinh(b), set())}

	vá, trang = _kho_gia(bg, tinh)
	trang["gd"], trang["ct"] = [A], []
	with contextlib.ExitStack() as st:
		for v in vá:
			st.enter_context(v)
		st.enter_context(um.patch.object(BN, "tinh_trang", lambda b: (trang["tt"], {"doc": trang["je"]}) if trang["je"] else (BN.TT_CHUA, None)))
		M.lap("2026-10")
		trang["ct"] = [{"doctype": "Journal Entry", "name": "BT-TAY-1"}]  # kế toán ghi tay FACEBK sau khi lập
		_JeGia.da_ghi[:] = []
		try:
			M.ghi_so("2026-10")
			dung("ghi sổ phải bị chặn", False)
		except Exception as e:
			dung("chặn, nói đúng chứng từ mới: %s" % e, "đã cũ" in str(e) and "BT-TAY-1" in str(e))
		la("không submit", _JeGia.da_ghi, [])


@ca("Deploy 18/11: bản vá gieo số ngày đọc lại không đọc bảng Singles bằng get_value (Frappe thêm ORDER BY creation, migrate thật ném 1054); không tự commit")
def _ban_va_singles():
	class Db(object):
		def __init__(self, dong):
			self.dong, self.dat, self.commit_goi = dong, [], 0

		def get_value(self, dt, *a, **k):
			if dt == "Singles":
				raise RuntimeError("(1054, Unknown column 'creation' in 'ORDER BY')")
			return None

		def get_single_value(self, *a, **k):
			return 0  # như Frappe thật: ô Int rỗng đọc ra 0, mất phân biệt

		def sql(self, q, a=None, **k):
			return [(self.dong,)] if self.dong is not None else []

		def set_single_value(self, dt, f, v):
			self.dat.append((dt, f, v))

		def commit(self):
			self.commit_goi += 1

	for dong, mong in ((None, [("Vagabond Settings", "meta_ads_doc_lai", 3)]), ("", [("Vagabond Settings", "meta_ads_doc_lai", 3)]),
			("0", []), ("5", [])):
		db = Db(dong)
		with um.patch.object(P.frappe if hasattr(P, "frappe") else __import__("frappe"), "db", db, create=True):
			P.execute()
		la("ô thô %r" % (dong,), db.dat, mong)
		la("không tự commit (%r)" % (dong,), db.commit_goi, 0)
