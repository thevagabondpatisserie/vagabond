/* Ca kiểm HÀNH VI v1201 (Codex #1213): vào app, chạm vào một màn bất kỳ (chưa hề mở Madeleine) thì chuông tin khách bắt đầu nghe.
 * Nạp THẬT cả ba tệp 66, 77, 97, bắn sự kiện click vào tài liệu để chính các listener của app mở loa và bắt đầu hỏi; không gọi
 * thẳng hàm nào của phần chuông. AudioContext giả khoá tới khi có cú chạm, đếm nốt đã phát. In số nốt ra stdout dạng JSON.
 * Chạy: node vagabond/khung/kiem_thu/hanh_vi/chuong_tin_1201.js */
'use strict';
var fs = require('fs'), path = require('path'), vm = require('vm'), dg = require('./dom_gia.js');
var BEP = path.resolve(__dirname, '..', '..', '..', 'public', 'js', 'bep');

/* Mã như máy chủ phát: mốc mili giây rồi phần ngẫu nhiên. */
function ma(n) { return (1790000000000 + n * 1000) + '-' + (n * 7919 % 4096).toString(16); }

function may(mau, khoChung) {
  var tl = dg.taiLieuGia(), nghe = [], hen = [], so = 0, gio = 1790000000000, m = { not: 0, hoi: 0, quyen: false, tra: { n: '1', k: ma(0), kr: '' } };
  if (!tl.head) tl.head = tl.createElement('head');
  tl.hidden = false;
  tl.addEventListener = function (l, f) { nghe.push([l, f]); };
  tl.removeEventListener = function (l, f) { nghe = nghe.filter(function (x) { return x[0] !== l || x[1] !== f; }); };
  var kho = khoChung || (mau ? { vgb_tin_mau_bao: mau } : {}), trongCham = false;
  function nut() { return { gain: { value: 0, setValueAtTime: function () {}, linearRampToValueAtTime: function () {}, exponentialRampToValueAtTime: function () {} }, connect: function () {} }; }
  function Loa() { this.state = trongCham ? 'running' : 'suspended'; this.currentTime = 0; this.destination = {}; }
  Loa.prototype = { createGain: nut, createOscillator: function () { return { frequency: {}, connect: function () {}, start: function () { m.not++; }, stop: function () {} }; },
    resume: function () { if (trongCham) this.state = 'running'; return Promise.resolve(); }, decodeAudioData: function () { return Promise.resolve({}); } };
  function D(x) { return x === undefined ? new Date(gio) : new Date(x); }
  D.now = function () { return gio; }; D.UTC = Date.UTC;
  var g = { console: console, document: tl, Date: D, S: { user: 'sales@mau.vn', me: {}, stack: [] }, AudioContext: Loa, atob: atob, navigator: {},
    localStorage: { getItem: function (k) { return k in kho ? kho[k] : null; }, setItem: function (k, v) { kho[k] = String(v); }, removeItem: function (k) { delete kho[k]; } },
    sessionStorage: { getItem: function () { return null; }, setItem: function () {}, removeItem: function () {} },
    setTimeout: function (f, ms) { hen.push({ id: ++so, f: f, luc: gio + (ms || 0) }); return so; }, clearTimeout: function (id) { hen = hen.filter(function (x) { return x.id !== id; }); },
    setInterval: function () { return 0; }, clearInterval: function () {}, tcCo: function (k) { return k === 'HTK' && m.quyen; }, h: String,
    api: function (t) { if (/hop_thu_khach\.nhip$/.test(t)) { m.hoi++; var tl2 = Object.assign({}, m.tra); return m.giu ? new Promise(function (r) { m.tha = function () { r(tl2); }; m.giu = false; }) : Promise.resolve(tl2); } return Promise.resolve({}); } };
  g.window = g; g.addEventListener = function () {};
  vm.createContext(g);
  ['66-goi-mon-tai-ban.js', '77-chuong-mau.js', '97-hop-thu.js'].forEach(function (t) { vm.runInContext(fs.readFileSync(path.join(BEP, t), 'utf8'), g, { filename: t }); });
  async function nghi() { for (var i = 0; i < 8; i++) await new Promise(function (r) { setImmediate(r); }); }
  m.cham = async function () { trongCham = true; nghe.slice().forEach(function (x) { if (x[0] === 'click') x[1]({ type: 'click', target: tl.body }); }); trongCham = false; await nghi(); };
  m.tua = async function (giay) {
    for (var i = 0; i < giay; i++) { gio += 1000; var d = hen.filter(function (x) { return x.luc <= gio; }); hen = hen.filter(function (x) { return x.luc > gio; }); d.forEach(function (x) { x.f(); }); await nghi(); }
  };
  /* Khung Madeleine đang mở: htkHen là cửa màn thật dùng, làm nhịp hỏi 3 giây. */
  m.moMadeleine = function () { g.htkHen({ isConnected: true }, 15000, function () { return Promise.resolve(); }); };
  return m;
}

(async function () {
  var R = {}, m = may();
  await m.tua(30); R.chua_cham = [m.hoi, m.not];
  await m.cham(); await m.tua(30); R.cham_chua_co_quyen = [m.hoi, m.not];
  m.quyen = true; await m.cham(); await m.tua(5); R.cham_co_quyen = [m.hoi, m.not];
  m.tra.k = ma(1); await m.tua(20); R.khach_nhan = m.not > 0;
  var n = m.not; await m.cham(); await m.tua(30); R.cham_nua_khong_keu_lai = m.not - n;
  var t = may('tat'); t.quyen = true; await t.cham(); t.tra.k = ma(1); await t.tua(30); R.da_tat = [t.hoi, t.not];
  /* Codex #1213: hai tab chung một máy, tab Madeleine hỏi mỗi 3 giây, tab màn khác khoảng 15 giây. Cùng một tin thì chỉ một tab kêu. */
  var chung = {}, a = may('', chung), b = may('', chung);
  a.quyen = b.quyen = true; a.moMadeleine(); await a.cham(); await b.cham();
  async function hai(giay) { for (var i = 0; i < giay; i++) { await a.tua(1); await b.tua(1); } }
  async function dem(giay) { var x = a.not, y = b.not; await hai(giay); return [a.not > x, b.not > y]; }
  await hai(5); a.tra.k = b.tra.k = ma(1); R.hai_tab_mot_tin = await dem(40);
  a.tra.k = b.tra.k = ma(2); await hai(3); var d2 = a.not + b.not; a.tra.k = b.tra.k = ma(3); await hai(40); R.hai_tab_nhan_don = a.not + b.not - d2;
  a.tra.k = b.tra.k = ma(4); R.hai_tab_tin_sau = await dem(40);
  /* Lời đáp cũ của b tới sau khi a đã báo tin mới hơn. a chưa từng thấy mã 5, nên nhớ danh sách mã đã báo cũng không đủ. */
  a.tra.k = b.tra.k = ma(4); await hai(20); b.tra.k = ma(5); b.giu = true; b.tha = null;
  for (var i = 0; i < 40 && !b.tha; i++) await hai(1);
  a.tra.k = b.tra.k = ma(6); var x6 = a.not; await hai(15); R.dap_muon_a_keu = a.not > x6;
  var y6 = b.not; b.tha(); await hai(40); R.dap_muon_b_keu = b.not - y6;
  a.tra.k = b.tra.k = ma(7); R.sau_dap_muon = await dem(40);
  console.log(JSON.stringify(R));
})().catch(function (e) { console.error(e); process.exitCode = 1; });
