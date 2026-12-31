/* Ca kiểm HÀNH VI v1307: Chụp khay bánh trong tấm Đếm bánh, chạy đúng khối window.DEM_BANH trên DOM giả. Dữ liệu giả.
 *   node vagabond/khung/kiem_thu/hanh_vi/khay_banh_1307.js */
'use strict';
var fs = require('fs'), path = require('path'), vm = require('vm'), dg = require('./dom_gia.js');
var src = fs.readFileSync(process.argv[2] || path.resolve(__dirname, '..', '..', '..', 'trang', 'kiem-banh.js'), 'utf8');
src = src.slice(src.indexOf('window.DEM_BANH = (function'));
var dat = 0, hong = 0, no = [];
function la(nhan, duoc, mong) {
  var a = JSON.stringify(duoc), b = JSON.stringify(mong);
  if (a === b) { dat++; console.log('  DAT   ' + nhan); } else { hong++; console.log('  HONG  ' + nhan + '\n        duoc ' + a + '\n        mong ' + b); }
}
process.on('unhandledRejection', function (e) { no.push(String(e && e.stack || e)); });
async function nghi() { for (var i = 0; i < 60; i++) await new Promise(function (r) { setImmediate(r); }); }
function mon(ma, ten, size, lo) { return { ma: ma, ten: ten, size: size || '', hinh: '', co: 1, lo: (lo || ['kiem_tay']).map(function (o) { return { o: o, nhan: '', so: null }; }), ket: null }; }
function khay(so, xem, la_, che) {
  var t = 0; Object.keys(so).forEach(function (m) { Object.keys(so[m]).forEach(function (o) { t += so[m][o]; }); });
  (xem || []).concat(la_ || []).forEach(function (x) { t += x.so; });
  return { so: so, xem: xem || [], la: la_ || [], che: che || 0, tong: t, mau: 4 };
}
function nap(tra_) {
  var tl = dg.taiLieuGia(), a = { goi: [], hoi: [], tep: [], tra: tra_, db: { diem: 'D1', ten: 'District 1', ngay: '2026-12-31', sua: 1, ly_do: [], dong: [
    mon('BA1', 'Bánh Một'), mon('BA2', 'Bánh Hai'), mon('BA3', 'Bánh Ba', '12cm'), mon('BA4', 'Bánh Ba', '16cm'), mon('BA5', 'Bánh Năm')] } };
  Object.defineProperty(tl, 'activeElement', { get: function () { return a.focus || null; } });
  function tra(ma, m) { return Promise.resolve({ ok: ma === 200, status: ma, json: function () { return Promise.resolve(ma === 200 ? { message: m } : { _server_messages: JSON.stringify([JSON.stringify({ message: m })]) }); } }); }
  var g = { console: console, JSON: JSON, Object: Object, Array: Array, String: String, Number: Number, Math: Math, Promise: Promise, Error: Error, RegExp: RegExp, encodeURIComponent: encodeURIComponent,
    document: tl, location: { href: '' }, setTimeout: function (f) { f(); }, confirm: function (t) { a.hoi.push(t); return true; },
    fetch: function (u, o) {
      if (/upload_file$/.test(u)) { a.tep.push(o.body.ds); return tra(200, { file_url: '/private/files/khay' + a.tep.length + '.jpg' }); }
      var ten = u.split('/').pop(), b = JSON.parse(o.body);
      a.goi.push([ten, b]);
      if (ten === 'vagabond.dem_khay_banh.doc') {
        var x = a.tra.shift();
        if (a.treo) return new Promise(function (ok) { a.tha = function () { a.treo = 0; tra(200, x).then(ok); }; });
        return typeof x === 'string' ? tra(417, x) : tra(200, x);
      }
      if (/luu_dem$/.test(ten)) JSON.parse(b.dong).forEach(function (y) {
        var d = a.db.dong.filter(function (z) { return z.ma === y.ma; })[0];
        d.lo.forEach(function (l) { l.so = Number(y.so[l.o]); });
        d.ket = { dem: d.lo[0].so, may: 9, lech: d.lo[0].so - 9, sau: 0, ly_do: '', luc: '21:00', boi: 'Người Đếm' };
      });
      return tra(200, JSON.parse(JSON.stringify(a.db)));
    } };
  g.URL = { createObjectURL: function () { return 'blob:x'; }, revokeObjectURL: function () {} };
  g.Image = function () { var t = this; t.width = 4000; t.height = 3000; Object.defineProperty(t, 'src', { set: function () { t.onload(); } }); };
  g.FormData = function () { this.ds = []; }; g.FormData.prototype.append = function (k, v, t) { this.ds.push(t || [k, v]); };
  var tao = tl.createElement.bind(tl);
  tl.createElement = function (t) { var e = tao(t); if (t === 'canvas') { e.getContext = function () { return { drawImage: function () {} }; }; e.toBlob = function (f) { a.canh = e.width; f({}); }; } return e; };
  g.addEventListener = g.removeEventListener = function () {};
  g.window = g; vm.createContext(g); vm.runInContext(src, g);
  a.lop = function () { return tl.body.querySelector('#db-lop'); };
  a.mon = function (ma) { return a.lop().querySelector('[data-mon="' + ma + '"]'); };
  a.o = function (ma) { var n = a.mon(ma); return n ? n.querySelector('[data-o]').value : null; };
  a.kq = function (ma) { return a.mon(ma).querySelector('.db-kq').textContent; };
  a.chu = function (i) { return a.lop().querySelector(i).textContent; };
  a.go = function (ma, v) { var i = a.mon(ma).querySelector('[data-o]'); a.focus = i; i.value = v; i.dispatchEvent({ type: 'input', target: i, bubbles: true }); return i; };
  a.bam = async function (i) { a.lop().querySelector(i).click(); await nghi(); };
  a.chup = async function () { var o = a.lop().querySelector('#db-anhkhay'); o.files = Array.prototype.slice.call(arguments).map(function (n) { return n ? { name: n, size: 1, lastModified: 1 } : {}; }); o.dispatchEvent({ type: 'change', target: o }); await nghi(); };
  a.luu = function () { return a.goi.filter(function (x) { return /luu_dem$/.test(x[0]); }).length; };
  a.mo = async function () { await g.DEM_BANH.mo('D1', '2026-12-31'); await nghi(); };
  return a;
}

(async function () {
  /* Hai khay một lượt, cộng số; món nhiều cỡ thì người tự ghi; món lạ nói ra. */
  var a = nap([khay({ BA1: { kiem_tay: 3 }, BA2: { kiem_tay: 4 } }, [{ ma: 'BA3', so: 2, vi: 'co' }], [{ ten: 'Bánh <lạ>', ma: '', so: 1 }], 1), khay({ BA1: { kiem_tay: 2 } })]);
  await a.mo(); await a.chup('k1.jpg', 'k2.jpg');
  la('mỗi ảnh một lượt đọc, không gửi số nào lên', a.goi.slice(1), [1, 2].map(function (i) { return ['vagabond.dem_khay_banh.doc', { diem: 'D1', ngay: '2026-12-31', anh: '/private/files/khay' + i + '.jpg' }]; }));
  la('ảnh nén 1600 điểm, tên theo quy ước, riêng tư', [a.canh, a.tep[0]], [1600, ['KHAY-BANH-D1-2026-12-31.jpg', ['is_private', '1']]]);
  la('cộng hai khay, chỉ điền sẵn chứ không tự lưu', [a.o('BA1'), a.o('BA2'), a.luu()], ['5', '4', 0]);
  la('nhiều cỡ: ô trống, nói rõ số thấy được', [a.o('BA3'), a.kq('BA3')], ['', 'Ảnh khay thấy 2 cái, món này có nhiều cỡ. Tự ghi số.']);
  la('danh sách chỉ còn món có trên khay, món không thấy không bị ghi 0', [a.mon('BA5') === null || !a.mon('BA5'), /Từ ảnh khay 3/.test(a.chu('#db-loc'))], [true, true]);
  la('câu báo: tổng, món tự ghi, món lạ, bánh bị che', [/thấy 12 cái trên 2 khay, điền 2 món/, /1 món phải tự ghi/, /Bánh <lạ> \(1\)/, /bị che/].map(function (r) { return r.test(a.chu('#db-bao')); }), [true, true, true, true]);
  await a.chup('k1.jpg');
  la('chụp trùng đúng tệp cũ thì không cộng lần hai', [a.o('BA1'), a.goi.length, /không cộng lần hai/.test(a.chu('#db-bao'))], ['5', 3, true]);
  await a.bam('[data-bokhay="2"]');
  la('bỏ một khay thì trừ đúng khay đó', [a.o('BA1'), a.o('BA2'), a.lop().querySelectorAll('.db-kh').length], ['3', '4', 1]);
  await a.bam('[data-loc=""]');
  await a.bam('[data-luuhet]');
  la('bấm Lưu mới ghi, đúng món máy điền', JSON.parse(a.goi[a.goi.length - 1][1].dong), [{ ma: 'BA1', so: { kiem_tay: '3' } }, { ma: 'BA2', so: { kiem_tay: '4' } }]);
  a.hoi = []; await a.bam('[data-het]');
  la('ghi 0 hàng loạt chừa món ảnh khay có thấy', JSON.parse(a.goi[a.goi.length - 1][1].dong).map(function (x) { return x.ma; }), ['BA4', 'BA5']);
  a.tra = [khay({ BA1: { kiem_tay: 2 } })]; await a.chup('k3.jpg');
  la('món đã lưu: khay sau không tự cộng, có nói ra', [a.o('BA1'), /không cộng thêm: Bánh Một \(2\)/.test(a.chu('#db-bao'))], ['3', true]);

  /* Người đếm đã sửa số máy: khay sau và bỏ khay đều không đè. */
  a = nap([khay({ BA1: { kiem_tay: 3 } }), khay({ BA1: { kiem_tay: 2 } })]);
  await a.mo(); await a.chup('a.jpg'); a.go('BA1', '4'); a.focus = null; await a.chup('b.jpg');
  la('số người sửa giữ nguyên', a.o('BA1'), '4');

  /* Đang gõ đúng lúc máy trả lời: ô đang gõ không bị thay, số dở không bị lưu. */
  a = nap([khay({ BA1: { kiem_tay: 3 }, BA2: { kiem_tay: 6 } })]);
  await a.mo(); a.treo = 1; await a.chup('a.jpg');
  la('đang đọc thì khoá hai nút chụp', [a.lop().querySelector('#db-khay').disabled, a.lop().querySelector('#db-chup').disabled], [true, true]);
  var i = a.go('BA2', '1'); a.tha(); await nghi();
  la('ô đang gõ còn nguyên, món khác được điền tại chỗ', [a.mon('BA2').querySelector('[data-o]') === i, i.value, a.o('BA1'), a.luu(), a.lop().querySelector('#db-khay').disabled], [true, '1', '3', 0, false]);

  /* Máy vừa chắc vừa không chắc trên cùng món: nói rõ còn thiếu. */
  a = nap([khay({ BA1: { kiem_tay: 3 } }), khay({}, [{ ma: 'BA1', so: 2, vi: 'chua_chac' }])]);
  await a.mo(); await a.chup('a.jpg', 'b.jpg');
  la('số chưa chắc không cộng ngầm', [a.o('BA1'), /còn 2 cái chưa cộng vì máy chưa chắc/.test(a.kq('BA1'))], ['3', true]);

  /* Một ảnh hỏng không mất ảnh khác; quá nhiều ảnh thì không gọi. */
  a = nap(['Máy bận giả', khay({ BA2: { kiem_tay: 1 } })]);
  await a.mo(); await a.chup('a.jpg', 'b.jpg');
  la('ảnh hỏng báo đúng số ảnh, ảnh sau vẫn điền', [a.o('BA2'), /Ảnh 1: Máy bận giả/.test(a.chu('#db-bao'))], ['1', true]);
  a.goi = []; await a.chup('1', '2', '3', '4', '5', '6', '7');
  la('quá sáu ảnh thì dừng', a.goi, []);

  /* Đóng tấm rồi mở nơi khác: khay của lần trước không rơi vào tấm mới. */
  a = nap([khay({ BA1: { kiem_tay: 3 } })]);
  await a.mo(); a.treo = 1; await a.chup('a.jpg'); await a.bam('[data-dong]'); await a.mo(); a.tha(); await nghi();
  la('tấm mới sạch', [a.o('BA1'), a.lop().querySelectorAll('.db-kh').length, !!a.lop().querySelector('#db-khay').disabled], ['', 0, false]);
  a = nap([khay({ BA1: { kiem_tay: 3 } })]);
  await a.mo(); await a.chup('a.jpg'); await a.bam('[data-dong]'); await a.mo();
  la('đóng rồi mở lại thì không còn khay cũ', [a.o('BA1'), a.lop().querySelectorAll('.db-kh').length, /Từ ảnh khay/.test(a.chu('#db-loc'))], ['', 0, false]);
  a = nap([khay({ BA1: { kiem_tay: 3 } })]);
  await a.mo(); await a.chup('a.jpg'); await a.bam('[data-bokhay="1"]');
  la('bỏ khay duy nhất thì ô trống lại, không còn gì để lưu', [a.o('BA1'), a.kq('BA1'), !!a.lop().querySelector('[data-luuhet]')], ['', '', false]);
  a = nap([khay({ BA1: { kiem_tay: 3 } }), khay({ BA2: { kiem_tay: 2 } })]);
  await a.mo(); a.treo = 1; await a.chup('a.jpg'); var thaCu = a.tha; await a.bam('[data-dong]'); await a.mo(); a.treo = 1; await a.chup('b.jpg');
  thaCu(); await nghi();
  la('lượt đọc của tấm cũ về muộn không mở khoá nút của tấm mới', [a.lop().querySelector('#db-khay').disabled, a.o('BA1')], [true, '']);
  a = nap([]); a.db.sua = 0; await a.mo();
  la('ngày đã chốt thì không có nút chụp khay', a.lop().querySelector('#db-khay').style.display, 'none');

  la('không có lời hứa nào hỏng âm thầm', no, []);
  console.log('\nTong: ' + (dat + hong) + ' ca, dat ' + dat + ', hong ' + hong);
  process.exit(hong ? 1 : 0);
})().catch(function (e) { console.log('  HONG  ca đứt giữa chừng: ' + (e && e.stack || e)); process.exit(1); });
