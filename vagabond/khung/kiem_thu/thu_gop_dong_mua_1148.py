"""v1148: hai phiếu xin cùng món, cùng kho lên một dòng đơn mua (Thu mua xin 28/12/2026).

Phép gộp, phép chia về từng phiếu, và hàng rào số duyệt của dòng gộp. Dữ liệu trong ca là giả.
Số đã đặt, đã nhận trên ERPNext thật: kiem_that/thu_gop_dong_mua_1148.py.
"""
import json
import unittest.mock as um

from vagabond import don_mua_cho as dc, gom_mua as gm, gop_dong_mua as gd
from vagabond.khung.kiem_thu.nen import ca, dung, la
from vagabond.khung.kiem_thu.thu_ten_hang_ncc_991 import _Dong, _Po


def _d(ten, phieu, sl, **k):
	return dict({"item_code": "SUA", "uom": "Hộp", "conversion_factor": 1000, "warehouse": "K1", "rate": 30000, "qty": sl,
		"schedule_date": "2026-12-30", "material_request": phieu, "material_request_item": ten}, **k)


@ca("v1148 48 hộp của hai phiếu cùng kho thành một dòng 96; khác kho, giá, đơn vị hay hãng thì vẫn tách")
def _gop():
	r = gd.gop([_d("a", "P1", 48), _d("b", "P2", 48, schedule_date="2026-12-29")])
	la("một dòng 96, bỏ nối của lõi, ngày cần sớm nhất", [(x["qty"], x["material_request_item"], x["material_request"], x["schedule_date"]) for x in r],
		[(96, None, None, "2026-12-29")])
	la("phần từng phiếu theo đơn vị kho", gd.doc_o(r[0][gd.O_GOP]), [("a", "P1", 48000.0), ("b", "P2", 48000.0)])
	for o, v in (("warehouse", "K2"), ("rate", 31000), ("uom", "Thùng"), ("conversion_factor", 500), (gd.O_HANG, "Hãng X"), ("item_code", "KEM")):
		r = gd.gop([_d("a", "P1", 48), _d("b", "P2", 48, **{o: v})])
		la("khác %s thì hai dòng, còn nối thẳng" % o, [(x["qty"], x["material_request_item"], x.get(gd.O_GOP)) for x in r], [(48, "a", None), (48, "b", None)])
	la("thứ tự dòng giữ nguyên", [x["item_code"] for x in gd.gop([_d("a", "P1", 1), _d("c", "P1", 1, item_code="BO"), _d("b", "P2", 1)])], ["SUA", "BO"])


@ca("v1148 chia về từng phiếu: mua đủ, mua thiếu, giao dư, ô hỏng; phần trăm phiếu không tính quá số cần")
def _rai():
	p = [("a", "P1", 48.0), ("b", "P2", 48.0)]
	for tong, mong in ((96, (48, 48)), (60, (48, 12)), (30, (30, 0)), (100, (48, 52)), (0, (0, 0))):
		la("tổng %s" % tong, tuple(gd.rai(p, tong).values()), mong)
	la("ô trống, ô hỏng", [gd.doc_o(x) for x in (None, "", "{", "[[1]]", "5")], [[]] * 5)
	la("phần trăm", [gd.phan_tram(x) for x in ([(48, 48), (0, 48)], [(100, 48), (0, 48)], [(48, 48)], [])], [50.0, 50.0, 100.0, 0.0])


def _soat(qty, duyet, cu_the=None, mon="SUA"):
	xin = [_Dong(name=t, item_code="SUA", sl_duyet=s, nguoi_duyet_dong=n, conversion_factor=1000) for t, s, n in duyet]
	po = _Po(docstatus=0, items=[_Dong(item_code=mon, item_name="Sữa", qty=qty, conversion_factor=1000,
		vgb_gop_phieu=json.dumps([["a", "P1", 48000], ["b", "P2", 48000]]))])
	r = po["items"][0]
	object.__setattr__(r, "set", lambda k, v: setattr(r, k, v))
	with um.patch.object(gd.frappe, "get_all", lambda *a, **k: xin), um.patch.object(gd.frappe, "msgprint", lambda *a, **k: None, create=True):
		try:
			gd.theo_so_duyet(po)
		except Exception as e:
			return str(e)
	return r.qty, bool(r.vgb_gop_phieu)


@ca("v1148 dòng gộp vẫn chịu số Thu mua duyệt: vượt thì hạ, chưa duyệt hay phiếu xin mất dòng thì chặn, đổi món thì bỏ phần gộp")
def _duyet():
	du = [("a", 48, "u"), ("b", 48, "u")]
	la("đúng số", _soat(96, du), (96, True))
	la("đặt ít hơn để nguyên", _soat(50, du), (50, True))
	la("vượt thì hạ về 96", _soat(120, du), (96, True))
	la("một phiếu bị từ chối thì chỉ còn phần phiếu kia", _soat(96, [("a", 48, "u"), ("b", 0, "u")]), (48, True))
	dung("chưa duyệt", "chưa được thu mua duyệt" in _soat(96, [("a", 48, "u"), ("b", 0, "")]))
	dung("dòng phiếu xin không còn", "chưa được thu mua duyệt" in _soat(96, du[:1]))
	la("đổi sang món khác", _soat(500, du, mon="KEM"), (500, False))


@ca("v1148 Gom trừ phần đã nằm trong đơn gộp, không bắt mua lần nữa; tin trễ hẹn vẫn tới đủ hai bộ phận")
def _con_lai():
	dong = [dict(ten=t, ma="SUA", qty=48, ordered_qty=0, cf=1000, uom="Hộp", dvt="ML", sl_duyet=48, nguoi_duyet="u") for t in ("a", "b")]
	don = [_Dong(parent="PO", name="x", o=json.dumps([["a", "P1", 48000], ["b", "P2", 48000]]), stock_qty=60000, nhan=0)]
	with um.patch.object(gm.frappe, "db", um.MagicMock(sql=lambda *a, **k: [])), um.patch.object(gd, "_dong_gop", lambda ma, da=False: don):
		la("đơn gộp mới 60: phiếu sau còn 36", [(r["ten"], r["xin"]) for r in gm._gan_con_lai(dong)], [("b", 36000.0)])
	with um.patch.object(gd, "phieu_cua_don", lambda d: [("PO", "SUA", "P1"), ("PO", "SUA", "P2")]), \
			um.patch.object(dc.frappe, "get_all", lambda *a, **k: [("P1", "Pastry"), ("P2", "Baker")]), um.patch.object(dc.frappe, "db", um.MagicMock(sql=lambda *a, **k: [])):
		la("hai bộ phận", dc._bo_phan_xin(["PO"]), {("PO", "SUA"): ["Pastry", "Baker"]})
