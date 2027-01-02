/* v1025 (anh Việt 24/12/2026): Chat tư vấn khách. Chạy THẬT htkDong và htkVeDaiTin của
 * 97-hop-thu.js trên DOM giả: dòng danh sách không lặp "Bạn: Bạn:", tin liên kết hay trả lời
 * story từ Pancake có nút Mở.
 *
 *   node hop_thu_dong_1025.js [đường 97-hop-thu.js]     in JSON kết quả
 */
'use strict';
var fs = require('fs');
var path = require('path');
var vm = require('vm');
var dg = require('./dom_gia.js');

var TEP = process.argv[2] || path.resolve(__dirname, '..', '..', '..', 'public', 'js', 'bep', '97-hop-thu.js');
var doc = dg.taiLieuGia();
var ctx = {
  console: console, Promise: Promise, JSON: JSON, Math: Math, String: String, Date: Date, Object: Object, parseInt: parseInt,
  setTimeout: function () { return 0; }, clearTimeout: function () {},
  location: { origin: 'https://app.vi-du.test' }, window: { innerWidth: 390, addEventListener: function () {} }, document: doc,
  h: function (s) { return String(s === null || s === undefined ? '' : s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/"/g, '&quot;'); },
  toast: function () {}, vgbGo: function () {}, api: function () { return Promise.resolve({}); }
};
ctx.vgbODangGo = function () { return null; }; ctx.vgbVeGiuO = function (g, html) { g.innerHTML = html; return false; };
vm.createContext(ctx);
vm.runInContext(fs.readFileSync(TEP, 'utf8'), ctx);

function xemTruoc(r) {
  var m = /<div class="p[^"]*">([^<]*)<\/div>/.exec(ctx.htkDong(r, false));
  return m ? m[1] : null;
}
var kq = {};
var goc = { name: 'HT-1', ten_hien: 'Khách Giả', tin_cuoi_luc: '2027-01-02 19:20:00', kenh: 'facebook', tin_cuoi_chieu: 'Ra' };
kq.truoc = [['Ra', 'Madeleine: Dạ em chào'], ['Ra', 'Tự động: Dạ em chào'], ['Ra', 'Dạ em chào'], ['Vào', 'Madeleine: là ai']].map(function (x) {
  return xemTruoc(Object.assign({}, goc, { tin_cuoi_chieu: x[0], tin_cuoi: x[1] }));
});
function nhan(r) {
  var x = doc.createElement('div');
  x.innerHTML = ctx.htkDong(Object.assign({}, goc, r), false);
  return x.querySelectorAll('.hk-tt').map(function (y) { return y.textContent; });
}
var ctt = { tt: 'cho_thanh_toan', tt_mau: 'va', tt_chu: 'Chờ thanh toán', may_dap: 1 };
kq.nhan = [nhan({ tt: 'may_tra_loi', tt_mau: 'ai', tt_chu: 'Máy đã trả lời', may_dap: 1 }), nhan(ctt),
  nhan(Object.assign({}, ctt, { loai_chat: 'Khiếu nại', loai_mau: 'do' })),
  nhan({ tt: 'chua_tra_loi', tt_mau: 'do', tt_chu: 'Chưa trả lời', may_dap: 0, loai_chat: 'Hỏi mua', loai_mau: 'xa' })];
kq.khung = [{ nguon: 'Trợ lý' }, { nguon: 'Trợ lý', ten_nguoi: 'Sales Thử' }, { nguon: 'Sales', ten_nguoi: 'Sales Thử' }].map(function (n) {
  var el = doc.createElement('div');
  ['hk-dai', 'hk-tinw'].forEach(function (c) { var d = doc.createElement('div'); d.className = c; el.appendChild(d); });
  doc.body.appendChild(el);
  el.hkM = { ht: { kenh: 'facebook', giai_doan: 'Mới hỏi' }, cua_so: { mo: 1, chu: 'Còn 9 giờ' }, goi_y: null, du_thao: [],
    tin: [Object.assign({ name: 't1', chieu: 'Ra', loai: 'Chữ', noi_dung: 'Dạ em chào', luc: '2027-01-02 19:20:00', trang_thai: 'Đã gửi', the_mon: [] }, n)] };
  ctx.htkVeDaiTin(el, 'HT-1', {});
  return el.querySelector('.hk-tinw').innerHTML.indexOf('class="hk-may"') > 0;
});
console.log(JSON.stringify(kq));
