/* Màn Tính tiền hai cột (máy tính, iPad ngang): gom ô Đá, Nóng; chạm ô thì vào giỏ; ghép đủ khúc.
 * Nạp cả tệp 09-tinh-tien-quay.js thật vào DOM giả. Bố cục, chỗ cuộn đo bằng cong_cu/ui_b/kich_ban_1283_pos_o_anh.cjs.
 *   node vagabond/khung/kiem_thu/hanh_vi/pos_o_anh_1296.js */
'use strict';
var fs = require('fs'), path = require('path'), vm = require('vm'), dg = require('./dom_gia.js');
var src = fs.readFileSync(path.resolve(__dirname, '..', '..', '..', 'public', 'js', 'bep', '09-tinh-tien-quay.js'), 'utf8');
var dat = 0, hong = 0;
function la(mo, a, b) { var x = JSON.stringify(a), y = JSON.stringify(b); if (x !== y) throw new Error(mo + ': được ' + x + ', cần ' + y); }
function ca(ten, ham) { try { ham(); dat++; console.log('  DAT   ' + ten); } catch (e) { hong++; console.log('  HONG  ' + ten + '\n        ' + e.stack.split('\n').slice(0, 3).join('\n        ')); } }
function may() {
  var bao = [], ve = [0], m = { document: dg.taiLieuGia(), console: console, CFGBH: {}, setTimeout: function () { return 0; }, h: function (s) { return String(s == null ? '' : s); },
    money: function (s) { return String(s || 0); }, num: String, flt0: Number, toast: function (s) { bao.push(s); }, comboKhoa: function (x) { return x; }, anhNho: function (u) { return u; },
    anhNhoThe: function () { return ''; }, anhNhoTai: function () { }, busy: function () { }, uiB: function () { return true; }, uiBSvg: function (t) { return '<i ' + t + '>'; }, innerWidth: 1440 };
  m.window = m; vm.createContext(m); vm.runInContext(require('./tim_chung.js'), m); vm.runInContext(src, m);
  Object.assign(m, { posDoc: function () { }, posQuay: { ma: 'Q1' }, posDon: { bill: 'B1', mon: [], combo: [] }, posNguonThuc: function () { return 'Tại chỗ'; }, go: function () { ve[0]++; }, scrPosQuay: function () { },
    dsItemsCache: [['D', 'Latte, Đá/Iced', 100], ['N', 'Latte, Nóng/Hot', 90], ['K', 'Bánh chưa giá', 0]].map(function (x) { return { name: x[0], item_name: x[1], standard_rate: x[2], item_group: x[0] === 'K' ? 'Bánh' : 'Cà phê' }; }) });
  return { m: m, bao: bao, ve: ve };
}
var it = function (ma, ten, x) { return Object.assign({ value: ma, label: ten, nhom: 'Cà phê', gia: 1 }, x || {}); };
var tom = function (ds) { return ds.map(function (o) { return o.goc + '=' + o.mon.map(function (m) { return m.value; }).join('+') + (o.da ? ' da:' + o.da.value : '') + (o.nong ? ' nong:' + o.nong.value : ''); }); };

ca('tách đuôi Đá, Nóng đúng khuôn tên; tên khác giữ nguyên', function () {
  var t = may().m.posTachNhiet;
  la('đuôi', ['Latte, Đá/Iced', 'Latte Đá, Đá / Iced', 'Latte, Nóng/Hot', 'Bánh Nóng', 'Trà Đá', '', null].map(function (s) { var r = t(s); return r.goc + '|' + r.nhiet; }),
    ['Latte|da', 'Latte|da', 'Latte|nong', 'Bánh Nóng|', 'Trà Đá|', '|', '|']);
});
ca('gom hai mã thành một ô hai nút, không mã nào bị giấu', function () {
  var g = may().m.posGomNhiet;
  la('đá trước hay nóng trước đều một ô', tom(g([it('N', 'Latte, Nóng/Hot'), it('D', 'Latte, Đá/Iced')])), ['Latte=N+D da:D nong:N']);
  la('hai mã cùng đá: hai ô', tom(g([it('D', 'Latte, Đá/Iced'), it('D2', 'Latte, Đá/Iced'), it('N', 'Latte, Nóng/Hot')])), ['Latte=D+N da:D nong:N', 'Latte=D2 da:D2']);
  la('khác nhóm: hai ô', g([it('D', 'Latte, Đá/Iced'), it('N', 'Latte, Nóng/Hot', { nhom: 'Trà' })]).length, 2);
  la('chưa có giá xếp cuối, thứ tự còn lại giữ nguyên', tom(g([it('X', 'X', { gia: 0 }), it('B', 'B'), it('A', 'A')])), ['B=B', 'A=A', 'X=X']);
  la('đủ mọi mã', g([it('D', 'a, Đá/Iced'), it('D2', 'a, Đá/Iced'), it('N', 'a, Nóng/Hot'), it('N2', 'a, Nóng/Hot')]).reduce(function (s, o) { return s + o.mon.length; }, 0), 4);
});
ca('chạm Nóng thì mã nóng vào giỏ đúng giá, vẽ lại một lần; món chưa có giá không vào giỏ', function () {
  var t = may(), m = t.m;
  m.posxNguon = m.posNguonMon(); var o = m.posGomNhiet(m.posxNguon.ds());
  m.posxChon(o[0].nong); m.posxChon(o[0].nong); m.posxChon(o[0].da);
  la('giỏ', m.posDon.mon.map(function (x) { return x.item_code + ':' + x.qty + ':' + x.rate; }), ['N:2:90', 'D:1:100']);
  la('vẽ', t.ve[0], 3);
  m.posxChon(o[1].mon[0]);
  la('chưa có giá', [m.posDon.mon.length, t.ve[0], t.bao.length], [2, 3, 1]);
  var html = m.posxOHtml(o[0], 0);
  la('ô ghi tổng 3, hai nút hai giá', [/posx-so">3</.test(html), /data-k="da"[^]*100[^]*data-k="nong"[^]*90/.test(html)], [true, true]);
});
ca('hai cột giữ đủ mọi khúc của màn dọc; cách trả đang chọn nằm ngoài ba cách đầu thì vẫn hiện', function () {
  var m = may().m, kh = {}, K = ['quay', 'dsBill', 'ca', 'bao', 'tam', 'nguon', 'ban', 'gio', 'tt', 'giam', 'khach', 'tong', 'pt', 'chan'];
  K.forEach(function (k) { kh[k] = '[[' + k + ']]'; });
  var pt = ['a', 'b', 'c', 'd', 'e'].map(function (v) { return { v: v }; }), x = m.posxGhep(kh, pt, 'e');
  la('mỗi khúc đúng một lần', K.filter(function (k) { return x.split('[[' + k + ']]').length !== 2; }), []);
  la('cách thứ năm', [/posx-pt gon ngoai/.test(x), /posx-pt gon"/.test(m.posxGhep(kh, pt, 'a')), /posxPtMo/.test(m.posxGhep(kh, pt.slice(0, 4), 'a'))], [true, true, false]);
});
ca('chỉ máy rộng từ 1000 điểm và giao diện mới mới ra hai cột', function () {
  var m = may().m, r = [];
  [1440, 1000, 999, 390].forEach(function (w) { m.innerWidth = w; r.push(m.posxRong()); });
  m.innerWidth = 1440; m.uiB = function () { return false; }; r.push(m.posxRong());
  la('rộng', r, [true, true, false, false, false]);
});
ca('bánh sỉ không lên quầy; món không bày sẵn chỉ ra khi gõ tên; xếp theo nhóm bán chạy; combo mượn ảnh món', function () {
  var t = may(), m = t.m;
  la('luật', [['BAWS00009', 'Bánh Basque 18', 'Bánh Wholesale', 9], ['baws1', 'x', 'Bánh nướng', 9], ['A', 'x', 'Bánh Wholesale', 9], ['A', 'Bánh dâu', 'Bánh lạnh', 9], ['A', 'Bánh dâu', 'Bánh lạnh', 0], ['A', 'x', 'Event - Catering', 9],
    ['A', 'Chọn bánh màu Đỏ, Size 12 cm', 'Topping cho món bánh', 9], ['DVBH00001', 'Phí Dịch Vụ Vận Chuyển', 'Dịch vụ Bán hàng', 9], ['DVBH9', 'Phụ thu', 'Dịch vụ Bán hàng', 9]].map(function (x) { return m.posMonAn(x[0], x[1], x[2], x[3], 1); }),
    [2, 2, 2, 0, 1, 1, 1, 0, 1]);
  la('trung thu theo tháng', [1, 6, 7, 10, 11].map(function (g) { return m.posMonAn('B', 'Bánh trung thu Dừa', 'Hộp bánh theo mùa', 9, g); }), [1, 1, 0, 0, 1]);
  m.CFGBH = { thu_tu_nhom: ['Trà', 'Bánh lạnh'] };
  m.dsItemsCache = [['S', 'Bánh sỉ', 9, 'Bánh Wholesale'], ['B', 'Bánh dâu', 9, 'Bánh lạnh', '/b.jpg'], ['V', 'Vé lớp bánh', 9, 'Dịch vụ'], ['T', 'Trà', 9, 'Trà']].map(function (x) { return { name: x[0], item_name: x[1], standard_rate: x[2], item_group: x[3], image: x[4] || '' }; });
  m.posKhoSo[m.posKhoaCombo('Q1', 'Tại chỗ')] = { luc: Date.now(), gt: [{ name: 'C1', ten: 'Combo thử', gia_combo: 5, dung_duoc: 1, dong: [{ item_code: 'T', so_luong: 1 }, { item_code: 'B', so_luong: 1 }] }] };
  var ds = m.posNguonMon().ds();
  la('thứ tự, không có bánh sỉ', ds.map(function (x) { return x.value + (x.an ? ':ẩn' : ''); }), ['@CB@C1', 'T', 'B', 'V:ẩn']);
  la('ảnh combo', ds[0].img, '/b.jpg');
  la('chip nhóm', m.posNhomBay(ds), ['Combo', 'Trà', 'Bánh lạnh']);
  m.posxDs = ds; m.posxO = m.posGomNhiet(ds); m.posxNguon = m.posNguonMon(); m.posNhomChon = '';
  var o = { value: '' }, l = {}; m.posxEl = { querySelector: function (q) { return q === '#posxTim' ? o : l; } };
  m.posxVeLuoi(); la('chưa gõ', m.posxHien.length, 3);
  o.value = 'vé lớp'; m.posxVeLuoi(); la('gõ tên thì ra', m.posxHien.map(function (i) { return m.posxO[i].mon[0].value; }), ['V']);
});
ca('bảng Chọn món trên điện thoại cùng luật: vé lớp không bày sẵn, gõ tên thì ra', function () {
  var m = may().m; m.posNhomChon = '';
  m.posSheetMon([it('A', 'Bánh dâu'), it('V', 'Vé lớp bánh', { an: 1, nhom: 'Dịch vụ' })], function () { });
  var b = m.document.body, l = b.querySelector('.shl'), o = b.querySelector('input'), co = function () { return [/Bánh dâu/.test(l.innerHTML), /Vé lớp/.test(l.innerHTML)]; };
  la('chưa gõ', co(), [true, false]); la('chip', /Dịch vụ/.test(b.querySelector('#shNhom').innerHTML), false);
  o.value = 'vé lớp'; o.oninput(); la('gõ', co(), [false, true]);
});
ca('nút Mở rộng cột hoá đơn: mặc định cỡ cũ, bấm thì rộng và nhớ trên máy, bấm lần nữa về cũ; máy cấm lưu vẫn bấm được', function () {
  var m = may().m, kho = {}, lop = {}, nut = { innerHTML: '', setAttribute: function (k, v) { at[k] = v; } }, at = {};
  m.uiBSvg = function (t) { return '[' + t + ']'; };
  var kh = { quay: '', dsBill: '', ca: '', bao: '', tam: '', nguon: '', ban: '', gio: '', tt: '', giam: '', khach: '', tong: '', pt: '', chan: '' };
  la('mặc định', [/posx-than"/.test(m.posxGhep(kh, [], '')), /id="posxTo" aria-pressed="false"[^]*\[maximize-2\]<span>Mở rộng màn</.test(m.posxGhep(kh, [], ''))], [true, true]);
  m.localStorage = { setItem: function (k, v) { kho[k] = v; } }; m.posxVeTiep = function () { };
  m.document = { querySelector: function () { return { classList: { toggle: function (c, b) { lop[c] = b; } } }; }, getElementById: function () { return nut; } };
  m.posxDoiTo(); la('bấm', [lop.to, nut.innerHTML, at['aria-pressed'], kho.vgb_posx_to, /posx-than to"/.test(m.posxGhep(kh, [], ''))], [true, '[minimize-2]<span>Thu nhỏ màn</span>', 'true', '1', true]);
  m.localStorage = { setItem: function () { throw new Error('cấm'); } };
  m.posxDoiTo(); la('bấm lại', [lop.to, nut.innerHTML], [false, '[maximize-2]<span>Mở rộng màn</span>']);
});
console.log('\n' + dat + ' ca dat, ' + hong + ' ca hong'); process.exit(hong ? 1 : 0);
