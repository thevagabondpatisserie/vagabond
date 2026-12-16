/* v858 hồ sơ APP Chi từ TK công ty trả trước nhà cung cấp, chờ hoá đơn đến sau: nút Gắn hoá đơn đến sau
 * trên dòng khoản, cả khi hồ sơ đã thanh toán. Dữ liệu bịa, không lấy từ site thật.
 *
 *   node cong_cu/ui_b/chup.cjs --kich-ban cong_cu/ui_b/kich_ban_851_hd_sau.cjs --che-do bat \
 *     --khung 390x844 --ra /tmp/anh851
 */
'use strict';
function hoSo(phu, hdSau) {
  return { message: {
    ho_so: { ma: 'APP-261201-000999', loai: 'TK cong ty', trang_thai: 'Da thanh toan', nhan: 'Đã thanh toán',
      ncc: 'NCC-MAU', ten_ncc: 'CÔNG TY MẪU THIẾT BỊ BẾP', ngay: '2026-12-01', tong_tien: 9876500, con_lai: 9876500, da_tam_ung: 0,
      tk_chi: 'MB-CTY-MAU', loai_cp_thue: 'Chi phi khong hop le', nhan_cp_thue: 'Chi phí không hợp lệ tính thuế',
      loai_chung_tu: 'Hoá đơn VAT', tep_dinh_kem: [], nguoi_tao_ten: 'Kế Toán Mẫu', fin_ten: 'Kế Toán Mẫu', fin_luc: '2026-12-01 10:00',
      gd_ten: 'Giám Đốc Mẫu', gd_luc: '2026-12-03 09:00', ma_giao_dich: 'ACC-BTN-MAU-0001', ngay_thanh_toan: '2026-12-01',
      ten_nhan: 'CÔNG TY MẪU THIẾT BỊ BẾP', stk_nhan: '0000111122223333', ngan_hang_nhan: 'Ngân hàng Mẫu',
      noi_dung_ck: 'VAGABOND APP 261201 000999 THANH TOAN', email_da_gui: 0, ghi_chu: '' },
    dong: [{ cho_hoa_don: 1, tra_truoc: 1, hoa_don_bo_sung: '', hoa_don: '', so_hd_ncc: '', ngay_hd: '2026-12-01', so_tien: 9876500,
      noi_dung: 'Mua máy trộn bột 80 lít', ben_ban: '', po: [], pnk: [], scan: [], hddt: [], ncc_hd: '', trang_thai_hd: '', tep_dong: [] }],
    hd_sau: hdSau || [], phu_hd_sau: phu, ho_so_dinh_kem: [], unc: [], unc_go_duoc: 0,
    quyen: { lap: 1, fin: 1, gd: 0 } } };
}
var CHUA = { can: 9876500, da_noi: 0, con_thieu: 9876500, thua: 0, du: false };
var DU = { can: 9876500, da_noi: 9876500, con_thieu: 0, thua: 0, du: true };
var TO = [{ hoa_don: 'HDM-MAU-0001', so_hd_ncc: '00012345', ncc_ten: 'CÔNG TY MẪU THIẾT BỊ BẾP', ngay_hd: '2026-12-15', tien_khop: 9876500,
  bu_tru: 9876500, phieu_chi: 'APP-261201-000998', nhan: 'Đã ghi sổ, đã trả hết', da_ghi_so: 1 }];
var KD = { message: { kho: ['Kho Tổng - TV'], nhom: [], vai: ['Accounts User', 'Accounts Manager', 'Employee'],
  toi: { full_name: 'Kế Toán Mẫu', bo_phan: 'Kế toán' }, quyen_nen: null, ho_so_nv: null, cham_cong: {} } };
var DS = { message: { rows: [{ name: 'APP-261201-000999', trang_thai: 'Da thanh toan', nhan: 'Đã thanh toán', loai: 'TK cong ty',
  ten_ncc: 'CÔNG TY MẪU THIẾT BỊ BẾP', ncc: 'NCC-MAU', ngay: '2026-12-01', tong_tien: 9876500, so_hd: 1, so_cho_hoa_don: 1, so_da_noi_hoa_don: 0,
  ngay_thanh_toan: '2026-12-01', ma_giao_dich: 'ACC-BTN-MAU-0001', chip: ['cho_hoa_don', 'da_chi'] }],
  nhan: {}, quyen: { lap: 1, fin: 1, gd: 0 }, trang_thai_co: [], nhan_chip: {}, mo_ta_chip: {}, tk_chi_co: [], tong_tien: 9876500 } };
async function mo(t) {
  await t.click('.gt[data-nhom="KT"]'); await t.waitForSelector('[data-go="APPTT"]'); await t.click('[data-go="APPTT"]');
  await t.waitForSelector('[data-hs="APP-261201-000999"]'); await t.click('[data-hs="APP-261201-000999"]');
  await t.waitForTimeout(900);
}
async function moCuon(t) {
  await mo(t);
  await t.evaluate(function () { var e = document.querySelector('[data-hsd="0"]'); if (e) e.scrollIntoView({ block: 'start' }); });
  await t.waitForTimeout(300);
}
module.exports = [
  { ten: 'v858-cho-hoa-don', cho: '.gwrap', mo: moCuon, du_lieu: { 'vagabond.nhan_su.khoi_dong': KD, 'vagabond.ho_so_tt.danh_sach': DS, 'vagabond.ho_so_tt.chi_tiet': hoSo(CHUA) } },
  { ten: 'v858-da-gan-du', cho: '.gwrap', mo: moCuon, du_lieu: { 'vagabond.nhan_su.khoi_dong': KD, 'vagabond.ho_so_tt.danh_sach': DS, 'vagabond.ho_so_tt.chi_tiet': hoSo(DU, TO) } }
];
