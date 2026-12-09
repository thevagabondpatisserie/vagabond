/* v759 Sổ địa chỉ trên thẻ Tạo đơn giữ địa chỉ trợ lý điền: dòng "Đang chọn cho đơn này" đứng đầu sổ.
 * Chụp bằng ĐÚNG app_bep.js với máy chủ giả; dữ liệu bịa từ kich_ban_729_hop_thu.cjs, không lấy từ site thật.
 *
 *   node cong_cu/ui_b/chup.cjs --kich-ban cong_cu/ui_b/kich_ban_759_so_dia_chi.cjs --che-do bat \
 *     --khung 390x844 --ra /tmp/anh759
 */
'use strict';
var K729 = require('./kich_ban_729_hop_thu.cjs');
var GOC_TD = K729.filter(function (m) { return m.ten === 'tao-don'; })[0];

var DU = JSON.parse(JSON.stringify(GOC_TD.du_lieu));
var p = DU['vagabond.hop_thu_don.mo_tao_don'].message.p;
p.ma_dia_chi = ''; p.ten_dc = ''; p.dia_chi = 'Toà Nhà Minh Hoạ, 32A Đường Mẫu, Phường Giả Định'; p.phuong = '';
p.ai_dien = ['dia_chi', 'ten_nhan', 'sdt_nhan'];

DU['vagabond.hop_thu_don.mo_tao_don'].message.ai = 1;
DU['vagabond.hop_thu_don.dien_tu_chat'] = { message: { dien: {}, chua_khop: [], goi_y_mon: [{ ten: 'Panettone', sl: 1, ds: [
  { ma: 'M1', ten: 'Classic Panettone 680gr', gia: 780000, anh: '' }, { ma: 'M9', ten: 'Panettone Mini 250gr', gia: 320000, anh: '' }] }] } };

module.exports = [
  { ten: 'o-ai-dien-xanh', cho: '.gwrap', du_lieu: DU, mo: async function (t) {
    await GOC_TD.mo(t); await t.waitForSelector('[data-sodc]');
    await t.evaluate(function () { var w = document.querySelector('[data-sodc]'); if (w) w.scrollIntoView({ block: 'start' }); });
    await t.waitForTimeout(400);
  } },
  { ten: 'goi-y-mon', cho: '.gwrap', du_lieu: DU, mo: async function (t) {
    await GOC_TD.mo(t); await t.waitForSelector('[data-dienai]'); await t.click('[data-dienai]');
    await t.waitForSelector('[data-goiy]');
    await t.evaluate(function () { var w = document.querySelector('[data-goiy]'); if (w) w.scrollIntoView({ block: 'center' }); });
    await t.waitForTimeout(6800);   /* chờ thông báo tắt */
  } },
  { ten: 'so-dia-chi-ai-dien', cho: '.gwrap', du_lieu: DU, mo: async function (t) {
    await GOC_TD.mo(t); await t.waitForSelector('[data-sodc]'); await t.click('[data-sodc]');
    await t.waitForSelector('[data-giu]'); await t.waitForTimeout(400);
  } },
  { ten: 'so-dia-chi-luu', cho: '.gwrap', du_lieu: DU, mo: async function (t) {
    await GOC_TD.mo(t); await t.waitForSelector('[data-sodc]'); await t.click('[data-sodc]');
    await t.waitForSelector('[data-giusua]'); await t.click('[data-giusua]');
    await t.waitForSelector('[data-luu]'); await t.waitForTimeout(400);
  } }
];
