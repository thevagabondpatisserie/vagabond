/* v838 (anh Việt chọn A, B, C ngày 16/12/2026): nhận gộp nhiều phiếu nhập kho
 * cùng nhà cung cấp, phiếu điều chuyển điền theo yêu cầu cửa hàng và món hay
 * chuyển. Nạp NGUYÊN app_bep.js như trang /bep (khuôn thu_no_quay_806.js), mở
 * đúng màn thật, bấm đúng nút, đọc tham số app gửi máy chủ giả. Dữ liệu giả.
 * In JSON kết quả; ca Python (khung/kiem_thu/thu_kho_nhan_chuyen_838.py) chốt.
 *
 *   node kho_nhan_chuyen_838.js
 *   NGUON_APP=/tmp/app_bep_cu.js node kho_nhan_chuyen_838.js   chạy trên app ghép bản cũ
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

function ngayLui(n) {
  const d = new Date(Date.now() - n * 864e5);
  return d.getFullYear() + '-' + ('0' + (d.getMonth() + 1)).slice(-2) + '-' + ('0' + d.getDate()).slice(-2);
}
const KX = 'Baker - Thành phẩm - GIA', KN = 'Kho Cửa hàng - GIA', KN2 = 'Kho Cửa hàng 2 - GIA';

function phieuNhap(ten, lui, dong) {
  return { doctype: 'Purchase Receipt', name: ten, docstatus: 0, supplier: 'NCC-GIA', supplier_name: 'Nhà cung cấp Giả',
    posting_date: ngayLui(lui), modified: '2026-12-16 08:00:0' + ten.slice(-1).charCodeAt(0) % 10,
    items: dong.map((d, i) => ({ name: ten + '-R' + (i + 1), item_code: d[0], item_name: 'Món ' + d[0], qty: d[1], uom: 'Kg', warehouse: 'Kho tổng - GIA', rate: 1000 })) };
}

function mayChu() {
  const s = { goi: [] };
  const NHAP = {
    'PNK-GIA-A': phieuNhap('PNK-GIA-A', 1, [['BOT', 10], ['DUONG', 5]]),
    'PNK-GIA-B': Object.assign(phieuNhap('PNK-GIA-B', 0, [['BO', 2]]), { custom_scan_bien_ban: '/files/bien-ban-rieng-B.pdf' }),
    'PNK-GIA-C': phieuNhap('PNK-GIA-C', 20, [['SUA', 4]])
  };
  s.goiHam = function (m, a) {
    s.goi.push({ m: m, a: JSON.parse(JSON.stringify(a || {})) });
    if (m === 'frappe.client.get') {
      if (a.doctype === 'Purchase Receipt') return Promise.resolve(JSON.parse(JSON.stringify(NHAP[a.name])));
      if (a.doctype === 'Material Request') return Promise.resolve({ doctype: 'Material Request', name: a.name, docstatus: 1, material_request_type: 'Material Transfer',
        status: 'Pending', set_from_warehouse: KX, set_warehouse: KN2, items: [{ name: 'MRI-1', item_code: 'BOT', item_name: 'Bột Giả', qty: 15, ordered_qty: 0, uom: 'Kg' }] });
      return Promise.resolve({ doctype: a.doctype, name: a.name, docstatus: 1, items: [] });
    }
    if (m === 'frappe.client.get_list') return Promise.resolve([]);
    if (m === 'vagabond.nhan_hang.ghi_phieu_nhap') return Promise.resolve({ phieu: (a.doc || {}).name, canh_bao_han: [], thieu_gia: [] });
    if (m === 'vagabond.nhan_hang.ghi_nhieu_phieu') return Promise.resolve({ phieu: JSON.parse(a.phieu).map(x => x.doc.name), canh_bao_han: [], thieu_gia: [] });
    if (m === 'vagabond.xuat_kho.khoi_dong') return Promise.resolve({ kho: [{ name: KX, warehouse_name: 'Baker thành phẩm' }, { name: KN, warehouse_name: 'Cửa hàng giả' }, { name: KN2, warehouse_name: 'Cửa hàng giả 2' }] });
    if (m === 'vagabond.chuyen_nhanh.goi_y') return Promise.resolve({ yc_hom_nay: 2, yc_mai: 1, hay_chuyen: 2 });
    if (m === 'vagabond.xuat_kho.yeu_cau_cho_chuyen') return Promise.resolve([]);
    if (m === 'vagabond.xuat_kho.ds_phieu') return Promise.resolve([]);
    if (m === 'vagabond.xuat_kho.ds_da_huy') return Promise.resolve([]);
    if (m === 'vagabond.chuyen_nhanh.dien_yeu_cau') {
      return Promise.resolve({ phieu: ['MR-GIA-1', 'MR-GIA-2'], ngay: a.ngay,
        dong: [{ ma: 'CROI', ten: 'Bánh Giả 1', dvt: 'Cái', anh: '', xin: 12, ton: 20, sl: 12, phieu: 'MR-GIA-1' }],
        bo: [{ ma: 'TART', ten: 'Bánh Giả 2' }] });
    }
    if (m === 'vagabond.chuyen_nhanh.dien_hay_chuyen') {
      return Promise.resolve({ dong: [{ ma: 'CROI', ten: 'Bánh Giả 1', dvt: 'Cái', ton: 20, sl: 0, lan: 9 }, { ma: 'BAGU', ten: 'Bánh Giả 3', dvt: 'Cái', ton: 5, sl: 0, lan: 4 }] });
    }
    if (m === 'vagabond.xuat_kho.dong_cua_yeu_cau') {
      return Promise.resolve({ dong: [{ ma: 'BOT', ten: 'Bột Giả', dvt: 'Kg', ton: 40, sl: 15 }] });
    }
    if (m === 'vagabond.phieu_xin.tinh_trang') return Promise.resolve({ name: a.name, dong: [{ ten: 'MRI-1', ma: 'BOT', ten_mon: 'Bột Giả', dvt: 'Kg', dvt_xin: 'Kg', sl_xin: 15, xin: 15, da_giao: 0, con: 15, bo: 0, ly_do: '', ton: 40, khac: [], nghi: 0 }], chuyen: [], tiep: [] });
    if (m === 'vagabond.xuat_kho.luu_dieu_chuyen') return Promise.resolve({ name: 'MAT-STE-GIA-1' });
    return Promise.resolve({ dong: [], items: [] });
  };
  s.cuoi = m => { for (let i = s.goi.length - 1; i >= 0; i--) if (s.goi[i].m === m) return s.goi[i].a; return null; };
  s.dem = m => s.goi.filter(x => x.m === m).length;
  return s;
}

function appMoi(may, ls0) {
  const tl = dom.taiLieuGia();
  tl.addEventListener = () => {}; tl.readyState = 'loading';
  if (!tl.head) tl.head = tl.createElement('head');
  if (!tl.documentElement) tl.documentElement = tl.createElement('html');
  const vgb = tl.createElement('div'); vgb.id = 'vgb'; tl.body.appendChild(vgb);
  const m = Object.assign({}, ls0 || {});
  const kho = () => { const x = {}; return { getItem: k => (k in x ? x[k] : null), setItem: (k, v) => { x[k] = String(v); }, removeItem: k => { delete x[k]; }, key: i => Object.keys(x)[i] || null, get length() { return Object.keys(x).length; } }; };
  const ls = { getItem: k => (k in m ? m[k] : null), setItem: (k, v) => { m[k] = String(v); }, removeItem: k => { delete m[k]; }, key: i => Object.keys(m)[i] || null, get length() { return Object.keys(m).length; } };
  const g = {
    console: { log() {}, warn() {}, error() {}, info() {} }, document: tl,
    navigator: { userAgent: 'node', onLine: true },
    location: { href: 'https://app.x/bep', pathname: '/bep', hostname: 'app.x', search: '', hash: '', origin: 'https://app.x', replace() {}, reload() {} },
    history: { pushState() {}, replaceState() {}, back() {}, state: null },
    frappe: { session: { user: 'kho@vagabond.invalid' }, csrf_token: 'x' },
    localStorage: ls, sessionStorage: kho(), fetch: () => new Promise(() => {}),
    setTimeout: () => 0, clearTimeout() {}, setInterval: () => 0, clearInterval() {},
    requestAnimationFrame: f => f(), matchMedia: () => ({ matches: false, addEventListener() {}, addListener() {} }),
    addEventListener() {}, removeEventListener() {}, getComputedStyle: () => ({}),
    URL, URLSearchParams, Blob, Intl, TextEncoder
  };
  g.window = g; g.self = g;
  g.__bao = [];
  g.__api = (fn, a) => may.goiHam(fn, a);
  vm.createContext(g);
  KICH.runInContext(g);
  const chay = c => g.__k.chay(c);
  chay('rawCall = function (m, a) { return window.__api(m, a); }; S.user = "kho@vagabond.invalid"; S.roles = ["System Manager"];' +
    'toast = function (c) { window.__bao.push(String(c)); };' +
    'confirmSheet = function () { return Promise.resolve(true); }; chonSheet = function () { return Promise.resolve(true); };');
  const tim = q => tl.body.querySelector(q);
  return {
    g, chay, tim,
    bam: async q => { const el = typeof q === 'string' ? tim(q) : q; if (!el) throw new Error('không thấy ' + q); el.click(); await nghi(); },
    chu: () => String(tl.body.innerHTML),
    bao: () => g.__bao.slice()
  };
}

function goiGui(a) {
  return JSON.parse(a.phieu).map(x => ({ ten: x.doc.name, anh: x.doc.custom_hinh_nhan_hang_1,
    o_tep: Object.keys(x.doc).filter(k => /^custom_/.test(k)).sort(), dong: x.dong.map(d => [d.dong, d.sl]) }));
}

async function caNhanGop() {
  const s = mayChu(), a = appMoi(s);
  /* Mở theo thứ tự lộn: máy xếp lại theo tên phiếu. */
  a.chay('scrRecvDoc(["PNK-GIA-C", "PNK-GIA-B", "PNK-GIA-A"])'); await nghi(); await nghi();
  const ra = {};
  ra.doc_ba_phieu = s.goi.filter(x => x.m === 'frappe.client.get').map(x => x.a.name).sort();
  ra.co_dau_phieu = ['PNK-GIA-A', 'PNK-GIA-B', 'PNK-GIA-C'].map(t => !!a.tim('[data-tat="' + t + '"]'));
  ra.phieu_qua_han_tat_san = /Không về lần này/.test(a.chu()) && !a.tim('[data-r="3"]');
  /* Codex #807: chưa tải tệp mới thì không gửi ô tệp nào, tệp riêng của phiếu B giữ nguyên. */
  ra.o_anh_trong = [a.chay('rcvD.anh1'), a.chay('rcvD.scan')];
  await a.bam('#rcvSub');
  ra.lan0 = goiGui(s.cuoi('vagabond.nhan_hang.ghi_nhieu_phieu')).map(x => [x.ten, x.o_tep]);
  /* Người nhận tải một ảnh hàng mới (như ganAnh sau vxUpAnh): chỉ ô đó gửi cho mọi phiếu. */
  a.chay('rcvD.anh1 = "/files/anh-gia.jpg"; rcvD.moi = { anh1: 1 }');
  await a.bam('#rcvSub');
  const g1 = s.cuoi('vagabond.nhan_hang.ghi_nhieu_phieu');
  ra.lan1 = g1 ? goiGui(g1) : null;
  ra.lan1_khong_goi_tung_phieu = s.dem('vagabond.nhan_hang.ghi_phieu_nhap');
  /* Bật lại phiếu quá hạn: lần này gửi cả ba phiếu. */
  await a.bam('[data-tat="PNK-GIA-C"]');
  await a.bam('#rcvSub');
  ra.lan2 = goiGui(s.cuoi('vagabond.nhan_hang.ghi_nhieu_phieu')).map(x => x.ten);
  /* Tắt hai phiếu, còn đúng một phiếu có số: đi đường ghi_phieu_nhap như cũ. */
  await a.bam('[data-tat="PNK-GIA-A"]');
  await a.bam('[data-tat="PNK-GIA-C"]');
  await a.bam('#rcvSub');
  const g3 = s.cuoi('vagabond.nhan_hang.ghi_phieu_nhap');
  ra.lan3 = g3 ? [g3.doc.name, JSON.parse(g3.dong).map(d => d.dong)] : null;
  /* Ban nháp giữ lựa chọn phiếu đang tắt. */
  ra.ban_nhap_tat = Object.keys(JSON.parse(JSON.stringify(a.chay('SD_MAN.nhap_kho.lay()').tat || {}))).sort();
  ra.khoa_ban_nhap = a.chay('SD_MAN.nhap_kho.ma([["PNK-GIA-B", "PNK-GIA-A"]])');
  return ra;
}

async function caMotPhieu() {
  const s = mayChu(), a = appMoi(s);
  a.chay('scrRecvDoc("PNK-GIA-A")'); await nghi(); await nghi();
  const ra = { khong_dau_phieu: !a.tim('[data-tat]') };
  await a.bam('#rcvSub');
  const g = s.cuoi('vagabond.nhan_hang.ghi_phieu_nhap');
  ra.goi = g ? [g.doc.name, JSON.parse(g.dong).map(d => [d.dong, d.sl])] : null;
  ra.o_tep = g ? Object.keys(g.doc).filter(k => /^custom_/.test(k)).sort() : null;
  ra.khong_goi_gop = s.dem('vagabond.nhan_hang.ghi_nhieu_phieu');
  return ra;
}

async function caDieuChuyen() {
  const s = mayChu(), a = appMoi(s, { vgbKhoXuat: KX, vgbKhoNhanCk: KN });
  a.chay('scrXkCkNew()'); await nghi(); await nghi(); await nghi();
  const ra = {};
  ra.khong_select = !/<select/.test(a.chu());
  ra.goi_y_dung_kho = s.cuoi('vagabond.chuyen_nhanh.goi_y');
  ra.nut_dien_yc = a.tim('#ckdnyc') ? String(a.tim('#ckdnyc').innerHTML) : '';
  await a.bam('[data-ckng="hom_nay"]');
  ra.nut_dien_yc_hom_nay = a.tim('#ckdnyc') ? String(a.tim('#ckdnyc').innerHTML) : '';
  await a.bam('#ckdnyc');
  ra.dien_yc_gui = s.cuoi('vagabond.chuyen_nhanh.dien_yeu_cau');
  ra.noi_phieu = JSON.parse(JSON.stringify(a.chay('XK.ycCh')));
  await a.bam('#ckdnhc');
  ra.gio = JSON.parse(JSON.stringify(a.chay('XK.gio.map(function (d) { return [d.ma, d.sl]; })')));
  await a.bam('#vxLuu');
  const l = s.cuoi('vagabond.xuat_kho.luu_dieu_chuyen');
  ra.luu = l ? { kho_xuat: l.kho_xuat, kho_nhan: l.kho_nhan, yeu_cau_ch: l.yeu_cau_ch ? JSON.parse(l.yeu_cau_ch) : null, dong: JSON.parse(l.dong) } : null;
  /* Lập phiếu mới, bấm Điền rồi Bỏ nối: lưu không gửi yeu_cau_ch. */
  const s2 = mayChu(), b = appMoi(s2, { vgbKhoXuat: KX, vgbKhoNhanCk: KN });
  b.chay('scrXkCkNew()'); await nghi(); await nghi(); await nghi();
  await b.bam('#ckdnyc');
  await b.bam('#ckbono');
  await b.bam('#vxLuu');
  const l2 = s2.cuoi('vagabond.xuat_kho.luu_dieu_chuyen');
  ra.bo_noi_gui = l2 ? l2.yeu_cau_ch : null;
  /* Codex #807: mở từ nút Soạn hàng (kho xuất) của phiếu yêu cầu: giỏ tự điền dòng của phiếu. */
  const s3 = mayChu(), c = appMoi(s3);
  c.chay('XK.gio = []; XK.ghiChu = ""; XK.yc = "MR-GIA-DC"; XK.kho = "' + KX + '"; XK.khoNhan = "' + KN + '"; go(scrXkCkNew)');
  await nghi(); await nghi(); await nghi(); await nghi();
  ra.soan_hang = { goi: s3.dem('vagabond.xuat_kho.dong_cua_yeu_cau'), gio: JSON.parse(JSON.stringify(c.chay('XK.gio.map(function (d) { return [d.ma, d.sl]; })'))) };
  ra.phieu_moi = await caPhieuMoiBoNoi();
  return ra;
}

/* Codex #807 vòng 2: đã bấm Điền theo yêu cầu (nối MR-GIA-1, MR-GIA-2) rồi rời
   màn chưa ghi sổ; mở phiếu MỚI bằng từng lối vào thì phiếu mới không được gửi
   kèm các phiếu yêu cầu cũ. Quay lại từ màn chọn hàng thì vẫn giữ nối. */
async function dienRoiRoi(s, ls) {
  const a = appMoi(s, ls || { vgbKhoXuat: KX, vgbKhoNhanCk: KN });
  a.chay('scrXkCkNew()'); await nghi(); await nghi(); await nghi();
  await a.bam('#ckdnyc');
  return a;
}
async function caPhieuMoiBoNoi() {
  const ra = {};
  /* Lối 1: Lập thẳng phiếu điều chuyển (từ phiếu yêu cầu kho mình phụ trách), sang kho khác. */
  const s1 = mayChu(), a1 = await dienRoiRoi(s1);
  ra.truoc = JSON.parse(JSON.stringify(a1.chay('XK.ycCh')));
  a1.chay('window.vgbLapPhieuChuyen("' + KX + '", "' + KN2 + '")'); await nghi(); await nghi(); await nghi();
  a1.chay('XK.gio = [{ ma: "BAGU", ten: "Bánh Giả 3", dvt: "Cái", ton: 5, sl: 3 }]'); a1.chay('scrXkCkNew()'); await nghi(); await nghi();
  await a1.bam('#vxLuu');
  const l1 = s1.cuoi('vagabond.xuat_kho.luu_dieu_chuyen');
  ra.lap_thang = l1 ? { kho_nhan: l1.kho_nhan, yeu_cau_ch: l1.yeu_cau_ch } : null;
  /* Lối 2: nút + ở danh sách Xuất điều chuyển. */
  const s2 = mayChu(), a2 = await dienRoiRoi(s2);
  a2.chay('scrXkCkList()'); await nghi(); await nghi(); await nghi();
  await a2.bam('#vgbFab'); await nghi(); await nghi(); await nghi();
  ra.nut_cong = JSON.parse(JSON.stringify(a2.chay('[XK.ycCh, XK.gio.length]')));
  /* Lối 3: nút Soạn hàng (kho xuất) trên phiếu yêu cầu điều chuyển. */
  const s3 = mayChu(), a3 = await dienRoiRoi(s3);
  a3.chay('scrMRView("MR-GIA-DC", { key: "Material Transfer" })'); await nghi(); await nghi(); await nghi();
  await a3.bam('#vSoan'); await nghi(); await nghi(); await nghi(); await nghi();
  ra.soan_hang = JSON.parse(JSON.stringify(a3.chay('[XK.ycCh, XK.yc, XK.khoNhan]')));
  /* Giữ nối khi chỉ vẽ lại màn (quay về từ màn chọn hàng). */
  const s4 = mayChu(), a4 = await dienRoiRoi(s4);
  a4.chay('scrXkCkNew()'); await nghi(); await nghi(); await nghi();
  ra.ve_lai_giu = JSON.parse(JSON.stringify(a4.chay('XK.ycCh')));
  return ra;
}

function caThuan(a) {
  const homNay = '2026-12-16';
  return {
    qua_han: a.chay('[rcvQuaHan("2026-12-09", "' + homNay + '"), rcvQuaHan("2026-12-08", "' + homNay + '"), rcvQuaHan("", "' + homNay + '")]'),
    gom: JSON.parse(JSON.stringify(a.chay('rcvGomNcc([' +
      '{name:"P3",supplier:"N1",supplier_name:"NCC 1",posting_date:"2026-12-16"},' +
      '{name:"P1",supplier:"N1",supplier_name:"NCC 1",posting_date:"2026-11-30"},' +
      '{name:"P2",supplier:"N2",supplier_name:"NCC 2",posting_date:"2026-12-15"}], {P1:2,P3:1,P2:4}, "' + homNay + '")'))),
    loc: JSON.parse(JSON.stringify(a.chay('[["all","nay","qh"].map(function (k) { return rcvLocHan([{name:"A",posting_date:"2026-12-16"},{name:"B",posting_date:"2026-12-01"},{name:"C",posting_date:"2026-12-12"}], k, "' + homNay + '").map(function (x) { return x.name; }); })][0]'))),
    ghep: JSON.parse(JSON.stringify(a.chay('(function () { var g = [{ma:"A",sl:3}]; var n1 = ckGhepGio(g, [{ma:"A",sl:0,ton:9},{ma:"B",sl:0}], false); var n2 = ckGhepGio(g, [{ma:"A",sl:7}], true); return [n1, n2, g.map(function (d) { return [d.ma, d.sl, d.ton == null ? null : d.ton]; }), ckDongGui(g)]; })()')))
  };
}

module.exports = { appMoi: appMoi, nghi: nghi };   /* phieu_xin_1172.js dùng chung cách dựng app */
if (require.main === module) (async function () {
  const ra = {};
  ra.thuan = caThuan(appMoi(mayChu()));
  ra.nhan_gop = await caNhanGop();
  ra.mot_phieu = await caMotPhieu();
  ra.dieu_chuyen = await caDieuChuyen();
  process.stdout.write(JSON.stringify(ra));
})().catch(e => { process.stderr.write(String(e && e.stack || e)); process.exit(1); });
