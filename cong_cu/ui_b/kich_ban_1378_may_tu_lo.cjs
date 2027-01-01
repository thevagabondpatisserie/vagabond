/* v1378 Đối soát nhà cung cấp: nguồn máy đã tự xác nhận và nguồn chờ máy xác nhận. Dữ liệu bịa.
 *   node cong_cu/ui_b/chup.cjs --kich-ban cong_cu/ui_b/kich_ban_1378_may_tu_lo.cjs --che-do bat \
 *     --khung 390x844 --ra /tmp/anh1378
 */
'use strict';
var VAI = ['System Manager', 'Accounts Manager', 'Accounts User'];
var KD = { message: { kho: ['Kho Tổng - TV'], nhom: [], vai: VAI, toi: { full_name: 'Nguyễn Thử Nghiệm', bo_phan: 'Kế toán' }, quyen_nen: null, ho_so_nv: null, cham_cong: {} } };
var HT = { message: { trang: 'chay', dia_chi: 'doisoat@vi-du.vn', doc_luc: '2027-01-02 09:15:00', loi: '', ve_hom_nay: 3, chua_ve: 0, bi_chan: 0, cho_duyet: 0, thieu: [], quan_tri: 1, giam_doc: 1 } };
var NHAN = ['Nhận qua hộp thư', 'Chữ ký số hợp lệ', 'Đọc đủ 12 dòng', 'Đã thấy tiền về', 'Đủ chứng từ'];
function nguon(ten, vendor, xong) {
  return { name: ten, nhom: 'Tiền bán', vendor: vendor, ten_mau: vendor, tu_ngay: '2026-12-31', den_ngay: '2026-12-31', ngay_tien_ve: '2026-12-31',
    trang_thai: 'Đã nhận', trang_thai_tien: 'Đã thấy tiền về', thuc_nhan: 3000000, so_dong: 12, so_moi: 12, so_trung: 0, so_loi: 0, so_da_noi: 12,
    so_chua_noi: 0, kenh_nhan: 'Hộp thư đối soát', duong_vao: 'Từ thư', ten_tep: 'bao-cao.pdf', creation: '2027-01-01 08:00:00',
    xac_nhan_luc: xong ? '2027-01-01 09:00:00' : null, xac_nhan_boi: xong ? 'Administrator' : null,
    buoc: xong ? { tt: 'xxxxxx', hien: 7, ghi: 'Đã hoàn tất', nhan: NHAN.concat(['Máy đã xác nhận, đủ năm bước']), xac_nhan_duoc: 0 }
      : { tt: 'xxxxxv', hien: 6, ghi: 'Đủ năm bước, máy tự xác nhận trong một giờ', nhan: NHAN.concat(['Đủ năm bước, máy tự xác nhận trong một giờ']), xac_nhan_duoc: 1 } };
}
var A = nguon('DSN-1', 'GrabFood', true), B = nguon('DSN-2', 'Shinhan POS', false);
var DS = { message: { hang: [A, B], con: 0, dem: { tat_ca: 2 }, vendor: ['GrabFood', 'Shinhan POS'], dem_duong: {}, dem_buoc: {}, dem_vendor: {}, tong: {},
  cong_ty_nhan: ['Công ty Mẫu'], nhan_cong_ty: {} } };
function ct(n) {
  return { message: { nguon: n, buoc: n.buoc, them: { tien_ve: 'Shinhan trả 2 khoản theo từng máy thẻ, cộng đúng 3.000.000 đồng.', canh_bao: [], ban_sua: [] },
    dong: [], con: 0, quyen: { xac_nhan: 1, duyet: 0 }, thu: null } };
}
async function mo(t) {
  await t.click('.gt[data-nhom="KT"]');
  await t.waitForSelector('[data-go="DSVN"]');
  await t.click('[data-go="DSVN"]');
  await t.waitForSelector('[data-dsvnct="DSN-1"]');
  await t.waitForTimeout(500);
}
async function moCt(t) { await mo(t); await t.click('[data-dsvnct="DSN-2"]'); await t.waitForSelector('#dsvnXacNhan'); await t.waitForTimeout(500); }
var DL = { 'vagabond.nhan_su.khoi_dong': KD, 'vagabond.doi_soat_vendor.hop_thu': HT, 'vagabond.doi_soat_vendor.ds': DS,
  'vagabond.doi_soat_vendor.chi_tiet': ct(B), 'vagabond.doi_soat_vendor.suc_khoe': { message: [] } };
module.exports = [{ ten: 'v1378-doi-soat-ds', cho: '.gwrap', mo: mo, du_lieu: DL }, { ten: 'v1378-doi-soat-ct', cho: '.gwrap', mo: moCt, du_lieu: DL }];
