/* v1186 màn Đơn hàng: Khách mới đặt, lúc đặt, nhãn Chưa xem, dán nhiều mã. Dữ liệu bịa, dựng trên kịch bản 745 (giờ máy chụp 20/11/2026 09:30).
 *   node cong_cu/ui_b/chup.cjs --kich-ban cong_cu/ui_b/kich_ban_1186_don_moi.cjs --che-do bat --khung 390x844 --ra /tmp/anh1186
 */
'use strict';
var goc = require('./kich_ban_745_so_don.cjs')[0], D = JSON.parse(JSON.stringify(goc.du_lieu)), R = D['vagabond.so_don.danh_sach'].message.rows;
var LUC = { 'VGB-1009': '2026-11-18 14:20', 'VGB-1042': '2026-11-19 20:05', 'VGB-1047': '2026-11-19 16:40', '102418': '2026-11-19 21:12', 'VGB-1051': '2026-11-19 10:02', 'VGB-1053': '2026-11-20 08:15',
  'VGB-1056': '2026-11-20 09:05', 'WEBORDER-0031': '2026-11-20 07:50', 'TKR-0007': '2026-11-17 11:30', 'SI-0042': '2026-11-20 08:41', 'VGB-1061': '2026-11-20 09:24', 'DW2611240003': '2026-11-19 09:00' };
R.forEach(function (r) {
  r.dat = LUC[r.ma]; if (String(r.dat).slice(0, 10) === r.ngay) r.trong_ngay = 1; r.xem = ['so:' + r.ma];
  if (r.ma === '102418') r.dat_vao = 1; else r.tao = r.dat;
  if (['VGB-1056', 'SI-0042', 'VGB-1061', '102418'].indexOf(r.ma) >= 0) r.moi = 1; else r.mo_dau = { ten: 'Sales Mẫu', luc: '2026-11-20 08:30' };
  if (r.ma === 'VGB-1061') r.dia_chi = '15 Đường Ví Dụ, Phường Tân Định';
  if (r.mon.length < 3 && r.nguon === 'web') r.mon.push({ ma: 'M-DIA', ten: 'Dĩa giấy', sl: 6, kem: 1 }, { ma: 'M-NIA', ten: 'Nĩa gỗ', sl: 6, kem: 1 });
});
D['vagabond.so_don.da_mo'] = { message: { ghi: 1 } };
D['vagabond.tim_ma_don.tim'] = { message: { thieu: ['VGB-9999'], ds: [{ ma: 'DW-2610-00017', nguon: 'Web', ngay: '2026-10-12', khach: 'Khách Mẫu', ghi_chu: '', khoa: 'x', man: '', mo: '' }] } };
async function kiem(t) {
  var loi = await t.evaluate(function () {
    var ra = [];
    if (document.documentElement.scrollWidth > window.innerWidth) ra.push('tràn ngang');
    var sg = document.querySelector('[data-sddsogap]'), cu = sg && sg.textContent; if (sg) sg.textContent = '28'; /* ngày đông đơn vẫn vừa nút */
    document.querySelectorAll('.sdd-sap button').forEach(function (b) { if (b.getBoundingClientRect().height < 44) ra.push('nút sắp xếp thấp hơn 44'); if (b.scrollWidth > b.clientWidth) ra.push('chữ nút sắp xếp tràn'); });
    if (sg) sg.textContent = cu;
    document.querySelectorAll('[data-sddmoi]').forEach(function (o) { if (parseFloat(getComputedStyle(o).fontSize) < 13) ra.push('nhãn Chưa xem nhỏ hơn 13'); });
    return ra;
  });
  return loi;
}
function c(ten, lam) {
  return Object.assign({}, goc, { ten: ten, du_lieu: D, kiem: kiem, mo: async function (t) { await goc.mo(t); if (lam) await lam(t); await t.waitForTimeout(700); } });
}
module.exports = [
  c('1186-ngay-giao'),
  c('1186-trong-ngay', async function (t) { await t.click('[data-sddsap="gap"]'); }),
  c('1186-quen-giao', async function (t) { await t.click('[data-sddquen]'); }),
  c('1186-moi-dat', async function (t) { await t.click('[data-sddsap="moi"]'); }),
  c('1186-moi-dat-cuon', async function (t) { await t.click('[data-sddsap="moi"]'); await t.waitForTimeout(300); await t.evaluate(function () { document.querySelector('.sdd-sap').scrollIntoView({ block: 'start' }); window.scrollBy(0, -70); }); }),
  c('1186-nhieu-ma', async function (t) { await t.fill('#sddDsTim', 'VGB-1047 VGB-1061 DW-2610-00017 VGB-9999'); await t.waitForTimeout(900); })
];
