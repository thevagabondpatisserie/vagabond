/* v1077 (quầy 26/12/2026 "nhấn vào mất 5 đến 6 giây mới sổ menu ra để chọn món").
 * Hai đường chậm, chạy mã thật của 81-ui-b.js và 09-tinh-tien-quay.js:
 *   1. bộ theo dõi DOM canh giữa biểu tượng sau TỪNG phần tử thêm vào: đọc, ghi, đọc, ghi, mỗi lần đọc là
 *      trình duyệt tính lại kiểu cả trang;
 *   2. bảng Chọn món dựng mọi dòng của danh mục mỗi lần mở và mỗi lần số còn về.
 *   node bang_mon_1077.js [81-ui-b.js] [09-tinh-tien-quay.js]     in JSON kết quả */
'use strict';
var fs = require('fs'), path = require('path'), vm = require('vm');
var dg = require('./dom_gia.js');
var BEP = path.resolve(__dirname, '..', '..', '..', 'public', 'js', 'bep');
function doc(i, ten) { return fs.readFileSync(process.argv[i] || path.join(BEP, ten), 'utf8'); }
var kq = {};

/* 1. Năm dòng thêm vào trong một lượt, mỗi dòng có một biểu tượng cần canh giữa. */
(function () {
  var nhat = [], bao = null, khong = function () { return []; };
  var g = { navigator: {}, console: console, requestAnimationFrame: function () { },
    MutationObserver: function (f) { bao = f; this.observe = function () { }; } };
  g.window = { addEventListener: function () { }, getComputedStyle: function () { nhat.push('R'); return { display: 'inline-block', textAlign: 'center', justifyContent: 'normal', alignItems: 'normal' }; } };
  var than = { querySelectorAll: khong, matches: function () { return false; } };
  g.document = { body: than, documentElement: {}, getElementById: function () { return than; } };
  vm.createContext(g); vm.runInContext(doc(2, '81-ui-b.js'), g);
  g.uiB = function () { return true; };
  g.uiBQuetChu = function (n) { if (n.can) g.uiBCanhGiua(n); };
  g.uiBChon = function () { };
  g.UIB_MAT = null; g.uiBTheoDoi(); nhat.length = 0;
  var them = [];
  for (var i = 0; i < 5; i++) them.push({ nodeType: 1, can: 1, querySelectorAll: khong, matches: function () { return false; },
    style: new Proxy({}, { set: function (t, k, v) { nhat.push('W'); t[k] = v; return true; } }) });
  bao([{ type: 'childList', addedNodes: them.slice(0, 3) }, { type: 'childList', addedNodes: them.slice(3) }]);
  var s = nhat.join('');
  kq.canh_giua = { doc_het_roi_ghi: /^R{5}W+$/.test(s) ? 1 : 0, du_o: them.filter(function (x) { return x.style.display === 'inline-flex'; }).length };
})();

/* 2. Bảng 150 món. */
(function () {
  var tai = dg.taiLieuGia(), P = dg.ElementGia.prototype, hen = [];
  P.getBoundingClientRect = function () { return { top: 0, bottom: 10 }; };
  P.insertAdjacentHTML = function (cho, ma) {
    var tam = tai.createElement('div'), ta = this; tam.innerHTML = ma;
    tam.children.slice().forEach(function (c) { ta.appendChild(c); });
  };
  var m = { CFGBH: {}, document: tai, console: console, setTimeout: function (f) { hen.push(f); return 0; }, h: function (s) { return String(s == null ? '' : s); },
    money: String, anhNhoThe: function (u) { return '<img src="' + u + '">'; }, scanBarcode: function () { return Promise.resolve(null); } };
  vm.createContext(m); vm.runInContext(require('./tim_chung.js'), m); vm.runInContext(doc(3, '09-tinh-tien-quay.js'), m);
  var SO = 150, dem = {};
  function ds(con) { var r = []; for (var i = 0; i < SO; i++) r.push({ value: 'MON-' + i, label: 'Bánh ' + i, gia: 1000, nhom: i % 2 ? 'Bánh' : 'Nước', phu: 'MON-' + i, tim: 'MON-' + i, con: con }); return r; }
  var b = m.posSheetMon(ds(null), function (o) { dem[o.value] = (dem[o.value] || 0) + 1; if (o.value === 'MON-140') dem['MON-1'] = 1; return 1; }, null, function (x) { return dem[x] || 0; });
  var l = tai.body.querySelector('.shl'), o = tai.body.querySelector('.sh').querySelector('input');
  function dong() { return l.querySelectorAll('.shi'); }
  function cuon(cachDay) { l.scrollHeight = 5000; l.clientHeight = 500; l.scrollTop = 4500 - cachDay; if (l.onscroll) l.onscroll(); return dong().length; }
  kq.mo = dong().length;
  kq.cuon = [cuon(2000), cuon(100), cuon(0), cuon(0)];
  kq.thu_tu = dong().every(function (r, i) { return +r.getAttribute('data-i') === i; }) ? 1 : 0;
  b.capNhat(ds(4)); kq.so_con_ve = { dong: dong().length, co_chip: l.innerHTML.indexOf('còn 4') >= 0 ? 1 : 0 };
  l.onclick({ target: dong()[140] }); hen.splice(0).forEach(function (f) { f(); });
  kq.bam_cuoi = { dong: dong().length, so: dem['MON-140'] };
  o.value = 'MON-149'; o.oninput(); kq.tim = { dong: dong().length, ve_dau: l.scrollTop };
  o.value = ''; o.oninput(); kq.xoa_tim = dong().length;
})();
process.stdout.write(JSON.stringify(kq));
