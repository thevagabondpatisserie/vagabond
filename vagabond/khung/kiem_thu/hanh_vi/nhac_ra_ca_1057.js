/* v1057 nhắc Ra ca riêng trên điện thoại: chạy NGUYÊN app_bep.js và NGUYÊN www/sw.js, máy chủ giả, dữ liệu giả.
 *   node vagabond/khung/kiem_thu/hanh_vi/nhac_ra_ca_1057.js */
'use strict';
const fs = require('fs'), path = require('path'), vm = require('vm');
const dom = require('./dom_gia.js');
const GOC = path.resolve(__dirname, '../../..');
{
  const qsa = dom.ElementGia.prototype.querySelectorAll;
  dom.ElementGia.prototype.querySelectorAll = function (q) { try { return qsa.call(this, q); } catch (e) { if (/khong hieu/.test(e.message)) return []; throw e; } };
}
async function nghi() { for (let v = 0; v < 4; v++) { for (let i = 0; i < 60; i++) await Promise.resolve(); await new Promise(r => setImmediate(r)); } }
let src = fs.readFileSync(process.env.NGUON_APP || path.join(GOC, 'public/js/app_bep.js'), 'utf8');
const cuoi = src.lastIndexOf('\n})();');
src = src.slice(0, cuoi) + '\nwindow.__k = { chay: function (c) { return eval(c); } };' + src.slice(cuoi);
const KICH = new vm.Script(src, { filename: 'app_bep.js' });
const SW = fs.readFileSync(process.env.NGUON_SW || path.join(GOC, 'www/sw.js'), 'utf8');

function kho() { const m = {}; return { getItem: k => (k in m ? m[k] : null), setItem: (k, v) => { m[k] = String(v); }, removeItem: k => { delete m[k]; } }; }
function KQ(them) {
  return Object.assign({ co_ho_so: 1, ho_ten: 'Trần Mẫu An', dong_y: { anh: 0, vi_tri: 0, thiet_bi: 1 }, nut: { viec: 'ra', chu: 'Ra ca' }, bay_gio: '2026-12-01 17:03', kiem: 'wifi',
    ca: { ma: 'LC-01', ten_ca: 'Ca Sáng', gio: '08:00 - 17:00', ten_ngay: 'Hôm nay', diem: 'Điểm Mẫu', vao: '07:56' }, chup_anh: 0, dk: [], gan_day: [],
    hoi: { k: 'ra', ma: 'LC-01', ten: 'Ca Sáng', het: '17:00', con: -4, tc: 1 } }, them || {});
}
async function moApp(duong, tim, kq, o) {
  o = o || {};
  const tl = dom.taiLieuGia(), hen = [], goi = [], toast = [], di = [];
  tl.addEventListener = () => {}; tl.readyState = 'loading';
  if (!tl.head) tl.head = tl.createElement('head');
  if (!tl.documentElement) tl.documentElement = tl.createElement('html');
  const vgb = tl.createElement('div'); vgb.id = 'vgb'; tl.body.appendChild(vgb);
  const nghe = {};
  const loc = { pathname: duong, hostname: 'app.x', search: tim || '', hash: '', origin: 'https://app.x', replace() {}, reload() {} };
  Object.defineProperty(loc, 'href', { get: () => 'https://app.x' + loc.pathname + loc.search, set: v => di.push(v) });
  const g = {
    console: { log() {}, warn() {}, error() {}, info() {} }, document: tl,
    navigator: { userAgent: o.ua || 'node', onLine: true, serviceWorker: { register: () => Promise.resolve(), addEventListener: (t, f) => { nghe[t] = f; }, ready: new Promise(() => {}) },
      permissions: { query: () => Promise.resolve({ state: 'granted' }) } },
    screen: { width: 390, height: 844 }, PushManager: function () {}, Notification: { permission: o.quyen || 'default' }, location: loc,
    history: { pushState() {}, replaceState() {}, back() {}, state: null }, frappe: { session: { user: 'nv@vagabond.invalid' }, csrf_token: 'x' },
    localStorage: kho(), sessionStorage: kho(), fetch: () => new Promise(() => {}),
    setTimeout: (f, ms) => { hen.push({ f, ms }); return hen.length; }, clearTimeout() {}, setInterval: () => 0, clearInterval() {},
    requestAnimationFrame: f => f(), matchMedia: () => ({ matches: !!o.daCai, addEventListener() {}, addListener() {} }),
    addEventListener() {}, removeEventListener() {}, getComputedStyle: () => ({}), URL, URLSearchParams, Blob, Intl, TextEncoder
  };
  g.window = g; g.self = g;
  const may = { kq };
  g.__api = (m, a) => {
    if (typeof a === 'string') a = JSON.parse(a);
    goi.push({ m, a });
    if (m === 'vagabond.cham_cong.cua_toi') return Promise.resolve(JSON.parse(JSON.stringify(may.kq)));
    if (m === 'vagabond.cham_cong.cham') return Promise.resolve(o.cham || { ok: 1, loai: 'Ra ca', luc: '17:03' });
    return Promise.resolve(/get_list|danh_ba/.test(m) ? [] : {});
  };
  vm.createContext(g); KICH.runInContext(g);
  const chay = c => g.__k.chay(c);
  g.__toast = toast;
  chay('rawCall = function (m, a) { return window.__api(m, a); }; toast = function (m) { window.__toast.push(String(m)); }; S.user = "nv@vagabond.invalid"; S.roles = [];');
  return { tl, g, chay, goi, toast, di, may, hen, nghe,
    hop: () => { const s = tl.querySelector('.sh'); return s ? s.querySelectorAll('[data-ccy]').map(x => x.getAttribute('data-ccy')) : null; },
    bam: async y => { const s = tl.querySelector('.sh'); s.querySelector('.shb').onclick({ target: s.querySelector('[data-ccy="' + y + '"]') }); await nghi(); await nghi(); },
    cham: () => goi.filter(x => x.m === 'vagabond.cham_cong.cham').map(x => [x.a.y, x.a.ca]),
    chayHen: async ms => { hen.filter(x => x.ms === ms).forEach(x => { x.ms = -1; x.f(); }); await nghi(); } };
}
let dat = 0, hong = 0;
async function ca(ten, f) { try { await f(); dat++; } catch (e) { hong++; console.log('HONG ' + ten + '\n  ' + (e && e.stack || e)); } }
function bang(t, a, b) { if (JSON.stringify(a) !== JSON.stringify(b)) throw new Error(t + ': duoc ' + JSON.stringify(a) + ', mong ' + JSON.stringify(b)); }

/* Service worker thật: trả { hien, moCua, tin, focus }. */
function sw(cacTab) {
  const nghe = {}, kq = { hien: [], moCua: [], tin: [], focus: [] };
  const self = { addEventListener: (t, f) => { nghe[t] = f; }, skipWaiting() {}, registration: { showNotification: (t, o) => { kq.hien.push(Object.assign({ t }, o)); return Promise.resolve(); } },
    clients: { claim() {}, matchAll: () => Promise.resolve((cacTab || []).map(u => ({ url: u, focus: () => { kq.focus.push(u); return Promise.resolve(); }, postMessage: m => kq.tin.push([u, m]) }))),
      openWindow: u => { kq.moCua.push(u); return Promise.resolve(); } } };
  vm.runInNewContext(SW, { self, URL });
  kq.ban = async (ten, e) => { let p; e.waitUntil = x => { p = x; }; nghe[ten](e); await p; };
  kq.cham = (action, url) => { let dong = 0; const e = { action, notification: { close() { dong = 1; }, data: { url } } }; return kq.ban('notificationclick', e).then(() => dong); };
  return kq;
}

(async function () {
  const U = '/cham-cong?ca=LC-01';
  await ca('thông báo có nút thì chuyển cho Android; tin cũ không có nút vẫn như trước', async function () {
    const s = sw();
    await s.ban('push', { data: { json: () => ({ tieu_de: 'Hết ca', than: 'x', duong_dan: U, tag: 'raca:1', nut: [{ action: 'mo', title: 'Ra ca' }, { action: 'thoi', title: 'Còn làm tiếp' }] }) } });
    await s.ban('push', { data: { json: () => ({ tieu_de: 'Khác', than: 'y' }) } });
    bang('hiện', s.hien.map(x => [x.t, x.data.url, (x.actions || []).map(a => a.action)]), [['Hết ca', U, ['mo', 'thoi']], ['Khác', '/bep', []]]);
  });
  await ca('bấm Còn làm tiếp trên thông báo: chỉ đóng, không mở gì', async function () {
    const s = sw(['https://app.x/bep']);
    bang('đóng', [await s.cham('thoi', U), s.moCua, s.tin, s.focus], [1, [], [], []]);
  });
  await ca('app đang mở ở màn bất kỳ: đưa lên và báo đường dẫn, không mở tab thứ hai, không nạp lại; app chưa mở thì mở thẳng đường dẫn', async function () {
    const s = sw(['https://web.x/banh', 'https://app.x/hoa-don-mua']);
    await s.cham('mo', U);
    bang('báo app', [s.tin, s.focus, s.moCua], [[['https://app.x/hoa-don-mua', { vgb_mo: U }]], ['https://app.x/hoa-don-mua'], []]);
    const t = sw(['https://app.x/kiem-banh', 'https://erp.x/app/user']); await t.cham('', U);
    bang('trang riêng, Desk không phải app', [t.tin, t.moCua], [[], [U]]);
  });
  for (const duong of ['/cham-cong', '/bep/cham-cong']) {
    await ca('mở ' + duong + ' từ thông báo: hỏi ngay một câu; Về bây giờ thì ghi Ra ca đúng ca đó', async function () {
      const m = await moApp(duong, '?ca=LC-01', KQ());
      m.chay('S.stack = [scrHome]; S.duong = [""]; S.cuon = [0]; vgbMoTheoDiaChi()'); await nghi();
      bang('hỏi, chưa ghi gì', [m.hop(), m.cham()], [['thuong', 'lam_tiep'], []]);
      await m.bam('thuong');
      bang('một lượt, kèm mã ca', m.cham(), [['', 'LC-01']]);
      bang('vẽ lại không hỏi lần nữa', m.hop(), null);
    });
  }
  await ca('Còn làm tiếp: không ghi gì, vẫn trong ca', async function () {
    const m = await moApp('/cham-cong', '?ca=LC-01', KQ());
    m.chay('go(scrCc)'); await nghi(); await m.bam('lam_tiep');
    bang('không ghi', [m.cham(), m.hop()], [[], null]);
  });
  await ca('trễ từ 30 phút: tách có làm thêm, không làm thêm, còn làm tiếp; không có chỗ chọn lại giờ về', async function () {
    const m = await moApp('/cham-cong', '?ca=LC-01', KQ({ bay_gio: '2026-12-01 18:01', hoi: { k: 'ra', ma: 'LC-01', ten: 'Ca Sáng', het: '17:00', con: -61, tc: 1 } }));
    m.chay('go(scrCc)'); await nghi();
    bang('lựa chọn', m.hop(), ['lam_them', 've_tre', 'lam_tiep']);
  });
  await ca('thông báo cũ: ca đã Ra ca, đang là nút Vào lại hoặc ca khác thì chỉ báo, không hỏi, không ghi', async function () {
    for (const kq of [KQ({ nut: { viec: 'vao_lai', chu: 'Vào lại' }, hoi: null }), KQ({ ca: Object.assign({}, KQ().ca, { ma: 'LC-02' }), hoi: Object.assign({}, KQ().hoi, { ma: 'LC-02' }) })]) {
      const m = await moApp('/cham-cong', '?ca=LC-01', kq);
      m.chay('go(scrCc)'); await nghi();
      bang('chỉ báo', [m.hop(), m.cham(), m.toast.join().indexOf('không còn chờ Ra ca') >= 0], [null, [], true]);
    }
  });
  await ca('mở Chấm công bình thường thì không tự hỏi; bấm nút mới hỏi', async function () {
    const m = await moApp('/cham-cong', '', KQ());
    m.chay('go(scrCc)'); await nghi(); bang('không hỏi', m.hop(), null);
    m.chay('ccBam')({ target: m.tl.querySelector('[data-cccham]') }); await nghi(); bang('bấm mới hỏi', m.hop(), ['thuong', 'lam_tiep']);
  });
  await ca('app đang mở nhận lời từ thông báo: chồng màn Chấm công lên màn đang làm và hỏi; đang mở hộp khác thì chờ đóng hộp', async function () {
    const m = await moApp('/bep', '', KQ());
    m.chay('S.stack = [function manDangLam() {}]; S.duong = [""]; S.cuon = [0]; hopKhung("Hộp khác", "", "")');
    m.chay('pwaGan()'); m.nghe.message({ data: { vgb_mo: U } }); await nghi();
    bang('đang mở hộp khác', m.chay('S.stack.length'), 1);
    m.tl.querySelector('.sh').remove(); await m.chayHen(500);
    bang('mở và hỏi, màn cũ còn nguyên', [m.chay('S.stack.length'), m.chay('S.stack[0].name'), m.hop()], [2, 'manDangLam', ['thuong', 'lam_tiep']]);
    bang('đường lạ thì không đi đâu', [m.chay('vgbMoTuThongBao("https://la.x/a")'), m.chay('vgbMoTuThongBao("/khong-co")'), m.di], [false, false, []]);
  });
  await ca('Codex #1034: màn đang có ô nhập hoặc thay đổi chưa lưu thì hỏi trước, chữ vừa gõ còn nguyên; chọn mở thì mới mở', async function () {
    for (const [ten, dung] of [['ô nhập', 'frame("Máy in", "<input id=\\"miTen\\" value=\\"Tên cũ\\">"); document.getElementById("miTen").value = "Tên mới"'], ['chưa lưu', 'frame("Khác", ""); S.chuaLuu = "Chưa lưu"']]) {
      const m = await moApp('/bep', '', KQ());
      m.chay('S.stack = [function manNhap() {}]; S.duong = [""]; S.cuon = [0]; confirmSheet = function (t) { window.__hoi = t; return new Promise(function (r) { window.__tra = r; }); }; ' + dung);
      m.chay('vgbMoTuThongBao(' + JSON.stringify(U) + ')'); await nghi();
      bang(ten + ': hỏi, chưa rời màn', [m.g.__hoi, m.chay('S.stack.length')], ['Mở Chấm công?', 1]);
      if (ten === 'ô nhập') bang('chữ vừa gõ', m.chay('document.getElementById("miTen").value'), 'Tên mới');
      m.g.__tra(true); await nghi(); bang(ten + ': đồng ý thì mở', [m.chay('S.stack.length'), m.hop()], [2, ['thuong', 'lam_tiep']]);
    }
  });
  await ca('Codex #1034: hai ca nối tiếp, thông báo của ca sau: hỏi ngay; Về bây giờ thì ghi', async function () {
    const kq = c => KQ({ hoi: { k: 'ra', ma: 'LC-02', ten: 'Ca Tối', het: '21:00', con: c, tc: 1, noi: 1 } });
    const m = await moApp('/cham-cong', '?ca=LC-02', kq(-40)); m.chay('go(scrCc)'); await nghi();
    bang('lựa chọn', m.hop(), ['lam_them', 've_tre', 'lam_tiep']);
    await m.bam('ve_tre'); bang('ghi', m.cham(), [['ve_tre', 'LC-01']]);
    bang('giữa ca sau thì không hỏi về sớm', m.chay('ccCanHoi({ k: "ra", con: 90, tc: 1, noi: 1 }, 0)'), '');
  });
  await ca('Codex #1034: tắt Tăng ca vẫn hỏi, chọn Còn làm tiếp không ghi gì', async function () {
    const m = await moApp('/cham-cong', '', KQ({ hoi: Object.assign({}, KQ().hoi, { tc: 0 }) })); m.chay('go(scrCc)'); await nghi();
    m.chay('ccBam')({ target: m.tl.querySelector('[data-cccham]') }); await nghi(); bang('hỏi', m.hop(), ['thuong', 'lam_tiep']);
    await m.bam('lam_tiep'); bang('không ghi', m.cham(), []);
  });
  await ca('sau lượt Vào ca: máy chưa nhận thông báo thì mời bật, 3 ngày một lần; đã bật thì thôi', async function () {
    const vao = KQ({ nut: { viec: 'vao', chu: 'Vào ca' }, hoi: null, ca: Object.assign({}, KQ().ca, { vao: '' }) });
    for (const [quyen, mong] of [['default', 1], ['granted', 0]]) {
      const m = await moApp('/cham-cong', '', vao, { ua: 'Mozilla/5.0 (Linux; Android 15)', quyen, cham: { ok: 1, loai: 'Vào ca', luc: '07:58' } });
      m.chay('go(scrCc)'); await nghi();
      m.chay('ccBam')({ target: m.tl.querySelector('[data-cccham]') }); await nghi(); await nghi();
      bang('Vào ca không gửi mã ca', m.cham(), [['', undefined]]);
      await m.chayHen(2500);
      const s = m.tl.querySelector('.sh');
      bang('mời ' + quyen, [!!s, s ? s.innerHTML.indexOf('Hết ca nhắc bạn Ra ca') >= 0 : false], [!!mong, !!mong]);
      if (s) { s.remove(); await m.chay('qdMoiSauVao()'); bang('hôm nay thôi', !!m.tl.querySelector('.sh'), false); }
    }
  });
  await ca('v1063 gộp #1034 và #1035: vừa nhắc quyền xong thì lượt Vào ca không mở lại, quá 15 phút mới mời', async function () {
    const m = await moApp('/cham-cong', '', KQ(), { ua: 'Mozilla/5.0 (Linux; Android 15)', quyen: 'default' }); m.chay('go(scrCc)'); await nghi();
    const co = () => { const s = m.tl.querySelector('.sh'); if (s) s.remove(); return !!s; };
    co(); m.chay('QD_LAN = Date.now()'); await m.chay('qdMoiSauVao()'); bang('vừa nhắc', co(), false);
    m.chay('QD_LAN = Date.now() - QD_GIAN - 1000'); await m.chay('qdMoiSauVao()'); bang('quá nhịp', co(), true);
    bang('nhịp tính lại', m.chay('Date.now() - QD_LAN < 60000'), true);
  });
  console.log('Tong: ' + dat + ' dat, ' + hong + ' hong');
  process.exit(hong ? 1 : 0);
})();
