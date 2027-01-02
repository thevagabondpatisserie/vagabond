/* v890: giá sỉ ba tầng; v899 thêm Ngừng bán món cho quán. Chụp ĐÚNG app_bep.js, máy chủ giả, dữ liệu bịa cùng dạng (không lấy từ site).
 *   node cong_cu/ui_b/chup.cjs --kich-ban cong_cu/ui_b/kich_ban_890_gia_si.cjs --che-do bat --khung 390x844 --ra /tmp/anh890
 */
'use strict';
var MON = [
  { ma: 'BANU00001', ten: 'Croissant bơ Échiré', nhom: 'Viennoiserie', anh: '', g1: 30000, g2: 28000, g3: 26000, chung: null },
  { ma: 'BANU00002', ten: 'Pain au chocolat', nhom: 'Viennoiserie', anh: '', g1: 34000, g2: 32000, g3: 30000, chung: null },
  { ma: 'BANU00003', ten: 'Pain suisse', nhom: 'Viennoiserie', anh: '', g1: 36000, g2: null, g3: 33000, chung: null },
  { ma: 'BANU00004', ten: 'Tart trứng Bồ Đào Nha', nhom: 'Tart', anh: '', g1: null, g2: null, g3: null, chung: null },
  { ma: 'BANU00005', ten: 'Bánh mì sourdough', nhom: 'Bánh mì', anh: '', g1: 52000, g2: 50000, g3: null, chung: null }
];
var BANG = [
  { name: 'Sỉ chung', kieu: 'Ba mức số lượng', cho_quan_moi: 1, la_muc_san: 0, so_mon: 4, so_quan: 7, tat: 0, ap_tu: '' },
  { name: 'Sỉ thường', kieu: 'Một giá mỗi món', cho_quan_moi: 0, la_muc_san: 0, so_mon: 4, so_quan: 3, tat: 0, ap_tu: '' },
  { name: 'Sỉ lớn', kieu: 'Một giá mỗi món', cho_quan_moi: 0, la_muc_san: 1, so_mon: 4, so_quan: 2, tat: 0, ap_tu: '' }
];
var HD = [
  { name: 'GHD-0001', khach: 'SI00012', ten_khach: 'Café Mẫu Quận 3', mon: 'BANU00002', ten_mon: 'Pain au chocolat', gia: 27000, gia_san: 29000,
    so_hd: 'HĐ 12/2026', tu_ngay: '2026-12-17', den_ngay: '2027-06-30', trang_thai: 'Chờ Kế toán duyệt', luc_gui: '2026-12-17 09:10:00', ten_nguoi_gui: 'Sales Mẫu' },
  { name: 'GHD-0002', khach: 'SI00014', ten_khach: 'Khách sạn Mẫu', mon: 'BANU00001', ten_mon: 'Croissant bơ Échiré', gia: 24500, gia_san: 25000,
    so_hd: '', tu_ngay: '2026-12-18', den_ngay: '', trang_thai: 'Chờ Kế toán duyệt', luc_gui: '2026-12-17 10:40:00', ten_nguoi_gui: 'Sales Mẫu' }
];
var DU = {
  'vagabond.gia_si.ds_bang': { message: { sua: 1, rows: BANG } },
  'vagabond.gia_si.xem_bang': { message: { sua: 1, mon: MON,
    bang: { ten: 'Sỉ chung', kieu: 'Ba mức số lượng', cho_quan_moi: 1, la_muc_san: 0, muc_2: 50, muc_3: 200, ap_tu: '', modified: '2026-12-17 08:00:00', so_quan: 7, bang_moi: 'Sỉ chung' },
    lich_su: [{ luc: '17/12 08:00', ai: 'Giám đốc', mon: 'BANU00001', cu: 31000, moi: 30000 }] } },
  'vagabond.gia_si.ds_hd': { message: { duyet: 1, tong: 2, dem_tt: { 'Chờ Kế toán duyệt': 2 }, dem_kh: { 'Café Mẫu Quận 3': 1, 'Khách sạn Mẫu': 1 },
    trang_thai: ['Chờ Kế toán duyệt', 'Trả lại', 'Đã duyệt'], rows: HD } },
  'vagabond.gia_si.danh_gia_cho': { message: { nguong: 35, dong: {
    'GHD-0001': { muc: 'xem', chu: 'Cần xem', ly_do: 'Giá vốn vượt mức cho phép 35%. Từ 31.500 đ thì đạt.', thue: 10, gia_net: 24545, gia_von: 9940, ty_le: 40.5, lai: 14605, gia_dat: 31500, gia_le: 60000, giam_le: 55, quan_khac: [28000, 30000], so_quan: 3, gia: 27000, ly_do_tra: 'Giá này thấp, thương lượng lại từ 31.500 đ một cái (đã gồm VAT).' },
    'GHD-0002': { muc: 'duyet', chu: 'Nên duyệt', ly_do: 'Giá vốn trong mức cho phép 35%.', thue: 10, gia_net: 22273, gia_von: 6900, ty_le: 31, lai: 15373, gia_dat: 22000, gia_le: 45000, giam_le: 45.6, quan_khac: [], so_quan: 0, gia: 24500, ly_do_tra: '' } } } },
  'vagabond.banh_si.ds_dang_ky': { message: { rows: [], dem: { 'Chờ duyệt': 0 }, trang_thai: ['Chờ duyệt', 'Đã duyệt', 'Từ chối'] } },
  'vagabond.banh_si.ds_khach': { message: { rows: [
    { name: 'SI00012', customer_name: 'Café Mẫu Quận 3', vgb_si_sdt: '0900000012', vgb_si_cuoi_ky: 1, so_mon: 1, bac: 'Sỉ thường' },
    { name: 'SI00013', customer_name: 'Quán Mẫu Mới', vgb_si_sdt: '0900000013', vgb_si_cuoi_ky: 0, so_mon: 0, bac: 'Sỉ chung' }] } },
  'vagabond.banh_si.bang_gia': { message: {
    khach: { name: 'SI00012', customer_name: 'Café Mẫu Quận 3', vgb_si_web: 1, vgb_si_cuoi_ky: 1, vgb_si_sdt: '0900000012' },
    gia: [{ ma: 'BANU00001', ten: 'Croissant bơ Échiré', gia: 26500, anh: '', dvt: 'Cái', nguon: 'hop_dong', muc: [[1, 26500]] },
      { ma: 'BANU00002', ten: 'Pain au chocolat', gia: 31000, anh: '', dvt: 'Cái', nguon: 'bac', muc: [[1, 31000]] },
      { ma: 'BANU00003', ten: 'Pain suisse', gia: 36000, anh: '', dvt: 'Cái', nguon: 'chung', muc: [[1, 36000], [200, 33000]] }],
    goi_y: [], bac: 'Sỉ thường', bang_moi: 'Sỉ chung', san: 'Sỉ lớn', san_mon: { BANU00001: 25000, BANU00002: 29000, BANU00003: 32000 },
    ds_bang: [{ ten: 'Sỉ chung', cho_quan_moi: 1 }, { ten: 'Sỉ thường', cho_quan_moi: 0 }, { ten: 'Sỉ lớn', cho_quan_moi: 0, la_muc_san: 1 }],
    hd: [HD[0]],
    ngung: [{ ma: 'BANU00004', ten: 'Tart trứng Bồ Đào Nha', anh: '', ly_do: 'Quán tự làm tart', nguon: 'Sales bấm Ngừng bán', luc: '2026-12-18 09:00:00' },
      { ma: 'BANU00005', ten: 'Bánh mì sourdough', anh: '', ly_do: '', nguon: 'Chuyển từ nút Thôi bán cũ (trước v890)', luc: '2026-12-05 23:59:59' }] } }
};
async function moThe(t, nhom, key, cho) {
  await t.click('.gt[data-nhom="' + nhom + '"]');
  await t.waitForSelector('[data-go="' + key + '"]');
  await t.click('[data-go="' + key + '"]');
  await t.waitForSelector(cho, { timeout: 10000 });
  await t.waitForTimeout(400);
}
var GIA = async function (t) {
    await moThe(t, 'BH', 'BSIKH', '[data-dscc="tab|kh"]'); await t.click('[data-dscc="tab|kh"]');
    await t.waitForSelector('[data-bsikh="SI00012"]'); await t.click('[data-bsikh="SI00012"]'); await t.waitForSelector('[data-bsibac]'); await t.waitForTimeout(400); };
module.exports = [
  { ten: 'v890-1-bang-gia-si', cho: '.gwrap', du_lieu: DU, mo: function (t) { return moThe(t, 'BH', 'BGSI', '[data-gsgia]'); } },
  { ten: 'v890-2-bang-moi', cho: '.gwrap', du_lieu: DU, mo: async function (t) {
    await moThe(t, 'BH', 'BGSI', '[data-gsgia]'); await t.click('[data-gsmoi]'); await t.waitForSelector('#gsMoiTen'); await t.waitForTimeout(300); } },
  { ten: 'v890-3-gia-khach-si', cho: '.gwrap', du_lieu: DU, mo: async function (t) {
    await moThe(t, 'BH', 'BSIKH', '[data-dscc="tab|kh"]'); await t.click('[data-dscc="tab|kh"]');
    await t.waitForSelector('[data-bsikh="SI00012"]'); await t.click('[data-bsikh="SI00012"]'); await t.waitForSelector('[data-bsibac]'); await t.waitForTimeout(400); } },
  { ten: 'v890-4-sheet-gia-hop-dong', cho: '.gwrap', du_lieu: DU, mo: async function (t) {
    await moThe(t, 'BH', 'BSIKH', '[data-dscc="tab|kh"]'); await t.click('[data-dscc="tab|kh"]');
    await t.waitForSelector('[data-bsikh="SI00012"]'); await t.click('[data-bsikh="SI00012"]'); await t.waitForSelector('[data-bsibac]');
    await t.click('[data-bsigiamon="BANU00003"]'); await t.waitForSelector('#bsiSoHd'); await t.waitForTimeout(300); } },
  { ten: 'v890-5-gia-hd-cho-duyet', cho: '.gwrap', du_lieu: DU, mo: function (t) { return moThe(t, 'KT', 'GHDSI', '[data-ghdok]'); } },
  { ten: 'v1257-2-chi-tiet', cho: '.gwrap', du_lieu: DU, mo: async function (t) {
    await moThe(t, 'KT', 'GHDSI', '[data-ghdok]'); await t.click('[data-ghdct] summary'); await t.waitForTimeout(300); } },
  { ten: 'v1257-1-tra-lai-dien-san', cho: '.gwrap', du_lieu: DU, mo: async function (t) {
    await moThe(t, 'KT', 'GHDSI', '[data-ghdok]'); await t.waitForFunction(function () { return document.querySelector('[data-ghddg]').textContent.indexOf('Cần xem') >= 0; });
    await t.click('[data-ghdtra="GHD-0001"]'); await t.waitForSelector('.sh textarea'); await t.waitForTimeout(300); } },
  { ten: 'v899-1-mon-da-ngung', cho: '.gwrap', du_lieu: DU, mo: async function (t) {
    await GIA(t); await t.evaluate(function () { var e = document.querySelector('[data-bsingungmon]'); if (e) e.scrollIntoView({ block: 'center' }); }); await t.waitForTimeout(300); } },
  { ten: 'v899-2-sheet-ngung-ban', cho: '.gwrap', du_lieu: DU, mo: async function (t) {
    await GIA(t); await t.click('[data-bsigiamon="BANU00001"]'); await t.waitForSelector('[data-bsingung]'); await t.waitForTimeout(300);
    await t.evaluate(function () { var e = document.querySelector('[data-bsingung]'); if (e) e.scrollIntoView({ block: 'center' }); }); await t.waitForTimeout(200); } },
  { ten: 'v899-3-hoi-lai-ngung', cho: '.gwrap', du_lieu: DU, mo: async function (t) {
    await GIA(t); await t.click('[data-bsigiamon="BANU00001"]'); await t.waitForSelector('[data-bsingung]'); await t.click('[data-bsingung]'); await t.waitForSelector('[data-y]'); await t.waitForTimeout(300); } }
];
