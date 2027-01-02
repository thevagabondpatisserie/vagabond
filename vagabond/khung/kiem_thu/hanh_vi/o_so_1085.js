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

var moiNghe = {}, nghe = [], theoDoi = null, tl = { activeElement: null, addEventListener: function (l, f) { if (l === 'input') nghe.push(f); (moiNghe[l] = moiNghe[l] || []).push(f); },
  documentElement: { nodeType: 1, tagName: 'HTML', querySelectorAll: function () { return []; } } };
/* Sự kiện đi từ tầng document xuống tới màn (e.man), chặn lại được như trình duyệt. */
function phat(e, loai, them) {
  var chan = false, ev = Object.assign({ target: e, type: loai, stopImmediatePropagation: function () { chan = true; } }, them);
  (moiNghe[loai] || []).forEach(function (f) { if (!chan) f(ev); });
  if (!chan && loai === 'input' && e.man) e.man();
}
function InputEvent(loai, o) { this.type = loai; this.inputType = o.inputType; }
HTMLInputElement.prototype.dispatchEvent = function (ev) { phat(this, ev.type, { inputType: ev.inputType }); };
function MutationObserver(f) { theoDoi = f; }
MutationObserver.prototype.observe = function () {};
var g = { document: tl, HTMLInputElement: HTMLInputElement, MutationObserver: MutationObserver, InputEvent: InputEvent };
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

/* v1111: BỘ GÕ TIẾNG VIỆT. Bộ gõ giữ cả cụm đang soạn và thay cả cụm ở mỗi phím; mã trang mà ghi vào ô giữa chừng
   thì cụm bị chốt lại đó, phím sau chèn thêm cả cụm nữa. Mô phỏng đúng điều đo được trên Chromium. */
function soan(e, chu, xong, vung) {
  var a = vung ? vung[0] : e.selectionStart, b = vung ? vung[1] : a, cum = '', thay;
  e.selectionStart = a; e.selectionEnd = b;
  phat(e, 'compositionstart');
  chu.split('').forEach(function (c) {
    cum += c;
    thay = e._v = e._v.slice(0, a) + cum + e._v.slice(b); b = a + cum.length; e.selectionStart = e.selectionEnd = b;
    phat(e, 'input', { inputType: 'insertCompositionText', isComposing: true });
    if (e._v !== thay) a = b = e.selectionStart;
  });
  if (xong) phat(e, xong);
  return e;
}
la(soan(o('', TIEN), '11', 'compositionend'), '11', '11');
la(soan(o('', TIEN), '198108', 'compositionend'), '198.108', '198108', 'ảnh anh Việt: gõ ở ô giảm giá nhảy cả dãy');
la(soan(o('', TIEN), '198108', 'blur'), '198.108', '198108', 'rời ô khi bộ gõ chưa chốt');
e = soan(o('', TIEN), '198108'); assert.strictEqual(e.value, '198108', 'đang soạn dở mà bấm lưu vẫn đọc đúng số');
e = o(1234); soan(e, '56', 'compositionend'); la(e, '123.456', '123456', 'gõ tiếp vào số có sẵn');
e = o(1234); soan(e, '5'); assert.strictEqual(e.value, '12345', 'chấm máy chèn không thành số lẻ');
e = o(1234); soan(e, '.5'); assert.strictEqual(e.value, '1234.5', 'chấm người gõ khi đang soạn là số lẻ');
e = o(123456); soan(e, '9', 'compositionend', [2, 2]); la(e, '1.293.456', '1293456'); assert.strictEqual(e.selectionStart, 4, 'con trỏ sau số vừa gõ');
la(soan(o(198108, TIEN), '50000', 'compositionend', [0, 7]), '50.000', '50000', 'chọn hết rồi gõ đè');
la(soan(o(), '7.5', 'compositionend'), '7,5', '7.5');
la(soan(o('', TIEN), '7.5', 'compositionend'), '75', '75');
la(soan(o('', TIEN), '-5000', 'compositionend'), '-5.000', '-5000');
e = o('', TIEN); e.gui = []; e.man = function () { e.gui.push(e.value); };
soan(e, '1981', 'compositionend'); soan(e, '08', 'compositionend');
assert.deepStrictEqual(e.gui, ['1981', '198108'], 'màn chỉ nhận số đã soạn xong, mỗi lần đúng một lượt');
/* Ô kiểu khai cũ và ô màn tự chấm lấy cũng hết nhảy. */
[{ 'class': 'tien', 'data-tien': '1' }, { 'data-sl': '1' }, { 'data-sl': 'nguyen' }].forEach(function (tt) {
  var x = o('', tt); soan(x, '198108', 'compositionend'); assert.strictEqual(x._v, '198.108', JSON.stringify(tt));
  soan(x, '22', 'compositionend'); assert.strictEqual(x._v, '19.810.822', JSON.stringify(tt));
});
e = o('', { inputmode: 'numeric' }); e.man = function () { e.value = String(e.value).replace(/\D/g, '').replace(/\B(?=(\d{3})+$)/g, '.'); };
assert.strictEqual(soan(e, '198108', 'compositionend')._v, '198.108', 'màn tự chấm trong hàm nghe của nó');
/* Điện thoại, mã: không phải ô số, bộ gõ để nguyên. */
e = o('', { 'data-khong-ngan': 'mã', inputmode: 'numeric' }); var luot = 0; e.man = function () { luot++; };
soan(e, '123', 'compositionend'); assert.deepStrictEqual([e._v, luot], ['123', 3]);
/* Thêm cả cụm một lần (dán, bàn phím gợi ý) vào số đã chấm: 198.108 thêm 12 không được đọc thành 198,10812. */
function them(e, chu, loai) { var v = e.selectionStart; e.selectionEnd = v; phat(e, 'beforeinput', { inputType: loai }); e._v = e._v.slice(0, v) + chu + e._v.slice(v); e.selectionStart = v + chu.length; phat(e, 'input', { inputType: loai }); return e; }
la(them(o(198108, TIEN), '12', 'insertText'), '19.810.812', '19810812');
la(them(o(198108, TIEN), '12', 'insertFromPaste'), '19.810.812', '19810812');
la(them(o(1234), '56', 'insertFromPaste'), '123.456', '123456');
/* Cụm chèn giữa số giữ đủ chữ số, kể cả số 0 (Codex #1093), ở cả ba kiểu ô. */
[{ 'data-oso': '1' }, { 'data-oso': 'tien' }, { 'data-sl': '1' }, { 'data-sl': 'nguyen' }].forEach(function (tt) {
  [['00', '1.002'], ['05', '1.052'], ['0', '102'], ['000', '10.002'], ['1.234', '112.342']].forEach(function (c) {
    ['insertFromPaste', 'insertText'].forEach(function (loai) {
      if (loai === 'insertText' && c[0].indexOf('.') >= 0) return;
      var x = o('12', tt); x.selectionStart = 1; them(x, c[0], loai);
      assert.strictEqual(x._v, c[1], JSON.stringify(tt) + ' ' + loai + ' ' + c[0]);
    });
  });
});
[{ 'data-oso': '1' }, { 'data-sl': '1' }].forEach(function (tt) {
  var x = o('12', tt); assert.strictEqual(them(x, ',5', 'insertFromPaste')._v, '12,5');
  x = o('12', tt); assert.strictEqual(them(x, '.05', 'insertFromPaste')._v, '12,05');
});
/* Chèn cả cụm ở BẤT KỲ chỗ nào, bằng dán, bàn phím gợi ý hay bộ gõ, phải ra đúng như gõ từng phím cụm đó. */
var soCach = 0;
[['1', null], ['1', '0'], ['tien', null], ['tien', '0'], ['sl', '1'], ['sl', 'nguyen']].forEach(function (kieu) {
  ['12', '5000', '-5000', '1234567'].forEach(function (san) {
    ['-', '-5', '00', '05', '7', '12', ',5', '123'].forEach(function (cum) {
      /* Ô số nguyên: dán phần lẻ thì bỏ phần lẻ, không ghép vào phần nguyên như khi gõ từng phím. */
      if (cum === ',5' && (kieu[0] === 'tien' || kieu[1] === 'nguyen')) return;
      /* data-sl không nhận dấu trừ, để nguyên cho màn báo đỏ; số có sẵn do màn chấm bằng slChuoi. */
      if (kieu[0] === 'sl' && /-/.test(san + cum)) return;
      function moi() {
        if (kieu[0] === 'sl') { var y = o(g.slCham(san), { 'data-sl': kieu[1] }); y.defaultValue = y._v; return y; }
        var t = { 'data-oso': kieu[0] }; if (kieu[1] != null) t.min = kieu[1]; return o(san, t); }
      for (var v = 0; v <= moi()._v.length; v++) {
        var mau = moi(); mau.selectionStart = v; go(mau, cum);
        ['insertFromPaste', 'insertText', 'bo go'].forEach(function (loai) {
          var x = moi(); x.selectionStart = v;
          if (loai === 'bo go') soan(x, cum, 'compositionend'); else them(x, cum, loai);
          soCach++;
          assert.deepStrictEqual([x._v, x.value], [mau._v, mau.value], [kieu, san, 'chỗ ' + v, cum, loai].join(' / '));
        });
      }
    });
  });
});
assert(soCach > 1000);
console.log('OK');
