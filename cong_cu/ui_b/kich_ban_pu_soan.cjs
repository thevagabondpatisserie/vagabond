/* Bản vẽ xin duyệt 18/12/2026: soạn câu hỏi Pâtisserie University ngay trong Cài đặt nhân sự. Máy chủ giả, câu hỏi và tên là dữ liệu bịa. */
'use strict';
var VAI = ['System Manager', 'Giám đốc', 'Quản lý cửa hàng', 'Accounts Manager'];
function khoiDong() { return { message: { kho: ['Kho Tổng - TV'], nhom: [], vai: VAI, toi: { full_name: 'Nguyễn Thử Nghiệm', bo_phan: 'Quản lý' }, quyen_nen: null, ho_so_nv: null, cham_cong: { nv: 1, ql: 1, cho_duyet: 0 } } }; }
var TINH = { message: { tinh: { chung: ['Đã khai', 'g'], ho_so: ['Đã khai', 'g'], thu_viec: ['Đã khai', 'g'], diem: ['Đã khai', 'g'], ca: ['Đã khai', 'g'], cham: ['Đã khai', 'g'], yc: ['Đã khai', 'g'], bp: ['Đã khai', 'g'], quyen: ['Đã khai', 'g'], dao_tao: ['Còn thiếu', 'y'] } } };
function c(ma, cd, bo, tt, cau, lc, da, gt, them) { return Object.assign({ ma: ma, chu_de: cd, do_kho: bo, tt: tt, cau_hoi: cau, lua_chon: lc, dap_an: da, giai_thich: gt, nguoi: 'Trần Mẫu Ngọc, 17/12' }, them || {}); }
var DS = [
  c('Q1', 'bao_quan', 'de', 'cho', 'Bánh kem lạnh đã bày ở quầy đủ 4 giờ, cất ở đâu?', ['Tủ mát sau, 2 đến 6 độ', 'Tủ trưng bày', 'Kệ thường'], 0, 'Quá 4 giờ thì chuyển bánh về tủ mát sau, ghi lên sổ Kiểm bánh.'),
  c('Q2', 'chao_khach', 'de', 'cho', 'Khách hỏi bánh có hạt không mà em chưa chắc, em làm gì?', ['Nói chắc là không có', 'Mời khách chờ, kiểm thẻ thành phần rồi báo lại', 'Gợi ý món khác'], 1, 'Không đoán về dị ứng. Kiểm thẻ thành phần hoặc hỏi bếp.'),
  c('Q3', 'tieng_anh', 'vua', 'dung', 'A guest asks: "Is this cake nut-free?" It has almond flour. You say:', ['Yes, it is nut-free.', 'Sorry, it contains almonds.'], 1, 'Almond flour là bột hạnh nhân.', { ti_le: 82 }),
  c('Q4', 'cong_thuc', 'vua', 'dung', 'Kem bơ bị tách nước khi đánh, nguyên nhân hay gặp nhất là gì?', ['Bơ quá lạnh', 'Đánh quá lâu', 'Thiếu đường'], 0, 'Để bơ về khoảng 18 độ rồi đánh tiếp.', { ti_le: 64 }),
  c('Q5', 'thuong_hieu', 'de', 'dung', 'Màu chủ đạo của tiệm là màu gì?', ['Xanh trứng sáo', 'Đỏ đô', 'Vàng nghệ'], 0, '', { ti_le: 95 }),
  c('Q6', 'nghi_le', 'kho', 'tra', 'Khách đặt bánh sinh nhật nhưng tới trễ 40 phút, bánh đã để ngoài, em xử lý thế nào?', ['Đưa bánh luôn', 'Đổi bánh mới', 'Hỏi quản lý'], 2, '', { ly_do: 'Hai lựa chọn cùng đúng' }),
  c('Q7', 'chung', 'de', 'bo', 'Giờ mở cửa ngày thường là mấy giờ?', ['7 giờ', '8 giờ'], 0, '')
];
for (var i = 8; i <= 40; i++) DS.push(c('Q' + i, ['bao_quan', 'chao_khach', 'thuong_hieu'][i % 3], i % 2 ? 'de' : 'vua', 'dung', 'Câu mẫu số ' + i, ['Lựa chọn một', 'Lựa chọn hai'], 0, '', { ti_le: 70 }));
var DL = { 'vagabond.nhan_su.khoi_dong': khoiDong(), 'vagabond.bao_cao_ns.cai_dat_tong_quan': TINH, 'vagabond.dao_tao.cau_ds': { message: { ds: DS } } };
function moCd(t) { return t.click('.gt[data-nhom="NS"]').then(function () { return t.waitForSelector('[data-go="NSCD"]'); }).then(function () { return t.click('[data-go="NSCD"]'); }).then(function () { return t.waitForTimeout(700); }); }
function moDs(t) { return moCd(t).then(function () { return t.click('[data-nsgmo^="dao_tao:"]'); }).then(function () { return t.waitForTimeout(700); }); }
var DAN = 'Bánh kem lạnh đã bày ở quầy đủ 4 giờ, cất ở đâu?\n* Tủ mát sau, 2 đến 6 độ\nTủ trưng bày\nKệ thường\nGiải thích: Quá 4 giờ thì chuyển về tủ mát sau.\n\nKhách hỏi bánh có hạt không mà em chưa chắc, em làm gì?\nNói chắc là không có\n* Mời khách chờ, kiểm thẻ thành phần rồi báo lại\n\nCroissant ngon nhất trong bao lâu sau khi nướng?\nTrong ngày\nBa ngày';
module.exports = [
  { ten: '1-cai-dat-nhom-dao-tao', cho: '.gwrap', du_lieu: DL, mo: function (t) { return moCd(t).then(function () { return t.click('[data-nsgtoi="dao_tao"]'); }).then(function () { return t.waitForTimeout(900); }); } },
  { ten: '2-kho-cau-cho-duyet', cho: '.gwrap', du_lieu: DL, mo: moDs },
  { ten: '3-kho-cau-tat-ca', cho: '.gwrap', du_lieu: DL, mo: function (t) { return moDs(t).then(function () { return t.click('[data-pqloc=""]'); }).then(function () { return t.waitForTimeout(400); }); } },
  { ten: '4-duyet-cau', cho: '.gwrap', du_lieu: DL, mo: function (t) { return moDs(t).then(function () { return t.click('[data-pqmo="Q1"]'); }).then(function () { return t.waitForTimeout(500); }); } },
  { ten: '5-them-cau', cho: '.gwrap', du_lieu: DL, mo: function (t) { return moDs(t).then(function () { return t.click('.vf [data-pqthem]'); }).then(function () { return t.waitForTimeout(400); }).then(function () { return t.click('[data-pqscd="bao_quan"]'); }).then(function () { return t.fill('[data-pqcau]', 'Croissant ngon nhất trong bao lâu sau khi nướng?'); }).then(function () { return t.fill('[data-pqlc="0"]', 'Trong ngày'); }).then(function () { return t.fill('[data-pqlc="1"]', 'Ba ngày'); }).then(function () { return t.waitForTimeout(300); }); } },
  { ten: '6-sua-cau-dang-dung', cho: '.gwrap', du_lieu: DL, mo: function (t) { return moDs(t).then(function () { return t.click('[data-pqloc="dung"]'); }).then(function () { return t.waitForTimeout(300); }).then(function () { return t.click('[data-pqmo="Q3"]'); }).then(function () { return t.waitForTimeout(500); }); } },
  { ten: '7-xem-thu', cho: '.gwrap', du_lieu: DL, mo: function (t) { return moDs(t).then(function () { return t.click('[data-pqloc="dung"]'); }).then(function () { return t.click('[data-pqmo="Q3"]'); }).then(function () { return t.waitForTimeout(400); }).then(function () { return t.click('.vf [data-pqxem]'); }).then(function () { return t.waitForTimeout(900); }); } },
  { ten: '8-dan-nhieu-cau', cho: '.gwrap', du_lieu: DL, mo: function (t) { return moDs(t).then(function () { return t.click('.vf [data-pqdan]'); }).then(function () { return t.waitForTimeout(400); }).then(function () { return t.click('[data-pqdcd="bao_quan"]'); }).then(function () { return t.fill('[data-pqdan]', DAN); }).then(function () { return t.dispatchEvent('[data-pqdan]', 'change'); }).then(function () { return t.waitForTimeout(500); }); } }
];
