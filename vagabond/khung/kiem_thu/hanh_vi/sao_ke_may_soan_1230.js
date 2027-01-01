/* Ca kiểm HÀNH VI v1230: máy soạn thêm lô chi, hồ sơ APP, thẻ Visa MB, khách trả theo số hoá đơn trên màn
 * Sao kê chưa có chứng từ (anh Việt chọn 30/12/2026). Nạp THẬT 21-ke-toan-khac.js vào DOM giả, máy chủ
 * giả trả đúng hình dạng sao_ke_cho.danh_sach, sao_ke_duyet.*. Dữ liệu trong ca là dữ liệu giả.
 *
 * Chạy:  node vagabond/khung/kiem_thu/hanh_vi/sao_ke_may_soan_1230.js
 */
'use strict';

var fs = require('fs');
var path = require('path');
var vm = require('vm');
var dg = require('./dom_gia.js');

var BEP = path.resolve(__dirname, '..', '..', '..', 'public', 'js', 'bep');
function doc(t) { return fs.readFileSync(path.join(BEP, t), 'utf8'); }
var NEN = doc('00-nen.js'), POS = doc('09-tinh-tien-quay.js'), KM = doc('13-khuyen-mai.js');
var KT = doc('21-ke-toan-khac.js'), KS = doc('23-khop-sepay.js');

function layHam(src, ten) {
  var dau = src.search(new RegExp('(?:async )?function ' + ten + '\\('));
  if (dau < 0) throw new Error('Khong thay ham ' + ten);
  var i = src.indexOf('{', dau), sau = 0;
  for (var j = i; j < src.length; j++) {
    if (src[j] === '{') sau++;
    else if (src[j] === '}') { sau--; if (!sau) return src.slice(dau, j + 1); }
  }
  throw new Error('Ham ' + ten + ' khong dong ngoac');
}
var HAM = ['h', 'money'].map(function (t) { return layHam(NEN, t); }).concat([layHam(POS, 'posChipNut'), layHam(KM, 'kmHangChip')]).join('\n');

var TRA = {};

function dungMoi() {
  var tai = dg.taiLieuGia();
  var khung = new dg.ElementGia('div');
  khung.parentNode = tai.body; tai.body.children.push(khung);
  var goi = [], tin = [], toastDs = [];
  var that = {
    document: tai, console: console, Math: Math, JSON: JSON, String: String, Array: Array, Object: Object, RegExp: RegExp,
    Promise: Promise, Number: Number, Date: Date, setTimeout: setTimeout, clearTimeout: clearTimeout, isNaN: isNaN,
    S: { stack: [] },
    frame: function (t, html) { khung.innerHTML = html; khung._nghe = {}; khung.onclick = null; that._t = t; return khung; },
    go: function (fn, rep) { if (rep && that.S.stack.length) that.S.stack[that.S.stack.length - 1] = fn; else that.S.stack.push(fn); return fn(); },
    back: function () { that.S.stack.pop(); var f = that.S.stack[that.S.stack.length - 1]; return f ? f() : null; },
    busy: function () {}, toast: function (m) { toastDs.push(m); },
    baoTin: function (m) { tin.push(m); return Promise.resolve(); },
    hsNgayVn: function (s) { var m = String(s || '').match(/^(\d{4})-(\d{2})-(\d{2})/); return m ? m[3] + '/' + m[2] + '/' + m[1] : String(s || ''); },
    today: function () { return '2026-12-04'; },
    api: function (duong, ts) {
      goi.push({ duong: duong, ts: ts });
      var t = TRA[duong];
      if (t instanceof Error) return Promise.reject(t);
      return Promise.resolve(JSON.parse(JSON.stringify(t === undefined ? { ok: 1 } : (typeof t === 'function' ? t(ts) : t))));
    }
  };
  that.window = that;
  require('./loc_gon_that.js')(that);
  vm.runInNewContext(HAM, that, { filename: 'ham-nen.js' });
  require('./quyen_o_that.cjs')(that);
  vm.runInNewContext(KT, that, { filename: '21-ke-toan-khac.js' });
  vm.runInNewContext(KS, that, { filename: '23-khop-sepay.js' });
  that.hoiCo = function (td, nd, nut) { that._hoi = [td, nd, nut]; return Promise.resolve(that._dongY !== false); };
  that.confirmSheet = function (td, nd, nut) { that._hoi = [td, nd, nut]; return Promise.resolve(that._dongY !== false); };
  that.xacNhan = function () { return Promise.resolve(true); };
  that.hoiChon = function (td, mo, ds) { that._hoiChon = (that._hoiChon || []).concat([{ td: td, ds: ds }]); return Promise.resolve((that._chon || []).shift()); };
  that.hoiChu = function () { return Promise.resolve(null); };
  that.hoiNgay = function () { return Promise.resolve(''); };
  that.sheetTimKhach = function (td, cb) { that._sheetKh = td; (that._khach || []).length && cb(that._khach.shift()); };
  return { g: that, tai: tai, khung: khung, goi: goi, tin: tin, toast: toastDs };
}

var ket = { dat: 0, hong: 0 };
function dung(mo, dk) { if (!dk) throw new Error(mo); }
function bang(mo, a, b) { var x = JSON.stringify(a), y = JSON.stringify(b); if (x !== y) throw new Error(mo + ': duoc ' + x + ', mong ' + y); }
function tick() { return new Promise(function (r) { setTimeout(r, 5); }); }
async function ca(ten, ham) {
  try { await ham(); ket.dat++; console.log('  DAT   ' + ten); }
  catch (e) { ket.hong++; console.log('  HONG  ' + ten + '\n        ' + e.message); }
}
function chu(el) { var s = el._chu || ''; (el.children || []).forEach(function (c) { s += chu(c); }); return s; }
function bam(el) { if (!el) throw new Error('khong co nut de bam'); el.dispatchEvent(dg.suKien('click', {}, el)); }
function q(m, chon) { return m.khung.querySelectorAll(chon)[0]; }
function goiCua(m, d) { return m.goi.filter(function (x) { return x.duong === d; }); }


var MB = '11211 - Tiền gửi MB Mẫu - TV', SH = '11212 - Tiền gửi Shinhan Mẫu - TV', CHO = '1131 - Chờ tiền về Mẫu - TV';
function DONG(name, them) {
  return Object.assign({ name: name, chieu: 'vao', tien: 30000000, ngay: '2026-11-23', mo_ta: 'PVS0000001 OnePay tam ung VAGABOND VIETQR MAU',
    nhom: 'doi_tac', ten_nhom: 'Tiền đối tác về (Grab, ShopeeFood, OnePay, Xanh SM, beFood, Payoo, thẻ Shinhan)',
    viec: 'Máy soạn sẵn bút toán: kế toán mở Sao kê chưa có chứng từ, kiểm rồi bấm Duyệt và ghi sổ.', nhan_ngan_hang: 'MB · 0000', tk: MB,
    bank_account: 'MB-MAU', but_toan_duoc: 0, doi_tac: 'onepay', hinh_thuc: 'OnePay', may_soan: 1,
    soan: [{ tk: MB, no: 30000000, co: 0, nhan: 'MB · 0000' }, { tk: CHO, no: 0, co: 30000000, nhan: 'Chờ tiền về OnePay · 1131 - Chờ tiền về Mẫu' }] }, them || {});
}
var KHAC = DONG('BT-MAU-9', { tien: 29000000, mo_ta: 'TT KIEM THU 50 PERCENT DEPOSIT MAU', nhom: 'khac', ten_nhom: 'Chưa rõ nguồn', viec: 'Kế toán xác định từng khoản.',
  but_toan_duoc: 1, doi_tac: '', hinh_thuc: '', may_soan: 0, soan: [] });
function SK(rows, them) {
  return Object.assign({ moc: '2026-11-01', lap_duoc: 1, duyet_duoc: 1, so_dong: rows.length, so_ngay: 0, con_nua: 0, tong: { vao: 0, ra: 0 },
    dem_chieu: { '': rows.length, vao: rows.length, ra: 0 }, dem_nhom: [], rows: rows,
    may_soan: { so: rows.filter(function (r) { return r.may_soan; }).length, tien: rows.reduce(function (a, r) { return a + (r.may_soan ? r.tien : 0); }, 0) } }, them || {});
}

var LO = DONG('BT-LO', { chieu: 'ra', tien: 9000000, mo_ta: 'VAGABOND TT Lo LC-990101-001 2 GD', nhom: 'lo_chi', ten_nhom: 'Lô chi MB', doi_tac: '', soan: [],
  cach: 'lo', may_viec: 'Lô chi LC-990101-001: 1 hồ sơ đã duyệt, máy ghi nhận được khi đủ uỷ nhiệm chi.' });
var HD = DONG('BT-HD', { tien: 4275000, mo_ta: 'CTY KIEM THU VAT 1234', nhom: 'khac', ten_nhom: 'Chưa rõ nguồn', doi_tac: '', soan: [], but_toan_duoc: 1,
  cach: 'thu', may_viec: 'Khách trả đúng số còn nợ của hoá đơn SI-MAU-1. Máy lập phiếu thu nháp.' });
var CP = '6417 - Chi phí mẫu - TV';
var THE = DONG('BT-THE', { chieu: 'ra', tien: 1000000, mo_ta: 'RetailVISADN-800002-ZALO KIEM THU', nhom: 'the', ten_nhom: 'Thẻ Visa', doi_tac: '',
  cach: 'the', may_viec: 'Cùng tài khoản với mọi lần ghi sổ trước của ZALO KIEM THU.',
  soan: [{ tk: CP, no: 1000000, co: 0, nhan: '6417 - Chi phí mẫu' }, { tk: MB, no: 0, co: 1000000, nhan: 'MB · 0000' }] });
async function moDong(ds, i, duyet) {
  TRA = { 'vagabond.sao_ke_cho.danh_sach': SK(ds), 'vagabond.sao_ke_duyet.duyet_doi_tac': duyet || { ok: 1 } };
  var m = dungMoi();
  await m.g.go(m.g.scrSaoKeCho); await tick();
  bam(m.khung.querySelectorAll('[data-skc]')[i]); await tick();
  return m;
}

(async function () {
  await ca('lô chi: bày việc máy làm, không bày khối Nợ Có rỗng, nút Ghi nhận đã thanh toán; xong mà máy chủ còn giữ dòng thì vẫn làm tiếp được', async function () {
    var m = await moDong([LO], 0, { ok: 1, ma: 'LC-990101-001', nhan: 'Lô LC-990101-001 đã ghi nhận đủ 1 hồ sơ', loi_nhan: 'Lô LC-990101-001 đã ghi nhận đủ 1 hồ sơ.' });
    var c = chu(m.khung);
    dung('có việc máy làm, không có khối bút toán', c.indexOf('1 hồ sơ đã duyệt') >= 0 && c.indexOf('Bút toán máy soạn') < 0 && c.indexOf('Phí đối tác') < 0);
    bang('chữ nút', chu(m.tai.getElementById('skcDuyet')), 'Ghi nhận đã thanh toán');
    bam(m.tai.getElementById('skcDuyet')); await tick(); await tick();
    bang('gửi đúng dòng', goiCua(m, 'vagabond.sao_ke_duyet.duyet_doi_tac').map(function (x) { return x.ts.giao_dich; }), ['BT-LO']);
    dung('không ghi mã lô vào dấu bút toán', !m.g.skcDaGan['BT-LO']);
    bam(m.khung.querySelectorAll('[data-skc]')[0]); await tick();
    dung('máy chủ còn trả dòng thì nút vẫn còn', !!m.tai.getElementById('skcDuyet'));
  });

  await ca('thẻ Visa: bày Nợ chi phí, Có ngân hàng và nói theo lần ghi trước; không nói phí đối tác', async function () {
    var c = chu((await moDong([THE], 0)).khung);
    dung('đủ hai dòng, đúng lý do', c.indexOf(CP) >= 0 && c.indexOf(MB) >= 0 && c.indexOf('mọi lần ghi sổ trước') >= 0 && c.indexOf('Phí đối tác') < 0);
  });

  await ca('v1339: bút toán có sẵn thì nút Gắn vào bút toán đó, hộp hỏi không nói ghi sổ; phí ngân hàng bày Nợ 331 và lý do, không nói phí đối tác', async function () {
    var GAN = DONG('BT-GAN', { chieu: 'ra', tien: 2300000, nhom: 'khac', ten_nhom: 'Chưa rõ nội dung', doi_tac: '', soan: [], but_toan_duoc: 1,
      cach: 'gan', may_viec: 'Bút toán JE-MAU-1 đã ghi sổ đúng khoản này, chỉ còn thiếu bước gắn sao kê.' });
    var m = await moDong([GAN], 0, { ok: 1, ma: 'JE-MAU-1', nhan: 'Đã gắn vào bút toán JE-MAU-1 có sẵn, không lập thêm', loi_nhan: 'ok' });
    bang('chữ nút', chu(m.tai.getElementById('skcDuyet')), 'Gắn vào bút toán đó');
    bam(m.tai.getElementById('skcDuyet')); await tick(); await tick();
    dung('hộp hỏi: ' + m.g._hoi, m.g._hoi[1].indexOf('JE-MAU-1') >= 0 && m.g._hoi[1].indexOf('Ghi sổ bút toán') < 0);
    var PHI = Object.assign({}, THE, { name: 'BT-PHI', cach: 'phi_nh', may_viec: 'Phí ngân hàng, số tham chiếu CHG26001ABC2D. Chờ hoá đơn của ngân hàng.' });
    var c = chu((await moDong([PHI], 0)).khung);
    dung('lý do phí', c.indexOf('Chờ hoá đơn của ngân hàng') >= 0 && c.indexOf('Phí đối tác') < 0);
  });

  await ca('khách trả theo số hoá đơn: nút Lập phiếu thu nháp, hộp hỏi không nói đã ghi sổ', async function () {
    var m = await moDong([HD], 0, { ok: 1, ma: 'PE-MAU', nhan: 'Đã lập phiếu thu nháp PE-MAU', loi_nhan: 'ok' });
    bang('chữ nút', chu(m.tai.getElementById('skcDuyet')), 'Lập phiếu thu nháp');
    bam(m.tai.getElementById('skcDuyet')); await tick(); await tick();
    dung('hộp hỏi: ' + m.g._hoi, m.g._hoi[0] === 'Lập phiếu thu nháp' && m.g._hoi[1].indexOf('SI-MAU-1') >= 0 && m.g._hoi[1].indexOf('Ghi sổ bút toán') < 0);
  });

  await ca('cả loạt: từng khoản nói máy sẽ làm gì và kết quả thật; mở lại khoản đã xong thấy câu kết quả, không mời xem bút toán, không còn nút', async function () {
    TRA = { 'vagabond.sao_ke_cho.danh_sach': SK([LO, THE, HD]), 'vagabond.sao_ke_duyet.duyet_loat': { rows: [
      { name: 'BT-LO', ok: 1, ma: 'LC-990101-001', nhan: 'Lô LC-990101-001: 1 hồ sơ đã ghi nhận, 19 chưa.' }, { name: 'BT-THE', ok: 1, ma: 'PKT-1', nhan: '' },
      { name: 'BT-HD', ok: 1, ma: 'PE-MAU', nhan: 'Đã lập phiếu thu nháp PE-MAU' }] } };
    var m = dungMoi();
    await m.g.go(m.g.scrSaoKeCho); await tick();
    bam(m.tai.getElementById('skcLoat')); await tick();
    dung('nói việc của lô và tài khoản chi thẻ', chu(m.khung).indexOf('1 hồ sơ đã duyệt') >= 0 && chu(m.khung).indexOf('Nợ 6417') >= 0);
    bam(m.tai.getElementById('skcLoatOk')); await tick(); await tick();
    var kq = ['BT-LO', 'BT-THE', 'BT-HD'].map(function (x) { return chu(m.tai.getElementById('skcL_' + x)); });
    bang('kết quả từng khoản', kq, ['Lô LC-990101-001: 1 hồ sơ đã ghi nhận, 19 chưa.', 'Đã ghi sổ PKT-1', 'Đã lập phiếu thu nháp PE-MAU']);
    bang('chỉ bút toán mới có dấu bút toán', m.g.skcDaGan, { 'BT-THE': 'PKT-1' });
    m.g.scrSaoKeChoXem(HD);
    dung('khoản đã xong', chu(m.khung).indexOf('Đã lập phiếu thu nháp PE-MAU') >= 0 && !m.tai.getElementById('skcXemBt') && !m.tai.getElementById('skcDuyet'));
  });

  console.log('\n  v1230 Máy soạn thêm: ' + ket.dat + ' ca dat, ' + ket.hong + ' ca hong');
  process.exit(ket.hong ? 1 : 0);
})();
