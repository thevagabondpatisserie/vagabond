/* v825 Quản lý đơn hàng đặt trước: chi tiết đơn kiểu A, sửa ngay đơn chat lên thẳng ERP.
 * Dùng lại danh sách giả của v745; thêm mã sửa cho đơn chat DHT-00012 và trả lời mo_sua_don giả.
 * Dữ liệu bịa, không lấy từ site thật.
 *
 *   node cong_cu/ui_b/chup.cjs --kich-ban cong_cu/ui_b/kich_ban_825_sua_chi_tiet.cjs --che-do bat \
 *     --khung 390x844 --ra /tmp/anh825
 */
'use strict';
var goc = require('./kich_ban_745_so_don.cjs');
var dl = JSON.parse(JSON.stringify(goc[0].du_lieu));
var rows = dl['vagabond.so_don.danh_sach'].message.rows;
rows.forEach(function (r) { if (r.ma === 'DHT-00012') { r.sua = 'DHT-00012'; r.mo = 'HT-GIA-1'; } });
rows.forEach(function (r) { if (r.ma === 'PC-55120') r.loi_chuc = 'Happy Birthday Na, Công ty TNHH Mẫu Thử MST 0100000000'; });
dl['vagabond.sua_don.mo_sua_don'] = { message: {
  p: { ten: 'Chị Thu Hà', sdt: '0900000123', tai_quay: 0, dia_chi: '5 Hẻm Minh Hoạ, Thủ Đức', cua_hang: 'SALES', ngay: '2026-11-20',
    khung_gio: '13h - 15h', loi_chuc: 'Merry Christmas cô Lan', ghi_chu: 'Ít ngọt', vat: 1, mst: '0100000000', ten_cty: 'Công ty TNHH Mẫu Thử',
    dia_chi_cty: '1 Đường Giả, Quận 1', email_hd: 'ketoan@mau.vn', thanh_toan: 'tien_mat', giam: 0, phi_giao: 30000,
    mon: [{ ma: 'M-PAN', ten: 'Classic Panettone 680gr', sl: 2, gia: 760000, anh: '' }, { ma: 'M-NEN', ten: 'Nến số', sl: 1, gia: 27000, anh: '' }] },
  cua_hang: [{ ma: 'SALES', ten: 'D1' }, { ma: 'TCV', ten: '9TCV' }, { ma: 'NVHTN', ten: 'NVHTN' }],
  khung_gio: ['7h - 9h', '9h - 11h', '11h - 13h', '13h - 15h', '15h - 17h', '17h - 19h'],
  sua: { ma: 'DHT-00012', ma_don: 'DHT-00012', nguon: 'ERP', tong_cu: 1577000, phien_ban: 'PB1' } } };

async function moDon(t, ma) {
  await goc[0].mo(t);
  await t.click('[data-sddthe="' + ma + '"]');
  await t.waitForSelector('.sh .shb');
  await t.waitForTimeout(500);
}
module.exports = [
  { ten: 'sua-chi-tiet', cho: '.gwrap', du_lieu: dl, mo: function (t) { return moDon(t, 'chat:DHT-00012'); } },
  { ten: 'sua-chi-tiet-duoi', cho: '.gwrap', du_lieu: dl, mo: async function (t) { await moDon(t, 'chat:DHT-00012');
    await t.evaluate(function () { var b = document.querySelector('.sh .shb'); b.scrollTop = 99999; }); await t.waitForTimeout(300); } },
  { ten: 'xem-pancake', cho: '.gwrap', du_lieu: dl, mo: function (t) { return moDon(t, 'pancake:PC-55120'); } }
];
