/* v965 sổ đơn ERP: nút Lên đơn ở Quản lý đơn hàng đặt trước, màn Lên đơn, sửa đơn, huỷ, ghi đã trả.
 * Chạy đúng app_bep.js, chỉ giả biên API. Dữ liệu bịa.
 *   node cong_cu/ui_b/chup.cjs --kich-ban cong_cu/ui_b/kich_ban_965_don_erp.cjs --che-do bat --khung 390x844 --ra /tmp/anh965 */
'use strict';
var goc = require('./kich_ban_745_so_don.cjs');
var MA = 'VGB2701E0012';
var dl = JSON.parse(JSON.stringify(goc[0].du_lieu)), ds = dl['vagabond.so_don.danh_sach'].message;
ds.len_don = 1;
ds.rows.forEach(function (r) { r.don_erp = MA; });
var CHUNG = { khung_gio: ['7h - 9h', '9h - 11h', '11h - 13h', '13h - 15h', '15h - 17h', '17h - 19h', '19h - 21h'],
  cua_hang: [{ ma: 'SALES', ten: 'D1', dia_chi: '1 Đường Giả' }, { ma: 'TCV', ten: '9TCV', dia_chi: '9 Đường Giả' }, { ma: 'NVHTN', ten: 'NVHTN', dia_chi: '4 Đường Giả' }],
  the: [{ k: 33, ten: 'Gọi trước' }, { k: 32, ten: 'Chụp ảnh trước' }, { k: 73, ten: 'Cấp đông' }, { k: 98, ten: 'Viết thiệp' }],
  hom_nay: '2027-01-02', duoc_ghi: 1, bat: 1 };
var DON = { ma: MA, tt: 0, tt_ten: 'Mới', khoa: '', phien_ban: 'PB1', nguon: 'Sales lên đơn', huy_ly_do: '', len_luc: '2027-01-02 09:12',
  p: { ten: 'Chị Mẫu Thử', sdt: '0900000123', nhan_rieng: 1, ten_nhan: 'Anh Nhận Thử', sdt_nhan: '0900000456', tu_lay: 0, cua_hang: 'TCV', dia_chi: '5 Hẻm Minh Hoạ, Phường Giả, TP Thủ Đức',
    ngay: '2027-01-03', khung_gio: '13h - 15h', mon: [{ dong: 'a', ma: 'M1', ten: 'Classic Panettone 680gr', sl: 2, gia: 760000, giam: 0, anh: '', qua: 0 }, { dong: 'b', ma: 'M2', ten: 'Nến số', sl: 1, gia: 27000, giam: 0, anh: '', qua: 0 }],
    phi_giao: 30000, giam: 50000, loi_chuc: 'Chúc mừng năm mới cô Lan', ghi_chu: 'Ít ngọt', the: [33], hd: 1, mst: '0100000000', ten_cty: 'Công ty TNHH Mẫu Thử', dia_chi_cty: '1 Đường Giả', email_hd: 'ketoan@mau.vn' },
  tien: { hang: 1547000, giam: 50000, phi: 30000, tong: 1527000, da_tra: 500000, con: 1027000 },
  tra: [{ k: 'tien_mat', ten: 'Tiền mặt', so: 0 }, { k: 'chuyen_khoan', ten: 'Chuyển khoản', so: 500000 }, { k: 'the', ten: 'Quẹt thẻ', so: 0 }], tu_ngan_hang: 500000,
  erp: { tt: 'cho_giao', so: 'SAL-ORD-2027-00012', erp_loi: '', ycsx: 'doi', ycsx_phieu: ['MAT-MR-2027-00031'] } };
dl['vagabond.don_erp.mo'] = { message: CHUNG };
dl['vagabond.don_erp.tim_mon'] = { message: [{ ma: 'M1', ten: 'Classic Panettone 680gr', gia: 760000, anh: '' }, { ma: 'M3', ten: 'Bánh sinh nhật Candle 18cm', gia: 890000, anh: '' }] };
dl['vagabond.don_erp.luu'] = { message: Object.assign({}, DON, { loi_nhan: 'Đã lên đơn ' + MA + '.' }) };
var dlSua = Object.assign({}, dl, { 'vagabond.don_erp.mo': { message: Object.assign({}, CHUNG, { don: DON }) } });
/* Ghi nhầm đủ tiền: vẫn phải mở lại sửa được. */
var dlDu = Object.assign({}, dl, { 'vagabond.don_erp.mo': { message: Object.assign({}, CHUNG, { don: Object.assign({}, DON, { tt: 1, tt_ten: 'Đã xác nhận', tu_ngan_hang: 0,
  tien: Object.assign({}, DON.tien, { da_tra: 1527000, con: 0 }), tra: [{ k: 'tien_mat', ten: 'Tiền mặt', so: 0 }, { k: 'chuyen_khoan', ten: 'Chuyển khoản', so: 0 }, { k: 'the', ten: 'Quẹt thẻ', so: 1527000 }] }) }) } });
var dlKhoa = Object.assign({}, dl, { 'vagabond.don_erp.mo': { message: Object.assign({}, CHUNG, { don: Object.assign({}, DON, { tt: 2, tt_ten: 'Đang giao', khoa: 'Đơn đang giao hoặc đã giao, không sửa nội dung nữa.' }) }) } });

async function moMoi(t) { await goc[0].mo(t); await t.click('#sddLenDon'); await t.waitForSelector('#ddeXn'); await t.waitForTimeout(400); }
async function moSua(t) { await goc[0].mo(t); await t.evaluate(function () { document.querySelector('[data-sddthe]').click(); });
  await t.waitForSelector('#ddeTien'); await t.waitForTimeout(400); }
async function duoi(t, sel) { await t.evaluate(function (s) { document.querySelector(s).scrollIntoView({ block: 'end' }); }, sel); await t.waitForTimeout(300); }
function sai(c, x) { if (!c) throw new Error(x); }
/* Đi thật cả chuỗi: điền, thêm món, bấm lên đơn; đọc đúng dữ liệu gửi máy chủ. */
async function chuoi(t) {
  var gui = [];
  t.on('request', function (q) { if (q.url().indexOf('don_erp.luu') >= 0) gui.push(q.postData() || ''); });
  await moMoi(t);
  await t.fill('[data-sddo="ten"]', 'Khách Thử'); await t.fill('[data-sddo="sdt"]', '0900000789');
  await t.click('[data-ddech="TCV"]'); await t.fill('[data-sddo="dia_chi"]', '12 Đường Bịa, Phường Giả');
  await t.click('[data-ddeng="2027-01-03"]'); await t.click('[data-ddekg="9h - 11h"]');
  await t.click('#ddeThem'); await t.waitForSelector('[data-ddechon="1"]'); await t.click('[data-ddechon="1"]');
  await t.click('[data-ddesl="0"][data-dded="1"]'); await t.fill('[data-sddo="phi_giao"]', '30000');
  sai((await t.innerText('#ddeTien')).replace(/\s+/g, ' ').indexOf('1.810.000') >= 0, 'tổng tạm tính sai: ' + await t.innerText('#ddeTien'));
  sai(await t.inputValue('[data-sddo="ten"]') === 'Khách Thử', 'mất chữ đã gõ khi vẽ lại khối');
  await t.click('#ddeXn'); await t.waitForSelector('#ddeHuy');
  var o = gui[0]; try { o = decodeURIComponent(o.replace(/\+/g, ' ')); } catch (e) {}
  sai(gui.length === 1 && /TCV/.test(o) && /9h - 11h/.test(o) && /M3/.test(o) && /khoa_gui/.test(o), 'dữ liệu gửi sai: ' + o);
}
/* Gõ dở, tải lại cả trang thật, mở lại đơn: hỏi làm tiếp, chữ còn nguyên. */
async function nhapDo(t) {
  await moSua(t); await t.fill('[data-sddo="ghi_chu"]', 'Ghi chú đang gõ dở'); await t.waitForTimeout(900);
  await t.reload(); await t.waitForSelector('[data-sddthe]'); await t.evaluate(function () { document.querySelector('[data-sddthe]').click(); });
  await t.waitForSelector('[data-hc="tiep"]'); await t.click('[data-hc="tiep"]'); await t.waitForSelector('#ddeBo'); await t.waitForTimeout(400);
  sai(await t.inputValue('[data-sddo="ghi_chu"]') === 'Ghi chú đang gõ dở', 'mất chữ gõ dở sau khi tải lại trang');
}
module.exports = [
  { ten: 'nut-len-don', cho: '.gwrap', du_lieu: dl, mo: goc[0].mo },
  { ten: 'len-don-moi', cho: '.gwrap', du_lieu: dl, mo: moMoi },
  { ten: 'len-don-chuoi', cho: '.gwrap', du_lieu: dl, mo: chuoi },
  { ten: 'sua-tren', cho: '.gwrap', du_lieu: dlSua, mo: moSua },
  { ten: 'sua-giua', cho: '.gwrap', du_lieu: dlSua, mo: async function (t) { await moSua(t); await duoi(t, '#ddeYc'); } },
  { ten: 'sua-duoi', cho: '.gwrap', du_lieu: dlSua, mo: async function (t) { await moSua(t); await duoi(t, '#ddeHuy'); } },
  { ten: 'ghi-tra', cho: '.gwrap', du_lieu: dlSua, mo: async function (t) { await moSua(t); await t.click('#ddeTra'); await t.waitForSelector('#ddeTraOk'); await t.waitForTimeout(300); } },
  { ten: 'ghi-tra-ck', cho: '.gwrap', du_lieu: dlSua, mo: async function (t) { await moSua(t); await t.click('#ddeTra'); await t.waitForSelector('#ddeTraOk'); await t.click('[data-ddecach="chuyen_khoan"]'); await t.waitForTimeout(300); } },
  { ten: 'da-du-tien', cho: '.gwrap', du_lieu: dlDu, mo: async function (t) { await moSua(t); sai(!(await t.$('#ddeQr')), 'đủ tiền mà còn nút mã QR'); await duoi(t, '#ddeHuy'); } },
  { ten: 'da-du-tien-sua', cho: '.gwrap', du_lieu: dlDu, mo: async function (t) { await moSua(t); await t.click('#ddeTra'); await t.waitForSelector('#ddeTraOk'); await t.waitForTimeout(300); } },
  { ten: 'nhap-do', cho: '.gwrap', du_lieu: dlSua, mo: nhapDo },
  { ten: 'huy-don', cho: '.gwrap', du_lieu: dlSua, mo: async function (t) { await moSua(t); await t.click('#ddeHuy'); await t.waitForSelector('#ddeHuyOk'); await t.waitForTimeout(300); } },
  { ten: 'don-khoa', cho: '.gwrap', du_lieu: dlKhoa, mo: moSua },
  { ten: 'them-mon', cho: '.gwrap', du_lieu: dl, mo: async function (t) { await moMoi(t); await t.click('#ddeThem'); await t.waitForSelector('[data-ddechon]'); await t.waitForTimeout(300); } }
];
