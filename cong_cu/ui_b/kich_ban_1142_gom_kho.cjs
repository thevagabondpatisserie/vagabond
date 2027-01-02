/* v1142: Gom yêu cầu mua, mỗi kho nhận một đơn mua. Chạy đúng app_bep.js với máy chủ giả, mọi tên và số là dữ liệu giả.
 *   node cong_cu/ui_b/chup.cjs --kich-ban cong_cu/ui_b/kich_ban_1142_gom_kho.cjs --che-do bat --khung 390x844 --ra <thư mục> */
'use strict';
var K1 = 'Kho mẫu quận 1', K2 = 'Kho tổng mẫu quận 3', NCC = 'Công ty Thực phẩm Mẫu';
function phieu(so, kho, xin) { return { phieu: 'MAT-MR-2026-0900' + so, dong: 'd' + so, bo_phan: kho === K1 ? 'Bếp mẫu' : 'Kho tổng mẫu', xin: xin, ngay: '2026-11-21', kho: kho }; }
function mon(ma, ten, gia, cac) { var t = cac.reduce(function (a, p) { return a + p.xin; }, 0); return { ma: ma, ten: ten, dvt: 'Hộp', xin: t, mua: t, gia: gia, ton: 0, cho_ve: 0, thue: 8, ngay_can: '2026-11-21', hang: [], hang_chon: -1, phieu: cac }; }
var GOM = { message: { so_phieu: 3, so_mon: 2, so_dong: 3, nhom: [{ ncc: 'NCC-MAU', ten_ncc: NCC, so_mon: 2, so_phieu: 3,
  mon: [mon('NVLT90012', 'Kem sữa mẫu 1L', 100000, [phieu(1, K1, 60)]), mon('NVLT90013', 'Sữa tươi mẫu 1L', 40000, [phieu(3, K1, 48), phieu(2, K2, 48)])] }] } };
var CHOT = { message: { ok: 1, don: 'DMH-MAU-021', cac_don: ['DMH-MAU-021', 'DMH-MAU-022'], ghi_chu: 'Đã lập và xác nhận 2 đơn mua.' } };
function don(so, kho, tien) { return { name: 'DMH-MAU-02' + so, supplier_name: NCC, supplier: 'NCC-MAU', ngay: '2026-11-20', hen: '2026-11-21', nhom: 'cho_nhan', con_nhan: 48, so_mon_con: 1, grand_total: tien, per_received: 0, kho: kho }; }
var DS = { message: { don: [don(1, [K1], 8553600), don(2, [K2], 2073600), don(0, [K1, K2, 'Kho mẫu quận 7'], 9900000)], nhom: [{ k: 'cho_nhan', ten: 'Chờ giao', ic: '🚚' }], dem: { cho_nhan: 3 }, tong_tien: 20527200, tong_dong: 3 } };
function xem(cac) { return { message: { name: 'DMH-MAU-020', ncc: 'NCC-MAU', ten_ncc: NCC, ngay: '2026-11-20', hen: '2026-11-21', da_nhan: 0, da_hoa_don: 0, con_nhan: 96, so_mon_con: cac.length, docstatus: 1, nhom: 'cho_nhan', tre_ngay: 0,
  mon: cac.map(function (k, i) { return { dong: 'd' + i, ma: 'NVLT9001' + (i + 2), ten: i ? 'Sữa tươi mẫu 1L' : 'Kem sữa mẫu 1L', sl: 48, dvt: 'Hộp', gia: 40000, tien: 1920000, da_nhan: 0, con_lai: 48, thue: '', kho: k }; }),
  tong_hang: 3840000, thue: 307200, tong: 4147200, thue_dong: { chon: '8%', nhan: '8%', tien: 307200, phi: 0, thieu: 0, gom: 0 }, ho_so: [], lich_su_nhan: [], phieu_nhap: [], hoa_don: [], gui_thu: {} } }; }
function m(ten, dl, dich, fn) {
  return { ten: ten, cho: '.gwrap', du_lieu: Object.assign({ 'vagabond.atelier.cua_toi': { message: { duoc_tao: 0 } }, 'vagabond.gom_mua.ds': GOM, 'vagabond.gom_mua.chot': CHOT, 'vagabond.mua_hang.ds_po': DS }, dl),
    mo: async function (t) { await t.waitForTimeout(500); await t.click('.gt[data-nhom="TM"]'); await t.waitForSelector('[data-go="' + dich + '"]'); await t.click('[data-go="' + dich + '"]'); await t.waitForTimeout(700); await fn(t); await t.waitForTimeout(500); } };
}
function toi(t, s) { return t.evaluate(function (x) { document.querySelector(x).scrollIntoView({ block: 'start' }); }, s); }
async function hoiChot(t) { await t.click('[data-gmchot]'); await t.waitForTimeout(500); }
module.exports = [
  m('1-gom', {}, 'GOMMUA', async function (t) { await toi(t, '[data-gmnhom]'); }),
  m('2-xem-phieu', {}, 'GOMMUA', async function (t) { await t.click('[data-gmmo="NVLT90013"]'); await t.waitForTimeout(300); await toi(t, '[data-gmnhom]'); }),
  m('2b-mua-mot-phan', {}, 'GOMMUA', async function (t) { await t.fill('[data-gmsl="NVLT90013"]', '48'); await t.waitForTimeout(300); await toi(t, '[data-gmnhom]'); }),
  m('3-hoi-chot', {}, 'GOMMUA', hoiChot),
  m('4-chot-xong', {}, 'GOMMUA', async function (t) { await hoiChot(t); await t.getByText('Chốt đơn', { exact: true }).last().click(); await t.waitForSelector('[data-po]'); }),
  m('5-don-mot-kho', { 'vagabond.mua_hang.xem_po': xem([K1]) }, 'PO', async function (t) { await t.click('[data-po]'); }),
  m('6-don-hai-kho', { 'vagabond.mua_hang.xem_po': xem([K1, K2, 'Kho mẫu quận 7', 'Kho mẫu quận 10']) }, 'PO', async function (t) { await t.click('[data-po]'); })
];
