/* v729 Chat tư vấn khách: chụp và đo sáu màn bằng ĐÚNG app_bep.js với máy chủ giả.
 * Dữ liệu bịa (tên, số điện thoại, món, tiền), không lấy từ site thật. Giờ máy chụp cố định
 * 20/11/2026 09:30, nên mốc giờ dưới đây quanh mốc đó.
 *
 *   node cong_cu/ui_b/chup.cjs --kich-ban cong_cu/ui_b/kich_ban_729_hop_thu.cjs --che-do bat \
 *     --khung 390x844 --ra /tmp/anh729
 *   node cong_cu/ui_b/chup.cjs --kich-ban cong_cu/ui_b/kich_ban_729_hop_thu.cjs --che-do bat \
 *     --khung 1366x768 --man may-ba-cot --ra /tmp/anh729
 */
'use strict';
function dong(name, kenh, ten, tin, luc, tt, mau, them) {
  return Object.assign({ name: name, kenh: kenh, ten_hien: ten, ten_kenh_khach: ten, anh_dai_dien: '', khach: '', sdt: '', sales: '', giai_doan: 'Tư vấn',
    hua_nhan_lai: 0, hen_luc: '', tin_cuoi: tin, tin_cuoi_luc: luc, tin_cuoi_chieu: 'Vào', han_nhan: '2026-11-21 09:00:00', cho_tra_loi: tt === 'chua_tra_loi' ? 1 : 0,
    so_chua_doc: 0, co_du_thao: 0, tt: tt, tt_chu: { chua_tra_loi: 'Chưa trả lời', da_doc: 'Đã đọc', cho_thanh_toan: 'Chờ thanh toán', hua_nhan_lai: 'Hứa nhắn lại', het_gio: 'Hết giờ nhắn', da_tra_loi: 'Đã trả lời' }[tt],
    tt_mau: mau, con: 'Còn 23 giờ', ten_sales: '' }, them || {});
}
var DS = [
  dong('HT-1', 'facebook', 'Chị Thu Hà', 'Chị mua làm quà, 2 hộp, giao ngày 24 được không em?', '2026-11-20 09:28:00', 'chua_tra_loi', 'do', { co_du_thao: 1, so_chua_doc: 1 }),
  dong('HT-2', 'zalo', 'Anh Quốc Bảo', 'Em gửi anh mã QR của đơn ạ', '2026-11-20 09:16:00', 'cho_thanh_toan', 'va', { tin_cuoi_chieu: 'Ra', giai_doan: 'Thanh toán' }),
  dong('HT-3', 'whatsapp', 'Ms. Emily Carter', 'Do you deliver to Thao Dien on Dec 25?', '2026-11-20 08:52:00', 'da_doc', 'va', { cho_tra_loi: 1 }),
  dong('HT-4', 'instagram', 'Chị Mai Phương', 'Để chị bàn lại với anh nhà rồi báo em nha', '2026-11-20 08:30:00', 'hua_nhan_lai', 'va', { hua_nhan_lai: 1, hen_luc: '2026-11-20 17:00:00' }),
  dong('HT-5', 'facebook', 'Chị Ngọc Lan', 'Chị chuyển rồi nha, cảm ơn em', '2026-11-20 07:30:00', 'da_tra_loi', 'xa', { giai_doan: 'Đã nhận' }),
  dong('HT-6', 'facebook', 'Anh Đức Minh', 'Bánh khúc cây có giá bao nhiêu?', '2026-11-19 08:00:00', 'het_gio', 'xm', { han_nhan: '2026-11-20 08:00:00', con: 'Hết giờ nhắn' })
];
var LOC_TT = [['', 'Tất cả'], ['cua_toi', 'Của tôi'], ['chua_tra_loi', 'Chưa trả lời'], ['da_doc', 'Đã đọc, chưa trả lời'], ['hua_nhan_lai', 'Hứa nhắn lại'], ['cho_thanh_toan', 'Chờ thanh toán'], ['het_gio', 'Hết giờ nhắn']];
var KENH = [['facebook', 'Facebook'], ['instagram', 'Instagram'], ['zalo', 'Zalo'], ['whatsapp', 'WhatsApp']];
var NGAY = [[1, 'Hôm nay'], [7, '7 ngày'], [30, '30 ngày'], [0, 'Mọi lúc']];
var DANH_SACH = { message: {
  ds: DS, con_nua: 0, bat_dau: 0, giai_doan: '',
  dem_tt: { '': 42, chua_tra_loi: 6, da_doc: 9, cua_toi: 8, hua_nhan_lai: 5, cho_thanh_toan: 4, het_gio: 3 },
  dem_kenh: { '': 42, facebook: 21, instagram: 6, zalo: 12, whatsapp: 3 }, tom: { chua_tra_loi: 6, cho_tt: 4, hua: 5 },
  loc_tt: LOC_TT.map(function (x) { return { ma: x[0], ten: x[1] }; }), loc_ngay: NGAY.map(function (x) { return { ma: x[0], ten: x[1] }; }),
  kenh: KENH.map(function (x) { return { ma: x[0], ten: x[1], nhan: 1 }; }), bat: 1, duoc_cai: 1 } };
var GD = ['Mới hỏi', 'Tư vấn', 'Lên đơn', 'Thanh toán', 'Đã nhận'];
var MO = { message: {
  ht: Object.assign({}, DS[0], { ma_khach_kenh: 'psid-gia', nguon_qc: 'Panettone', khach_nhan_cuoi: '2026-11-20 09:28:00', ten_sales: 'Sales ca sáng', sdt: '0900000123' }),
  tin: [
    { name: 'T1', chieu: 'Vào', loai: 'Chữ', noi_dung: 'Giá bánh Panettone là bao nhiêu?', luc: '2026-11-20 09:12:00', nguon: 'Khách', trang_thai: 'Đã nhận' },
    { name: 'T2', chieu: 'Ra', loai: 'Chữ', noi_dung: 'Dạ Panettone mùa Noel năm nay có 3 vị: Classic 780.000 đ, Saigonettone 780.000 đ, Tiramittone 800.000 đ. Chị định dùng hay làm quà tặng ạ?', luc: '2026-11-20 09:13:00', nguon: 'Trợ lý', ten_nguoi: 'Sales ca sáng', trang_thai: 'Đã gửi' },
    { name: 'T3', chieu: 'Vào', loai: 'Chữ', noi_dung: 'Chị mua làm quà, 2 hộp, giao ngày 24 được không em?', luc: '2026-11-20 09:28:00', nguon: 'Khách', trang_thai: 'Đã nhận' }
  ], con_cu: 0,
  du_thao: [{ name: 'D1', noi_dung: 'Dạ được ạ. Ngày 24/12 bên em còn nhận giao từ 10:30 đến 17:00. Làm quà thì Classic Panettone là vị dễ tặng nhất ạ. Chị cho em xin khu vực giao để em báo phí nhé.', dua_tren: 'Sổ tay Sales, bảng giá, lịch giao', nhom: 'nhan_don', nhom_chu: ['Nhận đơn'], luc: '2026-11-20 09:28:30' }],
  goi_y: { bat: 0, loai: '', loai_ds: ['Hỏi mua', 'Chốt đơn', 'Khiếu nại', 'Khác'].map(function (x) { return { ma: x, giai_thich: 'Giải thích ' + x, mau: 'xm' }; }) },
  ghi_chu: [], cua_so: { mo: 1, con_giay: 86000, mien_phi: 1, chu: 'Còn 23 giờ' }, gui_bat: 1,
  giai_doan: GD.map(function (g) { return { ma: g, giai_thich: 'Giải thích ' + g }; }),
  cau_mau: [{ ten: 'Chào khách mới', chu: 'Dạ The Vagabond chào mình ạ.' }]
} };
var CONG_TY = [
  { mst: '0123456789', ten_cty: 'Công ty TNHH Thử Nghiệm Minh Hoạ Sài Gòn', dia_chi: '12 Đường Giả Định, Phường Minh Hoạ, TP Hồ Chí Minh', email: 'ketoan@congtythu.example', mac_dinh: 1, so_lan: 4, lan_cuoi: '2026-11-08', ma: 'CTY1' },
  { mst: '0123456789012', ten_cty: 'Chi nhánh Thử Nghiệm Thủ Đức', dia_chi: '5 Hẻm Minh Hoạ, Thủ Đức', email: '', mac_dinh: 0, so_lan: 1, lan_cuoi: '2026-08-02', ma: '' }
];
var THONG_TIN = { message: {
  ht: { name: 'HT-1', kenh: 'facebook', khach: 'KH-THU-1', sdt: '0900000123', ten_hien: 'Chị Thu Hà', ten_kenh_khach: 'Thu Hà Nguyễn', giai_doan: 'Tư vấn', sales: 'sales@vagabond.thu', ten_sales: 'Sales ca sáng' },
  khach: {
    khach: { name: 'KH-THU-1', customer_name: 'Chị Thu Hà', mobile_no: '0900000123', vgb_sinh_nhat: '1990-08-14' },
    hang: { ten_hang: 'Vàng' },
    the: { tien_ky: 5600000, so_thang: 12, hang_tiep: 'Kim cương', con_thieu: 2160000, diem: 86000 },
    mua_next: { so_don: 9, tien: 6200000, lan_dau: '2026-08-02', lan_cuoi: '2026-11-08', trung_binh: 688000 },
    mua_fabi: { so_don: 5, tien: 3640000, lan_dau: '2024-03-10', lan_cuoi: '2026-06-01', trung_binh: 728000 }
  },
  crm: { nhom: 'Trung thành', nhip_ngay: 45, dong_y: { 'Zalo': 'Đồng ý', 'Gọi điện': 'Đồng ý', 'Email': 'Chưa hỏi' },
    mon: [{ item_code: 'M1', ten: 'Classic Panettone', sl: 3, so_don: 2, anh: '' }, { item_code: 'M2', ten: 'Croissant bơ', sl: 9, so_don: 5, anh: '' }],
    dip: ['Giáng sinh', 'Sinh nhật'], khac: { huy: 1, tra: 0 } },
  mua_o_dau: [{ noi: 'Tại quầy D1', so: 6, tien: 2380000 }, { noi: 'Đặt trên web', so: 3, tien: 2630000 }, { noi: 'Facebook', so: 2, tien: 2390000 }, { noi: 'Grab', so: 1, tien: 500000 }],
  dong_thoi_gian: [
    { ngay: '2026-11-20', loai: 'nhan', chu: 'Nhắn Facebook', phu: 'Chị mua làm quà, 2 hộp' },
    { ngay: '2026-11-08', loai: 'mua', chu: 'Tại quầy D1', phu: 'Croissant bơ, Latte nóng', tien: 185000 },
    { ngay: '2026-11-02', loai: 'mua', chu: 'Grab', phu: 'Bánh lát x 4', tien: 500000 }
  ],
  vi: [{ ma: 'SN-THU', ten: 'Quà sinh nhật', uu_dai: 'Giảm 10% sinh nhật', han: '31/12/2026', trang_thai: 'dung_duoc' }],
  kenh: [{ name: 'HT-1', kenh: 'facebook', ten_kenh_khach: 'Thu Hà Nguyễn', ten_kenh: 'Facebook', con: 'Còn 23 giờ', mo: 1, tin_cuoi_luc: '2026-11-20 09:28:00' },
    { name: 'HT-9', kenh: 'zalo', ten_kenh_khach: 'Hà Thu', ten_kenh: 'Zalo', con: 'Hết giờ nhắn', mo: 0, tin_cuoi_luc: '2026-11-02 10:00:00' }],
  ghi_chu: [{ name: 'G1', noi_dung: 'Thích vị chua nhẹ. Hay mua làm quà cho đối tác.', luc: '2026-11-10 10:00:00', nguon: 'Sales', ten_nguoi: 'Sales ca sáng' }],
  so_dia_chi: 2, cong_ty: CONG_TY
} };
var MO_TAO_DON = { message: {
  cong_ty: CONG_TY,
  ma: 'DHT-00001', trang_thai: 'Nháp',
  p: { ten: 'Chị Thu Hà', sdt: '0900000123', nguoi_nhan_la_nguoi_dat: 0, ten_nhan: 'Cô Lan', sdt_nhan: '0900000789', ma_dia_chi: 'DC1', ten_dc: 'Nhà ba mẹ',
    dia_chi: '5 Hẻm Minh Hoạ, Phường Giả Định, Thủ Đức', cua_hang: 'D1', tai_quay: 0, ngay: '2026-12-24', khung_gio: '13h - 15h', thanh_toan: 'chuyen_khoan',
    phi_giao: 62000, phi_nguon: 'GreenSM · 8,4 km · 09:16', mien_phi: 0, giam: 0, vat: 0, sales: 'sales@vagabond.thu', loi_chuc: 'Merry Christmas', ghi_chu: 'Gọi cô Lan trước 30 phút', the: ['Quà tặng'],
    mon: [{ ma: 'M1', sl: 2, ten: 'Classic Panettone 680gr', gia: 780000, anh: '' }, { ma: 'M3', sl: 1, ten: 'Thiệp chúc mừng', gia: 17000, anh: '' }] },
  tong: { tien_mon: 1577000, phi_khach: 62000, giam: 0, diem: 0, tong: 1639000 },
  da_len: [], ht: { kenh: 'facebook', ten_kenh: 'Facebook', khach: 'KH-THU-1', ten_kenh_khach: 'Thu Hà Nguyễn', anh: '', nguon: 'Facebook · quảng cáo Panettone' },
  so_dia_chi: [], cua_hang: [{ ma: 'D1', nhan: 'Cửa hàng D1', ngan: 'D1', dia_chi: '1 Đường Mẫu, Quận 1' }, { ma: 'NVHTN', nhan: 'Cửa hàng NVHTN', ngan: 'NVHTN', dia_chi: '2 Đường Mẫu' }],
  khung_gio: ['9h - 11h', '11h - 13h', '13h - 15h', '15h - 17h', '17h - 19h'],
  thanh_toan: [{ ma: 'chuyen_khoan', ten: 'Chuyển khoản QR', giai_thich: 'Gửi mã QR của đúng đơn này vào hội thoại.', dung: 1 },
    { ma: 'the', ten: 'Thẻ qua link', giai_thich: 'Gửi link thanh toán thẻ của đơn.', dung: 0 }, { ma: 'tien_mat', ten: 'Tiền mặt', giai_thich: 'Khách trả khi nhận bánh.', dung: 1 }],
  sales: [{ ma: 'sales@vagabond.thu', ten: 'Sales ca sáng' }], diem_club: 86000
} };
var SO_DC = { message: [
  { name: 'DC1', ten_goi: 'Nhà ba mẹ', dia_chi: '5 Hẻm Minh Hoạ, Phường Giả Định, Thủ Đức', nguoi_nhan: 'Cô Lan', sdt_nhan: '0900000789', mac_dinh: 1, so_lan: 3 },
  { name: 'DC2', ten_goi: 'Công ty', dia_chi: '9 Đường Thử, Phường Mẫu, Quận 3', nguoi_nhan: '', sdt_nhan: '', mac_dinh: 0, so_lan: 1 }] };
var GIAI_DOAN = { message: {
  pheu: GD.map(function (g, i) { return { ma: g, so: [38, 21, 9, 7, 26][i], giai_thich: 'Giải thích ' + g }; }), hua: 12,
  can_lam: [DS[3], DS[1], DS[5]], kenh: KENH.map(function (x) { return { ma: x[0], ten: x[1] }; }), loc_ngay: NGAY.map(function (x) { return { ma: x[0], ten: x[1] }; }) } };
var CAI_DAT = { message: {
  bat: 1, kenh: KENH.map(function (x, i) { return { ma: x[0], ten: x[1], nhan: i < 3 ? 1 : 0, gui: i < 2 ? 1 : 0 }; }), tro_ly_bat: 1, che_do: 'duyet_tung_tin',
  che_do_ds: [{ ma: 'duyet_tung_tin', ten: 'Duyệt từng tin', giai_thich: 'Trợ lý soạn sẵn, Sales bấm Gửi mới tới khách. Nên dùng mùa Noel và lúc mới bật.' },
    { ma: 'duyet_quan_trong', ten: 'Duyệt tin quan trọng', giai_thich: 'Trợ lý tự trả lời câu hỏi thường gặp (giá, vị, giờ giao). Tin quan trọng chờ Sales duyệt.' },
    { ma: 'tu_dong', ten: 'Tự động', giai_thich: 'Trợ lý tự trả lời mọi tin trong giờ làm việc. Việc ngoài quy định chuyển cho Sales.' }],
  quan_trong: ['nhan_don', 'khieu_nai', 'hoan_tien', 'don_lon', 'giam_gia'],
  quan_trong_ds: [['nhan_don', 'Nhận đơn'], ['khieu_nai', 'Khiếu nại'], ['hoan_tien', 'Hoàn tiền'], ['don_lon', 'Đơn trên 3 triệu'], ['giam_gia', 'Giảm giá'], ['tieng_anh', 'Tiếng Anh'], ['doanh_nghiep', 'Quà doanh nghiệp']]
    .map(function (x) { return { ma: x[0], ten: x[1], giai_thich: 'Giải thích.', luon: x[0] === 'giam_gia' ? 1 : 0 }; }),
  tu_dong_kenh: [], gio_tu: '08:00', gio_den: '21:00', cau_hen: 'Dạ tiệm đã nhận tin của mình. Sáng mai từ 8 giờ Sales sẽ trả lời mình ngay ạ.',
  so_tay: '## Chào khách mới\nDạ The Vagabond chào mình ạ.', co_khoa_meta: 1, duoc_sua: 1, cua_nhan_meta: '/api/method/vagabond.hop_thu_khach.meta' } };

var DU_LIEU = {
  'vagabond.hop_thu_khach.dem': { message: { so: 6 } },
  'vagabond.hop_thu_khach.danh_sach': DANH_SACH,
  'vagabond.hop_thu_khach.mo': MO,
  'vagabond.hop_thu_khach.thong_tin': THONG_TIN,
  'vagabond.hop_thu_khach.giai_doan': GIAI_DOAN,
  'vagabond.hop_thu_khach.cai_dat': CAI_DAT,
  'vagabond.hop_thu_don.mo_tao_don': MO_TAO_DON,
  'vagabond.hop_thu_don.xem_tong': { message: { tong: MO_TAO_DON.message.tong, mon: [], loi: [], thieu: [] } },
  'vagabond.hop_thu_don.so_dia_chi': SO_DC
};

async function moHopThu(t) {
  await t.fill('.vgbtim', 'chat tư vấn');
  await t.waitForSelector('#vgbKQ .hub');
  await t.evaluate(function () {
    var h = Array.prototype.slice.call(document.querySelectorAll('#vgbKQ .hub')).filter(function (x) { return (x.innerText || '').indexOf('Chat tư vấn khách') >= 0; })[0];
    h.click();
  });
  await t.waitForSelector('.hk-d, .hk-tb', { timeout: 10000 });
  await t.waitForTimeout(500);
}
async function moHoiThoai(t) { await moHopThu(t); await t.click('.hk-d'); await t.waitForSelector('.hk-goi, .hk-ngn'); await t.waitForTimeout(500); }
async function moKhach(t, tab) {
  await moHoiThoai(t);
  await t.click('#vgbAct');
  await t.waitForSelector('.hk-tab');
  if (tab) { await t.click('.hk-tab [data-tab="1"]'); await t.waitForSelector('.hk-tongw .hk-tong'); }
  else await t.waitForSelector('.hk-o3');
  await t.waitForTimeout(500);
}

var MO_DAI = JSON.parse(JSON.stringify(MO));
MO_DAI.message.tin = Array.from({ length: 40 }, function (_, i) {
  return Object.assign({}, MO.message.tin[0], { name: 'X' + i, chieu: i % 3 ? 'Vào' : 'Ra', trang_thai: i % 3 ? 'Đã nhận' : 'Đã gửi', noi_dung: 'Tin thử số ' + i + ', dài vừa đủ để xuống hai dòng trên điện thoại' });
});
/* v1072: khách đã xem tới tin 09:30, chưa xem tin 09:34. */
var MO_XEM = JSON.parse(JSON.stringify(MO));
MO_XEM.message.ht.kenh = 'instagram'; MO_XEM.message.du_thao = [];
MO_XEM.message.tin.push({ name: 'T4', chieu: 'Ra', loai: 'Chữ', noi_dung: 'Dạ được ạ, em giữ 2 hộp giao ngày 24 cho mình nha.', luc: '2026-11-20 09:30:00', nguon: 'Sales', ten_nguoi: 'Sales ca sáng', trang_thai: 'Đã gửi' },
  { name: 'T5', chieu: 'Ra', loai: 'Chữ', noi_dung: 'Mình cho em xin địa chỉ giao ạ.', luc: '2026-11-20 09:34:00', nguon: 'Sales', ten_nguoi: 'Sales ca sáng', trang_thai: 'Đã gửi' });
MO_XEM.message.tin.forEach(function (x) { x.hoi_thoai = 'HT-1'; });
MO_XEM.message.da_xem = { 'HT-1': '2026-11-20 09:30:00' };
/* v1060: khách nhắn ba kênh chung một khung chat; và thanh gợi ý gộp khi khách nhắn số trùng hồ sơ. */
var MO_BA = JSON.parse(JSON.stringify(MO));
MO_BA.message.tin[0].hoi_thoai = 'HT-Z'; MO_BA.message.tin[1].hoi_thoai = 'HT-Z'; MO_BA.message.tin[2].hoi_thoai = 'HT-1';
MO_BA.message.kenh_ds = [
  { ht: 'HT-1', kenh: 'facebook', ten_kenh: 'Facebook', khach_nhan_cuoi: '2026-11-20 09:28:00', mo: 1, con: 'Còn 23 giờ', gui_bat: 1 },
  { ht: 'HT-Z', kenh: 'zalo', ten_kenh: 'Zalo', khach_nhan_cuoi: '2026-11-20 09:12:00', mo: 1, con: 'Còn 6 ngày', gui_bat: 1 },
  { ht: 'HT-I', kenh: 'instagram', ten_kenh: 'Instagram', khach_nhan_cuoi: '2026-11-18 09:12:00', mo: 0, con: 'Hết giờ nhắn', gui_bat: 1 }
];
var DS_BA = JSON.parse(JSON.stringify(DANH_SACH));
DS_BA.message.ds[0].kenh_khac = ['instagram', 'zalo']; DS_BA.message.ds[0].nhom = ['HT-1', 'HT-Z', 'HT-I'];
var MO_GOP = JSON.parse(JSON.stringify(MO_DAI));
MO_GOP.message.goi_y_gop = { sdt: '0900000123', ho_so: [{ khach: 'KH-THU-1', ten: 'Chị Thu Hà Minh Hoạ' }], kenh: [] };
var DU_BA = Object.assign({}, DU_LIEU, { 'vagabond.hop_thu_khach.mo': MO_BA, 'vagabond.hop_thu_khach.danh_sach': DS_BA });
var DU_GOP = Object.assign({}, DU_LIEU, { 'vagabond.hop_thu_khach.mo': MO_GOP });
var MO_CHO = JSON.parse(JSON.stringify(MO));
MO_CHO.message.cho_khac = 3; MO_CHO.message.danh_gia = { duoc: 1, goi_y: 1, cua_hang: [] }; MO_CHO.message.xung = 'chị';
MO_CHO.message.cau_mau = [{ ten: 'Chào khách mới', chu: 'Dạ The Vagabond chào mình ạ.' }, { ten: 'Phí giao hàng', chu: 'Dạ phí giao tính theo quãng đường, mình cho em xin địa chỉ để em báo phí ạ.' },
  { ten: 'Giờ giao trong ngày', chu: 'Dạ tiệm giao từ 9h tới 19h, mình chọn khung giờ hai tiếng giúp em ạ.' }];
var MO_TAT = JSON.parse(JSON.stringify(MO));
MO_TAT.message.gui_bat = 0;
var DU_CHO = Object.assign({}, DU_LIEU, { 'vagabond.hop_thu_khach.mo': MO_CHO });
var DU_TAT = Object.assign({}, DU_LIEU, { 'vagabond.hop_thu_khach.mo': MO_TAT });
/* v1066: Zalo cá nhân của tiệm, ở danh sách, khung chat, Việc khác và mục Kết nối kênh. */
var MO_ZCN = JSON.parse(JSON.stringify(MO_CHO));
Object.assign(MO_ZCN.message.ht, { kenh: 'zalo_cn', ten_kenh: 'Zalo cá nhân' }); MO_ZCN.message.cua_so.chu = 'Còn 30 ngày';
var DS_ZCN = JSON.parse(JSON.stringify(DANH_SACH));
Object.assign(DS_ZCN.message.ds[0], { kenh: 'zalo_cn', con: 'Còn 30 ngày' });
var CD_ZCN = JSON.parse(JSON.stringify(CAI_DAT));
CD_ZCN.message.ket_noi = { sua: 1, bat: 1, don_ve_erp: 0, len_don_erp: 0, khoa: {},
  pancake: [{ kenh: 'zalo_cn', ten: 'Zalo cá nhân', o_nguon: '', o_trang: 'pc_zcn_trang', o_ma: 'pc_zcn_ma', nguon: 'Pancake', trang: 'pzl_800000000000000001', co_ma: 1, tt: {} }],
  kenh: [{ ma: 'zalo', ten: 'Zalo', o_nhan: 'zl_nhan', o_gui: 'zl_gui', nhan: 1, gui: 1 }, { ma: 'zalo_cn', ten: 'Zalo cá nhân', o_nhan: 'zcn_nhan', o_gui: 'zcn_gui', nhan: 1, gui: 0 }] };
var DU_ZCN = Object.assign({}, DU_LIEU, { 'vagabond.hop_thu_khach.mo': MO_ZCN, 'vagabond.hop_thu_khach.danh_sach': DS_ZCN, 'vagabond.hop_thu_khach.cai_dat': CD_ZCN,
  'vagabond.hop_thu_khach.ds_khong_phai_khach': { message: [{ ht: 'HT-8', ten: 'Người nhà minh hoạ', luc: '2026-11-20 08:00:00' }] } });
/* v1144: Zalo riêng chỉ chủ số Zalo xem: danh sách, khung chat, Việc khác, phần khai của quản trị và của chủ. */
var MO_ZR = JSON.parse(JSON.stringify(MO_ZCN));
Object.assign(MO_ZR.message.ht, { kenh: 'zalo_rieng', ten_kenh: 'Zalo riêng' }); MO_ZR.message.du_thao = []; 
var DS_ZR = JSON.parse(JSON.stringify(DS_ZCN));
Object.assign(DS_ZR.message.ds[0], { kenh: 'zalo_rieng', co_du_thao: 0 });
Object.assign(DS_ZR.message.ds[1], { kenh: 'zalo_rieng', la_nhom: 1, ten_hien: 'Nhóm Lớp Minh Hoạ', tin_cuoi: 'Bạn Giả: cuối tuần họp nhé' });
DS_ZR.message.kenh.push({ ma: 'zalo_rieng', ten: 'Zalo riêng', nhan: 1 });
function cdZr(quanTri) {
  var c = JSON.parse(JSON.stringify(CD_ZCN)), k = c.message.ket_noi;
  k.sua = c.message.duoc_sua = quanTri ? 1 : 0;
  k.rieng = { chu: 'chu@vagabond.thu', ten: 'Sales Minh Hoạ', la_chu: quanTri ? 0 : 1, duoc_doi: quanTri ? 0 : 1 };
  k.kenh.push({ ma: 'zalo_rieng', ten: 'Zalo riêng', o_nhan: 'zcr_nhan', o_gui: 'zcr_gui', nhan: 1, gui: 1 });
  k.pancake.push({ kenh: 'zalo_rieng', ten: 'Zalo riêng', o_nguon: '', o_trang: 'pc_zcr_trang', o_ma: 'pc_zcr_ma', nguon: 'Pancake', trang: 'pzl_800000000000000002', co_ma: 1, tt: { luc: '2026-11-20 09:29:00', ok: 1 } });
  return c;
}
function duZr(quanTri) { return Object.assign({}, DU_ZCN, { 'vagabond.hop_thu_khach.mo': MO_ZR, 'vagabond.hop_thu_khach.danh_sach': DS_ZR, 'vagabond.hop_thu_khach.cai_dat': cdZr(quanTri) }); }
async function moChatZr(t) { await moHopThu(t); await t.click('.hk-d'); await t.waitForSelector('.hk-dai [data-them]'); await t.waitForTimeout(700); }
async function moCdZr(t) {
  await moHopThu(t); await t.click('#vgbAct'); await t.waitForSelector('[data-knchu]');
  await t.evaluate(function () { document.querySelector('[data-knchu]').scrollIntoView({ block: 'center' }); }); await t.waitForTimeout(400);
}
/* v1082: nhóm chat, tên người đặt chưa rõ Anh hay Chị, menu bánh đang có. */
var MO_NHOM = JSON.parse(JSON.stringify(MO_ZCN));
Object.assign(MO_NHOM.message, { nhom: 1, du_thao: [] }); Object.assign(MO_NHOM.message.ht, { ten_hien: 'Nhóm đặt bánh Công ty Minh Hoạ', ma_khach_kenh: 'pzl_g_1', la_nhom: 1, khach: '', sdt: '' });
MO_NHOM.message.tin.forEach(function (x, i) { if (x.chieu === 'Vào') x.nguoi_gui = i ? 'Lan Kế Toán' : 'Minh Hành Chính'; });
var DS_NHOM = JSON.parse(JSON.stringify(DS_ZCN));
Object.assign(DS_NHOM.message.ds[0], { ten_hien: 'Nhóm đặt bánh Công ty Minh Hoạ', la_nhom: 1, tin_cuoi: 'Lan Kế Toán: giao ngày 24 được không em?' });
var TD_TEN = JSON.parse(JSON.stringify(MO_TAO_DON)); TD_TEN.message.p.ten = TD_TEN.message.p.ten_may = 'Thu Hà Nguyễn';
TD_TEN.message.goi = { ten: 'Thu Hà Nguyễn', tu: 'kenh', xung: '' };
var DU_1082 = Object.assign({}, DU_LIEU, { 'vagabond.hop_thu_khach.mo': MO_NHOM, 'vagabond.hop_thu_khach.danh_sach': DS_NHOM, 'vagabond.hop_thu_don.mo_tao_don': TD_TEN,
  'vagabond.hop_thu_don.menu_dang_co': { message: { so: 4, ngoai: ['Bánh Ổ Minh Hoạ, size 16cm'],
    chu: 'Dạ hôm nay tiệm đang có sẵn:\n- Kankin: 12cm 580.000 đ, 16cm 880.000 đ\n- Epi: 12cm 600.000 đ\n- Hannari: 16cm 920.000 đ\n- Roman De La Rose: 12cm 620.000 đ\n\nXem ảnh và đặt bánh tại: https://thevagabondpatisserie.com/banh-co-san-hom-nay' } } });
async function moCdZcn(t) {
  await moHopThu(t); await t.click('#vgbAct'); await t.waitForSelector('[data-kpkds]');
  await t.evaluate(function () { document.querySelector('[data-kpkds]').scrollIntoView({ block: 'center' }); }); await t.waitForTimeout(400);
}
/* Mép trên của hàng kênh và mép dưới cùng của khung cuộn: phải là hai thanh, không phải tin nhắn (anh Việt 25/12/2026). */
function khongLoi() {
  var c = document.querySelector('#hkC2') || document.querySelector('.hk-goi').closest('.vb'), r = c.getBoundingClientRect();
  [[r.top + 2, '.hk-dai'], [Math.min(r.bottom, innerHeight) - 3, '.hk-soan']].forEach(function (x) {
    for (var i = 1; i < 10; i++) {
      var e = document.elementFromPoint(r.left + r.width * i / 10, x[0]);
      if (!e || !e.closest(x[1])) throw new Error('tin lòi ra ngoài ' + x[1] + ': ' + (e && e.className));
    }
  });
}
function cuonGiua() {
  var c = document.querySelector('#hkC2') || document.querySelector('.hk-goi').closest('.vb');
  c.scrollTop = Math.round((c.scrollHeight - c.clientHeight) / 2);
}

module.exports = [
  { ten: 'hop-thu', cho: '.gwrap', du_lieu: DU_LIEU, mo: moHopThu },
  { ten: 'hoi-thoai', cho: '.gwrap', du_lieu: DU_LIEU, mo: moHoiThoai },
  { ten: 'da-xem', cho: '.gwrap', du_lieu: Object.assign({}, DU_LIEU, { 'vagabond.hop_thu_khach.mo': MO_XEM }), mo: async function (t) {
    await moHopThu(t); await t.click('.hk-d'); await t.waitForSelector('.hk-xem'); await t.waitForTimeout(500);
    await t.evaluate(function () {
      var o = document.querySelector('#hkHt .hk-soan'); /* chỉ điện thoại: chat ít tin, ô trả lời sát đáy */
      if (o && Math.abs(o.getBoundingClientRect().bottom - window.innerHeight) > 1) throw new Error('ô trả lời không sát đáy: ' + o.getBoundingClientRect().bottom);
    });
  } },
  { ten: 'thong-tin', cho: '.gwrap', du_lieu: DU_LIEU, mo: function (t) { return moKhach(t, 0); } },
  { ten: 'tao-don', cho: '.gwrap', du_lieu: DU_LIEU, mo: function (t) { return moKhach(t, 1); } },
  { ten: 'so-dia-chi', cho: '.gwrap', du_lieu: DU_LIEU, mo: async function (t) { await moKhach(t, 1); await t.click('[data-sodc]'); await t.waitForSelector('.sh .hk-g'); await t.waitForTimeout(300); } },
  { ten: 'giai-doan', cho: '.gwrap', du_lieu: DU_LIEU, mo: async function (t) { await moHopThu(t); await t.click('[data-gd]'); await t.waitForSelector('.hk-pheu'); await t.waitForTimeout(400); } },
  { ten: 'cai-dat', cho: '.gwrap', du_lieu: DU_LIEU, mo: async function (t) { await moHopThu(t); await t.click('#vgbAct'); await t.waitForSelector('.hk-cd'); await t.waitForTimeout(400); } },
  /* Máy đo sẽ báo "bị che" ở tin nằm nửa dưới hai thanh: đúng ý, vì màn đang cuộn dở. */
  /* v1059: cuộn giữa hội thoại dài, đầu màn và ô trả lời phải đứng yên, không tin nào lòi ra hai mép. */
  { ten: 'hoi-thoai-cuon', cho: '.gwrap', du_lieu: Object.assign({}, DU_LIEU, { 'vagabond.hop_thu_khach.mo': MO_DAI }), mo: async function (t) { await moHoiThoai(t); await t.evaluate(cuonGiua); await t.waitForTimeout(300); await t.evaluate(khongLoi); } },
  { ten: 'thong-tin-cong-ty', cho: '.gwrap', chi: ['390x844', '360x780'], du_lieu: DU_LIEU, mo: async function (t) { await moKhach(t, 0); await t.evaluate(function () { document.querySelector('[data-cty]').scrollIntoView({ block: 'center' }); }); await t.waitForTimeout(300); } },
  { ten: 'sua-cong-ty', cho: '.gwrap', chi: ['390x844', '360x780'], du_lieu: DU_LIEU, mo: async function (t) { await moKhach(t, 0); await t.click('[data-cty="0"]'); await t.waitForSelector('.sh [data-tra]'); await t.waitForTimeout(400); } },
  { ten: 'tao-don-vat', cho: '.gwrap', chi: ['390x844', '360x780'], du_lieu: DU_LIEU, mo: async function (t) { await moKhach(t, 1); await t.evaluate(function () { document.querySelector('[data-ct="vat"]').click(); }); await t.waitForSelector('[data-laycty]'); await t.evaluate(function () { document.querySelector('[data-laycty]').scrollIntoView({ block: 'center' }); }); await t.waitForTimeout(400); } },
  /* v1060: khách chờ tiếp theo và lời khen; kênh chưa bật gửi thì nút gửi mờ; máy tính gõ / ra câu mẫu; Việc khác. */
  { ten: 'khach-cho', cho: '.gwrap', du_lieu: DU_CHO, mo: async function (t) { await moHoiThoai(t); await t.waitForSelector('[data-tiep]'); } },
  { ten: 'kenh-chua-gui', cho: '.gwrap', du_lieu: DU_TAT, mo: moHoiThoai },
  { ten: 'go-cau-mau', cho: '.gwrap', chi: ['1190x800', '1440x900'], du_lieu: DU_CHO, mo: async function (t) { await moHopThu(t); await t.waitForSelector('.hk-soan textarea'); await t.type('.hk-soan textarea', '/giao'); await t.waitForSelector('.hk-cn .on'); await t.waitForTimeout(200); } },
  { ten: 'loc-da-doc', cho: '.gwrap', chi: ['390x844', '1366x768'], du_lieu: DU_LIEU, mo: async function (t) { await moHopThu(t); await t.click('.hk-lcg [data-lcgn="0"]'); await t.waitForTimeout(400); } },
  { ten: 'viec-khac', cho: '.gwrap', chi: ['390x844'], du_lieu: DU_CHO, mo: async function (t) { await moHoiThoai(t); await t.click('.hk-dai [data-them]'); await t.waitForSelector('.sh .shi'); await t.waitForTimeout(300); } },
  { ten: 'gop-ds', cho: '.gwrap', du_lieu: DU_BA, chi: ['390x844', '360x780'], mo: moHopThu },
  { ten: 'gop-ba-kenh', cho: '.gwrap', du_lieu: DU_BA, mo: async function (t) { await moHoiThoai(t); await t.waitForSelector('.hk-qua .chip.on'); } },
  { ten: 'gop-goi-y', cho: '.gwrap', du_lieu: DU_GOP, mo: async function (t) { await moHoiThoai(t); await t.waitForSelector('.hk-gop'); await t.evaluate(cuonGiua); await t.waitForTimeout(300); await t.evaluate(khongLoi); } },
  { ten: 'zcn-ds', cho: '.gwrap', du_lieu: DU_ZCN, chi: ['390x844'], mo: moHopThu },
  { ten: 'zcn-viec-khac', cho: '.gwrap', chi: ['390x844'], du_lieu: DU_ZCN, mo: async function (t) { await moHoiThoai(t); await t.click('.hk-dai [data-them]'); await t.waitForSelector('.sh .shi'); await t.waitForTimeout(300); } },
  { ten: 'zcn-cai-dat', cho: '.gwrap', chi: ['390x844'], du_lieu: DU_ZCN, mo: moCdZcn },
  { ten: 'zcn-nhan-lai', cho: '.gwrap', chi: ['390x844'], du_lieu: DU_ZCN, mo: async function (t) { await moCdZcn(t); await t.click('[data-kpkds]'); await t.waitForSelector('.sh .shi'); await t.waitForTimeout(300); } },
  { ten: 'zr-ds', cho: '.gwrap', chi: ['390x844'], du_lieu: duZr(0), mo: moHopThu },
  { ten: 'zr-chat', cho: '.gwrap', chi: ['390x844'], du_lieu: duZr(0), mo: moChatZr },
  { ten: 'zr-viec-khac', cho: '.gwrap', chi: ['390x844'], du_lieu: duZr(0), mo: async function (t) { await moChatZr(t); await t.click('.hk-dai [data-them]'); await t.waitForSelector('.sh .shi'); await t.waitForTimeout(300); } },
  { ten: 'zr-cai-dat-chu', cho: '.gwrap', chi: ['390x844'], du_lieu: duZr(0), mo: moCdZr },
  { ten: 'zr-cai-dat-quan-tri', cho: '.gwrap', chi: ['390x844'], du_lieu: duZr(1), mo: moCdZr },
  { ten: 'nhom-ds', cho: '.gwrap', chi: ['390x844'], du_lieu: DU_1082, mo: moHopThu },
  { ten: 'nhom-chat', cho: '.gwrap', chi: ['390x844'], du_lieu: DU_1082, mo: moHoiThoai },
  { ten: 'ten-nguoi-dat', cho: '.gwrap', chi: ['390x844'], du_lieu: DU_1082, mo: function (t) { return moKhach(t, 1); } },
  { ten: 'gui-menu', cho: '.gwrap', chi: ['390x844', '1366x768'], du_lieu: DU_1082, mo: async function (t) { await moHoiThoai(t); await t.click('[data-v="menu"]'); await t.waitForSelector('.sh [data-gui]'); await t.waitForTimeout(300); } },
  { ten: 'may-ba-cot', cho: '.gwrap', du_lieu: DU_LIEU, chi: ['1190x743', '1366x768', '1440x900', '1853x900'], mo: async function (t) { await moHopThu(t); await t.waitForSelector('#hkC3 .hk-o3'); await t.waitForTimeout(500); } }
];
