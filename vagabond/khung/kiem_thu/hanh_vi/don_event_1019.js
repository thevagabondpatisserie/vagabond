/* v1019: đơn event đợt 2 (bánh công ty làm từ món có sẵn, việc các bộ phận, tiền). Nạp NGUYÊN app_bep.js như trang /bep
 * (cách bao_tri_838.js), máy chủ giả trả lời theo tên hàm. Dữ liệu giả.
 *
 *   node don_event_1019.js                        in JSON kết quả
 *   NGUON_APP=/tmp/app_bep_cu.js node ...         chạy trên app ghép bản khác để thấy đỏ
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

const DON = {
  name: 'HDBH-2026-0001', ma: 'EV2612-001', ten: 'Tea break giả', loai: 'Teabreak', ngay: '2026-12-30', gio: '08:00', tt: 'sap_toi',
  trang_thai: 'Đang thực hiện', so_khach: 80, gia_tri: 30000000, khach_hang: 'KH-GIA', ten_khach: 'Công ty Mẫu', sdt_khach: '0900000000',
  ban_so: 3, bep_xem_ban: 3, cho_bep: 0, co_in: 1, noi_dung_in: 'Logo công ty giả', brief_in: '', ten_loai: 'Tea break', sales: 'Sales giả',
  ghi_chu_bep: '', lich_su: [], cho: null, khoa_sua: 0, sua: 1, bep_truong: 0, bep: 0, tt_ds: [], ke_toan: 0,
  mon: [{ ma: '', ten: 'Bûche giả cỡ 1/3', sl: 300, dvt: 'cái', ghi_chu: '', lam_rieng: 1, anh: '', mon_goc: 'BANH-GOC', ten_goc: 'Bûche giả', ty_le: 0.3333, hop: 'HOP-GIA', ten_hop: 'Hộp giả' }],
  bo_phan: ['thu_mua'],
  viec: [{ bp: 'bep', ten: 'Bếp', xong: 1, tt: 'Đã xem bản 3', nut: [] },
    { bp: 'thu_mua', ten: 'Thu mua', xong: 0, tt: 'Kiểm hộp, nguyên liệu', nut: ['du_hang', 'da_dat'] },
    { bp: 'mkt', ten: 'Marketing', xong: 0, tt: 'Chưa giao brief', nut: ['giao_brief'] },
    { bp: 'ke_toan', ten: 'Kế toán', xong: 0, tt: 'Kiểm giá, thông tin xuất hoá đơn', nut: ['da_kiem'] }],
  nhu_cau: [{ ma: 'HOP-GIA', ten: 'Hộp giả', can: 300, ton: 120, dvt: 'cái', thieu: 1, loai: 'hop', anh: '' }],
  tien: { gia_tri: 30000000, da_ghi_so: 10000000, cho_ghi_so: 3000000, con: 17000000,
    phieu: [{ ma: 'PTHD-GIA-1', so_tien: 15000000, da_thu: 10000000, tt: 'Chờ thu', ngay: '2026-12-24' }],
    nap: [{ ma: 'PE-GIA-1', so_tien: 3000000, da_ghi: 0, cach: 'Tiền mặt', ngay: '2026-12-24' }] }
};
const NGUON = [{ ma: 'ck_cty', nhan: 'Chuyển khoản công ty' }, { ma: 'tien_mat', nhan: 'Tiền mặt' }, { ma: 'the_payoo', nhan: 'Quẹt thẻ' }, { ma: 'gd_thu_ho', nhan: 'TK Giám đốc thu hộ' }];
const XUAT = { hop_dong: 'HDBH-2026-0001', ten: 'Tea break giả', goi_y: [
  { ma: 'BOT-GIA', ten: 'Bột giả', dvt: 'g', sl: 2000, ton_kho: { 'Kho A': 1500 } },
  { ma: 'HOP-GIA', ten: 'Hộp giả', dvt: 'cái', sl: 12, ton_kho: {} }] };

function khoMoi() { const m = {}; return { getItem: k => (k in m ? m[k] : null), setItem: (k, v) => { m[k] = String(v); }, removeItem: k => { delete m[k]; }, key: i => Object.keys(m)[i] || null, get length() { return Object.keys(m).length; } }; }

function appMoi() {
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
    frappe: { session: { user: 'thu@vagabond.invalid' }, csrf_token: 'x' },
    localStorage: khoMoi(), sessionStorage: khoMoi(), fetch: () => new Promise(() => {}),
    setTimeout: () => 0, clearTimeout() {}, setInterval: () => 0, clearInterval() {},
    requestAnimationFrame: f => f(), matchMedia: () => ({ matches: false, addEventListener() {}, addListener() {} }),
    addEventListener() {}, removeEventListener() {}, getComputedStyle: () => ({}),
    URL, URLSearchParams, Blob, Intl, TextEncoder
  };
  g.window = g; g.self = g;
  g.__api = function (m, a) {
    goi.push({ m: m.replace('vagabond.', ''), a: a });
    if (m === 'vagabond.don_event.chi_tiet') return Promise.resolve(JSON.parse(JSON.stringify(DON)));
    if (m === 'vagabond.don_event.tinh_mon') return Promise.resolve({ co: '1/3', so_nvl: 2, von_cai: 45000, von_hop: 5000, goi_y_cai: 120000 });
    if (m === 'vagabond.tra_truoc_khach.cai_dat') return Promise.resolve({ nguon: NGUON });
    if (m === 'frappe.client.get_list' || m === 'vagabond.ghim.lay' || m === 'vagabond.khung.ds.danh_ba') return Promise.resolve([]);
    return Promise.resolve({});
  };
  vm.createContext(g);
  KICH.runInContext(g);
  const chay = c => g.__k.chay(c);
  chay([
    'window.VE = []; window.TOAST = [];',
    'frame = (function (f) { return function (t, html, opt) { window.VE.push(String(t) + "|" + String(html || "") + "|" + String((opt && opt.footer) || "")); return f(t, html, opt); }; })(frame);',
    'toast = function (m) { window.TOAST.push(String(m)); }; busy = function () {};',
    'rawCall = function (m, a) { return window.__api(m, a); };',
    'S.user = "thu@vagabond.invalid"; S.wh = ["Kho A", "Kho B"]; S.roles = ["Sales User"];'
  ].join('\n'));
  return { g, goi, chay };
}
function cuoi(a) { const ve = a.chay('window.VE'); return ve[ve.length - 1] || ''; }

const NO_NEN = [];
process.on('unhandledRejection', function (e) { NO_NEN.push(String(e && e.message)); });
(async function () {
  const kq = {};
  const a = appMoi();
  /* Form: chọn bánh gốc qua ô tìm món (giả chọn ngay), tên máy đặt theo cỡ, máy tính giá vốn. */
  a.chay('evMoSua')(null); await nghi();
  a.chay('evF.mon.push({ ma: "", ten: "", sl: 300, dvt: "phần", ghi_chu: "", lam_rieng: 1, anh: "" });');
  a.chay('evChonMon = function (f, ve, chon) { chon({ ma: "BANH-GOC", ten: "Bûche giả", anh: "" }); };');
  a.chay('evChonGoc')(a.chay('evF'), 0, function () {}); await nghi();
  const m0 = a.chay('evF.mon[0]');
  kq.goc = { ten: m0.ten, dvt: m0.dvt, tinh: a.goi.some(x => x.m === 'don_event.tinh_mon' && x.a.mon_goc === 'BANH-GOC' && x.a.ty_le === 0.3333) };
  a.chay('evDoiCo(evF.mon[0], 0.25)');
  const c1 = a.chay('evF.mon[0].ten');
  a.chay('evF.mon[0].ten = "Bûche công ty giả"; evDoiCo(evF.mon[0], 0.5); evDoiCo(evF.mon[0], 0.25)');
  kq.co = [c1, a.chay('evF.mon[0].ten')];
  a.chay('evF.mon[0].hop = "HOP-GIA"; evF.mon.push({ ma: "BANH-GIA-1", ten: "Croissant giả", sl: 100, dvt: "cái", ghi_chu: "", lam_rieng: 0, anh: "", mon_goc: "X", ty_le: 0.5, hop: "Y" });');
  kq.gui = JSON.parse(a.chay('JSON.stringify(evBanGui(evF).mon.map(function (m) { return [m.ma, m.mon_goc, m.ty_le, m.hop]; }))'));
  kq.in = a.chay('evThieu({ ten: "x", ngay: "2026-12-30", khach_hang: "KH", mon: [{ ma: "A", sl: 1 }], co_in: 1, noi_dung_in: " " })').indexOf('Nội dung in logo, thiệp') >= 0
    && a.chay('evThieu({ ten: "x", ngay: "2026-12-30", khach_hang: "KH", mon: [{ ma: "A", sl: 1 }], co_in: 0, noi_dung_in: "" })').length === 0;
  /* Màn đơn: người Thu mua thấy nút của Thu mua, không thấy nút Kế toán; bấm gửi đúng bản. */
  const b = appMoi();
  b.chay('go(function () { return scrEvXem("HDBH-2026-0001"); })'); await nghi(); await nghi();
  const v = cuoi(b);
  b.chay('document.querySelector(\'[data-evbp="du_hang"]\').click()'); await nghi(); await nghi();
  const bam = b.goi.filter(x => x.m === 'don_event.bo_phan_bam')[0];
  kq.bp = { du_hang: v.indexOf('data-evbp="du_hang"') >= 0, da_kiem: v.indexOf('data-evbp="da_kiem"') >= 0, goi: bam ? bam.a : null };
  kq.tien = { con: v.indexOf('Còn phải thu') >= 0 && v.indexOf(b.chay('money(17000000)')) >= 0, de_nghi: v.indexOf('data-evbp="de_nghi"') >= 0,
    ghi_tra: v.indexOf('data-evbp="ghi_tra"') >= 0, ghi_so: v.indexOf('data-evbp="ghi_so"') >= 0 };
  /* Ghi khách đã trả: mở màn Nạp tiền trả trước gắn đơn. */
  const c = appMoi();
  c.chay('go(function () { return scrEvXem("HDBH-2026-0001"); })'); await nghi(); await nghi();
  c.chay('document.querySelector(\'[data-evbp="ghi_tra"]\').click()'); await nghi(); await nghi();
  const vn = cuoi(c);
  c.chay('sdtNap.nguon = "tien_mat"; xacNhan = function () { return Promise.resolve(true); };');
  c.chay('document.getElementById("sdtLuuNap").onclick()'); await nghi(); await nghi();
  const tao = c.goi.filter(x => x.m === 'tra_truoc_khach.tao_phieu_nap')[0];
  kq.nap = { tieu_de: vn.split('|')[0] === 'Ghi khách đã trả · EV2612-001', gd: vn.indexOf('data-sdtng="gd_thu_ho"') >= 0,
    don_event: tao ? tao.a.don_event : '', so_tien: tao ? tao.a.so_tien : 0 };
  /* Xuất cho event: máy điền sẵn theo kho đang chọn. */
  a.chay('localStorage.setItem("vgb_tiec_kho", "Kho A")');
  a.chay('go = function () {};');
  a.chay('tcMoXuat')(XUAT);
  kq.xuat = a.chay('tcX.dong').map(x => [x.ma, x.sl, x.ton]);
  kq.brief = b.chay('evBriefSan')(DON).tu_viec;
  /* Codex #1012: 30 nguyên liệu, hai món thiếu nằm cuối. Chỉ ba dòng hiện sẵn, món thiếu đứng đầu, còn lại sau nút Xem thêm. */
  const NC = Array.from({ length: 30 }, (x, i) => ({ ma: 'NL-' + i, ten: 'NLGIA' + i + '.', can: 10, ton: i > 27 ? 1 : 20, dvt: 'g', thieu: i > 27 ? 1 : 0, loai: 'nvl', anh: '' }));
  const vnc = b.chay('evViecHtml')(Object.assign({}, DON, { nhu_cau: NC })), tach = vnc.split('<details');
  kq.gon = { hien: (tach[0].match(/NLGIA\d+\./g) || []), tat_ca: (vnc.match(/NLGIA\d+\./g) || []).length, dem: vnc.indexOf('30 món, thiếu 2') >= 0, nut: vnc.indexOf('Xem thêm 27 món') >= 0,
    it: b.chay('evViecHtml')(DON).indexOf('<details') < 0 };
  kq.no_nen = NO_NEN;
  process.stdout.write(JSON.stringify(kq));
})().catch(function (e) { process.stderr.write(String(e && e.stack || e)); process.exit(1); });
