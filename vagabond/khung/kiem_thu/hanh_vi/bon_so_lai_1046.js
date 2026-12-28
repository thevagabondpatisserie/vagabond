/* Ca kiểm HÀNH VI v1046: khối Bốn số lãi trên màn Hôm nay của giám đốc.
 *
 * NẠP THẬT 01-khung-app.js, 87-cham-cong.js, 58-crm.js vào DOM giả, mở màn qua scrHomNayGd rồi BẤM.
 * Dữ liệu bịa.
 *
 * Chạy:  node vagabond/khung/kiem_thu/hanh_vi/bon_so_lai_1046.js
 */
'use strict';

var fs = require('fs');
var path = require('path');
var vm = require('vm');
var dg = require('./dom_gia.js');

var BEP = path.resolve(__dirname, '..', '..', '..', 'public', 'js', 'bep');
function doc(t) { return fs.readFileSync(path.join(BEP, t), 'utf8'); }

var dat = 0, hong = 0, noMuon = [];
function la(nhan, duoc, mong) {
  var a = JSON.stringify(duoc), b = JSON.stringify(mong);
  if (a === b) { dat++; console.log('  DAT   ' + nhan); }
  else { hong++; console.log('  HONG  ' + nhan + '\n        duoc ' + a + '\n        mong ' + b); }
}
process.on('unhandledRejection', function (e) { noMuon.push(String(e && e.message || e)); });
async function nghi() { for (var i = 0; i < 30; i++) await new Promise(function (r) { setImmediate(r); }); }

function napApp() {
  var tl = dg.taiLieuGia();
  tl.head = new dg.ElementGia('head');
  var vgb = tl.createElement('div'); vgb.id = 'vgb'; tl.body.appendChild(vgb);
  var goi = [];   /* lời gọi máy chủ: {m, ts} */
  var tra = {};   /* phương thức -> hàm trả */
  var g = {
    console: console, JSON: JSON, Math: Math, Number: Number, String: String, Object: Object, Array: Array,
    Promise: Promise, Error: Error, RegExp: RegExp, parseFloat: parseFloat, parseInt: parseInt, isNaN: isNaN, Date: Date,
    URL: URL, URLSearchParams: URLSearchParams, encodeURIComponent: encodeURIComponent, isFinite: isFinite,
    document: tl, location: { hostname: 'app.vi-du.test', pathname: '/bep', search: '', hash: '', href: 'https://app.vi-du.test/bep' },
    APPNAME: 'Vagabond', history: { state: null, pushState: function () {}, replaceState: function () {}, back: function () {} },
    sessionStorage: { getItem: function () { return null; }, setItem: function () {}, removeItem: function () {} },
    localStorage: { getItem: function () { return null; }, setItem: function () {}, removeItem: function () {} },
    frappe: { session: { user: 'gd@vi-du.test' } },
    requestAnimationFrame: function (f) { f(); },
    setTimeout: function (f) { f(); return 0; }, clearTimeout: function () {}, setInterval: function () { return 0; }, clearInterval: function () {},
    api: function (m, ts) {
      goi.push({ m: m, ts: JSON.parse(JSON.stringify(ts || {})) });
      return Promise.resolve(tra[m] ? tra[m](ts || {}) : {});
    },
  };
  g.window = g;
  g.addEventListener = function () {};
  require('./quyen_vao_gia.cjs')(g); vm.createContext(g);
  vm.runInContext([
    'var root = document.getElementById("vgb");',
    'function h(s) { return String(s == null ? "" : s).replace(/&/g,"&amp;").replace(/</g,"&lt;").replace(/"/g,"&quot;"); }',
    'var __toast = [];',
    'function toast(t) { __toast.push(String(t)); }', 'function sheet() {}', 'function dSkin() {}', 'function vgbCss() {}', 'function busy() {}',
    'function errMsg(e) { return (e && e.message) || ""; }',
    'function confirmSheet() { return Promise.resolve(true); }',
    'async function scrHome() { frame(APPNAME, "<div>trang chu</div>"); }',
  ].join('\n'), g);
  vm.runInContext(doc('00-nen.js').match(/^function dmy\(.*$/m)[0], g);   /* hàm ngày thật của app */
  vm.runInContext(doc('01-khung-app.js'), g, { filename: '01-khung-app.js' });
  vm.runInContext(doc('87-cham-cong.js'), g, { filename: '87-cham-cong.js' });
  vm.runInContext(doc('58-crm.js'), g, { filename: '58-crm.js' });
  return { g: g, tl: tl, goi: goi, tra: tra };
}

function kq(bon) {
  return { luc: '2099-03-01 10:00:00', dau: {}, cho_anh: { tong: 0, ds: [] }, bo_phan: [], chi_phi_ai: {}, suc_khoe: null, bon_so: bon };
}
var BON = { dang_tinh: 0, luc: '2099-03-01 05:10', ds: [
  { ma: 'mon', ten: 'Lãi theo món', mo: 'GVT', chip: 'Tin được 96%', mau: 'g', so: '70,0%', canh: 'còn lại sau tiền nguyên liệu', thanh: [], ghi: 'Cần xem: Bánh <b>Mẫu</b> lãi 28%.' },
  { ma: 'kenh', ten: 'Lãi theo kênh', mo: 'GRABLAI', chip: 'Tạm tính', mau: 'y', so: '', canh: '', thanh: [['Tại quầy', 70, '70,0%'], ['GrabFood', 0, '-10,0%']], ghi: 'Đã trừ phí sàn.' },
  { ma: 'tien', ten: 'Tiền còn đủ chi', mo: 'TCDB', chip: 'Chưa đọc được', mau: 'x', so: '', canh: '', thanh: [], ghi: 'Số này máy đọc hỏng.' }] };
async function mo(bon) {
  var a = napApp();
  a.tra['vagabond.hom_nay_gd.tong_hop'] = function () { return JSON.parse(JSON.stringify(kq(bon))); };
  vm.runInContext('var __go = []; function vgbGo(k) { __go.push(k); }', a.g);
  await a.g.reset(a.g.scrHome);
  a.g.go(a.g.scrHomNayGd); await nghi();
  a.html = a.tl.getElementById('vgb').innerHTML;
  return a;
}

(async function () {
  console.log('v1046 hành vi: khối Bốn số lãi');
  var a = await mo(BON), dong = a.tl.querySelectorAll('[data-hngdso]');
  la('đủ dòng máy chủ trả, đúng thứ tự', dong.map(function (d) { return d.getAttribute('data-hngdso'); }), ['mon', 'kenh', 'tien']);
  la('nằm sau Anh cần quyết, trước Sức khoẻ hệ thống', [a.html.indexOf('Anh cần quyết') < a.html.indexOf('Bốn số lãi'), a.html.indexOf('Bốn số lãi') < a.html.indexOf('Sức khoẻ hệ thống')], [true, true]);
  dong.forEach(function (d) { d.click(); });
  la('bấm số nào mở màn số đó', vm.runInContext('__go', a.g), ['GVT', 'GRABLAI', 'TCDB']);
  la('tên món không thành thẻ HTML', a.html.indexOf('<b>Mẫu') < 0, true);
  la('số âm vẫn hiện chữ', dong[1].textContent.indexOf('-10,0%') >= 0, true);
  la('ghi giờ tính', a.html.indexOf('Máy tính lúc 05:10 ngày 01/03/2099') >= 0, true);

  var b = await mo({ dang_tinh: 1, luc: '', ds: [] });
  la('chưa có số: báo đang tính, không có dòng trống', [b.html.indexOf('Máy đang tính lần đầu') >= 0, b.tl.querySelectorAll('[data-hngdso]').length], [true, 0]);
  var c = await mo(null);
  la('không quyền hoặc đọc hỏng: không có khối, màn vẫn dựng', [c.html.indexOf('Bốn số lãi'), c.html.indexOf('Sức khoẻ hệ thống') > 0], [-1, true]);

  la('không có lời gọi nổ muộn', noMuon, []);
  console.log(dat + ' ca đạt, ' + hong + ' ca hỏng.');
  process.exit(hong ? 1 : 0);
})().catch(function (e) { console.log('NO: ' + (e && e.stack || e)); process.exit(1); });
