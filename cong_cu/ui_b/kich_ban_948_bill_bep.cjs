'use strict';
/* v948: màn Bill bếp và Cài đặt máy in bếp. Chụp bằng ĐÚNG app_bep.js, máy chủ giả, tên và mã bịa.
 *   node cong_cu/ui_b/chup.cjs --kich-ban cong_cu/ui_b/kich_ban_948_bill_bep.cjs --che-do bat --khung 390x844 --ra /tmp/anh948
 */
function d(o) {
  return Object.assign({ name: 'b1', phieu: 'MAT-MR-2026-90001', bep: 'Bếp Pastry', loai: 'Mới', lan: 1, trang_thai: 'Đã in', creation: '2026-12-22 09:00', in_luc: '2026-12-22 09:01',
    loi: '', can: '2026-12-23', ai: 'Bán hàng, Người Mẫu', huy: 0, so_mon: 5, mon: '2 x Bánh Ổ Sầu Riêng Mẫu, size 16cm; 6 x Madeleine Mẫu', anh: '' }, o);
}
var KQ = { ngay: '2026-12-22', duoc_cai: 1, hop: { mau: 'xanh', chu: 'Chương trình in đang chạy', luc: '', tim_thay: ['192.168.1.50', '192.168.1.51'], co_khoa: 1 },
  may: [{ bep: 'Bếp Pastry', bat: 1, ip: '192.168.1.50', cong: 9100, keu: 1 }, { bep: 'Bếp Baker', bat: 0, ip: '', cong: 9100, keu: 1 }, { bep: 'Bếp Lab', bat: 0, ip: '', cong: 9100, keu: 1 }],
  ds: [d({ name: 'b4', phieu: 'MAT-MR-2026-90004', trang_thai: 'Chờ in', loi: 'Máy in hết giấy', so_mon: 1, mon: '1 x Kem Phô Mai Mẫu' }), d({ name: 'b3', phieu: 'MAT-MR-2026-90003', trang_thai: 'Đang in', so_mon: 2 }), d({}),
    d({ name: 'b2', phieu: 'MAT-MR-2026-90002', loai: 'Huỷ', huy: 1, so_mon: 1, mon: '3 x Croissant Mẫu' }), d({ name: 'b0', phieu: 'MAT-MR-2026-90000', trang_thai: 'Bỏ qua', loi: 'Phiếu huỷ trước khi in', huy: 1, so_mon: 1, mon: '1 x Bánh Mẫu' })] };
var MAT = JSON.parse(JSON.stringify(KQ)); MAT.hop.mau = 'do'; MAT.hop.chu = 'Chương trình in mất kết nối'; MAT.ds = [];
function m(ten, kq, fn) {
  return { ten: ten, cho: '.gwrap', du_lieu: { 'vagabond.in_bep.danh_sach': { message: kq } }, mo: async function (t) {
    await t.waitForTimeout(600); await t.click('.gt[data-nhom="SX"]'); await t.waitForSelector('[data-go="BILLBEP"]');
    await t.click('[data-go="BILLBEP"]'); await t.waitForSelector('#bbDs'); if (fn) await fn(t); await t.waitForTimeout(1500); } };
}
module.exports = [
  m('948-1-danh-sach', KQ), m('948-2-mat-ket-noi', MAT),
  m('948-3-cuon', KQ, async function (t) { await t.evaluate(function () { document.querySelector('[data-bblai="b0"]').scrollIntoView(); }); }),
  m('948-4-cai-dat', KQ, async function (t) { await t.click('#bbCai'); await t.waitForSelector('#bbKhoa'); })
];
