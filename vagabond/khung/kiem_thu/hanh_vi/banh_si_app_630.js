/* Ca kiểm HÀNH VI v630: màn "Đơn sỉ web" và "Khách sỉ web" (bánh sỉ) trên app.
 *
 * Nạp THẬT 64-banh-si.js cùng các hàm nền nó gọi (h, money, anhMon, sheet,
 * confirmSheet, promptSheet, dsCongCu, posChipNut, kmHangChip...) vào DOM giả;
 * máy chủ giả trả đúng hình dạng của banh_si.ds_don, xem_don, ds_dang_ky,
 * ds_khach, bang_gia. Mỗi ca bấm đúng chuỗi thao tác của Sales, kho, bếp,
 * kế toán.
 *
 * Chạy:  node vagabond/khung/kiem_thu/hanh_vi/banh_si_app_630.js
 */
'use strict';

var fs = require('fs');
var path = require('path');
var vm = require('vm');
var dg = require('./dom_gia.js');

var GOC = path.resolve(__dirname, '..', '..', '..', '..');
var BEP = path.join(GOC, 'vagabond', 'public', 'js', 'bep');
function doc(t) { return fs.readFileSync(path.join(BEP, t), 'utf8'); }
var NEN = doc('00-nen.js'), POS = doc('09-tinh-tien-quay.js'), KHUON = doc('15-khuon-danh-sach.js');
var KM = doc('13-khuyen-mai.js'), KHO = doc('03-kho-chung-tu.js');
var MAN = doc('64-banh-si.js'), DON = doc('63-don-dat-truoc.js');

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
var HAM = ['h', 'money', 'today', 'vgbChuan', 'vgbKhop', 'anhMon', 'sheet', 'confirmSheet', 'promptSheet'].map(function (t) { return layHam(NEN, t); })
  .concat([layHam(POS, 'posChipNut')])
  .concat(['dsccHang', 'dsCongCu', 'dsCongCuNoi', 'dsKhoangToi', 'dsTrongKhoangToi', 'dsDemTheo', 'dsDemKhoangToi', 'dsNhanGon'].map(function (t) { return layHam(KHUON, t); }))
  .concat(['var scanBarcode = function () { return Promise.resolve(null); };'])
  .concat([layHam(KM, 'kmHangChip'), layHam(KHO, 'errMsg'), layHam(doc('06-nhap-kho-kiem-ke.js'), 'isSales')])
  /* Chi tiết đơn sỉ dùng chung khuôn khối của màn Đơn hàng (63). */
  .concat(["var SDD_THU = ['Chủ Nhật', 'Thứ Hai', 'Thứ Ba', 'Thứ Tư', 'Thứ Năm', 'Thứ Sáu', 'Thứ Bảy'];", layHam(doc('12-van-don.js'), 'vdSoLuong'), layHam(doc('12-van-don.js'), 'vdSl')])
  .concat(['sddKhoi', 'sddDongXem', 'sddMonDong', 'sddNhanNgay', 'sddNgayThuong', 'sddMa', 'sddHangMa', 'sddGioGon'].map(function (t) { return layHam(DON, t); })).join('\n');

var HOM = '2026-11-05';
function dong(ma, sl, gia) { return { ma: ma, ten: 'Bánh ' + ma, sl: sl, gia: gia, tien: sl * gia, anh: '' }; }
function don(ten, ma, tt, nhan, ngay, traTruoc, con, phieu) {
  var d = [dong('BANU00001', 30, 28000), dong('BANU00002', 20, 32000)];
  return { name: ten, ma: ma, trang_thai: tt, nhan: nhan, khach: 'Café Lá Me', ma_khach: 'SI00012', ngay: ngay, dat_luc: '2026-11-02 09:30',
    tra_truoc: traTruoc, cach_tra: traTruoc ? 'Trả trước' : 'Công nợ', tong: 1480000, chua_vat: 1370370, vat: 109630, con_lai: con,
    so_cai: 50, dong: d, ghi_chu: '', hoa_don: tt === 'da_giao' ? 'HDB-26-11-00009' : '', han_no: tt === 'da_giao' && !traTruoc ? '2026-11-20' : '',
    phieu: phieu || [] };
}
var DON = {
  'SO-1': don('SO-1', 'BSI26110001', 'cho_giao', 'Chờ giao', HOM, 0, 0),
  'SO-2': don('SO-2', 'BSI26110002', 'cho_tt', 'Chờ chuyển khoản', '2026-11-06', 1, 1480000),
  'SO-3': don('SO-3', 'BSI26110003', 'cho_giao', 'Chờ giao', '2026-11-06', 1, 0, [{ name: 'PE-B', so_tien: 1480000, docstatus: 0, ngay: '2026-11-03' }]),
  'SO-4': don('SO-4', 'BSI26110004', 'da_giao', 'Đã giao', '2026-11-04', 0, 0),
};
var TT = [{ k: 'cho_tt', ten: 'Chờ chuyển khoản' }, { k: 'cho_giao', ten: 'Chờ giao' }, { k: 'da_giao', ten: 'Đã giao' }, { k: 'da_huy', ten: 'Đã huỷ' }];
var KHO_DS = [{ ma: 'Kho Sỉ - VGB', ten: 'Kho Sỉ' }, { ma: 'Kho TCV - VGB', ten: 'Kho TCV' }];
var DK = [{ name: 'dk1', ten_quan: 'Café Lá Me', mst: '0312345678', sdt: '0909123456', loai_hinh: 'Quán cà phê', luong_tuan: '50 - 200 cái',
  trang_thai: 'Chờ duyệt', khach: '', ten_khach: '', xu_ly: '', luc: '2026-11-02 08:00' }];
var KE_TOAN = 0, CO_TIEN = 1, TRA = {}, LOI = {}, GS_SUA = 1, GS_DUYET = 1;
var DG_CHO = null, DG_KQ = { nguong: 35, dong: { 'GHD-1': { muc: 'xem', chu: 'Cần xem', ly_do: 'Giá vốn vượt mức cho phép 35%. Từ 31.500 đ thì đạt.', thue: 10, gia_net: 24545, gia_von: 9940, ty_le: 40.5, lai: 14605,
  gia_dat: 31500, gia_le: 60000, giam_le: 55, quan_khac: [28000, 30000], so_quan: 3, gia: 27000, ly_do_tra: 'Giá này thấp, thương lượng lại từ 31.500 đ một cái (đã gồm VAT).' } } };
/* Logo khách (Customer.image) máy chủ trả ở ô `logo`, chỉ ảnh /files/ công khai. */
var LOGO = '/files/la-me-logo.png';

function anTien(r) {
  r = JSON.parse(JSON.stringify(r));
  ['tong', 'chua_vat', 'vat', 'con_lai'].forEach(function (k) { r[k] = null; });
  r.phieu = []; r.dong.forEach(function (d) { d.gia = null; d.tien = null; });
  return r;
}

function dungMoi(vai) {
  var tai = dg.taiLieuGia();
  var khung = new dg.ElementGia('div');
  khung.parentNode = tai.body;
  tai.body.children.push(khung);
  var goi = [], toastDs = [], dieuHuong = [], kho = {};
  var that = {
    document: tai, console: console, Math: Math, JSON: JSON, String: String, Array: Array, Object: Object,
    RegExp: RegExp, Promise: Promise, Number: Number, Date: Date, setTimeout: setTimeout, clearTimeout: clearTimeout, isNaN: isNaN, encodeURIComponent: encodeURIComponent,
    localStorage: { getItem: function (k) { return kho[k] || null; }, setItem: function (k, v) { kho[k] = String(v); } },
    FileReader: function () { var fr = this; this.readAsDataURL = function (f) { fr.result = 'data:image/png;base64,' + f.noiDung; setTimeout(function () { fr.onload(); }, 0); }; },
    S: { roles: vai, stack: [] },
    hasRole: function (r) { return vai.indexOf(r) >= 0; },
    frame: function (t, html, opt) {
      khung.innerHTML = html + (opt && opt.footer ? '<div class="vf">' + opt.footer + '</div>' : ''); khung._nghe = {}; khung.onclick = null; that._t = t; return khung;
    },
    go: function (fn) { dieuHuong.push(fn.name || 'anDanh'); return fn(); },
    /* v690: màn async hỏi vgbManNay (phần 01) trước khi vẽ; ca này nạp riêng phần màn nên giả hàm đó luôn còn đứng. */
    vgbManNay: function () { return function () { return true; }; },
    busy: function () {},
    toast: function (m) { toastDs.push(m); },
    baoTin: function (m) { toastDs.push(m); },
    bcTaiVe: function () {},
    api: function (duong, ts) {
      goi.push({ duong: duong, ts: ts });
      if (LOI[duong]) return Promise.reject(new Error(LOI[duong]));
      if (duong === 'vagabond.banh_si.ds_don') {
        var rows = Object.keys(DON).map(function (k) { return CO_TIEN ? DON[k] : anTien(DON[k]); });
        var dem = {}; rows.forEach(function (r) { dem[r.trang_thai] = (dem[r.trang_thai] || 0) + 1; });
        return Promise.resolve({ rows: rows, dem: dem, hom_nay: HOM, trang_thai: TT, co_tien: CO_TIEN, kho: CO_TIEN ? KHO_DS : [], la_ke_toan: KE_TOAN });
      }
      if (duong === 'vagabond.banh_si.xem_don') {
        var r = JSON.parse(JSON.stringify(DON[ts.name]));
        if (!CO_TIEN) return Promise.resolve(anTien(r));
        r.kho = KHO_DS; r.la_ke_toan = KE_TOAN;
        r.qr = r.trang_thai === 'cho_tt' ? { anh: 'data:image/svg+xml;base64,QR', ngan_hang: 'MB', stk: '0931224334', noi_dung: r.ma } : null;
        r.loi_giao = r.phieu.some(function (p) { return p.docstatus === 0; }) ? 'Phiếu thu PE-B chờ kế toán ghi sổ' : '';
        return Promise.resolve(r);
      }
      if (duong === 'vagabond.gia_si.danh_gia_cho') return DG_CHO ? new Promise(function (ok) { DG_CHO.push(ok); }) : Promise.resolve(DG_KQ);
      if (duong === 'vagabond.banh_si.ds_dang_ky') return Promise.resolve({ rows: DK, dem: { 'Chờ duyệt': 1, 'Đã duyệt': 3, 'Từ chối': 0 }, trang_thai: ['Chờ duyệt', 'Đã duyệt', 'Từ chối'] });
      if (duong === 'vagabond.banh_si.ds_khach') return Promise.resolve({ rows: [{ name: 'SI00012', customer_name: 'Café Lá Me', vgb_si_sdt: '0909123456', vgb_si_cuoi_ky: 1, so_mon: 2, logo: LOGO, bac: 'Sỉ thường' },
        { name: 'SI00013', customer_name: 'Hotel Sen', vgb_si_sdt: '0911000111', vgb_si_cuoi_ky: 0, so_mon: 0, bac: 'Sỉ chung' }] });
      if (duong === 'vagabond.banh_si.tim_khach') return Promise.resolve([{ name: 'SI00020', customer_name: 'Công ty Lá Me', tax_id: '0312345678', customer_group: 'Khách sỉ B2B', logo: LOGO }, { name: 'SI00021', customer_name: 'Quán Mới', customer_group: 'Khách sỉ B2B', logo: '' }]);
      if (duong === 'vagabond.banh_si.bang_gia') return Promise.resolve({ khach: { name: 'SI00012', customer_name: 'Café Lá Me', vgb_si_web: 1, vgb_si_cuoi_ky: 0, vgb_si_sdt: '0909123456', logo: LOGO },
        gia: [{ ma: 'BANU00001', ten: 'Croissant bơ', gia: 28000, anh: '', dvt: 'Cái', nguon: 'hop_dong', muc: [[1, 28000]] },
          { ma: 'BANU00003', ten: 'Pain suisse', gia: 33000, anh: '', dvt: 'Cái', nguon: 'chung', muc: [[1, 33000], [50, 31000], [200, 29000]] }],
        bac: '', bang_moi: 'Sỉ chung', san: 'Sỉ lớn', san_mon: { BANU00001: 26000, BANU00002: 29000 },
        ds_bang: [{ ten: 'Sỉ chung', cho_quan_moi: 1 }, { ten: 'Sỉ thường', cho_quan_moi: 0 }, { ten: 'Sỉ lớn', cho_quan_moi: 0, la_muc_san: 1 }],
        hd: [{ name: 'GHD-1', mon: 'BANU00002', ten_mon: 'Pain au chocolat', gia: 27000, gia_san: 29000, trang_thai: 'Chờ Kế toán duyệt', luc_gui: '2026-12-17 09:00:00' }],
        goi_y: [{ ma: 'BANU00002', ten: 'Pain au chocolat', gia: 31000, ngay: '2026-10-20', hoa_don: 'HD-5', tu_ma: 'BAWS00011', anh: '', dvt: 'Cái' }],
        ngung: [{ ma: 'BANU00009', ten: 'Bánh mì đen', anh: '', ly_do: 'Quán đổi nhà cung cấp', nguon: 'Sales bấm Ngừng bán', luc: '2026-12-10 09:00:00' }] });
      if (duong === 'vagabond.gia_si.ds_bang') return Promise.resolve({ sua: GS_SUA, rows: [
        { name: 'Sỉ chung', kieu: 'Ba mức số lượng', cho_quan_moi: 1, la_muc_san: 0, so_mon: 1, so_quan: 0, tat: 0 },
        { name: 'Sỉ lớn', kieu: 'Một giá mỗi món', cho_quan_moi: 0, la_muc_san: 1, so_mon: 1, so_quan: 2, tat: 0 }] });
      if (duong === 'vagabond.gia_si.xem_bang') return Promise.resolve({ sua: GS_SUA, lich_su: [],
        bang: { ten: ts.ten, kieu: ts.ten === 'Sỉ chung' ? 'Ba mức số lượng' : 'Một giá mỗi món', cho_quan_moi: ts.ten === 'Sỉ chung' ? 1 : 0, muc_2: 50, muc_3: 200,
          modified: '2026-12-17 08:00:00', so_quan: 0, bang_moi: 'Sỉ chung' },
        mon: [{ ma: 'BANU00001', ten: 'Croissant bơ', nhom: 'Viennoiserie', anh: '', g1: 30000, g2: 28000, g3: 26000, chung: 26000 },
          { ma: 'BANU00002', ten: 'Pain au chocolat', nhom: 'Viennoiserie', anh: '', g1: null, g2: null, g3: null, chung: null }] });
      if (duong === 'vagabond.gia_si.ds_hd') return Promise.resolve({ duyet: GS_DUYET, tong: 1, dem_tt: { 'Chờ Kế toán duyệt': 1 }, dem_kh: { 'Café Lá Me': 1 },
        trang_thai: ['Chờ Kế toán duyệt', 'Trả lại', 'Đã duyệt'],
        rows: [{ name: 'GHD-1', khach: 'SI00012', ten_khach: 'Café Lá Me', mon: 'BANU00002', ten_mon: 'Pain au chocolat', gia: 27000, gia_san: 29000,
          tu_ngay: '2026-12-17', den_ngay: '', so_hd: 'HĐ 01', trang_thai: 'Chờ Kế toán duyệt', luc_gui: '2026-12-17 09:00:00', ten_nguoi_gui: 'Sales A' }] });
      if (duong === 'vagabond.banh_si.tim_mon') return Promise.resolve([{ name: 'BANU00007', item_name: 'Tart trứng', image: '', stock_uom: 'Cái', item_group: 'Tart' }]);
      return Promise.resolve(TRA[duong] || { ok: 1 });
    },
  };
  that.window = that;
  require('./loc_gon_that.js')(that);
  vm.runInNewContext(HAM, that, { filename: 'ham-nen.js' });
  var quyen = doc('02-trang-chu.js');
  vm.runInNewContext("var TC_QUYEN = {user:null,ma:{},trang_thai:'cho',luot:0};\n" +
    ['qvHieuLuc','qvCo','qvBaoChan','qvChan','qvLoi','qvGhi','tcCo','tcCuaQuyen'].map(function (ten) { return layHam(quyen, ten); }).join('\n'),
    that, { filename: '02-trang-chu.js:quyen-that' });
  vm.runInNewContext(MAN, that, { filename: '64-banh-si.js' });
  return { g: that, tai: tai, khung: khung, goi: goi, toast: toastDs, dieuHuong: dieuHuong, kho: kho };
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
function sheet(m) { var ds = m.tai.body.children; return ds.length > 1 ? ds[ds.length - 1] : null; }
function bam(el) { if (!el) throw new Error('khong co nut de bam'); el.dispatchEvent(dg.suKien('click', {}, el)); }
function q(el, chon) { return el.querySelectorAll(chon)[0]; }
function qa(el, chon) { return el.querySelectorAll(chon); }
function goiTen(m, t) { return m.goi.filter(function (x) { return x.duong === 'vagabond.banh_si.' + t; }); }

async function moDs(vai) {
  var m = dungMoi(vai || ['Sales User']);
  vm.runInNewContext('bsiTt = ""; bsiTim = ""; bsiMo = ""; if (typeof bsiKhach !== "undefined") { bsiKhach = ""; bsiNgay = ""; }', m.g);
  await m.g.scrDonSiWeb(); await tick();
  return m;
}
async function moCt(ten, vai) {
  var m = dungMoi(vai || ['Sales User']);
  vm.runInNewContext('bsiMo = "' + ten + '";', m.g);
  await m.g.scrDonSiWebCt(); await tick();
  return m;
}
async function moKh(vai, tab) {
  var m = dungMoi(vai || ['Sales User']);
  vm.runInNewContext('bsiKhTab = "' + (tab || 'dk') + '"; bsiDkTt = "Chờ duyệt"; bsiKhTim = ""; bsiKhMo = "";', m.g);
  await m.g.scrKhachSiWeb(); await tick();
  return m;
}
async function moGia() {
  var m = dungMoi(['Sales User']);
  vm.runInNewContext('bsiKhMo = "SI00012";', m.g);
  await m.g.scrGiaSi(); await tick();
  return m;
}

(async function () {
  console.log('v630 Bánh sỉ: hai màn app thật trên DOM giả');

  await ca('không có vai: Đơn sỉ web và Khách sỉ web không gọi máy chủ, câu nói ai được mở', async function () {
    var m = await moDs(['Bộ phận đặt hàng']);
    dung('khoá đơn', chu(m.khung).indexOf('Màn này mở cho Sales') >= 0);
    var k = await moKh(['VGB - Quản lý cửa hàng']);
    dung('khoá khách sỉ: quản lý cửa hàng không duyệt giá', chu(k.khung).indexOf('Màn này mở cho Sales và giám đốc') >= 0);
    bang('không gọi máy chủ', m.goi.length + k.goi.length, 0);
  });

  await ca('danh sách: thẻ tóm tắt đếm đơn chưa giao và số cái, nhóm theo ngày giao, chip lọc Chờ chuyển khoản', async function () {
    var m = await moDs();
    dung('tóm tắt', chu(q(m.khung, '[data-bsitom]')).indexOf('3 đơn · 150 cái') >= 0);
    dung('nhãn hôm nay', chu(m.khung).indexOf('HÔM NAY · THỨ NĂM 05/11') >= 0);
    bang('bốn thẻ', m.khung.querySelectorAll('[data-bsithe]').length, 4);
    dung('thẻ trả trước nói số chờ', chu(q(m.khung, '[data-bsithe="SO-2"]')).indexOf('Chờ 1.480.000đ') >= 0);
    dung('thẻ có phiếu nháp nhắc kế toán', chu(q(m.khung, '[data-bsithe="SO-3"]')).indexOf('1 phiếu chuyển khoản chờ kế toán ghi sổ') >= 0);
    bam(q(m.khung, '[data-bsiso="cho_tt"]')); await tick();
    bang('lọc', m.khung.querySelectorAll('[data-bsithe]').map(function (x) { return x.getAttribute('data-bsithe'); }), ['SO-2']);
  });

  /* Codex #531 vòng 3 (AGENTS 2b.3): ba hàng chip trạng thái, khách, khoảng ngày
     giao; lọc áp cả danh sách lẫn thẻ tóm tắt; "Mọi ngày" mở rộng lại. */
  function chipLoc(m, ho, k) {
    return m.khung.querySelectorAll('[data-dscc]').filter(function (x) { return x.getAttribute('data-dscc') === ho + '|' + k; })[0];
  }
  function theDs(m) { return m.khung.querySelectorAll('[data-bsithe]').map(function (x) { return x.getAttribute('data-bsithe'); }); }
  await ca('Codex #531 v3: hàng chip khách và khoảng ngày giao, bấm lọc thật áp cả danh sách lẫn thẻ tóm tắt; Mọi ngày mở rộng lại', async function () {
    var cu = DON['SO-2'].khach;
    DON['SO-2'].khach = 'Khách sạn Sông Sài Gòn';
    try {
      var m = await moDs();
      dung('có chip khách', chipLoc(m, 'khach', 'Khách sạn Sông Sài Gòn') && chipLoc(m, 'khach', 'Café Lá Me'));
      dung('có chip mở rộng Mọi ngày', chipLoc(m, 'ngay', '') && chu(chipLoc(m, 'ngay', '')).indexOf('Mọi ngày') >= 0);
      bam(chipLoc(m, 'ngay', 'ngay_mai')); await tick();
      bang('giao ngày mai', theDs(m), ['SO-2', 'SO-3']);
      dung('tóm tắt theo bộ lọc', chu(q(m.khung, '[data-bsitom]')).indexOf('2 đơn · 100 cái') >= 0);
      dung('ô Chờ giao đếm theo bộ lọc', chu(q(m.khung, '[data-bsiso="cho_giao"]')).indexOf('1 đơn') >= 0);
      bam(chipLoc(m, 'khach', 'Khách sạn Sông Sài Gòn')); await tick();
      bang('khách và ngày cùng áp', theDs(m), ['SO-2']);
      dung('tóm tắt khách', chu(q(m.khung, '[data-bsitom]')).indexOf('1 đơn · 50 cái') >= 0);
      bam(chipLoc(m, 'ngay', '')); await tick();
      bam(chipLoc(m, 'khach', '')); await tick();
      bang('Mọi ngày, Mọi khách mở rộng lại', theDs(m).length, 4);
      bam(chipLoc(m, 'ngay', 'da_qua')); await tick();
      bang('đã qua', theDs(m), ['SO-4']);
    } finally { DON['SO-2'].khach = cu; }
  });

  await ca('bếp: thấy món và số lượng theo ngày giao, không thấy tiền, không có nút giao', async function () {
    CO_TIEN = 0;
    try {
      var m = await moDs(['Manufacturing User']);
      dung('không chữ đ tiền', !/[0-9]đ/.test(chu(m.khung)));
      dung('có số cái', chu(q(m.khung, '[data-bsithe="SO-1"]')).indexOf('50 cái') >= 0);
      var c = await moCt('SO-1', ['Manufacturing User']);
      bang('không nút đáy', c.g.document.getElementById('bsiChinh'), null);
      dung('dòng món có số lượng', chu(q(c.khung, '[data-bsidong="BANU00001"]')).indexOf('30') >= 0);
      dung('dòng món không giá', chu(q(c.khung, '[data-bsidong="BANU00001"]')).indexOf('28.000') < 0);
    } finally { CO_TIEN = 1; }
  });

  await ca('công nợ chờ giao: nút đáy Giao hàng; thiếu kho thì nhắc, chọn kho thì gửi đúng kho, người nhận', async function () {
    var m = await moCt('SO-1');
    var nut = m.g.document.getElementById('bsiChinh');
    dung('nút giao', chu(nut).indexOf('Giao hàng và xuất hoá đơn') >= 0);
    dung('chi tiết nói cuối kỳ', chu(m.khung).indexOf('Công nợ, hạn 15 ngày') >= 0);
    bam(nut);
    var s = sheet(m);
    dung('sheet nói công nợ hạn 15', chu(s).indexOf('Công nợ, hạn trả 15 ngày') >= 0);
    bam(q(s, '[data-bsigiaook]')); await tick();
    dung('nhắc chọn kho', m.toast.join('|').indexOf('Chọn kho') >= 0);
    bang('chưa gọi', goiTen(m, 'giao_hang').length, 0);
    bam(q(s, '[data-bsichonkho]'));
    var ds = sheet(m);
    bam(q(ds, '.shi'));
    q(s, '#bsiNguoiNhan').value = 'chị Lan';
    bam(q(s, '[data-bsigiaook]')); await tick();
    bang('gọi giao', goiTen(m, 'giao_hang').map(function (x) { return x.ts; }), [{ name: 'SO-1', kho: 'Kho Sỉ - VGB', nguoi_nhan: 'chị Lan' }]);
  });

  await ca('v1287 mỗi món theo kho của nó: bấm giao ngay không phải chọn kho, thấy món ở kho nào và hoá đơn đứng tên ai; chọn hẳn một kho vẫn được', async function () {
    var o = DON['SO-1'], cu = Object.assign({}, o);
    o.kho_mon = [{ ten: 'Baker', so: 3 }, { ten: 'Pastry <b>', so: 1 }]; o.xhd = { ten_cty: 'CÔNG TY <GIẢ>', mst: '0312345678', le: 0 };
    try {
      var m = await moCt('SO-1');
      m.kho.vgb_bsi_kho = 'Kho TCV - VGB'; /* kho máy nhớ từ bản cũ không được dùng lại */
      bam(m.g.document.getElementById('bsiChinh'));
      var s = sheet(m);
      dung('món ở kho nào', chu(q(s, '#bsiKhoGiai')).indexOf('Baker 3 món, Pastry') >= 0 && chu(q(s, '#bsiKhoTen')) === 'Kho của từng món');
      dung('đứng tên', s.innerHTML.indexOf('CÔNG TY &lt;GIẢ&gt; · MST 0312345678') >= 0 && !q(s, '[data-bsixhd]'));
      bam(q(s, '[data-bsigiaook]')); await tick();
      bang('không gửi kho', goiTen(m, 'giao_hang')[0].ts, { name: 'SO-1', kho: '', nguoi_nhan: '' });
      m = await moCt('SO-1'); bam(m.g.document.getElementById('bsiChinh')); s = sheet(m);
      bam(q(s, '[data-bsichonkho]')); bam(qa(sheet(m), '.shi')[1]);
      dung('nói rõ mọi món một kho', q(s, '#bsiKhoGiai').textContent === 'Mọi món của đơn lấy ở kho này');
      bam(q(s, '[data-bsichonkho]')); bam(qa(sheet(m), '.shi')[0]);
      dung('quay lại từng món', q(s, '#bsiKhoGiai').textContent.indexOf('Baker 3 món') === 0);
      bam(q(s, '[data-bsichonkho]')); bam(qa(sheet(m), '.shi')[1]);
      bam(q(s, '[data-bsigiaook]')); await tick();
      bang('một kho', goiTen(m, 'giao_hang')[0].ts.kho, 'Kho Sỉ - VGB');
      o.xhd = { ten_cty: 'Bán cho người tiêu dùng', mst: '', le: 1 };
      m = await moCt('SO-1'); var mo = []; m.g.htkFormCongTy = function (k, c) { mo.push([k, c]); };
      m.g.coQuyenBsiSales = function () { return true; };
      bam(m.g.document.getElementById('bsiChinh')); s = sheet(m);
      dung('nhắc chưa khai', chu(s).indexOf('Chưa khai, hoá đơn sẽ ghi Bán cho người tiêu dùng') >= 0);
      bam(q(s, '[data-bsixhd]'));
      bang('khai ngay tại chỗ', mo, [['SI00012', { mac_dinh: 1 }]]);
    } finally { Object.keys(o).forEach(function (k) { if (!(k in cu)) delete o[k]; }); Object.assign(o, cu); }
  });

  await ca('v1287 Giá khách sỉ: tên quán và tên trên hoá đơn là hai dòng riêng; chọn công ty trong sổ hoặc điền sẵn theo hồ sơ', async function () {
    var m = await moCt('SO-1'), mo = [];
    m.g.htkFormCongTy = function (k, c) { mo.push([k, c]); };
    var x = { ten_cty: 'HỘ KINH DOANH GIẢ', mst: '079000000000', dia_chi: 'A', email: 'a@example.invalid', le: 0 };
    m.g.bsiSheetXhd({ name: 'SI1', xhd: x, cong_ty: [] });
    bang('điền sẵn, chưa có trong sổ', mo.pop(), ['SI1', Object.assign({ moi: 1 }, x, { mac_dinh: 1 })]);
    m.g.bsiSheetXhd({ name: 'SI1', xhd: { le: 1, ten_cty: 'Bán cho người tiêu dùng' }, cong_ty: [] });
    bang('chưa khai thì ô trống', mo.pop(), ['SI1', { mac_dinh: 1 }]);
    m.g.bsiSheetXhd({ name: 'SI1', xhd: x, cong_ty: [{ ten_cty: 'A', mst: '1', mac_dinh: 1 }, { ten_cty: 'B', mst: '2', mac_dinh: 0 }] });
    dung('ít lựa chọn thì không cần ô tìm', !q(sheet(m), 'input'));
    bam(qa(sheet(m), '.shi')[1]);
    bang('chọn công ty khác thì đặt mặc định', mo.pop(), ['SI1', { ten_cty: 'B', mst: '2', mac_dinh: 1 }]);
    var nhieu = []; for (var i = 1; i <= 8; i++) nhieu.push({ ten_cty: 'Công ty giả ' + i, mst: String(i), mac_dinh: 0 });
    m.g.bsiSheetXhd({ name: 'SI1', xhd: x, cong_ty: nhieu });
    dung('từ tám công ty trở lên có ô tìm nhanh, không có nút quét mã', !!q(sheet(m), 'input') && !q(sheet(m), '#shQuet'));
  });

  await ca('v1255 kho thiếu bánh vẫn giao được: báo món chờ, chi tiết đơn hiện món chờ; trừ đủ thì không hiện', async function () {
    var m = await moCt('SO-1');
    var goc = m.g.api;
    m.g.api = function (ten, ts) { return /giao_hang$/.test(ten) ? Promise.resolve({ ok: 1, nhac: 'Đã xuất hoá đơn HD-1. Kho chưa đủ: Bánh A 2 cái.' }) : goc(ten, ts); };
    bam(m.g.document.getElementById('bsiChinh'));
    var s = sheet(m);
    dung('sheet nói trước là thiếu vẫn xuất được', s.innerHTML.indexOf('Kho chưa đủ hàng vẫn xuất được') >= 0);
    bam(q(s, '[data-bsichonkho]')); bam(q(sheet(m), '.shi'));
    bam(q(s, '[data-bsigiaook]')); await tick();
    dung('báo món chờ', m.toast.join('|').indexOf('Bánh A 2 cái') >= 0);
    dung('sheet đóng', m.tai.body.children.indexOf(s) < 0);
    var r = { tong: 1000, vat: 0, trang_thai: 'da_giao', hoa_don: 'HD-1', cho_hang: ['Bánh <A> 2 cái'] };
    dung('chi tiết: món chờ', m.g.bsiKhoiTien(r).indexOf('Kho chưa đủ: Bánh &lt;A&gt; 2 cái') >= 0);
    r.cho_hang = ['Bánh 1 2 cái', 'Bánh 2 2 cái', 'Bánh 3 2 cái', 'Bánh 4 2 cái'];
    var dai = m.g.bsiKhoiTien(r);
    dung('nhiều món: đếm số, món đầu, bấm mới mở đủ', /<summary[^>]*>Kho chưa đủ 4 món: Bánh 1 2 cái và 3 món nữa<\/summary>/.test(dai) && /<\/summary>.*Bánh 4 2 cái.*<\/details>/.test(dai));
    r.cho_hang = [];
    dung('trừ đủ thì thôi', m.g.bsiKhoiTien(r).indexOf('Kho chưa đủ') < 0);
  });

  await ca('giao hỏng ở máy chủ: câu máy chủ hiện ra, sheet còn, nút bấm lại được', async function () {
    var m = await moCt('SO-1');
    LOI['vagabond.banh_si.giao_hang'] = 'Số lượng xuất vượt quá tồn kho: BANU00001 (tồn 10, xuất 30)';
    try {
      bam(m.g.document.getElementById('bsiChinh'));
      var s = sheet(m), ok = q(s, '[data-bsigiaook]');
      bam(q(s, '[data-bsichonkho]')); bam(q(sheet(m), '.shi'));
      bam(ok); await tick();
      dung('câu tồn', m.toast.join('|').indexOf('vượt quá tồn kho') >= 0);
      dung('sheet còn', m.tai.body.children.indexOf(s) >= 0);
      dung('bấm lại được', !ok.disabled);
      bang('đúng kho đã chọn', goiTen(m, 'giao_hang')[0].ts.kho, 'Kho Sỉ - VGB');
    } finally { delete LOI['vagabond.banh_si.giao_hang']; }
  });

  /* Codex #531 vòng 7 (AGENTS 2b.4): dòng món ở chi tiết đơn sỉ có ảnh món
     (Item image) qua anhMon thật; món chưa có ảnh giữ ô 🍰. */
  await ca('Codex #531 v7: chi tiết đơn sỉ, mỗi dòng món một ô ảnh; có ảnh thì ảnh danh mục, chưa có thì ô 🍰', async function () {
    DON['SO-1'].dong[0].anh = '/files/croissant.jpg';
    try {
      var m = await moCt('SO-1');
      var d1 = q(m.khung, '[data-bsidong="BANU00001"]'), d2 = q(m.khung, '[data-bsidong="BANU00002"]');
      bang('ảnh món có ảnh', q(d1, 'img').getAttribute('src'), '/files/croissant.jpg');
      dung('món chưa có ảnh giữ ô 🍰', !q(d2, 'img') && chu(q(d2, '.immp')) === '🍰');
    } finally { DON['SO-1'].dong[0].anh = ''; }
  });

  /* AGENTS 2b.4 "khách có logo thì hiện logo, không thì biểu tượng nhóm": logo
     qua anhMon thật, khách chưa có logo giữ ô 🏢. Đếm ảnh logo trên bốn chỗ. */
  function soLogo(el) { return el.querySelectorAll('img').filter(function (x) { return x.getAttribute('src') === LOGO; }).length; }
  function o13(el) { var o = q(el, '.immp'); return !q(el, 'img') && o && chu(o) === '🏢'; }
  await ca('Codex #531 v7: logo khách trên thẻ đơn sỉ, chi tiết đơn, danh sách khách sỉ, màn giá riêng và sheet gắn khách; chưa có logo thì ô 🏢', async function () {
    DON['SO-2'].logo = LOGO;
    try {
      var m = await moDs();
      bang('thẻ đơn có logo', soLogo(q(m.khung, '[data-bsithe="SO-2"]')), 1);
      dung('thẻ đơn chưa có logo giữ 🏢', o13(q(m.khung, '[data-bsithe="SO-1"]')));
      var c = await moCt('SO-2');
      bang('chi tiết đơn có logo', soLogo(q(c.khung, '[data-bsict]')), 1);
      var k = await moKh(['Sales User'], 'kh');
      bang('danh sách khách có logo', soLogo(q(k.khung, '[data-bsikh="SI00012"]')), 1);
      dung('khách chưa có logo giữ 🏢', o13(q(k.khung, '[data-bsikh="SI00013"]')));
      var g = await moGia();
      bang('màn giá riêng có logo', soLogo(q(g.khung, '[data-bsigiakh]')), 1);
      var d = await moKh();
      bam(q(d.khung, '[data-bsidk="dk1"]'));
      var s = sheet(d);
      bam(q(s, '[data-bsicach="co"]'));
      bam(q(s, '[data-bsichonkh]')); await tick();
      var t = sheet(d);
      bang('sheet gắn khách: khách có logo', soLogo(q(t, '[data-bsikhchon="SI00020"]')), 1);
      dung('sheet gắn khách: khách chưa có logo giữ 🏢', o13(q(t, '[data-bsikhchon="SI00021"]')));
      bam(q(t, '[data-bsikhchon="SI00020"]'));
      bang('khách đã chọn hiện logo', soLogo(q(s, '[data-bsichonkh]')), 1);
    } finally { delete DON['SO-2'].logo; }
  });

  await ca('trả trước chờ chuyển khoản: nút đáy mở QR mã đơn; kiểm tiền về chưa thấy thì nói chờ, thấy thì báo lập phiếu', async function () {
    var m = await moCt('SO-2');
    var nut = m.g.document.getElementById('bsiChinh');
    dung('nút chờ', chu(nut).indexOf('Chờ chuyển khoản 1.480.000đ') >= 0);
    bam(nut);
    var s = sheet(m);
    dung('QR', q(s, 'img').getAttribute('src').indexOf('data:image/svg') === 0);
    dung('nội dung mã đơn', chu(s).indexOf('BSI26110002') >= 0);
    TRA['vagabond.banh_si.kiem_tien_ve'] = { ok: 1, lap: 0 };
    bam(q(s, '[data-bsikiem]')); await tick();
    dung('chưa thấy', m.toast.join('|').indexOf('Chưa thấy tiền về') >= 0);
    TRA['vagabond.banh_si.kiem_tien_ve'] = { ok: 1, lap: 1 };
    bam(q(s, '[data-bsikiem]')); await tick();
    dung('đã thấy', m.toast.join('|').indexOf('máy lập phiếu thu chờ kế toán ghi sổ') >= 0);
    delete TRA['vagabond.banh_si.kiem_tien_ve'];
  });

  await ca('trả trước còn phiếu nháp: nút giao khoá; Sales không thấy ô ghi sổ, kế toán đính ảnh và ghi sổ đúng phiếu', async function () {
    var m = await moCt('SO-3');
    var nut = m.g.document.getElementById('bsiChinh');
    dung('khoá', nut.hasAttribute('disabled') && chu(nut).indexOf('Chờ kế toán') >= 0);
    bang('Sales không có ô ghi sổ', m.khung.querySelectorAll('[data-bsighiso]').length, 0);
    KE_TOAN = 1;
    try {
      var k = await moCt('SO-3', ['Accounts User']);
      var o = q(k.khung, '[data-bsighiso]');
      o.files = [{ name: 'giay-bao-co.png', noiDung: 'AAA' }];
      o.dispatchEvent(dg.suKien('change', {}, o));
      await tick(); await tick();
      bang('ghi sổ', goiTen(k, 'ghi_so_phieu').map(function (x) { return [x.ts.name, x.ts.phieu, JSON.parse(x.ts.anh)[0].ten]; }), [['SO-3', 'PE-B', 'giay-bao-co.png']]);
    } finally { KE_TOAN = 0; }
  });

  await ca('huỷ: chỉ đơn chưa giao, chưa có tiền; lý do ngắn bị nhắc, đủ thì gửi; đơn có phiếu hay đã giao không có nút huỷ', async function () {
    var m = await moCt('SO-1');
    bam(q(m.khung, '[data-bsihuy]'));
    var s = sheet(m);
    q(s, '#bsiLyDo').value = 'abc';
    bam(q(s, '[data-bsihuyok]')); await tick();
    bang('ngắn không gửi', goiTen(m, 'huy_don').length, 0);
    q(s, '#bsiLyDo').value = 'Khách báo đổi ngày giao';
    bam(q(s, '[data-bsihuyok]')); await tick();
    bang('gửi', goiTen(m, 'huy_don').map(function (x) { return x.ts; }), [{ name: 'SO-1', ly_do: 'Khách báo đổi ngày giao' }]);
    var a = await moCt('SO-3');
    bang('có phiếu không huỷ', a.khung.querySelectorAll('[data-bsihuy]').length, 0);
    var b = await moCt('SO-4');
    bang('đã giao không huỷ', b.khung.querySelectorAll('[data-bsihuy]').length, 0);
    dung('đã giao hiện hoá đơn và hạn', chu(b.khung).indexOf('HDB-26-11-00009') >= 0 && chu(b.khung).indexOf('hạn trả 20/11') >= 0);
  });

  await ca('duyệt đăng ký, tạo khách mới: tên điền sẵn, bật trả cuối kỳ, gửi đúng gói rồi mở màn giá riêng của khách vừa tạo', async function () {
    var m = await moKh();
    dung('chip đếm chờ', chu(q(m.khung, '[data-dscc="tab|dk"]')).indexOf('Đăng ký chờ duyệt 1') >= 0);
    bam(q(m.khung, '[data-bsidk="dk1"]'));
    var s = sheet(m);
    bang('tên điền sẵn', q(s, '#bsiTenMoi').value, 'Café Lá Me');
    bam(q(s, '[data-bsict="ky"]'));
    TRA['vagabond.banh_si.duyet'] = { ok: 1, khach: 'SI00030' };
    bam(q(s, '[data-bsiduyetok]')); await tick(); await tick();
    bang('gói duyệt', goiTen(m, 'duyet').map(function (x) { return x.ts; }), [{ name: 'dk1', dat_web: 1, cuoi_ky: 1, ten_khach: 'Café Lá Me' }]);
    bang('mở bảng giá khách mới', goiTen(m, 'bang_gia').map(function (x) { return x.ts.khach; }), ['SI00030']);
    delete TRA['vagabond.banh_si.duyet'];
  });

  await ca('duyệt gắn khách có sẵn: chưa chọn thì nhắc; tìm và chọn thì gửi mã khách, không gửi tên mới', async function () {
    var m = await moKh();
    bam(q(m.khung, '[data-bsidk="dk1"]'));
    var s = sheet(m);
    bam(q(s, '[data-bsicach="co"]'));
    bam(q(s, '[data-bsiduyetok]')); await tick();
    dung('nhắc chọn', m.toast.join('|').indexOf('Chọn khách có sẵn') >= 0);
    bam(q(s, '[data-bsichonkh]')); await tick();
    var t = sheet(m);
    bam(q(t, '[data-bsikhchon="SI00020"]'));
    TRA['vagabond.banh_si.duyet'] = { ok: 1, khach: 'SI00020' };
    bam(q(s, '[data-bsiduyetok]')); await tick(); await tick();
    bang('gói', goiTen(m, 'duyet').map(function (x) { return x.ts; }), [{ name: 'dk1', dat_web: 1, cuoi_ky: 0, khach: 'SI00020' }]);
    delete TRA['vagabond.banh_si.duyet'];
  });

  await ca('từ chối cần lý do; khách đang đặt hiện cuối kỳ và nhắc khách chưa có giá riêng', async function () {
    var m = await moKh();
    bam(q(m.khung, '[data-bsidk="dk1"]'));
    bam(q(sheet(m), '[data-bsituchoi]'));
    var s = sheet(m);
    q(s, '#bsiLyDoTc').value = 'ngoài khu vực giao';
    bam(q(s, '[data-bsitcok]')); await tick();
    bang('gửi từ chối', goiTen(m, 'tu_choi').map(function (x) { return x.ts; }), [{ name: 'dk1', ly_do: 'ngoài khu vực giao' }]);
    var k = await moKh(null, 'kh');
    dung('cuối kỳ', chu(q(k.khung, '[data-bsikh="SI00012"]')).indexOf('Cuối kỳ 15 ngày') >= 0);
    dung('thẻ khách nói bảng giá', chu(q(k.khung, '[data-bsikh="SI00013"]')).indexOf('Bảng giá: Sỉ chung') >= 0);
    dung('thẻ khách đếm giá hợp đồng', chu(q(k.khung, '[data-bsikh="SI00012"]')).indexOf('2 món giá hợp đồng') >= 0);
  });

  await ca('giá riêng: chạm gợi ý thì điền sẵn giá đã trả và nguồn hoá đơn, lưu gửi số không dấu chấm', async function () {
    var m = await moGia();
    bam(q(m.khung, '[data-bsigoiy="BANU00002"]'));
    var s = sheet(m);
    bang('giá gợi ý', q(s, '#bsiGia').value, '31000');
    dung('nguồn gợi ý', chu(s).indexOf('mã sỉ BAWS00011') >= 0 && chu(s).indexOf('HD-5') >= 0);
    q(s, '#bsiGia').value = '30.500';
    bam(q(s, '[data-bsigiaok]')); await tick();
    bang('lưu', goiTen(m, 'luu_gia').map(function (x) { return x.ts; }), [{ khach: 'SI00012', ma: 'BANU00002', gia: '30500' }]);
  });

  await ca('giá hợp đồng: bỏ giá hợp đồng hỏi xác nhận trước khi gửi; thêm món tìm rồi khai giá', async function () {
    var m = await moGia();
    bam(q(m.khung, '[data-bsigiamon="BANU00001"]'));
    var s = sheet(m);
    bam(q(s, '[data-bsibo]')); await tick();
    var xn = sheet(m);
    dung('hỏi xác nhận', chu(xn).indexOf('Bỏ giá hợp đồng') >= 0);
    bang('chưa gửi khi chưa xác nhận', goiTen(m, 'bo_gia').length, 0);
    bam(q(xn, '[data-y]')); await tick(); await tick();
    bang('gửi thôi bán', goiTen(m, 'bo_gia').map(function (x) { return x.ts; }), [{ khach: 'SI00012', ma: 'BANU00001' }]);
    var g = await moGia();
    bam(g.g.document.getElementById('bsiThemMon')); await tick();
    bam(q(sheet(g), '[data-bsimon="BANU00007"]'));
    var p = sheet(g);
    q(p, '#bsiGia').value = '18000';
    bam(q(p, '[data-bsigiaok]')); await tick();
    bang('thêm món', goiTen(g, 'luu_gia').map(function (x) { return x.ts; }), [{ khach: 'SI00012', ma: 'BANU00007', gia: '18000' }]);
  });

  await ca('bật trả cuối kỳ hỏi xác nhận rồi mới gửi; tắt đặt sỉ web gửi ngay', async function () {
    var m = await moGia();
    bam(q(m.khung, '[data-bsict="ky"]')); await tick();
    bang('chưa gửi', goiTen(m, 'luu_khach').length, 0);
    bam(q(sheet(m), '[data-y]')); await tick(); await tick();
    bang('gửi bật', goiTen(m, 'luu_khach').map(function (x) { return x.ts; }), [{ khach: 'SI00012', cuoi_ky: 1 }]);
    var w = await moGia();
    bam(q(w.khung, '[data-bsict="web"]')); await tick();
    bang('tắt web', goiTen(w, 'luu_khach').map(function (x) { return x.ts; }), [{ khach: 'SI00012', dat_web: 0 }]);
  });

  await ca('v890 giá khách sỉ: chip nguồn từng món, mức số lượng, giá hợp đồng chờ duyệt, chip bảng của quán gọi gan_bac', async function () {
    var m = await moGia();
    dung('chip Hợp đồng', chu(q(m.khung, '[data-bsigiamon="BANU00001"]')).indexOf('Hợp đồng') >= 0);
    var d3 = chu(q(m.khung, '[data-bsigiamon="BANU00003"]'));
    dung('chip bảng quán mới và mức', d3.indexOf('Sỉ chung') >= 0 && d3.indexOf('từ 50 cái') >= 0);
    dung('giá hợp đồng chờ', chu(m.khung).indexOf('Chờ Kế toán duyệt') >= 0);
    var chon = m.khung.querySelectorAll('[data-bsibac]').filter(function (x) { return /\bon\b/.test(x.className); });
    bang('chip đang chọn là bảng quán mới', chon.map(function (x) { return x.getAttribute('data-bsibac'); }), ['']);
    bam(q(m.khung, '[data-bsibac=""]')); await tick();
    function ganBac() { return m.goi.filter(function (x) { return x.duong === 'vagabond.gia_si.gan_bac'; }); }
    bang('bấm bảng đang chọn không gọi', ganBac().length, 0);
    bam(q(m.khung, '[data-bsibac="Sỉ thường"]')); await tick();
    bang('gán bảng', ganBac().map(function (x) { return x.ts; }), [{ khach: 'SI00012', bang: 'Sỉ thường' }]);
  });

  await ca('v890 giá hợp đồng: món đang trả giá bảng mở sheet trống, báo mức sàn; số hợp đồng và ngày chỉ gửi khi có', async function () {
    var m = await moGia();
    bam(q(m.khung, '[data-bsigiamon="BANU00003"]'));
    var s = sheet(m);
    bang('ô giá trống', q(s, '#bsiGia').value, '');
    dung('không có nút bỏ giá hợp đồng', !q(s, '[data-bsibo]'));
    q(s, '#bsiGia').value = '30000';
    q(s, '#bsiSoHd').value = 'HĐ 01/2026';
    q(s, '#bsiDen').value = '2027-06-30';
    bam(q(s, '[data-bsigiaok]')); await tick();
    bang('gửi đủ khoá', goiTen(m, 'luu_gia').map(function (x) { return x.ts; }), [{ khach: 'SI00012', ma: 'BANU00003', gia: '30000', so_hd: 'HĐ 01/2026', den_ngay: '2027-06-30' }]);
    var g = await moGia();
    bam(q(g.khung, '[data-bsigoiy="BANU00002"]'));
    dung('báo mức sàn', chu(sheet(g)).indexOf('29.000') >= 0 || chu(sheet(g)).indexOf('29,000') >= 0);
  });

  function goiGs(m, t) { return m.goi.filter(function (x) { return x.duong === 'vagabond.gia_si.' + t; }); }
  await ca('v890 Bảng giá sỉ, giám đốc: chip từng bảng, ba ô giá; gõ giá thì nút Lưu đếm; xoá giá là bỏ món khỏi bảng', async function () {
    GS_SUA = 1;
    var m = dungMoi(['Giám đốc']);
    vm.runInNewContext('GS.ten = ""; GS.sua = {}; GS.chip = "tat_ca"; GS.tim = "";', m.g);
    await m.g.scrBangGiaSi(''); await tick();
    dung('chip hai bảng', !!q(m.khung, '[data-gsbang="Sỉ chung"]') && !!q(m.khung, '[data-gsbang="Sỉ lớn"]'));
    dung('ba cột mức', chu(m.khung).indexOf('Dưới 50') >= 0 && chu(m.khung).indexOf('Từ 200') >= 0);
    var luu = q(m.khung, '[data-gsluu]');
    function khoa(el) { return !!el.disabled || el.getAttribute('disabled') != null; }
    dung('chưa đổi thì nút khoá', khoa(luu));
    var o = q(m.khung, '[data-gsgia="BANU00002|g1"]');
    o.value = '32.000'; o.dispatchEvent(dg.suKien('input', {}, o));
    var o2 = q(m.khung, '[data-gsgia="BANU00001|g1"]');
    o2.value = ''; o2.dispatchEvent(dg.suKien('input', {}, o2));
    dung('nút đếm 2', chu(luu).indexOf('Lưu 2 giá đã đổi') >= 0 && !luu.disabled);
    bam(luu); await tick();
    var g = goiGs(m, 'luu_bang');
    bang('lưu một lần', g.length, 1);
    bang('gói lưu', JSON.parse(g[0].ts.thay_doi), [{ ma: 'BANU00001', ten: 'Croissant bơ', bo: 1 }, { ma: 'BANU00002', ten: 'Pain au chocolat', g1: 32000, g2: null, g3: null }]);
    bang('gửi mốc sửa để chặn ghi đè', g[0].ts.modified, '2026-12-17 08:00:00');
  });

  await ca('v890 Bảng giá sỉ, Sales: chỉ xem, ô giá khoá, không có nút lưu, câu nói ai sửa', async function () {
    GS_SUA = 0;
    try {
      var m = dungMoi(['Sales User']);
      vm.runInNewContext('GS.ten = ""; GS.sua = {}; GS.chip = "tat_ca"; GS.tim = "";', m.g);
      await m.g.scrBangGiaSi('Sỉ lớn'); await tick();
      var oK = q(m.khung, '[data-gsgia="BANU00001|g1"]'); dung('ô khoá', !!oK.disabled || oK.getAttribute('disabled') != null);
      dung('không nút lưu', !q(m.khung, '[data-gsluu]') && !q(m.khung, '[data-gsmoi]'));
      dung('câu chỉ giám đốc sửa', chu(m.khung).indexOf('chỉ giám đốc sửa được') >= 0);
      var k = dungMoi(['Bộ phận đặt hàng']);
      await k.g.scrBangGiaSi(''); await tick();
      bang('không vai không gọi máy chủ', k.goi.length, 0);
    } finally { GS_SUA = 1; }
  });

  await ca('v890 Giá hợp đồng sỉ: Kế toán thấy chênh dưới mức sàn, Duyệt hỏi lại rồi gửi; Trả lại cần lý do; Sales chỉ xem', async function () {
    GS_DUYET = 1;
    var m = dungMoi(['Accounts User']);
    vm.runInNewContext('GHD.tt = "Chờ Kế toán duyệt"; GHD.khach = ""; GHD.ky = "";', m.g);
    await m.g.scrGiaHdCho(); await tick();
    dung('chênh mức sàn', chu(m.khung).indexOf('thấp hơn 2.000') >= 0 || chu(m.khung).indexOf('thấp hơn 2,000') >= 0);
    bam(q(m.khung, '[data-ghdok="GHD-1"]')); await tick();
    bang('chưa gửi khi chưa xác nhận', goiGs(m, 'duyet_hd').length, 0);
    bam(q(sheet(m), '[data-y]')); await tick(); await tick();
    bang('duyệt', goiGs(m, 'duyet_hd').map(function (x) { return x.ts; }), [{ name: 'GHD-1' }]);
    var t = dungMoi(['Accounts User']);
    await t.g.scrGiaHdCho(); await tick();
    bam(q(t.khung, '[data-ghdtra="GHD-1"]')); await tick();
    var p = sheet(t);
    q(p, 'input,textarea').value = 'giá thấp quá';
    bam(q(p, '[data-y]')); await tick(); await tick();
    bang('trả lại', goiGs(t, 'tra_lai_hd').map(function (x) { return x.ts; }), [{ name: 'GHD-1', ly_do: 'giá thấp quá' }]);
    GS_DUYET = 0;
    try {
      var s = dungMoi(['Sales User']);
      await s.g.scrGiaHdCho(); await tick();
      dung('Sales không có nút duyệt', !q(s.khung, '[data-ghdok]') && chu(s.khung).indexOf('chỉ Kế toán duyệt') >= 0);
    } finally { GS_DUYET = 1; }
  });

  await ca('v1257 Giá hợp đồng sỉ: Kế toán thấy đề xuất và giá vốn, Trả lại điền sẵn lý do sửa được; tải hỏng vẫn duyệt được; Sales không gọi, không thấy; trả lời muộn không vẽ vào màn mới', async function () {
    GS_DUYET = 1;
    function mo(vai) { var x = dungMoi([vai]); vm.runInNewContext('GHD.tt = "Chờ Kế toán duyệt"; GHD.khach = ""; GHD.ky = ""; GHD.tim = "";', x.g); return x; }
    var m = mo('Accounts User');
    await m.g.scrGiaHdCho(); await tick(); await tick();
    var o = q(m.khung, '[data-ghddg="GHD-1"]');
    dung('có đề xuất', chu(o).indexOf('Cần xem') >= 0 && chu(o).indexOf('Giá vốn') >= 0 && chu(o).indexOf('40,5%') >= 0);
    dung('phần dài thu gọn, nằm dưới nút Duyệt (điều 17)', chu(o).indexOf('Từ 31.500') < 0 && q(m.khung, '[data-ghdct="GHD-1"]').innerHTML.indexOf('<details') === 0 &&
      chu(q(m.khung, '[data-ghdct="GHD-1"]')).indexOf('Từ 31.500') >= 0 && m.khung.innerHTML.indexOf('data-ghdct') > m.khung.innerHTML.indexOf('data-ghdok'));
    bam(q(m.khung, '[data-ghdtra="GHD-1"]')); await tick();
    dung('lý do điền sẵn', q(sheet(m), 'textarea').innerHTML.indexOf('thương lượng lại từ 31.500') >= 0);
    LOI['vagabond.gia_si.danh_gia_cho'] = 'Máy chủ bận';
    try {
      var l = mo('Accounts User');
      await l.g.scrGiaHdCho(); await tick(); await tick();
      dung('nói rõ chưa so được, nút Duyệt còn', chu(q(l.khung, '[data-ghddg="GHD-1"]')).indexOf('Chưa so được giá vốn') >= 0 && !!q(l.khung, '[data-ghdok="GHD-1"]'));
    } finally { delete LOI['vagabond.gia_si.danh_gia_cho']; }
    DG_CHO = [];
    try {
      var c = mo('Accounts User');
      await c.g.scrGiaHdCho(); await tick();
      dung('đang so, đã duyệt được', chu(q(c.khung, '[data-ghddg="GHD-1"]')).indexOf('Đang so') >= 0 && !!q(c.khung, '[data-ghdok="GHD-1"]'));
      await c.g.scrGiaHdCho(); await tick();
      DG_CHO[0](DG_KQ); await tick(); await tick();
      dung('lời đáp của lượt cũ không vẽ vào thẻ của lượt mới', chu(q(c.khung, '[data-ghddg="GHD-1"]')).indexOf('Đang so') >= 0);
      DG_CHO[1](DG_KQ); await tick(); await tick();
      dung('lời đáp của lượt mới vẽ', chu(q(c.khung, '[data-ghddg="GHD-1"]')).indexOf('Cần xem') >= 0);
    } finally { DG_CHO = null; }
    GS_DUYET = 0;
    try {
      var s = mo('Sales User');
      await s.g.scrGiaHdCho(); await tick(); await tick();
      bang('Sales không gọi giá vốn', goiGs(s, 'danh_gia_cho').length, 0);
      dung('Sales không thấy khối', !q(s.khung, '[data-ghddg]'));
      var g = mo('Giám đốc');
      await g.g.scrGiaHdCho(); await tick(); await tick();
      dung('giám đốc xem được đề xuất, không có nút duyệt', !!q(g.khung, '[data-ghddg]') && !q(g.khung, '[data-ghdok]'));
    } finally { GS_DUYET = 1; }
  });

  await ca('v890 ô tìm (Codex PR 851): Giá hợp đồng sỉ tìm theo món, quán, số hợp đồng gửi máy chủ và giữ từ khoá khi tải lại; Giá khách sỉ lọc món tại chỗ', async function () {
    var m = dungMoi(['Accounts User']);
    vm.runInNewContext('GHD.tt = "Chờ Kế toán duyệt"; GHD.khach = ""; GHD.ky = ""; GHD.tim = "";', m.g);
    await m.g.scrGiaHdCho(); await tick();
    var o = m.g.document.getElementById('ghdDsTim');
    dung('có ô tìm', !!o);
    o.value = 'HĐ 01'; o.dispatchEvent(dg.suKien('change', {}, o));
    await tick(); await tick();
    var goi = goiGs(m, 'ds_hd');
    bang('gửi từ khoá lên máy chủ', goi[goi.length - 1].ts.tim, 'HĐ 01');
    var o2 = m.g.document.getElementById('ghdDsTim');
    bang('tải lại vẫn giữ từ khoá', o2 && o2.value, 'HĐ 01');
    bam(q(m.khung, '[data-ghdok="GHD-1"]')); await tick();
    bam(q(sheet(m), '[data-y]')); await tick(); await tick(); await tick();
    goi = goiGs(m, 'ds_hd');
    bang('duyệt xong tải lại vẫn tìm', goi[goi.length - 1].ts.tim, 'HĐ 01');
    vm.runInNewContext('GHD.tim = "";', m.g);
    var g = await moGia();
    var t = g.g.document.getElementById('bsiGiaTim');
    dung('Giá khách sỉ có ô tìm món', !!t);
    t.value = 'suisse'; t.dispatchEvent(dg.suKien('input', {}, t));
    dung('ẩn món không khớp', q(g.khung, '[data-bsigiamon="BANU00001"]').hasAttribute('hidden'));
    dung('giữ món khớp', !q(g.khung, '[data-bsigiamon="BANU00003"]').hasAttribute('hidden'));
    t.value = 'khong co mon nay'; t.dispatchEvent(dg.suKien('input', {}, t));
    dung('báo không khớp', chu(g.khung).indexOf('Không có món nào khớp ô tìm') >= 0);
  });

  await ca('v899 Ngừng bán tách khỏi Bỏ giá hợp đồng: nút Ngừng bán hỏi lại rồi gọi ngung_ban; mục Món đã ngừng bán có Bán lại hỏi lại rồi gọi ban_lai', async function () {
    var m = await moGia();
    bam(q(m.khung, '[data-bsigiamon="BANU00003"]'));
    var s = sheet(m);
    dung('món giá bảng vẫn có Ngừng bán', !!q(s, '[data-bsingung]'));
    dung('món giá bảng không có Bỏ giá hợp đồng', !q(s, '[data-bsibo]'));
    bam(q(s, '[data-bsingung]')); await tick();
    var xn = sheet(m);
    dung('hỏi lại nói hậu quả', chu(xn).indexOf('Ngừng bán') >= 0);
    bang('chưa gửi khi chưa xác nhận', goiTen(m, 'ngung_ban').length, 0);
    bam(q(xn, '[data-y]')); await tick(); await tick();
    bang('gửi ngừng bán', goiTen(m, 'ngung_ban').map(function (x) { return [x.ts.khach, x.ts.ma]; }), [['SI00012', 'BANU00003']]);
    bang('không gọi bỏ giá', goiTen(m, 'bo_gia').length, 0);
    var g = await moGia();
    var dong = q(g.khung, '[data-bsingungmon="BANU00009"]');
    dung('mục Món đã ngừng bán có dòng', !!dong && chu(g.khung).indexOf('Món đã ngừng bán') >= 0);
    dung('dòng có tên món và lý do', chu(dong).indexOf('Bánh mì đen') >= 0 && chu(dong).indexOf('Quán đổi nhà cung cấp') >= 0);
    dung('món ngừng không nằm trong danh sách giá', !q(g.khung, '[data-bsigiamon="BANU00009"]'));
    bam(q(dong, '[data-bsibanlai]')); await tick();
    bang('chưa gửi bán lại', goiTen(g, 'ban_lai').length, 0);
    bam(q(sheet(g), '[data-y]')); await tick(); await tick();
    bang('gửi bán lại', goiTen(g, 'ban_lai').map(function (x) { return x.ts; }), [{ khach: 'SI00012', ma: 'BANU00009' }]);
  });

  await ca('v899 ô tìm (Codex PR 863): thẻ Món đã ngừng bán và thẻ Gợi ý có ô tìm riêng, lọc theo tên hoặc mã, không khớp thì báo', async function () {
    var g = await moGia();
    var d = g.g.document;
    function go(o, v) { o.value = v; o.dispatchEvent(dg.suKien('input', {}, o)); }
    var tn = d.getElementById('bsiNgungTim');
    dung('thẻ Món đã ngừng bán có ô tìm', !!tn);
    go(tn, 'banh mi den');
    dung('giữ món khớp không dấu', !q(g.khung, '[data-bsingungmon="BANU00009"]').hasAttribute('hidden'));
    go(tn, 'BANU00009');
    dung('khớp theo mã', !q(g.khung, '[data-bsingungmon="BANU00009"]').hasAttribute('hidden'));
    go(tn, 'croissant');
    dung('ẩn món không khớp', q(g.khung, '[data-bsingungmon="BANU00009"]').hasAttribute('hidden'));
    dung('báo không khớp', !d.getElementById('bsiNgungRong').hasAttribute('hidden'));
    dung('ô tìm giá đang trả không bị ảnh hưởng', !q(g.khung, '[data-bsigiamon="BANU00001"]').hasAttribute('hidden'));
    var ty = d.getElementById('bsiGoiYTim');
    dung('thẻ Gợi ý có ô tìm', !!ty);
    go(ty, 'xyz');
    dung('gợi ý ẩn khi không khớp', q(g.khung, '[data-bsigoiy="BANU00002"]').hasAttribute('hidden'));
    go(ty, 'pain au');
    dung('gợi ý hiện khi khớp', !q(g.khung, '[data-bsigoiy="BANU00002"]').hasAttribute('hidden'));
  });

  await ca('v1102 chi tiết đơn sỉ: thẻ Giao tới quán, đổi địa chỉ từ sổ của quán, phân công đúng vận đơn; dời ngày mà đã gọi xe thì hiện câu nhắc', async function () {
    var o = DON['SO-1'];
    o.giao = { dia_chi: '', nguoi_nhan: '', sdt_nhan: '' }; o.van_don = {};
    try {
      var m = await moCt('SO-1');
      var the = function () { return q(m.khung, '[data-bsithegiao]'); };
      dung('thiếu địa chỉ', chu(the()).indexOf('Quán chưa có địa chỉ giao') >= 0 && chu(q(m.khung, '[data-bsidiachi]')) === 'Thêm địa chỉ');
      dung('chưa có vận đơn thì chưa phân công', !q(m.khung, '[data-bsiphancong]'));
      o.giao = { dia_chi: '12 Đường Thử', nguoi_nhan: 'Quầy bar', sdt_nhan: '0900000111' }; o.van_don = { name: 'VD-1', trang_thai: 'Chờ giao', nguoi_giao: '' };
      m = await moCt('SO-1');
      dung('đủ địa chỉ, người nhận', chu(the()).indexOf('12 Đường Thử') >= 0 && chu(the()).indexOf('Quầy bar · 0900000111') >= 0);
      var so = null, gan = null;
      m.g.htkCss = function () {}; m.g.htkSoDiaChi = function (kh, p, xong) { so = kh; p.ma_dia_chi = 'DC-9'; xong(); };
      m.g.vdChonShipper = function (ten, v) { gan = [ten, v && v.shipper]; };
      bam(q(m.khung, '[data-bsidiachi]')); await tick();
      bang('mở sổ đúng quán', so, 'SI00012');
      bang('lưu nơi giao cho đúng đơn', m.goi.filter(function (x) { return /si_van_don/.test(x.duong); }), [{ duong: 'vagabond.si_van_don.dat_dia_chi', ts: { name: 'SO-1', ma_dia_chi: 'DC-9' } }]);
      TRA['vagabond.van_don.danh_sach'] = [{ name: 'VD-0', shipper: 'x' }, { name: 'VD-1', shipper: 'a@vi-du.test' }];
      bam(q(m.khung, '[data-bsiphancong]')); await tick();
      bang('phân công đúng vận đơn, kèm ai đang giữ', gan, ['VD-1', 'a@vi-du.test']);
      TRA['vagabond.banh_si.xep_lich'] = { ok: 1, nhac: 'Đã gọi xe Ahamove cho đơn này' };
      await m.g.bsiGoi('vagabond.banh_si.xep_lich', {}, 'Đã lưu ngày giao'); await tick();
      dung('hiện câu nhắc thay câu xong', m.toast.join('|').indexOf('Đã gọi xe Ahamove') >= 0 && m.toast.join('|').indexOf('Đã lưu ngày giao') < 0);
      var g = await moCt('SO-1', ['Stock User']);
      dung('kho xem được nơi giao, không có nút đổi, nút phân công', !!q(g.khung, '[data-bsithegiao]') && !q(g.khung, '[data-bsidiachi]') && !q(g.khung, '[data-bsiphancong]'));
      o.van_don = { name: 'VD-1', trang_thai: 'Đã giao', nguoi_giao: 'Người Giao' };
      m = await moCt('SO-1');
      dung('giao rồi: hết nút đổi', !q(m.khung, '[data-bsidiachi]') && chu(m.khung).indexOf('Người Giao') >= 0);
    } finally { delete o.giao; delete o.van_don; delete TRA['vagabond.van_don.danh_sach']; delete TRA['vagabond.banh_si.xep_lich']; }
  });

  await ca('v1255 phí giao trong đơn sỉ: ba tình trạng, đơn trước luật không hiện gì; chưa có phí thì máy tra sẵn, lưu đúng số, nhắc trước khi xuất hoá đơn', async function () {
    var o = DON['SO-1'], cu = Object.assign({}, o);
    try {
      var m = await moCt('SO-1');
      dung('đơn trước luật: không dòng phí, không nút', !q(m.khung, '[data-bsiphitt]') && !q(m.khung, '[data-bsiphi]'));
      Object.assign(o, { phi_tt: 'co_phi', phi_giao: 45000, tien_hang: o.tong - 45000, xep_duoc: 1 });
      m = await moCt('SO-1');
      bang('có phí', [chu(q(m.khung, '[data-bsiphitt]')), chu(q(m.khung, '[data-bsiphi]'))], ['45.000đ', 'Đổi phí giao']);
      Object.assign(o, { phi_tt: 'mien_phi', phi_giao: 0, tien_hang: o.tong });
      m = await moCt('SO-1');
      bang('miễn phí', chu(q(m.khung, '[data-bsiphitt]')), 'Miễn phí');
      o.phi_tt = 'chua_ro';
      TRA['vagabond.si_phi_giao.goi_y'] = { trang_thai: 'chinh_xac', phi: 52000, nguong: 3000000 };
      TRA['vagabond.si_phi_giao.dat_phi'] = { ok: 1, nhac: '' };
      m = await moCt('SO-1');
      bam(q(m.khung, '[data-bsiphi]')); await tick(); await tick();
      var s = sheet(m);
      dung('máy tra và điền sẵn', String(q(s, '#bsiPhi').value).replace(/\D/g, '') === '52000' && chu(s).indexOf('52.000đ theo quãng đường') >= 0);
      bam(q(s, '[data-bsiphiok]')); await tick(); await tick();
      bang('lưu', m.goi.filter(function (x) { return /dat_phi/.test(x.duong); }).map(function (x) { return x.ts; }), [{ name: 'SO-1', phi: '52000' }]);
      m = await moCt('SO-1');
      m.g.bsiSheetGiao(o);
      dung('nhắc trước khi xuất hoá đơn', !!q(sheet(m), '[data-bsinhacphi]'));
      bam(q(sheet(m), '[data-bsiphi]')); await tick(); await tick();
      dung('điền phí ngay tại chỗ', !!q(sheet(m), '#bsiPhi') && !q(sheet(m), '[data-bsigiaook]'));
      bang('chưa xuất hoá đơn', m.goi.filter(function (x) { return /giao_hang/.test(x.duong); }).length, 0);
      o.xep_duoc = 0; m = await moCt('SO-1');
      dung('không phải Sales: thấy phí, không có nút', !!q(m.khung, '[data-bsiphitt]') && !q(m.khung, '[data-bsiphi]'));
    } finally { Object.keys(o).forEach(function (k) { if (!(k in cu)) delete o[k]; }); Object.assign(o, cu); delete TRA['vagabond.si_phi_giao.goi_y']; delete TRA['vagabond.si_phi_giao.dat_phi']; }
  });

  await ca('cửa quyền thật: bỏ BGSI chặn trước API, thêm BGSI chỉ mở đọc', async function () {
    var m = dungMoi([]), cu = GS_SUA;
    m.g.S.user = 'thu-quyen@example.invalid';
    m.g.TC_QUYEN = { user: m.g.S.user, ma: {}, trang_thai: 'xong', hieu_luc: 1, luot: 0 };
    await m.g.scrBangGiaSi('');
    dung('cửa thật chặn trước khi gọi máy chủ', m.goi.length === 0);
    dung('có lối về trang chủ', !!q(m.khung, '[data-qvhome]'));
    m.g.TC_QUYEN.ma.BGSI = true;
    try {
      GS_SUA = 0;
      await m.g.scrBangGiaSi('');
      dung('đọc bảng qua cửa thật', m.goi.some(function (r) { return r.duong === 'vagabond.gia_si.ds_bang'; }));
      dung('không mở tạo bảng', !q(m.khung, '[data-gsmoi]'));
    } finally { GS_SUA = cu; }
  });

  console.log('v630 Bánh sỉ app: ' + ket.dat + ' ca dat, ' + ket.hong + ' ca hong');
  if (ket.hong) process.exit(1);
})();
