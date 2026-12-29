/* v1171: thẻ Khách gửi lời khen dưới Pháp ngữ hôm nay (Chấm công) và dòng Đánh giá Google ở Việc cần làm. Dữ liệu giả.
 *   node cong_cu/ui_b/chup.cjs --kich-ban cong_cu/ui_b/kich_ban_1171_loi_khen.cjs --che-do bat --khung 390x1000 --ra <thư mục> */
'use strict';
var ns = require('./kich_ban_nhan_su.cjs');
var CC = ns.filter(function (m) { return m.ten === 'cham-cong'; })[0];
var dl = JSON.parse(JSON.stringify(CC.du_lieu));
dl['vagabond.cham_cong.cua_toi'].message.loi_khen = { cau: 'Bánh rất ngon và chỉn chu, không quá ngọt. Các bạn nhân viên thân thiện, tư vấn nhiệt tình. Mình sẽ quay lại.', cua_hang: '9 Phố Mẫu', thang: '12/2026' };
function v(ma, sao, phu, tt, nhan, mau) { return { loai: 'danh_gia_google', ma: ma, nhom: 'Đánh giá Google cần trả lời', tieu: 'Khách chấm ' + sao + ' sao', phu: phu, ngay: '2026-12-28', tt: tt, nhan_tt: nhan, mau: mau, cua_toi: 0 }; }
var viec = { 'vagabond.viec_can_lam.danh_sach': { message: {
  ds: [v('DGG-1', 2, '9 Phố Mẫu · Bánh hơi khô, mình chờ khá lâu mới có nước.', 'cho_tra_loi', 'chờ trả lời', '#c77700'), v('DGG-2', 1, '12 Đường Thử · Khách không viết gì', 'gg_tu_choi', 'Google từ chối', '#c0392b')],
  tong: 2, dem_loai: { danh_gia_google: 2 }, dem_trang_thai: { cho_tra_loi: 1, gg_tu_choi: 1 }, chip_loai: [{ k: 'danh_gia_google', ten: 'Đánh giá Google', ic: '⭐' }],
  chip_trang_thai: [{ k: 'cho_tra_loi', ten: 'chờ trả lời' }, { k: 'gg_tu_choi', ten: 'Google từ chối' }], vai_chinh: 'Nhân viên', so_dich_danh: 0 } } };
module.exports = [
  { ten: '1-loi-khen', cho: '.gwrap', du_lieu: dl, mo: async function (t) { await CC.mo(t); await t.locator('[data-cckhen]').evaluate(function (e) { e.scrollIntoView({ block: 'center' }); }); await t.waitForTimeout(500); } },
  { ten: '2-viec-can-lam', cho: '.gwrap', du_lieu: viec, mo: async function (t) { await t.goto('http://vgb.thu/viec-can-lam'); await t.waitForSelector('[data-v]', { timeout: 15000 }); await t.waitForTimeout(500); } }
];
