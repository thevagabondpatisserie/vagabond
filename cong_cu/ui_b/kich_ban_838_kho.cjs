/* v838 nhận gộp theo nhà cung cấp, phiếu điều chuyển điền nhanh. Chụp ĐÚNG
 * app_bep.js, máy chủ giả, dữ liệu bịa cùng dạng.
 *   node cong_cu/ui_b/chup.cjs --kich-ban cong_cu/ui_b/kich_ban_838_kho.cjs --che-do bat --khung 390x844 */
'use strict';
/* chup.cjs giữ đồng hồ trang ở 20/11/2026 09:30, ngày phiếu tính lùi từ đó. */
function ngay(lui) { var d = new Date(Date.parse('2026-11-20T00:00:00Z') - lui * 864e5); return d.toISOString().slice(0, 10); }
var KHO = [
  { name: 'Kho tổng 307 - TV', warehouse_name: 'Kho tổng 307' },
  { name: 'Pastry - Nguyên liệu - TV', warehouse_name: 'Pastry - Nguyên liệu' },
  { name: 'Baker - Thành phẩm - TV', warehouse_name: 'Baker - Thành phẩm' },
  { name: 'Kho D1 - TV', warehouse_name: 'Kho D1' }
];
var PR = [
  ['PNK-26-12-0901', 'Công ty Sữa Mẫu A', 0, [['NVLT00104', 'Kem whipping 35%', 'Lít', 12]]],
  ['PNK-26-12-0902', 'Công ty Sữa Mẫu A', 1, [['NVLT00108', 'Sữa tươi không đường', 'Lít', 24], ['NVLT00110', 'Phô mai kem', 'Kg', 5]]],
  ['PNK-26-11-0815', 'Công ty Sữa Mẫu A', 18, [['NVLT00101', 'Bơ lạt 82%', 'Kg', 10]]],
  ['PNK-26-12-0904', 'Nhà phân phối Bột Mẫu B', 0, [['NVLT00102', 'Bột mì T45', 'Kg', 50]]],
  ['PNK-26-12-0906', 'Hộ kinh doanh Trái cây Mẫu C', 2, [['NVLT00111', 'Dâu tây', 'Kg', 3]]],
  ['PNK-26-11-0790', 'Bao bì Mẫu D', 25, [['CCDC00031', 'Hộp bánh 20cm', 'Cái', 200]]]
];
function docPr(x) {
  return { doctype: 'Purchase Receipt', name: x[0], docstatus: 0, supplier: x[1], supplier_name: x[1], posting_date: ngay(x[2]), modified: '2026-12-16 08:00:00',
    items: x[3].map(function (d, i) { return { name: x[0] + '-' + i, item_code: d[0], item_name: d[1], uom: d[2], qty: d[3], rate: 1000, warehouse: 'Kho tổng 307 - TV' }; }) };
}
function dlNhap() {
  return {
    'vagabond.nhan_hang.danh_sach': { message: { don: [] } },
    'frappe.client.get': function (t) { var x = PR.filter(function (p) { return p[0] === t.name; })[0]; return { message: x ? docPr(x) : {} }; },
    'frappe.client.get_list': function (t) {
      var f = typeof t.filters === 'string' ? JSON.parse(t.filters) : (t.filters || {});
      if (t.doctype === 'Purchase Receipt') {
        if (f.docstatus !== 0) return { message: [] };
        return { message: PR.map(function (x) { return { name: x[0], supplier: x[1], supplier_name: x[1], posting_date: ngay(x[2]), set_warehouse: 'Kho tổng 307 - TV' }; }) };
      }
      if (t.doctype === 'Purchase Receipt Item') {
        var r = []; PR.forEach(function (x) { x[3].forEach(function () { r.push({ parent: x[0], qty: 1, warehouse: 'Kho tổng 307 - TV' }); }); });
        return { message: r };
      }
      return { message: [] };
    }
  };
}
var BANH = [['TP00012', 'Croissant bơ', 'Cái', 60, 36], ['TP00015', 'Pain au chocolat', 'Cái', 40, 24], ['TP00021', 'Bánh mì baguette', 'Ổ', 30, 18], ['TP00033', 'Tart chanh', 'Cái', 0, 6]];
function dlChuyen() {
  return {
    'vagabond.xuat_kho.khoi_dong': { message: { kho: KHO } },
    'vagabond.xuat_kho.yeu_cau_cho_chuyen': { message: [] },
    'vagabond.chuyen_nhanh.goi_y': { message: { yc_hom_nay: 2, yc_mai: 1, hay_chuyen: 6 } },
    'vagabond.chuyen_nhanh.dien_yeu_cau': { message: { phieu: ['MAT-MR-2026-01201', 'MAT-MR-2026-01207'], ngay: [],
      dong: BANH.filter(function (b) { return b[3] > 0; }).map(function (b) { return { ma: b[0], ten: b[1], dvt: b[2], ton: b[3], xin: b[4], sl: b[4], anh: '' }; }),
      bo: [{ ma: 'TP00033', ten: 'Tart chanh' }] } },
    'vagabond.chuyen_nhanh.dien_hay_chuyen': { message: { dong: [] } },
    'frappe.client.get_list': { message: [] }
  };
}
async function moLap(t) {
  await t.evaluate(function () { localStorage.setItem('vgbKhoXuat', 'Baker - Thành phẩm - TV'); localStorage.setItem('vgbKhoNhanCk', 'Kho D1 - TV'); });
  await t.click('.gt[data-nhom="XK"]'); await t.waitForSelector('[data-go="XKD"]'); await t.click('[data-go="XKD"]');
  await t.waitForSelector('.fab', { timeout: 10000 }); await t.click('.fab');
  await t.waitForSelector('#ckdnyc', { timeout: 10000 }); await t.waitForTimeout(400);
}
async function moNhap(t) {
  await t.click('.gt[data-nhom="NK"]'); await t.waitForSelector('[data-go="RCV"]'); await t.click('[data-go="RCV"]'); await t.waitForSelector('[data-g]', { timeout: 10000 }); await t.waitForTimeout(400);
}
module.exports = [
  { ten: 'kho838-cho-nhan-gom', cho: '.gwrap', du_lieu: dlNhap(), mo: moNhap },
  { ten: 'kho838-nhan-gop', cho: '.gwrap', du_lieu: dlNhap(), mo: async function (t) {
      await moNhap(t); await t.click('[data-g]'); await t.waitForSelector('[data-tat]', { timeout: 10000 }); await t.waitForTimeout(400); } },
  { ten: 'kho838-nhan-gop-duoi', cho: '.gwrap', du_lieu: dlNhap(), mo: async function (t) {
      await moNhap(t); await t.click('[data-g]'); await t.waitForSelector('[data-tat]', { timeout: 10000 });
      await t.evaluate(function () { var e = document.querySelectorAll('[data-tat]'); e[e.length - 1].scrollIntoView({ block: 'center' }); }); await t.waitForTimeout(400); } },
  { ten: 'kho838-chuyen-lap', cho: '.gwrap', du_lieu: dlChuyen(), mo: moLap },
  { ten: 'kho838-chuyen-da-dien', cho: '.gwrap', du_lieu: dlChuyen(), mo: async function (t) {
      await moLap(t); await t.click('#ckdnyc'); await t.waitForTimeout(800);
      await t.evaluate(function () { var e = document.querySelector('#ckgioO'); if (e) e.scrollIntoView({ block: 'start' }); }); await t.waitForTimeout(300); } }
];
