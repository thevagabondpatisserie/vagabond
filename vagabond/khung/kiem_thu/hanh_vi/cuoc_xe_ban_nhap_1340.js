/* v1360 (Codex #1421): màn Ghi cuốc xe tự giữ phiếu đang nhập khi trang bị tải lại.
 * Chạy THẬT khung app (01), khối ghi cuốc (12) và bản soạn dở (48). "Tải lại trang" = app mới tinh trên cùng kho máy.
 * Chạy:  node vagabond/khung/kiem_thu/hanh_vi/cuoc_xe_ban_nhap_1340.js
 */
'use strict';
const fs = require('fs'), path = require('path'), vm = require('vm'), assert = require('assert'), dom = require('./dom_gia.js');
const BEP = path.resolve(__dirname, '../../../public/js/bep'), doc = n => fs.readFileSync(path.join(BEP, n), 'utf8');
const KHUNG = doc('01-khung-app.js'), NEN = doc('00-nen.js'), VD = doc('12-van-don.js'), SOAN = doc('48-ban-soan-do.js');
function layHam(src, ten) {
  const dau = src.search(new RegExp('(?:async )?function ' + ten + '\\('));
  if (dau < 0) throw new Error('Không thấy hàm ' + ten);
  for (let j = src.indexOf('{', dau), sau = 0; j < src.length; j++) { if (src[j] === '{') sau++; else if (src[j] === '}' && !--sau) return src.slice(dau, j + 1); }
}
const i0 = VD.indexOf('/* ---------- Ghi cuốc xe đặt ở app của hãng'), i1 = VD.indexOf('/* Mot o, hai viec khac nhau: AI CHO', i0);
assert(i0 > 0 && i1 > i0);
const MA = ['h', 'num', 'money'].map(t => layHam(NEN, t)).join('\n') + VD.match(/var VD_PHU_NGOAI = .*/)[0] + ['vdCxDiem', 'vdLaBookApp', 'vdDiemNgan', 'vdGoiThay'].map(t => layHam(VD, t)).join('\n') + VD.slice(i0, i1);
function khoMay() {
  const m = new Map();
  return { _m: m, get length() { return m.size; }, key: i => Array.from(m.keys())[i] || null, getItem: k => (m.has(k) ? m.get(k) : null), setItem: (k, v) => m.set(k, String(v)), removeItem: k => m.delete(k) };
}
async function nghi() { for (let i = 0; i < 20; i++) await Promise.resolve(); await new Promise(r => setImmediate(r)); }
const don = i => ({ name: 'VD-' + i, ma: 'D' + i, khach: 'Khách Mẫu ' + i, dia_chi: i + ' Đường Giả', gio: '', ai: '', khoa: 0, km: 0, thay: { shipper: 'k' + i } });
function appMoi(kho, may) {
  const tl = dom.taiLieuGia(), nghe = {}, goi = [], hoi = [];
  let hen = [], so = 0, gio = 1790000000000;
  tl.addEventListener = (l, f) => (nghe[l] = nghe[l] || []).push(f);
  const vgb = tl.createElement('div'); vgb.id = 'vgb'; tl.body.appendChild(vgb);
  const g = { console, JSON, Math, Number, String, Object, Array, Promise, Error, RegExp, parseFloat, parseInt, isNaN,
    Date: (function () { function D(x) { return x === undefined ? new Date(gio) : new Date(x); } D.now = () => gio; return D; })(),
    document: tl, frappe: { session: { user: 'sales@vi.du' } }, location: { href: 'https://app.x/bep', pathname: '/bep', hostname: 'app.x', search: '', hash: '', replace() {} },
    history: { pushState() {}, replaceState() {}, back() {} }, requestAnimationFrame: f => f(),
    setTimeout: (f, ms) => { hen.push({ id: ++so, f, luc: gio + (ms || 0) }); return so; }, clearTimeout: id => { hen = hen.filter(x => x.id !== id); } };
  g.window = g; g.localStorage = kho; g.addEventListener = () => {};
  vm.createContext(g); require('./loc_gon_that.js')(g);
  Object.assign(g, {
    root: vgb, toast() {}, busy() {}, baoTin(s) { hoi.push('tin:' + s); }, dSkin() {}, vgbCss() {}, errMsg: e => e.message, isSales: () => true,
    confirmSheet: (t, n) => { hoi.push(n); return Promise.resolve(may.dongY !== false); }, hoiChon: t => { hoi.push(t); return Promise.resolve(may.chon || 'tiep'); },
    sheet: (t, ds, c, cb) => cb(ds.find(x => x.value === 'VD-2')), vgbGomNhom() {}, hqLaHop: () => false, oTep: o => '<i data-tep="' + o.url + '"></i>', rndXemAnh() {}, vtDiem: [],
    vdUpload: () => Promise.resolve('/private/files/cuoc.jpg'), vdChupAnh: cb => cb('BLOB'), vdHoiXungDot: () => Promise.resolve(true), vdApp: () => null,
    api: async (m, a) => {
      goi.push({ m, a });
      if (/\.mo$/.test(m) && may.matMang) throw new Error('mất mạng');
      if (/\.mo$/.test(m)) return { dau: may.dau, don: [don(1), don(2)], diem: [], kenh: 'BE', goi_tu_app: 0, cuoc: null, phi_cu: 0, diem_lay: '' };
      if (/\.doc$/.test(m)) return { hang: 'BE', ma: 'GIA9', ma_giam: '', giam: null, tra: 88000, da_huy: 0, diem_lay: '', diem: [] };
      if (/doc_link$/.test(m)) return may.link;
      if (/\.luu$/.test(m)) return may.tra.shift() || { ok: 1, so_don: 2, don: [] };
      return {};
    } });
  vm.runInContext('async function scrHome() { frame(APPNAME, "<div></div>"); } function scrVdView() { frame("Chi tiết", "<div></div>"); } function scrVdGoiXe() {}', g);
  vm.runInContext(KHUNG, g); vm.runInContext('S.user = "sales@vi.du"; S.roles = ["Sales User"];', g); vm.runInContext(MA, g);
  SOAN.match(/^(\w+) = sdBoc(?:Hop)?\(/gm).map(x => x.split(' ')[0]).forEach(t => { if (typeof g[t] !== 'function') vm.runInContext('function ' + t + '() {}', g); });
  vm.runInContext(SOAN, g);
  const ban = async (l, el) => { const ev = dom.suKien(l, {}, el); (nghe[l] || []).forEach(f => f(ev)); el.dispatchEvent(ev); await nghi(); };
  return { g, tl, goi, hoi, o: id => tl.getElementById(id).value,
    bam: async sel => { const e = tl.querySelector(sel); assert(e, 'thiếu ' + sel); await ban('click', e); await nghi(); },
    go: async (id, v) => { const e = tl.getElementById(id); e.value = v; await ban('input', e); },
    tua: async ms => { gio += ms; const toi = hen.filter(x => x.luc <= gio); hen = hen.filter(x => x.luc > gio); toi.forEach(x => x.f()); await nghi(); },
    mo: async (n) => { await g.reset(g.scrHome); await nghi(); g.go(() => g.scrVdCuoc(n || 'VD-1', 'BE')); await nghi(); await nghi(); },
    luu: async () => { await tl.getElementById('cxLuu').onclick(); await nghi(); },
    don: () => tl.querySelectorAll('[data-cxdon]').map(x => x.getAttribute('data-cxdon')),
    ghi: () => goi.filter(x => /\.luu$/.test(x.m)).map(x => ({ du: JSON.parse(x.a.du), thay: JSON.parse(x.a.thay) })) };
}
const nhap = k => Array.from(k._m.keys()).filter(x => x.indexOf('vgbSoanDo:') === 0);
let hong = 0, dat = 0;
async function ca(ten, f) { try { await f(); dat++; console.log('  DAT   ' + ten); } catch (e) { hong++; console.log('  HONG  ' + ten + '\n        ' + e.message); } }
async function soan(kho, may) {
  const a = appMoi(kho, may); await a.mo();
  await a.bam('[data-cxchup]'); await a.bam('[data-cxthem]'); await a.go('cxTra', '91000'); await a.go('cxMaGiam', 'TEST5'); await a.tua(700);
  return a;
}
(async function () {
  await ca('tải lại trang giữa chừng: hỏi rồi điền lại đủ ảnh, mã, cước, đơn đi chung; lưu vẫn mang dấu lúc mở ban đầu', async () => {
    const kho = khoMay(), may = { dau: 'CU', tra: [] }; await soan(kho, may);
    assert.strictEqual(nhap(kho).length, 1);
    may.dau = 'MOI'; const b = appMoi(kho, may); await b.mo();
    assert(/đang soạn dở/.test(b.hoi[0]), 'phải hỏi mở tiếp');
    assert.deepStrictEqual([b.o('cxMa'), b.o('cxTra'), b.o('cxMaGiam')], ['GIA9', '91000', 'TEST5']);
    assert.deepStrictEqual(Array.from(b.don()), ['VD-1', 'VD-2']); assert(b.tl.querySelector('[data-tep="/private/files/cuoc.jpg"]'), 'mất ảnh');
    await b.luu(); const x = b.ghi()[0];
    assert.strictEqual(x.du.dau, 'CU'); assert.deepStrictEqual(x.du.anh, ['/private/files/cuoc.jpg']); assert.deepStrictEqual(Object.keys(x.thay).sort(), ['VD-1', 'VD-2']);
    assert.strictEqual(nhap(kho).length, 0, 'lưu xong phải bỏ bản nháp');
  });
  await ca('máy chủ hỏi lại mà chưa đồng ý: bản nháp còn nguyên', async () => {
    const kho = khoMay(), may = { dau: 'CU', dongY: false, tra: [{ hoi: [{ k: 'doi:1', cau: 'Cuốc vừa có người sửa' }] }] }, a = await soan(kho, may);
    await a.luu(); await a.tua(700); assert.strictEqual(a.ghi().length, 1); assert.strictEqual(nhap(kho).length, 1);
  });
  await ca('chọn soạn mới: đọc số từ máy chủ, không lẫn phiếu cũ; rời màn rồi vào lại cùng phiên cũng được hỏi', async () => {
    const kho = khoMay(), may = { dau: 'CU', tra: [] }, a = await soan(kho, may);
    may.chon = 'moi'; may.dau = 'MOI'; await a.mo();
    assert(a.hoi.some(x => /đang soạn dở/.test(x))); assert.deepStrictEqual([a.o('cxMa'), a.o('cxTra')], ['', '']);
    assert.deepStrictEqual(Array.from(a.don()), ['VD-1']); assert.strictEqual(nhap(kho).length, 1, 'bản cũ cất riêng, không mất');
    await a.go('cxTra', '5'); may.dongY = true; await a.luu(); assert.strictEqual(a.ghi()[0].du.dau, 'MOI');
  });
  await ca('mở ra xem rồi thôi: không để lại bản nháp', async () => {
    const kho = khoMay(), a = appMoi(kho, { dau: 'CU', tra: [] }); await a.mo(); await a.tua(700); assert.strictEqual(nhap(kho).length, 0);
  });
  await ca('mở từ mục Phiếu đang soạn dở trên trang chủ: vào đúng đơn, đủ số', async () => {
    const kho = khoMay(), may = { dau: 'CU', tra: [] }; await soan(kho, may);
    const b = appMoi(kho, may); await b.g.reset(b.g.scrHome); await nghi(); b.g.sdMoLai(nhap(kho)[0]); await nghi(); await nghi();
    assert.deepStrictEqual([b.o('cxTra'), b.hoi.length], ['91000', 0]);
  });
  await ca('v1362 chuyển link dán nhầm sang đúng đơn: đơn cũ không còn bản nháp, đơn đúng giữ được link khi trang bị tải lại', async () => {
    const L = 'https://gia.greensm.com/b', may = { dau: 'CU', tra: [], link: { link: L, hang: 'GreenSM', ma: '', trung: [], cuoc: { hang: 'GreenSM', ma: 'GIA22', ma_giam: '', giam: null, tra: 29000, da_huy: 0, diem_lay: '', diem: [{ dia_chi: '2 Đường Giả', km: 3, don: ['VD-2'] }], lac: ['VD-2'] } } };
    const kho = khoMay(), a = appMoi(kho, may); await a.mo(); await a.go('cxLink', L); await a.tl.getElementById('cxLink').onchange(); await nghi(); await a.tua(700);
    assert.strictEqual(nhap(kho).length, 1); await a.bam('[data-cxchuyen]'); await nghi();
    assert.deepStrictEqual([a.o('cxLink'), a.o('cxMa')], [L, 'GIA22']); assert.strictEqual(nhap(kho).filter(x => /VD-1/.test(x)).length, 0, 'đơn cũ còn bản nháp');
    assert.strictEqual(nhap(kho).filter(x => /VD-2/.test(x)).length, 1, 'chưa gõ gì thêm cũng phải giữ nháp');
    const t = appMoi(kho, may); await t.mo('VD-2'); assert.deepStrictEqual([t.o('cxLink'), t.o('cxMa')], [L, 'GIA22'], 'tải lại trang ngay sau khi chuyển');
    await a.go('cxMaGiam', 'T1'); await a.tua(700); assert(/VD-2/.test(nhap(kho)[0])); assert.strictEqual(nhap(kho).length, 1);
    await a.luu(); assert.deepStrictEqual(a.ghi()[0].du.don, [{ name: 'VD-2', km: 3 }]); assert.strictEqual(nhap(kho).length, 0);
  });
  await ca('v1362 mất mạng lúc mở đơn đích rồi tải lại trang: bản nháp đơn gửi còn, chuyển lại được', async () => {
    const L = 'https://gia.greensm.com/b', may = { dau: 'CU', tra: [], link: { link: L, hang: 'GreenSM', ma: '', trung: [], cuoc: { hang: 'GreenSM', ma: 'GIA22', ma_giam: '', giam: null, tra: 29000, da_huy: 0, diem_lay: '', diem: [{ dia_chi: '2 Đường Giả', km: 3, don: ['VD-2'] }], lac: ['VD-2'] } } };
    const kho = khoMay(), a = appMoi(kho, may); await a.mo(); await a.go('cxLink', L); await a.tl.getElementById('cxLink').onchange(); await nghi();
    may.matMang = 1; await a.bam('[data-cxchuyen]'); await nghi(); assert.strictEqual(nhap(kho).filter(x => /VD-1/.test(x)).length, 1, 'mất bản nháp đơn gửi');
    may.matMang = 0; const b = appMoi(kho, may); await b.mo('VD-1'); await b.bam('[data-cxchuyen]'); await nghi();
    assert.deepStrictEqual([b.o('cxLink'), b.o('cxMa')], [L, 'GIA22']); assert.deepStrictEqual(nhap(kho).map(x => /VD-2/.test(x)), [true]);
  });
  console.log('\n' + dat + ' ca đạt, ' + hong + ' ca hỏng.'); process.exit(hong ? 1 : 0);
})();
