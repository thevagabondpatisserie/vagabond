/* v1361: không mở mã theo set. Chụp bằng ĐÚNG app_bep.js với máy chủ giả, dữ liệu bịa.
 *   node cong_cu/ui_b/chup.cjs --kich-ban cong_cu/ui_b/kich_ban_1361_ma_theo_set.cjs --che-do bat --khung 390x844 --ra /tmp/anh1361
 */
'use strict';
var DX = require('./kich_ban_1293_mon_nhieu_size.cjs')[0].du_lieu;
var GY = DX['vagabond.de_xuat_mon.goi_y'].message, TEN = 'Bánh mì Mẫu', MA = 'BANU90001';
function dx(le) {
  var cau = 'Tên đang ghi bán theo set ("set 10 cái"). Mã hàng chỉ mở cho một cái. ' + (le ? 'Mã một cái đang có: ' + MA + ' (' + TEN + '). Muốn bán cả set thì mở Khuyến mãi - combo, chọn mã đó, số lượng 10.'
    : 'Tạo mã một cái "' + TEN + '" trước, rồi mở Khuyến mãi - combo, chọn mã đó, số lượng 10.');
  return Object.assign({}, DX, { 'vagabond.de_xuat_mon.goi_y': { message: Object.assign({}, GY, { mon: [], nhom_goi_y: [], dau_ten: '', size: [], gia_size: {}, theo_set: { chu: 'set 10 cái', so: 10, ten_le: TEN, le: le ? [{ ma: MA, ten: TEN }] : [], cau: cau, o_ten: 1 } }) } });
}
async function moDx(t) {
  await t.click('.gt[data-nhom="SX"]'); await t.click('[data-go="DXMON"]'); await t.waitForSelector('[data-dxmmo]'); await t.click('#dxmMoi');
  await t.waitForSelector('#dxmTen'); await t.fill('#dxmTen', TEN + ', set 10 cái'); await t.waitForSelector('#dxmTenNhac [role=alert]'); await t.waitForTimeout(400);
}
var CB = { name: 'CBMAU1', ma_combo: 'CBMAU1', ten: 'Combo 10 ' + TEN, bat: 1, kieu: 'Gia tron goi', gia_combo: 45000, gia_goc: 50000, tiet_kiem: 5000, nhom: [], ma_hang: '', dong: [{ item_code: MA, ten_mon: TEN, so_luong: 10, gia_goc: 5000, nhom: '' }] };
var KM = Object.assign({}, DX, { 'vagabond.khuyen_mai.ds_ctkm': { message: { km: [] } }, 'vagabond.khuyen_mai.ds_combo': { message: { combo: [CB] } },
  'vagabond.khuyen_mai.danh_muc': { message: {} }, 'frappe.client.get_list': { message: [{ name: 'KMCB90002', item_name: 'Combo Mẫu' }] } });
async function moCb(t) {
  await t.click('.gt[data-nhom="BH"]'); await t.click('[data-go="KM"]');
  await t.waitForSelector('[data-kmthe="cb"]'); await t.click('[data-kmthe="cb"]'); await t.waitForTimeout(500); await t.click('[data-kmcb]'); await t.waitForSelector('#cbMaHang');
}
module.exports = [
  { ten: 'v1361-1-da-co-ma-mot-cai', cho: '.gwrap', du_lieu: dx(1), mo: moDx },
  { ten: 'v1361-2-chua-co-ma-mot-cai', cho: '.gwrap', du_lieu: dx(0), mo: moDx },
  { ten: 'v1361-3-chon-cap-ma', cho: '.gwrap', du_lieu: KM, mo: async function (t) { await moCb(t); await t.click('#cbMaHang'); await t.waitForSelector('.shi'); await t.waitForTimeout(300); } },
  { ten: 'v1361-4-cap-ma-khi-luu', cho: '.gwrap', du_lieu: KM, mo: async function (t) { await moCb(t); await t.click('#cbMaHang'); await t.click('text=Cấp mã mới khi lưu'); await t.waitForTimeout(300); } }
];
