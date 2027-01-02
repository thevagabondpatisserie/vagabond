/* v1271 số ở góc biểu tượng app và logo theo dịp: chạy NGUYÊN app_bep.js và NGUYÊN www/sw.js, máy chủ giả, dữ liệu giả.
 *   node vagabond/khung/kiem_thu/hanh_vi/so_goc_logo_dip_1271.js */
'use strict';
const fs = require('fs'), path = require('path'), vm = require('vm');
const dom = require('./dom_gia.js');
const GOC = path.resolve(__dirname, '../../..');
{
  const qsa = dom.ElementGia.prototype.querySelectorAll;
  dom.ElementGia.prototype.querySelectorAll = function (q) { try { return qsa.call(this, q); } catch (e) { if (/khong hieu/.test(e.message)) return []; throw e; } };
}
async function nghi() { for (let v = 0; v < 4; v++) { for (let i = 0; i < 60; i++) await Promise.resolve(); await new Promise(r => setImmediate(r)); } }
let src = fs.readFileSync(process.env.NGUON_APP || path.join(GOC, 'public/js/app_bep.js'), 'utf8');
const cuoi = src.lastIndexOf('\n})();');
src = src.slice(0, cuoi) + '\nwindow.__k = { chay: function (c) { return eval(c); } };' + src.slice(cuoi);
const KICH = new vm.Script(src, { filename: 'app_bep.js' });
const SW = fs.readFileSync(process.env.NGUON_SW || path.join(GOC, 'www/sw.js'), 'utf8');
function kho() { const m = {}; return { getItem: k => (k in m ? m[k] : null), setItem: (k, v) => { m[k] = String(v); }, removeItem: k => { delete m[k]; } }; }

function moApp(o) {
  o = o || {};
  const tl = dom.taiLieuGia(), goi = [], so = [], nghe = {};
  tl.addEventListener = (t, f) => { (nghe[t] = nghe[t] || []).push(f); }; tl.readyState = 'loading'; tl.visibilityState = 'visible';
  if (!tl.head) tl.head = tl.createElement('head');
  if (!tl.documentElement) tl.documentElement = tl.createElement('html');
  const vgb = tl.createElement('div'); vgb.id = 'vgb'; tl.body.appendChild(vgb);
  if (o.dip != null) {
    const m = { getAttribute: k => ({ content: o.dip, 'data-ten': 'Tết <b>' })[k] }, goc = tl.querySelector;
    tl.querySelector = function (q) { return q === 'meta[name="vgb-dip"]' ? m : goc.call(tl, q); };
  }
  const nav = { userAgent: 'node', onLine: true, serviceWorker: { register: () => Promise.resolve(), addEventListener() {}, ready: new Promise(() => {}) } };
  if (o.co !== 0) {
    nav.setAppBadge = n => { so.push(n); return o.hong ? Promise.reject(new Error('chặn')) : Promise.resolve(); };
    nav.clearAppBadge = () => { so.push(0); return Promise.resolve(); };
  }
  const g = {
    console: { log() {}, warn() {}, error() {}, info() {} }, document: tl, navigator: nav, screen: { width: 390, height: 844 },
    location: { pathname: '/bep', hostname: 'app.x', search: '', hash: '', origin: 'https://app.x', href: 'https://app.x/bep', replace() {}, reload() {} },
    history: { pushState() {}, replaceState() {}, back() {}, state: null }, frappe: { session: { user: 'nv@vagabond.invalid' }, csrf_token: 'x' },
    localStorage: kho(), sessionStorage: kho(), fetch: () => Promise.resolve({ ok: true, json: () => ({}) }),
    setTimeout: () => 0, clearTimeout() {}, setInterval: () => 0, clearInterval() {},
    requestAnimationFrame: f => f(), matchMedia: () => ({ matches: false, addEventListener() {}, addListener() {} }),
    addEventListener() {}, removeEventListener() {}, getComputedStyle: () => ({}), URL, URLSearchParams, Blob, Intl, TextEncoder
  };
  g.window = g; g.self = g;
  const may = { dem: { viec: 3, tin: 2, tong: 5 } };
  g.__api = m => {
    goi.push(m);
    if (m === 'vagabond.chuong.dem') return may.dem ? Promise.resolve(may.dem) : Promise.reject(new Error('mất mạng'));
    if (m === 'vagabond.chuong.thong_bao') return Promise.resolve({ ds: [], co_phong_ban: 1, so_ngay: 14, moc_moi: '' });
    return Promise.resolve(/get_list|danh_ba/.test(m) ? [] : {});
  };
  vm.createContext(g); KICH.runInContext(g);
  const chay = c => g.__k.chay(c);
  chay('rawCall = function (m, a) { return window.__api(m, a); }; toast = function () {}; S.user = "nv@vagabond.invalid"; S.roles = [];');
  return { tl, g, chay, goi, so, may, dem: () => goi.filter(x => x === 'vagabond.chuong.dem').length,
    hien: async v => { tl.visibilityState = v; (nghe.visibilitychange || []).forEach(f => f()); await nghi(); } };
}

/* Service worker thật. o: { co, tra(): lời đáp của fetch, tb: số thông báo chưa mở, hen: chạy hẹn giờ ngay } */
function sw(o) {
  const nghe = {}, kq = { hien: [], so: [], goi: [], tt: [] };
  const self = { addEventListener: (t, f) => { nghe[t] = f; }, skipWaiting() {}, clients: { claim() {} }, navigator: {},
    registration: { showNotification: t => { kq.hien.push(t); kq.tt.push('hiện'); return Promise.resolve(); }, getNotifications: () => Promise.resolve(new Array(o.tb == null ? 1 : o.tb).fill({})) } };
  if (o.co !== 0) self.navigator.setAppBadge = n => { kq.so.push(n); kq.tt.push('số'); return o.hong ? Promise.reject(new Error('x')) : Promise.resolve(); };
  vm.runInNewContext(SW, { self, URL, setTimeout: f => { if (o.hen) setImmediate(f); return 0; }, fetch: (u, t) => { kq.goi.push([u, t.credentials]); return o.tra(); } });
  kq.ban = async () => { let p; nghe.push({ data: { json: () => ({ tieu_de: 'Tin mới', than: 'x' }) }, waitUntil: x => { p = x; } }); await p; };
  return kq;
}
let dat = 0, hong = 0;
async function ca(ten, f) { try { await f(); dat++; } catch (e) { hong++; console.log('HONG ' + ten + '\n  ' + (e && e.stack || e)); } }
function bang(t, a, b) { if (JSON.stringify(a) !== JSON.stringify(b)) throw new Error(t + ': duoc ' + JSON.stringify(a) + ', mong ' + JSON.stringify(b)); }
const DAP = n => () => Promise.resolve({ ok: true, json: () => Promise.resolve({ message: { tong: n } }) });

(async function () {
  await ca('app hỏi số chuông xong thì góc biểu tượng cùng con số; hết việc thì xoá', async function () {
    const m = moApp(); await m.chay('vgbChuongHoi(true)'); bang('đặt', m.so, [5]);
    m.may.dem = { viec: 0, tin: 0, tong: 0 }; await m.chay('vgbChuongHoi(true)'); bang('xoá', m.so, [5, 0]);
  });
  await ca('mở màn Chuông là đã đọc tin: góc còn đúng số việc', async function () {
    const m = moApp(); await m.chay('scrChuong()'); await nghi(); bang('còn việc', m.so.slice(-1), [3]);
  });
  await ca('mở màn Chuông mà không đếm được thì không xoá số đang hiện', async function () {
    const m = moApp(); m.may.dem = null; await m.chay('scrChuong()'); await nghi(); bang('không đụng', m.so, []);
  });
  await ca('quay lại app: quá một phút mới hỏi lại; vừa hỏi xong, đang ẩn, chưa đăng nhập, máy không có lệnh thì không hỏi', async function () {
    const m = moApp(); await m.hien('visible'); bang('lần đầu', [m.dem(), m.so], [1, [5]]);
    await m.hien('visible'); bang('vừa hỏi', m.dem(), 1);
    m.chay('CH_SO.luc = Date.now() - 61000'); await m.hien('hidden'); bang('ẩn', m.dem(), 1);
    m.may.dem = null; await m.hien('visible'); bang('hỏi hỏng: giữ số cũ', [m.dem(), m.so], [2, [5]]);
    m.chay('S.user = "Guest"'); await m.hien('visible'); bang('khách', m.dem(), 2);
    const k = moApp({ co: 0 }); await k.hien('visible'); bang('Android', k.dem(), 0);
    await k.chay('vgbChuongHoi(true)');
  });
  await ca('máy từ chối đặt số thì chuông vẫn trả số bình thường', async function () {
    const m = moApp({ hong: 1 }); bang('chuông', (await m.chay('vgbChuongHoi(true)')).tong, 5); await nghi();
  });
  await ca('đăng xuất thì xoá số', async function () {
    const m = moApp(); m.chay('confirmSheet = function () { return Promise.resolve(true); }; hardNav = function () {}; busy = function () {}');
    await m.chay('scrAccount()'); await nghi(); m.so.length = 0;
    await m.tl.getElementById('acOut').onclick(); bang('xoá', m.so, [0]);
  });
  await ca('tin đẩy lúc app đóng: hiện thông báo trước, rồi đặt số lớn hơn giữa chuông và thông báo chưa mở', async function () {
    let s = sw({ tra: DAP(7), tb: 2 }); await s.ban();
    bang('chuông lớn hơn', [s.tt, s.so, s.goi], [['hiện', 'số'], [7], [['/api/method/vagabond.chuong.dem', 'same-origin']]]);
    s = sw({ tra: DAP(1), tb: 4 }); await s.ban(); bang('thông báo nhiều hơn', s.so, [4]);
    s = sw({ tra: DAP(0), tb: 0 }); await s.ban(); bang('vừa có tin thì ít nhất 1', s.so, [1]);
  });
  await ca('hết phiên, mất mạng, trả rác hay chờ quá lâu: vẫn hiện thông báo, số theo thông báo chưa mở', async function () {
    for (const [ten, tra, hen] of [['hết phiên', () => Promise.resolve({ ok: false })], ['mất mạng', () => Promise.reject(new Error('x'))],
      ['rác', () => Promise.resolve({ ok: true, json: () => Promise.reject(new Error('html')) })], ['treo', () => new Promise(() => {}), 1]]) {
      const s = sw({ tra, tb: 3, hen }); await s.ban(); bang(ten, [s.hien, s.so], [['Tin mới'], [3]]);
    }
  });
  await ca('Android không có lệnh: không hỏi máy chủ; máy từ chối đặt số: không báo hỏng', async function () {
    const s = sw({ co: 0, tra: DAP(7) }); await s.ban(); bang('Android', [s.hien, s.goi], [['Tin mới'], []]);
    const t = sw({ hong: 1, tra: DAP(7) }); await t.ban(); bang('từ chối', t.hien, ['Tin mới']);
  });
  await ca('hình dịp: có khai mới vẽ, tên được làm sạch, mã lạ thì bỏ; Trang chủ vẫn còn ô tìm', async function () {
    bang('không dịp', moApp().chay('pwaHinhDip()'), '');
    bang('mã lạ', moApp({ dip: '"><script>' }).chay('pwaHinhDip()'), '');
    const s = moApp({ dip: 'tet-2027' }).chay('pwaHinhDip()');
    bang('ảnh và tên', [s.indexOf('/assets/vagabond/pwa/dip/tet-2027/dau.png') > 0, s.indexOf('alt="Tết &lt;b&gt;"') > 0], [true, true]);
    for (const dip of [null, 'tet-2027']) {
      const m = moApp({ dip }); m.chay('go(scrHome)'); await nghi(); await nghi();
      const b = m.tl.getElementById('vgb').innerHTML;
      bang('Trang chủ ' + dip, [b.indexOf('id="vgbTim"') > 0, b.indexOf('dau.png') > 0], [true, !!dip]);
    }
  });
  console.log('Tong: ' + dat + ' dat, ' + hong + ' hong');
  process.exit(hong ? 1 : 0);
})();
