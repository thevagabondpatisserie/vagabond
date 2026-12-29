/* v1197 màn Soạn mẫu tin Zalo có hình đầu tin, chụp bằng ĐÚNG app_bep.js với máy chủ giả, dữ liệu bịa.
 *   node cong_cu/ui_b/chup.cjs --kich-ban cong_cu/ui_b/kich_ban_1197_mau_zalo_hinh.cjs --che-do bat --khung 390x844 --ra /tmp/anh1197 */
'use strict';
var DM = { loai_tin: [{ k: '1', ten: 'Giao dịch', phu: 'a' }, { k: '2', ten: 'Chăm sóc', phu: 'b' }, { k: '3', ten: 'Khuyến mãi', phu: 'Ưu đãi, mời mua.' }],
  nut: [{ k: '1', ten: 'Mở web tiệm', phu: 'Bấm vào mở một trang trên web của tiệm.' }, { k: '2', ten: 'Gọi điện', phu: 'd' }],
  kieu: [{ k: '1', ten: 'Tên khách hàng', dai: 30, vd: 'Nguyễn Văn A' }], o_san: [{ ten: 'ten_khach', nhan: 'Tên khách', kieu: '1', vd: 'Nguyễn Văn A' }] };
function ban(anh) {
  return { message: { danh_muc: DM, ban: { name: 'MTZ-MAU', trang_thai: 'Nháp', ma_mau: '', ket_qua: '', modified: 'm1', loi: [], mau: { ten_mau: 'Mời đặt hộp bánh mẫu', loai_tin: '3', tieu_de: 'Mời quý khách đặt sớm hộp bánh mẫu',
    doan: ['Chào quý khách <ten_khach>, tiệm mời quý khách đặt sớm hộp bánh mẫu.'], bang: [], doan_cuoi: '', nut: [{ loai: '1', chu: 'Xem hộp bánh', den: 'https://vi-du.vn' }], ghi_chu: '', anh: anh, o: [{ ten: 'ten_khach', kieu: '1', vd: 'Nguyễn Văn A' }] } } } };
}
var DS = { message: { ds: [{ ma: '', ban: 'MTZ-MAU', ten: 'Mời đặt hộp bánh mẫu', tt: 'NHAP', trang_thai: 'Nháp', ngay: '2026-12-29', dung: [] }], dem_tt: { tat_ca: 1, NHAP: 1 }, dem_dung: { tat_ca: 1, chua: 1 }, tong: 1, du: 1, loi: '', trang_thai: [{ k: 'NHAP', ten: 'Nháp' }], sua: 1 } };
function mot(ten, anh, sel) {
  return { ten: ten, cho: '.gwrap', du_lieu: { 'vagabond.mau_zalo.mo_ban': ban(anh), 'vagabond.mau_zalo.ds': DS }, mo: async function (t) {
    await t.goto('http://vgb.thu/mau-tin-zalo');
    await t.waitForSelector('[data-mzdong]'); await t.click('[data-mzdong]');
    await t.waitForSelector('[data-mzanh]');
    await t.evaluate(function (s) { document.querySelector(s).scrollIntoView({ block: 'center' }); }, sel);
    await t.waitForTimeout(500);
  } };
}
module.exports = [mot('khong-hinh', '', '[data-mzanh]'), mot('co-hinh', '/assets/vagabond/web_order/og-banh.jpg', '[data-mzanh]'), mot('xem-truoc', '/assets/vagabond/web_order/og-banh.jpg', '#mzXt')];
