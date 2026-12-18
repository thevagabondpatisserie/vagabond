/* v890 Vagabond Atelier (#825): nhóm Vagabond Atelier trong Thu mua, màn Tạo app, sửa bằng lời,
 * Lưu và ghim (đủ 5 ô thì hỏi, không tự thay), mở lại từ ô ghim, tắt app.
 * Nạp NGUYÊN app_bep.js như trang /bep, máy chủ giả trả lời theo tên hàm. Dữ liệu giả.
 *
 *   node atelier_890.js                         in JSON kết quả
 *   NGUON_APP=/tmp/app_bep_cu.js node ...       chạy trên app ghép bản khác để thấy đỏ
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
    setTimeout: () => 0, clearTimeout() {}, setInterval: () => 0, clearInterval() {},
    requestAnimationFrame: f => f(), matchMedia: () => ({ matches: false, addEventListener() {}, addListener() {} }),
    addEventListener() {}, removeEventListener() {}, getComputedStyle: () => ({}),
    URL, URLSearchParams, Blob, Intl, TextEncoder
  };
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
    if (m === 'vagabond.atelier.mo') return Promise.resolve({ name: a.name, ten: 'App ' + a.name, loai: 'so_gia', canh_bao_chu: 'Giá giảm 5,26% so với mốc', cau_hinh: CH, mo_ta: [['Tên app', 'App ' + a.name]], ket_qua: KQ });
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
(async function () {
  const kq = {};
  /* 1. Phân hệ Thu mua: nhóm Vagabond Atelier cuối màn, nút + Tạo app, hai app, app đang ghim có ghim bật. */
  const a = appMoi({ ghim: ['GOMMUA', 'AT:ATL-00002'], atelier: { 'AT:ATL-00002': { ten: 'Theo dõi giá Kem giả', loai: 'theo_doi_gia', canh_bao: '' } } });
  a.chay('go(function () { scrNhom(vgbNhomTheoKhoa("TM")); })'); await nghi(); await nghi();
  const v = cuoi(a), html = a.chay('document.getElementById("atlDs").innerHTML');
  kq.nhom = { sec: v.indexOf('Vagabond Atelier') > v.lastIndexOf('class="card"') - 400 && v.indexOf('Vagabond Atelier') > 0,
    nut: v.indexOf('data-attao') >= 0 && v.indexOf('+ Tạo app') >= 0,
    app: (html.match(/data-go="AT:[^"]+"/g) || []).map(x => x.slice(9, -1)),
    ghim_bat: (html.match(/atlghim on" data-atlghim="([^"]+)"/g) || []).map(x => x.split('"')[2]),
    vuot: html.indexOf('Vượt ngưỡng') >= 0 };
  /* Ô ghim AT: của trang chủ: máy chủ trả tên app, VGB_HUB có ô, ghim không bị lọc mất. */
  kq.o_ghim = { hub: !!a.chay('VGB_HUB["AT:ATL-00002"]'), ghim: a.chay('VGB_GHIM.slice()') };
  /* Bấm ghim ATL-00001 (còn chỗ): gửi máy chủ danh sách có cả ô cũ. */
  bam(a, '[data-atlghim="AT:ATL-00001"]'); await nghi(); await nghi();
  kq.ghim_them = a.g.__ghim.slice();
  /* 2. Bấm + Tạo app -> màn Tạo app, gõ câu, Xem trước. */
  bam(a, '[data-attao]'); await nghi();
  kq.tao_man = a.chay('S.stack[S.stack.length - 1] === scrAtelierTao');
  a.chay('document.getElementById("atlCau").value = "So giá bơ giả cho 48 kg, tính cả phí giao"');
  bam(a, '#atlXem'); await nghi(); await nghi();
  const xt = goiTen(a, 'atelier.xem_truoc');
  const vx = cuoi(a);
  kq.xem = { cau: (xt[0] || {}).a.cau, ban: vx.indexOf('Bản xem trước') >= 0, ten: vx.indexOf('So giá Bơ giả') >= 0,
    luu_ghim: /id="atlLuu"(?! disabled)/.test(vx) && vx.indexOf('Lưu và ghim') >= 0, rieng: vx.indexOf('id="atlLuuRieng"') >= 0,
    re_nhat: vx.indexOf('Rẻ nhất') >= 0, khong_xep: vx.indexOf('1 báo giá không xếp hạng') >= 0 };
  /* 3. Sửa bằng lời: gửi cấu hình đang xem kèm câu, hiện khung Thay đổi. */
  a.chay('document.getElementById("atlSua").value = "Đổi thành 60 kg"');
  bam(a, '#atlSuaNut'); await nghi(); await nghi();
  const xt2 = goiTen(a, 'atelier.xem_truoc')[1] || { a: {} };
  kq.sua = { cau: xt2.a.cau, co_cfg: JSON.parse(xt2.a.cau_hinh || '{}').so_luong, thay: cuoi(a).indexOf('Thay đổi so với bản trước') >= 0 && cuoi(a).indexOf('48 Kg → 60 Kg') >= 0 };
  /* 4. Lưu và ghim khi đã đủ 5 ô: hỏi, chọn Lưu riêng thì không gửi ghim; màn thay bằng app vừa lưu. */
  a.g.__ghim = ['GOMMUA', 'AT:ATL-00002', 'AT:ATL-00001', 'PO', 'NCC'];
  a.chay('VGB_GHIM = ["GOMMUA", "AT:ATL-00002", "AT:ATL-00001", "PO", "NCC"]; VGB_KHUNG_CO = null;');
  a.g.__chon = '__rieng';
  const dai = a.chay('S.stack.length');
  const sl = goiTen(a, 'ghim.luu').length;
  bam(a, '#atlLuu'); await nghi(); await nghi(); await nghi();
  const lu = goiTen(a, 'atelier.luu')[0] || { a: {} };
  kq.luu_rieng = { hoi: (a.chay('window.HC')[0] || []).slice(0, 2), ghim_gui: goiTen(a, 'ghim.luu').length - sl, ghim: a.g.__ghim.slice(),
    cau_goc: lu.a.cau_goc, mo: goiTen(a, 'atelier.mo').map(x => x.a.name), dai: a.chay('S.stack.length') - dai, tren_cung_mo: cuoi(a).indexOf('App ATL-00009') >= 0 };
  /* 5. Lưu và ghim lần nữa (app khác), chọn bỏ ghim PO: không tự thay, chỉ bỏ đúng ô đã chọn. */
  const b = appMoi({ ghim: ['GOMMUA', 'AT:ATL-00002', 'AT:ATL-00001', 'PO', 'NCC'] });
  b.chay('VGB_GHIM = ["GOMMUA", "AT:ATL-00002", "AT:ATL-00001", "PO", "NCC"];');
  b.chay('go(scrAtelierTao)'); await nghi();
  b.chay('document.getElementById("atlCau").value = "So giá bơ giả cho 48 kg"');
  bam(b, '#atlXem'); await nghi(); await nghi();
  b.g.__chon = 'PO';
  bam(b, '#atlLuu'); await nghi(); await nghi(); await nghi();
  kq.luu_bo_po = b.g.__ghim.slice();
  /* 6. Trả lời xem trước chậm, người dùng đã lùi về: không vẽ đè màn đang đứng. */
  const c = appMoi({});
  c.chay('go(function () { scrNhom(vgbNhomTheoKhoa("TM")); })'); await nghi(); await nghi();
  c.chay('go(scrAtelierTao)'); await nghi();
  c.chay('document.getElementById("atlCau").value = "So giá bơ giả"');
  c.g.__cham = true;
  bam(c, '#atlXem'); await nghi();
  c.chay('back()'); await nghi(); await nghi();
  const vc = c.chay('window.VE.length');
  c.g.__nha(); await nghi(); await nghi();
  kq.cham = { ve_them: c.chay('window.VE.length') - vc, kq: c.chay('ATL.kq') === null };
  /* 7. Mở từ ô ghim trang chủ: vgbGo("AT:...") hỏi máy chủ đúng app; Tắt app bỏ ghim. */
  const d = appMoi({ ghim: ['AT:ATL-00002'] });
  d.chay('VGB_GHIM = ["AT:ATL-00002"];');
  d.chay('vgbGo("AT:ATL-00002")'); await nghi(); await nghi();
  kq.mo_ghim = { mo: goiTen(d, 'atelier.mo').map(x => x.a.name), ten: cuoi(d).indexOf('App ATL-00002') >= 0, nut_tat: cuoi(d).indexOf('id="atlTat"') >= 0 };
  kq.mo_mot_vuot = (cuoi(d).match(/Vượt ngưỡng<\/span>/g) || []).length;
  bam(d, '#atlTat'); await nghi(); await nghi(); await nghi();
  kq.tat = { goi: goiTen(d, 'atelier.tat').map(x => x.a.name), ghim: d.g.__ghim.slice(), hub: !!d.chay('VGB_HUB["AT:ATL-00002"]') };
  /* 8. Người không có vai Thu mua (vd. Kế toán thấy phân hệ qua Công nợ): không có nút + Tạo app. */
  const e = appMoi({ duoc: false });
  e.chay('go(function () { scrNhom(vgbNhomTheoKhoa("TM")); })'); await nghi(); await nghi();
  kq.khong_quyen = { an_nut: e.chay('document.querySelector("[data-attao]").style.display') === 'none',
    chu: e.chay('document.getElementById("atlDs").innerHTML').indexOf('chưa có vai Thu mua') >= 0 };
  /* 9. Codex #849: bấm Lưu riêng rồi Lưu và ghim khi máy chủ chưa trả lời: chỉ một lần lưu, hai nút cùng khoá. */
  const f = appMoi({});
  f.chay('go(scrAtelierTao)'); await nghi();
  f.chay('document.getElementById("atlCau").value = "So giá bơ giả cho 48 kg"');
  bam(f, '#atlXem'); await nghi(); await nghi();
  f.g.__chamLuu = true;
  bam(f, '#atlLuuRieng'); await nghi();
  const khoa = f.chay('[document.getElementById("atlLuu").disabled, document.getElementById("atlLuuRieng").disabled]');
  bam(f, '#atlLuu'); await nghi();
  f.g.__nhaLuu(); await nghi(); await nghi(); await nghi();
  kq.luu_hai_nut = { so_lan: goiTen(f, 'atelier.luu').length, khoa: khoa };
  /* 10. Codex #849: Xem trước chậm, lùi về, bấm + Tạo app lại và gõ câu mới; lời đáp cũ về không được ghi vào bản nháp mới. */
  const h2 = appMoi({});
  h2.chay('go(function () { scrNhom(vgbNhomTheoKhoa("TM")); })'); await nghi(); await nghi();
  bam(h2, '[data-attao]'); await nghi();
  h2.chay('document.getElementById("atlCau").value = "So giá bơ giả cũ"');
  h2.g.__cham = true;
  bam(h2, '#atlXem'); await nghi();
  const nhaCu = h2.g.__nha;
  h2.chay('back()'); await nghi(); await nghi();
  bam(h2, '[data-attao]'); await nghi();
  h2.chay('document.getElementById("atlCau").value = "Câu mới đang gõ"');
  const vh = h2.chay('window.VE.length');
  nhaCu(); await nghi(); await nghi();
  kq.mo_lai_tao = { kq: h2.chay('ATL.kq') === null, ve_them: h2.chay('window.VE.length') - vh, cau: h2.chay('document.getElementById("atlCau").value') };
  /* 11. Codex #849: máy không nhận ra mặt hàng thì vẫn có nút Tìm trong danh mục mặt hàng. */
  const t = appMoi({});
  t.g.__khongThay = true;
  t.chay('go(scrAtelierTao)'); await nghi();
  t.chay('document.getElementById("atlCau").value = "So giá bơ lạ cho 48 kg"');
  bam(t, '#atlXem'); await nghi(); await nghi();
  kq.khong_thay_mon = { hoi: cuoi(t).indexOf('chọn trong danh mục') >= 0, nut_tim: cuoi(t).indexOf('data-atltim') >= 0 };
  /* 12. v898 nói thay gõ: micro cạnh ô Tạo app và ô sửa, nghe tiếng Việt, ghi nối chữ vào ô, bấm lại thì dừng.
   * Máy không có nhận giọng nói hoặc bị chặn micro: chỉ cách dùng micro trên bàn phím. */
  function srGia(g) {
    g.__sr = [];
    g.webkitSpeechRecognition = function () { this.dung = 0; this.huy = 0; g.__sr.push(this); };
    g.webkitSpeechRecognition.prototype.start = function () { this.batDau = 1; };
    g.webkitSpeechRecognition.prototype.stop = function () { this.dung++; if (this.onend) this.onend(); };
    g.webkitSpeechRecognition.prototype.abort = function () { this.huy++; };
  }
  function kq1(chu, xong) { const r = [{ transcript: chu }]; r.isFinal = !!xong; return { resultIndex: 0, results: [r] }; }
  const n = appMoi({});
  srGia(n.g);
  n.chay('window.BT = []; baoTin = function (a, b) { window.BT.push(b); return Promise.resolve(); };');
  n.chay('go(scrAtelierTao)'); await nghi();
  const mic1 = cuoi(n).indexOf('data-atlmic="atlCau"') >= 0;
  bam(n, '[data-atlmic="atlCau"]'); await nghi();
  const r1 = n.g.__sr[0] || {};
  const dangNghe = n.chay('document.querySelector("[data-atlmic=atlCau]").classList.contains("on")');
  r1.onresult(kq1('so giá bơ', false));
  const tam = n.chay('document.getElementById("atlCau").value');
  r1.onresult(kq1('so giá bơ cho 48 kg', true));
  bam(n, '[data-atlmic="atlCau"]'); await nghi();
  kq.noi_tao = { mic: mic1, lang: r1.lang, bat: r1.batDau, dang_nghe: dangNghe, tam: tam, dung: r1.dung,
    gia_tri: n.chay('document.getElementById("atlCau").value'),
    tat_den: n.chay('document.querySelector("[data-atlmic=atlCau]").classList.contains("on")') };
  /* Nói tiếp vào ô đã có chữ: nối vào sau, không xoá chữ cũ. Xem trước gửi đúng câu đã nói. */
  bam(n, '[data-atlmic="atlCau"]'); await nghi();
  const r2 = n.g.__sr[1] || {};
  r2.onresult(kq1('tính cả phí giao', true)); r2.onend();
  const cauNoi = n.chay('document.getElementById("atlCau").value');
  bam(n, '#atlXem'); await nghi(); await nghi();
  kq.noi_noi = { gia_tri: cauNoi, gui: (goiTen(n, 'atelier.xem_truoc')[0] || { a: {} }).a.cau,
    mic_sua: cuoi(n).indexOf('data-atlmic="atlSua"') >= 0 };
  /* Bị chặn micro: báo cách cho phép; máy không có nhận giọng nói: chỉ micro bàn phím. */
  bam(n, '[data-atlmic="atlSua"]'); await nghi();
  const r3 = n.g.__sr[2] || {};
  r3.onerror({ error: 'not-allowed' });
  const chan = n.chay('window.BT.slice()');
  const m2 = appMoi({});
  m2.chay('window.BT = []; baoTin = function (a, b) { window.BT.push(b); return Promise.resolve(); };');
  m2.chay('go(scrAtelierTao)'); await nghi();
  bam(m2, '[data-atlmic="atlCau"]'); await nghi();
  kq.noi_loi = { chan: chan, sua_tat: n.chay('document.querySelector("[data-atlmic=atlSua]").classList.contains("on")'),
    khong_co: m2.chay('window.BT.slice()') };
  /* Màn app đã lưu cũng có micro cạnh ô Mô tả điều muốn sửa. */
  const o2 = appMoi({});
  srGia(o2.g);
  o2.chay('scrAtelierMo("ATL-00002")'); await nghi(); await nghi();
  bam(o2, '[data-atlmic="atlSua"]'); await nghi();
  (o2.g.__sr[0] || {}).onresult(kq1('đổi thành 60 kg', true)); (o2.g.__sr[0] || {}).onend();
  kq.noi_mo = o2.chay('document.getElementById("atlSua").value');
  /* 13. v898: máy hỏi loại app thì có hai nút trả lời; bấm là gửi loại, không cần gõ. */
  const lp = appMoi({});
  lp.g.__khongLoai = true;
  lp.chay('go(scrAtelierTao)'); await nghi();
  lp.chay('document.getElementById("atlCau").value = "whipping"');
  bam(lp, '#atlXem'); await nghi(); await nghi();
  const coChip = /data-atlloai="so_gia"/.test(cuoi(lp)) && /data-atlloai="theo_doi_gia"/.test(cuoi(lp));
  lp.g.__khongLoai = false;
  bam(lp, '[data-atlloai="theo_doi_gia"]'); await nghi(); await nghi();
  const gl = goiTen(lp, 'atelier.xem_truoc')[1] || { a: {} };
  kq.chip_loai = { co_chip: coChip, loai: gl.a.loai, cau: gl.a.cau, het_chip: !/data-atlloai=/.test(cuoi(lp)) };
  /* 14. v898: Tìm trong danh mục hỏi máy chủ theo chữ gõ, tìm ra cả mặt hàng ngoài 500 dòng đầu; chọn là gửi mã. */
  const tc = appMoi({});
  tc.g.setTimeout = function (f) { f(); return 0; };
  tc.g.__khongThay = true;
  tc.chay('go(scrAtelierTao)'); await nghi();
  tc.chay('document.getElementById("atlCau").value = "So giá bơ lạ cho 48 kg"');
  bam(tc, '#atlXem'); await nghi(); await nghi();
  tc.g.__khongThay = false;
  bam(tc, '[data-atltim]'); await nghi(); await nghi();
  const dau = tc.chay('document.querySelectorAll(".shi").length');
  tc.chay('var o = document.getElementById("atlTimO"); o.value = "whipping"; o.oninput();'); await nghi(); await nghi();
  const tim = goiTen(tc, 'tim_kiem.tim');
  const dongs = tc.chay('Array.prototype.map.call(document.querySelectorAll(".shi"), function (x) { return x.textContent; })');
  tc.chay('(function () { var r = document.querySelector(".shi"); r.parentNode.onclick({ target: r }); })()'); await nghi(); await nghi();
  const gm = goiTen(tc, 'atelier.xem_truoc').pop() || { a: {} };
  kq.tim_danh_muc = { dau: dau, tu_khoa: tim.map(x => x.a.tu_khoa), dong: dongs.map(x => x.split('Tính kho')[0].replace(/^[^A-Za-zÀ-ỹ]+/, '')), chon: gm.a.mat_hang,
    dong_sheet: tc.chay('document.getElementById("atlTimO")') === null };
  /* Lỗi mạng khi tìm: báo bằng chữ trong danh sách, không im lặng. */
  tc.g.__timLoi = true;
  tc.chay('atlTimMon()'); await nghi(); await nghi();
  kq.tim_loi = tc.chay('document.querySelector(".shl").textContent').indexOf('Chưa tìm được') >= 0;
  /* Codex #859: gõ rồi đóng ô chọn trong lúc chờ 250 ms, mở lại ô mới: bộ hẹn của ô cũ không được chạy,
     không làm ô mới đứng ở "Đang tìm...". */
  const hc = appMoi({});
  const hen = [];
  hc.g.setTimeout = function (f) { hen.push(f); return hen.length; };
  hc.g.clearTimeout = function (i) { if (i) hen[i - 1] = null; };
  hc.chay('atlTimMon()'); await nghi(); await nghi();
  hc.chay('var o = document.getElementById("atlTimO"); o.value = "whipping"; o.oninput();');
  hc.chay('document.querySelector(".x").onclick()'); await nghi();
  hc.chay('atlTimMon()'); await nghi(); await nghi();
  const truocHen = goiTen(hc, 'tim_kiem.tim').length;
  hen.forEach(function (f) { if (f) f(); }); await nghi(); await nghi();
  kq.tim_dong_cu = { goi_them: goiTen(hc, 'tim_kiem.tim').length - truocHen,
    dang_tim: hc.chay('document.querySelector(".shl").textContent').indexOf('Đang tìm') >= 0,
    so_dong: hc.chay('document.querySelectorAll(".shi").length') };
  /* 15. v898: hàng chip trạng thái có đếm ở đầu danh sách báo giá, bấm để lọc. */
  const lc = appMoi({});
  lc.chay('go(scrAtelierTao)'); await nghi();
  lc.chay('document.getElementById("atlCau").value = "So giá bơ giả cho 48 kg"');
  bam(lc, '#atlXem'); await nghi(); await nghi();
  const chips = lc.chay('Array.prototype.map.call(document.querySelectorAll("[data-atlloc]"), function (c) { return c.textContent; })');
  const hien = function () { return lc.chay('Array.prototype.map.call(document.querySelectorAll(".atldong"), function (d) { return d.getAttribute("data-atlnhom") + ":" + (d.style.display === "none" ? 0 : 1); }).join(",") + "|" + document.getElementById("atlBoDs").style.display'); };
  bam(lc, '[data-atlloc="khong"]');
  const khong = hien();
  bam(lc, '[data-atlloc="tat"]');
  kq.chip_loc = { chips: chips, khong: khong, tat: hien() };
  kq.no_nen = NO_NEN;
  process.stdout.write(JSON.stringify(kq));
})().catch(function (e) { process.stdout.write(JSON.stringify({ loi: String(e && e.stack || e) })); });
