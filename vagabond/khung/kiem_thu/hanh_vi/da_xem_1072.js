/* v1072 (anh Việt 26/12/2026): chữ "Khách đã xem" đứng ở đúng tin cuối khách đã xem của từng kênh.
 * Chạy THẬT htkDaXem của 97-hop-thu.js, dữ liệu giả.  node da_xem_1072.js */
'use strict';
var fs = require('fs');
var path = require('path');
var vm = require('vm');
var dg = require('./dom_gia.js');

var ctx = { console: console, Promise: Promise, JSON: JSON, Math: Math, String: String, Date: Date, Object: Object, parseInt: parseInt,
  setTimeout: function () { return 0; }, clearTimeout: function () {}, window: { addEventListener: function () {} }, document: dg.taiLieuGia() };
vm.createContext(ctx);
vm.runInContext(fs.readFileSync(path.resolve(__dirname, '..', '..', '..', 'public', 'js', 'bep', '97-hop-thu.js'), 'utf8'), ctx);
function tin(ten, ht, chieu, luc, tt) { return { name: ten, hoi_thoai: ht, chieu: chieu, luc: '2026-12-26 ' + luc, trang_thai: tt || 'Đã gửi' }; }
var ds = [tin('A1', 'A', 'Ra', '09:00:00'), tin('A2', 'A', 'Ra', '09:01:00.250000'), tin('Ak', 'A', 'Vào', '09:01:30', 'Đã nhận'),
  tin('Aloi', 'A', 'Ra', '09:01:40', 'Lỗi'), tin('B1', 'B', 'Ra', '09:01:50'), tin('A3', 'A', 'Ra', '09:05:00')];
function xem(m) { return Object.keys(ctx.htkDaXem({ tin: ds, da_xem: m })).sort(); }
console.log(JSON.stringify({
  dung: xem({ A: '2026-12-26 09:01:00.250000' }), quaLoi: xem({ A: '2026-12-26 09:02:00' }),
  hai: xem({ A: '2026-12-26 10:00:00', B: '2026-12-26 09:01:50' }), truoc: xem({ A: '2026-12-26 08:00:00' }),
  khong: xem(undefined), la: xem({ C: '2026-12-26 10:00:00' })
}));
