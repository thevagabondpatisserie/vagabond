/* Nền cho màn Lần chuỗi và Gõ mõ, dùng chung cho bản thử và app.
   NEN_TINH_TAM.gan(man, {duong, hang}): man là khung toàn màn hình, hang là hàng nút trên cùng, duong là thư mục ảnh.
   Chuyển động chỉ dùng transform và opacity của CSS, tự dừng khi tắt màn hoặc khi máy đặt giảm chuyển động. */
(function(global){
  'use strict';
  var KHOA='vgb_nen_tinh_tam';
  // hat: kiểu hạt bay, so: số hạt. Nền trơn giữ màu cũ, không tải ảnh.
  var NEN={
    suoi:{ten:'Dòng suối',hat:'la',so:7},
    thac:{ten:'Thác nước',hat:'suong',so:12},
    chua:{ten:'Trong chùa',hat:'khoi',so:6},
    sen:{ten:'Ao sen',hat:'dom',so:12},
    tron:{ten:'Nền trơn'}
  };
  var MAC_DINH='suoi';
  function hopLe(k){return Object.prototype.hasOwnProperty.call(NEN,k)?k:MAC_DINH;}
  function doc(){try{return hopLe(localStorage.getItem(KHOA));}catch(e){return MAC_DINH;}}
  function nho(k){try{localStorage.setItem(KHOA,k);}catch(e){}}
  var CSS='.ntt-lop{position:absolute;inset:0;overflow:hidden;pointer-events:none;z-index:0}.ntt-lop img{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;opacity:0;transition:opacity .6s}.ntt-lop img.ro{opacity:1}'+
    '.ntt-lop i{position:absolute;display:block;opacity:0;will-change:transform,opacity;animation:var(--k) var(--t) linear var(--tre) infinite}'+
    '.ntt-la{width:14px;height:7px;background:#b9d77a;border-radius:1px;--k:ntt-la}.ntt-suong{width:70px;height:70px;border-radius:50%;background:radial-gradient(#fff9,#fff0 70%);--k:ntt-suong}'+
    '.ntt-khoi{width:60px;height:120px;border-radius:50%;background:radial-gradient(#fff8,#fff0 70%);--k:ntt-khoi}.ntt-dom{width:6px;height:6px;border-radius:1px;background:#ffe9a0;box-shadow:0 0 10px 3px #ffd86b99;--k:ntt-dom}'+
    '.ntt-nuoc{width:3px;height:54px;border-radius:2px;background:linear-gradient(#fff0,#fffc,#fff0);--k:ntt-nuoc}@keyframes ntt-nuoc{0%{opacity:0;transform:translateY(0)}20%,75%{opacity:.85}100%{opacity:0;transform:translateY(22vh)}}'+
    '@keyframes ntt-la{0%{opacity:0;transform:translate(0,-30px) rotate(0)}10%,85%{opacity:.9}100%{opacity:0;transform:translate(90px,105vh) rotate(540deg)}}'+
    '@keyframes ntt-suong{0%{opacity:0;transform:translate(0,20px) scale(.7)}40%{opacity:.8}100%{opacity:0;transform:translate(var(--x),-110px) scale(2)}}'+
    '@keyframes ntt-khoi{0%{opacity:0;transform:translateY(0) scale(.6)}30%{opacity:.6}100%{opacity:0;transform:translate(var(--x),-46vh) scale(1.8)}}'+
    '@keyframes ntt-dom{0%,100%{opacity:0;transform:translate(0,0)}50%{opacity:.95;transform:translate(var(--x),-50px)}}'+
    '.ntt-nghi i{animation-play-state:paused}@media(prefers-reduced-motion:reduce){.ntt-lop i{display:none}.ntt-lop img{transition:none}}'+
    '.ntt-che{position:absolute;inset:0;z-index:5;background:#2a211c66;display:flex;align-items:flex-end;touch-action:none}.ntt-che[hidden]{display:none}.ntt-bang{width:100%;max-width:560px;margin:0 auto;box-sizing:border-box;padding:16px 16px calc(env(safe-area-inset-bottom) + 16px);border-radius:26px 26px 0 0;background:#fffaf0;color:#3b2f2a}'+
    '.ntt-bang h2{margin:0;font-size:18px;font-weight:700}.ntt-bang p{margin:4px 0 12px;font-size:14px;color:#77695e}.ntt-o{display:grid;grid-template-columns:repeat(3,1fr);gap:10px}.ntt-bang button{font:inherit;color:inherit;cursor:pointer}'+
    '.ntt-o button{padding:4px 4px 8px;border:2px solid #e3dccd;border-radius:16px;background:#fff;font-size:14px;min-height:44px}.ntt-o button[aria-pressed=true]{border-color:#5b7f6b;background:#e9f2ec;font-weight:700}.ntt-o span{display:block;height:86px;margin-bottom:6px;border-radius:11px;background:linear-gradient(160deg,#faf4e8,#cfe9e2) center/cover}'+
    '.ntt-xong{display:block;width:100%;min-height:48px;margin-top:14px;border:0;border-radius:24px;background:#5b7f6b;color:#fff!important;font-size:16px!important;font-weight:700}';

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
    function hat(k){Array.from(lop.querySelectorAll('i')).forEach(function(e){e.remove();});
      if(k==='thac')for(var m=0;m<9;m++){var v=tao('i','ntt-nuoc',lop);v.style.cssText='left:'+(43+m*1.75)+'%;top:'+(4+m*5%7)+'%;--t:'+(1.5+m%4*.25)+'s;--tre:-'+(m*.37).toFixed(2)+'s';}
      var n=NEN[k];for(var i=0;i<(n.so||0);i++){var e=tao('i','ntt-'+n.hat,lop),r=function(j){var x=Math.sin((i+1)*12.9898+j*78.233)*43758.5453;return x-Math.floor(x);};
      var day={la:-2,suong:58+r(3)*14,khoi:62+r(3)*12,dom:22+r(3)*62}[n.hat],giay={la:13,suong:7,khoi:14,dom:7}[n.hat]*(1+r(1)*.6);
      e.style.cssText='left:'+(n.hat==='la'?r(2)*90-10:r(2)*88+2)+'%;top:'+day+'%;--t:'+giay.toFixed(1)+'s;--tre:-'+(r(4)*giay).toFixed(1)+'s;--x:'+Math.round(r(5)*80-40)+'px';}}
    // Ảnh mới tải xong mới thay ảnh cũ. Tải hỏng thì giữ nền đang có và nói rõ; lựa chọn muộn bị lựa chọn sau bỏ qua.
    function doi(k,doNguoi){
      k=hopLe(k);var so=++luot;loi.textContent=k==='tron'||k===dang?CAU:'Đang tải nền '+NEN[k].ten+'...';
      function thay(anh){if(so!==luot)return;dang=k;if(doNguoi)nho(k);loi.textContent=CAU;var cu=Array.from(lop.querySelectorAll('img'));if(anh){lop.insertBefore(anh,lop.querySelector('i'));void anh.offsetWidth;anh.className='ro';}
        cu.forEach(function(c){if(!anh)c.className='';setTimeout(function(){c.remove();},700);});hat(k);man.dataset.nen=k;chip();}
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
    function nghi(){lop.classList.toggle('ntt-nghi',tl.hidden);}tl.addEventListener('visibilitychange',nghi);nghi();
    loi.textContent=CAU;doi(doc(),false);
    return {doi:doi,mo:mo,dong:dong,dangDung:function(){return dang;},go:function(){luot++;tl.removeEventListener('visibilitychange',nghi);lop.remove();nut.remove();che.remove();}};
  }
  var api={NEN:NEN,MAC_DINH:MAC_DINH,hopLe:hopLe,gan:gan};global.NEN_TINH_TAM=api;
  if(typeof module==='object'&&module.exports)module.exports=api;
})(typeof window!=='undefined'?window:globalThis);
