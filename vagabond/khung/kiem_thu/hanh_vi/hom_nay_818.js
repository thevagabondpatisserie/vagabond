/* Ca kiểm HÀNH VI v818 (#760 M01, M02): màn Hôm nay (58-crm.js), cơ hội bán hàng máy tự tìm.
 *
 * Nạp THẬT 87-cham-cong.js (khung chip dùng chung) và 58-crm.js vào node với khung màn giả, máy
 * chủ giả trả dữ liệu giả. Kiểm: đủ ba hàng chip có đếm, chip trạng thái từng dòng, Cần xử lý là
 * bộ lọc mặc định, giá trị không có số thì ghi Chưa ước tính được (không 0), báo mọi quy tắc Tắt,
 * báo lượt quét trễ, chỉ giám đốc thấy nút đổi chế độ, bấm chip gửi đúng bộ lọc, lỗi máy chủ có
 * nút Thử lại, mở màn chỉ gọi hàm đọc.
 *
 * Chạy:  node vagabond/khung/kiem_thu/hanh_vi/hom_nay_818.js
 */
'use strict';

var fs = require('fs');
var path = require('path');
var vm = require('vm');

var GOC = path.resolve(__dirname, '..', '..', '..', '..');
function doc(t) { return fs.readFileSync(path.join(GOC, 'vagabond', 'public', 'js', 'bep', t), 'utf8'); }

function moi(traLoi) {
  var ra = { toast: [], go: [], api: [], html: '', hop: [] };
  var g = {
    ra: ra, console: console, Promise: Promise, JSON: JSON, Math: Math, Date: Date, String: String, Object: Object, Number: Number, URLSearchParams: URLSearchParams,
    location: { pathname: '/co-hoi-hom-nay', search: '' },
    window: {}, S: { user: 'nv@vi-du.test' },
    h: function (s) { return (s == null ? '' : String(s)).replace(/[&<>"']/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]; }); },
    money: function (n) { return String(n).replace(/\B(?=(\d{3})+(?!\d))/g, '.'); },
    errMsg: function (e) { return (e && e.message) || 'Lỗi'; },
    hasRole: function () { return false; },
    posChipNut: function (attr, chu, dang) { return '<button type="button" ' + attr + ' data-dang="' + (dang ? 1 : 0) + '">' + chu + '</button>'; },
    frame: function (t, html) { ra.t = t; ra.html = html; return { querySelector: function () { return null; }, parentNode: null }; },
    toast: function (m) { ra.toast.push(m); },
    go: function (f, thay) { ra.go.push({ f: f, thay: !!thay }); },
    api: function (m, a) { ra.api.push([m, a]); return traLoi(m, a); },
    hopKhung: function (t, than, chan) { ra.hop.push({ t: t, than: than, chan: chan }); return { box: {}, ov: {}, dong: function () {} }; },
    hoiChon: function () { return Promise.resolve(null); },
    scrHoiThoai: function (ht) { return 'HT:' + ht; },
    document: { querySelector: function () { return null; }, getElementById: function () { return null; } },
    setTimeout: setTimeout, clearTimeout: clearTimeout, navigator: {}, localStorage: { getItem: function () { return ''; }, setItem: function () {} }
  };
  require('./quyen_vao_gia.cjs')(g); vm.createContext(g); require('./loc_gon_that.js')(g);
  vm.runInContext(doc('87-cham-cong.js'), g, { filename: '87-cham-cong.js' });
  vm.runInContext(doc('58-crm.js'), g, { filename: '58-crm.js' });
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
  var el = { getAttribute: function () { return gt; } };
  return g.ra.bam({ target: { closest: function (s) { return s === '[' + attr + ']' ? el : null; } } });
}
function ganBam(g) {
  var goc = g.ccGanBam;
  g.ccGanBam = function (k, f) { g.ra.bam = f; return goc(k, f); };
}

function kq(them) {
  var x = {
    dong: [
      { name: 'CH-1', nguon: 'Đơn web', kenh: '', ten_khach: 'Khách Mẫu A', ly_do_chu: 'Lỗi hệ thống', muc_tin_cay: 'Cao', gia_tri_uoc_tinh: 450000,
        nguon_gia_tri: 'Tiền bánh của đơn web', trang_thai: 'Mở', chu_tt: 'Cần xử lý', mau: 'r', hanh_dong: 'Mô phỏng, chưa gửi: Tin Zalo', su_kien_luc: '2026-12-14 10:05:00', hoi_thoai: '' },
      { name: 'CH-2', nguon: 'Chat', kenh: 'zalo', ten_khach: 'Khách Mẫu B', ly_do_chu: 'Chưa rõ', muc_tin_cay: 'Vừa', gia_tri_uoc_tinh: null,
        nguon_gia_tri: '', trang_thai: 'Mở', chu_tt: 'Cần xử lý', mau: 'r', hanh_dong: 'Bỏ qua: Khách chưa đồng ý nhận tin', su_kien_luc: '2026-12-14 08:00:00', hoi_thoai: 'HT-MAU' }],
    con_nua: 0,
    dem_tt: [{ t: 'Mở', so: 2 }, { t: 'Đã tự đóng', so: 3 }, { t: 'Đã xử lý', so: 1 }, { t: 'Bỏ qua', so: 0 }],
    dem_nguon: [{ t: 'Chat', so: 4 }, { t: 'Form khách', so: 0 }, { t: 'Đơn web', so: 2 }],
    tong_ket: { tong: 6, tu_dong: 3, nhan_vien: 1, da_mua: 2 },
    quy_tac: [{ ma: 'm01_chat', ten: 'Chat khách chưa chốt', mo_ta: 'mô tả', che_do: 'Mô phỏng' }, { ma: 'm01_form', ten: 'Form khách mở rồi bỏ', mo_ta: 'mô tả', che_do: 'Tắt' },
      { ma: 'm01_web', ten: 'Đơn web bị từ chối', mo_ta: 'mô tả', che_do: 'Mô phỏng' }],
    dung_khan: 0, lan_quet: { luc: '2026-12-14 14:48:00' }, quet_tre: false, duoc_lam: true, duoc_doi: false, gio_im: 4, tran: 2
  };
  for (var k in (them || {})) x[k] = them[k];
  return x;
}

ca('mở màn: chỉ gọi hàm đọc, mặc định Cần xử lý 7 ngày, ba hàng chip có đếm, chip từng dòng', function () {
  var g = moi(function () { return Promise.resolve(kq()); });
  ganBam(g);
  return g.scrHomNay().then(function () {
    var html = g.ra.html;
    dung('tiêu đề', g.ra.t === 'Hôm nay');
    dung('chỉ một lời gọi đọc', g.ra.api.length === 1 && g.ra.api[0][0] === 'vagabond.co_hoi.hom_nay');
    dung('bộ lọc mặc định', g.ra.api[0][1].tt === 'Mở' && g.ra.api[0][1].khoang === '7_ngay');
    dung('ba nhãn hàng', html.indexOf('Trạng thái') >= 0 && html.indexOf('Nguồn') >= 0 && html.indexOf('Khoảng ngày') >= 0);
    dung('chip trạng thái có đếm', html.replace(/<\/?span>/g, '').indexOf('Cần xử lý 2') >= 0 && html.replace(/<\/?span>/g, '').indexOf('Tự đóng 3') >= 0 && html.replace(/<\/?span>/g, '').indexOf('Tất cả 6') >= 0);
    dung('chip nguồn có đếm cả mục 0', html.replace(/<\/?span>/g, '').indexOf('Form khách 0') >= 0);
    dung('chip trạng thái trên từng dòng', dem(html, '>Cần xử lý</span>') === 2);
    dung('giá trị có số ghi Ước tính', html.indexOf('Ước tính 450.000đ') >= 0);
    dung('không số thì không ghi 0', html.indexOf('Chưa ước tính được') >= 0 && html.indexOf('Ước tính 0') < 0);
    dung('máy sẽ làm gì ghi rõ chưa gửi', html.indexOf('Mô phỏng, chưa gửi: Tin Zalo') >= 0);
    dung('người không phải giám đốc không thấy nút đổi chế độ', html.indexOf('data-hncd') < 0 && html.indexOf('data-hndk') < 0 && html.indexOf('Chỉ giám đốc đổi được') >= 0);
  });
});

ca('bấm chip gửi đúng bộ lọc lên máy chủ', function () {
  var g = moi(function () { return Promise.resolve(kq()); });
  ganBam(g);
  return g.scrHomNay().then(function () {
    return bam(g, 'data-hntt', 'Đã tự đóng');
  }).then(function () {
    dung('lọc Tự đóng', g.ra.api[1][1].tt === 'Đã tự đóng');
    return bam(g, 'data-hnng', 'Chat');
  }).then(function () {
    dung('lọc nguồn giữ trạng thái', g.ra.api[2][1].nguon === 'Chat' && g.ra.api[2][1].tt === 'Đã tự đóng');
    return bam(g, 'data-hnkg', '30_ngay');
  }).then(function () {
    dung('khoảng 30 ngày', g.ra.api[3][1].khoang === '30_ngay');
  });
});

ca('mọi quy tắc Tắt: màn rỗng nói giám đốc bật Mô phỏng; giám đốc thấy chip chế độ và dừng khẩn', function () {
  var tat = kq({ dong: [], duoc_doi: true });
  tat.quy_tac.forEach(function (q) { q.che_do = 'Tắt'; });
  var g = moi(function () { return Promise.resolve(tat); });
  ganBam(g);
  return g.scrHomNay().then(function () {
    var html = g.ra.html;
    dung('câu rỗng', html.indexOf('Mọi quy tắc đang Tắt') >= 0);
    dung('chip chế độ cho từng quy tắc', dem(html, 'data-hncd=') === 6);
    dung('không có lựa chọn Tự chạy', html.indexOf('Tự chạy</button>') < 0);
    dung('công tắc dừng khẩn', html.indexOf('data-hndk') >= 0);
    return bam(g, 'data-hncd', 'm01_web|Mô phỏng');
  }).then(function () {
    var c = g.ra.api.filter(function (x) { return x[0] === 'vagabond.co_hoi.dat_che_do'; })[0];
    dung('gửi đúng quy tắc, chế độ', c && c[1].quy_tac === 'm01_web' && c[1].che_do === 'Mô phỏng');
  });
});

ca('lượt quét trễ và dừng khẩn có câu báo', function () {
  var g = moi(function () { return Promise.resolve(kq({ quet_tre: true })); });
  return g.scrHomNay().then(function () {
    dung('báo quét trễ', g.ra.html.indexOf('quá 45 phút') >= 0);
    var g2 = moi(function () { return Promise.resolve(kq({ quet_tre: true, lan_quet: {} })); });
    return g2.scrHomNay().then(function () { dung('chưa quét lần nào', g2.ra.html.indexOf('Máy chưa quét lần nào') >= 0); });
  }).then(function () {
    var g3 = moi(function () { return Promise.resolve(kq({ dung_khan: 1, quet_tre: true })); });
    return g3.scrHomNay().then(function () { dung('báo dừng khẩn', g3.ra.html.indexOf('Đang dừng khẩn') >= 0); });
  });
});

ca('bấm một dòng mở hộp chi tiết: có Mở chat khi có hội thoại, Đã xử lý và Bỏ qua khi được làm', function () {
  var g = moi(function () { return Promise.resolve(kq()); });
  ganBam(g);
  return g.scrHomNay().then(function () {
    bam(g, 'data-hnmo', 'CH-2');
    var hop = g.ra.hop[0];
    dung('hộp đúng khách', hop && hop.t === 'Khách Mẫu B');
    dung('nút', hop.chan.indexOf('Mở chat') >= 0 && hop.chan.indexOf('Đã xử lý') >= 0 && hop.chan.indexOf('Bỏ qua') >= 0);
    bam(g, 'data-hnmo', 'CH-1');
    dung('không có hội thoại thì không có Mở chat', g.ra.hop[1].chan.indexOf('Mở chat') < 0);
    dung('mở hộp không gọi hàm ghi', g.ra.api.length === 1);
  });
});

ca('lỗi máy chủ: câu lỗi và nút Thử lại', function () {
  var g = moi(function () { return Promise.reject(new Error('Bạn chưa có quyền xem màn Hôm nay.')); });
  return g.scrHomNay().then(function () {
    dung('câu lỗi', g.ra.html.indexOf('Bạn chưa có quyền') >= 0 && g.ra.html.indexOf('Thử lại') >= 0);
  });
});

Promise.all(cho).then(function () {
  console.log('\n' + ket.dat + ' ca dat, ' + ket.hong + ' ca hong');
  process.exit(ket.hong ? 1 : 0);
});
