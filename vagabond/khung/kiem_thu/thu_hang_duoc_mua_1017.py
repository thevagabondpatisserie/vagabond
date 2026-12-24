"""v1017 xin mua chỉ hiện mã chung, Thu mua và Kho thấy hãng được mua.

Anh Việt 24/12/2026. Mọi tên, số trong ca là giả. Chỗ dễ sai: hoá đơn còn mang mã theo hãng mà
phiếu nhập mang mã chung thì không nối được; 1 Hộp 500 ml bị hiểu thành 1 Hộp 1.000 ml; nhắc
hãng mà lại thành chặn mua.
"""

import os
import subprocess
import unittest.mock as um

from vagabond import doi_chieu_mua as dc
from vagabond import hang_duoc_mua as hm
from vagabond import ten_hang_ncc as th
from vagabond.khung.kiem_thu.nen import ca, dung, la
from vagabond.khung.kiem_thu.thu_ten_hang_ncc_991 import X, Y, _Po, _hd, _noi, _pn

GOC = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
NHOM = {"HX": "KEM", "HY": "KEM"}


@ca("v1017 hãng được mua: so không dấu, trọn chữ, ngoặc là tên gọi khác, viết liền vẫn nhận; chưa khai hãng thì không nhắc")
def _da_chot():
	for ten, hang, ra in (("Kem sữa HÃNG ẢO 1L", "Hãng Ảo; Hãng Bịa", True), ("Kem sua hang bia", "Hãng Ảo; Hãng Bịa", True),
		("Kem sữa Hãng Khác 1L", "Hãng Ảo; Hãng Bịa", False), ("Sữa đặc nhãn đỏ Biabia", "Cụ Bịa (Biabia)", True),
		("Bột tảo MICROBIA", "Micro Bia", True), ("Kem Biabiaxa", "Bia", False), ("Kem ZQ", "ZQ", True), ("Kem ZQX", "ZQ", False),
		("Kem sữa 1L", "", None), ("Kem sữa 1L", " ; ", None)):
		la("%s / %s" % (ten, hang), hm.da_chot(ten, hang), ra)


@ca("v1017 ô Đã gom vào mã: không trỏ vòng, không trỏ mã đang ngừng, không trỏ hai tầng, không ngừng mã chung còn mã con")
def _loi_gom():
	tot = {"name": "KEM", "disabled": 0, "vgb_ma_chung": None}
	la("đúng", hm.loi_gom("HX", tot, 0, []), "")
	la("mã theo hãng ngừng được", hm.loi_gom("HX", tot, 1, []), "")
	la("mã thường ngừng được", hm.loi_gom("M", "", 1, []), "")
	for ten, a in (("chính nó", ("KEM", tot, 0, [])), ("ngừng", ("HX", dict(tot, disabled=1), 0, [])), ("hai tầng", ("HX", dict(tot, vgb_ma_chung="M"), 0, [])),
		("có mã con", ("M", tot, 0, ["HX"])), ("không có", ("HX", None, 0, [])), ("ngừng mã chung", ("KEM", "", 1, ["HX"]))):
		dung(ten, hm.loi_gom(*a) != "")


@ca("v1017 mã chung có tên hàng, giá của các mã theo hãng; đơn vị khác cỡ thì không mang theo; mã cũ vẫn tra được")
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


@ca("v1017 nối hoá đơn: hoá đơn mã theo hãng, phiếu nhập mã chung (và ngược lại) vẫn nối đúng dòng, giữ số, giá, tên trên hoá đơn")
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


@ca("v1017 nối hoá đơn CỔNG CHẶN: mã đúng sẵn, mã ngoài nhóm, dòng đã nối, đơn vị kho khác mà không quy đổi được thì KHÔNG đổi mã")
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


@ca("v1017 phiếu gợi ý ở màn Đối chiếu: mã theo hãng và mã chung là một mặt hàng")
def _goi_y():
	with um.patch.object(hm, "ma_chung_cua", lambda m: {k: v for k, v in NHOM.items() if k in m}), \
			um.patch.object(dc, "_pnk_con_lai", lambda *a: [{"name": "P1"}, {"name": "P2"}]), \
			um.patch.object(dc, "_dong_pnk", lambda p: [{"item_code": "KEM"}] if p == "P1" else [{"item_code": "BOT"}]):
		ra = dc._goi_y({}, [{"item_code": "HX", "qty": 1}])
	la("chỉ phiếu cùng mặt hàng", [(p["name"], p["so_mon_trung"]) for p in ra], [("P1", 1)])


@ca("v1017 đơn mua hãng ngoài danh sách: nhắc đúng món, KHÔNG chặn; đọc hỏng cũng không chặn")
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


@ca("v1017 chạy thật trong node: xin mua từ mẫu cũ, bản nháp, mã vạch đều về mã chung, không sai số lượng")
def _node():
	r = subprocess.run(["node", os.path.join(GOC, "khung", "kiem_thu", "hanh_vi", "xin_ma_chung_1017.js")], capture_output=True, text=True, timeout=60)
	la("chạy xanh", (r.returncode, (r.stderr or "")[-300:]), (0, ""))
