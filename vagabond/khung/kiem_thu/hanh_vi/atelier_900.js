/* v900 Vagabond Atelier: trợ lý ở mọi màn mở màn tạo app bằng câu nói, ô App trên trang chủ (Của tôi,
 * Của bộ phận, Gợi ý), chủ app bấm Chia sẻ, người cùng bộ phận chỉ xem và ghim.
 * Nạp NGUYÊN app_bep.js như trang /bep, máy chủ giả trả lời theo tên hàm. Dữ liệu giả.
 *
 *   node atelier_900.js                         in JSON kết quả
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

function ngayLui(n) { const d = new Date(); d.setDate(d.getDate() - n); return d.getFullYear() + '-' + String(d.getMonth() + 1).padStart(2, '0') + '-' + String(d.getDate()).padStart(2, '0'); }
function khoMoi() { const m = {}; return { getItem: k => (k in m ? m[k] : null), setItem: (k, v) => { m[k] = String(v); }, removeItem: k => { delete m[k]; }, key: i => Object.keys(m)[i] || null, get length() { return Object.keys(m).length; } }; }

function appMoi(tuy) {
  tuy = tuy || {};
  const quyen = require('./du_lieu_o_1113.cjs').tinh(['Purchase User'], {cham_cong: {}, atelier_tao: !!tuy.tao});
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
    if (m === 'vagabond.ghim.lay') return Promise.resolve({ ghim: [], toi_da: 5, atelier: {}, atelier_tao: !!tuy.tao });
    if (m === 'vagabond.ghim.luu') return Promise.resolve({ ghim: JSON.parse(a.ghim), toi_da: 5 });
    if (m === 'vagabond.atelier.hieu_cau') {
      const c = String(a.cau || '');
      if (tuy.treo) return new Promise(function (ok) { g.__thaHC = function () { ok({ tao_app: true, chua_co: false, duoc: true, cau: c, ly_do: '' }); }; });
      const tao = /so giá|theo dõi giá/i.test(c) && !/\?$/.test(c), chua = /mỗi sáng/i.test(c);
      return Promise.resolve({ tao_app: tao, chua_co: chua, duoc: tuy.duoc !== false, cau: tao ? c.replace(/^Tạo app\s+/i, '') : c,
        ly_do: chua ? 'Hiện Vagabond Atelier làm được hai loại app: so giá nhà cung cấp và theo dõi giá.' : (tao && tuy.duoc === false ? 'Cần quyền Thu mua.' : '') });
    }
    if (m === 'vagabond.tro_ly.hoi') return Promise.resolve({ tra_loi: 'Trả lời sổ tay giả', nhat_ky: 'NK-1', nguon: [] });
    if (m === 'vagabond.atelier.xem_truoc') return Promise.resolve({ cau_hinh: CH, hoi_lai: [], lua_chon: [], thay_doi: [], mo_ta: [['Tên app', CH.ten]], ket_qua: KQ, luot_con: 98 });
    if (m === 'vagabond.atelier.ds_app') {
      if (g.__dsLoi) return Promise.reject(new Error('Mất mạng giả'));
      return Promise.resolve({ tat: false, duoc_tao: true, bo_phan: tuy.bo_phan === undefined ? 'Thu mua' : tuy.bo_phan,
        cua_toi: [{ name: 'ATL-00001', ten: 'So giá Bơ giả', loai: 'so_gia', anh: '/f/bo.jpg', chia_se: true, canh_bao_chu: '', cua_toi: true, chu_ten: '', ngay: ngayLui(2) },
          { name: 'ATL-00002', ten: 'Theo dõi giá Kem giả', loai: 'theo_doi_gia', anh: '', chia_se: false, canh_bao_chu: 'Giá giảm 6% so với mốc', cua_toi: true, chu_ten: '', ngay: ngayLui(120) }],
        bo_phan_ds: tuy.khong_chung ? [] : [{ name: 'ATL-00007', ten: 'So giá Bột giả', loai: 'so_gia', anh: '', chia_se: true, canh_bao_chu: '', cua_toi: false, chu_ten: 'Người giả B', ngay: ngayLui(tuy.chung_cu ? 60 : 1) }],
        goi_y: [{ phan_he: 'thu_mua', loai: 'so_gia', ten: 'So giá bơ lạt', cau: 'So giá bơ lạt giữa các nhà cung cấp cho 48 kg', mo_ta: 'Bên nào rẻ nhất.' },
          { phan_he: 'thu_mua', loai: 'theo_doi_gia', ten: 'Theo dõi giá whipping cream', cau: 'Theo dõi giá whipping cream, báo tôi khi giá tăng hơn 5%', mo_ta: 'Vượt ngưỡng thì báo.' }] });
    }
    if (m === 'vagabond.atelier.mo') {
      const chu = a.name !== 'ATL-00007';
      return Promise.resolve({ name: a.name, ten: 'App ' + a.name, loai: 'so_gia', canh_bao_chu: '', cau_hinh: CH, mo_ta: [['Tên app', 'App ' + a.name]], ket_qua: KQ,
        nguon: null, cua_toi: chu, chia_se: chu ? !!g.__chia : true, chu_ten: chu ? '' : 'Người giả B', bo_phan: 'Thu mua' });
    }
    if (m === 'vagabond.atelier.chia_se') { g.__chia = String(a.bat) === '1'; return Promise.resolve({ name: a.name, chia_se: g.__chia, bo_phan: 'Thu mua' }); }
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
  g.__quyen = {user: 'tm@vagabond.invalid', ma: quyen.ma, danh_muc: {}};
  chay('tcNhanQuyen(window.__quyen,S.user);');
  return { g, goi, chay };
}
function cuoi(a) { const ve = a.chay('window.VE'); return ve[ve.length - 1] || ''; }
function bam(a, chon) { return a.chay('(function () { var b = document.getElementById("vgbBody"); var el = b.querySelector(' + JSON.stringify(chon) + '); if (!el) return "khong-thay"; return b.onclick({ target: el }); })()'); }
function goiTen(a, m) { return a.goi.filter(x => x.m === m); }

process.on('unhandledRejection', function (e) { NO_NEN.push(String(e && e.message)); });
const NO_NEN = [];
function goiTl(a, cau) {
  a.chay('document.getElementById("tlO").value = ' + JSON.stringify(cau));
  return a.chay('tlGui()');
}
function moApp(tuy, roles) {
  const a = appMoi(tuy);
  a.chay('S.roles = ' + JSON.stringify(roles || ['Purchase User']) + ';');
  return a;
}
(async function () {
  const kq = {};
  /* 1. Nhân viên (không phải quản lý) tạo được app: ghim.lay trả cờ, có khung trợ lý, ô App chèn dưới Việc cần làm. */
  const a = moApp({ tao: true });
  a.chay('document.body.insertAdjacentHTML ? 0 : 0; var w = document.createElement("div"); w.className = "gwrap"; ' +
    'var v = document.createElement("div"); v.setAttribute("data-nhom", "VCL"); v.className = "gt vcl"; w.appendChild(v); document.getElementById("vgb").appendChild(w);');
  a.chay('vgbNapGhim()'); await nghi(); await nghi();
  kq.co_tro_ly = { co: a.chay('VGB_ATL_TAO && !!document.getElementById("tlKhung")'), duoc: a.chay('tlDuocDung() ? 1 : 0'),
    o_app: a.chay('(function () { var w = document.querySelector(".gwrap"); var o = w.children; return [o[0].getAttribute("data-nhom"), o[1] && o[1].getAttribute("data-nhom")]; })()'),
    goi: a.chay('document.getElementById("tlGoi").innerHTML').indexOf('Tạo app mỗi thứ Hai viết 3 caption') >= 0 };
  const b = moApp({ tao: false });
  b.chay('vgbNapGhim()'); await nghi(); await nghi();
  kq.khong_tao = { co: b.chay('!!document.getElementById("tlKhung")'), html: b.chay('atlOAppHtml()') };
  /* 2. Câu xin tạo app: đóng khung, mở màn Tạo app, xem trước đúng câu (đã bỏ chữ Tạo app), không hỏi sổ tay. */
  a.chay('tlBat()');
  await goiTl(a, 'Tạo app so giá bơ giả cho 48 kg'); await nghi(); await nghi();
  kq.tao = { man: a.chay('S.stack[S.stack.length - 1] === scrAtelierTao'), cau: (goiTen(a, 'atelier.xem_truoc')[0] || { a: {} }).a.cau,
    hoi: goiTen(a, 'tro_ly.hoi').length, dong: a.chay('tlMo'), ban: cuoi(a).indexOf('Bản xem trước') >= 0, o: a.chay('document.getElementById("atlCau") ? document.getElementById("atlCau").value : null') };
  /* 3. Loại app chưa có: trả lời thật, có nút mở màn tạo app, không hỏi sổ tay. */
  a.chay('tlBat()');
  await goiTl(a, 'Mỗi sáng báo tôi hàng sắp hết'); await nghi(); await nghi();
  kq.chua_co = { chu: a.chay('document.getElementById("tlThan").textContent').indexOf('hai loại app') >= 0, nut: a.chay('!!document.querySelector(".tlTao")'),
    hoi: goiTen(a, 'tro_ly.hoi').length };
  /* 4. Nhân viên hỏi câu thường: không gọi sổ tay (chỉ quản lý), có câu chỉ cách tạo app. */
  await goiTl(a, 'Phiếu nhập kho ở đâu?'); await nghi(); await nghi();
  kq.nv_hoi = { hoi: goiTen(a, 'tro_ly.hoi').length, chu: a.chay('document.getElementById("tlThan").textContent').indexOf('chỉ mở cho quản lý') >= 0 };
  /* 5. Quản lý chưa tạo được app: không hỏi hieu_cau, đi thẳng sổ tay như cũ. Quản lý tạo được app: câu thường vẫn tới sổ tay. */
  const q = moApp({ tao: false }, ['Purchase Manager']);
  q.chay('tlGan(); tlBat()');
  await goiTl(q, 'Phiếu nhập kho ở đâu?'); await nghi(); await nghi();
  kq.ql = { hieu: goiTen(q, 'atelier.hieu_cau').length, hoi: goiTen(q, 'tro_ly.hoi').length };
  const q2 = moApp({ tao: true }, ['Purchase Manager']);
  q2.chay('vgbNapGhim()'); await nghi(); await nghi();
  q2.chay('tlBat()');
  await goiTl(q2, 'Phiếu nhập kho ở đâu?'); await nghi(); await nghi();
  kq.ql_tao = { hieu: goiTen(q2, 'atelier.hieu_cau').length, hoi: goiTen(q2, 'tro_ly.hoi').length };
  /* 6. Màn App: ba chip nguồn có đếm, chip trạng thái có đếm, chip trên từng dòng, ảnh món, lọc, tìm, gợi ý. */
  const c = moApp({ tao: true });
  c.chay('VGB_ATL_TAO = true; vgbGo("ATAPP")'); await nghi(); await nghi();
  const chipChu = () => c.chay('Array.prototype.map.call(document.getElementById("atlAppChip").querySelectorAll(".chip"), function (x) { return x.textContent.replace(/\\s+/g, " ").trim() + (x.className.indexOf(" on") >= 0 ? "*" : ""); })');
  const dsChu = () => c.chay('Array.prototype.map.call(document.getElementById("atlAppDs").querySelectorAll(".hub"), function (x) { return x.querySelector(".h1").textContent + "|" + x.querySelector(".atlchip").textContent; })');
  kq.man_app = { chip: chipChu(), ds: dsChu(), anh: c.chay('document.getElementById("atlAppDs").innerHTML').indexOf('/f/bo.jpg') >= 0,
    tim: c.chay('!!document.getElementById("atlAppTim")'), tao: c.chay('!!document.getElementById("atlAppTao")') };
  bam(c, '[data-atlngay="7"]');
  kq.ngay_7 = { chip: chipChu(), ds: dsChu() };
  bam(c, '[data-atltt="vuot"]');
  kq.ngay_rong = c.chay('document.getElementById("atlAppDs").textContent').indexOf('Không có app nào khớp bộ lọc đang chọn (sửa hay chia sẻ trong 7 ngày qua). Bấm chip Tất cả và Mọi ngày') >= 0;
  bam(c, '[data-atltt="tat"]');
  kq.ngay_rong2 = c.chay('document.getElementById("atlAppDs").textContent').indexOf('Không có app nào khớp bộ lọc') >= 0;
  bam(c, '[data-atlngay="0"]');
  bam(c, '[data-atltt="vuot"]');
  kq.loc_vuot = dsChu();
  bam(c, '[data-atlnguon="bo_phan"]');
  kq.bo_phan = { chip: chipChu(), ds: dsChu(), chu: c.chay('document.getElementById("atlAppDs").textContent').indexOf('Của Người giả B') >= 0 };
  bam(c, '[data-atlnguon="toi"]');
  c.chay('var o = document.getElementById("atlAppTim"); o.value = "kem"; o.oninput();');
  kq.tim_kem = dsChu();
  c.chay('var o = document.getElementById("atlAppTim"); o.value = "khong co"; o.oninput();');
  kq.tim_rong = c.chay('document.getElementById("atlAppDs").textContent').indexOf('Không có app nào khớp') >= 0;
  c.chay('var o = document.getElementById("atlAppTim"); o.value = ""; o.oninput();');
  bam(c, '[data-atlnguon="goi_y"]');
  kq.goi_y = { chip: chipChu(), ds: dsChu() };
  bam(c, '[data-atlgoiy]'); await nghi(); await nghi();
  kq.bam_goi_y = { man: c.chay('S.stack[S.stack.length - 1] === scrAtelierTao'), cau: (goiTen(c, 'atelier.xem_truoc')[0] || { a: {} }).a.cau };
  /* 7. Ba trạng thái phụ: chưa có bộ phận, chưa ai chia sẻ, lỗi tải có Thử lại. */
  const d = moApp({ tao: true, bo_phan: '', khong_chung: true });
  d.chay('vgbGo("ATAPP")'); await nghi(); await nghi();
  bam(d, '[data-atlnguon="bo_phan"]');
  kq.rong_bo_phan = d.chay('document.getElementById("atlAppDs").textContent').indexOf('chưa ghi bộ phận') >= 0;
  /* 7b. Bộ phận CÓ app chia sẻ nhưng ngoài khoảng ngày: nói bộ lọc loại hết, chỉ bấm Mọi ngày, không nói chưa ai chia sẻ. */
  const d2 = moApp({ tao: true, chung_cu: true });
  d2.chay('ATL_APP.ngay = 0; ATL_APP.tt = "tat"; vgbGo("ATAPP")'); await nghi(); await nghi();
  bam(d2, '[data-atlnguon="bo_phan"]');
  bam(d2, '[data-atlngay="30"]');
  const t2 = d2.chay('document.getElementById("atlAppDs").textContent');
  kq.bo_phan_loc = { loc: t2.indexOf('Bấm chip Mọi ngày để xem hết') >= 0, chua_ai: t2.indexOf('Chưa ai') >= 0 };
  bam(d2, '[data-atlngay="0"]');
  kq.bo_phan_loc.het_loc = d2.chay('document.getElementById("atlAppDs").querySelectorAll(".hub").length');
  const e = moApp({ tao: true });
  e.g.__dsLoi = true;
  e.chay('vgbGo("ATAPP")'); await nghi(); await nghi();
  kq.loi_tai = { chu: cuoi(e).indexOf('Chưa tải được app') >= 0, nut: cuoi(e).indexOf('atlAppLai') >= 0 };
  /* 8. Mở app người khác chia sẻ: không Sửa, không Tắt, không Chia sẻ, có dòng App của ... chia sẻ, vẫn ghim được. */
  const f = moApp({ tao: true });
  f.chay('vgbGo("AT:ATL-00007")'); await nghi(); await nghi();
  const vf = cuoi(f);
  kq.xem_chung = { sua: vf.indexOf('id="atlSuaNut"') >= 0, tat: vf.indexOf('id="atlTat"') >= 0, chia: vf.indexOf('id="atlChiaSe"') >= 0,
    chu: vf.indexOf('App của Người giả B chia sẻ cho bộ phận Thu mua') >= 0, ghim: vf.indexOf('id="atlGhimNut"') >= 0, hub: f.chay('VGB_ATL["AT:ATL-00007"].chung') };
  /* 9. Chủ app bấm Chia sẻ: gọi máy chủ bật, mở lại app thấy Đang chia sẻ và nút Thôi chia sẻ. */
  f.chay('vgbGo("AT:ATL-00001")'); await nghi(); await nghi();
  const truoc = cuoi(f);
  bam(f, '#atlChiaSe'); await nghi(); await nghi(); await nghi();
  const sau = cuoi(f);
  kq.chia_se = { truoc: truoc.indexOf('Chỉ mình tôi') >= 0 && truoc.indexOf('>Chia sẻ</button>') >= 0, goi: goiTen(f, 'atelier.chia_se').map(x => [x.a.name, x.a.bat]),
    sau: sau.indexOf('Đang chia sẻ') >= 0 && sau.indexOf('Thôi chia sẻ') >= 0, sua: sau.indexOf('id="atlSuaNut"') >= 0 };
  /* 10. Phép lọc thuần. */
  kq.loc = f.chay('(function () { var k = { cua_toi: [{ ten: "A", chia_se: true, canh_bao_chu: "" }, { ten: "Bơ", chia_se: false, canh_bao_chu: "x" }], bo_phan_ds: [{ ten: "C", chu_ten: "Lan" }], goi_y: [{ ten: "G", cau: "So giá bơ" }] };' +
    ' return [atlLocApp(k, "toi", "chia", "").length, atlLocApp(k, "toi", "vuot", "").length, atlLocApp(k, "toi", "tat", "bo").length, atlLocApp(k, "bo_phan", "tat", "lan").length, atlLocApp(k, "goi_y", "vuot", "bo").length]; })()');
  kq.loc_ngay = f.chay('(function () { var k = { cua_toi: [{ ten: "A", ngay: "2026-12-10" }, { ten: "B", ngay: "2026-11-01" }, { ten: "C", ngay: "" }], goi_y: [{ ten: "G" }] };' +
    ' return [atlLocApp(k, "toi", "tat", "", "2026-12-01").length, atlLocApp(k, "toi", "tat", "", "").length, atlLocApp(k, "goi_y", "tat", "", "2026-12-01").length, atlNgayLui(7, "2026-03-03")]; })()');
  /* 11. Gửi câu tạo app rồi đóng trợ lý, chuyển sang màn App trước khi máy trả lời: giữ nguyên màn người dùng chọn. */
  const h2 = moApp({ tao: true, treo: true });
  h2.chay('vgbNapGhim()'); await nghi(); await nghi();
  h2.chay('tlBat()');
  goiTl(h2, 'Tạo app so giá bơ giả cho 48 kg'); await nghi();
  h2.chay('tlDong()');
  h2.chay('vgbGo("ATAPP")'); await nghi(); await nghi();
  h2.g.__thaHC(); await nghi(); await nghi(); await nghi();
  kq.tra_muon = { man: h2.chay('S.stack[S.stack.length - 1] === scrAtelierApps'), xem: goiTen(h2, 'atelier.xem_truoc').length, ban: h2.chay('tlBan'),
    nut: h2.chay('document.getElementById("tlGui").disabled') };
  kq.no_nen = NO_NEN;
  console.log(JSON.stringify(kq));
})().catch(function (e) { console.log(JSON.stringify({ loi: String(e && e.stack || e) })); });
