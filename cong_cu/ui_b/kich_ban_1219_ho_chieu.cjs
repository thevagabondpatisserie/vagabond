/* v1219 Hộ chiếu bánh: mục HỘ CHIẾU BÁNH ở phiếu khuyến mãi. ĐÚNG app_bep.js, máy chủ giả, tên và mã bịa.
 *   node cong_cu/ui_b/chup.cjs --kich-ban cong_cu/ui_b/kich_ban_1219_ho_chieu.cjs --che-do bat --khung 390x844 --ra /tmp/anh1219
 */
'use strict';
var KM = { name: 'KM-MAU', ten: 'Hộ chiếu bánh, mốc 3', cach_thuc: 'Tang mon', pham_vi: 'Ca hoa don', doi_tuong: 'Moi khach', cach_ma: 'Ma dung mot lan', cong_don: 1, uu_tien: 10, bat: 1,
  hc_che_do: 'Mo phong', hc_moc: 3, hc_nhom: 'Bánh lát\nBánh nướng', hc_tu_ngay: '2026-12-01', qr_ngan_sach: 2000000, qr_doi_chung: 10, vi_han_ngay: 30,
  dong_mon: [{ vai_tro: 'Uu dai', item_code: 'TPM-90009', ten: 'Madeleine mẫu', so_luong: 1 }], dong_bac: [] };
var SO = { message: { cap: 0, nhan: 0, doi: 0, ngoai_le: 0, mo_phong: 48, von_mo_phong: 720000, giu_ngan_sach: 0, von_doi: 0, cac_le: [], so_sanh: null } };
function kiem(t) {
  return t.evaluate(function () {
    var loi = [];
    if (document.documentElement.scrollWidth > innerWidth) loi.push('tràn ngang');
    document.querySelectorAll('[data-kmhc],[data-kmhcn],#kmHcMoc,#kmHcTu,#kmQrNs,#kmQrHan,#kmQrDc').forEach(function (o) { var r = o.getBoundingClientRect(); if (r.height < 43.5) loi.push((o.id || o.textContent) + ' cao ' + r.height); });
    return loi;
  });
}
function mo(o, khoi) {
  return async function (t) {
    await t.click('.gt[data-nhom="BH"]'); await t.waitForSelector('[data-go="KM"]'); await t.click('[data-go="KM"]'); await t.waitForSelector('[data-kmx]');
    await t.click('[data-kmx="KM-MAU"]'); await t.waitForSelector(o); await t.waitForTimeout(500);
    await t.$eval(o, function (x, b) { x.scrollIntoView({ block: b }); }, khoi); await t.waitForTimeout(200);
  };
}
var P = { 'vagabond.khuyen_mai.ds_ctkm': { message: { km: [KM] } }, 'vagabond.khuyen_mai.ds_combo': { message: { combo: [] } }, 'vagabond.khuyen_mai.xem_ctkm': { message: { km: KM } }, 'vagabond.qua_qr.so_lieu': SO,
  'vagabond.khuyen_mai.danh_muc': { message: { hang: [], nhom_khach: [], nhom_mon: ['Bánh lát'], nhom_ban: ['Bánh lát', 'Bánh nướng', 'Bánh ổ', 'Bánh theo mùa', 'Đồ uống'], quay: [] } } };
module.exports = [
  { ten: '1219-1-phieu', cho: '.gwrap', du_lieu: P, mo: mo('[data-kmhc]', 'start'), kiem: kiem },
  { ten: '1219-2-so-lieu', cho: '.gwrap', du_lieu: P, mo: mo('#kmQrSo', 'center'), kiem: kiem }
];
