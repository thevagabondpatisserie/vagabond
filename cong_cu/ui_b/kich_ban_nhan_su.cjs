/* v701: kịch bản máy chụp cho phân hệ Nhân sự (hồ sơ nhân sự người mới, phiếu onboard,
 * Cài đặt nhân sự). Chạy đúng app_bep.js với máy chủ giả, cả hai chế độ giao diện.
 * Dữ liệu là dữ liệu bịa cho việc chụp, không lấy từ site thật.
 *
 *   node cong_cu/ui_b/chup.cjs --ra /tmp/anh --khung 390x844 --man ho-so-nguoi-moi,ho-so-hoc-van
 */
'use strict';

var VAI = ['System Manager', 'Giám đốc', 'Accounts Manager', 'Accounts User', 'Stock Manager', 'Sales User', 'Sales Manager',
  'Purchase Manager', 'Manufacturing Manager', 'Quản lý cửa hàng', 'Marketing', 'AP Giám đốc', 'VGB - Tuyển dụng'];
function khoiDong(hoSo) {
  return { message: {
    kho: ['Kho Tổng - TV', 'Bếp Pastry - TV'], nhom: [], vai: VAI, toi: { full_name: 'Nguyễn Thử Nghiệm', bo_phan: 'Quản lý' },
    quyen_nen: null, ho_so_nv: hoSo || null, cham_cong: { nv: 1, ql: 1, cho_duyet: 3 } } };
}
var PHAN = [
  { k: 'co_ban', ten: 'Thông tin cơ bản', mo: 'Ngày sinh, giới tính, nơi ở', tt: 'xong', thieu: [], sua: 1, bi_tra: 0 },
  { k: 'cccd', ten: 'Căn cước', mo: 'Số, ngày cấp, ảnh 2 mặt', tt: 'dang', thieu: ['Ảnh căn cước hai mặt'], sua: 1, bi_tra: 0 },
  { k: 'ngan_hang', ten: 'Tài khoản nhận lương', mo: 'Ngân hàng, số tài khoản', tt: 'chua', thieu: ['Tài khoản nhận lương'], sua: 1, bi_tra: 0 },
  { k: 'hoc_van', ten: 'Học vấn và giấy tờ', mo: 'Bằng THPT, bằng sau THPT, sơ yếu lý lịch', tt: 'chua', thieu: ['Trình độ và bằng tốt nghiệp THPT', 'Sơ yếu lý lịch'], sua: 1, bi_tra: 0 },
  { k: 'them', ten: 'Thông tin thêm', mo: 'Liên hệ khẩn cấp, mã số thuế', tt: 'tuy_chon', thieu: [], sua: 1, bi_tra: 0 }
];
var CHE_DO = { ngay_sinh: 'bb', gioi_tinh: 'bb', thuong_tru: 'bb', noi_o: 'bb', so_cccd: 'bb', anh_cccd: 'bb', tai_khoan: 'bb', bang_thpt: 'bb',
  bang_sau: 'khong', chung_chi: 'khong', syll: 'bb', kham_sk: 'khong', khan_cap: 'khong', hon_nhan: 'khong', ma_so_thue: 'khong', phu_thuoc: 'khong', dan_toc: 'an' };
function hoSo(tt, them) {
  var q = tt === 'Chờ duyệt' ? { luu: 0, gui: 0, duyet: 1, tra_lai: 1 } : { luu: 1, gui: 1, duyet: 0, tra_lai: 0 };
  return Object.assign({
    ma: 'HSNS-26-11-0001', trang_thai: tt, nhan: [tt === 'Chờ duyệt' ? 'Chờ duyệt' : 'Chưa gửi', 'y'], ban_luu: 4,
    la_chu: tt === 'Chờ duyệt' ? 0 : 1, duyet_duoc: tt === 'Chờ duyệt' ? 1 : 0, quyen: q,
    ho_ten: 'Phan Gia Huy', email: 'giahuy@example.com', sdt: '0900000318', ten_bo_phan: 'Giao hàng', ngay_bat_dau: '2026-12-01',
    phan: JSON.parse(JSON.stringify(PHAN)), xong: 1, tong: 5, che_do: CHE_DO,
    ho_so: { ngay_sinh: '2001-03-14', gioi_tinh: 'Nam', thuong_tru: '12 Đường Giả, Phường Một', noi_o: '12 Đường Giả', so_cccd: '079000000412', ngay_cap: '2022-05-12',
      ngan_hang: '', so_tai_khoan: '', chu_tai_khoan: '', trinh_do: 'Cao đẳng', khong_co_bang_thpt: 0, ly_do_khong_bang: '',
      bang_cap: [{ id: 1, truong: 'Trường Cao đẳng Giả', nganh: 'Kỹ thuật chế biến món ăn', nam: '2023', khe: 'bang_1' }],
      chung_chi: [{ id: 1, ten: 'Chứng nhận kiến thức an toàn thực phẩm', het_han: '2027-06-01', khe: 'chung_chi_1' }], kham_sk_het_han: '2027-11-15',
      tep: { cccd_1: { ten: 'phan-gia-huy-cccd-1.jpg', kb: 312, loai: 'anh' }, bang_thpt: { ten: 'phan-gia-huy-bang-thpt.pdf', kb: 820, loai: 'pdf' },
        bang_1: { ten: 'phan-gia-huy-bang-1.jpg', kb: 401, loai: 'anh' } } },
    da_dong_y: 0, dong_y_luc: '',
    loi_dong_y: 'Tôi đồng ý cho Công ty TNHH Patisserie Vagabond và Phòng Nhân sự (đơn vị dịch vụ nhân sự công ty thuê) dùng thông tin và giấy tờ trong hồ sơ này để làm hợp đồng lao động, đóng bảo hiểm, trả lương và làm thủ tục thuế. Giấy tờ chỉ tôi, Phòng Nhân sự và giám đốc xem được. Khi tôi nghỉ việc, ảnh và tệp giấy tờ được xoá sau 30 ngày. Tôi có thể đề nghị xem hoặc sửa thông tin của mình.',
    thieu: ['Đồng ý cho dùng thông tin hồ sơ', 'Căn cước: ảnh căn cước hai mặt', 'Tài khoản nhận lương: tài khoản nhận lương', 'Học vấn và giấy tờ: sơ yếu lý lịch'],
    phan_tra_lai: [], ly_do_tra_lai: '', email_tt: '', da_xoa_giay_to: 0, nen: { canh_dai: 1600, kb: 500 },
    chon: { trinh_do: ['Dưới THPT', 'THPT', 'Trung cấp', 'Cao đẳng', 'Đại học', 'Sau đại học'], gioi_tinh: ['Nam', 'Nữ', 'Khác'], hon_nhan: ['Độc thân', 'Đã kết hôn', 'Ly hôn', 'Goá'] },
    nhat_ky: [{ luc: '2026-11-29 09:10', nguoi: 'Kế toán', viec: 'Tạo hồ sơ sau khi Phòng Nhân sự duyệt onboard', ghi_chu: 'Tạo tài khoản app mới' }]
  }, them || {});
}
function moNhanSu(go) {
  return async function (t) {
    await t.click('.gt[data-nhom="NS"]');
    await t.waitForSelector('[data-go="' + go + '"]');
    await t.click('[data-go="' + go + '"]');
    await t.waitForTimeout(400);
  };
}
/* v703: dữ liệu bịa cho các màn chấm công. */
var CC_TOI = { co_ho_so: 1, ho_ten: 'Nguyễn Thử Nghiệm', bay_gio: '2026-12-01 05:52', nut: { viec: 'vao', chu: 'Vào ca' }, phien_ban_dong_y: 'CC-1 (28/11/2026)',
  ca: { ma: 'L1', ten_ca: 'Full Sáng', gio: '06:00 - 14:30', ten_ngay: 'Hôm nay 01/12', diem: 'Điểm Mẫu' }, chup_anh: 1, kiem: 'wifi_dinh_vi',
  dong_y: { anh: 1, vi_tri: 1, thiet_bi: 1 }, anh_dang_ky: 'Đã duyệt',
  dk: [{ k: 'wifi', ok: 1, chu: 'Wifi công ty' }, { k: 'vi_tri', ok: 1, chu: 'Đúng vị trí' }, { k: 'thiet_bi', ok: 1, chu: 'Thiết bị đúng' }],
  gan_day: [{ ma: 'L0', ten_ngay: 'Thứ Hai 30/11', ten_ca: 'Full Sáng', vao: '05:54', ra: '14:30', chu: 'Đúng giờ', mau: 'g' },
    { ma: 'L9', ten_ngay: 'Chủ Nhật 29/11', ten_ca: 'Full Sáng', vao: '06:12', ra: '14:31', chu: 'Đi muộn 12 phút', mau: 'y' },
    { ma: 'L8', ten_ngay: 'Thứ Bảy 28/11', ten_ca: 'Full Tối', vao: '12:28', ra: '', chu: 'Quên chấm ra', mau: 'r' }] };
var LLV = { co_ho_so: 1, hom_nay: '2026-12-01', phep: [{ ma: 'pn', ten: 'Phép năm', ngay_nam: 12, con_nam: 8, da_thang: 1, toi_da_thang: 3, con_thang: 2 }],
  dong: [{ ma: 'L0', ten_ngay: 'Thứ Hai 30/11', ten_ca: 'Full Sáng', gio: '06:00 - 14:30', diem: 'Điểm Mẫu', chu: 'Đúng giờ', mau: 'g', vao: '05:54', ra: '14:30' },
    { ma: 'L1', ten_ngay: 'Hôm nay 01/12', ten_ca: 'Full Sáng', gio: '06:00 - 14:30', diem: 'Điểm Mẫu', chu: 'Đang làm', mau: 'b', vao: '05:52', ra: '' },
    { ma: 'L2', ten_ngay: 'Thứ Tư 02/12', ten_ca: 'Full Tối', gio: '12:30 - 21:00', diem: 'Điểm Mẫu', chu: 'Sắp tới', mau: 'x' },
    { ma: 'L3', ten_ngay: 'Thứ Năm 03/12', ten_ca: 'Full Sáng', gio: '06:00 - 14:30', diem: 'Điểm Mẫu', chu: 'Phép năm', mau: 'x' }],
  yeu_cau: { cua_toi: [{ ma: 'Y1', ten_loai: 'Xin nghỉ', ten_ngay: 'Thứ Năm 03/12', tt: 'Đã duyệt', mau: 'g', tom_tat: 'Phép năm', ly_do: 'Về quê' }], cho_toi: [] },
  loai_yc: ['nghi', 'di_muon', 've_som', 'doi_ca', 'lam_thay', 'bo_sung'].map(function (k) { return { k: k, bat: 1 }; }) };
var DYNS = { hom_nay: '2026-12-01', dong: [
  { ma: 'Y1', loai: 'nghi', nhom: 'nghi', ten_loai: 'Xin nghỉ', ten_ngay: 'Chủ Nhật 06/12', ngay: '2026-12-06', ho_ten: 'Trần Mẫu Ngọc', bo_phan: 'Phục vụ', diem: 'Điểm Mẫu', tt: 'Chờ duyệt', mau: 'y', tom_tat: 'Phép năm', phu: 'còn 8 ngày trong năm', ly_do: 'Về quê có việc gia đình', duyet: 1, canh_bao: 'Duyệt thì ca Full Sáng còn 1/2 người.' },
  { ma: 'Y2', loai: 'bo_sung', nhom: 'cham_cong', ten_loai: 'Bổ sung công', ten_ngay: 'Thứ Hai 30/11', ngay: '2026-11-30', ho_ten: 'Lê Mẫu Nam', bo_phan: 'Bếp Pastry', tt: 'Chờ duyệt', mau: 'y', tom_tat: 'Đề nghị giờ ra 21:00', ly_do: 'Điện thoại hết pin', duyet: 1 },
  { ma: 'Y3', loai: 'phat_sinh', nhom: 'cham_cong', ten_loai: 'Ca phát sinh', ten_ngay: 'Thứ Ba 01/12', ngay: '2026-12-01', ho_ten: 'Phạm Mẫu Hà', bo_phan: 'Phục vụ', tt: 'Chờ duyệt', mau: 'y', tom_tat: '', ly_do: 'Chấm công khi chưa có lịch', duyet: 1 }] };
DYNS.dong.forEach(function (x) { x.phan_minh = 1; });
var XLNS = { tuan: '2026-11-30', diem: 'd1', bo_phan: 'BP1', hom_nay: '2026-12-01', ds_diem: [{ ma: 'd1', ten: 'Điểm Mẫu' }, { ma: 'd2', ten: 'Bếp Mẫu' }], ds_bo_phan: [{ ma: 'BP1', ten: 'Phục vụ' }, { ma: 'BP2', ten: 'Thu ngân' }],
  ca: [{ ma: 'fs', ten: 'Full Sáng', vao: '06:00', ra: '14:30', so_nguoi: 2 }, { ma: 'ft', ten: 'Full Tối', vao: '12:30', ra: '21:00', so_nguoi: 2 }],
  nhan_vien: [{ nhan_vien: 'E1', ho_ten: 'Bảo Ngọc' }, { nhan_vien: 'E2', ho_ten: 'Thu Hà' }, { nhan_vien: 'E3', ho_ten: 'Mỹ Tiên' }], nghi: {},
  dong: [{ ma: 'L1', ngay: '2026-12-01', ca: 'fs', nhan_vien: 'E1', ho_ten: 'Bảo Ngọc', trang_thai: 'Đã gửi', gio_vao: '06:00', gio_ra: '14:30' },
    { ma: 'L2', ngay: '2026-12-01', ca: 'fs', nhan_vien: 'E2', ho_ten: 'Thu Hà', trang_thai: 'Nháp', gio_vao: '06:00', gio_ra: '14:30' },
    { ma: 'L3', ngay: '2026-12-01', ca: 'ft', nhan_vien: 'E3', ho_ten: 'Mỹ Tiên', trang_thai: 'Đã gửi', gio_vao: '12:30', gio_ra: '21:00' }] };
var BCNS = { che_do: 'hom_nay', ngay: '2026-12-01', dem: { da_vao: 9, di_muon: 1, chua_cham: 2, nghi_phep: 1, quen_ra: 1, phat_sinh: 1 }, dong: [
  { ma: 'L1', ho_ten: 'Quốc Huy', ten_ca: 'Full Sáng', k: 'chua_cham', chu: 'Chưa chấm', mau: 'r', vao: '' },
  { ma: 'L2', ho_ten: 'Thu Hà', ten_ca: 'Full Sáng', k: 'di_muon', chu: 'Đi muộn 12 phút', mau: 'y', vao: '06:12' },
  { ma: 'L3', ho_ten: 'Bảo Ngọc', ten_ca: 'Full Sáng', k: 'dung_gio', chu: 'Đúng giờ', mau: 'g', vao: '05:52' },
  { ma: 'L4', ho_ten: 'Mỹ Tiên', ten_ca: 'Full Sáng', k: 'nghi_phep', chu: 'Phép năm', mau: 'x', vao: '' }] };
var CDNS = { ban: 1, tinh_trang: { diem: ['Thiếu mạng, vị trí', 'r'], ca: ['Đã khai 8 ca', 'g'] }, ten_yc: {}, ds_bo_phan: [],
  ten_kiem: { wifi_dinh_vi: 'Wifi công ty + Định vị', wifi: 'Chỉ Wifi công ty', dinh_vi: 'Chỉ định vị' },
  cd: { kiem: 'wifi_dinh_vi', cham_diem_khac: 1, ngoai_vi_tri_cho_duyet: 0, chup_anh: 1, chi_thiet_bi: 1, giu_anh_thang: 6, vao_som_phut: 60, ra_muon_phut: 60,
    diem: [], ca: [], loai_nghi: [], yeu_cau: {}, bo_phan: {}, theo_ca: {} } };
/* v706: điểm làm có Wifi và vị trí, bộ phận có người, đăng ký ca, quyền nhân sự. Dữ liệu bịa. */
var CD6 = JSON.parse(JSON.stringify(CDNS));
CD6.ip_hien_tai = '203.0.113.7';
CD6.chuc_ns = [{ k: 'duyet', t: 'Duyệt yêu cầu' }, { k: 'xep_lich', t: 'Xếp lịch' }, { k: 'bang_cong', t: 'Bảng chấm công' }, { k: 'nhan_vien', t: 'Nhân viên' }];
CD6.ds_bo_phan = [{ ma: 'PV - TV', ten: 'Phục vụ' }, { ma: 'PC - TV', ten: 'Pha chế' }];
CD6.cd.diem = [{ ma: 'd1', ten: 'D1', dia_chi: 'Số 1 Đường Mẫu, Quận Mẫu', ten_wifi: 'Vagabond D1', ip: ['198.51.100.4', '203.0.113.7'], co_ip: 1,
  vi_do: 10.776889, kinh_do: 106.700806, ban_kinh: 100, hoat_dong: 1, phu_trach: '' }];
CD6.cd.bo_phan = { 'PV - TV': { phu_trach: ['ql@example.com'], toi_da: 1 } };
CD6.cd.quyen = { 'a@example.com': { duyet: 1, xep_lich: 1, bang_cong: 0, nhan_vien: 0, bo_phan: ['PV - TV'] } };
var BP6 = { message: { bo_phan: [{ ma: 'PV - TV', ten: 'Phục vụ', dung: 1, so_nguoi: 3 }, { ma: 'PC - TV', ten: 'Pha chế', dung: 1, so_nguoi: 0 }],
  nguoi: [{ k: 'E:E1', ten: 'Bảo Ngọc', bo_phan: 'PV - TV', ten_bo_phan: 'Phục vụ', loai: 'nv' }, { k: 'E:E2', ten: 'Thu Hà', bo_phan: 'PV - TV', ten_bo_phan: 'Phục vụ', loai: 'nv' },
    { k: 'U:mt@example.com', ten: 'Mỹ Tiên', bo_phan: 'PV - TV', ten_bo_phan: 'Phục vụ', loai: 'tk' }] } };
var NGUOI6 = { message: [{ ma: 'ql@example.com', ten: 'Quản Lý Mẫu' }, { ma: 'a@example.com', ten: 'Trần Thử An' }] };
var DK6 = { co_ho_so: 1, bat: 1, tuan: '2026-12-07', hom_nay: '2026-12-01', truoc_ngay: 1, ten_bo_phan: 'Phục vụ',
  lua_chon: [{ k: 'fs|d1', ca: 'fs', diem: 'd1', ten: 'Full Sáng', gio: '06:00 - 14:30', ten_diem: 'D1' }, { k: 'ft|d1', ca: 'ft', diem: 'd1', ten: 'Full Tối', gio: '14:30 - 22:00', ten_diem: 'D1' }],
  ngay: ['Thứ Hai 07/12', 'Thứ Ba 08/12', 'Thứ Tư 09/12', 'Thứ Năm 10/12', 'Thứ Sáu 11/12', 'Thứ Bảy 12/12', 'Chủ Nhật 13/12'].map(function (t, i) {
    return { ngay: '2026-12-' + (i + 7 < 10 ? '0' : '') + (i + 7), ten: t, khoa: 0, nghi: i === 3 ? 1 : 0 }; }),
  da_dk: [{ ma: 'D1', ngay: '2026-12-07', k: 'fs|d1' }, { ma: 'D2', ngay: '2026-12-08', k: 'ft|d1' }], lich: [] };
var XL6 = JSON.parse(JSON.stringify(XLNS));
XL6.dong.push({ ma: 'L9', ngay: '2026-12-01', ca: 'fs', nhan_vien: 'E3', ho_ten: 'Mỹ Tiên', trang_thai: 'Đăng ký', gio_vao: '06:00', gio_ra: '14:30', da_cham: 0 });
var CHO_DUYET = hoSo('Chờ duyệt', { da_dong_y: 1, xong: 5, thieu: [], phan: PHAN.map(function (p) { return Object.assign({}, p, { tt: p.k === 'them' ? 'tuy_chon' : 'xong', thieu: [], sua: 0 }); }) });
var VCL = function (ds) { return { message: { ds: ds, tong: ds.length, dem_loai: {}, dem_trang_thai: {}, chip_loai: [], chip_trang_thai: [], vai_chinh: 'Giám đốc', so_dich_danh: 0 } }; };
var OB = { message: {
  ma: 'OB-26-11-0001', ung_vien: 'UV-26-11-0007', trang_thai: 'Phòng Nhân sự đã duyệt', ban_luu: 6,
  phieu: { ho_ten: 'Phan Gia Huy', sdt: '0900000318', email: 'giahuy@example.com', bo_phan: 'Giao hàng - VGB', ten_bo_phan: 'Giao hàng', truong_bo_phan: 'Người phụ trách Giao hàng',
    noi_lam: 'Bếp NVT', hinh_thuc: 'Toàn thời gian', phan_loai: 'Chính thức', cach_tinh_luong: 'Theo tháng', luong_gio: null,
    ngay_bat_dau: '2026-12-01', luong_chinh_thuc: 7000000, ten_phu_cap: 'Xe máy cá nhân', phu_cap: 500000,
    ty_le_thu_viec: 85, thang_thu_viec: 2, het_thu_viec: '2027-01-31' },
  /* v728: chip cách tính lương, hình thức, phân loại, nơi làm (tên điểm bịa). */
  lua_chon: { cach_tinh_luong: ['Theo tháng', 'Theo giờ'], hinh_thuc: ['Toàn thời gian', 'Bán thời gian', 'Thời vụ'], phan_loai: ['Chính thức', 'Thực tập'],
    noi_lam: ['Điểm Mẫu Một', 'Điểm Mẫu Hai', 'Xưởng sản xuất Mẫu', 'Bếp NVT'] },
  quyen: { luu: 1, de_xuat: 1, duyet: 0, tra_lai: 0, gui: 0, pns_duyet: 0, pns_tra_lai: 0 }, ghi_nhan_thay: 1, co_email_pns: 1, email_pns: ['nhansu@example.com'],
  email_tt: '', gui_lan: 1, ly_do_tra_lai: '', tra_lai_boi: '', xem_truoc: { tieu_de: 'Onboard nhân viên mới: Phan Gia Huy, bắt đầu 01/12/2026', than: '1. Họ và tên: Phan Gia Huy' },
  nhat_ky: [], ho_so: { ma: 'HSNS-26-11-0001', tt: 'Chưa gửi', nhan: ['Chưa gửi', 'y'], xong: 1, tong: 5, email_tt: 'loi' } } };
var CD = { message: {
  tho: { ty_le_thu_viec: null, thang_thu_viec: null, dong_gui_ke_toan: null }, dung: {},
  mac_dinh: { ty_le_thu_viec: 85, thang_thu_viec: 2, dong_gui_ke_toan: 1, tieu_de_email: 'Onboard nhân viên mới: {ho_ten}, bắt đầu {ngay_bat_dau}', loi_mo_dau: 'Kính gửi Phòng Nhân sự' },
  email_phong_nhan_su: ['nhansu@example.com'], tai_khoan_phong_nhan_su: '', ten_tai_khoan: '', tai_khoan_chon: [],
  ho_so: { tho: { nen_canh_dai: null, nen_kb: null, nhac_truoc_ngay: null, giu_giay_to_ngay: null, nhac_het_han_ngay: null },
    mac_dinh: { nen_canh_dai: 1600, nen_kb: 500, nhac_truoc_ngay: 1, giu_giay_to_ngay: 30, nhac_het_han_ngay: 30 },
    ten: { nen_canh_dai: 'Cạnh dài ảnh giấy tờ (điểm ảnh)', nen_kb: 'Dung lượng ảnh tối đa (KB)', nhac_truoc_ngay: 'Nhắc hoàn thiện hồ sơ trước ngày đi làm (ngày)',
      giu_giay_to_ngay: 'Giữ giấy tờ sau khi nghỉ việc (ngày)', nhac_het_han_ngay: 'Nhắc giấy tờ sắp hết hạn (ngày)' },
    muc: [['ngay_sinh', 'Thông tin cơ bản', 'Ngày sinh', 'bb', 1], ['gioi_tinh', 'Thông tin cơ bản', 'Giới tính', 'bb', 0], ['so_cccd', 'Căn cước', 'Số và ngày cấp căn cước', 'bb', 0],
      ['anh_cccd', 'Căn cước', 'Ảnh căn cước hai mặt', 'bb', 0], ['tai_khoan', 'Tài khoản nhận lương', 'Tài khoản nhận lương', 'bb', 0],
      ['kham_sk', 'Học vấn và giấy tờ', 'Giấy khám sức khoẻ', 'khong', 0], ['dan_toc', 'Thông tin thêm', 'Dân tộc, tôn giáo', 'an', 0]].map(function (x) {
      return { k: x[0], ten_phan: x[1], ten: x[2], mac_dinh: x[3], dung: x[3], khoa: x[4] }; }) } } };

/* v702: đánh giá thử việc, ô Nhân viên, nút onboard trên thẻ ứng viên. */
var TC = ['Chuyên môn, tay nghề', 'Chuyên cần, đúng giờ', 'Tuân thủ quy trình, vệ sinh an toàn thực phẩm', 'Thái độ, tinh thần học hỏi', 'Phối hợp với đồng đội'];
function dgtv(tt, quyen, diem, them) {
  var q = Object.assign({ luu: 0, gui_duyet: 0, duyet: 0, tra_lai: 0, gui: 0, pns_xong: 0, pns_tra_lai: 0 }, quyen);
  return { message: Object.assign({ ma: 'DGTV-27-01-0001', onboard: 'OB-26-11-0001', trang_thai: tt, nhan: [tt, tt === 'Đã duyệt' ? 'b' : 'y'],
    han: ['sap_han', 'Còn 3 ngày hết thử việc (31/01/2027)'], ban_luu: 3, nguoi_danh_gia: 'Bếp trưởng',
    phieu: { ho_ten: 'Phan Gia Huy', bo_phan: 'Giao hàng - VGB', ten_bo_phan: 'Giao hàng', truong_bo_phan: 'Người phụ trách Giao hàng',
      ngay_bat_dau: '2026-12-01', het_thu_viec: '2027-01-31', ket_qua: diem ? 'Đạt' : '', ngay_chinh_thuc: '2027-02-01', ngay_lam_cuoi: null,
      luong_chinh_thuc: 7000000, ten_phu_cap: 'Xe máy cá nhân', phu_cap: 500000, thoi_han_hd: '12 tháng',
      nhan_xet: diem ? 'Giao đúng giờ, cẩn thận với bánh kem. Cần quen tuyến Quận 7.' : '',
      diem: TC.map(function (t, i) { return { ten: t, diem: diem ? diem[i] : null }; }) },
    diem_tb: null, thang_diem: { 1: 'Chưa đạt', 2: 'Cần cố gắng', 3: 'Đạt', 4: 'Tốt', 5: 'Rất tốt' },
    thoi_han_chon: ['Theo Phòng Nhân sự', '12 tháng', '24 tháng', '36 tháng', 'Không xác định thời hạn'], quyen: q,
    ghi_nhan_thay: 1, co_email_pns: 1, email_pns: ['nhansu@example.com'], email_tt: '', gui_lan: 0, ly_do_tra_lai: '', tra_lai_boi: '',
    xem_truoc: { tieu_de: 'Ký hợp đồng chính thức: Phan Gia Huy, từ 01/02/2027', than: 'Kính gửi Phòng Nhân sự, The Vagabond Pâtisserie báo kết quả thử việc và đề nghị ký hợp đồng lao động chính thức như sau:\n\n1. Họ và tên: Phan Gia Huy\n2. Bộ phận: Giao hàng\n3. Thời gian thử việc: từ 01/12/2026 tới 31/01/2027\n4. Kết quả thử việc: Đạt\n5. Ngày bắt đầu hợp đồng chính thức: 01/02/2027\n6. Lương chính thức: 7.000.000 đ/tháng, phụ cấp xe máy cá nhân 500.000 đ/tháng\n7. Thời hạn hợp đồng: 12 tháng' },
    nhat_ky: [{ luc: '2027-01-24 06:40', nguoi: 'Hệ thống', viec: 'Tạo phiếu đánh giá thử việc', ghi_chu: 'Tới hạn nhắc trong Cài đặt nhân sự' }] }, them || {}) };
}
function vclTv(nhom, tt, nhanTt, mau) {
  return VCL([{ loai: 'thu_viec', ma: 'DGTV-27-01-0001', nhom: nhom, phu: 'Phan Gia Huy · Giao hàng · Còn 3 ngày hết thử việc (31/01/2027)',
    ngay: '2027-01-31', tt: tt, nhan_tt: nhanTt, mau: mau }]);
}
var moViec = async function (t) { await t.click('.gt.vcl'); await t.waitForSelector('[data-v="0"]'); await t.click('[data-v="0"]'); await t.waitForTimeout(500); };
function nvDong(ten, bp, bpTen, vao, het, nhom, chu, mau, phu, them) {
  return Object.assign({ k: 'HSNS-' + ten, ho_ten: ten, bo_phan: bp, ten_bo_phan: bpTen, ngay_vao: vao, het_thu_viec: het, nhom: nhom, chu: chu, mau: mau, phu: phu,
    ho_so: 'HSNS-' + ten, ho_so_nhan: ['Đã duyệt', 'g'], ho_so_duyet: 1, xem_ho_so: 1, onboard: 'OB-' + ten, danh_gia: '', dg_tt: '', nhan_vien: '' }, them || {});
}
var NV = { message: { hom_nay: '2027-01-28', quyen_danh_gia: 1, dong: [
  nvDong('Phan Gia Huy', 'GH', 'Giao hàng', '2026-12-01', '2027-01-31', 'thu_viec', 'Chờ đánh giá', 'y', 'Còn 3 ngày hết thử việc (31/01/2027)', { danh_gia: 'DGTV-1', dg_tt: 'Chờ đánh giá' }),
  nvDong('Lý Thu Trang', 'BEP', 'Bếp bánh', '2026-11-20', '2027-01-19', 'thu_viec', 'Quá hạn đánh giá', 'r', 'Hết thử việc 19/01/2027, quá 9 ngày chưa đánh giá'),
  nvDong('Đặng Minh Khôi', 'QUAY', 'Quầy', '2027-01-05', '2027-03-04', 'thu_viec', 'Thử việc', 'y', 'Hết thử việc 04/03/2027',
    { ho_so_nhan: ['Chờ duyệt', 'y'], ho_so_duyet: 0 }),
  nvDong('Vũ Ngọc Ánh', 'BEP', 'Bếp bánh', '2026-09-01', '', 'chinh_thuc', 'Chính thức', 'g', 'Chính thức từ 01/11/2026'),
  nvDong('Hồ Văn Lâm', 'GH', 'Giao hàng', '2026-08-15', '', 'nghi', 'Đã nghỉ', 'x', '')
] } };
var TD = { message: { bay_gio: '2026-11-30 22:00:00', hom_nay: '2026-11-30', tom_tat: { moi: 1, qua_han: 1, hen_hom_nay: 0, cong_chua_tra: 0 },
  vi_tri: [{ name: 'VT-1', tieu_de: 'Nhân viên giao bánh kem', dang_tuyen: 1, bo_phan: 'GH' }], bo_phan: [{ k: 'GH', ten: 'Giao hàng' }], nguon: ['Web Vagabond'],
  buoc: [], rows: [
    { name: 'UV-1', ho_ten: 'Trần Kim Thử', trang_thai: 'Đề nghị nhận việc', vi_tri: 'VT-1', ten_vi_tri: 'Nhân viên giao bánh kem', nguon: 'Web Vagabond',
      creation: '2026-11-27 08:00:00', sdt: '0900000123', lan_nop: 2, onboard: { chu: 'Chưa đề xuất', mau: 'r', ma: '' } },
    { name: 'UV-2', ho_ten: 'Lê Thị Mẫu', trang_thai: 'Mới nhận', vi_tri: 'VT-1', ten_vi_tri: 'Nhân viên giao bánh kem', nguon: 'Web Vagabond',
      creation: '2026-11-29 22:00:00', sdt: '0900000124', qua_han: 1 }
  ] } };

module.exports = [
  { ten: 'ho-so-nguoi-moi', cho: '.gwrap', mo: moNhanSu('HSNS'),
    du_lieu: { 'vagabond.nhan_su.khoi_dong': khoiDong({ ma: 'HSNS-26-11-0001', tt: 'Chưa gửi', nhan: ['Chưa gửi', 'y'] }),
      'vagabond.ho_so_nhan_su.cua_toi': { message: hoSo('Chưa gửi') } } },
  { ten: 'ho-so-hoc-van', cho: '.gwrap',
    mo: async function (t) { await moNhanSu('HSNS')(t); await t.click('[data-hsphan="hoc_van"]'); await t.waitForTimeout(400); },
    du_lieu: { 'vagabond.nhan_su.khoi_dong': khoiDong({ ma: 'HSNS-26-11-0001', tt: 'Chưa gửi', nhan: ['Chưa gửi', 'y'] }),
      'vagabond.ho_so_nhan_su.cua_toi': { message: hoSo('Chưa gửi', { da_dong_y: 1 }) } } },
  { ten: 'ho-so-can-cuoc', cho: '.gwrap',
    mo: async function (t) { await moNhanSu('HSNS')(t); await t.click('[data-hsphan="cccd"]'); await t.waitForTimeout(400); },
    du_lieu: { 'vagabond.nhan_su.khoi_dong': khoiDong({ ma: 'HSNS-26-11-0001', tt: 'Chưa gửi', nhan: ['Chưa gửi', 'y'] }),
      'vagabond.ho_so_nhan_su.cua_toi': { message: hoSo('Chưa gửi', { da_dong_y: 1 }) } } },
  { ten: 'ho-so-cho-duyet', cho: '.gwrap',
    mo: async function (t) { await t.click('.gt.vcl'); await t.waitForSelector('[data-v="0"]'); await t.click('[data-v="0"]'); await t.waitForTimeout(400); },
    du_lieu: { 'vagabond.viec_can_lam.danh_sach': VCL([{ loai: 'ho_so_nv', ma: 'HSNS-26-11-0001', nhom: 'Hồ sơ nhân sự chờ duyệt', phu: 'Phan Gia Huy · Giao hàng · đi làm 01/12/2026',
      ngay: '2026-12-01', tt: 'cho_duyet', nhan_tt: 'chờ duyệt', mau: '#c77700', mo: 'ho_so' }]),
      'vagabond.ho_so_nhan_su.xem': { message: CHO_DUYET } } },
  { ten: 'ho-so-tra-lai-hop', cho: '.gwrap',
    mo: async function (t) {
      await t.click('.gt.vcl'); await t.waitForSelector('[data-v="0"]'); await t.click('[data-v="0"]'); await t.waitForSelector('[data-hstra]');
      await t.click('[data-hstra]'); await t.waitForSelector('.sh [data-hstrp]'); await t.click('.sh [data-hstrp="cccd"]'); await t.waitForTimeout(300);
    },
    du_lieu: { 'vagabond.viec_can_lam.danh_sach': VCL([{ loai: 'ho_so_nv', ma: 'HSNS-26-11-0001', nhom: 'Hồ sơ nhân sự chờ duyệt', phu: 'Phan Gia Huy · Giao hàng',
      ngay: '2026-12-01', tt: 'cho_duyet', nhan_tt: 'chờ duyệt', mau: '#c77700', mo: 'ho_so' }]),
      'vagabond.ho_so_nhan_su.xem': { message: CHO_DUYET } } },
  { ten: 'onboard-co-ho-so', cho: '.gwrap',
    mo: async function (t) { await t.click('.gt.vcl'); await t.waitForSelector('[data-v="0"]'); await t.click('[data-v="0"]'); await t.waitForTimeout(500); },
    du_lieu: { 'vagabond.viec_can_lam.danh_sach': VCL([{ loai: 'onboard', ma: 'OB-26-11-0001', ung_vien: 'UV-26-11-0007', nhom: 'Onboard chờ Phòng Nhân sự duyệt',
      phu: 'Phan Gia Huy · Giao hàng', ngay: '2026-11-28', tt: 'cho_pns', nhan_tt: 'chờ Nhân sự', mau: '#c77700' }]),
      'vagabond.onboard.xem': OB } },
  { ten: 'onboard-728-theo-gio', cho: '.gwrap',
    mo: async function (t) { await t.click('.gt.vcl'); await t.waitForSelector('[data-v="0"]'); await t.click('[data-v="0"]'); await t.waitForSelector('[data-obctl]');
      /* Cuộn tới khối chip mới để ảnh 390 px thấy đủ nơi làm, hình thức, phân loại, cách tính lương. */
      await t.evaluate(function () { document.querySelector('[data-obnl]').scrollIntoView({ block: 'start' }); window.scrollBy(0, -150); }); await t.waitForTimeout(300); },
    kiem: async function (t) {
      var loi = [];
      var d = await t.evaluate(function () {
        var nho = [];
        document.querySelectorAll('[data-obnl],[data-obht],[data-obpl],[data-obctl]').forEach(function (b) {
          var q = b.getBoundingClientRect(), cs = parseFloat(getComputedStyle(b).fontSize);
          if (q.height < 44 || cs < 13 || q.right > window.innerWidth + 0.5) nho.push(b.textContent + ' ' + Math.round(q.height) + 'px chữ ' + cs);
        });
        return { nho: nho, gio: !!document.getElementById('ob_luong_gio'), thang: !!document.getElementById('ob_luong'), tran: document.documentElement.scrollWidth > window.innerWidth + 1 };
      });
      if (d.nho.length) loi.push('chip nhỏ hơn chuẩn chạm hoặc tràn: ' + d.nho.join('; '));
      if (!d.gio || d.thang) loi.push('Theo giờ phải hiện ô Lương giờ thay ô Lương chính thức');
      if (d.tran) loi.push('màn tràn ngang');
      return loi;
    },
    du_lieu: { 'vagabond.viec_can_lam.danh_sach': VCL([{ loai: 'onboard', ma: 'OB-26-11-0001', ung_vien: 'UV-26-11-0007', nhom: 'Onboard chờ Phòng Nhân sự duyệt',
      phu: 'Phan Gia Huy · Giao hàng', ngay: '2026-11-28', tt: 'cho_pns', nhan_tt: 'chờ Nhân sự', mau: '#c77700' }]),
      'vagabond.onboard.xem': { message: Object.assign({}, OB.message, { trang_thai: 'Nháp', ho_so: null, gui_lan: 0,
        phieu: Object.assign({}, OB.message.phieu, { cach_tinh_luong: 'Theo giờ', luong_gio: 30000, luong_chinh_thuc: null, hinh_thuc: 'Bán thời gian', phan_loai: 'Thực tập', noi_lam: 'Điểm Mẫu Hai' }) }) } } },
  { ten: 'cai-dat-nhan-su', cho: '.gwrap', mo: moNhanSu('NSCD'), du_lieu: { 'vagabond.onboard.cai_dat_xem': CD } },
  { ten: 'thu-viec-cham', cho: '.gwrap',
    mo: async function (t) {
      await moViec(t);
      for (var i = 0; i < 4; i++) { await t.click('[data-dgdiem="' + i + ':' + [4, 4, 3, 5][i] + '"]'); }
      await t.click('[data-dgkq="Đạt"]'); await t.waitForTimeout(300);
    },
    du_lieu: { 'vagabond.viec_can_lam.danh_sach': vclTv('Đánh giá thử việc', 'sap_han', 'sắp tới hạn', '#c77700'),
      'vagabond.thu_viec.xem': dgtv('Chờ đánh giá', { luu: 1, gui_duyet: 1 }) } },
  { ten: 'thu-viec-duyet', cho: '.gwrap', mo: moViec,
    du_lieu: { 'vagabond.viec_can_lam.danh_sach': vclTv('Đánh giá thử việc chờ duyệt', 'cho_duyet', 'chờ duyệt', '#c77700'),
      'vagabond.thu_viec.xem': dgtv('Chờ duyệt', { duyet: 1, tra_lai: 1 }, [4, 4, 3, 5, 4]) } },
  { ten: 'thu-viec-gui', cho: '.gwrap', mo: moViec,
    du_lieu: { 'vagabond.viec_can_lam.danh_sach': vclTv('Thử việc đã duyệt, chờ gửi Phòng Nhân sự', 'cho_gui', 'chờ gửi', '#0a8f9e'),
      'vagabond.thu_viec.xem': dgtv('Đã duyệt', { gui: 1 }, [4, 4, 3, 5, 4], { nhan: ['Đã duyệt, chờ gửi', 'b'] }) } },
  { ten: 'nhan-vien', cho: '.gwrap', mo: moNhanSu('NSNV'), du_lieu: { 'vagabond.thu_viec.nhan_vien': NV } },
  { ten: 'chuyen-ho-so', cho: '.gwrap', mo: async function (t) { await moNhanSu('NSNV')(t); await t.click('[data-nvchuyen]'); await t.waitForTimeout(300); },
    du_lieu: { 'vagabond.thu_viec.nhan_vien': { message: Object.assign({}, NV.message, { chuyen_ho_so: 1 }) } } },
  { ten: 'cham-cong', cho: '.gwrap', mo: moNhanSu('NSCC'), du_lieu: { 'vagabond.nhan_su.khoi_dong': khoiDong(null), 'vagabond.cham_cong.cua_toi': { message: CC_TOI } } },
  { ten: 'cham-cong-dong-y', cho: '.gwrap', mo: moNhanSu('NSCC'), du_lieu: { 'vagabond.nhan_su.khoi_dong': khoiDong(null), 'vagabond.cham_cong.cua_toi': { message: Object.assign({}, CC_TOI, { dong_y: null }) } } },
  { ten: 'lich-lam-viec', cho: '.gwrap', mo: moNhanSu('NSLV'), du_lieu: { 'vagabond.nhan_su.khoi_dong': khoiDong(null), 'vagabond.cham_cong.lich_toi': { message: LLV } } },
  { ten: 'gui-yeu-cau', cho: '.gwrap', mo: async function (t) { await moNhanSu('NSLV')(t); await t.click('[data-llvca="L2"]'); await t.waitForTimeout(300); await t.click('.shi[data-i="1"]'); await t.waitForTimeout(400); await t.click('[data-ycphut="30"]'); },
    du_lieu: { 'vagabond.nhan_su.khoi_dong': khoiDong(null), 'vagabond.cham_cong.lich_toi': { message: LLV } } },
  { ten: 'duyet-ns', cho: '.gwrap', mo: moNhanSu('NSDY'), du_lieu: { 'vagabond.nhan_su.khoi_dong': khoiDong(null), 'vagabond.yeu_cau_ns.ds_duyet': { message: DYNS } } },
  { ten: 'xep-lich', cho: '.gwrap', mo: moNhanSu('NSXL'), du_lieu: { 'vagabond.nhan_su.khoi_dong': khoiDong(null), 'vagabond.cham_cong.xep_lich_xem': { message: XLNS } } },
  { ten: 'nhan-vien-thu-viec-ipos', cho: '.gwrap', mo: async function (t) { await moNhanSu('NSNV')(t); await t.click('[data-nvdong="0"]'); await t.waitForTimeout(1200); },
    du_lieu: { 'vagabond.thu_viec.nhan_vien': { message: { hom_nay: '2026-12-01', quyen_danh_gia: 1, chuyen_ho_so: 1, ghi_nhan_tv: 1, dong: [
      nvDong('Trần Mẫu Thư', 'QUAY', 'Quầy', '2026-11-05', '', 'thu_viec', 'Thử việc iPOS', 'y', 'Phòng Nhân sự theo dõi trên iPOS tới hết kỳ',
        { onboard: '', nguon: 'iPOS HRM', chi_nhanh: 'Điểm Mẫu', chua_tk: 0, tv_ipos: 'Đang thử việc', nhan_vien: 'E-9' }),
      nvDong('Vũ Ngọc Ánh', 'BEP', 'Bếp bánh', '2025-09-01', '', 'chinh_thuc', 'Chính thức', 'g', '', { onboard: '', nguon: 'iPOS HRM', nhan_vien: 'E-8' })] } } } },
  { ten: 'nhan-vien-thu-viec-ipos-ds', cho: '.gwrap', mo: async function (t) { await moNhanSu('NSNV')(t); await t.evaluate(function () { var x = document.querySelector('[data-nvdong="0"]'); if (x) x.scrollIntoView({ block: 'center' }); }); await t.waitForTimeout(300); },
    du_lieu: { 'vagabond.thu_viec.nhan_vien': { message: { hom_nay: '2026-12-01', quyen_danh_gia: 1, chuyen_ho_so: 1, ghi_nhan_tv: 1, dong: [
      nvDong('Trần Mẫu Thư', 'QUAY', 'Quầy', '2026-11-05', '', 'thu_viec', 'Thử việc iPOS', 'y', 'Phòng Nhân sự theo dõi trên iPOS tới hết kỳ',
        { onboard: '', nguon: 'iPOS HRM', chi_nhanh: 'Điểm Mẫu', chua_tk: 0, tv_ipos: 'Đang thử việc', nhan_vien: 'E-9' }),
      nvDong('Vũ Ngọc Ánh', 'BEP', 'Bếp bánh', '2025-09-01', '', 'chinh_thuc', 'Chính thức', 'g', '', { onboard: '', nguon: 'iPOS HRM', nhan_vien: 'E-8' })] } } } },
  { ten: 'bang-cong-thang', cho: '.gwrap', mo: async function (t) { await moNhanSu('NSBC')(t); await t.click('[data-bccd="thang"]'); await t.waitForTimeout(400); },
    du_lieu: { 'vagabond.nhan_su.khoi_dong': khoiDong(null), 'vagabond.cham_cong.bang_cong': { message: { che_do: 'thang', thang: '2026-11', hom_nay: '2026-12-01', ke_toan: 1, ky: {}, nguoi: [
      { nhan_vien: 'E1', ho_ten: 'Quốc Huy', bo_phan: 'BP1', chu: 'Cần sửa', mau: 'r', tong: { cong: 21, gio: 168, di_muon: 1, quen_vao: 0, quen_ra: 1, nghi_phep: 0 }, dong: [] }] } } } },
  { ten: 'bang-cong', cho: '.gwrap', mo: moNhanSu('NSBC'), du_lieu: { 'vagabond.nhan_su.khoi_dong': khoiDong(null), 'vagabond.cham_cong.bang_cong': { message: BCNS } } },
  { ten: 'cai-dat-cham-cong', cho: '.gwrap', mo: async function (t) { await moNhanSu('NSCDC')(t); await t.click('[data-cdcnhom="cham"]'); await t.waitForTimeout(300); },
    du_lieu: { 'vagabond.nhan_su.khoi_dong': khoiDong(null), 'vagabond.cham_cong.cai_dat_xem': { message: CDNS } } },
  { ten: 'v706-diem-lam', cho: '.gwrap', mo: async function (t) { await moNhanSu('NSCDC')(t); await t.click('[data-cdcnhom="diem"]'); await t.waitForTimeout(300); await t.click('[data-cdcmot="0"]'); await t.waitForTimeout(400); },
    du_lieu: { 'vagabond.nhan_su.khoi_dong': khoiDong(null), 'vagabond.cham_cong.cai_dat_xem': { message: CD6 } } },
  { ten: 'v706-bo-phan', cho: '.gwrap', mo: async function (t) { await moNhanSu('NSCDC')(t); await t.click('[data-cdcnhom="bp"]'); await t.waitForTimeout(500); },
    du_lieu: { 'vagabond.nhan_su.khoi_dong': khoiDong(null), 'vagabond.cham_cong.cai_dat_xem': { message: CD6 }, 'vagabond.bo_phan_ns.ds': BP6, 'vagabond.cham_cong.ds_nguoi': NGUOI6 } },
  { ten: 'v706-bo-phan-mot', cho: '.gwrap', mo: async function (t) { await moNhanSu('NSCDC')(t); await t.click('[data-cdcnhom="bp"]'); await t.waitForTimeout(500); await t.click('[data-cdcbp="PV - TV"]'); await t.waitForTimeout(400); },
    du_lieu: { 'vagabond.nhan_su.khoi_dong': khoiDong(null), 'vagabond.cham_cong.cai_dat_xem': { message: CD6 }, 'vagabond.bo_phan_ns.ds': BP6, 'vagabond.cham_cong.ds_nguoi': NGUOI6 } },
  { ten: 'v706-cham-cong-chua-ho-so', cho: '.gwrap', mo: moNhanSu('NSCC'), du_lieu: { 'vagabond.nhan_su.khoi_dong': khoiDong(null), 'vagabond.cham_cong.cua_toi': { message: { co_ho_so: 0 } } } },
  { ten: 'v706-dang-ky-ca', cho: '.gwrap', mo: moNhanSu('NSDK'), du_lieu: { 'vagabond.nhan_su.khoi_dong': khoiDong(null), 'vagabond.cham_cong.dang_ky_xem': { message: DK6 } } },
  { ten: 'v706-xep-lich-dang-ky', cho: '.gwrap', mo: moNhanSu('NSXL'), du_lieu: { 'vagabond.nhan_su.khoi_dong': khoiDong(null), 'vagabond.cham_cong.xep_lich_xem': { message: XL6 } } },
  { ten: 'v706-quyen-ns', cho: '.gwrap', mo: moNhanSu('NSQ'), du_lieu: { 'vagabond.nhan_su.khoi_dong': khoiDong(null), 'vagabond.cham_cong.cai_dat_xem': { message: CD6 }, 'vagabond.cham_cong.ds_nguoi': NGUOI6 } },
  { ten: 'v706-quyen-ns-mot', cho: '.gwrap', mo: async function (t) { await moNhanSu('NSQ')(t); await t.click('[data-qnsmo="a@example.com"]'); await t.waitForTimeout(400); },
    du_lieu: { 'vagabond.nhan_su.khoi_dong': khoiDong(null), 'vagabond.cham_cong.cai_dat_xem': { message: CD6 }, 'vagabond.cham_cong.ds_nguoi': NGUOI6 } },
  { ten: 'tuyen-dung-the-onboard', cho: '.gwrap', mo: moNhanSu('TD'), du_lieu: { 'vagabond.tuyen_dung.tong_quan': TD, 'vagabond.tuyen_dung.dem_cho_goi': { message: { so: 1 } } } },
  /* v712 (anh Việt 03/12): các màn bổ sung ở docs/nhan-su mục 10. Dữ liệu bịa. */
  { ten: 'v712-muc-nhan-su', cho: '.gwrap', mo: async function (t) { await t.click('.gt[data-nhom="NS"]'); await t.waitForSelector('[data-go="NSCD"]'); await t.waitForTimeout(300); },
    du_lieu: { 'vagabond.nhan_su.khoi_dong': khoiDong(null) } },
  { ten: 'v712-cai-dat-gom', cho: '.gwrap', mo: moNhanSu('NSCD'), du_lieu: { 'vagabond.nhan_su.khoi_dong': khoiDong(null), 'vagabond.bao_cao_ns.cai_dat_tong_quan': { message: { tinh: {
    chung: ['Đã khai', 'g'], ho_so: ['Đã khai', 'g'], thu_viec: ['Đã khai', 'g'], diem: ['Thiếu 1 điểm', 'y'], ca: ['Đã khai', 'g'], cham: ['Đã khai', 'g'],
    yc: ['Đã khai', 'g'], bp: ['Thiếu phụ trách', 'y'], quyen: ['Đã khai', 'g'], hh: ['Chưa khai', 'x'] } } } } },
  { ten: 'v712-cai-dat-tim', cho: '.gwrap', mo: async function (t) { await moNhanSu('NSCD')(t); await t.fill('#nsgTim', 'phep'); await t.waitForTimeout(300); },
    du_lieu: { 'vagabond.nhan_su.khoi_dong': khoiDong(null), 'vagabond.bao_cao_ns.cai_dat_tong_quan': { message: { tinh: {
    chung: ['Đã khai', 'g'], ho_so: ['Đã khai', 'g'], thu_viec: ['Đã khai', 'g'], diem: ['Thiếu 1 điểm', 'y'], ca: ['Đã khai', 'g'], cham: ['Đã khai', 'g'],
    yc: ['Đã khai', 'g'], bp: ['Thiếu phụ trách', 'y'], quyen: ['Đã khai', 'g'], hh: ['Chưa khai', 'x'] } } } } },
  { ten: 'v712-bao-cao', cho: '.gwrap', mo: moNhanSu('NSBAO'), du_lieu: { 'vagabond.nhan_su.khoi_dong': khoiDong(null), 'vagabond.bao_cao_ns.bao_cao_tong_quan': { message: {
    thang: '2026-12', ten_thang: 'tháng 12/2026', tinh_toi: '14:00 ngày 03/12', ds_thang: [{ k: '2026-12', ten: 'Tháng 12' }, { k: '2026-11', ten: 'Tháng 11' }, { k: '2026-10', ten: 'Tháng 10' }],
    ds_diem: [{ ma: 'd1', ten: 'Điểm Mẫu A' }, { ma: 'd2', ten: 'Điểm Mẫu B' }, { ma: 'd3', ten: 'Bếp Mẫu' }],
    tong: { quan_so: 24, moi: 2, nghi: 1, gio_cong: 3120, di_muon: 14, phep: 9 },
    thu_viec: [{ ho_ten: 'Phan Gia Huy', ten_bo_phan: 'Giao hàng', ngay: '10/12', chu: 'Còn 7 ngày', mau: 'r' }, { ho_ten: 'Trần Mẫu Ngọc', ten_bo_phan: 'Phục vụ', ngay: '28/12', chu: 'Còn 25 ngày', mau: 'y' }],
    bo_phan: [{ ten: 'Phục vụ', quan_so: 7, gio_cong: 980, di_muon: 9, phep: 3, chu: 'Đi muộn nhiều', mau: 'r' }, { ten: 'Pha chế', quan_so: 4, gio_cong: 540, di_muon: 2, phep: 1, chu: 'Ổn', mau: 'g' },
      { ten: 'Bếp Pastry', quan_so: 6, gio_cong: 880, di_muon: 1, phep: 2, chu: 'Ổn', mau: 'g' }, { ten: 'Bếp Baker', quan_so: 3, gio_cong: 420, di_muon: 0, phep: 2, chu: 'Thiếu 1 người', mau: 'y' },
      { ten: 'Giao hàng', quan_so: 2, gio_cong: 180, di_muon: 2, phep: 1, chu: 'Ổn', mau: 'g' }, { ten: 'Văn phòng', quan_so: 2, gio_cong: 120, di_muon: 0, phep: 0, chu: 'Ổn', mau: 'g' }] } } } },
  { ten: 'v712-xep-lich-mau', cho: '.gwrap', mo: moNhanSu('NSXL'), du_lieu: { 'vagabond.nhan_su.khoi_dong': khoiDong(null), 'vagabond.cham_cong.xep_lich_xem': { message: Object.assign({}, XLNS, {
    mau: [{ ma: 'M1', ten: 'Tuần thường', so_ca: 28, ngay_luu: '2026-11-23' }, { ma: 'M2', ten: 'Tuần lễ', so_ca: 34, ngay_luu: '2026-11-30' }] }) } } },
  { ten: 'v712-xep-lich-chon-mau', cho: '.gwrap', mo: async function (t) { await moNhanSu('NSXL')(t); await t.click('[data-xlmau="xep"]'); await t.waitForTimeout(500); },
    du_lieu: { 'vagabond.nhan_su.khoi_dong': khoiDong(null), 'vagabond.cham_cong.xep_lich_xem': { message: Object.assign({}, XLNS, {
    mau: [{ ma: 'M1', ten: 'Tuần thường', so_ca: 28, ngay_luu: '2026-11-23' }, { ma: 'M2', ten: 'Tuần lễ', so_ca: 34, ngay_luu: '2026-11-30' }] }) } } },
  { ten: 'v712-xin-nghi-phep', cho: '.gwrap', mo: async function (t) { await moNhanSu('NSLV')(t); await t.click('[data-llvca="L2"]'); await t.waitForTimeout(400);
      await t.click('.shi[data-i="0"]'); await t.waitForTimeout(400); await t.click('[data-ycln="pn"]'); await t.waitForTimeout(300); },
    du_lieu: { 'vagabond.nhan_su.khoi_dong': khoiDong(null), 'vagabond.cham_cong.lich_toi': { message: Object.assign({}, LLV, { phep: [{ ma: 'pn', ten: 'Phép năm', ngay_nam: 12, con_nam: 8, da_thang: 1, toi_da_thang: 3, con_thang: 2, cho_duyet: 1 }, { ma: 'kl', ten: 'Nghỉ không lương', ngay_nam: null, con_nam: null }] }) } } }
];
