/* v794: logo app ngân hàng (bộ logo OnePay). Chạy thật mã trang đặt bánh (ngan-hang.js) và trang /tt
   (tt.html trong node, cây DOM giả, chặn mạng):
   1. mọi app có logo thì có tệp ảnh thật trong logo-nh/, không có ô ảnh vỡ;
   2. /tt và trang đặt bánh dùng CÙNG một danh sách app có logo;
   3. /tt vẽ ảnh logo cho app có logo (kể cả app mới v794 như VPBank) và chữ viết tắt cho app không có. */
import assert from 'assert';
import fs from 'fs';
import path from 'path';
import vm from 'vm';
import {createRequire} from 'module';
import * as NH from '../../../public/web_vue/trang/ngan-hang.js';
const require = createRequire(import.meta.url);
const {doc, nap} = require('./qr_474_chung');
const {taiLieuGia} = require('./dom_gia');
const GOC = path.resolve(path.dirname(new URL(import.meta.url).pathname), '../../../..');
const THU_MUC = path.join(GOC, 'vagabond/public/web_vue/banh/logo-nh');

for (const ma of NH.CO_LOGO) {
  assert(NH.APP.some(a => a.ma === ma), 'Logo ' + ma + ' không ứng với app nào');
  const tep = path.join(THU_MUC, ma + '.webp');
  assert(fs.existsSync(tep), 'Thiếu tệp logo ' + ma);
  const b = fs.readFileSync(tep);
  assert(b.slice(0, 4).toString() === 'RIFF' && b.slice(8, 12).toString() === 'WEBP', 'Tệp ' + ma + ' không phải ảnh webp');
  assert.strictEqual(NH.LOGO(ma), '/assets/vagabond/web_vue/banh/logo-nh/' + ma + '.webp');
}
for (const f of fs.readdirSync(THU_MUC)) assert(NH.CO_LOGO.includes(f.replace(/\.webp$/, '')), 'Tệp logo thừa: ' + f);
for (const ma of ['vpb', 'hdb', 'ocb', 'vba', 'shb', 'vib-2']) assert(NH.LOGO(ma), 'App ' + ma + ' phải có logo từ v794');
for (const a of NH.APP) assert(NH.LOGO(a.ma), 'v1082: app ' + a.ten + ' phải có logo');
assert.strictEqual(NH.LOGO('khong-co'), '', 'Mã lạ không có logo');
assert.strictEqual(NH.VIET_TAT('CAKE'), 'CA');
assert.strictEqual(NH.VIET_TAT('Co-opBank'), 'CO');

/* /tt chạy thật trong node */
const document = taiLieuGia();
for (const id of ['than', 'toast']) { const x = document.createElement('div'); x.setAttribute('id', id); document.body.appendChild(x); }
const c = {document, console, URLSearchParams, location: {search: '?m=demo'}, navigator: {}, setTimeout: () => 0, setInterval: () => 0, clearInterval() {}};
c.window = c; nap(c);
const html = doc('vagabond/trang/tt.html');
const LINK = a => 'https://dl.vietqr.io/pay?app=' + a + '&ba=000000794@mb&am=250000&tn=CHT2612D0794';
const APP = [['mb', 'MB Bank', 1], ['vpb', 'VPBank', 0], ['hdb', 'HDBank', 0], ['cake', 'CAKE', 0], ['la-moi', 'Lạ Mới', 0]].map(x => ({ma: x[0], ten: x[1], tu_dien: x[2], link: LINK(x[0])}));
c.fetch = async () => ({json: async () => ({message: {ok: 1, ma_don: 'CHT2612D0794', ten_khach: 'Chị Thử', so_tien: 250000, tien_hang: 250000,
  noi_dung_ck: 'CHT2612D0794', tinh_trang: 'Cho thanh toan', qr_text: c.VgbQr.chuoi({bin: '970422', stk: '000000794', tien: 250000, noi_dung: 'CHT2612D0794'}),
  ngan_hang: {ten: 'MB', stk: '000000794', chu_tk: 'CONG TY KIEM'}, app: APP}})});
for (const s of html.matchAll(/<script([^>]*)>([\s\S]*?)<\/script>/g)) if (!s[1]) vm.runInContext(s[2], c);
await new Promise(r => setImmediate(r));
c.document.getElementById('ttThem').onclick();
const the = c.document.getElementById('ttApp').innerHTML;
const khoi = ma => the.split('<a ').find(x => x.includes('app=' + ma + '&')) || '';
for (const ma of ['mb', 'vpb', 'hdb', 'cake']) assert(khoi(ma).includes('logo-nh/' + ma + '.webp'), '/tt phải vẽ logo ' + ma);
assert(!khoi('la-moi').includes('logo-nh/') && />Lạ<\/i>/.test(khoi('la-moi')), '/tt: app chưa có logo hiện chữ viết tắt');
const khop = html.match(/var LOGO = \{([^}]*)\}/);
assert(khop, 'Không đọc được bảng LOGO của tt.html');
const maTt = [...khop[1].matchAll(/'?([a-z0-9-]+)'?\s*:\s*1/g)].map(m => m[1]).sort();
assert.deepStrictEqual(maTt, [...NH.CO_LOGO].sort(), 'tt.html và ngan-hang.js phải cùng danh sách app có logo');
console.log('LOGO794: ' + NH.CO_LOGO.length + ' app có logo, /tt vẽ đúng logo và chữ viết tắt');
