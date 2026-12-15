/* v823: kịch bản máy chụp Bảng chấm công có Ca phát sinh chuẩn 8 tiếng và màn Chi tiết ca (nhật ký sửa giờ). Dữ liệu bịa cho việc chụp.
 *
 *   node cong_cu/ui_b/chup.cjs --ra /tmp/anh --khung 390x844 --kich-ban cong_cu/ui_b/kich_ban_823_bang_cong.cjs
 */
'use strict';

var ns = require('./kich_ban_nhan_su.cjs');
var goc = ns.filter(function (m) { return m.ten === 'bang-cong'; })[0];
var KD = goc.du_lieu['vagabond.nhan_su.khoi_dong'];
var BC = { che_do: 'hom_nay', ngay: '2026-12-01', sua: 1, sua_gio: 1, gio_chuan_ps: 8, dem: { da_vao: 4, di_muon: 1, phat_sinh: 2 }, dong: [
  { ma: 'P1', ho_ten: 'Quốc Huy', ten_ca: 'Ca phát sinh', k: 'dung_gio', chu: 'Ca phát sinh', mau: 'g', vao: '08:38', ra: '17:05', phat_sinh: 1, trang_thai: 'Đã gửi', gio_cong: 8, cong: 1 },
  { ma: 'P2', ho_ten: 'Thu Hà', ten_ca: 'Ca phát sinh', k: 'dung_gio', chu: 'Ca phát sinh', mau: 'g', vao: '14:11', ra: '17:08', phat_sinh: 1, trang_thai: 'Đã gửi', gio_cong: 2.95, cong: 0.369 },
  { ma: 'L2', ho_ten: 'Mỹ Tiên', ten_ca: 'Full Sáng', k: 'di_muon', chu: 'Đi muộn 12 phút', mau: 'y', vao: '06:12', phat_sinh: 0, gio_cong: 0, cong: 0 },
  { ma: 'L3', ho_ten: 'Bảo Ngọc', ten_ca: 'Full Sáng', k: 'dang_lam', chu: 'Đang làm', mau: 'b', vao: '05:52', phat_sinh: 0, gio_cong: 0, cong: 0 }] };
var CT = { ma: 'P1', ho_ten: 'Quốc Huy', ten_ngay: 'Thứ Ba 01/12', ten_ca: 'Ca phát sinh', k: 'dung_gio', chu: 'Ca phát sinh', mau: 'g', vao: '08:30', ra: '17:05',
  phat_sinh: 1, trang_thai: 'Đã gửi', gio_cong: 8, cong: 1, vao_dung: '08:38', ra_dung: '17:05', gio_chuan_ps: 8, sua_duoc: 1, ban_luu: 3, dung_gio_sua: 1,
  ly_do_mau: ['Quên chấm', 'Máy chấm lỗi', 'Mạng lỗi', 'Khác'],
  nhat_ky: [{ luc: '2026-12-01 17:20', ten: 'Quản Lý Mẫu', vao_cu: '08:30', ra_cu: '17:05', vao_moi: '08:38', ra_moi: '17:05', ly_do: 'Máy chấm lỗi', nguon: 'sua' }] };
function du() { return { 'vagabond.nhan_su.khoi_dong': KD, 'vagabond.cham_cong.bang_cong': { message: BC }, 'vagabond.cham_cong.chi_tiet_ca': { message: CT } }; }
async function cao(t) {
  var h = await t.evaluate(function () { var vb = document.getElementById('vgbBody'); return vb ? vb.scrollHeight - vb.clientHeight : 0; });
  var w = t.viewportSize().width;
  if (h > 0) { await t.setViewportSize({ width: w, height: Math.min(t.viewportSize().height + h + 8, 2400) }); await t.waitForTimeout(300); }
}
module.exports = [
  { ten: 'bc-hom-nay-phat-sinh', cho: '.gwrap', du_lieu: du(), mo: async function (t) { await goc.mo(t); await t.waitForSelector('[data-bcca="P1"]'); await cao(t); } },
  { ten: 'bc-chi-tiet-ca', cho: '.gwrap', du_lieu: du(), mo: async function (t) { await goc.mo(t); await t.waitForSelector('[data-bcca="P1"]'); await t.click('[data-bcca="P1"]'); await t.waitForSelector('[data-bccaluu]'); await t.click('[data-bccaly="Quên chấm"]'); await t.waitForTimeout(300); await cao(t); } }
];
