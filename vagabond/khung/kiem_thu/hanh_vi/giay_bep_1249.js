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
process.on('unhandledRejection', function (e) { hong++; console.log('  HONG  ' + (e && e.stack || e)); process.exit(1); });
async function nghi() { for (var i = 0; i < 40; i++) await new Promise(function (r) { setImmediate(r); }); }
function mon(o) { return Object.assign({ o: 'sx', ma: 'BA1', ten: 'Bánh A', hinh: '', viet: 'A 12', so: 4, hong: 0, hien: 0, moi: 4, nhac: [], chac: 1, duoc: 1, khoa: '' }, o); }

async function nap(kq, zalo) {
  var tl = dg.taiLieuGia(), a = { goi: [], hoi: 0, tep: 0, dongY: true };
  function tra(ma, m) { return Promise.resolve({ ok: ma === 200, status: ma, json: function () { return Promise.resolve(ma === 200 ? { message: m } : { _server_messages: JSON.stringify([JSON.stringify({ message: m })]) }); } }); }
  var g = { console: console, JSON: JSON, Object: Object, Array: Array, String: String, Number: Number, Math: Math, Promise: Promise, Error: Error, RegExp: RegExp, document: tl, location: { href: '' },
    setTimeout: setTimeout, confirm: function () { a.hoi++; return a.dongY; },
    fetch: function (u, o) {
      if (/upload_file$/.test(u)) { a.tep++; return tra(200, { file_url: '/private/files/' + a.tep + '.jpg' }); }
      var ten = u.split('.').pop();
      if (ten === 'cho') { a.cho = (a.cho || 0) + 1; return zalo instanceof Promise ? zalo.then(function (z) { return tra(200, z); }) : tra(zalo === 0 ? 500 : 200, zalo || { dong: [], la: [], du: 0, hong: 0, khac: 0 }); }
      a.goi.push([ten, JSON.parse(o.body)]);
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
  if (!(zalo instanceof Promise)) await nghi();
  a.bam = async function (i) { a.el(i).click(); await nghi(); };
  a.tich = function (i, v) { var n = tl.body.querySelector('[data-tich="' + i + '"]'); n.checked = v; n.dispatchEvent({ type: 'change', target: n, bubbles: true }); };
  a.go = function (i, v) { var n = tl.body.querySelector('[data-so="' + i + '"]'); n.value = v; n.dispatchEvent({ type: 'input', target: n, bubbles: true }); };
  return a;
}

(async function () {
  var y = await nap(null, { dong: [], la: [], du: 0, hong: 0, khac: 0, yc: { thieu: ['Bánh <A>: cần 10, làm xong 9, chưa ghi lý do'], chua: ['B1', 'B2', 'B3', 'B4', 'B5'] } });
  la('giấy đã ghi hết mà còn thiếu: vẫn hiện, không nói chưa có giấy, tên không thành thẻ', [y.el('gy-ds').innerHTML.indexOf('Bánh &lt;A&gt;: cần 10, làm xong 9, chưa ghi lý do') >= 0, y.el('gy-ds').innerHTML.indexOf('chưa thấy trên giấy: 5 món') >= 0 && y.el('gy-ds').innerHTML.indexOf('<li>B3</li></ul><details><summary>Xem thêm 2 món</summary><ul><li>B4</li><li>B5</li></ul></details>') >= 0, y.el('gy-ds').textContent.indexOf('chưa có giấy mới')], [true, true, -1]);
  y = await nap(null, { dong: [], la: [], du: 0, hong: 0, khac: 0, yc: { chua: ['B1', 'B2', 'B3'] } });
  la('đúng ba món thì không có nút Xem thêm', [y.el('gy-ds').innerHTML.indexOf('<li>B3</li></ul>') >= 0, y.el('gy-ds').innerHTML.indexOf('<details>')], [true, -1]);
  var a = await nap({ dong: [mon({ hong: 1 }), mon({ ma: 'BA2', ten: 'Bánh <b>', chac: 0, nhac: ['Số trên giấy chưa đọc rõ'], so: 0, mo: 1 }), mon({ o: 'btp', ma: 'BA3', khoa: 'giay:1', so: 19, duoc: 0 })], la: [{ ten: 'Lạ <i>', so: 2 }], du: 1, khac: 1 });
  await a.g.GIAY_BEP.chup([{}, {}]); await nghi();
  la('tải hai ảnh rồi đọc một lần', [a.tep, a.goi.length, a.goi[0]], [2, 1, ['doc', { ngay: '2026-12-30', anh: '["/private/files/1.jpg","/private/files/2.jpg"]' }]]);
  la('chỉ tích sẵn món chắc và có quyền', a.el('gy-ghi').textContent, 'Ghi 1 món đã tích');
  la('tên lạ không thành thẻ', a.el('gy-ds').querySelectorAll('.gy-mon').length, 3);
  la('nói rõ cái hỏng', a.el('gy-ds').textContent.indexOf('Bếp làm 0 → 5 (4 bán được, 1 hỏng, ghi sang Huỷ)') >= 0, true);
  a.tich(1, true); await a.bam('gy-ghi');
  la('món chưa có số thì không gửi', [a.goi.length, a.el('gy-bao').className], [1, 'gy-bao loi']);
  a.go(1, '6'); await a.bam('gy-ghi');
  la('gửi đúng món đã tích', a.goi[1][1].dong && JSON.parse(a.goi[1][1].dong), [{ o: 'sx', ma: 'BA1', so: 4, hong: 1, hien: 0, khoa: '', moc: '', phieu: [] }, { o: 'sx', ma: 'BA2', so: 6, hong: 0, hien: 0, khoa: '', moc: '', phieu: [] }]);
  la('ghi xong thì bảng tải lại, món bỏ qua có lý do', [a.xong, a.el('gy-ds').textContent.indexOf('đã cộng rồi') >= 0], [1, true]);
  a = Object.assign(a, { huy: await nap({ dong: [mon({ hong: 1, huy: 1 })], la: [], du: 0, khac: 0 }) }); await a.huy.g.GIAY_BEP.chup([{}]); await nghi();
  la('Huỷ đang có số thì không hứa ghi sang Huỷ', a.huy.el('gy-ds').textContent.indexOf('ghi sang Huỷ'), -1);
  await a.bam('gy-dong');
  la('đóng không hỏi khi đã ghi', [a.hoi, !!a.el('gy-lop')], [0, false]);

  a = await nap({ dong: [mon({ so: 0, hien: 5, chac: 0, nhac: ['Bảng đang ghi 5. Tích là thay bằng 0'] }), mon({ ma: 'BA4', hien: 5, hong: 1, chac: 0, khoa_lai: 1, nhac: ['Sửa ở ô Huỷ'] }), mon({ o: 'btp', ma: 'BA5', khoa: 'giay:1', moc: 'nk1', chac: 1, so: 3 })], la: [], du: 0, khac: 0 });
  await a.g.GIAY_BEP.chup([{}]); await nghi();
  a.tich(0, true); a.tich(1, true); a.go(2, '0'); await a.bam('gy-ghi');
  la('BTP số 0 thì không gửi', a.goi.length, 1);
  a.go(2, '3'); await a.bam('gy-ghi');
  la('Bếp làm về 0 gửi được, dòng chỉ để sửa Huỷ thì không, BTP kèm mốc đếm', JSON.parse(a.goi[1][1].dong).map(function (x) { return [x.ma, x.so, x.moc]; }), [['BA1', 0, ''], ['BA5', 3, 'nk1']]);

  a = await nap({ dong: [mon({})], la: [], du: 0, khac: 0 });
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

  // v1251: mở tấm là có sẵn số từ giấy bếp gửi trong nhóm Zalo.
  var z = { dong: [mon({ phieu: ['LUOT1'], anh: ['LUOT1/2', 'LUOT1/3'] }), mon({ ma: 'BA2', chac: 0 })], la: [], du: 0, hong: 2, khac: 0 };
  a = await nap({ dong: [mon({ ma: 'BA7' })], la: [], du: 0, khac: 0 }, z);
  la('mở là có món, không gọi đọc ảnh', [a.goi.length, a.el('gy-ghi').textContent, a.el('gy-ds').textContent.indexOf('2 ảnh bếp gửi hệ thống chưa đọc được') >= 0], [0, 'Ghi 1 món đã tích', true]);
  var nx = a.el('gy-ds').querySelectorAll('[data-xem]');
  la('chỉ món có ảnh mới có nút Xem giấy, chưa bấm thì chưa tải', [nx.length, a.el('gy-ds').querySelectorAll('img').length], [1, 0]);
  nx[0].dispatchEvent({ type: 'click', target: nx[0], bubbles: true });
  la('bấm ra đúng hai tờ', a.el('gy-ds').querySelectorAll('img').map(function (i) { return i.getAttribute('src').replace('&amp;', '&'); }), ['LUOT1&i=2', 'LUOT1&i=3'].map(function (x) { return '/api/method/vagabond.giay_bep_zalo.anh?ma=' + x; }));
  await a.bam('gy-ghi');
  la('gửi kèm mã tờ', JSON.parse(a.goi[0][1].dong).map(function (x) { return [x.ma, x.phieu]; }), [['BA1', ['LUOT1']]]);
  a = await nap({}, 0);
  la('lấy từ nhóm hỏng: báo lỗi, nút chụp vẫn bấm được', [a.el('gy-bao').className, a.el('gy-chup').disabled], ['gy-bao loi', false]);
  a = await nap({});
  la('chưa có giấy thì nói rõ', a.el('gy-ds').textContent.indexOf('Nhóm bếp chưa có giấy mới') >= 0, true);
  var xong2; a = await nap({}, new Promise(function (r) { xong2 = r; }));
  await a.bam('gy-dong'); xong2(z); await nghi();
  la('đóng lúc đang lấy: câu trả lời muộn bị bỏ', !!a.el('gy-lop'), false);
  la('số trên nút: chỉ món mình ghi được', await (await nap({}, { dong: [mon({}), mon({ duoc: 0 }), mon({ khoa_lai: 1 })], la: [], du: 0, hong: 0 })).g.GIAY_BEP.dem('2026-12-30'), 1);
  console.log(dat + ' đạt, ' + hong + ' hỏng'); process.exit(hong ? 1 : 0);
})();
