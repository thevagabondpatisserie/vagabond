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
var goc = { name: 'HT-1', ten_hien: 'Khách Giả', tin_cuoi_luc: '2026-12-24 21:00:00', kenh: 'instagram' };
kq.ra_co_san = xemTruoc(Object.assign({}, goc, { tin_cuoi_chieu: 'Ra', tin_cuoi: 'Bạn: Dạ em chào' }));
kq.ra_chua_co = xemTruoc(Object.assign({}, goc, { tin_cuoi_chieu: 'Ra', tin_cuoi: 'Dạ em chào' }));
kq.vao = xemTruoc(Object.assign({}, goc, { tin_cuoi_chieu: 'Vào', tin_cuoi: 'Bạn: là ai' }));

var el = doc.createElement('div');
var dai = doc.createElement('div'); dai.className = 'hk-dai'; el.appendChild(dai);
var tinw = doc.createElement('div'); tinw.className = 'hk-tinw'; el.appendChild(tinw);
doc.body.appendChild(el);
function tin(ten, loai, nd, tep) {
  return { name: ten, chieu: 'Ra', loai: loai, noi_dung: nd, tep: tep, luc: '2026-12-24 12:58:00', trang_thai: 'Đã gửi', nguon: 'Trang hoặc Pancake', the_mon: [] };
}
el.hkM = { ht: { kenh: 'instagram', giai_doan: 'Mới hỏi' }, cua_so: { mo: 1, chu: 'Còn 9 giờ' }, goi_y: null, du_thao: [],
  tin: [tin('t1', 'Khác', '[Trả lời tin story]', 'https://anh.vi-du/story.mp4'), tin('t2', 'Khác', '[Liên kết] 1.000 đ đã chuyển', 'javascript:alert(1)'),
    tin('t3', 'Khác', '[Tin khác]', '')] };
try { ctx.htkVeDaiTin(el, 'HT-1', {}); } catch (e) { kq.loi = String(e && e.stack || e); }
var html = tinw.innerHTML || '';
kq.story_mo = /\[Trả lời tin story\] <a href="https:\/\/anh\.vi-du\/story\.mp4" target="_blank" rel="noopener noreferrer">Mở<\/a>/.test(html);
kq.lien_ket_la_khong_mo = html.indexOf('javascript:') < 0;
kq.so_nut_mo = (html.match(/>Mở<\/a>/g) || []).length;
console.log(JSON.stringify(kq));
