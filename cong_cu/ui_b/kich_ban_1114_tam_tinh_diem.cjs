/* v1114: danh sách bill Tạm tính trên màn Tính tiền, khối Đổi điểm tích lũy trên bill gọi QR.
 * ĐÚNG app_bep.js, máy chủ giả, tên và mã bịa.
 *   node cong_cu/ui_b/chup.cjs --kich-ban cong_cu/ui_b/kich_ban_1114_tam_tinh_diem.cjs --che-do bat --khung 390x844 --ra /tmp/anh1114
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
  return { message: Object.assign({ doctype: 'Sales Invoice', items: [{ name: 'a', item_code: 'TPM-90001', item_name: 'Bánh mẫu dâu', qty: 2, rate: 90000, amount: 180000 }, { name: 'b', item_code: 'TPM-90002', item_name: 'Trà mẫu', qty: 1, rate: 80000, amount: 80000 }],
    discount_amount: 0, vgb_giam_diem: 0, net_total: 260000 }, b(1, '8', 'Khách Mẫu Một', '18:02', 260000), them || {}) };
}
var TT = { da_tru: 0, giam_diem: 0, dung_duoc: 1, toi_da: 130000, so_du: 184500, quy_doi: 1, sdt_duoi: '3412' };
function man(ten, hd, tt, them) {
  return { ten: ten, cho: '.gwrap', du_lieu: { 'vagabond.ca_quay.tinh_trang': { message: { dang_mo: null } }, 'vagabond.ban_hang.cau_hinh_ban_hang': CFG, 'vagabond.ban_hang.pos_ds_bill': DS,
    'frappe.client.get': hd, 'vagabond.diem_otp.tinh_trang': { message: tt }, 'vagabond.diem_otp.xin_ma': { message: { ok: 1, so_diem: 130000, so_tien: 130000, duoi_so: '3412', song_giay: 180, kenh: 'zalo' } } },
  mo: async function (t) {
    await t.click('.gt[data-nhom="TN"]'); await t.waitForSelector('[data-go="POS"]'); await t.click('[data-go="POS"]'); await t.waitForTimeout(500);
    if (!(await t.$('#posSdt'))) await t.click('text=Trần Cao Vân');
    await t.waitForSelector('[data-tam]', { timeout: 8000 });
    if (them) await them(t);
    await t.waitForTimeout(400);
  }, kiem: async function (t) {
    return t.evaluate(function () {
      var loi = [];
      if (/Hoá đơn chưa có món nào/.test(document.body.textContent)) loi.push('bấm bill lại chạy lệnh in tạm tính');
      if (document.documentElement.scrollWidth > innerWidth) loi.push('tràn ngang');
      document.querySelectorAll('[data-tam],[data-tammo],#pbDiem button,#pbDiem input,[data-ptt]').forEach(function (o) { var r = o.getBoundingClientRect(); if (r.height && r.height < 43.5) loi.push((o.id || o.textContent.slice(0, 20)) + ' cao ' + r.height); });
      return loi;
    });
  } };
}
async function moBill(t) { await t.click('[data-tam="HD-MAU-1"]'); await t.waitForSelector('#pbDiem'); await t.waitForTimeout(400); await t.$eval('#pbDiem', function (o) { o.scrollIntoView({ block: 'center' }); }); }
async function moO(t) { await moBill(t); await t.click('#pbDiemMo'); await t.waitForSelector('#pbdXinMa'); }
module.exports = [
  man('1114-1-tinh-tien', bill(), TT, function (t) { return t.$eval('#posTamKhung', function (o) { o.scrollIntoView({ block: 'center' }); }); }),
  man('1114-2-bill', bill(), TT, moBill),
  man('1114-3-nhap-diem', bill(), TT, async function (t) { await moO(t); await t.click('#pbdHetMuc'); }),
  man('1114-4-nhap-ma', bill(), TT, async function (t) { await moO(t); await t.click('#pbdHetMuc'); await t.click('#pbdXinMa'); await t.waitForSelector('#pbdMaNhap'); }),
  man('1114-5-dang-dung', bill({ vgb_giam_diem: 130000, discount_amount: 130000, grand_total: 130000 }), Object.assign({}, TT, { da_tru: 130000, giam_diem: 130000, dung_duoc: 0 }), moBill),
  man('1114-6-chua-gan', bill({ customer: 'Khách lẻ Online', customer_name: 'Khách lẻ' }), TT, moBill),
  man('1114-7-danh-sach', bill(), TT, async function (t) { await t.click('[data-t="posDsBill"]'); await t.waitForSelector('[data-ptt="tam_tinh"]'); })
];
