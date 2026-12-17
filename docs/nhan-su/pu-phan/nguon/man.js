// Ban mau Patisserie University, net sap. Hinh roi nam o hinh/, khong dung thu vien.
const XANH='#0A35F5',NAU='#6B3A1C',GIAY='#FAF7F0',TRANG='#FFFFFF';
const A=(ten,x,y,w,xoay=0,them='')=>`<img src="hinh/${ten}.webp" alt="" style="left:${x}px;top:${y}px;width:${w}px;transform:rotate(${xoay}deg)${/lat/.test(them)?' scaleX(-1)':''}">`;
const chu=(x,y,s,lop='nhan',kieu='')=>`<p class="${lop}" style="left:${x}px;top:${y}px;${kieu}">${s}</p>`;
const giua=(x,y,s,kieu='')=>`<p class="nhan" style="left:${x-70}px;width:140px;text-align:center;top:${y}px;${kieu}">${s}</p>`;
const ve=s=>`<svg class="ve" viewBox="0 0 390 844" fill="none" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">${s}</svg>`;
const dau=dem=>`<button class="lui" aria-label="Quay lại"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="3.2" stroke-linecap="round" stroke-linejoin="round"><path d="M20 12.5 4 12M11 4.5 3.6 12l7 7.6"/></svg></button><p class="ten">Pâtisserie University</p>${dem?`<p class="dem">${dem}</p>`:''}`;
const nut=(s,toi)=>`<button class="nut" data-toi="${toi}">${s}</button>`;
const H=(ten,x,y,cao,xoay=0)=>`<img src="hinh/${ten}.webp" alt="" style="left:${x}px;top:${y}px;height:${cao}px;transform:rotate(${xoay}deg)">`;
const mang=s=>`<p class="mang nhan">${s}</p>`;
let so=0;const to=(hinh,d)=>{const k='c'+(++so);return `<clipPath id="${k}"><path d="${d}"/></clipPath><g filter="url(#mep)"><g clip-path="url(#${k})"><image href="hinh/${hinh}.webp" width="390" height="844" preserveAspectRatio="xMidYMid slice"/></g></g>`};
const khoi=h=>`<svg viewBox="0 0 112 112" aria-hidden="true">${to(h,'M12 16C32 3 82 5 99 18c10 22 9 56 0 78-22 12-68 12-88 1C1 74 2 38 12 16Z')}</svg>`;

function banDo(){
 return dau()+H('so-12',22,78,166)+chu(284,178,'ca liên tục','nhan','font-size:18px')+chu(284,206,'Mỗi ca 3 câu')
 +A('thap-banh',8,290,350)+H('kho',57,318,40,-3)+H('vua',62,438,46,-3)+H('de',112,556,96,-2)
 +chu(206,292,'Đang học bộ Vừa','nhan','font-size:17px;color:'+XANH)+chu(206,318,'12/30 câu')
 +A('cu-chi',214,364,150)+chu(134,668,'Đủ 30/30 câu','nhan','color:'+GIAY)
 +nut('Chơi lượt hôm nay · 3 câu',2)}

function keoBanh(){
 const tu=(k,ten,x,w,y,ch)=>`<button class="tu" data-tu="${k}" style="left:${x}px" aria-label="Cất bánh vào ${ch.replace('<br>',' ')}">${A(ten,(130-w)/2,y,w)}<span>${ch}</span></button>`;
 return dau('1/3')+mang('Bộ Vừa · Bảo quản')+`<h1 style="left:22px;top:102px;font-size:0" aria-label="Bánh kem lạnh cất đâu đây?">${A('tua-banh',0,0,262)}</h1>`
 +`<p class="nhac" aria-live="polite" style="top:216px;font-size:17px">Đã bày ở quầy đủ 4 giờ.<br>Kéo bánh vào tủ nhé.</p>`
 +A('cu-lon',84,322,360,-4)+ve(to('nen-nau','M-10 570 400 566V590L-10 592Z'))
 +`<div class="keo" tabindex="0" role="button" aria-label="Bánh kem lạnh. Kéo vào nơi cất." style="left:12px;top:418px;width:176px;height:162px">${A('banh-lo',0,0,176,-3)}</div>`
  +tu('mat','tu-mat',0,76,8,'Tủ mát sau<br>2 đến 6 độ')+tu('quay','tu-quay',130,124,70,'Tủ trưng bày<br>&nbsp;')+tu('ke','ke',260,108,20,'Kệ thường<br>&nbsp;')}

function dungRoi(){return dau('1/3')+`<h1 style="left:22px;top:84px;font-size:0" aria-label="Đúng rồi!">${A('dung-roi',0,0,300)}</h1>`
 +A('cu-mung',-26,232,432)+A('banh-vui',272,560,112,9)
 +chu(24,672,'Quá 4 giờ thì chuyển bánh về tủ mát sau,<br>ghi lên sổ Kiểm bánh.','nhan','font-size:17px')+nut('Câu tiếp theo',4)}

const tick='<svg class="tick" viewBox="0 0 24 22" fill="none" stroke="currentColor" stroke-width="3.6" stroke-linecap="round" stroke-linejoin="round"><path d="M3 11l7 7L22 3"/></svg>';
const dap=(y,ds)=>ds.map(([c,dung],i)=>`<button class="dap ${dung?'chon':''}" data-dung="${dung}" style="top:${y+i*66}px">${c}${tick}</button>`).join('');

function thuongHieu(){return dau('2/3')+mang('Ôn lại · Thương hiệu')+`<h1 style="left:22px;top:102px;font-size:0" aria-label="Vagabond nghĩa là gì?">${A('tua-vagabond',0,0,222)}</h1>`
 +A('cu-doc',134,208,246)+dap(498,[['Đi lang thang, không nhà',0],['Tự do, hiện diện, không bám víu',1],['Tên một loại bánh cổ',0]])
 +`<p class="giai" aria-live="polite" style="top:702px">Cảm hứng từ bài thơ Vô khứ lai từ<br>của Thích Nhất Hạnh.</p>`+nut('Câu tiếp theo',5)}

function tiengAnh(){
 const tv=(x,t,n,m)=>`<button class="tu-vung" data-tu-vung="${t}" aria-pressed="false" aria-label="Nghe ${t}: ${n.replace('<br>',' ')}" style="left:${x}px">${khoi(m)}<b>${t}</b><i class="nghia">${n}</i></button>`;
 return dau('3/3')+mang('Bộ Vừa · Tiếng Anh')+`<h1 style="left:22px;top:102px;font-size:0" aria-label="Is this cake nut-free?">${A('tua-cake',0,0,208)}</h1>`
 +A('khach',116,181,300)+ve(to('nen-xanh','M-10 458 400 455V472L-10 474Z'))+A('lat-hanh-nhan',14,328,138,-2)
 +tv(16,'nut-free','không<br>chứa hạt','nen-xanh')+tv(139,'contains','có chứa<br>&nbsp;','nen-nau')+tv(262,'almond','hạnh nhân<br>&nbsp;','nen-xanh')
 +dap(614,[['Yes, it is nut-free.',0],['Sorry, it contains almonds.',1]])+nut('Xong lượt',6)}

function xongLuot(){
 // Do tu tren xuong: chiec cao dung le, chiec thap chen nhau, khong theo hang.
 const dong=[[222,206,-38,1],[300,262,64,2],[112,300,18,3],[226,296,-12,4],[-22,338,-70,2],[306,352,-28,1],[52,352,33,4],[158,366,24,2],[238,384,24,3],[-30,424,12,1],[74,430,-16,2],[176,444,9,1],[290,438,-8,4]];
 let s=dau()+H('so-13',22,74,164)+chu(264,92,'ca liên tục','nhan','font-size:19px')+chu(264,122,'3/3 câu đúng');
 dong.forEach(([x,y,r,k])=>s+=`<span data-sung="1">${A('croissant-'+k,x-4,y-20,134,r)}</span>`);
 const sao='M0-14C2-9 4-6 5-5 9-5 12-4 14-3 11 0 9 3 8 5 9 9 9 12 9 14 5 12 3 10 0 10-4 11-6 13-9 14-9 10-8 8-8 5-11 2-13 0-14-3-10-4-7-5-5-5-3-8-2-11 0-14Z';
 [[68,'Học việc','bộ Dễ',1],[195,'Vững nghề','bộ Vừa',0],[322,'Kèm người mới','bộ Khó',0]].forEach(([x,t,b,co])=>{
  s+=co?ve(to('nen-nau',`M${x-27} 545C${x-28} 508 ${x+28} 508 ${x+27} 545C${x+28} 582 ${x-28} 582 ${x-27} 545Z`)+`<circle filter="url(#mep)" cx="${x}" cy="545" r="29" stroke="${TRANG}" stroke-width="3.4"/><path filter="url(#mep)" transform="translate(${x} 545) rotate(-6)" d="${sao}" fill="${TRANG}"/>`)
  :ve(`<g filter="url(#mep)" stroke="${GIAY}" stroke-width="3.4"><circle cx="${x}" cy="545" r="27" stroke-dasharray="6 9"/><path transform="translate(${x} 545) rotate(5)" d="${sao}"/></g>`);
  s+=giua(x,580,t)+giua(x,600,b,'font-size:14px')});
 for(let i=0;i<20;i++){const x=24+(i%10)*34.6,y=634+Math.floor(i/10)*29+(i*7%3);
  s+=`<span data-luot="${i+1}">`+(i===19?ve(`<path filter="url(#mep)" transform="translate(${x} ${y})" d="M2 12C3 2 27 2 29 12ZM3 16H28C28 25 4 25 3 16Z" stroke="${GIAY}" stroke-width="2.2" stroke-dasharray="3 5"/>`):A('macaron-nau',x,y,31,(i*5%7)-3))+'</span>'}
 return s+chu(24,704,'Tháng này 19/20 lượt, đúng 89%.<br>Đủ 20 lượt nhận thưởng học đều.')+nut('Vào ca thôi',1)}

let goc='mo',tieng=0;
function gocTinh(){
 let s=`<button class="vien dong" style="left:16px;top:16px">Đóng</button>`;
 if(goc==='mo') s+=`<button class="go" aria-label="Gõ mõ" style="left:0;top:90px;width:390px;height:500px">${A('ca-nghi',26,236,344)}${A('cu-thien',178,88,160,4)}${A('chay',34,128,130,0,'lat')}</button>`
  +`<p class="vien so" aria-live="polite" style="left:50%;transform:translateX(-50%);bottom:100px">${tieng} tiếng</p>`;
 else{ const cx=195,cy=338,r=150;for(let i=0;i<18;i++){const g=Math.PI/2+.37+i*(Math.PI*2-.74)/17,x=cx+r*Math.cos(g),y=cy+r*Math.sin(g),w=i%2?40:42;s+=`<span data-hat="1">${A(i%2?'hat-sang':'hat-dam',x-w/2,y-w/2,w,i*17)}</span>`}
  s=ve(`<circle cx="${cx}" cy="${cy}" r="${r}" stroke="${NAU}" stroke-width="3"/>`)+s+A('cai-nham',cx-40,cy+r-58,80)+A('cu-thien',cx-82,cy-118,164)
  +`<p class="vien so" style="left:50%;transform:translateX(-50%);bottom:100px">18 hạt</p>`}
 return s+`<div class="doi"><button data-goc="chuoi" aria-pressed="${goc==='chuoi'}">Lần chuỗi</button><button data-goc="mo" aria-pressed="${goc==='mo'}">Gõ mõ</button></div>`}

const MAN=[banDo,keoBanh,dungRoi,thuongHieu,tiengAnh,xongLuot,gocTinh],NEN=['nen-giay','nen-giay','nen-nau','nen-giay','nen-giay','nen-xanh','suoi'];
const toi=n=>{location.hash='man-'+n};
function hien(){
 const n=Number((location.hash.match(/^#man-([1-7])$/)||[0,1])[1]),$=q=>document.querySelector(q);
 $('#app').innerHTML=`<section class="man ${n===3||n===6?'toi':''}" data-man="${n}" style="background-image:url(hinh/${NEN[n-1]}.webp)">${MAN[n-1]()}</section>`;
 $('.lui')?.addEventListener('click',()=>toi({1:1,2:1,3:2,4:3,5:4,6:5}[n]));$('.dong')?.addEventListener('click',()=>toi(1));
 $('.nut')?.addEventListener('click',e=>toi(e.currentTarget.dataset.toi));
 if(n===2)ganKeo();if(n===4||n===5)ganTu();
 if(n===7){document.querySelectorAll('[data-goc]').forEach(b=>b.onclick=()=>{goc=b.dataset.goc;hien()});
  $('.go')?.addEventListener('click',()=>{tieng++;$('.so').textContent=tieng+' tiếng'+(tieng%5?'':', 1 chuông');const c=$('.go img'),d=$('.go img:nth-of-type(3)');c.src='hinh/ca-go.webp';d.style.transform='translateY(14px) rotate(8deg) scaleX(-1)';clearTimeout(hien.h);hien.h=setTimeout(()=>{c.src='hinh/ca-nghi.webp';d.style.transform='scaleX(-1)'},260)})}
}
function ganKeo(){
 const k=document.querySelector('.keo'),nhac=document.querySelector('.nhac');let d=null;
 const chon=t=>{if(t==='mat')toi(3);else nhac.textContent='Chưa phải. Bánh này cần chỗ lạnh hơn.'};
 k.onpointerdown=e=>{d=[e.clientX,e.clientY];k.setPointerCapture(e.pointerId)};
 k.onpointermove=e=>{if(d)k.style.transform=`translate(${e.clientX-d[0]}px,${e.clientY-d[1]}px)`};
 k.onpointerup=e=>{if(!d)return;d=null;k.style.transform='';k.style.pointerEvents='none';const t=document.elementFromPoint(e.clientX,e.clientY)?.closest('[data-tu]');k.style.pointerEvents='';if(t)chon(t.dataset.tu)};
 k.onpointercancel=()=>{d=null;k.style.transform=''};
 document.querySelectorAll('[data-tu]').forEach(b=>b.onclick=()=>chon(b.dataset.tu));
}
function ganTu(){
 document.querySelectorAll('.tu-vung').forEach(b=>b.onclick=()=>{b.setAttribute('aria-pressed',b.getAttribute('aria-pressed')!=='true');const g=window.speechSynthesis?.getVoices().find(v=>v.localService&&v.lang.startsWith('en'));if(g){speechSynthesis.cancel();const u=new SpeechSynthesisUtterance(b.dataset.tuVung);u.voice=g;u.lang=g.lang;u.rate=.8;speechSynthesis.speak(u)}});
 document.querySelectorAll('.dap').forEach(b=>b.onclick=()=>{document.querySelectorAll('.dap').forEach(o=>o.classList.toggle('chon',o.dataset.dung==='1'))});
}
addEventListener('hashchange',hien);hien();
