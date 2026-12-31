/* Ca kiểm HÀNH VI v1306: khối Anh cần quyết và đề xuất hành động trên Hôm nay của giám đốc. Nạp thật cả màn như
 * hngd_suc_khoe_793.js, mở qua scrHomNayGd, bấm bằng sự kiện click. Dữ liệu giả.
 * Chạy:  node vagabond/khung/kiem_thu/hanh_vi/hngd_can_quyet_1306.js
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
  vm.runInContext(doc('01-khung-app.js'), g, { filename: '01-khung-app.js' });
  vm.runInContext(doc('87-cham-cong.js'), g, { filename: '87-cham-cong.js' });
  vm.runInContext(doc('58-crm.js'), g, { filename: '58-crm.js' });
  return { g: g, tl: tl, goi: goi, tra: tra };
}

function trongDetails(el) {
  for (var p = el.parentNode; p; p = p.parentNode) if (p.tagName && String(p.tagName).toLowerCase() === 'details') return true;
  return false;
}

(async function () {
  var a = napApp();
  var viec = [{ kieu: 'ra', loai: 'ho_so_tt', ma: '', so: 4, phu: '4 hồ sơ thanh toán duyệt được', tien: 4000, nhan_tt: 'Nên duyệt', de_xuat: 'Duyệt một lần cả nhóm.' }];
  for (var i = 1; i < 7; i++) viec.push({ loai: 'ho_so_tt', ma: 'HS' + i, phu: 'Nhà cung cấp ' + i, nhom: 'Chờ giám đốc', ngay: '2099-03-01', tien: 100, nhan_tt: 'Cần xem', de_xuat: 'Xem lý do ' + i + '.' });
  var kq = { luc: '2099-03-01 10:00:00', dau: { cho_anh: 7 }, cho_anh: { ds: viec, tong: 7, hien: 5, khac: 12, khac_ai: ['Kế toán', 'Thu mua'] }, chi_phi_ai: {},
    bo_phan: [{ ma: 'sales', ten: 'Sales / Quầy', mau: 'r', chip: 'Đang vướng', dong: [
      { ma: 'chat', ten: 'Chat', chu: '6', mo: 'HTK', mau: 'r', de_xuat: 'Sales trả lời chat <b>.' }, { ma: 'don_treo', ten: 'Đơn treo', chu: '0', mo: 'DTREO', mau: 'g', de_xuat: '' },
      { ma: 'dat_ban', ten: 'Đặt bàn', chu: 'Chưa đọc được', mo: 'DATBAN', mau: 'x', de_xuat: '' }] }] };
  a.tra['vagabond.hom_nay_gd.tong_hop'] = function () { return kq; };
  vm.runInContext('var __mo = []; function scrRaHoSo() { __mo.push("ra"); } function vclMo(x) { __mo.push(x.ma); } function dmy(s) { return s; } function money(s) { return String(s); }', a.g);
  await a.g.reset(a.g.scrHome); a.g.go(a.g.scrHomNayGd); await nghi();
  var dong = a.tl.querySelectorAll('[data-hngdvcl]');
  la('đủ 7 dòng, 5 dòng nằm ngoài', [dong.length, dong.filter(function (x) { return !trongDetails(x); }).length], [7, 5]);
  var tom = a.tl.querySelectorAll('summary').map(function (s) { return s.textContent; });
  la('nút mở phần còn lại', [tom.indexOf('Xem 2 việc còn lại') >= 0, tom.indexOf('1 mục đang ổn') >= 0], [true, true]);
  la('mỗi việc một câu Nên làm, cộng một dòng bộ phận đỏ', a.tl.querySelectorAll('.hngdnen').length, 8);
  var html = a.tl.getElementById('vgb').innerHTML;
  la('việc bên khác chỉ còn một câu', html.indexOf('12 việc khác đang chờ Kế toán, Thu mua, anh không cần bấm') >= 0, true);
  la('câu đề xuất được thoát ký tự', html.indexOf('chat <b>.') < 0, true);
  la('dòng chưa đọc được không bị thu vào mục ổn', a.tl.querySelectorAll('[data-hngdgo="DATBAN"]').filter(trongDetails).length, 0);
  dong[6].click(); await nghi();
  la('bấm dòng trong phần thu gọn mở đúng phiếu', vm.runInContext('__mo', a.g), ['HS6']);
  var cuon = [];
  a.tl.getElementById('hngdCa').scrollIntoView = function () { cuon.push('ca'); };
  a.tl.getElementById('hngdBp').scrollIntoView = function () { cuon.push('bp'); };
  a.tl.querySelectorAll('[data-hngdcuon]').forEach(function (x) { x.click(); }); await nghi();
  la('hai ô đầu màn cuộn đúng khối', cuon, ['ca', 'bp']);
  a.tl.querySelectorAll('[data-hngdvcl]')[0].click(); await nghi();
  la('bấm nhóm mở Rà hồ sơ chờ duyệt', vm.runInContext('__mo', a.g).slice(-1), ['ra']);

  var b = napApp();
  b.tra['vagabond.hom_nay_gd.tong_hop'] = function () { return { luc: '', dau: {}, cho_anh: { ds: [], tong: 0, hien: 5, khac: 2, khac_ai: ['Kế toán'] }, bo_phan: [], chi_phi_ai: {} }; };
  await b.g.reset(b.g.scrHome); b.g.go(b.g.scrHomNayGd); await nghi();
  var h2 = b.tl.getElementById('vgb').innerHTML;
  la('không việc nào của mình', [h2.indexOf('Không có việc nào đang chờ anh quyết') >= 0, h2.indexOf('2 việc khác đang chờ Kế toán') >= 0], [true, true]);
  la('không có lời gọi nổ muộn', noMuon, []);
  console.log(dat + ' ca đạt, ' + hong + ' ca hỏng.');
  process.exit(hong ? 1 : 0);
})().catch(function (e) { console.log('NO: ' + (e && e.stack || e)); process.exit(1); });
