/* v964: lịch tháng, quý trong Kế hoạch marketing, chụp bằng ĐÚNG app_bep.js với máy chủ giả. Dữ liệu bịa.
 *   node cong_cu/ui_b/chup.cjs --kich-ban cong_cu/ui_b/kich_ban_964_lich_ky.cjs --che-do bat --khung 390x844 --ra /tmp/anh964
 */
'use strict';
var KB = require('./kich_ban_954_ke_hoach.cjs'), GOC = KB[1], P = 'vagabond.ke_hoach_marketing.lich_ky', HN = '2027-01-12';
var TT = ['Đã đăng', 'Đã hẹn giờ', 'Nháp', 'Chờ duyệt'], TEN = ['Croissant bơ buổi sáng', 'Hộp quà Tết mẫu có tên khá dài để thử xuống dòng', 'Hậu trường bếp lúc 5 giờ', 'Bánh kem dâu'];
function ky(quy) {
  var ds = [], i = 0;
  for (var d = new Date('2027-01-01T00:00:00Z'), het = new Date(quy ? '2027-04-01T00:00:00Z' : '2027-02-01T00:00:00Z'); d < het; d.setUTCDate(d.getUTCDate() + 1), i++) {
    var n = d.toISOString().slice(0, 10), qua = n < HN, so = qua ? (i % 3 ? 1 : 0) : i < 24 ? (i % 4 === 1 ? 2 : i % 5 === 0 ? 1 : 0) : (i % 11 === 0 ? 1 : 0), bai = [];
    for (var b = 0; b < so; b++) bai.push({ name: 'BD-GIA-' + i + b, tieu_de: TEN[(i + b) % 4], gio: b ? '19:30' : '07:30', trang_thai: qua ? TT[0] : TT[1 + (i + b) % 3], kieu: 'Bài đăng', hieu: 'vagabond' });
    var chac = bai.some(function (x) { return x.trang_thai === TT[0] || x.trang_thai === TT[1]; });
    ds.push({ ngay: n, muc: chac ? 'chac' : bai.length ? 'dang_soan' : qua ? 'qua' : 'trong', bai: bai, gio: '11:30', dip: [], ke_hoach: [],
      viec: i % 9 === 4 ? [{ ma: 'KHM-GIA-1', ke_hoach: 'Quà Tết Nguyên đán', ten: 'Chụp ảnh hộp quà, phong bì', xong: 0 }, { ma: 'KHM-GIA-1', ke_hoach: 'Quà Tết Nguyên đán', ten: 'Viết loạt bài mở bán', xong: 1 }] : [] });
  }
  var dip = { '2027-01-01': 'Tết Dương lịch', '2027-01-30': 'Ông Công Ông Táo', '2027-02-06': 'Tết Nguyên đán', '2027-02-14': 'Valentine', '2027-03-03': 'Ngày đôi 3.3', '2027-03-08': 'Quốc tế Phụ nữ' };
  ds.forEach(function (n) { if (dip[n.ngay]) n.dip = [{ ten: dip[n.ngay], mau: 'letang' }]; });
  return { message: { xem: quy ? 'quy' : 'thang', moc: '2027-01-01', ten: quy ? 'Quý 1/2027' : 'Tháng 01/2027', truoc: '2026-10-01', sau: '2027-04-01', hom_nay: HN, hieu: '', ngay: ds, so_trong: ds.filter(function (x) { return x.muc === 'trong'; }).length,
    ke_hoach_mo: [{ name: 'KHM-GIA-1', ten: 'Quà Tết Nguyên đán', ngay: '2027-02-06' }, { name: 'KHM-GIA-2', ten: 'Valentine mẫu', ngay: '2027-02-14' }] } };
}
function sach(quy) { var r = Object.assign({}, GOC.du_lieu); r[P] = ky(quy); return r; }
async function lich(t) { await GOC.mo(t); await t.click('[data-kmkmuc="lich"]'); await t.waitForSelector('[data-kmkng]'); await t.waitForTimeout(500); }
async function ngay(t, n) { await lich(t); await t.click('[data-kmkng="' + n + '"]'); await t.waitForSelector('.shb'); await t.waitForTimeout(400); }
module.exports = [
  { ten: 'v964-1-thang', cho: '.gwrap', du_lieu: sach(0), mo: lich },
  { ten: 'v964-2-quy', cho: '.gwrap', du_lieu: sach(1), mo: async function (t) { await lich(t); await t.click('[data-kmklx="quy"]'); await t.waitForTimeout(600); } },
  { ten: 'v964-3-ngay-trong', cho: '.gwrap', du_lieu: sach(0), mo: function (t) { return ngay(t, '2027-01-14'); } },
  { ten: 'v964-4-ngay-co-bai', cho: '.gwrap', du_lieu: sach(0), mo: function (t) { return ngay(t, '2027-01-23'); } },
  { ten: 'v964-5-chon-ke-hoach', cho: '.gwrap', du_lieu: sach(0), mo: async function (t) { await ngay(t, '2027-01-14'); await t.click('[data-kmknviec]'); await t.waitForSelector('.shi'); await t.waitForTimeout(400); } }
];
