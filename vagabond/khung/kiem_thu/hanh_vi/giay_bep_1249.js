/* Ca kiểm HÀNH VI v1249: tấm Chụp giấy bếp trên trang Kiểm bánh, chạy đúng khối window.GIAY_BEP trên DOM giả,
 * chỉ giả fetch và ảnh. Dữ liệu giả.   node vagabond/khung/kiem_thu/hanh_vi/giay_bep_1249.js */
'use strict';
var fs = require('fs'), path = require('path'), vm = require('vm'), dg = require('./dom_gia.js');
var src = fs.readFileSync(process.argv[2] || path.resolve(__dirname, '..', '..', '..', 'trang', 'kiem-banh.js'), 'utf8');
src = src.slice(src.indexOf('window.DEM_BANH = (function'));
var hong = 0, dat = 0;
function la(nhan, duoc, mong) {
  var a = JSON.stringify(duoc), b = JSON.stringify(mong);
  if (a === b) { dat++; console.log('  DAT   ' + nhan); } else { hong++; console.log('  HONG  ' + nhan + '\n        duoc ' + a + '\n        mong ' + b); }
}
process.on('unhandledRejection', function (e) { hong++; console.log('  HONG  ' + (e && e.stack || e)); });
async function nghi() { for (var i = 0; i < 40; i++) await new Promise(function (r) { setImmediate(r); }); }
function mon(o) { return Object.assign({ o: 'sx', ma: 'BA1', ten: 'Bánh A', hinh: '', viet: 'A 12', so: 4, hong: 0, hien: 0, moi: 4, nhac: [], chac: 1, duoc: 1, khoa: '' }, o); }

function nap(kq) {
  var tl = dg.taiLieuGia(), a = { goi: [], hoi: 0, tep: 0, dongY: true };
  function tra(ma, m) { return Promise.resolve({ ok: ma === 200, status: ma, json: function () { return Promise.resolve(ma === 200 ? { message: m } : { _server_messages: JSON.stringify([JSON.stringify({ message: m })]) }); } }); }
  var g = { console: console, JSON: JSON, Object: Object, Array: Array, String: String, Number: Number, Math: Math, Promise: Promise, Error: Error, RegExp: RegExp, document: tl, location: { href: '' },
    setTimeout: setTimeout, confirm: function () { a.hoi++; return a.dongY; },
    fetch: function (u, o) {
      if (/upload_file$/.test(u)) { a.tep++; return tra(200, { file_url: '/private/files/' + a.tep + '.jpg' }); }
      var ten = u.split('.').pop(); a.goi.push([ten, JSON.parse(o.body)]);
      if (a.loi) return tra(417, a.loi);
      return tra(200, ten === 'doc' ? kq : { xong: 1, bo: [{ ma: 'BA9', chu: 'Phiếu này đã cộng rồi' }] });
    } };
  g.URL = { createObjectURL: function () { return 'blob:x'; }, revokeObjectURL: function () {} };
  g.Image = function () { var t = this; t.width = 400; t.height = 300; Object.defineProperty(t, 'src', { set: function () { t.onload(); } }); };
  g.FormData = function () {}; g.FormData.prototype.append = function () {};
  var tao = tl.createElement.bind(tl);
  tl.createElement = function (t) { var e = tao(t); if (t === 'canvas') { e.getContext = function () { return { drawImage: function () {} }; }; e.toBlob = function (f) { f({}); }; } return e; };
  g.window = g; vm.createContext(g); vm.runInContext(src, g);
  a.g = g; a.xong = 0; a.el = function (i) { return tl.body.querySelector('#' + i); };
  g.GIAY_BEP.mo('2026-12-30', function () { a.xong++; });
  a.bam = async function (i) { a.el(i).click(); await nghi(); };
  a.tich = function (i, v) { var n = tl.body.querySelector('[data-tich="' + i + '"]'); n.checked = v; n.dispatchEvent({ type: 'change', target: n, bubbles: true }); };
  a.go = function (i, v) { var n = tl.body.querySelector('[data-so="' + i + '"]'); n.value = v; n.dispatchEvent({ type: 'input', target: n, bubbles: true }); };
  return a;
}

(async function () {
  var a = nap({ dong: [mon({ hong: 1 }), mon({ ma: 'BA2', ten: 'Bánh <b>', chac: 0, nhac: ['Số trên giấy chưa đọc rõ'], so: 0, mo: 1 }), mon({ o: 'btp', ma: 'BA3', khoa: 'giay:1', so: 19, duoc: 0 })], la: [{ ten: 'Lạ <i>', so: 2 }], du: 1, khac: 1 });
  await a.g.GIAY_BEP.chup([{}, {}]); await nghi();
  la('tải hai ảnh rồi đọc một lần', [a.tep, a.goi.length, a.goi[0]], [2, 1, ['doc', { ngay: '2026-12-30', anh: '["/private/files/1.jpg","/private/files/2.jpg"]' }]]);
  la('chỉ tích sẵn món chắc và có quyền', a.el('gy-ghi').textContent, 'Ghi 1 món đã tích');
  la('tên lạ không thành thẻ', a.el('gy-ds').querySelectorAll('.gy-mon').length, 3);
  la('nói rõ cái hỏng', a.el('gy-ds').textContent.indexOf('Bếp làm 0 → 5 (4 bán được, 1 hỏng, ghi sang Huỷ)') >= 0, true);
  a.tich(1, true); await a.bam('gy-ghi');
  la('món chưa có số thì không gửi', [a.goi.length, a.el('gy-bao').className], [1, 'gy-bao loi']);
  a.go(1, '6'); await a.bam('gy-ghi');
  la('gửi đúng món đã tích', a.goi[1][1].dong && JSON.parse(a.goi[1][1].dong), [{ o: 'sx', ma: 'BA1', so: 4, hong: 1, hien: 0, khoa: '', moc: '' }, { o: 'sx', ma: 'BA2', so: 6, hong: 0, hien: 0, khoa: '', moc: '' }]);
  la('ghi xong thì bảng tải lại, món bỏ qua có lý do', [a.xong, a.el('gy-ds').textContent.indexOf('đã cộng rồi') >= 0], [1, true]);
  await a.bam('gy-dong');
  la('đóng không hỏi khi đã ghi', [a.hoi, !!a.el('gy-lop')], [0, false]);

  a = nap({ dong: [mon({ so: 0, hien: 5, chac: 0, nhac: ['Bảng đang ghi 5. Tích là thay bằng 0'] }), mon({ ma: 'BA4', hien: 5, hong: 1, chac: 0, khoa_lai: 1, nhac: ['Sửa ở ô Huỷ'] }), mon({ o: 'btp', ma: 'BA5', khoa: 'giay:1', moc: 'nk1', chac: 1, so: 3 })], la: [], du: 0, khac: 0 });
  await a.g.GIAY_BEP.chup([{}]); await nghi();
  a.tich(0, true); a.tich(1, true); a.go(2, '0'); await a.bam('gy-ghi');
  la('BTP số 0 thì không gửi', a.goi.length, 1);
  a.go(2, '3'); await a.bam('gy-ghi');
  la('Bếp làm về 0 gửi được, dòng chỉ để sửa Huỷ thì không, BTP kèm mốc đếm', JSON.parse(a.goi[1][1].dong).map(function (x) { return [x.ma, x.so, x.moc]; }), [['BA1', 0, ''], ['BA5', 3, 'nk1']]);

  a = nap({ dong: [mon({})], la: [], du: 0, khac: 0 });
  await a.g.GIAY_BEP.chup([1, 2, 3, 4, 5, 6, 7]); await nghi();
  la('quá sáu ảnh thì không gửi', [a.tep, a.goi.length], [0, 0]);
  await a.g.GIAY_BEP.chup([{}]); await nghi();
  a.dongY = false; await a.bam('gy-dong');
  la('chưa ghi mà đóng thì hỏi', [a.hoi, !!a.el('gy-lop')], [1, true]);
  a.loi = 'Máy bận'; await a.bam('gy-ghi');
  la('ghi hỏng thì số còn nguyên, bấm lại được', [a.el('gy-bao').textContent, a.el('gy-ghi').disabled, a.el('gy-ds').querySelectorAll('.gy-mon').length], ['Máy bận', false, 1]);
  a.loi = ''; a.dongY = true;
  var cho = a.g.GIAY_BEP.chup([{}]); await a.bam('gy-dong'); await cho; await nghi();
  la('đóng lúc đang đọc: câu trả lời muộn bị bỏ', !!a.el('gy-lop'), false);
  console.log(dat + ' đạt, ' + hong + ' hỏng'); process.exit(hong ? 1 : 0);
})();
