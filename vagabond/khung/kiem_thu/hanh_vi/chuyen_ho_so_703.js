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
      if (duong === 'vagabond.chuyen_ho_so.chay_thu') return Promise.resolve(JSON.parse(JSON.stringify(THU)));
      if (duong === 'vagabond.chuyen_ho_so.chuyen_that') return Promise.resolve({ so: ts && JSON.parse(ts.chon).length, tao: JSON.parse(ts.chon).map(function (m, i) { return { ho_so: 'HS-' + m, co_tai_khoan: i ? 0 : 1 }; }) });
      return Promise.resolve({ ok: 1 });
    }
  };
  that.window = that;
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

  console.log('\n  v703 Chuyển hồ sơ: ' + ket.dat + ' ca dat, ' + ket.hong + ' ca hong');
  process.exit(ket.hong ? 1 : 0);
})();
