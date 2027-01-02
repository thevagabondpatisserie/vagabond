/* v1268: màn Nhập sao kê đối chiếu sổ phụ. Máy chủ giả, dữ liệu bịa.
 *   node cong_cu/ui_b/chup.cjs --kich-ban cong_cu/ui_b/kich_ban_1268_so_phu.cjs --che-do bat --khung 390x844 --ra /tmp/anh1268
 */
'use strict';
var DS = [{ ma: 'BA-1', ten: 'CÔNG TY KIỂM THỬ', ngan_hang: 'MB Bank', so_tk: '0001' }, { ma: 'BA-2', ten: 'CÔNG TY KIỂM THỬ', ngan_hang: 'Shinhan - Ngân hàng Shinhan', so_tk: '0002' }];
var d = function (n, vao, ra, nd, vs) { return { ngay: n, so_gd: 'FT26000000001', noi_dung: nd, tien_vao: vao, tien_ra: ra, vi_sao: vs || '' }; };
function xt(lech) {
  return { message: { tong: 42, se_them: lech ? 1 : 0, bo_qua: 41, tu_ngay: '2026-12-02', den_ngay: '2026-12-31', tien_vao: lech ? 300000 : 0, tien_ra: 0, mau_them: lech ? [d('2026-12-02', 300000, 0, 'KHACH B CHUYEN KHOAN DON 0001')] : [], mau_bo: [], file_url: 'x', tai_khoan: 'BA-1', doi_tai_khoan: 0,
    so_phu: { tu: '2026-12-01', den: '2026-12-31', co_ky: 1, vao: 238386300, ra: 195447645, dau: 100000000, cuoi: 142938655, can: 1, kiem_duoc: 1, lech_can: 0, dut: [], so_khop: 40, so_lech_ngay: 1, so_thieu: lech ? 1 : 0, so_thua: lech ? 1 : 0,
      thua: lech ? [d('2026-12-10', 0, 70000, 'PHI KIEM THU')] : [], lech_ngay: [d('2026-12-05', 0, 100000, 'TRA NCC KIEM THU', 'sổ ghi ngày 06/12/2026')], loi_chot: lech ? 'Có 1 khoản trong sổ mà sổ phụ không có. Vui lòng xem lại các khoản đó trước.' : '',
      app: { so: lech ? 142708655 : 142938655, moc: '2026-11-01', lech: lech ? 230000 : 0 },
      so_cai: { tk: '11211 - Tiền gửi MB - T', dau: 0, no: 0, co: 0, lech: { dau: 80000000, vao: 94252407, ra: -2680796, cuoi: 176933203 }, chua_gan: { vao: 94252407, ra: 10279099, so: 12 } } } } };
}
var BANG = { message: { ngay: '2026-12-31', hom_nay: '2027-01-02', ds: [
  { ma: 'BA-1', ten: 'MB Bank ···0001', that: 142938655, nguon: 'Theo sổ phụ tới 31/12/2026', so_cai: -33994548, tk: '11211', lech: 176933203, tt: 'lech', chua_gan: { vao: 94252407, ra: 10279099, so: 12 } },
  { ma: 'BA-2', ten: 'Shinhan ···0002', that: 60647787, nguon: 'Theo số dư ngân hàng báo hôm nay', so_cai: 60647787, tk: '11212', lech: 0, tt: 'khop', chua_gan: { vao: 0, ra: 0, so: 0 } },
  { ma: 'BA-3', ten: 'ACB ···0003 (tạm ứng)', that: null, nguon: 'Chưa có số dư thật, cần thả sổ phụ', so_cai: 4526754, tk: '1412', tt: 'cho', chua_gan: { vao: 0, ra: 0, so: 0 } }] } };
function canh(ten, lech, cuon) {
  return { ten: ten, cho: '.gwrap', du_lieu: { 'vagabond.nhap_sao_ke.danh_sach_tai_khoan': { message: { ds: DS, xem_so_cai: 1 } }, 'vagabond.nhap_sao_ke.bang_so_du': BANG,
    'vagabond.nhap_sao_ke.tai_len': { message: { file_url: 'x', ten: 'so-phu-kiem-thu.xlsx' } }, 'vagabond.nhap_sao_ke.xem_truoc': xt(lech) },
    mo: async function (t) {
      await t.waitForTimeout(400); await t.click('.gt[data-nhom="KHAC"]'); await t.waitForSelector('[data-go="NHAPSK"]'); await t.click('[data-go="NHAPSK"]'); await t.waitForSelector('#skTep', { state: 'attached' }); await t.waitForSelector('#skNgay');
      if (ten === 'chon-tk') { await t.click('#skTk'); await t.waitForSelector('.shi'); return; }
      if (ten !== 'mo') { await t.setInputFiles('#skTep', { name: 'so-phu-kiem-thu.xlsx', mimeType: 'application/octet-stream', buffer: Buffer.from('x') }); await t.waitForSelector('#skKq .card'); }
      if (ten === 'chot') { await t.click('#spkChot'); await t.waitForSelector('text=Lấy'); await t.waitForTimeout(400); return; }
      if (ten === 'ngay') { await t.click('#skNgay'); await t.waitForTimeout(500); return; }
      if (cuon) await t.evaluate(function (c) { var e = [].slice.call(document.querySelectorAll('.card b, .sec')).filter(function (x) { return x.textContent.indexOf(c) === 0; })[0]; e.scrollIntoView({ block: 'start' }); window.scrollBy(0, -110); }, cuon);
      await t.waitForTimeout(700);
    } };
}
/* v1270: khoản app thiếu duy nhất là khoản kế toán đã huỷ. */
var HUY = canh('da-huy', 0, '4. Dòng app'), KH = HUY.du_lieu['vagabond.nhap_sao_ke.xem_truoc'].message;
KH.so_huy = 1; KH.mau_huy = [d('2026-12-02', 0, 2200, 'PHI KIEM THU', 'Kế toán đã huỷ dòng này trong sổ (ACC-BTN-2026-00001)')];
KH.so_phu.so_thieu = 1; KH.so_phu.so_khop = 39;
module.exports = [HUY, canh('mo', 0), canh('chon-tk', 0), canh('lech', 1, '3. Kết quả'), canh('lech-2', 1, 'So với màn'), canh('chi-tiet', 1, 'Chi tiết'), canh('khop', 0, 'So với sổ cái'), canh('chot', 0), canh('ngay', 0), canh('bang', 0, 'Số dư ngân hàng')];
