/* v899 Vagabond Atelier tìm nhà cung cấp sỉ trên mạng: thẻ kết quả có chip đếm, chọn đơn vị giá khi
 * nhận, bảng email xin báo giá. Chụp ĐÚNG app_bep.js với máy chủ giả. Dữ liệu bịa, tên miền example.
 *   node cong_cu/ui_b/chup.cjs --kich-ban cong_cu/ui_b/kich_ban_899_atelier_tim_web.cjs --che-do bat \
 *     --khung 390x844 --ra /tmp/anh899
 */
'use strict';
var CH = { phan_he: 'thu_mua', loai: 'so_gia', ten: 'So giá kem whipping mẫu', mat_hang: 'MH-MAU-1', mat_hang_ten: 'Kem whipping mẫu 1 lít',
  so_luong: 24, don_vi: 'Hộp', nguon: ['bao_gia_xac_nhan', 'bao_gia_tham_khao'], moc: 'gia_dang_mua', vat: 'truoc_vat', phi_giao: 0 };
function dong(k, ten, o) {
  return Object.assign({ k: k, ten: ten, loai: 'nhap_khau', loai_chu: 'Nhà nhập khẩu', website: 'https://' + k + '.example.com',
    email: 'sales@' + k + '.example.com', dien_thoai: '028 0000 0000', dia_chi: 'Quận Mẫu, TP Hồ Chí Minh', gia: null, don_vi_gia: '',
    thuong_hieu: 'Hiệu Mẫu', nguon_url: 'https://' + k + '.example.com/kem', ghi_chu: '', trang_thai: 'cho' }, o || {});
}
var DS = [
  dong('nkmaua', 'Công ty Nhập khẩu Mẫu A', { gia: 2100000, don_vi_gia: 'thùng 12 hộp 1 lít', ghi_chu: 'Nhập khẩu và phân phối kem sữa cho tiệm bánh.' }),
  dong('ppmaub', 'Nhà phân phối Mẫu B', { loai: 'phan_phoi', loai_chu: 'Nhà phân phối sỉ', trang_thai: 'nhan', ncc: 'NCC-MAU-B', ncc_ten: 'Nhà phân phối Mẫu B',
    bao_gia: 'PUR-SQTN-MAU-1', gia: 165000, don_vi_gia: 'hộp 1 lít' }),
  dong('hangmauc', 'Hãng Sữa Mẫu C', { loai: 'hang', loai_chu: 'Hãng sản xuất', email: '', trang_thai: 'bo' })
];
var NG = { trang_thai: 'xong', luc: '2026-12-18 10:00:00', loi: 'Đã bỏ 2 kết quả là bán lẻ, sàn thương mại điện tử hoặc thiếu trang nguồn.',
  tieu_chi: 'Nhà nhập khẩu, nhà phân phối sỉ, hãng sản xuất; TP Hồ Chí Minh; không lấy cửa hàng bán lẻ, sàn thương mại điện tử',
  dong: DS, dem: { cho: 1, nhan: 1, bo: 1 }, uom: [{ uom: 'Hộp', he_so: 1 }, { uom: 'Thùng', he_so: 12 }], luot_con: 9 };
function duLieu(trung) {
  var ng = trung ? Object.assign({}, NG, { dong: [Object.assign({}, DS[0], { trung: { ma: 'NCC-MAU-A', ten: DS[0].ten } })].concat(DS.slice(1)) }) : NG;
  return {
    'vagabond.ghim.lay': { message: { ghim: [], toi_da: 5, atelier: {} } },
    'vagabond.atelier.cua_toi': { message: { tat: false, duoc_tao: true, toi_da_app: 20,
      ds: [{ name: 'ATL-MAU-1', ten: CH.ten, loai: 'so_gia', canh_bao_chu: '' }] } },
    'vagabond.atelier.mo': { message: { name: 'ATL-MAU-1', ten: CH.ten, loai: 'so_gia', canh_bao_chu: '', cau_hinh: CH,
      mo_ta: [['Tên app', CH.ten]], ket_qua: { dong: [], loai: [] }, nguon: ng } },
    'vagabond.atelier.soan_email': { message: { toi: 'sales@ppmaub.example.com', tieu_de: 'Xin báo giá Kem whipping mẫu 1 lít - Tiệm Bánh Mẫu', da_gui: '',
      noi_dung: 'Kính gửi Nhà phân phối Mẫu B,\n\nTiệm Bánh Mẫu là tiệm bánh tại TP Hồ Chí Minh, đang tìm nhà cung cấp sỉ cho mặt hàng dưới đây:\n\n' +
        '- Mặt hàng: Kem whipping mẫu 1 lít\n- Số lượng dự kiến mỗi lần đặt: 24 Hộp\n\nXin quý công ty báo giúp:\n1. Đơn giá trước VAT theo từng quy cách\n' +
        '2. Số lượng đặt tối thiểu\n3. Phí giao hàng tới kho và thời gian giao\n4. Điều kiện thanh toán, hoá đơn GTGT\n5. Thời hạn báo giá\n\nTrân trọng,\nNgười Mẫu' } }
  };
}
async function moApp(t) {
  await t.click('.gt[data-nhom="TM"]');
  await t.waitForSelector('[data-go="AT:ATL-MAU-1"]', { timeout: 10000 });
  await t.waitForTimeout(400);
  await t.click('[data-go="AT:ATL-MAU-1"]');
  await t.waitForSelector('#atlNguonVo', { timeout: 10000 });
  await t.evaluate(function () { var s = document.getElementById('atlNguonVo'); if (s) s.scrollIntoView({ block: 'start' }); });
  await t.waitForTimeout(400);
}
module.exports = [
  { ten: 'v899-ket-qua-tim', cho: '.gwrap', du_lieu: duLieu(), mo: moApp },
  { ten: 'v899-chon-don-vi', cho: '.gwrap', du_lieu: duLieu(true), mo: async function (t) {
    await moApp(t);
    await t.click('[data-atlnhan="nkmaua"]');
    await t.waitForSelector('[data-y]', { timeout: 10000 });
    await t.click('[data-y]');
    await t.waitForSelector('.shl[aria-label="Đơn vị"]', { timeout: 10000 });
    await t.waitForTimeout(400);
  } },
  { ten: 'v899-email-bao-gia', cho: '.gwrap', du_lieu: duLieu(), mo: async function (t) {
    await moApp(t);
    await t.click('[data-atlemail="ppmaub"]');
    await t.waitForSelector('#atlEmGui', { timeout: 10000 });
    await t.waitForTimeout(400);
  } }
];
