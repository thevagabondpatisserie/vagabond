/* Ca kiểm HÀNH VI v1097 (anh Việt 27/12/2026): Vận đơn gộp vào màn Đơn hàng.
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
    don('S1', 'gan', null, { khoa: 'si:S1', nguon: 'si', nhan_nguon: 'Sỉ', man: 'BSI', mo: 'SO-S1' })];
}
function kq(ds) {
  return { rows: ds, hom_nay: '2026-11-20', diem_cua_toi: '', cac_diem: [{ ma: 'TCV', ten: '9TCV' }], nguon: [{ k: 'web', ten: 'Web' }, { k: 'si', ten: 'Sỉ' }],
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
    QD_CHAM: Date.now(),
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
  ['01-khung-app.js', '12-van-don.js', '15-khuon-danh-sach.js', '63-don-dat-truoc.js', '64-banh-si.js'].forEach(function (t) { vm.runInContext(doc(t), g, { filename: t }); });
  /* Màn đi tới: chỉ ghi tên và mã, có ca riêng cho từng màn. */
  vm.runInContext('var __den = []; S.user = "toi@vi-du.test";' + ['scrVdView', 'scrVdGoiXe', 'scrDonSiWebCt', 'scrVdCod', 'scrVdTuyen', 'ddeMoQr'].map(function (x) {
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
var CHU = ['A1', 'A2', 'A3', 'B1', 'C1', 'D1', 'D2', 'E1', 'F1', 'S1'];
function chuNut(a) { return CHU.map(function (m) { var n = a.nut(m); return m + ':' + (n ? n.textContent : ''); }); }

/* Sáu ô ai đang giữ đơn, đúng thứ tự màn gửi. */
function thay(o) { return JSON.stringify(Object.assign({ shipper: '', kenh: '', diem_pickup: '', trang_thai: 'Chờ giao', chuyen: '', booking_id: '' }, o)); }
function bang(a) { return a.tl.querySelectorAll('.sh').pop(); }
async function phanCong(a, ma) { a.sheet = []; await a.bam(a.nut(ma)); a.sheet[0].chon({ value: 'giao@vi-du.test', label: 'x' }); await nghi(); }

module.exports = { napApp: napApp, don: don, nghi: nghi };
if (require.main === module) (async function () {
  var a = napApp(['Sales User']);
  await a.mo();
  la('nút trên dòng là đúng một việc kế tiếp', chuNut(a), ['A1:Phân công giao hàng', 'A2:Phân công giao hàng', 'A3:Gọi xe', 'B1:Giao lại', 'C1:Gửi lại mã QR', 'D1:Khách đã lấy', 'D2:Khách đã lấy', 'E1:Link theo dõi', 'F1:', 'S1:Mở đơn']);

  /* Phân công ngay trên dòng. */
  await a.bam(a.nut('A1'));
  la('mở bảng chọn người giao, có người và điểm lấy, chưa có người chở thì không mời gỡ', a.sheet[0].ds.map(function (x) { return x.value; }).slice(0, 3), ['giao@vi-du.test', 'diem:TCV', 'app:Ahamove']);
  a.sheet[0].chon(a.sheet[0].ds[0]); await nghi();
  la('gán đúng vận đơn, đúng người, kèm ai đang giữ đơn theo màn', a.ghi(), [['van_don.gan_shipper', { name: 'VD-A1', shipper: 'giao@vi-du.test', thay: thay({ kenh: 'Shipper nội bộ' }) }]]);
  la('gán xong ở lại màn Đơn hàng Madeleine', a.dinh(), 'scrSoDonDatTruoc');

  /* Đơn chưa vào giao hàng: hệ thống tự đồng bộ ngày đó rồi mới cho chọn người. */
  a.sheet = []; a.sauDongBo = function () { a.ds[1].vdo = { name: 'VD-A2', trang_thai: 'Chờ giao' }; };
  await a.bam(a.nut('A2'));
  la('đồng bộ đúng ngày của đơn', a.ghi(), [['van_don.dong_bo_pancake', { ngay: '2026-11-20' }]]);
  a.sheet[0].chon({ value: 'giao@vi-du.test', label: 'x' }); await nghi();
  la('gán đúng vận đơn vừa tạo', a.ghi(), [['van_don.gan_shipper', { name: 'VD-A2', shipper: 'giao@vi-du.test', thay: thay({}) }]]);
  a.sheet = []; a.sauDongBo = null; a.ds[1].vdo = undefined; await a.mo();
  await a.bam(a.nut('A2'));
  la('đồng bộ xong vẫn chưa có vận đơn: báo, không mở bảng chọn', [a.sheet.length, /chưa vào danh sách giao hàng/.test(a.toast.pop())], [0, true]);

  /* Các việc khác. */
  a.den(); a.ghi();
  await a.bam(a.nut('A3')); la('gọi xe: xem cước trước, chưa đặt', [a.den(), a.ghi()], [[['scrVdGoiXe', 'VD-A3', 'Ahamove']], []]);
  await a.mo(); await a.bam(a.nut('C1')); la('gửi lại mã QR đúng đơn', a.den(), [['ddeMoQr', 'C1']]);
  await a.bam(a.nut('D2')); la('khách lấy mà còn tiền phải thu: mở chi tiết để thu, không đóng đơn', [a.den(), a.ghi()], [[['scrVdView', 'VD-D2']], []]);
  await a.mo(); Object.assign(a.ds.filter(function (r) { return r.ma === 'D1'; })[0], { sdt: '0900 000 123', loi_chuc: 'Mừng bé Mẫu' }); await a.mo();
  await a.bam(a.nut('D1')); var trao = bang(a);
  la('T7 trao bánh: hiện mã, món, lời chúc, bốn số cuối; chưa bấm thì chưa ghi', [/D1/.test(trao.textContent), /Bánh A/.test(trao.textContent), /Mừng bé Mẫu/.test(trao.textContent), trao.querySelector('[data-dcso]').textContent, a.ghi()], [true, true, true, '0123', []]);
  await a.bam(trao.querySelector('[data-dcthoi]')); la('Chưa trao thì không ghi, đóng bảng', [a.ghi(), !!bang(a)], [[], false]);
  await a.bam(a.nut('D1')); await a.bam(bang(a).querySelector('[data-dcok]')); la('đúng khách mới đóng đơn', a.ghi(), [['van_don.giao_xong', { name: 'VD-D1' }]]);
  await a.bam(a.nut('S1')); la('đơn sỉ mở ngay ở màn Đơn hàng Madeleine, đúng phiếu đặt', [a.den(), a.ghi(), a.dinh(), !!bang(a).querySelector('[data-bsithegiao]')], [[], [['banh_si.xem_don', { name: 'SO-S1' }]], 'scrSoDonDatTruoc', true]); bang(a).remove();

  /* v1102 (anh Việt 27/12/2026): đơn sỉ đã chốt ngày thì phân công, gọi xe, in ngay ở đây như đơn lẻ. */
  var si = napApp(['Sales User']), donSi = function (ma, nhom, vdo, them) { return don(ma, nhom, vdo, Object.assign({ khoa: 'si:' + ma, nguon: 'si', nhan_nguon: 'Sỉ', man: 'BSI', diem: '', mo: 'SO-' + ma, dia_chi: vdo && !them ? '1 Đường Giả' : '' }, them || {})); };
  si.ds = [donSi('S1', 'gan', null), donSi('S2', 'gan', null, { phan_cong: 1 }), donSi('S3', 'gan', {}), donSi('S4', 'dang', { trang_thai: 'Đang giao', shipper: 'giao@vi-du.test' }, { nguoi_giao: 'Người Giao', dia_chi: '1 Đường Giả' }),
    donSi('S5', 'xu', { trang_thai: 'Đã giao' }, { cho_hoa_don: 1, nhan_tt: 'Chờ xuất hoá đơn', dia_chi: '1 Đường Giả' })];
  await si.mo();
  var chuSi = function (ma) { return si.the(ma).textContent; };
  la('đơn sỉ: chưa chốt thì mở đơn, đã chốt thì phân công, giao rồi thì nhắc xuất hoá đơn', ['S1', 'S2', 'S3', 'S4', 'S5'].map(function (m) { return si.nut(m).textContent; }), ['Mở đơn', 'Phân công giao hàng', 'Phân công giao hàng', 'Link theo dõi', 'Xuất hoá đơn']);
  la('v1253 đơn sỉ mang chip Đơn sỉ trên thẻ, đơn lẻ không có; thẻ công nợ ghi Công nợ', [si.the('S1').querySelector('[data-sddchipsi]').textContent, !!a.the('A1').querySelector('[data-sddchipsi]'), si.the('S1').querySelectorAll('[data-sddcongno]').length], ['Đơn sỉ', false, 0]);
  si.ds[0].mon = [1, 2, 3, 4, 5, 6].map(function (i) { return { ma: 'M' + i, ten: 'Bánh số ' + i, sl: i }; }); si.ds[0].cong_no = 1; si.ds[0].cho_xep = 1; await si.mo();
  la('v1253 thẻ đơn sỉ liệt kê đủ sáu món, không gộp; nút Chốt ngày giao', [(chuSi('S1').match(/Bánh số \d/g) || []).length, /bánh nữa/.test(chuSi('S1')), !!si.the('S1').querySelector('[data-sddcongno]'), si.nut('S1').textContent], [6, false, true, 'Chốt ngày giao']);
  la('v1255 đơn sỉ chưa có phí giao: thẻ nhắc đỏ, nút Điền phí giao khi chưa tới bước phân công; đơn khác không nhắc', await (async function () {
    si.ds[0].cho_xep = 0; si.ds[0].cho_phi = 1; si.ds[2].cho_phi = 1; await si.mo();
    var ra = ['S1', 'S2', 'S3'].map(function (m) { return [!!si.the(m).querySelector('[data-sddchophi]'), si.nut(m).textContent]; });
    delete si.ds[0].cho_phi; delete si.ds[2].cho_phi; si.ds[0].cho_xep = 1; await si.mo(); return ra;
  })(), [[true, 'Điền phí giao'], [false, 'Phân công giao hàng'], [true, 'Phân công giao hàng']]);
  la('đơn sỉ không bị gắn Chưa rõ điểm', si.ds.filter(function (r) { return /Chưa rõ điểm/.test(chuSi(r.ma)); }).length, 0);
  la('chỉ đơn sắp giao mà thiếu địa chỉ mới nhắc', ['S1', 'S2', 'S3', 'S5'].map(function (m) { return /Quán chưa có địa chỉ giao/.test(chuSi(m)); }), [false, true, false, false]);
  await si.bam(si.nut('S3')); si.sheet[0].chon({ value: 'giao@vi-du.test', label: 'x' }); await nghi();
  la('phân công đúng vận đơn của đơn sỉ', si.ghi(), [['van_don.gan_shipper', { name: 'VD-S3', shipper: 'giao@vi-du.test', thay: thay({ kenh: 'Shipper nội bộ' }) }]]);
  si.sheet = []; var apiSi = si.g.api; si.g.api = function (m, ts) { if (/si_van_don\.lap/.test(m)) si.ds[1].vdo = { name: 'VD-S2', trang_thai: 'Chờ giao' }; return apiSi(m, ts); };
  await si.bam(si.nut('S2')); la('chưa có vận đơn thì lập cho đúng phiếu đặt, không đồng bộ Pancake', si.ghi(), [['si_van_don.lap', { name: 'SO-S2' }]]);
  si.sheet[0].chon({ value: 'giao@vi-du.test', label: 'x' }); await nghi();
  la('lập xong phân công được luôn', si.ghi().map(function (x) { return [x[0], x[1].name]; }), [['van_don.gan_shipper', 'VD-S2']]);
  si.den(); await si.bam(si.nut('S5')); la('Xuất hoá đơn mở đúng đơn sỉ, có nút giao ở đáy', [si.den(), si.ghi(), /Giao hàng và xuất hoá đơn/.test(bang(si).textContent)], [[], [['banh_si.xem_don', { name: 'SO-S5' }]], true]); bang(si).remove();
  await si.mo(); await si.bam(si.the('S3')); la('xem đơn sỉ có khối giao hàng và địa chỉ', [/GIAO HÀNG/.test(bang(si).textContent), /1 Đường Giả/.test(bang(si).textContent), /Chưa rõ điểm/.test(bang(si).textContent)], [true, true, false]); bang(si).remove();

  /* Ô số lọc theo nhóm, không đọc lại máy chủ. */
  await a.mo(); a.goi = [];
  await a.bam(a.tl.querySelector('[data-sddso="lay"]'));
  la('ô Khách tự lấy: hai đơn, vẽ lại không chờ mạng', [a.tl.querySelectorAll('[data-sddthe]').length, a.goi.length], [2, 0]);
  await a.bam(a.tl.querySelector('[data-sddso="lay"]'));
  la('bấm lại là bỏ lọc', a.tl.querySelectorAll('[data-sddthe]').length, 11);

  /* Gộp chuyến. */
  a.sheet = []; await a.bam(a.tl.getElementById('sddNhieu'));
  la('Giao nhiều đơn đủ việc', a.sheet[0].ds.map(function (x) { return x.value; }), ['gop', 'tuyen', 'in', 'mon', 'cod', 'dong_bo', 'tay']);
  a.sheet[0].chon({ value: 'gop' }); await nghi();
  la('gộp chuyến: chỉ đơn cần phân công, không có nút trên dòng', [a.tl.querySelectorAll('[data-sddthe]').length, a.tl.querySelectorAll('[data-sddviec]').length], [4, 0]);
  await a.bam(a.the('A1')); await a.bam(a.the('A3')); await a.bam(a.the('A2'));
  la('đơn chưa có vận đơn không chọn được', a.tl.getElementById('sddChot').textContent, '🧺 Gộp 2 đơn');
  await a.bam(a.the('A3')); await a.bam(a.the('A3'));
  a.sheet = []; await a.bam(a.tl.getElementById('sddChot')); a.sheet[0].chon({ value: 'giao@vi-du.test' }); await nghi();
  la('gộp đúng các đơn đã chọn', a.ghi().pop(), ['van_don.gop_chuyen', { names: '["VD-A1","VD-A3"]', shipper: 'giao@vi-du.test', chuyen: '', thay: JSON.stringify({ 'VD-A1': JSON.parse(thay({ kenh: 'Shipper nội bộ' })), 'VD-A3': JSON.parse(thay({ kenh: 'Ahamove' })) }) }]);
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
  so.ds.push(don('T1', 'gan', {}, { ngay: '2026-11-19', tre: 1, quen: 'hom_qua' }), don('T3', 'gan', {}, { quen: 'gio', con_phut: -5 }), don('T2', 'xu', {}, { ngay: '2026-11-18', tre: 1, gio: '15h - 17h' }));
  await so.mo();
  function soTren(chon) { return Number((so.tl.querySelector(chon).textContent.match(/\d+/) || [])[0]); }
  async function banhMo() {
    await so.bam(so.tl.querySelector('[data-sddmon]'));
    var ov = so.tl.querySelectorAll('.sh').pop(), n = ov.querySelectorAll('b').reduce(function (t, b) { return t + parseInt(b.textContent, 10); }, 0);
    ov.remove(); return n;
  }
  for (var kt1 of ['', 'xong', 'huy', 'gan', 'lay']) {
    so.g.sdd.tt = kt1; so.g.sddVeLai(); await nghi();
    la('Cần chuẩn bị khớp bảng món, trạng thái ' + (kt1 || 'tất cả'), [soTren('[data-sddmon]') > 0, await banhMo()], [true, soTren('[data-sddmon]')]);
  }
  Object.assign(so.g.sdd, { tt: 'xong', nguoi: 'giao@vi-du.test', gio: '9h - 11h', dau: 'thu', tim: 'zzz' }); so.g.sddVeLai(); await nghi();
  la('đang lọc người giao, khung giờ, dấu hiệu thì câu phạm vi nói rõ', /Người Giao, 9h - 11h, Có thu tiền/.test(so.tl.querySelector('[data-sddphamvi]').textContent), true);
  var treGhi = soTren('[data-sddquen]'); await so.bam(so.tl.querySelector('[data-sddquen]'));
  la('bấm dòng có thể quên giao ra đủ số đơn đã báo, dù đang lọc; đơn cũ đã biết kết cục (T2) không tính', [treGhi, so.tl.querySelectorAll('[data-sddthe]').length], [2, 2]);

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
  await mt.bam(mt.the('A1')); la('bảng xem đơn mở đầu bằng ô mã đơn', (mt.g.sdd.ov.querySelector('[data-sddma]') || {}).textContent, 'A1');
  la('bấm một đơn thì khung phải là đơn đó', [!!mt.tl.querySelector('[data-sddcho]'), /Khách A1/.test(mt.tl.getElementById('sddCt').textContent)], [false, true]);

  /* Bảng xem đơn: khối giao hàng. */
  function khoi(ma) { return (a.g.sddKhoiGiao(a.ds.filter(function (r) { return r.ma === ma; })[0]).match(/data-sddviec="(\w+)"/g) || []).map(function (x) { return x.slice(14, -1); }); }
  la('đơn cần phân công: đủ việc giao hàng', khoi('A1'), ['gan', 'xe', 'duong', 'in', 'hop', 'ct']);
  la('đơn đã giao: chỉ xem, in', khoi('F1'), ['duong', 'in', 'ct']);
  la('đơn sỉ không có khối giao hàng', khoi('S1'), []);

  /* Người không phải Sales không thấy việc của Sales. */
  var kt = napApp(['Accounts User']); await kt.mo();
  la('kế toán: không có Phân công, Gọi xe, Giao lại', chuNut(kt), ['A1:', 'A2:', 'A3:', 'B1:', 'C1:Gửi lại mã QR', 'D1:Khách đã lấy', 'D2:Khách đã lấy', 'E1:Link theo dõi', 'F1:', 'S1:Mở đơn']);
  la('kế toán: khối giao hàng không có đổi người, gọi xe', /data-sddviec="(gan|xe)"/.test(kt.g.sddKhoiGiao(kt.ds[0])), false);
  await kt.bam(kt.tl.getElementById('sddNhieu'));
  la('kế toán: không gộp chuyến, xếp tuyến, tạo vận đơn tay (việc của Sales)', kt.sheet[0].ds.map(function (x) { return x.value; }), ['in', 'mon', 'cod', 'dong_bo']);

  /* Màn Vận đơn cũ. */
  var s = napApp(['Sales User']); await s.mo('scrVanDon');
  la('Sales mở Vận đơn cũ thì vào màn Đơn hàng Madeleine', [s.dinh(), !!s.tl.querySelector('[data-sddso]')], ['scrSoDonDatTruoc', true]);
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

  /* ---- Tám việc chống nhầm đơn, anh Việt chọn 27/12/2026 12:09 ---- */
  var c = napApp(['Sales User']), dem = 0, moiGiu = JSON.parse(thay({ shipper: 'khac@vi-du.test', trang_thai: 'Đang giao' }));
  Object.assign(c.ds[0], { con_phut: 40 }); Object.assign(c.ds[2], { con_phut: -65, cung_so: 2, sdt4: '0123' }); Object.assign(c.ds[1], { trung_ten: 1, sdt4: '' });
  c.ds[8].vdo.hop = 1; c.ds[8].vdo.doi = { viec: 'phân công', dau: 'abc', ds: [{ k: 'gio', nhan: 'Giờ giao', cu: '9h - 11h', moi: '13h - 15h' }, { k: 'dia_chi', nhan: 'Địa chỉ', cu: '1 Đường Giả', moi: '2 Đường <b>Giả</b>' }] };
  await c.mo();
  function chuThe(m) { return c.the(m).textContent; }
  la('T6 đếm phút, đã quá giờ', [/Còn 40 phút, chưa có người giao/.test(chuThe('A1')), /Quá giờ 1 giờ 5 phút, chưa có người giao/.test(chuThe('A3'))], [true, true]);
  la('T3 hai dấu khác nhau: cùng số, trùng tên', [/2 đơn cùng số \.\.\.0123/.test(chuThe('A3')), /Trùng tên khách, đơn này chưa có số/.test(chuThe('A2'))], [true, true]);
  la('T4 T8 dấu trên dòng', [/Đổi sau khi phân công: giờ giao, địa chỉ/.test(chuThe('E1')), /Đã kiểm hộp/.test(chuThe('E1'))], [true, true]);
  for (var kd of [['gap', ['A1', 'A3']], ['doi', ['E1']], ['trung', ['A2', 'A3']]]) {
    c.g.sdd.dau = kd[0]; c.g.sddVeLai(); await nghi();
    la('lọc dấu hiệu ' + kd[0], c.tl.querySelectorAll('[data-sddthe]').map(function (x) { return x.getAttribute('data-sddthe').split(':')[1]; }).sort(), kd[1]);
  }
  c.g.sdd.dau = ''; c.g.sddVeLai(); await nghi();

  /* T1 phân công đè. */
  var goc = c.g.api;
  c.g.api = function (m, ts) {
    if (/gan_shipper|gop_chuyen/.test(m) && dem-- > 0) { goc(m, ts); return Promise.resolve({ xung_dot: [{ ten: 'Khách A1 · A1', nay: 'Đang giao cho Người Khác' }], thay: /gop/.test(m) ? { 'VD-A1': moiGiu } : moiGiu }); }
    return goc(m, ts);
  };
  dem = 1; c.dongY = false; c.ghi(); await phanCong(c, 'A1');
  la('T1 người khác vừa phân công: hỏi lại, chọn giữ nguyên thì không gửi thêm', [c.xac.pop(), c.ghi().length, c.toast.pop()], ['Đơn vừa có người khác đổi', 1, 'Giữ nguyên người giao.']);
  dem = 1; c.dongY = true; await phanCong(c, 'A1');
  la('T1 vẫn đổi: lần hai gửi đúng người đang giữ vừa đọc', c.ghi().map(function (x) { return JSON.parse(x[1].thay).shipper; }), ['', 'khac@vi-du.test']);
  dem = 2; await phanCong(c, 'A1'); la('T1 đang hỏi lại có người đổi tiếp thì hỏi nữa', c.ghi().length, 3);
  dem = 1; c.dongY = false; c.xac = []; await c.g.vdGopChuyen(['VD-A1'], '2026-11-20', function () { dem = -9; }, { 'VD-A1': JSON.parse(thay({})) }); c.sheet.pop().chon({ value: 'giao@vi-du.test' }); await nghi();
  la('T1 gộp chuyến cũng hỏi, giữ nguyên thì chưa gộp', [c.xac.length, c.ghi().filter(function (x) { return /gop/.test(x[0]); }).length, dem], [1, 1, -9]);

  /* T5 chưa trả tiền: nhắc, không chặn. */
  var ct = c.ds[5]; dem = 0; c.xac = []; c.dongY = false; c.ghi();
  await c.g.sddLam(ct, 'gan'); await nghi(); c.sheet.pop().chon({ value: 'giao@vi-du.test' }); await nghi();
  la('T5 chưa trả tiền, không thu hộ: nhắc; không đồng ý thì không gán', [c.xac, c.ghi()], [['Đơn chưa trả tiền'], []]);
  c.dongY = true; await c.g.sddLam(ct, 'gan'); await nghi(); c.sheet.pop().chon({ value: 'giao@vi-du.test' }); await nghi();
  la('T5 Vẫn giao thì gán', c.ghi().length, 1);
  c.xac = []; await c.g.sddLam(ct, 'gan'); await nghi(); c.sheet.pop().chon({ value: 'diem:TCV' }); await nghi();
  la('T5 khách ra điểm lấy thì không nhắc', c.xac, []);
  c.dongY = false; c.den(); await c.g.sddLam(ct, 'xe'); await nghi(); la('T5 gọi xe cũng nhắc', [c.xac.length, c.den()], [1, []]);
  la('T5 có thu hộ thì không nhắc', c.g.sddChuaTra(Object.assign({}, ct, { thu: 5000 })), '');

  /* T4 Đã báo. */
  var e1 = c.ds[8], khoi = c.g.sddKhoiGiao(e1);
  la('T4 trong đơn ghi cũ và mới, chữ lạ không thành thẻ', [/9h - 11h/.test(khoi), /13h - 15h/.test(khoi), khoi.indexOf('2 Đường <b>') < 0, /data-dabao="abc"/.test(khoi)], [true, true, true, true]);
  await c.g.vdDaBao('VD-E1', 'abc', function () {}); la('T4 Đã báo gửi đúng dấu đang thấy', c.ghi().pop(), ['van_don.da_bao_doi', { name: 'VD-E1', dau: 'abc' }]);
  c.dap['van_don.da_bao_doi'] = { doi_tiep: 1 }; await c.g.vdDaBao('VD-E1', 'abc', function () {}); la('T4 đơn đổi tiếp thì nói rõ', /vừa đổi thêm lần nữa/.test(c.toast.pop()), true);
  la('T4 kế toán không có nút Đã báo', /data-dabao/.test(napApp(['Accounts User']).g.sddKhoiGiao(e1)), false);

  /* T8 kiểm hộp. */
  c.g.vdChupAnh = function (cb) { cb('anh'); }; c.g.vdUpload = function (b, dt, ten, o) { return Promise.resolve('/private/files/' + ten + '-' + o); };
  c.dap['van_don.dau_chong_nham'] = { mon: [{ ten: 'Bánh A', sl: 1 }], loi_chuc: '', dau_hop: 'd1' };
  c.ghi(); await c.mo(); c.g.sddLam(c.ds[0], 'hop'); await nghi(); var hop = bang(c);
  await c.bam(hop.querySelector('[data-hopanh]')); la('T8 chưa tích đủ thì chưa chụp', [c.ghi(), /Còn 2 dòng/.test(hop.querySelector('[data-hopanh]').textContent)], [[], true]);
  for (var o8 of hop.querySelectorAll('[data-dctich]')) await c.bam(o8);
  await c.bam(hop.querySelector('[data-hopanh]')); la('T8 đủ thì chụp, lưu đúng đơn, kèm dấu của bản đang hiện', c.ghi(), [['van_don.kiem_hop', { name: 'VD-A1', file_url: '/private/files/VD-A1-anh_kiem_hop', dau: 'd1' }]]);
  /* Codex c9d70f9: món đổi sau khi màn hiện, hoặc trong lúc đang kiểm. */
  c.dap['van_don.dau_chong_nham'] = { mon: [{ ten: 'Bánh Vừa Đổi', sl: 3 }], loi_chuc: '', dau_hop: 'd2' }; c.dap['van_don.kiem_hop'] = { doi_tiep: 1 };
  c.g.sddLam(c.ds[0], 'hop'); await nghi(); hop = bang(c);
  la('T8 mở bảng là đọc nội dung mới nhất', [/Bánh Vừa Đổi/.test(hop.textContent), /Bánh A/.test(hop.textContent)], [true, false]);
  for (o8 of hop.querySelectorAll('[data-dctich]')) await c.bam(o8);
  c.dap['van_don.dau_chong_nham'] = { mon: [{ ten: 'Bánh Đổi Lần Hai', sl: 1 }], loi_chuc: '', dau_hop: 'd3' };
  await c.bam(hop.querySelector('[data-hopanh]')); hop = bang(c);
  la('T8 đơn đổi lúc đang kiểm: chưa ghi là đã kiểm, mở lại bảng với món mới, phải tích lại', [/vừa đổi/.test(c.toast.pop()), /Bánh Đổi Lần Hai/.test(hop.textContent), /Còn 2 dòng/.test(hop.querySelector('[data-hopanh]').textContent)], [true, true, true]);
  hop.remove(); c.ghi(); await c.mo();
  c.g.sddLam(c.ds.filter(function (r) { return r.ma === 'D1'; })[0], 'lay'); await nghi(); la('T7 trao bánh cũng theo món mới nhất', /Bánh Đổi Lần Hai/.test(bang(c).textContent), true); bang(c).remove();

  /* T2 tự làm mới. */
  await c.mo();
  async function nhip() { c.goi = []; c.g.sdd.luc = c.g.sdd.nenLuc = 0; await c.g.sddTaiNen(); await nghi(); return c.goi.filter(function (x) { return x[0] === 'so_don.danh_sach'; }).length; }
  c.ds[0].khach = 'Khách Vừa Đổi'; la('T2 đọc lại ở phía sau, thấy số mới', [await nhip(), /Khách Vừa Đổi/.test(chuThe('A1'))], [1, true]);
  c.goi = []; await c.g.sddTaiNen(); la('T2 chưa đủ một phút thì chưa đọc lại', c.goi, []);
  /* v1340: màn mở để đó, không ai chạm quá 5 phút thì ba phút mới đọc một lần; chạm lại là về nhịp một phút. */
  async function cu(giay) { c.goi = []; c.g.sdd.luc = c.g.sdd.nenLuc = Date.now() - giay * 1000; await c.g.sddTaiNen(); await nghi(); return c.goi.filter(function (x) { return x[0] === 'so_don.danh_sach'; }).length; }
  var chamCu = c.g.QD_CHAM; c.g.QD_CHAM = Date.now() - 290000; la('T2 vừa chạm dưới 5 phút: một phút đọc lại', await cu(61), 1);
  c.g.QD_CHAM = Date.now() - 310000; la('T2 không ai chạm: một phút thì chưa đọc, quá ba phút thì đọc', [await cu(61), await cu(170), await cu(181)], [0, 0, 1]);
  c.g.QD_CHAM = Date.now(); la('T2 chạm lại là đọc ngay lượt kế', await cu(61), 1); c.g.QD_CHAM = chamCu;
  c.g.sdd.chon = { de: 'in', ngay: '', ds: {} }; la('T2 đang chọn nhiều đơn thì để yên', await nhip(), 0); c.g.sdd.chon = null;
  var mb = c.g.sddSheet('x'); la('T2 đang mở bảng thì để yên', await nhip(), 0); mb.remove();
  var oGo = c.tl.createElement('input'); c.tl.body.appendChild(oGo); oGo.focus(); la('T2 đang gõ thì để yên', await nhip(), 0); oGo.blur(); oGo.remove();
  c.tl.hidden = true; la('T2 app đang ẩn thì không đọc', await nhip(), 0); c.tl.hidden = false;
  var giuApi = c.g.api, thaApi; c.g.api = function (m, ts) { return new Promise(function (ok) { thaApi = function () { ok(giuApi(m, ts)); }; }); };
  c.ds[0].khach = 'Khách Muộn'; c.g.sdd.luc = c.g.sdd.nenLuc = 0; var p2 = c.g.sddTaiNen(); c.g.sdd.chon = { de: 'in', ngay: '', ds: {} }; thaApi(); await p2; await nghi();
  la('T2 trả lời về lúc đã bắt đầu chọn đơn thì bỏ', c.g.sdd.kq.rows[0].khach, 'Khách Vừa Đổi'); c.g.sdd.chon = null; c.g.api = giuApi;

  /* v1200 In danh sách món: chọn sẵn cả danh sách đang xem, kể cả đơn đã giao và đơn chưa có vận đơn. */
  var i9 = napApp(['Sales User']);
  i9.ds[9].mon = [{ ma: 'M', ten: 'Bánh A', sl: 2 }, { ma: 'S16', ten: 'Bánh Ổ B, size 16cm', sl: 1 }, { ma: 'PK', ten: 'Nến <số>', sl: 3, kem: 1 }];
  i9.ds.forEach(function (r) { if (r.ma === 'G1') r.mon = [{ ma: 'HUY', ten: 'Bánh Đơn Huỷ', sl: 9 }]; });
  await i9.mo(); i9.sheet = [];
  i9.g.sddNhieuDon(i9.g.sdd.kq); i9.sheet[0].chon({ value: 'mon' }); await nghi();
  var to9 = '', chan9 = true;
  i9.g.open = function () { return chan9 ? null : { document: { open: function () {}, write: function (x) { to9 += x; }, close: function () {} } }; };
  var ma9 = function () { return Object.keys(i9.g.sdd.chon.ds).map(function (k) { return k.split(':')[1]; }).sort().join(','); };
  la('v1200 chọn sẵn mọi đơn trừ đơn huỷ', ma9(), 'A1,A2,A3,B1,C1,D1,D2,E1,F1,S1');
  var nut9 = function () { return i9.tl.getElementById('sddChot').textContent; }, o9 = i9.tl.getElementById('sddDsTim');
  o9.value = 'A1'; o9.dispatchEvent(dg.suKien('input', {}, o9)); await nghi();
  la('v1206 gõ ô tìm: chỉ chọn đơn đang thấy, nút đếm theo', [ma9(), /1 đơn/.test(nut9())], ['A1', true]);
  o9.value = ''; o9.dispatchEvent(dg.suKien('input', {}, o9)); await nghi();
  la('v1206 xoá ô tìm: chọn lại đủ', ma9(), 'A1,A2,A3,B1,C1,D1,D2,E1,F1,S1');
  await i9.g.sddXongChon();
  la('v1200 trình duyệt chặn cửa sổ in: báo, phần đã chọn còn nguyên', [/chặn cửa sổ in/.test(i9.toast.pop()), !!i9.g.sdd.chon], [true, true]);
  await i9.bam(i9.the('A1')); chan9 = false;
  la('v1200 bấm vào đơn là bỏ ra, máy không tự chọn lại', ma9(), 'A2,A3,B1,C1,D1,D2,E1,F1,S1');
  await i9.g.sddXongChon();
  var hang9 = (to9.match(/<tr><td.*?<\/tr>/g) || []).map(function (x) { return x.replace(/<\/td><td[^>]*>/g, '|').replace(/<[^>]*>/g, ''); });
  la('v1200 tờ in: mã, tên, cỡ, số theo đơn, hai cột trống; đồ kèm sau bánh', hang9, ['M|Bánh A||10||', 'S16|Bánh Ổ B|16cm|1||', 'PK|Nến &lt;số&gt;||3||']);
  la('v1200 đầu tờ: ngày, điểm bán, số đơn; không có món của đơn huỷ', [/Ngày nhận: <b>20\/11\/2026<\/b>/.test(to9), /9TCV/.test(to9), /Số đơn: <b>9<\/b>/.test(to9), /Đơn Huỷ/.test(to9), /CHƯA ĐỦ/.test(to9)], [true, true, true, false, false]);
  la('v1200 thiếu một nguồn đơn thì ghi ngay đầu tờ', /CHƯA ĐỦ: hệ thống chưa đọc được đơn Sỉ/.test(i9.g.sddToMon(i9.ds, { nguon: i9.g.sdd.kq.nguon, an: [{ nguon: 'si' }] }, '')), true);
  la('v1200 in xong thoát chế độ chọn, không ghi gì', [i9.g.sdd.chon, i9.ghi()], [null, []]);

  /* v1254: đơn event gom vào màn Đơn hàng. */
  var evm = napApp(['Sales User']), moEv = [], donEv = function (ma, nhom, vdo, them) { return don(ma, nhom, vdo, Object.assign({ khoa: 'event:' + ma, nguon: 'event', nhan_nguon: 'Event', man: 'EVT', diem: '', mo: 'HD-' + ma, dia_chi: '1 Đường Giả',
    phan_cong: 1, ten_event: 'Sự kiện <mẫu>', loai_event: 'Tea break', tien: 12000000, da_thu: 6000000, con: 6000000, tra_sau: 0, thu: 0, nhan_thu: '' }, them || {})); };
  evm.ds = [donEv('E1', 'tra', null, { o: ['tra', 'gan'], mon: [1, 2, 3, 4, 5].map(function (i) { return { ma: '', ten: 'Bánh số ' + i, sl: i }; }) }), donEv('E2', 'gan', null, { tra_sau: 1, dia_chi: '' }),
    donEv('E3', 'xong', null, { phan_cong: 0, nhan_tt: 'Đã qua ngày giao', con: 0 }), donEv('E4', 'gan', {}, { tien: 0, con: 0 })];
  await evm.mo(); evm.g.scrEvXem = function (t) { moEv.push(t); };
  var chuEv = function (ma) { return evm.the(ma).textContent; };
  la('v1254 thẻ event: chip Event, loại, tên sự kiện được thoát, đủ năm món, không gắn Chưa rõ điểm', [evm.the('E1').querySelector('[data-sddchipev]').textContent, /Tea break/.test(chuEv('E1')), /Sự kiện/.test(chuEv('E1')), evm.the('E1').innerHTML.indexOf('<mẫu>'), (chuEv('E1').match(/Bánh số \d/g) || []).length, /Chưa rõ điểm/.test(chuEv('E1'))], ['Event', true, true, -1, 5, false]);
  var leMon = [{ ma: 'M1', ten: 'Bánh Lẻ', sl: 1.5, dvt: 'kg' }, { ma: 'M2', ten: 'Nửa ổ', sl: 0.5 }], oLe = evm.tl.createElement('div');
  oLe.innerHTML = evm.g.sddMonThe(Object.assign({}, evm.ds[0], { mon: leMon }));
  la('v1254 thẻ hiện đủ số lẻ, đúng đơn vị', [/1,5 kg/.test(oLe.textContent), /0,5 cái/.test(oLe.textContent)], [true, true]);
  oLe.innerHTML = evm.g.sddToMon([Object.assign({}, evm.ds[0], { mon: leMon }), Object.assign({}, evm.ds[0], { mon: leMon.concat([{ ma: 'M1', ten: 'Bánh Lẻ', sl: 2 }]) })], { nguon: [], an: [], cac_diem: [] }, '');
  la('v1254 tờ in: kg không cộng chung với cái', [/>3 kg</.test(oLe.innerHTML), /3 món, 3 cái/.test(oLe.textContent)], [true, true]);
  la('v1254 tiền trên thẻ', ['E1', 'E2', 'E3', 'E4'].map(function (m) { return evm.the(m).querySelector('[data-sddtienev]').textContent; }), ['💰 Còn thu 6.000.000đ', '💰 Trả sau 6.000.000đ', '💰 Đủ tiền', '💰 Chưa ghi giá gói']);
  la('v1254 nút: chưa trả đủ vẫn phân công được, đơn cũ đã qua không đòi gì; thiếu nơi giao thì nhắc', [evm.nut('E1').textContent, evm.nut('E2').textContent, evm.nut('E3'), /Đã qua ngày giao/.test(chuEv('E3')), /Đơn chưa có nơi giao/.test(chuEv('E2')), /chưa có nơi giao/.test(chuEv('E1'))], ['Phân công giao hàng', 'Phân công giao hàng', null, true, true, false]);
  var apiEv = evm.g.api; evm.g.api = function (m, ts) { if (/event_van_don\.lap/.test(m)) evm.ds[1].vdo = { name: 'VD-E2', trang_thai: 'Chờ giao' }; return apiEv(m, ts); };
  evm.ghi(); await evm.bam(evm.nut('E2'));
  la('v1254 phân công lập vận đơn cho đúng đơn event, không đồng bộ Pancake', evm.ghi().slice(0, 1), [['event_van_don.lap', { name: 'HD-E2' }]]);
  /* Chuyến xe cũ (góp ý Codex, PR 1290): hỏi trước, không đồng ý thì không mở bảng phân công. */
  var hoiXe = []; evm.ds[1].vdo = undefined; await evm.mo(); evm.g.confirmSheet = function (a, b) { hoiXe.push(b); return Promise.resolve(hoiXe.length > 1); };
  var apiXe = evm.g.api; evm.g.api = function (m, ts) { return apiXe(m, ts).then(function (x) { return /event_van_don\.lap/.test(m) ? { name: 'VD-E2', nhac: 'Còn chuyến CX-1' } : x; }); };
  evm.sheet = []; await evm.bam(evm.nut('E2')); var lan1 = evm.sheet.length;
  evm.ds[1].vdo = undefined; await evm.mo(); evm.sheet = []; await evm.bam(evm.nut('E2'));
  la('v1254 còn chuyến xe cũ thì hỏi, chưa rõ thì dừng, đã rõ thì phân công tiếp', [hoiXe, lan1, evm.sheet.length], [['Còn chuyến CX-1', 'Còn chuyến CX-1'], 0, 1]);
  /* Đồng bộ vận đơn từng hỏng (góp ý Codex, PR 1290): bấm Phân công phải làm lại, hỏng nữa thì không mở bảng phân công. */
  evm.g.confirmSheet = function () { return Promise.resolve(true); };
  evm.ds[1].vdo = { name: 'VD-E2', trang_thai: 'Chờ giao' }; evm.ds[1].vd_lech = 1; await evm.mo();
  var apiLech = evm.g.api, hongLap = 1; evm.g.api = function (m, ts) { return /event_van_don\.lap/.test(m) && hongLap ? (evm.g.api.n = 1, Promise.reject(new Error('hỏng'))) : apiLech(m, ts); };
  evm.sheet = []; await evm.bam(evm.nut('E2')); var lechHong = [evm.g.api.n, evm.sheet.length];
  hongLap = 0; evm.ds[1].vd_lech = 0; evm.ghi(); evm.sheet = []; await evm.bam(evm.nut('E2'));
  la('v1254 vận đơn chưa đổi theo đơn: đồng bộ lại rồi mới phân công, còn hỏng thì dừng', [lechHong, evm.ghi().slice(0, 1).map(function (x) { return x[0]; }), evm.sheet.length], [[1, 0], ['event_van_don.lap'], 1]);
  /* Chọn tất cả cũng phải bỏ vận đơn lệch (góp ý Codex, PR 1298); lệch sau lúc chọn thì nút cuối vẫn chặn. */
  evm.ds[1].vdo = { name: 'VD-E2', trang_thai: 'Chờ giao' }; evm.ds[1].vd_lech = 1; await evm.mo();
  var inEv = [], inCu = evm.g.vdInPhieu, gopCu = evm.g.vdGopChuyen, chonHet = function (de) { evm.g.sdd.chon = { de: de, ngay: '', ds: {} }; evm.g.sddBamTatCa(evm.g.sdd.kq.rows, true); return Object.keys(evm.g.sdd.chon.ds).sort(); };
  evm.g.vdInPhieu = evm.g.vdGopChuyen = function (t) { inEv.push(t); return Promise.resolve(); };
  la('v1260 Chọn tất cả để in, để gộp chuyến: bỏ vận đơn lệch, đơn thường vẫn chọn', [chonHet('in'), chonHet('gop')], [['VD-E4'], ['VD-E4']]);
  var chan = []; for (var de of ['in', 'gop']) { evm.g.sdd.chon = { de: de, ngay: '', ds: { 'VD-E2': 1, 'VD-E4': 1 } }; await evm.g.sddXongChon(); chan.push(inEv.length, /chưa đổi theo/.test(evm.toast.pop()), !!evm.g.sdd.chon); }
  la('v1260 vận đơn lệch đã lỡ nằm trong phần chọn: không in, không gộp, phần chọn còn nguyên', chan, [0, true, true, 0, true, true]);
  evm.g.vdInPhieu = inCu; evm.g.vdGopChuyen = gopCu; evm.g.sdd.chon = null; evm.ds[1].vd_lech = 0; await evm.mo();
  await evm.g.sddXem(evm.ds[0], evm.g.sdd.kq); await nghi();
  var shEv = evm.tl.querySelectorAll('.sh').pop();
  la('v1254 trong đơn: giá gói, đã trả, còn phải thu', ['Giá gói12.000.000 đ', 'Khách đã trả6.000.000 đ', 'Còn phải thu6.000.000 đ'].map(function (x) { return shEv.textContent.indexOf(x) >= 0; }), [true, true, true]);
  await evm.bam(evm.tl.getElementById('sddMoGoc')); la('v1254 Mở đơn event mở đúng đơn', moEv, ['HD-E1']);
  evm.g.sddMo({ man: 'EVT', mo: 'HD-9' }); await nghi(); la('v1254 tìm mã đơn event ngoài khoảng ngày cũng mở được', moEv, ['HD-E1', 'HD-9']);

  la('không có lời gọi nổ muộn', noMuon, []);
  console.log(dat + ' ca đạt, ' + hong + ' ca hỏng.');
  process.exit(hong ? 1 : 0);
})().catch(function (e) { console.log('NO: ' + (e && e.stack || e)); process.exit(1); });
