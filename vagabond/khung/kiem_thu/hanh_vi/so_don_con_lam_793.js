/* Ca kiểm HÀNH VI #793 (Codex #823): màn Đơn hàng (trước là Quản lý đơn hàng đặt trước) tách số còn phải làm khỏi tổng của kỳ.
 *
 * NẠP THẬT vào node với DOM giả (dom_gia.js):
 *   - TOÀN BỘ 01-khung-app.js (frame, go, reset, vgbManNay);
 *   - TOÀN BỘ 15-khuon-danh-sach.js (dsCongCu, dsCongCuNoi, dsDemTheo, dsTrongKhoangToi);
 *   - TOÀN BỘ 63-don-dat-truoc.js (scrSoDonDatTruoc, sddTomTat, sddXemMon, sddVeDs);
 *   - anhMon, money, dmy (00-nen.js), posChipNut (09-tinh-tien-quay.js) cắt nguyên văn.
 * Đi đúng đường người dùng: mở màn qua scrSoDonDatTruoc, máy chủ giả trả danh sách, BẤM chip ngày,
 * chip điểm, chip nguồn bằng sự kiện click thật, bấm "Cần chuẩn bị", gõ ô tìm rồi Enter; đọc số
 * trên cây DOM thật của màn. Dữ liệu giả.
 *
 * Chạy:  node vagabond/khung/kiem_thu/hanh_vi/so_don_con_lam_793.js
 */
'use strict';

var fs = require('fs');
var path = require('path');
var vm = require('vm');
var dg = require('./dom_gia.js');

var BEP = path.resolve(__dirname, '..', '..', '..', 'public', 'js', 'bep');
function doc(t) { return fs.readFileSync(path.join(BEP, t), 'utf8'); }
function layHam(src, ten) {
  var dau = src.indexOf('\nfunction ' + ten + '(');
  if (dau < 0) throw new Error('Khong thay ham ' + ten);
  dau += 1;
  var i = src.indexOf('{', dau), sau = 0;
  for (var j = i; j < src.length; j++) {
    if (src[j] === '{') sau++;
    else if (src[j] === '}') { sau--; if (!sau) return src.slice(dau, j + 1); }
  }
  throw new Error('Ham ' + ten + ' khong dong ngoac');
}

var dat = 0, hong = 0, noMuon = [];
function la(nhan, duoc, mong) {
  var a = JSON.stringify(duoc), b = JSON.stringify(mong);
  if (a === b) { dat++; console.log('  DAT   ' + nhan); }
  else { hong++; console.log('  HONG  ' + nhan + '\n        duoc ' + a + '\n        mong ' + b); }
}
function dung(nhan, dk, them) { la(nhan + (dk ? '' : ' :: ' + JSON.stringify(them)), !!dk, true); }
process.on('unhandledRejection', function (e) { noMuon.push(String(e && e.message || e)); });
async function nghi() { for (var i = 0; i < 30; i++) await new Promise(function (r) { setImmediate(r); }); }

var NHOM = { cho_tt: 'tra', cho_giao: 'gan', can_xu: 'xu', da_giao: 'xong', da_huy: 'huy' };
var TEN_NHOM = { xu: 'Cần xử lý', tra: 'Chờ trả tiền', gan: 'Cần phân công', lay: 'Khách tự lấy', dang: 'Đang giao', xong: 'Đã giao', huy: 'Đã huỷ' };
var NHAN_TT = { cho_tt: 'Chờ thanh toán', cho_giao: 'Chờ giao', can_xu: 'Cần xử lý', da_giao: 'Đã giao', da_huy: 'Đã huỷ' };
function don(i, tt, ngay, diem, nguon, mon, sl, thu) {
  return { khoa: nguon + ':G-' + i, nguon: nguon, nhan_nguon: nguon === 'chat' ? 'Chat' : 'Web', ma: 'G-' + i, ngay: ngay,
    gio: '9h - 11h', khach: 'Khách giả ' + i, sdt: '', mon: [{ ma: mon, ten: mon === 'M-A' ? 'Bánh A' : 'Bánh B', sl: sl }],
    diem: diem, tu_lay: 1, dia_chi: '', tt: tt, nhom: NHOM[tt], nhan_tt: NHAN_TT[tt], mo: 'X', man: 'HTK', pancake_id: '', tien: null,
    ghi_chu: '', thu: thu, loi_chuc: '', sales: '', tre: 0 };
}
/* Hôm nay 20/11 tại điểm TCV, nguồn chat: 24 đơn = 16 đã giao (Bánh A x1, thu 100.000 đã thu xong
   nhưng máy chủ cũ vẫn có thể trả thu) + 8 chưa giao (5 chờ giao, 2 cần xử lý tạm dừng, 1 chờ thanh
   toán; Bánh B x2, thu 50.000). Thêm 3 đơn ngày mai và 2 đơn điểm khác để lọc có tác dụng. */
function rows() {
  var r = [], i;
  for (i = 0; i < 16; i++) r.push(don(i, 'da_giao', '2026-11-20', 'TCV', 'chat', 'M-A', 1, 100000));
  ['cho_giao', 'cho_giao', 'cho_giao', 'cho_giao', 'cho_giao', 'can_xu', 'can_xu', 'cho_tt'].forEach(function (t, j) {
    r.push(don(16 + j, t, '2026-11-20', 'TCV', 'chat', 'M-B', 2, 50000));
  });
  for (i = 0; i < 3; i++) r.push(don(30 + i, 'cho_giao', '2026-11-21', 'TCV', 'chat', 'M-A', 5, 0));
  r.push(don(40, 'cho_giao', '2026-11-20', 'SALES', 'web', 'M-A', 7, 0));
  r.push(don(41, 'da_huy', '2026-11-20', 'TCV', 'web', 'M-B', 9, 0));
  return r;
}
var KQ = { rows: rows(), tu: '2026-11-13', den: '2027-01-19', hom_nay: '2026-11-20', diem_cua_toi: '',
  cac_diem: [{ ma: 'SALES', ten: 'D1' }, { ma: 'TCV', ten: '9TCV' }],
  nguon: [{ k: 'chat', ten: 'Chat' }, { k: 'web', ten: 'Web' }],
  nhom: Object.keys(TEN_NHOM).map(function (k) { return { k: k, ten: TEN_NHOM[k] }; }), an: [], diem_giao_web: '', sua_cai_dat: 0 };

function napApp() {
  var tl = dg.taiLieuGia();
  tl.head = new dg.ElementGia('head');
  var vgb = tl.createElement('div'); vgb.id = 'vgb'; tl.body.appendChild(vgb);
  var goi = [];
  var g = {
    console: console, JSON: JSON, Math: Math, Number: Number, String: String, Object: Object, Array: Array,
    Promise: Promise, Error: Error, RegExp: RegExp, parseFloat: parseFloat, parseInt: parseInt, isNaN: isNaN, Date: Date,
    URL: URL, URLSearchParams: URLSearchParams, encodeURIComponent: encodeURIComponent, isFinite: isFinite,
    document: tl, location: { hostname: 'app.vi-du.test', pathname: '/bep', search: '', hash: '', href: 'https://app.vi-du.test/bep' },
    APPNAME: 'Vagabond', history: { state: null, pushState: function () {}, replaceState: function () {}, back: function () {} },
    sessionStorage: { getItem: function () { return null; }, setItem: function () {}, removeItem: function () {} },
    localStorage: { getItem: function () { return null; }, setItem: function () {}, removeItem: function () {} },
    frappe: { session: { user: 'sales@vi-du.test' } },
    requestAnimationFrame: function (f) { f(); },
    setTimeout: function (f) { f(); return 0; }, clearTimeout: function () {}, setInterval: function () { return 0; }, clearInterval: function () {},
    hasRole: function () { return true; },
    api: function (m, ts) {
      goi.push({ m: m, ts: JSON.parse(JSON.stringify(ts || {})) });
      if (m === 'vagabond.so_don.danh_sach') return Promise.resolve(JSON.parse(JSON.stringify(KQ)));
      return Promise.resolve({});
    },
  };
  g.window = g;
  g.addEventListener = function () {};
  vm.createContext(g);
  vm.runInContext([
    'var root = document.getElementById("vgb");',
    'function h(s) { return String(s == null ? "" : s).replace(/&/g,"&amp;").replace(/</g,"&lt;").replace(/>/g,"&gt;").replace(/"/g,"&quot;"); }',
    'var __toast = [];', 'function toast(t) { __toast.push(String(t)); }', 'function sheet() {}', 'function dSkin() {}', 'function vgbCss() {}',
    'function busy() {}', 'function errMsg(e) { return (e && e.message) || ""; }', 'function confirmSheet() { return Promise.resolve(true); }',
    'async function scrHome() { frame(APPNAME, "<div>trang chu</div>"); }',
    layHam(doc('00-nen.js'), 'money'), layHam(doc('00-nen.js'), 'dmy'), layHam(doc('00-nen.js'), 'anhMon'), layHam(doc('00-nen.js'), 'vgbChuan'), layHam(doc('00-nen.js'), 'vgbKhop'),
    layHam(doc('09-tinh-tien-quay.js'), 'posChipNut'), layHam(doc('13-khuyen-mai.js'), 'kmHangChip'),
  ].join('\n'), g);
  vm.runInContext(doc('01-khung-app.js'), g, { filename: '01-khung-app.js' });
  vm.runInContext(doc('15-khuon-danh-sach.js'), g, { filename: '15-khuon-danh-sach.js' });
  /* Phần giao hàng nằm ở 12-van-don.js, có ca riêng (mot_man_don_hang_1090.js). */
  vm.runInContext('var VD_HANG_XE = [], VD_GOI_XE = {}; function isSales() { return true; } function vdTuLamMoi() {} function vdBatViTri() {} function vdCoTheoDoi() { return false; } function vdDauXn() { return []; } function vdCanGoi() { return false; } function vdKhoiXn() { return ""; } function vdChipXn() { return ""; } function vdNhay() { return ""; } ' +
    /var VD_GC_MAU = .*/.exec(doc('12-van-don.js'))[0] + ['vdGcHang', 'vdSoLuong', 'vdSl', 'vdGcKem', 'vdGcBanh', 'vdGcDau', 'vdGcCuoi', 'vdGcDu'].map(function (x) { return layHam(doc('12-van-don.js'), x); }).join('\n'), g);
  vm.runInContext(doc('63-don-dat-truoc.js'), g, { filename: '63-don-dat-truoc.js' });
  vm.runInContext('hasRole = function () { return true; };', g);
  return { g: g, tl: tl, goi: goi };
}

function chu(a, sel) { var e = a.tl.querySelector(sel); return e ? e.textContent : null; }
async function bamChip(a, gt) {
  var c = a.tl.querySelector('[data-dscc="' + gt + '"]');
  if (!c) throw new Error('khong thay chip ' + gt);
  c.click(); await nghi();
}
/* DOM giả ghép chữ của thẻ con ra sau chữ của thẻ cha, nên đọc hai phần riêng. */
function phamVi(a) { var c = chu(a, '[data-sddcon]'); return [c, chu(a, '[data-sddphamvi]').replace(c, '').trim()]; }
async function chuanBi(a) {
  /* Bấm dòng Cần chuẩn bị: bảng món mở ra, trả các cặp tên món, số lượng rồi đóng bảng. */
  var nut = a.tl.querySelector('[data-sddmon]');
  if (!nut) return null;
  nut.click(); await nghi();
  var sh = a.tl.querySelector('.sh');
  var ra = sh.querySelectorAll('b').filter(function (x) { return /^[0-9]+ cái$/.test(x.textContent); })
    .map(function (x) { return x.parentNode.querySelectorAll('div').pop().textContent + '=' + parseInt(x.textContent, 10); });
  sh.remove();
  return ra;
}

(async function () {
  console.log('#793 hành vi: màn Đơn hàng Madeleine, số còn phải làm (nạp cả màn)');
  var a = napApp();
  vm.runInContext('S.user = "sales@vi-du.test";', a.g);
  await a.g.reset(a.g.scrHome);
  a.g.go(a.g.scrSoDonDatTruoc); await nghi();
  dung('màn mở, có thẻ đầu màn', !!a.tl.querySelector('[data-sddcon]'), a.tl.getElementById('vgb').textContent.slice(0, 300));
  /* v1097: mở màn là đơn hôm nay, mọi điểm (24 + 2). */
  la('mở màn: phạm vi hôm nay', phamVi(a), ['9 đơn còn phải làm', 'trong 26 đơn hôm nay, mọi điểm']);
  la('sáu ô số, không có ô Đã huỷ', a.tl.querySelectorAll('[data-sddso]').map(function (x) { return x.textContent; }),
    ['2Cần xử lý', '1Chờ trả tiền', '6Cần phân công', '0Khách tự lấy', '0Đang giao', '16Đã giao']);
  await bamChip(a, 'ngay|');
  /* Mọi ngày tới, mọi điểm: 29 đơn từ hôm nay (24 + 3 + 2). */
  la('mọi ngày tới: còn phải làm', chu(a, '[data-sddcon]'), '12 đơn còn phải làm');
  la('mọi ngày tới: tổng phạm vi', phamVi(a), ['12 đơn còn phải làm', 'trong 29 đơn mọi ngày tới, mọi điểm']);

  await bamChip(a, 'ngay|hom_nay');
  await bamChip(a, 'diem|TCV');
  await bamChip(a, 'nguon|chat');
  var vgb = a.tl.getElementById('vgb').textContent;
  la('hôm nay, 9TCV, Chat: 8 đơn còn phải làm', chu(a, '[data-sddcon]'), '8 đơn còn phải làm');
  la('tổng kỳ đúng phạm vi', phamVi(a), ['8 đơn còn phải làm', 'trong 24 đơn hôm nay, 9TCV, Chat']);
  dung('không còn ghi 24 đơn cần làm', vgb.indexOf('24 đơn cần làm') < 0 && vgb.indexOf('đơn cần làm') < 0, vgb.slice(0, 400));
  dung('tiền cần thu chỉ 8 đơn chưa giao', vgb.indexOf('Còn thu 400.000đ') >= 0, vgb.slice(0, 600));
  la('cần chuẩn bị chỉ đơn chưa giao, cả đơn cần xử lý', await chuanBi(a), ['Bánh B=16']);

  /* Bấm chip trạng thái Đã giao: danh sách chỉ đơn đã giao, số còn phải làm vẫn theo cả phạm vi. */
  await bamChip(a, 'tt|xong');
  la('lọc Đã giao: thẻ đầu màn không đổi nghĩa', chu(a, '[data-sddcon]'), '8 đơn còn phải làm');
  la('lọc Đã giao: danh sách 16 đơn', a.tl.querySelectorAll('[data-sddthe]').length, 16);
  await bamChip(a, 'tt|');

  /* Gõ ô tìm không ra ai, Enter: câu rỗng nói rõ phạm vi. */
  var o = a.tl.getElementById('sddDsTim');
  o.value = 'không có ai';
  o.dispatchEvent(dg.suKien('keydown', { key: 'Enter' }, o)); await nghi();
  var ds = chu(a, '#sddDs') || '';
  dung('lọc rỗng nói rõ phạm vi', ds.indexOf('Không có đơn nào khớp bộ lọc trong hôm nay, 9TCV, Chat, tìm "không có ai"') >= 0, ds);

  /* Màn mới: điểm khác có hơn 4 món, bấm Xem đủ món. */
  var b = napApp();
  KQ.rows = rows().concat(['M-C', 'M-D', 'M-E', 'M-F', 'M-G'].map(function (m, i) {
    var x = don(50 + i, i === 0 ? 'da_giao' : 'cho_giao', '2026-11-20', 'SALES', 'web', 'M-A', 1, 0);
    x.mon = [{ ma: m, ten: 'Món ' + m, sl: 3 }]; return x;
  }));
  await b.g.reset(b.g.scrHome);
  b.g.go(b.g.scrSoDonDatTruoc); await nghi();
  await bamChip(b, 'ngay|hom_nay');
  await bamChip(b, 'diem|SALES');
  var cb = await chuanBi(b);
  la('cần chuẩn bị: đủ 5 món, không có món chỉ nằm ở đơn đã giao', cb && cb.length === 5 && cb.join(',').indexOf('M-C') < 0, true);

  la('không có lời gọi nổ muộn', noMuon, []);
  console.log(dat + ' ca đạt, ' + hong + ' ca hỏng.');
  process.exit(hong ? 1 : 0);
})().catch(function (e) { console.log('NO: ' + (e && e.stack || e)); process.exit(1); });
