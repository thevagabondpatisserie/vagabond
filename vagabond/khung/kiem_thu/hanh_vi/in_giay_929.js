/* v929 In giấy cho bếp: chạy handler THẬT của màn (05-san-xuat.js) trong node, máy chủ giả.
   Chốt:
     1. Chưa chọn món: nút In phiếu in sẵn bị khoá, nút ba giấy hằng ngày mở cửa sổ rồi gọi tep_in đúng loại.
     2. Chọn hai món qua ô chọn có tìm (danh sách nạp MỘT lần), chọn 2 tờ: nút ghi "In 4 tờ",
        bấm thì gửi ma là chuỗi JSON đúng hai mã, so_to 3, ghi HTML vào cửa sổ.
     3. Món đã chọn không hiện lại trong ô chọn; bỏ một món thì danh sách và số tờ đổi theo.
     4. Trình duyệt chặn cửa sổ: báo cách gỡ, KHÔNG gọi máy chủ.
     5. Máy chủ báo lỗi: đóng cửa sổ đang chờ, báo đúng câu lỗi.
     6. Chuẩn chạm: nút, chip cao từ 44 điểm, chữ từ 13 điểm. */
'use strict';
const fs = require('fs'), path = require('path'), vm = require('vm'), assert = require('assert');
const dom = require('./dom_gia.js');
const BEP = path.resolve(__dirname, '../../../public/js/bep');
const doc = n => fs.readFileSync(path.join(BEP, n), 'utf8');
const KHUNG = doc('01-khung-app.js'), SX = doc('05-san-xuat.js');
const PHAN = SX.slice(SX.indexOf('var IG = '));
assert(PHAN.indexOf('function scrInGiay') > 0, 'thấy màn In giấy cho bếp trong 05');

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
  vm.createContext(g);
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
  ].join('\n'), g);
  vm.runInContext(KHUNG, g);
  vm.runInContext(PHAN, g);
  const than = () => tl.getElementById('vgbBody');
  return {
    g, tl, goi, cuaSo,
    html() { return than().innerHTML; },
    async bam(sel) { const el = tl.querySelector(sel); assert(el, 'thiếu chỗ bấm ' + sel); await than().onclick({ target: el }); await nghi(); await nghi(); },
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

const DS = { ds: [{ ma: 'BTPB90001', ten: 'Cốt thử', nhom: 'C' }, { ma: 'BTPB90002', ten: 'Kem thử', nhom: 'K' }, { ma: 'BTPB90003', ten: 'Mứt thử', nhom: 'M' }] };

(async () => {
  let moDuoc = true, loi = null;
  const may = {
    danh_sach_btp: () => DS,
    tep_in: a => { if (loi) throw new Error(loi); return { html: '<html>GIAY ' + a.loai + '</html>' }; },
  };
  const a = appMoi(may, () => moDuoc);
  await a.mo();
  /* 1. Chưa chọn món. */
  const nut = a.tl.getElementById('igInSan');
  assert(nut && nut.getAttribute('disabled') !== null, 'chưa chọn món thì nút in sẵn bị khoá');
  assert(a.html().indexOf('Chưa chọn bán thành phẩm nào') >= 0, 'trạng thái rỗng có câu chữ');
  chuanCham(a, ['[data-ig]', '[data-igto]', '#igChon', '#igInSan'], 'màn In giấy cho bếp');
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
  /* Phép thuần số tờ. */
  assert.deepEqual([a.g.igSoTo(2, 3), a.g.igSoTo(0, 3), a.g.igSoTo(3, 9), a.g.igSoTo(1, 0), a.g.igSoTo(2, 7)], [6, 0, 21, 1, 14], 'igSoTo kẹp số tờ 1..7');
  console.log('in_giay_929: 6 nhóm ca đạt');
})().catch(e => { console.error(e && e.stack || e); process.exit(1); });
