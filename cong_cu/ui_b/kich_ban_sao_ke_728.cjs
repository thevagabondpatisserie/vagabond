/* v728: kịch bản máy chụp cho Duyệt và ghi sổ bút toán máy soạn, duyệt cả loạt, ghi tiền khách trả trước.
 * Dữ liệu bịa cho việc chụp, không lấy từ site thật.
 *
 *   node cong_cu/ui_b/chup.cjs --ra /tmp/anh --khung 390x844 --kich-ban cong_cu/ui_b/kich_ban_sao_ke_728.cjs --che-do bat
 */
'use strict';

var VAI = ['System Manager', 'Accounts Manager', 'Accounts User'];
var KD = { message: { kho: ['Kho Tổng - TV'], nhom: [], vai: VAI, toi: { full_name: 'Nguyễn Thử Nghiệm', bo_phan: 'Kế toán' }, quyen_nen: null, ho_so_nv: null, cham_cong: {} } };
var MB = '11211 - Tiền gửi MB Mẫu - TV';
var TEN_DT = 'Tiền đối tác về (Grab, ShopeeFood, OnePay, Xanh SM, beFood, Payoo, thẻ Shinhan)';
var VIEC_DT = 'Máy soạn sẵn bút toán: kế toán mở Sao kê chưa có chứng từ, kiểm rồi bấm Duyệt và ghi sổ.';
function soan(tien, cho) {
  return [{ tk: MB, nhan: 'MB · 0000', no: tien, co: 0 }, { tk: cho, nhan: 'Chờ tiền về ' + cho.split(' - ')[1] + ' · ' + cho.split(' - ')[0], no: 0, co: tien }];
}
function r(name, chieu, tien, ngay, mo, nhom, ten, viec, them) {
  return Object.assign({ name: name, chieu: chieu, tien: tien, ngay: ngay, mo_ta: mo, nhom: nhom, ten_nhom: ten, viec: viec, nhan_ngan_hang: 'MB · 0000', tk: MB, bank_account: 'MB-MAU', but_toan_duoc: 1 }, them || {});
}
var SHN = '13881 - Thẻ ShinhanBank Mẫu - TV', ONE = '13882 - OnePay Mẫu - TV';
var ROWS = [
  r('BT-91001', 'vao', 41000000, '2026-12-05', 'SHINHAN THANH TOAN CHO MID 000000000001 NGAY 04/12', 'doi_tac', TEN_DT, VIEC_DT,
    { but_toan_duoc: 0, doi_tac: 'shinhan', hinh_thuc: 'Thẻ - ShinhanBank', may_soan: 1, soan: soan(41000000, SHN) }),
  r('BT-91002', 'vao', 31250000, '2026-12-05', 'ONEPAY TAM UNG VAGABOND VIETQR MAU', 'doi_tac', TEN_DT, VIEC_DT,
    { but_toan_duoc: 0, doi_tac: 'onepay', hinh_thuc: 'OnePay', may_soan: 1, soan: soan(31250000, ONE) }),
  r('BT-91003', 'vao', 2750000, '2026-12-05', 'GRAB MAU THANH TOAN DOI TAC', 'doi_tac', TEN_DT, VIEC_DT,
    { but_toan_duoc: 0, doi_tac: 'grab', hinh_thuc: 'GrabFood', may_soan: 0, soan: [] }),
  r('BT-91004', 'vao', 25000000, '2026-12-06', 'CONG TY MAU CHUYEN TIEN COC 50 PHAN TRAM HD-MAU-01', 'khac', 'Chưa rõ nội dung', 'Kế toán xác định từng khoản.')
];
var SK = { message: { moc: '2026-11-01', lap_duoc: 1, duyet_duoc: 1, so_dong: 4, so_ngay: 0, con_nua: 0, tong: { vao: 100000000, ra: 0 },
  dem_chieu: { '': 4, vao: 4, ra: 0 }, may_soan: { so: 2, tien: 72250000 },
  dem_nhom: [{ ma: 'doi_tac', ten: 'Tiền đối tác về', so: 3 }, { ma: 'khac', ten: 'Chưa rõ nội dung', so: 1 }], rows: ROWS } };
var GY = { message: { con: 25000000, rows: [
  { name: 'THD-MAU-0001', so_hop_dong: 'HD-MAU-01', khach: 'KH-MAU-1', ten_khach: 'Công ty Mẫu Một', con: 25000000, co_ma: 1, dung_tien: 1 },
  { name: 'THD-MAU-0002', so_hop_dong: 'HD-MAU-07', khach: 'KH-MAU-2', ten_khach: 'Công ty Mẫu Hai', con: 25000000, co_ma: 0, dung_tien: 1 }] } };
var NEN = { 'vagabond.nhan_su.khoi_dong': KD, 'vagabond.sao_ke_cho.danh_sach': SK };
function dl(them) { return Object.assign({}, NEN, them || {}); }
async function moSk(t) {
  await t.click('.gt[data-nhom="KT"]');
  await t.waitForSelector('[data-go="SKCHO"]');
  await t.click('[data-go="SKCHO"]');
  await t.waitForTimeout(400);
}
async function moDong(t, i) { await moSk(t); await t.click('[data-skc="' + i + '"]'); await t.waitForTimeout(400); }

var DS_BT = { message: { tat_ca: 0, so_dong: 0, so_ngay: 60, con_nua: 0, lap_duoc: 1, ghi_duoc: 1, tong: 0, dem: { nhap: 0, da_ghi: 0, da_huy: 0, chua_gan: 0, da_gan: 0 }, rows: [] } };
var MAU_BT = { message: { lap_duoc: 1, tk_ngan_hang: [], mau: [{ k: 'coc_mau', ten: 'Khách cọc mẫu', icon: '💰', mo_ta: 'Mẫu chụp màn: Nợ ngân hàng, Có phải thu khách, Có phải trả nhà cung cấp.', thieu_tk: [], chon_ngan_hang: 0,
  dong: [{ tk: '11211', tk_day_du: MB, ten_tk: 'Tiền gửi MB Mẫu', ben: 'no', nhan: 'Tiền vào MB', tu_tinh: 0, can_ben: 0, loai_ben: '' },
    { tk: '131', tk_day_du: '131 - Phải thu khách hàng - TV', ten_tk: 'Phải thu khách hàng', ben: 'co', nhan: 'Phải thu khách hàng', tu_tinh: 0, can_ben: 1, loai_ben: 'Customer' },
    { tk: '331', tk_day_du: '331 - Phải trả người bán - TV', ten_tk: 'Phải trả người bán', ben: 'co', nhan: 'Phải trả người bán', tu_tinh: 0, can_ben: 1, loai_ben: 'Supplier' }] }] } };
async function moBtLap(t) {
  await t.click('.gt[data-nhom="KT"]');
  await t.waitForSelector('[data-go="BT"]');
  await t.click('[data-go="BT"]');
  await t.waitForSelector('#btMoi');
  await t.click('#btMoi');
  await t.waitForSelector('[data-hc="coc_mau"]');
  await t.click('[data-hc="coc_mau"]');
  await t.waitForTimeout(400);
}

module.exports = [
  { ten: 'v728-sao-ke-ds', cho: '.gwrap', mo: moSk, du_lieu: dl() },
  { ten: 'v728-sao-ke-shinhan', cho: '.gwrap', mo: function (t) { return moDong(t, 0); }, du_lieu: dl() },
  { ten: 'v728-sao-ke-grab-chua-khai', cho: '.gwrap', mo: function (t) { return moDong(t, 2); }, du_lieu: dl() },
  { ten: 'v728-sao-ke-loat', cho: '.gwrap', mo: async function (t) { await moSk(t); await t.click('#skcLoat'); await t.waitForTimeout(400); }, du_lieu: dl() },
  { ten: 'v728-sao-ke-tra-truoc', cho: '.gwrap', mo: async function (t) { await moDong(t, 3); await t.click('#skcTraTruoc'); await t.waitForTimeout(500); await t.click('[data-skctp="0"]'); await t.waitForTimeout(300); },
    du_lieu: dl({ 'vagabond.sao_ke_duyet.goi_y_tra_truoc': GY }) },
  { ten: 'v729-but-toan-chon-ben', cho: '.gwrap', mo: moBtLap, du_lieu: dl({ 'vagabond.but_toan.danh_sach': DS_BT, 'vagabond.but_toan.danh_sach_mau': MAU_BT }) }
];
