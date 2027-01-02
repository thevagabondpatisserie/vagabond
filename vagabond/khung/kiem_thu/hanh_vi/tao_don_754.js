/* v754 (anh Việt 08/12/2026, góp ý thẻ Tạo đơn): nút "Điền từ chat" chạy THẬT trên DOM giả.
 *
 *   1. Có khoá trợ lý thì có nút; bấm: trợ lý điền ô CÒN TRỐNG, không đè chữ Sales đã gõ (kể cả gõ
 *      trong lúc chờ); ô trợ lý điền viền vàng kèm chữ "AI điền, kiểm lại"; nháp lưu kèm danh sách ô.
 *   2. Sales sửa một ô vàng: viền ô đó tắt. Bấm Đã kiểm: hết viền vàng.
 *   3. Lời trả tới sau khi Sales đã rời thẻ: không đụng nháp.
 *   4. Không có khoá trợ lý: không có nút.
 *
 *   node tao_don_754.js [đường 97-hop-thu.js]     in JSON kết quả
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

var tl = dg.taiLieuGia();
var vgb = tl.createElement('div'); vgb.setAttribute('id', 'vgb'); tl.body.appendChild(vgb);
var vf = tl.createElement('div'); vf.setAttribute('class', 'vf'); vgb.appendChild(vf);
var qs = tl.querySelector;
tl.querySelector = function (c) { return c === '#vgb .vf' ? vf : qs.call(tl, c); };

var may = { p: null };
function duLieu() {
  return {
    ht: { kenh: 'facebook', ten_kenh: 'Facebook', ten_kenh_khach: 'Chị Thử', khach: '', nguon: 'Facebook' },
    p: JSON.parse(JSON.stringify(may.p)), ma: 'DHT-1', trang_thai: 'Nháp', tong: {},
    cua_hang: [{ ma: 'D1', nhan: 'Pickup tại 9TCV', ngan: '9TCV', dia_chi: '9 Đường Thử' }], khung_gio: ['9:00 - 11:00', '14:00 - 16:00'], sales: [], da_len: [], diem_club: 0,
    thanh_toan: [{ ma: 'chuyen_khoan', ten: 'Chuyển khoản', dung: 1, giai_thich: 'QR' }].concat(may.tang ? [{ ma: 'hang_tang', ten: 'Hàng tặng', dung: 1, giai_thich: 'Tặng' }] : []), tang: may.tang || null, ai: may.ai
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
    if (ten === 'd.mo_tao_don') return Promise.resolve(duLieu());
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
  htkHen: function (el, ms, f) { ctx._henChat = f; }
};
ctx.vgbODangGo = function () { return null; }; ctx.vgbVeGiuO = function (g, html) { g.innerHTML = html; return false; };
vm.createContext(ctx);
vm.runInContext(dongVar('HTK_S2') + dongVar('HTK_SUA') + dongVar('HTK_O_DOI') + dongVar('HTK_LAP_LAI') + dongVar('HTK_DAU') + khoiNhap() + ['htkLuuNhap', 'htkLapLai', 'htkGopDau', 'htkDatDiaChi', 'htkVeKhach', 'htkChanNut', 'htkTaoDon', 'htkTaoDonLai', 'htkVeDon', 'htkVeTong', 'htkVePhiSi',
  'htkTenCh', 'htkOThieu', 'htkOCua', 'htkOTim', 'htkDanhDau', 'htkTenTran', 'htkNhanGoi', 'htkHangGoi', 'htkGhepAi', 'htkBoAi', 'htkGoiYMon', 'htkGiaMon', 'htkLaDiaNia', 'htkDatDiaNia', 'htkComboCung', 'htkComboChu', 'htkComboHtml', 'htkComboTuMay', 'htkQuaTangHtml', 'htkDoiMonQua', 'htkDiaNia', 'htkThemMonGoiY', 'htkLocGoiY', 'htkSalesChon', 'htkKhoaNhap', 'htkSao', 'htkThayP', 'htkGop3', 'htkGiuTro', 'htkSuaTay', 'htkBoSua', 'htkDoiAi', 'htkApDoi', 'htkApTuDien', 'htkTangCua', 'htkTangLyDo', 'htkTangChon', 'htkTangHtml'].map(cat).join('\n') +
  '\nthis.htkVeKhach = htkVeKhach; this.htkOTim = htkOTim; this.htkGhepAi = htkGhepAi;', ctx);

async function xa() { for (var i = 0; i < 6; i++) await new Promise(function (r) { setImmediate(r); }); }
async function chayHen() { for (var v = 0; v < 4; v++) { var ds = hen.splice(0); for (var i = 0; i < ds.length; i++) if (ds[i].f) { ds[i].f(); await xa(); } } }
function vang(kb) {
  return ['ten', 'sdt', 'ngay', 'khung_gio', 'loi_chuc', 'ghi_chu', 'dia_chi', 'tai_quay'].filter(function (k) {
    var e = ctx.htkOTim(kb, k); return e && e.classList.contains('hk-ai');
  }).concat(kb.querySelector('[data-themmon]').parentNode.classList.contains('hk-ai') ? ['mon'] : []).sort();
}
var DIEN = { ten: 'Chị Trợ Lý', sdt: '0900000002', dia_chi: '5 Đường Thử, Phường Thử', ngay: '2026-12-24', khung_gio: '14:00 - 16:00',
  mon: [{ ma: 'M2', sl: 2, ten: 'Bánh Hai', gia: 50000, anh: '' }], loi_chuc: 'Mừng Giáng sinh' };

async function moThe(p, ai) {
  hen = []; goi = []; choAi = []; thongBao = [];
  may.p = p; may.ai = ai; may.dien = { dien: JSON.parse(JSON.stringify(DIEN)), chua_khop: ['Bánh Lạ'],
    /* v759: khách nhắc món nhiều cỡ, máy chủ trả các món khớp để Sales chọn. */
    goi_y_mon: [{ ten: 'Panettone', sl: 2, ds: [{ ma: 'M7', ten: 'Panettone Nhỏ', gia: 500000, anh: '' }, { ma: 'M8', ten: 'Panettone Lớn', gia: 900000, anh: '' }] }] };
  thieuMay = { tong: {}, loi: [], thieu: [], o_thieu: [] };
  var el = tl.createElement('div'); tl.body.appendChild(el);
  await ctx.htkVeKhach(el, 'A', 1, { chan: 1 }); await xa(); await xa();
  return el;
}

async function dienTuChat() {
  var kq = {};
  /* Sales đã gõ tên; số điện thoại gõ TRONG lúc trợ lý đang đọc. */
  var el = await moThe({ ten: 'Chị Có Sẵn', sdt: '', dia_chi: '', mon: [], ghi_chu: '', tai_quay: 0, nguoi_nhan_la_nguoi_dat: 1, cua_hang: 'D1' }, 1);
  var kb = el.querySelector('.hk-kb');
  var nut = kb.querySelector('[data-dienai]');
  kq.co_nut = nut ? 1 : 0;
  nut.onclick(); await xa();
  nut.onclick(); await xa();                       /* bấm hai lần khi đang chờ: một lượt hỏi */
  kq.so_luot_hoi = goi.filter(function (g) { return g === 'd.dien_tu_chat'; }).length;
  var o = kb.querySelector('[data-o="sdt"]'); o.value = '0900000009'; o.oninput(); await xa();
  choAi.splice(0).forEach(function (f) { f(); }); await xa(); await xa();
  kb = el.querySelector('.hk-kb');
  kq.giu_chu_sales = { ten: kb.querySelector('[data-o="ten"]').value, sdt: kb.querySelector('[data-o="sdt"]').value };
  kq.da_dien = { ngay: kb.querySelector('[data-o="ngay"]').value, loi_chuc: kb.querySelector('[data-o="loi_chuc"]').value,
    khung: kb.querySelectorAll('[data-khung]').filter(function (c) { return c.classList.contains('on'); }).map(function (c) { return c.getAttribute('data-khung'); }).join(),
    so_mon: kb.querySelectorAll('[data-them]').length };
  kq.vang = vang(kb);
  kq.chu_vang = (ctx.htkOTim(kb, 'ngay').querySelector('.hk-aic') || {}).textContent || '';
  kq.thong_bao = thongBao.slice(-1)[0] || '';
  await chayHen();
  kq.nhap_luu = (may.p.ai_dien || []).slice().sort();
  /* Sales sửa ô ngày đang vàng: viền ô đó tắt, ô khác còn. */
  o = kb.querySelector('[data-o="ngay"]'); o.value = '2026-12-25'; o.oninput(); await xa();
  kq.sua_mot_o = vang(kb);
  await chayHen();
  /* Bấm Đã kiểm: hết viền vàng, nháp lưu danh sách rỗng. */
  kb.querySelector('[data-daikiem]').onclick(); await xa(); await chayHen();
  kb = el.querySelector('.hk-kb');
  kq.da_kiem = { vang: vang(kb), nhap: may.p.ai_dien, nut: kb.querySelector('[data-daikiem]') ? 1 : 0 };
  /* v759: gợi ý món trong mục Món; bấm Panettone Lớn là thêm đúng số lượng khách nói, gợi ý biến mất. */
  var gy = kb.querySelectorAll('[data-goiy]');
  kq.goi_y = { so_dong: gy.length, chu: gy.map(function (r) { return r.querySelector('b').textContent; }), nhan: String(kb.querySelector('.hk-gym') ? kb.querySelector('.hk-gym').textContent : '') };
  kb.querySelector('[data-goiy="0:1"]').onclick(); await xa(); await chayHen();
  kb = el.querySelector('.hk-kb');
  kq.goi_y_sau = { con: kb.querySelectorAll('[data-goiy]').length, mon: (may.p.mon || []).map(function (m) { return m.ma + 'x' + m.sl; }) };
  /* Codex #696: bấm Điền từ chat lại, máy chủ trả đúng gợi ý cũ: không hiện lại, không cộng số lượng lần hai. */
  kb.querySelector('[data-dienai]').onclick(); await xa();
  choAi.splice(0).forEach(function (f) { f(); }); await xa(); await xa(); await chayHen();
  kb = el.querySelector('.hk-kb');
  kq.goi_y_lan2 = { con: kb.querySelectorAll('[data-goiy]').length, mon: (may.p.mon || []).map(function (m) { return m.ma + 'x' + m.sl; }) };
  return kq;
}

/* Lời trả tới sau khi Sales đã chuyển sang thẻ Thông tin: không đụng nháp. */
async function traMuon() {
  var p = { ten: '', sdt: '', dia_chi: '', mon: [], ghi_chu: '', tai_quay: 0, nguoi_nhan_la_nguoi_dat: 1, cua_hang: 'D1' };
  var el = await moThe(p, 1);
  var kb = el.querySelector('.hk-kb');
  kb.querySelector('[data-dienai]').onclick(); await xa();
  await ctx.htkVeKhach(el, 'A', 0, { chan: 1 }); await xa();
  var truoc = JSON.stringify(may.p), tb = thongBao.length;
  choAi.splice(0).forEach(function (f) { f(); }); await xa(); await chayHen();
  return { nhap_doi: JSON.stringify(may.p) !== truoc ? 1 : 0, ten: may.p.ten || '', bao: thongBao.length - tb };
}

async function khongKhoa() {
  var el = await moThe({ ten: '', sdt: '', mon: [], tai_quay: 0, nguoi_nhan_la_nguoi_dat: 1, cua_hang: 'D1' }, 0);
  return el.querySelector('[data-dienai]') ? 1 : 0;
}

/* Codex #691: Sales bấm Giao tận nơi và bật lại "người nhận là người đặt" TRONG lúc trợ lý đang đọc.
   Giá trị 0 hay 1 Sales đã bấm là lựa chọn, trợ lý không đổi lại. */
async function salesChon() {
  var el = await moThe({ ten: '', sdt: '', dia_chi: '', mon: [], ghi_chu: '', tai_quay: 0, nguoi_nhan_la_nguoi_dat: 1, cua_hang: 'D1' }, 1);
  may.dien.dien.tai_quay = 1; may.dien.dien.dia_chi = ''; may.dien.dien.ten_nhan = 'Anh Nhận'; may.dien.dien.sdt_nhan = '0900000003';
  var kb = el.querySelector('.hk-kb');
  kb.querySelector('[data-dienai]').onclick(); await xa();
  kb = el.querySelector('.hk-kb'); kb.querySelector('[data-quay="0"]').onclick(); await xa();
  kb = el.querySelector('.hk-kb'); kb.querySelector('[data-ct="nguoi_nhan_la_nguoi_dat"]').onclick(); await xa();
  kb = el.querySelector('.hk-kb'); kb.querySelector('[data-ct="nguoi_nhan_la_nguoi_dat"]').onclick(); await xa();
  choAi.splice(0).forEach(function (f) { f(); }); await xa(); await xa(); await chayHen();
  return { tai_quay: +may.p.tai_quay, nguoi_dat: +may.p.nguoi_nhan_la_nguoi_dat, ten_nhan: may.p.ten_nhan || '',
    chon: (may.p.sales_chon || []).slice().sort() };
}

/* Codex #691: Sales chọn khung giờ khi trợ lý đang đọc làm thẻ vẽ lại nút; bấm nút mới không gọi thêm lượt.
   Lỗi thì nhả cờ, bấm lại được. */
async function veLai() {
  var el = await moThe({ ten: '', sdt: '', dia_chi: '', mon: [], ghi_chu: '', tai_quay: 0, nguoi_nhan_la_nguoi_dat: 1, cua_hang: 'D1' }, 1);
  var kb = el.querySelector('.hk-kb');
  function dem() { return goi.filter(function (g) { return g === 'd.dien_tu_chat'; }).length; }
  function chuNut() { var n = el.querySelector('[data-dienai]'); return n.querySelector('.g').querySelector('span').textContent; }
  kb.querySelector('[data-dienai]').onclick(); await xa();
  kb = el.querySelector('.hk-kb'); kb.querySelector('[data-khung]').onclick(); await xa();
  var kq = { chu_khi_ve_lai: chuNut() };
  kb = el.querySelector('.hk-kb'); kb.querySelector('[data-dienai]').onclick(); await xa();
  kq.so_luot = dem();
  choAi.splice(0).forEach(function (f) { f(); }); await xa(); await xa(); await chayHen();
  /* Lỗi máy chủ: cờ nhả, chữ nút trả lại, bấm lại gọi được lượt mới. */
  var api0 = ctx.api;
  ctx.api = function (ten, a) { if (ten === 'd.dien_tu_chat') { goi.push(ten); return Promise.reject(new Error('Mô hình lỗi')); } return api0(ten, a); };
  kb = el.querySelector('.hk-kb'); kb.querySelector('[data-dienai]').onclick(); await xa(); await xa();
  kq.chu_sau_loi = chuNut().indexOf('đang đọc') < 0 ? 1 : 0;
  kb = el.querySelector('.hk-kb'); kb.querySelector('[data-dienai]').onclick(); await xa(); await xa();
  ctx.api = api0;
  kq.so_luot_sau_loi = dem();
  return kq;
}

/* THUẦN: nhận tại quầy chỉ khi Sales chưa chọn địa chỉ; người nhận khác chỉ khi hai ô người nhận còn trống. */
function ghep() {
  var p1 = { tai_quay: 0, dia_chi: '', mon: [{ ma: 'M1', sl: 1 }] };
  var a = ctx.htkGhepAi(p1, { tai_quay: 1, dia_chi: '5 Đường Thử, Phường Thử', mon: [{ ma: 'M2', sl: 1 }], ten_nhan: 'Anh Nhận', sdt_nhan: '0900000003' });
  var p2 = { tai_quay: 0, dia_chi: '9 Đường Có Sẵn', nguoi_nhan_la_nguoi_dat: 1, ten_nhan: '', sdt_nhan: '' };
  var b = ctx.htkGhepAi(p2, { tai_quay: 1, ten_nhan: 'Anh Nhận', sdt_nhan: '0900000003' });
  /* Sales đã bấm Giao tận nơi (0) khi chưa có địa chỉ: trợ lý không chuyển sang nhận tại quầy, vẫn điền địa chỉ. */
  var p3 = { tai_quay: 0, dia_chi: '', sales_chon: ['tai_quay'] };
  var c = ctx.htkGhepAi(p3, { tai_quay: 1, dia_chi: '5 Đường Thử, Phường Thử' });
  /* Chưa bấm gì, công tắc người nhận đang bật mặc định: trợ lý được tắt để điền người nhận khác. */
  var p4 = { tai_quay: 0, dia_chi: '9 Đường Có Sẵn', nguoi_nhan_la_nguoi_dat: 1, ten_nhan: '', sdt_nhan: '' };
  var d = ctx.htkGhepAi(p4, { ten_nhan: 'Anh Nhận', sdt_nhan: '0900000003' });
  var p5 = { tai_quay: 0, dia_chi: '9 Đường Có Sẵn', nguoi_nhan_la_nguoi_dat: 1, ten_nhan: '', sdt_nhan: '', sales_chon: ['nguoi_nhan_la_nguoi_dat'] };
  var e = ctx.htkGhepAi(p5, { ten_nhan: 'Anh Nhận', sdt_nhan: '0900000003' });
  return { quay: [a, p1.tai_quay, p1.dia_chi, p1.mon.length], nhan: [b, p2.tai_quay, p2.nguoi_nhan_la_nguoi_dat, p2.ten_nhan],
    chon_giao: [c, p3.tai_quay, p3.dia_chi], mac_dinh: [d, p4.nguoi_nhan_la_nguoi_dat], chon_nhan: [e, p5.nguoi_nhan_la_nguoi_dat, p5.ten_nhan] };
}

/* v1297: bấm thật chip Hàng tặng, loại, lý do trên thẻ Tạo đơn. tg: danh sách thật từ hang_tang_don.ds_ly_do. */
async function hangTang(tg) {
  may.tang = tg;
  var el = await moThe({ ten: 'Chị Đặt', sdt: '0900000001', dia_chi: '9 Đường Mẫu', mon: [], tai_quay: 0, nguoi_nhan_la_nguoi_dat: 0, ten_nhan: 'Thử Duyên', sdt_nhan: '0900000002',
    cua_hang: 'D1', thanh_toan: 'chuyen_khoan', giam: 5000, ly_do_giam: 'Khách quen' }, 0);
  thieuMay = { tong: { tong: 850000, tien_mon: 850000 }, loi: [], thieu: ['Chọn một lý do tặng trong danh sách.'], o_thieu: ['tang_ma'] };
  var kb = el.querySelector('.hk-kb'), kq = {}, q = function (c) { return kb.querySelector(c); };
  kq.dau = [!!q('[data-tangloai]'), !!q('[data-o="giam"]')];
  q('[data-tt="hang_tang"]').onclick(); await xa(); await chayHen(); await xa();
  kq.chon = [kb.querySelectorAll('[data-tangloai]').length === tg.loai.length, !!q('[data-tangma]'), !!q('[data-o="giam"]'), may.p.giam, may.p.ly_do_giam];
  kq.tong = q('.hk-tongw').textContent.indexOf('Khách cần trả0 đ') >= 0 && q('.hk-tongw').textContent.indexOf('nguyên giá 850000 đ') > 0;
  kq.vien = ctx.htkOTim(kb, 'tang_ma').classList.contains('hk-oth');
  q('[data-tangloai="vip"]').onclick(); await xa();
  kq.vip = kb.querySelectorAll('[data-tangma]').length === tg.ly_do.filter(function (x) { return x.loai === 'vip'; }).length;
  q('[data-tangma="V1"]').onclick(); await xa(); await chayHen(); await xa();
  kq.v1 = [may.p.tang_ma, may.p.tang_them, q('[data-o="tang_them"]').value];
  var o = q('[data-o="tang_them"]'); o.value = 'Thử Hai'; o.oninput(); await xa(); await chayHen(); await xa();
  q('[data-tangloai="vip"]').onclick(); await xa(); await chayHen();
  kq.sua = [may.p.tang_ma, may.p.tang_them];
  q('[data-tangloai="den_bu"]').onclick(); await xa(); await chayHen(); await xa();
  kq.doi_loai = [may.p.tang_ma, kb.textContent.indexOf('cần ảnh chứng minh') > 0];
  q('[data-tt="chuyen_khoan"]').onclick(); await xa(); await chayHen(); await xa();
  kq.bo = [may.p.thanh_toan, may.p.tang_ma, may.p.tang_them, !!q('[data-tangloai]'), !!q('[data-o="giam"]')];
  return kq;
}

(async function () {
  var kq = await dienTuChat();
  kq.tra_muon = await traMuon();
  kq.khong_khoa = await khongKhoa();
  kq.sales_chon = await salesChon();
  kq.ve_lai = await veLai();
  kq.ghep = ghep();
  if (process.argv[3]) kq = await hangTang(JSON.parse(process.argv[3]));
  console.log(JSON.stringify(kq));
})().catch(function (e) { console.log(JSON.stringify({ loi: String(e && e.stack || e) })); });
