/* v780: kịch bản máy chụp màn Lô chi MB. Dữ liệu bịa, không lấy từ site thật. */
'use strict';
var VAI = ['System Manager', 'Accounts Manager', 'Accounts User', 'AP Giám đốc'];
var KD = { message: { kho: ['Kho Tổng - TV'], nhom: [], vai: VAI, toi: { full_name: 'Nguyễn Thử Nghiệm', bo_phan: 'Kế toán' }, quyen_nen: null, ho_so_nv: null, cham_cong: {} } };
var HS = { message: { rows: [], nhan: {}, quyen: { lap: 1, fin: 1, gd: 1 }, trang_thai_co: [], nhan_chip: {}, mo_ta_chip: {}, tk_chi_co: [], tong_tien: 0 } };
var Q = { fin: true, gd: true };
var DS = { message: { quyen: Q, nhan: { Nhap: 'Đang soát', 'Ke toan duyet': 'Kế toán đã duyệt', 'Da xuat': 'Đã xuất tệp', Xong: 'Đã ghi nhận đủ', Huy: 'Đã huỷ' }, rows: [
  { name: 'LC-261210-002', trang_thai: 'Nhap', nhan_tt: 'Đang soát', ban: 1, tong: 186450000, so_dong: 12, ngay: '2026-12-10', so_chan: 1, so_xem: 3, so_chua: 0, kt_dung_ban: false, gd_dung_ban: false },
  { name: 'LC-261210-001', trang_thai: 'Da xuat', nhan_tt: 'Đã xuất tệp', ban: 2, tong: 139489517, so_dong: 16, ngay: '2026-12-10', so_chan: 0, so_xem: 0, so_chua: 0, kt_dung_ban: true, gd_dung_ban: false },
  { name: 'LC-261205-001', trang_thai: 'Xong', nhan_tt: 'Đã ghi nhận đủ', ban: 1, tong: 98000000, so_dong: 9, ngay: '2026-12-05', so_chan: 0, so_xem: 0, so_chua: 0, kt_dung_ban: true, gd_dung_ban: true }] } };
function d(i, ten, tien, kq, sau, ly, them) {
  return Object.assign({ idx: i, ho_so: 'APP-261210-0001' + (10 + i), ncc: 'NCC-MAU-' + i, ten_ncc: ten, ten_nhan: ten.toUpperCase(), stk4: '00' + (10 + i), ngan_hang: 'NGAN HANG MAU', so_tien: tien,
    noi_dung: 'VAGABOND APP-261210-0001' + (10 + i) + ' THANH TOAN HD000' + i, ket_qua: kq, nhan_kq: { Dat: 'Đạt', 'Can xem': 'Cần xem', 'Bi chan': 'Bị chặn', 'Chua kiem': 'Chưa kiểm' }[kq],
    ly_do: ly || [], nhac: [], chap_nhan: false, chap_nhan_ly_do: '', tt_hs: 'Cho giam doc', nhan_hs: 'Chờ giám đốc duyệt', sau_chi: sau,
    nhan_sau_chi: { chua: 'Chưa thấy tiền ra', khop: 'Đã khớp sao kê', cho_gd: 'Chờ giám đốc duyệt', lech: 'Cần đối chiếu', ghi: 'Đã ghi nhận' }[sau], cau_sau_chi: '' }, them || {});
}
var DONG = [
  d(1, 'Công ty Bơ Sữa Mẫu', 42500000, 'Bi chan', 'chua', [{ muc: 'Bi chan', nhan: 'Bị chặn', cau: 'Số tài khoản trên hồ sơ không có trong danh sách tài khoản của nhà cung cấp. Thu mua khai tài khoản cho nhà cung cấp trước, hoặc sửa tài khoản trên hồ sơ.' }]),
  d(2, 'Công ty Bao Bì Mẫu', 118200000, 'Can xem', 'chua', [{ muc: 'Can xem', nhan: 'Cần xem', cau: 'Khoản từ 100.000.000 đ trở lên luôn cần kế toán xem lại.' }]),
  d(3, 'Hộ kinh doanh Trái Cây Mẫu', 6350000, 'Can xem', 'chua', [{ muc: 'Can xem', nhan: 'Cần xem', cau: 'Tài khoản nhận mới khai hay sửa ngày 02/12/2026 (dưới 30 ngày). Gọi nhà cung cấp xác nhận trước khi chuyển.' }], { nhac: ['Nhà cung cấp chưa có email kế toán: thư báo đã thanh toán sẽ không tự gửi.'] }),
  d(4, 'Công ty Bột Mì Mẫu', 9870000, 'Can xem', 'chua', [{ muc: 'Can xem', nhan: 'Cần xem', cau: 'Hoá đơn PI-MAU-04 lệch tiền với phiếu nhập: nhập 9.570.000 đ, hoá đơn 9.870.000 đ.' }], { chap_nhan: true, chap_nhan_ly_do: 'Đã gọi Thu mua: phiếu nhập thiếu phí vận chuyển.' }),
  d(5, 'Công ty Trứng Mẫu', 3480000, 'Dat', 'chua'),
  d(6, 'Công ty Socola Mẫu', 6050000, 'Dat', 'chua')];
var LO = { ma: 'LC-261210-002', ban: 2, trang_thai: 'Nhap', nhan_tt: 'Đang soát', tong: 186450000, so_dong: 6, ke_toan_ban: 0, gd_ban: 0, xuat_ban: 1, tep_cu: true, ten_tep: '',
  chua_duyet: ['APP-261210-000111 đang Bị chặn.', 'APP-261210-000112 Cần xem, kế toán chưa chấp nhận ở bản 2.', 'APP-261210-000113 Cần xem, kế toán chưa chấp nhận ở bản 2.'],
  so_du: 'Số dư khả dụng: chưa kiểm. Máy chỉ thấy số dư SePay báo, không gồm hạn mức thấu chi. Kế toán xem trên MB Biz trước khi duyệt OTP.', mot_lenh: '', quyen: Q, dong: DONG };
var SAU = Object.assign({}, LO, { ma: 'LC-261210-001', trang_thai: 'Da xuat', nhan_tt: 'Đã xuất tệp', ban: 2, ke_toan_ban: 2, xuat_ban: 2, tep_cu: false, chua_duyet: [], dong: [
  d(1, 'Công ty Bơ Sữa Mẫu', 42500000, 'Dat', 'khop', [], { tt_hs: 'Da duyet', nhan_hs: 'Đã duyệt' }),
  d(2, 'Công ty Bao Bì Mẫu', 18200000, 'Dat', 'cho_gd'),
  d(3, 'Hộ kinh doanh Trái Cây Mẫu', 6350000, 'Dat', 'lech'),
  d(4, 'Công ty Bột Mì Mẫu', 9870000, 'Dat', 'ghi', [], { tt_hs: 'Da thanh toan', nhan_hs: 'Đã thanh toán' }),
  d(5, 'Công ty Trứng Mẫu', 3480000, 'Dat', 'chua')] });
var UV = { message: { rows: [
  { ho_so: 'APP-261210-000111', ten_ncc: 'Công ty Bơ Sữa Mẫu', trang_thai: 'Cho giam doc', nhan: 'Chờ giám đốc duyệt', so_tien: 42500000, co_tk: true },
  { ho_so: 'APP-261210-000112', ten_ncc: 'Công ty Bao Bì Mẫu', trang_thai: 'Da duyet', nhan: 'Đã duyệt', so_tien: 118200000, co_tk: true },
  { ho_so: 'APP-261210-000113', ten_ncc: 'Hộ kinh doanh Trái Cây Mẫu', trang_thai: 'Cho giam doc', nhan: 'Chờ giám đốc duyệt', so_tien: 6350000, co_tk: false },
  { ho_so: 'APP-261209-000098', ten_ncc: 'Công ty Bột Mì Mẫu', trang_thai: 'Cho giam doc', nhan: 'Chờ giám đốc duyệt', so_tien: 9870000, co_tk: true }] } };
var NEN = { 'vagabond.nhan_su.khoi_dong': KD, 'vagabond.ho_so_tt.danh_sach': HS, 'vagabond.lo_chi.ds': DS, 'vagabond.lo_chi.ung_vien': UV };
function dl(t) { return Object.assign({}, NEN, t || {}); }
async function moDs(t) {
  await t.click('.gt[data-nhom="KT"]');
  await t.waitForSelector('[data-go="APPTT"]');
  await t.click('[data-go="APPTT"]');
  await t.waitForSelector('#hsLoChi');
  await t.click('#hsLoChi');
  await t.waitForTimeout(500);
}
module.exports = [
  { ten: 'v780-lo-chi-ds', cho: '.gwrap', mo: moDs, du_lieu: dl() },
  { ten: 'v780-lo-chi-tao', cho: '.gwrap', mo: async function (t) { await moDs(t); await t.click('#lcMoi'); await t.waitForTimeout(500); await t.click('[data-uv="APP-261210-000111"]'); await t.waitForTimeout(200); await t.click('[data-uv="APP-261210-000112"]'); await t.waitForTimeout(300); }, du_lieu: dl() },
  { ten: 'v780-lo-chi-xem', cho: '.gwrap', mo: async function (t) { await moDs(t); await t.click('[data-lc="LC-261210-002"]'); await t.waitForTimeout(600); }, du_lieu: dl({ 'vagabond.lo_chi.chi_tiet': { message: LO } }) },
  { ten: 'v780-lo-chi-dong', cho: '.gwrap', mo: async function (t) { await moDs(t); await t.click('[data-lc="LC-261210-002"]'); await t.waitForTimeout(600); await t.click('[data-lcd="APP-261210-000113"]'); await t.waitForTimeout(400); }, du_lieu: dl({ 'vagabond.lo_chi.chi_tiet': { message: LO } }) },
  { ten: 'v780-lo-chi-sau', cho: '.gwrap', mo: async function (t) { await moDs(t); await t.click('[data-lc="LC-261210-001"]'); await t.waitForTimeout(600); }, du_lieu: dl({ 'vagabond.lo_chi.chi_tiet': { message: SAU } }) }
];
