/* v1240: hộp, cup bánh mùa nên đặt bao nhiêu. Chạy đúng app_bep.js với máy chủ giả, mọi tên và số là dữ liệu giả.
 *   node cong_cu/ui_b/chup.cjs --kich-ban cong_cu/ui_b/kich_ban_1240_nen_dat.cjs --che-do bat --khung 390x844 --ra <thư mục> */
'use strict';
var NCC = 'Công ty Bao bì Mẫu', KHO = 'Kho mẫu quận 1', LON = 'Hộp Panettone mẫu cỡ lớn', NHO = 'Hộp Panettone mẫu cỡ nhỏ';
var CAI = { nhom: 'Bao bì', phan: ['Hộp lớn', 'Hộp con', 'Đế, khay', 'Túi', 'Thiệp, tem'], dong: ['Thùng riêng', 'Lồng sẵn cả bộ'], bo_phan: [{ ma: 'Bếp mẫu - TV', ten: 'Bếp mẫu' }], bo: ['Hộp Giáng sinh mẫu'],
  banh: [{ ma: 'B1', ten: 'Panettone mẫu cỡ lớn' }, { ma: 'B2', ten: 'Panettone mẫu cỡ nhỏ' }] };
var GL = 'Còn cần 60 cái tới 31/12, đang có 40 (đếm 09:10 19/11).', GN = 'Còn cần 90 cái tới 31/12, đang có 110 (đếm 09:10 19/11).';
function mon(ma, ten, xin, nd, bb, them) { return Object.assign({ ma: ma, ten: ten, dvt: 'Cái', xin: xin, mua: xin, gia: 21000, ton: 30, cho_ve: 0, thue: 8, ngay_can: '2026-12-08', hang: [], hang_chon: -1, dan: '', giao: '', lam_ngay: 12, it_nhat: 0, bb: bb, nen_dat: nd,
  phieu: [{ phieu: 'MAT-MR-2026-0901' + ma.slice(1), dong: 'd' + ma, bo_phan: 'Kho mẫu', xin: xin, ngay: '2026-12-08', kho: KHO }] }, them); }
function nen(so, giai) { return { chua_biet: 0, nen: so, it_nhat: 0, giai: giai }; }
var BB = { phan: 'Hộp lớn', bo: '', so: 0 };
var DEU = [
  mon('H5', 'Bơ lạt mẫu', 25000, { chua_biet: 0, nen: 10000, muc: 15000, it_nhat: 0, giai: 'Kho tổng còn 6 kg, đang về 5 kg: đủ khoảng 7 ngày. Mỗi ngày dùng 1,5 kg, đặt 5 ngày thì về.' }, null, { dvt: 'Gram', gia: 210, lam_ngay: 0 }),
  mon('H6', 'Bột mì mẫu số 11', 50000, { chua_biet: 0, nen: 50000, muc: 75000, it_nhat: 0, giai: 'Kho tổng còn 12 kg, bộ phận đang xin 4 kg: đủ khoảng 1 ngày. Mỗi ngày dùng 6,5 kg, đặt 2 ngày thì về.' }, null, { dvt: 'Gram', gia: 28, lam_ngay: 0 }),
  mon('H7', 'Màng bọc thực phẩm mẫu', 12, { chua_biet: 0, nen: 0, muc: 4, it_nhat: 0, giai: 'Kho tổng còn 20 cuộn: đủ khoảng 40 ngày. Mỗi ngày dùng 0,5 cuộn, đặt 3 ngày thì về.' }, null, { dvt: 'Cuộn', gia: 65000, lam_ngay: 0 })];
var GOM = { message: { so_phieu: 4, so_mon: 4, so_dong: 4, bao_bi: { cai: CAI, bo: {} }, nhom: [{ ncc: 'NCC-DEU', ten_ncc: 'Công ty Nguyên liệu Mẫu', so_mon: 3, so_phieu: 3, vuong: [], mon: DEU }, { ncc: 'NCC-MAU', ten_ncc: NCC, so_mon: 4, so_phieu: 4, vuong: [], mon: [
  mon('H1', LON, 78, nen(20, GL), BB), mon('H2', NHO, 50, nen(0, GN), BB),
  mon('H3', 'Cup giấy mẫu Giáng sinh', 100, { chua_biet: 1 }, { phan: '', bo: '', so: 0 }, { gia: 1200 }), mon('H4', 'Túi giấy kraft mẫu', 200, { chua_biet: 3 }, null, { ton: 0, gia: 3500, lam_ngay: 0 })] }] } };
var VUOT = { message: { vuot: [{ ma: 'H5', ten: 'Bơ lạt mẫu', dvt: 'Gram', dat: 25000, nen: 10000, giai: DEU[0].nen_dat.giai }, { ma: 'H1', ten: LON, dvt: 'Cái', dat: 78, nen: 20, giai: GL }, { ma: 'H2', ten: NHO, dvt: 'Cái', dat: 50, nen: 0, giai: GN }],
  ly_do: [{ k: 'Có đơn lớn sắp tới', mo_ta: 'Đơn công ty hoặc sự kiện chưa lên hệ thống' }, { k: 'Nhà cung cấp có số đặt tối thiểu', mo_ta: 'Đặt ít hơn thì không nhận hoặc giá cao' }, { k: 'Mua trữ, giá đang tốt', mo_ta: 'Sắp tăng giá, sắp nghỉ lễ hoặc hàng khó mua' }, { k: 'Hàng đang có bị hỏng, sai mẫu', mo_ta: 'Có trong kho nhưng không dùng được' }, { k: 'Để dành mùa sau', mo_ta: 'Mẫu không ghi năm, dùng lại được' }, { k: 'Khác', mo_ta: 'Tự ghi lý do' }] } };
var XEM = { message: { ma: 'H3', ten: 'Cup giấy mẫu Giáng sinh', dvt: 'Cái', v: { phan: '', bo: '', so: 0, giu: '', dong: '', ngay: 12, it_nhat: 0, banh: 'B1' }, ten_banh: { B1: 'Panettone mẫu cỡ lớn' }, tu: '', cai: CAI } };
var DEM = { message: { doctype: 'Phieu Kiem Ke', name: 'KK-26-90001', kho: KHO, ngay_kiem: '2026-11-20', pham_vi: 'Tất cả', trang_thai: 'Đang kiểm', dem_mu: 1, dem_bao_bi: 1, items: [
  { name: 'd1', item_code: 'H1', item_name: LON, dvt: 'Cái', so_luong: 34, vgb_tren_banh: 6, da_dem: 1 }, { name: 'd2', item_code: 'H2', item_name: NHO, dvt: 'Cái', so_luong: 0, da_dem: 0 }] } };
var DS = { message: { don: [{ name: 'DMH-MAU-021', supplier_name: NCC, supplier: 'NCC-MAU', ngay: '2026-11-20', hen: '2026-12-08', nhom: 'cho_nhan', con_nhan: 78, so_mon_con: 1, grand_total: 1769040, per_received: 0, kho: [KHO] }],
  nhom: [{ k: 'cho_nhan', ten: 'Chờ giao', ic: '🚚' }], dem: { cho_nhan: 1 }, tong_tien: 1769040, tong_dong: 1 } };
var DON = { message: { name: 'DMH-MAU-021', ncc: 'NCC-MAU', ten_ncc: NCC, ngay: '2026-11-20', hen: '2026-12-08', da_nhan: 0, da_hoa_don: 0, con_nhan: 78, so_mon_con: 1, docstatus: 1, nhom: 'cho_nhan', tre_ngay: 0,
  vuot: { ly_do: 'Nhà cung cấp có số đặt tối thiểu', ai: 'Nhân viên Mẫu' },
  mon: [{ dong: 'd1', ma: 'H1', ten: LON, sl: 78, dvt: 'Cái', gia: 21000, tien: 1638000, da_nhan: 0, con_lai: 78, thue: '', kho: KHO, nen_vi: 'Hệ thống tính nên đặt 20. ' + GL }],
  tong_hang: 1638000, thue: 131040, tong: 1769040, thue_dong: { chon: '8%', nhan: '8%', tien: 131040, phi: 0, thieu: 0, gom: 0 }, ho_so: [], lich_su_nhan: [], phieu_nhap: [], hoa_don: [], gui_thu: {} } };

function m(ten, nhom, dich, fn) {
  return { ten: ten, cho: '.gwrap', du_lieu: { 'vagabond.atelier.cua_toi': { message: { duoc_tao: 0 } }, 'vagabond.gom_mua.ds': GOM, 'vagabond.nen_dat.xem': VUOT, 'vagabond.bao_bi.xem': XEM, 'vagabond.mua_hang.ds_po': DS, 'vagabond.mua_hang.xem_po': DON,
      'vagabond.kiem_ke.ds_dem_hom_nay': { message: { kho: [{ kho: KHO, ten: KHO, phieu: 'KK-26-90001', trang_thai: 'Đang kiểm', so_mon: 2, da_dem: 1 }] } }, 'vagabond.kiem_ke.mo_phieu_hom_nay': { message: { ok: 1, name: 'KK-26-90001' } }, 'vagabond.kiem_ke.mo_phieu': DEM,
      'frappe.client.get_list': function (t) { return { message: t && t.doctype === 'Item' ? [{ name: 'H1', item_name: LON }, { name: 'H2', item_name: NHO }] : [] }; } },
    mo: async function (t) { await t.waitForTimeout(500); await t.click('.gt[data-nhom="' + nhom + '"]'); await t.waitForSelector('[data-go="' + dich + '"]'); await t.click('[data-go="' + dich + '"]'); await t.waitForTimeout(700); await fn(t); await t.waitForTimeout(500); } };
}
function toi(t, s) { return t.evaluate(function (x) { document.querySelector(x).scrollIntoView({ block: 'start' }); }, s); }
module.exports = [
  m('1-gom', 'TM', 'GOMMUA', async function (t) { await toi(t, '[data-gmnhom]'); }),
  m('1c-mua', 'TM', 'GOMMUA', async function (t) { await toi(t, '[data-gmmon="H1"]'); }),
  m('1b-gom-duoi', 'TM', 'GOMMUA', async function (t) { await toi(t, '[data-gmmon="H3"]'); }),
  m('2-ly-do', 'TM', 'GOMMUA', async function (t) { await t.click('[data-gmchot]'); await t.waitForTimeout(400); await t.getByText('Chốt đơn', { exact: true }).last().click(); await t.waitForTimeout(500); }),
  m('3-chon-banh', 'TM', 'GOMMUA', async function (t) { await t.click('[data-gmbb="H3"]'); await t.waitForSelector('[data-bbchon="banh"]'); }),
  m('4-dem', 'KK', 'KK', async function (t) { await t.waitForSelector('[data-dh]'); await t.click('[data-dh]'); await t.waitForSelector('[data-kktb]'); }),
  m('4b-dem-duoi', 'KK', 'KK', async function (t) { await t.waitForSelector('[data-dh]'); await t.click('[data-dh]'); await t.waitForSelector('[data-kktb]'); await t.evaluate(function () { document.querySelector('[data-kktb]').scrollIntoView({ block: 'center' }); }); }),
  m('5-don-mua', 'TM', 'PO', async function (t) { await t.click('[data-po]'); await t.waitForTimeout(500); await t.evaluate(function () { window.scrollTo(0, 260); }); })
];
