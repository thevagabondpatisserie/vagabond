/* v808 (#761) Cà thẻ tại quầy (POS) cho bill còn nợ: chụp màn bill quầy bằng ĐÚNG
 * app_bep.js với máy chủ giả. Dữ liệu bịa (khách, món, tiền, mã), không lấy từ site thật.
 *
 *   node cong_cu/ui_b/chup.cjs --kich-ban cong_cu/ui_b/kich_ban_806_thu_no_the.cjs --che-do bat \
 *     --khung 390x844,1366x768 --vai quay --ra /tmp/anh806
 */
'use strict';
var BILL = 'HD-GIA-0001';
var HD = { name: BILL, docstatus: 1, customer: 'KH-GIA-01', customer_name: 'Công ty Giả Định', grand_total: 500000, rounded_total: 500000,
  net_total: 462963, total: 500000, outstanding_amount: 300000, vgb_pt_thanh_toan: 'Công nợ', custom_nguon: 'Tại chỗ', vgb_quay: 'TCV',
  posting_date: '2026-12-10', posting_time: '10:15:00', creation: '2026-12-10 10:15:00', taxes: [],
  items: [{ item_code: 'BANH-GIA-1', item_name: 'Bánh khúc cây giả', qty: 2, rate: 250000, amount: 500000, description: '' }] };
function xem(k) {
  return Object.assign({ si: BILL, ten_khach: 'Công ty Giả Định', ngay: '2026-12-10', tong: 500000, da_thu: 200000, con_no: 300000,
    trang_thai: 'Thu một phần', quay: 'TCV', chan: '', phieu_doi: '', duoc_thu: 1, da_thu_pos: [],
    pt: [{ ten: 'Thẻ - ShinhanBank', nhan: 'Mã chuẩn chi 6 ký tự trên bill ShinhanBank', vd: '046327 hoặc F72162', lg: '', chua_khai_tk: 0 },
      { ten: 'Thẻ - Payoo', nhan: 'Số tham chiếu trên bill cà thẻ Payoo', vd: '249853', lg: '', chua_khai_tk: 0 }] }, k || {});
}
var CHO = { phien: 'PGIA1', quay: 'TCV', pt: 'Thẻ - ShinhanBank', so: 300000, nguoi: 'Thu Ngân Giả', luc: '2026-12-14 10:41:00' };
var POS3 = [1, 2, 3].map(function (i) {
  return { pe: 'PE-GIA-' + i, pt: 'Thẻ - ShinhanBank', so: 100000, ma: 'F6222' + i, quay: 'TCV', luc: '2026-12-1' + i + ' 10:4' + i };
});
function duLieu(x) {
  return {
    'frappe.client.get': function (t) { return t && t.doctype === 'Sales Invoice' ? { message: HD } : { message: {} }; },
    'vagabond.don_quay.danh_sach': { message: { ds: [], diem: 'TCV', cac_diem: [{ ma: 'TCV', ten: '9TCV' }], ten_diem: '9TCV' } },
    'vagabond.thu_no_quay.xem_truoc': { message: x },
    'vagabond.thu_no_quay.bat_dau': { message: { ok: 1, cho: CHO } }
  };
}
async function moBill(t) {
  await t.fill('.vgbtim', 'đơn giao của quầy');
  await t.waitForSelector('#vgbKQ .hub');
  await t.evaluate(function () {
    var h = Array.prototype.slice.call(document.querySelectorAll('#vgbKQ .hub')).filter(function (x) { return (x.innerText || '').indexOf('Đơn giao') >= 0; })[0];
    h.click();
  });
  await t.waitForSelector('#dqTai', { timeout: 10000 });
  await t.evaluate(function (b) {
    var n = document.createElement('button'); n.setAttribute('data-dqbill', b); n.id = 'moBillGia';
    document.getElementById('vgbBody').appendChild(n);
  }, BILL);
  await t.click('#moBillGia');
  await t.waitForSelector('#tnqMo, #tnqKiem, #pbThuNo .card', { timeout: 10000 });
  await t.evaluate(function () { document.getElementById('pbThuNo').scrollIntoView({ block: 'center' }); });
  await t.waitForTimeout(400);
}
async function moSheet(t) {
  await moBill(t);
  await t.click('#tnqMo');
  await t.waitForSelector('[data-tnqpt]');
  var c = await t.$$('[data-tnqpt]');
  await c[0].click();
  await t.waitForTimeout(300);
}
module.exports = [
  { ten: 'bill-con-no', cho: '.gwrap', du_lieu: duLieu(xem()), mo: moBill },
  { ten: 'the-buoc-1', cho: '.gwrap', du_lieu: duLieu(xem()), mo: moSheet },
  { ten: 'the-buoc-2', cho: '.gwrap', du_lieu: duLieu(xem()), mo: async function (t) {
    await moSheet(t); await t.click('[data-tnqbd]'); await t.waitForSelector('#tnqOk'); await t.check('#tnqOk'); await t.fill('#tnqMa', 'F62221'); await t.waitForTimeout(300);
  } },
  /* v818 (anh Việt 14/12): bill nằm trong phiếu đòi nợ vẫn cà được, màn nói trước máy trừ vào phiếu. */
  { ten: 'bill-trong-phieu', cho: '.gwrap', du_lieu: duLieu(xem({ phieu_doi: 'DNTT-GIA-0001', phieu_con: 800000 })), mo: async function (t) {
    await moBill(t); await t.click('#tnqPhieuDoi summary'); await t.waitForTimeout(300);
  } },
  { ten: 'the-trong-phieu', cho: '.gwrap', du_lieu: duLieu(xem({ phieu_doi: 'DNTT-GIA-0001', phieu_con: 800000 })), mo: moSheet },
  { ten: 'the-phieu-con-it', cho: '.gwrap', du_lieu: duLieu(xem({ phieu_doi: 'DNTT-GIA-0001', phieu_con: 120000, toi_da: 120000 })), mo: moSheet },
  { ten: 'bill-dang-ca', cho: '.gwrap', du_lieu: duLieu(xem({ cho: CHO, duoc_thu: 0 })), mo: moBill },
  { ten: 'ghi-tiep', cho: '.gwrap', du_lieu: duLieu(xem({ cho: CHO, duoc_thu: 0 })), mo: async function (t) {
    await moBill(t); await t.click('#tnqGhi'); await t.waitForSelector('#tnqHuongDan'); await t.waitForTimeout(300);
  } },
  { ten: 'bo-luot', cho: '.gwrap', du_lieu: duLieu(xem({ cho: CHO, duoc_thu: 0 })), mo: async function (t) {
    await moBill(t); await t.click('#tnqBo'); await t.waitForSelector('[data-tnqly]');
    var c = await t.$$('[data-tnqly]'); await c[0].click(); await t.waitForTimeout(300);
  } },
  { ten: 'bill-het-no', cho: '.gwrap', du_lieu: duLieu(xem({ da_thu: 500000, con_no: 0, trang_thai: 'Đã thanh toán', duoc_thu: 0,
    da_thu_pos: POS3 })), mo: moBill }
];
