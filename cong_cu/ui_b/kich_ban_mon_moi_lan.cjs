/* Món mới tự lan: thẻ món trên Bảng thông báo, việc mở bán từng bộ phận, ba câu hỏi nhanh. Dữ liệu giả. */
var B = require('./kich_ban_1262_bang_tin.cjs'), DL = JSON.parse(JSON.stringify(B[0].du_lieu)), LAY = DL['vagabond.bang_tin.lay'].message;
var THE = { ma: 'tin:9', tin: '9', mon: 1, anh: '/files/mon-mau.jpg', nhan: 'Món mới', ai: 'Cả công ty', ten: 'Món mới: Bánh Tháp Su Mẫu', phu: '', html: '', viec: 'Đọc thẻ món rồi trả lời ba câu hỏi', han: '2026-11-27', mau: 'bacha', dinh: '#3E8EDE', boi: 'Nguyễn Văn Mẫu', den: '2026-12-11', go: 1, cua_minh: 0, lac: 1, chip: 'Hạn 27/11', chip_mau: 'vang', xem: 0, xong: 0, hoi: '', dap: '' };
LAY.to = [THE].concat(LAY.to.slice(1, 4)); LAY.giay = LAY.giay.slice(0, 1);
var V = function (ma, ten, bp, chip, mau, ai, k) { return Object.assign({ ma: ma, ten: ten, bo_phan: bp, cach: '', may: 0, chip: chip, chip_mau: mau, xong: 0, bo: '', ai: ai, cua_toi: 0, lam: 0, nhan: 0, giao: 0 }, k); };
DL['vagabond.bang_tin.xem'] = { message: { xem: 1 } };
DL['vagabond.mon_moi.the'] = { message: { ngay_ban: '2026-11-27', xong: 2, sai_nay: 0, doi_ngay: 1, mon: { ten: 'Bánh Tháp Su Mẫu', nhom: 'Bánh ổ', anh: '/files/mon-mau.jpg', thanh_phan: 'Vỏ su nướng; Kem vani; Caramel; Hoa ăn được', sizes: [{ k: 'cm:16', ngan: 'Size 16cm', ma: 'BAMA00001', gia: 850000 }, { k: 'cm:20', ngan: 'Size 20cm', ma: 'BAMA00002', gia: 1250000 }] },
  viec: [V('1', 'Nhập công thức cho đủ các mã', 'Bếp', 'Đã xong', 'xanh', 'Hệ thống tự kiểm', { xong: 1, may: 1 }), V('2', 'Chụp ảnh món', 'Marketing', 'Đã xong', 'xanh', 'Hệ thống tự kiểm', { xong: 1, may: 1 }),
    V('3', 'Chuẩn bị đủ hộp, đế và tem', 'Thu mua', 'Trễ 1 ngày', 'do', 'Trần Thị Mẫu'), V('4', 'Viết mô tả và bật bánh trên web', 'Marketing', 'Hạn ngày mai', 'do', 'Lê Văn Mẫu'), V('5', 'Lên bài đăng giới thiệu món', 'Marketing', 'Hạn 26/11', 'vang', 'Lê Văn Mẫu'),
    V('6', 'Nếm thử và tập giới thiệu món', 'Sales', 'Hạn 26/11', 'vang', 'Phạm Thị Mẫu', { cua_toi: 1, lam: 1, nhan: 1, giao: 1, cach: 'Cả ca đã nếm, nói được vị và thành phần thì bấm Đã xong.' }), V('7', 'Mở bán trên GrabFood và ShopeeFood', 'Sales', 'Hạn 27/11', 'vang', 'Chưa ai nhận', { lam: 1, nhan: 1, cach: 'Khách đã thấy món trên hai app thì bấm Đã xong.' })] } };
var C = function (ma, phu) { return { ma: ma, ten: ma, phu: phu || '' }; };
DL['vagabond.mon_moi.hoi'] = { message: { cau: [{ cau: 'ten', hoi: 'Bánh trong hình là món nào, mã nào?', anh: '/files/mon-mau.jpg', nhieu: 1, chon: [C('Bánh Dâu Mẫu', 'BAMA00011'), C('Bánh Tháp Su Mẫu', 'BAMA00001, BAMA00002'), C('Bánh Xoài Mẫu', 'BAMA00012'), C('Bánh Phô Mai Mẫu', 'BAMA00013')] },
  { cau: 'tp', hoi: 'Chọn 3 thành phần có trong món này', anh: '', nhieu: 3, chon: ['Caramel', 'Chanh dây', 'Vỏ su nướng', 'Matcha', 'Kem vani', 'Hạt dẻ cười'].map(function (x) { return C(x); }) },
  { cau: 'gia', k: 'cm:16', hoi: 'Giá bán size 16cm là bao nhiêu?', anh: '', nhieu: 1, chon: [{ ma: '765000', ten: '765.000 đ', phu: '' }, { ma: '850000', ten: '850.000 đ', phu: '' }, { ma: '935000', ten: '935.000 đ', phu: '' }, { ma: '1250000', ten: '1.250.000 đ', phu: '' }] }] } };
DL['vagabond.mon_moi.tra_loi'] = { message: { dung: 0, cau: { ten: { dung: 1, dap: 'Bánh Tháp Su Mẫu' }, tp: { dung: 1, dap: 'Vỏ su nướng, Kem vani, Caramel, Hoa ăn được' }, gia: { dung: 0, dap: 'Size 16cm: 850.000 đ; Size 20cm: 1.250.000 đ' } }, bang: LAY } };
function cho(t, ms) { return t.waitForTimeout(ms || 400); }
async function mo(t) { await t.click('.gt[data-nhom="NS"]'); await t.waitForSelector('[data-btbto="tin:9"]', { timeout: 8000 }); await cho(t, 500); }
async function the(t) { await mo(t); await t.click('[data-btbto="tin:9"]'); await t.waitForSelector('[data-ba]'); await cho(t); }
/* Từng bước của việc Thu mua và Marketing, người xem là người phải làm. */
var BU = function (chu, phu, tt, nut, mo) { return { chu: chu, phu: phu || '', tt: tt || 'xem', nut: nut || '', mo: mo || null }; };
var MUA = [BU('Lập một yêu cầu mua cho cả 2 thứ đang thiếu', 'Số lượng và ngày cần điền sẵn theo từng dòng dưới đây. Soát lại rồi gửi.', 'thieu', 'Lập yêu cầu mua', { k: 'mua', mon: [{ ma: 'BB-MAU-1', sl: 200, dvt: 'Cái' }, { ma: 'BB-MAU-2', sl: 100, dvt: 'Cái' }], ngay: '2026-11-25' }),
  BU('Hộp bánh 16x16x12', 'Nên đặt thêm 200 Cái. Đặt trễ nhất ngày 20/11 (giao mất 5 ngày).\nMón cùng nhóm, cùng size đang dùng: size 16cm. Còn 12 Cái, đang về 100 Cái (hẹn 23/11). Lần trước mua của Bao Bì Mẫu.', 'thieu', 'Yêu cầu mua', { k: 'mua', mon: [{ ma: 'BB-MAU-1', sl: 200, dvt: 'Cái' }], ngay: '2026-11-25' }),
  BU('Đế bánh 20cm', 'Hết hàng, cần đặt ít nhất 100 Cái. Đặt ngay hôm nay: giao mất 7 ngày, về khoảng 27/11, trễ hạn 24/11.\nTên ghi cùng số đo, mở hàng xem có vừa bánh không: size 20cm. Còn 0 Cái.', 'thieu', 'Yêu cầu mua', { k: 'mua', mon: [{ ma: 'BB-MAU-2', sl: 100, dvt: 'Cái' }], ngay: '2026-11-25' }),
  BU('Túi giấy lớn', '', 'xong'), BU('Tem ghi tên, thành phần của món', 'Chưa có mẫu in nào của món này. Cần tem hay hộp riêng thì gửi brief, chữ trên tem điền sẵn.', 'xem', 'Gửi brief', { k: 'brief_moi', san: { loai: 'In ấn', ten: 'Tem Bánh Tháp Su Mẫu' } }),
  BU('Lên đơn mua', '2 dòng đã xin, chưa lên đơn mua.', 'thieu', 'Gom yêu cầu mua', { k: 'man', man: 'GOMMUA' })];
var WEB = [BU('Bánh đã có trong trình biên tập web', '', 'xong'), BU('Ảnh bìa', '', 'xong'), BU('Mô tả cho khách đọc', 'Hai ba câu: vị chính, lớp bánh, dùng lúc nào. Thành phần: Vỏ su nướng, Kem vani, Caramel, Hoa ăn được.', 'thieu', 'Mở bánh này', { k: 'web', khoa: 'banh-mau' }), BU('Bật Hiện trên web rồi Lưu bánh', 'Nên bật đúng ngày mở bán.', 'thieu', 'Mở bánh này', { k: 'web', khoa: 'banh-mau' })];
function cua(sua) { var d = JSON.parse(JSON.stringify(DL)), v = d['vagabond.mon_moi.the'].message.viec; v[5].cua_toi = v[5].lam = v[5].nhan = v[5].giao = v[6].lam = v[6].nhan = 0; Object.keys(sua).forEach(function (i) { Object.assign(v[i], { lam: 1, cua_toi: 1 }, sua[i]); }); return d; }
var DL_MUA = cua({ 2: { buoc: MUA, cach: 'Đủ hộp, đế, túi, tem cho mọi size thì bấm Đã xong.' } }), DL_MKT = cua({ 3: { buoc: WEB, may: 1, cach: 'Có ảnh, có mô tả và đang hiện trên web thì hệ thống tự đánh dấu.' }, 4: { cua_toi: 0, may: 1, buoc: [BU('Viết bài giới thiệu', 'Hệ thống soạn sẵn nháp.', 'thieu', 'Soạn bài', { k: 'bai_moi', ma: '5' })], cach: 'Bài được duyệt thì hệ thống tự đánh dấu.' } });
DL['vagabond.dao_tao.tong_quan'] = { message: { co_cau_hoi: 1, chuoi: 4, bo_hien_tai: 'de', bo: { de: { tong: 40, dung: 12 } }, hom_nay: { da: 0, tong: 3 } } };
DL['vagabond.mon_moi.can_hoc'] = { message: { mon: [{ tin: '9', ten: 'Món mới: Bánh Tháp Su Mẫu', anh: '/files/mon-mau.jpg', han: '2026-11-27', xong: 0, chip: 'Hạn 27/11', chip_mau: 'vang' }, { tin: '8', ten: 'Món mới: Bánh Xoài Mẫu', anh: '', han: '2026-11-20', xong: 1, chip: 'Đã thuộc món', chip_mau: 'xanh' }] } };
DL['vagabond.mon_moi.hoi'].message.ten = 'Bánh Tháp Su Mẫu';
async function viec(t) { await the(t); await t.evaluate(function () { document.querySelector('[data-mb]').closest('[style*="FFF3BF"],[style*="255, 243, 191"]').scrollIntoView({ block: 'start' }); }); await cho(t); }
async function hoi(t, den) {
  await the(t); await t.click('[data-ba]'); await t.waitForSelector('[data-pumchon]'); await t.click('[data-pumchon="1"]');
  if (den > 1) { await t.click('[data-pumtoi]'); for (var i of [0, 2, 4]) await t.click('[data-pumchon="' + i + '"]'); }
  if (den > 2) { await t.click('[data-pumtoi]'); await t.click('[data-pumchon="0"]'); }
  if (den > 3) await t.click('[data-pumtoi]');
  await cho(t, 700);
}
module.exports = [
  { ten: 'mm-bang', mo: async function (t) { await mo(t); await t.evaluate(function () { document.querySelector('[data-btbto]').scrollIntoView({ block: 'center' }); }); await cho(t); } },
  { ten: 'mm-the', mo: the }, { ten: 'mm-mua', mo: viec, du_lieu: DL_MUA }, { ten: 'mm-mkt', mo: viec, du_lieu: DL_MKT },
  { ten: 'mm-phieu', du_lieu: DL_MUA, mo: async function (t) { await viec(t); await t.click('[data-mb="0"]'); await cho(t, 1200); } },
  { ten: 'mm-pu', mo: async function (t) { await hoi(t, 4); await t.click('[data-pumve]'); await cho(t, 1200); } },
  { ten: 'mm-cau1', mo: function (t) { return hoi(t, 1); } }, { ten: 'mm-cau2', mo: function (t) { return hoi(t, 2); } }, { ten: 'mm-dap', mo: function (t) { return hoi(t, 4); } }
].map(function (x) { return Object.assign({ cho: '.gwrap', du_lieu: DL }, x); });
