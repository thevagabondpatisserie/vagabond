/* v860 (#793) màn Đơn hàng: số to là đơn còn phải làm, dòng dưới là tổng của phạm vi.
 * Ngày 20/11 giả: 24 đơn, 16 đã giao, 8 chưa giao (5 chờ giao, 2 cần xử lý, 1 chờ thanh toán).
 * Dữ liệu bịa, không lấy từ site thật.
 *
 *   node cong_cu/ui_b/chup.cjs --kich-ban cong_cu/ui_b/kich_ban_860_con_phai_lam.cjs --che-do bat \
 *     --khung 390x844 --ra /tmp/anh860
 */
'use strict';
var goc = require('./kich_ban_745_so_don.cjs');
var dl = JSON.parse(JSON.stringify(goc[0].du_lieu));
var NHAN = { cho_tt: 'Chờ thanh toán', cho_giao: 'Chờ giao', can_xu: 'Cần xử lý', da_giao: 'Đã giao' };
var NHOM = { cho_tt: 'tra', cho_giao: 'gan', can_xu: 'xu', da_giao: 'xong' };
var rows = [];
function don(i, tt) {
  return { khoa: 'chat:DHT-1' + String(i).padStart(4, '0'), nguon: 'chat', nhan_nguon: 'Chat', ma: 'DHT-1' + String(i).padStart(4, '0'),
    ngay: '2026-11-20', gio: (7 + (i % 12)) + 'h - ' + (9 + (i % 12)) + 'h', khach: 'Khách giả ' + i, sdt: '0900000000',
    mon: [{ ma: i % 2 ? 'M-PAN' : 'M-CRO', ten: i % 2 ? 'Classic Panettone 680gr' : 'Croissant bơ', sl: i % 2 ? 1 : 6 }],
    diem: 'SALES', tu_lay: 1, dia_chi: '', tt: tt, nhom: NHOM[tt], nhan_tt: NHAN[tt], mo: 'X', man: 'HTK', pancake_id: '', tien: null, ghi_chu: '',
    thu: tt === 'da_giao' ? 0 : 200000, loi_chuc: '', sales: '', tre: 0 };
}
for (var i = 0; i < 16; i++) rows.push(don(i, 'da_giao'));
['cho_giao', 'cho_giao', 'cho_giao', 'cho_giao', 'cho_giao', 'can_xu', 'can_xu', 'cho_tt'].forEach(function (t, j) { rows.push(don(16 + j, t)); });
dl['vagabond.so_don.danh_sach'].message.rows = rows;

async function mo(t) {
  await goc[0].mo(t);
  await t.evaluate(function () {
    var c = Array.prototype.slice.call(document.querySelectorAll('button,[role=button],.chip,.pchip')).filter(function (x) { return (x.innerText || '').trim().indexOf('Hôm nay') === 0; })[0];
    if (c) c.click();
  });
  await t.waitForSelector('[data-sddcon]', { timeout: 10000 });
  await t.waitForTimeout(500);
  var chu = await t.evaluate(function () { return document.querySelector('[data-sddcon]').innerText + ' | ' + document.querySelector('[data-sddphamvi]').innerText; });
  if (chu.indexOf('8 đơn còn phải làm') < 0 || chu.indexOf('24 đơn') < 0) throw new Error('đầu màn sai: ' + chu);
}
module.exports = [
  { ten: 'con-phai-lam', cho: '.gwrap', du_lieu: dl, mo: mo },
  { ten: 'loc-rong', cho: '.gwrap', du_lieu: dl, mo: async function (t) {
    await mo(t);
    await t.fill('#sddDsTim', 'không có ai');
    await t.waitForTimeout(500);
    await t.evaluate(function () { var e = document.querySelector('#sddDs'); if (e) e.scrollIntoView(); });
    await t.waitForTimeout(300);
  } }
];
