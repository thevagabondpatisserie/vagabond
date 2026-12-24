/* v1006: nút Tải lại #vgbTai trên mọi màn, chạy NGUYÊN app_bep.js như trang /bep, máy chủ giả ở tầng fetch.
 * Bấm nút thật (onclick của #vgbTai), xem màn có hỏi lại máy chủ, có giữ phần đang nhập, có báo thật không.
 *   node tai_lai_1006.js                       in JSON kết quả
 *   NGUON_APP=/tmp/app_bep_cu.js node ...      chạy trên app ghép bản khác để thấy đỏ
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

function khoMoi() { const m = {}; return { getItem: k => (k in m ? m[k] : null), setItem: (k, v) => { m[k] = String(v); }, removeItem: k => { delete m[k]; }, key: i => Object.keys(m)[i] || null, get length() { return Object.keys(m).length; } }; }

function traLoi(status, obj) {
  const t = JSON.stringify(obj);
  return Promise.resolve({ ok: status >= 200 && status < 300, status: status, text: () => Promise.resolve(t), json: () => Promise.resolve(obj) });
}
function appMoi(uiB) {
  const tl = dom.taiLieuGia();
  const nghe = {};
  tl.addEventListener = (k, f) => { (nghe[k] = nghe[k] || []).push(f); };
  tl.readyState = 'loading';
  if (!tl.head) tl.head = tl.createElement('head');
  if (!tl.documentElement) tl.documentElement = tl.createElement('html');
  const vgb = tl.createElement('div'); vgb.id = 'vgb'; tl.body.appendChild(vgb);
  const goi = [], hen = [];
  const g = {
    console: { log() {}, warn() {}, error() {}, info() {} }, document: tl,
    navigator: { userAgent: 'node', onLine: true },
    location: { href: 'https://app.x/bep', pathname: '/bep', hostname: 'app.x', search: '', hash: '', origin: 'https://app.x', replace() {}, reload() { goi.push('RELOAD'); } },
    history: { pushState() {}, replaceState() {}, back() {}, state: null },
    frappe: { session: { user: 'gia@vagabond.invalid' }, csrf_token: 'x' },
    localStorage: khoMoi(), sessionStorage: khoMoi(),
    setTimeout: (f, ms) => { hen.push([f, ms]); return hen.length; }, clearTimeout() {}, setInterval: () => 0, clearInterval() {},
    requestAnimationFrame: f => f(), matchMedia: () => ({ matches: false, addEventListener() {}, addListener() {} }),
    addEventListener() {}, removeEventListener() {}, getComputedStyle: () => ({}),
    URL, URLSearchParams, Blob, Intl, TextEncoder, AbortController
  };
  g.window = g; g.self = g; g.__hong = false; g.__tra = {}; g.__cau = [];
  g.fetch = function (url) {
    const m = String(url).replace(/^.*\/api\/method\//, '').split('?')[0];
    goi.push(m);
    if (g.__giu && g.__giu[m]) return new Promise(r => { const t = g.__giu[m]; g.__giu[m] = () => { delete g.__giu[m]; r(traLoi(200, { message: t })); }; });
    if (g.__hong) return Promise.reject(new TypeError('Failed to fetch'));
    return traLoi(200, { message: m in g.__tra ? g.__tra[m] : (/get_list$/.test(m) ? [] : {}) });
  };
  vm.createContext(g);
  KICH.runInContext(g);
  const chay = c => g.__k.chay(c);
  chay('toast = function (s) { window.__cau.push(String(s)); }; busy = function () {}; S.user = "gia@vagabond.invalid"; S.roles = [];' +
    'window.__hoi = []; window.__dap = true; confirmSheet = function (t) { window.__hoi.push(t); return Promise.resolve(window.__dap); };' +
    (uiB ? 'uiB = function () { return true; };' : ''));
  const a = { g, goi, chay, tl, hen };
  a.nut = () => tl.getElementById('vgbTai');
  a.bam = async () => { const n = a.nut(); if (n && n.onclick) n.onclick(); await nghi(); await nghi(); };
  a.hetQuay = async () => { hen.splice(0).filter(x => x[1] === 500).forEach(x => x[0]()); await nghi(); };
  a.go = (id, v) => { const o = tl.getElementById(id); o.value = v; (nghe.input || []).forEach(f => f({ target: o, type: 'input' })); };
  a.don = () => { goi.length = 0; g.__cau.length = 0; g.__hoi.length = 0; };
  a.so = () => ({ goi: goi.filter(x => x === 'gia.doc').length, hoi: g.__hoi.length, cau: g.__cau.join('|') });
  return a;
}
/* Màn giả hỏi máy chủ mỗi lần vẽ; opt và thân màn đưa vào. */
const MAN = (than, opt) => 'window.__man = async function () { frame("Màn giả", "<div class=\\"emp\\">⏳</div>"); var r = await api("gia.doc", {}); frame("Màn giả thật", ' +
  JSON.stringify(than) + ' + "<i id=\\"so\\">" + (r.so || 0) + "</i>", ' + (opt || '{}') + '); }; reset(function () { frame("Trang chủ", "x"); }); go(window.__man);';

process.on('unhandledRejection', function () { });
(async function () {
  const kq = {};
  /* 1. Tải lại đúng màn đang đứng, có số mới, không tải cả app, không rời màn. */
  let a = appMoi(); a.g.__tra['gia.doc'] = { so: 1 };
  a.chay(MAN('<div>a</div>')); await nghi();
  a.don(); a.g.__tra['gia.doc'] = { so: 2 };
  const chong = a.chay('S.stack.length');
  await a.bam();
  kq.tai_lai = Object.assign(a.so(), { so_moi: a.tl.getElementById('so').textContent, chong_nhu_cu: a.chay('S.stack.length') === chong ? 1 : 0,
    tai_ca_app: a.goi.indexOf('RELOAD') >= 0 ? 1 : 0, dang_quay: a.nut().getAttribute('aria-busy') });
  await a.bam();                               /* bấm đúp lúc còn quay: không hỏi thêm */
  kq.bam_dup = a.so().goi;
  await a.hetQuay(); kq.het_quay = a.nut().getAttribute('aria-busy');
  await a.bam(); kq.bam_lai_sau = a.so().goi;

  /* 2. Đang gõ dở: hỏi một câu; bấm Huỷ giữ nguyên chữ; đồng ý thì tải. */
  a = appMoi(); a.chay(MAN('<input id="oNhap" value="">')); await nghi(); a.don();
  a.go('oNhap', 'đang gõ'); a.g.__dap = false; await a.bam();
  kq.go_do_huy = Object.assign(a.so(), { con_chu: a.tl.getElementById('oNhap').value });
  a.g.__dap = true; await a.bam(); kq.go_do_dong_y = a.so();
  await a.hetQuay(); a.don(); await a.bam(); kq.tai_xong_khong_hoi_nua = a.so();

  /* 3. Ô tìm không phải nhập liệu. */
  a = appMoi(); a.chay(MAN('<input id="gTim" placeholder="Tìm món">')); await nghi(); a.don();
  a.go('gTim', 'bánh'); await a.bam(); kq.o_tim = a.so();

  /* 4. Biết chắc còn phần chưa lưu: không tải. */
  a = appMoi(); a.chay(MAN('<div></div>')); await nghi(); a.don();
  a.chay('S.chuaLuu = window.__man'); await a.bam(); kq.chua_luu = a.so();
  a = appMoi(); a.chay(MAN('<div></div>', '{ dangDo: function () { return true; } }')); await nghi(); a.don();
  await a.bam(); kq.dang_do = a.so();

  /* 5. Cách tải riêng của màn. */
  a = appMoi(); a.chay(MAN('<div></div>', '{ taiLai: function () { window.__rieng = (window.__rieng || 0) + 1; } }')); await nghi(); a.don();
  await a.bam(); kq.rieng = Object.assign(a.so(), { rieng: a.g.__rieng });

  /* 6. Mất mạng: không im lặng. Màn không hỏi máy chủ: nói thật. */
  a = appMoi(); a.chay('window.__man = async function () { if (!window.__da) frame("M", "<b id=\\"noi\\">cũ</b>"); window.__da = 1; await api("gia.doc", {}); }; reset(function () { frame("Trang chủ", "x"); }); go(window.__man);'); await nghi(); a.don();
  a.g.__hong = true; await a.bam();
  kq.mat_mang = { cau: /^Chưa tải lại được/.test(a.g.__cau.join('|')) ? 1 : 0, con_noi_dung: a.tl.getElementById('noi') ? 1 : 0 };
  a = appMoi(); a.chay('reset(function () { frame("Trang chủ", "x"); }); go(function () { frame("Màn tĩnh", "x"); });'); await nghi(); a.don();
  await a.bam(); kq.khong_hoi_may_chu = /màn trước/.test(a.g.__cau.join('|')) ? 1 : 0;

  /* 7. Trang chủ cũng có nút; mỗi màn một nút, cả hai giao diện, đứng ngay sau nút Trang chủ. */
  const viTri = x => (x.tl.getElementById('vgb').innerHTML.match(/id="vgb(Home|Tai|Act)"/g) || []).join(',').replace(/id=|"|vgb/g, '');
  kq.vi_tri = [0, 1].map(u => { const x = appMoi(u); x.chay('reset(function () { frame("Trang chủ", "x"); });'); const t = viTri(x);
    x.chay('go(function () { frame("Màn", "x", { action: "⚙" }); });'); return t + ' / ' + viTri(x); });

  /* 8. Màn thật: Duyệt yêu cầu mua, Chi tiết máy đọc lại từ máy chủ. */
  a = appMoi();
  a.g.__tra['vagabond.bao_tri.chi_tiet'] = { name: 'GIA-1', ten_may: 'Máy giả mới', loai: '', ten_diem: '' };
  a.chay('TBI.d = { name: "GIA-1", ten_may: "Máy giả cũ", loai: "", ten_diem: "" }; reset(function () { frame("Trang chủ", "x"); }); go(scrTbiCt);'); await nghi(); a.don();
  await a.bam();
  kq.chi_tiet_may = { goi: a.goi.filter(x => /bao_tri.chi_tiet/.test(x)).length, ten: a.chay('VGB_TD') };
  /* Màn Tính tiền: số đang gõ và giỏ hàng còn nguyên, cấu hình đọc lại; mất mạng thì bản cũ còn dùng. */
  a = appMoi();
  const CH = { nguon: [], pt: [], diem: [{ ma: 'GIA', ten_ngan: 'Quầy giả', gia_rieng: {} }] };
  a.g.__tra['vagabond.ban_hang.cau_hinh_ban_hang'] = CH;
  a.g.__ch = CH;
  a.chay('posQuay = window.__ch.diem[0]; reset(function () { frame("Trang chủ", "x"); }); go(scrPosQuay);'); await nghi(); await nghi();
  a.chay('posDon.mon.push({ item_code: "GIA-BANH", item_name: "Bánh giả", qty: 1, rate: 1000 })');
  a.don(); if (a.tl.getElementById('posTen')) a.go('posTen', 'Khách giả');
  await a.bam();
  kq.tinh_tien = { co_o: a.tl.getElementById('posTen') ? 1 : 0, goi: a.goi.filter(x => /cau_hinh_ban_hang/.test(x)).length, hoi: a.g.__hoi.length, ten: a.chay('posDon.ten'), mon: a.chay('posDon.mon.length') };
  await a.hetQuay(); a.don(); a.g.__hong = true; await a.bam();
  kq.tinh_tien_mat_mang = { bao: /^Chưa tải lại được/.test(a.g.__cau.join('|')) ? 1 : 0, con_cau_hinh: a.chay('!!(CFGBH && CFGBH.diem.length)') ? 1 : 0, mon: a.chay('posDon.mon.length') };
  /* 9. (Codex #986) Câu trả lời về muộn sau khi đã sang màn khác: không vẽ đè màn mới. */
  const muon = async (mo, m, tra) => {
    const x = appMoi(); x.chay('reset(function () { frame("Trang chủ", "x"); });'); x.chay(mo); await nghi(); await nghi();
    x.g.__giu = {}; x.g.__giu[m] = tra; await x.bam();
    const dangCho = typeof x.g.__giu[m] === 'function' ? 1 : 0;
    x.chay('go(function () { frame("Màn khác", "<b>khác</b>"); });'); await nghi();
    if (dangCho) x.g.__giu[m](); await nghi(); await nghi(); await nghi();
    return dangCho + ' ' + x.chay('VGB_TD');
  };
  kq.muon = [
    await muon('go(function () { frame("Việc hôm nay", "x", { taiLai: bsTaiLaiMan }); });', 'vagabond.phan_tich.tinh_lai', {}),
    await muon('DCN.ma = "GIA"; DCN.d = { ma: "GIA", ngay_dot: "2026-12-10", dong: [] }; DCN.sua = {}; go(function () { frame("Dự chi", "x", { taiLai: dcnSoanLai }); });', 'vagabond.du_chi.soan_lai', { ma: 'GIA', ngay_dot: '2026-12-10', dong: [] }),
    await muon('go(scrBangSang);', 'vagabond.phan_tich.bang_sang', { tab: '', ds: [] }),
    await muon('coQuyenTdh = function () { return true; }; go(scrTuDongHoa);', 'vagabond.viec_tu_dong.ds', { viec: [] }),
    await muon('coQuyenMua = function () { return true; }; go(scrGomMua);', 'vagabond.gom_mua.ds', { mon: [] }),
    await muon('go(scrDuChi);', 'vagabond.du_chi.ds', { dot: [] })
  ];
  /* 10. (Codex #986) Biên tập menu: sửa và tự lưu xong trong lúc lượt đọc cũ còn chờ thì bản cũ không được đè lên. */
  a = appMoi();
  const D = mt => ({ diem: 'GIA', nhap: { mon: { M: { mo_ta: mt } } }, thay_doi: [] });
  a.g.__d = D('cũ');
  a.chay('BTM = { d: window.__d, loi: "" }; reset(function () { frame("Trang chủ", "x"); }); go(function () { frame("Món", "x", { taiLai: btmTaiLai }); });'); await nghi();
  a.g.__giu = { 'vagabond.bien_tap_menu.mo': D('cũ') };
  await a.bam();
  a.chay('BTM.d.nhap.mon.M.mo_ta = "mới"');
  a.g.__tra['vagabond.bien_tap_menu.mo'] = D('mới');
  a.g.__giu['vagabond.bien_tap_menu.mo'](); await nghi(); await nghi(); await nghi();
  kq.bien_tap = a.chay('BTM.d.nhap.mon.M.mo_ta');
  process.stdout.write(JSON.stringify(kq));
})().catch(function (e) { process.stdout.write(JSON.stringify({ loi: String(e && e.stack || e) })); });
