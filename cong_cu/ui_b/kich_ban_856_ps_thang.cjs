/* v869: kịch bản máy chụp Ca phát sinh theo giờ tháng: Bảng chấm công Hôm nay, Tháng, Chi tiết ca, màn Chấm công. Dữ liệu bịa.
 *
 *   node cong_cu/ui_b/chup.cjs --ra /tmp/anh --khung 390x844 --kich-ban cong_cu/ui_b/kich_ban_856_ps_thang.cjs
 */
'use strict';

var ns = require('./kich_ban_nhan_su.cjs');
var goc = ns.filter(function (m) { return m.ten === 'bang-cong'; })[0];
var gocCc = ns.filter(function (m) { return m.ten === 'cham-cong'; })[0];
var KD = goc.du_lieu['vagabond.nhan_su.khoi_dong'];
var PS = { thang: '2026-12', gio: 120, can: 216, thieu: 96, gio_thang: 216 };
var BC = { che_do: 'hom_nay', ngay: '2026-12-16', sua: 1, sua_gio: 1, gio_chuan_ps: 8, dem: { da_vao: 3, phat_sinh: 2 }, dong: [
  { ma: 'P1', ho_ten: 'Quốc Huy', ten_ca: 'Ca phát sinh', k: 'dung_gio', chu: 'Ca phát sinh', mau: 'g', vao: '08:38', ra: '17:05', phat_sinh: 1, trang_thai: 'Đã gửi', gio_cong: 8.45, cong: 1.056 },
  { ma: 'P2', ho_ten: 'Thu Hà', ten_ca: 'Ca phát sinh', k: 'dung_gio', chu: 'Ca phát sinh', mau: 'g', vao: '14:11', ra: '17:08', phat_sinh: 1, trang_thai: 'Đã gửi', gio_cong: 2.95, cong: 0.369 },
  { ma: 'L3', ho_ten: 'Bảo Ngọc', ten_ca: 'Full Sáng', k: 'dung_gio', chu: 'Đúng giờ', mau: 'g', vao: '05:52', ra: '14:31', phat_sinh: 0, gio_cong: 8, cong: 1 }] };
var TH = { che_do: 'thang', thang: '2026-12', hom_nay: '2026-12-16', ke_toan: 1, ky: {}, sua_gio: 1, gio_chuan_ps: 8, nguoi: [
  { nhan_vien: 'E1', ho_ten: 'Quốc Huy', bo_phan: 'Quản lý', chu: 'Có ca phát sinh', mau: 'y', dong: [],
    tong: { cong: 15, gio: 120, di_muon: 0, quen_vao: 0, quen_ra: 0, nghi_phep: 0, gio_ps: 120, can_ps_gio: 216, thieu_ps_gio: 96 } },
  { nhan_vien: 'E2', ho_ten: 'Bảo Ngọc', bo_phan: 'Phục vụ', chu: 'Đủ công', mau: 'g', dong: [],
    tong: { cong: 14, gio: 112, di_muon: 0, quen_vao: 0, quen_ra: 0, nghi_phep: 0 } }] };
var CT = { ma: 'P1', ho_ten: 'Quốc Huy', ten_ngay: 'Thứ Tư 16/12', ten_ca: 'Ca phát sinh', k: 'dung_gio', chu: 'Ca phát sinh', mau: 'g', vao: '08:38', ra: '17:05',
  phat_sinh: 1, trang_thai: 'Đã gửi', gio_cong: 8.45, cong: 1.056, vao_dung: '08:38', ra_dung: '17:05', gio_chuan_ps: 8, sua_duoc: 1, ban_luu: 0, dung_gio_sua: 1,
  ly_do_mau: ['Quên chấm', 'Máy chấm lỗi', 'Mạng lỗi', 'Khác'], nhat_ky: [], ps_thang: PS };
function du(bc) { return { 'vagabond.nhan_su.khoi_dong': KD, 'vagabond.cham_cong.bang_cong': { message: bc }, 'vagabond.cham_cong.chi_tiet_ca': { message: CT } }; }
var CC = JSON.parse(JSON.stringify(gocCc.du_lieu['vagabond.cham_cong.cua_toi'].message));
CC.ca = null; CC.ps_thang = PS; CC.bay_gio = '2026-12-16 08:38';
async function cao(t) {
  var h = await t.evaluate(function () { var vb = document.getElementById('vgbBody'); return vb ? vb.scrollHeight - vb.clientHeight : 0; });
  var w = t.viewportSize().width;
  if (h > 0) { await t.setViewportSize({ width: w, height: Math.min(t.viewportSize().height + h + 8, 2400) }); await t.waitForTimeout(300); }
}
module.exports = [
  { ten: 'ps-hom-nay', cho: '.gwrap', du_lieu: du(BC), mo: async function (t) { await goc.mo(t); await t.waitForSelector('[data-bcca="P1"]'); await cao(t); } },
  { ten: 'ps-thang', cho: '.gwrap', du_lieu: du(TH), mo: async function (t) { await goc.mo(t); await t.waitForSelector('[data-bcloc="tat_ca"]'); await t.click('[data-bcloc="tat_ca"]'); await t.waitForTimeout(400); await cao(t); } },
  { ten: 'ps-chi-tiet-ca', cho: '.gwrap', du_lieu: du(BC), mo: async function (t) { await goc.mo(t); await t.waitForSelector('[data-bcca="P1"]'); await t.click('[data-bcca="P1"]'); await t.waitForSelector('[data-bccaluu]'); await cao(t); } },
  { ten: 'ps-cham-cong', cho: '.gwrap', du_lieu: Object.assign({}, gocCc.du_lieu, { 'vagabond.cham_cong.cua_toi': { message: CC } }), mo: gocCc.mo }
];
