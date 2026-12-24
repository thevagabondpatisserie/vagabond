/* v1026: phiếu trả trước nhà cung cấp trong Lô chi: chip lọc, lệnh trong lô, dòng nhắc trên phiếu chi.
 * Dữ liệu bịa.
 *   node cong_cu/ui_b/chup.cjs --kich-ban cong_cu/ui_b/kich_ban_lo_chi_tra_truoc_1020.cjs --che-do bat --khung 390x844 --ra /tmp/anh1020
 */
'use strict';
var goc = require('./kich_ban_lo_chi_780.cjs'), tt = require('./kich_ban_837_tra_truoc_app.cjs');
var nen = goc[0].du_lieu;
var LO = JSON.parse(JSON.stringify(goc.filter(function (k) { return k.ten === 'v780-lo-chi-dong'; })[0].du_lieu['vagabond.lo_chi.chi_tiet'].message));
var d1 = LO.dong[0];
Object.assign(d1, { la_phieu_chi: 1, ho_so: 'APP-261210-000999', ten_ncc: 'CÔNG TY TNHH SẢN XUẤT THƯƠNG MẠI MẪU', ten_nhan: 'CONG TY TNHH SAN XUAT THUONG MAI MAU',
  so_tien: 5508000, noi_dung: 'VAGABOND APP 261210 000999 TRA TRUOC CONG TY TNHH SAN XUAT', ket_qua: 'Can xem', nhan_kq: 'Cần xem', chap_nhan: false, khai_tk: false,
  ly_do: [{ muc: 'Can xem', nhan: 'Cần xem', cau: 'Đơn mua DMH-2026-00999 đã có hoá đơn (30% giá trị). Kiểm hoá đơn đó chưa trả qua hồ sơ công nợ, tránh trả hai lần.' }],
  nhac: ['Trả trước theo đơn mua DMH-2026-00999, hoá đơn về sau thì cấn trừ.', 'Khoản trả trước không có thư báo tự gửi: chuyển xong bấm Chia sẻ UNC.'] });
var UV = [
  { ho_so: 'APP-261210-000999', ten_ncc: 'CÔNG TY TNHH SẢN XUẤT THƯƠNG MẠI MẪU', so_tien: 5508000, nhom: 'tt', loai_nhan: 'Trả trước', nhan: 'Chờ giám đốc duyệt', trang_thai: 'Cho giam doc', co_tk: true, tk_chi: 'MB mẫu' },
  { ho_so: 'APP-261210-000998', ten_ncc: 'Hộ kinh doanh Mẫu', so_tien: 1250000, nhom: 'ncc', nhan: 'Giám đốc đã duyệt', trang_thai: 'Da duyet', co_tk: true, tk_chi: '' },
  { ho_so: 'APP-261210-000997', ten_ncc: 'Nhân viên Mẫu', so_tien: 320000, nhom: 'hu', loai_nhan: 'Hoàn ứng không HĐ', nhan: 'Chờ giám đốc duyệt', trang_thai: 'Cho giam doc', co_tk: true, tk_chi: '' }];
var dl = Object.assign({}, nen, { 'vagabond.lo_chi.chi_tiet': { message: LO }, 'vagabond.lo_chi.ung_vien': { message: { rows: UV } } });
async function moDs(t) {
  await t.click('.gt[data-nhom="KT"]');
  await t.waitForSelector('[data-go="APPTT"]');
  await t.click('[data-go="APPTT"]');
  await t.waitForSelector('#hsLoChi');
  await t.click('#hsLoChi');
  await t.waitForTimeout(500);
}
var goc837 = tt.filter(function (k) { return k.ten === 'v837-tra-truoc-cho-gd' || /cho-g/.test(k.ten); })[0] || tt[tt.length - 1];
var dlPhieu = Object.assign({}, goc837.du_lieu);
var cd = JSON.parse(JSON.stringify(dlPhieu['vagabond.duyet_chi.chuoi_duyet']));
cd.message.lo = 'LC-261210-002';
dlPhieu['vagabond.duyet_chi.chuoi_duyet'] = cd;
module.exports = [
  { ten: 'v1026-lap-lo', cho: '.gwrap', du_lieu: dl, mo: async function (t) { await moDs(t); await t.click('#lcMoi'); await t.waitForSelector('[data-uv]'); await t.click('[data-uv="APP-261210-000999"]'); await t.waitForTimeout(400); } },
  { ten: 'v1026-lenh-tra-truoc', cho: '.gwrap', du_lieu: dl, mo: async function (t) { await moDs(t); await t.click('[data-lc="LC-261210-002"]'); await t.waitForTimeout(600); await t.click('[data-lcd="APP-261210-000999"]'); await t.waitForTimeout(400); } },
  { ten: 'v1026-phieu-trong-lo', cho: '.gwrap', du_lieu: dlPhieu, mo: goc837.mo }
];
