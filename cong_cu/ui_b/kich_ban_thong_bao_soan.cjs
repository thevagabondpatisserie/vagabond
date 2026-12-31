/* Thông báo đầy đủ trên Bảng thông báo: bảng chỉ hiện tiêu đề, màn đọc, màn soạn, xem trước. Dữ liệu giả. */
var B = require('./kich_ban_1262_bang_tin.cjs'), DL = JSON.parse(JSON.stringify(B[0].du_lieu)), LAY = DL['vagabond.bang_tin.lay'].message;
var HTML = '<p>Chào cả nhà,</p><p>Cuối năm mình họp chung một buổi để <b>tổng kết và chia việc mùa Tết</b>. Ai có ca hôm đó thì quản lý xếp người thay.</p><h3>Thời gian, địa điểm</h3><ul><li><b>15:00 thứ Bảy, 28/11</b></li><li>Tầng hai, dự kiến xong lúc 17:00</li></ul><h3>Cần chuẩn bị</h3><ol><li>Mỗi bộ phận nêu <b>hai việc</b> muốn sửa.</li><li>Bếp mang bánh thử của mùa Tết.</li></ol><p><span style="color:#C0341D"><b>Bận thì báo quản lý trước thứ Năm.</b></span></p><p><i>Hẹn gặp cả nhà.</i></p>';
Object.assign(LAY.to[0], { ten: 'Họp toàn công ty chiều thứ Bảy 28/11', phu: 'Chào cả nhà', html: HTML, den: '2026-11-28', luc: '20/11/2026' });
LAY.to.splice(1, 0, { ma: 'tin:2', tin: '2', nhan: 'Thông báo', ai: 'Bếp Pastry', ten: 'Tủ đông số 2 bảo trì sáng thứ Hai', phu: 'Dời hàng', mau: 'xanh', dinh: '#E0533D', boi: 'Nguyễn Văn Mẫu', den: '2026-11-23', go: 1 });
LAY.to.splice(3);
function cho(t, ms) { return t.waitForTimeout(ms || 350); }
async function mo(t) { await t.click('.gt[data-nhom="NS"]'); await t.waitForSelector('[data-btblam]', { timeout: 8000 }); await cho(t, 500); }
async function soan(t) {
  await mo(t); await t.click('[data-btbghim]'); await t.waitForSelector('[data-gnd]'); await cho(t);
  await t.fill('[data-gtua]', 'Họp toàn công ty chiều thứ Bảy 28/11');
  var nut = function (x) { return t.locator('[data-dd="' + x + '"]').click(); };
  await t.locator('[data-gnd]').click();
  await t.keyboard.type('Cuối năm mình họp chung một buổi để ');
  await nut('bold'); await t.keyboard.type('chia việc mùa Tết'); await nut('bold'); await t.keyboard.type('. ');
  await nut('italic'); await t.keyboard.type('Ai có ca thì quản lý xếp người thay.'); await nut('italic'); await t.keyboard.type(' Bận thì báo trước thứ Năm.');
  await t.keyboard.press('Enter'); await nut('insertUnorderedList');
  await t.keyboard.type('15:00 thứ Bảy, tầng hai'); await t.keyboard.press('Enter'); await t.keyboard.type('Mỗi bộ phận nêu hai việc muốn sửa');
  await nut('bold'); await cho(t);
}
module.exports = [
  { ten: 'tb-bang', mo: async function (t) { await mo(t); await t.evaluate(function () { document.querySelector('[data-btbto]').scrollIntoView({ block: 'center' }); }); await cho(t); } },
  { ten: 'tb-doc', mo: async function (t) { await mo(t); await t.locator('[data-btbto]').first().click(); await cho(t, 500); } },
  { ten: 'tb-soan', mo: soan },
  { ten: 'tb-soan-duoi', mo: async function (t) { await soan(t); await t.click('[data-gp="bo_phan"]'); await t.evaluate(function () { var x = document.querySelector('[data-than]'); x.scrollTop = 9999; }); await cho(t); } },
  { ten: 'tb-xem-truoc', mo: async function (t) { await soan(t); await t.click('[data-gxem]'); await cho(t); } }
].map(function (x) { return Object.assign(x, { cho: '.gwrap', du_lieu: DL }); });
