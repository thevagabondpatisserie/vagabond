/* Ca kiểm HÀNH VI v1200: tấm Đếm bánh trên trang Kiểm bánh, chạy đúng khối window.DEM_BANH của
 * vagabond/trang/kiem-banh.js trên DOM giả, chỉ giả fetch. Dữ liệu giả.
 *   node vagabond/khung/kiem_thu/hanh_vi/dem_banh_1200.js */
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
async function nghi() { for (var i = 0; i < 30; i++) await new Promise(function (r) { setImmediate(r); }); }

function bang() {
  return { diem: 'SALES', ten: 'Sales', ngay: '2026-12-29', sua: 1, ly_do: [{ k: 'hong', ten: 'Hỏng, bỏ' }, { k: 'chua_ro', ten: 'Chưa rõ' }], dong: [
    { ma: 'BA1', ten: 'Bánh A', size: '12cm', hinh: '', co: 1, lo: [{ o: 'dem_sx', nhan: '', so: null }], ket: null },
    { ma: 'BA2', ten: 'Bánh A', size: '16cm', hinh: '', co: 1, lo: [{ o: 'dem_d1', nhan: 'Làm ngày 28/12', so: null }, { o: 'dem_sx', nhan: 'Làm ngày 29/12', so: null }], ket: null },
    { ma: 'BA3', ten: 'Bánh B <b>', size: '', hinh: '', co: 1, lo: [{ o: 'dem_sx', nhan: '', so: null }], ket: null },
    { ma: 'BA4', ten: 'Bánh C', size: '', hinh: '', co: 0, lo: [{ o: 'dem_sx', nhan: '', so: null }], ket: null }] };
}
var MAY = { BA1: 5, BA2: 7, BA3: 2, BA4: 0 };
function nap() {
  var tl = dg.taiLieuGia(), a = { goi: [], hoi: [], dongY: true, db: bang(), hong: '', in_: '' };
  Object.defineProperty(tl, 'activeElement', { get: function () { return a.focus || null; } });
  function tra(ma, m) {
    return Promise.resolve({ ok: ma === 200, status: ma, json: function () { return Promise.resolve(ma === 200 ? { message: m } : { _server_messages: JSON.stringify([JSON.stringify({ message: m })]) }); } });
  }
  var g = { console: console, JSON: JSON, Object: Object, Array: Array, String: String, Number: Number, Math: Math, Promise: Promise, Error: Error, RegExp: RegExp, encodeURIComponent: encodeURIComponent,
    document: tl, location: { href: '' }, setTimeout: function (f) { f(); }, confirm: function (t) { a.hoi.push(t); return a.dongY; },
    open: function () { return { document: { write: function (x) { a.in_ = x; }, close: function () {} }, focus: function () {}, print: function () { a.daIn = 1; } }; },
    fetch: function (u, o) {
      if (/upload_file$/.test(u)) { a.tep = o.body.ds; return tra(200, { file_url: '/private/files/x.jpg' }); }
      var ten = u.split('.').pop(), b = JSON.parse(o.body);
      a.goi.push([ten, b]);
      if (a.treo && ten === 'luu_dem') return new Promise(function (ok) { a.tha = function (loi) { a.treo = 0; ok(loi ? { ok: false, status: 417, json: function () { return Promise.resolve({ _server_messages: JSON.stringify([JSON.stringify({ message: loi })]) }); } } : { ok: true, status: 200, json: function () { return Promise.resolve({ message: Object.assign(JSON.parse(JSON.stringify(a.db)), { hoi: a.hoiTreo || [] }) }); } }); }; });
      if (a.hong && ten === 'luu_dem') return tra(417, a.hong);
      var hoi = [];
      if (ten === 'luu_dem') JSON.parse(b.dong).forEach(function (x) {
        var d = a.db.dong.filter(function (y) { return y.ma === x.ma; })[0], t = 0;
        if (a.lech && a.lech[x.ma] && !x.chac) return hoi.push({ ma: x.ma, ten: d.ten, dem: Number(x.so[d.lo[0].o]) });
        d.lo.forEach(function (l) { l.so = x.so ? Number(x.so[l.o]) : null; t += l.so || 0; });
        d.ket = x.so ? { dem: t, may: MAY[x.ma], lech: t - MAY[x.ma], sau: 0, ly_do: '', luc: '20:15', boi: 'Người Đếm' } : null;
      });
      if (ten === 'luu_ly_do') a.db.dong.filter(function (y) { return y.ma === b.ma_hang; })[0].ket.ly_do = b.ly_do;
      if (ten === 'doc_phieu') return tra(200, { so: { BA1: { dem_sx: 1 }, BA2: { dem_d1: 3 }, BA3: { dem_sx: 2 } }, la: [{ ten: 'Bánh <lạ>', so: 2 }] });
      if (ten === 'cho_lech') return tra(200, { ds: [{ chu: 'Đơn <chưa> giao', don: [{ ma: 'W1', ngay: '2026-12-29' }] }] });
      return tra(200, Object.assign(JSON.parse(JSON.stringify(a.db)), { hoi: hoi }));
    } };
  /* Ảnh giả: nén xong là một tệp. */
  g.URL = { createObjectURL: function () { return 'blob:x'; }, revokeObjectURL: function () {} };
  g.Image = function () { var t = this; t.width = 4000; t.height = 3000; Object.defineProperty(t, 'src', { set: function () { t.onload(); } }); };
  g.FormData = function () { this.ds = []; }; g.FormData.prototype.append = function (k, v, t) { this.ds.push(t || [k, v]); };
  var taoCu = tl.createElement.bind(tl);
  tl.createElement = function (t) { var e = taoCu(t); if (t === 'canvas') { e.getContext = function () { return { drawImage: function () {} }; }; e.toBlob = function (f) { a.canh = [e.width, e.height]; f({}); }; } return e; };
  g.addEventListener = function (t, f) { a.nghe = f; }; g.removeEventListener = function () { a.nghe = null; };
  g.window = g; vm.createContext(g); vm.runInContext(src, g);
  a.g = g; a.tl = tl;
  a.lop = function () { return tl.body.querySelector('#db-lop'); };
  a.mon = function (ma) { return a.lop().querySelector('[data-mon="' + ma + '"]'); };
  a.go = function (ma, o, v) { var i = a.mon(ma).querySelector('[data-o="' + o + '"]'); a.focus = i; i.value = v; i.dispatchEvent({ type: 'input', target: i, bubbles: true }); return i; };
  a.roi = async function (i) { a.focus = null; i.dispatchEvent({ type: 'focusout', target: i, bubbles: true }); await nghi(); };
  a.bam = async function (n) { n.click(); await nghi(); };
  a.ghi = function () { var x = a.goi.filter(function (y) { return y[0] === 'luu_dem'; }).map(function (y) { return JSON.parse(y[1].dong); }); a.goi = []; return x; };
  a.kq = function (ma) { return a.mon(ma).querySelector('.db-kq').textContent; };
  return a;
}

(async function () {
  var a = nap();
  await a.g.DEM_BANH.mo('SALES', '2026-12-29'); await nghi();
  la('mở đúng nơi, đúng ngày', a.goi[0], ['phieu_dem', { diem: 'SALES', ngay: '2026-12-29' }]);
  la('chưa đếm thì không có kết quả nào', ['BA1', 'BA2', 'BA3'].map(a.kq), ['', '', '']);
  la('tên món có ký hiệu lạ vẫn an toàn', a.mon('BA3').querySelectorAll('b').length, 1);
  la('món không có số hôm nay nằm trong phần gập', !!a.mon('BA4').closest('details'), true);
  a.goi = [];

  var i = a.go('BA1', 'dem_sx', '4');
  la('đang gõ chưa lưu', a.ghi(), []);
  await a.roi(i);
  la('rời ô là lưu đúng món', a.ghi(), [[{ ma: 'BA1', so: { dem_sx: '4' } }]]);
  la('lưu xong mới hiện số máy và lệch', [/Thiếu 1/.test(a.kq('BA1')), /máy 5, đếm 4/.test(a.kq('BA1'))], [true, true]);
  la('ô đếm không bị thay khi có kết quả', a.mon('BA1').querySelector('[data-o]') === i, true);

  i = a.go('BA2', 'dem_d1', '3'); await a.roi(i);
  la('nhiều ngày làm: thiếu một ô thì chưa lưu', a.ghi(), []);
  i = a.go('BA2', 'dem_sx', '4'); await a.roi(i);
  la('đủ các ngày làm thì lưu một lần', a.ghi(), [[{ ma: 'BA2', so: { dem_d1: '3', dem_sx: '4' } }]]);
  la('khớp thì nói khớp', /Khớp/.test(a.kq('BA2')), true);

  a.hong = 'Mất mạng giả'; i = a.go('BA3', 'dem_sx', '2'); await a.roi(i);
  la('lưu hỏng: báo trên đúng món, số vừa gõ còn nguyên', [/Chưa lưu\. Mất mạng giả/.test(a.kq('BA3')), i.value], [true, '2']);
  a.hong = ''; a.goi = [];
  await a.bam(a.lop().querySelector('[data-luuhet]'));
  la('bấm Lưu món còn chờ', a.ghi(), [[{ ma: 'BA3', so: { dem_sx: '2' } }]]);

  i = a.go('BA1', 'dem_sx', '4x'); la('chữ lẫn trong ô số bị bỏ', i.value, '4');
  await a.roi(i); la('gõ lại đúng số cũ thì không lưu thêm', a.ghi(), []);
  i = a.go('BA1', 'dem_sx', ''); await a.roi(i);
  la('xoá trắng là bỏ lần đếm', [a.ghi(), a.kq('BA1')], [[[{ ma: 'BA1', so: null }]], '']);

  a.dongY = false; await a.bam(a.lop().querySelector('[data-het]'));
  la('không đồng ý thì không ghi 0', [a.hoi.length, a.ghi()], [1, []]);
  a.dongY = true; await a.bam(a.lop().querySelector('[data-het]'));
  la('ghi 0 chỉ cho món chưa đếm, có số hôm nay', a.ghi(), [[{ ma: 'BA1', so: { dem_sx: 0 } }]]);

  la('lệch: hàng nút lý do chỉ sổ khi bấm Chọn lý do', [!!a.mon('BA1').querySelector('[data-lydo]'), a.mon('BA1').querySelector('[data-molydo]').textContent], [false, 'Chọn lý do']);
  await a.bam(a.mon('BA1').querySelector('[data-molydo]'));
  await a.bam(a.mon('BA1').querySelector('[data-cho]'));
  var o = a.mon('BA1').querySelector('.db-cho'), l = o.querySelector('a');
  la('chỗ lệch có đường dẫn tới đúng đơn', l.getAttribute('href').replace(/&amp;/g, '&'), '/quan-ly-don-hang-dat-truoc?mo=W1&ngay=2026-12-29');
  a.goi = []; await a.bam(a.mon('BA1').querySelector('[data-lydo="chua_ro"]'));
  la('ghi lý do đúng món', a.goi, [['luu_ly_do', { diem: 'SALES', ngay: '2026-12-29', ma_hang: 'BA1', ly_do: 'chua_ro' }]]);

  await a.bam(a.lop().querySelector('#db-in'));
  la('phiếu in: tên món an toàn, không có số máy, số đếm nào', [/Bánh B &lt;b&gt;/.test(a.in_), /Máy|máy|>5<|>7</.test(a.in_), /BA4/.test(a.in_), a.daIn], [true, false, false, 1]);
  la('phiếu in có đủ dòng từng ngày làm và năm dòng trống', (a.in_.match(/<tr>/g) || []).length, 1 + 4 + 5);

  /* Máy đọc ảnh: chỉ điền sẵn, món đã đếm giữ nguyên. */
  a = nap(); a.db.dong[0].lo[0].so = 5; a.db.dong[0].ket = { dem: 5, may: 5, lech: 0, sau: 0, ly_do: '', luc: '20:00', boi: '' };
  await a.g.DEM_BANH.mo('SALES', '2026-12-29', 'BA3'); await nghi();
  la('mở đúng món thì con trỏ nằm ở ô của món đó', a.mon('BA3').querySelector('[data-o]')._daFocus, true);
  /* v1249: mở từ ô của một món thì chỉ hiện đúng món đó, có đường sang món kế và về cả danh sách. */
  var dsMon = function () { return a.lop().querySelectorAll('[data-mon]').map(function (n) { return n.getAttribute('data-mon'); }); };
  la('mở từ một món: chỉ có món đó, không có nút ghi 0 hàng loạt', [dsMon(), !!a.lop().querySelector('[data-het]')], [['BA3'], false]);
  await a.bam(a.lop().querySelector('[data-ke]'));
  la('Đếm tiếp: món chưa đếm kế tiếp, vòng lại từ đầu, bỏ qua món đã đếm', dsMon(), ['BA2']);
  await a.bam(a.lop().querySelector('[data-tatca]'));
  la('Xem cả danh sách: đủ món, món vừa đếm được tô nền', [dsMon(), a.mon('BA2').className], [['BA1', 'BA2', 'BA3', 'BA4'], 'db-mon dang']);
  /* Safari iPhone: bấm nút khi ô vừa gõ còn con trỏ, trình duyệt không báo rời ô (Codex, PR 1282). */
  var a0 = a;
  for (var nut of [['[data-ke]', 'BA2'], ['[data-tatca]', 'BA1'], ['[data-dong]', null]]) {
    a = nap(); await a.g.DEM_BANH.mo('SALES', '2026-12-29', 'BA1'); await nghi(); a.goi = [];
    a.go('BA1', 'dem_sx', '4'); await a.bam(a.lop().querySelector(nut[0]));
    la('ô còn con trỏ, bấm ' + nut[0] + ': số được lưu một lần rồi mới chuyển', [a.ghi(), a.lop() ? dsMon()[0] : null, a.hoi.length], [[[{ ma: 'BA1', so: { dem_sx: '4' } }]], nut[1], 0]);
  }
  a = a0;
  a.goi = []; i = a.go('BA3', 'dem_sx', '8'); a.focus = null;
  var oAnh = a.lop().querySelector('#db-anh'); oAnh.files = [{}]; oAnh.dispatchEvent({ type: 'change', target: oAnh }); await nghi();
  la('ảnh nén xuống 2000 điểm, tên tệp theo quy ước, để riêng tư', [a.canh, a.tep], [[2000, 1500], ['PHIEU-DEM-SALES-2026-12-29.jpg', ['is_private', '1']]]);
  la('máy đọc ảnh: món đã đếm và món đang gõ giữ nguyên, món thiếu ngày làm chưa lưu được, không tự ghi gì', [a.mon('BA1').querySelector('[data-o]').value, a.mon('BA3').querySelector('[data-o]').value,
    a.mon('BA2').querySelector('[data-o]').value, /Lưu 1 món/.test(a.lop().querySelector('#db-day').textContent), a.goi.filter(function (x) { return x[0] === 'luu_dem'; }).length], ['5', '8', '3', true, 0]);
  la('dòng viết thêm được nói ra', /Bánh <lạ> \(2\)/.test(a.lop().querySelector('#db-bao').textContent), true);
  a.goi = [];
  i = a.go('BA3', 'dem_sx', '9'); a.focus = null; a.dongY = false; await a.bam(a.lop().querySelector('[data-dong]'));
  la('đóng khi còn số chưa lưu thì hỏi', [a.hoi.length, !!a.lop()], [1, true]);
  var xong = 0;
  await a.roi(i); i = a.go('BA2', 'dem_sx', '4'); await a.roi(i); await a.bam(a.lop().querySelector('[data-dong]'));
  la('đã lưu rồi thì đóng ngay', !!a.lop(), false);

  /* Đóng sớm: mới gõ một ngày làm, đang gửi, mạng lỗi. */
  a = nap(); await a.g.DEM_BANH.mo('SALES', '2026-12-29'); await nghi();
  var dongNut = function () { return a.lop().querySelector('[data-dong]'); }, chan = function () { var e = { preventDefault: function () { this.co = 1; } }; if (a.nghe) a.nghe(e); return !!e.co; };
  la('chưa gõ gì thì rời trang không bị hỏi', chan(), false);
  i = a.go('BA2', 'dem_d1', '3'); await a.roi(i); a.dongY = false; await a.bam(dongNut());
  la('mới gõ một trong hai ngày làm: đóng thì hỏi, rời trang cũng hỏi', [a.hoi.length, !!a.lop(), chan()], [1, true, true]);
  i = a.go('BA2', 'dem_sx', '4'); a.treo = 1; a.hoi = []; await a.roi(i); await a.bam(dongNut());
  la('đang gửi thì tấm ở lại chờ, không hỏi', [a.hoi.length, !!a.lop(), /Đang lưu/.test(a.lop().querySelector('#db-bao').textContent)], [0, true, true]);
  a.tha('Mất mạng giả'); await nghi();
  la('gửi hỏng: tấm còn mở, số còn nguyên, có câu báo', [!!a.lop(), i.value, /Chưa lưu\. Mất mạng giả/.test(a.kq('BA2')), a.hoi.length], [true, '4', true, 0]);
  a.treo = 1; a.bam(a.lop().querySelector('[data-luuhet]')); await nghi(); await a.bam(dongNut()); a.tha(''); await nghi();
  la('gửi được thì tự đóng', !!a.lop(), false);

  /* Lý do lệch bấm lúc số còn đang gửi, rồi đóng hẳn và mở điểm khác. */
  a = nap(); a.db.dong[0].lo[0].so = 4; a.db.dong[0].ket = { dem: 4, may: 5, lech: -1, sau: 0, ly_do: '', luc: '20:00', boi: '' };
  await a.g.DEM_BANH.mo('SALES', '2026-12-29'); await nghi();
  a.treo = 1; i = a.go('BA1', 'dem_sx', '3'); await a.roi(i); a.goi = [];
  await a.bam(a.mon('BA1').querySelector('[data-molydo]')); await a.bam(a.mon('BA1').querySelector('[data-lydo="hong"]')); await a.bam(dongNut()); await a.bam(dongNut());
  la('bấm Đóng lần hai trong lúc gửi thì hỏi rồi đóng', [a.hoi.length, !!a.lop()], [1, false]);
  a.db.diem = 'D1'; a.db.ten = 'District 1';
  await a.g.DEM_BANH.mo('D1', '2026-12-28'); await nghi();
  var truoc = a.lop().querySelector('#db-tieu').textContent; a.db.ten = 'Câu trả lời cũ'; a.db.dong[0].ket.ly_do = ''; a.tha(''); await nghi(); await a.bam(a.mon('BA1').querySelector('[data-molydo]'));
  var ly = a.goi.filter(function (x) { return x[0] === 'luu_ly_do'; }).map(function (x) { return [x[1].diem, x[1].ngay, x[1].ly_do]; });
  la('lý do vẫn ghi đúng điểm, đúng ngày lúc bấm', ly, [['SALES', '2026-12-29', 'hong']]);
  la('câu trả lời của tấm cũ không thay tấm mới', [a.lop().querySelector('#db-tieu').textContent, a.mon('BA1').querySelector('[data-lydo="hong"]').getAttribute('aria-pressed')], [truoc, 'false']);

  /* v1270, v1368: bánh mùa đếm lần đầu là số bắt đầu, không so; số lưu cũ chưa được tính thì nói đếm lại, không có nút nhận nào. */
  var ketMua = function (k) { return Object.assign({ dem: 0, may: 0, lech: 0, sau: 0, ly_do: '', luc: '20:00', boi: '', cho: 0, con_ban: 0 }, k); };
  a = nap(); a.db.dong[0].lo[0].so = 0; a.db.dong[0].ket = ketMua({ dau: 1 }); a.db.dong[2].lo[0].so = 0; a.db.dong[2].ket = ketMua({ may: 400, lech: -400, cho: 1, con_ban: null });
  await a.g.DEM_BANH.mo('SALES', '2026-12-29'); await nghi();
  la('lần đầu', [/Khớp/.test(a.kq('BA1')), /Đếm được 0/.test(a.kq('BA1')), !!a.mon('BA1').querySelector('.db-kq').querySelector('button')], [false, true, false]);
  la('số cũ chưa được tính', [/chưa được tính. Đếm lại/.test(a.kq('BA3')), /400/.test(a.kq('BA3')), !!a.mon('BA3').querySelector('.db-kq').querySelector('button')], [true, false, false]);
  a.goi = []; await a.roi(a.go('BA3', 'dem_sx', '0'));
  la('đếm lại ra đúng số cũ vẫn phải gửi', a.ghi().length, 1);

  /* v1368: lệch hẳn thì hỏi chính người đếm một câu, không nói số máy; đáp đúng là gửi lại kèm chac. */
  for (var dung of [true, false]) {
    a = nap(); a.lech = { BA1: 1 }; a.dongY = dung;
    await a.g.DEM_BANH.mo('SALES', '2026-12-29'); await nghi(); a.goi = [];
    await a.roi(a.go('BA1', 'dem_sx', '0'));
    la('hỏi một câu, ' + dung, [a.hoi.length, /Bánh A: đếm được 0 cái/.test(a.hoi[0]), /máy|5/.test(a.hoi[0])], [1, true, false]);
    la('gửi, ' + dung, a.ghi(), dung ? [[{ ma: 'BA1', so: { dem_sx: '0' } }], [{ ma: 'BA1', so: { dem_sx: '0' }, chac: 1 }]] : [[{ ma: 'BA1', so: { dem_sx: '0' } }]]);
    la('kết quả, ' + dung, [/máy 5, đếm 0/.test(a.kq('BA1')), /Chưa lưu. Đếm lại món này/.test(a.kq('BA1')), String(a.mon('BA1').querySelector('[data-o]').value)], [dung, !dung, '0']);
    if (dung) continue;
    a.lech = {}; await a.roi(a.go('BA1', 'dem_sx', '4'));
    la('đếm lại số khác thì lưu, hết câu nhắc', [/máy 5, đếm 4/.test(a.kq('BA1')), /Chưa lưu/.test(a.kq('BA1'))], [true, false]);
  }
  /* Tối 02/01/2027 cả danh sách bị ghi 0 trong một phút: nút ghi 0 hàng loạt chỉ mời khi đã đếm, kê tên món, không gồm bánh mùa. */
  a = nap(); a.db.dong[2].mua = 1; await a.g.DEM_BANH.mo('SALES', '2026-12-29'); await nghi(); a.goi = [];
  la('chưa đếm món nào: KHÔNG có nút ghi 0 hàng loạt', !!a.lop().querySelector('[data-het]'), false);
  la('bánh mùa đứng nhóm riêng, sau bánh trong tủ', a.lop().querySelectorAll('.db-nhom').map(function (n) { return n.textContent; }), ['Bánh trong tủ 2 món', 'Bánh mùa 1 món, gồm kho và bếp, không tính quầy']);
  await a.bam(a.mon('BA2').querySelector('[data-hetmon]'));
  la('nút Hết: một chạm ghi 0 đủ mọi ngày làm, đúng một món, không hỏi', [a.ghi(), a.hoi.length, /Thiếu 7/.test(a.kq('BA2'))], [[[{ ma: 'BA2', so: { dem_d1: 0, dem_sx: 0 } }]], 0, true]);
  la('tiến độ đếm', /1\D+3/.test(a.lop().querySelector('#db-tien').textContent), true);
  await a.bam(a.lop().querySelector('[data-het]'));
  la('ghi 0 hàng loạt: kê tên món, KHÔNG gồm bánh mùa', [a.ghi(), /- Bánh A/.test(a.hoi[0]), /Bánh B/.test(a.hoi[0]), a.kq('BA3')], [[[{ ma: 'BA1', so: { dem_sx: 0 } }]], true, false, '']);
  la('chỉ còn bánh mùa: hết nút ghi 0 hàng loạt', !!a.lop().querySelector('[data-het]'), false);
  /* Codex #1516: số 0 của nút Hết, nút ghi 0 hàng loạt không được mất khi lưu hỏng. */
  var oSo = function (ma) { return a.mon(ma).querySelectorAll('[data-o]').map(function (n) { return n.value; }); };
  a = nap(); await a.g.DEM_BANH.mo('SALES', '2026-12-29'); await nghi(); a.hong = 'Mất mạng giả';
  await a.bam(a.mon('BA2').querySelector('[data-hetmon]'));
  la('Hết mà mất mạng: ô còn 0, có câu báo, có nút Lưu', [oSo('BA2'), /Mất mạng giả/.test(a.kq('BA2')), !!a.lop().querySelector('[data-luuhet]')], [['0', '0'], true, true]);
  a.dongY = false; await a.bam(a.lop().querySelector('[data-dong]'));
  la('đóng lúc số 0 chưa lưu thì hỏi', [a.hoi.length, !!a.lop()], [1, true]);
  a.hong = ''; a.goi = []; a.dongY = true; await a.bam(a.lop().querySelector('[data-luuhet]'));
  la('bấm Lưu thì số 0 vào sổ', [a.ghi(), !!a.lop().querySelector('[data-luuhet]')], [[[{ ma: 'BA2', so: { dem_d1: '0', dem_sx: '0' } }]], false]);
  a.hong = 'Mất mạng giả'; await a.bam(a.lop().querySelector('[data-het]'));
  la('ghi 0 hàng loạt mà mất mạng: mọi ô còn 0, còn nút Lưu', [oSo('BA1'), oSo('BA3'), a.lop().querySelector('[data-luuhet]').textContent], [['0'], ['0'], 'Lưu 2 món']);
  a = nap(); a.db.dong[2].mua = 1; await a.g.DEM_BANH.mo('SALES', '2026-12-29', 'BA3'); await nghi();
  la('mở riêng một bánh mùa: vẫn dặn đếm ở đâu', /Đếm cả ở kho và bếp, không tính bánh ở quầy/.test(a.mon('BA3').textContent), true);
  await a.bam(a.lop().querySelector('[data-ke]'));
  la('bánh trong tủ thì không có lời dặn đó', /kho và bếp/.test(a.lop().querySelector('#db-ds').textContent), false);
  a = nap(); a.lech = { BA1: 1 }; await a.g.DEM_BANH.mo('SALES', '2026-12-29'); await nghi();
  await a.roi(a.go('BA3', 'dem_sx', '2')); a.goi = [];
  await a.bam(a.lop().querySelector('[data-het]'));
  la('ghi 0 hàng loạt: món thường vào luôn, món lệch hẳn vẫn phải hỏi', [a.hoi.length, a.ghi().map(function (x) { return x.length; }), a.kq('BA1') !== ''], [2, [2, 1], true]);
  a = nap(); a.db.dong[2].mua = 1; a.db.dong[2].lo[0].so = 2; a.db.dong[2].ket = ketMua({ dem: 2, may: 2, con_ban: -1 }); await a.g.DEM_BANH.mo('SALES', '2026-12-29'); await nghi();
  la('đơn nhận lố thì nói bằng lời, không ghi số âm', [/đơn đã nhận nhiều hơn số đếm 1 cái/.test(a.kq('BA3')), /-1/.test(a.kq('BA3'))], [true, false]);
  a = nap(); a.lech = { BA1: 1 }; a.dongY = false; await a.g.DEM_BANH.mo('SALES', '2026-12-29'); await nghi();
  a.treo = 1; await a.roi(a.go('BA1', 'dem_sx', '0')); a.go('BA1', 'dem_sx', '3'); a.hoiTreo = [{ ma: 'BA1', ten: 'Bánh A', dem: 0 }]; a.tha(''); await nghi();
  la('đang hỏi mà đã gõ số khác thì thôi hỏi, giữ số mới', [a.hoi.length, a.mon('BA1').querySelector('[data-o]').value], [0, '3']);

  la('không có lời hứa nào hỏng âm thầm', no, []);
  console.log('\nTong: ' + (dat + hong) + ' ca, dat ' + dat + ', hong ' + hong);
  process.exit(hong ? 1 : 0);
})().catch(function (e) { console.log('  HONG  ca đứt giữa chừng: ' + (e && e.stack || e)); process.exit(1); });
