/* Bo ca kiem HANH VI v533: tu luu phieu dang soan tren may.
 *
 * Loan Anh bao anh Viet 27/09/2026: soan bao gia tren app, chua bam Luu ma
 * lo thoat ra hoac may sap nguon la mat het. Bo ca nay CHAY THAT:
 *   - khung app that (01-khung-app.js: go, back, reset, render, frame),
 *   - man bao gia that (22-bao-gia.js: bgMoi, scrBgSua, bgLuu),
 *   - phan tu luu that (48-ban-soan-do.js), nap SAU CUNG nhu ban ghep that.
 * May chu, hop hoi va trang chu la ban gia. "May sap nguon" dung bang cach
 * dung MOT app moi tinh tren cung kho localStorage: bo nho trong trang mat
 * het, chi con nhung gi da ghi xuong may.
 *
 * Dong ho tre (setTimeout) do ca kiem tua tay, khong cho that.
 *
 * Chay:  node vagabond/khung/kiem_thu/hanh_vi/ban_soan_do_533.js
 */
'use strict';

var fs = require('fs');
var path = require('path');
var vm = require('vm');
var domGia = require('./dom_gia.js');

var GOC = path.resolve(__dirname, '..', '..', '..', '..');
var BEP = path.join(GOC, 'vagabond', 'public', 'js', 'bep');
function doc(t) { return fs.readFileSync(path.join(BEP, t), 'utf8'); }
var KHUNG = doc('01-khung-app.js');
var BAO_GIA = doc('22-bao-gia.js');
var DON_HUY = doc('29-don-huy.js');
var SOAN_DO = doc('48-ban-soan-do.js');
var GIA_VON_TAM = doc('53-gia-von-tam.js');
var SO_DU = doc('55-so-du-tra-truoc.js');
/* v614 Codex #505 vòng 4: màn Chiến dịch CRM thật, để kiểm Lưu nháp xong 48 theo dõi lại. */
var CRM = doc('58-crm.js');
/* v628 Codex #527 vòng 2: hai màn lập phiếu Quỹ tiền mặt. */
var QUY = doc('62-quy-tien-mat.js');
/* v702 Codex #636: phiếu đánh giá thử việc thật (84) cùng các hàm nhỏ của 82 mà nó gọi. */
var DGTV = doc('84-thu-viec.js');
/* Hàm THẬT của 00-nen.js: tìm bỏ dấu (sheet nhóm bán, Codex #486 v7) và ô ảnh món (thẻ phiếu thử, v6). */
function layHam(src, ten) {
  var dau = src.indexOf('function ' + ten + '(');
  if (dau < 0) throw new Error('Khong thay ham ' + ten);
  var i = src.indexOf('{', dau), sau = 0;
  for (var j = i; j < src.length; j++) {
    if (src[j] === '{') sau++;
    else if (src[j] === '}') { sau--; if (!sau) return src.slice(dau, j + 1); }
  }
  throw new Error('Ham ' + ten + ' khong dong ngoac');
}
var NEN_TIM = ['vgbChuan', 'vgbKhop', 'anhMon'].map(function (t) { return layHam(doc('00-nen.js'), t); }).join('\n') +
  /* v617: 58-crm.js vẽ thanh bước bằng veBuoc (15-khuon-danh-sach.js). */
  '\n' + layHam(doc('15-khuon-danh-sach.js'), 'veBuoc');

var ket = { dat: 0, hong: 0, loi: [] };
function dung(mo, dk) { if (!dk) throw new Error(mo + ': duoc false, mong true'); }
function bang(mo, a, b) { if (JSON.stringify(a) !== JSON.stringify(b)) throw new Error(mo + ': duoc ' + JSON.stringify(a) + ', mong ' + JSON.stringify(b)); }
async function ca(ten, ham) {
  try { await ham(); ket.dat++; }
  catch (e) { ket.hong++; ket.loi.push(ten + '\n         ' + (e && e.stack ? e.stack.split('\n').slice(0, 4).join('\n         ') : String(e))); }
}

/* localStorage gia, song qua nhieu "lan mo app" (may sap nguon van con). */
function khoMay() {
  var m = new Map();
  return {
    _m: m,
    get length() { return m.size; },
    key: function (i) { return Array.from(m.keys())[i] || null; },
    getItem: function (k) { return m.has(k) ? m.get(k) : null; },
    setItem: function (k, v) { m.set(k, String(v)); },
    removeItem: function (k) { m.delete(k); },
  };
}
function cacKhoa(kho) { return Array.from(kho._m.keys()).filter(function (k) { return k.indexOf('vgbSoanDo:') === 0; }).sort(); }

/* May chu gia cua bao gia. */
function mayChu(canh) {
  var goi = [];
  var so = 0;
  return {
    goi: goi,
    api: async function (m, a) {
      goi.push({ m: m, a: a });
      if (m === 'vagabond.bao_gia.cai_dat') return { song_ngu: 0, chip_hieu_luc: [7, 15, 30] };
      if (m === 'vagabond.bao_gia.moi') {
        return { name: '', ten: '', ten_khach: '', dia_chi: '', song_ngu: 0, gia_da_gom_vat: 0, phien_ban: 1,
          ngay_bao_gia: '2026-09-27', hieu_luc_ngay: 30,
          dong: [{ ten_mon: '', so_luong: 1, don_gia: 0, chiet_khau: 0, thue_pt: 8 }], dich_vu: [], moc: [] };
      }
      if (m === 'vagabond.bao_gia.chi_tiet') {
        return { name: a.name, ten: 'Báo giá cũ ' + a.name, ten_khach: 'Công ty cũ', song_ngu: 0, phien_ban: 1,
          ngay_bao_gia: '2026-09-20', hieu_luc_ngay: 30,
          dong: [{ ten_mon: 'Bánh cũ', so_luong: 2, don_gia: 100000, chiet_khau: 0, thue_pt: 8 }], dich_vu: [], moc: [] };
      }
      if (m === 'vagabond.bao_gia.luu') {
        if (canh && canh.luuLoi) throw new Error('Mất mạng');
        so++;
        return { name: 'BG-26-' + so };
      }
      if (m === 'vagabond.don_huy.xem_hoan') {
        return { duoc: 1, ma_don: a.ma_don, ma_hien_thi: 'W' + a.ma_don, ten_khach: 'Chị Hoa', sdt: '0909',
          tong_don: 500000, da_nhan: 500000, muc_hoan: 500000, noi_dung_ck: 'HOAN ' + a.ma_don };
      }
      if (m === 'vagabond.don_huy.tao_hoan') return { ho_so: 'HS-1', phieu_thu: 'PT-1', phieu_chi: 'PC-1' };
      /* Màn chính Quỹ: tải lại app thì QTM về null, màn lập phiếu phải tự hỏi lại (Codex #527 vòng 3). */
      if (m === 'vagabond.quy_tien_mat.man_quy') return JSON.parse(JSON.stringify((canh && canh.qtm) || { duoc_lam: 0 }));
      if (m === 'vagabond.quy_tien_mat.kiem_quy') return { ok: 1, name: 'PQ-26-11-00001', trang_thai: 'Chờ duyệt', lech: -3000000 };
      if (m === 'vagabond.quy_tien_mat.chot_dau') return { ok: 1, name: 'MOC-1', ngay_chot: '2026-11-02', so_du: 7000000, so_moc: 7000000, co_phat_sinh: 0 };
      /* Giá vốn tạm tính, tab Món thử (Codex #486 P1). Số tính đơn giản:
         chỉ dòng giá tay, đủ để thấy màn đọc kết quả máy chủ. */
      if (m === 'vagabond.gia_von_tam.tinh') return { dong: [], nhom: [], sua_duoc: true, cap_nhat_luc: '09:00' };
      if (m === 'vagabond.gia_von_tam.ds_thu') {
        var dsT = (canh && canh.dsThu) || [];
        return { ds: JSON.parse(JSON.stringify(dsT)), nhom_ban: [{ ten: 'Bánh lạnh', nhan: 'Bánh lạnh' }], sua_duoc: true, tu_khoa: '', bat_dau: 0,
          con_nua: false, bat_dau_tiep: dsT.length, tong: dsT.length, dem_tt: {}, dem_nhom: {} };
      }
      if (m === 'vagabond.gia_von_tam.tinh_thu' || m === 'vagabond.gia_von_tam.luu_thu') {
        var ph = JSON.parse(a.phieu), tong = 0;
        var dongKq = ph.dong.map(function (d) {
          var tt = (d.so_luong || 0) * (d.don_gia_tay || 0); tong += tt;
          return { item_code: d.item_code, ten: d.ten, dvt: d.dvt, so_luong: d.so_luong, don_gia_tay: d.don_gia_tay,
            don_gia: d.don_gia_tay, nguon: 'Nhập tay', thanh_tien: tt, thieu: 0 };
        });
        return { name: m === 'vagabond.gia_von_tam.luu_thu' ? 'GT-2610-009' : null, dong: dongKq, tong_me: tong,
          gia_von: tong / (ph.so_ra || 1), thieu_so: 0, trang_thai: 'chua_dat_muc_tieu', he_so: null, he_so_muc_tieu: null, gia_de_xuat: null };
      }
      /* Khuon that cua nop_quy.tao: lech tu 1.000d ma chua co ly do thi TRA
         VE THANH CONG voi co can_ly_do, CHUA tao phieu. */
      /* So du tra truoc (v607 Codex #493 vong 3): man nap tien. */
      if (m === 'vagabond.tra_truoc_khach.cai_dat') {
        return { nguon: [{ ma: 'tien_mat', nhan: 'Tiền mặt tại quầy', can_anh: 0, can_quay: 1, giai_thich: '' }],
          quay: [{ ma: 'TCV', ten: 'Trần Cao Vân' }], thieu_tk_gd: 0 };
      }
      if (m === 'vagabond.tra_truoc_khach.tao_phieu_nap') {
        if (canh && canh.napLoi) { canh.napLoi--; throw new Error('Mất mạng'); }
        return { ok: 1, doctype: 'Payment Entry', name: 'ACC-PAY-1' };
      }
      if (m === 'vagabond.tra_truoc_khach.so_khach') return { dong: [], khach: a.khach, ten: 'Mỹ Dung' };
      /* Chiến dịch CRM: máy chủ giữ bản đã lưu trong canh.cd. */
      if (m === 'vagabond.crm.doc_chien_dich' || m === 'vagabond.crm.luu_chien_dich') {
        var goc = (canh && canh.cd) || {};
        if (m === 'vagabond.crm.luu_chien_dich') {
          var dat = JSON.parse(a.dat);
          goc = Object.assign({}, goc, { name: dat.name || 'CD-26-0007', ten: dat.ten, kich_ban: dat.kich_ban, noi_dung_zalo: dat.noi_dung_zalo,
            kenh_goi: dat.kenh_goi, kenh_zalo: dat.kenh_zalo, mon: dat.mon || [], loc: dat.loc || {} });
          if (canh) canh.cd = goc;
        }
        return Object.assign({ name: 'CD-26-0007', ten: '', trang_thai: 'Nháp', loc: {}, bo_loc: '', mo_ta_loc: 'Nhóm Đã ngủ', kenh_goi: 1, kenh_zalo: 0,
          ty_le_doi_chung: 10, mon: [], sales: [], kich_ban: '', noi_dung_zalo: '', ctkm: '', ma_uu_dai: '', han: '', kich_ban_duyet: 0,
          duoc_lap: 1, duoc_duyet: 0, ly_do_chua_chot: 'Kịch bản gọi chưa được duyệt.', dong_chay: null }, JSON.parse(JSON.stringify(goc)));
      }
      /* v702 Codex #636: phiếu đánh giá thử việc, máy chủ giữ bản trong canh.dgtv. */
      if (m === 'vagabond.thu_viec.xem') return JSON.parse(JSON.stringify(canh.dgtv));
      if (m === 'vagabond.thu_viec.luu') return Object.assign(JSON.parse(JSON.stringify(canh.dgtv)), { ban_luu: canh.dgtv.ban_luu + 1 });
      if (m === 'vagabond.nop_quy.tao') return (a && a.ly_do_lech) ? { ok: 1, ma: 'NQ-26-1' } : { can_ly_do: 1, lech: 5000 };
      return {};
    },
  };
}

/* Dung mot app moi tinh. kho: localStorage cua may (dung chung giua cac lan
   mo de gia lap may sap nguon). */
function appMoi(kho, canh) {
  canh = canh || {};
  var tl = domGia.taiLieuGia();
  var ngheTL = {};
  tl.addEventListener = function (loai, ham) { (ngheTL[loai] = ngheTL[loai] || []).push(ham); };
  tl.createEvent = function () { return { initEvent: function (t) { this.type = t; } }; };
  var vgb = tl.createElement('div'); vgb.id = 'vgb'; tl.body.appendChild(vgb);
  var hen = [], soHen = 0, bayGio = 1790000000000;
  var mc = mayChu(canh);
  var hoi = [], tin = [];
  var g = {
    console: console, JSON: JSON, Math: Math, Number: Number, String: String, Object: Object, Array: Array,
    Promise: Promise, Error: Error, RegExp: RegExp, parseFloat: parseFloat, parseInt: parseInt, isNaN: isNaN,
    Date: (function () { function D(x) { return x === undefined ? new Date(bayGio) : new Date(x); } D.now = function () { return bayGio; }; return D; })(),
    document: tl,
    frappe: { session: { user: 'loananh@vagabond.vn' } },
    location: { href: 'https://app.x/bep', pathname: '/bep', hostname: 'app.x', search: '', hash: '', replace: function () {} },
    history: { pushState: function () {}, replaceState: function () {}, back: function () {} },
    requestAnimationFrame: function (f) { f(); },
    setTimeout: function (f, ms) { soHen++; hen.push({ id: soHen, f: f, luc: bayGio + (ms || 0) }); return soHen; },
    clearTimeout: function (id) { hen = hen.filter(function (x) { return x.id !== id; }); },
  };
  g.window = g;
  g.localStorage = kho;
  g.addEventListener = function (loai, ham) { (ngheTL['w:' + loai] = ngheTL['w:' + loai] || []).push(ham); };
  vm.createContext(g);

  /* Tien ich nen ma khung va bao gia can luc chay. Ban gia, khong phai phan
     dang kiem. */
  vm.runInContext([
    'var root = document.getElementById("vgb");',
    'function h(s) { return String(s == null ? "" : s).replace(/&/g,"&amp;").replace(/</g,"&lt;").replace(/"/g,"&quot;"); }',
    'function toast(s) { __tin.push(String(s)); }',
    'function busy() {}',
    'function baoTin(s) { __tin.push("baoTin:" + s); }',
    'function dSkin() {}',
    'function vgbCss() {}',
    'function shortWh(x) { return String(x || "").replace(/ - TV$/, ""); }',
    'function money(x) { return String(x); }',
    'function vgbSo(x) { return Number(String(x == null ? "" : x).replace(/[^0-9.-]/g, "")) || 0; }',
    'function posChipNut(thuoc, nhan, bat) { return "<button class=\\"chip\\" " + thuoc + ">" + h(nhan) + "</button>"; }',
    'function confirmSheet() { return Promise.resolve(true); }',
    'function hoiChon(t, m, ds) { __hoi.push({ t: t, m: m, ds: ds.map(function (x) { return x.k; }) }); return Promise.resolve(__canh.chon === undefined ? "tiep" : __canh.chon); }',
    'function api(m, a) { return __mc.api(m, a); }',
    'function vgbGomNhom() { var b = document.getElementById("vgbBody"); if (b) b.innerHTML = "<div class=\\"gwrap\\"><div class=\\"gt\\" data-nhom=\\"BH\\">Bán hàng</div></div>"; }',
    'function kmHangChip(noiDung) { return "<div>" + noiDung + "</div>"; }',
    'function hqLaHop() { return false; }',
    'function vgbTienGo(x) { return String(x == null ? "" : x); }',
    'function rndLbl(t) { return "<div>" + h(t) + "</div>"; }',
    'function oTep(o) { return "<span>" + h(o.ten) + "</span>"; }',
    'function errMsg(e) { return String((e && e.message) || e); }',
    'function sheetTimKhach(t, cb) { cb({ name: "KL040476", customer_name: "Mỹ Dung" }); }',
    'function xacNhan() { return Promise.resolve(true); }',
    'async function scrSoDuKhach() { frame("Sổ khách", "<div>so</div>"); }',
    'async function scrDonHuy() { frame("Đơn đã huỷ", "<div>ds</div>"); }',
    'async function scrHome() { frame(APPNAME, "<div class=\\"emp\\">...</div>"); vgbGomNhom(); }',
  ].join('\n'), Object.assign(g, { __tin: tin, __hoi: hoi, __canh: canh, __mc: mc }));
  vm.runInContext(KHUNG, g);
  vm.runInContext(BAO_GIA, g);
  vm.runInContext(DON_HUY, g);
  vm.runInContext(NEN_TIM, g);
  vm.runInContext(GIA_VON_TAM, g);
  vm.runInContext(SO_DU, g);
  vm.runInContext(CRM, g);
  /* Hàm nền mà 62-quy-tien-mat.js gọi nhưng ca này không kiểm: tệp đính kèm, khoá quyền. */
  /* Chỉ đặt bản giả cho tên CHƯA có: đè `back` thật của khung là làm hỏng các ca bấm lui. */
  [['tdkKhoi', function () { return ''; }], ['tdkNoi', function () {}], ['tdkDs', function () { return []; }],
    ['tdkXoaHet', function () {}], ['tcKhoa', function (t) { g.frame(t, '<div>khoá</div>'); }],
    ['tcNgay', function (x) { return String(x || ''); }],
    ['tcDoi', function (t, chu) { g.frame(t, '<div>' + chu + '</div>'); }], ['tcLoi', function (t, e) { g.frame(t, '<div>lỗi ' + e + '</div>'); }], ['hoiCo', function () { return Promise.resolve(true); }]]
    .forEach(function (p) { if (typeof g[p[0]] !== 'function') g[p[0]] = p[1]; });
  vm.runInContext(QUY, g);
  vm.runInContext(doc('82-onboard.js').match(/^var OB_MAU = .*$/m)[0] + '\n' +
    ['obChip', 'obDmy', 'obSoTien', 'obTienO', 'obGanBam'].map(function (t) { return layHam(doc('82-onboard.js'), t); }).join('\n'), g);
  if (typeof g.promptSheet !== 'function') g.promptSheet = function () { return Promise.resolve(null); };
  vm.runInContext(DGTV, g);
  /* Moi man lap phieu KHAC ma 48 boc: ca nay khong nap that, chi can co ten
     de 48 boc duoc luc nap. Man that cua bao gia thi da nap o tren. */
  var boc = SOAN_DO.match(/^(\w+) = sdBoc(?:Hop)?\(/gm).map(function (x) { return x.split(' ')[0]; });
  boc.forEach(function (t) {
    if (typeof g[t] !== 'function') vm.runInContext('function ' + t + '() {}', g);
  });
  ['bgMoRong', 'tvTay', 'XK', 'rnd', 'dsTay', 'hdTay', 'hdSua', 'hdGsDong', 'hdGsKieu', 'vdTay', 'cpTay', 'kgForm', 'nccF',
    'dncForm', 'nqSuaMa', 'ctE', 'tcX', 'tq', 'tqd', 'XKT', 'XPV', 'rcvD', 'nhpD', 'mfgD', 'htF', 'htFHop', 'dhF', 'dhOv', 'kmSua']
    .forEach(function (t) { if (!(t in g)) g[t] = null; });
  vm.runInContext(SOAN_DO, g);

  var app = {
    g: g, tl: tl, mc: mc, hoi: hoi, tin: tin,
    /* Tua dong ho: chay moi hen toi han. */
    tua: async function (ms) {
      bayGio += ms;
      for (var vong = 0; vong < 20; vong++) {
        var toi = hen.filter(function (x) { return x.luc <= bayGio; });
        if (!toi.length) break;
        hen = hen.filter(function (x) { return x.luc > bayGio; });
        toi.forEach(function (x) { x.f(); });
        await nghi();
      }
    },
    el: function (id) { return tl.getElementById(id); },
    /* Go chu vao o nhu nguoi dung: doi value, ban input, su kien noi len toi document. */
    go: function (id, chu) {
      var o = typeof id === 'string' ? tl.getElementById(id) : id;
      if (!o) throw new Error('khong thay o #' + id);
      o.value = chu;
      var ev = domGia.suKien('input', {}, o);
      (ngheTL.input || []).forEach(function (f) { f(ev); });
      o.dispatchEvent(ev);
    },
    /* Bam: document bat truoc (giai doan bat), roi toi nut. */
    bam: async function (el) {
      if (typeof el === 'string') { var id = el; el = tl.getElementById(id); if (!el) throw new Error('khong thay nut #' + id); }
      var ev = domGia.suKien('click', {}, el);
      (ngheTL.click || []).forEach(function (f) { f(ev); });
      el.dispatchEvent(ev);
      await nghi();
    },
    /* Trinh duyet an tab / dong trang. */
    anTab: function () { (ngheTL['w:pagehide'] || []).forEach(function (f) { f({}); }); },
    cho: nghi,
  };
  return app;
}
async function nghi() { for (var i = 0; i < 12; i++) await Promise.resolve(); await new Promise(function (r) { setImmediate(r); }); }

async function moTrangChu(app) { await app.g.reset(app.g.scrHome); await app.cho(); }
async function moBaoGiaMoi(app) { await app.g.bgMoi(''); await app.cho(); await app.cho(); }

async function chayHet() {
  await ca('Codex #493 vong 3: phieu nap tra truoc go do, may sap nguon, mo lai tu the thi dien lai khach, so tien, nguon va GIU ma lan gui; Luu xong het ban nhap', async function () {
    var kho = khoMay();
    var a = appMoi(kho);
    await moTrangChu(a);
    await a.g.go(a.g.scrSoDuNap); await a.cho(); await a.cho();
    dung('man nap da ve', !!a.el('sdtLuuNap'));
    var maLan = a.g.sdtNap && a.g.sdtNap.ma_lan;
    dung('form co ma lan gui: ' + maLan, /^[a-z0-9-]{16,64}$/.test(String(maLan)));
    await a.bam('sdtChonKh'); await a.cho(); await a.cho();
    a.go('sdtSoTien', '50.000.000');
    await a.bam(a.tl.querySelector('[data-sdtng="tien_mat"]')); await a.cho(); await a.cho();
    await a.bam(a.tl.querySelector('[data-sdtq="TCV"]')); await a.cho(); await a.cho();
    a.go('sdtGhiChu', 'Trả trước đặt bánh cả năm');
    var oTien = a.el('sdtSoTien').value;
    await a.tua(700);
    bang('dung mot ban nhap cho phieu nap moi', cacKhoa(kho), ['vgbSoanDo:loananh@vagabond.vn:nap_tra_truoc:moi']);
    /* Sap nguon. */
    var b = appMoi(kho);
    await moTrangChu(b);
    var dong = b.el('sdThe').querySelectorAll('[data-sdmo]');
    bang('the co dung mot dong', dong.length, 1);
    dung('dong ghi ten khach: ' + dong[0].textContent, dong[0].textContent.indexOf('Mỹ Dung') >= 0);
    await b.bam(dong[0]);
    await b.cho(); await b.cho(); await b.cho();
    bang('khach, nguon, quay dien lai', [b.g.sdtNap.khach.ma, b.g.sdtNap.nguon, b.g.sdtNap.quay], ['KL040476', 'tien_mat', 'TCV']);
    bang('so tien dien lai', b.g.sdtNap.so_tien, 50000000);
    bang('o so tien dien lai dung chu luc sap nguon', b.el('sdtSoTien').value, oTien);
    bang('o ghi chu dien lai', b.el('sdtGhiChu').value, 'Trả trước đặt bánh cả năm');
    bang('giu nguyen ma lan gui', b.g.sdtNap.ma_lan, maLan);
    await b.bam('sdtLuuNap'); await b.cho(); await b.cho();
    var luu = b.mc.goi.filter(function (x) { return x.m === 'vagabond.tra_truoc_khach.tao_phieu_nap'; });
    bang('lap mot lan', luu.length, 1);
    bang('may chu nhan dung', [luu[0].a.khach, luu[0].a.so_tien, luu[0].a.nguon, luu[0].a.quay, luu[0].a.ma_lan],
      ['KL040476', 50000000, 'tien_mat', 'TCV', maLan]);
    bang('luu xong thi het ban nhap', cacKhoa(kho), []);
  });

  await ca('Codex #505 v4: chiến dịch CRM Lưu nháp xong sửa tiếp vẫn tự lưu theo mã chiến dịch; sập nguồn mở lại từ thẻ còn đủ phần sửa sau', async function () {
    var kho = khoMay();
    var canh = {};
    var a = appMoi(kho, canh);
    a.g.S.roles = ['Sales Manager'];
    await moTrangChu(a);
    a.g.go(function () { return a.g.scrCrmCd(''); });
    await a.cho(); await a.cho();
    dung('màn chiến dịch mới đã về', !!a.el('crmCdTen'));
    a.go('crmCdTen', 'Gọi khách đã ngủ');
    await a.tua(700);
    bang('bản nháp chiến dịch chưa có mã', cacKhoa(kho), ['vgbSoanDo:loananh@vagabond.vn:chien_dich:moi']);
    await a.bam(a.tl.querySelectorAll('[data-crmcdluu]')[0]);
    await a.cho(); await a.cho(); await a.cho();
    bang('lưu một lần', a.mc.goi.filter(function (x) { return x.m === 'vagabond.crm.luu_chien_dich'; }).length, 1);
    dung('lưu xong vẫn ở màn sửa', !!a.el('crmCdKb') && !a.el('crmCdKb').hasAttribute('disabled'));
    bang('không hỏi lại máy chủ sau khi lưu', a.mc.goi.filter(function (x) { return x.m === 'vagabond.crm.doc_chien_dich'; }).length, 0);
    a.go('crmCdKb', 'Kịch bản sửa sau khi lưu');
    await a.tua(700);
    bang('tự lưu lại theo mã chiến dịch vừa có', cacKhoa(kho), ['vgbSoanDo:loananh@vagabond.vn:chien_dich:CD-26-0007']);
    /* Sập nguồn: mở app mới trên cùng máy. */
    var b = appMoi(kho, canh);
    b.g.S.roles = ['Sales Manager'];
    await moTrangChu(b);
    var dong = b.el('sdThe').querySelectorAll('[data-sdmo]');
    bang('thẻ có đúng một dòng', dong.length, 1);
    await b.bam(dong[0]);
    await b.cho(); await b.cho(); await b.cho();
    bang('mở lại có phần sửa sau khi lưu', b.el('crmCdKb').value, 'Kịch bản sửa sau khi lưu');
    bang('tên vẫn đúng', b.el('crmCdTen').value, 'Gọi khách đã ngủ');
  });

  await ca('v628 Codex #527 vòng 2: kiểm quỹ gõ dở bảng đếm, chọn lý do, ghi chú; máy sập nguồn mở lại từ thẻ còn đủ, Lưu xong hết bản nháp', async function () {
    var QTM0 = { duoc_lam: 1, so_du: 10000000, nguong: 2000000, menh_gia: [500000, 200000],
      ly_do: [{ ma: 'chi_chua_nhap', ten: 'Chi chưa nhập app' }, { ma: 'chua_ro', ten: 'Chưa rõ' }], tai_khoan_nh: [] };
    var kho = khoMay();
    var a = appMoi(kho, { qtm: QTM0 });
    await moTrangChu(a);
    await a.g.go(a.g.scrQuyKiem); await a.cho(); await a.cho();
    var o500 = a.tl.querySelector('[data-qtmmg="500000"]');
    dung('màn kiểm quỹ đã về', !!o500);
    a.go(o500, '14');
    await a.bam(a.tl.querySelector('[data-qtmly="chua_ro"]')); await a.cho();
    a.go('qtmGhiChu', 'đếm hai lần vẫn thiếu');
    await a.tua(700);
    bang('đúng một bản nháp kiểm quỹ', cacKhoa(kho), ['vgbSoanDo:loananh@vagabond.vn:kiem_quy:moi']);
    /* Sập nguồn: app mới, QTM còn null như máy thật. KHÔNG đặt sẵn QTM, vì đặt sẵn
       là che đúng lỗi Codex vòng 3 (màn khoá vì chưa nạp dữ liệu quỹ). */
    var b = appMoi(kho, { qtm: QTM0 });
    await moTrangChu(b);
    bang('app mới chưa có dữ liệu quỹ', b.g.QTM, null);
    var dong = b.el('sdThe').querySelectorAll('[data-sdmo]');
    bang('thẻ có đúng một dòng', dong.length, 1);
    await b.bam(dong[0]);
    await b.cho(); await b.cho(); await b.cho();
    dung('mở lại không rơi vào màn khoá', !!b.tl.querySelector('[data-qtmmg="500000"]'));
    bang('bảng đếm điền lại', [b.g.QTM_DEM['500000'], b.tl.querySelector('[data-qtmmg="500000"]').value], ['14', '14']);
    bang('lý do điền lại', b.g.QTM_LY_DO, 'chua_ro');
    bang('ghi chú điền lại', b.el('qtmGhiChu').value, 'đếm hai lần vẫn thiếu');
    await b.bam(b.tl.querySelector('[data-qtmluu]')); await b.cho(); await b.cho();
    var luu = b.mc.goi.filter(function (x) { return x.m === 'vagabond.quy_tien_mat.kiem_quy'; });
    bang('lưu một lần đúng số', luu.map(function (x) { return [x.a.bang, x.a.ly_do, x.a.ghi_chu]; }),
      [['{"500000":"14"}', 'chua_ro', 'đếm hai lần vẫn thiếu']]);
    bang('lưu xong hết bản nháp', cacKhoa(kho), []);
    /* Màn nộp ngân hàng mở trên app vừa tải lại cũng phải tự nạp dữ liệu quỹ. */
    var c = appMoi(khoMay(), { qtm: QTM0 });
    await moTrangChu(c);
    await c.g.go(c.g.scrQuyNop); await c.cho(); await c.cho();
    dung('màn nộp ngân hàng không rơi vào màn khoá', !!c.el('qtmSoTien'));
  });

  await ca('v702 Codex #636: đánh giá thử việc chấm dở, gõ nhận xét, máy sập nguồn mở lại từ thẻ còn đủ điểm và nhận xét; Lưu nháp xong hết bản nháp', async function () {
    var TC = ['Chuyên môn, tay nghề', 'Chuyên cần, đúng giờ'];
    var DG = { ma: 'DGTV-27-01-0001', onboard: 'OB-1', trang_thai: 'Chờ đánh giá', nhan: ['Chờ đánh giá', 'y'], han: ['sap_han', 'Còn 3 ngày'], ban_luu: 2,
      nguoi_danh_gia: 'Bếp trưởng', thang_diem: { 1: 'Chưa đạt', 2: 'Cần cố gắng', 3: 'Đạt', 4: 'Tốt', 5: 'Rất tốt' }, thoi_han_chon: ['Theo Phòng Nhân sự', '12 tháng'],
      quyen: { luu: 1, gui_duyet: 1 }, ghi_nhan_thay: 1, co_email_pns: 1, email_pns: [], email_tt: '', gui_lan: 0, xem_truoc: {}, nhat_ky: [],
      phieu: { ho_ten: 'Lê Văn Mẫu', ten_bo_phan: 'Bếp bánh', ngay_bat_dau: '2026-12-01', het_thu_viec: '2027-01-31', ket_qua: '', ngay_chinh_thuc: '2027-02-01',
        luong_chinh_thuc: 7500000, thoi_han_hd: 'Theo Phòng Nhân sự', nhan_xet: '', diem: TC.map(function (t) { return { ten: t, diem: null }; }) } };
    var kho = khoMay();
    var a = appMoi(kho, { dgtv: DG });
    await moTrangChu(a);
    await a.g.go(function () { return a.g.scrDgtv('DGTV-27-01-0001'); }); await a.cho(); await a.cho();
    var c = a.tl.querySelector('[data-dgdiem="0:4"]');
    dung('màn chấm đã về', !!c);
    await a.bam(c); await a.cho();
    a.go('dg_nhan_xet', 'Làm nhanh, cẩn thận');
    await a.tua(700);
    bang('đúng một bản nháp đánh giá', cacKhoa(kho), ['vgbSoanDo:loananh@vagabond.vn:thu_viec:DGTV-27-01-0001']);
    var b = appMoi(kho, { dgtv: DG });
    await moTrangChu(b);
    var dong = b.el('sdThe').querySelectorAll('[data-sdmo]');
    bang('thẻ có đúng một dòng', dong.length, 1);
    await b.bam(dong[0]); await b.cho(); await b.cho(); await b.cho();
    bang('điểm điền lại', b.g.dgTay && b.g.dgTay.diem.map(function (x) { return x.diem; }), [4, null]);
    bang('nhận xét điền lại', b.el('dg_nhan_xet').value, 'Làm nhanh, cẩn thận');
    dung('chip 4 đang chọn', b.tl.querySelector('[data-dgdiem="0:4"]').getAttribute('aria-pressed') === 'true');
    await b.bam(b.tl.querySelector('[data-dgluu]')); await b.cho(); await b.cho();
    var luu = b.mc.goi.filter(function (x) { return x.m === 'vagabond.thu_viec.luu'; });
    bang('lưu một lần đúng điểm và nhận xét', luu.map(function (x) { var d = JSON.parse(x.a.du_lieu); return [d.diem[0].diem, d.nhan_xet, x.a.gui]; }),
      [[4, 'Làm nhanh, cẩn thận', 0]]);
    bang('lưu xong hết bản nháp', cacKhoa(kho), []);
    /* Codex #636 vòng 2: Lưu nháp xong vẫn ở màn sửa được; gõ tiếp nhận xét thì bản nháp phải
       theo dõi lại, máy sập nguồn mở lại còn phần gõ sau Lưu nháp. */
    dung('vẫn ở màn chấm sau Lưu nháp', !!b.el('dg_nhan_xet'));
    b.go('dg_nhan_xet', 'Làm nhanh, cẩn thận. Thêm sau khi lưu');
    await b.tua(700);
    bang('theo dõi lại sau Lưu nháp', cacKhoa(kho), ['vgbSoanDo:loananh@vagabond.vn:thu_viec:DGTV-27-01-0001']);
    var c2 = appMoi(kho, { dgtv: DG });
    await moTrangChu(c2);
    var dong2 = c2.el('sdThe').querySelectorAll('[data-sdmo]');
    bang('thẻ có lại một dòng', dong2.length, 1);
    await c2.bam(dong2[0]); await c2.cho(); await c2.cho(); await c2.cho();
    bang('còn phần gõ sau Lưu nháp', c2.el('dg_nhan_xet').value, 'Làm nhanh, cẩn thận. Thêm sau khi lưu');
  });

  await ca('v635 Codex #536 vòng 2: chốt số dư đầu quỹ gõ dở bảng đếm và ghi chú; máy sập nguồn mở lại từ thẻ còn đủ, Chốt xong hết bản nháp', async function () {
    var QTM0 = { duoc_lam: 1, so_du: null, moc: null, nguong: 2000000, menh_gia: [500000, 200000], ly_do: [], tai_khoan_nh: [] };
    var kho = khoMay();
    var a = appMoi(kho, { qtm: QTM0 });
    await moTrangChu(a);
    await a.g.go(a.g.scrQuyChotDau); await a.cho(); await a.cho();
    var o500 = a.tl.querySelector('[data-qtmmg="500000"]');
    dung('màn chốt đã về', !!o500);
    a.go(o500, '14');
    a.go('qtmGhiChuChot', 'đếm cùng anh Việt');
    await a.tua(700);
    bang('đúng một bản nháp chốt quỹ', cacKhoa(kho), ['vgbSoanDo:loananh@vagabond.vn:chot_dau_quy:moi']);
    /* Sập nguồn: app mới, QTM còn null như máy thật, không đặt sẵn. */
    var b = appMoi(kho, { qtm: QTM0 });
    await moTrangChu(b);
    bang('app mới chưa có dữ liệu quỹ', b.g.QTM, null);
    var dong = b.el('sdThe').querySelectorAll('[data-sdmo]');
    bang('thẻ có đúng một dòng', dong.length, 1);
    await b.bam(dong[0]);
    await b.cho(); await b.cho(); await b.cho();
    dung('mở lại đúng màn chốt', !!b.tl.querySelector('[data-qtmchotluu]'));
    bang('bảng đếm điền lại', [b.g.QTM_DEM['500000'], b.tl.querySelector('[data-qtmmg="500000"]').value], ['14', '14']);
    bang('ghi chú điền lại', b.el('qtmGhiChuChot').value, 'đếm cùng anh Việt');
    await b.bam(b.tl.querySelector('[data-qtmchotluu]')); await b.cho(); await b.cho();
    var luu = b.mc.goi.filter(function (x) { return x.m === 'vagabond.quy_tien_mat.chot_dau'; });
    bang('chốt một lần đúng bảng', luu.map(function (x) { return [x.a.bang, x.a.ghi_chu]; }), [['{"500000":"14"}', 'đếm cùng anh Việt']]);
    bang('chốt xong hết bản nháp', cacKhoa(kho), []);
  });

  await ca('Loan Anh: go bao gia moi, may sap nguon, mo lai app thi the Phieu dang soan do dua ve DUNG to dang go', async function () {
    var kho = khoMay();
    var a = appMoi(kho);
    await moTrangChu(a);
    await moBaoGiaMoi(a);
    dung('man soan bao gia da ve', !!a.el('bgf_ten'));
    a.go('bgf_ten', 'Tiệc cưới ABC 12/10');
    a.go('bgf_ten_khach', 'Công ty ABC');
    a.go('dg_0_ten_mon', 'Bánh kem 3 tầng');
    await a.tua(700);
    bang('dung mot ban nhap cho bao gia moi', cacKhoa(kho), ['vgbSoanDo:loananh@vagabond.vn:bao_gia:moi']);
    /* Sap nguon: khong bam Luu, khong roi man, bo nho trong trang mat het. */
    var b = appMoi(kho);
    await moTrangChu(b);
    var the = b.el('sdThe');
    dung('trang chu co the Phieu dang soan do', !!the);
    var dong = the.querySelectorAll('[data-sdmo]');
    bang('the co dung mot dong', dong.length, 1);
    dung('dong ghi ten bao gia dang go', dong[0].textContent.indexOf('Tiệc cưới ABC 12/10') >= 0);
    await b.bam(dong[0]);
    await b.cho(); await b.cho();
    bang('mo lai khong hoi them', b.hoi.length, 0);
    bang('tieu de dien lai', b.el('bgf_ten').value, 'Tiệc cưới ABC 12/10');
    bang('ten khach dien lai', b.el('bgf_ten_khach').value, 'Công ty ABC');
    bang('dong san pham dien lai', b.el('dg_0_ten_mon').value, 'Bánh kem 3 tầng');
    /* Bam Luu: may chu nhan dung chu da go, ban nhap bien mat. */
    await b.bam('bgLuu');
    await b.cho(); await b.cho();
    var luu = b.mc.goi.filter(function (x) { return x.m === 'vagabond.bao_gia.luu'; });
    bang('goi luu mot lan', luu.length, 1);
    var du = JSON.parse(luu[0].a.du_lieu);
    bang('may chu nhan tieu de', du.ten, 'Tiệc cưới ABC 12/10');
    bang('may chu nhan ten mon', du.dong[0].ten_mon, 'Bánh kem 3 tầng');
    bang('luu xong thi het ban nhap', cacKhoa(kho), []);
  });

  await ca('Lo bam lui khi dang go (chua het 0,6 giay): van ghi kip, mo bao gia moi thi hoi va Mo tiep dien lai', async function () {
    var kho = khoMay();
    var a = appMoi(kho, { chon: 'tiep' });
    await moTrangChu(a);
    await moBaoGiaMoi(a);
    a.go('bgf_ten', 'Sinh nhật bé Na');
    /* Khong tua dong ho: bam lui ngay sau khi go. */
    await a.bam('vgbBack');
    await a.cho();
    bang('da ve trang chu', a.g.S.stack.length, 1);
    bang('ban nhap da ghi truoc khi man bi xoa', cacKhoa(kho).length, 1);
    await moBaoGiaMoi(a);
    bang('hoi mot lan', a.hoi.length, 1);
    bang('hai lua chon', a.hoi[0].ds, ['tiep', 'moi']);
    bang('mo tiep dien lai tieu de', a.el('bgf_ten').value, 'Sinh nhật bé Na');
  });

  await ca('Nut Back cua trinh duyet (khong co cu bam nao trong trang): van ghi not truoc khi man bi xoa', async function () {
    var kho = khoMay();
    var a = appMoi(kho);
    await moTrangChu(a);
    await moBaoGiaMoi(a);
    a.go('bgf_ten', 'Vuốt lùi');
    /* back() goi thang, y nhu duong popstate: khong qua su kien click. */
    await a.g.back(); await a.cho();
    bang('da ve trang chu', a.g.S.stack.length, 1);
    var k = cacKhoa(kho);
    bang('co ban nhap', k.length, 1);
    dung('ban nhap mang chu vua go', kho.getItem(k[0]).indexOf('Vuốt lùi') >= 0);
  });

  await ca('Man tu xoa trang thai roi moi roi di (kieu bo phieu nhap): giu ban da luu, khong ghi to rong de len', async function () {
    var kho = khoMay();
    var a = appMoi(kho);
    await moTrangChu(a);
    await moBaoGiaMoi(a);
    a.go('bgf_ten', 'Đã lưu nháp');
    await a.tua(700);
    a.go('bgf_ten', 'Đã lưu nháp, gõ thêm');
    a.g.bgTay = null;
    await a.g.reset(a.g.scrHome); await a.cho();
    var k = cacKhoa(kho);
    bang('van mot ban nhap', k.length, 1);
    var rec = JSON.parse(kho.getItem(k[0]));
    dung('trang thai trong ban nhap khong rong', JSON.parse(rec.js).s !== null);
    var b = appMoi(kho);
    await moTrangChu(b);
    await b.bam(b.el('sdThe').querySelectorAll('[data-sdmo]')[0]);
    await b.cho(); await b.cho();
    dung('mo lai duoc man soan', !!b.el('bgf_ten'));
  });

  await ca('Chon Soan moi: to trang, ban cu KHONG mat, van nam tren the o trang chu', async function () {
    var kho = khoMay();
    var a = appMoi(kho, { chon: 'moi' });
    await moTrangChu(a);
    await moBaoGiaMoi(a);
    a.go('bgf_ten', 'Bản A');
    await a.tua(700);
    await a.bam('vgbBack'); await a.cho();
    await moBaoGiaMoi(a);
    bang('hoi mot lan', a.hoi.length, 1);
    bang('to moi de trong', a.el('bgf_ten').value, '');
    var k = cacKhoa(kho);
    bang('ban cu cat sang khoa rieng', k.length, 1);
    dung('khoa rieng mang dau ~', k[0].indexOf('bao_gia:moi~') > 0);
    a.go('bgf_ten', 'Bản B');
    await a.tua(700);
    bang('hai ban nhap cung ton tai', cacKhoa(kho).length, 2);
    await a.bam('vgbBack'); await a.cho();
    var the = a.el('sdThe');
    bang('the co hai dong', the.querySelectorAll('[data-sdmo]').length, 2);
    dung('co Ban A', the.textContent.indexOf('Bản A') >= 0);
    dung('co Ban B', the.textContent.indexOf('Bản B') >= 0);
  });

  await ca('Mo roi thoat khong go gi: khong de lai ban nhap rac', async function () {
    var kho = khoMay();
    var a = appMoi(kho);
    await moTrangChu(a);
    await moBaoGiaMoi(a);
    await a.tua(700);
    await a.bam('vgbBack'); await a.cho();
    a.anTab();
    bang('khong co ban nhap', cacKhoa(kho), []);
    dung('trang chu khong co the', !a.el('sdThe'));
  });

  await ca('Go roi xoa ve y nhu luc mo: ban nhap tu xoa', async function () {
    var kho = khoMay();
    var a = appMoi(kho);
    await moTrangChu(a);
    await moBaoGiaMoi(a);
    a.go('bgf_ten', 'x');
    await a.tua(700);
    bang('co ban nhap', cacKhoa(kho).length, 1);
    a.go('bgf_ten', '');
    await a.tua(700);
    bang('xoa ve nhu cu thi het ban nhap', cacKhoa(kho), []);
  });

  await ca('Luu loi (mat mang): ban nhap VAN CON, khong xoa', async function () {
    var kho = khoMay();
    var a = appMoi(kho, { luuLoi: 1 });
    await moTrangChu(a);
    await moBaoGiaMoi(a);
    a.go('bgf_ten', 'Tiệc công ty');
    a.go('bgf_ten_khach', 'Công ty X');
    a.go('dg_0_ten_mon', 'Bánh mì');
    await a.bam('bgLuu');
    await a.cho(); await a.cho();
    dung('may chu da bi goi', a.mc.goi.some(function (x) { return x.m === 'vagabond.bao_gia.luu'; }));
    bang('ban nhap con', cacKhoa(kho).length, 1);
  });

  await ca('Sua bao gia da co: ban nhap theo MA bao gia, khong lan voi bao gia moi', async function () {
    var kho = khoMay();
    var a = appMoi(kho);
    await moTrangChu(a);
    a.g.bgTay = null;
    await a.g.go(function () { return a.g.scrBgSua('BG-26-7'); }); await a.cho(); await a.cho();
    bang('doc dung bao gia cu', a.el('bgf_ten').value, 'Báo giá cũ BG-26-7');
    a.go('bgf_ten', 'Báo giá cũ BG-26-7 (sửa giá)');
    await a.tua(700);
    bang('khoa theo ma', cacKhoa(kho), ['vgbSoanDo:loananh@vagabond.vn:bao_gia:BG-26-7']);
  });

  await ca('Sang man con (chon khach) roi quay ve: khong hoi lai, go tiep van ghi vao DUNG ban do', async function () {
    var kho = khoMay();
    var a = appMoi(kho);
    await moTrangChu(a);
    await moBaoGiaMoi(a);
    a.go('bgf_ten', 'Có màn con');
    await a.tua(700);
    a.g.bgDoc();
    await a.g.go(function () { a.g.frame('Chọn khách', '<div class="card">danh sách khách</div>'); }); await a.cho();
    /* Man chon khach doi trang thai bao gia roi lui ve, y nhu bgChonKhach. */
    a.g.bgTay.khach_hang = 'KH-00012';
    await a.bam('vgbBack'); await a.cho(); await a.cho();
    bang('khong hoi', a.hoi.length, 0);
    bang('o tieu de van con', a.el('bgf_ten').value, 'Có màn con');
    dung('khach vua chon hien tren man', a.el('vgbBody').textContent.indexOf('KH-00012') >= 0);
    a.go('bgf_ten', 'Có màn con - sửa tiếp');
    await a.tua(700);
    var k = cacKhoa(kho);
    bang('van mot ban nhap', k.length, 1);
    dung('ban nhap mang chu moi', kho.getItem(k[0]).indexOf('sửa tiếp') >= 0);
  });

  await ca('Tai khoan khac tren cung may khong thay ban nhap cua Loan Anh', async function () {
    var kho = khoMay();
    var a = appMoi(kho);
    await moTrangChu(a);
    await moBaoGiaMoi(a);
    a.go('bgf_ten', 'Của Loan Anh');
    await a.tua(700);
    var b = appMoi(kho);
    b.g.S.user = 'ketoan@vagabond.vn';
    await moTrangChu(b);
    dung('khong co the', !b.el('sdThe'));
    await moBaoGiaMoi(b);
    bang('khong hoi', b.hoi.length, 0);
  });

  await ca('Ban nhap qua 14 ngay tu don, khong hien tren the', async function () {
    var kho = khoMay();
    var a = appMoi(kho);
    await moTrangChu(a);
    await moBaoGiaMoi(a);
    a.go('bgf_ten', 'Cũ lắm rồi');
    await a.tua(700);
    await a.bam('vgbBack'); await a.cho();
    dung('hom nay con the', !!a.el('sdThe'));
    await a.tua(15 * 864e5);
    await moTrangChu(a);
    dung('15 ngay sau het the', !a.el('sdThe'));
    bang('kho sach', cacKhoa(kho), []);
  });

  await ca('Hop hoan tien don da huy (hop noi, trang thai dung trong ham): sap nguon, mo lai tu the, gui duoc va het ban nhap', async function () {
    var kho = khoMay();
    var a = appMoi(kho);
    await moTrangChu(a);
    await a.g.dhMo('DH-77'); await a.cho();
    dung('hop da mo', !!a.el('dhSTK'));
    /* Chon ly do bang chip, go so tai khoan va ten chu tai khoan. */
    await a.bam(a.tl.querySelectorAll('[data-dhly]').filter(function (x) { return x.getAttribute('data-dhly') === 'Trung don'; })[0]);
    await a.cho();
    a.go('dhSTK', '0123456789');
    a.go('dhTenTK', 'NGUYEN THI HOA');
    /* Anh bang chung da tai len may chu (chi con duong dan): day la ket qua
       cua dhThemBangChung, buoc tai tep khong gia lap duoc trong node. */
    a.g.dhF.bang_chung = [{ ma: 'F-1', ten: 'chat.jpg', url: '/files/chat.jpg' }];
    a.g.dhF.ngan_hang = 'MB - Ngân hàng TMCP Quân đội';
    a.go('dhGhi', 'Khách đặt trùng');
    await a.tua(700);
    bang('mot ban nhap theo ma don', cacKhoa(kho), ['vgbSoanDo:loananh@vagabond.vn:don_huy_hoan:DH-77']);

    var b = appMoi(kho);
    await moTrangChu(b);
    var dong = b.el('sdThe').querySelectorAll('[data-sdmo]');
    bang('the co mot dong', dong.length, 1);
    await b.bam(dong[0]); await b.cho(); await b.cho();
    bang('khong hoi', b.hoi.length, 0);
    bang('so tai khoan dien lai', b.el('dhSTK').value, '0123456789');
    bang('ten chu tai khoan dien lai', b.el('dhTenTK').value, 'NGUYEN THI HOA');
    bang('ly do ghep lai vao trang thai', b.g.dhF.ly_do, 'Trung don');
    bang('ngan hang ghep lai', b.g.dhF.ngan_hang, 'MB - Ngân hàng TMCP Quân đội');
    bang('bang chung da tai len van con', b.g.dhF.bang_chung.length, 1);
    bang('so tien lay lai tu may chu', b.g.dhF.tien, 500000);
    await b.bam(b.tl.querySelectorAll('[data-dhok]')[0]); await b.cho(); await b.cho();
    var gui = b.mc.goi.filter(function (x) { return x.m === 'vagabond.don_huy.tao_hoan'; });
    bang('gui mot lan', gui.length, 1);
    bang('gui dung so tai khoan', gui[0].a.so_tk, '0123456789');
    bang('gui dung ly do', gui[0].a.ly_do, 'Trung don');
    bang('gui xong het ban nhap', cacKhoa(kho), []);
  });

  await ca('Codex #378: may chu tra can_ly_do (chua tao phieu) thi KHONG xoa nhap; tra phieu that moi xoa', async function () {
    /* Codex #378 (74dbae0b): nop_quy.tao va tao_theo_ngay tra thanh cong
       {can_ly_do: 1} truoc khi insert. Ban cu xoa nhap ngay luot goi dau.
       Tai hien truoc khi sua: sau luot 1 con 0 ban nhap. */
    var kho = khoMay();
    var a = appMoi(kho);
    await moTrangChu(a);
    var g = a.g;
    var dk = g.sdKhoa('nop_quy', '');
    g.sdDangKy('nop_quy', 'scrNopQuyTao', dk, g.S.stack[g.S.stack.length - 1], [], '', '');
    g.sdGhi(dk, { v: 1, loai: 'nop_quy', man: 'scrNopQuyTao', ma: '', args: [], luc: Date.now(), tieu_de: '', anh: 0, js: '{"s":null,"o":{"@data-mg=500000":"3"}}' });
    var kq1 = await g.api('vagabond.nop_quy.tao', { ca: ['CA-1'] });
    bang('luot 1 may chu hoi ly do', kq1.can_ly_do, 1);
    bang('luot 1: nhap van con', cacKhoa(kho).length, 1);
    bang('luot 1: van theo doi', g.SD.dk, dk);
    var kq2 = await g.api('vagabond.nop_quy.tao', { ca: ['CA-1'], ly_do_lech: 'Thiếu tiền lẻ' });
    bang('luot 2 tao phieu', kq2.ma, 'NQ-26-1');
    bang('luot 2: het nhap', cacKhoa(kho), []);
  });

  await ca('Anh chup (base64, File) khong luu vao ban nhap; mo lai bo dung phan tu anh, giu phan con lai', async function () {
    var a = appMoi(khoMay());
    var g = a.g;
    var dai = 'data:image/jpeg;base64,' + 'A'.repeat(5000);
    var dem = { n: 0 };
    var js = JSON.stringify({ s: { photos: [{ name: 'a.jpg', b64: dai }, { name: 'b.jpg', b64: dai }], anh: dai, url: '/files/x.jpg', ghi: 'giữ' }, o: {} }, g.sdLoc(dem));
    bang('dem hai anh trong mang va mot anh le', dem.n, 3);
    dung('khong con base64 trong ban nhap', js.indexOf('base64') < 0);
    var v = g.sdMoJs({ js: js });
    bang('mang anh rong', v.s.photos, []);
    dung('bo thuoc tinh anh', !('anh' in v.s));
    bang('giu duong dan tep da tai len', v.s.url, '/files/x.jpg');
    bang('giu ghi chu', v.s.ghi, 'giữ');
  });


  /* Codex #486 P1: phiếu tính giá thử (Món thử R&D) là màn lập phiếu nhưng
     bản v600 đầu chưa khai bản nháp, sập nguồn là mất hết nguyên liệu đã gõ
     (AGENTS.md: màn lập phiếu mới phải có bản nháp tự lưu). */
  await ca('Codex #486: phieu tinh gia thu R&D go do, may sap nguon, mo lai tu the thi dien lai du ten, nhom, nguyen lieu; Luu xong het ban nhap', async function () {
    var kho = khoMay();
    var a = appMoi(kho);
    await moTrangChu(a);
    await a.g.go(a.g.scrGiaVonTam); await a.cho();
    await a.bam(a.tl.querySelector('[data-gvttab="thu"]')); await a.cho();
    await a.bam('gvtThuMoi'); await a.cho(); await a.cho();
    dung('man phieu thu da ve', !!a.el('gvtpTen'));
    /* Tên không có dấu &: DOM giả không giải mã thực thể trong value=, trình duyệt thật thì có. */
    a.go('gvtpTen', 'Tart chanh dây thử');
    /* Codex #486 v7: nhóm bán chọn qua thẻ mở sheet có ô tìm (chín nhóm). */
    await a.bam(a.tl.querySelector('[data-gvtpnhom]'));
    await a.bam(a.tl.querySelector('[data-gvtpnchon="Bánh lạnh"]'));
    await a.bam(a.tl.querySelector('[data-gvtpthem]'));
    a.tl.querySelector('[data-gvtnmoiten]').value = 'Chanh dây Đà Lạt';
    a.tl.querySelector('[data-gvtnmoidvt]').value = 'Gram';
    await a.bam(a.tl.querySelector('[data-gvtnmoi]'));
    a.go(a.tl.querySelector('[data-gvtpsl="0"]'), '200');
    a.go(a.tl.querySelector('[data-gvtpgia="0"]'), '50');
    await a.tua(700);
    bang('dung mot ban nhap cho phieu thu moi', cacKhoa(kho), ['vgbSoanDo:loananh@vagabond.vn:gia_thu:moi']);
    /* Sap nguon. */
    var b = appMoi(kho);
    await moTrangChu(b);
    var dong = b.el('sdThe').querySelectorAll('[data-sdmo]');
    bang('the co dung mot dong', dong.length, 1);
    dung('dong ghi ten mon thu: ' + dong[0].textContent, dong[0].textContent.indexOf('Tart chanh dây thử') >= 0);
    await b.bam(dong[0]);
    await b.cho(); await b.cho(); await b.cho();
    bang('ten mon dien lai', b.el('gvtpTen').value, 'Tart chanh dây thử');
    bang('nhom dien lai', b.g.GVT.p.nhom, 'Bánh lạnh');
    bang('dong nguyen lieu dien lai', b.g.GVT.p.dong.map(function (d) { return [d.ten, d.dvt, String(d.so_luong), String(d.don_gia_tay)]; }),
      [['Chanh dây Đà Lạt', 'Gram', '200', '50']]);
    bang('o so luong dien lai', b.tl.querySelector('[data-gvtpsl="0"]').value, '200');
    var theNhom = b.tl.querySelector('[data-gvtpnhom]');
    dung('the nhom ban hien dung nhom sau khi tai danh sach', !!theNhom && theNhom.textContent.indexOf('Bánh lạnh') >= 0);
    dung('mo lai thi tinh thu lai o may chu', b.mc.goi.some(function (x) { return x.m === 'vagabond.gia_von_tam.tinh_thu'; }));
    await b.bam('gvtpLuu'); await b.cho(); await b.cho();
    var luu = b.mc.goi.filter(function (x) { return x.m === 'vagabond.gia_von_tam.luu_thu'; });
    bang('luu mot lan', luu.length, 1);
    var ph = JSON.parse(luu[0].a.phieu);
    bang('may chu nhan dung', [ph.ten_mon, ph.nhom, ph.dong.map(function (d) { return [d.ten, d.so_luong, d.don_gia_tay]; })],
      ['Tart chanh dây thử', 'Bánh lạnh', [['Chanh dây Đà Lạt', 200, 50]]]);
    bang('luu xong thi het ban nhap', cacKhoa(kho), []);
  });

  /* Codex #486 v11: sửa phiếu thử ĐÃ LƯU, sập nguồn, mở lại từ bản nháp thì
     vẫn còn dấu vết ai lập, ai sửa, đã sửa mấy lần (bản nháp mang theo). */
  await ca('Codex #486 v11: ban nhap cua phieu thu da luu mo lai van con dau vet ai lap, ai sua, da sua may lan', async function () {
    var canh = { dsThu: [{ name: 'GT-2610-010', ten_mon: 'Tart sửa nhiều', nhom: 'Bánh lạnh', so_ra: 1, dvt_ra: 'Cái', gia_ban_du_kien: 0, ghi_chu: '',
      dong: [{ item_code: null, ten: 'Lá vàng', dvt: 'Lá', so_luong: 1, don_gia_tay: 1000, don_gia: 1000, nguon: 'Nhập tay', thieu: 0, tay: 1, vong: 0, thanh_tien: 1000 }],
      tong_me: 1000, gia_von: 1000, thieu_so: 0, trang_thai: 'chua_gia_ban', he_so: null, he_so_muc_tieu: 5, gia_de_xuat: null,
      nguoi: 'khai@x', ten_nguoi: 'Khải', lap_luc: '2026-10-16 21:00', nguoi_sua: 'loan@x', ten_nguoi_sua: 'Loan', cap_nhat: '2026-10-17 09:30', so_lan_sua: 2 }] };
    var kho = khoMay();
    var a = appMoi(kho, canh);
    await moTrangChu(a);
    await a.g.go(a.g.scrGiaVonTam); await a.cho();
    await a.bam(a.tl.querySelector('[data-gvttab="thu"]')); await a.cho();
    await a.bam(a.tl.querySelector('[data-gvtp="GT-2610-010"]')); await a.cho();
    dung('mo phieu da luu co dau vet', !!a.tl.querySelector('[data-gvtvet]'));
    a.go('gvtpTen', 'Tart sửa nhiều lần ba');
    await a.tua(700);
    bang('mot ban nhap cho phieu da luu', cacKhoa(kho).length, 1);
    var b = appMoi(kho, canh);
    await moTrangChu(b);
    var dong = b.el('sdThe').querySelectorAll('[data-sdmo]');
    await b.bam(dong[0]);
    await b.cho(); await b.cho(); await b.cho();
    bang('ten dien lai', b.el('gvtpTen').value, 'Tart sửa nhiều lần ba');
    var vet = b.tl.querySelector('[data-gvtvet]');
    dung('mo lai tu ban nhap van co dau vet: ' + (vet ? vet.textContent : 'khong co'),
      !!vet && vet.textContent.indexOf('Sửa gần nhất: Loan 17/10 09:30') >= 0 && vet.textContent.indexOf('Đã sửa 2 lần') >= 0);
  });

  await ca('Nap CA app ghep that (app_bep.js): nap khong loi, moi man duoc boc dung ten, moi dong khai doc/dat duoc trang thai that', async function () {
    /* Bat loi khong ca nao khac bat duoc: go sai ten mot bien trong dong khai
       (vi du hsHdTu) thi luc chay sdChup nuot loi va ban nhap lang le khong
       bao gio luu. Nap ca app, xuat SD_MAN ra ngoai vo roi goi tung dong. */
    var src = fs.readFileSync(path.join(GOC, 'vagabond', 'public', 'js', 'app_bep.js'), 'utf8');
    var i = src.lastIndexOf('})();');
    var ten = SOAN_DO.match(/^(\w+) = sdBoc(?:Hop)?\(/gm).map(function (x) { return x.split(' ')[0]; });
    var xuat = '\nwindow.__sdKiem = { SD_MAN: SD_MAN, giong: {' +
      ten.map(function (t) { return t + ': ' + t + ' === SD_BOC.' + t; }).join(', ') + '},' +
      /* v642: eval trực tiếp trong vỏ app để ca kiểm đọc, đặt biến cục bộ của màn (hsGdCua...). */
      ' chay: function (c) { return eval(c); } };\n';
    src = src.slice(0, i) + xuat + src.slice(i);
    var tl = domGia.taiLieuGia();
    tl.head = tl.createElement('head'); tl.documentElement = tl.createElement('html');
    tl.addEventListener = function () {}; tl.readyState = 'complete';
    var kho = khoMay();
    var g = {
      console: { log: function () {}, warn: function () {}, error: function () {} }, document: tl,
      navigator: { userAgent: 'node' },
      location: { hostname: 'app.x', pathname: '/bep', search: '', hash: '', href: 'https://app.x/bep', replace: function () {} },
      history: { pushState: function () {}, replaceState: function () {}, back: function () {}, state: null },
      frappe: { session: { user: 'loananh@vagabond.vn' }, csrf_token: 'x' }, localStorage: kho, sessionStorage: khoMay(),
      fetch: function () { return Promise.resolve({ ok: false, status: 401, json: function () { return Promise.resolve({}); }, text: function () { return Promise.resolve(''); } }); },
      setTimeout: function () { return 0; }, clearTimeout: function () {}, setInterval: function () { return 0; }, clearInterval: function () {},
      requestAnimationFrame: function () {}, matchMedia: function () { return { matches: false, addEventListener: function () {}, addListener: function () {} }; },
      addEventListener: function () {}, removeEventListener: function () {}, getComputedStyle: function () { return {}; },
      URL: URL, URLSearchParams: URLSearchParams, Blob: Blob, Intl: Intl, TextEncoder: TextEncoder,
    };
    g.window = g; g.self = g;
    vm.createContext(g);
    vm.runInContext(src, g, { filename: 'app_bep.js' });
    var k = g.__sdKiem;
    dung('xuat duoc SD_MAN', !!k);
    var sai = [];
    Object.keys(k.giong).forEach(function (t) { if (!k.giong[t]) sai.push('ten ' + t + ' khong tro vao ban boc'); });
    Object.keys(k.SD_MAN).forEach(function (l) {
      var c = k.SD_MAN[l];
      try {
        var v = c.lay ? c.lay() : null;
        if (c.dat) c.dat(v && typeof v === 'object' ? JSON.parse(JSON.stringify(v)) : {}, []);
        if (typeof c.ghep === 'function') c.ghep({ lines: [] }, {});
        if (c.ma) c.ma(['X']);
        if (c.tieuDe) c.tieuDe({}, {});
        if (c.hop) c.hop();
      } catch (e) { sai.push(l + ': ' + e.message); }
    });
    bang('khong dong khai nao loi', sai, []);
    /* v549: them tra_truoc_erp (khoan da tra truoc khi len ERP, Codex #403). */
    /* v600 Codex #486: them gia_thu (phieu tinh gia thu R&D). */
    /* v607 Codex #493 vong 3: them phieu nap tra truoc (nap_tra_truoc). */
    /* v614 Codex #505: them chien_dich (lap chien dich CRM, 58-crm.js). */
    /* v622: them vi_tri_tuyen va ho_so_ung_vien (Tuyen dung, 60-tuyen-dung.js). */
    /* v646 Codex 549: them gom_mua (Gom yeu cau mua, 70-gom-mua.js). */
    /* v654 Codex #561: them du_chi_tay (Them, Sua du chi) va lich_chi (Lich chi hang thang), 71-du-chi.js. */
    /* v656: them de_xuat_ct (Phieu de xuat cong thuc, 72-de-xuat-cong-thuc.js). */
    /* v699: them onboard (Phieu onboard nhan vien moi, 82-onboard.js). */
    /* v702 Codex #636: them thu_viec (Phieu danh gia thu viec, 84-thu-viec.js). */
    /* v703: them yeu_cau_ns (gui yeu cau nhan su, 87-cham-cong.js). */
    /* v728 Codex #670: them sao_ke_tra_truoc (Tien khach tra truoc tu sao ke, 21-ke-toan-khac.js). */
<<<<<<< HEAD
    /* v859: them ke_hoach_mua (Ke hoach mua hang banh mua, 70-gom-mua.js muc 70b). v863: them thiet_bi, bao_tri_ghi (#804). v868: them hoan_coc (#819, 55-so-du-tra-truoc.js). v889: them ban_giao_ts, thu_ve_ts (Codex #846, 45-xuat-kho-them.js). */
    bang('du 67 loai phieu (v628: them kiem_quy, nop_ngan_hang; v635: chot_dau_quy; v646: gom_mua; v653: du_chi; v654: du_chi_tay, lich_chi; v656: de_xuat_ct; v699: onboard; v702: thu_viec; v703: yeu_cau_ns; v715: tang_qua_len_don; v728: sao_ke_tra_truoc; v732: de_xuat_mon; v794: bien_dong; v859: ke_hoach_mua; v863: thiet_bi, bao_tri_ghi; v868: hoan_coc; v889: ban_giao_ts, thu_ve_ts)', Object.keys(k.SD_MAN).length, 67);
=======
    /* v859: them ke_hoach_mua (Ke hoach mua hang banh mua, 70-gom-mua.js muc 70b). v863: them thiet_bi, bao_tri_ghi (#804). v868: them hoan_coc (#819, 55-so-du-tra-truoc.js). v890: them meta_tru_the (#850, 80-chi-phi-meta.js). */
    bang('du 66 loai phieu (v628: them kiem_quy, nop_ngan_hang; v635: chot_dau_quy; v646: gom_mua; v653: du_chi; v654: du_chi_tay, lich_chi; v656: de_xuat_ct; v699: onboard; v702: thu_viec; v703: yeu_cau_ns; v715: tang_qua_len_don; v728: sao_ke_tra_truoc; v732: de_xuat_mon; v794: bien_dong; v859: ke_hoach_mua; v863: thiet_bi, bao_tri_ghi; v868: hoan_coc; v890: meta_tru_the)', Object.keys(k.SD_MAN).length, 66);
>>>>>>> origin/claude/meta-tru-the
    /* v642 Codex #545 vong 2: ban nhap ho so hoan ung co HD phai giu ca giao dich sao ke da noi (hsGdCua),
       khong thi mo lai ban nhap roi Lap la mat chung tu ma khong ai hay. Ban nhap cu chua co o nay thi ve rong. */
    var hs = k.SD_MAN.ho_so_tt;
    k.chay("hsTaoLoai='Hoan ung HD';hsTaoNguoiUng='NCC-9';hsTaoChon={'HD-1':{con_no:5,so_tien:5}};hsGdCua={'HD-1':{ma_giao_dich:'FT2',ngay:'2026-11-01',so_tien:5,ngan_hang:'MB'}};");
    var banLuu = JSON.parse(JSON.stringify(hs.lay()));
    k.chay("hsTaoChon={};hsGdCua={};hsTaoNguoiUng='';");
    hs.dat(banLuu, []);
    bang('mo lai ban nhap: giao dich sao ke con nguyen', k.chay("JSON.stringify(hsGdCua)"), JSON.stringify({ 'HD-1': { ma_giao_dich: 'FT2', ngay: '2026-11-01', so_tien: 5, ngan_hang: 'MB' } }));
    delete banLuu.gd;
    hs.dat(banLuu, []);
    bang('ban nhap cu khong co o giao dich: ve rong', k.chay("JSON.stringify(hsGdCua)"), '{}');
  });

  console.log('ban_soan_do_533: dat ' + ket.dat + ', hong ' + ket.hong);
  if (ket.hong) { ket.loi.forEach(function (l) { console.log('  HONG ' + l); }); process.exit(1); }
}

chayHet().catch(function (e) { console.error(e); process.exit(1); });
