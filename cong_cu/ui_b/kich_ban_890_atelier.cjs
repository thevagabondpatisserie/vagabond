/* v890 Vagabond Atelier (#825): nhóm Vagabond Atelier trong Thu mua, màn Tạo app có bản xem
 * trước, sửa bằng lời, ô ghim app trên trang chủ, hộp đủ 5 ô ghim. Chụp ĐÚNG app_bep.js với
 * máy chủ giả. Dữ liệu bịa, không lấy từ site thật.
 *   node cong_cu/ui_b/chup.cjs --kich-ban cong_cu/ui_b/kich_ban_890_atelier.cjs --che-do bat \
 *     --khung 390x844,1366x768 --ra /tmp/anh890
 */
'use strict';
var CH = { phan_he: 'thu_mua', loai: 'so_gia', ten: 'So giá bơ lạt 48 kg', mat_hang: 'MH-MAU-BO', mat_hang_ten: 'Bơ lạt mẫu',
  so_luong: 48, don_vi: 'Kg', phi_giao: 1, nguon: ['bao_gia_xac_nhan', 'bao_gia_tham_khao'], chi_con_han: 1,
  moc: 'gia_dang_mua', vat: 'truoc_vat', canh_bao: 1, nguong: 5 };
function kq(sl) {
  var a = sl === 60 ? 11760000 : 9480000, b = sl === 60 ? 12150000 : 9870000, c = sl === 60 ? 12600000 : 10230000;
  return { tot_nhat: { ten_ncc: 'Nhà cung cấp mẫu A', tong: a, ty_le: a / c }, moc: Math.round(c * 1.01), moc_chu: 'Giá đang mua',
    phan_tram: Math.round((1 - a / (c * 1.01)) * 10000) / 100, chenh: Math.round(c * 1.01) - a, vuot: 1, don_vi: 'Kg',
    dong: [{ ten_ncc: 'Nhà cung cấp mẫu A', tong: a, ty_le: a / c, so_goi: sl, uom: 'Kg', phi_giao: 120000, nguon: 'Báo giá xác nhận', han: '2026-12-31' },
      { ten_ncc: 'Nhà cung cấp mẫu B', tong: b, ty_le: b / c, so_goi: sl / 12, uom: 'Thùng 12 kg', phi_giao: 0, nguon: 'Báo giá xác nhận', han: '2026-12-24' },
      { ten_ncc: 'Nhà cung cấp mẫu C', tong: c, ty_le: 1, so_goi: sl / 2, uom: 'Hộp 2 kg', phi_giao: 150000, nguon: 'Giá tham khảo', han: '' }],
    loai: [{ ten_ncc: 'Nhà cung cấp mẫu D', ly_do: 'Báo giá chưa có phí giao', nguon: 'Báo giá xác nhận', han: '2026-12-28' }] };
}
function moTa(ch) {
  return [['Tên app', ch.ten], ['Loại', 'So giá nhà cung cấp'], ['Mặt hàng', 'Bơ lạt mẫu'], ['Số lượng', ch.so_luong + ' Kg'],
    ['Nguồn', 'Báo giá xác nhận, giá tham khảo có nguồn'], ['Hạn báo giá', 'Chỉ báo giá còn hạn'], ['Quy cách', 'Làm tròn lên cả gói của từng nhà cung cấp'],
    ['VAT', 'So giá trước VAT'], ['Phí giao', 'Tính vào giá tới kho'], ['Mốc so sánh', 'Giá đang mua'], ['Cảnh báo', 'Khi rẻ hơn mốc trên 5%'],
    ['Quyền', 'Chỉ bạn xem, chỉ đọc dữ liệu Thu mua']];
}
var DS = [{ name: 'ATL-00001', ten: 'So giá bơ lạt 48 kg', loai: 'so_gia', canh_bao_chu: '' },
  { name: 'ATL-00002', ten: 'Theo dõi giá kem sữa', loai: 'theo_doi_gia', canh_bao_chu: 'Rẻ hơn mốc 6,2%' },
  { name: 'ATL-00003', ten: 'So giá bột mì T55 200 kg', loai: 'so_gia', canh_bao_chu: '' }];
function duLieu(ghim) {
  return {
    'vagabond.ghim.lay': { message: { ghim: ghim, toi_da: 5, atelier: { 'AT:ATL-00001': { ten: 'So giá bơ lạt 48 kg', loai: 'so_gia', canh_bao: '' },
      'AT:ATL-00002': { ten: 'Theo dõi giá kem sữa', loai: 'theo_doi_gia', canh_bao: 'Rẻ hơn mốc 6,2%' } } } },
    'vagabond.ghim.luu': function (t) { return { message: { ghim: JSON.parse(t.ghim || '[]'), toi_da: 5 } }; },
    'vagabond.atelier.cua_toi': { message: { tat: false, duoc_tao: true, toi_da_app: 20, ds: DS } },
    'vagabond.atelier.xem_truoc': function (t) {
      var sua = !!(t && t.cau_hinh && String(t.cau || '').indexOf('60') >= 0);
      var ch = Object.assign({}, CH, sua ? { so_luong: 60, ten: 'So giá bơ lạt 48 kg' } : {});
      return { message: { cau_hinh: ch, hoi_lai: [], lua_chon: [], thay_doi: sua ? ['Số lượng: 48 Kg → 60 Kg'] : [], mo_ta: moTa(ch), ket_qua: kq(ch.so_luong), luot_con: 97 } };
    },
    'vagabond.atelier.luu': { message: { name: 'ATL-00009', ten: 'So giá bơ lạt 48 kg', loai: 'so_gia', canh_bao_chu: '', cau_hinh: CH, mo_ta: [] } },
    'vagabond.atelier.mo': function (t) { return { message: { name: t.name, ten: 'So giá bơ lạt 48 kg', loai: 'so_gia', canh_bao_chu: 'Rẻ hơn mốc 7,2%', cau_hinh: CH, mo_ta: moTa(CH), ket_qua: kq(48) } }; }
  };
}
async function moThuMua(t) {
  await t.click('.gt[data-nhom="TM"]');
  await t.waitForSelector('#atlDs .hub', { timeout: 10000 });
  await t.waitForTimeout(300);
}
async function moTao(t) {
  await moThuMua(t);
  await t.click('[data-attao]');
  await t.waitForSelector('#atlCau');
  await t.fill('#atlCau', 'So giá bơ lạt cho 48 kg, tính cả phí giao, chỉ lấy báo giá còn hạn. Báo tôi khi giá giảm hơn 5%.');
  await t.click('#atlXem');
  await t.waitForSelector('#atlSua', { timeout: 10000 });
  await t.waitForTimeout(300);
}
module.exports = [
  { ten: 'v890-thu-mua-nhom-atelier', cho: '.gwrap', du_lieu: duLieu(['GOMMUA', 'AT:ATL-00002']), mo: async function (t) {
    await moThuMua(t);
    await t.evaluate(function () { var s = document.querySelector('.atlsec'); if (s) s.scrollIntoView({ block: 'start' }); });
    await t.waitForTimeout(300);
  } },
  { ten: 'v890-tao-app-xem-truoc', cho: '.gwrap', du_lieu: duLieu([]), mo: async function (t) {
    await moTao(t);
    await t.evaluate(function () { var s = document.querySelectorAll('.atlnhan')[1]; if (s) s.scrollIntoView({ block: 'start' }); });
    await t.waitForTimeout(300);
  } },
  { ten: 'v890-sua-bang-loi', cho: '.gwrap', du_lieu: duLieu([]), mo: async function (t) {
    await moTao(t);
    await t.fill('#atlSua', 'Đổi thành 60 kg');
    await t.click('#atlSuaNut');
    await t.waitForSelector('.atltd', { timeout: 10000 });
    await t.evaluate(function () { var s = document.querySelector('.atltd'); if (s) s.scrollIntoView({ block: 'center' }); });
    await t.waitForTimeout(300);
  } },
  { ten: 'v890-du-5-o-ghim', cho: '.gwrap', du_lieu: duLieu(['GOMMUA', 'PO', 'NCC', 'AT:ATL-00001', 'AT:ATL-00002']), mo: async function (t) {
    await moTao(t);
    await t.click('#atlLuu');
    await t.waitForSelector('[data-hc]', { timeout: 10000 });
    await t.waitForTimeout(300);
  } },
  { ten: 'v890-trang-chu-o-ghim', cho: '.gwrap', du_lieu: duLieu(['GOMMUA', 'AT:ATL-00001', 'AT:ATL-00002']), mo: async function (t) {
    await t.waitForSelector('#vgbGhimW [data-go="AT:ATL-00001"]', { timeout: 10000 });
    await t.waitForTimeout(300);
  } },
  { ten: 'v890-mo-app-da-luu', cho: '.gwrap', du_lieu: duLieu(['AT:ATL-00001']), mo: async function (t) {
    await t.waitForSelector('#vgbGhimW [data-go="AT:ATL-00001"]', { timeout: 10000 });
    await t.click('#vgbGhimW [data-go="AT:ATL-00001"]');
    await t.waitForSelector('#atlTat', { timeout: 10000 });
    await t.waitForTimeout(300);
  } }
];
