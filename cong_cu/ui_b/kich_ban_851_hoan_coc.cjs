/* v851: Hoàn cọc khách đã chuyển vào TK cá nhân Giám đốc (anh Việt duyệt ảnh 16/12/2026).
 * Chụp bằng ĐÚNG app_bep.js, giao diện mới, máy chủ giả. Dữ liệu bịa.
 *   node cong_cu/ui_b/chup.cjs --kich-ban cong_cu/ui_b/kich_ban_851_hoan_coc.cjs --che-do bat --khung 390x844 --ra /tmp/anh851
 */
'use strict';
var KD = { message: { kho: ['Kho Tổng - TV'], nhom: [], vai: ['System Manager', 'Sales User'], toi: { full_name: 'Nguyễn Thử Nghiệm', bo_phan: 'Bán hàng' }, quyen_nen: null, ho_so_nv: null, cham_cong: {} } };
var LY = [
  { ma: 'tra_du', nhan: 'Đã trả đủ bằng đường khác', giai_thich: 'Khách hoặc công ty khách đã trả đủ đơn, hợp đồng vào tài khoản công ty, cọc thành tiền dư.' },
  { ma: 'khach_huy', nhan: 'Khách huỷ', giai_thich: 'Khách huỷ đặt, tiệm trả lại cọc.' },
  { ma: 'khac', nhan: 'Khác', giai_thich: 'Ghi rõ vì sao hoàn ở ô Diễn giải.' }];
var TK = [{ ma: 'TK mẫu', nhan: 'MB · 0000', ten: 'Tài khoản cá nhân mẫu' }, { ma: 'TK mẫu 2', nhan: 'OCB · 1111', ten: 'Tài khoản tạm ứng mẫu' }];
function phieu(tt) {
  return { name: 'HC-2026-00042', khach: 'KH-MAU', ten_khach: 'Công ty TNHH Mẫu', so_tien: 17760000, ly_do: 'tra_du',
    nhan_ly_do: 'Đã trả đủ bằng đường khác', dien_giai: '', trang_thai: tt,
    nhan_tt: { 'Cho chuyen': 'Chờ chuyển', 'Da ghi so': 'Đã ghi sổ' }[tt], ngan_hang: 'Ngân hàng Mẫu', so_tk: '0123456789',
    ten_tk: 'NGUYEN VAN MAU', noi_dung_ck: 'THE VAGABOND HOAN COC HC202600042', can_cu: 'Hợp đồng HĐ-2612-0014 đã thu đủ 30.551.000 đ',
    canh_bao: '', phieu_ghi_so: tt === 'Da ghi so' ? 'ACC-JV-2026-00999' : '', gd_ra: tt === 'Da ghi so' ? 'ACC-BTN-2026-00999' : '',
    ngay: '2026-12-16', ngay_ghi_so: tt === 'Da ghi so' ? '2026-12-16 15:47' : '', nguoi_gui: 'sales@mau.thu', ly_do_huy: '',
    so_anh: 0, la_ke_toan: 1, sao_ke: [], tk_gd: TK[0] };
}
function so(cho) {
  return { message: { khach: 'KH-MAU', ten: 'Công ty TNHH Mẫu', da_nap: 17760000, da_tru: 0, da_hoan: 0, con_chua_can: 17760000,
    cho_ghi_so: 0, giu_cho: 0, hoan_cho: cho ? 17760000 : 0, kha_dung: cho ? 0 : 17760000, kha_dung_tam: cho ? 0 : 17760000,
    la_ke_toan: 1, hoan_duoc: cho ? 0 : 17760000,
    coc_du: cho ? null : { name: 'HD1', ten: 'HĐ-2612-0014', gia_tri: 30551000, da_thu: 30551000 },
    hoan: cho ? [phieu('Cho chuyen')] : [],
    dong: (cho ? [{ loai: 'hoan', ngay: '2026-12-16', chung_tu: 'HC-2026-00042', doctype: 'Vagabond Hoan Coc', so: 17760000,
      ghi_chu: 'Hoàn cọc, chuyển trả từ TK cá nhân Giám đốc', trang_thai: 'Chờ chuyển', cho: 1 }] : []).concat([
      { loai: 'nap', ngay: '2026-12-07', chung_tu: 'ACC-JV-2026-00031', doctype: 'Journal Entry', so: 17760000,
        ghi_chu: 'Tài khoản cá nhân Giám đốc', trang_thai: 'Đã ghi sổ', cho: 0 }]) } };
}
/* v1023: khoản hoàn chuyển làm hai lệnh. */
function lenh(ma, tien, them) {
  return Object.assign({ name: ma, date: '2026-12-16', tien: tien, con_lai: tien, bank_account: 'TK mẫu', nhan_ngan_hang: 'MB · cá nhân Giám đốc',
    mo_ta: 'CONG TY MAU HOAN TIEN COC', reference_number: 'FT-MAU-' + ma, dung_duoc: 1, khop_ma: 0, dung_tien: 0 }, them || {});
}
var LENH = [lenh('BT-MAU-1', 6000000), lenh('BT-MAU-2', 11760000),
  lenh('BT-MAU-3', 2500000, { mo_ta: 'MUA DUNG CU', dung_duoc: 0, vi_sao_khong: 'Giao dịch đã được APP-MAU sử dụng.' })];
function daNoi() {
  return Object.assign(phieu('Da ghi so'), { sao_ke: LENH.slice(0, 2).map(function (g) { return { name: g.name, ngay: g.date, tien: g.tien, mo_ta: g.mo_ta, tham_chieu: g.reference_number }; }) });
}
function du(cho, tt) {
  return {
    'vagabond.nhan_su.khoi_dong': KD,
    'vagabond.tra_truoc_khach.so_khach': so(cho),
    'vagabond.hoan_coc.mo_form': { message: { khach: 'KH-MAU', ten: 'Công ty TNHH Mẫu', toi_da: 17760000, con_coc: 17760000,
      kha_dung: 17760000, giu_cho: 0, hoan_cho: 0, hop_dong_du: { name: 'HD1', ten: 'HĐ-2612-0014', gia_tri: 30551000, da_thu: 30551000 },
      tk_cu: null, ly_do: LY } },
    'vagabond.hoan_coc.chi_tiet': { message: phieu(tt || 'Cho chuyen') },
    'vagabond.hoan_coc.ung_vien_sao_ke': { message: { rows: LENH, so_tien: 17760000, chon_bo: 1, tong: 3, con_nua: 0,
      tai_khoan_sepay: [{ ma: 'TK mẫu', nhan: 'MB · cá nhân' }], chan_doan: { so_dong_quet: 3, so_ngay: 45 } } },
    'vagabond.hoan_coc.cac_tk_gd': { message: TK },
    'vagabond.hoan_coc.cac_ngan_hang': { message: ['Ngân hàng Mẫu', 'Ngân hàng Thử'] },
  };
}
function m(ten, d, chay) {
  return { ten: ten, du_lieu: d, mo: async function (t) { await t.waitForTimeout(800); await t.evaluate(chay); await t.waitForTimeout(900); } };
}
/* Hàm của app nằm trong vỏ hàm: chạy với --app là bản app_bep.js có thêm window.__hc chèn trước dòng đóng vỏ. */
module.exports = [
  m('hu-chon-phieu', du(false, 'Da ghi so'), function () {
    var ds = [1, 2, 3, 4, 5, 6, 7, 8, 9].map(function (i) { return { name: 'HC-2026-0004' + i, ten_khach: 'Công ty TNHH Mẫu ' + i, so_tien: i * 1000000, nhan_tt: 'Đã ghi sổ' }; });
    window.__hc('hu', { ngan_hang: 'MB', so_tk: '0000', tai_khoan: 'TK mẫu', rows: [], hoan_coc_cho: { so: 9, phieu: ds } });
    setTimeout(function () { document.getElementById('huHoanCoc').click(); }, 300); }),
  m('hu-nhac', du(false, 'Da ghi so'), function () { window.__hc('hu', { ngan_hang: 'MB', so_tk: '0000', tai_khoan: 'TK mẫu',
    rows: [{ ma_giao_dich: 'FT-MAU-1', ngay: '2026-12-16', so_tien: 6000000, noi_dung: 'CONG TY MAU HOAN TIEN COC' }],
    hoan_coc_cho: { so: 1, phieu: [{ name: 'HC-2026-00042', ten_khach: 'Công ty TNHH Mẫu', so_tien: 17760000, nhan_tt: 'Đã ghi sổ' }] } }); }),
  m('hc-so', du(false), function () { window.__hc('so', 'KH-MAU'); }),
  m('hc-form', du(false), function () { window.__hc('form', 'KH-MAU'); }),
  m('hc-phieu', du(true), function () { window.__hc('phieu', 'HC-2026-00042'); }),
  m('hc-so-cho', du(true), function () { window.__hc('so', 'KH-MAU'); }),
  m('hc-phieu-xong', du(true, 'Da ghi so'), function () { window.__hc('phieu', 'HC-2026-00042'); }),
  m('hc-chon-sao-ke', du(true, 'Da ghi so'), async function () {
    var doi = function (n) { return new Promise(function (r) { setTimeout(r, n); }); };
    window.__hc('phieu', 'HC-2026-00042'); await doi(500);
    document.getElementById('hcNoi').click(); await doi(500);
    document.querySelector('[data-gd="BT-MAU-1"]').click(); document.querySelector('[data-gd="BT-MAU-2"]').click();
  }),
  m('hc-phieu-ghi-so', du(true), async function () {
    window.__hc('phieu', 'HC-2026-00042'); await new Promise(function (r) { setTimeout(r, 500); });
    document.getElementById('hcGhiSo').scrollIntoView({ block: 'end' });
  }),
  m('hc-da-noi', Object.assign(du(true), { 'vagabond.hoan_coc.chi_tiet': { message: daNoi() } }), async function () {
    window.__hc('phieu', 'HC-2026-00042'); await new Promise(function (r) { setTimeout(r, 500); });
    document.getElementById('hcBoNoi').scrollIntoView({ block: 'end' });
  }),
  /* v1045: chưa chọn TK Giám đốc, kế toán chọn ngay trên phiếu. */
  m('hc-chua-tk', Object.assign(du(true), { 'vagabond.hoan_coc.chi_tiet': { message: Object.assign(phieu('Da ghi so'), { tk_gd: null }) } }), function () { window.__hc('phieu', 'HC-2026-00042'); }),
  m('hc-chon-tk', Object.assign(du(true), { 'vagabond.hoan_coc.chi_tiet': { message: Object.assign(phieu('Da ghi so'), { tk_gd: null }) } }), async function () {
    window.__hc('phieu', 'HC-2026-00042'); await new Promise(function (r) { setTimeout(r, 500); });
    document.getElementById('hcNoi').click();
  }),
];
