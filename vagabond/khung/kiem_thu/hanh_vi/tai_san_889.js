/* v889: bàn giao tài sản cho nhân viên (gộp PR #846). Nạp NGUYÊN app_bep.js, máy chủ giả.
 * Khung chép từ bao_tri_tem_889.js. Dữ liệu giả.
 *   NGUON_APP=/tmp/app_cu.js node tai_san_889.js   chạy trên app cũ để thấy đỏ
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
    if (m === 'vagabond.bao_tri.luu_huong_dan') { g.__hd = a; return Promise.resolve({ name: a.name, ghi: [], ban_giao: {}, sua: 1, huong_dan: JSON.parse(a.du_lieu), huong_dan_ban: 'B2' }); }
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
      if (g.__chiTietLoi) return Promise.reject(new Error(g.__chiTietLoi));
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
    if (m === 'vagabond.tai_san_ban_giao.ds_nhan_vien') return Promise.resolve([{ ma: 'HR-EMP-GIA-2', ten: 'Nhân viên Giả Hai', phu: 'Marketing' }]);
    if (m === 'vagabond.tai_san_ban_giao.ban_giao') { g.__giao = JSON.parse(a.du_lieu); g.__giaoMay = a.may; return Promise.resolve({ cho: { ma: 'BG-GIA-2', ho_ten: 'Nhân viên Giả Hai', giao_luc: '2026-12-17 09:00', ten_nguoi_giao: 'Kho giả' }, huy_duoc: 1, lich_su: [] }); }
    if (m === 'vagabond.tai_san_ban_giao.cua_toi' && g.__cuaToi) return Promise.resolve(g.__cuaToi);
    if (m === 'vagabond.tai_san_ban_giao.cua_toi') return Promise.resolve({ cho_nhan: [{ ma: 'BG-GIA-2', may: 'TB-00004', ten_may: 'Máy ảnh giả', ten_nguoi_giao: 'Kho giả', giao_luc: '2026-12-17 09:00', gia_tri: 38000000, mon_kem: ['Sạc', '2 pin'], han_tra: '' }],
      dang_giu: [], da_tra: [], cam_ket: ['Điều giả 1', 'Điều giả 2', 'Điều giả 3', 'Điều giả 4', 'Điều giả 5'] });
    if (m === 'vagabond.tai_san_ban_giao.nhan') { g.__nhan = a; return Promise.resolve(g.__kqNhan || {}); }
    if (m === 'vagabond.tai_san_ban_giao.thu_ve') { g.__thu = JSON.parse(a.du_lieu); return Promise.resolve({ lich_su: [] }); }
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
function sh(a) { const s = a.chay('window.SH'); return s[s.length - 1] || null; }
const NO_NEN = [];
process.on('unhandledRejection', function (e) { NO_NEN.push(String(e && e.message)); });
const DANG = { ma: 'BG-GIA-1', may: 'TB-00004', ho_ten: 'Nhân viên Giả Một', ho_so: 'HSNS-GIA-1', nhan_luc: '2026-12-01 10:00', han_tra: '', mon_kem: ['Sạc', '2 pin'], tt: 'Đang giữ', mau: 'g' };
(async function () {
  const kq = {};
  /* 1. Chi tiết máy: khối Người giữ, bấm người mở hồ sơ nhân sự; Kho thấy Chuyển người khác, Thu về Kho. */
  const a = appMoi(khoMoi(), true);
  a.g.__them = { gia_tri: 38000000, co_tem: 'nho', nhom: 'Thiết bị văn phòng', ban_giao: { dang: DANG, cho: null, lich_su: [{ ma: 'BG-GIA-0', ho_ten: 'Người cũ giả', tt: 'Trả thiếu', mau: 'r', mon_thieu: ['Sạc'], giao_luc: '2026-11-01 09:00' }],
    giao_duoc: 1, thu_duoc: 1, huy_duoc: 0, nhan_duoc: 0, xem_bien_ban: 1, xu_ly_duoc: 1 } };
  await a.chay('tbiCai()');
  await a.chay('tbiMo("TB-00004")'); await nghi(); await nghi();
  let v = cuoi(a);
  kq.khoi = { nguoi_giu: v.indexOf('Người giữ') >= 0 && v.indexOf('Nhân viên Giả Một') >= 0, chuyen: v.indexOf('id="tsGiao"') >= 0 && v.indexOf('Chuyển người khác') >= 0,
    thu: v.indexOf('id="tsThu"') >= 0, bien_ban: v.indexOf('id="tsBb"') >= 0, thieu_bam_duoc: v.indexOf('data-tsthieu="BG-GIA-0"') >= 0 };
  a.chay('window.__hs = ""; scrHsns = function (m) { window.__hs = m; }; go = function (f) { return f(); };');
  a.chay('document.querySelector("#tsNguoi").onclick()');
  kq.bam_nguoi = a.chay('window.__hs');
  /* 2. Tem 3 cỡ: mặc định theo nhóm máy (máy ảnh tem nhỏ), in đúng 62 x 20mm qua đường in tem. */
  a.chay('window.__in = null; inMoCuaSoNeuCan = function () { return null; }; inTo = function () { window.__in = Array.prototype.slice.call(arguments); return Promise.resolve("qz"); };');
  a.chay('tbiInTem(TBI.d)');
  let s = sh(a);
  kq.tem_sheet = { so: s.items.length, cur: s.cur, ten: s.items.map(x => x.label) };
  s.onPick({ value: 'nho' }); await nghi();
  const IN = a.chay('window.__in') || [];
  kq.tem_in = { vai: IN[0], rong: IN[3], cao: IN[6], page: /@page\{size:62mm 20mm/.test(IN[2] || ''), qr: /svg/.test(IN[2] || ''), ten: /Tủ giả 4/.test(IN[2] || '') };
  /* 3. Chuyển người khác: chọn người, thiếu ảnh bị chặn, đủ thì gửi đúng dữ liệu, khối máy hiện Chờ nhận. */
  a.chay('go = function (f) { return f(); };');
  a.chay('tsMoGiao(TBI.d)'); await nghi();
  a.chay('document.querySelector("#tsNv").onclick()'); await nghi(); await nghi();
  s = sh(a);
  kq.giao_sheet = s.t + '|' + s.items.map(x => x.label).join(',');
  s.onPick(s.items[0]); await nghi();
  a.chay('document.getElementById("tsMon").value = "Sạc\\n2 pin"');
  a.chay('document.getElementById("tsGui").onclick()'); await nghi();
  kq.giao_chan_anh = /ít nhất một ảnh/.test(a.chay('window.TOAST') || '') && !a.g.__giao;
  a.chay('document.querySelector("#tsA1").onclick()'); await nghi(); await nghi();
  a.chay('document.getElementById("tsGui").onclick()'); await nghi(); await nghi();
  kq.giao_gui = { may: a.g.__giaoMay, nv: (a.g.__giao || {}).nhan_vien, mon: (a.g.__giao || {}).mon_kem, anh: (a.g.__giao || {}).anh_giao_1, tu: (a.g.__giao || {}).tu };
  kq.giao_sau = a.chay('(TBI.d.ban_giao.cho || {}).ma');
  /* 4. Thu về Kho: bỏ tích Sạc thì báo thiếu, gửi đúng món còn. */
  a.chay('TBI.d.ban_giao = { dang: ' + JSON.stringify(DANG) + ', thu_duoc: 1 }; tsMoThu(TBI.d)'); await nghi();
  const c0 = a.chay('document.querySelector("[data-tsmon=\\"0\\"]")');
  c0.checked = false; c0.onchange(); await nghi();
  kq.thu_bao_thieu = /Thiếu 1 món/.test(cuoi(a)) && /Không giữ lương, giấy tờ/.test(cuoi(a));
  a.chay('document.getElementById("tsThuOk").onclick()'); await nghi();
  kq.thu_chan_anh = /Chụp ảnh máy lúc thu về/.test(a.chay('window.TOAST') || '') && !a.g.__thu;
  a.chay('document.querySelector("#tsAnhTra").onclick()'); await nghi(); await nghi();
  a.chay('document.getElementById("tsThuOk").onclick()'); await nghi(); await nghi();
  kq.thu_gui = { mon_co: (a.g.__thu || {}).mon_co, ma: (a.g.__thu || {}).ma };
  /* Codex #846: bản nháp tự lưu. Mở lại app (TBI.d trống): màn đọc lại máy rồi vẽ đúng ô đã gõ. */
  kq.nhap_khai = [a.chay('SD_MAN.ban_giao_ts.man'), a.chay('SD_MAN.thu_ve_ts.man')];
  const c = appMoi(khoMoi(), true);
  c.chay('go = function (f) { return f(); };');
  await c.chay('tbiCai()');
  c.chay('TBI.d = null; TS.f = null; tsKhoiPhuc = { may: "TB-00004", tu: "", nhan_vien: "HR-EMP-GIA-2", ten_nv: "Nhân viên Giả Hai", mon_kem: "Sạc nháp", anh_giao_1: "/files/nhap-gia.jpg", anh_giao_2: "", han_tra: "" };');
  c.chay('scrTsGiao("TB-00004")'); await nghi(); await nghi(); await nghi();
  let vc = cuoi(c);
  kq.nhap_giao = { nv: c.chay('(TS.f || {}).ten_nv'), mon: vc.indexOf('Sạc nháp') >= 0, anh: vc.indexOf('/files/nhap-gia.jpg') >= 0, goi_may: c.goi.indexOf('bao_tri.chi_tiet') >= 0 };
  c.chay('TBI.d = null; TS.thu = null; tsThuKhoiPhuc = { may: "TB-00004", ma: "BG-GIA-1", r: ' + JSON.stringify(DANG) + ', co: ["2 pin"], anh_tra: "", ghi_chu: "" };');
  c.chay('scrTsThu("TB-00004")'); await nghi(); await nghi(); await nghi();
  kq.nhap_thu = { co: c.chay('(TS.thu || {}).co'), thieu: /Thiếu 1 món/.test(cuoi(c)) };
  /* 5. Nhận tài sản: chưa tích đồng ý thì không gọi máy chủ; tích rồi mới nhận. */
  const b = appMoi(khoMoi(), false);
  b.chay('go = function (f) { return f(); }; window.__mo = ""; tbiMo = function (m) { window.__mo = m; };');
  await b.chay('tsMoNhan({ ma: "BG-GIA-2" }, null)'); await nghi();
  v = cuoi(b);
  kq.nhan_man = { cam_ket: (v.match(/Điều giả/g) || []).length, mon: v.indexOf('Sạc') >= 0 && v.indexOf('2 pin') >= 0, nut: v.indexOf('id="tsNhanOk"') >= 0 };
  b.chay('document.getElementById("tsNhanOk").onclick()'); await nghi();
  kq.nhan_chua_tich = !b.g.__nhan;
  const dy = b.chay('document.querySelector("#tsDy")'); dy.checked = true; dy.onchange(); await nghi();
  b.chay('document.getElementById("tsNhanOk").onclick()'); await nghi(); await nghi();
  kq.nhan_gui = b.g.__nhan ? [b.g.__nhan.ma, b.g.__nhan.dong_y] : null;
  kq.nhan_mo_may = b.chay('window.__mo');
  /* v1317: người nhận là tài khoản web không mở được sổ máy: nhận xong về hồ sơ của mình. */
  const w = appMoi(khoMoi(), false);
  w.g.__kqNhan = { xem_may: 0 };
  w.chay('go = function (f) { return f(); }; window.__mo = ""; window.__hs = 0; tbiMo = function (m) { window.__mo = m; }; scrHsns = function () { window.__hs++; };');
  await w.chay('tsMoNhan({ ma: "BG-GIA-2" }, null)'); await nghi();
  const dw = w.chay('document.querySelector("#tsDy")'); dw.checked = true; dw.onchange(); await nghi();
  w.chay('document.getElementById("tsNhanOk").onclick()'); await nghi(); await nghi();
  /* Codex #1379: bấm lại máy ở hồ sơ. Sổ máy từ chối tài khoản web thì mở biên bản của chính họ; máy lạ giữ câu lỗi gốc;
     người mở được sổ (xem_may 1) mà lỗi khác thì cũng giữ câu lỗi gốc. */
  const lai = async function (xem, ma) {
    const x = appMoi(khoMoi(), false);
    x.g.__chiTietLoi = 'Lỗi quyền giả'; x.g.__cuaToi = { xem_may: xem, cho_nhan: [], dang_giu: [Object.assign({}, DANG, { may: 'TB-00004', ten_may: 'Cân giả' })], da_tra: [] };
    x.chay('window.TOAST = ""; window.__bb = ""; tsBienBan = function (m) { window.__bb = m; }; window.__sh = 0; sheet = function (t, ds, c, f) { window.__sh = ds.length; f(ds[0]); };');
    await x.chay('tbiMo("' + ma + '")'); await nghi();
    return [x.chay('window.__sh'), x.chay('window.__bb'), /Lỗi quyền giả/.test(x.chay('window.TOAST') || '')];
  };
  kq.web_xem_lai = [await lai(0, 'TB-00004'), await lai(0, 'TB-00009'), await lai(1, 'TB-00004')];
  kq.nhan_web = [w.chay('window.__mo'), w.chay('window.__hs')];
  /* v1319: hướng dẫn máy trên màn Nhận tài sản, chi tiết máy, màn Sửa hướng dẫn. */
  {
    const HD = [
      { k: 'dem', nhap: 1, ten: 'Đếm <b>', khi: 'Khi giả', can: ['khay'], buoc: [
        { ten: 'Bật máy', mo_ta: 'Chờ số.', can_than: 'Coi chừng', hinh: 'bat_can', dau: [{ x: 20, y: 30, chu: 'Màn hình' }] },
        { ten: 'Lau khe', hinh: 'khe', anh: '/files/that.jpg', anh_ban: '/files/ban.jpg', dau: [{ x: 60, y: 70, chu: 'Góc này' }] }],
        dat: ['Về 0'], loi: [{ gap: 'Số nhảy', lam: 'Tắt quạt' }] },
      { k: 've_sinh', ten: 'Vệ sinh', buoc: [{ ten: 'Lau' }], dat: [], loi: [] }];
    const cacBuoc = t => (t.match(/Bước \d · [^<·]+/g) || []).map(x => x.trim());
    const bam = (a, id) => a.chay('document.getElementById("' + id + '").onclick()');
    const bamDl = (a, k, v) => a.chay('Array.from(document.querySelectorAll("[data-' + k + ']")).filter(function (x) { return x.getAttribute("data-' + k + '") === "' + v + '"; })[0]').onclick({ clientX: 50, clientY: 30 });
    const go = 'window.CHONG = []; go = function (f) { window.CHONG.push(f); return f(); }; back = function () { window.CHONG.pop(); return window.CHONG[window.CHONG.length - 1](); };';
    const n = appMoi(khoMoi(), false), r = { ma: 'X', may: 'TB-00004', ten_may: 'Cân giả', mon_kem: ['Sạc'], huong_dan: HD };
    const nhan = () => n.chay('TS.nhan = ' + JSON.stringify({ r: r, cam_ket: ['Điều giả'], dong_y: 0 }) + '; go(scrTsNhan);');
    n.chay(go); nhan();
    let t = cuoi(n); const CD = 'Chưa đối chiếu với máy thật'; const o = { chua: [t.indexOf(CD) >= 0], buoc: cacBuoc(t), thoat: [t.indexOf('Đếm &lt;b&gt;') >= 0, t.indexOf('Đếm <b>') >= 0], tich: /đã kiểm đủ món và đồng ý/i.test(t) };
    const tk = n.chay('document.querySelector("#tsDy")'); tk.checked = true; tk.onchange();
    /* mở bài: mặc định từng bước, vuốt ngang: mọi bước nằm sẵn trên một dải, bấm hay vuốt chỉ đổi chữ, không vẽ lại màn */
    const chu = id => { const x = n.chay('document.getElementById("' + id + '")'); return x.textContent; };
    const soVe = () => n.chay('window.VE.length');
    bamDl(n, 'hdbai', '0'); t = cuoi(n); o.chua.push(t.indexOf(CD) >= 0); const v0 = soVe();
    o.ngang = [/id="hdRay"[^>]*scroll-snap-type:x mandatory/.test(t), chu('hdDem'), chu('hdTiep')];
    bam(n, 'hdTiep'); o.ngang.push(chu('hdDem'), chu('hdTiep'));
    bam(n, 'hdLui'); o.ngang.push(chu('hdDem')); bam(n, 'hdTiep');
    o.xem_do = n.chay('Object.keys(TS.nhan.xem).length');
    bam(n, 'hdTiep'); o.ngang.push(chu('hdDem'), chu('hdTiep'), soVe() === v0); o.xem_do = [o.xem_do, n.chay('Object.keys(TS.nhan.xem).length')];
    /* vuốt tay: dải dừng ở tấm nào thì số bước theo tấm đó */
    const ray = n.chay('document.getElementById("hdRay")');
    const gia = { rong: 340, trai: 340 };
    let hen = null; n.g.setTimeout = f => { hen = f; return 1; };
    n.chay('window.__ray = function (r, g) { Array.from(r.children).forEach(function (c, i) { Object.defineProperty(c, "offsetLeft", { configurable: true, value: 24 + i * g.rong }); }); Object.defineProperty(r, "clientWidth", { configurable: true, value: 390 }); Object.defineProperty(r, "scrollWidth", { configurable: true, value: 1100 }); r.scrollLeft = g.trai; r.onscroll(); }')(ray, gia);
    if (hen) hen(); n.g.setTimeout = () => 0; o.ngang.push(chu('hdDem'));
    /* cả bài cuộn dọc, đủ mọi bước, Đạt khi, Nếu gặp */
    bam(n, 'hdCa'); t = cuoi(n); o.chua.push(t.indexOf(CD) >= 0);
    o.ca_bai = ['Bật máy', 'Lau khe', 'Đạt khi', 'Về 0', 'Nếu gặp', 'Tắt quạt', 'Khi giả', 'khay', 'Coi chừng', 'Xem từng bước'].filter(x => t.indexOf(x) < 0);
    o.anh = [/<svg/.test(t), t.indexOf('src="/files/that.jpg"') >= 0, /Lúc bẩn/.test(t), t.indexOf('left:60%;top:70%') >= 0, /data-hdmchup/.test(t)];
    bam(n, 'hdLui'); t = cuoi(n); o.ve = [/Xem cách dùng, vệ sinh · 1\/2/.test(t), n.chay('TS.nhan.dong_y')];
    /* lựa chọn cả bài được nhớ cho bài sau */
    bamDl(n, 'hdbai', '1'); o.nho = /Xem từng bước/.test(cuoi(n)); o.chua.push(cuoi(n).indexOf(CD) >= 0);
    delete r.huong_dan; nhan(); t = cuoi(n); o.khong = [cacBuoc(t), /Xem cách dùng/i.test(t)];
    /* chi tiết máy, chụp ảnh thật ngay lúc xem, sửa bài */
    const m = appMoi(khoMoi(), true);
    m.chay(go + 'confirmSheet = async function () { return true; };');
    const d = Object.assign(may('TB-00004', 'Q1', 'Đúng hạn', 12, 'g'), { ghi: [], ban_giao: {}, sua: 1, huong_dan: HD, huong_dan_ban: 'B1' });
    const ve = x => { m.chay('window.CHONG = []; TBI.d = ' + JSON.stringify(x) + '; go(scrTbiCt);'); return cuoi(m); };
    const trong = Object.assign({}, d, { huong_dan: [] });
    o.may = [/Hướng dẫn máy/.test(ve(d)) && /tbiSuaHd/.test(cuoi(m)), !/tbiSuaHd/.test(ve(Object.assign({}, d, { sua: 0 }))), /Hướng dẫn máy/.test(ve(Object.assign({}, trong, { sua: 0 })))];
    const gui = () => { const a = m.g.__hd; m.g.__hd = null; return a && { name: a.name, ban: a.ban, bai: JSON.parse(a.du_lieu) }; };
    ve(Object.assign({}, d, { sua: 0 })); bamDl(m, 'hdbai', '0'); o.may.push(/data-hdmchup/.test(cuoi(m)));
    ve(d); bamDl(m, 'hdbai', '0'); bamDl(m, 'hdmchup', '0'); await nghi(); await nghi(); await nghi();
    let g1 = gui(); o.chup = g1 && [g1.name, g1.ban, g1.bai.length, g1.bai[0].buoc[0].anh, g1.bai[0].buoc[0].mo_ta, g1.bai[0].buoc[0].dau, cuoi(m).indexOf('src="/files/tem-gia.jpg"') >= 0, m.chay('TBI.d.huong_dan_ban')];
    /* chụp lại ảnh thật: chữ của số không mất; dồn không vừa 300 chữ thì giữ số để đặt lại */
    o.chup_lai = m.chay('[["a", "b"], ["' + 'x'.repeat(296) + '", "chữ dài"]].map(function (x) { var b = tbiHdGanAnh({ mo_ta: x[0], anh: "/files/cu.jpg", dau: [{ x: 1, y: 2, chu: x[1] }] }, "/files/moi.jpg"); return [b.anh, b.mo_ta.length, b.dau.map(function (v) { return v.chu; })]; })');
    ve(d); bam(m, 'tbiSuaHd'); await nghi();
    let sh = m.chay('window.SH[window.SH.length - 1]'); o.chon = sh.items.map(x => x.value); sh.onPick(sh.items[0]);
    const dat = (id, v) => { m.chay('document.getElementById("' + id + '")').value = v; };
    o.chua.push(/id="tbiHdDoi"[^>]* checked/.test(cuoi(m)));
    dat('tbiHdTen', 'Đếm hàng'); dat('tbiHdDat', 'Một\n\n Hai '); dat('tbiHdLoi', 'Kêu bíp: tháo bớt: nhẹ tay'); dat('tbiHdD1_0', 'Góc mới');
    bamDl(m, 'hdsua', 'xuong:0');
    m.chay('Array.from(document.querySelectorAll("[data-hddau]"))[0]').getBoundingClientRect = function () { return { left: 0, top: 0, width: 200, height: 100 }; };
    bamDl(m, 'hddau', '0'); dat('tbiHdD0_1', 'Chỗ hai'); bamDl(m, 'hdsua', 'them'); dat('tbiHdB2', 'Cất máy'); m.chay('document.getElementById("tbiHdDoi")').checked = true; /* DOM giả không đọc thuộc tính checked */
    bam(m, 'tbiHdOk'); await nghi(); await nghi();
    g1 = gui(); const b0 = g1 && g1.bai[0];
    o.chua.push(b0 && b0.nhap); o.sua = b0 && [g1.ban, b0.ten, b0.buoc.map(x => x.ten), b0.buoc[0].dau, b0.dat, b0.loi, g1.bai.length];
    ve(d); bam(m, 'tbiSuaHd'); sh = m.chay('window.SH[window.SH.length - 1]'); sh.onPick(sh.items[1]); bamDl(m, 'hdsua', 'bobai'); await nghi(); await nghi(); await nghi();
    g1 = gui(); o.bo_bai = g1 && g1.bai.map(x => x.k);
    /* phiếu Đã vệ sinh: người lau chỉ đọc phiếu này vẫn thấy lời Cẩn thận và dấu chưa đối chiếu */
    o.phieu = [1, 0].map(function (nh) {
      m.chay('TBI.cai = TBI.cai || {}; TBI.d = ' + JSON.stringify(Object.assign({}, d, { buoc: ['Tháo dao. Lau <b>. Cẩn thận: Lưỡi bén.'], huong_dan: [Object.assign({}, HD[1], { nhap: nh })] })) + '; TBI.g = { may: "TB-00004", loai: "Vệ sinh", ngay: "2026-12-31", loi: [] }; scrTbiGhi("TB-00004", "Vệ sinh")');
      const v = cuoi(m); return [/Lau &lt;b&gt;\. <br><b[^>]*>Cẩn thận: <\/b>Lưỡi bén\./.test(v), v.indexOf(CD) >= 0];
    });
    m.chay('TBI.hd = null; tbiHdKhoiPhuc = { may: "TB-00004", ten: "Cân", model: "", ban: "B1", i: 0, bai: [{ ten: "nháp giữ", buoc: [{ ten: "a" }] }] }; scrTbiHd("TB-00004")');
    o.nhap = cuoi(m).indexOf('nháp giữ') >= 0 && m.chay('SD_MAN.thiet_bi_hd.man') === 'scrTbiHd';
    /* tài khoản web đã nhận máy: mở lại được cả biên bản lẫn từng bài */
    const w = appMoi(khoMoi(), false); w.chay(go);
    w.g.__chiTietLoi = 'Không có quyền'; w.g.__cuaToi = { xem_may: 0, cho_nhan: [], da_tra: [], dang_giu: [{ ma: 'BG-GIA-1', may: 'TB-00004', ten_may: 'Cân giả', nhan_luc: '2026-12-31 18:00', huong_dan: HD }] };
    w.chay('tbiMo("TB-00004")'); await nghi(); await nghi(); await nghi();
    sh = w.chay('window.SH[window.SH.length - 1]'); o.web = sh && sh.items.map(x => x.value);
    if (sh) { sh.onPick(sh.items[1]); o.chua.push(cuoi(w).indexOf(CD) >= 0); o.web.push(cuoi(w).indexOf('Bật máy') >= 0); }
    o.hinh = n.chay('Object.keys(HDM_HINH)');
    kq.huong_dan = o;
  }
  /* 6. Việc cần làm: Nhận tài sản mở màn nhận; Tài sản trả thiếu mở đúng máy. */
  b.chay('window.__mo = ""; window.__tn = ""; tsMoNhan = function (r) { window.__tn = r.ma; };');
  await b.chay('tsMoViec({ loai: "tai_san", ma: "BG-GIA-3", nhom: "Nhận tài sản", tt: "qua_han" })');
  await b.chay('tsMoViec({ loai: "tai_san", ma: "BG-GIA-4", nhom: "Tài sản trả thiếu", may: "TB-00002" })');
  kq.viec = [b.chay('window.__tn'), b.chay('window.__mo')];
  /* 7. Hồ sơ nhân sự: thẻ Tài sản đang giữ, dòng chờ nhận của chính chủ mở màn nhận; tổng giá trị. */
  const ts = { dang_giu: [Object.assign({}, DANG, { ten_may: 'Máy ảnh giả', gia_tri: 38000000 })], cho_nhan: [{ ma: 'BG-GIA-2', may: 'TB-00009', ten_may: 'Ống kính giả', ten_nguoi_giao: 'Kho giả' }], da_tra: [], tong_gia_tri: 38000000 };
  const hs = b.chay('hsTaiSanHtml')(ts, 1);
  kq.ho_so = { the: /Tài sản đang giữ/.test(hs), tong: /38\.000\.000/.test(hs) || /38,000,000/.test(hs), nhan: /data-hstsnhan="BG-GIA-2"/.test(hs), may: /data-hsts="TB-00004"/.test(hs),
    khong_chu: b.chay('hsTaiSanHtml')(ts, 0).indexOf('data-hstsnhan') < 0, rong: b.chay('hsTaiSanHtml')({ dang_giu: [], cho_nhan: [], da_tra: [] }, 1) };
  /* 8. Phiếu nghỉ việc: câu tài sản còn giữ. */
  kq.nghi_viec = b.chay('bdTaiSanCau')([{ ten_may: 'Máy ảnh giả' }, { ten_may: 'Laptop giả' }]);
  kq.no_nen = NO_NEN;
  process.stdout.write(JSON.stringify(kq));
})().catch(function (e) { process.stdout.write(JSON.stringify({ loi: String(e && e.stack || e) })); process.exit(1); });
