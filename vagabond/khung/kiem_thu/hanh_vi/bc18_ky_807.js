/* Ca kiểm HÀNH VI v807: màn BC18 "Dữ liệu hao hụt" mở từ link tin Zalo thứ Hai.
 *
 * Nạp THẬT 14-bao-cao.js vào node với khung màn giả, địa chỉ giả như khi bấm link trong tin,
 * máy chủ giả trả dữ liệu giả. Hàm vgbApDiaChi và nhánh BCHH của vgbGo lấy NGUYÊN VĂN từ
 * 02-trang-chu.js (cắt theo tên hàm) để kiểm đường địa chỉ thật, không chép lại.
 * Kiểm: link mang kỳ mở đúng kỳ kể cả tuần cũ; địa chỉ lạ bị bỏ; không có kỳ thì tuần trước như
 * cũ; F5 (địa chỉ ghi lại kỳ đang hiện); chữ phạm vi riêng của BC18, ghi chú giờ đọc; không có
 * dòng TỔNG giả khi cột Số khác đơn vị; BC17 giữ chữ cũ.
 *
 * Chạy:  node vagabond/khung/kiem_thu/hanh_vi/bc18_ky_807.js
 */
'use strict';

var fs = require('fs');
var path = require('path');
var vm = require('vm');

var GOC = path.resolve(__dirname, '..', '..', '..', '..');
function doc(t) { return fs.readFileSync(path.join(GOC, 'vagabond', 'public', 'js', 'bep', t), 'utf8'); }
/* Cắt nguyên văn một hàm khai báo cấp cao nhất trong tệp nguồn. */
function catHam(nguon, ten) {
  var i = nguon.indexOf('function ' + ten + '(');
  if (i < 0) throw new Error('không thấy hàm ' + ten);
  var j = nguon.indexOf('\n}\n', i);
  return nguon.slice(i, j + 2);
}

function moi(duong, tim, traLoi, nac) {
  var ra = { go: [], api: [], html: '', thay: [] };
  var g = {
    ra: ra, console: console, Promise: Promise, JSON: JSON, Math: Math, Date: Date, String: String, Object: Object,
    Number: Number, isNaN: isNaN, parseInt: parseInt, encodeURIComponent: encodeURIComponent, URLSearchParams: URLSearchParams,
    location: { pathname: duong, search: tim },
    history: { state: null, replaceState: function (s, t, u) { ra.thay.push(u); var q = u.indexOf('?'); g.location.pathname = q < 0 ? u : u.slice(0, q); g.location.search = q < 0 ? '' : u.slice(q); } },
    window: {},
    h: function (s) { return (s == null ? '' : String(s)).replace(/[&<>"']/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]; }); },
    money: function (n) { return String(n); },
    today: function () { return '2026-12-21'; },
    addDays: function (d, n) { var x = new Date(d + 'T00:00:00Z'); x.setUTCDate(x.getUTCDate() + n); return x.toISOString().slice(0, 10); },
    posChipNut: function (attr, chu, dang) { return '<button ' + attr + ' data-dang="' + (dang ? 1 : 0) + '">' + g.h(chu) + '</button>'; },
    kmHangChip: function (x) { return '<div class="hang">' + x + '</div>'; },
    frame: function (t, html) { ra.t = t; ra.html = html; return { querySelector: function () { return null; } }; },
    toast: function () {}, busy: function () {},
    go: function (f, thay) { ra.go.push({ f: f, thay: !!thay }); },
    api: function (m, a) { ra.api.push([m, a]); return traLoi(m, a); },
    vgbNacDuong: function () { return nac || ''; },
    VGB_DUONG: { 'du-lieu-hao-hut': 'BCHH', 'viec-duoc-nhac': 'VDN' },
    vgbGocApp: function () { return '/bep'; },
    document: { getElementById: function () { return null; } }
  };
  vm.createContext(g); require('./loc_gon_that.js')(g);
  vm.runInContext(doc('14-bao-cao.js'), g, { filename: '14-bao-cao.js' });
  var tc = doc('02-trang-chu.js');
  vm.runInContext(catHam(tc, 'vgbApDiaChi'), g, { filename: '02-trang-chu.js#vgbApDiaChi' });
  /* Nhánh BCHH của vgbGo, nguyên văn. */
  var m = tc.match(/\n  if \(k === 'BCHH'\) \{\n[\s\S]*?\n  \}\n/);
  if (!m) throw new Error('không thấy nhánh BCHH trong vgbGo');
  vm.runInContext('function moBchh(k) {' + m[0] + '}', g, { filename: '02-trang-chu.js#BCHH' });
  return g;
}

var ket = { dat: 0, hong: 0 }, cho = [];
function dung(mo, dk) { if (!dk) throw new Error(mo); }
function ca(ten, ham) {
  cho.push(Promise.resolve().then(ham).then(function () { ket.dat++; console.log('  DAT   ' + ten); },
    function (e) { ket.hong++; console.log('  HONG  ' + ten + '\n        ' + e.message); }));
}

function kq18(tu, den) {
  return { ma: 'BC18', ten: 'Dữ liệu hao hụt', ic: '⚖️', mo: 'mô tả', nhan_ky: tu + ' - ' + den, tu: tu, den: den, khong_loc: 1,
    pham_vi: 'Bán và lệnh theo ngày ghi sổ trong kỳ; tồn, giá vốn, công thức là số lúc đọc.',
    loc_mo: 'Báo cáo này tính cho cả công ty, không lọc theo điểm bán.',
    ghi_chu: 'Đọc lúc 08:00 14/12. Hết dòng cảnh báo chưa có nghĩa là đủ dữ liệu tính hao hụt.',
    cot: [{ k: 'muc', nhan: 'Việc cần kiểm', kieu: 'chu' }, { k: 'so', nhan: 'Số', kieu: 'so', kc: 1 }, { k: 'dv', nhan: 'Đơn vị', kieu: 'chu' }],
    dong: [{ muc: 'Bánh giữ tồn', so: 20, dv: 'cái' }, { muc: 'Món không giữ tồn', so: 32, dv: 'phần' }],
    cong: {}, diem_ban: [] };
}

ca('link tin tuần cũ mở đúng kỳ của tin (mở muộn sang tuần sau vẫn đúng)', function () {
  var g = moi('/du-lieu-hao-hut', '?tu=2026-12-07&den=2026-12-13', function () { return Promise.resolve(kq18('2026-12-07', '2026-12-13')); }, 'du-lieu-hao-hut');
  g.moBchh('BCHH');
  dung('mở màn báo cáo', g.ra.go.length === 1 && g.ra.go[0].f === g.scrBaoCaoXem);
  dung('đúng BC18', g.bcMa === 'BC18');
  var ts = g.bcThamSo();
  dung('kỳ tuỳ chọn đúng ngày của tin: ' + JSON.stringify(ts), ts.ky === 'tuy_chon' && ts.tu === '2026-12-07' && ts.den === '2026-12-13');
  dung('kỳ trên địa chỉ chỉ dùng một lần', g.BCHH_KY === null);
});

ca('không có kỳ trên địa chỉ: tuần trước như cũ; địa chỉ lạ bị bỏ', function () {
  var g = moi('/du-lieu-hao-hut', '', function () { return Promise.resolve(kq18('a', 'b')); });
  g.moBchh('BCHH');
  var ts = g.bcThamSo();
  dung('tuần trước: ' + JSON.stringify(ts), ts.ky === 'tuan' && ts.moc === '2026-12-14');
  dung('ngày sai dạng', g.bchhTuDiaChi('?tu=07/12/2026&den=2026-12-13', '/du-lieu-hao-hut') === null);
  dung('từ sau đến', g.bchhTuDiaChi('?tu=2026-12-14&den=2026-12-13', '/du-lieu-hao-hut') === null);
  dung('chèn mã', g.bchhTuDiaChi('?tu=2026-12-07<x>&den=2026-12-13', '/du-lieu-hao-hut') === null);
  dung('đường khác không đọc', g.bchhTuDiaChi('?tu=2026-12-07&den=2026-12-13', '/bao-cao') === null);
  dung('có dấu / cuối vẫn nhận', !!g.bchhTuDiaChi('?tu=2026-12-07&den=2026-12-13', '/du-lieu-hao-hut/'));
});

ca('sau khi tải, địa chỉ ghi lại kỳ đang hiện (F5, đăng nhập lại giữ kỳ); màn khác không bị đổi', function () {
  var g = moi('/du-lieu-hao-hut', '?tu=2026-12-07&den=2026-12-13', function () { return Promise.resolve(kq18('2026-12-07', '2026-12-13')); }, 'du-lieu-hao-hut');
  g.moBchh('BCHH');
  /* Khởi động app đặt lại địa chỉ về /bep (reset/boot): sau khi tải xong phải ghi lại kỳ. */
  g.location.pathname = '/bep'; g.location.search = '';
  return g.scrBaoCaoXem().then(function () {
    dung('địa chỉ có kỳ: ' + JSON.stringify(g.ra.thay), g.ra.thay[g.ra.thay.length - 1] === '/du-lieu-hao-hut?tu=2026-12-07&den=2026-12-13');
    /* F5: nạp lại từ địa chỉ vừa ghi thì ra đúng kỳ đó. */
    var g2 = moi(g.location.pathname, g.location.search, function () { return Promise.resolve(kq18('x', 'y')); });
    g2.moBchh('BCHH');
    var ts = g2.bcThamSo();
    dung('F5 giữ kỳ', ts.tu === '2026-12-07' && ts.den === '2026-12-13');
    /* Khung app áp địa chỉ khi quay lại nấc này (vgbApNac): vẫn mang kỳ. */
    g.ra.thay.length = 0;
    g.location.pathname = '/bep'; g.location.search = '';
    g.vgbApDiaChi('du-lieu-hao-hut');
    dung('quay lại nấc vẫn có kỳ: ' + JSON.stringify(g.ra.thay), g.ra.thay[0] === '/du-lieu-hao-hut?tu=2026-12-07&den=2026-12-13');
    g.ra.thay.length = 0;
    g.vgbApDiaChi('bao-cao');
    dung('màn khác không mang kỳ', g.ra.thay[0] === '/bao-cao');
  });
});

ca('mở BC18 từ danh sách báo cáo (không ở đường hao hụt): không đổi địa chỉ', function () {
  var g = moi('/bao-cao', '', function () { return Promise.resolve(kq18('2026-12-07', '2026-12-13')); }, 'bao-cao');
  g.bcMa = 'BC18';
  return g.scrBaoCaoXem().then(function () {
    dung('không ghi địa chỉ', g.ra.thay.length === 0);
  });
});

ca('chữ phạm vi riêng của BC18, ghi chú giờ đọc, không có dòng TỔNG giả', function () {
  var g = moi('/du-lieu-hao-hut', '', function () { return Promise.resolve(kq18('2026-12-07', '2026-12-13')); });
  g.bcMa = 'BC18';
  return g.scrBaoCaoXem().then(function () {
    var t = g.ra.html;
    dung('chữ phạm vi BC18', t.indexOf('Bán và lệnh theo ngày ghi sổ trong kỳ') >= 0);
    dung('không nói ngày lập hoá đơn', t.indexOf('ngày lập hoá đơn') < 0);
    dung('dải không lọc của BC18', t.indexOf('tính cho cả công ty') >= 0 && t.indexOf('ký hiệu hoá đơn') < 0);
    dung('ghi chú giờ đọc', t.indexOf('Đọc lúc 08:00 14/12') >= 0);
    dung('có bảng (đối chứng)', t.indexOf('Món không giữ tồn') >= 0);
    dung('không dòng TỔNG', t.indexOf('TỔNG') < 0);
  });
});

ca('BC17 giữ chữ cũ khi máy chủ không gửi chữ riêng', function () {
  var k = kq18('2026-09-20', '2026-09-20');
  k.ma = 'BC17'; k.pham_vi = ''; k.loc_mo = ''; k.ghi_chu = '';
  var g = moi('/bao-cao', '', function () { return Promise.resolve(k); });
  g.bcMa = 'BC17';
  return g.scrBaoCaoXem().then(function () {
    var t = g.ra.html;
    dung('chữ ngày lập', t.indexOf('Đếm theo ngày lập hoá đơn') >= 0);
    dung('dải ký hiệu', t.indexOf('ký hiệu hoá đơn') >= 0);
    dung('BC17 không đổi địa chỉ', g.ra.thay.length === 0);
  });
});

Promise.all(cho).then(function () {
  console.log('\n' + ket.dat + ' ca dat, ' + ket.hong + ' ca hong');
  process.exit(ket.hong ? 1 : 0);
});
