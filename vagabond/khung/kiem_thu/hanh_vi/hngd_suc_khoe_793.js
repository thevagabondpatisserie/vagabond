/* Ca kiểm HÀNH VI #793 (Codex #798 vòng 2): mục Sức khoẻ hệ thống trên màn Hôm nay của giám đốc.
 *
 * NẠP THẬT vào node với DOM giả (dom_gia.js):
 *   - TOÀN BỘ 01-khung-app.js (frame, go, reset, vgbManNay);
 *   - TOÀN BỘ 87-cham-cong.js (ccChip, ccCho, ccLoi dùng chung);
 *   - TOÀN BỘ 58-crm.js (scrHomNayGd, hngdVe, hngdSucKhoe, hngdBam, hngdDaXem).
 * Đi đúng đường người dùng: mở màn qua scrHomNayGd, máy chủ giả trả tong_hop có 60 sự cố, đếm
 * dòng trên cây DOM thật của màn, rồi BẤM nút Đã xem bằng sự kiện click thật (qua hngdBam).
 *
 * Chạy:  node vagabond/khung/kiem_thu/hanh_vi/hngd_suc_khoe_793.js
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

function suCo(n) {
  var ds = [];
  for (var i = 0; i < n; i++) {
    ds.push({ khoa: 'tac_vu_nen-' + i, ten: 'Tác vụ nền theo lịch', pham_vi: 'ca793.viec_' + i, tt: 'cu', chu_tt: 'Số liệu cũ',
      muc: i === 0 ? 3 : 2, chu_muc: i === 0 ? 'Ảnh hưởng bán hàng, tiền' : 'Ảnh hưởng bộ phận', bo_phan: 'Hệ thống', so: 1,
      anh_huong: 'Một việc tự động không chạy đúng lịch.', hanh_dong: 'Báo kỹ thuật.', mo: '', thanh_cong: '', ton: '1 giờ',
      tai_phat: 0, moi: 1 });
  }
  return { tong: 'r', chip: 'Sự cố nặng', may_kiem: 'on', chu_may_kiem: 'Bình thường', lan_quet: '10:00 01/03', quet_cach: '5 phút',
    su_co: ds, chua_kiem: [], da_dong_24h: 0, so_moi: n };
}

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

/* Dòng sự cố trên màn: phần tử có "Mã cho kỹ thuật: ca793.viec_N". */
function dongSuCo(goc) {
  return goc.querySelectorAll('div').filter(function (d) {
    return /^Mã cho kỹ thuật: ca793\.viec_\d+$/.test(d.textContent || '');
  });
}
function trongDetails(el) {
  for (var p = el.parentNode; p; p = p.parentNode) if (p.tagName && String(p.tagName).toLowerCase() === 'details') return true;
  return false;
}

(async function () {
  console.log('#793 hành vi: Sức khoẻ hệ thống trên Hôm nay của giám đốc (nạp cả màn)');
  var a = napApp();
  var sk = suCo(60);
  a.tra['vagabond.hom_nay_gd.tong_hop'] = function () {
    return { luc: '2099-03-01 10:00:00', dau: {}, cho_anh: { tong: 0, ds: [] }, bo_phan: [], chi_phi_ai: {}, suc_khoe: sk };
  };
  a.tra['vagabond.suc_khoe.da_xem'] = function () {
    var moi = JSON.parse(JSON.stringify(sk));
    moi.su_co.forEach(function (x) { x.moi = 0; }); moi.so_moi = 0;
    return moi;
  };
  await a.g.reset(a.g.scrHome);
  a.g.go(a.g.scrHomNayGd); await nghi();
  var dong = dongSuCo(a.tl);
  la('màn dựng đủ 60 dòng (bấm mới mở)', dong.length, 60);
  la('ngoài phần thu gọn chỉ 3 dòng', dong.filter(function (d) { return !trongDetails(d); }).length, 3);
  var tom = a.tl.querySelectorAll('summary').map(function (s) { return s.textContent; });
  dung('có dòng đếm "và 57 sự cố nữa"', tom.indexOf('và 57 sự cố nữa') >= 0, tom);
  la('dòng nặng nhất nằm ngoài phần thu gọn', dong.filter(function (d) { return !trongDetails(d); })[0].textContent, 'Mã cho kỹ thuật: ca793.viec_0');
  var nut = a.tl.querySelector('[data-hngdxem]');
  dung('có nút Đã xem', !!nut);
  var html = a.tl.getElementById('vgb').innerHTML;
  dung('nút Đã xem đứng trên danh sách sự cố', html.indexOf('data-hngdxem') >= 0 && html.indexOf('data-hngdxem') < html.indexOf('ca793.viec_0'));
  dung('khối Bộ phận vẫn nằm dưới mục Sức khoẻ', html.indexOf('ca793.viec_0') < html.indexOf('id="hngdBp"'));

  /* Bấm Đã xem bằng sự kiện click thật: đi qua hngdBam gắn trên khung màn. */
  nut.click(); await nghi();
  la('bấm Đã xem gọi đúng cửa máy chủ', a.goi.filter(function (x) { return x.m === 'vagabond.suc_khoe.da_xem'; }).length, 1);
  la('màn vẽ lại: hết nút Đã xem', !!a.tl.querySelector('[data-hngdxem]'), false);
  la('vẫn đủ 60 dòng, vẫn thu gọn', [dongSuCo(a.tl).length, dongSuCo(a.tl).filter(function (d) { return !trongDetails(d); }).length], [60, 3]);
  la('báo đã xem', vm.runInContext('__toast', a.g).slice(-1), ['Đã xem các sự cố mới']);

  /* Ít sự cố: bày hết, không có dòng đếm. */
  var b = napApp();
  var sk2 = suCo(2);
  b.tra['vagabond.hom_nay_gd.tong_hop'] = function () {
    return { luc: '2099-03-01 10:00:00', dau: {}, cho_anh: { tong: 0, ds: [] }, bo_phan: [], chi_phi_ai: {}, suc_khoe: sk2 };
  };
  await b.g.reset(b.g.scrHome);
  b.g.go(b.g.scrHomNayGd); await nghi();
  la('2 sự cố: bày hết, không thu gọn', [dongSuCo(b.tl).length, dongSuCo(b.tl).filter(function (d) { return trongDetails(d); }).length], [2, 0]);

  /* v1229: chỉ còn lỗi kỹ thuật: không dòng nào đứng ngoài phần thu gọn, câu đầu nói không cần người làm. */
  var c = napApp();
  var sk3 = suCo(2);
  sk3.ky_thuat = sk3.su_co.map(function (x, i) { return Object.assign({}, x, { tt: i ? 'theo_doi' : 'ky_thuat', chu_tt: i ? 'Chưa lặp lại' : 'Kỹ thuật xử lý', moi: 0 }); });
  sk3.su_co = []; sk3.so_moi = 0;
  c.tra['vagabond.hom_nay_gd.tong_hop'] = function () {
    return { luc: '2099-03-01 10:00:00', dau: {}, cho_anh: { tong: 0, ds: [] }, bo_phan: [], chi_phi_ai: {}, suc_khoe: sk3 };
  };
  await c.g.reset(c.g.scrHome);
  c.g.go(c.g.scrHomNayGd); await nghi();
  la('lỗi kỹ thuật: đủ dòng, tất cả nằm trong phần thu gọn', [dongSuCo(c.tl).length, dongSuCo(c.tl).filter(trongDetails).length], [2, 2]);
  var chu = c.tl.getElementById('vgb').innerHTML;
  dung('nói không có sự cố cần người làm, có dòng đếm', chu.indexOf('Không có sự cố nào cần người làm') >= 0 && chu.indexOf('2 lỗi kỹ thuật máy đang theo dõi, không cần ai làm gì') >= 0);

  la('không có lời gọi nổ muộn', noMuon, []);
  console.log(dat + ' ca đạt, ' + hong + ' ca hỏng.');
  process.exit(hong ? 1 : 0);
})().catch(function (e) { console.log('NO: ' + (e && e.stack || e)); process.exit(1); });

function dung(nhan, dk, them) { la(nhan + (dk ? '' : ' ' + JSON.stringify(them || '')), !!dk, true); }
