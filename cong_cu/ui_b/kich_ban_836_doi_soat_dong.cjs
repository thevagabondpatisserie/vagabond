/* v839 Đối soát nhà cung cấp: dòng nguồn trên điện thoại không bị nén chữ thành
 * cột dọc (thẻ .shi của UI-B là flex hàng ngang), và khối Đọc lại tệp của nguồn
 * tải tay lỗi. Dữ liệu bịa, không lấy từ site thật.
 *
 *   node cong_cu/ui_b/chup.cjs --kich-ban cong_cu/ui_b/kich_ban_836_doi_soat_dong.cjs --che-do bat \
 *     --khung 390x844 --ra /tmp/anh836
 */
'use strict';
var VAI = ['System Manager', 'Accounts Manager', 'Accounts User'];
var KD = { message: { kho: ['Kho Tổng - TV'], nhom: [], vai: VAI, toi: { full_name: 'Nguyễn Thử Nghiệm', bo_phan: 'Kế toán' }, quyen_nen: null, ho_so_nv: null, cham_cong: {} } };
var HT = { message: { trang: 'chay', dia_chi: 'doisoat@vi-du.vn', doc_luc: '2026-12-16 10:33:00', loi: '', ve_hom_nay: 1, chua_ve: 0, bi_chan: 0, cho_duyet: 0, thieu: [], quan_tri: 1, giam_doc: 1 } };
var HANG = [
  { name: 'DSN-THU-1', nhom: 'Tiền bán', vendor: 'ShopeeFood', ten_mau: 'ShopeeFood', tu_ngay: '2026-12-15', den_ngay: '2026-12-15', so_dong: 23,
    trang_thai: 'Đã nhận', buoc: 'xxxdxn', buoc_ghi: 'Chưa thấy tiền về', thuc_nhan: 2428361, trang_thai_tien: 'Chưa thấy tiền về', so_chua_noi: 0, duong: 'thu' },
  { name: 'DSN-THU-2', nhom: 'Tiền bán', vendor: 'Mẫu chưa nhận', ten_mau: '', tu_ngay: null, den_ngay: null, so_dong: 0,
    trang_thai: 'Lỗi tệp', buoc: 'xxdnnn', buoc_ghi: 'Chưa nhận ra mẫu', thuc_nhan: 0, trang_thai_tien: 'Không áp dụng', so_chua_noi: 0, duong: 'da_duyet' }
];
var DS = { message: { hang: HANG, con: 0, dem: { tat_ca: 2 }, vendor: ['Mẫu chưa nhận', 'ShopeeFood'], dem_duong: {}, dem_buoc: {},
  dem_vendor: { tat_ca: 2, 'ShopeeFood': 1, 'Mẫu chưa nhận': 1 }, tong: { tat_ca: 2428361 }, cong_ty_nhan: ['Công ty Mẫu'], nhan_cong_ty: {} } };
var CT = { message: { nguon: { name: 'DSN-THU-2', nhom: 'Tiền bán', vendor: 'Mẫu chưa nhận', ten_mau: '', trang_thai: 'Lỗi tệp',
  ly_do: 'Chưa nhận ra mẫu báo cáo của tệp này.', kenh_nhan: 'Tải tay', ten_tep: 'beFood_BaoCaoKinhDoanh_mau.xlsx', tep: '/private/files/mau.xlsx',
  so_dong: 0, thuc_nhan: 0, duong_vao: 'Đã duyệt', ly_do_tai_tay: 'beFood không gửi email', so_chua_noi: 0, so_da_noi: 0 },
  buoc: { tt: 'xxdnnn', nhan: ['Tải tay', 'Giám đốc đã duyệt', 'Chưa nhận ra mẫu'], hien: 3 }, can_cu: null, quyen: {}, doc_lai_tep: 1,
  them: { loi: ['Chưa nhận ra mẫu báo cáo của tệp này.'], canh_bao: [], dong_loi: [] }, dong: [], con: 0 } };
async function moDs(t) {
  await t.click('.gt[data-nhom="KT"]');
  await t.waitForSelector('[data-go="DSVN"]');
  await t.click('[data-go="DSVN"]');
  await t.waitForSelector('[data-dsvnct="DSN-THU-1"]');
  /* Tên nguồn phải nằm trên một hàng, không bị ép thành cột chữ dọc. */
  var w = await t.$eval('[data-dsvnct="DSN-THU-1"] b', function (b) { return b.getBoundingClientRect().width; });
  if (w < 60) throw new Error('Dòng nguồn bị nén chữ: tên rộng ' + w + 'px');
  await t.$eval('[data-dsvnct="DSN-THU-1"]', function (e) { e.scrollIntoView({ block: 'center' }); });
  await t.waitForTimeout(300);
}
async function moCt(t) {
  await moDs(t);
  await t.click('[data-dsvnct="DSN-THU-2"]');
  await t.waitForSelector('[data-dsvndoclaitep]');
  await t.$eval('[data-dsvndoclaitep]', function (e) { e.scrollIntoView({ block: 'center' }); });
  await t.waitForTimeout(300);
}
var DL = { 'vagabond.nhan_su.khoi_dong': KD, 'vagabond.doi_soat_vendor.hop_thu': HT, 'vagabond.doi_soat_vendor.ds': DS,
  'vagabond.doi_soat_vendor.chi_tiet': CT, 'vagabond.doi_soat_vendor.suc_khoe': { message: [] } };
module.exports = [
  { ten: 'v839-dong-nguon', cho: '.gwrap', mo: moDs, du_lieu: DL },
  { ten: 'v839-doc-lai-tep', cho: '.gwrap', mo: moCt, du_lieu: DL }
];
