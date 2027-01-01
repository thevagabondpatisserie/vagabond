/* Bảng thông báo ở phân hệ Nhân sự: bảng, hộp Ghim tin, hộp Thưởng nộp giấy. Dữ liệu giả. */
var K = require('./kich_ban_ban_dong_hanh.cjs')[0].du_lieu;
var T = function (ma, ten, k) { return Object.assign({ ma: ma, ten: ten, nhan: '', cua_toi: 0, xong: 0 }, k); };
var TUAN = [{ t: 'T2', du: 0, in: 0 }, { t: 'T3', du: 1, in: 1 }, { t: 'T4', du: 0, in: 1 }, { t: 'T5', du: null }, { t: 'T6', du: null }, { t: 'T7', du: null }];
var LAY = { ghim: 1, thuong: 1, giay: [{ bep: 'Bếp Pastry', can: 7, con: 5, tre_con: 1, chua: 0, sua: 1, cau: 'Đủ giấy 1 ngày, còn cần 4 ngày', tuan: TUAN,
  phai: [T('a', 'Bánh Cookie Mẫu, Hũ 240 gr (chưa có công thức)'), T('b', 'Vanilla Chantilly, kem tươi vani', { nhan: 'Nguyễn Văn Mẫu' }), T('c', 'Mango Compote, mứt xoài', { nhan: 'Trần Thị Mẫu', cua_toi: 1 }),
    T('d', 'Pâte à choux, bột su'), T('e', 'Lemon Curd, kem chanh'), T('f', 'Almond Sponge, cốt hạnh nhân'), T('g', 'Dark Mousse, mousse sô cô la đen', { xong: 1 }), T('i', 'Vanilla Sablé, đế bánh vani', { xong: 1 })],
  tre: [T('h', 'Raspberry Jam, mứt mâm xôi')], banh: ['Bánh Canelé', 'Bánh Mẫu Dâu, size 16cm', 'Bánh Mẫu Dâu, size 12cm', 'Biscotti Mẫu, Hũ 200 gr'],
  khong: ['Crumble Butter, vụn bơ', 'Date Confit, mứt chà là', 'Italian Meringue, meringue Ý', 'Ruby Ganache, ganache sô cô la ruby', 'Yuzu Gel, gel yuzu'] },
  { bep: 'Bếp Baker', can: 3, con: 2, chua: 0, sua: 1, cau: 'Đủ giấy 2 ngày, còn cần 3 ngày', tuan: TUAN, tre: [], banh: ['Bánh Plain Croissant', 'Shiopan Mẫu'], khong: ['Biga Starter, men Biga'],
    phai: [T('k', 'Brioche Dough, bột brioche'), T('l', 'Focaccia Dough, bột focaccia'), T('m', 'Poolish Starter, men Poolish', { xong: 1 })] }],
  to: [{ ma: 'tin:1', tin: '1', nhan: 'Thông báo', ai: 'Cả công ty', ten: 'Họp toàn công ty', phu: 'Thứ Bảy, 15:00, tầng hai', mau: 'trang', dinh: '#3E8EDE', boi: 'Nguyễn Văn Mẫu', den: '2027-01-02', go: 1 },
    { ma: 'duyet', nhan: 'Chờ bạn duyệt', ten: 'Đơn nhân sự', phu: 'Nghỉ phép 2 đơn, Sửa giờ công 1 đơn', mau: 'xanh', dinh: '#E0533D', mo: { loai: 'yeu_cau_ns', mo: 'duyet' } },
    { ma: 'hs', nhan: 'Hồ sơ của bạn', ten: 'Hồ sơ của bạn còn thiếu', phu: 'Còn thiếu ảnh căn cước · hạn 05/01/2027', mau: 'hong', dinh: '#E0533D', mo: {} },
    { ma: 'ca', nhan: 'Ca của bạn', ten: 'Hôm nay, 07:00 tới 15:00', phu: 'Còn 3 việc phải xong trong ca', mau: 'bacha', dinh: '#2E9E5B', mo: { go: 'NSCC' } },
    { ma: 'le', nhan: 'Ngày lễ', ten: 'Tết Dương lịch', phu: 'Thứ Sáu 01/01', mau: 'trang', dinh: '#F2A93B', mo: { go: 'NSLV' } }] };
var TH = { bat: 1, tu_tuan: '2027-01-04', tuan_sau: '2027-01-04', so_tuan: 2, muc: 50000, tran: 2200000, so_ngay_dat: 5, so_nguoi: 22, du_tru: 2200000, da_chi: 850000,
  tuan: [{ tuan: '2027-01-04', chot: 1, bep: [{ bep: 'Bếp Baker', so: 3, dat: 0 }, { bep: 'Bếp Pastry', so: 5, dat: 1 }], tay: 2, bo: 1, so_nguoi: 17, tien: 850000, phieu: 'MAU-1', da_chi: 850000 },
    { tuan: '2027-01-11', chot: 0, bep: [{ bep: 'Bếp Baker', so: 1, dat: 0 }, { bep: 'Bếp Pastry', so: 0, dat: 0 }], tay: 0, bo: 0, so_nguoi: 0, tien: 0, phieu: '', da_chi: 0 }] };
var DL = Object.assign({}, K, { 'vagabond.bang_tin.lay': { message: LAY }, 'vagabond.giay_nop.thuong': { message: TH },
  'vagabond.bang_tin.khung_ghim': { message: { cong_ty: 1, bo_phan: [{ ma: 'Bếp Pastry - M', ten: 'Bếp Pastry' }], nguoi: [{ ma: 'mau@example.com', ten: 'Nguyễn Văn Mẫu', bo_phan: 'Bếp Pastry' }] } } });
function mo(t) { return t.click('.gt[data-nhom="NS"]').then(function () { return t.waitForSelector('[data-btblam]', { timeout: 8000 }); }).then(function () { return t.waitForTimeout(500); }); }
function cuon(t) { return t.evaluate(function () { var e = document.querySelector('[data-btbto]'); e.scrollIntoView({ block: 'start' }); }).then(function () { return t.waitForTimeout(300); }); }
function hop(nut, cho) { return function (t) { return mo(t).then(function () { return t.click(nut); }).then(function () { return t.waitForSelector(cho); }).then(function () { return t.waitForTimeout(400); }); }; }
module.exports = [{ ten: 'bang', cho: '.gwrap', mo: mo, du_lieu: DL }, { ten: 'bang-xem-them', cho: '.gwrap', mo: function (t) { return mo(t).then(function () { return t.click('[data-btbhet="p|Bếp Pastry"]'); }).then(function () { return t.click('[data-btbhet="k|Bếp Pastry"]'); }).then(function () { return t.waitForTimeout(300); }); }, du_lieu: DL }, { ten: 'bang-duoi', cho: '.gwrap', mo: function (t) { return mo(t).then(function () { return cuon(t); }); }, du_lieu: DL },
  { ten: 'ghim', cho: '.gwrap', mo: hop('[data-btbghim]', '[data-gok]'), du_lieu: DL }, { ten: 'thuong', cho: '.gwrap', mo: hop('[data-btbthuong]', '[data-tsua]'), du_lieu: DL },
  { ten: 'thuong-sua', cho: '.gwrap', mo: function (t) { return hop('[data-btbthuong]', '[data-tsua]')(t).then(function () { return t.click('[data-tsua]'); }).then(function () { return t.waitForTimeout(400); }); }, du_lieu: DL }];
