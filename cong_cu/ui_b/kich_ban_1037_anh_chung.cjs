/* v1040: phiếu thanh toán nội bộ có mục Phiếu khác dùng cùng ảnh. Dữ liệu bịa.
 *
 *   node cong_cu/ui_b/chup.cjs --ra /tmp/anh --khung 390x844 --che-do bat --kich-ban cong_cu/ui_b/kich_ban_1037_anh_chung.cjs
 */
'use strict';
function phieu(so, ten, tien, tt, nhan) {
  return { name: 'TTNB-270105-00000' + so, ten_khoan_chi: ten, tieu_de: ten, loai_nghiep_vu: 'Chi phí', tien: tien, tong_tien: tien, so_tien: tien,
    trang_thai: tt, nhan_trang_thai: nhan, ten_nguoi_tao: 'Nhân viên Mẫu', creation: '2027-01-05 09:00:00', so_khoan: 1 };
}
var P = [phieu(3, 'Thưởng phục vụ sự kiện, nhóm 3', 400000, 'Cho duyet', 'Chờ mua hàng duyệt'),
  phieu(2, 'Thưởng phục vụ sự kiện, nhóm 2', 500000, 'Cho ke toan', 'Chờ kế toán hạch toán'),
  phieu(1, 'Thưởng phục vụ sự kiện, nhóm 1', 500000, 'Cho duyet', 'Chờ mua hàng duyệt')];
var ANH = 'data:image/svg+xml;utf8,' + encodeURIComponent('<svg xmlns="http://www.w3.org/2000/svg" width="72" height="72"><rect width="72" height="72" fill="#dbeafe"/><rect x="10" y="14" width="44" height="12" rx="4" fill="#fff"/><rect x="18" y="34" width="44" height="12" rx="4" fill="#93c5fd"/></svg>');
var CT = Object.assign({}, P[2], { hinh_thuc: 'Hoàn tiền cho nhân viên', phuong_thuc: 'Chuyển khoản', ten_tk: 'NHAN VIEN MAU', so_tk: '000010370001', ngan_hang: 'Ngân hàng Mẫu',
  noi_dung_ck: 'TTNB270105000001', duoc_duyet_buoc_nay: 1, tep: [],
  cac_khoan: [{ noi_dung: P[2].ten_khoan_chi, phan_loai: 'Chi phí nhân viên', so_tien: 500000, tep_hien: [{ url: ANH, ten: 'tin-duyet-thuong.jpg', anh: 1, duoi: 'JPG' }] }],
  trung_anh: [P[0], P[1], P[0], P[1], P[0], P[1], P[0]].map(function (x) { return { ma: x.name, ten: x.ten_khoan_chi, tien: x.tien, nhan_trang_thai: x.nhan_trang_thai }; }) });
var DU = { 'vagabond.de_nghi_chi.ds_man': { message: { ds: P, dem: {}, tong: {}, chips: [] } }, 'vagabond.de_nghi_chi.chi_tiet': { message: CT } };
module.exports = [{ ten: 'ttnb-anh-chung', cho: '.gwrap', du_lieu: DU, mo: async function (t) {
  await t.click('.gt[data-nhom="KT"]');
  await t.waitForSelector('[data-go="DSTTNB"],[data-go="DNC"]', { timeout: 10000 });
  await t.click('[data-go="DSTTNB"],[data-go="DNC"]');
  await t.waitForSelector('[data-p="TTNB-270105-000001"]', { timeout: 10000 });
  await t.click('[data-p="TTNB-270105-000001"]');
  await t.waitForSelector('[data-ttnbtrung]', { timeout: 10000 });
  await t.evaluate(function () { document.querySelector('[data-ttnbtrung]').scrollIntoView({ block: 'center' }); });
  await t.waitForTimeout(600);
  console.log(JSON.stringify(await t.evaluate(function () { return { tran: document.documentElement.scrollWidth, cao: [].map.call(document.querySelectorAll('[data-ttnbtrung]'), function (n) { return n.getBoundingClientRect().height; }) }; })));
} }];
