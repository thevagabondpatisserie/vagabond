/* v1251 Cài đặt Tin Zalo của giám đốc, phần Nhóm bếp gửi giấy. Dữ liệu bịa.
 *   node cong_cu/ui_b/chup.cjs --kich-ban cong_cu/ui_b/kich_ban_1251_nhom_bep.cjs --che-do bat --khung 390x844 --ra /tmp/anh1251 */
'use strict';
var goc = require('./kich_ban_1222_zalo_hen.cjs')[1];
function mo(them) {
  return async function (t) {
    await goc.mo(t); await t.click('[data-hzlcai]'); await t.waitForSelector('[data-hzgmo]');
    if (them) { await t.click('[data-hzgmo]'); await t.waitForSelector('[data-hzgk]'); }
    await t.$eval('#hzlGy', function (e) { e.scrollIntoView({ block: 'center' }); }); await t.waitForTimeout(500);
  };
}
var dl = Object.assign({}, goc.du_lieu, { 'vagabond.giay_bep_zalo.khung': { message: { du: 1, ds: ['VGB • VH • Bếp Mẫu', 'VGB • BP • Mẫu Bán hàng', 'Nhóm Vận hành Mẫu'].map(function (t, i) { return { k: 'g' + i, ten: t, chon: i === 1 ? 0 : 1 }; }) } } });
module.exports = [{ ten: 'v1251-1-chua-chon', cho: '.gwrap', mo: mo(0), du_lieu: dl }, { ten: 'v1251-2-chon-nhom', cho: '.gwrap', mo: mo(1), du_lieu: dl }];
