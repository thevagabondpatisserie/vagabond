/* v1047: chạy đúng hàm boot của vagabond/trang/kiem-banh.js với các hàm tải giả, bấm từng nhịp hẹn giờ.
 *   node kiem_banh_an_1047.js [đường kiem-banh.js]     in JSON kết quả */
'use strict';
var fs = require('fs'), path = require('path');
var src = fs.readFileSync(process.argv[2] || path.resolve(__dirname, '..', '..', '..', 'trang', 'kiem-banh.js'), 'utf8');
var i = src.indexOf('\tfunction boot() {'), than = src.slice(i, src.indexOf('\n\t}\n', i) + 3);
var nhip = [], nghe = {}, goi = [], tt = { hien: 'visible' };
var doc = { get visibilityState() { return tt.hien; }, addEventListener: function (l, f) { nghe[l] = f; } };
var f = new Function('document', 'setInterval', 'API', 'taiBTP', 'taiLai', 'tt',
  'var DANG_SUA = null, NGHI_DEN = 0, NGAY_CHON = ""; function homNay() { return "2026-12-25"; } function daQua() { return false; }' +
  'function ganSuKien() {} function veChips() {} function veXem() {} function taiQuyenBTP() {} function nhan() {}' + than +
  '; boot(); return function (v) { DANG_SUA = v; };');
var dat = f(doc, function (h, ms) { nhip.push({ h: h, ms: ms }); }, function (t) { goi.push(t); return Promise.resolve({}); },
  function () { goi.push('taiBTP'); }, function () { goi.push('taiLai'); return Promise.resolve(); }, tt);
function mot() { goi.length = 0; nhip.forEach(function (n) { n.h(); }); return goi.slice(); }
setImmediate(function () {
  var kq = {};
  kq.hien = mot();
  tt.hien = 'hidden'; kq.an = mot();
  tt.hien = 'visible'; goi.length = 0; if (nghe.visibilitychange) nghe.visibilitychange(); kq.mo_lai = goi.slice();
  dat('BAWC00001'); goi.length = 0; if (nghe.visibilitychange) nghe.visibilitychange(); kq.dang_go = goi.concat(mot());
  process.stdout.write(JSON.stringify(kq));
});
