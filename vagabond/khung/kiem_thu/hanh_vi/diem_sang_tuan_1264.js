/* Ca kiểm HÀNH VI: khối Điểm sáng trong tuần trên màn Hôm nay của giám đốc.
 *
 * NẠP THẬT 01-khung-app.js, 87-cham-cong.js, 58-crm.js vào DOM giả, mở màn qua scrHomNayGd rồi BẤM.
 * Dữ liệu bịa.
 *
 * Chạy:  node vagabond/khung/kiem_thu/hanh_vi/diem_sang_tuan_1264.js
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
  vm.runInContext(doc('00-nen.js').match(/^function money\(.*$/m)[0], g);
  vm.runInContext(doc('01-khung-app.js'), g, { filename: '01-khung-app.js' });
  vm.runInContext(doc('87-cham-cong.js'), g, { filename: '87-cham-cong.js' });
  vm.runInContext(doc('58-crm.js'), g, { filename: '58-crm.js' });
  return { g: g, tl: tl, goi: goi, tra: tra };
}

dg.ElementGia.prototype.scrollIntoView = function () {};
var KB = require('../../../../cong_cu/ui_b/kich_ban_1264_diem_sang_tuan.cjs');
function lay(ten) { return KB.filter(function (k) { return k.ten === ten; })[0].du_lieu['vagabond.hom_nay_gd.tong_hop'].message; }
async function mo(m) {
  var a = napApp();
  a.tra['vagabond.hom_nay_gd.tong_hop'] = function () { return JSON.parse(JSON.stringify(m)); };
  await a.g.reset(a.g.scrHome);
  a.g.go(a.g.scrHomNayGd); await nghi();
  a.html = function () { return a.tl.getElementById('vgb').innerHTML; };
  a.khoi = function () { return a.tl.getElementById('hngdDst').innerHTML; };
  return a;
}
(async function () {
  var a = await mo(lay('pho')), x = a.html();
  la('thứ Sáu: đứng trước Anh cần quyết', [x.indexOf('data-bct="pho"') > 0, x.indexOf('data-bct') < x.indexOf('Anh cần quyết')], [true, true]);
  la('chưa mở thì chưa có phần thân', x.indexOf('Bánh tăng mạnh nhất') < 0, true);
  a.tl.querySelectorAll('[data-dstmo]')[0].click(); x = a.khoi();
  la('bấm Xem cả tuần: đủ các phần', ['Bánh tăng mạnh nhất', 'Khách khen, khách quay lại', 'Bánh tới tay khách', 'Đội mình làm được', 'Nhìn lại', 'Thu gọn', '1.200'].filter(function (t) { return x.indexOf(t) < 0; }), []);
  a.tl.querySelectorAll('[data-dstmo]')[0].click(); x = a.khoi();
  la('bấm Thu gọn: về bìa', [x.indexOf('Nhìn lại') < 0, x.indexOf('Xem cả tuần') > 0], [true, true]);
  x = (await mo(lay('ngay-khac'))).html();
  la('ngày khác: nhường chỗ cho Anh cần quyết, trước Phòng Sales', [x.indexOf('Anh cần quyết') < x.indexOf('data-bct'), x.indexOf('data-bct') < x.indexOf('hngdSales')], [true, true]);
  var it = await mo(lay('it')); it.tl.querySelectorAll('[data-dstmo]')[0].click(); x = it.khoi();
  la('phần không có số thì bỏ, không khoe trả lời đủ', ['Bánh tăng mạnh nhất', 'Bánh tới tay khách', 'đều đã được trả lời', 'việc trong ca', 'Khách viết trên Google', 'undefined', 'NaN'].filter(function (t) { return x.indexOf(t) >= 0; }), []);
  var m = lay('ca-tuan'), n = JSON.parse(JSON.stringify(m)); n.diem_sang.khen = '<img src=x onerror=1>'; n.diem_sang.banh[0].ten = '<b>Mẫu';
  var c = await mo(n); c.tl.querySelectorAll('[data-dstmo]')[0].click();
  la('chữ khách, tên bánh không thành thẻ HTML', [c.khoi().indexOf('<img src=x') < 0, c.khoi().indexOf('<b>Mẫu') < 0, c.khoi().indexOf('&lt;b>Mẫu') > 0], [true, true, true]);
  n.diem_sang = null; la('không có số: màn vẫn dựng, không có khối', [(await mo(n)).html().indexOf('data-bct') < 0, (await mo(n)).html().indexOf('Anh cần quyết') > 0], [true, true]);
  n.diem_sang = { dang_tinh: 1 }; la('đang tính lần đầu', (await mo(n)).html().indexOf('Máy đang tính lần đầu') > 0, true);

  /* Bảy ngày bán kiểu gì hành tinh, vành, nhãn cũng không đè nhau và không lọt ra ngoài. */
  var cho = a.g.DST_BUT.cho, xau = [], hat = 7;
  function ng() { hat = (hat * 16807) % 2147483647; return hat / 2147483647; }
  for (var l = 0; l < 400; l++) {
    var so = [0, 0, 0, 0, 0, 0, 0].map(function () { return l % 4 === 0 ? 60 + ng() : l % 4 === 1 ? ng() * ng() * 300 : l % 4 === 2 ? (ng() < .4 ? 0 : 50 + ng() * 40) : ng() * 100; });
    if (l === 0) so = [5, 5, 5, 5, 5, 5, 5];
    if (Math.max.apply(0, so) <= 0) continue;
    var dinh = so.indexOf(Math.max.apply(0, so)), r = cho(so.map(function (t) { return { t: t }; }), dinh);
    r.p.forEach(function (p, i) {
      var nua = Math.max(31, i === dinh ? p.r + 23 : p.r);
      if (p.x - nua < 0 || p.x + nua > 358 || p.y - p.r < 0 || p.y + p.r + 24 > r.cao) xau.push('ngoài ' + so);
      r.p.forEach(function (q, j) {
        if (j <= i) return;
        var nq = Math.max(31, j === dinh ? q.r + 23 : q.r);
        if (Math.abs(p.x - q.x) < nua + nq && p.y - p.r < q.y + q.r + 24 && q.y - q.r < p.y + p.r + 24) xau.push('đè ' + so);
      });
    });
  }
  la('400 tuần ngẫu nhiên', xau.slice(0, 3), []);
  la('không có lời gọi nổ muộn', noMuon, []);
  console.log(dat + ' ca đạt, ' + hong + ' ca hỏng.');
  process.exit(hong ? 1 : 0);
})().catch(function (e) { console.log('NO: ' + (e && e.stack || e)); process.exit(1); });
