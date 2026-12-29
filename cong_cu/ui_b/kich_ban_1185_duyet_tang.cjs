/* Màn Hàng tặng: duyệt và sổ đơn, máy chủ giả, dữ liệu bịa.
 *   node cong_cu/ui_b/chup.cjs --kich-ban cong_cu/ui_b/kich_ban_1185_duyet_tang.cjs --che-do bat --khung 390x844 --ra /tmp/tang
 */
'use strict';
function don(i, them) {
  return Object.assign({ name: 'HDB-GIA-00' + i, custom_pancake_display_id: '9000' + i, customer_name: 'Khách Giả ' + i, grand_total: 350000,
    chang: 'cho_duyet', vgb_tang_duyet: 'Chờ duyệt', nhan_loai: 'Khách thân thiết', vgb_tang_ly_do: 'Tặng sinh nhật khách: Khách Giả ' + i,
    creation: '19/11 09:1' + i, diem_ban: 'D1' }, them);
}
var DU = { du: 1, can_xem: [], so_muc: 7, muc: [] };
var DS = [
  don(1, { chung_cu: DU }), don(2, { chung_cu: DU, grand_total: 780000, vgb_tang_ly_do: 'Bánh giao trễ, tặng bù: Khách Giả 2', nhan_loai: 'Đền bù sự cố' }),
  don(3, { grand_total: 2450000, nhan_loai: 'Đền bù sự cố', vgb_tang_ly_do: 'Bánh hỏng, sai mẫu: Khách Giả 3', cho_lau: 1, cho_ngay: 3,
    chung_cu: { du: 0, muc: [], can_xem: ['Khách đã trả 200.000 đ cho đơn này', '2.450.000 đ, trên mức 2.000.000 đ một đơn', 'Đền bù mà chưa có ảnh chứng minh', 'Giá chưa xác minh: Bánh Thử'] } }),
  don(4, { chang: 'cho_quan_ly', vgb_tang_ql_ten: 'Quản lý Giả', vgb_tang_ql_tt: 'Chờ quản lý', chung_cu: { du: 0, muc: [], can_xem: ['Chưa có quản lý nào duyệt cho giao'] } }),
  don(5, { chang: 'chua_khai', con_thieu: ['ly_do'], vgb_tang_ly_do: '', nhan_loai: '', chung_cu: { du: 0, muc: [], can_xem: ['Chưa ghi lý do tặng'] } }),
  don(7, { chang: 'chua_khai', con_thieu: [], chung_cu: { du: 0, muc: [], can_xem: ['Chưa có quản lý nào duyệt cho giao'] } }),
  don(6, { chang: 'hoan_tat', vgb_tang_duyet: 'Đã duyệt', da_ghi_so: 1 })
];
var DS_TRA = { message: { dong: DS, duyet_duoc: 1, tien_cho: 3930000, tien_cho_ql: 350000, tien_duyet: 0, tong_dong: 6,
  dem_chang: { tat_ca: 6, cho_duyet: 3, cho_quan_ly: 1, chua_khai: 1, hoan_tat: 1 },
  cac_chang: [{ k: 'chua_khai', ten: 'Chưa khai xong' }, { k: 'cho_quan_ly', ten: 'Chờ quản lý' }, { k: 'cho_duyet', ten: 'Chờ duyệt' }, { k: 'hoan_tat', ten: 'Hoàn tất' }],
  diem: [{ k: 'D1', ten: 'Điểm Giả' }], dem_diem: { D1: 6 }, loai: [{ k: 'khach', ten: 'Khách thân thiết' }], dem_loai: { khach: 4 } } };
var CT = { message: { name: 'HDB-GIA-003', mon: [{ anh: '', item_code: 'BT1', item_name: 'Bánh Thử Dâu size 16', qty: 1, amount: 2000000 }, { item_code: 'BT2', item_name: 'Bánh Thử Chanh', qty: 3, amount: 450000 }],
  anh: [], can_anh: 1, nhan_loai: 'Đền bù sự cố', vgb_tang_ly_do: 'Bánh hỏng, sai mẫu: Khách Giả 3', owner_ten: 'Nhân viên Giả', cau_thieu: [], thang_nay: { so: 4, tien: 1900000 },
  chung_cu: { muc: [{ ten: 'Lý do và người nhận', dat: 1, cau: 'Bánh hỏng, sai mẫu: Khách Giả 3' }, { ten: 'Quản lý duyệt', dat: 1, cau: 'Quản lý khác người xin đã duyệt' },
    { ten: 'Không có tiền khách trả', dat: 0, cau: 'Khách đã trả 200.000 đ cho đơn này' }, { ten: 'Giá từng món', dat: null, cau: 'Giá chưa xác minh: Bánh Thử' }] } } };
var du_lieu = { 'vagabond.hang_tang.ds_duyet_tang': DS_TRA, 'vagabond.hang_tang.chi_tiet_duyet_tang': CT };
async function mo(t) {
  await t.fill('.vgbtim', 'duyệt đơn hàng tặng');
  await t.waitForSelector('#vgbKQ [data-go="DUYETTANG"]');
  await t.click('#vgbKQ [data-go="DUYETTANG"]');
  await t.waitForSelector('[data-dtgm]');
  await t.waitForTimeout(400);
}
async function cuon(t, bo) { await t.evaluate(function (b) { document.querySelector(b).scrollIntoView(); }, bo); await t.waitForTimeout(200); }
module.exports = [
  { ten: 'tang-chon', cho: '.gwrap', du_lieu: du_lieu, mo: async function (t) { await mo(t); await t.click('[data-dtgtat]'); await t.waitForTimeout(200); await cuon(t, '[data-dtgtat]'); } },
  { ten: 'tang-dau', cho: '.gwrap', du_lieu: du_lieu, mo: mo },
  { ten: 'tang-can-xem', cho: '.gwrap', du_lieu: du_lieu, mo: async function (t) { await mo(t); await cuon(t, '[data-dtgm="HDB-GIA-002"]'); } },
  { ten: 'tang-chua-khai', cho: '.gwrap', du_lieu: du_lieu, mo: async function (t) { await mo(t); await cuon(t, '[data-dtgm="HDB-GIA-005"]'); } },
  { ten: 'tang-mo-don', cho: '.gwrap', du_lieu: du_lieu, mo: async function (t) { await mo(t); await t.click('[data-dtgm="HDB-GIA-003"]'); await t.waitForTimeout(400); await cuon(t, '[data-dtgm="HDB-GIA-003"]'); } }
];
