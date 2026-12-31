/* v1235: nút Vào ca, Ra ca hình cánh cửa, 10 mẫu; nút khoá vì còn việc; chưa có hồ sơ; bấm thật thì cửa chạy. Dữ liệu giả.
 *   node cong_cu/ui_b/chup.cjs --kich-ban cong_cu/ui_b/kich_ban_1235_canh_cua.cjs --che-do bat --khung 390x844 --ra <thư mục>
 * Mười mẫu ra bằng cách đổi ngày của màn: ngày 13 tới 22 tháng 12 là trọn một vòng 10 mẫu. */
'use strict';
var CC = require('./kich_ban_nhan_su.cjs').filter(function (m) { return m.ten === 'cham-cong'; })[0], K = 'vagabond.cham_cong.cua_toi';
function d(ngay, them) {
  var x = JSON.parse(JSON.stringify(CC.du_lieu));
  Object.assign(x[K].message, { bay_gio: '2026-12-' + ngay + ' 05:52', chup_anh: 0, dong_y: { anh: 1, vi_tri: 0, thiet_bi: 1 } }, them);
  return x;
}
var RA = { nut: { viec: 'ra', chu: 'Ra ca' } };
function m(ten, dl, mo) { return { ten: ten, cho: '.gwrap', mo: mo || CC.mo, du_lieu: dl }; }
async function chay(t, ten) {
  await t.emulateMedia({ reducedMotion: 'no-preference' });
  await CC.mo(t);
  await t.evaluate('window.__cua = []; new MutationObserver(function () { var o = document.querySelector("[data-cccua]"); if (o) window.__cua.push(o.innerHTML); }).observe(document.querySelector("[data-cccua]"), { childList: true }); 0');
  await t.click('[data-cccham]'); await t.waitForTimeout(1600);
  var n = await t.evaluate('window.__cua.length');
  console.log('      ' + ten + ': cửa chạy ' + n + ' khung');
  if (n < 5) throw new Error('bấm chấm mà cửa không chạy');
}
module.exports = [];
for (var i = 13; i <= 22; i++) module.exports.push(m('vao-' + i, d(i)), m('ra-' + i, d(i, RA)));
module.exports.push(
  m('phat-sinh', d(12, { nut: { viec: 'vao', chu: 'Vào ca phát sinh' }, ca: null })),
  m('con-viec', d(13, Object.assign({ viec: { ds: [], xong: 0, tong: 1, con_chan: 1, con_ten: ['Đếm 10 món đầu ngày ở quầy bánh'], chan_bat: 1, cau_chan: 'Còn việc' } }, RA))),
  m('chua-ho-so', d(14, { co_ho_so: 0 })));
['Vào ca', 'Ra ca'].forEach(function (l, k) {
  var dl = d(15, k ? RA : {}); dl['vagabond.cham_cong.cham'] = { message: { ok: 1, loai: l, luc: '05:52' } };
  module.exports.push(m('bam-' + (k ? 'ra' : 'vao'), dl, function (t) { return chay(t, l); }));
});
