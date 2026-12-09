/* v757 Chat tư vấn khách: chip tiền của đơn đã lên, mục Đơn đã đặt ở tab Thông tin, bảng xem lại đơn.
 * Chụp bằng ĐÚNG app_bep.js với máy chủ giả; dữ liệu bịa từ kich_ban_729_hop_thu.cjs, không lấy từ site thật.
 *
 *   node cong_cu/ui_b/chup.cjs --kich-ban cong_cu/ui_b/kich_ban_757_xem_don.cjs --che-do bat \
 *     --khung 390x844 --ra /tmp/anh757
 */
'use strict';
var K729 = require('./kich_ban_729_hop_thu.cjs');
var GOC = K729.filter(function (m) { return m.ten === 'thong-tin'; })[0];
var GOC_TD = K729.filter(function (m) { return m.ten === 'tao-don'; })[0];

function sao(x) { return JSON.parse(JSON.stringify(x)); }
var DU = sao(GOC.du_lieu);
var XEM = [
  { name: 'DHT-A', ma_don: '90001', tong: 820000, gui_luc: '2026-12-09 12:03:00', noi_len: 'Pancake', ten: 'Chị Minh Hoạ', sdt: '0900000456',
    ngay: '2026-12-24', khung_gio: '13h - 15h', tai_quay: 0, cua_hang: 'Làm và giao từ 9TCV', dia_chi: '12 Đường Minh Hoạ, Phường Giả Định, Thành phố Hồ Chí Minh',
    nguoi_nhan: 'Anh Nhận Hộ · 0900000789', mon: [{ ten: 'Bûche Minh Hoạ', sl: 1, gia: 650000, anh: '' }, { ten: 'Nến số 3', sl: 2, gia: 110000, anh: '' }], phi_giao: 0, mien_phi: 1, giam: 50000,
    loi_chuc: 'Merry Christmas', ghi_chu: 'Gọi trước 30 phút', thanh_toan: 'Chuyển khoản QR', tien: { ma: 'da_tra', chu: 'Đã trả tiền', mau: 'xa' } },
  { name: 'DHT-B', ma_don: '90002', tong: 450000, gui_luc: '2026-12-08 18:20:00', noi_len: 'Pancake', ten: 'Chị Minh Hoạ', sdt: '0900000456',
    ngay: '2026-12-20', khung_gio: '9h - 11h', tai_quay: 1, cua_hang: 'Khách nhận tại 9TCV', dia_chi: '', nguoi_nhan: '',
    mon: [{ ten: 'Bánh Mẫu', sl: 1, gia: 450000, anh: '' }], phi_giao: 0, loi_chuc: '', ghi_chu: '', thanh_toan: 'Chuyển khoản QR',
    tien: { ma: 'cho_tra', chu: 'Chờ khách trả', mau: 'va' } }
];
DU['vagabond.hop_thu_khach.thong_tin'].message.don = XEM;
DU['vagabond.hop_thu_don.mo_tao_don'].message.da_len = XEM.map(function (x) {
  return { name: x.name, ma_don: x.ma_don, tong: x.tong, gui_luc: x.gui_luc, link_tt: '/tt?m=gia', phieu_dat: '', the: 0, xem: x, tien: x.tien };
});

async function moThongTin(t) { await GOC.mo(t); await t.waitForSelector('[data-xemdon]'); }

module.exports = [
  { ten: 'don-da-dat', cho: '.gwrap', du_lieu: DU, mo: async function (t) {
    await moThongTin(t);
    await t.evaluate(function () { var w = document.querySelector('[data-xemdon]'); if (w) w.scrollIntoView({ block: 'center' }); });
    await t.waitForTimeout(400);
  } },
  { ten: 'xem-don', cho: '.gwrap', du_lieu: DU, mo: async function (t) {
    await moThongTin(t); await t.click('[data-xemdon="0"]'); await t.waitForSelector('.sh .hk-kv'); await t.waitForTimeout(400);
  } },
  { ten: 'xem-don-duoi', cho: '.gwrap', du_lieu: DU, mo: async function (t) {
    await moThongTin(t); await t.click('[data-xemdon="0"]'); await t.waitForSelector('.sh .hk-kv');
    await t.evaluate(function () { var b = document.querySelector('.sh .hk-shb'); if (b) b.scrollTop = b.scrollHeight; });
    await t.waitForTimeout(400);
  } },
  { ten: 'tao-don-da-tra', cho: '.gwrap', du_lieu: DU, mo: async function (t) {
    await GOC_TD.mo(t);
    await t.evaluate(function () { var w = document.querySelector('[data-xemdl]'); if (w) w.scrollIntoView({ block: 'center' }); });
    await t.waitForTimeout(400);
  } }
];
