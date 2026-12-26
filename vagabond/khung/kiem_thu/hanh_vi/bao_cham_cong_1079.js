/* v1079 báo nhân viên vào ca, ra ca: chạy NGUYÊN app_bep.js, máy chủ giả, dữ liệu giả.
 *   node vagabond/khung/kiem_thu/hanh_vi/bao_cham_cong_1079.js */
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
  const U = '/bang-cham-cong?ca=LC-0', STACK = 'S.stack.map(function (f) { return f.name; })';
  for (const duong of ['/bang-cham-cong', '/bep/bang-cham-cong']) await ca('app chưa mở, ' + duong + ': vào thẳng Chi tiết ca, lùi về là Bảng chấm công', async function () {
    const m = await moApp(duong, '?ca=LC-01');
    m.chay('S.stack = [scrHome]; S.duong = [""]; S.cuon = [0]; vgbMoTheoDiaChi()'); await nghi();
    bang('chồng màn', m.chay(STACK), ['scrHome', 'scrBangCong', 'scrBcCa']);
    bang('đúng ca', m.goi.filter(x => /chi_tiet_ca/.test(x.m)).map(x => x.a.ma), ['LC-01']);
    m.chay('S.stack.pop(); S.duong.pop(); S.cuon.pop(); render()'); await nghi();
    bang('lùi về không mở lại ca', [m.chay(STACK), m.goi.filter(x => /bang_cong$/.test(x.m)).length], [['scrHome', 'scrBangCong'], 1]);
  });
  await ca('mở Bảng chấm công không kèm ca: vẫn là danh sách', async function () {
    const m = await moApp('/bang-cham-cong', '');
    m.chay('S.stack = [scrHome]; S.duong = [""]; S.cuon = [0]; vgbMoTheoDiaChi()'); await nghi();
    bang('chồng màn', m.chay(STACK), ['scrHome', 'scrBangCong']);
  });
  await ca('app đang mở: thông báo sau thay thông báo trước, không chồng thêm, không hỏi, không nạp lại trang', async function () {
    const m = await moApp('/bep', '');
    m.chay('confirmSheet = function (t) { window.__hoi = t; return new Promise(function () {}); }; S.stack = [function manDangLam() {}]; S.duong = [""]; S.cuon = [0];');
    m.chay('vgbMoTuThongBao("' + U + '1")'); await nghi(); m.chay('vgbMoTuThongBao("' + U + '2")'); await nghi();
    bang('một màn', [m.chay(STACK), m.chay('bcCa.kq.ma'), m.g.__hoi, m.di], [['manDangLam', 'scrBcCa'], 'LC-02', undefined, []]);
  });
  await ca('đang sửa giờ dở thì hỏi trước, giờ vừa sửa còn nguyên', async function () {
    const m = await moApp('/bep', '');
    m.chay('confirmSheet = function (t) { window.__hoi = t; return new Promise(function () {}); }; S.stack = [function manDangLam() {}]; S.duong = [""]; S.cuon = [0];');
    m.chay('vgbMoTuThongBao("' + U + '1")'); await nghi(); m.chay('bcCa.sua.vao = "08:30"; vgbMoTuThongBao("' + U + '2")'); await nghi();
    bang('hỏi', [m.g.__hoi, m.chay('bcCa.ma'), m.chay('bcCa.sua.vao')], ['Mở thông báo?', 'LC-01', '08:30']);
  });
  await ca('ca trước trả lời muộn không đè ca vừa mở', async function () {
    const tra = {};
    const m = await moApp('/bep', '', { chiTiet: ma => new Promise(r => { tra[ma] = () => r(CT(ma)); }) });
    m.chay('S.stack = [function manDangLam() {}]; S.duong = [""]; S.cuon = [0]; vgbMoTuThongBao("' + U + '1")'); await nghi();
    m.chay('vgbMoTuThongBao("' + U + '2")'); await nghi();
    tra['LC-02'](); await nghi(); tra['LC-01'](); await nghi();
    bang('đang xem', [m.chay('bcCa.kq.ma'), m.chu().indexOf('Trần Mẫu LC-02') >= 0, m.chu().indexOf('Trần Mẫu LC-01') >= 0], ['LC-02', true, false]);
  });
  await ca('công tắc: nhân viên thường không thấy, giám đốc và quản lý thấy; tắt thì lưu, lưu hỏng thì trả về như cũ', async function () {
    let m = await moApp('/bep', '', { bcc: { nhan: 0, bat: 1 } });
    m.chay('go(scrThongBao)'); await nghi(); bang('không thấy', !!m.tl.getElementById('tbChamCong'), false);
    for (const datHong of [0, 1]) {
      m = await moApp('/bep', '', { bcc: { nhan: 1, giam_doc: 1, bat: 1 }, datHong });
      m.chay('go(scrThongBao)'); await nghi();
      const o = m.tl.getElementById('tbChamCong'); bang('đang bật', o.getAttribute('aria-checked'), 'true');
      await o.onclick(); await nghi();
      bang('sau khi bấm', [m.goi.filter(x => /bao_cham_cong.dat/.test(x.m)).map(x => x.a.bat), o.getAttribute('aria-checked')], [[0], datHong ? 'true' : 'false']);
    }
  });
  console.log(dat + ' ca dat, ' + hong + ' ca hong');
  process.exit(hong ? 1 : 0);
})();
