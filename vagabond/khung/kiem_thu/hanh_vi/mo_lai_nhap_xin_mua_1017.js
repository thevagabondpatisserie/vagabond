/* v1021 hành vi: mở lại bản nháp Yêu cầu mua hàng đã lưu từ trước khi gom mã (Codex PR 993).
 * Chạy thật khung app, màn tạo phiếu (04) và bản soạn dở (48); máy chủ là bảng giả.
 * Chạy: node vagabond/khung/kiem_thu/hanh_vi/mo_lai_nhap_xin_mua_1017.js */
'use strict';
const fs = require('fs'), path = require('path'), vm = require('vm'), assert = require('assert');
const dom = require('./dom_gia.js');
const doc = n => fs.readFileSync(path.resolve(__dirname, '../../../public/js/bep', n), 'utf8');
const ITEM = [{ name: 'CHUNG', item_name: 'Kem sữa', stock_uom: 'ML' }, { name: 'HX', item_name: 'Kem hãng X', stock_uom: 'ML', vgb_ma_chung: 'CHUNG' },
  { name: 'HY', item_name: 'Kem hãng Y', stock_uom: 'ML', vgb_ma_chung: 'CHUNG' }, { name: 'DUONG', item_name: 'Đường', stock_uom: 'Gram' }];
const UOM = [['CHUNG', 'Hộp', 1000], ['HX', 'Hộp', 1000], ['HY', 'Hộp', 500], ['DUONG', 'Kg', 1000]];
const nghi = async () => { for (let i = 0; i < 6; i++) await new Promise(r => setImmediate(r)); };
const mon = (ma, qty, uom, cf) => ({ item_code: ma, item_name: ma, qty, uom, stock_uom: ma === 'DUONG' ? 'Gram' : 'ML', cf, uoms: [{ uom, cf }], time: '08:00', note: '', ton: 0 });

async function app(buoc, items, hong) {
  const kho = new Map(), tl = dom.taiLieuGia(), goi = [];
  const vgb = tl.createElement('div'); vgb.id = 'vgb'; tl.body.appendChild(vgb);
  tl.addEventListener = () => 0; tl.createEvent = () => ({ initEvent(t) { this.type = t; } });
  const g = { console, JSON, Math, Number, String, Object, Array, Promise, Error, RegExp, Date, WeakMap, parseFloat, parseInt, isNaN, document: tl,
    frappe: { session: { user: 'thu@vi.du' } }, location: { href: 'https://app.x/bep', pathname: '/bep', hostname: 'app.x', search: '', hash: '', replace() {} },
    history: { pushState() {}, replaceState() {}, back() {} }, requestAnimationFrame: f => f(), setTimeout: () => 0, clearTimeout: () => 0,
    localStorage: { get length() { return kho.size; }, key: i => Array.from(kho.keys())[i] || null, getItem: k => (kho.has(k) ? kho.get(k) : null), setItem: (k, v) => kho.set(k, String(v)), removeItem: k => kho.delete(k) } };
  g.window = g; g.addEventListener = () => 0;
  vm.createContext(g); require('./loc_gon_that.js')(g);
  g.__api = async (m, a) => { goi.push({ m, a }); if (m === 'frappe.client.insert') { if (hong.mua && a.doc.material_request_type === 'Purchase') throw new Error('mất mạng'); return { name: 'YC-THU' }; } if (m === 'frappe.client.get') return { name: a.name }; if (m === 'vagabond.don_vi_mua.goi_y') return { mon: hong.goi_y || {} }; return {}; };
  g.__ds = async (dt, a) => {
    if (hong.v) throw new Error('mất mạng');
    const f = a.filters, co = v => (f.name || f.parent || f.item_code)[1].indexOf(v) >= 0;
    if (dt === 'Bin') return [];
    if (dt === 'Item' && !f.name) return ITEM.filter(x => x.vgb_ma_chung);
    if (dt === 'Item') return ITEM.filter(x => co(x.name) && (!f.vgb_ma_chung || x.vgb_ma_chung)).map(x => Object.assign({}, x));
    if (dt === 'UOM Conversion Detail') return UOM.filter(x => co(x[0])).map(x => ({ parent: x[0], uom: x[1], conversion_factor: x[2] }));
    return [];
  };
  vm.runInContext(`var root = document.getElementById("vgb"), __tin = [];
    function h(s) { return String(s == null ? "" : s).replace(/&/g,"&amp;").replace(/</g,"&lt;").replace(/"/g,"&quot;"); }
    function toast(s) { __tin.push(String(s)); } function busy() {} function dSkin() {} function vgbCss() {} function num(x) { return String(x); }
    function hm(t) { return String(t || "").slice(0, 5); } function dmy(x) { return String(x); } function today() { return "2026-12-24"; } function addDays(x) { return x; }
    function errMsg(e) { return String((e && e.message) || e); } function api(m, a) { return __api(m, a); } function getList(d, a) { return __ds(d, a); }
    function shortWh(x) { return x || ""; } function shortDep(x) { return x || ""; } function hcLaCan() { return false; } function laKhoCuaToi() { return false; } function hqLaHop() { return false; }
    function vgbGomNhom() {} function scrDoc() {} function scrMRList() { frame("Danh sách", ""); } var COMPANY = "Công ty thử"; async function scrHome() { frame(APPNAME, ""); }`, g);
  vm.runInContext(doc('01-khung-app.js'), g);
  vm.runInContext('S.user = "thu@vi.du"; S.me = {}; S.wh = [];', g);
  vm.runInContext(doc('04-tao-phieu.js'), g);
  const SD = doc('48-ban-soan-do.js');
  SD.match(/^(\w+) = sdBoc(?:Hop)?\(/gm).map(x => x.split(' ')[0]).forEach(t => { if (typeof g[t] !== 'function') vm.runInContext('function ' + t + '() {}', g); });
  vm.runInContext(SD, g);
  const k = 'vgbSoanDo:thu@vi.du:phieu_kho:Purchase';
  kho.set(k, JSON.stringify({ v: 1, loai: 'phieu_kho', man: buoc, ma: 'Purchase', luc: 1, js: JSON.stringify({ s: { type: 'Purchase', schedule_date: '2026-12-25', set_warehouse: 'K', note: '', items }, o: {} }) }));
  await g.reset(g.scrHome); await nghi();
  g.sdMoLai(k); await nghi(); await nghi();
  return { g, tl, goi, nhap: () => { const r = JSON.parse(kho.get(k) || 'null'); return r && JSON.parse(r.js).s.items.map(x => x.item_code); }, ds: () => vm.runInContext('S.draft.items', g).map(x => [x.item_code, x.qty, x.uom]), coNut: id => !!tl.getElementById(id),
    chu: () => tl.getElementById('vgbBody').innerHTML, bam: async id => { const el = tl.getElementById(id); assert(el, 'thiếu nút ' + id); await el.onclick({ target: el }); await nghi(); },
    luu: () => goi.filter(x => x.m === 'frappe.client.insert').map(x => Array.from(x.a.doc.items, i => [i.item_code, i.qty, i.uom])) };
}

/* v1143: ca khác mượn nguyên bộ nạp màn này. */
module.exports = { app, mon, nghi };
if (require.main === module) (async () => {
  let a = await app('scrStep3', [mon('HX', 3, 'Hộp', 1000), mon('DUONG', 2, 'Kg', 1000)], {});
  assert.deepEqual(a.ds().sort(), [['CHUNG', 3, 'Hộp'], ['DUONG', 2, 'Kg']], 'mở lại ở bước 3: đổi ngay trên màn');
  assert(a.chu().indexOf('HX') < 0 && a.chu().indexOf('CHUNG') > 0, 'màn vẽ lại, không còn mã theo hãng');
  await a.bam('s3next');
  await a.bam('s4send');
  assert.deepEqual(a.luu().map(x => x.sort()), [[['CHUNG', 3, 'Hộp'], ['DUONG', 2, 'Kg']]], 'gửi đúng mã chung');

  a = await app('scrStep4', [mon('HY', 3, 'Hộp', 500)], {});
  assert(a.coNut('s4send'), 'mở lại đúng bước 4');
  await a.bam('s4send');
  assert.deepEqual(a.luu(), [], 'đơn vị khác cỡ: chưa gửi');
  assert(a.coNut('s3next'), 'đưa về danh sách để gõ lại');
  assert.deepEqual(a.ds(), [['CHUNG', 0, 'Hộp']]);
  assert(/trước ghi Hộp, gõ lại số lượng/.test(a.chu()));
  await a.bam('s3next');
  assert(a.coNut('s3next'), 'chưa gõ số thì không sang bước 4');

  /* Codex vòng 2 #993: số lượng đã xoá là "chưa nhập", đổi mã không được tự thành 1. */
  a = await app('scrStep3', [mon('HX', 0, 'Hộp', 1000)], {});
  assert.deepEqual(a.ds(), [['CHUNG', 0, 'Hộp']], 'số chưa nhập giữ nguyên là chưa nhập');
  await a.bam('s3next');
  assert(a.coNut('s3next'), 'chưa nhập số thì vẫn bị giữ lại');
  a = await app('scrStep3', [mon('HX', 0, 'Hộp', 1000), mon('CHUNG', 3, 'Hộp', 1000)], {});
  assert.deepEqual(a.ds(), [['CHUNG', 0, 'Hộp']], 'gộp với dòng chưa nhập số thì gõ lại, không lẳng lặng lấy 3');
  await a.bam('s3next');
  assert(a.coNut('s3next'), 'gộp dở cũng bị giữ lại');
  a = await app('scrStep3', [mon('CHUNG', 3, 'Hộp', 1000), mon('HX', 0, 'Hộp', 1000)], {});
  assert.deepEqual(a.ds(), [['CHUNG', 0, 'Hộp']], 'đổi thứ tự dòng cũng vậy');

  const hong = { v: 1 };
  a = await app('scrStep3', [mon('HX', 3, 'Hộp', 1000)], hong);
  assert.deepEqual(a.ds(), [['HX', 3, 'Hộp']], 'mất mạng: phiếu đang soạn giữ nguyên');
  hong.v = 0;
  await a.bam('s3next');
  assert.deepEqual(a.ds(), [['CHUNG', 3, 'Hộp']], 'có mạng lại: soát ở nút Tiếp tục');
  /* Codex #997 v1035: tách phiếu xin chuyển rồi phiếu mua hỏng thì bản soạn dở trên máy còn đúng phần mua. */
  const tach = async (n, h) => {
    const x = await app('scrStep4', [mon('CHUNG', 3, 'Hộp', 1000), mon('DUONG', 2, 'Kg', 1000)], h);
    x.g.hoiChuyenKho = async d => (d.items.length < 2 ? {} : { kho: 'KB', du: d.items.slice(0, n), dong: d.items.slice(0, n) });
    await x.bam('s4send');
    return x;
  };
  const loi = { mua: 1 };
  a = await tach(1, loi);
  assert.equal(a.luu().length, 2, 'đã gửi phiếu chuyển rồi mới thử phiếu mua');
  assert.deepEqual(a.nhap(), ['DUONG'], 'phiếu mua hỏng: tắt trang mở lại vẫn còn phần chưa mua, không còn món đã xin chuyển');
  loi.mua = 0;
  await a.bam('s4send');
  assert.equal(a.nhap(), null, 'phiếu mua lưu xong thì hết nháp');
  a = await tach(2, {});
  assert.deepEqual([a.luu().length, a.nhap()], [1, null], 'chuyển hết thì hết nháp');

  console.log('mo_lai_nhap_xin_mua_1017: đạt');
})().catch(e => { console.error(e); process.exit(1); });
