/* v1253: đơn sỉ gom vào màn Đơn hàng: thẻ liệt kê đủ món, chữ Công nợ, mở đơn làm hết việc tại chỗ.
 * Chụp bằng ĐÚNG app_bep.js với máy chủ giả, dữ liệu bịa.
 *
 *   node cong_cu/ui_b/chup.cjs --kich-ban cong_cu/ui_b/kich_ban_1253_don_si_gon.cjs --che-do bat --khung 390x844 --ra /tmp/anh1253
 */
'use strict';
var GOC = require('./kich_ban_745_so_don.cjs')[0];
var D = JSON.parse(JSON.stringify(GOC.du_lieu)), DS = D['vagabond.so_don.danh_sach'].message.rows;
var MAU = DS.filter(function (r) { return r.nguon === 'si'; })[0], LE = DS.filter(function (r) { return r.nguon !== 'si' && r.anh; })[0] || {};
var NGAY = '2026-11-20', DC = '12 Đường Mẫu, Phường Bến Thành';
var MON = [['M-TIR', 'Tiramisu ly', 12, 58000], ['M-PAIN', 'Pain au chocolat', 12, 32000], ['M-CRO', 'Croissant bơ', 25, 28000], ['M-CHE', 'Cherry Danish', 12, 45000], ['M-BIS', 'Biscotti hũ 200 gr', 5, 98000]];
var mon = MON.map(function (m) { return { ma: m[0], ten: m[1], sl: m[2], anh: LE.anh || '' }; });
function si(ma, khach, nhom, vdo, them) {
  return Object.assign({}, MAU, { nguon: 'si', nhan_nguon: 'Sỉ', khoa: 'si:' + ma, ma: ma, mo: 'SO-' + ma, man: 'BSI', ngay: NGAY, khach: khach, nhom: nhom, o: [nhom], tt: 'cho_giao', phan_cong: 1, cong_no: 1, mon: mon, anh: '', gc: null, thu: null, tao: '2026-11-17 15:36', dat: '2026-11-17 15:36',
    vdo: vdo && Object.assign({ name: 'VD-' + ma, trang_thai: 'Chờ giao', kenh: 'Shipper nội bộ', dia_chi: DC }, vdo), vd: vdo ? 'VD-' + ma : undefined, dia_chi: vdo ? DC : '' }, them || {});
}
D['vagabond.so_don.danh_sach'].message.rows = [
  si('BSI26110021', 'Quán cà phê Mẫu', 'gan', {}),
  si('BSI26110022', 'Khách sạn Thử', 'tra', null, { phan_cong: 0, cong_no: 0, tt: 'cho_tt', nhan_tt: 'Chờ chuyển khoản', mon: mon.slice(0, 2) }),
  si('BSI26110024', 'Nhà hàng Minh Hoạ', 'xu', { trang_thai: 'Đã giao' }, { tt: 'can_xu', nhan_tt: 'Chờ xuất hoá đơn', cho_hoa_don: 1, mon: mon.slice(0, 1) }),
].concat(DS.filter(function (r) { return r.ngay === NGAY && r.nguon !== 'si'; }).slice(0, 2));
function ct(traTruoc) {
  return { name: 'SO-1', ma: traTruoc ? 'BSI26110022' : 'BSI26110021', trang_thai: traTruoc ? 'cho_tt' : 'cho_giao', nhan: traTruoc ? 'Chờ chuyển khoản' : 'Chờ giao', khach: traTruoc ? 'Khách sạn Thử' : 'Quán cà phê Mẫu', ma_khach: 'KH-THU',
    ngay: NGAY, ngay_muon: NGAY, ngay_xn: NGAY, ngay_hen: NGAY, ngay_lam: '2026-11-19', lam_da_xep: 0, lich: 'da_chot', lich_nhan: 'Đã chốt', xep_duoc: 1, dat_luc: '2026-11-17 15:36', tra_truoc: traTruoc, cach_tra: '',
    tong: 2810000, chua_vat: 2601852, vat: 208148, con_lai: traTruoc ? 2810000 : 0, so_cai: 66, ghi_chu: '', hoa_don: '', phieu: [], kho: [{ ma: 'K1', ten: 'Kho Thử' }], la_ke_toan: 0, loi_giao: '', logo: '',
    nguoi_dat: { ten: 'Chị Thử', chuc_vu: 'Quản lý', sdt: '0900000222' }, dong: MON.map(function (m) { return { ma: m[0], ten: m[1], sl: m[2], gia: m[3], tien: m[2] * m[3], anh: LE.anh || '' }; }),
    giao: { dia_chi: DC, nguoi_nhan: 'Quầy bar', sdt_nhan: '0900000111', ghi_chu: '' }, van_don: traTruoc ? {} : { name: 'VD-BSI26110021', trang_thai: 'Chờ giao', nguoi_giao: '' } };
}
function canh(ten, traTruoc, mo) {
  var d = Object.assign({}, D); d['vagabond.banh_si.xem_don'] = { message: ct(traTruoc) };
  return Object.assign({}, GOC, { ten: ten, du_lieu: d, mo: async function (t) { await GOC.mo(t); await mo(t); await t.waitForTimeout(500); } });
}
async function don(t, ma) { await t.click('[data-sddthe$="' + ma + '"]', { position: { x: 30, y: 20 } }); await t.waitForSelector('[data-bsithegiao]'); }
async function cuoi(t) { await t.evaluate(function () { var b = [].slice.call(document.querySelectorAll('.shb')).pop() || document.getElementById('sddCt'); if (b) b.scrollTop = 99999; }); }
module.exports = [
  canh('ds', 0, async function (t) { await t.evaluate(function () { var x = document.querySelector('[data-sddthe]'); x.scrollIntoView({ block: 'start' }); }); }),
  canh('cong-no', 0, async function (t) { await don(t, 'BSI26110021'); }),
  canh('cong-no-cuoi', 0, async function (t) { await don(t, 'BSI26110021'); await cuoi(t); }),
  canh('cho-chuyen-khoan', 1, async function (t) { await don(t, 'BSI26110022'); await cuoi(t); }),
];
