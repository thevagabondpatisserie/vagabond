'use strict';
/* v1020: màn Cuối ngày có thẻ Thuế GTGT và ký hiệu hoá đơn. Dữ liệu bịa.
 *   node cong_cu/ui_b/chup.cjs --kich-ban cong_cu/ui_b/kich_ban_1020_thue_2027.cjs --che-do bat --khung 390x844 --ra /tmp/anh1020
 */
var CD = { bat: 1, gio: '23:00', bat_hddt_chung: 1, bat_ky_chung: 1, nhat_ky: '',
  diem: [{ ma: 'Q1', ten: 'Quầy mẫu', ghi_so: 1, hddt: 1, nguon: ['Tại quầy'] }],
  thue: { den: '2026-12-31', tu_10: '2027-01-01', ky_nay: '1C26THU', nam_sau: 2027, ky_sau: '1C27THU' } };
var DU = { 'vagabond.ban_hang.cai_dat_cuoi_ngay': { message: CD },
  'vagabond.ban_hang.kiem_ky_hieu_hddt': { message: { ky_nay: '1C26THU', co_nay: 1, ky_sau: '1C27THU', co_sau: 0 } } };
async function mo(t) {
  await t.click('.gt[data-nhom="KHAC"]');
  await t.waitForSelector('[data-go="CDCN"]', { timeout: 8000 });
  await t.click('[data-go="CDCN"]');
  await t.waitForSelector('#cdThueDen');
}
async function cuon(t) { await t.evaluate(function () { document.getElementById('cdThueDen').scrollIntoView({ block: 'center' }); }); await t.waitForTimeout(400); }
module.exports = [
  { ten: '1020-1-the-thue', cho: '.gwrap', du_lieu: DU, mo: async function (t) { await mo(t); await cuon(t); } },
  { ten: '1020-2-kiem-dai', cho: '.gwrap', du_lieu: DU, mo: async function (t) { await mo(t); await t.click('#cdKyHieuKiem'); await t.waitForTimeout(500); await cuon(t); } },
  { ten: '1020-3-gia-han', cho: '.gwrap', du_lieu: DU, mo: async function (t) { await mo(t); await t.fill('#cdThueDen', '2027-06-30'); await t.dispatchEvent('#cdThueDen', 'change'); await t.click('#cdLuu'); await t.waitForTimeout(600); } },
];
