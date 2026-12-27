/* v1073: chạy NGUYÊN app_bep.js, chỉ giả máy chủ ở tầng fetch (khuôn bill_bep_948.js).
   Chốt: chọn Chụp hình thì máy điền Marketing và kho của bếp, đổi lại thì trả đúng giá trị cũ; phiếu bán gửi
   như trước, không mang mục đích; link tin mở thẳng phiếu; nút soạn chỉ hiện khi soạn được; phiếu chụp hình
   không có nút giao hàng; Bảng bếp ghi rõ không bán.
     NGUON_APP=/tmp/app_cu.js node chup_hinh_1073.js */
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
const MON = '[{item_code:"GIA-A",item_name:"Bánh Thử, size 16cm",qty:1,uom:"Cái",stock_uom:"Cái",cf:1,time:"10:00",note:""}]';

(async () => {
  /* 1. Lập phiếu. */
  let m = nap();
  m.chay('reset(scrHome)'); await nghi();
  m.chay('startDraft(TYPES.Manufacture); S.draft.set_warehouse = "Quầy Thử - TV"; S.draft.bep_nhan = "Cả hai bếp"; scrStep1()'); await nghi();
  assert(m.html().includes('Kho nhận bánh'), 'phiếu bán vẫn chọn kho nhận');
  await m.bam('[data-md="marketing"]');
  assert(!m.html().includes('Kho nhận bánh') && m.html().includes('KHÔNG BÁN'), 'chụp hình thì không hỏi kho nhận');
  assert.deepEqual(m.chay('[S.draft.bo_phan, S.draft.bep_nhan, S.me.bo_phan]'), ['Marketing - TV', '', 'Cửa hàng - TV'], 'máy điền Marketing, bỏ chọn cả hai bếp, không đổi bộ phận của tài khoản');
  await m.bam('#t1next'); assert(m.tin.pop().includes('bếp nhận'), 'phải chọn một bếp');
  await m.bam('[data-md=""]');
  assert.deepEqual(m.chay('[S.draft.vgb_muc_dich, S.draft.bo_phan, S.draft.set_warehouse]'), ['', 'Cửa hàng - TV', 'Quầy Thử - TV'], 'đổi lại Bán thì trả giá trị cũ');
  await m.bam('[data-md="marketing"]');
  m.chay('S.draft.bep_nhan = "Bếp Baker"; chupDat(S.draft, true); S.draft.items = ' + MON + '; scrStep4()'); await nghi();
  assert(m.html().includes('Chụp hình, không bán') && m.html().includes('Bếp Baker'), 'xem lại nói rõ');
  const guiDi = async () => { const n = m.goi.length; await m.chay('saveDraft(0)'); await nghi(); return m.goi.slice(n).filter(x => x[0] === 'frappe.client.insert')[0][1].doc; };
  let d = await guiDi();
  assert.deepEqual([d.vgb_muc_dich, d.set_warehouse, d.items[0].warehouse, d.bo_phan_yeu_cau, d.custom_bep_nhan], ['marketing', 'Baker - Thành phẩm - TV', 'Baker - Thành phẩm - TV', 'Marketing', 'Bếp Baker']);
  m.chay('startDraft(TYPES.Manufacture); S.draft.set_warehouse = "Quầy Thử - TV"; S.draft.bep_nhan = "Bếp Pastry"; S.draft.items = ' + MON);
  d = await guiDi();
  assert.deepEqual(['vgb_muc_dich' in d, d.set_warehouse], [false, 'Quầy Thử - TV'], 'phiếu bán gửi như trước');

  /* 2. Mở từ tin Zalo; khối phiếu xuất dùng. */
  m = nap('?mo=YCSX-GIA-1');
  const mr = { name: 'YCSX-GIA-1', docstatus: 1, status: 'Pending', material_request_type: 'Manufacture', vgb_muc_dich: 'marketing', custom_bep_nhan: 'Bếp Pastry',
    set_warehouse: 'Quầy Thử - TV', owner: 'x', items: [{ name: 'd1', item_code: 'GIA-A', item_name: 'Bánh Thử', qty: 1, uom: 'Cái', stock_qty: 1 }] };
  m.kho.mr = mr;
  m.kho['vagabond.banh_chup_hinh.tinh_trang'] = { phieu: [], con: 1, soan_duoc: 0 };
  m.chay('reset(scrHome)'); await nghi();
  m.chay("vgbGo('Manufacture')"); await nghi(); await nghi(); await nghi();
  const khoi = () => m.tl.getElementById('mrChup').innerHTML;
  assert(m.html().includes('Chụp hình, không bán'), 'link mở thẳng phiếu');
  assert(khoi().includes('khi bếp làm xong') && !khoi().includes('mrChupSoan'), 'kho chưa có bánh thì không có nút soạn');
  assert(!m.tl.getElementById('vGiao'), 'không có nút giao hàng');
  m.kho['vagabond.banh_chup_hinh.tinh_trang'] = { phieu: [{ name: 'PXD-GIA-0', tt: 'Đã bỏ' }], con: 1, soan_duoc: 1 };
  m.kho['vagabond.banh_chup_hinh.soan'] = { name: 'PXD-GIA-1' };
  await m.chay('mrChupVe("YCSX-GIA-1")'); await nghi();
  m.kho['vagabond.banh_chup_hinh.tinh_trang'] = { phieu: [{ name: 'PXD-GIA-1', tt: 'Chờ ghi sổ' }], con: 0, soan_duoc: 0 };
  m.tl.getElementById('mrChupSoan').onclick(); await nghi(); await nghi();
  assert.equal(m.goi.filter(x => x[0] === 'vagabond.banh_chup_hinh.soan').length, 1);
  assert(khoi().includes('PXD-GIA-1') && khoi().includes('Chờ ghi sổ') && !khoi().includes('mrChupSoan'), 'soạn xong hiện phiếu, hết nút');
  mr.vgb_muc_dich = '';
  m.chay('scrMRView("YCSX-GIA-1", TYPES.Manufacture)'); await nghi(); await nghi();
  assert(!m.tl.getElementById('mrChup') && m.tl.getElementById('vGiao'), 'phiếu bán giữ nút giao hàng, không có khối xuất dùng');

  /* 3. Bảng bếp. */
  m.kho.ds = { 'Material Request': [{ name: 'YCSX-GIA-1', vgb_muc_dich: 'marketing', custom_bep_nhan: 'Bếp Pastry', set_warehouse: 'Pastry - Thành phẩm - TV' }, { name: 'YCSX-GIA-2', custom_bep_nhan: 'Bếp Pastry', set_warehouse: 'Quầy Thử - TV' }],
    'Material Request Item': [{ name: 'd1', parent: 'YCSX-GIA-1', item_code: 'GIA-A', item_name: 'Bánh Thử', qty: 1, uom: 'Cái' }, { name: 'd2', parent: 'YCSX-GIA-2', item_code: 'GIA-A', item_name: 'Bánh Thử', qty: 3, uom: 'Cái' }] };
  m.chay('go(scrKitchen)'); await nghi(); await nghi(); await nghi();
  assert.equal((m.html().match(/Marketing chụp hình, không bán/g) || []).length, 1, 'dòng món nói phần nào không bán');
  assert.equal((m.html().match(/>Chụp hình, không bán</g) || []).length, 1, 'phiếu chụp hình có nhãn, phiếu bán không');
  assert(m.html().includes('Quầy Thử'), 'phiếu bán giữ tên kho');
  console.log('{}');
})().catch(e => { console.error(e && e.stack || e); process.exit(1); });
