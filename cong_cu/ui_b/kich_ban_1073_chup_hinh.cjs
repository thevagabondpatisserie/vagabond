'use strict';
/* v1073: ô Làm bánh để Chụp hình trên Phiếu yêu cầu sản xuất. ĐÚNG app_bep.js, máy chủ giả, tên và mã bịa.
 *   node cong_cu/ui_b/chup.cjs --kich-ban cong_cu/ui_b/kich_ban_1073_chup_hinh.cjs --che-do bat --khung 390x844 --ra /tmp/anh1073
 */
var MR = { name: 'YCSX-2026-90001', docstatus: 1, status: 'Pending', material_request_type: 'Manufacture', vgb_muc_dich: 'marketing', custom_bep_nhan: 'Bếp Pastry',
  transaction_date: '2026-12-26', schedule_date: '2026-12-28', set_warehouse: 'Pastry - Thành phẩm - TV', bo_phan_yeu_cau: 'Marketing', nguoi_yeu_cau: 'Người Mẫu', nguoi_lap_ten: 'Người Mẫu', trang_thai_bep: 'Đã xong',
  items: [{ name: 'd1', item_code: 'BAWC-MAU', item_name: 'Bánh Mẫu Anh Đào, size 16cm', qty: 1, uom: 'Cái', stock_qty: 1, gio_can_lay: '09:00:00', schedule_date: '2026-12-28' }] };
var DS = [MR, Object.assign({}, MR, { name: 'YCSX-2026-90002', vgb_muc_dich: '', trang_thai_bep: '', set_warehouse: 'Quầy Mẫu - TV', bo_phan_yeu_cau: 'Cửa hàng' })];
var LINES = [Object.assign({ parent: DS[0].name, warehouse: DS[0].set_warehouse }, MR.items[0]), Object.assign({}, MR.items[0], { name: 'd2', parent: DS[1].name, warehouse: DS[1].set_warehouse, qty: 4 })];
var BANG = { Warehouse: [{ name: 'Pastry - Thành phẩm - TV' }, { name: 'Baker - Thành phẩm - TV' }, { name: 'Quầy Mẫu - TV' }], Department: [{ name: 'Marketing - TV' }, { name: 'Cửa hàng - TV' }], 'Material Request': DS, 'Material Request Item': LINES };
var DL = { 'frappe.client.get_list': function (t) { return { message: BANG[t && t.doctype] || [] }; }, 'frappe.client.get': { message: MR },
  'vagabond.banh_chup_hinh.tinh_trang': { message: { phieu: [{ name: 'PXD-2026-90001', tt: 'Chờ ghi sổ' }], con: 0, soan_duoc: 0 } } };
function m(ten, fn, them) {
  return { ten: ten, cho: '.gwrap', du_lieu: Object.assign({}, DL, them || {}), mo: async function (t) {
    await t.waitForTimeout(600); await t.click('.gt[data-nhom="SX"]'); await fn(t); await t.waitForTimeout(1200); } };
}
async function ds(t) { await t.waitForSelector('[data-go="Manufacture"]'); await t.click('[data-go="Manufacture"]'); await t.waitForSelector('[data-n]'); }
async function moi(t) { await ds(t); await t.click('#vgbFab'); await t.waitForSelector('[data-md]'); }
async function ct(t) { await ds(t); await t.click('[data-n="YCSX-2026-90001"]'); await t.waitForSelector('#mrChup .card'); }
module.exports = [
  m('1073-1-lap-ban', moi),
  m('1073-2-lap-chup-hinh', async function (t) {
    await moi(t); await t.click('[data-md="marketing"]'); await t.click('[data-a="bep"]'); await t.waitForSelector('.shi'); await t.click('.shi >> nth=0'); }),
  m('1073-3-danh-sach', ds),
  m('1073-4-chi-tiet', ct),
  m('1073-5-soan-tay', ct, { 'vagabond.banh_chup_hinh.tinh_trang': { message: { phieu: [], con: 1, soan_duoc: 1 } } }),
  m('1073-6-bang-bep', async function (t) { await t.waitForSelector('[data-go="KIT"]'); await t.click('[data-go="KIT"]'); await t.waitForSelector('.kc'); })
];
