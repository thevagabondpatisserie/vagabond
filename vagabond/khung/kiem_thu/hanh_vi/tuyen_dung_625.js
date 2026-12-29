/* Ca kiểm HÀNH VI v625: AI trên màn Tuyển dụng (anh Việt 31/10/2026, mẫu 4).
 *
 * Avatar từ CV, vòng điểm AI, dòng tóm tắt, bảng Hồ sơ AI (thanh tiêu chí, câu
 * nên hỏi, Chấm lại), xếp theo điểm, câu trả lời form trên thẻ, tải CV cho hồ sơ
 * thêm tay, và Tuyển gấp, Ảnh trên web ở màn sửa vị trí.
 *
 * Dùng chung khung với tuyen_dung_622.js (chép phần dựng màn, nạp THẬT
 * 60-tuyen-dung.js); mỗi ca bấm đúng chuỗi thao tác của quản lý.
 *
 * Chạy:  node vagabond/khung/kiem_thu/hanh_vi/tuyen_dung_625.js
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
var KM = doc('13-khuyen-mai.js'), KHO = doc('03-kho-chung-tu.js'), ONB = doc('82-onboard.js');
var MAN = doc('60-tuyen-dung.js');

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
var HAM = ['h', 'money', 'today', 'vgbChuan', 'vgbKhop'].map(function (t) { return layHam(NEN, t); })
  .concat([layHam(POS, 'posChipNut')])
  .concat(['dsccHang', 'dsCongCu', 'dsCongCuNoi'].map(function (t) { return layHam(KHUON, t); }))
  .concat(['var scanBarcode = function () { return Promise.resolve(null); };',
    'var inQrAnh = function (s) { QR.push(s); return Promise.resolve("data:image/png;base64,AA"); };'])
  .concat([layHam(KM, 'kmHangChip'), layHam(KHO, 'errMsg')])
  /* v630: hộp tải ảnh dùng chung với màn khuyến mãi, nạp THẬT. */
  .concat([layHam(KM, 'kmChonAnhWeb'), layHam(KM, 'vgbLoiTaiAnh')])
  /* v700: từ #633 thẻ hồ sơ gọi obNhanUv, obChip của 82-onboard.js (nhãn và chip hồ sơ người mới). */
  .concat([ONB.slice(ONB.indexOf('var OB_MAU'), ONB.indexOf('\n', ONB.indexOf('var OB_MAU'))), layHam(ONB, 'obNhanUv'), layHam(ONB, 'obChip')]).join('\n');

var HOM = '2026-10-30';
function duLieu() {
  return {
    hom_nay: HOM, bay_gio: HOM + ' 09:00:00',
    tom_tat: { moi: 2, qua_han: 1, hen_hom_nay: 1, cong_chua_tra: 1 },
    nguon: ['Web Vagabond', 'QR tại cửa hàng', 'TopCV', 'Trang việc làm khác', 'Facebook, Zalo', 'Người quen giới thiệu', 'Đến trực tiếp'],
    ly_do_dung: ['Thiếu kinh nghiệm', 'Lương mong muốn cao', 'Ca làm không khớp', 'Ở xa', 'Không liên lạc được', 'Ứng viên rút', 'Không đạt làm thử', 'Khác'], ly_do_khac: 'Khác', ten_dung: 'Đã loại',
    hinh_thuc: ['Toàn thời gian', 'Bán thời gian', 'Thời vụ', 'Thực tập'], ca_ranh: ['Sáng', 'Chiều', 'Tối', 'Cuối tuần', 'Linh hoạt'],
    noi_lam: ['The Vagabond District 1', 'Xưởng sản xuất Tân Bình'], bo_phan: [{ k: 'Thu ngân - TV', ten: 'Thu ngân' }],
    tieu_chi_mac_dinh: ['Thái độ, giao tiếp', 'Nhanh nhẹn'], cau_dong_y: 'Tôi đồng ý ... trong 12 tháng ...', thang_luu: 12,
    link_ung_tuyen: 'https://order.thevagabondpatisserie.com/ung-tuyen',
    /* Bản chép của tuyen_dung.MAU_TIN, KET_QUA_GOI (máy chủ gửi qua tong_quan). */
    hotline: '0931 224 334',
    ket_qua_goi: [{ k: 'Nghe máy', p: 'Đã nói chuyện' }, { k: 'Hẹn gọi lại', p: 'Hẹn gọi lại sau' },
      { k: 'Không nghe máy', p: 'Giữ Mới nhận' }, { k: 'Sai số', p: 'Số không liên lạc được' }],
    /* Bản chép của tuyen_dung.buoc_app() (máy chủ chia trạng thái vào bước). */
    buoc: [{ so: 1, ten: 'Liên hệ', tt: ['Mới nhận', 'Đã liên hệ'] }, { so: 2, ten: 'Phỏng vấn', tt: ['Hẹn phỏng vấn'] },
      { so: 3, ten: 'Làm thử', tt: ['Làm thử'] }, { so: 4, ten: 'Nhận việc', tt: ['Đề nghị nhận việc', 'Đã nhận việc'] }],
    mau_theo_trang_thai: { 'Mới nhận': 'da_nhan', 'Hẹn phỏng vấn': 'hen_pv', 'Làm thử': 'lam_thu', 'Dừng': 'cam_on' },
    mau_tin: [
      { k: 'da_nhan', ten: 'Đã nhận hồ sơ', p: 'x', noi_dung: 'Chào {ten}, đã nhận hồ sơ vị trí {vi_tri}. Gọi {hotline}.' },
      { k: 'hen_pv', ten: 'Hẹn phỏng vấn', p: 'x', noi_dung: 'Chào {ten}, hẹn phỏng vấn vị trí {vi_tri} lúc {gio} tại {noi_lam}. Gọi {hotline}.' },
      { k: 'lam_thu', ten: 'Hẹn làm thử', p: 'x', noi_dung: 'Chào {ten}, làm thử {vi_tri} lúc {gio} tại {noi_lam}, có trả công {cong}.' },
      { k: 'cam_on', ten: 'Cảm ơn, chưa phù hợp', p: 'x', noi_dung: 'Chào {ten}, cảm ơn bạn đã ứng tuyển {vi_tri}.' },
    ],
    vi_tri: [
      { name: 'VTT-0001', tieu_de: 'Thu ngân ca tối', ten_bo_phan: 'Thu ngân', noi_lam: 'The Vagabond District 1', hinh_thuc: 'Bán thời gian',
        so_can: 2, dang_tuyen: 1, khach_thay: 1, trang_thai_web: 'Khách đang thấy', so_ho_so: 3, ket_thuc: '',
        ds_tieu_chi: ['Thái độ', 'Nhanh nhẹn'], gio_lam_thu: 4, cong_lam_thu: 100000 },
      { name: 'VTT-0002', tieu_de: 'Phụ bếp Pastry', ten_bo_phan: 'Bếp Pastry', noi_lam: 'Xưởng sản xuất Tân Bình', hinh_thuc: 'Toàn thời gian',
        so_can: 1, dang_tuyen: 0, khach_thay: 0, trang_thai_web: 'Đang tắt trên app, khách không thấy', so_ho_so: 1, ket_thuc: '' },
    ],
    rows: [
      { name: 'UV-1', buoc: { so: 1, xong: 0, dung: 0 }, vi_tri: 'VTT-0001', ten_vi_tri: 'Thu ngân ca tối', ho_ten: 'Nguyễn Văn An', sdt: '0909123456', nguon: 'Web Vagabond',
        trang_thai: 'Mới nhận', creation: '2026-10-29 07:00:00', qua_han: 1, lan_nop: 2, ca_ranh: 'Tối', khu_vuc: 'Quận 3', cham: [] },
      { name: 'UV-2', buoc: { so: 1, xong: 0, dung: 0 }, vi_tri: 'VTT-0001', ten_vi_tri: 'Thu ngân ca tối', ho_ten: 'Trần Thị Bình', sdt: '0912345678', nguon: 'QR tại cửa hàng',
        trang_thai: 'Mới nhận', creation: '2026-10-30 08:00:00', qua_han: 0, lan_nop: 1, cham: [] },
      { name: 'UV-3', buoc: { so: 2, xong: 0, dung: 0 }, vi_tri: 'VTT-0001', ten_vi_tri: 'Thu ngân ca tối', ho_ten: 'Lê Cường', sdt: '0987654321', nguon: 'TopCV',
        trang_thai: 'Hẹn phỏng vấn', lich_hen: HOM + ' 14:00:00', creation: '2026-10-28 08:00:00', qua_han: 0, lan_nop: 1,
        cham: [{ vong: 'Phỏng vấn', nguoi: 'Dễ', ket_luan: 'Cân nhắc', diem_tb: 2.5, nhan_xet: '' }] },
      { name: 'UV-4', buoc: { so: 3, xong: 0, dung: 0 }, vi_tri: 'VTT-0002', ten_vi_tri: 'Phụ bếp Pastry', ho_ten: 'Phạm Dũng', sdt: '0901111222', nguon: 'Đến trực tiếp',
        trang_thai: 'Làm thử', lich_hen: '2026-10-31 08:00:00', tien_cong_thu: 100000, da_tra_cong: 0, creation: '2026-10-27 08:00:00', qua_han: 0, lan_nop: 1, cham: [] },
    ].concat(THEM_HS),
  };
}
var THEM_HS = [];
var SUA_DL = null;
var SUA_DL0 = null;
var QL = ['VGB - Quản lý cửa hàng'];
var QUAY = ['Sales User'];
var QR = [];
var HO_SO_AI = null;
var TAI_ANH = { ok: true, j: { message: { url: '/files/web-thu-ngan.png' } } };

function dungMoi(vai, loi) {
  var tai = dg.taiLieuGia();
  var khung = new dg.ElementGia('div');
  khung.parentNode = tai.body;
  tai.body.children.push(khung);
  var goi = [], toastDs = [], hoi = [], dieuHuong = [];
  var that = {
    document: tai, console: console, Math: Math, JSON: JSON, String: String, Array: Array, Object: Object,
    RegExp: RegExp, Promise: Promise, Number: Number, Date: Date, setTimeout: setTimeout, isNaN: isNaN, QR: QR, encodeURIComponent: encodeURIComponent,
    moTab: [], chep: [], location: {},
    open: function (u) { that.moTab.push(u); },
    navigator: { clipboard: { writeText: function (t) { that.chep.push(t); return Promise.resolve(); } } },
    S: { roles: vai, stack: [] },
    hasRole: function (r) { return vai.indexOf(r) >= 0; },
    frame: function (t, html, opt) {
      khung.innerHTML = html + (opt && opt.footer ? opt.footer : ''); khung._nghe = {}; khung.onclick = null; that._t = t; return khung;
    },
    go: function (fn) { dieuHuong.push(fn.name || 'anDanh'); return fn(); },
    back: function () { dieuHuong.push('back'); },
    busy: function () {},
    toast: function (m) { toastDs.push(m); },
    /* v630: máy chủ tải ảnh giả. TAI_ANH là phản hồi kế tiếp. */
    baoTinDs: [], baoTin: function (m) { that.baoTinDs.push(m); },
    frappe: { csrf_token: 'csrf' },
    FormData: function () { this.ds = []; this.append = function (k, v) { this.ds.push(k); }; },
    taiAnhGoi: [],
    fetch: function (u, cau) { that.taiAnhGoi.push({ u: u, ds: cau.body.ds }); var t = TAI_ANH;
      return Promise.resolve({ ok: t.ok, json: function () { return Promise.resolve(t.j); } }); },
    bangChon: [],
    sheet: function (t, ds, cur, chon, tim) { that.bangChon.push({ t: t, ds: ds, cur: cur, chon: chon, tim: tim }); },
    confirmSheet: function (t, m) { hoi.push(t + '|' + m); return Promise.resolve(true); },
    api: function (duong, ts) {
      goi.push({ duong: duong, ts: ts });
      if (duong === 'vagabond.tuyen_dung.tong_quan') { var dl = duLieu(); if (SUA_DL) SUA_DL(dl); return Promise.resolve(dl); }
      if (duong === 'vagabond.tuyen_dung.ho_so_ai') return Promise.resolve(HO_SO_AI);
      if (loi) return Promise.reject(new Error(loi));
      return Promise.resolve({ ok: 1 });
    },
  };
  that.window = that;
  require('./loc_gon_that.js')(that);
  require('./quyen_o_that.cjs')(that);
  vm.runInNewContext(HAM, that, { filename: 'ham-nen.js' });
  vm.runInNewContext(MAN, that, { filename: '60-tuyen-dung.js' });
  return { g: that, tai: tai, khung: khung, goi: goi, toast: toastDs, hoi: hoi, dieuHuong: dieuHuong };
}

var ket = { dat: 0, hong: 0 };
function dung(mo, dk) { if (!dk) throw new Error(mo); }
function bang(mo, a, b) {
  var x = JSON.stringify(a), y = JSON.stringify(b);
  if (x !== y) throw new Error(mo + ': duoc ' + x + ', mong ' + y);
}
function tick() { return new Promise(function (r) { setTimeout(r, 5); }); }
async function ca(ten, ham) {
  try { await ham(); ket.dat++; console.log('  DAT   ' + ten); }
  catch (e) { ket.hong++; console.log('  HONG  ' + ten + '\n        ' + e.message); }
}
function chu(el) { var s = el._chu || ''; (el.children || []).forEach(function (c) { s += chu(c); }); return s; }
function sheet(m) { var ds = m.tai.body.children; return ds.length > 1 ? ds[ds.length - 1] : null; }
function bam(el) { el.dispatchEvent(dg.suKien('click', {}, el)); }
function goiTen(m, t) { return m.goi.filter(function (x) { return x.duong === 'vagabond.tuyen_dung.' + t; }); }
function the(m, ten) { return m.khung.querySelectorAll('[data-tdhs="' + ten + '"]')[0]; }
function nut(el, attr) { return el ? el.querySelectorAll('[' + attr + ']')[0] : null; }
/* v631: Hồ sơ AI, CV, câu trả lời nằm ở trang chi tiết; quản lý chạm vào thẻ để mở. */
async function chiTiet(m, ten, tab) {
  if (tab) m.g.tdCtTab = tab;
  bam(the(m, ten));
  await tick(); await tick();
  if (tab) m.g.tdCtTab = tab;
  if (tab && tab !== 'ai') { bam(m.khung.querySelectorAll('[data-tdcttab="' + tab + '"]')[0]); await tick(); await tick(); }
  dung('đã mở trang chi tiết ' + ten, m.g._t === 'Hồ sơ ứng viên' && !!m.khung.querySelectorAll('[data-tdctdau="' + ten + '"]')[0]);
  return m.khung;
}

async function mo(vai, loi, dat) {
  var m = dungMoi(vai || QL, loi);
  vm.runInNewContext('tdTab = "hs"; tdTt = ""; tdVt = ""; tdTim = ""; tdLoc = "";' + (dat || ''), m.g);
  await m.g.scrTuyenDung();
  await tick();
  return m;
}


function ai(r, k) { return Object.assign(r, k); }
(async function () {
  console.log('v625 Tuyển dụng: AI đọc hồ sơ trên màn app');

  SUA_DL = function (dl) {
    ai(dl.rows[0], { ai_trang_thai: 'Đã đọc', ai_diem: 82, ai_nhan: 'Rất phù hợp', ai_tom_tat: 'Ba năm thu ngân F&B, ở gần.', co_anh: 1, co_cv: 1, ai_luc: '2026-10-30 08:00:00',
      luong_mong_muon: 9000000, tra_loi: [{ ma: 'ho_ten', cau_hoi: 'Họ và tên ứng viên', tra_loi: 'Nguyễn Văn An' },
        { ma: 'hoc_van', cau_hoi: 'Trình độ học vấn cao nhất', tra_loi: 'Tốt nghiệp THPT' }, { ma: 'luong', cau_hoi: 'Tổng thu nhập', tra_loi: '9.000.000 đ/tháng' }] });
    ai(dl.rows[1], { ai_trang_thai: 'Đang đọc', co_cv: 1 });
    ai(dl.rows[2], { ai_trang_thai: 'Chưa đọc được', ai_loi: 'Khoá hết hạn' });
    ai(dl.rows[3], { ai_trang_thai: 'Đã đọc', ai_diem: 45, ai_nhan: 'Chưa phù hợp', ai_tom_tat: 'Chưa làm bếp.' });
    dl.anh_web_chon = [{ url: '/assets/vagabond/web_order/tay-lam-banh-minh-hoa.jpg', ten: 'Bếp làm bánh', mo: 'Tay thợ bánh' },
      { url: '/assets/vagabond/images/quay-sales.jpg', ten: 'Quầy bánh', mo: 'Quầy' }];
  };

  await ca('thẻ ứng viên: avatar từ CV hoặc chữ cái đầu, vòng điểm, dòng tóm tắt AI theo trạng thái', async function () {
    var m = await mo();
    var a = the(m, 'UV-1'), anh = a.querySelectorAll('[data-tdanh]')[0];
    dung('ảnh CV qua cửa riêng tư', anh && anh.getAttribute('src').indexOf('/api/method/vagabond.tuyen_dung.anh_ung_vien?name=UV-1') === 0);
    var vong = nut(a, 'data-tdvongai');
    dung('vòng điểm có số và nhãn đọc màn hình', chu(vong) === '82' && vong.getAttribute('aria-label') === 'AI chấm 82 trên 100, Rất phù hợp');
    var dt = chu(nut(a, 'data-tddongai'));
    /* DOM giả ghép chữ của thẻ trước chữ của con, và giữ nguyên &amp; như innerHTML: so từng phần. */
    dung('dòng tóm tắt: ' + dt, dt.indexOf('✦ Rất phù hợp') >= 0 && dt.indexOf('Ba năm thu ngân F&amp;B, ở gần.') >= 0);
    dung('không ảnh: chữ cái đầu', chu(the(m, 'UV-2')).indexOf('TB') >= 0 && !nut(the(m, 'UV-2'), 'data-tdanh'));
    dung('đang đọc', chu(nut(the(m, 'UV-2'), 'data-tddongai')).indexOf('AI đang đọc') >= 0 && !nut(the(m, 'UV-2'), 'data-tdvongai'));
    dung('lỗi: chỉ đường xem lý do', chu(nut(the(m, 'UV-3'), 'data-tddongai')).indexOf('chưa đọc được') >= 0);
    /* v631: CV và câu trả lời ở trang chi tiết (thẻ CV, thẻ Câu trả lời). */
    var cv = await chiTiet(m, 'UV-1', 'cv');
    dung('có CV: Mở CV qua cửa riêng tư', nut(cv, 'data-tdmocv').getAttribute('href') === '/api/method/vagabond.tuyen_dung.xem_cv?name=UV-1');
    dung('có CV: nút đổi là Tải CV khác', chu(nut(cv, 'data-tdtaicv')).indexOf('Tải CV khác') >= 0);
    dung('ảnh chân dung lớn ở thẻ CV', !!nut(cv, 'data-tdctanh'));
    m = await mo();
    var cv3 = await chiTiet(m, 'UV-3', 'cv');
    dung('chưa CV: nút Tải CV lên, không Mở CV', chu(nut(cv3, 'data-tdtaicv')).indexOf('Tải CV lên') >= 0 && !nut(cv3, 'data-tdmocv'));
    m = await mo();
    var tl = await chiTiet(m, 'UV-1', 'tl');
    var dong = tl.querySelectorAll('[data-tdtl]').map(chu);
    bang('đủ mọi câu form theo thứ tự, rồi ô có sẵn form không hỏi', dong, ['Họ và tên ứng viênNguyễn Văn An', 'Trình độ học vấn cao nhấtTốt nghiệp THPT',
      'Tổng thu nhập9.000.000 đ/tháng', 'Số điện thoại0909123456', 'Ca rảnhTối', 'Khu vực ởQuận 3']);
    dung('dòng nộp web, đã đồng ý lưu', chu(tl).indexOf('Nộp trên web lúc 07:00 29/10, đã đồng ý lưu hồ sơ') >= 0);
  });

  await ca('Xếp theo điểm AI: điểm cao lên trước, AI chưa đọc xếp cuối; bấm lại về mới nộp trước', async function () {
    var m = await mo();
    var thu = function () { return m.khung.querySelectorAll('[data-tdhs]').map(function (x) { return x.getAttribute('data-tdhs'); }); };
    bang('mặc định theo máy chủ', thu(), ['UV-1', 'UV-2', 'UV-3', 'UV-4']);
    bam(m.khung.querySelectorAll('[data-tdxepai]')[0]); await tick();
    bang('theo điểm', thu(), ['UV-1', 'UV-4', 'UV-2', 'UV-3']);
    dung('dòng giải thích', chu(m.khung).indexOf('hồ sơ AI chưa đọc xếp cuối') >= 0);
    bam(m.khung.querySelectorAll('[data-tdxepai]')[0]); await tick();
    bang('bấm lại', thu(), ['UV-1', 'UV-2', 'UV-3', 'UV-4']);
  });

  await ca('Hồ sơ AI: thanh từng tiêu chí, kinh nghiệm, câu nên hỏi, lời nhắc AI chỉ gợi ý; Chấm lại gọi máy chủ', async function () {
    HO_SO_AI = { name: 'UV-1', trang_thai: 'Đã đọc', luc: '2026-10-30 08:00:00', co_cv: 1, kq: { diem: 82, nhan: 'Rất phù hợp', tom_tat: 'Ba năm thu ngân.',
      tieu_chi: [{ ten: 'Kinh nghiệm đúng vị trí', diem: 90, ly_do: 'Ba năm thu ngân' }, { ten: 'Lương mong muốn so khung', diem: 60, ly_do: 'Cao hơn khung' }],
      kinh_nghiem: [{ noi: 'Tiệm A', viec: 'Thu ngân', thoi_gian: '2022 - nay' }], ky_nang: ['Pancake'], can_hoi: ['Bạn làm ca tối được mấy ngày?'], co_cv: 1 } };
    var m = await mo();
    var s = await chiTiet(m, 'UV-1');
    dung('mở trang chi tiết, thẻ Tóm tắt AI đang mở', chu(s).indexOf('Nguyễn Văn An') >= 0 && nut(s, 'data-tdctthan').getAttribute('data-tdctthan') === 'ai');
    bang('hai thanh tiêu chí', s.querySelectorAll('[data-tdtc]').length, 2);
    dung('điểm và lý do', chu(s).indexOf('Kinh nghiệm đúng vị trí90Ba năm thu ngân') >= 0);
    dung('kinh nghiệm rút từ CV nằm ở thẻ CV, không lặp ở Tóm tắt AI', chu(s).indexOf('Thu ngân · Tiệm A · 2022 - nay') < 0);
    dung('câu nên hỏi', chu(s).indexOf('Bạn làm ca tối được mấy ngày?') >= 0);
    dung('AI chỉ gợi ý, không dùng giới tính tuổi', chu(s).indexOf('AI không dùng giới tính, tuổi') >= 0);
    bang('gọi đúng hồ sơ', goiTen(m, 'ho_so_ai')[0].ts, { name: 'UV-1' });
    bam(nut(s, 'data-tdchamlai')); await tick();
    bang('chấm lại', goiTen(m, 'cham_lai')[0].ts, { name: 'UV-1' });
    m = await mo();
    var cv = await chiTiet(m, 'UV-1', 'cv');
    dung('thẻ CV có kinh nghiệm, kỹ năng AI rút từ CV', chu(cv).indexOf('Thu ngân · Tiệm A · 2022 - nay') >= 0 && chu(cv).indexOf('Pancake') >= 0);
  });

  await ca('Hồ sơ AI chưa đọc được: nói lý do, vẫn có Chấm lại', async function () {
    HO_SO_AI = { name: 'UV-3', trang_thai: 'Chưa đọc được', loi: 'Khoá hết hạn', kq: null, co_cv: 0 };
    var m = await mo();
    var s = await chiTiet(m, 'UV-3');
    dung('lý do', chu(s).indexOf('Lý do: Khoá hết hạn') >= 0);
    dung('chấm lại có, mở CV không', !!nut(s, 'data-tdchamlai') && chu(s).indexOf('Mở CV') < 0);
  });

  await ca('Codex #523: Chấm lại thất bại mà còn kết quả cũ: bảng báo lượt mới lỗi và lý do, ghi rõ bên dưới là kết quả lần trước', async function () {
    var cu = { diem: 82, nhan: 'Rất phù hợp', tom_tat: 'Ba năm thu ngân.', tieu_chi: [{ ten: 'Kinh nghiệm đúng vị trí', diem: 90 }], co_cv: 1 };
    HO_SO_AI = { name: 'UV-1', trang_thai: 'Chưa đọc được', loi: 'Đã dùng đủ 300 lượt đọc AI trong tháng', luc: '2026-10-30 08:00:00', co_cv: 1, kq: cu };
    var m = await mo();
    var s = await chiTiet(m, 'UV-1');
    dung('báo lượt mới lỗi kèm lý do', chu(s).indexOf('Lần chấm lại chưa xong. Lý do: Đã dùng đủ 300 lượt đọc AI trong tháng') >= 0);
    dung('ghi rõ kết quả cũ', chu(s).indexOf('Bên dưới là kết quả lần trước') >= 0);
    bang('vẫn hiện kết quả cũ', s.querySelectorAll('[data-tdtc]').length, 1);
    HO_SO_AI = { name: 'UV-1', trang_thai: 'Đang đọc', loi: '', luc: '2026-10-30 08:00:00', co_cv: 1, kq: cu };
    m = await mo();
    s = await chiTiet(m, 'UV-1');
    dung('đang đọc lại', chu(s).indexOf('AI đang đọc lại hồ sơ') >= 0 && chu(s).indexOf('Bên dưới là kết quả lần trước') >= 0);
    HO_SO_AI = { name: 'UV-1', trang_thai: 'Đã đọc', loi: '', luc: '2026-10-30 08:00:00', co_cv: 1, kq: cu };
    m = await mo();
    s = await chiTiet(m, 'UV-1');
    dung('đọc xong: không có dòng báo', chu(s).indexOf('kết quả lần trước') < 0);
  });

  await ca('Codex #523 vòng 3: hồ sơ nộp lúc chưa có khoá AI (Chưa bật AI, đã có CV) vẫn xem được lý do và Chấm lại ở thẻ Tóm tắt AI', async function () {
    var cu = SUA_DL;
    SUA_DL = function (dl) { cu(dl); ai(dl.rows[1], { ai_trang_thai: 'Chưa bật AI', ai_loi: 'Chưa có khoá AI trong Cài đặt (ô khoá Trợ lý).', co_cv: 1 }); };
    try {
      HO_SO_AI = { name: 'UV-2', trang_thai: 'Chưa bật AI', loi: 'Chưa có khoá AI trong Cài đặt (ô khoá Trợ lý).', kq: null, co_cv: 1 };
      var m = await mo();
      var s = await chiTiet(m, 'UV-2');
      dung('nói lý do thiếu khoá', chu(s).indexOf('Lý do: Chưa có khoá AI trong Cài đặt') >= 0);
      bam(nut(s, 'data-tdchamlai')); await tick();
      bang('Chấm lại gọi máy chủ', goiTen(m, 'cham_lai').map(function (g) { return g.ts.name; }), ['UV-2']);
      HO_SO_AI = { name: 'UV-2', trang_thai: '', loi: '', kq: null, co_cv: 1 };
      m = await mo();
      dung('hồ sơ cũ chưa đọc: mời bấm Chấm lại', chu(await chiTiet(m, 'UV-2')).indexOf('Bấm Chấm lại để AI đọc') >= 0);
    } finally { SUA_DL = cu; }
  });

  await ca('Sửa vị trí: Tuyển gấp bật tắt, Ảnh trên web chọn bằng thẻ ảnh có dòng giải thích; lưu gửi hai ô mới', async function () {
    var m = await mo();
    vm.runInNewContext('tdKq = null;', m.g);
    await m.g.scrTdViTri('VTT-0001'); await tick();
    var anh = m.khung.querySelectorAll('[data-tdanhweb]');
    bang('ba lựa chọn ảnh', anh.map(function (x) { return x.getAttribute('data-tdanhweb'); }), ['', '/assets/vagabond/web_order/tay-lam-banh-minh-hoa.jpg', '/assets/vagabond/images/quay-sales.jpg']);
    bang('mặc định tự chọn theo bộ phận', anh.map(function (x) { return x.getAttribute('aria-pressed'); }), ['true', 'false', 'false']);
    dung('mỗi ảnh có dòng giải thích', chu(anh[0]).indexOf('Bếp ra ảnh bếp') >= 0);
    bam(anh[2]); await tick();
    bam(m.khung.querySelectorAll('[data-tdgap]')[0]); await tick();
    bang('đã chọn ảnh quầy', m.khung.querySelectorAll('[data-tdanhweb]').map(function (x) { return x.getAttribute('aria-pressed'); }), ['false', 'false', 'true']);
    var luu = m.khung.querySelectorAll('#tdLuuVt')[0];
    await luu.onclick(); await tick();
    var d = JSON.parse(goiTen(m, 'luu_vi_tri')[0].ts.du_lieu);
    bang('gửi hai ô mới', [d.tuyen_gap, d.anh_web], [1, '/assets/vagabond/images/quay-sales.jpg']);
  });


  /* v630 (Minh Vũ 02/11/2026): "trang up thông tin tuyển dụng cũng không có cho tải ảnh lên". */
  function hopTep(m) { return m.tai.body.children.filter(function (x) { return x.type === 'file'; }).pop(); }
  await ca('v630 Sửa vị trí: Tải ảnh lên qua cửa Tuyển dụng, ảnh vừa tải thành thẻ Ảnh đã tải lên đang chọn, Lưu gửi đúng ảnh', async function () {
    var m = await mo();
    vm.runInNewContext('tdKq = null;', m.g);
    await m.g.scrTdViTri('VTT-0001'); await tick();
    var tai = m.khung.querySelectorAll('[data-tdtaianhweb]');
    bang('có ô Tải ảnh lên', [tai.length, chu(tai[0]).indexOf('Tải ảnh lên') >= 0], [1, true]);
    bam(tai[0]); await tick();
    var tep = hopTep(m);
    dung('mở hộp chọn tệp ảnh', tep && tep.accept === 'image/png,image/jpeg,image/webp');
    tep.files = [{ name: 'thu-ngan.png' }];
    await tep.onchange(); await tick();
    bang('tải qua cửa Tuyển dụng', m.g.taiAnhGoi.map(function (x) { return x.u; }), ['/api/method/vagabond.tuyen_dung.tai_anh_web']);
    var anh = m.khung.querySelectorAll('[data-tdanhweb]');
    bang('thêm thẻ ảnh vừa tải, đứng sau Tự chọn', anh.map(function (x) { return x.getAttribute('data-tdanhweb'); }).slice(0, 2), ['', '/files/web-thu-ngan.png']);
    bang('ảnh vừa tải đang chọn', anh.map(function (x) { return x.getAttribute('aria-pressed'); }), ['false', 'true', 'false', 'false']);
    dung('thẻ có tên và dòng giải thích', chu(anh[1]).indexOf('Ảnh đã tải lên') >= 0 && chu(anh[1]).indexOf('Ảnh riêng của vị trí này') >= 0);
    dung('ô tải đổi chữ', chu(m.khung.querySelectorAll('[data-tdtaianhweb]')[0]).indexOf('Tải ảnh khác') >= 0);
    dung('nhắc bấm Lưu vị trí: ' + m.toast.join('|'), m.toast.indexOf('Đã tải ảnh, bấm Lưu vị trí để web hiện ảnh này') >= 0);
    /* Codex #528: chữ trong mọi ô ảnh (cả ô tải) ít nhất 13 điểm, AGENTS.md 2b.13. */
    var o = m.khung.querySelectorAll('[data-tdanhweb]').concat(m.khung.querySelectorAll('[data-tdtaianhweb]'));
    var nho = [];
    o.forEach(function (x) { (x.children || []).forEach(function (c) { var mm = /font-size:([\d.]+)px/.exec(c.getAttribute('style') || ''); if (mm && +mm[1] < 13) nho.push(+mm[1]); }); });
    bang('không chữ nào dưới 13 điểm trong ' + o.length + ' ô ảnh', nho, []);
    dung('có đủ ô để đo', o.length === 5);
    await m.khung.querySelectorAll('#tdLuuVt')[0].onclick(); await tick();
    bang('lưu gửi ảnh vừa tải', JSON.parse(goiTen(m, 'luu_vi_tri')[0].ts.du_lieu).anh_web, '/files/web-thu-ngan.png');
  });

  await ca('v630 Sửa vị trí đã có ảnh tải riêng: thấy ảnh đó đang chọn (trước đây không ô nào sáng), bấm Tự chọn thì bỏ', async function () {
    SUA_DL0 = SUA_DL;
    SUA_DL = function (dl) { SUA_DL0(dl); dl.vi_tri[0].anh_web = '/files/web-cu.jpg'; };
    try {
      var m = await mo();
      vm.runInNewContext('tdKq = null;', m.g);
      await m.g.scrTdViTri('VTT-0001'); await tick();
      var anh = m.khung.querySelectorAll('[data-tdanhweb]');
      bang('ảnh riêng đang chọn', anh.map(function (x) { return [x.getAttribute('data-tdanhweb'), x.getAttribute('aria-pressed')]; }).filter(function (x) { return x[1] === 'true'; }), [['/files/web-cu.jpg', 'true']]);
      bam(anh[0]); await tick();
      await m.khung.querySelectorAll('#tdLuuVt')[0].onclick(); await tick();
      bang('bỏ ảnh riêng', JSON.parse(goiTen(m, 'luu_vi_tri')[0].ts.du_lieu).anh_web, '');
    } finally { SUA_DL = SUA_DL0; }
  });

  await ca('v630 Tải ảnh hỏng: báo đúng câu máy chủ, ảnh đang chọn giữ nguyên; màn khuyến mãi vẫn tải qua upload_file như cũ', async function () {
    var m = await mo();
    vm.runInNewContext('tdKq = null;', m.g);
    await m.g.scrTdViTri('VTT-0001'); await tick();
    TAI_ANH = { ok: false, j: { exc: 'x', _server_messages: JSON.stringify([JSON.stringify({ message: 'Ảnh lớn hơn 10 MB. Thu nhỏ ảnh rồi tải lại.' })]) } };
    try {
      bam(m.khung.querySelectorAll('[data-tdtaianhweb]')[0]); await tick();
      var tep = hopTep(m); tep.files = [{ name: 'to.png' }];
      await tep.onchange(); await tick();
    } finally { TAI_ANH = { ok: true, j: { message: { url: '/files/web-thu-ngan.png' } } }; }
    bang('báo câu máy chủ', m.g.baoTinDs, ['Ảnh lớn hơn 10 MB. Thu nhỏ ảnh rồi tải lại.']);
    bang('vẫn chọn Tự chọn', m.khung.querySelectorAll('[data-tdanhweb]').map(function (x) { return x.getAttribute('aria-pressed'); })[0], 'true');
    /* Màn khuyến mãi gọi không kèm tuỳ chọn: đi upload_file, đọc file_url, câu nhắc cũ. */
    TAI_ANH = { ok: true, j: { message: { file_url: '/files/km.png' } } };
    var duoc = [];
    try {
      m.g.kmChonAnhWeb(function (u) { duoc.push(u); });
      var t2 = hopTep(m); t2.files = [{ name: 'km.png' }];
      await t2.onchange(); await tick();
    } finally { TAI_ANH = { ok: true, j: { message: { url: '/files/web-thu-ngan.png' } } }; }
    bang('khuyến mãi qua upload_file', m.g.taiAnhGoi.slice(-1)[0].u, '/api/method/upload_file');
    bang('khuyến mãi gửi is_private 0', m.g.taiAnhGoi.slice(-1)[0].ds.indexOf('is_private') >= 0, true);
    bang('khuyến mãi nhận file_url', duoc, ['/files/km.png']);
    dung('câu nhắc khuyến mãi giữ nguyên', m.toast.indexOf('Đã chọn ảnh, bấm Lưu chương trình để áp dụng') >= 0);
  });

  /* Codex PR #532: bấm Hẹn hôm nay thì chip AI, chip nguồn và số theo vị trí
     phải đếm đúng lịch hẹn hôm nay (trước đây đếm thiếu ngày nên về 0). */
  await ca('Hẹn hôm nay: chip AI, chip nguồn và chip vị trí đếm đúng hồ sơ hẹn hôm nay; bấm chip nguồn TopCV vẫn ra đúng hồ sơ', async function () {
    var cu = SUA_DL0 || SUA_DL;
    SUA_DL = function (dl) { if (cu) cu(dl); ai(dl.rows[2], { ai_trang_thai: 'Đã đọc', ai_diem: 80, ai_nhan: 'Phù hợp', ai_tom_tat: 'Có kinh nghiệm.', ai_loi: '' }); };
    try {
      var m = await mo();
      bam(m.khung.querySelectorAll('[data-tdthe="hen"]')[0]); await tick();
      var hs = function () { return m.khung.querySelectorAll('[data-tdhs]').map(function (x) { return x.getAttribute('data-tdhs'); }); };
      bang('danh sách hẹn hôm nay', hs(), ['UV-3']);
      var tc = m.khung.querySelectorAll('[data-tdnguon="TopCV"]')[0];
      dung('chip nguồn TopCV còn và đếm 1', !!tc && chu(tc).indexOf('1') >= 0);
      dung('chip AI từ 65 đếm 1', chu(m.khung.querySelectorAll('[data-tdthem="ai65"]')[0]).indexOf('1') >= 0);
      var vt = m.khung.querySelectorAll('[data-dscc="vt|VTT-0001"]')[0];
      dung('chip vị trí Thu ngân ca tối còn, đếm 1', !!vt && chu(vt).indexOf('1') >= 0);
      bam(tc); await tick();
      bang('lọc thêm TopCV vẫn ra hồ sơ hẹn', hs(), ['UV-3']);
      /* Chưa biết ngày hôm nay (máy chủ không gửi) thì không hồ sơ nào là hẹn hôm
         nay, kể cả hồ sơ chưa có lịch hẹn (hai chuỗi rỗng không được coi là khớp). */
      var chuaHen = [{ name: 'X', trang_thai: 'Hẹn phỏng vấn', lich_hen: '' }, { name: 'Y', trang_thai: 'Hẹn phỏng vấn' }];
      bang('thiếu ngày: không khớp', m.g.tdLocHs(chuaHen, { the: 'hen' }).length + m.g.tdLocHs(chuaHen, { the: 'hen', hom_nay: '' }).length, 0);
      bang('đủ ngày: khớp đúng lịch', m.g.tdLocHs([{ name: 'Z', trang_thai: 'Hẹn phỏng vấn', lich_hen: HOM + ' 10:00:00' }], { the: 'hen', hom_nay: HOM }).length, 1);
    } finally { SUA_DL = cu; }
  });

  console.log('\n' + ket.dat + ' ca đạt, ' + ket.hong + ' ca hỏng.');
  process.exit(ket.hong ? 1 : 0);
})().catch(function (e) { console.log('NO TUNG: ' + (e && e.stack || e)); process.exit(1); });
