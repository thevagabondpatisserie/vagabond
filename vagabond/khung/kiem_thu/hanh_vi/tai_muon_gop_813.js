/* Ca kiểm HÀNH VI (Codex #813): lời đáp muộn không ghi đè màn mới.
 *  - Lãi và quảng cáo Food App: thử lại phương án cửa hàng A rồi chọn B, A về sau
 *    không được ghi đè glQc của B, và không vẽ lại.
 *  - Ghi chính thức hàng loạt: đang chạy thử hay đang ghi mà rời màn thì lời đáp cũ
 *    không vẽ đè màn mới.
 * Nạp THẬT thân các hàm từ 01-khung-app.js (vgbManNay), 80-chi-phi-meta.js (glQcTai,
 * glQcLap), 86-chuyen-ho-so.js (tctChayThu, tctBam) vào node; máy chủ giả giữ lời gọi.
 * Chạy: node vagabond/khung/kiem_thu/hanh_vi/tai_muon_gop_813.js
 */
'use strict';
var fs = require('fs'), path = require('path'), vm = require('vm');
var BEP = path.resolve(__dirname, '..', '..', '..', 'public', 'js', 'bep');
function doc(t) { return fs.readFileSync(path.join(BEP, t), 'utf8'); }
function ham(src, ten) {
  var i = src.search(new RegExp('(async )?function ' + ten + '\\s*\\('));
  if (i < 0) throw new Error('không thấy hàm ' + ten);
  var j = src.indexOf('{', i), d = 0, k = j;
  for (; k < src.length; k++) { var c = src[k]; if (c === '{') d++; else if (c === '}') { d--; if (!d) break; } }
  return src.slice(i, k + 1);
}
var dat = 0, hong = 0;
function la(nhan, duoc, mong) {
  var a = JSON.stringify(duoc), b = JSON.stringify(mong);
  if (a === b) { dat++; console.log('  DAT   ' + nhan); }
  else { hong++; console.log('  HONG  ' + nhan + '\n        duoc ' + a + '\n        mong ' + b); }
}
async function nghi() { for (var i = 0; i < 20; i++) await new Promise(function (r) { setImmediate(r); }); }
function nap() {
  var cho = [], ve = [];
  var g = { console: console, JSON: JSON, Promise: Promise, Object: Object, String: String,
    api: function (m, ts) { return new Promise(function (tra, loi) { cho.push({ m: m, ts: ts, tra: tra, loi: loi }); }); },
    errMsg: function (e) { return (e && e.message) || ''; }, toast: function () {},
    hoiCo: function () { return Promise.resolve(true); },
    glVe: function () { ve.push('gl:' + JSON.stringify(g.glQc)); },
    glQcGiu: function () {}, tctVe: function () { ve.push('tct'); },
    cho: cho, ve: ve };
  require('./quyen_vao_gia.cjs')(g); vm.createContext(g);
  var K = doc('01-khung-app.js'), M = doc('80-chi-phi-meta.js'), C = doc('86-chuyen-ho-so.js');
  vm.runInContext([
    'var VGB_SO_VE = 0;', ham(K, 'vgbManNay'),
    'var GL = { merchant: "" }, GLQ = { ngay: 7, mo: false, dang: false, loi: "" }, glqGiu = {}, glQc = null, nvKq = null, nvLocS = {};',
    ham(M, 'glQcTai'), ham(M, 'glQcLap'),
    'var tctS = null;', ham(C, 'tctChayThu'), ham(C, 'tctBam'),
    'function roiMan() { VGB_SO_VE++; }',
  ].join('\n'), g);
  return g;
}
function nap2() {
  var cho = [], ve = [];
  var g = { console: console, JSON: JSON, Promise: Promise, Object: Object, String: String,
    api: function (m, ts) { return new Promise(function (tra, loi) { cho.push({ m: m, ts: ts, tra: tra, loi: loi }); }); },
    errMsg: function (e) { return (e && e.message) || ''; }, toast: function () {}, busy: function () {},
    baoTin: function () { ve.push('baoTin'); }, hoiChu: function () { return Promise.resolve('ly do'); },
    go: function (f) { ve.push('go:' + (f && f.name)); }, scrDuyetTang: function scrDuyetTang() {},
    hngdVe: function () { ve.push('hngd'); },
    sddLyDoKhoa: function () { return ''; }, sddXemChi: function () { ve.push('chi'); },
    sddGhiMo: function () {}, sddFormSua: function () { ve.push('form'); },
    cho: cho, ve: ve };
  require('./quyen_vao_gia.cjs')(g); vm.createContext(g);
  var K = doc('01-khung-app.js');
  vm.runInContext([
    'var VGB_SO_VE = 0;', ham(K, 'vgbManNay'), 'var hngdKq = null, dtgChiTiet = {}, dtgDoc = {};',
    ham(doc('58-crm.js'), 'hngdDaXem'), ham(doc('41-duyet-don-tang.js'), 'dtgQuen'), ham(doc('41-duyet-don-tang.js'), 'dtgBam'),
    ham(doc('63-don-dat-truoc.js'), 'sddConXem'), 'function sddRong() { return false; }',
    ham(doc('63-don-dat-truoc.js'), 'sddXem'),
    'function roiMan() { VGB_SO_VE++; }',
  ].join('\n'), g);
  return g;
}
function nutAttr(sel, gt) { return { target: { closest: function (s) { return s === sel ? { getAttribute: function () { return gt; } } : null; } } }; }
async function thuHoiQl(doiThe) {
  var cho = [], hen = [], sau = 0, A = { ten: 'A' }, B = { ten: 'B' }, hien = A;
  var g = { console: console, JSON: JSON, Promise: Promise, Object: Object, String: String,
    api: function (m, ts) { return new Promise(function (tra) { cho.push(tra); }); },
    toast: function () {},
    document: { getElementById: function () { return hien; } },
    setInterval: function (f) { hen.push(f); return hen.length; }, clearInterval: function (i) { hen[i - 1] = null; } };
  require('./quyen_vao_gia.cjs')(g); vm.createContext(g);
  vm.runInContext('var tangHoiQl = {}, tangChon = {}, TANG_QL = { cho: "cho", duyet: "duyet" };\n' +
    ham(doc('54-ly-do-tang.js'), 'tangTheoQl'), g);
  g.sauLuu = function () { sau++; };
  vm.runInContext('tangTheoQl("pb", "DT-A", { ql_tt: "cho" }, sauLuu)', g);
  var p = hen[0]();
  if (doiThe) hien = B;
  cho[0]({ ql_tt: 'duyet' }); await p;
  return { sau: sau, conHen: !!hen[0] };
}
function nut(sel) { return { target: { closest: function (s) { return s === sel ? {} : null; } } }; }
(async function () {
  /* 1. Thử lại A rồi chọn B: B về trước, A về sau. */
  var g = nap();
  vm.runInContext('GL.merchant = "A"', g);
  var pA = vm.runInContext('glQcTai()', g);
  vm.runInContext('GL.merchant = "B"', g);
  var pB = vm.runInContext('glQcTai()', g);
  g.cho[1].tra({ ma: 'B' }); await nghi();
  g.cho[0].tra({ ma: 'A' }); await nghi();
  la('đổi cửa hàng: phương án A về muộn không đè B', vm.runInContext('glQc', g), { ma: 'B' });
  la('glQcTai trả false cho lượt cũ, true cho lượt mới', [await pA, await pB], [false, true]);
  /* 1b. Thử lại rồi rời màn: không ghi glQc, nhánh .then(glVe) không vẽ. */
  g = nap();
  vm.runInContext('GL.merchant = "A"', g);
  var p = vm.runInContext('glQcTai().then(function (ok) { if (ok) glVe(); })', g);
  vm.runInContext('roiMan()', g);
  g.cho[0].tra({ ma: 'A' }); await p;
  la('rời màn khi đang tải phương án: không ghi, không vẽ', [vm.runInContext('glQc', g), g.ve], [null, []]);
  /* 1c. Lập phương án rồi rời màn. */
  g = nap();
  vm.runInContext('GL.merchant = "A"; glqGiu = { glqNs: "100000" }', g);
  p = vm.runInContext('glQcLap()', g);
  var veTruoc = g.ve.length;
  vm.runInContext('roiMan()', g);
  g.cho[0].tra({}); await nghi(); await p;
  la('lập phương án rồi rời màn: không tải lại, không vẽ', [g.cho.length, g.ve.length - veTruoc], [1, 0]);
  /* 1d. Lập nháp A, rời màn, mở lại nhập B: lời đáp A không đóng biểu mẫu, không xoá số của B. */
  g = nap();
  vm.runInContext('GL.merchant = "A"; glqGiu = { glqNs: "100000" }; GLQ.mo = true', g);
  p = vm.runInContext('glQcLap()', g);
  vm.runInContext('roiMan(); GL.merchant = "B"; GLQ.mo = true; glqGiu = { glqNs: "200000" }', g);
  g.cho[0].tra({}); await nghi(); await p;
  la('lập A, mở lại nhập B: biểu mẫu B còn nguyên, nút Lập nhả',
    vm.runInContext('[GLQ.mo, glqGiu.glqNs, GLQ.dang]', g), [true, '200000', false]);
  /* 1e. Lập lỗi rồi rời màn: không ghi lỗi cũ lên màn mới. */
  g = nap();
  vm.runInContext('GL.merchant = "A"; glqGiu = { glqNs: "100000" }; GLQ.mo = true', g);
  p = vm.runInContext('glQcLap()', g);
  vm.runInContext('roiMan()', g);
  g.cho[0].loi(new Error('hỏng')); await nghi(); await p;
  la('lập lỗi rồi rời màn: không ghi lỗi cũ', vm.runInContext('GLQ.loi', g), '');
  /* 1f. Đứng yên: lập xong thì đóng biểu mẫu, tải lại phương án, vẽ. */
  g = nap();
  vm.runInContext('GL.merchant = "A"; glqGiu = { glqNs: "100000" }; GLQ.mo = true', g);
  p = vm.runInContext('glQcLap()', g);
  g.cho[0].tra({}); await nghi();
  g.cho[1].tra({ ma: 'A' }); await p;
  la('đứng yên: đóng biểu mẫu, có phương án, vẽ',
    [vm.runInContext('GLQ.mo', g), vm.runInContext('glQc.ma', g), g.ve.slice(-1)[0]], [false, 'A', 'gl:{"ma":"A"}']);
  /* 2. Ghi chính thức: chạy thử rồi rời màn. */
  g = nap();
  vm.runInContext('tctS = { kq: null, loc: {}, dang: 0, loi: "" }', g);
  p = vm.runInContext('tctChayThu()', g);
  veTruoc = g.ve.length;
  vm.runInContext('roiMan()', g);
  g.cho[0].tra({ dem: { se_ghi: 3 } }); await p;
  la('chạy thử rồi rời màn: không vẽ đè', g.ve.length - veTruoc, 0);
  /* 2b. Chạy thử rồi mở lại màn (tctS mới): lượt cũ không ghi vào trạng thái mới. */
  g = nap();
  vm.runInContext('tctS = { kq: null, loc: {}, dang: 0, loi: "" }', g);
  p = vm.runInContext('tctChayThu()', g);
  vm.runInContext('tctS = { kq: "moi", loc: {}, dang: 0, loi: "" }', g);
  g.cho[0].tra({ dem: { se_ghi: 3 } }); await p;
  la('mở lại màn: lời đáp cũ không ghi vào lượt mới', vm.runInContext('tctS.kq', g), 'moi');
  /* 2c. Bấm Ghi rồi rời màn. */
  g = nap();
  vm.runInContext('tctS = { kq: { dem: { se_ghi: 2 } }, loc: {}, dang: 0, loi: "" }', g);
  p = g.tctBam(nut('[data-tctghi]')); await nghi();
  veTruoc = g.ve.length;
  vm.runInContext('roiMan()', g);
  g.cho[0].tra({ ok: 1 }); await p;
  la('bấm Ghi rồi rời màn: không vẽ đè', g.ve.length - veTruoc, 0);
  /* 2d. Không rời màn thì vẫn vẽ kết quả. */
  g = nap();
  vm.runInContext('tctS = { kq: null, loc: {}, dang: 0, loi: "" }', g);
  p = vm.runInContext('tctChayThu()', g);
  g.cho[0].tra({ dem: { se_ghi: 3 } }); await p;
  la('đứng yên: có kết quả và vẽ', [vm.runInContext('tctS.kq.dem.se_ghi', g), g.ve.slice(-1)[0]], [3, 'tct']);
  /* 3. Hôm nay của giám đốc: bấm Đã xem rồi sang màn khác. */
  g = nap2();
  vm.runInContext('hngdKq = { suc_khoe: { moi: 2 } }', g);
  p = vm.runInContext('hngdDaXem()', g);
  vm.runInContext('roiMan()', g);
  g.cho[0].tra({ moi: 0 }); await p;
  la('Đã xem rồi rời màn: không vẽ đè', g.ve, []);
  g = nap2();
  vm.runInContext('hngdKq = { suc_khoe: { moi: 2 } }', g);
  p = vm.runInContext('hngdDaXem()', g);
  g.cho[0].tra({ moi: 0 }); await p;
  la('Đã xem đứng yên: cập nhật và vẽ', [vm.runInContext('hngdKq.suc_khoe.moi', g), g.ve], [0, ['hngd']]);
  /* 4. Duyệt hàng tặng: bấm Duyệt cho giao rồi rời màn, không kéo về màn duyệt. */
  g = nap2();
  p = g.dtgBam(nutAttr('[data-dtgqlok]', 'DT-1')); await nghi();
  vm.runInContext('roiMan()', g);
  g.cho[0].tra({}); await p;
  la('duyệt hàng tặng rồi rời màn: không go về màn duyệt', g.ve, []);
  g = nap2();
  p = g.dtgBam(nutAttr('[data-dtgqlok]', 'DT-1')); await nghi();
  g.cho[0].tra({}); await p;
  la('duyệt hàng tặng đứng yên: về màn duyệt', g.ve, ['go:scrDuyetTang']);
  /* 5. Quản lý đơn đặt trước: mở sửa đơn rồi rời màn, không bật form. */
  g = nap2();
  p = vm.runInContext('sddXem({ sua: "S-1" }, {})', g);
  vm.runInContext('roiMan()', g);
  g.cho[0].tra({ p: {} }); await p;
  la('mở sửa đơn rồi rời màn: không bật form', g.ve, []);
  g = nap2();
  p = vm.runInContext('sddXem({ sua: "S-1" }, {})', g);
  g.cho[0].tra({ p: {} }); await p;
  la('mở sửa đơn đứng yên: bật form', g.ve, ['form']);
  /* 6. Hàng tặng chờ quản lý: đóng đơn A mở đơn B (cùng ID thẻ) khi lượt hỏi của A đang chờ. */
  var hq = await thuHoiQl(true);
  la('đổi thẻ A sang B khi đang hỏi: không gọi sauLuu của A, dừng hẹn giờ', hq, { sau: 0, conHen: false });
  hq = await thuHoiQl(false);
  la('thẻ A vẫn mở: quản lý duyệt thì gọi sauLuu, dừng hẹn giờ', hq, { sau: 1, conHen: false });
  console.log('\n' + dat + ' ca đạt, ' + hong + ' ca hỏng.');
  process.exit(hong ? 1 : 0);
})().catch(function (e) { console.log('NO ' + (e && e.stack || e)); process.exit(1); });
