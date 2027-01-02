'use strict';
const assert = require('node:assert/strict');
const fs = require('node:fs');
const vm = require('node:vm');
const { taoLogic, dichTha, hatCai, taoAm, KIEU, HINH, viTriHat, trenDay, dangGo, quangKeo, laXoay } = require('../../../public/js/tinh_tam_toan_man.js');
let count = 0;
function test(name, run) { run(); count++; console.log('Đạt: ' + name); }
function fresh(man) { const sounds = []; const l = taoLogic(k => sounds.push(k)); l.open(man); return { l, s: l.state, sounds }; }
test('Đếm theo mốc xa nhất, kéo ngược và đi lại không cộng', () => {
  const { l, s } = fresh('chuoi'); l.move(3.2); assert.equal(s.dem, 3); l.move(-2.2); assert.equal(s.dem, 3); l.move(3.9); assert.equal(s.dem, 3); l.move(4); assert.equal(s.dem, 4);
});
test('Hít về hạt gần nhất, trôi hai chiều tối đa ba hạt', () => {
  for (const p of [-18.7, -1.3, 0, .49, .51, 7.8]) {
    assert.equal(dichTha(p, 0, false), Math.round(p));
    for (const v of [-1000, -20, -3, 0, 3, 20, 1000]) {
      assert.ok(Math.abs(dichTha(p, v, false) - Math.round(p)) <= 3);
      assert.ok(Math.abs(dichTha(p, v, false) - p) <= 3);
      assert.equal(dichTha(p, v, true), Math.round(p));
    }
  }
});
test('Hạt cái ở 18 và 36, chuông chỉ tại hạt cái', () => {
  const { l, sounds } = fresh('chuoi'); l.move(36);
  assert.equal(sounds.length, 36); assert.equal(sounds.filter(k => k === 'chuong').length, 2);
  assert.equal(sounds[17], 'chuong'); assert.equal(sounds[35], 'chuong');
  assert.ok(hatCai(18)); assert.ok(!hatCai(0)); assert.ok(!hatCai(17));
  l.move(18.2); sounds.length = 0; l.move(17.9); assert.deepEqual(sounds, ['chuong']);
});
test('8 chạm mỗi giây và hai chạm cùng lúc không bị gộp', () => {
  const { l, s, sounds } = fresh('mo');
  for (const t of [0, 125, 250, 375, 500, 625, 750, 875]) { void t; l.tap(false); }
  assert.equal(s.dem, 8); assert.equal(sounds.filter(k => k === 'mo').length, 8);
  l.tap(false); l.tap(false); assert.equal(sounds.filter(k => k === 'mo').length, 10);
});
test('Cứ 5 tiếng mõ kèm đúng 1 tiếng chuông, mở lại đếm từ đầu', () => {
  const { l, sounds } = fresh('mo');
  for (let i = 0; i < 12; i++) l.tap(false);
  assert.deepEqual(sounds.map(k => k === 'mo' ? 'm' : 'C').join(''), 'mmmmmCmmmmmCmm');
  l.open('mo'); sounds.length = 0; for (let i = 0; i < 4; i++) l.tap(false); assert.ok(!sounds.includes('chuong'));
});
test('Tắt tiếng vẫn đếm, nút không tính và mở lại xoá lượt', () => {
  for (const man of ['mo', 'chuoi']) {
    const { l, s, sounds } = fresh(man); l.tap(true); assert.equal(s.dem, 0); assert.equal(sounds.length, 0);
    l.mute(); l.tap(false); l.advance(0,true); assert.equal(s.dem, 1); assert.equal(s.soTiengDaPhat, 0); assert.equal(sounds.length, 0);
    l.mute(); l.tap(false); l.advance(0,true); assert.equal(s.soTiengDaPhat, 1);
    l.close(); l.tap(false); assert.equal(s.dem, 2); l.open(man); assert.equal(s.dem, 0); assert.equal(s.viTri, 0);
  }
});
test('Không báo đã phát khi AudioContext chưa chạy', () => { const l = taoLogic(() => false); l.open('mo'); l.tap(false); assert.equal(l.state.soTiengDaPhat, 0); });
test('Ba bộ đệm hữu hạn, đúng độ dài, không clipping và về im lặng', () => {
  const ctx = { sampleRate: 48000, createBuffer: (ch, n, sr) => { const data = new Float32Array(n); return { length: n, duration: n / sr, getChannelData: () => data }; } };
  for (const [kind, duration] of [['mo', .6], ['hat', .07], ['chuong', 9]]) {
    const b = taoAm(ctx, kind), a = b.getChannelData(0);
    assert.equal(b.duration, duration); assert.ok(a.some(x => Math.abs(x) > .001));
    assert.ok(a.every(x => Number.isFinite(x) && Math.abs(x) < 1)); assert.ok(Math.abs(a[a.length - 1]) < .001);
  }
});
test('Đủ bảy hình WebP trong app, mã không cần thư viện ngoài, không gọi mạng', () => {
  const path = require('node:path'), goc = path.resolve(__dirname, '..', '..', '..', 'public');
  for (const ten of Object.keys(HINH)) assert.equal(fs.readFileSync(path.join(goc, 'images', 'ban_dong_hanh', 'toan-man', ten + '.webp')).toString('latin1', 8, 12), 'WEBP');
  for (const k of ['suoi', 'thac', 'chua', 'sen']) for (const h of ['', '-nho']) assert.equal(fs.readFileSync(path.join(goc, 'images', 'ban_dong_hanh', 'nen', k + h + '.webp')).toString('latin1', 8, 12), 'WEBP', k + h);
  const js = fs.readFileSync(path.join(goc, 'js', 'tinh_tam_toan_man.js'), 'utf8');
  assert.ok(Object.keys(globalThis.NEN_TINH_TAM.NEN).join() === 'suoi,thac,chua,sen,tron' && globalThis.NEN_TINH_TAM.hopLe('xx') === 'suoi', 'bốn nền và nền trơn, lạ thì về Dòng suối');
  assert.ok(js.includes('nenTT.go()') && js.includes("global.NEN_TINH_TAM.gan(san"), 'mở thì gắn nền, đóng thì gỡ');
  assert.ok(js.includes("'.webp'+PHIEN()") && !js.includes('module.exports=api;\n})'), 'ảnh kèm số phiên bản');
  assert.ok(/#vgbtt-loi\{position:absolute;z-index:6;top:calc\(env\(safe-area-inset-top\)/.test(js), 'khối lỗi phải nằm trong vùng nhìn thấy, trên canvas');
  // Logo tiệm trên màn: đúng tệp logo có sẵn, chạm xuyên qua được, tải hỏng thì bỏ ô ảnh.
  const logo = (js.match(/LOGO='\/assets\/vagabond\/([^']+)'/) || [])[1];
  assert.equal(logo, 'web_order/logo-trang.png'); assert.equal(fs.readFileSync(path.join(goc, logo)).toString('latin1', 1, 4), 'PNG');
  assert.ok(/#vgbtt-logo\{[^}]*pointer-events:none/.test(js), 'logo không được chặn chạm gõ mõ, lần hạt');
  assert.ok(js.includes("src=\"'+LOGO+PHIEN()+'\"") && js.includes('logoEl.onerror'), 'logo kèm số phiên bản, tải hỏng thì bỏ');
  assert.ok(!/https?:\/\//.test(js)); assert.ok(js.includes('safe-area-inset-top')); new vm.Script(js);
});
test('Nền chạy thật: mở màn, đổi nền, lưu lựa chọn, ảnh tải muộn bị bỏ, đóng màn dọn sạch', () => {
  // DOM tối thiểu, chỉ đủ cho NEN_TINH_TAM.gan. Ảnh do ca điều khiển: tải xong hay hỏng lúc nào tuỳ ca.
  const kho = {}, hen = [], anhTao = [];
  const lay = (e, sel) => { const ra = []; (function di(n) { for (const c of n.children) { const ok = sel === 'img' ? c.tag === 'img' : sel === '[data-anh]' ? c.dataset.anh !== undefined : sel === '[aria-pressed=true]' ? c.attrs['aria-pressed'] === 'true' : false; if (ok) ra.push(c); di(c); } })(e); return ra; };
  function el(tag) {
    const e = { tag, children: [], attrs: {}, dataset: {}, style: {}, className: '', textContent: '', hidden: false, parent: null, offsetWidth: 1, listeners: {}, daFocus: 0,
      get firstChild() { return this.children[0] || null; }, get lastElementChild() { return this.children[this.children.length - 1] || null; },
      appendChild(c) { if (c.parent) c.remove(); c.parent = this; this.children.push(c); return c; },
      insertBefore(c, ref) { if (c.parent) c.remove(); c.parent = this; const i = ref ? this.children.indexOf(ref) : this.children.length; this.children.splice(i < 0 ? this.children.length : i, 0, c); return c; },
      remove() { if (this.parent) { this.parent.children.splice(this.parent.children.indexOf(this), 1); this.parent = null; } },
      setAttribute(k, v) { this.attrs[k] = v; }, querySelectorAll(sel) { return lay(this, sel); }, querySelector(sel) { return lay(this, sel)[0] || null; },
      addEventListener(t, f) { (this.listeners[t] = this.listeners[t] || []).push(f); }, focus() { this.daFocus++; }, ownerDocument: null };
    e.ownerDocument = tl; return e;
  }
  const head = { children: [], appendChild(c) { this.children.push(c); } };
  const tl = { head, createElement: el, createTextNode: t => ({ tag: '#text', textContent: t, children: [], attrs: {}, dataset: {}, parent: null, remove() {} }), getElementById: id => head.children.find(c => c.id === id) || null };
  class Anh { constructor() { this.tag = 'img'; this.children = []; this.attrs = {}; this.dataset = {}; this.className = ''; this.offsetWidth = 1; this.parent = null; anhTao.push(this); } remove() { if (this.parent) { this.parent.children.splice(this.parent.children.indexOf(this), 1); this.parent = null; } } }
  const cu = { Image: globalThis.Image, setTimeout: globalThis.setTimeout, localStorage: globalThis.localStorage, nen: globalThis.NEN_TINH_TAM };
  globalThis.Image = Anh; globalThis.setTimeout = f => { hen.push(f); return hen.length; };
  globalThis.localStorage = { getItem: k => (k in kho ? kho[k] : null), setItem: (k, v) => { kho[k] = v; } };
  try {
    const NEN = globalThis.NEN_TINH_TAM;
    const man = el('div'), hang = el('div'); man.appendChild(hang); const dong = el('button'); hang.appendChild(dong);
    const t = NEN.gan(man, { duong: '/n/', hang });
    // mặc định: suối đang tải, chưa lưu gì vì chưa do người chọn
    assert.equal(anhTao.length, 1); assert.ok(anhTao[0].src.startsWith('/n/suoi.webp')); anhTao[0].onload();
    assert.equal(t.dangDung(), 'suoi'); assert.equal(man.dataset.nen, 'suoi'); assert.ok(!('vgb_nen_tinh_tam' in kho), 'tự gắn nền mặc định thì chưa lưu');
    // mở bảng, chọn thác: chưa tải xong thì vẫn là suối và chưa lưu
    t.mo(); const bang = man.children.find(c => c.className === 'ntt-che'); assert.equal(bang.hidden, false);
    const nutNen = k => bang.children[0].children[2].children.find(b => b.dataset.nen === k);
    nutNen('thac').onclick(); assert.equal(t.dangDung(), 'suoi'); assert.ok(!('vgb_nen_tinh_tam' in kho));
    // chọn tiếp chùa trước khi thác về: thác về muộn bị bỏ, chùa thắng
    nutNen('chua').onclick(); const aThac = anhTao[1], aChua = anhTao[2];
    aChua.onload(); aThac.onload();
    assert.equal(t.dangDung(), 'chua'); assert.equal(kho.vgb_nen_tinh_tam, 'chua'); assert.equal(man.dataset.nen, 'chua');
    const lopAnh = man.children[0]; assert.ok(lopAnh.children.includes(aChua) && !lopAnh.children.includes(aThac), 'ảnh tải muộn không được gắn');
    // tải hỏng: giữ nền cũ, nói rõ, không lưu
    nutNen('sen').onclick(); anhTao[3].onerror(); assert.equal(t.dangDung(), 'chua'); assert.equal(kho.vgb_nen_tinh_tam, 'chua');
    assert.ok(/Chưa tải được nền/.test(bang.children[0].children[1].textContent));
    // nền trơn: bỏ ảnh, lưu
    nutNen('tron').onclick(); assert.equal(t.dangDung(), 'tron'); assert.equal(kho.vgb_nen_tinh_tam, 'tron'); assert.equal(aChua.className, '');
    // một lần chọn đang treo rồi đóng màn: ảnh về sau không được gắn lại, màn sạch
    nutNen('thac').onclick(); const aTreo = anhTao[anhTao.length - 1];
    t.go(); aTreo.onload();
    assert.ok(!man.children.some(c => c.className === 'ntt-lop' || c.className === 'ntt-che'), 'đóng màn gỡ lớp nền và bảng'); assert.ok(!hang.children.some(c => c.textContent === 'Đổi nền'));
    assert.ok(!('thac' === kho.vgb_nen_tinh_tam), 'lượt tải treo bị huỷ, không lưu');
    // mở lại: đọc lại nền đã lưu, giá trị lạ thì về mặc định
    const ma2 = el('div'), h2 = el('div'); ma2.appendChild(h2); h2.appendChild(el('button')); anhTao.length = 0;
    NEN.gan(ma2, { duong: '/n/', hang: h2 }); assert.equal(anhTao.length, 0, 'nền trơn đã lưu thì không tải ảnh'); assert.equal(ma2.dataset.nen, 'tron');
    kho.vgb_nen_tinh_tam = 'xx'; const ma3 = el('div'), h3 = el('div'); ma3.appendChild(h3); h3.appendChild(el('button')); NEN.gan(ma3, { duong: '/n/', hang: h3 });
    assert.ok(anhTao[0].src.startsWith('/n/suoi.webp'));
  } finally { Object.assign(globalThis, { Image: cu.Image, setTimeout: cu.setTimeout, localStorage: cu.localStorage }); if (cu.Image === undefined) delete globalThis.Image; if (cu.localStorage === undefined) delete globalThis.localStorage; }
});
test('5 chạm nhanh trượt từng hạt 220 ms, đủ 5 hạt và 5 tiếng', () => {
  const {l,s,sounds}=fresh('chuoi');
  l.tap(false);l.advance(0,false);l.advance(110,false);
  assert.ok(s.viTri>.4&&s.viTri<.6);assert.equal(s.dem,0);
  for(let i=0;i<4;i++)l.tap(false);
  for(let t=120;t<=1100;t+=10)l.advance(t,false);
  assert.equal(s.viTri,5);assert.equal(s.dem,5);assert.equal(sounds.length,5);assert.ok(!l.pending());
});
test('Ba kiểu chuỗi: hạt nhỏ, không chồng nhau, dây liền khi kéo', () => {
  for (const [ten, k] of Object.entries(KIEU)) {
    assert.ok(k.hat * k.to <= .25, ten + ' hạt còn to');
    for (const [w, h] of [[390, 670], [375, 550], [430, 800]]) {
      const cho = (p, n) => viTriHat(ten, trenDay(p) - trenDay(n), w, h);
      for (let p = 0; p <= 37; p += .25) for (let n = Math.round(p) - 5; n <= Math.round(p) + 5; n++) {
        const a = cho(p, n), b = cho(p, n + 1), kc = Math.hypot(a[0] - b[0], a[1] - b[1]);
        assert.ok(kc > w * k.hat * .98, [ten, w, h, p, n, kc / w].join(' ')); assert.ok(kc < w * .42);
        const c = cho(p + .01, n); assert.ok(Math.hypot(a[0] - c[0], a[1] - c[1]) < w * .02, ten + ' giật ở ' + p);
      }
      const giua = cho(7, 7); assert.ok(Math.abs(giua[0] - w / 2) < 1 && giua[1] > h * .3 && giua[1] < h * .8);
    }
  }
});
test('Vòng tròn xoay theo ngón tay: một vòng đúng 18 hạt, ngược chiều thì lùi, qua tâm không giật', () => {
  const w = 390, h = 670, r = w * .37;
  const xoay = (chieu, xa) => { let p = 0; for (let i = 0; i < 360; i++) { const a = chieu * i * Math.PI / 180, b = chieu * (i + 1) * Math.PI / 180;
    const x = Math.cos(a) * xa, y = Math.sin(a) * xa, dx = Math.cos(b) * xa - x, dy = Math.sin(b) * xa - y; p += quangKeo('vong', w / 2 + x + dx / 2, h * .44 + y + dy / 2, dx, dy, w, h); } return p; };
  for (const xa of [r * .7, r, r * 1.25]) { assert.ok(Math.abs(xoay(1, xa) - 18) < .01); assert.ok(Math.abs(xoay(-1, xa) + 18) < .01); }
  for (let x = -20; x <= 20; x += 2) assert.ok(Math.abs(quangKeo('vong', w / 2 + x, h * .44, 0, 10, w, h)) < .3);
  assert.ok(laXoay(w / 2 + r, h * .44, 0, 8, w, h)); assert.ok(!laXoay(w / 2, h * .44 - r, 0, 8, w, h)); assert.ok(!laXoay(w / 2 + 10, h * .44, 0, 8, w, h));
  assert.ok(Math.abs(quangKeo('vong', w / 2, h * .44, 0, w * KIEU.vong.keo, w, h, true) - 1) < 1e-9);
  assert.ok(Math.abs(quangKeo('doc', 1, 1, 50, w * KIEU.doc.keo, w, h) - 1) < 1e-9);
});
test('Gõ: chày chạm ở 60 ms rồi về chỗ, giảm chuyển động thì đứng yên', () => {
  assert.equal(dangGo(0, false).p, 0); assert.equal(dangGo(60, false).p, 1); assert.equal(dangGo(320, false).p, 0); assert.equal(dangGo(60, true).p, 0);
});
test('Biên độ mõ 0,8, hạt 0,28, chuông 0,2',()=>{
  const ctx={sampleRate:48000,createBuffer:(ch,n)=>{const a=new Float32Array(n);return {getChannelData:()=>a};}};
  for(const [kind,peak] of [['mo',.8],['hat',.28],['chuong',.2]])assert.ok(Math.abs(taoAm(ctx,kind).getChannelData(0).reduce((m,x)=>Math.max(m,Math.abs(x)),0)-peak)<.00001);
});
// v1243: các bộ tiếng gõ mõ.
const TM = require('../../../public/js/tinh_tam_toan_man.js');
test('Bộ tiếng: đủ tệp MP3, mọi lần chạm trỏ đúng một đoạn có trong tệp, đoạn không đè nhau', () => {
  const path = require('node:path'), goc = path.resolve(__dirname, '..', '..', '..', 'public', 'am_thanh', 'go_mo');
  assert.deepEqual(Object.keys(TM.BO_TIENG), ['go', 'techno', 'nhip', 'lofi', 'handpan', 'satie']);
  assert.match(TM.GHI_CONG, /Erik Satie.*Kevin MacLeod.*CC BY 3\.0.*đã cắt ngắn/, 'nhạc CC BY phải ghi công');
  const canCo = [];
  for (const [k, b] of Object.entries(TM.BO_TIENG)) {
    assert.ok(b.ten && b.goi, k); if (k === 'go') continue;
    canCo.push(k + '.mp3'); if (b.nenDai) canCo.push(k + '-nen.mp3');
    for (let lan = 1; lan <= 200; lan++) { assert.ok(b.cat[TM.chonTieng(b, 'mo', lan)], k + lan); if (lan % 5 === 0) assert.ok(b.cat[TM.chonTieng(b, 'chuong', lan)], k + lan); }
    b.cat.forEach((c, i) => { if (i) assert.ok(c[0] >= b.cat[i - 1][0] + b.cat[i - 1][1], k + ' đè nhau'); });
    // 80 kbps đều: dung lượng suy ra độ dài, đủ chứa đoạn cuối và đủ một vòng nhạc nền cộng phần dư.
    const dai = t => fs.statSync(path.join(goc, t)).size * 8 / 80000, cuoi = b.cat[b.cat.length - 1];
    assert.ok(dai(k + '.mp3') > cuoi[0] + cuoi[1], k); if (b.nenDai) assert.ok(dai(k + '-nen.mp3') > b.nenDai + .5, k);
  }
  assert.deepEqual(fs.readdirSync(goc).sort(), canCo.sort(), 'không thừa, không thiếu tệp');
  assert.equal(TM.boHopLe('jazz'), 'go'); assert.equal(TM.boHopLe(null), 'go'); assert.equal(TM.boHopLe('toString'), 'go');
});
test('Techno nhịp nền: tiếng luôn rơi đúng lưới, không trùng mốc, không đợi quá hai mốc', () => {
  const b = 60 / 126 / 4; let cu = null;
  for (let i = 0; i < 400; i++) {
    const luc = 10 + i * .137, t = TM.mocNhip(luc, 10, b, cu); assert.ok(t !== null);
    const lech = Math.abs((t - 10) / b - Math.round((t - 10) / b)) * b; assert.ok(lech <= .0301, 'lệch ' + lech);
    assert.ok(t >= luc && t - luc <= 2 * b + 1e-9); if (cu !== null) assert.ok(t - cu > b / 2); cu = t;
  }
  cu = null; let bo = 0; for (let i = 0; i < 40; i++) { const luc = 10 + i * .02, t = TM.mocNhip(luc, 10, b, cu); if (t === null) bo++; else { assert.ok(t - luc <= 2 * b + 1e-9); cu = t; } }
  assert.ok(bo > 0, 'gõ quá nhanh thì bỏ bớt, không dồn hàng');
});
test('Dò đúng chỗ bắt đầu có tiếng dù máy đệm nhiều hay ít', () => {
  for (const dem of [0, .1, .126, .15]) { const a = new Float32Array(44100); for (let i = Math.round(dem * 44100); i < a.length; i++) a[i] = .5 * Math.sin(i - dem * 44100 + 1);
    assert.ok(Math.abs(TM.dauTieng({ sampleRate: 44100, getChannelData: () => a }) - Math.max(0, dem - .002)) < .001, 'đệm ' + dem); }
  assert.equal(TM.dauTieng({ sampleRate: 44100, getChannelData: () => new Float32Array(100) }), 0);
});
// Bảng Đổi tiếng chạy thật với DOM, mạng và bộ phát tiếng do ca điều khiển.
async function kiemBang() {
  const kho = {}, cho = [], phat = [];
  const loc = (e, dk, ra = []) => { for (const c of e.children) { if (dk(c)) ra.push(c); loc(c, dk, ra); } return ra; };
  function el(tag) { return { tag, children: [], attrs: {}, dataset: {}, hidden: false, textContent: '', className: '', parent: null,
    get lastElementChild() { return this.children[this.children.length - 1] || null; },
    appendChild(c) { c.parent = this; this.children.push(c); return c; }, insertBefore(c, r) { c.parent = this; this.children.splice(this.children.indexOf(r), 0, c); return c; },
    remove() { if (this.parent) this.parent.children.splice(this.parent.children.indexOf(this), 1); this.parent = null; },
    setAttribute(k, v) { this.attrs[k] = v; }, addEventListener() {}, focus() {}, querySelector() { return loc(this, c => c.attrs['aria-pressed'] === 'true')[0] || null; } }; }
  const param = () => ({ value: 1, setValueAtTime() {}, linearRampToValueAtTime() {}, cancelScheduledValues() {} });
  class Am { constructor() { this.state = 'running'; this.currentTime = 1; this.sampleRate = 8000; this.destination = {}; }
    createDynamicsCompressor() { return { threshold: param(), knee: param(), ratio: param(), attack: param(), release: param(), connect() {} }; }
    createGain() { return { gain: param(), connect() {}, disconnect() {} }; }
    createBuffer(c, n, sr) { const a = new Float32Array(n); return { length: n, sampleRate: sr, getChannelData: () => a }; }
    createBufferSource() { const n = { playbackRate: param(), connect() {}, disconnect() {}, start() { if (n.buffer && n.buffer.ten) phat.push(n); }, stop() { n.dung = true; } }; return n; }
    resume() { return Promise.resolve(); } decodeAudioData(b, ok) { ok({ ten: b, sampleRate: 8000, getChannelData: () => new Float32Array(10).fill(.5) }); } }
  const the = { document: { createElement: el }, localStorage: { getItem: k => (k in kho ? kho[k] : null), setItem: (k, v) => { kho[k] = v; } }, AudioContext: Am,
    fetch: u => new Promise((ok, loi) => cho.push({ u, xong: () => ok({ ok: true, arrayBuffer: () => Promise.resolve(u) }), hong: () => loi(Error('mạng')) })) };
  the.window = the; Object.assign(the, { console, Math, Promise, Float32Array, setTimeout });
  vm.createContext(the); vm.runInContext(fs.readFileSync(require.resolve('../../../public/js/tinh_tam_toan_man.js'), 'utf8'), the);
  const V = the.VGB_TINH_TAM, nghi = () => new Promise(r => setTimeout(r, 5)); V.unlock();
  const man = el('div'), hang = el('div'); hang.appendChild(el('button')); hang.appendChild(el('button'));
  const t = V.ganTieng(man, hang); await nghi();
  const che = man.children[0], bang = che.children[0], cau = () => bang.children[1].textContent, nut = k => loc(bang, c => c.dataset.tieng === k)[0];
  const xong = ten => cho.filter(c => new RegExp('/' + ten + '(-nen)?\\.mp3').test(c.u)).forEach(c => c.xong());
  assert.equal(hang.children[1].textContent, 'Đổi tiếng'); assert.equal(t.dangDung(), 'go'); assert.equal(cho.length, 0, 'mõ gỗ không tải gì'); assert.ok(!('vgb_tieng_mo' in kho));
  assert.ok(loc(bang, c => c.textContent === TM.GHI_CONG).length === 1, 'dòng ghi công nằm trong bảng');
  // Chọn lofi rồi đổi ý sang piano trước khi lofi về: lofi về sau không được giành chỗ.
  nut('lofi').onclick(); assert.match(cau(), /Đang tải tiếng Lofi/); nut('satie').onclick(); xong('satie'); await nghi(); xong('lofi'); await nghi();
  assert.equal(t.dangDung(), 'satie'); assert.equal(kho.vgb_tieng_mo, 'satie');
  const nen = () => phat.filter(n => n.loop && !n.dung); assert.equal(nen().length, 1, 'đúng một nhạc nền'); assert.match(nen()[0].buffer.ten, /satie-nen/);
  assert.ok(Math.abs(nen()[0].loopEnd - nen()[0].loopStart - 63.091043) < 1e-9);
  // Tải hỏng: giữ tiếng đang có, nói rõ, bấm lại thì tải lại được.
  nut('nhip').onclick(); cho.filter(c => /nhip/.test(c.u)).forEach(c => c.hong()); await nghi();
  assert.match(cau(), /Chưa tải được tiếng Techno nhịp nền/); assert.equal(t.dangDung(), 'satie'); assert.equal(kho.vgb_tieng_mo, 'satie'); assert.equal(nen().length, 1);
  cho.length = 0; nut('nhip').onclick(); xong('nhip'); await nghi(); assert.equal(t.dangDung(), 'nhip'); assert.equal(nen().length, 1); assert.match(nen()[0].buffer.ten, /nhip-nen/);
  // Codex #1274: chọn tiếng rồi rời app trước khi tải xong thì không được tự kêu; quay lại chạm mới có nhạc nền.
  nut('go').onclick(); await nghi(); phat.length = 0; the.document.hidden = true; nut('lofi').onclick(); xong('lofi'); await nghi();
  assert.equal(t.dangDung(), 'lofi'); assert.equal(kho.vgb_tieng_mo, 'lofi'); assert.equal(phat.length, 0, 'app đang ẩn thì im lặng');
  the.document.hidden = false; V.play('mo'); assert.equal(nen().length, 1); assert.match(nen()[0].buffer.ten, /lofi-nen/);
  // Về mõ gỗ: nhạc nền tắt. Đóng màn khi đang tải: tiếng về muộn không được kêu.
  nut('go').onclick(); await nghi(); assert.equal(nen().length, 0); assert.equal(kho.vgb_tieng_mo, 'go');
  nut('handpan').onclick(); t.go(); xong('handpan'); await nghi(); assert.equal(kho.vgb_tieng_mo, 'go'); assert.equal(nen().length, 0); assert.equal(man.children.length, 0); assert.equal(hang.children.length, 2);
  phat.length = 0; V.play('mo'); assert.equal(phat.length, 0, 'đóng màn thì về tiếng gốc');
  count++; console.log('Đạt: Bảng Đổi tiếng: đổi ý giữa chừng, tải hỏng, về mõ gỗ, đóng màn lúc đang tải');
}
kiemBang().then(() => console.log(count + ' nhóm kiểm đạt. Ca Node không thay kiểm cảm giác chạm và nghe trên iPhone thật.')).catch(e => { console.error(e); process.exit(1); });
