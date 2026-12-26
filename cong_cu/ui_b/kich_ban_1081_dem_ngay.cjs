'use strict';
/* v1081: phiếu Đếm hôm nay của bếp, bấm Chốt phiếu là vào sổ luôn. ĐÚNG app_bep.js, máy chủ giả, tên và mã bịa.
 *   node cong_cu/ui_b/chup.cjs --kich-ban cong_cu/ui_b/kich_ban_1081_dem_ngay.cjs --che-do bat --khung 390x844 --ra /tmp/anh1081
 */
var KHO = 'Pastry - Nguyên liệu - TV';
function phieu(tt) {
  var xong = tt === 'Đã ghi sổ';
  return { doctype: 'Phieu Kiem Ke', name: 'KK-26-90001', kho: KHO, ngay_kiem: '2026-12-26', pham_vi: 'Tất cả', trang_thai: tt, nguoi_kiem: 'Người Mẫu', tu_ghi_so: 1, dem_mu: xong ? 0 : 1,
    stock_reconciliation: xong ? 'PKK-26-90001' : '', items: [
      { name: 'a', item_code: 'NVLT-90001', item_name: 'Bơ lạt mẫu', item_group: 'Nguyên vật liệu', dvt: 'Gram', so_luong: 4, ton_he_thong: xong ? 4100 : null, da_dem: 1 },
      { name: 'b', item_code: 'NVLT-90002', item_name: 'Kem tươi mẫu', item_group: 'Nguyên vật liệu', dvt: 'Gram', so_luong: 2500, ton_he_thong: xong ? 2500 : null, da_dem: 1 }] };
}
function m(ten, them) {
  var tt = 'Đang kiểm';
  return { ten: ten, cho: '.gwrap', du_lieu: {
    'vagabond.kiem_ke.ds_dem_hom_nay': { message: { kho: [{ kho: KHO, ten: 'Bếp Pastry', phieu: 'KK-26-90001', trang_thai: 'Đang kiểm', so_mon: 2, da_dem: 2 },
      { kho: 'Kho tổng 307 - TV', ten: 'Kho tổng 307', phieu: '', trang_thai: '', so_mon: 10, da_dem: 0, so_den_han: 42 }] } },
    'vagabond.kiem_ke.mo_phieu_hom_nay': { message: { ok: 1, name: 'KK-26-90001' } },
    'vagabond.kiem_ke.mo_phieu': function () { return { message: phieu(tt) }; },
    'frappe.client.save': function () { return { message: phieu(tt) }; },
    'vagabond.kiem_ke.chot_dem_hang_ngay': function (t) {
      if (!t || !t.da_xac_nhan) return { message: { ok: 0, hoi: [{ ten: 'Bơ lạt mẫu', sl: 4, dvt: 'Gram' }] } };
      tt = 'Đã ghi sổ'; return { message: { ok: 1, da_ghi: 1, name: 'PKK-26-90001' } }; }
  }, mo: async function (t) {
    tt = 'Đang kiểm';
    await t.waitForTimeout(600);
    await t.click('.gt[data-nhom="KK"]'); await t.waitForSelector('[data-go="KK"]'); await t.click('[data-go="KK"]');
    await t.waitForSelector('[data-dh]'); await t.click('[data-dh]'); await t.waitForSelector('#kkdone'); await them(t); await t.waitForTimeout(700); } };
}
async function chot(t) { await t.click('#kkdone'); await t.waitForSelector('.sh [data-y]'); await t.waitForTimeout(300); }
async function hoi(t) { await chot(t); await t.click('.sh [data-y]'); await t.waitForFunction(function () { return /Xem lại đơn vị/.test(document.body.textContent); }); }
module.exports = [
  m('1081-0-hai-the', async function (t) { await t.evaluate(function () { history.back(); }); await t.waitForSelector('[data-dh]'); }),
  m('1081-1-chot', chot),
  m('1081-2-hoi-lai', hoi),
  m('1081-3-da-vao-so', async function (t) { await hoi(t); await t.click('.sh [data-y]'); await t.waitForFunction(function () { return /Phiếu này chỉ còn để tra cứu/.test(document.body.textContent); }); })
];
