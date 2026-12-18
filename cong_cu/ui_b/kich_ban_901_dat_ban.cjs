'use strict';
/* v901: màn Thông tin đặt bàn với chip 30 ngày tới. Dữ liệu bịa. */
function ngay(c) { var d = new Date(); d.setDate(d.getDate() + c); return d.toISOString().slice(0, 10); }
var rows = [
  { name: 'DB-1', ten: 'Khách Mẫu A', sdt: '0900000001', co_so: 'TCV', ten_co_so: 'District 1', ngay: ngay(12), gio: '18:30', so_khach: 4, tre_em: 0, dip: 'Sinh nhật', trang_thai: 'Chờ xác nhận', email: 'a@mau.vn' },
  { name: 'DB-2', ten: 'Khách Mẫu B', sdt: '0900000002', co_so: 'TCV', ten_co_so: 'District 1', ngay: ngay(21), gio: '19:00', so_khach: 2, tre_em: 0, trang_thai: 'Đã xác nhận', xu_ly_boi: 'Quản lý mẫu', xu_ly_luc: ngay(0) + ' 10:12:00' },
  { name: 'DB-3', ten: 'Khách Mẫu C', sdt: '0900000003', co_so: 'TCV', ten_co_so: 'District 1', ngay: ngay(27), gio: '12:00', so_khach: 6, tre_em: 2, trang_thai: 'Chờ xác nhận' }
];
module.exports = [{
  ten: 'v901-dat-ban-30-ngay', cho: '.gwrap',
  du_lieu: { 'vagabond.dat_ban.ds_dat_ban': { message: { rows: rows, dem: { hom_nay: 0, ngay_mai: 1, '7_ngay': 1, '30_ngay': 3, da_qua: 2 }, hom_nay: ngay(0), khoang: '30_ngay', ly_do_mau: [] } } },
  mo: async function (t) {
    await t.click('.gt[data-nhom="BH"]');
    await t.waitForSelector('[data-go="DATBAN"]');
    await t.click('[data-go="DATBAN"]');
    await t.waitForSelector('[data-dscc="khoang|30_ngay"]', { timeout: 10000 });
    await t.click('[data-dscc="khoang|30_ngay"]');
    await t.waitForSelector('[data-dbthe="DB-3"]', { timeout: 10000 });
    await t.waitForTimeout(400);
  }
}];
