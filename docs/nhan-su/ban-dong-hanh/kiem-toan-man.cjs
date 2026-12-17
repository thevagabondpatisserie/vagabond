'use strict';
const assert = require('node:assert/strict');
const fs = require('node:fs');
const vm = require('node:vm');
const { taoLogic, dichTha, hatCai, taoAm, KIEU, HINH, viTriHat, trenDay, dangGo, quangKeo, laXoay } = require('./toan-man.js');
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
test('Đóng gói một tệp: đủ bảy hình và bốn nền, không nạp ngoài, JS phân tích được', () => {
  const html = require('./dong-goi-toan-man.cjs')();
  assert.ok(!/<script[^>]*\bsrc=/i.test(html)); assert.equal(html.match(/data:image\/webp;base64,/g).length, 15);
  const scripts = Array.from(html.matchAll(/<script>([\s\S]*?)<\/script>/g)); assert.equal(scripts.length, 1);
  new vm.Script(scripts[0][1]);
});
test('Trang không cần thư viện ngoài, có vùng an toàn, đủ bảy hình WebP', () => {
  const path = require('node:path'), html = fs.readFileSync(path.join(__dirname, 'thu-toan-man.html'), 'utf8');
  assert.ok(!/https?:/.test(html)); assert.ok(html.includes('safe-area-inset-top'));
  for (const ten of Object.keys(HINH)) assert.equal(fs.readFileSync(path.join(__dirname, 'toan-man', ten + '.webp')).toString('latin1', 8, 12), 'WEBP');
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
test('Nền: đủ ảnh lớn và nhỏ, đủ nhẹ, khoá lạ về mặc định, không dùng lại tên khoá của kiểu chuỗi', () => {
  const path = require('node:path'), { NEN, MAC_DINH, hopLe } = require('./nen-tinh-tam.js');
  assert.deepEqual(Object.keys(NEN), ['suoi', 'thac', 'chua', 'sen', 'tron']); assert.ok(NEN[MAC_DINH]);
  for (const k of Object.keys(NEN)) { assert.equal(hopLe(k), k); if (k === 'tron') continue;
    const to = fs.readFileSync(path.join(__dirname, 'nen', k + '.webp')), nho = fs.readFileSync(path.join(__dirname, 'nen', k + '-nho.webp'));
    assert.equal(to.toString('latin1', 8, 12), 'WEBP'); assert.ok(to.length < 200e3 && nho.length < 15e3); }
  for (const la of [null, '', 'khong-co', 'toString', '__proto__']) assert.equal(hopLe(la), MAC_DINH);
  assert.ok(!fs.readFileSync(path.join(__dirname, 'nen-tinh-tam.js'), 'utf8').includes('vgb_kieu_chuoi'));
});
test('Gõ: chày chạm ở 60 ms rồi về chỗ, giảm chuyển động thì đứng yên', () => {
  assert.equal(dangGo(0, false).p, 0); assert.equal(dangGo(60, false).p, 1); assert.equal(dangGo(320, false).p, 0); assert.equal(dangGo(60, true).p, 0);
});
test('Biên độ mõ 0,8, hạt 0,28, chuông 0,2',()=>{
  const ctx={sampleRate:48000,createBuffer:(ch,n)=>{const a=new Float32Array(n);return {getChannelData:()=>a};}};
  for(const [kind,peak] of [['mo',.8],['hat',.28],['chuong',.2]])assert.ok(Math.abs(taoAm(ctx,kind).getChannelData(0).reduce((m,x)=>Math.max(m,Math.abs(x)),0)-peak)<.00001);
});
console.log(count + ' nhóm kiểm đạt. Ca Node không thay kiểm cảm giác chạm và nghe trên iPhone thật.');
