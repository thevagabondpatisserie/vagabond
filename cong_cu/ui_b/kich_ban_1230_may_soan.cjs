'use strict';
/* v1230: Sao kê chưa có chứng từ, máy soạn thêm lô chi, thẻ Visa, khách trả theo số hoá đơn. ĐÚNG app_bep.js, máy chủ giả, dữ liệu bịa.
 *   node cong_cu/ui_b/chup.cjs --kich-ban cong_cu/ui_b/kich_ban_1230_may_soan.cjs --che-do bat --khung 390x844 --ra /tmp/anh1230
 */
var MB = '11211 - Tiền gửi MB Mẫu - TV', LO = 'Lô chi LC-990101-001: 1 hồ sơ đã duyệt, máy ghi nhận được khi đủ uỷ nhiệm chi; 1 hồ sơ còn chờ duyệt.';
function d(name, them) {
  return Object.assign({ name: name, chieu: 'ra', ngay: '2026-12-28', nhan_ngan_hang: 'MB · 0000', tk: MB, but_toan_duoc: 0, doi_tac: '', may_soan: 1, soan: [], viec: '' }, them);
}
var ROWS = [
  d('BT-1', { tien: 73905000, mo_ta: 'VAGABOND TT Lo LC-990101-001 2 GD 0000000001', nhom: 'lo_chi', ten_nhom: 'Lô chi MB đã trừ tiền', cach: 'lo', viec: LO, may_viec: LO }),
  d('BT-2', { tien: 1000000, mo_ta: 'RetailVISADN-800002-1000000-VND-600000000002-ZALO KIEM THU-The 000000001', nhom: 'the', ten_nhom: 'Trừ thẻ Visa (Meta, phần mềm, phí ngoại tệ)', but_toan_duoc: 1, cach: 'the',
    viec: 'Đơn vị đã từng ghi sổ thì máy soạn sẵn; đơn vị mới thì kế toán lập bút toán một lần rồi bấm Gắn sao kê.', may_viec: 'Cùng tài khoản với mọi lần ghi sổ trước của ZALO KIEM THU.',
    soan: [{ tk: '6417 - Chi phí mẫu - TV', no: 1000000, co: 0, nhan: '6417 - Chi phí mẫu' }, { tk: MB, no: 0, co: 1000000, nhan: 'MB · 0000' }] }),
  d('BT-3', { chieu: 'vao', tien: 4275000, mo_ta: 'CTY KIEM THU VAT 1234 T12 2026', nhom: 'khac', ten_nhom: 'Chưa rõ nguồn', but_toan_duoc: 1, cach: 'thu', viec: 'Kế toán xác định từng khoản.',
    may_viec: 'Khách trả đúng số còn nợ của hoá đơn SI-MAU-0001. Máy lập phiếu thu nháp; đính ảnh chuyển khoản khách gửi rồi ghi sổ.' })];
var KQ = { moc: '2026-11-01', lap_duoc: 1, duyet_duoc: 1, so_dong: 3, so_ngay: 0, con_nua: 0, tong: { vao: 4275000, ra: 74905000 }, dem_chieu: { '': 3, vao: 1, ra: 2 },
  dem_nhom: [{ ma: 'lo_chi', ten: 'Lô chi MB', so: 1 }, { ma: 'the', ten: 'Thẻ', so: 1 }, { ma: 'khac', ten: 'Chưa rõ', so: 1 }], rows: ROWS, may_soan: { so: 3, tien: 79180000 } };
function m(ten, them) {
  return { ten: ten, cho: '.gwrap', du_lieu: {
    'vagabond.sao_ke_cho.danh_sach': { message: KQ },
    'vagabond.sao_ke_duyet.duyet_loat': { message: { so_ok: 2, so_loi: 1, rows: [
      { name: 'BT-1', ok: 1, ma: 'LC-990101-001', nhan: 'Lô LC-990101-001: 1 hồ sơ đã ghi nhận, 1 chưa. APP-990101-000002: Hồ sơ chưa được giám đốc duyệt.' },
      { name: 'BT-2', ok: 0, loi: 'Kỳ này đã khoá sổ.' }, { name: 'BT-3', ok: 1, ma: 'PE-MAU', nhan: 'Đã lập phiếu thu nháp PE-MAU, chờ ảnh chuyển khoản khách gửi' }] } }
  }, mo: async function (t) { await t.waitForTimeout(500); await t.click('.gt[data-nhom="KT"]'); await t.waitForSelector('[data-go="SKCHO"]'); await t.click('[data-go="SKCHO"]'); await t.waitForSelector('[data-skc]'); await them(t); await t.waitForTimeout(500); } };
}
function dong(i) { return async function (t) { await t.click('[data-skc="' + i + '"]'); await t.waitForSelector('#skcDuyet'); }; }
module.exports = [
  m('1230-1-danh-sach', async function () {}),
  m('1230-2-lo', dong(0)), m('1230-3-the', dong(1)), m('1230-4-hoa-don', dong(2)),
  m('1230-5-loat', async function (t) { await t.click('#skcLoat'); await t.waitForSelector('#skcLoatOk'); }),
  m('1230-6-ket-qua', async function (t) { await t.click('#skcLoat'); await t.waitForSelector('#skcLoatOk'); await t.click('#skcLoatOk'); await t.waitForSelector('[data-hkok]'); await t.click('[data-hkok]');
    await t.waitForFunction(function () { return /Quay lại danh sách/.test(document.body.textContent); }); })
];
