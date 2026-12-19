'use strict';
/* v916: Ký hiệu viết tắt của Bếp trong Đề xuất công thức (anh Việt 19/12/2026).
 * Chụp bằng ĐÚNG app_bep.js, giao diện mới, máy chủ giả. Mã, tên là dữ liệu bịa.
 *   node cong_cu/ui_b/chup.cjs --kich-ban cong_cu/ui_b/kich_ban_916_ky_hieu.cjs --che-do bat --khung 390x844 --ra /tmp/anh916
 */
var DS = { message: { ds: [
  { name: 'DXCT-26-12-0090', ten_banh: 'Kem Gạo Rang Mẫu', loai: 'Mới', ten_nguoi_de_xuat: 'Bếp Mẫu', modified: '2026-12-19 09:31', trang_thai: 'Nháp' }],
  dem: { tat_ca: 1, 'Nháp': 1 }, con_nua: 0 } };
function kh(viet, nguon, them) {
  return Object.assign({ name: 'KH-' + viet, khoa: viet.toLowerCase(), viet: viet, nguon: nguon, ma: '', ten_ma: '', ten_day: '', so_phieu: 0, tat: 0 }, them || {});
}
var KH = [
  kh('Bông icing', 'Bếp thêm', { ma: 'NVLT90107', ten_ma: 'Đường icing Mẫu' }),
  kh('Mas', 'Máy nhớ', { ma: 'NVLT90104', ten_ma: 'Mascarpone Mẫu 500g', so_phieu: 3 }),
  kh('Nors', 'Bếp thêm', { ten_day: 'mascarpone' }),
  kh('Gạo R', 'Máy nhớ', { ma: 'NVLT90106', ten_ma: 'Gạo rang Mẫu', so_phieu: 1 }),
  kh('Dark C', 'Có sẵn', { name: '', ten_day: 'dark chocolate, chocolate den' }),
  kh('Gel', 'Có sẵn', { name: '', ten_day: 'gel mass, gelatin mass, gelatine mass' }),
  kh('Whip', 'Có sẵn', { name: '', ten_day: 'whipping cream, kem whipping' }),
  kh('White C', 'Có sẵn', { name: '', ten_day: 'white chocolate, chocolate trang' })];
var DEM = { tat_ca: 8, tat: 1, 'Bếp thêm': 2, 'Máy nhớ': 2, 'Có sẵn': 4 };
function du(ds) {
  return { 'vagabond.de_xuat_cong_thuc.danh_sach': DS, 'vagabond.ky_hieu_bep.danh_sach': { message: { ds: ds, dem: DEM, sua: 1 } } };
}
async function moDs(t) {
  await t.click('.gt[data-nhom="SX"]'); await t.waitForSelector('[data-go="DXCT"]'); await t.click('[data-go="DXCT"]');
  await t.waitForSelector('#dxKyHieu'); await t.waitForTimeout(400);
}
async function moKh(t) { await moDs(t); await t.click('#dxKyHieu'); await t.waitForTimeout(900); }
function m(ten, d, fn) { return { ten: ten, cho: '.gwrap', du_lieu: d, mo: async function (t) { await t.waitForTimeout(600); await fn(t); await t.waitForTimeout(400); } }; }
module.exports = [
  m('916-1-nut-ky-hieu', du(KH), moDs),
  m('916-2-danh-sach', du(KH), moKh),
  m('916-3-rong', du([]), moKh),
  m('916-4-bam-dong', du(KH), async function (t) { await moKh(t); await t.click('[data-dxkh="1"]'); await t.waitForTimeout(500); }),
  m('916-5-them', du(KH), async function (t) { await moKh(t); await t.click('#vgbFab'); await t.waitForTimeout(400);
    await t.fill('#hqIn', 'Nors'); await t.click('[data-hqok]'); await t.waitForTimeout(500); }),
];
