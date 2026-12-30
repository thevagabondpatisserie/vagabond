/* Ca kiểm HÀNH VI v1134 (anh Việt 28/12/2026 09:31): mỗi đơn hiện mã riêng của nguồn, ô tìm nhận mọi mã.
 * Nạp thật 01, 12, 15, 63 vào node với DOM giả, chỉ giả biên API. Dữ liệu giả.
 * Chạy:  node vagabond/khung/kiem_thu/hanh_vi/ma_nguon_don_1134.js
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
  return [
    don('VGB2612E0001', 'gan', { booking_id: 'XE77881' }, { ma_nguon: [{ nhan: 'Mã web', ma: 'DW-2612-00123' }], so: 'DBH-26-12-0456', ycsx_phieu: ['YCSX-26-12-0009'] }),
    don('101001', 'gan', {}, { ma_nguon: [], sdt: '0900000123' }),
    don('VGB2612E0002', 'gan', {}, { ma_nguon: [{ nhan: 'Phiếu tặng', ma: 'TQV-2026-00012' }] }),
    don('BSI-0007', 'gan', {}, { nguon: 'si', man: 'BSI', mo: 'DBH-26-12-0999', ma_nguon: [] })];
}
function kq(ds) {
  return { rows: ds, hom_nay: '2026-11-20', diem_cua_toi: '', cac_diem: [{ ma: 'TCV', ten: '9TCV' }, { ma: 'SALES', ten: '307/1' }], nguon: [{ k: 'web', ten: 'Web' }, { k: 'si', ten: 'Sỉ' }],
    nhom: Object.keys(TEN_NHOM).map(function (k) { return { k: k, ten: TEN_NHOM[k] }; }), an: [], diem_giao_web: '', sua_cai_dat: 0, len_don: 1 };
}

/* Đơn sỉ máy chủ trả khi mở đơn (banh_si.xem_don). Số bịa. */
function donSiCt(name) {
  return { name: name, ma: name.replace('SO-', ''), trang_thai: 'cho_giao', nhan: 'Chờ giao', khach: 'Quán Thử', ma_khach: 'KH-THU', ngay: '2026-11-20', ngay_muon: '2026-11-20', ngay_xn: '2026-11-20', ngay_hen: '2026-11-20', ngay_lam: '2026-11-19',
    lam_da_xep: 0, lich: 'da_chot', lich_nhan: 'Đã chốt', xep_duoc: 1, dat_luc: '2026-11-17 15:36', tra_truoc: 0, cach_tra: '', tong: 81000, chua_vat: 75000, vat: 6000, con_lai: 0, so_cai: 3, ghi_chu: '', hoa_don: '', phieu: [], kho: [], la_ke_toan: 0, loi_giao: '', logo: '',
    nguoi_dat: {}, dong: [{ ma: 'M', ten: 'Bánh A', sl: 3, gia: 27000, tien: 81000, anh: '' }], giao: { dia_chi: '1 Đường Giả', nguoi_nhan: '', sdt_nhan: '', ghi_chu: '' }, van_don: { name: 'VD-X', trang_thai: 'Chờ giao', nguoi_giao: '' } };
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
      if (ten === 'banh_si.xem_don') return Promise.resolve(donSiCt(ts.name));
      if (ten === 'so_don.danh_sach') return Promise.resolve(JSON.parse(JSON.stringify(kq(a.ds))));
      if (ten === 'van_don.ds_shipper') return Promise.resolve([{ user: 'giao@vi-du.test', ten: 'Người Giao' }]);
      if (ten === 'van_don.ds_diem_pickup') return Promise.resolve([{ ma: 'SALES', ngan: '307/1', nhan: 'Pickup tại 307/1' }, { ma: 'TCV', ngan: '9TCV', nhan: 'Pickup tại 9TCV' }]);
      if (ten === 'van_don.dong_bo_pancake' && a.sauDongBo) a.sauDongBo();
      return Promise.resolve(a.dap[ten] instanceof Error ? Promise.reject(a.dap[ten]) : a.dap[ten] === undefined ? (/danh_sach|chuyen_dang_chay/.test(ten) ? [] : {}) : a.dap[ten]);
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
  ['01-khung-app.js', '12-van-don.js', '15-khuon-danh-sach.js', '63-don-dat-truoc.js', '64-banh-si.js'].forEach(function (t) { vm.runInContext(doc(t), g, { filename: t }); });
  /* Màn đi tới: chỉ ghi tên và mã, có ca riêng cho từng màn. */
  vm.runInContext('var __den = []; S.user = "toi@vi-du.test";' + ['scrVdView', 'scrVdGoiXe', 'scrDonSiWebCt', 'scrVdCod', 'scrVdTuyen', 'ddeMoQr', 'scrTaoDonNgoai', 'hoanMoFormDu'].map(function (x) {
    return x + ' = function (a, b) { __den.push([' + JSON.stringify(x) + '].concat([a, b].filter(function (y) { return y !== undefined; }))); };'; }).join('') + ' var bsiMo = "";', g);
  g.hasRole = function (v) { return vai.indexOf(v) >= 0; };
  a.g = g; a.tl = tl;
  a.den = function () { var x = g.__den.slice(); g.__den.length = 0; return JSON.parse(JSON.stringify(x)); };
  a.ghi = function () { var x = a.goi.filter(function (y) { return !/danh_sach|ds_shipper|ds_diem_pickup|dau_chong_nham/.test(y[0]); }); a.goi = []; return x; };
  a.dinh = function () { return vm.runInContext('S.stack[S.stack.length - 1].name', g); };
  a.mo = async function (man) { await g.reset(g.scrHome); g.go(g[man || 'scrSoDonDatTruoc']); await nghi(); a.goi = []; };
  a.the = function (ma) { return tl.querySelectorAll('[data-sddthe]').filter(function (x) { return x.getAttribute('data-sddthe').split(':')[1] === ma; })[0]; };
  a.nut = function (ma) { return a.the(ma).querySelector('[data-sddviec]'); };
  a.bam = async function (x) { x.click(); await nghi(); };
  return a;
}

(async function () {
  var a = napApp(['Sales User']), g = a.g, ds = a.ds;
  await a.mo();
  var chip = function (n) { return n ? n.querySelectorAll('[data-sddmanguon]').map(function (x) { return x.textContent; }) : null; };
  la('chip mã riêng trên thẻ', ds.map(function (r) { return chip(a.the(r.ma)); }), [['Mã web DW-2612-00123'], [], ['Phiếu tặng TQV-2026-00012'], []]);
  g.sddXemChi(ds[0], kq(ds)); await nghi();
  la('chip trong đơn đang xem', chip(a.tl.querySelectorAll('.sh').pop()), ['Mã web DW-2612-00123']);

  var tim = function (q) { return ds.filter(function (r) { return g.sddKhop(r, q); }).map(function (r) { return r.ma; }); };
  la('mã web: có gạch, không gạch, viết thường, phần đuôi', ['DW-2612-00123', 'DW261200123', 'dw-2612-00123', '00123'].map(tim), [['VGB2612E0001'], ['VGB2612E0001'], ['VGB2612E0001'], ['VGB2612E0001', '101001']]);
  la('đơn đặt trước ERP, YCSX, vận đơn, mã xe, phiếu tặng', ['DBH-26-12-0456', 'YCSX-26-12-0009', 'VD-VGB2612E0002', 'XE77881', 'TQV-2026-00012'].map(tim),
    [['VGB2612E0001'], ['VGB2612E0001'], ['VGB2612E0002'], ['VGB2612E0001'], ['VGB2612E0002']]);
  la('đơn sỉ theo số phiếu đặt', tim('DBH-26-12-0999'), ['BSI-0007']);
  la('tìm như cũ: số điện thoại, tên khách, món, mã chính', [tim('0900000123'), tim('khach 101001'), tim('banh a').length, tim('101001')], [['101001'], ['101001'], 4, ['101001']]);
  la('mã không có', tim('DW-2612-99999'), []);

  /* Mã của đơn ngoài khoảng ngày: gọi máy chủ một lần, bấm là mở đúng ngày. */
  var go = async function (q) { var o = a.tl.getElementById('sddDsTim'); o.value = q; o.dispatchEvent(dg.suKien('input', {}, o)); await nghi(); };
  a.goi = []; a.dap['tim_ma_don.tim'] = { ds: [{ ma: 'DW-2611-00045', nguon: 'Web', ngay: '2026-11-02', khach: 'Khách <Giả>', ghi_chu: '', man: '', mo: '' },
    { ma: 'O2O-261102-00045', nguon: 'Gọi món tại bàn', ngay: '', khach: '', ghi_chu: 'TCV · bàn 5', man: '', mo: '' }, { ma: 'BSI-0001', nguon: 'Sỉ', ngay: '2026-10-01', khach: 'Quán', ghi_chu: '', man: 'BSI', mo: 'DBH-1' }] };
  var xa = function () { return a.tl.querySelector('[data-sddxa]'); };
  await go('Lan'); la('chữ thường không gọi tìm mã', [a.goi, xa()], [[], null]);
  await go('00045');
  la('gọi máy chủ đúng một lần', a.goi, [['tim_ma_don.tim', { ma: '00045' }]]);
  la('hiện mã, khách, ghi chú, chữ khách được thoát', [/DW-2611-00045/.test(xa().textContent), /TCV · bàn 5/.test(xa().textContent), xa().innerHTML.indexOf('<Giả>')], [true, true, -1]);
  la('nút: đơn giao thì mở ngày, đơn tại bàn không có nút, đơn sỉ mở thẳng', xa().querySelectorAll('[data-sddxak]').map(function (x) { return x.textContent; }), ['Xem đơn ngày 02/11/2026', 'Mở đơn']);
  a.den(); await a.bam(xa().querySelectorAll('[data-sddxak]')[1]);
  la('đơn sỉ ngoài khoảng ngày mở thẳng cả đơn', [a.den()[0][0], g.bsiMo], ['scrDonSiWebCt', 'DBH-1']);
  await a.mo(); g.sdd.tim = ''; await go('00045'); g.sdd.tt = 'xong'; a.goi = [];
  await a.bam(xa().querySelectorAll('[data-sddxak]')[0]);
  la('mở đúng ngày, giữ mã trong ô tìm, bỏ bộ lọc', [a.goi.filter(function (x) { return x[0] === 'so_don.danh_sach'; })[0][1], g.sdd.tim, g.sdd.tt], [{ tu: '2026-11-02', den: '2026-11-02' }, '00045', '']);
  /* Đang lọc một điểm, đơn tìm ra thuộc điểm khác: mở ngày đó phải thấy đơn (góp ý Codex, PR 1118). */
  var cuDs = a.ds.slice(), nho = [], khac = don('DW-2611-00045', 'xong', null, { ma_nguon: [], diem: 'SALES', ngay: '2026-11-02' });
  g.sdd.tu = g.sdd.den = ''; g.sdd.xa = null; g.sdd.tim = ''; g.sddNhoDiem = function (v) { nho.push(v); }; g.sdd.diem = 'TCV'; await a.mo(); await go('00045');
  a.ds = [khac]; await a.bam(xa().querySelectorAll('[data-sddxak]')[0]);
  la('tìm ra đơn điểm khác thì mở ngày là thấy đơn, điểm đã nhớ giữ nguyên', [!!a.the('DW-2611-00045'), !!xa(), g.sdd.diem, nho], [true, false, '', []]);
  a.ds = cuDs;
  g.sdd.tu = g.sdd.den = ''; g.sdd.xa = null; g.sdd.tim = '';
  await a.mo(); a.dap['tim_ma_don.tim'] = { ds: [] }; await go('DW-2611-77777');
  la('không có ở đâu thì nói rõ', [/Không có đơn nào mang mã/, /DW-2611-77777/].map(function (x) { return x.test(xa().textContent); }), [true, true]);
  a.dap['tim_ma_don.tim'] = new Error('Mất mạng'); await go('DW-2611-88888');
  la('lỗi thì nói lỗi, có nút tìm lại', [/Mất mạng/.test(xa().textContent), xa().querySelector('[data-sddxak]').textContent], [true, 'Tìm lại']);
  a.dap['tim_ma_don.tim'] = { ds: [] }; await a.bam(xa().querySelector('[data-sddxak]'));
  la('tìm lại chạy thật', /Không có đơn nào/.test(xa().textContent), true);

  /* Máy tính (góp ý Codex, PR 1288): khung bên phải chỉ chọn được dòng có trong danh sách, đơn ngoài khoảng cũng phải mở được. */
  var b = napApp(['Sales User'], 1); await b.mo(); b.den(); b.goi = [];
  b.g.sddMo({ ma: 'BSI-0001', man: 'BSI', mo: 'DBH-1', khoa: 'DBH-1' }); await nghi();
  la('máy tính: đơn sỉ ngoài khoảng mở thẳng cả đơn', [(b.den()[0] || [])[0], b.g.bsiMo], ['scrDonSiWebCt', 'DBH-1']);
  b.g.sddMo(b.ds[3]); await nghi();
  la('máy tính: đơn sỉ trong danh sách vẫn mở ở khung bên phải', [b.den(), b.goi.filter(function (x) { return x[0] === 'banh_si.xem_don'; })], [[], [['banh_si.xem_don', { name: 'DBH-26-12-0999' }]]]);
  la('không có lời gọi nổ muộn', noMuon, []);
  console.log(dat + ' ca đạt, ' + hong + ' ca hỏng.');
  process.exit(hong ? 1 : 0);
})().catch(function (e) { console.log('NO: ' + (e && e.stack || e)); process.exit(1); });
