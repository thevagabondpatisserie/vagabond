/* v1035: đính uỷ nhiệm chi báo đúng kết quả tự ghi nhận; tin gộp 17:00 mở thẳng màn Rà.
 * Chạy NGUYÊN app_bep.js như trình duyệt (Codex #1008): địa chỉ thật, __boot thật, điều hướng thật.
 * Chỉ giả máy chủ ở tầng fetch và hộp chọn tệp. Dữ liệu giả. gia_lap_trang.js chỉ nạp được trang đặt
 * bánh của khách nên màn /bep nạp app ghép trên dom_gia như bill_bep_948.js.
 *   NGUON_APP=/tmp/app_cu.js node may_lam_thay_1035.js     chạy trên bản app khác
 */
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
let src = fs.readFileSync(APP, 'utf8');
const cuoi = src.lastIndexOf('\n})();');
src = src.slice(0, cuoi) + '\nwindow.__k = { chay: function (c) { return eval(c); } };' + src.slice(cuoi);
const MA = new vm.Script(src, { filename: 'app_bep.js' });
async function nghi() { for (let n = 0; n < 12; n++) { for (let i = 0; i < 80; i++) await Promise.resolve(); await new Promise(r => setImmediate(r)); } }
const khoMoi = () => { const m = {}; return { getItem: x => (x in m ? m[x] : null), setItem: (x, v) => { m[x] = String(v); }, removeItem: x => { delete m[x]; }, key: i => Object.keys(m)[i] || null, get length() { return Object.keys(m).length; } }; };
const traLoi = (status, obj) => { const t = JSON.stringify(obj); return { ok: status < 300, status, text: () => Promise.resolve(t), json: () => Promise.resolve(obj) }; };

/* Mở app tại một địa chỉ, tự khởi động như trang vừa nạp xong. */
async function mo(duong, tim, dinh, rowsRa) {
  const tl = dom.taiLieuGia(), goi = [], args = [];
  tl.addEventListener = () => {}; tl.readyState = 'complete';
  if (!tl.head) tl.head = tl.createElement('head');
  if (!tl.documentElement) tl.documentElement = tl.createElement('html');
  const vgb = tl.createElement('div'); vgb.id = 'vgb'; tl.body.appendChild(vgb);
  const taoCu = tl.createElement.bind(tl);
  tl.createElement = ten => {
    const el = taoCu(ten);
    if (ten === 'input') el.click = () => { if (el.type === 'file') { el.files = [{ size: 10, name: 'unc.jpg' }]; el.onchange(); } };
    return el;
  };
  const dia = { href: 'https://app.x' + duong + tim, pathname: duong, hostname: 'app.x', search: tim, hash: '', origin: 'https://app.x', replace() {}, reload() {} };
  const g = { console: { log() {}, warn() {}, error() {}, info() {} }, document: tl, location: dia,
    navigator: { userAgent: 'node', onLine: true, clipboard: { writeText: () => Promise.resolve() } },
    history: { pushState() {}, back() {}, state: null, replaceState(s, t, u) { if (!u) return; const x = new URL(u, dia.href); dia.href = x.href; dia.pathname = x.pathname; dia.search = x.search; } },
    frappe: { session: { user: 'gd@vagabond.invalid' }, csrf_token: 'x' }, FormData: class { append() {} },
    localStorage: khoMoi(), sessionStorage: khoMoi(), setTimeout: () => 0, clearTimeout() {}, setInterval: () => 0, clearInterval() {},
    requestAnimationFrame: f => f(), matchMedia: () => ({ matches: false, addEventListener() {}, addListener() {} }), scrollTo() {},
    addEventListener() {}, removeEventListener() {}, getComputedStyle: () => ({}), URL, URLSearchParams, Blob, Intl, TextEncoder, AbortController };
  g.window = g; g.self = g;
  g.fetch = (url, options) => {
    const m = String(url).replace(/^.*\/api\/method\//, '').split('?')[0];
    goi.push(m); args.push([m, JSON.parse(options && typeof options.body === "string" ? options.body : "{}")]);
    if (m === 'frappe.auth.get_logged_user') return Promise.resolve(traLoi(200, { message: 'gd@vagabond.invalid' }));
    if (m === 'frappe.client.get_list') return Promise.resolve(traLoi(200, { message: [] }));
    if (m === 'upload_file') return Promise.resolve(traLoi(200, { message: { name: 'TEP-GIA', file_name: 'unc.jpg', file_url: '/private/files/unc.jpg' } }));
    if (m === 'vagabond.tra_tien_app.dinh_unc') {
      return Promise.resolve(dinh instanceof Error ? traLoi(417, { exc_type: 'ValidationError', _server_messages: JSON.stringify([JSON.stringify({ message: dinh.message })]) }) : traLoi(200, { message: dinh }));
    }
    if (m === 'vagabond.ho_so_tt.chi_tiet_apptt') return Promise.resolve(traLoi(200, { message: {ho_so:{ma:'APP-GIA',loai:'NCC',trang_thai:'Nhap',tong_tien:100},dong:[],quyen:{},tep_dinh_kem:[]} }));
    if (m === 'vagabond.ho_so_tt.danh_sach_apptt') return Promise.resolve(traLoi(200, { message: {rows:[],quyen:{}} }));
    if (m === 'vagabond.ra_app.ds') return Promise.resolve(traLoi(200, { message: { rows: rowsRa || [], tong: 0, moi_luot: 5 } }));
    return Promise.resolve(traLoi(200, { message: {} }));
  };
  vm.createContext(g); MA.runInContext(g);
  await nghi();
  return { g, tl, goi, args, dia, chay: c => g.__k.chay(c), dem: m => goi.filter(x => x === m).length };
}

process.on('unhandledRejection', () => {});
let dat = 0, hong = 0;
async function ca(ten, f) { try { await f(); dat++; console.log('  DAT   ' + ten); } catch (e) { hong++; console.log('  HONG  ' + ten + '\n   ' + String(e.stack).split('\n').slice(0, 6).join('\n   ')); } }
const RA = 'vagabond.ra_app.ds', DS = 'vagabond.ho_so_tt.danh_sach_apptt';

(async () => {
  const bam = async tra => {
    const m = await mo('/bep', '', tra), nhat = [];
    m.g.__nhat = nhat;
    m.chay('toast = function (x) { window.__nhat.push("toast:" + x); }; baoTin = function (x) { window.__nhat.push("bao:" + x); }; scrHoSoTTView = function (x) { window.__nhat.push("hs:" + x); };');
    await m.chay("hsHanh('dinhunc', { ma: 'APP-GIA' })"); await nghi();
    assert.equal(m.dem('vagabond.tra_tien_app.dinh_unc'), 1, 'gọi máy chủ đúng một lần');
    return nhat;
  };
  await ca('B2b link ?mo= mở đúng hồ sơ qua APPTT, lùi về danh sách không mở lại và không gọi cửa cũ', async () => {
    const m = await mo('/ho-so-thanh-toan', '?mo=APP-GIA&buoc=Cho%20ke%20toan');
    assert.deepEqual(m.args.filter(x => x[0].includes('ho_so_tt.chi_tiet')), [['vagabond.ho_so_tt.chi_tiet_apptt', {name:'APP-GIA'}]]);
    assert(m.tl.getElementById('vgbBody').textContent.includes('Hồ sơ này đã sang bước'));
    m.chay('back()'); await nghi();
    assert.equal(m.dem(DS), 1);
    assert.equal(m.dem('vagabond.ho_so_tt.chi_tiet_apptt'), 1);
    assert.equal(m.dem('vagabond.ho_so_tt.danh_sach'), 0);
  });
  await ca('link /ho-so-thanh-toan?ra=1 tu khoi dong toi man Ra; lui ve la danh sach, khong ket lai man Ra', async () => {
    const m = await mo('/ho-so-thanh-toan', '?ra=1');
    assert.equal(m.dem(RA), 1, 'màn Rà hỏi máy chủ một lần: ' + m.goi.join(','));
    assert.equal(m.dem(DS), 0, 'không vẽ danh sách trước');
    m.chay('back()'); await nghi();
    assert.deepEqual([m.dem(RA), m.dem(DS)], [1, 1], 'lùi về danh sách');
  });
  await ca('B2b từ link Rà mở Xem vẫn qua APPTT, lùi qua màn Rà về danh sách', async () => {
    const m = await mo('/ho-so-thanh-toan', '?ra=1', null,
      [{ma:'APP-GIA',muc:'Dat',nhan:'Nên duyệt',ten:'Nhà cung cấp thử',tien:100,so_khoan:1,ky_duoc:1}]);
    const dong = m.tl.querySelector('[data-ra="xem"]'); assert(dong);
    m.tl.getElementById('vgbBody').onclick({target:dong}); await nghi();
    assert.equal(m.dem('vagabond.ho_so_tt.chi_tiet_apptt'), 1);
    assert.equal(m.dem('vagabond.ho_so_tt.chi_tiet'), 0);
    m.chay('back()'); await nghi();
    assert.equal(m.dem(RA), 2);
    m.chay('back()'); await nghi();
    assert.equal(m.dem(DS), 1);
  });
  await ca('link khong co ra=1, hay ra=1 o man khac: khong vao man Ra', async () => {
    let m = await mo('/ho-so-thanh-toan', ''); assert.deepEqual([m.dem(RA), m.dem(DS)], [0, 1]);
    m = await mo('/ho-so-thanh-toan', '?ra=10'); assert.deepEqual([m.dem(RA), m.dem(DS)], [0, 1]);
    m = await mo('/bep', '?ra=1'); assert.equal(m.dem(RA), 0);
  });
  await ca('da ghi nhan: bao Da thanh toan, but toan, thu chua gui; ve lai ho so', async () => {
    const n = await bam({ tep: [], tu_ghi_nhan: { ok: 1, but_toan: 'PE-GIA', thu: { gui: 0, vi_sao: 'chưa có email.' } } });
    const b = n.find(x => x.startsWith('bao:')) || '';
    assert(b.includes('Đã đính uỷ nhiệm chi.') && b.includes('Đã thanh toán (bút toán PE-GIA)') && b.includes('chưa có email.'), n.join('|'));
    assert(!n.some(x => x.startsWith('toast:')) && n.includes('hs:APP-GIA'), n.join('|'));
  });
  await ca('chua ghi nhan duoc: noi da dinh va ly do, khong noi da thanh toan', async () => {
    const n = await bam({ tep: [], tu_ghi_nhan: { ok: 0, vi_sao: 'Chưa thấy dòng sao kê.' } }), b = n.find(x => x.startsWith('bao:')) || '';
    assert(b.includes('Đã đính uỷ nhiệm chi, hồ sơ chờ kế toán') && b.includes('Chưa thấy dòng sao kê.') && !b.includes('Đã thanh toán'), n.join('|'));
  });
  await ca('giam doc chua duyet: chi bao da dinh', async () => {
    const n = await bam({ tep: [] });
    assert(n.some(x => x.startsWith('toast:Đã đính')) && !n.some(x => x.startsWith('bao:')), n.join('|'));
  });
  await ca('may chu loi: bao loi, khong ve lai nhu da dinh', async () => {
    const n = await bam(new Error('Tệp hỏng rồi'));
    assert(n.some(x => x.startsWith('bao:') && x.includes('Tệp hỏng rồi')) && !n.some(x => x.startsWith('hs:')), n.join('|'));
  });
  console.log(dat + ' ca dat, ' + hong + ' ca hong');
  process.exit(hong ? 1 : 0);
})();
