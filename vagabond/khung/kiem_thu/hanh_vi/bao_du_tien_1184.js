/* Ca kiểm HÀNH VI v1184: bấm thông báo đơn đủ tiền thì màn Đơn hàng mở đúng đơn, một lần.
 * Nạp thật 01, 12, 15, 63 vào node với DOM giả, chỉ giả biên API. Dữ liệu giả.
 * Chạy:  node vagabond/khung/kiem_thu/hanh_vi/bao_du_tien_1184.js
 */
'use strict';
var fs = require('fs');
var path = require('path');
var vm = require('vm');
var dg = require('./dom_gia.js');
var BEP = path.resolve(__dirname, '..', '..', '..', 'public', 'js', 'bep');
function doc(t) { return fs.readFileSync(path.join(BEP, t), 'utf8'); }
function layHam(src, ten) {
  var dau = src.search(new RegExp('\\n(async )?function ' + ten + '\\('));
  if (dau < 0) throw new Error('Khong thay ham ' + ten);
  dau += 1;
  for (var j = src.indexOf('{', dau), sau = 0; j < src.length; j++) {
    if (src[j] === '{') sau++;
    else if (src[j] === '}' && !--sau) return src.slice(dau, j + 1);
  }
}
var dat = 0, hong = 0, noMuon = [];
function la(nhan, duoc, mong) {
  var a = JSON.stringify(duoc), b = JSON.stringify(mong);
  if (a === b) { dat++; console.log('  DAT   ' + nhan); } else { hong++; console.log('  HONG  ' + nhan + '\n        duoc ' + a + '\n        mong ' + b); }
}
process.on('unhandledRejection', function (e) { noMuon.push(String(e && e.stack || e)); });
async function nghi() { for (var i = 0; i < 40; i++) await new Promise(function (r) { setImmediate(r); }); }

var TEN_NHOM = { xu: 'Cần xử lý', tra: 'Chờ trả tiền', gan: 'Cần phân công', lay: 'Khách tự lấy', dang: 'Đang giao', xong: 'Đã giao', huy: 'Đã huỷ' };
var TT = { xu: 'can_xu', tra: 'cho_tt', gan: 'cho_giao', lay: 'cho_giao', dang: 'cho_giao', xong: 'da_giao', huy: 'da_huy' };
function don(ma, nhom, vdo, them) {
  return Object.assign({ khoa: 'web:' + ma, nguon: 'web', nhan_nguon: 'Web', ma: ma, ngay: '2026-11-20', gio: '9h - 11h', khach: 'Khách ' + ma, sdt: '',
    mon: [{ ma: 'M', ten: 'Bánh A', sl: 1 }], diem: 'TCV', tu_lay: 0, dia_chi: '1 Đường Giả', tt: TT[nhom], nhom: nhom, nhan_tt: 'Chờ giao', mo: 'X', man: 'VD',
    pancake_id: ma, tien: null, ghi_chu: '', thu: 0, loi_chuc: '', sales: '', tre: 0, vdo: vdo ? Object.assign({ name: 'VD-' + ma, trang_thai: 'Chờ giao', kenh: 'Shipper nội bộ', dia_chi: '1 Đường Giả' }, vdo) : undefined }, them || {});
}
function rows() {
  var qr = { don_erp: 'x', o: ['tra', 'gan'] };
  return [don('VGB1', 'tra', {}, Object.assign({}, qr, { don_erp: 'VGB1', con_phut: 30 })), don('VGB2', 'tra', { kenh: 'Khách tự lấy' }, Object.assign({}, qr, { don_erp: 'VGB2', tu_lay: 1 })),
    don('101001', 'gan', {}, { o: ['gan'] }), don('VGB3', 'dang', { shipper: 'giao@vi-du.test' }, { don_erp: 'VGB3', tt: 'cho_tt', o: ['tra', 'dang'] }),
    don('VGB4', 'tra', { trang_thai: 'Chờ khách lấy', diem_pickup: 'TCV' }, { don_erp: 'VGB4', tu_lay: 1, o: ['tra'] }), don('101002', 'xong', {}, { o: ['xong'] })];
}
function kq(ds) {
  return { rows: ds, hom_nay: '2026-11-20', diem_cua_toi: '', cac_diem: [{ ma: 'TCV', ten: '9TCV' }, { ma: 'SALES', ten: '307/1' }], nguon: [{ k: 'web', ten: 'Web' }, { k: 'si', ten: 'Sỉ' }],
    nhom: Object.keys(TEN_NHOM).map(function (k) { return { k: k, ten: TEN_NHOM[k] }; }), an: [], diem_giao_web: '', sua_cai_dat: 0, len_don: 1 };
}

function napApp(vai, rong, tim, nho) {
  var tl = dg.taiLieuGia();
  tl.head = new dg.ElementGia('head');
  var vgb = tl.createElement('div'); vgb.id = 'vgb'; tl.body.appendChild(vgb);
  var a = { goi: [], sheet: [], toast: [], xac: [], dap: {}, dongY: true, ds: rows() };
  var g = {
    console: console, JSON: JSON, Math: Math, Number: Number, String: String, Object: Object, Array: Array, Promise: Promise, Error: Error, RegExp: RegExp,
    parseFloat: parseFloat, parseInt: parseInt, isNaN: isNaN, Date: Date, URL: URL, URLSearchParams: URLSearchParams, encodeURIComponent: encodeURIComponent, isFinite: isFinite,
    document: tl, location: { hostname: 'app.vi-du.test', pathname: tim ? '/quan-ly-don-hang-dat-truoc' : '/bep', search: tim || '', hash: '', href: 'https://app.vi-du.test/bep' }, navigator: {}, innerWidth: rong ? 1366 : 390,
    APPNAME: 'Vagabond', history: { state: null, pushState: function () {}, replaceState: function () {}, back: function () {} },
    sessionStorage: { getItem: function () { return null; }, setItem: function () {}, removeItem: function () {} },
    localStorage: { getItem: function () { return nho || null; }, setItem: function () {}, removeItem: function () {} },
    frappe: { session: { user: 'toi@vi-du.test' } }, requestAnimationFrame: function (f) { f(); },
    setTimeout: function (f) { f(); return 0; }, clearTimeout: function () {}, setInterval: function () { return 0; }, clearInterval: function () {},
    hasRole: function (v) { return vai.indexOf(v) >= 0; },
    toast: function (t) { a.toast.push(String(t)); }, baoTin: function (t) { a.toast.push(String(t)); },
    sheet: function (t, ds, cur, chon) { a.sheet.push({ t: t, ds: ds, chon: chon }); },
    confirmSheet: function (t) { a.xac.push(t); return Promise.resolve(a.dongY); },
    api: function (m, ts) {
      var ten = m.split('.').slice(-2).join('.');
      a.goi.push([ten, JSON.parse(JSON.stringify(ts || {}))]);
      if (ten === 'so_don.danh_sach') return Promise.resolve(JSON.parse(JSON.stringify(kq(a.ds))));
      if (ten === 'van_don.ds_shipper') return Promise.resolve([{ user: 'giao@vi-du.test', ten: 'Người Giao' }]);
      if (ten === 'van_don.ds_diem_pickup') return Promise.resolve([{ ma: 'SALES', ngan: '307/1', nhan: 'Pickup tại 307/1' }, { ma: 'TCV', ngan: '9TCV', nhan: 'Pickup tại 9TCV' }]);
      if (ten === 'van_don.dong_bo_pancake' && a.sauDongBo) a.sauDongBo();
      return Promise.resolve(a.dap[ten] instanceof Error ? Promise.reject(a.dap[ten]) : a.dap[ten] === undefined ? (/danh_sach|chuyen_dang_chay/.test(ten) ? [] : {}) : a.dap[ten]);
    }
  };
  g.window = g; g.addEventListener = function () {};
  vm.createContext(g);
  vm.runInContext([
    'var root = document.getElementById("vgb");',
    'function h(s) { return String(s == null ? "" : s).replace(/&/g,"&amp;").replace(/</g,"&lt;").replace(/>/g,"&gt;").replace(/"/g,"&quot;"); }',
    'function dSkin() {} function vgbCss() {} function busy() {} function errMsg(e) { return (e && e.message) || ""; } function today() { return "2026-11-20"; }',
    'function isSales() { return hasRole("Sales User"); } function srchBox() { return ""; } function dateRow() { return ""; }',
    'async function scrHome() { frame(APPNAME, "<div>trang chu</div>"); }',
  ].concat(['money', 'dmy', 'anhMon', 'vgbChuan', 'vgbKhop', 'addDays'].map(function (x) { return layHam(doc('00-nen.js'), x); }))
    .concat([layHam(doc('09-tinh-tien-quay.js'), 'posChipNut'), layHam(doc('09-tinh-tien-quay.js'), 'locTim'), layHam(doc('09-tinh-tien-quay.js'), 'locHang'), layHam(doc('13-khuyen-mai.js'), 'kmHangChip')]).join('\n'), g);
  vm.runInContext(doc('02-trang-chu.js').match(/^function vgbBoBep\(.*$/m)[0], g);
  ['01-khung-app.js', '12-van-don.js', '15-khuon-danh-sach.js', '63-don-dat-truoc.js'].forEach(function (t) { vm.runInContext(doc(t), g, { filename: t }); });
  /* Màn đi tới: chỉ ghi tên và mã, có ca riêng cho từng màn. */
  vm.runInContext('var __den = []; S.user = "toi@vi-du.test";' + ['scrVdView', 'scrVdGoiXe', 'scrDonSiWebCt', 'scrVdCod', 'scrVdTuyen', 'ddeMoQr', 'scrTaoDonNgoai', 'hoanMoFormDu'].map(function (x) {
    return x + ' = function (a, b) { __den.push([' + JSON.stringify(x) + '].concat([a, b].filter(function (y) { return y !== undefined; }))); };'; }).join('') + ' var bsiMo = "";', g);
  g.hasRole = function (v) { return vai.indexOf(v) >= 0; };
  a.g = g; a.tl = tl;
  a.den = function () { var x = g.__den.slice(); g.__den.length = 0; return JSON.parse(JSON.stringify(x)); };
  a.ghi = function () { var x = a.goi.filter(function (y) { return !/danh_sach|ds_shipper|ds_diem_pickup|dau_chong_nham/.test(y[0]); }); a.goi = []; return x; };
  a.dinh = function () { return vm.runInContext('S.stack[S.stack.length - 1].name', g); };
  a.mo = async function (man) { await g.reset(g.scrHome); g.go(g[man || 'scrSoDonDatTruoc']); await nghi(); a.goi = []; };
  a.the = function (ma) { return tl.querySelectorAll('[data-sddthe]').filter(function (x) { return x.getAttribute('data-sddthe').split(':')[1] === ma; })[0]; };
  a.nut = function (ma) { return a.the(ma).querySelector('[data-sddviec]'); };
  a.bam = async function (x) { x.click(); await nghi(); };
  return a;
}


(async function () {
  var LINK = '?mo=VGB2612GIA1&ngay=2026-11-25';
  function hai() { return [don('VGB2612GIA1', 'gan', {}, { don_erp: 'VGB2612GIA1', ngay: '2026-11-25', diem: 'SALES' }), don('VGB2612GIA12', 'gan', {}, { don_erp: 'VGB2612GIA12', ngay: '2026-11-25' })]; }
  async function mo(rong, tim, ds, nho) {
    var a = napApp(['Sales User'], rong, tim, nho);
    a.ds = ds;
    a.dap['tim_ma_don.tim'] = { ds: [{ ma: 'VGB2612GIA1', nguon: 'Web', ngay: '2026-11-28', khach: 'Khách Giả', khoa: 'VGB2612GIA1', man: '' }] };
    a.dap['don_erp.mo'] = new Error('đơn giả');
    /* Như app thật: __boot về trang chủ trước, vgbApDiaChi đổi địa chỉ và bỏ hết ?mo, ?ngay, rồi màn mới mở (Codex #1188). */
    await a.g.reset(a.g.scrHome); a.g.location.search = ''; a.g.location.pathname = '/bep'; a.g.go(a.g.scrSoDonDatTruoc); await nghi();
    a.xem = function () { return a.goi.filter(function (x) { return x[0] === 'don_erp.mo'; }).map(function (x) { return x[1].ma; }); };
    a.khoang = function () { return a.goi.filter(function (x) { return x[0] === 'so_don.danh_sach'; }).map(function (x) { return [x[1].tu, x[1].den]; }); };
    return a;
  }
  for (var rong of [false, true]) {
    var ten = rong ? 'máy tính: ' : 'điện thoại: ', a = await mo(rong, LINK, hai(), 'TCV');
    la(ten + 'đọc đúng ngày nhận, mở đúng một đơn, không nhầm mã dài hơn', [a.khoang(), a.xem()], [[['2026-11-25', '2026-11-25']], ['VGB2612GIA1']]);
    la(ten + 'đơn của điểm khác với điểm đã nhớ vẫn hiện ngay trong danh sách', [!!a.the('VGB2612GIA1'), !!a.tl.querySelector('[data-sddngoai]')], [true, false]);
    a.goi = []; a.tl.querySelectorAll('.sh').forEach(function (x) { x.remove(); });
    a.g.sdd.mo = ''; a.g.go(a.g.scrSoDonDatTruoc, true); await nghi();
    la(ten + 'vẽ lại thì không tự mở nữa', a.xem(), []);
    a = await mo(rong, LINK, []);
    la(ten + 'đơn đã dời ngày: không mở nhầm, tự tìm ở mọi ngày, có nút sang đúng ngày', [a.xem(), a.goi.filter(function (x) { return x[0] === 'tim_ma_don.tim'; }).map(function (x) { return x[1].ma; }), /Xem đơn ngày 28\/11\/2026/.test(a.tl.querySelector('[data-sddxa]').textContent)], [[], ['VGB2612GIA1'], true]);
    a = await mo(rong, '', rows());
    la(ten + 'mở màn như thường thì không đổi gì', [a.xem(), a.g.sdd.tim, a.g.sdd.ngay], [[], '', 'hom_nay']);
    a = await mo(rong, '?mo=VGB2612GIA1&ngay=x%22y', hai());
    la(ten + 'ngày lạ thì bỏ ngày, vẫn mở đơn', [a.khoang(), a.xem()], [[['', '']], ['VGB2612GIA1']]);
  }
  la('không có lời gọi nổ muộn', noMuon, []);
  console.log('\n' + dat + ' dat, ' + hong + ' hong');
  process.exit(hong ? 1 : 0);
})().catch(function (e) { console.log('NO: ' + (e && e.stack || e)); process.exit(1); });
