/* Ca kiểm HÀNH VI v702: đánh giá thử việc (84-thu-viec.js), ô Nhân viên (85-nhan-vien.js)
 * và nút onboard trên thẻ ứng viên (60-tuyen-dung.js).
 *
 * Nạp THẬT các phần đó cùng hàm nền chúng gọi vào DOM giả. Khung giả dựng thanh đáy (.vf)
 * là ANH EM của thân màn như app thật. Máy chủ giả trả đúng hình dạng thu_viec.xem, mo, luu,
 * nhan_vien. Mỗi ca bấm đúng chuỗi thao tác của trưởng bộ phận, Kế toán và Phòng Nhân sự.
 * Dữ liệu trong ca là dữ liệu giả.
 *
 * Chạy:  node vagabond/khung/kiem_thu/hanh_vi/thu_viec_702.js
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
var TD = doc('60-tuyen-dung.js'), OB = doc('82-onboard.js'), TV = doc('84-thu-viec.js'), NV = doc('85-nhan-vien.js') + '\n' + doc('94-nhan-su-them.js');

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
var HAM = ['h', 'money', 'vgbChuan', 'vgbKhop', 'sheet', 'confirmSheet', 'promptSheet'].map(function (t) { return layHam(NEN, t); })
  .concat([layHam(POS, 'posChipNut'), layHam(KM, 'kmHangChip'), layHam(KHO, 'errMsg')]).join('\n');

var TC = ['Chuyên môn, tay nghề', 'Chuyên cần, đúng giờ', 'Tuân thủ quy trình, vệ sinh an toàn thực phẩm', 'Thái độ, tinh thần học hỏi', 'Phối hợp với đồng đội'];
var THANG = { 1: 'Chưa đạt', 2: 'Cần cố gắng', 3: 'Đạt', 4: 'Tốt', 5: 'Rất tốt' };
function phieu(them) {
  return Object.assign({ ho_ten: 'Lê Văn Mẫu', bo_phan: 'BEP-GIA', ten_bo_phan: 'Bếp bánh', truong_bo_phan: 'Bếp trưởng',
    ngay_bat_dau: '2026-12-01', het_thu_viec: '2027-01-31', ket_qua: '', ngay_chinh_thuc: '2027-02-01', ngay_lam_cuoi: null,
    luong_chinh_thuc: 7500000, ten_phu_cap: '', phu_cap: null, thoi_han_hd: 'Theo Phòng Nhân sự', nhan_xet: '',
    diem: TC.map(function (t) { return { ten: t, diem: null }; }) }, them || {});
}
function kq(tt, quyen, them) {
  var q = Object.assign({ luu: 0, gui_duyet: 0, duyet: 0, tra_lai: 0, gui: 0, pns_xong: 0, pns_tra_lai: 0 }, quyen || {});
  return Object.assign({ ma: 'DGTV-27-01-0001', onboard: 'OB-26-11-0001', trang_thai: tt, nhan: [tt, 'y'], han: ['sap_han', 'Còn 3 ngày hết thử việc (31/01/2027)'],
    ban_luu: 3, nguoi_danh_gia: 'Bếp trưởng', phieu: phieu(), diem_tb: null, thang_diem: THANG,
    thoi_han_chon: ['Theo Phòng Nhân sự', '12 tháng', '24 tháng', '36 tháng', 'Không xác định thời hạn'], quyen: q,
    ghi_nhan_thay: 1, co_email_pns: 1, email_pns: ['nhansu@example.com'], email_tt: '', gui_lan: 0, ly_do_tra_lai: '', tra_lai_boi: '',
    xem_truoc: { tieu_de: '', than: '' }, nhat_ky: [] }, them || {});
}
var TRA = null, MOI = null, NVKQ = null;

function dungMoi(vai) {
  var tai = dg.taiLieuGia();
  var khung = new dg.ElementGia('div');
  khung.parentNode = tai.body; tai.body.children.push(khung);
  var chan = new dg.ElementGia('div');
  chan.setAttribute('class', 'vf'); chan.parentNode = tai.body; tai.body.children.push(chan);
  var goi = [], toastDs = [], diDen = [];
  var that = {
    document: tai, console: console, Math: Math, JSON: JSON, String: String, Array: Array, Object: Object, RegExp: RegExp,
    Promise: Promise, Number: Number, Date: Date, setTimeout: setTimeout, clearTimeout: clearTimeout, isNaN: isNaN, encodeURIComponent: encodeURIComponent,
    S: { roles: vai, stack: [] }, frappe: { csrf_token: 'tk' },
    hasRole: function (r) { return vai.indexOf(r) >= 0; },
    frame: function (t, html, opt) {
      khung.innerHTML = html; khung._nghe = {}; khung.onclick = null; khung.oninput = null; that._t = t;
      chan.innerHTML = (opt && opt.footer) || ''; chan._nghe = {}; chan.onclick = null;
      return khung;
    },
    go: function (fn) { return fn(); },
    busy: function () {},
    toast: function (m) { toastDs.push(m); },
    navigator: { clipboard: { writeText: function () { return Promise.resolve(); } } },
    api: function (duong, ts) {
      goi.push({ duong: duong, ts: ts });
      if (duong === 'vagabond.thu_viec.nhan_vien') return Promise.resolve(JSON.parse(JSON.stringify(NVKQ)));
      if (duong === 'vagabond.thu_viec.xem' || duong === 'vagabond.thu_viec.mo') return Promise.resolve(JSON.parse(JSON.stringify(TRA)));
      return Promise.resolve(JSON.parse(JSON.stringify(MOI || TRA)));
    }
  };
  that.window = that;
  require('./loc_gon_that.js')(that);
  require('./quyen_o_that.cjs')(that);
  vm.runInNewContext(HAM, that, { filename: 'ham-nen.js' });
  vm.runInNewContext(TD, that, { filename: '60-tuyen-dung.js' });
  vm.runInNewContext(OB, that, { filename: '82-onboard.js' });
  vm.runInNewContext(TV, that, { filename: '84-thu-viec.js' });
  vm.runInNewContext(NV, that, { filename: '85-nhan-vien.js' });
  /* Màn khác mà các màn này mở: ghi lại để ca kiểm biết đã mở đúng màn với đúng mã. */
  that.scrObPhieu = function (uv, ma) { diDen.push(['onboard', uv || '', ma || '']); };
  that.scrHsns = function (ma) { diDen.push(['ho_so', ma || '']); };
  return { g: that, tai: tai, khung: khung, chan: chan, goi: goi, toast: toastDs, di: diDen };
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
function sheet(m) { var ds = m.tai.body.children.filter(function (x) { return x !== m.khung && x !== m.chan; }); return ds.length ? ds[ds.length - 1] : null; }
function bam(el) { if (!el) throw new Error('khong co nut de bam'); el.dispatchEvent(dg.suKien('click', {}, el)); }
function q(m, chon) { return m.khung.querySelectorAll(chon)[0] || m.chan.querySelectorAll(chon)[0]; }
function go(m, el, v) { el.value = v; el.dispatchEvent(dg.suKien('input', {}, el)); }
function goiTen(m, t) { return m.goi.filter(function (x) { return x.duong === 'vagabond.thu_viec.' + t; }); }
async function mo(vai, k) { TRA = k; MOI = null; var m = dungMoi(vai); await m.g.scrDgtv(k.ma); await tick(); return m; }
async function dongY(m) { await tick(); var s = sheet(m); dung('có hộp hỏi lại', !!s); bam(s.querySelectorAll('[data-y]')[0]); await tick(); await tick(); }
function chamHet(m, so) { so.forEach(function (d, i) { bam(q(m, '[data-dgdiem="' + i + ':' + d + '"]')); }); }

(async function () {
  await ca('điểm trung bình trên app trùng máy chủ (thu_viec.diem_tb)', async function () {
    var m = dungMoi([]);
    /* Codex #636: bảng đủ các trung bình lẻ nửa (3,25; 3,125; 2,5...) với 1 tới 8 tiêu chí. */
    var bangTb = [[4, 4, 3, 5, 4], [5], [1, 2], [3, 3, 4], [3, 3, 3, 4], [3, 3, 3, 3, 3, 3, 3, 4], [2, 3], [4, 4, 4, 5], [1, 1, 1, 2, 2, 2, 2, 2]];
    for (var n = 1; n <= 8; n++) for (var k = 0; k <= n; k++) {
      var d0 = []; for (var i = 0; i < n; i++) d0.push(i < k ? 4 : 3); bangTb.push(d0);
      var d1 = []; for (var j = 0; j < n; j++) d1.push(j < k ? 5 : 2); bangTb.push(d1);
    }
    bangTb.forEach(function (d) {
      var v = m.g.dgTb(d.map(function (x, i) { return { ten: TC[i], diem: x }; }));
      console.log('  tb ' + d.join(',') + ' = ' + v.toFixed(1));
    });
    bang('chưa chấm', m.g.dgTb([{ ten: 'a', diem: null }]), null);
  });

  await ca('trưởng bộ phận mở phiếu: 5 tiêu chí, Lưu nháp và Gửi duyệt ở thanh đáy; còn thiếu điểm thì báo, không gọi máy chủ', async function () {
    var m = await mo(['Bếp trưởng'], kq('Chờ đánh giá', { luu: 1, gui_duyet: 1 }));
    bang('tiêu đề', m.g._t, 'Đánh giá thử việc');
    bang('5 tiêu chí x 5 chip', m.khung.querySelectorAll('[data-dgdiem]').length, 25);
    dung('Gửi duyệt ở thanh đáy', !m.khung.querySelectorAll('[data-dggui]')[0] && !!m.chan.querySelectorAll('[data-dggui]')[0]);
    dung('có Lưu nháp', !!m.chan.querySelectorAll('[data-dgluu]')[0]);
    dung('có câu hạn', chu(m.khung).indexOf('Còn 3 ngày hết thử việc') >= 0);
    bam(q(m, '[data-dggui]')); await tick();
    bang('không gọi máy chủ', goiTen(m, 'luu').length, 0);
    dung('báo còn chưa chấm', m.toast.join(' ').indexOf('Còn chưa chấm') >= 0);
  });

  await ca('chấm đủ, chọn Đạt, sửa lương, chọn thời hạn rồi Gửi duyệt: gửi đúng điểm theo tên tiêu chí, kết quả, ngày, lương', async function () {
    var m = await mo(['Bếp trưởng'], kq('Chờ đánh giá', { luu: 1, gui_duyet: 1 }));
    go(m, q(m, '#dg_nhan_xet'), 'Làm nhanh, cẩn thận');
    chamHet(m, [4, 4, 3, 5, 4]);
    bang('nhận xét còn sau khi bấm chip điểm', q(m, '#dg_nhan_xet').value, 'Làm nhanh, cẩn thận');
    dung('chữ của điểm', chu(m.khung).indexOf('5 · Rất tốt') >= 0);
    dung('điểm trung bình', chu(m.khung).indexOf('4 / 5') >= 0);
    bam(q(m, '[data-dgkq="Đạt"]'));
    bang('lương điền sẵn', q(m, '#dg_luong').value, (7500000).toLocaleString('vi-VN'));
    go(m, q(m, '#dg_luong'), '8.000.000');
    bam(q(m, '[data-dgth="12 tháng"]'));
    bang('lương vừa gõ còn sau khi chọn thời hạn', q(m, '#dg_luong').value, '8.000.000');
    bam(q(m, '[data-dggui]')); await tick(); await tick();
    var g = goiTen(m, 'luu');
    bang('gọi một lần', g.length, 1);
    bang('gửi duyệt', g[0].ts.gui, 1);
    bang('kèm bản lưu', g[0].ts.ban_luu, 3);
    var d = JSON.parse(g[0].ts.du_lieu);
    bang('điểm theo tên', d.diem.map(function (x) { return [x.ten, x.diem]; }), TC.map(function (t, i) { return [t, [4, 4, 3, 5, 4][i]]; }));
    bang('kết quả, ngày, lương, thời hạn, nhận xét', [d.ket_qua, d.ngay_chinh_thuc, d.luong_chinh_thuc, d.thoi_han_hd, d.nhan_xet],
      ['Đạt', '2027-02-01', 8000000, '12 tháng', 'Làm nhanh, cẩn thận']);
  });

  await ca('Không đạt có tiêu chí 2 điểm: chưa ghi nhận xét thì báo; ghi rồi gửi, ngày làm cuối mặc định ngày hết thử việc', async function () {
    var m = await mo(['Bếp trưởng'], kq('Chờ đánh giá', { luu: 1, gui_duyet: 1 }));
    chamHet(m, [2, 3, 2, 3, 3]);
    bam(q(m, '[data-dgkq="Không đạt"]'));
    bang('ngày làm cuối mặc định', q(m, '#dg_ngay_cuoi').value, '2027-01-31');
    dung('không còn ô lương', !q(m, '#dg_luong'));
    bam(q(m, '[data-dggui]')); await tick();
    bang('chưa gọi', goiTen(m, 'luu').length, 0);
    dung('báo cần nhận xét', m.toast.join(' ').indexOf('nhận xét') >= 0);
    go(m, q(m, '#dg_nhan_xet'), 'Chưa theo kịp quy trình bếp');
    bam(q(m, '[data-dggui]')); await tick(); await tick();
    var d = JSON.parse(goiTen(m, 'luu')[0].ts.du_lieu);
    bang('gửi Không đạt', [d.ket_qua, d.ngay_lam_cuoi, d.nhan_xet], ['Không đạt', '2027-01-31', 'Chưa theo kịp quy trình bếp']);
  });

  await ca('Lưu nháp giữ ô đang gõ và gửi gui = 0', async function () {
    var m = await mo(['Bếp trưởng'], kq('Chờ đánh giá', { luu: 1, gui_duyet: 1 }));
    bam(q(m, '[data-dgdiem="0:5"]'));
    go(m, q(m, '#dg_nhan_xet'), 'Đang theo dõi');
    bam(q(m, '[data-dgluu]')); await tick(); await tick();
    var g = goiTen(m, 'luu')[0];
    bang('lưu nháp', g.ts.gui, 0);
    var d = JSON.parse(g.ts.du_lieu);
    bang('điểm và nhận xét', [d.diem[0].diem, d.diem[1].diem, d.nhan_xet], [5, null, 'Đang theo dõi']);
  });

  await ca('Kế toán ở Chờ duyệt: chỉ xem, không bấm được điểm; Trả lại hỏi lý do rồi gửi; Duyệt gọi đúng phiếu', async function () {
    var p = phieu({ ket_qua: 'Đạt', nhan_xet: 'Ổn', diem: TC.map(function (t) { return { ten: t, diem: 4 }; }) });
    var m = await mo(['Accounts Manager'], kq('Chờ duyệt', { duyet: 1, tra_lai: 1 }, { phieu: p }));
    bang('không có chip điểm bấm được', m.khung.querySelectorAll('[data-dgdiem]').length, 0);
    bang('mỗi tiêu chí một dòng xem', m.khung.querySelectorAll('[data-dgxem]').length, 5);
    dung('dòng xem có điểm và chữ', chu(m.khung.querySelectorAll('[data-dgxem="0"]')[0]).indexOf('4 · Tốt') >= 0);
    dung('thấy kết quả', chu(m.khung).indexOf('Kết quả thử việc') >= 0);
    dung('không có Lưu nháp', !q(m, '[data-dgluu]'));
    bam(q(m, '[data-dgtralai]')); await tick();
    var s = sheet(m); dung('có hộp lý do', !!s);
    var o = s.querySelectorAll('textarea')[0] || s.querySelectorAll('input')[0];
    o.value = 'Chưa ghi thời hạn hợp đồng';
    bam(s.querySelectorAll('[data-y]')[0] || s.querySelectorAll('button').filter(function (b) { return chu(b).indexOf('Huỷ') < 0; }).pop()); await tick(); await tick();
    var g = goiTen(m, 'tra_lai');
    bang('trả lại đúng lý do', [g.length, g[0] && g[0].ts.ly_do, g[0] && g[0].ts.ma], [1, 'Chưa ghi thời hạn hợp đồng', 'DGTV-27-01-0001']);
    m = await mo(['Accounts Manager'], kq('Chờ duyệt', { duyet: 1, tra_lai: 1 }, { phieu: p }));
    bam(q(m, '[data-dgduyet]')); await tick(); await tick();
    bang('duyệt kèm bản lưu', [goiTen(m, 'duyet').length, goiTen(m, 'duyet')[0].ts.ban_luu], [1, 3]);
  });

  await ca('Đã duyệt: thấy email xem trước (không có điểm), Gửi Phòng Nhân sự hỏi lại rồi gửi; huỷ thì không gửi', async function () {
    var p = phieu({ ket_qua: 'Đạt', diem: TC.map(function (t) { return { ten: t, diem: 4 }; }) });
    var x = kq('Đã duyệt', { gui: 1 }, { phieu: p, xem_truoc: { tieu_de: 'Ký hợp đồng chính thức: Lê Văn Mẫu, từ 01/02/2027', than: 'Kính gửi Phòng Nhân sự\n4. Kết quả thử việc: Đạt' } });
    var m = await mo(['Accounts Manager'], x);
    dung('có khung email', !!q(m, '[data-dgmail]'));
    dung('ghi rõ email không có điểm', chu(m.khung).indexOf('không gửi điểm') >= 0);
    bam(q(m, '[data-dgpns]')); await tick();
    var s = sheet(m); bam(s.querySelectorAll('[data-n]')[0] || s.querySelectorAll('.x')[0]); await tick();
    bang('huỷ thì không gửi', goiTen(m, 'gui').length, 0);
    bam(q(m, '[data-dgpns]')); await dongY(m);
    bang('gửi một lần', goiTen(m, 'gui').length, 1);
  });

  await ca('chưa có tài khoản Phòng Nhân sự: Kế toán bấm Ghi nhận đã ký hợp đồng, hỏi lại có ngày chính thức rồi gọi pns_xong', async function () {
    var p = phieu({ ket_qua: 'Đạt', diem: TC.map(function (t) { return { ten: t, diem: 4 }; }) });
    var m = await mo(['Accounts Manager'], kq('Đã gửi Phòng Nhân sự', { pns_xong: 1, pns_tra_lai: 1 }, { phieu: p }));
    var n = q(m, '[data-dgxong]');
    bang('chữ nút', chu(n).trim(), 'Ghi nhận đã ký hợp đồng');
    bam(n); await tick();
    dung('hỏi lại có ngày chính thức', chu(sheet(m)).indexOf('01/02/2027') >= 0);
    bam(sheet(m).querySelectorAll('[data-y]')[0]); await tick(); await tick();
    bang('gọi xác nhận', goiTen(m, 'pns_xong').length, 1);
  });

  await ca('người chấm mở phiếu Chờ duyệt: bấm Sửa đánh giá thì sửa được, nút Gửi duyệt lại hỏi lại trước khi gửi', async function () {
    var p = phieu({ ket_qua: 'Đạt', nhan_xet: 'Ổn', diem: TC.map(function (t) { return { ten: t, diem: 4 }; }) });
    var m = await mo(['Bếp trưởng'], kq('Chờ duyệt', { gui_duyet: 1 }, { phieu: p }));
    bang('chưa sửa được', m.khung.querySelectorAll('[data-dgdiem]').length, 0);
    bam(q(m, '[data-dgsualai]'));
    bang('sửa được', m.khung.querySelectorAll('[data-dgdiem]').length, 25);
    bam(q(m, '[data-dgdiem="1:5"]'));
    var n = q(m, '[data-dggui]');
    bang('chữ nút', chu(n).trim(), 'Gửi duyệt lại');
    dung('không có Lưu nháp ở phiếu đã gửi duyệt', !q(m, '[data-dgluu]'));
    bam(n); await dongY(m);
    var d = JSON.parse(goiTen(m, 'luu')[0].ts.du_lieu);
    bang('điểm mới', d.diem[1].diem, 5);
  });

  await ca('máy chủ báo phiếu vừa đổi ở máy khác thì báo và vẽ bản mới', async function () {
    var m = await mo(['Bếp trưởng'], kq('Chờ đánh giá', { luu: 1, gui_duyet: 1 }));
    MOI = kq('Chờ duyệt', {}, { xung_dot: 1, ban_luu: 7 });
    bam(q(m, '[data-dgluu]')); await tick(); await tick();
    dung('báo bản mới', m.toast.join(' ').indexOf('người khác cập nhật') >= 0);
    bang('vẽ bản mới', m.khung.querySelectorAll('[data-dgdiem]').length, 0);
  });

  /* ---------- ô Nhân viên ---------- */
  var HN = '2027-01-28';
  function nv(ten, nhom, them) {
    return Object.assign({ k: 'HSNS-' + ten, ho_ten: ten, bo_phan: 'BEP-GIA', ten_bo_phan: 'Bếp bánh', ngay_vao: '2026-12-01', het_thu_viec: '2027-01-31',
      nhom: nhom, chu: nhom === 'thu_viec' ? 'Thử việc' : nhom === 'nghi' ? 'Đã nghỉ' : 'Chính thức', mau: 'y', phu: '', ho_so: 'HSNS-' + ten,
      ho_so_nhan: ['Đã duyệt', 'g'], ho_so_duyet: 1, xem_ho_so: 0, onboard: 'OB-' + ten, danh_gia: '', dg_tt: '', nhan_vien: '' }, them || {});
  }
  var DS = [
    nv('Lê Văn Mẫu', 'thu_viec'),
    nv('Trần Thị Thử', 'thu_viec', { chu: 'Quá hạn đánh giá', mau: 'r', het_thu_viec: '2027-01-20' }),
    nv('Phạm Minh Đạt', 'chinh_thuc', { het_thu_viec: '', ten_bo_phan: 'Quầy', bo_phan: 'QUAY-GIA', ngay_vao: '2025-05-01' }),
    nv('Võ Văn Nghỉ', 'nghi', { ngay_vao: '2025-03-01' }),
    nv('Đỗ Thị Gửi', 'thu_viec', { dg_tt: 'Đã gửi Phòng Nhân sự', het_thu_viec: '2027-01-30', chu: 'Chờ ký hợp đồng', mau: 'b' })
  ];

  await ca('lọc ô Nhân viên: mặc định Đang làm bỏ người đã nghỉ; số trên chip đếm bỏ chính hàng đó; tìm không dấu; ô sắp hết và quá hạn', async function () {
    var m = dungMoi([]);
    var L = function (loc) { return m.g.nvLoc(DS, loc, HN).map(function (r) { return r.ho_ten; }); };
    bang('mặc định', L({}).length, 4);
    bang('thử việc', L({ nhom: 'thu_viec' }).length, 3);
    bang('đã nghỉ', L({ nhom: 'nghi' }), ['Võ Văn Nghỉ']);
    bang('tìm không dấu', L({ tim: 'tran thi' }), ['Trần Thị Thử']);
    bang('bộ phận', L({ bp: 'QUAY-GIA' }), ['Phạm Minh Đạt']);
    bang('vào 90 ngày', L({ ngay: '90' }).length, 3);
    bang('sắp hết 7 ngày, bỏ người đã gửi Phòng Nhân sự', L({ the: 'sap' }), ['Lê Văn Mẫu']);
    bang('quá hạn', L({ the: 'qua' }), ['Trần Thị Thử']);
    var d = m.g.nvDem(DS, { nhom: 'thu_viec' }, HN);
    bang('đếm trạng thái không bị chip trạng thái đang chọn lọc mất', [d.nhom.dang, d.nhom.thu_viec, d.nhom.chinh_thuc, d.nhom.nghi, d.nhom.tat_ca], [4, 3, 1, 1, 5]);
    bang('đếm bộ phận theo trạng thái đang chọn', [d.bp[''], d.bp['BEP-GIA'], d.bp['QUAY-GIA'] || 0], [3, 3, 0]);
    bang('ô tóm tắt', [d.sap, d.qua], [1, 1]);
  });

  await ca('màn Nhân viên: ba hàng chip, ô tìm, chip trạng thái từng dòng; Kế toán chạm tên thì có đánh giá và onboard, không có hồ sơ giấy tờ', async function () {
    NVKQ = { dong: DS, hom_nay: HN, quyen_danh_gia: 1 };
    var m = dungMoi(['Accounts Manager']);
    await m.g.scrNv(); await tick();
    bang('tiêu đề', m.g._t, 'Nhân viên');
    dung('ba hàng chip', !!q(m, '[data-nvnhom="dang"]') && !!q(m, '[data-nvbp=""]') && !!q(m, '[data-nvngay="30"]'));
    dung('có ô tìm', !!q(m, '#nv_tim'));
    bang('4 dòng', m.khung.querySelectorAll('[data-nvdong]').length, 4);
    dung('chip quá hạn trên dòng', chu(m.khung).indexOf('Quá hạn đánh giá') >= 0);
    bam(q(m, '[data-nvdong="0"]')); await tick();
    var s = sheet(m), c = chu(s);
    dung('có đánh giá sớm và onboard', c.indexOf('Đánh giá thử việc sớm') >= 0 && c.indexOf('Mở phiếu onboard') >= 0);
    dung('Kế toán không có hồ sơ giấy tờ', c.indexOf('Mở hồ sơ nhân sự') < 0);
    bam(s.querySelectorAll('.shi')[1]); await tick();
    bang('mở onboard đúng mã', m.di[0], ['onboard', '', 'OB-Lê Văn Mẫu']);
    bam(q(m, '[data-nvthe="qua"]'));
    bang('bấm ô quá hạn', m.khung.querySelectorAll('[data-nvdong]').length, 1);
    bam(q(m, '[data-nvnhom="nghi"]'));
    dung('lọc ra rỗng có Bỏ lọc', !!q(m, '[data-nvbo]'));
    bam(q(m, '[data-nvbo]'));
    bang('bỏ lọc về mặc định', m.khung.querySelectorAll('[data-nvdong]').length, 4);
  });

  await ca('v712 Codex #649: Xuất Excel ở màn Nhân viên gửi đúng các dòng đang hiện (mặc định Đang làm bỏ người đã nghỉ; đổi chip, gõ tìm thì danh sách gửi đổi theo)', async function () {
    NVKQ = { dong: DS, hom_nay: HN, quyen_danh_gia: 1 };
    var m = dungMoi(['Accounts Manager']);
    m.g.bcTaiVe = function () {};
    var gui = function () { var g = m.goi.filter(function (x) { return x.duong === 'vagabond.bao_cao_ns.xuat_excel'; }); return JSON.parse(g[g.length - 1].ts.tham_so).chi; };
    await m.g.scrNv(); await tick();
    var hien = function () { return m.khung.querySelectorAll('[data-nvdong]').length; };
    bam(q(m, '[data-nvxuat]')); await tick(); await tick();
    bang('mặc định: 4 dòng hiện, gửi đúng 4 khoá, không có người đã nghỉ', [hien(), gui().length, gui().indexOf('HSNS-Võ Văn Nghỉ')], [4, 4, -1]);
    bam(q(m, '[data-nvnhom="nghi"]')); bam(q(m, '[data-nvxuat]')); await tick(); await tick();
    bang('chip Đã nghỉ: gửi đúng một người', gui(), ['HSNS-Võ Văn Nghỉ']);
    bam(q(m, '[data-nvthe="qua"]'));
    bam(q(m, '[data-nvnhom="dang"]')); bam(q(m, '[data-nvthe="qua"]')); bam(q(m, '[data-nvxuat]')); await tick(); await tick();
    bang('ô quá hạn: số khoá gửi bằng số dòng hiện', gui().length, hien());
  });

  await ca('màn Nhân viên rỗng: câu nói rõ ai tạo dữ liệu ở đâu; người không có quyền thấy khoá', async function () {
    NVKQ = { dong: [], hom_nay: HN, quyen_danh_gia: 1 };
    var m = dungMoi(['Giám đốc']);
    m.g.nvLocS = { nhom: 'dang', bp: '', ngay: '', tim: '', the: '' };
    await m.g.scrNv(); await tick();
    dung('câu rỗng', chu(m.khung).indexOf('sau khi Phòng Nhân sự duyệt onboard') >= 0);
    m = dungMoi(['Bếp trưởng']);
    await m.g.scrNv(); await tick();
    dung('khoá', chu(m.khung).indexOf('chỉ mở cho Kế toán') >= 0);
    bang('không gọi máy chủ', m.goi.length, 0);
  });

  /* ---------- nút onboard trên thẻ ứng viên ---------- */
  await ca('thẻ ứng viên Đề nghị nhận việc có nút Đề xuất onboard; Mới nhận thì không; bấm mở đúng phiếu', async function () {
    var m = dungMoi([]);
    var the = function (r) { var d = new dg.ElementGia('div'); d.innerHTML = m.g.tdTheHs(r, 0, new Date('2026-11-30T08:00:00')); return d; };
    var r1 = { name: 'UV-1', ho_ten: 'Ứng viên Một', trang_thai: 'Đề nghị nhận việc', creation: '2026-11-27 08:00:00', sdt: '0900000001', onboard: { chu: 'Chưa đề xuất', mau: 'r', ma: '' } };
    var r2 = { name: 'UV-2', ho_ten: 'Ứng viên Hai', trang_thai: 'Mới nhận', creation: '2026-11-29 08:00:00', sdt: '0900000002' };
    var r3 = { name: 'UV-3', ho_ten: 'Ứng viên Ba', trang_thai: 'Đã nhận việc', creation: '2026-11-20 08:00:00', onboard: { chu: 'Chờ duyệt', mau: 'y', ma: 'OB-3' } };
    var t1 = the(r1), t2 = the(r2), t3 = the(r3);
    dung('Đề nghị nhận việc có nút', chu(t1.querySelectorAll('[data-tdobl]')[0] || {}).indexOf('Đề xuất onboard') >= 0);
    dung('Mới nhận không có nút', !t2.querySelectorAll('[data-tdobl]')[0]);
    dung('đã có phiếu thì Mở phiếu onboard', chu(t3.querySelectorAll('[data-tdobl]')[0] || {}).indexOf('Mở phiếu onboard') >= 0);
    var ev = dg.suKien('click', {}, t3.querySelectorAll('[data-tdobl]')[0]);
    dung('bắt được', m.g.tdBamHs(ev, [r3]));
    bang('mở phiếu của đúng ứng viên', m.di[0], ['onboard', 'UV-3', '']);
  });

  console.log('\n  v702 Thử việc, Nhân viên: ' + ket.dat + ' ca dat, ' + ket.hong + ' ca hong');
  process.exit(ket.hong ? 1 : 0);
})();
