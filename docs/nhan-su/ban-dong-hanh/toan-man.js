/* Bản thử độc lập. Logic dùng chung cho thao tác thật và ca kiểm Node. */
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
  function dangGo(age,reduced){var p=age<0||age>=320?0:age<=60?age/60:1-(age-60)/260;p=reduced?0:p;return {p:p,angle:.58*p,bodyY:-.6*p,tailY:-.6*p,closed:age>=0&&age<260};}
  var apiExport={dangGo:dangGo,taoAm:taoAm,taoLogic:taoLogic,dichTha:dichTha,hatCai:hatCai};global.TOAN_MAN=apiExport;
  if(typeof module!=='undefined')module.exports=apiExport;
  if(typeof document==='undefined')return;
  var ctx,buffers,master,compressor;
  function unlock(){
    try{
      if(!ctx){var A=global.AudioContext||global.webkitAudioContext;if(!A)return;ctx=new A();
        compressor=ctx.createDynamicsCompressor();compressor.threshold.value=-5;compressor.knee.value=6;compressor.ratio.value=4;compressor.attack.value=.002;compressor.release.value=.12;
        master=ctx.createGain();master.gain.value=.8;master.connect(compressor);compressor.connect(ctx.destination);
        buffers={mo:taoAm(ctx,'mo'),hat:taoAm(ctx,'hat'),chuong:taoAm(ctx,'chuong')};
      }
      ctx.resume().catch(function(){});
      var silent=ctx.createBufferSource();silent.buffer=ctx.createBuffer(1,1,ctx.sampleRate);silent.connect(master);silent.start();silent.onended=function(){silent.disconnect();};
    }catch(e){document.getElementById('loi').hidden=false;document.getElementById('loi').textContent='Thiết bị chưa mở được âm thanh. Bạn vẫn có thể lần hạt và gõ.';}
  }
  function play(kind){if(!ctx||!buffers||ctx.state!=='running')return false;var source=ctx.createBufferSource();source.buffer=buffers[kind];source.playbackRate.value=kind==='mo'?1+(Math.random()-.5)*.012:1;source.connect(master);source.start();source.onended=function(){source.disconnect();};return true;}
  var logic=taoLogic(play),s=logic.state;
  apiExport.trangThai=function(){return {man:s.man,dem:s.dem,viTri:s.viTri,soTiengDaPhat:s.soTiengDaPhat,tatTieng:s.tatTieng};};
  var reduced=matchMedia('(prefers-reduced-motion: reduce)'),san=document.getElementById('san'),home=document.getElementById('dau'),canvas=document.getElementById('hinh'),counter=document.getElementById('dem'),hint=document.getElementById('goi-y');
  var T=global.THREE,renderer,scene,camera,mo,mallet,openFace,closedFace,chain,slots=[],cord,rings=[],width=390,height=844,spacing=220,drag=null,target=0,velocity=0,hitAt=-9999,crossAt=-9999,raf=0,last=0,originButton;
  var geometry,material,chainFog,moScale=1,moCenter=0;
  function voxels(){
    var cells=new Map();
    function put(x,y,z,c){x=Math.round(x);y=Math.round(y);z=Math.round(z);cells.set(x+','+y+','+z,[x,y,z,c]);}
    function ball(cx,cy,cz,rx,ry,rz,c){for(var x=Math.floor(cx-rx);x<=Math.ceil(cx+rx);x++)for(var y=Math.floor(cy-ry);y<=Math.ceil(cy+ry);y++)for(var z=Math.floor(cz-rz);z<=Math.ceil(cz+rz);z++)if(((x-cx)/rx)**2+((y-cy)/ry)**2+((z-cz)/rz)**2<=1)put(x,y,z,typeof c==='function'?c(x,y,z):c);}
    return {cells:cells,put:put,ball:ball};
  }
  function mesh(v,parent){
    var data=Array.from(v.cells.values()).filter(function(c){return [[1,0,0],[-1,0,0],[0,1,0],[0,-1,0],[0,0,1],[0,0,-1]].some(function(d){return !v.cells.has([c[0]+d[0],c[1]+d[1],c[2]+d[2]].join(','));});}),m=new T.InstancedMesh(geometry,material,data.length),matrix=new T.Matrix4(),color=new T.Color();
    data.forEach(function(c,i){matrix.makeTranslation(c[0],c[1],c[2]);m.setMatrixAt(i,matrix);m.setColorAt(i,color.set(c[3]));});parent.add(m);return m;
  }
  function build(id,pose){return global.TINH_TAM.build(id,{THREE:T,voxels:voxels,mesh:mesh},pose,0,0);}
  function part(g,name){return g.children.find(function(c){return c.userData.part===name;});}
  function masterBead(pose){var g=build('lan-chuoi',pose);g.children.slice().forEach(function(c){if(c.userData.part==='cord'||c.userData.part.indexOf('bead-')===0)g.remove(c);});var wrapper=new T.Group();g.position.y=9.35;wrapper.add(g);return wrapper;}
  function makeBead(dark){var v=voxels(),g=new T.Group();v.ball(0,0,0,10,10,10,function(x,y,z){var shade=(y-x)*.7+z*.3;var c=shade>6?(dark?'#c99769':'#e0b184'):shade<-3?(dark?'#815334':'#a16d42'):(dark?'#a56f4d':'#c8935f');if(Math.abs(Math.sin(y*.38+x*.08+z*.03))>.997)c=dark?'#a1714c':'#c28d59';return c;});v.ball(-3,4,8,1.8,1.8,.7,'#efd0a2');mesh(v,g);return g;}
  function init(){
    if(!T)throw Error('Không tải được three.js. Hãy dùng bản đóng gói khi không có mạng.');
    renderer=new T.WebGLRenderer({canvas:canvas,alpha:true,antialias:false,preserveDrawingBuffer:true});renderer.setPixelRatio(1);renderer.outputColorSpace=T.SRGBColorSpace;
    scene=new T.Scene();chainFog=new T.Fog('#e2f2ee',530,760);camera=new T.OrthographicCamera(-50,50,100,-100,.1,2000);camera.position.set(0,0,500);
    scene.add(new T.AmbientLight(0xffffff,2));var light=new T.DirectionalLight(0xfffaf2,.85);light.position.set(0,120,250);scene.add(light);
    geometry=new T.BoxGeometry(1,1,1);material=new T.MeshLambertMaterial();
    // Thẻ mở đầu được vẽ từ chính hàm dựng đã duyệt, không nạp PNG ngoài.
    document.querySelectorAll('.the').forEach(function(b){var id=b.dataset.man==='mo'?'go-mo':'lan-chuoi',g=build(id,'nghi');if(id==='go-mo'){g.rotation.y=global.TINH_TAM.viewAngle;g.rotation.x=Math.PI/15;}scene.add(g);var bound=global.TINH_TAM.bounds(id),cy=(bound.minY+bound.maxY)/2,span=Math.max((bound.maxY-bound.minY)*1.12,(bound.maxX-bound.minX)*1.4);camera.left=-span*.4;camera.right=span*.4;camera.top=cy+span/2;camera.bottom=cy-span/2;camera.updateProjectionMatrix();renderer.setSize(128,160,false);renderer.render(scene,camera);b.querySelector('canvas').getContext('2d').drawImage(canvas,0,0);scene.remove(g);g.traverse(function(o){if(o.isInstancedMesh)o.dispose();});b.disabled=false;});
    mo=build('go-mo','nghi');scene.add(mo);mallet=part(mo,'mallet');
    mo.rotation.y=global.TINH_TAM.viewAngle;mo.rotation.x=Math.PI/15;
    mo.remove(mallet);var box=new T.Box3().setFromObject(mo);mo.add(mallet);moScale=86/(box.max.x-box.min.x);moCenter=(box.max.x+box.min.x)/2;
    openFace=part(mo,'features');var hit=build('go-mo','go');closedFace=part(hit,'features');mo.add(closedFace);closedFace.position.y=0;
    hit.traverse(function(o){if(o.isInstancedMesh)o.dispose();});
    chain=new T.Group();scene.add(chain);
    var beadA=makeBead(false),beadB=makeBead(true),momOpen=masterBead('nghi'),momClosed=masterBead('lan');
    for(var i=0;i<7;i++){var group=new T.Group(),a=beadA.clone(),b=beadB.clone(),o=momOpen.clone(),c=momClosed.clone();group.add(a,b,o,c);chain.add(group);slots.push({group:group,a:a,b:b,o:o,c:c});}
    var points=[];for(var j=0;j<=120;j++){var yy=(j/120-.5)*500;points.push(new T.Vector3(Math.sin(yy/100)*5,yy,-110));}
    cord=new T.Mesh(new T.TubeGeometry(new T.CatmullRomCurve3(points),120,.65,4,false),new T.MeshLambertMaterial({color:'#f6d27a'}));chain.add(cord);
    for(var k=0;k<12;k++){var ring=new T.Mesh(new T.RingGeometry(1,1.22,48),new T.MeshBasicMaterial({color:'#f6d27a',transparent:true,opacity:0,depthWrite:false}));ring.userData.start=-9999;scene.add(ring);rings.push(ring);}
    resize();document.documentElement.dataset.sanSang='1';
  }
  function resize(){width=san.clientWidth||innerWidth;height=san.clientHeight||innerHeight;spacing=width*.58;var half=50*height/width;camera.left=-50;camera.right=50;camera.top=half;camera.bottom=-half;camera.updateProjectionMatrix();renderer.setSize(Math.min(780,width*2),Math.round(Math.min(780,width*2)*height/width),false);mo.scale.setScalar(moScale);mo.position.set(-moCenter*moScale,-half*.08,0);if(drag)drag=null;draw(performance.now());}
  function updateCount(){counter.textContent=s.dem+(s.man==='mo'?' tiếng':' hạt');}
  function moved(p){var before=Math.floor(s.viTri);logic.move(p);if(Math.floor(p)!==before){crossAt=performance.now();if(navigator.vibrate)navigator.vibrate(7);}updateCount();}
  function action(button){if(!logic.tap(button))return;hint.hidden=true;updateCount();if(navigator.vibrate)navigator.vibrate(10);if(s.man==='mo'){hitAt=performance.now();for(var j=0;j<3;j++){var ring=rings.reduce(function(a,b){return a.userData.start<b.userData.start?a:b;});ring.userData.start=hitAt+j*35;}}else{target=s.viTri;velocity=0;}wake();}
  function draw(time){
    mo.rotation.y=global.TINH_TAM.viewAngle+(reduced.matches?0:Math.sin(time*.00045)*.06);mo.visible=s.man==='mo';chain.visible=s.man==='chuoi';scene.fog=chain.visible?chainFog:null;
    if(chain.visible){var base=Math.floor(s.viTri),bounce=reduced.matches?0:Math.sin(clamp((time-crossAt)/180,0,1)*Math.PI)*.035;
      for(var i=0;i<slots.length;i++){var slot=slots[i],n=base+i-3,d=s.viTri-n,y=-d*58,scale=(1-.24*Math.min(Math.abs(d),2.5))*(1+bounce*Math.max(0,1-Math.abs(d)));slot.group.position.set(Math.sin(y/100)*5,y,0);slot.group.scale.setScalar(2.48*scale);slot.group.rotation.y=0;var mom=hatCai(n);slot.a.visible=!mom&&Math.abs(n%2)===0;slot.b.visible=!mom&&Math.abs(n%2)===1;slot.o.visible=mom&&time-crossAt<650;slot.c.visible=mom&&!slot.o.visible;slot.o.rotation.y=slot.c.rotation.y=-slot.group.rotation.y;
        // Hạt xa hoà nhẹ vào nền, giữ cạnh voxel sắc.
        slot.group.position.z=-Math.abs(d)*25;
      }
    }
    var age=time-hitAt,pose=dangGo(age,reduced.matches);
    mallet.rotation.z=pose.angle;
    ['body','features','fins'].forEach(function(name){mo.children.filter(function(c){return c.userData.part===name;}).forEach(function(c){c.position.y=pose.bodyY;});});
    part(mo,'tail').position.y=pose.tailY;
    openFace.visible=!pose.closed;closedFace.visible=pose.closed;
    for(var r=0;r<rings.length;r++){var ring=rings[r],progress=(time-ring.userData.start)/650;ring.visible=s.man==='mo'&&!reduced.matches&&progress>=0&&progress<1;if(ring.visible){var contact=new T.Vector3(3,13,0);mo.localToWorld(contact);ring.position.set(contact.x,contact.y,-80);ring.scale.setScalar(2+progress*45);ring.material.opacity=(1-progress)*.8;}}
    renderer.render(scene,camera);
  }
  function frame(time){raf=0;if(s.man==='dau'||document.hidden)return;var dt=Math.min((time-last)/1000||.016,.032);last=time;
    if(logic.pending()){logic.advance(time,reduced.matches);target=s.viTri;updateCount();}else if(!drag&&Math.abs(target-s.viTri)>.0001){if(reduced.matches){moved(target);velocity=0;}else{velocity+=(target-s.viTri)*100*dt;velocity*=Math.exp(-20*dt);var next=s.viTri+velocity*dt;if(Math.abs(target-next)<.001&&Math.abs(velocity)<.03){next=target;velocity=0;}moved(next);}}
    draw(time);raf=requestAnimationFrame(frame);
  }
  function wake(){if(!raf&&s.man!=='dau'){last=performance.now();raf=requestAnimationFrame(frame);}}
  function isButton(e){return !!e.target.closest('button');}
  document.querySelectorAll('.the').forEach(function(b){b.addEventListener('click',function(){unlock();originButton=b;logic.open(b.dataset.man);target=0;velocity=0;drag=null;hitAt=-9999;crossAt=-9999;rings.forEach(function(r){r.userData.start=-9999;});home.hidden=true;san.hidden=false;san.classList.toggle('mo',s.man==='mo');document.body.classList.add('dang-choi');document.documentElement.classList.add('dang-choi');[counter,hint].forEach(function(el){Object.assign(el.style,{background:'rgba(255,250,240,.85)',border:'1px solid #d9d3c5',borderRadius:'24px',color:'#5e5148',fontSize:'15px',padding:'8px 16px',width:'max-content',maxWidth:'90%',left:'50%',right:'auto',transform:'translateX(-50%)',zIndex:'3'});});hint.textContent=s.man==='mo'?'Chạm để gõ':'Vuốt xuống để lần hạt';hint.hidden=false;canvas.setAttribute('aria-label',hint.textContent);resize();updateCount();canvas.focus({preventScroll:true});wake();});});
  document.getElementById('dong').onclick=function(){logic.close();drag=null;cancelAnimationFrame(raf);raf=0;san.hidden=true;home.hidden=false;document.body.classList.remove('dang-choi');document.documentElement.classList.remove('dang-choi');originButton.focus();};
  document.getElementById('tieng').onclick=function(){unlock();var muted=logic.mute();master&&(master.gain.value=muted?0:.8);this.textContent=muted?'Tiếng tắt':'Tiếng bật';this.setAttribute('aria-pressed',String(muted));};
  san.addEventListener('pointerdown',function(e){if(isButton(e)||e.button>0)return;e.preventDefault();if(ctx&&ctx.state!=='running')ctx.resume().catch(function(){});if(s.man==='mo'){action(false);return;}if(drag)return;san.setPointerCapture(e.pointerId);drag={id:e.pointerId,startY:e.clientY,y:e.clientY,start:s.viTri,t:e.timeStamp,v:0,moved:false};velocity=0;});
  san.addEventListener('pointermove',function(e){if(!drag||drag.id!==e.pointerId)return;var dt=e.timeStamp-drag.t;if(dt>0)drag.v=(e.clientY-drag.y)/spacing/(dt/1000);drag.y=e.clientY;drag.t=e.timeStamp;if(Math.abs(e.clientY-drag.startY)>5)drag.moved=true;if(drag.moved){logic.cancel();hint.hidden=true;moved(drag.start+(e.clientY-drag.startY)/spacing);draw(performance.now());}});
  function release(e,cancel){if(!drag||drag.id!==e.pointerId)return;var d=drag;drag=null;if(!cancel&&!d.moved){action(false);return;}target=dichTha(s.viTri,cancel||e.timeStamp-d.t>90?0:d.v,reduced.matches);velocity=0;wake();}
  san.addEventListener('pointerup',function(e){release(e,false);});san.addEventListener('pointercancel',function(e){release(e,true);});san.addEventListener('lostpointercapture',function(e){release(e,true);});
  san.addEventListener('contextmenu',function(e){e.preventDefault();});san.addEventListener('touchmove',function(e){e.preventDefault();},{passive:false});san.addEventListener('gesturestart',function(e){e.preventDefault();});
  san.addEventListener('keydown',function(e){if(isButton(e)||e.repeat)return;if(e.key==='ArrowDown'||e.code==='Space'){e.preventDefault();unlock();action(false);}});
  global.addEventListener('resize',function(){if(renderer)resize();});
  function resume(){if(document.hidden){drag=null;target=Math.round(s.viTri);velocity=0;return;}if(ctx&&s.man!=='dau')ctx.resume().catch(function(){});wake();}
  document.addEventListener('visibilitychange',resume);global.addEventListener('pageshow',resume);
  try{init();}catch(e){var error=document.getElementById('loi');error.hidden=false;error.textContent=e.message;}
})(typeof window!=='undefined'?window:globalThis);
