/* v1332: chọn Bộ phận yêu cầu trên phiếu chỉ cho phiếu đó, không ghi vào tài khoản (khuôn chup_hinh_1073.js).
     NGUON_APP=/tmp/app_cu.js node bo_phan_phieu_1332.js */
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
async function nghi() { for (let i = 0; i < 80; i++) await Promise.resolve(); await new Promise(r => setImmediate(r)); }
let src = fs.readFileSync(APP, 'utf8');
const k = src.lastIndexOf('\n})();');
src = src.slice(0, k) + '\nwindow.__k = { chay: function (c) { return eval(c); } };' + src.slice(k);
const khoMoi = () => { const m = {}; return { getItem: x => (x in m ? m[x] : null), setItem: (x, v) => { m[x] = String(v); }, removeItem: x => { delete m[x]; }, key: i => Object.keys(m)[i] || null, get length() { return Object.keys(m).length; } }; };
const traLoi = (status, obj) => { const t = JSON.stringify(obj); return { ok: status < 300, status, text: () => Promise.resolve(t), json: () => Promise.resolve(obj) }; };
process.on('unhandledRejection', () => {});

function nap(tim) {
  const quyen = require('./du_lieu_o_1113.cjs').tinh(['Stock User'], {cham_cong: {}});
  const tl = dom.taiLieuGia(), goi = [], tin = [], kho = {};
  tl.addEventListener = () => {}; tl.readyState = 'loading';
  if (!tl.head) tl.head = tl.createElement('head');
  if (!tl.documentElement) tl.documentElement = tl.createElement('html');
  const vgb = tl.createElement('div'); vgb.id = 'vgb'; tl.body.appendChild(vgb);
  const duong = tim ? '/phieu-yeu-cau-san-xuat' : '/bep';
  const g = { console: { log() {}, warn() {}, error() {}, info() {} }, document: tl,
    navigator: { userAgent: 'node', onLine: true, clipboard: { writeText: () => Promise.resolve() } },
    location: { href: 'https://app.x' + duong + (tim || ''), pathname: duong, hostname: 'app.x', search: tim || '', hash: '', origin: 'https://app.x', replace() {}, reload() {} },
    history: { pushState() {}, replaceState() {}, back() {}, state: null }, frappe: { session: { user: 'mkt@vagabond.invalid' }, csrf_token: 'x' },
    localStorage: khoMoi(), sessionStorage: khoMoi(), setTimeout: () => 0, clearTimeout() {}, setInterval: () => 0, clearInterval() {},
    requestAnimationFrame: f => f(), matchMedia: () => ({ matches: false, addEventListener() {}, addListener() {} }),
    addEventListener() {}, removeEventListener() {}, getComputedStyle: () => ({}), URL, URLSearchParams, Blob, Intl, TextEncoder, AbortController };
  g.window = g; g.self = g; g.__tin = tin;
  g.fetch = (url, o) => {
    const m = String(url).replace(/^.*\/api\/method\//, '').split('?')[0], a = JSON.parse((o && o.body) || '{}');
    goi.push([m, a]);
    if (m === 'vagabond.nhan_su.khoi_dong') return Promise.resolve(traLoi(200, {message: {
      vai: ['Stock User'], kho: ['Quầy Thử - TV', 'Pastry - Thành phẩm - TV', 'Baker - Thành phẩm - TV'], nhom: [], cham_cong: {},
      o_trang_chu: {user: 'mkt@vagabond.invalid', ma: quyen.ma, danh_muc: {}}
    }}));
    if (m === 'frappe.client.get_list') return Promise.resolve(traLoi(200, { message: (kho.ds || {})[a.doctype] || [] }));
    if (m === 'frappe.client.get') return Promise.resolve(traLoi(200, { message: kho.mr || {} }));
    if (m === 'frappe.client.insert') return Promise.resolve(traLoi(200, { message: { name: 'GIA-MOI' } }));
    return Promise.resolve(traLoi(200, { message: kho[m] === undefined ? {} : kho[m] }));
  };
  vm.createContext(g); new vm.Script(src, { filename: 'app_bep.js' }).runInContext(g);
  const chay = c => g.__k.chay(c);
  chay('toast = function (m) { window.__tin.push(String(m)); }; S.user = "mkt@vagabond.invalid"; S.roles = ["Stock User"]; S.me.bo_phan = "Cửa hàng - TV"; S.me.full_name = "Người Thử";' +
    'S.wh = ["Quầy Thử - TV", "Pastry - Thành phẩm - TV", "Baker - Thành phẩm - TV"]; DEPTS = ["Cửa hàng - TV", "Marketing - TV"];');
  const html = () => tl.getElementById('vgbBody').innerHTML;
  const bam = async sel => { const el = tl.querySelector(sel); assert(el, 'thiếu ' + sel); el.click(); await nghi(); await nghi(); };
  return { tl, goi, tin, kho, chay, html, bam };
}

(async () => {
  const chon = async (m, ten) => {
    await m.bam('[data-a="dept"]');
    const o = m.tl.querySelectorAll('.shi').filter(x => x.textContent.includes(ten))[0];
    assert(o, 'thiếu lựa chọn ' + ten); o.click(); await nghi(); await nghi();
  };
  const ghiTk = m => m.goi.filter(x => x[0] === 'frappe.client.set_value' && x[1].doctype === 'User');
  const mo = async bp => {
    const m = nap(); m.chay('reset(scrHome)'); await nghi();
    m.chay('S.me.bo_phan = ' + JSON.stringify(bp) + '; S.me.bpNho = 0; startDraft(TYPES.Purchase); scrStep1()'); await nghi();
    return m;
  };
  let m = await mo('Cửa hàng - TV');
  await chon(m, 'Marketing');
  assert.deepEqual(m.chay('[S.draft.bo_phan, S.me.bo_phan]'), ['Marketing - TV', 'Cửa hàng - TV'], 'phiếu đổi, tài khoản giữ nguyên');
  assert.deepEqual(ghiTk(m), [], 'không ghi gì vào tài khoản');

  /* Tài khoản chưa có bộ phận: máy nhớ lần chọn gần nhất, chọn lại thì nhớ cái mới, vẫn không ghi tài khoản. */
  m = await mo('');
  await chon(m, 'Marketing'); await chon(m, 'Cửa hàng');
  assert.deepEqual(m.chay('[S.draft.bo_phan, S.me.bo_phan, localStorage.getItem("vgb_bp_" + S.user)]'), ['Cửa hàng - TV', 'Cửa hàng - TV', 'Cửa hàng - TV']);
  assert.deepEqual(ghiTk(m), []);
  console.log('DAT bo_phan_phieu_1332');
  process.exit(0);
})().catch(e => { console.error(e); process.exit(1); });
