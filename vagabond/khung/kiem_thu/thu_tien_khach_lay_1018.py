# -*- coding: utf-8 -*-
"""v1018 Thu tiền ngay trong chi tiết vận đơn khách tự lấy (anh Việt 24/12/2026).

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
function don(o) { return Object.assign({ ma: 'PC-900001', pc: '900001', sales: 1, ten: 'Khách Giả', cach_chon: 'Zalo', mon: [], tong: 560000, con: 560000, tt: 'chua_thu', tt_chu: 'Chưa thu' }, o); }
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


@ca("v1018 khối tiền chỉ có ở đơn khách tự lấy có mã đơn, không ở đơn giao tận nơi, điều chuyển, đã huỷ")
def _():
	k = _chay(r"""
	k.co = [VD, { ma_don: '900001', kenh: 'Khách tự lấy' }, { ma_don: '900001', diem_pickup: 'QA', kenh: 'Ahamove' }, Object.assign({}, VD, { ma_don: 'VGB2612E0001' })].map(function (d) { return !!c.tdwVdCo(d); });
	k.khong = [{ ma_don: '900001', kenh: 'Shipper nội bộ' }, Object.assign({}, VD, { la_dieu_chuyen: 1 }), Object.assign({}, VD, { trang_thai: 'Huỷ' }),
	  Object.assign({}, VD, { ma_don: '' }), Object.assign({}, VD, { ma_don: 'MAT-MR-1' })].map(function (d) { return !!c.tdwVdCo(d); });
	""")
	if k:
		la("có khối", k["co"], [True] * 4)
		la("không có khối", k["khong"], [False] * 5)


@ca("v1018 quầy thu ngay trên vận đơn: gọi đúng đơn, đúng quầy khách lấy, đúng số tiền, xong thì đọc lại và ẩn số thu hộ cũ")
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


@ca("v1018 không thu trùng: đơn đã trả, quầy đã thu, đơn huỷ không có nút thu")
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


@ca("v1018 tiền không vào nhầm ca: máy chủ trả quầy khác nơi lấy, hoặc chưa biết quầy, thì phải chọn quầy")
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


@ca("v1018 Pancake hỏng, không thấy đơn, lượt cũ về muộn: có câu báo, không hiện đơn khác, không ghi đè lượt mới")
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


@ca("v1018 đơn lên bằng Tạo đơn (sổ đơn ERP) thu được như đơn Pancake, không hỏi mạng Pancake")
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
