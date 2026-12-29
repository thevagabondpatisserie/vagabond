/* Ca kiểm HÀNH VI v802: màn Việc được nhắc (59-chuong.js) mở từ link tin VIỆC CẦN LÀM trên Zalo.
 *
 * Nạp THẬT 87-cham-cong.js (khung chip dùng chung, hộp việc) và 59-chuong.js vào node với khung màn
 * giả, địa chỉ giả như khi bấm link từ Zalo, máy chủ giả trả dữ liệu giả. Kiểm: đọc đúng tập từ địa
 * chỉ, địa chỉ lạ bị bỏ, một việc mở thẳng đúng chỗ, nhiều việc hiện đủ ba hàng chip và chip từng
 * dòng, việc không xem được chỉ hiện con số, lỗi máy chủ có nút Thử lại, mở màn không gọi hàm ghi.
 *
 * Chạy:  node vagabond/khung/kiem_thu/hanh_vi/nhac_viec_802.js
 */
'use strict';

var fs = require('fs');
var path = require('path');
var vm = require('vm');

var GOC = path.resolve(__dirname, '..', '..', '..', '..');
function doc(t) { return fs.readFileSync(path.join(GOC, 'vagabond', 'public', 'js', 'bep', t), 'utf8'); }

function moi(duong, tim, traLoi) {
  var ra = { toast: [], go: [], api: [], html: '' };
  var g = {
    ra: ra, console: console, Promise: Promise, JSON: JSON, Math: Math, Date: Date, String: String, Object: Object, Number: Number, URLSearchParams: URLSearchParams,
    location: { pathname: duong, search: tim },
    window: {}, S: { user: 'nv@vi-du.test' },
    h: function (s) { return (s == null ? '' : String(s)).replace(/[&<>"']/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]; }); },
    money: function (n) { return String(n); },
    errMsg: function (e) { return (e && e.message) || 'Lỗi'; },
    posChipNut: function (attr, chu, dang, x, mau) { return '<button type="button" ' + attr + ' data-dang="' + (dang ? 1 : 0) + '">' + chu + '</button>'; },
    frame: function (t, html) { ra.t = t; ra.html = html; return { querySelector: function () { return null; }, parentNode: null }; },
    toast: function (m) { ra.toast.push(m); },
    go: function (f, thay) { ra.go.push({ f: f, thay: !!thay }); },
    api: function (m, a) { ra.api.push([m, a]); return traLoi(m, a); },
    vgbGo: function (k) { ra.vgbGo = k; },
    hopKhung: function (t) { ra.hop = t; return { box: {}, ov: {}, dong: function () {} }; },
    HVK: { ngay: 14, mo: '' },
    scrHangVeKho: function () { return 'HVK'; }, scrNhanDcXacNhan: function (m) { return 'XN:' + m; }, scrCvCt: function (m) { return 'CT:' + m; },
    document: { querySelector: function () { return null; }, getElementById: function () { return null; } },
    setTimeout: setTimeout, navigator: {}, localStorage: { getItem: function () { return ''; }, setItem: function () {} }
  };
  vm.createContext(g); require('./loc_gon_that.js')(g);
  vm.runInContext(doc('87-cham-cong.js'), g, { filename: '87-cham-cong.js' });
  vm.runInContext(doc('59-chuong.js'), g, { filename: '59-chuong.js' });
  return g;
}

var ket = { dat: 0, hong: 0 }, cho = [];
function dung(mo, dk) { if (!dk) throw new Error(mo); }
function ca(ten, ham) {
  cho.push(Promise.resolve().then(ham).then(function () { ket.dat++; console.log('  DAT   ' + ten); },
    function (e) { ket.hong++; console.log('  HONG  ' + ten + '\n        ' + e.message); }));
}
function dem(s, x) { return s.split(x).length - 1; }
function bam(g, attr, gt) {
  /* bấm một phần tử có data-attr="gt" trong thân màn: gọi hàm bấm đã gắn qua ccGanBam */
  var el = { getAttribute: function () { return gt; } };
  g.ra.bam({ target: { closest: function (s) { return s === '[' + attr + ']' ? el : null; } } });
}
function ganBam(g) {
  var goc = g.ccGanBam;
  g.ccGanBam = function (k, f) { g.ra.bam = f; return goc(k, f); };
}

var HAI = { loai: 'dc', ten: 'Hàng chuyển tới chưa xác nhận', tong: 3, an: 1, chua_khai_kho: 0, mo_rong: { khoa: 'NHANDC', chu: 'Hàng chuyển về kho tôi' },
  dong: [{ ma: 'PDC-1', ten: 'Kho Tổng sang Kho Mẫu A', phu: 'PDC-1 · ghi sổ 08:00 13/12 · 2 món', nhom: 'Kho Mẫu A', k: 'cho', chu: 'Chờ xác nhận', mau: 'y', mo: 'dc_xn' },
    { ma: 'PDC-2', ten: 'Kho Tổng sang Kho Mẫu A', phu: 'PDC-2 · ghi sổ 08:05 13/12 · 1 món', nhom: 'Kho Mẫu A', k: 'xong', chu: 'Đã nhận đủ', mau: 'g', mo: 'dc_xem' }] };

ca('đọc tập từ địa chỉ link Zalo; địa chỉ lạ, mã lạ bị bỏ; đường khác không đọc', function () {
  var g = moi('/viec-duoc-nhac', '?loai=dc&ds=PDC-1,<x>,PDC-2', function () { return Promise.resolve(HAI); });
  dung('đọc loai, ds sạch', g.VDN.loai === 'dc' && g.VDN.ds === 'PDC-1,PDC-2');
  dung('loại lạ', g.vdnTuDiaChi('?loai=zz&ds=PDC-1', '/viec-duoc-nhac') === null);
  dung('đường khác', g.vdnTuDiaChi('?loai=dc&ds=PDC-1', '/cham-cong') === null);
  dung('không mã', g.vdnTuDiaChi('?loai=dc&ds=', '/viec-duoc-nhac') === null);
});

ca('nhiều việc: ba hàng chip có đếm, chip trạng thái từng dòng, chỉ đếm việc không xem được, mở màn chỉ gọi hàm đọc', function () {
  var g = moi('/viec-duoc-nhac', '?loai=dc&ds=PDC-1,PDC-2,PDC-3', function () { return Promise.resolve(JSON.parse(JSON.stringify(HAI))); });
  ganBam(g);
  return g.scrVdn().then(function () {
    var html = g.ra.html;
    dung('tiêu đề', g.ra.t === 'Việc được nhắc');
    dung('hàng Trạng thái, Kho nhận, Phạm vi', html.indexOf('>Trạng thái<') >= 0 && html.indexOf('>Kho nhận<') >= 0 && html.indexOf('>Phạm vi<') >= 0);
    dung('chip đếm', html.replace(/<\/?span>/g, '').indexOf('>Tất cả 2<') >= 0 && html.replace(/<\/?span>/g, '').indexOf('>Chờ xác nhận 1<') >= 0 && html.replace(/<\/?span>/g, '').indexOf('>Trong tin nhắc 3<') >= 0);
    dung('chip mở rộng', html.indexOf('>Hàng chuyển về kho tôi<') >= 0);
    dung('2 dòng bấm được', dem(html, 'data-vdnmo=') === 2);
    dung('chip từng dòng', html.indexOf('Đã nhận đủ</span>') >= 0 && html.indexOf('Chờ xác nhận</span>') >= 0);
    dung('việc không xem được chỉ hiện con số', html.indexOf('1 việc trong tin không thuộc phạm vi của bạn') >= 0);
    dung('chỉ một lần gọi, đúng hàm đọc', g.ra.api.length === 1 && g.ra.api[0][0] === 'vagabond.nhac_viec.tap' && g.ra.api[0][1].ds === 'PDC-1,PDC-2,PDC-3');
    dung('chữ từ 13 điểm', !/font-size:(1[0-2]|[0-9])px/.test(html));
    bam(g, 'data-vdnmo', 'PDC-1');
    dung('bấm phiếu chờ: mở bước xác nhận đúng phiếu', g.ra.go.length === 1 && g.ra.go[0].f() === 'XN:PDC-1');
    bam(g, 'data-vdnmo', 'PDC-2');
    dung('bấm phiếu đã nhận: mở màn Hàng chuyển về đúng phiếu', g.ra.go[1].f === g.scrHangVeKho && g.HVK.mo === 'PDC-2' && g.HVK.ngay === 30);
    bam(g, 'data-vdntt', 'Đã nhận đủ');
    dung('lọc chip trạng thái', dem(g.ra.html, 'data-vdnmo=') === 1 && g.ra.html.indexOf('data-vdnmo="PDC-2"') >= 0);
    bam(g, 'data-vdnrong', '1');
    dung('chip mở rộng sang màn của bộ phận', g.ra.vgbGo === 'NHANDC');
    dung('không gọi thêm máy chủ khi lọc', g.ra.api.length === 1);
  });
});

ca('một việc của tôi: mở thẳng Chấm công và hộp việc đó, thay màn (Quay lại không về màn trung gian)', function () {
  var mot = { loai: 'cv', ten: 'Việc của ca', tong: 1, an: 0, mo_rong: { khoa: 'NSCC', chu: 'Chấm công của tôi' },
    dong: [{ ma: 'VC-1', ten: 'Lau tủ bánh', phu: 'Người Mẫu A · Ca tối · Hạn 21:00 - 21:45', nhom: 'Điểm Mẫu', k: 'chua', chu: 'Chưa làm', mau: 'y', mo: 'cham_cong' }] };
  var g = moi('/viec-duoc-nhac', '?loai=cv&ds=VC-1', function () { return Promise.resolve(mot); });
  return g.scrVdn().then(function () {
    dung('đi Chấm công, thay màn', g.ra.go.length === 1 && g.ra.go[0].f === g.scrCc && g.ra.go[0].thay);
    dung('nhớ việc cần mở', g.ccMoSau === 'VC-1');
  });
});

ca('một việc người khác (quản lý xem): mở chi tiết việc; việc chỉ được xem: không mở gì, báo câu', function () {
  var ql = { loai: 'cv', tong: 1, an: 0, mo_rong: {}, dong: [{ ma: 'VC-3', ten: 'Kiểm két', nhom: 'Điểm B', k: 'chua', chu: 'Chưa làm', mau: 'y', mo: 'cv_ct' }] };
  var g = moi('/viec-duoc-nhac', '?loai=cv&ds=VC-3', function () { return Promise.resolve(ql); });
  return g.scrVdn().then(function () {
    dung('mở chi tiết việc', g.ra.go[0].f() === 'CT:VC-3');
    g.vdnMo({ ma: 'VC-2', mo: '' });
    dung('chỉ xem: báo câu, không đi đâu', g.ra.toast.length === 1 && g.ra.go.length === 1);
  });
});

ca('link chuyển tiếp cho người không có quyền: không lộ tên việc, nói cách tìm việc của mình', function () {
  var rong = { loai: 'cv', tong: 2, an: 2, mo_rong: { khoa: 'NSCC', chu: 'Chấm công của tôi' }, dong: [] };
  var g = moi('/viec-duoc-nhac', '?loai=cv&ds=VC-1,VC-2', function () { return Promise.resolve(rong); });
  return g.scrVdn().then(function () {
    dung('không tự mở', g.ra.go.length === 0);
    dung('câu rỗng có lý do', g.ra.html.indexOf('Bạn không xem được việc nào trong tin này') >= 0 && g.ra.html.indexOf('Chấm công của tôi') >= 0);
    dung('đếm 2', g.ra.html.indexOf('2 việc trong tin không thuộc phạm vi') >= 0);
  });
});

ca('máy chủ lỗi: câu lỗi và nút Thử lại; link thiếu thông tin: câu hướng dẫn, không gọi máy chủ', function () {
  var g = moi('/viec-duoc-nhac', '?loai=cv&ds=VC-1', function () { return Promise.reject(new Error('Mất mạng')); });
  return g.scrVdn().then(function () {
    dung('câu lỗi + Thử lại', g.ra.html.indexOf('Mất mạng') >= 0 && g.ra.html.indexOf('data-vdnthu') >= 0);
    var g2 = moi('/viec-duoc-nhac', '', function () { throw new Error('không được gọi'); });
    return g2.scrVdn().then(function () {
      dung('link thiếu', g2.ra.html.indexOf('Link nhắc việc không đủ thông tin') >= 0 && g2.ra.api.length === 0);
    });
  });
});

ca('Chấm công: sau khi vẽ thì mở đúng hộp việc đã nhắc một lần rồi quên', function () {
  var g = moi('/cham-cong', '', function () { return Promise.resolve({}); });
  var mo = [];
  g.ccMoViec = function (m) { mo.push(m); };
  g.ccMoSau = 'VC-9';
  g.ccKq = { co_ho_so: 1, dong_y: { anh: 1, vi_tri: 1, thiet_bi: 1 }, nut: { viec: 'ra', chu: 'Ra ca' }, bay_gio: '2026-12-13 21:20',
    ca: { ma: 'LC-1', ten_ca: 'Ca tối', gio: '14:00 - 22:30', ten_ngay: 'Hôm nay', vao: '13:58', diem: 'Điểm Mẫu' }, dk: [], chan: '', gan_day: [],
    viec: { ds: [{ ma: 'VC-9', ten: 'Đóng lò', han: '21:00', tt: 'Chưa làm', k: 'chua', chu: 'Chưa làm', mau: 'y' }], xong: 0, tong: 1, con_chan: 0 } };
  g.ccVe();
  dung('mở VC-9', mo.join() === 'VC-9' && g.ccMoSau === '');
  g.ccVe();
  dung('vẽ lại không mở lần hai', mo.length === 1);
});

ca('Codex #755: khung app đổi đường xong vẫn giữ tập việc trên địa chỉ (tải lại, sao chép link không mất)', function () {
  var g = moi('/viec-duoc-nhac', '?loai=dc&ds=PDC-1,PDC-2', function () { return Promise.resolve(HAI); });
  var src = doc('02-trang-chu.js'), i = src.indexOf('function vgbApDiaChi(slug)'), j = src.indexOf('\nwindow.vgbApDiaChi', i);
  dung('tìm thấy vgbApDiaChi', i > 0 && j > i);
  var ghi = [];
  g.history = { state: null, replaceState: function (s, t, d) { ghi.push(d); var q = d.indexOf('?'); g.location.pathname = q >= 0 ? d.slice(0, q) : d; g.location.search = q >= 0 ? d.slice(q) : ''; } };
  g.vgbGocApp = function () { return '/bep'; };
  vm.runInContext(src.slice(i, j), g);
  /* luồng khởi động thật: reset(scrHome) đưa địa chỉ về /bep, rồi vgbMoTheoDiaChi áp đường màn */
  g.vgbApDiaChi('');
  g.vgbApDiaChi('viec-duoc-nhac');
  dung('địa chỉ giữ tập: ' + g.location.pathname + g.location.search, g.location.pathname + g.location.search === '/viec-duoc-nhac?loai=dc&ds=PDC-1,PDC-2');
  /* tải lại: trang đọc lại địa chỉ ra đúng tập */
  var g2 = moi(g.location.pathname, g.location.search, function () { return Promise.resolve(HAI); });
  dung('tải lại đọc đúng tập', g2.VDN.loai === 'dc' && g2.VDN.ds === 'PDC-1,PDC-2');
  /* màn khác không bị thêm phần hỏi, phần hỏi sẵn có (?mo=) giữ nguyên */
  g.location.pathname = '/hang-chuyen-ve-kho-toi'; g.location.search = '?mo=PDC-1'; ghi.length = 0;
  g.vgbApDiaChi('hang-chuyen-ve-kho-toi');
  dung('màn khác giữ nguyên', ghi.length === 0 && g.location.search === '?mo=PDC-1');
});

ca('Chấm công: việc trong tin không thuộc ca đang hiện thì báo câu, không im lặng', function () {
  var g = moi('/cham-cong', '', function () { return Promise.resolve({}); });
  var mo = [];
  g.ccMoViec = function (m) { mo.push(m); };
  g.ccMoSau = 'VC-7';
  g.ccKq = { co_ho_so: 1, dong_y: { anh: 1, vi_tri: 1, thiet_bi: 1 }, nut: { viec: 'ra', chu: 'Ra ca' }, bay_gio: '2026-12-13 21:20',
    ca: { ma: 'LC-1', ten_ca: 'Ca tối', gio: '14:00 - 22:30', ten_ngay: 'Hôm nay', vao: '13:58', diem: 'Điểm Mẫu' }, dk: [], chan: '', gan_day: [],
    viec: { ds: [{ ma: 'VC-1', ten: 'A', han: '21:00', tt: 'Chưa làm', k: 'chua', chu: 'Chưa làm', mau: 'y' }], xong: 0, tong: 1, con_chan: 0 } };
  g.ccVe();
  dung('không mở, có câu báo', mo.length === 0 && g.ra.toast.length === 1 && g.ccMoSau === '');
});

Promise.all(cho).then(function () {
  console.log('\n' + ket.dat + ' ca dat, ' + ket.hong + ' ca hong');
  process.exit(ket.hong ? 1 : 0);
});
