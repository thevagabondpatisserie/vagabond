/* v1060 (anh Việt 25/12/2026: khách nhắn Facebook, Instagram, Zalo cùng một số thì chung một khung chat): chạy THẬT
 * htkNapHt, htkVeDaiTin, htkVeSoan, htkDoiKenh, htkTheoKhach, htkGui, htkGopGan của 97-hop-thu.js trên DOM giả.
 *
 *   node gop_kenh_1060.js [đường 97-hop-thu.js]     in JSON kết quả
 */
'use strict';
var fs = require('fs'), path = require('path'), vm = require('vm');
var dg = require('./dom_gia.js');
var TEP = process.argv[2] || path.resolve(__dirname, '..', '..', '..', 'public', 'js', 'bep', '97-hop-thu.js');
var doc = dg.taiLieuGia();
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
var goi = [], bao = [], hen = [], may = null, giu = null, cho = [], gop1 = null;
var ctx = {
  console: console, Promise: Promise, JSON: JSON, Math: Math, String: String, Date: Date, Object: Object, parseInt: parseInt, parseFloat: parseFloat, isNaN: isNaN,
  setTimeout: function (f, ms) { hen.push({ f: f, ms: ms }); return hen.length; }, clearTimeout: function (i) { if (hen[i - 1]) hen[i - 1].f = null; },
  setInterval: function () { return 0; }, clearInterval: function () {},
  location: { origin: 'https://app.vi-du.test' }, window: { innerWidth: 1366, addEventListener: function () {} }, document: doc, navigator: {},
  h: function (s) { return String(s === null || s === undefined ? '' : s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/"/g, '&quot;'); },
  toast: function (c) { bao.push(c); }, vgbGo: function () {}, vgbODangGo: function () { return null; },
  vgbVeGiuO: function (g, html) { g.innerHTML = html; return false; },
  api: function (duong, d) {
    var ten = duong.split('.').pop();
    goi.push([ten, JSON.parse(JSON.stringify(d || {}))]);
    if (ten === 'mo') {
      var tra = function () { return JSON.parse(JSON.stringify(may(d))); };
      if (giu) return new Promise(function (ok) { var kq = tra(); giu.push(function () { ok(kq); }); });
      return Promise.resolve(tra());
    }
    if (ten === 'gui') return new Promise(function (ok) { cho.push(ok); });
    if (ten === 'gop') gop1 = d;
    return Promise.resolve({ ok: 1 });
  }
};
vm.createContext(ctx);
vm.runInContext(fs.readFileSync(TEP, 'utf8'), ctx);
function xa() { return new Promise(function (r) { setImmediate(function () { setImmediate(r); }); }); }
function tin(ten, ht, chieu, nd) { return { name: ten, hoi_thoai: ht, chieu: chieu, loai: 'Chữ', noi_dung: nd, luc: '2026-12-25 21:51:00', trang_thai: chieu === 'Ra' ? 'Đã gửi' : 'Đã nhận', nguon: 'Sales', ten_nguoi: 'Sales Giả', the_mon: [] }; }
/* Máy chủ giả: khách có ba kênh. luc: giờ khách nhắn cuối của từng kênh. */
var KENH = { FB: 'facebook', IG: 'instagram', ZL: 'zalo' };
var the = { luc: { FB: '10:00', IG: '10:05', ZL: '09:00' }, mo: { FB: 1, IG: 1, ZL: 1 }, tin: [tin('t1', 'ZL', 'Vào', 'Em ơi'), tin('t2', 'FB', 'Vào', 'Còn bánh không'), tin('t3', 'IG', 'Vào', 'Giao mấy giờ')], dt: [] };
function mayBa(d) {
  var ds = Object.keys(KENH).map(function (k) { return { ht: k, kenh: KENH[k], khach_nhan_cuoi: the.luc[k], mo: the.mo[k], con: 'Còn 9 giờ', gui_bat: 1 }; })
    .sort(function (a, b) { return a.khach_nhan_cuoi < b.khach_nhan_cuoi ? 1 : -1; });
  var ht = d.tu_chon ? ds[0].ht : d.ht;
  return { ht: { name: ht, kenh: KENH[ht], ten_hien: 'Khách Thử', giai_doan: 'Mới hỏi' }, cua_so: { mo: the.mo[ht], chu: 'Còn 9 giờ' }, gui_bat: 1, goi_y: null, giai_doan: [], du_thao: the.dt, tin: the.tin, cau_mau: [], kenh_ds: ds };
}
function mayMot(gy) {
  return function (d) { return { ht: { name: d.ht, kenh: 'facebook', ten_hien: 'Khách Thử', giai_doan: 'Mới hỏi' }, cua_so: { mo: 1, chu: 'Còn 9 giờ' }, gui_bat: 1, goi_y: null, giai_doan: [], du_thao: [], tin: [tin('m1', d.ht, 'Vào', 'Chào')], cau_mau: [], kenh_ds: [], goi_y_gop: gy }; };
}
function bat(el) { return el.querySelectorAll('[data-qua]').filter(function (b) { return b.classList.contains('on'); }).map(function (b) { return b.dataset.qua; }); }
function chu(el) { return el.querySelector('.hk-tinw').innerHTML || ''; }
function dem(el, s) { return chu(el).split('>' + s + '</div>').length - 1; }
function o(el) { return el.querySelector('.hk-soan textarea'); }
async function nhip() { var i; for (i = hen.length - 1; i >= 0; i--) if (hen[i].f && hen[i].ms === 15000) { var f = hen[i].f; hen[i].f = null; f(); break; } await xa(); await xa(); }
async function mo(ht, oo) { var el = doc.createElement('div'); doc.body.appendChild(el); await ctx.htkNapHt(el, ht, oo); await xa(); return el; }
var kq = {};
(async function () {
  /* 1. Mở từ dòng Facebook: máy chọn kênh khách vừa nhắn (Instagram); đủ tin ba kênh, tin nào cũng có biểu tượng kênh. */
  may = mayBa;
  var doi = [], oo = { doiHt: function (x) { doi.push(x); } };
  var el = await mo('FB', oo);
  kq.mo = { ht: el.hkHt, bao_man: doi.slice(), chip: el.querySelectorAll('[data-qua]').length, bat: bat(el), tin: ['Em ơi', 'Còn bánh không', 'Giao mấy giờ'].map(function (x) { return dem(el, x); }), nhan: chu(el).split('hk-kt2').length - 1 };

  /* 2. Đang gõ dở, đổi sang Zalo: chữ còn nguyên, Gửi đi đúng Zalo. */
  o(el).value = 'Dạ em gửi';
  el.querySelectorAll('[data-qua]').filter(function (b) { return b.dataset.qua === 'ZL'; })[0].click();
  await xa();
  kq.doi = { ht: el.hkHt, bat: bat(el), chu: o(el).value };
  goi.length = 0;
  el.querySelector('.hk-soan [data-gui]').click(); await xa();
  kq.gui = { ht: goi.filter(function (g) { return g[0] === 'gui'; }).map(function (g) { return g[1].ht; }), hien: dem(el, 'Dạ em gửi') };

  /* 3. Tin còn đang gửi ở Zalo thì khách nhắn Facebook: chưa tự đổi; gửi xong nhịp sau mới đổi, báo một lần, tin vừa gửi không mất. */
  the.luc.FB = '10:30'; the.tin = the.tin.concat([tin('t4', 'FB', 'Vào', 'Alo')]);
  bao.length = 0;
  await nhip();
  var truoc = el.hkHt, hienTruoc = dem(el, 'Dạ em gửi');
  the.tin = the.tin.concat([tin('s1', 'ZL', 'Ra', 'Dạ em gửi')]);
  cho.shift()({ tin: 's1' }); await xa(); await xa();
  await nhip();
  kq.theo_khach = { truoc: truoc, hien_truoc: hienTruoc, sau: el.hkHt, bat: bat(el), bao: bao.length, hien: dem(el, 'Dạ em gửi') };
  await nhip();
  kq.theo_khach.nhip_sau = [el.hkHt, bao.length];

  /* 4. Sales chọn lại Zalo: khách không nhắn thêm thì máy không giật về Facebook; mở lại khung vẫn là Zalo. */
  el.querySelectorAll('[data-qua]').filter(function (b) { return b.dataset.qua === 'ZL'; })[0].click(); await xa();
  await nhip(); await nhip();
  var el2 = await mo('FB', {}); await xa();
  kq.tu_chon = [el.hkHt, el2.hkHt];

  /* 5. Khách nhắn kênh không trả lời được: chỉ báo, không đổi. */
  the.mo.IG = 0; the.luc.IG = '11:00'; bao.length = 0;
  await nhip();
  kq.kenh_dong = [el2.hkHt, bao.length];
  await nhip(); kq.kenh_dong.push(bao.length);

  /* 6. Đổi kênh giữa lúc tin đang đi: tin xong vẫn hiện trong khung. */
  the.mo.IG = 1;
  o(el2).value = 'Có ạ'; el2.querySelector('.hk-soan [data-gui]').click(); await xa();
  await ctx.htkDoiKenh(el2, 'FB', {}); await xa();
  var giua = dem(el2, 'Có ạ');
  the.tin = the.tin.concat([tin('s2', 'ZL', 'Ra', 'Có ạ')]);
  cho.shift()({ tin: 's2' }); await xa(); await xa();
  kq.dang_di = { ht: el2.hkHt, giua: giua, xong: dem(el2, 'Có ạ') };

  /* 7. Bấm hai kênh liền nhau, lời trả ngược thứ tự: kênh bấm sau thắng. */
  giu = [];
  ctx.htkDoiKenh(el2, 'IG', {}); ctx.htkDoiKenh(el2, 'ZL', {});
  giu[1](); await xa(); giu[0](); await xa();
  giu = null;
  kq.bam_lien = el2.hkHt;

  /* 8. Gợi ý gộp: có tên hồ sơ, bấm Gộp gọi đúng, khung tải lại; Không phải thì gọi khong_gop; một kênh không có hàng chọn kênh. */
  ctx.HTK_TAY = null;
  may = mayMot({ sdt: '0900000123', ho_so: [{ khach: 'KH-1', ten: 'Chị <Thử>' }], kenh: [] });
  var el3 = await mo('A1', {});
  kq.gop = { ten: el3.querySelector('.hk-gop').innerHTML.indexOf('Chị &lt;Thử>') > 0 || el3.querySelector('.hk-gop').innerHTML.indexOf('Chị &lt;Thử&gt;') > 0, chip: el3.querySelectorAll('[data-qua]').length };
  may = mayMot(null); goi.length = 0;
  el3.querySelector('[data-gop]').click(); await xa(); await xa();
  kq.gop.goi = goi.map(function (g) { return g[0]; }); kq.gop.gui = gop1; kq.gop.con = !!el3.querySelector('.hk-gop');
  may = mayMot({ sdt: '0900000123', ho_so: [], kenh: ['Zalo'] });
  var el4 = await mo('A2', {});
  goi.length = 0; el4.querySelector('[data-kgop]').click(); await xa();
  kq.khong_phai = goi[0];
  /* Danh sách: đang trả lời qua kênh kia của khách thì dòng vẫn sáng, có biểu tượng kênh khác. */
  var d = ctx.htkDong({ name: 'FB', nhom: ['FB', 'IG'], kenh: 'facebook', kenh_khac: ['instagram'], ten_hien: 'K', tt_mau: 'xa', tt_chu: 'x' }, true);
  kq.dong = d.indexOf('hk-kk') > 0;
  process.stdout.write(JSON.stringify(kq));
})().catch(function (e) { process.stdout.write(JSON.stringify({ loi: String(e && e.stack || e), kq: kq })); process.exit(1); });
