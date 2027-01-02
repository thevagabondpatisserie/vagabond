/* v1272: bill quầy, nút In phiếu làm món khi món đã ra phiếu, khi có món gọi thêm, khi mất mạng.
 * ĐÚNG app_bep.js, máy chủ giả, tên và mã bịa. Tờ phiếu chụp thêm vào $ANH_PHIEU nếu có.
 *   node cong_cu/ui_b/chup.cjs --kich-ban cong_cu/ui_b/kich_ban_1272_phieu_mon.cjs --che-do bat --khung 390x844 --ra /tmp/anh1272
 */
'use strict';
var CFG = { message: { quay: [{ ma: 'TCV', ten: 'Trần Cao Vân', ten_ngan: 'TCV', tai_cho: 'Tại chỗ', mang_ve: 'Mang về' }],
  nguon: [{ v: 'Tại chỗ', pt: ['Tiền mặt'] }, { v: 'QR tại bàn', pt: ['Tiền mặt'] }], pt: [{ v: 'Tiền mặt', ten: 'Tiền mặt' }], tien_to: { TCV: 'TCV' } } };
function b(so, ban, ten, gio, tien, them) {
  return Object.assign({ name: 'HD-MAU-' + so, docstatus: 0, vgb_tam_tinh: 1, vgb_huy: 0, vgb_so_ban: ban, customer: 'KL90000' + so, customer_name: ten, ten_tren_don: ten,
    creation: '2026-12-27 ' + gio + ':00', posting_date: '2026-12-27', grand_total: tien, custom_nguon: 'QR tại bàn', vgb_quay: 'TCV' }, them || {});
}
var DS = { message: { bill: [b(1, '8', 'Khách Mẫu Một', '18:02', 260000), b(2, '5', 'Khách bàn 5', '18:05', 145000), b(3, '', 'Khách Mẫu Có Tên Rất Dài Để Thử Cắt Chữ', '18:20', 1250000, { custom_nguon: 'Tại chỗ' }),
  b(4, '2', 'Khách bàn 2', '17:58', 90000), b(5, '11', 'Khách Mẫu Ba', '18:31', 310000), b(6, '', '', '12:10', 200000, { vgb_tam_tinh: 0 })],
tam_cu: [b(7, '', 'Khách Mẫu Hai', '21:40', 85000, { posting_date: '2026-12-26', creation: '2026-12-26 21:40:00' })] } };
function bill(them) {
  return { message: Object.assign({ doctype: 'Sales Invoice', items: [{ name: 'a', item_code: 'TPM-90001', item_name: 'Bánh mẫu dâu', qty: 2, rate: 90000, amount: 180000 }, { name: 'b', item_code: 'NUTR90002', item_name: 'Trà mẫu', description: 'Trà mẫu\n[Ít đá, 50% đường]', qty: 2, rate: 40000, amount: 80000 }, { name: 'c', item_code: 'NUCF90003', item_name: 'Cà phê mẫu', qty: 2, rate: 60000, amount: 120000 }, { name: 'k', item_code: 'KEM90004', item_name: 'Kem mẫu', item_group: 'Ice Cream - Kem', qty: 1, rate: 50000, amount: 50000 }],
    discount_amount: 0, vgb_giam_diem: 0, net_total: 260000 }, b(1, '8', 'Khách Mẫu Một', '18:02', 260000), them || {}) };
}
var MOI = { item_code: 'NUCF90003', ten: 'Cà phê mẫu', nhom: 'Cà phê', qty: 1, tc: ['Không đá'], gc: '', combo: '' };
function man(ten, lay, sau) {
  return { ten: ten, cho: '.gwrap', du_lieu: { 'vagabond.ca_quay.tinh_trang': { message: { dang_mo: null } }, 'vagabond.ban_hang.cau_hinh_ban_hang': CFG, 'vagabond.ban_hang.pos_ds_bill': DS,
    'frappe.client.get': bill(), 'vagabond.phieu_mon.lay': { message: lay }, 'vagabond.phieu_mon.tinh_trang': { message: { b: 2, c: 1, k: 1 } } },
  mo: async function (t) {
    await t.click('.gt[data-nhom="TN"]'); await t.waitForSelector('[data-go="POS"]'); await t.click('[data-go="POS"]'); await t.waitForTimeout(500);
    if (!(await t.$('#posSdt'))) await t.click('text=Trần Cao Vân');
    await t.waitForSelector('[data-tam]', { timeout: 8000 });
    await t.click('[data-tam="HD-MAU-1"]'); await t.waitForSelector('#pbPhieuMon'); await t.waitForTimeout(400);
    await sau(t, ten);
    await t.waitForTimeout(400);
  }, kiem: async function (t) {
    return t.evaluate(function () {
      var loi = [];
      if (document.documentElement.scrollWidth > innerWidth) loi.push('tràn ngang');
      document.querySelectorAll('#pbPhieuMon,.sheet button').forEach(function (o) { var r = o.getBoundingClientRect(); if (r.height && r.height < 43.5) loi.push(o.textContent.slice(0, 20) + ' cao ' + r.height); });
      return loi;
    });
  } };
}
async function bam(t, ten) {
  var to = t.context().waitForEvent('page', { timeout: 6000 }).catch(function () { return null; });
  await t.click('#pbPhieuMon'); var p = await to; await t.waitForTimeout(900);
  if (p && !p.isClosed() && process.env.ANH_PHIEU) await p.addStyleTag({ content: "body{margin:12px!important}" }), await p.screenshot({ path: process.env.ANH_PHIEU + '/' + ten + '.png' });
}
module.exports = [
  man('1272-0-chip', { mon: [] }, async function (t) { await t.waitForSelector('[data-pmdong] span'); }),
  man('1272-1-da-ra-phieu', { mon: [], da_co: 1, luc: '09:15', huy: 0, lo: '' }, bam),
  man('1272-2-goi-them', { mon: [MOI], da_co: 1, luc: '09:15', huy: 0, lo: 'MAU' }, bam)
];
