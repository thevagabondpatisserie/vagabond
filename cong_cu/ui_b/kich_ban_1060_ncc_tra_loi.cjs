/* v1060: nhà cung cấp xin đổi ngày, báo thiếu món trên Cổng nhà cung cấp; Thu mua trả lời ngay trên màn Đơn mua hàng. Dữ liệu bịa.
 *   node cong_cu/ui_b/chup.cjs --ra /tmp/anh --khung 390x844 --che-do bat --kich-ban cong_cu/ui_b/kich_ban_1060_ncc_tra_loi.cjs */
'use strict';
var NCC = 'Công ty TNHH Bơ Sữa Mẫu', MA = 'DMH-MAU-0011';
function DON(tl) {
  return { name: MA, docstatus: 1, ncc: 'N1', ten_ncc: NCC, ngay: '2026-12-24', hen: '2026-12-28', hen_lai: null, nhom: 'cho_nhan', da_nhan: 0, da_hoa_don: 0, tong: 16460000, tong_hang: 16460000, thue: 0,
    mon: [{ ma: 'BO1', ten: 'Bơ lạt tảng 25 kg', sl: 50000, dvt: 'Gram', gia: 190, tien: 9500000, con_lai: 50000, da_nhan: 0 }, { ma: 'KE1', ten: 'Kem tươi 35% hộp 1 lít', sl: 48, dvt: 'Hộp', gia: 145000, tien: 6960000, con_lai: 48, da_nhan: 0 }],
    phieu_nhap: [], hoa_don: [], lich_su_nhan: [], con_nhan: 50048, so_mon_con: 2, gui_thu: {}, ncc_tra_loi: tl, ncc_nghi: { tu: '2027-02-03', den: '2027-02-14', chot: '2027-01-31', ghi: 'Đặt trước hàng Tết trước ngày 25/01.' } };
}
function TL(k) { return Object.assign({ ma: 'TL1', loai: 'Đổi ngày giao', trang_thai: 'Chờ Thu mua', cau: 'Xin giao ngày 30/12/2026', ngay: '2026-12-30', mon: [], ghi_chu: 'Lô hàng về kho trễ hai ngày.', ten_nguoi: 'Trần Mẫu', phan_hoi: '', luc: '2026-12-25 09:12' }, k); }
var MON = ['Bơ lạt tảng 25 kg', 'Kem tươi 35% hộp 1 lít', 'Phô mai mascarpone 500 g', 'Sữa tươi không đường 1 lít'].map(function (t) { return { ten: t }; });
var NHOM = [{ k: 'tat_ca', ten: 'Tất cả', ic: '' }, { k: 'cho_nhan', ten: 'Chờ nhận hàng', ic: '🚚' }];
var DS = { message: { don: [{ name: MA, supplier_name: NCC, ngay: '2026-12-24', hen: '2026-12-28', grand_total: 16460000, nhom: 'cho_nhan', docstatus: 1, per_received: 0, con_nhan: 50048, so_mon_con: 2, ncc_cho: 1 }],
  dem: { tat_ca: 1, cho_nhan: 1 }, nhom: NHOM, tong_dong: 1, tong_tien: 16460000 } };
function du(tl) { return { 'vagabond.mua_hang.xem_po': { message: DON(tl) }, 'vagabond.mua_hang.ds_po': DS }; }
async function mo(t, duong, cho) { await t.goto(new URL(t.url()).origin + duong); await t.waitForSelector(cho, { timeout: 15000 }); await t.waitForTimeout(600); }
function ct(cho) { return function (t) { return mo(t, '/don-mua-hang?mo=' + MA, cho); }; }
module.exports = [
  { ten: 'ntl-ds', cho: '.gwrap', du_lieu: du(TL()), mo: function (t) { return mo(t, '/don-mua-hang', '[data-po]'); } },
  { ten: 'ntl-ngay', cho: '.gwrap', du_lieu: du(TL()), mo: ct('[data-ntlok]') },
  { ten: 'ntl-thieu', cho: '.gwrap', du_lieu: du(TL({ loai: 'Thiếu món', cau: 'Kem tươi 35% hộp 1 lít: chỉ giao được 30 trên 48 Hộp', ghi_chu: '' })), mo: ct('[data-ntlok]') },
  { ten: 'ntl-nhieu', cho: '.gwrap', du_lieu: du(TL({ loai: 'Thiếu món', mon: MON, cau: MON.map(function (x) { return x.ten + ': hết hàng'; }).join('; '), ghi_chu: 'Lô hàng của nhà máy về trễ vì kẹt cảng, tuần sau có lại đủ các món, xin The Vagabond nhận trước phần còn lại.' })), mo: ct('[data-ntlok]') },
  { ten: 'ntl-khong', cho: '.gwrap', du_lieu: du(TL()), mo: async function (t) { await ct('[data-ntlkhong]')(t); await t.click('[data-ntlkhong]'); await t.waitForTimeout(500); } }
];
