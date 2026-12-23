/* v951: khung trợ lý (câu theo sổ tay, câu AI gợi ý) và màn Câu sổ tay còn thiếu. Dữ liệu bịa.
 *
 *   node cong_cu/ui_b/chup.cjs --ra /tmp/anh951 --khung 390x844 --kich-ban cong_cu/ui_b/kich_ban_951_tro_ly.cjs --che-do bat
 */
'use strict';
var VAI = ['System Manager', 'Giám đốc'];
var KD = { message: { kho: ['Kho Tổng - TV'], nhom: [], vai: VAI, toi: { full_name: 'Nguyễn Thử Nghiệm', bo_phan: 'Quản lý' }, quyen_nen: null, ho_so_nv: null, cham_cong: {} } };
var CD = { message: { bat: 1, co_khoa: 1, mo_hinh: '', mo_hinh_mac_dinh: 'claude-sonnet-5-5', mo_hinh_ten: '', mo_hinh_mac_dinh_ten: 'Claude Sonnet 5.5', mo_hinh_canh_bao: null,
  luot_ngay: 30, luot_thang: 1500, da_hoi_hom_nay: 4, da_hoi_thang_nay: 62, bao_loi_thang_nay: 3, vai_duoc_hoi: ['Giám đốc'] } };
var DS = { message: { so_ngay: 30, ds: [
  { cau: 'Khách muốn gộp hai bàn lại thì bấm ở đâu?', tra_loi: 'Sổ tay chưa có mục này. Hỏi quản lý bộ phận, hoặc mở Sổ tay tìm bằng từ khác.', luc: '2026-12-22 14:05', loai: 'Sổ tay thiếu', ten: ['N1', 'N2', 'N3'], lan: 3, da: 0 },
  { cau: 'Xem ca làm tuần sau của cả nhóm', tra_loi: 'Mở màn Lịch làm việc (/lich-lam-viec).', luc: '2026-12-22 09:12', loai: 'AI gợi ý', ten: ['N4'], lan: 1, da: 0 },
  { cau: 'Đổi khổ giấy máy in tem', tra_loi: 'Mở Cài đặt, bấm [[Máy in]].', luc: '2026-12-20 16:40', loai: 'Bị báo sai', ten: ['N5'], lan: 1, da: 0 },
  { cau: 'Tìm lại phiếu đã in', tra_loi: 'Sổ tay chưa có mục này.', luc: '2026-12-18 10:00', loai: 'Sổ tay thiếu', ten: ['N6'], lan: 2, da: 1 }] } };
function hoi(loai, chu) { return { message: { tra_loi: chu, nhat_ky: 'NK-1', nguon: loai === 'so_tay' ? ['Lịch làm việc và gửi yêu cầu'] : [], loai: loai } }; }
function dl(them) { return Object.assign({ 'vagabond.nhan_su.khoi_dong': KD, 'vagabond.tro_ly.cai_dat': CD, 'vagabond.tro_ly.cau_thieu': DS }, them || {}); }
async function moTl(t, cau) {
  await t.click('#vgbTl');
  await t.fill('#tlO', cau);
  await t.click('#tlGui');
  await t.waitForTimeout(600);
}
async function moCd(t) {
  await t.click('.gt[data-nhom="KHAC"]');
  await t.click('[data-go="CDTL"]');
  await t.waitForSelector('[data-tlcthieu]');
}
async function moThieu(t) { await moCd(t); await t.click('[data-tlcthieu]'); await t.waitForSelector('#tltDs'); await t.waitForTimeout(300); }
module.exports = [
  { ten: 'goi-y', cho: '.gwrap', du_lieu: dl({ 'vagabond.tro_ly.hoi': hoi('goi_y', 'Nên mở thử:\n- Lịch làm việc (/lich-lam-viec): Xem ca của tôi và của cả nhóm. Nút liên quan: [[Tuần sau]].') }),
    mo: async function (t) { await moTl(t, 'Xem ca làm tuần sau của cả nhóm ở đâu?'); } },
  { ten: 'thieu', cho: '.gwrap', du_lieu: dl({ 'vagabond.tro_ly.hoi': hoi('thieu', 'Sổ tay chưa có mục này. Việc này liên quan tiền hoặc sổ sách nên Hệ thống không gợi ý cách làm. Hỏi Kế toán trước khi làm.\nMàn có thể liên quan:\n- Sao kê (/sao-ke)\nCâu hỏi đã được ghi lại để bổ sung sổ tay.') }),
    mo: async function (t) { await moTl(t, 'Khách chuyển dư tiền thì làm sao?'); } },
  { ten: 'cai-dat', cho: '.gwrap', du_lieu: dl(), mo: moCd },
  { ten: 'cau-thieu', cho: '.gwrap', du_lieu: dl(), mo: moThieu },
  { ten: 'cau-thieu-rong', cho: '.gwrap', du_lieu: dl({ 'vagabond.tro_ly.cau_thieu': { message: { so_ngay: 30, ds: [] } } }), mo: moThieu }
];
