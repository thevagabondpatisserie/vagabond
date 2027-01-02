/* v1416 Xuất huỷ: thẻ Từ giấy, phiếu máy soạn sẵn, khối Chi phí huỷ. Chụp ĐÚNG app_bep.js, máy chủ giả, dữ liệu bịa.
 *   node cong_cu/ui_b/chup.cjs --kich-ban cong_cu/ui_b/kich_ban_1411_huy.cjs --che-do bat --khung 390x844 */
'use strict';
var K = 'Pastry - Nguyên liệu - TV', LY = 'Nhiễm tạp chất, lỗi máy';
var KHO = [{ name: K, warehouse_name: 'Pastry - Nguyên liệu' }, { name: 'Kho Lab - TV', warehouse_name: 'Kho Lab' }, { name: 'Kho D1 - TV', warehouse_name: 'Kho D1' }];
function giay(ten, mon, kho, ly, xem, lap) { return { ten: ten, luc: '2026-11-20 08:10:00', ngay: '2026-11-20', bep: 'Pastry', kho: kho, ly_do: ly, nguoi: '', mon: mon, can_xem: xem, lap: lap, phieu_cu: '' }; }
var dl = {
  'vagabond.xuat_kho.khoi_dong': { message: { kho: KHO, ly_do: ['Hỏng, vỡ trong quá trình làm', LY, 'Hết hạn sử dụng', 'Khác'], duoc_duyet: 0 } },
  'vagabond.xuat_kho.ds_phieu': { message: [] },
  'vagabond.giay_huy.cho': { message: { ds: [giay('GH1', ['Bông lan mẫu A', 'Bông lan mẫu B', 'Cookie mẫu'], K, LY, 1, 0), giay('GH2', ['Kem mẫu C'], 'Kho Lab - TV', 'Hết hạn sử dụng', 0, 0), giay('GH3', ['Bông lan mẫu A'], K, '', 0, 1)],
    hong: [{ ten: 'GH9', luc: '2026-11-20 07:00:00', loi: 'Máy chưa đọc được giấy này.', so_anh: 1 }] } },
  'vagabond.giay_huy.mo': { message: { ten: 'GH1', ngay: '2026-11-20', bep: 'Pastry', kho: K, ly_do: LY, nguoi: '', so_anh: 1, dong: [
    { ma: 'BTPB90001', ten: 'Bông lan mẫu A', dvt: 'Gram', sl: 2500, ton: 0, giay: 'Bông lan mẫu A 2500 g', nhac: [], anh: '' },
    { ma: 'BTPB90002', ten: 'Bông lan mẫu B', dvt: 'Gram', sl: 3100, ton: 0, giay: 'mẫu B 3100 g', nhac: ['Máy đọc chưa chắc dòng này'], anh: '' },
    { ma: '', ten: '', dvt: '', sl: null, ton: 0, giay: 'cookie 1200 g', nhac: ['Chưa rõ món nào: chọn lại'], anh: '' }] } },
  'vagabond.tai_chinh.ti_le_thang': { message: { thang: '2026-11', dang_chay: 1, doanh_thu_thuan: 900e6, gia_von: 300e6, nhan_vien: 0, food_cost: 33.3, prime_cost: null,
    hao_hut: { ti_le_huy: 1.7, huy: 15300000, ti_le_kiem_ke: 2, thieu: 4e6, da_dung: 200e6, dong: [] },
    chi_phi_huy: { tong: 15300000, so_phieu: 21, theo_bep: [{ ten: 'Bếp Pastry', tien: 9100000 }, { ten: 'Lab', tien: 4200000 }, { ten: 'Kho D1', tien: 2000000 }],
      theo_mon: [{ ma: 'B1', ten: 'Bông lan mẫu A', sl: 12500, dvt: 'Gram', tien: 6100000, anh: '' }, { ma: 'B2', ten: 'Kem mẫu C', sl: 8200, dvt: 'Gram', tien: 5200000, anh: '' }, { ma: 'B3', ten: 'Bánh mẫu D size 16', sl: 9, dvt: 'Cái', tien: 4000000, anh: '' }],
      theo_ly_do: [{ ten: LY, tien: 8000000 }, { ten: 'Hết hạn sử dụng', tien: 7300000 }], da_dem: 420000, kho_thieu: 130000, chua_mon: [{ ten: 'Bông lan mẫu A', tien: 550000 }] } } }
};
async function mo(t) { await t.click('.gt[data-nhom="XK"]'); await t.waitForSelector('[data-go="XKH"]'); await t.click('[data-go="XKH"]'); await t.waitForSelector('[data-giay]', { timeout: 10000 }); await t.waitForTimeout(400); }
async function form(t) { await mo(t); await t.click('[data-giay]'); await t.waitForSelector('#vxLuu', { timeout: 10000 }); await t.waitForTimeout(400); }
module.exports = [
  { ten: 'huy1411-tu-giay', cho: '.gwrap', du_lieu: dl, mo: mo },
  { ten: 'huy1411-phieu', cho: '.gwrap', du_lieu: dl, mo: form },
  { ten: 'huy1411-phieu-duoi', cho: '.gwrap', du_lieu: dl, mo: async function (t) { await form(t); await t.evaluate(function () { document.querySelector('[data-chon]').scrollIntoView({ block: 'end' }); }); await t.waitForTimeout(300); } },
  { ten: 'huy1411-chi-phi', cho: '.gwrap', du_lieu: dl, mo: async function (t) {
      await t.click('.gt[data-nhom="TC"]'); await t.waitForSelector('[data-go="TCTL"]'); await t.click('[data-go="TCTL"]');
      await t.waitForSelector('[data-tchuy]', { timeout: 10000 }); await t.evaluate(function () { document.querySelector('[data-tchuy]').scrollIntoView({ block: 'start' }); }); await t.waitForTimeout(400); } }
];
