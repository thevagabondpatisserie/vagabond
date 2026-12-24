# -*- coding: utf-8 -*-
"""v1004 (anh Việt chọn 24/12/2026): thẻ Thu tại quầy nhận cả đơn Sales lên tay trên Pancake.

Trước bản này chỉ đơn web có chỗ ghi; khách đặt qua Zalo trả tại quầy thì đơn treo vì thiếu phương thức,
két quầy thừa. Ca chốt: đọc đúng số phải thu, không thu hai lần, tiền vào đúng một két, hoá đơn mang đúng
cách thu, nhân viên giao hàng không thu lại. Dữ liệu trong ca là dữ liệu giả."""

import json
import os
import subprocess
from unittest.mock import patch

from vagabond.khung.kiem_thu.nen import Doi, ca, dung, gia_lap, la

gia_lap()

import frappe  # noqa: E402

from vagabond import thu_ho_pancake as P, thu_ho_quay as q  # noqa: E402
from vagabond.khung.kiem_thu import loc_gon_ma  # noqa: E402

GOC = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
THE = "Thẻ - ShinhanBank"
PT = [{"ten": "Tiền mặt", "quay": 1, "online": 1, "tien_ve": "ngay"},
	{"ten": THE, "quay": 1, "online": 1, "tien_ve": "ngay", "mau": r"^[A-Z0-9]{6}$", "loi": "Mã chuẩn chi 6 ký tự."}]


def _don(**k):
	o = {"id": 900001, "status": 1, "total_price": 500000, "total_price_after_sub_discount": 540000, "shipping_fee": 40000,
		"prepaid": 0, "cod": 540000, "bill_full_name": "Khách Giả", "bill_phone_number": "0900000001",
		"order_sources_name": "Zalo", "shipping_address": {"full_name": "Người Nhận Giả", "full_address": "1 Đường Giả"}}
	o.update(k)
	return o


def _thu(**k):
	return dict({"pancake_id": "900001", "tong": 540000, q.O_SO: 540000, q.O_PT: THE, q.O_MA: "12AB34", q.O_QUAY: "QG",
		q.O_LUC: "2026-12-24 10:00:00"}, **k)


@ca("v1004 số phải thu: theo ô còn thu của đơn; cọc trước chỉ thu phần còn lại; prepaid và ô kênh không cộng hai lần")
def _():
	la("chưa trả", P.trang_thai(_don(), None), (q.TT_CHUA, 540000.0))
	la("cọc chuyển khoản", P.trang_thai(_don(prepaid=200000, transfer_money=200000, cod=340000), None), (q.TT_THIEU, 340000.0))
	la("chuyển khoản đủ", P.trang_thai(_don(prepaid=540000, transfer_money=540000, cod=0), None), (q.TT_ONLINE, 0.0))
	la("trả dư", P.trang_thai(_don(prepaid=590000, cod=-50000), None), (q.TT_ONLINE, 0.0))
	for tt in (4, 5, 6, 7):
		la("huỷ, hoàn, xoá %s" % tt, P.trang_thai(_don(status=tt), None), (q.TT_HUY, 0.0))
	la("quầy đã thu", P.trang_thai(_don(), _thu()), (q.TT_QUAY, 0.0))
	la("đã gỡ thì về chưa thu", P.trang_thai(_don(), _thu(**{q.O_SO: 0})), (q.TT_CHUA, 540000.0))
	la("đơn sổ ERP đọc con_thu", P.trang_thai(_don(so_don_erp=1, cod=None, con_thu=100000), None), (q.TT_CHUA, 100000.0))


@ca("v1004 Sales đã ghi tay tiền mặt, cà thẻ: quầy vẫn nhận được khoản đó; có giao dịch chứng minh hay tiền giao tận nơi thì không")
def _():
	the = {"prepaid": 540000, "charged_by_card": 540000, "cod": 0}
	la("cà thẻ ghi tay", P.trang_thai(_don(**the), None), (q.TT_SALES, 540000.0))
	la("có lịch sử giao dịch", P.trang_thai(_don(payment_purchase_histories=[{"type": "x"}], **the), None), (q.TT_ONLINE, 0.0))
	mat = {"prepaid": 540000, "cash": 540000, "cod": 0}
	la("tiền mặt, đơn chưa giao", P.trang_thai(_don(**mat), None), (q.TT_SALES, 540000.0))
	la("tiền mặt, đã giao tận nơi", P.trang_thai(_don(status=3, **mat), None), (q.TT_ONLINE, 0.0))
	la("tiền mặt, khách tự lấy", P.trang_thai(_don(status=3, received_at_shop=True, **mat), None), (q.TT_SALES, 540000.0))


@ca("v1004 hoá đơn Sales mang cách quầy thu; quầy chỉ thu phần còn lại thì để Sales chọn; chưa thu thì không đụng")
def _():
	la("đủ", P.pt_hoa_don(_thu()), (THE, "12AB34"))
	la("một phần", P.pt_hoa_don(_thu(**{q.O_SO: 340000})), ("", ""))
	la("chưa thu", P.pt_hoa_don(_thu(**{q.O_SO: 0})), None)
	from vagabond import thanh_toan_web as tw
	with patch.object(P, "cho_hoa_don", return_value=(THE, "12AB34")):
		with patch.object(tw, "tien_cho_hoa_don", return_value={}):
			la("đơn không có bản ghi web: lấy khoản quầy thu", tw.pt_hoa_don("900001", "900001"), (THE, "12AB34"))
	with patch.object(P, "cho_hoa_don", return_value=None), patch.object(tw, "tien_cho_hoa_don", return_value={}):
		la("chưa ai thu thì rỗng như cũ", tuple(tw.pt_hoa_don("900001", "900001")), ("", ""))


class _Loi(Exception):
	pass


def _nem(cau, *a, **k):
	raise _Loi(cau)


def _goi_thu(o, r, so, pt=THE, ma="12ab34", ghi=False):
	"""Chạy đúng cửa thu của màn quầy cho đơn Pancake, trả (kết quả hoặc câu chặn, các ô đã ghi)."""
	da = {}
	with patch.object(q, "_kiem_quyen"), patch.object(q, "_cac_diem", return_value=[{"ma": "QG", "ten": "Quầy giả"}]), \
		patch.object(q, "_ca_mo", return_value="CA-1"), patch.object(q, "_ds_pt", return_value=PT), \
		patch.object(q, "_hd_da_ghi_so", return_value=ghi), patch.object(q, "_bao_sales"), \
		patch.object(P, "don_web_cua", return_value=None), patch.object(P, "_doc_don", return_value=o), \
		patch.object(P, "_dong_khoa", return_value=Doi(**r)), patch.object(frappe, "throw", _nem), \
		patch.object(frappe.db, "set_value", lambda dt, ten, v, *a, **k: da.update(v, _dt=dt, _ten=ten), create=True), \
		patch.object(frappe.db, "commit", lambda: None, create=True), \
		patch.object(frappe, "session", Doi(user="thungan@gia"), create=True):
		try:
			return q.thu("PC-900001", "QG", pt, so, ma), da
		except _Loi as e:
			return str(e), da


@ca("v1004 cửa thu đơn Pancake: ghi đúng bảng, đúng số; chặn bấm hai lần, số cũ, đã ghi sổ, thiếu mã, đã chuyển khoản, đã huỷ")
def _():
	trong = {"pancake_id": "900001", q.O_SO: 0}
	kq, da = _goi_thu(_don(), trong, 540000)
	la("trả về", (kq["ma"], kq["so"], kq["pt"]), ("PC-900001", 540000.0, THE))
	la("ghi", (da["_dt"], da["_ten"], da[q.O_SO], da[q.O_PT], da[q.O_MA], da["tong"], da[q.O_QUAY]),
		(q.DT_PC, "900001", 540000.0, THE, "12AB34", 540000.0, "QG"))
	for ten, a, chu in (
		("bấm hai lần", (_don(), _thu(), 540000), "lần hai"),
		("số trên màn đã cũ", (_don(cod=340000, prepaid=200000), trong, 540000), "đã cũ"),
		("đã chuyển khoản", (_don(cod=0, prepaid=540000, transfer_money=540000), trong, 540000), "đã trả online"),
		("đã huỷ", (_don(status=6), trong, 540000), "đã huỷ")):
		cau, ghi = _goi_thu(*a)
		dung("%s: %s" % (ten, cau), chu in str(cau) and not ghi)
	cau, ghi = _goi_thu(_don(), trong, 540000, ghi=True)
	dung("hoá đơn đã ghi sổ", "ghi sổ" in str(cau) and not ghi)
	cau, ghi = _goi_thu(_don(), trong, 540000, ma="")
	dung("cà thẻ thiếu mã", "mã chuẩn chi" in str(cau) and not ghi)


@ca("v1004 đơn Pancake có bản ghi đơn web thì khoản thu đi vào đơn web, không ghi hai nơi")
def _():
	hoi = []
	with patch.object(q, "_kiem_quyen"), patch.object(q, "_cac_diem", return_value=[{"ma": "QG", "ten": "Quầy giả"}]), \
		patch.object(q, "_ca_mo", return_value="CA-1"), patch.object(P, "don_web_cua", return_value="DW-2612-00001"), \
		patch.object(P, "thu", side_effect=lambda *a: hoi.append("pancake")), patch.object(frappe, "throw", _nem), \
		patch.object(frappe.db, "exists", lambda dt, ten: hoi.append((dt, ten)) or False, create=True):
		try:
			q.thu("PC-900001", "QG", "Tiền mặt", 1)
		except _Loi:
			pass
	la("mở đúng bản ghi đơn web", hoi, [(q.DT, "DW-2612-00001")])
	la("mã trên màn", [P.ma_tu(x) for x in ("PC-900001", "pc-VGB2612E0001", "DW-2612-00001", "900001", "")], ["900001", "VGB2612E0001", "", "", ""])


@ca("v1004 bất biến: ca quầy, phiếu nộp quỹ, ca Sales đều đọc cả hai bảng khoản thu hộ")
def _():
	bang = {q.DT: [Doi(**{q.O_PT: "Tiền mặt", q.O_SO: 100000, q.O_LUC: "2026-12-24 09:00:00", "pancake_id": "1", "pancake_display_id": "1"})],
		q.DT_PC: [Doi(**{q.O_PT: "Tiền mặt", q.O_SO: 540000, q.O_LUC: "2026-12-24 10:00:00", "pancake_id": "900001"})]}
	with patch.object(frappe, "get_all", lambda dt, **k: list(bang.get(dt, []))):
		la("ca quầy", q.cua_quay("QG", "2026-12-24 08:00:00", "2026-12-24 12:00:00"), {"Tiền mặt": 640000.0})
		la("nộp quỹ", sum(d["so"] for d in q.dong_quay_theo_ngay("QG", "2026-12-24", "2026-12-24")), 640000.0)
		la("ca Sales", q.cua_hoa_don([{"name": "HD-1", "custom_pancake_id": "900001", "custom_pancake_display_id": "900001"}]),
			{"HD-1": ("Tiền mặt", 540000.0)})


@ca("v1004 nhân viên giao hàng không thu lại khoản quầy đã thu: đúng hàm đồng bộ Vận đơn")
def _():
	import inspect

	from vagabond import van_don as vd
	src = inspect.getsource(vd._dong_bo_pancake_ruot)
	la("mọi chỗ ghi tiền thu hộ đều trừ khoản quầy thu", src.count("_cod_tu_don(o, si"), src.count("- da_quay.get(pid, 0)"))
	sql = []
	with patch.object(frappe.db, "sql", lambda c, g=None, **k: sql.append(c) or ([Doi(pancake_id="900001", **{q.O_SO: 540000})] if q.DT_PC in c else []), create=True):
		la("số trừ", vd._quay_da_thu([_don(), _don(id=900002)]), {"900001": 540000.0})
	dung("đọc cả đơn web, bỏ đơn đã huỷ", any(q.DT in c and "Da huy" in c for c in sql))


@ca("v1004 dòng trên màn: đủ tên, nguồn, giờ, món; Pancake hỏng thì đơn web vẫn hiện kèm câu báo")
def _():
	x = P.the_don(_don(), None, "2026-12-24 08:00:00", "2026-12-25 09:00:00", [{"ma_hang": "MG", "ten": "Bánh giả", "so_luong": 2}], {"MG": "/a.png"})
	la("dòng", (x["ma"], x["pc"], x["ten"], x["nguoi_nhan"], x["cach_chon"], x["con"], x["tong"], x["nhan"], x["tu_lay"], x["mon"]),
		("PC-900001", "900001", "Khách Giả", "Người Nhận Giả", "Zalo", 540000, 540000, "2026-12-25 09:00", 0, [{"ten": "Bánh giả", "sl": 2, "anh": "/a.png"}]))
	import vagabond.thanh_toan_web as tw

	def hong(*a):
		raise ValueError("mất mạng")
	with patch.object(P, "_khoa", return_value=(Doi(), "k")), patch.object(tw, "_doc_don_pancake", hong), \
		patch.object(frappe, "log_error", lambda *a, **k: None, create=True):
		ds, loi = P.dong_man("dat1", "900001")
	la("không có dòng", ds, [])
	dung("có câu báo", "900001" in loi)


_NODE = r"""
var vm = require('vm'), fs = require('fs');
var c = { console: console, h: function (s) { return String(s == null ? '' : s); },
  money: function (n) { return String(Math.round(n || 0)).replace(/\B(?=(\d{3})+(?!\d))/g, '.'); }, anhMon: function () { return ''; },
  posChipNut: function (a, ch) { return '<button ' + a + ' style="line-height:1.2">' + ch + '</button>'; }, kmHangChip: function (x) { return x; } };
vm.createContext(c); vm.runInContext(GON, c); vm.runInContext(fs.readFileSync(TEP, 'utf8'), c);
var g = { pc: '900001', sales: 1, ten: 'Khách Giả', sdt: '0900000001', cach_chon: 'Zalo', mon: [], tong: 540000 };
function t(o) { return Object.assign({}, g, o); }
var ds = [t({ ma: 'PC-900001', tt: 'chua_thu', tt_chu: 'Chưa thu', con: 540000 }), t({ ma: 'PC-900002', tt: 'sales_ghi', tt_chu: 'Sales ghi đã trả', con: 300000, da_online: 300000 }),
  t({ ma: 'PC-900003', tt: 'da_tra_online', tt_chu: 'Đã trả online', con: 0, da_online: 540000 })];
var d = c.tdwDem(ds), m = ds.map(c.tdwThe);
process.stdout.write(JSON.stringify({ con: d.con, dem: d.sales_ghi, web: m[0].indexOf('chọn trên web') < 0 && m[0].indexOf('từ Zalo') > 0,
  thu: m[0].indexOf('Thu 540.000 đ tại quầy') > 0, nhan: m[1].indexOf('Quầy đã nhận 300.000 đ') > 0 && m[1].indexOf('data-tdwthu="PC-900002"') > 0,
  khong: m[2].indexOf('data-tdwthu') < 0, ma: [c.tdwLaMa('VGB2612E0001'), c.tdwLaMa('900001')], can: ds.map(c.tdwCanThu) }));
"""


@ca("v1004 màn Thu tại quầy chạy thật trong node: đơn Sales có nút thu, khoản Sales đã ghi có nút riêng và không cộng vào Còn phải thu")
def _():
	tep = os.path.join(GOC, "vagabond", "public", "js", "bep", "76-don-giao-quay.js")
	r = subprocess.run(["node", "-e", "var TEP=%s, GON=%s;%s" % (json.dumps(tep), json.dumps(loc_gon_ma.ma()), _NODE)], capture_output=True, text=True, timeout=60)
	dung("node chạy được: " + r.stderr[-400:], r.returncode == 0)
	la("màn", json.loads(r.stdout or "{}"), {"con": 540000, "dem": 1, "web": True, "thu": True, "nhan": True, "khong": True, "ma": [True, True], "can": [True, True, False]})


@ca("v1004 Chat tư vấn: đơn lên từ chat mà khách trả tại quầy hiện Đã trả, đơn chưa thu giữ nguyên")
def _():
	from vagabond import hop_thu_don as hd

	ds = [Doi(name="D1", ma_don="900001", _p={"thanh_toan": "tien_mat"}), Doi(name="D2", ma_don="900002", _p={"thanh_toan": "tien_mat"})]
	with patch.object(q, "da_thu_theo_don", return_value={"900001": 540000.0}), patch.object(frappe, "get_all", lambda *a, **k: []):
		kq = hd.tien_cac_don(ds)
	la("chip", [kq[k]["ma"] for k in ("D1", "D2")], ["da_tra", "khi_nhan"])


@ca("v1004 Quản lý đơn đặt trước: đơn quầy đã thu thì Cần thu khi giao về 0, đơn khác giữ nguyên")
def _():
	from vagabond import so_don

	def dong(ma):
		return so_don.t.dong("tay", ma, "2026-12-24", "Khách Giả", [], pancake_id=ma, tien=540000, thu=540000)
	import inspect
	src = inspect.getsource(so_don.danh_sach)
	dung("trừ trước khi chốt số cần thu", 0 < src.index("_bo_thu_quay(") < src.index("chot_thu("))
	with patch.object(q, "da_thu_theo_don", return_value={"900001": 540000.0}):
		rows = so_don._bo_thu_quay([dong("900001"), dong("900002")])
	la("cần thu", [so_don.t.chot_thu(r)["thu"] for r in rows], [0, 540000])
