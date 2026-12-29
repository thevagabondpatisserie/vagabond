/* v1180: thả tệp MB ở danh sách lô, thẻ Kết quả chuyển từ MB theo từng lần chuyển. Dữ liệu bịa.
 *   node cong_cu/ui_b/chup.cjs --kich-ban cong_cu/ui_b/kich_ban_lo_chi_1180.cjs --che-do bat --khung 390x844 --ra /tmp/anh1180
 */
'use strict';
var mb = require('./kich_ban_lo_chi_848.cjs').filter(function (k) { return k.ten === 'v848-ket-qua-mb'; })[0];
var KHOA = 'vagabond.lo_chi.chi_tiet';
var LO = JSON.parse(JSON.stringify(mb.du_lieu[KHOA].message));
LO.mb = { ref4: '0002', thanh_cong: LO.dong.length - 1, so_dong: LO.dong.length, luc: '2026-12-29 14:17:00', loi: [] };
LO.dot = [{ ref4: '0001', ngay: '2026-12-28', tien: 48250000, so_lenh: 2, ro: 1, tk: 'MB ···0101', unc: 2, co_bang: 0 },
  { ref4: '0002', ngay: '2026-12-28', tien: 28506712, so_lenh: 2, ro: 1, tk: 'MB ···0202', unc: 1, co_bang: 0 },
  { ref4: '0003', ngay: '2026-12-29', tien: 1250000, so_lenh: 0, ro: 0, tk: 'MB ···0202', unc: 0, co_bang: 0 }];
LO.unc_lo = { ten: 'UNC_dot_2.zip', url: '#', luc: '2026-12-29 14:17:00', boi: 'kt', cu: [{ ten: 'UNC_dot_1.zip', url: '#' }] };
var DS = Object.assign({}, mb.du_lieu);
DS['upload_file'] = { message: { name: 'F1', file_name: 'unc.pdf', file_url: '/private/files/unc.pdf' } };
DS['vagabond.ho_so_bo_sung.nen_tep'] = { message: { ma: 'F1', ten: 'unc.pdf', url: '/x' } };
DS['vagabond.lo_chi.nap_tep_mb'] = { message: { lo: [{ ma: 'LC-261228-001', ok: 1, cau: 'LC-261228-001: 20/20 lệnh thành công, đính mới 20 tờ UNC, đủ UNC.', loi: [] },
  { ma: 'LC-261229-001', ok: 1, cau: 'LC-261229-001: 3/5 lệnh thành công, đính mới 3 tờ UNC, còn thiếu 2 tờ.', loi: [] }],
  bo: ['1 tờ UNC mang số tham chiếu ···0009 chưa có tiền ra trên sao kê nên chưa đính. Đợi sao kê về rồi tải lại.'], khong_doc: 0 } };
async function moDs(t) {
  await t.click('.gt[data-nhom="KT"]'); await t.waitForSelector('[data-go="APPTT"]'); await t.click('[data-go="APPTT"]');
  await t.waitForSelector('#hsLoChi'); await t.click('#hsLoChi'); await t.waitForSelector('#lcTha'); await t.waitForTimeout(400);
}
async function tha(t) {
  await moDs(t);
  var cho = t.waitForEvent('filechooser');
  await t.click('#lcTha');
  await (await cho).setFiles({ name: 'unc.pdf', mimeType: 'application/pdf', buffer: Buffer.from('%PDF-1.4 gia') });
  await t.waitForTimeout(1200);
}
var L = Object.assign({}, mb.du_lieu); L[KHOA] = { message: LO };
[DS, L].forEach(function (x) { x['vagabond.ho_so_tt.danh_sach_apptt'] = x['vagabond.ho_so_tt.danh_sach'] || { message: { rows: [], nhan: {}, quyen: { fin: 1 } } }; });
module.exports = [
  { ten: 'v1180-danh-sach', cho: '.gwrap', mo: moDs, du_lieu: DS },
  { ten: 'v1180-tha-tep', cho: '.gwrap', mo: tha, du_lieu: DS },
  { ten: 'v1180-tung-lan-chuyen', cho: '.gwrap', mo: mb.mo, du_lieu: L }
];
