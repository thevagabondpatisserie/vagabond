/* v1190 báo tiền quầy: bấm thông báo khi app đang mở. Chạy NGUYÊN app_bep.js, máy chủ giả, dữ liệu giả.
 *   node vagabond/khung/kiem_thu/hanh_vi/bao_tien_quay_1190.js */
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

function kho() { const m = {}; return { getItem: k => (k in m ? m[k] : null), setItem: (k, v) => { m[k] = String(v); }, removeItem: k => { delete m[k]; } }; }
function CT(ma) {
  return { ma, ho_ten: 'Trần Mẫu ' + ma, ten_ngay: 'Hôm nay', ten_ca: 'Ca Sáng', gio: '08:00 - 17:00', k: 'dung_gio', chu: 'Đúng giờ', mau: 'g', vao: '07:58', ra: '17:05', vao_dung: '07:58', ra_dung: '17:05',
    phat_sinh: 0, trang_thai: 'Đã gửi', gio_cong: 8, cong: 1, sua_duoc: 1, ban_luu: 1, dung_gio_sua: 1, ly_do_mau: ['Quên chấm', 'Khác'], nhat_ky: [] };
}
async function moApp(duong, tim, o) {
  o = o || {};
  const tl = dom.taiLieuGia(), hen = [], lap = [], goi = [], toast = [], di = [];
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
    setTimeout: (f, ms) => { hen.push({ f, ms }); return hen.length; }, clearTimeout() {}, setInterval: f => { lap.push(f); return lap.length; }, clearInterval: i => { lap[i - 1] = null; },
    requestAnimationFrame: f => f(), matchMedia: () => ({ matches: !!o.daCai, addEventListener() {}, addListener() {} }),
    addEventListener() {}, removeEventListener() {}, getComputedStyle: () => ({}), URL, URLSearchParams, Blob, Intl, TextEncoder
  };
  g.window = g; g.self = g;
  g.__api = (m, a) => {
    if (typeof a === 'string') a = JSON.parse(a);
    goi.push({ m, a });
    if (m === 'vagabond.cham_cong.chi_tiet_ca') return o.chiTiet ? o.chiTiet(a.ma) : Promise.resolve(CT(a.ma));
    if (m === 'vagabond.cham_cong.bang_cong') return Promise.resolve({ che_do: 'hom_nay', dem: {}, dong: [] });
    if (m === 'vagabond.ban_hang.pos_kiem_sepay') return Promise.resolve(o.sepay(a));
    if (m === 'vagabond.bao_cham_cong.cua_toi') return Promise.resolve(o.bcc || { nhan: 0 });
    if (m === 'vagabond.bao_cham_cong.dat' && o.datHong) return Promise.reject(new Error('Mất mạng'));
    return Promise.resolve(/get_list|danh_ba/.test(m) ? [] : {});
  };
  vm.createContext(g); KICH.runInContext(g);
  const chay = c => g.__k.chay(c);
  g.__toast = toast;
  chay('rawCall = function (m, a) { return window.__api(m, a); }; toast = function (m) { window.__toast.push(String(m)); }; S.user = "nv@vagabond.invalid"; S.roles = [];');
  return { tl, g, lap, chay, goi, toast, di, chu: () => chay('root.innerHTML') };
}
let dat = 0, hong = 0;
async function ca(ten, f) { try { await f(); dat++; } catch (e) { hong++; console.log('HONG ' + ten + '\n  ' + (e && e.stack || e)); } }
function bang(t, a, b) { if (JSON.stringify(a) !== JSON.stringify(b)) throw new Error(t + ': duoc ' + JSON.stringify(a) + ', mong ' + JSON.stringify(b)); }


(async function () {
  const U = 'vgbMoTuThongBao("/ban-tai-quay")', STACK = 'S.stack.map(function (f) { return f.name; })';
  const GIA = 'confirmSheet = function (t) { window.__hoi = t; return new Promise(function () {}); };';
  await ca('đang bán ở quầy: bill đang làm giữ nguyên, không hỏi, không mở lại màn, kể cả khi đang mở hộp', async function () {
    for (const hop of [0, 1]) {
      const m = await moApp('/bep', '');
      m.chay(GIA + 'S.stack = [scrHome, function manBill() {}]; S.duong = ["", "ban-tai-quay"]; S.cuon = [0, 0]; root.innerHTML = "<input id=\\"oTien\\">";' +
        (hop ? 'var o = document.createElement("div"); o.className = "sh"; document.body.appendChild(o);' : ''));
      const tra = m.chay(U); await nghi();
      bang('ở yên', [tra, m.chay(STACK), m.g.__hoi, m.di, !!m.tl.getElementById('oTien')], [true, ['scrHome', 'manBill'], undefined, [], true]);
    }
  });
  await ca('đang ở màn khác không có ô nhập: mở Bán tại quầy', async function () {
    const m = await moApp('/bep', '');
    m.chay(GIA + 'S.stack = [function manKhac() {}]; S.duong = [""]; S.cuon = [0]; root.innerHTML = "";' + U); await nghi();
    bang('mở', [m.chay('S.stack.length'), m.chay('S.duong[S.duong.length - 1]'), m.g.__hoi], [2, 'ban-tai-quay', undefined]);
  });
  await ca('đang gõ dở ở màn khác: hỏi trước', async function () {
    const m = await moApp('/bep', '');
    m.chay(GIA + 'S.stack = [function manKhac() {}]; S.duong = ["chat-tu-van-khach"]; S.cuon = [0]; root.innerHTML = "<input>";' + U); await nghi();
    bang('hỏi', [m.g.__hoi, m.chay('S.stack.length')], ['Mở thông báo?', 1]);
  });
  /* Hai mã trong một lần chuyển: máy chủ trả cờ, màn không được báo đủ. */
  const QR = 'go = function () { window.__ve = (window.__ve || 0) + 1; }; tienBao = function (n) { window.__keu = (window.__keu || 0) + 1; }; posQrUrl = function () { return "qr.svg"; };' +
    'posTkCk = function () { return { ten: "TIEM MAU", bank: "MB", stk: "000", rieng: 1 }; }; root.innerHTML = "<input id=\\"posNd\\">";';
  const HAI = { nhan: 0, du: 0, goi_y: 0, nhieu_ma: 1, nhan_chung: 185000 };
  const quet = async m => { for (const f of m.lap.slice()) if (f) await f(); await nghi(); };
  await ca('màn tính tiền: hai mã thì mời đối soát tay, không ĐÃ NHẬN ĐỦ, không kêu; khoản rõ về đủ thì xanh', async function () {
    let tra = HAI;
    const m = await moApp('/bep', '', { sepay: () => tra });
    m.lap.length = 0;
    m.chay(QR + 'posPollBat("TCVQ4PFX", 185000)'); await quet(m);
    const KHOI = 'posKhoiQr("TCVQ4PFX", 185000, "", "TCV", "Chuyển khoản")';
    let t = m.chay(KHOI);
    bang('mời đối soát', [/ĐÃ NHẬN ĐỦ/.test(t), /ghi hai mã trong một lần chuyển 185\.000&nbsp;đ/.test(t), /Đối soát tay/.test(t), /data-dotien/.test(t), m.g.__ve, m.g.__keu], [false, true, true, true, 1, undefined]);
    await quet(m);
    bang('không vẽ lại mỗi 5 giây', m.g.__ve, 1);
    t = m.chay('posKhoiQr("TCVX5MNP", 185000, "", "TCV", "Chuyển khoản")');
    bang('bill khác không mang câu này', /hai mã/.test(t), false);
    tra = { nhan: 185000, du: 1 }; await quet(m);
    bang('đủ', [/ĐÃ NHẬN ĐỦ 185\.000/.test(m.chay(KHOI)), m.g.__keu], [true, 1]);
    bang('bill khác không báo đủ lây', /ĐÃ NHẬN ĐỦ/.test(m.chay('posKhoiQr("TCVX5MNP", 185000, "", "TCV", "Chuyển khoản")')), false);
    m.chay('posPollBat("TCVX5MNP", 185000)');
    bang('sang bill mới thì xoá số cũ', m.chay('[posSepayNhan, posSepayNhieu]'), [0, null]);
  });
  await ca('bảng QR sau khi lưu: hai mã thì mời đối soát tay, nút giữ nguyên, vẫn chờ tiếp; một mã đủ thì báo đủ', async function () {
    let tra = HAI;
    const m = await moApp('/bep', '', { sepay: () => tra });
    m.lap.length = 0;
    m.chay(QR + 'posQrSheet("TCVQ4PFX", 185000, "SI-1", "", "TCV", "Chuyển khoản")'); await quet(m);
    const doc = () => [m.tl.getElementById('qrsBao').innerHTML, m.chay('document.querySelector("[data-y]").textContent')];
    let t = doc();
    bang('mời đối soát', [/ĐÃ NHẬN ĐỦ/.test(t[0]), /Đối soát tay/.test(t[0]), t[1], m.g.__keu], [false, true, 'Hoá đơn mới', undefined]);
    tra = { nhan: 185000, du: 1 }; await quet(m); t = doc();
    bang('đủ', [/ĐÃ NHẬN ĐỦ 185\.000/.test(t[0]), t[1], m.g.__keu], [true, 'Lưu đơn - Hoá đơn mới', 1]);
  });
  await ca('danh sách hoá đơn, Đối soát chuyển khoản, khối tiền thừa đọc cờ hai mã', async function () {
    const m = await moApp('/bep', '');
    const c = m.chay('dsckChip({ tt: "chua", nhieu_ma: 1 }) + "|" + dsckChip({ tt: "du", nhieu_ma: 0 })').split('|');
    bang('đối soát', [/CK ghi hai mã/.test(c[0]), /Chưa khớp/.test(c[0]), /đủ tiền/.test(c[1])], [true, false, true]);
    const d = x => m.chay('posChipBill(' + JSON.stringify(Object.assign({ docstatus: 0, vgb_pt_thanh_toan: 'Chuyển khoản' }, x)) + ')');
    bang('danh sách', [/CK ghi hai mã/.test(d({ sepay_nhieu_ma: 1 })), /đủ tiền/.test(d({ sepay_nhieu_ma: 1 })), /đủ tiền/.test(d({ sepay_du: 1 }))], [true, false, true]);
  });
  console.log(dat + ' ca dat, ' + hong + ' ca hong');
  process.exit(hong ? 1 : 0);
})().catch(function (e) { console.log('NO ' + (e && e.stack || e)); process.exit(1); });
