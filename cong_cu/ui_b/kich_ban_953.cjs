/* v953: kịch bản máy chụp phần nhân viên tự nhận ca, nhường ca. Dữ liệu bịa cho việc chụp.
 *
 *   node cong_cu/ui_b/chup.cjs --ra /tmp/anh --che-do bat --khung 390x844,1366x860 --kich-ban cong_cu/ui_b/kich_ban_953.cjs
 */
'use strict';

var NS = require('./kich_ban_nhan_su.cjs');
function goc(ten) { return NS.filter(function (m) { return m.ten === ten; })[0]; }
function chep(x) { return JSON.parse(JSON.stringify(x)); }
var DK = goc('v706-dang-ky-ca'), LLV = goc('lich-lam-viec'), BP = goc('v706-bo-phan-mot'), XT = require('./kich_ban_950.cjs')[0];

var dk = chep(DK.du_lieu), m = dk['vagabond.cham_cong.dang_ky_xem'].message;
Object.assign(m, { tu_lo: 1, gio_toi_da: 48, gio_tuan: '16', da_dk: [], cho: {}, lich: [{ ngay: '2026-12-07', ten_ca: 'Full Sáng', gio: '06:00 - 14:30', trang_thai: 'Đã gửi' }, { ngay: '2026-12-09', ten_ca: 'Full Tối', gio: '14:30 - 22:00', trang_thai: 'Đã gửi' }] });
m.ngay.forEach(function (d, i) { ['fs|d1', 'ft|d1'].forEach(function (k, j) {
  var co = m.lich.some(function (l) { return l.ngay === d.ngay; });
  m.cho[d.ngay + '#' + k] = { thieu: (i + j) % 3, mo: i === 6 ? 0 : 1, ly_do: co ? 'Hôm đó bạn đã có ca.' : d.nghi ? 'Bạn đã được duyệt nghỉ ngày này.' : '', cua_toi: null };
}); });
m.cho['2026-12-07#fs|d1'].cua_toi = { ma: 'A1', nhuong: 0 };
m.cho['2026-12-09#ft|d1'].cua_toi = { ma: 'A2', nhuong: 1 };

var lv = chep(LLV.du_lieu), l = lv['vagabond.cham_cong.lich_toi'].message;
Object.assign(l, { tu_lo: 1, ca_moi: [{ ma: 'N1', ten_ngay: 'Thứ Sáu 04/12', ten_ca: 'Full Tối', gio: '12:30 - 21:00', diem: '', ho_ten: 'Trần Mẫu Ngọc', gio_sau: '40', gio_toi_da: 48 }],
  da_nhuong: [{ ma: 'N2', ten_ngay: 'Thứ Bảy 05/12', ten_ca: 'Full Sáng', gio: '06:00 - 14:30', ho_ten: 'Lê Mẫu Hân' }] });
l.dong.forEach(function (r) { r.k = r.chu === 'Sắp tới' ? 'sap_toi' : 'khac'; });
l.dong.push({ ma: 'L5', ten_ngay: 'Chủ Nhật 06/12', ten_ca: 'Full Sáng', gio: '06:00 - 14:30', diem: 'Điểm Mẫu', k: 'sap_toi', chu: 'Sắp tới', mau: 'x', nhuong: 1 });

/* Nhiều ca đang nhường, đã nhường: phải thu gọn, không đẩy ca của mình xuống. */
var lvNhieu = chep(lv), ln = lvNhieu['vagabond.cham_cong.lich_toi'].message;
function lap(x, n) { return Array.from({ length: n }, function (_, i) { return Object.assign({}, x, { ma: x.ma + i }); }); }
ln.ca_moi = lap(l.ca_moi[0], 5); ln.da_nhuong = lap(l.da_nhuong[0], 24);

var bp = Object.assign(chep(goc('v712-cai-dat-gom').du_lieu), chep(BP.du_lieu)), cd = bp['vagabond.cham_cong.cai_dat_xem'].message;
cd = cd.cd; cd.bo_phan = cd.bo_phan || {}; cd.bo_phan['PV - TV'] = Object.assign({ phu_trach: [], toi_da: 1 }, cd.bo_phan['PV - TV'], { tu_lo: 1, gio_tuan: 48 });

var xl = chep(XT.du_lieu), x = xl['vagabond.cham_cong.xep_lich_xem'].message;
x.dong[3].nhuong = 1; x.dong[3].ngay = '2026-12-24'; x.dong[8].nhuong_tu_ten = 'Đức Anh'; x.dong.filter(function (r) { return r.ngay === '2026-12-22'; })[0].nghi_ca = 1;

async function cao(t) {
  var h = await t.evaluate(function () { var v = document.getElementById('vgbBody'); return v ? v.scrollHeight - v.clientHeight : 0; }), s = t.viewportSize();
  if (h > 0) { await t.setViewportSize({ width: s.width, height: Math.min(s.height + h + 8, 2600) }); await t.waitForTimeout(300); }
}
module.exports = [
  { ten: 'tl-dang-ky', cho: '.gwrap', du_lieu: dk, mo: async function (t) { await DK.mo(t); await cao(t); } },
  { ten: 'tl-lich', cho: '.gwrap', du_lieu: lv, mo: async function (t) { await LLV.mo(t); await cao(t); } },
  { ten: 'tl-lich-nhieu', cho: '.gwrap', du_lieu: lvNhieu, mo: async function (t) { await LLV.mo(t); await cao(t); } },
  { ten: 'tl-mo-ca', cho: '.gwrap', du_lieu: lv, mo: async function (t) { await LLV.mo(t); await t.click('[data-llvca="L2"]'); await t.waitForTimeout(500); } },
  { ten: 'tl-bo-phan', cho: '.gwrap', du_lieu: bp, mo: async function (t) {
    await goc('v712-cai-dat-gom').mo(t); await t.waitForSelector('[data-nsgmo]'); await t.getByText('Bộ phận và người phụ trách').first().click();
    await t.waitForSelector('[data-cdcbp="PV - TV"]'); await t.click('[data-cdcbp="PV - TV"]'); await t.waitForTimeout(400); await cao(t);
  } },
  { ten: 'tl-xep-lich', cho: '.gwrap', du_lieu: xl, mo: async function (t) { await goc('xep-lich').mo(t); await cao(t); } }
];
