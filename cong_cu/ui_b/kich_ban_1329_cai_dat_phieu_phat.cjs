/* v1329: Cài đặt nhân sự, nhóm Phiếu phạt. Dữ liệu bịa.
 *   node cong_cu/ui_b/chup.cjs --kich-ban cong_cu/ui_b/kich_ban_1329_cai_dat_phieu_phat.cjs --che-do bat --khung 390x844 --ra /tmp/anh1329 */
'use strict';
var HS = require('./kich_ban_nhan_su.cjs')[0];
function l(ten, mo, dung, ht) { return { ten: ten, mo: mo, dung: dung, he_thong: ht || 0 }; }
var CD = { muon_tu: 5, som_tu: 0, goi_y_nghi: 1, loi: [l('Đi muộn không xin phép', 'Vào ca trễ mà không có đơn xin đi muộn', 1, 1), l('Nghỉ không phép', 'Có lịch mà không đi làm, không có đơn', 1, 1),
  l('Sai trang phục', 'Thiếu đồng phục, bảng tên, nón, tạp dề', 1), l('Thái độ, ứng xử', 'Với khách hoặc với đồng nghiệp', 0), l('Lỗi khác', 'Ghi rõ ở ô Sự việc', 1, 1)] };
var DL = { 'vagabond.bao_cao_ns.cai_dat_tong_quan': { message: { tinh: { pp: ['4 lỗi đang dùng', 'g'] } } }, 'vagabond.phieu_phat_ns.cai_dat_xem': { message: { ban: 1, cd: CD } } };
function canh(ten, mo) {
  return Object.assign({}, HS, { ten: ten, du_lieu: Object.assign({}, HS.du_lieu, DL), mo: async function (t) {
    await t.click('.gt[data-nhom="NS"]'); await t.waitForSelector('[data-go="NSCD"]'); await t.click('[data-go="NSCD"]'); await t.waitForSelector('[data-nsgmo="pp:0"]');
    if (mo === 0) { await t.locator('[data-nsgmo="pp:0"]').scrollIntoViewIfNeeded(); await t.waitForTimeout(400); return; }
    await t.click('[data-nsgmo="pp:0"]'); await t.waitForSelector('[data-pcluu]'); if (mo) await mo(t); await t.waitForTimeout(500);
  } });
}
module.exports = [canh('nhom', 0), canh('danh-sach'), canh('sua', async function (t) { await t.click('[data-pcmo="2"]'); await t.waitForSelector('#pc_ten'); }),
  canh('goi-y', async function (t) { await t.locator('[data-pcnghi]').scrollIntoViewIfNeeded(); }),
  canh('them', async function (t) { await t.click('[data-pcthem]'); await t.waitForSelector('#pc_ten'); await t.locator('#pc_ten').scrollIntoViewIfNeeded(); })];
