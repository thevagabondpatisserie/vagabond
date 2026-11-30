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
    quyen_nen: null, ho_so_nv: hoSo || null } };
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
var CHO_DUYET = hoSo('Chờ duyệt', { da_dong_y: 1, xong: 5, thieu: [], phan: PHAN.map(function (p) { return Object.assign({}, p, { tt: p.k === 'them' ? 'tuy_chon' : 'xong', thieu: [], sua: 0 }); }) });
var VCL = function (ds) { return { message: { ds: ds, tong: ds.length, dem_loai: {}, dem_trang_thai: {}, chip_loai: [], chip_trang_thai: [], vai_chinh: 'Giám đốc', so_dich_danh: 0 } }; };
var OB = { message: {
  ma: 'OB-26-11-0001', ung_vien: 'UV-26-11-0007', trang_thai: 'Phòng Nhân sự đã duyệt', ban_luu: 6,
  phieu: { ho_ten: 'Phan Gia Huy', sdt: '0900000318', email: 'giahuy@example.com', bo_phan: 'Giao hàng - VGB', ten_bo_phan: 'Giao hàng', truong_bo_phan: 'Người phụ trách Giao hàng',
    noi_lam: 'Bếp NVT', hinh_thuc: 'Toàn thời gian', ngay_bat_dau: '2026-12-01', luong_chinh_thuc: 7000000, ten_phu_cap: 'Xe máy cá nhân', phu_cap: 500000,
    ty_le_thu_viec: 85, thang_thu_viec: 2, het_thu_viec: '2027-01-31' },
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
  { ten: 'tuyen-dung-the-onboard', cho: '.gwrap', mo: moNhanSu('TD'), du_lieu: { 'vagabond.tuyen_dung.tong_quan': TD, 'vagabond.tuyen_dung.dem_cho_goi': { message: { so: 1 } } } }
];
