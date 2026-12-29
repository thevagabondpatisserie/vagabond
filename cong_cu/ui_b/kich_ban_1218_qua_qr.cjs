/* v1218 Le Petit Cadeau: thu ngân gắn khách thì món quà trong ví tự vào giỏ; mục QUÀ TRÊN MÃ QR ở phiếu khuyến mãi.
 * ĐÚNG app_bep.js, máy chủ giả, tên và mã bịa.
 * Giỏ hàng nằm trong closure: chạy với --app là bản app_bep.js có thêm, ngay trước hàm posQuaVi, dòng
 * window.posThu = { don: function (o) { Object.assign(posDon, o); return go(scrPosQuay, true); }, xem: function () { return posDon; }, inBill: posInBill };
 *   node cong_cu/ui_b/chup.cjs --app <bản> --kich-ban cong_cu/ui_b/kich_ban_1218_qua_qr.cjs --che-do bat --khung 390x844 --ra /tmp/anh1218
 */
'use strict';
var K1114 = require('./kich_ban_1114_tam_tinh_diem.cjs')[0].du_lieu;
var MON = [{ name: 'TPM-90001', item_name: 'Bánh mẫu dâu', rate: 180000 }, { name: 'TPM-90009', item_name: 'Madeleine mẫu', rate: 45000 }];
var QUA = { message: { ma: 'QUAMAU01', ten: '1 Madeleine mẫu', mon: [{ item_code: 'TPM-90009', ten: 'Madeleine mẫu', qty: 1, rate: 45000 }] } };
var XEM = { message: { tong: 225000, tong_giam: 45000, tien_ctkm: 45000, tien_diem: 0, phai_thu: 180000, them_mon: [], bi_loai: [],
  ap: [{ ma: 'KM-MAU', ten: 'Le Petit Cadeau', loai: 'ctkm', giam: 45000, tien: 45000, voucher: 'QUAMAU01' }] } };
var KM = { name: 'KM-MAU', ten: 'Le Petit Cadeau', cach_thuc: 'Tang mon', pham_vi: 'Ca hoa don', doi_tuong: 'Moi khach', cach_ma: 'Ma dung mot lan', cong_don: 1, uu_tien: 10, bat: 1,
  qr_che_do: 'Mo phong', qr_don_tu: 500000, qr_ngan_sach: 2000000, qr_quet_ngay: 30, qr_doi_chung: 10, vi_han_ngay: 30,
  dong_mon: [{ vai_tro: 'Tang', ap_cho: 'Mon', item_code: 'TPM-90009', ten: 'Madeleine mẫu', so_luong: 1 }], dong_bac: [] };
var SO = { message: { cap: 120, nhan: 64, doi: 31, ngoai_le: 1, mo_phong: 0, von_mo_phong: 0, giu_ngan_sach: 840000, von_doi: 465000, ty_le_can_thiep: 0.8,
  cac_le: [{ don: 'VGB-MAU-1', hoa_don: 'HD-MAU-9', ly_do: 'Quà đã dùng nhưng đơn gốc bị huỷ' }], so_sanh: { du: 1, n_qua: 80, n_doi_chung: 40, tl_qua: 32.5, tl_doi_chung: 22.5, lai_them: 610000 } } };
function kiem(t) {
  return t.evaluate(function () {
    var loi = [];
    if (document.documentElement.scrollWidth > innerWidth) loi.push('tràn ngang');
    document.querySelectorAll('[data-kmqr],#kmQrTu,#kmQrNs,#kmQrQuet,#kmQrDc,#kmQrHan').forEach(function (o) { var r = o.getBoundingClientRect(); if (r.height < 43.5) loi.push((o.id || o.textContent) + ' cao ' + r.height); });
    return loi;
  });
}
async function quay(t) {
  await t.click('.gt[data-nhom="BH"]'); await t.waitForSelector('[data-go="POS"]'); await t.click('[data-go="POS"]'); await t.waitForTimeout(500);
  if (!(await t.$('#posSdt'))) await t.click('text=Trần Cao Vân');
  await t.waitForSelector('#posSdt');
  await t.evaluate(function () {
    return window.posThu.don({ mon: [{ item_code: 'TPM-90001', ten: 'Bánh mẫu dâu', qty: 1, rate: 180000, anh: '', nhom: '', tc: [], gc: '' }], khach_ma: 'KL-MAU-1', ten: 'Khách Mẫu Một' });
  });
  await t.waitForTimeout(900);
}
async function phieu(t, che) {
  await t.click('.gt[data-nhom="BH"]'); await t.waitForSelector('[data-go="KM"]'); await t.click('[data-go="KM"]'); await t.waitForSelector('[data-kmx]');
  await t.click('[data-kmx="KM-MAU"]'); await t.waitForSelector('[data-kmqr]');
  if (che) await t.click('[data-kmqr="' + che + '"]');
  await t.waitForTimeout(500);
  await t.$eval('[data-kmqr]', function (o) { o.scrollIntoView({ block: 'start' }); });
  await t.waitForTimeout(200);
}
var Q = Object.assign({}, K1114, { 'vagabond.qua_qr.qua_cho_quay': QUA, 'vagabond.khuyen_mai.xem_truoc': XEM, 'vagabond.ban_hang.pos_mon': { message: MON } });
var P = { 'vagabond.khuyen_mai.ds_ctkm': { message: { km: [KM] } }, 'vagabond.khuyen_mai.ds_combo': { message: { combo: [] } }, 'vagabond.khuyen_mai.xem_ctkm': { message: { km: KM } }, 'vagabond.qua_qr.so_lieu': SO };
module.exports = [
  { ten: '1218-1-quay', cho: '.gwrap', du_lieu: Q, mo: async function (t) { await quay(t); await t.evaluate(function () { var o = [].filter.call(document.querySelectorAll('*'), function (e) { return !e.children.length && /Madeleine mẫu/.test(e.textContent); })[0]; if (o) o.scrollIntoView({ block: 'center' }); }); }, kiem: kiem },
  { ten: '1218-2-quay-km', cho: '.gwrap', du_lieu: Q, mo: async function (t) { await quay(t); await t.$eval('#posKmChon', function (o) { o.scrollIntoView({ block: 'center' }); }); }, kiem: kiem },
  { ten: '1218-3-phieu', cho: '.gwrap', du_lieu: P, mo: function (t) { return phieu(t, 'Tu chay'); }, kiem: kiem },
  { ten: '1218-4-so-lieu', cho: '.gwrap', du_lieu: P, mo: async function (t) { await phieu(t, 'Tu chay'); await t.$eval('#kmQrSo', function (o) { o.scrollIntoView({ block: 'center' }); }); }, kiem: kiem },
  { ten: '1218-5-bill-in', cho: '.gwrap', du_lieu: Object.assign({}, Q, { 'vagabond.ban_hang.pos_link_xhd': { message: { url: 'https://vi-du.test/xhd/MAU', qua: { link: 'https://vi-du.test/thanh-vien?mo-qua=MAU', qua: '1 Madeleine mẫu', han: '20/12/2026' } } } }), mo: async function (t) {
    await quay(t);
    await t.evaluate(async function () {
      var chu = '';
      window.open = function () { return { document: { open: function () { }, write: function (s) { chu += s; }, close: function () { } }, focus: function () { }, print: function () { }, close: function () { } }; };
      window.posThu.inBill({ name: 'HD-MAU-1', bill: 'TCV-001', ten: 'Khách Mẫu Một', pt: 'Tiền mặt', tong: 520000, thu: 520000, giam: 0, mon: [{ item_code: 'TPM-90001', ten: 'Bánh mẫu dâu', qty: 1, rate: 520000, tc: [], gc: '' }], kmAp: [] });
      for (var i = 0; i < 60 && !/HOÁ ĐƠN BÁN HÀNG/.test(chu); i++) await new Promise(function (r) { setTimeout(r, 100); });
      var f = document.createElement('iframe'); f.style.cssText = 'position:fixed;inset:0;width:100%;height:100%;z-index:99999;background:#fff;border:0'; document.body.appendChild(f);
      f.srcdoc = chu.replace(/<script[\s\S]*?<\/script>/g, '') || 'KHONG CO BILL'; await new Promise(function (r) { f.onload = r; }); f.contentWindow.scrollTo(0, 9999);
    });
  } }
];
