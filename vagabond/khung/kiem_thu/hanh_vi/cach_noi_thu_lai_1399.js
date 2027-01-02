/* v1399: mục Cách nói với khách tải lỗi lần đầu, bấm Thử lại. Chạy THẬT htkCnVe trên DOM giả, không mạng. */
'use strict';
var fs = require('fs');
var path = require('path');
var vm = require('vm');
var dg = require('./dom_gia.js');

var TEP = process.argv[2] || path.resolve(__dirname, '..', '..', '..', 'public', 'js', 'bep', '97-hop-thu.js');
var src = fs.readFileSync(TEP, 'utf8');

var doc = dg.taiLieuGia();
var goi = 0, toasts = [];
var ctx = {
  console: console, Promise: Promise, JSON: JSON, Math: Math, String: String, Date: Date, Object: Object, parseInt: parseInt,
  setTimeout: function () { return 0; }, clearTimeout: function () {},
  location: { origin: 'https://app.vi-du.test' },
  window: { innerWidth: 390, addEventListener: function () {} },
  document: doc,
  h: function (s) { return String(s === null || s === undefined ? '' : s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/"/g, '&quot;'); },
  toast: function (m) { toasts.push(m); },
  vgbGo: function () {},
  api: function (m) {
    if (m !== 'vagabond.cach_noi.xem') return Promise.resolve({});
    goi++;
    return goi === 1 ? Promise.reject(new Error('Mất mạng')) : Promise.resolve({ y: [{ ma: 'a', chu: 'Ý thử: nói thật.', ten: 'Ý thử' }], ban: '', goc: 1, tai_lieu: [], duoc_sua: 1 });
  }
};
ctx.vgbODangGo = function () { return null; }; ctx.vgbVeGiuO = function (g, html) { g.innerHTML = html; return false; };
vm.createContext(ctx);
vm.runInContext(src, ctx);


(async function () {
  var nhanh = function () { return new Promise(function (ok) { setImmediate(ok); }); };
  var el = doc.createElement('div'); doc.body.appendChild(el);
  el.innerHTML = '<div data-cachnoi></div>'; el.hkCd = { tl_tu_lieu_moi: 1 };
  ctx.htkCnVe(el); await nhanh(); await nhanh();
  var nut = el.querySelector('[data-cnlai]'), loi = !!nut;
  if (nut) nut.onclick();
  await nhanh(); await nhanh();
  var chu = el.querySelector('[data-cachnoi]').innerHTML;
  console.log(JSON.stringify({ loi: loi, goi: goi, ra: !!el.querySelector('[data-cnmo]'), con_cho: /Đang tải/.test(chu) }));
})();
