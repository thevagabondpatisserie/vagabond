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
function El(tag, display, ta) {
  this.nodeType = 1; this.tagName = tag; this.children = []; this.childNodes = []; this.style = {}; this.attr = {};
  this._cs = { display: display, textAlign: ta || 'center' }; this.className = '';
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
function o(tag, display, chu, ta) { var e = new El(tag, display, ta), t = new Text(chu); t.parentNode = e; e.childNodes = [t]; return { e: e, t: t }; }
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
  dung('grid canh giữa', x.e.style.placeItems === 'center' && !x.e.style.display);
  var y = o('DIV', 'flex', '✓'); g.uiBThayChu(y.t); g.uiBCanhGiuaXong();
  dung('flex giữ flex', y.e.style.display === 'flex' && y.e.style.alignItems === 'center');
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
