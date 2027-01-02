/* v1145: khối Đặt hàng trên Shopee trong chi tiết đơn mua. Máy chủ giả, mọi tên, số, link là dữ liệu giả.
 *   node cong_cu/ui_b/chup.cjs --kich-ban cong_cu/ui_b/kich_ban_1145_dat_san.cjs --che-do bat --khung 390x844 --ra <thư mục> */
'use strict';
var K1 = 'Kho mẫu quận 1', K2 = 'Kho tổng mẫu quận 3', LINK = 'https://shopee.vn/Bot-tao-mau-i.111.222';
function mon(ma, ten, sl, dvt, gia, them) { return Object.assign({ ma: ma, ten: ten, sl: sl, dvt: dvt, gia: gia, so_dong: 1, hang: '', dan: '', link: '', loai: '', anh: '' }, them); }
var A = mon('NVLT90021', 'Bột tảo xoắn mẫu, Spirulina powder', 2, 'Túi', 300000, { so_dong: 2, link: LINK, loai: 'túi 500 g' }), B = mon('NVLT90022', 'Dầu bắp mẫu, Corn oil', 3, 'Chai', 50000), C = mon('CCDC90023', 'Thùng carton mẫu 40 x 30 x 30 cm', 40, 'Cái', 9000, { link: LINK, dan: 'loại dày 5 lớp' });
var DON = { message: { name: 'DMH-MAU-030', ncc: 'Shopee', ten_ncc: 'Shopee', ngay: '2026-11-20', hen: '2026-11-21', da_nhan: 0, da_hoa_don: 0, con_nhan: 45, so_mon_con: 3, docstatus: 1, nhom: 'cho_nhan', tre_ngay: 0,
  mon: [[A, K1], [C, K1], [B, K2]].map(function (x, i) { return { dong: 'd' + i, ma: x[0].ma, ten: x[0].ten, sl: x[0].sl, dvt: x[0].dvt, gia: x[0].gia, tien: x[0].sl * x[0].gia, da_nhan: 0, con_lai: x[0].sl, thue: '', kho: x[1] }; }),
  tong_hang: 1110000, thue: 0, tong: 1110000, thue_dong: { chon: '', nhan: '', tien: 0, phi: 0, thieu: 0, gom: 0 }, ho_so: [], lich_su_nhan: [], phieu_nhap: [], hoa_don: [], gui_thu: {},
  dat_san: { hoa_don: { ten: 'Công ty TNHH Mẫu', mst: '0000000001', dia_chi: '9 Đường Mẫu, Phường Mẫu, TP. Mẫu', email: 'hoadon@example.com' },
    nhom: [{ kho: K1, dia_chi: '1 Đường Mẫu, Phường Mẫu, TP. Mẫu', nguoi_nhan: 'Người Mẫu (Thủ kho) · 0900 000 000', mon: [A, C] }, { kho: K2, dia_chi: '', nguoi_nhan: '', mon: [B] }] } } };
var DS = { message: { don: [{ name: 'DMH-MAU-030', supplier_name: 'Shopee', supplier: 'Shopee', ngay: '2026-11-20', hen: '2026-11-21', nhom: 'cho_nhan', con_nhan: 45, so_mon_con: 3, grand_total: 1110000, per_received: 0, kho: [K1, K2] }], nhom: [{ k: 'cho_nhan', ten: 'Chờ giao', ic: '🚚' }], dem: { cho_nhan: 1 }, tong_tien: 1110000, tong_dong: 1 } };
function m(ten, fn) {
  return { ten: ten, cho: '.gwrap', du_lieu: { 'vagabond.atelier.cua_toi': { message: { duoc_tao: 0 } }, 'vagabond.mua_hang.ds_po': DS, 'vagabond.mua_hang.xem_po': DON, 'vagabond.dat_san.luu_link': { exc: 'x' } },
    mo: async function (t) { await t.waitForTimeout(500); await t.click('.gt[data-nhom="TM"]'); await t.waitForSelector('[data-go="PO"]'); await t.click('[data-go="PO"]'); await t.waitForSelector('[data-po]'); await t.click('[data-po]'); await t.waitForSelector('[data-dsahd]'); await fn(t); await t.waitForTimeout(500); } };
}
function toi(t, s) { return t.evaluate(function (x) { document.querySelector(x).scrollIntoView({ block: 'center' }); }, s); }
module.exports = [
  m('1-dau-don', async function () {}),
  m('2-hoa-don', async function (t) { await toi(t, '[data-dsahd]'); }),
  m('3-kho-1', async function (t) { await toi(t, '[data-dsalink="0-0"]'); }),
  m('4-kho-2', async function (t) { await toi(t, '[data-dsalink="1-0"]'); }),
  m('5-dan-link', async function (t) { await t.click('[data-dsalink="1-0"]'); })
];
