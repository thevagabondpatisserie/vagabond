'use strict';
/* v1073: công thức hộp bánh theo mùa, nút Thêm bánh trong hộp (anh Việt chọn 26/12/2026).
 * Chụp bằng ĐÚNG app_bep.js, giao diện mới, máy chủ giả. Mã, tên, số là dữ liệu bịa.
 *   node cong_cu/ui_b/chup.cjs --kich-ban cong_cu/ui_b/kich_ban_1073_cong_thuc_hop.cjs --che-do bat --khung 390x844 --ra /tmp/anh1073
 */
var DU = {
  'vagabond.cong_thuc.banh_trong_hop': { message: [
    { ma: 'BASS90011', ten: 'Bánh Dứa Mẫu, 35gr', sl: 2, dvt: 'Cái' },
    { ma: 'BASS90012', ten: 'Bánh Xoài Mẫu, 35gr', sl: 2, dvt: 'Cái' },
    { ma: 'BASS90013', ten: 'Bánh Hoa Mẫu, 40gr', sl: 1, dvt: 'Cái' }] } };
var CT = { bom: 'BOM-BASS90001-001', ma: 'BASS90001', ten: 'Hộp bánh Tết Mẫu', so_luong: 10, dvt: 'Hộp', trang_thai: 'nhap', chang: '',
  dong: [{ ma: 'BPKG90055', ten: 'Hộp giấy lớn Mẫu', sl: 10, dvt: 'Cái' }], ban_truoc: [], ban_sau: [], lich_su: [], sua_luc: '2026-12-26 15:00:00' };
DU['vagabond.cong_thuc.danh_sach'] = { message: { ds: [CT], tong: 1 } };
DU['vagabond.cong_thuc.chi_tiet'] = { message: CT };
async function mo(t) {
  await t.click('.gt[data-nhom="SX"]'); await t.waitForSelector('[data-go="CTBOM"]'); await t.click('[data-go="CTBOM"]');
  await t.waitForSelector('[data-n]'); await t.click('[data-n]');
  await t.waitForSelector('#ctSua'); await t.click('#ctSua');
  await t.waitForSelector('#ctHop'); await t.waitForTimeout(500);
}
function m(ten, fn) { return { ten: ten, cho: '.gwrap', du_lieu: DU, mo: async function (t) { await t.waitForTimeout(600); await fn(t); await t.waitForTimeout(400); } }; }
module.exports = [
  m('1073-1-nut', async function (t) { await mo(t); }),
  m('1073-2-da-dien', async function (t) { await mo(t); await t.click('#ctHop'); await t.waitForTimeout(300); }),
];
