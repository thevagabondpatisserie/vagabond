"""v1148: hai phiếu xin cùng món, cùng kho lên một dòng đơn mua (Thu mua xin 28/12/2026).

Phép gộp, phép chia về từng phiếu, và hàng rào số duyệt của dòng gộp. Dữ liệu trong ca là giả.
Số đã đặt, đã nhận trên ERPNext thật: kiem_that/thu_gop_dong_mua_1148.py.
"""
import json
import os
import subprocess
import unittest.mock as um

from vagabond import don_mua_cho as dc, gom_mua as gm, gop_dong_mua as gd
from vagabond.khung.kiem_thu.nen import ca, dung, la
from vagabond.khung.kiem_thu.thu_mua_hddt_227 import To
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


def _xin(ten, phieu, tao, **k):
	return dict({"ten": ten, "phieu": phieu, "ma": "TAO", "kho": "K1", "tao": tao, "xin": 5, "cf": 1, "may": 0, "nguoi_duyet": "", "len_don": 0}, **k)


@ca("v1148 món xin hai lần: hai phiếu cùng món cùng kho mới tính; phiếu máy soạn, khác kho, hai dòng một phiếu thì không")
def _trung():
	t = lambda *ds: {m: [[d["ten"] for d in n] for n in v] for m, v in gm.xin_trung(ds).items()}
	la("phiếu lập trước đứng trước", t(_xin("b", "P2", "2026-12-27"), _xin("a", "P1", "2026-12-14")), {"TAO": [["a", "b"]]})
	la("khác kho", t(_xin("a", "P1", "1"), _xin("b", "P2", "2", kho="K2")), {})
	la("phiếu hệ thống soạn", t(_xin("a", "P1", "1"), _xin("b", "P2", "2", may=1)), {})
	la("một phiếu ghi hai dòng", t(_xin("a", "P1", "1"), _xin("b", "P1", "1")), {})
	m = gm.gom([_xin("a", "P1", "2026-12-14 08:00:00", nguoi="Người Một"), _xin("b", "P2", "2026-12-27 09:30:00")], {})[0]["mon"][0]
	la("màn nhận đủ, số mua không bớt", (m["trung"], m["mua"], m["phieu"][0]["nguoi"], m["phieu"][0]["tao"]), ([["a", "b"]], 10, "Người Một", "2026-12-14 08:00"))


def _lay(dong, cho=None, giu=None):
	ghi = []
	r = _Dong(name="b", ordered_qty=0, nguoi_duyet_dong="", duyet_luc=None)
	mr = To(docstatus=1, status="Pending", items=[r])
	for k, v in (giu or {}).items():
		setattr(r if k in ("ordered_qty", "nguoi_duyet_dong") else mr, k, v)
	with um.patch.object(gm, "_kiem_quyen", lambda: None), um.patch.object(gm, "dong_cho_gom", lambda ma=None: dong), \
			um.patch.object(gm.frappe, "get_doc", lambda *a, **k: mr), um.patch.object(gm.frappe, "db", um.MagicMock()), \
			um.patch.object(gm, "_ghi_duyet", lambda *a: ghi.append(a)):
		try:
			gm.lay_phieu_moi("TAO", json.dumps(cho or {d["ten"]: 5 for d in dong}))
		except Exception as e:
			return str(e), ghi
	return ghi[0][0], ghi[0][3]


@ca("v1148 Lấy phiếu mới nhất: chỉ từ chối phiếu cũ, ghi lý do có số phiếu mới; phiếu mới vừa bị xử lý hay danh sách đổi thì không ghi gì")
def _lay_moi():
	hai = [_xin("b", "P2", "2026-12-27"), _xin("a", "P1", "2026-12-14")]
	la("bỏ phiếu cũ", _lay(hai), ({"P1": {"a": 0}}, "Trùng với phiếu P2 xin sau"))
	la("ba phiếu bỏ hai", _lay(hai + [_xin("c", "P0", "2026-12-01")])[0], {"P1": {"a": 0}, "P0": {"c": 0}})
	for ten, giu in (("huỷ", {"docstatus": 2}), ("dừng", {"status": "Stopped"}), ("đã mua", {"ordered_qty": 5}), ("người khác duyệt", {"nguoi_duyet_dong": "x"})):
		loi, ghi = _lay(hai, giu=giu)
		dung("phiếu mới vừa %s: %s" % (ten, loi), "vừa có người xử lý" in loi and not ghi)
	loi, ghi = _lay(hai[:1], {"a": 5, "b": 5})
	dung("phiếu cũ vừa có người khác mua", "Tải lại màn" in loi and not ghi)
	loi, ghi = _lay(hai + [_xin("d", "P9", "3", kho="K2")])
	dung("lẫn dòng của kho khác thì không đoán", "vừa đổi" in loi and not ghi)


@ca("v1148 lúc xin: máy chủ trả phiếu đang chờ mua theo đơn vị người xin gõ, bỏ phiếu hệ thống; đọc hỏng thì màn vẫn chạy")
def _luc_xin():
	with um.patch.object(gm, "dong_cho_gom", lambda ma=None: [_xin("a", "P1", "2026-12-14 08:00", xin=48000, cf=1000, uom="Hộp", nguoi="Người Một", bo_phan="Bếp giả"), _xin("m", "P3", "1", may=1)]):
		la("48 hộp", dc.dang_cho_mua(["TAO"]), {"TAO": [{"phieu": "P1", "kho": "K1", "bo_phan": "Bếp giả", "nguoi": "Người Một", "sl": 48.0, "dvt": "Hộp", "tao": "2026-12-14"}]})
	with um.patch.object(gm, "dong_cho_gom", um.Mock(side_effect=RuntimeError("hỏng"))), um.patch.object(dc.frappe, "log_error", lambda *a, **k: None, create=True), \
			um.patch.object(dc.frappe, "get_traceback", lambda: "", create=True):
		la("hỏng thì rỗng", dc.dang_cho_mua(["TAO"]), {})


@ca("v1148 bấm nút thật trên màn: Cần cả hai, Lấy phiếu mới nhất, chốt vẫn đủ số; màn xin nhắc đúng kho")
def _hanh_vi():
	r = subprocess.run(["node", os.path.join(os.path.dirname(__file__), "gia_lap_trang.js"), "--xin-trung"], capture_output=True, text=True, timeout=60)
	la("hành vi (%s)" % r.stderr[-400:], r.returncode, 0)
	dung("chạy tới cuối", "xin_trung_1148: đạt" in r.stdout)
