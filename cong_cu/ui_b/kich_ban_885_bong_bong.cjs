/* v885: sau deploy gộp, máy chưa đọc bản nào: nút tròn và bong bóng nhấp nháy trên trang chủ,
 * bảng Bản mới có cả đợt và mục Các bản trước. Chụp bằng ĐÚNG app_bep.js, máy chủ giả.
 * Nội dung bản tin bịa theo dạng mục _phien-ban.md, không lấy từ site.
 *   node cong_cu/ui_b/chup.cjs --kich-ban cong_cu/ui_b/kich_ban_885_bong_bong.cjs --che-do bat --khung 390x844 --ra /tmp/anh885
 */
'use strict';
var NHOM = ['Sales / Quầy', 'Bếp / Kho', 'Kế toán / Thu mua', 'Marketing'];
function ban(so, ngay, moi, viec) {
  var v = {}; NHOM.forEach(function (n) { v[n] = []; });
  Object.keys(viec || {}).forEach(function (k) { v[k] = viec[k]; });
  return { so: so, ngay: ngay, ngam: false, viec: v, moi: moi.map(function (x) { return { chu: x, muc: 'Tải lại app khi có bản mới' }; }) };
}
var DOT = '2026-11-20 08:15';
var V885 = ban(885, DOT, ['Nút tròn và bong bóng bản mới nhấp nháy tới khi bạn mở xem.'], {});
var V873 = ban(873, DOT, ['Pháp ngữ hôm nay và Thở 3 nhịp trên màn Chấm công.'], {});
var V871 = ban(871, DOT, ['Đề nghị nạp tiền trước và lưu làm mẫu.'], {
  'Marketing': [{ chu: 'Nạp tiền quảng cáo: mở Đề nghị nạp tiền, chọn mẫu đã lưu.', muc: 'Tải lại app khi có bản mới' }] });
var V869 = ban(869, DOT, ['Ca phát sinh theo giờ tháng và nhật ký sửa giờ.'], {
  'Sales / Quầy': [{ chu: 'Quản lý ca: sửa giờ ra ca quên bấm trên Bảng chấm công.', muc: 'Tải lại app khi có bản mới' }] });
var V860 = ban(860, DOT, ['Quản lý đơn hàng đặt trước theo ngày nhận và điểm bán.'], {
  'Sales / Quầy': [{ chu: 'Mở Đơn đặt trước, chọn điểm bán và ngày nhận.', muc: 'Tải lại app khi có bản mới' }] });
var V858 = ban(858, '2026-11-16 11:48', ['Hồ sơ chi có hoá đơn đến sau.'], {});
var V850 = ban(850, '2026-11-15 22:29', ['Bán hàng tặng: lập đơn và chọn lý do tặng.'], {
  'Sales / Quầy': [{ chu: 'Đơn tặng: chọn lý do tặng.', muc: 'Tải lại app khi có bản mới' }] });
function tin(ds) { return { message: { den: ds[0].so, nhom: 'Sales / Quầy', cac_nhom: NHOM, ban: ds } }; }
var DU = {
  'vagabond.phien_ban_app.hien_tai': { message: { appver: 885 } },
  'vagabond.phien_ban_app.ban_tin': tin([V885, V873, V871, V869, V860]),
  'vagabond.phien_ban_app.cac_ban': tin([V885, V873, V871, V869, V860, V858, V850])
};
async function coBao(t) {
  await t.evaluate(function () { try { localStorage.removeItem('vgb_bm_da_xem'); sessionStorage.clear(); } catch (e) { } });
  await t.waitForSelector('#vgbBmBb .bmK', { timeout: 12000 });
  await t.waitForTimeout(500);
}
module.exports = [
  { ten: 'v885-1-trang-chu-nhap-nhay', cho: '.gwrap', du_lieu: DU, mo: coBao },
  { ten: 'v885-2-bang-ban-moi', cho: '.gwrap', du_lieu: DU, mo: async function (t) {
    await coBao(t); await t.click('#vgbBmBb [data-bmbb="xem"]'); await t.waitForSelector('#vgbBmBang .bmHero'); await t.waitForTimeout(400); } },
  { ten: 'v885-3-cac-ban-truoc', cho: '.gwrap', du_lieu: DU, mo: async function (t) {
    await coBao(t); await t.click('#vgbBanMoiNut'); await t.waitForSelector('#vgbBmBang [data-bmso]', { timeout: 8000 });
    await t.evaluate(function () { var c = document.querySelector('#vgbBmBang .bmCu'); c.scrollTop = c.scrollHeight; }); await t.waitForTimeout(400); } }
];
