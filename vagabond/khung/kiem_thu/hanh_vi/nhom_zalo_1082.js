/* v1082 (anh Việt 26/12/2026): nhóm chat Zalo ở Chat tư vấn khách. Chạy THẬT htkDong, htkVeDaiTin, htkViecKhac, htkHangGoi của
 * 97-hop-thu.js trên DOM giả, API giả, không mạng.
 *   node nhom_zalo_1082.js [đường 97-hop-thu.js]     in JSON kết quả */
'use strict';
var fs = require('fs'), path = require('path'), vm = require('vm'), dg = require('./dom_gia.js');
var TEP = process.argv[2] || path.resolve(__dirname, '..', '..', '..', 'public', 'js', 'bep', '97-hop-thu.js');
var doc = dg.taiLieuGia(), sh = null;
var ctx = {
  console: console, setTimeout: function () { return 0; }, clearTimeout: function () {}, location: { origin: 'https://app.vi-du.test' },
  window: { innerWidth: 390, addEventListener: function () {} }, document: doc,
  h: function (s) { return String(s === null || s === undefined ? '' : s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/"/g, '&quot;'); },
  toast: function () {}, vgbGo: function () {}, back: function () {}, sheet: function (ten, ds) { sh = ds; },
  vgbODangGo: function () { return null; }, vgbVeGiuO: function (g, html) { g.innerHTML = html; return false; }, api: function () { return Promise.resolve({}); }
};
vm.createContext(ctx);
vm.runInContext(fs.readFileSync(TEP, 'utf8'), ctx);
var ra = {};
function dong(nhom) { return ctx.htkDong({ name: 'HT1', kenh: 'zalo_cn', ten_hien: 'Nhóm Thử', la_nhom: nhom, tin_cuoi: 'Lan Thử: còn bánh không', tin_cuoi_luc: '2026-12-26 10:00:00', tt_mau: 'va', tt_chu: 'Chưa trả lời' }); }
ra.nhan_nhom = dong(1).indexOf('Nhóm chat') >= 0;
ra.mot_nguoi_khong_nhan = dong(0).indexOf('Nhóm chat') < 0;
var el = doc.createElement('div');
el.innerHTML = '<div class="hk-dai"></div><div class="hk-gopw"></div><div class="hk-tinw"></div><div class="hk-soan"></div>';
function tin(ma, chieu, ai, chu) { return { name: ma, hoi_thoai: 'HT1', chieu: chieu, loai: 'Chữ', noi_dung: chu, luc: '2026-12-26 10:00:00', nguon: chieu === 'Ra' ? 'Sales' : 'Khách', trang_thai: 'Đã gửi', nguoi_gui: ai, ten_nguoi: 'Sales Thử' }; }
el.hkM = { ht: { name: 'HT1', kenh: 'zalo_cn', ten_hien: 'Nhóm Thử', la_nhom: 1 }, giai_doan: [], cua_so: { mo: 1, chu: 'Còn 30 ngày' }, du_thao: [], tin: [tin('a', 'Vào', 'Lan <Thử>', 'cho 20 hộp'), tin('b', 'Ra', '', 'dạ vâng'), tin('c', 'Vào', '', 'tin cũ')] };
ctx.htkVeDaiTin(el, 'HT1', {});
var ten = el.querySelectorAll('.hk-ngn');
ra.ten_nguoi_nhan = ten.length === 1 && ten[0].textContent.indexOf('Lan') === 0 && el.querySelector('.hk-tinw').innerHTML.indexOf('<Thử>') < 0;
ctx.htkViecKhac(el, 'HT1', {});
var co = sh.map(function (x) { return x.value; });
ra.viec_khac_nhom = co.indexOf('kpk') >= 0 && co.indexOf('sales') >= 0 && !co.some(function (v) { return ['xung', 'dg', 'soan'].indexOf(v) >= 0; });
el.hkM.ht.la_nhom = 0; ctx.htkViecKhac(el, 'HT1', {});
ra.viec_khac_nguoi = sh.some(function (x) { return x.value === 'xung'; });
ra.tao_don_nhom = ctx.htkHangGoi({ goi: { ten: '', tu: '', xung: '', nhom: 1 } }, { ten: '' }) === '';
process.stdout.write(JSON.stringify(ra));
