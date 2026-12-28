/* v1087 ô số có dấu ngăn cách: chạy NGUYÊN app_bep.js, đi qua màn thật tới lời gọi máy chủ (Codex #1065).
 * o_so_1085.js canh từng cách gõ của lõi; ca này canh lõi gắn được vào màn, màn đọc đúng số, lưu đúng số,
 * và màn vẽ lại giữa lúc gõ không làm hỏng số. Máy chủ giả, dữ liệu giả.
 *
 *   node vagabond/khung/kiem_thu/hanh_vi/o_so_app_1085.js
 *   NGUON_APP=/tmp/app_bep_cu.js node ...       chạy trên app ghép bản khác để thấy đỏ */
'use strict';
const fs = require('fs'), path = require('path'), vm = require('vm');
const dom = require('./dom_gia.js');
const P = dom.ElementGia.prototype;

/* DOM giả thêm phần trình duyệt mà lõi ô số dựa vào: value nằm ở prototype, type của ô, con trỏ,
   và bộ theo dõi trang báo SAU đoạn mã đang chạy. */
Object.defineProperty(P, 'value', { configurable: true, get: function () { return this._v; },
  set: function (v) { this._v = String(v == null ? '' : v); this.selectionStart = this._v.length; } });
Object.defineProperty(P, 'type', { configurable: true, get: function () { return this.getAttribute('type') || (this.tagName === 'INPUT' ? 'text' : ''); },
  set: function (v) { this.setAttribute('type', v); } });
P.setSelectionRange = function (a) { this.selectionStart = a; };
const qsa = P.querySelectorAll, guiGoc = P.dispatchEvent;
/* Lõi tìm input[data-oso], input[type="number"]: DOM giả chỉ hiểu phần trong ngoặc vuông. */
P.querySelectorAll = function (q) {
  try { return qsa.call(this, String(q).replace(/input\[/g, '[')); } catch (e) { if (/khong hieu/.test(e.message)) return []; throw e; }
};
let theoDoi = [];
function MutationObserver(f) { this.f = f; }
MutationObserver.prototype.observe = function () { theoDoi.push(this.f); };
MutationObserver.prototype.disconnect = function () { theoDoi = theoDoi.filter(f => f !== this.f); };
function bao(them, bot) { const ds = theoDoi; Promise.resolve().then(() => ds.forEach(f => f([{ addedNodes: them, removedNodes: bot }]))); }
const themCon = P.appendChild, html = Object.getOwnPropertyDescriptor(P, 'innerHTML');
P.appendChild = function (c) { const r = themCon.call(this, c); bao([c], []); return r; };
Object.defineProperty(P, 'innerHTML', { configurable: true, get: html.get,
  set: function (v) { const cu = this.children.slice(); html.set.call(this, v); bao(this.children.slice(), cu); } });

async function nghi() { for (let v = 0; v < 4; v++) { for (let i = 0; i < 60; i++) await Promise.resolve(); await new Promise(r => setImmediate(r)); } }
let src = fs.readFileSync(process.env.NGUON_APP || path.resolve(__dirname, '../../../public/js/app_bep.js'), 'utf8');
const cuoi = src.lastIndexOf('\n})();');
src = src.slice(0, cuoi) + '\nwindow.__k = { chay: function (c) { return eval(c); } };' + src.slice(cuoi);
const KICH = new vm.Script(src, { filename: 'app_bep.js' });
function kho() { const m = {}; return { getItem: k => (k in m ? m[k] : null), setItem: (k, v) => { m[k] = String(v); }, removeItem: k => { delete m[k]; } }; }

function moApp(tra) {
  theoDoi = [];
  const tl = dom.taiLieuGia(), goi = [], nghe = [], moiNghe = {};
  tl.addEventListener = (loai, f) => { if (loai === 'input') nghe.push(f); (moiNghe[loai] = moiNghe[loai] || []).push(f); };
  tl.readyState = 'loading'; tl.head = tl.createElement('head'); tl.documentElement = tl.createElement('html');
  const vgb = tl.createElement('div'); vgb.id = 'vgb'; tl.body.appendChild(vgb);
  const g = {
    console: { log() {}, warn() {}, error() {}, info() {} }, document: tl, HTMLInputElement: dom.ElementGia, MutationObserver,
    navigator: { userAgent: 'node', onLine: true }, screen: { width: 390, height: 844 },
    location: { href: 'https://app.x/bep', pathname: '/bep', hostname: 'app.x', search: '', hash: '', origin: 'https://app.x', replace() {}, reload() {} },
    history: { pushState() {}, replaceState() {}, back() {}, state: null }, frappe: { session: { user: 'gd@vagabond.invalid' }, csrf_token: 'x' },
    localStorage: kho(), sessionStorage: kho(), fetch: () => new Promise(() => {}),
    setTimeout: () => 0, clearTimeout() {}, setInterval: () => 0, clearInterval() {}, requestAnimationFrame: f => f(),
    matchMedia: () => ({ matches: false, addEventListener() {}, addListener() {} }),
    addEventListener() {}, removeEventListener() {}, getComputedStyle: () => ({}), URL, URLSearchParams, Blob, Intl, TextEncoder,
    InputEvent: function (loai, o) { return dom.suKien(loai, o); }
  };
  g.window = g; g.self = g;
  g.__api = (m, a) => { goi.push({ m, a: JSON.parse(JSON.stringify(a || {})) }); return Promise.resolve(tra[m] || {}); };
  vm.createContext(g); KICH.runInContext(g);
  const chay = c => g.__k.chay(c);
  chay('rawCall = function (m, a) { return window.__api(m, a); }; S.user = "gd@vagabond.invalid"; S.roles = ["Giám đốc"]; S.stack = [scrHome]; S.duong = [""]; S.cuon = [0];');
  /* Từng phím một: trình duyệt đổi chữ trong ô rồi báo sự kiện input. */
  function phim(o, chu) {
    o.focus();
    chu.split('').forEach(c => {
      const v = o.selectionStart; o._v = o._v.slice(0, v) + c + o._v.slice(v); o.selectionStart = v + 1;
      const ev = dom.suKien('input', { inputType: 'insertText' }, o);
      nghe.forEach(f => f(ev)); o.dispatchEvent(ev);
    });
  }
  /* Bộ gõ tiếng Việt: thay cả cụm đang soạn ở mỗi phím; trang ghi vào ô giữa chừng thì cụm sau chèn thêm. */
  function phat(o, loai, them) {
    let chan = false; const ev = dom.suKien(loai, them || {}, o);
    ev.stopImmediatePropagation = () => { chan = true; };
    (moiNghe[loai] || []).forEach(f => { if (!chan) f(ev); });
    if (!chan) guiGoc.call(o, ev);
  }
  function boGo(o, chu) {
    o.focus(); o.dispatchEvent = ev => phat(o, ev.type, { inputType: ev.inputType });
    let a = o.selectionStart, b = a, cum = ''; o.selectionEnd = b;
    phat(o, 'compositionstart');
    chu.split('').forEach(c => {
      cum += c; const v = o._v = o._v.slice(0, a) + cum + o._v.slice(b); b = a + cum.length; o.selectionStart = o.selectionEnd = b;
      phat(o, 'input', { inputType: 'insertCompositionText', isComposing: true });
      if (o._v !== v) a = b = o.selectionStart;
    });
    phat(o, 'compositionend');
  }
  return { tl, chay, phim, boGo, o: id => tl.getElementById(id), nut: q => tl.querySelector(q),
    gui: m => goi.filter(x => x.m === m).map(x => x.a) };
}
let hong = 0;
async function ca(ten, f) { try { await f(); } catch (e) { hong++; console.log('HONG ' + ten + '\n  ' + (e && e.stack || e)); } }
function bang(t, a, b) { if (JSON.stringify(a) !== JSON.stringify(b)) throw new Error(t + ': duoc ' + JSON.stringify(a) + ', mong ' + JSON.stringify(b)); }

/* Ca khác mượn khung chạy nguyên app này (hoi_so_1136.js) thì chỉ lấy đồ nghề, không chạy ca của tệp này. */
module.exports = { moApp, nghi, dom, bang };

const CAI_DAT = { 'vagabond.tai_chinh.cai_dat': { hom_nay: '2026-12-27', la_giam_doc: 0, nguon: [{ nguon: 'nh:GIA', loai: 'Ngân hàng', ten: 'Ngân hàng giả', lich_su: [] }] } };
async function moChot() {
  const m = moApp(CAI_DAT);
  m.chay('go(scrTcCaiDat)'); await nghi();
  m.nut('[data-tcmochot="nh:GIA"]').click(); await nghi();
  return m;
}
async function luu(m) { m.nut('[data-tcluu="nh:GIA"]').click(); await nghi(); return m.gui('vagabond.tai_chinh.luu_moc').map(a => a.so_du); }

if (require.main === module) (async function () {
  await ca('Cài đặt tài chính: gõ mốc chốt số dư âm, máy chủ nhận đúng số âm', async function () {
    const m = await moChot();
    m.phim(m.o('tcSoDu'), '-5000');
    bang('thấy trong ô', m.o('tcSoDu')._v, '-5.000');
    bang('máy chủ nhận', await luu(m), ['-5000']);
  });
  await ca('Cài đặt tài chính: màn vẽ lại giữa lúc gõ, gõ tiếp rồi lưu vẫn đủ số', async function () {
    const m = await moChot();
    m.phim(m.o('tcSoDu'), '1628');
    m.chay('go(scrTcCaiDat, true)'); await nghi();
    bang('còn số đang gõ', m.o('tcSoDu')._v, '1.628');
    m.phim(m.o('tcSoDu'), '400');
    bang('thấy trong ô', m.o('tcSoDu')._v, '1.628.400');
    bang('máy chủ nhận', await luu(m), ['1628400']);
  });
  await ca('Giá khách sỉ: hộp mở ra đã thấy 26.500, sửa rồi lưu gửi đúng số', async function () {
    const m = moApp({ 'vagabond.banh_si.luu_gia': { ok: 1 } });
    m.chay('bsiSheetGia("KH-GIA", { ma: "MON-GIA", ten: "Bánh giả" }, 26500, 0, 0)'); await nghi();
    bang('vừa mở', m.o('bsiGia')._v, '26.500');
    m.phim(m.o('bsiGia'), '0');
    bang('gõ thêm', m.o('bsiGia')._v, '265.000');
    m.nut('[data-bsigiaok]').click(); await nghi();
    bang('máy chủ nhận', m.gui('vagabond.banh_si.luu_gia').map(a => a.gia), ['265000']);
  });
  await ca('Cài đặt tài chính: thêm dấu trừ vào đầu số có sẵn, máy chủ nhận số âm (Codex #1093)', async function () {
    const m = await moChot(), o = m.o('tcSoDu');
    m.phim(o, '5000'); o.selectionStart = 0; m.boGo(o, '-');
    bang('thấy trong ô', o._v, '-5.000');
    bang('máy chủ nhận', await luu(m), ['-5000']);
  });
  await ca('Giá khách sỉ, bật bộ gõ tiếng Việt: gõ 198108 gửi đúng 198108', async function () {
    const m = moApp({ 'vagabond.banh_si.luu_gia': { ok: 1 } });
    m.chay('bsiSheetGia("KH-GIA", { ma: "MON-GIA", ten: "Bánh giả" }, 0, 0, 0)'); await nghi();
    const o = m.o('bsiGia'); o.value = ''; m.boGo(o, '198108');
    bang('thấy trong ô', o._v, '198.108');
    m.nut('[data-bsigiaok]').click(); await nghi();
    bang('máy chủ nhận', m.gui('vagabond.banh_si.luu_gia').map(a => a.gia), ['198108']);
  });
  if (!hong) console.log('OK');
  process.exit(hong ? 1 : 0);
})();
