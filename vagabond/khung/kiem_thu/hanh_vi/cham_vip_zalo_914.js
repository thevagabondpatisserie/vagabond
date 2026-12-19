/* v914 (anh Việt chọn A, 19/12/2026): đợt dịp Món mới trong Tặng quà khách VIP để Sales nhắn món mới cho khách
 * VIP qua Zalo cá nhân của tiệm. Nạp NGUYÊN app_bep.js như tang_qua_714.js, máy chủ giả trả lời theo tên hàm.
 * Dữ liệu giả.
 *
 *   node cham_vip_zalo_914.js                    in JSON kết quả
 *   NGUON_APP=/tmp/app_bep_cu.js node ...        chạy trên app ghép của bản cũ để thấy đỏ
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

const DONG = [
  { name: 'TQV-GIA-1', ten_khach: 'Khách Giả Một', tt_tang: 'Chua tang', tt_lien_he: 'Chua lien he', huy: 0, sdt_khach: '0900000001', co_so_goi: 1 },
  { name: 'TQV-GIA-2', ten_khach: 'Khách Giả Hai', tt_tang: 'Chua tang', tt_lien_he: 'Da lien he', huy: 0, sdt_khach: '0900000002', co_so_goi: 1 },
  { name: 'TQV-GIA-3', ten_khach: 'Khách Giả Ba', tt_tang: 'Chua tang', tt_lien_he: 'Khach xac nhan', huy: 0, sdt_khach: '0900000003', co_so_goi: 1 },
  { name: 'TQV-GIA-4', ten_khach: 'Khách Giả Bốn', tt_tang: 'Dang xu ly', tt_lien_he: 'Khach xac nhan', huy: 0, don_pancake: '90004', sdt_khach: '0900000004', co_so_goi: 1 }
];
const DEM = { tat_ca: 4, chua_lien_he: 1, cho_len_don: 1, da_len_don: 1, chua_tang: 4, da_tang: 0 };
const TIN = {
  'TQV-GIA-1': { ma: 'TQV-GIA-1', ten_khach: 'Khách Giả Một', chu: 'Dạ em chào Cô Khách Giả Một ạ.', anh: [{ url: '/files/mon-gia.jpg', ten: 'Bánh Giả' }],
    sdt: '0900000001', link: 'https://zalo.me/0900000001', tt_lien_he: 'Chua lien he' },
  'TQV-GIA-2': { ma: 'TQV-GIA-2', ten_khach: 'Khách Giả Hai', chu: 'Dạ em chào Cô Khách Giả Hai ạ.', anh: [],
    sdt: '0900000002', link: 'https://zalo.me/0900000002', tt_lien_he: 'Da lien he' }
};

function appMoi(dip, chiaSe) {
  const tl = dom.taiLieuGia();
  tl.addEventListener = () => {}; tl.readyState = 'loading';
  if (!tl.head) tl.head = tl.createElement('head');
  if (!tl.documentElement) tl.documentElement = tl.createElement('html');
  const vgb = tl.createElement('div'); vgb.id = 'vgb'; tl.body.appendChild(vgb);
  const goi = [], mo = [], chiaSeDa = [];
  const kho = () => { const m = {}; return { getItem: k => (k in m ? m[k] : null), setItem: (k, v) => { m[k] = String(v); }, removeItem: k => { delete m[k]; }, key: i => Object.keys(m)[i] || null, get length() { return Object.keys(m).length; } }; };
  const nav = { userAgent: 'node', onLine: true, clipboard: { writeText: () => Promise.resolve() } };
  if (chiaSe) { nav.share = d => { chiaSeDa.push({ so_tep: (d.files || []).length, text: d.text }); return Promise.resolve(); }; nav.canShare = () => true; }
  const g = {
    console: { log() {}, warn() {}, error() {}, info() {} }, document: tl,
    navigator: nav,
    location: { href: 'https://app.x/bep', pathname: '/bep', hostname: 'app.x', search: '', hash: '', origin: 'https://app.x', replace() {}, reload() {} },
    history: { pushState() {}, replaceState() {}, back() {}, state: null },
    frappe: { session: { user: 'thu@vagabond.invalid' }, csrf_token: 'x' },
    localStorage: kho(), sessionStorage: kho(),
    fetch: () => Promise.resolve({ ok: true, blob: () => Promise.resolve(new Blob(['anh'], { type: 'image/jpeg' })) }),
    open: (u) => { mo.push(u); return null; },
    setTimeout: () => 0, clearTimeout() {}, setInterval: () => 0, clearInterval() {},
    requestAnimationFrame: f => f(), matchMedia: () => ({ matches: false, addEventListener() {}, addListener() {} }),
    addEventListener() {}, removeEventListener() {}, getComputedStyle: () => ({}),
    URL: { createObjectURL: () => 'blob:gia', revokeObjectURL() {} }, URLSearchParams, Blob, File, Intl, TextEncoder
  };
  g.window = g; g.self = g;
  g.__api = function (m, a) {
    a = a || {};
    goi.push({ m: m, a: JSON.parse(JSON.stringify(a)) });
    if (m === 'vagabond.tang_qua.danh_sach') return Promise.resolve({ ds: DONG, dem: DEM, tong: { da_len_don: 1 }, dot: { name: 'DOT-GIA', dip: dip }, loc: 'tat_ca' });
    if (m === 'vagabond.tang_qua.da_nhan_zalo') return Promise.resolve({ ma: a.ma, da_doi: a.ma === 'TQV-GIA-1' ? 1 : 0 });
    if (m === 'vagabond.tang_qua.tin_zalo') return Promise.resolve(JSON.parse(JSON.stringify(TIN[a.ma])));
    if (m === 'vagabond.tang_qua.ds_dot') return Promise.resolve({ ds: [
      { name: 'DOT-GIA-1', ten_dot: 'Món mới giả', dip: 'Mon moi', ten_dip: 'Món mới', tong: 5, da_lh: 3, da_xn: 2, da_tang: 0 },
      { name: 'DOT-GIA-2', ten_dot: 'Giáng sinh giả', dip: 'Giang sinh', ten_dip: 'Giáng sinh', tong: 5, da_lh: 3, da_xn: 2, da_tang: 1 }], chip_tt: [] });
    return Promise.resolve({});
  };
  vm.createContext(g);
  KICH.runInContext(g);
  const chay = c => g.__k.chay(c);
  chay([
    'window.VE = [];',
    'frame = (function (f) { return function (t, html, opt) { window.VE.push({ t: String(t), html: String(html || "") }); return f(t, html, opt); }; })(frame);',
    'window.TOAST = []; toast = function (m) { window.TOAST.push(String(m)); };',
    'busy = function () {};',
    'rawCall = function (m, a) { return window.__api(m, a); };',
    'S.user = "thu@vagabond.invalid"; S.wh = ["Kho"]; S.roles = ["System Manager", "AP Giám đốc"];'
  ].join('\n'));
  return { g, goi, chay, tl, mo, chiaSeDa };
}

async function moDs(dip, chiaSe) {
  const a = appMoi(dip, chiaSe);
  a.chay('tq.dot = "DOT-GIA"; tq.ten_dot = "Đợt Giả"; tq.loc = "tat_ca";');
  a.chay('go')(a.chay('scrTqDs'));
  await nghi();
  return a;
}
function cuoi(a) { const ve = a.chay('window.VE'); return ve[ve.length - 1] || {}; }
function bam(a, chon) {
  const n = a.tl.querySelectorAll(chon)[0];
  if (!n) throw new Error('không thấy ' + chon);
  n.click();
}
function ten(a) { return a.goi.map(x => x.m.replace('vagabond.', '')); }
function theCua(html) { return html.split('class="tqr').slice(1); }

const NO_NEN = [];
process.on('unhandledRejection', function (e) { NO_NEN.push(String(e && e.message)); });
(async function () {
  const kq = {};
  /* 1. Đợt Món mới: nút Nhắn Zalo trên mọi dòng, không nút Lên đơn tặng (khách mua), dòng khách đồng ý nhắc lên đơn bán. */
  let a = await moDs('Mon moi');
  let html = cuoi(a).html, the = theCua(html);
  kq.mon_moi = {
    zalo: the.map(t => (t.match(/data-tqzl="[^"]+">([^<]+)</) || [])[1] || ''),
    len: the.map(t => /data-tqlen=/.test(t)),
    nhac_ban: the.map(t => /data-tqban/.test(t)),
    chip_tang: the.map(t => /data-truc="tang"/.test(t)),
    sao_huy: the.some(t => /data-tqsc=|data-tqhuy=/.test(t)),
    chip_cho_len: the.map(t => /Chờ lên đơn/.test(t)),
    chip_don: /Đã lên đơn 90004/.test(the[3] || ''),
    chip_loc_tang: /data-loc="chua_tang"|data-loc="da_tang"/.test(html),
    tom_tat: /còn <b>1<\/b> khách chưa nhắn/.test(html)
  };
  /* 2. Đợt tặng quà thường: giữ nguyên, không có nút Nhắn Zalo. */
  a = await moDs('Giang sinh');
  html = cuoi(a).html; the = theCua(html);
  kq.thuong = { zalo: /data-tqzl=/.test(html), chip_tang: the.every(t => /data-truc="tang"/.test(t)), chip_loc_tang: /data-loc="chua_tang"/.test(html) };
  /* 3. Bấm Nhắn Zalo trên điện thoại có bảng chia sẻ: đọc tin, chia sẻ ảnh + câu, bấm Đã nhắn xong thì đổi liên hệ. */
  a = await moDs('Mon moi', true); a.goi.length = 0;
  bam(a, '[data-tqzl="TQV-GIA-1"]'); await nghi();
  const o = a.tl.querySelectorAll('[data-zlchu]')[0];
  kq.hop = { goi: ten(a).slice(0, 1), ma: (a.goi[0] || { a: {} }).a.ma, chu: o ? o.value || o.textContent || '' : null,
    nut: !!a.tl.querySelectorAll('[data-zlgui]')[0] && !!a.tl.querySelectorAll('[data-zlxong]')[0] };
  bam(a, '[data-zlgui]'); await nghi();
  kq.chia_se = a.chiaSeDa;
  a.goi.length = 0;
  bam(a, '[data-zlxong]'); await nghi();
  const dt = a.goi.filter(x => x.m === 'vagabond.tang_qua.da_nhan_zalo')[0];
  kq.xong = { doi: dt ? [dt.a.ma] : null, khong_doi_truc: a.goi.filter(x => x.m === 'vagabond.tang_qua.doi_trang_thai').length,
    ve_lai: ten(a).indexOf('tang_qua.danh_sach') >= 0, bao: a.chay('window.TOAST').slice(-1)[0] || '' };
  /* 4. Máy tính không có bảng chia sẻ: mở đúng khung chat Zalo theo số của khách. Khách đã nhắn rồi thì Đã
     nhắn xong không đổi trạng thái (không lùi Khách đã xác nhận). */
  a = await moDs('Mon moi', false);
  bam(a, '[data-tqzl="TQV-GIA-2"]'); await nghi();
  bam(a, '[data-zlgui]'); await nghi();
  a.goi.length = 0;
  bam(a, '[data-zlxong]'); await nghi();
  kq.may_tinh = { mo: a.mo, goi: a.goi.filter(x => x.m === 'vagabond.tang_qua.da_nhan_zalo').map(x => x.a.ma), bao: a.chay('window.TOAST').filter(x => /đã nhắn khách/.test(x)).length };
  /* 5. Thẻ đợt: đợt Món mới đếm khách đồng ý, đợt thường đếm đã tặng. */
  a = appMoi('Mon moi');
  a.chay('go')(a.chay('scrTqDot')); await nghi();
  html = cuoi(a).html;
  const dot = html.split('class="tqd"').slice(1);
  kq.dot = dot.map(t => /<b>2<\/b>đồng ý/.test(t) ? 'dong_y' : /<b>1<\/b>đã tặng/.test(t) ? 'da_tang' : '?');
  kq.no_nen = NO_NEN.splice(0);
  process.stdout.write(JSON.stringify(kq));
})().catch(function (e) { process.stderr.write(String(e && e.stack || e)); process.exit(1); });
