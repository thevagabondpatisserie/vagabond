/* v787 đơn chat huỷ trên Pancake: tấm chi tiết ở màn Đơn hàng ghi Đã huỷ và
 * "Đơn đã huỷ, không thu"; đơn chờ chuyển khoản ghi "Chưa trả: chờ khách chuyển khoản".
 * Dữ liệu bịa. node cong_cu/ui_b/chup.cjs --kich-ban cong_cu/ui_b/kich_ban_787_huy_don.cjs --che-do bat --khung 390x844 --ra /tmp/anh787
 */
'use strict';
var NHAN_TT = { cho_tt: 'Chờ thanh toán', cho_giao: 'Chờ giao', can_xu: 'Cần xử lý', da_giao: 'Đã giao', da_huy: 'Đã huỷ' };
var NHAN_NGUON = { chat: 'Chat', web: 'Web', quay: 'Web tại quầy', dat_truoc: 'Thiết kế riêng', si: 'Sỉ', pancake: 'Pancake' };
function dong(ma, khach, tt, thu, nhan_thu) {
  return { khoa: 'chat:' + ma, nguon: 'chat', nhan_nguon: 'Chat', ma: ma, ngay: '2026-11-29', gio: '15h - 17h', khach: khach,
    sdt: '0900000123', mon: [{ ma: 'M-CRO', ten: 'Croissant bơ Mini', sl: 1 }], diem: 'TCV', tu_lay: 1, dia_chi: '', tt: tt, nhom: tt === 'da_huy' ? 'huy' : 'tra',
    nhan_tt: NHAN_TT[tt], mo: 'HT-1', man: 'HTK', pancake_id: 'P-1', tien: 30000, ghi_chu: '', thu: thu, nhan_thu: nhan_thu,
    loi_chuc: '', sales: 'Sales ca sáng', tre: 0 };
}
var ROWS = [dong('90805', 'Khách Thử Huỷ', 'da_huy', 0, 'Đơn đã huỷ, không thu'),
  dong('90806', 'Khách Thử Chờ', 'cho_tt', 0, 'Chưa trả: chờ khách chuyển khoản, không thu khi giao')];
var DU_LIEU = { 'vagabond.so_don.danh_sach': { message: { rows: ROWS, tu: '2026-11-13', den: '2027-01-19', hom_nay: '2026-11-20',
  cac_diem: [{ ma: 'SALES', ten: 'D1' }, { ma: 'TCV', ten: '9TCV' }], diem_cua_toi: '',
  nguon: Object.keys(NHAN_NGUON).map(function (k) { return { k: k, ten: NHAN_NGUON[k] }; }),
  nhom: [{ k: 'tra', ten: 'Chờ trả tiền' }, { k: 'huy', ten: 'Đã huỷ' }], an: [], diem_giao_web: '', sua_cai_dat: 0 } } };
async function mo(t, i) {
  await t.fill('.vgbtim', 'đơn hàng');
  await t.waitForSelector('#vgbKQ [data-go="QLDT"]');
  await t.click('#vgbKQ [data-go="QLDT"]');
  await t.waitForSelector('[data-sddso]', { timeout: 10000 });
  /* Đơn của ca nằm 9 ngày tới, đơn huỷ xem qua bộ lọc: mở mọi ngày. */
  await t.evaluate(function () { document.querySelector('[data-dscc="ngay|"]').click(); });
  await t.waitForTimeout(400);
  if (i == null) return;
  await t.evaluate(function (i) { document.querySelectorAll('[data-sddthe]')[i].click(); }, i);
  await t.waitForSelector('.sh');
  await t.waitForTimeout(400);
}
module.exports = [
  { ten: 'huy-ds', cho: '.gwrap', du_lieu: DU_LIEU, mo: function (t) { return mo(t, null); } },
  { ten: 'huy-chi-tiet', cho: '.gwrap', du_lieu: DU_LIEU, mo: function (t) { return mo(t, 0); } },
  { ten: 'cho-ck-chi-tiet', cho: '.gwrap', du_lieu: DU_LIEU, mo: function (t) { return mo(t, 1); } }
];
