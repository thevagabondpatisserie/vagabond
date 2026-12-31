/* v1234: kịch bản máy chụp Đề xuất lịch và báo ngày bận. Dữ liệu bịa cho việc chụp.
 *
 *   node cong_cu/ui_b/chup.cjs --ra /tmp/anh --che-do bat --khung 390x844,1366x860 --kich-ban cong_cu/ui_b/kich_ban_1234.cjs
 */
'use strict';

var K = require('./kich_ban_953.cjs').concat(require('./kich_ban_950.cjs'));
function goc(ten) { return K.filter(function (m) { return m.ten === ten; })[0]; }
function chep(x) { return JSON.parse(JSON.stringify(x)); }
var DK = 'vagabond.cham_cong.dang_ky_xem', XL = 'vagabond.cham_cong.xep_lich_xem';
var THU = ['Thứ Hai', 'Thứ Ba', 'Thứ Tư', 'Thứ Năm', 'Thứ Sáu', 'Thứ Bảy', 'Chủ Nhật'];

function dangKy(them, ban) {
  var d = chep(goc('tl-dang-ky').du_lieu), x = d[DK].message, dau = new Date(x.tuan + 'T00:00:00Z');
  x.ngay = THU.map(function (ten, i) {
    var n = new Date(dau.getTime() + i * 864e5).toISOString().slice(0, 10);
    return x.ngay[i] || { ngay: n, ten: ten + ' ' + n.slice(8) + '/' + n.slice(5, 7), khoa: 0, nghi: 0 };
  });
  x.ngay.forEach(function (n, i) { n.ban = ban.indexOf(i) >= 0 ? 1 : 0; });
  Object.assign(x, { mo_ban: 1, da_bao: 0, han_ban: 'Thứ Sáu 04/12' }, them);
  return d;
}
var tuan = chep(goc('xt-ca-tuan').du_lieu), kq = tuan[XL].message;
kq.hom_nay = '2026-12-19'; kq.nghi = {}; kq.dong_khac = [];
kq.dong.forEach(function (r) { r.trang_thai = 'Nháp'; });
kq.dong = kq.dong.filter(function (r) { return !(r.nhan_vien === 'E4' && r.ngay === '2026-12-24'); });
kq.ban = { E4: ['2026-12-22', '2026-12-24'], E2: ['2026-12-24'] };
tuan['vagabond.de_xuat_lich.de_xuat'] = { message: { da: 31, bo: 0, nhan: 2, thieu: [
  { ten_ca: 'Full Sáng', ten_ngay: 'Thứ Bảy 26/12', thieu: 1, mod: 1, vi_sao: '1 người báo bận hoặc nghỉ, 1 người đã đủ ca trong tuần', bo_phan: 'Thu ngân' },
  { ten_ca: 'Full Tối', ten_ngay: 'Thứ Năm 24/12', thieu: 1, mod: 0, vi_sao: '2 người báo bận hoặc nghỉ, 1 người đã có ca hôm đó', bo_phan: 'Pha chế' }],
  sat: [{ ten: 'Mỹ Tiên', ngay: ['25/12'] }], chua_bao: ['Lan Chi'], chua_xep: ['Gia Hân'], chua_khai: [] } };
var bp = chep(goc('tl-bo-phan').du_lieu);
Object.assign(bp['vagabond.cham_cong.cai_dat_xem'].message.cd.bo_phan['PV - TV'], { mod_mo: 1, can_ca: 1, toi_da_ca: 2 });

module.exports = [
  { ten: 'dx-bao-ban', cho: '.gwrap', du_lieu: dangKy({}, []), mo: async function (t) { await goc('tl-dang-ky').mo(t); await t.click('[data-dkban]:not([disabled])'); await t.waitForTimeout(300); } },
  { ten: 'dx-da-bao', cho: '.gwrap', du_lieu: dangKy({ da_bao: 1 }, [2, 5]), mo: goc('tl-dang-ky').mo },
  { ten: 'dx-het-han', cho: '.gwrap', du_lieu: dangKy({ da_bao: 1, mo_ban: 0 }, [2]), mo: goc('tl-dang-ky').mo },
  { ten: 'dx-bang-tuan', cho: '.gwrap', du_lieu: tuan, mo: goc('xt-ca-tuan').mo },
  { ten: 'dx-hoi', cho: '.gwrap', du_lieu: tuan, mo: async function (t) { await goc('xt-ca-tuan').mo(t); await t.setViewportSize({ width: t.viewportSize().width, height: 844 }); await t.click('[data-xldx]'); await t.waitForTimeout(500); } },
  { ten: 'dx-ket-qua', cho: '.gwrap', du_lieu: tuan, mo: async function (t) { await goc('xt-ca-tuan').mo(t); await t.setViewportSize({ width: t.viewportSize().width, height: 844 }); await t.click('[data-xldx]'); await t.waitForTimeout(400); await t.locator('button:has-text("Đề xuất lịch")').last().click(); await t.waitForTimeout(900); } },
  { ten: 'dx-cai-dat', cho: '.gwrap', du_lieu: bp, mo: goc('tl-bo-phan').mo }
];
