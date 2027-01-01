# -*- coding: utf-8 -*-
"""v1307 nhắc khi thu ngân chọn nhầm phương thức thanh toán, nguồn đơn (anh Việt 31/12/2026).

Bẫy: nhắc sai trên bill đúng thì thu ngân quen tay bấm bỏ qua cả lần nhắc đúng, nên ca giữ cả hai chiều: phải nhắc
và KHÔNG được nhắc. Mã trong ca đều bịa. Màn hình chạy thật trong node: hanh_vi/nham_pt_1307.cjs."""
import subprocess
from pathlib import Path
from types import SimpleNamespace as NS
from unittest.mock import patch


from vagabond import chiem_sao_ke, luat_thanh_toan as L, ma_bill, pt_ck, pt_thanh_toan, thanh_toan_nhieu
from vagabond.khung.kiem_thu.nen import ca, dung, la
from vagabond.khung.kiem_thu.thu_su_co_290 import D, nap

BANG = [dict({"mau": "", "bat": 0, "quay": 0}, **p) for p in pt_thanh_toan.MAC_DINH]
QUAY = [p["ten"] for p in BANG if p["quay"]]
NGUON = [{"v": "Tại chỗ", "pt": QUAY, "rieng": 0}] + [{"v": x, "pt": [x], "rieng": 1} for x in ("GrabFood", "BeFood", "GreenSM Food", "ShopeeFood")]
MA = "TCVQ4PFX"


def _soi(pt, ma, nguon="Tại chỗ", an=0, bill=MA):
	return L.nghi_nham(pt, ma, nguon, BANG, NGUON, ma_bill=bill, an_ma=an, pt_ck=pt_ck.DS_CK)


def _doi(x):
	return [(d["pt"], d["nguon"]) for d in x["doi"]] if x else None


@ca("v1307 nhận ra mã của phương thức khác và chỉ đúng chỗ cần đổi")
def _nhan_ra():
	for nhan, pt, ma, nguon, an, loai, doi in (
		("thẻ Payoo mà gõ mã GrabFood", "Thẻ - Payoo", "gf-689", "Tại chỗ", 0, "ma_khac", [("GrabFood", "GrabFood")]),
		("tiền mặt mà gõ mã GreenSM", "Tiền mặt", "XSM-3621", "Tại chỗ", 1, "ma_khac", [("GreenSM Food", "GreenSM Food")]),
		("đơn GrabFood mà mã 8 số của BeFood", "GrabFood", "76481763", "GrabFood", 0, "ma_khac", [("BeFood", "BeFood")]),
		("đơn GrabFood mà mã bốn số của ShopeeFood", "GrabFood", "3621", "GrabFood", 0, "khac_so_chu_so", [("ShopeeFood", "ShopeeFood")]),
		("đơn ShopeeFood mà mã ba số của GrabFood", "ShopeeFood", "689", "ShopeeFood", 0, "khac_so_chu_so", [("GrabFood", "GrabFood")]),
		("đơn BeFood mà mã GrabFood", "BeFood", "GF-689", "BeFood", 0, "ma_khac", [("GrabFood", "GrabFood")]),
		("đơn GrabFood mà mã OnePay", "GrabFood", "PL_VAGABOND_260801143012", "GrabFood", 0, "ma_khac", [("OnePay", "Tại chỗ")]),
		("thẻ Payoo mà gõ mã OnePay", "Thẻ - Payoo", "PL_VAGABOND_260801143012", "Tại chỗ", 0, "ma_khac", [("OnePay", "")]),
		("thẻ Payoo mà gõ mã bill chuyển khoản", "Thẻ - Payoo", MA, "Tại chỗ", 0, "ma_bill", [("Chuyển khoản", "")]),
		("đã gõ mã thẻ rồi đổi sang tiền mặt", "Tiền mặt", "249853", "Tại chỗ", 1, "the_doi_sang", None),
		("đã gõ mã thẻ rồi đổi sang chuyển khoản", "Chuyển khoản", "249853", "Tại chỗ", 1, "the_doi_sang", None),
	):
		x = _soi(pt, ma, nguon, an)
		la(nhan, x and x["loai"], loai)
		if doi is not None:
			la(nhan + ", đổi sang", _doi(x), doi)
		elif x:
			dung(nhan + ", gợi ý thẻ Payoo và Shinhan", {"Thẻ - Payoo", "Thẻ - ShinhanBank"} <= {d["pt"] for d in x["doi"]})
			dung("không gợi ý lại chính nó, tối đa ba", pt not in [d["pt"] for d in x["doi"]] and len(x["doi"]) <= 3)


@ca("v1323 Cài đặt bật cách trả của sàn cho cả Tại chỗ: đổi sang GrabFood vẫn phải đổi luôn nguồn đơn")
def _doi_ca_nguon():
	rong = [dict(NGUON[0], pt=QUAY + ["GrabFood", "BeFood"])] + NGUON[1:]
	def doi(pt, ma, nguon):
		return _doi(L.nghi_nham(pt, ma, nguon, BANG, rong, ma_bill=MA, pt_ck=pt_ck.DS_CK))
	la("bill Tại chỗ gõ mã Grab", doi("Thẻ - ShinhanBank", "GF-123", "Tại chỗ"), [("GrabFood", "GrabFood")])
	la("đang đúng nguồn GrabFood mà chọn thẻ", doi("Thẻ - ShinhanBank", "GF-123", "GrabFood"), [("GrabFood", "")])
	# Tắt Tiền mặt ở Cài đặt thì Khách sỉ (Chuyển khoản, Tiền mặt) cũng chỉ còn một cách trả, nhưng không phải nguồn của sàn.
	si = [{"v": "Khách sỉ", "pt": ["Chuyển khoản"], "rieng": 1}]
	la("còn mỗi chuyển khoản ở Khách sỉ: giữ nguồn Tại chỗ", _doi(L.nghi_nham("Thẻ - ShinhanBank", MA, "Tại chỗ", BANG, si + rong, ma_bill=MA, pt_ck=pt_ck.DS_CK)), [("Chuyển khoản", "")])
	la("đơn GrabFood mà mã OnePay thì về Tại chỗ", doi("GrabFood", "PL_VAGABOND_260801143012", "GrabFood"), [("OnePay", "Tại chỗ")])


@ca("v1307 bill đúng thì im: không nhắc sai")
def _im():
	for nhan, a in (
		("chưa gõ mã", ("Thẻ - Payoo", "")),
		("Payoo 6 số", ("Thẻ - Payoo", "249853")), ("Payoo 6 ký tự có thể là Shinhan, không đoán", ("Thẻ - Payoo", "F72162")),
		("Payoo 8 số không phải BeFood (Codex PR 1361)", ("Thẻ - Payoo", "76481763")),
		("Shinhan", ("Thẻ - ShinhanBank", "046327")), ("OnePay", ("OnePay", "PL_VAGABOND_260801143012")),
		("Shinhan gõ 12 số: không rõ của ai, để cửa lưu báo sai dạng", ("Thẻ - ShinhanBank", "123456789012")),
		("GrabFood ba số trơn", ("GrabFood", "689", "GrabFood")), ("GrabFood năm số: không rõ của ai", ("GrabFood", "36215", "GrabFood")), ("GrabFood đủ mã", ("GrabFood", "gf-689", "GrabFood")),
		("BeFood", ("BeFood", "76481763", "BeFood")), ("ShopeeFood", ("ShopeeFood", "3621", "ShopeeFood")), ("GreenSM gõ tắt", ("GreenSM Food", "3621", "GreenSM Food")),
		("chuyển khoản mang mã bill", ("Chuyển khoản", MA)), ("Shinhan CK mang mã bill", ("Chuyển khoản - Shinhan", MA)),
		("chuyển khoản gõ số tham chiếu ngân hàng", ("Chuyển khoản", "76481763")), ("chuyển khoản gõ mã tham chiếu", ("Chuyển khoản", "FT26365000001")),
		("tiền mặt gõ chữ thường làm ghi chú", ("Tiền mặt", "khach quen", "Tại chỗ", 1)), ("công nợ gõ tên khách", ("Công nợ", "Quán Mẫu 12")),
		("phương thức không có trong danh sách", ("Lạ", "GF-1")), ("chưa chọn phương thức", ("", "GF-1")),
	):
		la(nhan, _soi(*a), None)


@ca("v1307 mẫu mã hỏng trong Cài đặt không làm hỏng phép nhắc; phương thức đang tắt không được gợi ý")
def _bang_la():
	la("bảng rỗng", L.nghi_nham("Tiền mặt", "GF-1", "", [], []), None)
	con = [p for p in BANG if p["ten"] != "GrabFood"]
	x = L.nghi_nham("Thẻ - Payoo", "GF-689", "Tại chỗ", con, NGUON)
	la("GrabFood tắt thì không nhắc sang GrabFood", x, None)
	hong = [dict(p, mau="^GF-(") if p["ten"] == "GrabFood" else p for p in BANG]
	la("mẫu sai cú pháp thì bỏ qua", L.nghi_nham("Thẻ - Payoo", "GF-689", "Tại chỗ", hong, NGUON), None)


def _cua(bill=None, nhan=None, gd=(), khac=(), dong=(), sh="BA-SH", gio=()):
	"""soi_nham THẬT; chỉ giả biên: quyền, đọc hoá đơn, sao kê, tìm bill trùng mã."""
	vet = NS(quyen=0, sepay=[], loc=[])

	def quyen():
		vet.quyen += 1

	def sepay(ma):
		vet.sepay.append(ma)
		return dict({"nhan": 0, "gd": []}, **(nhan or {}))

	def tim(dt, filters=None, **k):
		if dt == "Sales Invoice Item":
			return [D(x) for x in gio if x["parent"] in filters["parent"][1]]
		vet.loc.append(filters)
		return [D(x) for x in khac]
	fr = NS(whitelist=lambda *a, **k: (lambda f: f), get_doc=lambda dt, n: D(bill), get_all=tim, parse_json=__import__("json").loads)
	g = {"frappe": fr, "_kiem_quyen_ban": quyen, "luat_thanh_toan": L, "pt_ck": pt_ck, "ma_bill": ma_bill, "chiem_sao_ke": chiem_sao_ke,
		"pt_thanh_toan": NS(ds=lambda chi_dung=False: BANG, theo_ten=lambda t: next((p for p in BANG if p["ten"] == t), None), ba_shinhan=lambda: sh),
		"_nguon_don": lambda: NGUON, "NGUON_CU": {"QR tại bàn": "Tại chỗ"}, "_sepay_bill": sepay, "cint": lambda x: int(x or 0),
		"getdate": lambda x: x, "nowdate": lambda: "2026-12-31", "flt": lambda x: float(x or 0), "_tien": lambda n: "{:,.0f}".format(n).replace(",", ".")}
	for t in ("_nham_tien_da_ve", "_nham_ma_da_dung", "_nham_bill_cho", "soi_nham"):
		nap("ban_hang.py", t, g)

	def goi(**k):
		with patch.object(chiem_sao_ke, "tien_theo_tk", lambda ds: list(gd)), patch.object(thanh_toan_nhieu, "dong_cua", lambda n: list(dong)):
			vet.ra = g["soi_nham"](**k)["nhac"]
			return [(x["loai"], _doi(x)) for x in vet.ra]
	goi.cau = lambda **k: goi(**k) and vet.ra[0]["cau"]
	return goi, vet


@ca("v1307 ngân hàng đã nhận tiền của bill mà chọn cách khác thì nhắc; bill chia nhiều cách có phần chuyển khoản thì im")
def _tien_ve():
	co = {"nhan": 100000, "gd": ["BT-1"]}
	goi, vet = _cua(nhan=co, gd=[("BA-MB", 100000)])
	la("đang chọn tiền mặt", goi(pt="Tiền mặt", nguon="Tại chỗ", bill=MA), [("tien_da_ve", [("Chuyển khoản", "")])])
	la("đang chọn chuyển khoản thì im", goi(pt="Chuyển khoản", bill=MA), [])
	la("số dư trả trước thì im", goi(pt="Số dư trả trước", bill=MA), [])
	la("có kiểm quyền mỗi lần", vet.quyen, 3)
	so = len(vet.sepay)
	la("vừa gõ mã thì không đọc sao kê", (goi(pt="Tiền mặt", bill=MA, chi_ma=1), len(vet.sepay) - so), ([], 0))
	la("mã đơn không phải mã bill thì không dò", (goi(pt="Tiền mặt", bill="900001"), len(vet.sepay) - so), ([], 0))
	chia = '[{"pt": "%s", "so_tien": 40000}, {"pt": "Tiền mặt", "so_tien": 60000}]'
	la("chia có phần chuyển khoản", goi(pt="Tiền mặt", bill=MA, dong=chia % "Chuyển khoản"), [])
	la("chia mà không có phần chuyển khoản: nhắc, không đổi giúp", goi(pt="Tiền mặt", bill=MA, dong=chia % "Thẻ - Payoo"), [("tien_da_ve", [])])
	goi, _ = _cua(nhan={"nhan": 0, "ro": 0, "nhieu_ma": 1})
	la("tiền ghi hai mã bill thì không kết luận", goi(pt="Tiền mặt", bill=MA), [])


@ca("v1307 chọn chuyển khoản nhầm ngân hàng thì nhắc ngay, cùng phép với cửa ghi sổ (Codex PR 1361)")
def _sai_nh():
	co = {"nhan": 100000, "gd": ["BT-1"]}
	goi, _ = _cua(nhan=co, gd=[("BA-SH", 100000)])
	la("tiền về Shinhan mà chọn Chuyển khoản", goi(pt="Chuyển khoản", bill=MA), [("sai_ngan_hang", [("Chuyển khoản - Shinhan", "")])])
	la("đúng Shinhan", goi(pt="Chuyển khoản - Shinhan", bill=MA), [])
	goi, _ = _cua(nhan=co, gd=[("BA-MB", 100000)])
	la("tiền về MB mà chọn Shinhan", goi(pt="Chuyển khoản - Shinhan", bill=MA), [("sai_ngan_hang", [("Chuyển khoản", "")])])


@ca("v1307 mã đã nằm ở bill khác cùng ngày thì nhắc; bill đã lưu giữ nguyên mã thì không hỏi lại")
def _trung():
	khac = [{"name": "HD-2", "custom_pancake_display_id": "TCVAAAAA", "vgb_pt_thanh_toan": "Thẻ - Payoo", "grand_total": 90000, "creation": "2026-12-31 09:15:00"}]
	goi, vet = _cua(khac=khac)
	la("trùng mã thẻ", goi(pt="Thẻ - Payoo", ma="249 853", nguon="Tại chỗ", bill=MA), [("ma_da_dung", [])])
	la("dò theo mã đã chuẩn hoá, đúng ngày", (vet.loc[0]["vgb_ma_tham_chieu"], vet.loc[0]["posting_date"]), ("249853", "2026-12-31"))
	la("chuyển khoản không dò trùng ở đây", goi(pt="Chuyển khoản", ma="FT1", nguon="Tại chỗ", bill=MA), [])
	luu = {"name": "HD-1", "custom_nguon": "QR tại bàn", "custom_pancake_display_id": MA, "vgb_pt_thanh_toan": "Thẻ - Payoo", "vgb_ma_tham_chieu": "249853"}
	goi, vet = _cua(bill=luu, khac=khac)
	la("giữ nguyên phương thức và mã", goi(pt="Thẻ - Payoo", ma="249853", name="HD-1"), [])
	cu, _ = _cua(bill=dict(luu, vgb_ma_tham_chieu="GF-689"))
	la("mã sàn đã được giữ nguyên lúc lưu thì mở lại không hỏi nữa", cu(pt="Thẻ - Payoo", ma="GF-689", name="HD-1"), [])
	la("sửa mã mới thì soi", goi(pt="Thẻ - Payoo", ma="249854", name="HD-1"), [("ma_da_dung", [])])
	la("trừ chính bill đang mở", vet.loc[0]["name"], ["!=", "HD-1"])
	ngay_cu, vet = _cua(bill=dict(luu, posting_date="2026-12-30"), khac=khac)
	ngay_cu(pt="Thẻ - Payoo", ma="249854", name="HD-1", ngay="2026-12-31")
	la("sửa bill ngày cũ thì dò theo ngày của bill đó, không phải hôm nay (Codex PR 1361)", [x["posting_date"] for x in vet.loc], ["2026-12-30"])
	la("nguồn, mã bill lấy từ hoá đơn, không tin màn gửi lên", goi(pt="Thẻ - Payoo", ma=MA, name="HD-1", bill="KHAC", nguon="GrabFood"), [("ma_bill", [("Chuyển khoản", "")])])


@ca("v1307 đơn sàn lưu lại lần nữa: nhắc ngay lúc gõ mã, cùng số tiền thì nói gần như chắc trùng")
def _trung_san():
	khac = [{"name": "HD-9", "custom_pancake_display_id": "GF-689", "vgb_pt_thanh_toan": "GrabFood", "grand_total": t, "creation": "2026-12-31 0%d:15:00" % g}
		for g, t in ((9, 50000), (8, 90000))]
	goi, vet = _cua(khac=khac)
	a = dict(pt="GrabFood", ma="689", nguon="GrabFood")
	la("gõ mã xong nhắc luôn", goi(chi_ma=1, **a), [("ma_da_dung", [])])
	la("không đọc sao kê lúc gõ", vet.sepay, [])
	la("cùng số tiền thì nêu đúng bill đó", goi.cau(tien=90000, **a), "Mã GF-689 đã nhập ở bill GF-689 lúc 08:15, 90.000 đ, GrabFood. Cùng mã, cùng số tiền: nhiều khả năng đơn này đã được lưu rồi.")
	la("khác số tiền thì chỉ nêu bill gần nhất", goi.cau(tien=70000, **a), "Mã GF-689 đã nhập ở bill GF-689 lúc 09:15, 50.000 đ, GrabFood.")


@ca("v1307 khách đang có bill tạm tính cùng món, cùng tiền mà lập bill mới thì nhắc; khác món, bill đã lưu thì im")
def _bill_cho():
	cho = [{"name": "HD-3", "custom_pancake_display_id": "TCVBBBBB", "vgb_so_ban": "B11", "grand_total": 90000, "creation": "2026-12-31 14:05:00"}]
	gio = [{"parent": "HD-3", "item_code": "M1", "qty": 1}, {"parent": "HD-3", "item_code": "M2", "qty": 1}, {"parent": "HD-3", "item_code": "M1", "qty": 1}]
	goi, vet = _cua(khac=cho, gio=gio)
	mon = '[{"item_code": "M2", "qty": 1}, {"item_code": "M1", "qty": 2}]'
	a = dict(pt="Tiền mặt", nguon="Tại chỗ", bill=MA, quay="TCV", tien=90000)
	la("cùng giỏ dù tách dòng", goi(mon=mon, **a), [("bill_cho", [])])
	dung("nêu bàn và giờ", "TCVBBBBB, bàn B11 lúc 14:05" in goi.cau(mon=mon, **a))
	la("chỉ dò bill tạm tính chưa huỷ, đúng điểm, đúng ngày", [vet.loc[-1][k] for k in ("vgb_tam_tinh", "vgb_huy", "docstatus", "vgb_quay", "posting_date")], [1, 0, 0, "TCV", "2026-12-31"])
	la("khác số lượng", goi(mon='[{"item_code": "M1", "qty": 1}]', **a), [])
	so = len(vet.loc)
	la("bill 0 đồng, thiếu điểm bán, chưa có món thì không dò", (goi(mon=mon, **dict(a, tien=0)), goi(mon=mon, **dict(a, quay="")), goi(**a), len(vet.loc) - so), ([], [], [], 0))
	la("giỏ rỗng không bao giờ giống nhau", L.cung_gio_mon([], []), False)


@ca("v1307 chuẩn hoá mã ghi vào đơn giữ nguyên cách cũ")
def _chuan():
	la("mã", [L.chuan_ma(*x) for x in (("GrabFood", "#689"), ("GrabFood", "gf-689"), ("GreenSM Food", "3621"), ("GreenSM Food", "xsm-1"), ("Thẻ - Payoo", " a1 b2 "), ("BeFood", None))],
		["GF-689", "GF-689", "XSM-3621", "XSM-1", "A1B2", ""])


@ca("v1307 màn hình thật: hộp nhắc ở mọi cửa lưu, đổi giúp, giữ nguyên, mạng hỏng thì cho qua")
def _man():
	r = subprocess.run(["node", str(Path(__file__).with_name("gia_lap_trang.js")), "--nham-pt"], capture_output=True, text=True, timeout=120)
	dung("node: " + (r.stderr or r.stdout)[-900:], r.returncode == 0 and "nham_pt: đạt" in r.stdout)


SAN = ("GrabFood", "BeFood", "GreenSM Food", "ShopeeFood")


def _tiem(tat=()):
	"""Cài đặt như tiệm đang chạy: sàn bật cả cho quầy, Payoo chỉ bật cho Sales. tat: cách trả tắt hẳn."""
	bang = [dict(p, **({"quay": 1} if p["ten"] in SAN else {"quay": 0, "online": 1} if p["ten"] == "Thẻ - Payoo" else {})) for p in BANG if p["ten"] not in tat]
	con = [p["ten"] for p in bang]
	chung = [p["ten"] for p in bang if p["quay"] or p.get("online")]
	rieng = [(x, [x]) for x in SAN] + [("Khách sỉ", ["Chuyển khoản", "Tiền mặt"])]
	return bang, [{"v": x, "pt": chung, "rieng": 0} for x in ("Tại chỗ", "Mang về")] + [
		{"v": v, "pt": [x for x in pt if x in con], "rieng": 1} for v, pt in rieng]


@ca("v1323 phá thử phép soi: mọi cách trả, nguồn, mã, tắt từng cách trả; đổi xong phải hợp lệ, đơn sàn đúng nguồn, không nhắc lại")
def _pha_soi():
	ma = ("GF-123", "gf 689", "689", "3621", "#3621", "76481763", "XSM-3621", "046327", "F72162", "PL_VAGABOND_260801143012", MA, "123456789012", "A" * 40, "GF-", "0", "khach")
	loi, dem = set(), 0
	for tat in [()] + [(p["ten"],) for p in BANG] + [SAN, ("Tiền mặt", "Chuyển khoản")]:
		bang, nguon = _tiem(tat)
		theo = {n["v"]: n["pt"] for n in nguon}
		for p, n, m, an in ((p["ten"], n, m, an) for p in bang for n in nguon if p["ten"] in n["pt"] for m in ma for an in (0, 1)):
			for d in (L.nghi_nham(p, m, n["v"], bang, nguon, ma_bill=MA, an_ma=an, pt_ck=pt_ck.DS_CK) or {}).get("doi", []):
				dem += 1
				ng = d["nguon"] or n["v"]
				lai = L.nghi_nham(d["pt"], "" if d["pt"] in pt_ck.DS_CK else m, ng, bang, nguon, ma_bill=MA, pt_ck=pt_ck.DS_CK)
				if d["pt"] not in theo[ng] or d["pt"] == p or (d["pt"] in SAN and ng != d["pt"]) or lai:
					loi.add((p, n["v"], m, d["pt"], ng, tat))
	la("lựa chọn đổi sai", sorted(loi)[:5], [])
	dung("có đủ lựa chọn để soi, có %d" % dem, dem > 300)


@ca("v1323 thu ngân bấm loạn 240 lượt trên app thật: bill lưu xuống đúng như hộp xác nhận, đơn sàn đúng nguồn, mã lạ phải được hỏi")
def _pha_man():
	r = subprocess.run(["node", str(Path(__file__).with_name("gia_lap_trang.js")), "--pha-thu", "240", "1"], capture_output=True, text=True, timeout=120)
	dung((r.stdout + r.stderr)[-1800:], r.returncode == 0 and "0 lượt hỏng" in r.stdout)
