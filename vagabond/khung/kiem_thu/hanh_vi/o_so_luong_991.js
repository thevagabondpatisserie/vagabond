/* v991 (anh Việt 23/12/2026: "sao số mà không có dấu thập phân"): ô số lượng tự chấm hàng
 * nghìn khi gõ, dấu phẩy là số lẻ. Nạp nguyên 00-nen.js, bắn đúng sự kiện input của app.
 * Chỗ dễ sai: "24.000" đọc thành 24, "7.5" gõ trên bàn phím tiếng Anh thành 75.
 */
'use strict';
var fs = require('fs'), path = require('path'), vm = require('vm'), assert = require('assert');
var BEP = path.resolve(__dirname, '../../../public/js/bep');
var NEN = fs.readFileSync(path.join(BEP, '00-nen.js'), 'utf8'), GOM = fs.readFileSync(path.join(BEP, '70-gom-mua.js'), 'utf8');
function khoi(a, b) { var i = NEN.indexOf(a), j = NEN.indexOf(b, i); assert(i >= 0 && j > i, a); return NEN.slice(i, j); }
var nghe = [], g = { document: { addEventListener: function (l, f) { if (l === 'input') nghe.push(f); } } };
vm.createContext(g);
vm.runInContext(khoi('function soTien(', 'function today('), g);
assert.strictEqual(nghe.length, 1);

function o(gia, kieu) {
  return { value: gia || '', defaultValue: gia || '', selectionStart: (gia || '').length, kieu: kieu || '1',
    getAttribute: function (k) { return k === 'data-sl' ? this.kieu : null; }, setSelectionRange: function (a) { this.selectionStart = a; } };
}
function ban(e, loai) { nghe[0]({ target: e, inputType: loai }); return e; }
function go(e, chu) {
  chu.split('').forEach(function (c) {
    var v = e.selectionStart; e.value = e.value.slice(0, v) + c + e.value.slice(v); e.selectionStart = v + 1; ban(e, 'insertText');
  });
  return e;
}
function xoa(e) { var v = e.selectionStart; e.value = e.value.slice(0, v - 1) + e.value.slice(v); e.selectionStart = v - 1; return ban(e, 'deleteContentBackward'); }
function dan(chu, cu) { var e = o(cu); e.value = chu; e.selectionStart = chu.length; return ban(e, 'insertFromPaste').value; }

/* Vẽ và đọc. */
[[24000, '24.000'], [1234567.5, '1.234.567,5'], [7.5, '7,5'], [0, '0'], [999, '999'], [0.0004, '0'], [null, ''], ['', ''], [NaN, '']]
  .forEach(function (x) { assert.strictEqual(g.slChuoi(x[0]), x[1], String(x[0])); });
[['24.000', 24000], ['1.234.567,5', 1234567.5], ['24000', 24000], ['7,5', 7.5], ['7.5', 7.5], ['0.500', 0.5], ['0', 0], ['7,', 7], ['1 200', 1200]]
  .forEach(function (x) { assert.strictEqual(g.slDoc(x[0]), x[1], x[0]); });
['-3', 'abc', '1e5', '1,2,3', ',', '1.2.3'].forEach(function (x) { assert(isNaN(g.slDoc(x)), x); });
assert.strictEqual(g.slDoc(' '), null);

/* Gõ từng phím, xoá, sửa giữa số. */
assert.strictEqual(go(o(), '24000').value, '24.000');
assert.strictEqual(go(o(), '1234567,25').value, '1.234.567,25');
assert.strictEqual(go(o(), '7.5').value, '7,5', 'bàn phím chỉ có dấu chấm');
assert.strictEqual(go(o(), '1000.5').value, '1.000,5');
assert.strictEqual(go(o(), '0,05').value, '0,05');
assert.strictEqual(xoa(o('24.000')).value, '2.400');
var e = o('24.000'); e.selectionStart = 1; go(e, '9');
assert.strictEqual(e.value, '294.000'); assert.strictEqual(e.selectionStart, 2, 'con trỏ đứng sau số vừa gõ');
e = o('1.234'); e.selectionStart = 3; assert.strictEqual(xoa(e).value, '134'); assert.strictEqual(e.selectionStart, 1);
/* Dán cả cụm, kể cả đè lên số dài hơn. */
assert.strictEqual(dan('24.000'), '24.000'); assert.strictEqual(dan('7.5', '24.000'), '7,5'); assert.strictEqual(dan('1234,5'), '1.234,5');
/* Ô số nguyên bỏ số lẻ; chữ lạ để nguyên cho màn báo đỏ. */
assert.strictEqual(go(o('', 'nguyen'), '1300').value, '1.300');
assert.strictEqual(go(o(), 'abc').value, 'abc');
/* Mọi ô số lượng của Gom yêu cầu mua và Kế hoạch mua hàng đều khai, không ô nào tự đọc số. */
var oSo = GOM.match(/<input class="tin[^>]*inputmode="(?:decimal|numeric)"[^\n]*\n[^\n]*/g);
assert.strictEqual(oSo.length, 7);
oSo.forEach(function (x) { assert(/data-sl="(1|nguyen)" value="' \+[\s\S]*slChuoi\(/.test(x), x); });
console.log('OK');
