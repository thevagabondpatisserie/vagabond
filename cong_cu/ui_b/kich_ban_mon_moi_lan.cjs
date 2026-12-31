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
async function hoi(t, den) {
  await the(t); await t.click('[data-ba]'); await t.waitForSelector('[data-ch]'); await t.click('[data-ch="1"]');
  if (den > 1) { await t.click('[data-toi]'); for (var i of [0, 2, 4]) await t.click('[data-ch="' + i + '"]'); }
  if (den > 2) { await t.click('[data-toi]'); await t.click('[data-ch="0"]'); }
  if (den > 3) await t.click('[data-toi]');
  await cho(t);
}
module.exports = [
  { ten: 'mm-bang', mo: async function (t) { await mo(t); await t.evaluate(function () { document.querySelector('[data-btbto]').scrollIntoView({ block: 'center' }); }); await cho(t); } },
  { ten: 'mm-the', mo: the },
  { ten: 'mm-viec', mo: async function (t) { await the(t); await t.evaluate(function () { document.querySelector('[data-mngay]').parentNode.parentNode.parentNode.scrollTop = 1e5; }); await cho(t); } },
  { ten: 'mm-cau1', mo: function (t) { return hoi(t, 1); } }, { ten: 'mm-cau2', mo: function (t) { return hoi(t, 2); } }, { ten: 'mm-dap', mo: function (t) { return hoi(t, 4); } }
].map(function (x) { return Object.assign(x, { cho: '.gwrap', du_lieu: DL }); });
