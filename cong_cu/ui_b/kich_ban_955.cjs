/* v955: kịch bản máy chụp chỗ còn thiếu sau khi gửi lịch. Dữ liệu bịa cho việc chụp.
 *
 *   node cong_cu/ui_b/chup.cjs --ra /tmp/anh --che-do bat --khung 390x844,1366x860 --kich-ban cong_cu/ui_b/kich_ban_955.cjs
 */
'use strict';

var K = require('./kich_ban_953.cjs');
function goc(ten) { return K.filter(function (m) { return m.ten === ten; })[0]; }
function chep(x) { return JSON.parse(JSON.stringify(x)); }
function doi(ten, them) { var d = chep(goc(ten).du_lieu), x = d['vagabond.cham_cong.xep_lich_xem'].message; Object.assign(x, them); x.dong.forEach(function (r) { r.nhuong = 0; r.nhuong_tu_ten = ''; r.nghi_ca = 0; }); return d; }
var thieu = [['Full Tối', 'Thứ Năm 24/12', '14:00', '22:30'], ['Part Tối', 'Thứ Sáu 25/12', '17:00', '22:30'], ['Part Sáng', 'Thứ Bảy 26/12', '07:00', '12:00']]
  .map(function (x, i) { return { ngay: '2026-12-2' + (4 + i), ten_ngay: x[1], ca: 'ft', ten_ca: x[0], diem: '', gio_vao: x[2], gio_ra: x[3], thieu: 1 }; });
var xong = doi('tl-xep-lich', { thieu_sau: [], con_thieu: [{ bo_phan: 'PV - TV', ten: 'Phục vụ', thieu: thieu }] });
xong['vagabond.lich_tu_chay.nguoi_cho'] = { message: [{ nhan_vien: 'E1', ho_ten: 'Nhân Viên Mẫu Hà', loai_nv: 'Bán thời gian', gio: '15' }, { nhan_vien: 'E2', ho_ten: 'Nhân Viên Mẫu Khôi', loai_nv: 'Bán thời gian', gio: '20,5' }] };
var dang = doi('tl-xep-lich', { thieu_sau: [{ bo_phan: 'PV - TV', ten: 'Phục vụ', diem: '', so: 2 }] });

module.exports = [
  { ten: 'tc-thieu', cho: '.gwrap', du_lieu: xong, mo: goc('tl-xep-lich').mo },
  { ten: 'tc-chon-nguoi', cho: '.gwrap', du_lieu: xong, mo: async function (t) { await goc('tl-xep-lich').mo(t); await t.click('[data-tlcho="0|0"]'); await t.waitForTimeout(500); } },
  { ten: 'tc-tuan-sau', cho: '.gwrap', du_lieu: dang, mo: goc('tl-xep-lich').mo }
];
