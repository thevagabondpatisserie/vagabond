/* v1197 chuông báo tin khách: nút chuông trên Madeleine, bảng chọn tiếng, và tin mới thì kêu cả khi đã sang màn khác.
 * Dữ liệu bịa của kịch bản 729.
 *   node cong_cu/ui_b/chup.cjs --kich-ban cong_cu/ui_b/kich_ban_1197_chuong_tin.cjs --che-do bat --khung 390x844,1366x768 --ra /tmp/anh1197
 */
'use strict';
var chat = require('./kich_ban_729_hop_thu.cjs')[0];
var DU = Object.assign({}, chat.du_lieu, { 'vagabond.hop_thu_khach.nhip': { message: { n: 'a', k: 'a', kr: '' } } });
function canh(ten, lam) { return { ten: ten, cho: '.gwrap', du_lieu: DU, mo: lam }; }
module.exports = [
  canh('chuong-nut', async function (t) { await chat.mo(t); }),
  canh('chuong-bang', async function (t) {
    await chat.mo(t); await t.click('[data-tinchuong]'); await t.waitForSelector('#gmbChonChuong [data-tinmau]'); await t.waitForTimeout(300);
    var k = await t.evaluate(function () {
      return { cao: Math.min.apply(null, Array.prototype.map.call(document.querySelectorAll('#gmbChonChuong button'), function (b) { return b.offsetHeight; })), tran: document.documentElement.scrollWidth - innerWidth };
    });
    if (k.cao < 44 || k.tran > 0) throw new Error('nút thấp hoặc tràn ' + JSON.stringify(k));
  }),
  canh('chuong-tat', async function (t) {
    await chat.mo(t); await t.click('[data-tinchuong]'); await t.click('[data-tinmau="tat"]'); await t.waitForTimeout(200);
    var k = await t.evaluate(function () { return [localStorage.getItem('vgb_tin_mau_bao'), document.querySelector('[data-tinchuong]').title, !!document.querySelector('[data-tinnghe]')]; });
    if (k[0] !== 'tat' || k[1].indexOf('đang tắt') < 0 || k[2]) throw new Error('chưa tắt ' + JSON.stringify(k));
  })
];
