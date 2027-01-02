'use strict';
/* v1163: việc trên hệ thống trong thẻ Việc của ca, công tắc từng việc, Còn sót ở Chi tiết việc. ĐÚNG app_bep.js, máy chủ giả, tên và mã bịa.
 *   node cong_cu/ui_b/chup.cjs --kich-ban cong_cu/ui_b/kich_ban_1163_viec_he_thong.cjs --che-do bat --khung 390x844 --ra <thư mục> */
var GOC = require('./kich_ban_1022_cham_hoi.cjs').filter(function (m) { return m.ten === '1-dang-lam-them'; })[0];
var XONG = require('./kich_ban_806_viec_da_xong.cjs')[3], CUA_TOI = 'vagabond.cham_cong.cua_toi';
/* Chép từ viec_he_thong.danh_muc(). */
var DM = [
  { ma: 'chot_ket', ten: 'Chốt két', khoa_duoc: 1, dv: 'ca', phu: 'Người về sau cùng ở quầy chốt ca, đếm tiền trong két.' },
  { ma: 'nhan_hang', ten: 'Nhận hàng chuyển tới', khoa_duoc: 1, dv: 'phiếu', phu: 'Kho D1, Kho NVHTN: mở phiếu, đếm hàng, bấm Đã nhận.' },
  { ma: 'giao_hang', ten: 'Kết thúc đơn đang giao', khoa_duoc: 1, dv: 'đơn', phu: 'Đơn mình đang giao phải bấm Đã giao hoặc Không giao được.' },
  { ma: 'dem_nhap', ten: 'Đếm phiếu nhập kho', khoa_duoc: 0, dv: 'phiếu', phu: 'Hàng nhà cung cấp về kho mình giữ: đếm rồi ghi phiếu nhập.' },
  { ma: 'soan_hang', ten: 'Soạn hàng các nơi yêu cầu', khoa_duoc: 0, dv: 'yêu cầu', phu: 'Yêu cầu chuyển hàng tới hẹn, lấy từ kho mình giữ.' },
  { ma: 'xuat_nhap', ten: 'Xử lý phiếu xuất còn nháp', khoa_duoc: 0, dv: 'phiếu', phu: 'Phiếu xuất ở kho mình giữ còn nháp: người có quyền thì ghi sổ hoặc bỏ phiếu.' },
  { ma: 'khach_cho', ten: 'Trả lời khách đang chờ', khoa_duoc: 0, dv: 'khách', phu: 'Khách nhắn quá 2 giờ mà tin chưa ai đọc. Khách chưa ai nhận là của Sales về sau cùng.' },
  { ma: 'thu_mua', ten: 'Đặt mua và theo đơn mua quá hẹn', khoa_duoc: 0, dv: 'phiếu', phu: 'Yêu cầu mua quá ngày cần chưa đặt đủ, đơn mua quá hẹn chưa nhập đủ.' }
];
function dong(ma, con, khoa, khong) {
  var v = DM.filter(function (x) { return x.ma === ma; })[0];
  return { ma: 'ht:' + ma, ht: 1, ten: v.ten, han: '', bang_chung: '', ai_xong: '', ly_do: khong || '', chan_ra: khoa, duoc_xong: 0, chung: 0, con: con, mo: { loai: ma, ma: '' },
    phu: !con ? 'Máy đã kiểm, không còn ' + v.dv + ' nào' : 'Còn ' + con + ' ' + v.dv + ' · ' + (khong ? 'Lý do: ' + khong : v.phu),
    tt: !con ? 'Xong' : (khong ? 'Không làm được' : 'Chưa làm'), k: !con ? 'xong' : (khong ? 'khong' : 'chua'), chu: !con ? 'Đã xong' : (khong ? 'Không làm được' : 'Còn ' + con),
    mau: !con ? 'g' : (khong || khoa ? 'r' : 'y') };
}
function the(ds) {
  var x = JSON.parse(JSON.stringify(GOC.du_lieu)), m = x[CUA_TOI].message, giu = ds.filter(function (v) { return v.chan_ra && v.k === 'chua'; });
  m.hoi = null; m.bay_gio = '2026-12-01 16:55';
  m.viec = { ds: ds, xong: ds.filter(function (v) { return v.k === 'xong'; }).length, tong: ds.length, con_chan: giu.length, chan_bat: giu.length ? 1 : 0,
    cau_chan: giu.length ? 'Chưa xong việc trên hệ thống: Nhận hàng chuyển tới (còn 2 phiếu). Bấm vào việc để mở đúng màn.' : '' };
  return x;
}
async function toiThe(t) { await GOC.mo(t); await t.waitForSelector('[data-ccthe-viec]'); await t.$eval('[data-ccthe-viec]', function (e) { e.scrollIntoView({ block: 'center' }); }); await t.waitForTimeout(500); }
var CON = [dong('nhan_hang', 2, 1), dong('dem_nhap', 0, 0), dong('soan_hang', 3, 0)];
var ht = {}; DM.forEach(function (v) { ht[v.ma] = { che_do: v.khoa_duoc ? 2 : 1, tu: '2026-12-01 00:00:00' }; });
function ql(ct) {
  var x = JSON.parse(JSON.stringify(XONG.du_lieu));
  x['vagabond.cong_viec.danh_sach'].message.sua_cau_hinh = 1;
  x['vagabond.cong_viec.cai_dat_xem'] = { message: { cv: { cai_dat: { chan_ra: 0, chan_dem: 1, bao_khong: 1, muc_dat: 7, giu_video_ngay: 30 }, quy_tac: [], mau: [], he_thong: ht }, ban: 'b1',
    chon: { ca: [], diem: [], bo_phan: [], chuc_vu: [], nhan_vien: [] }, doi_tuong: [], lap: [], hom_nay: '2026-12-01', viec_ht: DM } };
  Object.assign(x['vagabond.cong_viec.chi_tiet'].message, ct || {});
  return x;
}
async function moCai(t) {
  await t.goto('http://vgb.thu/cham-cong'); await t.waitForSelector('[data-ccvdx]'); await t.click('[data-ccvdx]');
  await t.waitForSelector('[data-cvgiao]'); await t.click('[data-cvgiao]'); await t.waitForSelector('[data-cvht]'); await t.waitForTimeout(600);
  await t.$eval('[data-cvht]', function (e) { e.closest('.card').scrollIntoView({ block: 'start' }); }); await t.waitForTimeout(300);
}
var KHONG = { ten: 'Nhận hàng chuyển tới', k: 'khong', chu: 'Không làm được', mau: 'r', cau_hinh: 'Việc trên hệ thống', giao: 'Người Mẫu B', han: '14:02 - 22:05', ten_ca: 'Ca Chiều',
  xong: { nguoi: 'Người Mẫu B', luc: '22:05 ngày 13/12', thieu: 0 }, cham: null, tep: 0, loai_tep: '', cham_duoc: 0, xet_duoc: 1, xet: '', nhan_xet: '', diem_qly: null, thanh_vien: [],
  ly_do: 'Thùng hàng giao thiếu, đang chờ Kho tổng gửi bù', con_sot: ['VGB-CK-MAU-0012', 'VGB-CK-MAU-0015'] };
module.exports = [
  { ten: '1163-1-con-viec', cho: '.gwrap', mo: toiThe, du_lieu: the(CON) },
  { ten: '1163-2-bam-viec-khoa', cho: '.gwrap', mo: async function (t) { await toiThe(t); await t.click('[data-ccviec="ht:nhan_hang"]'); await t.waitForSelector('[data-ccht]'); await t.waitForTimeout(500); }, du_lieu: the(CON) },
  { ten: '1163-3-da-bao-ket', cho: '.gwrap', mo: toiThe, du_lieu: the([dong('nhan_hang', 2, 1, 'Thùng hàng giao thiếu, chờ gửi bù'), dong('dem_nhap', 0, 0), dong('soan_hang', 0, 0)]) },
  { ten: '1163-4-cong-tac', cho: '.gwrap', mo: moCai, du_lieu: ql() },
  { ten: '1163-5-con-sot', cho: '.gwrap', mo: XONG.mo, du_lieu: ql(KHONG) }
];
