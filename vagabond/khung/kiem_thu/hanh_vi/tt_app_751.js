'use strict';
/* v751 trang /tt: nút mở app ngân hàng. Chạy thật mã của trang trong node (cây DOM giả),
   chặn mạng. Codex #688: bấm "Ngân hàng khác" phải mở thêm app, không xoá danh sách. */
const assert = require('assert'), vm = require('vm'), {doc, nap} = require('./qr_474_chung'), {taiLieuGia} = require('./dom_gia');
function trang(ids) {
  const document = taiLieuGia();
  for (const id of ids) { const x = document.createElement('div'); x.setAttribute('id', id); document.body.appendChild(x); }
  const c = {document, console, URLSearchParams, location: {search: '?m=demo'}, navigator: {}, setTimeout: () => 0, setInterval: () => 0,
    clearInterval() {}, fetch() { throw Error('Mạng ngoài bị chặn'); }};
  c.window = c; nap(c);
  const scripts = [...doc('vagabond/trang/tt.html').matchAll(/<script([^>]*)>([\s\S]*?)<\/script>/g)];
  c.chay = () => { for (const s of scripts) if (!s[1]) vm.runInContext(s[2], c); };
  return c;
}
const LINK = a => 'https://dl.vietqr.io/pay?app=' + a + '&ba=000000751@mb&am=1175000&tn=CHT2612D0008';
const APP = [['mb', 'MB Bank', 1], ['icb', 'VietinBank', 1], ['vcb', 'Vietcombank', 0], ['tcb', 'Techcombank', 0]]
  .map(x => ({ma: x[0], ten: x[1], tu_dien: x[2], link: LINK(x[0])}));
(async () => {
  const c = trang(['than', 'toast']);
  const raw = c.VgbQr.chuoi({bin: '970422', stk: '000000751', tien: 1175000, noi_dung: 'CHT2612D0008'});
  const tl = {ok: 1, ma_don: 'CHT2612D0008', ten_khach: 'Chị Thử', so_tien: 1175000, tien_hang: 1175000, noi_dung_ck: 'CHT2612D0008',
    tinh_trang: 'Cho thanh toan', qr_text: raw, ngan_hang: {ten: 'MB', stk: '000000751', chu_tk: 'CONG TY KIEM'},
    app: APP.concat([{ma: 'xau', ten: 'Lạ', tu_dien: 1, link: 'https://evil.example/pay'}])};
  c.fetch = async url => { assert(url.startsWith('/api/method/vagabond.thanh_toan.xem?')); return {json: async () => ({message: tl})}; };
  c.chay(); await new Promise(r => setImmediate(r));
  const ds = () => c.document.getElementById('ttApp');
  const links = () => ds().querySelectorAll('a').map(a => String(a.getAttribute('href')).replace(/&amp;/g, '&'));
  assert.deepStrictEqual(links(), [LINK('mb'), LINK('icb')], 'Đầu tiên chỉ app tự điền, bỏ link lạ');
  const them = c.document.getElementById('ttThem');
  assert(them, 'Có nút Ngân hàng khác');
  them.onclick();
  assert(ds(), 'Bấm Ngân hàng khác không xoá danh sách app');
  assert.deepStrictEqual(links(), APP.map(a => a.link), 'Mở đủ app, kể cả app không tự điền');
  assert(!c.document.getElementById('ttThem'), 'Nút Ngân hàng khác đã bỏ đi');
  assert(!links().some(h => h.includes('evil')), 'Không hiện link ngoài dl.vietqr.io');
  console.log('TT751: nút mở app ngân hàng và Ngân hàng khác đạt');
})().catch(e => { console.error(e); process.exit(1); });
