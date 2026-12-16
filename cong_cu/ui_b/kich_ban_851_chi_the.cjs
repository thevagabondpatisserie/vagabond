/* v866 Đối soát thẻ tín dụng: dòng chi không thuộc Meta có nút Soạn chứng từ chi;
 * bấm nút mở hộp chọn với tài khoản gợi ý. Dữ liệu bịa, không lấy từ site thật.
 *
 *   node cong_cu/ui_b/chup.cjs --kich-ban cong_cu/ui_b/kich_ban_851_chi_the.cjs --che-do bat \
 *     --khung 390x844 --ra /tmp/anh851
 */
'use strict';
var VAI = ['System Manager', 'Accounts Manager', 'Accounts User'];
var KD = { message: { kho: ['Kho Tổng - TV'], nhom: [], vai: VAI, toi: { full_name: 'Nguyễn Thử Nghiệm', bo_phan: 'Kế toán' }, quyen_nen: null, ho_so_nv: null, cham_cong: {} } };
var HT = { message: { trang: 'chay', dia_chi: 'doisoat@vi-du.vn', doc_luc: '2026-12-16 10:33:00', loi: '', ve_hom_nay: 1, chua_ve: 0, bi_chan: 0, cho_duyet: 0, thieu: [], quan_tri: 1, giam_doc: 1 } };
var HANG = [
  { name: 'DSN-THE-1', nhom: 'Thẻ tín dụng', vendor: 'Thẻ tín dụng Shinhan', ten_mau: 'Thẻ tín dụng Shinhan', tu_ngay: '2026-11-01', den_ngay: '2026-11-30', so_dong: 3,
    trang_thai: 'Đã nhận', buoc: 'xxxxdn', buoc_ghi: 'Còn dòng chưa nối', thuc_nhan: 5343742, trang_thai_tien: 'Không áp dụng', so_chua_noi: 2, duong: 'thu' }
];
var DS = { message: { hang: HANG, con: 0, dem: { tat_ca: 1 }, vendor: ['Thẻ tín dụng Shinhan'], dem_duong: {}, dem_buoc: {},
  dem_vendor: { tat_ca: 1, 'Thẻ tín dụng Shinhan': 1 }, tong: { tat_ca: 5343742 }, cong_ty_nhan: ['Công ty Mẫu'], nhan_cong_ty: {} } };
var CT = { message: { nguon: { name: 'DSN-THE-1', nhom: 'Thẻ tín dụng', vendor: 'Thẻ tín dụng Shinhan', ten_mau: 'Thẻ tín dụng Shinhan', trang_thai: 'Đã nhận',
  tu_ngay: '2026-11-01', den_ngay: '2026-11-30', kenh_nhan: 'Hộp thư đối soát', so_dong: 3, thuc_nhan: 5343742, duong_vao: 'Từ thư', so_chua_noi: 2, so_da_noi: 1 },
  buoc: { tt: 'xxxxdn', nhan: ['Từ thư', 'Đã xác thực', 'Đã đọc', 'Không áp dụng', 'Còn 2 dòng chưa nối'], hien: 5 }, can_cu: null, quyen: { xac_nhan: 1 }, doc_lai_tep: 0,
  them: { loi: [], canh_bao: [], dong_loi: [] }, con: 0, dong: [
    { name: 'D1', ngay: '2026-11-03', loai: 'phat_sinh', mo_ta: 'FACEBK *AB12CD', thuc_nhan: 4000000, trang_thai_khop: 'Đã nối', ghi_chu_khop: 'Bút toán chi phí Meta tháng 11/2026: PKT-0001.', soan_chi: 0 },
    { name: 'D2', ngay: '2026-11-05', loai: 'phat_sinh', mo_ta: 'FRAPPE CLOUD', thuc_nhan: 1343742, trang_thai_khop: 'Chưa nối', ghi_chu_khop: 'Chi không thuộc Meta: chưa có chứng từ chi. Kế toán bấm Soạn chứng từ chi trên dòng này.', soan_chi: 1 },
    { name: 'D3', ngay: '2026-11-30', loai: 'phi', mo_ta: 'Annual Fee', thuc_nhan: 220000, trang_thai_khop: 'Chưa nối', ghi_chu_khop: 'Đã có nháp PKT-0002: kế toán chọn tài khoản rồi ghi sổ.', soan_chi: 1 }
  ] } };
var SOAN = { message: { dong: 'D2', ngay: '2026-11-05', dv: 'FRAPPE CLOUD', tien: 1343742, the4: '0000', chieu: 'chi',
  dien_giai: 'Chi bằng thẻ tín dụng ...0000 ngày 05/11/2026: FRAPPE CLOUD', je: '', docstatus: null, tk_nhap: '',
  goi_y: '6427 - Chi phí dịch vụ mua ngoài - CTM', ten_goi_y: 'Chi phí dịch vụ mua ngoài', ghi_duoc: 1 } };
async function moCt(t) {
  await t.click('.gt[data-nhom="KT"]');
  await t.waitForSelector('[data-go="DSVN"]');
  await t.click('[data-go="DSVN"]');
  await t.waitForSelector('[data-dsvnct="DSN-THE-1"]');
  await t.click('[data-dsvnct="DSN-THE-1"]');
  await t.waitForSelector('[data-dsvnchithe="D2"]');
  var hb = await t.$eval('[data-dsvnchithe="D2"]', function (b) { return b.getBoundingClientRect().height; });
  if (hb < 44) throw new Error('Nút Soạn chứng từ chi thấp ' + hb + 'px');
  await t.$eval('[data-dsvnchithe="D2"]', function (e) { e.scrollIntoView({ block: 'center' }); });
  await t.waitForTimeout(300);
}
async function moSoan(t) {
  await moCt(t);
  await t.click('[data-dsvnchithe="D2"]');
  await t.waitForSelector('[data-hc="goi_y"]');
  await t.waitForTimeout(400);
}
var DL = { 'vagabond.nhan_su.khoi_dong': KD, 'vagabond.doi_soat_vendor.hop_thu': HT, 'vagabond.doi_soat_vendor.ds': DS,
  'vagabond.doi_soat_vendor.chi_tiet': CT, 'vagabond.doi_soat_vendor.suc_khoe': { message: [] }, 'vagabond.chi_the_khac.soan_chi_the': SOAN };
module.exports = [
  { ten: 'v866-dong-the', cho: '.gwrap', mo: moCt, du_lieu: DL },
  { ten: 'v866-soan-chi', cho: '.gwrap', mo: moSoan, du_lieu: DL }
];
