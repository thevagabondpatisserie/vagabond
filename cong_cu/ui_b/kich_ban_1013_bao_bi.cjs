/* v1013: bao bì theo mùa. Chạy đúng app_bep.js với máy chủ giả, mọi tên và số là dữ liệu giả.
 *   node cong_cu/ui_b/chup.cjs --kich-ban cong_cu/ui_b/kich_ban_1013_bao_bi.cjs --che-do bat --khung 390x844 --ra <thư mục> */
'use strict';
var BP = [{ ma: 'Bếp - TV', ten: 'Bếp' }, { ma: 'Kho - TV', ten: 'Kho' }, { ma: 'Sales - TV', ten: 'Sales' }];
var CAI = { nhom: 'Bao bì', phan: ['Hộp lớn', 'Hộp con', 'Đế, khay', 'Túi', 'Thiệp, tem'], dong: ['Thùng riêng', 'Lồng sẵn cả bộ'], bo_phan: BP, bo: ['Hộp quà Tết 2027'] };
var RIENG = 'Đóng thùng riêng, ghi tên hàng và số lượng ngoài thùng.';
var MON = [
  ['BPKG90001', 'Hộp lớn Tết 2027', 500, 18500, 1, 'Sales - TV', 'Hộp lớn', RIENG, 0],
  ['BPKG90002', 'Hộp con Tết 2027', 2000, 4200, 4, 'Bếp - TV', 'Hộp con', RIENG, 3000],
  ['BPKG90003', 'Đế hộp con Tết 2027', 2000, 1100, 4, 'Bếp - TV', 'Đế, khay', '', 0]
];
var VUONG = [{ loai: 'Đóng chung, phải tách', lan: 3, ngay: '2026-09-12', ghi: 'Hộp và đế lồng vào nhau' }];
var GOM = { message: { so_phieu: 1, so_mon: 3, so_dong: 3, bao_bi: { cai: CAI, bo: { 'Hộp quà Tết 2027': MON.map(function (m) { return { ma: m[0], ten: m[1] }; }).concat([{ ma: 'BPKG90004', ten: 'Túi Tết 2027' }, { ma: 'BPKG90005', ten: 'Thiệp Tết 2027' }]) } },
  nhom: [{ ncc: 'NCC-MAU', ten_ncc: 'Công ty Bao bì Mẫu', so_mon: 3, so_phieu: 1, vuong: VUONG,
    mon: MON.map(function (m) { return { ma: m[0], ten: m[1], dvt: 'Cái', xin: m[2], mua: m[2], gia: m[3], ton: 0, cho_ve: 0, thue: 8, ngay_can: '2027-01-10', hang: [], hang_chon: -1,
      dan: m[7], giao: m[5], lam_ngay: 25, it_nhat: m[8], bb: { bo: 'Hộp quà Tết 2027', phan: m[6], so: m[4] },
      phieu: [{ phieu: 'MAT-MR-2026-09001', bo_phan: 'Thu mua', xin: m[2], ngay: '2027-01-10' }] }; }) }] } };
var NHAN = { message: { name: 'DMH-MAU-001', ncc: 'Công ty Bao bì Mẫu', hen: '2026-11-20', tre_ngay: 0, da_nhan_pt: 0, so_mon_con: 3, dot_toi: 1, lich_su: [], dung_sai_thua: 5,
  mon: MON.map(function (m, i) { return { dong: 'd' + i, ma: m[0], ten: m[1], hang: '', dvt: 'Cái', kho: 'Kho tổng 307 - TV', sl_dat: m[2], sl_da_nhan: 0, sl_con: m[2], gia: m[3], giao: BP.filter(function (b) { return b.ma === m[5]; })[0].ten, dan: m[7] }; }) } };
var PNK = { message: { doctype: 'Purchase Receipt', name: 'PNK-MAU-001', modified: 'm', docstatus: 0, supplier_name: 'Công ty Bao bì Mẫu', posting_date: '2026-12-24',
  items: MON.map(function (m, i) { return { name: 'r' + i, item_code: m[0], item_name: m[1], qty: m[2], uom: 'Cái', rate: m[3], warehouse: 'Kho tổng 307 - TV', vgb_giao_cho: m[5], vgb_dan_ncc: m[7] }; }) } };
var DM = { message: { nhom: [{ ten: 'Bao bì', bep: '' }], bao_bi: CAI, loai: [
  { k: 'thanh_pham', ten: 'Thành phẩm', mo: 'Bánh, nước, món bán cho khách.', mua: 0, ban: 1, ton: 1 },
  { k: 'nvl', ten: 'Nguyên vật liệu', mo: 'Bột, bơ, trái cây, bao bì - hàng mua về để làm.', mua: 1, ban: 0, ton: 1 }], ly_do: [], tao_duoc: 1, co_bep: 0, diem_gia: [] } };
var V = { phan: 'Hộp con', bo: 'Hộp quà Tết 2027', so: 4, giu: 'Bếp - TV', dong: 'Thùng riêng', ngay: 25, it_nhat: 3000, tu: 'Hộp con Tết 2026' };
var XEM = { message: { ma: 'BPKG90002', ten: 'Hộp con Tết 2027', dvt: 'Cái', v: V, tu: '', cai: CAI } };
var MUA = { message: { ds: [
  { name: 'MV2', ten_mua: 'Tết 2027', tu_ngay: '2027-01-05', den_ngay: '2027-02-05', so_sp: 6, dang_chay: 0, tinh_trang: 'Chua toi' },
  { name: 'MV1', ten_mua: 'Trung thu 2026', tu_ngay: '2026-08-20', den_ngay: '2026-09-25', so_sp: 8, dang_chay: 0, tinh_trang: 'Da dong' },
  { name: 'MV0', ten_mua: 'Tết 2026', tu_ngay: '2026-01-15', den_ngay: '2026-02-14', so_sp: 8, dang_chay: 0, tinh_trang: 'Da dong' }] } };
var TK = { message: { mua: 'MV1', ten: 'Trung thu 2026', tu: '2026-05-22', den: '2026-09-25', so_bao_bi: 5, dong: [
  { tua: 'Công ty Bao bì Mẫu: đóng chung, phải tách', phu: 'Kho báo 3 lần, gần nhất 12/09/2026. Hộp và đế lồng vào nhau', nhan: 'Đã thành lời dặn', xong: 1 },
  { tua: 'Túi Trung thu 2026 về trễ 4 ngày', phu: 'Đặt trước 18 ngày, thực tế cần 22 ngày', nhan: 'Mùa sau nhắc sớm hơn', xong: 1 },
  { tua: 'Còn dư 320 cái Hộp con Trung thu 2026', phu: 'Đã nhận 2.000 cái', nhan: 'Cần chốt khi họp', xong: 0 }] } };

async function vao(t, dich) {
  await t.click('.gt[data-nhom="TM"]'); await t.waitForSelector('[data-go="GOMMUA"]');
  await t.evaluate(function (k) { document.querySelector('[data-go="GOMMUA"]').setAttribute('data-go', k); }, dich);
  await t.click('[data-go="' + dich + '"]'); await t.waitForTimeout(900);
}
function toi(t, sel) { return t.evaluate(function (s) { document.querySelector(s).scrollIntoView({ block: 'start' }); }, sel); }
function m(ten, dl, dich, fn) { return { ten: ten, cho: '.gwrap', du_lieu: Object.assign({ 'vagabond.atelier.cua_toi': { message: { duoc_tao: 0 } } }, dl), mo: async function (t) { await t.waitForTimeout(500); await vao(t, dich); await fn(t); await t.waitForTimeout(500); } }; }
var DLDM = { 'vagabond.danh_muc.cai_dat': DM, 'vagabond.danh_muc.xem_truoc': { message: { bao_bi: V } }, 'vagabond.danh_muc.gan_day': { message: { mon: [{ name: 'BPKG90002', item_name: 'Hộp con Tết 2027', item_group: 'Bao bì', disabled: 0, standard_rate: 0, day_duoc: 0, web: '' }] } }, 'vagabond.bao_bi.xem': XEM };
var DLNHAN = { 'vagabond.nhan_hang.chi_tiet': NHAN, 'vagabond.nhan_hang.danh_sach': { message: { don: [{ name: 'DMH-MAU-001', ncc: 'Công ty Bao bì Mẫu', ngay: '2026-11-18', hen: '2026-11-20', tre_ngay: 0, da_nhan_pt: 0, so_mon_con: 3, so_mon: 3, so_dot: 0 }] } }, 'frappe.client.get_list': { message: [{ name: 'PNK-MAU-001', supplier: 'NCC-MAU', supplier_name: 'Công ty Bao bì Mẫu', posting_date: '2026-12-24', docstatus: 0, parent: 'PNK-MAU-001', item_code: 'BPKG90001', warehouse: 'Kho tổng 307 - TV' }] }, 'frappe.client.get': PNK };
async function moNhan(t) {
  await t.evaluate(function () { document.querySelector('[data-tb="po"]').click(); }); await t.waitForTimeout(700);
  await t.evaluate(function () { document.querySelector('[data-po]').click(); }); await t.waitForSelector('#nhpSub', { timeout: 6000 });
}

module.exports = [
  m('1-ma-moi', DLDM, 'CDSP', async function (t) {
    await t.click('[data-dmloai="nvl"]'); await t.waitForTimeout(400);
    await t.selectOption('#dmNhom', 'Bao bì', { force: true }); await t.fill('#dmTen', 'Hộp con Tết 2027');
    await t.waitForTimeout(900); await toi(t, '#dmBb');
  }),
  m('2-ma-cu', DLDM, 'CDSP', async function (t) {
    await t.fill('#dmTimMa', 'hộp con'); await t.waitForSelector('[data-dmbb]'); await t.click('[data-dmbb]');
  }),
  m('3-gom', { 'vagabond.gom_mua.ds': GOM }, 'GOMMUA', async function () {}),
  m('4-gom-mon', { 'vagabond.gom_mua.ds': GOM }, 'GOMMUA', async function (t) { await toi(t, '[data-gmnhom]'); }),
  m('5-gom-dan', { 'vagabond.gom_mua.ds': GOM }, 'GOMMUA', async function (t) { await t.click('[data-gmdan="BPKG90003"]'); }),
  m('6-nhan-mon', DLNHAN, 'RCV', moNhan),
  m('7-nhan-vuong', DLNHAN, 'RCV', async function (t) {
    await moNhan(t); await t.click('[data-nhkv="Đóng chung, phải tách"]'); await t.fill('#nhkVuongGhi', 'Hộp con và đế lồng vào nhau');
    await t.evaluate('document.getElementById("nhkVuong").scrollIntoView({ block: "center" }); 0');
  }),
  m('8-phieu-nhap', DLNHAN, 'RCV', async function (t) {
    await t.click('[data-g]'); await t.waitForSelector('#rcvSub', { timeout: 6000 });
  }),
  m('9-tong-ket', { 'vagabond.mua_vu.danh_sach': MUA, 'vagabond.bao_bi.tong_ket': TK }, 'KBM', async function (t) { await t.waitForSelector('#mvTk .st'); await toi(t, '#mvTk'); })
];
