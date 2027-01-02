/* v777 (anh Việt 10/12/2026, prompt anh cùng Codex soạn): Gợi ý cho Sales và tự điền nháp đơn chạy THẬT trên DOM giả.
 *
 *   1. Hàng chip loại chat có đếm; chưa có loại và không lọc thì ẩn. Chip loại trên đầu hội thoại.
 *   2. Bong bóng chỉ Sales thấy; mỗi nút chỉ mở màn hay chèn câu (không gửi), câu mẫu đã xoá thì báo.
 *   3. Mở thẻ Tạo đơn khi trợ lý đã đọc: chỉ ô trống được điền, chữ Sales giữ, lưu MỘT lần; lần hỏi lại
 *      cùng tin không điền thêm, không lưu thêm; Sales đã xoá ô thì không điền lại.
 *   4. Khách đổi ngày, đổi số lượng: khung "Khách vừa đổi" cũ và mới; Áp dụng đổi đúng ô, Bỏ không hiện lại.
 *   5. Hai máy cùng sửa một nháp: máy chủ báo xung đột, ô máy kia vừa sửa giữ, ô máy này sửa giữ.
 *
 *   node goi_y_sales_777.js [đường 97-hop-thu.js]     in JSON {kq: {tên: [được, mong]}}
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

var hen = [];
var goi = [];
var cho = [];          /* lời trả gợi ý Goong đang giữ */
var thieuMay = null;   /* máy chủ trả gì cho xem_tong */
var napDs = 0;
var ctGiu = null;      /* đặt thì lời trả chi tiết địa chỉ bị giữ, trả bằng choCt */
var choCt = [];
var choAi = [];        /* lời trả Điền từ chat đang giữ */
var thongBao = [];
var luu = [];
var lam = [];

var tl = dg.taiLieuGia();
var vgb = tl.createElement('div'); vgb.setAttribute('id', 'vgb'); tl.body.appendChild(vgb);
var vf = tl.createElement('div'); vf.setAttribute('class', 'vf'); vgb.appendChild(vf);
var qs = tl.querySelector;
tl.querySelector = function (c) { return c === '#vgb .vf' ? vf : qs.call(tl, c); };

var may = { p: null, pb: 'pb0', n: 0 };
function duLieu() {
  return {
    ht: { kenh: 'facebook', ten_kenh: 'Facebook', ten_kenh_khach: 'Chị Thử', khach: '', nguon: 'Facebook' },
    p: JSON.parse(JSON.stringify(may.p)), ma: 'DHT-1', trang_thai: 'Nháp', tong: {},
    cua_hang: [{ ma: 'D1', nhan: 'Pickup tại 9TCV', ngan: '9TCV', dia_chi: '9 Đường Thử' }], khung_gio: ['9:00 - 11:00', '14:00 - 16:00'], sales: [], da_len: [], diem_club: 0,
    thanh_toan: [{ ma: 'chuyen_khoan', ten: 'Chuyển khoản', dung: 1, giai_thich: 'QR' }], ai: may.ai
  };
}

var ctx = {
  console: console, Promise: Promise, JSON: JSON, Math: Math, Date: Date, String: String, parseInt: parseInt,
  setTimeout: function (f, ms) { hen.push({ f: f, ms: ms }); return hen.length; },
  clearTimeout: function (i) { if (i && hen[i - 1]) hen[i - 1].f = null; },
  document: tl, window: { addEventListener: function () {} },
  HTK_M: 'm.', HTK_D: 'd.',
  api: function (ten, a) {
    goi.push(ten);
    if (ten === 'd.mo_tao_don') { var d0 = duLieu(); d0.tu_dien = JSON.parse(JSON.stringify(may.tdi || {})); d0.phien_ban = may.pb; return Promise.resolve(d0); }
    if (ten === 'd.luu_nhap') {
      luu.push(JSON.parse(a.du_lieu));
      if (a.phien_ban !== may.pb) return Promise.resolve({ ok: 0, xung_dot: 1, ma: 'DHT-1', p: JSON.parse(JSON.stringify(may.p)), phien_ban: may.pb });
      may.p = JSON.parse(a.du_lieu); may.pb = 'pb' + (++may.n); return Promise.resolve({ ok: 1, ma: 'DHT-1', thieu: [], phien_ban: may.pb });
    }
    if (ten === 'vagabond.hop_thu_goi_y.ai_cho') {
      var tra = JSON.parse(JSON.stringify(may.aicho || {}));
      if (may.giuAi) return new Promise(function (ok) { choAi.push(function () { ok(tra); }); });
      return Promise.resolve(tra);
    }
    if (ten === 'd.xem_tong') return Promise.resolve(thieuMay);
    if (ten === 'vagabond.hop_thu_goi_y.don_truoc') return Promise.resolve(JSON.parse(JSON.stringify(may.donTruoc || {})));
    if (ten === 'vagabond.dia_chi.goi_y_dia_chi') {
      var q = a.q;
      return new Promise(function (ok) { cho.push(function () { ok({ suggestions: [{ mo_ta: q + ' (gợi ý)', place_id: 'P-' + q }] }); }); });
    }
    if (ten === 'vagabond.dia_chi.chi_tiet_dia_chi') {
      if (ctGiu) return new Promise(function (ok) { choCt.push(function () { ok(ctGiu); }); });
      return Promise.resolve({ dia_chi: '12 Đường Thử, Phường Thử Một, Thành phố Thử', lat: 10.5, lng: 106.5, phuong: 'Phường Thử Một', tinh: 'Thành phố Thử' });
    }
    if (ten === 'm.mo') return Promise.resolve(may.m);
    if (ten === 'd.dien_tu_chat') return new Promise(function (ok) { choAi.push(function () { ok(JSON.parse(JSON.stringify(may.dien))); }); });
    return Promise.resolve({});
  },
  toast: function (c) { thongBao.push(c); }, busy: function () {}, sheet: function () {}, promptSheet: function () { return Promise.resolve(''); },
  confirmSheet: function () { return Promise.resolve(true); },
  h: function (x) { return String(x == null ? '' : x).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/"/g, '&quot;'); },
  money: function (n) { return String(+n || 0); }, anhMon: function () { return ''; },
  htkIc: function () { return ''; }, htkAv: function () { return '<span></span>'; }, htkTt: function (a, b) { return '<span>' + b + '</span>'; },
  htkGio: function () { return ''; }, htkLoi: function (e) { return String(e); },
  htkThongTin: function (kb) { kb.innerHTML = '<div class="card">Thông tin</div>'; return Promise.resolve(); },
  htkSoDiaChi: function () {}, htkGuiQr: function () { return Promise.resolve(); },
  htkSheet: function (td, than) { var box = tl.createElement('div'); box.innerHTML = than; tl.body.appendChild(box); return { box: box, dong: function () { box.remove(); } }; },
  /* khung chat */
  htkRong: function () { return true; }, htkVeDaiTin: function () {}, htkVeSoan: function () {}, htkXuongDay: function () {},
  htkODay: function () { return true; }, htkGiuCu: function (cu, m2) { return m2; },
  htkHen: function (el, ms, f) { if (ms === 15000) ctx._henTd = f; else ctx._henChat = f; },
  htkGuiMon: function (el, ht, o, mo, tim) { lam.push('gui_mon:' + tim); }, htkChen: function (ta, c) { lam.push('chen:' + c); },
  htkGuiForm: function () { lam.push('gui_form'); }, htkGuiQrNhanh: function () { lam.push('gui_qr'); }
};
ctx.vgbODangGo = function () { return null; }; ctx.vgbVeGiuO = function (g, html) { g.innerHTML = html; return false; };
vm.createContext(ctx);
require('./loc_gon_that.js')(ctx);
vm.runInContext(dongVar('HTK_S2') + dongVar('HTK_SUA') + dongVar('HTK_O_DOI') + dongVar('HTK_LAP_LAI') + dongVar('HTK_DAU') + khoiNhap() + ['htkLuuNhap', 'htkLapLai', 'htkGopDau', 'htkDsLoc', 'htkDatDiaChi', 'htkVeKhach', 'htkChanNut', 'htkTaoDon', 'htkTaoDonLai', 'htkVeDon', 'htkVeTong', 'htkVePhiSi',
  'htkTenCh', 'htkOThieu', 'htkOCua', 'htkOTim', 'htkDanhDau', 'htkTenTran', 'htkNhanGoi', 'htkHangGoi', 'htkGhepAi', 'htkBoAi', 'htkGoiYMon', 'htkGiaMon', 'htkLaDiaNia', 'htkDatDiaNia', 'htkComboCung', 'htkComboChu', 'htkComboHtml', 'htkComboTuMay', 'htkQuaTangHtml', 'htkDoiMonQua', 'htkDiaNia', 'htkThemMonGoiY', 'htkLocGoiY', 'htkSalesChon', 'htkKhoaNhap', 'htkSao', 'htkThayP', 'htkGop3', 'htkGiuTro', 'htkSuaTay', 'htkBoSua', 'htkDoiAi', 'htkApDoi', 'htkApTuDien'].map(cat).join('\n') +
  '\n' + dongVar('HTK_IC_VIEC') + ['htkHangLoai', 'htkNutLoai', 'htkGoiYHtml', 'htkLamViec', 'htkNgayVn', 'htkNgay'].map(cat).join('\n') +
  '\nthis.htkVeKhach = htkVeKhach; this.htkOTim = htkOTim; this.htkGop3 = htkGop3; this.htkGhepAi = htkGhepAi; this.htkBoSua = htkBoSua; this.htkDoiAi = htkDoiAi; this.htkApDoi = htkApDoi;' +
  'this.htkHangLoai = htkHangLoai; this.htkNutLoai = htkNutLoai; this.htkGoiYHtml = htkGoiYHtml; this.htkLamViec = htkLamViec; this.htkApTuDien = htkApTuDien; this.htkKhoaNhap = htkKhoaNhap;', ctx);


async function xa() { for (var i = 0; i < 6; i++) await new Promise(function (r) { setImmediate(r); }); }
async function chayHen() { for (var v = 0; v < 4; v++) { var ds = hen.splice(0); for (var i = 0; i < ds.length; i++) if (ds[i].f) { ds[i].f(); await xa(); } } }
var KQ = {};
function la(ten, duoc, mong) { KQ[ten] = [duoc, mong]; }

async function moThe(p, tdi) {
  hen = []; goi = []; thongBao = []; luu = []; ctx._henTd = null;
  may.p = p; may.ai = 1; may.pb = 'pb0'; may.n = 0; may.tdi = tdi; may.aicho = tdi;
  thieuMay = { tong: {}, loi: [], thieu: [], o_thieu: [] };
  var el = tl.createElement('div'); tl.body.appendChild(el);
  await ctx.htkVeKhach(el, 'A', 1, { chan: 1 }); await xa(); await xa();
  return el;
}
function o(el, k) { return el.querySelector('.hk-kb').querySelector('[data-o="' + k + '"]'); }
var KQ1 = { tin: 'T1', luc: '2026-12-10 10:00:00', dien: { ten: 'Chị Trợ Lý', sdt: '0900000002', ngay: '2026-12-24', loi_chuc: 'Mừng Giáng sinh' }, goi_y_mon: [], chua_khop: [] };

async function tuDien() {
  var el = await moThe({ ten: 'Chị Có Sẵn', sdt: '', dia_chi: '', mon: [], ghi_chu: '', tai_quay: 1, nguoi_nhan_la_nguoi_dat: 1, cua_hang: 'D1' },
    { bat: 1, kq: JSON.parse(JSON.stringify(KQ1)) });
  await chayHen();
  la('mở thẻ: chữ Sales gõ giữ', o(el, 'ten').value, 'Chị Có Sẵn');
  la('mở thẻ: ô trống được điền', [o(el, 'sdt').value, o(el, 'ngay').value], ['0900000002', '2026-12-24']);
  la('mở thẻ: lưu một lần, nhớ tin đã áp', [luu.length, may.p.ai_tin], [1, 'T1']);
  la('có hẹn hỏi lại mỗi 15 giây', typeof ctx._henTd, 'function');
  /* Hỏi lại, trợ lý vẫn theo tin T1: không điền thêm, không lưu thêm. */
  await ctx._henTd(); await xa(); await chayHen();
  la('hỏi lại cùng tin: không lưu thêm', luu.length, 1);
  /* Sales xoá lời chúc (lựa chọn của Sales), khách nhắn tin mới T2: lời chúc KHÔNG điền lại. */
  var lc = o(el, 'loi_chuc'); lc.value = ''; lc.oninput(); await xa(); await chayHen();
  may.aicho = { bat: 1, kq: { tin: 'T2', luc: '2026-12-10 10:05:00', dien: { loi_chuc: 'Mừng Giáng sinh', ghi_chu: 'Ít ngọt' }, goi_y_mon: [], chua_khop: [] } };
  await ctx._henTd(); await xa(); await chayHen();
  la('ô Sales đã xoá không điền lại; ô trống khác điền', [may.p.loi_chuc, may.p.ghi_chu, may.p.ai_tin], ['', 'Ít ngọt', 'T2']);
  la('ô Sales sửa được nhớ trong nháp', (may.p.sales_sua || []).indexOf('loi_chuc') >= 0, true);
  /* Khách đổi ngày: không tự ghi đè, hiện khung cũ và mới. */
  may.aicho = { bat: 1, kq: { tin: 'T3', luc: '2026-12-10 10:09:00', dien: { ngay: '2026-12-25' }, goi_y_mon: [], chua_khop: [] } };
  await ctx._henTd(); await xa(); await chayHen();
  var kb = el.querySelector('.hk-kb');
  la('khách đổi ngày: ô ngày giữ nguyên tới khi Sales áp dụng', may.p.ngay, '2026-12-24');
  var doi = kb.querySelector('.hk-doi');
  la('khung Khách vừa đổi có dòng ngày cũ và mới', !!doi && doi.textContent.indexOf('24/12/2026') >= 0 && doi.textContent.indexOf('25/12/2026') >= 0, true);
  kb.querySelector('[data-apdoi="0"]').onclick(); await xa(); await chayHen();
  la('Áp dụng: đổi đúng ô, ô thành AI điền', [may.p.ngay, (may.p.ai_dien || []).indexOf('ngay') >= 0, !!el.querySelector('.hk-kb').querySelector('.hk-doi')], ['2026-12-25', true, false]);
  /* Khách lại nói ngày 26, Sales bấm Bỏ: lần hỏi sau cùng tin không hiện lại. */
  may.aicho = { bat: 1, kq: { tin: 'T4', luc: '2026-12-10 10:12:00', dien: { ngay: '2026-12-26' }, goi_y_mon: [], chua_khop: [] } };
  await ctx._henTd(); await xa(); await chayHen();
  el.querySelector('.hk-kb').querySelector('[data-bodoi="0"]').onclick(); await xa(); await chayHen();
  await ctx._henTd(); await xa(); await chayHen();
  la('Bỏ: ngày giữ, không hiện lại', [may.p.ngay, !!el.querySelector('.hk-kb').querySelector('.hk-doi')], ['2026-12-25', false]);
  /* Thẻ đã đóng (sang thẻ Thông tin) mà lượt hỏi còn chạy: không đụng nháp. */
  var hen0 = ctx._henTd, truoc = JSON.stringify(may.p), s2 = ctx.HTK_S2;
  may.aicho = { bat: 1, kq: { tin: 'T5', luc: '2026-12-10 10:20:00', dien: { khung_gio: '14:00 - 16:00' }, goi_y_mon: [], chua_khop: [] } };
  /* Lượt hỏi đã gửi đi, Sales chuyển sang thẻ Thông tin rồi máy chủ mới trả. */
  may.giuAi = 1; choAi = [];
  var dang = hen0(); await xa();
  await ctx.htkVeKhach(el, 'A', 0, { chan: 1 }); await xa();
  choAi.splice(0).forEach(function (f) { f(); }); await dang; await xa(); await chayHen();
  may.giuAi = 0;
  la('thẻ đã đóng: lượt hỏi trả muộn không đụng nháp', [JSON.stringify(may.p) === truoc, !!s2, !!(s2 && s2.p.khung_gio)], [true, true, false]);
}

async function hoiMon() {
  /* Khách đổi 2 bánh thành 1 và thêm món mới: hiện cũ và mới, không tự cộng. */
  var el = await moThe({ ten: 'Chị Thử', sdt: '0900000001', dia_chi: '', mon: [{ ma: 'M2', sl: 2, ten: 'Bánh Hai', gia: 50000 }], ghi_chu: '', tai_quay: 1, nguoi_nhan_la_nguoi_dat: 1, cua_hang: 'D1', ai_tin: 'T1' },
    { bat: 1, kq: { tin: 'T1', luc: '2026-12-10 10:00:00', dien: { mon: [{ ma: 'M2', sl: 1, ten: 'Bánh Hai', gia: 50000 }] }, goi_y_mon: [], chua_khop: [] } });
  await chayHen();
  la('cùng tin đã áp: không cộng số lượng', may.p.mon.map(function (m) { return m.ma + 'x' + m.sl; }), ['M2x2']);
  var doi = el.querySelector('.hk-kb').querySelector('.hk-doi');
  la('số lượng khách đổi hiện cũ và mới', !!doi && doi.textContent.indexOf('Số lượng Bánh Hai') >= 0, true);
  el.querySelector('.hk-kb').querySelector('[data-apdoi="0"]').onclick(); await xa(); await chayHen();
  la('Áp dụng số lượng', may.p.mon.map(function (m) { return m.ma + 'x' + m.sl; }), ['M2x1']);
}

/* v789 BL-01 (kiểm thử Sales 11/12): nháp có bánh cỡ Full, khách đổi sang Mini. Khung Khách vừa đổi ghi một dòng
   Đổi món; bấm Áp dụng trên màn thì nháp chỉ còn Mini (không cộng thêm). Trợ lý còn món chưa rõ mã thì không suy ra đổi. */
async function doiCo() {
  var el = await moThe({ ten: 'Chị Thử', sdt: '0900000001', dia_chi: '', mon: [{ ma: 'MF', sl: 1, ten: 'Bánh Giả Full', gia: 60000 }], ghi_chu: '', tai_quay: 1, nguoi_nhan_la_nguoi_dat: 1, cua_hang: 'D1', ai_tin: 'T1' },
    { bat: 1, kq: { tin: 'T1', luc: '2026-12-11 09:00:00', dien: { mon: [{ ma: 'MM', sl: 1, ten: 'Bánh Giả Mini', gia: 30000 }] }, goi_y_mon: [], chua_khop: [] } });
  await chayHen();
  var doi = el.querySelector('.hk-kb').querySelector('.hk-doi');
  la('BL-01 đổi cỡ: dòng Đổi món trên màn', !!doi && doi.textContent.indexOf('Đổi món') >= 0 && doi.textContent.indexOf('Bánh Giả Full x1') >= 0, true);
  el.querySelector('.hk-kb').querySelector('[data-apdoi="0"]').onclick(); await xa(); await chayHen();
  la('BL-01 Áp dụng trên màn: chỉ còn món mới', may.p.mon.map(function (m) { return m.ma + 'x' + m.sl; }), ['MMx1']);
  var el2 = await moThe({ ten: 'Chị Thử', sdt: '0900000001', dia_chi: '', mon: [{ ma: 'MF', sl: 1, ten: 'Bánh Giả Full', gia: 60000 }], ghi_chu: '', tai_quay: 1, nguoi_nhan_la_nguoi_dat: 1, cua_hang: 'D1', ai_tin: 'T1' },
    { bat: 1, kq: { tin: 'T1', luc: '2026-12-11 09:00:00', dien: { mon: [{ ma: 'MM', sl: 1, ten: 'Bánh Giả Mini', gia: 30000 }] }, goi_y_mon: [], chua_khop: ['croissant cỡ gì đó'] } });
  await chayHen();
  var doi2 = el2.querySelector('.hk-kb').querySelector('.hk-doi');
  la('BL-01 còn món chưa khớp: không suy ra Đổi món', !!doi2 && doi2.textContent.indexOf('Đổi món') >= 0, false);
}

async function haiMay() {
  /* Máy này mở nháp (pb0). Máy kia lưu số điện thoại (máy chủ lên pb9). Máy này sửa tên rồi lưu. */
  var el = await moThe({ ten: '', sdt: '', dia_chi: '', mon: [], ghi_chu: '', tai_quay: 1, nguoi_nhan_la_nguoi_dat: 1, cua_hang: 'D1' }, { bat: 0, kq: null });
  may.p = JSON.parse(JSON.stringify(may.p)); may.p.sdt = '0900000007'; may.pb = 'pb9';
  var t = o(el, 'ten'); t.value = 'Chị Máy Này'; t.oninput(); await xa(); await chayHen(); await xa(); await chayHen();
  la('xung đột: lưu lại sau khi gộp, giữ cả hai phía', [may.p.ten, may.p.sdt, luu.length], ['Chị Máy Này', '0900000007', 2]);
  la('ô số điện thoại trên máy này hiện bản máy kia', o(el, 'sdt').value, '0900000007');
}

function thuan() {
  var g = ctx.htkGop3({ a: 1, b: 1, c: [1] }, { a: 2, b: 1, c: [1] }, { a: 1, b: 3, c: [1, 2] });
  la('gộp ba phía: ô mình sửa giữ, ô máy kia sửa lấy', g, { a: 2, b: 3, c: [1, 2] });
  la('gộp: mình xoá ô (rỗng) vẫn giữ rỗng', ctx.htkGop3({ a: 'x' }, { a: '' }, { a: 'x' }), { a: '' });
  var d = ctx.htkDoiAi({ ngay: '2026-12-24', ten: 'A', dia_chi: '9 Đường', tai_quay: 1, ai_bo: ['ten=B'] }, { ngay: '2026-12-25', ten: 'B', dia_chi: '5 Đường' });
  la('đổi: nhận tại quầy bỏ địa chỉ, thay đổi đã bỏ không hiện', d.map(function (x) { return x.k + ':' + x.cu + '>' + x.moi; }), ['ngay:2026-12-24>2026-12-25']);
  la('đổi: ô trống không phải đổi (để tự điền)', ctx.htkDoiAi({ ngay: '' }, { ngay: '2026-12-25' }), []);
  var dem = { '': 9, 'Khiếu nại': 2, 'Hỏi mua': 7 }, ds = [{ ma: 'Hỏi mua' }, { ma: 'Khiếu nại' }];
  var html = ctx.htkHangLoai({ dem_loai: dem, loai_ds: ds }, { loai: '' });
  la('hàng chip loại có đếm', [html.indexOf('Mọi loại <b>9</b>') >= 0, html.indexOf('Khiếu nại <b>2</b>') >= 0], [true, true]);
  la('chưa có loại, không lọc: ẩn', ctx.htkHangLoai({ dem_loai: { '': 3 }, loai_ds: ds }, { loai: '' }), '');
  la('đang lọc loại rỗng: vẫn hiện để bỏ lọc', ctx.htkHangLoai({ dem_loai: { '': 0 }, loai_ds: ds }, { loai: 'Khiếu nại' }) !== '', true);
  la('chip đầu hội thoại: tắt và chưa loại thì ẩn', ctx.htkNutLoai({ bat: 0, loai: '' }), '');
  la('chip đầu hội thoại: màu theo loại', ctx.htkNutLoai({ bat: 1, loai: 'Khiếu nại', mau: 'do' }).indexOf('hk-tt do') >= 0, true);
  la('bong bóng: tắt thì không có', ctx.htkGoiYHtml({ bat: 0, tom_tat: 'x', viec: [] }), '');
  var b = ctx.htkGoiYHtml({ bat: 1, tom_tat: 'Chị cần <b>', viec: [{ ma: 'gui_qr', chu: 'Gửi QR' }] });
  la('bong bóng: chỉ Sales thấy, chữ được thoát', [b.indexOf('chỉ Sales thấy') >= 0, b.indexOf('<b>') < 0 || b.indexOf('Chị cần <b>') < 0], [true, true]);
  var el = tl.createElement('div');
  var ta = tl.createElement('textarea'), qs0 = el.querySelector;
  el.querySelector = function (c) { return c === '.hk-soan textarea' ? ta : qs0.call(el, c); };
  el.hkM = { cau_mau: [{ ten: 'Chào khách', chu: 'Dạ em chào chị ạ' }], cua_so: { mo: 1 }, gui_bat: 1 };
  lam = []; var mo = 0; var oo = { khach: function (t) { mo = t; } };
  ['mo_tao_don', 'gui_mon', 'hoi_thieu', 'cau_mau', 'gui_form', 'gui_qr'].forEach(function (m) {
    ctx.htkLamViec(el, 'A', oo, { ma: m, tim: 'Bánh Thử', cau: 'Dạ chị cho em xin số ạ', ten: 'Chào khách' });
  });
  ctx.htkLamViec(el, 'A', oo, { ma: 'cau_mau', ten: 'Câu đã xoá' });
  ctx.htkLamViec(el, 'A', oo, { ma: 'hoan_tien' });
  la('bấm việc: chỉ mở màn hay chèn câu, việc lạ không làm gì', [mo, lam], [1, ['gui_mon:Bánh Thử', 'chen:Dạ chị cho em xin số ạ', 'chen:Dạ em chào chị ạ', 'gui_form', 'gui_qr']]);
  la('câu mẫu đã xoá: báo', thongBao.slice(-1)[0], 'Câu mẫu này không còn trong Sổ tay Sales.');
}

/* Codex #716: hai máy cùng xoá hai ô khác nhau thì dấu "Sales đã sửa" của CẢ HAI máy được giữ; tin khách sau đó
   không điền lại ô nào. Dấu ô AI điền: máy nào bỏ (Sales sửa ô) thì bỏ. */
function haiMayDau() {
  var goc = { ten: 'Chị Một', sdt: '0900000001', sales_sua: [], ai_dien: ['ten', 'sdt'] };
  var a = { ten: '', sdt: '0900000001', sales_sua: ['ten'], ai_dien: ['sdt'] };
  var b = { ten: 'Chị Một', sdt: '', sales_sua: ['sdt'], ai_dien: ['ten'] };
  var g = ctx.htkGop3(goc, a, b);
  la('hai máy xoá hai ô: cả hai ô rỗng, giữ dấu sửa của cả hai', [g.ten, g.sdt, g.sales_sua.slice().sort()], ['', '', ['sdt', 'ten']]);
  la('dấu ô AI điền: máy nào bỏ thì bỏ', g.ai_dien, []);
  var S = { p: g };
  ctx.htkApTuDien(S, { tin: 'T9', luc: '2026-12-10 11:00:00', dien: { ten: 'Chị Một', sdt: '0900000001', ngay: '2026-12-24' }, goi_y_mon: [], chua_khop: [] });
  la('tin khách sau đó: không điền lại ô hai máy đã xoá, ô trống khác vẫn điền', [S.p.ten, S.p.sdt, S.p.ngay], ['', '', '2026-12-24']);
  la('gộp dấu: mỗi phần tử một lần, thêm từ hai phía', ctx.htkGop3({ ai_bo: ['x'] }, { ai_bo: ['x', 'y'] }, { ai_bo: ['x', 'z', 'y'] }).ai_bo, ['x', 'y', 'z']);
}

/* Codex #716: áp địa chỉ khách vừa đổi thì bỏ toạ độ, liên kết sổ địa chỉ, phường tỉnh và phí giao đã tra cho nơi cũ. */
function diaChiDoi() {
  var p = { dia_chi: '9 Đường Cũ', ma_dia_chi: 'DC-1', ten_dc: 'Nhà', lat: 10.1, lng: 106.1, phuong: 'Phường Cũ', tinh: 'Tỉnh Cũ', dia_chi_cu: 'x',
    phi_giao: 30000, phi_nguon: 'greensm', tai_quay: 0 };
  var d = ctx.htkDoiAi(p, { dia_chi: '5 Đường Mới' });
  la('đổi địa chỉ hiện cũ và mới', d.map(function (x) { return x.k; }), ['dia_chi']);
  ctx.htkApDoi(p, d[0]);
  la('áp địa chỉ mới: bỏ toạ độ, sổ địa chỉ, phường tỉnh, phí giao cũ',
    [p.dia_chi, p.ma_dia_chi, p.ten_dc, p.lat, p.lng, p.phuong, p.tinh, p.dia_chi_cu, p.phi_giao, p.phi_nguon, p.ai_dien],
    ['5 Đường Mới', '', '', null, null, '', '', '', 0, '', ['dia_chi']]);
  var q = { dia_chi: '', lat: 10.1, lng: 106.1, phi_giao: 25000, phi_nguon: 'tay', tai_quay: 0 };
  ctx.htkGhepAi(q, { dia_chi: '7 Đường Khác' });
  la('tự điền địa chỉ vào ô trống: cũng bỏ toạ độ và phí cũ', [q.dia_chi, q.lat, q.phi_giao, q.phi_nguon], ['7 Đường Khác', null, 0, '']);
}

/* #716 (anh Việt): khách nói "lấy như lần trước". Sales bấm "Dùng lại đơn trước" mới chép; thẻ Tạo đơn chỉ điền ô trống,
   viền xanh; ô Sales đã gõ giữ nguyên; không có ngày, lời chúc của đơn cũ. */
async function lapLai() {
  hen = []; goi = []; thongBao = []; luu = []; ctx._henTd = null;
  may.p = { ten: 'Chị Đã Gõ', sdt: '', dia_chi: '', mon: [], ghi_chu: '', tai_quay: 0, nguoi_nhan_la_nguoi_dat: 1, cua_hang: 'D1', ngay: '' };
  may.ai = 1; may.pb = 'pb0'; may.n = 0; may.tdi = { bat: 0, kq: null }; may.aicho = null;
  may.donTruoc = { ma_don: 'VGB2612D0001', dien: { ten: 'Chị Cũ', sdt: '0900000009', dia_chi: '9 Đường Cũ', mon: [{ ma: 'M2', sl: 1, ten: 'Bánh Hai', gia: 50000 }] } };
  var el = tl.createElement('div'); tl.body.appendChild(el); el.hkHt = 'A';
  var the = tl.createElement('div'); tl.body.appendChild(the);
  var oo = { khach: function (tab) { ctx.htkVeKhach(the, 'A', tab, { chan: 1 }); } };
  ctx.htkLamViec(el, 'A', oo, { ma: 'lap_lai' }); await xa(); await xa(); await chayHen(); await xa(); await chayHen();
  la('đã hỏi đơn trước rồi mở Tạo đơn', [goi.indexOf('vagabond.hop_thu_goi_y.don_truoc') >= 0, goi.indexOf('d.mo_tao_don') >= 0], [true, true]);
  la('chỉ ô trống được điền từ đơn trước; tên Sales đã gõ giữ; ngày không chép',
    [may.p.ten, may.p.sdt, may.p.dia_chi, (may.p.mon || []).map(function (m) { return m.ma + 'x' + m.sl; }), may.p.ngay],
    ['Chị Đã Gõ', '0900000009', '9 Đường Cũ', ['M2x1'], '']);
  la('ô chép từ đơn trước có viền AI để Sales kiểm', ['sdt', 'dia_chi', 'mon'].every(function (k) { return (may.p.ai_dien || []).indexOf(k) >= 0; }), true);
  la('dùng một lần: mở lại thẻ không chép nữa', Object.keys(ctx.HTK_LAP_LAI || {}).length, 0);
}

/* Nhánh gộp v782: thẻ ở chế độ Sửa đơn (#722) thì trợ lý không tự điền vào đơn đang sửa (#716). */
function khoaKhiSua() {
  la('chế độ Sửa đơn khoá tự điền', ctx.htkKhoaNhap({ ma: '', d: { trang_thai: 'Nháp' }, sua: { ma: 'DHT-1' } }), true);
  la('nháp thường vẫn tự điền', ctx.htkKhoaNhap({ ma: '', d: { trang_thai: 'Nháp' }, sua: null }), false);
}

(async function () {
  thuan();
  khoaKhiSua();
  haiMayDau();
  diaChiDoi();
  await lapLai();
  await tuDien();
  await hoiMon();
  await doiCo();
  await haiMay();
  console.log(JSON.stringify({ kq: KQ }));
})().catch(function (e) { console.log(JSON.stringify({ loi: String(e && e.stack || e) })); });
