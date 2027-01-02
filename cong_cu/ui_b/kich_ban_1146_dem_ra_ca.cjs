'use strict';
/* v1146: chưa đếm 10 món thì nút Ra ca khoá; bấm việc đếm mở thẳng phiếu. ĐÚNG app_bep.js, máy chủ giả, tên và mã bịa.
 *   node cong_cu/ui_b/chup.cjs --kich-ban cong_cu/ui_b/kich_ban_1146_dem_ra_ca.cjs --che-do bat --khung 390x844 --ra <thư mục> */
var GOC = require('./kich_ban_1022_cham_hoi.cjs').filter(function (m) { return m.ten === '1-dang-lam-them'; })[0];
var DEM = require('./kich_ban_1085_dem_ngay.cjs')[0], CUA_TOI = 'vagabond.cham_cong.cua_toi';
var KHO = 'Pastry - Nguyên liệu - TV';
function d(xong, da) {
  var x = Object.assign({}, DEM.du_lieu, JSON.parse(JSON.stringify(GOC.du_lieu))), m = x[CUA_TOI].message;
  m.hoi = null; m.bay_gio = '2026-12-01 16:55';
  m.viec = { xong: xong ? 1 : 0, tong: 1, con_chan: xong ? 0 : 1, chan_bat: xong ? 0 : 1,
    cau_chan: xong ? '' : 'Bếp Pastry chưa đếm xong 10 món hôm nay (đã đếm ' + da + '). Bấm vào việc này để mở phiếu, nhập đủ số, bấm Chốt phiếu rồi Ra ca.',
    ds: [{ ma: 'dem:' + KHO, dem: 1, kho: KHO, ten: 'Đếm 10 món Bếp Pastry', han: '', phu: xong ? 'Đã chốt phiếu' : 'Đã đếm ' + da + '/10 món · một người đếm là cả bộ phận xong',
      bang_chung: '', tt: xong ? 'Xong' : 'Chưa làm', k: xong ? 'xong' : 'chua', chu: xong ? 'Đã đếm' : 'Chưa xong', mau: xong ? 'g' : 'y', ai_xong: '', ly_do: '', chan_ra: 1, duoc_xong: 0, chung: 1 }] };
  return x;
}
async function toiThe(t) { await GOC.mo(t); await t.waitForSelector('[data-ccthe-viec]'); await t.waitForTimeout(500); }
module.exports = [
  { ten: '1146-1-chua-dem', cho: '.gwrap', mo: toiThe, du_lieu: d(0, 0) },
  { ten: '1146-2-bam-ra-ca', cho: '.gwrap', mo: async function (t) { await toiThe(t); await t.click('[data-cccham]', { force: true }); await t.waitForTimeout(500); }, du_lieu: d(0, 4) },
  { ten: '1146-3-mo-phieu', cho: '.gwrap', mo: async function (t) { await toiThe(t); await t.click('[data-ccviec]'); await t.waitForSelector('#kkdone'); await t.waitForTimeout(500); }, du_lieu: d(0, 4) },
  { ten: '1146-4-da-dem', cho: '.gwrap', mo: toiThe, du_lieu: d(1, 10) }
];
