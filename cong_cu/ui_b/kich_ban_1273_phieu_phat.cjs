/* v1273: phiếu phạt, lối Phiếu thưởng ở Biến động nhân sự; thẻ Phiếu phạt của tôi. Dữ liệu bịa.
 *   node cong_cu/ui_b/chup.cjs --kich-ban cong_cu/ui_b/kich_ban_1273_phieu_phat.cjs --che-do bat --khung 390x844 --ra /tmp/anh1273 */
'use strict';
var NS = require('./kich_ban_nhan_su.cjs'), HS = NS[0];
function m(x) { return { message: x }; }
function p(ma, ten, bp, ngay, loi, viec, tt, mau, them) {
  return Object.assign({ ma: ma, loai: 'Phiếu phạt', tt: tt, mau: mau, ho_ten: ten, nhan_vien: ma, ten_bo_phan: bp, ngay: ngay, noi_dung: loi, ly_do: viec, nguoi_de_xuat: 'Quản lý Mẫu', luc: ngay + ' 15:10',
    nguoi_duyet: '', ly_do_tu_choi: '', luc_xem: '', y_kien: '', ban_luu: 0, nam: '2026', so_nam: 1, duyet_duoc: 0, huy_duoc: 1 }, them || {});
}
var DS = { ke_toan: 1, ghi: 1, thuong: 1, luong: 1, hom_nay: '2026-12-30', dong: [
  p('P1', 'Trần Mẫu Ngọc', 'Phục vụ', '2026-12-29', 'Đi muộn không xin phép', 'Vào ca Full Sáng (06:00 - 14:30) trễ 25 phút, không có đơn xin đi muộn.', 'Chờ duyệt', 'y', { duyet_duoc: 1, so_nam: 2 }),
  p('P2', 'Lê Mẫu Nam', 'Bếp Pastry', '2026-12-28', 'Vệ sinh, an toàn thực phẩm', 'Khay kem mở nắp để ngoài tủ mát 40 phút.', 'Chờ duyệt', 'y', { duyet_duoc: 1 }),
  { ma: 'B1', loai: 'Nghỉ việc', tt: 'Chờ duyệt', mau: 'y', ho_ten: 'Phạm Mẫu Hà', nhan_vien: 'E3', ten_bo_phan: 'Phục vụ', ngay: '2027-01-31', ngay_bao: '2026-12-29', ly_do: 'Chuyển nhà', noi_dung: '', nguoi_de_xuat: 'Quản lý Mẫu', luc: '2026-12-29 10:00', duyet_duoc: 1, huy_duoc: 1 },
  p('P3', 'Võ Mẫu An', 'Bếp Baker', '2026-12-20', 'Sai trang phục', 'Không đội nón trong giờ làm.', 'Đã duyệt', 'g', { luc_xem: '2026-12-21 08:00', y_kien: 'Nón hôm đó đang giặt, em đã báo ca trưởng.' })] };
var DL = { 'vagabond.bien_dong_ns.ds': m(DS), 'vagabond.phieu_phat_ns.goi_y': m({ cau: 'Đi muộn trên 5 phút, về sớm, có lịch mà không chấm công trong 14 ngày qua, không có đơn', dong: [
    { lich: 'L1', ho_so: 'H1', nhan_vien: 'E1', ho_ten: 'Đỗ Mẫu Bình', ten_bo_phan: 'Phục vụ', ngay: '2026-12-29', loi: 'Đi muộn không xin phép', mo_ta: 'Vào ca Full Sáng (06:00 - 14:30) trễ 18 phút, không có đơn xin đi muộn.' },
    { lich: 'L2', ho_so: 'H2', nhan_vien: 'E2', ho_ten: 'Hồ Mẫu Lan', ten_bo_phan: 'Bếp Pastry', ngay: '2026-12-27', loi: 'Nghỉ không phép', mo_ta: 'Có lịch Full Tối (12:30 - 21:00) nhưng không vào ca, không có đơn xin nghỉ.' }] }),
  'vagabond.bien_dong_ns.nguoi_chon': m({ nguoi: [{ ma: 'H1', nhan_vien: 'E1', ho_ten: 'Đỗ Mẫu Bình', bo_phan: 'Phục vụ', chuc_vu: 'Nhân viên', chi_nhanh: 'Điểm Mẫu' }] }),
  'vagabond.phieu_phat_ns.chon': m({ hom_nay: '2026-12-30', loi: [{ k: 'Đi muộn không xin phép', mo: 'Vào ca trễ mà không có đơn xin đi muộn' }, { k: 'Nghỉ không phép', mo: 'Có lịch mà không đi làm, không có đơn' }, { k: 'Sai trang phục', mo: 'Thiếu đồng phục, bảng tên, nón, tạp dề' }] }) };
function canh(ten, mo) {
  return Object.assign({}, HS, { ten: ten, du_lieu: Object.assign({}, HS.du_lieu, DL), mo: async function (t) {
    await t.click('.gt[data-nhom="NS"]'); await t.waitForSelector('[data-go="NSBD"]'); await t.click('[data-go="NSBD"]'); await t.waitForSelector('[data-ppgoiy]'); if (mo) await mo(t); await t.waitForTimeout(500);
  } });
}
var CUA = JSON.parse(JSON.stringify(HS.du_lieu['vagabond.ho_so_nhan_su.cua_toi']));
CUA.message.trang_thai = 'Đã duyệt'; CUA.message.nhan = ['Đã duyệt', 'g']; CUA.message.quyen = {}; CUA.message.da_dong_y = 1;
CUA.message.phieu_phat = [{ ma: 'P1', tt: 'Đã duyệt', ngay: '2026-12-29', loi: 'Đi muộn không xin phép', mo_ta: 'Vào ca Full Sáng (06:00 - 14:30) trễ 25 phút, không có đơn xin đi muộn.', da_xem: 0, y_kien: '', huy_vi: '', ban_luu: 1 },
  { ma: 'P0', tt: 'Đã duyệt', ngay: '2026-11-12', loi: 'Sai trang phục', mo_ta: 'Không đội nón trong giờ làm.', da_xem: 1, y_kien: 'Nón đang giặt.', huy_vi: '', ban_luu: 2 }, { ma: 'P9', tt: 'Đã huỷ', ngay: '2026-10-02', loi: 'Nghỉ không phép', mo_ta: 'Có lịch nhưng không vào ca.', da_xem: 1, y_kien: '', huy_vi: 'Lập nhầm người', ban_luu: 2 }];
module.exports = [
  canh('ds'),
  canh('loai', async function (t) { await t.click('[data-bdmoi]'); await t.waitForSelector('text=Đỗ Mẫu Bình'); await t.click('text=Đỗ Mẫu Bình'); await t.waitForSelector('text=Loại phiếu'); }),
  canh('lap', async function (t) { await t.click('[data-ppgoiy]'); await t.waitForSelector('text=Đỗ Mẫu Bình'); await t.click('text=Đỗ Mẫu Bình'); await t.waitForSelector('[data-ppgui]'); }),
  canh('chi-tiet', async function (t) { await t.click('[data-bdmo="P1"]'); await t.waitForSelector('text=phiếu đã duyệt'); }),
  Object.assign({}, HS, { ten: 'cua-toi', du_lieu: Object.assign({}, HS.du_lieu, { 'vagabond.ho_so_nhan_su.cua_toi': CUA }) }),
  Object.assign({}, HS, { ten: 'cua-toi-cu', du_lieu: Object.assign({}, HS.du_lieu, { 'vagabond.ho_so_nhan_su.cua_toi': CUA }), mo: async function (t) { if (HS.mo) await HS.mo(t); await t.waitForSelector('[data-ppls]'); await t.click('[data-ppls]'); await t.waitForSelector('[data-ppykien="P0"]'); await t.locator('[data-pplichsu]').scrollIntoViewIfNeeded(); await t.waitForTimeout(500); } }),
];
