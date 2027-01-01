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
var HAM = ['h', 'today', 'money', 'vgbChuan', 'vgbKhop', 'sheet', 'confirmSheet', 'promptSheet'].map(function (t) { return layHam(NEN, t); })
  .concat([layHam(doc('02-trang-chu.js'), 'vgbBoDau'), layHam(POS, 'posChipNut'), layHam(KM, 'kmHangChip'), layHam(KHO, 'errMsg'), layHam(doc('07-hop-thoai.js'), 'hopKhung'), 'var VGB_SO_VE = 0;', layHam(doc('01-khung-app.js'), 'vgbManNay')]).join('\n');

/* B1 dùng khung giữ ô đang gõ của app; nạp hàm thật, không viết lại phép vẽ. */
var KHUNG = doc('01-khung-app.js');
HAM += '\nvar VGB_GO = null;\n' + KHUNG.match(/var VGB_NGHE = [^;]+;/)[0] + '\n' + ['vgbVeGiuO', 'vgbODangGo', 'vgbTimLaiO', 'vgbKieuO', 'vgbGhiNghe', 'vgbLaOChu', 'vgbGoNghe', 'vgbChepThuocTinh'].map(function (n) { return layHam(KHUNG, n); }).join('\n');
var QB_MAU = require('../../../../cong_cu/ui_b/du_lieu_quyen_bo_phan_1128.cjs').tao(0).cau;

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
      if (t === undefined && duong === 'vagabond.quyen_bo_phan.xem') t = QB_MAU;
      if (t instanceof Error) return Promise.reject(t);
      var ra = t === undefined ? { ok: 1 } : (typeof t === 'function' ? t(ts) : t);
      return ra instanceof Promise ? ra : Promise.resolve(JSON.parse(JSON.stringify(ra)));
    }
  };
  that.window = that;
  require('./loc_gon_that.js')(that);
  vm.runInNewContext(HAM, that, { filename: 'ham-nen.js' });
  vm.runInNewContext(TD, that, { filename: '60-tuyen-dung.js' });
  vm.runInNewContext(OB, that, { filename: '82-onboard.js' });
  vm.runInNewContext(TV, that, { filename: '84-thu-viec.js' });
  vm.runInNewContext(NV, that, { filename: '85-nhan-vien.js' });
  vm.runInNewContext(CHS, that, { filename: '86-chuyen-ho-so.js' });
  CC.forEach(function (m, i) { vm.runInNewContext(m, that, { filename: 'cc-' + i + '.js' }); });
  that.hoiCo = function (td, th) { that._hoi = td; that._hoiThan = th; return Promise.resolve(that._dongY !== false); };
  that.hoiChu = function (td, nhan) { that._hoiChu = (that._hoiChu || []).concat([nhan]); return Promise.resolve((that._traLoi || []).shift()); };
  that.hoiNgay = function () { return Promise.resolve((that._ngay || []).shift() || ''); };
  that.hoiChonNhieu = function () { var v = that._chonNhieu; return Promise.resolve(v && !v.length && !arguments[5] ? null : v || null); };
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

  await ca('v978 mục đồng ý lỡ tắt: thẻ nói đúng mục, mở lại màn đồng ý GIỮ lựa chọn cũ (không tự bật), Giữ như cũ không gửi gì, bật rồi Lưu thì gửi đúng ba ô', async function () {
    var kq = { co_ho_so: 1, dong_y: { anh: 1, vi_tri: 0, thiet_bi: 0 }, dong_y_tat: ['vi_tri', 'thiet_bi'], nut: { viec: 'vao', chu: 'Vào ca' }, bay_gio: '2026-12-23 08:00', dk: [] };
    TRA_THEO = { 'vagabond.cham_cong.cua_toi': function () { return kq; }, 'vagabond.cham_cong.dong_y': function (ts) {
      kq.dong_y = { anh: ts.anh, vi_tri: ts.vi_tri, thiet_bi: ts.thiet_bi }; kq.dong_y_tat = ts.thiet_bi ? [] : ['thiet_bi']; return kq.dong_y; } };
    var m = dungMoi([]);
    function o(k) { return m.khung.querySelectorAll('[data-ccdy="' + k + '"]')[0].getAttribute('aria-checked'); }
    await m.g.scrCc(); await tick();
    var the = chu(q(m, '[data-ccdythe]'));
    var trang = m.khung.innerHTML;
    dung('v1101 thẻ đứng trên nút chấm', trang.indexOf('data-ccdythe') >= 0 && trang.indexOf('data-ccdythe') < trang.indexOf('data-cccham'));
    dung('thẻ nói đúng hai mục', the.indexOf('ghi vị trí và địa chỉ mạng, đăng ký thiết bị') >= 0 && the.indexOf('khuôn mặt') < 0);
    bam(q(m, '[data-ccdysua]')); await tick();
    bang('giữ lựa chọn cũ', [o('anh'), o('vi_tri'), o('thiet_bi')], ['true', 'false', 'false']);
    dung('v1101 màn đồng ý nói đúng luật chặn, không hứa quản lý xác nhận', chu(m.khung).indexOf('chưa Vào ca, Ra ca được') >= 0 && !/quản lý xác nhận/i.test(chu(m.khung)));
    bam(q(m, '[data-ccdy="vi_tri"]')); await tick();
    bam(q(m, '[data-ccdythoi]')); await tick();
    dung('về màn Chấm công', !!q(m, '[data-cccham]'));
    bang('chưa gửi gì', goiCua(m, 'vagabond.cham_cong.dong_y').length, 0);
    bam(q(m, '[data-ccdysua]')); await tick();
    bang('lần mở sau không dính lựa chọn đã bỏ', o('vi_tri'), 'false');
    bam(q(m, '[data-ccdy="vi_tri"]')); await tick();
    bam(q(m, '[data-ccdy="thiet_bi"]')); await tick();
    bam(q(m, '[data-ccdyok]')); await tick(); await tick();
    bang('gửi ba ô', goiCua(m, 'vagabond.cham_cong.dong_y').map(function (x) { return x.ts; }), [{ anh: 1, vi_tri: 1, thiet_bi: 1 }]);
    dung('hết thẻ nhắc, có nút chấm', !q(m, '[data-ccdythe]') && !!q(m, '[data-cccham]'));
    dung('v1101 đồng ý đủ vẫn có lối xem lại', chu(q(m, '[data-ccdysua]')).indexOf('Đã đồng ý đủ') >= 0);
    bam(q(m, '[data-ccdysua]')); await tick(); bang('mở ra đúng lựa chọn đang dùng', [o('anh'), o('vi_tri'), o('thiet_bi')], ['true', 'true', 'true']);
  });

  await ca('v1101 bấm Vào ca, Ra ca lúc chưa đồng ý đủ: hiện hộp đồng ý tại chỗ với đúng mục còn tắt, KHÔNG gửi lượt chấm; đủ rồi thì chấm được', async function () {
    for (var viec of ['vao', 'ra']) {
      var kq = { co_ho_so: 1, dong_y: { anh: 0, vi_tri: 0, thiet_bi: 1 }, dong_y_tat: ['vi_tri'], nut: { viec: viec, chu: viec === 'ra' ? 'Ra ca' : 'Vào ca' }, bay_gio: '2026-12-28 08:00', chup_anh: 0, kiem: 'wifi',
        dk: [{ k: 'wifi', ok: 1, chu: 'Wifi công ty', cach: '' }], gan_day: [] };
      TRA_THEO = { 'vagabond.cham_cong.cua_toi': kq, 'vagabond.cham_cong.cham': { ok: 1, loai: 'Vào ca', luc: '08:00' } };
      var m = dungMoi([]), hop = [];
      m.g.qdDocMay = async function (t) { return { dy: t.dong_y_tat }; };
      m.g.qdThieu = function (x) { return x.dy.map(function (k) { return { k: 'dy_' + k }; }).concat([{ k: 'tb' }]); };
      m.g.qdLaDongY = function (x) { return x.k.indexOf('dy_') === 0; };
      m.g.qdVe = function (x, thieu) { hop.push(thieu.map(function (y) { return y.k; })); };
      m.g.navigator.geolocation = { getCurrentPosition: function (ok) { ok({ coords: { latitude: 10.8, longitude: 106.67 } }); } };
      await m.g.scrCc(); await tick();
      bam(q(m, '[data-cccham]')); await tick(); await tick(); await tick();
      bang(viec + ': hộp chỉ có mục đồng ý, chưa ghi gì', [hop, goiCua(m, 'vagabond.cham_cong.cham').length], [[['dy_vi_tri']], 0]);
      kq.dong_y_tat = []; kq.dong_y.vi_tri = 1;
      await m.g.scrCc(); await tick();
      bam(q(m, '[data-cccham]')); await tick(); await tick(); await tick();
      bang(viec + ': đủ rồi thì chấm', [hop.length, goiCua(m, 'vagabond.cham_cong.cham').length], [1, 1]);
    }
  });

  await ca('v978 bắt buộc Wifi: chưa vào Wifi thì hỏi trước; Kiểm lại chỉ đọc lại màn; Vẫn chấm thì gửi kèm định vị; đúng Wifi hay cách kiểm khác thì không hỏi', async function () {
    function kq(ok, kiem) { return { co_ho_so: 1, dong_y: { anh: 0, vi_tri: 1, thiet_bi: 1 }, nut: { viec: 'vao', chu: 'Vào ca' }, bay_gio: '2026-12-23 08:00', chup_anh: 0, kiem: kiem || 'wifi',
      dk: [{ k: 'wifi', ok: ok, chu: 'Wifi công ty', cach: ok ? '' : 'Chưa vào Wifi công ty.' }], gan_day: [] }; }
    async function mo(k) {
      TRA_THEO = { 'vagabond.cham_cong.cua_toi': k, 'vagabond.cham_cong.cham': { ok: 1, loai: 'Vào ca', luc: '08:00' } };
      var m = dungMoi([]);
      m.g.navigator.geolocation = { getCurrentPosition: function (ok) { ok({ coords: { latitude: 10.8, longitude: 106.67 } }); } };
      await m.g.scrCc(); await tick();
      bam(q(m, '[data-cccham]')); await tick(); await tick(); await tick();
      return m;
    }
    function hop(m, s) { return m.g.document.querySelector(s); }
    function so(m) { return goiCua(m, 'vagabond.cham_cong.cham').length; }
    var m = await mo(kq(0));
    bang('chưa ghi gì, có hộp hỏi', [so(m), !!hop(m, '[data-ccvancham]')], [0, true]);
    bam(hop(m, '[data-cckiemlai]')); await tick(); await tick();
    bang('Kiểm lại đọc lại màn, không ghi', [so(m), goiCua(m, 'vagabond.cham_cong.cua_toi').length], [0, 2]);
    m = await mo(kq(0));
    bam(hop(m, '[data-ccvancham]')); await tick(); await tick(); await tick();
    var g = goiCua(m, 'vagabond.cham_cong.cham');
    bang('Vẫn chấm: một lượt, có định vị', [g.length, g[0].ts.vi_do, g[0].ts.kinh_do], [1, 10.8, 106.67]);
    m = await mo(kq(1));
    bang('đúng Wifi: ghi luôn, vẫn gửi định vị', [so(m), goiCua(m, 'vagabond.cham_cong.cham')[0].ts.vi_do], [1, 10.8]);
    m = await mo(kq(0, 'wifi_dinh_vi'));
    bang('Wifi + Định vị: không hỏi', so(m), 1);
    var c = [m.g.cdcCauKiem({ kiem: 'wifi', ngoai_vi_tri_cho_duyet: 1 }), m.g.cdcCauKiem({ kiem: 'wifi', ngoai_vi_tri_cho_duyet: 0 }), m.g.cdcCauKiem({ kiem: 'wifi_dinh_vi', ngoai_vi_tri_cho_duyet: 1 })];
    dung('màn cài đặt nói đúng nghĩa từng cách', c[0].indexOf('chờ quản lý duyệt') > 0 && c[1].indexOf('không chấm được') > 0 && c[2].indexOf('một trong hai') > 0);
  });

  await ca('v978 biên nhận chờ xác nhận nói lý do để người chấm tự sửa', async function () {
    var m = dungMoi([]);
    bang('có lý do', m.g.ccBienNhan({ ok: 1, loai: 'Vào ca', luc: '08:00', cho_xac_nhan: 1, ly_do: 'điện thoại không lấy được định vị' }, 'vao'), 'Vào ca lúc 08:00. Chờ quản lý xác nhận: điện thoại không lấy được định vị.');
    bang('không chờ thì không nói', m.g.ccBienNhan({ ok: 1, loai: 'Vào ca', luc: '08:00', cho_xac_nhan: 0, ly_do: '' }, 'vao'), 'Vào ca lúc 08:00.');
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
    phep: [{ ma: 'pn', ten: 'Phép năm', ngay_nam: 12, con_nam: 8, da_thang: 1, toi_da_thang: 3, con_thang: 2, cho_duyet: 2 }],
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
    dung('ba bộ lọc', c.indexOf('Xem') >= 0 && !!q(m, '[data-lcgten="Trạng thái"]') && !!q(m, '[data-lcgten="Khoảng ngày"]'));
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
    /* v712: ba ô số (còn trong năm, còn tháng này, chờ duyệt đứng riêng); còn phép thì chưa có câu hết phép. */
    var cp = chu(m.khung);
    dung('phép còn', cp.indexOf('8/12') >= 0 && cp.indexOf('ngày còn trong năm') >= 0 && cp.indexOf('ngày còn tháng này') >= 0 && cp.indexOf('ngày chờ duyệt') >= 0);
    dung('còn phép thì không báo hết', cp.indexOf('Đã hết phép năm') < 0);
    /* v712 (anh Việt chốt 03/12 chiều): hết phép thì câu theo công tắc chặn trong Cài đặt. */
    var hetPhep = function (chan) {
      m.g.llvKq = Object.assign(JSON.parse(JSON.stringify(LICH)), { phep: [Object.assign({}, LICH.phep[0], { con_nam: 0, chan_nam: chan, chan_thang: 1 })] });
    };
    hetPhep(1); m.g.ycTay = null; await m.g.scrYc('nghi', null); await tick(); bam(q(m, '[data-ycln="pn"]')); await tick();
    dung('hết phép, đang chặn: bảo chọn loại khác', chu(m.khung).indexOf('Đã hết phép năm của loại nghỉ này. Chọn loại nghỉ khác.') >= 0);
    hetPhep(0); m.g.ycTay = null; await m.g.scrYc('nghi', null); await tick(); bam(q(m, '[data-ycln="pn"]')); await tick();
    dung('hết phép, đã tắt chặn: báo vẫn gửi được', chu(m.khung).indexOf('Vẫn gửi được; người phụ trách xem số còn') >= 0);
    m.g.llvKq = JSON.parse(JSON.stringify(LICH)); m.g.ycTay = null; await m.g.scrYc('nghi', null); await tick(); bam(q(m, '[data-ycln="pn"]')); await tick();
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

  await ca('v1252 Bảng chấm công tháng: Kế toán chạm một người thấy dòng Nghỉ mỗi tuần kèm gợi ý, chọn 2 ngày thì gửi đúng người, đúng tháng; chạm ca vẫn mở Chi tiết ca; quản lý không thấy dòng này', async function () {
    var kq = function (kt) { return { che_do: 'thang', thang: '2027-01', ke_toan: kt, ky: {}, nguoi: [{ nhan_vien: 'E1', ho_ten: 'Người Một', bo_phan: 'BP1', chu: 'Cần sửa', mau: 'r',
      tong: { cong: 8, gio: 64, gio_ps: 64, can_ps_gio: 208, thieu_ps_gio: 144 }, nghi: { so: 1, khai: 0, tu: '2027-01', goi_y: 2, can: { 1: 208, 2: 168 } },
      dong: [{ ma: 'L1', ten_ngay: 'Thứ Hai 04/01', ten_ca: 'Ca phát sinh', chu: 'Ca phát sinh', vao: '08:30', ra: '16:30', phat_sinh: 1, gio_cong: 8, cong: 1 }] }] }; };
    var mo = async function (kt) {
      TRA_THEO = { 'vagabond.cham_cong.bang_cong': kq(kt), 'vagabond.nghi_tuan_ns.luu': { ok: 1 } };
      var m = dungMoi(['Accounts Manager']);
      m.g.bcS = { che_do: 'thang', loc: '', thang: '2027-01', ngay: '' };
      await m.g.scrBangCong(); await tick();
      bam(q(m, '[data-bcnguoi="E1"]')); await tick();
      return m;
    };
    var m = await mo(1);
    dung('dòng nghỉ mỗi tuần', chu(sheet(m)).indexOf('Nghỉ mỗi tuần: 1 ngày') >= 0 && chu(sheet(m)).indexOf('Máy gợi ý 2 ngày') >= 0);
    bam(luaChon(sheet(m), 'Nghỉ mỗi tuần')); await tick();
    dung('hai lựa chọn kèm số tiếng', chu(sheet(m)).indexOf('208 tiếng') >= 0 && chu(sheet(m)).indexOf('168 tiếng') >= 0);
    bam(luaChon(sheet(m), 'Nghỉ 2 ngày')); await tick(); await tick();
    bang('gửi', goiCua(m, 'vagabond.nghi_tuan_ns.luu').map(function (x) { return x.ts; }), [{ nhan_vien: 'E1', so: '2', thang: '2027-01' }]);
    m = await mo(0);
    dung('quản lý không thấy', chu(sheet(m)).indexOf('Nghỉ mỗi tuần') < 0 && chu(sheet(m)).indexOf('Thứ Hai 04/01') >= 0);
  });

  await ca('v787 Codex #737 (v823 màn Chi tiết ca): tài khoản Phòng Nhân sự chỉ xem (sua_gio 0) bấm dòng mở Chi tiết ca, không có thẻ Điều chỉnh giờ, không gọi sua_gio', async function () {
    TRA_THEO = { 'vagabond.cham_cong.bang_cong': function () {
      return { che_do: 'hom_nay', ngay: HN, sua: 1, sua_gio: 0, dem: { da_vao: 1, di_muon: 0, chua_cham: 0, nghi_phep: 0 }, dong: [
        { ma: 'L1', ho_ten: 'Người Một', ten_ca: 'Full Sáng', k: 'dung_gio', chu: 'Đúng giờ', mau: 'g', vao: '05:52' }] };
    }, 'vagabond.cham_cong.chi_tiet_ca': { ma: 'L1', ho_ten: 'Người Một', ten_ca: 'Full Sáng', k: 'dung_gio', chu: 'Đúng giờ', mau: 'g', vao: '05:52', ra: '14:31',
      vao_dung: '05:52', ra_dung: '14:31', gio_cong: 8, cong: 1, nhat_ky: [], sua_duoc: 0, ly_khong_sua: 'Tài khoản đang chỉ xem bảng công.', ly_do_mau: ['Quên chấm', 'Khác'] } };
    var m = dungMoi(['VGB - Phòng Nhân sự']);
    m.g.bcS = { che_do: 'hom_nay', loc: '', thang: '', ngay: '' };
    await m.g.scrBangCong(); await tick();
    bam(q(m, '[data-bcca="L1"]')); await tick(); await tick();
    bang('mở Chi tiết ca đúng dòng', goiCua(m, 'vagabond.cham_cong.chi_tiet_ca').map(function (x) { return x.ts.ma; }), ['L1']);
    bang('không gọi sửa giờ', goiCua(m, 'vagabond.cham_cong.sua_gio').length, 0);
    dung('không hỏi giờ vào', !m.g._hoiChu);
    dung('không có thẻ Điều chỉnh giờ', !m.khung.querySelectorAll('[data-bccagio]').length && !m.chan.querySelectorAll('[data-bccaluu]').length);
    dung('báo chỉ xem', m.khung.innerHTML.indexOf('chỉ xem') >= 0);
  });

  await ca('v823, v869 Ca phát sinh và sửa giờ: dòng Hôm nay ghi tính theo giờ tháng và số giờ, không ghi công theo ngày; Chi tiết ca hiện giờ tháng X/216, còn thiếu; chạm dòng mở Chi tiết ca (giờ máy chấm, nhật ký); sửa phải chọn lý do, Khác phải ghi chú, gửi đúng giờ, lý do, số lần lưu', async function () {
    TRA_THEO = { 'vagabond.cham_cong.bang_cong': function () {
      return { che_do: 'hom_nay', ngay: HN, sua: 1, sua_gio: 1, gio_chuan_ps: 8, dem: { da_vao: 2, phat_sinh: 2 }, dong: [
        { ma: 'P1', ho_ten: 'Người Một', ten_ca: 'Ca phát sinh', k: 'dung_gio', chu: 'Ca phát sinh', mau: 'g', vao: '08:38', ra: '17:05', phat_sinh: 1, trang_thai: 'Đã gửi', gio_cong: 8, cong: 1 },
        { ma: 'P2', ho_ten: 'Người Hai', ten_ca: 'Ca phát sinh', k: 'dung_gio', chu: 'Ca phát sinh', mau: 'g', vao: '14:11', ra: '17:08', phat_sinh: 1, trang_thai: 'Đã gửi', gio_cong: 2.95, cong: 0.369 },
        { ma: 'L3', ho_ten: 'Người Ba', ten_ca: 'Full Sáng', k: 'dang_lam', chu: 'Đang làm', mau: 'b', vao: '06:00', phat_sinh: 0, gio_cong: 0, cong: 0 }] };
    }, 'vagabond.cham_cong.chi_tiet_ca': { ma: 'P1', ho_ten: 'Người Một', ten_ngay: 'Hôm nay', ten_ca: 'Ca phát sinh', k: 'dung_gio', chu: 'Ca phát sinh', mau: 'g', vao: '08:38', ra: '17:05',
      phat_sinh: 1, trang_thai: 'Đã gửi', gio_cong: 8, cong: 1, vao_dung: '08:38', ra_dung: '17:05', gio_chuan_ps: 8, sua_duoc: 1, ban_luu: 3, dung_gio_sua: 1,
      ps_thang: { thang: '2026-12', gio: 120, can: 216, thieu: 96, gio_thang: 216 },
      ly_do_mau: ['Quên chấm', 'Máy chấm lỗi', 'Mạng lỗi', 'Khác'],
      nhat_ky: [{ luc: '2026-12-15 17:20', ten: 'Quản Lý Thử', vao_cu: '08:30', ra_cu: '17:05', vao_moi: '08:38', ra_moi: '17:05', ly_do: 'Máy chấm lỗi', nguon: 'sua' }] } };
    var m = dungMoi(['Accounts Manager']);
    m.g.bcS = { che_do: 'hom_nay', loc: '', thang: '', ngay: '' };
    await m.g.scrBangCong(); await tick();
    var html = m.khung.innerHTML;
    dung('dòng phát sinh ghi giờ tháng và số giờ', html.indexOf('Tính theo giờ tháng · 8 giờ') >= 0);
    dung('về sớm chỉ ghi số giờ, không ghi công', html.indexOf('Tính theo giờ tháng · 2,95 giờ') >= 0 && html.indexOf('0,37 công') < 0 && html.indexOf('Chuẩn 8 tiếng') < 0);
    dung('ca đang làm không ghi số công', html.indexOf('0 công') < 0);
    bam(q(m, '[data-bcloc="phat_sinh"]')); await tick();
    bang('chip Ca phát sinh lọc theo cờ dòng', m.khung.querySelectorAll('[data-bcca]').length, 2);
    bam(q(m, '[data-bcca="P1"]')); await tick(); await tick();
    var ct = m.khung.innerHTML;
    dung('giờ máy chấm', ct.indexOf('vào 08:38 · ra 17:05') >= 0);
    dung('nhật ký đóng sẵn: một dòng đếm, lần gần nhất, chưa in chi tiết', ct.indexOf('Nhật ký sửa giờ (1)') >= 0 && ct.indexOf('Gần nhất: 15/12 17:20 · Quản Lý Thử') >= 0 && ct.indexOf('vào 08:30 thành 08:38') < 0);
    dung('nhật ký đặt dưới thẻ Điều chỉnh giờ', ct.indexOf('Điều chỉnh giờ') >= 0 && ct.indexOf('Nhật ký sửa giờ (1)') > ct.indexOf('data-bccagio'));
    bam(q(m, '[data-bccank]')); await tick();
    ct = m.khung.innerHTML;
    dung('bấm mở: có người, giờ cũ thành giờ mới, lý do', ct.indexOf('15/12 17:20 · Quản Lý Thử') >= 0 && ct.indexOf('vào 08:30 thành 08:38') >= 0 && ct.indexOf('Lý do: Máy chấm lỗi') >= 0);
    dung('giờ tháng: 120/216 tiếng, còn thiếu 96, làm bù', ct.indexOf('120/216 tiếng') >= 0 && ct.indexOf('chuẩn 216 tiếng, còn thiếu 96 tiếng') >= 0 && ct.indexOf('làm bù ngày khác') >= 0);
    bam(m.chan.querySelectorAll('[data-bccaluu]')[0]); await tick();
    bang('chưa chọn lý do: không gửi', goiCua(m, 'vagabond.cham_cong.sua_gio').length, 0);
    dung('báo chọn lý do', m.toast.join(' ').indexOf('Chọn lý do') >= 0);
    bam(q(m, '[data-bccaly="Khác"]')); await tick();
    var gr = m.khung.querySelectorAll('[data-bccagio="ra"]')[0]; gr.value = '16:30'; gr.oninput();
    bam(m.chan.querySelectorAll('[data-bccaluu]')[0]); await tick();
    bang('Khác chưa ghi chú: không gửi', goiCua(m, 'vagabond.cham_cong.sua_gio').length, 0);
    bam(q(m, '[data-bccaly="Quên chấm"]')); await tick();
    var gc = m.khung.querySelectorAll('#bcca_ghi')[0] || m.khung.querySelector('#bcca_ghi'); gc.value = 'về lúc 16:30'; gc.oninput();
    bam(m.chan.querySelectorAll('[data-bccaluu]')[0]); await tick(); await tick();
    bang('gửi đúng giờ, lý do, số lần lưu', goiCua(m, 'vagabond.cham_cong.sua_gio').map(function (x) { return x.ts; }),
      [{ ma: 'P1', vao: '08:38', ra: '16:30', ly_do: 'Quên chấm: về lúc 16:30', ban_luu: 3 }]);
  });

  await ca('v823 Codex #786 (luật 2b.17): ca sửa 12 lần, nhật ký đóng sẵn thành một dòng đếm dưới thẻ Điều chỉnh giờ, ô giờ đứng trước; bấm mới mở đủ 12 lần, bấm lại thu gọn; giờ đang gõ không mất', async function () {
    var nk12 = [];
    for (var i = 0; i < 12; i++) nk12.push({ luc: '2026-12-15 1' + (i % 10) + ':0' + (i % 6), ten: 'Quản Lý ' + i, vao_cu: '08:0' + (i % 10), ra_cu: '17:00', vao_moi: '08:1' + (i % 10), ra_moi: '17:00', ly_do: 'Máy chấm lỗi', nguon: 'sua' });
    TRA_THEO = { 'vagabond.cham_cong.bang_cong': function () {
      return { che_do: 'hom_nay', ngay: HN, sua: 1, sua_gio: 1, gio_chuan_ps: 8, dem: { da_vao: 1 }, dong: [
        { ma: 'P9', ho_ten: 'Người Chín', ten_ca: 'Full Sáng', k: 'dung_gio', chu: 'Đúng giờ', mau: 'g', vao: '08:00', ra: '17:00', phat_sinh: 0, gio_cong: 8, cong: 1 }] };
    }, 'vagabond.cham_cong.chi_tiet_ca': { ma: 'P9', ho_ten: 'Người Chín', ten_ca: 'Full Sáng', k: 'dung_gio', chu: 'Đúng giờ', mau: 'g', vao: '08:00', ra: '17:00',
      vao_dung: '08:19', ra_dung: '17:00', gio_cong: 8, cong: 1, sua_duoc: 1, ban_luu: 12, dung_gio_sua: 1, ly_do_mau: ['Quên chấm', 'Máy chấm lỗi', 'Mạng lỗi', 'Khác'], nhat_ky: nk12 } };
    var m = dungMoi(['Accounts Manager']);
    m.g.bcS = { che_do: 'hom_nay', loc: '', thang: '', ngay: '' };
    await m.g.scrBangCong(); await tick();
    bam(q(m, '[data-bcca="P9"]')); await tick(); await tick();
    var ct = m.khung.innerHTML;
    var dem = function (html) { return html.split('thành 08:1').length - 1; };
    bang('đóng sẵn: không in dòng nhật ký nào', dem(ct), 0);
    dung('dòng đếm 12 lần', ct.indexOf('Nhật ký sửa giờ (12)') >= 0);
    dung('ô giờ đứng trước nhật ký', ct.indexOf('data-bccagio') >= 0 && ct.indexOf('data-bccagio') < ct.indexOf('Nhật ký sửa giờ (12)'));
    var gr = m.khung.querySelectorAll('[data-bccagio="ra"]')[0]; gr.value = '16:45'; gr.oninput();
    bam(q(m, '[data-bccank]')); await tick();
    bang('bấm mở: đủ 12 lần', dem(m.khung.innerHTML), 12);
    bang('giờ đang gõ giữ nguyên', m.khung.querySelectorAll('[data-bccagio="ra"]')[0].value, '16:45');
    bam(q(m, '[data-bccank]')); await tick();
    bang('bấm lại thu gọn', dem(m.khung.innerHTML), 0);
  });

  await ca('v869 Ca phát sinh theo giờ tháng: màn Chấm công ghi "tính theo giờ tháng" và tiến độ tháng 120/216, còn thiếu 96; đủ thì ghi đã đủ; Bảng công tháng ghi phát sinh X/Y tiếng, thiếu Z', async function () {
    var kq = { co_ho_so: 1, dong_y: { anh: 0, vi_tri: 0, thiet_bi: 1 }, nut: { viec: 'vao', chu: 'Vào ca' }, bay_gio: '2026-12-16 09:00', ca: null, chup_anh: 0, kiem: 'wifi',
      dk: [], gan_day: [], ps_thang: { thang: '2026-12', gio: 120, can: 216, thieu: 96, gio_thang: 216 } };
    TRA_THEO = { 'vagabond.cham_cong.cua_toi': kq };
    var m = dungMoi([]);
    await m.g.scrCc(); await tick();
    var c = chu(m.khung);
    dung('tên nút nói tính theo giờ tháng, không chuẩn 8 tiếng', c.indexOf('Chấm lúc này là Ca phát sinh, tính theo giờ tháng') >= 0 && c.indexOf('chuẩn 8 tiếng') < 0);
    dung('tiến độ tháng', c.indexOf('Ca phát sinh tháng này: 120/216 tiếng, còn thiếu 96') >= 0);
    TRA_THEO = { 'vagabond.cham_cong.cua_toi': Object.assign({}, kq, { ps_thang: { thang: '2026-12', gio: 216.5, can: 216, thieu: 0, gio_thang: 216 } }) };
    var m2 = dungMoi([]);
    await m2.g.scrCc(); await tick();
    dung('đủ thì ghi đã đủ', chu(m2.khung).indexOf('216,5/216 tiếng, đã đủ') >= 0);
    TRA_THEO = { 'vagabond.cham_cong.cua_toi': Object.assign({}, kq, { ps_thang: { thang: '2026-12', gio: 120, can: 216, thieu: 96, cau: 'Tháng 12: đã làm 120/216 tiếng, còn phải làm 96 tiếng trong 15 ngày nữa.' } }) };
    var m4 = dungMoi([]);
    await m4.g.scrCc(); await tick();
    dung('v1252 câu còn phải làm bao nhiêu tiếng, chỉ một dòng', chu(m4.khung).indexOf('còn phải làm 96 tiếng') >= 0 && chu(m4.khung).indexOf('Ca phát sinh tháng này:') < 0);
    dung('v1252 câu báo sau khi chấm có số tiếng', m4.g.ccBienNhan({ loai: 'Ra ca', luc: '16:47', gio_thang: 'Tháng 12: đủ.' }, 'ra') === 'Ra ca lúc 16:47. Tháng 12: đủ.');
    TRA_THEO = { 'vagabond.cham_cong.cua_toi': Object.assign({}, kq, { ps_thang: null }) };
    var m3 = dungMoi([]);
    await m3.g.scrCc(); await tick();
    bang('tháng chưa có Ca phát sinh: không có dòng tiến độ', m3.khung.querySelectorAll('[data-ccps]').length, 0);
    TRA_THEO = { 'vagabond.cham_cong.bang_cong': function () {
      return { che_do: 'thang', thang: '2026-12', hom_nay: '2026-12-16', ke_toan: 1, ky: {}, nguoi: [
        { nhan_vien: 'E1', ho_ten: 'Người Một', bo_phan: 'BP', chu: 'Có ca phát sinh', mau: 'y', dong: [],
          tong: { cong: 15, gio: 120, di_muon: 0, quen_vao: 0, quen_ra: 0, nghi_phep: 0, gio_ps: 120, can_ps_gio: 216, thieu_ps_gio: 96 } }] };
    } };
    var m4 = dungMoi(['Accounts Manager']);
    m4.g.bcS = { che_do: 'thang', loc: 'tat_ca', thang: '', ngay: '' };
    await m4.g.scrBangCong(); await tick();
    dung('bảng công tháng ghi phát sinh 120/216 tiếng, thiếu 96', chu(m4.khung).indexOf('phát sinh 120/216 tiếng, thiếu 96') >= 0);
  });

  await ca('v1300 Bảng chấm công lọc theo chi nhánh: chọn ở Tháng thì tải đúng chi nhánh, xuất Excel đúng chi nhánh, câu hỏi Khoá kỳ đếm cả tháng, sang Hôm nay vẫn giữ; Mọi chi nhánh thì bỏ lọc', async function () {
    var DSD = [{ ma: 'd1', ten: 'Quầy Một' }, { ma: 'd2', ten: 'Quầy Hai' }];
    TRA_THEO = { 'vagabond.cham_cong.bang_cong': function (ts) {
      var chung = { ds_diem: DSD, diem: ts.diem || '', ten_diem: ts.diem ? 'Quầy Hai' : '' };
      if (ts.che_do !== 'thang') return Object.assign({ che_do: 'hom_nay', ngay: HN, dem: {}, dong: ts.diem ? [] : [{ ma: 'L1', ho_ten: 'Người Một', ten_ca: 'Full Sáng', k: 'dung_gio', chu: 'Đúng giờ', mau: 'g', vao: '05:52' }] }, chung);
      return Object.assign({ che_do: 'thang', thang: '2026-12', hom_nay: HN, ke_toan: 1, ky: {}, can_sua: 3, nguoi: [
        { nhan_vien: 'E1', ho_ten: 'Người Một', bo_phan: 'BP1', chu: 'Đi muộn', mau: 'y', mot_phan: ts.diem ? 1 : 0, tong: { cong: 2, gio: 16, di_muon: 1, quen_vao: 0, quen_ra: 0, nghi_phep: 0 }, dong: [] }] }, chung);
    }, 'vagabond.cham_cong.xuat': function () { return { ten: 'x.xlsx', tep: '' }; }, 'vagabond.bao_cao_ns.xuat_excel': function () { return { ten: 'n.xlsx', tep: '', so_dong: 0 }; } };
    var m = dungMoi(['Accounts Manager']), cuoi = function () { var g = goiCua(m, 'vagabond.cham_cong.bang_cong'); return [g.length, g[g.length - 1].ts.che_do, g[g.length - 1].ts.diem]; };
    m.g.bcS = { che_do: 'thang', loc: '', thang: '', ngay: '' };
    await m.g.scrBangCong(); await tick();
    bang('ba chip chi nhánh', m.khung.querySelectorAll('[data-bcdiem]').map(function (x) { return x.getAttribute('data-bcdiem'); }), ['', 'd1', 'd2']);
    bam(q(m, '[data-bcdiem="d2"]')); await tick(); await tick();
    bang('tải đúng chi nhánh', cuoi(), [2, 'thang', 'd2']);
    dung('dòng ghi tên đủ của nơi đang xem', chu(m.khung).indexOf('Đang xem: Quầy Hai') >= 0);
    dung('nói rõ còn ca nơi khác', chu(m.khung).indexOf('còn ca ở chi nhánh khác') >= 0);
    bam(m.chan.querySelectorAll('[data-bcxuat]')[0]); await tick(); await tick();
    bang('xuất đúng chi nhánh', goiCua(m, 'vagabond.cham_cong.xuat').map(function (x) { return x.ts; }), [{ thang: '2026-12', diem: 'd2' }]);
    bam(m.chan.querySelectorAll('[data-bckhoa]')[0]); await tick(); await tick();
    dung('khoá kỳ đếm cả tháng', String(m.g._hoiThan).indexOf('Còn 3 người có dòng cần sửa') === 0);
    bam(q(m, '[data-bccd="hom_nay"]')); await tick(); await tick();
    bang('sang Hôm nay vẫn giữ', cuoi().slice(1), ['hom_nay', 'd2']);
    dung('chi nhánh không có ca nói rõ', chu(m.khung).indexOf('Không có ca nào ở chi nhánh đang lọc (Quầy Hai)') >= 0);
    bam(m.chan.querySelectorAll('[data-bcxuatngay]')[0]); await tick(); await tick();
    bang('xuất ngày đúng chi nhánh', JSON.parse(goiCua(m, 'vagabond.bao_cao_ns.xuat_excel')[0].ts.tham_so), { ngay: HN, diem: 'd2', chi: [] });
    bam(q(m, '[data-bcdiem=""]')); await tick(); await tick();
    bang('bỏ lọc', [cuoi().slice(1), m.khung.querySelectorAll('[data-bcca]').length], [['hom_nay', ''], 1]);
    bang('tên dài rút gọn dưới 16 ký tự, trùng thì bỏ đoạn đầu giống nhau, tên ngắn giữ nguyên', [m.g.bcTenChip('Kiosk Đường Hoa Mẫu Số Một', ['Kiosk Đường Hoa Mẫu Số Một']), m.g.bcTenChip('Kiosk Đường Hoa Mẫu Số Một', ['Kiosk Đường Hoa Mẫu Số Một', 'Kiosk Đường Hoa Mẫu Số Hai']), m.g.bcTenChip('Quầy & Bếp')],
      ['Kiosk Đường Hoa…', 'Số Một', 'Quầy & Bếp']);
    var CA = ['Sáng (7:00-15:30)', 'Trưa (9:00-17:30)', 'Tối (14:00-22:30)'].map(function (x, i) { return { k: 'c' + i, ten: 'Toàn Thời Gian Ca ' + x }; });
    var ten = CA.map(function (d) { return d.ten; });
    bang('v1327 chip ca giữ phần phân biệt, dưới 16 ký tự', ten.map(function (x) { return m.g.bcTenChip(x, ten); }), ['Ca Sáng…', 'Ca Trưa…', 'Ca Tối…']);
    var gan = ['Toàn Thời Gian Ca Sáng (7:00-11:00)', 'Toàn Thời Gian Ca Sáng (7:30-11:30)', 'Toàn Thời Gian Ca Sáng (7:00-11:00) khu A'];
    var gon = gan.map(function (x) { return m.g.bcTenChip(x, gan); });
    bang('chỉ khác giờ: vẫn khác nhau và gọn', [gon.filter(function (x, i) { return gon.indexOf(x) === i && x.length <= 16; }).length], [3]);
    bang('bảng chọn nhiều đọc tên đủ, mã lọc không đổi', m.g.locTapDs(m.g.bcHangChon('Ca làm', 'data-bccalam', 'Mọi ca', '', CA).html).ds.map(function (d) { return [d.k, d.du]; }), CA.map(function (d) { return [d.k, d.ten]; }));
    bang('áp Chọn nhiều, Loại trừ xong chip tổng hợp vẫn gọn', ['c0|c1', '!c0'].map(function (v) { return m.g.locGonTom(m.g.locTapThem(m.g.bcHangChon('Ca làm', 'data-bccalam', 'Mọi ca', v, CA))).chu; }), ['Ca Sáng…, Ca Trưa…', 'Trừ Ca Sáng…']);
    var moGoc = m.g.locNhieuMo, bangMo = null; m.g.locNhieuMo = function (o) { bangMo = o; };
    m.khung.innerHTML = m.g.locGon([m.g.bcHangChon('Ca làm', 'data-bccalam', 'Mọi ca', '', CA)]);
    m.g.locTapMo(m.khung.querySelector('[data-locnhieu]')); m.g.locNhieuMo = moGoc;
    bang('mở bảng Chọn nhiều thấy tên đầy đủ', bangMo.ds, CA);
  });

  await ca('v1305 Bảng chấm công, Ngày: xem Hôm qua, chọn ngày bất kỳ; lọc bộ phận, ca, loại nhân viên thì ô đếm và danh sách cùng đổi; tìm tên không dấu không vẽ lại ô đang gõ; Excel đúng dòng đang hiện kèm bộ lọc', async function () {
    var D = function (ma, ten, bp, ca, k, loai) { return { ma: ma, nhan_vien: ma, ho_ten: ten, bo_phan: bp, ca: ca, ten_ca: ca ? 'Ca ' + ca : 'Ca phát sinh', phat_sinh: ca ? 0 : 1, k: k, chu: k, mau: 'g', vao: k === 'chua_cham' ? '' : '06:00', loai_nv: loai }; };
    TRA_THEO = { 'vagabond.cham_cong.bang_cong': function (ts) {
      return { che_do: 'hom_nay', hom_nay: HN, ngay: ts.ngay_xem || HN, ten_bp: { PHA: 'Pha chế', THU: 'Thu <b>ngân</b>' }, dong: ts.ngay_xem === '2026-11-20' ? [] : [
        D('L1', 'Đặng Thử Ân', 'PHA', 'sang', 'dung_gio', 'Toàn thời gian'), D('L2', 'Lê Mẫu Bình', 'PHA', 'toi', 'chua_cham', 'Bán thời gian'), D('L3', 'Trần Giả An', 'THU', 'sang', 'di_muon', ''), D('L4', 'Võ Thử Chi', 'THU', '', 'dang_lam', 'Bán thời gian')] };
    }, 'vagabond.bao_cao_ns.xuat_excel': function () { return { ten: 'n.xlsx', tep: '', so_dong: 0 }; } };
    var m = dungMoi(['Accounts Manager']), hien = function () { return m.khung.querySelectorAll('[data-bcca]').map(function (x) { return x.getAttribute('data-bcca'); }); };
    var dem = function (k) { return chu(m.khung.querySelectorAll('[data-bcloc="' + k + '"]').filter(function (x) { return x.getAttribute('style').indexOf('64px') >= 0; })[0]); };
    await m.g.scrBangCong(); await tick();
    bang('đủ bốn ca', [hien(), dem('da_vao'), dem('chua_cham')], [['L1', 'L2', 'L3', 'L4'], '3Đã vào', '1Chưa chấm']);
    dung('tên bộ phận thoát chữ, không hiện mã', m.g.bcHangChon('x', 'data-bcbp', 'Mọi', '', [{ k: 'a', ten: '<b>A' }, { k: 'b', ten: 'B' }]).html.indexOf('<b>A') < 0 && chu(q(m, '[data-bcbp="PHA"]')) === 'Pha chế');
    bam(q(m, '[data-bcbp="PHA"]')); await tick();
    bang('bộ phận: ô đếm đổi theo', [hien(), dem('da_vao'), dem('chua_cham')], [['L1', 'L2'], '1Đã vào', '1Chưa chấm']);
    bam(q(m, '[data-bcbp=""]')); bam(q(m, '[data-bccalam="_ps"]')); await tick();
    bang('ca phát sinh', hien(), ['L4']);
    bam(q(m, '[data-bccalam="sang"]')); bam(q(m, '[data-bcloai="_trong"]')); await tick();
    bang('ca sáng, chưa ghi loại', hien(), ['L3']);
    bam(q(m, '[data-bcloai=""]')); await tick();
    var o = q(m, '#bcTim'); go(m, o, 'AN dang'); await tick();
    bang('tìm không dấu, đủ từng chữ, ô đang gõ giữ nguyên', [hien(), q(m, '#bcTim') === o], [['L1'], true]);
    bam(m.chan.querySelectorAll('[data-bcxuatngay]')[0]); await tick(); await tick();
    bang('Excel', JSON.parse(goiCua(m, 'vagabond.bao_cao_ns.xuat_excel')[0].ts.tham_so), { ngay: HN, diem: '', chi: ['L1'], loc: { ca: 'sang', ten: 'AN dang' } });
    go(m, q(m, '#bcTim'), ''); bam(q(m, '[data-bccalam=""]')); await tick();
    bam(q(m, '[data-bcngay="2026-11-30"]')); await tick(); await tick();
    bang('Hôm qua', goiCua(m, 'vagabond.cham_cong.bang_cong').pop().ts.ngay_xem, '2026-11-30');
    m.g._ngay = ['2026-11-20']; bam(q(m, '[data-bcchon]')); await tick(); await tick();
    bang('ngày bất kỳ', [goiCua(m, 'vagabond.cham_cong.bang_cong').pop().ts.ngay_xem, chu(q(m, '[data-bcchon]'))], ['2026-11-20', 'Ngày 20/11/2026']);
    dung('ngày không có ca nói đúng ngày', chu(m.khung).indexOf('Ngày 20/11 chưa có ca nào') >= 0);
    m.g._ngay = ['']; bam(q(m, '[data-bcchon]')); await tick(); await tick();
    bang('đóng lịch không chọn thì giữ nguyên', m.g.bcS.ngay, '2026-11-20');
    bam(q(m, '[data-bccd="tuan"]')); await tick(); await tick();
    bang('đổi khoảng ngày thì về kỳ này', goiCua(m, 'vagabond.cham_cong.bang_cong').pop().ts.ngay_xem, '');
  });

  await ca('v1305 Bảng chấm công, Tuần và Tháng: lọc đúng từng vấn đề trong mọi người chứ không chỉ người Cần xem; bộ phận đang lọc mà kỳ khác không có ai vẫn bỏ được; Excel tuần, tháng gồm người qua bộ lọc, mặc định Cần xem thì tệp vẫn đủ người', async function () {
    var N = function (ma, bp, mau, tong, loai) { return { nhan_vien: ma, ho_ten: 'Người ' + ma, bo_phan: bp, chu: 'x', mau: mau, loai_nv: loai, dong: [], tong: Object.assign({ cong: 1, gio: 8, di_muon: 0, ve_som: 0, quen_vao: 0, quen_ra: 0, nghi_phep: 0, nghi_khong_phep: 0, phat_sinh: 0 }, tong) }; };
    TRA_THEO = { 'vagabond.cham_cong.bang_cong': function (ts) {
      var ng = [N('A', 'PHA', 'y', { di_muon: 2, tc_15: 1.5 }, 'Toàn thời gian'), N('B', 'PHA', 'g', { nghi_phep: 1, thieu_ps_gio: 8, gio_ps: 3 }, 'Bán thời gian'), N('C', 'THU', 'r', { quen_ra: 1, di_muon: 1 }, 'Bán thời gian'), N('D', 'THU', 'g', {}, 'Bán thời gian')];
      return { che_do: ts.che_do, thang: ts.thang || '2026-12', tu: ts.ngay_xem === '2026-11-18' ? '2026-11-16' : '2026-11-30', hom_nay: HN, ke_toan: 1, ky: {}, ten_bp: { PHA: 'Pha chế', THU: 'Thu ngân' }, nguoi: ts.thang === '2026-11' ? ng.slice(2) : ng };
    }, 'vagabond.cham_cong.xuat': function () { return { ten: 'x.xlsx', tep: '' }; } };
    var m = dungMoi(['Accounts Manager']), hien = function () { return m.khung.querySelectorAll('[data-bcnguoi]').map(function (x) { return x.getAttribute('data-bcnguoi'); }).join(''); };
    var xuat = async function () { bam(m.chan.querySelectorAll('[data-bcxuat]')[0]); await tick(); await tick(); return goiCua(m, 'vagabond.cham_cong.xuat').pop().ts; };
    m.g.bcS.che_do = 'thang'; await m.g.scrBangCong(); await tick();
    bang('mặc định Cần xem, tệp vẫn đủ người', [hien(), await xuat()], ['AC', { thang: '2026-12', diem: '' }]);
    var vd = {}; ['di_muon', 've_som', 'quen_cham', 'nghi_phep', 'nghi_khong_phep', 'phat_sinh', 'tang_ca', 'thieu_gio'].forEach(function (k) { bam(q(m, '[data-bcvd="' + k + '"]')); vd[k] = hien(); });
    bang('từng vấn đề', vd, { di_muon: 'AC', ve_som: '', quen_cham: 'C', nghi_phep: 'B', nghi_khong_phep: '', phat_sinh: 'B', tang_ca: 'A', thieu_gio: 'B' });
    m.g.bcS.vd = '!di_muon'; m.g.bcVe(); bang('loại trừ', hien(), 'BD');
    m.g.bcS.vd = 'tang_ca|quen_cham'; m.g.bcVe(); bang('chọn nhiều', hien(), 'AC');
    bang('tệp đúng người, kèm bộ lọc', await xuat(), { thang: '2026-12', diem: '', loc: '{"van_de":"tang_ca|quen_cham"}', chi: '["A","C"]' });
    bam(q(m, '[data-bcvd=""]')); await tick(); bang('bỏ vấn đề thì về Cần xem', hien(), 'AC');
    go(m, q(m, '#bcTim'), 'nguoi d'); await tick(); bang('gõ tên thì tìm cả người đủ công', hien(), 'D');
    go(m, q(m, '#bcTim'), ''); bam(q(m, '[data-bcbp="PHA"]')); await tick();
    bam(q(m, '[data-bcthang="2026-11"]')); await tick(); await tick();
    bang('tháng khác không có bộ phận đó: vẫn ghi tên, bỏ được', [hien(), chu(q(m, '[data-bcbp="PHA"]'))], ['', 'Pha chế']);
    bam(q(m, '[data-bcbp=""]')); await tick(); bang('bỏ lọc bộ phận', hien(), 'C');
    bam(q(m, '[data-bccd="tuan"]')); await tick(); await tick();
    dung('Tuần không có Thiếu tiếng, không có Khoá kỳ', !q(m, '[data-bcvd="thieu_gio"]') && !m.chan.querySelectorAll('[data-bckhoa]').length);
    bang('tuần trước', chu(q(m, '[data-bcngay="2026-11-23"]')), 'Tuần trước');
    m.g._ngay = ['2026-11-18']; bam(q(m, '[data-bcchon]')); await tick(); await tick();
    bang('chọn tuần', chu(q(m, '[data-bcchon]')), '16/11 đến 22/11');
    bang('Excel tuần', await xuat(), { tuan: '2026-11-16', diem: '' });
    bang('đầu tuần, qua năm', [m.g.bcThuHai('2027-01-03'), m.g.bcThuHai('2027-01-04'), m.g.bcCongNgay('2027-01-01', -1)], ['2026-12-28', '2027-01-04', '2026-12-31']);
  });

  await ca('v1300 đổi chi nhánh liên tiếp: câu trả lời muộn của lượt trước không đè lượt sau', async function () {
    var tra = {};
    TRA_THEO = { 'vagabond.cham_cong.bang_cong': function (ts) { return new Promise(function (ok) { tra[ts.diem] = function () { ok({ che_do: 'hom_nay', ngay: HN, dem: {}, diem: ts.diem, ten_diem: 'Quầy ' + ts.diem, dong: [], ds_diem: [] }); }; }); } };
    var m = dungMoi(['Accounts Manager']);
    m.g.bcS = { che_do: 'hom_nay', loc: '', thang: '', ngay: '', diem: 'd1' };
    m.g.scrBangCong(); await tick();
    m.g.bcS.diem = 'd2'; m.g.scrBangCong(); await tick();
    tra.d2(); await tick(); tra.d1(); await tick();
    bang('đang xem', m.g.bcKq.diem, 'd2');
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
    dung('không gửi cờ màn', d.diem[0].co_ip === undefined);
  });

  /* ---------------- v706 (anh Việt 01/12/2026) ---------------- */
  var CD6 = function () {
    return { ban: 5, tinh_trang: {}, ten_kiem: { wifi_dinh_vi: 'Wifi công ty + Định vị' }, ten_yc: { nghi: 'Xin nghỉ' }, ip_hien_tai: '203.0.113.7',
      chuc_ns: [{ k: 'duyet', t: 'Duyệt yêu cầu' }, { k: 'xep_lich', t: 'Xếp lịch' }, { k: 'bang_cong', t: 'Bảng chấm công' }, { k: 'nhan_vien', t: 'Nhân viên' }],
      ds_bo_phan: [{ ma: 'BP1 - TV', ten: 'Phục vụ' }, { ma: 'BP2 - TV', ten: 'Pha chế' }],
      cd: { kiem: 'wifi_dinh_vi', dang_ky_ca: 1, dang_ky_truoc_ngay: 1, quyen: {},
        ca: [{ ma: 'fs', ten: 'Full Sáng', vao: '06:00', ra: '14:30', nghi_giua: 0, so_nguoi: 2, he_so: 1, hoat_dong: 1, diem: [], bo_phan: [] }],
        diem: [{ ma: 'd1', ten: 'Điểm Mẫu', ten_wifi: 'Wifi Mẫu', ip: ['198.51.100.4'], co_ip: 1, vi_do: 10.7769, kinh_do: 106.7009, ban_kinh: 100, hoat_dong: 1 }],
        loai_nghi: [], yeu_cau: { nghi: { bat: 1, toi_da: null, truoc_gio: 0, cap: 1 } }, bo_phan: { 'BP1 - TV': { phu_trach: ['ql@example.com'], toi_da: 1 } }, theo_ca: {} } };
  };

  await ca('v706 đường lùi Cài đặt chấm công: tổng quan > nhóm > mục là ba nấc; Back từ Ca làm việc về nhóm, Back nữa về tổng quan (không bay về trang Nhân sự)', async function () {
    TRA_THEO = { 'vagabond.cham_cong.cai_dat_xem': CD6(), 'vagabond.cham_cong.cai_dat_luu': CD6() };
    var m = dungMoi(['Accounts Manager']);
    m.g.go(m.g.scrCdCc); await tick();
    bang('một nấc', m.g.S.stack.length, 1);
    bam(q(m, '[data-cdcnhom="ca"]')); await tick();
    bang('nhóm là nấc thứ hai', [m.g.S.stack.length, m.g._t], [2, 'Ca làm việc']);
    bam(q(m, '[data-cdcmot="0"]')); await tick();
    bang('mục là nấc thứ ba', [m.g.S.stack.length, m.g._t], [3, 'Full Sáng']);
    m.g.back(); await tick();
    bang('Back về nhóm', [m.g.S.stack.length, m.g._t], [2, 'Ca làm việc']);
    m.g.back(); await tick(); await tick();
    bang('Back về tổng quan', [m.g.S.stack.length, m.g._t], [1, 'Cài đặt chấm công']);
    bam(q(m, '[data-cdcnhom="ca"]')); await tick();
    bam(q(m, '[data-cdcmot="0"]')); await tick();
    bam(m.chan.querySelectorAll('[data-cdcthoi]')[0]); await tick();
    bang('Thôi lùi một nấc', [m.g.S.stack.length, m.g._t], [2, 'Ca làm việc']);
    bam(q(m, '[data-cdcmot="0"]')); await tick();
    bam(m.chan.querySelectorAll('[data-cdcxong]')[0]); await tick(); await tick();
    bang('Xong mục này lưu rồi lùi về nhóm', [goiCua(m, 'vagabond.cham_cong.cai_dat_luu').length, m.g.S.stack.length, m.g._t], [1, 2, 'Ca làm việc']);
  });

  await ca('v706 Điểm làm: hiện tên Wifi, địa chỉ mạng đã lấy, tọa độ và nút Google Maps; bỏ một địa chỉ; dán tọa độ; Lấy mạng ở lại màn và hiện địa chỉ mới', async function () {
    var sau = CD6(); sau.cd.diem[0].ip = ['198.51.100.4', '203.0.113.7'];
    TRA_THEO = { 'vagabond.cham_cong.cai_dat_xem': CD6(), 'vagabond.cham_cong.cai_dat_luu': sau };
    var m = dungMoi(['Accounts Manager']);
    m.g.go(m.g.scrCdCc); await tick();
    bam(q(m, '[data-cdcnhom="diem"]')); await tick();
    dung('dòng nhóm có tên Wifi và tọa độ', chu(m.khung).indexOf('Mạng: Wifi Mẫu') >= 0 && chu(m.khung).indexOf('10.776900, 106.700900') >= 0);
    bam(q(m, '[data-cdcmot="0"]')); await tick();
    var c = chu(m.khung);
    dung('thấy địa chỉ mạng', c.indexOf('198.51.100.4') >= 0);
    dung('ô Tên Wifi', q(m, '[data-cdco="ten_wifi"]').value === 'Wifi Mẫu');
    dung('nút lấy nói mạng đang dùng', chu(q(m, '[data-cdcip]')).indexOf('203.0.113.7') >= 0);
    var a = m.khung.querySelectorAll('a')[0];
    dung('nút Google Maps đúng tọa độ', a && a.getAttribute('href').indexOf('10.776900%2C%20106.700900') > 0 && chu(a).indexOf('Google Maps') >= 0);
    dung('bản đồ nhỏ', m.khung.querySelectorAll('iframe').length === 1);
    go(m, q(m, '[data-cdco="toa_do"]'), '10.8, 106.65');
    bam(q(m, '[data-cdcip]')); await tick(); await tick(); await tick();
    var g = goiCua(m, 'vagabond.cham_cong.cai_dat_luu'), d = JSON.parse(g[0].ts.du_lieu);
    bang('gửi tọa độ dán, giữ ip, lấy ip cho d1', [d.diem[0].vi_do, d.diem[0].kinh_do, d.diem[0].ip, g[0].ts.lay_ip_cho], [10.8, 106.65, ['198.51.100.4'], 'd1']);
    bang('ở lại màn điểm làm', [m.g.S.stack.length, m.g._t], [3, 'Điểm Mẫu']);
    dung('hiện địa chỉ vừa lấy', chu(m.khung).indexOf('203.0.113.7') >= 0 && chu(m.khung).indexOf('Máy này đang dùng') >= 0);
    m.g._dongY = true;
    bam(q(m, '[data-cdcipbo="0"]')); await tick(); await tick();
    bang('bỏ một địa chỉ', m.g.cdcS.sua._mot.ip, ['203.0.113.7']);
    go(m, q(m, '[data-cdco="toa_do"]'), 'abc');
    bam(m.chan.querySelectorAll('[data-cdcxong]')[0]); await tick();
    bang('tọa độ sai thì chặn, không lưu', goiCua(m, 'vagabond.cham_cong.cai_dat_luu').length, 1);
    bang('đọc tọa độ', [m.g.cdcDocToaDo('10.77,106.7'), m.g.cdcDocToaDo('10.77 106.7'), m.g.cdcDocToaDo('95, 10'), m.g.cdcDocToaDo('')],
      [{ vi_do: 10.77, kinh_do: 106.7 }, { vi_do: 10.77, kinh_do: 106.7 }, null, null]);
  });

  await ca('v712 Codex #649: mở nhóm Bộ phận từ ô Cài đặt nhân sự gom (không qua màn Cài đặt chấm công) vẫn nạp danh sách bộ phận và người; dòng có đúng số người; chạm bộ phận mở được màn sửa', async function () {
    var BP = { bo_phan: [{ ma: 'BP1 - TV', ten: 'Phục vụ', dung: 1, so_nguoi: 1 }, { ma: 'BP2 - TV', ten: 'Pha chế', dung: 1, so_nguoi: 0 }],
      nguoi: [{ k: 'E:EMP-1', ten: 'Nhân Viên A', bo_phan: 'BP1 - TV', ten_bo_phan: 'Phục vụ', loai: 'nv' }] };
    TRA_THEO = { 'vagabond.cham_cong.cai_dat_xem': CD6(), 'vagabond.cham_cong.ds_nguoi': [{ ma: 'ql@example.com', ten: 'Quản Lý Mẫu' }], 'vagabond.bo_phan_ns.ds': BP };
    var m = dungMoi(['Accounts Manager']);
    m.g.nsgMoCdc('bp'); await tick(); await tick(); await tick(); await tick();
    bang('đã nạp bộ phận và người chọn được', [goiCua(m, 'vagabond.bo_phan_ns.ds').length, goiCua(m, 'vagabond.cham_cong.ds_nguoi').length], [1, 1]);
    dung('có nút Thêm bộ phận, dòng có số người', !!q(m, '[data-cdcbpthem]') && chu(m.khung).indexOf('1 người') >= 0);
    bam(q(m, '[data-cdcbp="BP1 - TV"]')); await tick();
    dung('chạm bộ phận mở màn sửa, thấy người thuộc bộ phận', m.g._t === 'Phục vụ' && chu(m.khung).indexOf('Nhân Viên A') >= 0);
    m.g.nsgMoCdc('ca'); await tick(); await tick();
    bang('nhóm khác không gọi thêm danh sách bộ phận', goiCua(m, 'vagabond.bo_phan_ns.ds').length, 1);
  });

  await ca('v706 Bộ phận: nút Thêm bộ phận; sửa tên, người phụ trách, thêm và bỏ người; Lưu gọi bo_phan_ns.luu với đủ người rồi lưu người phụ trách theo mã mới', async function () {
    var BP = { bo_phan: [{ ma: 'BP1 - TV', ten: 'Phục vụ', dung: 1, so_nguoi: 1 }, { ma: 'BP2 - TV', ten: 'Pha chế', dung: 1, so_nguoi: 0 }],
      nguoi: [{ k: 'E:EMP-1', ten: 'Nhân Viên A', bo_phan: 'BP1 - TV', ten_bo_phan: 'Phục vụ', loai: 'nv' },
        { k: 'U:b@example.com', ten: 'Nhân Viên B', bo_phan: '', ten_bo_phan: '', loai: 'tk' }] };
    TRA_THEO = { 'vagabond.cham_cong.cai_dat_xem': CD6(), 'vagabond.cham_cong.cai_dat_luu': CD6(), 'vagabond.cham_cong.ds_nguoi': [{ ma: 'ql@example.com', ten: 'Quản Lý Mẫu' }],
      'vagabond.bo_phan_ns.ds': BP, 'vagabond.bo_phan_ns.luu': Object.assign({}, BP, { ma: 'Phục vụ quầy - TV', them: 1, bo: 1 }) };
    var m = dungMoi(['Accounts Manager']);
    m.g.go(m.g.scrCdCc); await tick();
    bam(q(m, '[data-cdcnhom="bp"]')); await tick(); await tick();
    dung('có nút Thêm bộ phận', !!q(m, '[data-cdcbpthem]'));
    dung('dòng có số người', chu(m.khung).indexOf('1 người') >= 0);
    bam(q(m, '[data-cdcbp="BP1 - TV"]')); await tick();
    bang('bộ phận là nấc mới', [m.g.S.stack.length, m.g._t], [3, 'Phục vụ']);
    dung('thấy người thuộc bộ phận', chu(m.khung).indexOf('Nhân Viên A') >= 0);
    go(m, q(m, '[data-cdco="ten"]'), 'Phục vụ quầy');
    m.g._chonNhieu = ['U:b@example.com'];
    bam(q(m, '[data-cdcbpthemng]')); await tick(); await tick();
    dung('thêm người B', chu(m.khung).indexOf('Nhân Viên B') >= 0);
    bam(q(m, '[data-cdcbpbo="0"]')); await tick();
    bam(m.chan.querySelectorAll('[data-cdcbpluu]')[0]); await tick(); await tick(); await tick(); await tick();
    var g = goiCua(m, 'vagabond.bo_phan_ns.luu');
    bang('gửi tên mới và đúng người', [g.length, g[0].ts.ma, g[0].ts.ten, JSON.parse(g[0].ts.nguoi)], [1, 'BP1 - TV', 'Phục vụ quầy', ['U:b@example.com']]);
    var l = goiCua(m, 'vagabond.cham_cong.cai_dat_luu'), d = JSON.parse(l[0].ts.du_lieu);
    bang('phụ trách theo mã mới, bỏ mã cũ', [Object.keys(d.bo_phan), d.bo_phan['Phục vụ quầy - TV'].phu_trach], [['Phục vụ quầy - TV'], ['ql@example.com']]);
    bang('lưu xong lùi về nhóm', m.g.S.stack.length, 2);
    bam(q(m, '[data-cdcbpthem]')); await tick();
    bang('thêm bộ phận mở màn trống', [m.g._t, q(m, '[data-cdco="ten"]').value], ['Thêm bộ phận', '']);
    bam(m.chan.querySelectorAll('[data-cdcbpluu]')[0]); await tick();
    bang('chưa có tên thì không gọi', goiCua(m, 'vagabond.bo_phan_ns.luu').length, 1);
  });

  await ca('v706 Chấm công khi tài khoản chưa nối hồ sơ: vẫn có nút Vào ca (mờ) và câu nói cách gỡ; bấm không gọi chấm', async function () {
    TRA_THEO = { 'vagabond.cham_cong.cua_toi': { co_ho_so: 0 } };
    var m = dungMoi(['Accounts Manager']);
    await m.g.scrCc(); await tick();
    var n = q(m, '[data-ccchuahs]');
    dung('có nút Vào ca', n && chu(n).indexOf('Vào ca') >= 0 && n.getAttribute('aria-disabled') === 'true');
    dung('có câu gỡ', chu(m.khung).indexOf('Phòng Nhân sự') >= 0);
    bam(n); await tick();
    bang('không chấm', goiCua(m, 'vagabond.cham_cong.cham').length, 0);
  });

  await ca('v942 Chấm công khi hồ sơ chưa xong: nói đang đăng nhập ai, kẹt ở bước nào, bấm là mở đúng màn', async function () {
    for (var x of [['Chưa gửi', 'Điền hồ sơ'], ['Trả lại', 'Sửa hồ sơ'], ['Chờ duyệt', 'Xem hồ sơ']]) {
      TRA_THEO = { 'vagabond.cham_cong.cua_toi': { co_ho_so: 0, bay_gio: '2026-12-22 08:10', ten_tk: 'Trần <b>Thử', tk: 'thu@example.com', hs_tt: x[0] } };
      var m = dungMoi(['Sales User']), mo = [];
      m.g.scrHsns = function () { mo.push('hs'); }; m.g.scrAccount = function () { mo.push('tk'); };
      await m.g.scrCc(); await tick();
      dung('tên và tài khoản ' + x[0], chu(q(m, '[data-ccai]')).indexOf('thu@example.com') >= 0 && chu(m.khung).indexOf('Đang đăng nhập') >= 0);
      bang('chào đủ họ tên ' + x[0], chu(q(m, '[data-ccchao]')).replace(/&lt;/g, '<').replace(/&gt;/g, '>').trim(), 'Chào buổi sáng, Trần <b>Thử');
      dung('không bảo đi hỏi ' + x[0], chu(m.khung).indexOf('Phòng Nhân sự') < 0);
      bang('nút ' + x[0], chu(q(m, '[data-ccdienhs]')).trim(), x[1]);
      bam(q(m, '[data-ccdienhs]')); await tick();
      m.g.S.stack = []; bam(q(m, '[data-ccdoitk]')); await tick();
      bang('mở đúng màn ' + x[0], mo, ['hs', 'tk']);
      bang('không chấm ' + x[0], goiCua(m, 'vagabond.cham_cong.cham').length, 0);
    }
    TRA_THEO = { 'vagabond.cham_cong.cua_toi': { co_ho_so: 0, ten_tk: 'Trần Thử', tk: 'thu@example.com', hs_tt: '' } };
    m = dungMoi([]);
    await m.g.scrCc(); await tick();
    dung('không có hồ sơ: không có nút điền', !q(m, '[data-ccdienhs]') && !!q(m, '[data-ccdoitk]'));
    dung('không có hồ sơ: giữ câu gỡ', chu(m.khung).indexOf('chưa nối với hồ sơ nhân viên') >= 0);
  });

  await ca('v706 Đăng ký ca: chọn hai ca, ngày qua hạn khoá, gửi đúng ngày và ca; bỏ một ca rồi gửi lại', async function () {
    var DK = { co_ho_so: 1, bat: 1, tuan: '2026-12-07', hom_nay: '2026-12-01', truoc_ngay: 1, ten_bo_phan: 'Phục vụ',
      lua_chon: [{ k: 'fs|d1', ca: 'fs', diem: 'd1', ten: 'Full Sáng', gio: '06:00 - 14:30', ten_diem: 'Điểm Mẫu' }, { k: 'ft|d1', ca: 'ft', diem: 'd1', ten: 'Full Tối', gio: '14:30 - 22:00', ten_diem: 'Điểm Mẫu' }],
      ngay: [0, 1, 2, 3, 4, 5, 6].map(function (i) { return { ngay: '2026-12-0' + (7 + i > 9 ? '' : '') + (7 + i), ten: 'Ngày ' + i, khoa: i === 0 ? 1 : 0, nghi: 0 }; }), da_dk: [], lich: [] };
    DK.ngay = DK.ngay.map(function (d, i) { return Object.assign(d, { ngay: ['2026-12-07', '2026-12-08', '2026-12-09', '2026-12-10', '2026-12-11', '2026-12-12', '2026-12-13'][i] }); });
    TRA_THEO = { 'vagabond.cham_cong.dang_ky_xem': DK, 'vagabond.cham_cong.dang_ky_gui': { so: 2, them: 2, xoa: 0 } };
    var m = dungMoi([]);
    await m.g.scrDkCa(); await tick();
    dung('ngày qua hạn có chip', chu(m.khung).indexOf('Qua hạn') >= 0);
    bam(q(m, '[data-dkchon="2026-12-07#fs|d1"]')); await tick();
    bang('ngày khoá không chọn được', Object.keys(m.g.dkS.chon).length, 0);
    bam(q(m, '[data-dkchon="2026-12-08#fs|d1"]')); await tick();
    bam(q(m, '[data-dkchon="2026-12-09#ft|d1"]')); await tick();
    dung('nút gửi có số ca', chu(m.chan).indexOf('Gửi đăng ký 2 ca') >= 0);
    bam(q(m, '[data-dkgui]')); await tick(); await tick();
    var g = goiCua(m, 'vagabond.cham_cong.dang_ky_gui');
    bang('gửi đúng', [g[0].ts.tuan, JSON.parse(g[0].ts.chon)], ['2026-12-07', [{ ngay: '2026-12-08', k: 'fs|d1' }, { ngay: '2026-12-09', k: 'ft|d1' }]]);
    TRA_THEO['vagabond.cham_cong.dang_ky_xem'] = Object.assign({}, DK, { da_dk: [{ ma: 'L9', ngay: '2026-12-08', k: 'fs|d1' }] });
    m = dungMoi([]);
    await m.g.scrDkCa(); await tick();
    dung('đã đăng ký thì đánh dấu sẵn', q(m, '[data-dkchon="2026-12-08#fs|d1"]').getAttribute('aria-checked') === 'true');
    bam(q(m, '[data-dkchon="2026-12-08#fs|d1"]')); await tick();
    bam(q(m, '[data-dkgui]')); await tick(); await tick();
    bang('bỏ hết thì gửi danh sách rỗng', JSON.parse(goiCua(m, 'vagabond.cham_cong.dang_ky_gui')[0].ts.chon), []);
  });

  await ca('v706 Xếp lịch: ca nhân viên đăng ký hiện riêng, không tính vào đủ người; Nhận và Nhận hết gọi đúng hàm', async function () {
    TRA_THEO = { 'vagabond.cham_cong.xep_lich_xem': { tuan: '2026-12-07', diem: 'd1', bo_phan: 'BP1', ds_diem: [{ ma: 'd1', ten: 'Điểm Mẫu' }], ds_bo_phan: [{ ma: 'BP1', ten: 'Phục vụ' }],
      ca: [{ ma: 'fs', ten: 'Full Sáng', vao: '06:00', ra: '14:30', so_nguoi: 1 }], nhan_vien: [{ nhan_vien: 'E1', ho_ten: 'Nhân Viên A' }], nghi: {}, hom_nay: '2026-12-01',
      dong: [{ ma: 'L1', ngay: '2026-12-07', ca: 'fs', nhan_vien: 'E1', ho_ten: 'Nhân Viên A', trang_thai: 'Đăng ký', gio_vao: '06:00', gio_ra: '14:30', da_cham: 0 }] },
      'vagabond.cham_cong.xep_nhan_het': { da: 1, bo: 0 } };
    var m = dungMoi(['Accounts Manager']);
    m.g.xepS = { tuan: '2026-12-07', ngay: '2026-12-07', diem: 'd1', bo_phan: 'BP1' };
    await m.g.scrXepLich(); await tick();
    var c = chu(m.khung);
    dung('có mục đăng ký', c.indexOf('ĐĂNG KÝ, CHƯA NHẬN') >= 0 && c.indexOf('1 ca nhân viên tự đăng ký') >= 0);
    dung('chưa đủ người', c.indexOf('Thiếu 1') >= 0);
    bam(q(m, '[data-xlnhan="L1"]')); await tick(); await tick();
    bang('nhận một', goiCua(m, 'vagabond.cham_cong.xep_nhan').map(function (x) { return x.ts.ma; }), ['L1']);
    bam(q(m, '[data-xlnhanhet]')); await tick(); await tick();
    bang('nhận hết đúng tuần', goiCua(m, 'vagabond.cham_cong.xep_nhan_het').map(function (x) { return x.ts.tuan; }), ['2026-12-07']);
  });

  await ca('v1363 Đăng ký nhiều ca trùng giờ: nhân viên chọn cả hai ca rồi gửi; đăng ký đã hết chờ thì khoá, không gửi kèm; Xếp lịch nhắc chọn một, Nhận hết nói còn bao nhiêu ca chờ chọn', async function () {
    var DK = { co_ho_so: 1, bat: 1, tuan: '2026-12-07', hom_nay: '2026-12-01', truoc_ngay: 1, ten_bo_phan: 'Phục vụ', lich: [],
      lua_chon: [{ k: 'fs|d1', ca: 'fs', diem: 'd1', ten: 'Ca Sáng', gio: '07:00 - 15:30', ten_diem: '' }, { k: 'ft|d1', ca: 'ft', diem: 'd1', ten: 'Ca Chiều', gio: '14:00 - 22:30', ten_diem: '' }],
      ngay: [{ ngay: '2026-12-08', ten: 'Thứ Ba' }, { ngay: '2026-12-09', ten: 'Thứ Tư' }], da_dk: [{ ma: 'L8', ngay: '2026-12-09', k: 'ft|d1', het_cho: 1 }] };
    TRA_THEO = { 'vagabond.cham_cong.dang_ky_xem': DK, 'vagabond.cham_cong.dang_ky_gui': { so: 2, them: 2, xoa: 0 } };
    var m = dungMoi([]);
    await m.g.scrDkCa(); await tick();
    dung('nói rõ chọn được ca trùng giờ', chu(m.khung).indexOf('kể cả ca trùng giờ') >= 0);
    bang('ca hết chờ: không đánh dấu, khoá', [q(m, '[data-dkchon="2026-12-09#ft|d1"]').getAttribute('aria-checked'), q(m, '[data-dkchon="2026-12-09#ft|d1"]').getAttribute('disabled') != null], ['false', true]);
    dung('nói vì sao', chu(q(m, '[data-dkchon="2026-12-09#ft|d1"]')).indexOf('Đã xếp ca khác cùng giờ') >= 0);
    bam(q(m, '[data-dkchon="2026-12-08#fs|d1"]')); await tick();
    bam(q(m, '[data-dkchon="2026-12-08#ft|d1"]')); await tick();
    bam(q(m, '[data-dkgui]')); await tick(); await tick();
    bang('gửi cả hai ca', JSON.parse(goiCua(m, 'vagabond.cham_cong.dang_ky_gui')[0].ts.chon), [{ ngay: '2026-12-08', k: 'fs|d1' }, { ngay: '2026-12-08', k: 'ft|d1' }]);
    var r = function (ma, c, trung) { return { ma: ma, ngay: '2026-12-08', ca: c, nhan_vien: 'E1', ho_ten: 'Nhân Viên A', trang_thai: 'Đăng ký', gio_vao: '07:00', gio_ra: '15:30', da_cham: 0, trung_dk: trung }; };
    TRA_THEO = { 'vagabond.cham_cong.xep_lich_xem': { tuan: '2026-12-07', diem: 'd1', bo_phan: 'BP1', ds_diem: [{ ma: 'd1', ten: 'Điểm Mẫu' }], ds_bo_phan: [{ ma: 'BP1', ten: 'Phục vụ' }],
      ca: [{ ma: 'fs', ten: 'Ca Sáng', vao: '07:00', ra: '15:30', so_nguoi: 1 }, { ma: 'ft', ten: 'Ca Chiều', vao: '14:00', ra: '22:30', so_nguoi: 1 }], nhan_vien: [{ nhan_vien: 'E1', ho_ten: 'Nhân Viên A' }], nghi: {}, hom_nay: '2026-12-01',
      dong: [r('L1', 'fs', ['Ca Chiều 14:00 - 22:30']), r('L2', 'ft', ['Ca Sáng 07:00 - 15:30'])] }, 'vagabond.cham_cong.xep_nhan_het': { da: 0, bo: 0, chon: 2 } };
    m = dungMoi(['Accounts Manager']);
    m.g.xepS = { tuan: '2026-12-07', ngay: '2026-12-08', diem: 'd1', bo_phan: 'BP1' };
    await m.g.scrXepLich(); await tick();
    bang('hai dòng đều nhắc chọn một', m.khung.querySelectorAll('[data-xltrung]').map(chu), ['Cũng đăng ký Ca Chiều 14:00 - 22:30. Chọn một ca.', 'Cũng đăng ký Ca Sáng 07:00 - 15:30. Chọn một ca.']);
    var bon = ['Ca A 08:00 - 12:00', 'Ca B 09:00 - 13:00', 'Ca C 10:00 - 14:00', 'Ca D 11:00 - 15:00'], gon = m.g.xlTrung(bon);
    dung('Codex #1436: nhiều ca thì một dòng đếm số, danh sách nằm trong phần bấm mới mở', gon.indexOf('<details') === 0 && gon.indexOf(' open') < 0 && gon.split('</summary>')[0].indexOf('Cũng đăng ký 4 ca khác cùng giờ. Chọn một ca · Xem') > 0 && gon.split('</summary>')[0].indexOf('Ca A') < 0 && gon.split('</summary>')[1].indexOf('Ca D') > 0);
    bang('hộp của bảng cả tuần cũng gọn', m.g.xlTrungGon(bon), '4 ca khác cùng giờ');
    var nhac = []; m.g.toast = function (t) { nhac.push(t); };
    bam(q(m, '[data-xlnhanhet]')); await tick(); await tick();
    dung('Nhận hết nói còn mấy đăng ký chờ chọn', nhac.join(' ').indexOf('Còn 2 đăng ký trùng giờ') >= 0);
  });

  await ca('v706 Quyền nhân sự: gán người, bật Duyệt và Xếp lịch, chọn bộ phận, Lưu gửi đúng khối quyen; Bỏ hết quyền xoá người đó', async function () {
    var Q = CD6();
    TRA_THEO = { 'vagabond.cham_cong.cai_dat_xem': Q, 'vagabond.cham_cong.cai_dat_luu': Q, 'vagabond.cham_cong.ds_nguoi': [{ ma: 'a@example.com', ten: 'Người A' }] };
    var m = dungMoi(['Accounts Manager']);
    m.g.go(m.g.scrQuyenNs); await tick(); await tick();
    dung('nói ai luôn có quyền', chu(m.khung).indexOf('Kế toán, giám đốc, Phòng Nhân sự') >= 0);
    bam(q(m, '[data-qnsthem]')); await tick();
    bam(luaChon(sheet(m), 'Người A')); await tick();
    bang('màn một người là nấc mới', [m.g.S.stack.length, m.g._t], [2, 'Người A']);
    bam(q(m, '[data-qnsb="duyet"]')); await tick();
    bam(q(m, '[data-qnsb="xep_lich"]')); await tick();
    m.g._chonNhieu = ['BP2 - TV'];
    bam(q(m, '[data-qnspv="bp"]')); await tick(); await tick();
    bam(m.chan.querySelectorAll('[data-qnsluu]')[0]); await tick(); await tick();
    var g = goiCua(m, 'vagabond.cham_cong.cai_dat_luu'), d = JSON.parse(g[0].ts.du_lieu);
    bang('khối quyen', d.quyen, { 'a@example.com': { bo_phan: ['BP2 - TV'], duyet: 1, xep_lich: 1 } });
    bang('lưu xong lùi về danh sách', m.g.S.stack.length, 1);
    Q.cd.quyen = { 'a@example.com': { duyet: 1, xep_lich: 0, bang_cong: 0, nhan_vien: 0, bo_phan: [] } };
    m = dungMoi(['Accounts Manager']);
    m.g.go(m.g.scrQuyenNs); await tick(); await tick();
    dung('dòng tóm tắt', chu(m.khung).indexOf('Duyệt yêu cầu · Toàn tiệm') >= 0);
    bam(q(m, '[data-qnsmo="a@example.com"]')); await tick();
    bam(m.chan.querySelectorAll('[data-qnsbo]')[0]); await tick(); await tick();
    bang('bỏ hết quyền', JSON.parse(goiCua(m, 'vagabond.cham_cong.cai_dat_luu')[0].ts.du_lieu).quyen, {});
  });

  await ca('Codex #640: đăng ký đã có trên ngày qua hạn hay đã duyệt nghỉ đang khoá, Gửi chỉ gửi ca còn sửa được (không gửi kèm ca khoá)', async function () {
    var ng = ['2026-12-07', '2026-12-08', '2026-12-09', '2026-12-10', '2026-12-11', '2026-12-12', '2026-12-13'];
    var DK = { co_ho_so: 1, bat: 1, tuan: '2026-12-07', hom_nay: '2026-12-05', truoc_ngay: 1, ten_bo_phan: 'Phục vụ',
      lua_chon: [{ k: 'fs|d1', ca: 'fs', diem: 'd1', ten: 'Full Sáng', gio: '06:00 - 14:30', ten_diem: 'Điểm Mẫu' }],
      ngay: ng.map(function (d, i) { return { ngay: d, ten: 'Ngày ' + i, khoa: i === 0 ? 1 : 0, nghi: i === 2 ? 1 : 0 }; }),
      da_dk: [{ ma: 'L1', ngay: '2026-12-07', k: 'fs|d1' }, { ma: 'L2', ngay: '2026-12-09', k: 'fs|d1' }, { ma: 'L3', ngay: '2026-12-10', k: 'fs|d1' }], lich: [] };
    TRA_THEO = { 'vagabond.cham_cong.dang_ky_xem': DK, 'vagabond.cham_cong.dang_ky_gui': { so: 2, them: 1, xoa: 0 } };
    var m = dungMoi([]);
    await m.g.scrDkCa(); await tick();
    dung('ca qua hạn đang khoá', q(m, '[data-dkchon="2026-12-07#fs|d1"]').getAttribute('disabled') != null);
    bam(q(m, '[data-dkchon="2026-12-11#fs|d1"]')); await tick();
    bam(q(m, '[data-dkgui]')); await tick(); await tick();
    bang('chỉ gửi ca còn sửa được', JSON.parse(goiCua(m, 'vagabond.cham_cong.dang_ky_gui')[0].ts.chon),
      [{ ngay: '2026-12-10', k: 'fs|d1' }, { ngay: '2026-12-11', k: 'fs|d1' }]);
  });

  await ca('Codex #640: đổi tên bộ phận rồi đọc lại Cài đặt chấm công TRƯỚC khi lưu người phụ trách (dùng số phiên bản mới, mã mới máy chủ đã chuyển)', async function () {
    var BP = { bo_phan: [{ ma: 'BP1 - TV', ten: 'Phục vụ', dung: 1, so_nguoi: 0 }], nguoi: [] };
    var cu = CD6(), moi = CD6();
    cu.ban = 4; moi.ban = 5;
    moi.cd.bo_phan = { 'Phục vụ quầy - TV': { phu_trach: ['ql@example.com'], toi_da: 1 } };
    var lan = 0;
    TRA_THEO = { 'vagabond.cham_cong.cai_dat_xem': function () { lan++; return lan === 1 ? cu : moi; }, 'vagabond.cham_cong.cai_dat_luu': moi,
      'vagabond.cham_cong.ds_nguoi': [{ ma: 'ql@example.com', ten: 'Quản Lý Mẫu' }],
      'vagabond.bo_phan_ns.ds': BP, 'vagabond.bo_phan_ns.luu': Object.assign({}, BP, { ma: 'Phục vụ quầy - TV', them: 0, bo: 0 }) };
    var m = dungMoi(['Accounts Manager']);
    m.g.go(m.g.scrCdCc); await tick();
    bam(q(m, '[data-cdcnhom="bp"]')); await tick(); await tick();
    bam(q(m, '[data-cdcbp="BP1 - TV"]')); await tick();
    go(m, q(m, '[data-cdco="ten"]'), 'Phục vụ quầy');
    bam(m.chan.querySelectorAll('[data-cdcbpluu]')[0]); await tick(); await tick(); await tick(); await tick();
    var thu = m.goi.map(function (x) { return x.duong; }).filter(function (d) { return /bo_phan_ns.luu|cai_dat_xem|cai_dat_luu/.test(d); });
    var i = thu.indexOf('vagabond.bo_phan_ns.luu');
    bang('sau luu là đọc lại rồi mới lưu', thu.slice(i, i + 3), ['vagabond.bo_phan_ns.luu', 'vagabond.cham_cong.cai_dat_xem', 'vagabond.cham_cong.cai_dat_luu']);
    var l = goiCua(m, 'vagabond.cham_cong.cai_dat_luu')[0];
    bang('lưu với số phiên bản mới, chỉ mã mới', [l.ts.ban, Object.keys(JSON.parse(l.ts.du_lieu).bo_phan)], [5, ['Phục vụ quầy - TV']]);
  });

  await ca('Codex #640 (mục 2b.5): Quyền nhân sự có ô tìm nhanh, gõ không dấu theo tên hay bộ phận là lọc tại chỗ; không ai khớp thì nói cách bỏ lọc', async function () {
    var Q = CD6();
    Q.cd.quyen = { 'a@example.com': { duyet: 1, xep_lich: 0, bang_cong: 0, nhan_vien: 0, bo_phan: [] },
      'b@example.com': { duyet: 0, xep_lich: 1, bang_cong: 0, nhan_vien: 0, bo_phan: ['BP2 - TV'] } };
    TRA_THEO = { 'vagabond.cham_cong.cai_dat_xem': Q, 'vagabond.cham_cong.ds_nguoi': [{ ma: 'a@example.com', ten: 'Nguyễn Hoà' }, { ma: 'b@example.com', ten: 'Trần Bình' }] };
    var m = dungMoi(['Accounts Manager']);
    m.g.go(m.g.scrQuyenNs); await tick(); await tick();
    var o = q(m, '[data-qnstim]');
    dung('có ô tìm', !!o);
    function hien() { return m.khung.querySelectorAll('[data-qnsmo]').filter(function (n) { return n.style.display !== 'none'; }).map(function (n) { return n.getAttribute('data-qnsmo'); }); }
    bang('chưa gõ thấy hết', hien(), ['a@example.com', 'b@example.com']);
    go(m, o, 'hoa');
    bang('gõ không dấu theo tên', hien(), ['a@example.com']);
    go(m, o, 'xep lich');
    bang('gõ theo nút', hien(), ['b@example.com']);
    go(m, o, 'zzz');
    bang('không ai khớp', [hien(), q(m, '[data-qnsrong]').style.display], [[], 'block']);
    bang('không dựng lại màn (giữ ô đang gõ)', q(m, '[data-qnstim]') === o, true);
  });

  await ca('Codex #640 vòng 3: người được gán nút Nhân viên ở Quyền nhân sự (không có vai cũ) mở được màn Nhân viên; không được gán thì vẫn chặn', async function () {
    TRA_THEO = { 'vagabond.thu_viec.nhan_vien': { dong: [], hom_nay: '2026-12-02' } };
    var m = dungMoi([]);
    m.g.S.chamCong = { ql_nv: 1 };
    await m.g.scrNv(); await tick();
    bang('được gán thì gọi danh sách', goiCua(m, 'vagabond.thu_viec.nhan_vien').length, 1);
    m = dungMoi([]);
    m.g.S.chamCong = { ql_nv: 0 };
    await m.g.scrNv(); await tick();
    bang('không được gán thì không gọi', goiCua(m, 'vagabond.thu_viec.nhan_vien').length, 0);
    dung('câu chặn nói ai được mở', chu(m.khung).indexOf('Quyền nhân sự') >= 0);
  });

  /* v720 (Quầy báo 04/12/2026): bấm Vào ca chỉ báo "Đang lấy vị trí..." rồi đứng yên. iPhone chỉ mở máy ảnh
     ngay trong lượt bấm; bản cũ chờ vị trí trước nên lệnh mở máy ảnh bị bỏ qua. Bản giả ghi lại máy ảnh có được
     mở trong lúc sự kiện bấm còn đang chạy không, và cho định vị treo để thử trần chờ. */
  function dungMayAnh(m, kq) {
    var nhat = [], oNhap = [];
    m.g._dangBam = false;
    var taoGoc = m.tai.createElement;
    m.tai.createElement = function (t) {
      if (t === 'canvas') return { getContext: function () { return { drawImage: function () {} }; }, toDataURL: function () { return 'data:image/jpeg;base64,QUFB'; } };
      var el = taoGoc(t);
      if (t === 'input') { oNhap.push(el); el.click = function () { nhat.push(m.g._dangBam ? 'may_anh_trong_bam' : 'may_anh_sau_bam'); }; }
      return el;
    };
    m.g.navigator.geolocation = { getCurrentPosition: function () { nhat.push('vi_tri'); } };
    m.g.CC_TRAN_VI_TRI_MS = 30;
    m.g.FileReader = function () { var f = this; f.readAsDataURL = function () { f.result = 'data:image/png;base64,QQ=='; setTimeout(function () { f.onload(); }, 0); }; };
    m.g.Image = function () { var im = this; Object.defineProperty(im, 'src', { set: function () { im.width = 1280; im.height = 960; setTimeout(function () { im.onload(); }, 0); } }); };
    return { nhat: nhat, oNhap: oNhap, bamCham: function () { m.g._dangBam = true; bam(m.khung.querySelectorAll('[data-cccham]')[0]); m.g._dangBam = false; } };
  }
  var KQ_ANH = { co_ho_so: 1, dong_y: { anh: 1, vi_tri: 1, thiet_bi: 1 }, nut: { viec: 'vao', chu: 'Vào ca' }, bay_gio: '2026-12-04 15:09',
    ca: { ma: 'L9', ten_ca: 'Ca Mẫu', gio: '15:10 - 22:30', ten_ngay: 'Hôm nay 04/12', diem: 'Điểm Mẫu' }, chup_anh: 1, kiem: 'wifi_dinh_vi',
    dk: [{ k: 'wifi', ok: 1, chu: 'Wifi công ty' }, { k: 'vi_tri', ok: null, chu: 'Đúng vị trí', cach: '' }, { k: 'thiet_bi', ok: 1, chu: 'Thiết bị đúng' }], gan_day: [] };

  await ca('v720 chấm công có ảnh và vị trí: máy ảnh mở NGAY trong lượt bấm, trước khi hỏi vị trí; định vị treo thì hết trần vẫn gửi lượt chấm kèm ảnh', async function () {
    TRA_THEO = { 'vagabond.cham_cong.cua_toi': KQ_ANH, 'vagabond.cham_cong.cham': { ok: 1, loai: 'Vào ca', luc: '15:10' } };
    var m = dungMoi([]);
    await m.g.scrCc(); await tick();
    var gia = dungMayAnh(m, KQ_ANH);
    gia.bamCham();
    bang('chỉ máy ảnh mở trong lượt bấm, chưa hỏi vị trí', gia.nhat, ['may_anh_trong_bam']);
    var o = gia.oNhap[0];
    o.files = [{ name: 'mat.jpg' }];
    o.onchange();
    for (var i = 0; i < 20 && !goiCua(m, 'vagabond.cham_cong.cham').length; i++) await tick();
    bang('hỏi vị trí sau khi có ảnh', gia.nhat, ['may_anh_trong_bam', 'vi_tri']);
    var g = goiCua(m, 'vagabond.cham_cong.cham');
    bang('một lượt chấm kèm ảnh đã nén, không vị trí vì định vị treo', [g.length, g[0].ts.anh, g[0].ts.vi_do], [1, 'data:image/jpeg;base64,QUFB', undefined]);
    dung('báo đã chấm', m.toast.some(function (t) { return t.indexOf('Vào ca lúc 15:10') === 0; }));
  });

  await ca('v720 huỷ máy ảnh: báo chưa chụp, không gọi máy chủ, bấm lại thì máy ảnh mở lại ngay (nút không đứng yên)', async function () {
    TRA_THEO = { 'vagabond.cham_cong.cua_toi': KQ_ANH, 'vagabond.cham_cong.cham': { ok: 1, loai: 'Vào ca', luc: '15:10' } };
    var m = dungMoi([]);
    await m.g.scrCc(); await tick();
    var gia = dungMayAnh(m, KQ_ANH);
    gia.bamCham();
    gia.oNhap[0].dispatchEvent(dg.suKien('cancel', {}, gia.oNhap[0]));
    await tick(); await tick();
    bang('không gọi chấm', goiCua(m, 'vagabond.cham_cong.cham').length, 0);
    dung('báo chưa chụp ảnh', m.toast.some(function (t) { return t.indexOf('Chưa chụp ảnh') === 0; }));
    gia.bamCham();
    bang('bấm lại mở máy ảnh lần hai, vẫn trong lượt bấm', gia.nhat, ['may_anh_trong_bam', 'may_anh_trong_bam']);
  });

  await ca('v720 không chụp ảnh nhưng có vị trí: định vị treo thì hết trần vẫn gửi lượt chấm, không đứng ở "Đang lấy vị trí..."', async function () {
    var kq = Object.assign({}, KQ_ANH, { chup_anh: 0 });
    TRA_THEO = { 'vagabond.cham_cong.cua_toi': kq, 'vagabond.cham_cong.cham': { ok: 1, loai: 'Vào ca', luc: '15:10' } };
    var m = dungMoi([]);
    await m.g.scrCc(); await tick();
    var gia = dungMayAnh(m, kq);
    gia.bamCham();
    for (var i = 0; i < 20 && !goiCua(m, 'vagabond.cham_cong.cham').length; i++) await tick();
    bang('hỏi vị trí rồi vẫn gửi', [gia.nhat, goiCua(m, 'vagabond.cham_cong.cham').length], [['vi_tri'], 1]);
  });

  /* v720: năm lỗi Codex rà trên live v718 (comment PR #658), mỗi ca dựng đúng thao tác Codex mô tả. */
  await ca('v720 HRQA01: không có loại nghỉ dùng được thì nút Gửi khoá, câu nói ai khai ở đâu; bấm cũng không gọi máy chủ. Có loại thì mở; loại đã chọn mà ngừng dùng thì bỏ chọn', async function () {
    TRA_THEO = { 'vagabond.yeu_cau_ns.gui': { ma: 'Y11' } };
    var m = dungMoi([]);
    m.g.llvKq = Object.assign(JSON.parse(JSON.stringify(LICH)), { phep: [] });
    m.g.ycTay = null;
    await m.g.scrYc('nghi', null); await tick();
    var nut = m.chan.querySelectorAll('[data-ycgui]')[0];
    bang('nút Gửi khoá', [nut.hasAttribute('disabled'), nut.getAttribute('aria-disabled')], [true, 'true']);
    var c = chu(m.khung);
    dung('nói Kế toán khai ở Cài đặt chấm công, mục Loại nghỉ, và Phòng Nhân sự kiểm Loại nhân viên', c.indexOf('Kế toán khai ở Cài đặt chấm công, mục Loại nghỉ') >= 0 && c.indexOf('Loại nhân viên') >= 0);
    m.g._ngay = ['2026-12-05']; bam(q(m, '[data-ycngay="tu_ngay"]')); await tick(); await tick();
    go(m, q(m, '#yc_ly_do'), 'Về quê');
    bam(m.chan.querySelectorAll('[data-ycgui]')[0]); await tick();
    bang('không gọi gửi', goiCua(m, 'vagabond.yeu_cau_ns.gui').length, 0);
    dung('bấm vẫn được báo lý do', m.toast.some(function (t) { return t.indexOf('Chưa có loại nghỉ nào dùng được') === 0; }));
    m = dungMoi([]);
    m.g.llvKq = JSON.parse(JSON.stringify(LICH)); m.g.ycTay = null;
    await m.g.scrYc('nghi', null); await tick();
    bang('có loại nghỉ thì nút mở', m.chan.querySelectorAll('[data-ycgui]')[0].hasAttribute('disabled'), false);
    bam(q(m, '[data-ycln="pn"]')); await tick();
    bang('đã chọn', m.g.ycTay.loai_nghi, 'pn');
    m.g.llvKq = Object.assign(JSON.parse(JSON.stringify(LICH)), { phep: [{ ma: 'kl', ten: 'Nghỉ không lương', ngay_nam: null, con_nam: null }] });
    m.g.ycVe(); await tick();
    bang('loại cũ ngừng dùng thì bỏ chọn', m.g.ycTay.loai_nghi, '');
  });

  await ca('v720 HRQA02: chân màn Xếp lịch nói đúng tình trạng tuần: trống, chỉ có đăng ký chưa nhận, còn nháp, đã gửi hết', async function () {
    var n = function (tt) { return { trang_thai: tt }; };
    var m = dungMoi([]);
    bang('tuần trống', m.g.xepChanMan([]), 'Tuần này chưa có ca nào trong lịch. Bấm Đề xuất lịch để soạn nháp, hoặc xếp ca từng ngày.');
    bang('chỉ có đăng ký', m.g.xepChanMan([n('Đăng ký'), n('Đăng ký'), n('Đã huỷ')]), 'Còn 2 đăng ký ca chưa nhận vào lịch. Bấm Nhận hoặc Nhận hết, rồi Gửi lịch cả tuần.');
    bang('còn nháp và đăng ký', m.g.xepChanMan([n('Nháp'), n('Đăng ký'), n('Đã gửi')]), '1 dòng đang là nháp, nhân viên chưa thấy. Bấm Gửi lịch cả tuần. Còn 1 đăng ký ca chưa nhận.');
    bang('đã gửi hết', m.g.xepChanMan([n('Đã gửi'), n('Chờ duyệt'), n('Đã huỷ')]), 'Lịch tuần này đã gửi hết: 2 ca, nhân viên đã thấy.');
    TRA_THEO = { 'vagabond.cham_cong.xep_lich_xem': Object.assign({}, XL, { dong: [] }) };
    m = dungMoi(['Accounts Manager']);
    m.g.xepS = { tuan: '', diem: '', bo_phan: '', ngay: '' };
    await m.g.scrXepLich(); await tick();
    var c = chu(m.khung);
    dung('màn tuần trống không nói đã gửi hết', c.indexOf('đã gửi hết') < 0 && c.indexOf('Tuần này chưa có ca nào trong lịch') >= 0);
  });

  await ca('v720 HRQA04: bấm Ra ca trong 60 giây sau Vào ca thì báo rõ lượt vào đã ghi, lượt ra chưa ghi, đợi bao lâu; bấm trùng Vào ca thì báo đã chấm; không còn câu cụt', async function () {
    var m = dungMoi([]);
    bang('ngược loại', m.g.ccBienNhan({ ok: 1, lap: 1, loai: 'Vào ca', luc: '15:10', cho_giay: 35 }, 'ra'), 'Vừa chấm Vào ca lúc 15:10. Chưa chấm Ra ca: đợi 35 giây rồi bấm lại.');
    bang('cùng loại', m.g.ccBienNhan({ ok: 1, lap: 1, loai: 'Vào ca', luc: '15:10', cho_xac_nhan: 1 }, 'vao'), 'Đã chấm Vào ca lúc 15:10 rồi, lượt bấm này không ghi thêm. Chờ quản lý xác nhận.');
    bang('ca phát sinh tính là vào', m.g.ccBienNhan({ ok: 1, lap: 1, loai: 'Vào ca', luc: '09:00' }, 'phat_sinh').indexOf('Đã chấm Vào ca'), 0);
    bang('máy chủ cũ thiếu giờ vẫn không ra câu cụt', m.g.ccBienNhan({ ok: 1, lap: 1, loai: 'Vào ca' }, 'ra'), 'Vừa chấm Vào ca. Chưa chấm Ra ca: đợi 60 giây rồi bấm lại.');
    bang('lượt thường', m.g.ccBienNhan({ ok: 1, loai: 'Ra ca', luc: '22:31', noi_tiep: 1 }, 'ra'), 'Ra ca lúc 22:31. Tự vào ca nối tiếp.');
    var kq = Object.assign({}, KQ_ANH, { chup_anh: 0, dong_y: { anh: 0, vi_tri: 0, thiet_bi: 1 }, nut: { viec: 'ra', chu: 'Ra ca' } });
    TRA_THEO = { 'vagabond.cham_cong.cua_toi': kq, 'vagabond.cham_cong.cham': { ok: 1, lap: 1, loai: 'Vào ca', luc: '15:10', cho_xac_nhan: 0, cho_giay: 40 } };
    m = dungMoi([]);
    await m.g.scrCc(); await tick();
    bam(m.khung.querySelectorAll('[data-cccham]')[0]);
    for (var i = 0; i < 10 && !m.toast.length; i++) await tick();
    bang('màn báo đúng câu', m.toast[m.toast.length - 1], 'Vừa chấm Vào ca lúc 15:10. Chưa chấm Ra ca: đợi 40 giây rồi bấm lại.');
  });

  await ca('v720 HRQA05: Yêu cầu của tôi đếm và lọc theo yêu cầu, không theo ca; bấm chip không nhảy về Ca của tôi; đổi nguồn về Tất cả; hàng Khoảng ngày chỉ hiện ở Ca', async function () {
    var L = JSON.parse(JSON.stringify(LICH));
    L.yeu_cau.cua_toi = [{ ma: 'Y1', ten_loai: 'Xin đi muộn', ten_ngay: 'Thứ Tư 02/12', tt: 'Chờ duyệt', mau: 'y', tom_tat: '30 phút' },
      { ma: 'Y3', ten_loai: 'Xin về sớm', ten_ngay: 'Thứ Tư 02/12', tt: 'Chờ duyệt', mau: 'y', tom_tat: '15 phút' },
      { ma: 'Y4', ten_loai: 'Xin nghỉ', ten_ngay: 'Thứ Hai 30/11', tt: 'Từ chối', mau: 'r', tom_tat: '1 ngày' }];
    TRA_THEO = { 'vagabond.cham_cong.lich_toi': L };
    var m = dungMoi([]);
    m.g.llvS = { khoang: 'tuan', tt: 'can', nguon: 'ca' };
    await m.g.scrLlv(); await tick();
    bam(q(m, '[data-llvng="yc"]')); await tick();
    var c = chu(m.khung);
    dung('chip theo yêu cầu có đếm', c.indexOf('Tất cả 3') >= 0 && c.indexOf('Đang chờ 2') >= 0 && c.indexOf('Từ chối, đã huỷ 1') >= 0);
    dung('đổi nguồn về Tất cả, đủ 3 dòng', m.g.llvS.tt === '' && c.indexOf('Xin nghỉ · Thứ Hai 30/11') >= 0);
    dung('không có bộ lọc Khoảng ngày', !q(m, '[data-lcgten="Khoảng ngày"]') && c.indexOf('Các yêu cầu gần đây nhất') >= 0);
    bam(q(m, '[data-llvtt="cho"]')); await tick();
    c = chu(m.khung);
    bang('vẫn ở Yêu cầu của tôi', m.g.llvS.nguon, 'yc');
    dung('chỉ hai yêu cầu chờ', c.indexOf('Xin đi muộn') >= 0 && c.indexOf('Xin về sớm') >= 0 && c.indexOf('Xin nghỉ · Thứ Hai') < 0);
    bam(q(m, '[data-llvtt="duyet"]')); await tick();
    dung('không khớp thì nói cách bỏ lọc', chu(m.khung).indexOf('Không có yêu cầu nào khớp bộ lọc. Bấm Tất cả để xem hết.') >= 0);
    bam(q(m, '[data-llvng="cho_toi"]')); await tick();
    c = chu(m.khung);
    dung('Chờ tôi đồng ý: đếm theo danh sách của nó', m.g.llvS.tt === '' && c.indexOf('Tất cả 1') >= 0 && c.indexOf('Đang chờ 1') >= 0 && c.indexOf('Đồng Nghiệp Mẫu') >= 0);
    bam(q(m, '[data-llvng="ca"]')); await tick();
    c = chu(m.khung);
    dung('về Ca: chip ca và bộ lọc Khoảng ngày', c.indexOf('Cần xử lý 1') >= 0 && !!q(m, '[data-lcgten="Khoảng ngày"]'));
  });

  /* v720 HRQA03: lịch chọn ngày dùng chung (pickDate, qua hoiNgay ở Xin nghỉ, Bổ sung công, Lịch, các màn kho...).
     Nạp nguyên hàm từ 07-hop-thoai.js vào DOM giả, đặt tiêu điểm và bấm phím như người dùng bàn phím. */
  function dungLich() {
    var tai = dg.taiLieuGia(), g = { document: tai, Date: Date, String: String, Math: Math, setInterval: setInterval, clearInterval: clearInterval };
    var hop = doc('07-hop-thoai.js');
    vm.runInNewContext([layHam(NEN, 'h'), layHam(NEN, 'today'), layHam(hop, 'pickDate')].join('\n'), g, { filename: 'lich.js' });
    var nhan = [];
    g.mo = function (cur) { nhan.length = 0; g.pickDate(cur, function (v) { nhan.push(v); }, 'Từ ngày'); return tai.body.querySelectorAll('.sh')[0]; };
    g.nhan = nhan;
    g.tieuDiem = function () { return tai.activeElement; };
    return g;
  }
  function phim(el, key) { var ev = dg.suKien('keydown', { key: key }, el); el.dispatchEvent(ev); return ev; }

  await ca('v720 HRQA03: mọi ô ngày, nút đổi tháng, ngày nhanh có vai nút, vào được bằng Tab, có tên đọc được; ngày đang chọn aria-pressed', async function () {
    var g = dungLich(), ov = g.mo('2035-12-05');
    var o = ov.querySelectorAll('[data-dd]');
    bang('đủ 31 ô tháng 12', o.length, 31);
    dung('mọi ô ngày là nút nhận Tab và Enter, Space', o.every(function (x) { return x.getAttribute('role') === 'button' && x.getAttribute('tabindex') === '0' && x.hasAttribute('data-phim'); }));
    var c5 = ov.querySelectorAll('[data-dd="2035-12-05"]')[0];
    bang('tên và trạng thái ngày chọn', [c5.getAttribute('aria-label'), c5.getAttribute('aria-pressed')], ['Thứ tư, 5 tháng 12 năm 2035', 'true']);
    bang('ngày khác không chọn', ov.querySelectorAll('[data-dd="2035-12-06"]')[0].getAttribute('aria-pressed'), 'false');
    var nut = ov.querySelectorAll('[data-p], [data-q]');
    bang('2 nút tháng và 3 ngày nhanh đều là nút', nut.filter(function (x) { return x.getAttribute('role') === 'button' && x.getAttribute('tabindex') === '0'; }).length, 5);
    bang('tên nút tháng', [ov.querySelectorAll('[data-p="-1"]')[0].getAttribute('aria-label'), ov.querySelectorAll('[data-p="1"]')[0].getAttribute('aria-label')], ['Tháng trước', 'Tháng sau']);
    bang('mở ra thì tiêu điểm ở ngày đang chọn', g.tieuDiem() === c5, true);
  });

  await ca('v720 HRQA03: mũi tên đi ngày và tuần, qua cuối tháng tự sang tháng sau; đổi tháng bằng bàn phím giữ tiêu điểm ở nút tháng; Enter trên ô ngày (bộ phím chung bấm hộ) trả đúng ngày', async function () {
    var g = dungLich(), ov = g.mo('2026-12-30');
    var cur = g.tieuDiem();
    phim(cur, 'ArrowRight'); bang('sang 31/12', g.tieuDiem().getAttribute('data-dd'), '2026-12-31');
    var ev = phim(g.tieuDiem(), 'ArrowRight');
    bang('qua tháng 1 năm sau, chặn cuộn trang', [g.tieuDiem().getAttribute('data-dd'), ev._daChan, ov.querySelectorAll('[data-dd]').length], ['2027-01-01', true, 31]);
    phim(g.tieuDiem(), 'ArrowUp'); bang('lên một tuần về tháng 12', g.tieuDiem().getAttribute('data-dd'), '2026-12-25');
    phim(g.tieuDiem(), 'ArrowDown'); bang('xuống một tuần', g.tieuDiem().getAttribute('data-dd'), '2027-01-01');
    var sau = ov.querySelectorAll('[data-p="1"]')[0];
    bam(sau);
    bang('đổi tháng xong tiêu điểm vẫn ở nút Tháng sau mới', [g.tieuDiem() && g.tieuDiem().getAttribute('data-p'), ov.querySelectorAll('[data-dd]').length], ['1', 28]);
    /* Bộ phím chung (hopPhim) bấm hộ phần tử có data-phim bằng click: dựng đúng việc đó. */
    bam(ov.querySelectorAll('[data-dd="2027-02-14"]')[0]);
    bang('chọn ngày', g.nhan, ['2027-02-14']);
    bang('đóng lịch', g.document.body.querySelectorAll('.sh').length, 0);
  });

  await ca('v720 giờ ca: ô giờ đọc lại thành câu; giờ 00:xx nhắc là nửa đêm, chọn CH nếu định ghi giờ trưa; ca qua nửa đêm nói hôm sau', async function () {
    var m = dungMoi([]);
    bang('ca thường', m.g.cdcGioCa('06:00', '14:30'), { chu: 'Ca từ 06:00 tới 14:30, dài 8 giờ 30 phút.', nhac: '' });
    bang('giờ ra 00:30 (chọn nhầm 12:30 SA)', m.g.cdcGioCa('15:10', '00:30'), { chu: 'Ca từ 15:10 tới 00:30 hôm sau, dài 9 giờ 20 phút.',
      nhac: 'Giờ 00:30 là nửa đêm. Định ghi 12:30 trưa thì chọn 12 giờ CH (chiều), không phải SA.' });
    bang('giờ vào 00:00', m.g.cdcGioCa('00:00', '08:00').nhac.indexOf('Giờ 00:00 là nửa đêm'), 0);
    bang('ca đêm thật', m.g.cdcGioCa('22:00', '06:00').nhac, 'Giờ ra trước giờ vào nên ca kéo qua nửa đêm. Không phải ca đêm thì kiểm lại SA, CH ở hai ô giờ.');
    bang('giờ trưa đúng thì không nhắc', m.g.cdcGioCa('12:00', '20:30').nhac, '');
    bang('trống hoặc trùng thì im', [m.g.cdcGioCa('', '08:00').chu, m.g.cdcGioCa('08:00', '08:00').chu], ['', '']);
  });

  /* ---------------- v876 (Test chấm công 16/12/2026): mạng đổi, ghim lệch, đơn của chính mình ---------------- */
  await ca('v876 Cài đặt chấm công: thẻ MÁY THẤY CẦN SỬA ở Điểm làm, không lộ địa chỉ mạng; Thêm mạng này gọi đúng gợi ý và phiên bản, xong thì thẻ biến mất', async function () {
    var co = CD6();
    co.tinh_trang = { diem: ['Cần xem 2 gợi ý', 'y'] };
    co.goi_y_diem = [{ ma: 'd1', ten: 'Điểm Mẫu', loai: 'mang_moi', ip: '192.0.2.44', so_luot: 9, so_nguoi: 4 },
      { ma: 'd1', ten: 'Điểm Mẫu', loai: 'ghim_lech', vi_do: 10.7801, kinh_do: 106.7012, cach_m: 360, so_luot: 6, so_nguoi: 3 }];
    var sau = CD6(); sau.ban = 6; sau.goi_y_diem = [];
    TRA_THEO = { 'vagabond.cham_cong.cai_dat_xem': co, 'vagabond.cham_cong.ap_goi_y_diem': sau };
    var m = dungMoi(['Accounts Manager']);
    m.g.go(m.g.scrCdCc); await tick();
    dung('chip vàng ở tổng quan', chu(m.khung).indexOf('Cần xem 2 gợi ý') >= 0);
    bam(q(m, '[data-cdcnhom="diem"]')); await tick();
    var c = chu(m.khung);
    dung('thẻ gợi ý', c.indexOf('MÁY THẤY CẦN SỬA') >= 0 && c.indexOf('Điểm Mẫu: mạng Wifi có vẻ đã đổi') >= 0 && c.indexOf('ghim vị trí lệch khoảng 360 m') >= 0);
    dung('có số lượt và người', c.indexOf('9 lượt của 4 người') >= 0);
    dung('không lộ địa chỉ mạng, toạ độ gợi ý', c.indexOf('192.0.2.44') < 0 && c.indexOf('10.7801') < 0);
    dung('hai nút sửa', chu(q(m, '[data-cdcgy="0"]')) === 'Thêm mạng này' && chu(q(m, '[data-cdcgy="1"]')) === 'Dời ghim về chỗ này');
    bam(q(m, '[data-cdcgy="0"]')); await tick(); await tick(); await tick();
    var g = goiCua(m, 'vagabond.cham_cong.ap_goi_y_diem');
    bang('gọi đúng gợi ý', [g.length, g[0].ts.ma, g[0].ts.loai, g[0].ts.ip, g[0].ts.ban], [1, 'd1', 'mang_moi', '192.0.2.44', 5]);
    dung('báo đã thêm', m.toast.join('|').indexOf('Đã thêm mạng mới cho Điểm Mẫu') >= 0);
    dung('thẻ biến mất sau khi sửa', chu(m.khung).indexOf('MÁY THẤY CẦN SỬA') < 0);
    bang('vẫn ở nhóm Điểm làm', m.g._t, 'Điểm làm');
  });

  await ca('v876 Cài đặt chấm công: gợi ý không còn đúng thì báo lỗi, nút bấm lại được; không có gợi ý thì không có thẻ', async function () {
    var co = CD6();
    co.goi_y_diem = [{ ma: 'd1', ten: 'Điểm Mẫu', loai: 'ghim_lech', vi_do: 10.7801, kinh_do: 106.7012, cach_m: 360, so_luot: 6, so_nguoi: 3 }];
    TRA_THEO = { 'vagabond.cham_cong.cai_dat_xem': co, 'vagabond.cham_cong.ap_goi_y_diem': new Error('Gợi ý này không còn đúng nữa') };
    var m = dungMoi(['Accounts Manager']);
    m.g.go(m.g.scrCdCc); await tick();
    bam(q(m, '[data-cdcnhom="diem"]')); await tick();
    bam(q(m, '[data-cdcgy="0"]')); await tick(); await tick();
    dung('báo lỗi', m.toast.join('|').indexOf('không còn đúng') >= 0);
    dung('nút bấm lại được', !q(m, '[data-cdcgy="0"]').disabled);
    TRA_THEO = { 'vagabond.cham_cong.cai_dat_xem': CD6() };
    m = dungMoi(['Accounts Manager']);
    m.g.go(m.g.scrCdCc); await tick();
    bam(q(m, '[data-cdcnhom="diem"]')); await tick();
    dung('không thẻ', chu(m.khung).indexOf('MÁY THẤY CẦN SỬA') < 0 && !q(m, '[data-cdcgy]'));
  });

  await ca('v876 Chấm công: chip Wifi xám (không X, không câu đỏ) khi máy chủ trả ok null; vẫn bấm được', async function () {
    var kq = { co_ho_so: 1, dong_y: { anh: 0, vi_tri: 1, thiet_bi: 1 }, nut: { viec: 'vao', chu: 'Vào ca' }, bay_gio: '2026-12-01 05:52', chup_anh: 0, kiem: 'wifi_dinh_vi',
      dk: [{ k: 'wifi', ok: null, chu: 'Wifi công ty', cach: 'Mạng đang dùng chưa có trong danh sách Wifi của điểm làm. Máy xét định vị khi bấm.' },
        { k: 'vi_tri', ok: null, chu: 'Đúng vị trí', cach: '' }, { k: 'thiet_bi', ok: 1, chu: 'Thiết bị đúng' }], gan_day: [] };
    TRA_THEO = { 'vagabond.cham_cong.cua_toi': kq };
    var m = dungMoi([]);
    await m.g.scrCc(); await tick();
    var c = chu(m.khung);
    dung('không dấu X', c.indexOf('✕') < 0);
    dung('không câu bảo kết nối lại', c.indexOf('Kết nối rồi bấm lại') < 0 && c.indexOf('chưa có trong danh sách') < 0);
    dung('nút còn bấm', !!m.khung.querySelectorAll('[data-cccham]')[0]);
  });

  await ca('v876 Duyệt: đơn của chính mình không có nút Duyệt mà có câu giải thích; đơn người khác không có câu đó', async function () {
    var dy = { hom_nay: HN, dong: [
      { ma: 'Y9', loai: 'xac_nhan', nhom: 'cham_cong', ten_loai: 'Xác nhận lượt chấm', ten_ngay: 'Thứ Ba 01/12', ngay: '2026-12-01', ho_ten: 'Quản Lý Mẫu', tt: 'Chờ duyệt', mau: 'y', ly_do: 'Ra ca lúc 16:46: chấm ngoài vị trí', duyet: 0, cua_minh: 1, co_anh: 1, luot_cham: 'L9' },
      { ma: 'Y8', loai: 'xac_nhan', nhom: 'cham_cong', ten_loai: 'Xác nhận lượt chấm', ten_ngay: 'Thứ Ba 01/12', ngay: '2026-12-01', ho_ten: 'Nhân Viên Hai', tt: 'Chờ duyệt', mau: 'y', duyet: 1, cua_minh: 0 }] };
    TRA_THEO = { 'vagabond.yeu_cau_ns.ds_duyet': dy };
    var m = dungMoi(['Accounts Manager']);
    m.g.dyS = { tt: 'cho', nhom: '', khoang: '' };
    await m.g.scrNsDuyet(); await tick();
    var c = chu(m.khung);
    bang('một câu giải thích', c.split('Yêu cầu của chính bạn').length - 1, 1);
    dung('đơn của mình không có nút', !q(m, '[data-dyok="Y9"]') && !!q(m, '[data-dyok="Y8"]'));
  });

  await ca('v978 Duyệt: đơn chờ hiện chip bằng chứng và câu gợi ý, đơn khác không có; đơn Đã duyệt nói hệ thống tự duyệt vì sao; chữ được thoát', async function () {
    var g0 = { nhom: 'cham_cong', ten_loai: 'Xác nhận lượt chấm', ten_ngay: 'Thứ Ba 01/12', ngay: '2026-12-01', loai: 'xac_nhan' };
    var dy = { hom_nay: HN, dong: [
      Object.assign({ ma: 'B1', ho_ten: 'Nhân Viên Một', tt: 'Chờ duyệt', mau: 'y', duyet: 1, bang_chung: [{ chu: 'Wifi lạ', mau: 'y' }, { chu: 'Cách 2,3 km', mau: 'r' }], goi_y: '2 đồng nghiệp <b>đứng đúng</b> Điểm A' }, g0),
      Object.assign({ ma: 'B2', ho_ten: 'Nhân Viên Hai', tt: 'Chờ duyệt', mau: 'y', duyet: 1 }, g0),
      Object.assign({ ma: 'B3', ho_ten: 'Nhân Viên Ba', tt: 'Đã duyệt', mau: 'g', duyet: 0, tu_duyet: 'Hệ thống tự duyệt: đúng Wifi Điểm A, có ảnh.' }, g0)] };
    TRA_THEO = { 'vagabond.yeu_cau_ns.ds_duyet': dy };
    var m = dungMoi(['Accounts Manager']);
    m.g.dyS = { tt: 'cho', nhom: '', khoang: '' };
    await m.g.scrNsDuyet(); await tick();
    var c = chu(m.khung);
    dung('chip và câu', c.indexOf('Wifi lạ') >= 0 && c.indexOf('Cách 2,3 km') >= 0 && c.indexOf('2 đồng nghiệp') >= 0);
    dung('câu từ máy chủ được thoát thẻ', String(m.khung.innerHTML).indexOf('&lt;b&gt;đứng đúng') >= 0);
    bang('chỉ đơn có bằng chứng mới có hàng chip', m.khung.querySelectorAll('[data-dybc]').length, 1);
    dung('chưa thấy đơn đã duyệt', c.indexOf('Hệ thống tự duyệt') < 0);
    m.g.dyS = { tt: 'da_duyet', nhom: '', khoang: '' }; m.g.dyVe();
    dung('đơn đã duyệt nói vì sao', chu(m.khung).indexOf('Hệ thống tự duyệt: đúng Wifi Điểm A, có ảnh.') >= 0);
  });

  await ca('v876 định vị: lượt chính xác cao hỏng (trong nhà) thì hỏi lại kiểu thường và lấy được vị trí; cả hai hỏng thì trả rỗng', async function () {
    var m = dungMoi([]), hoi = [];
    m.g.navigator.geolocation = { getCurrentPosition: function (ok, loi, tc) {
      hoi.push(tc.enableHighAccuracy);
      if (tc.enableHighAccuracy) setTimeout(function () { loi({ code: 3 }); }, 1);
      else setTimeout(function () { ok({ coords: { latitude: 10.7701, longitude: 106.6902 } }); }, 1);
    } };
    var v = await m.g.ccViTri();
    bang('hỏi hai lượt, lượt hai kiểu thường', hoi, [true, false]);
    bang('ra vị trí', v, { vi_do: 10.7701, kinh_do: 106.6902 });
    m.g.navigator.geolocation = { getCurrentPosition: function (ok, loi) { setTimeout(function () { loi({ code: 1 }); }, 1); } };
    bang('cả hai hỏng', await m.g.ccViTri(), null);
  });

  function tlDk(them) {
    var ngay = ['2026-12-07', '2026-12-08', '2026-12-09', '2026-12-10'];
    return Object.assign({ co_ho_so: 1, bat: 1, tu_lo: 1, gio_tuan: '8', gio_toi_da: 48, tuan: '2026-12-07', hom_nay: '2026-12-01', truoc_ngay: 1, ten_bo_phan: 'Phục vụ', da_dk: [],
      lua_chon: [{ k: 'fs|d1', ca: 'fs', diem: 'd1', ten: 'Full Sáng', gio: '06:00 - 14:30', ten_diem: '' }, { k: 'ft|d1', ca: 'ft', diem: 'd1', ten: 'Full Tối', gio: '14:30 - 22:00', ten_diem: '' }],
      ngay: ngay.map(function (d, i) { return { ngay: d, ten: 'Ngày ' + i, khoa: i === 0 ? 1 : 0, nghi: 0 }; }), lich: [{ ngay: '2026-12-08', ten_ca: 'Full Sáng', gio: '06:00 - 14:30', trang_thai: 'Đã gửi' }],
      cho: { '2026-12-07#fs|d1': { thieu: 1, mo: 1, ly_do: 'Quá hạn nhận ca.' }, '2026-12-08#fs|d1': { thieu: 0, mo: 1, ly_do: 'Hôm đó bạn đã có ca.', cua_toi: { ma: 'L1', nhuong: 0 } }, '2026-12-08#ft|d1': { thieu: 1, mo: 1, ly_do: 'Hôm đó bạn đã có ca.' },
        '2026-12-09#fs|d1': { thieu: 2, mo: 1, ly_do: '' }, '2026-12-09#ft|d1': { thieu: 0, mo: 1, ly_do: '' }, '2026-12-10#fs|d1': { thieu: 1, mo: 1, ly_do: 'Trùng giờ với ca qua đêm bạn đã có.' }, '2026-12-10#ft|d1': { thieu: 0, mo: 0, ly_do: '' } } }, them || {});
  }
  await ca('v953 Đăng ký ca khi bộ phận bật tự lo lịch: chỉ ca còn thiếu và nhận được mới có nút Nhận ca; nhận gọi đúng ngày, ca rồi đọc lại; ca của mình thì Nhường ca có hỏi lại', async function () {
    TRA_THEO = { 'vagabond.cham_cong.dang_ky_xem': tlDk(), 'vagabond.tu_lo_lich.nhuong_ca': { moi: 0 } };
    var m = dungMoi([]); await m.g.scrDkCa(); await tick();
    bang('nút Nhận ca', m.khung.querySelectorAll('[data-tlnhan]').map(function (b) { return b.getAttribute('data-tlnhan'); }), ['2026-12-09#fs|d1']);
    var c = chu(m.khung);
    dung('chữ', ['Thiếu 2 người', 'Đủ người', 'Quản lý xếp', 'Trùng giờ với ca', 'Bạn đã có 8 giờ', 'Nhận thêm vẫn được', 'Ca của bạn'].every(function (x) { return c.indexOf(x) >= 0; }));
    dung('không còn nút Gửi đăng ký', !q(m, '[data-dkgui]') && !q(m, '[data-dkchon]'));
    bam(q(m, '[data-tlnhan]')); await tick(); await tick();
    bang('nhận', goiCua(m, 'vagabond.tu_lo_lich.nhan_ca')[0].ts, { ngay_ca: '2026-12-09', k: 'fs|d1' });
    bang('đọc lại', goiCua(m, 'vagabond.cham_cong.dang_ky_xem').length, 2);
    m.g._dongY = false; bam(q(m, '[data-tlnhuong="L1"]')); await tick(); bang('không đồng ý thì thôi', goiCua(m, 'vagabond.tu_lo_lich.nhuong_ca').length, 0);
    m.g._dongY = true; bam(q(m, '[data-tlnhuong="L1"]')); await tick(); await tick();
    dung('không ai nhận được thì nói ca vẫn là của mình', m.toast.join().indexOf('ca vẫn là của bạn') >= 0);
  });
  await ca('v1234 báo ngày không làm được: chọn rồi báo đúng tuần, đúng ngày; hết hạn thì khoá và chỉ cách; ngày đã có ca không chọn được; ngày bận ẩn ca; đang chọn ca mà báo bận thì chỉ bỏ ca của ngày bận', async function () {
    var them = { mo_ban: 1, han_ban: 'Thứ Sáu 04/12', da_bao: 0 };
    TRA_THEO = { 'vagabond.cham_cong.dang_ky_xem': tlDk(them), 'vagabond.de_xuat_lich.bao_ban': { ngay: ['2026-12-09'] } };
    var m = dungMoi([]); await m.g.scrDkCa(); await tick(); var c = chu(q(m, '[data-dkthe="ban"]'));
    dung('hạn và trạng thái', c.indexOf('trễ nhất hết Thứ Sáu 04/12') >= 0 && c.indexOf('Chưa báo') >= 0 && c.indexOf('Tôi làm được cả tuần') >= 0);
    dung('ngày đã có ca khoá', q(m, '[data-dkban="2026-12-08"]').getAttribute('disabled') != null);
    bam(q(m, '[data-dkban="2026-12-09"]')); await tick(); dung('nút theo số ngày', chu(q(m, '[data-dkbaoban]')) === 'Báo bận 1 ngày');
    bam(q(m, '[data-dkbaoban]')); await tick(); await tick();
    bang('gửi', goiCua(m, 'vagabond.de_xuat_lich.bao_ban').map(function (x) { return x.ts; }), [{ tuan: '2026-12-07', ngay: '["2026-12-09"]' }]);
    bang('đọc lại', goiCua(m, 'vagabond.cham_cong.dang_ky_xem').length, 2);
    TRA_THEO['vagabond.cham_cong.dang_ky_xem'] = tlDk({ mo_ban: 0, han_ban: 'Thứ Sáu 04/12', da_bao: 1 });
    m = dungMoi([]); await m.g.scrDkCa(); await tick();
    dung('hết hạn', chu(m.khung).indexOf('Đã hết hạn báo') >= 0 && !q(m, '[data-dkbaoban]') && q(m, '[data-dkban="2026-12-09"]').getAttribute('disabled') != null);
    TRA_THEO['vagabond.cham_cong.dang_ky_xem'] = tlDk({ mo_ban: 0, da_bao: 0 }); m = dungMoi([]); await m.g.scrDkCa(); await tick(); dung('hết hạn mà chưa báo thì không bày thẻ', !q(m, '[data-dkthe="ban"]'));
    /* Bộ phận đăng ký rồi chờ duyệt: báo bận không làm mất ca đang chọn ở ngày khác. */
    var dk = tlDk(Object.assign({ tu_lo: 0, lich: [] }, them)); TRA_THEO['vagabond.cham_cong.dang_ky_xem'] = dk;
    m = dungMoi([]); await m.g.scrDkCa(); await tick();
    bam(q(m, '[data-dkchon="2026-12-08#fs|d1"]')); await tick(); bam(q(m, '[data-dkchon="2026-12-09#fs|d1"]')); await tick();
    bam(q(m, '[data-dkban="2026-12-09"]')); await tick(); bam(q(m, '[data-dkbaoban]')); await tick(); await tick();
    bang('ca còn chọn', Object.keys(m.g.dkS.chon), ['2026-12-08#fs|d1']); dung('ngày bận ẩn ca', !q(m, '[data-dkchon="2026-12-09#fs|d1"]') && chu(m.khung).indexOf('Bạn báo bận') >= 0);
  });
  await ca('v953 vừa có người khác nhận: báo lỗi máy chủ, đọc lại màn; đang ghi mà sang màn khác thì không bị kéo về', async function () {
    TRA_THEO = { 'vagabond.cham_cong.dang_ky_xem': tlDk(), 'vagabond.tu_lo_lich.nhan_ca': new Error('Ca này đã đủ người. Chọn ca khác.') };
    var m = dungMoi([]); await m.g.go(m.g.scrDkCa); await tick(); bam(q(m, '[data-tlnhan]')); await tick(); await tick();
    dung('báo', m.toast.join().indexOf('đã đủ người') >= 0); bang('đọc lại', goiCua(m, 'vagabond.cham_cong.dang_ky_xem').length, 2);
    var goc = m.g.api, tha; m.g.api = function (d, ts) { return d === 'vagabond.tu_lo_lich.nhan_ca' ? new Promise(function (r) { tha = r; }) : goc(d, ts); };
    bam(q(m, '[data-tlnhan]')); await tick(); m.g.go(function () { m.g.frame('Màn khác', 'x'); }); tha({ ma: 'L2' }); await tick(); await tick();
    bang('giữ màn khác', m.g._t, 'Màn khác');
  });
  await ca('v953 Lịch làm việc: thẻ ca đồng nghiệp đang nhường, nhận có hỏi lại; bấm ca của mình có Nhường ca thay Nhờ làm thay; bộ phận chưa bật thì như cũ', async function () {
    var L = { co_ho_so: 1, hom_nay: HN, phep: [], yeu_cau: { cua_toi: [], cho_toi: [] }, loai_yc: ['nghi', 'doi_ca', 'lam_thay'].map(function (k) { return { k: k, bat: 1 }; }), tu_lo: 1,
      dong: [{ ma: 'L1', ten_ngay: 'Thứ Tư 02/12', ten_ca: 'Full Sáng', gio: '06:00 - 14:30', k: 'sap_toi', chu: 'Sắp tới', mau: 'x' }, { ma: 'L2', ten_ngay: 'Thứ Năm 03/12', ten_ca: 'Full Sáng', gio: '06:00 - 14:30', k: 'sap_toi', chu: 'Sắp tới', mau: 'x', nhuong: 1 }],
      ca_moi: [{ ma: 'L7', ten_ngay: 'Thứ Sáu 04/12', ten_ca: 'Full Tối', gio: '14:30 - 22:00', ho_ten: 'Nhân Viên B', gio_sau: '15,5' }], da_nhuong: [{ ma: 'L8', ten_ngay: 'Thứ Bảy 05/12', ten_ca: 'Full Tối', gio: '', ho_ten: 'Nhân Viên C' }] };
    TRA_THEO = { 'vagabond.cham_cong.lich_toi': L };
    var m = dungMoi([]); await m.g.scrLlv(); await tick(); var c = chu(m.khung);
    dung('thẻ', c.indexOf('Nhân Viên B nhường ca. Nhận vào là 15,5 giờ') >= 0 && c.indexOf('Nhân Viên C đã nhận ca này của bạn') >= 0 && c.indexOf('Đang nhường') >= 0);
    bam(q(m, '[data-tllay="L7"]')); await tick(); await tick(); bang('nhận', goiCua(m, 'vagabond.tu_lo_lich.nhan_nhuong')[0].ts, { ma: 'L7' });
    bam(q(m, '[data-llvca="L1"]')); await tick(); var s = sheet(m);
    dung('có Nhường ca, không có Nhờ làm thay', luaChon(s, 'Nhường ca') || chu(s).indexOf('Nhường ca') >= 0); dung('bỏ Nhờ làm thay', chu(s).indexOf('Nhờ làm thay') < 0);
    m = dungMoi([]); await m.g.scrLlv(); await tick(); bam(q(m, '[data-llvca="L2"]')); await tick(); dung('đang nhường thì Thôi nhường', chu(sheet(m)).indexOf('Thôi nhường ca') >= 0);
    TRA_THEO = { 'vagabond.cham_cong.lich_toi': Object.assign({}, L, { tu_lo: 0, ca_moi: [], da_nhuong: [] }) };
    m = dungMoi([]); await m.g.scrLlv(); await tick(); bam(q(m, '[data-llvca="L1"]')); await tick();
    dung('chưa bật: như cũ', chu(sheet(m)).indexOf('Nhường ca') < 0 && chu(sheet(m)).indexOf('Nhờ làm thay') >= 0);
  });
  await ca('v1008 mở Lịch làm việc từ dòng Đã có lịch tuần: đọc đúng tuần đó, bỏ bộ lọc cũ; bấm chip khoảng ngày thì về khoảng của chip', async function () {
    TRA_THEO = { 'vagabond.cham_cong.lich_toi': { co_ho_so: 1, hom_nay: HN, phep: [], yeu_cau: { cua_toi: [], cho_toi: [] }, loai_yc: [], dong: [] } };
    var m = dungMoi([]), xem = function () { var g = goiCua(m, 'vagabond.cham_cong.lich_toi'); return g[g.length - 1].ts.tu; };
    await m.g.scrLlv(); await tick(); m.g.llvS.nguon = 'yc'; m.g.llvS.tt = 'cho';
    var sau = m.g.llvKhoang('sau', HN)[0], xa = m.g.ccCong(sau, 14);
    await m.g.llvMoTuan('sau', sau); await tick(); bang('tuần sau', [xem(), m.g.llvS.nguon, m.g.llvS.tt], [sau, 'ca', '']);
    await m.g.llvMoTuan('xa', xa); await tick(); bang('tuần xa', xem(), xa);
    await m.g.llvMoTuan('nay', sau); await tick(); bang('app mở qua đầu tuần, ngày giữ ở máy còn là tuần trước', [xem(), m.g.llvS.khoang], [sau, 'tuan']);
    bam(q(m, '[data-llvkh="sau"]')); await tick(); await tick(); bang('bấm chip', xem(), sau);
  });
  await ca('v953 Lịch làm việc có nhiều ca nhường (Codex #938): ca đã nhường thu một dòng đếm dưới danh sách ca, ca đang nhường chỉ hiện hai thẻ đầu; xem Yêu cầu thì không chen', async function () {
    function n(so, dau) { var a = []; for (var i = 0; i < so; i++) a.push({ ma: dau + i, ten_ngay: 'Ngày ' + i, ten_ca: 'Full Tối', gio: '14:30 - 22:00', ho_ten: 'Nhân Viên ' + i, gio_sau: '8' }); return a; }
    TRA_THEO = { 'vagabond.cham_cong.lich_toi': { co_ho_so: 1, hom_nay: HN, phep: [], yeu_cau: { cua_toi: [], cho_toi: [] }, loai_yc: [], tu_lo: 1, ca_moi: n(5, 'M'), da_nhuong: n(60, 'X'),
      dong: [{ ma: 'L1', ten_ngay: 'Thứ Tư 02/12', ten_ca: 'Full Sáng', gio: '06:00 - 14:30', k: 'sap_toi', chu: 'Sắp tới', mau: 'x' }] } };
    var m = dungMoi([]); await m.g.scrLlv(); await tick(); var t = m.khung.innerHTML;
    var xong = t.indexOf('data-tlxong'), ca1 = t.indexOf('data-llvca="L1"');
    dung('đã nhường nằm dưới ca, trong khối đóng, có đếm', ca1 > 0 && xong > ca1 && t.indexOf('đã nhận ca này của bạn') > xong && t.indexOf('Bạn đã nhường xong 60 ca') > xong && !/<details[^>]* open/.test(t));
    var gon = t.indexOf('Còn 3 ca đang nhường'); dung('hai thẻ rồi tới dòng Xem thêm, đều trên ca', t.slice(0, gon).split('data-tllay').length === 3 && t.split('data-tllay').length === 6 && gon < ca1);
    bam(q(m, '[data-llvng="yc"]')); await tick(); t = m.khung.innerHTML; dung('Yêu cầu của tôi: không chen', t.indexOf('data-tllay') < 0 && t.indexOf('data-tlxong') < 0);
  });
  await ca('v953 Xếp lịch không tính người đã duyệt nghỉ là đứng ca (Codex #938)', async function () {
    var g = dungMoi([]).g, d = { ma: 'L1', ngay: '2026-12-01', ca: 'fs', nhan_vien: 'E1', ho_ten: 'A', bo_phan: 'BP1', trang_thai: 'Đã gửi', gio_vao: '06:00', gio_ra: '14:30' };
    [[0, false, 1, '8,5'], [1, true, 0, '0']].forEach(function (x) {
      var k = { ca: [{ ma: 'fs', so_nguoi: 1 }], dong: [Object.assign({}, d, { nghi_ca: x[0] })] };
      bang('cờ nghỉ ' + x[0], [g.xepThieu(k, d.ngay), g.xtSoNguoi(k, d.ngay, 8), g.xtGioTuan(k, 'E1')], [x[1], x[2], x[3]]);
    });
  });

  await ca('v953 Cài đặt bộ phận: mặc định tắt; bật thì hiện ô giờ tối đa, số ngoài 1 tới 48 không cho lưu; lưu gửi đủ hai ô, bộ phận khác giữ nguyên; mở lại thấy đang bật', async function () {
    var X = CD6(); X.cd.bo_phan['BP2 - TV'] = { phu_trach: [], toi_da: 1, tu_lo: 1, gio_tuan: 40 };
    TRA_THEO = { 'vagabond.cham_cong.cai_dat_xem': X, 'vagabond.cham_cong.cai_dat_luu': X, 'vagabond.cham_cong.ds_nguoi': [],
      'vagabond.bo_phan_ns.ds': { bo_phan: [{ ma: 'BP1 - TV', ten: 'Phục vụ', dung: 1, so_nguoi: 0 }, { ma: 'BP2 - TV', ten: 'Pha chế', dung: 1, so_nguoi: 0 }], nguoi: [] },
      'vagabond.bo_phan_ns.luu': { ma: 'BP1 - TV', them: 0, bo: 0, bo_phan: [], nguoi: [] } };
    var m = dungMoi(['Accounts Manager']);
    m.g.nsgMoCdc('bp'); await tick(); await tick(); await tick(); await tick();
    bam(q(m, '[data-cdcbp="BP1 - TV"]')); await tick();
    dung('mặc định tắt, chưa hỏi giờ', q(m, '[data-cdcb="tu_lo"]').getAttribute('aria-checked') === 'false' && !q(m, '[data-cdco="gio_tuan"]'));
    bam(q(m, '[data-cdcb="tu_lo"]')); await tick();
    bang('gợi 48 giờ', String(q(m, '[data-cdco="gio_tuan"]').value), '48');
    dung('Đang dùng không đổi theo', q(m, '[data-cdcb="dung"]').getAttribute('aria-checked') === 'true');
    go(m, q(m, '[data-cdco="gio_tuan"]'), '60'); bam(q(m, '[data-cdcbpluu]')); await tick();
    bang('quá 48 thì chưa lưu', goiCua(m, 'vagabond.bo_phan_ns.luu').length, 0);
    go(m, q(m, '[data-cdco="gio_tuan"]'), '44'); bam(q(m, '[data-cdcbpluu]')); await tick(); await tick(); await tick(); await tick();
    var d = JSON.parse(goiCua(m, 'vagabond.cham_cong.cai_dat_luu')[0].ts.du_lieu).bo_phan;
    bang('gửi', [d['BP1 - TV'].tu_lo, +d['BP1 - TV'].gio_tuan, d['BP2 - TV'].tu_lo, d['BP2 - TV'].gio_tuan], [1, 44, 1, 40]);
    bang('v1234 MOD mở ca mặc định tắt', d['BP1 - TV'].mod_mo, 0);
    m = dungMoi(['Accounts Manager']); m.g.nsgMoCdc('bp'); await tick(); await tick(); await tick(); await tick(); bam(q(m, '[data-cdcbp="BP2 - TV"]')); await tick();
    dung('mở lại đang bật', q(m, '[data-cdcb="tu_lo"]').getAttribute('aria-checked') === 'true' && String(q(m, '[data-cdco="gio_tuan"]').value) === '40');
    /* v1234: bỏ Lịch tự chạy; công tắc MOD mở ca lưu được. */
    dung('không còn lịch tự chạy', chu(m.khung).indexOf('Lịch tự chạy') < 0 && !q(m, '[data-cdcb="tu_chay"]'));
    bam(q(m, '[data-cdcb="mod_mo"]')); await tick(); TRA_THEO['vagabond.bo_phan_ns.luu'].ma = 'BP2 - TV'; bam(q(m, '[data-cdcbpluu]')); await tick(); await tick(); await tick(); await tick();
    bang('lưu MOD', JSON.parse(goiCua(m, 'vagabond.cham_cong.cai_dat_luu')[0].ts.du_lieu).bo_phan['BP2 - TV'].mod_mo, 1);
  });

  await ca('v976 số người mỗi ca riêng của bộ phận: để trống gửi rỗng; nhập ngược hoặc chọn ca mà chưa ghi số thì chưa lưu; số 0 giữ là 0; ca đã chọn mà nay ngừng dùng hoặc đã xoá vẫn thấy để bỏ chọn; mỗi ca một dòng, tối đa năm (Codex #960)', async function () {
    var C = CD6(), BP = { bo_phan: [{ ma: 'BP1 - TV', ten: 'Phục vụ', dung: 1, so_nguoi: 0 }], nguoi: [] };
    function c(ma, ten, dung) { return { ma: ma, ten: ten, vao: '06:00', ra: '14:30', so_nguoi: 5, hoat_dong: dung, diem: [], bo_phan: [] }; }
    C.cd.ca = [c('fs', 'Full Sáng', 1), c('ft', 'Full Tối', 1), c('cu', 'Ca cũ', 0)];
    C.cd.bo_phan = { 'BP1 - TV': { phu_trach: ['ql@example.com'], toi_da: 1, can_ca: 0, toi_da_ca: null, ca_can: ['cu', 'xoa'] } };
    TRA_THEO = { 'vagabond.cham_cong.cai_dat_xem': C, 'vagabond.cham_cong.cai_dat_luu': C, 'vagabond.cham_cong.ds_nguoi': [], 'vagabond.bo_phan_ns.ds': BP, 'vagabond.bo_phan_ns.luu': Object.assign({}, BP, { ma: 'BP1 - TV', them: 0, bo: 0 }) };
    async function mo() { var m = dungMoi(['Accounts Manager']); m.g.nsgMoCdc('bp'); await tick(); await tick(); await tick(); await tick(); bam(q(m, '[data-cdcbp="BP1 - TV"]')); await tick(); return m; }
    async function luu(m) { bam(q(m, '[data-cdcbpluu]')); await tick(); await tick(); await tick(); await tick(); var g = goiCua(m, 'vagabond.cham_cong.cai_dat_luu')[0]; if (!g) return null; var v = JSON.parse(g.ts.du_lieu).bo_phan['BP1 - TV']; return [v.can_ca, v.toi_da_ca, v.ca_can]; }
    var m = await mo();
    bang('0 hiện là 0, không thành trống', String(q(m, '[data-cdco="can_ca"]').value), '0');
    dung('ca ngừng dùng, ca đã xoá mỗi ca một dòng, bỏ được', !!q(m, '[data-cdcbpcabo="cu"]') && !!q(m, '[data-cdcbpcabo="xoa"]') && chu(m.khung).indexOf('Ca đã xoá') >= 0);
    bang('có trong hộp chọn', m.g.cdcBpDsCa(m.g.cdcBpS).map(function (c) { return c.ma; }), ['fs', 'ft', 'cu', 'xoa']);
    go(m, q(m, '[data-cdco="can_ca"]'), '2'); go(m, q(m, '[data-cdco="toi_da_ca"]'), '1');
    bang('tối đa ít hơn cần thì chưa lưu', [await luu(m), goiCua(m, 'vagabond.bo_phan_ns.luu').length], [null, 0]);
    go(m, q(m, '[data-cdco="can_ca"]'), ''); go(m, q(m, '[data-cdco="toi_da_ca"]'), '');
    bang('còn ca đã chọn mà chưa ghi số thì chưa lưu', await luu(m), null);
    go(m, q(m, '[data-cdco="can_ca"]'), '1'); go(m, q(m, '[data-cdco="toi_da_ca"]'), '2');
    m.g._chonNhieu = ['fs', 'ft', 'cu']; bam(q(m, '[data-cdcbpca]')); await tick(); await tick();
    bam(q(m, '[data-cdcbpcabo="ft"]')); await tick();
    bang('bỏ đúng một ca, số đang gõ còn', [m.g.cdcBpS.ca_can, String(q(m, '[data-cdco="can_ca"]').value)], [['fs', 'cu'], '1']);
    m.g.cdcBpS.ca_can = ['a', 'b', 'c', 'd', 'e', 'f', 'g']; m.g.cdcBpVe();
    bang('nhiều ca thì hiện năm', [m.khung.querySelectorAll('[data-cdcbpcabo]').length, chu(m.khung).indexOf('và 2 ca nữa') >= 0], [5, true]);
    bang('tên bỏ giờ trong ngoặc', [m.g.cdcCaGon('Ca Sáng (7:00 - 15:30)'), m.g.cdcCaGon('Ca (phụ)')], ['Ca Sáng', 'Ca (phụ)']);
    m.g._chonNhieu = ['fs']; bam(q(m, '[data-cdcbpca]')); await tick(); await tick();
    bang('số đang gõ còn, ca chọn thêm hiện tên', [String(q(m, '[data-cdco="can_ca"]').value), m.khung.querySelectorAll('[data-cdcbpcabo]').length], ['1', 1]);
    bang('lưu, ca cũ bỏ chọn được', await luu(m), [1, 2, ['fs']]);
    m = await mo(); m.g._chonNhieu = []; bam(q(m, '[data-cdcbpca]')); await tick(); await tick(); go(m, q(m, '[data-cdco="can_ca"]'), '');
    bang('để trống là theo số của ca', await luu(m), [null, null, []]);
  });

  await ca('v976 màn Đăng ký ca và Xếp lịch theo số người riêng: đủ số cần mà chưa tới tối đa vẫn nhận được; ca bộ phận không tự nhận thì ẩn; chấm đỏ theo từng bộ phận', async function () {
    var m = dungMoi([]), t = m.g.tlhTrangThai, x = m.g.xepThieu;
    bang('thiếu', [t({ mo: 1, thieu: 1, con: 2 }).chu, t({ mo: 1, thieu: 1, con: 2 }).nut], ['Thiếu 1 người', 'nhan']);
    bang('đủ, còn nhận', [t({ mo: 1, thieu: 0, con: 1 }).chu, t({ mo: 1, thieu: 0, con: 1 }).nut, t({ mo: 1, thieu: 0, con: 1, ly_do: 'a' }).nut], ['Còn nhận 1 người', 'nhan', '']);
    bang('hết chỗ', t({ mo: 1, thieu: 0, con: 0 }).nut, '');
    m.g.dkS = { tuan: '2026-12-07', chon: {} };
    m.g.dkKq = { gio_tuan: '0', gio_toi_da: 48, lua_chon: [{ k: 'fs|', ten: 'Full Sáng', gio: '' }, { k: 'tr|', ten: 'Full Trưa', gio: '' }], lich: [], ngay: [{ ngay: '2026-12-07', ten: 'Thứ Hai' }],
      cho: { '2026-12-07#fs|': { mo: 1, thieu: 1, con: 2, ngoai: 0 }, '2026-12-07#tr|': { mo: 0, thieu: 0, con: 0, ngoai: 1 } } };
    m.g.tlhVe();
    dung('chỉ hiện ca của bộ phận', chu(m.khung).indexOf('Full Sáng') >= 0 && chu(m.khung).indexOf('Full Trưa') < 0);
    function kq(so, n) { return { tat_ca: 1, ds_xem: ['A', 'B'], ca: [{ ma: 'fs', so_nguoi: 5, so_bp: so, bo_phan: [] }], dong: ['A', 'B'].slice(0, n).map(function (b) { return { ngay: 'd', ca: 'fs', bo_phan: b, trang_thai: 'Nháp' }; }) }; }
    bang('mỗi bộ phận so số của mình', [x(kq({ A: 1, B: 1 }, 2), 'd'), x(kq({ A: 1, B: 1 }, 1), 'd'), x(kq({ A: 1, B: 0 }, 1), 'd'), x(kq({ A: 1, B: 5 }, 2), 'd')], [false, true, false, true]);
  });

  await ca('v957 tăng ca: ra trễ thì có thẻ hỏi; số phút điền sẵn đúng giờ ở lại, chỉ giảm được; thiếu lý do không gửi; Không làm thêm rồi vẫn gửi được ở Gần đây; đã gửi thì hiện tình trạng; tắt thì không có gì', async function () {
    function qs(e, c) { return e.querySelectorAll(c)[0]; }
    var x = { ma: 'L1', ten_ngay: 'Hôm nay', ten_ca: 'Full Tối', het: '22:00', ra: '23:47', phut: 105, con: 1200, khong: 0 };
    var kq = { co_ho_so: 1, dong_y: { anh: 0 }, nut: { viec: 'vao', chu: 'Vào ca' }, dk: [], gan_day: [{ ma: 'L1', ten_ngay: 'Hôm nay', ten_ca: 'Full Tối', gio: '14:00 - 22:00', vao: '13:55', ra: '23:47', chu: 'Đúng giờ', mau: 'g' }], tang_ca: { ds: [x], gui: {} } };
    function dat(tc) { TRA_THEO = { 'vagabond.cham_cong.cua_toi': Object.assign({}, kq, { tang_ca: tc }), 'vagabond.tang_ca.gui': { ma: 'Y1', nguoi_duyet: 'người phụ trách' }, 'vagabond.tang_ca.khong': { ok: 1 } }; }
    async function mo() { var m = dungMoi([]); await m.g.scrCc(); await tick(); return m; }
    dat(kq.tang_ca); var m = await mo();
    dung('thẻ hỏi', chu(m.khung).indexOf('Hôm nay ra ca trễ 1 giờ 45 phút, có làm thêm không?') >= 0);
    bam(q(m, '[data-tcgui="L1"]')); await tick(); var s = sheet(m);
    dung('điền sẵn', chu(s).indexOf('1 giờ 45 phút') >= 0);
    bam(qs(s, '[data-tcthem]')); bang('không vượt giờ ở lại', chu(qs(s, '[data-tcso]')), '1 giờ 45 phút');
    bam(qs(s, '[data-tcbot]')); bam(qs(s, '[data-tcbot]')); bang('bớt', chu(qs(s, '[data-tcso]')), '1 giờ 15 phút');
    bam(qs(s, '[data-tcok]')); await tick(); bang('thiếu lý do', goiCua(m, 'vagabond.tang_ca.gui').length, 0);
    bam(qs(s, '[data-tcld="Khách đông"]')); bam(qs(s, '[data-tcok]')); await tick(); await tick();
    bang('gửi', goiCua(m, 'vagabond.tang_ca.gui').map(function (g) { return g.ts; }), [{ lich_ca: 'L1', so_phut: 75, ly_do: 'Khách đông' }]);
    dung('báo ai duyệt', m.toast.join().indexOf('chờ người phụ trách duyệt') >= 0);
    m = await mo(); bam(q(m, '[data-tckhong="L1"]')); await tick(); bang('không làm thêm', goiCua(m, 'vagabond.tang_ca.khong')[0].ts, { lich_ca: 'L1' });
    dat({ ds: [Object.assign({}, x, { khong: 1 })], gui: {} }); m = await mo();
    dung('thôi hỏi, còn nút ở Gần đây', !q(m, '[data-tcthe]') && !!q(m, '[data-tcgui="L1"]'));
    dat({ ds: [], gui: { L1: 'Tăng ca 1 giờ 15 phút: chờ duyệt' } }); m = await mo();
    dung('đã gửi', chu(m.khung).indexOf('Tăng ca 1 giờ 15 phút: chờ duyệt') >= 0 && !q(m, '[data-tcgui]'));
    dat({ ds: [Object.assign({}, x, { khong: 1, phut: 30 })], gui: { L1: 'Tăng ca 1 giờ 45 phút: từ chối' } }); m = await mo();
    dung('bị từ chối: thấy tình trạng và gửi lại được', chu(m.khung).indexOf('từ chối') >= 0 && chu(m.khung).indexOf('Gửi tăng ca 30 phút') >= 0 && !q(m, '[data-tcthe]'));
    dat({ ds: [Object.assign({}, x, { con: 0 })], gui: {} }); m = await mo();
    dung('hết mức: không có nút gửi', !q(m, '[data-tcgui]') && chu(m.khung).indexOf('Đã hết mức tăng ca của tháng') >= 0);
    dat({ ds: [Object.assign({}, x, { con: 45 })], gui: {} }); m = await mo(); bam(q(m, '[data-tcgui="L1"]')); await tick();
    dung('còn 45 phút', chu(qs(sheet(m), '[data-tcso]')) === '45 phút' && chu(sheet(m)).indexOf('chỉ còn gửi được 45 phút') >= 0);
    dat(null); m = await mo(); dung('tắt', m.khung.innerHTML.indexOf('data-tc') < 0);
  });

  await ca('v957 Cài đặt tăng ca: mặc định tắt; ngày lễ chia theo năm, có sẵn; bỏ, dùng lại, thêm rồi lưu gửi đủ, không mất công tắc vừa bật', async function () {
    var X = CD6(); X.cd.tang_ca = 0; X.cd.ngay_le = ['2027-02-04', '2027-02-10']; X.cd.bo_le = [];
    X.le_san = [{ nam: 2026, du: 1, ds: [{ ngay: '2026-11-24', ten: 'Ngày Văn hóa Việt Nam' }] }, { nam: 2027, du: 1, ds: [{ ngay: '2027-02-04', ten: 'Tết Nguyên đán' }, { ngay: '2027-02-05', ten: 'Tết Nguyên đán' }] }];
    TRA_THEO = { 'vagabond.cham_cong.cai_dat_xem': X, 'vagabond.cham_cong.cai_dat_luu': X, 'vagabond.cham_cong.ds_nguoi': [] };
    var m = dungMoi(['Accounts Manager']); m.g.nsgMoCdc('yc'); await tick(); await tick(); await tick(); await tick();
    dung('tắt', q(m, '[data-cdcb="tang_ca"]').getAttribute('aria-checked') === 'false'); bam(q(m, '[data-cdcb="tang_ca"]')); await tick();
    dung('mở ở năm nay, đếm từng năm', chu(m.khung).indexOf('2026 · 1 ngày') >= 0 && chu(m.khung).indexOf('2027 · 3 ngày') >= 0 && chu(m.khung).indexOf('24/11') >= 0 && !q(m, '[data-cdcle="2027-02-04"]'));
    bam(q(m, '[data-cdcnamle="2027"]')); await tick();
    dung('sang 2027, theo thứ tự', chu(m.khung).indexOf('T5 04/02') > 0 && chu(m.khung).indexOf('T5 04/02') < chu(m.khung).indexOf('T4 10/02') && !q(m, '[data-cdcle="2026-11-24"]'));
    bam(q(m, '[data-cdcle="2027-02-04"]')); await tick();
    dung('ngày có sẵn đã bỏ vẫn hiện để dùng lại', chu(m.khung).indexOf('2027 · 2 ngày') >= 0 && chu(q(m, '[data-cdcle="2027-02-04"]')) === 'Dùng lại');
    bam(q(m, '[data-cdcle="2027-02-05"]')); await tick(); bam(q(m, '[data-cdcle="2027-02-05"]')); await tick();
    bam(q(m, '[data-cdcle="2027-02-10"]')); await tick();
    dung('ngày tự thêm bỏ là mất', !q(m, '[data-cdcle="2027-02-10"]'));
    m.g._ngay = ['2027-02-09']; bam(q(m, '[data-cdclethem]')); await tick(); await tick();
    dung('công tắc còn bật', q(m, '[data-cdcb="tang_ca"]').getAttribute('aria-checked') === 'true');
    bam(q(m, '[data-cdcluu]')); await tick(); await tick();
    var d = JSON.parse(goiCua(m, 'vagabond.cham_cong.cai_dat_luu')[0].ts.du_lieu); bang('lưu', [d.tang_ca, d.ngay_le, d.bo_le], [1, ['2027-02-09'], ['2027-02-04']]);
    var Y = JSON.parse(JSON.stringify(X)); Y.le_san[1] = { nam: 2027, du: 0, ds: [] }; TRA_THEO['vagabond.cham_cong.cai_dat_xem'] = Y;
    m = dungMoi(['Accounts Manager']); m.g.nsgMoCdc('yc'); await tick(); await tick(); await tick(); await tick(); bam(q(m, '[data-cdcnamle="2027"]')); await tick();
    dung('năm chưa có thông báo thì báo thiếu', chu(m.khung).indexOf('Năm 2027 chưa có Tết Nguyên đán') >= 0);
  });

  await ca('v997 chức danh trong bộ phận: thêm, đổi tên, bỏ, chọn cho từng người; tài khoản chưa có hồ sơ không có nút chọn; Lưu gửi danh mục gốc, danh mục mới và đúng người vừa đổi', async function () {
    var BP = { bo_phan: [{ ma: 'BP1 - TV', ten: 'Tiếp thị', dung: 1, so_nguoi: 3, chuc_danh: ['Thiết kế', 'Chụp ảnh'] }, { ma: 'BP2 - TV', ten: 'Pha chế', dung: 1, so_nguoi: 1, chuc_danh: [] }],
      nguoi: [{ k: 'E:EMP-1', ten: 'Nhân Viên A', bo_phan: 'BP1 - TV', ten_bo_phan: 'Tiếp thị', loai: 'nv', chuc_danh: 'Thiết kế' },
        { k: 'E:EMP-2', ten: 'Nhân Viên B', bo_phan: 'BP1 - TV', ten_bo_phan: 'Tiếp thị', loai: 'nv', chuc_danh: '' },
        { k: 'E:EMP-3', ten: 'Nhân Viên C', bo_phan: 'BP2 - TV', ten_bo_phan: 'Pha chế', loai: 'nv', chuc_danh: 'Thu ngân' },
        { k: 'E:EMP-4', ten: 'Nhân Viên D', bo_phan: 'BP1 - TV', ten_bo_phan: 'Tiếp thị', loai: 'nv', chuc_danh: 'Chụp ảnh' },
        { k: 'U:b@example.com', ten: 'Tài Khoản B', bo_phan: 'BP1 - TV', ten_bo_phan: 'Tiếp thị', loai: 'tk' }] };
    var LUU_XONG = 0;
    TRA_THEO = { 'vagabond.cham_cong.cai_dat_xem': CD6(), 'vagabond.cham_cong.cai_dat_luu': new Error('mất mạng'), 'vagabond.cham_cong.ds_nguoi': [],
      'vagabond.bo_phan_ns.ds': BP, 'vagabond.bo_phan_ns.luu': function () {
        LUU_XONG++;
        var s = JSON.parse(JSON.stringify(BP)); s.bo_phan[0].chuc_danh = ['Designer', 'Content']; s.nguoi[0].chuc_danh = 'Designer'; s.nguoi[1].chuc_danh = 'Content';
        s.nguoi[2].bo_phan = 'BP1 - TV'; s.nguoi[2].chuc_danh = ''; s.nguoi[3].chuc_danh = ''; return Object.assign(s, { ma: 'BP1 - TV', them: 1, bo: 0, doi_chuc_danh: 2 }); } };
    var m = dungMoi(['Accounts Manager']);
    m.g.go(m.g.scrCdCc); await tick();
    bam(q(m, '[data-cdcnhom="bp"]')); await tick(); await tick();
    dung('dòng bộ phận có số chức danh', chu(m.khung).indexOf('2 chức danh') >= 0);
    bam(q(m, '[data-cdcbp="BP1 - TV"]')); await tick();
    dung('đếm người đang giữ', chu(m.khung).indexOf('1 người') >= 0);
    bang('ba người có nút chọn, tài khoản chưa hồ sơ thì không', m.khung.querySelectorAll('[data-cdcbpcvn]').length, 3);
    m.g._traLoi = ['thiet ke'];
    bam(q(m, '[data-cdcbpcvt]')); await tick(); await tick();
    bang('trùng tên không dấu bị chặn', [m.khung.querySelectorAll('[data-cdcbpcvs]').length, /đã có chức danh/.test(m.toast[m.toast.length - 1])], [2, true]);
    m.g._traLoi = ['Content'];
    bam(q(m, '[data-cdcbpcvt]')); await tick(); await tick();
    bang('thêm được', m.khung.querySelectorAll('[data-cdcbpcvs]').length, 3);
    m.g._traLoi = ['Designer'];
    bam(q(m, '[data-cdcbpcvs="0"]')); await tick(); await tick();
    dung('người đang giữ theo tên mới', chu(q(m, '[data-cdcbpcvn="0"]')).indexOf('Designer') >= 0);
    m.g._dongY = false;
    bam(q(m, '[data-cdcbpcvb="1"]')); await tick(); await tick();
    bang('đang có người giữ thì hỏi, Thôi thì giữ', m.khung.querySelectorAll('[data-cdcbpcvs]').length, 3);
    m.g._dongY = true;
    bam(q(m, '[data-cdcbpcvb="1"]')); await tick(); await tick();
    bang('đồng ý thì bỏ', m.khung.querySelectorAll('[data-cdcbpcvs]').length, 2);
    bam(q(m, '[data-cdcbpcvn="1"]')); await tick();
    bam(luaChon(sheet(m), 'Content')); await tick();
    dung('nút ghi chức danh vừa chọn', chu(q(m, '[data-cdcbpcvn="1"]')).indexOf('Content') >= 0);
    m.g._chonNhieu = ['E:EMP-3'];
    bam(q(m, '[data-cdcbpthemng]')); await tick(); await tick();
    dung('người bộ phận khác chuyển sang thì chưa chọn chức danh', chu(q(m, '[data-cdcbpcvn="4"]')).indexOf('Chưa chọn chức danh') >= 0);
    bam(m.chan.querySelectorAll('[data-cdcbpluu]')[0]); await tick(); await tick(); await tick(); await tick();
    var g = goiCua(m, 'vagabond.bo_phan_ns.luu'), cv = JSON.parse(g[0].ts.chuc_danh);
    bang('danh mục gốc và mới', [cv.goc, cv.ds], [['Thiết kế', 'Chụp ảnh'], [{ cu: 'Thiết kế', ten: 'Designer' }, { cu: '', ten: 'Content' }]]);
    bang('đúng người vừa đổi', cv.nguoi, { 'E:EMP-1': 'Designer', 'E:EMP-2': 'Content', 'E:EMP-4': '', 'E:EMP-3': '' });
    /* Bộ phận đã lưu mà bước người phụ trách lỗi: bấm Lưu lại phải theo danh mục máy chủ vừa trả. */
    bam(m.chan.querySelectorAll('[data-cdcbpluu]')[0]); await tick(); await tick(); await tick(); await tick();
    cv = JSON.parse(goiCua(m, 'vagabond.bo_phan_ns.luu')[1].ts.chuc_danh);
    bang('lưu lại theo số vừa trả', [LUU_XONG, cv.goc, cv.ds.map(function (x) { return x.cu; }), cv.nguoi], [2, ['Designer', 'Content'], ['Designer', 'Content'], {}]);
  });

  await ca('v997 bộ phận đã lưu mà đọc lại Cài đặt lỗi mạng: bấm Lưu lại gửi đúng mã và danh mục máy chủ vừa trả, lưu xong (Codex #935)', async function () {
    var BP = { bo_phan: [{ ma: 'BP1 - TV', ten: 'Tiếp thị', dung: 1, so_nguoi: 1, chuc_danh: ['Thiết kế'] }],
      nguoi: [{ k: 'E:EMP-1', ten: 'Nhân Viên A', bo_phan: 'BP1 - TV', ten_bo_phan: 'Tiếp thị', loai: 'nv', chuc_danh: 'Thiết kế' }] };
    TRA_THEO = { 'vagabond.cham_cong.cai_dat_xem': CD6(), 'vagabond.cham_cong.cai_dat_luu': { phien_ban: 9 }, 'vagabond.cham_cong.ds_nguoi': [],
      'vagabond.bo_phan_ns.ds': BP, 'vagabond.bo_phan_ns.luu': function () {
        var s = JSON.parse(JSON.stringify(BP)); s.bo_phan[0].ma = 'BP9 - TV'; s.bo_phan[0].chuc_danh = ['Thiết kế', 'Content']; s.nguoi[0].bo_phan = 'BP9 - TV';
        return Object.assign(s, { ma: 'BP9 - TV', them: 0, bo: 0, doi_chuc_danh: 0 }); } };
    var m = dungMoi(['Accounts Manager']);
    m.g.go(m.g.scrCdCc); await tick();
    bam(q(m, '[data-cdcnhom="bp"]')); await tick(); await tick();
    bam(q(m, '[data-cdcbp="BP1 - TV"]')); await tick();
    m.g._traLoi = ['Content'];
    bam(q(m, '[data-cdcbpcvt]')); await tick(); await tick();
    TRA_THEO['vagabond.cham_cong.cai_dat_xem'] = new Error('mất mạng');
    bam(m.chan.querySelectorAll('[data-cdcbpluu]')[0]); await tick(); await tick(); await tick(); await tick();
    bang('chưa ghi người phụ trách', goiCua(m, 'vagabond.cham_cong.cai_dat_luu').length, 0);
    TRA_THEO['vagabond.cham_cong.cai_dat_xem'] = CD6();
    bam(m.chan.querySelectorAll('[data-cdcbpluu]')[0]); await tick(); await tick(); await tick(); await tick();
    var g = goiCua(m, 'vagabond.bo_phan_ns.luu'), cv = JSON.parse(g[1].ts.chuc_danh);
    bang('lần hai theo bản đã lưu', [g[1].ts.ma, cv.goc, cv.ds], ['BP9 - TV', ['Thiết kế', 'Content'], [{ cu: 'Thiết kế', ten: 'Thiết kế' }, { cu: 'Content', ten: 'Content' }]]);
    bang('ghi được người phụ trách', goiCua(m, 'vagabond.cham_cong.cai_dat_luu').length, 1);
  });

  await ca('v999 đổi tên chức danh, thêm lại đúng tên cũ rồi chọn lại cho người đang giữ: phải gửi lựa chọn đó; người không đụng tới đi theo tên mới (Codex #935)', async function () {
    var BP = { bo_phan: [{ ma: 'BP1 - TV', ten: 'Tiếp thị', dung: 1, so_nguoi: 3, chuc_danh: ['Thiết kế', 'Chụp ảnh'] }],
      nguoi: ['1', '2', '3'].map(function (i) { return { k: 'E:EMP-' + i, ten: 'Nhân Viên ' + i, bo_phan: 'BP1 - TV', ten_bo_phan: 'Tiếp thị', loai: 'nv', chuc_danh: i === '3' ? 'Chụp ảnh' : 'Thiết kế' }; }) };
    TRA_THEO = { 'vagabond.cham_cong.cai_dat_xem': CD6(), 'vagabond.cham_cong.cai_dat_luu': { phien_ban: 9 }, 'vagabond.cham_cong.ds_nguoi': [],
      'vagabond.bo_phan_ns.ds': BP, 'vagabond.bo_phan_ns.luu': Object.assign({}, BP, { ma: 'BP1 - TV', them: 0, bo: 0, doi_chuc_danh: 0 }) };
    var m = dungMoi(['Accounts Manager']);
    m.g.go(m.g.scrCdCc); await tick();
    bam(q(m, '[data-cdcnhom="bp"]')); await tick(); await tick();
    bam(q(m, '[data-cdcbp="BP1 - TV"]')); await tick();
    m.g._traLoi = ['Hoạ sĩ']; bam(q(m, '[data-cdcbpcvs="0"]')); await tick(); await tick();
    m.g._traLoi = ['Thiết kế']; bam(q(m, '[data-cdcbpcvt]')); await tick(); await tick();
    bam(q(m, '[data-cdcbpcvn="0"]')); await tick(); bam(luaChon(sheet(m), 'Thiết kế')); await tick();
    bam(m.chan.querySelectorAll('[data-cdcbpluu]')[0]); await tick(); await tick(); await tick(); await tick();
    var ng = JSON.parse(goiCua(m, 'vagabond.bo_phan_ns.luu')[0].ts.chuc_danh).nguoi;
    bang('đúng như màn hiện', ng, { 'E:EMP-1': 'Thiết kế', 'E:EMP-2': 'Hoạ sĩ' });
  });

  await ca('v1001 người đang có chức danh từ trước mà bộ phận chưa khai chức danh đó: chỉ bấm Lưu thì giữ nguyên, màn ghi đúng chức danh đang có; chọn chức danh khác thì mới đổi (Codex #935)', async function () {
    for (var dm of [[], ['Chụp ảnh']]) {
      var BP = { bo_phan: [{ ma: 'BP1 - TV', ten: 'Tiếp thị', dung: 1, so_nguoi: 2, chuc_danh: dm }],
        nguoi: ['1', '2'].map(function (i) { return { k: 'E:EMP-' + i, ten: 'Nhân Viên ' + i, bo_phan: 'BP1 - TV', ten_bo_phan: 'Tiếp thị', loai: 'nv', chuc_danh: 'Thiết kế' }; }) };
      TRA_THEO = { 'vagabond.cham_cong.cai_dat_xem': CD6(), 'vagabond.cham_cong.cai_dat_luu': { phien_ban: 9 }, 'vagabond.cham_cong.ds_nguoi': [],
        'vagabond.bo_phan_ns.ds': BP, 'vagabond.bo_phan_ns.luu': Object.assign({}, BP, { ma: 'BP1 - TV', them: 0, bo: 0, doi_chuc_danh: 0 }) };
      var m = dungMoi(['Accounts Manager']);
      m.g.go(m.g.scrCdCc); await tick();
      bam(q(m, '[data-cdcnhom="bp"]')); await tick(); await tick();
      bam(q(m, '[data-cdcbp="BP1 - TV"]')); await tick();
      dung('thấy chức danh đang có', chu(m.khung).indexOf('Thiết kế') >= 0);
      if (dm.length) { bam(q(m, '[data-cdcbpcvn="0"]')); await tick(); bam(luaChon(sheet(m), 'Chụp ảnh')); await tick(); }
      bam(m.chan.querySelectorAll('[data-cdcbpluu]')[0]); await tick(); await tick(); await tick(); await tick();
      bang('chỉ gửi người vừa chọn', JSON.parse(goiCua(m, 'vagabond.bo_phan_ns.luu')[0].ts.chuc_danh).nguoi, dm.length ? { 'E:EMP-1': 'Chụp ảnh' } : {});
    }
  });

  /* ---------- v1022 bấm lệch thì hỏi một câu (anh Việt chọn cả 4 màn 24/12/2026) ---------- */
  function KQ18(them) {
    return Object.assign({ co_ho_so: 1, dong_y: { anh: 0, vi_tri: 0, thiet_bi: 1 }, nut: { viec: 'ra', chu: 'Ra ca' }, bay_gio: '2026-12-01 20:05', kiem: 'wifi',
      ca: { ma: 'L1', ten_ca: 'Ca Sáng', gio: '08:00 - 17:00', ten_ngay: 'Hôm nay', diem: 'Điểm Mẫu', vao: '07:56' }, chup_anh: 0, dk: [], gan_day: [],
      hoi: { k: 'ra', ma: 'L1', ten: 'Ca Sáng', het: '17:00', con: -185, tc: 1 } }, them || {});
  }
  async function mo18(them) {
    TRA_THEO = { 'vagabond.cham_cong.cua_toi': KQ18(them), 'vagabond.cham_cong.cham': { ok: 1, loai: 'Ra ca', luc: '20:05', them: 'Đã gửi tăng ca 3 giờ, chờ người phụ trách duyệt.' } };
    var m = dungMoi([]);
    await m.g.scrCc(); await tick();
    m.cham = function () { return goiCua(m, 'vagabond.cham_cong.cham'); };
    m.bamCham = async function () { bam(q(m, '[data-cccham]')); await tick(); };
    m.chon = async function (k) { bam(sheet(m).querySelectorAll('[data-ccy="' + k + '"]')[0]); await tick(); await tick(); await tick(); };
    return m;
  }

  await ca('v1022 ở lại làm thêm: màn nói cứ làm tiếp, lúc về bấm Ra ca thì hỏi một câu; chọn làm thêm thì chấm một lượt kèm câu trả lời và báo đã gửi tăng ca', async function () {
    var m = await mo18();
    var c = chu(m.khung);
    dung('câu trên nút', c.indexOf('Cứ làm tiếp, khi nào về thì bấm Ra ca một lần.') >= 0 && c.indexOf('Đang làm thêm 3 giờ 5 phút') >= 0);
    await m.bamCham();
    bang('chưa ghi gì trước khi chọn', m.cham().length, 0);
    dung('câu hỏi có số giờ', chu(sheet(m)).indexOf('Về bây giờ, có làm thêm 3 giờ') >= 0 && chu(sheet(m)).indexOf('bây giờ là 20:05') >= 0);
    await m.chon('lam_them');
    bang('một lượt, có câu trả lời', m.cham().map(function (x) { return x.ts.y; }), ['lam_them']);
    dung('biên nhận', m.toast.join(' ').indexOf('Đã gửi tăng ca 3 giờ') >= 0);
  });

  await ca('v1022, v1057 lúc nào hỏi: từ lúc hết ca (bật tăng ca thì từ 30 phút thêm câu làm thêm); còn hơn 5 phút của ca; trong 5 phút cuối thì chấm luôn; màn mở sẵn lâu vẫn tính đúng', async function () {
    var g = dungMoi([]).g;
    function h(con, tc, troi) { return g.ccCanHoi({ k: 'ra', con: con, tc: tc }, troi || 0); }
    bang('ra ca', [h(-29, 1), h(-30, 1), h(-90, 0), h(5, 1), h(6, 1), h(0, 1)], ['het', 'tre', 'het', '', 'som', '']);
    bang('màn mở từ 40 phút trước', [h(-10, 1, 40), h(30, 1, 40)], ['tre', 'het']);
    bang('vào ca', [g.ccCanHoi({ k: 'vao', sau: 60 }, 0), g.ccCanHoi({ k: 'vao', sau: 60 }, 60), g.ccCanHoi(null, 0)], ['', 'quen_vao', '']);
    bang('giờ theo máy chủ, qua nửa đêm', [g.ccGioNay('2026-12-01 20:05', 3.9), g.ccGioNay('2026-12-01 23:58:00', 5)], ['20:08', '00:03']);
    var m = await mo18({ hoi: { k: 'ra', ma: 'L1', ten: 'Ca Sáng', het: '17:00', con: 3, tc: 1 } });
    await m.bamCham(); await tick(); await tick();
    bang('còn 3 phút: không hỏi', m.cham().map(function (x) { return x.ts.y; }), ['']);
  });

  await ca('v1022 bấm Ra ca khi chưa hết ca: Bấm nhầm thì không ghi gì; Nghỉ giữa ca đi qua được dù còn việc của ca; Về sớm vẫn bị việc của ca chặn', async function () {
    var som = { k: 'ra', ma: 'L1', ten: 'Ca Sáng', het: '17:00', con: 300, tc: 1 };
    var m = await mo18({ hoi: som });
    await m.bamCham(); await m.chon('nham');
    bang('nhầm: không ghi', m.cham().length, 0);
    var viec = { ds: [{ ma: 'a', ten: 'Việc a', han: '', bang_chung: '', tt: 'Chưa làm', k: 'chua', chu: 'Chưa làm', mau: 'y', ai_xong: '', ly_do: '', chan_ra: 1, duoc_xong: 1, chung: 1 }], xong: 0, tong: 1, con_chan: 1, cau_chan: 'Còn 1 việc của ca chưa xong: Việc a.', chan_bat: 1 };
    m = await mo18({ hoi: som, viec: viec });
    await m.bamCham(); await m.chon('nghi');
    bang('nghỉ', m.cham().map(function (x) { return x.ts.y; }), ['nghi']);
    m = await mo18({ hoi: som, viec: viec });
    await m.bamCham(); await m.chon('ve_som');
    bang('về sớm còn việc', m.cham().length, 0);
  });

  await ca('v1022 có ảnh: chọn xong câu trả lời thì máy ảnh mở NGAY trong lượt bấm đó (iPhone chặn mở máy ảnh ngoài lượt bấm)', async function () {
    var m = await mo18({ chup_anh: 1, dong_y: { anh: 1, vi_tri: 1, thiet_bi: 1 } });
    await m.bamCham();
    var gia = dungMayAnh(m);
    m.g._dangBam = true; bam(sheet(m).querySelectorAll('[data-ccy="lam_them"]')[0]); m.g._dangBam = false;
    bang('máy ảnh', gia.nhat, ['may_anh_trong_bam']);
  });

  await ca('v1022, v1057 quên bấm: thẻ đầu màn chỉ báo thiếu giờ, không có nút hay ô chọn giờ; đang về mà lúc đến quên bấm thì gửi quen_vao', async function () {
    var m = await mo18({ thieu: { ma: 'L0', dau: 'ra', ten_ngay: 'Hôm qua', ten_ca: 'Ca Sáng', co: '08:01' }, hoi: null });
    var the = q(m, '[data-ccthieu]');
    dung('câu báo', chu(the).indexOf('Hôm qua chưa bấm Ra ca') >= 0 && chu(the).indexOf('Không chọn lại giờ được') >= 0);
    bang('không có nút, ô chọn giờ', [the.querySelectorAll('button').length, the.querySelectorAll('input').length], [0, 0]);
    m = await mo18({ nut: { viec: 'vao', chu: 'Vào ca' }, hoi: { k: 'vao', ten: 'Ca Sáng', bd: '08:00', sau: -200 } });
    await m.bamCham(); await m.chon('quen_vao');
    bang('đang về', m.cham().map(function (x) { return x.ts.y; }), ['quen_vao']);
    m = await mo18({ nut: { viec: 'vao', chu: 'Vào ca' }, hoi: { k: 'vao', ten: 'Ca Sáng', bd: '08:00', sau: -200 } });
    await m.bamCham(); await m.chon('thuong');
    bang('mới đến', m.cham().map(function (x) { return x.ts.y; }), ['']);
  });

  await ca('v1022, v1345 Cài đặt bộ phận: bật Chấm công bằng 4G, Chỉ tính giờ trong ca thì lưu đúng ô đó', async function () {
    var BP = { bo_phan: [{ ma: 'BP1 - TV', ten: 'Giao hàng', dung: 1, so_nguoi: 0, chuc_danh: [] }], nguoi: [] };
    TRA_THEO = { 'vagabond.cham_cong.cai_dat_xem': CD6(), 'vagabond.cham_cong.cai_dat_luu': { phien_ban: 9 }, 'vagabond.cham_cong.ds_nguoi': [],
      'vagabond.bo_phan_ns.ds': BP, 'vagabond.bo_phan_ns.luu': Object.assign({}, BP, { ma: 'BP1 - TV', them: 0, bo: 0, doi_chuc_danh: 0 }) };
    var m = dungMoi(['Accounts Manager']);
    m.g.go(m.g.scrCdCc); await tick();
    bam(q(m, '[data-cdcnhom="bp"]')); await tick(); await tick();
    bam(q(m, '[data-cdcbp="BP1 - TV"]')); await tick();
    bam(q(m, '[data-cdcb="cham_4g"]')); await tick();
    bam(q(m, '[data-cdcb="khong_tang_ca"]')); await tick();
    bam(m.chan.querySelectorAll('[data-cdcbpluu]')[0]); await tick(); await tick(); await tick(); await tick();
    var g = goiCua(m, 'vagabond.cham_cong.cai_dat_luu')[0], du = typeof g.ts.du_lieu === 'string' ? JSON.parse(g.ts.du_lieu) : g.ts.du_lieu;
    bang('ô 4G', du.bo_phan['BP1 - TV'].cham_4g, 1);
    bang('ô không tăng ca', du.bo_phan['BP1 - TV'].khong_tang_ca, 1);
  });

  console.log('\n  v703 Chấm công: ' + ket.dat + ' ca dat, ' + ket.hong + ' ca hong');
  process.exit(ket.hong ? 1 : 0);
})();
