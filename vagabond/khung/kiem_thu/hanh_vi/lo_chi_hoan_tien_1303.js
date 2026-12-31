/* v1303: phiếu hoàn tiền khách trong Lô chi. Chạy NGUYÊN app_bep.js (Codex #1338): bấm từ danh sách lô tới
 * phiếu hoàn, từ Lập lô chi tới lọc Hoàn tiền; điều hướng, hộp thoại, màn phiếu hoàn đều là mã thật.
 * Chỉ máy chủ là giả, dữ liệu giả.
 *   node vagabond/khung/kiem_thu/hanh_vi/lo_chi_hoan_tien_1303.js
 *   NGUON_APP=/tmp/app_bep_khac.js node ...     chạy trên app ghép bản khác để thấy đỏ */
'use strict';
const assert = require('assert/strict');
const { moApp, nghi } = require('./o_so_app_1085.js');
const HT = 'HT-990101-000001', APP = 'APP-990101-000002', LO = 'LC-990101-001';
const Q = { fin: true, gd: false, lap: true };

const ROWS = [
  { ho_so: HT, ten_ncc: 'KHACH GIA', so_tien: 90000, nhom: 'ht', loai_nhan: 'Hoàn tiền khách', nhan: 'Chờ chi', trang_thai: 'Da duyet', co_tk: true, tk_chi: '' },
  { ho_so: APP, ten_ncc: 'Công ty Mẫu', so_tien: 1000000, nhom: 'ncc', loai_nhan: 'Nhà cung cấp', nhan: 'Đã duyệt', trang_thai: 'Da duyet', co_tk: true, tk_chi: '' }];
function dong(hs, them) {
  return Object.assign({ ho_so: hs, ten_ncc: 'KHACH GIA', ten_nhan: 'KHACH GIA', stk4: '0011', ngan_hang: 'MB', so_tien: 90000, noi_dung: 'NOI DUNG ' + hs,
    ket_qua: 'Dat', nhan_kq: 'Đạt', ly_do: [], nhac: [], nhan_hs: 'Chờ chi', sau_chi: 'chua', nhan_sau_chi: 'Chưa thấy tiền ra', co_unc: 1, unc: 'khong_email' }, them);
}
function mayChu(them) {
  return Object.assign({
    'vagabond.lo_chi.ds': { rows: [{ name: LO, ban: 1, ngay: '01/01/2099', so_dong: 2, tong: 1090000, trang_thai: 'Da xuat', nhan_tt: 'Đã xuất tệp', so_chan: 0, so_xem: 0 }], quyen: Q, nhan: {} },
    'vagabond.lo_chi.ung_vien': { rows: ROWS },
    'vagabond.lo_chi.chi_tiet': { ma: LO, ban: 1, trang_thai: 'Da xuat', nhan_tt: 'Đã xuất tệp', so_dong: 2, tong: 1090000, chi_tu: 'MB mẫu', quyen: Q, chua_duyet: [], unc_lo: {}, mb: null, dot: [],
      dong: [dong(HT, { la_hoan_tien: 1 }), dong(APP, { ten_ncc: 'Công ty Mẫu', ten_nhan: 'CONG TY MAU', so_tien: 1000000 })] },
    'vagabond.hoan_tien.chi_tiet': phieu(LO, 'Cho chi')
  }, them || {});
}
function phieu(lo, tt) {
  return { ma: HT, name: HT, so_tien: 90000, trang_thai: tt, nhan: 'Chờ chi', lo_chi: lo, don: 'HDB-99-01-00001', khach: 'Khách giả', ly_do: 'Khac', anh: [], unc: [], quyen: { fin: true } };
}
const trang = m => m.tl.body.innerHTML;
async function bam(m, chon) {
  const el = m.nut(chon) || (chon[0] === '#' && m.o(chon.slice(1)));
  assert(el, 'thiếu nút ' + chon);
  el.click();
  await nghi();
}
async function moLo(them) {
  const m = moApp(mayChu(them));
  m.chay('go(scrLoChi)'); await nghi();
  await bam(m, '[data-lc="' + LO + '"]');
  return m;
}

let dat = 0, hong = 0;
async function ca(ten, f) {
  try { await f(); dat++; console.log('  DAT   ' + ten); }
  catch (e) { hong++; console.log('  HONG  ' + ten + '\n        ' + (e && e.stack || e).toString().split('\n').slice(0, 5).join('\n        ')); }
}
(async function () {
  await ca('Lap lo chi: chip Hoan tien dem dung, bam thi chi con phieu hoan', async () => {
    const m = moApp(mayChu());
    m.chay('go(scrLoChi)'); await nghi();
    await bam(m, '#lcMoi');
    assert(m.nut('[data-uv="' + HT + '"]') && m.nut('[data-uv="' + APP + '"]'), 'du hai loai');
    assert.match(m.nut('[data-uvloai="lo_ht"]').innerHTML, /^Hoàn tiền <span[^>]*>1<\/span>/);
    await bam(m, '[data-uvloai="lo_ht"]');
    assert(m.nut('[data-uv="' + HT + '"]') && !m.nut('[data-uv="' + APP + '"]'), 'loc con phieu hoan');
  });
  await ca('tu danh sach lo bam toi phieu hoan: dung phieu, co dong nhac khong chuyen le', async () => {
    const m = await moLo();
    await bam(m, '[data-lcd="' + HT + '"]');
    const nut = m.nut('[data-lcmo]');
    assert.equal(nut.textContent, 'Mở phiếu hoàn');
    assert(!m.nut('[data-lccs]'), 'phieu hoan khong moi chia se cho nha cung cap');
    nut.click(); await nghi();
    assert.deepEqual(m.gui('vagabond.hoan_tien.chi_tiet'), [{ ho_so: HT }]);
    assert.equal(m.gui('vagabond.ho_so_tt.chi_tiet').length, 0, 'khong mo nham man ho so nha cung cap');
    assert(trang(m).includes('nằm trong lô ' + LO) && trang(m).includes('không chuyển lẻ'), trang(m).slice(0, 600));
    assert(!m.nut('[data-pvlo]'), 'Sales khong vao duoc Lo chi, khong moi bam');
  });
  await ca('ho so nha cung cap cung lo van mo ho so, van co nut chia se', async () => {
    const m = await moLo();
    await bam(m, '[data-lcd="' + APP + '"]');
    assert.equal(m.nut('[data-lcmo]').textContent, 'Mở hồ sơ');
    assert(m.nut('[data-lccs]'), 'nha cung cap van chia se duoc');
    await bam(m, '[data-lcmo]');
    assert.equal(m.gui('vagabond.hoan_tien.chi_tiet').length, 0);
  });
  await ca('phieu da xong, da huy hoac ngoai lo thi khong nhac', async () => {
    for (const [lo, tt] of [['', 'Cho chi'], [LO, 'Hoan thanh'], [LO, 'Da huy']]) {
      const m = await moLo({ 'vagabond.hoan_tien.chi_tiet': phieu(lo, tt) });
      await bam(m, '[data-lcd="' + HT + '"]'); await bam(m, '[data-lcmo]');
      assert(trang(m).includes(HT), 'phieu mo duoc ' + tt);
      assert(!m.nut('[data-pvlodoc]'), tt + ' ' + lo);
    }
  });
  console.log('\n  v1303 Hoan tien trong lo chi: ' + dat + ' ca dat, ' + hong + ' ca hong');
  process.exit(hong ? 1 : 0);
})();
