// Chup 8 anh 780x1688 va thu thao tac. Can PU_CHROMIUM la duong dan Chromium.
const {chromium}=require('playwright'),path=require('node:path'),fs=require('node:fs'),{pathToFileURL}=require('node:url');
(async()=>{
 const ra=path.resolve(__dirname,process.env.PU_RA||'..');fs.mkdirSync(ra,{recursive:true});
 const b=await chromium.launch({executablePath:process.env.PU_CHROMIUM}),loi=[];
 const p=await b.newPage({viewport:{width:390,height:844},deviceScaleFactor:2});
 p.on('pageerror',e=>loi.push(e.message));p.on('requestfailed',r=>loi.push('Hỏng: '+r.url().split('/').pop()));
 const goc=pathToFileURL(path.join(__dirname,'index.html')).href;
 const cho=()=>p.evaluate(async()=>{await document.fonts.ready;await Promise.all([...document.images].map(i=>i.decode().catch(()=>0)))});
 const kiem=async n=>{const r=await p.evaluate(()=>{const o=[];const m=document.querySelector('.man').getBoundingClientRect();
   if(document.documentElement.scrollWidth>innerWidth)o.push('tràn ngang');
   for(const e of document.querySelectorAll('button')){const q=e.getBoundingClientRect();if(q.height<44||q.width<44)o.push('nút nhỏ: '+e.textContent)}
   const w=document.createTreeWalker(document.querySelector('.man'),4);while(w.nextNode()){const t=w.currentNode;if(!t.data.trim())continue;const g=document.createRange();g.selectNodeContents(t);const q=g.getBoundingClientRect();if(q.left<m.left+3||q.right>m.right-3)o.push('chữ chạm mép: '+t.data);if(parseFloat(getComputedStyle(t.parentElement).fontSize)<13)o.push('chữ nhỏ: '+t.data)}
   for(const i of document.images)if(!i.naturalWidth)o.push('thiếu hình '+i.src.split('/').pop());return o});r.forEach(x=>loi.push(`Màn ${n}: ${x}`))};
 const chup=async(n,ten)=>{await p.locator(`[data-man="${n}"]`).waitFor();await cho();await kiem(ten);await p.screenshot({path:path.join(ra,`pu-${ten}.png`)})};
 try{
 for(let n=1;n<=7;n++){await p.goto(`${goc}#man-${n}`);await chup(n,n)}
 await p.getByRole('button',{name:'Lần chuỗi'}).click();await chup(7,'7b');if(await p.locator('[data-hat]').count()!==18)loi.push('Sai số hạt');
 await p.getByRole('button',{name:'Gõ mõ',exact:true}).last().click();for(let i=0;i<5;i++)await p.locator('.go').click();
 if(!(await p.locator('.so').textContent()).includes('5 tiếng, 1 chuông'))loi.push('Sai nhịp chuông');
 await p.goto(goc+'#man-1');await p.locator('.nut').click();await p.locator('[data-man="2"]').waitFor();
 const keo=async(x,y)=>{await p.mouse.move(90,520);await p.mouse.down();await p.mouse.move(x,y,{steps:8});await p.mouse.up()};
 await keo(325,720);if(!(await p.locator('.nhac').textContent()).includes('Chưa phải'))loi.push('Thả sai tủ không báo');
 await keo(60,700);await p.locator('[data-man="3"]').waitFor();await p.locator('.nut').click();
 await p.locator('[data-man="4"]').waitFor();await p.locator('.nut').click();
 await p.locator('[data-tu-vung=almond]').click();if(await p.locator('[data-tu-vung=almond]').getAttribute('aria-pressed')!=='true')loi.push('Thẻ từ không bấm được');
 await p.locator('.nut').click();await p.locator('[data-man="6"]').waitFor();
 if(await p.locator('[data-sung]').count()!==13)loi.push('Sai số croissant');if(await p.locator('[data-luot]').count()!==20)loi.push('Sai số lượt');
 await p.locator('.nut').click();await p.locator('[data-man="1"]').waitFor();
 }finally{await b.close()}
 if(loi.length)throw new Error([...new Set(loi)].join('\n'));console.log('ĐẠT: 8 ảnh, phông, hình, không tràn, nút từ 44, chữ từ 13, kéo bánh, từ vựng, gõ mõ, chuyển màn.');
})().catch(e=>{console.error(e.message);process.exitCode=1});
