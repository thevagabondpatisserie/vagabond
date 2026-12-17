/* Nền cho màn Lần chuỗi và Gõ mõ, dùng chung cho bản thử và app.
   NEN_TINH_TAM.gan(man, {duong, hang}): man là khung toàn màn hình, hang là hàng nút trên cùng, duong là thư mục ảnh.
   Nền tĩnh, chỉ mờ dần khi đổi. Khung nhận lớp ntt-toi khi nền tối. */
(function(global){
  'use strict';
  var KHOA='vgb_nen_tinh_tam';
  // toi: nền tối, chữ trên nền chuyển sang trắng. Nền trơn giữ màu cũ, không tải ảnh.
  var NEN={
    suoi:{ten:'Dòng suối'},
    thac:{ten:'Thác nước'},
    chua:{ten:'Trong chùa'},
    sen:{ten:'Ao sen',toi:true},
    tron:{ten:'Nền trơn'}
  };
  var MAC_DINH='suoi';
  function hopLe(k){return Object.prototype.hasOwnProperty.call(NEN,k)?k:MAC_DINH;}
  function doc(){try{return hopLe(localStorage.getItem(KHOA));}catch(e){return MAC_DINH;}}
  function nho(k){try{localStorage.setItem(KHOA,k);}catch(e){}}
  var CSS='.ntt-lop{position:absolute;inset:0;overflow:hidden;pointer-events:none;z-index:0}.ntt-lop img{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;opacity:0;transition:opacity .6s}.ntt-lop img.ro{opacity:1}'+
    '@media(prefers-reduced-motion:reduce){.ntt-lop img{transition:none}}'+
    '.ntt-che{position:absolute;inset:0;z-index:5;background:#1c222633;display:flex;align-items:flex-end;touch-action:none}.ntt-che[hidden]{display:none}.ntt-bang{width:100%;max-width:560px;margin:0 auto;box-sizing:border-box;padding:16px 16px calc(env(safe-area-inset-bottom) + 16px);border-radius:24px 24px 0 0;background:#fbfbf9;color:#2b3033}'+
    '.ntt-bang h2{margin:0;font-size:18px;font-weight:700}.ntt-bang p{margin:4px 0 12px;font-size:14px;color:#6b7276}.ntt-o{display:grid;grid-template-columns:repeat(3,1fr);gap:10px}.ntt-bang button{font:inherit;color:inherit;cursor:pointer}'+
    '.ntt-o button{padding:0 0 6px;border:0;background:none;font-size:14px;min-height:44px}.ntt-o button[aria-pressed=true]{font-weight:700}.ntt-o button[aria-pressed=true] span{box-shadow:0 0 0 2px #fbfbf9,0 0 0 4px #2b3033}.ntt-o span{display:block;height:80px;margin-bottom:8px;border-radius:14px;background:linear-gradient(160deg,#faf4e8,#cfe9e2) center/cover}'+
    '.ntt-xong{display:block;width:100%;min-height:48px;margin-top:14px;border:0;border-radius:24px;background:#2b3033;color:#fff!important;font-size:16px!important;font-weight:700}';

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
        cu.forEach(function(c){if(!anh)c.className='';setTimeout(function(){c.remove();},700);});man.dataset.nen=k;man.classList.toggle('ntt-toi',!!NEN[k].toi);chip();}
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
  if(typeof module==='object'&&module.exports)module.exports=api;
})(typeof window!=='undefined'?window:globalThis);
