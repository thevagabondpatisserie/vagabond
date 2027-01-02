"""v1021 xin mua chỉ hiện mã chung, Thu mua và Kho thấy hãng được mua.

Anh Việt 24/12/2026. Mọi tên, số trong ca là giả. Chỗ dễ sai: hoá đơn còn mang mã theo hãng mà
phiếu nhập mang mã chung thì không nối được; 1 Hộp 500 ml bị hiểu thành 1 Hộp 1.000 ml; nhắc
hãng mà lại thành chặn mua.
"""

import os
import subprocess
import unittest.mock as um

from vagabond import chon_phieu_nhap as cp
from vagabond import doi_chieu_mua as dc
from vagabond import hang_duoc_mua as hm
from vagabond import ten_hang_ncc as th
from vagabond.khung.kiem_thu.nen import ca, dung, la
from vagabond.khung.kiem_thu.thu_ten_hang_ncc_991 import X, Y, _Po, _hd, _noi, _pn

GOC = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
NHOM = {"HX": "KEM", "HY": "KEM"}


@ca("v1021 hãng được mua: so không dấu, trọn chữ, ngoặc là tên gọi khác, viết liền vẫn nhận; chưa khai hãng thì không nhắc")
def _da_chot():
	for ten, hang, ra in (("Kem sữa HÃNG ẢO 1L", "Hãng Ảo; Hãng Bịa", True), ("Kem sua hang bia", "Hãng Ảo; Hãng Bịa", True),
		("Kem sữa Hãng Khác 1L", "Hãng Ảo; Hãng Bịa", False), ("Sữa đặc nhãn đỏ Biabia", "Cụ Bịa (Biabia)", True),
		("Bột tảo MICROBIA", "Micro Bia", True), ("Kem Biabiaxa", "Bia", False), ("Kem ZQ", "ZQ", True), ("Kem ZQX", "ZQ", False),
		("Kem sữa 1L", "", None), ("Kem sữa 1L", " ; ", None)):
		la("%s / %s" % (ten, hang), hm.da_chot(ten, hang), ra)


@ca("v1021 ô Đã gom vào mã: không trỏ vòng, không trỏ mã đang ngừng, không trỏ hai tầng, không ngừng mã chung còn mã con")
def _loi_gom():
	tot = {"name": "KEM", "disabled": 0, "vgb_ma_chung": None}
	la("đúng", hm.loi_gom("HX", tot, 0, []), "")
	la("mã theo hãng ngừng được", hm.loi_gom("HX", tot, 1, []), "")
	la("mã thường ngừng được", hm.loi_gom("M", "", 1, []), "")
	for ten, a in (("chính nó", ("KEM", tot, 0, [])), ("ngừng", ("HX", dict(tot, disabled=1), 0, [])), ("hai tầng", ("HX", dict(tot, vgb_ma_chung="M"), 0, [])),
		("có mã con", ("M", tot, 0, ["HX"])), ("không có", ("HX", None, 0, [])), ("ngừng mã chung", ("KEM", "", 1, ["HX"]))):
		dung(ten, hm.loi_gom(*a) != "")


@ca("v1021 mã chung có tên hàng, giá của các mã theo hãng; đơn vị khác cỡ thì không mang theo; mã cũ vẫn tra được")
def _gop():
	don_vi = {"KEM": {"ML": 1, "Hộp": 1000}, "HX": {"ML": 1, "Hộp": 1000}, "HY": {"ML": 1, "Hộp": 500}}
	kho = {m: "ML" for m in don_vi}
	ax, hd = th.gop_ma_con([{"ma": "HX", "ten": X, "ncc": ["A"], "dvt": "Hộp"}, {"ma": "HY", "ten": Y, "ncc": ["B"], "dvt": "Hộp"}],
		[{"ma": "KEM", "ten": "Z", "ncc": "A", "dvt": "Hộp", "cf": 1000, "gia": 1, "ngay": "2026-12-01", "dvt_kho": "ML"},
			{"ma": "HX", "ten": X, "ncc": "A", "dvt": "Hộp", "cf": 1000, "gia": 100000, "ngay": "2026-12-20", "dvt_kho": "ML"},
			{"ma": "HY", "ten": Y, "ncc": "B", "dvt": "Hộp", "cf": 500, "gia": 60000, "ngay": "2026-12-10", "dvt_kho": "ML"}], NHOM, don_vi, kho)
	lc = th.gom_lua_chon(ax, hd, don_vi, kho)
	la("mã chung đủ ba tên, mới nhất trước", [(o["ten"], o["dvt"], o["he_so"], o["gia"]) for o in lc["KEM"]],
		[(X, "Hộp", 1000, 100.0), (Y, "", 0.0, 120.0), ("Z", "Hộp", 1000, 0.001)])
	la("mã cũ còn tên của nó", [o["ten"] for o in lc["HY"]], [Y])
	la("mã chung chưa có giá mua: lấy giá của tên hàng", th.gia_mot_don_vi_kho(lc["KEM"][0], lc["KEM"][:1], 0), 100.0)


def _ma(d, ma, **o):
	for k, v in dict(o, item_code=ma).items():
		d.set(k, v)
	return d


def _noi_nhom(hd, pn, doi_kho=0):
	with um.patch.object(hm, "ma_chung_cua", lambda m: {k: v for k, v in NHOM.items() if k in m}), \
			um.patch.object(hm.frappe.db, "get_value", lambda *a, **k: doi_kho, create=True):
		return _noi(hd, pn)


def _phieu_ma(pn, *cac_ma):
	for r, ma in zip(pn["P0"], cac_ma):
		r["item_code"] = ma
	return pn


@ca("v1021 nối hoá đơn: hoá đơn mã theo hãng, phiếu nhập mã chung (và ngược lại) vẫn nối đúng dòng, giữ số, giá, tên trên hoá đơn")
def _noi_nhom_ma():
	hd = [_ma(_hd(Y, 5, 120000), "HY"), _ma(_hd(X, 5, 100000), "HX")]
	noi, ra, t = _noi_nhom(hd, _pn((X, 5, 100000), (Y, 5, 120000)))
	la("hai hãng về một mã chung", (noi, ra["loi"], [(d.item_code, d.qty, d.rate, d.ten_hang_ncc) for d in t.items]),
		(["R1", "R0"], [], [("KEM", 5, 120000, Y), ("KEM", 5, 100000, X)]))
	noi, ra, t = _noi_nhom([_hd(X, 5, 100000)], _phieu_ma(_pn((X, 5, 100000)), "HX"))
	la("phiếu cũ mã theo hãng, hoá đơn mã chung", (noi, ra["loi"], t.items[0].item_code), (["R0"], [], "HX"))
	noi, ra, t = _noi_nhom([_hd("Tên lạ", 5, 119000)], _phieu_ma(_pn(("", 5, 100000), ("", 5, 120000)), "HX", "HY"))
	pn = _phieu_ma(_pn((X, 5, 100000), (Y, 5, 120000)), "HX", "HY")["P0"]
	la("tên hàng đúng thì thắng giá gần", [r["name"] for _d, r in hm.ghep_ma_phieu([_hd(X, 5, 120000)], pn, NHOM)], ["R0"])
	la("hai mã cùng nhóm, tên lạ: giá gần nhất", (noi, t.items[0].item_code), (["R1"], "HY"))


@ca("v1021 nối hoá đơn CỔNG CHẶN: mã đúng sẵn, mã ngoài nhóm, dòng đã nối, đơn vị kho khác mà không quy đổi được thì KHÔNG đổi mã")
def _khong_doi():
	noi, ra, t = _noi_nhom([_ma(_hd(X, 5, 100000), "HX")], _phieu_ma(_pn(("", 5, 90000), (X, 5, 100000)), "HX", "KEM"))
	la("phiếu có đúng mã đó", (noi, t.items[0].item_code), (["R0"], "HX"))
	la("đúng mã thì không xét mã khác cùng nhóm", hm.ghep_ma_phieu([_ma(_hd(X, 5, 100000), "HX")],
		_phieu_ma(_pn(("", 5, 90000), (X, 5, 100000)), "HX", "KEM")["P0"], NHOM), [])
	noi, ra, t = _noi_nhom([_ma(_hd(X, 5, 100000), "KHAC")], _pn((X, 5, 100000)))
	la("ngoài nhóm", (noi, t.items[0].item_code, len(ra["loi"])), ([""], "KHAC", 1))
	d = _ma(_hd(X, 5, 100000), "HX", purchase_receipt="P9", pr_detail="R9")
	la("đã nối", hm.ghep_ma_phieu([d], _pn((X, 5, 100000))["P0"], NHOM), [])
	d = _ma(_hd(X, 5, 100000), "HX", stock_uom="Gram")
	noi, ra, t = _noi_nhom([d], _pn((X, 5, 100000)))
	la("kho Gram so kho ML, mã đích chưa khai Hộp", (noi, t.items[0].item_code), ([""], "HX"))
	d = _ma(_hd(X, 5, 100000), "HX", stock_uom="Gram")
	noi, ra, t = _noi_nhom([d], _pn((X, 5, 100000)), 1000)
	la("mã đích có khai Hộp: đổi", (noi, t.items[0].item_code, t.items[0].stock_uom), (["R0"], "KEM", "ML"))


@ca("v1021 nối hoá đơn (Codex PR 993): mã đã hết lượng thì không chọn, dòng sau chỉ thấy phần dòng trước để lại")
def _het_luong():
	def _chon(hd, *pn):
		ds = [{"name": n, "item_code": m, "vgb_hang_mua": t, "rate": g, "conversion_factor": 1000, "con": c} for n, m, t, g, c in pn]
		return [r["name"] for _d, r in hm.ghep_ma_phieu(hd, ds, NHOM)]
	hx, hy = ("R0", "HX", X, 100000), ("R1", "HY", Y, 120000)
	la("giá gần HX nhưng HX hết", _chon([_hd("", 5, 100000)], hx + (0,), hy + (5000,)), ["R1"])
	la("tên HX mà HX hết", _chon([_hd(X, 5, 100000)], hx + (0,), hy + (5000,)), ["R1"])
	la("tên HX, HX còn thiếu một ít: vẫn HX để người dùng thấy lệch", _chon([_hd(X, 5, 100000)], hx + (4000,), hy + (9000,)), ["R0"])
	la("không rõ tên: mã đủ lượng trước giá", _chon([_hd("", 5, 100000)], hx + (4000,), hy + (9000,)), ["R1"])
	la("hai dòng không giành một mã", _chon([_hd("", 5, 100000), _hd("", 5, 100000)], hx + (5000,), hy + (5000,)), ["R0", "R1"])
	la("dòng đúng mã sẵn đã lấy phần của nó", _chon([_ma(_hd("", 5, 100000), "HX"), _hd("", 5, 100000)], hx + (5000,), hy + (5000,)), ["R1"])
	hd, pn = [_hd("", 5, 100000)], _phieu_ma(_pn(("", 5, 100000), ("", 5, 120000)), "HX", "HY")
	with um.patch.object(dc, "_da_dung_o_hoa_don_khac", _tru(dc._da_dung_o_hoa_don_khac, "HX")):
		noi, ra, t = _noi_nhom(hd, pn)
	la("chạy qua đúng đường nối", (noi, ra["loi"], t.items[0].item_code), (["R1"], [], "HY"))


class _DongDoc(dict):
	"""Như frappe._dict: hỏi thuộc tính không có thì trả None, không báo lỗi."""

	__getattr__ = dict.get


@ca("v1021 màn so sánh: dòng đọc từ cơ sở dữ liệu (frappe._dict, không có hàm set) vẫn đổi mã được")
def _dong_doc():
	d = _DongDoc(item_code="HX", qty=5, rate=100000, conversion_factor=1000, stock_uom="ML", ten_hang_ncc=X)
	with um.patch.object(hm, "ma_chung_cua", lambda m: {k: v for k, v in NHOM.items() if k in m}):
		n = hm.doi_ma_theo_phieu([d], [_DongDoc(name="R0", item_code="KEM", item_name="Kem", stock_uom="ML", qty=5, conversion_factor=1000)])
	la("đổi", (n, d["item_code"], d["item_name"], d["ten_hang_ncc"]), (1, "KEM", "Kem", X))


def _tru(goc, ma):
	def chay(kho, ten):
		kho = goc(kho, ten)
		for r in kho.values():
			if r["item_code"] == ma:
				r["con_ngoai"] = 0
		return kho
	return chay


@ca("v1021 phiếu xin mua lưu với mã theo hãng: máy chủ đổi về mã chung mà lượng thật giữ nguyên; khác đơn vị kho thì để yên")
def _ve_chung():
	nhom = {"HX": "KEM", "HY": "KEM", "HG": "KEM"}
	kho = {"KEM": "ML", "HX": "ML", "HY": "ML", "HG": "Gram"}
	hs = {("KEM", "Hộp"): 1000, ("HX", "Hộp"): 1000, ("HY", "Hộp"): 500, ("HG", "Hộp"): 1000}
	d = lambda ma, sl, dvt, cf=None: {"item_code": ma, "qty": sl, "uom": dvt, "conversion_factor": cf}
	ra = hm.doi_dong_xin([d("HX", 3, "Hộp", 1000), d("HY", 3, "Hộp"), d("HG", 3, "Hộp"), d("KEM", 1, "Hộp"), d("HY", 700, "ML"), d("HX", 1, "Lạ")], nhom, kho, hs)
	la("đổi", [(i, x["item_code"], x.get("qty"), x.get("uom"), x["conversion_factor"]) for i, x in ra],
		[(0, "KEM", None, None, 1000), (1, "KEM", 1500, "ML", 1.0), (4, "KEM", None, None, 1.0)])


@ca("v1021 phiếu gợi ý ở màn Đối chiếu: mã theo hãng và mã chung là một mặt hàng")
def _goi_y():
	with um.patch.object(hm, "ma_chung_cua", lambda m: {k: v for k, v in NHOM.items() if k in m}), \
			um.patch.object(cp, "dong_qua_kho", lambda d: d), \
			um.patch.object(cp, "phieu_con_hang", lambda *a: {"NCC": [
				{"name": n, "dong": [{"item_code": m, "con_ngoai": 1, "hs": 1, "rate": 10}]} for n, m in (("P1", "KEM"), ("P2", "BOT"))]}):
		ra, chon = dc._goi_y({"supplier": "NCC"}, [{"item_code": "HX", "qty": 1}])
	la("máy chọn đúng phiếu cùng mặt hàng", (chon["phieu"], chon["kieu"]), (["P1"], "khop"))
	la("chỉ phiếu cùng mặt hàng", [(p["name"], p["so_mon_trung"]) for p in ra], [("P1", 1)])


@ca("v1021 đơn mua hãng ngoài danh sách: nhắc đúng món, KHÔNG chặn; đọc hỏng cũng không chặn")
def _nhac():
	po = _Po(items=[_Po(item_code="KEM", item_name="Kem", vgb_hang_mua=X), _Po(item_code="KEM", item_name="Kem", vgb_hang_mua=Y),
		_Po(item_code="KEM", item_name="Kem", vgb_hang_mua="")])
	tin = []
	with um.patch.object(hm, "doc", lambda m: {"KEM": {"thuong_hieu": "Hãng X", "quy_cach": ""}}), \
			um.patch.object(hm.frappe, "msgprint", lambda c, **k: tin.append(c), create=True), \
			um.patch.object(hm.frappe.utils, "escape_html", lambda s: s, create=True):
		hm.nhac_don_mua(po)
		dung("nhắc hãng Y, không nhắc hãng X", len(tin) == 1 and Y in tin[0] and X not in tin[0])
	with um.patch.object(hm, "doc", um.Mock(side_effect=RuntimeError("x"))), um.patch.object(hm.frappe, "log_error", lambda *a, **k: None):
		hm.nhac_don_mua(po)
		la("màn đơn mua vẫn mở", hm.gan([{"ma": "KEM"}]), [{"ma": "KEM"}])


@ca("v1021 chạy thật trong node: xin mua từ mẫu cũ, bản nháp, mã vạch đều về mã chung, không sai số lượng")
def _node():
	for tep in ("xin_ma_chung_1017.js", "mo_lai_nhap_xin_mua_1017.js"):
		r = subprocess.run(["node", os.path.join(GOC, "khung", "kiem_thu", "hanh_vi", tep)], capture_output=True, text=True, timeout=60)
		la(tep, (r.returncode, (r.stderr or "")[-300:]), (0, ""))
