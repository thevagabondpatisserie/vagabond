function NGAY(n) { const d = new Date(); d.setDate(d.getDate() - n); return d.toISOString().slice(0, 10); }
/* v900 Vagabond Atelier: ô App trên trang chủ, màn App (Của tôi, Của bộ phận, Gợi ý), trợ lý ở mọi màn
 * nhận câu tạo app, app bộ phận chia sẻ (người khác chỉ xem), chủ app bấm Chia sẻ. Chụp ĐÚNG app_bep.js
 * với máy chủ giả. Dữ liệu bịa.
 *   node cong_cu/ui_b/chup.cjs --kich-ban cong_cu/ui_b/kich_ban_900_atelier_app.cjs --che-do bat \
 *     --khung 390x844 --vai thu-mua --ra /tmp/anh900
 */
'use strict';
var CH = { phan_he: 'thu_mua', loai: 'so_gia', ten: 'So giá bơ lạt mẫu', mat_hang: 'MH-MAU-1', mat_hang_ten: 'Bơ lạt mẫu',
  so_luong: 48, don_vi: 'Kg', nguon: ['bao_gia_xac_nhan', 'bao_gia_tham_khao'], moc: 'gia_dang_mua', vat: 'truoc_vat', phi_giao: 1 };
var KQ = { tot_nhat: { ten_ncc: 'Nhà phân phối Mẫu A', tong: 18240000 }, moc: 19200000, moc_chu: 'Giá đang mua', phan_tram: 5, chenh: 960000,
  dong: [{ ten_ncc: 'Nhà phân phối Mẫu A', tong: 18240000, ty_le: 0.93, so_goi: 48, uom: 'Kg', phi_giao: 480000, nguon: 'Báo giá xác nhận', han: '2026-12-31' },
    { ten_ncc: 'Nhà nhập khẩu Mẫu B', tong: 19500000, ty_le: 1, so_goi: 5, uom: 'Thùng', phi_giao: 0, nguon: 'Báo giá xác nhận', han: '2026-12-28' }], loai: [] };
var DS = { tat: false, duoc_tao: true, bo_phan: 'Thu mua',
  cua_toi: [{ name: 'ATL-MAU-1', ten: 'So giá bơ lạt mẫu', loai: 'so_gia', anh: '', chia_se: true, canh_bao_chu: '', cua_toi: true, chu_ten: '', ngay: NGAY(2) },
    { name: 'ATL-MAU-2', ten: 'Theo dõi giá kem whipping mẫu', loai: 'theo_doi_gia', anh: '', chia_se: false, canh_bao_chu: 'Giá tăng 6% so với giá đang mua', cua_toi: true, chu_ten: '', ngay: NGAY(45) }],
  bo_phan_ds: [{ name: 'ATL-MAU-7', ten: 'So giá bột mì mẫu', loai: 'so_gia', anh: '', chia_se: true, canh_bao_chu: '', cua_toi: false, chu_ten: 'Người Mẫu B', ngay: NGAY(1) }],
  goi_y: [{ phan_he: 'thu_mua', loai: 'so_gia', ten: 'So giá bơ lạt', cau: 'So giá bơ lạt giữa các nhà cung cấp cho 48 kg, tính cả phí giao', mo_ta: 'Bên nào rẻ nhất khi mua đủ số cần, có phí giao và số gói tối thiểu.' },
    { phan_he: 'thu_mua', loai: 'theo_doi_gia', ten: 'Theo dõi giá whipping cream', cau: 'Theo dõi giá whipping cream, báo tôi khi giá tăng hơn 5%', mo_ta: 'Giá mới so với giá đang mua, vượt ngưỡng thì báo vào Việc cần làm.' }] };
function mo(name, chu, chia) {
  return { message: { name: name, ten: chu ? 'So giá bơ lạt mẫu' : 'So giá bột mì mẫu', loai: 'so_gia', canh_bao_chu: '', cau_hinh: CH,
    mo_ta: [['Tên app', CH.ten], ['Số lượng', '48 Kg']], ket_qua: KQ, nguon: null, cua_toi: chu, chia_se: chia, chu_ten: chu ? '' : 'Người Mẫu B', bo_phan: 'Thu mua' } };
}
function duLieu(o) {
  return Object.assign({
    'vagabond.ghim.lay': { message: { ghim: [], toi_da: 5, atelier: {}, atelier_tao: true } },
    'vagabond.atelier.ds_app': { message: DS },
    'vagabond.atelier.cua_toi': { message: { tat: false, duoc_tao: true, toi_da_app: 20, ds: DS.cua_toi } },
    'vagabond.atelier.hieu_cau': { message: { tao_app: true, chua_co: false, duoc: true, cau: 'So giá bơ lạt cho 48 kg, tính cả phí giao', ly_do: '' } },
    'vagabond.atelier.xem_truoc': { message: { cau_hinh: CH, hoi_lai: [], lua_chon: [], thay_doi: [], mo_ta: [['Tên app', CH.ten], ['Số lượng', '48 Kg']], ket_qua: KQ, luot_con: 98 } }
  }, o || {});
}
async function veApp(t) {
  await t.waitForSelector('[data-nhom="ATAPP"]', { timeout: 10000 });
  await t.click('[data-nhom="ATAPP"]');
  await t.waitForSelector('#atlAppDs .hub', { timeout: 10000 });
  await t.waitForTimeout(400);
}
module.exports = [
  { ten: 'v900-trang-chu-o-app', cho: '.gwrap', du_lieu: duLieu(), mo: async function (t) {
    await t.waitForSelector('[data-nhom="ATAPP"]', { timeout: 10000 });
    await t.waitForTimeout(400);
  } },
  { ten: 'v900-tro-ly-noi', cho: '.gwrap', du_lieu: duLieu(), mo: async function (t) {
    await t.click('.gt[data-nhom="TM"]');
    await t.waitForSelector('#vgbTl', { timeout: 10000 });
    await t.click('#vgbTl');
    await t.waitForSelector('#tlO', { timeout: 10000 });
    await t.fill('#tlO', 'Tạo app so giá bơ lạt cho 48 kg, tính cả phí giao');
    await t.waitForTimeout(400);
  } },
  { ten: 'v900-tro-ly-mo-xem-truoc', cho: '.gwrap', du_lieu: duLieu(), mo: async function (t) {
    await t.click('.gt[data-nhom="TM"]');
    await t.waitForSelector('#vgbTl', { timeout: 10000 });
    await t.click('#vgbTl');
    await t.waitForSelector('#tlO', { timeout: 10000 });
    await t.fill('#tlO', 'Tạo app so giá bơ lạt cho 48 kg, tính cả phí giao');
    await t.click('#tlGui');
    await t.waitForSelector('#atlLuu', { timeout: 10000 });
    await t.waitForTimeout(400);
  } },
  { ten: 'v900-man-app', cho: '.gwrap', du_lieu: duLieu(), mo: veApp },
  { ten: 'v900-man-app-bo-phan', cho: '.gwrap', du_lieu: duLieu(), mo: async function (t) {
    await veApp(t); await t.click('[data-atlnguon="bo_phan"]'); await t.waitForTimeout(300);
  } },
  { ten: 'v900-man-app-goi-y', cho: '.gwrap', du_lieu: duLieu(), mo: async function (t) {
    await veApp(t); await t.click('[data-atlnguon="goi_y"]'); await t.waitForTimeout(300);
  } },
  { ten: 'v900-app-chu-chia-se', cho: '.gwrap', du_lieu: duLieu({ 'vagabond.atelier.mo': mo('ATL-MAU-1', true, false) }), mo: async function (t) {
    await veApp(t); await t.click('[data-go="AT:ATL-MAU-1"]'); await t.waitForSelector('#atlChiaSe', { timeout: 10000 }); await t.waitForTimeout(300);
  } },
  { ten: 'v900-app-bo-phan-chi-xem', cho: '.gwrap', du_lieu: duLieu({ 'vagabond.atelier.mo': mo('ATL-MAU-7', false, true) }), mo: async function (t) {
    await veApp(t); await t.click('[data-atlnguon="bo_phan"]'); await t.click('[data-go="AT:ATL-MAU-7"]');
    await t.waitForSelector('.atltd', { timeout: 10000 }); await t.waitForTimeout(300);
  } }
];
