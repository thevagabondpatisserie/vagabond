'use strict';
/* v1348: Sao kê chưa có chứng từ, máy nhận phí ngân hàng, hoá đơn mua, bút toán có sẵn. ĐÚNG app_bep.js, máy chủ giả, dữ liệu bịa.
 *   node cong_cu/ui_b/chup.cjs --kich-ban cong_cu/ui_b/kich_ban_1339_tien_ra.cjs --che-do bat --khung 390x844 --ra /tmp/anh1339
 */
var MB = '11211 - Tiền gửi MB Mẫu - TV', LO = 'Lô chi LC-990101-001: 1 hồ sơ đã duyệt, máy ghi nhận được khi đủ uỷ nhiệm chi; 1 hồ sơ còn chờ duyệt.';
function d(name, them) {
  return Object.assign({ name: name, chieu: 'ra', ngay: '2026-12-28', nhan_ngan_hang: 'MB · 0000', tk: MB, but_toan_duoc: 0, doi_tac: '', may_soan: 1, soan: [], viec: '' }, them);
}
var GAN = 'Bút toán PKT-990101-000001 đã ghi sổ đúng khoản này, chỉ còn thiếu bước gắn sao kê. Máy gắn vào bút toán đó, không lập thêm.';
var PHI = 'Phí ngân hàng, số tham chiếu CHG00001MAU1. Cấn vào hoá đơn PI-MAU-1 của ngân hàng.';
var HD = 'Đúng số còn nợ của duy nhất hoá đơn PI-MAU-2 số 00000077 của Nhà cung cấp Mẫu, ngày 26/12/2026.', DUYET = 'Máy đã soạn sẵn. Kế toán kiểm rồi bấm Duyệt và ghi sổ.';
var ROWS = [
  d('BT-1', { tien: 2300000, mo_ta: 'CT KIEM THU', nhom: 'khac', ten_nhom: 'Chưa rõ nội dung', but_toan_duoc: 1, cach: 'gan', viec: GAN, may_viec: GAN }),
  d('BT-2', { tien: 60000, mo_ta: 'BankAPINotify', nhom: 'khac', ten_nhom: 'Chưa rõ nội dung', but_toan_duoc: 1, cach: 'phi_nh', viec: DUYET, may_viec: PHI,
    soan: [{ tk: '331 - Phải trả mẫu - TV', no: 60000, co: 0, nhan: '331 - Phải trả mẫu · NGÂN HÀNG MẪU' }, { tk: MB, no: 0, co: 60000, nhan: 'MB · 0000' }] }),
  d('BT-3', { tien: 2626000, mo_ta: 'S0000001 - Trace 1', nhom: 'khac', ten_nhom: 'Chưa rõ nội dung', but_toan_duoc: 1, cach: 'hd_mua', viec: DUYET, may_viec: HD,
    soan: [{ tk: '3311 - Phải trả mẫu - TV', no: 2626000, co: 0, nhan: '3311 - Phải trả mẫu · Nhà cung cấp Mẫu' }, { tk: MB, no: 0, co: 2626000, nhan: 'MB · 0000' }] })];
var KQ = { moc: '2026-11-01', lap_duoc: 1, duyet_duoc: 1, so_dong: 3, so_ngay: 0, con_nua: 0, tong: { vao: 0, ra: 4986000 }, dem_chieu: { '': 3, vao: 0, ra: 3 },
  dem_nhom: [{ ma: 'khac', ten: 'Chưa rõ', so: 3 }], rows: ROWS, may_soan: { so: 3, tien: 4986000 } };
function m(ten, them) {
  return { ten: ten, cho: '.gwrap', du_lieu: {
    'vagabond.sao_ke_cho.danh_sach': { message: KQ }
  }, mo: async function (t) { await t.waitForTimeout(500); await t.click('.gt[data-nhom="KT"]'); await t.waitForSelector('[data-go="SKCHO"]'); await t.click('[data-go="SKCHO"]'); await t.waitForSelector('[data-skc]'); await them(t); await t.waitForTimeout(500); } };
}
function dong(i) { return async function (t) { await t.click('[data-skc="' + i + '"]'); await t.waitForSelector('#skcDuyet'); }; }
module.exports = [m('1339-1-danh-sach', async function () {}), m('1339-2-gan', dong(0)), m('1339-3-phi', dong(1)), m('1339-4-hoa-don', dong(2)),
  m('1339-5-loat', async function (t) { await t.click('#skcLoat'); await t.waitForSelector('#skcLoatOk'); })];
