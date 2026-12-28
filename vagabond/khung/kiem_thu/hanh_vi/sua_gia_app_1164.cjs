/* v1164 (Codex #1159): chạy NGUYÊN app_bep.js, bấm từ dòng đơn mua và từ Gom yêu cầu mua tới lúc gửi máy chủ.
 * Hộp thoại, hộp chọn tên, ô số có dấu ngăn cách, điều hướng đều là mã thật; chỉ máy chủ là giả, dữ liệu giả.
 * Chạy: node vagabond/khung/kiem_thu/gia_lap_trang.js --sua-gia-mua */
'use strict';
const assert = require('assert/strict');
const { moApp, nghi } = require('./o_so_app_1085.js');
const F = 'Trà mẫu F50', M = 'Trà mẫu MOK4';

async function bam(m, chon) {
  const el = m.nut(chon);
  assert(el, 'thiếu nút ' + chon);
  el.click();
  await nghi();
}
/* Xoá ô rồi gõ từng phím như người dùng. */
function goLai(m, chu) { const o = m.o('sgGia'); o.value = ''; m.phim(o, chu); }

async function donMua() {
  const xemPo = (khoa, giaDong) => ({ name: 'PO-MAU', ncc: 'A', ten_ncc: 'Nhà mẫu', ngay: '2026-11-20', hen: '2026-11-21', da_nhan: 0, da_hoa_don: 0, con_nhan: 2, so_mon_con: 1,
    docstatus: 1, nhom: 'cho_nhan', tre_ngay: 0, khoa_sua: khoa, tong_hang: 600000, thue: 48000, tong: 648000, ho_so: [], lich_su_nhan: [], phieu_nhap: [], hoa_don: [], gui_thu: {},
    thue_dong: { chon: '8%', nhan: '8%', tien: 48000, phi: 0, thieu: 0, gom: 0 },
    mon: [{ dong: 'R0', ma: 'DUONG', ten: 'Đường mẫu', hang: '', sl: 1, dvt: 'Kg', gia: 1000, tien: 1000, da_nhan: 0, con_lai: 1, thue: '', kho: 'Kho mẫu' },
      { dong: 'R1', ma: 'TRA', ten: 'Trà F50', hang: M, sl: 2, dvt: 'Kg', gia: giaDong || 324000, tien: 648000, da_nhan: 0, con_lai: 2, thue: '', kho: 'Kho mẫu' }] });
  const mo = async (khoa, gia = 205200, giaDong) => {
    const m = moApp({ 'vagabond.mua_hang.xem_po': xemPo(khoa, giaDong), 'vagabond.sua_don_mua.sua': { ok: 1, doi: 1 },
      'vagabond.sua_don_mua.xem': { gom: 1, hang: [{ ten: M, gia: 324000, ngay: '2026-11-01', khac_hang: 1 }, { ten: F, gia, ngay: '2026-11-02', khac_hang: 0 }] } });
    m.chay('poXem = "PO-MAU"; go(scrDonMuaXem)'); await nghi();
    return m;
  };
  /* Đơn ghi giá đã gồm VAT: bấm Sửa đúng dòng, chọn tên, Lưu. */
  let m = await mo('');
  await bam(m, '[data-sgdong="R1"]');
  assert.deepEqual(m.gui('vagabond.sua_don_mua.xem'), [{ don: 'PO-MAU', dong: 'R1' }]);
  assert.equal(m.o('sgGia')._v, '324.000', 'ô giá đã qua lõi ô số');
  assert(/đã gồm VAT/.test(m.tl.body.innerHTML), 'nhãn đã gồm VAT');
  await bam(m, '[data-sgten]');
  assert(/Ghi hạng khác/.test(m.nut('[data-hc="0"]').innerHTML), 'nhắc tên khác hạng');
  await bam(m, '[data-hc="1"]');
  assert.equal(m.o('sgGia')._v, '205.200', 'chọn tên thì điền giá đã gồm VAT');
  assert(m.nut('[data-sgten]').innerHTML.includes(F));
  await bam(m, '[data-sgluu]');
  assert.deepEqual(m.gui('vagabond.sua_don_mua.sua'), [{ don: 'PO-MAU', dong: 'R1', gia: 205200, ten: F, gia_cu: 324000, ten_cu: M }]);
  assert(!m.nut('[data-sgluu]'), 'lưu xong hộp đóng');
  assert.equal(m.gui('vagabond.mua_hang.xem_po').length, 2, 'màn đơn tải lại');
  /* Gõ tay sau khi chọn tên; gõ rồi bấm Thôi thì không gửi. */
  m = await mo('');
  await bam(m, '[data-sgdong="R1"]'); await bam(m, '[data-sgten]'); await bam(m, '[data-hc="khong"]');
  goLai(m, '198500');
  assert.equal(m.o('sgGia')._v, '198.500');
  await bam(m, '[data-sgluu]');
  assert.deepEqual(m.gui('vagabond.sua_don_mua.sua').map(a => [a.gia, a.ten]), [[198500, '']]);
  await bam(m, '[data-sgdong="R1"]'); goLai(m, '5'); await bam(m, '[data-sgthoi]');
  assert.equal(m.gui('vagabond.sua_don_mua.sua').length, 1, 'Thôi thì không gửi');
  /* Máy chủ không đưa được giá (đơn ngoại tệ): chọn tên thì giữ nguyên giá đang ghi, gửi đúng giá đó. */
  m = await mo('', 0);
  await bam(m, '[data-sgdong="R1"]'); await bam(m, '[data-sgten]');
  assert(/chưa có giá để điền/.test(m.nut('[data-hc="1"]').innerHTML));
  await bam(m, '[data-hc="1"]');
  assert.equal(m.o('sgGia')._v, '324.000');
  await bam(m, '[data-sgluu]');
  assert.deepEqual(m.gui('vagabond.sua_don_mua.sua').map(a => [a.gia, a.ten]), [[324000, F]]);
  /* Giá nhiều số lẻ: ô chỉ hiện hai số lẻ, không gõ lại thì gửi đúng giá gốc; chọn tên cũng vậy; gõ thì gửi số đã gõ (Codex #1161). */
  m = await mo('', 33.3333);
  await bam(m, '[data-sgdong="R1"]'); await bam(m, '[data-sgten]'); await bam(m, '[data-hc="1"]');
  assert.equal(m.o('sgGia')._v, '33,33');
  await bam(m, '[data-sgluu]');
  await bam(m, '[data-sgdong="R1"]'); await bam(m, '[data-sgten]'); await bam(m, '[data-hc="1"]');
  goLai(m, '33,34'); await bam(m, '[data-sgluu]');
  assert.deepEqual(m.gui('vagabond.sua_don_mua.sua').map(a => a.gia), [33.3333, 33.34]);
  m = await mo('', 1, 33.3333);
  await bam(m, '[data-sgdong="R1"]'); await bam(m, '[data-sgten]'); await bam(m, '[data-hc="khong"]'); await bam(m, '[data-sgluu]');
  assert.deepEqual(m.gui('vagabond.sua_don_mua.sua').map(a => a.gia), [33.3333], 'chỉ bỏ tên hàng thì giá giữ nguyên');
  /* Đơn khoá: không có nút, có lý do. */
  m = await mo('Đơn đã có phiếu nhập PN-MAU.');
  assert(!m.nut('[data-sgdong]') && /PN-MAU/.test(m.tl.body.innerHTML));
}

async function gom() {
  const o = (ten, gia, khac) => ({ ten, ncc: 'A', ten_ncc: 'Nhà mẫu', dvt: 'Kg', he_so: 1000, gia, ngay: '2026-11-10', khac_hang: khac, da_chot: null });
  const m = moApp({ 'vagabond.gom_mua.chot': { ok: 1, don: 'PO-MOI', ghi_chu: '' }, 'vagabond.gom_mua.ds': { so_phieu: 1, so_mon: 1, so_dong: 1, nhom: [{ ncc: 'A', ten_ncc: 'Nhà mẫu', so_mon: 1, so_phieu: 1,
    mon: [{ ma: 'TRA', ten: 'Trà F50', dvt: 'Gram', xin: 2000, mua: 2000, gia: 0, dv_gia: { dvt: 'Kg', he_so: 1000 }, ton: 0, cho_ve: 0, thue: 8, ngay_can: '2026-11-21', hang: [o(M, 300, 1), o(F, 190, 0)], hang_chon: -1,
      phieu: [{ phieu: 'YC-MAU', dong: 'D1', bo_phan: 'Bếp mẫu', xin: 2000, ngay: '2026-11-21', kho: 'Kho mẫu' }] }] }] } });
  m.chay('confirmSheet = async function () { return true; }; go(scrGomMua)'); await nghi();
  assert(/Chưa chọn tên hàng/.test(m.tl.body.innerHTML), 'máy không tự điền tên khác hạng');
  await bam(m, '[data-gmhang="TRA"]'); await bam(m, '[data-hc="1"]');
  await bam(m, '[data-gmgia="TRA"]');
  assert.equal(m.o('sgGia')._v, '190.000');
  goLai(m, '185000');
  await bam(m, '[data-sgluu]');
  assert(/185\.000/.test(m.tl.body.innerHTML), 'màn hiện giá sửa');
  await bam(m, '[data-gmchot]');
  const gui = m.gui('vagabond.gom_mua.chot');
  assert.equal(gui.length, 1, 'chốt một lần');
  assert.deepEqual(JSON.parse(gui[0].dong), [{ ma: 'TRA', sl: 2000, ten: F, ncc: 'A', gia: 185 }]);
}

exports.main = async function () { await donMua(); await gom(); console.log('sua_gia_app_1164: đạt'); };
