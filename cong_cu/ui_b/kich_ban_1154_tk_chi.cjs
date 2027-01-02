/* v1154: hồ sơ thanh toán chọn tài khoản chi, chụp bằng ĐÚNG app_bep.js với máy chủ giả, dữ liệu bịa.
 *   node cong_cu/ui_b/chup.cjs --kich-ban cong_cu/ui_b/kich_ban_1154_tk_chi.cjs --che-do bat --khung 390x844 --ra /tmp/anh1154 */
'use strict';
var GOC = require('./kich_ban_976_ra_ho_so.cjs').filter(function (x) { return x.ten === 'v976-ra-ho-so'; })[0];
var MA = 'APP-261221-000902';
var TK = [{ ma: 'A', ten: 'Tiền gửi chính', ngan_hang: 'MB Bank', so_tk: '0000001111', tk_so_cai: '11211 - Tiền gửi MB' },
  { ma: 'B', ten: 'Thấu chi', ngan_hang: 'MB Bank', so_tk: '0000002222', tk_so_cai: '11213 - Tiền gửi thấu chi MB' },
  { ma: 'C', ten: 'Tiền gửi', ngan_hang: 'Shinhan Bank', so_tk: '0000003333', tk_so_cai: '11212 - Tiền gửi Shinhan' }];
function man(ten, nguon, them) {
  var hs = { message: { ho_so: { ma: MA, loai: 'NCC', trang_thai: 'Nhap', nhan: 'Nháp', ten_ncc: 'CÔNG TY BAO BÌ MẪU', so_ncc: 1, ngay: '2026-12-28', tong_tien: 20450000,
    con_lai: 20450000, da_tam_ung: 0, tep_dinh_kem: [], nguoi_tao: 'a', nguoi_tao_ten: 'Người Lập Mẫu', ten_nhan: 'CÔNG TY BAO BÌ MẪU', stk_nhan: '0000111122', ngan_hang_nhan: 'Ngân hàng Mẫu',
    noi_dung_ck: 'VAGABOND APP 261221 000902 THANH TOAN', nguon_chi: nguon },
    dong: [], hd_sau: [], ho_so_dinh_kem: [], unc: [], unc_go_duoc: 0, quyen: { lap: 1, fin: 1, gd: 0 } } };
  return { ten: ten, cho: '.gwrap', du_lieu: Object.assign({}, GOC.du_lieu, { 'vagabond.ho_so_tt.chi_tiet': hs, 'vagabond.ho_so_tt.ds_tk_chi': { message: { tk: TK } } }), mo: async function (t) {
    await GOC.mo(t); await t.click('[data-ra="xem"][data-ma="' + MA + '"]'); await t.waitForSelector('[data-hsv="chontkchi"]'); await t.waitForTimeout(500);
    await t.evaluate(function () { document.querySelector('[data-hsv="chontkchi"]').scrollIntoView({ block: 'center' }); }); await t.waitForTimeout(300);
    if (them) await them(t);
  } };
}
var MD = { ma: 'A', ten: 'Tiền gửi chính', ngan_hang: 'MB Bank', so_tk: '0000001111', mac_dinh: 1, doi_duoc: 1 };
module.exports = [
  man('v1154-mac-dinh', MD),
  man('v1154-chon', MD, async function (t) { await t.click('[data-hsv="chontkchi"]'); await t.waitForTimeout(600); }),
  man('v1154-thau-chi', { ma: 'B', ten: 'Thấu chi', ngan_hang: 'MB Bank', so_tk: '0000002222', mac_dinh: 0, doi_duoc: 1 })
];
