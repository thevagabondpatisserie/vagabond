/* v780 Chat tư vấn khách: Sửa đơn đã lên. Bảng xem lại đơn có nút Sửa đơn; thẻ Tạo đơn ở chế độ sửa (dải Đang sửa,
 * khoá cách trả, giữ giảm ERP, nút Bỏ sửa và Cập nhật đơn).
 * Chụp bằng ĐÚNG app_bep.js với máy chủ giả; dữ liệu bịa, không lấy từ site thật.
 *
 *   node cong_cu/ui_b/chup.cjs --kich-ban cong_cu/ui_b/kich_ban_780_sua_don.cjs --che-do bat \
 *     --khung 390x844 --ra /tmp/anh780
 */
'use strict';
var K757 = require('./kich_ban_757_xem_don.cjs');
var K729 = require('./kich_ban_729_hop_thu.cjs');
var GOC_TD = K729.filter(function (m) { return m.ten === 'tao-don'; })[0];
var GOC = K757.filter(function (m) { return m.ten === 'tao-don-da-tra'; })[0];

function sao(x) { return JSON.parse(JSON.stringify(x)); }
var DU = sao(GOC.du_lieu);
DU['vagabond.hop_thu_don.mo_tao_don'].message.da_len.forEach(function (d, i) {
  d.phieu_dat = i === 0 ? 'SO-GIA-1' : ''; d.ma_don = i === 0 ? 'VGB2612D0123' : d.ma_don;
  d.xem.sua_duoc = 1; d.xem.ma_don = d.ma_don; d.xem.noi_len = i === 0 ? 'ERP' : 'Pancake'; d.xem.so_lan_sua = i === 0 ? 1 : 0;
});
var SUA = sao(DU['vagabond.hop_thu_don.mo_tao_don']);
SUA.message.da_len = []; SUA.message.ma = ''; SUA.message.ai = 1;
SUA.message.p.giam = 50000;
SUA.message.sua = { ma: 'DHT-A', ma_don: 'VGB2612D0123', nguon: 'ERP', tong_cu: 1589000, phien_ban: '2026-12-10 22:00:00', giu_giam: 1 };
DU['vagabond.sua_don.mo_sua_don'] = SUA;
DU['vagabond.sua_don.xem_sua'] = { message: { thay_doi: ['Classic Panettone 680gr: 2 thành 3', 'Khung giờ: 13h - 15h thành 15h - 17h'],
  tong_cu: 1589000, tong_moi: 2369000, da_tra: 1589000, cau: 'Khách còn phải trả thêm 780.000 đ. Bấm Gửi QR để gửi khách mã phần còn thiếu.', loi: [] } };

async function moSua(t) {
  await GOC_TD.mo(t); await t.waitForSelector('[data-xemdl]');
  await t.click('[data-xemdl="0"]'); await t.waitForSelector('[data-suadon]');
}

module.exports = [
  { ten: 'xem-don-nut-sua', cho: '.gwrap', du_lieu: DU, mo: async function (t) {
    await moSua(t);
    await t.evaluate(function () { var b = document.querySelector('[data-suadon]'); if (b) b.scrollIntoView({ block: 'center' }); });
    await t.waitForTimeout(400);
  } },
  { ten: 'the-sua-don', cho: '.gwrap', du_lieu: DU, mo: async function (t) {
    await moSua(t); await t.click('[data-suadon]'); await t.waitForSelector('.hk-suaw'); await t.waitForTimeout(500);
  } },
  { ten: 'the-sua-don-duoi', cho: '.gwrap', du_lieu: DU, mo: async function (t) {
    await moSua(t); await t.click('[data-suadon]'); await t.waitForSelector('.hk-suaw');
    await t.evaluate(function () { var g = document.querySelector('[data-o="giam"]'); if (g) g.scrollIntoView({ block: 'center' }); });
    await t.waitForTimeout(500);
  } },
  { ten: 'cap-nhat-xem-truoc', cho: '.gwrap', du_lieu: DU, mo: async function (t) {
    await moSua(t); await t.click('[data-suadon]'); await t.waitForSelector('[data-capnhat]');
    await t.click('[data-capnhat]'); await t.waitForTimeout(800);
  } }
];
