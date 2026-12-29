/* v1186: khối Đã nối với trên màn Đơn mua hàng. Chạy nguyên app, máy chủ giả, dữ liệu giả. */
'use strict';
const assert = require('assert/strict');
const { moApp, nghi } = require('./o_so_app_1085.js');
(async () => {
  const don = o => Object.assign({ name: 'PO-MAU', ncc: 'A', ten_ncc: 'Nhà mẫu', ngay: '2026-11-20', hen: '2026-11-21', da_nhan: 100, da_hoa_don: 0, con_nhan: 0, so_mon_con: 0,
    docstatus: 1, nhom: 'cho_hoa_don', tre_ngay: 0, khoa_sua: 'x', tong_hang: 1, thue: 0, tong: 1, ho_so: [], lich_su_nhan: [], phieu_nhap: ['PNK-MAU'], hoa_don: [], gui_thu: {},
    thue_dong: { chon: '8%', nhan: '8%', tien: 0, phi: 0, thieu: 0, gom: 0 }, mon: [] }, o);
  const xem = async o => { const m = moApp({ 'vagabond.mua_hang.xem_po': don(o) }); m.chay('poXem = "PO-MAU"; go(scrDonMuaXem)'); await nghi(); return m.tl.body.innerHTML; };
  let s = await xem({ hoa_don: ['HDM-1', 'HDM-2'], hoa_don_nhap: [], da_hoa_don: 100, nhom: 'xong' });
  assert(s.includes('HDM-1, HDM-2') && s.includes('đã lên hoá đơn <b>100%') && !s.includes('chưa có hoá đơn nào') && !s.includes('chờ Kế toán'));
  s = await xem({ hoa_don_nhap: ['HDM-3'] });
  assert(s.includes('chưa ghi sổ') && s.includes('Hoá đơn chờ Kế toán ghi sổ: <b>HDM-3') && !s.includes('chưa có hoá đơn nào'));
  s = await xem({});
  assert(s.includes('chưa có hoá đơn nào') && !s.includes('chờ Kế toán'));
  const nhieu = n => Array.from({ length: 12 }, (_, i) => n + (i + 1) + '.');
  s = await xem({ phieu_nhap: nhieu('PNK-'), hoa_don: nhieu('HDS-'), hoa_don_nhap: nhieu('HDN-') });
  for (const [nhan, ma] of [['Phiếu nhập kho', 'PNK-'], ['Hoá đơn mua', 'HDS-'], ['Hoá đơn chờ Kế toán ghi sổ', 'HDN-']]) {
    assert(s.includes(nhan + ' (12): <b>' + ma + '1., ' + ma + '2.</b> và 10 nữa</div>'), nhan);
    const mo = s.split('<details>').find(x => x.includes('<b>' + ma + '12.</b>'));
    assert(mo && nhieu(ma).every(x => mo.split('</details>')[0].includes('<b>' + x + '</b>')), 'mở ra đủ mã ' + ma);
  }
  console.log('đạt');
})().catch(e => { console.error(e); process.exit(1); });
