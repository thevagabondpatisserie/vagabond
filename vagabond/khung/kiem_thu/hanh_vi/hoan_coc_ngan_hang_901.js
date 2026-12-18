/* v901: ô chọn ngân hàng trên form Hoàn cọc cho khách. Chạy THẬT scrHoanCoc (55-so-du-tra-truoc.js),
   dùng hàm sheet() lấy từ 00-nen.js để onPick nhận đúng dạng thật ({value,label}), bấm chọn một ngân hàng,
   rồi bấm Gửi: tên ngân hàng gửi lên máy chủ phải là chuỗi, chữ trên nút không được là "[object Object]".
   Dùng bởi thu_hoan_coc_851.py. Đối số: đường dẫn 00-nen.js, 55-so-du-tra-truoc.js. Dữ liệu giả. */
'use strict';
var vm = require('vm'), fs = require('fs');
var NEN = fs.readFileSync(process.argv[2], 'utf8'), TEP = fs.readFileSync(process.argv[3], 'utf8');

/* Cắt riêng hàm sheet(...) khỏi 00-nen.js: tới dòng "function " kế tiếp ở đầu dòng. */
var i0 = NEN.indexOf('\nfunction sheet(');
if (i0 < 0) throw new Error('không thấy function sheet trong 00-nen.js');
var i1 = NEN.indexOf('\nfunction ', i0 + 5);
var SHEET = NEN.slice(i0, i1 < 0 ? NEN.length : i1);

function el(id) {
  return { id: id, value: '', onclick: null, style: {}, dataset: {}, children: [], innerHTML: '', className: '',
    getAttribute: function () { return null; }, setAttribute: function () {}, addEventListener: function () {},
    querySelector: function () { return null; }, querySelectorAll: function () { return []; },
    appendChild: function (c) { this.children.push(c); return c; }, remove: function () {}, focus: function () {} };
}
var ids = {}, man = [], goiApi = [], toasts = [], hop = [];
var lstEl = null;
var doc = {
  getElementById: function (k) { return ids[k] || null; },
  querySelectorAll: function () { return []; },
  createElement: function () {
    var e = el('');
    e.querySelector = function (s) {
      if (s === '.shl') { lstEl = lstEl || el('shl'); return lstEl; }
      if (s === '.x') return el('x');
      return null;
    };
    return e;
  },
  body: el('body')
};
var c = {
  document: doc, console: console, Promise: Promise, Number: Number, String: String, Object: Object, Math: Math, JSON: JSON,
  hcForm: null,
  frame: function (t, b) {
    man.push(b); ids = {};
    ['hcNh', 'hcGui', 'hcDienGiai', 'hcSoTk', 'hcTenTk'].forEach(function (k) { if (b.indexOf('id="' + k + '"') >= 0 || k === 'hcGui') ids[k] = el(k); });
    if (ids.hcSoTk) ids.hcSoTk.value = '0123456789';
    if (ids.hcTenTk) ids.hcTenTk.value = 'NGUYEN VAN THU';
  },
  go: function (fn) { return fn(); },
  vgbManNay: function () { return function () { return true; }; },
  api: function (m, a) {
    goiApi.push([m, a]);
    if (m === 'vagabond.hoan_coc.mo_form') return Promise.resolve({ ten: 'Khách thử', toi_da: 1000000, ly_do: [{ ma: 'tra_du', nhan: 'Đã trả đủ', giai_thich: 'x' }] });
    if (m === 'vagabond.hoan_coc.cac_ngan_hang') return Promise.resolve(['ACB - Ngân hàng thử A', 'TCB - Ngân hàng thử B']);
    if (m === 'vagabond.hoan_coc.tao') return Promise.resolve({ name: 'HC-THU-0001' });
    return Promise.reject(new Error('api lạ ' + m));
  },
  h: function (s) { return String(s == null ? '' : s); },
  money: function (n) { return String(n); }, errMsg: function (e) { return String(e && e.message); },
  baoTin: function (m, t) { toasts.push(t + ': ' + m); }, toast: function (m) { toasts.push(m); },
  busy: function () {}, xacNhan: function () { return Promise.resolve(true); },
  sdtMaLan: function () { return 'lan-thu'; }, kmHangChip: function (s) { return s; }, posChipNut: function () { return ''; },
  vgbKhop: function () { return true; }, scanBarcode: function () { return Promise.resolve(null); },
  scrSoDuTraTruoc: function () {}, scrPhieuHoanCoc: function () {}
};
vm.createContext(c);
vm.runInContext(TEP + '\n' + SHEET + '\n;this.__scr = scrHoanCoc; this.__set = function (v) { hcForm = v; }; this.__get = function () { return hcForm; };', c);
function cho() { return new Promise(function (r) { setImmediate(r); }); }

(async function () {
  var kq = {};
  c.__set({ khach: { ma: 'KH-THU', ten: 'Khách thử' }, ly_do: 'tra_du', so_tk: '0123456789', ten_tk: 'NGUYEN VAN THU' });
  await c.__scr(); await cho();
  await ids.hcNh.onclick(); await cho();
  /* Bấm dòng thứ hai trong hộp (dòng "TCB ..."), đúng đường bấm thật lst.onclick -> onPick(items[i]). */
  lstEl.onclick({ target: { closest: function () { return { dataset: { i: '1' } }; } } });
  await cho(); await cho();
  var f = c.__get();
  kq.loai = typeof f.ngan_hang;
  kq.ngan_hang = f.ngan_hang;
  var cuoi = man[man.length - 1] || '';
  kq.co_object = cuoi.indexOf('[object Object]') >= 0;
  kq.nut_dung = cuoi.indexOf('TCB - Ngân hàng thử B (bấm để đổi)') >= 0;
  await ids.hcGui.onclick(); await cho();
  var tao = goiApi.filter(function (x) { return x[0] === 'vagabond.hoan_coc.tao'; })[0];
  kq.gui_ngan_hang = tao ? tao[1].ngan_hang : null;
  kq.toasts = toasts;
  process.stdout.write(JSON.stringify(kq));
})().catch(function (e) { process.stdout.write(JSON.stringify({ loi: String(e && e.stack || e) })); });
