/* v1079: công tắc Nhân viên vào ca, ra ca và Chi tiết ca mở từ thông báo. Dữ liệu giả.
 *   node cong_cu/ui_b/chup.cjs --kich-ban cong_cu/ui_b/kich_ban_1079_bao_cham_cong.cjs --che-do bat --khung 390x844 --ra <thư mục> */
'use strict';
var ns = require('./kich_ban_823_bang_cong.cjs'), DL = ns[1].du_lieu;
function du() {
  return Object.assign({}, DL, {
    'vagabond.thong_bao.tinh_hinh': { message: { may_cua_toi: 1, hoi_vi_tri: 0, co_thu_vien: 1, co_khoa: 1, tong_may: 20 } },
    'vagabond.chuong_chat.cua_toi': { message: { la_sales: 1, bat: 1, cho_phut: 2, gian_phut: 10, gio_tu: 7, gio_den: 22 } },
    'vagabond.bao_cham_cong.cua_toi': { message: { nhan: 1, giam_doc: 1, bat: 1 } }
  });
}
module.exports = [
  { ten: '1-cong-tac', cho: '.gwrap', du_lieu: du(), mo: async function (t) { await t.goto('http://vgb.thu/thong-bao'); await t.waitForSelector('#tbChamCong'); await t.locator('#tbChamCong').scrollIntoViewIfNeeded(); await t.waitForTimeout(400); } },
  { ten: '2-mo-tu-thong-bao', cho: '.gwrap', du_lieu: du(), mo: async function (t) { await t.goto('http://vgb.thu/bang-cham-cong?ca=LC-MAU-01'); await t.waitForSelector('[data-bccaluu]'); await t.waitForTimeout(400); } }
];
