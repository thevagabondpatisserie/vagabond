/* v745 Quản lý đơn hàng đặt trước: chụp màn bằng ĐÚNG app_bep.js với máy chủ giả.
 * Dữ liệu bịa (tên, số điện thoại, món, tiền), không lấy từ site thật. Giờ máy chụp cố định
 * 20/11/2026 09:30, nên ngày nhận dưới đây quanh mốc đó.
 *
 *   node cong_cu/ui_b/chup.cjs --kich-ban cong_cu/ui_b/kich_ban_745_so_don.cjs --che-do bat \
 *     --khung 390x844 --ra /tmp/anh745
 */
'use strict';
var NHAN_TT = { cho_tt: 'Chờ thanh toán', cho_giao: 'Chờ giao', can_xu: 'Cần xử lý', da_giao: 'Đã giao', da_huy: 'Đã huỷ' };
var NHAN_NGUON = { chat: 'Chat', web: 'Web', quay: 'Web tại quầy', dat_truoc: 'Thiết kế riêng', si: 'Sỉ', pancake: 'Pancake' };
var MAN = { chat: 'HTK', web: 'VD', pancake: 'VD', quay: 'DGQ', dat_truoc: 'DDT', si: 'BSI' };
function dong(nguon, ma, ngay, gio, khach, mon, diem, tt, them) {
  return Object.assign({ khoa: nguon + ':' + ma, nguon: nguon, nhan_nguon: NHAN_NGUON[nguon], ma: ma, ngay: ngay, gio: gio, khach: khach,
    sdt: '0900000' + String(100 + ma.length * 7).slice(-3), mon: mon, diem: diem, tu_lay: 0, dia_chi: '', tt: tt, nhan_tt: NHAN_TT[tt],
    mo: ma, man: MAN[nguon], pancake_id: '', tien: null, ghi_chu: '', thu: 0, loi_chuc: '', sales: '', tre: 0 }, them || {});
}
var M_PAN = { ma: 'M-PAN', ten: 'Classic Panettone 680gr', sl: 2 };
var M_KC = { ma: 'M-KC', ten: 'Bánh khúc cây hạt dẻ', sl: 1 };
var M_CRO = { ma: 'M-CRO', ten: 'Croissant bơ', sl: 12 };
var M_TART = { ma: 'M-TART', ten: 'Tart chanh dây', sl: 1 };
var ROWS = [
  dong('chat', 'DHT-00009', '2026-11-19', '15h - 17h', 'Anh Hoàng Nam', [M_TART], 'TCV', 'cho_giao', { tre: 1, thu: 320000 }),
  dong('chat', 'DHT-00012', '2026-11-20', '13h - 15h', 'Chị Thu Hà', [M_PAN], 'SALES', 'cho_giao', { dia_chi: '5 Hẻm Minh Hoạ, Thủ Đức', tien: 1577000, thu: 1577000, loi_chuc: 'Merry Christmas cô Lan', sales: 'Sales ca sáng' }),
  dong('web', 'DW2611200001', '2026-11-20', '15h - 17h', 'Anh Quốc Bảo', [M_KC, { ma: 'M-THIEP', ten: 'Thiệp chúc mừng', sl: 1 }], 'TCV', 'cho_tt', { tien: 697000 }),
  dong('quay', 'WEBORDER-0031', '2026-11-20', '10:15', 'Khách tại quầy', [M_CRO], 'NVHTN', 'da_giao', { tu_lay: 1 }),
  dong('pancake', 'PC-55120', '2026-11-20', '17h - 19h', 'Chị Mai Phương', [M_TART], '', 'can_xu', { ghi_chu: 'Chưa rõ cửa hàng làm', thu: 450000, loi_chuc: 'Happy Birthday Na' }),
  dong('dat_truoc', 'TKR-0007', '2026-11-21', '09:00', 'Chị Ngọc Lan', [{ ma: 'M-TKR', ten: 'Bánh sinh nhật thiết kế riêng', sl: 1 }], 'SALES', 'cho_giao', { tu_lay: 1 }),
  dong('si', 'SI-0042', '2026-11-21', '07h - 09h', 'Quán cà phê Mẫu', [M_CRO, { ma: 'M-PAIN', ten: 'Pain au chocolat', sl: 20 }], '', 'cho_giao'),
  dong('chat', 'DHT-00015', '2026-11-24', '11h - 13h', 'Ms. Emily Carter', [M_PAN, M_KC], 'TCV', 'cho_tt', { tien: 2337000 }),
  dong('web', 'DW2611240003', '2026-11-24', '13h - 15h', 'Anh Đức Minh', [M_KC], 'SALES', 'da_huy')
];
var DANH_SACH = { message: {
  rows: ROWS, tu: '2026-11-13', den: '2027-01-19', hom_nay: '2026-11-20',
  cac_diem: [{ ma: 'SALES', ten: 'D1' }, { ma: 'TCV', ten: '9TCV' }, { ma: 'NVHTN', ten: 'NVHTN' }],
  diem_cua_toi: '',
  nguon: Object.keys(NHAN_NGUON).map(function (k) { return { k: k, ten: NHAN_NGUON[k] }; }),
  tt: Object.keys(NHAN_TT).map(function (k) { return { k: k, ten: NHAN_TT[k] }; }),
  an: [], diem_giao_web: '', sua_cai_dat: 1 } };
var DU_LIEU = { 'vagabond.so_don.danh_sach': DANH_SACH, 'vagabond.so_don.luu_diem_giao_web': { message: { ok: 1 } } };

async function moSoDon(t) {
  await t.fill('.vgbtim', 'quản lý đơn hàng');
  await t.waitForSelector('#vgbKQ .hub');
  await t.evaluate(function () {
    var h = Array.prototype.slice.call(document.querySelectorAll('#vgbKQ .hub')).filter(function (x) { return (x.innerText || '').indexOf('Quản lý đơn hàng đặt trước') >= 0; })[0];
    h.click();
  });
  await t.waitForSelector('[data-sddso]', { timeout: 10000 });
  await t.waitForTimeout(500);
}

module.exports = [
  { ten: 'so-don', cho: '.gwrap', du_lieu: DU_LIEU, mo: moSoDon },
  { ten: 'so-don-cuon', cho: '.gwrap', du_lieu: DU_LIEU, mo: async function (t) { await moSoDon(t); await t.evaluate(function () { var s = document.querySelector('[data-sddthe]'); if (s) s.scrollIntoView(); }); await t.waitForTimeout(300); } },
  { ten: 'so-don-chi-tiet', cho: '.gwrap', du_lieu: DU_LIEU, mo: async function (t) { await moSoDon(t); await t.click('[data-sddthe]'); await t.waitForSelector('.sh'); await t.waitForTimeout(400); } },
  { ten: 'so-don-tre-giao', cho: '.gwrap', du_lieu: DU_LIEU, mo: async function (t) { await moSoDon(t); await t.click('[data-sddtre]'); await t.waitForSelector('[data-sddthe]'); await t.waitForTimeout(400); } },
  { ten: 'so-don-cai-dat', cho: '.gwrap', du_lieu: DU_LIEU, mo: async function (t) { await moSoDon(t); await t.click('#vgbAct'); await t.waitForSelector('[data-hc]'); await t.waitForTimeout(400); } }
];
