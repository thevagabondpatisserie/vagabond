/* v947: màn Chi phí Meta tháng: đủ sao kê tới hết tháng (báo vàng, có nút Lập) và thiếu ngày
 * của tháng (báo đỏ, vẫn lập được phần thẻ MB). Dữ liệu giả. */
'use strict';
var KT = { message: { kho: [], nhom: [], vai: ['Employee', 'Accounts Manager'], toi: { full_name: 'Kế toán thử', bo_phan: 'Kế toán' }, quyen_nen: null, ho_so_nv: null, cham_cong: {} } };
function gd(dv, the, ngay, bt, tien) { return { khoa: dv, the4: the, ngay_gd: ngay, ngay_bt: bt, dv: dv, tien: tien, phan_loai: 'meta', trang_thai: 'Vào bút toán', so_bang_chung: 1, can_quyet: null, purchase_invoice: '',
  nut_tay: { khoa_quyet: 'chon:' + dv, gia_tri: 'bo', ly_do: 1, nhan: 'Đã ghi ở chứng từ khác' } }; }
function thang(them, dong) { return { message: Object.assign({ ky: '2026-11', trang_thai: 'Lệch', da_tieu: { VND: 5600000 }, da_tru: 5700000, da_ghi_so: 0, thieu: [], cho_ky_sau: [], chan_lap: '',
  giao_dich: [gd('FACEBK *GIA1', '0000', '2026-11-27', '2026-11-30', 5000000), gd('FACEBK GIA2 (thẻ Visa MB, trừ thẳng tài khoản)', '1111', '2026-11-30', '2026-11-30', 700000)],
  chung_tu_khac: [], duoc_lap: 1, duoc_ghi: 1, but_toan: { trang_thai: 'Chưa lập', journal_entry: '', dong: dong } }, them) }; }
var DS = { message: { cho_duyet_sao_ke: 0, duoc_lap: 1, duoc_ghi: 1, dem: { '': 1, 'Lệch': 1 }, rows: [{ ky: '2026-11', trang_thai: 'Lệch', da_tieu: { VND: 5600000 }, da_tru: 5700000, da_ghi_so: 0, so_giao_dich: 2, so_cho: 0, thieu: [], cho_ky_sau: [['2026-12-01', '2026-12-10']], but_toan: 'Chưa lập' }] } };
function m(ten, d) { return { ten: ten, cho: '.gwrap', du_lieu: { 'vagabond.nhan_su.khoi_dong': KT, 'vagabond.chi_phi_meta.chi_tiet_thang': d, 'vagabond.chi_phi_meta.ds_thang': DS },
  mo: async function (t) { await t.waitForTimeout(800); await t.click('.gt[data-nhom="KT"]'); await t.waitForSelector('[data-go="DSMETA"]'); await t.click('[data-go="DSMETA"]'); await t.waitForSelector('[data-dsmky="2026-11"]'); await t.click('[data-dsmky="2026-11"]'); await t.waitForTimeout(1200); } }; }
module.exports = [
  m('v947-du-thang', thang({ cho_ky_sau: [['2026-12-01', '2026-12-10']] }, [{ account: '6417 - Chi phí dịch vụ mua ngoài', debit: 5700000, credit: 0 }, { account: '3411 - Các khoản đi vay', debit: 0, credit: 5000000 }, { account: '11211 - Tiền gửi MB Bank', debit: 0, credit: 700000 }])),
  m('v947-thieu-ngay', thang({ trang_thai: 'Chưa đủ chứng từ', thieu: [['2026-11-30', '2026-11-30']] }, [{ account: '6417 - Chi phí dịch vụ mua ngoài', debit: 700000, credit: 0 }, { account: '11211 - Tiền gửi MB Bank', debit: 0, credit: 700000 }]))
];
