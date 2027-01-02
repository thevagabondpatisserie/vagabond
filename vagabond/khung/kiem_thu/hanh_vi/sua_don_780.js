/* v780 (Loan Anh hỏi, anh Việt chọn 1A, 10/12/2026): Sửa đơn ngay trên bảng xem lại đơn. Bấm Sửa đơn thì thẻ
 * Tạo đơn mở ở chế độ sửa (dải Đang sửa, không Điền từ chat, khoá cách trả, giữ giảm ERP, nút Cập nhật đơn);
 * Cập nhật đơn xem trước, xác nhận, gửi kèm phiên bản, mời gửi QR khi máy chủ báo.
 * Chạy THẬT htkVeKhach, htkTaoDon, htkVeDon, htkDonCuaKhach, htkMoSua, htkCapNhat, htkTomSua trên DOM giả.
 *
 *   node sua_don_780.js [đường 97-hop-thu.js]     in JSON kết quả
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



var DON = { name: 'DHT-A', ma_don: 'VGB2612D0001', tong: 820000, gui_luc: '2026-12-10 12:03:00', noi_len: 'ERP', ten: 'Chị Thử', sdt: '0900000001',
  ngay: '2026-12-24', khung_gio: '14h - 16h', tai_quay: 0, cua_hang: 'Làm và giao từ 9TCV', dia_chi: '5 Đường Thử',
  nguoi_nhan: '', mon: [{ ten: 'Bánh Thử', sl: 2, gia: 400000, anh: '' }], phi_giao: 20000, loi_chuc: '', ghi_chu: '',
  thanh_toan: 'Chuyển khoản QR', tien: { ma: 'cho_tra', chu: 'Chờ khách trả', mau: 'va' }, sua_duoc: 1, so_lan_sua: 0 };
var may = { khoa_mo: 0, xem: null, cap: null };
var tra = [];
function the(sua) {
  var p = { ten: 'Chị Thử', sdt: '0900000001', mon: [{ ma: 'M1', sl: 2, ten: 'Bánh Thử', gia: 400000 }], tai_quay: 0, nguoi_nhan_la_nguoi_dat: 1,
    cua_hang: 'D1', ngay: '2026-12-24', khung_gio: '14h - 16h', dia_chi: '5 Đường Thử', thanh_toan: 'chuyen_khoan', giam: 0, phi_giao: 20000 };
  return {
    ht: { kenh: 'zalo', ten_kenh: 'Zalo', ten_kenh_khach: 'Chị Thử', khach: '', nguon: 'Zalo' },
    p: p, ma: '', trang_thai: 'Nháp', tong: { tong: 820000, tien_mon: 800000, phi_khach: 20000 },
    cua_hang: [{ ma: 'D1', nhan: 'Pickup tại 9TCV', ngan: '9TCV', dia_chi: '9 Đường Thử' }], khung_gio: ['14h - 16h'], sales: [],
    da_len: sua ? [] : [{ name: 'DHT-A', ma_don: DON.ma_don, tong: 820000, gui_luc: DON.gui_luc, link_tt: '', phieu_dat: 'SO-1', the: 0, xem: DON, tien: DON.tien }],
    diem_club: 0, thanh_toan: [{ ma: 'chuyen_khoan', ten: 'Chuyển khoản', dung: 1, giai_thich: 'QR' }, { ma: 'tien_mat', ten: 'Tiền mặt', dung: 1, giai_thich: '' }], ai: 1,
    sua: sua ? { ma: 'DHT-A', ma_don: DON.ma_don, nguon: 'ERP', tong_cu: 820000, phien_ban: '2026-12-10 22:00:00', giu_giam: 1 } : undefined
  };
}
var xacNhan = 0;
var maSua = [];
var qrGui = 0;
var ctx = {
  console: console, Promise: Promise, JSON: JSON, Math: Math, Date: Date, String: String, parseInt: parseInt,
  setTimeout: function (f, ms) { hen.push({ f: f, ms: ms }); return hen.length; },
  clearTimeout: function (i) { if (i && hen[i - 1]) hen[i - 1].f = null; },
  document: tl, window: { addEventListener: function () {} },
  HTK_M: 'm.', HTK_D: 'd.', HTK_D_SUA: 's.',
  api: function (ten, a) {
    goi.push(ten);
    if (ten === 's.mo_sua_don') { if (may.khoa_mo) return Promise.reject('Đơn đã có vận đơn'); return Promise.resolve(the(1)); }
    if (ten === 'd.mo_tao_don') return Promise.resolve(the(0));
    if (ten === 's.xem_sua') { tra.push(a); return Promise.resolve(may.xem); }
    if (ten === 's.cap_nhat_don') { tra.push(a); return Promise.resolve(may.cap); }
    if (ten === 'd.xem_tong') { maSua.push(a.ma_sua); return Promise.resolve({ tong: { tong: 820000 }, thieu: [] }); }
    return Promise.resolve({});
  },
  toast: function (c) { thongBao.push(c); }, busy: function () {}, sheet: function () {}, promptSheet: function () { return Promise.resolve(''); },
  confirmSheet: function () { xacNhan++; return Promise.resolve(true); },
  h: function (x) { return String(x == null ? '' : x).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/"/g, '&quot;'); },
  today: function () { return '2026-12-10'; }, money: function (n) { return String(+n || 0); }, anhMon: function () { return ''; },
  htkIc: function () { return ''; }, htkAv: function () { return '<span></span>'; }, htkTt: function (a, b) { return '<span class="hk-tt ' + a + '">' + b + '</span>'; },
  htkGio: function () { return ''; }, htkLoi: function (e) { return String(e); },
  htkSoDiaChi: function () {}, htkGuiQr: function () { qrGui++; return Promise.resolve(); },
  htkSheet: function (td, than) { var box = tl.createElement('div'); box.setAttribute('class', 'shb'); box.innerHTML = '<div class="shh"><b>' + td + '</b></div>' + than; tl.body.appendChild(box); return { box: box, dong: function () { box.remove(); } }; },
  htkRong: function () { return true; }, htkVeDaiTin: function () {}, htkVeSoan: function () {}, htkXuongDay: function () {},
  htkODay: function () { return true; }, htkGiuCu: function (cu, m2) { return m2; },
  htkHen: function (el, ms, f) { ctx._henChat = f; },
  htkLogo: function () { return ''; }, HTK_TEN_KENH: {}, htkSoNhip: function () { return null; }
};
ctx.vgbODangGo = function () { return null; }; ctx.vgbVeGiuO = function (g, html) { g.innerHTML = html; return false; };
vm.createContext(ctx);
vm.runInContext(dongVar('HTK_S2') + dongVar('HTK_SUA') + dongVar('HTK_O_DOI') + dongVar('HTK_LAP_LAI') + dongVar('HTK_DAU') + khoiNhap() + ['htkLuuNhap', 'htkLapLai', 'htkGopDau', 'htkDatDiaChi', 'htkVeKhach', 'htkChanNut', 'htkTaoDon', 'htkTaoDonLai', 'htkVeDon', 'htkVeTong', 'htkVePhiSi',
  'htkHoSoKenh', 'htkTenCh', 'htkOThieu', 'htkOCua', 'htkOTim', 'htkDanhDau', 'htkTenTran', 'htkNhanGoi', 'htkHangGoi', 'htkGhepAi', 'htkBoAi', 'htkGoiYMon', 'htkGiaMon', 'htkLaDiaNia', 'htkDatDiaNia', 'htkComboCung', 'htkComboChu', 'htkComboHtml', 'htkComboTuMay', 'htkQuaTangHtml', 'htkDoiMonQua', 'htkDiaNia', 'htkThemMonGoiY', 'htkLocGoiY', 'htkSalesChon', 'htkKhoaNhap', 'htkSao', 'htkThayP', 'htkGop3', 'htkGiuTro', 'htkSuaTay', 'htkBoSua', 'htkDoiAi', 'htkApDoi', 'htkApTuDien', 'htkThongTin', 'htkDonCuaKhach', 'htkDongDon', 'htkChiTietDon', 'htkChipNgay', 'htkCongNgay', 'htkXepDon', 'htkConTra', 'htkGanDon', 'htkChotDon', 'htkGuiXacNhan',
  'htkMoSua', 'htkTangCua', 'htkTangLyDo', 'htkTangChon', 'htkTangHtml', 'htkCapNhat', 'htkTomSua', 'htkNgay', 'htkNgayVn'].map(cat).join('\n') + '\nthis.htkVeKhach = htkVeKhach; this.htkDonCuaKhach = htkDonCuaKhach; this.htkGanDon = htkGanDon;', ctx);

async function xa() { for (var i = 0; i < 8; i++) await new Promise(function (r) { setImmediate(r); }); }
function chuCua(e) { return e ? String(e.textContent || '') : ''; }
function bangMo() { var ds = tl.body.querySelectorAll('.shb'); return ds.length ? ds[ds.length - 1] : null; }
function nutDay() { var c = vf.querySelectorAll('button'); return c.length ? c : tl.body.querySelectorAll('.hk-chanmay button'); }

/* v1297 đơn Tạm lưu khi chưa đủ lý do tặng, chưa chọn cách trả: mở sửa thì điền tiếp được; đơn đã xác nhận thì khoá. */
async function sua1296(tg, tam, ttCu) {
  var goc = the;
  the = function (s) { var d = goc(s); d.p.thanh_toan = ttCu; d.p.tang_ma = d.p.tang_them = ''; d.tang = tg; d.thanh_toan.push({ ma: 'hang_tang', ten: 'Hàng tặng', dung: 1 }); if (d.sua) { d.sua.tam = tam; d.sua.tt_cu = ttCu; } return d; };
  may.xem = { thay_doi: ['Lý do tặng'], loi: [] }; may.cap = { ok: 1, loi_nhan: 'x' }; tra.length = 0;
  var el = tl.createElement('div'); tl.body.appendChild(el);
  await ctx.htkVeKhach(el, 'HT-1', 1, { chan: 1 }); await xa(); await xa();
  var kb = el.querySelector('.hk-kb'); kb.querySelector('[data-xemdon]').onclick(); await xa();
  kb.querySelector('[data-suadon]').onclick(); await xa(); await xa();
  kb = el.querySelector('.hk-kb'); var q = function (c) { return kb.querySelector(c); };
  var kq = { khoa: q('[data-tt="hang_tang"]').hasAttribute('disabled') };
  if (!kq.khoa) { q('[data-tt="hang_tang"]').onclick(); await xa(); }
  kq.mo_ly_do = !!q('[data-tangloai]');
  if (kq.mo_ly_do) {
    q('[data-tangloai="vip"]').onclick(); await xa(); q('[data-tangma="V1"]').onclick(); await xa();
    await (vf.querySelector('[data-capnhat]') || tl.body.querySelector('[data-capnhat]')).onclick(); await xa(); await xa();
    var p = JSON.parse((tra[1] || {}).du_lieu || '{}'); kq.gui = [p.thanh_toan, p.tang_ma, p.tang_them];
  }
  el.remove(); the = goc;
  return kq;
}

(async function () {
  var kq = {};
  if (process.argv[3]) {
    var tg = JSON.parse(process.argv[3]);
    console.log(JSON.stringify([await sua1296(tg, 1, 'hang_tang'), await sua1296(tg, 1, ''), await sua1296(tg, 0, 'hang_tang')]));
    return;
  }
  /* Bảng xem lại: có nút khi sửa được, không có khi đơn huỷ / web. */
  var bam = null, hop = tl.createElement('div'); tl.body.appendChild(hop);
  function xem(don) { hop.innerHTML = ctx.htkDonCuaKhach([don], { mo: don.name }); ctx.htkGanDon(hop, [don], { mo: don.name }, { ve: function () {}, lai: function () {}, sua: function (z) { bam = z.name; } }); }
  xem(DON); var n = hop.querySelector('[data-suadon]');
  var co = n ? 1 : 0; if (n) n.onclick(); await xa();
  xem(Object.assign({}, DON, { sua_duoc: 0 }));
  var khong = hop.querySelector('[data-suadon]') ? 1 : 0; hop.remove();
  kq.nut_sua = { co: co, khong: khong, bam_goi: bam };

  /* Thẻ Tạo đơn: bấm đơn đã lên, bấm Sửa đơn: thẻ mở lại ở chế độ sửa. */
  var el = tl.createElement('div'); tl.body.appendChild(el);
  await ctx.htkVeKhach(el, 'HT-1', 1, { chan: 1 }); await xa(); await xa();
  var kb = el.querySelector('.hk-kb');
  goi.length = 0;
  kb.querySelector('[data-xemdon]').onclick(); await xa();
  kb.querySelector('[data-suadon]').onclick(); await xa(); await xa();
  kb = el.querySelector('.hk-kb');
  var chip = kb.querySelectorAll('[data-tt]');
  var giam = kb.querySelector('[data-o="giam"]');
  var nut = nutDay().map(function (x) { return chuCua(x).trim(); }).filter(function (x) { return x; });
  await new Promise(function (r) { setImmediate(r); });
  kq.tong_sua = maSua.filter(function (m) { return m === 'DHT-A'; }).length > 0 && maSua.indexOf('') >= 0 ? 1 : 0;
  kq.the_sua = { dai: chuCua(kb).indexOf('Đang sửa đơn VGB2612D0001') >= 0 ? 1 : 0, dien_ai: kb.querySelector('[data-dienai]') ? 1 : 0,
    da_len: kb.querySelector('[data-xemdon]') ? 1 : 0, chip_tra_khoa: chip.length && chip.every(function (c) { return c.hasAttribute('disabled'); }) ? 1 : 0,
    giam_khoa: giam && giam.hasAttribute('disabled') ? 1 : 0, nut: nut, goi_mo: goi.indexOf('s.mo_sua_don') >= 0 ? 'mo_sua_don' : '' };

  /* Cập nhật đơn: máy chủ báo thay đổi, xác nhận, gửi phiên bản, máy chủ bảo gửi QR. */
  may.xem = { thay_doi: ['Bánh Thử: 2 thành 3'], tong_cu: 820000, tong_moi: 1220000, da_tra: 820000, cau: 'Khách còn phải trả thêm 400.000 đ.', loi: [] };
  may.cap = { ok: 1, ma_don: DON.ma_don, chenh: { loai: 'thu_them', so: 400000 }, gui_qr: 1, loi_nhan: 'Đã cập nhật đơn' };
  goi.length = 0; tra.length = 0; xacNhan = 0; qrGui = 0;
  var cn = vf.querySelector('[data-capnhat]') || tl.body.querySelector('[data-capnhat]');
  await cn.onclick(); await xa(); await xa();
  kq.cap_nhat = { goi: goi.filter(function (g) { return g.indexOf('s.') === 0; }).map(function (g) { return g.slice(2); }),
    phien_ban: (tra[1] || {}).phien_ban, xac_nhan: xacNhan, qr: qrGui };

  /* Đơn Pancake khách đã trả một phần: máy chủ báo thu thêm nhưng gui_qr 0 thì không mời gửi QR. */
  await ctx.htkVeKhach(el, 'HT-1', 1, { chan: 1 }); await xa(); await xa();
  kb = el.querySelector('.hk-kb');
  kb.querySelector('[data-xemdon]').onclick(); await xa();
  kb.querySelector('[data-suadon]').onclick(); await xa(); await xa();
  may.cap = { ok: 1, ma_don: DON.ma_don, chenh: { loai: 'thu_them', so: 400000 }, gui_qr: 0, loi_nhan: 'Đã cập nhật đơn' };
  qrGui = 0;
  cn = vf.querySelector('[data-capnhat]') || tl.body.querySelector('[data-capnhat]');
  await cn.onclick(); await xa(); await xa();
  kq.cap_nhat.khong_qr = qrGui === 0 ? 1 : 0;

  /* Máy chủ báo lỗi ở bước xem trước: không gửi cập nhật. */
  goi.length = 0; tra.length = 0; thongBao.length = 0;
  await ctx.htkVeKhach(el, 'HT-1', 1, { chan: 1 }); await xa(); await xa();
  kb = el.querySelector('.hk-kb');
  kb.querySelector('[data-xemdon]').onclick(); await xa();
  kb.querySelector('[data-suadon]').onclick(); await xa(); await xa();
  may.xem = { thay_doi: ['x'], loi: ['Không đổi cách thanh toán khi sửa đơn.'] };
  goi.length = 0; thongBao.length = 0;
  cn = vf.querySelector('[data-capnhat]') || tl.body.querySelector('[data-capnhat]');
  await cn.onclick(); await xa();
  kq.cap_nhat_loi = { goi: goi.filter(function (g) { return g.indexOf('s.') === 0; }).map(function (g) { return g.slice(2); }),
    toast: thongBao.some(function (t) { return t.indexOf('cách thanh toán') >= 0; }) ? 1 : 0 };

  /* Máy chủ khoá khi mở sửa (đã có vận đơn): báo, mở thẻ thường. */
  may.khoa_mo = 1; thongBao.length = 0;
  await ctx.htkVeKhach(el, 'HT-1', 1, { chan: 1 }); await xa(); await xa();
  kb = el.querySelector('.hk-kb');
  kb.querySelector('[data-xemdon]').onclick(); await xa();
  goi.length = 0;
  kb.querySelector('[data-suadon]').onclick(); await xa(); await xa();
  kb = el.querySelector('.hk-kb');
  kq.mo_khoa = { goi: goi.filter(function (g) { return g === 's.mo_sua_don' || g === 'd.mo_tao_don'; }).map(function (g) { return g.slice(2); }),
    toast: thongBao.some(function (t) { return t.indexOf('vận đơn') >= 0; }) ? 1 : 0, dai: chuCua(kb).indexOf('Đang sửa đơn') >= 0 ? 1 : 0 };
  console.log(JSON.stringify(kq));
})().catch(function (e) { console.log(JSON.stringify({ loi: String(e && e.stack || e) })); });
