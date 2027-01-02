/* Ca kiểm HÀNH VI: màn Nhập sao kê, khoản kế toán đã huỷ (Codex #1324). Nạp THẬT 17-cai-dat.js, dữ liệu bịa.
 * Chạy: node vagabond/khung/kiem_thu/hanh_vi/nhap_sao_ke_huy_1270.js */
'use strict';
var fs = require('fs'), path = require('path'), vm = require('vm');
var hong = 0;
function dung(nhan, dk) { console.log((dk ? '  DAT   ' : '  HONG  ') + nhan); if (!dk) hong++; }
var o = { innerHTML: '' };
var g = { console: console, h: function (x) { return String(x == null ? '' : x); }, money: String, dmy: String, window: {},
  document: { getElementById: function (i) { return i === 'skKq' ? o : null; } } };
vm.createContext(g);
vm.runInContext(fs.readFileSync(path.resolve(__dirname, '../../../public/js/bep/17-cai-dat.js'), 'utf8'), g);
var huy = { ngay: '2026-12-02', so_gd: 'FT1', noi_dung: 'PHI', tien_vao: 0, tien_ra: 2200, vi_sao: 'Kế toán đã huỷ dòng này trong sổ (GD-THU-1)' };
function ve(them, x) {
  g.X = Object.assign({ tong: 2, se_them: them.length, bo_qua: 1, tu_ngay: '', den_ngay: '', tien_vao: 0, tien_ra: 0, mau_them: them, mau_bo: [], so_phu: null }, x);
  vm.runInContext('skXt = X; skVeKq();', g);
  return o.innerHTML;
}
var a = ve([], { so_huy: 1, mau_huy: [huy] });
dung('chỉ có khoản đã huỷ: không nói Sổ đã đủ', a.indexOf('Sổ đã đủ') < 0 && a.indexOf('Không có dòng nào để thêm') > 0);
dung('hiện khoản đã huỷ kèm lý do', a.indexOf('Kế toán đã huỷ, máy không thêm lại (1)') > 0 && a.indexOf('GD-THU-1') > 0);
dung('Đã có không gộp khoản huỷ', /">0<\/div><div[^>]*>Đã có/.test(a) && /">1<\/div><div[^>]*>Đã huỷ/.test(a));
var b = ve([], { so_huy: 0, mau_huy: [] });
dung('đủ thật thì vẫn nói Sổ đã đủ, không có mục đã huỷ', b.indexOf('Sổ đã đủ') > 0 && b.indexOf('đã huỷ') < 0);
process.exit(hong ? 1 : 0);
