/* v1418: phiếu thưởng ở Biến động nhân sự, KPI và hoa hồng giới thiệu khi quản lý xem (không có tiền). Dữ liệu bịa.
 *
 *   node cong_cu/ui_b/chup.cjs --ra /tmp/anh --khung 390x844 --che-do bat --kich-ban cong_cu/ui_b/kich_ban_1418_luong_kin.cjs
 */
'use strict';
var P = require('./kich_ban_1273_phieu_phat.cjs')[0], m = function (x) { return { message: x }; };
var PP = P.du_lieu['vagabond.bien_dong_ns.ds'].message;
var T = { ma: 'TTNB-MAU', loai: 'Phiếu thưởng', tt: 'Đã duyệt', nhan_tt: 'Cộng lương 12/2026', mau: 'g', ho_ten: '3 người', ten_bo_phan: '', ngay: '2026-12-28', noi_dung: 'Phục vụ tiệc mẫu', tien: 900000, nguoi_de_xuat: 'Giám Đốc Mẫu', luc: '2026-12-28 10:00' };
var DS = Object.assign({}, PP, { thuong: 1, dong: PP.dong.concat([T, Object.assign({}, T, { ma: 'TTNB-MAU2', tt: 'Chờ duyệt', nhan_tt: 'Chờ giám đốc duyệt', mau: 'y', ho_ten: '1 người', noi_dung: 'Làm thêm khâu đóng hộp', tien: 200000 })]) });
var CT = { name: 'TTNB-MAU2', la_thuong: 1, tien: 900000, trang_thai: 'Cho giam doc', nhan_trang_thai: 'Chờ giám đốc duyệt', duoc_duyet_buoc_nay: 1, huy_duoc: 1, ngay_su_kien: '2026-12-28', nhan_thang_luong: '',
  cac_khoan: ['An Mẫu', 'Bình Mẫu', 'Chi Mẫu'].map(function (t) { return { noi_dung: t, phan_loai: 'Tiền thưởng-phúc lợi nhân viên', so_tien: 300000 }; }) };
var NV = ['Đỗ Mẫu Bình', 'An Mẫu'].map(function (t, i) { return { nv: 'E' + (i + 1), ten: t, bo_phan: 'Phục vụ', co_cong: 1, da_thuong: [] }; });
var DM = { loai_nghiep_vu: ['Chi phí', 'Tạm ứng'], gui_la_duyet: 1, phan_loai: [], hinh_thuc: ['Hoàn tiền cho nhân viên'], phuong_thuc: ['Tiền mặt'], loai_chung_tu: [], nguong_giam_doc: 2000000, mau: [] };
var KPI = { ky: '2026-12', tu: '2026-12-01', den: '2026-12-31', xem_tien: 0, so_phieu: 1, tong_hoa_hong: null, bo: [{ k: 'sales', ten: 'Sales' }], ds: [{ name: 'KPI-MAU', nguoi: 'a@example.test', ten_nguoi: 'Nhân Viên Mẫu', bo: 'sales', ten_bo: 'Sales', trang_thai: 'Cho quan ly', nhan_trang_thai: 'Chờ quản lý xác nhận', xep_loai: 'B', diem_tong: 78, buoc: 1, tong_buoc: 5 }] };
var GT = { ky: '2026-12', bat: 1, doi_duoc: 1, xem_tien: 0, bang: [{ nguoi: 'a@example.test', ten_nguoi: 'Nhân Viên Mẫu', so_don: 1, so_cho: 1, tien_hang: 900000 }],
  ds: [{ ma: '91428', loai: 'tai_ban', nhan_loai: 'Tại bàn', ngay: '2026-12-20', tien_hang: 900000, trang_thai: 'ghi_so', nhan_trang_thai: 'Đã ghi sổ', nguoi: 'a@example.test', ten_nguoi: 'Nhân Viên Mẫu' }],
  tong: { ghi_so: { so_don: 1, tien_hang: 900000 }, cho: { so_don: 1, tien_hang: 300000 }, huy: { so_don: 0, tien_hang: 0 } } };
var DL = Object.assign({}, P.du_lieu, { 'vagabond.bien_dong_ns.ds': m(DS), 'vagabond.de_nghi_chi.chi_tiet': m(CT), 'vagabond.de_nghi_chi.danh_muc': m(DM), 'vagabond.de_nghi_chi.danh_sach': m({ ds: [] }),
  'vagabond.ttnb_thuong.nguoi_lam': m({ ds: NV }), 'vagabond.kpi.danh_sach': m(KPI), 'vagabond.gioi_thieu.toan_tiem': m(GT), 'vagabond.gioi_thieu.cua_toi': m({ ky: '2026-12', ds: [], tong: GT.tong, xem_toan_tiem: 1 }) });
async function o(t, ma, nhom) {
  await t.click('.gt[data-nhom="' + (nhom || 'NS') + '"]');
  await t.waitForSelector('[data-go="' + ma + '"]'); await t.click('[data-go="' + ma + '"]');
}
function canh(ten, mo) { return Object.assign({}, P, { ten: ten, du_lieu: DL, mo: async function (t) { await mo(t); await t.waitForTimeout(500); } }); }
async function bd(t) { await o(t, 'NSBD'); await t.waitForSelector('#bd_tim'); await t.evaluate(function () { document.querySelector('[data-bdtt=""]').click(); }); }
module.exports = [
  canh('bien-dong', bd),
  canh('lap-thuong', async function (t) { await bd(t); await t.click('[data-bdmoi]'); await t.waitForSelector('.sh >> text=Đỗ Mẫu Bình'); await t.click('.sh >> text=Đỗ Mẫu Bình'); await t.waitForSelector('.sh >> text=Giám đốc duyệt, tiền cộng'); await t.click('.sh >> text=Giám đốc duyệt, tiền cộng'); await t.waitForSelector('#dntChon'); }),
  canh('chi-tiet-thuong', async function (t) { await bd(t); await t.click('[data-bdmo="TTNB-MAU2"]'); await t.waitForSelector('#ttnbDuyet'); }),
  canh('ve-lai', async function (t) { await bd(t); await t.click('[data-bdmo="TTNB-MAU2"]'); await t.waitForSelector('#ttnbVeDanhSach'); await t.click('#ttnbVeDanhSach'); await t.waitForSelector('#bd_tim'); }),
  canh('kpi-quan-ly', async function (t) { await o(t, 'KPI'); await t.waitForSelector('text=quản lý trực tiếp'); }),
  canh('gioi-thieu-quan-ly', async function (t) { await o(t, 'HHGT'); await t.waitForSelector('[data-hhgtky]', { state: 'attached' }); await t.evaluate(function () { document.querySelector('[data-hhgtche="tiem"]').click(); }); await t.waitForSelector('[data-hhgtnvhh]', { state: 'attached' }); })
];
