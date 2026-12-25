/* v1053 (anh Việt chọn 25/12/2026): giao dư, đọc phiếu giao, duyệt phần dư, máy ghép phiếu.
 * Nạp NGUYÊN app_bep.js như trang /bep (khuôn kho_nhan_chuyen_838.js), mở màn thật, bấm nút
 * thật, đọc tham số app gửi máy chủ giả. Dữ liệu giả. In JSON; thu_nhan_du_1053.py chốt.
 *
 *   node nhan_du_1053.js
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

function appMoi(may, ls0) {
  const tl = dom.taiLieuGia();
  tl.addEventListener = () => {}; tl.readyState = 'loading';
  if (!tl.head) tl.head = tl.createElement('head');
  if (!tl.documentElement) tl.documentElement = tl.createElement('html');
  const vgb = tl.createElement('div'); vgb.id = 'vgb'; tl.body.appendChild(vgb);
  const m = Object.assign({}, ls0 || {});
  const kho = () => { const x = {}; return { getItem: k => (k in x ? x[k] : null), setItem: (k, v) => { x[k] = String(v); }, removeItem: k => { delete x[k]; }, key: i => Object.keys(x)[i] || null, get length() { return Object.keys(x).length; } }; };
  const ls = { getItem: k => (k in m ? m[k] : null), setItem: (k, v) => { m[k] = String(v); }, removeItem: k => { delete m[k]; }, key: i => Object.keys(m)[i] || null, get length() { return Object.keys(m).length; } };
  const g = {
    console: { log() {}, warn() {}, error() {}, info() {} }, document: tl,
    navigator: { userAgent: 'node', onLine: true },
    location: { href: 'https://app.x/bep', pathname: '/bep', hostname: 'app.x', search: '', hash: '', origin: 'https://app.x', replace() {}, reload() {} },
    history: { pushState() {}, replaceState() {}, back() {}, state: null },
    frappe: { session: { user: 'kho@vagabond.invalid' }, csrf_token: 'x' },
    localStorage: ls, sessionStorage: kho(), fetch: () => new Promise(() => {}),
    setTimeout: () => 0, clearTimeout() {}, setInterval: () => 0, clearInterval() {},
    requestAnimationFrame: f => f(), matchMedia: () => ({ matches: false, addEventListener() {}, addListener() {} }),
    addEventListener() {}, removeEventListener() {}, getComputedStyle: () => ({}),
    URL, URLSearchParams, Blob, Intl, TextEncoder
  };
  g.window = g; g.self = g;
  g.__bao = [];
  g.__api = (fn, a) => may.goiHam(fn, a);
  vm.createContext(g);
  KICH.runInContext(g);
  const chay = c => g.__k.chay(c);
  chay('rawCall = function (m, a) { return window.__api(m, a); }; S.user = "kho@vagabond.invalid"; S.roles = ["System Manager"];' +
    'toast = function (c) { window.__bao.push(String(c)); };' +
    'confirmSheet = function () { return Promise.resolve(true); }; chonSheet = function () { return Promise.resolve(true); };');
  const tim = q => tl.body.querySelector(q);
  return {
    g, chay, tim,
    bam: async q => { const el = typeof q === 'string' ? tim(q) : q; if (!el) throw new Error('không thấy ' + q); el.click(); await nghi(); },
    chu: () => String(tl.body.innerHTML),
    bao: () => g.__bao.slice()
  };
}

const P = x => JSON.parse(JSON.stringify(x === undefined ? null : x));
function phieu(ten, don) {
  return { doctype: 'Purchase Receipt', name: ten, docstatus: 0, supplier: 'NCC-GIA', supplier_name: 'Nhà cung cấp Giả', posting_date: '2026-12-25', modified: '2026-12-25 08:00:00',
    items: [['BOT', 10], ['DUONG', 5]].map((d, i) => ({ name: ten + '-R' + (i + 1), item_code: d[0], item_name: 'Món ' + d[0], qty: d[1], uom: 'Kg', warehouse: 'Kho tổng - GIA', rate: 1000, vgb_hang_mua: 'Hãng giả ' + d[0],
      purchase_order: don, purchase_order_item: don ? don + '-' + i : '' })) };
}
function don(duyet) {
  return { name: 'DMH-GIA-DU', docstatus: 0, supplier_name: 'Nhà cung cấp Giả', ngay: '2026-12-25', hen: '2026-12-25', nhom: 'nhap', mon: [{ ma: 'BOT', ten: 'Món BOT', sl: 5, dvt: 'Kg', gia: 1000, tien: 5000 }], phieu_nhap: [], hoa_don: [],
    tong: 5000, tong_hang: 5000, ho_so: [], thue_dong: { chon: 'Không chịu thuế (KCT)', nhan: 'KCT', tien: 0, phi: 0, thieu: 0 },
    giao_du: { tu_don: 'DMH-GIA', tu_phieu: 'PNK-GIA-A', ngay: '2026-12-25', duyet_duoc: duyet, cho: 1, tra: 0, anh: ['/files/pg-gia.jpg'], anh_mon: {} } };
}
function mayChu(o) {
  const s = { goi: [] };
  s.goiHam = function (m, a) {
    s.goi.push({ m: m, a: P(a || {}) });
    if (o && o[m]) return Promise.resolve(P(o[m](a)));
    if (m === 'frappe.client.get_list') return Promise.resolve([]);
    return Promise.resolve({ dong: [], items: [], ds: [], hd: [], pnk: [] });
  };
  s.cuoi = m => { for (let i = s.goi.length - 1; i >= 0; i--) if (s.goi[i].m === m) return s.goi[i].a; return null; };
  return s;
}

async function caNhap() {
  const s = mayChu({
    'frappe.client.get': a => a.doctype === 'Purchase Receipt' ? phieu(a.name, 'DMH-GIA') : { doctype: a.doctype, name: a.name, docstatus: 1, items: [] },
    'vagabond.doc_phieu_giao.doc': () => ({ dong: { 'PNK-GIA-A-R1': { sl: 12, dvt: 'Kg', dien: 1 }, 'PNK-GIA-A-R2': { sl: 6, dvt: 'Kg', dien: 1 } }, la: [] }),
    'vagabond.nhan_hang.ghi_phieu_nhap': a => ({ phieu: 'PNK-GIA-A', canh_bao_han: [], thieu_gia: [], don_du: ['DMH-GIA-DU'], mon_du: [{ ten: 'Món BOT', sl: 5, dvt: 'Kg' }] })
  });
  const a = appMoi(s), ra = {};
  a.chay('window.__hoi = []; confirmSheet = function (t, c) { window.__hoi.push(t + "|" + c); return Promise.resolve(true); };');
  a.chay('scrRecvDoc("PNK-GIA-A")'); await nghi(); await nghi();
  const o = a.tim('[data-q="0"]'); o.value = '15'; o.onchange(); await nghi();
  ra.got = a.chay('rcvD.lines[0].got');
  ra.chu = a.chu();
  /* Chụp phiếu giao sau khi đã đếm món đầu. */
  a.chay('vxUpAnh = function () { return Promise.resolve("/files/pg-gia.jpg"); }');
  const f = a.tim('#rcvA3'); await f.onchange.call({ files: [{ name: 'pg.jpg' }] }); await nghi();
  ra.doc = P(a.chay('rcvD.lines.map(function (x) { return [x.got, x.ok ? 1 : 0]; })'));
  const g0 = s.cuoi('vagabond.doc_phieu_giao.doc'); ra.mon_gui = JSON.parse(g0.mon).map(x => x.khoa); ra.hang_gui = JSON.parse(g0.mon).map(x => x.hang);
  /* Món đầu người đếm 15, phiếu giao ghi 12: giữ 15 của người. */
  a.chay('rcvD.lines[0].pg = 0');
  await a.bam('#rcvSub'); await nghi();
  const g = s.cuoi('vagabond.nhan_hang.ghi_phieu_nhap');
  ra.gui = g ? JSON.parse(g.dong).map(d => [d.dong, d.sl, d.pg]) : null;
  ra.bao = a.chay('window.__hoi.join("\\n")');
  return ra;
}
async function caKhongDon() {
  const s = mayChu({ 'frappe.client.get': a => a.doctype === 'Purchase Receipt' ? phieu(a.name, '') : { items: [] } }), a = appMoi(s);
  a.chay('scrRecvDoc("PNK-GIA-A")'); await nghi(); await nghi();
  const o = a.tim('[data-q="0"]'); o.value = '15'; o.onchange(); await nghi();
  return a.chay('rcvD.lines[0].got');
}
async function caDuyet() {
  const xem = d => ({ 'vagabond.mua_hang.xem_po': () => don(d), 'vagabond.nhan_du.duyet': () => ({ phieu: 'PNK-GIA-DU' }), 'vagabond.nhan_du.tra_ncc': () => ({ don: 'DMH-GIA-DU' }) });
  const mo = async d => { const s = mayChu(xem(d)), a = appMoi(s); a.chay('poXem = "DMH-GIA-DU"; scrDonMuaXem()'); await nghi(); await nghi(); return { s: s, a: a }; };
  const x = await mo(1); await x.a.bam('[data-gduok]'); await nghi();
  const y = await mo(1); y.a.chay('gduHoiLyDo = function () { return Promise.resolve(GDU_LY_DO[1]); }'); await y.a.bam('[data-gdutra]'); await nghi();
  const z = await mo(0);
  return { goi: x.s.cuoi('vagabond.nhan_du.duyet'), tra: y.s.cuoi('vagabond.nhan_du.tra_ncc'),
    xac_nhan_rieng: !!x.a.tim('#bgmXn') || /Đơn đang là bản nháp/.test(y.a.chu()),
    nguoi_khac: [!!z.a.tim('[data-gduok]') || !!z.a.tim('[data-gdutra]'), /Chờ Thu mua duyệt/.test(z.a.chu())] };
}
async function caDcm() {
  const gy = [1, 2, 3, 4, 5, 6, 7, 9].map(i => ({ name: 'PNK-' + i, ngay: '2026-10-09', tien: 1000, tong: 1000, da_hoa_don: 0, so_mon: 1, so_mon_trung: 1, dong: [] }));
  const xem = chon => ({ hd: { name: 'HDM-GIA', supplier_name: 'NCC Giả', posting_date: '2026-12-20', grand_total: 1000, total: 1000, docstatus: 0, update_stock: 0, bill_no: '1' }, hddt: null, dong: [], da_noi: 0,
    phieu_da_noi: [], nhom: 'cho_doi_chieu', noi_cu: 0, goi_y: gy, may_chon: chon, may_chon_kieu: chon.length ? 'khop' : '', may_noi: 0, lam_duoc: 1, ghi_so_duoc: 0, nguong_lech: 1000,
    giao_du_cho: [{ name: 'DMH-GIA-DU', transaction_date: '2026-12-20' }] });
  const ss = { dong: [], thua: [], tien_hd: 1000, tien_pnk: 1000, lech_tien: 0, khop: 1, so_lech_dvt: 0, so_khac_ten_dvt: 0, so_noi_cu: 0, hd_da_dung: [], vuot_lech_gia_duoc: 1, nguong_lech: 1000 };
  const mo = async chon => { const a = appMoi(mayChu({ 'vagabond.doi_chieu_mua.xem': () => xem(chon), 'vagabond.doi_chieu_mua.so_sanh': () => ss })); a.chay('scrDcmXem("HDM-GIA")'); await nghi(); await nghi(); return a; };
  const a = await mo(['PNK-1', 'PNK-9']), b = await mo([]);
  return { chon: P(a.chay('dcmPhieu')), chu: a.chu(), du: [a, b].map(x => !!x.tim('[data-dcmdu="DMH-GIA-DU"]')), khong_ghep: P(b.chay('dcmPhieu')) };
}
function caCau(a) {
  const c = (got, du) => a.chay('nhkCauDu({ got: ' + got + ', uom: "Kg"' + (du == null ? '' : ', duCP: ' + du) + ' }, 10)');
  const co = (t, x) => t.indexOf(x) >= 0 ? x : t;
  return [c(10, 1), co(c(11, 1), 'trong mức'), co(c(12, 1), 'quá mức'), co(c(12, null), 'Dư ít')];
}

(async function () {
  const ra = {};
  ra.nhap = await caNhap();
  ra.khong_don = await caKhongDon();
  ra.duyet = await caDuyet();
  ra.dcm = await caDcm();
  ra.cau = caCau(appMoi(mayChu()));
  process.stdout.write(JSON.stringify(ra));
})().catch(e => { process.stderr.write(String(e && e.stack || e)); process.exit(1); });
