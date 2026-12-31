/* v1311: Chữ ký của tôi ở màn Tài khoản: ký trên màn hình, chụp chữ ký để máy bỏ nền. Dữ liệu giả, chữ ký là nét vẽ bằng máy.
 *   node cong_cu/ui_b/chup.cjs --kich-ban cong_cu/ui_b/kich_ban_1311_chu_ky.cjs --che-do bat --khung 390x844 --ra <thư mục> */
'use strict';
var P = 'vagabond.chu_ky_nguoi.';
var NET = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 320 110"><path fill="none" stroke="#101214" stroke-width="5" stroke-linecap="round" stroke-linejoin="round" d="M12 60C30 90 44 96 52 60S64 4 66 12 52 88 70 88 96 20 112 24s8 62 22 60 12-50 26-50 6 46 20 46 14-34 28-34 10 26 26 20 20-16 44-18M20 100L300 84"/></svg>';
var ANH = 'data:image/svg+xml;base64,' + Buffer.from(NET).toString('base64');
function dl(co) {
  var x = {};
  x[P + 'cua_toi'] = { message: { anh: co ? ANH : '', can: 1 } };
  x[P + 'luu'] = { message: { anh: ANH } };
  x[P + 'tach_anh'] = { message: { anh: ANH } };
  return x;
}
async function mo(t) { await t.goto('http://vgb.thu/tai-khoan-cua-toi'); await t.waitForSelector('#acKyTay'); await t.waitForTimeout(300); }
async function ky(t) {
  await mo(t); await t.click('#acKyTay'); await t.waitForSelector('#nqCv');
  var o = await (await t.$('#nqCv')).boundingBox();
  var d = [[30, 80], [55, 110], [70, 60], [82, 25], [78, 100], [100, 105], [125, 45], [140, 95], [165, 60], [180, 92], [205, 62], [225, 86], [270, 70]];
  await t.mouse.move(o.x + d[0][0], o.y + d[0][1]); await t.mouse.down();
  for (var i = 1; i < d.length; i++) await t.mouse.move(o.x + d[i][0], o.y + d[i][1], { steps: 4 });
  await t.mouse.up(); await t.waitForTimeout(150);
}
async function chup(t) {
  await mo(t);
  var b = await t.screenshot({ clip: { x: 0, y: 0, width: 200, height: 120 } });
  await t.setInputFiles('#acKyTep', { name: 'chu-ky.png', mimeType: 'image/png', buffer: b });
  await t.waitForSelector('[data-kyok]'); await t.waitForTimeout(200);
}
module.exports = [
  { ten: '1-chua-co', cho: '.gwrap', mo: mo, du_lieu: dl(0) },
  { ten: '2-ky-tay', cho: '.gwrap', mo: ky, du_lieu: dl(0) },
  { ten: '3-xem-lai-anh-chup', cho: '.gwrap', mo: chup, du_lieu: dl(0) },
  { ten: '4-da-co', cho: '.gwrap', mo: mo, du_lieu: dl(1) }
];
