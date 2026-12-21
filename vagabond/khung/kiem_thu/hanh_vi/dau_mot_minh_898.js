/* Ca kiểm HÀNH VI v898 (anh Việt 18/12/2026 "dấu tick xanh vẫn lệch, rà hết dấu tích, dấu chéo").
 * Chạy THẬT uiBThayChu của 81-ui-b.js trên cây DOM giả tối thiểu: ký tự ✓ ✕ đứng một mình trong ô thì
 * thành biểu tượng không lề (uichu-mot) và ô được canh giữa hai chiều; ký tự đầu dòng chữ giữ lề cũ;
 * phần tử inline giữa dòng chữ không bị đổi kiểu. Hình học thật đo bằng cong_cu/ui_b/chup.cjs (lệch tâm ô).
 * Chạy:  node vagabond/khung/kiem_thu/hanh_vi/dau_mot_minh_898.js */
'use strict';
var fs = require('fs'), path = require('path'), vm = require('vm');
var GOC = path.resolve(__dirname, '..', '..', '..', '..');
var src = fs.readFileSync(path.join(GOC, 'vagabond/public/js/bep/81-ui-b.js'), 'utf8');
function Text(v) { this.nodeType = 3; this.nodeValue = v; this.previousSibling = null; }
Object.defineProperty(Text.prototype, 'textContent', { get: function () { return this.nodeValue; } });
function El(tag, display, ta, jc) {
  this.nodeType = 1; this.tagName = tag; this.children = []; this.childNodes = []; this.style = {}; this.attr = {};
  /* Kiểu đã tính như Chromium trả: ô chưa khai thì justify-content, align-items là "normal". */
  this._cs = { display: display, textAlign: ta || 'center', justifyContent: jc || 'normal', alignItems: 'normal', justifyItems: 'normal' }; this.className = '';
}
El.prototype.closest = function (sel) { return this.tagName === 'BUTTON' && /(^|, *)button/.test(sel) ? this : null; };
El.prototype.hasAttribute = function (k) { return k in this.attr; };
El.prototype.setAttribute = function (k, v) { this.attr[k] = v; };
El.prototype.replaceChild = function (frag, n) { this.childNodes = frag.nodes; };
El.prototype.insertBefore = function (x, ref) { var i = this.childNodes.indexOf(ref); this.childNodes.splice(i < 0 ? this.childNodes.length : i, 0, x); };
Object.defineProperty(El.prototype, 'firstChild', { get: function () { return this.childNodes[0] || null; } });
Object.defineProperty(El.prototype, 'textContent', { get: function () { return this.childNodes.map(function (n) { return n.textContent || ''; }).join(''); } });
Object.defineProperty(El.prototype, 'innerHTML', { set: function (v) { this._html = v; }, get: function () { return this._html || ''; } });
var g = { navigator: {}, console: console };
g.window = { getComputedStyle: function (e) { return e._cs; } };
g.document = {
  createDocumentFragment: function () { return { nodes: [], appendChild: function (n) { this.nodes.push(n); } }; },
  createElement: function (t) { var e = new El(t.toUpperCase(), 'inline'); return e; },
  createTextNode: function (v) { return new Text(v); }
};
vm.createContext(g);
vm.runInContext(src, g, { filename: '81-ui-b.js' });
function dung(mo, dk) { if (!dk) { console.error('HỎNG: ' + mo); process.exit(1); } }
function o(tag, display, chu, ta, jc) { var e = new El(tag, display, ta, jc), t = new Text(chu); t.parentNode = e; e.childNodes = [t]; return { e: e, t: t }; }
var so = 0;
function ca(ten, f) { f(); so++; }

ca('✓ một mình trong nút tròn: không lề, ô canh giữa hai chiều', function () {
  var x = o('BUTTON', 'inline-block', '✓');
  g.uiBThayChu(x.t); g.uiBCanhGiuaXong();
  var sp = x.e.childNodes[0];
  dung('thành biểu tượng', sp && /uik/.test(sp.className));
  dung('không còn lớp đầu dòng có lề phải', !/uichu-dau/.test(sp.className));
  dung('mang lớp một mình', /uichu-mot/.test(sp.className));
  dung('ô thành inline-flex', x.e.style.display === 'inline-flex');
  dung('canh giữa dọc', x.e.style.alignItems === 'center');
  dung('canh giữa ngang', x.e.style.justifyContent === 'center');
});
ca('✕ một mình có khoảng trắng hai bên trong ô khối: vẫn là một mình, ô thành flex', function () {
  var x = o('SPAN', 'block', '  ✕ ');
  g.uiBThayChu(x.t); g.uiBCanhGiuaXong();
  dung('chỉ còn biểu tượng, bỏ khoảng trắng hai bên', x.e.childNodes.length === 1);
  dung('mang lớp một mình', /uichu-mot/.test(x.e.childNodes[0].className));
  dung('ô thành flex', x.e.style.display === 'flex');
});
ca('ô đã là grid thì chỉ canh giữa, ô flex giữ kiểu', function () {
  var x = o('DIV', 'grid', '✓'); g.uiBThayChu(x.t); g.uiBCanhGiuaXong();
  dung('grid canh giữa', x.e.style.alignItems === 'center' && x.e.style.justifyItems === 'center' && !x.e.style.display);
  var y = o('DIV', 'flex', '✓'); g.uiBThayChu(y.t); g.uiBCanhGiuaXong();
  dung('flex giữ flex (không ghi lại display)', !y.e.style.display && y.e.style.alignItems === 'center');
});
ca('v923 vòng bước đã tự canh giữa bằng flex mà chữ thừa hưởng canh trái: GIỮ giữa (ảnh anh Việt 20/12)', function () {
  /* .buoc .so: display:flex;justify-content:center, text-align thừa hưởng "left" từ thẻ. Bản v898-v922 ghi
     justify-content:flex-start, dấu ✓ dạt trái 6 điểm trong vòng 32 điểm (đo site 20/12, Nguồn đối soát). */
  var x = o('SPAN', 'flex', '✓', 'left', 'center'); x.e._cs.alignItems = 'center';
  g.uiBThayChu(x.t); g.uiBCanhGiuaXong();
  dung('không ghi đè justify-content của ô đã canh giữa (' + x.e.style.justifyContent + ')', x.e.style.justifyContent === undefined);
  dung('không ghi đè align-items đã khai', x.e.style.alignItems === undefined);
  /* Ô grid đã place-items:center (dải sáu bước của danh sách Nguồn đối soát): không ghi gì. */
  var y = o('SPAN', 'inline-grid', '✓', 'left'); y.e._cs.alignItems = 'center'; y.e._cs.justifyItems = 'center';
  g.uiBThayChu(y.t); g.uiBCanhGiuaXong();
  dung('grid đã canh giữa: không ghi', Object.keys(y.e.style).length === 0);
  /* Ô flex KHAI canh trái thật (flex-start) thì cũng giữ: đó là ý tác giả. */
  var z = o('DIV', 'flex', '✓', 'center', 'flex-start'); g.uiBThayChu(z.t); g.uiBCanhGiuaXong();
  dung('giữ flex-start đã khai', z.e.style.justifyContent === undefined);
});
ca('v923 bảng quyết định uiBCachCanh (thuần)', function () {
  var C = g.uiBCachCanh;
  dung('flex + center: không ghi gì', JSON.stringify(C({ display: 'flex', justifyContent: 'center', alignItems: 'center', textAlign: 'left' })) === '{}');
  dung('flex + normal + text-align center: canh giữa', C({ display: 'flex', justifyContent: 'normal', alignItems: 'normal', textAlign: 'center' }).justifyContent === 'center');
  dung('inline-block: thành inline-flex canh theo text-align', JSON.stringify(C({ display: 'inline-block', textAlign: 'center' })) === JSON.stringify({ display: 'inline-flex', alignItems: 'center', justifyContent: 'center' }));
  dung('block canh phải: flex-end', C({ display: 'block', textAlign: 'right' }).justifyContent === 'flex-end');
  dung('inline: không ghi', JSON.stringify(C({ display: 'inline' })) === '{}');
});
ca('chữ canh trái thì dấu ở đầu trái, không kéo ra giữa', function () {
  var x = o('DIV', 'block', '✓', 'left'); g.uiBThayChu(x.t); g.uiBCanhGiuaXong();
  dung('canh trái', x.e.style.justifyContent === 'flex-start');
});
ca('dấu đầu một dòng chữ giữ lề đầu dòng, không đổi kiểu ô', function () {
  var x = o('BUTTON', 'inline-block', '✓ Đã lưu');
  g.uiBThayChu(x.t); g.uiBCanhGiuaXong();
  dung('đầu dòng có lề', /uichu-dau/.test(x.e.childNodes[0].className));
  dung('không mang lớp một mình', !/uichu-mot/.test(x.e.childNodes[0].className));
  dung('không đổi kiểu ô', !x.e.style.display);
});
ca('phần tử inline giữa dòng chữ: không đổi kiểu (không phá dòng chữ)', function () {
  var x = o('SPAN', 'inline', '✓'); g.uiBThayChu(x.t); g.uiBCanhGiuaXong();
  dung('mang lớp một mình', /uichu-mot/.test(x.e.childNodes[0].className));
  dung('không đổi kiểu', !x.e.style.display);
});
ca('dấu nhân × một mình (nút đóng, nút bỏ) thành biểu tượng x giữa ô; × giữa phép tính giữ nguyên', function () {
  var x = o('BUTTON', 'inline-block', '×'); g.uiBThayChu(x.t); g.uiBCanhGiuaXong();
  dung('thành biểu tượng một mình', x.e.childNodes.length === 1 && /uichu-mot/.test(x.e.childNodes[0].className) && /M18 6 6 18/.test(x.e.childNodes[0].innerHTML));
  dung('ô canh giữa', x.e.style.display === 'inline-flex' && x.e.style.justifyContent === 'center');
  dung('nút giữ tên đọc', x.e.attr['aria-label'] === '×');
  var y = o('SPAN', 'block', '3 × 200.000đ'); g.uiBThayChu(y.t); g.uiBCanhGiuaXong();
  dung('phép tính không đổi', y.e.childNodes.length === 1 && y.e.childNodes[0].nodeType === 3);
});
ca('v930 nút tăng giảm chỉ có + hay − thành biểu tượng plus, minus giữa nút; "-" ngoài nút và + giữa chữ giữ nguyên', function () {
  var c = o('BUTTON', 'inline-block', '+'); g.uiBThayChu(c.t); g.uiBCanhGiuaXong();
  dung('+ thành plus một mình', c.e.childNodes.length === 1 && /uichu-mot/.test(c.e.childNodes[0].className) && /M12 5v14/.test(c.e.childNodes[0].innerHTML));
  dung('nút + canh giữa', c.e.style.display === 'inline-flex' && c.e.style.justifyContent === 'center' && c.e.style.alignItems === 'center');
  var t = o('BUTTON', 'inline-block', '\u2212'); g.uiBThayChu(t.t); g.uiBCanhGiuaXong();
  dung('− thành minus', t.e.childNodes.length === 1 && /M5 12h14/.test(t.e.childNodes[0].innerHTML) && !/M12 5v14/.test(t.e.childNodes[0].innerHTML));
  var g2 = o('BUTTON', 'inline-block', '-'); g.uiBThayChu(g2.t);
  dung('- trong nút cũng thành minus', /M5 12h14/.test((g2.e.childNodes[0] || {}).innerHTML || ''));
  var s1 = o('SPAN', 'block', '-'); g.uiBThayChu(s1.t);
  dung('- trong ô số liệu (chưa chọn) giữ nguyên chữ', s1.e.childNodes.length === 1 && s1.e.childNodes[0].nodeType === 3);
  var s2 = o('BUTTON', 'inline-block', '+ Thêm món'); g.uiBThayChu(s2.t);
  dung('nút có chữ giữ nguyên', s2.e.childNodes.length === 1 && s2.e.childNodes[0].nodeType === 3);
});
ca('nút chỉ có 🗑 (máy đổi đầu nhãn .btn): không lề đầu nhãn, nút canh giữa; nút có chữ giữ lề', function () {
  var b = new El('BUTTON', 'inline-flex'), t = new Text('🗑'); t.nextSibling = null; b.childNodes = [t];
  g.uiBDauNut(b); g.uiBCanhGiuaXong();
  dung('biểu tượng mang lớp một mình', /uidau-mot/.test(b.childNodes[0].className));
  dung('bỏ chữ thừa', t.nodeValue === '');
  dung('nút canh giữa', b.style.justifyContent === 'center' && b.style.alignItems === 'center');
  var c = new El('BUTTON', 'inline-flex'), u = new Text('🗑 Xoá'); c.childNodes = [u];
  g.uiBDauNut(c); g.uiBCanhGiuaXong();
  dung('nút có chữ: giữ lề đầu nhãn', /uidau/.test(c.childNodes[0].className) && !/uidau-mot/.test(c.childNodes[0].className) && !c.style.justifyContent);
});
ca('v904 không treo màn nhiều dấu: đọc kiểu hết một lượt rồi mới ghi, không xen đọc ghi theo từng dấu', function () {
  /* Màn Hồ sơ thanh toán 18/12: mỗi dấu ✓ đọc getComputedStyle ngay sau lần ghi của dấu trước, trình
     duyệt tính lại kiểu cả trang mỗi lần, 200 dòng 16 giây. Ghi lại thứ tự đọc (R) và ghi (W). */
  var nhat = [], cu = g.window.getComputedStyle;
  g.window.getComputedStyle = function (e) { nhat.push('R'); return e._cs; };
  var ds = [];
  for (var i = 0; i < 5; i++) {
    var x = o('BUTTON', 'inline-block', '✓');
    x.e.style = new Proxy({}, { set: function (t, k, v) { nhat.push('W'); t[k] = v; return true; } });
    ds.push(x); g.uiBThayChu(x.t);
  }
  dung('chưa đọc kiểu lần nào trong lúc thay dấu', nhat.length === 0);
  g.uiBCanhGiuaXong();
  var chuoi = nhat.join('');
  dung('đọc đủ 5 lần trước mọi lần ghi (' + chuoi + ')', /^R{5}W+$/.test(chuoi));
  dung('vẫn canh giữa đủ 5 ô', ds.every(function (x) { return x.e.style.display === 'inline-flex' && x.e.style.justifyContent === 'center'; }));
  nhat.length = 0; g.uiBCanhGiuaXong();
  dung('hàng chờ đã trống sau một lượt', nhat.length === 0);
  g.window.getComputedStyle = cu;
});
ca('quyết định kiểu canh: bảng kiểu thuần', function () {
  var t = { 'inline-block': 'inline-flex', block: 'flex', flex: 'flex', 'inline-flex': 'inline-flex', grid: 'grid', inline: '', 'table-cell': '', contents: '', '': '' };
  Object.keys(t).forEach(function (k) { dung('kiểu ' + k, g.uiBKieuCanh(k) === t[k]); });
});
ca('bảng kiểu: lớp một mình không lề, không hạ chân', function () {
  dung('có luật uichu-mot', src.indexOf(".uichu.uichu-mot{vertical-align:middle;margin:0;line-height:0}") >= 0);
});
console.log(so + ' ca dat');
