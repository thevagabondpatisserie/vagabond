/* v899 Vagabond Atelier tìm nhà cung cấp sỉ trên mạng: thẻ trên màn mở app, Tìm, hỏi lại tới khi xong,
 * chip lọc có đếm, Bỏ qua, Khôi phục, Nhận (nối nhà cung cấp sẵn có hoặc mở màn Tạo nhà cung cấp điền sẵn,
 * chọn đơn vị giá), soạn và gửi email xin báo giá có hỏi xác nhận. Nạp nguyên app_bep.js, máy chủ giả.
 * Dữ liệu giả.
 *
 *   node atelier_tim_web_899.js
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

const CH = { phan_he: 'thu_mua', loai: 'so_gia', ten: 'So giá Bơ giả', mat_hang: 'MH-GIA-1', mat_hang_ten: 'Bơ giả',
  so_luong: 48, don_vi: 'Kg', phi_giao: 1, nguon: ['bao_gia_xac_nhan', 'bao_gia_tham_khao'], chi_con_han: 1,
  moc: 'gia_dang_mua', vat: 'truoc_vat', canh_bao: 1, nguong: 5 };
const KQ = { tot_nhat: { ten_ncc: 'NCC giả A', tong: 9000000, ty_le: 1 }, moc: 9500000, moc_chu: 'Giá đang mua', phan_tram: 5.26, chenh: 500000, vuot: 1,
  dong: [{ ten_ncc: 'NCC giả A', tong: 9000000, ty_le: 0.9, so_goi: 48, uom: 'Kg', phi_giao: 200000, nguon: 'Báo giá xác nhận', han: '2026-12-31' },
    { ten_ncc: 'NCC giả B', tong: 10000000, ty_le: 1, so_goi: 5, uom: 'Thùng', phi_giao: 0, nguon: 'Giá tham khảo', han: '' }],
  loai: [{ ten_ncc: 'NCC giả C', ly_do: 'Thiếu phí giao', nguon: 'Báo giá xác nhận' }] };

function khoMoi() { const m = {}; return { getItem: k => (k in m ? m[k] : null), setItem: (k, v) => { m[k] = String(v); }, removeItem: k => { delete m[k]; }, key: i => Object.keys(m)[i] || null, get length() { return Object.keys(m).length; } }; }

function appMoi(tuy) {
  tuy = tuy || {};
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
    frappe: { session: { user: 'tm@vagabond.invalid' }, csrf_token: 'x' },
    localStorage: khoMoi(), sessionStorage: khoMoi(), fetch: () => new Promise(() => {}),
    setTimeout: (f, ms) => { g.__hen.push({ f, ms }); return g.__hen.length; }, clearTimeout() {}, setInterval: () => 0, clearInterval() {},
    requestAnimationFrame: f => f(), matchMedia: () => ({ matches: false, addEventListener() {}, addListener() {} }),
    addEventListener() {}, removeEventListener() {}, getComputedStyle: () => ({}),
    URL, URLSearchParams, Blob, Intl, TextEncoder
  };
  g.__hen = [];
  g.window = g; g.self = g;
  g.__ghim = (tuy.ghim || []).slice();
  g.__api = function (m, a) {
    goi.push({ m: m.replace('vagabond.', ''), a: a || {} });
    if (m === 'vagabond.ghim.lay') return Promise.resolve({ ghim: g.__ghim.slice(), toi_da: 5, atelier: tuy.atelier || {} });
    if (m === 'vagabond.ghim.luu') { g.__ghim = JSON.parse(a.ghim); return Promise.resolve({ ghim: g.__ghim.slice(), toi_da: 5 }); }
    if (m === 'vagabond.atelier.cua_toi') return Promise.resolve({ tat: false, duoc_tao: tuy.duoc === false ? false : true, toi_da_app: 20,
      ds: tuy.duoc === false ? [] : [{ name: 'ATL-00001', ten: 'So giá Bơ giả', loai: 'so_gia', canh_bao_chu: '' },
        { name: 'ATL-00002', ten: 'Theo dõi giá Kem giả', loai: 'theo_doi_gia', canh_bao_chu: 'Giá giảm 6% so với mốc' }] });
    if (m === 'vagabond.atelier.xem_truoc') {
      if (g.__khongLoai) return Promise.resolve({ cau_hinh: { phan_he: 'thu_mua' }, hoi_lai: ['Bạn muốn so giá nhiều nhà cung cấp, hay theo dõi giá một mặt hàng?'],
        lua_chon: [], thay_doi: [], mo_ta: [], ket_qua: null, luot_con: 97 });
      if (g.__khongThay) return Promise.resolve({ cau_hinh: { phan_he: 'thu_mua', loai: 'so_gia', so_luong: 48, don_vi: 'Kg' },
        hoi_lai: ['Không thấy mặt hàng mua vào nào tên "bơ lạ". Bạn gõ tên khác hoặc chọn trong danh mục.'], lua_chon: [], thay_doi: [], mo_ta: [], ket_qua: null, luot_con: 90 });
      const sua = !!a.cau_hinh;
      const ch = Object.assign({}, CH, sua ? { so_luong: 60 } : {});
      const r = { cau_hinh: ch, hoi_lai: [], lua_chon: [], thay_doi: sua ? ['Số lượng: 48 Kg → 60 Kg'] : [], mo_ta: [['Tên app', ch.ten], ['Số lượng', ch.so_luong + ' Kg']],
        ket_qua: KQ, luot_con: 98 };
      if (g.__cham) return new Promise(function (ok) { g.__nha = function () { ok(r); }; });
      return Promise.resolve(r);
    }
    if (m === 'vagabond.atelier.luu' && g.__chamLuu) return new Promise(function (ok) { g.__nhaLuu = function () { ok({ name: 'ATL-00010', ten: 'So giá Bơ giả', loai: 'so_gia', canh_bao_chu: '', cau_hinh: CH, mo_ta: [] }); }; });
    if (m === 'vagabond.atelier.luu') return Promise.resolve({ name: a.name || 'ATL-00009', ten: 'So giá Bơ giả', loai: 'so_gia', canh_bao_chu: '', cau_hinh: CH, mo_ta: [] });
    if (m === 'vagabond.atelier.mo') return Promise.resolve({ name: a.name, ten: 'App ' + a.name, loai: 'so_gia', canh_bao_chu: '', cau_hinh: CH, mo_ta: [['Tên app', 'App ' + a.name]], ket_qua: KQ, nguon: g.__ng });
    if (/^vagabond\.atelier\.(nguon|tim_nguon|nhan_nguon|bo_nguon|soan_email|gui_email)$/.test(m)) return g.__may(m.slice(17), a || {});
    if (m === 'vagabond.atelier.tat') return Promise.resolve({ name: a.name, trang_thai: 'Đã tắt' });
    if (m === 'vagabond.tim_kiem.tim') {
      /* 600 mặt hàng giả; mặt hàng whipping ở dòng 551, ngoài 500 dòng đầu (lỗi anh Việt gặp 18/12). */
      const ds = [];
      for (let i = 0; i < 600; i++) ds.push({ name: 'MH-GIA-' + i, item_name: i === 550 ? 'Kem Whipping giả' : 'Mặt hàng giả ' + i, stock_uom: 'Gram', image: '' });
      const q = String(a.tu_khoa || '').toLowerCase();
      if (g.__timLoi) return Promise.reject(new Error('Mất mạng giả'));
      return Promise.resolve(ds.filter(x => !q || x.item_name.toLowerCase().indexOf(q) >= 0).slice(0, +a.gioi_han || 100));
    }
    if (m === 'frappe.client.get_list' || m === 'vagabond.khung.ds.danh_ba') return Promise.resolve([]);
    return Promise.resolve({});
  };
  vm.createContext(g);
  KICH.runInContext(g);
  const chay = c => g.__k.chay(c);
  chay([
    'window.VE = []; window.HC = [];',
    'frame = (function (f) { return function (t, html, opt) { window.VE.push(String(t) + "|" + String(html || "")); return f(t, html, opt); }; })(frame);',
    'toast = function () {}; busy = function () {};',
    'rawCall = function (m, a) { return window.__api(m, a); };',
    'hoiChon = function (t, mo, lc) { window.HC.push(lc.map(function (x) { return x.k; })); return Promise.resolve(window.__chon); };',
    'confirmSheet = function () { return Promise.resolve(true); };',
    'S.user = "tm@vagabond.invalid"; S.roles = ["Purchase User"];'
  ].join('\n'));
  return { g, goi, chay };
}
function cuoi(a) { const ve = a.chay('window.VE'); return ve[ve.length - 1] || ''; }
function bam(a, chon) { return a.chay('(function () { var b = document.getElementById("vgbBody"); var el = b.querySelector(' + JSON.stringify(chon) + '); if (!el) return "khong-thay"; return b.onclick({ target: el }); })()'); }
function goiTen(a, m) { return a.goi.filter(x => x.m === m); }

process.on('unhandledRejection', function (e) { NO_NEN.push(String(e && e.message)); });
const NO_NEN = [];

function dongNguon(k, ten, o) { return Object.assign({ k: k, ten: ten, loai: 'nhap_khau', loai_chu: 'Nhà nhập khẩu', website: 'https://' + k + '.example.vn',
  email: 'sales@' + k + '.example.vn', dien_thoai: '028 0000 1111', dia_chi: '1 Đường Giả', gia: null, don_vi_gia: '', thuong_hieu: 'Hiệu Giả',
  nguon_url: 'https://' + k + '.example.vn/kem', ghi_chu: '', trang_thai: 'cho' }, o || {}); }
function ngGia(tt, dong) {
  const dem = { cho: 0, nhan: 0, bo: 0 }; (dong || []).forEach(d => { dem[d.trang_thai || 'cho']++; });
  return { trang_thai: tt, luc: '2026-12-18 10:00:00', loi: '', tieu_chi: 'Nhà nhập khẩu, nhà phân phối sỉ, hãng sản xuất; TP Hồ Chí Minh; không lấy cửa hàng bán lẻ, sàn thương mại điện tử',
    dong: dong || [], dem: dem, uom: [{ uom: 'Hộp', he_so: 1 }, { uom: 'Thùng', he_so: 12 }], luot_con: 9 };
}
async function henChay(a) { const h = a.g.__hen.splice(0); for (const x of h) { if (x.ms >= 4000) x.f(); } await nghi(); await nghi(); }

(async function () {
  const kq = {};
  const DS = [dongNguon('a', 'Nhap Khau Gia A', { gia: 2150000, don_vi_gia: 'thùng 12 hộp' }),
    dongNguon('b', 'Phan Phoi Gia B', { loai: 'phan_phoi', loai_chu: 'Nhà phân phối sỉ', trung: { ma: 'NCC-B', ten: 'Phan Phoi Gia B' } }),
    dongNguon('c', 'Hang Gia C', { trang_thai: 'bo' })];
  /* 1. Mở app chưa tìm lần nào: thẻ Nhà cung cấp sỉ trên mạng, nút Tìm trên mạng, lời nói chỉ gửi tên mặt hàng. */
  const a = appMoi({});
  a.g.__ng = ngGia('', []);
  let lan = 0;
  a.g.__may = function (m, x) {
    if (m === 'tim_nguon') return Promise.resolve(ngGia('dang_tim', []));
    if (m === 'nguon') { lan++; return Promise.resolve(lan < 2 ? ngGia('dang_tim', []) : ngGia('xong', DS.map(d => Object.assign({}, d)))); }
    if (m === 'bo_nguon') { const d = DS.map(y => Object.assign({}, y)); d.forEach(y => { if (y.k === x.k) y.trang_thai = x.khoi_phuc ? 'cho' : 'bo'; }); return Promise.resolve(ngGia('xong', d)); }
    if (m === 'nhan_nguon') { const d = DS.map(y => Object.assign({}, y)); d.forEach(y => { if (y.k === x.k) Object.assign(y, { trang_thai: 'nhan', ncc: x.ncc, ncc_ten: x.ncc, bao_gia: x.uom ? 'SQ-GIA-1' : '' }); }); return Promise.resolve(ngGia('xong', d)); }
    if (m === 'soan_email') return Promise.resolve({ toi: 'sales@b.example.vn', tieu_de: 'Xin báo giá Bơ giả - Tiệm Giả', noi_dung: 'Kính gửi Phan Phoi Gia B, xin báo giá giúp mặt hàng Bơ giả.', da_gui: '' });
    if (m === 'gui_email') {
      if (!x.gui_lai && a.g.__daGui) return Promise.resolve({ hoi_gui_lai: 1, da_gui: '2026-12-18 09:00:00' });
      const d = DS.map(y => Object.assign({}, y)); d[1] = Object.assign(d[1], { trang_thai: 'nhan', ncc: 'NCC-B', ncc_ten: 'Phan Phoi Gia B', email_luc: '2026-12-18 10:05:00' });
      return Promise.resolve(Object.assign(ngGia('xong', d), { da_xep: 1 }));
    }
    return Promise.resolve({});
  };
  a.chay('go(function () { scrAtelierMo("ATL-00001"); })'); await nghi(); await nghi();
  const v0 = a.chay('document.getElementById("atlNguonVo").innerHTML');
  kq.chua_tim = { the: v0.indexOf('Nhà cung cấp sỉ trên mạng') >= 0, nut: a.chay('document.getElementById("atlTimWeb").textContent'),
    rieng: v0.indexOf('chỉ gửi tên mặt hàng và khu vực') >= 0, tieu_chi: v0.indexOf('không lấy cửa hàng bán lẻ') >= 0 };
  /* 2. Bấm Tìm: hiện đang tìm, nút khoá; hỏi lại máy chủ mỗi 5 giây tới khi xong, rồi vẽ danh sách có chip đếm. */
  a.chay('document.getElementById("atlSua").value = "đang gõ dở"');
  bam(a, '#atlTimWeb'); await nghi(); await nghi();
  const dang = { goi: goiTen(a, 'atelier.tim_nguon').map(x => x.a.name), chu: !!a.chay('document.getElementById("atlDangTim")'),
    khoa: a.chay('document.getElementById("atlNguonVo").innerHTML').indexOf('id="atlTimWeb" disabled') >= 0 };
  await henChay(a);
  const van = !!a.chay('document.getElementById("atlDangTim")');
  await henChay(a);
  kq.tim = { dang: dang, van_dang: van, hoi: goiTen(a, 'atelier.nguon').length,
    chip: a.chay('Array.prototype.map.call(document.querySelectorAll("[data-atlnloc]"), function (c) { return c.textContent; })'),
    dong: a.chay('Array.prototype.map.call(document.querySelectorAll("[data-atlntt]"), function (d) { return d.getAttribute("data-atlntt"); })'),
    o_sua: a.chay('document.getElementById("atlSua").value'), het_hen: a.g.__hen.length,
    nguon_moi: a.chay('Array.prototype.filter.call(document.querySelectorAll(".atllk"), function (x) { return x.getAttribute("target") === "_blank"; }).map(function (x) { return x.getAttribute("rel"); })[0]') };
  /* 3. Lọc chip Chờ duyệt. */
  bam(a, '[data-atlnloc="cho"]');
  kq.loc = a.chay('Array.prototype.map.call(document.querySelectorAll("[data-atlntt]"), function (d) { return d.getAttribute("data-atlntt") + ":" + (d.style.display === "none" ? 0 : 1); }).join(",")');
  /* 4. Bỏ qua, Khôi phục gửi đúng dòng. */
  bam(a, '[data-atlbq="a"]'); await nghi(); await nghi();
  bam(a, '[data-atlkp="c"]'); await nghi(); await nghi();
  kq.bo = goiTen(a, 'atelier.bo_nguon').map(x => x.a.k + ':' + x.a.khoi_phuc);
  /* 5. Dòng trùng tên nhà cung cấp sẵn có: hỏi rồi nối, không mở màn tạo. */
  a.g.__may = (function (cu) { return function (m, x) { return cu(m, x); }; })(a.g.__may);
  bam(a, '[data-atlnhan="b"]'); await nghi(); await nghi();
  const nb = goiTen(a, 'atelier.nhan_nguon').pop() || { a: {} };
  kq.noi_san = { ncc: nb.a.ncc, uom: nb.a.uom };
  /* 6. Dòng có giá: mở màn Tạo nhà cung cấp điền sẵn; lưu xong chọn đơn vị Thùng, máy lập báo giá tham khảo. */
  bam(a, '[data-atlnhan="a"]'); await nghi(); await nghi();
  const f = a.chay('JSON.stringify({ ten: nccF.ten, email: nccF.email, dt: nccF.dien_thoai, cb: typeof nccXongThi })');
  a.chay('nccXongThi("NCC-A-MOI", "Nhap Khau Gia A")'); await nghi();
  const sheet = a.chay('Array.prototype.map.call(document.querySelectorAll(".shi"), function (x) { return x.textContent; })');
  a.chay('(function () { var r = document.querySelectorAll(".shi")[1]; r.parentNode.onclick({ target: r }); })()'); await nghi(); await nghi();
  const na = goiTen(a, 'atelier.nhan_nguon').pop() || { a: {} };
  kq.nhan_moi = { form: JSON.parse(f), don_vi: sheet, ncc: na.a.ncc, uom: na.a.uom, k: na.a.k };
  /* 7. Soạn email: máy chỉ soạn; Gửi hỏi xác nhận; đã gửi trong 24 giờ thì hỏi gửi lại. */
  const e = appMoi({});
  e.g.__ng = ngGia('xong', [dongNguon('b', 'Phan Phoi Gia B', { trang_thai: 'nhan', ncc: 'NCC-B', ncc_ten: 'Phan Phoi Gia B' })]);
  e.g.__may = a.g.__may; a.g.__daGui = true;
  let hoi = [];
  e.chay('go(function () { scrAtelierMo("ATL-00001"); })'); await nghi(); await nghi();
  e.chay('confirmSheet = function (t) { window.HOI = (window.HOI || []).concat([t]); return Promise.resolve(true); }');
  bam(e, '[data-atlemail="b"]'); await nghi(); await nghi();
  const soan = { toi: e.chay('document.getElementById("atlEmToi").value'), mic: !!e.chay('document.querySelector("[data-atlmic=atlEmNd]")'),
    gui_truoc: goiTen(e, 'atelier.gui_email').length };
  e.chay('document.getElementById("atlEmNd").value = "Kính gửi Phan Phoi Gia B, xin báo giá Bơ giả, thùng 12 hộp, trước VAT."');
  e.chay('document.getElementById("atlEmGui").onclick()'); await nghi(); await nghi(); await nghi();
  const gui = goiTen(e, 'atelier.gui_email');
  hoi = e.chay('window.HOI');
  kq.email = { soan: soan, hoi: hoi, lan: gui.map(x => (x.a.gui_lai ? 'lai' : 'dau') + ':' + x.a.toi), nd: (gui[1] || gui[0] || { a: {} }).a.noi_dung,
    dong_sheet: e.chay('document.getElementById("atlEmToi")') === null,
    da_gui: e.chay('document.getElementById("atlNguonVo").innerHTML').indexOf('đã gửi email xin báo giá') >= 0 };
  /* 8. Rời sang app khác khi đang tìm: lần hỏi lại cũ không vẽ đè. */
  const r = appMoi({});
  r.g.__ng = ngGia('dang_tim', []);
  r.g.__may = function (m) { return Promise.resolve(m === 'nguon' ? ngGia('xong', DS) : {}); };
  r.chay('go(function () { scrAtelierMo("ATL-00001"); })'); await nghi(); await nghi();
  r.g.__ng = ngGia('', []);
  r.chay('go(function () { scrAtelierMo("ATL-00002"); })'); await nghi(); await nghi();
  await henChay(r);
  kq.roi = { hoi: goiTen(r, 'atelier.nguon').length, dong: r.chay('document.querySelectorAll("[data-atlntt]").length') };
  kq.no_nen = NO_NEN;
  process.stdout.write(JSON.stringify(kq));
})().catch(function (e) { process.stdout.write(JSON.stringify({ loi: String(e && e.stack || e) })); });
