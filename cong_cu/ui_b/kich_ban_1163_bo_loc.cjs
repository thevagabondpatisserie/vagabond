/* v1163: nút Bỏ lọc và dấu X trong ô tìm, thử trên màn Đơn hàng thật với máy chủ giả (dữ liệu bịa của kịch bản 745).
 *   node cong_cu/ui_b/chup.cjs --kich-ban cong_cu/ui_b/kich_ban_1163_bo_loc.cjs --che-do bat --khung 390x844,1247x821 --ra /tmp/anh1163
 */
'use strict';
var nen = require('./kich_ban_745_so_don.cjs')[0];
async function mo(t) {
  await t.fill('.vgbtim', 'đơn hàng');
  await t.waitForSelector('#vgbKQ [data-go="QLDT"]');
  await t.click('#vgbKQ [data-go="QLDT"]');
  await t.waitForSelector('[data-sddso]', { timeout: 10000 });
  await t.waitForTimeout(400);
}
async function chon(t, ten, chip) {
  await t.click('.lcg-n[title="' + ten + '"]'); await t.waitForTimeout(150);
  await t.click('[data-dscc="' + chip + '"]'); await t.waitForTimeout(300);
}
function doc(t) {
  return t.evaluate(function () {
    return { dam: document.querySelectorAll('.lcg-n.posc-on').length, x: document.querySelectorAll('.lcg-x').length, tim: document.getElementById('sddDsTim').value, don: document.querySelectorAll('[data-sddthe]').length };
  });
}
async function dangLoc(t) { await mo(t); await chon(t, 'Điểm', 'diem|TCV'); await chon(t, 'Nguồn', 'nguon|chat'); }
/* Chạm đúng chỗ vẽ dấu X: 20 điểm tính từ mép phải ô. */
async function bamX(t, o) { var b = await t.locator(o).boundingBox(); await t.mouse.click(b.x + b.width - 20, b.y + b.height / 2); await t.waitForTimeout(300); }
function canh(ten, lam) { return { ten: ten, cho: '.gwrap', du_lieu: nen.du_lieu, mo: lam }; }
module.exports = [
  canh('bo-loc-dang-loc', async function (t) {
    await dangLoc(t);
    await t.fill('#sddDsTim', 'nam'); await t.waitForTimeout(200);
    var k = await doc(t); if (k.x !== 1 || k.dam < 2) throw new Error('chưa đúng trạng thái đang lọc ' + JSON.stringify(k));
    var cao = await t.evaluate(function () { var r = document.querySelector('.lcg-x').getBoundingClientRect(); return [r.height, r.left, document.documentElement.scrollWidth - innerWidth]; });
    if (cao[0] < 44 || cao[1] < 0 || cao[2] > 0) throw new Error('nút Bỏ lọc nhỏ hoặc tràn ' + cao);
  }),
  canh('bo-loc-da-bo', async function (t) {
    await dangLoc(t);
    await t.fill('#sddDsTim', 'nam'); await t.waitForTimeout(200);
    var truoc = await doc(t);
    await t.click('.lcg-x'); await t.waitForTimeout(500);
    var sau = await doc(t); if (sau.x || sau.dam || sau.tim || sau.don <= truoc.don) throw new Error('chưa bỏ hết lọc ' + JSON.stringify([truoc, sau]));
  }),
  canh('bo-loc-x-o-tim', async function (t) {
    await dangLoc(t);
    await t.fill('#sddDsTim', 'zzz'); await t.waitForTimeout(200);
    await bamX(t, '#sddDsTim');
    var k = await doc(t); if (k.tim || !k.don || k.dam < 2) throw new Error('dấu X ô tìm phải chỉ xoá chữ, giữ bộ lọc ' + JSON.stringify(k));
  }),
  canh('bo-loc-trang-chu', async function (t) {
    await t.fill('.vgbtim', 'đơn hàng'); await t.waitForSelector('#vgbKQ [data-go="QLDT"]');
    await bamX(t, '.vgbtim');
    if (await t.evaluate(function () { return document.querySelector('.vgbtim').value || document.querySelector('#vgbKQ [data-go="QLDT"]') ? 1 : 0; })) throw new Error('ô tìm trang chủ chưa xoá');
    await t.fill('.vgbtim', 'kho'); await t.waitForTimeout(300);
  })
];
