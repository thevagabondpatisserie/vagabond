/* v835 Khách đến từ đâu (anh Việt 16/12/2026). CHẠY THẬT:
   - đoạn ghi nguồn do máy chủ dựng (nguon_den.THE_GHI_NGUON) chạy trong vm với window,
     localStorage giả: vào /mon từ Google Shopping (srsltid) rồi bấm sang /banh vẫn giữ Google;
     vào lại từ Facebook thì đổi; quay về từ cổng thanh toán, khung xem thử không ghi.
   - docNguonDen (kho/thuan.js) đọc dấu, bỏ dấu quá 30 ngày; máy chủ phan_loai ra đúng nhãn.
   Chạy: node vagabond/khung/kiem_thu/hanh_vi/nguon_den_835.mjs */
import vm from 'node:vm';
import {spawnSync} from 'node:child_process';
import path from 'node:path';
import {fileURLToPath} from 'node:url';
import {docNguonDen, NGUON_HAN_MS} from '../../../public/web_vue/kho/thuan.js';

const GOC = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..', '..', '..', '..');
let dat = 0, hong = 0;
function ca(ten, f) {
  try { f(); dat++; console.log('  DAT   ' + ten); } catch (e) { hong++; console.log('  HONG  ' + ten + '\n        ' + e.message); }
}
const bang = (mo, a, b) => { if (JSON.stringify(a) !== JSON.stringify(b)) throw new Error(mo + ': duoc ' + JSON.stringify(a) + ', mong ' + JSON.stringify(b)); };

function py(ma, ...thamSo) {
  const r = spawnSync('python3', ['-B', '-c', ma, ...thamSo],
    {cwd: GOC, encoding: 'utf8', env: Object.assign({}, process.env, {PYTHONPATH: GOC})});
  if (r.status !== 0) throw new Error(r.stderr);
  return r.stdout;
}
const THE = py('import sys;from vagabond.nguon_den import THE_GHI_NGUON;sys.stdout.write(THE_GHI_NGUON)');
const phanLoai = d => py('import sys,json;from vagabond.nguon_den import phan_loai;sys.stdout.write(phan_loai(json.loads(sys.argv[1])))', JSON.stringify(d));

function khoGia() {
  const m = {};
  return {m, getItem: k => (k in m ? m[k] : null), setItem: (k, v) => { m[k] = String(v); }};
}
let gio = 1765000000000;
function vao(kho, href, opt = {}) {
  const js = (THE.match(/^<script>([\s\S]*)<\/script>$/) || [])[1];
  if (!js) throw new Error('không thấy thẻ script');
  const u = new URL(href);
  const win = {location: {href, search: u.search, origin: u.origin, pathname: u.pathname, hostname: u.hostname}, localStorage: kho};
  win.parent = opt.trongKhung ? {} : win;
  const g = {window: win, document: {referrer: opt.referrer || ''}, URL, URLSearchParams, JSON, Object, String,
    Date: {now: () => gio}};
  vm.createContext(g);
  vm.runInContext(js, g);
  return kho.m.vgb_nguon ? JSON.parse(kho.m.vgb_nguon) : null;
}
const WEB = 'https://thevagabondpatisserie.com';

ca('Google Shopping: vào /mon có srsltid rồi bấm Đặt bánh sang /banh vẫn giữ Google Shopping', () => {
  const k = khoGia();
  vao(k, WEB + '/mon/classic-panettone?srsltid=AfmBOoXyz', {referrer: 'https://www.google.com/'});
  vao(k, WEB + '/banh#/in-season/BASS00061', {referrer: WEB + '/mon/classic-panettone'});
  const d = docNguonDen(k.getItem('vgb_nguon'), gio + 1000);
  bang('dấu gửi đi', d, {s: 1, r: 'www.google.com'});
  bang('nhãn', phanLoai(d), 'Google Shopping');
});
ca('Không lưu giá trị srsltid, gclid: chỉ cờ có hay không', () => {
  const k = khoGia();
  const d = vao(k, WEB + '/banh?gclid=MA-BI-MAT-123&srsltid=ABC', {});
  bang('dấu', [d.g, d.s, JSON.stringify(d).includes('MA-BI-MAT')], [1, 1, false]);
  bang('nhãn', phanLoai(docNguonDen(k.getItem('vgb_nguon'), gio)), 'Google Ads');
});
ca('Google tìm kiếm thường: chỉ có trang trước là google', () => {
  const k = khoGia();
  vao(k, WEB + '/banh', {referrer: 'https://www.google.com.vn/'});
  bang('nhãn', phanLoai(docNguonDen(k.getItem('vgb_nguon'), gio)), 'Google tìm kiếm');
});
ca('Lần sau đến từ Facebook (fbclid) thì đổi nguồn; F5 trong web không xoá', () => {
  const k = khoGia();
  vao(k, WEB + '/mon/tiramittone?srsltid=x', {referrer: 'https://www.google.com/'});
  vao(k, WEB + '/banh?fbclid=IwAR0abc', {referrer: 'https://l.facebook.com/'});
  vao(k, WEB + '/banh', {});
  bang('nhãn', phanLoai(docNguonDen(k.getItem('vgb_nguon'), gio)), 'Facebook, Instagram');
});
ca('utm_source=zalo và chữ lạ trong utm bị lọc', () => {
  const k = khoGia();
  const d = vao(k, WEB + '/banh?utm_source=Zalo%3Cscript%3E&utm_medium=OA', {});
  bang('dấu', [d.us, d.um], ['zaloscript', 'oa']);
  const k2 = khoGia();
  vao(k2, WEB + '/banh?utm_source=zalo', {});
  bang('nhãn', phanLoai(docNguonDen(k2.getItem('vgb_nguon'), gio)), 'Zalo');
});
ca('Quay về từ cổng thanh toán, từ app.thevagabondpatisserie.com không ghi đè nguồn', () => {
  const k = khoGia();
  vao(k, WEB + '/mon/saigonettone?srsltid=x', {referrer: 'https://www.google.com/'});
  vao(k, WEB + '/banh/xong/abc', {referrer: 'https://mtf.onepay.vn/paygate/'});
  vao(k, WEB + '/banh', {referrer: 'https://app.thevagabondpatisserie.com/bep'});
  bang('nhãn', phanLoai(docNguonDen(k.getItem('vgb_nguon'), gio)), 'Google Shopping');
});
ca('Khung xem thử của Biên tập web không ghi', () => {
  const k = khoGia();
  bang('dấu', vao(k, WEB + '/banh?bien_tap=1&utm_source=google', {trongKhung: true}), null);
});
ca('Vào thẳng: không dấu thì {} và nhãn Vào thẳng; kho lưu bị chặn thì null và Chưa rõ', () => {
  bang('rỗng', docNguonDen('', gio), {});
  bang('nhãn rỗng', phanLoai({}), 'Vào thẳng');
  bang('bị chặn', docNguonDen(null, gio), null);
  bang('nhãn bị chặn', phanLoai(null), 'Chưa rõ');
  bang('chuỗi hỏng', docNguonDen('{hong', gio), {});
});
ca('Dấu quá 30 ngày thì bỏ (Vào thẳng)', () => {
  const k = khoGia();
  vao(k, WEB + '/banh?srsltid=x', {});
  bang('còn hạn', docNguonDen(k.getItem('vgb_nguon'), gio + NGUON_HAN_MS), {s: 1});
  bang('quá hạn', docNguonDen(k.getItem('vgb_nguon'), gio + NGUON_HAN_MS + 1), {});
});

console.log('\n' + dat + ' ca dat, ' + hong + ' ca hong');
process.exit(hong ? 1 : 0);
