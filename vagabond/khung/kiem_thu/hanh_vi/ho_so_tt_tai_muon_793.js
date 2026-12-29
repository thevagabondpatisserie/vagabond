/* Ca kiểm HÀNH VI #793 P1: màn Hồ sơ thanh toán không bị lời đáp muộn vẽ đè màn mới.
 *
 * Lỗi trên v827 (tái hiện 2 lần): Kế toán > Tạo APP - Hồ sơ thanh toán > Trả trước NCC hoặc
 * Công nợ NCC > bấm Trang chủ khi còn "Đang tải hồ sơ". Trang chủ hiện, rồi lời đáp cũ về sau
 * ghi đè thành Hồ sơ thanh toán mang thanh đầu của trang chủ (mất Quay lại và Trang chủ).
 *
 * NẠP THẬT vào node với DOM giả (dom_gia.js):
 *   - TOÀN BỘ 01-khung-app.js (frame, go, back, reset, render, vgbManNay, nút Trang chủ);
 *   - TOÀN BỘ 19-ho-so-tt.js (scrHoSoTT, scrHoSoTTTao, scrHoSoTTView, scrLoChi...).
 * Máy chủ giả giữ từng lời gọi lại, ca tự quyết lúc nào trả, trả lỗi hay trả theo thứ tự đảo.
 * Hàm vẽ danh sách (hsVeDanhSach, lcVeLo...) được thay bằng bản ghi lại kết quả nào được vẽ:
 * ca kiểm điều hướng, không kiểm bố cục (bố cục có ảnh chụp trình duyệt riêng).
 * Lượt cũ mà vẫn chạy tiếp sau khi đã rời màn thì đụng hàm chưa nạp và nổ: ca đếm cả lỗi đó.
 *
 * Chạy:  node vagabond/khung/kiem_thu/hanh_vi/ho_so_tt_tai_muon_793.js
 */
'use strict';

var fs = require('fs');
var path = require('path');
var vm = require('vm');
var dg = require('./dom_gia.js');

var BEP = path.resolve(__dirname, '..', '..', '..', 'public', 'js', 'bep');
function doc(t) { return fs.readFileSync(path.join(BEP, t), 'utf8'); }
var KHUNG = doc('01-khung-app.js'), HS = doc('19-ho-so-tt.js');

var dat = 0, hong = 0, noMuon = [];
function la(nhan, duoc, mong) {
  var a = JSON.stringify(duoc), b = JSON.stringify(mong);
  if (a === b) { dat++; console.log('  DAT   ' + nhan); }
  else { hong++; console.log('  HONG  ' + nhan + '\n        duoc ' + a + '\n        mong ' + b); }
}
process.on('unhandledRejection', function (e) { noMuon.push(String(e && e.message || e)); });
async function nghi() { for (var i = 0; i < 30; i++) await new Promise(function (r) { setImmediate(r); }); }

function napApp() {
  var tl = dg.taiLieuGia();
  tl.head = new dg.ElementGia('head');
  var vgb = tl.createElement('div'); vgb.id = 'vgb'; tl.body.appendChild(vgb);
  var cho = [];   /* lời gọi máy chủ đang treo: {m, ts, tra, loi} */
  var ve = [];    /* kết quả nào đã được vẽ */
  var g = {
    console: console, JSON: JSON, Math: Math, Number: Number, String: String, Object: Object, Array: Array,
    Promise: Promise, Error: Error, RegExp: RegExp, parseFloat: parseFloat, parseInt: parseInt, isNaN: isNaN, Date: Date,
    URL: URL, URLSearchParams: URLSearchParams, encodeURIComponent: encodeURIComponent,
    document: tl, location: { hostname: 'app.vi-du.test', pathname: '/bep', search: '', hash: '', href: 'https://app.vi-du.test/bep' },
    APPNAME: 'Vagabond', history: { state: null, pushState: function () {}, replaceState: function () {}, back: function () {} },
    sessionStorage: { getItem: function () { return null; }, setItem: function () {}, removeItem: function () {} },
    localStorage: { getItem: function () { return null; }, setItem: function () {}, removeItem: function () {} },
    frappe: { session: { user: 'kt@vi-du.test' } },
    requestAnimationFrame: function (f) { f(); },
    setTimeout: function (f) { f(); return 0; }, clearTimeout: function () {},
    api: function (m, ts) {
      return new Promise(function (tra, loi) { cho.push({ m: m, ts: JSON.parse(JSON.stringify(ts || {})), tra: tra, loi: loi }); });
    },
  };
  g.window = g;
  g.addEventListener = function () {};
  vm.createContext(g);
  vm.runInContext([
    'var root = document.getElementById("vgb");',
    'function h(s) { return String(s == null ? "" : s).replace(/&/g,"&amp;").replace(/</g,"&lt;").replace(/"/g,"&quot;"); }',
    'function toast() {}', 'function sheet() {}', 'function dSkin() {}', 'function vgbCss() {}', 'function busy() {}',
    'function errMsg(e) { return (e && e.message) || ""; }',
    'function confirmSheet() { return Promise.resolve(true); }',
    'async function scrHome() { frame(APPNAME, "<div>trang chu</div>"); }',
    'async function scrKeToan() { frame("Kế toán", "<div>ke toan</div>"); }',
    'async function scrManBa() { frame("Màn thứ ba", "<div>man ba</div>"); }',
    /* Chọn bên nhận tiền (tệp khác): tra theo mã đi qua máy chủ giả như mọi lời gọi. */
    'function vgbBenDaChon() { return null; }',
    'function vgbTraBenTheoMa(loai, ma) { return api("tra_ben", { loai: loai, ma: ma }); }',
  ].join('\n'), g);
  vm.runInContext(KHUNG, g, { filename: '01-khung-app.js' });
  require('./nap_quyen_vao_that.cjs')(g);
  vm.runInContext(HS, g, { filename: '19-ho-so-tt.js' });
  /* Thay hàm vẽ bằng bản ghi lại (xem đầu tệp). */
  g.__ve = ve;
  vm.runInContext([
    'hsVeDanhSach = function (kq) { __ve.push("ds:" + kq.ma); frame("Hồ sơ thanh toán", "<div>ds " + kq.ma + "</div>"); };',
    'lcVeLo = function (lo) { __ve.push("lo:" + lo.ma); frame("Lô chi", "<div>lo</div>"); };',
  ].join('\n'), g);
  return { g: g, tl: tl, cho: cho, ve: ve };
}
function tieuDe(a) { var b = a.tl.querySelector('b'); return b ? b.textContent : ''; }
function coNut(a, id) { return !!a.tl.getElementById(id); }
function chot(a) { la('tên trang chủ đúng của khung', vm.runInContext('APPNAME', a.g), TRANG_CHU.td); return { td: tieuDe(a), quay_lai: coNut(a, 'vgbBack'), trang_chu: coNut(a, 'vgbHome') }; }
var TRANG_CHU = { td: 'The Vagabond Pâtisserie', quay_lai: false, trang_chu: false };
async function moTuKeToan(a, man) {
  await a.g.reset(a.g.scrHome); a.g.go(a.g.scrKeToan); await nghi();
  a.g.go(man); await nghi();
}
function bamTrangChu(a) { a.tl.getElementById('vgbHome').onclick(); }
function loiGoi(a, m) { return a.cho.filter(function (x) { return x.m === m; }); }

(async function () {
  console.log('#793 hành vi: Hồ sơ thanh toán, lời đáp muộn không vẽ đè màn mới');

  /* 1. Đúng lỗi anh chụp: chip Trả trước NCC, bấm Trang chủ khi đang tải, lời đáp về sau. */
  for (var loai of ['Tra truoc', 'NCC']) {
    var a = napApp();
    vm.runInContext('hsLoai = ' + JSON.stringify(loai) + ';', a.g);
    await moTuKeToan(a, a.g.scrHoSoTT);
    la(loai + ': đang tải hồ sơ', tieuDe(a), 'Hồ sơ thanh toán');
    la(loai + ': lời gọi mang đúng loại', loiGoi(a, 'vagabond.ho_so_tt.danh_sach_apptt')[0].ts.loai, loai);
    bamTrangChu(a); await nghi();
    loiGoi(a, 'vagabond.ho_so_tt.danh_sach_apptt')[0].tra({ ma: 'cu', rows: [] }); await nghi();
    la(loai + ': lời đáp muộn không đè trang chủ', chot(a), TRANG_CHU);
    la(loai + ': không vẽ kết quả cũ', a.ve, []);
  }

  /* 2. Lỗi trả muộn sau khi đã rời màn: không hiện màn lỗi của màn cũ. */
  var b = napApp();
  await moTuKeToan(b, b.g.scrHoSoTT);
  bamTrangChu(b); await nghi();
  loiGoi(b, 'vagabond.ho_so_tt.danh_sach_apptt')[0].loi(new Error('Hết giờ chờ')); await nghi();
  la('lỗi trả muộn không đè trang chủ', chot(b), TRANG_CHU);

  /* 3. Đổi lọc nhanh, lời đáp về theo thứ tự đảo: chỉ lượt mới nhất được vẽ. */
  var c = napApp();
  await moTuKeToan(c, c.g.scrHoSoTT);
  vm.runInContext('hsLoai = "Tra truoc";', c.g); c.g.go(c.g.scrHoSoTT, true); await nghi();
  vm.runInContext('hsLoai = "NCC";', c.g); c.g.go(c.g.scrHoSoTT, true); await nghi();
  var ds = loiGoi(c, 'vagabond.ho_so_tt.danh_sach_apptt');
  la('ba lượt đọc theo ba bộ lọc', ds.map(function (x) { return x.ts.loai || ''; }), ['', 'Tra truoc', 'NCC']);
  ds[2].tra({ ma: 'NCC', rows: [] }); await nghi();
  ds[0].tra({ ma: 'tat-ca', rows: [] }); await nghi();
  ds[1].tra({ ma: 'Tra truoc', rows: [] }); await nghi();
  la('chỉ vẽ lượt của bộ lọc đang chọn', c.ve, ['ds:NCC']);
  la('vẫn có Quay lại và Trang chủ', chot(c), { td: 'Hồ sơ thanh toán', quay_lai: true, trang_chu: true });

  /* 4. Chuyển sang màn thứ ba khi đang tải. */
  var d = napApp();
  await moTuKeToan(d, d.g.scrHoSoTT);
  d.g.go(d.g.scrManBa); await nghi();
  loiGoi(d, 'vagabond.ho_so_tt.danh_sach_apptt')[0].tra({ ma: 'cu', rows: [] }); await nghi();
  la('màn thứ ba giữ nguyên', chot(d), { td: 'Màn thứ ba', quay_lai: true, trang_chu: true });

  /* 5. Quay lại cùng màn: lượt cũ về muộn bị bỏ, lượt của lần quay lại được vẽ. */
  d.g.back(); await nghi();
  var ds5 = loiGoi(d, 'vagabond.ho_so_tt.danh_sach_apptt');
  la('quay lại hỏi máy chủ lần nữa', ds5.length, 2);
  ds5[1].tra({ ma: 'moi', rows: [] }); await nghi();
  la('vẽ lượt của lần quay lại', d.ve, ['ds:moi']);

  /* 6. Tạo APP - Hồ sơ thanh toán (Công nợ NCC) và hồ sơ đang mở: bấm Trang chủ khi đang tải. */
  var e = napApp();
  await moTuKeToan(e, e.g.scrHoSoTTTao);
  la('màn lập hồ sơ đang tải', tieuDe(e), 'Lập hồ sơ thanh toán');
  bamTrangChu(e); await nghi();
  loiGoi(e, 'vagabond.ho_so_tt.ds_ncc_chon')[0].tra({ ncc: [{ ncc: 'NCC-THU', lap_duoc_so: 1 }] }); await nghi();
  la('lập hồ sơ: lời đáp muộn không đè trang chủ', chot(e), TRANG_CHU);
  la('lập hồ sơ: lượt cũ dừng, không gọi tiếp máy chủ', e.cho.length, 1);

  var f = napApp();
  await moTuKeToan(f, function () { return f.g.scrHoSoTTView('APP-THU-0001'); });
  bamTrangChu(f); await nghi();
  loiGoi(f, 'vagabond.ho_so_tt.chi_tiet')[0].tra({ ho_so: { ma: 'APP-THU-0001', trang_thai: 'Nhap' } }); await nghi();
  la('hồ sơ đang mở: lời đáp muộn không đè trang chủ', chot(f), TRANG_CHU);

  /* 6b. Hoàn ứng có HĐ: đổi người ứng khi danh sách tài khoản của người cũ chưa về. Lời đáp
     muộn của người cũ không được thành danh sách tài khoản nhận tiền của người mới. */
  var u = napApp();
  vm.runInContext('hsTaoLoai = "Hoan ung HD"; hsTaoNguoiUng = "NUNG-A";', u.g);
  await moTuKeToan(u, u.g.scrHoSoTTTao);
  loiGoi(u, 'vagabond.ho_so_tt.ds_ncc_chon')[0].tra({ ncc: [] }); await nghi();
  loiGoi(u, 'vagabond.ho_so_tt.ds_nguoi_ung')[0].tra({ ncc: [] }); await nghi();
  vm.runInContext('hsTaoNguoiUng = "NUNG-B";', u.g); u.g.go(u.g.scrHoSoTTTao, true); await nghi();
  loiGoi(u, 'vagabond.ho_so_tt.ds_ncc_chon')[1].tra({ ncc: [] }); await nghi();
  var tk = loiGoi(u, 'vagabond.ho_so_tt.ds_tk_hoan_ung');
  la('hai lượt hỏi tài khoản theo hai người', tk.map(function (x) { return x.ts.nguoi; }), ['NUNG-A', 'NUNG-B']);
  tk[1].tra({ tk: [{ ma: 'TK-B' }] }); await nghi();
  tk[0].tra({ tk: [{ ma: 'TK-A' }] }); await nghi();
  la('danh sách tài khoản là của người đang chọn', vm.runInContext('[hsTkDs.tk[0].ma, hsTkHoan]', u.g), ['TK-B', 'TK-B']);

  /* 6c. Codex #797: đã có tài khoản của A, đổi sang B, rời màn khi tài khoản của B chưa về.
     Mở lại bản đang soạn phải hỏi lại tài khoản của B, không bày tài khoản A cho người B. */
  var c = napApp();
  vm.runInContext('hsTaoLoai = "Hoan ung HD"; hsTaoNguoiUng = "NUNG-A";', c.g);
  await moTuKeToan(c, c.g.scrHoSoTTTao);
  loiGoi(c, 'vagabond.ho_so_tt.ds_ncc_chon')[0].tra({ ncc: [] }); await nghi();
  loiGoi(c, 'vagabond.ho_so_tt.ds_nguoi_ung')[0].tra({ ncc: [] }); await nghi();
  loiGoi(c, 'vagabond.ho_so_tt.ds_tk_hoan_ung')[0].tra({ tk: [{ ma: 'TK-A' }] }); await nghi();
  la('đã nạp tài khoản của A', vm.runInContext('[hsTkCua, hsTkDs.tk[0].ma]', c.g), ['NUNG-A', 'TK-A']);
  vm.runInContext('hsTaoNguoiUng = "NUNG-B";', c.g); c.g.go(c.g.scrHoSoTTTao, true); await nghi();
  loiGoi(c, 'vagabond.ho_so_tt.ds_ncc_chon')[1].tra({ ncc: [] }); await nghi();
  bamTrangChu(c); await nghi();
  loiGoi(c, 'vagabond.ho_so_tt.ds_tk_hoan_ung')[1].tra({ tk: [{ ma: 'TK-B' }] }); await nghi();
  la('rời màn giữa lúc tải: chủ bộ nhớ đệm và danh sách cùng giữ người cũ', vm.runInContext('[hsTkCua, hsTkDs.tk[0].ma]', c.g), ['NUNG-A', 'TK-A']);
  c.g.go(c.g.scrHoSoTTTao); await nghi();
  var ncc3 = loiGoi(c, 'vagabond.ho_so_tt.ds_ncc_chon'); if (ncc3[2]) { ncc3[2].tra({ ncc: [] }); await nghi(); }
  var tk3 = loiGoi(c, 'vagabond.ho_so_tt.ds_tk_hoan_ung');
  la('mở lại thì hỏi lại tài khoản của B', tk3.length >= 3 ? tk3[2].ts.nguoi : null, 'NUNG-B');
  if (tk3[2]) { tk3[2].tra({ tk: [{ ma: 'TK-B' }] }); await nghi(); }
  la('bày tài khoản của B', vm.runInContext('[hsTkCua, hsTkDs.tk[0].ma]', c.g), ['NUNG-B', 'TK-B']);

  /* 7. Lô chi: chip gọi thẳng scrLoChi (không qua render), lời đáp đảo thứ tự. */
  var k = napApp();
  await moTuKeToan(k, function () { return k.g.scrLoChiXem('LC-THU-1'); });
  k.g.scrLoChiXem('LC-THU-2'); await nghi();
  var lo = loiGoi(k, 'vagabond.lo_chi.chi_tiet');
  lo[1].tra({ ma: 'LC-THU-2' }); await nghi();
  lo[0].tra({ ma: 'LC-THU-1' }); await nghi();
  la('lô: lần gọi mới nhất thắng', k.ve, ['lo:LC-THU-2']);

  /* 8. Quét MỌI màn tải của 19-ho-so-tt.js, MỌI chặng chờ máy chủ, cả trả kết quả lẫn trả lỗi:
     bấm Trang chủ ngay trước khi chặng thứ k trả lời. Lượt cũ phải dừng: không vẽ đè, không
     hỏi tiếp máy chủ, không nổ vì chạy tiếp trên màn đã rời. */
  await nghi();
  la('không lượt cũ nào chạy tiếp rồi nổ (ca 1-7)', noMuon, []);
  var TRA = { rows: [], ncc: [], tk: [], doan: 0, quyen: {}, nhan: {}, ma: 'X-THU', ban: 1, nhom: [], ten: '',
    ho_so: { ma: 'APP-THU', trang_thai: 'Nhap', loai: '' }, disabled: 0 };
  var MAN = [
    ['Hồ sơ thanh toán', '', function (g) { return g.scrHoSoTT(); }],
    ['Vì sao thiếu hoá đơn', 'hsVsDl = null; hsVsNcc = "NCC-THU";', function (g) { return g.scrViSaoThieu(); }],
    ['Lập APP Công nợ NCC', 'hsTaoLoai = "NCC"; hsTaoNcc = "NCC-THU";', function (g) { return g.scrHoSoTTTao(); }],
    ['Lập hoàn ứng có HĐ', 'hsTaoLoai = "Hoan ung HD"; hsTaoNcc = ""; hsTaoNguoiUng = "NUNG-THU";', function (g) { return g.scrHoSoTTTao(); }],
    ['Lập hoàn ứng', '', function (g) { return g.scrHoanUngTao(); }],
    ['Chi từ TK công ty', 'huCpThue = "Chi phi hop le"; huNguoi = "NCC-THU";', function (g) { return g.scrChiCongTyTao(); }],
    ['Hồ sơ đang mở', '', function (g) { return g.scrHoSoTTView('APP-THU'); }],
    ['Lô chi MB', '', function (g) { return g.scrLoChi(); }],
    ['Lập lô chi', '', function (g) { return g.scrLoChiTao(); }],
    ['Lô chi đang mở', '', function (g) { return g.scrLoChiXem('LC-THU'); }],
    ['Gửi BGĐ', '', function (g) { return g.scrLoChiBgd('LC-THU'); }],
  ];
  async function moMan(m) {
    var x = napApp();
    vm.runInContext(m[1], x.g);
    await moTuKeToan(x, function () { return m[2](x.g); });
    return x;
  }
  for (var m of MAN) {
    /* Chạy khô: trả mọi chặng để biết màn hỏi máy chủ mấy chặng. */
    var kho = await moMan(m), n = 0;
    while (n < kho.cho.length && n < 10) { kho.cho[n].tra(TRA); n++; await nghi(); }
    noMuon.length = 0;
    var soCa = 0, sai = [];
    for (var k = 0; k < n; k++) {
      for (var cach of ['tra', 'loi']) {
        var x = await moMan(m);
        for (var i = 0; i < k; i++) { x.cho[i].tra(TRA); await nghi(); }
        if (x.cho.length !== k + 1) { sai.push('chặng ' + k + ': số lời gọi ' + x.cho.length); continue; }
        bamTrangChu(x); await nghi();
        if (cach === 'tra') x.cho[k].tra(TRA); else x.cho[k].loi(new Error('Hết giờ chờ'));
        await nghi();
        var c8 = chot(x);
        soCa++;
        if (JSON.stringify(c8) !== JSON.stringify(TRANG_CHU)) sai.push('chặng ' + k + ' ' + cach + ': ' + JSON.stringify(c8));
        if (x.cho.length !== k + 1) sai.push('chặng ' + k + ' ' + cach + ': còn hỏi tiếp máy chủ');
        if (noMuon.length) { sai.push('chặng ' + k + ' ' + cach + ': nổ ' + noMuon.join('; ')); noMuon.length = 0; }
      }
    }
    la(m[0] + ': ' + n + ' chặng chờ x 2 cách trả, Trang chủ giữ nguyên (' + soCa + ' lượt)', sai, []);
  }

  await nghi();
  la('không lượt cũ nào chạy tiếp rồi nổ', noMuon, []);
  console.log('\n' + dat + ' ca dat, ' + hong + ' ca hong');
  process.exit(hong ? 1 : 0);
})().catch(function (e) { console.log('NO: ' + (e && e.stack || e)); process.exit(1); });
