/* v795 Đối soát nhà cung cấp: thẻ "Chưa về" của Hộp thư đối soát, tệp tải tay chờ giám đốc duyệt
 * và thư thiếu thật. Dữ liệu bịa, không lấy từ site thật.
 *
 *   node cong_cu/ui_b/chup.cjs --kich-ban cong_cu/ui_b/kich_ban_795_doi_soat_thu.cjs --che-do bat \
 *     --khung 390x844 --ra /tmp/anh795
 */
'use strict';
var VAI = ['System Manager', 'Accounts Manager', 'Accounts User'];
var KD = { message: { kho: ['Kho Tổng - TV'], nhom: [], vai: VAI, toi: { full_name: 'Nguyễn Thử Nghiệm', bo_phan: 'Kế toán' }, quyen_nen: null, ho_so_nv: null, cham_cong: {} } };
var CHUA_VE = { message: { ds: [
  { vendor: 'Grab for Business', tai_khoan: '', ngay: '2026-11', han: 'ngày 05', khoa: '2026-11|Grab for Business|', cho_duyet: 1 },
  { vendor: 'Be for Business', tai_khoan: '', ngay: '2026-11', han: 'ngày 05', khoa: '2026-11|Be for Business|', cho_duyet: 0 }
] } };
var HT = { message: { trang: 'chay', dia_chi: 'doisoat@vi-du.vn', doc_luc: '2026-11-20 09:15:00', loi: '', ve_hom_nay: 3, chua_ve: 2, bi_chan: 0, cho_duyet: 1, thieu: [], quan_tri: 1, giam_doc: 1 } };
var DS = { message: { hang: [], con: 0, dem: { tat_ca: 0 }, vendor: [], dem_duong: {}, dem_buoc: {}, dem_vendor: {}, tong: {},
  cong_ty_nhan: ['Công ty Mẫu'], nhan_cong_ty: {} } };
async function mo(t) {
  await t.click('.gt[data-nhom="KT"]');
  await t.waitForSelector('[data-go="DSVN"]');
  await t.click('[data-go="DSVN"]');
  await t.waitForSelector('[data-dsvnthu="chua_ve"]');
  await t.click('[data-dsvnthu="chua_ve"]');
  await t.waitForTimeout(600);
}
module.exports = [
  { ten: 'v795-doi-soat-chua-ve', cho: '.gwrap', mo: mo,
    du_lieu: { 'vagabond.nhan_su.khoi_dong': KD, 'vagabond.doi_soat_vendor.ds_thu': CHUA_VE, 'vagabond.doi_soat_vendor.hop_thu': HT,
      'vagabond.doi_soat_vendor.ds': DS, 'vagabond.doi_soat_vendor.suc_khoe': { message: [] } } }
];
