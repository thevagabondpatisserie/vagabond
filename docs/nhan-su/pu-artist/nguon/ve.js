'use strict';
const C={blue:'#4FDCF2',ink:'#141311',cream:'#F6F0E4',wine:'#6E1423',orange:'#F26A3D',yellow:'#F5B83D',pink:'#F3B7B4',olive:'#5E7B3A',locked:'#2FB9CF',gray:'#3A3835',baked:'#D9822B',skin:'#D98A5B'};
const path=(d,fill,extra='')=>`<path d="${d}" fill="${fill}" ${extra}/>`;
const line=(d,color=C.ink,width=3,extra='')=>path(d,'none',`stroke="${color}" stroke-width="${width}" stroke-linecap="round" stroke-linejoin="round" ${extra}`);
const txt=(x,y,s,size=15,color=C.ink,cls='',extra='')=>`<text x="${x}" y="${y}" fill="${color}" class="${cls}" style="font-size:${size}px" ${extra}>${s}</text>`;
const group=(x,y,scale,inner,rotate=0)=>`<g transform="translate(${x} ${y}) rotate(${rotate}) scale(${scale})">${inner}</g>`;
const eyes=(x=0,y=0,look=1)=>`<ellipse cx="${x}" cy="${y}" rx="4" ry="5" fill="${C.ink}"/><ellipse cx="${x+22}" cy="${y-2}" rx="4" ry="5" fill="${C.ink}"/>${line(`M${x+7} ${y+13} q9 ${look>0?10:-9} 16 -3`,C.ink,3)}`;
const star=(color)=>path('M0 -16 L5 -5 18 -3 9 6 11 19 0 12 -12 18 -9 5 -18 -4 -5 -6 Z',color);
const lock=(color=C.ink)=>line('M-5 0 V-5 C-5 -14 6 -13 6 -5 V0',color,2.5)+path('M-9 -1 L10 -1 9 14 -9 13Z',color)+line('M0 4 V8',C.blue,2);
const sound=()=>path('M-11 -4 L-6 -4 0 -10 0 10 -6 4 -11 4Z',C.ink)+line('M5 -5 Q12 0 5 6 M9 -10 Q21 0 9 11',C.ink,2);
function penguin(pose='lean',dark=false){const body=dark?C.blue:C.ink;return `${pose==='celebrate'?path('M68 164 C12 129 -6 35 -35 13 C-62 -6 -62 41 -43 88 C-24 150 8 201 64 222 L100 189Z',body)+path('M190 175 C228 126 236 48 263 14 C282 -14 302 14 286 68 C271 132 250 202 194 236Z',body):path('M69 168 C27 150 7 172 -16 180 L-45 166 Q-58 165 -48 180 L-20 199 Q-9 204 6 194 L59 204Z',body)+path('M191 167 C225 184 252 243 233 263 C216 274 206 222 175 214Z',body)}${path('M117 80 C65 76 41 128 43 197 C31 231 25 292 59 316 C92 343 183 334 208 306 C236 280 212 210 206 183 C206 121 177 83 117 80Z',body)}${path('M84 127 C106 112 120 136 128 146 C145 117 173 114 186 145 L181 228 C211 272 180 309 132 311 C74 315 57 277 76 236Z',C.cream)}<ellipse cx="103" cy="158" rx="16" ry="25" fill="${C.cream}"/><ellipse cx="153" cy="154" rx="17" ry="26" fill="${C.cream}"/><ellipse cx="108" cy="${pose==='celebrate'?150:151}" rx="7" ry="15" fill="${C.ink}"/><ellipse cx="158" cy="${pose==='celebrate'?146:147}" rx="7" ry="15" fill="${C.ink}"/>${path('M115 179 Q132 174 148 180 L131 194 Q124 196 115 179Z',C.orange)}${line(pose==='celebrate'?'M123 201 Q137 216 151 198':'M131 202 Q141 205 146 199',C.ink,2.5)}${path('M81 236 L97 225 103 246 159 245 166 220 179 229 177 289 82 288Z',C.blue)}${path('M82 308 L65 329 Q71 339 111 333 L119 313Z',C.orange)}${path('M149 314 L153 335 199 332 Q207 321 176 309Z',C.orange)}${group(pose==='celebrate'?5:0,pose==='celebrate'?-12:0,1,path('M67 94 L63 58 C34 58 35 18 61 19 C67 -9 105 -5 116 12 C140 -15 179 1 178 25 C209 20 220 59 194 65 L188 99Z',C.cream)+path('M65 77 L190 81 188 101 67 96Z',C.blue),pose==='celebrate'?-18:0)}`;}
function cake(happy=false){
// Low cylinder; the open wedge exposes two cream seams on both cut faces.
return path('M5 53 Q25 20 118 20 Q210 18 241 51 L239 132 Q199 169 110 166 Q36 166 7 139Z',C.orange)
+path('M7 66 Q55 92 159 80 L159 108 Q57 126 7 99Z M7 120 Q57 146 159 126 L159 141 Q57 158 7 135Z',C.cream)
+path('M6 51 C14 18 85 9 139 17 Q214 19 241 51 L171 62 151 98 Q56 112 7 73Z',C.cream)
+path('M151 98 L171 62 171 130 151 157Z',C.yellow)
+path('M171 62 L241 51 239 132 171 130Z',C.yellow)
+path('M151 116 L171 82 240 72 240 82 171 93 151 127Z M151 141 L171 108 239 105 239 116 171 119 151 151Z',C.cream)
+path('M11 66 Q24 73 25 92 Q32 120 39 88 L42 79Z',C.cream)
+path('M79 34 Q66 21 74 8 Q81 -1 91 8 Q101 19 90 34Z',C.orange)
+`<ellipse cx="75" cy="116" rx="4" ry="6" fill="${C.ink}"/><ellipse cx="99" cy="115" rx="4" ry="6" fill="${C.ink}"/>`
+line(happy?'M80 131 Q90 143 101 128':'M80 138 Q89 127 100 136',C.ink,3);
}

function croissant(expression=0){
// Five overlapping lobes, a high middle and pointed downward-curving tips.
return path('M-49 25 Q-55 3 -33 -9 Q-19 -28 2 -26 Q29 -25 39 -6 Q54 4 48 26 L35 19 Q18 8 0 13 Q-21 7 -37 22Z',C.baked)
+path('M-49 25 Q-52 4 -33 -9 Q-24 -10 -22 1 L-27 14 Q-40 14 -49 25Z',C.yellow)
+path('M48 26 Q52 5 37 -6 Q26 -13 23 0 L27 14 Q41 16 48 26Z',C.yellow)
+path('M-34 4 Q-35 -15 -18 -21 Q-8 -22 -7 -9 L-9 11 Q-21 22 -29 15Z',C.baked)
+path('M29 13 Q39 0 25 -17 Q14 -26 7 -15 L6 11 Q19 21 29 13Z',C.baked)
+path('M-15 -16 Q-12 -31 4 -29 Q19 -28 18 -13 L14 12 Q2 22 -12 13Z',C.yellow)
+`<ellipse cx="-5" cy="-4" rx="1.9" ry="2.4" fill="${C.ink}"/><ellipse cx="5" cy="${expression%3-5}" rx="1.9" ry="2.4" fill="${C.ink}"/>`
+line(expression%3===0?'M-3 4 Q2 10 6 3':expression%3===1?'M-4 4 L5 4':'M-3 4 Q4 7 6 1',C.ink,1.5);
}

function badge(x,y,label,active){return group(x,y,1,path('M-26 14 L-29 58 -3 46 22 59 26 12Z',active?C.orange:C.gray)+path('M-39 -6 Q-44 -36 -9 -41 C15 -47 40 -30 39 -2 C45 25 17 40 -7 36 C-28 35 -44 22 -39 -6Z',active?C.orange:C.gray)+group(0,-2,1,star(active?C.yellow:C.cream)))+txt(x,y+80,label,14,C.cream,'','text-anchor="middle"');}
const backIcon=(color)=>`<svg viewBox="0 0 24 24" aria-hidden="true">${line('M19 12 H4 M10 5 L3 12 10 19',color,2)}</svg>`;
function header(color=C.ink,count=''){return txt(61,39,'Pâtisserie University',15,color)+(count?txt(365,80,count,36,color,'deco','text-anchor="end"'):'');}
function ribbon(x,y,w,label,fill,size,angle,height=70){return group(x,y,1,path(`M0 2 L${w} 0 ${w-3} ${height-2} 2 ${height}Z`,fill)+txt(16,height-(height>100?27:17),label,size,C.ink,'deco','stroke="'+C.ink+'" stroke-width="1" paint-order="stroke"'),angle);}

function mapScreen(){
let art=header()+txt(20,248,'12',300,C.ink,'deco','stroke="'+C.ink+'" stroke-width="2" paint-order="stroke"')+txt(178,235,'ca liên tục',15)+txt(24,273,'Học việc',15)+txt(281,273,'Vững nghề',15);
for(let i=0;i<6;i++)art+=`<circle cx="${141+i*19}" cy="268" r="3.5" fill="${i?C.cream:C.ink}"/>`;
art+=line('M-32 338 C46 301 167 304 199 351 C233 404 71 412 73 468 C76 512 336 442 413 491 C465 534 252 558 150 574 C48 591 59 630 147 644 C248 659 371 628 356 682 C343 722 102 710 -22 754',C.cream,38);
const bell=path('M-29 9 L-21 -3 Q-23 -27 -3 -30 C18 -35 28 -14 23 -1 L32 12Z',C.yellow)+line('M-34 17 L35 15',C.ink,3)+path('M-6 19 Q2 33 9 19Z',C.ink);
art+=group(47,317,.75,bell)+txt(16,361,'Chào khách',15);
for(let i=0;i<3;i++)art+=group(24+i*20,380,.34,star(C.ink));
art+=group(115,355,.52,cake(true),-6)+group(263,315,.46,penguin())+txt(112,451,'Bánh và bảo quản',15);
const parcel=path('M-31 -19 L28 -24 34 24 -28 28Z',C.locked)+line('M0 -22 L3 26 M-29 -5 L31 -9',C.cream,4)+line('M1 -24 C-29 -51 -30 -15 1 -24 C29 -51 35 -20 1 -24',C.locked,7);
let register=path('M-29 -35 L19 -37 22 -9 36 18 35 29 -36 29 -35 9 -17 -8Z',C.locked)+path('M-22 -29 L12 -30 13 -16 -21 -15Z',C.cream)+line('M-27 20 L27 20 M-5 24 H7',C.cream,2);
for(let j=0;j<6;j++) register+=`<circle cx="${-13+j%3*12}" cy="${Math.floor(j/3)*8}" r="2.7" fill="${C.cream}"/>`;
const speech=path('M-35 -24 Q-3 -38 31 -22 L37 12 -1 22 -23 39 -21 19 -36 15Z',C.locked)+group(-13,-10,.7,eyes(0,0,-1))+line('M-7 8 L0 4 6 9 14 5',C.ink,2);
const key=path('M-33 -8 C-42 -40 1 -44 6 -16 L36 1 29 13 20 6 14 16 -2 4 C-19 14 -29 3 -33 -8Z',C.locked)+`<circle cx="-18" cy="-19" r="6" fill="${C.cream}"/>`;
art+=group(66,480,.76,parcel)+group(99,484,.55,lock())+txt(13,520,'Gói hộp và nến',15)
+group(306,510,.85,register)+group(346,522,.55,lock())+txt(275,591,'Thu tiền',15)
+group(89,622,.78,speech)+group(128,630,.55,lock())+txt(16,672,'Khách phàn nàn',15)
+group(304,662,.8,key)+group(343,666,.55,lock())+txt(220,747,'Mở ca đóng ca',15);
return {art,button:'Chơi lượt hôm nay · 3 câu',next:2};
}

function dragScreen(){
let art=header(C.cream,'1/3')+ribbon(23,94,245,'Bánh kem lạnh',C.yellow,63,-4,86)+ribbon(48,187,231,'cất đâu đây?',C.blue,65,3,82)+txt(24,300,'Đã bày ở quầy đủ 4 giờ.',15,C.cream);
art+=`<g id="cake-drag" class="draggable" tabindex="0" role="button" aria-label="Bánh kem lạnh. Chọn bánh rồi chọn nơi cất.">${group(-21,321,1.08,cake(),6)}</g>`;
art+=group(304,353,.43,penguin())+txt(235,528,'Kéo bánh',14,C.cream)+txt(235,549,'vào tủ nhé.',14,C.cream);
art+=group(344,289,.65,line('M0 0 H24 M0 36 H24 M3 1 C3 13 20 22 21 35 M21 1 C21 13 4 22 3 35',C.cream,3)+path('M6 4 L18 4 12 13Z M6 32 L12 24 18 32Z',C.yellow));
// Tall cold cabinet with two doors, glass, cakes, feet and a cut-paper snowflake.
art+=path('M-5 568 L119 564 120 780 -5 782Z',C.blue)+path('M9 583 L102 581 103 653 9 654Z M10 667 L104 665 104 749 11 751Z',C.wine)+line('M111 603 V628 M112 694 V721',C.ink,3)+path('M9 780 H26V793H9Z M92 780H109V793H92Z',C.blue)+group(19,604,.27,cake(true))+group(23,700,.27,cake(true))+group(54,680,.65,line('M0 -12 V12 M-10 -6 L10 6 M-10 6 L10 -6',C.cream,3));
// The display is a wide counter, with a curved glass front and two cake shelves.
art+='<g transform="translate(0 158) scale(1 .8)">'+path('M128 685 Q135 634 176 631 L261 631 264 753 127 754Z',C.cream)+path('M137 686 Q145 643 178 642 L253 642 254 728 137 730Z',C.wine)+group(148,649,.23,cake(true))+group(196,650,.21,cake(true))+group(158,693,.24,cake(true))+line('M138 689 H254 M138 731 H254',C.cream,4)+path('M132 754 H259V785H132Z',C.cream)+'</g>';
// Three solid-backed shelves: baguettes above, round loaves below.
art+=path('M274 596 L394 588 399 785 273 787Z',C.orange);
for(let y of [607,665,725]) art+=path(`M283 ${y} L385 ${y-3} 387 ${y+43} 283 ${y+44}Z`,C.wine);
for(let x of [295,324,353]) art+=group(x,641,1,path('M-6 9 L-9 -17 Q-8 -35 0 -35 Q8 -33 7 -20 L9 9Z',C.yellow)+line('M-4 -21 L4 -24 M-3 -10 L4 -13',C.orange,2),12);
for(let y of [699,757]) for(let x of [303,355]) art+=group(x,y,1,path('M-17 6 Q-24 -15 -3 -20 Q20 -21 20 6Z',C.yellow)+line('M-6 -12 L-1 -4 M3 -13 L9 -5',C.orange,2));
art+=path('M-5 794 H125 V850 H-5Z',C.blue)+path('M125 794H269V850H125Z',C.cream)+path('M269 794H397V850H269Z',C.orange)+txt(9,813,'Tủ mát sau',14)+txt(9,836,'2 đến 6 độ',14)+txt(132,813,'Tủ trưng bày',14)+txt(283,813,'Kệ thường',14);
return {art,html:`<p class="drop-note" aria-live="polite"></p><button class="store" data-store="cold" aria-label="Cất bánh vào tủ mát sau 2 đến 6 độ"></button><button class="store" data-store="display" aria-label="Cất bánh vào tủ trưng bày"></button><button class="store" data-store="shelf" aria-label="Cất bánh vào kệ thường"></button>`};
}

function correctScreen(){return {art:header(C.ink,'2/3')+ribbon(20,110,255,'Đúng rồi!',C.cream,96,-5,108)+group(10,300,1.47,penguin('celebrate'))+group(291,112,.36,cake(true).replaceAll(C.yellow,C.wine),16)+path('M-8 651 L402 625 402 855 -8 855Z',C.ink)+txt(26,681,'Quá 4 giờ thì chuyển bánh về',15,C.cream)+txt(26,707,'tủ mát sau, ghi lên sổ Kiểm bánh.',15,C.cream),button:'Câu tiếp theo',next:4};}

function wordButton(x,term,meaning,color,angle){return `<button class="word" style="left:${x}%" data-term="${term}" aria-label="Nghe ${term}: ${meaning.replaceAll('|',' ')}" aria-pressed="false"><svg viewBox="0 0 116 140" aria-hidden="true"><g transform="rotate(${angle} 58 70)">${path('M6 28 C19 1 75 0 99 20 C120 38 116 105 92 126 C62 147 8 124 4 89Z',color)}${txt(58,46,term,14,C.ink,'term','text-anchor="middle"')}${meaning.split('|').map((v,i)=>txt(58,70+i*19,v,14,C.ink,'meaning','text-anchor="middle"')).join('')}${group(59,112,.7,sound())}</g></svg></button>`;}

function englishScreen(){let art=header(C.ink,'3/3');
art+=path('M254 152 C244 91 314 83 352 100 Q404 125 405 244 L253 239Z',C.ink)+path('M276 148 Q311 158 350 128 L372 181 Q377 223 338 243 L309 245 Q270 221 270 183Z',C.skin)+path('M315 242 Q347 225 399 264 L413 432 304 432 310 302Z',C.olive);
// Sleeve runs continuously from shoulder to a planted elbow and up to the wrist.
art+=path('M363 281 Q380 291 375 319 L319 394 Q304 413 280 402 Q264 398 263 377 L264 260 289 258 294 356 334 297Z',C.olive)+path('M264 264 L261 229 Q258 212 265 205 L277 192 Q282 189 284 196 L276 214 288 207 Q295 204 296 210 L284 232 287 264Z',C.skin)+`<circle cx="276" cy="213" r="7" fill="${C.skin}"/>`;
art+=`<ellipse cx="291" cy="184" rx="3" ry="4" fill="${C.ink}"/><ellipse cx="327" cy="185" rx="3" ry="4" fill="${C.ink}"/>`+line('M310 184 L303 202 311 204 M310 219 Q323 225 331 215',C.ink,2.5);
art+=path('M-15 109 Q83 81 224 112 L221 235 251 262 203 248 Q73 270 -12 241Z',C.cream)+txt(22,160,'Is this cake',43,C.ink,'deco')+txt(22,211,'nut-free?',52,C.ink,'deco');
art+=path('M-8 407 L399 402 400 436 -8 437Z',C.wine);
art+=group(32,288,1,path('M0 53 L92 5 138 52 136 104 4 127Z',C.orange)+path('M3 92 L137 69 137 82 4 106Z',C.cream)+path('M0 53 L92 5 138 52 4 77Z',C.cream)+path('M4 115 L136 92 136 104 4 127Z',C.cream)+group(42,87,.7,eyes()));
for(const [x,y,r] of [[75,324,-25],[106,316,22],[126,336,65],[62,344,5],[97,344,-40]])art+=group(x,y,1,path('M0 -8 Q12 -1 0 9 Q-9 1 0 -8Z',C.cream,`stroke="${C.yellow}" stroke-width="1.5"`),r);
return {art,html:wordButton(3,'nut-free','không|chứa hạt',C.blue,-4)+wordButton(35,'contains','có chứa',C.orange,3)+wordButton(67,'almond','hạnh nhân',C.cream,-3)+`<button class="answer first" aria-pressed="false">Yes, it is nut-free.</button><button class="answer second" aria-pressed="true">Sorry, it contains almonds.<svg width="24" height="22" viewBox="0 0 24 22">${line('M3 11 L10 18 22 3',C.cream,3)}</svg></button><p class="sr-only" id="answer-note" aria-live="polite"></p>`,button:'Xong lượt',next:5};}

function finishScreen(){let art=header(C.cream)+group(21,45,1,txt(0,207,'13',300,C.blue,'deco','transform="scale(1 1.23)"'))+txt(188,217,'ca liên tục',15,C.cream)+txt(188,243,'3/3 câu đúng',15,C.cream);
// Back to front: three lean against the numeral, then two packed rows form a base.
const pile=[[30,305,-19],[107,319,12],[185,324,-18],[256,350,19],[329,357,-18],[6,368,-28],[80,371,9],[154,377,-10],[226,410,18],[302,419,-9],[380,423,24],[55,417,-14],[133,420,10]];
pile.forEach(([x,y,r],i)=>art+=group(x,y,.94,`<g data-croissant="${i+1}">${croissant(i)}</g>`,r));
for(const [x,label,on] of [[65,'Học việc',true],[195,'Vững nghề',false],[325,'Kèm người mới',false]]) art+=group(x,525,.8,badge(0,0,'',on))+txt(x,602,label,14,C.cream,'','text-anchor="middle"');
for(let i=0;i<20;i++){const x=28+(i%10)*35+(i>9?8:0),y=639+Math.floor(i/10)*25;const color=[C.blue,C.cream,C.yellow,C.orange][i%4];art+=group(x,y,1,`<g data-macaron="${i+1}">`+(i===19?line('M-13 -3 Q-13 -11 0 -11 Q14 -11 13 -3 L13 5 Q0 12 -13 5Z',C.cream,1.6,'stroke-dasharray="3 3"'):path('M-13 -2 Q-14 -12 0 -12 Q14 -12 13 -2Z',color)+path('M-13 3 L13 3 Q13 12 0 11 Q-14 10 -13 3Z',color)+line('M-13 0 L-9 -1 -4 1 1 -1 6 1 13 0',C.cream,2)+`<ellipse cx="-4" cy="-6" rx="1.2" ry="1.5" fill="${C.ink}"/><ellipse cx="4" cy="-6" rx="1.2" ry="1.5" fill="${C.ink}"/>`)+'</g>');}
art+=txt(24,709,'Tháng này 19/20 lượt, đúng 89%,',14,C.cream)+txt(24,733,'đủ 20 lượt nhận thưởng học đều',14,C.cream);return {art,button:'Vào ca thôi',next:1};}

const screens=[mapScreen,dragScreen,correctScreen,englishScreen,finishScreen];
const grounds=[C.blue,C.wine,C.yellow,C.pink,C.ink];
function navigate(n){location.hash=`man-${n}`;}
function render(){const match=location.hash.match(/^#man-([1-5])$/);const number=match?Number(match[1]):1;const data=screens[number-1]();document.getElementById('app').innerHTML=`<section class="screen" data-screen="${number}" style="--ground:${grounds[number-1]}"><svg class="canvas" viewBox="0 0 390 844" xmlns="http://www.w3.org/2000/svg" aria-label="${['Bản đồ','Kéo bánh','Đúng rồi','Tiếng Anh','Xong lượt'][number-1]}">${data.art}</svg><button class="back" aria-label="Quay lại">${backIcon(number===2||number===5?C.cream:C.ink)}</button>${data.html||''}${data.button?`<button class="primary" data-next="${data.next}">${data.button}</button>`:''}</section>`;
document.querySelector('.back').onclick=()=>navigate(Math.max(1,number-1));document.querySelector('.primary')?.addEventListener('click',()=>navigate(data.next));
if(number===2)setupDrag();if(number===4)setupWords();}
function setupDrag(){const cakeNode=document.getElementById('cake-drag');let start=null;let selected=false;const note=document.querySelector('.drop-note');function choose(kind){if(kind==='cold'){navigate(3);}else{note.textContent='Đã bày ở quầy đủ 4 giờ.';cakeNode.setAttribute('transform','translate(0 0)');selected=false;}}
cakeNode.addEventListener('pointerdown',e=>{start={x:e.clientX,y:e.clientY};selected=true;cakeNode.setPointerCapture(e.pointerId);});cakeNode.addEventListener('pointermove',e=>{if(!start)return;const scale=390/document.querySelector('.screen').getBoundingClientRect().width;cakeNode.setAttribute('transform',`translate(${(e.clientX-start.x)*scale} ${(e.clientY-start.y)*scale})`);});cakeNode.addEventListener('pointerup',e=>{if(!start)return;start=null;cakeNode.releasePointerCapture(e.pointerId);cakeNode.setAttribute('transform','translate(0 0)');const target=document.elementFromPoint(e.clientX,e.clientY)?.closest('[data-store]');if(target)choose(target.dataset.store);});cakeNode.addEventListener('pointercancel',()=>{start=null;cakeNode.setAttribute('transform','translate(0 0)');});cakeNode.addEventListener('keydown',e=>{if(e.key==='Enter'||e.key===' '){e.preventDefault();selected=true;document.querySelector('[data-store]').focus();}});document.querySelectorAll('[data-store]').forEach(b=>b.onclick=()=>{if(selected)choose(b.dataset.store);else{selected=true;note.textContent='Kéo bánh vào tủ nhé.';}});}
function setupWords(){document.querySelectorAll('.word').forEach(b=>b.onclick=()=>{const flipped=b.classList.toggle('flipped');b.setAttribute('aria-pressed',String(flipped));if('speechSynthesis'in window){const voices=window.speechSynthesis.getVoices();const localVoice=voices.find(v=>v.localService&&v.lang.startsWith('en'));if(localVoice){window.speechSynthesis.cancel();const utterance=new SpeechSynthesisUtterance(b.dataset.term);utterance.voice=localVoice;utterance.lang=localVoice.lang;utterance.rate=.8;window.speechSynthesis.speak(utterance);}}});document.querySelector('.answer.first').onclick=()=>{document.getElementById('answer-note').textContent='almond / hạnh nhân. Sorry, it contains almonds.';document.querySelector('[data-term="almond"]').classList.add('flipped');document.querySelector('[data-term="almond"]').setAttribute('aria-pressed','true');};document.querySelector('.answer.second').onclick=()=>{document.getElementById('answer-note').textContent='Đúng rồi!';};}
window.addEventListener('hashchange',render);render();
