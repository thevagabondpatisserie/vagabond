/* v1154: màn Hồ sơ thanh toán chọn tài khoản chi (ví dụ thấu chi). Chạy nguyên app_bep.js,
 * máy chủ giả, dữ liệu giả; khung nạp app như may_lam_thay_1035.js. */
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
async function nghi() { for (let n = 0; n < 12; n++) { for (let i = 0; i < 80; i++) await Promise.resolve(); await new Promise(r => setImmediate(r)); } }
const khoMoi = () => { const m = {}; return { getItem: x => (x in m ? m[x] : null), setItem: (x, v) => { m[x] = String(v); }, removeItem: x => { delete m[x]; }, key: i => Object.keys(m)[i] || null, get length() { return Object.keys(m).length; } }; };
const traLoi = (status, obj) => { const t = JSON.stringify(obj); return { ok: status < 300, status, text: () => Promise.resolve(t), json: () => Promise.resolve(obj) }; };

/* Mở app tại một địa chỉ, tự khởi động như trang vừa nạp xong. */
async function mo(duong, tim, dinh) {
  const tl = dom.taiLieuGia(), goi = [], than = [];
  tl.addEventListener = () => {}; tl.readyState = 'complete';
  if (!tl.head) tl.head = tl.createElement('head');
  if (!tl.documentElement) tl.documentElement = tl.createElement('html');
  const vgb = tl.createElement('div'); vgb.id = 'vgb'; tl.body.appendChild(vgb);
  const taoCu = tl.createElement.bind(tl);
  tl.createElement = ten => {
    const el = taoCu(ten);
    if (ten === 'input') el.click = () => { if (el.type === 'file') { el.files = [{ size: 10, name: 'unc.jpg' }]; el.onchange(); } };
    return el;
  };
  const dia = { href: 'https://app.x' + duong + tim, pathname: duong, hostname: 'app.x', search: tim, hash: '', origin: 'https://app.x', replace() {}, reload() {} };
  const g = { console: { log() {}, warn() {}, error() {}, info() {} }, document: tl, location: dia,
    navigator: { userAgent: 'node', onLine: true, clipboard: { writeText: () => Promise.resolve() } },
    history: { pushState() {}, back() {}, state: null, replaceState(s, t, u) { if (!u) return; const x = new URL(u, dia.href); dia.href = x.href; dia.pathname = x.pathname; dia.search = x.search; } },
    frappe: { session: { user: 'gd@vagabond.invalid' }, csrf_token: 'x' }, FormData: class { append() {} },
    localStorage: khoMoi(), sessionStorage: khoMoi(), setTimeout: () => 0, clearTimeout() {}, setInterval: () => 0, clearInterval() {},
    requestAnimationFrame: f => f(), matchMedia: () => ({ matches: false, addEventListener() {}, addListener() {} }), scrollTo() {},
    addEventListener() {}, removeEventListener() {}, getComputedStyle: () => ({}), URL, URLSearchParams, Blob, Intl, TextEncoder, AbortController };
  g.window = g; g.self = g;
  g.fetch = (url, o) => {
    const m = String(url).replace(/^.*\/api\/method\//, '').split('?')[0];
    goi.push(m); than.push([m, o && o.body]);
    if (m === 'frappe.auth.get_logged_user') return Promise.resolve(traLoi(200, { message: 'gd@vagabond.invalid' }));
    if (m === 'frappe.client.get_list') return Promise.resolve(traLoi(200, { message: [] }));
    if (m === 'upload_file') return Promise.resolve(traLoi(200, { message: { name: 'TEP-GIA', file_name: 'unc.jpg', file_url: '/private/files/unc.jpg' } }));
    if (dinh[m]) return Promise.resolve(traLoi(200, { message: dinh[m] }));
    if (m === 'vagabond.ra_app.ds') return Promise.resolve(traLoi(200, { message: { rows: [], tong: 0, moi_luot: 5 } }));
    return Promise.resolve(traLoi(200, { message: {} }));
  };
  vm.createContext(g); MA.runInContext(g);
  await nghi();
  return { g, tl, goi, than, dia, chay: c => g.__k.chay(c), dem: m => goi.filter(x => x === m).length };
}

process.on('unhandledRejection', () => {});
let dat = 0, hong = 0;
async function ca(ten, f) { try { await f(); dat++; console.log('  DAT   ' + ten); } catch (e) { hong++; console.log('  HONG  ' + ten + '\n   ' + String(e.stack).split('\n').slice(0, 6).join('\n   ')); } }

const CHON = 'vagabond.ho_so_tt.chon_tk_chi', DS = 'vagabond.ho_so_tt.ds_tk_chi';
const TK = [{ ma: 'TK-CHINH', ten: 'Chính', ngan_hang: 'MB', so_tk: '0000001111', tk_so_cai: '11211' }, { ma: 'TK-THAUCHI', ten: 'Thấu chi', ngan_hang: 'MB', so_tk: '0000002222', tk_so_cai: '11213' }];

(async () => {
  const bam = async (chon, tk) => {
    const m = await mo('/bep', '', { [DS]: { tk: tk }, [CHON]: { ok: 1 } }), nhat = [];
    m.g.__nhat = nhat; m.g.__chon = chon;
    m.chay('toast = function (x) { window.__nhat.push("toast:" + x); }; baoTin = function (x) { window.__nhat.push("bao:" + x); }; scrHoSoTTView = function (x) { window.__nhat.push("hs:" + x); }; hoiChon = function (a, b, ds, dang) { window.__hoi = { ds: ds, dang: dang }; return Promise.resolve(window.__chon); };');
    await m.chay("hsHanh('chontkchi', { ma: 'APP-GIA', nguon_chi: { ma: 'TK-CHINH' } })"); await nghi();
    m.nhat = nhat; return m;
  };
  await ca('chon thau chi: goi dung cua mot lan, dung ma, roi ve lai ho so', async () => {
    const m = await bam('TK-THAUCHI', TK);
    assert.equal(m.dem(CHON), 1);
    const than = String(m.than.filter(x => x[0] === CHON)[0][1]);
    assert.ok(than.includes('TK-THAUCHI') && than.includes('APP-GIA'), than);
    assert.equal(m.g.__hoi.dang, 'TK-CHINH', 'tài khoản đang dùng được đánh dấu');
    assert.ok(/2222/.test(m.g.__hoi.ds[1].nhan) && !/000000/.test(m.g.__hoi.ds[1].nhan), 'chỉ hiện 4 số cuối');
    assert.ok(m.nhat.includes('hs:APP-GIA'), m.nhat.join('|'));
  });
  await ca('bam Thoi: khong ghi gi', async () => { assert.equal((await bam(null, TK)).dem(CHON), 0); });
  await ca('chua khai tai khoan: bao viec can lam, khong ghi', async () => {
    const m = await bam('TK-THAUCHI', []);
    assert.equal(m.dem(CHON), 0); assert.ok(/Kế toán khai/.test(m.nhat.join('|')));
  });
  await ca('khoi Tien di tu: nut chi khi doi duoc, khong co nguon thi khong ve', async () => {
    const m = await mo('/bep', '', {});
    const ve = n => { m.g.__n = n; return m.chay('hsKhoiNguonChi({ nguon_chi: window.__n })'); };
    const n = { ma: 'TK-CHINH', ten: 'Chính', ngan_hang: 'MB', so_tk: '0000001111', mac_dinh: 1, doi_duoc: 1 };
    assert.ok(/chontkchi/.test(ve(n)) && /mặc định/.test(ve(n)));
    const xem = ve(Object.assign({}, n, { doi_duoc: 0, mac_dinh: 0 }));
    assert.ok(!/chontkchi/.test(xem) && !/mặc định/.test(xem) && /1111/.test(xem));
    assert.equal(ve(null), '');
  });
  console.log(dat + ' dat, ' + hong + ' hong'); process.exit(hong ? 1 : 0);
})();
