# -*- coding: utf-8 -*-
"""v1024 Thu tiền ngay trong chi tiết vận đơn khách tự lấy (anh Việt 24/12/2026).

Quầy trao bánh làm việc ở Vận đơn nên không thấy thẻ Thu tại quầy. Khối Tiền của đơn dùng lại đúng dữ
liệu, nút và ô thu của thẻ đó. Mã trình duyệt chạy thật trong node, không dò chuỗi nguồn."""

import json
import os
import subprocess

from vagabond.khung.kiem_thu import loc_gon_ma
from vagabond.khung.kiem_thu.nen import ca, dung, la

BEP = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "public", "js", "bep")

_NODE = r"""
var vm = require('vm'), fs = require('fs');
var goi = [], mo = 0, tra = {}, tin = [], cod = { style: {} }, hop = null;
function The() { this.style = {}; this.isConnected = true; }
The.prototype.querySelector = function () { return null; };
The.prototype.remove = function () { hop = null; };
var c = { console: console, h: function (s) { return String(s == null ? '' : s); }, busy: function () {}, toast: function (t) { tin.push(t); },
  money: function (n) { return String(Math.round(n || 0)).replace(/\B(?=(\d{3})+(?!\d))/g, '.'); }, anhMon: function () { return ''; },
  posChipNut: function (a, ch) { return '<button ' + a + ' style="line-height:1.2">' + ch + '</button>'; }, kmHangChip: function (x) { return x; },
  go: function () { mo += 1; }, posQuay: null,
  document: { querySelector: function (q) { return q === '[data-vdcod]' ? cod : null; }, createElement: function () { return new The(); },
    body: { appendChild: function (x) { hop = x; } } },
  api: function (ten, a) { goi.push([ten.split('.').pop(), a]); var t = tra[ten.split('.').pop()]; return typeof t === 'function' ? t(a) : t instanceof Error ? Promise.reject(t) : Promise.resolve(t); } };
vm.createContext(c); vm.runInContext(GON, c); vm.runInContext(fs.readFileSync(TEP, 'utf8'), c);
function bam(o, sel, gt) { return o.onclick({ target: { closest: function (q) { return q === sel ? { getAttribute: function () { return gt; } } : null; } } }); }
function don(o) { return Object.assign({ ma: 'PC-900001', pc: '900001', sales: 1, ten: 'Khách Giả', cach_chon: 'Zalo', mon: [], tong: 560000, con: 560000, tt: 'chua_thu', tt_chu: 'Chưa thu', con_them: 0 }, o); }
function kq(ds, o) { return Object.assign({ ds: ds, diem: 'QA', ca_mo: 1, cac_diem: [{ ma: 'QA', ten: 'Quầy A' }, { ma: 'QB', ten: 'Quầy B' }], pt: [{ ten: 'Tiền mặt' }, { ten: 'Thẻ - Giả', can_ma: 1 }] }, o); }
var VD = { ma_don: '900001', diem_pickup: 'QA', kenh: 'Khách tự lấy', trang_thai: 'Chờ khách lấy' };
var doi = function () { return new Promise(function (r) { setTimeout(r, 5); }); };
(async function () { var k = {};
"""
_CUOI = "\nprocess.stdout.write(JSON.stringify(k)); })().catch(function (e) { console.error(e); process.exit(1); });"


def _chay(kich_ban):
	dau = "var TEP=%s, GON=%s;" % (json.dumps(os.path.join(BEP, "76-don-giao-quay.js")), json.dumps(loc_gon_ma.ma()))
	r = subprocess.run(["node", "-e", dau + _NODE + kich_ban + _CUOI], capture_output=True, text=True, timeout=60)
	dung("node chạy được: " + r.stderr[-500:], r.returncode == 0)
	return json.loads(r.stdout) if r.returncode == 0 else None


@ca("v1024 khối tiền chỉ có ở đơn khách tự lấy có mã đơn, không ở đơn giao tận nơi, điều chuyển, đã huỷ")
def _():
	k = _chay(r"""
	k.co = [VD, { ma_don: '900001', kenh: 'Khách tự lấy' }, { ma_don: '900001', diem_pickup: 'QA', kenh: 'Ahamove' }, Object.assign({}, VD, { ma_don: 'VGB2612E0001' })].map(function (d) { return !!c.tdwVdCo(d); });
	k.khong = [{ ma_don: '900001', kenh: 'Shipper nội bộ' }, Object.assign({}, VD, { la_dieu_chuyen: 1 }), Object.assign({}, VD, { trang_thai: 'Huỷ' }),
	  Object.assign({}, VD, { ma_don: '' }), Object.assign({}, VD, { ma_don: 'MAT-MR-1' })].map(function (d) { return !!c.tdwVdCo(d); });
	""")
	if k:
		la("có khối", k["co"], [True] * 4)
		la("không có khối", k["khong"], [False] * 5)


@ca("v1024 quầy thu ngay trên vận đơn: gọi đúng đơn, đúng quầy khách lấy, đúng số tiền, xong thì đọc lại và ẩn số thu hộ cũ")
def _():
	k = _chay(r"""
	tra.danh_sach = kq([don({ ma: 'PC-900009', pc: '900009', con: 1 }), don()]); tra.thu = { ok: 1 };
	var o = new The(); await c.tdwVdNap(o, VD);
	k.hoi = goi[0]; k.nut = o.innerHTML.indexOf('Thu 560.000 đ tại quầy') > 0; k.cod = cod.style.display;
	bam(o, '[data-tdwthu]', 'PC-900001'); k.quay = hop.innerHTML.indexOf('vào ca quầy Quầy A') > 0; k.chua = hop.innerHTML.indexOf('data-tdwok') < 0;
	bam(hop, '[data-tdwpt]', 'Tiền mặt'); tra.danh_sach = kq([don({ tt: 'quay_da_thu', tt_chu: 'Quầy đã thu', con: 0, so: 560000, quay: 'QA', pt: 'Tiền mặt' })]);
	await bam(hop, '[data-tdwok]', '1'); await doi();
	k.thu = goi[1]; k.lan = goi.length; k.sau = [o.innerHTML.indexOf('Quầy đã thu') > 0, o.innerHTML.indexOf('data-tdwthu') < 0, hop === null];
	""")
	if k:
		la("hỏi đúng đơn", k["hoi"], ["danh_sach", {"diem": "QA", "khoang": "nhan0", "tim": "900001"}])
		la("có nút thu, ẩn dòng thu hộ lúc đồng bộ", [k["nut"], k["cod"]], [True, "none"])
		la("ô thu nói rõ quầy, chưa chọn cách trả thì chưa có nút nhận", [k["quay"], k["chua"]], [True, True])
		la("ghi khoản thu", k["thu"], ["thu", {"ma": "PC-900001", "quay": "QA", "pt": "Tiền mặt", "so": 560000, "ma_the": ""}])
		la("đọc lại sau khi thu, hết nút thu", [k["lan"], k["sau"]], [3, [True] * 3])


@ca("v1024 không thu trùng: đơn đã trả, quầy đã thu, đơn huỷ không có nút thu")
def _():
	k = _chay(r"""
	k.nut = [['da_tra_online', 'Đã trả online'], ['quay_da_thu', 'Quầy đã thu'], ['da_huy', 'Đã huỷ']].map(function (t) {
	  var t2 = c.tdwVdThan(kq([]), don({ tt: t[0], tt_chu: t[1], con: 0 }), 'QA'); return [t2.indexOf('data-tdwthu') < 0 && t2.indexOf('data-tdwmo') < 0, t2.indexOf(t[1]) > 0]; });
	k.ghi = c.tdwVdThan(kq([]), don({ tt: 'sales_ghi', tt_chu: 'Sales ghi đã trả' }), 'QA').indexOf('Quầy đã nhận 560.000 đ') > 0;
	k.ca = [1, 0].map(function (m) { return c.tdwVdThan(kq([], { ca_mo: m }), don(), 'QA').indexOf('chưa mở ca') > 0; });
	""")
	if k:
		la("chỉ hiện trạng thái", k["nut"], [[True, True]] * 3)
		dung("khoản Sales đã ghi thì hỏi quầy xác nhận", k["ghi"])
		la("báo chưa mở ca đúng lúc", k["ca"], [False, True])


@ca("v1024 tiền không vào nhầm ca: máy chủ trả quầy khác nơi lấy, hoặc chưa biết quầy, thì phải chọn quầy")
def _():
	k = _chay(r"""
	tra.danh_sach = kq([don()]); k.ra = [];
	for (var d of [Object.assign({}, VD, { diem_pickup: 'BEP' }), Object.assign({}, VD, { diem_pickup: '' })]) {
	  var o = new The(); mo = 0; await c.tdwVdNap(o, d); var co = o.innerHTML; bam(o, '[data-tdwmo]', '1');
	  k.ra.push([co.indexOf('data-tdwthu') < 0, co.indexOf('Chọn quầy để thu') > 0, mo, vm.runInContext('TDW_MA', c)]);
	}
	c.posQuay = { ma: 'QA' }; var o2 = new The(); await c.tdwVdNap(o2, Object.assign({}, VD, { diem_pickup: '' })); k.may = o2.innerHTML.indexOf('data-tdwthu') > 0;
	""")
	if k:
		la("không có nút thu thẳng, mở thẻ Thu tại quầy đúng đơn", k["ra"], [[True, True, 1, "900001"]] * 2)
		dung("máy đang ở quầy nào thì thu vào quầy đó", k["may"])


@ca("v1024 Pancake hỏng, không thấy đơn, lượt cũ về muộn: có câu báo, không hiện đơn khác, không ghi đè lượt mới")
def _():
	k = _chay(r"""
	var o = new The(); tra.danh_sach = new Error('Mất mạng giả'); await c.tdwVdNap(o, VD); k.loi = [o.innerHTML.indexOf('Mất mạng giả') > 0, o.innerHTML.indexOf('data-tdwlai') > 0];
	tra.danh_sach = kq([don({ ma: 'PC-900009', pc: '900009' })]); await c.tdwVdNap(o, VD); k.khac = [o.innerHTML.indexOf('data-tdwthu') < 0, o.innerHTML.indexOf('data-tdwlai') > 0, cod.style.display || ''];
	var cho = []; tra.danh_sach = function () { return new Promise(function (r) { cho.push(r); }); };
	var a = c.tdwVdNap(o, VD), b = c.tdwVdNap(o, VD);
	cho[1](kq([don({ tt: 'quay_da_thu', tt_chu: 'Quầy đã thu', con: 0, so: 1 })])); await b; cho[0](kq([don()])); await a;
	k.muon = o.innerHTML.indexOf('Quầy đã thu') > 0 && o.innerHTML.indexOf('data-tdwthu') < 0;
	""")
	if k:
		la("lỗi có nút xem lại", k["loi"], [True, True])
		la("không lấy nhầm đơn khác, giữ dòng thu hộ", k["khac"], [True, True, ""])
		dung("lượt cũ không ghi đè", k["muon"])


@ca("v1024 đơn lên bằng Tạo đơn (sổ đơn ERP) thu được như đơn Pancake, không hỏi mạng Pancake")
def _():
	from unittest.mock import patch

	import frappe

	from vagabond import cua_don, thu_ho_pancake as P
	from vagabond.khung.kiem_thu.thu_ho_pancake_1004 import _don

	ma = "VGB2612E0001"
	o = _don(id=ma, so_don_erp=1, con_thu=560000, cod=None, received_at_shop=True)
	with patch.object(P, "_khoa", return_value=(frappe._dict(pancake_shop_id="1"), "k")), patch.object(cua_don, "bat", lambda: True), \
		patch.object(cua_don, "co_don", lambda: True), patch.object(cua_don, "doc", lambda m: o if m == ma else None), \
		patch.object(frappe, "get_all", lambda *a, **k: []):
		ds, loi = P.dong_man("nhan0", ma)
	la("có đúng một đơn, còn phải thu, không lỗi", ([(x["pc"], x["tt"], x["con"], x["tu_lay"]) for x in ds], loi), ([(ma, "chua_thu", 560000, 1)], ""))
	la("mã gửi khi bấm thu về đúng đơn", P.ma_tu(ds[0]["ma"]) if ds else "", ma)
	k = _chay(r"""
	var x = don({ ma: 'PC-VGB2612E0001', pc: 'VGB2612E0001' }); tra.danh_sach = kq([x]);
	var o = new The(); await c.tdwVdNap(o, Object.assign({}, VD, { ma_don: 'VGB2612E0001' })); k.nut = o.innerHTML.indexOf('data-tdwthu="PC-VGB2612E0001"') > 0;
	""")
	if k:
		dung("vận đơn của đơn này có nút thu", k["nut"])


def _doi_api(P, don_doc, web=(), thu=None, hd=None):
	"""Chạy thật thu_ho_quay.danh_sach với kho dữ liệu giả. Trả (hàm gọi, sổ lượt hỏi)."""
	import frappe

	from vagabond import cua_don, thu_ho_quay as q, van_don as vd

	loc = []

	def get_all(dt, **k):
		f = k.get("filters") or {}
		if dt == q.DT and f:
			loc.append(f)
			return [frappe._dict(r) for r in web if "pancake_display_id" not in f or r["pancake_display_id"] == f["pancake_display_id"]]
		if dt == "Sales Invoice":
			return ["900001"] if hd and hd["docstatus"] == 1 else []
		return [frappe._dict(thu)] if dt == P.DT and thu else []

	class Mang:
		def get(self, url, **k):
			o = don_doc.get(url.rsplit("/", 1)[1])
			return cua_don.TraLoi(200, {"data": o}) if o else cua_don.TraLoi(404, {})
	from vagabond import thanh_toan_web as tw

	def goi(ma):
		from unittest.mock import patch

		so = float((thu or {}).get(q.O_SO) or 0)
		khoan = {ma: {"so": so, "moc": so, "tay_truoc": 0, "web": False, "pt": "", "luc": ""}} if so else {}
		with patch.multiple(q, _kiem_quyen=lambda: None, _cac_diem=lambda: [{"ma": "QA", "ten": "Quầy A"}], _ca_mo=lambda d: 1, _ds_pt=lambda: [],
				_anh_mon=lambda m: {}, da_thu_theo_don=lambda m: khoan, _khoang_loc=lambda k: {"ngay_nhan": "hôm nay"}), \
			patch.multiple(P, _khoa=lambda: (frappe._dict(pancake_shop_id="1"), "k")), \
			patch.multiple(vd, cfg=lambda: frappe._dict(pancake_shop_id="1"), key=lambda *a: "k", _mang=lambda: Mang(), _mon_tu_pancake=lambda o: [], loc_don_khach=lambda f: f), \
			patch.object(tw, "_doc_don_pancake", lambda c, k, m: don_doc.get(m) or {}), patch.object(tw, "da_tra_online", lambda m: {}), \
			patch.object(frappe, "get_all", get_all, create=True), patch.object(frappe.db, "get_value", lambda *a, **k: "Bank" if a[0] == "Mode of Payment" else frappe._dict(hd) if hd and a[0] == "Sales Invoice" else None, create=True):
			return q.danh_sach("QA", "nhan0", ma)
	return goi, loc


def _web(ma="900777"):
	return {"name": "DW-2612-00001", "creation": "2026-12-24 08:00:00", "trang_thai": "Da nhan", "ho_ten": "Khách Web Giả", "thanh_toan": "cash",
		"tien_banh": 100000, "pancake_id": ma, "pancake_display_id": ma, "snapshot": "{}", "vgb_kenh": ""}


@ca("v1024 cửa danh_sach tìm đúng đơn của Tạo đơn dù hôm đó có đơn web khác, và tìm được đơn web nằm trong sổ đơn ERP")
def _():
	from vagabond import thu_ho_pancake as P
	from vagabond.khung.kiem_thu.thu_ho_pancake_1004 import _don

	ma = "VGB2612E0001"
	o = _don(id=ma, so_don_erp=1, con_thu=540000, cod=None, received_at_shop=True)
	goi, loc = _doi_api(P, {ma: o}, [_web()])
	kq = goi(ma)
	la("đúng một đơn", [(x["ma"], x["con"]) for x in kq["ds"]], [("PC-" + ma, 540000)])
	la("hỏi đơn web theo đúng mã, không theo ngày", loc, [{"pancake_display_id": ma}])
	goi, _loc = _doi_api(P, {ma: o}, [_web(), _web(ma)])
	la("đơn web cùng mã", [x["pc"] for x in goi(ma)["ds"]], [ma])


@ca("v1024 đơn tăng tiền sau khi quầy thu: vẫn thấy phần khách còn trả, chip không xanh; chưa đọc được số lúc này thì giữ dòng thu hộ")
def _():
	from vagabond import thu_ho_pancake as P, thu_ho_quay as q
	from vagabond.khung.kiem_thu.thu_ho_pancake_1004 import _don, _thu

	def chay(tong, thu=None, don=None):
		goi, _l = _doi_api(P, {"900001": _don(**dict({"total_price_after_sub_discount": tong, "cod": tong}, **(don or {})))}, thu=thu)
		x = goi("900001")["ds"][0]
		return x["tt"], x["con"], x["con_them"]
	la("chưa thu", chay(540000), (q.TT_CHUA, 540000, 0))
	la("quầy đã thu đủ", chay(540000, _thu()), (q.TT_QUAY, 0, 0))
	la("đơn tăng 100.000 sau khi thu", chay(640000, _thu()), (q.TT_QUAY, 0, 100000))
	la("đơn huỷ", chay(640000, _thu(), {"status": 6}), (q.TT_HUY, 0, 0))
	thieu = _don()
	thieu.pop("prepaid")
	la("đơn đọc về thiếu ô đã trả thì coi như chưa biết", _doi_api(P, {"900001": thieu}, thu=_thu())[0]("900001")["ds"][0]["con_them"], None)
	la("chưa biết số lúc này", q.con_them({"tt": q.TT_QUAY, "con": 0}, None), None)
	k = _chay(r"""
	k.ra = [];
	for (var t of [100000, 0, null]) { cod.style = {}; var o = new The(); tra.danh_sach = kq([don({ tt: 'quay_da_thu', tt_chu: 'Quầy đã thu', con: 0, so: 540000, con_them: t })]); await c.tdwVdNap(o, VD);
	  k.ra.push([o.innerHTML.indexOf('còn trả thêm <b>100.000 đ') > 0, o.innerHTML.indexOf('>Còn thiếu<') > 0, cod.style.display || '']); }
	""")
	if k:
		la("câu còn thiếu, chip, dòng thu hộ cũ", k["ra"], [[True, True, "none"], [False, False, "none"], [False, False, ""]])


@ca("v1024 hoá đơn nói khách hết nợ hoặc đã ghi sổ mà Pancake còn ghi nợ: không có nút thu, không cộng vào còn phải thu")
def _():
	from vagabond import thu_ho_pancake as P, thu_ho_quay as q
	from vagabond.khung.kiem_thu.thu_ho_pancake_1004 import _don

	def hd(**k):
		return dict({"name": "HD-GIA", "docstatus": 0, "grand_total": 540000, "outstanding_amount": 540000, "vgb_pt_thanh_toan": "", "vgb_pt_do_may": 0}, **k)

	def chay(h, tim="900001", **don):
		goi, _l = _doi_api(P, {"900001": _don(**don)}, hd=h)
		if tim:
			return goi(tim)["ds"][0]
		from unittest.mock import patch

		from vagabond import kiem_banh
		with patch.object(kiem_banh, "_keo_don", lambda *a: [_don(**don)]), patch.object(P, "_khoang", lambda k: ("inserted_at", 0, 1)):
			return goi("")["ds"][0]

	def gon(x):
		return x["tt"], x["tt_chu"], x["con"], x.get("con_them"), bool(x.get("khong_thu"))
	la("nháp chưa có phương thức: thu bình thường", gon(chay(hd())), (q.TT_CHUA, q.NHAN_TT[q.TT_CHUA], 540000, 0, False))
	la("đã ghi sổ, hết nợ", gon(chay(hd(docstatus=1, outstanding_amount=0))), (q.TT_ONLINE, "Đã ghi sổ", 0, 0, True))
	la("đã ghi sổ, còn nợ một phần", gon(chay(hd(docstatus=1, outstanding_amount=200000))), (q.TT_ONLINE, "Đã ghi sổ", 0, 200000, True))
	la("nháp, Sales đã chọn chuyển khoản", gon(chay(hd(vgb_pt_thanh_toan="Chuyển khoản"))), (q.TT_ONLINE, "Đã trả", 0, 0, True))
	la("Sales ghi cà thẻ trên đơn, hoá đơn nháp: quầy vẫn xác nhận được",
		gon(chay(hd(), prepaid=540000, charged_by_card=540000, cod=0))[::4], (q.TT_SALES, False))
	la("danh sách theo ngày: đơn đã ghi sổ cũng không có nút", gon(chay(hd(docstatus=1), tim="")), (q.TT_ONLINE, "Đã ghi sổ", 0, None, True))
	hoi = []
	that = {"custom_pancake_id": {"MA-GOC"}, "name": {"HD-1"}}

	def doc(dt, filters, pluck, **kw):
		hoi.append(pluck)
		return [v for v in filters[pluck][1] if v in that[pluck]]
	from unittest.mock import patch
	with patch.object(q.frappe, "get_all", doc):
		la("đơn web: xét mã gốc, mã hiển thị và số hoá đơn, hai lượt đọc cho cả danh sách",
			(q._don_da_ghi_so({"A": {"pancake_id": "MA-GOC", "pancake_display_id": "1"}, "B": {"pancake_display_id": "2"},
				"C": {"sales_invoice": "HD-1"}, "D": {"sales_invoice": "HD-2"}, "E": {}}), hoi), ({"A", "C"}, ["custom_pancake_id", "name"]))
		la("cửa thu hỏi cùng một phép", [q._hd_da_ghi_so(r) for r in ({"pancake_id": "MA-GOC"}, {"sales_invoice": "HD-1"}, {})], [True, True, False])
	k = _chay(r"""
	var x = don({ tt: 'da_tra_online', tt_chu: 'Đã ghi sổ', con: 0, khong_thu: 'Câu giả' });
	k.ra = [c.tdwVdThan(kq([]), x, 'QA'), c.tdwThe(x)].map(function (t) { return [t.indexOf('Câu giả') > 0, t.indexOf('Đã ghi sổ') > 0, t.indexOf('data-tdwthu') < 0]; });
	""")
	if k:
		la("màn vận đơn và thẻ Thu tại quầy", k["ra"], [[True] * 3] * 2)
