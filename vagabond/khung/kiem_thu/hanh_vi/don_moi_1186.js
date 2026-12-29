/* Ca kiểm HÀNH VI v1186 (anh Việt giao 29/12/2026): đơn mới không bị sót ở màn Đơn hàng.
 * Sắp xếp Khách mới đặt, giờ đặt và nhãn Chưa xem trên từng đơn, dán nhiều mã một lần, đồ kèm đếm riêng khỏi bánh.
 * Nạp thật 01, 12, 15, 63 vào node với DOM giả, chỉ giả biên API. Dữ liệu giả.
 * Chạy:  node vagabond/khung/kiem_thu/hanh_vi/don_moi_1186.js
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
/* Bánh có hai loại: bánh thật và đồ kèm (dĩa). */
function rows() {
  var m = [{ ma: 'M', ten: 'Bánh A', sl: 2, anh: '/files/a.jpg' }, { ma: 'D', ten: 'Dĩa giấy', sl: 10, kem: 1 }];
  return [
    don('VGB2611E0001', 'gan', {}, { ngay: '2026-11-20', dat: '2026-11-19 21:10', xem: ['so:VGB2611E0001', 'vd:VD-1'], moi: 1, mon: m }),
    don('VGB2611E0002', 'gan', {}, { ngay: '2026-11-25', dat: '2026-11-20 10:25', xem: ['so:VGB2611E0002'], moi: 1, mon: m }),
    don('VGB2611E0003', 'gan', {}, { ngay: '2026-11-21', dat: '2026-11-20 08:05', xem: ['so:VGB2611E0003'], mo_dau: { ten: 'Sales Giả', luc: '2026-11-20 08:30' } }),
    don('101495', 'gan', {}, { ngay: '2026-11-20', dat: '2026-11-18 15:00', dat_vao: 1, xem: ['vd:VD-4'] })];
}
function kq(ds) {
  return { rows: ds, hom_nay: '2026-11-20', diem_cua_toi: '', cac_diem: [{ ma: 'TCV', ten: '9TCV' }, { ma: 'SALES', ten: '307/1' }], nguon: [{ k: 'web', ten: 'Web' }, { k: 'si', ten: 'Sỉ' }],
    nhom: Object.keys(TEN_NHOM).map(function (k) { return { k: k, ten: TEN_NHOM[k] }; }), an: [], diem_giao_web: '', sua_cai_dat: 0, len_don: 1 };
}

function napApp(vai, rong, kho) {
  kho = kho || {};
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
    localStorage: { getItem: function (k) { return kho[k] === undefined ? null : kho[k]; }, setItem: function (k, v) { kho[k] = String(v); }, removeItem: function (k) { delete kho[k]; } },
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
  var homeCu = g.scrHome; require('./quyen_o_that.cjs')(g); g.scrHome = homeCu;
  ['01-khung-app.js', '12-van-don.js', '15-khuon-danh-sach.js', '63-don-dat-truoc.js'].forEach(function (t) { vm.runInContext(doc(t), g, { filename: t }); });
  /* Màn đi tới: chỉ ghi tên và mã, có ca riêng cho từng màn. */
  vm.runInContext('var __den = []; S.user = "toi@vi-du.test";' + ['scrVdView', 'scrVdGoiXe', 'scrDonSiWebCt', 'scrVdCod', 'scrVdTuyen', 'ddeMoQr', 'scrTaoDonNgoai', 'hoanMoFormDu'].map(function (x) {
    return x + ' = function (a, b) { __den.push([' + JSON.stringify(x) + '].concat([a, b].filter(function (y) { return y !== undefined; }))); };'; }).join('') + ' var bsiMo = "";', g);
  g.hasRole = function (v) { return vai.indexOf(v) >= 0; };
  a.g = g; a.tl = tl; a.kho = kho;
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
  var a = napApp(['Sales User']), g = a.g;
  a.dap['so_don.da_mo'] = { ghi: 1 };
  await a.mo();
  var ma = function (x) { x = x || a; return x.tl.getElementById('sddDs').querySelectorAll('[data-sddthe]').map(function (o) { return o.getAttribute('data-sddthe').split(':')[1]; }); };
  var moi = function (x) { x = x || a; return x.tl.getElementById('sddDs').querySelectorAll('[data-sddthe]').filter(function (o) { return o.querySelector('[data-sddmoi]'); }).map(function (o) { return o.getAttribute('data-sddthe').split(':')[1]; }); };
  var sap = function (k, x) { return (x || a).tl.querySelector('[data-sddsap="' + k + '"]'); };
  var chu = function (m, x) { return (x || a).the(m).textContent.replace(/\u00a0/g, ' '); };

  /* Theo ngày giao vẫn là mặc định, y như trước. */
  la('mở màn: Theo ngày giao, đơn nhận hôm nay', [ma(), sap('ngay').getAttribute('aria-pressed')], [['VGB2611E0001', '101495'], 'true']);
  la('nút Khách mới đặt báo đủ đơn mới của mọi ngày nhận', /2 chưa xem/.test(sap('moi').textContent), true);
  la('giờ đặt trên từng đơn; đơn Pancake cũ ghi là lúc vào hệ thống', [/Đặt hôm qua 21h10/.test(chu('VGB2611E0001')), /Vào hệ thống 18\/11 15h/.test(chu('101495'))], [true, true]);
  la('nhãn Chưa xem chỉ ở đơn chưa ai mở', moi(), ['VGB2611E0001']);
  var nutMon = a.tl.querySelector('[data-sddmon]').textContent;
  la('số bánh cần chuẩn bị không cộng dĩa', [/3 bánh/.test(nutMon), /13|10/.test(nutMon)], [true, false]);
  a.tl.querySelector('[data-sddmon]').click(); await nghi();
  var bang = a.tl.querySelectorAll('.sh').pop();
  la('bảng chuẩn bị: bánh trước, đồ kèm nằm riêng, bánh có ảnh', [/Bánh Ax3Đồ kèm theo đơn · 1 mónDĩa giấyx10|Bánh Ax3.*Đồ kèm theo đơn · 1 món.*Dĩa giấyx10/.test(bang.textContent), bang.querySelectorAll('img').length, bang.querySelectorAll('[data-sddkem]').length], [true, 1, 1]);
  bang.remove();

  /* Khách mới đặt: mọi ngày nhận, mới nhất đứng đầu, nhớ trên máy. */
  await a.bam(sap('moi'));
  la('Khách mới đặt: đơn giao ngày khác cũng hiện, mới nhất đứng đầu', ma(), ['VGB2611E0002', 'VGB2611E0003', 'VGB2611E0001', '101495']);
  la('gom theo ngày đặt', a.tl.querySelectorAll('[data-sddngaydat]').map(function (x) { return x.textContent.split(' · ')[0]; }), ['ĐẶT HÔM NAY', 'ĐẶT HÔM QUA', 'ĐẶT THỨ TƯ 18/11']);
  la('cột giờ có ngày nhận để không giao nhầm ngày', [/25\/11/.test(chu('VGB2611E0002')), /Ngày mai/.test(chu('VGB2611E0003')), /Hôm nay/.test(chu('VGB2611E0001'))], [true, true, true]);
  var b = napApp(['Sales User'], 0, a.kho); await b.mo();
  la('mở lại trên máy này thì vẫn Khách mới đặt, đủ mọi ngày', ma(b), ['VGB2611E0002', 'VGB2611E0003', 'VGB2611E0001', '101495']);
  await b.bam(sap('ngay', b));
  la('đổi lại Theo ngày giao thì về đơn hôm nay', ma(b), ['VGB2611E0001', '101495']);
  g.sdd.ngay = 'ngay_mai'; g.sddDatSap('ngay');
  la('đang tự chọn Ngày mai mà đổi cách sắp xếp thì giữ ngày đã chọn', g.sdd.ngay, 'ngay_mai');
  g.sdd.ngay = 'hom_nay'; g.sddDatSap('moi'); await a.mo();

  /* Phát sinh trong ngày: chỉ đơn đặt và nhận cùng ngày, mọi con số trên màn theo đúng danh sách. */
  var p = napApp(['Sales User']);
  p.ds.push(don('GAP1', 'gan', {}, { dat: '2026-11-20 08:00', trong_ngay: 1 }), don('GAP2', 'xong', {}, { dat: '2026-11-20 07:00', trong_ngay: 1 }),
    don('GAP3', 'gan', {}, { ngay: '2026-11-19', dat: '2026-11-19 07:00', trong_ngay: 1, quen: 'hom_qua', tre: 1 }));
  await p.mo(); var truoc = ma(p);
  la('số trên tab là đơn hôm nay còn phải làm', sap('gap', p).querySelector('[data-sddsogap]').textContent, '1');
  await p.bam(sap('gap', p));
  la('tab Phát sinh trong ngày: đúng đơn, đúng câu tóm tắt', [ma(p).sort(), p.tl.querySelector('[data-sddcon]').textContent, /trong 2 đơn phát sinh trong ngày, nhận hôm nay, mọi điểm/.test(p.tl.querySelector('[data-sddphamvi]').textContent)],
    [['GAP1', 'GAP2'], '1 đơn còn phải làm', true]);
  la('ba tab chỉ một tab đang chọn', ['ngay', 'gap', 'moi'].map(function (k) { return sap(k, p).getAttribute('aria-pressed'); }), ['false', 'true', 'false']);
  var oTim = p.tl.getElementById('sddDsTim'); oTim.value = '101495'; oTim.dispatchEvent(dg.suKien('input', {}, oTim)); await nghi();
  la('tìm đơn không gấp khi đang ở tab này vẫn ra', ma(p), ['101495']);
  p.g.sdd.tim = ''; p.g.sdd.chon = { de: 'gop', ds: {} }; p.g.sddVeLai(); await nghi();
  la('đang chọn nhiều đơn thì tab không lọc ngầm', ma(p).length, truoc.length);
  p.g.sdd.chon = null; p.g.sddVeLai(); await nghi();
  await p.bam(p.tl.querySelector('[data-sddquen]'));
  la('từ tab này bấm dòng quên giao vẫn ra đủ', [ma(p), p.g.sdd.sap], [['GAP3'], 'ngay']);
  await p.bam(sap('gap', p)); var p2 = napApp(['Sales User'], 0, p.kho); await p2.mo();
  la('mở lại app thì về đủ đơn, không kẹt ở tab lọc', [p2.g.sdd.sap, ma(p2)], ['ngay', ['VGB2611E0001', '101495']]);
  p2.g.sddDatSap('gap'); p2.g.sddVeLai(); await nghi();
  la('chưa có đơn nào thì nói rõ, tab không ghi số', [/vừa đặt vừa nhận trong cùng một ngày/.test(p2.tl.getElementById('sddDs').textContent), sap('gap', p2).querySelector('[data-sddsogap]')], [true, null]);

  /* Mở đơn là tắt nhãn cho mọi người, ghi đúng một lần. */
  a.goi = []; await a.bam(a.the('VGB2611E0002'));
  la('mở đơn thì ghi đã mở đúng chứng từ', a.goi.filter(function (x) { return x[0] === 'so_don.da_mo'; }), [['so_don.da_mo', { xem: 'so:VGB2611E0002' }]]);
  la('nhãn tắt ngay, số đơn mới bớt một', [moi(), /1 chưa xem/.test(sap('moi').textContent)], [['VGB2611E0001'], true]);
  a.goi = []; await a.bam(a.the('VGB2611E0002'));
  la('mở lại thì không ghi nữa', a.goi.filter(function (x) { return x[0] === 'so_don.da_mo'; }), []);
  a.goi = []; await a.bam(a.nut('VGB2611E0001'));
  la('bấm thẳng Phân công giao hàng cũng tính là đã mở', a.goi.filter(function (x) { return x[0] === 'so_don.da_mo'; }), [['so_don.da_mo', { xem: 'so:VGB2611E0001' }]]);
  la('không còn đơn mới thì nút không ghi số', /chưa xem</.test(sap('moi').innerHTML), false);

  /* Giám đốc xem, hoặc mất mạng: nhãn còn nguyên cho Sales. */
  var c = napApp(['Giám đốc', 'Sales User']); c.dap['so_don.da_mo'] = { ghi: 0 }; await c.mo(); await c.bam(c.the('VGB2611E0001'));
  la('máy chủ không tính người này thì nhãn còn', moi(c), ['VGB2611E0001']);
  var d = napApp(['Sales User']); d.dap['so_don.da_mo'] = new Error('Mất mạng'); await d.mo(); await d.bam(d.the('VGB2611E0001'));
  la('ghi hỏng thì nhãn còn, không báo lỗi làm phiền', [moi(d), d.toast], [['VGB2611E0001'], []]);
  d.dap['so_don.da_mo'] = { ghi: 1 }; await d.bam(d.the('VGB2611E0001'));
  la('mở lại thì ghi lại được', moi(d), []);

  /* Đang chờ máy chủ mà đổi cách sắp xếp (màn vẽ lại), rồi ghi hỏng: nhãn và số đếm phải còn. */
  var f = napApp(['Sales User']), hong1; f.dap['so_don.da_mo'] = { then: function (x, tu) { hong1 = tu; } }; await f.mo();
  var bamF = f.bam(f.the('VGB2611E0001')); await nghi(); await f.bam(sap('moi', f)); await f.bam(f.the('VGB2611E0001'));
  la('bấm lại lúc đang ghi thì không gửi lần hai', f.goi.filter(function (x) { return x[0] === 'so_don.da_mo'; }).length, 1);
  hong1(new Error('Mất mạng')); await bamF; await nghi();
  la('vẽ lại giữa chừng rồi ghi hỏng: nhãn và số đếm còn đủ', [moi(f), /2 chưa xem/.test(sap('moi', f).textContent)], [['VGB2611E0002', 'VGB2611E0001'], true]);

  /* Dán nhiều mã. */
  var e = napApp(['Sales User']); await e.mo();
  var go = async function (q) { var o = e.tl.getElementById('sddDsTim'); o.value = q; o.dispatchEvent(dg.suKien('input', {}, o)); await nghi(); };
  var dau = function () { return e.tl.querySelector('[data-sddnhieuma]').textContent.replace(/\u00a0/g, ' '); };
  e.goi = []; await go('101495 VGB2611E0002');
  la('hai mã ra đủ hai đơn, kể cả đơn giao ngày khác, không hỏi máy chủ', [ma(e).sort(), dau(), e.goi], [['101495', 'VGB2611E0002'], 'Tìm 2 mã: thấy 2 đơn', []]);
  await go('101495, vgb-2611-e0002; 101495');
  la('dấu phẩy, chấm phẩy, mã lặp, có gạch', [ma(e).length, /^Tìm 2 mã/.test(dau())], [2, true]);
  g = e.g;
  la('không phải nhiều mã: tên khách, số điện thoại viết rời, một mã, số lẻ', ['Khách Lan', '0900 000 123', '101495', 'banh 101495', '84 900 000 123'].map(function (q) { return g.sddNhieuMa(q).length; }), [0, 0, 0, 0, 0]);
  e.dap['tim_ma_don.tim'] = { ds: [{ ma: '100777', nguon: 'Pancake', ngay: '2026-10-02', khach: 'Khách Cũ', ghi_chu: '', man: '', mo: '' }], thieu: ['100888'] };
  e.goi = []; await go('101495 100777 100888');
  la('mã không có trong khoảng ngày: hỏi máy chủ một lần, chỉ phần còn thiếu', e.goi, [['tim_ma_don.tim', { ma: '100777 100888' }]]);
  la('nói rõ thấy mấy đơn, thiếu mã nào', [dau(), ma(e), e.tl.querySelectorAll('[data-sddxak]').map(function (x) { return x.textContent; })],
    ['Tìm 3 mã: thấy 2 đơnKhông thấy: 100888', ['101495'], ['Xem đơn ngày 02/10/2026']]);
  /* Dán cột mã từ bảng tính: ô một dòng nuốt dấu xuống dòng. */
  var o = e.tl.getElementById('sddDsTim'); o.value = ''; o.selectionStart = o.selectionEnd = 0;
  o.setRangeText = function (t) { o.value = t; };
  var su = dg.suKien('paste', { clipboardData: { getData: function () { return '101495\r\nVGB2611E0002\r\n'; } } }, o);
  su.clipboardData = su.clipboardData || { getData: function () { return '101495\r\nVGB2611E0002\r\n'; } };
  o.dispatchEvent(su); await nghi();
  la('dán cột mã xuống dòng vẫn ra đủ đơn', [o.value, ma(e).sort()], ['101495 VGB2611E0002', ['101495', 'VGB2611E0002']]);

  la('không có lời gọi nổ muộn', noMuon, []);
  console.log(dat + ' ca đạt, ' + hong + ' ca hỏng.');
  process.exit(hong ? 1 : 0);
})().catch(function (e) { console.log('NO: ' + (e && e.stack || e)); process.exit(1); });
