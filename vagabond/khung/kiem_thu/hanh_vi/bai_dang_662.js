/* Ca kiểm HÀNH VI v662: Bài đăng mạng xã hội (75-bai-dang.js).
 *
 * Nạp THẬT 75-bai-dang.js cùng các hàm nền nó dùng vào DOM giả (khuôn của
 * zalo_kb_621.js). Máy chủ giả trả đúng hình dạng vagabond/bai_dang.py và ghi
 * lại lời gọi; luật trạng thái, khoá, bảng Kiểm chạy thật ở thu_bai_dang_662.py.
 * Mỗi ca bấm đúng chuỗi thao tác của Marketing, không gọi hàm nội bộ "cho chắc".
 *
 * Chạy:  node vagabond/khung/kiem_thu/hanh_vi/bai_dang_662.js
 */
'use strict';

var fs = require('fs');
var path = require('path');
var vm = require('vm');
var dg = require('./dom_gia.js');

var GOC = path.resolve(__dirname, '..', '..', '..', '..');
var BEP = path.join(GOC, 'vagabond', 'public', 'js', 'bep');
function doc(t) { return fs.readFileSync(path.join(BEP, t), 'utf8'); }
var NEN = doc('00-nen.js'), POS = doc('09-tinh-tien-quay.js'), KM = doc('13-khuyen-mai.js'), KHO = doc('03-kho-chung-tu.js'), CRM = doc('58-crm.js');
var MAN = doc('75-bai-dang.js');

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
var HAM = ['h', 'money'].map(function (t) { return layHam(NEN, t); })
  .concat([layHam(POS, 'posChipNut'), layHam(KM, 'kmHangChip'), layHam(KHO, 'errMsg')])
  .concat(['crmTrong', 'crmMoSheet', 'crmCongTac', 'crmDatCongTac'].map(function (t) { return layHam(CRM, t); })).join('\n');

var P = 'vagabond.bai_dang.';

function the(name, gio, tt, kenh, them) {
  var b = { name: name, tieu_de: 'Bài ' + name, trang_thai: tt, gio: gio, ngay: '2026-11-17', luc: '2026-11-17 ' + gio, anh: '/f/' + name + '.jpg', kieu: 'Bài đăng',
    kenh: kenh.map(function (k) { return { k: k, tt: '' }; }) };
  Object.keys(them || {}).forEach(function (k) { b[k] = them[k]; });
  return b;
}
function lichMau() {
  var ngay = ['16', '17', '18', '19', '20', '21', '22'].map(function (d) { return { ngay: '2026-11-' + d, hom_nay: false, da_qua: false, bai: [] }; });
  ngay[1].bai = [the('BD-1', '07:30', 'Chờ duyệt', ['fb', 'ig', 'th', 'zl']), the('BD-2', '08:30', 'Nháp', ['ig', 'th'], { trung: 'Instagram cách bài 07:30 1 giờ' }),
    the('BD-3', '19:00', 'Đã hẹn giờ', ['fb', 'zl'])];
  ngay[1].trong = ['11:30'];
  return { xem: 'tuan', moc: '2026-11-17', hom_nay: '2026-11-15', gio_nay: '20:00', loc_kenh: [], duyet: true, gio_vang: ['07:30', '11:30', '19:30'],
    viec: { cho_duyet: 2, dang_tay: 1, chua_gio: 0, dem: { '': 9, chua_gio: 0, 'Chờ duyệt': 2, 'Chờ đăng tay': 1, 'Đã hẹn giờ': 3, 'Đã đăng': 3, 'Nháp': 0 } },
    ky_chu: '16/11 - 22/11/2026', ngay: ngay };
}
function baiMau(them) {
  var b = { name: 'BD-1', tieu_de: 'Croissant', trang_thai: 'Nháp', kieu: 'Bài đăng', y_chinh: 'Croissant ra lò', kenh_chon: ['fb', 'th'],
    hen_luc: '2026-11-17 07:30', ban_luu: 5, sua: true, luu_luc: '20:41', duyet_luc: '',
    anh: [{ ten: 'a1', url: '/f/1.jpg', rong: 1080, cao: 1080, khung: '1:1' }, { ten: 'a2', url: '/f/2.jpg', rong: 1080, cao: 1350, khung: '4:5' }],
    ban: { fb: { chu: 'Bánh fb', tieu_de: '', ai: 1 }, th: { chu: 'Bánh th', tieu_de: '', ai: 1 } },
    cho_kenh: { fb: [{ ten: 'a1', url: '/f/1.jpg', khung: '1:1', cat: false }, { ten: 'a2', url: '/f/2.jpg', khung: '1:1', cat: true }],
      th: [{ ten: 'a1', url: '/f/1.jpg', khung: '4:5', cat: true }, { ten: 'a2', url: '/f/2.jpg', khung: '4:5', cat: false }] },
    kenh: [], kiem: [{ muc: 'ok', chu: 'Đủ ảnh và chữ cho 2 kênh' }] };
  Object.keys(them || {}).forEach(function (k) { b[k] = them[k]; });
  return { bai: b, duyet: true, gio_vang: ['07:30', '11:30', '19:30'] };
}

function dungMoi(vai, traLoi) {
  var tai = dg.taiLieuGia();
  var goc = new dg.ElementGia('div');
  goc.parentNode = tai.body; tai.body.children.push(goc);
  var goi = [], toastDs = [], hoi = [];
  var that = {
    document: tai, console: console, Math: Math, JSON: JSON, String: String, Array: Array, Object: Object, RegExp: RegExp, Promise: Promise,
    Number: Number, Date: Date, setTimeout: setTimeout, clearTimeout: clearTimeout, isNaN: isNaN, parseInt: parseInt, navigator: {},
    S: { roles: vai, stack: [1, 2], chuaLuu: '' }, frappe: { csrf_token: 'x' },
    hasRole: function (r) { return vai.indexOf(r) >= 0; },
    frame: function (t, html, opt) {
      opt = opt || {};
      goc.innerHTML = '<div class="vb" id="vgbBody">' + html + '</div>' + (opt.footer ? '<div class="vf">' + opt.footer + '</div>' : '') +
        (opt.action ? '<button id="vgbAct">' + opt.action + '</button>' : '');
      that._t = t;
      return goc.querySelector('#vgbBody');
    },
    go: function (fn) { return fn(); },
    back: function () { that._lui = (that._lui || 0) + 1; },
    busy: function () {},
    vgbBoChuaLuu: function () { that.S.chuaLuu = ''; },
    toast: function (m) { toastDs.push(m); },
    confirmSheet: function (t, m) { hoi.push(t + '|' + m); return Promise.resolve(that._dongY !== false); },
    /* Hộp nhập chữ giả: chạy đúng hàm kiem của màn như hộp thật; người dùng "dán" that._link. */
    hoiChu: function (t, m, md, o) {
      hoi.push(t + '|' + m + '|' + ((o || {}).nut || ''));
      if (that._dongY === false) return Promise.resolve(null);
      var v = that._link || '';
      var sai = o && o.kiem ? o.kiem(v) : '';
      if (sai) { that._loiHop = sai; return Promise.resolve(null); }
      return Promise.resolve(v);
    },
    api: function (duong, ts) {
      goi.push({ duong: duong, ts: ts });
      var f = (traLoi || {})[duong.replace(P, '')];
      if (typeof f === 'function') { try { return Promise.resolve(f(ts)); } catch (e) { return Promise.reject(e); } }
      if (f !== undefined) return Promise.resolve(JSON.parse(JSON.stringify(f)));
      return Promise.resolve(duong.indexOf('lich') >= 0 ? lichMau() : baiMau());
    }
  };
  that.window = that;
  require('./loc_gon_that.js')(that);
  require('./quyen_vao_gia.cjs')(that);
  vm.runInNewContext(HAM, that, { filename: 'ham-nen.js' });
  vm.runInNewContext(MAN, that, { filename: '75-bai-dang.js' });
  return { g: that, tai: tai, goc: goc, goi: goi, toast: toastDs, hoi: hoi };
}

var ket = { dat: 0, hong: 0 };
function dung(mo, dk) { if (!dk) throw new Error(mo); }
function bang(mo, a, b) { var x = JSON.stringify(a), y = JSON.stringify(b); if (x !== y) throw new Error(mo + ': duoc ' + x + ', mong ' + y); }
function cho(ms) { return new Promise(function (r) { setTimeout(r, ms); }); }
async function choDen(dk) { for (var i = 0; i < 150 && !dk(); i++) await cho(10); }
async function ca(ten, ham) {
  try { await ham(); ket.dat++; console.log('  DAT   ' + ten); }
  catch (e) { ket.hong++; console.log('  HONG  ' + ten + '\n        ' + e.message); }
}
function chu(el) { var s = el._chu || ''; (el.children || []).forEach(function (c) { s += chu(c); }); return s; }
function sheet(m) { var ds = m.tai.body.children; return ds.length > 1 ? ds[ds.length - 1] : null; }
function bam(m, el) { if (!el) throw new Error('khong co nut de bam'); el.dispatchEvent(dg.suKien('click', {}, el)); }
function go(m, el, gt) { el.value = gt; el.dispatchEvent(dg.suKien('input', {}, el)); }
function goiTen(m, t) { return m.goi.filter(function (x) { return x.duong === P + t; }); }
function mot(el, chon) { return el.querySelectorAll(chon)[0]; }
/* DOM giả không hiểu bộ chọn ghép: tìm theo bộ chọn rồi lọc theo thuộc tính. */
function motCo(el, chon, ten, gt) { return el.querySelectorAll(chon).filter(function (x) { return x.getAttribute(ten) === gt; })[0]; }
var MKT = ['Marketing'];

(async function () {
  console.log('v662 Bài đăng mạng xã hội');

  await ca('lịch tuần: ba thẻ của ngày chọn theo giờ, khung giờ vàng trống máy chủ trả (11:30) xếp đúng giữa; thẻ trùng ghi câu đỏ', async function () {
    var m = dungMoi(MKT);
    m.g.BD.ngay = '2026-11-17';
    await m.g.scrBaiDang();
    bang('tiêu đề', m.g._t, 'Bài đăng mạng xã hội');
    var dong = m.goc.querySelectorAll('[data-bdbai],[data-bdtrong]').map(function (x) { return x.getAttribute('data-bdbai') || x.getAttribute('data-bdtrong'); });
    bang('thứ tự theo giờ', dong, ['BD-1', 'BD-2', '2026-11-17 11:30', 'BD-3']);
    dung('câu trùng', chu(mot(m.goc, '[data-bdbai="BD-2"]')).indexOf('Instagram cách bài 07:30 1 giờ') >= 0);
    bang('dải chip: Chờ duyệt 2, Chờ đăng tay 1', ['Chờ duyệt', 'Chờ đăng tay'].map(function (k) { return chu(mot(m.goc, '[data-bdviec="' + k + '"]')); }), ['Chờ duyệt2', 'Chờ đăng tay1']);
    bang('hỏi lịch một lần', goiTen(m, 'lich').length, 1);
  });

  await ca('chạm khung giờ vàng trống: tạo bài đúng giờ đó rồi mở màn soạn của bài vừa tạo', async function () {
    var m = dungMoi(MKT, { tao: baiMau({ name: 'BD-9', hen_luc: '2026-11-17 11:30', anh: [], ban: {}, cho_kenh: {} }) });
    m.g.BD.ngay = '2026-11-17';
    await m.g.scrBaiDang();
    bam(m, mot(m.goc, '[data-bdtrong]'));
    await choDen(function () { return m.g._t === 'Bài đăng'; });
    bang('tạo đúng giờ', goiTen(m, 'tao')[0].ts, { hen_luc: '2026-11-17 11:30' });
    dung('ô tải ảnh lớn khi chưa có ảnh', chu(m.goc).indexOf('Tải ảnh designer lên') >= 0);
    dung('chưa có ảnh thì không có khay ảnh', m.goc.querySelectorAll('[data-bdanh]').length === 0);
  });

  await ca('đổi Tháng, chạm một ngày: về Tuần đúng tuần đó; lọc kênh Facebook gửi kenh=fb; Mọi kênh bỏ lọc', async function () {
    var m = dungMoi(MKT, { lich: function (ts) { var d = lichMau(); if (ts.xem === 'thang') { d.xem = 'thang'; d.thang = [null, { ngay: '2026-11-02', bai: [] }]; d.ky_chu = 'Tháng 11/2026'; } return d; } });
    await m.g.scrBaiDang();
    bam(m, mot(m.goc, '[data-bdxem="thang"]'));
    await choDen(function () { return !!mot(m.goc, '[data-bdngay="2026-11-02"]'); });
    bang('xem tháng', goiTen(m, 'lich')[1].ts.xem, 'thang');
    dung('có ô ngày 2', !!mot(m.goc, '[data-bdngay="2026-11-02"]'));
    bam(m, mot(m.goc, '[data-bdngay="2026-11-02"]'));
    await choDen(function () { return goiTen(m, 'lich').length === 3 && !!mot(m.goc, '[data-bdngay="2026-11-16"]'); });
    bang('về tuần đúng mốc', [goiTen(m, 'lich')[2].ts.xem, goiTen(m, 'lich')[2].ts.moc], ['tuan', '2026-11-02']);
    bam(m, mot(m.goc, '[data-bdlockenh="fb"]'));
    await choDen(function () { return !!mot(m.goc, '[data-bdlockenh=""]'); });
    bang('lọc Facebook', goiTen(m, 'lich')[3].ts.kenh, 'fb');
    bam(m, mot(m.goc, '[data-bdlockenh=""]'));
    await choDen(function () { return goiTen(m, 'lich').length === 5; });
    bang('bỏ lọc', goiTen(m, 'lich')[4].ts.kenh, '');
  });

  await ca('màn soạn: khay ảnh đánh số, ba dòng thuộc tính, AI soạn chữ, xem trước từng kênh; kênh chỉ chọn ở MỘT chỗ', async function () {
    var m = dungMoi(MKT);
    await m.g.scrBaiDangSoan('BD-1');
    bang('hai ảnh', m.goc.querySelectorAll('[data-bdanh]').length, 2);
    dung('ba dòng thuộc tính', !!mot(m.goc, '[data-bdkieu]') && !!mot(m.goc, '[data-bdgio]') && !!mot(m.goc, '[data-bdchonkenh]'));
    bang('xem trước đúng kênh đã chọn', m.goc.querySelectorAll('[data-bdthe]').map(function (x) { return x.getAttribute('data-bdthe'); }), ['fb', 'th']);
    bang('không có hàng chip kênh thứ hai', m.goc.querySelectorAll('[data-bdkenh],[data-bdtab]').length, 0);
    dung('Threads ghi ảnh cắt tự động 4:5', chu(mot(m.goc, '[data-bdthe="th"]')).indexOf('Ảnh cắt tự động 4:5') >= 0);
    dung('Facebook ghi lưới dự kiến', chu(mot(m.goc, '[data-bdthe="fb"]')).indexOf('Facebook tự xếp theo ảnh đầu') >= 0);
    dung('nút duyệt nói rõ việc', chu(mot(m.goc, '.vf')).indexOf('Duyệt · hẹn T3 17/11 · 07:30 · 2 kênh') >= 0);
  });

  await ca('còn lỗi đỏ: nút Duyệt khoá và ghi số lỗi; bấm nút sửa Threads cuộn tới ô chữ Threads', async function () {
    var m = dungMoi(MKT, { xem: baiMau({ kiem: [{ muc: 'chan', chu: 'Threads dài 519/500 ký tự', nut: ['chu:th', 'Rút gọn'] }] }) });
    await m.g.scrBaiDangSoan('BD-1');
    var n = mot(m.goc, '[data-bdduyet]');
    dung('khoá', n.hasAttribute('disabled'));
    dung('ghi số lỗi', chu(n).indexOf('Còn 1 lỗi đỏ') >= 0);
    var cuon = 0; mot(m.goc, '[data-bdthe="th"]').scrollIntoView = function () { cuon++; };
    bam(m, mot(m.goc, '[data-bdsua="chu:th"]'));
    bang('cuộn tới Threads', cuon, 1);
  });

  await ca('tự lưu: gõ hai lần nhanh chỉ lưu MỘT lượt, gửi đúng số lần lưu đang thấy, gộp cả hai ô; lưu xong bỏ câu hỏi rời màn', async function () {
    var m = dungMoi(MKT, { luu: function (ts) { var d = baiMau({ ban_luu: 6 }); return d; } });
    await m.g.scrBaiDangSoan('BD-1');
    go(m, mot(m.goc, '[data-bdchu="th"]'), 'Chữ Threads mới');
    go(m, mot(m.goc, '#bdY'), 'Ý chính mới');
    dung('đang lưu dở thì có câu hỏi rời màn', !!m.g.S.chuaLuu);
    bang('chưa gọi ngay', goiTen(m, 'luu').length, 0);
    await cho(950);
    await choDen(function () { return goiTen(m, 'luu').length === 1; });
    var l = goiTen(m, 'luu');
    bang('một lượt', l.length, 1);
    bang('số lần lưu', l[0].ts.ban_luu, 5);
    bang('gộp hai ô', JSON.parse(l[0].ts.thay), { ban: { th: { chu: 'Chữ Threads mới' } }, y_chinh: 'Ý chính mới' });
    await choDen(function () { return !m.g.S.chuaLuu; });
    bang('bỏ câu hỏi rời màn', m.g.S.chuaLuu, '');
    bang('lượt sau gửi số mới', m.g.BD.ban, 6);
  });

  await ca('tự lưu bị máy khác sửa trước (xung đột): báo và vẽ lại bản mới, không gửi lại chữ cũ', async function () {
    var m = dungMoi(MKT, { luu: function () { var d = baiMau({ ban_luu: 9, y_chinh: 'Bản máy khác' }); d.xung_dot = 1; return d; } });
    await m.g.scrBaiDangSoan('BD-1');
    go(m, mot(m.goc, '#bdY'), 'chữ của tôi');
    await cho(950);
    await choDen(function () { return m.toast.length > 0; });
    dung('báo xung đột', m.toast[0].indexOf('đã nạp bản mới nhất') >= 0);
    bang('vẽ lại bản mới', mot(m.goc, '#bdY').value, 'Bản máy khác');
    await cho(950);
    bang('không gửi lại chữ cũ', goiTen(m, 'luu').length, 1);
  });

  await ca('đã rời màn soạn rồi lượt lưu mới trả về (kể cả xung đột): KHÔNG kéo người dùng quay lại bài cũ', async function () {
    var m = dungMoi(MKT, { luu: function () { var d = baiMau({ ban_luu: 9 }); d.xung_dot = 1; return d; } });
    await m.g.scrBaiDangSoan('BD-1');
    go(m, mot(m.goc, '#bdY'), 'gõ dở');
    await m.g.scrBaiDang();
    await cho(950);
    await choDen(function () { return goiTen(m, 'luu').length === 1; });
    await cho(30);
    bang('vẫn ở lịch', m.g._t, 'Bài đăng mạng xã hội');
    dung('không có màn soạn', !mot(m.goc, '[data-bdman]'));
  });

  await ca('đổi Tuần sang Tháng liên tiếp: lượt trả lời cũ đến muộn KHÔNG vẽ đè lượt mới', async function () {
    var tre = [];
    var m = dungMoi(MKT, { lich: function (ts) {
      var d = lichMau();
      if (ts.xem === 'thang') { d.xem = 'thang'; d.thang = [{ ngay: '2026-11-02', bai: [] }]; d.ky_chu = 'Tháng 11/2026'; return d; }
      return new Promise(function (r) { tre.push(function () { r(d); }); });
    } });
    var dau = m.g.scrBaiDang();
    m.g.BD.xem = 'thang';
    await m.g.scrBaiDang();
    dung('đang ở tháng', !!mot(m.goc, '[data-bdngay="2026-11-02"]'));
    tre.forEach(function (f) { f(); });
    await dau; await cho(20);
    dung('lượt tuần trễ không vẽ đè', !!mot(m.goc, '[data-bdngay="2026-11-02"]') && !mot(m.goc, '[data-bdbai]'));
  });

  await ca('Duyệt có điều cần để ý: hỏi lại kèm từng điều; đồng ý thì gửi lần hai với đã đọc; không đồng ý thì không gửi lần hai', async function () {
    var lan = 0;
    var m = dungMoi(MKT, { duyet: function (ts) { lan++; var d = baiMau(); if (!ts.da_doc_nhac) { d.can_doc_nhac = ['Ảnh này đã đăng trong bài "Mekong" ngày 03/11']; return d; } d.bai.trang_thai = 'Chờ đăng tay'; d.bai.sua = false; d.bai.kenh = [{ k: 'fb', tt: 'Chờ đăng tay' }, { k: 'th', tt: 'Chờ đăng tay' }]; return d; } });
    await m.g.scrBaiDangSoan('BD-1');
    bam(m, mot(m.goc, '[data-bdduyet]'));
    await choDen(function () { return lan === 2; });
    dung('hỏi kèm điều nhắc', m.hoi[0].indexOf('Mekong') >= 0);
    bang('lần hai có đã đọc', goiTen(m, 'duyet')[1].ts.da_doc_nhac, 1);
    await choDen(function () { return !!mot(m.goc, '[data-bdmotay]'); });
    bang('hai kênh đăng tay', m.goc.querySelectorAll('[data-bdmotay]').length, 2);
    var x = dungMoi(MKT, { duyet: function () { var d = baiMau(); d.can_doc_nhac = ['nhắc']; return d; } });
    x.g._dongY = false;
    await x.g.scrBaiDangSoan('BD-1');
    bam(x, mot(x.goc, '[data-bdduyet]'));
    await cho(50);
    bang('không đồng ý thì một lượt', goiTen(x, 'duyet').length, 1);
  });

  await ca('Đã đăng: hỏi lại đúng tên kênh rồi mới ghi; không đồng ý thì không gọi máy chủ', async function () {
    var dl = baiMau({ trang_thai: 'Chờ đăng tay', sua: false, kenh: [{ k: 'fb', tt: 'Đã đăng', luc: '09:12', link: 'https://fb.com/1' }, { k: 'th', tt: 'Chờ đăng tay' }] });
    var m = dungMoi(MKT, { xem: dl });
    await m.g.scrBaiDangSoan('BD-1');
    dung('không còn nút Trả về nháp khi đã có kênh lên', !mot(m.goc, '[data-bdtrave]'));
    bang('chỉ Threads còn nút', m.goc.querySelectorAll('[data-bddadang]').map(function (x) { return x.getAttribute('data-bddadang'); }), ['th']);
    m.g._dongY = false;
    bam(m, mot(m.goc, '[data-bddadang="th"]'));
    await cho(30);
    bang('không ghi', goiTen(m, 'da_dang').length, 0);
    m.g._dongY = true;
    bam(m, mot(m.goc, '[data-bddadang="th"]'));
    await choDen(function () { return goiTen(m, 'da_dang').length === 1; });
    dung('hỏi đúng kênh', m.hoi[m.hoi.length - 1].indexOf('Đã đăng Threads?') === 0);
    bang('gửi đúng kênh, chưa dán link', goiTen(m, 'da_dang')[0].ts, { ma: 'BD-1', kenh: 'th', link: '' });
  });

  await ca('Codex #572: Đã đăng có ô dán link và gửi link lên; link lạ bị giữ lại trong hộp; kênh đã đăng chưa có link có nút Thêm link', async function () {
    var dl = baiMau({ trang_thai: 'Chờ đăng tay', sua: false, kenh: [{ k: 'fb', tt: 'Đã đăng', luc: '09:12', link: '' }, { k: 'th', tt: 'Chờ đăng tay' }] });
    var m = dungMoi(MKT, { xem: dl, da_dang: dl });
    await m.g.scrBaiDangSoan('BD-1');
    m.g._link = 'javascript:alert(1)';
    bam(m, mot(m.goc, '[data-bddadang="th"]'));
    await cho(30);
    dung('link lạ: hộp báo lỗi', (m.g._loiHop || '').indexOf('https://') >= 0);
    bang('link lạ: không gọi máy chủ', goiTen(m, 'da_dang').length, 0);
    m.g._link = 'https://www.threads.net/@thevagabond.patisserie/post/1';
    bam(m, mot(m.goc, '[data-bddadang="th"]'));
    await choDen(function () { return goiTen(m, 'da_dang').length === 1; });
    bang('gửi link', goiTen(m, 'da_dang')[0].ts, { ma: 'BD-1', kenh: 'th', link: 'https://www.threads.net/@thevagabond.patisserie/post/1' });
    dung('nút trong hộp ghi đúng việc', m.hoi[m.hoi.length - 1].indexOf('|Đã đăng Threads') > 0);
    var n = mot(m.goc, '[data-bdthemlink="fb"]');
    dung('Facebook đã đăng chưa có link: có nút Thêm link', !!n);
    m.g._link = 'https://facebook.com/p/9';
    bam(m, n);
    await choDen(function () { return goiTen(m, 'da_dang').length === 2; });
    bang('thêm link Facebook', goiTen(m, 'da_dang')[1].ts, { ma: 'BD-1', kenh: 'fb', link: 'https://facebook.com/p/9' });
  });

  await ca('Codex #572: bài A lưu hỏng, chọn Rời đi bỏ thay đổi, mở bài B: KHÔNG ghi nội dung A vào B, lượt lưu của B chỉ có chữ B và đúng số lần lưu của B', async function () {
    var lan = 0;
    var m = dungMoi(MKT, {
      xem: function (ts) { return baiMau(ts.ma === 'BD-2' ? { name: 'BD-2', ban_luu: 11, y_chinh: 'Ý của B' } : {}); },
      luu: function (ts) { lan++; if (lan === 1) throw new Error('mất mạng'); return baiMau({ name: ts.ma, ban_luu: 12 }); }
    });
    m.g.bdLoi = function () {};
    await m.g.scrBaiDangSoan('BD-1');
    go(m, mot(m.goc, '#bdY'), 'chữ của A chưa lưu');
    await cho(950);
    await choDen(function () { return lan === 1; });
    await cho(20);
    m.g.S.chuaLuu = '';
    await m.g.scrBaiDangSoan('BD-2');
    mot(m.goc, '#bdY').dispatchEvent(dg.suKien('focusout', {}, mot(m.goc, '#bdY')));
    m.goc.querySelector('#vgbBody').dispatchEvent(dg.suKien('focusout', {}, m.goc.querySelector('#vgbBody')));
    await cho(50);
    bang('mở B rồi rời ô: không lưu gì lên B', goiTen(m, 'luu').filter(function (x) { return x.ts.ma === 'BD-2'; }).length, 0);
    go(m, mot(m.goc, '#bdY'), 'Ý của B sửa');
    await cho(950);
    await choDen(function () { return goiTen(m, 'luu').length === 2; });
    var l = goiTen(m, 'luu')[1].ts;
    bang('lượt lưu của B', [l.ma, l.ban_luu, JSON.parse(l.thay)], ['BD-2', 11, { y_chinh: 'Ý của B sửa' }]);
  });

  await ca('Codex #572 vòng 2: bài A lưu hỏng, bỏ thay đổi, mở bài B đã lưu đủ: Duyệt B chạy ngay, kết quả hỏng của A không chặn B', async function () {
    var lan = 0;
    var m = dungMoi(MKT, {
      xem: function (ts) { return baiMau(ts.ma === 'BD-2' ? { name: 'BD-2', ban_luu: 11 } : {}); },
      luu: function () { lan++; throw new Error('mất mạng'); },
      duyet: function (ts) { var d = baiMau({ name: ts.ma, trang_thai: 'Chờ đăng tay', sua: false, kenh: [{ k: 'fb', tt: 'Chờ đăng tay' }] }); return d; }
    });
    m.g.bdLoi = function () {};
    await m.g.scrBaiDangSoan('BD-1');
    go(m, mot(m.goc, '#bdY'), 'chữ A');
    await cho(950);
    await choDen(function () { return lan === 1; });
    await cho(20);
    m.g.S.chuaLuu = '';
    await m.g.scrBaiDangSoan('BD-2');
    bam(m, mot(m.goc, '[data-bdduyet]'));
    await choDen(function () { return goiTen(m, 'duyet').length === 1; });
    bang('duyệt đúng bài B', goiTen(m, 'duyet').map(function (x) { return x.ts.ma; }), ['BD-2']);
    bang('không lưu gì thêm', lan, 1);
    dung('không báo chưa lưu được', !m.toast.some(function (t) { return t.indexOf('chưa lưu được') >= 0; }));
  });

  await ca('Codex #572 vòng 3: bấm Duyệt lúc lượt lưu của CHÍNH bài đang chạy mà máy khác vừa sửa: không duyệt, nạp bản mới; bấm lại mới duyệt đúng bản mới', async function () {
    var nha = null;
    var m = dungMoi(MKT, {
      luu: function () { return new Promise(function (r) { nha = function () { var d = baiMau({ ban_luu: 6, y_chinh: 'Bản máy khác' }); d.xung_dot = 1; r(d); }; }); },
      duyet: function (ts) { var d = baiMau({ trang_thai: 'Chờ đăng tay', sua: false, ban_luu: ts.ban_luu + 1, kenh: [{ k: 'fb', tt: 'Chờ đăng tay' }] }); return d; }
    });
    await m.g.scrBaiDangSoan('BD-1');
    go(m, mot(m.goc, '[data-bdchu="fb"]'), 'Chú thích của tôi');
    m.goc.querySelector('#vgbBody').dispatchEvent(dg.suKien('focusout', {}, m.goc.querySelector('#vgbBody')));
    await choDen(function () { return !!nha; });
    bam(m, mot(m.goc, '[data-bdduyet]'));
    await cho(20);
    nha();
    await choDen(function () { return m.toast.some(function (t) { return t.indexOf('Xem lại rồi bấm lại') >= 0; }); });
    await cho(20);
    bang('chưa duyệt', goiTen(m, 'duyet').length, 0);
    bang('đã nạp bản mới', mot(m.goc, '#bdY').value, 'Bản máy khác');
    bam(m, mot(m.goc, '[data-bdduyet]'));
    await choDen(function () { return goiTen(m, 'duyet').length === 1; });
    bang('bấm lại: duyệt đúng số lần lưu của bản mới', goiTen(m, 'duyet')[0].ts.ban_luu, 6);
  });

  await ca('Codex #572 vòng 4: bấm đúp Duyệt lúc lượt lưu đang chạy rồi bị xung đột: KHÔNG lần bấm nào duyệt; bấm lại sau khi thấy bản mới mới duyệt', async function () {
    var nha = null;
    var m = dungMoi(MKT, {
      luu: function () { return new Promise(function (r) { nha = function () { var d = baiMau({ ban_luu: 6, y_chinh: 'Bản máy khác' }); d.xung_dot = 1; r(d); }; }); },
      duyet: function (ts) { return baiMau({ trang_thai: 'Chờ đăng tay', sua: false, kenh: [{ k: 'fb', tt: 'Chờ đăng tay' }] }); }
    });
    await m.g.scrBaiDangSoan('BD-1');
    go(m, mot(m.goc, '[data-bdchu="fb"]'), 'Chú thích của tôi');
    m.goc.querySelector('#vgbBody').dispatchEvent(dg.suKien('focusout', {}, m.goc.querySelector('#vgbBody')));
    await choDen(function () { return !!nha; });
    var nut = mot(m.goc, '[data-bdduyet]');
    bam(m, nut); bam(m, nut);
    await cho(20);
    nha();
    await cho(60);
    bang('hai lần bấm trước xung đột: không duyệt', goiTen(m, 'duyet').length, 0);
    dung('không báo Đã duyệt', !m.toast.some(function (t) { return t.indexOf('Đã duyệt') === 0; }));
    bam(m, mot(m.goc, '[data-bdduyet]'));
    await choDen(function () { return goiTen(m, 'duyet').length === 1; });
    bang('bấm lại sau khi thấy bản mới thì duyệt', goiTen(m, 'duyet')[0].ts.ban_luu, 6);
  });

  await ca('Codex #572 vòng 4: bấm Duyệt lúc đang lưu, rồi sửa tiếp và rời ô trước khi lượt đầu trả về: Duyệt chỉ chạy SAU lượt lưu cuối, đúng số lần lưu cuối', async function () {
    var nha = [], thuTu = [];
    var m = dungMoi(MKT, {
      luu: function (ts) { return new Promise(function (r) { nha.push(function () { thuTu.push('luu:' + ts.ban_luu); r(baiMau({ ban_luu: ts.ban_luu + 1 })); }); }); },
      duyet: function (ts) { thuTu.push('duyet:' + ts.ban_luu); return baiMau({ trang_thai: 'Chờ đăng tay', sua: false, kenh: [{ k: 'fb', tt: 'Chờ đăng tay' }] }); }
    });
    await m.g.scrBaiDangSoan('BD-1');
    var vb = function () { m.goc.querySelector('#vgbBody').dispatchEvent(dg.suKien('focusout', {}, m.goc.querySelector('#vgbBody'))); };
    go(m, mot(m.goc, '[data-bdchu="fb"]'), 'Lần một'); vb();
    await choDen(function () { return nha.length === 1; });
    bam(m, mot(m.goc, '[data-bdduyet]'));
    await cho(10);
    go(m, mot(m.goc, '[data-bdchu="fb"]'), 'Lần hai'); vb();
    await cho(10);
    nha[0]();
    await choDen(function () { return nha.length === 2; });
    await cho(30);
    bang('chưa duyệt khi lượt hai còn chờ', goiTen(m, 'duyet').length, 0);
    nha[1]();
    await choDen(function () { return goiTen(m, 'duyet').length === 1; });
    bang('thứ tự', thuTu, ['luu:5', 'luu:6', 'duyet:7']);
  });

  await ca('Codex #572 vòng 5: bấm Duyệt lúc lượt đầu đang chạy, sửa tiếp rời ô; lượt đầu xung đột: Duyệt đó dừng, lượt sửa viết trên bản cũ không ghi đè bản mới; bấm lại mới duyệt', async function () {
    var nha = [];
    var m = dungMoi(MKT, {
      luu: function (ts) { var so = nha.length + 1; return new Promise(function (r) { nha.push(function () { var d = baiMau({ ban_luu: so === 1 ? 6 : ts.ban_luu + 1, y_chinh: 'Bản máy khác' }); if (so === 1) d.xung_dot = 1; r(d); }); }); },
      duyet: function (ts) { return baiMau({ trang_thai: 'Chờ đăng tay', sua: false, kenh: [{ k: 'fb', tt: 'Chờ đăng tay' }] }); }
    });
    await m.g.scrBaiDangSoan('BD-1');
    var vb = function () { m.goc.querySelector('#vgbBody').dispatchEvent(dg.suKien('focusout', {}, m.goc.querySelector('#vgbBody'))); };
    go(m, mot(m.goc, '[data-bdchu="fb"]'), 'Lần một'); vb();
    await choDen(function () { return nha.length === 1; });
    bam(m, mot(m.goc, '[data-bdduyet]'));
    await cho(10);
    go(m, mot(m.goc, '[data-bdchu="fb"]'), 'Lần hai'); vb();
    await cho(10);
    nha[0]();
    await cho(80);
    bang('lượt sửa trên bản cũ bị bỏ, không ghi đè bản máy khác', goiTen(m, 'luu').length, 1);
    bang('Duyệt đang chờ không chạy', goiTen(m, 'duyet').length, 0);
    dung('không báo Đã duyệt', !m.toast.some(function (t) { return t.indexOf('Đã duyệt') === 0; }));
    bang('màn hiện bản mới', mot(m.goc, '#bdY').value, 'Bản máy khác');
    bam(m, mot(m.goc, '[data-bdduyet]'));
    await choDen(function () { return goiTen(m, 'duyet').length === 1; });
    bang('bấm lại thì duyệt đúng bản mới', goiTen(m, 'duyet')[0].ts.ban_luu, 6);
  });

  await ca('H8 loại 4: bấm đúp Duyệt lúc lượt lưu đang chạy (không xung đột): chỉ MỘT lần gọi Duyệt', async function () {
    var nha = null;
    var m = dungMoi(MKT, {
      luu: function () { return new Promise(function (r) { nha = function () { r(baiMau({ ban_luu: 6 })); }; }); },
      duyet: function () { return baiMau({ trang_thai: 'Chờ đăng tay', sua: false, kenh: [{ k: 'fb', tt: 'Chờ đăng tay' }] }); }
    });
    await m.g.scrBaiDangSoan('BD-1');
    go(m, mot(m.goc, '[data-bdchu="fb"]'), 'Chú thích');
    m.goc.querySelector('#vgbBody').dispatchEvent(dg.suKien('focusout', {}, m.goc.querySelector('#vgbBody')));
    await choDen(function () { return !!nha; });
    var nut = mot(m.goc, '[data-bdduyet]');
    bam(m, nut); bam(m, nut);
    nha();
    await choDen(function () { return goiTen(m, 'duyet').length >= 1; });
    await cho(50);
    bang('một lần Duyệt', goiTen(m, 'duyet').length, 1);
  });

  await ca('H8 loại 8: bài A lưu hỏng, bỏ thay đổi, mở lại CHÍNH bài A từ lịch: Duyệt chạy, không bị chặn vì lần hỏng cũ', async function () {
    var lan = 0;
    var m = dungMoi(MKT, {
      luu: function () { lan++; throw new Error('mất mạng'); },
      duyet: function () { return baiMau({ trang_thai: 'Chờ đăng tay', sua: false, kenh: [{ k: 'fb', tt: 'Chờ đăng tay' }] }); }
    });
    m.g.bdLoi = function () {};
    await m.g.scrBaiDangSoan('BD-1');
    go(m, mot(m.goc, '#bdY'), 'chữ chưa lưu');
    await cho(950);
    await choDen(function () { return lan === 1; });
    await cho(20);
    m.g.S.chuaLuu = '';
    await m.g.scrBaiDang();
    await m.g.scrBaiDangSoan('BD-1');
    bam(m, mot(m.goc, '[data-bdduyet]'));
    await choDen(function () { return goiTen(m, 'duyet').length === 1; });
    bang('duyệt, không lưu lại phần đã bỏ', [goiTen(m, 'duyet').length, lan], [1, 1]);
  });

  await ca('Codex #572 vòng 4: bấm Duyệt lúc đang lưu, rồi gõ thêm (chưa rời ô): Duyệt lưu nốt phần vừa gõ rồi mới duyệt, không báo chưa lưu được', async function () {
    var nha = [], thuTu = [];
    var m = dungMoi(MKT, {
      luu: function (ts) { var p = new Promise(function (r) { nha.push(function () { thuTu.push('luu:' + ts.ban_luu); r(baiMau({ ban_luu: ts.ban_luu + 1 })); }); }); if (nha.length > 1) nha[nha.length - 1](); return p; },
      duyet: function (ts) { thuTu.push('duyet:' + ts.ban_luu); return baiMau({ trang_thai: 'Chờ đăng tay', sua: false, kenh: [{ k: 'fb', tt: 'Chờ đăng tay' }] }); }
    });
    await m.g.scrBaiDangSoan('BD-1');
    go(m, mot(m.goc, '[data-bdchu="fb"]'), 'Lần một');
    m.goc.querySelector('#vgbBody').dispatchEvent(dg.suKien('focusout', {}, m.goc.querySelector('#vgbBody')));
    await choDen(function () { return nha.length === 1; });
    bam(m, mot(m.goc, '[data-bdduyet]'));
    await cho(10);
    go(m, mot(m.goc, '[data-bdchu="fb"]'), 'Lần hai');
    nha[0]();
    await choDen(function () { return goiTen(m, 'duyet').length === 1; });
    bang('thứ tự', thuTu, ['luu:5', 'luu:6', 'duyet:7']);
    dung('không báo chưa lưu được', !m.toast.some(function (t) { return t.indexOf('chưa lưu được') >= 0; }));
  });

  await ca('Codex #572 vòng 3: tự lưu bị máy khác sửa trước, rời về lịch rồi mở lại bài: Duyệt chạy ngay (không còn bị chặn vì lần xung đột cũ)', async function () {
    var lan = 0;
    var m = dungMoi(MKT, {
      luu: function () { lan++; var d = baiMau({ ban_luu: 9 }); d.xung_dot = 1; return d; },
      duyet: function () { return baiMau({ trang_thai: 'Chờ đăng tay', sua: false, kenh: [{ k: 'fb', tt: 'Chờ đăng tay' }] }); }
    });
    await m.g.scrBaiDangSoan('BD-1');
    go(m, mot(m.goc, '#bdY'), 'gõ');
    await cho(950);
    await choDen(function () { return lan === 1; });
    await cho(20);
    await m.g.scrBaiDang();
    await m.g.scrBaiDangSoan('BD-1');
    bam(m, mot(m.goc, '[data-bdduyet]'));
    await choDen(function () { return goiTen(m, 'duyet').length === 1; });
    bang('duyệt một lần', goiTen(m, 'duyet').length, 1);
  });

  await ca('Codex #572 vòng 3: sau lần xung đột đã nạp bản mới, người dùng sửa tiếp và lưu được: Duyệt chạy ngay', async function () {
    var lan = 0;
    var m = dungMoi(MKT, {
      luu: function () { lan++; var d = baiMau({ ban_luu: 8 + lan }); if (lan === 1) d.xung_dot = 1; return d; },
      duyet: function () { return baiMau({ trang_thai: 'Chờ đăng tay', sua: false, kenh: [{ k: 'fb', tt: 'Chờ đăng tay' }] }); }
    });
    await m.g.scrBaiDangSoan('BD-1');
    go(m, mot(m.goc, '#bdY'), 'gõ lần một');
    await cho(950);
    await choDen(function () { return lan === 1; });
    await cho(20);
    go(m, mot(m.goc, '#bdY'), 'sửa trên bản mới');
    await cho(950);
    await choDen(function () { return lan === 2; });
    await cho(20);
    bam(m, mot(m.goc, '[data-bdduyet]'));
    await choDen(function () { return goiTen(m, 'duyet').length === 1; });
    bang('duyệt đúng bản vừa lưu', goiTen(m, 'duyet')[0].ts.ban_luu, 10);
  });

  await ca('Codex #572 vòng 3: lưu hỏng rồi mạng có lại: bấm Duyệt lưu lại phần sửa trước, lưu được thì duyệt', async function () {
    var lan = 0;
    var m = dungMoi(MKT, {
      luu: function (ts) { lan++; if (lan === 1) throw new Error('mất mạng'); return baiMau({ ban_luu: 7 }); },
      duyet: function (ts) { return baiMau({ trang_thai: 'Chờ đăng tay', sua: false, kenh: [{ k: 'fb', tt: 'Chờ đăng tay' }] }); }
    });
    m.g.bdLoi = function () {};
    await m.g.scrBaiDangSoan('BD-1');
    go(m, mot(m.goc, '[data-bdchu="fb"]'), 'Chú thích mới');
    await cho(950);
    await choDen(function () { return lan === 1; });
    await cho(20);
    bam(m, mot(m.goc, '[data-bdduyet]'));
    await choDen(function () { return goiTen(m, 'duyet').length === 1; });
    bang('lượt hai gửi lại phần sửa', JSON.parse(goiTen(m, 'luu')[1].ts.thay), { ban: { fb: { chu: 'Chú thích mới' } } });
    bang('duyệt đúng bản vừa lưu', goiTen(m, 'duyet')[0].ts.ban_luu, 7);
  });

  await ca('H8 loại 8 (quét vòng 3): đang tải 2 ảnh cho bài A thì mở bài B: ảnh thứ hai vẫn vào bài A với số lần lưu của A', async function () {
    var nhaAnh = null, lanAnh = 0;
    var m = dungMoi(MKT, {
      xem: function (ts) { return baiMau(ts.ma === 'BD-2' ? { name: 'BD-2', ban_luu: 11 } : {}); },
      them_anh: function (ts) { lanAnh++; if (lanAnh === 1) return new Promise(function (r) { nhaAnh = function () { r(baiMau({ ban_luu: 6 })); }; }); return baiMau({ ban_luu: 7 }); }
    });
    m.g.bdTaiTep = function (f, ma) { return Promise.resolve('/files/' + f.name + '@' + ma); };
    await m.g.scrBaiDangSoan('BD-1');
    m.g.bdChonAnh();
    var inp = m.tai.body.children.filter(function (x) { return x.tagName && String(x.tagName).toLowerCase() === 'input'; }).pop();
    dung('có ô chọn tệp', !!inp);
    inp.files = [{ name: 'a1.jpg' }, { name: 'a2.jpg' }];
    var xong = inp.onchange();
    await choDen(function () { return !!nhaAnh; });
    await m.g.scrBaiDangSoan('BD-2');
    nhaAnh();
    await xong;
    var g = goiTen(m, 'them_anh').map(function (x) { return [x.ts.ma, x.ts.ban_luu, x.ts.file_url]; });
    bang('hai ảnh vào bài A', g, [['BD-1', 5, '/files/a1.jpg@BD-1'], ['BD-1', 6, '/files/a2.jpg@BD-1']]);
    dung('màn vẫn ở bài B', !!mot(m.goc, '[data-bdman="BD-2"]'));
    bang('bài đang mở trong bộ nhớ vẫn là B (không bị ảnh của A kéo về A)', [m.g.BD.bai.name, m.g.BD.ban], ['BD-2', 11]);
  });

  await ca('H8 loại 8 (quét vòng 3): sheet giờ chạm ngày 18 rồi ngày 19, lượt ngày 18 trả về muộn KHÔNG vẽ đè ô giờ ngày 19', async function () {
    var tre = [];
    var m = dungMoi(MKT, { gio_trong: function (ts) {
      var d = { ngay: ['2026-11-17', '2026-11-18', '2026-11-19'], chon: ts.ngay || '2026-11-17', gio: '', khung: [{ gio: ts.ngay === '2026-11-18' ? '18:00' : '19:00', vang: 0, qua: false, trung: '' }] };
      if (ts.ngay === '2026-11-18') return new Promise(function (r) { tre.push(function () { r(d); }); });
      return d;
    } });
    await m.g.scrBaiDangSoan('BD-1');
    bam(m, mot(m.goc, '[data-bdgio]'));
    await choDen(function () { return !!sheet(m); });
    bam(m, mot(sheet(m), '[data-bdsgngay="2026-11-18"]'));
    await cho(10);
    bam(m, mot(sheet(m), '[data-bdsgngay="2026-11-19"]'));
    await choDen(function () { return !!mot(sheet(m), '[data-bdsggio="19:00"]') && chu(mot(sheet(m), '[data-bdsgok]')).indexOf('Chọn một ô giờ') >= 0; });
    tre.forEach(function (f) { f(); });
    await cho(30);
    dung('vẫn là ô giờ ngày 19', !!mot(sheet(m), '[data-bdsggio="19:00"]') && !mot(sheet(m), '[data-bdsggio="18:00"]'));
    bam(m, mot(sheet(m), '[data-bdsggio="19:00"]'));
    bam(m, mot(sheet(m), '[data-bdsgok]'));
    await choDen(function () { return goiTen(m, 'luu').length === 1; });
    bang('lưu đúng ngày 19', JSON.parse(goiTen(m, 'luu')[0].ts.thay), { hen_luc: '2026-11-19 19:00' });
  });

  await ca('Codex #572: lượt lưu bài A còn xếp hàng khi đã mở bài B: lượt đó gửi đúng mã A và số lần lưu A vừa nhận, không lấy số của B', async function () {
    var nhaDau = null;
    var m = dungMoi(MKT, {
      xem: function (ts) { return baiMau(ts.ma === 'BD-2' ? { name: 'BD-2', ban_luu: 11 } : {}); },
      luu: function (ts) {
        if (!nhaDau) return new Promise(function (r) { nhaDau = function () { r(baiMau({ ban_luu: 6 })); }; });
        return baiMau({ name: ts.ma, ban_luu: 7 });
      }
    });
    await m.g.scrBaiDangSoan('BD-1');
    go(m, mot(m.goc, '#bdY'), 'lần một');
    m.goc.querySelector('#vgbBody').dispatchEvent(dg.suKien('focusout', {}, m.goc.querySelector('#vgbBody')));
    await choDen(function () { return !!nhaDau; });
    go(m, mot(m.goc, '[data-bdchu="fb"]'), 'lần hai');
    m.goc.querySelector('#vgbBody').dispatchEvent(dg.suKien('focusout', {}, m.goc.querySelector('#vgbBody')));
    await m.g.scrBaiDangSoan('BD-2');
    nhaDau();
    await choDen(function () { return goiTen(m, 'luu').length === 2; });
    var l = goiTen(m, 'luu')[1].ts;
    bang('lượt hai của A', [l.ma, l.ban_luu, JSON.parse(l.thay)], ['BD-1', 6, { ban: { fb: { chu: 'lần hai' } } }]);
  });

  await ca('Codex #572: sửa chú thích rồi bấm Duyệt mà lượt lưu hỏng: KHÔNG gọi Duyệt trên bản cũ, báo chưa lưu được', async function () {
    var m = dungMoi(MKT, { luu: function () { throw new Error('mất mạng'); } });
    m.g.bdLoi = function () {};
    await m.g.scrBaiDangSoan('BD-1');
    go(m, mot(m.goc, '[data-bdchu="fb"]'), 'Chú thích mới');
    bam(m, mot(m.goc, '[data-bdduyet]'));
    await choDen(function () { return goiTen(m, 'luu').length === 1; });
    await cho(30);
    bang('không duyệt', goiTen(m, 'duyet').length, 0);
    bang('lưu hỏng thì không gửi lại liên tục', goiTen(m, 'luu').length, 1);
    dung('báo chưa lưu được', m.toast.some(function (t) { return t.indexOf('chưa lưu được') >= 0; }));
    bang('phần sửa còn giữ để lưu lại', m.g.BD.thay, { ban: { fb: { chu: 'Chú thích mới' } } });
    var x = dungMoi(MKT, { luu: function () { throw new Error('mất mạng'); } });
    x.g.bdLoi = function () {};
    await x.g.scrBaiDangSoan('BD-1');
    go(x, mot(x.goc, '#bdY'), 'Ý mới');
    bam(x, mot(x.goc, '[data-bdsoan]'));
    await choDen(function () { return goiTen(x, 'luu').length === 1; });
    await cho(30);
    bang('AI soạn cũng dừng', goiTen(x, 'soan_ai').length, 0);
  });

  await ca('Story: tấm Kênh chỉ bật tắt Facebook, Instagram; không có ô AI soạn chữ; xem trước 9:16 ghi rõ không có sticker', async function () {
    var dl = baiMau({ kieu: 'Story', kenh_chon: ['ig'], ban: {}, cho_kenh: { ig: [{ ten: 'a1', url: '/f/1.jpg', khung: '9:16', cat: true }] } });
    var m = dungMoi(MKT, { xem: dl });
    await m.g.scrBaiDangSoan('BD-1');
    dung('không có ô AI', !mot(m.goc, '#bdY'));
    dung('ghi không có sticker', chu(mot(m.goc, '[data-bdthe="ig"]')).indexOf('Không có sticker') >= 0);
    bam(m, mot(m.goc, '[data-bdchonkenh]'));
    var sh = sheet(m);
    bang('chỉ hai công tắc', sh.querySelectorAll('[data-bdbatkenh]').map(function (x) { return x.getAttribute('data-bdbatkenh'); }), ['fb', 'ig']);
    dung('Threads ghi không có Story', chu(sh).indexOf('Threads không có Story') >= 0);
    bam(m, mot(sh, '[data-bdbatkenh="fb"]'));
    bam(m, mot(sh, '[data-bdxongkenh]'));
    await choDen(function () { return goiTen(m, 'luu').length === 1; });
    bang('lưu kênh mới', JSON.parse(goiTen(m, 'luu')[0].ts.thay), { kenh_chon: ['fb', 'ig'] });
  });

  await ca('chọn giờ: ô đã qua bị khoá, ô trùng ghi tên kênh; chọn 11:30 rồi bấm Chọn thì lưu đúng ngày giờ', async function () {
    var m = dungMoi(MKT, { gio_trong: { ngay: ['2026-11-17', '2026-11-18'], chon: '2026-11-17', gio: '07:30',
      khung: [{ gio: '07:30', vang: 1, qua: false, trung: '' }, { gio: '08:00', vang: 0, qua: false, trung: 'Instagram 08:30' }, { gio: '11:30', vang: 1, qua: false, trung: '' }, { gio: '06:00', qua: true }, { gio: '09:00', vang: 0, qua: false, trung: 'Facebook 09:00', da_co: 'Facebook' }] } });
    await m.g.scrBaiDangSoan('BD-1');
    bam(m, mot(m.goc, '[data-bdgio]'));
    await choDen(function () { return !!sheet(m); });
    var sh = sheet(m);
    dung('ô trùng', chu(mot(sh, '[data-bdsggio="08:00"]')).indexOf('Trùng Instagram 08:30') >= 0);
    dung('ô đã qua khoá', mot(sh, '[data-bdsggio="06:00"]').hasAttribute('disabled'));
    dung('Codex #572: ô kênh đã có bài đúng giờ bị khoá, ghi tên kênh', mot(sh, '[data-bdsggio="09:00"]').hasAttribute('disabled') && chu(mot(sh, '[data-bdsggio="09:00"]')).indexOf('Facebook đã có bài giờ này') >= 0);
    bam(m, mot(sh, '[data-bdsggio="11:30"]'));
    bam(m, mot(sheet(m), '[data-bdsgok]'));
    await choDen(function () { return goiTen(m, 'luu').length === 1; });
    bang('lưu giờ', JSON.parse(goiTen(m, 'luu')[0].ts.thay), { hen_luc: '2026-11-17 11:30' });
  });

  /* ------------------------------------------------------------ v664 */
  function baiDuyet() {
    return baiMau({ trang_thai: 'Chờ đăng tay', sua: false, kiem: [], kenh_chon: ['fb', 'ig', 'th', 'zl'], hen_luc: '', tu_dong: ['fb', 'ig', 'th'],
      kenh: [{ k: 'fb', tt: 'Đã đăng', tu: 1, luc: '19:30', link: 'https://facebook.com/p/1' },
        { k: 'ig', tt: 'Chờ đăng tay', tu: 1, loi: 'Instagram từ chối bài: Ảnh quá nhỏ', dang_duoc: 1 },
        { k: 'th', tt: 'Đã đăng', tu: 1, luc: '19:31' }, { k: 'zl', tt: 'Chờ đăng tay', tu: 0 }] });
  }

  await ca('v664 Kho bản thảo: phân đoạn Bản thảo hỏi lịch kiểu bt, hiện thẻ bản thảo (người sửa, số ảnh), nút đáy tạo Bản thảo mới, có nút nhập Word, Excel', async function () {
    var m = dungMoi(MKT, { lich: { xem: 'bt', moc: '2026-11-16', duyet: true, viec: {}, ky_chu: '2 bản thảo', bt: [
      { name: 'BD-7', tieu_de: 'Cheesecake', trich: 'Dâu tây, mâm xôi', trang_thai: 'Nháp', luc: '2026-11-16 12:58', nguoi: 'Minh Vũ', so_anh: 3, anh: '/f/1.jpg' },
      { name: 'BD-8', tieu_de: 'Giáng sinh', trich: 'Tuần 1', trang_thai: 'Chờ duyệt', luc: '2026-11-16 09:10', nguoi: 'Viet Nguyen', so_anh: 0, anh: '' }] } });
    await m.g.scrBaiDang();
    bam(m, mot(m.goc, '[data-bdxem="bt"]'));
    await choDen(function () { return goiTen(m, 'lich').length === 2 && m.goc.querySelectorAll('[data-bdbai]').length; });
    bang('hỏi kiểu bt', goiTen(m, 'lich')[1].ts.xem, 'bt');
    bang('hai thẻ', m.goc.querySelectorAll('[data-bdbai]').map(function (x) { return x.getAttribute('data-bdbai'); }), ['BD-7', 'BD-8']);
    dung('người sửa, số ảnh', chu(mot(m.goc, '[data-bdbai="BD-7"]')).indexOf('Minh Vũ · 3 ảnh') >= 0);
    dung('chưa có ảnh, chờ duyệt', chu(mot(m.goc, '[data-bdbai="BD-8"]')).indexOf('chưa có ảnh · Chờ duyệt') >= 0);
    dung('nút nhập', !!mot(m.goc, '[data-bdnhap]'));
    dung('nút đáy', chu(mot(m.goc, '[data-bdmoi]')).indexOf('Bản thảo mới') >= 0);
    bam(m, mot(m.goc, '[data-bdmoi]'));
    await choDen(function () { return goiTen(m, 'tao').length === 1; });
    bang('tạo không hẹn giờ', goiTen(m, 'tao')[0].ts.hen_luc, '');
  });

  await ca('v664 sau duyệt: kênh tự đăng lỗi hiện lý do và nút Thử lại; bấm hỏi lại rồi gửi đúng kênh; bấm đúp chỉ gửi một lần; kênh Zalo OA chỉ có đăng tay', async function () {
    var m = dungMoi(MKT, { xem: baiDuyet(), thu_lai: function () { return new Promise(function (ok) { setTimeout(function () { ok(baiDuyet()); }, 30); }); } });
    await m.g.scrBaiDangSoan('BD-1');
    dung('lý do', chu(m.goc).indexOf('Instagram từ chối bài: Ảnh quá nhỏ') >= 0);
    dung('dòng phụ', chu(mot(m.goc, '[data-bdthulai="ig"]').parentNode.parentNode).indexOf('Hệ thống chưa tự đăng được') >= 0);
    bang('chỉ Instagram có Thử lại', m.goc.querySelectorAll('[data-bdthulai]').map(function (x) { return x.getAttribute('data-bdthulai'); }), ['ig']);
    dung('Zalo OA vẫn đăng tay', !!mot(m.goc, '[data-bdmotay="zl"]') && !!mot(m.goc, '[data-bddadang="zl"]'));
    dung('Facebook hệ thống tự đăng', chu(m.goc).indexOf('Đã đăng 19:30 · hệ thống tự đăng') >= 0);
    bam(m, mot(m.goc, '[data-bdthulai="ig"]'));
    bam(m, mot(m.goc, '[data-bdthulai="ig"]'));
    await choDen(function () { return goiTen(m, 'thu_lai').length >= 1; });
    await cho(80);
    bang('một lần, đúng kênh', goiTen(m, 'thu_lai').map(function (x) { return x.ts.kenh; }), ['ig']);
    dung('hỏi lại nhắc kiểm trên kênh trước', m.hoi.some(function (x) { return x.indexOf('chưa thấy bài') >= 0; }));
  });

  await ca('v664 máy tính: chạm tên kênh đổi bài xem trước, không vẽ lại màn, không mất chữ đang gõ', async function () {
    var m = dungMoi(MKT, { xem: baiMau({ kenh_chon: ['fb', 'th'] }) });
    await m.g.scrBaiDangSoan('BD-1');
    bang('mặc định kênh đầu', m.goc.querySelectorAll('[data-bdthe]').map(function (x) { return x.getAttribute('data-bdthe') + ':' + x.classList.contains('on'); }), ['fb:true', 'th:false']);
    go(m, mot(m.goc, '#bdY'), 'đang gõ');
    var y = mot(m.goc, '#bdY');
    bam(m, mot(m.goc, '[data-bdxemk="th"]'));
    bang('đổi', m.goc.querySelectorAll('[data-bdthe]').map(function (x) { return x.getAttribute('data-bdthe') + ':' + x.classList.contains('on'); }), ['fb:false', 'th:true']);
    dung('không vẽ lại', mot(m.goc, '#bdY') === y && y.value === 'đang gõ');
    bang('nút chọn', mot(m.goc, '[data-bdxemk="th"]').getAttribute('aria-pressed'), 'true');
  });

  await ca('v664 đang đăng: màn tự đọc lại bài để hiện kết quả; đã rời bài thì lượt đọc muộn không kéo màn về bài cũ', async function () {
    var dang = baiDuyet(); dang.bai.kenh[1] = { k: 'ig', tt: 'Đang đăng', tu: 1 };
    var xong = baiDuyet(); xong.bai.kenh[1] = { k: 'ig', tt: 'Đã đăng', tu: 1, luc: '19:32' };
    var lan = 0;
    var m = dungMoi(MKT, { xem: function () { lan++; return lan === 1 ? dang : xong; } });
    m.g.BD.tdCho = 15;
    await m.g.scrBaiDangSoan('BD-1');
    dung('đang đăng', chu(m.goc).indexOf('Hệ thống đang đăng lên Instagram') >= 0);
    await choDen(function () { return chu(m.goc).indexOf('Đã đăng 19:32') >= 0; });
    dung('đã cập nhật', chu(m.goc).indexOf('Đã đăng 19:32') >= 0);
    var m2 = dungMoi(MKT, { xem: function () { return dang; } });
    m2.g.BD.tdCho = 15;
    await m2.g.scrBaiDangSoan('BD-1');
    m2.goc.innerHTML = '<div>màn khác</div>';
    await cho(60);
    bang('không kéo về', chu(m2.goc), 'màn khác');
    bang('không đọc khi đã rời', goiTen(m2, 'xem').length, 1);
  });

  await ca('v664 Kết nối kênh: sheet cài đặt ghi kênh nào tự đăng, kênh nào đăng tay, kênh lỗi; Kiểm lại hỏi máy chủ đọc mới; không có ô token', async function () {
    var cd = { gio_vang: ['07:30'], sua: true, quan_tri: true, ket_noi: { fb: { ok: 1, chu: 'Tự đăng lên Trang Vagabond' },
      ig: { ok: 0, loi: 1, chu: 'Token Facebook hết hạn' }, th: { ok: 0, chu: 'Chưa nối. Bài lên Threads phải đăng tay.' }, zl: { ok: 0, chu: 'Zalo OA đăng tay.' } } };
    var m = dungMoi(MKT, { cai_dat: cd });
    await m.g.scrBaiDang();
    bam(m, m.tai.getElementById ? (m.goc.querySelectorAll('#vgbAct')[0]) : null);
    await choDen(function () { return !!sheet(m); });
    var t = chu(sheet(m));
    dung('ba trạng thái', t.indexOf('Tự đăng lên Trang Vagabond') >= 0 && t.indexOf('Token Facebook hết hạn') >= 0 && t.indexOf('Lỗi') >= 0 && t.indexOf('Đăng tay') >= 0);
    dung('không có ô nhập token', !sheet(m).querySelectorAll('input').some(function (x) { return x.getAttribute('id') !== 'bdGioVang'; }));
    bam(m, mot(sheet(m), '[data-bdkiemkn]'));
    await choDen(function () { return goiTen(m, 'cai_dat').length === 2; });
    bang('kiểm lại', goiTen(m, 'cai_dat')[1].ts.kiem_lai, 1);
  });

  await ca('v664 Codex #576: ô tìm nhanh đầu Kho bản thảo và Danh sách: gõ không dấu là lọc, không thấy thì nói rõ, ô tìm không bị vẽ lại', async function () {
    var m = dungMoi(MKT, { lich: { xem: 'bt', moc: '2026-11-16', duyet: true, viec: {}, ky_chu: '2 bản thảo', bt: [
      { name: 'BD-7', tieu_de: 'Cheesecake', trich: 'Dâu tây, mâm xôi', trang_thai: 'Nháp', luc: '2026-11-16 12:58', nguoi: 'Minh Vũ', so_anh: 3, anh: '' },
      { name: 'BD-8', tieu_de: 'Bánh khúc cây Giáng sinh', trich: 'Tuần 1', trang_thai: 'Nháp', luc: '2026-11-16 09:10', nguoi: 'Viet Nguyen', so_anh: 0, anh: '' }],
      ds: [the('BD-1', '07:30', 'Chờ duyệt', ['fb', 'ig']), the('BD-2', '08:30', 'Nháp', ['th'])] } });
    m.g.BD.xem = 'bt';
    await m.g.scrBaiDang();
    var o = mot(m.goc, '#bdTim');
    go(m, o, 'banh khuc');
    bang('lọc không dấu', m.goc.querySelectorAll('[data-bdbai]').map(function (x) { return x.getAttribute('data-bdbai'); }), ['BD-8']);
    dung('ô tìm giữ nguyên', mot(m.goc, '#bdTim') === o);
    go(m, o, 'mam xoi');
    bang('lọc theo nội dung', m.goc.querySelectorAll('[data-bdbai]').map(function (x) { return x.getAttribute('data-bdbai'); }), ['BD-7']);
    go(m, o, 'xyz');
    dung('không thấy', chu(m.goc).indexOf('Không thấy bản thảo nào khớp') >= 0);
    bam(m, mot(m.goc, '[data-bdxem="ds"]'));
    await choDen(function () { return !!mot(m.goc, '#bdDsO') && m.goc.querySelectorAll('[data-bdbai]').length === 2; });
    bang('đổi sang Danh sách thì ô tìm trống', mot(m.goc, '#bdTim').value, '');
    go(m, mot(m.goc, '#bdTim'), 'threads');
    bang('Danh sách lọc theo kênh', m.goc.querySelectorAll('[data-bdbai]').map(function (x) { return x.getAttribute('data-bdbai'); }), ['BD-2']);
  });

  await ca('v666 Đăng ngay: bài có giờ hẹn hiện thêm nút Đăng ngay; lỗi đỏ về giờ không khoá nút; hỏi xác nhận rồi gửi duyet kèm dang_ngay', async function () {
    var nhan = [];
    var m = dungMoi(MKT, { xem: baiMau({ hen_luc: '2026-11-16 19:00', kiem: [{ muc: 'chan', chu: 'Giờ hẹn 19:00 16/11 đã qua', nut: ['gio', 'Đổi giờ'] }] }),
      duyet: function (ts) { nhan.push(ts); return baiMau({ hen_luc: '', trang_thai: 'Đã hẹn giờ', sua: false, kenh: [{ k: 'fb', tt: 'Đã hẹn giờ', tu: 1 }, { k: 'th', tt: 'Đã hẹn giờ', tu: 1 }] }); } });
    await m.g.scrBaiDangSoan('BD-1');
    dung('nút Duyệt khoá vì giờ đã qua', mot(m.goc, '[data-bdduyet]').hasAttribute('disabled'));
    var n = mot(m.goc, '[data-bddangngay]');
    dung('có nút Đăng ngay, không khoá', !!n && !n.hasAttribute('disabled'));
    bam(m, n);
    await choDen(function () { return nhan.length; });
    dung('hỏi xác nhận nói số kênh', m.hoi.some(function (x) { return x.indexOf('Đăng ngay 2 kênh?') === 0; }));
    bang('gửi đúng một lần kèm dang_ngay', JSON.stringify(nhan.map(function (x) { return [x.ma, x.dang_ngay]; })), JSON.stringify([['BD-1', 1]]));
    await choDen(function () { return m.toast.length; });
    dung('báo đang đăng', m.toast.some(function (t) { return t.indexOf('Hệ thống đang đăng 2 kênh') === 0; }));
    var k = dungMoi(MKT, { xem: baiMau({ hen_luc: '2026-11-17 07:30', kiem: [{ muc: 'chan', chu: 'Chưa có ảnh', nut: ['anh', 'Tải ảnh'] }] }) });
    await k.g.scrBaiDangSoan('BD-1');
    dung('lỗi đỏ khác: Đăng ngay khoá', mot(k.goc, '[data-bddangngay]').hasAttribute('disabled'));
    var z = dungMoi(MKT, { xem: baiMau({ hen_luc: '' }) });
    await z.g.scrBaiDangSoan('BD-1');
    dung('không hẹn giờ: chỉ một nút Duyệt, ghi đăng ngay', !mot(z.goc, '[data-bddangngay]') && /Duyệt · đăng (tay )?ngay/.test(chu(mot(z.goc, '.vf'))));
    var t = dungMoi(MKT, { xem: baiMau({ hen_luc: '2026-11-17 07:30' }) });
    t.g._dongY = false;
    await t.g.scrBaiDangSoan('BD-1');
    bam(t, mot(t.goc, '[data-bddangngay]'));
    await cho(50);
    dung('bấm Thôi: không gửi', !t.goi.some(function (g) { return g.duong.indexOf('duyet') >= 0; }));
  });

  await ca('v666 danh sách: logo kênh của một bài xếp cách nhau, không chồng lên nhau', async function () {
    var m = dungMoi(MKT, { lich: { xem: 'ds', moc: '2026-11-16', duyet: true, viec: {}, ky_chu: '1 bài',
      ds: [the('BD-1', '19:30', 'Nháp', ['fb', 'ig', 'th', 'zl'])] } });
    m.g.BD.xem = 'ds';
    await m.g.scrBaiDang();
    await choDen(function () { return (m.goc.innerHTML || '').indexOf('data-bdbai') >= 0; });
    var html = m.goc.innerHTML || '';
    dung('có thẻ bài', html.indexOf('data-bdbai') >= 0);
    dung('không còn lề âm làm logo chồng nhau', html.indexOf('margin-left:-') < 0);
    dung('dãy logo có khoảng cách', html.indexOf('display:inline-flex;align-items:center;gap:6px') >= 0);
  });

  await ca('v664 logo: khung xem trước dùng đúng logo vuông 2025 của tiệm từ design system, logo kênh là tệp logo gốc có thật; không còn chữ V tự vẽ', async function () {
    var fs = require('fs'), dd = require('path');
    var m = dungMoi(MKT);
    await m.g.scrBaiDangSoan('BD-1');
    var html = m.goc.innerHTML || '';
    var nguon = (html.match(/src="\/assets\/vagabond\/[^"]+"/g) || []).map(function (x) { return x.slice(5, -1); });
    dung('ảnh đại diện là logo tiệm', nguon.indexOf('/assets/vagabond/images/logo-vagabond-vuong.jpg') >= 0);
    dung('logo Facebook và Threads là tệp gốc', nguon.indexOf('/assets/vagabond/images/kenh-mxh/facebook.svg') >= 0 && nguon.indexOf('/assets/vagabond/images/kenh-mxh/threads.svg') >= 0);
    nguon.forEach(function (u) {
      dung('tệp có thật: ' + u, fs.existsSync(dd.join(__dirname, '..', '..', '..', 'public', u.replace('/assets/vagabond/', ''))));
    });
    dung('không còn chữ V tự vẽ', html.indexOf('Georgia') < 0 && !/>V<\/span>/.test(html));
    dung('không còn chữ thay logo kênh', !/>(IG|@|Z|f)<span/.test(html) && !/>(IG|@|Z|f)<\/span>/.test(html));
  });

  await ca('v668 lưới Facebook xem trước: mỗi ô đúng khung máy chủ gửi (bo_cuc_fb), đúng bảng cỡ ảnh anh Việt gửi', async function () {
    var c = {}; require('./quyen_vao_gia.cjs')(c); vm.createContext(c); vm.runInContext(layHam(MAN, 'bdLuoiFb'), c);
    var ty = function (k) { var p = k.split(':'); return +p[0] / +p[1]; };
    /* [số ảnh, khung từng ô] lấy đúng như bo_cuc_fb trả (thu_bai_dang_668.py). */
    [[1, ['4:5']], [1, ['1:1']], [1, ['3:2']], [2, ['2:1', '2:1']], [2, ['1:2', '1:2']], [2, ['1:1', '1:1']],
      [3, ['2:1', '1:1', '1:1']], [3, ['1:2', '1:1', '1:1']], [3, ['1:1', '1:1', '1:1']], [4, ['1:1', '1:1', '1:1', '1:1']],
      [5, ['1:1', '1:1', '1:1', '1:1', '1:1']]].forEach(function (m) {
      var l = c.bdLuoiFb(m[0], m[1][0]);
      bang(m[0] + ' ảnh ' + m[1][0] + ': số ô', l.o.length, m[0]);
      l.o.forEach(function (o, i) {
        var thuc = o.w / (o.h * l.cao / 100);
        dung(m[0] + ' ảnh ' + m[1][0] + ' ô ' + (i + 1) + ': cần ' + m[1][i] + ', được ' + thuc.toFixed(2), Math.abs(thuc - ty(m[1][i])) / ty(m[1][i]) < 0.03);
        dung('ô nằm trong khung', o.x + o.w <= 100.1 && o.y + o.h <= 100.1);
      });
    });
  });

  await ca('v668 (ảnh anh Việt 17/11): hàng kênh ĐÃ LÊN ĐỦ KÊNH không còn chữ dọc từng ký tự; mọi nút .btn nằm trong hàng ngang đều giữ bề rộng riêng, không chiếm cả hàng', async function () {
    var dl = baiMau({ trang_thai: 'Đã đăng', sua: false, kenh: [{ k: 'fb', tt: 'Đã đăng', luc: '13:22', link: '' }, { k: 'ig', tt: 'Đã đăng', luc: '13:22', link: 'https://instagram.com/p/1' },
      { k: 'th', tt: 'Chờ đăng tay', dang_duoc: 1, loi: 'Hết hạn đăng nhập' }, { k: 'zl', tt: 'Đã hẹn giờ', tu: 1 }] });
    var m = dungMoi(MKT, { xem: dl });
    await m.g.scrBaiDangSoan('BD-1');
    dung('có nút Thêm link', !!mot(m.goc, '[data-bdthemlink="fb"]'));
    var sai = [], dem = 0;
    (function di(el) {
      (el.children || []).forEach(function (c) {
        var lop = ' ' + (c.getAttribute && c.getAttribute('class') || '') + ' ';
        var cha = (el.getAttribute && el.getAttribute('style') || '').replace(/\s/g, '');
        var st = (c.getAttribute && c.getAttribute('style') || '').replace(/\s/g, '');
        if (lop.indexOf(' btn ') >= 0 && cha.indexOf('display:flex') >= 0 && cha.indexOf('flex-direction:column') < 0) {
          dem++;
          if (!/width:auto|(^|;)flex:/.test(st)) sai.push((c._chu || c.textContent || '').trim().slice(0, 30) || st);
        }
        di(c);
      });
    })(m.goc);
    dung('đã đo các nút trong hàng ngang (Thêm link, Chép và mở app, Đã đăng)', dem >= 3);
    bang('nút chiếm cả hàng', sai, []);
  });

  /* ---------- v666 Sổ chủ đề, chân bài, giám đốc duyệt, kiểu chữ (anh Việt 17/11/2026) ---------- */
  function cdMau() {
    return { ds: [{ ma: 'CD-001', ten: 'Giới thiệu bánh ổ', bt: '🎂', cta: ['🛒 Đặt bánh online', '📍 9 Trần Cao Vân'], so: 2 },
      { ma: 'CD-002', ten: 'Weekend Set', bt: '🧺', cta: [], so: 1 }], so_sao: 1, tong: 3, khong_chu_de: 0, sua: true };
  }
  function btMau() {
    return { xem: 'bt', moc: '2026-11-17', duyet: true, viec: {}, ky_chu: '2 bản thảo', chu_de: cdMau(), chon_cd: '', chon_the: '',
      bt: [{ name: 'BD-7', tieu_de: 'Peachruby', trich: 'Đào hồng', luc: '2026-11-17 10:12', nguoi: 'Vũ', so_anh: 3, anh: '', the: ['peachruby', 'mille'], sao: 1, chu_de: 'CD-001' },
        { name: 'BD-8', tieu_de: 'Monsoon', trich: 'Entremet', luc: '2026-11-16 15:40', nguoi: 'Vũ', so_anh: 0, anh: '', the: ['monsoon'], sao: 0, chu_de: 'CD-001', cho_gd: 1 }] };
  }

  function btMauDai() {
    var d = btMau();
    d.viec = { cho_duyet: 1, dang_tay: 0, chua_gio: 2, dem: { '': 5, chua_gio: 2, 'Chờ duyệt': 1, 'Chờ đăng tay': 0, 'Đã hẹn giờ': 1, 'Đã đăng': 1, 'Nháp': 2 } };
    return d;
  }

  await ca('v666 Kho bản thảo: sổ chủ đề (cột trái máy tính, chip điện thoại), lọc chủ đề và thẻ gửi máy chủ, gắn sao tại chỗ, bản thảo mới vào đúng chủ đề', async function () {
    var lan = [];
    var m = dungMoi(MKT, { lich: function (ts) { lan.push(ts); return btMau(); }, gan_sao: function (ts) { return { ma: ts.ma, sao: ts.sao }; },
      tao: function (ts) { lan.push({ tao: ts }); return baiMau(); } });
    m.g.BD.xem = 'bt';
    await m.g.scrBaiDang();
    var html = m.goc.innerHTML || '';
    dung('cột chủ đề có Gắn sao, Tất cả và tên chủ đề', html.indexOf('bd-cot') >= 0 && html.indexOf('Gắn sao') >= 0 && html.indexOf('Giới thiệu bánh ổ') >= 0);
    dung('dải chip chủ đề cho điện thoại', html.indexOf('bd-chipcd') >= 0);
    dung('thẻ bản thảo hiện #thẻ và nhãn chờ giám đốc', html.indexOf('#peachruby') >= 0 && html.indexOf('Chờ giám đốc duyệt') >= 0);
    var cdNut = m.goc.querySelectorAll('[data-bdcd="CD-001"]');
    dung('chủ đề có ở cả cột và dải chip', cdNut.length === 2);
    bam(m, cdNut[1]);
    await choDen(function () { return lan.length >= 2; });
    bang('lọc chủ đề gửi máy chủ', [lan[1].xem, lan[1].chu_de, lan[1].the], ['bt', 'CD-001', '']);
    await choDen(function () { return mot(m.goc, '[data-bdlocthe="mille"]'); });
    bam(m, mot(m.goc, '[data-bdlocthe="mille"]'));
    await choDen(function () { return lan.length >= 3; });
    bang('lọc thẻ giữ chủ đề', [lan[2].chu_de, lan[2].the], ['CD-001', 'mille']);
    await choDen(function () { return mot(m.goc, '[data-bdsao="BD-8"]'); });
    var sao = mot(m.goc, '[data-bdsao="BD-8"]');
    bam(m, sao);
    await choDen(function () { return goiTen(m, 'gan_sao').length; });
    await choDen(function () { return sao.getAttribute('aria-pressed') === 'true'; });
    bang('gắn sao gửi đúng bài', goiTen(m, 'gan_sao').map(function (x) { return [x.ts.ma, x.ts.sao]; }), [['BD-8', 1]]);
    dung('sao đổi tại chỗ', sao.getAttribute('aria-pressed') === 'true' && chu(sao) === '★');
    bam(m, mot(m.goc, '[data-bdmoi]'));
    await choDen(function () { return lan.some(function (x) { return x.tao; }); });
    bang('bản thảo mới vào chủ đề đang mở', lan.filter(function (x) { return x.tao; })[0].tao.chu_de, 'CD-001');
  });

  await ca('v666 chân bài: câu mẫu của chủ đề hiện để tích; tích gửi chan_bai lên máy chủ rồi vẽ lại bằng chữ máy chủ trả; thêm câu riêng', async function () {
    var nhan = [];
    var b0 = baiMau({ chu_de: { ma: 'CD-001', ten: 'Giới thiệu bánh ổ', bt: '🎂', cta: ['🛒 Đặt bánh online', '📍 9 Trần Cao Vân'] }, chan_bai: [] });
    var m = dungMoi(MKT, { xem: b0, luu: function (ts) { nhan.push(JSON.parse(ts.thay)); return baiMau({ chu_de: b0.chu_de, chan_bai: ['🛒 Đặt bánh online'],
      ban: { fb: { chu: 'Bánh fb\n\n🛒 Đặt bánh online' }, th: { chu: 'Bánh th\n\n🛒 Đặt bánh online' } } }); } });
    await m.g.scrBaiDangSoan('BD-1');
    var html = m.goc.innerHTML || '';
    dung('có thẻ chân bài với câu mẫu', html.indexOf('CHÂN BÀI (CTA)') >= 0 && html.indexOf('9 Trần Cao Vân') >= 0);
    dung('hàng Chủ đề ghi tên chủ đề', html.indexOf('Giới thiệu bánh ổ') >= 0);
    bam(m, mot(m.goc, '[data-bdcta="0"]'));
    await choDen(function () { return nhan.length; });
    bang('gửi đúng bộ chân bài', nhan[0].chan_bai, ['🛒 Đặt bánh online']);
    await choDen(function () { return (m.goc.innerHTML || '').indexOf('Bánh fb\n\n🛒') >= 0 || (m.goc.innerHTML || '').indexOf('Bánh fb') >= 0; });
    var o = mot(m.goc, '#bdCtaMoi');
    o.value = '☎ 0909 000 000';
    bam(m, mot(m.goc, '[data-bdctathem]'));
    await choDen(function () { return nhan.length >= 2; });
    bang('thêm câu riêng giữ câu đã tích', nhan[1].chan_bai, ['🛒 Đặt bánh online', '☎ 0909 000 000']);
  });

  await ca('v666 gửi giám đốc duyệt: Marketing có nút, hỏi lại rồi gửi; giám đốc mở bài chờ mình thấy Đồng ý nội dung, Trả lại kèm góp ý', async function () {
    var m = dungMoi(MKT, { gui_giam_doc: function () { return baiMau({ trang_thai: 'Chờ duyệt', cho_gd: 1, gui_gd: 'Minh Vũ', gui_gd_luc: '2026-11-17 10:00' }); } });
    await m.g.scrBaiDangSoan('BD-1');
    bam(m, mot(m.goc, '[data-bdguigd]'));
    await choDen(function () { return goiTen(m, 'gui_giam_doc').length; });
    dung('hỏi trước khi gửi', m.hoi.some(function (x) { return x.indexOf('Gửi giám đốc duyệt?') === 0; }));
    await choDen(function () { return (m.goc.innerHTML || '').indexOf('Đang chờ giám đốc duyệt') >= 0; });
    dung('bài hiện dải chờ giám đốc, hết nút gửi', (m.goc.innerHTML || '').indexOf('Đang chờ giám đốc duyệt') >= 0 && !mot(m.goc, '[data-bdguigd]'));
    var gd = ['Giám đốc'], gop = [];
    var g = dungMoi(gd, { xem: function () { var d = baiMau({ trang_thai: 'Chờ duyệt', cho_gd: 1, gui_gd: 'Minh Vũ', kiem: [{ muc: 'chan', chu: 'Chưa có giờ', nut: ['gio', 'Đổi giờ'] }] }); return { bai: d.bai || d, duyet: true, la_gd: true }; },
      gd_tra_lai: function (ts) { gop.push(ts); return baiMau({ ly_do_tra: ts.ly_do }); } });
    g.g.promptSheet = function () { return Promise.resolve('Đoạn đầu dài quá'); };
    await g.g.scrBaiDangSoan('BD-1');
    dung('giám đốc thấy Đồng ý nội dung và Trả lại', !!mot(g.goc, '[data-bdgdok]') && !!mot(g.goc, '[data-bdgdtra]'));
    dung('còn lỗi đỏ: không hiện nút Duyệt khoá làm rối', !mot(g.goc, '[data-bdduyet]'));
    bam(g, mot(g.goc, '[data-bdgdtra]'));
    await choDen(function () { return gop.length; });
    bang('trả lại kèm góp ý', [gop[0].ma, gop[0].ly_do], ['BD-1', 'Đoạn đầu dài quá']);
  });

  await ca('v666 kiểu chữ: bôi đen rồi chạm Đậm đổi đúng vùng, giữ dấu tiếng Việt; Bỏ kiểu trả về chữ gốc', async function () {
    var nhan = [];
    var m = dungMoi(MKT, { luu: function (ts) { nhan.push(JSON.parse(ts.thay)); return baiMau(); } });
    m.g.Event = function (t) { return dg.suKien(t, {}, null); };
    await m.g.scrBaiDangSoan('BD-1');
    var o = mot(m.goc, '[data-bdchu="fb"]');
    o.value = 'NGUYỄN HOÀNG VIỆT 2026 đẹp';
    m.g.BD.chon.fb = [0, 17];
    bam(m, m.goc.querySelectorAll('[data-bdkieuchu="d"]').filter(function (x) { return x.getAttribute('data-k') === 'fb'; })[0]);
    var dam = o.value.slice(0, o.value.indexOf(' 2026'));
    dung('chữ cái thành chữ đậm Unicode', /\uD835/.test(dam) && dam.indexOf('N') < 0);
    bang('bỏ kiểu ra đúng chữ gốc có dấu', m.g.bdBoKieu(dam), 'NGUYỄN HOÀNG VIỆT');
    dung('giữ dấu (dấu ghép đi sau chữ đậm)', /[̀-ͯ]/.test(dam));
    dung('phần ngoài vùng bôi không đổi', o.value.slice(-9) === ' 2026 đẹp');
    bang('Đ không có bản đậm thì giữ nguyên', m.g.bdKieuChu('Đ', 'd'), 'Đ');
    await choDen(function () { return nhan.length; });
    dung('lưu chữ mới của kênh', nhan.length && nhan[0].ban && nhan[0].ban.fb && /\uD835/.test(nhan[0].ban.fb.chu));
  });

  /* ---------- v670 (anh Việt 17/11): dải chip trạng thái thay thẻ "2 bài chưa hẹn giờ" lệch dòng ---------- */
  await ca('v670 dải chip đầu màn: đủ mọi loại chip lọc, đúng thứ tự, số máy chủ đếm; số và chữ canh giữa cùng một hàng; chip từ 44 điểm, chữ từ 13 điểm', async function () {
    var m = dungMoi(MKT, { lich: function (ts) { var d = btMauDai(); d.xem = ts.xem; return d; } });
    m.g.BD.xem = 'bt';
    await m.g.scrBaiDang();
    var chip = m.goc.querySelectorAll('[data-bdviec]');
    bang('đủ chip, đúng thứ tự Danh sách', chip.map(function (x) { return x.getAttribute('data-bdviec'); }), m.g.BD_DS_LOC.map(function (x) { return x[0]; }));
    bang('chữ và số', chip.map(function (x) { return chu(x); }), ['Mọi bài5', 'Chưa hẹn giờ2', 'Chờ duyệt1', 'Chờ đăng tay0', 'Đã hẹn giờ1', 'Đã đăng1', 'Nháp2']);
    chip.forEach(function (x) {
      var st = (x.getAttribute('style') || '').replace(/\s/g, '');
      dung('chip canh giữa một hàng: ' + chu(x), st.indexOf('display:inline-flex') >= 0 && st.indexOf('align-items:center') >= 0 && st.indexOf('white-space:nowrap') >= 0);
      dung('chip cao từ 44 điểm: ' + chu(x), +(/min-height:(\d+)px/.exec(st) || [0, 0])[1] >= 44);
      (x.children || []).forEach(function (c) {
        var cs = (c.getAttribute('style') || '').replace(/\s/g, '');
        dung('chữ từ 13 điểm: ' + chu(c), parseFloat((/font-size:([\d.]+)px/.exec(cs) || [0, 0])[1]) >= 13);
        /* Chữ: line-height 1 trong hàng flex canh giữa; viên số: line-height bằng chiều cao viên (số nằm giữa, ảnh 17/11 bị lệch). */
        var lh = /line-height:([\d.]+)(px)?/.exec(cs), cao = /(?:^|;)height:(\d+)px/.exec(cs);
        dung('mỗi phần trong chip canh giữa theo chiều dọc: ' + chu(c), !!lh && (lh[2] ? !!cao && lh[1] === cao[1] : lh[1] === '1'));
      });
    });
    dung('hàng chip cuộn ngang, không xuống dòng, không tràn trang 390', (mot(m.goc, '.bd-dai').children[0].getAttribute('style') || '').replace(/\s/g, '').indexOf('overflow-x:auto') >= 0);
    dung('không còn thẻ "bài chưa hẹn giờ" cũ', chu(m.goc).indexOf('bài chưa hẹn giờ ›') < 0);
    bang('đang ở Bản thảo: không chip nào tô đậm', chip.filter(function (x) { return x.getAttribute('aria-pressed') === 'true'; }).length, 0);
  });

  await ca('v670 bấm chip: mở Danh sách lọc đúng loại, chip đang chọn tô đậm, Danh sách không còn hàng chip riêng; bấm Mọi bài bỏ lọc', async function () {
    var m = dungMoi(MKT, { lich: function (ts) { var d = btMauDai(); d.xem = ts.xem; d.ds = []; d.ky_chu = '2 bài'; return d; } });
    m.g.BD.xem = 'bt';
    await m.g.scrBaiDang();
    bam(m, mot(m.goc, '[data-bdviec="chua_gio"]'));
    await choDen(function () { return goiTen(m, 'lich').length >= 2; });
    var l = goiTen(m, 'lich')[1].ts;
    bang('hỏi máy chủ Danh sách chưa hẹn giờ', [l.xem, l.trang_thai], ['ds', 'chua_gio']);
    await choDen(function () { return motCo(m.goc, '[data-bdviec="chua_gio"]', 'aria-pressed', 'true'); });
    dung('chip Chưa hẹn giờ tô đậm', !!motCo(m.goc, '[data-bdviec="chua_gio"]', 'aria-pressed', 'true'));
    bang('chỉ một chip tô đậm', m.goc.querySelectorAll('[data-bdviec]').filter(function (x) { return x.getAttribute('aria-pressed') === 'true'; }).length, 1);
    dung('Danh sách không còn hàng chip lọc riêng', !mot(m.goc, '[data-bdloctt]'));
    bam(m, mot(m.goc, '[data-bdviec=""]'));
    await choDen(function () { return goiTen(m, 'lich').length >= 3; });
    bang('Mọi bài bỏ lọc', goiTen(m, 'lich')[2].ts.trang_thai, '');
  });

  /* ---------- v670 Codex #577 vòng 2 (H8 loại 4 và 8): bấm liên tiếp khi lượt lưu trước chưa về ---------- */
  await ca('Codex #577: tích chân bài A rồi B khi lượt lưu A chưa về thì lượt sau gửi cả A và B, A không bị xoá', async function () {
    var nhan = [], nha = [];
    var b0 = baiMau({ chu_de: { ma: 'CD-001', ten: 'Giới thiệu bánh ổ', bt: '🎂', cta: ['🛒 Đặt bánh online', '📍 9 Trần Cao Vân'] }, chan_bai: [] });
    var m = dungMoi(MKT, { xem: b0, luu: function (ts) {
      var t = JSON.parse(ts.thay); nhan.push(t);
      return new Promise(function (r) { nha.push(function () { r(baiMau({ chu_de: b0.chu_de, chan_bai: t.chan_bai || [], ban_luu: 5 + nhan.length })); }); });
    } });
    await m.g.scrBaiDangSoan('BD-1');
    bam(m, mot(m.goc, '[data-bdcta="0"]'));
    await choDen(function () { return nhan.length; });
    bam(m, mot(m.goc, '[data-bdcta="1"]'));
    nha[0]();
    await choDen(function () { return nhan.length >= 2; });
    bang('lượt hai gửi cả hai câu', nhan[1] && nhan[1].chan_bai, ['🛒 Đặt bánh online', '📍 9 Trần Cao Vân']);
    /* Lượt một đã về (màn vẽ lại chỉ có A), lượt hai còn bay: thêm câu C phải tính từ A và B. */
    await choDen(function () { return (m.goc.innerHTML || '').indexOf('bdCtaMoi') >= 0 && !nha[2]; });
    mot(m.goc, '#bdCtaMoi').value = '☎ 0909 000 000';
    bam(m, mot(m.goc, '[data-bdctathem]'));
    nha[1]();
    await choDen(function () { return nhan.length >= 3; });
    bang('lượt ba giữ A và B, thêm C', nhan[2] && nhan[2].chan_bai, ['🛒 Đặt bánh online', '📍 9 Trần Cao Vân', '☎ 0909 000 000']);
    nha[2]();
    await choDen(function () { return motCo(m.goc, '[data-bdcta="1"]', 'aria-pressed', 'true'); });
    dung('màn vẽ lại hai câu đều tích', !!motCo(m.goc, '[data-bdcta="0"]', 'aria-pressed', 'true') && !!motCo(m.goc, '[data-bdcta="1"]', 'aria-pressed', 'true'));
    /* Bỏ tích A khi lượt lưu chưa về rồi tích lại: lượt cuối phải còn A. */
    bam(m, mot(m.goc, '[data-bdcta="0"]'));
    await choDen(function () { return nhan.length >= 4; });
    bam(m, mot(m.goc, '[data-bdcta="0"]'));
    nha[3]();
    await choDen(function () { return nhan.length >= 5; });
    bang('bỏ rồi tích lại: lượt cuối còn đủ ba câu', nhan[4].chan_bai.slice().sort(), ['📍 9 Trần Cao Vân', '🛒 Đặt bánh online', '☎ 0909 000 000'].sort());
  });

  await ca('Codex #577 cùng loại: đổi chủ đề sang X rồi đổi lại chủ đề cũ khi lượt lưu X chưa về thì vẫn gửi lượt đổi lại', async function () {
    var nhan = [], nha = [];
    var cd1 = { ma: 'CD-001', ten: 'Giới thiệu bánh ổ', bt: '🎂', cta: [] };
    var m = dungMoi(MKT, { xem: baiMau({ chu_de: cd1 }), chu_de_ds: cdMau(), luu: function (ts) {
      var t = JSON.parse(ts.thay); nhan.push(t);
      return new Promise(function (r) { nha.push(function () { r(baiMau({ chu_de: { ma: t.chu_de, ten: t.chu_de, cta: [] }, ban_luu: 5 + nhan.length })); }); });
    } });
    await m.g.scrBaiDangSoan('BD-1');
    bam(m, mot(m.goc, '[data-bdchude]'));
    await choDen(function () { return sheet(m) && mot(sheet(m), '[data-bdchoncd="CD-002"]'); });
    bam(m, mot(sheet(m), '[data-bdchoncd="CD-002"]'));
    await choDen(function () { return nhan.length; });
    bam(m, mot(m.goc, '[data-bdchude]'));
    await choDen(function () { return sheet(m) && mot(sheet(m), '[data-bdchoncd="CD-001"]'); });
    dung('hộp chọn đánh dấu chủ đề vừa chọn (X), không phải bản cũ', chu(mot(sheet(m), '[data-bdchoncd="CD-002"]')).indexOf('✓') >= 0);
    bam(m, mot(sheet(m), '[data-bdchoncd="CD-001"]'));
    nha[0]();
    await choDen(function () { return nhan.length >= 2; });
    bang('lượt đổi lại chủ đề cũ có gửi', nhan[1] && nhan[1].chu_de, 'CD-001');
  });

  await ca('Codex #577 cùng loại: tắt Threads trong hộp kênh khi lượt lưu trước chưa về; mở lại hộp kênh thấy đúng kênh vừa chọn, bật lại thì gửi', async function () {
    var nhan = [], nha = [];
    var m = dungMoi(MKT, { luu: function (ts) {
      var t = JSON.parse(ts.thay); nhan.push(t);
      return new Promise(function (r) { nha.push(function () { r(baiMau({ kenh_chon: t.kenh_chon || ['fb', 'th'], ban_luu: 5 + nhan.length })); }); });
    } });
    await m.g.scrBaiDangSoan('BD-1');
    m.g.bdSheetKenh();
    bam(m, mot(sheet(m), '[data-bdbatkenh="th"]'));
    bam(m, mot(sheet(m), '[data-bdxongkenh]'));
    await choDen(function () { return nhan.length; });
    bang('lượt một tắt Threads', nhan[0].kenh_chon, ['fb']);
    m.g.bdSheetKenh();
    dung('mở lại hộp kênh: Threads đang tắt', !!motCo(sheet(m), '[data-bdbatkenh="th"]', 'aria-checked', 'false'));
    bam(m, mot(sheet(m), '[data-bdbatkenh="th"]'));
    bam(m, mot(sheet(m), '[data-bdxongkenh]'));
    nha[0]();
    await choDen(function () { return nhan.length >= 2; });
    bang('bật lại Threads có gửi', nhan[1] && nhan[1].kenh_chon, ['fb', 'th']);
  });

  await ca('Codex #577 cùng loại: xếp ảnh 2 lên đầu rồi xếp lại ảnh 1 khi lượt lưu trước chưa về; đổi kiểu sang Story rồi về Bài đăng', async function () {
    var nhan = [], nha = [];
    var m = dungMoi(MKT, { luu: function (ts) {
      var t = JSON.parse(ts.thay); nhan.push(t);
      return new Promise(function (r) { nha.push(function () { r(baiMau({ ban_luu: 5 + nhan.length })); }); });
    } });
    await m.g.scrBaiDangSoan('BD-1');
    m.g.bdSheetAnh('a2');
    bam(m, mot(sheet(m), '[data-bdthu="dau"]'));
    await choDen(function () { return nhan.length; });
    bang('lượt một: ảnh 2 lên đầu', nhan[0].thu_tu_anh, ['a2', 'a1']);
    m.g.bdSheetAnh('a1');
    dung('ảnh 1 giờ là ảnh số 2, có nút Đưa lên đầu', !!mot(sheet(m), '[data-bdthu="dau"]'));
    bam(m, mot(sheet(m), '[data-bdthu="dau"]'));
    nha[0]();
    await choDen(function () { return nhan.length >= 2; });
    bang('lượt hai: ảnh 1 về đầu', nhan[1] && nhan[1].thu_tu_anh, ['a1', 'a2']);
    nha[1]();
    await choDen(function () { return !nha[2] && m.g.BD.chuoi; });
    m.g.bdSheetKieu();
    bam(m, mot(sheet(m), '[data-bdchonkieu="Story"]'));
    await choDen(function () { return nhan.length >= 3; });
    m.g.bdSheetKieu();
    bam(m, mot(sheet(m), '[data-bdchonkieu="Bài đăng"]'));
    nha[2]();
    await choDen(function () { return nhan.length >= 4; });
    bang('đổi lại Bài đăng có gửi', nhan[3] && nhan[3].kieu, 'Bài đăng');
  });

  await ca('Codex #585: hộp chọn chủ đề hơn 8 chủ đề có ô tìm; gõ không dấu là lọc, không khớp thì nói rõ, dòng Không thuộc chủ đề nào luôn còn; chọn từ kết quả lọc thì lưu đúng; 8 chủ đề trở xuống không có ô tìm', async function () {
    var ten = ['Giới thiệu bánh ổ', 'Weekend Set', 'Bánh mùa Trung thu', 'Giáng sinh', 'Tết', 'Valentine', 'Khai trương', 'Tuyển dụng', 'Hậu trường bếp', 'Khách kể chuyện', 'Sự kiện', 'Ưu đãi thành viên'];
    var cd = { ds: ten.map(function (t, i) { return { ma: 'CD-' + (i + 1), ten: t, bt: '🗂️', cta: [], so: 0 }; }), so_sao: 0, tong: 0, khong_chu_de: 0, sua: true };
    var nhan = [];
    var m = dungMoi(MKT, { chu_de_ds: cd, luu: function (ts) { nhan.push(JSON.parse(ts.thay)); return baiMau(); } });
    await m.g.scrBaiDangSoan('BD-1');
    bam(m, mot(m.goc, '[data-bdchude]'));
    await choDen(function () { return sheet(m) && mot(sheet(m), '#bdCdTim'); });
    var o = mot(sheet(m), '#bdCdTim');
    dung('12 chủ đề thì có ô tìm', !!o);
    var hien = function () { return sheet(m).querySelectorAll('[data-bdchoncd]').filter(function (b) { return b.style.display !== 'none'; }).map(function (b) { return b.getAttribute('data-bdchoncd'); }); };
    go(m, o, 'giang sinh');
    bang('gõ không dấu: chỉ còn Giáng sinh và dòng Không thuộc chủ đề nào', hien(), ['CD-4', '']);
    dung('có kết quả thì không hiện câu không khớp', mot(sheet(m), '#bdCdRong').style.display === 'none');
    go(m, o, 'xyz');
    bang('không khớp: chỉ còn dòng Không thuộc chủ đề nào', hien(), ['']);
    dung('không khớp thì nói rõ', mot(sheet(m), '#bdCdRong').style.display === 'block');
    go(m, o, 'uu dai');
    bam(m, mot(sheet(m), '[data-bdchoncd="CD-12"]'));
    await choDen(function () { return nhan.length; });
    bang('chọn từ kết quả lọc thì lưu đúng chủ đề', nhan[0] && nhan[0].chu_de, 'CD-12');
    var m2 = dungMoi(MKT, { chu_de_ds: cdMau() });
    await m2.g.scrBaiDangSoan('BD-1');
    bam(m2, mot(m2.goc, '[data-bdchude]'));
    await choDen(function () { return sheet(m2) && mot(sheet(m2), '[data-bdchoncd="CD-001"]'); });
    dung('2 chủ đề thì không có ô tìm', !mot(sheet(m2), '#bdCdTim'));
  });

  /* Codex #692 vòng 4: chạy đủ chuỗi tải ảnh trên trang (bdChonAnh -> hai lượt them_anh
     liên tiếp -> thông báo cuối), không chỉ kiểm hàm phụ. Bài Story: lượt một chỉ có a1
     (511x768, Story chọn a1, mờ nặng), lượt hai thêm a2 1080x1920 thì Story chọn a2. */
  function storyLuot(dsIg, them) {
    return baiMau(Object.assign({ kieu: 'Story', kenh_chon: ['ig'], ban: { ig: { chu: 'Bánh ig', tieu_de: '', ai: 1 } },
      cho_kenh: { ig: dsIg } }, them || {}));
  }
  async function taiHaiAnhStory(luotCuoi) {
    var lan = 0;
    var m = dungMoi(MKT, {
      xem: function () { return storyLuot([]); },
      them_anh: function () {
        lan++;
        if (lan === 1) return storyLuot([{ ten: 'a1', url: '/files/a1.jpg@BD-1', khung: '9:16', cat: true, rong: 511, cao: 768, rong_ra: 432, nguong: 1080, mo: 2, so: 0 }], { ban_luu: 6 });
        return storyLuot(luotCuoi, { ban_luu: 7 });
      }
    });
    m.g.bdTaiTep = function (f, ma) { return Promise.resolve('/files/' + f.name + '@' + ma); };
    await m.g.scrBaiDangSoan('BD-1');
    m.g.bdChonAnh();
    var inp = m.tai.body.children.filter(function (x) { return x.tagName && String(x.tagName).toLowerCase() === 'input'; }).pop();
    dung('có ô chọn tệp', !!inp);
    inp.files = [{ name: 'a1.jpg' }, { name: 'a2.jpg' }];
    await inp.onchange();
    bang('hai lượt them_anh', goiTen(m, 'them_anh').map(function (x) { return x.ts.file_url; }), ['/files/a1.jpg@BD-1', '/files/a2.jpg@BD-1']);
    return m.toast[m.toast.length - 1] || '';
  }

  await ca('Codex #692 vòng 4: tải 2 ảnh cho Story qua nút chọn ảnh, lượt cuối Story chọn ảnh lớn: thông báo cuối KHÔNG báo sẽ mờ', async function () {
    var t = await taiHaiAnhStory([{ ten: 'a2', url: '/files/a2.jpg@BD-1', khung: '9:16', cat: false, rong: 1080, cao: 1920, rong_ra: 1080, nguong: 1080, mo: 0, so: 1 }]);
    bang('thông báo cuối', t, 'Đã tải 2 ảnh');
  });

  await ca('Codex #692 vòng 4: tải 2 ảnh cho Story qua nút chọn ảnh, lượt cuối Story vẫn là ảnh nhỏ: thông báo cuối báo sẽ mờ trên Instagram', async function () {
    var t = await taiHaiAnhStory([{ ten: 'a1', url: '/files/a1.jpg@BD-1', khung: '9:16', cat: true, rong: 511, cao: 768, rong_ra: 432, nguong: 1080, mo: 2, so: 0 }]);
    bang('thông báo cuối', t, 'Đã tải 2 ảnh. 1 ảnh quá nhỏ, sẽ mờ trên Instagram: xin designer bản rộng từ 1080 px');
  });

  /* v773: người duyệt sửa ô Nội dung gốc sau khi đã soạn chữ kênh. */
  function baiLech(them) {
    return baiMau(Object.assign({ trang_thai: 'Chờ duyệt', lech: ['fb', 'th'],
      kiem: [{ muc: 'chan', chu: 'Nội dung gốc đã sửa, chữ Facebook, Threads vẫn theo bản cũ', nut: ['goc', 'Xem'] }] }, them || {}));
  }
  await ca('v773 gốc lệch: khối đỏ dưới Nội dung gốc ghi đúng kênh, ba lựa chọn có giải thích, nút Duyệt khoá; nút Xem của bảng Kiểm cuộn tới khối', async function () {
    var m = dungMoi(MKT, { xem: baiLech() });
    await m.g.scrBaiDangSoan('BD-1');
    var o = mot(m.goc, '#bdLechO');
    dung('ghi kênh lệch', chu(o).indexOf('chữ Facebook, Threads vẫn theo bản cũ') >= 0);
    dung('ba lựa chọn', !!mot(o, '[data-bdgocchep]') && !!mot(o, '[data-bdgocai]') && !!mot(o, '[data-bdgocgiu]'));
    dung('mỗi lựa chọn có giải thích', chu(o).indexOf('giữ chân bài đã tích') >= 0 && chu(o).indexOf('AI viết lại') >= 0 && chu(o).indexOf('chỉ ô gốc đổi') >= 0);
    dung('Duyệt khoá', mot(m.goc, '[data-bdduyet]').hasAttribute('disabled'));
    var cuon = 0; o.scrollIntoView = function () { cuon++; };
    bam(m, mot(m.goc, '[data-bdsua="goc"]'));
    bang('cuộn tới khối', cuon, 1);
    var m2 = dungMoi(MKT);
    await m2.g.scrBaiDangSoan('BD-1');
    bang('không lệch thì không có khối', chu(mot(m2.goc, '#bdLechO')), '');
  });

  await ca('v773 Chép xuống: hỏi lại đúng kênh, gọi dong_bo_goc cach=chep đúng số lần lưu, vẽ lại bản máy chủ trả (hết khối); bấm Thôi thì không gọi', async function () {
    var m = dungMoi(MKT, { xem: baiLech(), dong_bo_goc: baiMau({ ban_luu: 6 }) });
    await m.g.scrBaiDangSoan('BD-1');
    m.g._dongY = false;
    bam(m, mot(m.goc, '[data-bdgocchep]'));
    await cho(30);
    bang('Thôi: không gọi', goiTen(m, 'dong_bo_goc').length, 0);
    m.g._dongY = true;
    bam(m, mot(m.goc, '[data-bdgocchep]'));
    await choDen(function () { return goiTen(m, 'dong_bo_goc').length && !chu(mot(m.goc, '#bdLechO')); });
    bang('gọi', goiTen(m, 'dong_bo_goc')[0].ts, { ma: 'BD-1', ban_luu: 5, cach: 'chep' });
    dung('hỏi đúng kênh', m.hoi[m.hoi.length - 1].indexOf('Chữ Facebook, Threads sẽ được thay bằng nguyên văn nội dung gốc') >= 0);
    bang('hết khối', chu(mot(m.goc, '#bdLechO')), '');
    dung('báo đã chép', m.toast.indexOf('Đã chép nội dung gốc xuống các kênh.') >= 0);
  });

  await ca('v773 Giữ chữ các kênh: không hỏi, gọi cach=giu; AI soạn lại từ khối gọi soan_ai mọi kênh', async function () {
    var m = dungMoi(MKT, { xem: baiLech(), dong_bo_goc: baiMau({ ban_luu: 6 }) });
    await m.g.scrBaiDangSoan('BD-1');
    var hoiTruoc = m.hoi.length;
    bam(m, mot(m.goc, '[data-bdgocgiu]'));
    await choDen(function () { return goiTen(m, 'dong_bo_goc').length; });
    bang('giữ', goiTen(m, 'dong_bo_goc')[0].ts.cach, 'giu');
    bang('không hỏi', m.hoi.length, hoiTruoc);
    var m2 = dungMoi(MKT, { xem: baiLech(), soan_ai: baiMau({ ban_luu: 6 }) });
    await m2.g.scrBaiDangSoan('BD-1');
    bam(m2, mot(m2.goc, '[data-bdgocai]'));
    await choDen(function () { return goiTen(m2, 'soan_ai').length; });
    bang('AI soạn mọi kênh', goiTen(m2, 'soan_ai')[0].ts.kenh, '');
  });

  await ca('v773 gõ ô Nội dung gốc: tự lưu trả kênh lệch thì khối hiện ngay, không cần mở lại bài', async function () {
    var m = dungMoi(MKT, { luu: function () { return baiLech({ ban_luu: 6 }); } });
    await m.g.scrBaiDangSoan('BD-1');
    bang('chưa có khối', chu(mot(m.goc, '#bdLechO')), '');
    go(m, mot(m.goc, '#bdY'), 'Croissant mới');
    m.g.bdLuuNgay();
    await choDen(function () { return chu(mot(m.goc, '#bdLechO')).length; });
    dung('khối hiện', !!mot(m.goc, '[data-bdgocchep]'));
  });

  await ca('v773 dải Đã sửa: ghi ai sửa, phần nào, lúc nào, có nội dung gốc lúc gửi; bài đã duyệt (khoá) vẫn hiện', async function () {
    var ds = { nguoi: 'Người A', gd: 1, luc: '2026-11-17 16:41', phan: 'nội dung gốc, chữ Facebook', goc_truoc: 'Bản Marketing gửi' };
    var m = dungMoi(MKT, { xem: baiMau({ da_sua: ds }) });
    await m.g.scrBaiDangSoan('BD-1');
    var d = mot(m.goc, '[data-bddasua]');
    dung('tiêu đề', chu(d).indexOf('Giám đốc đã sửa bài khi duyệt') >= 0);
    dung('dòng chi tiết', chu(d).indexOf('Người A sửa nội dung gốc, chữ Facebook lúc') >= 0);
    dung('bản gửi', chu(d).indexOf('Bản Marketing gửi') >= 0);
    var m2 = dungMoi(MKT, { xem: baiMau({ da_sua: Object.assign({}, ds, { gd: 0, goc_truoc: '' }), sua: false, trang_thai: 'Đã hẹn giờ', kenh: [{ k: 'fb', tt: 'Đã hẹn giờ' }] }) });
    await m2.g.scrBaiDangSoan('BD-1');
    var d2 = mot(m2.goc, '[data-bddasua]');
    dung('bài khoá vẫn hiện, người duyệt không phải giám đốc', d2 && chu(d2).indexOf('Người duyệt đã sửa bài khi duyệt') >= 0);
    dung('không có bản gửi thì không có mục xem', !mot(d2, 'details'));
  });

  /* v774 (Marketing chê AI viết chán, không đổi được; anh chọn gói A + B + C 10/12/2026). */
  await ca('v774 Sửa bằng AI: chạm Ngắn lại, gõ góp ý, bấm Sửa theo góp ý: gửi đúng kênh, đúng bản lưu, chip và chữ; vẽ lại bản AI vừa sửa', async function () {
    var sau = baiMau({ ban_luu: 6, ban: { fb: { chu: 'Bánh fb', ai: 1 }, th: { chu: 'Threads ngắn hơn', ai: 1 } } });
    var m = dungMoi(MKT, { viet_lai_ai: sau });
    await m.g.scrBaiDangSoan('BD-1');
    bam(m, mot(m.goc, '[data-bdsuaai="th"]'));
    var sh = sheet(m);
    dung('sheet có tên kênh', chu(sh).indexOf('Sửa chữ Threads bằng AI') >= 0);
    bang('năm góp ý nhanh', sh.querySelectorAll('[data-bdgopy]').length, 5);
    bam(m, motCo(sh, '[data-bdgopy]', 'data-bdgopy', 'ngan'));
    bang('chip đã chọn', motCo(sh, '[data-bdgopy]', 'data-bdgopy', 'ngan').getAttribute('aria-pressed'), 'true');
    mot(sh, '#bdGopY').value = 'mở bằng quế Trà My';
    bam(m, mot(sh, '[data-bdsuagop]'));
    await choDen(function () { return goiTen(m, 'viet_lai_ai').length === 1 && chu(m.goc).indexOf('Threads ngắn hơn') >= 0; });
    bang('gửi đúng', goiTen(m, 'viet_lai_ai')[0].ts, { ma: 'BD-1', ban_luu: 5, kenh: 'th', nhanh: '["ngan"]', gop_y: 'mở bằng quế Trà My', kieu: 'sua' });
    dung('vẽ lại chữ mới', chu(m.goc).indexOf('Threads ngắn hơn') >= 0);
    bang('không soạn lại cả bài', goiTen(m, 'soan_ai').length, 0);
  });

  await ca('v774 Sửa bằng AI: chưa chạm góp ý, chưa gõ gì thì không gọi AI và nhắc; bỏ chọn chip thì chip về trắng', async function () {
    var m = dungMoi(MKT);
    await m.g.scrBaiDangSoan('BD-1');
    bam(m, mot(m.goc, '[data-bdsuaai="fb"]'));
    var sh = sheet(m), c = motCo(sh, '[data-bdgopy]', 'data-bdgopy', 'gan');
    bam(m, c); bam(m, c);
    bang('bỏ chọn', c.getAttribute('aria-pressed'), 'false');
    bam(m, mot(sh, '[data-bdsuagop]'));
    await cho(30);
    bang('không gọi AI', goiTen(m, 'viet_lai_ai').length, 0);
    dung('nhắc chọn góp ý', m.toast.some(function (t) { return t.indexOf('Chạm một góp ý nhanh') >= 0; }));
  });

  await ca('v774 Gợi ý 3 câu mở bài: hỏi AI kiểu mo_bai, hiện ba câu; chạm câu thứ hai thì gửi đúng câu đó cho dung_mo_bai', async function () {
    var m = dungMoi(MKT, { viet_lai_ai: { mo: ['Câu một.', 'Câu hai.', 'Câu ba.'], kenh: 'fb' }, dung_mo_bai: baiMau({ ban_luu: 6 }) });
    await m.g.scrBaiDangSoan('BD-1');
    bam(m, mot(m.goc, '[data-bdsuaai="fb"]'));
    bam(m, mot(sheet(m), '[data-bdmobai]'));
    await choDen(function () { return sheet(m) && sheet(m).querySelectorAll('[data-bdchonmo]').length === 3; });
    bang('hỏi mo_bai', goiTen(m, 'viet_lai_ai')[0].ts, { ma: 'BD-1', ban_luu: 5, kenh: 'fb', kieu: 'mo_bai' });
    bam(m, motCo(sheet(m), '[data-bdchonmo]', 'data-bdchonmo', '1'));
    await choDen(function () { return goiTen(m, 'dung_mo_bai').length === 1; });
    bang('dùng câu hai', goiTen(m, 'dung_mo_bai')[0].ts, { ma: 'BD-1', ban_luu: 5, kenh: 'fb', mo: 'Câu hai.' });
  });

  await ca('v774 Sửa bằng AI khi kênh chưa có chữ: chỉ có Soạn lại từ đầu, bấm thì soạn đúng kênh đó', async function () {
    var m = dungMoi(MKT, { xem: baiMau({ ban: { fb: { chu: 'Bánh fb' }, th: { chu: '' } } }), soan_ai: baiMau({ ban_luu: 6 }) });
    await m.g.scrBaiDangSoan('BD-1');
    bam(m, mot(m.goc, '[data-bdsuaai="th"]'));
    var sh = sheet(m);
    bang('không có ô góp ý', [sh.querySelectorAll('[data-bdgopy]').length, sh.querySelectorAll('[data-bdsuagop]').length], [0, 0]);
    bam(m, mot(sh, '[data-bdsoanmoi]'));
    await choDen(function () { return goiTen(m, 'soan_ai').length === 1; });
    bang('soạn đúng Threads', goiTen(m, 'soan_ai')[0].ts.kenh, 'th');
  });

  await ca('v774 Giọng văn AI: Marketing mở, sửa, Lưu gửi đúng thương hiệu và chữ; người không duyệt chỉ xem, không có nút Lưu', async function () {
    var m = dungMoi(MKT, { giong_ai: { hieu: 'vagabond', ten_hieu: 'The Vagabond', chu: 'Giọng cũ', rieng: 0, sua: 1, tran: 30000 },
      luu_giong_ai: { hieu: 'vagabond', ten_hieu: 'The Vagabond', chu: 'Giọng mới', rieng: 1, sua: 1 } });
    await m.g.scrBaiDangSoan('BD-1');
    bam(m, mot(m.goc, '[data-bdgiong]'));
    await choDen(function () { return sheet(m) && !!mot(sheet(m), '#bdGiongChu'); });
    var sh = sheet(m);
    dung('nói đang dùng mặc định', chu(sh).indexOf('giọng mặc định của tiệm') >= 0);
    mot(sh, '#bdGiongChu').value = 'Giọng mới';
    bam(m, mot(sh, '[data-bdluugiong]'));
    await choDen(function () { return goiTen(m, 'luu_giong_ai').length === 1; });
    bang('lưu đúng', goiTen(m, 'luu_giong_ai')[0].ts, { hieu: 'vagabond', chu: 'Giọng mới', mac_dinh: 0 });
    var n = dungMoi(['Sales Manager'], { giong_ai: { hieu: 'vagabond', ten_hieu: 'The Vagabond', chu: 'Giọng cũ', rieng: 0, sua: 0 } });
    await n.g.scrBaiDangSoan('BD-1');
    bam(n, mot(n.goc, '[data-bdgiong]'));
    await choDen(function () { return sheet(n) && !!mot(sheet(n), '#bdGiongChu'); });
    dung('chỉ xem', mot(sheet(n), '#bdGiongChu').hasAttribute('readonly') && !mot(sheet(n), '[data-bdluugiong]'));
  });

  var GOI_Y = [{ ma: 'CD-9', ten: 'Seasonal Item', bt: '🍂', hieu: 'vagabond', vi: 'Bài có chữ: giáng sinh' }, { ma: 'CD-7', ten: 'Không gian - Địa điểm', bt: '🏛️', hieu: 'vagabond', vi: 'Bài có chữ: bàn tiệc' }];

  await ca('v957 tiêu đề: bài chưa đặt thì ô trống và nói đang lấy dòng đầu; gõ thì tự lưu tieu_de; bài đã đặt thì ô có chữ', async function () {
    var m = dungMoi(MKT, { luu: baiMau({ ban_luu: 6, tieu_de: 'Bánh sáng', ten_tay: 1 }) });
    await m.g.scrBaiDangSoan('BD-1');
    var o = mot(m.goc, '#bdTen');
    bang('ô trống', o.getAttribute('value') || '', '');
    dung('nói lấy dòng đầu', chu(mot(m.goc, '#bdTenPhu')).indexOf('đang lấy dòng đầu: Croissant') >= 0);
    go(m, o, 'Bánh sáng');
    m.g.bdLuuNgay();
    await choDen(function () { return goiTen(m, 'luu').length === 1; });
    bang('gửi đúng ô', JSON.parse(goiTen(m, 'luu')[0].ts.thay), { tieu_de: 'Bánh sáng' });
    var n = dungMoi(MKT, { xem: baiMau({ tieu_de: 'Tên riêng', ten_tay: 1 }) });
    await n.g.scrBaiDangSoan('BD-1');
    bang('có chữ', mot(n.goc, '#bdTen').getAttribute('value'), 'Tên riêng');
  });

  await ca('v957 chủ đề đoán sẵn: chưa chọn thì hiện gợi ý, chạm là lưu đúng chủ đề; đã chọn thì không hiện; trong hộp Chủ đề đứng đầu kèm lý do, không lặp', async function () {
    var cd = baiMau({ ban_luu: 6, goi_y_cd: GOI_Y, chu_de: { ma: 'CD-7', ten: 'Không gian - Địa điểm', bt: '🏛️', cta: [] } });
    var ds = ['CD-1', 'CD-7', 'CD-9'].map(function (x) { return { ma: x, ten: x, bt: '', cta: [], so: 0, hieu: 'vagabond' }; });
    var m = dungMoi(MKT, { xem: baiMau({ goi_y_cd: GOI_Y }), luu: cd, chu_de_ds: { ds: ds, sua: true } });
    await m.g.scrBaiDangSoan('BD-1');
    bang('hai gợi ý', m.goc.querySelectorAll('[data-bdgoicd]').map(function (x) { return x.getAttribute('data-bdgoicd'); }), ['CD-9', 'CD-7']);
    dung('dòng Chủ đề báo có gợi ý', chu(mot(m.goc, '[data-bdchude]')).indexOf('Chưa chọn, có 2 gợi ý') >= 0);
    bam(m, mot(m.goc, '[data-bdchude]'));
    await choDen(function () { return !!sheet(m); });
    bang('gợi ý đứng đầu', sheet(m).querySelectorAll('[data-bdchoncd]').map(function (x) { return x.getAttribute('data-bdchoncd'); }), ['CD-9', 'CD-7', 'CD-1', '']);
    dung('có lý do', chu(sheet(m)).indexOf('Gợi ý cho bài này. Bài có chữ: giáng sinh') >= 0);
    sheet(m).remove();
    bam(m, motCo(m.goc, '[data-bdgoicd]', 'data-bdgoicd', 'CD-7'));
    await choDen(function () { return goiTen(m, 'luu').length === 1 && !m.goc.querySelectorAll('[data-bdgoicd]').length; });
    bang('lưu chủ đề', JSON.parse(goiTen(m, 'luu')[0].ts.thay), { chu_de: 'CD-7' });
    bang('chọn rồi thì hết gợi ý', m.goc.querySelectorAll('[data-bdgoicd]').length, 0);
  });

  await ca('v957 gõ nội dung: tự lưu trả gợi ý thì khối hiện ngay, không vẽ lại màn; gợi ý không đổi thì nút giữ nguyên (lần chạm không mất)', async function () {
    var m = dungMoi(MKT, { luu: baiMau({ ban_luu: 6, y_chinh: 'Giáng sinh', goi_y_cd: GOI_Y }) });
    await m.g.scrBaiDangSoan('BD-1');
    var o = mot(m.goc, '#bdY');
    go(m, o, 'Giáng sinh'); m.g.bdLuuNgay();
    await choDen(function () { return m.goc.querySelectorAll('[data-bdgoicd]').length === 2; });
    dung('dòng Chủ đề báo ngay', chu(mot(m.goc, '#bdCdTrong')).indexOf('có 2 gợi ý') >= 0);
    dung('ô nội dung không bị vẽ lại', mot(m.goc, '#bdY') === o);
    var nut = mot(m.goc, '[data-bdgoicd]');
    go(m, o, 'Giáng sinh '); m.g.bdLuuNgay();
    await choDen(function () { return goiTen(m, 'luu').length === 2; });
    await cho(30);
    dung('nút vẫn là nút cũ', mot(m.goc, '[data-bdgoicd]') === nut);
  });

  await ca('v957 Gợi ý tiêu đề: hiện ba tiêu đề, chủ đề AI chọn đứng trước; chạm tiêu đề hai thì lưu đúng; nội dung đổi thì gợi ý cũ không dùng; nội dung trống thì không gọi AI', async function () {
    var m = dungMoi(MKT, { xem: baiMau({ goi_y_cd: GOI_Y }), luu: baiMau({ ban_luu: 6, tieu_de: 'Hai', ten_tay: 1, goi_y_cd: GOI_Y }),
      goi_y_ai: { y_chinh: 'Croissant ra lò', tieu_de: ['Một', 'Hai', 'Ba'], chu_de: [{ ma: 'CD-7', ten: 'Không gian - Địa điểm', bt: '🏛️', vi: 'AI đọc bài và chọn' }] } });
    await m.g.scrBaiDangSoan('BD-1');
    bam(m, mot(m.goc, '[data-bdgoiten]'));
    await choDen(function () { return m.goc.querySelectorAll('[data-bdchonten]').length === 3; });
    bang('AI trước, không lặp', m.goc.querySelectorAll('[data-bdgoicd]').map(function (x) { return x.getAttribute('data-bdgoicd'); }), ['CD-7', 'CD-9']);
    bang('chưa ghi gì', goiTen(m, 'luu').length, 0);
    bam(m, motCo(m.goc, '[data-bdchonten]', 'data-bdchonten', '1'));
    await choDen(function () { return goiTen(m, 'luu').length === 1 && mot(m.goc, '#bdTen').getAttribute('value') === 'Hai'; });
    bang('lưu tiêu đề hai', JSON.parse(goiTen(m, 'luu')[0].ts.thay), { tieu_de: 'Hai' });
    bang('chọn xong thì danh sách đóng', m.goc.querySelectorAll('[data-bdchonten]').length, 0);
    m.g.BD.aiGoi['BD-1'] = { y: 'nội dung cũ', tieu_de: ['Cũ'], chu_de: [] };
    bang('nội dung đã khác: bỏ gợi ý', m.g.bdTenDs(m.g.BD.bai), '');
    var n = dungMoi(MKT, { xem: baiMau({ y_chinh: '', tieu_de: '' }) });
    await n.g.scrBaiDangSoan('BD-1');
    bam(n, mot(n.goc, '[data-bdgoiten]'));
    await cho(30);
    bang('không gọi AI', goiTen(n, 'goi_y_ai').length, 0);
  });

  await ca('v957 Codex #944: sửa nội dung thì tiêu đề AI cũ mất ngay trước cả khi lưu; chủ đề gợi ý cũ không còn hợp thì không lưu', async function () {
    var moi = baiMau({ ban_luu: 6, y_chinh: 'Tuyển dụng thợ bánh', goi_y_cd: [GOI_Y[1]] });
    var m = dungMoi(MKT, { xem: baiMau({ goi_y_cd: GOI_Y }), luu: moi,
      goi_y_ai: { y_chinh: 'Croissant ra lò', tieu_de: ['Một', 'Hai', 'Ba'], chu_de: [] } });
    await m.g.scrBaiDangSoan('BD-1');
    bam(m, mot(m.goc, '[data-bdgoiten]'));
    await choDen(function () { return m.goc.querySelectorAll('[data-bdchonten]').length === 3; });
    go(m, mot(m.goc, '#bdY'), 'Tuyển dụng thợ bánh');
    bang('mất ngay khi gõ', m.goc.querySelectorAll('[data-bdchonten]').length, 0);
    bang('không còn lựa chọn nào để lưu', m.g.bdAiGoi(m.g.BD.bai).tieu_de.length, 0);
    bang('chưa lưu gì', goiTen(m, 'luu').length, 0);
    var cdCu = m.goc.querySelectorAll('[data-bdgoicd]')[0];
    bang('chạm chủ đề cũ', cdCu.getAttribute('data-bdgoicd'), GOI_Y[0].ma);
    bam(m, cdCu);
    await choDen(function () { return m.goc.querySelectorAll('[data-bdgoicd]').length === 1; });
    await cho(30);
    bang('chỉ lưu nội dung, không lưu chủ đề hay tiêu đề cũ', goiTen(m, 'luu').map(function (x) { return JSON.parse(x.ts.thay); }), [{ y_chinh: 'Tuyển dụng thợ bánh' }]);
    bam(m, mot(m.goc, '[data-bdgoicd]'));
    await choDen(function () { return goiTen(m, 'luu').length === 2; });
    bang('chọn lại thì lưu', JSON.parse(goiTen(m, 'luu')[1].ts.thay), { chu_de: GOI_Y[1].ma });
  });

  await ca('v957 Codex #944: nội dung đổi trong lúc AI đọc thì không hiện tiêu đề của nội dung cũ', async function () {
    var m = dungMoi(MKT, { goi_y_ai: { y_chinh: 'Nội dung lúc AI đọc', tieu_de: ['Một'], chu_de: [] } });
    await m.g.scrBaiDangSoan('BD-1');
    bam(m, mot(m.goc, '[data-bdgoiten]'));
    await choDen(function () { return goiTen(m, 'goi_y_ai').length === 1; });
    await cho(30);
    bang('không hiện', m.goc.querySelectorAll('[data-bdchonten]').length, 0);
  });

  await ca('v957 Điền giúp cả bài: một lần bấm gọi điền ô rồi soạn chữ kênh trống bằng số lần lưu mới; hiện bảng đã điền; ẩn được; tiêu đề khác vẫn đổi được', async function () {
    var sau = baiMau({ ban_luu: 7, tieu_de: 'Một', ten_tay: 1, the: ['noel'], hen_luc: '2026-12-23 07:30', chu_de: { ma: 'CD-7', ten: 'Không gian', bt: '', cta: [] }, kenh_trong: ['fb', 'ig'] });
    var m = dungMoi(MKT, { xem: baiMau({ kenh_trong: ['fb', 'ig'] }),
      dien_giup: Object.assign({}, sau, { da_dien: [['Tiêu đề', 'Một'], ['Thẻ', '#noel']], goi_y: { y_chinh: sau.bai.y_chinh, tieu_de: ['Hai'] } }),
      soan_ai: baiMau(Object.assign({}, sau.bai, { ban_luu: 8, kenh_trong: [] })) });
    await m.g.scrBaiDangSoan('BD-1');
    bam(m, mot(m.goc, '[data-bddien]'));
    await choDen(function () { return m.goc.querySelectorAll('[data-bdandien]').length === 1; });
    bang('điền ô một lượt', goiTen(m, 'dien_giup').length, 1);
    bang('soạn chữ', goiTen(m, 'soan_ai').map(function (x) { return [x.ts.ban_luu, x.ts.chi_trong]; }), [[7, 1]]);
    bang('không tự duyệt', goiTen(m, 'duyet').length + goiTen(m, 'gui_giam_doc').length, 0);
    var t = chu(m.goc);
    dung('bảng đã điền', t.indexOf('vừa điền 3 ô') >= 0 && t.indexOf('#noel') >= 0 && t.indexOf('Chữ kênh') >= 0);
    dung('tiêu đề khác', t.indexOf('Tiêu đề khác, chạm để đổi') >= 0);
    bam(m, mot(m.goc, '[data-bdandien]'));
    bang('ẩn bảng', m.goc.querySelectorAll('[data-bdandien]').length, 0);
    await m.g.scrBaiDangSoan('BD-1', baiMau(Object.assign({}, sau.bai, { kenh_trong: [] })));
    bang('đủ ô thì không có nút', m.goc.querySelectorAll('[data-bddien]').length, 0);
  });

  await ca('Codex #944 vòng 2: lượt soạn chữ lỗi thì vẫn thấy ô đã điền VÀ còn nút để điền tiếp kênh trống; ẩn bảng xong nút vẫn còn; bấm tiếp chỉ gọi kênh trống', async function () {
    var sau = baiMau({ ban_luu: 7, tieu_de: 'Một', ten_tay: 1, the: ['noel'], hen_luc: '2026-12-23 07:30', chu_de: { ma: 'CD-7', ten: 'Không gian', bt: '', cta: [] }, kenh_trong: ['fb', 'ig'] });
    var lan = 0, m = dungMoi(MKT, { xem: baiMau({ kenh_trong: ['fb', 'ig'] }),
      dien_giup: function () { return Object.assign({}, sau, { da_dien: lan ? [] : [['Tiêu đề', 'Một']], goi_y: { y_chinh: '', tieu_de: [] } }); },
      soan_ai: function () { if (lan++ < 2) throw new Error('hết thời gian'); return baiMau(Object.assign({}, sau.bai, { ban_luu: 8, kenh_trong: [] })); } });
    await m.g.scrBaiDangSoan('BD-1');
    bam(m, mot(m.goc, '[data-bddien]'));
    await choDen(function () { return m.goc.querySelectorAll('[data-bdandien]').length === 1; });
    bang('lỗi: còn nút', m.goc.querySelectorAll('[data-bddien]').length, 1);
    dung('tên nút', chu(m.goc).indexOf('Điền tiếp ô còn trống') >= 0 && chu(m.goc).indexOf('Chữ kênh') < 0 && chu(m.goc).indexOf('còn thiếu chữ Facebook') >= 0);
    bam(m, mot(m.goc, '[data-bddien]'));
    await choDen(function () { return lan === 2; }); await cho(30);
    dung('bấm tiếp lúc bảng còn mở: dòng lần trước còn', chu(m.goc).indexOf('vừa điền 1 ô') >= 0);
    bam(m, mot(m.goc, '[data-bdandien]'));
    bang('ẩn bảng: còn nút', [m.goc.querySelectorAll('[data-bdandien]').length, m.goc.querySelectorAll('[data-bddien]').length], [0, 1]);
    dung('ẩn bảng: tên nút về như đầu', chu(m.goc).indexOf('Điền giúp cả bài') >= 0 && chu(m.goc).indexOf('Điền tiếp') < 0);
    bam(m, mot(m.goc, '[data-bddien]'));
    await choDen(function () { return m.goc.querySelectorAll('[data-bdandien]').length === 1; });
    bang('bấm tiếp', goiTen(m, 'soan_ai').map(function (x) { return x.ts.chi_trong; }), [1, 1, 1]);
    bang('đủ ô thì hết nút', m.goc.querySelectorAll('[data-bddien]').length, 0);
  });

  await ca('v978: AI trả lời hỏng cả hai lượt thì màn báo rõ ô nào chưa điền được, nút điền tiếp vẫn còn', async function () {
    var sau = baiMau({ ban_luu: 7, chu_de: { ma: 'CD-7', ten: 'Không gian', bt: '', cta: [] }, hen_luc: '2026-12-23 07:30', kenh_trong: [] });
    var m = dungMoi(MKT, { xem: baiMau({ kenh_trong: [] }), dien_giup: Object.assign({}, sau, { ai_hong: 1, da_dien: [['Chủ đề', 'Không gian']], goi_y: { y_chinh: '', tieu_de: [] } }) });
    await m.g.scrBaiDangSoan('BD-1');
    bam(m, mot(m.goc, '[data-bddien]'));
    await choDen(function () { return m.goc.querySelectorAll('[data-bdandien]').length === 1; });
    dung('câu báo', chu(m.goc).indexOf('AI chưa trả lời đúng dạng') >= 0);
    bang('còn nút', m.goc.querySelectorAll('[data-bddien]').length, 1);
  });

  await ca('v957 Điền giúp cả bài: sửa ở máy khác thì không soạn chữ tiếp; nội dung trống thì không gọi; đủ chữ thì chỉ một lượt', async function () {
    var m = dungMoi(MKT, { xem: baiMau({ kenh_trong: ['fb'] }), dien_giup: Object.assign({ xung_dot: 1 }, baiMau({ ban_luu: 9, kenh_trong: ['fb'] })) });
    await m.g.scrBaiDangSoan('BD-1');
    bam(m, mot(m.goc, '[data-bddien]'));
    await choDen(function () { return goiTen(m, 'dien_giup').length === 1; }); await cho(30);
    bang('dừng', [goiTen(m, 'soan_ai').length, m.goc.querySelectorAll('[data-bdandien]').length], [0, 0]);
    var n = dungMoi(MKT, { xem: baiMau({ y_chinh: '' }) });
    await n.g.scrBaiDangSoan('BD-1');
    bam(n, mot(n.goc, '[data-bddien]')); await cho(30);
    bang('trống', goiTen(n, 'dien_giup').length, 0);
    var d = baiMau({ ban_luu: 6, kenh_trong: [] });
    var o = dungMoi(MKT, { xem: baiMau({ kenh_trong: [] }), dien_giup: Object.assign({ da_dien: [], goi_y: { y_chinh: '', tieu_de: [] } }, d) });
    await o.g.scrBaiDangSoan('BD-1');
    bam(o, mot(o.goc, '[data-bddien]'));
    await choDen(function () { return o.goc.querySelectorAll('[data-bdandien]').length === 1; });
    bang('không soạn chữ', goiTen(o, 'soan_ai').length, 0);
  });

  await ca('v957 Story: có ô tiêu đề và gợi ý chủ đề, không có nút AI; bài đã duyệt chỉ hiện tiêu đề, không có ô gõ hay gợi ý', async function () {
    var m = dungMoi(MKT, { xem: baiMau({ kieu: 'Story', y_chinh: '', tieu_de: '', goi_y_cd: GOI_Y, kenh_chon: ['fb'] }) });
    await m.g.scrBaiDangSoan('BD-1');
    bang('Story', [m.goc.querySelectorAll('#bdTen').length, m.goc.querySelectorAll('[data-bdgoiten]').length, m.goc.querySelectorAll('[data-bdgoicd]').length], [1, 0, 2]);
    var n = dungMoi(MKT, { xem: baiMau({ sua: false, trang_thai: 'Đã đăng', tieu_de: 'Tên đã đặt', ten_tay: 1, goi_y_cd: [] }) });
    await n.g.scrBaiDangSoan('BD-1');
    dung('bài khoá không mời chọn gợi ý', chu(n.goc).indexOf('gợi ý') < 0);
    bang('khoá', [n.goc.querySelectorAll('#bdTen').length, n.goc.querySelectorAll('[data-bdgoicd]').length], [0, 0]);
    dung('thấy tiêu đề', chu(n.goc).indexOf('Tên đã đặt') >= 0);
  });

  /* ---------- v1310 Kho story, Dùng lại, Đăng tay để gắn sticker ---------- */
  function khoMau() {
    var han = function (k, chu) { return { k: k, chu: chu, kieu: '', ngay: '' }; };
    return Object.assign(lichMau(), { xem: 'bt', hom_nay: '2026-11-15', bt: [], ky_chu: '', chon_cd: 'CD-ST', chon_the: '',
      chu_de: { ds: [{ ma: 'CD-ST', ten: 'Story', bt: '', story: 1, so: 0, hieu: 'vagabond' }, { ma: 'CD-2', ten: 'Mùa', bt: '', story: 0, so: 0, hieu: 'vagabond' }], so_sao: 0, tong: 0, khong_chu_de: 0, sua: false },
      kho: [{ name: 'ST-1', tieu_de: 'Vượng lai', anh: '/f/1.jpg', luc: '2026-11-10 09:00', so_lan: 2, kenh: [{ k: 'ig' }], hieu: 'vagabond', han: han('con', 'Dùng quanh năm'), khong_mon: 0, mon: [{ ma: 'M1', ten: 'Vượng lai', anh: '', ngung: 1 }] },
        { name: 'ST-2', tieu_de: 'Hộp Tết', anh: '', luc: '2026-07-01 09:00', so_lan: 1, kenh: [{ k: 'fb' }], hieu: 'vagabond', han: han('het', 'Hết hạn 01/09/2026'), khong_mon: 0, mon: [] },
        { name: 'ST-3', tieu_de: 'Không gian', anh: '', luc: '2026-09-15 09:00', so_lan: 1, kenh: [], hieu: 'vagabond', han: han('chua', 'Chưa kiểm hạn'), khong_mon: 1, mon: [] }] });
  }
  function themKho(m) {
    m.g.dsCongCu = function (cc) { m.cc = cc; return '<div id="cc"></div>'; };
    m.g.dsCongCuNoi = function (b, cc, fn) { m.loc = fn; };
    m.g.anhMon = function () { return '<i></i>'; };
    m.g.vgbChonMon = function (o) { m.oChon = o; return Promise.resolve([{ ma: 'M1' }, { ma: 'M2' }]); };
    return m;
  }
  function story(them) {
    return baiMau(Object.assign({ kieu: 'Story', kenh_chon: ['ig'], ban: {}, cho_kenh: { ig: [{ ten: 'a1', url: '/f/1.jpg', khung: '9:16' }] },
      mon: [], khong_mon: 0, han: { kieu: 'Chưa kiểm', ngay: '', k: 'chua', chu: 'Chưa kiểm hạn' }, dang_tay: 0, link_gan: '', dung_lai_duoc: 0 }, them || {}));
  }
  var KS = 'vagabond.kho_story.';
  function goiKs(m, t) { return m.goi.filter(function (x) { return x.duong === KS + t; }).map(function (x) { return x.ts; }); }

  await ca('v1310 thẻ Đã đăng chỉ có ở chủ đề Story; bấm thì hỏi máy chủ kho=1; lọc hạn, món, lúc đăng đúng dòng; đổi chủ đề thì về Bản thảo', async function () {
    var m = themKho(dungMoi(MKT, { lich: function (ts) { var d = khoMau(); if (!+ts.kho) d.kho = null; return d; } }));
    m.g.BD.xem = 'bt'; m.g.BD.cd = 'CD-2';
    await m.g.scrBaiDang();
    dung('chủ đề khác không có thẻ', !mot(m.goc, '[data-bdkho="1"]'));
    m.g.BD.cd = 'CD-ST';
    await m.g.scrBaiDang();
    bam(m, mot(m.goc, '[data-bdkho="1"]'));
    await choDen(function () { return !!mot(m.goc, '[data-bddunglai]'); });
    bang('hỏi kho', goiTen(m, 'lich').pop().ts.kho, 1);
    var thay = function () { return m.goc.querySelectorAll('[data-bddunglai]').map(function (x) { return x.getAttribute('data-bddunglai'); }); };
    bang('đủ ba, số đếm', [thay(), m.cc.chang.dem], [['ST-1', 'ST-2', 'ST-3'], { tat_ca: 3, con: 1, het: 1, chua: 1 }]);
    dung('ghi số lần đăng, món ngừng bán', chu(m.goc).indexOf('đã đăng 2 lần') >= 0 && chu(m.goc).indexOf('(ngừng bán)') >= 0);
    m.loc('chang', 'het'); await cho(5); bang('hết hạn', thay(), ['ST-2']);
    m.loc('chang', ''); m.loc('mon', '-'); await cho(5); bang('không gắn món', thay(), ['ST-3']);
    m.loc('mon', '?'); await cho(5); bang('chưa ghi món', thay(), ['ST-2']);
    m.loc('mon', 'M1'); await cho(5); bang('theo món', thay(), ['ST-1']);
    m.loc('mon', ''); m.loc('luc', 'vua'); await cho(5); bang('1 đến 3 tháng', thay(), ['ST-3']);
    m.loc('luc', '');
    bang('mốc 30, 90 ngày', ['2026-10-16', '2026-10-15', '2026-08-17', '2026-08-16', ''].map(function (d) { return m.g.ksLuc(d, '2026-11-15'); }), ['moi', 'vua', 'vua', 'lau', 'lau']);
  });

  await ca('v1310 Dùng lại: mở bản nháp máy chủ trả; hình hết hạn thì hỏi trước, bấm Thôi thì không tạo; bấm liền hai lần chỉ gọi một lần', async function () {
    var m = themKho(dungMoi(MKT, { lich: khoMau() }));
    var api = m.g.api;
    m.g.api = function (d, ts) { if (d === KS + 'dung_lai') { m.goi.push({ duong: d, ts: ts }); return cho(20).then(function () { return Object.assign(story({ name: 'ST-MOI' }), { da_co: ts.ma === 'ST-3' ? 1 : 0 }); }); } return api(d, ts); };
    m.g.BD.xem = 'bt'; m.g.BD.cd = 'CD-ST'; m.g.BD.kho = 1;
    await m.g.scrBaiDang();
    m.g._dongY = false;
    bam(m, mot(m.goc, '[data-bddunglai="ST-2"]')); await cho(40);
    bang('hết hạn, bấm Thôi', [m.hoi.length, goiKs(m, 'dung_lai').length], [1, 0]);
    var n1 = mot(m.goc, '[data-bddunglai="ST-1"]');
    bam(m, n1); bam(m, n1);
    await choDen(function () { return m.g.BD.bai && m.g.BD.bai.name === 'ST-MOI'; });
    bang('một lời gọi, không hỏi thêm', [goiKs(m, 'dung_lai'), m.hoi.length], [[{ ma: 'ST-1' }], 1]);
  });

  await ca('v1310 màn soạn Story: ghi món, hạn dùng gọi đúng máy chủ; bài thường không có các dòng này; story đã đăng vẫn ghi được và có nút Dùng lại', async function () {
    var b = themKho(dungMoi(MKT, { xem: baiMau() }));
    await b.g.scrBaiDangSoan('BD-1');
    dung('bài thường không có', !mot(b.goc, '[data-ksmon]') && !mot(b.goc, '[data-kstay]'));
    var m = themKho(dungMoi(MKT, { xem: story({ sua: false, trang_thai: 'Đã đăng', dung_lai_duoc: 1 }) }));
    m.g.api = (function (api) { return function (d, ts) { if (d === KS + 'ghi') { m.goi.push({ duong: d, ts: ts }); return Promise.resolve(story({ sua: false, trang_thai: 'Đã đăng', dung_lai_duoc: 1 })); } return api(d, ts); }; })(m.g.api);
    await m.g.scrBaiDangSoan('BD-1');
    dung('nút Dùng lại', !!mot(m.goc, '[data-bddunglai]'));
    bam(m, mot(m.goc, '[data-ksmon]')); bam(m, mot(sheet(m), '[data-ksthem]'));
    await choDen(function () { return goiKs(m, 'ghi').length === 1; });
    bang('thêm hai món, chọn nhiều', [goiKs(m, 'ghi')[0], m.oChon.nhieu], [{ ma: 'BD-1', them: '["M1","M2"]' }, true]);
    await cho(5);
    m.g._link = '2027-02-06';
    bam(m, mot(m.goc, '[data-kshan]')); bam(m, motCo(sheet(m), '[data-kschonhan]', 'data-kschonhan', 'Dùng tới ngày'));
    await choDen(function () { return goiKs(m, 'ghi').length === 2; });
    bang('hạn', goiKs(m, 'ghi')[1], { ma: 'BD-1', han_kieu: 'Dùng tới ngày', han_ngay: '2027-02-06' });
  });

  await ca('v1310 Đăng tay để gắn sticker: bật thì lưu dang_tay=1; đang bật thì có dòng Link, xem trước nói đăng tay; chờ đăng tay thì chép LINK vào app, không chép chữ', async function () {
    var m = themKho(dungMoi(MKT, { xem: story(), luu: story({ dang_tay: 1, link_gan: 'https://vi-du.test/banh', ban_luu: 6 }) }));
    await m.g.scrBaiDangSoan('BD-1');
    dung('chưa bật thì chưa có dòng Link', !mot(m.goc, '[data-kslink]'));
    bam(m, mot(m.goc, '[data-kstay]'));
    await choDen(function () { return !!mot(m.goc, '[data-kslink]'); });
    bang('lưu', JSON.parse(goiTen(m, 'luu')[0].ts.thay), { dang_tay: 1 });
    dung('xem trước nói đăng tay', chu(mot(m.goc, '[data-bdthe="ig"]')).indexOf('Đăng tay: gắn sticker') >= 0);
    bam(m, mot(m.goc, '[data-kstay]'));
    await choDen(function () { return goiTen(m, 'luu').length === 2; });
    bang('tắt', JSON.parse(goiTen(m, 'luu')[1].ts.thay), { dang_tay: 0 });
    var chep = [];
    m.g.bdChepChu = function (c) { chep.push(c); return Promise.resolve(true); };
    m.g.fetch = function () { return Promise.reject(new Error('không mạng')); };
    m.g.open = function () {};
    m.g.BD.bai = story({ sua: false, trang_thai: 'Chờ đăng tay', dang_tay: 1, link_gan: 'https://vi-du.test/banh', y_chinh: 'chữ gốc', kenh: [{ k: 'ig', tt: 'Chờ đăng tay' }] }).bai;
    try { await m.g.bdMoTay('ig'); } catch (e) { if (!chep.length) throw e; }
    bang('chép link', chep, ['https://vi-du.test/banh']);
  });

  console.log('\n' + ket.dat + ' ca đạt, ' + ket.hong + ' ca hỏng.');
  process.exit(ket.hong ? 1 : 0);
})();
