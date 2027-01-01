/* v1367: màn hoá đơn của bàn khi máy có màn hình phụ mà chưa mở: nhắc ngay dưới Khách thanh toán bằng gì.
 *   node cong_cu/ui_b/chup.cjs --kich-ban cong_cu/ui_b/kich_ban_1367_man_khach.cjs --che-do bat --khung 390x844 --ra /tmp/anh1367 */
'use strict';
var goc = require('./kich_ban_1114_tam_tinh_diem.cjs').filter(function (m) { return m.ten === '1114-2-bill'; })[0];
module.exports = [Object.assign({}, goc, { ten: '1367-1-nhac-mo', mo: async function (t) {
  await t.evaluate(function () { Object.defineProperty(screen, 'isExtended', { value: true, configurable: true }); });
  await goc.mo(t);
  await t.$eval('#cfdOBill', function (o) { o.scrollIntoView({ block: 'center' }); });
}, kiem: async function (t) {
  return (await goc.kiem(t)).concat(await t.evaluate(function () {
    var n = document.querySelector('#cfdOBill #cfdMoNut'), r = n && n.getBoundingClientRect();
    return !n ? ['thiếu lời nhắc màn hình khách'] : r.height < 43.5 ? ['nút Mở cao ' + r.height] : [];
  }));
} })];
