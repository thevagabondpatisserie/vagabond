/* Ca kiểm HÀNH VI v1134 (anh Việt 28/12/2026): khách tự lấy qua bước phân công, đổi qua lại tự lấy và giao.
 * Nạp thật 01, 12, 15, 63 vào node với DOM giả, chỉ giả biên API. Dữ liệu giả.
 * Chạy:  node vagabond/khung/kiem_thu/hanh_vi/khach_tu_lay_1134.js
 */
'use strict';
var fs = require('fs');
var path = require('path');
var vm = require('vm');
var dg = require('./dom_gia.js');
var BEP = path.resolve(__dirname, '..', '..', '..', 'public', 'js', 'bep');
function doc(t) { return fs.readFileSync(path.join(BEP, t), 'utf8'); }
function layHam(src, ten) {
  var dau = src.search(new RegExp('\\n(async )?function ' + ten + '\\('));
  if (dau < 0) throw new Error('Khong thay ham ' + ten);
  dau += 1;
  for (var j = src.indexOf('{', dau), sau = 0; j < src.length; j++) {
    if (src[j] === '{') sau++;
    else if (src[j] === '}' && !--sau) return src.slice(dau, j + 1);
  }
}
var dat = 0, hong = 0, noMuon = [];
function la(nhan, duoc, mong) {
  var a = JSON.stringify(duoc), b = JSON.stringify(mong);
  if (a === b) { dat++; console.log('  DAT   ' + nhan); } else { hong++; console.log('  HONG  ' + nhan + '\n        duoc ' + a + '\n        mong ' + b); }
}
process.on('unhandledRejection', function (e) { noMuon.push(String(e && e.stack || e)); });
async function nghi() { for (var i = 0; i < 40; i++) await new Promise(function (r) { setImmediate(r); }); }

var TEN_NHOM = { xu: 'Cần xử lý', tra: 'Chờ trả tiền', gan: 'Cần phân công', lay: 'Khách tự lấy', dang: 'Đang giao', xong: 'Đã giao', huy: 'Đã huỷ' };
var TT = { xu: 'can_xu', tra: 'cho_tt', gan: 'cho_giao', lay: 'cho_giao', dang: 'cho_giao', xong: 'da_giao', huy: 'da_huy' };
function don(ma, nhom, vdo, them) {
  return Object.assign({ khoa: 'web:' + ma, nguon: 'web', nhan_nguon: 'Web', ma: ma, ngay: '2026-11-20', gio: '9h - 11h', khach: 'Khách ' + ma, sdt: '',
    mon: [{ ma: 'M', ten: 'Bánh A', sl: 1 }], diem: 'TCV', tu_lay: 0, dia_chi: '1 Đường Giả', tt: TT[nhom], nhom: nhom, nhan_tt: 'Chờ giao', mo: 'X', man: 'VD',
    pancake_id: ma, tien: null, ghi_chu: '', thu: 0, loi_chuc: '', sales: '', tre: 0, vdo: vdo ? Object.assign({ name: 'VD-' + ma, trang_thai: 'Chờ giao', kenh: 'Shipper nội bộ', dia_chi: '1 Đường Giả' }, vdo) : undefined }, them || {});
}
function rows() {
  var lay = { tu_lay: 1, dia_chi: '' };
  return [don('VGB2612E0001', 'gan', { kenh: 'Khách tự lấy', cach_nhan: 'Tự lấy' }, Object.assign({ don_erp: 'VGB2612E0001', con_phut: 40 }, lay)),
    don('101001', 'gan', { kenh: 'Khách tự lấy', cach_nhan: 'Tự lấy' }, lay),
    don('VGB2612E0002', 'gan', { cach_nhan: 'Giao tận nơi' }, { don_erp: 'VGB2612E0002' }), don('101002', 'gan', { cach_nhan: 'Giao tận nơi' }),
    don('VGB2612E0003', 'lay', { trang_thai: 'Chờ khách lấy', kenh: 'Khách tự lấy', cach_nhan: 'Tự lấy', diem_pickup: 'TCV' }, Object.assign({ don_erp: 'VGB2612E0003', tra_lai: 35000 }, lay))];
}
function kq(ds) {
  return { rows: ds, hom_nay: '2026-11-20', diem_cua_toi: '', cac_diem: [{ ma: 'TCV', ten: '9TCV' }, { ma: 'SALES', ten: '307/1' }], nguon: [{ k: 'web', ten: 'Web' }, { k: 'si', ten: 'Sỉ' }],
    nhom: Object.keys(TEN_NHOM).map(function (k) { return { k: k, ten: TEN_NHOM[k] }; }), an: [], diem_giao_web: '', sua_cai_dat: 0, len_don: 1 };
}

function napApp(vai, rong) {
  var tl = dg.taiLieuGia();
  tl.head = new dg.ElementGia('head');
  var vgb = tl.createElement('div'); vgb.id = 'vgb'; tl.body.appendChild(vgb);
  var a = { goi: [], sheet: [], toast: [], xac: [], dap: {}, dongY: true, ds: rows() };
  var g = {
    console: console, JSON: JSON, Math: Math, Number: Number, String: String, Object: Object, Array: Array, Promise: Promise, Error: Error, RegExp: RegExp,
    parseFloat: parseFloat, parseInt: parseInt, isNaN: isNaN, Date: Date, URL: URL, URLSearchParams: URLSearchParams, encodeURIComponent: encodeURIComponent, isFinite: isFinite,
    document: tl, location: { hostname: 'app.vi-du.test', pathname: '/bep', search: '', hash: '', href: 'https://app.vi-du.test/bep' }, navigator: {}, innerWidth: rong ? 1366 : 390,
    APPNAME: 'Vagabond', history: { state: null, pushState: function () {}, replaceState: function () {}, back: function () {} },
    sessionStorage: { getItem: function () { return null; }, setItem: function () {}, removeItem: function () {} },
    localStorage: { getItem: function () { return null; }, setItem: function () {}, removeItem: function () {} },
    frappe: { session: { user: 'toi@vi-du.test' } }, requestAnimationFrame: function (f) { f(); },
    setTimeout: function (f) { f(); return 0; }, clearTimeout: function () {}, setInterval: function () { return 0; }, clearInterval: function () {},
    hasRole: function (v) { return vai.indexOf(v) >= 0; },
    toast: function (t) { a.toast.push(String(t)); }, baoTin: function (t) { a.toast.push(String(t)); },
    sheet: function (t, ds, cur, chon) { a.sheet.push({ t: t, ds: ds, chon: chon }); },
    confirmSheet: function (t) { a.xac.push(t); return Promise.resolve(a.dongY); },
    api: function (m, ts) {
      var ten = m.split('.').slice(-2).join('.');
      a.goi.push([ten, JSON.parse(JSON.stringify(ts || {}))]);
      if (ten === 'so_don.danh_sach') return Promise.resolve(JSON.parse(JSON.stringify(kq(a.ds))));
      if (ten === 'van_don.ds_shipper') return Promise.resolve([{ user: 'giao@vi-du.test', ten: 'Người Giao' }]);
      if (ten === 'van_don.ds_diem_pickup') return Promise.resolve([{ ma: 'SALES', ngan: '307/1', nhan: 'Pickup tại 307/1' }, { ma: 'TCV', ngan: '9TCV', nhan: 'Pickup tại 9TCV' }]);
      if (ten === 'van_don.dong_bo_pancake' && a.sauDongBo) a.sauDongBo();
      return Promise.resolve(a.dap[ten] instanceof Error ? Promise.reject(a.dap[ten]) : a.dap[ten] === undefined ? (/danh_sach|chuyen_dang_chay/.test(ten) ? [] : {}) : a.dap[ten]);
    }
  };
  g.window = g; g.addEventListener = function () {};
  vm.createContext(g);
  vm.runInContext([
    'var root = document.getElementById("vgb");',
    'function h(s) { return String(s == null ? "" : s).replace(/&/g,"&amp;").replace(/</g,"&lt;").replace(/>/g,"&gt;").replace(/"/g,"&quot;"); }',
    'function dSkin() {} function vgbCss() {} function busy() {} function errMsg(e) { return (e && e.message) || ""; } function today() { return "2026-11-20"; }',
    'function isSales() { return hasRole("Sales User"); } function srchBox() { return ""; } function dateRow() { return ""; }',
    'async function scrHome() { frame(APPNAME, "<div>trang chu</div>"); }',
  ].concat(['money', 'dmy', 'anhMon', 'vgbChuan', 'vgbKhop', 'addDays'].map(function (x) { return layHam(doc('00-nen.js'), x); }))
    .concat([layHam(doc('09-tinh-tien-quay.js'), 'posChipNut'), layHam(doc('09-tinh-tien-quay.js'), 'locTim'), layHam(doc('09-tinh-tien-quay.js'), 'locHang'), layHam(doc('13-khuyen-mai.js'), 'kmHangChip')]).join('\n'), g);
  ['01-khung-app.js', '12-van-don.js', '15-khuon-danh-sach.js', '63-don-dat-truoc.js'].forEach(function (t) { vm.runInContext(doc(t), g, { filename: t }); });
  /* Màn đi tới: chỉ ghi tên và mã, có ca riêng cho từng màn. */
  vm.runInContext('var __den = []; S.user = "toi@vi-du.test";' + ['scrVdView', 'scrVdGoiXe', 'scrDonSiWebCt', 'scrVdCod', 'scrVdTuyen', 'ddeMoQr', 'scrTaoDonNgoai', 'hoanMoFormDu'].map(function (x) {
    return x + ' = function (a, b) { __den.push([' + JSON.stringify(x) + '].concat([a, b].filter(function (y) { return y !== undefined; }))); };'; }).join('') + ' var bsiMo = "";', g);
  g.hasRole = function (v) { return vai.indexOf(v) >= 0; };
  a.g = g; a.tl = tl;
  a.den = function () { var x = g.__den.slice(); g.__den.length = 0; return JSON.parse(JSON.stringify(x)); };
  a.ghi = function () { var x = a.goi.filter(function (y) { return !/danh_sach|ds_shipper|ds_diem_pickup|dau_chong_nham/.test(y[0]); }); a.goi = []; return x; };
  a.dinh = function () { return vm.runInContext('S.stack[S.stack.length - 1].name', g); };
  a.mo = async function (man) { await g.reset(g.scrHome); g.go(g[man || 'scrSoDonDatTruoc']); await nghi(); a.goi = []; };
  a.the = function (ma) { return tl.querySelectorAll('[data-sddthe]').filter(function (x) { return x.getAttribute('data-sddthe').split(':')[1] === ma; })[0]; };
  a.nut = function (ma) { return a.the(ma).querySelector('[data-sddviec]'); };
  a.bam = async function (x) { x.click(); await nghi(); };
  return a;
}

/* Sáu ô ai đang giữ đơn, đúng thứ tự màn gửi. */
function thay(o) { return JSON.stringify(Object.assign({ shipper: '', kenh: '', diem_pickup: '', trang_thai: 'Chờ giao', chuyen: '', booking_id: '' }, o)); }
function bang(a) { return a.tl.querySelectorAll('.sh').pop(); }

/* Mở bảng phân công của đơn rồi chọn một dòng theo giá trị. */
async function mo(a, ma) { a.sheet = []; await a.bam(a.nut(ma)); return a.sheet[0]; }
async function chon(a, v) { var s = a.sheet[a.sheet.length - 1], o = s.ds.filter(function (x) { return x.value === v; })[0]; if (!o) throw new Error('khong co dong ' + v); s.chon(o); await nghi(); }
function gia(s) { return s.ds.map(function (x) { return x.value; }); }
function goi(a) { return a.ghi().map(function (x) { var o = Object.assign({}, x[1]); delete o.thay; return [x[0], o]; }); }
var XEM = { doi: 1, tong_cu: 535000, tong_moi: 500000, da_tra: 535000, chenh: { loai: 'tra_du', so: 35000 }, loi: [], phien_ban: 'P1' };

(async function () {
  var a = napApp(['Sales User']), g = a.g, s;
  await a.mo();
  var L1 = 'VGB2612E0001', G1 = 'VGB2612E0002';
  la('khách hẹn tự lấy: nút việc là phân công', a.nut(L1).textContent, 'Phân công giao hàng');
  la('dòng ghi khách hẹn lấy ở đâu, giục đúng việc', [/Khách hẹn tự lấy tại 9TCV/.test(a.the(L1).textContent), /chưa gắn điểm khách lấy/.test(a.the(L1).textContent)], [true, true]);
  la('đã gắn điểm: nút Khách đã lấy, có dấu trả lại tiền', [a.nut('VGB2612E0003').textContent, /Trả lại khách 35.000 đ/.test(a.the('VGB2612E0003').textContent)], ['Khách đã lấy', true]);

  s = await mo(a, L1);
  la('điểm khách hẹn đứng đầu, rồi điểm khác, đổi sang giao, người giao, hãng xe', [gia(s).slice(0, 4), s.ds[0].label, s.ds[0].phu], [['diem:TCV', 'diem:SALES', 'doigiao', 'giao@vi-du.test'], 'Khách tự lấy tại 9TCV', 'Điểm khách đã hẹn']);
  await chon(a, 'diem:TCV');
  la('một chạm là gắn xong, không hỏi thêm', [goi(a), a.sheet.length], [[['van_don.gan_shipper', { name: 'VD-' + L1, diem: 'TCV' }]], 1]);

  /* v1357: chọn khác nơi khách hẹn thì hỏi lại. */
  await mo(a, L1); await chon(a, 'diem:SALES');
  la('chọn nơi khác: hỏi lại, nơi khách hẹn đứng đầu, chưa ghi gì', [gia(a.sheet[1]), a.sheet[1].t, goi(a)], [['dung', 'doi'], 'Đơn ghi khách lấy tại 9TCV', []]);
  await chon(a, 'dung');
  la('chọn nhầm: phân công đúng nơi khách hẹn', goi(a), [['van_don.gan_shipper', { name: 'VD-' + L1, diem: 'TCV' }]]);
  a.dap['sua_don.doi_tu_lay'] = { doi: 1, loi: [], phien_ban: 'P2', loi_nhan: 'Đã cập nhật đơn.' };
  await mo(a, L1); await chon(a, 'diem:SALES'); await chon(a, 'doi');
  la('khách đổi nơi lấy: đổi trên đơn rồi mới phân công', goi(a), [['sua_don.doi_tu_lay', { ma: L1, diem: 'SALES', xem: 1 }], ['sua_don.doi_tu_lay', { ma: L1, diem: 'SALES', xem: 0, phien_ban: 'P2' }], ['van_don.gan_shipper', { name: 'VD-' + L1, diem: 'SALES' }]]);
  a.dap['sua_don.doi_tu_lay'] = new Error('Đơn đã ghi sổ hoá đơn.'); a.toast = [];
  await mo(a, L1); await chon(a, 'diem:SALES'); await chon(a, 'doi');
  la('đơn đã khoá: vẫn phân công được, nói rõ đơn chưa đổi', [goi(a).pop(), /chưa đổi được: Đơn đã ghi sổ/.test(a.toast.join())], [['van_don.gan_shipper', { name: 'VD-' + L1, diem: 'SALES' }], true]);
  delete a.dap['sua_don.doi_tu_lay'];
  a.ds[0].vdo.lech_diem = { ma: 'SALES', don: 'Bếp Giả', gan: 'Quầy Giả' }; await a.mo();
  la('dòng đỏ khi đơn và phân công khác nơi', /Đơn ghi lấy tại Bếp Giả, đang phân công ở Quầy Giả/.test(a.the(L1).textContent), true);
  delete a.ds[0].vdo.lech_diem; await a.mo();

  await mo(a, L1); await chon(a, 'giao@vi-du.test');
  la('chọn người chở: hỏi chở đi đâu', gia(a.sheet[1]), ['diem:TCV', 'doigiao', 'gan']);
  la('chưa trả lời thì chưa ghi gì', goi(a), []);
  await chon(a, 'diem:TCV');
  la('chở ra điểm: ghi một lần cả người và điểm', goi(a), [['van_don.gan_shipper', { name: 'VD-' + L1, diem: 'TCV', shipper: 'giao@vi-du.test' }]]);
  await mo(a, L1); await chon(a, 'giao@vi-du.test'); await chon(a, 'gan');
  la('chỉ phân công: giữ nguyên đơn', goi(a), [['van_don.gan_shipper', { name: 'VD-' + L1, shipper: 'giao@vi-du.test' }]]);
  a.den(); await mo(a, L1); await chon(a, 'doigiao');
  la('khách cần giao: mở thẻ Sửa đơn chọn sẵn giao, chưa phân công', [goi(a), a.g.S.stack[a.g.S.stack.length - 1].toString().indexOf('scrTaoDonNgoai(ma, 1)') >= 0], [[], true]);
  await a.mo(); a.toast = []; await mo(a, '101001'); await chon(a, 'doigiao');
  la('đơn cũ mang dãy số: mở thẻ Sửa đơn như đơn mới', [goi(a), a.g.S.stack[a.g.S.stack.length - 1].toString().indexOf('scrTaoDonNgoai(ma, 1)') >= 0], [[], true]);

  /* Giao sang tự lấy. */
  await a.mo(); a.dap['sua_don.doi_tu_lay'] = XEM;
  s = await mo(a, G1);
  la('đơn giao: người giao đứng đầu, rồi điểm, rồi hãng xe', gia(s).slice(0, 4), ['giao@vi-du.test', 'diem:SALES', 'diem:TCV', 'app:Ahamove']);
  await chon(a, 'diem:TCV');
  la('tính tiền trước, chưa ghi', goi(a), [['sua_don.doi_tu_lay', { ma: G1, diem: 'TCV', xem: 1 }]]);
  la('nói rõ bỏ bao nhiêu, trả lại bao nhiêu', a.sheet[1].ds.map(function (x) { return [x.value, x.phu]; }), [['doi', 'Bỏ phí giao 35.000 đ, tổng còn 500.000 đ. Trả lại khách 35.000 đ.'], ['gan', 'Giữ nguyên phí giao và tổng tiền của đơn']]);
  await chon(a, 'doi');
  la('đổi đơn đúng bản đã xem rồi gắn điểm', goi(a), [['sua_don.doi_tu_lay', { ma: G1, diem: 'TCV', xem: 0, phien_ban: 'P1' }], ['van_don.gan_shipper', { name: 'VD-' + G1, diem: 'TCV' }]]);
  await mo(a, G1); await chon(a, 'diem:TCV'); a.ghi(); await chon(a, 'gan');
  la('chỉ gắn điểm: không đụng tiền', goi(a), [['van_don.gan_shipper', { name: 'VD-' + G1, diem: 'TCV' }]]);
  a.dap['sua_don.doi_tu_lay'] = new Error('Đơn đã ghi sổ hoá đơn.');
  await mo(a, G1); await chon(a, 'diem:TCV');
  la('đơn khoá: nói vì sao, vẫn gắn điểm được', a.sheet[1].ds.map(function (x) { return [x.value, x.phu]; }), [['gan', 'Chưa đổi được đơn: Đơn đã ghi sổ hoá đơn.']]);
  a.ghi(); await mo(a, G1); a.dap['sua_don.doi_tu_lay'] = XEM; await chon(a, 'diem:TCV'); a.ghi(); a.toast = [];
  a.dap['sua_don.doi_tu_lay'] = new Error('Đơn vừa được đổi ở máy khác.'); await chon(a, 'doi');
  la('đổi đơn hỏng thì không gắn điểm', [goi(a).map(function (x) { return x[0]; }), /máy khác/.test(a.toast[0])], [['sua_don.doi_tu_lay'], true]);
  a.dap['sua_don.doi_tu_lay'] = XEM; await mo(a, '101002'); await chon(a, 'diem:TCV');
  la('đơn cũ mang dãy số: tính tiền trước như đơn mới', goi(a), [['sua_don.doi_tu_lay', { ma: '101002', diem: 'TCV', xem: 1 }]]);

  g.sdd.chon = { de: 'gop', ngay: '', ds: {} };
  la('Chọn tất cả để gộp chuyến bỏ đơn hẹn tự lấy', g.sddChonDuoc(a.ds).map(function (r) { return r.ma; }), [G1, '101002']);
  g.sdd.chon = null;
  la('các bước: hẹn tự lấy đang ở bước phân công', [g.buocVanDon(a.ds[0].vdo).hienTai, g.buocVanDon(a.ds[4].vdo).hienTai], [1, 1]);

  /* Quầy: khách tới lấy khi Sales chưa kịp gắn điểm vẫn trao được bánh. */
  var q = napApp(['VGB - Quản lý cửa hàng']); await q.mo();
  la('quầy có nút Khách đã lấy, không có nút phân công', [q.nut(L1).textContent, q.nut(G1)], ['Khách đã lấy', null]);

  la('không có lời gọi nổ muộn', noMuon, []);
  console.log(dat + ' ca đạt, ' + hong + ' ca hỏng.');
  process.exit(hong ? 1 : 0);
})().catch(function (e) { console.log('NO: ' + (e && e.stack || e)); process.exit(1); });
