/* v1323: nút Chụp ở màn Tính tiền sau khi máy chủ (giả) đọc xong ảnh. Dùng lại màn giả của kịch bản 1283, tên và mã bịa.
 *   node cong_cu/ui_b/chup.cjs --kich-ban cong_cu/ui_b/kich_ban_1311_chup_quay.cjs --che-do bat --khung 390x844 --ra /tmp/anh1311
 */
'use strict';
var goc = require('./kich_ban_1283_pos_o_anh.cjs');
var DON = { loai: 'don_app', san: 'GrabFood', ma: 'GF-689', tong: 4, mon: [{ item_code: 'TPM-90001', qty: 2, gc: 'ít đường', viet: 'Cà phê mẫu (Đá)' }, { item_code: 'TPM-90005', qty: 1, gc: '', viet: 'Bánh Mẫu Dâu' }],
  la: [{ ten: 'Cà phê ủ mẫu', qty: 1, gc: '', gan: [{ item_code: 'TPM-90003', ten: 'Cà phê ủ lạnh mẫu, Đá/Iced' }, { item_code: 'TPM-90002', ten: 'Cà phê mẫu, Nóng/Hot' }] }] };
function man(ten, tra, viec) {
  var m = Object.assign({}, goc[0], { ten: ten });
  var cfg = JSON.parse(JSON.stringify(goc[0].du_lieu['vagabond.ban_hang.cau_hinh_ban_hang']));
  cfg.message.pt.forEach(function (p) { if (/^Thẻ|Food$/.test(p.v)) { p.bat = 1; p.nhan = /^Thẻ/.test(p.v) ? 'Mã chuẩn chi 6 ký tự trên bill ShinhanBank' : 'Mã đơn ' + p.v; } });
  m.du_lieu = Object.assign({}, goc[0].du_lieu, { 'vagabond.ban_hang.cau_hinh_ban_hang': cfg, 'vagabond.ban_hang.soi_nham': { message: { nhac: [] } }, 'vagabond.doc_anh_quay.doc': { message: tra } });
  m.mo = async function (t) {
    await goc[0].mo(t);
    await viec(t); await t.waitForTimeout(900);
  };
  return m;
}
async function giua(t, s) { await t.$eval(s, function (o) { o.scrollIntoView({ block: 'center' }); }); }
async function xoa(t) { await t.waitForTimeout(500); while (await t.$('[data-x="0"]')) { await t.click('[data-x="0"]'); await t.waitForTimeout(300); } }
/* Đi qua đúng hộp chọn tệp thật, ảnh là một chấm PNG. */
var PNG = Buffer.from('iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNk+M9QDwADhgGAWjR9awAAAABJRU5ErkJggg==', 'base64');
async function chup(t, loai) {
  var h = t.waitForEvent('filechooser'); await t.click('[data-chup="' + loai + '"]');
  await (await h).setFiles({ name: 'don.png', mimeType: 'image/png', buffer: PNG }); await t.waitForTimeout(900);
}
async function the(t) {
  if (await t.$('.posx-o')) await t.$$eval('.posx-ten', function (o) { o.filter(function (x) { return x.textContent === 'Bánh mẫu dâu'; })[0].closest('.posx-o').click(); });
  else { await t.click('#posThem'); await t.waitForSelector('.shl .shi'); await t.click('.shl .shi:has-text("Bánh mẫu dâu")'); await t.click('#shXong'); }
  await t.waitForTimeout(500);
  if (await t.$('#posxPtMo')) { await t.click('#posxPtMo'); await t.waitForTimeout(300); }
  await t.click('#posPt [data-pt="Thẻ - ShinhanBank"]'); await t.waitForSelector('[data-chup="the"]'); await chup(t, 'the'); await giua(t, '[data-chup="the"]');
}
module.exports = [
  man('1311-1-nut-chup-don', DON, async function (t) { await xoa(t); await giua(t, '[data-chup="app"]'); }),
  man('1311-2-da-dien-don', DON, async function (t) { await xoa(t); await chup(t, 'app'); await giua(t, '[data-anhgan]'); }),
  man('1311-3-bill-the-khop', { loai: 'bill_the', pt: 'Thẻ - ShinhanBank', ma: '046327', tien: 150000, hong: 0 }, the),
  man('1311-4-bill-the-lech', { loai: 'bill_the', pt: 'Thẻ - ShinhanBank', ma: '046327', tien: 105000, hong: 0 }, the)
];
