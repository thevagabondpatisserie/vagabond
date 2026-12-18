/* v900 màn Quản lý người dùng: nhân viên chưa có gói hiện, dòng nói việc cần làm. Dữ liệu bịa.
 *   node cong_cu/ui_b/chup.cjs --kich-ban cong_cu/ui_b/kich_ban_900_quan_ly_nguoi_dung.cjs --che-do bat --khung 390x844 --ra /tmp/anh900 */
'use strict';
var GOI = [['quay', 'Quầy', '🏪'], ['sales', 'Sales', '🎂'], ['shipper', 'Shipper', '🛵'], ['bep', 'Bếp', '🧑‍🍳']].map(function (g) {
  return { k: g[0], ten: g[1], icon: g[2], mo_ta: '' }; });
function dong(email, ten, goi, ten_goi, icon, vai, lan) {
  return { email: email, ten: ten, sdt: '', bat: 1, goi: goi, cac_goi: goi ? [goi] : [], goi_ten: ten_goi, goi_icon: icon,
    vai: vai, so_vai: vai.length, vai_thua: [], loai: goi === 'shipper' || !goi ? 'Website User' : 'System User',
    la_tk_web: goi === 'shipper' || !goi ? 1 : 0, ngoai_pham_vi: 0, lan_cuoi: lan, tao_luc: '2026-12-17 09:00:00' };
}
var DS = { message: { rows: [
  dong('nv-moi-giao@example.com', 'Nguyễn Văn Mới', '', 'Chưa xếp gói', '❔', [], null),
  dong('shipper-a@example.com', 'Trần Thị Giao', 'shipper', 'Shipper', '🛵', ['Shipper'], '2026-12-18 08:10:00'),
  dong('sales-a@example.com', 'Lê Thu Bán', 'sales', 'Sales', '🎂', ['Sales User', 'Sales Manager'], '2026-12-18 08:20:00')
], dem: { dang_lam: 3, da_tat: 0, chua_dang_nhap: 1, chua_gan: 1, tuy_chinh: 0 }, tat_ca: 3,
  dem_goi: { '': 1, shipper: 1, sales: 1 }, goi: GOI, la_quan_tri: 1 } };
module.exports = [
  { ten: 'v900-quan-ly-nguoi-dung', cho: '.gwrap', du_lieu: { 'vagabond.nguoi_dung.danh_sach': DS },
    mo: async function (t) { await t.goto('http://vgb.thu/nguoi-dung'); await t.waitForSelector('[data-qnd]'); await t.waitForTimeout(600); } }
];
