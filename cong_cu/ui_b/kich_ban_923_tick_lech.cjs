/* v923 dấu ✓ lệch trái trong vòng bước (ảnh anh Việt 20/12/2026, màn Nguồn đối soát beFood).
 * Hai màn có nhiều vòng một biểu tượng: danh sách Đối soát nhà cung cấp (dải sáu vòng nhỏ mỗi dòng) và
 * chi tiết một nguồn (thanh bước dùng chung veBuoc + danh sách Tiến độ). Phép đo "biểu tượng lệch tâm ô"
 * của chup.cjs chạy trên mọi ô vuông có một biểu tượng. Dữ liệu bịa, không lấy từ site thật.
 *
 *   node cong_cu/ui_b/chup.cjs --kich-ban cong_cu/ui_b/kich_ban_923_tick_lech.cjs --che-do bat \
 *     --khung 390x844 --ra /tmp/anh923
 */
'use strict';
var VAI = ['System Manager', 'Accounts Manager', 'Accounts User'];
var KD = { message: { kho: ['Kho Tổng - TV'], nhom: [], vai: VAI, toi: { full_name: 'Nguyễn Thử Nghiệm', bo_phan: 'Kế toán' }, quyen_nen: null, ho_so_nv: null, cham_cong: {} } };
var HT = { message: { trang: 'chay', dia_chi: 'doisoat@vi-du.vn', doc_luc: '2026-12-20 09:15:00', loi: '', ve_hom_nay: 1, chua_ve: 0, bi_chan: 0, cho_duyet: 1, thieu: [], quan_tri: 1, giam_doc: 1 } };
function nguon(ten, vendor, tt, hien, tien) {
  return { name: ten, nhom: 'Tiền bán', vendor: vendor, ten_mau: vendor, tai_khoan: 'VIDU', tu_ngay: '2026-10-26', den_ngay: '2026-10-28',
    ngay_tien_ve: null, trang_thai: 'Đã nhận', ly_do: '', kenh_nhan: 'Tải tay', ten_tep: 'vi-du.xlsx', tep: '/private/files/vi-du.xlsx',
    so_dong: 2, so_moi: 2, so_trung: 0, so_loi: 0, tien_hang: tien + 21000, phi: 21000, thuc_nhan: tien, tong_tep: tien,
    trang_thai_tien: 'Đã về', giao_dich_ngan_hang: 'GD-VIDU-0001', so_da_noi: 2, so_chua_noi: 0, creation: '2026-10-29 08:00:00',
    duong_vao: 'Chờ duyệt', ly_do_tai_tay: 'Thư không về', kiem_so_du: '', phi_vuot: 0,
    buoc: tt, buoc_ghi: 'Bước ' + hien + ' chờ' };
}
var DS = { message: { hang: [
  nguon('DSV-VIDU-1', 'beFood', 'xvxxxn', 2, 119000),
  nguon('DSV-VIDU-2', 'GrabFood', 'xxxxxx', 6, 980000),
  nguon('DSV-VIDU-3', 'ShopeeFood', 'xxdnnn', 3, 450000)
], con: 0, dem: { tat_ca: 3 }, vendor: [], dem_duong: {}, dem_buoc: {}, dem_vendor: {}, tong: {}, cong_ty_nhan: ['Công ty Mẫu'], nhan_cong_ty: {} } };
var CT = { message: {
  nguon: nguon('DSV-VIDU-1', 'beFood', 'xvxxxn', 2, 119000),
  buoc: { tt: 'xvxxxn', hien: 2, ghi: 'Tải tay, chờ Giám đốc duyệt', xac_nhan_duoc: 0,
    nhan: ['Tải tay', 'Tải tay, chờ Giám đốc duyệt', 'Đọc đủ dòng, khớp tổng trên tệp', 'Tiền về ngân hàng khớp', 'Đủ chứng từ', 'Chờ kế toán'],
    ten: ['Nhận thư', 'Xác thực', 'Đọc tệp', 'Khớp tiền', 'Nối chứng từ', 'Kế toán xác nhận'] },
  can_cu: null, quyen: { duyet: 1, cua_minh: 0, xac_nhan: 1 }, doc_lai_tep: 0,
  them: { loi: [], canh_bao: [], dong_loi: [], tien_ve: '', ky_the: null, doi_bien_ban: null, tien_ve_chon: '', chon_tien_ve: false,
    hoa_don_ky: '', ghi_chu_don_vi: '', dau_tep: [], ban_sua: [], phi_vuot: null },
  dong: [
    { name: 'd1', ngay: '2026-10-26', gio: '11:45:00', loai: 'ban', ma_don: '10000001', ma_tham_chieu: '10000001', mo_ta: 'beFood', nguoi: '',
      tien_hang: 80000, giam_gia: 0, phi: 12000, thuc_nhan: 68000, trang_thai_khop: 'Đã nối', sales_invoice: 'HD-VIDU-1', purchase_invoice: null,
      van_don: null, ghi_chu_khop: '', diem_ban: 'TCV', soan_chi: 0 },
    { name: 'd2', ngay: '2026-10-28', gio: '18:10:00', loai: 'ban', ma_don: '10000002', ma_tham_chieu: '10000002', mo_ta: 'beFood', nguoi: '',
      tien_hang: 60000, giam_gia: 0, phi: 9000, thuc_nhan: 51000, trang_thai_khop: 'Đã nối', sales_invoice: 'HD-VIDU-2', purchase_invoice: null,
      van_don: null, ghi_chu_khop: '', diem_ban: 'TCV', soan_chi: 0 }
  ], con: false } };
var DU_LIEU = { 'vagabond.nhan_su.khoi_dong': KD, 'vagabond.doi_soat_vendor.hop_thu': HT, 'vagabond.doi_soat_vendor.ds': DS,
  'vagabond.doi_soat_vendor.chi_tiet': CT, 'vagabond.doi_soat_vendor.suc_khoe': { message: [] } };
async function moDs(t) {
  await t.click('.gt[data-nhom="KT"]');
  await t.waitForSelector('[data-go="DSVN"]');
  await t.click('[data-go="DSVN"]');
  await t.waitForSelector('[data-dsvnct]');
  await t.waitForTimeout(500);
}
async function moCt(t) {
  await moDs(t);
  await t.click('[data-dsvnct="DSV-VIDU-1"]');
  await t.waitForSelector('.buoc .so');
  await t.waitForTimeout(600);
}
/* Đo riêng thanh bước: tâm biểu tượng so với tâm vòng, và trạng thái từng bước (bước 3-5 đã xong phải xanh). */
async function kiemCt(t, bat) {
  var r = await t.evaluate(function () {
    return Array.prototype.map.call(document.querySelectorAll('.buoc .b'), function (b) {
      var so = b.querySelector('.so'), sv = so.querySelector('svg') || so, a = so.getBoundingClientRect(), c = sv.getBoundingClientRect();
      var cs = getComputedStyle(so);
      return { cls: b.className, dx: +(c.left + c.width / 2 - a.left - a.width / 2).toFixed(1), dy: +(c.top + c.height / 2 - a.top - a.height / 2).toFixed(1), nen: cs.backgroundColor };
    });
  });
  var loi = [];
  r.forEach(function (x, i) { if (Math.abs(x.dx) > 1 || Math.abs(x.dy) > 1) loi.push('thanh bước: bước ' + (i + 1) + ' lệch tâm ' + x.dx + ',' + x.dy); });
  var tt = r.map(function (x) { return x.cls.split(' ')[1]; }).join(',');
  if (tt !== 'xong,dang,xong,xong,xong,cho') loi.push('thanh bước: trạng thái ' + tt + ', phải là xong,dang,xong,xong,xong,cho');
  return loi;
}
module.exports = [
  { ten: 'v923-doi-soat-ds', cho: '.gwrap', mo: moDs, du_lieu: DU_LIEU },
  { ten: 'v923-nguon-doi-soat', cho: '.gwrap', mo: moCt, kiem: kiemCt, du_lieu: DU_LIEU }
];
