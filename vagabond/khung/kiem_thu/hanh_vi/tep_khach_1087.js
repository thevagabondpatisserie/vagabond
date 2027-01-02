/* v1093: gửi ảnh, video, tài liệu ở ô soạn. Chạy THẬT 97-hop-thu.js trên DOM giả, máy chủ trả lời do ca điều khiển. */
'use strict';
var fs = require('fs'), path = require('path'), vm = require('vm');
var dg = require('./dom_gia.js');
var TEP = process.argv[2] || path.resolve(__dirname, '..', '..', '..', 'public', 'js', 'bep', '97-hop-thu.js');
var doc = dg.taiLieuGia();
/* DOM giả chỉ hiểu một chặng; mã thật dùng ".hk-soan textarea": đi từng chặng con cháu. */
var goc = Object.getPrototypeOf(doc.createElement('div')), tim = goc.querySelectorAll;
goc.querySelectorAll = function (c) {
  if (c.indexOf(',') >= 0) return tim.call(this, c);
  return c.trim().split(/\s+/).reduce(function (ds, chang) {
    var ra = [];
    ds.forEach(function (n) { tim.call(n, chang).forEach(function (x) { if (ra.indexOf(x) < 0) ra.push(x); }); });
    return ra;
  }, [this]);
};
goc.querySelector = function (c) { return this.querySelectorAll(c)[0] || null; };
var cho = [], goi = [], baoLoi = [], traMo = null, giuMo = null, so = 0;
var ctx = {
  console: console, Promise: Promise, JSON: JSON, Math: Math, String: String, Date: Date, Object: Object, parseInt: parseInt, isNaN: isNaN,
  setTimeout: function () { return 0; }, clearTimeout: function () {}, setInterval: function () { return 0; }, clearInterval: function () {},
  location: { origin: 'https://app.vi-du.test' }, window: { innerWidth: 390, addEventListener: function () {} }, document: doc, navigator: {},
  h: function (s) { return String(s === null || s === undefined ? '' : s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/"/g, '&quot;'); },
  toast: function (c) { baoLoi.push(c); }, vgbGo: function () {}, vgbODangGo: function () { return null; },
  vgbVeGiuO: function (g, html) { g.innerHTML = html; return false; },
  api: function (duong, d) {
    var ten = duong.split('.').pop();
    goi.push([ten, d]);
    if (ten === 'gui') return new Promise(function (ok, hong) { cho.push({ d: d, ok: ok, hong: hong }); });
    if (ten === 'mo' && giuMo) return new Promise(function (ok) { giuMo.push(ok); });
    if (ten === 'mo') return Promise.resolve(JSON.parse(JSON.stringify(traMo)));
    return Promise.resolve({});
  }
};
ctx.FormData = function () { this.ds = {}; this.append = function (k, v) { this.ds[k] = v; }; };
ctx.URL = { createObjectURL: function () { return 'blob:vi-du'; }, revokeObjectURL: function () {} };
ctx.csrfTok = function () { return 'T'; };
ctx.vgbLoiTaiAnh = function (j) { return JSON.parse(JSON.parse(j._server_messages)[0]).message; };
var nen = 0; ctx.hsNenAnh = function (f, canh, kb) { nen = [canh, kb]; if (f.hong) return Promise.reject(new Error('Không đọc được ảnh.')); return Promise.resolve({ size: 200000, type: 'image/jpeg' }); };
var tai = []; ctx.fetch = function (u, o) { return new Promise(function (ok, hong) { tai.push({ u: u, d: o.body.ds, tok: o.headers['X-Frappe-CSRF-Token'], ok: function (st, j) { ok({ ok: st === 200, status: st, json: function () { return Promise.resolve(j); } }); }, hong: hong }); }); };
var toAnh = []; ctx.rndXemAnh = function (u) { toAnh.push(u); };
vm.createContext(ctx);
vm.runInContext(fs.readFileSync(TEP, 'utf8'), ctx);
function xa() { return new Promise(function (r) { setImmediate(function () { setImmediate(r); }); }); }
function tin(ten, chieu, nd, tt) { return { name: ten, chieu: chieu, loai: 'Chữ', noi_dung: nd, luc: '2026-12-25 21:51:00', trang_thai: tt || (chieu === 'Ra' ? 'Đã gửi' : 'Đã nhận'), nguon: 'Sales', ten_nguoi: 'Sales Giả', the_mon: [] }; }
function du(tins, dt) { return { ht: { kenh: 'instagram', giai_doan: 'Mới hỏi' }, cua_so: { mo: 1, chu: 'Còn 9 giờ' }, goi_y: null, giai_doan: [], du_thao: dt || [], tin: tins, cau_mau: [], gui_duoc: 1 }; }
function man(ht, d) {
  var el = doc.createElement('div');
  ['hk-dai', 'hk-tinw', 'hk-soan'].forEach(function (c) { var x = doc.createElement('div'); x.className = c; el.appendChild(x); });
  doc.body.appendChild(el);
  el.hkM = d; el.hkHt = ht; el.hkLuot = {};
  ctx.HTK_MO = { el: el, ht: ht, o: {} };
  ctx.htkVeDaiTin(el, ht, {});
  ctx.htkVeSoan(el, ht, {});
  return el;
}
function chu(el) { return el.querySelector('.hk-tinw').innerHTML || ''; }
function dem(el, s) { return chu(el).split('>' + s + '</div>').length - 1; }
function go(el, s) { var ta = el.querySelector('.hk-soan textarea'); ta.value = s; return ta; }
function gui(el) { el.querySelector('.hk-soan [data-gui]').click(); }
var kq = {};
function tray(el) { return (el.querySelector('.hk-tepw') || {}).innerHTML || ''; }
function f(ten, kieu, size, x) { return Object.assign({ name: ten, type: kieu || '', size: size || 1000 }, x || {}); }
(async function () {
  kq.loai = ['a.HEIC', 'b.mov', 'c.pdf', 'd.xlsx', 'e.exe'].map(function (t) { return ctx.htkLoaiTep(t, ''); }).join() === 'anh,video,tai_lieu,tai_lieu,';
  traMo = du([]);
  var el = man('A', du([tin('t1', 'Vào', 'Cho xem báo giá')]));
  kq.hai_nut = el.querySelectorAll('.hk-soan [data-dk]').length === 2;
  await ctx.htkThemTep('A', [f('IMG_1.HEIC'), f('Bao gia Tet.pdf'), f('x.exe'), f('to.mp4', '', 30 * 1048576), f('hong.jpg', '', 9, { hong: 1 })]); await xa();
  kq.nen = nen.join() === '1600,900';
  kq.cho_xem_truoc = ctx.htkTepCho('A').length === 2 && tray(el).indexOf('Bao gia Tet.pdf') > 0 && tray(el).indexOf('blob:vi-du') > 0 && !tai.length;
  kq.bao_ly_do = baoLoi.length === 3 && /tối đa 24 MB/.test(baoLoi.join());
  go(el, 'Dạ gửi Quý khách'); gui(el); gui(el); await xa();
  kq.chu_di_truoc = cho.length === 1 && !tai.length;
  cho[0].ok({ ok: 1, tin: 'c1' }); await xa(); await xa();
  kq.tung_tep_mot = tai.length === 1 && tai[0].d.ht === 'A' && tai[0].tok === 'T' && tai[0].d.tep.type === 'image/jpeg' && /tep_khach\.gui$/.test(tai[0].u);
  tai[0].ok(200, { message: { ok: 1, tin: 'a1', loai: 'Ảnh', tep: 'https://a.vi-du/anh.jpg' } }); await xa(); await xa();
  kq.hien_ngay = tai.length === 2 && chu(el).indexOf('src="https://a.vi-du/anh.jpg"') > 0 && ctx.htkTepCho('A').length === 1;
  var k2 = tai[1].d.khoa_gui; kq.khoa_rieng = !!k2 && k2 !== tai[0].d.khoa_gui;
  tai[1].ok(417, { _server_messages: JSON.stringify([JSON.stringify({ message: 'Kênh bận' })]) }); await xa(); await xa();
  kq.loi_o_lai = ctx.htkTepCho('A').length === 1 && tray(el).indexOf('Kênh bận') > 0;
  gui(el); await xa(); await xa();
  kq.gui_lai_cung_khoa = tai.length === 3 && tai[2].d.khoa_gui === k2 && cho.length === 1;
  /* Sales đã sang khách khác: tệp của A xong thì không vẽ vào B, tệp của B không lẫn sang A. */
  var eb = man('B', du([tin('b1', 'Vào', 'Khách B')])); await ctx.htkThemTep('B', [f('b.pdf')]);
  tai[2].ok(200, { message: { ok: 1, tin: 'a2', loai: 'Tệp', tep: 'https://a.vi-du/bao-gia.pdf' } }); await xa(); await xa();
  kq.khong_lan = chu(eb).indexOf('bao-gia.pdf') < 0 && ctx.htkTepCho('A').length === 0 && ctx.htkTepCho('B').length === 1;
  eb.querySelector('[data-botep]').click(); kq.bo = !ctx.htkTepCho('B').length && tray(eb) === '';
  await ctx.htkThemTep('B', Array.from({ length: 12 }, function (_, i) { return f(i + '.pdf'); })); kq.toi_da = ctx.htkTepCho('B').length === 10;
  /* Bong bóng. */
  var H = ctx.htkTepHtml;
  kq.ten_sach = H({ loai: 'Tệp', chieu: 'Ra', noi_dung: '[Tệp đính kèm]', tep: 'https://a.vi-du/files/the-vagabond_bao-gia_27-12-2026_0123456789abcdef.pdf' }).indexOf('>the-vagabond_bao-gia_27-12-2026.pdf<') > 0;
  kq.video = /^<video /.test(H({ loai: 'Tệp', chieu: 'Vào', noi_dung: '', tep: 'https://a.vi-du/v.mp4?x=1' }));
  kq.bo_chu_thay = H({ loai: 'Ảnh', chieu: 'Ra', noi_dung: '[Ảnh]', tep: 'https://a.vi-du/1.jpg' }).indexOf('[Ảnh]') < 0;
  kq.het_han = /Khách vẫn xem được/.test(H({ loai: 'Ảnh', chieu: 'Ra', noi_dung: '[Ảnh]', tep: 'het-han' }));
  kq.thoat = H({ loai: 'Tệp', chieu: 'Ra', noi_dung: '<b>', tep: 'https://a.vi-du/"><b>.pdf' }).indexOf('<b>') < 0;
  kq.link_la = H({ loai: 'Tệp', chieu: 'Vào', noi_dung: 'x', tep: 'javascript:1' }) === '';
  /* Anh Việt 27/12: bấm ảnh trong khung chat thì phóng to, cả ảnh khách gửi, ảnh mình gửi và ảnh thẻ món; ảnh nhỏ ở khung trích vẫn là nhảy tới tin gốc. */
  function anh(ten, chieu, u) { return Object.assign(tin(ten, chieu, '[Ảnh]'), { loai: 'Ảnh', tep: u }); }
  var the = Object.assign(tin('m3', 'Ra', ''), { loai: 'Thẻ món', the_mon: [{ ten: 'Bánh Giả', gia: 1000, anh: 'https://a.vi-du/mon.jpg' }] });
  var tr = Object.assign(tin('m4', 'Vào', 'ảnh này nè'), { trich: { tin: 'm1', chu: 'Ảnh', anh: 'https://a.vi-du/nho.jpg' } });
  ctx.money = String;
  var ep = man('P', du([anh('m1', 'Vào', 'https://a.vi-du/khach.jpg?a=1&b=2'), anh('m2', 'Ra', 'https://a.vi-du/minh.jpg'), the, tr]));
  var bam = ep.querySelectorAll('.hk-tinw [data-anhto]'); bam.forEach(function (i) { i.click(); });
  kq.anh_phong_to = toAnh.join('|').replace(/&amp;/g, '&') === 'https://a.vi-du/khach.jpg?a=1&b=2|https://a.vi-du/minh.jpg|https://a.vi-du/mon.jpg';
  kq.anh_khong_chu_thua = chu(ep).indexOf('[Ảnh]') < 0;
  /* Hội thoại đang không nhắn được: hai nút mờ. */
  var d = du([]); d.gui_duoc = 0; d.cua_so = { mo: 0, chu: 'Quá 24 giờ' }; var ec = man('C', d);
  kq.khoa_nut = ec.querySelectorAll('.hk-soan [data-dk]').length === 0 || /data-dk="anh"[^>]*disabled/.test(ec.querySelector('.hk-soan').innerHTML);
  console.log(JSON.stringify(kq));
})().catch(function (e) { console.log(JSON.stringify({ loi: String(e && e.stack || e) })); });
