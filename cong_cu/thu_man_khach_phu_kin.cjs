/* Thử trên Chromium THẬT: cú chạm của thu ngân chuyển sang màn khách có phủ kín được không.
 * Chỉ giả lập việc máy có màn phụ. Chạy: NODE_PATH=$(npm root -g) xvfb-run -a node cong_cu/thu_man_khach_phu_kin.cjs */
'use strict';
const assert=require('assert');
const {chromium}=require('playwright');const http=require('http'),fs=require('fs');const R=require('path').join(__dirname,'../vagabond/');
const A=`<body style="height:100vh"><div id=posNd></div><button id=cfdMoNut>Mo</button><button id=in>In</button><input id=o><span id=cfdChip></span><script>function toast(t){console.log(t)};async function api(){return {ds:[]}};function posLaCk(){return false}</script><script src=/25.js></script><script>cfdGan();cfdDay({mon:[{ten:'Banh mau',qty:1,rate:1000}],pt:'Tien mat'},{ten:'Q'},1000);document.getElementById('in').onclick=()=>{window.inra=window.open('about:blank','_blank','popup=1,width=200,height=200')}</script>`;
(async()=>{const s=http.createServer((q,r)=>{const u=q.url.split('?')[0];const h=(t,b)=>{r.setHeader('content-type',t+';charset=utf-8');r.end(b)};
if(u=='/a')return h('text/html',A);if(u=='/25.js')return h('text/javascript',fs.readFileSync(R+'public/js/bep/25-man-hinh-khach.js'));if(u=='/man-hinh-khach')return h('text/html',fs.readFileSync(R+'www/man-hinh-khach.html','utf8'));r.statusCode=404;r.end()}).listen(8124);
const b=await chromium.launch({headless:false,args:['--no-sandbox']});const c=await b.newContext({viewport:null});const p=await c.newPage();p.on('console',m=>console.log('  [a]',m.text()));p.on('pageerror',e=>console.log('  [loi]',e.message));
// Xvfb chi co mot man: gia lap man phu, phan con lai la that
await p.addInitScript(()=>{if(location.pathname!='/a')return;Object.defineProperty(screen,'isExtended',{get:()=>true});window.getScreenDetails=async()=>({screens:[{isPrimary:true},{isPrimary:false,availLeft:100,availTop:50,availWidth:800,availHeight:500}]})});
await p.goto('http://localhost:8124/a');
const chip=()=>p.textContent('#cfdChip'); const kin=w=>w.evaluate(()=>!!document.fullscreenElement);
const [w]=await Promise.all([p.waitForEvent('popup'),p.click('#cfdMoNut')]);await p.waitForTimeout(3500);
console.log('1 mo xong:',await kin(w),await chip());
await p.click('#o');await p.waitForTimeout(1500);assert(await kin(w),'một cú chạm là phủ kín');console.log('2 mot cu cham:',await kin(w),await chip(),'focus chinh',await p.evaluate(()=>[document.hasFocus(),document.activeElement.id]));
await p.keyboard.type('abc');console.log('  go:',await p.inputValue('#o'));
await w.evaluate(()=>document.exitFullscreen());await p.reload();await p.waitForTimeout(3500);
console.log('3 tai lai app, chua kin:',await kin(w),await chip());
const [i]=await Promise.all([p.waitForEvent('popup'),p.click('#in')]);await p.waitForTimeout(1000);console.log('4 nut in van mo duoc cua so:',!!i,'kin',await kin(w));await i.close();
await p.waitForTimeout(3200);await p.click('#o');await p.waitForTimeout(1500);assert(await kin(w),'tải lại app vẫn nối được');console.log('5 cham tiep:',await kin(w),await chip());
await w.evaluate(()=>document.exitFullscreen());await p.waitForTimeout(3500);await p.click('#cfdMoNut');await p.waitForTimeout(1500);assert(await kin(w),'bấm Mở khi đang mở');console.log('6 bam Mo khi dang mo:',await kin(w),'so cua so',c.pages().length);
await b.close();s.close()})().catch(e=>{console.log(e);process.exit(1)});
