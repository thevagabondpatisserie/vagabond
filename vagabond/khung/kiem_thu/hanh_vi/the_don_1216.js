/* Ca kiểm HÀNH VI v1216 (anh Việt 30/12/2026): thẻ đơn không lặp tên bánh, lời chúc là chip riêng.
 * Nạp thật 01, 12, 15, 63 vào node với DOM giả, chỉ giả biên API. gc là đúng dạng ghi_chu_don.ghep trả. Dữ liệu giả.
 * Chạy:  node vagabond/khung/kiem_thu/hanh_vi/the_don_1216.js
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
  return [
    don('VGB2611E0001', 'gan', {}, { dat: '2026-11-19 21:10', loi_chuc: '1. Epi Ø12cm | lời chúc: Mừng <Na>', ghi_chu: '1. Epi Ø12cm | lời chúc: Mừng <Na>',
      mon: [{ ma: 'M', ten: 'Bánh Ổ Epi, size 12cm', ten_ngan: 'Epi', co: '12cm', sl: 1 }], gc: { tang: 1, banh: [{ ten: 'Epi', co: '12cm', chuc: 'Mừng <Na>', o: 0, thiep: [], kem: [] }] } }),
    don('VGB2611E0002', 'gan', {}, { mon: [{ ma: 'M', ten: 'Bánh Ổ Epi, size 12cm', ten_ngan: 'Epi', co: '12cm', sl: 2 }, { ma: 'C', ten: 'Bánh Ổ Candle, size 16cm', ten_ngan: 'Candle', co: '16cm', mau: 'Hồng', sl: 1 },
      { ma: 'X', ten: 'Chọn bánh màu hồng', ten_ngan: 'Chọn bánh màu hồng', sl: 1, an: 1 }, { ma: 'D', ten: 'Dĩa giấy', ten_ngan: 'Dĩa giấy', sl: 10, kem: 1 }],
      gc: { di_ung: 'hạt điều', con: 'Gọi trước 15 phút', hd: 'Công ty Giả', banh: [{ ten: 'Candle', co: '16cm', chuc: 'Lời C', o: 1, thiep: [{ loai: 'Thiệp nhỏ', chu: '', trang: 1 }], kem: [] },
        { ten: 'Epi', co: '16cm', lech_co: 1, chuc: 'Lời E', o: 0, thiep: [], kem: [] }, { ten: 'Rose', co: '12cm', chuc: 'Lời R', o: null, thiep: [], kem: [{ ten: 'Nến số 7' }] }] } }),
    don('101495', 'gan', {}, { loi_chuc: 'Bản cũ', ghi_chu: 'Gọi <trước>' })];
}
function kq(ds) {
  return { rows: ds, hom_nay: '2026-11-20', diem_cua_toi: '', cac_diem: [{ ma: 'TCV', ten: '9TCV' }, { ma: 'SALES', ten: '307/1' }], nguon: [{ k: 'web', ten: 'Web' }, { k: 'si', ten: 'Sỉ' }],
    nhom: Object.keys(TEN_NHOM).map(function (k) { return { k: k, ten: TEN_NHOM[k] }; }), an: [], diem_giao_web: '', sua_cai_dat: 0, len_don: 1 };
}

function napApp(vai, rong, kho) {
  kho = kho || {};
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
    localStorage: { getItem: function (k) { return kho[k] === undefined ? null : kho[k]; }, setItem: function (k, v) { kho[k] = String(v); }, removeItem: function (k) { delete kho[k]; } },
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
  /* Màn đi tới: chỉ ghi tên và mã, có ca riêng cho từng màn. */
  vm.runInContext('var __den = []; S.user = "toi@vi-du.test";' + ['scrVdView', 'scrVdGoiXe', 'scrDonSiWebCt', 'scrVdCod', 'scrVdTuyen', 'ddeMoQr', 'scrTaoDonNgoai', 'hoanMoFormDu'].map(function (x) {
    return x + ' = function (a, b) { __den.push([' + JSON.stringify(x) + '].concat([a, b].filter(function (y) { return y !== undefined; }))); };'; }).join('') + ' var bsiMo = "";', g);
  g.hasRole = function (v) { return vai.indexOf(v) >= 0; };
  a.g = g; a.tl = tl; a.kho = kho;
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
  var a = napApp(['Sales User']), g = a.g;
  a.dap['so_don.da_mo'] = { ghi: 1 };
  await a.mo();
  var chu = function (x) { return x.textContent.replace(/\u00a0/g, ' '); }, dem = function (s, t) { return s.split(t).length - 1; };
  var gc = function (x) { return x.querySelectorAll('[data-gc]').map(function (o) { return o.getAttribute('data-gc') + ':' + chu(o); }); };
  var t1 = a.the('VGB2611E0001'), t2 = a.the('VGB2611E0002'), t3 = a.the('101495');
  la('tên bánh hiện đúng một lần, có chip cỡ và số lượng', [dem(chu(t1), 'Epi'), dem(chu(t1), '12cm'), chu(t1.querySelector('[data-sddbanh]'))], [1, 1, '🍰Epi12cm1 cái']);
  la('lời chúc là chip riêng, bánh tặng là chip riêng, chữ khách được thoát', gc(t1), ['chuc:Lời chúcMừng &lt;Na&gt;', 'tang:Bánh tặngKhông kèm hoá đơn']);
  la('không còn thẻ con tên Na', t1.querySelectorAll('na').length, 0);
  la('đơn nhiều bánh: mỗi bánh một hàng, dòng chọn màu và đồ kèm không thành bánh', t2.querySelectorAll('[data-sddbanh]').map(chu), ['🍰Epi12cm2 cái', '🍰Candle16cm1 cáiMàu Hồng']);
  la('ghi chú nằm dưới đúng bánh; khác cỡ thì nói; bánh không còn trong đơn thì ghi tên', gc(t2),
    ['do:Dị ứnghạt điều', 'do:Ghi chú cỡ16cm', 'chuc:Lời chúcLời E', 'chuc:Lời chúcLời C', 'thiep:Thiệp nhỏĐể trắng', 'ghi:Cho bánhRose 12cm', 'chuc:Lời chúcLời R', 'ghi:KèmNến số 7', 'ghi:Đồ kèmDĩa giấy10 cái', 'ghi:Ghi chúGọi trước 15 phút', 'ghi:Hoá đơnCông ty Giả']);
  la('dữ liệu bản cũ chưa có gc vẫn hiện đủ chữ', gc(t3), ['chuc:Lời chúcBản cũ', 'ghi:Ghi chúGọi &lt;trước&gt;']);
  /* Bảng đối chiếu hộp: cùng khối, hai bánh trở lên thì ghi rõ tên. */
  var d = a.tl.createElement('div'); d.innerHTML = g.vdKhoiDoiChieu(g.sddDoiChieu(rows()[1]), true);
  la('Kiểm hộp: lời chúc nào của bánh nào', gc(d).filter(function (x) { return /Cho bánh|Lời chúc/.test(x); }), ['ghi:Cho bánhCandle 16cm', 'chuc:Lời chúcLời C', 'ghi:Cho bánhEpi 16cm', 'chuc:Lời chúcLời E', 'ghi:Cho bánhRose 12cm', 'chuc:Lời chúcLời R']);
  /* Codex #1233: đơn hai loại bánh mà chỉ một bánh có ghi chú vẫn phải nói của bánh nào; đơn một loại thì không lặp tên. */
  var mot = { banh: [{ ten: 'Epi', co: '12cm', chuc: 'Na', o: 0 }] };
  d.innerHTML = g.vdGcDu(Object.assign({ nhieu: 1 }, mot)); la('hai loại bánh, một ghi chú: có tên bánh', gc(d), ['ghi:Cho bánhEpi 12cm', 'chuc:Lời chúcNa']);
  d.innerHTML = g.vdGcDu(mot); la('một loại bánh: không lặp tên', gc(d), ['chuc:Lời chúcNa']);
  /* Codex #1233: 20 chiếc cùng loại, 20 lời chúc: thẻ hiện 2, đếm phần còn lại; bảng xem đơn hiện đủ 20. */
  var nhieu = rows()[0]; nhieu.gc = { banh: [] };
  for (var i = 0; i < 20; i++) nhieu.gc.banh.push({ ten: 'Epi', co: '12cm', chuc: 'Lời ' + i, o: 0, thiep: [{ loai: 'Thiệp nhỏ', chu: 'T' + i }] });
  d.innerHTML = g.sddMonThe(nhieu); la('thẻ có trần, nói còn bao nhiêu', [gc(d).length, chu(d.querySelector('[data-sddgcthem]'))], [4, 'và ghi chú của 18 chiếc nữa, bấm để xem đủ']);
  d.innerHTML = g.vdGcDu(nhieu.gc); la('bảng xem đơn đủ 20', gc(d).filter(function (x) { return /^chuc/.test(x); }).length, 20);
  /* v1268: chiếc giống nhau hiện một lần kèm số chiếc, và được cộng đúng vào số chiếc chưa hiện. */
  nhieu.gc = { banh: [{ ten: 'Hộp', chuc: 'A', o: 0, sl: 5 }, { ten: 'Hộp', chuc: 'B', o: 0 }, { ten: 'Hộp', chuc: 'C', o: 0, sl: 4 }] };
  d.innerHTML = g.sddMonThe(nhieu); la('nhiều chiếc giống nhau', [gc(d), chu(d.querySelector('[data-sddgcthem]'))], [['ghi:Áp cho5 cái giống nhau', 'chuc:Lời chúcA', 'chuc:Lời chúcB'], 'và ghi chú của 4 chiếc nữa, bấm để xem đủ']);
  /* Anh Việt 30/12/2026: "Cái x2 x1 khó hiểu", "Đồ kèm cũng chia dòng ra chứ đừng gộp". */
  var dong = function (x) { return x.querySelectorAll('[data-gckem]').map(chu); }, nk = rows()[0];
  var kem = function (n) { var ds = [{ ten: 'Epi', ten_ngan: 'Epi', sl: 1 }]; for (var i = 1; i <= n; i++) ds.push({ ten: 'Đồ ' + i, sl: i, kem: 1 }); nk.mon = ds; d.innerHTML = g.sddMonThe(nk); return dong(d); };
  la('mỗi món đồ kèm một dòng, số lượng bằng chữ', kem(5), ['Đồ 11 cái', 'Đồ 22 cái', 'Đồ 33 cái', 'Đồ 44 cái', 'Đồ 55 cái']);
  la('quá năm món thì hiện bốn, đếm phần còn lại', [kem(7).length, /và 3 món nữa, bấm để xem đủ/.test(chu(d))], [4, true]);
  d.innerHTML = g.vdGcDu({ banh: [{ ten: 'Epi', co: '12cm', kem: [{ ten: 'Nến số 7' }, { ten: 'nĩa <gỗ>', sl: 2 }, { ten: 'a' }, { ten: 'b' }, { ten: 'c' }, { ten: 'd' }], o: 0 }] });
  la('đồ kèm trong ghi chú cũng chia dòng, bảng xem đơn hiện đủ, chữ khách được thoát', dong(d), ['Nến số 7', 'nĩa &lt;gỗ&gt;2 cái', 'a', 'b', 'c', 'd']);
  d.innerHTML = g.sddBangMon(rows()) + g.vdKhoiDoiChieu(g.sddDoiChieu(rows()[1]), true);
  la('Cần chuẩn bị, Kiểm hộp không còn x1, x2', /x\d/.test(chu(d)), false);
  d.innerHTML = g.vdKhoiDoiChieu({ mon: [], loi_chuc: '', gc: {} }, true);
  la('đơn không có lời chúc thì nói rõ', /Không có lời chúc/.test(chu(d)), true);
  la('không lỗi ngầm', noMuon, []);
  console.log(dat + ' dat, ' + hong + ' hong'); process.exit(hong ? 1 : 0);
})();
