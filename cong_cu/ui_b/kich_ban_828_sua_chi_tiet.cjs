/* v828 Quản lý đơn hàng đặt trước: chi tiết đơn kiểu A, sửa ngay đơn chat lên thẳng ERP.
 * Dùng lại danh sách giả của v745; thêm mã sửa cho đơn chat VGB-1047 và trả lời mo_sua_don giả.
 * Dữ liệu bịa, không lấy từ site thật.
 *
 *   node cong_cu/ui_b/chup.cjs --kich-ban cong_cu/ui_b/kich_ban_828_sua_chi_tiet.cjs --che-do bat \
 *     --khung 390x844 --ra /tmp/anh828
 */
'use strict';
var goc = require('./kich_ban_745_so_don.cjs');
var dl = JSON.parse(JSON.stringify(goc[0].du_lieu));
var rows = dl['vagabond.so_don.danh_sach'].message.rows;
rows.forEach(function (r) { if (r.ma === 'VGB-1047') { r.sua = 'VGB-1047'; r.mo = 'HT-GIA-1'; } });
rows.forEach(function (r) { if (r.ma === '102418') r.loi_chuc = 'Happy Birthday Na, Công ty TNHH Mẫu Thử MST 0100000000'; });
dl['vagabond.sua_don.mo_sua_don'] = { message: {
  p: { ten: 'Chị Thu Hà', sdt: '0900000123', tai_quay: 0, dia_chi: '5 Hẻm Minh Hoạ, Thủ Đức', cua_hang: 'SALES', ngay: '2026-11-20',
    khung_gio: '13h - 15h', loi_chuc: 'Merry Christmas cô Lan', ghi_chu: 'Ít ngọt', vat: 1, mst: '0100000000', ten_cty: 'Công ty TNHH Mẫu Thử',
    dia_chi_cty: '1 Đường Giả, Quận 1', email_hd: 'ketoan@mau.vn', thanh_toan: 'tien_mat', giam: 0, phi_giao: 30000,
    mon: [{ ma: 'M-PAN', ten: 'Classic Panettone 680gr', sl: 2, gia: 760000, anh: '' }, { ma: 'M-NEN', ten: 'Nến số', sl: 1, gia: 27000, anh: '' }] },
  cua_hang: [{ ma: 'SALES', ten: 'D1' }, { ma: 'TCV', ten: '9TCV' }, { ma: 'NVHTN', ten: 'NVHTN' }],
  khung_gio: ['7h - 9h', '9h - 11h', '11h - 13h', '13h - 15h', '15h - 17h', '17h - 19h'],
  sua: { ma: 'VGB-1047', ma_don: 'VGB-1047', nguon: 'ERP', tong_cu: 1577000, phien_ban: 'PB1' } } };

async function moDon(t, ma) {
  await goc[0].mo(t);
  await t.evaluate(function () { document.querySelector('[data-dscc="ngay|"]').click(); });
  await t.waitForTimeout(300);
  await t.click('[data-sddthe="' + ma + '"]', { position: { x: 30, y: 20 } });
  await t.waitForSelector('.sh .shb');
  await t.waitForTimeout(500);
}
module.exports = [
  { ten: 'sua-chi-tiet', cho: '.gwrap', du_lieu: dl, mo: function (t) { return moDon(t, 'chat:VGB-1047'); } },
  { ten: 'sua-chi-tiet-duoi', cho: '.gwrap', du_lieu: dl, mo: async function (t) { await moDon(t, 'chat:VGB-1047');
    await t.evaluate(function () { var b = document.querySelector('.sh .shb'); b.scrollTop = 99999; }); await t.waitForTimeout(300); } },
  { ten: 'xem-pancake', cho: '.gwrap', du_lieu: dl, mo: function (t) { return moDon(t, 'pancake:102418'); } }
];

/* Codex #791 vòng 3: đi THẬT cả chuỗi trên app_bep.js (chỉ giả biên API): Quản lý đơn hàng đặt trước, bấm đơn chat,
 * sửa lời chúc, bấm Thêm món, đổi địa chỉ, đồng ý Bỏ thay đổi, tới thẻ Tạo đơn ở chế độ sửa của ĐÚNG đơn
 * (htkTaoDon đọc HTK_SUA, gọi mo_sua_don). Sai bước nào thì ném lỗi, ô chụp báo LỖI.
 * Dữ liệu hội thoại, thẻ Tạo đơn lấy từ kịch bản v780 (dữ liệu bịa). */
var K780 = require('./kich_ban_780_sua_don.cjs');
var DU780 = K780.filter(function (m) { return m.ten === 'the-sua-don'; })[0].du_lieu;
var dlTD = JSON.parse(JSON.stringify(DU780));
Object.keys(dl).forEach(function (k) { if (k !== 'vagabond.sua_don.mo_sua_don') dlTD[k] = dl[k]; });
dlTD['vagabond.so_don.danh_sach'].message.rows.forEach(function (r) { if (r.ma === 'VGB-1047') { r.sua = 'DHT-A'; r.mo = 'HT-1'; } });
async function chuoiThemMon(t) {
  var goi = [];
  t.on('request', function (q) {
    if (q.url().indexOf('vagabond.sua_don.mo_sua_don') >= 0) goi.push(q.postData() || q.url());
  });
  await moDon(t, 'chat:VGB-1047');
  if (goi.length !== 1 || goi[0].indexOf('DHT-A') < 0) throw new Error('mở chi tiết không gọi mo_sua_don đúng đơn: ' + JSON.stringify(goi));
  await t.fill('.sh [data-sddo="loi_chuc"]', 'Lời chúc sửa dở');
  await t.click('#sddDoiMon');
  await t.waitForSelector('.sh [data-y]');
  var cau = await t.evaluate(function () { return document.querySelector('.sh [data-y]').closest('.sh').innerText; });
  if (cau.indexOf('Bỏ thay đổi chưa lưu') < 0) throw new Error('không hỏi Bỏ thay đổi: ' + cau);
  await t.click('.sh [data-y]');
  await t.waitForSelector('.hk-suaw', { timeout: 10000 });
  var dai = await t.evaluate(function () { return document.querySelector('.hk-suaw').innerText; });
  if (dai.indexOf('VGB2612D0123') < 0) throw new Error('thẻ Tạo đơn không ở chế độ sửa đúng đơn: ' + dai);
  if (goi.length !== 2 || goi[1].indexOf('DHT-A') < 0) throw new Error('thẻ Tạo đơn không gọi mo_sua_don đúng đơn: ' + JSON.stringify(goi));
  if (await t.$('.sh [data-sddo]')) throw new Error('sheet chi tiết còn mở');
  await t.waitForTimeout(400);
}
module.exports.push({ ten: 'them-mon-toi-the-sua', cho: '.gwrap', du_lieu: dlTD, mo: chuoiThemMon });
