/* v967: khung Bot Zalo trên màn Cài đặt, Trợ lý. Dữ liệu bịa.
 *   node cong_cu/ui_b/chup.cjs --ra /tmp/anh967 --khung 390x844 --kich-ban cong_cu/ui_b/kich_ban_967_bot_zalo.cjs --che-do bat
 */
'use strict';
var KD = { message: { kho: ['Kho Tổng - TV'], nhom: [], vai: ['System Manager', 'Giám đốc'], toi: { full_name: 'Nguyễn Thử Nghiệm', bo_phan: 'Quản lý' }, quyen_nen: null, ho_so_nv: null, cham_cong: {} } };
function cd(them) {
  return { message: Object.assign({ bat: 1, co_khoa: 1, mo_hinh: '', mo_hinh_mac_dinh: 'claude-sonnet-5-5', mo_hinh_ten: '', mo_hinh_mac_dinh_ten: 'Claude Sonnet 5.5', mo_hinh_canh_bao: null,
    luot_ngay: 30, luot_thang: 1500, da_hoi_hom_nay: 4, da_hoi_thang_nay: 62, bao_loi_thang_nay: 3, vai_duoc_hoi: ['Giám đốc'], zalo_da_noi: 18 }, them) };
}
async function mo(t) {
  await t.click('.gt[data-nhom="KHAC"]');
  await t.click('[data-go="CDTL"]');
  await t.waitForSelector('#tlcZalo');
  await t.waitForTimeout(300);
}
function man(ten, them) { return { ten: ten, cho: '.gwrap', du_lieu: { 'vagabond.nhan_su.khoi_dong': KD, 'vagabond.tro_ly.cai_dat': cd(them) }, mo: mo }; }
module.exports = [
  man('bot-tat', { zalo_bat: 0, zalo_nguoi: '', zalo_nguoi_noi: 0 }),
  man('bot-bat', { zalo_bat: 1, zalo_nguoi: 'Nguyễn Thử Nghiệm', zalo_nguoi_noi: 1 }),
  man('bot-thieu-noi', { zalo_bat: 1, zalo_nguoi: 'Nguyễn Thử Nghiệm', zalo_nguoi_noi: 0 })
];
