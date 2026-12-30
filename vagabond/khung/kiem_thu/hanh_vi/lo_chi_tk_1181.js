/* v1181: màn Lô chi MB, máy điền tài khoản chi theo sao kê và tách lô theo tài khoản. Chạy nguyên app_bep.js,
 * máy chủ giả, dữ liệu giả; khung nạp app như may_lam_thay_1035.js. */
'use strict';
const fs = require('fs'), path = require('path'), vm = require('vm'), assert = require('assert');
const dom = require('./dom_gia.js');
const APP = process.env.NGUON_APP || path.resolve(__dirname, '../../../public/js/app_bep.js');
{
  const qsa = dom.ElementGia.prototype.querySelectorAll;
  dom.ElementGia.prototype.querySelectorAll = function (q) {
    try { return qsa.call(this, q); } catch (e) { if (/khong hieu/.test(e.message)) return []; throw e; }
  };
}
let src = fs.readFileSync(APP, 'utf8');
const cuoi = src.lastIndexOf('\n})();');
src = src.slice(0, cuoi) + '\nwindow.__k = { chay: function (c) { return eval(c); } };' + src.slice(cuoi);
const MA = new vm.Script(src, { filename: 'app_bep.js' });
async function nghi() { for (let n = 0; n < 12; n++) { for (let i = 0; i < 80; i++) await Promise.resolve(); await new Promise(r => setImmediate(r)); } }
const khoMoi = () => { const m = {}; return { getItem: x => (x in m ? m[x] : null), setItem: (x, v) => { m[x] = String(v); }, removeItem: x => { delete m[x]; }, key: i => Object.keys(m)[i] || null, get length() { return Object.keys(m).length; } }; };
const traLoi = (status, obj) => { const t = JSON.stringify(obj); return { ok: status < 300, status, text: () => Promise.resolve(t), json: () => Promise.resolve(obj) }; };

/* Mở app tại một địa chỉ, tự khởi động như trang vừa nạp xong. */
async function mo(duong, tim, dinh) {
  const tl = dom.taiLieuGia(), goi = [], than = [];
  tl.addEventListener = () => {}; tl.readyState = 'complete';
  if (!tl.head) tl.head = tl.createElement('head');
  if (!tl.documentElement) tl.documentElement = tl.createElement('html');
  const vgb = tl.createElement('div'); vgb.id = 'vgb'; tl.body.appendChild(vgb);
  const taoCu = tl.createElement.bind(tl);
  tl.createElement = ten => {
    const el = taoCu(ten);
    if (ten === 'input') el.click = () => { if (el.type === 'file') { el.files = [{ size: 10, name: 'unc.jpg' }]; el.onchange(); } };
    return el;
  };
  const dia = { href: 'https://app.x' + duong + tim, pathname: duong, hostname: 'app.x', search: tim, hash: '', origin: 'https://app.x', replace() {}, reload() {} };
  const g = { console: { log() {}, warn() {}, error() {}, info() {} }, document: tl, location: dia,
    navigator: { userAgent: 'node', onLine: true, clipboard: { writeText: () => Promise.resolve() } },
    history: { pushState() {}, back() {}, state: null, replaceState(s, t, u) { if (!u) return; const x = new URL(u, dia.href); dia.href = x.href; dia.pathname = x.pathname; dia.search = x.search; } },
    frappe: { session: { user: 'gd@vagabond.invalid' }, csrf_token: 'x' }, FormData: class { append() {} },
    localStorage: khoMoi(), sessionStorage: khoMoi(), setTimeout: () => 0, clearTimeout() {}, setInterval: () => 0, clearInterval() {},
    requestAnimationFrame: f => f(), matchMedia: () => ({ matches: false, addEventListener() {}, addListener() {} }), scrollTo() {},
    addEventListener() {}, removeEventListener() {}, getComputedStyle: () => ({}), URL, URLSearchParams, Blob, Intl, TextEncoder, AbortController };
  g.window = g; g.self = g;
  g.fetch = (url, o) => {
    const m = String(url).replace(/^.*\/api\/method\//, '').split('?')[0];
    goi.push(m); than.push([m, o && o.body]);
    if (m === 'frappe.auth.get_logged_user') return Promise.resolve(traLoi(200, { message: 'gd@vagabond.invalid' }));
    if (m === 'frappe.client.get_list') return Promise.resolve(traLoi(200, { message: [] }));
    if (m === 'upload_file') return Promise.resolve(traLoi(200, { message: { name: 'TEP-GIA', file_name: 'unc.jpg', file_url: '/private/files/unc.jpg' } }));
    if (typeof dinh[m] === 'function') return dinh[m](o && o.body, traLoi);
    if (dinh[m]) return Promise.resolve(traLoi(200, { message: dinh[m] }));
    if (m === 'vagabond.ra_app.ds') return Promise.resolve(traLoi(200, { message: { rows: [], tong: 0, moi_luot: 5 } }));
    return Promise.resolve(traLoi(200, { message: {} }));
  };
  vm.createContext(g); MA.runInContext(g);
  await nghi();
  return { g, tl, goi, than, dia, chay: c => g.__k.chay(c), dem: m => goi.filter(x => x === m).length };
}

process.on('unhandledRejection', () => {});
let dat = 0, hong = 0;
async function ca(ten, f) { try { await f(); dat++; console.log('  DAT   ' + ten); } catch (e) { hong++; console.log('  HONG  ' + ten + '\n   ' + String(e.stack).split('\n').slice(0, 6).join('\n   ')); } }

let m2 = null;
const GHI = 'vagabond.lo_chi.ghi_nhan_khop', TAO = 'vagabond.lo_chi.tao', UV = 'vagabond.lo_chi.ung_vien';
const dong = (ma, tien, doi, sau) => ({ ho_so: ma, ten_ncc: 'NCC gia', so_tien: tien, stk4: '0001', ket_qua: 'Dat', nhan_kq: 'Đạt', ly_do: [], nhac: [], sau_chi: sau || 'khop', nhan_sau_chi: 'Đã khớp',
  tk_doi: doi ? { sang: 'TK-THAUCHI', tu_nhan: 'MB ···1111', sang_nhan: 'MB ···2222' } : null });
const LO = { ma: 'LC-GIA', ban: 1, trang_thai: 'Da xuat', nhan_tt: 'Đã xuất', so_dong: 3, tong: 600, ke_toan_ban: 1, gd_ban: 1, xuat_ban: 1, bgd_ban: 1, chua_duyet: [], quyen: { fin: 1 },
  dong: [dong('APP-1', 1000000, 1), dong('APP-2', 2000000, 0), dong('APP-3', 4000000, 1), dong('APP-4', 8000000, 1, 'ghi')] };

(async () => {
  const bam = async (lo, dongY) => {
    const m = await mo('/bep', '', { [GHI]: { ket_qua: [], lo: lo } });
    m.g.__lo = lo; m.g.__y = dongY;
    m.chay('baoTin = function () {}; hoiCo = function (a, b) { window.__hoi = b; return Promise.resolve(window.__y); }; lcVeLo(window.__lo);');
    m.chay("document.getElementById('lcGhi').onclick()"); await nghi();
    return m;
  };
  const than = m => String((m.than.filter(x => x[0] === GHI)[0] || [])[1] || '');
  await ca('hop xac nhan neu so ho so, tong tien, hai tai khoan; gui dung ho so vua xem', async () => {
    const m = await bam(LO, true);
    assert.ok(/2 hồ sơ \(5\.000\.000 đ\) đi từ MB ···2222, hồ sơ đang khai MB ···1111: APP-1, APP-3\./.test(m.g.__hoi), m.g.__hoi);
    assert.equal(m.dem(GHI), 4);
    const t = decodeURIComponent(than(m).replace(/\+/g, ' ')).replace(/\\"/g, '"');
    assert.ok(t.includes('{"APP-1":"TK-THAUCHI","APP-3":"TK-THAUCHI"}'), t);
    assert.ok(!t.includes('APP-4') && !t.includes('APP-2'), t);
  });
  await ca('bam Thoi: khong goi', async () => { assert.equal((await bam(LO, false)).dem(GHI), 0); });
  await ca('tai khoan da dung: hop xac nhan nhu cu, khong gui doi gi', async () => {
    const m = await bam(Object.assign({}, LO, { dong: [LO.dong[1]] }), true);
    assert.ok(/^Máy ghi nhận/.test(m.g.__hoi), m.g.__hoi); assert.ok(!/THAUCHI/.test(than(m)));
  });
  /* v1244: ghi từng hồ sơ, hiện tiến độ. */
  const chon = b => { const x = JSON.parse(new URLSearchParams(b).get('ho_so') || 'null'); return x; };
  const doc = b => { try { const o = JSON.parse(b); return JSON.parse(o.ho_so); } catch (e) { return chon(b); } };
  const L5 = Object.assign({}, LO, { dong: [dong('APP-1', 1, 0), dong('APP-2', 2, 0, 'cho_gd'), dong('APP-3', 3, 0), dong('APP-4', 4, 0, 'ghi'), dong('APP-5', 5, 0)] });
  const tung = async (dap, them) => {
    const nk = [], m = await mo('/bep', '', { [GHI]: (b, tra) => { const ds = doc(b); nk.push([ds, m.chay("(loadEl && loadEl.innerHTML) || ''")]); return dap(ds, tra, nk.length); } });
    m.g.__lo = L5; m.g.__n = []; m.nk = nk;
    m.chay("hoiCo = function () { return Promise.resolve(true); }; lcBaoDs = function (a, b) { window.__n.push(b + '|' + a.join('\\n')); }; scrLoChiXem = function (x) { window.__n.push('ve:' + x); }; lcVeLo(window.__lo);");
    m.chay("document.getElementById('lcGhi').onclick()"); if (them) them(m); await nghi();
    return m;
  };
  const xong = (ds, tra) => Promise.resolve(tra(200, { message: { ket_qua: ds.map(x => ({ ho_so: x, ok: x === 'APP-2' ? 0 : 1, cau: 'cau ' + x })) } }));
  await ca('v1244: tung ho so khop mot luot theo thu tu, con lai chung luot cuoi; tien do dung; ve lai mot lan', async () => {
    const m = await tung(xong);
    assert.deepEqual(m.nk.map(x => x[0]), [['APP-1'], ['APP-3'], ['APP-5'], ['APP-2', 'APP-4']]);
    ['1/3', '2/3', '3/3'].forEach((x, i) => assert.ok(m.nk[i][1].includes('Đang ghi nhận hồ sơ ' + x) && m.nk[i][1].includes('value="' + i + '"') && m.nk[i][1].includes('max="4"'), m.nk[i][1]));
    assert.ok(/Đang soát 2 hồ sơ còn lại/.test(m.nk[3][1]));
    assert.equal(m.chay('loadEl'), null);
    assert.deepEqual(m.g.__n.length, 2);
    assert.equal(m.g.__n[0], 'Còn 1 dòng chưa xong|✕ APP-2: cau APP-2\n✓ APP-1: cau APP-1\n✓ APP-3: cau APP-3\n✓ APP-5: cau APP-5\n✓ APP-4: cau APP-4');
    assert.equal(m.g.__n[1], 've:LC-GIA');
  });
  await ca('v1244: may chu hong o ho so thu hai: dung ngay, noi da ghi 1/3 va dung o dau, tat vong cho, doc lai lo', async () => {
    const m = await tung((ds, tra, n) => n === 2 ? Promise.resolve(tra(500, { message: 'x' })) : xong(ds, tra));
    assert.equal(m.nk.length, 2); assert.equal(m.chay('loadEl'), null);
    assert.ok(/^Dừng giữa chừng\|/.test(m.g.__n[0]) && m.g.__n[0].includes('Dừng ở APP-3.') && m.g.__n[0].includes('Đã ghi nhận 1/3 hồ sơ') && m.g.__n[0].includes('✓ APP-1'), m.g.__n[0]);
    assert.equal(m.g.__n[1], 've:LC-GIA');
    m.chay("lcVeLo(window.__lo); document.getElementById('lcGhi').onclick()"); await nghi();
    assert.equal(m.nk.length, 6, 'bam lai phai lam tiep');
  });
  await ca('v1244: bam hai lan lien: moi ho so chi gui mot luot', async () => {
    const m = await tung(xong, m => m.chay("document.getElementById('lcGhi').onclick()"));
    assert.equal(m.nk.length, 4);
  });
  await ca('v1244: roi man giua chung: van ghi het va bao ket qua, khong ve de man moi', async () => {
    const m = await tung((ds, tra, n) => { if (n === 1) m2.g.__k.chay('VGB_SO_VE++'); return xong(ds, tra); }, x => { m2 = x; });
    assert.equal(m.nk.length, 4); assert.equal(m.g.__n.length, 1);
  });
  const lap = async tra => {
    const m = await mo('/bep', '', { [TAO]: tra }), nhat = [];
    m.g.__n = nhat;
    m.chay("baoTin = function (a, b) { window.__n.push(b + '|' + a); }; scrLoChi = function () { window.__n.push('ds'); }; go = function (f) { f(); }; lcVeLo = function (l) { window.__n.push('lo:' + l.ma); };" +
      "LC.chon = { 'APP-1': 1, 'APP-2': 1 }; lcVeTao([{ ho_so: 'APP-1', ten_ncc: 'A', so_tien: 1, trang_thai: 'Da duyet', co_tk: 1 }, { ho_so: 'APP-2', ten_ncc: 'B', so_tien: 2, trang_thai: 'Da duyet', co_tk: 1 }]);");
    m.chay("document.getElementById('lcLap').onclick()"); await nghi();
    return nhat;
  };
  await ca('lap lo bi tach: ve danh sach, bao tung lo voi tai khoan', async () => {
    const n = await lap(Object.assign({}, LO, { tach: [{ ma: 'LC-1', so_dong: 18, tong: 1500000, tk: 'MB ···1111' }, { ma: 'LC-2', so_dong: 2, tong: 9000000, tk: 'MB ···2222' }] }));
    assert.equal(n[0], 'ds'); assert.ok(/^Đã tách thành 2 lô\|LC-1: 18 hồ sơ, 1\.500\.000 đ, chi từ MB ···1111\nLC-2: 2 hồ sơ, 9\.000\.000 đ, chi từ MB ···2222/.test(n[1]), n.join('\n'));
  });
  await ca('mot tai khoan: mo thang lo nhu cu', async () => { assert.deepEqual(await lap(LO), ['lo:LC-GIA']); });
  console.log(dat + ' dat, ' + hong + ' hong'); process.exit(hong ? 1 : 0);
})();
