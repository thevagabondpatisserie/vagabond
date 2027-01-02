/* v1303: phiếu hoàn tiền khách trong Lô chi: chip lọc, lệnh trong lô, dòng nhắc trên phiếu hoàn. Dữ liệu bịa.
 *   node cong_cu/ui_b/chup.cjs --kich-ban cong_cu/ui_b/kich_ban_lo_chi_hoan_tien_1303.cjs --che-do bat --khung 390x844 --ra /tmp/anh1303
 */
'use strict';
var goc = require('./kich_ban_lo_chi_780.cjs'), ht = require('./kich_ban_1239_soat_hoan_tien.cjs');
var LO = JSON.parse(JSON.stringify(goc.filter(function (k) { return k.ten === 'v780-lo-chi-dong'; })[0].du_lieu['vagabond.lo_chi.chi_tiet'].message));
var MA = 'HT-990101-000001';
Object.assign(LO.dong[0], { la_hoan_tien: 1, la_phieu_chi: 0, ho_so: MA, ten_ncc: 'KHACH MAU MOT', ten_nhan: 'KHACH MAU MOT', so_tien: 412000,
  noi_dung: 'THE VAGABOND HOAN TIEN HDB-99-01-00077 ' + MA, ket_qua: 'Can xem', nhan_kq: 'Cần xem', chap_nhan: false, khai_tk: false, nhan_hs: 'Chờ chi',
  ly_do: [{ muc: 'Can xem', nhan: 'Cần xem', cau: 'Tài khoản nhận: chưa có chat của khách trong Madeleine nên chưa đối chiếu được.' }],
  nhac: ['Ghi nhận xong, Sales nhận tin và lấy uỷ nhiệm chi trên phiếu hoàn để gửi khách.'] });
var UV = [
  { ho_so: MA, ten_ncc: 'KHACH MAU MOT', so_tien: 412000, nhom: 'ht', loai_nhan: 'Hoàn tiền khách', nhan: 'Chờ chi', trang_thai: 'Da duyet', co_tk: true, tk_chi: 'MB mẫu' },
  { ho_so: 'APP-990101-000998', ten_ncc: 'Hộ kinh doanh Mẫu', so_tien: 1250000, nhom: 'ncc', nhan: 'Giám đốc đã duyệt', trang_thai: 'Da duyet', co_tk: true, tk_chi: '' }];
var dl = Object.assign({}, goc[0].du_lieu, { 'vagabond.lo_chi.chi_tiet': { message: LO }, 'vagabond.lo_chi.ung_vien': { message: { rows: UV } } });
dl['vagabond.ho_so_tt.danh_sach_apptt'] = dl['vagabond.ho_so_tt.danh_sach'] || { message: { rows: [], nhan: {}, quyen: { fin: 1 } } };
async function moDs(t) {
  await t.click('.gt[data-nhom="KT"]');
  await t.waitForSelector('[data-go="APPTT"]');
  await t.click('[data-go="APPTT"]');
  await t.waitForSelector('#hsLoChi');
  await t.click('#hsLoChi');
  await t.waitForTimeout(500);
}
var g = ht.filter(function (k) { return k.ten === 'v1239-nen-chi'; })[0], dlP = JSON.parse(JSON.stringify(g.du_lieu));
Object.keys(dlP).forEach(function (k) { if (/hoan_tien\.chi_tiet/.test(k)) dlP[k].message.lo_chi = 'LC-990101-002'; });
module.exports = [
  { ten: 'v1303-lap-lo', cho: '.gwrap', du_lieu: dl, mo: async function (t) { await moDs(t); await t.click('#lcMoi'); await t.waitForSelector('[data-uv]'); await t.click('[data-uv="' + MA + '"]'); await t.waitForTimeout(400); } },
  { ten: 'v1303-lenh-hoan-tien', cho: '.gwrap', du_lieu: dl, mo: async function (t) { await moDs(t); await t.click('[data-lc="LC-261210-002"]'); await t.waitForTimeout(600); await t.click('[data-lcd="' + MA + '"]'); await t.waitForTimeout(400); } },
  { ten: 'v1303-phieu-trong-lo', du_lieu: dlP, mo: g.mo }
];
