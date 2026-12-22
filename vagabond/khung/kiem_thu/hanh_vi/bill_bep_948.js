/* v948 Bill bếp: chạy NGUYÊN app_bep.js như trang /bep (Codex #929), chỉ giả máy chủ ở tầng fetch. Khung màn,
   điều hướng (go, back, reset), hộp hỏi lại, cơ chế bỏ lời đáp cũ (vgbManNay) đều là mã thật. gia_lap_trang.js chỉ
   nạp được trang đặt bánh của khách, nên màn /bep nạp app ghép trên dom_gia như cham_tb_moi_913_app.js.
   Chốt: vào màn từ ô BILLBEP; chip đếm và lọc đúng; In lại hỏi trước rồi gọi đúng bill; đổi ngày liên tiếp hay
   sang màn khác khi máy chủ chưa đáp thì lời đáp muộn không vẽ đè; mất kết nối, rỗng, lỗi có câu chữ; cài đặt gửi
   đúng bếp; người không có quyền không thấy nút cài; chuẩn chạm.
     NGUON_APP=/tmp/app_cu.js node bill_bep_948.js     chạy trên bản app khác */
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
async function nghi() { for (let i = 0; i < 80; i++) await Promise.resolve(); await new Promise(r => setImmediate(r)); }

let src = fs.readFileSync(APP, 'utf8');
const k = src.lastIndexOf('\n})();');
src = src.slice(0, k) + '\nwindow.__k = { chay: function (c) { return eval(c); } };' + src.slice(k);
const khoMoi = () => { const m = {}; return { getItem: x => (x in m ? m[x] : null), setItem: (x, v) => { m[x] = String(v); }, removeItem: x => { delete m[x]; }, key: i => Object.keys(m)[i] || null, get length() { return Object.keys(m).length; } }; };
const traLoi = (status, obj) => { const t = JSON.stringify(obj); return { ok: status < 300, status, text: () => Promise.resolve(t), json: () => Promise.resolve(obj) }; };

const dong = (o) => Object.assign({ name: 'b1', phieu: 'GIA-1', bep: 'Bếp Pastry', loai: 'Mới', lan: 1, trang_thai: 'Đã in', creation: '2026-12-22 09:00',
  in_luc: '2026-12-22 09:01', loi: '', can: '2026-12-23', ai: 'Sales, Người Thử', huy: 0, so_mon: 3, mon: '1 x Bánh Thử; 2 x Kem Thử', anh: '/files/a.jpg' }, o || {});
const kqMau = () => ({ ngay: '2026-12-22', duoc_cai: 1, hop: { mau: 'xanh', chu: 'Chương trình in đang chạy', luc: '', tim_thay: ['192.168.1.50', '192.168.1.51'], co_khoa: 1 },
  may: [{ bep: 'Bếp Pastry', bat: 1, ip: '192.168.1.50', cong: 9100, keu: 1 }, { bep: 'Bếp Baker', bat: 0, ip: '', cong: 9100, keu: 1 }, { bep: 'Bếp Lab', bat: 0, ip: '', cong: 9100, keu: 1 }],
  ds: [dong(), dong({ name: 'b2', phieu: 'GIA-2', trang_thai: 'Chờ in', loi: 'Máy in hết giấy', in_luc: '' }), dong({ name: 'b3', phieu: 'GIA-3', bep: 'Bếp Baker', loai: 'Huỷ', mon: '1 x Bánh Mì Thử', so_mon: 1, anh: '' })] });

process.on('unhandledRejection', () => {});
(async () => {
  const tl = dom.taiLieuGia(), goi = [], tin = [];
  tl.addEventListener = () => {}; tl.readyState = 'loading';
  if (!tl.head) tl.head = tl.createElement('head');
  if (!tl.documentElement) tl.documentElement = tl.createElement('html');
  const vgb = tl.createElement('div'); vgb.id = 'vgb'; tl.body.appendChild(vgb);
  let kq = kqMau(), loi = null, giu = null;
  const g = { console: { log() {}, warn() {}, error() {}, info() {} }, document: tl,
    navigator: { userAgent: 'node', onLine: true, clipboard: { writeText: () => Promise.resolve() } },
    location: { href: 'https://app.x/bep', pathname: '/bep', hostname: 'app.x', search: '', hash: '', origin: 'https://app.x', replace() {}, reload() {} },
    history: { pushState() {}, replaceState() {}, back() {}, state: null }, frappe: { session: { user: 'bep@vagabond.invalid' }, csrf_token: 'x' },
    localStorage: khoMoi(), sessionStorage: khoMoi(), setTimeout: () => 0, clearTimeout() {}, setInterval: () => 0, clearInterval() {},
    requestAnimationFrame: f => f(), matchMedia: () => ({ matches: false, addEventListener() {}, addListener() {} }),
    addEventListener() {}, removeEventListener() {}, getComputedStyle: () => ({}), URL, URLSearchParams, Blob, Intl, TextEncoder, AbortController };
  g.window = g; g.self = g; g.__tin = tin;
  g.fetch = (url, o) => {
    const m = String(url).replace(/^.*\/api\/method\//, '').split('?')[0];
    if (m === 'frappe.auth.get_logged_user') return Promise.resolve(traLoi(200, { message: 'bep@vagabond.invalid' }));
    if (m === 'frappe.client.get_list') return Promise.resolve(traLoi(200, { message: [] }));
    if (m.indexOf('vagabond.in_bep.') !== 0) return Promise.resolve(traLoi(200, { message: {} }));
    const ham = m.split('.').pop();
    goi.push([ham, JSON.parse((o && o.body) || '{}')]);
    if (loi) return Promise.resolve(traLoi(417, { exc_type: 'ValidationError', _server_messages: JSON.stringify([JSON.stringify({ message: loi })]) }));
    const ra = traLoi(200, { message: ham === 'danh_sach' ? JSON.parse(JSON.stringify(kq)) : ham === 'tao_khoa' ? { khoa: 'KHOA-GIA' } : { cau: 'xong ' + ham } });
    return giu ? new Promise(xong => giu.push(() => xong(ra))) : Promise.resolve(ra);
  };
  vm.createContext(g); new vm.Script(src, { filename: 'app_bep.js' }).runInContext(g);
  const chay = c => g.__k.chay(c);
  chay('toast = function (m) { window.__tin.push(String(m)); }; S.user = "bep@vagabond.invalid"; S.roles = ["Manufacturing Manager"];');
  const homNay = chay('today()'), lui = n => chay('ngayCong(today(), -' + n + ')');
  const html = () => tl.getElementById('vgbBody').innerHTML;
  const tieuDe = () => tl.title;
  const bam = async sel => { const el = tl.querySelector(sel); assert(el, 'thiếu ' + sel); el.click(); await nghi(); await nghi(); };
  const cham = sel => { const ds = tl.querySelectorAll(sel); assert(ds.length, 'có ' + sel); ds.forEach(el => { const m = /(?:min-)?height:\s*(\d+)px/.exec(el.getAttribute('style') || ''); assert(m && +m[1] >= 44, sel + ' cao từ 44'); }); };
  const chuNho = () => assert.deepEqual((html().match(/font-size:\s*[\d.]+px/g) || []).map(x => parseFloat(x.slice(10))).filter(x => x < 13), [], 'chữ từ 13 điểm');
  /* Hộp hỏi lại là confirmSheet thật: bấm nút đồng ý hoặc Huỷ trên hộp. */
  const tra = async (dongY) => { await bam(dongY ? '[data-y]' : '[data-n]'); };

  /* 1. Danh sách. */
  chay('reset(scrHome)'); await nghi();
  chay("vgbGo('BILLBEP')");
  assert(html().includes('Đang đọc danh sách bill'), 'trạng thái đang tải');
  await nghi(); await nghi();
  assert.deepEqual(goi, [['danh_sach', { ngay: homNay }]], 'vào màn hỏi máy chủ đúng một lần, ngày hôm nay');
  assert.equal(tl.querySelectorAll('[data-bblai]').length, 2, 'bill đang chờ không có nút In lại');
  assert(html().includes('Chưa in được') && html().includes('Máy in hết giấy'), 'bill kẹt nói lý do');
  assert(html().includes('HUỶ: 1 x Bánh Mì Thử') && html().includes('và 1 món nữa'), 'dòng huỷ và số món còn lại');
  assert(html().includes('src="/files/a.jpg"') && html().includes('immp'), 'có ảnh món, món chưa ảnh có ô bánh');
  assert(html().includes('Phiếu mới tự ra giấy ở Bếp Pastry.'), 'chỉ nêu bếp đang bật');
  assert(/data-dscc="tt\|Đã in"[^>]*>Đã in <b>2</.test(html()), 'chip đếm 2 bill đã in');
  cham('[data-bblai]'); cham('#bbCai'); chuNho();
  await bam('[data-dscc="tt|Đã in"]');
  assert(html().includes('>2 bill<') && !html().includes('hết giấy'), 'lọc trạng thái');
  assert(/data-dscc="tt\|Chờ in"[^>]*>Chờ in <b>1</.test(html()), 'chip khác vẫn đếm đúng');
  await bam('[data-dscc="bep|Bếp Baker"]');
  assert(html().includes('>1 bill<'), 'lọc chồng hai họ chip');
  await bam('[data-dscc="tt|"]'); await bam('[data-dscc="bep|"]');
  const truoc = goi.length;
  await bam('[data-dscc="ngay|6"]');
  assert.deepEqual(goi.slice(truoc), [['danh_sach', { ngay: lui(6) }]], '7 ngày gồm hôm nay');
  /* Đổi 30 ngày rồi Hôm nay khi máy chủ chưa đáp: lời đáp của lần bấm trước về SAU không vẽ đè. */
  giu = [];
  await bam('[data-dscc="ngay|29"]');
  assert(html().includes('Đang đọc'), 'đổi ngày thì hiện đang đọc');
  const cu = giu; giu = [];
  const lan2 = kqMau(); lan2.ds = [dong({ phieu: 'GIA-MOI' })]; kq = lan2;
  chay("BB.ngay = '0'; scrBillBep()"); await nghi();
  giu.forEach(f => f()); await nghi(); await nghi();
  assert(html().includes('GIA-MOI'), 'hiện lần bấm sau');
  cu.forEach(f => f()); await nghi(); await nghi();
  assert(html().includes('GIA-MOI') && !html().includes('GIA-2'), 'lời đáp cũ không vẽ đè');
  giu = null; kq = kqMau(); await bam('[data-dscc="ngay|0"]');
  /* 2. In lại. */
  let n = goi.length; await bam('[data-bblai="b1"]'); assert.equal(goi.length, n, 'hỏi trước khi in');
  await tra(false); assert.equal(goi.length, n, 'không đồng ý thì không in');
  await bam('[data-bblai="b1"]'); await tra(true);
  assert.deepEqual(goi[n], ['in_lai', { ten: 'b1' }]); assert(tin.includes('xong in_lai'));
  assert.equal(goi[n + 1][0], 'danh_sach', 'in lại xong thì đọc lại danh sách');
  /* Bấm In lại rồi sang màn khác khi máy chủ chưa đáp: không bị kéo về Bill bếp. */
  giu = []; await bam('[data-bblai="b1"]'); await tra(true);
  chay('go(function scrKhac() { frame("Màn khác", "<div>dang o man khac</div>"); })'); await nghi();
  n = goi.length; giu.forEach(f => f()); giu = null; await nghi(); await nghi();
  assert(html().includes('dang o man khac'), 'vẫn ở màn khác'); assert.equal(goi.length, n, 'không đọc lại danh sách');
  chay('back()'); await nghi(); await nghi(); assert(html().includes('GIA-1'), 'quay lại thấy danh sách');
  /* 3. Mất kết nối, rỗng, lỗi, không quyền. */
  kq = kqMau(); kq.hop.mau = 'do'; kq.hop.chu = 'Chương trình in mất kết nối'; kq.ds = []; kq.duoc_cai = 0;
  chay('scrBillBep()'); await nghi(); await nghi();
  assert(html().includes('mất kết nối') && html().includes('đọc phiếu trên Zalo') && html().includes('Chưa có bill nào'), 'mất kết nối và rỗng');
  assert(!tl.getElementById('bbCai'), 'không quyền thì không có nút cài đặt');
  loi = 'Mạng hỏng'; chay('scrBillBep()'); await nghi(); await nghi(); assert(html().includes('Mạng hỏng') && tl.getElementById('bbThu'), 'lỗi có nút thử lại');
  loi = null; kq = kqMau(); await bam('#bbThu'); assert(html().includes('GIA-1'), 'thử lại được');
  /* 4. Cài đặt. */
  await bam('#bbCai'); assert(/Cài đặt máy in bếp/.test(tieuDe()), 'mở màn cài đặt');
  cham('[data-bbluu]'); cham('[data-bbthu]'); cham('[data-bbip]'); cham('#bbKhoa'); cham('label'); chuNho();
  assert.equal(tl.querySelectorAll('[data-bbthu]').length, 1, 'chỉ bếp đang bật có In thử');
  await bam('[data-bbchon="1|192.168.1.51"]');
  assert.equal(tl.querySelector('[data-bbip="1"]').value, '192.168.1.51', 'chạm địa chỉ là điền');
  tl.querySelector('[data-bbbat="1"]').checked = true; tl.querySelector('[data-bbkeu="1"]').checked = false;
  n = goi.length; await bam('[data-bbluu="1"]');
  assert.deepEqual(goi[n], ['luu_may', { bep: 'Bếp Baker', ip: '192.168.1.51', bat: 1, keu: 0 }]);
  n = goi.length; await bam('[data-bbthu="0"]'); assert.deepEqual(goi[n], ['in_thu', { bep: 'Bếp Pastry' }]);
  n = goi.length; await bam('#bbKhoa'); await tra(false); assert.equal(goi.length, n, 'đổi khoá đang dùng phải hỏi');
  await bam('#bbKhoa'); await tra(true); assert.equal(tl.querySelector('#bbKhoaO').value, 'KHOA-GIA', 'hiện khoá');
  chay('back()'); await nghi(); await nghi(); assert(/^Bill bếp/.test(tieuDe()), 'lùi về Bill bếp');
})().then(() => process.exit(0)).catch(e => { console.error(e); process.exit(1); });
