/* v926: màn chi tiết máy luôn có khung Thông tin máy đủ dòng (Hãng, Model, Số seri, Công suất, Bảo hành, Giá trị),
 * dòng trống ghi "chưa có", có nút Chụp tem để bổ sung cho Kho. Khung nạp app chép từ bao_tri_tem_889.js. Dữ liệu giả.
 *
 *   node thong_tin_may_926.js                    in JSON kết quả
 *   NGUON_APP=/tmp/app_bep_cu.js node ...        chạy trên app ghép bản khác để thấy đỏ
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

function may(name, diem, tt, con, mau) {
  return { name: name, ten_may: 'Tủ giả ' + name.slice(-1), loai: 'Tủ đông', nhom: 'Tủ lạnh, tủ đông', diem: diem, ten_diem: 'Điểm giả ' + diem, bo_phan_dung: 'Cửa hàng',
    cho_dat: 'Quầy', chu_ky_ngay: 30, anh: '', ngung: tt === 'Ngưng dùng' ? 1 : 0, tt: tt, mau: mau, con_ngay: con,
    han: con == null ? '' : '2026-12-' + String(16 + con).padStart(2, '0'), moc: '2026-11-20', cau_han: 'câu hạn giả',
    hong_luc: tt === 'Đang hỏng' ? '2026-12-15 09:00' : '' };
}
const SO = [may('TB-00001', 'Q1', 'Quá hạn', -3, 'r'), may('TB-00002', 'Q3', 'Sắp tới hạn', 2, 'w'), may('TB-00003', 'Q1', 'Đang hỏng', 9, 'r'),
  may('TB-00004', 'Q1', 'Đúng hạn', 12, 'g'), may('TB-00005', 'Q3', 'Không nhắc lịch', null, 'n')];

function khoMoi() { const m = {}; return { getItem: k => (k in m ? m[k] : null), setItem: (k, v) => { m[k] = String(v); }, removeItem: k => { delete m[k]; }, key: i => Object.keys(m)[i] || null, get length() { return Object.keys(m).length; } }; }

function appMoi(khoChung, sua) {
  const tl = dom.taiLieuGia();
  tl.addEventListener = () => {}; tl.readyState = 'loading';
  if (!tl.head) tl.head = tl.createElement('head');
  if (!tl.documentElement) tl.documentElement = tl.createElement('html');
  const vgb = tl.createElement('div'); vgb.id = 'vgb'; tl.body.appendChild(vgb);
  const goi = [];
  const g = {
    console: { log() {}, warn() {}, error() {}, info() {} }, document: tl,
    navigator: { userAgent: 'node', onLine: true },
    location: { href: 'https://app.x/bep', pathname: '/bep', hostname: 'app.x', search: '', hash: '', origin: 'https://app.x', replace() {}, reload() {} },
    history: { pushState() {}, replaceState() {}, back() {}, state: null },
    frappe: { session: { user: 'thu@vagabond.invalid' }, csrf_token: 'x' },
    localStorage: khoChung, sessionStorage: khoMoi(), fetch: () => new Promise(() => {}),
    setTimeout: () => 0, clearTimeout() {}, setInterval: () => 0, clearInterval() {},
    requestAnimationFrame: f => f(), matchMedia: () => ({ matches: false, addEventListener() {}, addListener() {} }),
    addEventListener() {}, removeEventListener() {}, getComputedStyle: () => ({}),
    URL, URLSearchParams, Blob, Intl, TextEncoder
  };
  g.window = g; g.self = g;
  g.__api = function (m, a) {
    goi.push(m.replace('vagabond.', ''));
    if (m === 'vagabond.bao_tri.cai_dat') return Promise.resolve({ diem: [{ ma: 'Q1', ten: 'Điểm giả Q1' }, { ma: 'Q3', ten: 'Điểm giả Q3' }],
      nhom: [{ ten: 'Tủ lạnh, tủ đông', loai: ['Tủ đông', 'Tủ mát'] }, { ten: 'Lò nướng', loai: ['Lò đối lưu'] }, { ten: 'Máy bếp', loai: ['Máy trộn bột'] },
        { ten: 'Dụng cụ làm bánh', loai: ['Cân điện tử'] }, { ten: 'Khác', loai: ['Khác'] }],
      loai: ['Tủ đông', 'Tủ mát', 'Lò đối lưu', 'Máy trộn bột', 'Cân điện tử', 'Khác'], nhom_co_hang: ['Tủ lạnh, tủ đông'],
      buoc: { 'Tủ đông': ['Bước tủ giả 1', 'Bước tủ giả 2'] }, buoc_nhom: { 'Lò nướng': ['Bước lò giả 1'], 'Máy bếp': ['Bước máy bếp giả'] },
      loi_hong: ['Không lạnh', 'Khác'], con_hang: ['Còn hàng, cần chuyển', 'Không còn hàng'],
      bo_phan: g.__bp || [{ ma: 'Bếp - GIẢ', ten: 'Bếp', nhom_tin: 'Bếp', mo_ta: 'Nhóm Zalo nhận tin: Bếp' }, { ma: 'Quầy - GIẢ', ten: 'Quầy', nhom_tin: 'Bán hàng', mo_ta: 'Nhóm Zalo nhận tin: Bán hàng' }],
      chu_ky: { 'Tủ đông': 30 }, sua: sua ? 1 : 0, nhac_bat: 1, hom_nay: g.__caiNgay || '2026-12-16' });
    if (m === 'vagabond.bao_tri.doc_tem') { g.__tem = a; return Promise.resolve({ ten_may: 'Tủ đông tem giả', hang: 'Hãng tem', model: 'MG-1', bao_hanh_toi: '2027-06-30' }); }
    if (m === 'vagabond.bao_tri.danh_sach') return Promise.resolve({ ds: SO, hom_nay: '2026-12-16' });
    if (m === 'vagabond.bao_tri.chi_tiet') {
      const d = Object.assign({}, SO.find(x => x.name === a.name), g.__them || {}, { ghi: [], chi_phi_nam: 0, lan_sua_nam: 0, nam: 2026, sua: sua ? 1 : 0, tho: '', ten_tho: '' });
      if (g.__cham) return new Promise(function (ok) { g.__nha = function () { ok(d); }; });
      return Promise.resolve(d);
    }
    if (m === 'vagabond.bao_tri.luu_may') g.__luu = JSON.parse(a.du_lieu || '{}');
    if (m === 'vagabond.bao_tri.luu_may' || m === 'vagabond.bao_tri.ghi') {
      const goc = SO.find(x => x.name === a.name) || SO[3];
      const r = Object.assign({}, goc, { name: a.name || 'TB-00009', ten_may: 'Đã lưu ' + (a.name || 'mới'), ghi: [], chi_phi_nam: 0, lan_sua_nam: 0, nam: 2026, sua: sua ? 1 : 0, tho: '', ten_tho: '' });
      if (g.__chamLuu) return new Promise(function (ok) { g.__nhaLuu = function () { ok(r); }; });
      return Promise.resolve(r);
    }
    if (m === 'frappe.client.get_list' || m === 'vagabond.ghim.lay' || m === 'vagabond.khung.ds.danh_ba') return Promise.resolve([]);
    return Promise.resolve({});
  };
  vm.createContext(g);
  KICH.runInContext(g);
  const chay = c => g.__k.chay(c);
  chay([
    'window.VE = [];',
    'frame = (function (f) { return function (t, html, opt) { window.VE.push(String(t) + "|" + String(html || "") + "|" + String((opt && opt.footer) || "")); return f(t, html, opt); }; })(frame);',
    'toast = function (t) { window.TOAST = t; }; busy = function () {};',
    'window.SH = []; sheet = function (t, items, cur, onPick) { window.SH.push({ t: t, items: items, cur: cur, onPick: onPick }); };',
    'tbiChupAnh = async function () { return "/files/tem-gia.jpg"; };',
    'rawCall = function (m, a) { return window.__api(m, a); };',
    'S.user = "thu@vagabond.invalid"; S.wh = ["Kho"]; S.roles = ["Stock User"];'
  ].join('\n'));
  return { g, goi, chay };
}
function cuoi(a) { const ve = a.chay('window.VE'); return ve[ve.length - 1] || ''; }
function nut(a) { const v = cuoi(a); return { sua: v.indexOf('id="tbiSua"') >= 0, vs: v.indexOf('id="tbiVs"') >= 0, hong: v.indexOf('id="tbiHong"') >= 0 }; }

process.on('unhandledRejection', function (e) { NO_NEN.push(String(e && e.message)); });
const NO_NEN = [];
function sh(a) { const s = a.chay('window.SH'); return s[s.length - 1] || null; }
async function moCt(sua, them) {
  const a = appMoi(khoMoi(), sua);
  a.g.__them = them;
  await a.chay('tbiCai()');
  a.chay('window.__mo = async function () { TBI.d = await api("vagabond.bao_tri.chi_tiet", { name: "TB-00004" }); scrTbiCt(); }');
  await a.chay('window.__mo()'); await nghi();
  return a;
}
function chuoi(v, re) { return (v.match(re) || []).length; }
(async function () {
  const kq = {};
  /* Máy chỉ có hãng (như tủ mát anh chụp 21/12): đủ 6 dòng, 5 dòng "chưa có", nút chụp tem bấm được và mở form sửa. */
  const a = await moCt(true, { hang: 'HÃNG GIẢ', model: '', so_seri: '', cong_suat: '', bao_hanh_toi: '', gia_tri: 0, anh_tem: '' });
  let v = cuoi(a);
  kq.chi_hang = { khung: v.indexOf('Thông tin máy · thiếu 5 dòng') >= 0, chua_co: chuoi(v, />chưa có</g), hang: v.indexOf('HÃNG GIẢ') >= 0,
    nut: v.indexOf('id="tbiBoSung"') >= 0 && v.indexOf('Chụp tem để bổ sung') >= 0 };
  const so = a.chay('window.VE.length');
  a.chay('document.getElementById("tbiBoSung").onclick()'); await nghi();
  kq.bam_bo_sung = { mo_form: a.chay('window.VE.length') > so && /id="tbiAnhTem"/.test(cuoi(a)), hang_giu: a.chay('TBI.f && TBI.f.hang') };
  /* Máy đủ thông tin: hiện từng giá trị, ảnh tem bấm xem được, không còn nút bổ sung. */
  const b = await moCt(true, { hang: 'HÃNG GIẢ', model: 'MG-9', so_seri: 'SR-GIA-9', cong_suat: '350 W', bao_hanh_toi: '2099-01-01', gia_tri: 12000000, anh_tem: '/files/tem-gia-9.jpg' });
  v = cuoi(b);
  kq.du = { chua_co: chuoi(v, />chưa có</g), seri: v.indexOf('SR-GIA-9') >= 0, model: v.indexOf('MG-9') >= 0, cs: v.indexOf('350 W') >= 0,
    bh: v.indexOf('Còn bảo hành tới 01/01/2099') >= 0, gt: v.indexOf('12.000.000 đ') >= 0 || v.indexOf('12,000,000 đ') >= 0,
    anh_tem: v.indexOf('href="/files/tem-gia-9.jpg"') >= 0, nut: v.indexOf('id="tbiBoSung"') >= 0, thieu: v.indexOf('· thiếu') >= 0 };
  /* Người không có quyền sửa: thấy "chưa có" và câu nhắc, không có nút. */
  const c = await moCt(false, { hang: '', model: '', so_seri: '', cong_suat: '', bao_hanh_toi: '', gia_tri: 0, anh_tem: '' });
  v = cuoi(c);
  kq.khong_sua = { chua_co: chuoi(v, />chưa có</g), nut: v.indexOf('id="tbiBoSung"') >= 0, nhac: v.indexOf('Kho hoặc quản lý bổ sung') >= 0 };
  /* Có ảnh tem nhưng còn thiếu: nút đổi chữ Bổ sung thông tin. */
  const e = await moCt(true, { hang: 'HÃNG GIẢ', model: '', so_seri: '', cong_suat: '', bao_hanh_toi: '', gia_tri: 0, anh_tem: '/files/tem-gia-1.jpg' });
  kq.co_tem_thieu = cuoi(e).indexOf('>Bổ sung thông tin</button>') >= 0;
  /* Phép thuần: giá trị 0 và bảo hành rỗng là thiếu; thứ tự dòng cố định. */
  const dong = e.chay('tbiDongThongTin')({ hang: 'H', gia_tri: 0, bao_hanh_toi: '2026-12-15' }, '2026-12-16');
  /* Anh Việt 21/12: mã TB hiện ngay dưới tên máy trên màn chi tiết và trên từng dòng danh sách. */
  kq.ma_tb = { ct: /<b[^>]*>TB-00004<\/b> · /.test(cuoi(e)) };
  await e.chay('scrTbi()'); await nghi(); await nghi();
  const dsV = cuoi(e), dongs = (dsV.match(/data-tbimo="[^"]+"/g) || []).map(x => x.slice(12, -1));
  kq.ma_tb.ds = dongs.length > 0 && dongs.every(m => new RegExp('<b[^>]*>' + m + '<\\/b> · ').test(dsV));
  kq.thuan = dong.map(x => x.nhan + (x.thieu ? ':-' : ':' + x.gt)).join('|');
  kq.no_nen = NO_NEN;
  process.stdout.write(JSON.stringify(kq));
})().catch(function (e) { process.stdout.write(JSON.stringify({ loi: String(e && e.stack || e) })); process.exit(1); });
