'use strict';
const assert = require('node:assert/strict');
const fs = require('node:fs');
const vm = require('node:vm');
const { taoLogic, dichTha, hatCai, taoAm } = require('./toan-man.js');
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
test('Đóng gói không src ngoài, escape thẻ script và JS vẫn phân tích được', () => {
  const pack = require('./dong-goi-toan-man.cjs');
  const html = pack('var REVISION="160"; var adversarial="</ScRiPt><script>";');
  assert.ok(!/<script[^>]*\bsrc=/i.test(html));
  const scripts = Array.from(html.matchAll(/<script>([\s\S]*?)<\/script>/g)); assert.equal(scripts.length, 3);
  scripts.forEach(m => new vm.Script(m[1]));
  assert.throws(() => pack('var REVISION="159";'));
});
test('Trang mới dùng đúng CDN và safe area', () => {
  const html = fs.readFileSync(require('node:path').join(__dirname, 'thu-toan-man.html'), 'utf8');
  assert.ok(html.includes('three@0.160.1')); assert.ok(html.includes('safe-area-inset-top'));
});
test('5 chạm nhanh trượt từng hạt 220 ms, đủ 5 hạt và 5 tiếng', () => {
  const {l,s,sounds}=fresh('chuoi');
  l.tap(false);l.advance(0,false);l.advance(110,false);
  assert.ok(s.viTri>.4&&s.viTri<.6);assert.equal(s.dem,0);
  for(let i=0;i<4;i++)l.tap(false);
  for(let t=120;t<=1100;t+=10)l.advance(t,false);
  assert.equal(s.viTri,5);assert.equal(s.dem,5);assert.equal(sounds.length,5);assert.ok(!l.pending());
});
test('Lõi khe kín qua 1.260 tia, chày xoay chạm ở 60 ms',()=>{
  const dir=__dirname,source=fs.readFileSync(require('node:path').join(dir,'kiem-hinh.cjs'),'utf8');
  let h=source.slice(0,source.indexOf('const symbols='));
  h+="\nfunction beanPart(root,name){return root.children.find(g=>g.userData.part===name).children[0].userData.voxels;}\n";
  h+=source.slice(source.indexOf("vm.runInContext(fs.readFileSync(path.join(__dirname,'tinh-tam.js')"),source.indexOf('let shapeMutations=0;'));
  h+=`\nconst root=calm('go-mo');checkOpaqueSlit(root);const part=n=>root.children.find(g=>g.userData.part===n);const {dangGo}=require('./toan-man.js');
    for(const age of [0,20,40,60,180,320]){const p=dangGo(age,false);part('mallet').rotation.z=p.angle;part('body').position.y=p.bodyY;checkContact(root,age===60);}
    if(dangGo(60,true).angle!==0)throw Error('Giảm chuyển động vẫn xoay');`;
  vm.runInNewContext(h,{require,__dirname:dir});
});
test('Biên độ mõ 0,8, hạt 0,28, chuông 0,2',()=>{
  const ctx={sampleRate:48000,createBuffer:(ch,n)=>{const a=new Float32Array(n);return {getChannelData:()=>a};}};
  for(const [kind,peak] of [['mo',.8],['hat',.28],['chuong',.2]])assert.ok(Math.abs(taoAm(ctx,kind).getChannelData(0).reduce((m,x)=>Math.max(m,Math.abs(x)),0)-peak)<.00001);
});
console.log(count + ' nhóm kiểm đạt. Ca Node không thay kiểm cảm giác chạm và nghe trên iPhone thật.');
