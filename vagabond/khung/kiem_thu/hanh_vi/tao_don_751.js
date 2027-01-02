/* v751 (anh Việt 08/12/2026): chạy THẬT các hàm của 97-hop-thu.js trên DOM giả.
 *
 *   1. Thẻ Tạo đơn mở ra, máy chủ báo ô còn thiếu: đúng các ô đó viền đỏ kèm chữ Cần điền / Cần chọn;
 *      dòng "Còn thiếu" bấm được, cuộn tới đúng ô; điền đủ thì hết viền đỏ.
 *   2. Ô địa chỉ: gõ ra gợi ý Goong; lời trả của lần gõ cũ không vẽ đè; chọn gợi ý điền phường, tỉnh,
 *      toạ độ; gõ sửa sau khi chọn thì bỏ toạ độ (không giữ toạ độ của địa chỉ khác).
 *   3. Khung chat thấy tin mới thì danh sách bên trái tải lại ngay.
 *
 *   node tao_don_751.js [đường 97-hop-thu.js]     in JSON kết quả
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
    cong_ty: may.cong_ty || [], thanh_toan: [{ ma: 'chuyen_khoan', ten: 'Chuyển khoản', dung: 1, giai_thich: 'QR' }]
  };
}

var ctx = {
  console: console, Promise: Promise, JSON: JSON, Math: Math, Date: Date, String: String, parseInt: parseInt,
  setTimeout: function (f, ms) { hen.push({ f: f, ms: ms }); return hen.length; },
  clearTimeout: function (i) { if (i && hen[i - 1]) hen[i - 1].f = null; },
  document: tl, window: { addEventListener: function () {} },
  HTK_M: 'm.', HTK_D: 'd.',
  api: function (ten, a) {
    goi.push(ten); goiHt.push([ten, (a || {}).ht]);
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
    return Promise.resolve({});
  },
  toast: function () {}, busy: function () {}, sheet: function () {}, promptSheet: function () { return Promise.resolve(''); },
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
ctx.XHD_NHAC_MST = 'nhắc'; ctx.vgbODangGo = function () { return null; }; ctx.vgbVeGiuO = function (g, html) { g.innerHTML = html; return false; };
vm.createContext(ctx);
vm.runInContext(dongVar('HTK_XONG') + dongVar('HTK_TAY') + dongVar('HTK_S2') + dongVar('HTK_SUA') + dongVar('HTK_O_DOI') + dongVar('HTK_LAP_LAI') + dongVar('HTK_DAU') + khoiNhap() + ['htkLuuNhap', 'htkLapLai', 'htkGopDau', 'htkDatDiaChi', 'htkVeKhach', 'htkChanNut', 'htkTaoDon', 'htkTaoDonLai', 'htkVeDon', 'htkVeTong', 'htkVePhiSi',
  'htkLayCongTy', 'htkCungCty', 'htkTenCh', 'htkOThieu', 'htkOCua', 'htkOTim', 'htkNutChuong', 'htkDanhDau', 'htkTenTran', 'htkNhanGoi', 'htkHangGoi', 'htkGhepAi', 'htkBoAi', 'htkGoiYMon', 'htkGiaMon', 'htkLaDiaNia', 'htkDatDiaNia', 'htkComboCung', 'htkComboChu', 'htkComboHtml', 'htkComboTuMay', 'htkQuaTangHtml', 'htkDoiMonQua', 'htkDiaNia', 'htkThemMonGoiY', 'htkLocGoiY', 'htkSalesChon', 'htkKhoaNhap', 'htkSao', 'htkThayP', 'htkGop3', 'htkGiuTro', 'htkSuaTay', 'htkBoSua', 'htkDoiAi', 'htkApDoi', 'htkApTuDien', 'htkFormDiaChi', 'htkNhom', 'htkNhomKhoa', 'htkXong', 'htkMocKhach', 'htkTheoKhach', 'htkMoc', 'htkMocCu', 'htkNgheDoc', 'htkDocNgay', 'htkVeCho', 'htkGoiFormDau', 'htkGoiFormMoi', 'htkNapHt', 'htkLuotNgang', 'htkNhapSang', 'htkMay'].map(cat).join('\n') +
  '\nthis.htkVeKhach = htkVeKhach; this.htkFormDiaChi = htkFormDiaChi; this.htkOTim = htkOTim; this.htkNapHt = htkNapHt; this.htkLuotNgang = htkLuotNgang; this.htkMay = htkMay;', ctx);

var goiHt = [];
async function xa() { for (var i = 0; i < 6; i++) await new Promise(function (r) { setImmediate(r); }); }
async function chayHen() { for (var v = 0; v < 4; v++) { var ds = hen.splice(0); for (var i = 0; i < ds.length; i++) if (ds[i].f) { ds[i].f(); await xa(); } } }
var MA = ['ten', 'sdt', 'mon', 'cua_hang', 'dia_chi', 'ten_nhan', 'sdt_nhan', 'ngay', 'khung_gio', 'thanh_toan', 'ly_do_giam', 'sales'];
function vien(kb) { return MA.filter(function (k) { var e = ctx.htkOTim(kb, k); return e && e.classList.contains('hk-oth'); }).sort(); }

async function theTaoDon() {
  var kq = {};
  hen = []; goi = []; cuon = [];
  may.p = { ten: '', sdt: '', dia_chi: '', mon: [{ ma: 'M1', ten: 'Bánh Thử', sl: 1, gia: 100000 }], ghi_chu: '', tai_quay: 0, nguoi_nhan_la_nguoi_dat: 1, cua_hang: '' };
  thieuMay = { tong: {}, loi: ['Một mã món không còn bán, đã bỏ.'],
    thieu: ['Chưa có tên người đặt.', 'Số điện thoại người đặt chưa đúng dạng.', 'Chưa chọn cửa hàng làm và giao bánh.', 'Chưa có địa chỉ giao.', 'Chưa chọn khung giờ nhận.'],
    o_thieu: ['ten', 'sdt', 'cua_hang', 'dia_chi', 'khung_gio'] };
  var el = tl.createElement('div'); tl.body.appendChild(el);
  await ctx.htkVeKhach(el, 'A', 1, { chan: 1 }); await xa(); await xa();
  var kb = el.querySelector(".hk-kb");
  kq.vien = vien(kb);
  kq.chu_can = {};
  kq.vien.forEach(function (k) { var c = ctx.htkOTim(kb, k).querySelector('.hk-can'); kq.chu_can[k] = c ? c.textContent : ''; });
  kq.dong_thieu = kb.querySelector('.hk-thieu').children.filter(function (c) { return c.tagName === 'BUTTON' || c.tagName === 'DIV'; })
    .map(function (c) { return c.getAttribute('data-toi') || ''; });
  var nut = kb.querySelector('[data-toi="ten"]'); nut.onclick();
  kq.cuon_toi = cuon.length ? (cuon[0].querySelector('input') || {}).getAttribute('id') : null;
  /* Sales điền đủ, máy chủ hết báo thiếu: lần vẽ sau gỡ viền đỏ và chữ Cần điền */
  thieuMay = { tong: {}, loi: [], thieu: [], o_thieu: [] };
  var o = kb.querySelector('[data-o="ten"]'); o.value = 'Chị Thử'; o.oninput(); await xa();
  await chayHen();
  kq.vien_sau = vien(kb).concat(kb.querySelectorAll('.hk-can').length ? ['hk-can'] : []);
  return kq;
}

/* Giao tận nơi: ô cửa hàng là nơi làm và giao (phí giao tính từ đó), không còn chữ Pickup. */
async function tenCuaHang() {
  hen = []; goi = [];
  var ra = {};
  for (var q = 0; q < 2; q++) {
    may.p = { ten: 'Chị Thử', sdt: '0900000001', dia_chi: '', mon: [], tai_quay: q, nguoi_nhan_la_nguoi_dat: 1, cua_hang: 'D1' };
    thieuMay = { tong: {}, loi: [], thieu: [], o_thieu: [] };
    var el = tl.createElement('div'); tl.body.appendChild(el);
    await ctx.htkVeKhach(el, 'A', 1, { chan: 1 }); await xa();
    ra[q ? 'tai_quay' : 'giao'] = el.querySelector('[data-cuahang]').querySelector('b').textContent;
  }
  return ra;
}

async function oDiaChi() {
  hen = []; goi = []; cho = [];
  var p = { dia_chi: '', lat: null, lng: null };
  var xong = 0;
  ctx.htkFormDiaChi('', p, null, function () { xong++; });
  var b = tl.body.children[tl.body.children.length - 1];
  var ta = b.querySelector('[data-f="dia_chi"]'), gy = b.querySelector('[data-gy]');
  ta.value = '12 Đường'; ta.oninput();
  var dau = hen.splice(0); dau[dau.length - 1].f(); await xa();       /* lần gõ cũ: đang chờ Goong */
  ta.value = '12 Đường Thử'; ta.oninput();
  cho.splice(0).forEach(function (f) { f(); }); await xa();            /* lời trả cũ tới sau */
  var cu = gy.children.length;
  await chayHen();
  cho.splice(0).forEach(function (f) { f(); }); await xa();            /* lời trả của lần gõ mới */
  var r = { so_dong: gy.children.length + (cu ? 100 : 0) };
  await gy.querySelector('[data-i="0"]').onclick(); await xa();
  r.chu = ta.value;
  r.phuong = b.querySelector('[data-f="phuong"]').value;
  r.tinh = b.querySelector('[data-f="tinh"]').value;
  await b.querySelector('[data-luu]').onclick(); await xa();
  r.lat = p.lat;
  /* mở lại, gõ sửa địa chỉ sau khi chọn: không giữ toạ độ của địa chỉ cũ */
  ctx.htkFormDiaChi('', p, null, function () { xong++; });
  var b2 = tl.body.children[tl.body.children.length - 1];
  var ta2 = b2.querySelector('[data-f="dia_chi"]');
  var truocSua = b2.querySelector('[data-toa]').textContent.indexOf('Đã có vị trí') === 0 ? 1 : 0;
  ta2.value = ta2.value + ' lầu 3'; ta2.oninput();
  var sauSua = b2.querySelector('[data-toa]').textContent.indexOf('Chưa có vị trí') === 0 ? 1 : 0;
  hen = [];
  await b2.querySelector('[data-luu]').onclick(); await xa();
  return { goi_y: r, sua_bo_toa: p.lat, chu_vi_tri: [truocSua, sauSua] };
}

async function tinMoi() {
  var m = function (n) { var tin = []; for (var i = 0; i < n; i++) tin.push({ name: 'T' + i, trang_thai: 'Đã gửi' }); return { ht: {}, tin: tin, du_thao: [], cua_so: { mo: 1 } }; };
  may.m = m(1);
  var el = tl.createElement('div'); tl.body.appendChild(el);
  var o = { cuon: el, con: function () { return true; }, tinMoi: function () { napDs++; } };
  await ctx.htkNapHt(el, 'A', o); await xa();
  await ctx._henChat();                    /* lượt tải, chưa có tin mới */
  var truoc = napDs;
  may.m = m(2);
  await ctx._henChat();
  return napDs - truoc;
}

/* Máy có chuột: lăn bánh xe trên hàng chip là lướt ngang; hết chỗ lướt thì để trang cuộn. */
function luotNgang() {
  var hang = tl.createElement('div'); hang.scrollWidth = 600; hang.clientWidth = 300; hang.scrollLeft = 0;
  ctx.htkLuotNgang(hang);
  var chan = 0; function ev(dy, dx) { return { deltaY: dy, deltaX: dx || 0, preventDefault: function () { chan++; } }; }
  hang.onwheel(ev(120)); var a = hang.scrollLeft;
  hang.onwheel(ev(400)); var b = hang.scrollLeft;
  hang.onwheel(ev(50)); var c = chan;            /* đã tới mép phải: trả cho trang */
  hang.onwheel(ev(0, 80));                      /* bàn rê lướt ngang sẵn: không can thiệp */
  return [a, b, c, chan];
}

/* Codex #689: lời trả chi tiết tới SAU khi Sales đã gõ tiếp thì không ghi đè; kết quả mới không có
   phường, tỉnh thì hai ô thành rỗng, không giữ phường của địa chỉ trước. */
async function chiTietCu() {
  hen = []; cho = []; choCt = [];
  var p = { dia_chi: '9 Đường Cũ, Phường Cũ', phuong: 'Phường Cũ', tinh: 'Tỉnh Cũ', lat: 10.1, lng: 106.1 };
  async function moVaChon() {
    ctx.htkFormDiaChi('', p, null, function () {});
    var b = tl.body.children[tl.body.children.length - 1];
    var ta = b.querySelector('[data-f="dia_chi"]');
    ta.value = '15 Đường Mới'; ta.oninput();
    await chayHen(); cho.splice(0).forEach(function (f) { f(); }); await xa();
    var bam = b.querySelector('[data-gy]').querySelector('[data-i="0"]').onclick();
    return { b: b, ta: ta, bam: bam };
  }
  /* 1. Sales gõ tiếp khi chi tiết đang chờ */
  ctGiu = { dia_chi: '15 Đường Mới, Phường Mới', lat: 10.9, lng: 106.9, phuong: 'Phường Mới', tinh: 'Tỉnh Mới' };
  var m = await moVaChon();
  m.ta.value = '15 Đường Mới lầu 2'; m.ta.oninput(); hen = [];
  choCt.splice(0).forEach(function (f) { f(); }); await m.bam; await xa();
  var r1 = { chu: m.ta.value, phuong: m.b.querySelector('[data-f="phuong"]').value };
  await m.b.querySelector('[data-luu]').onclick(); await xa();
  r1.lat = p.lat;
  /* 2. kết quả mới không có phường, tỉnh */
  p.phuong = 'Phường Cũ'; p.tinh = 'Tỉnh Cũ';
  ctGiu = { dia_chi: '15 Đường Mới, Thành phố Thử', lat: 10.9, lng: 106.9 };
  m = await moVaChon();
  choCt.splice(0).forEach(function (f) { f(); }); await m.bam; await xa();
  await m.b.querySelector('[data-luu]').onclick(); await xa();
  ctGiu = null;
  return { go_tiep: r1, khong_phuong: { phuong: p.phuong, tinh: p.tinh, lat: p.lat } };
}

/* v1059 (anh Việt 25/12/2026): bật Xuất hoá đơn VAT thì điền công ty khách hay dùng; đã có mã số thuế thì giữ;
   khách có nhiều công ty thì Sales bấm đổi được. */
async function congTyVat() {
  var A = { mst: '0100000001', ten_cty: 'Công ty A', dia_chi: '1 Đường Thử', email: 'a@thu.example' }, B = { mst: '0100000002', ten_cty: 'Công ty B', dia_chi: '2 Đường Thử', email: '' };
  async function mo(them, ds) {
    hen = []; vm.runInContext('HTK_NHAP = null', ctx);   /* mỗi lượt một nháp mới, không mở lại nháp lượt trước */ may.cong_ty = ds;
    may.p = Object.assign({ ten: 'Chị Thử', sdt: '0900000001', dia_chi: '', mon: [], tai_quay: 1, nguoi_nhan_la_nguoi_dat: 1, cua_hang: 'D1', vat: 0 }, them);
    thieuMay = { tong: {}, loi: [], thieu: [], o_thieu: [] };
    var el = tl.createElement('div'); tl.body.appendChild(el);
    await ctx.htkVeKhach(el, 'A', 1, { chan: 1 }); await xa();
    var kb = el.querySelector('.hk-kb');
    kb.querySelector('[data-ct="vat"]').onclick(); await xa();
    return kb;
  }
  function doc(kb) { return ['mst', 'ten_cty', 'dia_chi_cty', 'email_hd'].map(function (k) { return kb.querySelector('[data-o="' + k + '"]').value; }).concat(kb.querySelectorAll('[data-laycty]').length); }
  var kb = await mo({}, [A, B]), ra = { bat: doc(kb) };
  kb.querySelector('[data-laycty="1"]').onclick(); await xa(); ra.doi = doc(kb);
  ra.mot = doc(await mo({}, [A]));
  ra.giu = doc(await mo({ mst: '0100000009', ten_cty: 'Công ty khác' }, [A]));
  ra.khong_co = doc(await mo({}, []));
  may.cong_ty = []; vm.runInContext('HTK_NHAP = null', ctx);
  return ra;
}

/* v1060 (Codex #1041): màn ba cột, đang soạn đơn ở Facebook thì Sales đổi trả lời qua Instagram. Đơn theo sang Instagram,
   chữ đang gõ giữ nguyên, lên đơn và đọc lại đều ở kênh mới. */
async function doiKenh() {
  var giu = { nap: ctx.htkNapHt, ds: ctx.htkNapDs }, oChat = null, c3, ra = {};
  hen = []; vm.runInContext('HTK_NHAP = null', ctx);
  may.p = { ten: '', sdt: '', dia_chi: '', mon: [], tai_quay: 1, nguoi_nhan_la_nguoi_dat: 1, cua_hang: 'D1', thanh_toan: 'chuyen_khoan' };
  thieuMay = { tong: {}, loi: [], thieu: [], o_thieu: [] };
  ctx.vgbManNay = function () { return function () { return true; }; }; ctx.scrHopThu = 1; ctx.scrCaiDatTroLy = 1; ctx.go = function () {};
  ctx.frame = function (t, html) { var x = tl.createElement('div'); x.innerHTML = html; tl.body.appendChild(x); return x; };
  ctx.htkNapDs = function (c1) { c1.hkDs = [{ name: 'FB' }]; return Promise.resolve(); };
  ctx.htkNapHt = function (el, ht, o) { oChat = o; return Promise.resolve(); };
  function luu() { return goiHt.filter(function (g) { return g[0] === 'd.luu_nhap'; }).map(function (g) { return g[1]; }); }
  await ctx.htkMay(); await xa();
  c3 = tl.body.children[tl.body.children.length - 1].querySelector('#hkC3');
  var timC3 = c3.querySelector; c3.querySelector = function (c) { return c === '.hk-o textarea' ? null : timC3.call(c3, c); };   /* DOM giả không hiểu bộ chọn hai chặng */
  oChat.khach(1); await xa(); await xa();
  goiHt = [];
  oChat.doiHt('IG'); await xa(); ra.chua_go = luu();
  oChat.doiHt('FB');
  var ten = c3.querySelector('[data-o="ten"]'); ten.value = 'Chị Thử'; ten.oninput(); await xa(); await chayHen();
  ra.luu_dau = luu(); goiHt = [];
  ten = c3.querySelector('[data-o="ten"]'); ten.value = 'Chị Thử Hai'; ten.oninput();
  oChat.doiHt('IG'); await xa(); await xa();
  ra.doi = luu(); ra.chu = [c3.querySelector('[data-o="ten"]').value, may.p.ten]; goiHt = [];
  await c3.querySelector('[data-lendon]').onclick(); await xa(); await xa();
  ra.len_don = goiHt.filter(function (g) { return /luu_nhap|mo_tao_don/.test(g[0]); }).map(function (g) { return g[1]; }).filter(function (x, i, ds) { return ds.indexOf(x) === i; });
  ctx.htkNapHt = giu.nap; ctx.htkNapDs = giu.ds;
  return ra;
}

(async function () {
  var kq = await theTaoDon();
  kq.doi_kenh = await doiKenh();
  kq.cong_ty_vat = await congTyVat();
  var dc = await oDiaChi();
  kq.goi_y = dc.goi_y; kq.sua_bo_toa = dc.sua_bo_toa; kq.chu_vi_tri = dc.chu_vi_tri;
  kq.tin_moi = await tinMoi();
  kq.ten_cua_hang = await tenCuaHang();
  kq.luot_ngang = luotNgang();
  kq.chi_tiet_cu = await chiTietCu();
  console.log(JSON.stringify(kq));
})().catch(function (e) { console.log(JSON.stringify({ loi: String(e && e.stack || e) })); });
