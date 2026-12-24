/* v854: nút tải lại tròn, bong bóng và bảng Bản mới, màn Các bản đã lên. Chụp bằng ĐÚNG app_bep.js,
 * máy chủ giả. Nội dung bản tin bịa theo dạng mục _phien-ban.md, không lấy từ site.
 *   node cong_cu/ui_b/chup.cjs --kich-ban cong_cu/ui_b/kich_ban_847_ban_moi.cjs --che-do bat --khung 390x844 --ra /tmp/anh847
 */
'use strict';
function ban(so, ngay, moi, viec) {
  var v = { 'Sales / Quầy': [], 'Bếp / Kho': [], 'Kế toán / Thu mua': [], 'Marketing': [] };
  Object.keys(viec || {}).forEach(function (k) { v[k] = viec[k]; });
  return { so: so, ngay: ngay, ngam: false, viec: v, moi: moi.map(function (x) { return { chu: x, muc: 'Tải lại app khi có bản mới' }; }) };
}
var V848 = ban(848, '2026-11-20 08:15', ['Hộp Gọi món tại bàn cuộn được, nút Nhận đơn luôn nằm dưới đáy.', 'Đơn web ghi khách đến từ đâu: Google, Facebook, Zalo.', 'Báo cáo BC19: đơn web theo nguồn khách.'], {
  'Sales / Quầy': [{ chu: 'Đơn tại bàn dài: kéo hộp xuống, bấm Nhận đơn và in phiếu pha chế ở đáy hộp.', muc: 'Nhận đơn khách gọi món tại bàn qua QR' },
    { chu: 'Máy quầy: bấm Chọn chuông trên dải báo đơn, chọn một mẫu, bấm Nghe thử.', muc: 'Chọn tiếng chuông báo đơn gọi món tại bàn' }],
  'Marketing': [{ chu: 'Mở Báo cáo, thẻ Đơn web theo nguồn khách, xem đơn từ Google tuần này.', muc: 'Báo cáo BC19: đơn web đến từ Google và các kênh khác' }],
  'Kế toán / Thu mua': [{ chu: 'Không bắt buộc: lọc ô Khách đến từ khi cần đối chiếu đơn web.', muc: 'Báo cáo BC19: đơn web đến từ Google và các kênh khác' }] });
var V847 = ban(847, '2026-11-18 22:30', ['Nút tải lại tròn trên đầu trang, bong bóng báo bản mới.', 'Màn Các bản đã lên để xem lại các bản trước.'], {
  'Sales / Quầy': [{ chu: 'Thấy nút tròn chấm đỏ thì lưu xong việc rồi bấm Tải lại ngay.', muc: 'Tải lại app khi có bản mới' }] });
var V846 = ban(846, '2026-11-02 23:05', ['Cà thẻ tại quầy cho bill còn nợ.'], {});
function tin(ds, nhom) { return { message: { den: ds[0].so, nhom: nhom, cac_nhom: ['Sales / Quầy', 'Bếp / Kho', 'Kế toán / Thu mua', 'Marketing'], ban: ds } }; }
var DU_MOI = {
  'vagabond.phien_ban_app.hien_tai': { message: { appver: 9999 } },
  'vagabond.phien_ban_app.ban_tin': tin([V848], 'Sales / Quầy'),
  'vagabond.phien_ban_app.cac_ban': tin([V848, V847, V846], 'Sales / Quầy')
};
async function nhomBH(t) { await t.click('.gt[data-nhom="BH"]'); await t.waitForSelector('#vgbBack'); await t.waitForTimeout(300); }
async function coBanMoi(t) {
  await t.evaluate(function () { try { localStorage.setItem('vgb_bm_da_xem', '9999'); } catch (e) { } });
  await nhomBH(t);
  await t.evaluate(function () { document.dispatchEvent(new Event('visibilitychange')); });
  await t.waitForSelector('#vgbBmBb .bmK', { timeout: 8000 });
  await t.waitForTimeout(400);
}
module.exports = [
  { ten: 'v854-1-nut-bong-bong', cho: '.gwrap', du_lieu: DU_MOI, mo: coBanMoi },
  { ten: 'v854-2-bang-ban-moi', cho: '.gwrap', du_lieu: DU_MOI, mo: async function (t) {
    await coBanMoi(t); await t.click('#vgbBmBb [data-bmbb="xem"]'); await t.waitForSelector('#vgbBmBang .bmHero'); await t.waitForTimeout(300); } },
  { ten: 'v854-3-bang-bo-phan-khac', cho: '.gwrap', du_lieu: DU_MOI, mo: async function (t) {
    await coBanMoi(t); await t.click('#vgbBanMoiNut'); await t.waitForSelector('#vgbBmBang .bmHero');
    await t.click('[data-bmnhom="Marketing"]'); await t.waitForTimeout(200);
    await t.evaluate(function () { var c = document.querySelector('#vgbBmBang .bmCu'); c.scrollTop = c.scrollHeight; }); await t.waitForTimeout(300); } },
  { ten: 'v854-4-da-len-sau-tai', cho: '.gwrap', du_lieu: {
    'vagabond.phien_ban_app.hien_tai': { message: { appver: 847 } },
    'vagabond.phien_ban_app.ban_tin': tin([V847], 'Bếp / Kho') }, mo: async function (t) {
    await t.evaluate(function () { try { localStorage.removeItem('vgb_bm_da_xem'); } catch (e) { } });
    await t.waitForSelector('#vgbBmBang .bmHero', { timeout: 12000 }); await t.waitForTimeout(300); } },
  { ten: 'v854-5-cac-ban-da-len', cho: '.gwrap', du_lieu: DU_MOI, mo: async function (t) {
    await coBanMoi(t); await t.click('#vgbBanMoiNut'); await t.waitForSelector('#vgbBmBang [data-bmb="cac_ban"]');
    await t.click('#vgbBmBang [data-bmb="cac_ban"]'); await t.waitForSelector('.bmDs .bmDong', { timeout: 8000 }); await t.waitForTimeout(300); } }
];
