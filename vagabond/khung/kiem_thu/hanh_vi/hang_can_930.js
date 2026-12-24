/* v930: món Hàng cân (trái cây giao theo thùng nặng khác nhau) xin, nhận theo kí.
 * Nạp cả app_bep.js vào node (khung chép từ thong_tin_may_926.js), chạy đúng màn Tạo phiếu và Nhận hàng. Dữ liệu giả.
 *
 *   node hang_can_930.js                    in JSON kết quả
 *   NGUON_APP=/tmp/app_bep_cu.js node ...   chạy trên app ghép bản khác để thấy đỏ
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
async function nghi() { for (let i = 0; i < 60; i++) await Promise.resolve(); await new Promise(r => setImmediate(r)); }

let src = fs.readFileSync(APP, 'utf8');
const k = src.lastIndexOf('\n})();');
src = src.slice(0, k) + '\nwindow.__k = { chay: function (c) { return eval(c); } };' + src.slice(k);
const KICH = new vm.Script(src, { filename: 'app_bep.js' });

function khoMoi() { const m = {}; return { getItem: k => (k in m ? m[k] : null), setItem: (k, v) => { m[k] = String(v); }, removeItem: k => { delete m[k]; }, key: i => Object.keys(m)[i] || null, get length() { return Object.keys(m).length; } }; }

/* Hai món giả: TRAI-GIA hàng cân (đơn vị mua mặc định còn Thùng), HOP-GIA hộp cân sẵn. */
const MON = [
  { name: 'TRAI-GIA', item_name: 'Trái cây giả', stock_uom: 'Gram', purchase_uom: 'Thùng', item_group: 'NVL', vgb_hang_can: 1 },
  { name: 'HOP-GIA', item_name: 'Hộp giả', stock_uom: 'Gram', purchase_uom: 'Hộp', item_group: 'NVL', vgb_hang_can: 0 }
];
const QD = [
  { parent: 'TRAI-GIA', uom: 'Gram', conversion_factor: 1 }, { parent: 'TRAI-GIA', uom: 'Kg', conversion_factor: 1000 },
  { parent: 'TRAI-GIA', uom: 'Thùng', conversion_factor: 18000 },
  { parent: 'HOP-GIA', uom: 'Gram', conversion_factor: 1 }, { parent: 'HOP-GIA', uom: 'Hộp', conversion_factor: 500 }
];

function appMoi() {
  const tl = dom.taiLieuGia();
  tl.addEventListener = () => {}; tl.readyState = 'loading';
  if (!tl.head) tl.head = tl.createElement('head');
  if (!tl.documentElement) tl.documentElement = tl.createElement('html');
  const vgb = tl.createElement('div'); vgb.id = 'vgb'; tl.body.appendChild(vgb);
  const g = {
    console: { log() {}, warn() {}, error() {}, info() {} }, document: tl,
    navigator: { userAgent: 'node', onLine: true },
    location: { href: 'https://app.x/bep', pathname: '/bep', hostname: 'app.x', search: '', hash: '', origin: 'https://app.x', replace() {}, reload() {} },
    history: { pushState() {}, replaceState() {}, back() {}, state: null },
    frappe: { session: { user: 'thu@vagabond.invalid' }, csrf_token: 'x' },
    localStorage: khoMoi(), sessionStorage: khoMoi(), fetch: () => new Promise(() => {}),
    setTimeout: () => 0, clearTimeout() {}, setInterval: () => 0, clearInterval() {},
    requestAnimationFrame: f => f(), matchMedia: () => ({ matches: false, addEventListener() {}, addListener() {} }),
    addEventListener() {}, removeEventListener() {}, getComputedStyle: () => ({}),
    URL, URLSearchParams, Blob, Intl, TextEncoder
  };
  g.window = g; g.self = g;
  g.__api = function (m, a) {
    if (m === 'frappe.client.get_list') {
      if (a.doctype === 'Item') return Promise.resolve(MON.filter(x => ((a.filters.name || [])[1] || []).indexOf(x.name) >= 0)
        .map(x => { const o = {}; a.fields.forEach(f => { o[f] = x[f]; }); return o; }));
      if (a.doctype === 'UOM Conversion Detail') return Promise.resolve(QD.filter(x => (a.filters.parent[1] || []).indexOf(x.parent) >= 0));
      return Promise.resolve([]);
    }
    if (m === 'vagabond.nhan_hang.chi_tiet') return Promise.resolve({ don: 'DMH-GIA-1', ncc: 'NCC giả', mon: [
      { dong: 'r1', ma: 'TRAI-GIA', ten: 'Trái cây giả', dvt: 'Kg', kho: 'Kho giả', sl_dat: 18, sl_da_nhan: 0, sl_con: 18, gia: 40000, hang_can: 1, co_lo: 0 },
      { dong: 'r2', ma: 'HOP-GIA', ten: 'Hộp giả', dvt: 'Hộp', kho: 'Kho giả', sl_dat: 4, sl_da_nhan: 0, sl_con: 4, gia: 90000, hang_can: 0, co_lo: 0 }] });
    if (m === 'frappe.client.get' && a.doctype === 'Purchase Receipt') return Promise.resolve({ name: 'PNK-GIA-1', docstatus: 0, supplier: 'NCC giả',
      posting_date: '2026-12-21', items: [
        { name: 'p1', item_code: 'TRAI-GIA', item_name: 'Trái cây giả', qty: 18, uom: 'Kg', warehouse: 'Kho giả', rate: 40000 },
        { name: 'p2', item_code: 'HOP-GIA', item_name: 'Hộp giả', qty: 4, uom: 'Hộp', warehouse: 'Kho giả', rate: 90000 }] });
    return Promise.resolve({});
  };
  vm.createContext(g);
  KICH.runInContext(g);
  const chay = c => g.__k.chay(c);
  chay([
    'window.VE = [];',
    'frame = (function (f) { return function (t, html, opt) { window.VE.push(String(html || "")); return f(t, html, opt); }; })(frame);',
    'toast = function (t) { window.TOAST = t; }; busy = function () {}; back = function () {};',
    'rawCall = function (m, a) { return window.__api(m, a); };',
    'S.user = "thu@vagabond.invalid"; S.wh = ["Kho giả"]; S.roles = ["Stock User"];'
  ].join('\n'));
  return { g, chay };
}
function cuoi(a) { const ve = a.chay('window.VE'); return ve[ve.length - 1] || ''; }
const NO_NEN = [];
process.on('unhandledRejection', function (e) { NO_NEN.push(String(e && e.message)); });

(async function () {
  const kq = {};
  /* Màn Tạo phiếu: hàng cân bỏ Thùng khỏi ô chọn, mặc định Kg dù đơn vị mua mặc định còn Thùng; hộp giữ nguyên. */
  const a = appMoi();
  a.chay('S.draft = { time: "08:00", items: [] };');
  const ds = await a.chay('buildItems([{ item_code: "TRAI-GIA", qty: 1 }, { item_code: "HOP-GIA", qty: 2 }, { item_code: "TRAI-GIA" }].slice(0, 2), [])');
  const tr = ds.find(x => x.item_code === 'TRAI-GIA'), hp = ds.find(x => x.item_code === 'HOP-GIA');
  kq.tao_phieu = { dvt: tr.uom, cf: tr.cf, chon: tr.uoms.map(u => u.uom).sort().join(','), hc: tr.hc, hop_dvt: hp.uom, hop_chon: hp.uoms.map(u => u.uom).sort().join(',') };
  /* Người xin đã ghi Thùng ở bản nháp cũ: vẫn về Kg vì Thùng không còn trong ô chọn. */
  const ds2 = await a.chay('buildItems([{ item_code: "TRAI-GIA", qty: 1, uom: "Thùng" }], [])');
  kq.nhap_cu_thung = ds2[0].uom;
  /* Codex #910: mẫu 3 Thùng không thành 3 Kg: số lượng để trống, nhãn nhắc gõ lại số kí; mẫu ghi Kg giữ số;
     món thường mang đơn vị lạ vẫn về mặc định và giữ số như trước. */
  const d3 = appMoi();
  d3.chay('S.draft = { type: "Purchase", time: "08:00", items: [] };');
  const m3 = await d3.chay('buildItems([{ item_code: "TRAI-GIA", qty: 3, uom: "Thùng" }, { item_code: "HOP-GIA", qty: 2, uom: "Lốc" }], [])');
  const m4 = await d3.chay('buildItems([{ item_code: "TRAI-GIA", qty: 5, uom: "Kg" }], [])');
  kq.mau_thung = { qty: m3[0].qty, dvt: m3[0].uom, bo: m3[0].boDvt, hop_qty: m3[1].qty, hop_dvt: m3[1].uom, kg_qty: m4[0].qty, kg_bo: m4[0].boDvt };
  d3.g.__m3 = m3;
  d3.chay('S.draft.T = TYPES.Purchase; S.draft.items = window.__m3; try { scrStep3(); } catch (e) { window.LOI3 = String(e); }');
  const v3 = cuoi(d3);
  kq.mau_nhan = { nhac: v3.indexOf('mẫu ghi Thùng, gõ lại số kí') >= 0, loi: d3.chay('window.LOI3 || ""') };
  kq.nhan_gram = { chua: d3.chay('nhkNhanSo({ hc: 1, uom: "Gram", got: 0 }, 0)'), kg: d3.chay('nhkNhanSo({ hc: 1, uom: "Kg", got: 0 }, 0)') };
  /* Nhận hàng từ đơn mua: hàng cân không điền sẵn 18, nhãn nhắc cân; hộp vẫn điền sẵn 4. */
  const b = appMoi();
  await b.chay('scrNhpDon("DMH-GIA-1")'); await nghi();
  const L = b.chay('nhpD.lines');
  const v = cuoi(b);
  kq.nhan_don = { trai: L[0].got, hop: L[1].got, nhan_can: v.indexOf('Số kí cân thực nhận') >= 0, nhac: v.indexOf('cân rồi gõ số kí') >= 0,
    hop_nhan: v.indexOf('Số lượng thực nhận') >= 0 };
  /* Gõ 16,4 kí: nhãn đổi "đã cân", không báo "khác số còn lại". */
  b.chay('nhpD.lines[0].got = 16.4;');
  kq.nhan_sau_can = b.chay('nhkNhanSo(nhpD.lines[0], nhpD.lines[0].con)');
  /* Phiếu nhập nháp Thu mua tạo: cùng luật. */
  const c = appMoi();
  await c.chay('scrRecvDoc("PNK-GIA-1")'); await nghi();
  const R = c.chay('rcvD.lines');
  kq.nhan_phieu = { trai: R[0].got, hop: R[1].got, nhan_can: cuoi(c).indexOf('Số kí cân thực nhận') >= 0 };
  kq.lam_mo = { chua_can: c.chay('nhkLaKhong({ got: 0, hc: 1, ok: 0 })'), dem_ma_0: c.chay('nhkLaKhong({ got: 0, hc: 1, ok: 1 })'),
    thuong_0: c.chay('nhkLaKhong({ got: 0, hc: 0, ok: 0 })'), dong_dau: /class="ic1 zero" data-r="0"/.test(cuoi(c)) };
  kq.no_nen = NO_NEN;
  process.stdout.write(JSON.stringify(kq));
})().catch(function (e) { process.stdout.write(JSON.stringify({ loi: String(e && e.stack) })); });
