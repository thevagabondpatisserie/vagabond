/* Góc tĩnh toàn màn hình trong app /bep (anh Việt 16-17/12/2026): Lần chuỗi tịnh tâm, Gõ mõ tịnh khẩu, tranh sáp xanh nâu, 4 nền đổi được.
   Canvas 2D, không cần thư viện. Nguồn thử: docs/nhan-su/ban-dong-hanh/. Nạp khi nhân viên bấm vào Góc tĩnh.
   Logic thuần dùng chung cho thao tác thật và ca kiểm Node. */
(function(global){
  'use strict';
  var clamp=function(x,a,b){return Math.max(a,Math.min(b,x));};
  function hatCai(n){return n!==0&&n%18===0;}
  function dichTha(p,v,reduced){var nearest=Math.round(p);return reduced?nearest:clamp(nearest+Math.round(clamp(v*.16,-3,3)),Math.ceil(p-3),Math.floor(p+3));}
  function taoLogic(play){
    var s={man:'dau',dem:0,viTri:0,soTiengDaPhat:0,tatTieng:false},furthest=0,queue=0,started=null,from=0;
    function sound(kind){if(!s.tatTieng&&play(kind)!==false)s.soTiengDaPhat++;}
    return {state:s,open:function(m){s.man=m;s.dem=0;s.viTri=0;s.soTiengDaPhat=0;furthest=0;queue=0;started=null;},close:function(){s.man='dau';},
      move:function(p){var old=Math.floor(s.viTri+1e-7),next=Math.floor(p+1e-7);s.viTri=p;
        if(next>furthest){s.dem+=next-furthest;furthest=next;}
        if(next!==old){var dir=next>old?1:-1;for(var i=old; i!==next;){i+=dir;sound(hatCai(dir>0?i:i+1)?'chuong':'hat');}}},
      tap:function(isButton){if(isButton||s.man==='dau')return false;if(s.man==='mo'){s.dem++;sound('mo');if(s.dem%5===0)sound('chuong');}else queue++;return true;},
      advance:function(time,reduced){if(!queue)return;if(started===null){started=time;from=s.viTri;}while(queue&&(reduced||time-started>=220)){this.move(Math.round(from)+1);from=s.viTri;queue--;started+=220;}if(queue){var t=clamp((time-started)/220,0,1);this.move(from+(Math.round(from)+1-from)*(t*t*(3-2*t)));}else started=null;},
      cancel:function(){queue=0;started=null;},pending:function(){return queue>0;},
      mute:function(){s.tatTieng=!s.tatTieng;return s.tatTieng;}};
  }
  // Bộ đệm mono tạo một lần; nguồn phát riêng cho mỗi chạm cho phép chồng tiếng.
  // Tiếng tự tổng hợp, không chép bản thu. Cao độ và độ tắt theo số đo tiếng mõ, tiếng chuông chùa thật.
  // Mỗi thành phần: tần số Hz, biên độ, hằng số tắt giây, hằng số vào giây.
  var THANH={
    mo:{dai:.6,dinh:.8,tp:[[640,1,.0145,.0005],[1143,.07,.012,.0005],[566,.13,.03,.002],
      [632,.1,.14,.03],[646,.09,.14,.03],[574,.045,.15,.04],[654,.031,.13,.03],[680,.024,.12,.04],[610,.018,.15,.04],[544,.02,.14,.04]]},
    chuong:{dai:9,dinh:.2,tp:[[317.8,.09,8,.004],[318.2,.08,8,.004],[888.9,.2,6,.003],[889.12,.17,6,.003],
      [1644,.42,3.6,.002],[1661,.05,2.2,.002],[2569,.16,.95,.002],[3649,.05,.4,.001],[4824,.012,.2,.001]]},
    hat:{dai:.07,dinh:.28,tp:[[900,1,.012,.0006],[1500,.24,.009,.0006],[640,.2,.016,.001]]}
  };
  function taoAm(ctx,loai){
    var mau=THANH[loai],sr=ctx.sampleRate,buffer=ctx.createBuffer(1,Math.round(sr*mau.dai),sr),out=buffer.getChannelData(0),peak=0,i;
    mau.tp.forEach(function(h,k){
      // Dao động truy hồi: nhanh hơn gọi sin từng mẫu, chuông 9 giây tạo kịp ngay lúc chạm thẻ.
      var w=2*Math.PI*h[0]/sr,pha=k?k*2.399:0,c=2*Math.cos(w),y1=Math.sin(pha-w),y2=Math.sin(pha-2*w),tat=Math.exp(-1/(h[2]*sr)),vao=Math.exp(-1/(h[3]*sr)),e=h[1],a=1;
      for(i=0;i<out.length;i++){var y=c*y1-y2;y2=y1;y1=y;out[i]+=y*e*(1-a);e*=tat;a*=vao;}
    });
    var duoi=Math.min(.6,mau.dai*.25)*sr;
    for(i=0;i<out.length;i++){out[i]*=Math.min(1,(out.length-1-i)/duoi);peak=Math.max(peak,Math.abs(out[i]));}
    for(i=0;i<out.length;i++)out[i]*=mau.dinh/peak;
    return buffer;
  }
  function dangGo(age,reduced){var p=age<0||age>=320?0:age<=60?age/60:1-(age-60)/260;p=reduced?0:p;return {p:p,closed:age>=0&&age<260};}
  // Mốc trên từng ảnh (tỉ lệ 0 tới 1): x, y là điểm neo; rong là bề ngang chuẩn so với bề ngang ảnh.
  var HINH={'ca-nghi':{x:.5,y:1,rong:1},'ca-go':{x:.5,y:1,rong:1},chay:{x:.937,y:.059,rong:.992},
    'hat-sang':{x:.5,y:.5,rong:.985},'hat-dam':{x:.5,y:.5,rong:.985},'cai-mo':{x:.5,y:.511,rong:.958},'cai-nham':{x:.5,y:.511,rong:.958}};
  var CHAM={x:.36,y:.055},CHAY=2.363;
  // Ba kiểu lần chuỗi. Mọi số là tỉ lệ theo bề ngang màn: cỡ hạt, cỡ hạt cái, quãng kéo tay cho một hạt.
  var KIEU={
    doc:{ten:'Dây dọc',hat:.17,to:1.35,cai:.3,keo:.21,hien:8},
    vong:{ten:'Vòng tròn',hat:.105,to:1.3,cai:.22,keo:.16,hien:9},
    vat:{ten:'Vắt tay',hat:.13,to:1.35,cai:.27,keo:.17,hien:9}
  };
  // Vị trí hạt n trên dây: hai bên hạt cái dãn thêm NOI nấc cho sen, tua và gương mặt.
  var NOI=.45;
  function trenDay(x){function f(n){return n+NOI*(Math.floor(n/18)+Math.floor((n-1)/18));}var a=Math.floor(x);return f(a)+(f(a+1)-f(a))*(x-a);}
  // Quãng ngón tay đi, đổi ra số hạt. Vòng tròn: xoay quanh tâm, đúng một vòng là 18 hạt, thuận kim đồng hồ là tiến.
  // Gần tâm thì chặn bán kính nhỏ nhất để chuỗi không quay giật.
  // Đầu cử chỉ: đặt tay trong lòng vòng, hoặc vuốt hướng vào hay ra khỏi tâm, thì hiểu là vuốt dọc.
  function laXoay(x,y,dx,dy,w,h){var r=Math.min(w*.37,h*.27),rx=x-w/2,ry=y-h*.44,xa=Math.hypot(rx,ry);return xa>r*.6&&Math.abs(rx*dy-ry*dx)>.6*Math.abs(rx*dx+ry*dy);}
  function quangKeo(ten,x,y,dx,dy,w,h,doc){
    if(ten!=='vong'||doc)return dy/(w*KIEU[ten].keo);
    var r=Math.min(w*.37,h*.27),rx=x-w/2,ry=y-h*.44,xa=Math.max(Math.hypot(rx,ry),r*.6);
    return (rx*dy-ry*dx)/(xa*xa)*18/(2*Math.PI);
  }
  // Điểm đặt hạt cách hạt đang lần d nấc (d dương là hạt đã lần qua).
  function viTriHat(ten,d,w,h){
    if(ten==='doc'){var dy=d*w*.21+Math.sign(d)*Math.min(1,Math.abs(d))*w*.045;return [w/2+Math.sin(dy/w*1.9)*w*.05,h*.47+dy];}
    if(ten==='vong'){var a=d*2*Math.PI/(18+2*NOI),r=Math.min(w*.37,h*.27);return [w/2-Math.sin(a)*r,h*.44+Math.cos(a)*r];}
    // Dây võng: đáy là hạt đang lần, hai đầu đi lên khỏi màn.
    var t=d*.155,x=-Math.sign(t)*.43*(1-Math.exp(-Math.abs(t)*2.6)),len=Math.abs(t);
    return [w/2+x*w,h*.61-(len*len/(len+.42))*w*1.25];
  }
  // Các bộ tiếng gõ mõ (anh Việt duyệt 30/12/2026). Tệp ở am_thanh/go_mo/, tạo bằng docs/nhan-su/ban-dong-hanh/tao_tieng_mo.py.
  // cat: [bắt đầu, dài] của từng tiếng tính từ tiếng đầu trong tệp; cham: thứ tự tiếng theo lần chạm; ngan: tiếng của chạm thứ 5;
  // nenDai: độ dài một vòng nhạc nền; buoc: lưới nhịp để kéo tiếng về đúng nhịp; chem: tiếng chêm giữa hai chạm.
  var BO_TIENG={
    go:{ten:'Mõ gỗ',goi:'Tiếng mõ và chuông chùa'},
    techno:{ten:'Techno theo tay',goi:'Gõ nhanh thì nhạc nhanh theo',cat:[[0,1.3],[1.42,1.3],[2.84,1.3],[4.26,1.3],[5.68,2.4],[8.2,2.4],[10.72,.25]],cham:[0,1,2,1,3],ngan:[4,5],chem:6},
    nhip:{ten:'Techno nhịp nền',goi:'Nhạc tự chạy, gõ luôn đúng nhịp',cat:[[0,1.8],[1.92,1.8],[3.84,1.8],[5.76,1.8],[7.68,3]],cham:[1,0,2,3,0],ngan:[4],nenDai:7.619048,buoc:60/126/4},
    lofi:{ten:'Lofi',goi:'Nhạc chậm, thư giãn',cat:[[0,2],[2.12,2],[4.24,2],[6.36,2],[8.48,4.5]],cham:[1,0,2,3,0],ngan:[4],nenDai:12.631587},
    handpan:{ten:'Handpan',goi:'Trống ngân, mỗi chạm một nốt',cat:[[0,2.8],[2.92,2.8],[5.84,2.8],[8.76,2.8],[11.68,2.8],[14.6,2.8],[17.52,2.8],[20.44,2.8],[23.36,4]],cham:[0,1,2,3,4,5,1,6,2,4,1,3,5,7,0,2,1,6,4,0],ngan:[8]},
    satie:{ten:'Piano Satie',goi:'Piano cổ điển, rất chậm',cat:[[0,.6],[.72,6]],cham:[0],ngan:[1],nenDai:63.091043}
  };
  // Giấy phép CC BY của bản piano buộc ghi tên tác giả và chỗ đã sửa: không bỏ dòng này khi còn tiếng satie.
  var GHI_CONG='Piano Satie: Gymnopédie No 1 của Erik Satie, bản Kevin MacLeod (incompetech.com), giấy phép CC BY 3.0 (creativecommons.org/licenses/by/3.0), đã cắt ngắn.';
  function boHopLe(k){return Object.prototype.hasOwnProperty.call(BO_TIENG,k)?k:'go';}
  // Tiếng nào của bộ vang lên. lan: lần chạm thứ mấy, đếm từ 1.
  function chonTieng(bo,loai,lan){return loai==='chuong'?bo.ngan[(Math.floor(lan/5)-1+bo.ngan.length)%bo.ngan.length]:bo.cham[(lan-1)%bo.cham.length];}
  // Mốc nhịp để phát: vừa trễ dưới 30 ms thì phát ngay, còn lại đợi mốc kế. Hai chạm không trùng một mốc, nhưng không dồn quá hai mốc.
  function mocNhip(luc,goc,buoc,mocCu){
    var n=Math.max(0,Math.ceil((luc-.03-goc)/buoc)),t=goc+n*buoc;
    if(mocCu!==null&&t<mocCu+buoc/2){t=mocCu+buoc;if(t-luc>2*buoc)return null;}
    return Math.max(luc,t);
  }
  // Tiếng đầu tiên trong tệp bắt đầu ở giây nào. Mỗi máy giải nén MP3 đệm một kiểu nên phải dò, không ghi cứng.
  function dauTieng(buffer){
    var a=buffer.getChannelData(0),n=Math.min(a.length,Math.round(buffer.sampleRate*.5)),dinh=0,i;
    for(i=0;i<n;i++)dinh=Math.max(dinh,Math.abs(a[i]));
    for(i=0;i<n;i++)if(Math.abs(a[i])>dinh*.12)return Math.max(0,i/buffer.sampleRate-.002);
    return 0;
  }
  var apiExport={BO_TIENG:BO_TIENG,GHI_CONG:GHI_CONG,boHopLe:boHopLe,chonTieng:chonTieng,mocNhip:mocNhip,dauTieng:dauTieng,KIEU:KIEU,HINH:HINH,viTriHat:viTriHat,trenDay:trenDay,laXoay:laXoay,quangKeo:quangKeo,dangGo:dangGo,taoAm:taoAm,taoLogic:taoLogic,dichTha:dichTha,hatCai:hatCai};global.TOAN_MAN=apiExport;
  if(typeof module!=='undefined')module.exports=apiExport;

/* ---- Nền đổi được (nen-tinh-tam.js) ---- */
/* Nền cho màn Lần chuỗi và Gõ mõ, dùng chung cho bản thử và app.
   NEN_TINH_TAM.gan(man, {duong, hang}): man là khung toàn màn hình, hang là hàng nút trên cùng, duong là thư mục ảnh.
   Nền tĩnh, chỉ mờ dần khi đổi. */
(function(global){
  'use strict';
  var KHOA='vgb_nen_tinh_tam';
  // Nền trơn là giấy trắng ngà, không tải ảnh.
  var NEN={
    suoi:{ten:'Dòng suối'},
    thac:{ten:'Thác nước'},
    chua:{ten:'Trong chùa'},
    sen:{ten:'Ao sen'},
    tron:{ten:'Nền trơn'}
  };
  var MAC_DINH='suoi';
  function hopLe(k){return Object.prototype.hasOwnProperty.call(NEN,k)?k:MAC_DINH;}
  function doc(){try{return hopLe(localStorage.getItem(KHOA));}catch(e){return MAC_DINH;}}
  function nho(k){try{localStorage.setItem(KHOA,k);}catch(e){}}
  var CSS='.ntt-lop{position:absolute;inset:0;overflow:hidden;pointer-events:none;z-index:0}.ntt-lop img{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;opacity:0;transition:opacity .6s}.ntt-lop img.ro{opacity:1}'+
    '@media(prefers-reduced-motion:reduce){.ntt-lop img{transition:none}}'+
    '.ntt-che{position:absolute;inset:0;z-index:5;background:#3d241466;display:flex;align-items:flex-end;touch-action:none}.ntt-che[hidden]{display:none}.ntt-bang{width:100%;max-width:560px;margin:0 auto;box-sizing:border-box;padding:16px 16px calc(env(safe-area-inset-bottom) + 16px);border-radius:24px 24px 0 0;background:#fff;color:#3d2414}'+
    '.ntt-bang h2{margin:0;font-size:18px;font-weight:700}.ntt-bang p{margin:4px 0 12px;font-size:14px;color:#7a6252}.ntt-o{display:grid;grid-template-columns:repeat(3,1fr);gap:10px}.ntt-bang button{font:inherit;color:inherit;cursor:pointer}'+
    '.ntt-o button{padding:0 0 6px;border:0;background:none;font-size:14px;min-height:44px}.ntt-o button[aria-pressed=true]{font-weight:700}.ntt-o button[aria-pressed=true] span{box-shadow:0 0 0 2px #fff,0 0 0 5px #0a35f5}.ntt-o span{display:block;height:80px;margin-bottom:8px;border-radius:14px;background:#faf7f0 center/cover;border:1px solid #e6dfd2}'+
    '.ntt-xong{display:block;width:100%;min-height:48px;margin-top:14px;border:0;border-radius:24px;background:#0a35f5;color:#fff!important;font-size:16px!important;font-weight:700}';

  function gan(man,o){
    var tl=man.ownerDocument,duong=o.duong,dang=null,luot=0;
    function tao(the,lop,cha){var e=tl.createElement(the);if(lop)e.className=lop;if(cha)cha.appendChild(e);return e;}
    if(!tl.getElementById('ntt-css')){var kieu=tl.createElement('style');kieu.id='ntt-css';kieu.textContent=CSS;tl.head.appendChild(kieu);}
    function url(k,nho){return (global.HINH_NEN_TINH_TAM||{})[k+(nho?'-nho':'')]||duong+k+(nho?'-nho':'')+'.webp';}
    var lop=tao('div','ntt-lop');lop.setAttribute('aria-hidden','true');man.insertBefore(lop,man.firstChild);
    var nut=tao('button');nut.type='button';nut.textContent='Đổi nền';nut.setAttribute('aria-haspopup','dialog');o.hang.insertBefore(nut,o.hang.lastElementChild);
    var che=tao('div','ntt-che',man);che.hidden=true;
    var bang=tao('div','ntt-bang',che);bang.setAttribute('role','dialog');bang.setAttribute('aria-label','Đổi nền');
    tao('h2','',bang).textContent='Đổi nền';var loi=tao('p','',bang),o3=tao('div','ntt-o',bang);
    var CAU='Chạm để xem ngay. Máy nhớ nền bạn chọn.';
    Object.keys(NEN).forEach(function(k){var b=tao('button','',o3);b.type='button';b.dataset.nen=k;var a=tao('span','',b);if(k!=='tron')a.dataset.anh=k;b.appendChild(tl.createTextNode(NEN[k].ten));b.onclick=function(){doi(k,true);};});
    var xong=tao('button','ntt-xong',bang);xong.type='button';xong.textContent='Xong';
    function chip(){Array.from(o3.children).forEach(function(b){b.setAttribute('aria-pressed',String(b.dataset.nen===dang));});}
    // Ảnh mới tải xong mới thay ảnh cũ. Tải hỏng thì giữ nền đang có và nói rõ; lựa chọn muộn bị lựa chọn sau bỏ qua.
    function doi(k,doNguoi){
      k=hopLe(k);var so=++luot;loi.textContent=k==='tron'||k===dang?CAU:'Đang tải nền '+NEN[k].ten+'...';
      function thay(anh){if(so!==luot)return;dang=k;if(doNguoi)nho(k);loi.textContent=CAU;var cu=Array.from(lop.querySelectorAll('img'));if(anh){lop.appendChild(anh);void anh.offsetWidth;anh.className='ro';}
        cu.forEach(function(c){if(!anh)c.className='';setTimeout(function(){c.remove();},700);});man.dataset.nen=k;chip();}
      if(k===dang){if(doNguoi)nho(k);return;}
      if(k==='tron'){thay(null);return;}
      var a=new Image();a.alt='';a.onload=function(){thay(a);};a.onerror=function(){if(so===luot)loi.textContent='Chưa tải được nền '+NEN[k].ten+'. Kiểm tra mạng rồi chạm lại.';};a.src=url(k);
    }
    function mo(){Array.from(o3.querySelectorAll('[data-anh]')).forEach(function(a){if(!a.style.backgroundImage)a.style.backgroundImage='url("'+url(a.dataset.anh,true)+'")';});if(dang)loi.textContent=CAU;che.hidden=false;chip();(o3.querySelector('[aria-pressed=true]')||xong).focus({preventScroll:true});}
    function dong(){if(che.hidden)return false;che.hidden=true;nut.focus({preventScroll:true});return true;}
    nut.onclick=mo;xong.onclick=dong;che.addEventListener('click',function(e){if(e.target===che)dong();});
    // Chạm trong bảng không được tính là gõ mõ hay lần hạt.
    ['pointerdown','pointermove','pointerup'].forEach(function(t){che.addEventListener(t,function(e){e.stopPropagation();});});
    che.addEventListener('keydown',function(e){e.stopPropagation();if(e.key==='Escape')dong();});
    loi.textContent=CAU;doi(doc(),false);
    return {doi:doi,mo:mo,dong:dong,dangDung:function(){return dang;},go:function(){luot++;lop.remove();nut.remove();che.remove();}};
  }
  var api={NEN:NEN,MAC_DINH:MAC_DINH,hopLe:hopLe,gan:gan};global.NEN_TINH_TAM=api;
  /* không gán module.exports: mô-đun này nằm trong tệp của TOAN_MAN */
})(typeof window!=='undefined'?window:globalThis);


  if(typeof document==='undefined')return;
  var DUONG='/assets/vagabond/images/ban_dong_hanh/toan-man/',DUONG_NEN='/assets/vagabond/images/ban_dong_hanh/nen/',LOGO='/assets/vagabond/web_order/logo-trang.png',CSS="#vgbtt [hidden]{display:none!important}#vgbtt{position:fixed;z-index:100000;font-family:ui-rounded,system-ui,sans-serif;color:#3d2414;inset:0;width:100%;height:100dvh;overflow:hidden;touch-action:none;overscroll-behavior:none;user-select:none;-webkit-user-select:none;-webkit-touch-callout:none;background:linear-gradient(160deg,#faf4e8,#e2f2ee);animation:vgbttvao .4s ease-out}#vgbtt.mo{background:linear-gradient(160deg,#faf4e8,#f6e1e8)}body.vgbtt-choi,html.vgbtt-choi{overflow:hidden;overscroll-behavior:none;touch-action:none}#vgbtt-hinh{position:relative;display:block;width:100%;height:100%;outline:none}#vgbtt .tren{position:absolute;top:0;left:0;right:0;display:flex;justify-content:space-between;padding:calc(env(safe-area-inset-top) + 12px) 16px 0;pointer-events:none}#vgbtt .tren button{pointer-events:auto;border:1px solid #d9d3c5;background:#fffaf0e8;border-radius:24px;min-width:76px;min-height:48px;padding:10px 16px;font-size:14px}#vgbtt-dem{position:absolute;bottom:calc(env(safe-area-inset-bottom) + 20px);left:0;right:0;margin:0;text-align:center;font-size:15px;color:#77695ebf;pointer-events:none}#vgbtt-goi{position:absolute;bottom:calc(env(safe-area-inset-bottom) + 64px);left:0;right:0;text-align:center;font-size:14px;color:#77695e;pointer-events:none}#vgbtt-dem,#vgbtt-goi{left:50%;right:auto;transform:translateX(-50%);width:max-content;max-width:90%;padding:8px 16px;border:1px solid #d9d3c5;border-radius:24px;background:#fffaf0d9;color:#5e5148;font-size:15px}#vgbtt-dem{bottom:calc(env(safe-area-inset-bottom) + 76px)}#vgbtt.mo #vgbtt-dem{bottom:calc(env(safe-area-inset-bottom) + 24px)}#vgbtt-goi{margin:0;bottom:calc(env(safe-area-inset-bottom) + 124px)}#vgbtt.vong:not(.mo) #vgbtt-goi{bottom:auto;top:calc(44% - 20px)}#vgbtt.mo #vgbtt-goi{bottom:calc(env(safe-area-inset-bottom) + 76px)}#vgbtt-chon{position:absolute;left:0;right:0;bottom:calc(env(safe-area-inset-bottom) + 16px);display:flex;justify-content:center;gap:8px;pointer-events:none}#vgbtt-chon button{pointer-events:auto;min-height:46px;padding:10px 15px;border:1px solid #d9d3c5;border-radius:24px;background:#fffaf0e8;font-size:14px}#vgbtt-chon button[aria-pressed=true]{background:#5b7f6b;border-color:#5b7f6b;color:#fff}#vgbtt,#vgbtt.mo{background:#faf7f0;color:#3d2414}#vgbtt .tren button,#vgbtt #vgbtt-dem,#vgbtt #vgbtt-goi{border:0;background:#fff;color:#3d2414}#vgbtt .tren button{font-weight:600}#vgbtt #vgbtt-dem{font-size:18px;font-weight:700;padding:5px 16px;line-height:28px}#vgbtt #vgbtt-chon{left:50%;right:auto;transform:translateX(-50%);gap:0;padding:4px;border-radius:26px;background:#fff}#vgbtt #vgbtt-chon button{border:0;border-radius:22px;background:none;color:#3d2414;white-space:nowrap}#vgbtt #vgbtt-chon button[aria-pressed=true]{background:#0a35f5;color:#fff;font-weight:700}#vgbtt-loi{position:absolute;z-index:6;top:calc(env(safe-area-inset-top) + 84px);left:50%;transform:translateX(-50%);width:max-content;max-width:88%;margin:0;padding:10px 16px;border-radius:16px;background:#fff;color:#8a4636;font-size:14px;line-height:1.5;text-align:center}#vgbtt-logo{position:absolute;left:calc(env(safe-area-inset-left) + 20px);bottom:calc(env(safe-area-inset-bottom) + 76px);width:88px;height:auto;pointer-events:none;filter:brightness(0);opacity:.72}@media(max-height:700px){#vgbtt-logo{width:70px;bottom:calc(env(safe-area-inset-bottom) + 72px)}}#vgbtt.mo #vgbtt-logo{bottom:calc(env(safe-area-inset-bottom) + 25px)}#vgbtt[data-nen]:not([data-nen=tron]) #vgbtt-logo{filter:none;opacity:.92}@keyframes vgbttvao{from{opacity:0;transform:scale(.88)}to{opacity:1;transform:scale(1)}}#vgbtt.mo .tren{gap:6px;padding-left:12px;padding-right:12px}#vgbtt.mo .tren button{min-width:0;padding:10px 9px;white-space:nowrap}#vgbtt .vgbtt-bo{display:grid;grid-template-columns:1fr 1fr;gap:10px}#vgbtt .vgbtt-bo button{min-height:62px;padding:8px 12px;border:1px solid #e6dfd2;border-radius:14px;background:#faf7f0;text-align:left}#vgbtt .vgbtt-bo b{display:block;font-size:15px}#vgbtt .vgbtt-bo span{display:block;margin-top:2px;font-size:13px;line-height:1.35;color:#6b5546}#vgbtt .vgbtt-bo button[aria-pressed=true]{box-shadow:0 0 0 3px #0a35f5}.ntt-bang .vgbtt-cong{margin:12px 0 0;font-size:13px;line-height:1.4;overflow-wrap:anywhere}@media(prefers-reduced-motion:reduce){#vgbtt{animation:none}}\n";
  function PHIEN(){return global.VGB_TT_PHIEN?'?v='+encodeURIComponent(global.VGB_TT_PHIEN):'';}
  var ctx,buffers,master,compressor,hinh={},hinhNap=null;
  function unlock(){
    try{
      if(!ctx){var A=global.AudioContext||global.webkitAudioContext;if(!A)return false;ctx=new A();
        compressor=ctx.createDynamicsCompressor();compressor.threshold.value=-5;compressor.knee.value=6;compressor.ratio.value=4;compressor.attack.value=.002;compressor.release.value=.12;
        master=ctx.createGain();master.gain.value=.8;master.connect(compressor);compressor.connect(ctx.destination);
        buffers={mo:taoAm(ctx,'mo'),hat:taoAm(ctx,'hat'),chuong:taoAm(ctx,'chuong')};
      }
      ctx.resume().catch(function(){});
      var silent=ctx.createBufferSource();silent.buffer=ctx.createBuffer(1,1,ctx.sampleRate);silent.connect(master);silent.start();silent.onended=function(){silent.disconnect();};
      return true;
    }catch(e){return false;}
  }
  function phatGoc(kind){if(!ctx||!buffers||ctx.state!=='running')return false;var source=ctx.createBufferSource();source.buffer=buffers[kind];source.playbackRate.value=kind==='mo'?1+(Math.random()-.5)*.012:1;source.connect(master);source.start();source.onended=function(){source.disconnect();};return true;}
  // Bộ tiếng đang dùng cho màn Gõ mõ. Chưa tải xong hoặc tải hỏng thì vẫn gõ bằng tiếng đang có.
  var DUONG_TIENG='/assets/vagabond/am_thanh/go_mo/',KHOA_TIENG='vgb_tieng_mo',khoTieng={},boDung=null,nenChay=null,luotGo=0,chamCu=0,mocCu=null;
  function docTieng(){try{return boHopLe(global.localStorage.getItem(KHOA_TIENG));}catch(e){return 'go';}}
  function nhoTieng(k){try{global.localStorage.setItem(KHOA_TIENG,k);}catch(e){}}
  function taiTep(ten){return fetch(DUONG_TIENG+ten+'.mp3'+PHIEN()).then(function(r){if(!r.ok)throw Error('Không tải được tiếng');return r.arrayBuffer();}).then(function(b){return new Promise(function(ok,loi){var p=ctx.decodeAudioData(b,ok,loi);if(p&&p.catch)p.catch(loi);});}).then(function(b){return {dem:b,dau:dauTieng(b)};});}
  function napTieng(k){
    if(k==='go')return Promise.resolve(null);
    if(!ctx)return Promise.reject(Error('Chưa mở được âm thanh'));
    if(!khoTieng[k])khoTieng[k]=Promise.all([taiTep(k),BO_TIENG[k].nenDai?taiTep(k+'-nen'):null]).then(function(t){return {bo:BO_TIENG[k],tieng:t[0],nen:t[1]};}).catch(function(e){delete khoTieng[k];throw e;});
    return khoTieng[k];
  }
  function phatDoan(so,luc){var c=boDung.bo.cat[so],n=ctx.createBufferSource();n.buffer=boDung.tieng.dem;n.connect(master);n.start(luc,boDung.tieng.dau+c[0],c[1]);n.onended=function(){n.disconnect();};}
  function tatNen(){if(!nenChay)return;var c=nenChay;nenChay=null;mocCu=null;try{c.to.gain.cancelScheduledValues(ctx.currentTime);c.to.gain.setValueAtTime(1,ctx.currentTime);c.to.gain.linearRampToValueAtTime(0,ctx.currentTime+.25);c.nguon.stop(ctx.currentTime+.3);}catch(e){}c.nguon.onended=function(){c.nguon.disconnect();c.to.disconnect();};}
  function batNen(){
    if(document.hidden||nenChay||!boDung||!boDung.nen||ctx.state!=='running')return;
    var n=ctx.createBufferSource(),to=ctx.createGain(),luc=ctx.currentTime+.02,dau=boDung.nen.dau;
    n.buffer=boDung.nen.dem;n.loop=true;n.loopStart=dau+.4;n.loopEnd=dau+.4+boDung.bo.nenDai;n.connect(to);to.connect(master);n.start(luc,dau);
    nenChay={nguon:n,to:to,goc:luc};mocCu=null;
  }
  function dungBo(b){tatNen();boDung=b;luotGo=0;chamCu=0;mocCu=null;}
  function play(kind){
    if(!boDung||(kind!=='mo'&&kind!=='chuong'))return phatGoc(kind);
    if(!ctx||ctx.state!=='running')return false;
    var bo=boDung.bo,luc=ctx.currentTime;batNen();
    if(kind==='mo'){
      luotGo++;
      if(bo.buoc&&nenChay){var m=mocNhip(luc,nenChay.goc,bo.buoc,mocCu);if(m===null)return true;mocCu=m;luc=m;}
      if(bo.chem!==undefined){var cach=luc-chamCu;if(chamCu&&cach>.2&&cach<.9)phatDoan(bo.chem,luc+cach/2);chamCu=luc;}
    }else if(bo.buoc&&mocCu!==null)luc=Math.max(luc,mocCu);
    phatDoan(chonTieng(bo,kind,luotGo),luc);return true;
  }
  // Nút Đổi tiếng và bảng chọn trên màn Gõ mõ, cùng kiểu với bảng Đổi nền.
  function ganTieng(man,hang){
    var dang='go',luot=0,CAU='Chạm để nghe thử. Máy nhớ tiếng bạn chọn.';
    function tao(the,lop,cha){var e=document.createElement(the);if(lop)e.className=lop;if(cha)cha.appendChild(e);return e;}
    var nut=tao('button');nut.type='button';nut.textContent='Đổi tiếng';nut.setAttribute('aria-haspopup','dialog');hang.insertBefore(nut,hang.lastElementChild);
    var che=tao('div','ntt-che',man);che.hidden=true;
    var bang=tao('div','ntt-bang',che);bang.setAttribute('role','dialog');bang.setAttribute('aria-label','Đổi tiếng');
    tao('h2','',bang).textContent='Đổi tiếng';var loi=tao('p','',bang),o=tao('div','vgbtt-bo',bang);loi.setAttribute('aria-live','polite');loi.textContent=CAU;
    Object.keys(BO_TIENG).forEach(function(k){var b=tao('button','',o);b.type='button';b.dataset.tieng=k;tao('b','',b).textContent=BO_TIENG[k].ten;tao('span','',b).textContent=BO_TIENG[k].goi;b.onclick=function(){doi(k,true);};});
    tao('p','vgbtt-cong',bang).textContent=GHI_CONG;
    var xong=tao('button','ntt-xong',bang);xong.type='button';xong.textContent='Xong';
    function chip(){Array.from(o.children).forEach(function(b){b.setAttribute('aria-pressed',String(b.dataset.tieng===dang));});}
    function doi(k,doNguoi){
      k=boHopLe(k);var so=++luot;if(doNguoi)unlock();
      loi.textContent=k==='go'||k===dang?CAU:'Đang tải tiếng '+BO_TIENG[k].ten+'...';
      return napTieng(k).then(function(b){
        if(so!==luot)return;
        if(k!==dang||doNguoi)dungBo(b);dang=k;chip();loi.textContent=doNguoi&&tatTieng?'Đang tắt tiếng. Đóng bảng rồi bấm Tiếng tắt để nghe lại.':CAU;
        if(doNguoi){nhoTieng(k);if(!tatTieng&&!document.hidden)play('mo');luotGo=0;}
      }).catch(function(){if(so===luot)loi.textContent='Chưa tải được tiếng '+BO_TIENG[k].ten+'. Kiểm tra mạng rồi chạm lại.';});
    }
    function mo(){che.hidden=false;chip();(o.querySelector('[aria-pressed=true]')||xong).focus({preventScroll:true});}
    function dong(){if(che.hidden)return;che.hidden=true;nut.focus({preventScroll:true});}
    nut.onclick=mo;xong.onclick=dong;che.addEventListener('click',function(e){if(e.target===che)dong();});
    ['pointerdown','pointermove','pointerup'].forEach(function(t){che.addEventListener(t,function(e){e.stopPropagation();});});
    che.addEventListener('keydown',function(e){e.stopPropagation();if(e.key==='Escape')dong();});
    chip();doi(docTieng(),false);
    return {doi:doi,mo:mo,dong:dong,dangDung:function(){return dang;},go:function(){luot++;dungBo(null);nut.remove();che.remove();}};
  }
  // Nạp hình một lần cho cả phiên. Lỗi mạng thì cho nạp lại lần sau.
  function napHinh(){
    if(hinhNap)return hinhNap;
    hinhNap=Promise.all(Object.keys(HINH).map(function(ten){return new Promise(function(ok,loi){var a=new Image();a.onload=function(){hinh[ten]=a;ok();};a.onerror=function(){loi(Error('Không tải được hình. Kiểm tra mạng rồi mở lại.'));};a.src=DUONG+ten+'.webp'+PHIEN();});})).catch(function(e){hinhNap=null;throw e;});
    return hinhNap;
  }
  // Nhớ kiểu chuỗi đã chọn trên điện thoại này. Máy chặn bộ nhớ hoặc giá trị lạ thì về Vòng tròn.
  function docKieu(){try{var k=global.localStorage.getItem('vgb_kieu_chuoi');return Object.prototype.hasOwnProperty.call(KIEU,k)?k:'vong';}catch(e){return 'vong';}}
  function nhoKieu(ten){try{global.localStorage.setItem('vgb_kieu_chuoi',ten);}catch(e){}}
  var tatTieng=false;
  function mo(loai,sauKhiDong){
    if(document.getElementById('vgbtt')||(loai!=='mo'&&loai!=='chuoi'))return null;
    var logic=taoLogic(play),s=logic.state;
    var reduced=global.matchMedia?global.matchMedia('(prefers-reduced-motion: reduce)'):{matches:false};
    var kieu=docKieu(),nhanCu=document.activeElement;
    if(!document.getElementById('vgbtt-css')){var st=document.createElement('style');st.id='vgbtt-css';st.textContent=CSS;document.head.appendChild(st);}
    var san=document.createElement('section');san.id='vgbtt';san.setAttribute('role','dialog');san.setAttribute('aria-modal','true');san.setAttribute('aria-label','Góc tĩnh');
    if(loai==='mo')san.className='mo';
    san.innerHTML='<canvas id="vgbtt-hinh" tabindex="0" aria-label="Vuốt hoặc chạm để tịnh tâm"></canvas><img id="vgbtt-logo" alt="The Vagabond Pâtisserie" draggable="false" src="'+LOGO+PHIEN()+'"><div class="tren"><button id="vgbtt-dong" type="button">Đóng</button><button id="vgbtt-tieng" type="button" aria-pressed="'+tatTieng+'">'+(tatTieng?'Tiếng tắt':'Tiếng bật')+'</button></div><p id="vgbtt-goi"></p><p id="vgbtt-dem" aria-live="polite">0 hạt</p><div id="vgbtt-chon" role="group" aria-label="Kiểu chuỗi"></div><p id="vgbtt-loi" role="alert" hidden></p>';
    document.body.appendChild(san);
    document.body.classList.add('vgbtt-choi');document.documentElement.classList.add('vgbtt-choi');
    // Logo tiệm ở góc để ảnh chụp màn hình còn nhận ra là của Vagabond. Tải hỏng thì bỏ, không để ô ảnh vỡ.
    var logoEl=document.getElementById('vgbtt-logo');if(logoEl)logoEl.onerror=function(){logoEl.remove();};
    var $=function(id){return document.getElementById(id);},canvas=$('vgbtt-hinh'),counter=$('vgbtt-dem'),hint=$('vgbtt-goi'),chon=$('vgbtt-chon'),loiEl=$('vgbtt-loi');
    var but=canvas.getContext('2d'),width=390,height=700,drag=null,target=0,velocity=0,hitAt=-9999,crossAt=-9999,rungs=[],raf=0,last=0,daDong=false;
    if(loai==='mo')chon.hidden=true;
    var nenMap={};['suoi','thac','chua','sen'].forEach(function(k){nenMap[k]=DUONG_NEN+k+'.webp'+PHIEN();nenMap[k+'-nho']=DUONG_NEN+k+'-nho.webp'+PHIEN();});global.HINH_NEN_TINH_TAM=nenMap;
    var tiengTT=null,nenTT=global.NEN_TINH_TAM?global.NEN_TINH_TAM.gan(san,{duong:DUONG_NEN,hang:san.querySelector('.tren')}):null;
    apiExport.trangThai=function(){return {man:s.man,dem:s.dem,viTri:s.viTri,soTiengDaPhat:s.soTiengDaPhat,tatTieng:s.tatTieng,kieu:kieu};};
    function ve(b,ten,x,y,rong,xoay,doc){var h=HINH[ten],anh=hinh[ten],w=rong/h.rong,c=w*anh.naturalHeight/anh.naturalWidth;b.save();b.translate(x,y);if(xoay)b.rotate(xoay);if(doc)b.scale(1+(1-doc)*.5,doc);b.drawImage(anh,-w*h.x,-c*h.y,w,c);b.restore();}
    function daiMau(b,diem,day){b.beginPath();diem.forEach(function(p,i){b[i?'lineTo':'moveTo'](p[0],p[1]);});b.lineCap=b.lineJoin='round';b.strokeStyle='#c99a3f';b.lineWidth=day;b.stroke();b.strokeStyle='#f3cf74';b.lineWidth=day*.5;b.stroke();}
    function veChuoi(b,w,h,p,ten,time){
      var k=KIEU[ten],ds=[],diem=[],i,nua=k.hien,n0=Math.round(p),nay=time-crossAt;
      if(ten==='vong'){for(i=0;i<=76;i++)diem.push(viTriHat(ten,i/4,w,h));}else for(i=-nua*4;i<=nua*4;i++)diem.push(viTriHat(ten,i/4,w,h));
      daiMau(b,diem,Math.max(2,w*.011));
      for(i=n0-nua;i<=n0+nua;i++)if(ten!=='vong'||i>n0-nua)ds.push({n:i,d:trenDay(p)-trenDay(i),g:p-i});
      ds.sort(function(a,c){return Math.abs(c.d)-Math.abs(a.d);});
      ds.filter(function(v){return v.n%18;}).concat(ds.filter(function(v){return !(v.n%18);})).forEach(function(v){
        var gan=Math.max(0,1-Math.abs(v.g)),q=viTriHat(ten,v.d,w,h),to=w*k.hat*(1+(k.to-1)*gan);
        if(gan&&!reduced.matches)to*=1+Math.sin(clamp(nay/180,0,1)*Math.PI)*.06*gan;
        if(v.n%18)ve(b,Math.abs(v.n%2)?'hat-dam':'hat-sang',q[0],q[1],to);
        else ve(b,v.n&&gan>.4&&nay<1400?'cai-nham':'cai-mo',q[0],q[1],w*k.cai);
      });
      if(ten!=='vong')[[0,96,20],[h,h-176,h-112]].forEach(function(m){var g=b.createLinearGradient(0,m[2],0,m[1]);g.addColorStop(0,'#000');g.addColorStop(1,'#0000');b.save();b.globalCompositeOperation='destination-out';b.fillStyle=g;b.fillRect(0,Math.min(m[0],m[1]),w,Math.abs(m[1]-m[0]));b.restore();});
    }
    function veMo(b,w,h,time){
      var tuoi=time-hitAt,g=dangGo(tuoi,reduced.matches),rong=Math.min(w*.9,h*.62),x=w/2,day=Math.min(h*.53+rong*.4,h-110),c=hinh['ca-nghi'],cao=rong*c.naturalHeight/c.naturalWidth;
      var cx=x+rong*(CHAM.x-.5),cy=day-cao*(1-CHAM.y);
      rungs=rungs.filter(function(t){return time-t<760;});
      if(!reduced.matches)rungs.forEach(function(t){var q=(time-t)/760;if(q<0)return;b.beginPath();b.arc(cx,cy,rong*(.06+q*.42),0,7);b.globalAlpha=(1-q)*.75;b.strokeStyle='#f0c057';b.lineWidth=rong*.016*(1-q*.5);b.stroke();b.globalAlpha=1;});
      ve(b,g.closed?'ca-go':'ca-nghi',x,day,rong,0,1-.045*g.p);
      var dai=rong*.38,goc=-.5*g.p,cuoi=CHAY-.5,tx=cx-Math.cos(cuoi)*dai,ty=cy-dai*.2-Math.sin(cuoi)*dai;
      ve(b,'chay',tx,ty,dai,goc);
    }
    function resize(){var r=Math.min(global.devicePixelRatio||1,3);width=san.clientWidth||innerWidth;height=san.clientHeight||innerHeight;canvas.width=Math.round(width*r);canvas.height=Math.round(height*r);but.setTransform(r,0,0,r,0,0);but.imageSmoothingQuality='high';drag=null;draw(performance.now());}
    function draw(time){if(daDong||!hinh['ca-nghi'])return;but.clearRect(0,0,width,height);if(s.man==='mo')veMo(but,width,height,time);else veChuoi(but,width,height,s.viTri,kieu,time);}
    function updateCount(){counter.textContent=s.dem+(s.man==='mo'?' tiếng':' hạt');}
    function moved(p){var before=Math.floor(s.viTri+1e-7);logic.move(p);if(Math.floor(p+1e-7)!==before){crossAt=performance.now();if(navigator.vibrate)navigator.vibrate(7);}updateCount();}
    function action(button){if(!logic.tap(button))return;hint.hidden=true;updateCount();if(navigator.vibrate)navigator.vibrate(10);if(s.man==='mo'){hitAt=performance.now();for(var j=0;j<3;j++)rungs.push(hitAt+50+j*70);}else{target=s.viTri;velocity=0;}wake();}
    function frame(time){raf=0;if(daDong||document.hidden)return;var dt=Math.min((time-last)/1000||.016,.032);last=time;
      if(logic.pending()){var cu=Math.floor(s.viTri+1e-7);logic.advance(time,reduced.matches);if(Math.floor(s.viTri+1e-7)!==cu)crossAt=time;target=s.viTri;updateCount();}else if(!drag&&Math.abs(target-s.viTri)>.0001){if(reduced.matches){moved(target);velocity=0;}else{velocity+=(target-s.viTri)*100*dt;velocity*=Math.exp(-20*dt);var next=s.viTri+velocity*dt;if(Math.abs(target-next)<.001&&Math.abs(velocity)<.03){next=target;velocity=0;}moved(next);}}
      draw(time);
      if(drag||logic.pending()||Math.abs(target-s.viTri)>.0001||time-crossAt<1500||time-hitAt<1000)raf=requestAnimationFrame(frame);
    }
    function wake(){if(!raf&&!daDong){last=performance.now();raf=requestAnimationFrame(frame);}}
    function doiKieu(ten){kieu=ten;san.classList.toggle('vong',ten==='vong');hint.textContent=ten==='vong'?'Đưa ngón tay xoay chuỗi':'Vuốt xuống để lần hạt';logic.cancel();target=Math.round(s.viTri);if(s.viTri!==target)moved(target);velocity=0;drag=null;Array.from(chon.children).forEach(function(b){b.setAttribute('aria-pressed',String(b.dataset.kieu===ten));});draw(performance.now());wake();}
    Object.keys(KIEU).forEach(function(ten){var b=document.createElement('button');b.type='button';b.dataset.kieu=ten;b.textContent=KIEU[ten].ten;b.onclick=function(){nhoKieu(ten);doiKieu(ten);};chon.appendChild(b);});
    function isButton(e){return !!e.target.closest('button');}
    function dong(){
      if(daDong)return;daDong=true;logic.close();drag=null;cancelAnimationFrame(raf);raf=0;
      global.removeEventListener('resize',onResize);document.removeEventListener('visibilitychange',resume);global.removeEventListener('pageshow',resume);
      if(nenTT)nenTT.go();
      if(tiengTT)tiengTT.go();
      san.remove();document.body.classList.remove('vgbtt-choi');document.documentElement.classList.remove('vgbtt-choi');
      if(nhanCu&&nhanCu.focus)try{nhanCu.focus({preventScroll:true});}catch(e){}
      if(sauKhiDong)sauKhiDong();
    }
    $('vgbtt-dong').onclick=dong;
    $('vgbtt-tieng').onclick=function(){unlock();tatTieng=logic.mute();if(master)master.gain.value=tatTieng?0:.8;this.textContent=tatTieng?'Tiếng tắt':'Tiếng bật';this.setAttribute('aria-pressed',String(tatTieng));};
    san.addEventListener('pointerdown',function(e){if(isButton(e)||e.button>0)return;e.preventDefault();if(ctx&&ctx.state!=='running')ctx.resume().catch(function(){});if(s.man==='mo'){action(false);return;}if(drag)return;san.setPointerCapture(e.pointerId);drag={id:e.pointerId,x0:e.clientX,y0:e.clientY,x:e.clientX,y:e.clientY,p:s.viTri,t:e.timeStamp,v:0,moved:false};velocity=0;wake();});
    san.addEventListener('pointermove',function(e){if(!drag||drag.id!==e.pointerId)return;var dt=e.timeStamp-drag.t;var o=san.getBoundingClientRect();if(!drag.moved){var ex=e.clientX-drag.x0,ey=e.clientY-drag.y0;if(Math.hypot(ex,ey)<=5)return;drag.moved=true;drag.doc=!laXoay(drag.x0-o.left,drag.y0-o.top,ex,ey,width,height);}var q=quangKeo(kieu,(e.clientX+drag.x)/2-o.left,(e.clientY+drag.y)/2-o.top,e.clientX-drag.x,e.clientY-drag.y,width,height,drag.doc);if(dt>0)drag.v=q/(dt/1000);drag.p+=q;drag.x=e.clientX;drag.y=e.clientY;drag.t=e.timeStamp;logic.cancel();hint.hidden=true;moved(drag.p);draw(performance.now());});
    function release(e,cancel){if(!drag||drag.id!==e.pointerId)return;var d=drag;drag=null;if(!cancel&&!d.moved){action(false);return;}target=dichTha(s.viTri,cancel||e.timeStamp-d.t>90?0:d.v,reduced.matches);velocity=0;wake();}
    san.addEventListener('pointerup',function(e){release(e,false);});san.addEventListener('pointercancel',function(e){release(e,true);});san.addEventListener('lostpointercapture',function(e){release(e,true);});
    san.addEventListener('contextmenu',function(e){e.preventDefault();});san.addEventListener('touchmove',function(e){e.preventDefault();},{passive:false});san.addEventListener('gesturestart',function(e){e.preventDefault();});
    san.addEventListener('keydown',function(e){if(e.key==='Escape'){dong();return;}if(isButton(e)||e.repeat)return;if(e.key==='ArrowDown'||e.code==='Space'){e.preventDefault();unlock();action(false);}});
    function onResize(){if(!daDong)resize();}
    function resume(){if(document.hidden){if(ctx&&nenChay)ctx.suspend().catch(function(){});drag=null;target=Math.round(s.viTri);velocity=0;return;}if(ctx&&!daDong)ctx.resume().catch(function(){});wake();}
    global.addEventListener('resize',onResize);document.addEventListener('visibilitychange',resume);global.addEventListener('pageshow',resume);
    if(!unlock()){loiEl.hidden=false;loiEl.textContent='Thiết bị chưa mở được âm thanh. Bạn vẫn có thể lần hạt và gõ.';}
    logic.open(loai);s.tatTieng=tatTieng;
    if(loai==='mo')tiengTT=ganTieng(san,san.querySelector('.tren'));
    hint.textContent=loai==='mo'?'Chạm để gõ':(kieu==='vong'?'Đưa ngón tay xoay chuỗi':'Vuốt xuống để lần hạt');canvas.setAttribute('aria-label',hint.textContent);updateCount();
    napHinh().then(function(){if(daDong)return;resize();if(loai==='chuoi')doiKieu(kieu);canvas.focus({preventScroll:true});}).catch(function(e){loiEl.hidden=false;loiEl.textContent=e.message;});
    return {dong:dong,logic:logic,san:san};
  }
  global.VGB_TINH_TAM={mo:mo,ganTieng:ganTieng,play:play,unlock:unlock};
})(typeof window!=='undefined'?window:globalThis);
