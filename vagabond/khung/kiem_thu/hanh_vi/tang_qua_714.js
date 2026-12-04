/* v714 (anh Việt 04/12/2026): màn Tặng quà khách VIP. Ba nút trên từng thẻ (Lên đơn Pancake, Sao chép đơn
 * tặng, Huỷ tặng), chip trạng thái đơn trên từng dòng (Chờ lên đơn, Đã lên đơn, Đã nhận, Đã huỷ, Chưa có SĐT
 * riêng), màn Lên đơn tặng xếp theo trang đặt bánh, và chuỗi sao chép rồi lên đơn.
 *
 * Nạp NGUYÊN app_bep.js như trang /bep (cách mo_ho_so_714.js), máy chủ giả trả lời theo tên hàm. Dữ liệu giả.
 *
 *   node tang_qua_714.js                    in JSON kết quả
 *   NGUON_APP=/tmp/app_bep_cu.js node ...   chạy trên app ghép của bản cũ để thấy đỏ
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


const DONG = [
  { name: 'TQV-GIA-1', ten_khach: 'Khách Giả Một', tt_tang: 'Chua tang', tt_lien_he: 'Chua lien he', huy: 0, sdt_nhan: '0900000001', sdt_khach: '', co_so_goi: 1, chua_sdt_rieng: 1, canh_bao_sdt: 'Mới có số người nhận thay, chưa có số riêng của khách.' },
  { name: 'TQV-GIA-2', ten_khach: 'Khách Giả Hai', tt_tang: 'Dang xu ly', tt_lien_he: 'Khach xac nhan', huy: 0, don_pancake: '90002', sdt_khach: '0900000002', co_so_goi: 1 },
  { name: 'TQV-GIA-3', ten_khach: 'Khách Giả Ba', tt_tang: 'Da tang', tt_lien_he: 'Khach xac nhan', huy: 0, don_pancake: '90003', sdt_khach: '0900000003', co_so_goi: 1 },
  { name: 'TQV-GIA-4', ten_khach: 'Khách Giả Bốn', tt_tang: 'Chua tang', tt_lien_he: 'Chua lien he', huy: 1, sdt_khach: '0900000004', co_so_goi: 1 }
];
const CHI_TIET = {
  'TQV-GIA-1': { name: 'TQV-GIA-1', dot: 'GIANGSINH-GIA', ten_khach: 'Khách Giả Một', phan_loai: 'Nhóm Giả', mon: [{ mon: 'MON-GIA', ten_mon: 'Bánh Giả', so_luong: 1 }],
    sdt_nhan_tho: '0900000001', dia_chi: '1 Đường Giả', ngay_giao: '2026-12-20', khung_gio: '13h - 15h', tt_tang: 'Chua tang', tt_lien_he: 'Chua lien he' },
  'TQV-GIA-2': { name: 'TQV-GIA-2', dot: 'GIANGSINH-GIA', khach: 'KH-GIA-2', ten_khach: 'Khách Giả Hai', phan_loai: 'Nhóm Giả', title_rieng: 'Chức Giả', don_vi: 'Đơn Vị Giả',
    mon: [{ mon: 'MON-GIA', ten_mon: 'Bánh Giả', so_luong: 2 }], sdt_khach_tho: '0900000002', sdt_nhan_tho: '0900000009', dia_chi: '2 Đường Giả', phuong: '84_VN129GIA',
    ngay_giao: '2026-12-21', khung_gio: '9h - 11h', nhan_tai_quay: 0, mau_loi_chuc: 'LC-GIA', sua_tay: 1, loi_chuc_sua_tay: 'Chúc mừng Giáng sinh',
    ghi_chu_van_chuyen: 'Gọi trước', don_pancake: '90002', don_pancake_id: 'id-2', don_trang_thai: 'Da len', tt_tang: 'Dang xu ly', tt_lien_he: 'Khach xac nhan', hoa_don: '' }
};
const DM = { nhom: [{ name: 'Nhóm Giả', xung_ho: 'anh' }], mau: [{ name: 'LC-GIA', ten_mau: 'Mẫu Giả' }], khung_gio: ['9h - 11h', '13h - 15h'],
  phuong: [{ ma: '84_VN129GIA', ten: 'Phường Giả', quan_cu: 'Quận Giả' }], ten_tt_tang: {}, ten_tt_lien_he: {}, bo_phan: ['Sales'], dip: [], ten_dip: {} };

function appMoi(khoChung) {
  const tl = dom.taiLieuGia();
  tl.addEventListener = () => {}; tl.readyState = 'loading';
  if (!tl.head) tl.head = tl.createElement('head');
  if (!tl.documentElement) tl.documentElement = tl.createElement('html');
  const vgb = tl.createElement('div'); vgb.id = 'vgb'; tl.body.appendChild(vgb);
  const goi = [];
  const kho = () => { const m = {}; return { getItem: k => (k in m ? m[k] : null), setItem: (k, v) => { m[k] = String(v); }, removeItem: k => { delete m[k]; }, key: i => Object.keys(m)[i] || null, get length() { return Object.keys(m).length; } }; };
  const g = {
    console: { log() {}, warn() {}, error() {}, info() {} }, document: tl,
    navigator: { userAgent: 'node', onLine: true },
    location: { href: 'https://app.x/bep', pathname: '/bep', hostname: 'app.x', search: '', hash: '', origin: 'https://app.x', replace() {}, reload() {} },
    history: { pushState() {}, replaceState() {}, back() {}, state: null },
    frappe: { session: { user: 'thu@vagabond.invalid' }, csrf_token: 'x' },
    localStorage: khoChung || kho(), sessionStorage: kho(), fetch: () => new Promise(() => {}),
    setTimeout: () => 0, clearTimeout() {}, setInterval: () => 0, clearInterval() {},
    requestAnimationFrame: f => f(), matchMedia: () => ({ matches: false, addEventListener() {}, addListener() {} }),
    addEventListener() {}, removeEventListener() {}, getComputedStyle: () => ({}),
    URL, URLSearchParams, Blob, Intl, TextEncoder
  };
  g.window = g; g.self = g;
  g.__api = function (m, a) {
    a = a || {};
    goi.push({ m: m, a: JSON.parse(JSON.stringify(a)) });
    if (m === 'vagabond.tang_qua.danh_sach') return Promise.resolve({ ds: DONG, dem: { tat_ca: 4 }, tong: {}, dot: { name: 'GIANGSINH-GIA' }, loc: 'tat_ca' });
    if (m === 'vagabond.tang_qua.danh_muc') return Promise.resolve(DM);
    if (m === 'vagabond.tang_qua.chi_tiet') return Promise.resolve(JSON.parse(JSON.stringify(CHI_TIET[a.ma])));
    if (m === 'vagabond.tang_qua.luu') return Promise.resolve({ ma: a.ma || 'TQV-GIA-MOI', ten_khach: 'x' });
    if (m === 'vagabond.tang_qua_don.len_don') return Promise.resolve({ ok: 1, ma_don: '90099', loi_nhan: 'Đã lên đơn 90099 trên Pancake.' });
    if (m === 'vagabond.tang_qua_don.huy_tang') return Promise.resolve({ ok: 1, loi_nhan: 'Đã huỷ tặng và huỷ đơn 90002 trên Pancake.' });
    return Promise.resolve({});
  };
  vm.createContext(g);
  KICH.runInContext(g);
  const chay = c => g.__k.chay(c);
  chay([
    'window.VE = [];',
    'frame = (function (f) { return function (t, html, opt) { window.VE.push({ t: String(t), html: String(html || "") + String((opt || {}).footer || "") }); return f(t, html, opt); }; })(frame);',
    'window.TOAST = []; toast = function (m) { window.TOAST.push(String(m)); };',
    'window.HOI = []; hoiCo = function (t) { window.HOI.push(String(t)); return Promise.resolve(true); };',
    'window.TRA_LOI = "Khách đi nước ngoài"; hoiChu = function (t) { window.HOI.push(String(t)); return Promise.resolve(window.TRA_LOI); };',
    'busy = function () {};',
    'rawCall = function (m, a) { return window.__api(m, a); };',
    'S.user = "thu@vagabond.invalid"; S.wh = ["Kho"]; S.roles = ["System Manager", "AP Giám đốc"];'
  ].join('\n'));
  return { g, goi, chay, tl };
}


async function moDs(khoChung) {
  const a = appMoi(khoChung);
  a.chay('tq.dot = "GIANGSINH-GIA"; tq.ten_dot = "Đợt Giả"; tq.loc = "tat_ca";');
  a.chay('go')(a.chay('scrTqDs'));
  await nghi();
  return a;
}
function cuoi(a) { const ve = a.chay('window.VE'); return ve[ve.length - 1] || {}; }
function bamNut(a, chon) {
  const n = a.tl.querySelectorAll(chon)[0];
  if (!n) throw new Error('không thấy ' + chon);
  n.click();
}
function ten(a) { return a.goi.map(x => x.m.replace('vagabond.', '')); }

process.on('unhandledRejection', function (e) { NO_NEN.push(String(e && e.message)); });
const NO_NEN = [];
(async function () {
  const kq = {};
  /* 1. Danh sách: nút và chip từng dòng. */
  let a = await moDs();
  const html = cuoi(a).html;
  const the = html.split('class="tqr').slice(1);
  kq.ds = {
    man: cuoi(a).t,
    len: the.map(t => /data-tqlen=/.test(t)), sao: the.map(t => /data-tqsc=/.test(t)), huy: the.map(t => /data-tqhuy=/.test(t)),
    chip: the.map(t => (t.match(/class="tqng [a-z]+"[^>]*>([^<]+)</g) || []).map(x => x.replace(/.*>/, ''))),
    cat_nua: /class="rg"/.test(html)
  };
  /* 2. Sao chép đơn tặng của dòng hai: màn Lên đơn tặng, chép quà, ngày giờ, lời chúc; không chép người nhận. */
  a.goi.length = 0;
  bamNut(a, '[data-tqsc="TQV-GIA-2"]'); await nghi();
  const f = a.chay('tq.form');
  const hs = cuoi(a).html;
  const muc = ['QUÀ TẶNG', 'LỜI CHÚC TRÊN THIỆP', 'CÁCH NHẬN VÀ THỜI GIAN', 'ĐỊA CHỈ GIAO', 'NGƯỜI NHẬN', 'GHI CHÚ GIAO HÀNG'].map(x => hs.indexOf(x));
  kq.sao_chep = {
    man: cuoi(a).t, goi: ten(a), che_do: a.chay('tq.cheDo'),
    chep: [f.mon.length && f.mon[0].so_luong, f.ngay_giao, f.khung_gio, f.mau_loi_chuc, f.loi_chuc_sua_tay, f.sua_tay, f.phan_loai, f.dot],
    khong_chep: [f.name || '', f.ten_khach || '', f.khach || '', f.sdt_khach_tho || '', f.sdt_nhan_tho || '', f.dia_chi || '', f.phuong || '', f.don_pancake || '', f.tt_lien_he],
    muc_dung_thu_tu: muc.every((v, i) => v > 0 && (i === 0 || v > muc[i - 1])), co_phuong: hs.indexOf('Phường giao') > 0,
    nut_len_don: /id="tqLenDonNgay"/.test(hs)
  };
  kq.sao_chep.ban_nhap = [a.chay('SD.loai || ""'), !!a.chay('SD.dk')];
  /* 2b. Codex #650 P1: điền người nhận rồi đóng trang, mở lại app trên cùng máy: bản nháp còn, mở lại
     đúng màn Lên đơn tặng với chữ đã điền. sdLuuNgay đứng thay hẹn giờ tự lưu (hẹn giờ giả không chạy). */
  {
    const may = (function () { const m = {}; return { getItem: k => (k in m ? m[k] : null), setItem: (k, v) => { m[k] = String(v); }, removeItem: k => { delete m[k]; }, key: i => Object.keys(m)[i] || null, get length() { return Object.keys(m).length; } }; })();
    const b1 = await moDs(may);
    bamNut(b1, '[data-tqsc="TQV-GIA-2"]'); await nghi();
    b1.chay('tq.form.ten_khach = "Khách Giả Nháp"; tq.form.dia_chi = "9 Đường Nháp"; sdLuuNgay();');
    const b2 = appMoi(may);
    const ds = b2.chay('sdDs()');
    if (ds.length) { b2.chay('sdMoLai')(ds[0].khoa); await nghi(); }
    kq.mo_lai = { so_nhap: ds.length, loai: (ds[0] || {}).loai, man: cuoi(b2).t, ten: b2.chay('(tq.form || {}).ten_khach || ""'),
      dia_chi: b2.chay('(tq.form || {}).dia_chi || ""'), mon: b2.chay('((tq.form || {}).mon || []).length') };
  }
  /* 3. Bấm Lên đơn Pancake khi còn thiếu người nhận: không gọi máy chủ, nói rõ thiếu gì. */
  a.goi.length = 0;
  bamNut(a, '#tqLenDonNgay'); await nghi();
  kq.thieu = { goi: ten(a), bao: a.chay('window.TOAST').slice(-1)[0] || '' };
  /* 4. Điền người nhận rồi lên đơn: lưu phiếu MỚI (ra mã) rồi lên đơn đúng mã đó, về danh sách. */
  a.chay('tq.form.ten_khach = "Khách Giả Năm"; tq.form.sdt_nhan_tho = "0900000005"; tq.form.dia_chi = "5 Đường Giả"; tq.form.phuong = "84_VN129GIA";');
  a.goi.length = 0;
  bamNut(a, '#tqLenDonNgay'); await nghi();
  const luu = a.goi.filter(x => x.m === 'vagabond.tang_qua.luu')[0];
  const du = luu ? JSON.parse(luu.a.du_lieu) : {};
  kq.len_don = {
    goi: ten(a), ma_luu: luu ? luu.a.ma : null, du_lieu: [du.dot, du.ten_khach, du.phuong, du.dia_chi, du.ngay_giao, du.khung_gio, (du.mon || []).length],
    len_ma: (a.goi.filter(x => x.m === 'vagabond.tang_qua_don.len_don')[0] || { a: {} }).a.ma,
    man_cuoi: cuoi(a).t, che_do: a.chay('tq.cheDo'), bao: a.chay('window.TOAST').slice(-1)[0] || ''
  };
  /* 5. Huỷ tặng dòng hai: hỏi lý do, gọi huy_tang, vẽ lại danh sách. */
  a = await moDs(); a.goi.length = 0;
  bamNut(a, '[data-tqhuy="TQV-GIA-2"]'); await nghi();
  const h1 = a.goi.filter(x => x.m === 'vagabond.tang_qua_don.huy_tang')[0];
  kq.huy = { hoi: a.chay('window.HOI'), goi: h1 ? [h1.a.ma, h1.a.ly_do] : null, ve_lai: ten(a).indexOf('tang_qua.danh_sach') > 0 };
  /* 6. Huỷ tặng mà bấm Thôi: không gọi gì. */
  a = await moDs(); a.chay('window.TRA_LOI = null;'); a.goi.length = 0;
  bamNut(a, '[data-tqhuy="TQV-GIA-1"]'); await nghi();
  kq.huy_thoi = ten(a);
  /* 7. Lên đơn Pancake ngay trên dòng một: mở màn Lên đơn tặng của đúng phiếu đó. */
  a = await moDs(); a.goi.length = 0;
  bamNut(a, '[data-tqlen="TQV-GIA-1"]'); await nghi();
  kq.len_dong = { man: cuoi(a).t, goi: a.goi.filter(x => x.m === 'vagabond.tang_qua.chi_tiet').map(x => x.a.ma), ten: a.chay('tq.form.ten_khach') };
  kq.no_nen = NO_NEN.splice(0);
  process.on('unhandledRejection', function () {});
  process.stdout.write(JSON.stringify(kq));
})().catch(function (e) { process.stderr.write(String(e && e.stack || e)); process.exit(1); });
