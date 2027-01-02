/* v1390: kế toán chọn hoá đơn khách trả trên màn Sao kê chưa có chứng từ. Dữ liệu bịa.
 *   node cong_cu/ui_b/chup.cjs --ra /tmp/anh --khung 390x844 --che-do bat --kich-ban cong_cu/ui_b/kich_ban_1390_khach_tra.cjs */
'use strict';
function dong(ten, tien, mo, them) {
  return Object.assign({ name: ten, ngay: '2026-12-30', tien: tien, chieu: 'vao', nhom: 'khac', ten_nhom: 'Chưa rõ nguồn', ic: '❔', lap: 1, may_soan: 0, tk: '1121 - NH', ngan_hang: 'NH giả', tk_cuoi: '0000',
    nhan_ngan_hang: 'Ngân hàng giả 0000', mo_ta: mo, viec: 'Có thể khách trả hoá đơn còn nợ. Bấm Khách trả hoá đơn còn nợ, máy đã tìm sẵn 3 hoá đơn để chọn.', so_goi_y: 3 }, them || {});
}
var ROWS = [dong('BT-GIA-1', 6500000, 'CONG TY TNHH THUONG MAI BANH GIA LAP CHUYEN TIEN THANH TOAN CONG NO'),
  dong('BT-GIA-2', 1200000, 'CTY GIA LAP HAI TT HD 98001', { may_soan: 1, cach: 'thu', hoa_don: 'HD-GIA-9', may_viec: 'Khách trả đúng số còn nợ của hoá đơn HD-GIA-9 (số 98001). Máy lập phiếu thu nháp; đính ảnh chuyển khoản khách gửi rồi ghi sổ.' })];
var TEN = 'CÔNG TY TNHH THƯƠNG MẠI BÁNH GIẢ LẬP';
function hd(n, so, no, ngay, chon) { return { name: n, so: so, no: no, con: no, tra_ngay: 0, ngay: ngay, ten_xhd: TEN, ten_khach: 'Khách mẫu ' + n.slice(-1), dau: ['ten'], dung_tien: 0, chon: chon }; }
var HD = [hd('HD-GIA-1', '98101', 4000000, '2026-12-12', 1), hd('HD-GIA-2', '98102', 2500000, '2026-12-20', 1), hd('HD-GIA-3', '', 1800000, '2026-12-27', 0)];
var DL = { 'vagabond.sao_ke_cho.danh_sach': { message: { rows: ROWS, moc: '2026-11-01', lap_duoc: 1, duyet_duoc: 1, so_dong: 2, so_ngay: 0, con_nua: 0, tong: { vao: 7700000, ra: 0 }, dem_chieu: { '': 2, vao: 2 }, dem_nhom: [{ ma: 'khac', ten: 'Chưa rõ', so: 2 }], may_soan: { so: 1, tien: 1200000 } } }, 'vagabond.sao_ke_duyet.hoa_don_cho': { message: { rows: HD, con_nua: 0, tien: 6500000, tong_no: 40 } } };
async function vao(t, i) {
  await t.goto(new URL(t.url()).origin + '/sao-ke-chua-co-chung-tu');
  await t.waitForFunction(function () { return document.body.textContent.indexOf('BANH GIA LAP') >= 0; }, null, { timeout: 15000 });
  await t.waitForTimeout(400);
  await t.getByText(i ? 'GIA LAP HAI' : 'BANH GIA LAP').first().click();
  await t.waitForSelector('#skcTraHd', { timeout: 8000 });
}
module.exports = [
  { ten: 'khoan-chua-chac', cho: '.gwrap', du_lieu: DL, mo: function (t) { return vao(t, 0); } },
  { ten: 'khoan-may-soan', cho: '.gwrap', du_lieu: DL, mo: function (t) { return vao(t, 1); } },
  { ten: 'chon-hoa-don', cho: '.gwrap', du_lieu: DL, mo: async function (t) { await vao(t, 0); await t.click('#skcTraHd'); await t.waitForSelector('[data-skchd]'); await t.waitForTimeout(400); } },
  { ten: 'chon-phan-khach-tra', cho: '.gwrap', du_lieu: Object.assign({}, DL, { 'vagabond.sao_ke_duyet.hoa_don_cho': { message: { rows: [Object.assign({}, HD[0], { con: 13000000, no: 6500000, tra_ngay: 6500000, dung_tien: 1 }), HD[2]], con_nua: 0 } } }),
    mo: async function (t) { await vao(t, 0); await t.click('#skcTraHd'); await t.waitForSelector('[data-skcphan]'); await t.click('[data-skcphan="no"]'); await t.waitForTimeout(400); } },
  { ten: 'chon-tra-mot-phan', cho: '.gwrap', du_lieu: DL, mo: async function (t) { await vao(t, 0); await t.click('#skcTraHd'); await t.waitForSelector('[data-skchd]'); await t.click('[data-skchd="2"]'); await t.waitForTimeout(400); } }
];
