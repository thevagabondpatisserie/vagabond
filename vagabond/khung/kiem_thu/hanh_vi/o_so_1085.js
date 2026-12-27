/* v1087 (anh Việt 27/12/2026): mọi ô số có dấu ngăn cách, làm ở lõi. Chạy THẬT khối ô số của 00-nen.js.
 * Người dùng thấy "26.500"; mã của màn đọc và gán o.value vẫn là số thường, nên không sai nghìn lần.
 */
'use strict';
var fs = require('fs'), path = require('path'), vm = require('vm'), assert = require('assert');
var NEN = fs.readFileSync(path.resolve(__dirname, '../../../public/js/bep/00-nen.js'), 'utf8');
var tu = NEN.indexOf('function soTien('), den = NEN.indexOf('function today(', tu);
assert(tu > 0 && den > tu);

function HTMLInputElement() {}
Object.defineProperty(HTMLInputElement.prototype, 'value', { configurable: true,
  get: function () { return this._v; }, set: function (v) { this._v = String(v); this.selectionStart = this._v.length; } });
HTMLInputElement.prototype.getAttribute = function (k) { return k in this.tt ? this.tt[k] : null; };
HTMLInputElement.prototype.setAttribute = function (k, v) { this.tt[k] = String(v); };
HTMLInputElement.prototype.setSelectionRange = function (a) { this.selectionStart = a; };
HTMLInputElement.prototype.querySelectorAll = function () { return []; };

var nghe = [], theoDoi = null, tl = { activeElement: null, addEventListener: function (l, f) { if (l === 'input') nghe.push(f); },
  documentElement: { nodeType: 1, tagName: 'HTML', querySelectorAll: function () { return []; } } };
function MutationObserver(f) { theoDoi = f; }
MutationObserver.prototype.observe = function () {};
var g = { document: tl, HTMLInputElement: HTMLInputElement, MutationObserver: MutationObserver };
vm.createContext(g);
vm.runInContext(NEN.slice(tu, den), g);
assert.strictEqual(nghe.length, 1);

/* Ô vào trang: đi đúng đường máy theo dõi trang. */
function o(gia, tt) {
  var e = new HTMLInputElement();
  e.nodeType = 1; e.tagName = 'INPUT'; e.tt = tt || { 'data-oso': '1' }; e.type = e.tt.type || 'text'; e._v = String(gia == null ? '' : gia);
  e.selectionStart = e._v.length;
  theoDoi([{ addedNodes: [e] }]);
  tl.activeElement = e;
  return e;
}
var TIEN = { 'data-oso': 'tien' };
function ban(e, loai) { nghe[0]({ target: e, inputType: loai }); return e; }
function go(e, chu) { chu.split('').forEach(function (c) { var v = e.selectionStart; e._v = e._v.slice(0, v) + c + e._v.slice(v); e.selectionStart = v + 1; ban(e, 'insertText'); }); return e; }
function xoa(e) { var v = e.selectionStart; e._v = e._v.slice(0, v - 1) + e._v.slice(v); e.selectionStart = v - 1; return ban(e, 'deleteContentBackward'); }
function dan(chu, tt) { var e = o('', tt); e._v = chu; e.selectionStart = chu.length; return ban(e, 'insertFromPaste'); }
function la(e, hien, so, vi) { assert.deepStrictEqual([e._v, e.value], [hien, so], vi || hien); }

/* Vẽ lần đầu: người dùng thấy dấu ngăn cách, mã đọc số thường. */
la(o(26500), '26.500', '26500', 'ảnh anh Việt ghim: ô giá ghi 26500');
la(o(7.125), '7,125', '7.125', '7,125 kg không được thành 7125');
la(o('1234567.5'), '1.234.567,5', '1234567.5');
la(o(-1500), '-1.500', '-1500');
la(o(0), '0', '0', 'số 0 là số, không được để trống');
la(o(''), '', '');
la(o('7,5'), '7,5', '7.5');
la(o('100000.0'), '100.000', '100000');
la(o('26.500', TIEN), '26.500', '26500', 'ô tiền màn đã chấm sẵn');
la(o('1.628.400.000 đ', TIEN), '1.628.400.000', '1628400000');
la(o('45000.5', TIEN), '45.001', '45001', 'tiền lẻ từ máy chủ không được gấp mười');
la(o(26500, { type: 'number' }), '26.500', '26500', 'ô type=number chưa khai vẫn được chấm');
assert.strictEqual(o(1, { type: 'number' }).type, 'text');
assert.strictEqual(o('0901234567', { 'data-khong-ngan': 'số điện thoại', inputmode: 'numeric' })._v, '0901234567');
assert.strictEqual(o('2026', { type: 'number', 'data-khong-ngan': 'năm' }).type, 'number');

/* Gõ từng phím, sửa giữa số, xoá. */
la(go(o(), '26500'), '26.500', '26500');
la(go(o(), '7.5'), '7,5', '7.5', 'bàn phím chỉ có dấu chấm');
la(go(o(), '1234,56'), '1.234,56', '1234.56');
la(go(o(), '7,'), '7,', '7', 'đang gõ dở số lẻ');
la(go(o(), '-3,5'), '-3,5', '-3.5');
la(go(o('', { 'data-oso': '1', min: '0' }), '-3'), '3', '3', 'ô có mức thấp nhất là 0 không nhận số âm');
la(go(o('', TIEN), '26500'), '26.500', '26500');
la(go(o('', TIEN), '26.5'), '265', '265');
/* Mốc chốt số dư ở Cài đặt tài chính nhận số âm: nuốt dấu trừ là lưu thành số dương (Codex #1065). */
la(go(o('', TIEN), '-5000'), '-5.000', '-5000', 'ô số nguyên vẫn gõ được số âm');
la(dan('-5.000', TIEN), '-5.000', '-5000', 'ô số nguyên vẫn dán được số âm');
la(go(o(-1500, TIEN), '0'), '-15.000', '-15000', 'sửa tiếp số âm có sẵn không mất dấu');
la(go(o('', { 'data-oso': 'tien', min: '0' }), '-5000'), '5.000', '5000', 'chỉ ô khai min từ 0 mới bỏ dấu trừ');
la(go(o(), '12a3'), '123', '123');
la(xoa(o(24000)), '2.400', '2400');
var e = o(24000); e.selectionStart = 1; go(e, '9');
la(e, '294.000', '294000'); assert.strictEqual(e.selectionStart, 2, 'con trỏ đứng sau số vừa gõ');
e = o(-24000); e.selectionStart = 2; go(e, '9');
la(e, '-294.000', '-294000'); assert.strictEqual(e.selectionStart, 3);
e = o(-24000); e.selectionStart = 5; go(e, '9');
la(e, '-240.900', '-240900'); assert.strictEqual(e.selectionStart, 6, 'số âm: con trỏ vẫn đứng sau số vừa gõ');

/* Dán cả cụm, viết kiểu nào cũng đọc đúng. */
[['26.500', '26.500', '26500'], ['26500', '26.500', '26500'], ['1,234,567', '1.234.567', '1234567'], ['1,234.5', '1.234,5', '1234.5'],
  ['1.234,5', '1.234,5', '1234.5'], ['7.5', '7,5', '7.5'], [' 26.500 đ', '26.500', '26500']].forEach(function (x) { la(dan(x[0]), x[1], x[2], 'dán ' + x[0]); });
la(dan('26,500', TIEN), '26.500', '26500', 'tiền viết kiểu Anh');

/* Màn gán số bằng mã: nút cộng trừ, làm tròn, đặt lại đúng số đang gõ. */
e = o(999); e.value = Number(e.value) + 1; la(e, '1.000', '1000');
e.value = ''; la(e, '', '');
e.value = 1234.5; la(e, '1.234,5', '1234.5');
e = go(o(), '7,'); e.value = 7; la(e, '7,', '7', 'gán lại cùng số không được nuốt dấu phẩy');
e = o('', TIEN); e.value = '1.250.000'; la(e, '1.250.000', '1250000');

/* Ô dùng data-sl làm số thứ tự dòng (Tặng quà, Xuất kho): không bị chấm hai lần. */
la(go(o('', { type: 'number', 'data-sl': '0' }), '1234'), '1.234', '1234');
/* Hai kiểu khai cũ vẫn như trước. */
var c = { _v: '24000', value: '24000', defaultValue: '', selectionStart: 5, getAttribute: function (k) { return k === 'data-sl' ? '1' : null; }, setSelectionRange: function () {} };
ban(c, 'insertFromPaste'); assert.strictEqual(c.value, '24.000');
console.log('OK');
