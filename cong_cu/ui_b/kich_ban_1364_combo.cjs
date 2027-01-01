/* v1364 combo trên thẻ Tạo đơn: ô Thêm món có combo, bảng chọn vị, thẻ sau khi thêm, combo thiếu bánh. Dữ liệu bịa.
 *   node cong_cu/ui_b/chup.cjs --kich-ban cong_cu/ui_b/kich_ban_1364_combo.cjs --che-do bat --khung 390x844 --ra /tmp/anh1364 */
'use strict';
var goc = require('./kich_ban_965_don_erp.cjs').filter(function (k) { return k.ten === 'tao-don-moi'; })[0];
var D = 'vagabond.hop_thu_don.';
var dl = JSON.parse(JSON.stringify(goc.du_lieu));
function vi(ma, ten) { return { item_code: ma, ten_mon: ten, so_luong: 4, gia_goc: 160000, anh: '' }; }
var CB = { combo: 1, name: 'CBMAU', ma_hang: '', ten: 'Combo Bánh Mẫu, 8 miếng 2 vị', anh: '', kieu: 'Gia tron goi', gia_combo: 1100000, tiet_kiem: 0, bat_buoc: [],
  nhom_ds: [{ ten: 'Vị bánh', toi_thieu: 2, toi_da: 2, mo_ta: '', mon: [vi('V1', 'Entremet Mẫu Dâu'), vi('V2', 'Entremet Mẫu Yuzu'), vi('V3', 'Entremet Mẫu Lá Dứa')] }] };
dl[D + 'tim_mon'].message.unshift(CB);
var CHON = [{ nhom: 'Vị bánh', item_code: 'V1' }, { nhom: 'Vị bánh', item_code: 'V3' }];
function tong(x) {
  return { message: { tong: x.loi ? { tien_mon: 1280000, phi_khach: 0, giam: 0, tong: 1280000 } : { tien_mon: 1280000, phi_khach: 0, giam: 180000, tong: 1100000 }, loi: [],
    thieu: x.loi ? ['Combo Bánh Mẫu, 8 miếng 2 vị: ' + x.loi + '. Sửa lại món hoặc bấm Bỏ combo.'] : ['Chưa có địa chỉ giao.'], o_thieu: [],
    combo: [Object.assign({ ma: 'CBMAU', ten: CB.ten, so_bo: 1, chon: CHON, giam: 0, loi: '' }, x)] } };
}
dl[D + 'xem_tong'] = tong({ giam: 180000 });
var dlThieu = Object.assign({}, dl, (function () { var o = {}; o[D + 'xem_tong'] = tong({ loi: 'đơn còn thiếu 1 Entremet Mẫu Lá Dứa' }); return o; })());
async function moTim(t) { await goc.mo(t); await t.click('[data-themmon]'); await t.waitForSelector('.shb >> text=' + CB.ten); await t.waitForTimeout(400); }
async function moBang(t) { await moTim(t); await t.click('.shb >> text=' + CB.ten); await t.waitForSelector('#cbcOk'); await t.click('.shb >> text=Entremet Mẫu Dâu'); await t.click('.shb >> text=Entremet Mẫu Lá Dứa'); await t.waitForTimeout(300); }
async function them(t) { await moBang(t); await t.click('#cbcOk'); await t.waitForSelector('[data-bocombo]'); await t.waitForTimeout(1500);
  await t.evaluate(function () { document.querySelector('[data-bocombo]').scrollIntoView({ block: 'center' }); }); await t.waitForTimeout(300); }
module.exports = [
  { ten: 'them-mon-co-combo', cho: '.gwrap', du_lieu: dl, mo: moTim },
  { ten: 'chon-vi', cho: '.gwrap', du_lieu: dl, mo: moBang },
  { ten: 'the-co-combo', cho: '.gwrap', du_lieu: dl, mo: them },
  { ten: 'combo-thieu-banh', cho: '.gwrap', du_lieu: dlThieu, mo: them }
];
