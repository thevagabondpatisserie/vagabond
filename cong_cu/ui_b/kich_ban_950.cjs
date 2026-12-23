/* v950: kịch bản máy chụp bảng Xếp lịch cả tuần và màn từng giờ. Dữ liệu bịa cho việc chụp.
 *
 *   node cong_cu/ui_b/chup.cjs --ra /tmp/anh --che-do bat --khung 390x844,1366x860 --kich-ban cong_cu/ui_b/kich_ban_950.cjs
 */
'use strict';

var goc = require('./kich_ban_nhan_su.cjs').filter(function (m) { return m.ten === 'xep-lich'; })[0];
var KD = goc.du_lieu['vagabond.nhan_su.khoi_dong'];
var CA = { S: ['fs', 'Full Sáng', '07:00', '15:30', 30], T: ['ft', 'Full Tối', '14:00', '22:30', 30], s: ['ps', 'Part Sáng', '07:00', '12:00', 0], t: ['pt', 'Part Tối', '17:00', '22:30', 0] };
var NG = [['E1', 'Bảo Ngọc', 'PC', 'Toàn thời gian', 'S S S - T T S'], ['E2', 'Thu Hà', 'PC', 'Bán thời gian', 's - s? t - t* t'], ['E3', 'Mỹ Tiên', 'PV', 'Toàn thời gian', 'S S N N S T T'],
  ['E4', 'Đức Anh', 'PV', 'Toàn thời gian', 'T - T T T S S'], ['E5', 'Lan Chi', 'PV', 'Bán thời gian', 't t? - s s - t?'], ['E6', 'Hoàng Nam', 'TN', 'Toàn thời gian', 'S S S S - S* S*'], ['E7', 'Gia Hân', 'TN', 'Bán thời gian', '- - - - - - -']];
var dong = [], nghi = {};
NG.forEach(function (n) { n[4].split(' ').forEach(function (x, i) {
  var d = '2026-12-' + (21 + i), c = CA[x[0]];
  if (x === 'N') (nghi[n[0]] = nghi[n[0]] || []).push(d);
  if (c) dong.push({ ma: n[0] + '-' + i, ngay: d, ca: c[0], ten_ca: c[1], nhan_vien: n[0], ho_ten: n[1], bo_phan: n[2], trang_thai: x[1] === '?' ? 'Đăng ký' : x[1] === '*' ? 'Nháp' : 'Đã gửi', gio_vao: c[2], gio_ra: c[3], nghi_giua: c[4], phat_sinh: 0, da_cham: 0 });
}); });
var KQ = { tuan: '2026-12-21', diem: 'd1', bo_phan: '', tat_ca: 1, ds_xem: ['PC', 'PV', 'TN'], hom_nay: '2026-12-22', ds_diem: [{ ma: 'd1', ten: 'Điểm Mẫu' }, { ma: 'd2', ten: 'Bếp Mẫu' }],
  ds_bo_phan: [{ ma: 'PC', ten: 'Pha chế' }, { ma: 'PV', ten: 'Phục vụ' }, { ma: 'TN', ten: 'Thu ngân' }],
  ca: Object.keys(CA).map(function (k) { var c = CA[k]; return { ma: c[0], ten: c[1], vao: c[2], ra: c[3], so_nguoi: 1, bo_phan: [] }; }),
  nhan_vien: NG.map(function (n) { return { nhan_vien: n[0], ho_ten: n[1], bo_phan: n[2], loai_nv: n[3] }; }), nghi: nghi, mau: [], dong: dong, can_gio: { 10: 3, 15: 3, 19: 3 },
  dong_khac: [{ ngay: '2026-12-26', nhan_vien: 'E5', ten_diem: 'Bếp Mẫu', gio_vao: '07:00', gio_ra: '12:00', trang_thai: 'Đã gửi', phat_sinh: 0, nghi_giua: 0 }] };
var du = { 'vagabond.nhan_su.khoi_dong': KD, 'vagabond.cham_cong.xep_lich_xem': { message: KQ } };
async function cao(t) {
  var h = await t.evaluate(function () { var v = document.getElementById('vgbBody'); return v ? v.scrollHeight - v.clientHeight : 0; }), s = t.viewportSize();
  if (h > 0) { await t.setViewportSize({ width: s.width, height: Math.min(s.height + h + 8, 2600) }); await t.waitForTimeout(300); }
}
async function tuan(t) { await goc.mo(t); await t.waitForSelector('[data-xtkieu="tuan"]'); await t.click('[data-xtkieu="tuan"]'); await t.waitForSelector('[data-xtngay]'); }
module.exports = [
  { ten: 'xt-ca-tuan', cho: '.gwrap', du_lieu: du, mo: async function (t) { await tuan(t); await cao(t); } },
  { ten: 'xt-tung-gio', cho: '.gwrap', du_lieu: du, mo: async function (t) { await tuan(t); await t.click('[data-xtngay="2026-12-26"]'); await t.waitForSelector('[data-xtdoi]'); await cao(t); } },
  { ten: 'xt-mo-ca', cho: '.gwrap', du_lieu: du, mo: async function (t) { await tuan(t); await t.click('[data-xtca="E6-5"]'); await t.waitForTimeout(500); } }
];
