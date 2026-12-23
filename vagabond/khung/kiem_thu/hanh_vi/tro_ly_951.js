/* v951 trợ lý sổ tay: nhãn câu AI gợi ý trong khung trợ lý và màn Câu sổ tay còn thiếu.
 * Nạp NGUYÊN app_bep.js như trang /bep, máy chủ giả trả lời theo tên hàm. Dữ liệu giả.
 *
 *   node tro_ly_951.js                          in JSON kết quả
 */
'use strict';
const fs = require('fs'), path = require('path'), vm = require('vm');
const dom = require('./dom_gia.js');
const APP = path.resolve(__dirname, '../../../public/js/app_bep.js');

{
  const qsa = dom.ElementGia.prototype.querySelectorAll;
  dom.ElementGia.prototype.querySelectorAll = function (q) {
    try { return qsa.call(this, q); } catch (e) { if (/khong hieu/.test(e.message)) return []; throw e; }
  };
}
async function nghi() { for (let i = 0; i < 60; i++) await Promise.resolve(); await new Promise(r => setImmediate(r)); }

let src = fs.readFileSync(APP, 'utf8');
const k = src.lastIndexOf('\n})();');
src = src.slice(0, k) + '\nwindow.__k = { chay: function (c) { return eval(c); } };' + src.slice(k);
const KICH = new vm.Script(src, { filename: 'app_bep.js' });

const DS = [
  { cau: 'Gộp bàn thế nào', tra_loi: 'Sổ tay chưa có mục này.', luc: '2026-12-22 09:30', loai: 'Sổ tay thiếu', ten: ['N1', 'N2'], lan: 2, da: 0 },
  { cau: 'Đổi mực in', tra_loi: 'Mở màn In ấn', luc: '2026-12-21 09:30', loai: 'AI gợi ý', ten: ['N3'], lan: 1, da: 0 },
  { cau: 'Xem lịch', tra_loi: 'Mở Lịch', luc: '2026-12-20 09:30', loai: 'Bị báo sai', ten: ['N4'], lan: 1, da: 1 }];
function khoMoi() { const m = {}; return { getItem: k => (k in m ? m[k] : null), setItem: (k, v) => { m[k] = String(v); }, removeItem: k => { delete m[k]; }, key: i => Object.keys(m)[i] || null, get length() { return Object.keys(m).length; } }; }

function appMoi(tuy) {
  tuy = tuy || {};
  const tl = dom.taiLieuGia();
  tl.addEventListener = () => {}; tl.readyState = 'loading';
  if (!tl.head) tl.head = tl.createElement('head');
  if (!tl.documentElement) tl.documentElement = tl.createElement('html');
  const vgb = tl.createElement('div'); vgb.id = 'vgb'; tl.body.appendChild(vgb);
  const goi = [];
  const g = {
    console: { log() {}, warn() {}, error() {}, info() {} }, document: tl,
    navigator: { userAgent: 'node', onLine: true },
    location: { href: 'https://app.x/bep', pathname: '/bep', hostname: 'app.x', search: '', hash: '', origin: 'https://app.x', replace() {}, reload() {} },
    history: { pushState() {}, replaceState() {}, back() {}, state: null },
    frappe: { session: { user: 'gd@vagabond.invalid' }, csrf_token: 'x' },
    localStorage: khoMoi(), sessionStorage: khoMoi(), fetch: () => new Promise(() => {}),
    setTimeout: () => 0, clearTimeout() {}, setInterval: () => 0, clearInterval() {},
    requestAnimationFrame: f => f(), matchMedia: () => ({ matches: false, addEventListener() {}, addListener() {} }),
    addEventListener() {}, removeEventListener() {}, getComputedStyle: () => ({}),
    URL, URLSearchParams, Blob, Intl, TextEncoder
  };
  g.window = g; g.self = g;
  g.__api = function (m, a) {
    goi.push({ m: m.replace('vagabond.', ''), a: a || {} });
    if (m === 'vagabond.tro_ly.hoi') return Promise.resolve({ tra_loi: 'Mở màn Lịch', nhat_ky: 'NK-1', nguon: [], loai: tuy.loai });
    if (m === 'vagabond.tro_ly.cau_thieu') {
      if (tuy.loi) return Promise.reject(new Error('mất mạng giả'));
      const kq = { ds: tuy.rong ? [] : JSON.parse(JSON.stringify(DS)), so_ngay: a.so_ngay };
      if (tuy.treo) return new Promise(ok => { g.__tha = () => ok(kq); });
      return Promise.resolve(kq);
    }
    if (m === 'vagabond.tro_ly.danh_dau_bo_sung') return Promise.resolve({ so: JSON.parse(a.ten).length });
    return Promise.resolve({});
  };
  vm.createContext(g);
  KICH.runInContext(g);
  const chay = c => g.__k.chay(c);
  chay([
    'window.VE = []; window.HC = [];',
    'frame = (function (f) { return function (t, html, opt) { window.VE.push(String(t) + "|" + String(html || "")); return f(t, html, opt); }; })(frame);',
    'toast = function () {}; busy = function () {};',
    'rawCall = function (m, a) { return window.__api(m, a); };',
    'hoiChon = function (t, mo, lc) { window.HC.push(lc.map(function (x) { return x.k; })); return Promise.resolve(window.__chon); };',
    'confirmSheet = function () { return Promise.resolve(true); };',
    'S.user = "gd@vagabond.invalid"; S.roles = ["System Manager", "Giám đốc"];'
  ].join('\n'));
  return { g, goi, chay };
}
const NO_NEN = [];
process.on('unhandledRejection', e => { NO_NEN.push(String(e && e.message)); });
function than(a) { return a.chay('document.getElementById("vgbBody")'); }
function bam(a, chon) { const b = than(a), el = b.querySelector(chon); if (!el) throw new Error('không thấy ' + chon); return b.onclick({ target: el }); }
const sach = x => x.textContent.replace(/\s+/g, ' ').trim();
const cau = a => Array.from(a.chay('document.getElementById("tltDs")').querySelectorAll('.card')).map(x => sach(x.querySelector('b')));
const chip = a => Array.from(than(a).querySelectorAll('[data-tlttt]')).map((x, i) => sach(x) + (a.chay('TLT_TT') === ['can', 'da', ''][i] ? '*' : ''));
async function moMan(tuy) { const a = appMoi(tuy); a.chay('go(scrTroLyThieu)'); await nghi(); await nghi(); return a; }

(async function () {
  const kq = {};
  kq.nhan = [];
  for (const loai of ['goi_y', 'so_tay']) {
    const a = appMoi({ loai });
    a.chay('tlGan(); tlBat(); document.getElementById("tlO").value = "xem lịch"');
    a.chay('tlGui()'); await nghi(); await nghi();
    const t = a.chay('document.getElementById("tlThan").textContent');
    if (t.indexOf('Mở màn Lịch') < 0) throw new Error('không thấy câu trả lời: ' + t);
    kq.nhan.push(t.indexOf('AI gợi ý, sổ tay chưa có mục này') >= 0);
  }
  const m = await moMan({});
  kq.dau = { chip: chip(m), cau: cau(m) };
  bam(m, '[data-tltloai="AI gợi ý"]');
  kq.loai = { chip: chip(m), cau: cau(m) };
  bam(m, '[data-tltloai=""]');
  than(m).oninput({ target: { id: 'tltTim', value: 'gop ban' } });
  kq.tim = cau(m);
  than(m).oninput({ target: { id: 'tltTim', value: 'zzz' } });
  kq.loc_rong = sach(m.chay('document.getElementById("tltDs")')).indexOf('Không có câu khớp bộ lọc') >= 0;
  than(m).oninput({ target: { id: 'tltTim', value: '' } });
  bam(m, '[data-tltda="N1"]'); await nghi();
  const g = m.goi.filter(x => x.m === 'tro_ly.danh_dau_bo_sung')[0];
  kq.danh_dau = { goi: [g.a.ten, g.a.da], cau: cau(m) };
  bam(m, '[data-tltngay="7"]'); await nghi(); await nghi();
  kq.ngay = m.goi.filter(x => x.m === 'tro_ly.cau_thieu').map(x => x.a.so_ngay);
  kq.rong = sach(than(await moMan({ rong: true }))).indexOf('chưa có câu nào sổ tay thiếu') >= 0;
  kq.loi_tai = sach(than(await moMan({ loi: true }))).indexOf('Chưa tải được danh sách: mất mạng giả') >= 0;
  const t = await moMan({ treo: true });
  t.chay('go(function manKhac() { frame("Màn khác", "<div>nội dung khác</div>"); })'); await nghi();
  t.g.__tha(); await nghi(); await nghi();
  kq.muon = sach(than(t)).indexOf('nội dung khác') >= 0;
  kq.no_nen = NO_NEN;
  console.log(JSON.stringify(kq));
})().catch(e => { console.log(JSON.stringify({ loi: String(e && e.stack || e) })); process.exit(1); });
