/* v930: màn Đơn event (Bán hàng) và Event sắp tới (Sản xuất). Nạp NGUYÊN app_bep.js như trang /bep
 * (cách bao_tri_838.js), máy chủ giả trả lời theo tên hàm. Dữ liệu giả.
 *
 *   node don_event_930.js                         in JSON kết quả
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

const HOM_NAY = '2026-12-21';
const TT = [{ k: 'xin_doi', ten: 'Khách xin đổi', mau: 'do' }, { k: 'bep_chua_xem', ten: 'Bếp chưa xem', mau: 'vang' },
  { k: 'sap_toi', ten: 'Sắp tới', mau: 'xanh' }, { k: 'da_qua', ten: 'Đã qua', mau: 'xam' }, { k: 'huy', ten: 'Đã huỷ', mau: 'xam' }];
const LOAI = [{ k: 'Teabreak', ten: 'Tea break' }, { k: 'Event - Catering', ten: 'Event' }, { k: 'Bánh thiết kế', ten: 'Bánh thiết kế riêng' }, { k: 'Khác', ten: 'Khác' }];
function don(name, ngay, gio, loai, tt, ban, xem, doi) {
  return { name: name, ma: 'EV2612-' + name.slice(-3), ten: 'Event giả ' + name.slice(-3), loai: loai, ngay: ngay, gio: gio, tt: tt,
    trang_thai: tt === 'huy' ? 'Huỷ' : 'Đang thực hiện', so_khach: 80, gia_tri: 18500000, ten_khach: 'Công ty Mẫu', sdt_khach: '0900000000',
    dia_diem: 'Q.1', ban_so: ban, bep_xem_ban: xem, cho_bep: tt === 'xin_doi' ? 1 : 0, anh: '', mon_tom_tat: 'Croissant giả 160',
    mon: [{ ma: 'BANH-GIA-1', ten: 'Croissant giả', sl: 160, dvt: 'Cái', ghi_chu: '', lam_rieng: 0, anh: '' },
      { ma: 'BANH-GIA-2', ten: 'Su kem giả', sl: 100, dvt: 'Cái', ghi_chu: '', lam_rieng: 0, anh: '' },
      { ma: '', ten: 'Trà đào bình giả', sl: 4, dvt: 'bình', ghi_chu: '', lam_rieng: 1, anh: '' }],
    doi_chua_xem: doi || [] };
}
const DS = [
  don('HDBH-2026-0005', '2026-12-28', '15:00', 'Bánh thiết kế', 'sap_toi', 1, 1),
  don('HDBH-2026-0001', '2026-12-23', '08:00', 'Teabreak', 'bep_chua_xem', 3, 2, [{ ban: 3, thay_doi: ['+20 Su kem giả (80 → 100)'] }]),
  don('HDBH-2026-0002', '2026-12-10', '17:00', 'Event - Catering', 'da_qua', 2, 2),
  don('HDBH-2026-0003', '2026-12-22', '', 'Teabreak', 'xin_doi', 2, 2),
  don('HDBH-2026-0004', '2026-12-24', '09:00', 'Event - Catering', 'huy', 1, 1)
];

function khoMoi() { const m = {}; return { getItem: k => (k in m ? m[k] : null), setItem: (k, v) => { m[k] = String(v); }, removeItem: k => { delete m[k]; }, key: i => Object.keys(m)[i] || null, get length() { return Object.keys(m).length; } }; }

function appMoi(khoChung, vai, diaChi) {
  const tl = dom.taiLieuGia();
  tl.addEventListener = () => {}; tl.readyState = 'loading';
  if (!tl.head) tl.head = tl.createElement('head');
  if (!tl.documentElement) tl.documentElement = tl.createElement('html');
  const vgb = tl.createElement('div'); vgb.id = 'vgb'; tl.body.appendChild(vgb);
  const goi = [];
  const g = {
    console: { log() {}, warn() {}, error() {}, info() {} }, document: tl,
    navigator: { userAgent: 'node', onLine: true },
    location: Object.assign({ href: 'https://app.x/bep', pathname: '/bep', hostname: 'app.x', search: '', hash: '', origin: 'https://app.x', replace() {}, reload() {} }, diaChi || {}),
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
    goi.push({ m: m.replace('vagabond.', ''), a: a });
    const sua = vai === 'sales' ? 1 : 0, bep = vai === 'bep' ? 1 : 0;
    if (['vagabond.don_event.danh_sach', 'vagabond.don_event.danh_sach_evsap'].includes(m)) return Promise.resolve({ rows: DS, dem: {}, hom_nay: HOM_NAY, tu: '2026-10-22', loai: LOAI, tt: TT, sua: sua, bep_truong: bep });
    if (['vagabond.don_event.chi_tiet', 'vagabond.don_event.chi_tiet_evsap'].includes(m)) {
      const r = DS.find(x => x.name === a.ten) || DS[1];
      const d = Object.assign({}, r, { ten_loai: 'Tea break', sales: 'Sales giả', ghi_chu_bep: '', lich_su: [{ ban: 1, viec: 'Lên đơn', thay_doi: [], luc: '2026-12-18 16:40' }],
        cho: r.tt === 'xin_doi' ? { thay_doi: ['Giờ giao (trống) → 08:00'], luc: '2026-12-21 10:00', ten_nguoi: 'Sales giả' } : null,
        khoa_sua: r.tt === 'xin_doi' ? 1 : 0, sua: sua, bep_truong: bep, bep: bep, tt_ds: TT });
      if (g.__cham) return new Promise(function (ok) { g.__nha = function () { ok(d); }; });
      return Promise.resolve(d);
    }
    if (m === 'vagabond.api.tra_mst') { const ten = (g.__mst || {})[a.mst]; return Promise.resolve(ten ? { ok: 1, ten: ten } : { ok: 0 }); }
    if (m === 'vagabond.don_event.luu') return Promise.resolve(a.ten ? { ten: a.ten, ma: 'EV2612-001', ban_so: 4 } : { ten: 'HDBH-2026-0009', ma: 'EV2612-009', ban_so: 1, moi: 1 });
    if (m === 'frappe.client.get_list' || m === 'vagabond.ghim.lay' || m === 'vagabond.khung.ds.danh_ba') return Promise.resolve([]);
    return Promise.resolve({});
  };
  vm.createContext(g);
  KICH.runInContext(g);
  const chay = c => g.__k.chay(c);
  chay([
    'window.VE = []; window.TOAST = [];',
    'frame = (function (f) { return function (t, html, opt) { window.VE.push(String(t) + "|" + String(html || "") + "|" + String((opt && opt.footer) || "") + "|" + (opt && opt.fab ? "FAB" : "")); return f(t, html, opt); }; })(frame);',
    'toast = function (m) { window.TOAST.push(String(m)); }; busy = function () {};',
    'rawCall = function (m, a) { return window.__api(m, a); };',
    'S.user = "thu@vagabond.invalid"; S.wh = ["Kho"]; S.roles = ["Sales User"];'
  ].join('\n'));
  return { g, goi, chay };
}
function cuoi(a) { const ve = a.chay('window.VE'); return ve[ve.length - 1] || ''; }

const NO_NEN = [];
process.on('unhandledRejection', function (e) { NO_NEN.push(String(e && e.message)); });
(async function () {
  const kq = {};
  const a = appMoi(khoMoi(), 'sales');
  kq.mo = [['?mo=HDBH-2026-0001', '/event-sap-toi'], ['?mo=HDBH-2026-0001', '/bep'], ['?mo=%3Cscript%3E', '/event-sap-toi'],
    ['', '/event-sap-toi'], ['?mo=HDBH-2026-0002', '/event-sap-toi/']].map(x => a.chay('evMoTuDiaChi')(x[0], x[1]));
  kq.thu = ['2026-12-23', '2026-12-28', ''].map(x => a.chay('evThuNgay')(x));
  const loc = { tt: '', loai: '', ngay: 'tu_nay', tim: '' };
  const dtt = a.chay('evDem')(DS, loc, HOM_NAY, 'tt');
  const dng = a.chay('evDem')(DS, Object.assign({}, loc, { tt: 'bep_chua_xem' }), HOM_NAY, 'ngay');
  kq.dem = { tat_ca: dtt.tat_ca, bep: dtt.bep_chua_xem, qua: dtt.da_qua || 0, ngay_khi_chon: [dng.tat_ca, dng.tu_nay, dng.da_qua || 0] };
  kq.xep = a.chay('evXep')(DS, HOM_NAY).map(x => x.name.slice(-1));
  /* Danh sách Sales: mặc định Từ hôm nay, gần nhất lên đầu, chip trạng thái từng dòng, nút +. */
  a.chay('go')(a.chay('scrDonEvent')); await nghi(); await nghi();
  const v = cuoi(a);
  kq.ds = { dong: (v.match(/data-ev="([^"]+)"/g) || []).map(x => x.slice(-2, -1)), fab: /\|FAB$/.test(v),
    chip_dong: (v.match(/class="ev-tt"/g) || []).length, xin_doi: v.indexOf('Khách xin đổi') >= 0, ba_hang: (v.match(/data-dscc="(tt|loai|ngay)\|"/g) || []).length };
  /* Form lên đơn: thiếu thì không gửi; đủ thì gửi món làm riêng không có mã. */
  a.chay('evMoSua')(null); await nghi();
  a.chay('document.getElementById("evLuu").onclick()'); await nghi();
  kq.thieu = { goi: a.goi.filter(x => x.m === 'don_event.luu').length, bao: (a.chay('window.TOAST').slice(-1)[0] || '').indexOf('Tên event') >= 0 };
  a.chay('evF.ten = "Tea break giả"; evF.ngay = "2026-12-30"; evF.gio = "08:00"; evF.so_khach = "80";' +
    'evF.mon.push({ ma: "BANH-GIA-1", ten: "Croissant giả", sl: 160, dvt: "", ghi_chu: "", lam_rieng: 0, anh: "" });' +
    'evF.mon.push({ ma: "XEN-VAO", ten: "Bánh mặn giả", sl: 80, dvt: "phần", ghi_chu: "ít cay", lam_rieng: 1, anh: "" });');
  /* v930 anh Việt 21/12: chưa chọn hồ sơ khách mà cũng không có số điện thoại thì không gửi. */
  a.chay('document.getElementById("evLuu").onclick()'); await nghi();
  kq.can_khach = { goi: a.goi.filter(x => x.m === 'don_event.luu').length, bao: (a.chay('window.TOAST').slice(-1)[0] || '').indexOf('Hồ sơ khách, mã số thuế hoặc số điện thoại') >= 0 };
  /* v930 canvas: khách công ty mới chỉ có mã số thuế, tên công ty: gửi được, gửi kèm mst và tên. */
  kq.mst = { thieu: a.chay('evThieu({ ten: "x", ngay: "2026-12-23", mon: [{ ma: "A", sl: 1 }], mst: "0100000930" })'),
    gui: a.chay('JSON.stringify([evBanGui({ mon: [], mst: "0100000930", ten_cty: "Công ty giả" }), evBanGui({ mon: [], khach_hang: "KH-1", mst: "0100000930", ten_cty: "x" })].map(function (b) { return [b.mst, b.ten_cty]; }))'),
    o: !!a.chay('document.getElementById("evMst")') };
  /* Codex #918: đổi mã số thuế thì tên máy điền theo mã cũ đổi theo mã mới; tên Sales tự gõ thì giữ. */
  a.g.__mst = { '0100000001': 'Công ty giả A', '0100000002': 'Công ty giả B' };
  const tra = async (mst) => { a.chay('evF.mst = "' + mst + '"'); await a.chay('evTraMst')(a.chay('evF')); return a.chay('evF.ten_cty'); };
  const t1 = await tra('0100000001'), t2 = await tra('0100000002'), t3 = await tra('0100000003');
  a.chay('evF.ten_cty = "Tên Sales tự gõ"'); const t4 = await tra('0100000001');
  a.chay('evF.ten_cty = ""; evF.ten_tu_tra = ""; evF.mst = ""');
  kq.doi_mst = [t1, t2, t3, t4];
  /* Danh sách phiếu yêu cầu sản xuất: đơn event còn phải làm, gần nhất trước; dòng có chip Event, mở đúng đơn. */
  /* Codex #918: đơn đã qua ngày (theo ngày máy chủ) mà còn xin đổi không vào danh sách việc phải làm. */
  const qua = Object.assign({}, DS[3], { name: 'HDBH-2026-0006', ngay: '2026-12-20' });
  const con = a.chay('mrEventCon')(DS.concat([qua]), HOM_NAY).map(r => r.name);
  const dong = a.chay('mrDongEvent')(DS[1]);
  kq.ycsx = { con: con, dong: [dong.indexOf('data-evxem="HDBH-2026-0001"') >= 0, dong.indexOf('>Event<') >= 0, dong.indexOf('Đổi bản 3') >= 0] };
  a.chay('evF.sdt_khach = "0900000001"; evF.ten_khach = "Chị Mẫu";');
  a.chay('document.getElementById("evLuu").onclick()'); await nghi(); await nghi();
  const luu = a.goi.filter(x => x.m === 'don_event.luu')[0];
  const gui = luu ? JSON.parse(luu.a.du_lieu) : { mon: [] };
  kq.luu = { ten: luu ? luu.a.ten : 'x', mon: gui.mon.map(m => [m.ma, m.lam_rieng]), dinh_xem: (cuoi(a).split('|')[0] || '') };
  /* Bếp: thẻ đổi bản 3 tô vàng đúng món đổi, nút Xuất cho event; không có nút +. */
  const b = appMoi(khoMoi(), 'bep');
  b.chay('go')(b.chay('scrEventSapToi')); await nghi(); await nghi();
  const vb = cuoi(b);
  kq.bep = { doi_ban: vb.indexOf('Đổi bản 3') >= 0, vang: (vb.match(/background:#fde68a[^>]*>100</g) || []).length, xuat: (vb.match(/data-evxuat=/g) || []).length, fab: /\|FAB$/.test(vb) };
  /* Bếp mở chi tiết đơn bản 3: nút Bếp đã xem; Sales mở thì không có. */
  b.chay('go(function () { return scrEvXem("HDBH-2026-0001"); })'); await nghi(); await nghi();
  a.chay('go(function () { return scrEvXem("HDBH-2026-0001"); })'); await nghi(); await nghi();
  /* Codex #913: thẻ bếp nhiều món, nhiều bản chưa xem vẫn gọn: 4 món, 3 dòng đổi, món đổi lên trước. */
  const nhieu = { name: 'HDBH-X', ten: 'Event lớn giả', ma: 'EV2612-099', ngay: '2026-12-23', loai: 'Teabreak', tt: 'bep_chua_xem', ban_so: 5,
    mon: Array.from({ length: 12 }, (_, i) => ({ ten: 'Món giả ' + (i + 1), sl: 10 + i })),
    doi_chua_xem: [{ ban: 5, thay_doi: ['+5 Món giả 12 (21 → 26)', 'Giờ giao 08:00 → 09:00'] }, { ban: 4, thay_doi: ['Thêm Món giả 9: 18', 'Ghi chú bếp: a', 'Số khách 80 → 90'] }] };
  const th = b.chay('evTheBep')(nhieu, { tt: [] });
  kq.gon = { mon: (th.match(/Món giả \d+ <b/g) || []).length, con_mon: th.indexOf('và 8 món nữa') >= 0, doi: th.indexOf('và 2 thay đổi nữa') >= 0,
    dau: /Món giả 12 <b style="background:#fde68a/.test(th) && th.indexOf('Món giả 12') < th.indexOf('Món giả 1 <b'), nut: (th.match(/data-ev(xem|xuat)=/g) || []).length };
  kq.da_xem = { bep: cuoi(b).indexOf('id="evDaXem"') >= 0, sales: cuoi(a).indexOf('id="evDaXem"') >= 0, sales_sua: cuoi(a).indexOf('id="evSua"') >= 0 };
  /* Link Zalo mở thẳng đơn. */
  const z = appMoi(khoMoi(), 'bep', { pathname: '/event-sap-toi', search: '?mo=HDBH-2026-0003' });
  z.chay('go')(z.chay('scrEventSapToi')); await nghi(); await nghi();
  kq.zalo = { goi: z.goi.filter(x => x.m === 'don_event.chi_tiet_evsap').map(x => x.a.ten), dong_y: cuoi(z).indexOf('id="evDongY"') >= 0 };
  /* Mạng chậm: mở đơn rồi lùi trước khi máy chủ trả lời; trả lời cũ không vẽ đè danh sách. */
  const c = appMoi(khoMoi(), 'sales');
  c.chay('go')(c.chay('scrDonEvent')); await nghi(); await nghi();
  c.g.__cham = true;
  c.chay('go(function () { return scrEvXem("HDBH-2026-0001"); })'); await nghi();
  c.chay('back()'); await nghi(); await nghi();
  const n0 = c.chay('window.VE.length');
  c.g.__nha(); await nghi(); await nghi();
  kq.cham = { ve_them: c.chay("window.VE.length") - n0 };
  /* Nháp: gõ dở đơn mới, tải lại app, mở lại từ Phiếu đang soạn dở. */
  const kho = khoMoi();
  const e = appMoi(kho, 'sales');
  e.chay('go')(e.chay('scrDonEvent')); await nghi(); await nghi();
  e.chay('evMoSua')(null); await nghi();
  e.chay('var o = document.getElementById("evTen"); o.value = "Tiệc giả nháp"; evF.ten = o.value; sdLuuNgay();');
  const f = appMoi(kho, 'sales');
  const ds = f.chay('sdDs()');
  if (ds.length) { f.chay('sdMoLai')(ds[0].khoa); await nghi(); await nghi(); await nghi(); }
  kq.nhap = { so: ds.length, loai: (ds[0] || {}).loai || '', ten: (f.chay('evF') || {}).ten || '' };
  kq.no_nen = NO_NEN;
  process.stdout.write(JSON.stringify(kq));
})().catch(function (e) { process.stderr.write(String(e && e.stack || e)); process.exit(1); });
