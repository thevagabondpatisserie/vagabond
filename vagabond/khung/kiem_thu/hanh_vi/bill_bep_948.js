/* v948 Bill bếp: chạy handler THẬT của màn (cuối 27-in-ngam.js) trong node, máy chủ giả.
   Chốt: chip đếm đúng và lọc đúng, mỗi dòng có chip trạng thái và ảnh món; In lại hỏi trước rồi gọi đúng bill;
   chương trình in mất kết nối thì đầu màn nói rõ; cài đặt gửi đúng bếp, đúng ô, chọn được địa chỉ tìm thấy;
   người không có quyền không thấy nút cài; ba trạng thái tải, rỗng, lỗi có câu chữ; chuẩn chạm. */
'use strict';
const fs = require('fs'), path = require('path'), vm = require('vm'), assert = require('assert');
const dom = require('./dom_gia.js');
const BEP = path.resolve(__dirname, '../../../public/js/bep');
const doc = n => fs.readFileSync(path.join(BEP, n), 'utf8');
const lay = (s, ten) => { const i = s.indexOf('function ' + ten + '('); assert(i >= 0, 'thấy ' + ten); const j = s.indexOf('\n}', i); return s.slice(i, j + 2); };
const KHUON = doc('15-khuon-danh-sach.js'), QUAY = doc('09-tinh-tien-quay.js'), NEN = doc('00-nen.js'), DS = doc('08-doanh-so-sales.js');
const IN = doc('27-in-ngam.js'), PHAN = IN.slice(IN.indexOf('var BB = '));
async function nghi() { for (let i = 0; i < 12; i++) await Promise.resolve(); await new Promise(r => setImmediate(r)); }

const dong = (o) => Object.assign({ name: 'b1', phieu: 'GIA-1', bep: 'Bếp Pastry', loai: 'Mới', lan: 1, trang_thai: 'Đã in', creation: '2026-12-22 09:00',
  in_luc: '2026-12-22 09:01', loi: '', can: '2026-12-23', ai: 'Sales, Người Thử', huy: 0, so_mon: 3, mon: '1 x Bánh Thử; 2 x Kem Thử', anh: '/files/a.jpg' }, o || {});
const kqMau = () => ({ ngay: '2026-12-22', duoc_cai: 1, hop: { mau: 'xanh', chu: 'Chương trình in đang chạy', luc: '', tim_thay: ['192.168.1.50', '192.168.1.51'], co_khoa: 1 },
  may: [{ bep: 'Bếp Pastry', bat: 1, ip: '192.168.1.50', cong: 9100, keu: 1 }, { bep: 'Bếp Baker', bat: 0, ip: '', cong: 9100, keu: 1 }, { bep: 'Bếp Lab', bat: 0, ip: '', cong: 9100, keu: 1 }],
  ds: [dong(), dong({ name: 'b2', phieu: 'GIA-2', trang_thai: 'Chờ in', loi: 'Máy in hết giấy', in_luc: '' }), dong({ name: 'b3', phieu: 'GIA-3', bep: 'Bếp Baker', loai: 'Huỷ', mon: '1 x Bánh Mì Thử', so_mon: 1, anh: '' })] });

(async () => {
  const tl = dom.taiLieuGia(), goi = [], tin = [], di = [];
  const vgb = tl.createElement('div'); tl.body.appendChild(vgb);
  let kq = kqMau(), loi = null, dongY = true;
  const g = { console, JSON, Math, Number, String, Object, Array, Promise, Error, RegExp, Date, parseInt, parseFloat, isNaN, document: tl, navigator: { clipboard: { writeText: () => Promise.resolve() } } };
  g.window = g;
  vm.createContext(g);
  g.__api = async (m, a) => { goi.push([m.split('.').pop(), JSON.parse(JSON.stringify(a || {}))]); if (loi) throw new Error(loi);
    return m.endsWith('danh_sach') ? JSON.parse(JSON.stringify(kq)) : m.endsWith('tao_khoa') ? { khoa: 'KHOA-GIA' } : { cau: 'xong ' + m.split('.').pop() }; };
  g.__vgb = vgb; g.__tin = tin; g.__di = di; g.__dongY = () => dongY;
  vm.runInContext([
    'function h(s) { return String(s == null ? "" : s).replace(/&/g,"&amp;").replace(/</g,"&lt;").replace(/"/g,"&quot;"); }',
    'function money(n) { return String(n); } function busy() {} function toast(s) { __tin.push(s); } function errMsg(e) { return e.message; }',
    'function api(m, a) { return __api(m, a); } function today() { return "2026-12-22"; } function vgbManNay() { return function () { return true; }; }',
    'function dmy(i) { var p = String(i).slice(0, 10).split("-"); return p[2] + "/" + p[1] + "/" + p[0]; }',
    'function frame(t, b) { __vgb.innerHTML = "<div id=\\"vgbBody\\">" + b + "</div>"; }',
    'function go(f) { __di.push(f.name); return f(); } function confirmSheet() { return Promise.resolve(__dongY()); }',
    'function vgbKhop(kho, tim) { return kho.join(" ").toLowerCase().indexOf(String(tim).toLowerCase()) >= 0; }',
    'function ngayCong(iso, b) { var d = new Date(iso + "T00:00:00Z"); d.setUTCDate(d.getUTCDate() + b); return d.toISOString().slice(0, 10); }',
    lay(NEN, 'anhMon'), lay(QUAY, 'posChipNut'), KHUON.slice(KHUON.indexOf('var DS_KY =')).split('/* v617')[0],
    lay(KHUON, 'dsCongCu'), lay(KHUON, 'dsCongCuNoi'), lay(KHUON, 'dsDemTheo'),
    fs.readdirSync(BEP).map(doc).filter(s => s.includes('function kmHangChip(')).map(s => lay(s, 'kmHangChip'))[0],
    PHAN].join('\n'), g);
  const html = () => tl.getElementById('vgbBody').innerHTML;
  const bam = async sel => { const el = tl.querySelector(sel); assert(el, 'thiếu ' + sel); el.click(); await nghi(); await nghi(); };
  const cham = (sel) => tl.querySelectorAll(sel).forEach(el => { const m = /(?:min-)?height:\s*(\d+)px/.exec(el.getAttribute('style') || ''); assert(m && +m[1] >= 44, sel + ' cao từ 44'); });
  const chuNho = () => assert.deepEqual((html().match(/font-size:\s*[\d.]+px/g) || []).map(x => parseFloat(x.slice(10))).filter(x => x < 13), [], 'chữ từ 13 điểm');

  /* 1. Danh sách. */
  const cho = g.scrBillBep();
  assert(html().includes('Đang đọc danh sách bill'), 'trạng thái đang tải');
  await cho; await nghi();
  assert.deepEqual(goi[0], ['danh_sach', { ngay: '2026-12-22' }]);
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
  assert.deepEqual(goi.slice(truoc), [['danh_sach', { ngay: '2026-12-16' }]], '7 ngày gồm hôm nay');
  /* 2. In lại. */
  dongY = false; let n = goi.length; await bam('[data-bblai="b1"]'); assert.equal(goi.length, n, 'không đồng ý thì không in');
  dongY = true; await bam('[data-bblai="b1"]');
  assert.deepEqual(goi[n], ['in_lai', { ten: 'b1' }]); assert(tin.includes('xong in_lai'));
  /* 3. Mất kết nối, rỗng, lỗi, không quyền. */
  kq = kqMau(); kq.hop.mau = 'do'; kq.hop.chu = 'Chương trình in mất kết nối'; kq.ds = []; kq.duoc_cai = 0;
  await g.scrBillBep();
  assert(html().includes('mất kết nối') && html().includes('đọc phiếu trên Zalo') && html().includes('Chưa có bill nào'), 'mất kết nối và rỗng');
  assert(!tl.getElementById('bbCai'), 'không quyền thì không có nút cài đặt');
  loi = 'Mạng hỏng'; await g.scrBillBep(); assert(html().includes('Mạng hỏng') && tl.getElementById('bbThu'), 'lỗi có nút thử lại');
  loi = null; kq = kqMau(); await bam('#bbThu'); assert(html().includes('GIA-1'), 'thử lại được');
  /* 4. Cài đặt. */
  await bam('#bbCai'); assert.deepEqual(di, ['scrBillBepCai']);
  cham('[data-bbluu]'); cham('[data-bbthu]'); cham('[data-bbip]'); cham('#bbKhoa'); cham('#vgbBody label'); chuNho();
  assert.equal(tl.querySelectorAll('[data-bbthu]').length, 1, 'chỉ bếp đang bật có In thử');
  await bam('[data-bbchon="1|192.168.1.51"]');
  assert.equal(tl.querySelector('[data-bbip="1"]').value, '192.168.1.51', 'chạm địa chỉ là điền');
  tl.querySelector('[data-bbbat="1"]').checked = true; tl.querySelector('[data-bbkeu="1"]').checked = false;
  n = goi.length; await bam('[data-bbluu="1"]');
  assert.deepEqual(goi[n], ['luu_may', { bep: 'Bếp Baker', ip: '192.168.1.51', bat: 1, keu: 0 }]);
  n = goi.length; await bam('[data-bbthu="0"]'); assert.deepEqual(goi[n], ['in_thu', { bep: 'Bếp Pastry' }]);
  dongY = false; n = goi.length; await bam('#bbKhoa'); assert.equal(goi.length, n, 'đổi khoá đang dùng phải hỏi');
  dongY = true; await bam('#bbKhoa'); assert.equal(tl.querySelector('#bbKhoaO').value, 'KHOA-GIA', 'hiện khoá');
})().catch(e => { console.error(e); process.exit(1); });
