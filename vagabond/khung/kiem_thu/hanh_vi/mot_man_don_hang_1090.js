/* Ca kiểm HÀNH VI v1090 (anh Việt 27/12/2026): Vận đơn gộp vào màn Đơn hàng.
 *
 * NẠP THẬT vào node với DOM giả: TOÀN BỘ 01-khung-app.js, 12-van-don.js, 15-khuon-danh-sach.js,
 * 63-don-dat-truoc.js. Bấm nút, bấm dòng bằng sự kiện click thật; chỉ giả biên API. Dữ liệu giả.
 *
 * Chạy:  node vagabond/khung/kiem_thu/hanh_vi/mot_man_don_hang_1090.js
 */
'use strict';
var fs = require('fs');
var path = require('path');
var vm = require('vm');
var dg = require('./dom_gia.js');
var BEP = path.resolve(__dirname, '..', '..', '..', 'public', 'js', 'bep');
function doc(t) { return fs.readFileSync(path.join(BEP, t), 'utf8'); }
function layHam(src, ten) {
  var dau = src.search(new RegExp('\\n(async )?function ' + ten + '\\('));
  if (dau < 0) throw new Error('Khong thay ham ' + ten);
  dau += 1;
  for (var j = src.indexOf('{', dau), sau = 0; j < src.length; j++) {
    if (src[j] === '{') sau++;
    else if (src[j] === '}' && !--sau) return src.slice(dau, j + 1);
  }
}
var dat = 0, hong = 0, noMuon = [];
function la(nhan, duoc, mong) {
  var a = JSON.stringify(duoc), b = JSON.stringify(mong);
  if (a === b) { dat++; console.log('  DAT   ' + nhan); } else { hong++; console.log('  HONG  ' + nhan + '\n        duoc ' + a + '\n        mong ' + b); }
}
process.on('unhandledRejection', function (e) { noMuon.push(String(e && e.stack || e)); });
async function nghi() { for (var i = 0; i < 40; i++) await new Promise(function (r) { setImmediate(r); }); }

var TEN_NHOM = { xu: 'Cần xử lý', tra: 'Chờ trả tiền', gan: 'Cần phân công', lay: 'Khách tự lấy', dang: 'Đang giao', xong: 'Đã giao', huy: 'Đã huỷ' };
var TT = { xu: 'can_xu', tra: 'cho_tt', gan: 'cho_giao', lay: 'cho_giao', dang: 'cho_giao', xong: 'da_giao', huy: 'da_huy' };
function don(ma, nhom, vdo, them) {
  return Object.assign({ khoa: 'web:' + ma, nguon: 'web', nhan_nguon: 'Web', ma: ma, ngay: '2026-11-20', gio: '9h - 11h', khach: 'Khách ' + ma, sdt: '',
    mon: [{ ma: 'M', ten: 'Bánh A', sl: 1 }], diem: 'TCV', tu_lay: 0, dia_chi: '1 Đường Giả', tt: TT[nhom], nhom: nhom, nhan_tt: 'Chờ giao', mo: 'X', man: 'VD',
    pancake_id: ma, tien: null, ghi_chu: '', thu: 0, loi_chuc: '', sales: '', tre: 0, vdo: vdo ? Object.assign({ name: 'VD-' + ma, trang_thai: 'Chờ giao', kenh: 'Shipper nội bộ', dia_chi: '1 Đường Giả' }, vdo) : undefined }, them || {});
}
function rows() {
  return [don('A1', 'gan', {}), don('A2', 'gan', null), don('A3', 'gan', { kenh: 'Ahamove' }), don('A4', 'gan', {}, { ngay: '2026-11-21' }),
    don('B1', 'xu', { trang_thai: 'Không giao được', ly_do_loi: 'Sai địa chỉ' }), don('C1', 'tra', {}, { don_erp: 'C1' }),
    don('D1', 'lay', { trang_thai: 'Chờ khách lấy', kenh: 'Khách tự lấy', diem_pickup: 'TCV' }), don('D2', 'lay', { trang_thai: 'Chờ khách lấy', kenh: 'Khách tự lấy', diem_pickup: 'TCV' }, { thu: 90000 }),
    don('E1', 'dang', { trang_thai: 'Đang giao', shipper: 'giao@vi-du.test' }, { nguoi_giao: 'Người Giao' }), don('F1', 'xong', { trang_thai: 'Đã giao' }), don('G1', 'huy', { trang_thai: 'Huỷ' }),
    don('S1', 'gan', null, { khoa: 'si:S1', nguon: 'si', nhan_nguon: 'Sỉ', man: 'BSI' })];
}
function kq(ds) {
  return { rows: ds, hom_nay: '2026-11-20', diem_cua_toi: '', cac_diem: [{ ma: 'TCV', ten: '9TCV' }], nguon: [{ k: 'web', ten: 'Web' }, { k: 'si', ten: 'Sỉ' }],
    nhom: Object.keys(TEN_NHOM).map(function (k) { return { k: k, ten: TEN_NHOM[k] }; }), an: [], diem_giao_web: '', sua_cai_dat: 0, len_don: 1 };
}

function napApp(vai, rong) {
  var tl = dg.taiLieuGia();
  tl.head = new dg.ElementGia('head');
  var vgb = tl.createElement('div'); vgb.id = 'vgb'; tl.body.appendChild(vgb);
  var a = { goi: [], sheet: [], toast: [], xac: [], dap: {}, dongY: true, ds: rows() };
  var g = {
    console: console, JSON: JSON, Math: Math, Number: Number, String: String, Object: Object, Array: Array, Promise: Promise, Error: Error, RegExp: RegExp,
    parseFloat: parseFloat, parseInt: parseInt, isNaN: isNaN, Date: Date, URL: URL, URLSearchParams: URLSearchParams, encodeURIComponent: encodeURIComponent, isFinite: isFinite,
    document: tl, location: { hostname: 'app.vi-du.test', pathname: '/bep', search: '', hash: '', href: 'https://app.vi-du.test/bep' }, navigator: {}, innerWidth: rong ? 1366 : 390,
    APPNAME: 'Vagabond', history: { state: null, pushState: function () {}, replaceState: function () {}, back: function () {} },
    sessionStorage: { getItem: function () { return null; }, setItem: function () {}, removeItem: function () {} },
    localStorage: { getItem: function () { return null; }, setItem: function () {}, removeItem: function () {} },
    frappe: { session: { user: 'toi@vi-du.test' } }, requestAnimationFrame: function (f) { f(); },
    setTimeout: function (f) { f(); return 0; }, clearTimeout: function () {}, setInterval: function () { return 0; }, clearInterval: function () {},
    hasRole: function (v) { return vai.indexOf(v) >= 0; },
    toast: function (t) { a.toast.push(String(t)); }, baoTin: function (t) { a.toast.push(String(t)); },
    sheet: function (t, ds, cur, chon) { a.sheet.push({ t: t, ds: ds, chon: chon }); },
    confirmSheet: function (t) { a.xac.push(t); return Promise.resolve(a.dongY); },
    api: function (m, ts) {
      var ten = m.split('.').slice(-2).join('.');
      a.goi.push([ten, JSON.parse(JSON.stringify(ts || {}))]);
      if (ten === 'so_don.danh_sach') return Promise.resolve(JSON.parse(JSON.stringify(kq(a.ds))));
      if (ten === 'van_don.ds_shipper') return Promise.resolve([{ user: 'giao@vi-du.test', ten: 'Người Giao' }]);
      if (ten === 'van_don.ds_diem_pickup') return Promise.resolve([{ ma: 'TCV', ngan: '9TCV', nhan: '9TCV' }]);
      if (ten === 'van_don.dong_bo_pancake' && a.sauDongBo) a.sauDongBo();
      return Promise.resolve(a.dap[ten] === undefined ? (/danh_sach|chuyen_dang_chay/.test(ten) ? [] : {}) : a.dap[ten]);
    }
  };
  g.window = g; g.addEventListener = function () {};
  vm.createContext(g);
  vm.runInContext([
    'var root = document.getElementById("vgb");',
    'function h(s) { return String(s == null ? "" : s).replace(/&/g,"&amp;").replace(/</g,"&lt;").replace(/>/g,"&gt;").replace(/"/g,"&quot;"); }',
    'function dSkin() {} function vgbCss() {} function busy() {} function errMsg(e) { return (e && e.message) || ""; } function today() { return "2026-11-20"; }',
    'function isSales() { return hasRole("Sales User"); } function srchBox() { return ""; } function dateRow() { return ""; }',
    'async function scrHome() { frame(APPNAME, "<div>trang chu</div>"); }',
  ].concat(['money', 'dmy', 'anhMon', 'vgbChuan', 'vgbKhop', 'addDays'].map(function (x) { return layHam(doc('00-nen.js'), x); }))
    .concat([layHam(doc('09-tinh-tien-quay.js'), 'posChipNut'), layHam(doc('09-tinh-tien-quay.js'), 'locTim'), layHam(doc('09-tinh-tien-quay.js'), 'locHang'), layHam(doc('13-khuyen-mai.js'), 'kmHangChip')]).join('\n'), g);
  ['01-khung-app.js', '12-van-don.js', '15-khuon-danh-sach.js', '63-don-dat-truoc.js'].forEach(function (t) { vm.runInContext(doc(t), g, { filename: t }); });
  /* Màn đi tới: chỉ ghi tên và mã, có ca riêng cho từng màn. */
  vm.runInContext('var __den = []; S.user = "toi@vi-du.test";' + ['scrVdView', 'scrVdGoiXe', 'scrDonSiWebCt', 'scrVdCod', 'scrVdTuyen', 'ddeMoQr'].map(function (x) {
    return x + ' = function (a, b) { __den.push([' + JSON.stringify(x) + '].concat([a, b].filter(function (y) { return y !== undefined; }))); };'; }).join('') + ' var bsiMo = "";', g);
  g.hasRole = function (v) { return vai.indexOf(v) >= 0; };
  a.g = g; a.tl = tl;
  a.den = function () { var x = g.__den.slice(); g.__den.length = 0; return JSON.parse(JSON.stringify(x)); };
  a.ghi = function () { var x = a.goi.filter(function (y) { return !/danh_sach|ds_shipper|ds_diem_pickup/.test(y[0]); }); a.goi = []; return x; };
  a.dinh = function () { return vm.runInContext('S.stack[S.stack.length - 1].name', g); };
  a.mo = async function (man) { await g.reset(g.scrHome); g.go(g[man || 'scrSoDonDatTruoc']); await nghi(); a.goi = []; };
  a.the = function (ma) { return tl.querySelectorAll('[data-sddthe]').filter(function (x) { return x.getAttribute('data-sddthe').split(':')[1] === ma; })[0]; };
  a.nut = function (ma) { return a.the(ma).querySelector('[data-sddviec]'); };
  a.bam = async function (x) { x.click(); await nghi(); };
  return a;
}
var CHU = ['A1', 'A2', 'A3', 'B1', 'C1', 'D1', 'D2', 'E1', 'F1', 'S1'];
function chuNut(a) { return CHU.map(function (m) { var n = a.nut(m); return m + ':' + (n ? n.textContent : ''); }); }

(async function () {
  var a = napApp(['Sales User']);
  await a.mo();
  la('nút trên dòng là đúng một việc kế tiếp', chuNut(a), ['A1:Phân công', 'A2:Phân công', 'A3:Gọi xe', 'B1:Giao lại', 'C1:Gửi lại mã QR', 'D1:Khách đã lấy', 'D2:Khách đã lấy', 'E1:Link theo dõi', 'F1:', 'S1:Mở đơn']);

  /* Phân công ngay trên dòng. */
  await a.bam(a.nut('A1'));
  la('mở bảng chọn người giao, có người và điểm lấy, chưa có người chở thì không mời gỡ', a.sheet[0].ds.map(function (x) { return x.value; }).slice(0, 3), ['giao@vi-du.test', 'diem:TCV', 'app:Ahamove']);
  a.sheet[0].chon(a.sheet[0].ds[0]); await nghi();
  la('gán đúng vận đơn, đúng người', a.ghi(), [['van_don.gan_shipper', { name: 'VD-A1', shipper: 'giao@vi-du.test' }]]);
  la('gán xong ở lại màn Đơn hàng', a.dinh(), 'scrSoDonDatTruoc');

  /* Đơn chưa vào giao hàng: hệ thống tự đồng bộ ngày đó rồi mới cho chọn người. */
  a.sheet = []; a.sauDongBo = function () { a.ds[1].vdo = { name: 'VD-A2', trang_thai: 'Chờ giao' }; };
  await a.bam(a.nut('A2'));
  la('đồng bộ đúng ngày của đơn', a.ghi(), [['van_don.dong_bo_pancake', { ngay: '2026-11-20' }]]);
  a.sheet[0].chon({ value: 'giao@vi-du.test', label: 'x' }); await nghi();
  la('gán đúng vận đơn vừa tạo', a.ghi(), [['van_don.gan_shipper', { name: 'VD-A2', shipper: 'giao@vi-du.test' }]]);
  a.sheet = []; a.sauDongBo = null; a.ds[1].vdo = undefined; await a.mo();
  await a.bam(a.nut('A2'));
  la('đồng bộ xong vẫn chưa có vận đơn: báo, không mở bảng chọn', [a.sheet.length, /chưa vào danh sách giao hàng/.test(a.toast.pop())], [0, true]);

  /* Các việc khác. */
  a.den(); a.ghi();
  await a.bam(a.nut('A3')); la('gọi xe: xem cước trước, chưa đặt', [a.den(), a.ghi()], [[['scrVdGoiXe', 'VD-A3', 'Ahamove']], []]);
  await a.mo(); await a.bam(a.nut('C1')); la('gửi lại mã QR đúng đơn', a.den(), [['ddeMoQr', 'C1']]);
  await a.bam(a.nut('D2')); la('khách lấy mà còn tiền phải thu: mở chi tiết để thu, không đóng đơn', [a.den(), a.ghi()], [[['scrVdView', 'VD-D2']], []]);
  await a.mo(); a.dongY = false; await a.bam(a.nut('D1')); la('không đồng ý thì không ghi', [a.ghi(), a.xac.length], [[], 1]);
  a.dongY = true; await a.bam(a.nut('D1')); la('đồng ý mới đóng đơn', a.ghi(), [['van_don.giao_xong', { name: 'VD-D1' }]]);
  await a.bam(a.nut('S1')); la('đơn sỉ mở màn của đơn sỉ', a.den(), [['scrDonSiWebCt']]);

  /* Ô số lọc theo nhóm, không đọc lại máy chủ. */
  await a.mo(); a.goi = [];
  await a.bam(a.tl.querySelector('[data-sddso="lay"]'));
  la('ô Khách tự lấy: hai đơn, vẽ lại không chờ mạng', [a.tl.querySelectorAll('[data-sddthe]').length, a.goi.length], [2, 0]);
  await a.bam(a.tl.querySelector('[data-sddso="lay"]'));
  la('bấm lại là bỏ lọc', a.tl.querySelectorAll('[data-sddthe]').length, 11);

  /* Gộp chuyến. */
  a.sheet = []; await a.bam(a.tl.getElementById('sddNhieu'));
  la('Giao nhiều đơn đủ việc', a.sheet[0].ds.map(function (x) { return x.value; }), ['gop', 'tuyen', 'in', 'cod', 'dong_bo', 'tay']);
  a.sheet[0].chon({ value: 'gop' }); await nghi();
  la('gộp chuyến: chỉ đơn cần phân công, không có nút trên dòng', [a.tl.querySelectorAll('[data-sddthe]').length, a.tl.querySelectorAll('[data-sddviec]').length], [4, 0]);
  await a.bam(a.the('A1')); await a.bam(a.the('A3')); await a.bam(a.the('A2'));
  la('đơn chưa có vận đơn không chọn được', a.tl.getElementById('sddChot').textContent, '🧺 Gộp 2 đơn');
  await a.bam(a.the('A3')); await a.bam(a.the('A3'));
  a.sheet = []; await a.bam(a.tl.getElementById('sddChot')); a.sheet[0].chon({ value: 'giao@vi-du.test' }); await nghi();
  la('gộp đúng các đơn đã chọn', a.ghi().pop(), ['van_don.gop_chuyen', { names: '["VD-A1","VD-A3"]', shipper: 'giao@vi-du.test', chuyen: '' }]);
  la('gộp xong thôi chế độ chọn, về đủ đơn', [!!a.tl.getElementById('sddNhieu'), a.tl.querySelectorAll('[data-sddthe]').length], [true, 11]);
  a.g.sdd.chon = { de: 'gop', ngay: '2026-11-20', ds: { 'VD-A1': 1 } };
  a.g.sddBamChon(a.ds[3]); a.g.sddBamChon(don('F9', 'xong', { trang_thai: 'Đã giao' }));
  la('không gộp khác ngày, không gộp đơn đã giao', Object.keys(a.g.sdd.chon.ds), ['VD-A1']);
  a.g.sdd.chon = null;

  /* Codex vòng 2: việc trong Giao nhiều đơn làm cho đúng ngày đang xem, kể cả Tạo vận đơn tay. */
  var nd = napApp(['Sales User']); await nd.mo();
  async function xemNgay(d) { var o = nd.tl.getElementById('sddNgayO'); o.value = d; o.onchange(); await nghi(); }
  async function chonViec(v) { nd.sheet = []; await nd.bam(nd.tl.getElementById('sddNhieu')); nd.sheet[0].chon({ value: v }); await nghi(); }
  async function veDon() { nd.g.go(nd.g.scrSoDonDatTruoc, true); await nghi(); }
  await xemNgay('2026-11-21'); await chonViec('tay');
  la('Tạo vận đơn tay: ngày giao là ngày đang xem', [nd.g.vdTay.ngay, /id="vdtNgay" value="2026-11-21"/.test(nd.tl.getElementById('vgb').innerHTML)], ['2026-11-21', true]);
  await veDon(); await xemNgay('2026-11-22'); await chonViec('tay');
  la('mở rồi quay ra, xem ngày khác: phiếu còn trống thì theo ngày mới', nd.g.vdTay.ngay, '2026-11-22');
  nd.g.vdTay.khach = 'Khách Giả'; await veDon(); await xemNgay('2026-11-23'); await chonViec('tay');
  la('phiếu đang soạn dở: giữ nguyên ngày và khách', [nd.g.vdTay.ngay, nd.g.vdTay.khach], ['2026-11-22', 'Khách Giả']);
  for (var vk = 0; vk < 2; vk++) {
    await veDon(); await xemNgay('2026-11-2' + (4 + vk)); await chonViec(['cod', 'tuyen'][vk]);
    la(['Đối soát COD', 'Xếp tuyến'][vk] + ' theo ngày đang xem', nd.g.vdNgay, '2026-11-2' + (4 + vk));
  }

  /* Codex vòng 3: con số ở thẻ đầu màn và danh sách mở ra khi bấm phải cùng một phạm vi, đang lọc kiểu gì cũng vậy. */
  var so = napApp(['Sales User']);
  so.ds.push(don('T1', 'gan', {}, { ngay: '2026-11-19', tre: 1 }), don('T2', 'xu', {}, { ngay: '2026-11-18', tre: 1, gio: '15h - 17h' }));
  await so.mo();
  function soTren(chon) { return Number((so.tl.querySelector(chon).textContent.match(/\d+/) || [])[0]); }
  async function banhMo() {
    await so.bam(so.tl.querySelector('[data-sddmon]'));
    var ov = so.tl.querySelectorAll('.sh').pop(), n = ov.querySelectorAll('b').reduce(function (t, b) { return t + Number(b.textContent); }, 0);
    ov.remove(); return n;
  }
  for (var kt1 of ['', 'xong', 'huy', 'gan', 'lay']) {
    so.g.sdd.tt = kt1; so.g.sddVeLai(); await nghi();
    la('Cần chuẩn bị khớp bảng món, trạng thái ' + (kt1 || 'tất cả'), [soTren('[data-sddmon]') > 0, await banhMo()], [true, soTren('[data-sddmon]')]);
  }
  Object.assign(so.g.sdd, { tt: 'xong', nguoi: 'giao@vi-du.test', gio: '9h - 11h', dau: 'thu', tim: 'zzz' }); so.g.sddVeLai(); await nghi();
  la('đang lọc người giao, khung giờ, dấu hiệu thì câu phạm vi nói rõ', /Người Giao, 9h - 11h, Có thu tiền/.test(so.tl.querySelector('[data-sddphamvi]').textContent), true);
  var treGhi = soTren('[data-sddtre]'); await so.bam(so.tl.querySelector('[data-sddtre]'));
  la('bấm dòng trễ giao ra đủ số đơn đã báo, dù đang lọc', [treGhi, so.tl.querySelectorAll('[data-sddthe]').length], [2, 2]);

  /* #1076: chỗ lệch và lỗi nhỏ anh Việt nhắc 27/12/2026. */
  var le = napApp(['Sales User']), dai = 'Căn hộ 12.08 Tháp B, Chung cư Mẫu Thử, 188 Đường Rất Dài Nguyễn Văn Ví Dụ, Phường Mẫu Cuối';
  le.ds.push(don('X1', 'gan', {}, { khach: 'Trần Mẫu', ngay: '2026-11-23', gio: '08:30' }));
  Object.assign(le.ds[0], { dia_chi: dai, ghi_chu: 'Không cho người nhận biết giá', gio: '07h - 09h' });
  await le.mo();
  var theA1 = le.the('A1').textContent;
  la('địa chỉ dài không bị cắt mất phường', theA1.indexOf('Phường Mẫu Cuối') >= 0, true);
  la('ghi chú của khách hiện ngay trên dòng', theA1.indexOf('Không cho người nhận biết giá') >= 0, true);
  la('một kiểu giờ', ['08:30', '08:00', '07h - 09h', '15:00 - 17:30', '10h30', '15:00:00', 'trước 9h', ''].map(le.g.sddGioGon), ['8h30', '8h', '7h - 9h', '15h - 17h30', '10h30', '15h', 'trước 9h', '']);
  async function tim(t) { le.g.sdd.tim = t; le.g.sddVeLai(); await nghi(); return le.tl.querySelectorAll('[data-sddthe]').map(function (x) { return x.getAttribute('data-sddthe'); }); }
  la('xem hôm nay, tìm đơn ngày khác vẫn ra', await tim('trần mẫu'), ['web:X1']);
  la('ghi rõ là ngoài ngày đang xem', /1 đơn khớp ở ngày hoặc bộ lọc khác/.test(le.tl.querySelector('[data-sddngoai]').textContent), true);
  await le.bam(le.nut('X1')); la('đơn tìm ra bấm được việc kế tiếp', le.sheet.length, 1);
  la('gõ chữ không có ở đâu thì báo không có', [await tim('zzz'), !!le.tl.querySelector('[data-sddngoai]')], [[], false]);
  le.g.sdd.chon = { de: 'gop', ngay: '', ds: {} };
  la('đang chọn đơn để gộp thì không trộn đơn ngày khác', await tim('trần mẫu'), []);
  le.g.sdd.chon = null;
  la('đơn đang có người chở thì mời gỡ', [{ name: 'V', shipper: 'x' }, { name: 'V', kenh: 'Ahamove' }, { name: 'V', kenh: 'Shipper nội bộ' }, {}].map(function (d) { return le.g.vdOpsGiao([], d)[0].value === ''; }), [true, true, false, true]);

  /* Chọn nhiều đơn: có Chọn tất cả, Bỏ chọn tất cả (anh Việt 27/12/2026 10:30). */
  var tat = napApp(['Sales User']); await tat.mo();
  async function batChon(de) { tat.g.sdd.tim = ''; tat.g.sdd.ngay = ''; tat.g.sdd.tt = de === 'gop' ? 'gan' : ''; tat.g.sdd.chon = { de: de, ngay: '', ds: {} }; tat.g.sddVeLai(); await nghi(); }
  function nut(k) { return tat.tl.querySelector('[data-sddtatca="' + k + '"]'); }
  function daChon() { return Object.keys(tat.g.sdd.chon.ds).sort(); }
  await batChon('gop');
  la('chưa chọn thì chỉ có Chọn tất cả', [nut(1).textContent, !!nut(0)], ['Chọn tất cả 2 đơn', false]);
  await tat.bam(nut(1));
  la('gộp chuyến: chọn đơn có vận đơn, cùng một ngày', [daChon(), tat.tl.getElementById('sddChot').textContent, !!nut(1)], [['VD-A1', 'VD-A3'], '🧺 Gộp 2 đơn', false]);
  await tat.bam(nut(0)); la('Bỏ chọn tất cả', [daChon(), tat.g.sdd.chon.ngay, !!nut(0)], [[], '', false]);
  await batChon('in'); tat.g.sdd.tim = 'E1'; tat.g.sddVeLai(); await nghi(); await tat.bam(nut(1));
  la('đang tìm thì chỉ chọn đơn tìm thấy', daChon(), ['VD-E1']);
  await batChon('in'); await tat.bam(nut(1));
  la('in phiếu: chọn hết đơn còn phải giao, bỏ đơn đã giao, đã huỷ', daChon().length, tat.ds.filter(function (r) { return r.vdo && r.nhom !== 'xong' && r.nhom !== 'huy'; }).length);
  tat.g.sdd.chon = null;

  var mt = napApp(['Sales User'], 1); await mt.mo();
  la('mọi thẻ đơn mở đầu bằng ô mã đơn', mt.ds.filter(function (r) { var t = mt.the(r.ma); return t && (t.querySelector('[data-sddma]') || {}).textContent !== r.ma; }).map(function (r) { return r.ma; }), []);
  la('máy tính chưa mở đơn nào: khung phải hiện bánh cần chuẩn bị', /Cần chuẩn bị · 1 món/.test(mt.tl.getElementById('sddCt').textContent), true);
  await mt.bam(mt.the('A1')); la('bảng xem đơn mở đầu bằng ô mã đơn', /data-sddma[^>]*>A1</.test(mt.tl.getElementById('sddCt').innerHTML), true);
  la('bấm một đơn thì khung phải là đơn đó', [!!mt.tl.querySelector('[data-sddcho]'), /Khách A1/.test(mt.tl.getElementById('sddCt').textContent)], [false, true]);

  /* Bảng xem đơn: khối giao hàng. */
  function khoi(ma) { return (a.g.sddKhoiGiao(a.ds.filter(function (r) { return r.ma === ma; })[0]).match(/data-sddviec="(\w+)"/g) || []).map(function (x) { return x.slice(14, -1); }); }
  la('đơn cần phân công: đủ việc giao hàng', khoi('A1'), ['gan', 'xe', 'duong', 'in', 'ct']);
  la('đơn đã giao: chỉ xem, in', khoi('F1'), ['duong', 'in', 'ct']);
  la('đơn sỉ không có khối giao hàng', khoi('S1'), []);

  /* Người không phải Sales không thấy việc của Sales. */
  var kt = napApp(['Accounts User']); await kt.mo();
  la('kế toán: không có Phân công, Gọi xe, Giao lại', chuNut(kt), ['A1:', 'A2:', 'A3:', 'B1:', 'C1:Gửi lại mã QR', 'D1:Khách đã lấy', 'D2:Khách đã lấy', 'E1:Link theo dõi', 'F1:', 'S1:Mở đơn']);
  la('kế toán: khối giao hàng không có đổi người, gọi xe', /data-sddviec="(gan|xe)"/.test(kt.g.sddKhoiGiao(kt.ds[0])), false);
  await kt.bam(kt.tl.getElementById('sddNhieu'));
  la('kế toán: không gộp chuyến, xếp tuyến, tạo vận đơn tay (việc của Sales)', kt.sheet[0].ds.map(function (x) { return x.value; }), ['in', 'cod', 'dong_bo']);

  /* Màn Vận đơn cũ. */
  var s = napApp(['Sales User']); await s.mo('scrVanDon');
  la('Sales mở Vận đơn cũ thì vào màn Đơn hàng', [s.dinh(), !!s.tl.querySelector('[data-sddso]')], ['scrSoDonDatTruoc', true]);
  var gh = napApp(['Shipper']); await gh.mo('scrVanDon');
  la('nhân viên giao hàng giữ màn Vận đơn', [gh.dinh(), !!gh.tl.querySelector('[data-sddso]')], ['scrVanDon', false]);
  gh.goi = []; gh.g.go(gh.g.scrSoDonDatTruoc); await nghi();
  la('nhân viên giao hàng không đọc được mọi đơn', gh.goi.filter(function (x) { return x[0] === 'so_don.danh_sach'; }).length, 0);

  /* Máy tính: khung bên phải. */
  var r = napApp(['Sales User'], 1); await r.mo();
  await r.bam(r.the('A1'));
  var o = r.tl.getElementById('sddCt');
  la('bấm đơn thì mở ở khung bên phải, không che danh sách', [o.textContent.indexOf('Khách A1') >= 0, r.tl.querySelectorAll('.sh').length], [true, 0]);
  await r.bam(r.tl.querySelector('[data-sddso="lay"]'));
  la('đổi bộ lọc vẫn giữ đơn đang xem', r.tl.getElementById('sddCt').textContent.indexOf('Khách A1') >= 0, true);
  r.g.sdd.ov._do = function () { return true; }; r.dongY = false;
  await r.bam(r.the('D1'));
  la('còn ô chưa lưu: hỏi, không đồng ý thì giữ đơn cũ', [r.xac.length, r.tl.getElementById('sddCt').textContent.indexOf('Khách A1') >= 0], [1, true]);
  r.g.go(r.g.scrSoDonDatTruoc, true); await nghi();
  la('đọc lại danh sách không làm mất phần đang sửa', !!(r.g.sdd.ov && r.g.sdd.ov._do), true);
  r.g.sdd.ov._do = null; r.ds[0].khach = 'Tên Mới'; r.g.go(r.g.scrSoDonDatTruoc, true); await nghi();
  la('không sửa dở thì khung theo số mới', r.tl.getElementById('sddCt').textContent.indexOf('Tên Mới') >= 0, true);

  /* Bấm đơn này rồi bấm ngay đơn khác, đơn trước trả lời muộn: khung phải là đơn bấm sau. */
  var cham = napApp(['Sales User'], 1), cho = {}, apiGoc = cham.g.api;
  cham.ds.push(don('T1', 'gan', {}, { khoa: 'chat:T1', nguon: 'chat', man: 'HTK', sua: 'T1' }), don('T2', 'gan', {}, { khoa: 'chat:T2', nguon: 'chat', man: 'HTK', sua: 'T2' }));
  cham.g.api = function (m, ts) {
    if (!/mo_sua_don/.test(m)) return apiGoc(m, ts);
    return new Promise(function (ok) { (cho[ts.ma] = cho[ts.ma] || []).push(function () { ok({ p: { ten: 'Khách ' + ts.ma, mon: [] }, sua: { ma: ts.ma }, cua_hang: [], khung_gio: [] }); }); });
  };
  function tra(ma) { (cho[ma] || []).splice(0).forEach(function (f) { f(); }); }
  function khung() { return cham.tl.getElementById('sddCt').textContent; }
  await cham.mo();
  await cham.bam(cham.the('T1')); await cham.bam(cham.the('T2'));
  tra('T2'); await nghi(); tra('T1'); await nghi();
  la('đơn trước trả lời muộn không đè đơn đang xem', [khung().indexOf('Khách T2') >= 0, khung().indexOf('Khách T1') >= 0], [true, false]);
  await cham.bam(cham.the('T1')); await cham.bam(cham.tl.querySelector('[data-sddso="gan"]')); tra('T1'); await nghi();
  la('đổi bộ lọc lúc đơn đang mở: khung là đơn vừa bấm, không phải đơn cũ', [khung().indexOf('Khách T1') >= 0, khung().indexOf('Khách T2') >= 0], [true, false]);

  la('không có lời gọi nổ muộn', noMuon, []);
  console.log(dat + ' ca đạt, ' + hong + ' ca hỏng.');
  process.exit(hong ? 1 : 0);
})().catch(function (e) { console.log('NO: ' + (e && e.stack || e)); process.exit(1); });
