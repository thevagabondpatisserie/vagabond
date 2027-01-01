/* v757 (góp ý quầy 09/12/2026): khách đã chuyển khoản thì thẻ Tạo đơn hiện chip "Đã trả tiền", không còn
 * nút Gửi lại QR; bấm đơn đã lên để xem lại; tab Thông tin có mục Đơn đã đặt, bấm từng đơn mở bảng xem lại.
 * v1082 (anh Việt 26/12/2026): đơn nằm ĐẦU tab Thông tin, có ảnh món, chip ngày nhận, bấm thì xổ chi tiết gọn tại chỗ;
 * đơn Tạm có nút Xác nhận đơn, không có nút QR; đơn chưa báo khách có nút Gửi xác nhận.
 * Chạy THẬT htkVeKhach, htkTaoDon, htkVeDon, htkThongTin, htkDonCuaKhach, htkGanDon trên DOM giả.
 *
 *   node xem_don_757.js [đường 97-hop-thu.js]     in JSON kết quả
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
function dongVar(ten) {
  var m = new RegExp('\\nvar ' + ten + ' = [^\\n]*\\n').exec(src);
  return m ? m[0] : '';
}
if (!dg.ElementGia.prototype.insertAdjacentHTML) {
  dg.ElementGia.prototype.insertAdjacentHTML = function (_, html) { var self = this; dg.doc(html).forEach(function (c) { self.appendChild(c); }); };
}
var cuon = [];
dg.ElementGia.prototype.scrollIntoView = function () { cuon.push(this); };

var HOM = '2026-12-20';
var hen = [];
var goi = [], tham = [], traLoiApi = {}, hongApi = 0, chuaRo = 0;
var cho = [];          /* lời trả gợi ý Goong đang giữ */
var thieuMay = null;   /* máy chủ trả gì cho xem_tong */
var napDs = 0;
var ctGiu = null;      /* đặt thì lời trả chi tiết địa chỉ bị giữ, trả bằng choCt */
var choCt = [];
var choAi = [];        /* lời trả Điền từ chat đang giữ */
var thongBao = [];

var tl = dg.taiLieuGia();
var vgb = tl.createElement('div'); vgb.setAttribute('id', 'vgb'); tl.body.appendChild(vgb);
var vf = tl.createElement('div'); vf.setAttribute('class', 'vf'); vgb.appendChild(vf);
var qs = tl.querySelector;
tl.querySelector = function (c) { return c === '#vgb .vf' ? vf : qs.call(tl, c); };


var DON_TRA = { name: 'DHT-A', ma_don: '90001', tong: 870000, gui_luc: '2026-12-09 12:03:00', noi_len: 'Pancake', ten: 'Chị Thử', sdt: '0900000001',
  ngay: '2026-12-24', khung_gio: '14h - 16h', tai_quay: 0, cua_hang: 'Làm và giao từ 9TCV', dia_chi: '5 Đường Thử, Phường Thử',
  nguoi_nhan: 'Anh Nhận · 0900000003', mon: [{ ten: 'Bánh Thử Một', sl: 2, gia: 425000, anh: '' }], phi_giao: 20000,
  loi_chuc: 'Mừng Giáng sinh', ghi_chu: '', thanh_toan: 'Chuyển khoản QR', tien: { ma: 'da_tra', chu: 'Đã trả tiền', mau: 'xa' } };
var DON_CHO = JSON.parse(JSON.stringify(DON_TRA));
DON_CHO.name = 'DHT-B'; DON_CHO.ma_don = '90002'; DON_CHO.tai_quay = 1; DON_CHO.da_gui_ma = 1; DON_CHO.dia_chi = ''; DON_CHO.nguoi_nhan = ''; DON_CHO.cua_hang = 'Khách nhận tại 9TCV';
DON_CHO.tien = { ma: 'cho_tra', chu: 'Chờ khách trả', mau: 'va' };
var dsDon = [DON_TRA, DON_CHO];
function dl(x) { return { name: x.name, ma_don: x.ma_don, tong: x.tong, gui_luc: x.gui_luc, link_tt: '/tt?m=gia', phieu_dat: '', the: 0, xem: x, tien: x.tien }; }
var may = { p: null };
function duLieu() {
  return {
    ht: { kenh: 'zalo', ten_kenh: 'Zalo', ten_kenh_khach: 'Chị Thử', khach: '', nguon: 'Zalo' },
    p: { ten: '', sdt: '', mon: [], tai_quay: 0, nguoi_nhan_la_nguoi_dat: 1, cua_hang: 'D1' }, ma: '', trang_thai: 'Nháp', tong: {},
    cua_hang: [{ ma: 'D1', nhan: 'Pickup tại 9TCV', ngan: '9TCV', dia_chi: '9 Đường Thử' }], khung_gio: ['14h - 16h'], sales: [],
    da_len: dsDon.map(dl), diem_club: 0, thanh_toan: [{ ma: 'chuyen_khoan', ten: 'Chuyển khoản', dung: 1, giai_thich: 'QR' }], ai: 0
  };
}
function thongTin() {
  return { ht: { ten_hien: 'Chị Thử', kenh: 'zalo', sdt: '0900000001', giai_doan: 'Đã nhận' }, khach: null, kenh: [], ghi_chu: [], goi_y_khach: [], don: dsDon };
}
var ctx = {
  console: console, Promise: Promise, JSON: JSON, Math: Math, Date: Date, String: String, parseInt: parseInt,
  setTimeout: function (f, ms) { hen.push({ f: f, ms: ms }); return hen.length; },
  clearTimeout: function (i) { if (i && hen[i - 1]) hen[i - 1].f = null; },
  document: tl, window: { addEventListener: function () {} },
  HTK_M: 'm.', HTK_D: 'd.', HTK_MO: null, htkKhoa: (function () { var n = 0; return function () { return 'K' + (++n); }; })(),
  api: function (ten, a) {
    goi.push(ten); tham.push([ten, a]);
    if (ten === 'd.gui_xac_nhan' && hongApi) return Promise.reject('mất mạng');
    if (ten === 'd.gui_xac_nhan' && chuaRo) return Promise.resolve(a.chac ? { ok: 1, link: 'x' } : { ok: 0, hoi: 1 });
    if (ten === 'd.xac_nhan_don') return Promise.resolve(traLoiApi);
    if (ten === 'd.mo_tao_don') return Promise.resolve(duLieu());
    if (ten === 'm.thong_tin') return Promise.resolve(thongTin());
    if (ten === 'd.luu_nhap') { may.p = JSON.parse(a.du_lieu); return Promise.resolve({ ma: 'DHT-1', thieu: [] }); }
    if (ten === 'd.xem_tong') return Promise.resolve(thieuMay);
    if (ten === 'vagabond.dia_chi.goi_y_dia_chi') {
      var q = a.q;
      return new Promise(function (ok) { cho.push(function () { ok({ suggestions: [{ mo_ta: q + ' (gợi ý)', place_id: 'P-' + q }] }); }); });
    }
    if (ten === 'vagabond.dia_chi.chi_tiet_dia_chi') {
      if (ctGiu) return new Promise(function (ok) { choCt.push(function () { ok(ctGiu); }); });
      return Promise.resolve({ dia_chi: '12 Đường Thử, Phường Thử Một, Thành phố Thử', lat: 10.5, lng: 106.5, phuong: 'Phường Thử Một', tinh: 'Thành phố Thử' });
    }
    if (ten === 'm.mo') return Promise.resolve(may.m);
    if (ten === 'd.dien_tu_chat') return new Promise(function (ok) { choAi.push(function () { ok(may.dien); }); });
    return Promise.resolve({});
  },
  toast: function (c) { thongBao.push(c); }, busy: function () {}, sheet: function () {}, promptSheet: function () { return Promise.resolve(''); },
  confirmSheet: function () { return Promise.resolve(true); },
  h: function (x) { return String(x == null ? '' : x).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/"/g, '&quot;'); },
  today: function () { return HOM; }, money: function (n) { return String(+n || 0); }, anhMon: function () { return ''; },
  htkIc: function () { return ''; }, htkAv: function () { return '<span></span>'; }, htkTt: function (a, b) { return '<span class="hk-tt ' + a + '">' + b + '</span>'; },
  htkGio: function () { return ''; }, htkLoi: function (e) { return String(e); },
  htkSoDiaChi: function () {}, htkGuiQr: function () { return Promise.resolve(); }, htkHienTinVuaGui: function () {}, /* v1085, ca riêng ở chat_link_1085.js */
  htkSheet: function (td, than) { var box = tl.createElement('div'); box.setAttribute('class', 'shb'); box.innerHTML = '<div class="shh"><b>' + td + '</b></div>' + than; tl.body.appendChild(box); return { box: box, dong: function () { box.remove(); } }; },
  /* khung chat */
  htkRong: function () { return true; }, htkVeDaiTin: function () {}, htkVeSoan: function () {}, htkXuongDay: function () {},
  htkODay: function () { return true; }, htkGiuCu: function (cu, m2) { return m2; },
  htkHen: function (el, ms, f) { ctx._henChat = f; },
  htkLogo: function () { return ''; }, HTK_TEN_KENH: {}, htkSoNhip: function () { return null; }
};
ctx.vgbODangGo = function () { return null; }; ctx.vgbVeGiuO = function (g, html) { g.innerHTML = html; return false; };
vm.createContext(ctx);
vm.runInContext(dongVar('HTK_S2') + dongVar('HTK_SUA') + dongVar('HTK_O_DOI') + dongVar('HTK_LAP_LAI') + dongVar('HTK_DAU') + khoiNhap() + ['htkLuuNhap', 'htkLapLai', 'htkGopDau', 'htkDatDiaChi', 'htkVeKhach', 'htkChanNut', 'htkTaoDon', 'htkTaoDonLai', 'htkVeDon', 'htkVeTong', 'htkVePhiSi',
  'htkHoSoKenh', 'htkTenCh', 'htkOThieu', 'htkOCua', 'htkOTim', 'htkDanhDau', 'htkTenTran', 'htkNhanGoi', 'htkHangGoi', 'htkGhepAi', 'htkBoAi', 'htkGoiYMon', 'htkGiaMon', 'htkLaDiaNia', 'htkDatDiaNia', 'htkComboCung', 'htkComboChu', 'htkComboHtml', 'htkComboTuMay', 'htkQuaTangHtml', 'htkDoiMonQua', 'htkDiaNia', 'htkThemMonGoiY', 'htkLocGoiY', 'htkSalesChon', 'htkKhoaNhap', 'htkSao', 'htkThayP', 'htkGop3', 'htkGiuTro', 'htkSuaTay', 'htkBoSua', 'htkDoiAi', 'htkApDoi', 'htkApTuDien', 'htkThongTin', 'htkDonCuaKhach', 'htkDongDon', 'htkChiTietDon', 'htkChipNgay', 'htkCongNgay', 'htkXepDon', 'htkConTra', 'htkGanDon', 'htkChotDon', 'htkGuiXacNhan',
  'htkNgay', 'htkNgayVn'].map(cat).join('\n') + '\n'.slice(0, 0) + ['htkDonCuaKhach', 'htkDongDon', 'htkChiTietDon', 'htkChipNgay', 'htkCongNgay', 'htkXepDon', 'htkConTra', 'htkGanDon', 'htkChotDon', 'htkGuiXacNhan'].map(function (t) { return 'this.' + t + ' = ' + t + ';'; }).join('') + 'this.htkVeKhach = htkVeKhach;', ctx);

async function xa() { for (var i = 0; i < 6; i++) await new Promise(function (r) { setImmediate(r); }); }
function chuCua(e) { return e ? String(e.textContent || '') : ''; }
function bangMo() { var ds = tl.body.querySelectorAll('.shb'); return ds.length ? ds[ds.length - 1] : null; }

(async function () {
  var kq = {};
  var el = tl.createElement('div'); tl.body.appendChild(el);
  await ctx.htkVeKhach(el, 'HT-1', 1, { chan: 1 }); await xa(); await xa();
  var kb = el.querySelector('.hk-kb');
  function nut(g) { return g.querySelectorAll('button').map(function (b) { return chuCua(b).trim(); }); }
  function dongDon() { return kb.querySelectorAll('.hk-dh').map(function (g) { return { don: g.querySelector('[data-xemdon]').getAttribute('data-xemdon'), chip: g.querySelectorAll('.hk-tt').map(chuCua), nut: nut(g), ct: g.querySelector('.ct') ? 1 : 0 }; }); }
  function bam(ma) { kb.querySelectorAll('[data-xemdon]').filter(function (r) { return r.getAttribute('data-xemdon') === ma; })[0].onclick(); }
  kq.tao_don = dongDon();
  bam('DHT-A'); await xa();
  var ct = chuCua(kb.querySelector('.ct'));
  kq.xo = { thieu: ['Bánh Thử Một', 'Mừng Giáng sinh', '5 Đường Thử, Phường Thử', 'Anh Nhận', '14h - 16h · 24/12/2026', 'Giao tới'].filter(function (c) { return ct.indexOf(c) < 0; }), nut: dongDon()[0].nut };
  await ctx.htkVeKhach(el, 'HT-1', 0, { chan: 1 }); await xa(); await xa();
  kb = el.querySelector('.hk-kb');
  var chu = chuCua(kb);
  kq.thong_tin = { so_don: dongDon().length, dau: chu.indexOf('Đơn của khách') >= 0 && chu.indexOf('Đơn của khách') < chu.indexOf('Các kênh của khách') ? 1 : 0 };
  bam('DHT-A'); bam('DHT-B'); await xa();
  ct = chuCua(kb.querySelector('.ct'));
  kq.mot_don = { mo: dongDon().map(function (x) { return x.ct; }), co_quay: ct.indexOf('Nhận tại quầy') >= 0 ? 1 : 0, khong_giao: ct.indexOf('Giao tới') < 0 ? 1 : 0 };
  bam('DHT-B'); kq.dong_lai = dongDon().map(function (x) { return x.ct; });

  /* Đơn Tạm: nút Xác nhận đơn ngay ngoài, không QR, không Gửi xác nhận. */
  var TAM = Object.assign({}, DON_TRA, { name: 'DHT-T', ma_don: '90003', tam: 1, sua_duoc: 1, tien: { ma: 'cho_tra', chu: 'Chờ khách trả', mau: 'va' } });
  dsDon = [TAM];
  await ctx.htkVeKhach(el, 'HT-1', 0, { chan: 1 }); await xa(); await xa();
  kb = el.querySelector('.hk-kb');
  kq.tam = dongDon(); bam('DHT-T'); kq.tam_xo = dongDon()[0].nut;
  goi.length = 0; tham.length = 0; traLoiApi = { loi_nhan: 'Đã xác nhận' };
  await kb.querySelector('[data-chotdon]').onclick(); await xa();
  kq.chot = { goi: tham.filter(function (x) { return x[0] === 'd.xac_nhan_don'; }), nap_lai: goi.indexOf('m.thong_tin') >= 0 ? 1 : 0 };
  /* Gửi xác nhận: máy chủ lỗi rồi bấm lại vẫn một khoá, khách không nhận hai tin. */
  dsDon = [Object.assign({}, DON_TRA)];
  await ctx.htkVeKhach(el, 'HT-1', 0, { chan: 1 }); await xa(); await xa();
  kb = el.querySelector('.hk-kb'); tham.length = 0; hongApi = 1;
  await kb.querySelector('[data-guixn]').onclick(); await xa(); hongApi = 0;
  await kb.querySelector('[data-guixn]').onclick(); await xa();
  var xn = tham.filter(function (x) { return x[0] === 'd.gui_xac_nhan'; }).map(function (x) { return x[1].khoa_gui; });
  /* Tin trước chưa rõ tới khách: hỏi Sales, chắc rồi mới gửi bằng khoá mới. */
  tham.length = 0; chuaRo = 1;
  await kb.querySelector('[data-guixn]').onclick(); await xa(); chuaRo = 0;
  var ro = tham.filter(function (x) { return x[0] === 'd.gui_xac_nhan'; }).map(function (x) { return x[1]; });
  kq.chua_ro = { chac: ro.map(function (a) { return a.chac; }), khoa_moi: ro[0].khoa_gui !== ro[1].khoa_gui ? 1 : 0 };
  kq.xac_nhan = { lan: xn.length, mot_khoa: xn[0] && xn[0] === xn[1] ? 1 : 0 };

  /* Chưa có đơn: không vẽ khối rỗng. */
  dsDon = [];
  await ctx.htkVeKhach(el, 'HT-1', 0, { chan: 1 }); await xa(); await xa();
  kb = el.querySelector('.hk-kb');
  kq.rong = chuCua(kb).indexOf('Đơn của khách') < 0 ? 1 : 0;
  ct = ctx.htkChiTietDon(Object.assign({}, DON_TRA, { phi_giao: 0, mien_phi: 1, giam: 10000 }));
  kq.mien_phi = { mien: ct.indexOf('Miễn phí') >= 0 ? 1 : 0, giam: ct.indexOf('-10000 đ') >= 0 ? 1 : 0 };
  /* THUẦN: chip ngày nhận, thứ tự đơn, cuối năm. */
  function c(ng, hom, ma) { return ctx.htkChipNgay({ ngay: ng, tien: { ma: ma || '' } }, hom).join('|'); }
  kq.chip = [c('2026-12-31', '2026-12-31'), c('2027-01-01', '2026-12-31'), c('2027-01-05', '2026-12-31'), c('2026-12-28', '2026-12-26'), c('2026-12-25', '2026-12-26'), c('2026-12-28', '2026-12-26', 'da_huy'), c('', '2026-12-26')];
  kq.xep = ctx.htkXepDon([{ name: 'cu', ngay: '2026-12-01', gui_luc: '1' }, { name: 'xa', ngay: '2027-01-09' }, { name: 'huy', ngay: '2026-12-27', gui_luc: '0', tien: { ma: 'da_huy' } }, { name: 'gan', ngay: '2026-12-26' }], '2026-12-26').map(function (x) { return x.name; });
  var bon = [1, 2, 3, 4, 5].map(function (i) { return Object.assign({}, DON_TRA, { name: 'X' + i, ngay: '2026-12-2' + i }); });
  function dem(tt) { return ctx.htkDonCuaKhach(bon, tt).split('data-xemdon=').length - 1; }
  kq.nhieu = [dem({}), dem({ het: 1 }), dem({ mo: 'X5' })];
  console.log(JSON.stringify(kq));
})().catch(function (e) { console.log(JSON.stringify({ loi: String(e && e.stack || e) })); });
