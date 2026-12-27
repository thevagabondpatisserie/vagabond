/* v1087 (anh Việt 27/12/2026): xem ảnh to. Chạy THẬT hai hàm rndCoTo, rndXemAnh của 07-hop-thoai.js, phần tử giả. */
'use strict';
var fs = require('fs'), path = require('path'), vm = require('vm');
var ma = fs.readFileSync(process.argv[2] || path.resolve(__dirname, '..', '..', '..', 'public', 'js', 'bep', '07-hop-thoai.js'), 'utf8');
var dau = ma.indexOf('function rndCoTo('), cuoi = ma.indexOf('/* luoi anh.');
if (dau < 0) dau = ma.indexOf('function rndXemAnh(');
var nghe = {}, mo = [], tieuDiem = 0;
function pt(them) { return Object.assign({ style: {}, setAttribute: function () {}, focus: function () { tieuDiem++; } }, them); }
function taoOv() {
  var con = { img: pt({ naturalWidth: 1170, offsetWidth: 716, offsetHeight: 1550, getBoundingClientRect: function () { return { left: 16, top: 34, width: 358, height: 775 }; } }), '[data-xcuon]': pt({ clientWidth: 390, clientHeight: 844 }), '[data-xdong]': pt() };
  return pt({ con: con, querySelector: function (c) { return con[c]; }, remove: function () { mo.splice(mo.indexOf(this), 1); } });
}
var ctx = { Math: Math, document: { activeElement: pt({ isConnected: true }), createElement: taoOv, body: { appendChild: function (o) { mo.push(o); } } },
  window: { devicePixelRatio: 3, addEventListener: function (k, f) { nghe[k] = f; }, removeEventListener: function (k, f) { if (nghe[k] === f) delete nghe[k]; } },
  h: function (s) { return String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/"/g, '&quot;'); } };
vm.createContext(ctx); vm.runInContext(ma.slice(dau, cuoi), ctx);
var kq = {}, sk = { clientX: 195, clientY: 421, stopPropagation: function () {}, preventDefault: function () {} };
kq.co = [ctx.rndCoTo(358, 390), ctx.rndCoTo(401, 1170), ctx.rndCoTo(100, 5000), ctx.rndCoTo(300, 0)].join() === '716,1170,400,600';
ctx.rndXemAnh('https://a.vi-du/"><script>.jpg'); var o = mo[0], im = o.con.img, c = o.con['[data-xcuon]'];
kq.thoat = o.innerHTML.indexOf('<script>') < 0;
im.onclick(sk); kq.phong = mo.length === 1 && im.style.width === '716px' && im.style.maxWidth === 'none' && c.scrollLeft > 150 && c.scrollTop > 340;
im.onclick(sk); kq.ve_vua_man = im.style.width === '' && im.style.maxWidth === '100%';
nghe.keydown(Object.assign({ key: 'a' }, sk)); kq.phim_khac_khong_dong = mo.length === 1;
nghe.keydown(Object.assign({ key: 'Escape' }, sk)); kq.esc = !mo.length && !nghe.keydown && !nghe.popstate;
ctx.rndXemAnh('u'); mo[0].con['[data-xdong]'].onclick(sk); kq.nut_dong = !mo.length;
ctx.rndXemAnh('u'); nghe.popstate(); kq.quay_lai = !mo.length;
ctx.rndXemAnh('u'); mo[0].con.img.onerror(); kq.anh_hong = /hết hạn/.test(mo[0].con['[data-xcuon]'].innerHTML); mo[0].onclick(); kq.bam_nen = !mo.length;
console.log(JSON.stringify(kq));
