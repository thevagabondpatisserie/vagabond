/* v754 nút Điền từ chat trên thẻ Tạo đơn: chụp bằng ĐÚNG app_bep.js với máy chủ giả.
 * Dùng lại dữ liệu bịa của kich_ban_751_tao_don.cjs (gốc là kich_ban_729_hop_thu.cjs), thêm khoá trợ lý
 * và lời trả Điền từ chat. Không lấy dữ liệu từ site thật.
 *
 *   node cong_cu/ui_b/chup.cjs --kich-ban cong_cu/ui_b/kich_ban_754_dien_tu_chat.cjs --che-do bat \
 *     --khung 390x844 --ra /tmp/anh754
 */
'use strict';
var K751 = require('./kich_ban_751_tao_don.cjs');
var GOC = K751.filter(function (m) { return m.ten === 'tao-don-thieu'; })[0];

function sao(x) { return JSON.parse(JSON.stringify(x)); }
var DU = sao(GOC.du_lieu);
var mo = DU['vagabond.hop_thu_don.mo_tao_don'].message;
mo.ai = 1;
mo.p.mon = []; mo.p.ten = ''; mo.p.sdt = ''; mo.p.ngay = ''; mo.p.loi_chuc = '';
DU['vagabond.hop_thu_don.xem_tong'].message.thieu = ['Chưa chọn cửa hàng làm và giao bánh.'];
DU['vagabond.hop_thu_don.xem_tong'].message.o_thieu = ['cua_hang'];
var m0 = sao((GOC.du_lieu['vagabond.hop_thu_don.mo_tao_don'].message.p.mon || [])[0] || { ma: 'M1', ten: 'Bánh Mẫu', gia: 450000, anh: '' });
m0.sl = 1;
DU['vagabond.hop_thu_don.dien_tu_chat'] = { message: { dien: {
  ten: 'Chị Minh Hoạ', sdt: '0900000456', dia_chi: '12 Đường Minh Hoạ, Phường Giả Định, Thành phố Hồ Chí Minh',
  ngay: '2026-12-24', khung_gio: (mo.khung_gio || ['13h - 15h'])[2] || '13h - 15h', mon: [m0], loi_chuc: 'Merry Christmas' },
  chua_khop: ['Nến số 3'] } };

async function moTaoDon(t) { await GOC.mo(t); }

module.exports = [
  { ten: 'nut-dien-tu-chat', cho: '.gwrap', du_lieu: DU, mo: async function (t) { await moTaoDon(t); await t.waitForSelector('[data-dienai]'); await t.waitForTimeout(300); } },
  /* Chờ thông báo (6 giây) tắt rồi mới chụp. */
  { ten: 'da-dien-tu-chat', cho: '.gwrap', du_lieu: DU, mo: async function (t) {
    await moTaoDon(t); await t.click('[data-dienai]'); await t.waitForSelector('.hk-ai'); await t.waitForTimeout(6800);
  } },
  { ten: 'da-dien-tu-chat-mon', cho: '.gwrap', du_lieu: DU, mo: async function (t) {
    await moTaoDon(t); await t.click('[data-dienai]'); await t.waitForSelector('.hk-ai'); await t.waitForTimeout(6800);
    await t.evaluate(function () { var w = document.querySelector('[data-themmon]'); if (w) w.scrollIntoView({ block: 'center' }); });
    await t.waitForTimeout(400);
  } },
  { ten: 'da-dien-tu-chat-duoi', cho: '.gwrap', du_lieu: DU, mo: async function (t) {
    await moTaoDon(t); await t.click('[data-dienai]'); await t.waitForSelector('.hk-ai'); await t.waitForTimeout(6800);
    await t.evaluate(function () { var w = document.querySelector('#hk_loi_chuc'); if (w) w.scrollIntoView({ block: 'center' }); });
    await t.waitForTimeout(400);
  } }
];
