/* v917 Vagabond Atelier App AI tự do: câu không gắn mặt hàng chuyển sang màn App AI (không đòi chọn mặt hàng),
 * chip công cụ và lịch, lưu và chạy thử, trang kết quả nháp, hỏi lại lần chạy, người dùng chung chỉ chạy.
 * Nạp NGUYÊN app_bep.js như trang /bep, máy chủ giả trả lời theo tên hàm. Dữ liệu giả.
 *
 *   node atelier_ai_917.js                         in JSON kết quả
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

const CC = [{ k: 'mat_hang', ten: 'Danh mục mặt hàng', giai: 'Tên mặt hàng.', duoc: true }, { k: 'ncc', ten: 'Nhà cung cấp', giai: 'Tên nhà cung cấp.', duoc: true },
  { k: 'bao_gia', ten: 'Báo giá', giai: 'Giá đang mua.', duoc: false }, { k: 'web', ten: 'Tìm trên mạng', giai: 'Chỉ gửi lời dặn.', duoc: true }];
const LICH = [{ k: 'tay', ten: 'Khi bấm nút', giai: 'Chỉ khi bấm.' }, { k: 'sang', ten: 'Mỗi sáng', giai: '7 giờ.' }, { k: 'tuan', ten: 'Mỗi tuần', giai: 'Thứ Hai.' }, { k: 'thang', ten: 'Ngày 1 hằng tháng', giai: 'Ngày 1.' }];
function chMoi(x) { return Object.assign({ loai: 'app_ai', phan_he: 'thu_mua', ten: 'Nguồn trái cây giả', loi_dan: 'Tìm nguồn trái cây theo mùa', cong_cu: ['mat_hang', 'ncc', 'web'], lich: 'tay' }, x || {}); }
function goiCh(ch) { return { cau_hinh: ch, mo_ta: ['AI được đọc: x', 'Chạy: Khi bấm nút'], cong_cu: CC, lich: LICH, tran_app: 50000, tran_tiem: 300000, uoc: 3500, hoi_lai: [] }; }
const KQ_XONG = { tom_tat: 'Tháng 12 có dâu tây <script>x</script>', muc: [{ tieu_de: 'Đang vào mùa', dong: [{ ten: 'Dâu tây giả', nhan: 'Tháng 12 tới 3', chu: 'Chính vụ.', nguon: 'https://vi.example.org/dau' }] }],
  viec_de_xuat: ['Xin báo giá dâu tây'] };
function ngayLui(n) { const d = new Date(); d.setDate(d.getDate() - n); return d.getFullYear() + '-' + String(d.getMonth() + 1).padStart(2, '0') + '-' + String(d.getDate()).padStart(2, '0'); }
function khoMoi() { const m = {}; return { getItem: k => (k in m ? m[k] : null), setItem: (k, v) => { m[k] = String(v); }, removeItem: k => { delete m[k]; }, key: i => Object.keys(m)[i] || null, get length() { return Object.keys(m).length; } }; }


function appMoi(tuy) {
  tuy = tuy || {};
  const tl = dom.taiLieuGia();
  tl.addEventListener = () => {}; tl.readyState = 'loading';
  if (!tl.head) tl.head = tl.createElement('head');
  if (!tl.documentElement) tl.documentElement = tl.createElement('html');
  const vgb = tl.createElement('div'); vgb.id = 'vgb'; tl.body.appendChild(vgb);
  const goi = [], hen = [];
  const g = {
    console: { log() {}, warn() {}, error() {}, info() {} }, document: tl,
    navigator: { userAgent: 'node', onLine: true },
    location: { href: 'https://app.x/bep', pathname: '/bep', hostname: 'app.x', search: '', hash: '', origin: 'https://app.x', replace() {}, reload() {} },
    history: { pushState() {}, replaceState() {}, back() {}, state: null },
    frappe: { session: { user: 'tm@vagabond.invalid' }, csrf_token: 'x' },
    localStorage: khoMoi(), sessionStorage: khoMoi(), fetch: () => new Promise(() => {}),
    setTimeout: (f, ms) => { hen.push({ f, ms }); return hen.length; }, clearTimeout() {}, setInterval: () => 0, clearInterval() {},
    requestAnimationFrame: f => f(), matchMedia: () => ({ matches: false, addEventListener() {}, addListener() {} }),
    addEventListener() {}, removeEventListener() {}, getComputedStyle: () => ({}),
    URL, URLSearchParams, Blob, Intl, TextEncoder
  };
  g.window = g; g.self = g;
  g.__lan = tuy.lan || 'Xong';
  g.__api = function (m, a) {
    goi.push({ m: m.replace('vagabond.', ''), a: a || {} });
    if (m === 'vagabond.ghim.lay') return Promise.resolve({ ghim: [], toi_da: 5, atelier: {}, atelier_tao: true });
    if (m === 'vagabond.ghim.luu') return Promise.resolve({ ghim: JSON.parse(a.ghim), toi_da: 5 });
    if (m === 'vagabond.atelier.xem_truoc') return Promise.resolve({ app_ai: { cau: a.cau } });
    if (m === 'vagabond.atelier_ai.xem_truoc') {
      const ch = a.cau_hinh ? JSON.parse(a.cau_hinh) : chMoi({ loi_dan: a.cau });
      if (g.__treoXem) return new Promise(function (ok) { g.__thaXem = function () { ok(goiCh(ch)); }; });
      return Promise.resolve(goiCh(ch));
    }
    if (m === 'vagabond.atelier_ai.luu') {
      if (tuy.treo_luu) return new Promise(function (ok) { g.__thaLuu = function () { ok(moApp0('ATL-AI1', true)); }; });
      return Promise.resolve(moApp0('ATL-AI1', true));
    }
    if (m === 'vagabond.atelier_ai.chay') { g.__lan = 'Đang chạy'; return Promise.resolve({ lan: 'LAN-1', da_co: false }); }
    if (m === 'vagabond.atelier_ai.lan_chay') return Promise.resolve({ name: a.name, trang_thai: g.__lan });
    if (m === 'vagabond.atelier.mo') return Promise.resolve(moApp0(a.name, a.name !== 'ATL-AI7'));
    if (m === 'vagabond.atelier.ds_app') {
      return Promise.resolve({ tat: false, duoc_tao: true, bo_phan: 'Thu mua',
        cua_toi: [{ name: 'ATL-AI1', ten: 'Nguồn trái cây giả', loai: 'app_ai', lich: 'Mỗi sáng', anh: '', chia_se: false, canh_bao_chu: '', cua_toi: true, chu_ten: '', ngay: '', moi: true }],
        bo_phan_ds: [], goi_y: [{ phan_he: 'thu_mua', loai: 'app_ai', ten: 'Nguồn trái cây theo mùa', cau: 'Đầu mỗi tháng tìm nguồn trái cây theo mùa', mo_ta: 'Bản nháp.' }] });
    }
    if (m === 'frappe.client.get_list' || m === 'vagabond.khung.ds.danh_ba') return Promise.resolve([]);
    return Promise.resolve({});
  };
  function moApp0(name, chu) {
    const lan = g.__lan === 'Chưa' ? null : { name: 'LAN-1', trang_thai: g.__lan, theo_lich: false, bat_dau: '2026-12-19 09:30:00', tien: 3420, loi: g.__lan === 'Lỗi' ? 'Hết trần tiền AI của app.' : '',
      ket_qua: g.__lan === 'Xong' ? KQ_XONG : null };
    return Object.assign(goiCh(chMoi()), { name, ten: 'Nguồn trái cây giả', loai: 'app_ai', loi: [], cua_toi: chu, chia_se: !chu, chu_ten: chu ? '' : 'Người giả B',
      bo_phan: 'Thu mua', chay_tiep: '', lan: lan ? [lan, Object.assign({}, lan, { name: 'LAN-0', trang_thai: 'Xong', bat_dau: '2026-12-18 07:00:00', theo_lich: true })] : [],
      moi: lan, da_dung_thang: 6840, luot_con: 9 });
  }
  vm.createContext(g);
  KICH.runInContext(g);
  const chay = c => g.__k.chay(c);
  chay([
    'window.VE = [];',
    'frame = (function (f) { return function (t, html, opt) { window.VE.push(String(t) + "|" + String(html || "")); return f(t, html, opt); }; })(frame);',
    'toast = function () {}; busy = function () {}; baoTin = function (m) { window.BAO = m; };',
    'rawCall = function (m, a) { return window.__api(m, a); };',
    'confirmSheet = function () { return Promise.resolve(true); };',
    'S.user = "tm@vagabond.invalid"; S.roles = ["Purchase User"]; VGB_ATL_TAO = true;'
  ].join('\n'));
  return { g, goi, chay, hen };
}
function cuoi(a) { const ve = a.chay('window.VE'); return ve[ve.length - 1] || ''; }
function bam(a, chon) { return a.chay('(function () { var b = document.getElementById("vgbBody"); var el = b.querySelector(' + JSON.stringify(chon) + '); if (!el) return "khong-thay"; return b.onclick({ target: el }); })()'); }
function goiTen(a, m) { return a.goi.filter(x => x.m === m); }
const NO_NEN = [];
process.on('unhandledRejection', function (e) { NO_NEN.push(String(e && e.message)); });

(async function () {
  const kq = {};
  /* 1. Màn Tạo app: gõ câu tự do, máy chủ báo là việc App AI. Màn chuyển sang App AI (thay màn, không chồng), không hỏi mặt hàng. */
  const a = appMoi();
  a.chay('vgbGo("ATTAO")'); await nghi();
  const sau0 = a.chay('S.stack.length');
  a.chay('document.getElementById("atlCau").value = "Tìm nguồn trái cây theo mùa"');
  bam(a, '#atlXem'); await nghi(); await nghi(); await nghi();
  const v1 = cuoi(a);
  kq.chuyen = { man: a.chay('S.stack[S.stack.length - 1] === scrAtlAiTao'), thay: a.chay('S.stack.length') === sau0,
    cau: (goiTen(a, 'atelier_ai.xem_truoc')[0] || { a: {} }).a.cau, mat_hang: v1.indexOf('Chọn mặt hàng') >= 0,
    chip: (v1.match(/data-aicc=/g) || []).length, khoa: (v1.match(/aic[^"]* khoa"/g) || []).length, lich: (v1.match(/data-ailich=/g) || []).length,
    tien: v1.indexOf('khoảng 3.500 đ') >= 0 && v1.indexOf('50.000 đ') >= 0 && v1.indexOf('300.000 đ') >= 0 };
  /* 2. Bấm chip bị khoá: không gọi máy chủ. Bấm Nhà cung cấp: bỏ chọn, chữ đang gõ giữ nguyên. Bấm lịch tháng. */
  const n0 = goiTen(a, 'atelier_ai.xem_truoc').length;
  bam(a, '[data-aicc="bao_gia"]'); await nghi();
  kq.khoa_khong_goi = goiTen(a, 'atelier_ai.xem_truoc').length === n0;
  a.chay('document.getElementById("aiTen").value = "Tên tôi gõ"; document.getElementById("aiDan").value = "Lời dặn tôi gõ"');
  bam(a, '[data-aicc="ncc"]'); await nghi(); await nghi();
  const c1 = JSON.parse(goiTen(a, 'atelier_ai.xem_truoc').slice(-1)[0].a.cau_hinh);
  kq.bo_ncc = { cc: c1.cong_cu, ten: c1.ten, dan: c1.loi_dan, o: a.chay('document.getElementById("aiDan").value') };
  bam(a, '[data-ailich="thang"]'); await nghi(); await nghi();
  kq.lich = JSON.parse(goiTen(a, 'atelier_ai.xem_truoc').slice(-1)[0].a.cau_hinh).lich;
  kq.lich_on = cuoi(a).indexOf('class="aic on" data-ailich="thang"') >= 0;
  /* 2b. Bấm lịch khi mạng chậm, gõ thêm vào lời dặn trong lúc chờ: trả lời về không xoá chữ vừa gõ (Codex #881). */
  a.g.__treoXem = true;
  bam(a, '[data-ailich="sang"]'); await nghi();
  a.chay('document.getElementById("aiDan").value = "Lời dặn gõ thêm lúc chờ"');
  a.g.__treoXem = false; a.g.__thaXem(); await nghi(); await nghi();
  kq.go_cho = { dan: a.chay('document.getElementById("aiDan").value'), ten: a.chay('document.getElementById("aiTen").value'),
    lich: cuoi(a).indexOf('class="aic on" data-ailich="sang"') >= 0 };
  bam(a, '[data-ailich="thang"]'); await nghi(); await nghi();
  /* 3. Lưu và chạy thử: bấm hai lần chỉ một lần lưu, rồi chạy, mở màn app thấy AI đang làm, nút Chạy ngay khoá. */
  bam(a, '#aiLuuChay'); bam(a, '#aiLuuChay'); await nghi(); await nghi(); await nghi(); await nghi();
  const v3 = cuoi(a);
  kq.luu = { luu: goiTen(a, 'atelier_ai.luu').length, chay: goiTen(a, 'atelier_ai.chay').map(x => x.a.name), mo: goiTen(a, 'atelier.mo').length,
    dang: v3.indexOf('AI đang làm...') >= 0, khoa: /id="aiChay" disabled/.test(v3), hen: a.hen.filter(x => x.ms === 4000).length };
  /* 4. Hỏi lại: lần chạy xong thì mở lại app, thấy kết quả nháp, link nguồn, việc đề xuất, chữ lạ đã thoát. */
  a.g.__lan = 'Xong';
  const henNay = a.hen.filter(x => x.ms === 4000).slice(-1)[0];
  await henNay.f(); await nghi(); await nghi(); await nghi();
  const v4 = cuoi(a);
  kq.xong = { hoi: goiTen(a, 'atelier_ai.lan_chay').map(x => x.a.name), mo: goiTen(a, 'atelier.mo').length, nhap: v4.indexOf('Đây là bản nháp') >= 0,
    muc: v4.indexOf('Đang vào mùa') >= 0 && v4.indexOf('Dâu tây giả') >= 0, nguon: v4.indexOf('Nguồn: vi.example.org') >= 0, viec: v4.indexOf('1. Xin báo giá dâu tây') >= 0,
    thoat: v4.indexOf('<script>x') < 0, tien: v4.indexOf('6.840 đ / 50.000 đ') >= 0, cac_lan: v4.indexOf('Các lần chạy của bạn') >= 0 && v4.indexOf('(theo lịch)') >= 0,
    sua: v4.indexOf('id="aiSua"') >= 0, tat: v4.indexOf('id="aiTat"') >= 0, chay: /id="aiChay">Chạy ngay/.test(v4) };
  /* 5. Rời màn khi đang hỏi lại: bộ hẹn chạy sau không gọi máy chủ, không vẽ. */
  const b = appMoi({ lan: 'Đang chạy' });
  b.chay('vgbGo("AT:ATL-AI1")'); await nghi(); await nghi();
  const h5 = b.hen.filter(x => x.ms === 4000).slice(-1)[0];
  b.chay('vgbGo("ATAPP")'); await nghi(); await nghi();
  const ve5 = b.chay('window.VE.length');
  await h5.f(); await nghi(); await nghi();
  kq.roi = { hoi: goiTen(b, 'atelier_ai.lan_chay').length, ve: b.chay('window.VE.length') === ve5 };
  /* 6. Ô App: dòng App AI có chip Có kết quả mới, dòng phụ App AI + lịch, biểu tượng thay ảnh món. Gợi ý App AI mở thẳng màn App AI. */
  const v6 = b.chay('document.getElementById("atlAppDs").innerHTML');
  kq.o_app = { chip: v6.indexOf('Có kết quả mới') >= 0, phu: v6.indexOf('App AI, mỗi sáng') >= 0 };
  bam(b, '[data-atlnguon="goi_y"]');
  bam(b, '[data-atlgoiy]'); await nghi(); await nghi();
  kq.goi_y = { man: b.chay('S.stack[S.stack.length - 1] === scrAtlAiTao'), ai: goiTen(b, 'atelier_ai.xem_truoc').length, cu: goiTen(b, 'atelier.xem_truoc').length };
  /* 7. App người khác chia sẻ: chạy được, không Sửa, không Tắt, có dòng App của ... chia sẻ. Lần chạy lỗi hiện câu lỗi. */
  const c = appMoi({ lan: 'Lỗi' });
  c.chay('vgbGo("AT:ATL-AI7")'); await nghi(); await nghi();
  const v7 = cuoi(c);
  kq.chung = { sua: v7.indexOf('id="aiSua"') >= 0, tat: v7.indexOf('id="aiTat"') >= 0, chay: v7.indexOf('id="aiChay"') >= 0,
    chu: v7.indexOf('App của Người giả B chia sẻ') >= 0, loi: v7.indexOf('Hết trần tiền AI của app.') >= 0, tien: v7.indexOf('/ 50.000 đ') >= 0 };
  /* 8. Lưu xong trả lời muộn sau khi đã rời màn: không kéo người dùng về màn app. */
  const d = appMoi({ treo_luu: true });
  d.chay('atlAiMoi("Tìm nguồn giả")'); await nghi(); await nghi();
  bam(d, '#aiLuu'); await nghi();
  d.chay('vgbGo("ATAPP")'); await nghi(); await nghi();
  d.g.__thaLuu(); await nghi(); await nghi(); await nghi();
  kq.tre = { man: d.chay('S.stack[S.stack.length - 1] === scrAtelierApps'), mo: goiTen(d, 'atelier.mo').length };
  kq.no_nen = NO_NEN;
  console.log(JSON.stringify(kq));
})().catch(function (e) { console.log(JSON.stringify({ loi: String(e && e.stack || e) })); });
