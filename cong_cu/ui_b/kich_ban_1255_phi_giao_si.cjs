/* v1255: phí giao của đơn sỉ dưới mức miễn phí: dòng Phí giao trong đơn, nút Điền phí giao trên thẻ, ô phí máy tra sẵn.
 * Chụp bằng ĐÚNG app_bep.js với máy chủ giả, dữ liệu bịa. Nền là kịch bản đơn sỉ (1253).
 *
 *   node cong_cu/ui_b/chup.cjs --kich-ban cong_cu/ui_b/kich_ban_1255_phi_giao_si.cjs --che-do bat --khung 390x844 --ra /tmp/anh1255
 */
'use strict';
var GOC = require('./kich_ban_745_so_don.cjs')[0], CU = require('./kich_ban_1253_don_si_gon.cjs')[1];
function canh(ten, phi, mo) {
  var d = JSON.parse(JSON.stringify(CU.du_lieu)), ds = d['vagabond.so_don.danh_sach'].message.rows[0], don = d['vagabond.banh_si.xem_don'].message;
  don.dong = don.dong.slice(0, 2).map(function (m) { return Object.assign({}, m, { sl: 20, tien: 20 * m.gia }); });
  var hang = don.dong.reduce(function (t, m) { return t + m.tien; }, 0);
  Object.assign(don, { so_cai: 40, tien_hang: hang, phi_giao: phi || 0, phi_tt: phi ? 'co_phi' : 'chua_ro', tong: hang + (phi || 0), vat: Math.round((hang + (phi || 0)) * 8 / 108) });
  ds.mon = don.dong.map(function (m) { return { ma: m.ma, ten: m.ten, sl: m.sl, anh: m.anh }; });
  ds.tien = ds.tong = don.tong;
  if (!phi) { ds.cho_phi = 1; ds.phan_cong = 0; }
  d['vagabond.si_phi_giao.goi_y'] = { message: { trang_thai: 'chinh_xac', phi: 45000, nguong: 3000000 } };
  return Object.assign({}, GOC, { ten: ten, du_lieu: d, mo: async function (t) { await GOC.mo(t); await mo(t); await t.waitForTimeout(500); } });
}
async function don(t) {
  await t.click('[data-sddthe$="BSI26110021"]', { position: { x: 30, y: 20 } });
  await t.waitForSelector('[data-bsiphi]');
  await t.evaluate(function () { document.querySelector('[data-bsiphi]').scrollIntoView({ block: 'center' }); });
}
module.exports = [
  canh('phi-ds', 0, async function (t) { await t.evaluate(function () { document.querySelector('[data-sddthe]').scrollIntoView({ block: 'start' }); }); }),
  canh('phi-co', 45000, don),
  canh('phi-thieu', 0, don),
  canh('phi-dien', 0, async function (t) { await don(t); await t.click('[data-bsiphi]'); await t.waitForFunction(function () { return /Hãng giao báo/.test((document.getElementById('bsiPhiGhi') || {}).textContent || ''); }); }),
];
