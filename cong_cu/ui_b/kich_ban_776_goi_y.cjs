/* v776 Gợi ý cho Sales, loại chat, tự điền nháp đơn: chụp bằng ĐÚNG app_bep.js với máy chủ giả.
 * Dùng lại dữ liệu bịa của kich_ban_729_hop_thu.cjs, thêm loại chat, bong bóng gợi ý, phần tự điền
 * và khung "Khách vừa đổi thông tin". Không lấy dữ liệu từ site thật.
 *
 *   node cong_cu/ui_b/chup.cjs --kich-ban cong_cu/ui_b/kich_ban_776_goi_y.cjs --che-do bat \
 *     --khung 360x780,390x844,1366x768 --ra /tmp/anh776
 */
'use strict';
var K729 = require('./kich_ban_729_hop_thu.cjs');

function sao(x) { return JSON.parse(JSON.stringify(x)); }
var DU = sao(K729[0].du_lieu);
var LOAI = [['Hỏi mua', 'va'], ['Chốt đơn', 'xa'], ['Khiếu nại', 'do'], ['Hỏi thông tin', 'vi'], ['Khác', 'xm']];
var ds = DU['vagabond.hop_thu_khach.danh_sach'].message;
ds.loai = ''; ds.dem_loai = { '': 42, 'Hỏi mua': 18, 'Chốt đơn': 9, 'Khiếu nại': 2, 'Hỏi thông tin': 8, 'Khác': 5 };
ds.loai_ds = LOAI.map(function (x) { return { ma: x[0], mau: x[1] }; });
ds.ds.forEach(function (r, i) { r.loai_chat = LOAI[i % 5][0]; r.loai_mau = LOAI[i % 5][1]; });
var mo = DU['vagabond.hop_thu_khach.mo'].message;
mo.goi_y = { bat: 1, tu_dien: 1, loai: 'Chốt đơn', tay: 0, loai_ai: 'Chốt đơn', mau: 'xa',
  loai_ds: LOAI.map(function (x) { return { ma: x[0], mau: x[1], giai_thich: 'Giải thích ' + x[0] }; }),
  tom_tat: 'Chị mua 2 Panettone làm quà, giao 24/12. Còn thiếu địa chỉ giao và số người nhận.',
  viec: [{ ma: 'hoi_thieu', chu: 'Hỏi phần còn thiếu', cau: 'Dạ chị cho em xin địa chỉ giao và số điện thoại người nhận ạ.' },
    { ma: 'gui_mon', chu: 'Gửi món Classic Panettone', mon: ['M1'], tim: 'Classic Panettone' },
    { ma: 'cau_mau', chu: 'Câu mẫu: Chào khách mới', ten: 'Chào khách mới' }],
  luc: '2026-11-20 09:28:00', dang_doc: 0 };
var cd = DU['vagabond.hop_thu_khach.cai_dat'].message;
cd.goi_y_bat = 1; cd.tu_dien_bat = 1;
var td = DU['vagabond.hop_thu_don.mo_tao_don'].message;
td.ai = 1; td.phien_ban = '2026-11-20 09:30:00';
td.p.ngay = td.p.ngay || '2026-12-24';
td.p.ai_tin = 'T2';
td.tu_dien = { bat: 1, kq: { tin: 'T3', luc: '2026-11-20 09:28:00', dien: { ngay: '2026-12-25', loi_chuc: 'Merry Christmas' }, goi_y_mon: [], chua_khop: [] } };
DU['vagabond.hop_thu_goi_y.ai_cho'] = { message: td.tu_dien };
DU['vagabond.hop_thu_don.luu_nhap'] = { message: { ok: 1, ma: 'DHT-1', thieu: [], o_thieu: [], phien_ban: '2026-11-20 09:31:00' } };

async function moHopThu(t) {
  await t.fill('.vgbtim', 'chat tư vấn');
  await t.waitForSelector('#vgbKQ .hub');
  await t.evaluate(function () {
    Array.prototype.slice.call(document.querySelectorAll('#vgbKQ .hub')).filter(function (x) { return (x.innerText || '').indexOf('Chat tư vấn khách') >= 0; })[0].click();
  });
  await t.waitForSelector('.hk-d, .hk-tb', { timeout: 10000 });
  await t.waitForTimeout(500);
}
async function moHoiThoai(t) {
  await moHopThu(t); await t.click('.hk-d'); await t.waitForSelector('.hk-gys'); await t.waitForTimeout(400);
  await t.evaluate(function () { document.querySelector('.hk-gys').scrollIntoView({ block: 'center' }); });
  await t.waitForTimeout(300);
}

module.exports = [
  { ten: 'loai-chat-danh-sach', cho: '.gwrap', du_lieu: DU, mo: moHopThu },
  { ten: 'goi-y-sales', cho: '.gwrap', du_lieu: DU, mo: moHoiThoai },
  { ten: 'loai-dau-hoi-thoai', cho: '.gwrap', du_lieu: DU, mo: async function (t) {
    await moHopThu(t); await t.click('.hk-d'); await t.waitForSelector('[data-loai]');
    await t.evaluate(function () { document.querySelector('.hk-dai').scrollIntoView({ block: 'start' }); }); await t.waitForTimeout(400);
  } },
  { ten: 'doi-loai-chat', cho: '.gwrap', du_lieu: DU, mo: async function (t) {
    await moHoiThoai(t); await t.click('[data-loai]'); await t.waitForTimeout(500);
  } },
  { ten: 'tu-dien-khach-doi', cho: '.gwrap', du_lieu: DU, chi: ['360x780', '390x844'], mo: async function (t) {
    await moHopThu(t); await t.click('.hk-d'); await t.waitForSelector('.hk-goi');
    await t.click('#vgbAct'); await t.waitForSelector('.hk-tab'); await t.click('.hk-tab [data-tab="1"]');
    await t.waitForSelector('.hk-doi'); await t.evaluate(function () { document.querySelector('.hk-doi').scrollIntoView({ block: 'start' }); });
    await t.waitForTimeout(500);
  } },
  { ten: 'cai-dat-goi-y', cho: '.gwrap', du_lieu: DU, mo: async function (t) {
    await moHopThu(t); await t.click('#vgbAct'); await t.waitForSelector('[data-goiybat]');
    await t.evaluate(function () { document.querySelector('[data-goiybat]').scrollIntoView({ block: 'center' }); });
    await t.waitForTimeout(400);
  } }
];
