"""v890: hồ sơ từng lần Meta trừ tiền thẻ, phép thuần (dữ liệu giả cùng dạng)."""
import json

from vagabond.khung.kiem_thu.nen import ca, dung, la
from vagabond import meta_tru_the as M

MA = "11112222333344445-55556666777788889"


def hd(**ex):
	return {"event_type": "ad_account_billing_charge", "event_time": "2026-12-16T07:05:00+0000",
		"extra_data": json.dumps(ex)}


@ca("v890 nhật ký Meta: sự kiện trừ tiền thành một lần trừ, giờ Việt Nam, VND không chia")
def _hoat_dong():
	x = M.doc_hoat_dong(hd(currency="VND", new_value=16500000, transaction_id=MA))
	la("mã", x["ma_gd"], MA)
	la("tiền", x["so_tien"], 16500000)
	la("giờ VN", x["luc_tru"], "2026-12-16 14:05:00")
	la("nguồn", x["nguon"], M.NGUON_API)
	la("USD chia 100", M.doc_hoat_dong(hd(currency="USD", new_value=2550, transaction_id=MA))["so_tien"], 25.5)
	la("sự kiện khác bỏ", M.doc_hoat_dong({"event_type": "update_campaign_budget", "extra_data": "{}"}), None)
	la("extra_data hỏng vẫn không vỡ", M.doc_hoat_dong({"event_type": "ad_account_billing_charge", "event_time": "x", "extra_data": "{hong"})["so_tien"], None)
	y = M.doc_hoat_dong(hd(currency="VND", amount="2000000"))
	dung("không có ID thì khoá tạm", y["ma_gd"].startswith("tam-"))
	la("khoá tạm không tài khoản", y["ma_gd"], "tam-0-20261216140500-2000000")
	# Codex #850: hai tài khoản trừ cùng giờ cùng tiền ra hai khoá tạm khác nhau.
	a1 = M.doc_hoat_dong(hd(currency="VND", amount="2000000"), "act_111")["ma_gd"]
	a2 = M.doc_hoat_dong(hd(currency="VND", amount="2000000"), "act_222")["ma_gd"]
	la("khoá tạm có tài khoản", a1, "tam-111-20261216140500-2000000")
	dung("hai tài khoản hai khoá", a1 != a2)
	la("dict sẵn", M.doc_hoat_dong({"event_type": "ad_account_billing_charge", "extra_data": {"currency": "VND", "new_value": 5, "payment_id": "123456789-987654321"}})["ma_gd"], "123456789-987654321")


@ca("v890 đọc chuỗi tiền trong thư: VND bỏ dấu phân cách, ngoại tệ giữ số lẻ")
def _so_chu():
	la("vi", M.doc_so_chu("16.500.000 ₫"), (16500000, "VND"))
	la("en", M.doc_so_chu("₫16,500,000"), (16500000, "VND"))
	la("chữ VND", M.doc_so_chu("VND 2,000,000"), (2000000, "VND"))
	la("USD", M.doc_so_chu("$25.50"), (25.5, "USD"))
	la("rỗng", M.doc_so_chu(""), (None, ""))


THU_HTML = """<html><head><style>.a{color:red} td{font:12px}</style></head><body>
<table><tr><td>Biên lai cho CÔNG TY GIẢ (123456789012345)</td></tr>
<tr><td>Số tiền đã lập hóa đơn</td><td>16.500.000&nbsp;₫ VND</td></tr>
<tr><td>Phương thức thanh toán</td><td>Visa &middot;&middot;&middot;&middot; 1234</td></tr>
<tr><td>Số tham chiếu: ABCD12EF34</td></tr>
<tr><td>ID giao dịch</td><td>""" + MA + """</td></tr></table></body></html>"""


@ca("v890 thư biên lai Meta: đọc ID giao dịch, số tham chiếu, tiền, thẻ từ thân thư HTML")
def _thu():
	dung("người gửi Meta", M.la_thu_meta("Meta for Business <advertise-noreply@support.facebookmail.com>", "Biên lai cho tài khoản quảng cáo"))
	dung("người gửi giả mạo", not M.la_thu_meta("x <a@facebookmail.com.gia.vn>", "Biên lai"))
	dung("thư Meta khác chủ đề", not M.la_thu_meta("a@facebookmail.com", "Bài viết của bạn có lượt thích"))
	chu = M.chu_tu_html(THU_HTML)
	dung("bỏ CSS", "color:red" not in chu)
	x = M.doc_thu_bien_lai("Biên lai", chu)
	la("mã", x["ma_gd"], MA)
	la("tham chiếu", x["tham_chieu"], "ABCD12EF34")
	la("tiền", x["so_tien"], 16500000)
	la("thẻ", x["the"], "...1234")
	la("thư không có ID giao dịch", M.doc_thu_bien_lai("Nhắc thanh toán", "Số dư của bạn sắp tới ngưỡng"), None)
	en = M.doc_thu_bien_lai("Your Meta ads receipt", "Amount billed: ₫16,500,000 VND\nReference number: ABCD12EF34\nTransaction ID: " + MA + "\nPayment method: Visa ···· 1234")
	la("thư tiếng Anh", (en["so_tien"], en["tham_chieu"], en["the"]), (16500000, "ABCD12EF34", "...1234"))


@ca("v890 gộp nhật ký Meta và thư cùng ID: ô trống được điền, ô có giữ, lệch tiền báo")
def _gop():
	cu = {"luc_tru": "2026-12-16 14:05:00", "so_tien": 16500000, "tien_te": "VND", "nguon": M.NGUON_API}
	doi, lech = M.gop(cu, {"tham_chieu": "ABCD12EF34", "so_tien": 16500000, "the": "...1234", "nguon": M.NGUON_THU, "luc_tru": "2026-12-16 15:00:00"})
	la("điền tham chiếu, thẻ, thêm nguồn", doi, {"tham_chieu": "ABCD12EF34", "the": "...1234", "nguon": M.NGUON_API + ", " + M.NGUON_THU})
	dung("không lệch", not lech)
	doi, lech = M.gop(cu, {"so_tien": 15000000, "nguon": M.NGUON_API})
	dung("lệch tiền", lech)
	la("không ghi đè tiền, nguồn đã có", doi, {})


def gd(khoa, ngay, tien, dv="FACEBK *ZZZZ", pl="meta"):
	return {"khoa": khoa, "ngay_gd": ngay, "tien": tien, "dv": dv, "phan_loai": pl}


@ca("v890 khớp sao kê thẻ: theo số tham chiếu trước, rồi số tiền và ngày, chỉ khi duy nhất")
def _khop():
	the = [gd("k1", "2026-12-16", 16500000, "FACEBK *ABCD12EF34"), gd("k2", "2026-12-17", 16500000, "FACEBK *XYZW98VU76"),
		gd("p1", "2026-12-16", 300000, "FACEBK *ABCD12EF34", "phi_meta")]
	la("tham chiếu", M.khop_the({"tham_chieu": "ABCD12EF34", "so_tien": 16500000, "luc_tru": "2026-12-16 14:05:00"}, the)["khoa"], "k1")
	la("không tham chiếu, hai giao dịch cùng tiền: không đoán", M.khop_the({"so_tien": 16500000, "luc_tru": "2026-12-16 14:05:00"}, the), None)
	la("đã dùng k1 thì còn k2", M.khop_the({"so_tien": 16500000, "luc_tru": "2026-12-16 14:05:00"}, the, {"k1"})["khoa"], "k2")
	la("quá SO_NGAY_KHOP ngày", M.khop_the({"so_tien": 16500000, "luc_tru": "2026-12-10 10:00:00"}, the), None)
	la("phí không khớp làm tiền quảng cáo", M.khop_the({"so_tien": 300000, "luc_tru": "2026-12-16 10:00:00"}, the), None)
	la("ngoại tệ không khớp theo tiền", M.khop_the({"so_tien": 25, "tien_te": "USD", "luc_tru": "2026-12-16 10:00:00"}, [gd("u", "2026-12-16", 25)]), None)
	# Cả loạt: mỗi giao dịch thẻ cho đúng một lần trừ tiền; khoá đã lưu lúc lập được giữ.
	lan = [{"ma_gd": "A", "so_tien": 16500000, "luc_tru": "2026-12-16 14:05:00"},
		{"ma_gd": "B", "so_tien": 16500000, "luc_tru": "2026-12-16 20:00:00", "tham_chieu": "XYZW98VU76"},
		{"ma_gd": "C", "so_tien": 16500000, "luc_tru": "2026-12-15 08:00:00", "khoa_the": "k1"}]
	k = M.khop_ca_loat(lan, the)
	la("C giữ k1 đã lưu", k["C"]["khoa"], "k1")
	la("B theo tham chiếu", k["B"]["khoa"], "k2")
	dung("A không còn giao dịch nào", "A" not in k)
	la("ghi chú", M.ghi_chu_the(k["B"]), "Khớp sao kê thẻ 17/12")
	la("ghi chú chưa khớp", M.ghi_chu_the(None), "Chưa thấy trên sao kê thẻ")
	# Khoá đã lưu lúc lập thắng cả số tham chiếu (không đổi giao dịch của hồ sơ đã gửi).
	la("giữ khoá đã lưu", M.khop_ca_loat([{"ma_gd": "C", "khoa_the": "k1", "tham_chieu": "XYZW98VU76", "so_tien": 16500000, "luc_tru": "2026-12-16 10:00:00"}], the)["C"]["khoa"], "k1")
	# Số tham chiếu trùng hai giao dịch: không chọn theo tham chiếu, rơi về số tiền và ngày (cũng trùng nên không đoán).
	hai = [gd("t1", "2026-12-16", 16500000, "FACEBK *ABCD12EF34"), gd("t2", "2026-12-16", 16500000, "FACEBK *ABCD12EF34")]
	la("tham chiếu trùng thì không đoán", M.khop_the({"tham_chieu": "ABCD12EF34", "so_tien": 16500000, "luc_tru": "2026-12-16 10:00:00"}, hai), None)


@ca("v890 trạng thái: Marketing gửi, kế toán duyệt hoặc trả lại, không nhảy bước")
def _chuyen():
	la("lập", M.chuyen(M.TT_CHUA, "lap"), M.TT_CHO)
	la("lập lại sau trả", M.chuyen(M.TT_TRA, "lap"), M.TT_CHO)
	la("duyệt", M.chuyen(M.TT_CHO, "duyet"), M.TT_DUYET)
	la("trả", M.chuyen(M.TT_CHO, "tra"), M.TT_TRA)
	# v925: kế toán duyệt, trả lại thẳng từ Chưa lập (Marketing không bắt buộc bấm Lập hồ sơ).
	la("duyệt từ Chưa lập", M.chuyen(M.TT_CHUA, "duyet"), M.TT_DUYET)
	la("trả từ Chưa lập", M.chuyen(M.TT_CHUA, "tra"), M.TT_TRA)
	for tt, hd_ in ((M.TT_DUYET, "lap"), (M.TT_DUYET, "tra"), (M.TT_CHO, "lap"), (M.TT_TRA, "duyet"), (M.TT_CHUA, "x")):
		la("chặn %s %s" % (tt, hd_), M.chuyen(tt, hd_), None)
	la("đếm", M.dem_trang_thai([{"trang_thai": M.TT_CHUA}, {"trang_thai": M.TT_CHUA}, {"trang_thai": M.TT_CHO}])[M.TT_CHUA], 2)
	la("kế toán duyệt, không giám đốc", "Giám đốc" in M.VAI_DUYET or "AP Giám đốc" in M.VAI_DUYET, False)


@ca("v890 tháng chạm khoảng ngày, giờ Meta, đường mở Meta")
def _phu():
	la("qua năm", M.khoang_ky("2026-11-30", "2027-01-02"), ["2026-11", "2026-12", "2027-01"])
	la("giờ unix", M.doc_luc("1797404400"), "2026-12-16 14:00:00")
	la("giờ rỗng", M.doc_luc(""), "")
	dung("link tài khoản", M.link_meta("act_123456789012345").endswith("asset_id=123456789012345"))


_KQ = {}


def _kq():
	if not _KQ:
		import os
		import subprocess
		goc = os.path.dirname(os.path.abspath(__file__))
		r = subprocess.run(["node", os.path.join(goc, "hanh_vi", "meta_tru_the_890.js")], capture_output=True)
		la("node chạy được: " + r.stderr.decode("utf-8")[:300], r.returncode, 0)
		_KQ.update(json.loads(r.stdout.decode("utf-8") or "{}"))
	return _KQ


@ca("v890 màn thật: Lập hồ sơ cho cả N lần hỏi lại rồi gửi đúng các dòng Chưa lập; bấm Huỷ thì không gửi")
def _man_ca_loat():
	k = _kq()["ca_loat"]
	dung("không lỗi: %s" % k.get("loi"), "loi" not in k)
	la("nút đếm đúng", k["chu"], "Lập hồ sơ cho cả 2 lần")
	la("gửi một lần, đúng hai dòng Chưa lập", (k["so_lan"], k["ten"]), (1, ["HS-META-GIA-1", "HS-META-GIA-2"]))
	dung("hỏi lại trước khi gửi", "Gửi kế toán duyệt" in k["hoi"])
	la("tải lại màn sau khi gửi", k["tai_lai"], 2)
	la("huỷ thì không gửi", _kq()["huy_ca_loat"].get("so_lan"), 0)


@ca("v890 màn thật: Marketing Gửi duyệt mang ghi chú đang gõ; kế toán Duyệt hỏi lại khi chưa có biên lai, Trả lại bắt lý do")
def _man_ho_so():
	g = _kq()["gui"]
	dung("không lỗi: %s" % g.get("loi"), "loi" not in g)
	la("gửi đúng hồ sơ và ghi chú", (g["so_lan"], g["tham_so"]), (1, {"ten": "HS-META-GIA-1", "ghi_chu": "Chiến dịch giả"}))
	la("Marketing không có nút Duyệt", g["khong_nut_duyet"], True)
	k = _kq()["ke_toan"]
	dung("không lỗi: %s" % k.get("loi"), "loi" not in k)
	la("kế toán không có nút Gửi duyệt", k["khong_gui"], True)
	la("chưa có biên lai, bấm Huỷ thì không duyệt", k["chua_bl_huy_thi_khong_duyet"], 0)
	la("đồng ý thì duyệt đúng hồ sơ", (k["so_duyet"], k["duyet_ten"]), (1, "HS-META-GIA-1"))
	la("lý do trống thì không gửi", k["tra_rong"], 0)
	la("trả lại kèm lý do", k["tra"], [{"ten": "HS-META-GIA-1", "ly_do": "Thiếu PDF"}])


@ca("v890 Codex #850: ghi chú đang gõ còn nguyên sau Đính biên lai; rời màn mở lại thì máy hỏi và điền lại, gửi xong xoá nháp")
def _man_nhap():
	g = _kq()["giu_ghi_chu"]
	dung("không lỗi: %s" % g.get("loi"), "loi" not in g)
	la("đính đúng tệp vào đúng hồ sơ", g["gan"], [{"ten": "HS-META-GIA-1", "tep": "FILE-GIA-1"}])
	la("màn đã vẽ lại", g["xem"], 2)
	la("ghi chú còn nguyên", g["ghi_chu"], "Chiến dịch giả")
	n = _kq()["nhap"]
	dung("không lỗi: %s" % n.get("loi"), "loi" not in n)
	dung("bản nháp lưu trên máy", n["co_luu"])
	dung("mở lại thì hỏi làm tiếp", any("đang soạn dở" in str(x) for x in n["hoi"]))
	la("điền lại ghi chú", n["mo_lai"], "Nháp chưa gửi")
	la("gửi đúng ghi chú", n["gui"], ["Nháp chưa gửi"])
	la("gửi xong xoá nháp", n["con_nhap"], None)


def _u(ten, ma, tien, luc, tk="act_111", tt="VND"):
	return {"name": ten, "ma_gd": ma, "so_tien": tien, "luc_tru": luc, "tai_khoan_qc": tk, "tien_te": tt}


@ca("v890 Codex #850: khoá tạm và ID thật của cùng một lần trừ tiền chỉ hợp nhất khi khớp đúng một hồ sơ")
def _cung_lan():
	lan = {"ma_gd": MA, "so_tien": 16500000, "luc_tru": "2026-12-16 14:20:00", "tai_khoan_qc": "111", "tien_te": "VND"}
	tam = [_u("A", "tam-20261216140500-16500000", 16500000, "2026-12-16 14:05:00")]
	la("khớp một bản tạm (tài khoản có hay không act_)", M.chon_cung_lan(lan, tam), "A")
	la("khác số tiền", M.chon_cung_lan(lan, [_u("A", "tam-1", 16400000, "2026-12-16 14:05:00")]), None)
	la("cách hơn 2 ngày", M.chon_cung_lan(lan, [_u("A", "tam-1", 16500000, "2026-12-13 14:05:00")]), None)
	la("khác tài khoản", M.chon_cung_lan(lan, [_u("A", "tam-1", 16500000, "2026-12-16 14:05:00", tk="act_222")]), None)
	la("khác tiền tệ", M.chon_cung_lan(lan, [_u("A", "tam-1", 16500000, "2026-12-16 14:05:00", tt="USD")]), None)
	hai = tam + [_u("B", "tam-20261216150000-16500000", 16500000, "2026-12-16 15:00:00")]
	la("hai bản cùng tiền cùng ngày thì không đoán", M.chon_cung_lan(lan, hai), None)
	la("thiếu giờ thì không đoán", M.chon_cung_lan(dict(lan, luc_tru=""), tam), None)
	dung("nhận ra khoá tạm", M.la_ma_tam("tam-1") and not M.la_ma_tam(MA))


@ca("v890 Codex #850: mốc đọc bù nhật ký theo từng tài khoản, không theo số hồ sơ đã có")
def _doc_bu():
	la("chưa bù thì đọc từ ngày bắt đầu", str(M.tu_ngay_doc("2026-12-17", 45, "2026-06-01", None)), "2026-06-01")
	la("đã bù đúng ngày thì 45 ngày", str(M.tu_ngay_doc("2026-12-17", 45, "2026-06-01", "2026-06-01")), "2026-11-02")
	la("đổi ngày bắt đầu sớm hơn thì bù lại", str(M.tu_ngay_doc("2026-12-17", 45, "2026-01-01", "2026-06-01")), "2026-01-01")
	la("ngày bắt đầu gần hơn 45 ngày", str(M.tu_ngay_doc("2026-12-17", 45, "2026-12-10", "2026-12-10")), "2026-12-10")
	la("không có ngày bắt đầu", str(M.tu_ngay_doc("2026-12-17", 45, None, None)), "2026-11-02")


@ca("v890 Codex #850: giờ thư biên lai đổi ra giờ Việt Nam theo múi giờ của thư, không đoán khi thiếu múi giờ")
def _gio_thu():
	la("UTC qua nửa đêm sang ngày hôm sau", M.luc_thu_vn("Wed, 16 Dec 2026 20:05:00 +0000"), "2026-12-17 03:05:00")
	la("cuối tháng sang tháng sau", M.luc_thu_vn("Thu, 31 Dec 2026 18:30:00 +0000"), "2027-01-01 01:30:00")
	la("đã là giờ Việt Nam", M.luc_thu_vn("Wed, 16 Dec 2026 14:05:00 +0700"), "2026-12-16 14:05:00")
	la("giờ Thái Bình Dương", M.luc_thu_vn("Wed, 16 Dec 2026 06:05:00 -0800"), "2026-12-16 21:05:00")
	la("thiếu múi giờ thì không đoán", M.luc_thu_vn("Wed, 16 Dec 2026 20:05:00 -0000"), "")
	la("rỗng", M.luc_thu_vn(""), "")
	la("hỏng", M.luc_thu_vn("không phải ngày"), "")


@ca("v890 Codex #850: đang tải Trừ thẻ mà bấm thẻ Ngày thì trả lời cũ không vẽ đè thẻ Ngày")
def _doi_the():
	k = _kq()["doi_the"]
	dung("không lỗi: %s" % k.get("loi"), "loi" not in k)
	la("đang ở thẻ Ngày", k["tab"], "ngay")
	la("không vẽ lại danh sách Trừ thẻ", k["de_the"], False)


@ca("v890 Codex #850 vòng 3: rời thẻ hay màn khi Đọc lại, Lập cả loạt, Gửi duyệt chưa xong thì trả lời muộn không vẽ đè")
def _roi_sau_bam():
	k = _kq()["roi_sau_bam"]
	dung("không lỗi: %s" % k.get("loi"), "loi" not in k)
	for ham in ("doc_lai", "lap_ca_loat"):
		la("%s: vẫn ở thẻ Ngày" % ham, k[ham]["tab"], "ngay")
		la("%s: không tải lại Trừ thẻ" % ham, k[ham]["ve_lai"], 0)
		la("%s: không vẽ đè chữ của Trừ thẻ" % ham, k[ham]["chu_the"], False)
	la("Gửi duyệt: không mở lại hồ sơ", (k["lap_ho_so"]["ve_lai"], k["lap_ho_so"]["con_ho_so"]), (0, False))


@ca("v890 Codex #850 vòng 3: phạm vi đọc hồ sơ của ca bench lọc theo tên trước khi truy vấn")
def _pham_vi():
	cu = M._PHAM_VI
	try:
		M._PHAM_VI = None
		la("site thật không lọc", M._loc({"a": 1}), {"a": 1})
		M._PHAM_VI = lambda: ["HS-1", "HS-2"]
		la("ca lọc theo tên", M._loc({"a": 1}), {"a": 1, "name": ["in", ["HS-1", "HS-2"]]})
		M._PHAM_VI = lambda: []
		la("ca chưa có hồ sơ thì không thấy gì", M._loc({})["name"], ["in", ["__khong_co__"]])
	finally:
		M._PHAM_VI = cu
	import inspect
	import re
	nguon = inspect.getsource(M)
	la("mọi phép đọc danh sách hồ sơ đi qua _loc", len(re.findall(r"get_all\(DT, filters=\{", nguon)), 0)
	dung("có phép đọc qua _loc", nguon.count("get_all(DT, filters=_loc(") >= 5)


@ca("v890 Codex #850 vòng 4: đính biên lai hồ sơ A xong muộn khi đang ở hồ sơ B thì không lấy ghi chú của B cho A")
def _dinh_roi_man():
	k = _kq()["dinh_roi_man"]
	dung("không lỗi: %s" % k.get("loi"), "loi" not in k)
	la("không giữ ghi chú nào cho A", k["giu"], None)
	la("màn B giữ nguyên chữ đang gõ", k["man_b"], "Ghi chú của B")


@ca("v925 thư biên lai có tiền trước thuế, thuế, tổng: lấy tổng đã trả, không lấy dòng đầu")
def _thu_tong_gom_thue():
	chu = ("Biên lai\nID giao dịch: " + MA + "\nSố tiền: 15.000.000 ₫\nThuế GTGT (10%): 1.500.000 ₫\n"
		"Tổng số tiền đã thanh toán: 16.500.000 ₫\nPhương thức thanh toán: Visa ···· 1234")
	x = M.doc_thu_bien_lai("Biên lai cho tài khoản quảng cáo", chu)
	la("tổng gồm thuế", (x["so_tien"], x["tien_te"]), (16500000, "VND"))
	en = M.doc_thu_bien_lai("Your Meta ads receipt", "Transaction ID: " + MA + "\nAmount: ₫15,000,000\nVAT: ₫1,500,000\nPaid: ₫16,500,000 VND")
	la("tiếng Anh tổng gồm thuế", en["so_tien"], 16500000)
	la("chỉ một dòng tiền", M.chon_tong_tien(["16.500.000 ₫"]), (16500000, "VND"))
	la("không có dòng tiền", M.chon_tong_tien([]), None)
	la("khác tiền tệ không so", M.chon_tong_tien(["$25.00", "16.500.000 ₫"]), (25.0, "USD"))


@ca("v925 màn thật: Xem biên lai hỏi máy chủ đúng hồ sơ, không còn link thẳng /private/files, thư HTML hiện trong khung khoá script")
def _man_xem_bl():
	k = _kq()["xem_bl"]
	dung("không lỗi: %s" % k.get("loi"), "loi" not in k)
	dung("có nút Xem biên lai", k["co_nut"])
	la("không còn link thẳng tệp riêng", k["link_tho"], False)
	la("gọi đúng hồ sơ một lần", k["goi"], ["HS-META-GIA-1"])
	dung("có khung xem", k["co_khung"])
	la("khung khoá hết (sandbox rỗng)", k["sandbox"], "")
	dung("ruột thư hiện trong khung", "Biên lai giả 16.500.000" in k["srcdoc"])
	la("script trong thư không chạy ở app", k["script_chay"], 0)


@ca("v925 Codex #888: biên lai PDF giữ cửa sổ ngay lúc bấm, tải xong mới gán; bị chặn cửa sổ thì có nút Mở PDF")
def _man_xem_pdf():
	k = _kq()["pdf_mo"]
	dung("không lỗi: %s" % k.get("loi"), "loi" not in k)
	la("mở cửa sổ trước khi gọi máy chủ", k["truoc"], ["mo", "goi"])
	la("tải xong gán địa chỉ PDF", k["gan"], "blob:gia-1")
	la("không cần nút Mở PDF", k["nut_mo"], None)
	c = _kq()["pdf_chan"]
	dung("không lỗi: %s" % c.get("loi"), "loi" not in c)
	la("bị chặn cửa sổ thì có nút Mở PDF", c["nut_mo"], "blob:gia-1")


@ca("v925 máy soát hồ sơ Meta: đủ khi có biên lai, khớp sao kê thẻ, không lệch tiền; còn thiếu thì nói từng điều")
def _soat():
	du = {"co_bien_lai": 1, "the_khop": "Khớp sao kê thẻ 20/12", "canh_bao": "", "so_tien": 16500000, "tien_te": "VND", "tien_the": 16500000}
	la("đủ", M.soat(du), [])
	# Codex #888: khớp theo số tham chiếu mà tiền thẻ khác tiền Meta thì không được máy soát đủ.
	la("tiền thẻ khác tiền Meta", M.soat(dict(du, tien_the=17000000)), ["Số tiền cần kế toán xem"])
	la("khớp mà thiếu tiền thẻ", M.soat(dict(du, tien_the=0)), ["Số tiền cần kế toán xem"])
	la("Meta trừ ngoại tệ: kế toán xem", M.soat(dict(du, tien_te="USD", so_tien=650, tien_the=16500000)), ["Số tiền cần kế toán xem"])
	la("lệch tiền và lệch thẻ chỉ một dòng", M.soat(dict(du, tien_the=1, canh_bao="x")), ["Số tiền cần kế toán xem"])
	la("thiếu biên lai", M.soat(dict(du, co_bien_lai=0)), ["Chưa có biên lai"])
	la("chưa khớp thẻ", M.soat(dict(du, the_khop="Chưa thấy trên sao kê thẻ")), ["Chưa thấy trên sao kê thẻ"])
	la("lệch tiền", M.soat(dict(du, canh_bao="Số tiền ở nhật ký Meta và thư biên lai khác nhau")), ["Số tiền cần kế toán xem"])
	la("thiếu cả ba", len(M.soat({"canh_bao": "x"})), 3)


@ca("v925 Việc cần làm theo máy soát: kế toán duyệt hồ sơ đủ, xem hồ sơ lệch; Marketing chỉ đính biên lai thiếu, sửa hồ sơ trả lại; chờ sao kê thẻ thì không ai phải làm")
def _nhom_viec():
	du, thieu_bl, cho_the, lech = [], ["Chưa có biên lai"], ["Chưa thấy trên sao kê thẻ"], ["Số tiền cần kế toán xem"]
	def nv(tt, soat, lap, duyet):
		return M.nhom_viec({"trang_thai": tt, "soat": soat}, lap, duyet)
	la("kế toán: Chưa lập đủ", nv(M.TT_CHUA, du, False, True), [M.NV_DUYET])
	la("kế toán: Chờ duyệt đủ", nv(M.TT_CHO, du, False, True), [M.NV_DUYET])
	la("kế toán: lệch tiền", nv(M.TT_CHUA, lech, False, True), [M.NV_XEM])
	# Codex #888 vòng 2: lệch tiền kèm chưa thấy sao kê thẻ vẫn là việc kế toán xem, không chìm.
	la("kế toán: lệch tiền và chưa thấy thẻ", nv(M.TT_CHUA, cho_the + lech, False, True), [M.NV_XEM])
	la("kế toán: lệch tiền, thiếu biên lai, chưa thấy thẻ", nv(M.TT_CHUA, thieu_bl + cho_the + lech, True, True), [M.NV_BIEN_LAI, M.NV_XEM])
	la("kế toán: Chưa lập chờ sao kê thẻ", nv(M.TT_CHUA, cho_the, False, True), [])
	la("kế toán: Marketing đã gửi mà chưa đủ", nv(M.TT_CHO, cho_the, False, True), [M.NV_XEM])
	la("kế toán: đã duyệt, trả lại", (nv(M.TT_DUYET, du, False, True), nv(M.TT_TRA, du, False, True)), ([], []))
	la("Marketing: thiếu biên lai", nv(M.TT_CHUA, thieu_bl + cho_the, True, False), [M.NV_BIEN_LAI])
	la("Marketing: đủ thì không việc", nv(M.TT_CHUA, du, True, False), [])
	la("Marketing: bị trả lại", nv(M.TT_TRA, du, True, False), [M.NV_TRA])
	la("Marketing: chờ sao kê thẻ không việc", nv(M.TT_CHUA, cho_the, True, False), [])


@ca("v925 màn thật: kế toán thấy nút Duyệt N hồ sơ máy soát đủ, bấm hỏi lại rồi gửi đúng các hồ sơ đủ; Marketing không thấy nút đó")
def _man_duyet_ca():
	k = _kq()["duyet_ca"]
	dung("không lỗi: %s" % k.get("loi"), "loi" not in k)
	la("chữ nút", k["chu"], "Duyệt 1 hồ sơ máy soát đủ")
	la("gửi đúng hồ sơ đủ", k["gui"], [["HS-META-GIA-1"]])
	dung("hỏi lại trước khi duyệt", "máy đã soát đủ" in k["hoi"])
	dung("dòng thiếu nói lý do", "Máy soát: Chưa có biên lai" in k["chu_man"])
	la("Marketing không có nút duyệt cả loạt", k["mkt_co_nut"], False)


@ca("v925 Codex #888: giao dịch thẻ của hồ sơ đã duyệt không bị ghép lại cho hồ sơ khác cùng tiền, ở cả Việc cần làm, danh sách và xem")
def _giu_gd_da_duyet():
	import frappe

	class D(dict):
		__getattr__ = dict.get

	a = D(name="HS-GIA-A", ma_gd="GIA-A", luc_tru="2026-12-16 10:00:00", so_tien=5000000, tien_te="VND", the="", tham_chieu="",
		trang_thai=M.TT_DUYET, bien_lai="/private/files/a.pdf", khoa_the="gia:1", canh_bao="", tai_khoan_qc="", ly_do_tra="")
	b = D(a, name="HS-GIA-B", ma_gd="GIA-B", luc_tru="2026-12-16 11:00:00", trang_thai=M.TT_CHUA, bien_lai="/private/files/b.pdf", khoa_the="")
	gd = [{"khoa": "gia:1", "ngay_gd": "2026-12-17", "dv": "FACEBK *GIA", "tien": 5000000, "phan_loai": "meta"}]

	def get_all(dt, filters=None, **k):
		tt = (filters or {}).get("trang_thai")
		return [x for x in (a, b) if not tt or x.trang_thai in tt[1]]
	import sys
	import types
	vtd = types.ModuleType("vagabond.viec_tu_dong")
	vtd.dong_viec = lambda loai, ma, nhom, phu, ngay, qh: {"loai": loai, "ma": ma, "nhom": nhom}
	vtd_cu = sys.modules.get("vagabond.viec_tu_dong")
	sys.modules["vagabond.viec_tu_dong"] = vtd
	import vagabond
	goi_cu = getattr(vagabond, "viec_tu_dong", None)
	vagabond.viec_tu_dong = vtd
	cu = (frappe.get_all, M._gd_the, M._vai, M._kiem, frappe.get_doc)
	frappe.get_all, M._gd_the = get_all, (lambda cac_ky, cty=None: [dict(x) for x in gd])
	M._vai, M._kiem = (lambda: {"Accounts Manager"}), (lambda vai: None)
	frappe.get_doc = lambda dt, ten: {"HS-GIA-A": a, "HS-GIA-B": b}[ten]
	sv_cu = getattr(frappe.db, "get_single_value", None)
	frappe.db.get_single_value = lambda *x, **k: 1
	try:
		v = [x for x in M.viec({"Accounts Manager"}) if x["ma"] == "HS-GIA-B"]
		la("Việc cần làm: B không thành máy soát đủ", [x["nhom"] for x in v], [])
		ds = {r["name"]: r for r in M.danh_sach("2026-12-01", "2026-12-31")["rows"]}
		la("danh sách: A giữ giao dịch", ds["HS-GIA-A"]["khoa_the"], "gia:1")
		la("danh sách: B chưa thấy thẻ", ds["HS-GIA-B"]["soat"], ["Chưa thấy trên sao kê thẻ"])
		la("xem B khớp danh sách", M.xem("HS-GIA-B")["soat"], ["Chưa thấy trên sao kê thẻ"])
	finally:
		frappe.get_all, M._gd_the, M._vai, M._kiem, frappe.get_doc = cu
		if sv_cu is None:
			delattr(frappe.db, "get_single_value")
		else:
			frappe.db.get_single_value = sv_cu
		if vtd_cu is None:
			sys.modules.pop("vagabond.viec_tu_dong", None)
		else:
			sys.modules["vagabond.viec_tu_dong"] = vtd_cu
		if goi_cu is None:
			delattr(vagabond, "viec_tu_dong")
		else:
			vagabond.viec_tu_dong = goi_cu


@ca("v925 Codex #888: duyệt thẳng hay duyệt cả loạt đều lưu khoá giao dịch thẻ máy đã soát; chưa khớp thẻ thì không xoá khoá cũ")
def _duyet_luu_khoa():
	import frappe
	ghi, xem_tra = [], {"HS-1": {"khoa_the": "gia:1", "soat": []}, "HS-2": {"khoa_the": "", "soat": []}}
	cu = (M._doi, M.xem, M._kiem, M._vai, getattr(frappe.db, "sql", None), getattr(frappe.db, "exists", None), getattr(frappe.db, "get_value", None))
	M._doi = lambda ten, hd, **gt: ghi.append((ten, hd, gt.get("khoa_the", "<giữ>"))) or M.TT_DUYET
	M.xem = lambda ten: dict(xem_tra[ten])
	M._kiem, M._vai = (lambda vai: None), (lambda: {"Accounts Manager"})
	frappe.db.sql = lambda *a, **k: []
	frappe.db.exists = lambda *a, **k: True
	frappe.db.get_value = lambda *a, **k: M.TT_CHUA
	try:
		M.duyet("HS-1")
		la("duyệt thẳng lưu khoá", ghi[-1], ("HS-1", "duyet", "gia:1"))
		M.duyet("HS-2")
		la("chưa khớp thẻ thì giữ khoá cũ", ghi[-1], ("HS-2", "duyet", "<giữ>"))
		del ghi[:]

		class D(dict):
			__getattr__ = dict.get
		hs = [D(name=n, ma_gd="GD-" + n, luc_tru="2026-12-16 10:00:00", so_tien=5000000, tien_te="VND", trang_thai=M.TT_CHUA,
			bien_lai="/private/files/x.pdf", khoa_the="", canh_bao="") for n in ("HS-1", "HS-3", "HS-NGOAI")]
		gd = {"khoa": "gia:1", "ngay_gd": "2026-12-17", "tien": 5000000}
		get_all_cu, kq_cu = frappe.get_all, M._khop_quanh
		frappe.get_all = lambda dt, **k: list(hs)
		M._khop_quanh = lambda rows: {"GD-HS-1": gd} if [r.name for r in rows] == ["HS-1", "HS-3"] else {}
		try:
			la("duyệt cả loạt: chỉ hồ sơ máy soát đủ, không đụng hồ sơ ngoài danh sách", M.duyet_may_soat_du(json.dumps(["HS-3", "HS-1"])), {"so": 1, "bo": 1})
		finally:
			frappe.get_all, M._khop_quanh = get_all_cu, kq_cu
		la("duyệt cả loạt lưu khoá", ghi, [("HS-1", "duyet", "gia:1")])
	finally:
		M._doi, M.xem, M._kiem, M._vai = cu[:4]
		for ten, ham in zip(("sql", "exists", "get_value"), cu[4:]):
			if ham is None:
				delattr(frappe.db, ten)
			else:
				setattr(frappe.db, ten, ham)


@ca("v925 Codex #903: tài khoản có cả vai lập lẫn vai duyệt mở hồ sơ thấy Duyệt, Trả lại; không bị thay bằng Gửi duyệt")
def _man_hai_vai():
	k = _kq()["hai_vai"]
	dung("không lỗi: %s" % k.get("loi"), "loi" not in k)
	for tt in ("Chưa lập", "Chờ duyệt"):
		x = k.get(tt) or {}
		la("%s: có Trả lại" % tt, x.get("co_duyet"), True)
		la("%s: không có Gửi duyệt" % tt, x.get("khong_gui"), True)
		la("%s: bấm Duyệt gọi máy chủ" % tt, x.get("so_duyet"), 1)
