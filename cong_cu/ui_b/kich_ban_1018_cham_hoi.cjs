/* v1018: chấm công hỏi một câu khi bấm lệch, 4G cho nhân viên giao hàng. Chạy đúng app_bep.js với máy chủ giả, dữ liệu giả.
 *   node cong_cu/ui_b/chup.cjs --kich-ban cong_cu/ui_b/kich_ban_1018_cham_hoi.cjs --che-do bat --khung 390x844 --ra <thư mục> */
'use strict';
var ns = require('./kich_ban_nhan_su.cjs');
function mau(ten) { return ns.filter(function (m) { return m.ten === ten; })[0]; }
var CC = mau('cham-cong'), BP = mau('v706-bo-phan');
var CUA_TOI = 'vagabond.cham_cong.cua_toi';

function d(sua) {
  var x = JSON.parse(JSON.stringify(CC.du_lieu));
  Object.assign(x[CUA_TOI].message, { ho_ten: 'Trần Mẫu An', nut: { viec: 'ra', chu: 'Ra ca' }, kiem: 'wifi',
    ca: { ma: 'L1', ten_ngay: 'Hôm nay', diem: 'Điểm Mẫu', ten_ca: 'Ca Sáng', gio: '08:00 - 17:00', vao: '07:56' },
    dk: [{ k: 'wifi', ok: 1, chu: 'Wifi công ty' }, { k: 'thiet_bi', ok: 1, chu: 'Thiết bị đúng' }] }, sua);
  return x;
}
function ra(con) { return { k: 'ra', ma: 'L1', ten: 'Ca Sáng', het: '17:00', con: con, tc: 1 }; }
async function bam(t) { await CC.mo(t); await t.click('[data-cccham]'); await t.waitForSelector('[data-ccy]'); await t.waitForTimeout(300); }
function m(ten, mo, sua) { return { ten: ten, cho: '.gwrap', mo: mo, du_lieu: d(sua) }; }

module.exports = [
  m('1-dang-lam-them', CC.mo, { bay_gio: '2026-12-01 17:35', hoi: ra(-35) }),
  m('2-ra-tre', bam, { bay_gio: '2026-12-01 20:05', hoi: ra(-185) }),
  m('3-ra-som', bam, { bay_gio: '2026-12-01 12:02', hoi: ra(298) }),
  m('4-vao-lai', CC.mo, { bay_gio: '2026-12-01 12:30', hoi: null, nut: { viec: 'vao_lai', chu: 'Vào lại' } }),
  m('5-quen-ra', CC.mo, { bay_gio: '2026-12-01 07:50', hoi: null, nut: { viec: 'vao', chu: 'Vào ca' }, ca: { ma: 'L1', ten_ngay: 'Hôm nay', diem: 'Điểm Mẫu', ten_ca: 'Ca Sáng', gio: '08:00 - 17:00', vao: '' },
    thieu: { ma: 'L0', dau: 'ra', ten_ngay: 'Hôm qua', ten_ca: 'Ca Sáng', co: '08:01', goi_y: [{ gio: '17:25', chu: 'giao xong đơn cuối', ngay: 1 }, { gio: '17:00', chu: 'đúng giờ hết ca', ngay: 0 }] } }),
  m('6-quen-vao', bam, { bay_gio: '2026-12-01 16:55', nut: { viec: 'vao', chu: 'Vào ca' }, ca: { ma: 'L1', ten_ngay: 'Hôm nay', diem: 'Điểm Mẫu', ten_ca: 'Ca Sáng', gio: '08:00 - 17:00', vao: '' },
    hoi: { k: 'vao', ten: 'Ca Sáng', bd: '08:00', sau: -200 } }),
  m('7-giao-hang-4g', CC.mo, { bay_gio: '2026-12-01 17:02', hoi: ra(-2), dk: [{ k: 'wifi', ok: null, chu: '4G có định vị', cach: '' }, { k: 'thiet_bi', ok: 1, chu: 'Thiết bị đúng' }] }),
  { ten: '8-cai-dat-4g', cho: '.gwrap', du_lieu: BP.du_lieu, mo: async function (t) {
    await t.goto('http://vgb.thu/cai-dat-cham-cong'); await t.waitForSelector('[data-cdcnhom="bp"]'); await t.click('[data-cdcnhom="bp"]'); await t.waitForSelector('[data-cdcbp]:not([data-cdcbp=""])');
    await t.click('[data-cdcbp]:not([data-cdcbp=""])'); await t.waitForSelector('[data-cdcb="cham_4g"]');
    await t.evaluate('document.querySelector(\'[data-cdcb="cham_4g"]\').scrollIntoView({ block: "center" }); 0'); await t.waitForTimeout(400);
  } }
];
