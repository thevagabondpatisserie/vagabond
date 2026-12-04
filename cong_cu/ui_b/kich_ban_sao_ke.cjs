/* v716: kịch bản máy chụp cho gắn sao kê của bút toán và màn Sao kê chưa có chứng từ.
 * Chạy đúng app_bep.js với máy chủ giả. Dữ liệu là dữ liệu bịa cho việc chụp, không lấy từ site thật.
 *
 *   node cong_cu/ui_b/chup.cjs --ra /tmp/anh --khung 390x844 --kich-ban cong_cu/ui_b/kich_ban_sao_ke.cjs --che-do bat
 */
'use strict';

var VAI = ['System Manager', 'Giám đốc', 'Accounts Manager', 'Accounts User', 'AP Giám đốc'];
var KD = { message: { kho: ['Kho Tổng - TV'], nhom: [], vai: VAI, toi: { full_name: 'Nguyễn Thử Nghiệm', bo_phan: 'Kế toán' }, quyen_nen: null, ho_so_nv: null, cham_cong: {} } };
var MB = '11211 - Tiền gửi MB Mẫu - TV', SH = '11212 - Tiền gửi Shinhan Mẫu - TV';

function moKt(go) {
  return async function (t) {
    await t.click('.gt[data-nhom="KT"]');
    await t.waitForSelector('[data-go="' + go + '"]');
    await t.click('[data-go="' + go + '"]');
    await t.waitForTimeout(400);
  };
}
function phia(them) {
  return Object.assign({ tk: MB, nhan: 'MB · 0000', chieu: 'vao', tien: 200000000, bank_account: ['MB-MAU'], dong_bo: 1, da_gan: 0, con: 200000000,
    trang_thai: 'chua', nhan_trang_thai: 'Chưa gắn sao kê', gan: [], gan_duoc: 1, goi_y: null }, them || {});
}
var SHINHAN = { tk: SH, nhan: 'Shinhan · 0001', chieu: 'ra', tien: 200000000, bank_account: [], dong_bo: 0, da_gan: 0, con: 200000000,
  trang_thai: 'khong_dong_bo', nhan_trang_thai: 'Không cần gắn', gan: [], gan_duoc: 0, goi_y: null };
function butToan(saoKe) {
  return { message: { ma: 'PKT-2026-90219', ngay: '2026-11-10', dien_giai: 'Chuyển tiền nội bộ từ Shinhan qua MB', trang_thai: 'Đã ghi sổ', nhap: 0, tong: 200000000,
    ghi_duoc: 1, sua_duoc: 0, duyet_o_cong_no: 0, sao_ke: saoKe,
    dong: [{ ma_dong: 'r1', tk: MB, ten_tk: '11211 - Tiền gửi MB Mẫu', no: 200000000, co: 0, ben: '', doi_duoc: 0 },
      { ma_dong: 'r2', tk: SH, ten_tk: '11212 - Tiền gửi Shinhan Mẫu', no: 0, co: 200000000, ben: '', doi_duoc: 0 }] } };
}
var DS_BT = { message: { tat_ca: 4, so_dong: 4, so_ngay: 60, con_nua: 0, lap_duoc: 1, ghi_duoc: 1, tong: 205800000,
  dem: { nhap: 1, da_ghi: 3, da_huy: 0, chua_gan: 1, da_gan: 1 },
  rows: [{ name: 'PKT-2026-90219', posting_date: '2026-11-10', docstatus: 1, total_debit: 200000000, user_remark: 'Chuyển tiền nội bộ từ Shinhan qua MB', sao_ke: 'chua' },
    { name: 'PKT-2026-90221', posting_date: '2026-11-18', docstatus: 1, total_debit: 4300000, user_remark: 'Phí phần mềm trừ thẻ Visa tháng 11', sao_ke: 'du' },
    { name: 'PKT-2026-90224', posting_date: '2026-11-30', docstatus: 1, total_debit: 1500000, user_remark: 'Phân bổ chi phí trả trước tháng 11', sao_ke: '' },
    { name: 'PKT-2026-90230', posting_date: '2026-12-02', docstatus: 0, total_debit: 0, user_remark: 'Trích lương tháng 11', sao_ke: '' }] } };
function dong(name, tien, ngay, mo, them) {
  return Object.assign({ name: name, tien: tien, con_lai: tien, date: ngay, bank_account: 'MB-MAU', nhan_ngan_hang: 'MB · 0000', mo_ta: mo,
    reference_number: '', dung_duoc: 1, vi_sao_khong: '', dung_tien: tien === 200000000 ? 1 : 0, khop_ma: 0, lech: Math.abs(200000000 - tien) }, them || {});
}
var UV = { message: { rows: [dong('BT-90001', 200000000, '2026-11-10', 'CHUYEN TIEN NOI BO TU SHINHAN QUA MB MAU'),
  dong('BT-90002', 150000000, '2026-11-12', 'KHACH SI MAU CHUYEN KHOAN DOT 1'),
  dong('BT-90003', 836000, '2026-11-14', 'TIEN VE DOI TAC MAU', { dung_duoc: 0, vi_sao_khong: 'Giao dịch đã được hồ sơ thanh toán APP-MAU dùng. Kiểm tra phiếu đang giữ trước khi đổi đối chiếu.' })],
  tong: 3, con_nua: 0, bat_dau: 0, so_tien: 200000000, chon_bo: 1, tai_khoan_sepay: [{ ma: 'MB-MAU', nhan: 'MB · 0000' }],
  chan_doan: { so_dong_quet: 3, so_dong_khop_loc: 3, so_dong_chua_dung: 1, so_ngay: 45, moi_nhat: '2026-11-14' } } };
function r(name, chieu, tien, ngay, mo, nhom, ten, viec, duoc) {
  return { name: name, chieu: chieu, tien: tien, ngay: ngay, mo_ta: mo, nhom: nhom, ten_nhom: ten, viec: viec, nhan_ngan_hang: 'MB · 0000', tk: MB, bank_account: 'MB-MAU', but_toan_duoc: duoc };
}
var SK = { message: { moc: '2026-11-01', lap_duoc: 1, so_dong: 5, so_ngay: 0, con_nua: 0, tong: { vao: 206831000, ra: 10243102 },
  dem_chieu: { '': 5, vao: 3, ra: 2 },
  dem_nhom: [{ ma: 'noi_bo', ten: 'Chuyển nội bộ giữa tài khoản công ty', so: 1 }, { ma: 'doi_tac', ten: 'Tiền đối tác về', so: 1 }, { ma: 'pancake', ten: 'Khách chuyển cho đơn Pancake chưa có bill', so: 1 },
    { ma: 'the', ten: 'Trừ thẻ Visa', so: 1 }, { ma: 'khac', ten: 'Chưa rõ nội dung', so: 1 }],
  rows: [r('BT-90001', 'vao', 200000000, '2026-11-10', 'CHUYEN TIEN NOI BO TU SHINHAN QUA MB MAU', 'noi_bo', 'Chuyển nội bộ giữa tài khoản công ty', 'Kế toán lập bút toán chuyển tiền ở Bút toán rồi bấm Gắn sao kê.', 1),
    r('BT-90005', 'ra', 9243102, '2026-11-20', 'RETAIL VISA PHAN MEM MAU 000001', 'the', 'Trừ thẻ Visa (Meta, phần mềm, phí ngoại tệ)', 'Kế toán lập phiếu chi, hoặc lập bút toán theo sao kê thẻ rồi bấm Gắn sao kê.', 1),
    r('BT-90006', 'vao', 5995000, '2026-11-21', 'KHACH MAU CHUYEN KHOAN S1O2T', 'pancake', 'Khách chuyển cho đơn Pancake chưa có bill', 'Sales tạo bill hoặc gắn ở Đối soát chuyển khoản.', 0),
    r('BT-90007', 'ra', 1000000, '2026-12-01', 'CHUYEN KHOAN MAU KHONG RO NOI DUNG', 'khac', 'Chưa rõ nội dung', 'Kế toán xác định từng khoản.', 1),
    r('BT-90003', 'vao', 836000, '2026-11-14', 'TIEN VE DOI TAC MAU', 'doi_tac', 'Tiền đối tác về (Grab, ShopeeFood, OnePay, Xanh SM, beFood, Payoo)', 'Kế toán lập phiếu thu tiền đối tác, gắn ở Đối chiếu ngân hàng.', 0)] } };
var BTC = { message: { con: 200000000, tk: MB, con_nua: 0, rows: [{ ma: 'PKT-2026-90219', ngay: '2026-11-10', con: 200000000, dien_giai: 'Chuyển tiền nội bộ từ Shinhan qua MB', dung_tien: 1 },
  { ma: 'PKT-2026-90240', ngay: '2026-11-11', con: 350000000, dien_giai: 'Gom hai lần chuyển tiền giữa hai tài khoản', dung_tien: 0 }] } };
var MAU = { message: { lap_duoc: 1, mau: [], tk_ngan_hang: [{ tk: MB, ten: '11211 - Tiền gửi MB Mẫu', mo_ta: 'MB · 0000' }, { tk: SH, ten: '11212 - Tiền gửi Shinhan Mẫu', mo_ta: 'Shinhan · 0001' }] } };
var NEN = { 'vagabond.nhan_su.khoi_dong': KD };
function dl(them) { return Object.assign({}, NEN, them); }
async function moBt(t) { await moKt('BT')(t); await t.click('[data-bt="PKT-2026-90219"]'); await t.waitForTimeout(400); }
async function moSk(t, i) { await moKt('SKCHO')(t); await t.click('[data-skc="' + i + '"]'); await t.waitForTimeout(400); }
var GY = { name: 'BT-90001', ngay: '2026-11-10', tien: 200000000, mo_ta: 'CHUYEN TIEN NOI BO TU SHINHAN QUA MB MAU' };
var DA = phia({ trang_thai: 'du', nhan_trang_thai: 'Đã gắn sao kê', da_gan: 200000000, con: 0, gan_duoc: 0,
  gan: [{ name: 'BT-90001', ngay: '2026-11-10', tien: 200000000, mo_ta: 'CHUYEN TIEN NOI BO TU SHINHAN QUA MB MAU', bo_duoc: 1 }] });

module.exports = [
  { ten: 'v716-but-toan-ds', cho: '.gwrap', mo: moKt('BT'), du_lieu: dl({ 'vagabond.but_toan.danh_sach': DS_BT }) },
  { ten: 'v716-but-toan-goi-y', cho: '.gwrap', mo: moBt, du_lieu: dl({ 'vagabond.but_toan.danh_sach': DS_BT, 'vagabond.but_toan.xem': butToan({ phia: [phia({ goi_y: GY }), SHINHAN], tom_tat: 'chua', ghi_chu: '' }) }) },
  { ten: 'v716-but-toan-chua-gan', cho: '.gwrap', mo: moBt, du_lieu: dl({ 'vagabond.but_toan.danh_sach': DS_BT, 'vagabond.but_toan.xem': butToan({ phia: [phia(), SHINHAN], tom_tat: 'chua', ghi_chu: '' }) }) },
  { ten: 'v716-but-toan-da-gan', cho: '.gwrap', mo: moBt, du_lieu: dl({ 'vagabond.but_toan.danh_sach': DS_BT, 'vagabond.but_toan.xem': butToan({ phia: [DA, SHINHAN], tom_tat: 'du', ghi_chu: '' }) }) },
  { ten: 'v716-but-toan-chon-sao-ke', cho: '.gwrap', mo: async function (t) { await moBt(t); await t.click('[data-btgan]'); await t.waitForTimeout(400); await t.click('.ksDong[data-gd="BT-90001"]'); await t.waitForTimeout(200); },
    du_lieu: dl({ 'vagabond.but_toan.danh_sach': DS_BT, 'vagabond.but_toan.xem': butToan({ phia: [phia(), SHINHAN], tom_tat: 'chua', ghi_chu: '' }), 'vagabond.but_toan_sao_ke.ung_vien': UV }) },
  { ten: 'v716-sao-ke-cho-ds', cho: '.gwrap', mo: moKt('SKCHO'), du_lieu: dl({ 'vagabond.sao_ke_cho.danh_sach': SK }) },
  { ten: 'v716-sao-ke-cho-mot', cho: '.gwrap', mo: function (t) { return moSk(t, 0); }, du_lieu: dl({ 'vagabond.sao_ke_cho.danh_sach': SK }) },
  { ten: 'v716-sao-ke-cho-chi-duong', cho: '.gwrap', mo: function (t) { return moSk(t, 2); }, du_lieu: dl({ 'vagabond.sao_ke_cho.danh_sach': SK }) },
  { ten: 'v716-sao-ke-cho-gan-bt', cho: '.gwrap', mo: async function (t) { await moSk(t, 0); await t.click('#skcGan'); await t.waitForTimeout(400); },
    du_lieu: dl({ 'vagabond.sao_ke_cho.danh_sach': SK, 'vagabond.sao_ke_cho.but_toan_cho': BTC }) },
  { ten: 'v716-lap-tu-sao-ke', cho: '.gwrap', mo: async function (t) { await moSk(t, 0); await t.click('#skcLap'); await t.waitForSelector('[data-hc]'); await t.click('[data-hc]'); await t.waitForTimeout(500); },
    du_lieu: dl({ 'vagabond.sao_ke_cho.danh_sach': SK, 'vagabond.but_toan.danh_sach_mau': MAU }) }
];
