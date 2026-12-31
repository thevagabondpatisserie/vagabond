/* v1308: chi tiết đơn mua có ảnh phiếu giao của từng đợt nhận. Dữ liệu bịa.
 *   node cong_cu/ui_b/chup.cjs --ra /tmp/anh --khung 390x844 --che-do bat --kich-ban cong_cu/ui_b/kich_ban_1298_anh_dot_nhan.cjs */
'use strict';
function phieu(so, nen) {
  return 'data:image/svg+xml;utf8,' + encodeURIComponent('<svg xmlns="http://www.w3.org/2000/svg" width="300" height="400"><rect width="300" height="400" fill="' + nen + '"/><rect x="24" y="24" width="252" height="352" fill="#fff"/><text x="40" y="70" font-size="24" font-family="sans-serif">PHIẾU GIAO ' + so + '</text>' +
    [110, 150, 190, 230, 270].map(function (y) { return '<rect x="40" y="' + y + '" width="210" height="8" fill="#c9ced6"/>'; }).join('') + '</svg>');
}
var DON = { name: 'DMH-MAU-0021', docstatus: 1, ncc: 'N1', ten_ncc: 'Công ty Nguyên liệu Mẫu', ngay: '2026-12-28', hen: '2026-12-31', hen_hieu_luc: '2026-12-31', tre_ngay: 0, nhom: 'cho_nhan', da_nhan: 78, da_hoa_don: 0,
  tong: 3000000, tong_hang: 3000000, thue_dong: { chon: 'KCT', nhan: 'Không chịu thuế', tien: 0, phi: 0, thieu: 0, gom: 0 }, khoa_sua: 'Đơn đã nhận hàng nên không sửa giá ở đây.', ho_so: [], hoa_don: [], phieu_nhap: ['PNK-MAU-0101', 'PNK-MAU-0102'], gui_thu: {}, ghi_chu: '', con_nhan: 6, so_mon_con: 1,
  mon: [{ dong: 'A', ma: 'BOT', ten: 'Bột mì mẫu', sl: 25, dvt: 'Kg', gia: 40000, tien: 1000000, da_nhan: 25, con_lai: 0, kho: 'Kho tổng 307' }, { dong: 'B', ma: 'BO', ten: 'Bơ lạt mẫu', sl: 10, dvt: 'Kg', gia: 200000, tien: 2000000, da_nhan: 4, con_lai: 6, kho: 'Kho tổng 307' }],
  lich_su_nhan: [{ dot: 1, ngay: '2026-12-30', name: 'PNK-MAU-0101', so_mon: 1, sl: 25, anh: [phieu('1', '#d9c7a8'), phieu('2', '#b9c8d6'), '/files/phieu-giao-mau.pdf'] }, { dot: 2, ngay: '2026-12-31', name: 'PNK-MAU-0102', so_mon: 1, sl: 4, anh: [] }] };
var DL = { 'vagabond.mua_hang.xem_po': { message: DON } };
async function mo(t) {
  await t.goto(new URL(t.url()).origin + '/don-mua-hang?mo=DMH-MAU-0021'); await t.waitForSelector('[data-pganh]', { timeout: 15000 });
  await t.evaluate(function () { document.querySelector('[data-pganh]').scrollIntoView({ block: 'center' }); }); await t.waitForTimeout(500);
}
module.exports = [
  { ten: 'dmh-anh-dot', cho: '.gwrap', du_lieu: DL, mo: mo }
];
