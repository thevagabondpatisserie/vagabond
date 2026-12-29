/* Ca kiểm HÀNH VI v703: màn Chuyển hồ sơ từ iPOS HRM (86-chuyen-ho-so.js) và phần mới của
 * ô Nhân viên (85-nhan-vien.js): nút chuyển, chip Chưa có tài khoản, Mời tạo tài khoản.
 *
 * Nạp THẬT các phần đó vào DOM giả, máy chủ giả trả đúng hình dạng chuyen_ho_so.chay_thu,
 * chuyen_that và thu_viec.nhan_vien. Dữ liệu trong ca là dữ liệu giả.
 *
 * Chạy:  node vagabond/khung/kiem_thu/hanh_vi/chuyen_ho_so_703.js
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
var TD = doc('60-tuyen-dung.js'), OB = doc('82-onboard.js'), TV = doc('84-thu-viec.js'), NV = doc('85-nhan-vien.js') + '\n' + doc('94-nhan-su-them.js'), CHS = doc('86-chuyen-ho-so.js');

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

var TRA = null, MOI = null, NVKQ = null, THUTV = null;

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
      if (duong === 'vagabond.chuyen_ho_so.chay_thu') return Promise.resolve(JSON.parse(JSON.stringify(THU)));
      if (duong === 'vagabond.chuyen_ho_so.chay_thu_tv') return Promise.resolve(JSON.parse(JSON.stringify(THUTV)));
      if (duong === 'vagabond.chuyen_ho_so.nhap_tv') return Promise.resolve(Object.assign(JSON.parse(JSON.stringify(THUTV)), { da_ghi: 2 }));
      if (duong === 'vagabond.chuyen_ho_so.chuyen_that') return Promise.resolve({ so: ts && JSON.parse(ts.chon).length, tao: JSON.parse(ts.chon).map(function (m, i) { return { ho_so: 'HS-' + m, co_tai_khoan: i ? 0 : 1 }; }) });
      return Promise.resolve({ ok: 1 });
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
  vm.runInNewContext(CHS, that, { filename: '86-chuyen-ho-so.js' });
  that.hoiCo = function (td) { that._hoi = td; return Promise.resolve(that._dongY !== false); };
  that.obDmy = function (s) { var m = String(s || '').match(/^(\d{4})-(\d{2})-(\d{2})/); return m ? m[3] + '/' + m[2] + '/' + m[1] : ''; };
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

var HN = '2026-11-30';
function dongThu(ma, them) {
  return Object.assign({ so_dong: 2, ma_ipos: ma, ho_ten: 'Nhân Viên ' + ma, email: ma.toLowerCase() + '@example.com', chi_nhanh: 'Điểm Mẫu',
    bo_phan_ipos: 'SERVER', chuc_vu: 'Nhân viên', ngay_vao: '2025-06-01', kq: 'se_tao', ly_do: '', khac: [], ho_so: '', thieu: [] }, them || {});
}
var THU = null;
function thuMau() {
  return {
    dong: [dongThu('A1'), dongThu('A2', { bo_phan_ipos: 'KITCHEN BAKER', ngay_vao: '2020-01-01', thieu: ['Số căn cước'] }),
      dongThu('A3', { kq: 'da_co', ho_so: 'HS-9', khac: ['Số điện thoại'] }), dongThu('', { kq: 'bo_qua', ho_ten: 'Tài khoản chung', ly_do: 'Chưa có mã nhân viên trên iPOS' })],
    dem: { se_tao: 2, da_co: 1, bo_qua: 1, tong: 4, thieu_bp: 1 },
    bo_phan: [{ ipos: 'KITCHEN BAKER', so: 1, chon: '', doan: 0 }, { ipos: 'SERVER', so: 1, chon: 'PV-GIA', doan: 1 }],
    ds_bo_phan: [{ ma: 'PV-GIA', ten: 'Phục vụ' }, { ma: 'BEP-GIA', ten: 'Bếp bánh' }]
  };
}

(async function () {
  await ca('phép thuần: lọc theo kết quả, bộ phận, thâm niên; Chuyển thật chỉ gửi dòng Sẽ tạo còn tích; bộ phận thiếu chỉ tính người đang chọn', async function () {
    var m = dungMoi([]), d = thuMau();
    bang('Sẽ tạo', m.g.chsLoc(d.dong, { kq: 'se_tao' }, HN).map(function (r) { return r.ma_ipos; }), ['A1', 'A2']);
    bang('bộ phận', m.g.chsLoc(d.dong, { bp: 'KITCHEN BAKER' }, HN).length, 1);
    bang('trên 3 năm', m.g.chsLoc(d.dong, { nam: '9' }, HN).map(function (r) { return r.ma_ipos; }), ['A2']);
    bang('dưới 1 năm', m.g.chsLoc(d.dong, { nam: '1' }, HN).length, 0);
    bang('1 tới 3 năm', m.g.chsLoc(d.dong, { nam: '3' }, HN).length, 3);
    bang('tìm theo mã', m.g.chsLoc(d.dong, { tim: 'a2' }, HN).length, 1);
    bang('chọn mặc định', m.g.chsChon(d.dong, {}), ['A1', 'A2']);
    bang('bỏ tích một người', m.g.chsChon(d.dong, { A2: 1 }), ['A1']);
    bang('thiếu bộ phận', m.g.chsThieuBp(d, {}), ['KITCHEN BAKER']);
    bang('bỏ người duy nhất của bộ phận thiếu thì hết thiếu', m.g.chsThieuBp(d, { A2: 1 }), []);
  });

  await ca('ô Nhân viên: Phòng Nhân sự thấy nút Chuyển hồ sơ, bấm mở màn chuyển; người không có quyền không thấy', async function () {
    NVKQ = { dong: [], hom_nay: HN, quyen_danh_gia: 1, chuyen_ho_so: 1 };
    var m = dungMoi(['VGB - Phòng Nhân sự']);
    var moMan = 0; m.g.scrChuyenHs = function () { moMan++; };
    await m.g.scrNv(); await tick();
    dung('câu rỗng chỉ chỗ chuyển', chu(m.khung).indexOf('Chuyển hồ sơ từ iPOS HRM') >= 0);
    bam(q(m, '[data-nvchuyen]')); await tick();
    bang('mở màn chuyển', moMan, 1);
    NVKQ = { dong: [], hom_nay: HN, quyen_danh_gia: 1, chuyen_ho_so: 0 };
    m = dungMoi(['Accounts Manager']);
    await m.g.scrNv(); await tick();
    dung('Kế toán không có nút', !q(m, '[data-nvchuyen]'));
  });

  await ca('chạy thử: ba hàng chip có đếm, chip trên từng dòng, bộ phận thiếu viền đỏ và chặn Chuyển thật; chọn bộ phận thì mở nút', async function () {
    var m = dungMoi(['VGB - Phòng Nhân sự']);
    THU = thuMau();
    m.g.chsS = m.g.chsKhoi(); m.g.chsS.tep = 'data:x;base64,AAAA'; m.g.chsS.tenTep = 'nhan-vien.xlsx';
    await m.g.chsChayThu(); await tick();
    var c = chu(m.khung);
    dung('hàng Kết quả', c.indexOf('Sẽ tạo 2') >= 0 && c.indexOf('Đã có 1') >= 0 && c.indexOf('Bỏ qua 1') >= 0);
    dung('hàng bộ phận và thâm niên', c.indexOf('Bộ phận iPOS') >= 0 && c.indexOf('Thâm niên') >= 0);
    bang('mặc định lọc Sẽ tạo: 2 ô tích', m.khung.querySelectorAll('[data-chsbo]').length, 2);
    dung('dòng thiếu căn cước có ghi', c.indexOf('Chưa có: Số căn cước') >= 0);
    var nut = m.chan.querySelectorAll('[data-chsthat]')[0];
    dung('nút Chuyển thật có', !!nut && chu(nut).indexOf('Chuyển thật 2 người') >= 0);
    dung('bị khoá khi thiếu bộ phận', nut.getAttribute('disabled') != null);
    dung('báo thiếu', chu(m.chan).indexOf('chưa chọn bộ phận') >= 0);
    bam(q(m, '[data-chsbpchon="0"]')); await tick();
    var s = sheet(m); dung('mở sheet chọn bộ phận', !!s);
    var ds2 = s.querySelectorAll('.shi'), bp = null; for (var j = 0; j < ds2.length; j++) if (chu(ds2[j]).indexOf('Bếp bánh') === 0) bp = ds2[j];
    bam(bp); await tick();
    bang('đã ghi bản đồ', m.g.chsS.banDo['KITCHEN BAKER'], 'BEP-GIA');
    nut = m.chan.querySelectorAll('[data-chsthat]')[0];
    dung('mở nút', nut.getAttribute('disabled') == null);
    bam(q(m, '[data-chskq="bo_qua"]')); await tick();
    dung('lọc Bỏ qua có lý do', chu(m.khung).indexOf('Chưa có mã nhân viên trên iPOS') >= 0);
  });

  await ca('Chuyển thật: hỏi lại có số người; gửi đúng mã đang tích và bản đồ bộ phận; xong báo số chưa có tài khoản', async function () {
    var m = dungMoi(['VGB - Phòng Nhân sự']);
    THU = thuMau();
    m.g.chsS = m.g.chsKhoi(); m.g.chsS.tep = 'data:x;base64,AAAA';
    await m.g.chsChayThu(); await tick();
    m.g.chsS.banDo['KITCHEN BAKER'] = 'BEP-GIA'; THU.bo_phan[0].chon = 'BEP-GIA'; m.g.chsS.kq.bo_phan[0].chon = 'BEP-GIA'; m.g.chsVe();
    bam(q(m, '[data-chsthat]')); await tick(); await tick();
    bang('hỏi lại', m.g._hoi, 'Chuyển thật 2 người?');
    var g = m.goi.filter(function (x) { return x.duong === 'vagabond.chuyen_ho_so.chuyen_that'; });
    bang('một lần gọi', g.length, 1);
    bang('mã gửi đi', JSON.parse(g[0].ts.chon), ['A1', 'A2']);
    bang('bản đồ', JSON.parse(g[0].ts.ban_do_bp), { SERVER: 'PV-GIA', 'KITCHEN BAKER': 'BEP-GIA' });
    var c = chu(m.khung);
    dung('báo xong', c.indexOf('Đã chuyển 2 người') >= 0 && c.indexOf('1 người chưa có tài khoản app') >= 0);
    bang('bỏ tệp khỏi bộ nhớ', m.g.chsS.tep, '');
  });

  await ca('ô Nhân viên: người chuyển từ iPOS chưa có tài khoản có chip, bảng việc có Mời tạo tài khoản, bấm hỏi lại rồi gọi máy chủ đúng hồ sơ', async function () {
    NVKQ = { dong: [{ k: 'HS-1', ho_ten: 'Nhân Viên Mẫu', bo_phan: 'PV-GIA', ten_bo_phan: 'Phục vụ', ngay_vao: '2025-06-01', het_thu_viec: '', nhom: 'chinh_thuc', chu: 'Chính thức',
      mau: 'g', phu: '', ho_so: 'HS-1', ho_so_nhan: ['Chưa gửi', 'y'], ho_so_duyet: 0, xem_ho_so: 1, onboard: '', danh_gia: '', dg_tt: '', nhan_vien: 'E-1',
      nguon: 'iPOS HRM', chi_nhanh: 'Điểm Mẫu', chua_tk: 1 }], hom_nay: HN, quyen_danh_gia: 1, chuyen_ho_so: 1 };
    var m = dungMoi(['VGB - Phòng Nhân sự']);
    await m.g.scrNv(); await tick();
    dung('chip Chưa có tài khoản', chu(m.khung).indexOf('Chưa có tài khoản') >= 0);
    bam(q(m, '[data-nvdong="0"]')); await tick();
    var s = sheet(m);
    dung('có Mời tạo tài khoản', chu(s).indexOf('Mời tạo tài khoản app') >= 0);
    var ds = s.querySelectorAll('.shi'), tk = null; for (var i = 0; i < ds.length; i++) if (chu(ds[i]).indexOf('Mời tạo tài khoản app') >= 0) tk = ds[i];
    bam(tk); await tick(); await tick();
    var g = m.goi.filter(function (x) { return x.duong === 'vagabond.chuyen_ho_so.moi_tai_khoan'; });
    bang('gọi đúng hồ sơ', g.map(function (x) { return x.ts.ma; }), ['HS-1']);
    dung('hỏi lại có tên', String(m.g._hoi).indexOf('Nhân Viên Mẫu') >= 0);
  });

  await ca('Codex #637: người còn thử việc theo iPOS: chip Thử việc iPOS, bảng việc có Ghi nhận đã chính thức; chọn ngày, hỏi lại rồi gọi đúng hồ sơ; không có nút đánh giá', async function () {
    NVKQ = { dong: [{ k: 'HS-2', ho_ten: 'Nhân Viên Thử', bo_phan: 'PV-GIA', ten_bo_phan: 'Phục vụ', ngay_vao: '2026-11-05', het_thu_viec: '', nhom: 'thu_viec', chu: 'Thử việc iPOS',
      mau: 'y', phu: 'Phòng Nhân sự theo dõi trên iPOS tới hết kỳ', ho_so: 'HS-2', ho_so_nhan: ['Chưa gửi', 'y'], ho_so_duyet: 0, xem_ho_so: 1, onboard: '', danh_gia: '', dg_tt: '',
      nhan_vien: 'E-2', nguon: 'iPOS HRM', chi_nhanh: 'Điểm Mẫu', chua_tk: 0, tv_ipos: 'Đang thử việc' }], hom_nay: HN, quyen_danh_gia: 1, chuyen_ho_so: 1, ghi_nhan_tv: 1 };
    var m = dungMoi(['VGB - Phòng Nhân sự']);
    m.g.hoiNgay = function () { return Promise.resolve('2026-11-30'); };
    await m.g.scrNv(); await tick();
    dung('chip Thử việc iPOS', chu(m.khung).indexOf('Thử việc iPOS') >= 0);
    bam(q(m, '[data-nvdong="0"]')); await tick();
    var s = sheet(m);
    dung('có Ghi nhận đã chính thức', chu(s).indexOf('Ghi nhận đã chính thức') >= 0);
    dung('không có đánh giá thử việc', chu(s).indexOf('đánh giá thử việc') < 0 && chu(s).indexOf('Đánh giá thử việc') < 0);
    var ds = s.querySelectorAll('.shi'), ct = null; for (var i = 0; i < ds.length; i++) if (chu(ds[i]).indexOf('Ghi nhận đã chính thức') >= 0) ct = ds[i];
    bam(ct); await tick(); await tick(); await tick();
    var g = m.goi.filter(function (x) { return x.duong === 'vagabond.thu_viec.ghi_nhan_tv'; });
    bang('gọi đúng hồ sơ, kết quả, ngày', g.map(function (x) { return [x.ts.ho_so, x.ts.ket_qua, x.ts.ngay]; }), [['HS-2', 'chinh_thuc', '2026-11-30']]);
    dung('hỏi lại có tên', String(m.g._hoi).indexOf('Nhân Viên Thử') >= 0);
    m.g._dongY = false; m.goi.length = 0;
    await m.g.scrNv(); await tick();
    bam(q(m, '[data-nvdong="0"]')); await tick();
    ds = sheet(m).querySelectorAll('.shi'); ct = null; for (var j = 0; j < ds.length; j++) if (chu(ds[j]).indexOf('Ghi nhận đã nghỉ việc') >= 0) ct = ds[j];
    bam(ct); await tick(); await tick(); await tick();
    bang('huỷ hỏi lại thì không gọi', m.goi.filter(function (x) { return x.duong === 'vagabond.thu_viec.ghi_nhan_tv'; }).length, 0);
  });

  /* ---------- v793: lọc địa điểm, chức vụ, loại nhân viên; ảnh đại diện; nhập ngày chính thức từ iPOS ---------- */
  function nvDong(k, them) {
    return Object.assign({ k: k, ho_ten: 'Nhân Viên ' + k, bo_phan: 'PV-GIA', ten_bo_phan: 'Phục vụ', ngay_vao: '2025-06-01', het_thu_viec: '', nhom: 'chinh_thuc',
      chu: 'Chính thức', mau: 'g', phu: '', ho_so: k, ho_so_nhan: ['Đã duyệt', 'g'], ho_so_duyet: 0, xem_ho_so: 1, onboard: '', danh_gia: '', dg_tt: '',
      nhan_vien: 'E-' + k, nguon: 'iPOS HRM', chi_nhanh: 'Điểm Mẫu A', chuc_vu: 'Nhân viên', loai_nv: 'Toàn thời gian', anh: '', chua_tk: 0 }, them || {});
  }
  function chipThem(m, k, gt) {
    var ds = m.khung.querySelectorAll('[data-nvthem]');
    for (var i = 0; i < ds.length; i++) if (ds[i].getAttribute('data-nvthem') === k && ds[i].getAttribute('data-gt') === gt) return ds[i];
    return null;
  }
  await ca('v793 ô Nhân viên: lọc Địa điểm làm việc, Chức danh, Cấp quản lý, Loại nhân viên có đếm; bấm chip lọc đúng người; chip Mọi về tất cả; ảnh đại diện thay chữ cái', async function () {
    NVKQ = { dong: [nvDong('N1', { anh: '/files/anh-dai-dien-gia.jpg' }), nvDong('N2', { chi_nhanh: 'Điểm Mẫu B', loai_nv: 'Bán thời gian' }),
      nvDong('N3', { chi_nhanh: 'Điểm Mẫu B', chuc_vu: 'Quản lý bộ phận', chuc_danh: 'Designer' }), nvDong('N4', { chi_nhanh: '' })], hom_nay: HN, quyen_danh_gia: 1, chuyen_ho_so: 1 };
    var m = dungMoi(['VGB - Phòng Nhân sự']);
    await m.g.scrNv(); await tick();
    var c = chu(m.khung);
    dung('hàng Địa điểm làm việc', c.indexOf('Địa điểm làm việc') >= 0 && c.indexOf('Mọi địa điểm 4') >= 0);
    dung('đếm theo địa điểm', c.indexOf('Điểm Mẫu B 2') >= 0 && c.indexOf('Điểm Mẫu A 1') >= 0 && c.indexOf('Chưa ghi 1') >= 0);
    dung('hàng Chức danh (v997), Cấp quản lý, Loại nhân viên', c.indexOf('Designer 1') >= 0 && c.indexOf('Quản lý bộ phận 1') >= 0 && c.indexOf('Mọi chức danh 4') >= 0 && c.indexOf('Mọi cấp 4') >= 0 && c.indexOf('Bán thời gian 1') >= 0);
    var anh = m.khung.querySelectorAll('img');
    bang('một dòng có ảnh đại diện', anh.length, 1);
    bang('đúng tệp ảnh', anh[0].getAttribute('src'), '/files/anh-dai-dien-gia.jpg');
    bam(chipThem(m, 'dd', 'Điểm Mẫu B')); await tick();
    bang('lọc đúng địa điểm', m.khung.querySelectorAll('[data-nvdong]').length, 2);
    dung('dòng phụ có địa điểm', chu(m.khung).indexOf('Điểm Mẫu B') >= 0);
    bam(chipThem(m, 'cv', 'Designer')); await tick();
    bang('lọc chồng chức vụ', m.khung.querySelectorAll('[data-nvdong]').length, 1);
    dung('dòng ghi chức danh', chu(m.khung.querySelectorAll('[data-nvdong]')[0]).indexOf('Designer') >= 0);
    bam(chipThem(m, 'cql', 'Nhân viên')); await tick();
    bang('chồng cấp quản lý khác thì không còn ai', m.khung.querySelectorAll('[data-nvdong]').length, 0);
    bam(chipThem(m, 'cql', '')); await tick();
    bam(chipThem(m, 'cv', '')); await tick();
    bam(chipThem(m, 'dd', '')); await tick();
    bang('chip Mọi ... về tất cả', m.khung.querySelectorAll('[data-nvdong]').length, 4);
    bam(chipThem(m, 'dd', '-')); await tick();
    bang('Chưa ghi lọc người trống địa điểm', m.khung.querySelectorAll('[data-nvdong]').length, 1);
  });

  await ca('v793 ô Nhân viên: người Thử việc iPOS quá ngày hết thử việc đếm vào thẻ cần xử; nút Nhập ngày chính thức mở đúng màn', async function () {
    NVKQ = { dong: [nvDong('Q1', { nhom: 'thu_viec', chu: 'Quá hạn ghi nhận', mau: 'r', het_thu_viec: '2026-11-01', tv_ipos: 'Đang thử việc' }),
      nvDong('Q2', { nhom: 'thu_viec', chu: 'Thử việc iPOS', mau: 'y', het_thu_viec: '2027-01-01', tv_ipos: 'Đang thử việc' })], hom_nay: HN, quyen_danh_gia: 1, chuyen_ho_so: 1 };
    var m = dungMoi(['VGB - Phòng Nhân sự']);
    var moTv = 0; m.g.scrTvIpos = function () { moTv++; };
    await m.g.scrNv(); await tick();
    dung('chip Quá hạn ghi nhận', chu(m.khung).indexOf('Quá hạn ghi nhận') >= 0);
    bang('thẻ cần xử đếm', m.g.nvDem(NVKQ.dong, m.g.nvLocMoi(), HN).qua, 1);
    bam(q(m, '[data-nvtvi]')); await tick();
    bang('mở màn nhập ngày chính thức', moTv, 1);
  });

  function tvDong(e, kq, them) {
    return Object.assign({ so_dong: 2, email: e + '@example.com', ho_ten: 'Nhân Viên ' + e, bd: '2026-01-01', kt: '2026-02-28', ngay: '', ho_so: 'HS-' + e, kq: kq, ly_do: '' }, them || {});
  }
  await ca('v793 màn Ngày chính thức từ iPOS: chạy thử có chip đếm từng kết quả, chip trên từng dòng; Ghi thật hỏi lại, gọi đúng hàm một lần; xong báo số người', async function () {
    THUTV = { dong: [tvDong('t1', 'chinh_thuc', { ngay: '2026-03-01' }), tvDong('t2', 'thu_viec', { ngay: '2026-02-28' }), tvDong('t3', 'giu', { ly_do: 'Đã có đúng ngày chính thức.' }),
      tvDong('t4', 'khong_thay', { ho_so: '', ly_do: 'Không có hồ sơ nhân sự nào mang email này.' }), tvDong('t5', 'loi', { ly_do: 'Thiếu ngày kết thúc thử việc.' })],
      dem: { chinh_thuc: 1, thu_viec: 1, giu: 1, khong_thay: 1, loi: 1 } };
    var m = dungMoi(['Accounts Manager']);
    m.g.tviS = m.g.tviKhoi(); m.g.tviS.tep = 'data:x;base64,AAAA'; m.g.tviS.tenTep = 'ky-thu-viec.xlsx';
    await m.g.tviChayThu(); await tick();
    var c = chu(m.khung);
    dung('chip có đếm', c.indexOf('Tất cả 5') >= 0 && c.indexOf('Ghi chính thức 1') >= 0 && c.indexOf('Cần sửa 1') >= 0 && c.indexOf('Không thấy 1') >= 0);
    dung('ngày chính thức dd/mm/yyyy', c.indexOf('Chính thức từ 01/03/2026') >= 0 && c.indexOf('Hết thử việc 28/02/2026') >= 0);
    dung('lý do cần sửa', c.indexOf('Thiếu ngày kết thúc thử việc.') >= 0);
    dung('không hiện mã hồ sơ', c.indexOf('HS-t1') < 0);
    bang('chip trên từng dòng', m.khung.querySelectorAll('[data-obchip]').length, 5);
    var nut = m.chan.querySelectorAll('[data-tvithat]')[0];
    dung('nút ghi 2 người', !!nut && chu(nut).indexOf('Ghi thật 2 người') >= 0 && nut.getAttribute('disabled') == null);
    bam(q(m, '[data-tvikq="loi"]')); await tick();
    bang('lọc Cần sửa', m.khung.querySelectorAll('[data-obchip]').length, 1);
    go(m, q(m, '#tvi_tim'), 'zzz'); await tick();
    dung('rỗng khi lọc không khớp', chu(m.khung).indexOf('Không có dòng nào khớp bộ lọc.') >= 0);
    m.g._dongY = false;
    bam(m.chan.querySelectorAll('[data-tvithat]')[0]); await tick(); await tick();
    bang('huỷ hỏi lại thì không gọi', m.goi.filter(function (x) { return x.duong === 'vagabond.chuyen_ho_so.nhap_tv'; }).length, 0);
    m.g._dongY = true;
    bam(m.chan.querySelectorAll('[data-tvithat]')[0]); await tick(); await tick();
    bang('hỏi lại có số người', m.g._hoi, 'Ghi ngày cho 2 người?');
    var g = m.goi.filter(function (x) { return x.duong === 'vagabond.chuyen_ho_so.nhap_tv'; });
    bang('một lần gọi với tệp', g.map(function (x) { return x.ts.tep; }), ['data:x;base64,AAAA']);
    dung('báo xong', chu(m.khung).indexOf('Đã ghi 2 người') >= 0);
    bang('bỏ tệp khỏi bộ nhớ', m.g.tviS.tep, '');
  });

  await ca('v793 Codex #741 màn Ngày chính thức: đủ ba hàng chip (Kết quả, Trạng thái trên iPOS, Kết thúc thử việc) có đếm; lọc theo trạng thái iPOS và năm kết thúc', async function () {
    THUTV = { hom_nay: '2026-12-12', dong: [tvDong('n1', 'chinh_thuc', { tt: 'dat', kt: '2026-03-01' }), tvDong('n2', 'thu_viec', { tt: 'dang', kt: '2027-01-20' }),
      tvDong('n3', 'giu', { tt: 'dat', kt: '2025-05-01' }), tvDong('n4', 'giu', { tt: 'khong', kt: '', bd: '' }), tvDong('n5', 'chinh_thuc', { tt: 'dat', kt: '2023-01-10' })],
      dem: { chinh_thuc: 2, thu_viec: 1, giu: 2 } };
    var m = dungMoi(['Accounts Manager']);
    m.g.tviS = m.g.tviKhoi(); m.g.tviS.tep = 'data:x;base64,AAAA';
    await m.g.tviChayThu(); await tick();
    var c = chu(m.khung);
    dung('hàng Trạng thái trên iPOS', c.indexOf('Trạng thái trên iPOS') >= 0 && c.indexOf('Đạt 3') >= 0 && c.indexOf('Đang thử việc 1') >= 0 && c.indexOf('Chưa có dữ liệu 1') >= 0);
    dung('hàng Kết thúc thử việc', c.indexOf('Kết thúc thử việc') >= 0 && c.indexOf('Chưa hết kỳ 1') >= 0 && c.indexOf('Năm nay 1') >= 0 &&
      c.indexOf('Năm trước 1') >= 0 && c.indexOf('Cũ hơn 1') >= 0 && c.indexOf('Chưa có ngày 1') >= 0);
    bam(q(m, '[data-tvitt="dat"]')); await tick();
    bang('lọc Đạt', m.khung.querySelectorAll('[data-obchip]').length, 3);
    bam(q(m, '[data-tvinam="truoc"]')); await tick();
    bang('lọc chồng năm trước', m.khung.querySelectorAll('[data-obchip]').length, 1);
    dung('đếm hàng kết quả theo bộ lọc khác', chu(m.khung).indexOf('Tất cả 1') >= 0);
    bang('phép năm', ['2027-01-20', '2026-03-01', '2025-05-01', '2023-01-10', ''].map(function (k) { return m.g.tviNam(k, '2026-12-12'); }), ['sau', 'nay', 'truoc', 'cu', 'trong']);
  });

  await ca('v793 màn Ngày chính thức: không có gì để ghi thì nút khoá; máy chủ báo lỗi tệp thì hiện câu lỗi, không có nút', async function () {
    THUTV = { dong: [tvDong('g1', 'giu')], dem: { giu: 1 } };
    var m = dungMoi(['Accounts Manager']);
    m.g.tviS = m.g.tviKhoi(); m.g.tviS.tep = 'data:x;base64,AAAA';
    await m.g.tviChayThu(); await tick();
    var nut = m.chan.querySelectorAll('[data-tvithat]')[0];
    dung('nút khoá', !!nut && nut.getAttribute('disabled') != null && chu(nut).indexOf('Không có gì cần ghi') >= 0);
    bam(nut); await tick(); await tick();
    bang('bấm nút khoá cũng không ghi', m.goi.filter(function (x) { return x.duong === 'vagabond.chuyen_ho_so.nhap_tv'; }).length, 0);
    m.g.api = function () { return Promise.reject(new Error('Tệp không phải bảng kỳ thử việc (thiếu cột Email).')); };
    await m.g.tviChayThu(); await tick();
    dung('câu lỗi', chu(m.khung).indexOf('Tệp không phải bảng kỳ thử việc') >= 0);
    bang('không có nút ghi', m.chan.querySelectorAll('[data-tvithat]').length, 0);
  });

  await ca('v793 màn Tài khoản: chưa có ảnh hiện chữ cái đầu; đổi ảnh nén rồi gửi đúng hàm kèm mã chống giả mạo; xong thay ảnh ngay; tệp không phải ảnh thì không gửi', async function () {
    var NK = doc('06-nhap-kho-kiem-ke.js');
    var m = dungMoi([]);
    vm.runInNewContext(['acAnhVe', 'acDatAnh', 'acDoiAnh'].map(function (t) { return layHam(NK, t); }).join('\n'), m.g, { filename: '06-nhap-kho-kiem-ke.js' });
    m.g.S.me = { full_name: 'Nhân Viên Mẫu' };
    bang('chưa có ảnh: chữ cái đầu của tên', /<div id="acAnh"[^>]*>M<\/div>/.test(m.g.acAnhVe('')), true);
    dung('có ảnh: thẻ img', m.g.acAnhVe('/files/a.jpg').indexOf('<img id="acAnh" src="/files/a.jpg"') === 0);
    m.khung.innerHTML = '<div id="acAnhThe"><span id="acAnhO">' + m.g.acAnhVe('') + '</span></div>';
    var gui = [];
    m.g.hsNenAnh = function (f, canh, kb) { gui.push(['nen', canh, kb]); return Promise.resolve('BLOB'); };
    m.g.csrfTok = function () { return 'tk'; };
    m.g.File = function (ds, ten, o) { this.ten = ten; this.type = o.type; };
    m.g.FormData = function () { this.ds = []; this.append = function (k, v) { this.ds.push([k, v.ten || v]); }; };
    m.g.fetch = function (url, o) {
      gui.push(['gui', url, o.method, o.headers['X-Frappe-CSRF-Token'], o.body.ds]);
      return Promise.resolve({ ok: true, json: function () { return Promise.resolve({ message: { anh: '/files/anh-dai-dien-moi.jpg' } }); } });
    };
    m.g.document.getElementById = function (id) { return m.khung.querySelectorAll('#' + id)[0] || null; };
    await m.g.acDoiAnh({ type: 'application/pdf', name: 'a.pdf' });
    bang('tệp không phải ảnh không gửi', gui.length, 0);
    await m.g.acDoiAnh({ type: 'image/png', name: 'a.png' }); await tick();
    bang('nén trước khi gửi', gui[0], ['nen', 800, 300]);
    bang('gửi đúng hàm', gui[1].slice(0, 4), ['gui', '/api/method/vagabond.anh_dai_dien.doi_anh', 'POST', 'tk']);
    bang('gửi tệp anh.jpg', gui[1][4], [['file', 'anh.jpg']]);
    bang('ghi vào S.me', m.g.S.me.user_image, '/files/anh-dai-dien-moi.jpg');
    bang('báo đã đổi', m.toast.slice(1), ['Đã đổi ảnh đại diện.']);
    dung('ảnh trên màn đổi ngay', chu(m.khung) === '' && m.khung.querySelectorAll('img').length === 1 && m.khung.querySelectorAll('img')[0].getAttribute('src') === '/files/anh-dai-dien-moi.jpg');
  });

  await ca('v793 Duyệt hồ sơ chuyển từ iPOS: chạy thử đếm, hỏi lại có dòng không duyệt; huỷ thì không ghi; đồng ý gọi duyet_ipos một lần, báo giấy tờ thiếu; không còn hồ sơ thì chỉ báo', async function () {
    var m = dungMoi(['Accounts Manager']);
    var thu = { dong: [], dem: { se_duyet: 3, cho_duyet: 1, nghi: 2 }, ten_kq: { se_duyet: 'Sẽ duyệt', cho_duyet: 'Đang chờ duyệt', nghi: 'Nhân viên đã nghỉ hoặc tắt' } };
    var bao = [];
    m.g.baoTin = function (nd, td) { bao.push([td, nd]); return {}; };
    m.g.api = function (duong, ts) {
      m.goi.push({ duong: duong, ts: ts });
      if (duong === 'vagabond.chuyen_ho_so.chay_thu_duyet') return Promise.resolve(JSON.parse(JSON.stringify(thu)));
      if (duong === 'vagabond.chuyen_ho_so.duyet_ipos') return Promise.resolve({ da_duyet: 3, thieu: [{ muc: 'Căn cước: ảnh căn cước hai mặt', so: 3 }] });
      return Promise.resolve({});
    };
    m.g.chsS = m.g.chsKhoi(); m.g.chsVe();
    dung('có nút Duyệt hồ sơ chuyển từ iPOS', chu(q(m, '[data-chsdi]')).indexOf('Duyệt hồ sơ chuyển từ iPOS') >= 0);
    var ghi = function () { return m.goi.filter(function (x) { return x.duong === 'vagabond.chuyen_ho_so.duyet_ipos'; }).length; };
    m.g._dongY = false;
    bam(q(m, '[data-chsdi]')); await tick(); await tick();
    bang('hỏi lại đúng số', m.g._hoi, 'Duyệt 3 hồ sơ?');
    bang('huỷ thì không ghi', ghi(), 0);
    m.g._dongY = true;
    bam(q(m, '[data-chsdi]')); await tick(); await tick();
    bang('đồng ý thì ghi một lần', ghi(), 1);
    dung('báo số đã duyệt và giấy tờ thiếu', bao.length === 1 && bao[0][1].indexOf('Đã duyệt 3 hồ sơ.') === 0 && bao[0][1].indexOf('Căn cước: ảnh căn cước hai mặt: 3 người') > 0);
    thu = { dong: [], dem: { da_duyet: 5 }, ten_kq: { da_duyet: 'Đã duyệt' } };
    m.g._hoi = '';
    bam(q(m, '[data-chsdi]')); await tick(); await tick();
    bang('không còn hồ sơ thì không hỏi, không ghi', [m.g._hoi, ghi()], ['', 1]);
    dung('báo không còn', bao[1][1].indexOf('Không còn hồ sơ chuyển từ iPOS nào chờ duyệt thay.') === 0 && bao[1][1].indexOf('Đã duyệt: 5') > 0);
    m.g.api = function () { return Promise.reject(new Error('Duyệt hồ sơ nhân sự chỉ Kế toán và giám đốc làm được.')); };
    bam(q(m, '[data-chsdi]')); await tick(); await tick();
    dung('lỗi quyền báo bằng toast', m.toast.indexOf('Duyệt hồ sơ nhân sự chỉ Kế toán và giám đốc làm được.') >= 0);
  });

  console.log('\n  v703 Chuyển hồ sơ: ' + ket.dat + ' ca dat, ' + ket.hong + ' ca hong');
  process.exit(ket.hong ? 1 : 0);
})();
