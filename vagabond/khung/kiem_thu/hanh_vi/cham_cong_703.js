/* Ca kiểm HÀNH VI v703: Chấm công, Lịch làm việc, gửi yêu cầu (87), Duyệt (88), Xếp lịch (89),
 * Bảng chấm công (90), Cài đặt chấm công (91).
 *
 * Nạp THẬT các phần đó vào DOM giả, máy chủ giả trả đúng hình dạng cham_cong.* và
 * yeu_cau_ns.*. Mỗi ca bấm đúng chuỗi thao tác của nhân viên, quản lý, Kế toán. Dữ liệu giả.
 *
 * Chạy:  node vagabond/khung/kiem_thu/hanh_vi/cham_cong_703.js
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
var TD = doc('60-tuyen-dung.js'), OB = doc('82-onboard.js'), TV = doc('84-thu-viec.js'), NV = doc('85-nhan-vien.js'), CHS = doc('86-chuyen-ho-so.js'), CC = ['87-cham-cong.js', '88-duyet-ns.js', '89-xep-lich.js', '90-bang-cong.js', '91-cai-dat-cham-cong.js'].map(doc);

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
    go: function (fn) { return fn(); },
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
  await ca('chấm công lần đầu: hiện lời đồng ý, bỏ tích ảnh rồi Xác nhận thì gửi đúng ba ô, chưa chấm', async function () {
    TRA_THEO = { 'vagabond.cham_cong.cua_toi': { co_ho_so: 1, dong_y: null, phien_ban_dong_y: 'CC-1 (28/11/2026)', nut: { viec: 'vao', chu: 'Vào ca' }, dk: [] } };
    var m = dungMoi([]);
    await m.g.scrCc(); await tick();
    dung('có lời đồng ý', chu(m.khung).indexOf('Đồng ý dữ liệu chấm công') >= 0);
    bang('ba ô tích sẵn', m.khung.querySelectorAll('[data-ccdy]').length, 3);
    dung('công tắc cả dòng', m.khung.querySelectorAll('[data-ccdy="anh"]')[0].getAttribute('aria-checked') === 'true');
    bam(m.khung.querySelectorAll('[data-ccdy="anh"]')[0]); await tick();
    bang('tắt ảnh', m.khung.querySelectorAll('[data-ccdy="anh"]')[0].getAttribute('aria-checked'), 'false');
    bam(m.chan.querySelectorAll('[data-ccdyok]')[0]); await tick(); await tick();
    var g = goiCua(m, 'vagabond.cham_cong.dong_y');
    bang('gửi ba ô', [g.length, g[0].ts.anh, g[0].ts.vi_tri, g[0].ts.thiet_bi], [1, 0, 1, 1]);
    bang('chưa chấm', goiCua(m, 'vagabond.cham_cong.cham').length, 0);
  });

  await ca('chấm công: nút Vào ca, ba chip điều kiện, chip đỏ có cách xử lý; bấm thì gửi mã thiết bị; bị chặn thì không gọi máy chủ', async function () {
    var kq = { co_ho_so: 1, dong_y: { anh: 0, vi_tri: 0, thiet_bi: 1 }, nut: { viec: 'vao', chu: 'Vào ca' }, bay_gio: '2026-12-01 05:52',
      ca: { ma: 'L1', ten_ca: 'Full Sáng', gio: '06:00 - 14:30', ten_ngay: 'Hôm nay 01/12', diem: 'Điểm Mẫu' }, chup_anh: 0, kiem: 'wifi_dinh_vi',
      dk: [{ k: 'wifi', ok: 1, chu: 'Wifi công ty' }, { k: 'vi_tri', ok: null, chu: 'Đúng vị trí', cach: '' }, { k: 'thiet_bi', ok: 1, chu: 'Thiết bị đúng' }], gan_day: [
        { ma: 'L0', ten_ngay: 'Thứ Hai 30/11', ten_ca: 'Full Sáng', vao: '06:12', ra: '14:31', chu: 'Đi muộn 12 phút', mau: 'y' }] };
    TRA_THEO = { 'vagabond.cham_cong.cua_toi': kq, 'vagabond.cham_cong.cham': { ok: 1, loai: 'Vào ca', luc: '05:52' } };
    var m = dungMoi([]);
    await m.g.scrCc(); await tick();
    var c = chu(m.khung);
    dung('nút Vào ca', chu(m.khung.querySelectorAll('[data-cccham]')[0]).indexOf('Vào ca') >= 0);
    dung('ba chip', c.indexOf('Wifi công ty') >= 0 && c.indexOf('Đúng vị trí') >= 0 && c.indexOf('Thiết bị đúng') >= 0);
    dung('ca gần đây có chip', c.indexOf('Đi muộn 12 phút') >= 0);
    bam(m.khung.querySelectorAll('[data-cccham]')[0]); await tick(); await tick(); await tick();
    var g = goiCua(m, 'vagabond.cham_cong.cham');
    bang('một lượt chấm', g.length, 1);
    dung('gửi mã thiết bị', /^[0-9a-f]{48}$/.test(g[0].ts.tb));
    dung('không gửi vị trí khi chưa đồng ý', g[0].ts.vi_do === undefined);
    TRA_THEO['vagabond.cham_cong.cua_toi'] = Object.assign({}, kq, { chan: 'Chưa kết nối Wifi công ty. Kết nối rồi bấm lại.',
      dk: [{ k: 'wifi', ok: 0, chu: 'Wifi công ty', cach: 'Chưa kết nối Wifi công ty. Kết nối rồi bấm lại.' }] });
    m = dungMoi([]);
    await m.g.scrCc(); await tick();
    dung('câu chặn hiện ra', chu(m.khung).indexOf('Chưa kết nối Wifi công ty') >= 0);
    bam(m.khung.querySelectorAll('[data-cccham]')[0]); await tick();
    bang('không gọi chấm', goiCua(m, 'vagabond.cham_cong.cham').length, 0);
  });

  await ca('chưa nối hồ sơ: màn báo cần Phòng Nhân sự, không có nút chấm', async function () {
    TRA_THEO = { 'vagabond.cham_cong.cua_toi': { co_ho_so: 0 } };
    var m = dungMoi([]);
    await m.g.scrCc(); await tick();
    dung('câu báo', chu(m.khung).indexOf('chưa nối với hồ sơ nhân viên') >= 0);
    dung('không có nút', !m.khung.querySelectorAll('[data-cccham]')[0]);
  });

  var LICH = { co_ho_so: 1, hom_nay: HN, tu: '2026-11-30', den: '2026-12-06',
    phep: [{ ma: 'pn', ten: 'Phép năm', ngay_nam: 12, con_nam: 8, da_thang: 1, toi_da_thang: 3, con_thang: 2 }],
    dong: [{ ma: 'L1', ten_ngay: 'Hôm nay 01/12', ten_ca: 'Full Sáng', gio: '06:00 - 14:30', diem: 'Điểm Mẫu', chu: 'Đang làm', mau: 'b', vao: '05:58', ra: '' },
      { ma: 'L2', ten_ngay: 'Thứ Tư 02/12', ten_ca: 'Full Tối', gio: '12:30 - 21:00', diem: 'Điểm Mẫu', chu: 'Sắp tới', mau: 'x' },
      { ma: 'L0', ten_ngay: 'Thứ Hai 30/11', ten_ca: 'Full Sáng', gio: '06:00 - 14:30', diem: 'Điểm Mẫu', chu: 'Quên chấm ra', mau: 'r' }],
    yeu_cau: { cua_toi: [{ ma: 'Y1', ten_loai: 'Xin đi muộn', ten_ngay: 'Thứ Tư 02/12', tt: 'Chờ duyệt', mau: 'y', tom_tat: '30 phút', ly_do: 'Khám bệnh' }],
      cho_toi: [{ ma: 'Y2', ten_loai: 'Đổi ca', ten_ngay: 'Thứ Năm 03/12', tt: 'Chờ người nhận', mau: 'y', ho_ten: 'Đồng Nghiệp Mẫu', tom_tat: 'Đổi với Bạn', ly_do: 'Việc nhà' }] },
    loai_yc: ['nghi', 'di_muon', 've_som', 'doi_ca', 'lam_thay', 'bo_sung'].map(function (k) { return { k: k, bat: k === 've_som' ? 0 : 1 }; }) };

  await ca('lịch làm việc: phép còn, ba hàng chip có đếm, chip Cần xử lý lọc dòng đỏ; chạm ca mở 5 loại đang bật', async function () {
    TRA_THEO = { 'vagabond.cham_cong.lich_toi': LICH };
    var m = dungMoi([]);
    m.g.llvS = { khoang: 'tuan', tt: '', nguon: 'ca' };
    await m.g.scrLlv(); await tick();
    var c = chu(m.khung);
    dung('phép còn 8 ngày', c.indexOf('8 ngày') >= 0 && c.indexOf('Tháng này đã nghỉ 1/3') >= 0);
    dung('ba hàng', c.indexOf('Xem') >= 0 && c.indexOf('Trạng thái') >= 0 && c.indexOf('Khoảng ngày') >= 0);
    dung('chip có đếm', c.indexOf('Cần xử lý 1') >= 0 && c.indexOf('Chờ tôi đồng ý 1') >= 0);
    bam(q(m, '[data-llvtt="can"]')); await tick();
    bang('một dòng đỏ', m.khung.querySelectorAll('[data-llvca]').length, 1);
    bam(q(m, '[data-llvtt=""]')); await tick();
    bam(q(m, '[data-llvca="L2"]')); await tick();
    var s = sheet(m);
    dung('có sheet', !!s);
    var cs = chu(s);
    dung('5 loại, không có Xin về sớm đang tắt', cs.indexOf('Xin đi muộn') >= 0 && cs.indexOf('Xin về sớm') < 0 && cs.indexOf('Bổ sung công') >= 0);
  });

  await ca('gửi Xin đi muộn: thiếu phút thì báo, không gọi; chọn 30 phút, ghi lý do rồi gửi đúng ca và số phút', async function () {
    TRA_THEO = { 'vagabond.cham_cong.lich_toi': LICH, 'vagabond.yeu_cau_ns.gui': { ma: 'Y9' } };
    var m = dungMoi([]);
    m.g.llvKq = JSON.parse(JSON.stringify(LICH));
    await m.g.scrYc('di_muon', LICH.dong[1]); await tick();
    bang('tiêu đề', m.g._t, 'Xin đi muộn');
    bam(m.chan.querySelectorAll('[data-ycgui]')[0]); await tick();
    dung('báo chọn phút', m.toast.join(' ').indexOf('Chọn số phút') >= 0);
    bang('chưa gọi', goiCua(m, 'vagabond.yeu_cau_ns.gui').length, 0);
    bam(q(m, '[data-ycphut="30"]')); await tick();
    go(m, q(m, '#yc_ly_do'), 'Đưa con đi khám');
    bam(m.chan.querySelectorAll('[data-ycgui]')[0]); await tick(); await tick();
    var g = goiCua(m, 'vagabond.yeu_cau_ns.gui');
    bang('một lần gửi', g.length, 1);
    var d = JSON.parse(g[0].ts.du_lieu);
    bang('dữ liệu', [g[0].ts.loai, d.lich_ca, d.so_phut, d.ly_do], ['di_muon', 'L2', 30, 'Đưa con đi khám']);
  });

  await ca('Xin nghỉ ngày: chọn loại nghỉ bằng chip, chọn từ ngày, đến ngày tự bằng từ ngày, phép còn hiện ngay', async function () {
    TRA_THEO = { 'vagabond.yeu_cau_ns.gui': { ma: 'Y10' }, 'vagabond.cham_cong.lich_toi': LICH };
    var m = dungMoi([]);
    m.g.llvKq = JSON.parse(JSON.stringify(LICH));
    m.g.ycTay = null;
    await m.g.scrYc('nghi', null); await tick();
    bam(q(m, '[data-ycln="pn"]')); await tick();
    dung('phép còn', chu(m.khung).indexOf('Còn 8 ngày trong năm') >= 0);
    m.g._ngay = ['2026-12-05'];
    bam(q(m, '[data-ycngay="tu_ngay"]')); await tick(); await tick();
    go(m, q(m, '#yc_ly_do'), 'Về quê');
    bam(m.chan.querySelectorAll('[data-ycgui]')[0]); await tick(); await tick();
    var d = JSON.parse(goiCua(m, 'vagabond.yeu_cau_ns.gui')[0].ts.du_lieu);
    bang('ngày', [d.loai_nghi, d.tu_ngay, d.den_ngay], ['pn', '2026-12-05', '2026-12-05']);
  });

  await ca('người nhận đổi ca: chip Chờ tôi đồng ý, bấm Đồng ý gọi xu_ly đúng mã', async function () {
    TRA_THEO = { 'vagabond.cham_cong.lich_toi': LICH, 'vagabond.yeu_cau_ns.xu_ly': { tt: 'Chờ duyệt' } };
    var m = dungMoi([]);
    m.g.llvS = { khoang: 'tuan', tt: '', nguon: 'cho_toi' };
    await m.g.scrLlv(); await tick();
    bam(q(m, '[data-llvdy="Y2"]')); await tick(); await tick();
    var g = goiCua(m, 'vagabond.yeu_cau_ns.xu_ly');
    bang('đồng ý', [g.length, g[0].ts.ma, g[0].ts.viec], [1, 'Y2', 'dong_y_nhan']);
  });

  var DY = { hom_nay: HN, dong: [
    { ma: 'Y1', loai: 'nghi', nhom: 'nghi', ten_loai: 'Xin nghỉ', ten_ngay: 'Thứ Năm 03/12', ngay: '2026-12-03', ho_ten: 'Nhân Viên Một', bo_phan: 'Phục vụ', diem: 'Điểm Mẫu', tt: 'Chờ duyệt', mau: 'y', tom_tat: 'Phép năm', phu: 'còn 8 ngày trong năm', ly_do: 'Về quê', duyet: 1, canh_bao: 'Duyệt thì ca Full Sáng còn 1/2 người.' },
    { ma: 'Y2', loai: 'bo_sung', nhom: 'cham_cong', ten_loai: 'Bổ sung công', ten_ngay: 'Thứ Hai 30/11', ngay: '2026-11-30', ho_ten: 'Nhân Viên Hai', bo_phan: 'Bếp', tt: 'Chờ duyệt', mau: 'y', tom_tat: 'Đề nghị giờ ra 21:00', ly_do: 'Hết pin', duyet: 1 },
    { ma: 'Y3', loai: 'di_muon', nhom: 'muon_som', ten_loai: 'Xin đi muộn', ten_ngay: 'Thứ Ba 01/12', ngay: '2026-12-01', ho_ten: 'Nhân Viên Ba', tt: 'Đã duyệt', mau: 'g', duyet: 0 }] };

  await ca('Duyệt: ba hàng chip có đếm, thẻ có cảnh báo ca thiếu người; Từ chối không lý do thì không gọi; Duyệt gọi đúng mã', async function () {
    TRA_THEO = { 'vagabond.yeu_cau_ns.ds_duyet': DY, 'vagabond.yeu_cau_ns.xu_ly': { tt: 'Đã duyệt' } };
    var m = dungMoi(['Accounts Manager']);
    m.g.dyS = { tt: 'cho', nhom: '', khoang: '' };
    await m.g.scrNsDuyet(); await tick();
    var c = chu(m.khung);
    dung('chip đếm', c.indexOf('Chờ duyệt 2') >= 0 && c.indexOf('Đã duyệt 1') >= 0);
    dung('ba hàng', c.indexOf('Loại yêu cầu') >= 0 && c.indexOf('Khoảng ngày') >= 0);
    dung('cảnh báo', c.indexOf('còn 1/2 người') >= 0);
    m.g._traLoi = [''];
    bam(q(m, '[data-dytc="Y1"]')); await tick(); await tick();
    bang('không lý do không gọi', goiCua(m, 'vagabond.yeu_cau_ns.xu_ly').length, 0);
    bam(q(m, '[data-dyok="Y2"]')); await tick(); await tick();
    var g = goiCua(m, 'vagabond.yeu_cau_ns.xu_ly');
    bang('duyệt Y2', [g.length, g[0].ts.ma, g[0].ts.viec], [1, 'Y2', 'duyet']);
    m = dungMoi(['Accounts Manager']); m.g.dyS = { tt: 'cho', nhom: 'nghi', khoang: '' };
    await m.g.scrNsDuyet(); await tick();
    bang('lọc nhóm nghỉ', m.khung.querySelectorAll('[data-dyok]').length, 1);
  });

  var XL = { tuan: '2026-11-30', diem: 'd1', bo_phan: 'BP1', hom_nay: HN, ds_diem: [{ ma: 'd1', ten: 'Điểm Mẫu' }], ds_bo_phan: [{ ma: 'BP1', ten: 'Phục vụ' }],
    ca: [{ ma: 'fs', ten: 'Full Sáng', vao: '06:00', ra: '14:30', so_nguoi: 2 }],
    nhan_vien: [{ nhan_vien: 'E1', ho_ten: 'Người Một' }, { nhan_vien: 'E2', ho_ten: 'Người Hai' }, { nhan_vien: 'E3', ho_ten: 'Người Ba' }],
    nghi: { E3: ['2026-12-01'] },
    dong: [{ ma: 'L1', ngay: '2026-12-01', ca: 'fs', nhan_vien: 'E1', ho_ten: 'Người Một', trang_thai: 'Nháp', gio_vao: '06:00', gio_ra: '14:30', da_cham: 0 },
      { ma: 'L2', ngay: '2026-12-02', ca: 'fs', nhan_vien: 'E1', ho_ten: 'Người Một', trang_thai: 'Đã gửi', gio_vao: '06:00', gio_ra: '14:30', da_cham: 0 },
      { ma: 'L3', ngay: '2026-12-02', ca: 'fs', nhan_vien: 'E2', ho_ten: 'Người Hai', trang_thai: 'Đã gửi', gio_vao: '06:00', gio_ra: '14:30', da_cham: 0 }] };

  await ca('Xếp lịch: chấm đỏ ngày thiếu người, người đã nghỉ hoặc trùng giờ hiện mờ kèm lý do, thêm người gọi đúng ca; Gửi lịch hỏi lại rồi gọi', async function () {
    TRA_THEO = { 'vagabond.cham_cong.xep_lich_xem': XL, 'vagabond.cham_cong.gui_lich': { so: 1 }, 'vagabond.cham_cong.xep_them': { ma: 'L9' } };
    var m = dungMoi(['Accounts Manager']);
    m.g.xepS = { tuan: '', diem: '', bo_phan: '', ngay: '' };
    await m.g.scrXepLich(); await tick();
    bang('ngày 01 thiếu, ngày 02 đủ', [m.g.xepThieu(XL, '2026-12-01'), m.g.xepThieu(XL, '2026-12-02')], [true, false]);
    dung('thẻ ca', chu(m.khung).indexOf('Thiếu 1') >= 0);
    bang('lý do nghỉ', m.g.xepLyDo(XL, 'E3', '2026-12-01', XL.ca[0]), 'Đã duyệt nghỉ ngày này');
    dung('lý do trùng', m.g.xepLyDo(XL, 'E1', '2026-12-01', XL.ca[0]).indexOf('Đã có ca') === 0);
    bam(q(m, '[data-xlthem="fs"]')); await tick();
    var s = sheet(m); dung('mở chọn người', !!s);
    dung('người nghỉ hiện mờ', chu(s).indexOf('Người Ba (không thêm được)') >= 0);
    bam(luaChon(s, 'Người Hai')); await tick(); await tick();
    var g = goiCua(m, 'vagabond.cham_cong.xep_them');
    bang('thêm E2', [g.length, g[0].ts.nhan_vien, g[0].ts.ca, g[0].ts.ngay_ca, g[0].ts.diem], [1, 'E2', 'fs', '2026-12-01', 'd1']);
    m = dungMoi(['Accounts Manager']);
    await m.g.scrXepLich(); await tick();
    bam(m.chan.querySelectorAll('[data-xlgui]')[0]); await tick(); await tick();
    bang('hỏi lại', m.g._hoi, 'Gửi lịch cả tuần?');
    bang('gửi', goiCua(m, 'vagabond.cham_cong.gui_lich').length, 1);
  });

  await ca('Bảng chấm công: Hôm nay có bốn ô đếm lọc được; Tháng mặc định Cần xem; Kế toán thấy Khoá kỳ và Xuất', async function () {
    TRA_THEO = { 'vagabond.cham_cong.bang_cong': function (ts) {
      if (ts.che_do === 'thang') return { che_do: 'thang', thang: '2026-12', ke_toan: 1, ky: {}, nguoi: [
        { nhan_vien: 'E1', ho_ten: 'Người Một', bo_phan: 'BP1', chu: 'Cần sửa', mau: 'r', tong: { cong: 21, gio: 168, di_muon: 0, quen_vao: 0, quen_ra: 1, nghi_phep: 0 }, dong: [] },
        { nhan_vien: 'E2', ho_ten: 'Người Hai', bo_phan: 'BP1', chu: 'Đủ công', mau: 'g', tong: { cong: 23, gio: 184, di_muon: 0, quen_vao: 0, quen_ra: 0, nghi_phep: 1 }, dong: [] }] };
      return { che_do: 'hom_nay', ngay: HN, dem: { da_vao: 2, di_muon: 1, chua_cham: 1, nghi_phep: 0 }, dong: [
        { ma: 'L1', ho_ten: 'Người Một', ten_ca: 'Full Sáng', k: 'chua_cham', chu: 'Chưa chấm', mau: 'r', vao: '' },
        { ma: 'L2', ho_ten: 'Người Hai', ten_ca: 'Full Sáng', k: 'di_muon', chu: 'Đi muộn 12 phút', mau: 'y', vao: '06:12' },
        { ma: 'L3', ho_ten: 'Người Ba', ten_ca: 'Full Sáng', k: 'dung_gio', chu: 'Đúng giờ', mau: 'g', vao: '05:52' }] };
    } };
    var m = dungMoi(['Accounts Manager']);
    m.g.bcS = { che_do: 'hom_nay', loc: '', thang: '', ngay: '' };
    await m.g.scrBangCong(); await tick();
    bang('ba dòng', m.khung.querySelectorAll('[data-bcca]').length, 3);
    bam(q(m, '[data-bcloc="di_muon"]')); await tick();
    bang('lọc đi muộn', m.khung.querySelectorAll('[data-bcca]').length, 1);
    bam(q(m, '[data-bccd="thang"]')); await tick(); await tick();
    bang('Cần xem một người', m.khung.querySelectorAll('[data-bcnguoi]').length, 1);
    dung('nút Kế toán', !!m.chan.querySelectorAll('[data-bckhoa]')[0] && !!m.chan.querySelectorAll('[data-bcxuat]')[0]);
  });

  await ca('Codex #637: Bảng chấm công chọn tháng trước rồi Khoá kỳ và Xuất gửi đúng tháng đã chọn', async function () {
    TRA_THEO = { 'vagabond.cham_cong.bang_cong': function (ts) {
      var th = ts.thang || '2026-12';
      return { che_do: 'thang', thang: th, hom_nay: '2026-12-01', ke_toan: 1, ky: {}, nguoi: [] };
    }, 'vagabond.cham_cong.xuat': function () { return { ten: 'x.xlsx', tep: '' }; } };
    var m = dungMoi(['Accounts Manager']);
    m.g.bcS = { che_do: 'thang', loc: '', thang: '', ngay: '' };
    await m.g.scrBangCong(); await tick();
    bang('bốn tháng để chọn', m.khung.querySelectorAll('[data-bcthang]').map(function (x) { return x.getAttribute('data-bcthang'); }), ['2026-12', '2026-11', '2026-10', '2026-09']);
    bam(q(m, '[data-bcthang="2026-11"]')); await tick(); await tick();
    var g = m.goi.filter(function (x) { return x.duong === 'vagabond.cham_cong.bang_cong'; });
    bang('tải lại đúng tháng', g[g.length - 1].ts.thang, '2026-11');
    bam(m.chan.querySelectorAll('[data-bckhoa]')[0]); await tick(); await tick();
    var k = m.goi.filter(function (x) { return x.duong === 'vagabond.cham_cong.khoa_ky'; });
    bang('khoá đúng tháng', k.map(function (x) { return x.ts.thang; }), ['2026-11']);
    bang('đổi năm đúng', m.g.bcCacThang('2027-01-15', 3), ['2027-01', '2026-12', '2026-11']);
  });

  await ca('Cài đặt chấm công: thêm ca mới gửi đủ ô và giữ ca cũ; điểm làm không gửi địa chỉ mạng, bấm Lấy địa chỉ mạng thì gửi đúng mã điểm', async function () {
    var CD = { ban: 3, tinh_trang: {}, ten_kiem: { wifi_dinh_vi: 'Wifi công ty + Định vị', wifi: 'Chỉ Wifi công ty', dinh_vi: 'Chỉ định vị' }, ten_yc: {},
      ds_bo_phan: [{ ma: 'BP1', ten: 'Phục vụ' }],
      cd: { kiem: 'wifi_dinh_vi', ca: [{ ma: 'fs', ten: 'Full Sáng', vao: '06:00', ra: '14:30', nghi_giua: 0, so_nguoi: 2, he_so: 1, hoat_dong: 1, diem: [], bo_phan: [] }],
        diem: [{ ma: 'd1', ten: 'Điểm Mẫu', co_ip: 1, vi_do: null, ban_kinh: 100, hoat_dong: 1 }], loai_nghi: [], yeu_cau: {}, bo_phan: {}, theo_ca: {} } };
    TRA_THEO = { 'vagabond.cham_cong.cai_dat_xem': CD, 'vagabond.cham_cong.cai_dat_luu': CD };
    var m = dungMoi(['Accounts Manager']);
    await m.g.scrCdCc(); await tick();
    bam(q(m, '[data-cdcnhom="ca"]')); await tick();
    bam(q(m, '[data-cdcthem]')); await tick();
    go(m, q(m, '[data-cdco="ten"]'), 'Full Tối');
    go(m, q(m, '[data-cdco="vao"]'), '12:30'); go(m, q(m, '[data-cdco="ra"]'), '21:00');
    bam(m.chan.querySelectorAll('[data-cdcxong]')[0]); await tick(); await tick();
    var g = goiCua(m, 'vagabond.cham_cong.cai_dat_luu');
    bang('một lần lưu', g.length, 1);
    var d = JSON.parse(g[0].ts.du_lieu);
    bang('hai ca, ca mới đúng giờ', [d.ca.length, d.ca[1].ten, d.ca[1].vao, d.ca[1].ra, d.ca[1].ma], [2, 'Full Tối', '12:30', '21:00', 'full-toi']);
    bang('gửi số phiên bản', g[0].ts.ban, 3);
    m = dungMoi(['Accounts Manager']);
    await m.g.scrCdCc(); await tick();
    bam(q(m, '[data-cdcnhom="diem"]')); await tick();
    bam(q(m, '[data-cdcmot="0"]')); await tick();
    bam(q(m, '[data-cdcip]')); await tick(); await tick();
    g = goiCua(m, 'vagabond.cham_cong.cai_dat_luu');
    d = JSON.parse(g[0].ts.du_lieu);
    bang('lấy ip cho đúng điểm', g[0].ts.lay_ip_cho, 'd1');
    dung('không gửi ip, không gửi cờ màn', d.diem[0].ip === undefined && d.diem[0].co_ip === undefined);
  });

  console.log('\n  v703 Chấm công: ' + ket.dat + ' ca dat, ' + ket.hong + ' ca hong');
  process.exit(ket.hong ? 1 : 0);
})();
