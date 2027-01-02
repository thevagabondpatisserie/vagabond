/* v757 Chat tư vấn khách: đơn của khách ở đầu tab Thông tin: ảnh món, chip ngày nhận, chip tiền,
 * bấm xổ chi tiết tại chỗ; v1082 đơn Tạm, Gửi xác nhận, thẻ Tạo đơn có Giữ tạm.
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
/* Ảnh món vẽ tại chỗ, không tải mạng. */
function anh(mau) { return 'data:image/svg+xml,' + encodeURIComponent('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 96 96"><rect width="96" height="96" fill="#f3ece2"/><rect x="16" y="38" width="64" height="30" rx="14" fill="' + mau + '"/><circle cx="34" cy="34" r="7" fill="#b3261e"/></svg>'); }
XEM.forEach(function (x, i) { x.mon.forEach(function (m, j) { m.anh = anh(['#6b4226', '#d9a441', '#8aa36b'][(i + j) % 3]); }); });
Object.assign(XEM[0], { sua_duoc: 1, da_gui_ma: 1, xac_nhan_luc: '2026-12-09 12:04:00' });
Object.assign(XEM[1], { sua_duoc: 1 });
XEM.unshift(Object.assign(sao(XEM[0]), { name: 'DHT-T', ma_don: '90003', tam: 1, tong: 990000, ngay: '2026-12-27', xac_nhan_luc: '', da_gui_ma: 0, dia_chi: '',
  tien: { ma: 'cho_tra', chu: 'Chờ khách trả', mau: 'va' }, mon: [{ ten: 'Bûche Minh Hoạ', sl: 1, gia: 990000, anh: anh('#6b4226') }] }));
DU['vagabond.hop_thu_khach.thong_tin'].message.don = XEM;
DU['vagabond.hop_thu_don.mo_tao_don'].message.da_len = XEM.map(function (x) {
  return { name: x.name, ma_don: x.ma_don, tong: x.tong, gui_luc: x.gui_luc, link_tt: '/tt?m=gia', phieu_dat: '', the: 0, xem: x, tien: x.tien };
});

async function moThongTin(t) { await GOC.mo(t); await t.waitForSelector('[data-xemdon]'); }

async function lenDau(t, o) { await t.evaluate(function (c) { var w = document.querySelector(c); if (w) w.scrollIntoView({ block: 'start' }); }, o); await t.waitForTimeout(400); }

module.exports = [
  { ten: 'don-da-dat', cho: '.gwrap', du_lieu: DU, mo: moThongTin },
  { ten: 'xem-don', cho: '.gwrap', du_lieu: DU, mo: async function (t) {
    await moThongTin(t); await t.click('[data-xemdon="DHT-A"]'); await t.waitForSelector('.hk-dh .ct'); await lenDau(t, '.hk-dh.mo');
  } },
  { ten: 'don-tam', cho: '.gwrap', du_lieu: DU, mo: async function (t) {
    await moThongTin(t); await t.click('[data-xemdon="DHT-T"]'); await t.waitForSelector('.hk-dh .ct'); await t.waitForTimeout(400);
  } },
  { ten: 'tao-don-da-tra', cho: '.gwrap', du_lieu: DU, mo: async function (t) { await GOC_TD.mo(t); await lenDau(t, '[data-khoidon]'); } }
];
