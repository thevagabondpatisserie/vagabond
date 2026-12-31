/* v1305: Bảng chấm công đủ bộ lọc. Dữ liệu bịa.
 *   node cong_cu/ui_b/chup.cjs --kich-ban cong_cu/ui_b/kich_ban_1305_bo_loc_bang_cong.cjs --che-do bat --khung 390x844,1366x860 --ra <thư mục> */
'use strict';
var cu = require('./kich_ban_856_ps_thang.cjs'), CUA = 'vagabond.cham_cong.bang_cong';
function mau(ten) { return cu.filter(function (m) { return m.ten === ten; })[0]; }
function du(ten, sua) { var x = JSON.parse(JSON.stringify(mau(ten).du_lieu)); sua(x[CUA].message); return x; }
var BP = { PV: 'Phục vụ', PC: 'Pha chế' }, LOAI = ['Toàn thời gian', 'Bán thời gian'];
var DS = [{ ma: 'd1', ten: 'D1' }, { ma: 'bep', ten: 'Bếp Tổng' }];
function chung(k, ds) { Object.assign(k, { ten_bp: BP, ds_diem: DS, diem: '', ten_diem: '', hom_nay: '2026-12-16' }); ds.forEach(function (r, i) { r.nhan_vien = r.nhan_vien || 'E' + i; r.bo_phan = i % 2 ? 'PV' : 'PC'; r.loai_nv = LOAI[i % 2]; }); }
var NGAY = du('ps-hom-nay', function (k) { chung(k, k.dong); k.dong[2].ca = 'fs'; });
var THANG = du('ps-thang', function (k) { k.nguoi[0].tong.di_muon = 2; chung(k, k.nguoi); });
async function moO(t, ten) {
  await t.evaluate(function (x) { Array.prototype.filter.call(document.querySelectorAll('.lcg-c .lcg-n'), function (n) { return n.getAttribute('title') === x; })[0].click(); }, ten);
  await t.waitForTimeout(300);
}
module.exports = [
  { ten: '1-ngay', cho: '.gwrap', du_lieu: NGAY, mo: async function (t) { await mau('ps-hom-nay').mo(t); await moO(t, 'Ngày xem'); } },
  { ten: '2-ngay-loc', cho: '.gwrap', du_lieu: NGAY, mo: async function (t) { await mau('ps-hom-nay').mo(t); await moO(t, 'Bộ phận'); await t.click('[data-bcbp="PC"]'); await t.fill('#bcTim', 'huy'); await t.waitForTimeout(300); } },
  { ten: '3-thang-van-de', cho: '.gwrap', du_lieu: THANG, mo: async function (t) { await mau('ps-thang').mo(t); await moO(t, 'Vấn đề'); } }
];
