/* v1066 Báo cáo BC20 Bộ hồ sơ chứng từ: nạp NGUYÊN app_bep.js như trang /bep (khuôn nhan_du_1053.js),
 * bấm dòng báo cáo thật, đọc kỳ gửi máy chủ và các nút tải. Dữ liệu giả. In JSON; thu_bo_ho_so_1066.py chốt.
 *
 *   node bo_ho_so_1066.js
 */
'use strict';
const fs = require('fs'), path = require('path'), vm = require('vm');
const dom = require('./dom_gia.js');
const APP = process.env.NGUON_APP || path.resolve(__dirname, '../../../public/js/app_bep.js');

{
  const qsa = dom.ElementGia.prototype.querySelectorAll;
  dom.ElementGia.prototype.querySelectorAll = function (q) {
    try { return qsa.call(this, q); } catch (e) { if (/khong hieu/.test(e.message)) return []; throw e; }
  };
}
async function nghi() { for (let i = 0; i < 80; i++) await Promise.resolve(); await new Promise(r => setImmediate(r)); }

let src = fs.readFileSync(APP, 'utf8');
const k = src.lastIndexOf('\n})();');
src = src.slice(0, k) + '\nwindow.__k = { chay: function (c) { return eval(c); } };' + src.slice(k);
const KICH = new vm.Script(src, { filename: 'app_bep.js' });

function appMoi(may, ls0) {
  const tl = dom.taiLieuGia();
  tl.addEventListener = () => {}; tl.readyState = 'loading';
  if (!tl.head) tl.head = tl.createElement('head');
  if (!tl.documentElement) tl.documentElement = tl.createElement('html');
  const vgb = tl.createElement('div'); vgb.id = 'vgb'; tl.body.appendChild(vgb);
  const m = Object.assign({}, ls0 || {});
  const kho = () => { const x = {}; return { getItem: k => (k in x ? x[k] : null), setItem: (k, v) => { x[k] = String(v); }, removeItem: k => { delete x[k]; }, key: i => Object.keys(x)[i] || null, get length() { return Object.keys(x).length; } }; };
  const ls = { getItem: k => (k in m ? m[k] : null), setItem: (k, v) => { m[k] = String(v); }, removeItem: k => { delete m[k]; }, key: i => Object.keys(m)[i] || null, get length() { return Object.keys(m).length; } };
  const g = {
    console: { log() {}, warn() {}, error() {}, info() {} }, document: tl,
    navigator: { userAgent: 'node', onLine: true },
    location: { href: 'https://app.x/bep', pathname: '/bep', hostname: 'app.x', search: '', hash: '', origin: 'https://app.x', replace() {}, reload() {} },
    history: { pushState() {}, replaceState() {}, back() {}, state: null },
    frappe: { session: { user: 'kho@vagabond.invalid' }, csrf_token: 'x' },
    localStorage: ls, sessionStorage: kho(), fetch: () => new Promise(() => {}),
    setTimeout: () => 0, clearTimeout() {}, setInterval: () => 0, clearInterval() {},
    requestAnimationFrame: f => f(), matchMedia: () => ({ matches: false, addEventListener() {}, addListener() {} }),
    addEventListener() {}, removeEventListener() {}, getComputedStyle: () => ({}),
    URL, URLSearchParams, Blob, Intl, TextEncoder
  };
  g.window = g; g.self = g;
  g.__bao = [];
  g.__api = (fn, a) => may.goiHam(fn, a);
  vm.createContext(g);
  KICH.runInContext(g);
  const chay = c => g.__k.chay(c);
  chay('rawCall = function (m, a) { return window.__api(m, a); }; S.user = "kho@vagabond.invalid"; S.roles = ["System Manager"];' +
    'toast = function (c) { window.__bao.push(String(c)); };' +
    'confirmSheet = function () { return Promise.resolve(true); }; chonSheet = function () { return Promise.resolve(true); };');
  const tim = q => tl.body.querySelector(q);
  return {
    g, chay, tim,
    bam: async q => { const el = typeof q === 'string' ? tim(q) : q; if (!el) throw new Error('không thấy ' + q); el.click(); await nghi(); },
    chu: () => String(tl.body.innerHTML),
    bao: () => g.__bao.slice()
  };
}

const COT = [{ k: 'ma', nhan: 'Mã chứng từ', kieu: 'chu' }];
const PHAN = [['mua-hang', 1, 'Mua hàng, phần 1/2'], ['mua-hang', 2, 'Mua hàng, phần 2/2'], ['thanh-toan', 1, 'Thanh toán']]
  .map(x => ({ nhom: x[0], so: x[1], ten: x[2], so_tep: 3, mb: 1.5, dau: 'abc' }));
async function mo(ma) {
  const goi = [];
  const a = appMoi({ goiHam: (m, ts) => {
    goi.push([m, ts || {}]);
    if (m === 'vagabond.bao_cao.danh_sach') return Promise.resolve({ nhan_ky: 'x', tong_doanh_thu: 0, so_hoa_don: 0, binh_quan: 0, diem_ban: [], bao_cao: [
      { ma: 'BC01', ten: 'Doanh thu', ic: 'x', mo: 'x', nhom: 'Bán hàng', ky: '' }, { ma: 'BC20', ten: 'Bộ hồ sơ chứng từ', ic: 'x', mo: 'x', nhom: 'Kế toán', ky: 'thang' }] });
    if (m === 'vagabond.bao_cao.chay') return Promise.resolve({ ma: ts.ma, ten: 'x', ic: 'x', mo: 'x', nhan_ky: 'Tháng 12/2026', tu: '2026-12-01', den: '2026-12-31', khong_loc: 1, cot: COT, dong: [{ ma: 'DMH-GIA' }], cong: {},
      bo_tep: ts.ma === 'BC20' ? PHAN : [] });
    return Promise.resolve([]);
  } });
  a.chay('scrBaoCao()'); await nghi(); await nghi();
  await a.bam('[data-bcmo="' + ma + '"]'); await nghi();
  const c = goi.filter(x => x[0] === 'vagabond.bao_cao.chay').pop();
  return { ts: c && c[1], chu: a.chu(), nut: (a.chu().match(/href="[^"]*bo_ho_so\.tai[^"]*"/g) || []).map(x => x.slice(6, -1).replace(/&amp;/g, '&')) };
}
(async () => {
  const x = await mo('BC20'), y = await mo('BC01');
  console.log(JSON.stringify({ ma: x.ts.ma, ky: x.ts.ky, nut: x.nut, chu: x.chu, khac_ky: y.ts.ky, khac_nut: y.nut.length }));
  process.exit(0);
})().catch(e => { console.error(e); process.exit(1); });
