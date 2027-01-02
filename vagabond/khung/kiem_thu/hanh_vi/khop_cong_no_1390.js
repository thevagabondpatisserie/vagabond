/* Ca kiểm HÀNH VI v1396: kế toán chọn hoá đơn khách trả trên màn Sao kê chưa có chứng từ (kế toán trưởng 02/01/2027).
 * Nạp THẬT 21-ke-toan-khac.js vào DOM giả. Dữ liệu trong ca là dữ liệu giả.
 * Chạy:  node vagabond/khung/kiem_thu/hanh_vi/khop_cong_no_1390.js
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
    frame: function (t, html, o) { khung.innerHTML = html + ((o || {}).footer || ''); khung._nghe = {}; khung.onclick = null; that._t = t; return khung; },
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


var HD1 = { name: 'SI-MAU-1', so: '1234', ten_xhd: 'CÔNG TY MẪU', ten_khach: 'Chị Mẫu', ngay: '2026-12-10', con: 1000000, no: 300000, tra_ngay: 700000, dau: ['so', 'ten'], dung_tien: 1, chon: 1 };
var HD2 = { name: 'SI-MAU-2', so: '1235', ten_xhd: 'CÔNG TY MẪU', ten_khach: 'Chị Mẫu', ngay: '2026-12-11', con: 200000, no: 200000, tra_ngay: 0, dau: ['ten'], dung_tien: 0, chon: 0 };
async function mo(dong, kq, lap) {
  TRA = { 'vagabond.sao_ke_cho.danh_sach': SK([dong]), 'vagabond.sao_ke_duyet.hoa_don_cho': kq, 'vagabond.sao_ke_duyet.lap_thu_hoa_don': lap || { ok: 1, ma: 'PE-MAU', nhan: 'Đã lập phiếu thu nháp PE-MAU, chờ ảnh chuyển khoản khách gửi', loi_nhan: 'ok' } };
  var m = dungMoi();
  await m.g.go(m.g.scrSaoKeCho); await tick();
  bam(m.khung.querySelectorAll('[data-skc]')[0]); await tick();
  bam(m.tai.getElementById('skcTraHd')); await tick(); await tick();
  return m;
}
var id = function (m, x) { return m.tai.getElementById(x); };

(async function () {
  await ca('máy tick sẵn: bấm một lần lập phiếu thu nháp đúng hoá đơn, màn nói còn chờ ảnh', async function () {
    var m = await mo(Object.assign({}, KHAC, { tien: 300000, so_goi_y: 2 }), { rows: [HD1, HD2], con_nua: 0 });
    var c = chu(m.khung);
    dung('bày tên, số, dấu hiệu, người đặt: ' + c, c.indexOf('CÔNG TY MẪU') >= 0 && c.indexOf('Hoá đơn số 1234') >= 0 && c.indexOf('Đúng số hoá đơn') >= 0 && c.indexOf('người đặt Chị Mẫu') >= 0);
    bang('tổng', chu(id(m, 'skcHdTong')), 'Đã chọn 1 hoá đơn, đủ 300.000 đ.');
    bam(id(m, 'skcHdOk')); await tick(); await tick();
    bang('gửi đúng tờ', goiCua(m, 'vagabond.sao_ke_duyet.lap_thu_hoa_don').map(function (x) { return [x.ts.giao_dich, x.ts.ds]; }), [['BT-MAU-9', '["SI-MAU-1"]']]);
    dung('hộp hỏi nói chưa vào sổ', m.g._hoi[1].indexOf('chưa vào sổ') >= 0);
    dung('quay về màn khoản, không còn nút', chu(m.khung).indexOf('PE-MAU') >= 0 && !id(m, 'skcTraHd'));
  });

  await ca('khách chuyển dư: nút khoá và nói dư bao nhiêu; bỏ tick hết cũng khoá; chuyển ít hơn thì nói còn nợ bao nhiêu', async function () {
    var m = await mo(Object.assign({}, KHAC, { tien: 1060000, so_goi_y: 1 }), { rows: [HD1, HD2], con_nua: 0 });
    dung('dư: ' + chu(id(m, 'skcHdTong')), chu(id(m, 'skcHdTong')).indexOf('dư 60.000 đ') >= 0 && id(m, 'skcHdOk').disabled === true);
    bam(m.khung.querySelectorAll('[data-skchd]')[0]);
    dung('bỏ tick', chu(id(m, 'skcHdTong')) === 'Chưa chọn hoá đơn nào.' && id(m, 'skcHdOk').disabled === true);
    bang('trả một phần', m.g.skcTongHd(50000, { a: HD2 }), { duoc: 1, cau: 'Đã chọn 1 hoá đơn, còn nợ 200.000 đ. Khách trả một phần, sau khoản này còn 150.000 đ.' });
  });

  await ca('tờ vừa công nợ vừa phần trả ngay, tiền không đúng phần nào: phải chọn phần rồi mới bấm được, gửi đúng phần; đổi hoá đơn thì hỏi lại', async function () {
    var HN = Object.assign({}, HD1, { con: 1000000, no: 500000, tra_ngay: 500000 });
    var m = await mo(Object.assign({}, KHAC, { tien: 500000 }), { rows: [HN, HD2], con_nua: 0 });
    dung('hỏi: ' + chu(id(m, 'skcHdTong')), chu(id(m, 'skcHdTong')).indexOf('Khách đang trả phần nào') >= 0 && id(m, 'skcHdOk').disabled === true);
    bang('hai nút', m.khung.querySelectorAll('[data-skcphan]').length, 2);
    bam(q(m, '[data-skcphan="ngay"]'));
    dung('chọn xong: ' + chu(id(m, 'skcHdTong')), chu(id(m, 'skcHdTong')).indexOf('phần trả ngay, đủ 500.000') >= 0 && !id(m, 'skcHdOk').disabled);
    bam(m.khung.querySelectorAll('[data-skchd]')[1]);
    bang('đổi hoá đơn thì bỏ lựa chọn cũ', m.g.skcHd.phan, '');
    bam(m.khung.querySelectorAll('[data-skchd]')[1]); bam(q(m, '[data-skcphan="ngay"]'));
    bam(id(m, 'skcHdOk')); await tick(); await tick();
    bang('gửi phần', goiCua(m, 'vagabond.sao_ke_duyet.lap_thu_hoa_don').map(function (x) { return x.ts.phan; }), ['ngay']);
    var H7 = { a: { con: 1000000, no: 700000, tra_ngay: 300000 } };
    bang('đúng phần trả ngay: chọn sẵn, đổi được', [m.g.skcTongHd(300000, H7).phan, m.g.skcTongHd(300000, H7, 'no').phan], ['ngay', 'no']);
    bang('200.000: hỏi; 500.000: phần trả ngay không đủ chỗ; 800.000: không nhận', [m.g.skcTongHd(200000, H7).hoi, m.g.skcTongHd(500000, H7, 'ngay').duoc, m.g.skcTongHd(500000, H7, 'no').duoc, m.g.skcTongHd(800000, H7, 'no').duoc], [1, 0, 1, 0]);
  });

  await ca('gõ tìm: tờ đã tick không mất, ô tìm không bị thay; không có gì thì có câu chỉ đường', async function () {
    var m = await mo(Object.assign({}, KHAC, { tien: 500000 }), function (ts) { return { rows: ts.tim ? [HD2] : [HD1], con_nua: 0 }; });
    var o = id(m, 'skcHdTim'); o.value = '1235'; o.oninput();
    await new Promise(function (x) { setTimeout(x, 340); });
    bang('hai tờ', m.khung.querySelectorAll('[data-skchd]').length, 2);
    dung('cùng ô tìm', id(m, 'skcHdTim') === o);
    bam(m.khung.querySelectorAll('[data-skchd]')[1]);
    bang('chọn đủ hai', chu(id(m, 'skcHdTong')), 'Đã chọn 2 hoá đơn, đủ 500.000 đ.');
    var r = await mo(Object.assign({}, KHAC, {}), { rows: [], con_nua: 0 });
    dung('rỗng', chu(r.khung).indexOf('Gõ tên công ty') >= 0 && id(r, 'skcHdOk').disabled === true);
  });

  await ca('đã có phiếu thu, người không có quyền ghi sổ, tiền ra: không có nút', async function () {
    for (var i = 0; i < 3; i++) {
      TRA = { 'vagabond.sao_ke_cho.danh_sach': SK([Object.assign({}, KHAC, [{ da_co_phieu: 'PE-1' }, {}, { chieu: 'ra' }][i])], i === 1 ? { duyet_duoc: 0 } : {}) };
      var m = dungMoi();
      await m.g.go(m.g.scrSaoKeCho); await tick();
      bam(m.khung.querySelectorAll('[data-skc]')[0]); await tick();
      dung('trường hợp ' + i, !id(m, 'skcTraHd'));
    }
  });

  console.log('\n  v1396 Khách trả hoá đơn còn nợ: ' + ket.dat + ' ca dat, ' + ket.hong + ' ca hong');
  process.exit(ket.hong ? 1 : 0);
})();
