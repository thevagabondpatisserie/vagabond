/* v1092 (Codex #1075): gõ tên hãng ở ô tìm lọc ngay trên máy.
 * Chạy NGUYÊN app_bep.js: khởi động thật, tự nạp bảng hãng sau đăng nhập, mở ô chọn mã của đơn mua
 * từ báo giá rồi gõ. Chỉ giả máy chủ ở tầng fetch; ca không tự điền bảng hãng. Dữ liệu giả.
 *   NGUON_APP=/tmp/app_khac.js node tim_theo_hang_1092.js     chạy trên bản app khác
 */
'use strict';
const fs = require('fs'), path = require('path'), vm = require('vm'), assert = require('assert');
const dom = require('./dom_gia.js');
const APP = process.env.NGUON_APP || path.resolve(__dirname, '../../../public/js/app_bep.js');
{
  const qsa = dom.ElementGia.prototype.querySelectorAll;
  dom.ElementGia.prototype.querySelectorAll = function (q) {
    try { return qsa.call(this, q); } catch (e) { if (/khong hieu/.test(e.message)) return []; throw e; }
  };
}
let src = fs.readFileSync(APP, 'utf8');
const cuoi = src.lastIndexOf('\n})();');
src = src.slice(0, cuoi) + '\nwindow.__k = { chay: function (c) { return eval(c); } };' + src.slice(cuoi);
const MA = new vm.Script(src, { filename: 'app_bep.js' });
const HANG = 'vagabond.tim_kiem.hang_theo_ma';
const MON = [{ ma: 'MON00001', ten: 'Kem sữa béo', dvt: 'Gram' }, { ma: 'MON00002', ten: 'Bột mì', dvt: 'Gram' }];
async function nghi() { for (let n = 0; n < 12; n++) { for (let i = 0; i < 80; i++) await Promise.resolve(); await new Promise(r => setImmediate(r)); } }
const khoMoi = () => { const m = {}; return { getItem: x => (x in m ? m[x] : null), setItem: (x, v) => { m[x] = String(v); }, removeItem: x => { delete m[x]; }, key: i => Object.keys(m)[i] || null, get length() { return Object.keys(m).length; } }; };
const traLoi = (status, obj) => { const t = JSON.stringify(obj); return { ok: status < 300, status, text: () => Promise.resolve(t), json: () => Promise.resolve(obj) }; };

/* Mở app tại một địa chỉ, tự khởi động như trang vừa nạp xong. */
async function mo(duong, tim, hang) {
  const tl = dom.taiLieuGia(), goi = [], hen = [];
  tl.addEventListener = () => {}; tl.readyState = 'complete';
  if (!tl.head) tl.head = tl.createElement('head');
  if (!tl.documentElement) tl.documentElement = tl.createElement('html');
  const vgb = tl.createElement('div'); vgb.id = 'vgb'; tl.body.appendChild(vgb);
  const dia = { href: 'https://app.x' + duong + tim, pathname: duong, hostname: 'app.x', search: tim, hash: '', origin: 'https://app.x', replace() {}, reload() {} };
  const g = { console: { log() {}, warn() {}, error() {}, info() {} }, document: tl, location: dia,
    navigator: { userAgent: 'node', onLine: true, clipboard: { writeText: () => Promise.resolve() } },
    history: { pushState() {}, back() {}, state: null, replaceState(s, t, u) { if (!u) return; const x = new URL(u, dia.href); dia.href = x.href; dia.pathname = x.pathname; dia.search = x.search; } },
    frappe: { session: { user: 'gd@vagabond.invalid' }, csrf_token: 'x' }, FormData: class { append() {} },
    localStorage: khoMoi(), sessionStorage: khoMoi(), setTimeout: (f, ms) => { hen.push({ f, ms }); return hen.length; }, clearTimeout() {}, setInterval: () => 0, clearInterval() {},
    requestAnimationFrame: f => f(), matchMedia: () => ({ matches: false, addEventListener() {}, addListener() {} }), scrollTo() {},
    addEventListener() {}, removeEventListener() {}, getComputedStyle: () => ({}), URL, URLSearchParams, Blob, Intl, TextEncoder, AbortController };
  g.window = g; g.self = g;
  g.fetch = url => {
    const m = String(url).replace(/^.*\/api\/method\//, '').split('?')[0];
    goi.push(m);
    if (m === 'frappe.auth.get_logged_user') return Promise.resolve(traLoi(200, { message: 'gd@vagabond.invalid' }));
    if (m === 'frappe.client.get_list') return Promise.resolve(traLoi(200, { message: [] }));
    if (m === HANG) { const x = hang.length > 1 ? hang.shift() : hang[0]; return x ? Promise.resolve(traLoi(200, { message: x })) : Promise.reject(new Error('mất mạng')); }
    if (m === 'vagabond.bao_gia_mua.tim_mon') return Promise.resolve(traLoi(200, { message: { ds: MON } }));
    return Promise.resolve(traLoi(200, { message: {} }));
  };
  vm.createContext(g); MA.runInContext(g);
  await nghi();
  /* Chạy các hẹn giờ của đúng việc nạp hãng, như đồng hồ thật tới giờ. */
  const toiGio = async ms => { const ds = hen.filter(x => x.ms === ms && /vgbNapHang/.test(String(x.f))); for (const x of ds) { hen.splice(hen.indexOf(x), 1); x.f(); } await nghi(); return ds.length; };
  return { g, tl, goi, toiGio, chay: c => g.__k.chay(c), dem: m => goi.filter(x => x === m).length };
}

process.on('unhandledRejection', () => {});
let dat = 0, hong = 0;
async function ca(ten, f) { try { await f(); dat++; console.log('  DAT   ' + ten); } catch (e) { hong++; console.log('  HONG  ' + ten + '\n   ' + String(e.stack).split('\n').slice(0, 6).join('\n   ')); } }

/* Mở ô chọn mã như người bấm, gõ chữ, trả tên các món đang hiện. */
async function goTim(m, chu) {
  await m.chay("bgmChonMa({ viet: 'Dòng báo giá', ma: '' })"); await nghi();
  const hop = m.tl.body.querySelectorAll('.sh').pop(), o = hop.querySelector('input');
  assert(o, 'có ô tìm');
  o.value = chu; o.oninput({ target: o }); await nghi();
  const ra = hop.querySelectorAll('.shi').map(x => MON[+x.getAttribute('data-i')].ma);
  hop.remove();
  return ra;
}

(async () => {
  await ca('dang nhap xong tu nap hang mot lan; go hang ra dung mon, go ten van ra', async () => {
    const m = await mo('/bep', '', [{ MON00001: 'Biển Xanh' }]);
    assert.deepEqual(await goTim(m, 'bien xanh'), [], 'chưa nạp thì chỉ tìm theo tên');
    assert.equal(await m.toiGio(2000), 1, 'hẹn nạp hãng sau đăng nhập');
    assert.equal(m.dem(HANG), 1);
    assert.deepEqual(await goTim(m, 'bien xanh'), ['MON00001']);
    assert.deepEqual(await goTim(m, 'kem bien xanh'), ['MON00001']);
    assert.deepEqual(await goTim(m, 'bot'), ['MON00002']);
    assert.deepEqual(await goTim(m, 'bot bien xanh'), []);
  });
  await ca('mat mang luc nap: tim theo ten van chay, lan thu lai duoc thi go hang ra mon', async () => {
    const m = await mo('/bep', '', [null, { MON00001: 'Biển Xanh' }]);
    await m.toiGio(2000);
    assert.deepEqual(await goTim(m, 'kem'), ['MON00001']);
    assert.equal(await m.toiGio(20000), 1, 'hẹn thử lại');
    assert.deepEqual(await goTim(m, 'bien xanh'), ['MON00001']);
    assert.equal(await m.toiGio(20000), 0, 'nạp được rồi thì thôi');
  });
  console.log(dat + ' đạt, ' + hong + ' hỏng'); process.exit(hong ? 1 : 0);
})();
