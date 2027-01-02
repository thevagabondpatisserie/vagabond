/* v735 (anh Việt 07/12): thẻ Thông tin của Chat tư vấn khách, ô Nhịp mua cho biết khách đã quá nhịp
 * bao nhiêu ngày. Chạy THẬT htkThongTin của 97-hop-thu.js (nạp cả tệp, API giả, không mạng).
 *
 *   node hop_thu_nhip_735.js [đường 97-hop-thu.js]     in JSON kết quả
 */
'use strict';
var fs = require('fs');
var path = require('path');
var vm = require('vm');

var TEP = process.argv[2] || path.resolve(__dirname, '..', '..', '..', 'public', 'js', 'bep', '97-hop-thu.js');
var src = fs.readFileSync(TEP, 'utf8');
var NGAY = 86400000;
var HOM_NAY = Date.UTC(2026, 11, 7, 5, 0, 0);

function nutGia() { return { onclick: null, addEventListener: function () {}, style: {}, classList: { add: function () {}, remove: function () {} } }; }
var traLoi = null;
var ctx = {
  console: console, Promise: Promise, JSON: JSON, Math: Math, String: String, parseInt: parseInt, isNaN: isNaN,
  Date: (function () { class D extends Date { constructor() { if (arguments.length) super(...arguments); else super(HOM_NAY); } } D.now = function () { return HOM_NAY; }; return D; })(),
  setTimeout: function () { return 0; }, clearTimeout: function () {},
  window: { innerWidth: 1200, addEventListener: function () {} },
  document: { addEventListener: function () {}, querySelector: function () { return null; }, querySelectorAll: function () { return []; }, body: { classList: { add: function () {}, remove: function () {} } } },
  h: function (s) { return String(s === null || s === undefined ? '' : s).replace(/&/g, '&amp;').replace(/</g, '&lt;'); },
  money: function (n) { return String(Math.round(n || 0)); }, num: function (n) { return String(n); },
  anhMon: function () { return ''; }, uiBSvg: function () { return ''; },
  api: function () { return Promise.resolve(traLoi); }
};
ctx.vgbODangGo = function () { return null; }; ctx.vgbVeGiuO = function (g, html) { g.innerHTML = html; return false; };
vm.createContext(ctx);
vm.runInContext(src, ctx);

function ngayTruoc(n) { return new Date(HOM_NAY - n * NGAY).toISOString().slice(0, 10); }
async function ve(cachNgay, nhip, soDon) {
  traLoi = {
    ht: { ten_hien: 'Chị Thử', kenh: 'facebook' },
    khach: { khach: { name: 'KH-THU', customer_name: 'Chị Thử' }, the: { diem: 0 },
      mua_next: soDon ? { so_don: soDon, tien: 100000 * soDon, lan_dau: ngayTruoc(400), lan_cuoi: cachNgay === null ? '' : ngayTruoc(cachNgay) } : {},
      mua_fabi: {} },
    crm: { nhip_ngay: nhip, mon: [] }, mua_o_dau: []
  };
  var kb = { isConnected: true, innerHTML: '', insertAdjacentHTML: function (_, x) { this.innerHTML += x; }, querySelector: function () { return Object.assign(nutGia(), { querySelector: function () { return null; }, querySelectorAll: function () { return []; } }); }, querySelectorAll: function () { return []; } };
  await ctx.htkThongTin(kb, 'HT-1', {}, function () {});
  var o = kb.innerHTML.split('<span>Nhịp mua</span>')[1] || '';
  o = o.slice(0, o.indexOf('<span>Mỗi lần</span>'));
  var m = /<div class="hk-nhip"><span class="hk-tt (\w+)">([^<]*)<\/span><\/div>/.exec(o);
  return m ? [m[1], m[2]] : null;
}

(async function () {
  var kq = {};
  kq.qua_nhip = await ve(45, 30, 5);
  kq.dung_nhip = await ve(20, 30, 5);
  kq.bang_nhip = await ve(30, 30, 5);
  kq.chua_co_nhip = await ve(10, 0, 1);
  kq.chua_mua = await ve(null, 0, 0);
  var sn = ctx.htkSoNhip || function () { return 'chưa có hàm'; };
  kq.thuan = [sn(31, 30), sn(0, 30), sn(null, 30), sn(5, 0)];
  console.log(JSON.stringify(kq));
})().catch(function (e) { console.log(JSON.stringify({ loi: String(e && e.stack || e) })); });
