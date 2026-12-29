/* v1184: món máy tính cho bếp nằm sẵn ở màn Lập phiếu điều chuyển. Dữ liệu bịa.
 *   node cong_cu/ui_b/chup.cjs --kich-ban cong_cu/ui_b/kich_ban_1184_mon_may_tinh.cjs --che-do bat --khung 390x1300 --ra <thư mục> */
'use strict';
var KHO = [['Kho tổng 307 - TV', 'Kho tổng 307'], ['Pastry - Nguyên liệu - TV', 'Pastry - Nguyên liệu']].map(function (k) { return { name: k[0], warehouse_name: k[1] }; });
function m(ma, ten, dvt, sl, dien, ton) { return { ma: ma, ten: ten, dvt: dvt, sl: sl, sl_dien: dien, ton: ton, nghi: 0, cho_khac: 0, anh: '' }; }
function dl(dong, het) {
  return { 'vagabond.xuat_kho.khoi_dong': { message: { kho: KHO } },
    'vagabond.xuat_kho.yeu_cau_cho_chuyen': { message: [{ name: 'YCDC-MAU-7', set_warehouse: KHO[1].name, schedule_date: '2026-11-20', so_mon: 2, mot_phan: 0, may: 0, nguoi: 'Bếp Mẫu' }] },
    'vagabond.chuyen_nhanh.goi_y': { message: { yc_hom_nay: 0, yc_mai: 0, hay_chuyen: 6 } },
    'vagabond.chuyen_nhanh.mon_may_tinh': { message: { dong: dong, het: het } }, 'frappe.client.get_list': { message: [] } };
}
var DONG = [m('NVLT90001', 'Bột mì làm bánh mì ngọt, bao mẫu', 'Gram', 6900, 25000, 150000), m('NVLT90002', 'Kem sữa béo whipping 35% béo', 'Gram', 3120, 4000, 38000), m('NVLT90003', 'Rượu rum mẫu', 'Gram', 260, 700, 2100)];
async function mo(t) {
  await t.evaluate(function () { localStorage.setItem('vgbKhoXuat', 'Kho tổng 307 - TV'); localStorage.setItem('vgbKhoNhanCk', 'Pastry - Nguyên liệu - TV'); });
  await t.click('.gt[data-nhom="XK"]'); await t.waitForSelector('[data-go="XKD"]'); await t.click('[data-go="XKD"]');
  await t.waitForSelector('.fab', { timeout: 10000 }); await t.click('.fab');
  await t.waitForSelector('#ckmay', { timeout: 10000 }); await t.waitForTimeout(400);
}
module.exports = [
  { ten: 'v1184-dien-san', cho: '.gwrap', mo: mo, du_lieu: dl(DONG, ['Vani mẫu', 'Hạnh nhân lát mẫu']) },
  { ten: 'v1184-da-bo', cho: '.gwrap', mo: async function (t) { await mo(t); await t.click('#ckmaybo'); await t.waitForTimeout(300); }, du_lieu: dl(DONG, []) }
];
