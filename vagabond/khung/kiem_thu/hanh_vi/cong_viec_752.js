/* Ca kiểm HÀNH VI v752: Công việc của ca (87-cham-cong.js, 94-nhan-su-them.js).
 *
 * Anh Việt duyệt 08/12/2026: việc của ca hiện dưới nút chấm; còn việc chặn thì nút Ra ca xám
 * "Còn N việc"; Không làm được vẫn Ra ca (1A). Nạp THẬT cả hai phần vào node với khung màn giả,
 * vẽ màn bằng dữ liệu giả rồi kiểm HTML và trạng thái.
 *
 * Chạy:  node vagabond/khung/kiem_thu/hanh_vi/cong_viec_752.js
 */
'use strict';

var fs = require('fs');
var path = require('path');
var vm = require('vm');

var GOC = path.resolve(__dirname, '..', '..', '..', '..');
function doc(t) { return fs.readFileSync(path.join(GOC, 'vagabond', 'public', 'js', 'bep', t), 'utf8'); }

function moi() {
  var ra = { toast: [], go: [] };
  var g = {
    ra: ra, console: console, Promise: Promise, JSON: JSON, Math: Math, Date: Date, String: String, Object: Object, Number: Number,
    h: function (s) { return (s == null ? '' : String(s)).replace(/[&<>"']/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]; }); },
    money: function (n) { return String(Math.round(n || 0)).replace(/\B(?=(\d{3})+(?!\d))/g, '.'); },
    posChipNut: function (attr, chu, dang, x, mau) { return '<button type="button" ' + attr + ' data-dang="' + (dang ? 1 : 0) + '" style="color:' + mau + '">' + chu + '</button>'; },
    frame: function (t, html, opt) { ra.t = t; ra.html = html; ra.footer = (opt || {}).footer || ''; return { querySelector: function () { return null; } }; },
    toast: function (m) { ra.toast.push(m); },
    go: function (f) { ra.go.push(f); },
    coQuyenCaiDatNs: function () { return false; }, hasRole: function () { return false; },
    document: { querySelector: function () { return null; }, getElementById: function () { return null; } },
    setTimeout: setTimeout, navigator: {}, localStorage: { getItem: function () { return ''; }, setItem: function () {} }
  };
  vm.createContext(g); require('./loc_gon_that.js')(g);
  vm.runInContext(doc('87-cham-cong.js'), g, { filename: '87-cham-cong.js' });
  vm.runInContext(doc('94-nhan-su-them.js'), g, { filename: '94-nhan-su-them.js' });
  return g;
}

var ket = { dat: 0, hong: 0 };
function dung(mo, dk) { if (!dk) throw new Error(mo); }
function ca(ten, ham) {
  try { ham(); ket.dat++; console.log('  DAT   ' + ten); }
  catch (e) { ket.hong++; console.log('  HONG  ' + ten + '\n        ' + e.message); }
}
function dem(s, x) { return s.split(x).length - 1; }

function viec(ma, tt, k, chu, mau, them) {
  return Object.assign({ ma: ma, ten: 'Việc ' + ma, han: '21:45 - 22:30', bang_chung: '', tt: tt, k: k, chu: chu, mau: mau, ai_xong: '', ly_do: '', chan_ra: 1, duoc_xong: 1, chung: 1 }, them || {});
}
function ccKq(viecCa, nut) {
  return { co_ho_so: 1, dong_y: { anh: 1, vi_tri: 1, thiet_bi: 1 }, nut: { viec: nut || 'ra', chu: nut === 'vao' ? 'Vào ca' : 'Ra ca' }, bay_gio: '2026-12-08 21:58',
    ca: { ma: 'LC-1', ten_ca: 'Full Tối', gio: '14:00 - 22:30', ten_ngay: 'Hôm nay', vao: '13:58', diem: 'Điểm Mẫu A' }, dk: [], chan: '', gan_day: [], viec: viecCa };
}
var BA = { ds: [viec('a', 'Xong', 'xong', 'Xong 21:12', 'g', { ai_xong: 'Người Mẫu A' }), viec('b', 'Chưa làm', 'chua', 'Chưa làm', 'y'),
  viec('c', 'Không làm được', 'khong', 'Không làm được', 'r', { ly_do: 'Hết khăn lau' })], xong: 2, tong: 3, con_chan: 1, cau_chan: 'Còn 1 việc của ca chưa xong: Việc b.', chan_bat: 1 };

ca('còn việc chặn: nút Ra ca xám, ghi "Còn 1 việc", chip đỏ và câu đỏ dưới nút, thẻ việc hiện ngay dưới', function () {
  var g = moi();
  g.ccKq = ccKq(BA); g.ccVe();
  var html = g.ra.html;
  dung('nút xám', /data-cccham="1" data-ccmau="xam"[^>]*aria-disabled="true"/.test(html));
  dung('Còn 1 việc trên nút', html.indexOf('>Còn 1 việc<') >= 0);
  dung('chip đỏ', html.indexOf('✕ Còn 1 việc của ca') >= 0);
  dung('câu đỏ', html.indexOf('Xong hết việc của ca mới Ra ca được. Còn 1 việc ở ngay dưới.') >= 0);
  dung('thẻ việc', html.indexOf('VIỆC CỦA CA TRƯỚC KHI RA CA') > html.indexOf('data-cccham'));
  dung('3 dòng bấm được', dem(html, 'data-ccviec=') === 3);
  dung('tên người làm', html.indexOf('Người Mẫu A') >= 0);
  dung('2/3 xong', html.indexOf('2/3 xong') >= 0);
});

var cho = [];
function caHua(ten, ham) {
  cho.push(Promise.resolve().then(ham).then(function () { ket.dat++; console.log('  DAT   ' + ten); },
    function (e) { ket.hong++; console.log('  HONG  ' + ten + '\n        ' + e.message); }));
}
function bamCham(g) { return g.ccBam({ target: { closest: function (s) { return s === '[data-cccham]' ? {} : null; } } }); }

caHua('bấm nút Ra ca khi còn việc: đọc lại máy chủ, vẫn còn việc thì không chấm, báo câu chặn', function () {
  var g = moi(), goi = [];
  g.api = function (m) { goi.push(m); return Promise.resolve(m === 'vagabond.cham_cong.cua_toi' ? ccKq(BA) : {}); };
  g.ccKq = ccKq(BA);
  return bamCham(g).then(function () {
    dung('đọc lại trước khi chặn: ' + goi.join(','), goi[0] === 'vagabond.cham_cong.cua_toi');
    dung('không gọi cham: ' + goi.join(','), goi.indexOf('vagabond.cham_cong.cham') < 0);
    dung('báo câu chặn', g.ra.toast[0] === BA.cau_chan);
    dung('nhả khoá bấm', !g.ccDang);
  });
});

caHua('Codex #690: việc chung vừa được người khác xong ở máy khác: đọc lại thấy hết việc thì chấm Ra ca luôn, không bắt mở lại màn', function () {
  var g = moi(), goi = [], moiKq = ccKq(Object.assign({}, BA, { con_chan: 0, cau_chan: '' }));
  moiKq.kiem = 'wifi';
  g.api = function (m) { goi.push(m); return Promise.resolve(m === 'vagabond.cham_cong.cua_toi' ? moiKq : { loai: 'Ra ca', luc: '22:00' }); };
  g.ccBienNhan = function () { return 'Đã Ra ca'; };
  g.ccKq = ccKq(BA);
  return bamCham(g).then(function () {
    dung('đọc lại rồi chấm: ' + goi.join(','), goi.join(',') === 'vagabond.cham_cong.cua_toi,vagabond.cham_cong.cham');
    dung('không báo chặn: ' + g.ra.toast.join('|'), g.ra.toast.indexOf(BA.cau_chan) < 0);
  });
});

ca('việc Không làm được không chặn (1A): hết việc chưa làm thì nút Ra ca màu cam, chip xanh đủ việc', function () {
  var g = moi(), xong = JSON.parse(JSON.stringify(BA));
  xong.con_chan = 0; xong.ds[1] = viec('b', 'Xong muộn', 'xong_muon', 'Xong muộn 22:41', 'y');
  g.ccKq = ccKq(xong); g.ccVe();
  dung('nút cam', /data-cccham="1" data-ccmau="cam"/.test(g.ra.html));
  dung('chip xanh', g.ra.html.indexOf('✓ Xong 2/3 việc') >= 0);
  dung('không có câu đỏ', g.ra.html.indexOf('Xong hết việc của ca mới') < 0);
});

ca('nút đang là Vào ca hay công tắc chung tắt: không chặn, không xám', function () {
  var g = moi();
  g.ccKq = ccKq(BA, 'vao'); g.ccVe();
  dung('Vào ca xanh', /data-cccham="1" data-ccmau="xanh"/.test(g.ra.html));
  var tat = JSON.parse(JSON.stringify(BA)); tat.chan_bat = 0;
  g.ccKq = ccKq(tat); g.ccVe();
  dung('tắt: cam', /data-cccham="1" data-ccmau="cam"/.test(g.ra.html));
  dung('ccConViec 0', g.ccConViec(g.ccKq) === 0);
});

ca('không có việc: màn Chấm công như cũ, không có thẻ việc', function () {
  var g = moi();
  g.ccKq = ccKq(null); g.ccVe();
  dung('không thẻ', g.ra.html.indexOf('VIỆC CỦA CA') < 0);
});

ca('hộp một việc: cần ảnh chỉ có Chụp ảnh; cần video có video và ảnh; quá hạn không cho muộn chỉ còn Không làm được', function () {
  var g = moi();
  var a = g.ccLuaChonViec({ bang_chung: 'anh', duoc_xong: 1 }).map(function (x) { return x.k; });
  dung('ảnh: ' + a, a.join() === 'anh,khong');
  var v = g.ccLuaChonViec({ bang_chung: 'video', duoc_xong: 1 }).map(function (x) { return x.k; });
  dung('video: ' + v, v.join() === 'video,anh,khong');
  var t = g.ccLuaChonViec({ bang_chung: '', duoc_xong: 1 }).map(function (x) { return x.k; });
  dung('thường: ' + t, t.join() === 'xong,anh,video,khong');
  var q = g.ccLuaChonViec({ bang_chung: 'anh', duoc_xong: 0 }).map(function (x) { return x.k; });
  dung('quá hạn: ' + q, q.join() === 'khong');
});

ca('màn Công việc: ba hàng chip có đếm, tìm không dấu, dòng có chip, người làm và điểm; nút cấu hình chỉ cho người sửa được', function () {
  var g = moi();
  g.cvKq = { tu: '2026-12-08', den: '2026-12-08', sua_cau_hinh: 0, diem: [{ ma: 'd1', ten: 'Điểm Mẫu A' }],
    nhom: [{ k: '', t: 'Tất cả' }, { k: 'chua', t: 'Chưa làm' }, { k: 'xong', t: 'Xong' }], dem: { '': 2, chua: 1, xong: 1 },
    dong: [{ ma: 'v1', ten: 'Tắt cầu dao khu B', ai: 'Full Tối · 3 người', han: '21:45 - 22:30', k: 'xong', chu: 'Xong 21:50', mau: 'g', diem_so: 10, nguoi_xong: 'Người Mẫu B', loai_tep: 'video', ten_diem: 'Điểm Mẫu A' },
      { ma: 'v2', ten: 'Đóng lò nướng', ai: 'Người Mẫu C', han: '21:45 - 22:30', k: 'chua', chu: 'Chưa làm', mau: 'y', ten_diem: 'Điểm Mẫu A' }] };
  g.cvVe();
  var html = g.ra.html;
  dung('chip đếm', html.replace(/<\/?span>/g, '').indexOf('Tất cả 2') >= 0 && html.replace(/<\/?span>/g, '').indexOf('Chưa làm 1') >= 0);
  dung('chip ngày', html.indexOf('Tháng này') >= 0 && html.indexOf('Mọi điểm') >= 0);
  dung('dòng xong có người, điểm, video', html.indexOf('✓ Người Mẫu B bấm Đã xong · 10 điểm · ▶ video') >= 0);
  dung('2 dòng', dem(html, 'data-cvct=') === 2);
  dung('không có nút cấu hình', g.ra.footer === '');
  g.cvS.tim = 'lo nuong';
  dung('tìm không dấu', dem(g.cvDsHtml(), 'data-cvct=') === 1);
  g.cvS.tim = 'khong co';
  dung('rỗng có câu', g.cvDsHtml().indexOf('Không thấy việc nào khớp') >= 0);
  g.cvS.tim = ''; g.cvKq.sua_cau_hinh = 1; g.cvVe();
  dung('Kế toán thấy Giao việc tự động', g.ra.footer.indexOf('Giao việc tự động') >= 0 && g.ra.footer.indexOf('+ Giao việc') >= 0);
});

ca('form Giao việc: thêm nhiều việc một lần, bỏ gạch đầu dòng; chip chọn nhiều bật tắt; mặc định Chỉ nhắc, cho xong muộn', function () {
  var g = moi();
  var ds = g.cvTachViec('- Tắt đèn bảng hiệu\n\n2. Đóng lò nướng\n• Đổ rác  ');
  dung('tách: ' + JSON.stringify(ds), JSON.stringify(ds) === JSON.stringify(['Tắt đèn bảng hiệu', 'Đóng lò nướng', 'Đổ rác']));
  dung('bật', JSON.stringify(g.cvDao(['d1'], 'd2')) === '["d1","d2"]');
  dung('tắt', JSON.stringify(g.cvDao(['d1', 'd2'], 'd1')) === '["d2"]');
  var q = g.cvQMoi('mot_lan', '2026-12-08');
  dung('mặc định', q.chan_ra === 0 && g.cvCheDo(q) === 1 && q.cho_muon === 1 && q.phat_muon === 0 && q.ngay === '2026-12-08' && q.lap === 'mot_lan');
  g.cvCKq = { hom_nay: '2026-12-08', chon: { ca: [{ ma: 'FT', ten: 'Full Tối' }], diem: [{ ma: 'd1', ten: 'Điểm Mẫu A' }] }, cv: { quy_tac: [], mau: [] } };
  g.cvQ = Object.assign(q, { ten: 'Đóng cửa', gia_tri: ['FT'], viec: [{ ten: 'Tắt đèn', bang_chung: 'anh' }], phat_khong: 1, tien_khong: 50000 });
  g.cvQVe();
  var html = g.ra.html;
  dung('không ô select', html.indexOf('<select') < 0);
  dung('tên ca đã chọn', html.indexOf('Full Tối') >= 0);
  dung('chip ảnh', html.indexOf('📷 Ảnh') >= 0);
  dung('ô tiền 50.000', html.indexOf('50.000') >= 0);
  dung('nhắc là tin Zalo', html.indexOf('Tin Zalo cho nhóm Nhân sự') >= 0);
  dung('nút Mẫu và Lưu', g.ra.footer.indexOf('Mẫu công việc') >= 0 && g.ra.footer.indexOf('>Lưu<') >= 0);
});

ca('Giao việc tự động: lọc Khoá, Chỉ nhắc, Tắt, giao theo; tóm tắt cấu hình đọc được', function () {
  var g = moi();
  var chon = { ca: [{ ma: 'FT', ten: 'Full Tối' }] };
  var ds = [{ ten: 'Đóng cửa', hoat_dong: 1, chan_ra: 1, doi_tuong: 'ca', gia_tri: ['FT'], viec: [{ ten: 'Tắt đèn' }], lap: 'thu', thu: [0, 4], tu: '21:45', den: '22:30' },
    { ten: 'Vệ sinh tuần', hoat_dong: 0, doi_tuong: 'bo_phan', gia_tri: ['BP'], viec: [{ ten: 'Lau kính' }], lap: 'ngay' }];
  dung('khoá', g.cvLocQt(ds, { tt: 'khoa', dt: '', tim: '' })[0].ten === 'Đóng cửa' && !g.cvLocQt(ds, { tt: 'nhac', dt: '', tim: '' }).length);
  dung('chọn nhiều: còn bật', g.cvLocQt(ds, { tt: 'khoa|nhac', dt: '', tim: '' }).map(function (x) { return x.ten; }).join() === 'Đóng cửa');
  dung('loại trừ Khoá', g.cvLocQt(ds, { tt: '!khoa|nhac', dt: '', tim: '' }).map(function (x) { return x.ten; }).join() === 'Vệ sinh tuần');
  dung('đã tắt', g.cvLocQt(ds, { tt: 'tat', dt: '', tim: '' })[0].ten === 'Vệ sinh tuần');
  dung('tìm theo tên việc', g.cvLocQt(ds, { tt: '', dt: '', tim: 'lau kinh' }).length === 1);
  var tt = g.cvTomQt(ds[0], chon);
  dung('tóm tắt: ' + tt, tt === '1 việc · Ca làm việc: Full Tối · T2, T6 · 21:45 - 22:30');
  dung('rút tên', g.cvTomTen(['A', 'B', 'C', 'D', 'E']) === 'A, B, C và 2 người nữa');
});

ca('Codex #690: chưa tới giờ thì hộp nói giờ bắt đầu, chỉ còn Không làm được; quá hạn thì nói quá hạn', function () {
  var g = moi();
  var c = g.ccCauKhongXong({ chua_toi: '21:45', duoc_xong: 0 });
  dung('chưa tới giờ: ' + c, c.indexOf('Chưa tới giờ') === 0 && c.indexOf('21:45') > 0);
  var q = g.ccCauKhongXong({ chua_toi: '', duoc_xong: 0 });
  dung('quá hạn: ' + q, q.indexOf('quá hạn') > 0);
  var k = g.ccLuaChonViec({ bang_chung: '', duoc_xong: 0, chua_toi: '21:45' }).map(function (x) { return x.k; });
  dung('chưa tới giờ chỉ còn Không làm được: ' + k, k.join() === 'khong');
});

caHua('Codex #690: đọc lại thấy hết việc mà cần chụp ảnh thì xin bấm lại, không mở máy ảnh sau khi chờ máy chủ', function () {
  var g = moi(), goi = [], chup = 0, moiKq = ccKq(Object.assign({}, BA, { con_chan: 0, cau_chan: '' }));
  moiKq.chup_anh = 1; moiKq.kiem = 'wifi';
  g.api = function (m) { goi.push(m); return Promise.resolve(m === 'vagabond.cham_cong.cua_toi' ? moiKq : {}); };
  g.ccChupAnh = function () { chup++; return new Promise(function () {}); };
  g.ccKq = ccKq(BA);
  var xong = bamCham(g).then(function () {
    dung('chỉ đọc lại, không chấm: ' + goi.join(','), goi.join(',') === 'vagabond.cham_cong.cua_toi');
    dung('không mở máy ảnh', chup === 0);
    dung('xin bấm lại: ' + g.ra.toast.join('|'), /Bấm Ra ca lại/.test(g.ra.toast.join('|')));
    dung('nhả khoá bấm', !g.ccDang);
  });
  return Promise.race([xong, new Promise(function (_o, loi) { setTimeout(function () { loi(new Error('treo chờ máy ảnh (mở máy ảnh sau khi chờ máy chủ)')); }, 500); })]);
});

Promise.all(cho).then(function () {
  console.log('\n' + ket.dat + ' ca dat, ' + ket.hong + ' ca hong');
  process.exit(ket.hong ? 1 : 0);
});
