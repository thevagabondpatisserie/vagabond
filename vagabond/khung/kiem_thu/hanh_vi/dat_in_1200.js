/* v1200: khối Đặt in trên màn Brief chạy THẬT trên nguyên app_bep.js, máy chủ giả ghi lại lời gọi.
 * Dữ liệu giả. In JSON; ca Python thu_dat_in_1200.py chốt.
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
async function nghi() { for (let i = 0; i < 80; i++) await Promise.resolve(); await new Promise(r => setImmediate(r)); }

let src = fs.readFileSync(APP, 'utf8');
const k = src.lastIndexOf('\n})();');
src = src.slice(0, k) + '\nwindow.__k = { chay: function (c) { return eval(c); } };' + src.slice(k);
const KICH = new vm.Script(src, { filename: 'app_bep.js' });

function appMoi(may, user) {
  const tl = dom.taiLieuGia();
  tl.addEventListener = () => {}; tl.readyState = 'loading';
  if (!tl.head) tl.head = tl.createElement('head');
  if (!tl.documentElement) tl.documentElement = tl.createElement('html');
  const vgb = tl.createElement('div'); vgb.id = 'vgb'; tl.body.appendChild(vgb);
  const kho = () => { const x = {}; return { getItem: k => (k in x ? x[k] : null), setItem: (k, v) => { x[k] = String(v); }, removeItem: k => { delete x[k]; }, key: i => Object.keys(x)[i] || null, get length() { return Object.keys(x).length; } }; };
  const g = {
    console: { log() {}, warn() {}, error() {}, info() {} }, document: tl,
    navigator: { userAgent: 'node', onLine: true },
    location: { href: 'https://app.x/bep', pathname: '/bep', hostname: 'app.x', search: '', hash: '', origin: 'https://app.x', replace() {}, reload() {} },
    history: { pushState() {}, replaceState() {}, back() {}, state: null },
    frappe: { session: { user: user || 'mkt@vagabond.invalid' }, csrf_token: 'x' },
    localStorage: kho(), sessionStorage: kho(), fetch: () => new Promise(() => {}),
    setTimeout: () => 0, clearTimeout() {}, setInterval: () => 0, clearInterval() {},
    requestAnimationFrame: f => f(), matchMedia: () => ({ matches: false, addEventListener() {}, addListener() {} }),
    addEventListener() {}, removeEventListener() {}, getComputedStyle: () => ({}),
    URL, URLSearchParams, Blob, Intl, TextEncoder, TextDecoder, atob: x => Buffer.from(String(x), 'base64').toString('binary')
  };
  g.window = g; g.self = g;
  g.__bao = []; g.__dapChon = []; g.__dapChu = []; g.__dapCo = []; g.__hoi = [];
  g.__api = (fn, a) => may.goiHam(fn, a);
  vm.createContext(g);
  KICH.runInContext(g);
  const chay = c => g.__k.chay(c);
  chay('rawCall = function (m, a) { return window.__api(m, a); }; S.user = "' + (user || 'mkt@vagabond.invalid') + '"; S.roles = ["Employee"];' +
    'toast = function (c) { window.__bao.push(String(c)); }; baoTin = function (c) { window.__bao.push(String(c)); };' +
    'hoiChon = function (t, m, ds) { window.__hoi.push({ t: t, ds: (ds || []).map(function (x) { return x.k; }) }); return Promise.resolve(window.__dapChon.shift() || null); };' +
    'xacNhan = function (t) { window.__hoi.push({ t: t }); return Promise.resolve(window.__dapCo.length ? window.__dapCo.shift() : true); };' +
    'hoiChu = function (t) { window.__hoi.push({ t: t }); return Promise.resolve(window.__dapChu.shift() || null); };' +
    'confirmSheet = function (t, m) { window.__hoi.push({ t: t, m: m }); return Promise.resolve(true); }; busy = function () {}; today = function () { return "2026-12-22"; };');
  const tim = q => tl.body.querySelector(q);
  return {
    g, tl, chay, tim,
    bam: async q => { const el = tim(q); if (!el) throw new Error('không thấy ' + q); el.click(); await nghi(); await nghi(); },
    go: async (q, v) => { const el = tim(q); if (!el) throw new Error('không thấy ' + q); el.value = v; el.dispatchEvent(dom.suKien('input', {}, el)); await nghi(); },
    mo: async c => { chay(c); await nghi(); await nghi(); }
  };
}


const MA = 'BTK-1';
const Q0 = { them_gia: false, duyet_gia: false, doi_gia: false, da_dat: false, don_mua: false, khong_in: false, in_lai: false, sua_mau: false };
function gia(ma, tong, lech) { return { ma: ma, nha_in: 'In ' + ma, co_ma: 1, so_luong: 1000, tong: tong, don_gia: tong / 1000, lech: lech, ngay_giao: '', ghi_chu: '', url: '', ten_tep: '', tt: 'Chờ duyệt', ly_do: '', nguoi: 'Mẫu', luc: '2026-12-22 10:00:00', bo: 0 }; }
function brief(tt, q, ds, them, x) {
  return Object.assign({ name: MA, ten: 'Hộp mẫu', loai: 'Bao bì', trang_thai: 'Đã duyệt', vong: 1, ban_luu: 5, nguoi_lam: 'ds@vagabond.invalid', nguoi_giao: 'mkt@vagabond.invalid', ten_lam: 'Designer Mẫu', ten_giao: 'Marketing Mẫu',
    han: '2027-01-20', kho_chu: 'Hộp 24 x 24 x 8 cm', giu: '', qua_han: 0, can_gd: 1, chuyen_gd: 0, nhat_ky: [], gop_y: [], tep: [{ ma: 'T1', vong: 1, ten: 'a.pdf', url: '/private/files/a.pdf', anh: false }], chat_lieu: '1.000 hộp', nha_in: '',
    dung_cho: 'Tiệm dùng', don_khach: '', quyen: { xem: true }, dat_in: Object.assign({ tt: tt, giu: '', quyen: Object.assign({}, Q0, q), bao_gia: ds || [], lan_truoc: null, ly_do: '', ngay_giao: '', nguoi_duyet: '', duyet_luc: '', don_mua: '', don_tt: '', don_tong: 0,
      hoa_don: [], xem_mua: 1, doc_duoc: 1, ma_hang: '', in_lai_tu: '' }, x || {}) }, them || {});
}
const NGUOI = [{ user: 'ds@vagabond.invalid', ten: 'Designer Mẫu', chuc_danh: 'Designer', bo_phan: 'Marketing' }];
function may(d, cai) {
  const s = { goi: [], tra: {} };
  s.goiHam = function (m, a) {
    const v = m.replace(/^vagabond\./, ''); s.goi.push({ v: v, a: JSON.parse(JSON.stringify(a || {})) });
    if (s.tra[v]) return s.tra[v](a || {});
    if (v === 'brief_thiet_ke.cai_dat') return Promise.resolve(Object.assign({ soan: 0, thu_mua: 0, loai_tao: [], nguoi: NGUOI, nha_in: [{ name: 'NCC-MAU', ten: 'In Mẫu' }], kho: [] }, cai || {}));
    return Promise.resolve(d);
  };
  s.lan = v => s.goi.filter(x => x.v === v);
  return s;
}
(async function () {
  const ra = {};
  let s = may(brief('Chờ báo giá', { them_gia: true, in_lai: true })), a = appMoi(s, 'ds@vagabond.invalid');
  ra.lech = [34.4, -5, 0, null].map(x => a.chay('dinLech(' + JSON.stringify(x) + ')'));
  await a.mo('scrBrfXem("' + MA + '")');
  ra.ds = [!!a.tim('#dinThem1'), !!a.tim('#dinDuyet'), !!a.tim('[data-dinduyet]')];

  /* Chọn tệp: máy đọc xong chỉ điền ô trống, tổng tiền người dùng đã gõ giữ nguyên. */
  s.tra['dat_in.doc_gia'] = () => Promise.resolve({ luot: 'L1' });
  s.tra['dat_in.ket_qua_doc'] = () => Promise.resolve({ trang_thai: 'xong', kq: { nha_in: 'NCC-MAU', ten_nha_in: 'In Mẫu', so_luong: 1000, tong: 6960000, ngay_giao: '2027-01-05', ma_hang: 'M1', nhac: [] } });
  a.g.setTimeout = f => { Promise.resolve().then(f); return 0; };
  a.chay('brfChonTep = function (kho, xong) { kho.push({ ma: "F1", ten: "bg.pdf", url: "/private/files/bg.pdf" }); xong(); }');
  await a.bam('#dinThem1');
  await a.go('#dinTong', '7000000');
  await a.bam('[data-dintep]'); await nghi(); await nghi();
  s.tra['dat_in.them_gia'] = () => Promise.reject(new Error('mất mạng'));
  await a.bam('[data-dinluu]'); ra.con = a.chay('DIN.g.tong');
  s.goi.length = 0; let tha; s.tra['dat_in.them_gia'] = () => new Promise(r => { tha = r; });
  a.tim('[data-dinluu]').click(); a.tim('[data-dinluu]').click(); await nghi();
  const g = s.lan('dat_in.them_gia');
  ra.gui = { so: g.length, ban_luu: g[0].a.ban_luu, tep: g[0].a.tep, du: JSON.parse(g[0].a.du_lieu) };
  tha(brief('Chờ duyệt giá', { them_gia: true }, [gia('G1', 7000000, null)])); await nghi();

  /* Gửi nhà in: gửi hỏng thì chữ đã sửa còn nguyên, xong thì lời nhắn có link được chép ngay. */
  s = may(brief('Chờ báo giá', { them_gia: true }, [], { luu_y: 'cán mờ' }, { link: null, link_loi: '' })); a = appMoi(s, 'ds@vagabond.invalid');
  a.g.__chep = []; a.chay('bdChepChu = function (c) { window.__chep.push(c); return Promise.resolve(true); }');
  await a.mo('scrBrfXem("' + MA + '")'); await a.bam('#dinGui1');
  ra.gui_mo = [a.tim('#dinCl').value || a.tim('#dinCl').innerHTML, a.tim('#dinQc').value || a.tim('#dinQc').innerHTML];
  await a.go('#dinCl', ''); await a.bam('[data-dintao]'); ra.gui_thieu = s.lan('dat_in.gui_nha_in').length;
  await a.go('#dinCl', 'giấy 300, 1.000 hộp'); await a.go('#dinQc', 'cán mờ, bế');
  s.tra['dat_in.gui_nha_in'] = () => Promise.reject(new Error('mất mạng'));
  await a.bam('[data-dintao]'); ra.gui_giu = JSON.parse(a.chay('JSON.stringify(brfNho("gui_nha_in", BRF.d))'));
  s.tra['dat_in.gui_nha_in'] = () => Promise.resolve(brief('Chờ báo giá', { them_gia: true }, [], {}, { link: { url: 'https://s.example/bao-gia-in/k7', het: '2027-01-21 10:00:00' }, link_loi: 'cán mờ, bế' }));
  await a.bam('[data-dintao]'); ra.gui_xong = [s.lan('dat_in.gui_nha_in')[1].a, a.g.__chep, !!a.tim('#dinCl'), !!a.tim('#dinTat')];

  const TM = { thu_mua: 1 }, QD = { duyet_gia: true, them_gia: true, khong_in: true };
  s = may(brief('Chờ duyệt giá', QD, [gia('G1', 6960000, 34.4)]), TM); a = appMoi(s, 'tm@vagabond.invalid');
  await a.mo('scrBrfXem("' + MA + '")'); await a.bam('#dinDuyet');
  ra.duyet = s.lan('dat_in.duyet_gia')[0].a; ra.hoi = a.g.__hoi[0].m;
  s = may(brief('Chờ duyệt giá', QD, [gia('G1', 6960000, 34.4), gia('G2', 5000000, -5)]), TM); a = appMoi(s, 'tm@vagabond.invalid');
  await a.mo('scrBrfXem("' + MA + '")'); a.g.__dapChon.push('G2'); await a.bam('#dinDuyet'); ra.duyet2 = s.lan('dat_in.duyet_gia')[0].a.dong;
  a.g.__dapChu.push('cao quá'); await a.bam('#dinChe'); ra.che = s.lan('dat_in.chua_dong_y')[0].a.ly_do;

  /* v1304: đổi file, kích thước; ai duyệt giá; chia sẻ link. */
  const LK = { link: { url: 'https://s.example/bao-gia-in/k7', het: '2027-01-21 10:00:00' }, link_loi: '' }, co = (b, u) => { a = appMoi(may(b), u); a.g.__d = b; a.chay('BRF.nop = { ma: "BTK-1", tep: [], link: "" }; brfVe(window.__d)'); return String(a.tl.body.innerHTML); };
  s = may(brief('Chờ duyệt giá', { them_gia: true, sua_mau: true }, [gia('G1', 6960000, null)], {}, LK)); a = appMoi(s, 'ds@vagabond.invalid');
  await a.mo('scrBrfXem("' + MA + '")');
  a.chay('hoiChu = function (t, m) { window.__hoi.push({ t: t, m: m }); return Promise.resolve("20 x 12 cm"); }');
  await a.bam('#dinSuaMau'); ra.sua_mau = s.lan('dat_in.sua_mau')[0].a; ra.sua_hoi = a.g.__hoi[0].m;
  ra.sua_man = [true, false].map(sua => { const t = co(brief('', {}, [], { trang_thai: 'Cần sửa', dat_in: null, sua_in: 1, ly_do_tra: '20 x 12 cm', quyen: { xem: true, sua: sua, nop: true } }), 'ds@vagabond.invalid');
    return [t.indexOf('bấm Sửa yêu cầu') > 0, t.indexOf('nhờ người giao brief') > 0, t.indexOf('bị trả lại') > 0]; });
  ra.ai_duyet = [QD, { them_gia: true }].map(q => { const t = co(brief('Chờ duyệt giá', q, [gia('G1', 6960000, null)]), 'tm@vagabond.invalid'); return [t.indexOf('Bạn duyệt giá ở đây') > 0, t.indexOf('Đang chờ Thu mua duyệt giá') > 0, t.indexOf('Kế toán không duyệt giá in') > 0]; });
  /* v1304: soát giá giúp Thu mua. */
  const SO = { gia: { G1: { dau: [{ muc: 'r', ngan: 'CAO-HON', chu: 'chi tiết một' }, { muc: 'w', ngan: 'NGAN-HAI', chu: 'chi tiết hai' }], muc_tieu: { don_gia: 5180, tong: 5180000, bot: 1780000, vi: 'bao_gia_khac' } } }, so_lan: 1, lich_su: [{ nha_in: 'NHA-CU', so_luong: 1000, don_gia: 5180, ngay: '2026-10-05' }], gan_giong: [{ ten: 'Hộp gần giống', nha_in: 'NHA-B', so_luong: 500, don_gia: 5000, ngay: '2026-09-01', ma: 'BP-1' }] };
  const xemSo = (so, q, u) => co(brief('Chờ duyệt giá', q, [gia('G1', 6960000, 34.4)], {}, { soat: so }), u);
  ra.soat = [[SO, QD, 'tm@vagabond.invalid'], [null, { them_gia: true }, 'ds@vagabond.invalid']].map(v => { const t = xemSo.apply(null, v); return ['CAO-HON', 'Đề nghị 5.180 đ/cái', 'Đã mua mẫu này 1 lần', 'Hộp gần giống'].map(c => t.indexOf(c) > 0); });
  { const t = xemSo(SO, QD, 'tm@vagabond.invalid'), v = c => t.indexOf(c); ra.soat_gon = [v('điểm khác') > 0 && v('NGAN-HAI') < 0, v('<details') < v('chi tiết một') && v('CAO-HON') < v('<details'), v('dinGg') > v('dinThoi') && v('dinThoi') > 0]; }
  s = may(brief('Chờ duyệt giá', QD, [gia('G1', 6960000, 34.4)], {}, { soat: SO }), TM); a = appMoi(s, 'tm@vagabond.invalid'); a.g.__chep = [];
  a.chay('bdChepChu = function (c) { window.__chep.push(c); return Promise.resolve(true); }');
  const bamTrong = async (q) => { const el = a.tim(q); a.g.__e = { target: el }; a.chay('dinBam(window.__e, BRF.d)'); await nghi(); };
  await a.mo('scrBrfXem("' + MA + '")'); await bamTrong('[data-dintra]'); ra.tra_gia = a.g.__chep[0];
  await bamTrong('[data-dinma]'); ra.gan_ma = s.lan('dat_in.gan_ma')[0].a;
  { const t = xemSo({ loi: 1, gia: {}, lich_su: [], so_lan: 0, gan_giong: [] }, QD, 'tm@vagabond.invalid'); ra.soat_loi = [t.indexOf('Chưa soát được giá cũ') > 0, !!a.tim('#dinDuyet')]; }
  const L = brief('Chờ báo giá', { them_gia: true }, [], {}, LK);
  co(L, 'ds@vagabond.invalid'); ra.share_khong = [!!a.tim('#dinChiaSe'), !!a.tim('#dinChep')];
  a = appMoi(may(L), 'ds@vagabond.invalid'); a.g.__d = L; a.g.__chia = []; a.g.__chep = 0; const lan = []; ra.share = [];
  a.chay('bdChepChu = function () { window.__chep++; return Promise.resolve(true); }');
  a.g.navigator.share = x => { a.g.__chia.push(x.text); const l = a.g.__loi; return l ? Promise.reject({ name: l }) : Promise.resolve(); };
  a.chay('BRF.nop = { ma: "BTK-1", tep: [], link: "" }; brfVe(window.__d)');
  for (const l of ['', 'AbortError', 'NotAllowedError']) { a.g.__loi = l; await a.bam('#dinChiaSe'); lan.push(a.g.__chep); ra.share.push(a.g.__chia.slice()); }
  ra.share.push(lan);

  s = may(brief('Đã đặt in', { in_lai: true })); a = appMoi(s, 'ds@vagabond.invalid');
  a.chay('hoiNgay = function () { return Promise.resolve("2027-02-01"); }');
  await a.mo('scrBrfXem("' + MA + '")');
  s.tra['dat_in.in_lai'] = () => Promise.reject(new Error('mất mạng'));
  a.g.__dapChu.push('2.000 hộp'); await a.bam('#dinLai');
  s.tra['dat_in.in_lai'] = () => Promise.resolve(brief('Chờ báo giá', {}, [], { name: 'BTK-2' }));
  a.g.__dapChu.push('2.000 hộp'); await a.bam('#dinLai');
  const l = s.lan('dat_in.in_lai'); ra.in_lai = [l.length, l[0].a.khoa_tao === l[1].a.khoa_tao && l[0].a.khoa_tao.length >= 8, l[1].a.chat_lieu];

  s = may(brief('Đã đặt in', { in_lai: true }, [], { dung_cho: 'In cho đơn khách', don_khach: 'EV-CU' })); a = appMoi(s, 'ds@vagabond.invalid');
  a.chay('hoiNgay = function () { return Promise.resolve("2027-02-01"); }');
  await a.mo('scrBrfXem("' + MA + '")');
  s.tra['dat_in.in_lai'] = () => Promise.reject(new Error('mất mạng'));
  a.g.__dapChon.push('In cho đơn khách'); a.g.__dapChu.push('EV-MOI', '500 thiệp'); await a.bam('#dinLai');
  a.g.__dapChon.push('Tiệm dùng'); a.g.__dapChu.push('500 thiệp'); await a.bam('#dinLai');
  ra.in_lai_khach = s.lan('dat_in.in_lai').map(x => [x.a.dung_cho, x.a.don_khach, x.a.chat_lieu]);

  s = may(brief('Đã duyệt giá', { don_mua: true, da_dat: true }), TM); a = appMoi(s, 'tm@vagabond.invalid');
  s.tra['dat_in.tep_soan_don'] = () => Promise.resolve({ tep: [{ url: '/private/files/bg.pdf', ten: 'bg.pdf' }] });
  s.tra['bao_gia_mua.doc_bao_gia'] = () => Promise.resolve({ ma: 'L2' });
  s.tra['bao_gia_mua.luu'] = () => Promise.resolve({ don: 'PO-GIA' });
  s.tra['bao_gia_mua.xem_thu'] = () => Promise.resolve({ tong: 5000000, tien_hang: 4629630, thue: { nhan: '8%', tien: 370370, chon: '8%' }, so: { khop: 1, lech: 0 } });
  s.tra['nen_dat.xem'] = () => Promise.resolve({ vuot: [] });
  s.tra['bao_gia_mua.mon_da_chon'] = x => Promise.resolve({ ma: x.ma, ten: 'Decal mẫu', dvt: 'Cái', dvts: ['Cái'], nhac_dvt: '' });
  s.tra['danh_muc.tao'] = () => Promise.resolve({ ma: 'VVPP-MOI', ten: 'Decal mới', nhom: 'Văn phòng phẩm', dvt: 'Cái' });
  s.tra['dat_in.soan_don'] = () => Promise.resolve({ ten: 'Hộp mẫu', nguon: 'NG1', doc_duoc: 1, tao_ma: 1, nhom: 'Văn phòng phẩm', kho: 'A5', tep: [{ url: '/private/files/goc.pdf', ten: 'goc.pdf' }],
    d: { ncc: 'N1', ten_ncc: 'In G1', ncc_viet: 'In G1', ncc_chon: [], ngay_can: '2027-01-05', thue: '8%', gom: 1, thue_ly_do: '', thue_chac: 1, tong_doc: 5000000, so: '', khac: [],
      mon: [{ viet: 'Hộp mẫu', dvt_viet: 'cái', sl: 1000, gia: 5000, thue: '', ma: '', ten: '', dvt: '', dvts: [], nhac: [], chon: [{ ma: 'HI1', ten: 'Decal mẫu' }] }] } });
  await a.mo('go(function () { return scrBrfXem("' + MA + '"); })'); await a.bam('#dinDon');
  ra.don = [s.lan('dat_in.soan_don').length, s.lan('bao_gia_mua.doc_bao_gia').length, a.chay('BGM.brief')];
  /* Chưa có mã: mở màn Danh mục điền sẵn, tạo xong quay lại đơn với đúng mã mới. */
  a.chay('bgmMoMa(BGM.d.mon[0])'); await nghi();
  ra.don_tao_ma = JSON.parse(a.chay('JSON.stringify([dmVe.nhom, dmVe.loai, dmVe.ten, dmVe.quy_cach, dmChoDon()])'));
  a.chay('dmCai = { nhom: [], loai: [{ k: "nvl", mua: 1, ban: 0, ton: 1 }], bao_bi: { bo: [] } }; dmDoc = function () {}; dmTao()'); await nghi(); await nghi();
  ra.don_ma_moi = [a.chay('BGM.d.mon[0].ma'), a.chay('S.stack[S.stack.length - 1] === scrDonBaoGia'), a.chay('dmSau')];
  a.chay('bgmThemMon()'); ra.don_them = [a.chay('BGM.d.mon.length'), a.chay('BGM.d.mon[1].chon.length'), a.chay('BGM.d.mon[1].gia')];
  a.chay('BGM.d.mon.pop(); BGM.d.mon[0].ma = "HI1"');
  ra.don_nhap = JSON.parse(a.chay('JSON.stringify((function (v) { return [v.brief, v.san, !!v.soan]; })(SD_MAN.don_bao_gia.lay()))'));
  a.g.__hoi.length = 0; a.chay('BGM.tien = { so: { khop: 1 } }; scrDonBaoGia()'); await a.bam('#bgmXong'); await nghi();
  const l1 = s.lan('bao_gia_mua.luu')[0].a;
  ra.don_luu = [l1.brief, JSON.parse(l1.du_lieu).tep, s.lan('bao_gia_mua.xac_nhan').map(x => x.a.name), a.g.__hoi.length];

  /* Lưu nháp thì không tự xác nhận. */
  a.chay('bgmTuBrief("' + MA + '")'); await nghi(); a.chay('BGM.d.mon[0].ma = "HI1"; BGM.tien = { so: { khop: 1 } }; bgmLuuDon()'); await nghi(); await nghi();
  ra.don_chi_nhap = [s.lan('bao_gia_mua.luu').length, s.lan('bao_gia_mua.xac_nhan').length];

  /* Dấu của báo giá đi theo bản soạn: lưu thẳng, đọc từng dòng rồi lưu, cất tạm rồi mở lại. */
  a.chay('bgmTuBrief("' + MA + '")'); await nghi(); await a.bam('[data-bgmdocdong]'); await nghi();
  ra.don_nguon = [l1.nguon, (s.lan('dat_in.tep_soan_don')[0] || { a: {} }).a.nguon, a.chay('BGM.soan.nguon'), JSON.parse(a.chay('BGM.d = { mon: [] }; JSON.stringify(SD_MAN.don_bao_gia.lay())')).soan.nguon];

  /* Hàng in để tặng: nút trên dòng chưa có mã, chọn xong thì nói không nhập kho; không có mã chung thì không có nút. */
  const dong = (m, t) => a.chay('bgmMonHtml(' + JSON.stringify(Object.assign({ viet: 'x', nhac: [], dvts: [] }, m)) + ', 0, 1, ' + JSON.stringify(t) + ')');
  ra.tang = [dong({}, 'IN-TANG').indexOf('data-bgmtang') > 0, dong({}, '').indexOf('data-bgmtang') < 0, dong({ ma: 'IN-TANG', ten: 'In ấn để tặng' }, 'IN-TANG').indexOf('Kho không phải nhập kho') > 0, dong({ ma: 'HI1' }, 'IN-TANG').indexOf('nhập kho') < 0];
  ra.la_tang = JSON.parse(a.chay('JSON.stringify((function () { BGM = { soan: { tang: "IN-TANG" } }; var r = [bgmLaTang([{ ma: "IN-TANG" }]), bgmLaTang([{ ma: "IN-TANG" }, { ma: "HI1" }])]; BGM = { soan: { tang: "" } }; r.push(bgmLaTang([{ ma: "" }])); return r; })())'));

  /* Duyệt giá xong thì đơn mua soạn sẵn mở luôn cho Thu mua; người chỉ xem giá thì ở lại brief. */
  ra.duyet_mo = [];
  for (const mo of [1, 0]) {
    const s2 = may(brief('Chờ duyệt giá', { duyet_gia: true }, [gia('G1', 5000000, null)], {}, { mo_don: mo }), TM), a2 = appMoi(s2, 'tm@vagabond.invalid');
    s2.tra['dat_in.soan_don'] = s.tra['dat_in.soan_don']; s2.tra['bao_gia_mua.xem_thu'] = s.tra['bao_gia_mua.xem_thu'];
    s2.tra['dat_in.duyet_gia'] = () => Promise.resolve(brief('Đã duyệt giá', { don_mua: true, da_dat: true }, [], {}, { mo_don: mo }));
    await a2.mo('go(function () { return scrBrfXem("' + MA + '"); })'); await a2.bam('#dinDuyet'); await nghi();
    ra.duyet_mo.push([s2.lan('dat_in.soan_don').length, a2.chay('S.stack[S.stack.length - 1] === scrDonBaoGia')]);
  }
  ra.vin = [a.chay('vinKhoi([])'), a.chay('vinKhoi([{ ten: "Decal <b>", cho: "In cho đơn khách", don_khach: "EV-1", muc_dich: "" }])').indexOf('In cho đơn khách, EV-1') > 0];
  ra.tron = [2, 0].map(l => a.chay('BGM = { d: { tong_doc: 5 }, san: 1, tien: { tong: 7, so: { khop: 1, lech: ' + l + ' } } }; bgmSoHtml()').indexOf('làm tròn') > 0);

  s = may(brief('Chờ báo giá', {}), { thu_mua: 1, loai_tao: ['Bao bì', 'In ấn'] }); a = appMoi(s, 'tm@vagabond.invalid');
  await a.mo('brfMoi()'); await nghi();
  const ht = String(a.tl.body.innerHTML);
  ra.loai_tm = (ht.match(/data-brfloai="[^"]+"/g) || []).map(x => x.slice(14, -1));
  ra.thieu = JSON.parse(a.chay('JSON.stringify(brfThieu(Object.assign(brfTrang(), { loai: "In ấn", ten: "x", co_khac: "A5", chu_bat_buoc: "x", han: "2027-01-01", nguoi_lam: "x", co_file: 1 }), "2026-12-22"))'));
  a.g.__d = brief('Chờ báo giá', {}, [], { dung_cho: 'In cho đơn khách', don_khach: 'EV-GIA' });
  ra.nhac_khach = a.chay('dinKhoi(window.__d)').indexOf('Đơn của khách phải có dòng tiền in') > 0;
  s = may(Object.assign(brief('', {}), { loai: 'Mạng xã hội', dat_in: null })); a = appMoi(s);
  await a.mo('scrBrfXem("' + MA + '")'); ra.mxh = String(a.tl.body.innerHTML).indexOf('Đặt in') >= 0;
  console.log(JSON.stringify(ra));
})().catch(e => { console.error(e && e.stack); process.exit(1); });
