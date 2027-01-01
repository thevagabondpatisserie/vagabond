'use strict';
/* v1343: In giấy cho bếp có nút Tiến độ cân 3 lần, ô xem món đã cân mấy lần. Mã, tên, số đều bịa.
 *   node cong_cu/ui_b/chup.cjs --kich-ban cong_cu/ui_b/kich_ban_1343_can_3_lan.cjs --che-do bat --khung 390x844 --ra /tmp/anh1343 */
function x(ma, ten, lan, chua) {
  var tb = lan.length ? Math.round(lan.reduce(function (a, b) { return a + b; }, 0) / lan.length) : 0;
  return { ma: ma, ten: ten, anh: '', me: 1800, so: lan.length, du: lan.length >= 3 ? 1 : 0, tb: tb, lan: lan.map(function (g, i) { return { ngay: '2026-12-' + (28 + i), mot_me: g }; }), chua: chua || [] };
}
var DS = [x('BTPB90001', 'Kem trà Mẫu', [1790, 1826]), x('BTPB90002', 'Cốt bánh vani Mẫu, loại dùng cho bánh ổ', [1500], [{ ngay: '2026-12-30', vi: 'chưa có số ô ★' }]), x('BTPB90003', 'Mousse xoài Mẫu', [6000, 6050, 5980]), x('BTPB90004', 'Xốt dâu Mẫu', [])];
var DU = {
  'vagabond.can_ba_lan.tien_do': { message: { ds: DS, du: 1, dang: 2, can: 3, sua: 1 } },
  'vagabond.giay_bep.danh_sach_btp': { message: { du: 1, ds: DS.filter(function (d) { return !d.du; }).map(function (d) { return { ma: d.ma, ten: d.ten, nhom: 'Kem', anh: '', lan: d.so }; }) } }
};
async function mo(t) { await t.click('.gt[data-nhom="SX"]'); await t.waitForSelector('[data-go="INGIAY"]'); await t.click('[data-go="INGIAY"]'); await t.waitForSelector('#igTienDo'); await t.waitForTimeout(300); }
function m(ten, fn) { return { ten: ten, cho: '.gwrap', du_lieu: DU, mo: async function (t) { await t.waitForTimeout(600); await fn(t); await t.waitForTimeout(400); } }; }
module.exports = [
  m('1343-1-in-giay', mo),
  m('1343-2-tien-do', async function (t) { await mo(t); await t.click('#igTienDo'); await t.waitForSelector('.shi'); }),
  m('1343-3-mot-mon', async function (t) { await mo(t); await t.click('#igTienDo'); await t.waitForSelector('.shi'); await t.waitForTimeout(300); await t.click('.shi'); })
];
