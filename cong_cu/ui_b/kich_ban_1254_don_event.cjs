/* v1254: đơn event, tea break gom vào màn Đơn hàng. Chụp bằng ĐÚNG app_bep.js với máy chủ giả, dữ liệu bịa.
 *
 *   node cong_cu/ui_b/chup.cjs --kich-ban cong_cu/ui_b/kich_ban_1254_don_event.cjs --che-do bat --khung 390x844 --ra /tmp/anh1254
 */
'use strict';
var GOC = require('./kich_ban_745_so_don.cjs')[0];
var D = JSON.parse(JSON.stringify(GOC.du_lieu)), DS = D['vagabond.so_don.danh_sach'].message.rows;
var MAU = DS.filter(function (r) { return r.nguon === 'si'; })[0], LE = DS.filter(function (r) { return r.nguon !== 'si' && r.anh; })[0] || {};
var NGAY = '2026-11-20', DC = 'Tầng 5, Toà nhà Mẫu, 12 Đường Mẫu, Phường Bến Thành';
var MON = [['Tiramisu ly', 40], ['Croissant bơ nhỏ', 60], ['Set trái cây tươi', 40], ['Bûche Noel cỡ 1/3', 12]].map(function (m, i) { return { ma: 'M' + i, ten: m[0], sl: m[1], anh: LE.anh || '' }; });
function ev(so, khach, ten, nhom, o, vdo, them) {
  return Object.assign({}, MAU, { nguon: 'event', nhan_nguon: 'Event', khoa: 'event:EV2611-' + so, ma: 'EV2611-' + so, mo: 'HD-' + so, man: 'EVT', ngay: NGAY, gio: '09:30', khach: khach, ten_event: ten, loai_event: 'Tea break',
    nhom: nhom, o: o, tt: 'cho_giao', phan_cong: 1, cong_no: 0, mon: MON, anh: '', gc: null, sdt: '0900000111', dia_chi: DC, sales: 'Nhân viên Thử', dat: '2026-11-17 15:36', thu: 0, nhan_thu: '',
    tien: 12000000, da_thu: 6000000, con: 6000000, tra_sau: 0, vdo: vdo, vd: vdo ? vdo.name : undefined }, them || {});
}
D['vagabond.so_don.danh_sach'].message.rows = [
  ev('011', 'Công ty Mẫu', 'Tea break họp cổ đông', 'tra', ['tra', 'gan'], null, { tt: 'cho_tt', nhan_thu: 'Chưa trả: chờ khách chuyển khoản, không thu khi giao' }),
  ev('012', 'Ngân hàng Thử', 'Khai trương chi nhánh', 'dang', ['dang'], { name: 'VD-12', trang_thai: 'Chờ giao', kenh: 'Shipper nội bộ', shipper: 'a@b.c', dia_chi: DC },
    { nguoi_giao: 'Nhân viên Giao Thử', loai_event: 'Event', gio: '14:00', tra_sau: 1, con: 25000000, tien: 25000000, da_thu: 0, mon: MON.slice(0, 2), nhan_thu: 'Khách trả sau hoá đơn, không thu khi giao' }),
].concat(DS.filter(function (r) { return r.ngay === NGAY; }).slice(0, 2));
var ds = D['vagabond.so_don.danh_sach'].message;
if (!(ds.nguon || []).some(function (x) { return x.k === 'event'; })) ds.nguon = (ds.nguon || []).concat([{ k: 'event', ten: 'Event' }]);
function canh(ten, mo) { return Object.assign({}, GOC, { ten: ten, du_lieu: D, mo: async function (t) { await GOC.mo(t); await mo(t); await t.waitForTimeout(500); } }); }
async function don(t, ma) { await t.click('[data-sddthe$="' + ma + '"]', { position: { x: 30, y: 20 } }); await t.waitForTimeout(600); }
module.exports = [
  canh('ds', async function (t) { await t.evaluate(function () { document.querySelector('[data-sddthe]').scrollIntoView({ block: 'start' }); }); }),
  canh('don', async function (t) { await don(t, 'EV2611-011'); }),
  canh('don-cuoi', async function (t) { await don(t, 'EV2611-011'); await t.evaluate(function () { var b = [].slice.call(document.querySelectorAll('.shb')).pop() || document.getElementById('sddCt'); if (b) b.scrollTop = 99999; }); }),
];
