/* v1085 (anh Việt 27/12/2026): khung trích tin khách đang trả lời. Chạy THẬT htkTrich, htkToiTin, htkVeDaiTin của
 * 97-hop-thu.js trên DOM giả, API giả, không mạng.
 *   node trich_tin_1085.js [đường 97-hop-thu.js]     in JSON kết quả */
'use strict';
var fs = require('fs'), path = require('path'), vm = require('vm'), dg = require('./dom_gia.js');
var TEP = process.argv[2] || path.resolve(__dirname, '..', '..', '..', 'public', 'js', 'bep', '97-hop-thu.js');
var doc = dg.taiLieuGia(), bao = '';
var ctx = {
  console: console, setTimeout: function () { return 0; }, clearTimeout: function () {}, location: { origin: 'https://app.vi-du.test' },
  window: { innerWidth: 390, addEventListener: function () {} }, document: doc,
  h: function (s) { return String(s === null || s === undefined ? '' : s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/"/g, '&quot;'); },
  toast: function (c) { bao = c; }, vgbGo: function () {}, back: function () {}, sheet: function () { bao = 'sheet'; },
  vgbODangGo: function () { return null; }, vgbVeGiuO: function (g, html) { g.innerHTML = html; return false; }, api: function () { return Promise.resolve({}); }
};
vm.createContext(ctx);
vm.runInContext(fs.readFileSync(TEP, 'utf8'), ctx);
var ra = {}, el = doc.createElement('div');
el.innerHTML = '<div class="hk-dai"></div><div class="hk-gopw"></div><div class="hk-tinw"></div><div class="hk-soan"></div>';
function tin(ma, chieu, chu, trich) { return { name: ma, hoi_thoai: 'HT1', chieu: chieu, loai: 'Chữ', noi_dung: chu, luc: '2026-12-27 08:00:00', nguon: chieu === 'Ra' ? 'Sales' : 'Khách', trang_thai: 'Đã gửi', ten_nguoi: 'Sales Thử', trich: trich || null }; }
el.hkM = { ht: { name: 'HT1', kenh: 'zalo_cn', ten_hien: 'Lan Thử' }, giai_doan: [], cua_so: { mo: 1, chu: 'Còn 30 ngày' }, du_thao: [], tin: [
  tin('t1', 'Ra', 'Dạ còn'), tin('t2', 'Vào', 'lấy cái này', { tin: 't1', chieu: 'Ra', chu: 'Dạ <b>còn</b>', anh: 'https://a.vi-du/1.jpg', so_anh: 3 }),
  tin('t3', 'Vào', 'ờ', { tin: '', chieu: 'Vào', chu: '', anh: 'javascript:x' }), tin('t4', 'Ra', 'dạ vâng', { tin: 't2', chieu: 'Vào', chu: 'lấy cái này' })] };
ctx.htkVeDaiTin(el, 'HT1', {});
var tr = el.querySelectorAll('.hk-tr'), html = el.querySelector('.hk-tinw').innerHTML;
ra.dung_ba_khung = tr.length === 3;
ra.ten_tiem = tr[0].textContent.indexOf('The Vagabond') === 0 && tr[1].textContent.indexOf('Lan Thử') === 0;
ra.thoat_ky_tu = html.indexOf('Dạ <b>còn') < 0;
ra.anh_va_so = html.indexOf('https://a.vi-du/1.jpg') > 0 && tr[0].textContent.indexOf('+2') > 0 && html.indexOf('javascript:') < 0;
ra.khong_chu = tr[1].textContent.indexOf('Tin trước đó') > 0;
var goc = el.querySelectorAll('[data-tin]').filter(function (b) { return b.getAttribute('data-tin') === 't1'; })[0], cuon = 0;
goc.scrollIntoView = function () { cuon++; };
tr[0].onclick();
ra.cuon_toi_goc = cuon === 1 && bao === '';
tr[1].onclick();
ra.goc_mat_thi_bao = bao === 'Tin gốc không còn trong app.';
bao = '';
el.querySelectorAll('[data-tinra]')[1].onclick({ target: { closest: function (c) { return c.indexOf('.hk-tr') >= 0 ? {} : null; } } });
ra.khong_mo_cau_mau = bao === '';
process.stdout.write(JSON.stringify(ra));
