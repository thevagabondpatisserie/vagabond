/* v560: tem HACCP khi da tat lo (anh Viet chot 03/10/2026, viec so 1).
 * Chay THAT cac ham cua 05-san-xuat.js: man In tem va in ca nhom, khi mon
 * khong co lo. Truoc v560 hai duong nay chi bao "chua bat theo doi lo".
 * Chay: node vagabond/khung/kiem_thu/hanh_vi/tem_khong_lo_560.js
 */
'use strict';
var fs = require('fs'), path = require('path'), vm = require('vm'), assert = require('assert');
var src = fs.readFileSync(path.resolve(__dirname, '..', '..', '..', 'public', 'js', 'bep', '05-san-xuat.js'), 'utf8');
function layHam(ten) {
  var dau = src.indexOf('function ' + ten + '(');
  if (dau < 0) throw new Error('Khong thay ham ' + ten);
  if (src.slice(Math.max(0, dau - 6), dau) === 'async ') dau -= 6;
  var i = src.indexOf('{', dau), sau = 0;
  for (var j = i; j < src.length; j++) {
    if (src[j] === '{') sau++;
    else if (src[j] === '}') { sau--; if (!sau) return src.slice(dau, j + 1); }
  }
  throw new Error('Ham ' + ten + ' khong dong ngoac');
}
function moiTruong() {
  var ghi = { in: [], api: [], body: '', toast: [], lo: 0 }, els = {};
  var ctx = {
    console: console, Math: Math, Date: Date, encodeURIComponent: encodeURIComponent, parseInt: parseInt,
    h: function (s) { return String(s == null ? '' : s).replace(/</g, '&lt;'); },
    ymdOf: function () { return '2026-10-03'; }, hmOf: function () { return '09:30:00'; },
    addDays: function () { return '2026-10-05'; }, dmy: function (s) { return s; },
    mfgBqText: function () { return ''; }, busy: function () {}, toast: function (x) { ghi.toast.push(x); },
    frame: function (t, b) { ghi.body = b; els = {}; return { addEventListener: function () {}, onclick: null }; },
    document: { getElementById: function (id) { return els[id] || (els[id] = { id: id, value: '', onclick: null, textContent: '' }); } },
    inMoCuaSoNeuCan: function () { return null; }, inKho: function () { return { rong: 62 }; },
    inSanSang: function () { return true; }, confirmSheet: async function () { return true; },
    inToTuDuongDan: async function (v, t, url) { ghi.in.push(url); return 'qz'; },
    api: async function (m, p) { ghi.api.push([m, p]); return {}; },
    mfgLoadItem: async function () { return { has_batch_no: 0 }; },
    mfgBatchOf: async function () { ghi.lo++; return null; },
    mfgMakeBatch: async function () { ghi.lo++; return null; },
    mfgPrintCho: async function () { ghi.lo++; },
    errMsg: function (e) { return String(e); }, r3: function (x) { return x; }
  };
  vm.createContext(ctx);
  ['scrMfgLabel', 'mfgTemLenhUrl', 'mfgInTem', 'mfgPrint', 'mfgTemUrl', 'mfgInTemNhom'].forEach(function (t) {
    vm.runInContext(layHam(t), ctx);
  });
  vm.runInContext('var mfgL = null;', ctx);
  return { ctx: ctx, ghi: ghi, els: function () { return els; } };
}
(async function () {
  // 1. Man In tem cua lenh khong co lo: hien dong Ngay de dien tay, in theo lenh
  var m = moiTruong();
  vm.runInContext("mfgL = { batch: '', lenh: 'MFG-WO-2026-00001', item: 'TP001', name: 'Bánh Su Kem', qty: 3, meta: {} };", m.ctx);
  m.ctx.scrMfgLabel();
  assert(m.ghi.body.indexOf('Ngày:') >= 0, 'man tem phai co dong Ngay de dien tay');
  m.els().mlGo.onclick();
  assert.strictEqual(m.ghi.in.length, 1, 'phai day 1 lenh in');
  var u = m.ghi.in[0];
  assert(u.indexOf('/api/method/vagabond.tem_lenh.trang?') === 0, 'in qua trang tem theo lenh: ' + u);
  assert(u.indexOf('ma=TP001') > 0 && u.indexOf('lenh=MFG-WO-2026-00001') > 0 && u.indexOf('n=3') > 0, u);
  assert(!m.ghi.api.some(function (c) { return /Batch/.test(JSON.stringify(c)); }), 'khong dung toi Batch');
  // 2. Van con lo (ma cu chua tat): giu duong in theo lo nhu truoc
  m = moiTruong();
  vm.runInContext("mfgL = { batch: 'LO-1', lenh: '', item: 'TP001', name: 'X', qty: 1, meta: {} };", m.ctx);
  m.ctx.scrMfgLabel();
  assert(m.ghi.body.indexOf('LO-1') >= 0 && m.ghi.body.indexOf('Ngày:') < 0);
  m.els().mlOne.onclick();
  await new Promise(function (r) { setTimeout(r, 0); });
  assert(m.ghi.in[0].indexOf('/printview?doctype=Batch&name=LO-1') === 0, 'giu duong in theo lo: ' + m.ghi.in[0]);
  // 3. In ca nhom khi mon khong co lo: moi lenh mot xap, khong tao lo
  m = moiTruong();
  await m.ctx.mfgInTemNhom({ ma_mon: 'TP001', ten_mon: 'Bánh Su Kem', con: [
    { ten: 'WO-1', so_da: 4, so_can: 4 }, { ten: 'WO-2', so_da: 0, so_can: 2.5 }, { ten: 'WO-3', nhap: 1 } ] });
  assert.strictEqual(m.ghi.in.length, 2, 'lenh con nhap thi bo qua');
  assert(m.ghi.in[0].indexOf('lenh=WO-1') > 0 && m.ghi.in[0].indexOf('n=4') > 0, m.ghi.in[0]);
  assert(m.ghi.in[1].indexOf('lenh=WO-2') > 0 && m.ghi.in[1].indexOf('n=3') > 0, m.ghi.in[1]);
  assert.strictEqual(m.ghi.lo, 0, 'khong duoc tao hay doc lo');
  assert(!m.ghi.toast.some(function (t) { return /chưa bật theo dõi lô/.test(t); }));
  // 4. Codex #421: duong in ngam QZ cat moi con tem thanh mot trang rieng
  var src27 = fs.readFileSync(path.resolve(__dirname, '..', '..', '..', 'public', 'js', 'bep', '27-in-ngam.js'), 'utf8');
  var dau = src27.indexOf('async function inToTuDuongDan(');
  var i0 = src27.indexOf('{', dau), sau = 0, het = -1;
  for (var j = i0; j < src27.length; j++) { if (src27[j] === '{') sau++; else if (src27[j] === '}') { sau--; if (!sau) { het = j + 1; break; } } }
  function chayQz(kho) {
    var trang = [], cat = [];
    var c = { console: console, Number: Number, window: { open: function () {} }, toast: function () {},
      IN_QZ: { tuyen: { dpi: 203 } }, inChonMay: function () { return 'Xprinter'; },
      inKho: function () { return kho; }, inCauHinh: function (m, r, cao) { return { cao: cao }; },
      inChupRaster: async function (a, b, c2, d, catTheo) { cat.push(catTheo || ''); return catTheo ? ['t1', 't2', 't3'] : 'mot-dai'; },
      qz: { print: async function (cfg, xap) { trang.push({ cao: cfg.cao, n: xap.length }); } } };
    vm.createContext(c); vm.runInContext(src27.slice(dau, het), c);
    return c.inToTuDuongDan('tem', 'Tem HACCP', '/api/method/vagabond.tem_lenh.trang?ma=TP001&n=3&trigger_print=1', 62, null)
      .then(function () { return { trang: trang, cat: cat }; });
  }
  var q = await chayQz({ rong: 62, cao: 45 });
  assert.strictEqual(q.cat[0], '.tem', 'phai cat theo the .tem');
  assert.strictEqual(q.trang[0].n, 3, '3 tem phai la 3 trang QZ, duoc ' + q.trang[0].n);
  assert.strictEqual(q.trang[0].cao, 45, 'moi trang cao dung con tem');
  q = await chayQz({ rong: 80, cuon: 1 });
  assert.strictEqual(q.trang[0].n, 1, 'giay cuon giu mot dai');
  assert.strictEqual(q.trang[0].cao, 0);
  // 5. v930 Codex #914: lenh da hoan tat luc 08:00, han 4 gio, in luc 10:00 thi man xem
  //    truoc ghi NSX 08:00, HSD 12:00 va dong bao quan cua nguon moi (cung du_lieu_trang
  //    cua trang in), khong tinh tu luc in, khong doc o cu.
  m = moiTruong();
  function hai(n) { return (n < 10 ? '0' : '') + n; }
  m.ctx.ymdOf = function (d) { return d.getFullYear() + '-' + hai(d.getMonth() + 1) + '-' + hai(d.getDate()); };
  m.ctx.hmOf = function (d) { return hai(d.getHours()) + ':' + hai(d.getMinutes()) + ':00'; };
  m.ctx.mfgBqText = function () { return 'BẢO QUẢN TỦ MÁT 2 - 4°C'; };
  m.ctx.S = { stack: [] };
  var traLoi = { luc: '2026-10-03 08:00:00', bao_quan: 'BẢO QUẢN TỦ MÁT 8 - 12°C' };
  m.ctx.api = async function (mm, p) { m.ghi.api.push([mm, p]); return mm === 'vagabond.tem_lenh.xem_tem' ? traLoi : {}; };
  function hoi() { return m.ghi.api.filter(function (c) { return c[0] === 'vagabond.tem_lenh.xem_tem'; }).map(function (c) { return c[1]; }); }
  vm.runInContext("mfgL = { batch: '', lenh: 'WO-9', item: 'TP001', name: 'Bánh', qty: 1, meta: { custom_han_dung_gio: 4, custom_dieu_kien_bao_quan: 'Chill' } };", m.ctx);
  m.ctx.S.stack.push(m.ctx.scrMfgLabel);
  m.ctx.scrMfgLabel();
  assert.deepStrictEqual(JSON.parse(JSON.stringify(hoi())), [{ ma: 'TP001', lenh: 'WO-9', truoc: 0 }], 'hoi dung lenh, khong phai in truoc');
  await new Promise(function (r) { setTimeout(r, 0); });
  assert(m.ghi.body.indexOf('<b>NSX</b> 2026-10-03 08:00') >= 0, 'NSX theo gio lenh xong: ' + m.ghi.body);
  assert(m.ghi.body.indexOf('<b>HSD</b> 2026-10-03 12:00') >= 0, 'HSD = gio lenh xong + 4 gio: ' + m.ghi.body);
  assert(m.ghi.body.indexOf('TỦ MÁT 8 - 12°C') >= 0 && m.ghi.body.indexOf('2 - 4°C') < 0, 'bao quan cung nguon trang in: ' + m.ghi.body);
  assert.strictEqual(hoi().length, 1, 've lai khong hoi lan hai');
  // 5b. In truoc phan con lai cua lenh (pre): bao may chu truoc=1, link in cung truoc=1
  m.ghi.api = []; m.ghi.in = [];
  vm.runInContext("mfgL = { batch: '', lenh: 'WO-7', item: 'TP001', name: 'Bánh', qty: 2, meta: {}, pre: 1 };", m.ctx);
  m.ctx.scrMfgLabel();
  assert.strictEqual(hoi()[0].truoc, 1, 'in truoc thi bao truoc=1');
  await new Promise(function (r) { setTimeout(r, 0); });
  m.els().mlGo.onclick();
  assert(m.ghi.in[0].indexOf('lenh=WO-7') > 0 && m.ghi.in[0].indexOf('truoc=1') > 0, 'link in truoc: ' + m.ghi.in[0]);
  // 5c. Lenh da xong (khong pre): link in khong co truoc
  m.ghi.in = [];
  vm.runInContext("mfgL = { batch: '', lenh: 'WO-6', item: 'TP001', name: 'Bánh', qty: 2, meta: {} };", m.ctx);
  m.ctx.scrMfgLabel();
  m.els().mlGo.onclick();
  assert(m.ghi.in[0].indexOf('truoc=') < 0, m.ghi.in[0]);
  // 5d. Tra loi muon khi da roi man tem: khong ve de man khac
  m.ctx.S.stack = [function khac() {}];
  vm.runInContext("mfgL = { batch: '', lenh: 'WO-8', item: 'TP001', name: 'Bánh', qty: 1, meta: {} };", m.ctx);
  var L8 = vm.runInContext('mfgL', m.ctx);
  m.ctx.scrMfgLabel(); m.ghi.body = 'MAN KHAC';
  await new Promise(function (r) { setTimeout(r, 0); });
  assert.strictEqual(m.ghi.body, 'MAN KHAC', 'tra loi muon khong ve de man khac');
  assert.strictEqual(L8.xem.luc, '2026-10-03 08:00:00');
  // 5e. Tem theo lo cu: khong hoi (in qua Batch)
  m.ghi.api = [];
  vm.runInContext("mfgL = { batch: 'LO-2', lenh: '', item: 'TP001', name: 'X', qty: 1, meta: {} };", m.ctx);
  m.ctx.scrMfgLabel();
  assert.strictEqual(hoi().length, 0, 'tem lo khong hoi xem_tem');
  console.log('PASS 5 ca tem khong lo: man tem dong Ngay, giu duong co lo, in ca nhom theo lenh, QZ moi tem mot trang, gio tem theo lenh xong');
})().catch(function (e) { console.error(e); process.exitCode = 1; });
