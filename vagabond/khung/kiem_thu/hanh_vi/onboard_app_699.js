/* Ca kiểm HÀNH VI v699: phiếu onboard và Cài đặt nhân sự trên app (82-onboard.js).
 *
 * Nạp THẬT 82-onboard.js cùng các hàm nền nó gọi (h, money, sheet, confirmSheet,
 * promptSheet, posChipNut, kmHangChip, errMsg, tdCongTac) vào DOM giả; máy chủ giả
 * trả đúng hình dạng của onboard.xem, onboard.luu, onboard.cai_dat_xem. Mỗi ca bấm
 * đúng chuỗi thao tác của quản lý, Kế toán, Phòng Nhân sự.
 *
 * Chạy:  node vagabond/khung/kiem_thu/hanh_vi/onboard_app_699.js
 */
'use strict';

var fs = require('fs');
var path = require('path');
var vm = require('vm');
var dg = require('./dom_gia.js');

var GOC = path.resolve(__dirname, '..', '..', '..', '..');
var BEP = path.join(GOC, 'vagabond', 'public', 'js', 'bep');
function doc(t) { return fs.readFileSync(path.join(BEP, t), 'utf8'); }
var NEN = doc('00-nen.js'), POS = doc('09-tinh-tien-quay.js'), KM = doc('13-khuyen-mai.js'), KHO = doc('03-kho-chung-tu.js');
var TD = doc('60-tuyen-dung.js'), MAN = doc('82-onboard.js');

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
var HAM = ['h', 'money', 'today', 'vgbChuan', 'vgbKhop', 'sheet', 'confirmSheet', 'promptSheet'].map(function (t) { return layHam(NEN, t); })
  .concat([layHam(POS, 'posChipNut'), layHam(KM, 'kmHangChip'), layHam(KHO, 'errMsg'), layHam(TD, 'tdCongTac')])
  .concat(['var tdKq = null;']).join('\n');

/* Bảng ngày hết thử việc đọc thẳng từ ca Python (thu_onboard_699.BANG_HET). */
var PY = fs.readFileSync(path.join(GOC, 'vagabond', 'khung', 'kiem_thu', 'thu_onboard_699.py'), 'utf8');
var BANG_HET = [];
PY.slice(PY.indexOf('BANG_HET = ('), PY.indexOf(')\n\n\n', PY.indexOf('BANG_HET = ('))).replace(/\("(\d{4}-\d{2}-\d{2})", (\d+), "([0-9-]*)"\)/g, function (_, a, b, c) { BANG_HET.push([a, +b, c]); });

var PHIEU = { ho_ten: 'Phan Gia Huy', sdt: '0900000318', email: 'giahuy@example.com', bo_phan: 'Giao hàng - VGB', ten_bo_phan: 'Giao hàng',
  truong_bo_phan: '', noi_lam: 'Bếp NVT', hinh_thuc: 'Toàn thời gian', ngay_bat_dau: null, luong_chinh_thuc: null, ten_phu_cap: '', phu_cap: null,
  ty_le_thu_viec: 85, thang_thu_viec: 2, het_thu_viec: null };
function kqMan(tt, quyen, them) {
  var q = { luu: 0, de_xuat: 0, duyet: 0, tra_lai: 0, gui: 0, pns_duyet: 0, pns_tra_lai: 0 };
  Object.keys(quyen || {}).forEach(function (k) { q[k] = quyen[k]; });
  return Object.assign({ ma: tt ? 'OB-26-11-0001' : '', ung_vien: 'UV-26-11-0007', trang_thai: tt, ban_luu: tt ? 3 : 0, phieu: JSON.parse(JSON.stringify(PHIEU)),
    quyen: q, ghi_nhan_thay: 1, co_email_pns: 1, email_pns: ['nhansu@example.com'], email_tt: '', gui_lan: 0, ly_do_tra_lai: '', tra_lai_boi: '',
    xem_truoc: { tieu_de: 'Onboard nhân viên mới: Phan Gia Huy, bắt đầu 01/12/2026', than: '1. Họ và tên: Phan Gia Huy' }, nhat_ky: [],
    lua_chon: { cach_tinh_luong: ['Theo tháng', 'Theo giờ'], hinh_thuc: ['Toàn thời gian', 'Bán thời gian', 'Thời vụ'], phan_loai: ['Chính thức', 'Thực tập'],
      noi_lam: ['Điểm bán Mẫu', 'Xưởng Mẫu', 'Bếp NVT'],
      thoi_han_hd: ['1 tháng', '3 tháng', '6 tháng', '12 tháng', '24 tháng', '36 tháng', 'Không xác định thời hạn'],
      ngay_nghi: ['Nghỉ thứ 7 và CN', 'Nghỉ chủ nhật', 'Nghỉ xoay ca'] },
    lich_bo_phan: { 'Văn phòng - VGB': { gio_chuan_tuan: 44, ngay_nghi: 'Nghỉ thứ 7 và CN' } },
    bo_phan: [{ k: 'Giao hàng - VGB', ten: 'Giao hàng' }, { k: 'Văn phòng - VGB', ten: 'Văn phòng' }] }, them || {});
}
var XEM = null, LUU_TRA = null, CD = null;
/* v824: bảng ngày hợp đồng đọc thẳng từ ca Python (thu_onboard_824.BANG_HD). */
var PY824 = fs.readFileSync(path.join(GOC, 'vagabond', 'khung', 'kiem_thu', 'thu_onboard_824.py'), 'utf8');
var BANG_HD = [];
PY824.slice(PY824.indexOf('BANG_HD = ('), PY824.indexOf(')\n\n\n', PY824.indexOf('BANG_HD = ('))).replace(/\("(\d{4}-\d{2}-\d{2})", (\d+), "([^"]*)", "([0-9-]*)", "([0-9-]*)"\)/g,
  function (_, a, b, c, d, e) { BANG_HD.push([a, +b, c, d, e]); });

/* v888: bảng câu bảo hiểm xã hội đọc thẳng từ ca Python (thu_onboard_888.BANG_BHXH). */
var PY888 = fs.readFileSync(path.join(GOC, 'vagabond', 'khung', 'kiem_thu', 'thu_onboard_888.py'), 'utf8');
var BANG_BHXH = [];
PY888.slice(PY888.indexOf('BANG_BHXH = ('), PY888.indexOf(')\n\n\n', PY888.indexOf('BANG_BHXH = ('))).replace(/\("([0-9-]*)", (\d+), "([^"]*)", "([^"]*)"\)/g,
  function (_, a, b, c, d) { BANG_BHXH.push([a, +b, c, d]); });

function dungMoi(vai) {
  var tai = dg.taiLieuGia();
  var khung = new dg.ElementGia('div');
  khung.parentNode = tai.body;
  tai.body.children.push(khung);
  /* v701: thanh đáy của khung (frame footer, .vf) là anh em của thân màn như app thật
     (01-khung-app.js), không nằm trong thân màn. */
  var chan = new dg.ElementGia('div');
  chan.setAttribute('class', 'vf');
  chan.parentNode = tai.body;
  tai.body.children.push(chan);
  khung._chan = chan;
  var goi = [], toastDs = [], chep = [];
  var that = {
    document: tai, console: console, Math: Math, JSON: JSON, String: String, Array: Array, Object: Object,
    RegExp: RegExp, Promise: Promise, Number: Number, Date: Date, setTimeout: setTimeout, clearTimeout: clearTimeout, isNaN: isNaN, encodeURIComponent: encodeURIComponent,
    navigator: { clipboard: { writeText: function (t) { chep.push(t); return Promise.resolve(); } } },
    S: { roles: vai, stack: [] },
    hasRole: function (r) { return vai.indexOf(r) >= 0; },
    frame: function (t, html, opt) {
      khung.innerHTML = html; khung._nghe = {}; khung.onclick = null; that._t = t;
      chan.innerHTML = (opt && opt.footer) || ''; chan._nghe = {}; chan.onclick = null;
      return khung;
    },
    go: function (fn) { return fn(); },
    busy: function () {},
    toast: function (m) { toastDs.push(m); },
    api: function (duong, ts) {
      goi.push({ duong: duong, ts: ts });
      if (duong === 'vagabond.tuyen_dung.bo_phan_onboard') return Promise.resolve(JSON.parse(JSON.stringify(XEM.bo_phan)));
      if (duong === 'vagabond.onboard.xem') return Promise.resolve(JSON.parse(JSON.stringify(XEM)));
      if (duong === 'vagabond.onboard.cai_dat_xem' || duong === 'vagabond.onboard.cai_dat_luu') return Promise.resolve(JSON.parse(JSON.stringify(CD)));
      return Promise.resolve(JSON.parse(JSON.stringify(LUU_TRA || XEM)));
    },
  };
  that.window = that;
  require('./quyen_o_that.cjs')(that);
  vm.runInNewContext(HAM, that, { filename: 'ham-nen.js' });
  vm.runInNewContext(MAN, that, { filename: '82-onboard.js' });
  return { g: that, tai: tai, khung: khung, goi: goi, toast: toastDs, chep: chep };
}

var ket = { dat: 0, hong: 0 };
function dung(mo, dk) { if (!dk) throw new Error(mo); }
function bang(mo, a, b) { var x = JSON.stringify(a), y = JSON.stringify(b); if (x !== y) throw new Error(mo + ': duoc ' + x + ', mong ' + y); }
function tick() { return new Promise(function (r) { setTimeout(r, 5); }); }
async function ca(ten, ham) {
  try { await ham(); ket.dat++; console.log('  DAT   ' + ten); }
  catch (e) { ket.hong++; console.log('  HONG  ' + ten + '\n        ' + e.message); }
}
function chu(el) { var s = el._chu || ''; (el.children || []).forEach(function (c) { s += chu(c); }); return s + (el._chan ? chu(el._chan) : ''); }
function sheet(m) { var ds = m.tai.body.children.filter(function (x) { return x !== m.khung && x !== m.khung._chan; }); return ds.length ? ds[ds.length - 1] : null; }
function bam(el) { if (!el) throw new Error('khong co nut de bam'); el.dispatchEvent(dg.suKien('click', {}, el)); }
function q(el, chon) { return el.querySelectorAll(chon)[0] || (el._chan ? el._chan.querySelectorAll(chon)[0] : undefined); }
function goiTen(m, t) { return m.goi.filter(function (x) { return x.duong === 'vagabond.onboard.' + t; }); }
async function mo(vai, kq) { XEM = kq; LUU_TRA = null; var m = dungMoi(vai); await m.g.scrObPhieu('UV-26-11-0007'); await tick(); return m; }

(async function () {
  await ca('ngày hết thử việc trên app trùng máy chủ trên cùng bảng (đọc từ thu_onboard_699.py)', async function () {
    var m = dungMoi(['VGB - Tuyển dụng']);
    dung('đọc được bảng', BANG_HET.length >= 8);
    BANG_HET.forEach(function (x) { bang(x[0] + ' + ' + x[1], m.g.obHetThuViec(x[0], x[1]), x[2]); });
    console.log('  bang ngay het ' + BANG_HET.length + ' dong');
  });

  await ca('quản lý mở phiếu mới: điền sẵn từ hồ sơ, gõ lương có dấu chấm, Đề xuất gửi số nguyên và bản lưu 0', async function () {
    var m = await mo(['VGB - Tuyển dụng'], kqMan('', { luu: 1, de_xuat: 1 }));
    bang('họ tên điền sẵn', m.g.document.getElementById('ob_ho_ten').value, 'Phan Gia Huy');
    dung('bộ phận hiện tên', chu(q(m.khung, '[data-obbp]')).indexOf('Giao hàng') >= 0);
    dung('chip Chưa đề xuất', chu(m.khung).indexOf('Chưa đề xuất') >= 0);
    m.g.document.getElementById('ob_truong_bo_phan').value = 'Người phụ trách';
    m.g.document.getElementById('ob_ngay_bat_dau').value = '2026-12-01';
    m.g.document.getElementById('ob_luong').value = '7.000.000';
    m.g.document.getElementById('ob_phu_cap').value = '500 000 đ';
    m.g.document.getElementById('ob_ten_phu_cap').value = 'Xe máy cá nhân';
    bam(q(m.khung, '[data-obdexuat]')); await tick();
    var g = goiTen(m, 'luu');
    bang('gọi luu một lần', g.length, 1);
    var du = JSON.parse(g[0].ts.du_lieu);
    bang('lương là số', [du.luong_chinh_thuc, du.phu_cap], [7000000, 500000]);
    bang('đề xuất, bản lưu 0', [g[0].ts.de_xuat, g[0].ts.ban_luu, g[0].ts.ung_vien], [1, 0, 'UV-26-11-0007']);
  });

  await ca('chip thử việc: Không ghi không thử việc; 2 tháng hiện ngày hết; không có ô xổ danh sách', async function () {
    var m = await mo(['VGB - Tuyển dụng'], kqMan('', { luu: 1, de_xuat: 1 }));
    m.g.document.getElementById('ob_ngay_bat_dau').value = '2026-12-01';
    bam(q(m.khung, '[data-obthang="0"]')); await tick(); await tick();
    dung('không thử việc', chu(q(m.khung, '[data-obhet]')).indexOf('Không thử việc') >= 0);
    bam(q(m.khung, '[data-obthang="2"]')); await tick(); await tick();
    dung('hết thử việc 31/01/2027', chu(q(m.khung, '[data-obhet]')).indexOf('31/01/2027') >= 0);
    dung('giữ ngày đã gõ sau khi vẽ lại', m.g.document.getElementById('ob_ngay_bat_dau').value === '2026-12-01');
    dung('không select', m.khung.innerHTML.indexOf('<select') < 0);
  });

  await ca('Kế toán ở Chờ duyệt: chỉ thấy Trả lại và Duyệt, ô chỉ đọc; Trả lại huỷ thì không gửi, có lý do thì gửi', async function () {
    var m = await mo(['Accounts Manager'], kqMan('Chờ duyệt', { duyet: 1, tra_lai: 1 }));
    dung('không có ô sửa', !m.g.document.getElementById('ob_luong'));
    dung('không có Đề xuất', !q(m.khung, '[data-obdexuat]'));
    bam(q(m.khung, '[data-obtralai]')); await tick();
    bam(q(sheet(m), '[data-n]')); await tick();
    bang('huỷ thì không gọi', goiTen(m, 'tra_lai').length, 0);
    bam(q(m.khung, '[data-obtralai]')); await tick();
    q(sheet(m), 'textarea').value = 'Lương chưa đúng bậc';
    bam(q(sheet(m), '[data-y]')); await tick(); await tick();
    bang('gửi trả lại kèm lý do và bản lưu', goiTen(m, 'tra_lai').map(function (x) { return [x.ts.ma, x.ts.ly_do, x.ts.ban_luu]; }), [['OB-26-11-0001', 'Lương chưa đúng bậc', 3]]);
    bam(q(m.khung, '[data-obduyet]')); await tick();
    bang('duyệt', goiTen(m, 'duyet').length, 1);
  });

  await ca('Đã duyệt: xem trước email, Chép để dán Zalo, Gửi hỏi xác nhận rồi mới gọi', async function () {
    var m = await mo(['Accounts Manager'], kqMan('Đã duyệt', { gui: 1, de_xuat: 0 }));
    dung('xem trước email', chu(q(m.khung, '[data-obmail]')).indexOf('Onboard nhân viên mới') >= 0);
    bam(q(m.khung, '[data-obchep]')); await tick();
    dung('chép đủ tiêu đề và thân', m.chep[0].indexOf('Onboard nhân viên mới') === 0 && m.chep[0].indexOf('1. Họ và tên') > 0);
    bam(q(m.khung, '[data-obgui]')); await tick();
    bang('chưa gọi khi chưa xác nhận', goiTen(m, 'gui').length, 0);
    bam(q(sheet(m), '[data-y]')); await tick(); await tick();
    bang('gửi một lần', goiTen(m, 'gui').length, 1);
  });

  await ca('Đã gửi, chưa có tài khoản Phòng Nhân sự: Kế toán thấy nút Ghi nhận, không phải Duyệt onboard', async function () {
    var m = await mo(['Accounts Manager'], kqMan('Đã gửi Phòng Nhân sự', { pns_duyet: 1, pns_tra_lai: 1 }));
    dung('nút ghi nhận', chu(q(m.khung, '[data-obpns]')).indexOf('Ghi nhận') >= 0);
    dung('giải thích ghi nhận thay', chu(m.khung).indexOf('Chưa có tài khoản Phòng Nhân sự') >= 0);
    var p = await mo([ 'VGB - Phòng Nhân sự' ], kqMan('Đã gửi Phòng Nhân sự', { pns_duyet: 1, pns_tra_lai: 1 }, { ghi_nhan_thay: 0 }));
    bang('Phòng Nhân sự thấy Duyệt onboard', chu(q(p.khung, '[data-obpns]')), 'Duyệt onboard');
    var ql = await mo(['VGB - Tuyển dụng'], kqMan('Đã gửi Phòng Nhân sự', {}));
    dung('quản lý chỉ xem, không nút', !q(ql.khung, '[data-obpns]') && !q(ql.khung, '[data-obdexuat]'));
  });

  await ca('Codex #633: Kế toán vừa có quyền sửa vừa có quyền duyệt sửa lương rồi bấm Duyệt, Gửi: chặn, không gọi máy chủ, giữ số vừa gõ', async function () {
    var ph = Object.assign({}, PHIEU, { ngay_bat_dau: '2026-12-01', luong_chinh_thuc: 7000000, truong_bo_phan: 'Người phụ trách' });
    var m = await mo(['Accounts Manager'], kqMan('Chờ duyệt', { luu: 1, de_xuat: 1, duyet: 1, tra_lai: 1 }, { phieu: ph }));
    m.g.document.getElementById('ob_luong').value = '9.000.000';
    bam(q(m.khung, '[data-obduyet]')); await tick();
    bang('không gọi duyệt', goiTen(m, 'duyet').length, 0);
    dung('báo cần đề xuất lại', m.toast.some(function (t) { return t.indexOf('Đề xuất lại') >= 0; }));
    bang('giữ số vừa gõ', m.g.document.getElementById('ob_luong').value, '9.000.000');
    var g = await mo(['Accounts Manager'], kqMan('Đã duyệt', { luu: 1, de_xuat: 1, gui: 1 }, { phieu: ph }));
    g.g.document.getElementById('ob_ngay_bat_dau').value = '2026-12-05';
    bam(q(g.khung, '[data-obgui]')); await tick();
    dung('không mở hộp gửi', !sheet(g));
    bang('không gọi gửi', goiTen(g, 'gui').length, 0);
    var x = await mo(['Accounts Manager'], kqMan('Chờ duyệt', { luu: 1, de_xuat: 1, duyet: 1, tra_lai: 1 }, { phieu: ph }));
    bam(q(x.khung, '[data-obduyet]')); await tick();
    bang('không sửa gì thì duyệt bình thường', goiTen(x, 'duyet').length, 1);
  });

  await ca('máy chủ báo phiếu vừa đổi (xung đột) thì báo và vẽ bản mới, không gọi lại', async function () {
    var m = await mo(['Accounts Manager'], kqMan('Chờ duyệt', { duyet: 1, tra_lai: 1 }));
    LUU_TRA = kqMan('Đã duyệt', { gui: 1 }, { xung_dot: 1 });
    bam(q(m.khung, '[data-obduyet]')); await tick(); await tick();
    dung('báo người khác cập nhật', m.toast.some(function (t) { return t.indexOf('người khác cập nhật') >= 0; }));
    dung('vẽ bản mới có nút gửi', !!q(m.khung, '[data-obgui]'));
  });

  await ca('bản nháp tự lưu: chỉ ghép lại cho đúng ứng viên, phiếu chỉ đọc không giữ bản nháp', async function () {
    var m = dungMoi(['VGB - Tuyển dụng']);
    XEM = kqMan('', { luu: 1, de_xuat: 1 });
    vm.runInNewContext('obKhoiPhuc = { ung_vien: "UV-KHAC", luong_chinh_thuc: 9 };', m.g);
    await m.g.scrObPhieu('UV-26-11-0007'); await tick();
    bang('không ghép bản của ứng viên khác', m.g.document.getElementById('ob_luong').value, '');
    vm.runInNewContext('obKhoiPhuc = { ung_vien: "UV-26-11-0007", luong_chinh_thuc: 8000000 };', m.g);
    await m.g.scrObPhieu('UV-26-11-0007'); await tick();
    bang('ghép bản đúng ứng viên', m.g.document.getElementById('ob_luong').value, '8.000.000');
    XEM = kqMan('Đã gửi Phòng Nhân sự', {});
    await m.g.scrObPhieu('UV-26-11-0007'); await tick();
    bang('phiếu chỉ đọc thì obTay rỗng', vm.runInNewContext('obTay', m.g), null);
  });

  await ca('Cài đặt nhân sự: ô trống gửi null (dùng mặc định), 0 tháng gửi 0; tài khoản chọn trong danh sách, không gõ tay', async function () {
    CD = { tho: { ty_le_thu_viec: null, thang_thu_viec: null, dong_gui_ke_toan: null }, mac_dinh: { ty_le_thu_viec: 85, thang_thu_viec: 2, dong_gui_ke_toan: 1, tieu_de_email: 'Mẫu', loi_mo_dau: 'Mở' },
      email_phong_nhan_su: ['nhansu@example.com'], tai_khoan_phong_nhan_su: '', ten_tai_khoan: '', tai_khoan_chon: [{ k: 'pns@example.com', ten: 'Phòng Nhân sự' }] };
    var m = dungMoi(['Accounts Manager']);
    await m.g.scrNsCaiDat(); await tick();
    dung('không có ô gõ tài khoản', !m.g.document.getElementById('nscd_tk'));
    m.g.document.getElementById('nscd_th').value = '0';
    bam(q(m.khung, '[data-nscdtk]')); await tick();
    bam(q(sheet(m), '[data-i="1"]')); await tick(); await tick();
    dung('nút hiện tên tài khoản đã chọn', chu(q(m.khung, '[data-nscdtk]')).indexOf('Phòng Nhân sự') >= 0);
    bang('giữ số 0 vừa gõ sau khi chọn', m.g.document.getElementById('nscd_th').value, '0');
    bam(q(m.khung, '[data-nscdluu]')); await tick(); await tick();
    var du = JSON.parse(goiTen(m, 'cai_dat_luu')[0].ts.du_lieu);
    bang('ô trống là null, 0 là "0", tài khoản đã chọn', [du.ty_le_thu_viec, du.thang_thu_viec, du.tai_khoan_phong_nhan_su], [null, '0', 'pns@example.com']);
    // v787 (kế hoạch #731 phần 5): công tắc Phòng Nhân sự duyệt trên app, mặc định tắt; bật thì gửi 1,
    // chọn lại tài khoản không làm mất công tắc vừa bật.
    bang('mặc định tắt', du.pns_thao_tac, 0);
    bam(q(m.khung, '[data-nscdpns]')); await tick();
    bam(q(m.khung, '[data-nscdtk]')); await tick();
    bam(q(sheet(m), '[data-i="1"]')); await tick(); await tick();
    bam(q(m.khung, '[data-nscdluu]')); await tick(); await tick();
    bang('bật rồi chọn lại tài khoản vẫn gửi 1', JSON.parse(goiTen(m, 'cai_dat_luu')[1].ts.du_lieu).pns_thao_tac, 1);
    var n = dungMoi(['Stock User']);
    await n.g.scrNsCaiDat(); await tick();
    dung('người không có quyền thấy khoá', chu(n.khung).indexOf('chỉ mở cho Kế toán, giám đốc') >= 0);
    bang('không gọi máy chủ', n.goi.length, 0);
  });

  await ca('v728 phiếu mới: chọn Theo giờ thì ô đổi thành Lương giờ, giữ ô đã gõ; chọn nơi làm, hình thức, phân loại bằng chip rồi Đề xuất gửi đúng', async function () {
    var m = await mo(['VGB - Tuyển dụng'], kqMan('', { luu: 1, de_xuat: 1 }, { phieu: Object.assign({}, PHIEU, { cach_tinh_luong: 'Theo tháng', phan_loai: 'Chính thức' }) }));
    dung('ban đầu có ô lương tháng, không ô lương giờ', !!m.g.document.getElementById('ob_luong') && !m.g.document.getElementById('ob_luong_gio'));
    dung('chip Theo tháng đang chọn', q(m.khung, '[data-obctl="Theo tháng"]').hasAttribute('data-chipchon'));
    dung('nơi làm không có ô gõ tay', !m.g.document.getElementById('ob_noi_lam'));
    m.g.document.getElementById('ob_ngay_bat_dau').value = '2026-12-01';
    m.g.document.getElementById('ob_truong_bo_phan').value = 'Người phụ trách';
    bam(q(m.khung, '[data-obctl="Theo giờ"]')); await tick(); await tick();
    dung('đổi sang ô lương giờ', !!m.g.document.getElementById('ob_luong_gio') && !m.g.document.getElementById('ob_luong'));
    bang('giữ ngày đã gõ', m.g.document.getElementById('ob_ngay_bat_dau').value, '2026-12-01');
    dung('lương thử việc nói theo lương giờ', chu(m.khung).indexOf('Phần trăm lương giờ') >= 0);
    m.g.document.getElementById('ob_luong_gio').value = '30.000';
    bam(q(m.khung, '[data-obnl="Xưởng Mẫu"]')); await tick(); await tick();
    bam(q(m.khung, '[data-obht="Bán thời gian"]')); await tick(); await tick();
    bam(q(m.khung, '[data-obpl="Thực tập"]')); await tick(); await tick();
    bang('giữ lương giờ đã gõ sau khi vẽ lại', m.g.document.getElementById('ob_luong_gio').value, '30.000');
    bam(q(m.khung, '[data-obdexuat]')); await tick();
    var du = JSON.parse(goiTen(m, 'luu')[0].ts.du_lieu);
    bang('gửi đúng bốn mục và lương giờ', [du.cach_tinh_luong, du.luong_gio, du.noi_lam, du.hinh_thuc, du.phan_loai],
      ['Theo giờ', 30000, 'Xưởng Mẫu', 'Bán thời gian', 'Thực tập']);
  });

  await ca('v728 chip mới cao từ 44 điểm; phiếu chỉ đọc theo giờ hiện Lương giờ và phân loại; phiếu cũ (Thực tập ở ô hình thức, không cách tính) không tính là đã sửa', async function () {
    var m = await mo(['VGB - Tuyển dụng'], kqMan('', { luu: 1, de_xuat: 1 }));
    ['data-obnl', 'data-obht', 'data-obpl', 'data-obctl'].forEach(function (a) {
      var ds = m.khung.querySelectorAll('[' + a + ']');
      dung(a + ' có chip', ds.length >= 2);
      ds.forEach(function (x) { dung(a + ' cao 44', /min-height:44px/.test(x.getAttribute('style') || '')); });
    });
    var ph = Object.assign({}, PHIEU, { cach_tinh_luong: 'Theo giờ', luong_gio: 30000, luong_chinh_thuc: null, hinh_thuc: 'Bán thời gian', phan_loai: 'Thực tập' });
    var x = await mo(['VGB - Tuyển dụng'], kqMan('Đã gửi Phòng Nhân sự', {}, { phieu: ph }));
    var c = chu(x.khung);
    dung('chỉ đọc hiện lương giờ', c.indexOf('Lương giờ') >= 0 && c.indexOf('30.000 đ/giờ') >= 0 && c.indexOf('Lương chính thức') < 0);
    dung('chỉ đọc hiện phân loại và hình thức', c.indexOf('Thực tập') >= 0 && c.indexOf('Bán thời gian') >= 0);
    var cu = Object.assign({}, PHIEU, { hinh_thuc: 'Thực tập', ngay_bat_dau: '2026-12-01', luong_chinh_thuc: 7000000, truong_bo_phan: 'Người phụ trách' });
    bang('phiếu cũ mở lại không có mục đổi', x.g.obDoi(Object.assign({}, cu, { hinh_thuc: '', phan_loai: 'Thực tập', cach_tinh_luong: 'Theo tháng' }), cu), []);
    var k = await mo(['Accounts Manager'], kqMan('Chờ duyệt', { luu: 1, de_xuat: 1, duyet: 1, tra_lai: 1 }, { phieu: cu }));
    bam(q(k.khung, '[data-obduyet]')); await tick();
    bang('phiếu cũ duyệt được ngay, không bị chặn vì sửa', goiTen(k, 'duyet').length, 1);
  });

  await ca('v787 Codex #737: nút Gửi lại email mời theo cờ gui_lai_moi (Phòng Nhân sự chỉ xem thì không có nút)', async function () {
    var hs = { ma: 'HSNS-26-12-0001', tt: 'Chưa gửi', nhan: ['Chưa gửi', 'y'], xong: 1, tong: 5, email_tt: 'loi' };
    var m = await mo(['VGB - Phòng Nhân sự'], kqMan('Phòng Nhân sự đã duyệt', {}, { ho_so: hs, gui_lai_moi: 0 }));
    dung('vẫn thấy chip email lỗi', chu(q(m.khung, '[data-obhoso]')).indexOf('Email mời chưa gửi được') >= 0);
    dung('chỉ xem: không có nút gửi lại', !q(m.khung, '[data-obmoi]'));
    m = await mo(['Accounts Manager'], kqMan('Phòng Nhân sự đã duyệt', {}, { ho_so: hs, gui_lai_moi: 1 }));
    bam(q(m.khung, '[data-obmoi]')); await tick(); await tick();
    bang('được thao tác: bấm gọi gửi lại', m.goi.filter(function (x) { return x.duong === 'vagabond.ho_so_nhan_su.gui_lai_thu_moi'; }).map(function (x) { return x.ts.ma; }), ['HSNS-26-12-0001']);
  });

  await ca('v824 ngày hợp đồng trên app trùng máy chủ trên cùng bảng (đọc từ thu_onboard_824.py)', async function () {
    var m = dungMoi(['VGB - Tuyển dụng']);
    dung('đọc được bảng', BANG_HD.length >= 8);
    BANG_HD.forEach(function (x) {
      bang(x[0] + ' ' + x[1] + ' tháng ' + x[2] + ': bắt đầu', m.g.obBatDauHd(x[0], x[1]), x[3]);
      bang(x[0] + ' ' + x[1] + ' tháng ' + x[2] + ': ngày cuối', m.g.obHetHd(x[0], x[1], x[2]), x[4]);
    });
    console.log('  bang ngay hop dong ' + BANG_HD.length + ' dong');
  });

  await ca('v824 Không thử việc: ẩn ô lương thử việc, câu hưởng 100%; chọn Thời hạn hợp đồng bằng chip thấy ngày, gõ ngày đổi theo; Đề xuất gửi thời hạn', async function () {
    var m = await mo(['VGB - Tuyển dụng'], kqMan('', { luu: 1, de_xuat: 1 }));
    dung('2 tháng: có ô lương thử việc', !!m.g.document.getElementById('ob_ty_le'));
    dung('chưa chọn thời hạn thì nói rõ', chu(q(m.khung, '[data-obhdngay]')).indexOf('Chưa chọn thời hạn hợp đồng') >= 0);
    m.g.document.getElementById('ob_ngay_bat_dau').value = '2026-12-16';
    bam(q(m.khung, '[data-obthang="0"]')); await tick(); await tick();
    dung('Không: ẩn ô lương thử việc', !m.g.document.getElementById('ob_ty_le'));
    dung('Không: câu 100%', chu(q(m.khung, '[data-obhet]')).indexOf('hưởng 100% lương') >= 0);
    bam(q(m.khung, '[data-obhd="6 tháng"]')); await tick(); await tick();
    bang('6 tháng có ngày', chu(q(m.khung, '[data-obhdngay]')), '6 tháng, hợp đồng từ 16/12/2026 tới 15/06/2027.');
    dung('chip không xác định thời hạn ghi ngắn', chu(q(m.khung, '[data-obhd="Không xác định thời hạn"]')) === 'Không thời hạn');
    m.khung.querySelectorAll('[data-obhd]').forEach(function (x) { dung('chip thời hạn cao 44', /min-height:44px/.test(x.getAttribute('style') || '')); });
    var o = m.g.document.getElementById('ob_ngay_bat_dau');
    o.value = '2027-01-01';
    o.dispatchEvent(dg.suKien('input', {}, o)); await tick();
    bang('gõ ngày khác thì câu đổi theo', chu(q(m.khung, '[data-obhdngay]')), '6 tháng, hợp đồng từ 01/01/2027 tới 30/06/2027.');
    m.g.document.getElementById('ob_truong_bo_phan').value = 'Người phụ trách';
    m.g.document.getElementById('ob_luong').value = '7.000.000';
    bam(q(m.khung, '[data-obdexuat]')); await tick();
    var du = JSON.parse(goiTen(m, 'luu')[0].ts.du_lieu);
    bang('gửi thời hạn và 0 tháng', [du.thoi_han_hd, du.thang_thu_viec], ['6 tháng', 0]);
  });

  await ca('v824 phiếu cũ 0 tháng còn ghi 85%: mở lại không tính là sửa, Duyệt được; chỉ đọc ghi Không thử việc, hưởng 100% và thời hạn hợp đồng', async function () {
    var cu = Object.assign({}, PHIEU, { thang_thu_viec: 0, ty_le_thu_viec: 85, ngay_bat_dau: '2026-12-16', luong_chinh_thuc: 7000000, truong_bo_phan: 'Người phụ trách' });
    var k = await mo(['Accounts Manager'], kqMan('Chờ duyệt', { luu: 1, de_xuat: 1, duyet: 1, tra_lai: 1 }, { phieu: Object.assign({}, cu, { ty_le_thu_viec: 100 }) }));
    bang('bản tay 85, máy chủ 100, 0 tháng: không đổi', k.g.obDoi(cu, Object.assign({}, cu, { ty_le_thu_viec: 100 })), []);
    bang('2 tháng đổi tỷ lệ vẫn là đổi', k.g.obDoi(Object.assign({}, cu, { thang_thu_viec: 2, ty_le_thu_viec: 90 }), Object.assign({}, cu, { thang_thu_viec: 2 })), ['ty_le_thu_viec']);
    bam(q(k.khung, '[data-obduyet]')); await tick();
    bang('Duyệt gọi máy chủ', goiTen(k, 'duyet').length, 1);
    var x = await mo(['VGB - Tuyển dụng'], kqMan('Đã gửi Phòng Nhân sự', {}, { phieu: Object.assign({}, cu, { thoi_han_hd: '12 tháng' }) }));
    var c = chu(x.khung);
    dung('chỉ đọc: Không thử việc, hưởng 100%', c.indexOf('Không thử việc, hưởng 100%') >= 0 && c.indexOf('85') < 0);
    dung('chỉ đọc: thời hạn hợp đồng có ngày', c.indexOf('12 tháng, hợp đồng từ 16/12/2026 tới 15/12/2027') >= 0);
  });

  await ca('v888 câu bảo hiểm xã hội trên app trùng máy chủ trên cùng bảng (đọc từ thu_onboard_888.py)', async function () {
    var m = dungMoi(['VGB - Tuyển dụng']);
    dung('đọc được bảng', BANG_BHXH.length >= 6);
    BANG_BHXH.forEach(function (x) { bang(x[0] + ' ' + x[1] + ' ' + x[2], m.g.obCauBhxh({ ngay_bat_dau: x[0], thang_thu_viec: x[1], phan_loai: x[2] }), x[3]); });
    console.log('  bang bhxh ' + BANG_BHXH.length + ' dong');
  });

  await ca('v997 bộ phận đã khai chức danh thì chọn trong danh sách, không gõ; đổi bộ phận thì xoá chức danh không thuộc bộ phận mới; bộ phận chưa khai thì gõ như cũ', async function () {
    var kq = Object.assign(kqMan('', { luu: 1, de_xuat: 1 }), { chuc_danh_bo_phan: { 'Văn phòng - VGB': ['Kế toán viên', 'Thủ quỹ'] } });
    var m = await mo(['VGB - Tuyển dụng'], kq);
    m.g.document.getElementById('ob_chuc_danh').value = 'Nhân viên giao hàng';
    bam(q(m.khung, '[data-obbp]')); await tick(); await tick();
    bam(sheet(m).querySelectorAll('.shi')[1]); await tick(); await tick();
    bang('không còn ô gõ, chức danh cũ bị xoá', [!!m.g.document.getElementById('ob_chuc_danh'), m.g.obTay.chuc_danh], [false, '']);
    dung('mời chọn', chu(q(m.khung, '[data-obcv]')).indexOf('Chọn chức danh') >= 0);
    bam(q(m.khung, '[data-obcv]')); await tick();
    bang('đúng chức danh của bộ phận', sheet(m).querySelectorAll('.shi').length, 2);
    bam(sheet(m).querySelectorAll('.shi')[1]); await tick(); await tick();
    dung('hiện chức danh đã chọn', chu(q(m.khung, '[data-obcv]')).indexOf('Thủ quỹ') >= 0);
    bam(q(m.khung, '[data-obluu]')); await tick(); await tick();
    bang('gửi chức danh đã chọn', JSON.parse(goiTen(m, 'luu')[0].ts.du_lieu).chuc_danh, 'Thủ quỹ');
    var cu = await mo(['VGB - Tuyển dụng'], Object.assign(kqMan('Nháp', { luu: 1, de_xuat: 1 }), { phieu: Object.assign({}, PHIEU, { bo_phan: 'Văn phòng - VGB', chuc_danh: 'Tên cũ' }),
      chuc_danh_bo_phan: { 'Văn phòng - VGB': ['Kế toán viên'] } }));
    dung('phiếu cũ ghi tên ngoài danh sách: báo chọn lại', chu(cu.khung).indexOf('Đang ghi Tên cũ, chưa có trong bộ phận này') >= 0);
  });

  await ca('v888 phiếu mới: gõ chức danh, chọn bộ phận thì điền giờ chuẩn và ngày nghỉ của bộ phận, chip ngày nghỉ, BHXH theo ngày gõ; Đề xuất gửi đủ ba ô', async function () {
    var m = await mo(['VGB - Tuyển dụng'], kqMan('', { luu: 1, de_xuat: 1 }));
    dung('có ô chức danh', !!m.g.document.getElementById('ob_chuc_danh'));
    bang('ô giờ trống khi bộ phận chưa có phiếu', m.g.document.getElementById('ob_gio_chuan').value, '');
    m.g.document.getElementById('ob_chuc_danh').value = 'Nhân viên kế toán';
    bam(q(m.khung, '[data-obbp]')); await tick(); await tick();
    bam(sheet(m).querySelectorAll('.shi')[1]); await tick(); await tick();
    dung('bộ phận đổi', chu(q(m.khung, '[data-obbp]')).indexOf('Văn phòng') >= 0);
    bang('giờ chuẩn của bộ phận', m.g.document.getElementById('ob_gio_chuan').value, '44');
    bang('ngày nghỉ của bộ phận', m.g.obTay.ngay_nghi, 'Nghỉ thứ 7 và CN');
    bang('giữ chức danh vừa gõ sau khi vẽ lại', m.g.document.getElementById('ob_chuc_danh').value, 'Nhân viên kế toán');
    /* Codex #852: đổi sang bộ phận chưa có lịch thì xoá giờ, ngày nghỉ của bộ phận trước. */
    bam(q(m.khung, '[data-obbp]')); await tick(); await tick();
    bam(sheet(m).querySelectorAll('.shi')[0]); await tick(); await tick();
    bang('đổi sang bộ phận chưa có lịch: giờ trống', [m.g.document.getElementById('ob_gio_chuan').value, m.g.obTay.ngay_nghi], ['', '']);
    bam(q(m.khung, '[data-obbp]')); await tick(); await tick();
    bam(sheet(m).querySelectorAll('.shi')[0]); await tick(); await tick();
    bam(q(m.khung, '[data-obnn="Nghỉ xoay ca"]')); await tick(); await tick();
    m.g.document.getElementById('ob_gio_chuan').value = '40';
    bam(q(m.khung, '[data-obbp]')); await tick(); await tick();
    bam(sheet(m).querySelectorAll('.shi')[0]); await tick(); await tick();
    bang('chọn lại đúng bộ phận đang chọn: giữ giờ đã sửa', [m.g.document.getElementById('ob_gio_chuan').value, m.g.obTay.ngay_nghi], ['40', 'Nghỉ xoay ca']);
    bam(q(m.khung, '[data-obbp]')); await tick(); await tick();
    bam(sheet(m).querySelectorAll('.shi')[1]); await tick(); await tick();
    bang('quay lại Văn phòng: lịch của Văn phòng', [m.g.document.getElementById('ob_gio_chuan').value, m.g.obTay.ngay_nghi], ['44', 'Nghỉ thứ 7 và CN']);
    m.khung.querySelectorAll('[data-obnn]').forEach(function (x) { dung('chip ngày nghỉ cao 44', /min-height:44px/.test(x.getAttribute('style') || '')); });
    bam(q(m.khung, '[data-obnn="Nghỉ chủ nhật"]')); await tick(); await tick();
    var o = m.g.document.getElementById('ob_ngay_bat_dau');
    o.value = '2026-12-01'; o.dispatchEvent(dg.suKien('input', {}, o)); await tick();
    bang('BHXH theo ngày gõ, có thử việc 2 tháng', chu(q(m.khung, '[data-obbhxh]')), 'Đóng từ tháng 02/2027, tháng đầu của hợp đồng lao động');
    var g = m.g.document.getElementById('ob_gio_chuan'); g.value = '40,5';
    m.g.document.getElementById('ob_truong_bo_phan').value = 'Người phụ trách';
    m.g.document.getElementById('ob_luong').value = '9.000.000';
    bam(q(m.khung, '[data-obdexuat]')); await tick();
    var du = JSON.parse(goiTen(m, 'luu')[0].ts.du_lieu);
    bang('gửi ba ô mới', [du.chuc_danh, du.gio_chuan_tuan, du.ngay_nghi, du.bo_phan], ['Nhân viên kế toán', 40.5, 'Nghỉ chủ nhật', 'Văn phòng - VGB']);
  });

  await ca('v888 thực tập: nhãn Thời hạn thực tập, BHXH không đóng; chỉ đọc ghi chức danh, giờ làm, bảo hiểm', async function () {
    var m = await mo(['VGB - Tuyển dụng'], kqMan('', { luu: 1, de_xuat: 1 }, { phieu: Object.assign({}, PHIEU, { phan_loai: 'Thực tập', ngay_bat_dau: '2026-12-16' }) }));
    dung('nhãn thời hạn thực tập', chu(m.khung).indexOf('Thời hạn thực tập') >= 0 && chu(m.khung).indexOf('Thời hạn hợp đồng') < 0);
    bang('BHXH thực tập', chu(q(m.khung, '[data-obbhxh]')), 'Không đóng, thực tập sinh ký thoả thuận thực tập');
    bam(q(m.khung, '[data-obhd="3 tháng"]')); await tick(); await tick();
    dung('câu thời hạn ghi thoả thuận thực tập', chu(q(m.khung, '[data-obhdngay]')).indexOf('thoả thuận thực tập sau thử việc') >= 0);
    var ph = Object.assign({}, PHIEU, { ngay_bat_dau: '2026-12-16', thang_thu_viec: 0, thoi_han_hd: '12 tháng', chuc_danh: 'Nhân viên giao hàng', gio_chuan_tuan: 48, ngay_nghi: 'Nghỉ xoay ca' });
    var x = await mo(['VGB - Tuyển dụng'], kqMan('Đã gửi Phòng Nhân sự', {}, { phieu: ph }));
    var c = chu(x.khung);
    dung('chỉ đọc có chức danh', c.indexOf('Nhân viên giao hàng') >= 0);
    dung('chỉ đọc có giờ làm', c.indexOf('48 giờ một tuần, nghỉ một ngày theo ca xoay') >= 0);
    dung('chỉ đọc có BHXH', c.indexOf('Đóng từ tháng 12/2026') >= 0);
    var cu = await mo(['VGB - Tuyển dụng'], kqMan('Đã gửi Phòng Nhân sự', {}, { phieu: Object.assign({}, PHIEU) }));
    dung('phiếu cũ không có ô mới: ghi Chưa có, không lỗi', chu(cu.khung).indexOf('Giờ làm') >= 0);
    bang('phiếu cũ mở lại không tính là sửa', cu.g.obDoi(Object.assign({}, PHIEU, { chuc_danh: '', ngay_nghi: '' }), PHIEU), []);
    bang('sửa chức danh, giờ, ngày nghỉ là sửa (chặn Duyệt số cũ)', cu.g.obDoi(Object.assign({}, ph, { chuc_danh: 'Baker', gio_chuan_tuan: 44, ngay_nghi: 'Nghỉ chủ nhật' }), ph), ['chuc_danh', 'gio_chuan_tuan', 'ngay_nghi']);
  });

  await ca('B2b4 bộ chọn nhận việc nhớ riêng trong phiên, không làm hỏng dữ liệu Tuyển dụng', async function () {
    var m = await mo(['VGB - Tuyển dụng'], kqMan('', { luu: 1, de_xuat: 1 }));
    var cu = { vi_tri: [{ name: 'VT-THU' }], hinh_thuc: ['Toàn thời gian'], bo_phan: [] };
    m.g.tdKq = cu;
    for (var i = 0; i < 2; i++) {
      bam(q(m.khung, '[data-obbp]')); await tick(); await tick();
      bam(sheet(m).querySelectorAll('.shi')[0]); await tick(); await tick();
      dung('dữ liệu tuyển dụng giữ nguyên', m.g.tdKq === cu);
    }
    bang('đọc bộ chọn đúng một lần', m.goi.filter(function (x) { return x.duong === 'vagabond.tuyen_dung.bo_phan_onboard'; }).length, 1);
  });

  console.log('v699 Onboard app: ' + ket.dat + ' ca dat, ' + ket.hong + ' ca hong');
  if (ket.hong) process.exit(1);
})();
