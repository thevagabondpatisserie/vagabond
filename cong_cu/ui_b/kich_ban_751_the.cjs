/* v751 thẻ Tạo đơn khi bật Lên đơn chat vào ERP: Thẻ qua link chọn được, đơn đã lên
 * trả thẻ có nút Gửi link thẻ. Dùng lại dữ liệu bịa của kich_ban_729_hop_thu.cjs.
 *
 *   node cong_cu/ui_b/chup.cjs --kich-ban cong_cu/ui_b/kich_ban_751_the.cjs --che-do bat \
 *     --khung 390x844 --ra /tmp/anh751
 */
'use strict';
var goc = require('./kich_ban_729_hop_thu.cjs');
var tao = goc.filter(function (x) { return x.ten === 'tao-don'; })[0];
var DL = JSON.parse(JSON.stringify(tao.du_lieu));
var m = DL['vagabond.hop_thu_don.mo_tao_don'].message;
m.erp = 1;
m.p.thanh_toan = 'the';
m.thanh_toan.forEach(function (x) { x.dung = 1; });
m.da_len = [{ name: 'DHT-00000', ma_don: 'CHT2612D0007', tong: 1639000, gui_luc: '2026-11-20 09:20:00', link_tt: '', phieu_dat: 'SAL-ORD-GIA-7', the: 1 }];
async function cuonToi(t, chu) {
  await t.evaluate(function (c) {
    var x = Array.prototype.slice.call(document.querySelectorAll('#vgb *')).filter(function (e) { return e.children.length === 0 && (e.innerText || '').indexOf(c) >= 0; })[0];
    if (x) x.scrollIntoView({ block: 'start' });
  }, chu);
  await t.waitForTimeout(300);
}
module.exports = [
  { ten: 'tao-don-751-dau', cho: '.gwrap', du_lieu: DL, mo: async function (t) { await tao.mo(t); } },
  { ten: 'tao-don-751-the', cho: '.gwrap', du_lieu: DL, mo: async function (t) { await tao.mo(t); await cuonToi(t, 'Thẻ qua link'); } }
];
