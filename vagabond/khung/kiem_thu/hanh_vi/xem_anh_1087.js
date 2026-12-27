/* v1093 (anh Việt 27/12/2026): xem ảnh to. Chạy THẬT rndCoTo, rndXemAnh của 07-hop-thoai.js cùng
   vgbXuLyPopstate của 01-khung-app.js (hai bộ nghe trên một cửa sổ), phần tử và lịch sử trình duyệt giả. */
'use strict';
var fs = require('fs'), path = require('path'), vm = require('vm');
var ma = fs.readFileSync(process.argv[2] || path.resolve(__dirname, '..', '..', '..', 'public', 'js', 'bep', '07-hop-thoai.js'), 'utf8');
var dau = ma.indexOf('function rndCoTo('), cuoi = ma.indexOf('/* luoi anh.');
if (dau < 0) dau = ma.indexOf('function rndXemAnh(');
var khung = fs.readFileSync(path.resolve(__dirname, '..', '..', '..', 'public', 'js', 'bep', '01-khung-app.js'), 'utf8');
var xuLy = khung.slice(khung.indexOf('function vgbXuLyPopstate('), khung.indexOf('function reset(fn)'));
var nghe = {}, mo = [], tieuDiem = 0, ve = 0;
/* Lịch sử như trình duyệt: back() lùi một mốc rồi bắn popstate kèm mốc vừa tới, theo thứ tự đăng ký. */
var ls = { moc: [{ vgbD: 0 }, { vgbD: 1 }], o: 1, get state() { return this.moc[this.o]; },
  pushState: function (s) { this.moc.length = this.o + 1; this.moc.push(s); this.o++; }, replaceState: function (s) { this.moc[this.o] = s; },
  back: function () { if (this.o > 0) { this.o--; ban('popstate', { state: this.state }); } } };
function ban(k, e) { (nghe[k] || []).slice().forEach(function (f) { f(e); }); }
function con(k) { return (nghe[k] || []).length; }
function pt(them) { return Object.assign({ style: {}, setAttribute: function () {}, focus: function () { tieuDiem++; } }, them); }
function taoOv() {
  var con = { img: pt({ naturalWidth: 1170, offsetWidth: 716, offsetHeight: 1550, getBoundingClientRect: function () { return { left: 16, top: 34, width: 358, height: 775 }; } }), '[data-xcuon]': pt({ clientWidth: 390, clientHeight: 844 }), '[data-xdong]': pt() };
  return Object.defineProperty(pt({ con: con, querySelector: function (c) { return con[c]; }, remove: function () { mo.splice(mo.indexOf(this), 1); } }), 'isConnected', { get: function () { return mo.indexOf(this) >= 0; } });
}
var ctx = { Math: Math, Date: Date, history: ls, location: { href: '/bep/chat-tu-van' }, VGB_LUI_TAY: 0, S: { stack: ['home', 'chat'], duong: ['', 'chat'], cuon: [0, 0] }, vgbSauCat: function () {}, vgbHenTraCuon: function () {}, vgbApNac: function () {}, vgbCauRoi: function () { return ''; }, roiPhieuDo: function () { return false; }, render: function () { ve++; },
  document: { activeElement: pt({ isConnected: true }), createElement: taoOv, body: { appendChild: function (o) { mo.push(o); } } },
  window: { devicePixelRatio: 3, addEventListener: function (k, f) { (nghe[k] = nghe[k] || []).push(f); }, removeEventListener: function (k, f) { nghe[k] = (nghe[k] || []).filter(function (x) { return x !== f; }); } },
  h: function (s) { return String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/"/g, '&quot;'); } };
vm.createContext(ctx); vm.runInContext(ma.slice(dau, cuoi) + xuLy, ctx);
ctx.window.addEventListener('popstate', ctx.vgbXuLyPopstate);
function nguyen() { return !mo.length && ctx.S.stack.join() === 'home,chat' && ls.o === 1 && ls.state.vgbD === 1 && !ve && con('popstate') === 1 && !con('keydown'); }
var kq = {}, sk = { clientX: 195, clientY: 421, stopPropagation: function () {}, preventDefault: function () {} };
kq.co = [ctx.rndCoTo(358, 390), ctx.rndCoTo(401, 1170), ctx.rndCoTo(100, 5000), ctx.rndCoTo(300, 0)].join() === '716,1170,400,600';
ctx.rndXemAnh('https://a.vi-du/"><script>.jpg'); var o = mo[0], im = o.con.img, c = o.con['[data-xcuon]'];
kq.thoat = o.innerHTML.indexOf('<script>') < 0;
im.onclick(sk); kq.phong = mo.length === 1 && im.style.width === '716px' && im.style.maxWidth === 'none' && c.scrollLeft > 150 && c.scrollTop > 340;
im.onclick(sk); kq.ve_vua_man = im.style.width === '' && im.style.maxWidth === '100%';
ban('keydown', Object.assign({ key: 'a' }, sk)); kq.phim_khac_khong_dong = mo.length === 1;
ban('keydown', Object.assign({ key: 'Escape' }, sk)); kq.esc = nguyen();
ctx.rndXemAnh('u'); mo[0].con['[data-xdong]'].onclick(sk); kq.nut_dong = nguyen();
ctx.rndXemAnh('u'); ls.back(); kq.quay_lai_giu_man = nguyen();
ctx.rndXemAnh('u'); ls.back(); ctx.rndXemAnh('v'); kq.mo_lai = mo.length === 1 && ls.o === 2; ls.back(); kq.mo_lai_dong = nguyen();
ctx.rndXemAnh('u'); mo[0].con.img.onerror(); kq.anh_hong = /hết hạn/.test(mo[0].con['[data-xcuon]'].innerHTML); mo[0].onclick(); kq.bam_nen = nguyen();
ls.replaceState(null); ctx.rndXemAnh('u'); ls.back(); kq.moc_trong = nguyen();
ls.back(); kq.quay_lai_lan_hai_ve_man_truoc = ctx.S.stack.join() === 'home' && ve === 1;
console.log(JSON.stringify(kq));
