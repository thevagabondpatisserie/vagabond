/* v1196 nhắc duyệt đơn nhân sự: hộp nhắc, mở đúng đơn từ thông báo, tiêu đề Việc cần làm. Chạy NGUYÊN app_bep.js, máy chủ giả, dữ liệu giả.
 *   node vagabond/khung/kiem_thu/hanh_vi/nhac_duyet_1196.js */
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
    if (o.tra && m in o.tra) return Promise.resolve(JSON.parse(JSON.stringify(o.tra[m])));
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



function don(ma, o) {
  return Object.assign({ ma, loai: 'bo_sung', nhom: 'cham_cong', ten_loai: 'Bổ sung công', ten_ngay: 'Thứ Hai 21/12', ngay: '2026-12-21', ho_ten: 'Mẫu ' + ma, bo_phan: 'Bếp Mẫu', tt: 'Chờ duyệt', mau: 'y', duyet: 1, han: { tre: 1, chu: 'Quá hạn 5 giờ', mau: 'r' } }, o);
}
const HOP = 'vagabond.nhac_duyet_ns.cua_toi', DS = 'vagabond.yeu_cau_ns.ds_duyet', XU = 'vagabond.yeu_cau_ns.xu_ly', VCL = 'vagabond.viec_can_lam.danh_sach';
const dem = (m, ten) => m.goi.filter(x => x.m === ten).length;
const sh = m => m.tl.querySelectorAll('.sh');
/* Đứng ở trang chủ, chưa có hộp nào. */
const nha = m => m.chay('S.stack = [scrHome]; S.duong = [""]; S.cuon = [0]; tcConO = function () { return true; }; DY_LAN = 0; DY_THOI = 0;');
async function bam(m, q) {
  const n = m.tl.querySelector(q); if (!n) throw new Error('không thấy ' + q);
  const p = n.closest('.shb').onclick({ target: n }); await nghi(); return p;
}
/* Ca khác mượn app giả này: require('./nhac_duyet_1196.js'). */
module.exports = { moApp, nghi, bang, don, nha };
if (require.main === module) (async function () {
  await ca('hộp nhắc: đơn gấp nhất trước, Duyệt xong tới đơn kế, hết đơn thì đóng', async function () {
    const m = await moApp('/bep', '', { tra: { [HOP]: { nhan: 1, dong: [don('Y1'), don('Y2')] }, [XU]: { tt: 'Đã duyệt' } } });
    nha(m); m.chay('dyNhac()'); await nghi();
    bang('một hộp, đơn đầu', [sh(m).length, !!m.tl.querySelector('[data-dyok="Y1"]'), !!m.tl.querySelector('[data-dyok="Y2"]')], [1, true, false]);
    await bam(m, '[data-dyok="Y1"]');
    bang('sang đơn kế', [sh(m).length, !!m.tl.querySelector('[data-dyok="Y2"]')], [1, true]);
    await bam(m, '[data-dyok="Y2"]');
    bang('hết đơn', [sh(m).length, m.goi.filter(x => x.m === XU).map(x => x.a.ma + x.a.viec)], [0, ['Y1duyet', 'Y2duyet']]);
  });
  await ca('nhịp nhắc: Để sau thì 15 phút sau nhắc lại, không dồn dập; đang mở hộp khác thì không chen và không mất lượt', async function () {
    const m = await moApp('/bep', '', { tra: { [HOP]: { nhan: 1, dong: [don('Y1')] } } });
    nha(m); m.chay('dyNhac()'); await nghi(); await bam(m, '[data-dysau]');
    m.chay('dyNhac()'); await nghi();
    bang('chưa tới 15 phút', [sh(m).length, dem(m, HOP)], [0, 1]);
    m.chay('DY_LAN = Date.now() - QD_GIAN - 1; hopKhung("Hộp khác", "", "")'); m.chay('dyNhac()'); await nghi();
    bang('đang có hộp khác', [sh(m).length, dem(m, HOP)], [1, 1]);
    sh(m)[0].remove(); m.chay('dyNhac(); hopKhung("Mở lúc đang hỏi máy chủ", "", "")'); await nghi();
    bang('hộp mở lúc đang chờ máy chủ', [sh(m).length, dem(m, HOP)], [1, 2]);
    sh(m)[0].remove(); m.chay('dyNhac()'); await nghi();
    bang('nhắc lại', [sh(m).length, dem(m, HOP)], [1, 3]);
  });
  await ca('người không phụ trách duyệt: hỏi một lần rồi thôi; đang ở màn duyệt thì không bật hộp', async function () {
    const m = await moApp('/bep', '', { tra: { [HOP]: { nhan: 0, dong: [] }, [DS]: { hom_nay: '2026-12-29', dong: [] } } });
    nha(m); m.chay('dyNhac()'); await nghi(); m.chay('DY_LAN = 0; dyNhac()'); await nghi();
    bang('một lần', [dem(m, HOP), sh(m).length], [1, 0]);
    m.chay('DY_THOI = 0; DY_LAN = 0; S.stack.push(scrNsDuyet); dyNhac()'); await nghi();
    bang('ở màn duyệt', dem(m, HOP), 1);
  });
  await ca('màn duyệt mở ra thấy cả đơn tuần trước; bấm thông báo thì đúng đơn đó đứng đầu', async function () {
    for (const duong of ['/duyet-nhan-su', '/bep/duyet-nhan-su']) {
      const m = await moApp(duong, '?don=YCNS-26-12-00002', { tra: { [DS]: { hom_nay: '2026-12-29', dong: [don('YCNS-26-12-00001', { ngay: '2026-11-02' }), don('YCNS-26-12-00002')] }, [XU]: { tt: 'Đã duyệt' } } });
      m.chay('S.stack = [scrHome]; S.duong = [""]; S.cuon = [0]; vgbMoTheoDiaChi()'); await nghi();
      const n = m.tl.querySelectorAll('[data-dyok]').map(x => x.getAttribute('data-dyok'));
      bang(duong, n, ['YCNS-26-12-00002', 'YCNS-26-12-00001']);
    }
    const m = await moApp('/duyet-nhan-su', '?don=YCNS-26-12-00009', { tra: { [DS]: { hom_nay: '2026-12-29', dong: [don('YCNS-26-12-00009', { tt: 'Đã duyệt', duyet: 0, han: null })] } } });
    m.chay('S.stack = [scrHome]; S.duong = [""]; S.cuon = [0]; vgbMoTheoDiaChi()'); await nghi();
    bang('đơn đã xử lý thì nói rõ', m.toast, ['Đơn này đã xử lý xong: Đã duyệt.']);
  });
  await ca('Việc cần làm: không hiện mã không dấu, kể cả khi máy chủ quên gửi tên; mã phiếu thật vẫn hiện; bấm vào lọc đúng loại', async function () {
    const D = (ma, o) => Object.assign({ loai: 'yeu_cau_ns', ma, nhom: 'Đơn nhân sự chờ duyệt', phu: '3 đơn', ngay: '2026-12-29', tt: 'cho_lam', nhan_tt: 'Chờ làm', mau: '#000', mo: 'duyet' }, o);
    const m = await moApp('/bep', '', { tra: { [VCL]: { ds: [D('bo_sung', { tieu_de: 'Bổ sung công', nhom_don: 'cham_cong' }), D('xac_nhan'), D('nghi'), D('MR-26-00012')], tong: 4 },
      [DS]: { hom_nay: '2026-12-29', dong: [don('Y1'), don('Y2', { nhom: 'nghi' })] } } });
    m.chay('S.stack = [scrVclList]; S.duong = [""]; S.cuon = [0]; render()'); await nghi();
    const c = m.chu();
    bang('tên dòng', ['>bo_sung', '>xac_nhan', '>nghi', '>MR-26-00012', '>Bổ sung công'].map(x => c.indexOf(x) >= 0), [false, false, false, true, true]);
    m.chay('dyMo = "Y2"; vclMo({ loai: "yeu_cau_ns", ma: "bo_sung", mo: "duyet", nhom_don: "cham_cong" })'); await nghi();
    bang('lọc đúng loại', m.tl.querySelectorAll('[data-dyok]').map(x => x.getAttribute('data-dyok')), ['Y1']);
  });
  console.log(dat + ' ca dat, ' + hong + ' ca hong');
  process.exit(hong ? 1 : 0);
})();
