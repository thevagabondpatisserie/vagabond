/* v977: chạy THẬT mã trang supplier (templates/cong_ncc.html) và thẻ Đối chiếu công nợ của màn Công nợ
   phải trả trên trình duyệt giả. Dữ liệu giả. */
'use strict';
const fs = require('fs'), path = require('path'), vm = require('vm'), assert = require('assert');
const dom = require('./dom_gia');
const GOC = path.join(__dirname, '..', '..', '..');
const doc = (p) => fs.readFileSync(path.join(GOC, p), 'utf8');
const nghi = async () => { for (let i = 0; i < 6; i++) await new Promise((r) => setImmediate(r)); };
const MA = 'abcdef1234-' + 'a'.repeat(40);
const dongHd = { ngay: '2026-11-02', ngay_goc: '2026-11-01', loai: 'Hoá đơn', ma: 'HDM-1', so_hd: '<b>123', phat_sinh: 5000000, thanh_toan: 0, dieu_chinh: 0 };
const khoi = () => [{ tien_te: 'VND', dau: 0, phat_sinh: 5000000, thanh_toan: 0, dieu_chinh: 0, cuoi: 5000000, dong: [dongHd] }];
const BB = (them) => Object.assign({ ma: 'BB1', ten_ky: 'Năm 2026', tu: '2026-01-01', den: '2026-12-31', han: '2027-01-05', tt: 'Đã gửi', cong_ty: 'Công ty Mẫu', phan_hoi: '', het_ky: 1,
  khoi: khoi(), dau: 'DAU1', luc: '2027-01-02 09:14', tra_loi_luc: '', ten_nguoi: '', chuc_vu: '', so_ncc: '', ghi_chu: '', tep: [] }, them || {});

/* ---------- trang supplier ---------- */
function trang(traLoi, hash) {
  const js = doc('templates/cong_ncc.html').match(/<script>([\s\S]*)<\/script>/)[1];
  const o = {}, nghe = {}, goi = [];
  let khung = '', dong = null;
  const the = (k) => o[k] || (o[k] = { innerHTML: '', textContent: '', focus() {}, click() {}, querySelector: () => null });
  const goc = { set innerHTML(v) { khung = v; Object.keys(o).forEach((k) => delete o[k]); }, get innerHTML() { return khung; }, addEventListener(t, f) { nghe[t] = f; },
    querySelector: (s) => { const m = s.match(/\[(data-[a-z]+)\]/); return m ? (khung.includes(m[1] + '=') ? the(s) : null) : khung.includes('<' + s) ? (dong = { querySelector: () => ({ value: 'a@example.com' }) }) : null; } };
  const hop = { document: { getElementById: () => goc, hidden: false, createElement: () => ({ click() { hop.taiVe = 1; }, remove() {} }), body: { appendChild() {} } }, location: { hash: hash == null ? '#' + MA + '.BB1' : hash }, history: { replaceState(a, b, u) { hop.location.hash = u; } },
    fetch: async (u, x) => { goi.push([u.split('cong_ncc.')[1], x]); const r = traLoi(u.split('cong_ncc.')[1], x.body && typeof x.body === 'string' ? JSON.parse(x.body) : x.body); return { ok: !r.http, status: r.http || 200, json: async () => ({ message: r }) }; },
    FormData: class { constructor() { this.d = {}; } append(k, v) { this.d[k] = v; } }, setInterval(f) { hop.nhip = f; }, addEventListener(t, f) { nghe[t] = f; }, console };
  hop.window = hop;
  vm.runInNewContext(js, hop);
  const bam = (a, v) => nghe.click({ target: { closest: (s) => s === '[' + a + ']' ? { getAttribute: () => v } : null } });
  const go = (ten, v) => nghe.input({ target: { closest: (s) => s === '[data-o]' ? { getAttribute: () => ten, value: v } : null } });
  const gui = (f) => nghe.submit({ preventDefault() {}, target: { closest: () => ({ getAttribute: () => f }) } });
  return { hop, goi, bam, go, gui, nghe, get html() { return khung; }, get ds() { return the('[data-ds]').innerHTML; }, get dong() { return dong; } };
}

/* ---------- thẻ trên app ---------- */
async function app(api, tim) {
  const document = dom.taiLieuGia(), root = document.createElement('div'), goi = [], mo = [], tin = [];
  root.id = 'vgb'; document.body.appendChild(root);
  const g = { document, root, console, Promise, JSON, Math, Number, String, Object, Array, Date, Error, RegExp, parseInt, parseFloat, setTimeout, clearTimeout, URLSearchParams, encodeURIComponent,
    location: { href: 'https://app/cong-no-phai-tra', pathname: '/cong-no-phai-tra', hostname: 'app', search: tim || '', hash: '' }, history: { pushState() {}, replaceState() {}, back() {} }, requestAnimationFrame: (f) => f(), navigator: { clipboard: { writeText: async (x) => tin.push('chep:' + x) } },
    frappe: { session: { user: 'thu' } }, h: (s) => String(s == null ? '' : s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/"/g, '&quot;'), money: (n) => String(n), ngayNgan: String, toast: (x) => tin.push(x), busy() {}, baoTin: (x) => tin.push(x), dSkin() {}, errMsg: (e) => e.message,
    posChipNut: (a, n, c) => '<button ' + a + (c ? ' data-chon="1"' : '') + '>' + n + '</button>', kmHangChip: (s) => '<div>' + s + '</div>', hsChip: (c) => '[' + c + ']', confirmSheet: async () => true, hsCoQuyenCanCoc: () => false, hasRole: () => true,
    open: (u) => mo.push(u), sheet() {}, api: async (m, a) => { goi.push([m.split('.').pop(), a]); const r = api(m.split('.').pop(), a); if (r instanceof Error) throw r; return r; } };
  g.window = g; vm.createContext(g);
  vm.runInContext(doc('public/js/bep/01-khung-app.js'), g); vm.runInContext(doc('public/js/bep/15-khuon-danh-sach.js'), g);
  const h7 = doc('public/js/bep/07-hop-thoai.js'); vm.runInContext(h7.slice(h7.indexOf('function hopKhung'), h7.indexOf('/* Chon mot')), g);
  const s = doc('public/js/bep/16-mua-hang.js'); vm.runInContext(s.slice(s.indexOf('/* Công nợ NCC:'), s.indexOf('/* ---------------- Hoa don ban ra')), g);
  g.render = () => {}; vm.runInContext('S.stack = [scrNoPhaiTra]; S.duong = [""]; S.cuon = [0];', g);
  await g.scrNoPhaiTra(); await nghi();
  return { g, root, document, goi, mo, tin, async bam(sel) { const el = document.querySelector ? document.body.querySelector(sel) : root.querySelector(sel); assert(el, 'không thấy ' + sel); el.dispatchEvent(dom.suKien('click', {}, el)); await nghi(); } };
}

(async () => {
  let bb = BB();
  let t = trang((ten) => ten === 'du_lieu' ? { ok: 1, ten: '<img src=x>', kenh: [{ k: 'email', noi: 'ke***@example.com' }, { k: 'zalo', noi: '090 *** 111' }], bb, ds: [{ ma: 'BB1', ten: 'Năm 2026', tt: bb.tt }] } : ten === 'gui_ma' ? { ok: 1, noi: '090 *** 111' } : ten === 'xac_nhan' ? { ok: 0, ly_do: 'so_doi', bb: BB({ dau: 'DAU2' }) } : {});
  await nghi();
  assert(!t.html.includes('<img src=x') && t.html.includes('&lt;img'), 'tên nhà cung cấp phải thoát ký tự');
  assert(!t.ds.includes('<b>123') && t.ds.includes('&lt;b&gt;123'), 'số hoá đơn phải thoát ký tự');
  assert(t.html.includes('5.000.000<span class="dv"> đ</span>') && t.ds.includes('+5.000.000<span class="dv"> đ</span>'), 'có số tiền, chữ đ nằm riêng để nhỏ hơn số');
  assert(t.goi.every((x) => x[1].method === 'POST' && x[1].credentials === 'omit' && !x[0].includes('abcdef')), 'mã link không nằm trên đường gọi, không gửi cookie');
  t.bam('data-mo', 'xac'); t.go('ten', 'Người Mẫu'); t.go('cv', 'Kế toán');
  assert(t.html.includes('Nhận mã xác nhận qua email') && !t.html.includes('Xác nhận số này'), 'chưa có mã thì chưa có nút xác nhận');
  t.bam('data-kenh', 'zalo'); t.gui('xac'); t.gui('xac'); await nghi();
  assert.deepStrictEqual(t.goi.filter((g) => g[0] === 'gui_ma').map((g) => JSON.parse(g[1].body)), [{ ma: MA, bb: 'BB1', dau: 'DAU1', kenh: 'zalo' }], 'bấm hai lần chỉ xin một mã, đúng nơi nhận đã chọn');
  assert(!t.goi.some((g) => g[0] === 'xac_nhan') && t.html.includes('090 *** 111') && t.html.includes('data-o="ma"'), 'gửi mã rồi mới hỏi mã, chưa xác nhận gì');
  t.go('ma', '123 456'); t.gui('xac'); t.gui('xac'); await nghi();
  let x = t.goi.filter((g) => g[0] === 'xac_nhan');
  assert.strictEqual(x.length, 1, 'bấm hai lần chỉ gửi một');
  assert.deepStrictEqual(JSON.parse(x[0][1].body), { ma: MA, bb: 'BB1', dau: 'DAU1', ten_nguoi: 'Người Mẫu', chuc_vu: 'Kế toán', kenh: 'zalo', ma_so: '123 456' });
  assert(t.html.includes('Số vừa đổi') && t.html.includes('Người Mẫu'), 'số đổi thì báo và giữ chữ đã gõ');
  assert(t.html.includes('Nhận mã xác nhận qua Zalo') && !t.html.includes('data-o="ma"'), 'số đổi thì mã cũ bỏ, phải xin mã mới');
  t.gui('xac'); await nghi(); t.go('ma', '654321'); t.gui('xac'); await nghi();
  assert.strictEqual(JSON.parse(t.goi.filter((g) => g[0] === 'xac_nhan')[1][1].body).dau, 'DAU2', 'lần sau gửi dấu mới');
  let n = t.goi.length; t.hop.nhip(); await nghi();
  assert.strictEqual(t.goi.length, n, 'đang gõ thì không tự tải lại');
  t.bam('data-huy'); t.hop.nhip(); await nghi();
  assert.strictEqual(t.goi.length, n + 1, 'mỗi phút tự lấy số mới');

  t = trang((ten) => ten === 'du_lieu' ? { ok: 1, ten: 'A', kenh: [], bb: BB(), ds: [{ ma: 'BB1', ten: 'Năm 2026' }] } : {}); await nghi();
  t.bam('data-mo', 'xac');
  assert(t.html.includes('chưa duyệt nơi nhận mã') && !t.html.includes('type="submit"'), 'chưa có nơi nhận mã đã duyệt thì không có nút nào xác nhận được');
  t = trang((ten) => ten === 'du_lieu' ? { ok: 1, ten: 'A', kenh: [], bb: BB({ tt: 'Đã xác nhận', ten_nguoi: 'X' }), ds: [{ ma: 'BB1', ten: 'Năm 2026' }] } : { ok: 1, bb: BB({ tt: 'Có lệch' }) }); await nghi();
  t.bam('data-mo', 'gia'); assert(!t.goi.some((g) => g[0] === 'khong_phai_toi'), 'báo không phải họ thì hỏi lại trước');
  t.bam('data-gia'); await nghi();
  assert(t.goi.some((g) => g[0] === 'khong_phai_toi') && t.html.includes('Đã báo chênh lệch'), 'báo xong thì mở lại');
  t = trang((ten) => ten === 'du_lieu' ? { ok: 1, ten: 'A', bb: BB({ het_ky: 0 }), ds: [{ ma: 'BB1', ten: 'Năm 2026' }, { ma: 'BB0', ten: 'Năm 2025' }] } : { ok: 1, bb: BB({ tt: 'Có lệch', so_ncc: '0', ghi_chu: '<u>' }) });
  await nghi();
  assert(!t.html.includes('data-mo="xac"') && t.html.includes('data-mo="lech"') && t.html.includes('data-ky="BB0"'), 'chưa hết kỳ: báo lệch được, chưa xác nhận được');
  assert(/<button[^>]* disabled>Xác nhận công nợ</.test(t.html) && t.html.includes('từ ngày 01/01/2027'), 'chưa hết kỳ: nút xác nhận vẫn hiện, khoá, ghi ngày mở');
  t.bam('data-mo', 'lech'); t.gui('lech'); await nghi();
  assert(t.html.includes('Số quý công ty báo: <b>0<span class="dv"> đ') && !t.html.includes('<u>'), 'số 0 vẫn hiện, ghi chú thoát ký tự');
  t.bam('data-mo', 'lech'); let oSo = { value: '12500000' };
  t.nghe.change({ target: { closest: (x) => x === '[data-o="so"]' ? oSo : null } });
  assert.strictEqual(oSo.value, '12.500.000', 'số vừa gõ có dấu chấm hàng nghìn');
  /* v1059: biên bản PDF đi cùng lời báo lệch trong một lần gửi */
  const chonTep = (f) => t.nghe.change({ target: { closest: (x) => x === '[data-teplech]' ? { files: [f] } : null } });
  let hongTep = 1;
  t = trang((ten) => ten === 'du_lieu' ? { ok: 1, ten: 'A', bb: BB({ het_ky: 0 }), ds: [{ ma: 'BB1', ten: 'Năm 2026' }, { ma: 'BB0', ten: 'Năm 2025' }] } : hongTep ? { ok: 0, ly_do: 'tep_sai', cau: 'Tệp PDF này không mở được.' } : { ok: 1, bb: BB({ tt: 'Có lệch' }) }); await nghi();
  t.bam('data-mo', 'lech'); t.go('ten', 'Người Mẫu');
  chonTep({ name: 'to.pdf', size: 8 * 1024 * 1024 + 1 });
  assert(t.html.includes('Tệp quá lớn') && !t.html.includes('to.pdf'), 'tệp quá 8 MB báo ngay, không đính kèm');
  chonTep({ name: '<b>bien-ban.pdf', size: 9 });
  assert(t.html.includes('&lt;b&gt;bien-ban.pdf') && !t.html.includes('Tệp quá lớn') && t.html.includes('value="Người Mẫu"') && !t.goi.some((g) => g[0] !== 'du_lieu'), 'chọn tệp thì hiện tên, chưa gửi, giữ chữ đã gõ');
  t.gui('lech'); t.gui('lech'); await nghi();
  let bl = t.goi.filter((g) => g[0] === 'bao_lech');
  assert.strictEqual(bl.length, 1, 'bấm hai lần chỉ gửi một');
  assert(bl[0][1].body.d.tep.name === '<b>bien-ban.pdf' && bl[0][1].body.d.ten_nguoi === 'Người Mẫu' && bl[0][1].body.d.ma === MA && !t.goi.some((g) => g[0] === 'nop_tep'), 'tệp và lời báo đi chung một lần gửi');
  assert(t.html.includes('không mở được') && t.html.includes('data-form="lech"') && t.html.includes('bien-ban.pdf'), 'tệp hỏng: báo lỗi, giữ nguyên ô đang điền');
  t.bam('data-boteplech'); assert(!t.html.includes('bien-ban.pdf'), 'bỏ tệp');
  chonTep({ name: 'dung.pdf', size: 9 }); hongTep = 0; t.gui('lech'); await nghi();
  assert(t.html.includes('gửi tệp dung.pdf') && !t.html.includes('data-form="lech"'), 'gửi xong thì đóng ô và báo tên tệp');
  t.bam('data-mo', 'lech'); assert(!t.html.includes('dung.pdf'), 'lần báo sau không mang tệp cũ');
  chonTep({ name: 'ky-cu.pdf', size: 9 }); t.bam('data-ky', 'BB0'); await nghi(); t.bam('data-mo', 'lech');
  assert(!t.html.includes('ky-cu.pdf'), 'sang kỳ khác thì không mang tệp của kỳ cũ');
  /* trang mở qua nửa đêm ngày cuối kỳ: nút xác nhận tự mở */
  let het = 0; t = trang(() => ({ ok: 1, ten: 'A', kenh: [], bb: BB({ het_ky: het }), ds: [{ ma: 'BB1', ten: 'Năm 2026' }] })); await nghi();
  het = 1; t.hop.nhip(); await nghi();
  assert(t.html.includes('data-mo="xac"'), 'hết kỳ thì nút mở, không cần tải lại trang');
  /* bảng chứng từ trên laptop: cộng từng cột, theo cả bộ lọc */
  const ct = (loai, them) => Object.assign({ ngay: '2026-11-03', ngay_goc: '', loai, ma: loai, so_hd: '', phat_sinh: 0, thanh_toan: 0, dieu_chinh: 0 }, them);
  const K = Object.assign(khoi()[0], { dong: [ct('Hoá đơn', { phat_sinh: 5000000 }), ct('Hàng trả lại', { phat_sinh: -500000 }), ct('Thanh toán', { thanh_toan: 1000000 })] });
  const cong = () => (t.ds.split('dt cong')[1] || '').replace(/<[^>]+>/g, '|');
  t = trang(() => ({ ok: 1, ten: 'A', bb: BB({ khoi: [K] }), ds: [{ ma: 'BB1', ten: 'Năm 2026' }] })); await nghi();
  assert(/3 chứng từ\|+4\.500\.000\| đ\|+1\.000\.000\|/.test(cong()) && !t.ds.includes('co-dc'), 'cộng đúng từng cột, hàng trả lại trừ ra: ' + cong());
  t = trang(() => ({ ok: 1, ten: 'A', bb: BB({ khoi: [K, Object.assign({}, K, { tien_te: 'USD' })] }), ds: [{ ma: 'BB1', ten: 'Năm 2026' }] })); await nghi();
  assert(t.ds.includes('Phát sinh') && !cong(), 'hai loại tiền thì không cộng chung');
  /* Codex vòng 2: gửi ở kỳ 2026 rồi bấm sang kỳ 2025 lúc chờ mạng, trả lời muộn không được kéo màn về 2026. */
  for (const hong of [0, 1]) {
    let mo;
    t = trang((ten, d) => ten === 'du_lieu' ? { ok: 1, ten: 'A', bb: d.bb === 'BB0' ? BB({ ma: 'BB0', ten_ky: 'Năm 2025', tu: '2025-01-01', den: '2025-12-31' }) : BB(), ds: [{ ma: 'BB1', ten: 'Năm 2026', tt: 'Đã gửi' }, { ma: 'BB0', ten: 'Năm 2025', tt: 'Đã gửi' }] } : {});
    await nghi();
    const goc = t.hop.fetch;
    t.hop.fetch = (u, x) => u.includes('bao_lech') ? new Promise((r, l) => { mo = () => hong ? l(new Error('đứt mạng')) : r({ ok: true, status: 200, json: async () => ({ message: { ok: 1, bb: BB({ tt: 'Có lệch' }) } }) }); }) : goc(u, x);
    t.bam('data-mo', 'lech'); t.go('ten', 'Người Mẫu'); t.gui('lech'); await nghi();
    t.bam('data-ky', 'BB0'); await nghi();
    assert(t.html.includes('<h3>Đối chiếu công nợ, năm 2025'), 'đã sang kỳ 2025');
    mo(); await nghi();
    assert(t.html.includes('<h3>Đối chiếu công nợ, năm 2025') && !t.html.includes('Đã báo chênh lệch') && !t.html.includes('role="alert"'), 'trả lời muộn không đè kỳ đang xem');
    assert(!t.html.includes(' disabled'), 'nút mở khoá lại');
    t.hop.nhip(); await nghi();
    assert.strictEqual(JSON.parse(t.goi[t.goi.length - 1][1].body).bb, 'BB0', 'lần tự tải sau vẫn là kỳ đang xem');
  }
  t = trang(() => ({ ok: 0, ly_do: 'link_sai' })); await nghi();
  assert(t.html.includes('không còn dùng được') && t.html.includes('Nhận mã đăng nhập qua email'), 'link chết thì mời nhập email');
  t = trang(() => { throw new Error('không được gọi'); }, '#linh-tinh'); await nghi();
  assert(t.goi.length === 0 && t.html.includes('Nhận mã đăng nhập qua email'), 'không có mã thì không gọi máy chủ');
  /* đăng nhập bằng email và mã */
  let dsVao = [{ ma: MA, ten: '<i>Bơ', cong_ty: 'Công ty Mẫu' }], sai = 1;
  const vao = (ten) => ten === 'gui_ma_vao' ? { ok: 1, cau: 'Nếu email này có trên hồ sơ' } : ten === 'vao' ? (sai ? { ok: 0, ly_do: 'vao_sai' } : { ok: 1, ds: dsVao }) : { ok: 1, ten: 'A', kenh: [], bb: BB(), ds: [{ ma: 'BB1', ten: 'Năm 2026' }] };
  t = trang(vao, ''); await nghi();
  t.go('em', 'sai'); t.gui('vao'); await nghi();
  assert(t.goi.length === 0 && t.html.includes('Email chưa đúng') && t.html.includes('value="sai"'), 'email sai thì báo, giữ chữ đã gõ');
  t.go('em', ' a@example.com '); t.gui('vao'); t.gui('vao'); await nghi();
  assert.deepStrictEqual(t.goi.map((g) => [g[0], JSON.parse(g[1].body)]), [['gui_ma_vao', { email: 'a@example.com' }]], 'bấm hai lần xin một mã');
  t.go('vm', '12'); t.gui('vaoma'); await nghi();
  assert(t.goi.length === 1 && t.html.includes('Mã gồm 6 số'), 'thiếu số thì chưa gọi');
  t.go('vm', '123 456'); t.gui('vaoma'); await nghi();
  assert(t.html.includes('Mã chưa đúng hoặc đã hết hạn') && !t.goi.some((g) => g[0] === 'du_lieu'), 'mã sai thì chưa vào');
  t.bam('data-vao', 'lai'); await nghi();
  assert.strictEqual(t.goi.filter((g) => g[0] === 'gui_ma_vao').length, 2, 'gửi mã khác');
  sai = 0; t.go('vm', '654321'); t.gui('vaoma'); await nghi();
  assert.deepStrictEqual(JSON.parse(t.goi.filter((g) => g[0] === 'vao')[1][1].body), { email: 'a@example.com', ma_so: '654321' });
  assert(t.html.includes('Đối chiếu công nợ, năm 2026') && t.hop.location.hash === '#' + MA, 'một công ty thì vào thẳng, tải lại trang vẫn còn');
  dsVao = [{ ma: 'zzzzzz1234-' + 'b'.repeat(40), ten: '<i>Bơ', cong_ty: 'B' }, dsVao[0]];
  t = trang(vao, ''); await nghi(); t.go('em', 'a@example.com'); t.gui('vao'); await nghi(); t.go('vm', '654321'); t.gui('vaoma'); await nghi();
  assert(t.html.includes('data-chon="1"') && !t.html.includes('<i>Bơ') && !t.goi.some((g) => g[0] === 'du_lieu'), 'nhiều công ty thì hỏi chọn, tên thoát ký tự');
  assert(t.html.includes('Bên mua: Công ty Mẫu') && !t.html.includes(', với '), 'một nhà cung cấp bán cho hai công ty thì ghi rõ bên mua');
  t.bam('data-chon', '1'); await nghi();
  assert.strictEqual(JSON.parse(t.goi[t.goi.length - 1][1].body).ma, MA, 'vào đúng công ty đã chọn');
  dsVao[0].ten = 'Bơ khác'; t = trang(vao, ''); await nghi(); t.go('em', 'a@example.com'); t.gui('vao'); await nghi(); t.go('vm', '654321'); t.gui('vaoma'); await nghi();
  assert(t.html.includes('Bơ khác') && !t.html.includes('Bên mua'), 'tên khác nhau thì chỉ cần tên');
  t = trang(() => ({ http: 502 })); await nghi();
  assert(t.html.includes('Máy chủ đang bận') && t.html.includes('data-thu'), 'lỗi thì có nút thử lại');

  /* app */
  const HD = { cong_ty: 'CTY', cac_cong_ty: ['CTY'], cac_nhom: [], ngay_doc: '2026-12-22', so_hd: 0, so_ncc: 0, dem: {}, dong: [] };
  const R = { ncc: 'N1', ma: 'N1', ten: '<i>Bơ', nhom: 'NL', chip: 'lech', tong: { VND: { cuoi: 100 } }, bb: 'BB1', gui_luc: '2027-01-02 09:00', han: '2027-01-05', qua_han: 0, xem_luc: '', tra_loi_luc: '2027-01-03 10:00', so_ncc: '0', so_tep: 1, so_lan_gui: 1 };
  const DS = { dong: [R], so: 1, con_nua: false, dem: { tat_ca: 1, lech: 1, chua_gui: 25 }, tong: { VND: 100 }, cong_ty: 'CTY', cac_cong_ty: ['CTY'], cac_nhom: ['NL'], ky: '2026', ten_ky: 'Năm 2026', den: '2026-12-31', het_ky: 1, cac_ky: [{ k: '2026', ten: 'Năm trước' }] };
  const CT = Object.assign({}, R, { cong_ty: 'CTY', ky: '2026', ten_ky: 'Năm 2026', tu: '2026-01-01', den: '2026-12-31', het_ky: 1, khoi: khoi(), email: 'a@example.com', han_moi: '2027-01-08', co_link: 1, nguoi_gui: 'Người Gửi', phan_hoi: '', ten_nguoi: 'Kế Toán Mẫu', chuc_vu: '', ghi_chu: '<u>', tong_luu: null, tep: [{ ma: 'F1', ten: '<s>.pdf', luc: '' }] });
  let lan = 0, loiGui = null;
  const may = (m) => m === 'danh_sach' ? (m = DS) : m === 'chi_tiet' ? CT : m === 'gui_loat' ? (++lan === 1 ? { da_gui: 20, thieu: ['Không Email'], loi: [], con: 5, sau: 'N20' } : { da_gui: 4, thieu: [], loi: [], con: 0, sau: 'N25' }) : m === 'gui' ? (loiGui || { ok: 1 }) : { ok: 1, link: 'https://x/#1' };
  let a = await app((m, x2) => m === 'danh_sach' && x2.trang_thai === 'con_no' ? HD : may(m));
  assert(a.root.innerHTML.includes('data-cntthe="dc"'), 'có hai thẻ trên màn Công nợ phải trả');
  await a.bam('[data-cntthe="dc"]'); await a.g.scrNoPhaiTra(); await nghi();
  assert(a.root.innerHTML.includes('[Có lệch]') && a.root.innerHTML.includes('Số của họ 0 đ') && !a.root.innerHTML.includes('<i>Bơ'), 'dòng có chip, số 0 vẫn hiện, thoát ký tự');
  await a.bam('#dcLoat');
  assert.deepStrictEqual(a.goi.filter((g) => g[0] === 'gui_loat').map((g) => g[1].sau), ['', 'N20'], 'gửi hết các lượt, lượt sau nối từ mã cuối');
  assert(a.tin.some((s) => s.includes('Đã gửi 24') && s.includes('Không Email')), 'báo số đã gửi và ai thiếu email');

  a = await app(may, '?mo=BB1');
  await a.g.scrDoiChieuCt({ ma: 'BB1' }); await nghi();
  assert(a.goi.some((g) => g[0] === 'chi_tiet' && g[1].ma === 'BB1'), 'tin Zalo mở thẳng nhà cung cấp');
  assert(!a.root.innerHTML.match(/<u>|<s>|<i>Bơ/) && a.root.innerHTML.includes('Trả lời và gửi lại'), 'thoát ký tự, nút đúng trạng thái');
  await a.bam('[data-dctep]'); assert(a.mo[0].includes('tai_tep?ma=BB1&tep=F1'));
  await a.bam('#dcGui'); loiGui = new Error('Ghi câu trả lời'); await a.bam('[data-dcgui="email"]');
  assert(a.document.body.querySelector('[data-dcloi]').textContent.includes('Ghi câu trả lời'), 'lỗi hiện trong hộp, không mất chữ đã gõ');
  loiGui = null; await a.bam('[data-dcgui="email"]');
  const gui = a.goi.filter((g) => g[0] === 'gui');
  assert.strictEqual(gui.length, 2); assert.strictEqual(gui[1][1].lan, 1, 'gửi kèm số lần gửi đang thấy');
  a = await app(may); await a.g.scrDoiChieuCt({ ma: 'BB1' }); await nghi();
  await a.bam('#dcGui'); await a.bam('[data-dcgui="zalo"]');
  const zl = a.goi.filter((g) => g[0] === 'chep_link');
  assert.deepStrictEqual([zl.length, zl[0][1].moi, zl[0][1].lan, zl[0][1].ncc], [1, 1, 1, 'N1'], 'trả lời qua Zalo gửi kèm cờ gửi lại');
  assert(!a.goi.some((g) => g[0] === 'gui'), 'gửi qua Zalo không gửi email');
  CT.chip = 'doi'; CT.khoi = []; CT.tong = {}; CT.tong_luu = { VND: { cuoi: 100 } };
  a = await app(may); await a.g.scrDoiChieuCt({ ma: 'BB1' }); await nghi();
  assert(a.root.innerHTML.includes('Gửi lại số mới') && !a.root.innerHTML.includes('id="dcLink"'), 'sổ về 0 vẫn gửi lại được; không có nút chép link mang số cũ');
  /* người nhận mã */
  const XM = { ncc: 'N1', ten: '<i>Bơ', email: '', sdt: '', cho_email: 'moi@example.com', cho_sdt: '900000111', cho: 1, nguoi_de_nghi: '<b>Mua', cua_toi: 0, khop_ho_so: 0, duoc_duyet: 1 };
  CT.xm = XM; DS.cho_duyet = 2;
  a = await app((m) => m === 'ds_cho' ? { dong: [XM, Object.assign({}, XM, { ncc: 'N2', cua_toi: 1 })] } : may(m)); await a.g.scrDoiChieuCt({ ma: 'BB1' }); await nghi();
  assert(a.root.innerHTML.includes('KHÔNG có trên hồ sơ') && !a.root.innerHTML.includes('<b>Mua'), 'người duyệt thấy cảnh báo email lạ');
  await a.bam('[data-dcxm="1"]');
  assert.deepStrictEqual(a.goi.filter((g) => g[0] === 'duyet').map((g) => ({ ...g[1] })), [{ cong_ty: 'CTY', ncc: 'N1', email: 'moi@example.com', sdt: '900000111', dong_y: 1 }], 'duyệt đúng cái đang thấy');
  await a.g.dcHopDuyet('CTY', () => {}); await nghi();
  assert(a.document.body.querySelector('[data-dcduyet="0"]') && !a.document.body.querySelector('[data-dcduyet="1"]'), 'việc mình đề nghị thì không có nút Duyệt');
  await a.bam('[data-dcduyet="0"]');
  assert(!a.document.body.querySelector('[data-dcduyet="0"]') && a.goi.filter((g) => g[0] === 'duyet').length === 2, 'duyệt xong dòng đó thì hết nút');
  XM.cua_toi = 1; a = await app(may); await a.g.scrDoiChieuCt({ ma: 'BB1' }); await nghi();
  assert(!a.root.innerHTML.includes('data-dcxm="1"') && a.root.innerHTML.includes('data-dcxm="0"'), 'tự đề nghị thì không tự duyệt');
  Object.assign(XM, { email: 'ho-so@example.com', tu_ho_so: 1, nguoi_duyet: '', cho: 0, cho_email: '', cho_sdt: '' });
  a = await app(may); await a.g.scrDoiChieuCt({ ma: 'BB1' }); await nghi();
  assert(a.root.innerHTML.includes('Lấy từ hồ sơ nhà cung cấp') && !a.root.innerHTML.includes('Duyệt bởi') && !a.root.innerHTML.includes('data-dcxm'), 'email trên hồ sơ: dùng luôn, không có gì phải duyệt');
  console.log('XONG');
})().catch((e) => { console.error(e.stack || e); process.exit(1); });
