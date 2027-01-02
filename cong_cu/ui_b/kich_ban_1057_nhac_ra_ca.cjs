/* v1057: hết ca hỏi "Về bây giờ hay còn làm tiếp", mở từ thông báo, mời bật thông báo. Dữ liệu giả.
 *   node cong_cu/ui_b/chup.cjs --kich-ban cong_cu/ui_b/kich_ban_1057_nhac_ra_ca.cjs --che-do bat --khung 390x844 --ra <thư mục> */
'use strict';
var cu = require('./kich_ban_1022_cham_hoi.cjs');
var GOC = cu.filter(function (m) { return m.ten === '2-ra-tre'; })[0], CUA_TOI = 'vagabond.cham_cong.cua_toi';
function d(gio, con) {
  var x = JSON.parse(JSON.stringify(GOC.du_lieu));
  Object.assign(x[CUA_TOI].message, { bay_gio: '2026-12-01 ' + gio, hoi: { k: 'ra', ma: 'L-01', ten: 'Ca Sáng', het: '17:00', con: con, tc: 1 } });
  x[CUA_TOI].message.ca.ma = 'L-01';
  return x;
}
async function tuThongBao(t) { await t.goto('http://vgb.thu/cham-cong?ca=L-01'); await t.waitForSelector('[data-ccy]'); await t.waitForTimeout(400); }
module.exports = [
  { ten: '1-vua-het-ca', cho: '.gwrap', mo: tuThongBao, du_lieu: d('17:03', -4) },
  { ten: '2-qua-30-phut', cho: '.gwrap', mo: GOC.mo, du_lieu: d('18:20', -80) }
];
