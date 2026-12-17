// Ban mau Patisserie University, net sap. Hinh roi nam o hinh/, khong dung thu vien.
const XANH='#0A35F5',NAU='#6B3A1C',GIAY='#FAF7F0',TRANG='#FFFFFF';
const A=(ten,x,y,w,xoay=0,them='')=>`<img src="hinh/${ten}.webp" alt="" style="left:${x}px;top:${y}px;width:${w}px;transform:rotate(${xoay}deg)${/lat/.test(them)?' scaleX(-1)':''}">`;
const chu=(x,y,s,lop='nhan',kieu='')=>`<p class="${lop}" style="left:${x}px;top:${y}px;${kieu}">${s}</p>`;
const giua=(x,y,s,kieu='')=>`<p class="nhan" style="left:${x-70}px;width:140px;text-align:center;top:${y}px;${kieu}">${s}</p>`;
const ve=s=>`<svg class="ve" viewBox="0 0 390 844" fill="none" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">${s}</svg>`;
const sap=s=>`<g filter="url(#sap)">${s}</g>`;
const dau=dem=>`<button class="lui" aria-label="Quay lại"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="3.2" stroke-linecap="round" stroke-linejoin="round"><path d="M20 12.5 4 12M11 4.5 3.6 12l7 7.6"/></svg></button><p class="ten">Pâtisserie University</p>${dem?`<p class="dem">${dem}</p>`:''}`;
const nut=(s,toi)=>`<button class="nut" data-toi="${toi}">${s}</button>`;
const khoi=m=>`<svg viewBox="0 0 112 112" aria-hidden="true"><path filter="url(#sap)" fill="${m}" d="M10 18C30 3 84 4 101 17c9 22 8 58-1 80-22 11-70 12-90 1C1 74 1 40 10 18Z"/></svg>`;

function banDo(){
 const duong='M420 330C300 300 206 306 206 372c0 62 104 38 104 100 0 58-190 10-196 80-6 62 186 24 196 88 6 48-120 46-330 40';
 const the=(x,y,ch)=>`<p class="nhan the" style="left:${x}px;top:${y}px">${ch}</p>`;
 const chot=(ten,x,y,w,ch,cx,cy,xoay=0)=>{const h=A(ten,x,y,w,xoay);return `<span class="bong trang">${h}</span><span class="bong mo">${h}</span>${A('khoa',x+w-20,y+w*.58,28)}${the(cx,cy,ch)}`};
 return dau()+`<p class="deco so-to" style="left:24px;top:4px;font-size:300px;color:${XANH}">12</p>`+chu(212,206,'ca liên tục','nhan','font-size:20px')
 +chu(212,238,'Học việc, còn 5 chặng','nhan','font-size:15px')+ve(sap(`<path d="${duong}" stroke="${NAU}" stroke-width="34"/>`)+`<path d="${duong}" stroke="${TRANG}" stroke-width="3" stroke-dasharray="13 19" opacity=".9"/>`)
 +A('chuong',34,302,84,-6)+the(76,386,'Chào khách')+A('cu-ngoi',222,284,156)+the(296,466,'Bánh và bảo quản')
 +chot('hop',56,460,82,'Gói hộp và nến',98,540)+chot('may-tien',276,532,74,'Thu tiền',312,616)
 +chot('thoai',48,604,80,'Khách phàn nàn',90,682)+chot('chia',262,654,72,'Mở ca, đóng ca',300,728)
 +nut('Chơi lượt hôm nay · 3 câu',2)}

function keoBanh(){
 const tu=(k,ten,x,w,y,ch)=>`<button class="tu" data-tu="${k}" style="left:${x}px" aria-label="Cất bánh vào ${ch.replace('<br>',' ')}">${A(ten,(130-w)/2,y,w)}<span>${ch}</span></button>`;
 return dau('1/3')+`<h1 class="deco" style="left:24px;top:84px;font-size:62px;font-weight:400;color:${XANH}">Bánh kem lạnh<br>cất đâu đây?</h1>`
 +`<p class="nhac" aria-live="polite" style="top:214px;font-size:17px">Đã bày ở quầy đủ 4 giờ.<br>Kéo bánh vào tủ nhé.</p>`
 +A('cu-lon',84,322,360,-4)+ve(sap(`<path d="M-10 570 400 566V590L-10 592Z" fill="${NAU}"/>`))
 +`<div class="keo" tabindex="0" role="button" aria-label="Bánh kem lạnh. Kéo vào nơi cất." style="left:12px;top:418px;width:176px;height:162px">${A('banh-lo',0,0,176,-3)}</div>`
  +tu('mat','tu-mat',0,76,8,'Tủ mát sau<br>2 đến 6 độ')+tu('quay','tu-quay',130,124,70,'Tủ trưng bày<br>&nbsp;')+tu('ke','ke',260,108,20,'Kệ thường<br>&nbsp;')}

function dungRoi(){return dau('2/3')+`<h1 class="deco" style="left:22px;top:58px;font-size:124px;font-weight:400">Đúng rồi!</h1>`
 +A('cu-mung',-26,232,432)+A('banh-vui',272,560,112,9)
 +chu(24,672,'Quá 4 giờ thì chuyển bánh về tủ mát sau,<br>ghi lên sổ Kiểm bánh.','nhan','font-size:17px')+nut('Câu tiếp theo',4)}

function tiengAnh(){
 const tv=(x,t,n,m)=>`<button class="tu-vung" data-tu-vung="${t}" aria-pressed="false" aria-label="Nghe ${t}: ${n.replace('<br>',' ')}" style="left:${x}px">${khoi(m)}<b>${t}</b><i class="nghia">${n}</i></button>`;
 return dau('3/3')+`<p class="deco" style="left:24px;top:82px;font-size:66px;color:${XANH}">Is this cake<br>nut-free?</p>`
 +A('khach',116,181,300)+ve(sap(`<path d="M-10 458 400 455V472L-10 474Z" fill="${XANH}"/>`))+A('lat-hanh-nhan',14,328,138,-2)
 +tv(16,'nut-free','không<br>chứa hạt',XANH)+tv(139,'contains','có chứa<br>&nbsp;',NAU)+tv(262,'almond','hạnh nhân<br>&nbsp;',XANH)
 +`<button class="dap" data-dung="0" style="top:614px">Yes, it is nut-free.</button><button class="dap chon" data-dung="1" style="top:680px">Sorry, it contains almonds.<svg viewBox="0 0 24 22" fill="none" stroke="currentColor" stroke-width="3.4" stroke-linecap="round" stroke-linejoin="round"><path d="M3 11l7 7L22 3"/></svg></button>`
 +nut('Xong lượt',5)}

function xongLuot(){
 // Do tu tren xuong: chiec cao dung le, chiec thap chen nhau, khong theo hang.
 const dong=[[222,206,-38,1],[300,262,64,2],[112,300,18,3],[226,296,-12,4],[-22,338,-70,2],[306,352,-28,1],[52,352,33,4],[158,366,24,2],[238,384,24,3],[-30,424,12,1],[74,430,-16,2],[176,444,9,1],[290,438,-8,4]];
 let s=dau()+`<p class="deco so-to" style="left:22px;top:-4px;font-size:320px">13</p>`+chu(236,92,'ca liên tục','nhan','font-size:19px')+chu(236,122,'3/3 câu đúng');
 dong.forEach(([x,y,r,k])=>s+=`<span data-sung="1">${A('croissant-'+k,x-4,y,134,r)}</span>`);
 const sao='M0-15 4-5 15-4 7 4 10 15 0 9-10 15-7 4-15-4-4-5Z';
 [[68,'Học việc',1],[195,'Vững nghề',0],[322,'Kèm người mới',0]].forEach(([x,t,co])=>{
  s+=co?`<span>${ve(sap(`<path d="M${x-14} 582 ${x-20} 606 ${x-9} 601 ${x} 609 M${x+14} 582 ${x+20} 606 ${x+9} 601 ${x} 609" fill="${GIAY}" stroke="${GIAY}" stroke-width="9"/><circle cx="${x}" cy="566" r="27" fill="${NAU}" stroke="${GIAY}" stroke-width="4"/><path transform="translate(${x} 566) rotate(-6)" d="${sao}" fill="${GIAY}"/>`))}</span>`
  :ve(`<g filter="url(#sap)" stroke="${GIAY}" stroke-width="3"><circle cx="${x}" cy="566" r="27" stroke-dasharray="7 8"/><path transform="translate(${x} 566) rotate(5)" d="${sao}"/></g>`);
  s+=giua(x,612,t)});
 for(let i=0;i<20;i++){const x=24+(i%10)*34.6,y=646+Math.floor(i/10)*29+(i*7%3);
  s+=`<span data-luot="${i+1}">`+(i===19?ve(`<path transform="translate(${x} ${y})" d="M2 12C3 2 27 2 29 12M2 12H29M3 16H28C28 25 4 25 3 16" stroke="${GIAY}" stroke-width="2" stroke-dasharray="4 4"/>`):A('macaron-nau',x,y,31,(i*5%7)-3))+'</span>'}
 return s+chu(24,712,'Tháng này 19/20 lượt, đúng 89%.<br>Đủ 20 lượt nhận thưởng học đều.')+nut('Vào ca thôi',1)}

let goc='mo',tieng=0;
function gocTinh(){
 let s=`<button class="vien dong" style="left:16px;top:16px">Đóng</button>`;
 if(goc==='mo') s+=`<button class="go" aria-label="Gõ mõ" style="left:0;top:90px;width:390px;height:500px">${A('ca-nghi',26,236,344)}${A('cu-thien',178,88,160,4)}${A('chay',34,128,130,0,'lat')}</button>`
  +`<p class="vien so" aria-live="polite" style="left:50%;transform:translateX(-50%);bottom:100px">${tieng} tiếng</p>`;
 else{ const cx=195,cy=338,r=150;for(let i=0;i<18;i++){const g=Math.PI/2+.37+i*(Math.PI*2-.74)/17,x=cx+r*Math.cos(g),y=cy+r*Math.sin(g),w=i%2?40:42;s+=`<span data-hat="1">${A(i%2?'hat-sang':'hat-dam',x-w/2,y-w/2,w,i*17)}</span>`}
  s=ve(`<circle cx="${cx}" cy="${cy}" r="${r}" stroke="${NAU}" stroke-width="3"/>`)+s+A('cai-nham',cx-40,cy+r-58,80)+A('cu-thien',cx-82,cy-118,164)
  +`<p class="vien so" style="left:50%;transform:translateX(-50%);bottom:100px">18 hạt</p>`}
 return s+`<div class="doi"><button data-goc="chuoi" aria-pressed="${goc==='chuoi'}">Lần chuỗi</button><button data-goc="mo" aria-pressed="${goc==='mo'}">Gõ mõ</button></div>`}

const MAN=[banDo,keoBanh,dungRoi,tiengAnh,xongLuot,gocTinh],NEN=['nen-giay','nen-giay','nen-nau','nen-giay','nen-xanh','suoi'];
const toi=n=>{location.hash='man-'+n};
function hien(){
 const n=Number((location.hash.match(/^#man-([1-6])$/)||[0,1])[1]),$=q=>document.querySelector(q);
 $('#app').innerHTML=`<section class="man ${n===3||n===5?'toi':''}" data-man="${n}" style="background-image:url(hinh/${NEN[n-1]}.webp)">${MAN[n-1]()}</section>`;
 $('.lui')?.addEventListener('click',()=>toi({1:1,2:1,3:2,4:3,5:4}[n]));$('.dong')?.addEventListener('click',()=>toi(1));
 $('.nut')?.addEventListener('click',e=>toi(e.currentTarget.dataset.toi));
 if(n===2)ganKeo();if(n===4)ganTu();
 if(n===6){document.querySelectorAll('[data-goc]').forEach(b=>b.onclick=()=>{goc=b.dataset.goc;hien()});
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
