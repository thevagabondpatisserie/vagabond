/* v947: màn Chi phí Meta tháng, chạy THẬT cả app_bep.js trong node (khuôn meta_tru_the_890.js).
 * Dữ liệu giả. In JSON; ca Python thu_chi_phi_meta_674.py chốt.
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

function appMoi(may) {
  const tl = dom.taiLieuGia();
  tl.addEventListener = () => {}; tl.readyState = 'loading';
  if (!tl.head) tl.head = tl.createElement('head');
  if (!tl.documentElement) tl.documentElement = tl.createElement('html');
  const vgb = tl.createElement('div'); vgb.id = 'vgb'; tl.body.appendChild(vgb);
  const kho = () => { const x = {}; return { getItem: k => (k in x ? x[k] : null), setItem: (k, v) => { x[k] = String(v); }, removeItem: k => { delete x[k]; }, key: i => Object.keys(x)[i] || null, get length() { return Object.keys(x).length; } }; };
  const g = {
    console: { log() {}, warn() {}, error() {}, info() {} }, document: tl,
    navigator: { userAgent: 'node', onLine: true },
    location: { href: 'https://app.x/bep', pathname: '/bep', hostname: 'app.x', search: '', hash: '', origin: 'https://app.x', replace() {}, reload() {} },
    history: { pushState() {}, replaceState() {}, back() {}, state: null },
    frappe: { session: { user: 'mkt@vagabond.invalid' }, csrf_token: 'x' },
    localStorage: kho(), sessionStorage: kho(), fetch: () => new Promise(() => {}),
    setTimeout: () => 0, clearTimeout() {}, setInterval: () => 0, clearInterval() {},
    requestAnimationFrame: f => f(), matchMedia: () => ({ matches: false, addEventListener() {}, addListener() {} }),
    addEventListener() {}, removeEventListener() {}, getComputedStyle: () => ({}),
    URL, URLSearchParams, Blob, Intl, TextEncoder, TextDecoder, atob: x => Buffer.from(String(x), 'base64').toString('binary')
  };
  g.window = g; g.self = g;
  g.__bao = []; g.__dapChon = []; g.__dapChu = []; g.__dapCo = []; g.__hoi = [];
  g.__api = (fn, a) => may.goiHam(fn, a);
  vm.createContext(g);
  KICH.runInContext(g);
  const chay = c => g.__k.chay(c);
  chay('rawCall = function (m, a) { return window.__api(m, a); }; S.user = "mkt@vagabond.invalid"; S.roles = ["Employee"];' +
    'toast = function (c) { window.__bao.push(String(c)); }; baoTin = function (c) { window.__bao.push(String(c)); };' +
    'hoiChon = function (t, m, ds) { window.__hoi.push({ t: t, ds: (ds || []).map(function (x) { return x.k; }) }); return Promise.resolve(window.__dapChon.shift() || null); };' +
    'xacNhan = function (t) { window.__hoi.push({ t: t }); return Promise.resolve(window.__dapCo.length ? window.__dapCo.shift() : true); };' +
    'hoiChu = function (t) { window.__hoi.push({ t: t }); return Promise.resolve(window.__dapChu.shift() || null); };');
  const tim = q => tl.body.querySelector(q);
  return {
    g, tl, chay, tim,
    bam: async q => { const el = tim(q); if (!el) throw new Error('không thấy ' + q); el.click(); await nghi(); await nghi(); },
    go: async (q, v) => { const el = tim(q); if (!el) throw new Error('không thấy ' + q); el.value = v; el.dispatchEvent(dom.suKien('input', {}, el)); await nghi(); },
    mo: async c => { chay(c); await nghi(); await nghi(); }
  };
}


function thang(them, dong) {
  return Object.assign({ ky: '2026-11', trang_thai: 'Chưa đủ chứng từ', da_tieu: { VND: 5600000 }, da_tru: 5700000, da_ghi_so: 0, thieu: [], cho_ky_sau: [], chan_lap: '',
    giao_dich: [], chung_tu_khac: [], duoc_lap: 1, duoc_ghi: 1, but_toan: { trang_thai: 'Chưa lập', journal_entry: '', dong: dong || [{ account: '6417 - GIA', debit: 700000, credit: 0 }, { account: '1121 - GIA', debit: 0, credit: 700000 }] } }, them);
}
async function ca(d, bam) {
  const goi = [];
  const a = appMoi({ goiHam: function (m, x) { if (m === 'vagabond.chi_phi_meta.lap') { goi.push(JSON.parse(JSON.stringify(x))); return Promise.resolve({ journal_entry: 'JE-GIA' }); } return Promise.resolve(m === 'vagabond.chi_phi_meta.chi_tiet_thang' ? d : {}); } });
  await a.mo('scrDsMetaThang("2026-11")');
  const kq = { nut: !!a.tim('#dsmLap'), chu: String(a.tl.body.innerHTML) };
  if (bam) await a.bam('#dsmLap');
  kq.goi = goi;
  return kq;
}
(async function () {
  console.log(JSON.stringify({
    du: await ca(thang({ trang_thai: 'Lệch', cho_ky_sau: [['2026-12-01', '2026-12-10']] }), true),
    mb: await ca(thang({ thieu: [['2026-11-30', '2026-11-30']] })),
    chan: await ca(thang({ thieu: [['2026-11-30', '2026-11-30']], chan_lap: 'Còn 1 dòng chờ kế toán chọn. Chọn xong rồi bấm lại.' }))
  }));
})().catch(function (e) { console.error(e); process.exit(1); });
