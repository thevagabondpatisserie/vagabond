/* v1145 hành vi: khối Đặt hàng trên sàn trong chi tiết đơn mua. Nạp thật các hàm của 16-mua-hang.js.
 * Chạy: node vagabond/khung/kiem_thu/hanh_vi/dat_san_1145.js */
'use strict';
const fs = require('fs'), path = require('path'), vm = require('vm'), assert = require('assert/strict');
const MA = fs.readFileSync(path.resolve(__dirname, '../../../public/js/bep/16-mua-hang.js'), 'utf8');
const NEN = fs.readFileSync(path.resolve(__dirname, '../../../public/js/bep/00-nen.js'), 'utf8');
const lay = t => { const a = NEN.indexOf('\nfunction ' + t + '('); assert(a >= 0, t); return NEN.slice(a, NEN.indexOf('}\n\n', a) + 1); };
const i = MA.indexOf('function dsaChuHoaDon('), j = MA.indexOf('async function scrDonMuaXem(');
assert(i > 0 && j > i);
const o = { '#dsaLoai': { value: '' } }, chep = [], goi = [], mo = [];
let bao = null, ov, box;
const nut = (thuoc, v) => ({ target: { closest: s => s === '[' + thuoc + ']' ? { getAttribute: () => v } : null } });
const g = { Number, Boolean, String, console, h: s => String(s == null ? '' : s).replace(/[&<>"]/g, c => '&#' + c.charCodeAt(0) + ';'), anhMon: u => '<i>' + u + '</i>',
  hsCopy: (c, n) => chep.push([n, c]), busy: () => 0, toast: t => { bao = t; }, errMsg: e => e.message, go: f => mo.push(f), scrDonMuaXem: 'XEM', poXem: 'PO1',
  api: async (t, x) => { goi.push([t, x]); if (g.hong) throw new Error('Máy chủ từ chối'); },
  hopKhung: () => { ov = {}; box = { querySelector: s => (o[s] = o[s] || { value: '', textContent: '' }) }; return { ov, box, dong: () => { g.dong = (g.dong || 0) + 1; } }; } };
vm.createContext(g);
/* Hàm định dạng thật: Codex PR 1136, số lẻ bị làm tròn cạnh nút đặt hàng. */
vm.runInContext(lay('money') + lay('kl') + MA.slice(i, j), g);
const mon = x => Object.assign({ ma: 'M1', ten: 'Bột <mẫu>', sl: 2, dvt: 'Túi', gia: 10, so_dong: 1, link: '', loai: '', anh: 'a.jpg' }, x);
const d = { name: 'PO1', ncc: 'SP', ten_ncc: 'Shopee', dat_san: { hoa_don: { ten: 'Cty Mẫu', mst: '0000000001', dia_chi: '', email: 'a@example.com' }, nhom: [
  { kho: 'Kho mẫu 1', dia_chi: '1 Đường Mẫu', nguoi_nhan: 'Người Mẫu', mon: [mon({ link: 'https://shopee.vn/a"b', loai: 'gói 1 kg', so_dong: 2 })] },
  { kho: 'Kho mẫu 2', dia_chi: '', nguoi_nhan: '', mon: [mon({ ma: 'M2' })] }] } };
(async () => {
  assert.equal(g.dsaKhoi({}), '', 'đơn thường không hiện khối');
  assert.equal(g.dsaBam(nut('data-dsahd', ''), {}), false);
  const t = g.dsaKhoi(d);
  ['Đặt hàng trên Shopee', 'Giao về Kho mẫu 1', 'gộp 2 dòng', 'Chọn phân loại: <b>gói 1 kg</b>', 'Mở sản phẩm', 'Dán link sản phẩm', 'chưa có địa chỉ của kho này', 'target="_blank" rel="noopener noreferrer"'].forEach(x => assert(t.includes(x), x));
  assert.equal(t.split('Đặt riêng một lần').length, 3);
  assert(t.includes('<b>2 Túi</b>'));
  const le = (sl, dvt) => /<b>([^<]*)<\/b> · 10 đ/.exec(g.dsaKhoi({ dat_san: { hoa_don: {}, nhom: [{ kho: 'K', mon: [mon({ sl, dvt })] }] } }))[1];
  assert.deepEqual([le(0.25, 'Kg'), le(1.5, 'Kg'), le(2500, 'Gram'), le(1200, 'Cái')], ['0,25 Kg', '1,5 Kg', '2,5 kg', '1.200 Cái']);
  assert(!/money\(m\.(sl|da_nhan|con_lai)\)/.test(MA), 'số lượng trên đơn mua phải qua kl()');
  assert(!t.includes('<mẫu>') && !t.includes('a"b'), 'chữ lạ phải được thoát');
  assert.equal(t.split('data-dsadc').length, 2, 'kho không có địa chỉ thì không có nút chép');
  assert.equal(g.dsaBam(nut('data-dsahd', ''), d), true);
  g.dsaBam(nut('data-dsadc', '0'), d);
  assert.deepEqual(chep, [['thông tin hoá đơn', 'Tên công ty: Cty Mẫu\nMã số thuế: 0000000001\nEmail nhận hoá đơn: a@example.com'], ['địa chỉ', 'Người Mẫu\n1 Đường Mẫu']]);
  assert.equal(g.dsaBam(nut('data-khac', ''), d), false, 'nút khác của màn vẫn chạy');
  /* Hộp dán link: trống thì nhắc; máy chủ lỗi thì giữ hộp và chữ đã gõ; đang gửi thì cú bấm thứ hai không gửi thêm. */
  const luu = nut('data-dsaluu', '');
  g.dsaBam(nut('data-dsalink', '1-0'), d);
  await box.onclick(luu);
  assert.equal(o['[data-dsaloi]'].textContent, 'Chưa dán link.');
  o['#dsaLink'].value = ' https://shopee.vn/x '; o['#dsaLoai'].value = 'gói'; g.hong = 1;
  await box.onclick(luu);
  assert.equal(o['[data-dsaloi]'].textContent, 'Máy chủ từ chối'); assert(!g.dong);
  g.hong = 0; goi.length = 0;
  await Promise.all([box.onclick(luu), box.onclick(luu)]);
  assert.equal(JSON.stringify(goi), JSON.stringify([['vagabond.dat_san.luu_link', { ncc: 'SP', mon: 'M2', link: 'https://shopee.vn/x', loai: 'gói' }]]));
  assert.deepEqual([g.dong, bao, mo], [1, 'Đã nhớ link.', ['XEM']]);
  console.log('dat_san_1145: đạt');
})().catch(e => { console.error(e.stack); process.exit(1); });
