"""v1420 (anh Việt chọn 02/01/2027 "Máy lo giấy tờ, Kho đếm một lần"): phiếu nhập nháp nào hàng đã về, phiếu nào còn chờ.

Phép thuần của hang_ve.py và màn Nhập kho thật (hanh_vi/may_lo_nhap_kho_1385.js). Ghi sổ thật ở khung/kiem_that cùng tên."""

import json
import os
import subprocess
from unittest.mock import patch

import frappe
import frappe.utils

from vagabond.khung.kiem_thu.nen import ca, dung, la

if not hasattr(frappe.utils, "get_url"):
	frappe.utils.get_url = lambda *a, **k: "https://vagabond.test" + (a[0] if a else "")

NAY = "2027-01-02"


def _p(ten, sl=10, **k):
	return dict({"ten": ten, "hen": "2027-01-01", "dat": "2026-12-20", "chua_ve": None, "dong": [{"dong": ten + "-1", "mon": "A", "sl": sl, "hs": 1}]}, **k)


def _h(ten, ngay, **can):
	return {"ten": ten, "ngay": ngay, "tao": ngay + " 08:00:00", "can": can}


@ca("v1420 một phiếu nháp thuộc nhóm nào: chờ hàng, cần đếm hay hàng giao dư")
def _xep():
	from vagabond import hang_ve as hv

	def x(hd=None, **k):
		r = hv.xep(dict({"co_don": 1, "hen": "2026-12-29", "anh": False, "chua_ve": None, "la_du": False}, **k), hd, NAY)
		return r["nhom"], r["vi"], r["tre"]
	hd = {"hd": "H", "ngay": "2026-12-31", "sl": {"d": 3}}
	la("Thu mua lập sẵn, quá hẹn: chờ, không phải việc Kho", x(), ("cho", "Trễ hẹn 4 ngày", 4))
	la("hẹn hôm nay", x(hen=NAY)[:2], ("cho", "Hẹn hôm nay"))
	la("chưa có hẹn", x(hen="")[:2], ("cho", "Chưa có ngày hẹn"))
	la("có hoá đơn", x(hd)[0], "dem")
	la("có ảnh phiếu giao", x(anh=True)[0], "dem")
	ca_hai = hv.xep({"co_don": 1, "hen": NAY, "anh": True}, hd, NAY)
	la("vừa có ảnh vừa có hoá đơn: giữ số hoá đơn để điền sẵn (Codex #1475)", [ca_hai[k] for k in ("nhom", "vi", "hd", "vi_hd", "sl")],
		["dem", "Đã có ảnh phiếu giao", "H", "Hoá đơn 31/12 đã về", {"d": 3}])
	ve_sau = hv.xep({"co_don": 1, "hen": NAY, "chua_ve": NAY}, hd, NAY)
	la("báo chưa về rồi hoá đơn tới trong ngày: vẫn chờ, mở ra đếm thì có số", (ve_sau["nhom"], ve_sau["sl"]), ("cho", {"d": 3}))
	du = hv.xep({"co_don": 1, "la_du": True}, hd, NAY)
	la("phần giao dư đã đếm rồi, không lấy số hoá đơn đè lên", (du["hd"], du["sl"]), ("", {}))
	la("phiếu không có đơn mua: lập lúc hàng tới", x(co_don=0)[0], "dem")
	la("phần giao dư là việc Thu mua, dù có hoá đơn", x(hd, la_du=True)[0], "du")
	la("Kho bấm Hàng chưa về hôm nay thì thôi, hôm qua thì hỏi lại", (x(hd, chua_ve=NAY)[0], x(hd, chua_ve="2027-01-01")[0]), ("cho", "dem"))


@ca("v1420 hoá đơn của chuyến đã nhận không báo nhầm là hàng mới về")
def _tru():
	from vagabond import hang_ve as hv

	def con(hd, nhan):
		return [(h["ten"], h["can"]) for h in hv.tru_da_nhan(hd, nhan)]
	n = lambda ngay, sl: {"ngay": ngay, "con": {"A": sl}}
	la("đã nhận đủ từ trước", con([_h("H1", "2026-12-30", A=10)], [n("2026-12-28", 10)]), [])
	la("nhận xa quá 30 ngày không tính", con([_h("H1", "2026-12-30", A=10)], [n("2026-11-20", 10)]), [("H1", {"A": 10.0})])
	la("nhận sau hoá đơn quá 3 ngày là chuyến khác", con([_h("H1", "2026-12-20", A=10)], [n("2026-12-28", 10)]), [("H1", {"A": 10.0})])
	la("lệch lẻ dưới nửa tờ thì bỏ", con([_h("H1", "2026-12-30", A=10)], [n("2026-12-30", 8)]), [])
	la("một lần nhận chỉ trừ một tờ", con([_h("H1", "2026-12-29", A=10), _h("H2", "2026-12-30", A=10)], [n("2026-12-29", 10)]), [("H2", {"A": 10.0})])
	goc = n("2026-12-29", 10)
	hv.tru_da_nhan([_h("H1", "2026-12-29", A=10)], [goc])
	la("không sửa số liệu đưa vào", goc["con"], {"A": 10})


@ca("v1420 gắn hoá đơn vào phiếu: một tờ không làm chứng cho hai phiếu; số điền sẵn theo đơn vị của dòng")
def _gan():
	from vagabond import hang_ve as hv

	r = hv.gan_hoa_don([_p("P2", hen="2027-01-05"), _p("P1")], [_h("H1", "2026-12-31", A=10)])
	la("phiếu hẹn sớm trước", {k: v["sl"] for k, v in r.items()}, {"P1": {"P1-1": 10.0}})
	la("món khác không khớp", hv.gan_hoa_don([_p("P1")], [_h("H1", "2026-12-31", B=10)]), {})
	la("hoá đơn trước ngày đặt", hv.gan_hoa_don([_p("P1")], [_h("H1", "2026-12-19", A=10)]), {})
	la("hoá đơn về trước lúc Kho bấm Hàng chưa về", hv.gan_hoa_don([_p("P1", chua_ve="2026-12-31")], [_h("H1", "2026-12-31", A=10)]), {})
	thung = _p("P1", sl=2)
	thung["dong"][0]["hs"] = 12
	la("hoá đơn 12 cái là 1 thùng", hv.gan_hoa_don([thung], [_h("H1", "2026-12-31", A=12)])["P1"]["sl"], {"P1-1": 1.0})


@ca("v1420 Thu mua lập sẵn phiếu lúc đặt thì không báo Kho; hàng tới trước mặt thì báo như cũ")
def _bao():
	from vagabond import hang_ve as hv, nhan_du, tin_kho

	class Doc(dict):
		flags = type("F", (), {})()
		name = "PNK-GIA"

	tin = []
	with patch.object(tin_kho.kenh_zalo, "bao", lambda *a, **k: tin.append(k)), patch.object(hv, "_nguoi_dem", lambda p: ["k@gia.invalid"]):
		def goi(**k):
			del tin[:]
			tin_kho.khi_lap_phieu_nhap(Doc(dict({"docstatus": 0, "items": [Doc(item_code="A", item_name="Món", qty=1, uom="Kg", purchase_order="DM-GIA")]}, **k)))
			return len(tin)
		la("lập sẵn: im", goi(), 0)
		la("kèm ảnh: báo", goi(**{nhan_du.O_ANH[0]: "/files/a.jpg"}), 1)
		la("tin này cũng chỉ ở app, riêng người giữ kho, chung khoá với tin ảnh của lịch", (tin[0].get("chi_app"), tin[0].get("nguoi_giu"), tin[0]["khoa"]),
			(1, [["k@gia.invalid"]], "pnk-dem:PNK-GIA:anh"))
		la("không có đơn mua: báo", goi(items=[Doc(item_code="A", item_name="Món", qty=1, uom="Kg")]), 1)
		la("không có đơn mua: cũng chỉ ở app, mở thẳng phiếu", (tin[0].get("chi_app"), tin[0]["khoa"], tin[0]["link"].endswith("/nhap-kho?mo=PNK-GIA")), (1, "pnk-cho:PNK-GIA", True))
	goi_bao = []
	with patch.object(hv, "phan_loai", lambda ds=None: {"P1": {"nhom": "dem", "hd": "H", "vi": "Hoá đơn"}, "P2": {"nhom": "cho", "hd": "", "vi": ""},
			"P3": {"nhom": "dem", "hd": "", "vi": "Phiếu lập lúc hàng tới"}, "P4": {"nhom": "dem", "hd": "", "vi": "Đã có ảnh phiếu giao"}}), \
			patch.object(hv, "_nguoi_dem", lambda p: ["k@gia.invalid"]), patch.object(tin_kho, "bao_can_dem", lambda t, v, n: goi_bao.append((t, n)) or 1):
		la("lịch báo đúng hai phiếu", (hv.bao_can_dem(), [x[0] for x in goi_bao]), (2, ["P1", "P4"]))


@ca("v1420 tin Đếm hàng chỉ trong app, riêng người giữ kho, mở thẳng phiếu, không vào nhóm Zalo")
def _tin():
	from vagabond import tin_kho

	D = type("D", (dict,), {"__getattr__": dict.get})
	tin = []
	with patch.object(tin_kho.kenh_zalo, "bao", lambda *a, **k: tin.append((a, k)) or "T"), \
			patch.object(frappe, "db", type("B", (), {"get_value": staticmethod(lambda *a, **k: D(supplier_name="NCC giả"))})(), create=True), \
			patch.object(frappe, "get_all", lambda *a, **k: [D(item_code="A", item_name="Món", qty=2, uom="Kg")]):
		tin_kho.bao_can_dem("PNK-GIA", {"vi": "Hoá đơn 31/12/2026 đã về", "hd": "HD-GIA"}, ["k@gia.invalid"])
		for hd in ("", "HD-GIA"):
			tin_kho.bao_can_dem("PNK-GIA", {"vi": "Đã có ảnh phiếu giao", "hd": hd}, ["k@gia.invalid"])
	la("đã báo vì có ảnh thì hoá đơn về sau không báo lần hai", [x[1]["khoa"] for x in tin[1:]], ["pnk-dem:PNK-GIA:anh"] * 2)
	k = tin[0][1]
	la("chỉ app, đúng người, khoá theo hoá đơn", (k["chi_app"], k["nguoi_giu"], k["khoa"]), (1, [["k@gia.invalid"]], "pnk-dem:PNK-GIA:HD-GIA"))
	dung("mở thẳng phiếu", k["link"].endswith("/nhap-kho?mo=PNK-GIA"))


@ca("v1420 bỏ phiếu nháp của phần giao dư nằm trong giao dịch duyệt: không tự chốt, nhập hỏng thì lùi được cả (Codex #1475)")
def _bo_nhap_tay():
	from vagabond import bao_ve_hddt, chung_tu, nhan_du

	class D(dict):
		def __init__(self, **k):
			super().__init__(k)
			self.__dict__.update(k)
	chot, ghi = [], []
	db = type("B", (), {"set_value": staticmethod(lambda dt, ten, gt, *a, **k: ghi.append((ten, gt["vgb_huy"]))), "commit": staticmethod(lambda: chot.append(1))})()
	phieu = lambda: D(doctype="Purchase Receipt", name="PNK-GIA", docstatus=0, items=[D(purchase_order="DM-GIA")])
	with patch.object(frappe, "db", db, create=True), patch.object(frappe, "get_all", lambda *a, **k: ["PNK-GIA"]), \
			patch.object(frappe, "get_doc", lambda *a, **k: phieu()), patch.object(chung_tu, "_ghi_vet", lambda *a: None), patch.object(bao_ve_hddt, "chan_huy", lambda d: None):
		nhan_du._bo_phieu_nhap_tay("DM-GIA")
		la("đã bỏ phiếu, chưa chốt giao dịch", (ghi, chot), ([("PNK-GIA", 1)], []))
		chung_tu.danh_dau_huy(phieu(), "bỏ")
		la("nút huỷ phiếu thường vẫn chốt ngay như cũ", chot, [1])


@ca("v1420 màn Nhập kho thật: hai khối, lọc, điền sẵn số hoá đơn, mất mạng không giấu phiếu, mở thẳng từ tin")
def _man():
	r = subprocess.run(["node", os.path.join(os.path.dirname(os.path.abspath(__file__)), "hanh_vi", "may_lo_nhap_kho_1385.js")], capture_output=True, text=True, timeout=110)
	la("node chạy được", (r.returncode, r.stderr[:500]), (0, ""))
	k = json.loads(r.stdout)
	la("cần đếm trước, rồi trễ hẹn nhất; phiếu đã huỷ không hiện", k["thu_tu"], ["PNK-GIA-3", "PNK-GIA-2", "PNK-GIA-1", "PNK-GIA-4"])
	la("hai khối có đếm", k["hai_khoi"], [True, True])
	la("chip từng dòng", k["chip"], [True] * 4)
	la("lọc", k["loc"], {"dem": ["PNK-GIA-3"], "cho": ["PNK-GIA-2", "PNK-GIA-1", "PNK-GIA-4"], "tre": ["PNK-GIA-2"]})
	la("chọn nhiều: Cần đếm cùng Trễ hẹn, bỏ phiếu chưa tới hạn (Codex #1475)", k["loc_nhieu"], ["PNK-GIA-3", "PNK-GIA-2"])
	la("loại trừ Cần đếm: không còn khối Cần đếm", k["loc_tru"], [["PNK-GIA-2", "PNK-GIA-1", "PNK-GIA-4"], False])
	la("về Tất cả", k["loc_het"], 4)
	la("máy chủ không trả lời: giữ đủ năm phiếu", k["mat_mang"], 5)
	la("hoá đơn 8 trên phiếu 10 thì điền 8; hoá đơn vượt thì giữ số phiếu; chưa ai bấm đã đếm", k["dien"], [[8, 0], [5, 0], [7, 0]])
	la("câu nói rõ số từ hoá đơn, kể cả khi phiếu có ảnh", k["goi_y"], [True, True, False])
	la("có ảnh và hoá đơn ghi 8: vẫn điền 8", k["dien_anh"], 8)
	la("phiếu đã ghi sổ mở từ tin cũ: chỉ xem", k["da_ghi"], False)
	la("mở thẳng phiếu một lần", k["mo_thang"], [True, None])
	la("phiếu chuyển: máy đóng thì vẫn khai lệch được, người đã nhận thì thôi, chưa nhận thì như cũ", k["chuyen"],
		[[True, "Khai số đếm lệch"], [False, ""], [False, "✓ Xác nhận nhận hàng"]])
