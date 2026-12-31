"""Ca kiểm v1268: đối chiếu sổ phụ ngân hàng (anh Việt 30/12/2026 "Ok làm đi").

Chốt phép thuần: đọc số dư đầu, cuối kỳ; biết tệp thiếu dòng; ghép một-một nên hai khoản cùng ngày cùng tiền
mà SePay sót một vẫn báo thiếu; chỉ cho chốt số dư khi tệp tự chứng minh được. Dữ liệu giả cùng dạng.
Truy vấn và sổ cái thật kiểm ở tầng bench (kiem_that/thu_so_phu_1268)."""

import os
import subprocess

from vagabond import nhap_sao_ke as N
from vagabond import so_phu as P
from vagabond.khung.kiem_thu.nen import ca, dung, la

SHB = [["Ngày", "Loại giao dịch", "Ghi nợ", "Ghi có", "Số dư", "Số tham chiếu", "Ghi chú"],
	["03/11/2026", "Phí", "50,000", "-", "1,650,000", None, "PHI THU"],
	["02/11/2026", "Thanh toán", "-", "200,000", "1,700,000", None, "Shinhan thanh toan cho MID 1"],
	["01/11/2026", "Thanh toán", "-", "500,000", "1,500,000", None, "Shinhan thanh toan cho MID 1"]]
MB = [["NGÂN HÀNG THỬ"], ["Số tài khoản: 0000 1111 2222"], ["Từ ngày 01/12/2026 đến ngày 31/12/2026"],
	["Số dư đầu kỳ", None, None, None, None, "1.000.000"],
	["STT", "Ngày giao dịch", "Số bút toán", "Phát sinh nợ", "Phát sinh có", "Số dư", "Nội dung"],
	[1, "02/12/2026 08:00:00", "FT26000000001", "", "300.000", "1.300.000", "KHACH A CK"],
	[2, "02/12/2026 09:00:00", "FT26000000002", "", "300.000", "1.600.000", "KHACH B CK"],
	[3, "05/12/2026 10:00:00", "FT26000000003", "100.000", "", "1.500.000", "TRA NCC"],
	["", "", "Tổng cộng", "100.000", "600.000", "", ""], ["Số dư cuối kỳ: 1.500.000 VND"]]


def _tt(bang):
	ds, loi = N.doc_bang(bang)
	la("đọc được tệp", loi, "")
	return ds, P.tom_tat(ds, P.dau_tep(bang))


def _so(ten, ngay, vao=0, ra=0, ref="", mo_ta="", tid=""):
	return {"name": ten, "ngay": ngay, "vao": vao, "ra": ra, "ref": ref, "mo_ta": mo_ta, "tid": tid}


@ca("v1268: sổ phụ Shinhan (cột Ghi chú, mới trước cũ sau, không có dòng số dư đầu) vẫn ra đúng số dư đầu, cuối kỳ")
def _shinhan():
	ds, t = _tt(SHB)
	la("nội dung lấy từ Ghi chú", ds[0]["noi_dung"], "PHI THU")
	la("đầu, vào, ra, cuối", (t["dau"], t["vao"], t["ra"], t["cuoi"]), (1000000, 700000, 50000, 1650000))
	la("tự cân", (t["can"], t["kiem_duoc"], t["dut"]), (1, 1, []))
	la("kỳ theo giao dịch", (t["tu"], t["den"], t["co_ky"]), ("2026-11-01", "2026-11-03", 0))


@ca("v1268: sổ phụ dạng có kỳ, số dư đầu ở ô bên phải, số dư cuối chung ô; thiếu một dòng thì chỉ đúng chỗ đứt, không cho chốt")
def _mb():
	_ds, t = _tt(MB)
	la("số dư", (t["dau"], t["cuoi"], t["can"]), (1000000, 1500000, 1))
	la("kỳ ghi trên tệp", (t["tu"], t["den"], t["co_ky"]), ("2026-12-01", "2026-12-31", 1))
	_ds, t = _tt(MB[:6] + MB[7:])
	la("thiếu dòng", (t["can"], t["lech_can"], [(x["ngay"], x["lech"]) for x in t["dut"]]), (0, -300000, [("2026-12-05", 300000)]))
	dung("không chốt được", "thiếu dòng" in P.loi_chot(dict(t, thua=[], so_thua=0), "2027-01-02"))
	d = [["Số dư đầu kỳ", "Số dư cuối kỳ"], ["1.000.000", "0"]] + MB[4:9]
	la("số nằm dòng dưới, số dư 0 là số thật", (P.dau_tep(d)["dau"], P.dau_tep(d)["cuoi"]), (1000000, 0))


@ca("v1268: trong một ngày ngân hàng xếp ngược chiều vẫn nối được số dư; tài khoản thấu chi số dư âm đọc đúng")
def _chieu():
	d = [MB[4], [1, "02/12/2026", "A1", "", "300.000", "-400.000", "b"], [2, "02/12/2026", "A2", "", "300.000", "-700.000", "a"],
		[3, "03/12/2026", "A3", "50.000", "", "-450.000", "c"]]
	_ds, t = _tt(d)
	la("âm và đảo trong ngày", (t["dau"], t["cuoi"], t["can"]), (-1000000, -450000, 1))


@ca("v1268: tệp không có số dư thì vẫn so được giao dịch, nhưng nói rõ chưa so được số dư, không coi ô trống là 0")
def _khong_so_du():
	_ds, t = _tt([r[:5] + r[6:] for r in MB[4:8]])
	la("không có số dư", (t["dau"], t["cuoi"], t["can"], t["kiem_duoc"]), (None, None, 0, 0))
	dung("câu báo", "không có số dư" in P.loi_chot(dict(t, thua=[], so_thua=0), "2027-01-02"))


@ca("v1268: hai khách cùng trả một số tiền trong ngày, SePay sót một: báo thiếu đúng khoản sót (bản cũ coi cả hai là đã có)")
def _ghep_mot_mot():
	ds, _t = _tt(MB)
	so = [_so("BT1", "2026-12-02", vao=300000, mo_ta="KHACH B CK"), _so("BT3", "2026-12-05", ra=100000)]
	g = P.ghep(ds, so)
	la("ghép theo nội dung, thiếu khách A", (g["cap"], g["thieu"], g["thua"]), ([(1, "BT1"), (2, "BT3")], [0], []))
	g = P.ghep(ds, so + [_so("BT0", "2026-12-02", vao=300000), _so("BTX", "2026-12-04", vao=70000), _so("BTN", "2026-11-30", vao=70000)])
	la("sổ phụ không có, chỉ tính trong kỳ", (g["thieu"], [s["name"] for s in g["thua"]]), ([], ["BTX"]))


@ca("v1268: cùng số giao dịch thì ghép dù khác ngày; chung mã nhưng khác tiền (phí đi kèm) thì KHÔNG nuốt; lệch một ngày cùng tiền nêu riêng, lệch hai ngày thì không")
def _ghep_ma():
	ds, _t = _tt(MB)
	g = P.ghep(ds, [_so("A", "2026-12-04", vao=300000, ref="FT26000000002"), _so("B", "2026-12-02", vao=11000, ref="FT26000000001"),
		_so("C", "2026-12-06", ra=100000), _so("D", "2026-12-04", vao=300000)])
	la("mã, thiếu", (g["cap"], g["thieu"]), ([(1, "A")], [0]))
	la("lệch ngày", g["lech_ngay"], [(2, "C", "2026-12-06")])
	la("dư", sorted(s["name"] for s in g["thua"]), ["B", "D"])


@ca("v1268: dòng trùng trong tệp: cùng mã là một dòng; ngân hàng không ghi mã mà số dư khác nhau là hai lần chuyển thật")
def _trung():
	a = MB[5]
	ds, _l = N.doc_bang([MB[4], a, list(a)])
	la("cùng mã cùng số dư", P.ghep(ds, [])["trung_tep"], [1])
	ds, _l = N.doc_bang([SHB[0], ["01/11/2026", "x", "-", "5,000", "10,000", None, "MID 1"], ["01/11/2026", "x", "-", "5,000", "15,000", None, "MID 1"]])
	la("khác số dư", (P.ghep(ds, [])["trung_tep"], P.ghep(ds, [])["thieu"]), ([], [0, 1]))


@ca("v1268: chỉ cho chốt khi đã qua ngày cuối kỳ và app không còn khoản sổ phụ không có")
def _chot():
	_ds, t = _tt(MB)
	t.update(thua=[], so_thua=0)
	la("còn trong ngày, đã qua ngày", (P.loi_chot(t, "2027-01-01"), "hôm nay" in P.loi_chot(t, "2026-12-31")), ("", True))
	dung("còn khoản dư", "2 khoản" in P.loi_chot(dict(t, thua=[1, 1], so_thua=2), "2027-01-01"))


@ca("v1268: chênh lệch với sổ cái tách ba phần, cộng lại đúng bằng chênh lệch cuối kỳ")
def _lech():
	_ds, t = _tt(MB)
	x = P.lech_so_cai(t, {"dau": -500000, "no": 250000, "co": 130000})
	la("ba phần", x, {"dau": 1500000, "vao": 350000, "ra": -30000, "cuoi": 1880000})
	la("cộng lại", x["dau"] + x["vao"] - x["ra"], x["cuoi"])
	la("không có số dư", P.lech_so_cai({"dau": None}, {}), None)


@ca("v1268: nửa đầu tháng mở sẵn ngày cuối tháng trước, sau đó là hôm nay; lịch 7 giờ 15 có khai")
def _ngay():
	la("ngày", [P.ngay_mac_dinh(x) for x in ("2027-01-02", "2026-03-15", "2026-12-30")], ["2026-12-31", "2026-02-28", "2026-12-30"])
	from vagabond import hooks

	dung("lịch", "vagabond.so_phu.soat_hang_ngay" in hooks.scheduler_events["cron"]["15 7 * * *"])


@ca("v1268: rất nhiều giao dịch cùng ngày cùng tiền vẫn ghép xong nhanh, đúng số khoản thiếu (Codex #1307)")
def _nhom_dong():
	import time

	ds = [{"ngay": "2026-12-02", "tien_vao": 50000, "tien_ra": 0, "so_gd": "FT%012d" % i, "so_du": i, "co_so_du": 1,
		"noi_dung": "KHACH SO %04d CHUYEN TIEN BANH MA DON %04d TAI CUA HANG THU NGHIEM" % (i, i * 7)} for i in range(500)]
	so = [_so("S%04d" % i, "2026-12-02", vao=50000, ref="SP%08d" % i, mo_ta="IBFT " + ds[i]["noi_dung"]) for i in range(500) if i != 300]
	t = time.time()
	g = P.ghep(ds, so)
	dung("500 dòng dưới 5 giây", time.time() - t < 5)
	la("chỉ đúng khoản thiếu", (g["thieu"], len(g["cap"]), g["thua"]), ([300], 499, []))
	dung("ghép đúng cặp", all(n == "S%04d" % i for i, n in g["cap"]))
	cu, P.SO_CAP_CHU = P.SO_CAP_CHU, 100
	try:
		g = P.ghep(ds, so)
	finally:
		P.SO_CAP_CHU = cu
	la("quá trần so chữ: vẫn một-một, đúng số khoản thiếu", (len(g["thieu"]), len({n for _i, n in g["cap"]}), g["thua"]), (1, 499, []))


@ca("v1268: mã nằm trong nội dung SePay vẫn ghép; lệch một ngày ưu tiên đúng nội dung dù hai ngày cùng tranh một dòng")
def _ghep_uu_tien():
	d = lambda n, nd, ma="": {"ngay": n, "tien_vao": 5000, "tien_ra": 0, "so_gd": ma, "noi_dung": nd, "so_du": 0, "co_so_du": 0}
	g = P.ghep([d("2026-12-01", "x", "FT26000000009")], [_so("A", "2026-12-20", vao=5000, mo_ta="CK FT 26000000009 abc"), _so("B", "2026-12-01", vao=5000)])
	la("mã trong nội dung", (g["cap"], [s["name"] for s in g["thua"]]), ([(0, "A")], ["B"]))
	g = P.ghep([d("2026-12-01", "KHACH AN"), d("2026-12-03", "KHACH BINH")], [_so("S", "2026-12-02", vao=5000, mo_ta="IB KHACH BINH")])
	la("đúng dòng của khách Bình", (g["lech_ngay"], g["thieu"]), ([(1, "S", "2026-12-02")], [0]))


@ca("v1268: quá trần so chữ: nội dung y hệt vẫn ghép đúng, không chấm điểm cặp nào; một dòng sổ mang hai mã chỉ ghép một lần")
def _qua_tran():
	d = lambda nd, ma="": {"ngay": "2026-12-01", "tien_vao": 5000, "tien_ra": 0, "so_gd": ma, "noi_dung": nd, "so_du": 0, "co_so_du": 0}
	goi, cu, giong = [], P.SO_CAP_CHU, P._giong
	P.SO_CAP_CHU, P._giong = 0, lambda *x: goi.append(1) or giong(*x)
	m1, m2 = "FT26000000001", "FT26000000002"
	try:
		g = P.ghep([d("KHACH A"), d("KHACH B"), d("KHACH C")], [_so("C", "2026-12-01", vao=5000, mo_ta="khach c"), _so("B", "2026-12-01", vao=5000, mo_ta="KHACH B")])
		la("thiếu đúng khách A", (g["cap"], g["thieu"]), ([(1, "B"), (2, "C")], [0]))
		hai_ma = [_so("S", "2026-12-20", vao=5000, mo_ta="%s va %s" % (m1, m2))]
		for nd in ("%s va %s" % (m1, m2), "khac"):
			g = P.ghep([d(nd, m1), d(nd, m2)], hai_ma)
			la("một dòng sổ một lần", (g["cap"], g["thieu"]), ([(0, "S")], [1]))
		P.ghep([d("x"), d("y")], [_so("1", "2026-12-01", vao=5000, mo_ta="z"), _so("2", "2026-12-01", vao=5000, mo_ta="t")])
	finally:
		P.SO_CAP_CHU, P._giong = cu, giong
	la("không chấm điểm", goi, [])


@ca("v1268: hai ngày lệch cùng tranh dòng sổ thì vẫn ghép đủ, không báo thiếu khoản đã có, dù trong hay quá trần so chữ (Codex #1307)")
def _du_cap():
	def d(ngay, k, nd):
		return {"ngay": ngay, "tien_vao": 5000, "tien_ra": 0, "so_gd": "", "noi_dung": nd, "so_du": k, "co_so_du": 1}
	n = 30
	ds = [d("2026-12-03", i, "KHACH %d MUA" % i) for i in range(n)] + [d("2026-12-01", n + i, "KHACH %d MUA" % (n + i)) for i in range(n)]
	so = [_so("S%d" % i, "2026-12-04" if i < n else "2026-12-02", vao=5000, mo_ta="IBFT KHACH %d MUA" % i) for i in range(2 * n)]
	cu = P.SO_CAP_CHU
	try:
		for tran in (cu, 0):
			P.SO_CAP_CHU = tran
			for x in (ds, list(reversed(ds))):
				g = P.ghep(x, so)
				la("đủ 60 cặp, mỗi dòng sổ một lần", (len(g["lech_ngay"]), len({c[1] for c in g["lech_ngay"]}), g["thieu"], g["thua"]), (2 * n, 2 * n, [], []))
			# Nội dung kéo dòng 03/12 về dòng sổ 02/12 trong khi dòng 01/12 chỉ có dòng đó.
			g = P.ghep([d("2026-12-03", 1, "KHACH AN"), d("2026-12-01", 2, "KHACH BINH")],
				[_so("A", "2026-12-02", vao=5000, mo_ta="KHACH AN"), _so("B", "2026-12-04", vao=5000, mo_ta="XYZ")])
			la("đổi cặp để không báo thiếu", ([c[:2] for c in g["lech_ngay"]], g["thieu"]), ([(0, "B"), (1, "A")], []))
			ten = ["AN", "BINH", "CUC"]
			g = P.ghep([d("2026-12-03", i, "KHACH " + t) for i, t in enumerate(ten)] + [d("2026-12-01", 9 + i, "KHACH X%d" % i) for i in range(3)],
				[_so("A%d" % i, "2026-12-02", vao=5000, mo_ta="KHACH " + t) for i, t in enumerate(ten)] + [_so("B%d" % i, "2026-12-04", vao=5000, mo_ta="XYZ") for i in range(3)])
			la("đổi nhiều cặp liên tiếp", (len({c[1] for c in g["lech_ngay"]}), g["thieu"]), (6, []))
			g = P.ghep([d("2026-12-01", 1, "KHACH AN"), d("2026-12-02", 2, "KHACH BINH")], [_so("A", "2026-12-02", vao=5000, mo_ta="XYZ")])
			la("dòng sổ đã ghép cùng ngày không dùng lại", (g["cap"], g["lech_ngay"], g["thieu"]), ([(1, "A")], [], [0]))
			ba = [("FT26000000001", 1), ("FT26000000002", 2)]
			g = P.ghep([dict(d("2026-12-01", k, "KHACH AN"), so_gd=m) for m, k in ba], [_so("A", "2026-12-20", vao=5000, mo_ta="KHACH AN %s %s" % (ba[0][0], ba[1][0])), _so("B", "2026-12-21", vao=5000, ref=ba[0][0])])
			la("chung mã cũng vậy", (g["cap"], g["thieu"]), ([(0, "B"), (1, "A")], []))
	finally:
		P.SO_CAP_CHU = cu


@ca("v1270 khoản kế toán đã huỷ: nhận cả khoá mang đuôi riêng, một dòng huỷ chỉ che một dòng tệp (Codex #1324)")
def _da_huy():
	def d(so, tien, nd="TRA NCC"):
		return {"ngay": "2026-12-01", "so_gd": so, "tien_vao": 0, "tien_ra": tien, "noi_dung": nd}

	def h(ten, tien, ref="", tid=""):
		return dict(_so(ten, "2026-12-01", ra=tien, ref=ref, tid=tid))
	ds = [d("FT1", 100000), d("FT1", 2200, "PHI")]
	k = [N.khoa_dong(x)[:120] for x in ds]
	la("khoản phí mang đuôi", N.bo_da_huy(ds, k, {0: "co"}, [h("H", 2200, "FT1", k[1] + "-0a1b2c3d")]), {1: "H"})
	la("khác tiền thì không", N.bo_da_huy(ds, k, {}, [h("H", 2300, "FT1", k[1] + "-0a1b2c3d")]), {})
	la("khác mã thì không", N.bo_da_huy(ds, k, {}, [h("H", 2200, "FT9", N.TIEN_TO + "FT9")]), {})
	hai = [d("", 5000, "MID 1"), d("", 5000, "MID 1")]
	k2 = [N.khoa_dong(x)[:120] for x in hai]
	la("không số giao dịch, huỷ một thì che một", N.bo_da_huy(hai, k2, {}, [h("H", 5000, "", k2[0] + "-0a1b2c3d")]), {0: "H"})
	la("dòng còn trong sổ không bị kể là đã huỷ", N.bo_da_huy(hai, k2, {0: "co"}, [h("H", 5000, "", k2[0])]), {1: "H"})
	la("khoá dài hơn không phải đuôi", N.bo_da_huy(hai[:1], k2[:1], {}, [h("H", 5000, "", k2[0] + "-KHAC")]), {})
	# Cùng mã, cùng tiền, khác nội dung: đảo thứ tự trong tệp vẫn che đúng khoản đã huỷ.
	A, B = d("FT1", 2200, "PHI"), d("FT1", 2200, "CHUYEN")
	cu = [dict(h("H", 2200, "FT1", N.TIEN_TO + "FT1"), mo_ta="PHI")]
	for tep in ([A, B], [B, A]):
		kq = N.bo_da_huy(tep, [N.khoa_dong(x)[:120] for x in tep], {}, cu)
		la("che đúng khoản PHI", [tep[i]["noi_dung"] for i in kq], ["PHI"])
	# SePay ghi tham chiếu riêng, mã FT chỉ nằm trong nội dung (QA #1327).
	AB = [d("FT26000000001", 100000, "KHOAN A"), d("FT26000000002", 100000, "KHOAN B")]
	kab, sp = [N.khoa_dong(x)[:120] for x in AB], dict(h("H", 100000, "SEPAY-1", "SEPAY-1"), ngay="2026-12-20", mo_ta="KHOAN A FT26000000001 CK")
	la("mã trong nội dung vẫn nhận ra", N.bo_da_huy(AB, kab, {}, [sp]), {0: "H"})
	la("khác chiều tiền thì không", N.bo_da_huy(AB, kab, {}, [dict(sp, vao=100000, ra=0)]), {})

	def ca_hai(tep, con, bo):
		"""(dòng sổ còn hiệu lực ghép được, dòng báo đã huỷ, dòng sẽ thêm, dòng sổ dư) qua đúng hai phép của ghep_tep."""
		g = P.ghep(tep, con, "2026-11-01", "2026-12-31", N.bo_da_huy(tep, [N.khoa_dong(x)[:120] for x in tep], {}, bo, con))
		return dict(g["cap"]), g["huy"], [i for i in g["thieu"] if i not in g["huy"]], [s["name"] for s in g["thua"]]
	# Codex #1327: A, B cùng ngày, tiền, nội dung. A đã huỷ, B còn trong sổ với tham chiếu riêng của SePay.
	for tep in ([d("FT26000000001", 5000), d("FT26000000002", 5000)], [d("", 5000, "X"), d("", 5000, "Y")]):
		A = tep[0]
		bo, sepay = dict(h("H", 5000, A["so_gd"], N.khoa_dong(A)[:120]), mo_ta=A["noi_dung"]), h("B", 5000, "SEPAY-2")
		la("dòng huỷ không chiếm B", ca_hai(tep, [sepay], [bo]), ({1: "B"}, {0: "H"}, [], []))
		la("đảo thứ tự vẫn vậy", ca_hai(tep[::-1], [sepay], [bo]), ({0: "B"}, {1: "H"}, [], []))
		la("chỉ có một dòng: bản nhập trùng đã huỷ, bản SePay còn là đã có", ca_hai(tep[:1], [sepay], [bo]), ({0: "B"}, {}, [], []))
		la("huỷ rồi ghi lại đúng mã thì là đã có", ca_hai(tep[:1], [dict(bo, name="MOI")], [bo]), ({0: "MOI"}, {}, [], []))
		la("thêm đúng khoản chưa từng có", ca_hai(tep, [], [bo]), ({}, {0: "H"}, [1], []))
	la("dòng lặp trong tệp không thành dòng thêm", P.ghep([d("FT1", 5000)] * 2, [], None, None, {0: "H"})["thieu"], [0])
	x, y = dict(d("", 5000, "MID 1"), ngay="2026-12-02"), d("FT2", 5000, "MID 1")
	la("cùng nội dung thì theo ngày", N.bo_da_huy([dict(y, ngay="2026-12-02"), y], [N.TIEN_TO + "FT2"] * 2, {}, [dict(h("H", 5000, "FT2"), mo_ta="MID 1")]), {1: "H"})
	la("không mã, khác ngày thì khác khoá", N.bo_da_huy([x], [N.khoa_dong(x)[:120]], {}, [h("H", 5000, "", k2[0])]), {})


@ca("v1270 màn Nhập sao kê nói rõ khoản đã huỷ, không báo Sổ đã đủ (hanh_vi/nhap_sao_ke_huy_1270.js)")
def _man_huy():
	tep = os.path.join(os.path.dirname(os.path.abspath(__file__)), "hanh_vi", "nhap_sao_ke_huy_1270.js")
	r = subprocess.run(["node", tep], capture_output=True, text=True, timeout=60)
	dung("màn: %s" % (r.stdout + r.stderr)[-900:], r.returncode == 0)


@ca("v1328: tài khoản nhập sao kê lấy đúng danh sách của màn Tiền hiện có, bỏ két tiền mặt; tài khoản nhà cung cấp không lọt")
def _tk_cua_tiem():
	from unittest.mock import patch

	from vagabond import tai_chinh as TC

	tk = [{"name": "CTY", "account": "11211 - x", "bank": "MB", "bank_account_no": "100001", "is_company_account": 1},
		{"name": "NCC", "account": "", "bank": "AB", "bank_account_no": "100002", "is_company_account": 0},
		{"name": "TU", "account": "1412 - x", "bank": "ACB", "bank_account_no": "100003", "is_company_account": 0}]
	nguon = TC.nguon_ngan_hang({"100003": "TU"}, tk, {}) + [{"loai": "Tiền mặt", "bank_account": ""}]
	with patch.object(TC, "_cac_nguon", lambda *a: nguon):
		la("chính trước, tạm ứng sau", P.tk_cua_tiem(), ["CTY", "TU"])


@ca("v1328 màn Nhập sao kê không chọn sẵn tài khoản, chưa chọn vẫn thả được tệp (hanh_vi/nhap_sao_ke_tk_1328.js)")
def _man_tk():
	tep = os.path.join(os.path.dirname(os.path.abspath(__file__)), "hanh_vi", "nhap_sao_ke_tk_1328.js")
	r = subprocess.run(["node", tep], capture_output=True, text=True, timeout=60)
	dung("màn: %s" % (r.stdout + r.stderr)[-900:], r.returncode == 0)
