/* v1420: nạp NGUYÊN app_bep.js, mở màn thật, bấm nút thật. Dữ liệu giả. In JSON, thu_may_lo_nhap_kho_1385.py chốt. */
'use strict';
const { appMoi, nghi } = require('./kho_nhan_chuyen_838.js');
const P = x => JSON.parse(JSON.stringify(x === undefined ? null : x));
const MUC = { dem: 1, sl: {}, hen: '', tre: 0, hd: '' };
const VE = {
  'PNK-GIA-1': Object.assign({}, MUC, { nhom: 'cho', vi: 'Hẹn 30/01/2027', hen: '2027-01-30' }),
  'PNK-GIA-2': Object.assign({}, MUC, { nhom: 'cho', vi: 'Trễ hẹn 4 ngày', hen: '2026-12-28', tre: 4 }),
  'PNK-GIA-3': Object.assign({}, MUC, { nhom: 'dem', vi: 'Hoá đơn 31/12/2026 đã về', hen: '2026-12-31', hd: 'HD-GIA', vi_hd: 'Hoá đơn 31/12/2026 đã về', sl: { 'PNK-GIA-3-R1': 8, 'PNK-GIA-3-R2': 99 } }),
  'PNK-GIA-4': Object.assign({}, MUC, { nhom: 'du', vi: 'Hàng giao dư, chờ Thu mua duyệt' })
};
const DS = Object.keys(VE).concat('PNK-GIA-HUY').map((n, i) => ({ name: n, supplier: 'NCC-' + i, supplier_name: 'NCC giả ' + i, posting_date: '2026-12-20', set_warehouse: 'Kho tổng - GIA' }));
function phieu(n, ds) {
  return { doctype: 'Purchase Receipt', name: n, docstatus: ds || 0, supplier: 'NCC-2', supplier_name: 'NCC giả 2', posting_date: '2026-12-20', modified: 'm',
    items: [10, 5, 7].map((q, i) => ({ name: n + '-R' + (i + 1), item_code: 'M' + i, item_name: 'Món ' + i, qty: q, uom: 'Kg', warehouse: 'Kho tổng - GIA', rate: 1000 })) };
}
function may(o) {
  const s = { goi: [] };
  s.goiHam = function (m, a) {
    s.goi.push({ m, a: P(a || {}) });
    if (o[m]) { try { return Promise.resolve(P(o[m](a))); } catch (e) { return Promise.reject(e); } }
    if (m === 'frappe.client.get_list') return Promise.resolve(a.doctype === 'Purchase Receipt' && JSON.stringify(a.filters).indexOf('"docstatus":0') >= 0 ? P(DS) : []);
    if (m === 'frappe.client.get') return Promise.resolve(a.doctype === 'Purchase Receipt' ? phieu(a.name, o.ds) : { items: [] });
    return Promise.resolve({ dong: [], items: [], don: [] });
  };
  return s;
}
const thuTu = a => (String(a.tim('#rcvl').innerHTML).match(/data-(?:g|p)="PNK-GIA-[A-Z0-9]+/g) || []).map(x => x.split('"')[1]);
(async function () {
  const ra = {};
  const a = appMoi(may({ 'vagabond.nhan_hang.phieu_nhap_nhap': () => VE }));
  a.chay('scrRecvList()'); for (let i = 0; i < 8; i++) await nghi();
  ra.thu_tu = thuTu(a);
  const chu = a.chu();
  ra.hai_khoi = [chu.indexOf('Cần đếm · 1') > 0, chu.indexOf('Chờ hàng về · 3') > chu.indexOf('Cần đếm · 1')];
  ra.chip = ['Trễ 4 ngày', 'Hàng dư', 'Hoá đơn 31/12/2026 đã về', 'Hẹn 30/01/2027'].map(x => chu.indexOf(x) > 0);
  ra.loc = {};
  for (const t of ['dem', 'cho', 'tre']) { await a.bam('[data-rtt="' + t + '"]'); ra.loc[t] = thuTu(a); }
  /* Bảng Chọn nhiều, loại trừ thật của hàng chip. Trang giả không có bộ nghe chung nên gọi thẳng hàm mở bảng. */
  const nhieu = async (ds, tru) => {
    await a.bam('[data-rtt=""]');
    a.chay('locTapMo')(Array.from(a.g.document.body.querySelectorAll('[data-locnhieu]')).filter(n => n.getAttribute('data-locnhieu').indexOf('@rtt') === 0)[0]);
    for (const k of ds) await a.bam('[data-ln="' + k + '"]');
    await a.bam('[data-lnk="' + (tru ? 1 : 0) + '"]'); await a.bam('[data-lnok]'); await nghi();
  };
  await nhieu(['dem', 'tre'], 0); ra.loc_nhieu = thuTu(a);
  await nhieu(['dem'], 1); ra.loc_tru = [thuTu(a), a.tim('#rcvl').innerHTML.indexOf('Cần đếm · ') >= 0];
  await a.bam('[data-rtt=""]'); ra.loc_het = thuTu(a).length;
  const b = appMoi(may({ 'vagabond.nhan_hang.phieu_nhap_nhap': () => { throw new Error('mạng'); } }));
  b.chay('scrRecvList()'); for (let i = 0; i < 8; i++) await nghi();
  ra.mat_mang = thuTu(b).length;
  const c = appMoi(may({ 'vagabond.nhan_hang.phieu_nhap_nhap': () => ({ 'PNK-GIA-3': VE['PNK-GIA-3'] }) }));
  c.chay('scrRecvDoc("PNK-GIA-3")'); for (let i = 0; i < 4; i++) await nghi();
  ra.dien = P(c.chay('rcvD.lines.map(function (x) { return [x.got, x.ok ? 1 : 0]; })'));
  ra.goi_y = [c.chu().indexOf('Hoá đơn 31/12/2026 đã về, ghi') > 0];
  const c2 = appMoi(may({ 'vagabond.nhan_hang.phieu_nhap_nhap': () => ({ 'PNK-GIA-3': Object.assign({}, VE['PNK-GIA-3'], { vi: 'Đã có ảnh phiếu giao' }) }) }));
  c2.chay('scrRecvDoc("PNK-GIA-3")'); for (let i = 0; i < 4; i++) await nghi();
  ra.dien_anh = c2.chay('rcvD.lines[0].got');
  ra.goi_y.push(c2.chu().indexOf('Hoá đơn 31/12/2026 đã về, ghi') > 0, c2.chu().indexOf('ảnh phiếu giao, ghi') > 0);
  const d = appMoi(may({ ds: 1 }));
  d.chay('scrRecvDoc("PNK-GIA-3")'); for (let i = 0; i < 4; i++) await nghi();
  ra.da_ghi = !!d.tim('#rcvSub');
  const e = appMoi(may({ 'vagabond.nhan_hang.phieu_nhap_nhap': () => VE }));
  e.chay('RCV_MO = "PNK-GIA-3"; scrRecvList()'); for (let i = 0; i < 4; i++) await nghi();
  ra.mo_thang = [!!e.tim('#rcvSub'), e.chay('RCV_MO')];
  /* Phiếu chuyển máy tự đóng: nói rõ, vẫn khai lệch được. Người đã nhận thì không còn nút. */
  const dc = (ma, tt, td) => ({ ma, ngay: '2026-12-30', gio: '08:00', nguoi: 'k', ghi_chu: '', kho_xuat: 'A', kho_nhan: 'B', da_nhan: tt, tu_dong: td, can_nhan: 1, nhan_boi: '', so_dong: 1, tong_sl: 1, hang: [] });
  ra.chuyen = [];
  for (const x of [dc('PDC-GIA-1', 'Máy tự đóng', 1), dc('PDC-GIA-1', 'Đã nhận đủ', 0), dc('PDC-GIA-1', '', 0)]) {
    const f = appMoi(may({ 'vagabond.xuat_kho.hang_chuyen_ve': () => ({ co_kho: 1, kho: ['B'], ds: [x] }) }));
    f.chay('HVK.mo = "PDC-GIA-1"; scrHangVeKho()'); for (let i = 0; i < 4; i++) await nghi();
    const n = f.tim('[data-hvx]');
    ra.chuyen.push([f.chu().indexOf('Máy tự đóng vì quá 48 giờ') > 0, n ? n.textContent : '']);
  }
  process.stdout.write(JSON.stringify(ra));
})().catch(e => { process.stderr.write(String(e && e.stack || e)); process.exit(1); });
