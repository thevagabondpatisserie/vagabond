/* v889: màn Thiết bị và bảo trì bản ảnh tem, nhóm máy, bộ phận Nhân sự, Báo máy hỏng trong Kiểm kê.
 * Khung nạp app chép từ bao_tri_838.js; cài đặt giả theo dạng mới của bao_tri.cai_dat.
 * (gốc) v838: màn Thiết bị và bảo trì. Nạp NGUYÊN app_bep.js như trang /bep (cách de_xuat_mon_ban_nhap_732.js),
 * máy chủ giả trả lời theo tên hàm. Dữ liệu giả.
 *
 *   node bao_tri_838.js                         in JSON kết quả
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
(async function () {
  const kq = {};
  const a = appMoi(khoMoi(), true);
  /* Ô Báo máy hỏng nằm trong mục Kiểm kê. */
  kq.kiem_ke = a.chay("VGB_NHOM.filter(function (n) { return n.k === 'KK'; }).map(function (n) { return n.keys.indexOf('BMH') >= 0 && n.keys.indexOf('TBI') >= 0; })[0] || false");
  /* Bấm ô Báo máy hỏng: mở danh sách máy để báo (vgbGo), không qua màn sổ thiết bị. */
  a.chay("window.__bmh = 0; var __goc = tbiBaoHongNhanh; tbiBaoHongNhanh = function () { window.__bmh++; }; try { vgbGo('BMH'); } finally { tbiBaoHongNhanh = __goc; }");
  kq.o_bmh = a.chay('window.__bmh');
  /* Điền từ tem: chỉ ô trống, ô người đã gõ giữ nguyên. */
  const f = { ten_may: '', hang: 'Gõ tay', model: '', cong_suat: '', so_seri: '', bao_hanh_toi: '' };
  const n = a.chay('tbiDienTem')(f, { ten_may: 'Tủ X', hang: 'Hãng tem', model: 'M1', so_seri: '  ', bao_hanh_toi: '2027-01-01' });
  kq.dien_tem = { n: n, hang: f.hang, model: f.model, ai: Object.keys(f.ai).sort() };
  /* Luồng form: chụp tem, app đọc tem, ô điền sẵn có viền xanh "từ tem". */
  await a.chay('tbiCai()');
  a.chay('tbiMoForm(null)'); await nghi();
  a.chay('document.getElementById("tbiAnhTem").onclick()'); await nghi(); await nghi(); await nghi();
  const v1 = cuoi(a);
  kq.doc_tem = { goi: (a.g.__tem || {}).anh || '', hang: a.chay('TBI.f.hang'), model: a.chay('TBI.f.model'), bh: a.chay('TBI.f.bao_hanh_toi'),
    tu_tem: (v1.match(/từ tem/g) || []).length >= 3, anh_tem: a.chay('TBI.f.anh_tem') };
  /* Chọn loại: theo nhóm; cuối danh sách có Loại khác, gõ tên. */
  a.chay('document.getElementById("tbiLoai").onclick()');
  let s = sh(a);
  kq.sheet_loai = { t: s.t, dau: s.items[0].label + '|' + s.items[0].phu, cuoi: s.items[s.items.length - 1].value };
  s.onPick({ value: '|' }); await nghi();
  s = sh(a);
  kq.sheet_nhom = { t: s.t, so: s.items.length };
  s.onPick({ value: 'Máy bếp' }); await nghi();
  kq.loai_moi_o = cuoi(a).indexOf('id="tbiLoaiMoi"') >= 0;
  a.chay('document.getElementById("tbiLoaiMoi").value = "Máy đánh trứng giả"');
  /* Bộ phận: đúng danh sách Nhân sự, kèm nhóm Zalo nhận tin. */
  a.chay('document.getElementById("tbiBp").onclick()'); await nghi();
  s = sh(a);
  kq.sheet_bp = s.items.map(x => x.value + '|' + x.label + '|' + x.phu);
  s.onPick(s.items[1]); await nghi();
  a.chay('document.getElementById("tbiDiem").onclick()'); sh(a).onPick({ value: 'Q1' }); await nghi();
  a.chay('document.getElementById("tbiAnhMay").onclick()'); await nghi(); await nghi();
  a.chay('document.getElementById("tbiLuu").onclick()'); await nghi(); await nghi();
  const L = a.g.__luu || {};
  kq.luu = { loai: L.loai, nhom: L.nhom, bp: L.bo_phan_dung, hang: L.hang, anh_tem: L.anh_tem, bh: L.bao_hanh_toi };
  /* Codex #846: lưu loại máy mới thì bỏ cài đặt giữ trong ngày, lần sau đọc lại có loại mới. */
  kq.cai_bo_sau_loai_moi = a.chay('TBI.caiNgay') === '';
  /* Máy khai trước bản này: bộ phận cũ hiện để Kho chọn lại. */
  a.chay('tbiMoForm')(Object.assign({}, SO[0], { bo_phan_dung: '', ten_bo_phan: '', bo_phan_cu: 'Cửa hàng' })); await nghi();
  kq.bp_cu = cuoi(a).indexOf('Khai trước đây: Cửa hàng') >= 0;
  /* Không có bộ phận nào: báo khai ở Cài đặt chấm công, không mở hộp rỗng. */
  const so_sh = a.chay('window.SH.length');
  a.g.__bp = [];
  a.chay('document.getElementById("tbiBp").onclick()'); await nghi();
  kq.bp_rong = { mo: a.chay('window.SH.length') - so_sh, toast: /Cài đặt chấm công/.test(a.chay('window.TOAST') || '') };
  /* Codex #846: khai bộ phận ở Nhân sự rồi quay lại: bấm ô Bộ phận là thấy ngay, không tải lại app. */
  a.g.__bp = [{ ma: 'Kho - GIẢ', ten: 'Kho mới khai', nhom_tin: 'Kho', mo_ta: 'Nhóm Zalo nhận tin: Kho' }];
  a.chay('document.getElementById("tbiBp").onclick()'); await nghi();
  kq.bp_moi_khai = (sh(a) && sh(a).t === 'Bộ phận dùng máy') ? sh(a).items.map(x => x.label) : [];
  a.g.__bp = null;
  /* Lọc theo nhóm máy. */
  const loc = { tt: '', diem: '', loai: '', nhom: 'Lò nướng', han: '', tim: '' };
  kq.loc_nhom = [a.chay('tbiKhop')({ nhom: 'Lò nướng', tt: 'Đúng hạn' }, loc, '2026-12-16'), a.chay('tbiKhop')({ nhom: 'Tủ lạnh, tủ đông', tt: 'Đúng hạn' }, loc, '2026-12-16'),
    a.chay('tbiKhop')({ nhom: 'Lò nướng', tt: 'Đúng hạn', hang: 'Hãng Rieng' }, Object.assign({}, loc, { tim: 'rieng' }), '2026-12-16')];
  /* Các bước vệ sinh: máy chủ gửi kèm, rồi theo loại, rồi theo nhóm. */
  kq.buoc = [a.chay('tbiBuoc')({ buoc: ['Từ máy chủ'], loai: 'Tủ đông' })[0], a.chay('tbiBuoc')({ loai: 'Tủ đông' })[0],
    a.chay('tbiBuoc')({ loai: 'Lò đối lưu', nhom: 'Lò nướng' })[0], a.chay('tbiBuoc')({ loai: 'Máy bịa giả', nhom: 'Máy bếp' })[0]];
  /* Bảo hành: hết ngày cuối vẫn còn. */
  kq.bh = [a.chay('tbiBaoHanh')({ bao_hanh_toi: '2026-12-16' }, '2026-12-16').con, a.chay('tbiBaoHanh')({ bao_hanh_toi: '2026-12-15' }, '2026-12-16').con,
    a.chay('tbiBaoHanh')({ bao_hanh_toi: '' }, '2026-12-16')];
  /* Báo máy hỏng từ Kiểm kê: danh sách theo điểm rồi tên, chọn máy thì mở Báo hỏng; tủ có câu hỏi còn hàng, máy còn bảo hành có thẻ đỏ. */
  const b = appMoi(khoMoi(), false);
  b.g.__them = { bao_hanh_toi: '2099-01-01', hang: 'Hãng giả', model: 'MG-2', so_seri: 'SR-GIA-1' };
  await b.chay('tbiBaoHongNhanh()'); await nghi();
  s = sh(b);
  kq.bmh_ds = { t: s.t, thu_tu: s.items.map(x => x.value) };
  s.onPick({ value: 'TB-00004' }); await nghi(); await nghi(); await nghi();
  const vb = cuoi(b);
  kq.bmh_mo = { loai: (b.chay('TBI.g') || {}).loai, may: (b.chay('TBI.g') || {}).may, con_hang: vb.indexOf('Trong tủ còn hàng không?') >= 0,
    bao_hanh: vb.indexOf('Còn bảo hành tới') >= 0 && vb.indexOf('SR-GIA-1') >= 0 };
  b.chay('TBI.g.con_hang = "Còn hàng, cần chuyển"; scrTbiGhi(TBI.g.may, TBI.g.loai)'); await nghi();
  kq.bmh_zalo = /nhận tin Zalo/.test(cuoi(b)) && !/Việc cần làm/.test(cuoi(b));
  /* Codex #846: loại tủ mới thêm sau lần tải cài đặt: nhóm máy chủ lưu trên máy là nguồn, vẫn hỏi còn hàng. */
  const c = appMoi(khoMoi(), false);
  c.g.__them = { loai: 'Tủ kem mới giả', nhom: 'Tủ lạnh, tủ đông' };
  await c.chay('tbiBaoHongNhanh()'); await nghi();
  sh(c).onPick({ value: 'TB-00004' }); await nghi(); await nghi(); await nghi();
  kq.tu_moi_hoi_hang = cuoi(c).indexOf('Trong tủ còn hàng không?') >= 0;
  kq.no_nen = NO_NEN;
  process.stdout.write(JSON.stringify(kq));
})().catch(function (e) { process.stdout.write(JSON.stringify({ loi: String(e && e.stack || e) })); process.exit(1); });
