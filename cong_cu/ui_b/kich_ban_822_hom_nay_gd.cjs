/* v822 màn Hôm nay của giám đốc (phương án B) và ô trên trang chủ. Dữ liệu bịa, không lấy từ site thật.
 *
 *   node cong_cu/ui_b/chup.cjs --kich-ban cong_cu/ui_b/kich_ban_822_hom_nay_gd.cjs --che-do bat \
 *     --khung 390x844 --ra /tmp/anh822
 */
'use strict';
function viec(ma, phu, nhom, ngay, tien, nhan, mau) { return { loai: 'ho_so_tt', ma: ma, phu: phu, nhom: nhom, ngay: ngay, tien: tien, nhan_tt: nhan, mau: mau }; }
function bp(ma, ten, mau, chip, dong) { return { ma: ma, ten: ten, mau: mau, chip: chip, dong: dong }; }
function d(ma, ten, chu, mo, mau) { return { ma: ma, ten: ten, so: +chu || 0, chu: chu, mo: mo, mau: mau }; }
function kq(ai, cho) {
  return { message: {
    luc: '2026-12-15 07:42:10',
    dau: { cho_anh: cho ? 8 : 0, dang_vuong: 1, viec_xong: '12/20 việc xong' },
    cho_anh: cho ? { tong: 8, con_nua: 2, ds: [
      viec('HS-1', 'Thanh toán nhà cung cấp bột Mẫu A', 'Hồ sơ thanh toán', '2026-12-12', 18400000, 'Chờ duyệt', '#b54708'),
      viec('HS-2', 'Đề nghị chi mua khuôn bánh', 'Đề nghị chi', '2026-12-13', 3100000, 'Chờ duyệt', '#b54708'),
      viec('HS-3', 'Hoàn tiền đơn web huỷ', 'Phiếu hoàn tiền', '2026-12-14', 650000, 'Chờ chi', '#b42318'),
      viec('HS-4', 'Hồ sơ nhân viên mới Phụ bếp', 'Hồ sơ nhân sự', '2026-12-14', 0, 'Chờ duyệt', '#b54708'),
      viec('HS-5', 'Yêu cầu mua hàng bơ Échiré', 'Yêu cầu mua hàng', '2026-12-15', 9600000, 'Chờ duyệt', '#b54708'),
      viec('HS-6', 'Tặng quà khách VIP Mẫu B', 'Tặng quà', '2026-12-15', 0, 'Chờ duyệt', '#b54708')] } : { tong: 0, con_nua: 0, ds: [] },
    bo_phan: [
      bp('sales', 'Sales / Quầy', 'r', 'Đang vướng', [d('chat', 'Chat khách chưa trả lời', '6', 'HTK', 'r'), d('don_treo', 'Đơn còn treo', '0', 'DTREO', 'g'), d('dat_ban', 'Đặt bàn chờ xác nhận', '1', 'DATBAN', 'y')]),
      bp('bep', 'Bếp / Kho', 'y', 'Cần xem', [d('tru_kho', 'Hoá đơn chưa trừ kho', '3', 'TRUKHO', 'y'), d('hang_tang', 'Hàng tặng chờ duyệt', '0', 'DUYETTANG', 'g')]),
      bp('marketing', 'Marketing', 'g', 'Ổn', [d('co_hoi', 'Khách muốn mua chưa chốt', '0', 'HOMNAY', 'g')]),
      bp('ke_toan', 'Kế toán / Thu mua', 'x', 'Chưa đọc được', [{ ma: 'hoan_tien', ten: 'Phiếu hoàn chờ chi', so: null, chu: 'Chưa đọc được', mo: 'PHHUY', mau: 'x' }]),
      bp('nhan_su', 'Nhân sự', 'y', 'Cần xem', [d('ung_vien', 'Ứng viên chưa ai gọi', '2', 'TD', 'y'), { ma: 'viec_ca', ten: 'Việc của ca hôm nay', so: 8, chu: '12/20 việc xong', mo: 'NSCV', mau: 'y' }])],
    chi_phi_ai: ai
  } };
}
var AI = { tong: 1.84, luot: 82, chua_gia: 0, tran: 5, phan_tram: 37, mau: 'g', chip: '37% trần', bat: 1, tran_o: 5, duoc_dat: 1,
  viec: [{ ma: 'tra_loi_khach', ten: 'Trợ lý trả lời khách', usd: 0.92, luot: 41, chua_gia: 0 }, { ma: 'goi_y_sales', ten: 'Gợi ý cho Sales', usd: 0.38, luot: 22, chua_gia: 0 },
    { ma: 'soan_bai', ten: 'AI soạn bài đăng', usd: 0.21, luot: 6, chua_gia: 0 }, { ma: 'ho_so_ung_vien', ten: 'Đọc hồ sơ ứng viên', usd: 0.18, luot: 4, chua_gia: 0 },
    { ma: 'tro_ly_huong_dan', ten: 'Trợ lý hướng dẫn', usd: 0.15, luot: 9, chua_gia: 0 }] };
var AI_CHAM = { tong: 5.12, luot: 140, chua_gia: 3, tran: 5, phan_tram: 102, mau: 'r', chip: 'Chạm trần', bat: 1, tran_o: 5, duoc_dat: 1,
  viec: [{ ma: 'tra_loi_khach', ten: 'Trợ lý trả lời khách', usd: 3.4, luot: 120, chua_gia: 0 }, { ma: 'bo_de', ten: 'Bộ đề thử trợ lý', usd: 1.72, luot: 20, chua_gia: 3 }] };
function mo(cao, cuon) {
  return async function (t) {
    await t.setViewportSize({ width: 390, height: cao });
    await t.goto('http://vgb.thu/hom-nay-giam-doc');
    await t.waitForSelector('.hngd');
    if (cuon) await t.$eval(cuon, function (e) { e.scrollIntoView({ block: 'start' }); });
    await t.evaluate(function () { return document.fonts && document.fonts.ready; });
    await t.waitForTimeout(1000);
  };
}
async function moTrangChu(t) {
  await t.goto('http://vgb.thu/bep');
  await t.waitForSelector('[data-nhom="HNGD"]');
  await t.waitForTimeout(1200);
}
/* v1039 khối Bốn số lãi: số bịa. */
function so(ma, ten, m, chip, mau, s, canh, thanh, ghi) { return { ma: ma, ten: ten, mo: m, chip: chip, mau: mau, so: s, canh: canh, thanh: thanh, ghi: ghi }; }
var BON = { dang_tinh: 0, luc: '2026-12-15 05:10', ds: [
  so('mon', 'Lãi theo món', 'GVT', 'Tin được 93%', 'g', '70,2%', 'còn lại sau tiền nguyên liệu', [], 'Cần xem: Bánh kem Mẫu A hương vani hộp lớn lãi 48% vì 3 đơn lớn (120 trên 210 cái) bán dưới giá thường. 24 món chưa có giá vốn, chưa tính vào số này.'),
  so('kenh', 'Lãi theo kênh', 'GRABLAI', 'Tạm tính', 'y', '', '', [['Tại quầy', 74.1, '74,1%'], ['Đơn online', 69.3, '69,3%'], ['ShopeeFood', 41.2, '41,2%'], ['GrabFood', 0, '-10,5%']], 'Đã trừ nguyên liệu, phí sàn, quảng cáo trên sàn. Chưa trừ phí giao, phí thẻ, quảng cáo Meta. Chưa đủ báo cáo phí nên chưa tính: GreenSM Food.'),
  so('luong', 'Lương trên doanh thu', 'TCTL', 'Tháng 11', 'b', '25,0%', 'tháng 10 là 24,1%', [], '250 triệu trên 1 tỷ doanh thu.'),
  so('tien', 'Tiền còn đủ chi', 'TCDB', 'Chưa chắc', 'r', '5,2 tuần', 'nếu không bán thêm đồng nào', [], 'Trừ 100 triệu nợ thấu chi thì còn 4,1 tuần. 2 tài khoản, két chưa chốt số dư đầu. Mỗi tuần chi khoảng 90 triệu.')] };
function them(k, b) { k.message.bon_so = b; return k; }
module.exports = [
  { ten: 'v822-trang-chu-o', cho: '.gwrap', mo: moTrangChu, du_lieu: {} },
  { ten: 'v822-hom-nay-gd', cho: '.gwrap', mo: mo(2600), du_lieu: { 'vagabond.hom_nay_gd.tong_hop': kq(AI, 1) } },
  { ten: 'v822-cham-tran-khong-viec', cho: '.gwrap', mo: mo(2200), du_lieu: { 'vagabond.hom_nay_gd.tong_hop': kq(AI_CHAM, 0) } },
  { ten: 'v1039-bon-so-lai', cho: '.gwrap', mo: mo(2600), du_lieu: { 'vagabond.hom_nay_gd.tong_hop': them(kq(AI, 1), BON) } },
  { ten: 'v1039-dang-tinh', cho: '.gwrap', mo: mo(2200), du_lieu: { 'vagabond.hom_nay_gd.tong_hop': them(kq(AI, 0), { dang_tinh: 1, luc: '', ds: [] }) } }
];
