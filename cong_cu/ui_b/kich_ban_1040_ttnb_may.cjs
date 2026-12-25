/* v1041: Thanh toán nội bộ: duyệt gộp, máy đọc bill điền sẵn, phiếu thưởng. Dữ liệu bịa.
 *
 *   node cong_cu/ui_b/chup.cjs --ra /tmp/anh --khung 390x844 --che-do bat --kich-ban cong_cu/ui_b/kich_ban_1040_ttnb_may.cjs
 */
'use strict';
var DAT = { dat: 1, ly_do: [], can_doc: 0 };
function phieu(so, ten, tien, soat) {
  return { name: 'TTNB-270105-00000' + so, ten_khoan_chi: ten, tieu_de: ten, loai_nghiep_vu: 'Chi phí', tien: tien, tong_tien: tien, so_tien: tien,
    trang_thai: 'Cho duyet', nhan_trang_thai: 'Chờ mua hàng duyệt', ten_nguoi_tao: 'Nhân viên Mẫu', creation: '2027-01-05 09:00:00', so_khoan: 1, soat: soat };
}
var P = [phieu(1, 'Mua đá viên cho quầy', 320000, DAT), phieu(2, 'Mua khăn giấy', 85000, DAT),
  phieu(3, 'Gửi xe đi giao hàng', 150000, { dat: 0, ly_do: ['Bill ghi 100.000 đ, phiếu ghi 150.000 đ'], can_doc: 0 }),
  Object.assign(phieu(4, 'Thưởng: phục vụ tiệc 04/01', 900000), { loai_nghiep_vu: 'Thưởng nhân viên', trang_thai: 'Vao luong', nhan_trang_thai: 'Cộng lương 01/2027' })];
var GOP = [{ buoc: 'Cho duyet', nhan: 'Duyệt gộp', tien: 405000, ds: P.slice(0, 2).map(function (x) { return { ma: x.name, ten: x.ten_khoan_chi, tien: x.tien, nguoi: x.ten_nguoi_tao }; }) }];
var DM = { loai_nghiep_vu: ['Chi phí', 'Tạm ứng', 'Hoàn ứng', 'Duyệt chi trước', 'Thưởng nhân viên'], gui_la_duyet: 1, phan_loai: ['Chi phí quản lý doanh nghiệp'],
  hinh_thuc: ['Hoàn tiền cho nhân viên'], phuong_thuc: ['Chuyển khoản', 'Tiền mặt'], loai_chung_tu: [{ ten: 'Hoá đơn bán lẻ', la_hoa_don_vat: 0 }], nguong_giam_doc: 2000000, mau: [] };
var NV = ['An Mẫu', 'Bình Mẫu', 'Chi Mẫu'].map(function (t, i) { return { nv: 'NV' + i, ten: t, bo_phan: i ? 'Phục vụ' : 'Bếp', co_cong: i < 2 ? 1 : 0, da_thuong: i === 1 ? ['TTNB-270104-000009'] : [] }; });
var DU = { 'vagabond.de_nghi_chi.ds_man': { message: { ds: P, gop: GOP, dem: {}, chip_trang_thai: [], tong_loc: 1455000, duoc_duyet: 1 } },
  'vagabond.de_nghi_chi.danh_muc': { message: DM }, 'vagabond.de_nghi_chi.danh_sach': { message: { ds: [] } },
  'vagabond.tep_dinh_kem.nap_tam': { message: { url: '/private/files/bill-mau.pdf', ten: 'bill-mau.pdf', anh: 0, duoi: 'PDF' } },
  'vagabond.ttnb_may_soat.doc_bill': { message: { ok: 1, loai: 'bill', tien: 320000, noi_dung: 'Mua đá viên cho quầy', phan_loai: 'Chi phí quản lý doanh nghiệp' } },
  'vagabond.ttnb_thuong.nguoi_lam': { message: { ds: NV } } };
async function vao(t) {
  await t.click('.gt[data-nhom="KT"]');
  await t.waitForSelector('[data-go="DSTTNB"],[data-go="DNC"]', { timeout: 10000 });
}
async function do_(t) {
  await t.waitForTimeout(500);
  console.log(JSON.stringify(await t.evaluate(function () {
    return { tran: document.documentElement.scrollWidth, thap: [].map.call(document.querySelectorAll('#app button, #app input, .vf button'), function (n) { return [n.id || n.className, Math.round(n.getBoundingClientRect().height)]; })
      .filter(function (x) { return x[1] > 0 && x[1] < 44; }) };
  })));
}
async function form(t) {
  await vao(t);
  await t.click('[data-go="DSTTNB"],[data-go="DNC"]');
  await t.waitForSelector('#ttnbMoi', { timeout: 10000 });
  await t.click('#ttnbMoi');
  await t.waitForSelector('[data-dnc]', { timeout: 10000 });
}
module.exports = [
  { ten: 'ttnb-duyet-gop', cho: '.gwrap', du_lieu: DU, mo: async function (t) {
    await vao(t);
    await t.click('[data-go="DSTTNB"],[data-go="DNC"]');
    await t.waitForSelector('[data-ttnbgop]', { timeout: 10000 });
    await do_(t);
  } },
  { ten: 'ttnb-chon-gop', cho: '.gwrap', du_lieu: DU, mo: async function (t) {
    await vao(t);
    await t.click('[data-go="DSTTNB"],[data-go="DNC"]');
    await t.waitForSelector('[data-ttnbgop]', { timeout: 10000 });
    await t.click('[data-ttnbgop]');
    await do_(t);
  } },
  { ten: 'ttnb-bill-dien-san', cho: '.gwrap', du_lieu: DU, mo: async function (t) {
    await form(t);
    await t.setInputFiles('input[type="file"]:not([capture])', { name: 'bill.pdf', mimeType: 'application/pdf', buffer: Buffer.from('%PDF-1.4 mau') });
    await t.waitForFunction(function () { return /Máy đã đọc/.test(document.body.innerText); }, null, { timeout: 10000 });
    await t.evaluate(function () { document.querySelector('[id^="dncMay_"]').scrollIntoView({ block: 'end' }); });
    await do_(t);
  } },
  { ten: 'ttnb-thuong', cho: '.gwrap', du_lieu: DU, mo: async function (t) {
    await form(t);
    await t.click('[data-dnc="loai_nghiep_vu|Thưởng nhân viên"]');
    await t.waitForSelector('#dntChon', { timeout: 10000 });
    await t.fill('#dnc_dien_giai', 'phục vụ tiệc 04/01');
    await t.fill('#dnc_ngay_su_kien', '2027-01-04');
    await t.click('#dntChon');
    await t.waitForSelector('[data-hcn-xong]', { timeout: 10000 });
    await t.waitForTimeout(400);
    await t.click('[data-hcn-xong]');
    await t.waitForSelector('#dnt_tien_1', { timeout: 10000 });
    await t.fill('#dnt_tien_0', '300000');
    await t.fill('#dnt_tien_1', '200000');
    await do_(t);
  } }];
