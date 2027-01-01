/* v1365: chạy THẬT các hàm combo của thẻ Tạo đơn trong 97-hop-thu.js.   node combo_tao_don_1365.js   in JSON */
'use strict';
var fs = require('fs'), path = require('path'), vm = require('vm');
var src = fs.readFileSync(path.resolve(__dirname, '..', '..', '..', 'public', 'js', 'bep', '97-hop-thu.js'), 'utf8');
var dau = src.indexOf('function htkComboCung('), cuoi = src.indexOf('/* v1255: lên đơn hộ quán sỉ');
if (dau < 0 || cuoi < dau) throw new Error('Không thấy khối combo');
var ctx = { money: function (n) { return String(n).replace(/\B(?=(\d{3})+(?!\d))/g, '.'); }, h: function (s) { return String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;'); },
  htkIc: function () { return ''; }, anhMon: function () { return ''; }, htkTt: function () { return ''; }, comboMoTa: function () { return ''; } };
vm.createContext(ctx);
vm.runInContext(src.slice(dau, cuoi), ctx);
function m(x) { return { item_code: x, ten_mon: 'Vị ' + x, so_luong: 4, gia_goc: 160000 }; }
var cb = { name: 'CB1', ten: 'Combo <img>', nhom_ds: [{ ten: 'Vị', mon: [m('A'), m('B'), m('D')] }], bat_buoc: [] };
function chon() { return [].map.call(arguments, function (x) { return { nhom: 'Vị', item_code: x }; }); }
function xem(p) { return [p.mon.map(function (x) { return [x.ma, x.sl]; }), p.combo.map(function (c) { return c.so_bo; })]; }
var ra = {}, p = { mon: [{ ma: 'A', sl: 1, gia: 160000 }] };
ctx.htkThemCombo(p, cb, chon('A', 'B')); ra.them = xem(p);
ctx.htkThemCombo(p, cb, chon('B', 'A')); ctx.htkThemCombo(p, cb, chon('A', 'D')); ra.hai = xem(p);
ctx.htkBoCombo(p, 0); ra.bo = xem(p);
var q = { mon: [] }, o = { style: {} }, kb = { querySelector: function () { return o; } };
ctx.htkThemCombo(q, cb, chon('A', 'B'));
ra.chu = [ctx.htkComboChu(q.combo[0])];
function may(x) { ctx.htkComboTuMay(kb, q, { combo: [Object.assign({ ma: 'CB1', so_bo: 1, chon: chon('B', 'A') }, x)] }); ra.chu.push(o.textContent); }
may({ giam: 140000 }); may({ giam: 0, loi: 'đơn còn thiếu 1 Vị B' });
var z = { mon: [{ ma: 'A', sl: 1, qua: 1 }] };
ctx.htkThemCombo(z, cb, chon('A', 'B')); ra.qua = z.mon.map(function (x) { return [x.ma, x.sl, +x.qua || 0]; });
ra.html = ctx.htkComboHtml(q.combo, 0); ra.khoa = ctx.htkComboHtml(q.combo, 1);
/* Bảng chọn vị của quầy dùng chung: nói đúng nơi nhận món, bấm đủ vị mới trả về. */
var nguon = fs.readFileSync(path.resolve(__dirname, '..', '..', '..', 'public', 'js', 'bep', '17-cai-dat.js'), 'utf8');
var d1 = nguon.indexOf('function posSheetChonCombo('), d2 = nguon.indexOf('\nfunction ', d1 + 10);
function bang(vao) {
  var nut = {}, hop = null;
  function o() { return { style: {}, appendChild: function () {}, remove: function () {}, querySelector: function (s) { return nut[s] = nut[s] || {}; },
    querySelectorAll: function () { return (String(this.innerHTML).match(/data-cbm="\d+"/g) || []).map(function (x, i) { return nut['m' + i] = { getAttribute: function (k) { return k === 'data-cbg' ? '0' : String(i); } }; }); } }; }
  var c2 = { h: ctx.h, money: ctx.money, num: String, anhMon: function (a) { return '[anh ' + a + ']'; }, toast: function () {}, document: { createElement: function () { return hop = o(); }, body: o() } };
  vm.createContext(c2); vm.runInContext(nguon.slice(d1, d2), c2);
  var kq = null, cho = Object.assign({}, cb, { nhom_ds: [{ ten: 'Vị', toi_thieu: 2, toi_da: 2, mon: [Object.assign(m('A'), { anh: 'a.jpg' }), m('B'), m('D')] }] });
  c2.posSheetChonCombo(cho, function (x) { kq = x; }, vao);
  nut['#cbcOk'].onclick(); var som = kq; nut.m0.onclick(); nut.m2.onclick();
  var html = hop.innerHTML; nut['#cbcOk'].onclick();
  return [html.indexOf('thêm vào ' + (vao || 'hoá đơn') + '<') > 0, html.indexOf('function') < 0, html.indexOf('[anh a.jpg]') > 0, som, kq.map(function (x) { return x.item_code; })];
}
ra.bang = [bang('đơn'), bang()];
console.log(JSON.stringify(ra));
