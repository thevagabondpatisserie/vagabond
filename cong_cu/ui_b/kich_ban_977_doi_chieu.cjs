/* v977: thẻ Đối chiếu công nợ của màn Công nợ phải trả. Dữ liệu bịa.
 *
 *   node cong_cu/ui_b/chup.cjs --ra /tmp/anh --khung 390x844 --che-do bat --kich-ban cong_cu/ui_b/kich_ban_977_doi_chieu.cjs
 */
'use strict';
function r(ncc, ten, chip, cuoi, them) {
  return Object.assign({ ncc: ncc, ma: ncc, ten: ten, nhom: 'Nguyên liệu', mst: '', chip: chip, tong: { VND: { dau: 0, phat_sinh: cuoi * 3, thanh_toan: cuoi * 2, dieu_chinh: 0, cuoi: cuoi } }, bb: 'BB' + ncc, gui_luc: '2027-01-02 09:05',
    han: '2027-01-07', qua_han: 0, xem_luc: '', tra_loi_luc: '', so_ncc: '', so_tep: 0, so_lan_gui: 1 }, them || {});
}
var LECH = r('N1', 'Công ty Nguyên liệu Mẫu', 'lech', 18450000, { tra_loi_luc: '2027-01-03 10:20', so_ncc: '21450000', so_tep: 1 });
var DS = { dong: [LECH, r('N2', 'Công ty Bơ Sữa Mẫu Sài Gòn', 'doi', 9200000, { tra_loi_luc: '2027-01-03 08:00' }), r('N3', 'Hộ kinh doanh Trái cây Mẫu', 'chua_gui', 6300000, { gui_luc: '', han: '' }),
  r('N4', 'Công ty Bao bì Mẫu', 'cho', 4100000, { xem_luc: '2027-01-03 14:00' }), r('N5', 'Công ty Trà Mẫu', 'cho', 2500000, { gui_luc: '2026-12-25 09:00', han: '2027-01-05', qua_han: 1 }), r('N6', 'Công ty Hoa Mẫu', 'xong', 1200000, { tra_loi_luc: '2027-01-03 16:40' })],
  so: 6, con_nua: false, dem: { tat_ca: 6, lech: 1, doi: 1, chua_gui: 1, cho: 2, xong: 1 }, tong: { VND: 41750000 }, cong_ty: 'Công ty Mẫu', cac_cong_ty: ['Công ty Mẫu'], cac_nhom: ['Nguyên liệu'],
  ky: '2026', ten_ky: 'Năm 2026', den: '2026-12-31', het_ky: 1, cac_ky: [{ k: '2027', ten: 'Năm nay' }, { k: '2026', ten: 'Năm trước' }, { k: '2027-01', ten: 'Tháng này' }, { k: '2026-12', ten: 'Tháng trước' }] };
var KHOI = [{ tien_te: 'VND', dau: 0, phat_sinh: 55350000, thanh_toan: 36900000, dieu_chinh: 0, cuoi: 18450000, dong: [
  { ngay: '2026-11-03', ngay_goc: '2026-11-02', loai: 'Hoá đơn', ma: 'HDM-26-11-0001', so_hd: '00000123', phat_sinh: 36900000, thanh_toan: 0, dieu_chinh: 0 },
  { ngay: '2026-11-20', ngay_goc: '', loai: 'Thanh toán', ma: 'PC-26-11-0009', so_hd: '', phat_sinh: 0, thanh_toan: 36900000, dieu_chinh: 0 },
  { ngay: '2026-12-15', ngay_goc: '2026-12-14', loai: 'Hoá đơn', ma: 'HDM-26-12-0042', so_hd: '00000187', phat_sinh: 18450000, thanh_toan: 0, dieu_chinh: 0 }] }];
var CT = Object.assign({}, LECH, { cong_ty: 'Công ty Mẫu', ky: '2026', ten_ky: 'Năm 2026', tu: '2026-01-01', den: '2026-12-31', het_ky: 1, khoi: KHOI, email: 'ketoan@example.com', han_moi: '2027-01-08', co_link: 1,
  nguoi_gui: 'Nhân viên Thu mua', phan_hoi: '', ten_nguoi: 'Trần Thị Mẫu', chuc_vu: 'Kế toán công nợ', ghi_chu: 'Hoá đơn số 00000201 ngày 28/12 chưa thấy trong danh sách.', tong_luu: null, tep: [{ ma: 'F1', ten: 'bang-ke-cong-no-2026.xlsx', luc: '2027-01-03 10:22' }] });
CT.xm = { ncc: 'N1', ten: CT.ten, email: '', sdt: '', cho: 1, cho_email: 'ketoan@example.com', cho_sdt: '900000111', nguoi_de_nghi: 'Nhân viên Thu mua', cua_toi: 0, khop_ho_so: 1, duoc_duyet: 1 };
DS.cho_duyet = 2;
var DU = { 'vagabond.xac_minh_ncc.ds_cho': { message: { dong: [CT.xm, Object.assign({}, CT.xm, { ncc: 'N2', ten: 'Công ty Bơ Sữa Mẫu Sài Gòn', cho_email: 'la@example.com', cho_sdt: '', khop_ho_so: 0 })] } }, 'vagabond.doi_chieu_ncc.danh_sach': { message: DS }, 'vagabond.doi_chieu_ncc.chi_tiet': { message: CT },
  'vagabond.cong_no_ncc.danh_sach': { message: { cong_ty: 'Công ty Mẫu', cac_cong_ty: ['Công ty Mẫu'], cac_nhom: [], ngay_doc: '2027-01-03', so_hd: 0, so_ncc: 0, tong_theo_tien: {}, dem: {}, con_nua: false, dong: [] } } };
async function vao(t) {
  await t.click('.gt[data-nhom="KT"]').catch(function () {});
  await t.waitForSelector('[data-go="CNPT"]', { timeout: 10000 });
  await t.click('[data-go="CNPT"]');
  await t.waitForSelector('[data-cntthe="dc"]', { timeout: 10000 });
  await t.click('[data-cntthe="dc"]');
  await t.waitForSelector('[data-dcmo]', { timeout: 10000 });
  await t.waitForTimeout(400);
}
async function ct(t) { await vao(t); await t.click('[data-dcmo="0"]'); await t.waitForSelector('#dcGui'); await t.waitForTimeout(400); }
var HS = Object.assign({}, DU, { 'vagabond.doi_chieu_ncc.chi_tiet': { message: Object.assign({}, CT, { xm: Object.assign({}, CT.xm, { email: 'ketoan@example.com', tu_ho_so: 1, cho: 0, cho_email: '', cho_sdt: '' }) }) } });
module.exports = [
  { ten: 'dc-hoso', cho: '.gwrap', du_lieu: HS, mo: async function (t) { await ct(t); await t.evaluate(function () { document.querySelector('#dcNhanMa').scrollIntoView({ block: 'end' }); }); await t.waitForTimeout(300); } },
  { ten: 'dc-duyet', cho: '.gwrap', du_lieu: DU, mo: async function (t) { await vao(t); await t.click('#dcDuyet'); await t.waitForSelector('[data-dcduyet]'); await t.waitForTimeout(300); } },
  { ten: 'dc-nhanma', cho: '.gwrap', du_lieu: DU, mo: async function (t) { await ct(t); await t.click('#dcNhanMa'); await t.waitForSelector('#dcXmEmail'); await t.waitForTimeout(300); } },
  { ten: 'dc-ds', cho: '.gwrap', du_lieu: DU, mo: vao },
  { ten: 'dc-ct', cho: '.gwrap', du_lieu: DU, mo: ct },
  { ten: 'dc-gui', cho: '.gwrap', du_lieu: DU, mo: async function (t) { await ct(t); await t.click('#dcGui'); await t.waitForSelector('#dcEmail'); await t.waitForTimeout(300); } }
];
