/* v862 (#793 Gỡ cấn): hộp xác nhận Gỡ hoá đơn đã nối ghi số trước và sau; tờ nằm trong vùng sổ
 * đã khoá thì không có nút, ghi lý do. Dùng lại màn giả của v830. Dữ liệu bịa.
 *   node cong_cu/ui_b/chup.cjs --kich-ban cong_cu/ui_b/kich_ban_862_go_can.cjs --che-do bat \
 *     --khung 390x844 --ra /tmp/anh862
 */
'use strict';
var goc = require('./kich_ban_830_go_hoa_don.cjs');
function voi(them) {
  var dl = Object.assign({}, goc[0].du_lieu);
  var rows = dl['vagabond.coc_app.go_duoc'].message.rows.map(function (r) { return Object.assign({}, r, them(r)); });
  dl['vagabond.coc_app.go_duoc'] = { message: { rows: rows } };
  return dl;
}
var SO = voi(function (r) { return { xem_truoc: { tien: r.tien, hd_truoc: 0, hd_sau: r.tien, pe_truoc: 0, pe_sau: r.tien }, khoa: '' }; });
var KHOA = voi(function () { return { khoa: 'Phiếu chi ngày 05/11/2026 nằm trong vùng sổ đã khoá đến 30/11/2026. Kế toán trưởng mở khoá ở Cài đặt, mục Khoá sổ, rồi gỡ lại.' }; });
async function denXacNhan(t) {
  await goc[0].mo(t);
  await t.click('#pvGoHd');
  await t.waitForSelector('[data-hc]');
  await t.click('[data-hc="HDM-26-11-0002"]');
  await t.waitForSelector('#hqIn');
  await t.fill('#hqIn', 'Nối nhầm, đúng ra phiếu trả trước ngày 05/11');
  await t.click('[data-hqok]');
  await t.waitForSelector('[data-hkok]');
  await t.waitForTimeout(400);
  var chu = await t.evaluate(function () { return Array.prototype.map.call(document.querySelectorAll('.shb, .sh, .hk'), function (x) { return x.textContent; }).join(' | '); });
  if (chu.indexOf('1.650.000') < 0 || chu.indexOf('Hoá đơn còn nợ') < 0) throw new Error('hộp xác nhận thiếu số trước sau: ' + chu);
}
module.exports = [
  { ten: 'v862-xac-nhan-go', cho: '.gwrap', du_lieu: SO, mo: denXacNhan },
  { ten: 'v862-so-da-khoa', cho: '.gwrap', du_lieu: KHOA, mo: function (t) { return goc[0].mo(t, '[data-gokhoa]'); } }
];
