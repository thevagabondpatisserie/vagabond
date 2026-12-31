/* Ca kiểm HÀNH VI v943: bổ sung hồ sơ trong 30 ngày (anh Việt 22/12/2026).
 *
 * Nạp THẬT 82 (Cài đặt nhân sự), 83 (Hồ sơ nhân sự), 87 (Chấm công) vào DOM giả và bấm đúng chuỗi thao
 * tác: Kế toán chọn mức cho một mục, nhân viên thấy thẻ nhắc ở Chấm công, bấm mở hồ sơ, điền email.
 * Dữ liệu giả.
 *
 * Chạy:  node vagabond/khung/kiem_thu/hanh_vi/ho_so_30_ngay_943.js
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
var TD = doc('60-tuyen-dung.js'), OB = doc('82-onboard.js'), TV = doc('84-thu-viec.js'), NV = doc('85-nhan-vien.js'), CHS = doc('86-chuyen-ho-so.js'), CC = ['87-cham-cong.js', '88-duyet-ns.js', '89-xep-lich.js', '90-bang-cong.js', '91-cai-dat-cham-cong.js', '92-dang-ky-ca.js', '93-quyen-ns.js', '94-nhan-su-them.js'].map(doc);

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

var HS = doc('83-ho-so-nhan-su.js');
var TRA_THEO = {};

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
    /* v706: go và back có chồng màn thật, để ca kiểm đúng đường lùi. */
    go: function (fn, rep) { if (rep && that.S.stack.length) that.S.stack[that.S.stack.length - 1] = fn; else that.S.stack.push(fn); return fn(); },
    back: function () { that.S.stack.pop(); var f = that.S.stack[that.S.stack.length - 1]; return f ? f() : null; },
    busy: function () {},
    toast: function (m) { toastDs.push(m); },
    navigator: { clipboard: { writeText: function () { return Promise.resolve(); } } },
    api: function (duong, ts) {
      goi.push({ duong: duong, ts: ts });
      var t = TRA_THEO[duong];
      if (t instanceof Error) return Promise.reject(t);
      return Promise.resolve(JSON.parse(JSON.stringify(t === undefined ? { ok: 1 } : (typeof t === 'function' ? t(ts) : t))));
    }
  };
  that.window = that;
  vm.runInNewContext(HAM, that, { filename: 'ham-nen.js' });
  vm.runInNewContext(TD, that, { filename: '60-tuyen-dung.js' });
  vm.runInNewContext(OB, that, { filename: '82-onboard.js' });
  vm.runInNewContext(HS, that, { filename: '83-ho-so-nhan-su.js' });
  vm.runInNewContext(TV, that, { filename: '84-thu-viec.js' });
  vm.runInNewContext(NV, that, { filename: '85-nhan-vien.js' });
  vm.runInNewContext(CHS, that, { filename: '86-chuyen-ho-so.js' });
  CC.forEach(function (m, i) { vm.runInNewContext(m, that, { filename: 'cc-' + i + '.js' }); });
  that.hoiCo = function (td) { that._hoi = td; return Promise.resolve(that._dongY !== false); };
  that.hoiChu = function (td, nhan) { that._hoiChu = (that._hoiChu || []).concat([nhan]); return Promise.resolve((that._traLoi || []).shift()); };
  that.hoiNgay = function () { return Promise.resolve((that._ngay || []).shift() || ''); };
  that.hoiChonNhieu = function () { return Promise.resolve(that._chonNhieu || null); };
  that.obDmy = function (s) { var m = String(s || '').match(/^(\d{4})-(\d{2})-(\d{2})/); return m ? m[3] + '/' + m[2] + '/' + m[1] : ''; };
  /* Màn khác mà các màn này mở: ghi lại để ca kiểm biết đã mở đúng màn với đúng mã. */
  that.scrObPhieu = function (uv, ma) { diDen.push(['onboard', uv || '', ma || '']); };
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

function goiCua(m, d) { return m.goi.filter(function (x) { return x.duong === d; }); }
function luaChon(s, ch) { var ds = s.querySelectorAll('.shi'); for (var i = 0; i < ds.length; i++) if (chu(ds[i]).indexOf(ch) === 0) return ds[i]; return null; }

function cc(nhac) {
  return { co_ho_so: 1, dong_y: { anh: 0, vi_tri: 0, thiet_bi: 1 }, nut: { viec: 'vao', chu: 'Vào ca' }, bay_gio: '2026-12-22 05:52',
    ca: { ma: 'L1', ten_ca: 'Full Sáng', gio: '06:00 - 14:30', ten_ngay: 'Hôm nay 22/12', diem: 'Điểm Mẫu' }, chup_anh: 0, kiem: 'wifi',
    dk: [{ k: 'wifi', ok: 1, chu: 'Wifi công ty' }], gan_day: [], nhac_hs: nhac };
}
var NHAC = { ma: 'HSNS-GIA-1', so: 2, cau: 'Còn thiếu: Học vấn và giấy tờ (sơ yếu lý lịch); Công việc ở tiệm (email)', han: '2027-01-10', con: 19, tt: 'cho_lam', chu: 'Còn 19 ngày', cho_duyet: 0 };
function hoSo(them) {
  return Object.assign({ ma: 'HSNS-GIA-1', trang_thai: 'Đã duyệt', nhan: ['Đã duyệt', 'g'], ban_luu: 7, la_chu: 1, duyet_duoc: 0, quyen: { luu: 0, gui: 0, duyet: 0, tra_lai: 0 },
    ho_ten: 'Nguyễn Thử Nghiệm', email: '', sdt: '0900000318', ten_bo_phan: 'Quầy', ngay_bat_dau: '2026-12-11', bo_sung: 1,
    phan: [{ k: 'co_ban', ten: 'Thông tin cơ bản', mo: 'Ngày sinh', tt: 'xong', thieu: [], thieu_han: [], sua: 0, bi_tra: 0 },
      { k: 'hoc_van', ten: 'Học vấn và giấy tờ', mo: 'Bằng THPT', tt: 'han', thieu: [], thieu_han: ['Sơ yếu lý lịch'], sua: 1, bi_tra: 0 }],
    xong: 1, tong: 2, che_do: { syll: 'han' }, ho_so: { trinh_do: 'THPT', bang_cap: [], chung_chi: [], tep: {} }, da_dong_y: 1, thieu: [], phan_tra_lai: [], nen: { canh_dai: 1600, kb: 500 },
    chon: { trinh_do: ['THPT'], gioi_tinh: [], hon_nhan: [] }, nhat_ky: [],
    nhac: { so: 2, thieu: ['Học vấn và giấy tờ: sơ yếu lý lịch', 'Công việc ở tiệm: email'], cau: '', han: '2027-01-10', con: 19, tt: 'cho_lam', chu: 'Còn 19 ngày' },
    cong_viec: { ten: 'Công việc ở tiệm', gt: { ho_ten: 'Nguyễn Thử Nghiệm', bo_phan: 'QUAY', ten_bo_phan: 'Quầy', chi_nhanh: 'Điểm Mẫu', ngay_bat_dau: '2026-12-11', loai_nv: 'Toàn thời gian', email: '' },
      thieu: [], thieu_han: ['Email'], sua: 0, sua_email: 1, bi_tra: 0 } }, them || {});
}

(async function () {
  await ca('Chấm công: thẻ nhắc ngay dưới nút (v1295), nút chấm vẫn bấm được; bấm thẻ mở đúng hồ sơ; đủ rồi thì không còn thẻ', async function () {
    TRA_THEO = { 'vagabond.cham_cong.cua_toi': cc(NHAC), 'vagabond.cham_cong.cham': { ok: 1, loai: 'Vào ca', luc: '05:52' }, 'vagabond.ho_so_nhan_su.xem': hoSo() };
    var m = dungMoi([]);
    await m.g.scrCc(); await tick();
    var c = chu(m.khung);
    dung('nút chấm đứng trước, thẻ ngay sau, trước lời chào', c.indexOf('Vào ca') < c.indexOf('Hồ sơ còn thiếu 2 mục') && c.indexOf('Hồ sơ còn thiếu 2 mục') < c.indexOf('Chào'));
    dung('có hạn', c.indexOf('Còn 19 ngày') >= 0);
    bam(q(m, '[data-cccham]')); await tick(); await tick(); await tick();
    bang('nhắc không chặn chấm công', goiCua(m, 'vagabond.cham_cong.cham').length, 1);
    dung('chấm xong thẻ vẫn còn', chu(m.khung).indexOf('Hồ sơ còn thiếu') >= 0);
    bam(q(m, '[data-ccnhachs]')); await tick(); await tick();
    bang('mở đúng hồ sơ', goiCua(m, 'vagabond.ho_so_nhan_su.xem').map(function (x) { return x.ts.ma; }), ['HSNS-GIA-1']);
    bang('đang ở màn hồ sơ', m.g._t, 'Hồ sơ nhân sự');
    TRA_THEO['vagabond.cham_cong.cua_toi'] = cc(null);
    m = dungMoi([]);
    await m.g.scrCc(); await tick();
    dung('không còn thẻ', !q(m, '[data-ccnhachs]'));
    TRA_THEO['vagabond.cham_cong.cua_toi'] = cc(Object.assign({}, NHAC, { cho_duyet: 1 }));
    m = dungMoi([]);
    await m.g.scrCc(); await tick();
    dung('chờ duyệt nói rõ chưa bổ sung được', chu(m.khung).indexOf('duyệt xong là bổ sung tiếp') >= 0);
  });

  await ca('Chấm công: cảnh báo không được chấm công hiện trên thẻ, quá hạn vẫn bấm chấm được', async function () {
    var cau = 'Đã quá hạn từ 18/12/2026. Bổ sung ngay, nếu không bạn sẽ không được chấm công nữa.';
    TRA_THEO = { 'vagabond.cham_cong.cua_toi': cc(Object.assign({}, NHAC, { tt: 'qua_han', con: -4, chu: 'Quá hạn 4 ngày', canh_bao: cau })), 'vagabond.cham_cong.cham': { ok: 1, loai: 'Vào ca', luc: '05:52' } };
    var m = dungMoi([]);
    await m.g.scrCc(); await tick();
    dung('có câu cảnh báo', chu(q(m, '[data-ccnhaccb]')).indexOf(cau) >= 0);
    bam(q(m, '[data-cccham]')); await tick(); await tick(); await tick();
    bang('nút chấm vẫn chạy', goiCua(m, 'vagabond.cham_cong.cham').length, 1);
    TRA_THEO['vagabond.cham_cong.cua_toi'] = cc(Object.assign({}, NHAC, { canh_bao: '' }));
    m = dungMoi([]);
    await m.g.scrCc(); await tick();
    dung('không có câu thì không vẽ dòng trống', !q(m, '[data-ccnhaccb]'));
  });

  await ca('Kế toán bấm Cho tải lại: hỏi lý do, gửi đúng tệp; nhân viên thấy lý do, chỉ tệp đó có nút Tải lại; Giữ tệp này gửi mo 0', async function () {
    var T = { syll: { ten: 'syll.jpg', kb: 90, loai: 'anh', mo_lai: '', thay: 0 }, kham_sk: { ten: 'kham.jpg', kb: 80, loai: 'anh', mo_lai: '', thay: 0 } };
    var kt = hoSo({ la_chu: 0, bo_sung: 0, cho_mo_lai: 1, nhac: null }); kt.ho_so.tep = JSON.parse(JSON.stringify(T)); kt.phan[1].sua = 0; kt.phan[1].thieu_han = [];
    var sau = JSON.parse(JSON.stringify(kt)); sau.ban_luu = 8; sau.ho_so.tep.syll.mo_lai = 'Ảnh mờ'; sau.phan[1].tai_lai = ['Sơ yếu lý lịch'];
    TRA_THEO = { 'vagabond.ho_so_nhan_su.xem': kt, 'vagabond.ho_so_nhan_su.mo_lai_tep': sau };
    var m = dungMoi(['Accounts Manager']);
    await m.g.scrHsns('HSNS-GIA-1'); await tick();
    bam(q(m, '[data-hsphan="hoc_van"]')); await tick();
    dung('Kế toán không có nút Tải lại, Xoá', !q(m, '[data-hstai]') && !q(m, '[data-hsxoatep]'));
    bam(q(m, '[data-hsmolai="syll"]')); await tick();
    bam(sheet(m).querySelectorAll('[data-y]')[0]); await tick();
    bang('thiếu lý do thì không gửi', goiCua(m, 'vagabond.ho_so_nhan_su.mo_lai_tep').length, 0);
    bam(q(m, '[data-hsmolai="syll"]')); await tick();
    sheet(m).querySelectorAll('textarea')[0].value = 'Ảnh mờ';
    bam(sheet(m).querySelectorAll('[data-y]')[0]); await tick(); await tick();
    var g = goiCua(m, 'vagabond.ho_so_nhan_su.mo_lai_tep');
    bang('gửi đúng', [g.length, g[0].ts.khe, g[0].ts.ly_do, g[0].ts.mo, g[0].ts.ban_luu], [1, 'syll', 'Ảnh mờ', 1, 7]);
    dung('hiện Chờ tải lại', chu(m.khung).indexOf('Chờ tải lại') >= 0);
    bam(q(m, '[data-hsgiutep="syll"]')); await tick(); await tick();
    g = goiCua(m, 'vagabond.ho_so_nhan_su.mo_lai_tep');
    bang('Giữ tệp này', [g.length, g[1].ts.mo, g[1].ts.khe], [2, 0, 'syll']);
    var nv = JSON.parse(JSON.stringify(sau)); nv.la_chu = 1; nv.cho_mo_lai = 0; nv.bo_sung = 1; nv.ho_so.tep.syll.thay = 1;
    TRA_THEO = { 'vagabond.ho_so_nhan_su.xem': nv };
    m = dungMoi([]);
    await m.g.scrHsns('HSNS-GIA-1'); await tick();
    dung('phần có nhãn Cần tải lại', chu(q(m, '[data-hsphan="hoc_van"]')).indexOf('Cần tải lại: Sơ yếu lý lịch') >= 0);
    bam(q(m, '[data-hsphan="hoc_van"]')); await tick();
    bang('chỉ tệp đó tải lại được', m.khung.querySelectorAll('[data-hstai]').map(function (x) { return x.getAttribute('data-hstai'); }), ['syll']);
    dung('thấy lý do, không có nút của Kế toán', chu(m.khung).indexOf('Lý do: Ảnh mờ') >= 0 && !q(m, '[data-hsgiutep]') && !q(m, '[data-hsmolai]'));
  });

  await ca('Hồ sơ đã duyệt còn thiếu: ghi rõ mục, hạn; phần Công việc chỉ mở ô Email, lưu gửi đúng email và bản lưu', async function () {
    TRA_THEO = { 'vagabond.ho_so_nhan_su.xem': hoSo(), 'vagabond.ho_so_nhan_su.luu_cong_viec': hoSo({ ban_luu: 8 }) };
    var m = dungMoi([]);
    await m.g.scrHsns('HSNS-GIA-1'); await tick();
    var c = chu(m.khung);
    dung('nhãn Bổ sung sau', c.indexOf('Bổ sung sau') >= 0);
    dung('nêu hạn', c.indexOf('hạn 10/01/2027 (còn 19 ngày)') >= 0);
    bam(q(m, '[data-hscv]')); await tick();
    bang('chỉ có ô Email', m.khung.querySelectorAll('[data-hscvo]').map(function (x) { return x.getAttribute('data-hscvo'); }), ['email']);
    q(m, '[data-hscvo="email"]').value = 'nghiem@example.com';
    dung('không bày ô đổi bộ phận, loại nhân viên', !q(m, '[data-hscvbp]') && !q(m, '[data-hscvlnv]'));
    bam(q(m, '[data-hscvluu]')); await tick();
    var g = goiCua(m, 'vagabond.ho_so_nhan_su.luu_cong_viec');
    bang('lưu một lần', [g.length, g[0].ts.ma, g[0].ts.ban_luu, JSON.parse(g[0].ts.du_lieu).email], [1, 'HSNS-GIA-1', 7, 'nghiem@example.com']);
    dung('báo đã lưu', m.toast.join(' ').indexOf('Đã lưu email') >= 0);
  });

  await ca('v963 hồ sơ đã duyệt vừa còn thiếu vừa tự sửa được: có thẻ tự sửa, câu ghi không bảo báo Kế toán việc nhân viên tự làm được; phần khoá chỉ đúng chỗ sửa', async function () {
    TRA_THEO = { 'vagabond.ho_so_nhan_su.xem': hoSo({ tu_sua: 1, tk_cho: null }) };
    var m = dungMoi([]);
    await m.g.scrHsns('HSNS-GIA-1'); await tick();
    var c = chu(m.khung);
    dung('thẻ tự sửa', !!q(m, '[data-hstusua]') && !!q(m, '[data-hsdoitk]'));
    dung('vẫn nêu hạn bổ sung', c.indexOf('hạn 10/01/2027') >= 0);
    dung('chỉ căn cước, ngày sinh mới báo Kế toán', c.indexOf('Ngày sinh, căn cước đã có thì không sửa được') >= 0 && c.indexOf('Thông tin đã có không sửa được') < 0);
    m.g.hsPhanVe(hoSo({ tu_sua: 1, tk_cho: null, bo_sung: 0 }), 'co_ban'); await tick();
    dung('phần khoá chỉ chỗ sửa', chu(m.khung).indexOf('tài khoản nhận lương ở màn Hồ sơ nhân sự') >= 0);
  });

  await ca('Chưa gửi: đủ mục bắt buộc, còn mục 30 ngày thì Gửi duyệt sáng và nói rõ gửi được', async function () {
    var k = hoSo({ trang_thai: 'Chưa gửi', nhan: ['Chưa gửi', 'y'], bo_sung: 0, quyen: { luu: 1, gui: 1 } });
    k.cong_viec.sua = 1; k.cong_viec.sua_email = 0;
    TRA_THEO = { 'vagabond.ho_so_nhan_su.xem': k };
    var m = dungMoi([]);
    await m.g.scrHsns('HSNS-GIA-1'); await tick();
    dung('nói không cần chờ đủ', chu(m.khung).indexOf('không cần chờ đủ mới gửi') >= 0);
    bam(q(m, '[data-hsgui]')); await tick();
    dung('hỏi lại trước khi gửi, không báo thiếu', !!sheet(m) && m.toast.length === 0);
    bam(sheet(m).querySelectorAll('[data-y]')[0]); await tick();
    bang('đã gửi', goiCua(m, 'vagabond.ho_so_nhan_su.gui').length, 1);
  });

  await ca('Cài đặt nhân sự: chọn Bổ sung trong 30 ngày cho một mục rồi Lưu thì gửi đúng mức', async function () {
    var CD = { tho: {}, dung: {}, mac_dinh: {}, email_phong_nhan_su: [], tai_khoan_chon: [], thu_viec: {}, ho_so: { tho: {}, mac_dinh: {}, ten: {},
      muc: [{ k: 'syll', ten_phan: 'Học vấn và giấy tờ', ten: 'Sơ yếu lý lịch', mac_dinh: 'bb', dung: 'khong', khoa: 0 }] } };
    TRA_THEO = { 'vagabond.onboard.cai_dat_xem': CD, 'vagabond.onboard.cai_dat_luu': CD };
    var m = dungMoi(['System Manager', 'Giám đốc', 'Accounts Manager']);
    await m.g.scrNsCaiDat(); await tick();
    bam(q(m, '[data-nscdmuc="syll"]')); await tick();
    bam(luaChon(sheet(m), 'Bổ sung trong 30 ngày')); await tick();
    dung('nhãn mức mới', chu(q(m, '[data-nscdmuc="syll"]')).indexOf('Trong 30 ngày') >= 0);
    bam(q(m, '[data-nscdluu]')); await tick();
    var g = goiCua(m, 'vagabond.onboard.cai_dat_luu');
    bang('gửi đúng mức', [g.length, JSON.parse(JSON.parse(g[0].ts.du_lieu).muc_ho_so).syll], [1, 'han']);
  });

  console.log('\n  v943 bổ sung hồ sơ 30 ngày: ' + ket.dat + ' ca dat, ' + ket.hong + ' ca hong');
  process.exit(ket.hong ? 1 : 0);
})();
