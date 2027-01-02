"""Ca kiểm v1230: máy soạn thêm cho màn Sao kê chưa có chứng từ (anh Việt chọn 30/12/2026).

Chốt phép thuần: nhận mã lô, quẹt thẻ viết liền; tin không bắt làm khoản chưa tới lúc; chỉ soạn khi
khớp chắc (một tài khoản, một hoá đơn, không chứng từ nghi trùng). Dữ liệu là dữ liệu giả cùng dạng.
Ghi sổ thật kiểm ở tầng bench (kiem_that/thu_may_soan_sao_ke_1230)."""

import subprocess
from pathlib import Path

from vagabond import chi_phi_meta as M
from vagabond import may_soan_sao_ke as S
from vagabond import tien_chua_chung_tu as T
from vagabond.khung.kiem_thu.nen import ca, dung, la

LO = "VAGABOND TT Lo LC-990101-001 16 GD 0000000001"
META = "RetailVISADN-800001-6000000-VND-600000000001-FACEBK KT0000001-The 000000001"
ZALO = "RetailVISADN-800002-1000000-VND-600000000002-ZALO KIEM THU-The 000000001"
POS = "POSRETAIL-80000003-000000XXXXXX0001-600000000003-QUAN KIEM THU M1-The 000000001"
DON = "PANCAKE0001 4 S10001O10001T0000001 10001"


@ca("v1230: dòng mang mã lô vào nhóm Lô chi, cùng khuôn mã với màn Lô chi; quẹt thẻ POSRETAIL vào nhóm thẻ và đọc được đơn vị")
def _nhom():
	from vagabond import lo_chi

	for m in (LO, "TT Lo LC990101001 ABC", "TT LC 990101 001", "LC-990101-0012", "VGB TT QC SHOPEE"):
		la("cùng khuôn với lo_chi: %s" % m, T.nhom_cua(m, T.NHOM_RA) == "lo_chi", bool(lo_chi.ma_lo_trong(m)))
	la("nhóm", [T.nhom_cua(m, T.NHOM_RA) for m in (LO, META, ZALO, POS)], ["lo_chi", "meta_the", "the", "the"])
	la("đọc đơn vị quẹt thẻ", (M.tach_mb(POS)["dv"], M.tach_mb(ZALO)["dv"]), ("QUAN KIEM THU M1", "ZALO KIEM THU"))


@ca("v1230: tin 08:00 không bắt làm khoản chưa tới lúc: Meta tháng này, đơn đặt trước trong 14 ngày; chỉ còn khoản chưa tới lúc thì không gửi tin; sang tháng thì nhắc lại")
def _toi_luc():
	la("Meta theo tháng", [T.chua_toi_luc("meta_the", n, "2026-12-30") for n in ("2026-11-30", "2026-12-01")], [False, True])
	la("Meta sang tháng", T.chua_toi_luc("meta_the", "2026-12-31", "2027-01-01"), False)
	la("đơn đặt trước 14 và 15 ngày", [T.chua_toi_luc("pancake", n, "2026-12-30") for n in ("2026-12-16", "2026-12-15")], [True, False])
	la("nhóm khác luôn nhắc", T.chua_toi_luc("khac", "2026-12-30", "2026-12-30"), False)
	g = [{"tien": 6000000, "ngay": "2026-12-20", "mo_ta": META}, {"tien": 1000000, "ngay": "2026-12-20", "mo_ta": ZALO}]
	dong = T.soan_ra(g, hom_nay="2026-12-30")[1]
	dung("dòng tổng chỉ đếm khoản phải làm: %s" % dong[0], dong[0].startswith("1 khoản, tổng 1.000.000 đ"))
	dung("khoản chưa tới lúc vẫn nêu số, không giấu: %s" % dong[-1], "Chưa tới lúc" in dong[-1] and "1 khoản, 6.000.000 đ" in dong[-1])
	la("chỉ còn Meta tháng này", T.soan_ra(g[:1], hom_nay="2026-12-30"), None)
	la("chỉ còn đơn đặt trước", T.soan_vao([{"tien": 700000, "ngay": "2026-12-29", "mo_ta": DON}], hom_nay="2026-12-30"), None)


@ca("v1230: phí ngoại tệ là dòng nhỏ cùng mã giao dịch; dòng thứ hai lớn hơn 10% thì không rõ, máy không soạn; tên đơn vị bỏ mã riêng từng lần")
def _phi():
	d = lambda n, t, ma="1", dv="ZALO KIEM THU": {"name": n, "tien": t, "dv": dv, "ma": ma, "so": "8"}
	la("dòng chính, phí, không rõ", S.loai_dong_the([d("P", 11000), d("C", 1000000), d("X", 500000), d("K", 11000, "2", "OPENAI KT0012345")]),
		{"C": ("ZALO KIEM THU", "chinh"), "P": ("ZALO KIEM THU", "phi"), "X": ("ZALO KIEM THU", ""), "K": ("OPENAI", "chinh")})


@ca("v1230: chỉ theo lần trước khi mọi lần cùng một tài khoản; đơn vị mới, ghi hai nơi, dòng không rõ loại thì không đoán")
def _lan_truoc():
	k = ("ZALO", "chinh")
	la("ba trường hợp", [S.tk_theo_lan_truoc(x, k) for x in ({k: {"6417"}}, {k: {"6417", "6427"}}, {}, None)], ["6417", "", "", ""])
	h = {("PHAN MEM", "chinh"): {"6417"}, ("PHAN MEM PLUS", "chinh"): {"6417"}, ("VNPAY QUAN A", "chinh"): {"3311"}}
	la("cùng chữ đầu thì theo; cổng thanh toán, chữ ngắn thì không", [S.tk_theo_lan_truoc(h, (x, "chinh")) for x in ("PHAN X", "VNPAY QUAN B", "CT PHAN")], ["6417", "", ""])
	la("cùng chữ đầu mà ghi hai nơi: không đoán", S.tk_theo_lan_truoc(h | {("PHAN KHAC", "chinh"): {"6427"}}, ("PHAN X", "chinh")), "")
	la("phí không lấy theo tiền mua", S.tk_theo_lan_truoc(h, ("PHAN X", "phi")), "")
	la("đơn vị mới", [S.so_tk_don_vi_moi(x) for x in ("OPENAI CHATGPT SUBSCR", "GOOGLE GOOGLE ONE", "QUAN KIEM THU")], ["6417", "6417", "3311"])
	la("lãi tiền gửi", [S.la_lai_tien_gui(x) for x in ("DDA Interest Payment.", "CHUYEN TIEN", None)], [True, False, False])
	la("không rõ loại hay đơn vị", [S.tk_theo_lan_truoc({x: {"6417"}}, x) for x in (("ZALO", ""), ("", "chinh"))], ["", ""])


@ca("v1230: chứng từ ghi tay chưa gắn sao kê đúng số tiền, hay bút toán gộp cùng tài khoản chi, thì máy dừng để khỏi ghi hai lần")
def _trung():
	ds = lambda con, ngay="2026-12-20", tk=(): [{"ma": "JE-1", "ngay": ngay, "con": con, "tk_no": set(tk)}]
	f = lambda x: S.chung_tu_trung(x, 1000000, "2026-12-22", "6417")
	la("đúng số", f(ds(1000000)), "JE-1")
	la("gộp cùng tài khoản chi", f(ds(5000000, tk=("6417",))), "JE-1")
	la("gộp khác tài khoản chi", f(ds(5000000, tk=("6427",))), "")
	la("nhỏ hơn khoản này", f(ds(900000, tk=("6417",))), "")
	la("quá 45 ngày", f(ds(1000000, "2026-11-06")), "")
	la("đã gắn đủ", f(ds(0)), "")
	la("đã gắn đủ mà khoản này chỉ vài hào lẻ", S.chung_tu_trung(ds(0), 0.4, "2026-12-22", "6417"), "")


@ca("v1230: lãi tiền gửi và tiền khách trả theo hoá đơn cũng dừng khi chứng từ TIỀN VÀO ghi tay chưa gắn sao kê đã là khoản này (Codex #1260)")
def _trung_vao():
	import unittest.mock as um

	hoi = []

	def chua_gan(tk, chieu="ra"):
		hoi.append((tk, chieu))
		return [{"ma": "JE-9", "ngay": "2026-12-20", "con": 26008, "tk_no": set()}]

	def soan(tien, mo_ta):
		r = {"chieu": "vao", "nhom": "khac", "tk": "NH-GIA", "nhan_ngan_hang": "NH", "tien": tien, "ngay": "2026-12-22", "mo_ta": mo_ta, "may_soan": 0}
		S.bo_sung(r, "CTY-GIA", {}, "")
		return r.get("cach"), r["may_soan"], r.get("nghi_trung")

	with um.patch.object(S, "_chua_gan", chua_gan), um.patch.object(S, "_tk_so", lambda cty, so: "TK-" + so), \
			um.patch.object(S.khop_cong_no, "ung_vien", lambda cty, mo_ta, cho=None: [{"name": "SI-1", "so": "1234", "con": 26008, "no": 0}]), \
			um.patch.object(S.frappe, "get_all", lambda *a, **k: []):
		la("lãi đã ghi tay", soan(26008, "DDA Interest Payment."), (None, 0, "JE-9"))
		la("lãi khác số tiền vẫn soạn", soan(22319, "DDA Interest Payment."), ("lai", 1, None))
		r = {"chieu": "vao", "nhom": "khac", "tk": "NH-GIA", "nhan_ngan_hang": "NH", "tien": 26008, "ngay": "2026-12-22", "mo_ta": "VAT 1234", "may_soan": 0}
		S.bo_sung(r, "CTY-GIA", {}, "FT-GIA")
		la("khách trả đã ghi tay", (r.get("cach"), r["may_soan"], r.get("nghi_trung")), (None, 0, "JE-9"))
	la("chỉ hỏi chứng từ tiền vào", set(hoi), {("NH-GIA", "vao")})


@ca("v1230: khách ghi số hoá đơn: phải đúng cả số hoá đơn và số còn nợ, và chỉ một hoá đơn; số 0 đứng đầu không làm lệch")
def _so_hd():
	K = S.khop_cong_no
	la("đọc số", [K.so_hoa_don_trong(x) for x in ("CTY KIEM THU VAT 1234 T09 2026", "TT HOA DON SO 00056", "HD-2612-0001", "CHUYEN TIEN 1234")],
		[{"1234"}, {"56"}, {"2612"}, set()])
	hd = [{"name": "SI-1", "so": "00001234", "con": 4275000}, {"name": "SI-2", "so": "1235", "con": 4275000}]
	khop = lambda ds, nd, t: K.de_xuat(ds, nd, t)["chac"]  # noqa: E731
	la("khớp", khop(hd, "VAT 1234 T09 2026", 4275000), ["SI-1"])
	la("sai tiền", khop(hd, "VAT 1234", 4274000), [])
	la("hai hoá đơn cùng số khác năm", khop(hd + [{"name": "SI-3", "so": "1234", "con": 4275000}], "VAT 1234", 4275000), [])
	la("không ghi số", khop(hd, "CHUYEN TIEN", 4275000), [])


@ca("v1230: câu của lô chi nói rõ bao nhiêu hồ sơ còn chờ duyệt")
def _cau_lo():
	la("câu", S.cau_lo("LC-990101-001", {"cho": 19, "duyet": 1, "xong": 0}),
		"Lô chi LC-990101-001: 1 hồ sơ đã duyệt, máy ghi nhận được khi đủ uỷ nhiệm chi; 19 hồ sơ còn chờ duyệt.")


@ca("v1230 màn: lô chi và phiếu thu nháp có nút đúng việc, cả loạt hiện kết quả từng khoản, không mời xem bút toán khi kết quả không phải bút toán (hanh_vi/sao_ke_may_soan_1230.js)")
def _hanh_vi():
	goc = Path(__file__).resolve().parents[3]
	r = subprocess.run(["node", "vagabond/khung/kiem_thu/hanh_vi/sao_ke_may_soan_1230.js"], cwd=goc, capture_output=True, text=True, timeout=180)
	dung("ca hành vi đạt:\n" + (r.stdout + r.stderr)[-1500:], r.returncode == 0 and "0 ca hong" in r.stdout)
