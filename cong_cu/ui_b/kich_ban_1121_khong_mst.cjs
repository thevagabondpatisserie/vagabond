/* v1121 xuất hoá đơn cho khách không có mã số thuế, chụp bằng ĐÚNG app_bep.js với máy chủ giả, dữ liệu bịa.
 *   node cong_cu/ui_b/chup.cjs --kich-ban cong_cu/ui_b/kich_ban_1121_khong_mst.cjs --che-do bat --khung 390x844 --ra /tmp/anh1121 */
'use strict';
var GOC = require('./kich_ban_751_tao_don.cjs').filter(function (x) { return x.ten === 'tao-don-thieu'; })[0];
var DU = JSON.parse(JSON.stringify(GOC.du_lieu)), CQ = { mst: '', ten_cty: 'Uỷ ban nhân dân Phường Mẫu', dia_chi: '1 Đường Giả, Phường Mẫu', email: 'vanphong@vidu.test', mac_dinh: 1, so_lan: 2, lan_cuoi: '2026-12-20', ma: 'R1' };
var m = DU['vagabond.hop_thu_don.mo_tao_don'].message;
m.cong_ty = [CQ, { mst: '0100000001', ten_cty: 'Công ty TNHH Mẫu', dia_chi: '2 Đường Giả', email: '', mac_dinh: 0, so_lan: 1, lan_cuoi: '2026-11-02', ma: '' }];
Object.assign(m.p, { vat: 1, mst: '', ten_cty: CQ.ten_cty, dia_chi_cty: CQ.dia_chi, email_hd: CQ.email });
module.exports = [
  { ten: 'the-tao-don', cho: '.gwrap', du_lieu: DU, mo: async function (t) {
    await GOC.mo(t);
    await t.evaluate(function () { document.querySelector('[data-o="mst"]').scrollIntoView({ block: 'center' }); });
    await t.waitForTimeout(400);
  } }
];
