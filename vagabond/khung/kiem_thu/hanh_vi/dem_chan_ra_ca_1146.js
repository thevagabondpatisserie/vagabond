/* v1146: phiếu Đếm hôm nay nằm trong thẻ Việc của ca, chưa đếm xong thì nút Ra ca khoá (anh Việt 28/12/2026).
 * Nạp THẬT 87-cham-cong.js, 94-nhan-su-them.js. Chạy: node vagabond/khung/kiem_thu/hanh_vi/dem_chan_ra_ca_1146.js */
'use strict';

var fs = require('fs');
var path = require('path');
var vm = require('vm');

var GOC = path.resolve(__dirname, '..', '..', '..', '..');
function doc(t) { return fs.readFileSync(path.join(GOC, 'vagabond', 'public', 'js', 'bep', t), 'utf8'); }

function moi() {
  var ra = { toast: [], go: [] };
  var g = {
    ra: ra, console: console, Promise: Promise, JSON: JSON, Math: Math, Date: Date, String: String, Object: Object, Number: Number,
    h: function (s) { return (s == null ? '' : String(s)).replace(/[&<>"']/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]; }); },
    money: function (n) { return String(Math.round(n || 0)).replace(/\B(?=(\d{3})+(?!\d))/g, '.'); },
    posChipNut: function (attr, chu, dang, x, mau) { return '<button type="button" ' + attr + ' data-dang="' + (dang ? 1 : 0) + '" style="color:' + mau + '">' + g.h(chu) + '</button>'; },
    frame: function (t, html, opt) { ra.t = t; ra.html = html; ra.footer = (opt || {}).footer || ''; return { querySelector: function () { return null; } }; },
    toast: function (m) { ra.toast.push(m); },
    go: function (f) { ra.go.push(f); },
    coQuyenCaiDatNs: function () { return false; }, hasRole: function () { return false; },
    document: { querySelector: function () { return null; }, getElementById: function () { return null; } },
    setTimeout: setTimeout, navigator: {}, localStorage: { getItem: function () { return ''; }, setItem: function () {} }
  };
  vm.createContext(g); require('./loc_gon_that.js')(g);
  vm.runInContext(doc('87-cham-cong.js'), g, { filename: '87-cham-cong.js' });
  vm.runInContext(doc('94-nhan-su-them.js'), g, { filename: '94-nhan-su-them.js' });
  return g;
}

var ket = { dat: 0, hong: 0 };
function dung(mo, dk) { if (!dk) throw new Error(mo); }
function ca(ten, ham) {
  try { ham(); ket.dat++; console.log('  DAT   ' + ten); }
  catch (e) { ket.hong++; console.log('  HONG  ' + ten + '\n        ' + e.message); }
}

var KHO = 'Pastry - Nguyên liệu - TV';
function dongDem(xong) {
  return { ma: 'dem:' + KHO, dem: 1, kho: KHO, ten: 'Đếm 10 món Bếp Pastry', han: '', phu: xong ? 'Đã chốt phiếu' : 'Đã đếm 3/10 món', bang_chung: '',
    tt: xong ? 'Xong' : 'Chưa làm', k: xong ? 'xong' : 'chua', chu: xong ? 'Đã đếm' : 'Chưa xong', mau: xong ? 'g' : 'y', ai_xong: '', ly_do: '', chan_ra: 1, duoc_xong: 0, chung: 1 };
}
function ve(ds, them) {
  var g = moi();
  g.ccKq = { co_ho_so: 1, dong_y: { anh: 1, vi_tri: 1, thiet_bi: 1 }, nut: { viec: 'ra', chu: 'Ra ca' }, bay_gio: '2026-12-28 13:58',
    ca: { ma: 'LC-1', ten_ca: 'Pastry ca 1', gio: '05:00 - 14:00', ten_ngay: 'Hôm nay', vao: '04:58', diem: '' }, dk: [], chan: '', gan_day: [],
    viec: Object.assign({ ds: ds, xong: 0, tong: ds.length, con_chan: 1, cau_chan: 'x', chan_bat: 1 }, them || {}) };
  g.ccVe();
  return g;
}
ca('chưa đếm: nút khoá, ghi Còn 1 việc, thẻ nói đã đếm mấy món và cách làm', function () {
  var t = ve([dongDem(0)]).ra.html;
  dung('nút khoá', /data-cccham="1"[^>]*aria-disabled="true"/.test(t) && t.indexOf('Còn 1 việc') >= 0);
  dung('dòng đếm, không có chữ Hạn', t.indexOf('Đã đếm 3/10 món') >= 0 && t.indexOf('Hạn ') < 0);
  dung('lời dặn', t.indexOf('bấm Chốt phiếu. Chưa đếm xong thì chưa Ra ca được.') >= 0);
  dung('không mời Không làm được khi chỉ có việc đếm', t.indexOf('Không làm được') < 0);
});
ca('đếm xong: nút mở, không còn lời dặn chặn', function () {
  var t = ve([dongDem(1)], { con_chan: 0, chan_bat: 0, xong: 1 }).ra.html;
  dung('nút mở', !/aria-disabled="true"/.test(t));
  dung('chữ', t.indexOf('Đã chốt phiếu') >= 0 && t.indexOf('chưa Ra ca được') < 0);
});
ca('bấm việc đếm thì mở phiếu của đúng kho, không ra hộp Đã xong hay Không làm được', function () {
  [0, 1].forEach(function (x) {
    var g = ve([dongDem(x)]), mo = [], hop = 0;
    g.kkMoHomNay = function (k) { mo.push(k); }; g.hopKhung = function () { hop++; return { box: {}, ov: {} }; };
    g.ccMoViec('dem:' + KHO);
    dung('mở phiếu', mo.length === 1 && mo[0] === KHO && hop === 0);
  });
});
console.log((ket.hong ? 'HONG ' : 'PASS ') + ket.dat + '/' + (ket.dat + ket.hong));
process.exit(ket.hong ? 1 : 0);
