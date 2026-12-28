/* Ca kiểm HÀNH VI v1159 (anh Việt chuyển lời Sales 28/12/2026): ô Cần phân công gồm cả đơn chưa trả tiền.
 * Nạp thật 01, 12, 15, 63 vào node với DOM giả, chỉ giả biên API. Dữ liệu giả.
 * Chạy:  node vagabond/khung/kiem_thu/hanh_vi/can_phan_cong_1159.js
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

function napApp(vai, rong) {
  var tl = dg.taiLieuGia();
  tl.head = new dg.ElementGia('head');
  var vgb = tl.createElement('div'); vgb.id = 'vgb'; tl.body.appendChild(vgb);
  var a = { goi: [], sheet: [], toast: [], xac: [], dap: {}, dongY: true, ds: rows() };
  var g = {
    console: console, JSON: JSON, Math: Math, Number: Number, String: String, Object: Object, Array: Array, Promise: Promise, Error: Error, RegExp: RegExp,
    parseFloat: parseFloat, parseInt: parseInt, isNaN: isNaN, Date: Date, URL: URL, URLSearchParams: URLSearchParams, encodeURIComponent: encodeURIComponent, isFinite: isFinite,
    document: tl, location: { hostname: 'app.vi-du.test', pathname: '/bep', search: '', hash: '', href: 'https://app.vi-du.test/bep' }, navigator: {}, innerWidth: rong ? 1366 : 390,
    APPNAME: 'Vagabond', history: { state: null, pushState: function () {}, replaceState: function () {}, back: function () {} },
    sessionStorage: { getItem: function () { return null; }, setItem: function () {}, removeItem: function () {} },
    localStorage: { getItem: function () { return null; }, setItem: function () {}, removeItem: function () {} },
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
  ['01-khung-app.js', '12-van-don.js', '15-khuon-danh-sach.js', '63-don-dat-truoc.js'].forEach(function (t) { vm.runInContext(doc(t), g, { filename: t }); });
  var homeCu = g.scrHome; require('./quyen_o_that.cjs')(g); g.scrHome = homeCu;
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
  var a = napApp(['Sales User']), so = function (k) { return Number(a.tl.querySelector('[data-sddso="' + k + '"]').querySelector('b').textContent); };
  var thay = function () { return a.tl.querySelectorAll('[data-sddthe]').map(function (x) { return x.getAttribute('data-sddthe').split(':')[1]; }); };
  var nut = function (ma) { return a.the(ma).querySelectorAll('[data-sddviec]').map(function (x) { return x.textContent; }); };
  await a.mo();
  la('đếm: đơn thiếu cả hai việc ở cả hai ô', ['xu', 'tra', 'gan', 'lay', 'dang', 'xong'].map(so), [0, 4, 3, 0, 1, 1]);
  la('đơn còn phải làm không đếm lặp', [a.tl.querySelector('[data-sddcon]').textContent, /3 đơn chưa trả tiền được đếm ở hai ô/.test(a.tl.querySelector('[data-sddhaio]').textContent)], ['5 đơn còn phải làm', true]);
  la('chưa trả, chưa phân công: hai nút', [nut('VGB1'), nut('VGB2')], [['Mã QR', 'Phân công giao hàng'], ['Mã QR', 'Phân công giao hàng']]);
  la('đã trả, đã phân công', [nut('101001'), nut('VGB3'), nut('VGB4')], [['Phân công giao hàng'], ['Gửi lại mã QR'], ['Gửi lại mã QR']]);
  la('đang giao mà chưa trả thì nói rõ', ['VGB3', 'VGB1', '101001'].map(function (m) { return /Khách chưa trả tiền/.test(a.the(m).textContent); }), [true, false, false]);
  la('sắp tới giờ: đơn chưa trả cũng nhắc; khách hẹn tự lấy ghi đúng', [/Còn 30 phút, chưa có người giao/.test(a.the('VGB1').textContent), /Khách hẹn tự lấy/.test(a.the('VGB2').textContent), /Khách hẹn tự lấy/.test(a.the('VGB4').textContent)], [true, true, false]);
  await a.bam(a.tl.querySelector('[data-sddso="gan"]'));
  la('lọc Cần phân công', thay().sort(), ['101001', 'VGB1', 'VGB2']);
  a.sheet = []; await a.bam(a.the('VGB1').querySelectorAll('[data-sddviec]')[1]);
  la('nút chính mở bảng phân công', /Phân công/.test(a.sheet[0].t), true);
  a.den(); await a.bam(a.the('VGB1').querySelectorAll('[data-sddviec]')[0]);
  la('nút phụ mở mã QR đúng đơn', a.den(), [['ddeMoQr', 'VGB1']]);
  await a.bam(a.tl.querySelector('[data-sddso="gan"]')); await a.bam(a.tl.querySelector('[data-sddso="tra"]'));
  la('lọc Chờ trả tiền: đơn đang giao chưa trả không mất dấu', thay().sort(), ['VGB1', 'VGB2', 'VGB3', 'VGB4']);

  /* v1162: gợi ý người giao đứng đầu bảng phân công; nhắc khách chưa trả khi gần giờ. */
  var c = napApp(['Sales User']), gy = [{ v: 'app:BE', ten: 'BE', vi: 'Khung giờ này thường đi BE' }, { v: 'giao@vi-du.test', ten: 'Người <Giao>', vi: 'Đang trong ca' }];
  c.ds = [don('VGB1', 'tra', {}, { don_erp: 'VGB1', o: ['tra', 'gan'], con_phut: 40, con_phut_tra: 40, gy: gy }), don('VGB2', 'gan', {}, { o: ['gan'], gy: [{ v: 'nghi@vi-du.test', ten: 'Đã Nghỉ', vi: 'x' }] }),
    don('VGB3', 'dang', { shipper: 'giao@vi-du.test' }, { don_erp: 'VGB3', tt: 'cho_tt', o: ['tra', 'dang'], con_phut_tra: 85, gy: gy })];
  await c.mo();
  var goiY = function (x, m) { var e = x.the(m).querySelector('[data-sddgoiy]'); return e ? e.textContent : ''; };
  la('dòng Gợi ý chỉ ở đơn cần phân công', [c.g.sddGoiY(c.ds[0]).replace(/<[^>]+>/g, ''), /Gợi ý/.test(goiY(c, 'VGB1')), goiY(c, 'VGB3')], ['💡 Gợi ý: BE hoặc Người &lt;Giao&gt;', true, '']);
  la('một dòng phút, không lặp; đơn đã có người thì phút nằm ở dòng trả tiền', [c.the('VGB1').textContent.match(/Còn[^💳🍰]*💳 [^🍰]*?tiền/)[0], /Còn 1 giờ 25 phút, khách chưa trả tiền/.test(c.the('VGB3').textContent), /⏳ Khách chưa/.test(c.the('VGB3').textContent)], ['Còn 40 phút, chưa có người giao💳 Khách chưa trả tiền', true, false]);
  await c.bam(c.the('VGB1').querySelectorAll('[data-sddviec]')[1]);
  var o = c.sheet[0].ds;
  la('gợi ý đứng đầu kèm lý do, không lặp ở dưới, bảng vẫn đủ', [o.slice(0, 2).map(function (x) { return [x.value, x.phu]; }), o.filter(function (x) { return x.value === 'app:BE'; }).length, o.filter(function (x) { return /^app:/.test(x.value); }).length],
    [[['app:BE', '💡 Gợi ý: Khung giờ này thường đi BE'], ['giao@vi-du.test', '💡 Gợi ý: Đang trong ca']], 1, 5]);
  la('mở bảng chưa ghi gì', c.ghi(), []);
  c.sheet = []; await c.bam(c.the('VGB2').querySelector('[data-sddviec]'));
  la('người gợi ý không còn trong danh sách: bỏ, bảng như cũ', c.sheet[0].ds.some(function (x) { return x.value === 'nghi@vi-du.test' || /Gợi ý/.test(x.phu || ''); }), false);

  var b = napApp(['Accounts User']); b.ds[0].gy = gy; await b.mo();
  la('không phải Sales: không có gợi ý', goiY(b, 'VGB1'), '');
  la('không phải Sales: không có nút phân công', b.the('VGB1').querySelectorAll('[data-sddviec]').map(function (x) { return x.textContent; }), ['Gửi lại mã QR']);
  la('không có lời gọi nổ muộn', noMuon, []);
  console.log(dat + ' ca đạt, ' + hong + ' ca hỏng.');
  process.exit(hong ? 1 : 0);
})().catch(function (e) { console.log('NO: ' + (e && e.stack || e)); process.exit(1); });
