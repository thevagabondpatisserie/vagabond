/* Ca kiểm HÀNH VI v806 (#763): xem lại việc Đã hoàn thành (87-cham-cong.js, 94-nhan-su-them.js).
 *
 * Anh Việt 14/12/2026: từ Chấm công có lối Đã hoàn thành; dòng có tên việc, người bấm Đã xong, ngày giờ
 * thật (qua đêm), điểm làm và ca; mới nhất trước; giữ bộ lọc khi quay lại; rỗng, tải thêm, lỗi có câu.
 * Nạp THẬT hai phần vào node với khung màn giả, dữ liệu giả.
 *
 * Chạy:  node vagabond/khung/kiem_thu/hanh_vi/viec_da_xong_806.js
 */
'use strict';

var fs = require('fs');
var path = require('path');
var vm = require('vm');

var GOC = path.resolve(__dirname, '..', '..', '..', '..');
function doc(t) { return fs.readFileSync(path.join(GOC, 'vagabond', 'public', 'js', 'bep', t), 'utf8'); }

function moi(apiTra) {
  var ra = { toast: [], go: [], api: [], khung: null };
  var g = {
    S: {user: 'thu@example.invalid', roles: []},
    ra: ra, console: console, Promise: Promise, JSON: JSON, Math: Math, Date: Date, String: String, Object: Object, Number: Number,
    h: function (s) { return (s == null ? '' : String(s)).replace(/[&<>"']/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]; }); },
    money: function (n) { return String(Math.round(n || 0)).replace(/\B(?=(\d{3})+(?!\d))/g, '.'); },
    posChipNut: function (attr, chu, dang, x, mau) { return '<button type="button" ' + attr + ' data-dang="' + (dang ? 1 : 0) + '" style="color:' + mau + '">' + chu + '</button>'; },
    frame: function (t, html, opt) { ra.t = t; ra.html = html; ra.footer = (opt || {}).footer || ''; ra.khung = { querySelector: function () { return null; } }; return ra.khung; },
    toast: function (m) { ra.toast.push(m); },
    go: function (f) { ra.go.push(f); },
    api: function (m, a) { ra.api.push([m, JSON.parse(JSON.stringify(a))]); return apiTra(m, a); },
    errMsg: function (e) { return e.message || String(e); },
    coQuyenCaiDatNs: function () { return false; }, hasRole: function () { return false; },
    document: { addEventListener: function () {}, querySelector: function () { return null; }, getElementById: function () { return null; } },
    setTimeout: setTimeout, clearTimeout: clearTimeout, navigator: {}, localStorage: { getItem: function () { return ''; }, setItem: function () {} }
  };
  vm.createContext(g); require('./loc_gon_that.js')(g); require('./quyen_o_that.cjs')(g);
  vm.runInContext(doc('87-cham-cong.js'), g, { filename: '87-cham-cong.js' });
  vm.runInContext(doc('94-nhan-su-them.js'), g, { filename: '94-nhan-su-them.js' });
  return g;
}
/* Bấm một phần tử theo thuộc tính data-*: giả lập e.target.closest. */
function bam(g, attr) {
  return g.ra.khung.onclick({ target: { closest: function (sel) { return sel.indexOf(attr) >= 0 ? { getAttribute: function () { return ''; } } : null; } } });
}

var ket = { dat: 0, hong: 0 }, cho = [];
function dung(mo, dk) { if (!dk) throw new Error(mo); }
function ca(ten, ham) {
  try { ham(); ket.dat++; console.log('  DAT   ' + ten); }
  catch (e) { ket.hong++; console.log('  HONG  ' + ten + '\n        ' + e.message); }
}
function caHua(ten, ham) {
  cho.push(Promise.resolve().then(ham).then(function () { ket.dat++; console.log('  DAT   ' + ten); },
    function (e) { ket.hong++; console.log('  HONG  ' + ten + '\n        ' + e.message); }));
}
function dem(s, x) { return s.split(x).length - 1; }

function dong(ma, them) {
  return Object.assign({ ma: ma, ten: 'Việc ' + ma, ai: 'Full Tối · 3 người', han: '21:45 - 22:30', ngay: '2026-12-13', diem: 'd1', ten_diem: 'Điểm Mẫu A',
    ten_ca: 'Full Tối', k: 'xong', chu: 'Xong 21:50', mau: 'g', diem_so: 10, nguoi_xong: 'Người Mẫu B', loai_tep: '',
    xong: { nguoi: 'Người Mẫu B', luc: '21:50 ngày 13/12', thieu: 0, qua_dem: 0 } }, them || {});
}
function kqDs(ds, them) {
  return Object.assign({ tu: '2026-12-07', den: '2026-12-14', hom_nay: '2026-12-14', ql: 1, sua_cau_hinh: 0, trang: 0, con: 0, tong: ds.length,
    diem: [{ ma: 'd1', ten: 'Điểm Mẫu A' }], dem: { '': 9, da_xong: ds.length },
    nhom: [{ k: '', t: 'Tất cả' }, { k: 'chua', t: 'Chưa làm' }, { k: 'da_xong', t: 'Đã hoàn thành' }, { k: 'xong_muon', t: 'Xong muộn' }], dong: ds }, them || {});
}
function ccKq() {
  return { co_ho_so: 1, dong_y: { anh: 1, vi_tri: 1, thiet_bi: 1 }, nut: { viec: 'vao', chu: 'Vào ca' }, bay_gio: '2026-12-14 10:00',
    ca: null, dk: [], chan: '', gan_day: [], viec: null };
}

ca('Chấm công sau Ra ca, sang ngày (không còn ca, không có thẻ việc): vẫn có lối Việc đã hoàn thành; bấm mở Công việc ở Đã hoàn thành 7 ngày', function () {
  var g = moi(function () { return new Promise(function () {}); });
  g.ccKq = ccKq(); g.ccVe();
  dung('có lối', g.ra.html.indexOf('data-ccvdx="1"') >= 0 && g.ra.html.indexOf('Việc đã hoàn thành') >= 0);
  dung('không có thẻ việc của ca', g.ra.html.indexOf('VIỆC CỦA CA TRƯỚC KHI RA CA') < 0);
  bam(g, 'data-ccvdx');
  dung('mở màn Công việc', g.ra.go.length === 1 && g.ra.go[0] === g.scrCv);
  dung('bộ lọc Đã hoàn thành 7 ngày', g.cvS.tt === 'da_xong' && g.cvS.ngay === '7_ngay');
});

ca('tài khoản cửa hàng chưa có hồ sơ nhưng phụ trách quầy: màn Chấm công vẫn có nút Việc đã hoàn thành; tài khoản không quản lý thì không', function () {
  var g = moi(function () { return new Promise(function () {}); });
  g.S = { chamCong: { ql: 1 } };
  g.ccKq = { co_ho_so: 0 }; g.ccVe();
  dung('có nút khi ql', g.ra.html.indexOf('data-ccvdx="1"') >= 0);
  bam(g, 'data-ccvdx');
  dung('bấm mở Công việc', g.ra.go[0] === g.scrCv && g.cvS.tt === 'da_xong');
  g.S = { chamCong: { ql: 0 } }; g.ccVe();
  dung('không có nút khi không quản lý', g.ra.html.indexOf('data-ccvdx="1"') < 0);
});

ca('dòng Đã hoàn thành: tên việc, người bấm, giờ thật qua đêm, ngày ca, tên ca, điểm làm, chấm lại; thiếu dữ liệu nói chưa có thông tin', function () {
  var g = moi(function () { return new Promise(function () {}); });
  g.cvS.tt = 'da_xong';
  g.cvKq = kqDs([dong('a2', { xong: { nguoi: 'Người Mẫu C', luc: '01:30 ngày 14/12 (sau nửa đêm)', thieu: 0, qua_dem: 1 }, nguoi_xong: 'Người Mẫu C', diem_so: 8, cham_lai: 1, giao: 'Người Mẫu A' }),
    dong('a5', { xong: { nguoi: 'chưa có thông tin', luc: 'chưa có thông tin', thieu: 1 }, nguoi_xong: 'chưa có thông tin' })], { con: 15 });
  g.cvVe();
  var html = g.ra.html;
  dung('người và giờ qua đêm', html.indexOf('✓ Người Mẫu C bấm Đã xong lúc 01:30 ngày 14/12 (sau nửa đêm) · 8 điểm (đã chấm lại)') >= 0);
  dung('ca, ngày ca, điểm làm, người được giao', html.indexOf('Ca Full Tối ngày 13/12 · Điểm Mẫu A · Giao Người Mẫu A') >= 0 && html.indexOf('Ca Full Tối ngày 13/12 · Điểm Mẫu A · Cả ca') >= 0);
  dung('thiếu dữ liệu', html.indexOf('✓ Đã xong · người bấm: chưa có thông tin · giờ: chưa có thông tin') >= 0 && html.indexOf('#b54708') >= 0);
  dung('chip Đã hoàn thành có đếm', html.replace(/<\/?span>/g, '').indexOf('Đã hoàn thành 2') >= 0);
  dung('Tải thêm nói số còn', html.indexOf('Tải thêm (còn 15 việc)') >= 0);
  dung('ô chọn ngày cũ, không quá hôm nay', /type="date" max="2026-12-14"/.test(html));
  dung('quản lý thấy Điểm hoàn thành việc', html.indexOf('Điểm hoàn thành việc') >= 0);
  g.cvKq = kqDs([], { tong: 0 }); g.cvVe();
  dung('rỗng có câu', g.ra.html.indexOf('Chưa có việc nào hoàn thành trong ngày đã chọn') >= 0);
});

ca('nhân viên (không quản lý): không có Điểm hoàn thành việc, không có nút cấu hình, có câu nói đây là việc của ca mình', function () {
  var g = moi(function () { return new Promise(function () {}); });
  g.cvKq = kqDs([dong('a1')], { ql: 0 }); g.cvVe();
  dung('ẩn điểm tháng', g.ra.html.indexOf('data-cvdiemthang') < 0);
  dung('câu cho nhân viên', g.ra.html.indexOf('việc của các ca bạn làm') >= 0);
  dung('không nút cấu hình', g.ra.footer === '');
});

caHua('Tải thêm: nối trang sau vào cuối, không trùng; lỗi thì giữ các dòng đã có, nút còn để bấm lại', function () {
  var lan = 0;
  var g = moi(function (m, a) {
    lan++;
    if (lan === 1) return Promise.resolve(kqDs([dong('a2'), dong('a3')], { trang: 1, con: 1 }));
    return Promise.reject(new Error('Mất mạng'));
  });
  g.cvS.tt = 'da_xong';
  g.cvKq = kqDs([dong('a1'), dong('a2')], { con: 3 });
  return g.cvTaiThem().then(function () {
    dung('gọi trang 1 với bộ lọc đang chọn', g.ra.api[0][1].trang === 1 && g.ra.api[0][1].tt === 'da_xong');
    dung('nối không trùng', g.cvKq.dong.map(function (r) { return r.ma; }).join(',') === 'a1,a2,a3');
    dung('còn 1', g.cvKq.con === 1);
    return g.cvTaiThem();
  }).then(function () {
    dung('lỗi: giữ dòng', g.cvKq.dong.length === 3 && g.cvKq.con === 1);
    dung('lỗi: báo và bảo bấm lại', /Bấm Tải thêm để thử lại/.test(g.ra.toast.join('|')));
    dung('nút còn', g.cvDsHtml().indexOf('data-cvthem="1"') >= 0 && !g.cvThemDang);
  });
});

/* Codex PR 765 (P2): trang của bộ lọc cũ về muộn không được nối vào danh sách của bộ lọc mới. */
function hoan() { var o = {}; o.p = new Promise(function (ok, loi) { o.ok = ok; o.loi = loi; }); return o; }
caHua('Tải thêm đang chờ thì đổi bộ lọc: trang cũ về muộn bị bỏ, danh sách mới giữ nguyên, nút không kẹt Đang tải', function () {
  var cu = hoan(), moiDs = hoan();
  var g = moi(function (m, a) { return a.trang ? cu.p : moiDs.p; });
  g.cvS.tt = 'da_xong';
  g.cvKq = kqDs([dong('a1'), dong('a2')], { con: 5 });
  var p1 = g.cvTaiThem();
  g.cvS.tt = '';
  var p2 = g.scrCv();
  moiDs.ok(kqDs([dong('b1', { k: 'chua' })], { con: 0 }));
  return p2.then(function () {
    cu.ok(kqDs([dong('a3'), dong('a4')], { trang: 1, con: 3 }));
    return p1;
  }).then(function () {
    dung('chỉ còn dòng của bộ lọc mới', g.cvKq.dong.map(function (r) { return r.ma; }).join(',') === 'b1');
    dung('số còn của bộ lọc mới', g.cvKq.con === 0);
    dung('nút không kẹt', !g.cvThemDang);
  });
});
caHua('tìm trên máy chủ đang chờ thì bấm chip khác: kết quả tìm cũ về muộn không ghi đè; màn mở cũ về muộn cũng không', function () {
  var tim = hoan(), chip = hoan(), mo1 = hoan(), mo2 = hoan(), q = [tim, chip];
  var g = moi(function () { return q.shift().p; });
  g.cvKq = kqDs([dong('a1')], {});
  g.cvS.tim = 'binh'; g.cvTimMayChu();
  return new Promise(function (ok) { setTimeout(ok, 500); }).then(function () {
    g.cvS.tim = ''; g.cvS.tt = 'khong';
    var p = g.scrCv();
    chip.ok(kqDs([dong('c1', { k: 'khong' })], {}));
    return p;
  }).then(function () {
    tim.ok(kqDs([dong('t1')], {}));
    return new Promise(function (ok) { setTimeout(ok, 10); });
  }).then(function () {
    dung('kết quả tìm cũ không ghi đè chip mới', g.cvKq.dong.map(function (r) { return r.ma; }).join(',') === 'c1');
    q = [mo1, mo2];
    var pa = g.scrCv(), pb = g.scrCv();
    mo2.ok(kqDs([dong('m2')], {}));
    return pb.then(function () { mo1.ok(kqDs([dong('m1')], {})); return pa; });
  }).then(function () {
    dung('màn mở cũ về muộn không ghi đè màn mới', g.cvKq.dong.map(function (r) { return r.ma; }).join(',') === 'm2');
  });
});

caHua('lỗi khi mở màn: có câu và nút Thử lại; bấm Thử lại thì đọc lại đúng bộ lọc cũ (giữ bộ lọc khi quay lại)', function () {
  var g = moi(function () { return Promise.reject(new Error('Máy chủ bận')); });
  g.cvS.tt = 'da_xong'; g.cvS.ngay = 'chon'; g.cvS.ngay_chon = '2026-11-02'; g.cvS.diem = 'd1';
  return g.scrCv().then(function () {
    dung('câu lỗi và Thử lại', g.ra.html.indexOf('Máy chủ bận') >= 0 && g.ra.html.indexOf('data-cvthu="1"') >= 0);
    var a = g.ra.api[0][1];
    dung('gửi đúng bộ lọc', a.tt === 'da_xong' && a.ngay === 'chon' && a.ngay_chon === '2026-11-02' && a.diem === 'd1' && a.trang === 0);
    g.ra.khung.onclick({ target: { closest: function (s) { return s === '[data-cvthu]' ? {} : null; } } });
    dung('Thử lại mở lại màn', g.ra.go.length === 1 && g.ra.go[0] === g.scrCv);
    dung('bộ lọc vẫn giữ', g.cvS.tt === 'da_xong' && g.cvS.ngay_chon === '2026-11-02');
  });
});

ca('chi tiết: tách người được giao, người bấm Đã xong (giờ thật), người chấm lại; nhân viên không có nút chấm', function () {
  var g = moi(function () { return new Promise(function () {}); });
  g.cvCt = { kq: { ma: 'a2', ten: 'Việc a2', k: 'xong_muon', chu: 'Xong muộn 01:30', mau: 'y', ngay: '2026-12-13', ten_ca: 'Full Tối', diem: 'd1', han: '21:45 - 02:00',
    giao: 'Người Mẫu A', xong: { nguoi: 'Người Mẫu C', luc: '01:30 ngày 14/12 (sau nửa đêm)', thieu: 0 },
    cham: { nguoi: 'Quản Lý Mẫu', luc: '08:15 ngày 14/12 (sau nửa đêm)', diem: 8, xet: '' }, cham_duoc: 0, xet_duoc: 0, ql: 0, thanh_vien: [] }, diem: 8, xet: '', nx: '', tep: null };
  g.cvCtVe();
  var html = g.ra.html;
  dung('người được giao', html.indexOf('Người được giao: Người Mẫu A') >= 0);
  dung('người bấm và giờ', html.indexOf('Người bấm Đã xong') >= 0 && html.indexOf('Người Mẫu C') >= 0 && html.indexOf('Lúc 01:30 ngày 14/12 (sau nửa đêm)') >= 0);
  dung('người chấm lại', html.indexOf('Người chấm lại: Quản Lý Mẫu lúc 08:15 ngày 14/12 (sau nửa đêm) · 8 điểm') >= 0);
  dung('không nút chấm', html.indexOf('data-cvdiemc') < 0 && g.ra.footer === '');
  g.cvCt.kq.xong = { nguoi: 'chưa có thông tin', luc: 'chưa có thông tin', thieu: 1 }; g.cvCt.kq.cham = null; g.cvCtVe();
  dung('thiếu dữ liệu', g.ra.html.indexOf('Lúc chưa có thông tin') >= 0 && g.ra.html.indexOf('Người chấm lại') < 0);
});

Promise.all(cho).then(function () {
  console.log('\n' + ket.dat + ' ca dat, ' + ket.hong + ' ca hong');
  process.exit(ket.hong ? 1 : 0);
});
