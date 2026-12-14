/* #762: kịch bản máy chụp màn Xếp lịch có chip Tất cả ở hàng Bộ phận. Dữ liệu bịa cho việc chụp.
 *
 *   node cong_cu/ui_b/chup.cjs --ra /tmp/anh --khung 390x844 --kich-ban cong_cu/ui_b/kich_ban_762.cjs
 */
'use strict';

var ns = require('./kich_ban_nhan_su.cjs');
var goc = ns.filter(function (m) { return m.ten === 'xep-lich'; })[0];
var KD = goc.du_lieu['vagabond.nhan_su.khoi_dong'];
var BP = [{ ma: 'BV', ten: 'Bảo vệ' }, { ma: 'BEP', ten: 'Bếp' }, { ma: 'PC', ten: 'Pha chế' }, { ma: 'PV', ten: 'Phục vụ' }, { ma: 'TN', ten: 'Thu ngân' }, { ma: 'GH', ten: 'Giao hàng' }];
var NV = [{ nhan_vien: 'E1', ho_ten: 'Bảo Ngọc', bo_phan: 'PV', loai_nv: 'Toàn thời gian' }, { nhan_vien: 'E2', ho_ten: 'Thu Hà', bo_phan: 'TN', loai_nv: 'Bán thời gian' },
  { nhan_vien: 'E3', ho_ten: 'Mỹ Tiên', bo_phan: 'PC', loai_nv: 'Toàn thời gian' }, { nhan_vien: 'E4', ho_ten: 'Quốc Huy', bo_phan: 'BV', loai_nv: 'Toàn thời gian' },
  { nhan_vien: 'E5', ho_ten: 'Minh Anh', bo_phan: 'BEP', loai_nv: 'Toàn thời gian' }, { nhan_vien: 'E6', ho_ten: 'Minh Anh', bo_phan: 'PV', loai_nv: 'Bán thời gian' },
  { nhan_vien: 'E7', ho_ten: 'Gia Huy', bo_phan: 'GH', loai_nv: 'Toàn thời gian' }, { nhan_vien: 'E8', ho_ten: 'Lan Chi', bo_phan: 'BEP', loai_nv: 'Bán thời gian' },
  { nhan_vien: 'E9', ho_ten: 'Hoàng Nam', bo_phan: 'TN', loai_nv: 'Toàn thời gian' }];
function kq(tatCa) {
  var k = { tuan: '2026-11-30', diem: 'd1', bo_phan: tatCa ? '' : 'BV', tat_ca: tatCa ? 1 : 0, ds_xem: tatCa ? BP.map(function (b) { return b.ma; }) : [], hom_nay: '2026-12-01',
    ds_diem: [{ ma: 'd1', ten: 'Điểm Mẫu' }, { ma: 'd2', ten: 'Bếp Mẫu' }], ds_bo_phan: BP,
    ca: [{ ma: 'fs', ten: 'Full Sáng', vao: '06:00', ra: '14:30', so_nguoi: 1, bo_phan: [] }, { ma: 'cb', ten: 'Ca bếp', vao: '07:00', ra: '15:00', so_nguoi: 2, bo_phan: ['BEP'] }],
    nhan_vien: NV, nghi: { E7: ['2026-12-01'] }, mau: [],
    dong: [{ ma: 'L1', ngay: '2026-12-01', ca: 'fs', nhan_vien: 'E4', ho_ten: 'Quốc Huy', bo_phan: 'BV', trang_thai: 'Đã gửi', gio_vao: '06:00', gio_ra: '14:30' },
      { ma: 'L2', ngay: '2026-12-01', ca: 'fs', nhan_vien: 'E1', ho_ten: 'Bảo Ngọc', bo_phan: 'PV', trang_thai: 'Nháp', gio_vao: '06:00', gio_ra: '14:30' },
      { ma: 'L3', ngay: '2026-12-01', ca: 'cb', nhan_vien: 'E5', ho_ten: 'Minh Anh', bo_phan: 'BEP', trang_thai: 'Đã gửi', gio_vao: '07:00', gio_ra: '15:00' }] };
  if (!tatCa) {
    k.ca = k.ca.filter(function (c) { return !c.bo_phan.length; });
    k.nhan_vien = NV.filter(function (n) { return n.bo_phan === 'BV'; });
    k.dong = k.dong.filter(function (r) { return r.bo_phan === 'BV'; });
  }
  return k;
}
function du(tatCa) { return { 'vagabond.nhan_su.khoi_dong': KD, 'vagabond.cham_cong.xep_lich_xem': { message: kq(tatCa) } }; }
async function cao(t) {
  var h = await t.evaluate(function () { var vb = document.getElementById('vgbBody'); return vb ? vb.scrollHeight - vb.clientHeight : 0; });
  var w = t.viewportSize().width;
  if (h > 0) { await t.setViewportSize({ width: w, height: Math.min(t.viewportSize().height + h + 8, 2400) }); await t.waitForTimeout(300); }
}
module.exports = [
  { ten: 'xl-mot-bo-phan', cho: '.gwrap', du_lieu: du(false), mo: async function (t) { await goc.mo(t); await t.waitForSelector('[data-xlbptc]'); await cao(t); } },
  { ten: 'xl-tat-ca', cho: '.gwrap', du_lieu: du(true), mo: async function (t) { await goc.mo(t); await t.waitForSelector('[data-xltcghi]'); await cao(t); } },
  { ten: 'xl-them-ca-chung', cho: '.gwrap', du_lieu: du(true), mo: async function (t) { await goc.mo(t); await t.waitForSelector('[data-xlthem="fs"]'); await t.click('[data-xlthem="fs"]'); await t.waitForTimeout(500); } },
  { ten: 'xl-them-ca-bep', cho: '.gwrap', du_lieu: du(true), mo: async function (t) { await goc.mo(t); await t.waitForSelector('[data-xlthem="cb"]'); await t.click('[data-xlthem="cb"]'); await t.waitForTimeout(500); } }
];
