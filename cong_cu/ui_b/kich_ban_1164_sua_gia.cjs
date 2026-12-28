/* v1164: sửa giá, tên hàng ở Gom yêu cầu mua và chi tiết đơn mua. Chạy đúng app_bep.js với máy chủ giả, mọi tên và số là dữ liệu giả.
 *   node cong_cu/ui_b/chup.cjs --kich-ban cong_cu/ui_b/kich_ban_1164_sua_gia.cjs --che-do bat --khung 390x844 --ra <thư mục> */
'use strict';
var NCC = 'Công ty Trà Mẫu', K = 'Kho mẫu quận 1', F = 'Bột trà xanh mẫu Nhật Bản F50', X = 'Bột trà xanh mẫu Nhật Bản MOK4';
function o(ten, gia, khac) { return { ten: ten, ncc: 'NCC-MAU', ten_ncc: NCC, dvt: 'Kg', he_so: 1000, gia: gia, ngay: '2026-11-10', khac_hang: khac, da_chot: null }; }
function mon(ma, ten, gia, hang, chon) { return { ma: ma, ten: ten, dvt: 'Gram', xin: 2000, mua: 2000, gia: gia, dv_gia: { dvt: 'Kg', he_so: 1000 }, ton: 0, cho_ve: 0, thue: 8, ngay_can: '2026-11-21', hang: hang, hang_chon: chon, phieu: [{ phieu: 'MAT-MR-2026-09001', dong: 'd' + ma, bo_phan: 'Bếp mẫu', xin: 2000, ngay: '2026-11-21', kho: K }] }; }
var GOM = { message: { so_phieu: 1, so_mon: 3, so_dong: 3, nhom: [{ ncc: 'NCC-MAU', ten_ncc: NCC, so_mon: 3, so_phieu: 1, mon: [
  mon('NVLT90058', 'Bột trà mẫu F50', 0, [o(X, 2000, 1)], -1), mon('NVLT90059', 'Bột trà mẫu F50, loại hai tên', 1500, [o(F, 1500, 0), o(X, 2000, 1)], 0), mon('NVLT90060', 'Đường mẫu', 25, [], -1)] }] } };
var DS = { message: { don: [{ name: 'DMH-MAU-031', supplier_name: NCC, supplier: 'NCC-MAU', ngay: '2026-11-20', hen: '2026-11-21', nhom: 'cho_nhan', con_nhan: 2, so_mon_con: 1, grand_total: 4320000, per_received: 0, kho: [K] }], nhom: [{ k: 'cho_nhan', ten: 'Chờ giao', ic: '🚚' }], dem: { cho_nhan: 1 }, tong_tien: 4320000, tong_dong: 1 } };
function xem(khoa) { return { message: { name: 'DMH-MAU-031', ncc: 'NCC-MAU', ten_ncc: NCC, ngay: '2026-11-20', hen: '2026-11-21', da_nhan: 0, da_hoa_don: 0, con_nhan: 2, so_mon_con: 1, docstatus: 1, nhom: 'cho_nhan', tre_ngay: 0, khoa_sua: khoa,
  mon: [{ dong: 'd1', ma: 'NVLT90058', ten: 'Bột trà mẫu F50', hang: X, sl: 2, dvt: 'Kg', gia: 2000000, tien: 4000000, da_nhan: 0, con_lai: 2, thue: '', kho: K }],
  tong_hang: 4000000, thue: 320000, tong: 4320000, thue_dong: { chon: '8%', nhan: '8%', tien: 320000, phi: 0, thieu: 0, gom: 0 }, ho_so: [], lich_su_nhan: [], phieu_nhap: [], hoa_don: [], gui_thu: {} } }; }
var LUA = { message: { hang: [o(F, 1500000, 0), o(X, 2000000, 1)] } };
function m(ten, dl, dich, fn) {
  return { ten: ten, cho: '.gwrap', du_lieu: Object.assign({ 'vagabond.atelier.cua_toi': { message: { duoc_tao: 0 } }, 'vagabond.gom_mua.ds': GOM, 'vagabond.mua_hang.ds_po': DS, 'vagabond.mua_hang.xem_po': xem(''), 'vagabond.sua_don_mua.xem': LUA }, dl),
    mo: async function (t) { await t.waitForTimeout(500); await t.click('.gt[data-nhom="TM"]'); await t.waitForSelector('[data-go="' + dich + '"]'); await t.click('[data-go="' + dich + '"]'); await t.waitForTimeout(700); await fn(t); await t.waitForTimeout(500); } };
}
function toi(t, s) { return t.evaluate(function (x) { document.querySelector(x).scrollIntoView({ block: 'start' }); }, s); }
async function don(t) { await t.click('[data-po]'); await t.waitForTimeout(600); }
module.exports = [
  m('1-gom', {}, 'GOMMUA', async function (t) { await toi(t, '[data-gmnhom]'); }),
  m('2-gom-sua-gia', {}, 'GOMMUA', async function (t) { await t.click('[data-gmgia="NVLT90058"]'); await t.fill('#sgGia', '1500000'); }),
  m('3-gom-da-sua', {}, 'GOMMUA', async function (t) { await t.click('[data-gmgia="NVLT90058"]'); await t.fill('#sgGia', '1500000'); await t.click('[data-sgluu]'); await t.waitForTimeout(400); await toi(t, '[data-gmnhom]'); }),
  m('4-gom-doi', {}, 'GOMMUA', async function (t) { await t.click('[data-gmhang="NVLT90059"]'); }),
  m('5-don', {}, 'PO', don),
  m('6-don-sua', {}, 'PO', async function (t) { await don(t); await t.click('[data-sgdong]'); await t.waitForSelector('#sgGia'); }),
  m('7-don-chon-ten', {}, 'PO', async function (t) { await don(t); await t.click('[data-sgdong]'); await t.waitForSelector('#sgGia'); await t.click('[data-sgten]'); }),
  m('8-don-khoa', { 'vagabond.mua_hang.xem_po': xem('Đơn đã có phiếu nhập PNK-MAU-01 nên không sửa giá, tên hàng ở đây được. Cần đổi thì báo Kế toán.') }, 'PO', don)
];
