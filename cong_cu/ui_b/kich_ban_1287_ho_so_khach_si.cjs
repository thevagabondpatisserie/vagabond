/* v1287: hồ sơ khách sỉ đứng ngoài điểm, hạng của khách lẻ. Chụp bằng ĐÚNG app_bep.js với máy chủ giả, dữ liệu bịa.
 *   node cong_cu/ui_b/chup.cjs --kich-ban cong_cu/ui_b/kich_ban_1287_ho_so_khach_si.cjs --che-do bat --khung 390x844 --ra /tmp/anh1287ks */
'use strict';
var HANG = [{ name: 'BAC', ten_hang: 'Bạc', loai: 'Theo chi tieu', chi_tieu_tu: 5000000, giam_gia: 0, tich_diem: 3 }];
function hoSo(ma, ten, nhom, si) {
  return { khach: { name: ma, customer_name: ten, customer_group: nhom, vgb_hang: '', vgb_diem: 1200 }, lien_he: { sdt: '0900000012' }, la_gop: 0,
    ly_si: si ? 'Khách sỉ hưởng giá sỉ riêng nên không áp điểm, hạng, quà của khách lẻ.' : '', hang: {},
    the: { tien_ky: 6000000, so_thang: 12, hang_du_dieu_kien: 'Bạc', hang_tiep: '', con_thieu: 0, diem: 1200 },
    mua_next: { so_don: 2, tien: 6000000, trung_binh: 3000000, lan_dau: '2026-12-01', lan_cuoi: '2026-12-20' }, mua_fabi: {}, don_gan_day: [] };
}
function canh(ten, ma, tenKhach, nhom, si) {
  return { ten: ten, cho: '.gwrap', du_lieu: {
    'vagabond.khach_hang.ds_khach': { message: { khach: [{ ma: ma, name: ma, ten: tenKhach, customer_name: tenKhach, nhom: nhom, hang: '', tien: 6000000, so_don: 2 }], tong_so: 1, tong: {} } },
    'vagabond.khach_hang.ds_hang': { message: { hang: HANG } },
    'vagabond.khach_hang.ho_so': { message: hoSo(ma, tenKhach, nhom, si) },
    'vagabond.crm.ho_so_crm': { message: { nhom: 'Khách mới', dip: [], mon: [], lien_he: [], dong_y: {}, mua: {}, khac: { chua_ghi_so: 0, huy: 0, tra: 0 } } } },
  mo: async function (t) {
    await t.click('.gt[data-nhom="KHG"]'); await t.waitForSelector('[data-go="KH"]'); await t.click('[data-go="KH"]');
    await t.waitForSelector('[data-khx]'); await t.click('[data-khx]'); await t.waitForSelector('#khSoDiem', { state: 'attached' }); await t.waitForTimeout(500);
    var co = await t.evaluate(function () { return [!!document.querySelector('[data-khsh]'), document.body.innerText.indexOf('Hạng đủ điều kiện') >= 0]; });
    if (co[0] === si || co[1] === si) throw new Error('khối hạng sai: ' + co);
  } };
}
module.exports = [canh('ho-so-khach-si', 'KS000012', 'Café Mẫu Quận 3', 'Khách sỉ B2B', true), canh('ho-so-khach-le', 'KL000012', 'Khách Mẫu', 'Khách lẻ', false)];
