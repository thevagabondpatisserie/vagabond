/* v1287: đơn sỉ mỗi món trừ kho của nó, hoá đơn đứng tên ai. Chụp bằng ĐÚNG app_bep.js với máy chủ giả, dữ liệu bịa.
 *   node cong_cu/ui_b/chup.cjs --kich-ban cong_cu/ui_b/kich_ban_1287_si_kho_ten.cjs --che-do bat --khung 390x844 --ra /tmp/anh1287
 * Cảnh khai tự dừng nếu sheet công ty mở ngoài Madeleine mà mất kiểu dáng. */
'use strict';
var K = require('./kich_ban_1253_don_si_gon.cjs'), GOC = K[1];
function canh(ten, sua, mo) {
  var d = JSON.parse(JSON.stringify(GOC.du_lieu)); sua(d['vagabond.banh_si.xem_don'].message);
  return Object.assign({}, GOC, { ten: ten, du_lieu: d, mo: async function (t) { await GOC.mo(t); await mo(t); await t.waitForTimeout(500); } });
}
async function giao(t) { await t.click('text=Giao hàng và xuất hoá đơn'); await t.waitForSelector('[data-bsigiaook]'); }
function mon(r) { r.van_don.trang_thai = 'Đã giao'; r.kho_mon = [{ ten: 'Baker - Thành phẩm', so: 5 }, { ten: 'Pastry - Thành phẩm', so: 2 }]; }
var GS = require('./kich_ban_890_gia_si.cjs').filter(function (c) { return c.ten === 'v899-1-mon-da-ngung'; })[0];
var dg = JSON.parse(JSON.stringify(GS.du_lieu));
Object.assign(dg['vagabond.banh_si.bang_gia'].message.khach, { xhd: { ten_cty: 'HỘ KINH DOANH MẪU SỐ MỘT', mst: '079000000000', le: 0 }, cong_ty: [{ ten_cty: 'HỘ KINH DOANH MẪU SỐ MỘT', mst: '079000000000', mac_dinh: 1 }, { ten_cty: 'CÔNG TY TNHH MẪU HAI', mst: '0312345678', mac_dinh: 0 }] });
function gia(ten, them) {
  return Object.assign({}, GS, { ten: ten, du_lieu: dg, mo: async function (t) { await GS.mo(t); await t.evaluate(function () { document.querySelector('[data-bsixhd]').scrollIntoView({ block: 'center' }); }); if (them) await them(t); await t.waitForTimeout(300); } });
}
module.exports = [
  gia('gia-khach-si'), gia('chon-cong-ty', function (t) { return t.click('[data-bsixhd]'); }),
  canh('giao', function (r) { mon(r); r.xhd = { ten_cty: 'HỘ KINH DOANH MẪU SỐ MỘT', mst: '079000000000', le: 0 }; }, giao),
  canh('chua-khai', function (r) { mon(r); r.xhd = { ten_cty: 'Bán cho người tiêu dùng', mst: '', le: 1 }; }, giao),
  canh('khai', function (r) { mon(r); r.xhd = { ten_cty: 'Bán cho người tiêu dùng', mst: '', le: 1 }; }, async function (t) { await giao(t); await t.click('[data-bsixhd]');
    var k = await t.evaluate(function () { return getComputedStyle(document.querySelector('.hk-g')).display; });
    if (k !== 'flex') throw new Error('sheet công ty mất kiểu dáng'); }),
];
