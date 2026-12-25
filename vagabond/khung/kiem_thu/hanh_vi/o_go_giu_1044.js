/* v1044: ô đang gõ không bị thay khi màn vẽ lại. Chạy THẬT vgbVeGiuO, vgbKhungCho (01-khung-app.js) trên DOM giả. */
'use strict';
var fs = require('fs');
var path = require('path');
var vm = require('vm');
var DG = require('./dom_gia.js');
var EG = DG.ElementGia, P = EG.prototype;
var BEP = path.resolve(__dirname, '..', '..', '..', 'public', 'js', 'bep');
var S = fs.readFileSync(path.join(BEP, '01-khung-app.js'), 'utf8');
var tu = S.indexOf('var VGB_GO = null;'), den = S.indexOf('\nfunction frame(', tu);
if (tu < 0 || den < 0) throw new Error('Không thấy khối giữ ô đang gõ');

/* Phần DOM giả chưa có, chỉ thêm trong ca này. */
function anhEm(lech) {
  return { configurable: true, get: function () { var c = this.parentNode; return c && c.children[c.children.indexOf(this) + lech] || null; } };
}
Object.defineProperty(P, 'previousSibling', anhEm(-1));
Object.defineProperty(P, 'nextSibling', anhEm(1));
Object.defineProperty(P, 'defaultValue', { configurable: true, get: function () { return this.getAttribute('value') || ''; }, set: function (v) { this.setAttribute('value', v); } });
var lopCu = Object.getOwnPropertyDescriptor(P, 'classList').get;
Object.defineProperty(P, 'classList', { configurable: true, get: function () {
  var r = lopCu.call(this), ds = (this.getAttribute('class') || '').split(/\s+/).filter(Boolean);
  ds.forEach(function (c, i) { r[i] = c; }); r.length = ds.length; return r;
} });

var nghe = {}, mo = 0;
var tl = {
  activeElement: null,
  addEventListener: function (k, f) { nghe[k] = f; },
  createElement: function (t) { var e = new EG(t); if (t === 'template') Object.defineProperty(e, 'content', { get: function () { return e; } }); return e; }
};
P.focus = function () { mo++; tl.activeElement = this; };
var ctx = { document: tl, vgbDangCho: function (s) { return s.indexOf('⏳') >= 0; } };
vm.createContext(ctx);
var cuon = S.indexOf('function vgbTheoDoiCuon('), het = S.indexOf('\nfunction vgbTraCuon(', cuon);
if (cuon < 0 || het < 0) throw new Error('Không thấy vgbTheoDoiCuon');
vm.runInContext('var VGB_DANG_TRA = 0, VGB_CUON = 0;\n' + S.slice(cuon, het) + S.slice(tu, den), ctx);

function man(chu, dong, them) {
  return '<div class="vh"><b>Kho</b></div><div class="vb" id="vgbBody"><p>Chip</p><div class="srch"><span>Kính</span><input id="q" value="' + chu + '"></div>' +
    '<div class="lst">' + dong + '</div>' + (them || '') + '</div>';
}
function dung(html) { var g = new EG('div'); ctx.vgbVeGiuO(g, html); return g; }
function go(o, chu) { o.value = chu; tl.activeElement = o; nghe.input({ target: o }); }
var kq = {};

var g = dung(man('', '<i>A</i>')), o = g.querySelector('#q'), lan = 0;
o.oninput = function () { lan++; };
o.addEventListener('keydown', function () { lan++; });
go(o, 'wh'); mo = 0;
kq.giu = ctx.vgbVeGiuO(g, man('w', '<i>B</i><i>C</i>', '<u>Thêm</u>'));
kq.cungNut = g.querySelector('#q') === o;
kq.chu = o.value;
kq.focusLai = mo;
kq.dong = g.querySelectorAll('i').map(function (x) { return x.textContent; }).join('');
kq.quanh = [g.querySelectorAll('p').length, g.querySelectorAll('span').length, g.querySelectorAll('u').length, g.querySelectorAll('.vh').length];
kq.thuTu = g.querySelector('.vb').children.map(function (x) { return x.tagName; }).join(' ');
lan = 0; o.dispatchEvent(DG.suKien('keydown', { key: 'a' }, o)); if (o.oninput) o.oninput();
kq.ngheCu = lan;

/* Vừa bấm chip rồi vẽ lại: vẽ mới, ô về đúng trạng thái của màn. */
nghe.click({ target: g.querySelector('p') });
kq.bamChip = [ctx.vgbVeGiuO(g, man('', '<i>D</i>')), g.querySelector('#q') === o, g.querySelector('#q').value];

/* Enter mà màn nhận chữ rồi xoá ô: ô phải trống. Enter mà màn chỉ cắt khoảng trắng: giữ chữ. */
o = g.querySelector('#q'); go(o, 'wh '); nghe.keydown({ key: 'Enter', target: o }); ctx.vgbVeGiuO(g, man('wh', '')); kq.enterGiu = o.value;
go(o, 'wh'); nghe.keydown({ key: 'Enter', target: o }); ctx.vgbVeGiuO(g, man('', '')); kq.enterXoa = o.value;

/* Màn khác không có ô đó: vẽ mới. */
go(o, 'x'); kq.manKhac = [ctx.vgbVeGiuO(g, '<div id="vgbBody"><input id="khac"></div>'), !!g.querySelector('#q')];

/* Khung quanh ô đổi hẳn: thay ô nhưng giữ chữ và con trỏ. */
g = dung(man('', '')); o = g.querySelector('#q'); go(o, 'whip'); mo = 0;
kq.doiKhung = [ctx.vgbVeGiuO(g, '<div id="vgbBody"><input id="q" value="w"></div>'), g.querySelector('#q').value, mo];

/* Codex #1020: gõ tìm, màn vẽ lại hai lần rồi cuộn: vị trí cuộn vẫn được ghi, và chỉ một lượt nghe. */
g = dung(man('', '')); var tb = g.querySelector('#vgbBody'); ctx.vgbTheoDoiCuon(tb);
function cuonToi(v) { tb.scrollTop = v; tb.dispatchEvent(DG.suKien('scroll', {}, tb)); return ctx.VGB_CUON; }
kq.cuon = [cuonToi(100)];
o = g.querySelector('#q');
for (var lanVe = 0; lanVe < 2; lanVe++) { go(o, 'w' + lanVe); ctx.vgbVeGiuO(g, man('', '')); ctx.vgbTheoDoiCuon(g.querySelector('#vgbBody')); }
kq.cuon.push(g.querySelector('#vgbBody') === tb, cuonToi(250), (tb._nghe.scroll || []).length);

/* Hai ô trùng khoá thì không đoán. */
g = dung('<div><input data-k="1"><input data-k="1"></div>'); o = g.querySelectorAll('input')[0]; go(o, 'a');
kq.trung = ctx.vgbVeGiuO(g, '<div><input data-k="1"><input data-k="1"></div>');

kq.cho = ['<div class="emp"><div class="e1">⏳</div></div>', '<div>Đang tải loại nghỉ...</div>', '<div>Đang tải</div><button>Thử lại</button>', '<div>Không có dòng nào</div>'].map(ctx.vgbKhungCho);
process.stdout.write(JSON.stringify(kq));
