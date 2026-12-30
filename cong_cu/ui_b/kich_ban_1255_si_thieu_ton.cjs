/* v1255: giao đơn sỉ khi kho thiếu bánh: sheet nói trước, đơn đã giao hiện món còn chờ. Dữ liệu bịa. */
'use strict';
var K = require('./kich_ban_1253_don_si_gon.cjs'), GOC = K[1];
function canh(ten, sua, mo) {
  var d = JSON.parse(JSON.stringify(GOC.du_lieu)); sua(d['vagabond.banh_si.xem_don'].message);
  return Object.assign({}, GOC, { ten: ten, du_lieu: d, mo: async function (t) { await GOC.mo(t); await mo(t); await t.waitForTimeout(500); } });
}
module.exports = [
  canh('giao', function (r) { r.van_don.trang_thai = 'Đã giao'; }, async function (t) { await t.click('text=Giao hàng và xuất hoá đơn'); await t.waitForSelector('[data-bsigiaook]'); }),
  canh('cho-hang', function (r) { r.trang_thai = 'da_giao'; r.nhan = 'Đã giao'; r.hoa_don = 'HDB-26-11-00009'; r.han_no = '2026-12-05'; r.cho_hang = ['Croissant bơ 13 cái', 'Tiramisu ly 2 cái', 'Bánh su kem 6 cái', 'Tart chanh 4 cái']; },
    async function (t) { await t.evaluate(function () { var b = [].slice.call(document.querySelectorAll('.shb')).pop() || document.getElementById('sddCt'); if (b) b.scrollTop = 99999; }); }),
];
