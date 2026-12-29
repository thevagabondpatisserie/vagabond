/* Ca kiểm HÀNH VI #762: Xếp lịch có chip Tất cả ở hàng Bộ phận, + Thêm người xem đủ người các bộ phận
 * được phép, gắn đúng ca riêng. Khung DOM giả chép từ cham_cong_703.js, máy chủ giả trả đúng hình dạng
 * cham_cong.xep_lich_xem. Dữ liệu giả.
 *
 * Chạy:  node vagabond/khung/kiem_thu/hanh_vi/xep_lich_tat_ca_762.js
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

var TRA = null, MOI = null, NVKQ = null, TRA_THEO = {};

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
  require('./loc_gon_that.js')(that); require('./quyen_o_that.cjs')(that);
  vm.runInNewContext(HAM, that, { filename: 'ham-nen.js' });
  vm.runInNewContext(TD, that, { filename: '60-tuyen-dung.js' });
  vm.runInNewContext(OB, that, { filename: '82-onboard.js' });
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

var HN = '2026-12-01';
function goiCua(m, d) { return m.goi.filter(function (x) { return x.duong === d; }); }
function nutTheoChu(el, ch) { var ds = el.querySelectorAll('button'); for (var i = 0; i < ds.length; i++) if (chu(ds[i]).indexOf(ch) >= 0) return ds[i]; return null; }
function luaChon(s, ch) { var ds = s.querySelectorAll('.shi'); for (var i = 0; i < ds.length; i++) if (chu(ds[i]).indexOf(ch) === 0) return ds[i]; return null; }

(async function () {
  /* Dữ liệu giả: 2 điểm, 3 bộ phận (BP1 Bảo vệ, BP2 Bếp, BP3 Phục vụ); ca chung "Full Sáng" (định biên 1),
     ca riêng Bếp "Ca bếp"; hai người trùng tên ở hai bộ phận; một người đã nghỉ ngày 01/12. */
  function kqTatCa(them) {
    return Object.assign({ tuan: '2026-11-30', diem: 'd1', bo_phan: '', tat_ca: 1, ds_xem: ['BP1', 'BP2', 'BP3'], hom_nay: HN,
      ds_diem: [{ ma: 'd1', ten: 'Điểm Một' }, { ma: 'd2', ten: 'Điểm Hai' }],
      ds_bo_phan: [{ ma: 'BP1', ten: 'Bảo vệ' }, { ma: 'BP2', ten: 'Bếp' }, { ma: 'BP3', ten: 'Phục vụ' }],
      ca: [{ ma: 'fs', ten: 'Full Sáng', vao: '06:00', ra: '14:30', so_nguoi: 1, bo_phan: [] },
        { ma: 'cb', ten: 'Ca bếp', vao: '07:00', ra: '15:00', so_nguoi: 2, bo_phan: ['BP2'] }],
      nhan_vien: [{ nhan_vien: 'E1', ho_ten: 'Nguyễn An', bo_phan: 'BP1', loai_nv: 'Toàn thời gian' },
        { nhan_vien: 'E2', ho_ten: 'Nguyễn An', bo_phan: 'BP2', loai_nv: 'Bán thời gian' },
        { nhan_vien: 'E3', ho_ten: 'Trần Bình', bo_phan: 'BP2' },
        { nhan_vien: 'E4', ho_ten: 'Lê Chi', bo_phan: 'BP3' },
        { nhan_vien: 'E4', ho_ten: 'Lê Chi', bo_phan: 'BP3' },
        { nhan_vien: 'E5', ho_ten: 'Phạm Dung', bo_phan: 'BP3' }],
      nghi: { E5: ['2026-12-01'] },
      dong: [{ ma: 'L1', ngay: '2026-12-01', ca: 'fs', nhan_vien: 'E1', ho_ten: 'Nguyễn An', bo_phan: 'BP1', trang_thai: 'Đã gửi', gio_vao: '06:00', gio_ra: '14:30', da_cham: 0 },
        { ma: 'L2', ngay: '2026-12-01', ca: 'fs', nhan_vien: 'E4', ho_ten: 'Lê Chi', bo_phan: 'BP3', trang_thai: 'Nháp', gio_vao: '06:00', gio_ra: '14:30', da_cham: 0 }],
      mau: [] }, them || {});
  }
  function kqMot(bp) {
    var k = kqTatCa({ tat_ca: 0, bo_phan: bp, ds_xem: [], mau: [{ ma: 'm1', ten: 'Tuần thường', so_ca: 3, ngay_luu: '2026-11-20' }] });
    k.ca = k.ca.filter(function (c) { return !c.bo_phan.length || c.bo_phan.indexOf(bp) >= 0; });
    k.nhan_vien = k.nhan_vien.filter(function (n) { return n.bo_phan === bp; }).slice(0, bp === 'BP3' ? 1 : 9);
    k.dong = k.dong.filter(function (r) { return r.bo_phan === bp; });
    return k;
  }
  function moMan(xem) {
    TRA_THEO = { 'vagabond.cham_cong.xep_lich_xem': xem, 'vagabond.cham_cong.xep_them': { ma: 'L9' } };
    var m = dungMoi(['Accounts Manager']);
    m.g.xepS = { tuan: '', diem: '', bo_phan: '', ngay: '', tat_ca: 0 };
    return m;
  }

  await ca('hàng Bộ phận: chip Tất cả đứng đầu, trước Bảo vệ; hàng Điểm làm giữ nguyên; chip cao 44', async function () {
    var m = moMan(function (ts) { return ts.tat_ca ? kqTatCa() : kqMot('BP1'); });
    await m.g.scrXepLich(); await tick();
    var html = m.khung.innerHTML;
    var tc = html.indexOf('data-xlbptc'), bv = html.indexOf('data-xlbp="BP1"');
    dung('có Tất cả', tc > 0);
    dung('Tất cả trước Bảo vệ', tc < bv);
    dung('hàng Điểm làm trước hàng Bộ phận', html.indexOf('data-xldiem="d2"') < tc);
    dung('chip cao 44', /min-height:44px/.test(q(m, '[data-xlbptc]').getAttribute('style')));
    dung('mặc định chưa chọn Tất cả', chu(m.khung).indexOf('Đang xem tất cả bộ phận') < 0);
  });

  await ca('bấm Tất cả: gọi máy chủ với cờ tat_ca riêng (bo_phan rỗng), giữ Điểm làm đang chọn; thẻ ca ghi bộ phận, tên người ghi bộ phận', async function () {
    var m = moMan(function (ts) { var k = ts.tat_ca ? kqTatCa() : kqMot('BP1'); k.diem = ts.diem || 'd1'; return k; });
    m.g.xepS.diem = 'd2';
    await m.g.scrXepLich(); await tick();
    bam(q(m, '[data-xlbptc]')); await tick(); await tick();
    var g = goiCua(m, 'vagabond.cham_cong.xep_lich_xem'), cuoi = g[g.length - 1].ts;
    bang('cờ riêng', [cuoi.tat_ca, cuoi.bo_phan, cuoi.diem], [1, '', 'd2']);
    bang('trạng thái màn', [m.g.xepS.tat_ca, m.g.xepS.bo_phan, m.g.xepS.diem], [1, '', 'd2']);
    var c = chu(m.khung);
    dung('ca chung ghi rõ', c.indexOf('Full Sáng · ca chung') >= 0);
    dung('ca riêng ghi bộ phận', c.indexOf('Ca bếp · Bếp') >= 0);
    dung('người ghi bộ phận', c.indexOf('Nguyễn An · Bảo vệ') >= 0 && c.indexOf('Lê Chi · Phục vụ') >= 0);
    dung('không chip định biên gộp', c.indexOf('Đủ 1') < 0 && c.indexOf('Thiếu') < 0);
    dung('thẻ nói rõ phạm vi', c.indexOf('Đang xem tất cả bộ phận') >= 0);
    dung('lời giải thích nằm DƯỚI + Thêm người (luật 17)', c.indexOf('Đang xem tất cả bộ phận') > c.lastIndexOf('+ Thêm người'));
    var gh = q(m, '[data-xltcghi]');
    dung('lời giải thích thu một dòng, bấm mới mở', !!gh && gh.tagName.toLowerCase() === 'details' && !gh.getAttribute('open') && !!gh.querySelector('summary'));
    dung('Tất cả đang chọn, Bảo vệ không', /aria-pressed="true"|background:#4338ca/.test(q(m, '[data-xlbptc]').getAttribute('style') + (q(m, '[data-xlbptc]').getAttribute('aria-pressed') || '')));
  });

  await ca('+ Thêm người ở ca chung khi xem Tất cả: đủ người mọi bộ phận được phép, mỗi người một dòng, trùng tên phân biệt bằng bộ phận, người nghỉ hiện mờ', async function () {
    var m = moMan(function () { return kqTatCa(); });
    m.g.xepS.tat_ca = 1;
    await m.g.scrXepLich(); await tick();
    bam(q(m, '[data-xlthem="fs"]')); await tick();
    var s = sheet(m); dung('mở chọn người', !!s);
    var dong = s.querySelectorAll('.shi').map(function (x) { return chu(x); });
    bang('đủ 5 người, không lặp Lê Chi', dong.length, 5);
    dung('Nguyễn An ở Bảo vệ', dong.some(function (x) { return x.indexOf('Nguyễn An') === 0 && x.indexOf('Bảo vệ') > 0; }));
    dung('Nguyễn An ở Bếp', dong.some(function (x) { return x.indexOf('Nguyễn An') === 0 && x.indexOf('Bếp') > 0; }));
    dung('người nghỉ mờ', dong.some(function (x) { return x.indexOf('Phạm Dung (không thêm được)') === 0 && x.indexOf('Đã duyệt nghỉ') > 0; }));
    dung('người đã có ca cùng giờ mờ', dong.some(function (x) { return x.indexOf('Lê Chi (không thêm được)') === 0; }));
    dung('không hiện mã khi trùng tên khác bộ phận', dong.join('|').indexOf('E1') < 0 && dong.join('|').indexOf('E2') < 0);
  });

  await ca('+ Thêm người ở ca riêng của Bếp khi xem Tất cả: chỉ người Bếp; chọn Nguyễn An (Bếp) gọi đúng mã E2, đúng ca, đúng điểm', async function () {
    var m = moMan(function () { return kqTatCa(); });
    m.g.xepS.tat_ca = 1;
    await m.g.scrXepLich(); await tick();
    bam(q(m, '[data-xlthem="cb"]')); await tick();
    var s = sheet(m), dong = s.querySelectorAll('.shi').map(function (x) { return chu(x); });
    bang('hai người Bếp', dong.length, 2);
    dung('không người bộ phận khác', dong.join('|').indexOf('Bảo vệ') < 0 && dong.join('|').indexOf('Lê Chi') < 0);
    bam(luaChon(s, 'Nguyễn An')); await tick(); await tick();
    var g = goiCua(m, 'vagabond.cham_cong.xep_them');
    bang('gắn đúng', [g.length, g[0].ts.nhan_vien, g[0].ts.ca, g[0].ts.ngay_ca, g[0].ts.diem], [1, 'E2', 'cb', '2026-12-01', 'd1']);
  });

  await ca('v948 xem Tất cả: Gửi lịch, Chép tuần trước, Nhận hết bấm được, gọi máy chủ kèm cờ tat_ca, đúng điểm và tuần; hỏi lại nói rõ số ca từng bộ phận; Mẫu lịch, Xuất Excel vẫn theo một bộ phận', async function () {
    var k = kqTatCa(); k.dong.push({ ma: 'L7', ngay: '2026-12-01', ca: 'fs', nhan_vien: 'E3', ho_ten: 'Trần Bình', bo_phan: 'BP2', trang_thai: 'Đăng ký', gio_vao: '06:00', gio_ra: '14:30', da_cham: 0 },
      { ma: 'L8', ngay: '2026-12-02', ca: 'cb', nhan_vien: 'E2', ho_ten: 'Nguyễn An', bo_phan: 'BP2', trang_thai: 'Nháp', gio_vao: '07:00', gio_ra: '15:00', da_cham: 0 },
      { ma: 'L9', ngay: '2026-12-03', ca: 'cb', nhan_vien: 'E2', ho_ten: 'Nguyễn An', bo_phan: 'BP2', trang_thai: 'Nháp', gio_vao: '07:00', gio_ra: '15:00', da_cham: 0 });
    var m = moMan(function () { return k; }), hoi = [];
    m.g.hoiCo = function (a, b) { hoi.push(a + ' ' + b); return Promise.resolve(true); };
    m.g.xepS.tat_ca = 1;
    await m.g.scrXepLich(); await tick();
    ['[data-xlmau]', '[data-xlxuat]'].forEach(function (x) { dung('không có ' + x, !q(m, x)); });
    dung('không còn câu bắt chọn bộ phận', chu(m.chan).indexOf('Chọn một bộ phận') < 0);
    var muon = { tuan: '2026-11-30', diem: 'd1', bo_phan: '', tat_ca: 1 };
    var cap = [['[data-xlgui]', 'gui_lich'], ['[data-xlchep]', 'chep_tuan_truoc'], ['[data-xlnhanhet]', 'xep_nhan_het']];
    for (var i = 0; i < cap.length; i++) {
      bam(q(m, cap[i][0])); await tick(); await tick();
      var g = goiCua(m, 'vagabond.cham_cong.' + cap[i][1]);
      bang(cap[i][1], g.map(function (x) { return x.ts; }), [muon]);
    }
    dung('hỏi trước khi gửi có số ca và bộ phận: ' + hoi[0], hoi[0].indexOf('Gửi 3 ca của tất cả bộ phận?') === 0 && hoi[0].indexOf('Bếp 2, Phục vụ 1.') > 0);
    dung('hỏi chép nói tất cả bộ phận', hoi[1].indexOf('của tất cả bộ phận đang xem được chép sang tuần') > 0);
    dung('hỏi nhận hết đếm đăng ký', hoi[2].indexOf('Bếp 1.') > 0);
    dung('vẫn nhận từng ca', !!q(m, '[data-xlnhan="L7"]'));
  });

  await ca('v948 xem Tất cả mà không có nháp: nút Gửi lịch cả tuần mờ; chọn một bộ phận thì gọi như cũ, không kèm cờ tat_ca', async function () {
    var k = kqTatCa(); k.dong = [k.dong[0]];
    var m = moMan(function (ts) { return ts.tat_ca ? k : kqMot('BP3'); });
    m.g.xepS.tat_ca = 1;
    await m.g.scrXepLich(); await tick();
    dung('nút mờ', q(m, '[data-xlgui]').getAttribute('disabled') !== null);
    bam(q(m, '[data-xlbp="BP3"]')); await tick(); await tick();
    bam(q(m, '[data-xlgui]')); await tick(); await tick();
    bang('một bộ phận', goiCua(m, 'vagabond.cham_cong.gui_lich').map(function (x) { return x.ts; }), [{ tuan: '2026-11-30', diem: 'd1', bo_phan: 'BP3' }]);
  });

  await ca('v948 xepDemBp: nhiều hơn bốn bộ phận thì gọn còn bốn tên và số còn lại', async function () {
    var g = dungMoi([]).g, ds = [], bp = [];
    for (var i = 1; i <= 6; i++) { bp.push({ ma: 'B' + i, ten: 'Bộ ' + i }); for (var j = 0; j < i; j++) ds.push({ bo_phan: 'B' + i, trang_thai: 'Nháp' }); }
    ds.push({ bo_phan: 'B1', trang_thai: 'Đã gửi' });
    var r = g.xepDemBp({ ds_bo_phan: bp, dong: ds }, 'Nháp');
    bang('gọn', [r.so, r.chu], [21, 'Bộ 6 6, Bộ 5 5, Bộ 4 4, Bộ 3 3 và 2 bộ phận nữa']);
  });

  await ca('Tất cả, một bộ phận, Tất cả: mỗi lần đổi đúng cờ; chọn Bếp thì có lại Gửi lịch và Mẫu lịch; danh sách người chỉ còn Bếp', async function () {
    var m = moMan(function (ts) { return ts.tat_ca ? kqTatCa() : kqMot(ts.bo_phan || 'BP1'); });
    await m.g.scrXepLich(); await tick();
    bam(q(m, '[data-xlbptc]')); await tick(); await tick();
    bam(q(m, '[data-xlbp="BP2"]')); await tick(); await tick();
    var g = goiCua(m, 'vagabond.cham_cong.xep_lich_xem'), t = g[g.length - 1].ts;
    bang('chọn Bếp', [t.tat_ca, t.bo_phan], [0, 'BP2']);
    dung('có Gửi lịch', !!q(m, '[data-xlgui]'));
    dung('có Mẫu lịch', !!q(m, '[data-xlmau="luu"]'));
    bam(q(m, '[data-xlthem="fs"]')); await tick();
    bang('ca chung lúc chọn Bếp: người Bếp', sheet(m).querySelectorAll('.shi').length, 2);
    m.tai.body.children = m.tai.body.children.filter(function (x) { return x === m.khung || x === m.chan; });
    bam(q(m, '[data-xlbptc]')); await tick(); await tick();
    g = goiCua(m, 'vagabond.cham_cong.xep_lich_xem'); t = g[g.length - 1].ts;
    bang('về Tất cả', [t.tat_ca, t.bo_phan], [1, '']);
    dung('thẻ Tất cả', chu(m.khung).indexOf('Đang xem tất cả bộ phận') >= 0);
  });

  await ca('đổi nhanh: lượt đọc cũ trả muộn không ghi đè màn mới (Tất cả trả sau Bếp)', async function () {
    var cho = [];
    TRA_THEO = { 'vagabond.cham_cong.xep_lich_xem': function () { return null; } };
    var m = dungMoi(['Accounts Manager']);
    m.g.xepS = { tuan: '', diem: '', bo_phan: '', ngay: '', tat_ca: 1 };
    m.g.api = function (duong, ts) {
      return new Promise(function (ok) { cho.push(function () { ok(JSON.parse(JSON.stringify(ts.tat_ca ? kqTatCa() : kqMot(ts.bo_phan || 'BP2')))); }); });
    };
    var p1 = m.g.scrXepLich();
    m.g.xepS.tat_ca = 0; m.g.xepS.bo_phan = 'BP2';
    var p2 = m.g.scrXepLich();
    cho[1](); await p2; await tick();
    cho[0](); await p1; await tick();
    bang('giữ Bếp', [m.g.xepS.tat_ca, m.g.xepS.bo_phan, m.g.xepKq.tat_ca], [0, 'BP2', 0]);
    dung('màn là Bếp', chu(m.khung).indexOf('Đang xem tất cả bộ phận') < 0);
  });

  await ca('chấm đỏ dưới ngày khi xem Tất cả đếm từng bộ phận như lúc chọn riêng; ca chung đủ người ở mọi bộ phận thì xanh', async function () {
    var k = kqTatCa();
    k.ca = [k.ca[0]];
    var g = dungMoi([]).g;
    bang('01/12: Bếp chưa có ai ở ca chung nên thiếu', g.xepThieu(g.xepXem(k), '2026-12-01'), true);
    k.dong.push({ ma: 'L8', ngay: '2026-12-01', ca: 'fs', nhan_vien: 'E3', ho_ten: 'Trần Bình', bo_phan: 'BP2', trang_thai: 'Nháp', gio_vao: '06:00', gio_ra: '14:30' });
    bang('01/12: ba bộ phận mỗi nơi một người thì đủ', g.xepThieu(g.xepXem(k), '2026-12-01'), false);
    k.dong.push({ ma: 'L9', ngay: '2026-12-02', ca: 'fs', nhan_vien: 'E4', ho_ten: 'Lê Chi', bo_phan: 'BP3', trang_thai: 'Nháp', gio_vao: '06:00', gio_ra: '14:30' },
      { ma: 'L10', ngay: '2026-12-02', ca: 'fs', nhan_vien: 'E5', ho_ten: 'Phạm Dung', bo_phan: 'BP3', trang_thai: 'Nháp', gio_vao: '06:00', gio_ra: '14:30' });
    bang('02/12: hai người Phục vụ không bù cho Bảo vệ, Bếp', g.xepThieu(g.xepXem(k), '2026-12-02'), true);
    bang('một bộ phận: không đổi cách đếm cũ', g.xepThieu(kqMot('BP1'), '2026-12-01'), false);
  });

  console.log('\n  #762 Xếp lịch Tất cả: ' + ket.dat + ' ca dat, ' + ket.hong + ' ca hong');
  process.exit(ket.hong ? 1 : 0);
})();
