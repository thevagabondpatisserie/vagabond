/* v1133: kết quả rà ngay trong từng hồ sơ thanh toán, chụp bằng ĐÚNG app_bep.js với máy chủ giả, dữ liệu bịa.
 *   node cong_cu/ui_b/chup.cjs --kich-ban cong_cu/ui_b/kich_ban_1133_ra_trong_ho_so.cjs --che-do bat --khung 390x844 --ra /tmp/anh1133 */
'use strict';
var GOC = require('./kich_ban_976_ra_ho_so.cjs').filter(function (x) { return x.ten === 'v976-ra-ho-so'; })[0];
var MA = 'APP-261221-000902';
var HS = { message: { ho_so: { ma: MA, loai: 'Hoan ung HD', trang_thai: 'Cho giam doc', nhan: 'Chờ giám đốc duyệt', ten_ncc: 'NHÂN VIÊN MẪU - HOÀN ỨNG', so_ncc: 13,
  ngay: '2026-12-21', tong_tien: 16944000, con_lai: 16944000, da_tam_ung: 0, tep_dinh_kem: [], nguoi_tao: 'a', nguoi_tao_ten: 'Người Lập Mẫu', fin_boi: 'b', fin_ten: 'Kế Toán Mẫu', fin_luc: '2026-12-22 10:00',
  ten_nhan: 'NHÂN VIÊN MẪU', stk_nhan: '0000111122', ngan_hang_nhan: 'Ngân hàng Mẫu' },
  dong: [], hd_sau: [], ho_so_dinh_kem: [], unc: [], unc_go_duoc: 0, quyen: { lap: 1, fin: 1, gd: 1 } } };
function hang(muc, nhan, ly, nhac) { return { message: { row: { ma: MA, ten: 'NHÂN VIÊN MẪU', loai_nhan: 'Hoàn ứng có HĐ', tien: 16944000, so_khoan: 15, muc: muc, nhan: nhan,
  ly: ly.map(function (c) { return { muc: muc, cau: c }; }), nhac: nhac, tien_ra: 'chua', ky_duoc: 1, dau: 'x' } } }; }
function man(ten, tra, them) {
  var du = Object.assign({}, GOC.du_lieu, { 'vagabond.ho_so_tt.chi_tiet': HS, 'vagabond.ra_app.mot': tra });
  return { ten: ten, cho: '.gwrap', du_lieu: du, mo: async function (t) {
    await GOC.mo(t); await t.click('[data-ra="xem"][data-ma="' + MA + '"]'); await t.waitForSelector('#raMot'); await t.waitForTimeout(700);
    if (them) await them(t);
  } };
}
var XEM = hang('Can xem', 'Cần xem', ['Chổi mẫu, Nhựa: phiếu nhập chưa ghi giá (0 đ), hoá đơn 38.000 đ, chưa có lần mua trước để so. Xem giá có đúng không.'],
  ['Thấp hơn phiếu nhập 96.000 đ: Nước mẫu 55.000 đ. Hoá đơn HDM-MAU-1: 1.543.000 đ, phiếu nhập 1.639.000 đ.', 'Người lập và người ký cấp kế toán là một người.']);
module.exports = [
  man('v1133-can-xem', XEM),
  man('v1133-mo-luu-y', XEM, async function (t) { await t.click('#raMot [data-ra="mo"]'); await t.waitForTimeout(300); }),
  man('v1133-nen-duyet', hang('Dat', 'Nên duyệt', [], [])),
  man('v1133-chua-nen', hang('Bi chan', 'Chưa nên duyệt', ['Số tài khoản nhận chưa khai cho nhà cung cấp này.', 'Sao kê đã chi 33.888.000 đ mang mã hồ sơ này, nhiều hơn số phải trả 16.944.000 đ. Kiểm có chuyển hai lần không.'], [])),
  man('v1133-hoi-lai', XEM, async function (t) { await t.click('[data-hsv="gd"]'); await t.waitForTimeout(500); })
];
