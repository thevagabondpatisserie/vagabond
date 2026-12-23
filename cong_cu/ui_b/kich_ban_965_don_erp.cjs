/* v965, v975 sổ đơn ERP: bảng xem đơn ở Quản lý đơn hàng đặt trước, thẻ Tạo đơn mở ngoài chat (lên đơn,
 * sửa đơn web), mã QR, huỷ, ghi đã trả. Chạy đúng app_bep.js, chỉ giả biên API. Dữ liệu bịa.
 *   node cong_cu/ui_b/chup.cjs --kich-ban cong_cu/ui_b/kich_ban_965_don_erp.cjs --che-do bat --khung 390x844 --ra /tmp/anh965 */
'use strict';
var goc = require('./kich_ban_745_so_don.cjs');
var MA = 'VGB2701E0012', D = 'vagabond.hop_thu_don.', X = 'vagabond.sua_don.';
var dl = JSON.parse(JSON.stringify(goc[0].du_lieu)), ds = dl['vagabond.so_don.danh_sach'].message;
ds.len_don = 1;
ds.rows.forEach(function (r) { r.don_erp = MA; });
var MON = [{ dong: 'a', ma: 'M1', ten: 'Classic Panettone 680gr', sl: 2, gia: 760000, giam: 0, anh: '', qua: 0 }, { dong: 'b', ma: 'M2', ten: 'Nến số', sl: 1, gia: 0, giam: 0, anh: '', qua: 1 }];
var DON = { ma: MA, tt: 0, tt_ten: 'Mới', khoa: '', phien_ban: 'PB1', nguon: 'Sales lên đơn', huy_ly_do: '', len_luc: '2027-01-02 09:12',
  p: { ten: 'Chị Mẫu Thử', sdt: '0900000123', nhan_rieng: 1, ten_nhan: 'Anh Nhận Thử', sdt_nhan: '0900000456', tu_lay: 0, cua_hang: 'TCV', dia_chi: '5 Hẻm Minh Hoạ, Phường Giả, TP Thủ Đức',
    ngay: '2027-01-03', khung_gio: '13h - 15h', mon: MON, phi_giao: 30000, giam: 50000, loi_chuc: 'Chúc mừng năm mới cô Lan', ghi_chu: 'Ít ngọt', the: [33], hd: 1, mst: '0100000000', ten_cty: 'Công ty TNHH Mẫu Thử', dia_chi_cty: '1 Đường Giả', email_hd: 'ketoan@mau.vn' },
  tien: { hang: 1520000, giam: 50000, phi: 30000, tong: 1500000, da_tra: 500000, con: 1000000 },
  tra: [{ k: 'tien_mat', ten: 'Tiền mặt', so: 0 }, { k: 'chuyen_khoan', ten: 'Chuyển khoản', so: 500000 }, { k: 'the', ten: 'Quẹt thẻ', so: 0 }], tu_ngan_hang: 500000,
  erp: { tt: 'cho_giao', so: 'SAL-ORD-2027-00012', erp_loi: '', ycsx: 'doi', ycsx_phieu: ['MAT-MR-2027-00031'] } };
function xem(them) { return { message: { duoc_ghi: 1, don: Object.assign({}, DON, them) } }; }
var THE = { ma: '', trang_thai: 'Nháp', p: { ten: '', sdt: '', nguoi_nhan_la_nguoi_dat: 1, tai_quay: 0, mon: [], thanh_toan: 'chuyen_khoan', sales: 'sales@mau.vn', the: [] }, tong: { tien_mon: 0, tong: 0 }, da_len: [],
  ht: { kenh: '', ten_kenh: '', khach: '', ten_kenh_khach: '', anh: '', nguon: 'Sales lên đơn' }, so_dia_chi: [],
  cua_hang: [{ ma: 'TCV', ten: '9TCV', nhan: 'Nhận tại 9TCV', ngan: '9TCV', dia_chi: '9 Đường Giả' }, { ma: 'SALES', ten: 'D1', nhan: 'Nhận tại D1', ngan: 'D1', dia_chi: '1 Đường Giả' }],
  khung_gio: ['7h - 9h', '9h - 11h', '11h - 13h', '13h - 15h', '15h - 17h', '17h - 19h', '19h - 21h'],
  thanh_toan: [{ ma: 'chuyen_khoan', ten: 'Chuyển khoản', dung: 1, giai_thich: 'Khách quét mã QR của đúng đơn này.' }, { ma: 'tien_mat', ten: 'Tiền mặt', dung: 1, giai_thich: 'Thu khi giao.' }, { ma: 'the', ten: 'Thẻ qua link', dung: 0, giai_thich: '' }],
  sales: [{ ma: 'sales@mau.vn', ten: 'Sales Mẫu' }], diem_club: 0, erp: 0, ai: 0, phien_ban: '', tu_dien: {} };
var THE_SUA = Object.assign({}, THE, { tong: { tien_mon: 1520000, phi_khach: 30000, giam: 50000, tong: 1500000 }, ht: Object.assign({}, THE.ht, { nguon: 'Đơn web' }),
  p: { ten: DON.p.ten, sdt: DON.p.sdt, nguoi_nhan_la_nguoi_dat: 0, ten_nhan: DON.p.ten_nhan, sdt_nhan: DON.p.sdt_nhan, tai_quay: 0, cua_hang: 'TCV', dia_chi: DON.p.dia_chi, ngay: DON.p.ngay, khung_gio: DON.p.khung_gio, mon: MON,
    phi_giao: 30000, giam: 50000, ly_do_giam: '', loi_chuc: DON.p.loi_chuc, ghi_chu: 'Ít ngọt\nGọi trước khi giao', vat: 1, mst: DON.p.mst, ten_cty: DON.p.ten_cty, dia_chi_cty: DON.p.dia_chi_cty, email_hd: DON.p.email_hd, the: [], sales: '', thanh_toan: '' },
  sua: { ma: MA, ma_don: MA, nguon: 'ERP', trong_erp: 1, don_goc: 1, tong_cu: 1500000, da_tra: 500000, phien_ban: 'PB1', giu_giam: 0 } });
dl[D + 'mo_tao_don'] = { message: THE };
dl[D + 'tim_mon'] = { message: [{ ma: 'M1', ten: 'Classic Panettone 680gr', gia: 760000, anh: '' }, { ma: 'M3', ten: 'Bánh sinh nhật Candle 18cm', gia: 890000, anh: '' }] };
dl[D + 'luu_nhap'] = { message: { ok: 1, ma: 'NHAP-1', phien_ban: 'P1', thieu: [], o_thieu: [], khach: '' } };
dl[D + 'xem_tong'] = { message: { tong: { tien_mon: 890000, phi_khach: 0, giam: 0, tong: 890000 }, loi: [], thieu: ['Chưa có địa chỉ giao.', 'Chưa chọn khung giờ nhận.'], o_thieu: ['dia_chi', 'khung_gio'] } };
dl[D + 'len_don'] = { message: { ok: 1, ma_don: MA, loi_nhan: 'Đã lên đơn ' + MA + '.' } };
dl[X + 'mo_sua_don'] = { message: THE_SUA };
dl[X + 'xem_sua'] = { message: { thay_doi: ['Classic Panettone 680gr: 2 thành 3'], tong_cu: 1500000, tong_moi: 2260000, da_tra: 500000, cau: 'Khách còn phải trả 1.760.000 đ. Mở đơn, bấm Mã QR, link nếu khách chuyển khoản.', loi: [] } };
dl[X + 'cap_nhat_don'] = { message: { ok: 1, ma_don: MA, loi_nhan: 'Đã cập nhật đơn.', gui_qr: 0 } };
dl['vagabond.don_erp.lay_qr'] = { message: { link: 'https://mau.vn/tt/1', so_tien: 1000000, noi_dung: MA, anh: 'data:image/svg+xml;utf8,<svg xmlns="http://www.w3.org/2000/svg" width="230" height="230"><rect width="230" height="230" fill="%23ddd"/></svg>' } };
dl['vagabond.don_erp.mo'] = xem();
var dlSua = Object.assign({}, dl, (function () { var o = {}; o[D + 'xem_tong'] = { message: { tong: THE_SUA.tong, loi: [], thieu: [], o_thieu: [] } }; return o; })());
/* Ghi nhầm đủ tiền: vẫn phải mở lại sửa được. */
var dlDu = Object.assign({}, dl, { 'vagabond.don_erp.mo': xem({ tt: 1, tt_ten: 'Đã xác nhận', tu_ngan_hang: 0, tien: Object.assign({}, DON.tien, { da_tra: 1500000, con: 0 }),
  tra: [{ k: 'tien_mat', ten: 'Tiền mặt', so: 0 }, { k: 'chuyen_khoan', ten: 'Chuyển khoản', so: 0 }, { k: 'the', ten: 'Quẹt thẻ', so: 1500000 }] }) });
var dlKhoa = Object.assign({}, dl, { 'vagabond.don_erp.mo': xem({ tt: 2, tt_ten: 'Đang giao', khoa: 'Đơn đang giao hoặc đã giao, không sửa nội dung nữa.' }) });

function sai(c, x) { if (!c) throw new Error(x); }
async function moMoi(t) { await goc[0].mo(t); await t.click('#sddLenDon'); await t.waitForSelector('[data-lendon]'); await t.waitForTimeout(400); }
async function moXem(t) { await goc[0].mo(t); await t.evaluate(function () { document.querySelector('[data-sddthe]').click(); }); await t.waitForSelector('#ddeGoc'); await t.waitForTimeout(400); }
async function moSua(t) { await moXem(t); await t.click('#ddeSua'); await t.waitForSelector('[data-capnhat]'); await t.waitForTimeout(400); }
async function toi(t, sel, block) { await t.evaluate(function (a) { document.querySelector(a[0]).scrollIntoView({ block: a[1] }); }, [sel, block || 'center']); await t.waitForTimeout(300); }
/* Đi thật cả chuỗi: gõ khách, thêm món, bấm Tạo đơn; đọc đúng dữ liệu gửi máy chủ. */
async function chuoi(t) {
  var gui = [];
  t.on('request', function (q) { if (/luu_nhap|len_don/.test(q.url())) gui.push(q.url().split('.').pop() + ' ' + decodeURIComponent((q.postData() || '').replace(/\+/g, ' '))); });
  await moMoi(t);
  await t.fill('[data-o="ten"]', 'Khách Thử'); await t.fill('[data-o="sdt"]', '0900000789');
  await t.click('[data-themmon]'); await t.waitForSelector('text=Bánh sinh nhật Candle 18cm'); await t.click('text=Bánh sinh nhật Candle 18cm'); await t.waitForTimeout(500);
  sai(await t.inputValue('[data-o="ten"]') === 'Khách Thử', 'mất chữ đã gõ khi vẽ lại thẻ');
  await t.click('[data-lendon]'); await t.waitForSelector('#ddeCp'); await t.waitForTimeout(300);
  sai(gui.some(function (x) { return /^luu_nhap/.test(x) && /Khách Thử/.test(x) && /M3/.test(x); }) && gui.some(function (x) { return /^len_don/.test(x) && /NHAP-1/.test(x); }), 'dữ liệu gửi sai: ' + gui.join(' | '));
}
async function capNhat(t) {
  await moSua(t); await t.click('[data-them="0"]'); await t.waitForTimeout(300); await t.click('[data-capnhat]');
  await t.waitForSelector('text=2 thành 3'); await t.waitForTimeout(300);
}
module.exports = [
  { ten: 'nut-len-don', cho: '.gwrap', du_lieu: dl, mo: goc[0].mo },
  { ten: 'tao-don-moi', cho: '.gwrap', du_lieu: dl, mo: moMoi },
  { ten: 'tao-don-duoi', cho: '.gwrap', du_lieu: dl, mo: async function (t) { await moMoi(t); await toi(t, '.hk-tongw', 'end'); } },
  { ten: 'tao-don-chuoi-qr', cho: '.gwrap', du_lieu: dl, mo: chuoi },
  { ten: 'nhac-truoc-khi-tao', cho: '.gwrap', du_lieu: Object.assign({}, dl, { [D + 'len_don']: { message: { ok: 0, nhac: ['Số 0900000789 đã có đơn nhận cùng ngày: VGB2701E0003 (1.250.000 đ). Kiểm lại có phải lên trùng không.',
    'Đơn gấp: nhận 13h - 15h hôm nay, bây giờ là 11:20. Hỏi cửa hàng làm kịp chưa.', 'Bánh sinh nhật Candle 18cm: Kiểm bánh hôm nay còn bán được 0, đơn cần 1.'] } } }),
    mo: async function (t) { await moMoi(t); await t.click('[data-lendon]'); await t.waitForSelector('text=Vẫn tạo đơn'); await t.waitForTimeout(300); } },
  { ten: 'xem-don', cho: '.gwrap', du_lieu: dl, mo: moXem },
  { ten: 'xem-don-duoi', cho: '.gwrap', du_lieu: dl, mo: async function (t) { await moXem(t); await toi(t, '#ddeHuy'); } },
  { ten: 'sua-don-tren', cho: '.gwrap', du_lieu: dlSua, mo: moSua },
  { ten: 'sua-don-mon', cho: '.gwrap', du_lieu: dlSua, mo: async function (t) { await moSua(t); await toi(t, '[data-themmon]'); } },
  { ten: 'sua-don-duoi', cho: '.gwrap', du_lieu: dlSua, mo: async function (t) { await moSua(t); await toi(t, '.hk-tongw', 'end'); } },
  { ten: 'cap-nhat-xem-truoc', cho: '.gwrap', du_lieu: dlSua, mo: capNhat },
  { ten: 'ghi-tra', cho: '.gwrap', du_lieu: dl, mo: async function (t) { await moXem(t); await t.click('#ddeTra'); await t.waitForSelector('#ddeTraOk'); await t.waitForTimeout(300); } },
  { ten: 'da-du-tien', cho: '.gwrap', du_lieu: dlDu, mo: async function (t) { await moXem(t); sai(!(await t.$('#ddeQr')), 'đủ tiền mà còn nút mã QR'); await toi(t, '#ddeHuy'); } },
  { ten: 'huy-don', cho: '.gwrap', du_lieu: dl, mo: async function (t) { await moXem(t); await t.click('#ddeHuy'); await t.waitForSelector('#ddeHuyOk'); await t.waitForTimeout(300); } },
  { ten: 'don-khoa', cho: '.gwrap', du_lieu: dlKhoa, mo: moXem }
];
