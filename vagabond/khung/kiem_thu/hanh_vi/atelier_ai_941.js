/* v941 App AI mọi bộ phận (anh Việt 22/12/2026): chip nguồn chia nhóm, khung "Máy cần biết thêm" khi lời dặn thiếu
 * (hỏi TRƯỚC khi chạy, chưa tốn tiền), ô Lần này làm gì, Chạy luôn để AI tự chọn, kết quả bài viết có ảnh món và nút Chép.
 * Nạp NGUYÊN app_bep.js như trang /bep, máy chủ giả trả lời theo tên hàm. Dữ liệu giả.
 *
 *   node atelier_ai_941.js                         in JSON kết quả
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

const NHOM = { giong_van: 'Thương hiệu và món', mon: 'Thương hiệu và món', so_tay: 'Vận hành', ton_kho: 'Vận hành', doanh_so: 'Vận hành',
  mat_hang: 'Thu mua', ncc: 'Thu mua', bao_gia: 'Thu mua', web: 'Mạng' };
const CC = Object.keys(NHOM).map(k => ({ k, ten: 'Nguồn ' + k, giai: 'Giải ' + k, nhom: NHOM[k], duoc: k !== 'bao_gia' }));
const LICH = [{ k: 'tay', ten: 'Khi bấm nút', giai: 'Chỉ khi bấm.' }, { k: 'sang', ten: 'Mỗi sáng', giai: '7 giờ.' }];
const HOI = ['Viết cho món nào hay dịp nào?', 'Bài đăng ở đâu: Facebook, Instagram, Zalo hay trang web?'];
function chMoi(x) { return Object.assign({ loai: 'app_ai', phan_he: 'chung', ten: 'Content giả', loi_dan: 'Viết content theo chuẩn Vagabond', cong_cu: ['giong_van', 'mon'], lich: 'tay' }, x || {}); }
function goiCh(ch) { return { cau_hinh: ch, mo_ta: ['AI được đọc: x', 'Chạy: Khi bấm nút'], cong_cu: CC, lich: LICH, tran_app: 50000, tran_tiem: 300000, uoc: 3500, hoi_lai: [], hoi: HOI }; }
const BAI = 'Dòng một của bài <b>giả</b>\n\nDòng hai #vagabond';
const KQ_XONG = { tom_tat: 'Đã chọn bánh Noel giả', bai_viet: [{ tieu_de: 'Caption Noel giả', noi_dung: BAI, anh: 'https://anh.example/noel.jpg' }],
  muc: [], viec_de_xuat: [] };
function khoMoi() { const m = {}; return { getItem: k => (k in m ? m[k] : null), setItem: (k, v) => { m[k] = String(v); }, removeItem: k => { delete m[k]; }, key: i => Object.keys(m)[i] || null, get length() { return Object.keys(m).length; } }; }

function appMoi() {
  const tl = dom.taiLieuGia();
  tl.addEventListener = () => {}; tl.readyState = 'loading';
  if (!tl.head) tl.head = tl.createElement('head');
  if (!tl.documentElement) tl.documentElement = tl.createElement('html');
  const vgb = tl.createElement('div'); vgb.id = 'vgb'; tl.body.appendChild(vgb);
  const goi = [], hen = [], chep = [];
  const g = {
    console: { log() {}, warn() {}, error() {}, info() {} }, document: tl,
    navigator: { userAgent: 'node', onLine: true, clipboard: { writeText: t => { chep.push(t); return Promise.resolve(); } } },
    location: { href: 'https://app.x/bep', pathname: '/bep', hostname: 'app.x', search: '', hash: '', origin: 'https://app.x', replace() {}, reload() {} },
    history: { pushState() {}, replaceState() {}, back() {}, state: null },
    frappe: { session: { user: 'mk@vagabond.invalid' }, csrf_token: 'x' },
    localStorage: khoMoi(), sessionStorage: khoMoi(), fetch: () => new Promise(() => {}),
    setTimeout: (f, ms) => { hen.push({ f, ms }); return hen.length; }, clearTimeout() {}, setInterval: () => 0, clearInterval() {},
    requestAnimationFrame: f => f(), matchMedia: () => ({ matches: false, addEventListener() {}, addListener() {} }),
    addEventListener() {}, removeEventListener() {}, getComputedStyle: () => ({}),
    URL, URLSearchParams, Blob, Intl, TextEncoder
  };
  g.window = g; g.self = g;
  g.__lan = 'Chưa';
  g.__api = function (m, a) {
    goi.push({ m: m.replace('vagabond.', ''), a: a || {} });
    if (m === 'vagabond.ghim.lay') return Promise.resolve({ ghim: [], toi_da: 5, atelier: {}, atelier_tao: true });
    if (m === 'vagabond.atelier.xem_truoc') return Promise.resolve({ app_ai: { cau: a.cau } });
    if (m === 'vagabond.atelier_ai.xem_truoc') return Promise.resolve(goiCh(a.cau_hinh ? JSON.parse(a.cau_hinh) : chMoi({ loi_dan: a.cau })));
    if (m === 'vagabond.atelier_ai.chay') {
      if (!a.lan_nay && !a.bo_hoi) return Promise.resolve({ hoi: HOI });
      g.__lan = 'Xong'; g.__lanNay = a.lan_nay || '';
      return Promise.resolve({ lan: 'LAN-1', da_co: false });
    }
    if (m === 'vagabond.atelier_ai.luu') return Promise.resolve({ name: 'ATL-AI1', ten: 'Content giả' });
    if (m === 'vagabond.atelier.mo') return Promise.resolve(moApp0(a.name));
    if (m === 'frappe.client.get_list' || m === 'vagabond.khung.ds.danh_ba') return Promise.resolve([]);
    return Promise.resolve({});
  };
  function moApp0(name) {
    const lan = g.__lan === 'Chưa' ? null : { name: 'LAN-1', trang_thai: g.__lan, theo_lich: false, bat_dau: '2026-12-22 09:30:00', tien: 2100, loi: '',
      lan_nay: g.__lanNay || '', ket_qua: KQ_XONG };
    return Object.assign(goiCh(chMoi()), { name, ten: 'Content giả', loai: 'app_ai', loi: [], cua_toi: true, chia_se: false, chu_ten: '',
      bo_phan: 'Marketing', chay_tiep: '', lan: lan ? [lan] : [], moi: lan, da_dung_thang: 2100, luot_con: 9 });
  }
  vm.createContext(g);
  KICH.runInContext(g);
  const chay = c => g.__k.chay(c);
  chay([
    'window.VE = [];',
    'frame = (function (f) { return function (t, html, opt) { window.VE.push(String(t) + "|" + String(html || "")); return f(t, html, opt); }; })(frame);',
    'window.TOAST = []; toast = function (t) { window.TOAST.push(String(t)); }; busy = function () {}; baoTin = function (m) { window.BAO = m; };',
    'rawCall = function (m, a) { return window.__api(m, a); };',
    'S.user = "mk@vagabond.invalid"; S.roles = ["Marketing"]; VGB_ATL_TAO = true;'
  ].join('\n'));
  return { g, goi, chay, hen, chep };
}
function cuoi(a) { const ve = a.chay('window.VE'); return ve[ve.length - 1] || ''; }
function bam(a, chon) { return a.chay('(function () { var b = document.getElementById("vgbBody"); var el = b.querySelector(' + JSON.stringify(chon) + '); if (!el) return "khong-thay"; return b.onclick({ target: el }); })()'); }
function goiTen(a, m) { return a.goi.filter(x => x.m === m); }
const NO_NEN = [];
process.on('unhandledRejection', function (e) { NO_NEN.push(String(e && e.message)); });

(async function () {
  const kq = {};
  /* 1. Tạo app viết content: chip chia 4 nhóm, đủ 9 nguồn; lời dặn thiếu thì khung Máy cần biết thêm hiện ngay. */
  const a = appMoi();
  a.chay('atlAiMoi("Viết content theo chuẩn Vagabond")'); await nghi(); await nghi();
  const v1 = cuoi(a);
  kq.tao = { nhom: ['Thương hiệu và món', 'Vận hành', 'Thu mua', 'Mạng'].filter(n => v1.indexOf('<div class="ainhom">' + n + '</div>') >= 0).length,
    chip: (v1.match(/data-aicc=/g) || []).length, can: v1.indexOf('Máy cần biết thêm') >= 0 && v1.indexOf('Viết cho món nào') >= 0,
    chua_ton: v1.indexOf('Chưa tốn tiền AI') >= 0, chay_luon: v1.indexOf('id="aiChayLuon"') >= 0 };
  /* 2. Trang app: ô Lần này làm gì trống, bấm Chạy ngay: máy chủ hỏi lại, KHÔNG mở lại app, khung hỏi có nút Chạy luôn. */
  a.chay('vgbGo("AT:ATL-AI1")'); await nghi(); await nghi();
  const v2 = cuoi(a);
  const mo0 = goiTen(a, 'atelier.mo').length;
  bam(a, '#aiChay'); await nghi(); await nghi();
  kq.hoi = { o: v2.indexOf('id="aiLanNay"') >= 0, goi: goiTen(a, 'atelier_ai.chay').map(x => [x.a.lan_nay, x.a.bo_hoi]),
    mo: goiTen(a, 'atelier.mo').length - mo0, khung: a.chay('document.getElementById("aiCanVo").innerHTML.indexOf("Chạy luôn, để AI tự chọn") >= 0'),
    nut: a.chay('document.getElementById("aiChay").disabled') === false && a.chay('document.getElementById("aiChay").textContent') === 'Chạy ngay' };
  /* 3. Gõ vào ô, màn vẽ lại (hỏi lần chạy, bấm làm mới): chữ còn nguyên. Rồi bấm Chạy ngay: gửi kèm lần này. */
  a.chay('document.getElementById("aiLanNay").value = "bài cho bánh Noel giả, đăng Facebook"');
  a.chay('scrAtelierMo("ATL-AI1")'); await nghi(); await nghi();
  kq.giu_chu = a.chay('document.getElementById("aiLanNay").value');
  bam(a, '#aiChay'); await nghi(); await nghi(); await nghi();
  const v3 = cuoi(a);
  kq.chay = { goi: goiTen(a, 'atelier_ai.chay').slice(-1).map(x => [x.a.lan_nay, x.a.bo_hoi])[0], o_trong: a.chay('document.getElementById("aiLanNay").value'),
    lan_nay: v3.indexOf('<b>Lần này:</b> bài cho bánh Noel giả, đăng Facebook') >= 0 };
  /* 4. Kết quả có bài viết: tiêu đề, ảnh món, giữ xuống dòng, chữ lạ đã thoát; bấm Chép thì chép đúng bài. */
  kq.bai = { tieu: v3.indexOf('Caption Noel giả') >= 0, anh: v3.indexOf('src="https://anh.example/noel.jpg"') >= 0,
    dong: v3.indexOf('Dòng một của bài &lt;b&gt;giả&lt;/b&gt;\n\nDòng hai') >= 0, thoat: v3.indexOf('<b>giả</b>') < 0, nut: v3.indexOf('data-aichep="0"') >= 0 };
  bam(a, '[data-aichep="0"]'); await nghi();
  kq.chep = { chu: a.chep[0] === BAI, nut: a.chay('document.getElementById("vgbBody").querySelector("[data-aichep=\\"0\\"]").textContent') };
  /* 5. Chạy luôn từ khung hỏi: gửi bo_hoi 1, không cần ô Lần này. */
  const b = appMoi();
  b.chay('vgbGo("AT:ATL-AI1")'); await nghi(); await nghi();
  bam(b, '#aiChay'); await nghi(); await nghi();
  bam(b, '#aiChayLuon'); await nghi(); await nghi();
  kq.chay_luon = goiTen(b, 'atelier_ai.chay').map(x => [x.a.lan_nay, x.a.bo_hoi]);
  /* 6. Codex #924: Lưu và chạy thử với lời dặn thiếu: máy chủ trả hỏi, chưa có lần chạy. Không báo "AI đang làm";
   * trang app mở ra có khung hỏi và nút Chạy luôn. */
  const c = appMoi();
  c.chay('atlAiMoi("Viết content theo chuẩn Vagabond")'); await nghi(); await nghi();
  c.chay('atlAiLuu(true, null)'); await nghi(); await nghi(); await nghi();
  kq.luu_hoi = { goi: goiTen(c, 'atelier_ai.chay').map(x => [x.a.lan_nay || '', x.a.bo_hoi || 0]),
    toast: c.chay('window.TOAST').slice(-1)[0],
    khung: c.chay('(function () { var x = document.getElementById("aiCanVo"); return !!x && x.innerHTML.indexOf("Viết cho món nào") >= 0 && x.innerHTML.indexOf("aiChayLuon") >= 0; })()') };
  kq.no_nen = NO_NEN;
  console.log(JSON.stringify(kq));
})().catch(function (e) { console.log(JSON.stringify({ loi: String(e && e.stack || e) })); });
