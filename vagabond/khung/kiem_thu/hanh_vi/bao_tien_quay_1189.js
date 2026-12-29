/* v1189 báo tiền quầy: bấm thông báo khi app đang mở. Chạy NGUYÊN app_bep.js, máy chủ giả, dữ liệu giả.
 *   node vagabond/khung/kiem_thu/hanh_vi/bao_tien_quay_1189.js */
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

function kho() { const m = {}; return { getItem: k => (k in m ? m[k] : null), setItem: (k, v) => { m[k] = String(v); }, removeItem: k => { delete m[k]; } }; }
function CT(ma) {
  return { ma, ho_ten: 'Trần Mẫu ' + ma, ten_ngay: 'Hôm nay', ten_ca: 'Ca Sáng', gio: '08:00 - 17:00', k: 'dung_gio', chu: 'Đúng giờ', mau: 'g', vao: '07:58', ra: '17:05', vao_dung: '07:58', ra_dung: '17:05',
    phat_sinh: 0, trang_thai: 'Đã gửi', gio_cong: 8, cong: 1, sua_duoc: 1, ban_luu: 1, dung_gio_sua: 1, ly_do_mau: ['Quên chấm', 'Khác'], nhat_ky: [] };
}
async function moApp(duong, tim, o) {
  o = o || {};
  const tl = dom.taiLieuGia(), hen = [], goi = [], toast = [], di = [];
  tl.addEventListener = () => {}; tl.readyState = 'loading';
  if (!tl.head) tl.head = tl.createElement('head');
  if (!tl.documentElement) tl.documentElement = tl.createElement('html');
  const vgb = tl.createElement('div'); vgb.id = 'vgb'; tl.body.appendChild(vgb);
  const nghe = {};
  const loc = { pathname: duong, hostname: 'app.x', search: tim || '', hash: '', origin: 'https://app.x', replace() {}, reload() {} };
  Object.defineProperty(loc, 'href', { get: () => 'https://app.x' + loc.pathname + loc.search, set: v => di.push(v) });
  const g = {
    console: { log() {}, warn() {}, error() {}, info() {} }, document: tl,
    navigator: { userAgent: o.ua || 'node', onLine: true, serviceWorker: { register: () => Promise.resolve(), addEventListener: (t, f) => { nghe[t] = f; }, ready: new Promise(() => {}) },
      permissions: { query: () => Promise.resolve({ state: 'granted' }) } },
    screen: { width: 390, height: 844 }, PushManager: function () {}, Notification: { permission: o.quyen || 'default' }, location: loc,
    history: { pushState() {}, replaceState() {}, back() {}, state: null }, frappe: { session: { user: 'nv@vagabond.invalid' }, csrf_token: 'x' },
    localStorage: kho(), sessionStorage: kho(), fetch: () => new Promise(() => {}),
    setTimeout: (f, ms) => { hen.push({ f, ms }); return hen.length; }, clearTimeout() {}, setInterval: () => 0, clearInterval() {},
    requestAnimationFrame: f => f(), matchMedia: () => ({ matches: !!o.daCai, addEventListener() {}, addListener() {} }),
    addEventListener() {}, removeEventListener() {}, getComputedStyle: () => ({}), URL, URLSearchParams, Blob, Intl, TextEncoder
  };
  g.window = g; g.self = g;
  g.__api = (m, a) => {
    if (typeof a === 'string') a = JSON.parse(a);
    goi.push({ m, a });
    if (m === 'vagabond.cham_cong.chi_tiet_ca') return o.chiTiet ? o.chiTiet(a.ma) : Promise.resolve(CT(a.ma));
    if (m === 'vagabond.cham_cong.bang_cong') return Promise.resolve({ che_do: 'hom_nay', dem: {}, dong: [] });
    if (m === 'vagabond.bao_cham_cong.cua_toi') return Promise.resolve(o.bcc || { nhan: 0 });
    if (m === 'vagabond.bao_cham_cong.dat' && o.datHong) return Promise.reject(new Error('Mất mạng'));
    return Promise.resolve(/get_list|danh_ba/.test(m) ? [] : {});
  };
  vm.createContext(g); KICH.runInContext(g);
  const chay = c => g.__k.chay(c);
  g.__toast = toast;
  chay('rawCall = function (m, a) { return window.__api(m, a); }; toast = function (m) { window.__toast.push(String(m)); }; S.user = "nv@vagabond.invalid"; S.roles = [];');
  return { tl, g, chay, goi, toast, di, chu: () => chay('root.innerHTML') };
}
let dat = 0, hong = 0;
async function ca(ten, f) { try { await f(); dat++; } catch (e) { hong++; console.log('HONG ' + ten + '\n  ' + (e && e.stack || e)); } }
function bang(t, a, b) { if (JSON.stringify(a) !== JSON.stringify(b)) throw new Error(t + ': duoc ' + JSON.stringify(a) + ', mong ' + JSON.stringify(b)); }


(async function () {
  const U = 'vgbMoTuThongBao("/ban-tai-quay")', STACK = 'S.stack.map(function (f) { return f.name; })';
  const GIA = 'confirmSheet = function (t) { window.__hoi = t; return new Promise(function () {}); };';
  await ca('đang bán ở quầy: bill đang làm giữ nguyên, không hỏi, không mở lại màn, kể cả khi đang mở hộp', async function () {
    for (const hop of [0, 1]) {
      const m = await moApp('/bep', '');
      m.chay(GIA + 'S.stack = [scrHome, function manBill() {}]; S.duong = ["", "ban-tai-quay"]; S.cuon = [0, 0]; root.innerHTML = "<input id=\\"oTien\\">";' +
        (hop ? 'var o = document.createElement("div"); o.className = "sh"; document.body.appendChild(o);' : ''));
      const tra = m.chay(U); await nghi();
      bang('ở yên', [tra, m.chay(STACK), m.g.__hoi, m.di, !!m.tl.getElementById('oTien')], [true, ['scrHome', 'manBill'], undefined, [], true]);
    }
  });
  await ca('đang ở màn khác không có ô nhập: mở Bán tại quầy', async function () {
    const m = await moApp('/bep', '');
    m.chay(GIA + 'S.stack = [function manKhac() {}]; S.duong = [""]; S.cuon = [0]; root.innerHTML = "";' + U); await nghi();
    bang('mở', [m.chay('S.stack.length'), m.chay('S.duong[S.duong.length - 1]'), m.g.__hoi], [2, 'ban-tai-quay', undefined]);
  });
  await ca('đang gõ dở ở màn khác: hỏi trước', async function () {
    const m = await moApp('/bep', '');
    m.chay(GIA + 'S.stack = [function manKhac() {}]; S.duong = ["chat-tu-van-khach"]; S.cuon = [0]; root.innerHTML = "<input>";' + U); await nghi();
    bang('hỏi', [m.g.__hoi, m.chay('S.stack.length')], ['Mở thông báo?', 1]);
  });
  console.log(dat + ' ca dat, ' + hong + ' ca hong');
  process.exit(hong ? 1 : 0);
})().catch(function (e) { console.log('NO ' + (e && e.stack || e)); process.exit(1); });
