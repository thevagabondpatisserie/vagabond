/* v898 Pâtisserie University: quản lý nhập câu hỏi trên app. Chụp ĐÚNG app_bep.js, máy chủ giả, dữ liệu bịa.
 *   node cong_cu/ui_b/chup.cjs --kich-ban cong_cu/ui_b/kich_ban_898_soan_cau.cjs --che-do bat --khung 390x844 --ra /tmp/ps898
 */
'use strict';
var VAI = ['System Manager', 'Giám đốc', 'Accounts Manager', 'Quản lý cửa hàng'];
function kd() { return { message: { kho: ['Kho Tổng - TV'], nhom: [], vai: VAI, toi: { full_name: 'Nguyễn Thử Nghiệm', bo_phan: 'Quản lý' }, quyen_nen: null, ho_so_nv: null, cham_cong: { nv: 1, ql: 1, cho_duyet: 0 } } }; }
var TINH = { message: { tinh: { chung: ['Đã khai', 'g'], ho_so: ['Đã khai', 'g'], thu_viec: ['Đã khai', 'g'], diem: ['Đã khai', 'g'], ca: ['Đã khai', 'g'], cham: ['Đã khai', 'g'], yc: ['Đã khai', 'g'], bp: ['Đã khai', 'g'], quyen: ['Đã khai', 'g'], hh: ['Chưa khai', 'x'] } } };
function C(ma, q, de, kho, tt) { return { ma: ma, cau_hoi: q, chu_de: de, do_kho: kho, trang_thai: tt, lua_chon_a: 'Tủ mát sau, 2 đến 6 độ', lua_chon_b: 'Tủ trưng bày', lua_chon_c: 'Kệ thường', lua_chon_d: '', dap_an: 'a', giai_thich: 'Quá 4 giờ thì chuyển bánh về tủ mát sau, ghi lên sổ Kiểm bánh.' }; }
var DS = { message: { dem: { cho_duyet: 3, dung: 12, bo: 1 }, cau: [
  C('C1', 'Bánh kem lạnh đã bày ở quầy đủ 4 giờ, cất ở đâu?', 'bao_quan', 'de', 'cho_duyet'),
  C('C2', 'Khách hỏi bánh có hạt không, em trả lời thế nào?', 'chao_khach', 'de', 'cho_duyet'),
  C('C3', 'Is this cake nut-free?', 'tieng_anh', 'de', 'dung'),
  C('C4', 'Tên gọi của lớp bánh mỏng nằm dưới cùng của bánh entremet?', 'cong_thuc', 'vua', 'dung'),
  C('C5', 'Câu chuyện đằng sau cái tên The Vagabond là gì?', 'thuong_hieu', 'de', 'dung'),
  C('C6', 'Khách nhận bánh lúc 10 giờ nói để trong xe tới 3 giờ chiều, bạn dặn gì trước khi giao bánh?', 'bao_quan', 'kho', 'cho_duyet'),
  C('C7', 'Vì sao đầu ca cả nhóm đứng chào nhau trước khi mở cửa?', 'nghi_le', 'de', 'bo')] } };
function dl() { return { 'vagabond.nhan_su.khoi_dong': kd(), 'vagabond.bao_cao_ns.cai_dat_tong_quan': TINH, 'vagabond.dao_tao_soan.danh_sach': DS }; }
async function moGom(t) { await t.click('.gt[data-nhom="NS"]'); await t.waitForSelector('[data-go="NSCD"]'); await t.click('[data-go="NSCD"]'); await t.waitForTimeout(500); }
async function moDs(t) { await moGom(t); await t.evaluate(function () { var d = document.getElementById('nsgN_dt'); if (d) d.scrollIntoView({ block: 'center' }); }); await t.waitForTimeout(300); }
async function vaoDs(t) { await moGom(t); await t.click('[data-nsgmo^="dt:"]'); await t.waitForSelector('[data-psmo]'); await t.waitForTimeout(400); }
module.exports = [
  { ten: 'ps-cai-dat', cho: '.gwrap', mo: moDs, du_lieu: dl() },
  { ten: 'ps-danh-sach', cho: '.gwrap', mo: vaoDs, du_lieu: dl() },
  { ten: 'ps-loc-cho-duyet', cho: '.gwrap', mo: async function (t) { await vaoDs(t); await t.click('[data-pstt="cho_duyet"]'); await t.waitForTimeout(300); }, du_lieu: dl() },
  { ten: 'ps-them-cau', cho: '.gwrap', mo: async function (t) { await vaoDs(t); await t.click('[data-psmoi]'); await t.waitForTimeout(400); }, du_lieu: dl() },
  { ten: 'ps-sua-cau', cho: '.gwrap', mo: async function (t) { await vaoDs(t); await t.click('[data-psmo="C1"]'); await t.waitForTimeout(400); }, du_lieu: dl() },
  { ten: 'ps-dan-nhieu', cho: '.gwrap', mo: async function (t) { await vaoDs(t); await t.click('[data-psdan]'); await t.waitForSelector('#psDanO');
    await t.fill('#psDanO', 'Bánh kem lạnh bày quầy đủ 4 giờ thì cất ở đâu?\nA. Tủ mát sau, 2 đến 6 độ\n*B. Tủ trưng bày\nC. Kệ thường\nGiải thích: Quá 4 giờ phải về tủ mát sau.\nChủ đề: Bảo quản\nĐộ khó: Dễ\n\nLớp bánh mỏng dưới cùng entremet gọi là gì?\nA. Dacquoise\n*B. Biscuit\nChủ đề: Công thức\nĐộ khó: Vừa\n\nCâu này thiếu đáp án\nA. Có\nB. Không'); await t.waitForTimeout(400); }, du_lieu: dl() }
];
