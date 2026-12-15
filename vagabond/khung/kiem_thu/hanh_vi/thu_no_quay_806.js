/* v808 (#761): cà thẻ tại quầy (POS) cho bill còn nợ, đi từ MÀN BILL THẬT.
 *
 * Nạp NGUYÊN app_bep.js như trang /bep (khuôn tang_qua_714.js), mở bill bằng
 * scrPosBill thật, bấm đúng chuỗi của thu ngân. Máy chủ giả DÙNG CHUNG giữa các
 * "máy" (mỗi máy một bộ nhớ riêng) và giữ một lượt cà mỗi tờ như máy chủ thật
 * (thu_no_quay.bat_dau), để đếm số màn được bảo "Cà X trên máy". Dữ liệu giả.
 * In JSON kết quả từng ca; ca Python (khung/kiem_thu/thu_thu_no_quay_806.py) chốt.
 *
 *   node thu_no_quay_806.js
 *   NGUON_APP=/tmp/app_bep_cu.js node thu_no_quay_806.js   chạy trên app ghép bản cũ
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

const SI = 'HD-GIA-0001', SH = 'Thẻ - ShinhanBank';
function loiXacNhan(m) { const e = new Error(m); e.exc_type = 'ValidationError'; return e; }

/* Máy chủ giả: giữ đúng MỘT lượt cà mỗi tờ, chỉ ghi lượt đang giữ. */
function mayChu(tuy) {
  tuy = tuy || {};
  const s = { con_no: 300000, da_thu: 200000, cho: null, pos: [], dem: 0, goi: [], chan: tuy.chan || '', mat_lan_thu: tuy.mat_lan_thu || 0,
    mat_bat_dau: tuy.mat_bat_dau || 0 };
  s.xem = function () {
    return { si: SI, ten_khach: 'Khách Giả Định', tong: 500000, da_thu: s.da_thu, con_no: s.con_no, quay: 'QG1', chan: s.chan,
      phieu_doi: tuy.phieu_doi || '', phieu_con: tuy.phieu_doi ? (tuy.phieu_con === undefined ? 800000 : tuy.phieu_con) : 0,
      toi_da: tuy.phieu_doi ? Math.min(s.con_no, tuy.phieu_con === undefined ? 800000 : tuy.phieu_con) : s.con_no, cho: s.cho, da_thu_pos: s.pos.slice(),
      duoc_thu: (!s.chan && !s.cho && s.con_no >= 1000) ? 1 : 0,
      pt: [{ ten: SH, nhan: 'Mã chuẩn chi 6 ký tự', vd: '046327', chua_khai_tk: 0 },
        { ten: 'Thẻ - Payoo', nhan: 'Số tham chiếu', vd: '249853', chua_khai_tk: 1 }] };
  };
  s.goiHam = function (m, a) {
    s.goi.push({ m: m, a: JSON.parse(JSON.stringify(a || {})) });
    if (m === 'frappe.client.get') {
      return Promise.resolve({ doctype: 'Sales Invoice', name: SI, docstatus: 1, items: [], grand_total: 500000,
        outstanding_amount: s.con_no, vgb_quay: 'QG1', customer: 'KH-GIA', customer_name: 'Khách Giả Định', creation: '2026-12-14 09:00:00' });
    }
    if (m === 'vagabond.thu_no_quay.xem_truoc') return Promise.resolve(s.xem());
    if (m === 'vagabond.thu_no_quay.bat_dau') {
      if (s.cho) return Promise.resolve({ ok: 0, cho: s.cho });
      s.dem++;
      s.cho = { phien: 'P' + s.dem, quay: a.quay, pt: a.pt, so: a.so, nguoi: 'Thu Ngân Giả', luc: '2026-12-14 10:0' + s.dem + ':00' };
      /* Máy chủ đã giữ lượt nhưng lời đáp mất trên đường về. */
      if (s.mat_bat_dau) { s.mat_bat_dau = 0; return Promise.reject(new Error('timeout')); }
      return Promise.resolve({ ok: 1, cho: s.cho });
    }
    if (m === 'vagabond.thu_no_quay.thu') {
      const cu = s.pos.filter(p => p.ma === a.ma)[0];
      /* Như máy chủ thật: chỉ trả phiếu cũ khi chính lượt đó đã ghi nó. */
      if (cu && cu.phien === a.phien) return Promise.resolve({ ok: 1, da_co: 1, pe: cu.pe, so: cu.so });
      if (cu) return Promise.reject(loiXacNhan('Mã chuẩn chi ' + a.ma + ' đã ghi cho một lần cà khác của tờ này (phiếu thu ' + cu.pe + ').'));
      if (!s.cho || s.cho.phien !== a.phien) return Promise.reject(loiXacNhan('Lượt cà thẻ trên màn này đã cũ.'));
      if (tuy.tu_choi) return Promise.reject(loiXacNhan(tuy.tu_choi));
      const p = { pe: 'PE-GIA-' + (s.pos.length + 1), phien: s.cho.phien, pt: s.cho.pt, so: s.cho.so, ma: a.ma, quay: s.cho.quay, luc: '2026-12-14 10:30' };
      if (s.mat_lan_thu === 2) { s.mat_lan_thu = 0; return Promise.reject(new Error('timeout')); }
      s.pos.push(p); s.con_no -= p.so; s.da_thu += p.so; s.cho = null;
      if (s.mat_lan_thu === 1) { s.mat_lan_thu = 0; return Promise.reject(new Error('timeout')); }
      return Promise.resolve({ ok: 1, da_co: 0, pe: p.pe, so: p.so, con_no: s.con_no,
        bao_phieu: tuy.phieu_doi ? 'Đã trừ vào phiếu đòi nợ ' + tuy.phieu_doi + ', phiếu còn phải thu 500.000 đ.' : '' });
    }
    if (m === 'vagabond.thu_no_quay.kiem_lan_thu') {
      const cu = s.pos.filter(p => p.ma === a.ma)[0];
      if (cu && a.phien && cu.phien !== a.phien) return Promise.resolve({ co: 0, cho: s.cho, ma_khac: cu.pe });
      return Promise.resolve(cu ? { co: 1, pe: cu.pe, so: cu.so } : { co: 0, cho: s.cho });
    }
    if (m === 'vagabond.thu_no_quay.bo_cho') {
      if (!s.cho || s.cho.phien !== a.phien) return Promise.reject(loiXacNhan('Lượt cà thẻ trên màn này đã cũ.'));
      s.cho = null; return Promise.resolve({ ok: 1 });
    }
    return Promise.resolve({});
  };
  s.dem_ham = m => s.goi.filter(x => x.m === m).length;
  return s;
}

function appMoi(may) {
  const tl = dom.taiLieuGia();
  tl.addEventListener = () => {}; tl.readyState = 'loading';
  if (!tl.head) tl.head = tl.createElement('head');
  if (!tl.documentElement) tl.documentElement = tl.createElement('html');
  const vgb = tl.createElement('div'); vgb.id = 'vgb'; tl.body.appendChild(vgb);
  const m = {};
  const kho = () => { const x = {}; return { getItem: k => (k in x ? x[k] : null), setItem: (k, v) => { x[k] = String(v); }, removeItem: k => { delete x[k]; }, key: i => Object.keys(x)[i] || null, get length() { return Object.keys(x).length; } }; };
  const ls = { getItem: k => (k in m ? m[k] : null), setItem: (k, v) => { m[k] = String(v); }, removeItem: k => { delete m[k]; }, key: i => Object.keys(m)[i] || null, get length() { return Object.keys(m).length; } };
  const g = {
    console: { log() {}, warn() {}, error() {}, info() {} }, document: tl,
    navigator: { userAgent: 'node', onLine: true },
    location: { href: 'https://app.x/bep', pathname: '/bep', hostname: 'app.x', search: '', hash: '', origin: 'https://app.x', replace() {}, reload() {} },
    history: { pushState() {}, replaceState() {}, back() {}, state: null },
    frappe: { session: { user: 'thu@vagabond.invalid' }, csrf_token: 'x' },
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
  chay('rawCall = function (m, a) { return window.__api(m, a); }; S.user = "thu@vagabond.invalid"; S.roles = ["System Manager"];' +
    'toast = function (c) { window.__bao.push(String(c)); };');
  const tim = q => tl.body.querySelector(q);
  return {
    g, tl, chay, tim, kho: m,
    /* Thẻ cha giữ chuỗi HTML lúc vẽ (DOM giả), nên đọc thẳng khối Cà thẻ và các sheet đang mở. */
    chu: () => [].concat(tl.body.querySelectorAll('#pbThuNo'), tl.body.querySelectorAll('.sh')).map(e => String(e.innerHTML)).join('\n'),
    bam: async q => { const el = typeof q === 'string' ? tim(q) : q; if (!el) throw new Error('không thấy ' + q); el.click(); await nghi(); },
    go: async (q, v) => { const el = tim(q); el.value = v; el.dispatchEvent(dom.suKien('input', {}, el)); await nghi(); },
    tich: async q => { const el = tim(q); el.checked = true; el.dispatchEvent(dom.suKien('change', {}, el)); await nghi(); },
    moBill: async () => { chay('scrPosBill("' + SI + '")'); await nghi(); await nghi(); },
    bao: () => g.__bao.slice()
  };
}
/* Màn đang bảo thu ngân cà thẻ: đúng câu hướng dẫn của bước 2 (chỉ khi vừa được cấp lượt mới). */
function duocBaoCa(a) { return /Cà <b>[^<]*<\/b> trên <b>máy /.test(a.chu()); }
async function toiBatDau(a) {
  await a.moBill();
  await a.bam('#tnqMo');
  await a.bam('[data-tnqpt="' + SH + '"]');
}

async function caHaiMan() {
  const s = mayChu();
  const a = appMoi(s), b = appMoi(s);
  await toiBatDau(a); await toiBatDau(b);
  const truoc = { a: duocBaoCa(a), b: duocBaoCa(b) };
  /* Cả hai bấm Bắt đầu cà trước khi có kết quả nào. */
  const na = a.tim('[data-tnqbd]'), nb = b.tim('[data-tnqbd]');
  na.click(); nb.click(); await nghi(); await nghi();
  const bao = [duocBaoCa(a), duocBaoCa(b)].filter(Boolean).length;
  return {
    truoc_khi_giu_khong_bao: !truoc.a && !truoc.b,
    so_man_duoc_bao_ca: bao,
    goi_bat_dau: s.dem_ham('vagabond.thu_no_quay.bat_dau'),
    man_sau_bao_dang_co_luot: b.bao().some(x => /đang có lượt cà khác/.test(x)) && /Đang cà thẻ: 300\.000 đ/.test(b.chu()),
    man_sau_khong_nut_ca_moi: !b.tim('#tnqMo'),
    luot_giu: s.cho && s.cho.phien
  };
}

async function caThanhCong() {
  const s = mayChu();
  const a = appMoi(s);
  await a.moBill();
  const kq = { khoi: /TIỀN CỦA TỜ NÀY/.test(a.chu()) && /Còn nợ/.test(a.chu()) && /300\.000 đ/.test(a.chu()), co_nut: !!a.tim('#tnqMo') };
  await a.bam('#tnqMo');
  kq.payoo_chua_khai_khong_chon_duoc = !a.tim('[data-tnqpt="Thẻ - Payoo"]');
  kq.sheet_bay_bill = /Bill HD-GIA-0001/.test(a.chu()) && /Tổng/.test(a.chu()) && /Đã thu/.test(a.chu());
  await a.bam('[data-tnqpt="' + SH + '"]');
  await a.bam('[data-tnqbd]');
  kq.bao_ca_sau_khi_giu = duocBaoCa(a) && !!s.cho;
  await a.go('#tnqMa', 'f6 2221');
  await a.bam('[data-tnqok]');
  kq.chua_tich_khong_goi = s.dem_ham('vagabond.thu_no_quay.thu') === 0 && /tích ô xác nhận/.test(a.chu());
  await a.tich('#tnqOk');
  await a.bam('[data-tnqok]');
  const lan = s.goi.filter(x => x.m === 'vagabond.thu_no_quay.thu');
  kq.goi_thu = lan.length;
  kq.tham_so = lan[0] ? lan[0].a : null;
  kq.het_luot = !s.cho;
  kq.xoa_ma_cho = !a.kho['vgbThuNoCho:' + SI];
  kq.ve_lai_het_no = /Đã cà thẻ/.test(a.chu()) && !a.tim('#tnqMo');
  return kq;
}

async function caMatPhanHoiDaGhi() {
  const s = mayChu({ mat_lan_thu: 1 });
  const a = appMoi(s);
  await toiBatDau(a); await a.bam('[data-tnqbd]');
  await a.tich('#tnqOk'); await a.go('#tnqMa', 'F62221');
  await a.bam('[data-tnqok]');
  const kq = { giu_ma_theo_to: !!a.kho['vgbThuNoCho:' + SI], bao_khong_ca_lai: a.bao().some(x => /KHÔNG cà thẻ lại/.test(x)) };
  await a.moBill();
  kq.co_kiem_lai = !!a.tim('#tnqKiem');
  kq.an_nut_ca_moi = !a.tim('#tnqMo');
  await a.bam('#tnqKiem');
  kq.goi_kiem = s.dem_ham('vagabond.thu_no_quay.kiem_lan_thu');
  kq.goi_thu = s.dem_ham('vagabond.thu_no_quay.thu');
  kq.xoa_ma = !a.kho['vgbThuNoCho:' + SI];
  kq.mot_lan_thu = s.pos.length;
  return kq;
}

async function caMatPhanHoiChuaGhi() {
  const s = mayChu({ mat_lan_thu: 2 });
  const a = appMoi(s);
  await toiBatDau(a); await a.bam('[data-tnqbd]');
  await a.tich('#tnqOk'); await a.go('#tnqMa', 'F62221');
  await a.bam('[data-tnqok]');
  await a.moBill();
  const kq = { con_luot: !!s.cho, co_kiem_lai: !!a.tim('#tnqKiem'), an_nut_ca_moi: !a.tim('#tnqMo') };
  await a.bam('#tnqKiem');
  const lan = s.goi.filter(x => x.m === 'vagabond.thu_no_quay.thu');
  kq.gui_lai_cung_ma_cung_luot = lan.length === 2 && lan[1].a.ma === 'F62221' && lan[1].a.phien === lan[0].a.phien;
  kq.mot_lan_thu = s.pos.length;
  kq.xoa_ma = !a.kho['vgbThuNoCho:' + SI];
  return kq;
}

async function caDoiMay() {
  const s = mayChu();
  const a = appMoi(s), b = appMoi(s);
  await toiBatDau(a); await a.bam('[data-tnqbd]');
  /* Máy khác (hoặc tải lại trang) mở cùng tờ: chỉ thấy lượt đang xử lý. */
  await b.moBill();
  const kq = { thay_luot: /Đang cà thẻ: 300\.000 đ trên máy ShinhanBank/.test(b.chu()), khong_nut_ca_moi: !b.tim('#tnqMo'),
    co_ghi_tiep: !!b.tim('#tnqGhi'), co_bo: !!b.tim('#tnqBo') };
  await b.bam('#tnqGhi');
  kq.mo_thang_buoc2 = !!b.tim('#tnqOk') && !b.tim('[data-tnqbd]');
  /* Lượt có sẵn (màn khác đã được bảo cà): ghi tiếp KHÔNG được bảo cà lần nữa. */
  kq.ghi_tiep_khong_bao_ca = !duocBaoCa(b) && !/Cà <b>/.test(b.chu());
  kq.ghi_tiep_bao_xem_may = /KHÔNG cà thêm/.test(b.chu()) && /lịch sử giao dịch trên máy thẻ/.test(b.chu());
  await b.tich('#tnqOk'); await b.go('#tnqMa', 'B80602');
  await b.bam('[data-tnqok]');
  const lan = s.goi.filter(x => x.m === 'vagabond.thu_no_quay.thu');
  kq.ghi_dung_luot = lan.length === 1 && lan[0].a.phien === 'P1';
  kq.bat_dau_mot_lan = s.dem_ham('vagabond.thu_no_quay.bat_dau');
  kq.het_luot = !s.cho;
  return kq;
}

/* Máy chủ đã giữ lượt mà màn mất phản hồi khi bắt đầu: màn chưa được bảo cà. Mở lại,
   bấm ghi mã: không có lệnh cà, nhưng vẫn ghi được giao dịch đã thành công. */
async function caMatPhanHoiKhiGiu() {
  const s = mayChu({ mat_bat_dau: 1 });
  const a = appMoi(s);
  await toiBatDau(a); await a.bam('[data-tnqbd]');
  const kq = { chua_bao_ca: !duocBaoCa(a), may_chu_giu: !!s.cho, bao_chua_ca: a.bao().some(x => /CHƯA cà thẻ/.test(x)) };
  await a.moBill();
  kq.thay_luot = /Đang cà thẻ: 300\.000 đ/.test(a.chu()) && !a.tim('#tnqMo');
  await a.bam('#tnqGhi');
  kq.ghi_tiep_khong_bao_ca = !duocBaoCa(a) && !/Cà <b>/.test(a.chu());
  kq.bao_xem_may = /KHÔNG cà thêm/.test(a.chu());
  await a.tich('#tnqOk'); await a.go('#tnqMa', 'C11223');
  await a.bam('[data-tnqok]');
  const lan = s.goi.filter(x => x.m === 'vagabond.thu_no_quay.thu');
  kq.ghi_dung_luot = lan.length === 1 && lan[0].a.phien === 'P1' && lan[0].a.ma === 'C11223';
  kq.bat_dau_mot_lan = s.dem_ham('vagabond.thu_no_quay.bat_dau');
  kq.mot_lan_thu = s.pos.length;
  kq.het_no = s.con_no === 0 && !s.cho;
  return kq;
}

/* Hai màn bắt đầu cùng lúc: chỉ A được bảo cà, A thu 100.000. Sau đó B xin lượt MỚI
   cho 200.000 còn lại: B được bảo cà (lượt mới của chính B) và thu nối tiếp hợp lệ. */
async function caHaiPhanNoiTiep() {
  const s = mayChu();
  const a = appMoi(s), b = appMoi(s);
  await toiBatDau(a); await toiBatDau(b);
  await a.go('#tnqSo', '100000'); await b.go('#tnqSo', '100000');
  const na = a.tim('[data-tnqbd]'), nb = b.tim('[data-tnqbd]');
  na.click(); nb.click(); await nghi(); await nghi();
  const kq = { mot_man_bao_ca: [duocBaoCa(a), duocBaoCa(b)].filter(Boolean).length === 1 && duocBaoCa(a) };
  await a.tich('#tnqOk'); await a.go('#tnqMa', 'A10001'); await a.bam('[data-tnqok]');
  kq.lan_1 = s.pos.length === 1 && s.con_no === 200000 && !s.cho;
  await b.moBill();
  await b.bam('#tnqMo'); await b.bam('[data-tnqpt="' + SH + '"]');
  kq.so_mac_dinh_moi = String(b.tim('#tnqSo').value) === '200000';
  await b.bam('[data-tnqbd]');
  kq.b_duoc_bao_ca_luot_moi = duocBaoCa(b) && /Cà <b>200\.000 đ<\/b>/.test(b.chu());
  await b.tich('#tnqOk'); await b.go('#tnqMa', 'B20002'); await b.bam('[data-tnqok]');
  kq.lan_2 = s.pos.length === 2 && s.con_no === 0 && !s.cho;
  kq.hai_luot = s.goi.filter(x => x.m === 'vagabond.thu_no_quay.thu').map(x => x.a.phien).join(',') === 'P1,P2';
  return kq;
}

/* Codex #768: thu một phần (mã A10001), lượt mới 200.000 mà gõ nhầm mã lần trước.
   Máy chủ chặn, màn nói lý do, lượt vẫn giữ, không nhận phiếu cũ; gõ đúng mã thì ghi. */
async function caMaLanTruoc() {
  const s = mayChu();
  const a = appMoi(s);
  await toiBatDau(a); await a.go('#tnqSo', '100000'); await a.bam('[data-tnqbd]');
  await a.tich('#tnqOk'); await a.go('#tnqMa', 'A10001'); await a.bam('[data-tnqok]');
  await a.moBill(); await a.bam('#tnqMo'); await a.bam('[data-tnqpt="' + SH + '"]'); await a.bam('[data-tnqbd]');
  await a.tich('#tnqOk'); await a.go('#tnqMa', 'A10001'); await a.bam('[data-tnqok]');
  const kq = { noi_ly_do: /lần cà khác/.test(a.chu()), con_luot: !!s.cho && s.cho.phien === 'P2', mot_phieu: s.pos.length === 1,
    van_o_buoc2: !!a.tim('#tnqOk'), khong_giu_ma_sai: !a.kho['vgbThuNoCho:' + SI] || JSON.parse(a.kho['vgbThuNoCho:' + SI]).ma !== 'A10001' };
  await a.go('#tnqMa', 'B20002'); await a.bam('[data-tnqok]');
  kq.ghi_dung = s.pos.length === 2 && s.pos[1].ma === 'B20002' && s.pos[1].phien === 'P2' && s.con_no === 0;
  return kq;
}

/* Mất phản hồi khi ghi lượt P2 bằng mã nhầm của lần trước: Kiểm tra lại không
   nhận phiếu cũ, không gửi lại mã đó, lượt vẫn giữ. */
async function caKiemLaiMaKhac() {
  const s = mayChu();
  const a = appMoi(s);
  await toiBatDau(a); await a.go('#tnqSo', '100000'); await a.bam('[data-tnqbd]');
  await a.tich('#tnqOk'); await a.go('#tnqMa', 'A10001'); await a.bam('[data-tnqok]');
  await a.moBill(); await a.bam('#tnqMo'); await a.bam('[data-tnqpt="' + SH + '"]'); await a.bam('[data-tnqbd]');
  /* Máy này còn nhớ mã nhầm cho lượt P2 (mất phản hồi trước khi máy chủ trả lời). */
  a.kho['vgbThuNoCho:' + SI] = JSON.stringify({ si: SI, phien: 'P2', ma: 'A10001' });
  await a.moBill();
  await a.bam('#tnqKiem');
  const lan = s.goi.filter(x => x.m === 'vagabond.thu_no_quay.thu');
  return { gui_phien: s.goi.filter(x => x.m === 'vagabond.thu_no_quay.kiem_lan_thu').every(x => x.a.phien === 'P2'),
    bao_ma_khac: a.bao().some(x => /lần cà khác/.test(x) && /CHƯA ghi/.test(x)), khong_gui_lai: lan.length === 1,
    con_luot: !!s.cho && s.cho.phien === 'P2', xoa_ma: !a.kho['vgbThuNoCho:' + SI] };
}

async function caBoLuot() {
  const s = mayChu();
  const a = appMoi(s);
  await toiBatDau(a); await a.bam('[data-tnqbd]');
  await a.bam('[data-tnqkhong]');
  const kq = { chua_chon_khong_nut: !a.tim('[data-tnqbo]') };
  await a.bam('[data-tnqly="khong_thanh_cong"]');
  await a.bam('[data-tnqbo]');
  const lan = s.goi.filter(x => x.m === 'vagabond.thu_no_quay.bo_cho');
  kq.goi_bo = lan.length === 1 && lan[0].a.ly_do === 'khong_thanh_cong' && lan[0].a.phien === 'P1';
  kq.khong_ghi = s.dem_ham('vagabond.thu_no_quay.thu') === 0 && !s.pos.length;
  kq.mo_lai_nut = !!a.tim('#tnqMo');
  return kq;
}

async function caTuChoi() {
  const s = mayChu({ tu_choi: 'Mã chuẩn chi F62221 của Thẻ - ShinhanBank đã ghi cho hoá đơn HD-GIA-0002.' });
  const a = appMoi(s);
  await toiBatDau(a); await a.bam('[data-tnqbd]');
  await a.tich('#tnqOk'); await a.go('#tnqMa', 'F62221');
  await a.bam('[data-tnqok]');
  return { noi_ly_do: /HD-GIA-0002/.test(a.chu()), khong_ca_lai: /KHÔNG cà thẻ lại/.test(a.chu()), con_luot: !!s.cho,
    khong_giu_ma: !a.kho['vgbThuNoCho:' + SI], van_o_buoc2: !!a.tim('#tnqOk') };
}

async function caQuaSoNo() {
  const s = mayChu();
  const a = appMoi(s);
  await toiBatDau(a);
  await a.go('#tnqSo', '350000');
  await a.bam('[data-tnqbd]');
  return { chan: /Số thu phải từ/.test(a.chu()) && !a.tim('#tnqOk'), khong_giu: s.dem_ham('vagabond.thu_no_quay.bat_dau') === 0 };
}

async function caChanTruoc() {
  const s = mayChu({ chan: 'Hoá đơn HD-GIA-0001 thuộc pháp nhân khác với máy thẻ của quầy. Báo kế toán thu qua màn Công nợ.' });
  const a = appMoi(s);
  await a.moBill();
  return { khong_nut: !a.tim('#tnqMo'), noi_ly_do: /pháp nhân khác/.test(a.chu()) };
}

/* v816 (anh Việt 14/12): tờ trong phiếu đòi nợ vẫn cà được; màn nói trước máy trừ vào phiếu, cà xong báo đã trừ. */
async function caTrongPhieu() {
  const s = mayChu({ phieu_doi: 'DNTT-GIA' });
  const a = appMoi(s);
  await a.moBill();
  const html = () => (a.tim('#pbThuNo') || {}).innerHTML || '';
  const kq = { co_nut: !!a.tim('#tnqMo'), bao_truoc: /Trong phiếu đòi nợ DNTT-GIA, còn phải thu 800\.000 đ/.test(a.chu()) && /tự trừ/.test(a.chu()),
    duoi_nut: html().indexOf('tnqPhieuDoi') > html().indexOf('tnqMo') && html().indexOf('tnqMo') >= 0,
    thu_gon: String((a.tim('#tnqPhieuDoi') || {}).tagName || '').toLowerCase() === 'details' };
  await a.bam('#tnqMo');
  kq.sheet_bao = /Trong phiếu đòi nợ DNTT-GIA/.test(a.chu());
  await a.bam('[data-tnqpt="' + SH + '"]');
  await a.bam('[data-tnqbd]');
  await a.go('#tnqMa', 'f6 2221');
  await a.tich('#tnqOk');
  await a.bam('[data-tnqok]');
  kq.ghi = s.pos.length === 1;
  kq.bao_da_tru = a.bao().some(x => /Đã trừ vào phiếu đòi nợ DNTT-GIA/.test(x));
  const b = appMoi(mayChu());
  await b.moBill();
  kq.to_thuong_khong_bao = !b.tim('#tnqPhieuDoi');
  return kq;
}

/* Codex #780: khách đã chuyển khoản một phần theo phiếu, phiếu chỉ còn 120.000: hộp cà
   mặc định số phiếu còn, gõ quá thì chặn ngay, không xin lượt. */
async function caPhieuConIt() {
  const s = mayChu({ phieu_doi: 'DNTT-GIA', phieu_con: 120000 });
  const a = appMoi(s);
  await a.moBill();
  await a.bam('#tnqMo');
  await a.bam('[data-tnqpt="' + SH + '"]');
  const kq = { mac_dinh: (a.tim('#tnqSo') || {}).value === '120000', noi_phieu: /số phiếu còn phải thu/.test(a.chu()) };
  await a.go('#tnqSo', '300000');
  await a.bam('[data-tnqbd]');
  kq.chan = /tới 120\.000 đ/.test(a.chu()) && s.dem_ham('vagabond.thu_no_quay.bat_dau') === 0;
  return kq;
}

async function caLichSu() {
  const s = mayChu();
  for (let i = 1; i <= 5; i++) s.pos.push({ pe: 'PE-GIA-' + i, pt: SH, so: 10000, ma: 'M0000' + i, quay: 'QG1', luc: '2026-12-1' + i + ' 10:0' + i });
  s.con_no = 250000;
  const a = appMoi(s);
  await a.moBill();
  const c = a.chu();
  const kq = { dem: /ĐÃ CÀ THẺ TẠI QUẦY \(5 lần\)/.test(c), hien_hai: (c.match(/>Đã cà thẻ</g) || []).length,
    duoi_nut: c.indexOf('ĐÃ CÀ THẺ TẠI QUẦY') > c.indexOf('id="tnqMo"') && c.indexOf('id="tnqMo"') > 0, co_mo_them: !!a.tim('#tnqHet') };
  await a.bam('#tnqHet');
  kq.mo_het = (a.chu().match(/>Đã cà thẻ</g) || []).length;
  return kq;
}

async function caHetNo() {
  const s = mayChu(); s.con_no = 0; s.da_thu = 500000;
  const a = appMoi(s);
  await a.moBill();
  return { rong: !/TIỀN CỦA TỜ NÀY/.test(a.chu()), khong_nut: !a.tim('#tnqMo') };
}

(async function () {
  process.stdout.write(JSON.stringify({
    hai_man: await caHaiMan(),
    thanh_cong: await caThanhCong(),
    mat_phan_hoi_da_ghi: await caMatPhanHoiDaGhi(),
    mat_phan_hoi_chua_ghi: await caMatPhanHoiChuaGhi(),
    doi_may: await caDoiMay(),
    mat_phan_hoi_khi_giu: await caMatPhanHoiKhiGiu(),
    hai_phan_noi_tiep: await caHaiPhanNoiTiep(),
    ma_lan_truoc: await caMaLanTruoc(),
    kiem_lai_ma_khac: await caKiemLaiMaKhac(),
    bo_luot: await caBoLuot(),
    tu_choi: await caTuChoi(),
    qua_so_no: await caQuaSoNo(),
    chan_truoc: await caChanTruoc(),
    trong_phieu: await caTrongPhieu(),
    phieu_con_it: await caPhieuConIt(),
    lich_su: await caLichSu(),
    het_no: await caHetNo(),
  }, null, 1));
})().catch(function (e) { process.stderr.write(String(e && e.stack || e)); process.exit(1); });
