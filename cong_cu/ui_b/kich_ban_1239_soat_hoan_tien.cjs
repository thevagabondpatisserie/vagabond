/* v1239: kết quả soát ngay đầu phiếu hoàn tiền và trên danh sách. ĐÚNG app_bep.js, máy chủ giả, dữ liệu bịa.
 *   node cong_cu/ui_b/chup.cjs --kich-ban cong_cu/ui_b/kich_ban_1239_soat_hoan_tien.cjs --che-do bat --khung 390x844 --ra /tmp/anh1239 */
'use strict';
var KD = { message: { kho: ['Kho Tổng - TV'], nhom: [], vai: ['System Manager', 'Accounts User', 'Sales User'], toi: { full_name: 'Kế Toán Mẫu', bo_phan: 'Kế toán' }, quyen_nen: null, ho_so_nv: null, cham_cong: {} } };
function p(i, ten, tien, tt) { return { name: 'HT-MAU-00000' + i, hoa_don: 'HDB-MAU-00' + i, khach: 'KH' + i, ten_khach: ten, so_tien: tien, ly_do: 'Khac', trang_thai: tt || 'Cho chi', da_doi_soat: 0, loai_hoan: '', anh: [], noi_dung_ck: 'X' }; }
var DS = { message: { ds: [p(1, 'Khách Mẫu Một', 412000), p(2, 'Khách Mẫu Hai', 25000), p(3, 'Khách Mẫu Ba', 320000)], dem: { tat_ca: 3, 'Cho chi': 3 }, kho_huy: '', tk_chi: '' } };
DS.message.ds[1].loai_hoan = 'Tien nop thua';
var NHIEU = { message: { ds: { 'HT-MAU-000001': { muc: 'Can xem', cau: 'Cần xem: chọn nhầm nút, đây là tiền dư' }, 'HT-MAU-000002': { muc: 'Dat', cau: 'Nên chi' }, 'HT-MAU-000003': { muc: 'Can xem', cau: 'Cần xem: chưa có chat của khách, chưa đối chiếu được tài khoản' } } } };
var CT = { message: Object.assign({}, DS.message.ds[0], { ten_tk: 'KHACH MAU MOT', so_tk: '0011002200330', ngan_hang: 'Ngân hàng Mẫu', sdt: '0900000001', dien_giai: 'Đổi mẫu bánh', nguoi_duyet: 'sales@mau.thu', creation: '2026-03-06 10:00:00',
  duoc_tu_choi: 1, con_tu_choi_duoc: 1, unc: [], don: { name: 'HDB-MAU-001', ngay: '2026-03-05', tong: 738000, da_nhan_sepay: 0, da_nhan_onepay: 1150000, da_nhan_the: 0, da_nhan_tien_mat: 0, nop_thua: 412000, da_thu: 738000, ma_pancake: '100001', mon: [{ ten: 'Bánh Mẫu Khúc Cây', sl: 1, tien: 713000 }] } }) };
function dg(ma, ten, muc, cau) { return { ma: ma, ten: ten, muc: muc, cau: cau }; }
var ROW = { ma: 'HT-MAU-000001', muc: 'Can xem', nhan: 'Cần xem', dong: [dg('tien', 'Tiền khách đã trả', 'Dat', 'Khách đã trả 1.150.000 đ (OnePay).'),
  dg('loai', 'Loại phiếu', 'Can xem', 'Số xin hoàn đúng bằng tiền khách trả dư. Từ chối phiếu này, Sales lập lại bằng nút Chuyển lại tiền dư, nếu không doanh thu bị giảm sai.'),
  dg('chat', 'Khách nhắn trong chat', 'Dat', 'Khách nhắn xin đổi, huỷ, hoàn tiền hoặc phản ánh lúc 09:20 05/03.'),
  dg('tk', 'Tài khoản nhận', 'Nhac', 'Tên chủ tài khoản trùng tên khách. Khách gửi ảnh trong chat: so số tài khoản với ảnh.'),
  dg('trung', 'Hoàn trùng', 'Dat', 'Không có phiếu hoàn khác trùng đơn, trùng tài khoản và số tiền.')],
  doan: [{ khach: 0, loai: 'Chữ', chu: 'Dạ bên em chuyển lại 412.000 trong tuần này ạ', luc: '09:15 05/03', dam: 1, tep: '' },
    { khach: 1, loai: 'Ảnh', chu: '[Ảnh]', luc: '09:20 05/03', dam: 0, tep: 'https://mau.thu/qr.jpg' },
    { khach: 1, loai: 'Chữ', chu: 'shop đổi bánh khác rồi hoàn tiền thừa cho mình nha', luc: '09:20 05/03', dam: 1, tep: '' }, { khach: 0, loai: 'Chữ', chu: 'Dạ ạ', luc: '09:21 05/03', dam: 0, tep: '' }] };
var XONG = { ma: 'HT-MAU-000001', muc: 'Dat', nhan: 'Nên chi', doan: ROW.doan, dong: [dg('tien', 'Tiền khách đã trả', 'Dat', 'Khách đã trả 665.000 đ (quẹt thẻ), đơn 640.000 đ, dư 25.000 đ.'), dg('loai', 'Loại phiếu', 'Dat', 'Tiền nộp thừa, doanh thu giữ nguyên.'), ROW.dong[2],
  dg('tk', 'Tài khoản nhận', 'Dat', 'Đúng số khách nhắn trong chat (…0330).'), ROW.dong[4]] };
function du(row) { var ct = JSON.parse(JSON.stringify(CT)); if (row === XONG) Object.assign(ct.message, { so_tien: 25000, loai_hoan: 'Tien nop thua' }); return { 'vagabond.nhan_su.khoi_dong': KD, 'vagabond.hoan_tien.ds': DS, 'vagabond.soat_hoan_tien.nhieu': NHIEU, 'vagabond.hoan_tien.chi_tiet_ht': ct, 'vagabond.soat_hoan_tien.mot': { message: { row: row } } }; }
function man(ten, row, them) { return { ten: ten, du_lieu: du(row), mo: async function (t) { await t.goto('http://vgb.thu/hoan-tien'); await t.waitForSelector('.htmo', { timeout: 6000 }); await t.waitForTimeout(700); if (them) await them(t); } }; }
async function mo(t) { await t.click('.htmo[data-ht="HT-MAU-000001"] b'); await t.waitForSelector('#htSoat [data-htsd]', { timeout: 6000 }); await t.waitForTimeout(500); }
module.exports = [man('v1239-danh-sach', ROW), man('v1239-nham-nut', ROW, mo), man('v1239-nen-chi', XONG, mo),
  man('v1239-doan-chat', ROW, async function (t) { await mo(t); await t.click('[data-htsmo]'); await t.evaluate(function () { document.querySelector('[data-htsmo]').scrollIntoView({ block: 'start' }); }); await t.waitForTimeout(400); })];
