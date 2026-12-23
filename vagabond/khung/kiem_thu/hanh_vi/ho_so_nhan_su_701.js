/* Ca kiểm HÀNH VI v701: hồ sơ nhân sự người mới tự hoàn thiện (83-ho-so-nhan-su.js).
 *
 * Nạp THẬT 83-ho-so-nhan-su.js cùng các hàm nền nó gọi (h, sheet, confirmSheet,
 * posChipNut, kmHangChip, errMsg, tdCongTac) vào DOM giả. Khung giả dựng thanh đáy
 * (.vf) là ANH EM của thân màn như app thật, nên nút ở thanh đáy chỉ bấm được khi màn
 * nghe đúng chỗ. Máy chủ giả trả đúng hình dạng của ho_so_nhan_su.cua_toi, xem,
 * luu_phan. Mỗi ca bấm đúng chuỗi thao tác của người mới và Phòng Nhân sự.
 *
 * Chạy:  node vagabond/khung/kiem_thu/hanh_vi/ho_so_nhan_su_701.js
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
var TD = doc('60-tuyen-dung.js'), MAN = doc('83-ho-so-nhan-su.js');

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
var HAM = ['h', 'vgbChuan', 'vgbKhop', 'sheet', 'confirmSheet'].map(function (t) { return layHam(NEN, t); })
  .concat([layHam(POS, 'posChipNut'), layHam(KM, 'kmHangChip'), layHam(KHO, 'errMsg'), layHam(TD, 'tdCongTac')]).join('\n');

/* Bảng cỡ ảnh sau khi nén đọc thẳng từ ca Python (thu_ho_so_nhan_su_701.BANG_NEN). */
var PY = fs.readFileSync(path.join(GOC, 'vagabond', 'khung', 'kiem_thu', 'thu_ho_so_nhan_su_701.py'), 'utf8');
var BANG_NEN = [];
PY.slice(PY.indexOf('BANG_NEN = ('), PY.indexOf(')\n\n\n', PY.indexOf('BANG_NEN = ('))).replace(/\((\d+), (\d+), (\d+), (\d+), (\d+)\)/g, function (_, a, b, c, d, e) { BANG_NEN.push([+a, +b, +c, +d, +e]); });

var PHAN = [
  { k: 'co_ban', ten: 'Thông tin cơ bản', mo: 'Ngày sinh, giới tính, nơi ở', tt: 'chua', thieu: ['Ngày sinh'], sua: 1, bi_tra: 0 },
  { k: 'cccd', ten: 'Căn cước', mo: 'Số, ngày cấp, ảnh 2 mặt', tt: 'chua', thieu: [], sua: 1, bi_tra: 0 },
  { k: 'ngan_hang', ten: 'Tài khoản nhận lương', mo: 'Ngân hàng, số tài khoản', tt: 'chua', thieu: [], sua: 1, bi_tra: 0 },
  { k: 'hoc_van', ten: 'Học vấn và giấy tờ', mo: 'Bằng THPT', tt: 'chua', thieu: [], sua: 1, bi_tra: 0 },
  { k: 'them', ten: 'Thông tin thêm', mo: 'Liên hệ khẩn cấp', tt: 'tuy_chon', thieu: [], sua: 1, bi_tra: 0 }
];
var CHE_DO = { ngay_sinh: 'bb', gioi_tinh: 'bb', thuong_tru: 'bb', noi_o: 'bb', so_cccd: 'bb', anh_cccd: 'bb', tai_khoan: 'bb', bang_thpt: 'bb',
  bang_sau: 'khong', chung_chi: 'khong', syll: 'bb', kham_sk: 'khong', khan_cap: 'khong', hon_nhan: 'khong', ma_so_thue: 'khong', phu_thuoc: 'khong', dan_toc: 'an' };
function kq(tt, them) {
  var q = { luu: 0, gui: 0, duyet: 0, tra_lai: 0 };
  return Object.assign({ ma: 'HSNS-26-11-0001', trang_thai: tt, nhan: [tt, 'y'], ban_luu: 4, la_chu: 1, duyet_duoc: 0, quyen: q,
    ho_ten: 'Phan Gia Huy', email: 'giahuy@example.com', sdt: '0900000318', ten_bo_phan: 'Giao hàng', ngay_bat_dau: '2026-12-01',
    phan: JSON.parse(JSON.stringify(PHAN)), xong: 1, tong: 5, che_do: CHE_DO,
    ho_so: { ngay_sinh: '', gioi_tinh: '', thuong_tru: '', noi_o: '', so_cccd: '', ngay_cap: '', trinh_do: '', khong_co_bang_thpt: 0, bang_cap: [], chung_chi: [], tep: {} },
    da_dong_y: 0, loi_dong_y: 'Tôi đồng ý cho Công ty ... sau 30 ngày.', thieu: ['Đồng ý cho dùng thông tin hồ sơ', 'Thông tin cơ bản: ngày sinh'],
    phan_tra_lai: [], ly_do_tra_lai: '', email_tt: '', nen: { canh_dai: 1600, kb: 500 },
    chon: { trinh_do: ['Dưới THPT', 'THPT', 'Trung cấp', 'Cao đẳng', 'Đại học', 'Sau đại học'], gioi_tinh: ['Nam', 'Nữ', 'Khác'], hon_nhan: ['Độc thân', 'Đã kết hôn', 'Ly hôn', 'Goá'] },
    nhat_ky: [] }, them || {});
}
var TRA = null, MOI = null;

function dungMoi(vai) {
  var tai = dg.taiLieuGia();
  var khung = new dg.ElementGia('div');
  khung.parentNode = tai.body;
  tai.body.children.push(khung);
  var chan = new dg.ElementGia('div');
  chan.setAttribute('class', 'vf');
  chan.parentNode = tai.body;
  tai.body.children.push(chan);
  khung._chan = chan;
  var goi = [], toastDs = [], fetchDs = [];
  var that = {
    document: tai, console: console, Math: Math, JSON: JSON, String: String, Array: Array, Object: Object,
    RegExp: RegExp, Promise: Promise, Number: Number, Date: Date, setTimeout: setTimeout, clearTimeout: clearTimeout, isNaN: isNaN,
    encodeURIComponent: encodeURIComponent,
    S: { roles: vai, stack: [] },
    frappe: { csrf_token: 'tk' },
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
      if (duong === 'vagabond.ho_so_nhan_su.cua_toi' || duong === 'vagabond.ho_so_nhan_su.xem') return Promise.resolve(JSON.parse(JSON.stringify(TRA)));
      return Promise.resolve(JSON.parse(JSON.stringify(MOI || TRA)));
    },
    FormData: function () { var d = {}; this.append = function (k, v) { d[k] = v; }; this._d = d; },
    File: function (ds, ten, o) { this.name = ten; this.type = o.type; this.size = 10; },
    fetch: function (u, o) {
      fetchDs.push({ u: u, d: o.body._d, hd: o.headers });
      return Promise.resolve({ ok: true, status: 200, json: function () { return Promise.resolve({ message: JSON.parse(JSON.stringify(MOI || TRA)) }); } });
    },
  };
  that.window = that;
  vm.runInNewContext(HAM, that, { filename: 'ham-nen.js' });
  vm.runInNewContext(MAN, that, { filename: '83-ho-so-nhan-su.js' });
  return { g: that, tai: tai, khung: khung, chan: chan, goi: goi, toast: toastDs, fetch: fetchDs };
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
function chip(m, o, v) { return m.khung.querySelectorAll('[data-hschip1="' + o + '"]').filter(function (x) { return x.getAttribute('data-v') === v; })[0]; }
function goiTen(m, t) { return m.goi.filter(function (x) { return x.duong === 'vagabond.ho_so_nhan_su.' + t; }); }
async function mo(vai, k) { TRA = k; MOI = null; var m = dungMoi(vai); await m.g.scrHsns(); await tick(); return m; }

(async function () {
  await ca('cỡ ảnh nén trên app trùng máy chủ trên cùng bảng (đọc từ thu_ho_so_nhan_su_701.py)', async function () {
    var m = dungMoi([]);
    dung('đọc được bảng', BANG_NEN.length >= 5);
    BANG_NEN.forEach(function (x) { bang(x.slice(0, 3).join('x'), m.g.hsCoNen(x[0], x[1], x[2]), [x[3], x[4]]); });
    bang('khe thuộc phần', ['cccd_1', 'bang_thpt', 'bang_12', 'chung_chi_3', 'bang_0', 'luong'].map(m.g.hsPhanCuaKhe), ['cccd', 'hoc_van', 'hoc_van', 'hoc_van', '', '']);
    console.log('  bang nen ' + BANG_NEN.length + ' dong');
  });

  await ca('người mới mở hồ sơ: 5 phần có nhãn, lời đồng ý, Gửi duyệt ở thanh đáy; còn thiếu thì không gọi máy chủ', async function () {
    var k = kq('Chưa gửi'); k.quyen.luu = 1; k.quyen.gui = 1;
    var m = await mo([], k);
    bang('tiêu đề', m.g._t, 'Hồ sơ nhân sự');
    dung('đủ 5 phần', m.khung.querySelectorAll('[data-hsphan]').length === 5);
    dung('nhãn Chưa điền và Không bắt buộc', chu(m.khung).indexOf('Chưa điền') >= 0 && chu(m.khung).indexOf('Không bắt buộc') >= 0);
    dung('có lời đồng ý', chu(m.khung).indexOf('Tôi đồng ý cho Công ty') >= 0);
    dung('Gửi duyệt nằm ở thanh đáy, không trong thân màn', !m.khung.querySelectorAll('[data-hsgui]')[0] && !!m.chan.querySelectorAll('[data-hsgui]')[0]);
    bam(q(m, '[data-hsgui]')); await tick();
    bang('không gọi gửi', goiTen(m, 'gui').length, 0);
    dung('báo còn thiếu', m.toast.join(' ').indexOf('Còn thiếu') >= 0);
    MOI = Object.assign(kq('Chưa gửi'), { da_dong_y: 1, ban_luu: 5 });
    bam(q(m, '[data-hsdy]')); await tick();
    var g = goiTen(m, 'dong_y');
    bang('đồng ý gửi mã và bản lưu', [g.length, g[0].ts.ma, g[0].ts.ban_luu], [1, 'HSNS-26-11-0001', 4]);
    dung('vẽ lại không còn lời đồng ý', chu(m.khung).indexOf('Tôi đồng ý cho Công ty') < 0);
  });

  await ca('đủ mục: Gửi duyệt hỏi lại rồi mới gọi; huỷ thì không gọi', async function () {
    var k = kq('Chưa gửi', { thieu: [], da_dong_y: 1 }); k.quyen.luu = 1; k.quyen.gui = 1;
    var m = await mo([], k);
    bam(q(m, '[data-hsgui]')); await tick();
    var s = sheet(m); dung('có hộp hỏi', !!s);
    bam(s.querySelectorAll('[data-n]')[0]); await tick();
    bang('huỷ không gọi', goiTen(m, 'gui').length, 0);
    bam(q(m, '[data-hsgui]')); await tick();
    bam(sheet(m).querySelectorAll('[data-y]')[0]); await tick();
    bang('gửi một lần', goiTen(m, 'gui').length, 1);
  });

  await ca('phần Thông tin cơ bản: gõ ngày sinh, chọn chip giới tính, Lưu phần này ở thanh đáy gửi đúng phần và bản lưu', async function () {
    var k = kq('Chưa gửi'); k.quyen.luu = 1; k.quyen.gui = 1;
    var m = await mo([], k);
    bam(q(m, '[data-hsphan="co_ban"]')); await tick();
    bang('tiêu đề phần', m.g._t, 'Thông tin cơ bản');
    var ns = m.khung.querySelectorAll('[data-hso="ngay_sinh"]')[0];
    ns.value = '2001-03-14';
    m.khung.querySelectorAll('[data-hso="thuong_tru"]')[0].value = '12 Đường Giả';
    bam(chip(m, 'gioi_tinh', 'Nữ')); await tick();
    bang('ô gõ còn giữ sau khi chọn chip', m.khung.querySelectorAll('[data-hso="ngay_sinh"]')[0].value, '2001-03-14');
    dung('Lưu phần này ở thanh đáy', !!m.chan.querySelectorAll('[data-hsluu]')[0]);
    bam(q(m, '[data-hsluu]')); await tick();
    var g = goiTen(m, 'luu_phan');
    bang('lưu một lần', g.length, 1);
    var du = JSON.parse(g[0].ts.du_lieu);
    bang('đúng phần, đúng số', [g[0].ts.phan, g[0].ts.ban_luu, du.ngay_sinh, du.gioi_tinh, du.thuong_tru], ['co_ban', 4, '2001-03-14', 'Nữ', '12 Đường Giả']);
  });

  await ca('v945 lưu tài khoản nhận lương: chọn trong danh sách rồi lưu gửi đúng tên; máy chủ giữ ô đã duyệt thì màn nói rõ, không báo Đã lưu', async function () {
    var k = kq('Chưa gửi'); k.quyen.luu = 1; k.ho_so.ngan_hang = 'VCB - Ngân hàng Giả';
    var m = await mo([], k);
    bam(q(m, '[data-hsphan="ngan_hang"]')); await tick();
    MOI = Object.assign(kq('Chưa gửi'), { giu_nguyen: ['ngân hàng', 'số tài khoản'], nguoi_duyet_chu: 'Kế toán hoặc giám đốc' });
    bam(q(m, '[data-hsluu]')); await tick();
    bang('gửi tên đang hiện', JSON.parse(goiTen(m, 'luu_phan')[0].ts.du_lieu).ngan_hang, 'VCB - Ngân hàng Giả');
    bang('báo', m.toast, ['Ô đã duyệt được giữ nguyên: ngân hàng, số tài khoản. Cần đổi thì báo Kế toán hoặc giám đốc.']);
    m = await mo([], k);
    bam(q(m, '[data-hsphan="ngan_hang"]')); await tick();
    MOI = Object.assign(kq('Chưa gửi'), { giu_nguyen: [] });
    bam(q(m, '[data-hsluu]')); await tick();
    bang('bình thường', m.toast, ['Đã lưu tài khoản nhận lương.']);
  });

  await ca('mục Ẩn không hiện; Thông tin thêm không có ô dân tộc khi Cài đặt để Ẩn', async function () {
    var k = kq('Chưa gửi'); k.quyen.luu = 1;
    var m = await mo([], k);
    bam(q(m, '[data-hsphan="them"]')); await tick();
    dung('không có ô dân tộc', !m.khung.querySelectorAll('[data-hso="dan_toc"]')[0]);
    dung('có ô mã số thuế', !!m.khung.querySelectorAll('[data-hso="ma_so_thue"]')[0]);
    dung('ghi không bắt buộc', chu(m.khung).indexOf('(không bắt buộc)') >= 0);
  });

  await ca('tải tệp: chưa đồng ý thì không tải; đã đồng ý mà còn ô sửa chưa lưu thì lưu phần trước rồi mới tải', async function () {
    var k = kq('Chưa gửi'); k.quyen.luu = 1;
    var m = await mo([], k);
    bam(q(m, '[data-hsphan="hoc_van"]')); await tick();
    bam(chip(m, 'trinh_do', 'Cao đẳng')); await tick();
    bam(q(m, '[data-hstai="bang_thpt"]')); await tick();
    bang('chưa đồng ý: không tải', m.fetch.length, 0);
    dung('báo đồng ý trước', m.toast.join(' ').indexOf('đồng ý') >= 0);
    k = kq('Chưa gửi', { da_dong_y: 1 }); k.quyen.luu = 1;
    m = await mo([], k);
    m.g.hsChonTep = function () { return Promise.resolve({ name: 'bang.pdf', type: 'application/pdf', size: 2048 }); };
    bam(q(m, '[data-hsphan="hoc_van"]')); await tick();
    bam(chip(m, 'trinh_do', 'Cao đẳng')); await tick();
    MOI = Object.assign(kq('Chưa gửi', { da_dong_y: 1, ban_luu: 7 }), { quyen: { luu: 1, gui: 0, duyet: 0, tra_lai: 0 } });
    MOI.ho_so.trinh_do = 'Cao đẳng';
    bam(q(m, '[data-hstai="bang_thpt"]')); await tick(); await tick(); await tick();
    bang('lưu phần trước một lần', goiTen(m, 'luu_phan').length, 1);
    bang('lưu đúng trình độ vừa chọn', JSON.parse(goiTen(m, 'luu_phan')[0].ts.du_lieu).trinh_do, 'Cao đẳng');
    bang('tải một lần', m.fetch.length, 1);
    bang('tải với bản lưu mới, đúng khe', [m.fetch[0].u, m.fetch[0].d.khe, m.fetch[0].d.ban_luu, m.fetch[0].d.ma],
      ['/api/method/vagabond.ho_so_nhan_su.tai_tep', 'bang_thpt', '7', 'HSNS-26-11-0001']);
    dung('có khoá chống giả mạo', !!m.fetch[0].hd['X-Frappe-CSRF-Token']);
  });

  await ca('Codex #635: gõ số căn cước rồi tải ảnh ngay (không bấm gì khác) thì lưu phần trước, không mất số vừa gõ; xoá tệp cũng vậy', async function () {
    var k = kq('Chưa gửi', { da_dong_y: 1 }); k.quyen.luu = 1;
    k.ho_so.tep = { cccd_1: { ten: 'phan-gia-huy-cccd-1.jpg', kb: 312, loai: 'anh' } };
    var m = await mo([], k);
    m.g.hsChonTep = function () { return Promise.resolve({ name: 'cccd.jpg', type: 'image/jpeg', size: 2048 }); };
    m.g.hsNenAnh = function (f) { return Promise.resolve(f); };
    bam(q(m, '[data-hsphan="cccd"]')); await tick();
    m.khung.querySelectorAll('[data-hso="so_cccd"]')[0].value = '079000000412';
    MOI = Object.assign(kq('Chưa gửi', { da_dong_y: 1, ban_luu: 8 }), { quyen: { luu: 1, gui: 0, duyet: 0, tra_lai: 0 } });
    MOI.ho_so.so_cccd = '079000000412';
    bam(q(m, '[data-hstai="cccd_2"]')); await tick(); await tick(); await tick();
    var g = goiTen(m, 'luu_phan');
    bang('lưu phần trước khi tải', g.length, 1);
    bang('lưu đúng số vừa gõ', JSON.parse(g[0].ts.du_lieu).so_cccd, '079000000412');
    bang('tải với bản lưu mới (' + m.toast.join(' | ') + ')', [m.fetch.length, m.fetch[0] && m.fetch[0].d.ban_luu], [1, '8']);
    k = kq('Chưa gửi', { da_dong_y: 1 }); k.quyen.luu = 1;
    k.ho_so.tep = { cccd_1: { ten: 'phan-gia-huy-cccd-1.jpg', kb: 312, loai: 'anh' } };
    m = await mo([], k);
    bam(q(m, '[data-hsphan="cccd"]')); await tick();
    m.khung.querySelectorAll('[data-hso="ngay_cap"]')[0].value = '2022-05-12';
    MOI = Object.assign(kq('Chưa gửi', { da_dong_y: 1, ban_luu: 9 }), { quyen: { luu: 1, gui: 0, duyet: 0, tra_lai: 0 } });
    bam(q(m, '[data-hsxoatep="cccd_1"]')); await tick();
    bam(sheet(m).querySelectorAll('[data-y]')[0]); await tick(); await tick(); await tick();
    g = goiTen(m, 'luu_phan');
    bang('xoá tệp cũng lưu phần trước', [g.length, g[0] && JSON.parse(g[0].ts.du_lieu).ngay_cap], [1, '2022-05-12']);
    bang('xoá với bản lưu mới', goiTen(m, 'xoa_tep').map(function (x) { return x.ts.ban_luu; }), [9]);
  });

  await ca('Codex #635 vòng 2: hai bằng, bỏ bằng đầu rồi lưu thì gửi đúng bằng còn lại (không lấy chữ của dòng vừa bỏ)', async function () {
    var k = kq('Chưa gửi', { da_dong_y: 1 }); k.quyen.luu = 1;
    k.ho_so.bang_cap = [{ id: 1, khe: 'bang_1', truong: 'Trường A', nganh: 'Ngành A', nam: '2019' },
      { id: 2, khe: 'bang_2', truong: 'Trường B', nganh: 'Ngành B', nam: '2022' }];
    var m = await mo([], k);
    bam(q(m, '[data-hsphan="hoc_van"]')); await tick();
    m.khung.querySelectorAll('[data-hso="bang_cap.1.nam"]')[0].value = '2023';
    bam(q(m, '[data-hsbodong="bang_cap.0"]')); await tick();
    dung('còn một dòng bằng', m.khung.querySelectorAll('[data-hso="bang_cap.0.truong"]').length === 1 && !m.khung.querySelectorAll('[data-hso="bang_cap.1.truong"]')[0]);
    bang('dòng còn lại trên màn là bằng B', m.khung.querySelectorAll('[data-hso="bang_cap.0.truong"]')[0].value, 'Trường B');
    bam(q(m, '[data-hsluu]')); await tick();
    var g = goiTen(m, 'luu_phan');
    bang('lưu một lần', g.length, 1);
    var b = JSON.parse(g[0].ts.du_lieu).bang_cap;
    bang('gửi đúng bằng B, giữ năm vừa sửa', b.map(function (x) { return [x.id, x.khe, x.truong, x.nganh, x.nam]; }), [[2, 'bang_2', 'Trường B', 'Ngành B', '2023']]);
  });

  await ca('Codex #635 vòng 2: bấm Giống nơi thường trú thì ô nơi ở nhận địa chỉ thường trú vừa gõ', async function () {
    var k = kq('Chưa gửi'); k.quyen.luu = 1;
    var m = await mo([], k);
    bam(q(m, '[data-hsphan="co_ban"]')); await tick();
    m.khung.querySelectorAll('[data-hso="thuong_tru"]')[0].value = '12 Đường Giả';
    bam(q(m, '[data-hsgiong]')); await tick();
    bang('ô nơi ở trên màn', m.khung.querySelectorAll('[data-hso="noi_o"]')[0].value, '12 Đường Giả');
    bam(q(m, '[data-hsluu]')); await tick();
    var du = JSON.parse(goiTen(m, 'luu_phan')[0].ts.du_lieu);
    bang('lưu cả hai ô', [du.thuong_tru, du.noi_o], ['12 Đường Giả', '12 Đường Giả']);
  });

  await ca('Codex #635 vòng 2: còn ô chưa lưu mà máy khác vừa sửa hồ sơ thì tải và xoá tệp dừng lại, mở bản mới, không tải, không xoá', async function () {
    var k = kq('Chưa gửi', { da_dong_y: 1 }); k.quyen.luu = 1;
    k.ho_so.tep = { cccd_1: { ten: 'phan-gia-huy-cccd-1.jpg', kb: 312, loai: 'anh' } };
    var m = await mo([], k);
    m.g.hsChonTep = function () { return Promise.resolve({ name: 'cccd.jpg', type: 'image/jpeg', size: 2048 }); };
    m.g.hsNenAnh = function (f) { return Promise.resolve(f); };
    bam(q(m, '[data-hsphan="cccd"]')); await tick();
    m.khung.querySelectorAll('[data-hso="so_cccd"]')[0].value = '079000000412';
    MOI = Object.assign(kq('Chưa gửi', { da_dong_y: 1, ban_luu: 9, xung_dot: 1 }), { quyen: { luu: 1, gui: 0, duyet: 0, tra_lai: 0 } });
    MOI.ho_so.tep = { cccd_1: { ten: 'phan-gia-huy-cccd-1.jpg', kb: 300, loai: 'anh' } };
    bam(q(m, '[data-hstai="cccd_2"]')); await tick(); await tick(); await tick();
    bang('đã thử lưu phần một lần', goiTen(m, 'luu_phan').length, 1);
    bang('không tải tệp', m.fetch.length, 0);
    dung('báo có bản mới (' + m.toast.join(' | ') + ')', m.toast.join(' ').indexOf('máy khác') >= 0);
    k = kq('Chưa gửi', { da_dong_y: 1 }); k.quyen.luu = 1;
    k.ho_so.tep = { cccd_1: { ten: 'phan-gia-huy-cccd-1.jpg', kb: 312, loai: 'anh' } };
    m = await mo([], k);
    bam(q(m, '[data-hsphan="cccd"]')); await tick();
    m.khung.querySelectorAll('[data-hso="ngay_cap"]')[0].value = '2022-05-12';
    MOI = Object.assign(kq('Chưa gửi', { da_dong_y: 1, ban_luu: 9, xung_dot: 1 }), { quyen: { luu: 1, gui: 0, duyet: 0, tra_lai: 0 } });
    bam(q(m, '[data-hsxoatep="cccd_1"]')); await tick();
    bam(sheet(m).querySelectorAll('[data-y]')[0]); await tick(); await tick(); await tick();
    bang('đã thử lưu phần một lần', goiTen(m, 'luu_phan').length, 1);
    bang('không xoá tệp', goiTen(m, 'xoa_tep').length, 0);
  });

  await ca('ảnh căn cước chỉ nhận ảnh: chọn PDF thì báo, không tải', async function () {
    var k = kq('Chưa gửi', { da_dong_y: 1 }); k.quyen.luu = 1;
    var m = await mo([], k);
    m.g.hsChonTep = function () { return Promise.resolve({ name: 'cccd.pdf', type: 'application/pdf', size: 2048 }); };
    bam(q(m, '[data-hsphan="cccd"]')); await tick();
    bam(q(m, '[data-hstai="cccd_2"]')); await tick(); await tick();
    bang('không tải', m.fetch.length, 0);
    dung('báo chỉ nhận ảnh', m.toast.join(' ').indexOf('chỉ nhận ảnh') >= 0);
  });

  await ca('Phòng Nhân sự ở Chờ duyệt: Trả lại và Duyệt hồ sơ ở thanh đáy; Trả lại phải chọn phần và lý do, gửi đúng danh sách phần', async function () {
    var k = kq('Chờ duyệt', { la_chu: 0, duyet_duoc: 1 }); k.quyen.duyet = 1; k.quyen.tra_lai = 1;
    k.phan.forEach(function (p) { p.sua = 0; });
    var m = await mo(['VGB - Phòng Nhân sự'], k);
    dung('không có Gửi duyệt', !q(m, '[data-hsgui]'));
    dung('hai nút ở thanh đáy', !!m.chan.querySelectorAll('[data-hstra]')[0] && !!m.chan.querySelectorAll('[data-hsduyet]')[0]);
    bam(q(m, '[data-hstra]')); await tick();
    var s = sheet(m);
    bam(s.querySelectorAll('[data-y]')[0]); await tick();
    bang('chưa chọn phần thì không gọi', goiTen(m, 'tra_lai').length, 0);
    bam(s.querySelectorAll('[data-hstrp="cccd"]')[0]); await tick();
    s = sheet(m);
    var o = s.querySelectorAll('[data-hsld]')[0];
    o.value = 'Ảnh mặt sau bị loá';
    o.dispatchEvent(dg.suKien('input', {}, o));
    bam(s.querySelectorAll('[data-y]')[0]); await tick(); await tick();
    var g = goiTen(m, 'tra_lai');
    bang('trả lại một lần, đúng phần và lý do', [g.length, g[0].ts.phan, g[0].ts.ly_do], [1, '["cccd"]', 'Ảnh mặt sau bị loá']);
    TRA = k; MOI = null;
    m = await mo(['VGB - Phòng Nhân sự'], k);
    bam(q(m, '[data-hsduyet]')); await tick();
    bam(sheet(m).querySelectorAll('[data-y]')[0]); await tick();
    bang('duyệt một lần', goiTen(m, 'duyet').length, 1);
  });

  await ca('người duyệt mở một phần: chỉ xem, không có ô sửa và không có Lưu phần này', async function () {
    var k = kq('Chờ duyệt', { la_chu: 0, duyet_duoc: 1 });
    k.phan.forEach(function (p) { p.sua = 0; });
    k.ho_so.so_cccd = '079000000412'; k.ho_so.tep = { cccd_1: { ten: 'phan-gia-huy-cccd-1.jpg', kb: 312, loai: 'anh' } };
    var m = await mo(['VGB - Phòng Nhân sự'], k);
    bam(q(m, '[data-hsphan="cccd"]')); await tick();
    dung('không Lưu phần này', !q(m, '[data-hsluu]'));
    dung('ô số căn cước chỉ đọc', m.khung.querySelectorAll('[data-hso="so_cccd"]')[0].getAttribute('disabled') !== null);
    dung('có nút Xem tệp', !!q(m, '[data-hsxem="cccd_1"]'));
    dung('không có nút tải', !q(m, '[data-hstai]'));
  });

  await ca('bị trả lại: phần bị trả có nhãn Cần sửa và lý do; nút đổi thành Gửi lại sau khi sửa', async function () {
    var k = kq('Trả lại', { ly_do_tra_lai: 'Ảnh mặt sau bị loá', phan_tra_lai: ['cccd'], da_dong_y: 1, thieu: [] });
    k.quyen.luu = 1; k.quyen.gui = 1;
    k.phan.forEach(function (p) { p.sua = p.k === 'cccd' ? 1 : 0; p.bi_tra = p.k === 'cccd' ? 1 : 0; });
    var m = await mo([], k);
    dung('nhãn Cần sửa', chu(m.khung).indexOf('Cần sửa') >= 0);
    dung('có lý do', chu(m.khung).indexOf('Ảnh mặt sau bị loá') >= 0);
    dung('nút Gửi lại sau khi sửa', chu(m.chan).indexOf('Gửi lại sau khi sửa') >= 0);
    bam(q(m, '[data-hsphan="co_ban"]')); await tick();
    dung('phần không bị trả không có Lưu', !q(m, '[data-hsluu]'));
  });

  await ca('máy chủ báo hồ sơ vừa đổi ở máy khác thì báo và vẽ bản mới', async function () {
    var k = kq('Chưa gửi'); k.quyen.luu = 1;
    var m = await mo([], k);
    MOI = Object.assign(kq('Chưa gửi', { ban_luu: 9 }), { xung_dot: 1 });
    bam(q(m, '[data-hsdy]')); await tick();
    dung('báo cập nhật ở máy khác', m.toast.join(' ').indexOf('máy khác') >= 0);
  });

  await ca('chưa có hồ sơ: câu giải thích, không lỗi', async function () {
    var m = await mo([], { khong_co: 1 });
    dung('nói rõ khi nào có hồ sơ', chu(m.khung).indexOf('Phòng Nhân sự duyệt onboard') >= 0);
  });

  /* v787 Codex #737: thẻ Máy kiểm hồ sơ thu về một dòng đếm số, bấm mới mở (luật 17 bep/AGENTS.md);
     lưu một phần thì câu máy kiểm của đúng phần đó hiện ngay trên phần và báo lúc lưu. */
  var TK = { tt: 'can_sua', loi: ['Số căn cước cho năm sinh 1999, khác ngày sinh đã điền (2001).', 'Số căn cước này đã có ở 1 hồ sơ khác.'],
    canh_bao: ['Tên chủ tài khoản khác họ tên.'],
    muc: [{ phan: ['cccd', 'co_ban'], loi: 1, chu: 'Số căn cước cho năm sinh 1999, khác ngày sinh đã điền (2001).' },
      { phan: ['cccd'], loi: 1, chu: 'Số căn cước này đã có ở 1 hồ sơ khác.' }, { phan: ['ngan_hang'], loi: 0, chu: 'Tên chủ tài khoản khác họ tên.' }] };
  await ca('v787 thẻ Máy kiểm hồ sơ: mặc định một dòng đếm số, không bung câu dài; bấm mở rồi bấm thu gọn', async function () {
    var k = kq('Chưa gửi', { thieu: [], da_dong_y: 1, tu_kiem: TK }); k.quyen.luu = 1; k.quyen.gui = 1;
    var m = await mo([], k);
    var the = q(m, '[data-hstukiem]');
    dung('có thẻ', !!the);
    dung('dòng đếm số', chu(the).indexOf('2 chỗ cần sửa, 1 lưu ý') >= 0);
    dung('chưa bung câu dài', chu(m.khung).indexOf('khác ngày sinh đã điền') < 0);
    bam(q(m, '[data-hstkmo]')); await tick();
    dung('bấm thì thấy đủ ba câu', chu(m.khung).indexOf('khác ngày sinh đã điền') >= 0 && chu(m.khung).indexOf('Tên chủ tài khoản') >= 0);
    bam(q(m, '[data-hstkmo]')); await tick();
    dung('bấm lần nữa thì thu gọn', chu(m.khung).indexOf('khác ngày sinh đã điền') < 0);
    bang('không gọi máy chủ khi bấm thẻ', m.goi.length, 1);
  });
  await ca('v787 lưu phần Căn cước: lỗi máy kiểm của phần hiện ngay trên phần và báo lúc lưu; phần khác không lẫn câu', async function () {
    var k = kq('Chưa gửi', { da_dong_y: 1 }); k.quyen.luu = 1;
    var m = await mo([], k);
    bam(q(m, '[data-hsphan="cccd"]')); await tick();
    dung('chưa lưu thì chưa có khối', !q(m, '[data-hstkphan]'));
    MOI = Object.assign(kq('Chưa gửi', { da_dong_y: 1, ban_luu: 5, tu_kiem: TK }), {}); MOI.quyen.luu = 1;
    bam(q(m, '[data-hsluu]')); await tick();
    var kh = q(m, '[data-hstkphan="cccd"]');
    dung('có khối máy kiểm trên phần', !!kh);
    dung('đúng câu của phần căn cước', chu(kh).indexOf('khác ngày sinh đã điền') >= 0 && chu(kh).indexOf('Tên chủ tài khoản') < 0);
    dung('báo lúc lưu', m.toast.join(' ').indexOf('Máy kiểm thấy cần sửa') >= 0);
    TRA = MOI; m = await mo([], MOI);
    bam(q(m, '[data-hsphan="them"]')); await tick();
    dung('phần Thông tin thêm không có khối', !q(m, '[data-hstkphan]'));
  });

  await ca('v793 Codex #741: hồ sơ duyệt thay theo iPOS còn thiếu: có lời đồng ý, câu bổ sung; ô đã có khoá, ô trống sửa được; tệp đã có không tải lại, không xoá; tệp thiếu tải được', async function () {
    var k = kq('Đã duyệt', { bo_sung: 1, nguon: 'iPOS HRM', quyen: { luu: 1, gui: 0, duyet: 0, tra_lai: 0 }, thieu: ['Đồng ý cho dùng thông tin hồ sơ', 'Căn cước: ảnh căn cước hai mặt'] });
    k.phan.forEach(function (p) { p.sua = p.k === 'cccd' ? 1 : 0; });
    k.ho_so.so_cccd = '079000000412'; k.ho_so.tep = { cccd_1: { ten: 'phan-gia-huy-cccd-1.jpg', kb: 312, loai: 'anh' } };
    var m = await mo([], k);
    dung('có nút đồng ý', !!q(m, '[data-hsdy]'));
    dung('câu bổ sung sau duyệt', chu(m.khung).indexOf('Hồ sơ đã duyệt theo thông tin iPOS. Bổ sung mục còn thiếu') >= 0);
    dung('không có Gửi duyệt', !q(m, '[data-hsgui]'));
    bam(q(m, '[data-hsphan="cccd"]')); await tick();
    dung('ô số căn cước đã có thì khoá', m.khung.querySelectorAll('[data-hso="so_cccd"]')[0].getAttribute('disabled') !== null);
    dung('ô ngày cấp còn trống thì sửa được', m.khung.querySelectorAll('[data-hso="ngay_cap"]')[0].getAttribute('disabled') === null);
    dung('tệp đã có: không tải lại, không xoá', !q(m, '[data-hstai="cccd_1"]') && !q(m, '[data-hsxoatep="cccd_1"]') && !!q(m, '[data-hsxem="cccd_1"]'));
    dung('tệp còn thiếu tải được', !!q(m, '[data-hstai="cccd_2"]'));
  });

  console.log('v701 Hồ sơ nhân sự app: ' + ket.dat + ' ca dat, ' + ket.hong + ' ca hong');
  process.exit(ket.hong ? 1 : 0);
})();
