/* v1307: Đề xuất món mới nhiều size. Chạy NGUYÊN app_bep.js, bấm và gõ như người dùng, chỉ
 * thay máy chủ. Dữ liệu giả. Chạy: node vagabond/khung/kiem_thu/hanh_vi/mon_nhieu_size_1293.js */
'use strict';
const fs = require('fs'), path = require('path'), vm = require('vm'), assert = require('assert');
const dom = require('./dom_gia.js');
const APP = process.env.NGUON_APP || path.resolve(__dirname, '../../../public/js/app_bep.js');
{
  const qsa = dom.ElementGia.prototype.querySelectorAll;
  dom.ElementGia.prototype.querySelectorAll = function (q) {
    try { return qsa.call(this, q); } catch (e) { if (/khong hieu/.test(e.message)) return []; throw e; }
  };
  dom.ElementGia.prototype.scrollIntoView = function () {};
}
async function nghi() { for (let i = 0; i < 80; i++) await Promise.resolve(); await new Promise(r => setImmediate(r)); }
let src = fs.readFileSync(APP, 'utf8');
const k = src.lastIndexOf('\n})();');
src = src.slice(0, k) + '\nwindow.__k = { chay: function (c) { return eval(c); } };' + src.slice(k);
const KICH = new vm.Script(src, { filename: 'app_bep.js' });
const KHUON = { loai: [{ k: 'cm', ten: 'Đường kính', dv: 'cm', ngan: '%d cm', tu: 4, den: 60 }], chu: [{ k: 'chu:lon', ngan: 'Size lớn' }], toi_da: 12 };
const GY = { mon: [{ ten: 'Bánh Ổ Mẫu', anh: '', giong: 1, sizes: [{ k: 'cm:12', ngan: '12 cm', gia: 400000 }, { k: 'cm:16', ngan: '16 cm', gia: 600000 }] }], so_mon: 1,
  size: [{ k: 'cm:12' }, { k: 'cm:14' }, { k: 'cm:16' }], gia_size: { 'cm:12': { gia: 400000, mon: [] }, 'cm:16': { gia: 600000, mon: [] } }, da_co: {}, nhom_goi_y: [], trung: [], thanh_phan: ['kem tươi'], nhac: [] };

function appMoi(tra) {
  const tl = dom.taiLieuGia();
  tl.readyState = 'loading'; tl.head = tl.createElement('head'); tl.documentElement = tl.createElement('html');
  const vgb = tl.createElement('div'); vgb.id = 'vgb'; tl.body.appendChild(vgb);
  const kho = () => { const x = {}; return { getItem: a => (a in x ? x[a] : null), setItem: (a, v) => { x[a] = String(v); }, removeItem: a => { delete x[a]; }, key: i => Object.keys(x)[i] || null, get length() { return Object.keys(x).length; } }; };
  const hen = new Map(); let so = 0;
  const g = {
    console: { log() {}, warn() {}, error() {}, info() {} }, document: tl, navigator: { userAgent: 'node', onLine: true },
    location: { href: 'https://app.x/bep', pathname: '/bep', hostname: 'app.x', search: '', hash: '', origin: 'https://app.x', replace() {}, reload() {} },
    history: { pushState() {}, replaceState() {}, back() {}, state: null }, frappe: { session: { user: 'thu@vagabond.invalid' }, csrf_token: 'x' },
    localStorage: kho(), sessionStorage: kho(), fetch: () => new Promise(() => {}),
    setTimeout: (f, ms) => { hen.set(++so, { f, ms }); return so; }, clearTimeout: i => { hen.delete(i); },
    setInterval: () => 0, clearInterval() {}, requestAnimationFrame: f => f(),
    matchMedia: () => ({ matches: false, addEventListener() {}, addListener() {} }), addEventListener() {}, removeEventListener() {},
    getComputedStyle: () => ({}), URL, URLSearchParams, Blob, Intl, TextEncoder, TextDecoder
  };
  g.window = g; g.self = g; g.__bao = []; g.__dongY = true; const goi = [];
  g.__api = (m, a) => {
    const v = m.replace('vagabond.', ''); goi.push({ v, a: JSON.parse(JSON.stringify(a || {})) });
    return v in tra ? Promise.resolve().then(() => tra[v](a)) : Promise.resolve({});
  };
  vm.createContext(g); KICH.runInContext(g);
  g.__k.chay('rawCall = function (m, a) { return window.__api(m, a); }; S.user = "thu@vagabond.invalid"; S.roles = [];' +
    'toast = function (c) { window.__bao.push(String(c)); }; baoTin = function (c) { window.__bao.push("HỘP " + c); }; busy = function () {};' +
    'confirmSheet = function (t, m) { window.__bao.push("HỎI " + t + "|" + m); return Promise.resolve(window.__dongY); };');
  const tim = q => { const el = tl.body.querySelector(q); assert(el, 'không thấy ' + q); return el; };
  return {
    g, goi, bao: g.__bao, tim, co: q => !!tl.body.querySelector(q), chay: c => g.__k.chay(c), lan: v => goi.filter(x => x.v === v).map(x => x.a),
    bam: async q => { const el = tim(q); let n = el; while (n && !n.onclick) n = n.parentNode; assert(n, 'không ai nghe ' + q); await n.onclick.call(n, dom.suKien('click', {}, el)); await nghi(); },
    go: async (q, v) => { const el = tim(q); el.value = v; let n = el; while (n && !n.oninput) n = n.parentNode; assert(n, 'không ai nghe ' + q); n.oninput(dom.suKien('input', {}, el)); await nghi(); },
    cho: async () => { for (const [i, x] of [...hen]) if (x.ms === 350) { hen.delete(i); x.f(); } await nghi(); }
  };
}
const size = m => JSON.parse(JSON.stringify(m.chay('DXM.f.cac_size'))).map(x => [x.k, x.gia_ban]);
const CAI = () => ({ nhom: ['Bánh Ổ'], la_duyet: 1, size: KHUON });

async function moi(gy) {
  const m = appMoi({ 'de_xuat_mon.cai_dat': CAI, 'de_xuat_mon.goi_y': gy || (() => GY), 'de_xuat_mon.gui': () => ({ name: 'DXM-1', cac_size: [], quyen: {} }), 'de_xuat_mon.danh_sach': () => ({ ds: [], dem_tt: {}, dem_nhom: {} }) });
  m.chay('dxmMoi()'); await nghi();
  await m.go('#dxmTen', 'Bánh Ổ Dâu');
  m.chay('DXM.f.nhom = "Bánh Ổ"; scrDxmPhieu("")'); await m.cho();
  return m;
}

(async function () {
  /* 1. Chọn hai size lộn thứ tự, ghi một giá, lấy giá gợi ý cho size còn lại, gửi. */
  let m = await moi();
  assert(!m.co('#dxmQc') && !m.co('#dxmGiaO') && !m.co('#dxmTp') && !m.co('#dxmMoTa'), 'không còn ô gõ tự do cho size, thành phần, mô tả');
  await m.bam('[data-dxmsize="cm:16"]'); await m.bam('[data-dxmsize="cm:12"]');
  assert.deepStrictEqual(size(m), [['cm:12', ''], ['cm:16', '']]);
  await m.bam('#dxmGui');
  assert.strictEqual(m.lan('de_xuat_mon.gui').length, 0, 'thiếu giá không gửi');
  assert(m.bao.some(x => /^12 cm: Ghi giá/.test(x)));
  await m.go('[data-dxmgia="cm:12"]', '420000');
  await m.bam('[data-dxmdung="cm:16"]');
  await m.bam('[data-dxmtp="kem tươi"]');
  await m.bam('#dxmGui');
  let d = JSON.parse(m.lan('de_xuat_mon.gui')[0].du_lieu);
  assert.deepStrictEqual(d.cac_size, [{ k: 'cm:12', gia_ban: 420000 }, { k: 'cm:16', gia_ban: 600000 }]);
  assert.deepStrictEqual([d.ten_mon, d.nhom, d.thanh_phan], ['Bánh Ổ Dâu', 'Bánh Ổ', 'kem tươi']);

  /* 2. Lấy size và giá từ món tương tự; size của chính món này đã có mã thì không lấy. */
  m = await moi(() => Object.assign({}, GY, { da_co: { 'cm:12': 'BAWS00001' } }));
  await m.bam('[data-dxmlay="0"]');
  assert.deepStrictEqual(size(m), [['cm:16', '600.000']]);

  /* 2b. Đã ghi giá rồi mới Lấy, có size trùng (Codex, PR 1346): đồng ý thì giá mới thay giá cũ cả trên màn,
     trong phiếu và lúc gửi; không đồng ý thì giữ giá đang ghi. */
  m = await moi();
  await m.bam('[data-dxmsize="cm:12"]'); await m.go('[data-dxmgia="cm:12"]', '123000');
  m.g.__dongY = false; await m.bam('[data-dxmlay="0"]');
  assert.deepStrictEqual(size(m), [['cm:12', '123000']]);
  m.g.__dongY = true; await m.bam('[data-dxmlay="0"]');
  assert.deepStrictEqual(size(m), [['cm:12', '400.000'], ['cm:16', '600.000']]);
  assert.strictEqual(m.tim('[data-dxmgia="cm:12"]').value, '400.000');
  await m.bam('#dxmGui');
  assert.deepStrictEqual(JSON.parse(m.lan('de_xuat_mon.gui')[0].du_lieu).cac_size, [{ k: 'cm:12', gia_ban: 400000 }, { k: 'cm:16', gia_ban: 600000 }]);

  /* 3. Một cỡ và size không đi cùng nhau; đang có giá thì hỏi trước, không đồng ý thì giữ. */
  m = await moi();
  await m.bam('[data-dxmlay="0"]');
  m.g.__dongY = false; await m.bam('[data-dxmsize=""]');
  assert.strictEqual(size(m).length, 2);
  m.g.__dongY = true; await m.bam('[data-dxmsize=""]');
  assert.deepStrictEqual(size(m), [['', '']]);
  await m.bam('[data-dxmsize="cm:14"]');
  assert.deepStrictEqual(size(m), [['cm:14', '']]);

  /* 4. Máy nhắc giá lúc gửi: người đề xuất chưa xác nhận thì không gửi, xác nhận thì gửi được. */
  m = await moi(() => Object.assign({}, GY, { nhac: ['12 cm: giá thấp hơn nhiều'] }));
  await m.bam('[data-dxmlay="0"]');
  m.g.__dongY = false; await m.bam('#dxmGui');
  assert.strictEqual(m.lan('de_xuat_mon.gui').length, 0);
  m.g.__dongY = true; await m.bam('#dxmGui');
  assert.strictEqual(m.lan('de_xuat_mon.gui').length, 1);

  /* 5. Tên đang ghi size: chuyển size xuống dòng giá, tên còn tên món. */
  m = await moi(() => Object.assign({}, GY, { size_ten: { k: 'cm:14', ngan: '14 cm' }, ten_goc: 'Bánh Ổ Dâu' }));
  await m.bam('[data-dxmtach]');
  assert.deepStrictEqual([m.tim('#dxmTen').value, size(m)], ['Bánh Ổ Dâu', [['cm:14', '']]]);

  /* 6. Trả lời gợi ý của phiếu trước về muộn: không đè phiếu mới. */
  let nha = null;
  m = await moi();
  m.g.__api = (f => (a, b) => (/goi_y$/.test(a) ? new Promise(ok => { nha = () => ok(Object.assign({}, GY, { dau_ten: 'CŨ' })); }) : f(a, b)))(m.g.__api);
  await m.go('#dxmTen', 'Bánh Ổ Khác'); await m.cho();
  m.chay('dxmMoi()'); await nghi(); nha(); await nghi();
  assert.strictEqual(m.chay('DXM.goiY'), null);

  /* 7. Bản nháp cũ một ô quy cách, một giá: không mất, không tự đoán size. */
  assert.deepStrictEqual(JSON.parse(JSON.stringify(m.chay('dxmGhepNhap(dxmTrang(), { quy_cach: "", gia_ban: "85.000" }).cac_size'))), [{ k: '', gia_ban: '85.000' }]);
  assert.strictEqual(m.chay('dxmGhepNhap(dxmTrang(), { quy_cach: "12, 14cm", gia_ban: "85.000" }).size_cu'), '12, 14cm');

  /* 8. Kế toán: phiếu cũ ghi gộp size không có nút duyệt; phiếu nhiều size thì có, xong thì mỗi mã một nút,
     nút Cả ... chạy từng mã và bỏ qua mã đã lên. */
  const q = { duyet: true, tra: true }, dong = [['cm:12', 1], ['cm:16', 2]].map(x => ({ k: x[0], ngan: x[0], nhan: x[0], gia_ban: 1e5 * x[1], ma_mon: '' }));
  const p = t => Object.assign({ name: 'DXM-1', ten_mon: 'Bánh Ổ Dâu', nhom: 'Bánh Ổ', cac_size: dong, trang_thai: 'Chờ Kế toán', quyen: q, tien_to: 'BAWS' }, t);
  const xong = p({ trang_thai: 'Đã tạo mã', ma_mon: 'BAWS00001', quyen: {}, cac_size: dong.map((x, i) => Object.assign({}, x, { ma_mon: 'BAWS0000' + (i + 1) })) });
  let ct = p({ gop: 1 });
  m = appMoi({ 'de_xuat_mon.cai_dat': CAI, 'de_xuat_mon.chi_tiet': () => ct, 'de_xuat_mon.duyet': () => xong, 'banh_web.dua_len_web': () => ({ thong_bao: 'ok' }) });
  m.chay('dxmMo("DXM-1")'); await nghi();
  assert(!m.co('#dxmDuyet') && m.co('#dxmTra'));
  ct = p({}); m.chay('dxmMo("DXM-1")'); await nghi();
  assert(/2 mã/.test(m.tim('#dxmDuyet').textContent));
  await m.bam('#dxmDuyet');
  await m.bam('[data-dxmweb="BAWS00002"]'); await m.bam('#dxmWebHet');
  assert.deepStrictEqual(m.lan('banh_web.dua_len_web').map(x => x.item_code), ['BAWS00002', 'BAWS00001']);
  console.log('đạt');
})().catch(function (e) { console.error(e.stack || e.message); process.exit(1); });
