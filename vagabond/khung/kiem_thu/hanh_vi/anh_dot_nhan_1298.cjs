/* v1308: chạy NGUYÊN app_bep.js, màn chi tiết đơn mua. Máy chủ giả, dữ liệu giả. */
'use strict';
const assert = require('assert/strict');
const { moApp, nghi } = require('./o_so_app_1085.js');
(async () => {
  const m = moApp({ 'vagabond.mua_hang.xem_po': { name: 'PO-MAU', ncc: 'A', ten_ncc: 'Nhà mẫu', ngay: '2026-12-20', hen: '2026-12-21', da_nhan: 50, da_hoa_don: 0, con_nhan: 1, so_mon_con: 1,
    docstatus: 1, nhom: 'cho_nhan', tre_ngay: 0, khoa_sua: 'x', tong_hang: 1000, thue: 0, tong: 1000, ho_so: [], phieu_nhap: [], hoa_don: [], gui_thu: {},
    thue_dong: { chon: 'KCT', nhan: 'KCT', tien: 0, phi: 0, thieu: 0, gom: 0 },
    mon: [{ dong: 'R0', ma: 'BOT', ten: 'Bột mẫu', hang: '', sl: 2, dvt: 'Kg', gia: 500, tien: 1000, da_nhan: 1, con_lai: 1, thue: '', kho: 'Kho mẫu' }],
    lich_su_nhan: [{ dot: 1, ngay: '2026-12-20', name: 'PNK-1', so_mon: 1, sl: 1, anh: ['/files/giao-mau.jpg', '/files/giao.pdf'] }, { dot: 2, ngay: '2026-12-21', name: 'PNK-2', so_mon: 1, sl: 1, anh: [] }] } });
  m.chay('poXem = "PO-MAU"; window.xemTo = []; rndXemAnh = function (u) { window.xemTo.push(u); }; go(scrDonMuaXem)'); await nghi();
  const html = m.tl.body.innerHTML;
  assert.equal((html.match(/data-pganh=/g) || []).length, 1, 'đúng một ảnh, đợt không ảnh thì không có khung');
  assert(/giao\.pdf[^>]*>Xem phiếu giao \(PDF\)/.test(html), 'tệp PDF có link');
  const n = m.nut('[data-pganh]'); assert(n, 'có nút ảnh'); n.click(); await nghi();
  assert.deepEqual(JSON.parse(m.chay('JSON.stringify(window.xemTo)')), ['/files/giao-mau.jpg'], 'chạm thì xem to đúng ảnh');
  process.exit(0);
})().catch(e => { console.error(e.message); process.exit(1); });
