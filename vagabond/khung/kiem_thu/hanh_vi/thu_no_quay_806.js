/* v806 (#761): cà thẻ tại quầy (POS) cho bill còn nợ, màn bill quầy.
 *
 * Nạp NGUYÊN phần v806 của 10-bill-quay.js (từ dòng mốc "v806 (#761): CÀ THẺ
 * TẠI QUẦY" tới hết tệp), máy chủ giả, dữ liệu giả. In JSON kết quả từng ca;
 * ca Python (khung/kiem_thu/thu_thu_no_quay_806.py) đọc và chốt.
 *
 *   node thu_no_quay_806.js
 */
'use strict';
var fs = require('fs');
var path = require('path');
var vm = require('vm');
var domGia = require('./dom_gia.js');

var BEP = path.resolve(__dirname, '..', '..', '..', 'public', 'js', 'bep');
var NGUON = fs.readFileSync(path.join(BEP, '10-bill-quay.js'), 'utf8');
var MOC = NGUON.indexOf('v806 (#761): CÀ THẺ TẠI QUẦY');
if (MOC < 0) throw new Error('Không thấy phần v806 trong 10-bill-quay.js');
var PHAN = NGUON.slice(NGUON.lastIndexOf('/*', MOC));
async function nghi() { for (var i = 0; i < 12; i++) await Promise.resolve(); await new Promise(function (r) { setImmediate(r); }); }

function xem(k) {
  var x = { si: 'HD-GIA-0001', ten_khach: 'Khách Giả Định', tong: 500000, da_thu: 200000, con_no: 300000, quay: 'QG1', chan: '',
    phieu_doi: '', duoc_thu: 1, da_thu_pos: [],
    pt: [{ ten: 'Thẻ - ShinhanBank', nhan: 'Mã chuẩn chi 6 ký tự', vd: '046327', chua_khai_tk: 0 },
      { ten: 'Thẻ - Payoo', nhan: 'Số tham chiếu', vd: '249853', chua_khai_tk: 1 }] };
  return Object.assign(x, k || {});
}
function loiXacNhan(m) { var e = new Error(m); e.exc_type = 'ValidationError'; return e; }

function boiCanh(mayChu) {
  var goi = [], bao = [], kho = {};
  var g = {
    console: console, JSON: JSON, Math: Math, Number: Number, String: String, Object: Object, Array: Array, Date: Date,
    Promise: Promise, Error: Error, RegExp: RegExp, setTimeout: function (f) { f(); return 1; },
    document: domGia.taiLieuGia(), __goi: goi, __bao: bao,
    localStorage: { getItem: function (k) { return k in kho ? kho[k] : null; }, setItem: function (k, v) { kho[k] = String(v); },
      removeItem: function (k) { delete kho[k]; } },
    __api: function (m, a) {
      goi.push({ m: m, a: JSON.parse(JSON.stringify(a)), cho: kho.vgbThuNoCho || null });
      var r = mayChu[m];
      if (typeof r === 'function') return r(a);
      return Promise.resolve(r || {});
    },
  };
  g.window = g;
  vm.createContext(g);
  vm.runInContext([
    'function h(s) { return String(s == null ? "" : s); } function money(x) { return String(Math.round(+x || 0)); }',
    'function busy() {} function toast(c) { __bao.push(c); }',
    'function posChipNut(a, t) { return "<button " + a + ">" + t + "</button>"; }',
    'function api(m, a) { return __api(m, a); }',
    'function scrPosBill(si) { __bao.push("ve_lai:" + si); }',
  ].join('\n'), g);
  vm.runInContext(PHAN, g);
  var o = g.document.createElement('div'); o.id = 'pbThuNo'; g.document.body.appendChild(o);
  g.__kho = kho;
  return g;
}

function tim(g, chon) { return g.document.body.querySelector(chon); }
function soGoi(g, m) { return g.__goi.filter(function (x) { return x.m === m; }).length; }
function chu(g) { return String(g.document.body.innerHTML); }

async function moSheetToiBuoc2(g, maThe, tich) {
  tim(g, '#tnqMo').click(); await nghi();
  tim(g, '[data-tnqpt="Thẻ - ShinhanBank"]').click(); await nghi();
  tim(g, '[data-tnqbd]').click(); await nghi();
  if (tich) { var c = tim(g, '#tnqOk'); c.checked = true; c.dispatchEvent(domGia.suKien('change', {}, c)); }
  if (maThe != null) { var m = tim(g, '#tnqMa'); m.value = maThe; m.dispatchEvent(domGia.suKien('input', {}, m)); }
}

async function caThanhCong() {
  var g = boiCanh({
    'vagabond.thu_no_quay.xem_truoc': function () { return Promise.resolve(xem()); },
    'vagabond.thu_no_quay.thu': function () { return Promise.resolve({ ok: 1, da_co: 0, pe: 'PE-GIA-1', so: 300000, con_no: 0 }); },
  });
  await g.tnqKhoi('HD-GIA-0001', 'QG1'); await nghi();
  var kq = { khoi: chu(g).indexOf('Còn nợ') >= 0 && chu(g).indexOf('300000') >= 0, co_nut: !!tim(g, '#tnqMo') };
  await moSheetToiBuoc2(g, null, false);
  kq.buoc1_doc_lai = soGoi(g, 'vagabond.thu_no_quay.xem_truoc');
  kq.payoo_chua_khai_khong_chon_duoc = !tim(g, '[data-tnqpt="Thẻ - Payoo"]');
  kq.sheet_bay_bill = chu(g).indexOf('HD-GIA-0001') >= 0 && chu(g).indexOf('Tổng') >= 0 && chu(g).indexOf('Đã thu') >= 0;
  /* Chưa tích máy thành công: không gọi ghi. */
  var m = tim(g, '#tnqMa'); m.value = 'f6 2221'; m.dispatchEvent(domGia.suKien('input', {}, m));
  tim(g, '[data-tnqok]').click(); await nghi();
  kq.chua_tich_khong_goi = soGoi(g, 'vagabond.thu_no_quay.thu') === 0 && chu(g).indexOf('tích ô xác nhận') >= 0;
  var c = tim(g, '#tnqOk'); c.checked = true; c.dispatchEvent(domGia.suKien('change', {}, c));
  tim(g, '[data-tnqok]').click(); await nghi();
  var lan = g.__goi.filter(function (x) { return x.m === 'vagabond.thu_no_quay.thu'; });
  kq.goi_thu = lan.length;
  kq.tham_so = lan[0] ? lan[0].a : null;
  kq.giu_cho_truoc_khi_goi = !!(lan[0] && lan[0].cho && JSON.parse(lan[0].cho).ma === 'F62221');
  kq.xoa_cho_sau_ok = !g.__kho.vgbThuNoCho;
  kq.ve_lai = g.__bao.indexOf('ve_lai:HD-GIA-0001') >= 0;
  return kq;
}

async function caMatPhanHoi() {
  var daGhi = false;
  var g = boiCanh({
    'vagabond.thu_no_quay.xem_truoc': function () { return Promise.resolve(xem()); },
    'vagabond.thu_no_quay.thu': function () { daGhi = true; return Promise.reject(new Error('timeout')); },
    'vagabond.thu_no_quay.kiem_lan_thu': function () { return Promise.resolve(daGhi ? { co: 1, pe: 'PE-GIA-2', so: 300000 } : { co: 0 }); },
  });
  await g.tnqKhoi('HD-GIA-0001', 'QG1'); await nghi();
  await moSheetToiBuoc2(g, 'F62221', true);
  tim(g, '[data-tnqok]').click(); await nghi();
  var kq = { con_cho: !!g.__kho.vgbThuNoCho, bao_khong_ca_lai: g.__bao.some(function (b) { return /KHÔNG cà thẻ lại/.test(b); }) };
  /* Mở lại bill: khối hiện Kiểm tra lại, không có nút cà thẻ mới. */
  tim(g, '#pbThuNo').innerHTML = '';
  await g.tnqKhoi('HD-GIA-0001', 'QG1'); await nghi();
  kq.co_kiem_lai = !!tim(g, '#tnqKiem');
  kq.an_nut_ca_moi = !tim(g, '#tnqMo');
  tim(g, '#tnqKiem').click(); await nghi();
  kq.goi_kiem = soGoi(g, 'vagabond.thu_no_quay.kiem_lan_thu');
  kq.goi_thu_lai = soGoi(g, 'vagabond.thu_no_quay.thu');
  kq.xoa_cho = !g.__kho.vgbThuNoCho;
  return kq;
}

async function caChuaGhiThiGuiLaiCungMa() {
  var g = boiCanh({
    'vagabond.thu_no_quay.xem_truoc': function () { return Promise.resolve(xem()); },
    'vagabond.thu_no_quay.kiem_lan_thu': function () { return Promise.resolve({ co: 0 }); },
    'vagabond.thu_no_quay.thu': function () { return Promise.resolve({ ok: 1, da_co: 0, pe: 'PE-GIA-3', so: 300000 }); },
  });
  g.__kho.vgbThuNoCho = JSON.stringify({ si: 'HD-GIA-0001', quay: 'QG1', pt: 'Thẻ - ShinhanBank', ma: 'F62221', so: 300000, luc: '2026-12-14 10:00:00',
    args: { si: 'HD-GIA-0001', quay: 'QG1', pt: 'Thẻ - ShinhanBank', so: 300000, con_bao: 300000, ma: 'F62221', may_ok: 1 } });
  await g.tnqKhoi('HD-GIA-0001', 'QG1'); await nghi();
  tim(g, '#tnqKiem').click(); await nghi();
  var lan = g.__goi.filter(function (x) { return x.m === 'vagabond.thu_no_quay.thu'; });
  return { goi_thu: lan.length, cung_ma: lan[0] ? lan[0].a.ma : '', xoa_cho: !g.__kho.vgbThuNoCho };
}

async function caManCu() {
  var lan = 0;
  var g = boiCanh({
    'vagabond.thu_no_quay.xem_truoc': function () { lan++; return Promise.resolve(lan === 1 ? xem() : xem({ con_no: 0, da_thu: 500000, duoc_thu: 0 })); },
  });
  await g.tnqKhoi('HD-GIA-0001', 'QG1'); await nghi();
  tim(g, '#tnqMo').click(); await nghi();
  tim(g, '[data-tnqpt="Thẻ - ShinhanBank"]').click(); await nghi();
  tim(g, '[data-tnqbd]').click(); await nghi();
  return { khong_sang_buoc2: !tim(g, '#tnqOk'), bao_chua_ca: g.__bao.some(function (b) { return /CHƯA cà thẻ/.test(b); }),
    goi_thu: soGoi(g, 'vagabond.thu_no_quay.thu') };
}

async function caTuChoi() {
  var g = boiCanh({
    'vagabond.thu_no_quay.xem_truoc': function () { return Promise.resolve(xem()); },
    'vagabond.thu_no_quay.thu': function () { return Promise.reject(loiXacNhan('Mã chuẩn chi F62221 của Thẻ - ShinhanBank đã ghi cho hoá đơn HD-GIA-0002.')); },
  });
  await g.tnqKhoi('HD-GIA-0001', 'QG1'); await nghi();
  await moSheetToiBuoc2(g, 'F62221', true);
  tim(g, '[data-tnqok]').click(); await nghi();
  return { xoa_cho: !g.__kho.vgbThuNoCho, bao_huy_tren_may: chu(g).indexOf('huỷ giao dịch trên máy thẻ') >= 0,
    noi_ly_do: chu(g).indexOf('HD-GIA-0002') >= 0 };
}

async function caQuaSoNo() {
  var g = boiCanh({ 'vagabond.thu_no_quay.xem_truoc': function () { return Promise.resolve(xem()); } });
  await g.tnqKhoi('HD-GIA-0001', 'QG1'); await nghi();
  tim(g, '#tnqMo').click(); await nghi();
  tim(g, '[data-tnqpt="Thẻ - ShinhanBank"]').click(); await nghi();
  var s = tim(g, '#tnqSo'); s.value = '350000'; s.dispatchEvent(domGia.suKien('input', {}, s));
  tim(g, '[data-tnqbd]').click(); await nghi();
  return { chan: chu(g).indexOf('Số thu phải từ') >= 0 && !tim(g, '#tnqOk'), doc_lai: soGoi(g, 'vagabond.thu_no_quay.xem_truoc') };
}

async function caHetNo() {
  var g = boiCanh({ 'vagabond.thu_no_quay.xem_truoc': function () { return Promise.resolve(xem({ con_no: 0, da_thu: 500000, duoc_thu: 0 })); } });
  await g.tnqKhoi('HD-GIA-0001', 'QG1'); await nghi();
  return { rong: tim(g, '#pbThuNo').innerHTML === '', khong_nut: !tim(g, '#tnqMo') };
}

async function caChuaMoCa() {
  var g = boiCanh({ 'vagabond.thu_no_quay.xem_truoc': function () { return Promise.resolve(xem({ duoc_thu: 0, chan: 'Quầy QG1 chưa mở ca.' })); } });
  await g.tnqKhoi('HD-GIA-0001', 'QG1'); await nghi();
  return { khong_nut: !tim(g, '#tnqMo'), noi_ly_do: chu(g).indexOf('chưa mở ca') >= 0 };
}

(async function () {
  process.stdout.write(JSON.stringify({
    thanh_cong: await caThanhCong(),
    mat_phan_hoi: await caMatPhanHoi(),
    gui_lai_cung_ma: await caChuaGhiThiGuiLaiCungMa(),
    man_cu: await caManCu(),
    tu_choi: await caTuChoi(),
    qua_so_no: await caQuaSoNo(),
    het_no: await caHetNo(),
    chua_mo_ca: await caChuaMoCa(),
  }));
})().catch(function (e) { process.stderr.write(String(e && e.stack || e)); process.exit(1); });
