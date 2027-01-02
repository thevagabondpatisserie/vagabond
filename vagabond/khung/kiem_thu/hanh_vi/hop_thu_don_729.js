/* v729 Codex #671 vòng 5: chạy THẬT thẻ Tạo đơn của 97-hop-thu.js (htkVeKhach, htkTaoDon,
 * htkVeDon, lưu nháp) trên DOM giả của bộ hành vi.
 *
 *   Sales bấm Tra phí (GreenSM trả chậm), chuyển sang Thông tin, mở lại Tạo đơn và sửa ghi chú.
 *   Lời trả của lượt cũ tới sau: không được ghi đè nháp mới, không được vẽ lại thẻ cũ.
 *   Cùng đường đó cho Tra mã số thuế. Trên điện thoại, thanh nút dưới đáy giữ nút của lượt mới.
 *
 *   node hop_thu_don_729.js [đường 97-hop-thu.js]     in JSON kết quả
 */
'use strict';
var fs = require('fs');
var path = require('path');
var vm = require('vm');
var dg = require('./dom_gia.js');

var TEP = process.argv[2] || path.resolve(__dirname, '..', '..', '..', 'public', 'js', 'bep', '97-hop-thu.js');
var src = fs.readFileSync(TEP, 'utf8');

function cat(ten) {
  var m = new RegExp('\\n(async )?function ' + ten + '\\(').exec(src);
  if (!m) throw new Error('Không thấy hàm ' + ten);
  return src.slice(m.index + 1, src.indexOf('\n}\n', m.index) + 3);
}
function khoiNhap() {
  var i = src.indexOf('\nvar HTK_NHAP');
  return src.slice(i + 1, src.indexOf('\n}\n', i) + 3);
}
/* Khai báo toàn cục một dòng (var HTK_S2 = ...;) nếu mã có. */
function dongVar(ten) {
  var m = new RegExp('\\nvar ' + ten + ' = [^\\n]*\\n').exec(src);
  return m ? m[0] : '';
}

/* DOM giả chưa có insertAdjacentHTML: thêm trong ca này, không đổi tệp dùng chung. */
if (!dg.ElementGia.prototype.insertAdjacentHTML) {
  dg.ElementGia.prototype.insertAdjacentHTML = function (_, html) { var self = this; dg.doc(html).forEach(function (c) { self.appendChild(c); }); };
}

var hen = [];
var goi = [];
var cho = [];
var may = { p: null };   /* nháp trên máy chủ */
var giuMo = false;       /* giữ lời trả mo_tao_don (đọc lại đơn sau Tạo đơn) */
var hoiQr = [];

function duLieu() {
  return {
    ht: { kenh: 'facebook', ten_kenh: 'Facebook', ten_kenh_khach: 'Chị Thử', khach: '', nguon: 'Facebook' },
    p: JSON.parse(JSON.stringify(may.p)), ma: 'DHT-1', trang_thai: 'Nháp', tong: {},
    cua_hang: [{ ma: 'D1', nhan: 'Cửa hàng D1' }], khung_gio: [], sales: [], da_len: [], diem_club: 0,
    thanh_toan: [{ ma: 'chuyen_khoan', ten: 'Chuyển khoản', dung: 1, giai_thich: 'QR' }]
  };
}

var tl = dg.taiLieuGia();
/* Điện thoại: thanh nút dưới đáy là khung .vf của #vgb (htkChanNut). DOM giả không hiểu bộ chọn
   lồng '#vgb .vf' nên trả thẳng khung đó. */
var vgb = tl.createElement('div'); vgb.setAttribute('id', 'vgb'); tl.body.appendChild(vgb);
var vf = tl.createElement('div'); vf.setAttribute('class', 'vf'); vgb.appendChild(vf);
var qs = tl.querySelector;
tl.querySelector = function (c) { return c === '#vgb .vf' ? vf : qs.call(tl, c); };
var ctx = {
  console: console, Promise: Promise, JSON: JSON, Math: Math, Date: Date, String: String, parseInt: parseInt,
  setTimeout: function (f, ms) { hen.push({ f: f, ms: ms }); return hen.length; },
  clearTimeout: function (i) { if (hen[i - 1]) hen[i - 1].f = null; },
  document: tl, window: { addEventListener: function () {} },
  HTK_M: 'm.', HTK_D: 'd.',
  api: function (ten, a) {
    goi.push(ten);
    if (ten === 'd.mo_tao_don') {
      var dl = duLieu();
      if (giuMo) { dl.da_len = [{ name: 'DHT-1', ma_don: '9001', tong: 0 }]; return new Promise(function (ok) { cho.push(function () { ok(dl); }); }); }
      return Promise.resolve(dl);
    }
    if (ten === 'd.luu_nhap') { may.p = JSON.parse(a.du_lieu); return Promise.resolve({ ma: 'DHT-1', thieu: [] }); }
    if (ten === 'd.len_don') return Promise.resolve({ ok: 1, ma_don: '9001', loi_nhan: 'Đã lên đơn' });
    if (ten === 'd.xem_tong') return Promise.resolve({ tong: {}, loi: [], thieu: [] });
    if (ten === 'd.tra_phi') return new Promise(function (ok) { cho.push(function () { ok({ phi: 62000, nguon: 'GreenSM' }); }); });
    if (ten === 'vagabond.api.tra_mst') return new Promise(function (ok) { cho.push(function () { ok({ ok: 1, ma_so_thue: '0300000001', ten: 'Công ty Cũ', dia_chi: 'x' }); }); });
    return Promise.resolve({});
  },
  toast: function () {}, busy: function () {}, sheet: function () {}, promptSheet: function () { return Promise.resolve(''); },
  h: function (x) { return String(x == null ? '' : x).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/"/g, '&quot;'); },
  money: function (n) { return String(+n || 0); }, anhMon: function () { return ''; },
  vgbODangGo: function () { return null; }, vgbVeGiuO: function (g, html) { g.innerHTML = html; return false; },
  htkIc: function () { return ''; }, htkAv: function () { return '<span></span>'; }, htkTt: function (a, b) { return '<span>' + b + '</span>'; },
  htkGio: function () { return ''; }, htkLoi: function (e) { return String(e); },
  /* Thẻ Thông tin giả: như thật, trên điện thoại thay thanh nút đáy bằng nút Tạo đơn cho khách. */
  htkThongTin: function (kb, ht, o) { kb.innerHTML = '<div class="card">Thông tin</div>'; if (o.chan) vf.innerHTML = '<button class="btn" data-sangdon>Tạo đơn cho khách</button>'; return Promise.resolve(); },
  htkSoDiaChi: function () {}, htkGuiQr: function (don) { hoiQr.push(don.ma_don); return Promise.resolve(); }
};
ctx.XHD_NHAC_MST = 'nhắc'; ctx.htkCungCty = function (a, b) { return a.mst === b.mst; };
vm.createContext(ctx);
vm.runInContext(dongVar('HTK_S2') + dongVar('HTK_SUA') + dongVar('HTK_O_DOI') + dongVar('HTK_LAP_LAI') + dongVar('HTK_DAU') + khoiNhap() + ['htkLuuNhap', 'htkLapLai', 'htkGopDau', 'htkDatDiaChi', 'htkVeKhach', 'htkChanNut', 'htkTaoDon', 'htkTaoDonLai', 'htkVeDon', 'htkVeTong', 'htkVePhiSi', 'htkTenCh', 'htkOThieu', 'htkOCua', 'htkOTim', 'htkDanhDau', 'htkTenTran', 'htkNhanGoi', 'htkHangGoi', 'htkGhepAi', 'htkBoAi', 'htkGoiYMon', 'htkGiaMon', 'htkLaDiaNia', 'htkDatDiaNia', 'htkComboCung', 'htkComboChu', 'htkComboHtml', 'htkComboTuMay', 'htkQuaTangHtml', 'htkDoiMonQua', 'htkDiaNia', 'htkThemMonGoiY', 'htkLocGoiY', 'htkSalesChon', 'htkKhoaNhap', 'htkSao', 'htkThayP', 'htkGop3', 'htkGiuTro', 'htkSuaTay', 'htkBoSua', 'htkDoiAi', 'htkApDoi', 'htkApTuDien'].map(cat).join('\n') +
  '\nthis.htkVeKhach = htkVeKhach; this.docNhap = function () { return HTK_NHAP; };', ctx);

async function xa() { for (var i = 0; i < 6; i++) await new Promise(function (r) { setImmediate(r); }); }
async function chayHen() { for (var v = 0; v < 4; v++) { var ds = hen.splice(0); for (var i = 0; i < ds.length; i++) if (ds[i].f) { ds[i].f(); await xa(); } } }
function bam(el, chon) { var n = el.querySelector(chon); if (!n || !n.onclick) throw new Error('không bấm được ' + chon); return n.onclick.call(n); }
function go(el, ten, v) { var n = el.querySelector('[data-o="' + ten + '"]'); n.value = v; n.oninput(); }

async function kichBan(nutTra) {
  hen = []; goi = []; cho = [];
  may.p = { ten: 'Chị Thử', dia_chi: '1 Lê Lợi', mon: [], ghi_chu: 'cũ', tai_quay: 0, nguoi_nhan_la_nguoi_dat: 1, vat: 1, mst: '0300000001', cua_hang: 'D1' };
  var el = tl.createElement('div'); tl.body.appendChild(el);
  var o = { chan: 1 };
  await ctx.htkVeKhach(el, 'A', 1, o); await xa();
  bam(el, nutTra); await xa();                       /* GreenSM / tra MST chưa trả lời */
  bam(el, '[data-tab="0"]'); await xa(); await chayHen();
  bam(el, '[data-tab="1"]'); await xa();
  go(el, 'ghi_chu', 'mới');                          /* Sales sửa tiếp ở lượt mới */
  var kbMoi = el.querySelector('.hk-kb').children[0];
  var nutMoi = vf.querySelector('[data-lendon]');
  cho.splice(0).forEach(function (f) { f(); }); await xa();   /* lời trả của lượt cũ tới */
  await chayHen();
  var nhap = ctx.docNhap();
  return {
    may_ghi_chu: may.p.ghi_chu,
    ve_lai_the_cu: el.querySelector('.hk-kb').children[0] !== kbMoi ? 1 : 0,
    doi_thanh_nut: vf.querySelector('[data-lendon]') !== nutMoi ? 1 : 0,
    nhap_cho: nhap ? nhap.S2.p.ghi_chu : null
  };
}

/* Cùng khung thẻ (không chuyển thẻ): Tra phí đang chờ thì bấm Tạo đơn, thẻ vẽ lại lượt mới trên
   CHÍNH khung đó (khung vẫn trên trang). Sales sửa ghi chú; lời trả tra phí của lượt cũ tới sau. */
async function kichBanTaoDon() {
  hen = []; goi = []; cho = [];
  may.p = { ten: 'Chị Thử', dia_chi: '1 Lê Lợi', mon: [], ghi_chu: 'cũ', tai_quay: 0, nguoi_nhan_la_nguoi_dat: 1, cua_hang: 'D1' };
  var el = tl.createElement('div'); tl.body.appendChild(el);
  await ctx.htkVeKhach(el, 'A', 1, { chan: 1 }); await xa();
  bam(el, '[data-traphi]'); await xa();
  await bam(vf, '[data-lendon]'); await xa(); await xa();
  go(el, 'ghi_chu', 'mới');
  cho.splice(0).forEach(function (f) { f(); }); await xa();
  await chayHen();
  return { may_ghi_chu: may.p.ghi_chu, len_don: goi.indexOf('d.len_don') >= 0 ? 1 : 0 };
}

/* Lời trả tới khi Sales còn ở thẻ Thông tin (chưa mở lại Tạo đơn). */
async function kichBanOThongTin() {
  hen = []; goi = []; cho = [];
  may.p = { ten: 'Chị Thử', dia_chi: '1 Lê Lợi', mon: [], ghi_chu: 'cũ', tai_quay: 0, nguoi_nhan_la_nguoi_dat: 1, cua_hang: 'D1' };
  var el = tl.createElement('div'); tl.body.appendChild(el);
  await ctx.htkVeKhach(el, 'A', 1, { chan: 1 }); await xa();
  bam(el, '[data-traphi]'); await xa();
  bam(el, '[data-tab="0"]'); await xa(); await chayHen();
  var luu = goi.filter(function (g) { return g === 'd.luu_nhap'; }).length;
  cho.splice(0).forEach(function (f) { f(); }); await xa();
  await chayHen();
  return { nut_day: vf.querySelector('[data-lendon]') ? 'Tạo đơn cũ' : vf.querySelector('[data-sangdon]') ? 'Thông tin' : '',
    luu_them: goi.filter(function (g) { return g === 'd.luu_nhap'; }).length - luu };
}

/* Tạo đơn chuyển khoản: đang đọc lại đơn để hỏi gửi QR thì Sales chuyển sang Thông tin. */
async function kichBanQr() {
  hen = []; goi = []; cho = []; hoiQr = [];
  may.p = { ten: 'Chị Thử', dia_chi: '1 Lê Lợi', mon: [], ghi_chu: 'cũ', tai_quay: 0, nguoi_nhan_la_nguoi_dat: 1, cua_hang: 'D1', thanh_toan: 'chuyen_khoan' };
  var el = tl.createElement('div'); tl.body.appendChild(el);
  await ctx.htkVeKhach(el, 'A', 1, { chan: 1 }); await xa();
  giuMo = true;
  var pd = bam(vf, '[data-lendon]'); await xa();
  giuMo = false;
  bam(el, '[data-tab="0"]'); await xa();
  cho.splice(0).forEach(function (f) { f(); }); await pd; await xa();
  return { hoi_qr: hoiQr.slice(), doc_lai: goi.filter(function (g) { return g === 'd.mo_tao_don'; }).length >= 2 ? 1 : 0 };
}

(async function () {
  var kq = {};
  kq.qr_sau_doc_lai = await kichBanQr();
  kq.o_thong_tin = await kichBanOThongTin();
  kq.tao_don_lai = await kichBanTaoDon();
  kq.tra_phi = await kichBan('[data-traphi]');
  kq.tra_mst = await kichBan('[data-tramst]');
  console.log(JSON.stringify(kq));
})().catch(function (e) { console.log(JSON.stringify({ loi: String(e && e.stack || e) })); });
