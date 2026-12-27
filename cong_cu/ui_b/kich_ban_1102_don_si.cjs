/* v1102: đơn sỉ web phân công ngay ở màn Đơn hàng, thẻ Giao tới quán ở chi tiết đơn sỉ; kho không phải bấm Đã nhận.
 * Chụp bằng ĐÚNG app_bep.js với máy chủ giả, dữ liệu bịa. Nền là kịch bản màn Đơn hàng (745).
 *
 *   node cong_cu/ui_b/chup.cjs --kich-ban cong_cu/ui_b/kich_ban_1102_don_si.cjs --che-do bat \
 *     --khung 390x844 --ra /tmp/anh1102
 */
'use strict';
var GOC = require('./kich_ban_745_so_don.cjs')[0];
var D = JSON.parse(JSON.stringify(GOC.du_lieu)), DS = D['vagabond.so_don.danh_sach'].message.rows;
var MAU = DS.filter(function (r) { return r.nguon === 'si'; })[0], NGAY = '2026-11-20', DC = '12 Đường Mẫu, Phường Bến Thành';
function si(ma, khach, nhom, vdo, them) {
  return Object.assign({}, MAU, { khoa: 'si:' + ma, ma: ma, mo: 'SO-' + ma, ngay: NGAY, khach: khach, nhom: nhom, phan_cong: 1,
    vdo: vdo && Object.assign({ name: 'VD-' + ma, trang_thai: 'Chờ giao', kenh: 'Shipper nội bộ', dia_chi: DC }, vdo), vd: vdo ? 'VD-' + ma : undefined, dia_chi: vdo ? DC : '' }, them || {});
}
D['vagabond.so_don.danh_sach'].message.rows = [
  si('BSI26110021', 'Quán cà phê Mẫu', 'gan', {}),
  si('BSI26110022', 'Khách sạn Thử', 'gan', { dia_chi: '' }, { dia_chi: '' }),
  si('BSI26110023', 'Quán Ví Dụ', 'dang', { trang_thai: 'Đang giao', shipper: 'giao.thu@example.com' }, { nguoi_giao: 'Nhân viên Thử' }),
  si('BSI26110024', 'Nhà hàng Minh Hoạ', 'xu', { trang_thai: 'Đã giao' }, { tt: 'can_xu', nhan_tt: 'Đã giao, chưa xuất hoá đơn', cho_hoa_don: 1 }),
  si('BSI26110025', 'Quán Chờ Lịch', 'gan', null, { phan_cong: 0, nhan_tt: 'Chờ xếp lịch' })
].concat(DS.filter(function (r) { return r.ngay === NGAY && r.nguon !== 'si'; }).slice(0, 3));
D['vagabond.banh_si.xem_don'] = { message: { name: 'SO-BSI26110021', ma: 'BSI26110021', trang_thai: 'cho_giao', nhan: 'Chờ giao', khach: 'Quán cà phê Mẫu', ma_khach: 'KH-THU',
  ngay: NGAY, ngay_muon: NGAY, ngay_xn: NGAY, ngay_hen: NGAY, lich: 'da_chot', lich_nhan: 'Đã chốt ngày giao', xep_duoc: 1, dat_luc: '2026-11-17 09:30', tra_truoc: 0, cach_tra: 'Công nợ',
  tong: 976000, chua_vat: 903704, vat: 72296, con_lai: 0, so_cai: 32, ghi_chu: '', hoa_don: '', phieu: [], kho: [{ ma: 'K1', ten: 'Kho Thử' }], la_ke_toan: 0, loi_giao: '', logo: '',
  dong: [{ ma: 'M-CRO', ten: 'Croissant bơ', sl: 12, gia: 28000, tien: 336000, anh: '' }, { ma: 'M-PAIN', ten: 'Pain au chocolat', sl: 20, gia: 32000, tien: 640000, anh: '' }],
  giao: { dia_chi: DC, nguoi_nhan: 'Quầy bar', sdt_nhan: '0900000111', ghi_chu: '' }, van_don: { name: 'VD-BSI26110021', trang_thai: 'Chờ giao', nguoi_giao: '' } } };
async function don(t, ma, nut) { await t.click('[data-sddthe$="' + ma + '"]' + (nut ? ' [data-sddviec]' : ''), nut ? {} : { position: { x: 30, y: 20 } }); await t.waitForTimeout(500); }
function canh(ten, mo) { return Object.assign({}, GOC, { ten: ten, du_lieu: D, mo: async function (t) { await GOC.mo(t); await mo(t); await t.waitForTimeout(400); } }); }
function ve(ma, tu, toi, can) { return { ma: ma, ngay: NGAY, gio: '08:10', nguoi_ten: 'Người Thử', kho_xuat: tu, kho_nhan: toi, ghi_chu: '', da_nhan: '', can_nhan: can, so_dong: 2, tong_sl: 32,
  hang: [{ ma: 'M-CRO', ten: 'Croissant bơ', sl: 12, dvt: 'Cái' }, { ma: 'M-PAIN', ten: 'Pain au chocolat', sl: 20, dvt: 'Cái' }] }; }
D['vagabond.xuat_kho.hang_chuyen_ve'] = { message: { co_kho: 1, so_ngay: 14, kho: ['Kho D1 - TV', 'Kho Lab - TV'], ds: [ve('PDC-GIA-1', 'Kho Lab - TV', 'Kho D1 - TV', 1), ve('PDC-GIA-2', 'Kho D1 - TV', 'Kho Lab - TV', 0)] } };
function kho(ten, ma) { return Object.assign({}, GOC, { ten: ten, du_lieu: D, mo: async function (t) {
  await t.fill('.vgbtim', 'hàng chuyển về kho'); await t.click('#vgbKQ [data-go="NHANDC"]');
  await t.click('[data-hvm="' + ma + '"]'); await t.waitForSelector('[data-hvx]'); await t.waitForTimeout(400); } }); }
module.exports = [
  kho('kho-phai-nhan', 'PDC-GIA-1'),
  kho('kho-khong-phai-nhan', 'PDC-GIA-2'),
  canh('si-ds', async function () {}),
  canh('si-xem', async function (t) { await don(t, 'BSI26110021'); }),
  canh('si-phan-cong', async function (t) { await don(t, 'BSI26110021', 1); await t.waitForSelector('.shi'); }),
  canh('si-chi-tiet', async function (t) { await don(t, 'BSI26110024', 1); await t.waitForSelector('[data-bsithegiao]'); })
];
