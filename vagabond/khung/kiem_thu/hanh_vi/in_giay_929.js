/* v929 In giấy cho bếp: chạy handler THẬT của màn (05-san-xuat.js) trong node, máy chủ giả.
   Chốt:
     1. Chưa chọn món: nút In phiếu in sẵn bị khoá, nút ba giấy hằng ngày mở cửa sổ rồi gọi tep_in đúng loại.
     2. Chọn hai món qua ô chọn có tìm (danh sách nạp MỘT lần), chọn 2 tờ: nút ghi "In 4 tờ",
        bấm thì gửi ma là chuỗi JSON đúng hai mã, so_to 3, ghi HTML vào cửa sổ.
     3. Món đã chọn không hiện lại trong ô chọn; bỏ một món thì danh sách và số tờ đổi theo.
     4. Trình duyệt chặn cửa sổ: báo cách gỡ, KHÔNG gọi máy chủ.
     5. Máy chủ báo lỗi: đóng cửa sổ đang chờ, báo đúng câu lỗi.
     6. Chuẩn chạm: nút, chip cao từ 44 điểm, chữ từ 13 điểm.
     7. Phiếu máy soạn từ Yêu cầu sản xuất: mặc định ngày mai, đổi ngày thì ẩn kết quả cũ, máy soạn
        gửi đúng ngày, Sổ kho có sẵn tồn bán thành phẩm, chạm chọn món bếp đánh dấu + số tờ trống rồi in một lần
        (v942), ngày không có món thì khoá nút,
        kết quả trả muộn của ngày cũ không ghi đè ngày mới, lỗi máy chủ có câu chữ. */
'use strict';
const fs = require('fs'), path = require('path'), vm = require('vm'), assert = require('assert');
const dom = require('./dom_gia.js');
const BEP = path.resolve(__dirname, '../../../public/js/bep');
const doc = n => fs.readFileSync(path.join(BEP, n), 'utf8');
const KHUNG = doc('01-khung-app.js'), SX = doc('05-san-xuat.js');
const PHAN = SX.slice(SX.indexOf('var IG = '));
assert(PHAN.indexOf('function scrInGiay') > 0, 'thấy màn In giấy cho bếp trong 05');

/* Codex #921 vòng 3: dựng dòng ô chọn bằng hàm sheet() THẬT của 00-nen.js (bản trong appMoi chỉ là giả). */
const NEN = doc('00-nen.js');
const SHEET_THAT = (function () {
  const i = NEN.indexOf('function sheet(');
  assert(i > 0, 'thấy hàm sheet trong 00-nen');
  let sau = 0, j = NEN.indexOf('{', i);
  for (; j < NEN.length; j++) { if (NEN[j] === '{') sau++; else if (NEN[j] === '}' && --sau === 0) break; }
  return NEN.slice(i, j + 1);
})();
function dongSheetThat(ds) {
  const tl = dom.taiLieuGia();
  const g = { console, String, Array, Object, document: tl, scanBarcode: async () => null, anhNho: (u) => u, anhNhoThe: (u) => "<img src=\"" + u + "\">" };
  vm.createContext(g); require('./quyen_o_that.cjs')(g);
  vm.runInContext('function h(s) { return String(s == null ? "" : s).replace(/&/g,"&amp;").replace(/</g,"&lt;").replace(/"/g,"&quot;"); }' +
    'function vgbKhop() { return true; }\n' + SHEET_THAT, g);
  g.sheet('Thử', ds, null, () => {}, 'tim');
  const l = tl.querySelector('.shl');
  assert(l, 'sheet thật dựng danh sách');
  return l.innerHTML;
}

async function nghi() { for (let i = 0; i < 12; i++) await Promise.resolve(); await new Promise(r => setImmediate(r)); }
const sao = x => JSON.parse(JSON.stringify(x));

function appMoi(may, moDuoc) {
  const tl = dom.taiLieuGia();
  tl.addEventListener = () => {};
  const vgb = tl.createElement('div'); vgb.id = 'vgb'; tl.body.appendChild(vgb);
  const goi = [], cuaSo = [], kho = {};
  const g = { console, JSON, Math, Number, String, Object, Array, Promise, Error, RegExp, parseFloat, parseInt, isNaN, isFinite, Date,
    document: tl, frappe: { session: { user: 'bep@x' } },
    location: { href: 'https://app.x/bep', pathname: '/bep', hostname: 'app.x', search: '', hash: '', replace() {} },
    history: { pushState() {}, replaceState() {}, back() {} }, requestAnimationFrame: f => f(),
    setTimeout: () => 0, clearTimeout() {}, addEventListener() {} };
  g.window = g;
  g.localStorage = { getItem: k => (k in kho ? kho[k] : null), setItem: (k, v) => { kho[k] = String(v); }, removeItem() {}, key: () => null, length: 0 };
  g.open = () => {
    if (!moDuoc()) return null;
    const w = { viet: [], dong: false, document: { write(s) { w.viet.push(s); }, open() { w.viet = []; }, close() {} }, close() { w.dong = true; } };
    cuaSo.push(w); return w;
  };
  vm.createContext(g); require('./quyen_o_that.cjs')(g);
  g.__api = async (m, a) => { goi.push({ m, a: sao(a || {}) }); const f = may[m.split('.').pop()]; if (!f) return {}; return sao(await f(a)); };
  g.__chon = [];
  vm.runInContext([
    'var root = document.getElementById("vgb");',
    'function h(s) { return String(s == null ? "" : s).replace(/&/g,"&amp;").replace(/</g,"&lt;").replace(/"/g,"&quot;"); }',
    'var __tin = []; function toast(s) { __tin.push(String(s)); } function busy() {}',
    'function dSkin() {} function errMsg(e) { return String((e && e.message) || e); }',
    'var __sheet = []; function sheet(t, ds, c, f, tim) { __sheet.push({ t: t, ds: ds, tim: tim }); var m = __chon.shift(); var it = ds.filter(function (x) { return x.value === m; })[0]; if (it) f(it); }',
    'function api(m, a) { return __api(m, a); }',
    'async function scrHome() { frame(APPNAME, "<div></div>"); }',
    'function today() { return "2026-12-21"; }',
    'function anhMon(url) { return url ? \'<img class="imm" src="\' + h(url) + \'" loading="lazy" alt="">\' : \'<div class="imm immp">🍰</div>\'; }',
    'function num(n) { var v = Math.round((n || 0) * 1000) / 1000; return v.toLocaleString("vi-VN"); }',
    'function dmy(iso) { var p = String(iso).slice(0, 10).split("-"); return p[2] + "/" + p[1] + "/" + p[0]; }',
    'function ngayCong(iso, b) { var d = new Date(String(iso) + "T00:00:00Z"); d.setUTCDate(d.getUTCDate() + b); return d.toISOString().slice(0, 10); }',
    'var __ngayHoi = []; function hoiNgay(m, t) { __ngayHoi.push([m, t]); return Promise.resolve(__ngayTra); } var __ngayTra = null;',
  ].join('\n'), g);
  vm.runInContext(KHUNG, g);
  vm.runInContext(PHAN, g);
  const than = () => tl.getElementById('vgbBody');
  return {
    g, tl, goi, cuaSo,
    html() { return than().innerHTML; },
    async bam(sel) { const el = tl.querySelector(sel); assert(el, 'thiếu chỗ bấm ' + sel); await than().onclick({ target: el }); await nghi(); await nghi(); },
    async bamDay(sel) { const el = tl.querySelector(sel); assert(el, 'thiếu nút đáy ' + sel); assert(!than().contains || !than().contains(el), sel + ' nằm ở thanh đáy'); await el.onclick(); await nghi(); await nghi(); },
    day() { const v = tl.querySelector('.vf'); return v ? v.innerHTML : ''; },
    async mo() { await g.reset(g.scrHome); await nghi(); g.go(g.scrInGiay); await nghi(); },
  };
}

function chuanCham(a, chon, ten) {
  const nho = (a.html().match(/font-size:\s*(\d+(?:\.\d+)?)px/g) || []).map(x => parseFloat(x.replace(/[^\d.]/g, ''))).filter(x => x < 13);
  assert.deepEqual(nho, [], ten + ': không có chữ nhỏ hơn 13 điểm');
  chon.forEach(sel => {
    const ds = a.tl.querySelectorAll(sel);
    assert(ds.length, ten + ': có ' + sel);
    ds.forEach(el => {
      const m = (el.getAttribute('style') || '').match(/(?:^|;|\s)(?:min-)?height:\s*(\d+)px/);
      assert(m && +m[1] >= 44, ten + ': ' + sel + ' cao ít nhất 44 điểm');
    });
  });
}

const DS = { ds: [{ ma: 'BTPB90001', ten: 'Cốt thử', nhom: 'C', anh: '/files/cot-thu.jpg' }, { ma: 'BTPB90002', ten: 'Kem thử', nhom: 'K' }, { ma: 'BTPB90003', ten: 'Mứt thử', nhom: 'M' }] };

(async () => {
  let moDuoc = true, loi = null;
  const may = {
    danh_sach_btp: () => DS,
    danh_sach_thanh_pham: () => ({ ds: [{ ma: 'BAWC90001', ten: 'Bánh thử', anh: '/files/banh-thu.jpg' }, { ma: 'BANU90002', ten: 'Tart thử', anh: '' }] }),
    tep_in: a => { if (loi) throw new Error(loi); return { html: '<html>GIAY ' + a.loai + '</html>' }; },
  };
  const a = appMoi(may, () => moDuoc);
  await a.mo();
  /* 1. Chưa chọn món. */
  const nut = a.tl.getElementById('igInSan');
  assert(nut && nut.getAttribute('disabled') !== null, 'chưa chọn món thì nút in sẵn bị khoá');
  assert(a.html().indexOf('Chưa chọn món nào để cân') >= 0, 'trạng thái rỗng có câu chữ');
  chuanCham(a, ['[data-ig]', '[data-igto]', '#igChon', '#igChonTp', '#igInSan'], 'màn In giấy cho bếp');
  for (const loai of ['so_lenh', 'so_kho', 'xuat_event', 'danh_muc', 'danh_muc_nvl', 'can_me']) {
    const truoc = a.goi.length;
    await a.bam('[data-ig="' + loai + '"]');
    const g = a.goi.slice(truoc);
    assert.equal(g.length, 1, loai + ': gọi máy chủ một lần');
    assert.deepEqual([g[0].m, g[0].a], ['vagabond.giay_bep.tep_in', { loai }], loai + ': đúng loại, không kèm mã');
    assert.equal(a.cuaSo[a.cuaSo.length - 1].viet.join(''), '<html>GIAY ' + loai + '</html>', loai + ': ghi HTML vào cửa sổ');
  }
  /* 2. Chọn hai món, 2 tờ. */
  a.g.__chon.push('BTPB90001'); await a.bam('#igChon');
  a.g.__chon.push('BTPB90003'); await a.bam('#igChon');
  assert.equal(a.goi.filter(x => /danh_sach_btp$/.test(x.m)).length, 1, 'danh sách bán thành phẩm nạp một lần');
  assert.equal(a.g.__sheet[0].tim, 'tim', 'ô chọn có ô tìm');
  assert.equal(a.g.__sheet[0].ds[0].img, '/files/cot-thu.jpg', 'ô chọn bán thành phẩm có ảnh món');
  { const ht = dongSheetThat(a.g.__sheet[0].ds);
    assert(ht.indexOf('src="/files/cot-thu.jpg"') >= 0, 'sheet thật: món có ảnh hiện ảnh');
    const coAnh = (ht.match(/src="/g) || []).length, giuCho = (ht.match(/class="shic">🍰/g) || []).length;
    assert.equal(coAnh + giuCho, a.g.__sheet[0].ds.length, 'sheet thật: mọi dòng có ảnh hoặc ô giữ chỗ 🍰 (Codex #921 vòng 3)');
    assert(giuCho >= 1, 'sheet thật: món chưa có ảnh có ô giữ chỗ'); }
  assert(a.html().indexOf('src="/files/cot-thu.jpg"') >= 0 && a.html().indexOf('immp') >= 0, 'món đã chọn hiện ảnh, chưa có ảnh thì giữ chỗ (Codex #921)');
  /* 3. Món đã chọn không hiện lại. */
  assert.deepEqual(a.g.__sheet[1].ds.map(x => x.value), ['BTPB90002', 'BTPB90003'], 'món đã chọn không hiện lại');
  await a.bam('[data-igto="3"]');
  assert.equal(a.g.localStorage.getItem('vgb_ig_so_to'), '3', 'nhớ số tờ đã chọn');
  assert(a.html().indexOf('In 6 tờ') >= 0, 'hai món ba tờ là In 6 tờ');
  chuanCham(a, ['[data-igbo]', '#igInSan'], 'màn đã chọn món');
  let truoc = a.goi.length;
  await a.bam('#igInSan');
  let g = a.goi.slice(truoc);
  assert.deepEqual(g.map(x => [x.m, x.a]), [['vagabond.giay_bep.tep_in', { loai: 'can_me_in_san', ma: '["BTPB90001","BTPB90003"]', so_to: 3 }]], 'gửi đúng mã và số tờ');
  await a.bam('[data-igbo="0"]');
  assert(a.html().indexOf('In 3 tờ') >= 0 && a.html().indexOf('BTPB90001') < 0, 'bỏ một món thì còn In 3 tờ');
  /* v1036 Thành phẩm: ô chọn riêng, nạp một lần, in chung với bán thành phẩm. */
  a.g.__sheet.length = 0;
  a.g.__chon.push('BAWC90001'); await a.bam('#igChonTp');
  assert.deepEqual(a.g.__sheet[0].ds.map(x => x.value), ['BAWC90001', 'BANU90002'], 'ô chọn thành phẩm chỉ có thành phẩm');
  assert.equal(a.g.__sheet[0].t, 'Chọn thành phẩm'); assert.equal(a.g.__sheet[0].tim, 'tim', 'ô chọn thành phẩm có ô tìm');
  assert.equal(a.g.__sheet[0].ds[0].img, '/files/banh-thu.jpg', 'ô chọn thành phẩm có ảnh món');
  assert(a.html().indexOf('Thành phẩm · BAWC90001') >= 0 && a.html().indexOf('Bán thành phẩm · BTPB90003') >= 0, 'dòng đã chọn ghi rõ loại');
  await a.bam('#igChonTp');
  assert.deepEqual(a.g.__sheet[1].ds.map(x => x.value), ['BANU90002'], 'thành phẩm đã chọn không hiện lại');
  assert.equal(a.goi.filter(x => /danh_sach_thanh_pham$/.test(x.m)).length, 1, 'danh sách thành phẩm nạp một lần');
  await a.bam('#igChon');
  assert.deepEqual(a.g.__sheet[2].ds.map(x => x.value), ['BTPB90001', 'BTPB90002'], 'ô chọn bán thành phẩm không lẫn thành phẩm');
  assert(a.html().indexOf('In 6 tờ') >= 0, 'một BTP + một thành phẩm, ba tờ mỗi món');
  truoc = a.goi.length; await a.bam('#igInSan');
  assert.equal(a.goi[truoc].a.ma, '["BTPB90003","BAWC90001"]', 'in chung hai loại một lần');
  await a.bam('[data-igbo="1"]');
  /* 4. Cửa sổ bị chặn. */
  moDuoc = false; a.g.__tin.length = 0; truoc = a.goi.length;
  await a.bam('#igInSan');
  assert.equal(a.goi.length, truoc, 'cửa sổ bị chặn thì không gọi máy chủ');
  assert(a.g.__tin.some(t => t.indexOf('chặn cửa sổ in') >= 0), 'báo cách gỡ khi bị chặn');
  /* 5. Máy chủ lỗi. */
  moDuoc = true; loi = 'Không có công thức đang dùng cho: BTPB90003.'; a.g.__tin.length = 0;
  await a.bam('#igInSan');
  assert(a.cuaSo[a.cuaSo.length - 1].dong, 'lỗi thì đóng cửa sổ đang chờ');
  assert(a.g.__tin.indexOf(loi) >= 0, 'báo đúng câu lỗi');
  /* 7. Phiếu máy soạn từ Yêu cầu sản xuất: một tờ tồn, chọn món bếp đánh dấu rồi mới in (anh Việt 22/12). */
  const DSYC = [{ ma: 'BTPB90001', ten: 'Kem thử', can: 1250, me: 2000, chac: 1, anh: '/files/kem-thu.jpg' }, { ma: 'BTPB90002', ten: 'Cốt thử', can: 80, me: 1000, chac: 0 },
    { ma: 'BTPB90003', ten: 'Mứt thử', can: 40, me: 500, chac: 0 }];
  const YC = { '2026-12-22': { so_phieu: 7, so_mon: 42, chac: 1, nho: 2, khong: 3, khong_mon: [{ ten: 'Bánh chưa công thức A', anh: '/files/a-thu.jpg' }, { ten: 'Bánh chưa công thức B', anh: '' }, { ten: 'Bánh chưa công thức C', anh: '' }], trong: 3, lenh: 3, lenh_to: 2, ds: DSYC, tp: [{ ma: 'BAWC90001', ten: 'Bánh thử', can: 8, dvt: 'cái', anh: '/files/banh-thu.jpg' }, { ma: 'BANU90002', ten: 'Tart thử', can: 12, dvt: 'cái', anh: '' }] }, '2026-12-25': { so_phieu: 0, so_mon: 0, chac: 0, nho: 0, khong: 0, trong: 0, ds: [] } };
  let treo = null;
  may.tom_tat_ycsx = a2 => {
    if (a2.ngay === '2026-12-30') throw new Error('Máy chủ bận');
    if (a2.ngay === '2026-12-21') return new Promise(r => { treo = () => r({ so_phieu: 1, so_mon: 1, chac: 1, nho: 0, khong: 9, trong: 9, ds: [{ ma: 'BTPB90999', ten: 'Món hôm nay', can: 9, me: 9, chac: 1 }] }); });
    return JSON.parse(JSON.stringify(YC[a2.ngay]));
  };
  may.tep_ycsx = a2 => ({ html: '<html>YC ' + a2.ngay + ' ' + a2.phan + '</html>' });
  may.tep_can_me_chon = a2 => ({ html: '<html>CHON ' + a2.ma + ' ' + a2.so_trong + '</html>' });
  loi = null; moDuoc = true;
  assert.equal(a.g.IG.ngay, '2026-12-22', 'mặc định ngày mai');
  assert(a.tl.querySelector('[data-igngay="2026-12-22"]').className.indexOf('on') >= 0, 'chip Ngày mai đang chọn');
  assert.equal(a.tl.querySelectorAll('[data-igyc]').length, 0, 'chưa bấm máy soạn thì chưa có nút tệp');
  truoc = a.goi.length;
  await a.bam('#igYcSoan');
  assert.deepEqual(a.goi.slice(truoc).map(x => [x.m, x.a]), [['vagabond.giay_bep.tom_tat_ycsx', { ngay: '2026-12-22' }]], 'máy soạn gửi đúng ngày');
  let ht = a.html();
  ['42 món trên 7 phiếu', 'Sổ kho có sẵn tồn bán thành phẩm', 'Kem thử', 'Cần 1.250 g, một mẻ 2.000 g', 'Cần nhiều, từ 30% một mẻ (1)', 'Lượng nhỏ (2)', 'Món trên phiếu chưa có công thức (3)', 'Bánh chưa công thức A', 'Bánh chưa công thức B', 'Bánh chưa công thức C']
    .forEach(c => assert(ht.indexOf(c) >= 0, 'màn ghi ' + c));
  assert.deepEqual(Array.prototype.map.call(a.tl.querySelectorAll('[data-igyc]'), x => x.getAttribute('data-igyc')), ['danh_sach', 'so_lenh'], 'hai tệp: Sổ kho có tồn, Sổ lệnh có sẵn thành phẩm');
  assert(ht.indexOf('3 bánh, 2 tờ') >= 0, 'Sổ lệnh ghi số bánh, số tờ');
  truoc = a.goi.length; await a.bam('[data-igyc="so_lenh"]');
  assert.deepEqual(a.goi.slice(truoc).map(x => [x.m, x.a]), [['vagabond.giay_bep.tep_ycsx', { ngay: '2026-12-22', phan: 'so_lenh' }]], 'in Sổ lệnh đúng ngày');
  assert.equal(a.tl.querySelectorAll('[data-igycmon]').length, 3, 'mỗi BTP một dòng chọn');
  /* Ảnh món trên mọi dòng chọn (Codex #921, 2b.4): có ảnh thì ảnh, chưa có thì ô giữ chỗ. */
  assert(a.tl.querySelector('[data-igycmon="BTPB90001"]').innerHTML.indexOf('src="/files/kem-thu.jpg"') >= 0, 'dòng có ảnh món');
  assert(a.tl.querySelector('[data-igycmon="BTPB90002"]').innerHTML.indexOf('immp') >= 0, 'dòng chưa có ảnh giữ chỗ 🍰');
  /* Anh Việt 27/12/2026: chọn một món mà máy tự kèm 2 tờ trống. Mặc định Không, ai cần thì chọn. */
  assert.equal(a.tl.querySelector('#igYcIn').textContent, 'Chọn món bếp làm để in', 'mặc định không kèm tờ trống dù phiếu có món chưa có công thức');
  assert(a.tl.querySelector('#igYcIn').getAttribute('disabled') !== null, 'chưa chọn gì thì nút in khoá');
  assert(a.tl.querySelector('[data-igyctrong="0"]').className.indexOf('on') >= 0, 'chip Không đang chọn');
  assert(a.tl.querySelector('[data-igyctrong="3"]'), 'vẫn có mốc bằng số món chưa có công thức để chọn');
  await a.bam('[data-igycmon="BTPB90001"]');
  assert.equal(a.tl.querySelector('#igYcIn').textContent, 'In phiếu cân mẻ: 1 món', 'chọn một món thì chỉ in một món');
  truoc = a.goi.length; await a.bamDay('#igYcIn');
  assert.deepEqual(a.goi[truoc].a, { ma: '["BTPB90001"]', so_trong: 0 }, 'gửi máy chủ 0 tờ trống');
  await a.bam('[data-igycmon="BTPB90001"]');
  { const kh = a.tl.querySelectorAll('[data-igyckhong]');
    assert.equal(kh.length, 3, 'mỗi món chưa có công thức một dòng');
    assert(kh[0].innerHTML.indexOf('src="/files/a-thu.jpg"') >= 0 && kh[1].innerHTML.indexOf('immp') >= 0, 'dòng có ảnh hoặc ô giữ chỗ');
    assert(!a.tl.querySelector('#igYcMoKhong'), 'ít món thì không có nút Xem thêm');
    a.g.IG.yc.khong_mon = Array.from({ length: 8 }, (_, i) => ({ ten: 'Bánh số ' + i, anh: '' })); a.g.scrInGiay();
    assert.equal(a.tl.querySelectorAll('[data-igyckhong]').length, 5, 'nhiều món thì chỉ hiện 5 món đầu');
    assert.equal(a.tl.querySelector('#igYcMoKhong').textContent, 'Xem thêm 3 món');
    chuanCham(a, ['#igYcMoKhong', '[data-igyckhong]'], 'món chưa có công thức');
    await a.bam('#igYcMoKhong');
    assert.equal(a.tl.querySelectorAll('[data-igyckhong]').length, 8, 'bấm Xem thêm thì đủ 8 món'); }
  chuanCham(a, ['[data-igyc]', '[data-igngay]', '[data-igngaykhac]', '#igYcSoan', '[data-igycmon]', '[data-igyctrong]', '#igYcThem', '#igYcTim'], 'phần máy soạn');
  assert(a.day().indexOf('id="igYcIn"') >= 0 && a.html().indexOf('id="igYcIn"') < 0, 'nút in món đã chọn dính đáy, không nằm cuối danh sách (Codex #921)');
  assert(/min-height:\s*48px/.test(a.tl.querySelector('#igYcIn').getAttribute('style')), 'nút đáy cao từ 44 điểm');
  /* Tìm theo tên không dấu hoặc mã: lọc tại chỗ, giữ món đã chọn (Codex #921). */
  const oTim = a.tl.querySelector('#igYcTim');
  oTim.value = 'mut'; oTim.oninput();
  const hien = () => Array.prototype.filter.call(a.tl.querySelectorAll('[data-igycmon]'), el => el.style.display !== 'none').map(el => el.getAttribute('data-igycmon'));
  assert.deepEqual(hien(), ['BTPB90003'], 'gõ "mut" (không dấu) chỉ còn Mứt thử');
  await a.bam('[data-igycmon="BTPB90003"]');
  assert.deepEqual(hien(), ['BTPB90003'], 'chạm chọn khi đang lọc: vẽ lại vẫn giữ lọc');
  assert.equal(a.tl.querySelector('#igYcTim').value, 'mut', 'ô tìm giữ chữ sau khi vẽ lại');
  const oTim2 = a.tl.querySelector('#igYcTim'); oTim2.value = '90001'; oTim2.oninput();
  assert.deepEqual(hien(), ['BTPB90001'], 'tìm theo mã');
  oTim2.value = 'khong co'; oTim2.oninput();
  assert.equal(a.tl.querySelector('#igYcTimRong').style.display, 'block', 'lọc ra rỗng có câu chữ');
  oTim2.value = ''; oTim2.oninput();
  assert.equal(hien().length, 3, 'xoá chữ tìm thì hiện lại cả danh sách');
  assert.equal(a.tl.querySelector('[data-igycmon="BTPB90003"]').getAttribute('aria-pressed'), 'true', 'món chọn lúc lọc vẫn giữ');
  await a.bam('[data-igycmon="BTPB90003"]');
  truoc = a.goi.length;
  await a.bam('[data-igyc="danh_sach"]');
  assert.deepEqual(a.goi.slice(truoc).map(x => [x.m, x.a]), [['vagabond.giay_bep.tep_ycsx', { ngay: '2026-12-22', phan: 'danh_sach' }]], 'in tờ tồn đúng ngày');
  assert.equal(a.cuaSo[a.cuaSo.length - 1].viet.join(''), '<html>YC 2026-12-22 danh_sach</html>', 'ghi HTML tờ tồn vào cửa sổ');
  /* Chọn hai món, bỏ một, đổi số tờ trống. */
  await a.bam('[data-igycmon="BTPB90003"]');
  await a.bam('[data-igycmon="BTPB90001"]');
  await a.bam('[data-igycmon="BTPB90002"]');
  await a.bam('[data-igycmon="BTPB90002"]');
  assert.equal(a.tl.querySelector('[data-igycmon="BTPB90003"]').getAttribute('aria-pressed'), 'true', 'món đã chạm được đánh dấu');
  assert.equal(a.tl.querySelector('[data-igycmon="BTPB90002"]').getAttribute('aria-pressed'), 'false', 'chạm lần hai thì bỏ');
  await a.bam('[data-igyctrong="10"]');
  assert.equal(a.tl.querySelector('#igYcIn').textContent, 'In phiếu cân mẻ: 2 món, 10 tờ trống', 'nút ghi đúng số món và tờ trống');
  truoc = a.goi.length;
  await a.bamDay('#igYcIn');
  assert.deepEqual(a.goi.slice(truoc).map(x => [x.m, x.a]), [['vagabond.giay_bep.tep_can_me_chon', { ma: '["BTPB90003","BTPB90001"]', so_trong: 10 }]], 'in đúng món đã chọn và số tờ trống');
  assert.equal(a.cuaSo[a.cuaSo.length - 1].viet.join(''), '<html>CHON ["BTPB90003","BTPB90001"] 10</html>', 'ghi HTML phiếu cân mẻ vào cửa sổ');
  /* v1036 Thành phẩm trên phiếu: chip riêng, chọn chung với bán thành phẩm, in một lần. */
  a.tl.querySelector('#igYcTim').value = 'kem'; a.tl.querySelector('#igYcTim').oninput();
  assert(a.tl.querySelector('[data-igycxem="btp"]').textContent === 'Bán thành phẩm 2/3', 'chip đếm số đã chọn: ' + a.tl.querySelector('[data-igycxem="btp"]').textContent);
  await a.bam('[data-igycxem="tp"]');
  chuanCham(a, ['[data-igycxem]', '[data-igycmon]'], 'thành phẩm trên phiếu');
  assert.deepEqual(hien(), ['BAWC90001', 'BANU90002'], 'chỉ hiện thành phẩm, chữ tìm cũ không che danh sách mới');
  assert.equal(a.tl.querySelectorAll('[aria-pressed="true"]').length, 0, 'thành phẩm không tự chọn sẵn');
  assert(a.html().indexOf('Phiếu yêu cầu 8 cái') >= 0 && a.html().indexOf('Sổ lệnh sản xuất') >= 0, 'dòng ghi số trên phiếu, dặn Sổ lệnh');
  assert(a.tl.querySelector('[data-igycmon="BAWC90001"]').innerHTML.indexOf('src="/files/banh-thu.jpg"') >= 0, 'thành phẩm có ảnh');
  await a.bam('[data-igycmon="BAWC90001"]');
  assert.equal(a.tl.querySelector('#igYcIn').textContent, 'In phiếu cân mẻ: 3 món, 10 tờ trống', 'nút đáy đếm cả hai loại');
  truoc = a.goi.length; await a.bamDay('#igYcIn');
  assert.equal(a.goi[truoc].a.ma, '["BTPB90003","BTPB90001","BAWC90001"]', 'in chung hai loại');
  await a.bam('[data-igycmon="BAWC90001"]');
  /* Thành phẩm ngoài phiếu cũng thêm được, nằm đúng chip Thành phẩm. */
  a.g.IG.tp = [{ ma: 'BAWC90001', ten: 'Bánh thử' }, { ma: 'BAWC90009', ten: 'Bánh ngoài phiếu' }];
  a.g.__sheet.length = 0; a.g.__chon.push('BAWC90009'); await a.bam('#igYcThem');
  assert.deepEqual(a.g.__sheet[0].ds.map(x => x.value), ['BAWC90009'], 'ô chọn thành phẩm khác bỏ bánh đã có');
  assert(a.tl.querySelector('[data-igycxem="tp"]').textContent === 'Thành phẩm 1/3', 'chip đếm cả bánh thêm');
  await a.bam('[data-igycmon="BAWC90009"]');
  await a.bam('[data-igycxem="btp"]');
  assert.equal(a.tl.querySelectorAll('[data-igycmon="BAWC90009"]').length, 0, 'bánh thêm không lẫn sang chip Bán thành phẩm');
  assert.equal(a.tl.querySelector('[data-igycmon="BTPB90003"]').getAttribute('aria-pressed'), 'true', 'đổi chip giữ món đã chọn');
  /* Món ngoài danh sách: ô chọn có tìm, không lặp món đã có, thêm vào là đã chọn. */
  a.g.IG.ds = [{ ma: 'BTPB90001', ten: 'Kem thử' }, { ma: 'BTPB90005', ten: 'Món ngoài', anh: '/files/mon-ngoai.jpg' }, { ma: 'BTPB90006', ten: 'Chưa ảnh' }];
  a.g.__sheet.length = 0; a.g.__chon.push('BTPB90005');
  await a.bam('#igYcThem');
  assert.deepEqual(a.g.__sheet[0].ds.map(x => x.value), ['BTPB90005', 'BTPB90006'], 'ô chọn món khác bỏ món đã có trong danh sách');
  assert.equal(a.g.__sheet[0].tim, 'tim', 'ô chọn món khác có ô tìm');
  assert.equal(a.tl.querySelector('[data-igycmon="BTPB90005"]').getAttribute('aria-pressed'), 'true', 'món thêm hiện và đã chọn');
  assert(a.html().indexOf('Món thêm ngoài phiếu (1)') >= 0, 'món thêm có nhóm riêng');
  assert.equal(a.g.__sheet[0].ds[0].img, '/files/mon-ngoai.jpg', 'ô chọn món khác có ảnh');
  { const ht2 = dongSheetThat(a.g.__sheet[0].ds);
    assert(ht2.indexOf('src="/files/mon-ngoai.jpg"') >= 0, 'ô chọn món khác: sheet thật hiện ảnh');
    assert(ht2.indexOf('class="shic">🍰') >= 0, 'ô chọn món khác: món chưa có ảnh có ô giữ chỗ'); }
  assert(a.tl.querySelector('[data-igycmon="BTPB90005"]').innerHTML.indexOf('src="/files/mon-ngoai.jpg"') >= 0, 'món thêm giữ ảnh');
  await a.bam('[data-igycmon="BTPB90005"]');
  /* Anh Việt 27/12/2026: chọn tất cả, bỏ chọn tất cả thay vì chạm từng món. */
  { const c = appMoi(may, () => true); await c.mo(); await c.bam('#igYcSoan');
    const nut = () => c.tl.querySelector('#igYcIn').textContent, khoa = s => c.tl.querySelector(s).getAttribute('disabled') !== null;
    assert.deepEqual([c.tl.querySelector('#igYcHet').textContent, c.tl.querySelector('#igYcBoHet').textContent, khoa('#igYcHet'), khoa('#igYcBoHet')],
      ['Chọn tất cả', 'Bỏ chọn tất cả', false, true], 'chưa chọn gì: chỉ nút Chọn tất cả bấm được');
    chuanCham(c, ['#igYcHet', '#igYcBoHet'], 'nút chọn tất cả');
    await c.bam('#igYcHet');
    assert.equal(nut(), 'In phiếu cân mẻ: 3 món', 'chọn hết bán thành phẩm, không lẫn thành phẩm');
    assert(khoa('#igYcHet') && !khoa('#igYcBoHet'), 'đã đủ thì khoá nút Chọn tất cả');
    await c.bam('[data-igycxem="tp"]');
    assert(!khoa('#igYcHet') && khoa('#igYcBoHet'), 'chip Thành phẩm đếm riêng');
    await c.bam('[data-igycmon="BANU90002"]'); await c.bam('#igYcHet');
    assert.equal(nut(), 'In phiếu cân mẻ: 5 món', 'món đã chọn sẵn không bị thêm hai lần');
    let t0 = c.goi.length; await c.bamDay('#igYcIn');
    assert.deepEqual(JSON.parse(c.goi[t0].a.ma).sort(), ['BANU90002', 'BAWC90001', 'BTPB90001', 'BTPB90002', 'BTPB90003'], 'in đủ cả hai loại');
    await c.bam('#igYcBoHet');
    assert.equal(nut(), 'In phiếu cân mẻ: 3 món', 'bỏ chọn tất cả ở Thành phẩm giữ bán thành phẩm đã chọn');
    await c.bam('[data-igycxem="btp"]'); await c.bam('#igYcBoHet');
    assert.equal(nut(), 'Chọn món bếp làm để in', 'bỏ hết');
    const o = c.tl.querySelector('#igYcTim'); o.value = 'thu'; o.oninput(); o.value = 'mut'; o.oninput();
    assert.equal(c.tl.querySelector('#igYcHet').textContent, 'Chọn 1 món tìm thấy', 'đang tìm thì nút ghi số món tìm thấy, đổi ngay khi gõ');
    await c.bam('#igYcHet');
    assert.deepEqual(sao(c.g.IG.yc.chon), ['BTPB90003'], 'đang tìm thì chỉ chọn món tìm thấy');
    const o2 = c.tl.querySelector('#igYcTim'); o2.value = 'khong co'; o2.oninput();
    assert(khoa('#igYcHet') && khoa('#igYcBoHet'), 'tìm không ra thì khoá cả hai nút');
    t0 = c.goi.length; await c.bam('#igYcHet');
    assert.deepEqual(sao(c.g.IG.yc.chon), ['BTPB90003'], 'nút khoá không đổi món đã chọn');
    c.g.IG.yc.tim = ''; c.g.IG.yc.them.push({ ma: 'BTPB90777', ten: 'Món thêm', anh: '', tp: 0 }); c.g.scrInGiay(); await c.bam('#igYcHet');
    assert(c.g.IG.yc.chon.indexOf('BTPB90777') >= 0 && c.g.IG.yc.chon.length === 4, 'chọn tất cả gồm cả món thêm ngoài phiếu'); }
  /* Bỏ hết món và chọn Không tờ trống: nút khoá, không gọi máy chủ. */
  await a.bam('[data-igycmon="BTPB90003"]'); await a.bam('[data-igycmon="BTPB90001"]'); await a.bam('[data-igyctrong="0"]');
  assert(a.tl.querySelector('#igYcIn').getAttribute('disabled') !== null, 'không chọn gì thì nút in khoá');
  truoc = a.goi.length;
  await a.bamDay('#igYcIn');
  assert.equal(a.goi.length, truoc, 'nút khoá không gọi máy chủ');
  await a.bam('[data-igycmon="BTPB90001"]');
  /* Đổi ngày khác qua lịch: kết quả cũ ẩn, nút không có tờ bị khoá và không gọi máy chủ. */
  a.g.__ngayTra = '2026-12-25';
  await a.bam('[data-igngaykhac]'); await nghi();
  assert.deepEqual(a.g.__ngayHoi[0], ['2026-12-22', 'Ngày nhận trên phiếu Yêu cầu sản xuất'], 'lịch mở ở ngày đang chọn');
  assert.equal(a.tl.querySelectorAll('[data-igyc]').length, 0, 'đổi ngày thì ẩn kết quả ngày cũ');
  assert(a.html().indexOf('25/12/2026') >= 0, 'chip ghi ngày đã chọn');
  await a.bam('#igYcSoan');
  const nutDs = a.tl.querySelector('[data-igyc="danh_sach"]');
  assert(nutDs.getAttribute('disabled') !== null && a.html().indexOf('Không có món') >= 0, 'ngày không có món: tờ tồn bị khoá, ghi Không có món');
  assert(a.html().indexOf('không có bán thành phẩm nào cần cân') >= 0, 'danh sách chọn rỗng có câu chữ');
  assert(a.tl.querySelector('#igYcIn').getAttribute('disabled') !== null, 'soạn ngày khác thì món đã chọn của ngày cũ không mang sang');
  assert(a.tl.querySelector('[data-igyc="so_lenh"]').getAttribute('disabled') !== null && a.html().indexOf('Không có bánh') >= 0, 'không có bánh: Sổ lệnh bị khoá');
  truoc = a.goi.length;
  await a.bam('[data-igyc="danh_sach"]'); await a.bam('[data-igyc="so_lenh"]');
  assert.equal(a.goi.length, truoc, 'bấm nút bị khoá không gọi máy chủ');
  /* Trả muộn: soạn hôm nay, chưa xong đã đổi sang ngày mai. */
  await a.bam('[data-igngay="2026-12-21"]');
  const cho = a.bam('#igYcSoan');
  await nghi();
  await a.bam('[data-igngay="2026-12-22"]');
  await a.bam('#igYcSoan');
  treo(); await cho; await nghi();
  assert.equal(a.g.IG.ngay, '2026-12-22', 'vẫn ở ngày mai');
  assert(a.html().indexOf('Kem thử') >= 0 && a.html().indexOf('Món hôm nay') < 0, 'kết quả trả muộn của hôm nay không đè kết quả ngày mai');
  assert.equal(a.tl.querySelectorAll('[aria-pressed="true"]').length, 0, 'soạn lại thì chọn món làm lại từ đầu');
  /* Lỗi máy chủ. */
  a.g.__ngayTra = '2026-12-30';
  await a.bam('[data-igngaykhac]'); await nghi();
  await a.bam('#igYcSoan');
  assert(a.html().indexOf('Chưa soạn được: Máy chủ bận') >= 0, 'lỗi máy chủ có câu chữ');
  /* v989 Tờ Hướng dẫn chế biến: chọn món có tìm, ảnh, trạng thái; in đúng mã; tờ trống. */
  { let nap = 0;
    may.danh_sach_mon_huong_dan = () => { nap++; return { ds: [{ ma: 'BTPB90001', ten: 'Cốt thử', anh: '', trang_thai: '' },
      { ma: 'BANU90001', ten: 'Bánh thử', anh: '/files/banh.jpg', trang_thai: 'Đang dùng' }] }; };
    const b = appMoi(may, () => true); await b.mo();
    assert(b.tl.getElementById('igHdIn').getAttribute('disabled') !== null, 'chưa chọn món thì nút in tờ hướng dẫn bị khoá');
    const truoc = b.goi.length; await b.bam('#igHdIn');
    assert.equal(b.goi.length, truoc, 'nút khoá không gọi máy chủ');
    b.g.__chon.push('BANU90001'); await b.bam('#igHdChon'); b.g.__chon.push('BTPB90001'); await b.bam('#igHdChon');
    assert.deepEqual([nap, b.g.__sheet[0].tim, b.g.__sheet[1].ds.map(x => x.value)], [1, 'tim', ['BTPB90001']], 'nạp một lần, có ô tìm, món đã chọn không lặp');
    assert(b.g.__sheet[0].ds[0].phu.indexOf('Chưa có hướng dẫn') > 0 && dongSheetThat(b.g.__sheet[0].ds).indexOf('src="/files/banh.jpg"') > 0, 'dòng chọn có trạng thái và ảnh');
    assert(b.html().indexOf('In tờ hướng dẫn: 2 món') > 0 && b.html().indexOf('Đã có, Đang dùng') > 0, 'nút đếm món, chip trạng thái từng dòng');
    chuanCham(b, ['#igHdChon', '#igHdIn', '[data-ighdbo]', '[data-ig="huong_dan_trong"]'], 'thẻ tờ Hướng dẫn chế biến');
    await b.bam('[data-ighdbo="1"]'); await b.bam('#igHdIn');
    let g = b.goi[b.goi.length - 1];
    assert.deepEqual([g.a.loai, JSON.parse(g.a.ma)], ['huong_dan', ['BANU90001']], 'in đúng món còn lại');
    assert.equal(b.cuaSo.pop().viet.join(''), '<html>GIAY huong_dan</html>');
    await b.bam('[data-ig="huong_dan_trong"]'); g = b.goi[b.goi.length - 1];
    assert.deepEqual(g.a, { loai: 'huong_dan_trong' }, 'tờ trống không kèm mã');
    b.g.IG.hd = Array.from({ length: 30 }, (_, i) => ({ ma: 'X' + i, ten: 'X', anh: '', tt: '' }));
    b.g.__chon.push('BTPB90001'); await b.bam('#igHdChon');
    assert.equal(b.g.IG.hd.length, 30, 'quá 30 món thì nhắc, không thêm'); }
  /* v1095 In thành bộ theo bánh (anh Việt 27/12/2026). */
  { const may2 = Object.assign({}, may, { tom_tat_ycsx: () => ({ so_phieu: 2, so_mon: 4, chac: 1, nho: 0, khong: 0, trong: 0, khong_mon: [], lenh: 4, lenh_to: 2,
      ds: [{ ma: 'BTPB90001', ten: 'Cốt thử', can: 100, me: 200, chac: 1 }], tp: [{ ma: 'BAWC90012', ten: 'Bánh Hoa, size 12cm', can: 2, dvt: 'cái', anh: '' }],
      bo: [{ ma: 'BAWC90012', cac_ma: ['BAWC90012', 'BAWC90016'], ten: 'Bánh Hoa', anh: '', size: 'Size 12: 2 cái, Size 16: 3 cái', bep: ['Bếp Pastry', 'Bếp Baker'] },
        { ma: 'BAWC90020', cac_ma: ['BAWC90020'], ten: 'Bánh Lá', anh: '', size: '1 cái', bep: ['Bếp Pastry'] },
        { ma: 'BANU90001', cac_ma: ['BANU90001'], ten: 'Tart thử', anh: '', size: '4 cái', bep: ['Bếp Baker'] }] }),
      tep_bo_banh: () => ({ html: '<html>BO</html>', so_to: 3 }) });
    const c = appMoi(may2, () => true); await c.mo(); await c.bam('#igYcSoan');
    const mon = () => c.tl.querySelectorAll('[data-igycmon]').map(x => x.getAttribute('data-igycmon')), day = () => c.tl.querySelector('#igYcIn');
    assert.deepEqual([c.g.IG.yc.xem, mon()], ['bo', ['BAWC90012', 'BAWC90020', 'BANU90001']], 'soạn xong mở sẵn Theo bánh, mỗi bánh một dòng');
    assert(c.html().indexOf('Size 12: 2 cái, Size 16: 3 cái') > 0, 'dòng bánh ghi số cái từng size');
    assert(day().getAttribute('disabled') !== null && c.html().indexOf('id="igYcThem"') < 0 && c.html().indexOf('data-igyctrong') < 0, 'chưa chọn thì khoá nút, không bày nút của phiếu rời');
    chuanCham(c, ['[data-igycxem]', '[data-igbobep]', '[data-igycmon]', '#igYcHet', '#igYcBoHet'], 'chip Theo bánh');
    await c.bam('#igYcHet'); assert(c.day().indexOf('In bộ: 3 bánh') > 0, 'chọn tất cả, nút đếm bánh');
    await c.bam('[data-igbobep="Bếp Pastry"]');
    assert.deepEqual(mon(), ['BAWC90012', 'BAWC90020'], 'chọn Bếp Pastry thì chỉ thấy bánh có phần Bếp Pastry làm');
    assert(c.day().indexOf('In bộ Bếp Pastry: 2 bánh') > 0, 'nút không đếm bánh bếp khác đã chọn');
    await c.bamDay('#igYcIn'); let g = c.goi[c.goi.length - 1];
    assert.deepEqual([g.m.split('.').pop(), g.a.bep, g.a.ngay, JSON.parse(g.a.ma)], ['tep_bo_banh', 'Bếp Pastry', '2026-12-22', ['BAWC90012', 'BAWC90016', 'BAWC90020']], 'gửi đủ mã mọi size, đúng bếp, đúng ngày');
    assert.equal(c.cuaSo.pop().viet.join(''), '<html>BO</html>');
    await c.bam('#igYcBoHet'); await c.bam('[data-igbobep=""]');
    assert.deepEqual(sao(c.g.IG.yc.chonBo), ['BANU90001'], 'bỏ chọn ở Bếp Pastry không bỏ bánh của Bếp Baker');
    const o = c.tl.querySelector('#igYcTim'); o.value = 'BAWC90016'; o.oninput();
    assert.deepEqual(c.g.igYcDangHien(c.g.IG.yc).length, 1, 'tìm theo mã size nào cũng ra bánh');
    await c.bam('[data-igycxem="btp"]'); await c.bam('[data-igycmon="BTPB90001"]');
    assert.deepEqual([sao(c.g.IG.yc.chon), sao(c.g.IG.yc.chonBo)], [['BTPB90001'], ['BANU90001']], 'phiếu rời và bộ theo bánh chọn riêng');
    await c.bamDay('#igYcIn'); g = c.goi[c.goi.length - 1];
    assert.equal(g.m.split('.').pop(), 'tep_can_me_chon', 'chip Bán thành phẩm vẫn in phiếu rời như cũ'); }
  /* Phép thuần số tờ. */
  assert.deepEqual([a.g.igSoTo(2, 3), a.g.igSoTo(0, 3), a.g.igSoTo(3, 9), a.g.igSoTo(1, 0), a.g.igSoTo(2, 7)], [6, 0, 21, 1, 14], 'igSoTo kẹp số tờ 1..7');
  console.log('in_giay_929: 10 nhóm ca đạt');
})().catch(e => { console.error(e && e.stack || e); process.exit(1); });
