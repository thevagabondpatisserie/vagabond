/* v1116 (anh Việt chọn 27/12/2026 "Đọc xong là rời danh sách"): chạy THẬT htkNapHt, htkHen, htkMay, htkViecKhac của
 * 97-hop-thu.js trên DOM giả.
 *
 *   node doc_la_roi_1116.js [đường 97-hop-thu.js]     in JSON kết quả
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
var goi = [], hen = [], bang = [], lui = 0, chua = { A: 1, B: 1 }, tins = {}, rong = 1366;
var ctx = {
  console: console, Promise: Promise, JSON: JSON, Math: Math, String: String, Date: Date, Object: Object, parseInt: parseInt, parseFloat: parseFloat, isNaN: isNaN,
  setTimeout: function (f, ms) { hen.push({ f: f, ms: ms }); return hen.length; }, clearTimeout: function (i) { if (hen[i - 1]) hen[i - 1].f = null; },
  setInterval: function () { return 0; }, clearInterval: function () {},
  location: { origin: 'https://app.vi-du.test' }, window: { innerWidth: rong, addEventListener: function () {} }, document: doc, navigator: {},
  h: function (s) { return String(s === null || s === undefined ? '' : s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/"/g, '&quot;'); },
  toast: function () {}, tcCo: function () { return false; }, back: function () { lui++; }, go: function () {}, vgbGo: function () {}, vgbODangGo: function () { return null; },
  vgbVeGiuO: function (g, html) { g.innerHTML = html; return false; }, vgbManNay: function () { return function () { return true; }; }, locGon: function () { return ''; },
  frame: function (ten, html) { var x = doc.createElement('div'); x.innerHTML = html; doc.body.appendChild(x); return x; },
  sheet: function (ten, ds, cur, chon) { bang = { ds: ds, chon: chon }; },
  api: function (duong, d) {
    var ten = duong.split('.').pop();
    goi.push([ten, JSON.parse(JSON.stringify(d || {}))]);
    if (ten === 'mo') {
      if (d.xem) chua[d.ht] = 0;
      return Promise.resolve({ ht: { name: d.ht, kenh: 'zalo', ten_hien: 'Khách Thử', giai_doan: 'Mới hỏi' }, chua_doc: chua[d.ht], cua_so: { mo: 1, chu: 'Còn 9 giờ' }, gui_bat: 1, goi_y: null,
        giai_doan: [], du_thao: [], tin: (tins[d.ht] || []).slice(), cau_mau: [], kenh_ds: [] });
    }
    if (ten === 'danh_sach') return Promise.resolve({ bat: 1, ds: ['A', 'B'].map(function (x) { return { name: x, kenh: 'zalo', ten_hien: 'Khách ' + x, tt: 'chua_tra_loi', tt_chu: 'Chưa trả lời', tt_mau: 'do' }; }) });
    if (ten === 'danh_dau_chua_doc') chua[d.ht] = 1;
    return Promise.resolve({ ok: 1 });
  }
};
vm.createContext(ctx);
require('./loc_gon_that.js')(ctx);
vm.runInContext(fs.readFileSync(TEP, 'utf8'), ctx);
vm.runInContext('htkVeKhach = async function () {};', ctx);
function xa() { return new Promise(function (r) { setImmediate(function () { setImmediate(function () { setImmediate(r); }); }); }); }
function xem() { return goi.filter(function (g) { return g[0] === 'mo'; }).map(function (g) { return g[1].xem; }); }
function dem(ten) { return goi.filter(function (g) { return g[0] === ten; }).length; }
async function nhip() { for (var i = hen.length - 1; i >= 0; i--) if (hen[i].f && hen[i].ms === 15000) { var f = hen[i].f; hen[i].f = null; f(); break; } await xa(); }
function nhan(ht, n) { tins[ht] = (tins[ht] || []).concat([{ name: ht + n, hoi_thoai: ht, chieu: 'Vào', loai: 'Chữ', noi_dung: 'Tin ' + n, luc: '2026-12-27 21:0' + n + ':00', trang_thai: 'Đã nhận', the_mon: [] }]); chua[ht]++; }
var kq = {};
(async function () {
  nhan('A', 1); nhan('B', 1);
  /* 1. Khung chat Sales tự mở. */
  var el = doc.createElement('div'), ds = 0, o = { tinMoi: function () { ds++; } };
  doc.body.appendChild(el);
  await ctx.htkNapHt(el, 'A', o); await xa();
  kq.mo = xem(); goi.length = 0;
  await nhip(); kq.nhip = xem(); goi.length = 0;
  /* 2. Khách nhắn thêm, khung để yên hai nhịp; rồi có người chạm hai lần liền. */
  nhan('A', 2); await nhip(); await nhip();
  kq.de_yen = xem(); goi.length = 0; ds = 0;
  el.click(); el.click(); await xa();
  kq.cham = { xem: xem(), danh_sach: ds }; goi.length = 0;
  el.click(); await xa(); kq.cham_nua = xem();
  /* 3. Màn máy tính: máy tự mở khách đầu, rồi Sales bấm khách thứ hai. */
  chua.A = 1; goi.length = 0;
  await ctx.htkMay(); await xa();
  var c1 = doc.body.querySelector('#hkC1'), c2 = doc.body.querySelector('#hkC2');
  kq.tu_mo = { xem: xem(), ht: c2.hkHt }; goi.length = 0;
  c1.querySelectorAll('.hk-d')[1].click(); await xa();
  kq.bam = { xem: xem(), ht: c2.hkHt }; goi.length = 0;
  /* 4. Đánh dấu chưa đọc. */
  c2.querySelector('[data-them]').click();
  kq.menu = bang.ds[0].label; goi.length = 0;
  await bang.chon(bang.ds[0]); await xa();
  kq.danh_dau = { goi: goi.filter(function (g) { return g[0] === 'danh_dau_chua_doc'; }).map(function (g) { return g[1]; }), mo: dem('mo'), khep: !c2.querySelector('.hk-soan'), danh_sach: dem('danh_sach') };
  goi.length = 0; c2.click(); await xa(); kq.cham_khep = xem();
  ctx.htkViecKhac(el, 'A', o); await bang.chon(bang.ds[0]); await xa();
  kq.lui = lui;
  kq.dam = ['chua_tra_loi', 'da_doc'].map(function (x) { return / dam"/.test(ctx.htkDong({ name: 'A', kenh: 'zalo', tt: x, cho_tra_loi: 1 })); });
  console.log(JSON.stringify(kq));
})().catch(function (e) { kq.loi = String(e && e.stack || e); console.log(JSON.stringify(kq)); });
