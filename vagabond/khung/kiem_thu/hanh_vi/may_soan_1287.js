/* v1294: bản nháp mã trên dòng báo giá (soan_ma) và khối Mua lại, Chờ chụp tem trên màn Thiết bị. Dữ liệu giả.
 *   node may_soan_1287.js     in JSON; NGUON_APP=<app_bep.js khác> để thấy đỏ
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

function appMoi(tra) {
  const tl = dom.taiLieuGia();
  tl.addEventListener = () => {}; tl.readyState = 'loading';
  if (!tl.head) tl.head = tl.createElement('head');
  if (!tl.documentElement) tl.documentElement = tl.createElement('html');
  const vgb = tl.createElement('div'); vgb.id = 'vgb'; tl.body.appendChild(vgb);
  const goi = [];
  const g = {
    console: { log() {}, warn() {}, error() {}, info() {} }, document: tl, navigator: { userAgent: 'node', onLine: true },
    location: { href: 'https://app.x/bep', pathname: '/bep', hostname: 'app.x', search: '', hash: '', origin: 'https://app.x', replace() {}, reload() {} },
    history: { pushState() {}, replaceState() {}, back() {}, state: null },
    frappe: { session: { user: 'thu@vagabond.invalid' }, csrf_token: 'x' },
    localStorage: khoMoi(), sessionStorage: khoMoi(), fetch: () => new Promise(() => {}),
    setTimeout: () => 0, clearTimeout() {}, setInterval: () => 0, clearInterval() {},
    requestAnimationFrame: f => f(), matchMedia: () => ({ matches: false, addEventListener() {}, addListener() {} }),
    addEventListener() {}, removeEventListener() {}, getComputedStyle: () => ({}), URL, URLSearchParams, Blob, Intl, TextEncoder
  };
  g.window = g; g.self = g;
  g.__api = function (m, a) { goi.push({ m: m.replace('vagabond.', ''), a: a }); const r = tra[m.replace('vagabond.', '')]; return r instanceof Error ? Promise.reject(r) : Promise.resolve(typeof r === 'function' ? r(a) : r || {}); };
  vm.createContext(g);
  KICH.runInContext(g);
  const chay = c => g.__k.chay(c);
  chay([
    'window.VE = []; window.CHON = [];',
    'frame = (function (f) { return function (t, html, opt) { window.VE.push(String(html || "")); return f(t, html, opt); }; })(frame);',
    'toast = function (t) { window.TOAST = t; }; baoTin = function (t) { window.TIN = t; }; busy = function () {}; errMsg = function (e) { return e.message; };',
    'sheet = function (t, items, cur, onPick) { window.SH = { t: t, items: items, cur: cur, onPick: onPick }; };',
    'hoiChon = function (t, mo, ds) { window.CHON.push(ds); return Promise.resolve(window.TRA_LOI); };',
    'rawCall = function (m, a) { return window.__api(m, a); };',
    'S.user = "thu@vagabond.invalid"; S.wh = ["Kho"]; S.roles = ["Stock User"];'
  ].join('\n'));
  return { g, goi, chay };
}
const ve = a => a.chay('window.VE[window.VE.length - 1] || ""');
const co = (v, x) => v.indexOf(x) >= 0;
const lan = (a, m) => a.goi.filter(x => x.m === m);
process.on('unhandledRejection', function (e) { console.log(JSON.stringify({ loi: String(e && e.stack) })); process.exit(1); });

const NHAP = { ten: 'Cân đếm 30 kg', nhom: 'Công cụ Dụng cụ', loai: 'Thiết bị, máy móc', quy_cach: 'MG-30, vạch 1 g', thuong_hieu: 'Hãng Giả', dvt: 'Cái', loi: '', tai_san_tu: 30000000, can_ly_do: 0, ly_do_ds: [] };
const dong = (them, soan) => Object.assign({ viet: 'Cân giả MG-30', dvt_viet: 'cái', ma: '', ten: '', dvt: '', dvts: [], nhac: [], chon: [], sl: 1, gia: 2300000, thue: '', tb: 1, bh: 12, soan: soan === null ? null : Object.assign({}, NHAP, soan) }, them);
const may = them => Object.assign({ name: 'TB-00099', ten_may: 'Cân đếm 30 kg', loai: 'Cân điện tử', nhom: 'Dụng cụ làm bánh', diem: '', ten_diem: '', bo_phan_dung: '', cho_dat: '', chu_ky_ngay: 90, anh: '', anh_tem: '',
  hang: '', model: '', so_seri: '', cong_suat: '', bao_hanh_toi: '2027-12-31', gia_tri: 2300000, ngung: 0, ngung_theo: '', tt: 'Chờ chụp tem', mau: 'w', con_ngay: 90, han: '2027-03-31', moc: '2026-12-31', cau_han: 'mới về, chờ chụp tem',
  hong_luc: '', ghi: [], chi_phi_nam: 0, lan_sua_nam: 0, nam: 2026, sua: 1, tho: '', ten_tho: '', ma_hang: 'CC-GIA-1', don_mua: 'DMH-GIA-1',
  mua: { ma_hang: 'CC-GIA-1', ten_hang: 'Cân đếm 30 kg', don_mua: 'DMH-GIA-1', phieu_nhap: 'PNK-GIA-1', ngay: '2026-12-31', thue: '8%', ncc: 'N1', ten_ncc: 'Nhà cung cấp Giả', gan_nhat: 0 } }, them);

(async function () {
  const kq = {};
  let a = appMoi({ 'soan_ma.tao': { ma: 'CC-GIA-9', ten: 'Cân đếm 30 kg', dvt: 'Cái', dvts: ['Cái'], nhac_dvt: '', tb: 1, da_co: 0 } });
  const h = (d) => a.chay('bgmMonHtml')(d, 0);
  let v = h(dong());
  kq.nhap = [co(v, 'Mã mới soạn sẵn'), co(v, 'MG-30, vạch 1 g'), co(v, 'Hãng Giả'), co(v, 'data-bgmsoantao'), co(v, 'data-bgmbh="0"') && co(v, 'value="12"')];
  v = h(dong({ ma: 'X' }));
  kq.co_ma = [co(v, 'data-bgmsoantao'), co(v, 'data-bgmbh')];
  kq.moc_gia = [29999999, 30000000, null].map(g => co(h(dong({ gia: g })), 'Nhờ Kế toán mở mã')).concat(co(h(dong({ gia: 4e7 }, { tai_san_tu: 0 })), 'Nhờ Kế toán mở mã'));
  v = h(dong({ gia: 30000000 }));
  kq.tai_san = [co(v, 'nhờ Kế toán mở mã') || co(v, 'Nhờ Kế toán mở mã'), co(v, 'data-bgmsoantao'), co(v, 'data-bgmsoansua')];
  v = h(dong({}, { loi: 'Tên còn model.' }));
  kq.con_loi = [co(v, 'Tên còn model.'), co(v, 'data-bgmsoantao'), co(v, 'data-bgmsoansua')];
  kq.thoat = co(h(dong({}, { ten: '<img src=x>' })), '<img src=x>');
  v = h(dong({ tb: 0, bh: null }, null));
  kq.hang_thuong = [co(v, 'data-bgmbh'), co(v, 'Mã mới soạn sẵn')];

  /* Tạo mã: gắn vào dòng, bỏ bản nháp. */
  a.g.D = dong();
  kq.tao = [await a.chay('bgmSoanTao(window.D, window.D.soan)'), a.g.D.ma, a.g.D.soan, a.g.D.sl, a.g.D.gia, a.g.D.bh];
  kq.gui = [lan(a, 'soan_ma.tao').length, JSON.parse(lan(a, 'soan_ma.tao')[0].a.du_lieu).ten, lan(a, 'soan_ma.tao')[0].a.dvt_viet, lan(a, 'soan_ma.tao')[0].a.gia];
  /* Có mã gần giống: không chọn lý do thì không gọi máy chủ. */
  a.g.D = dong({}, { can_ly_do: 1, ly_do_ds: [['Loại hàng khác hẳn', 'giải thích']] });
  a.chay('window.TRA_LOI = null');
  kq.thoi = [await a.chay('bgmSoanTao(window.D, window.D.soan)'), a.g.D.ma, lan(a, 'soan_ma.tao').length, a.g.CHON[0].map(x => x.k)];
  a.chay('window.TRA_LOI = "Loại hàng khác hẳn"');
  await a.chay('bgmSoanTao(window.D, window.D.soan)');
  kq.ly_do = JSON.parse(lan(a, 'soan_ma.tao')[1].a.du_lieu).ly_do;
  /* Máy chủ từ chối: dòng giữ nguyên. */
  a = appMoi({ 'soan_ma.tao': new Error('Tên chưa đúng') });
  a.g.D = dong();
  kq.hong = [await a.chay('bgmSoanTao(window.D, window.D.soan)'), a.g.D.ma, !!a.g.D.soan];
  /* Bảo hành sửa tay đi theo bản gửi. */
  a.g.D = dong({ ma: 'X', bh: 24 });
  kq.gui_bh = a.chay('(function () { var cu = BGM; BGM = { d: { mon: [window.D] }, tep: [] }; var r = bgmGui(); BGM = cu; return r.mon[0].bh; })()');

  /* Gõ lại đơn giá trên màn: khung đổi ngay theo giá mới, cả hai chiều. */
  a = appMoi({ 'bao_gia_mua.xem_thu': { loi: 'x' } });
  a.g.D = dong();
  a.chay('BGM = { ma: "m", tep: [], tt: "xong", loi: "", d: { ncc: "", ncc_chon: [], ngay_can: "", thue: "8%", khac: [], mon: [window.D] } }; S.stack.push(scrDonBaoGia); scrDonBaoGia()');
  const go = g => { const o = a.g.document.createElement('input'); o.setAttribute('data-bgmgia', '0'); o.value = String(g); a.chay('(function (o) { var n = null, l = [document.body]; while (l.length) { var x = l.pop(); if (x.oninput && x.querySelector && x.querySelector("[data-bgmsoan]")) n = x; l = l.concat(x.children || []); } n.oninput({ target: o }); window.K = n.querySelector("[data-bgmsoan]").innerHTML; })')(o); return co(a.g.K, 'Nhờ Kế toán mở mã'); };
  kq.go_gia = [go(46000000), go(29000000)];

  /* Chi tiết máy. */
  const mo = async (d, tra) => { const b = appMoi(Object.assign({ 'bao_tri.cai_dat': { diem: [], nhom: [], loai: [], buoc: {}, buoc_nhom: {}, loi_hong: [], con_hang: [], bo_phan: [], chu_ky: {}, sua: 1, hom_nay: '2026-12-31' } }, tra));
    b.g.__d = d; await b.chay('tbiCai()'); b.chay('TBI.d = window.__d; scrTbiCt()'); await nghi(); return b; };
  a = await mo(may()); v = ve(a);
  kq.cho_tem = [co(v, 'id="tbiHoSo"'), co(v, 'id="tbiVs"'), co(v, 'Nhà cung cấp Giả'), co(v, 'DMH-GIA-1'), co(v, 'PNK-GIA-1'), co(v, 'chưa gồm VAT 8%'), co(v, 'id="tbiMoDon"'), co(v, 'id="tbiNoiMa"'), /undefined|null/.test(v)];
  a.chay('S.roles = ["Stock User", "Purchase User"]; scrTbiCt()');
  kq.thu_mua_mo_don = co(ve(a), 'id="tbiMoDon"');
  v = ve(await mo(may({ sua: 0 })));
  kq.khong_quyen = [co(v, 'id="tbiHoSo"'), co(v, 'id="tbiHong"')];
  v = ve(await mo(may({ tt: 'Ngưng dùng', ngung: 1, mau: 'n', ngung_theo: 'PNK-TRA-1' })));
  kq.ngung = [co(v, 'Hệ thống tự ngưng vì phiếu PNK-TRA-1'), co(v, 'id="tbiHoSo"')];
  v = ve(await mo(may({ mua: Object.assign({}, may().mua, { phieu_nhap: '', gan_nhat: 1, thue: '' }) })));
  kq.gan_nhat = [co(v, 'Mua gần nhất'), co(v, '>Đơn mua</div>'), co(v, 'chưa gồm VAT'), co(v, 'Đổi mã hàng')];
  /* Máy cũ chưa nối: chọn mã rồi màn vẽ lại. */
  a = await mo(may({ tt: 'Đúng hạn', ma_hang: '', mua: { ma_hang: '' } }), { 'thiet_bi_mua.ds_ma_hang': [{ ma: 'CC-GIA-1', ten: 'Cân đếm 30 kg', phu: 'CC-GIA-1 · Hãng Giả' }], 'thiet_bi_mua.noi_ma': may() });
  kq.chua_noi = co(ve(a), 'Chọn mã hàng');
  a.chay('document.getElementById("tbiNoiMa").onclick()'); await nghi();
  a.g.SH.onPick(a.g.SH.items[0]); await nghi();
  kq.noi = [lan(a, 'thiet_bi_mua.noi_ma')[0].a, co(ve(a), 'Nhà cung cấp Giả')].map(x => x && x.name ? [x.name, x.ma_hang] : x);
  /* Sắp xếp, lọc. */
  kq.xep = a.chay('[["Quá hạn"],["Chờ chụp tem"],["Đang hỏng"]].map(function (x) { return { tt: x[0], con_ngay: 1, ten_may: "A" }; }).sort(tbiXep).map(function (x) { return x.tt; })');
  kq.can_lam = a.chay('TBI_CAN.indexOf("Chờ chụp tem") >= 0');
  console.log(JSON.stringify(kq));
})();
