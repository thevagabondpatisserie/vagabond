/* Bản vẽ nguyên gốc. Script thường, chạy qua file:// và HTTP.
 * three.js r160 là bản có global THREE, không cần module hoặc fetch tệp cục bộ.
 * Một renderer WebGL dùng chung, InstancedMesh theo bộ phận, canvas 2D mỗi thẻ.
 */
(function () {
  'use strict';
  var P = { cream:'#fff4e3', mint:'#bdeedd', blue:'#52d8f0', pink:'#f7b6c8',
    cheek:'#f9b7b0', wood:'#c8935f', gold:'#f6d27a', ink:'#3b2f2a',
    leaf:'#80ba95', brown:'#a56f4d', light:'#e8bf91', rose:'#dc88a6', skin:'#f3cfa8', moon:'#f9e5ac' };
  var pets = [
    ['chu-tieu','Chú tiểu','Một lời chào, một khoảng bình yên.','#f1e3cf'],
    ['be-sen','Bé Sen','Nở một nụ cười giữa ngày thường.','#f7dce5'],
    ['meo-muop','Mèo mướp','Cuộn tròn bên bạn, ấm như nắng sớm.','#e7edda'],
    ['banh-sung-bo','Bánh Sừng Bò','Thơm một chút bơ, vui cả một ngày.','#f9e7bb'],
    ['rua-cham-rai','Rùa Chậm Rãi','Cứ thong thả, mình cùng tiến lên.','#d9eee3'],
    ['gau-truc','Gấu Trúc','Chậm một chút, thở một chút.','#e1ecdf'],
    ['than-den','Thần Đèn','Mỗi ngày một điều ước nhỏ.','#eee1d7'],
    ['canh-cut-dau-bep','Cánh Cụt Đầu Bếp','Lò ấm rồi, mình cùng làm bánh nhé.','#dfe8f1']
  ];
  var beanMode = window.BAN_DONG_HANH_BO === 'hat-dau';
  var calmMode = window.BAN_DONG_HANH_BO === 'tinh-tam';
  if (calmMode) pets = window.TINH_TAM.pets;
  if (beanMode) pets = window.HAT_DAU.pets;
  var poses = [['chao','Chào'],['vuon-vai','Vươn vai'],['ngu','Ngủ']];
  var levels = [['1','Mới gặp'],['2','Thân quen'],['3','Tri kỷ']];
  var notes = ['Dáng bé tròn. Một cuộc gặp mới bắt đầu.',
    'Thân lớn hơn, tay dài hơn. Có thêm món quà nhỏ.',
    'Vóc dáng đầy đặn, thêm những nét riêng quanh mình.'];
  var hash = new URLSearchParams(location.hash.slice(1));
  var target = pets.some(function(p){return p[0] === hash.get('nv');}) ? hash.get('nv') : null;
  var angleValue = Number(hash.get('goc'));
  var frozen = !!target && hash.has('goc') && Number.isFinite(angleValue);
  var reduce = matchMedia('(prefers-reduced-motion: reduce)');
  var paused = reduce.matches || frozen;
  var states = [], renderer, scene, camera, geometry, material, raf = 0, last = 0;
  var notice = document.getElementById('notice');
  function fail(message) {
    cancelAnimationFrame(raf); raf = 0;
    notice.textContent = message; notice.hidden = false;
    document.documentElement.dataset.sanSang = '0';
    document.body.classList.add('error');
    states.forEach(function(s){s.canvas.setAttribute('aria-label',s.pet[1] + ': chưa hiển thị được');});
  }
  function chips(s, values, key, title, cls) {
    var field = document.createElement('fieldset'); field.className = cls || '';
    var legend = document.createElement('legend'); legend.textContent = title; field.appendChild(legend);
    var row = document.createElement('div'); row.className = 'chips'; field.appendChild(row);
    values.forEach(function(item){
      var b = document.createElement('button'); b.type = 'button'; b.textContent = item[1];
      b.dataset.value = item[0]; b.setAttribute('aria-pressed',String(s[key] === item[0]));
      b.onclick = function(){
        s[key] = item[0];
        row.querySelectorAll('button').forEach(function(el){el.setAttribute('aria-pressed',String(el === b));});
        s.note.textContent = notes[Number(s.level)-1];
        if (renderer) { rebuild(s); s.dirty = true; wake(); }
      };
      row.appendChild(b);
    });
    return field;
  }
  pets.forEach(function(p,i){
    var s = {pet:p, pose:'chao',level:'2',angle:0,visible:false,dirty:true,group:null,drag:null};
    if(calmMode){s.pose='nghi';s.step=0;s.turn=0;s.swing=0;if(p[0]==='go-mo')s.angle=window.TINH_TAM.viewAngle;}
    if (p[0] === target) {
      if(calmMode){if(['nghi',p[0]==='lan-chuoi'?'lan':'go'].includes(hash.get('dang')))s.pose=hash.get('dang');s.step=Math.max(0,Math.min(3,Math.floor(Number(hash.get('buoc'))||0)));s.turn=hash.get('nac')==='1'?1:0;}
      if (!beanMode && !calmMode && poses.some(function(v){return v[0]===hash.get('dang');})) s.pose=hash.get('dang');
      if (!beanMode && !calmMode && levels.some(function(v){return v[0]===hash.get('cap');})) s.level=hash.get('cap');
      if (frozen) s.angle=angleValue*Math.PI/180;
    }
    var card=document.createElement('article');card.className='card';card.id=p[0];
    card.style.setProperty('--tint',p[3]);
    var head=document.createElement('div');head.className='card-head';
    head.innerHTML='<div><h2>'+p[1]+'</h2><p class="intro">'+p[2]+'</p></div><span class="number">0'+(i+1)+'</span>';
    card.appendChild(head);
    var stage=document.createElement('div');stage.className='stage';card.appendChild(stage);
    var canvas=document.createElement('canvas');canvas.width=128;canvas.height=128;canvas.tabIndex=0;
    canvas.setAttribute('role','img'); canvas.setAttribute('aria-label',p[1]+'. Kéo ngang hoặc dùng phím mũi tên trái, phải để xoay.');
    stage.appendChild(canvas);s.canvas=canvas;s.ctx=canvas.getContext('2d');s.card=card;
    var hint=document.createElement('p');hint.className='hint';hint.textContent='↔ Kéo ngang để ngắm quanh';card.appendChild(hint);
    var controls=document.createElement('div');controls.className='controls';
    s.note=document.createElement('p');s.note.className='growth-note';s.note.textContent=notes[Number(s.level)-1];
    if (!beanMode && !calmMode) {
      controls.appendChild(chips(s,poses,'pose','Một nhịp trong ngày'));
      controls.appendChild(chips(s,levels,'level','Lớn lên cùng bạn','growth'));
      controls.appendChild(s.note);card.appendChild(controls);
    }
    if(calmMode){window.TINH_TAM.controls(s,controls,function(){s.refresh=true;s.dirty=true;wake();},function(){return reduce.matches;});card.appendChild(controls);}
    document.getElementById('collection').appendChild(card);states.push(s);
    canvas.addEventListener('pointerdown',function(e){if(e.pointerType==='mouse' && e.button!==0)return;s.drag={id:e.pointerId,x:e.clientX,y:e.clientY,start:s.angle,axis:null};});
    canvas.addEventListener('pointermove',function(e){
      var d=s.drag;if(!d||d.id!==e.pointerId)return;
      var dx=e.clientX-d.x,dy=e.clientY-d.y;
      if(!d.axis && Math.max(Math.abs(dx),Math.abs(dy))>7){d.axis=Math.abs(dx)>Math.abs(dy)?'x':'y';if(d.axis==='x')canvas.setPointerCapture(e.pointerId);}
      if(d.axis==='x'){s.angle=d.start+dx*.014;s.dirty=true;wake();}
    });
    ['pointerup','pointercancel','lostpointercapture'].forEach(function(event){canvas.addEventListener(event,function(){s.drag=null;wake();});});
    canvas.addEventListener('keydown',function(e){if(e.key==='ArrowLeft'||e.key==='ArrowRight'){e.preventDefault();s.angle+=(e.key==='ArrowLeft'?-1:1)*Math.PI/12;s.dirty=true;wake();}});
  });
  function updateMotion(){var b=document.getElementById('motion');b.textContent=paused?'Bật chuyển động':'Dừng chuyển động';b.setAttribute('aria-pressed',String(paused));}
  document.getElementById('motion').onclick=function(){paused=!paused;states.forEach(function(s){s.dirty=true;});updateMotion();wake();};
  reduce.addEventListener('change',function(e){paused=e.matches||frozen;updateMotion();states.forEach(function(s){s.dirty=true;});wake();});
  updateMotion();

  // Voxel nguyên đơn vị, ghi đè màu tại cùng tọa độ để không chồng mặt.
  function voxels(){
    var cells=new Map();
    function put(x,y,z,c){x=Math.round(x);y=Math.round(y);z=Math.round(z);cells.set(x+','+y+','+z,[x,y,z,c]);}
    function ball(cx,cy,cz,rx,ry,rz,c){
      for(var x=Math.floor(cx-rx);x<=Math.ceil(cx+rx);x++)for(var y=Math.floor(cy-ry);y<=Math.ceil(cy+ry);y++)for(var z=Math.floor(cz-rz);z<=Math.ceil(cz+rz);z++){
        if(Math.pow((x-cx)/rx,2)+Math.pow((y-cy)/ry,2)+Math.pow((z-cz)/rz,2)<=1)put(x,y,z,typeof c==='function'?c(x,y,z):c);
      }
    }
    function line(a,b,c){var n=Math.ceil(Math.max(Math.abs(b[0]-a[0]),Math.abs(b[1]-a[1]),Math.abs(b[2]-a[2])));for(var j=0;j<=n;j++){var t=n?j/n:0;put(a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t,a[2]+(b[2]-a[2])*t,c);}}
    return {put:put,ball:ball,line:line,cells:cells};
  }
  function mesh(v,parent,smooth){
    var data=Array.from(v.cells.values());if(!data.length)return;
    var m=new THREE.InstancedMesh(geometry,material,data.length), matrix=new THREE.Matrix4(),color=new THREE.Color();
    data.forEach(function(c,i){matrix.makeTranslation(c[0],c[1],c[2]);m.setMatrixAt(i,matrix);color.set(c[3]);if(!smooth)color.multiplyScalar(1-((Math.abs(c[0]*13+c[1]*7+c[2]*3)%5)*.002));m.setColorAt(i,color);});
    m.instanceMatrix.needsUpdate=true;m.instanceColor.needsUpdate=true;m.userData.voxels=data;parent.add(m);return m;
  }
  function flower(v,x,y,z){v.put(x,y,z,P.gold);[[1,0],[-1,0],[0,1],[0,-1]].forEach(function(a){v.put(x+a[0],y+a[1],z,P.pink);});}
  // Hai bạn mới dùng mặt bám bề mặt, độc lập với hình học sáu bạn đã duyệt.
  function buildCompanion(id,pose,k){
    var panda=id==='gau-truc',sleep=pose==='ngu',stretch=pose==='vuon-vai';
    var cream='#fff7ec',shadow='#e6ddd2',dark=panda?'#4a4246':'#4b5c7a';
    var root=new THREE.Group(),body=voxels(),head=voxels(),arms=voxels(),props=voxels();
    function tube(v,a,b,c,r){
      var n=Math.ceil(Math.hypot(b[0]-a[0],b[1]-a[1],b[2]-a[2])*4);
      for(var j=0;j<=n;j++){var t=n?j/n:0;v.ball(a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t,a[2]+(b[2]-a[2])*t,r,r,r,c);}
    }
    function surface(v,x,y){
      var z=-Infinity;v.cells.forEach(function(c){if(c[0]===x&&c[1]===y)z=Math.max(z,c[2]);});return z;
    }
    function paint(v,x,y,c){var z=surface(v,x,y);if(Number.isFinite(z))v.put(x,y,z,c);}
    body.ball(0,-3,0,4.4,4.3,3.5,dark);
    if(panda){
      body.ball(0,-3,1,3.5,3.4,3.2,cream);
      body.ball(0,-5,-3.5,1.6,1.5,1.5,cream);
      head.ball(0,3,0,5.7,5.2,4.6,function(x,y,z){
        var shade=Math.max(0,Math.min(1,(-z/4.6)*.55+Math.max(0,(1-y)/6)*.25));
        return '#'+[255,247,236].map(function(c,i){return Math.round(c-shade*[15,16,18][i]).toString(16).padStart(2,'0');}).join('');
      });
      [-1,1].forEach(function(sign){
        head.ball(sign*4,7,0,2.5,2.5,1.8,dark);
        body.ball(sign*3,-6,1,2.6,1.7,2.7,dark);
        body.ball(sign*3,-6,3,1.2,.8,.7,P.cheek);
      });
      if(k>=2){tube(head,[-4,7,1],[-2,8,2],P.leaf,.65);head.ball(-3,8,2,1.3,.65,.7,P.mint);}
      if(k===3)flower(head,3,8,1);
    }else{
      body.ball(0,-3.5,0,5.5,3.7,4.5,dark);
      head.ball(0,1,0,5.7,5.7,5.7,dark);
      // Trái tim thấp trên mặt trước, rãnh nối trán, hai cột viền mỗi bên.
      var heartRows={3:[-2,2],2:[-3,-2,-1,1,2,3],1:[-3,-2,-1,0,1,2,3],
        0:[-3,-2,-1,0,1,2,3],'-1':[-2,-1,0,1,2],'-2':[-1,0,1],'-3':[0]};
      Object.keys(heartRows).forEach(function(y){heartRows[y].forEach(function(x){paint(head,x,Number(y),cream);});});
      body.ball(0,-4,2,3.5,3,2,cream);
      [-1,1].forEach(function(sign){body.ball(sign*2,-7,1,1.8,.7,2.3,'#f2a24a');});
      body.ball(0,-5,-3,1.7,1.2,2,dark);
      // Tạp dề và nơ sau lưng.
      for(var x=-2;x<=2;x++)for(var y=-5;y<=-1;y++)body.put(x,y,4,P.blue);
      for(var x=-4;x<=4;x++)body.put(x,-3,-2,P.blue);
      [-1,1].forEach(function(sign){body.ball(sign,-3,-3,1.2,.8,.7,P.blue);});
      body.put(0,-3,-4,P.leaf);
      if(k>=2){[-2,2].forEach(function(x){body.put(x,-2,4,cream);});}
      // Croissant nhỏ: ba múi vàng và hai mút cong.
      function pastry(v,x,y,z){
        v.put(x,y,z,'#d89b4a');v.put(x-1,y,z,P.gold);v.put(x+1,y,z,P.gold);
        v.put(x-2,y-1,z,'#d89b4a');v.put(x+2,y-1,z,'#d89b4a');
        v.put(x-2,y-2,z,P.gold);v.put(x+2,y-2,z,P.gold);
      }
      pastry(body,0,-2,5);
      // Mũ đặt trên đỉnh cầu: đế hai hàng, chỏm ba múi cao bốn hàng.
      var hx=.5,hat='#fffdf8';
      for(var y=7;y<=8;y++)for(var x=-3;x<=3;x++)for(var z=-3;z<=3;z++)
        if(x*x+z*z<=10)head.put(x,y,z,y===7?'#ddd3c8':hat);
      [-1,0,1].forEach(function(sign){
        head.ball(hx+sign*2.5,sign===0?10.5:10,0,2.3,sign===0?2:1.8,3,hat);
      });
      [-1,1].forEach(function(sign){
        for(var y=9;y<=11;y++)paint(head,Math.round(hx+sign*1.5),y,shadow);
      });
      if(k===3){head.put(Math.round(hx),9,3,P.gold);head.put(Math.round(hx)-1,9,3,'#d89b4a');head.put(Math.round(hx)+1,9,3,'#d89b4a');}

    }
    var face=new THREE.Group();face.userData.part='head';mesh(head,face);root.add(face);
    // Nét mặt một phần tư voxel nối từ đúng bề mặt đầu.
    var fine=voxels(),eyeY=panda?3:1,eyeX=2;
    function dot(x,y,color,anchor){
      var front=surface(head,Math.round(x),Math.round(y));
      if(!Number.isFinite(front))return;
      var end=Math.max(front,anchor===undefined?front:anchor)+.625;
      for(var z=front+.625;z<=end+.01;z+=.25){
        var cell=[x*4,y*4,z*4,color];fine.cells.set(cell.slice(0,3).join(','),cell);
      }
    }
    if(panda){
      // Nét một phần tư khối bo tròn quầng mắt, chừa má hồng bên dưới.
      for(var sign=-1;sign<=1;sign+=2)for(var ix=3;ix<=16;ix++)for(var iy=10;iy<=21;iy++){
        var x=ix/4,y=iy/4,dx=x-(2.1+(3.8-y)*.38),dy=y-3.8;
        if(dx*dx/1.56+dy*dy/2.1<=1)dot(sign*x,y,dark,4);
      }
    }
    [-1,1].forEach(function(sign){
      var ex=sign*eyeX,anchor=-Infinity;
      for(var dx=-2;dx<=2;dx++)for(var dy=-2;dy<=3;dy++)anchor=Math.max(anchor,surface(head,Math.round(ex+dx*.25),Math.round(eyeY+dy*.25)),surface(head,Math.round(-ex+dx*.25),Math.round(eyeY+dy*.25)));
      if(panda)anchor=4;
      if(sleep){
        for(var j=-3;j<=3;j++)for(var row=0;row<(panda?2:1);row++)
          dot(ex+j*.25,eyeY-.25+(Math.abs(j)>1?.25:0)+row*.25,panda?cream:P.ink,anchor);
      }
      else{
        for(var dx=-2;dx<=2;dx++)for(var dy=-2;dy<=3;dy++)if(Math.abs(dx)<2||(dy>-2&&dy<3))dot(ex+dx*.25,eyeY+dy*.25,panda?'#2b2422':P.ink,anchor);
        for(var sx=-1;sx<=0;sx++)for(var sy=1;sy<=2;sy++)dot(ex+sx*.25,eyeY+sy*.25,'#ffffff',anchor);
      }
      for(var dx=-2;dx<=2;dx++)for(var dy=0;dy<2;dy++)dot(sign*3+dx*.25,eyeY-1+dy*.25,P.cheek);
    });
    if(panda){
      for(var x=-1;x<=1;x++)dot(x*.25,1.5,dark);
      dot(0,1.25,dark);
      [-.5,.5].forEach(function(x){dot(x,.75,P.brown);});
      [-.25,0,.25].forEach(function(x){dot(x,.5,P.brown);});
    }else{
      // Mỏ liền mặt, thu tròn về đầu và nhô hai khối khi nhìn nghiêng.
      var beak=voxels();
      for(var ix=-5;ix<=5;ix++)for(var iy=-1;iy<=4;iy++){
        var bx=ix/4,by=iy/4-1;
        if(Math.abs(bx)>1.15-(1-by)*.55)continue;
        var base=surface(head,Math.round(bx),Math.round(by));
        var depth=2-Math.abs(bx)*.65-Math.abs(by-.5)*.5;
        for(var iz=base*4+2;iz<=Math.floor((base+depth)*4);iz++)beak.put(ix,iy-4,iz,'#f2a24a');
      }
      var beakMesh=mesh(beak,face,true);beakMesh.scale.setScalar(.25);beakMesh.userData.part='beak';
    }
    var fg=new THREE.Group();fg.userData.part='features';mesh(fine,fg,true);fg.scale.setScalar(.25);face.add(fg);
    [-1,1].forEach(function(sign){
      var a=[sign*3,-1,0],b=[sign*4,-3,3],c=[sign*.7,-2,5];
      if(stretch){
        a=[sign*(panda?4:5),panda?-1:-2,0];c=[sign*9,panda?10:4,0];
        var middle=panda?[sign*9,6,0]:a.map(function(v,i){return (v+c[i])/2;});
        tube(arms,a,middle,dark,1.45);tube(arms,middle,c,dark,panda?1.45:1.1);
      }else if(!panda){
        c=sleep?[sign*5,-5,1]:[sign*4,-4,5];
        // Cánh mái chèo dày ở gốc, đầu tròn thu nhỏ.
        var middle=a.map(function(v,i){return (v+c[i])/2;});
        tube(arms,a,middle,dark,1.5);tube(arms,middle,c,dark,1.15);
      }else{
        if(sleep){b=[sign*4,-4,2];c=[sign*2,-4,4];}
        tube(arms,a,b,dark,1.45);tube(arms,b,c,dark,1.45);
        if(!sleep){arms.ball(sign,-2,5,1,1,1,'#6b6066');arms.put(sign,-2,6,P.cheek);}
      }
    });
    if(panda){
      var a=stretch?[-9,10,0]:(sleep?[-3,-5,5]:[-4,-4,1]);
      var b=stretch?[9,10,0]:(sleep?[3,-2,5]:[-6,4,-2]);
      tube(props,a,b,P.leaf,k===3?.8:.6);
      for(var t=0;t<=1;t+=.25){
        var x=a[0]+(b[0]-a[0])*t,y=a[1]+(b[1]-a[1])*t,z=a[2]+(b[2]-a[2])*t;
        props.put(x,y,z,'#528964');
      }
      // Ba lá gọn, không lặp thành răng cưa.
      var leaves=stretch?[[-6,11,0],[-3,12,0],[0,11,0],[3,12,0],[6,11,0]]:
        [[b[0]-1,b[1]+1,b[2]],[b[0]+1,b[1],b[2]],[b[0],b[1]+2,b[2]]];
      leaves.forEach(function(p){props.ball(p[0],p[1],p[2],1.3,.75,.65,P.mint);});
    }else{
      // Cán và hai vòng lồng bầu, giữ thấp để lộ yếm tạp dề.
      var wx=stretch?9:(sleep?5:4.5),wy=stretch?4:(sleep?-6:-5),wz=stretch?0:(sleep?1:6.5);
      var wire=voxels();
      tube(wire,[wx*4,wy*4,wz*4],[wx*4,(wy+1.5)*4,wz*4],'#9caab5',1);
      for(var t=0;t<=Math.PI*2+.01;t+=.08){
        var yy=wy+2.8+1.4*Math.cos(t),xx=1.15*Math.sin(t);
        wire.put((wx+xx)*4,yy*4,wz*4,'#dce4e8');wire.put(wx*4,yy*4,(wz+xx)*4,'#bbc8d1');
      }
    }
    var bm=mesh(body,root);bm.userData.part='body';
    var am=mesh(arms,root);am.userData.part='arms';
    var pm=mesh(panda?props:wire,root);pm.userData.part='props';if(!panda)pm.scale.setScalar(.25);
    if(!panda&&pose==='chao')root.rotation.x=.06;
    if(sleep){
      root.rotation.x=.12;root.rotation.z=panda?-.08:.08;
      var zz=voxels();[[8,7,0],[10,10,0]].forEach(function(c){
        zz.line([c[0],c[1]+2,c[2]],[c[0]+2,c[1]+2,c[2]],P.blue);
        zz.line([c[0]+2,c[1]+2,c[2]],c,P.blue);zz.line(c,[c[0]+2,c[1],c[2]],P.blue);
      });mesh(zz,root);
    }
    root.scale.setScalar([.82,.94,1][k-1]);return root;
  }
  function build(id,pose,level,step,turn){
    if(calmMode)return window.TINH_TAM.build(id,{THREE:THREE,voxels:voxels,mesh:mesh},pose,step,turn);
    if (beanMode) return window.HAT_DAU.build(id, {THREE:THREE, voxels:voxels, mesh:mesh});
    if(id==='gau-truc'||id==='canh-cut-dau-bep')return buildCompanion(id,pose,Number(level));
    var root=new THREE.Group(),body=voxels(),head=voxels(),extra=voxels(),bow=voxels();
    var k=Number(level),r=4+k, by=-3, hy=2, faceZ=4, faceY=2, armX=r, armY=-2;
    var armColor=P.wood, armZ=1, armShape=[1.5,2,1.5];
    // Các bộ phận nhận diện ở cả phía sau: đuôi, mai, cánh, quai, lớp cánh sen.
    if(id==='chu-tieu'){
      body.ball(0,-4,0,3+k*.6,3+k*.55,3,'#a9744f');
      body.ball(0,-2,0,1.5,2,1.5,P.skin);
      body.line([-3,-2,3],[2,-7,3],P.wood);body.line([-2,-2,3],[3,-7,3],P.wood);
      body.line([-2,-2,3],[0,-3,3],P.cream);body.line([2,-2,3],[0,-3,3],P.cream);
      head.ball(0,4,0,r,r*.95,r*.85,P.skin);
      [-1,1].forEach(function(sign){head.put(sign*r,3,0,P.skin);});faceZ=Math.round(r*.85);faceY=4;armX=4;armColor='#a9744f';
      body.ball(-2,-8,1,1.6,1,2,P.brown);body.ball(2,-8,1,1.6,1,2,P.brown);
      if(k>=2){for(var q=-3;q<=3;q++)body.put(q,-1-Math.round(Math.sqrt(9-q*q)),3,P.gold);}
      if(k===3){flower(extra,3,-3,4);body.line([-3,-3,-3],[3,-5,-3],P.wood);}
    }else if(id==='be-sen'){
      body.ball(0,-5,0,2+k*.5,3,2,P.leaf);armColor=P.mint;armX=4;armShape=[2.5,1.2,1.3];
      // Cánh nhọn xếp hai lớp đối xứng, mặt sáng nằm phía trước.
      for(var layer=0;layer<2;layer++)for(var petal=-2;petal<=2;petal++){
        var px=petal*2, py=5-Math.abs(petal)+layer;
        for(var row=0;row<7;row++){
          var width=Math.max(0,2-Math.abs(row-2)*.5);
          for(var col=-Math.floor(width);col<=width;col++)
            head.line([px+col,py+row-3,-2+layer*2],[px+col,py+row-3,layer*2],layer?P.pink:P.rose);
        }
      }
      head.ball(0,2,1,r-2,r-2,3,'#f5d2bc');faceZ=4;faceY=2;
      body.ball(-3,-7,0,3,1,3,P.mint);body.ball(3,-7,0,3,1,3,P.leaf);
      if(k>=2)flower(extra,0,-3,3);
      if(k===3){head.line([0,8,-1],[0,10,-1],P.pink);}
    }else if(id==='meo-muop'){
      body.ball(0,-4,0,3+k*.6,3+k*.5,3.5,P.light);
      head.ball(0,2,0,r,r*.8,r*.72,function(x,y,z){return (Math.abs(x)>=r-2&&y%3===0)||(z<-2&&x%4===0)?P.brown:P.light;});
      [-1,1].forEach(function(sign){
        for(var ey=0;ey<5;ey++)for(var ex=-2+Math.floor(ey/2);ex<=2-Math.floor(ey/2);ex++)
          head.line([sign*(r-2)+ex,5+ey,-1],[sign*(r-2)+ex,5+ey,1],ey>0&&Math.abs(ex)<1?P.pink:P.wood);
        body.ball(sign*2,-8,2,1.7,1,2,P.cream);
      });
      faceZ=Math.round(r*.72);faceY=2;head.ball(0,0,faceZ,2,1,1,P.cream);head.put(0,1,faceZ+1,P.rose);
      for(var curl=0;curl<Math.PI*1.7;curl+=.15){
        var tx=4+3*Math.sin(curl),ty=-3-3*Math.cos(curl);
        body.ball(tx,ty,-5,1,1,1,curl%1<.45?P.brown:P.wood);
      }
      head.line([-2,5,faceZ-1],[-1,4,faceZ],P.brown);head.line([-1,4,faceZ],[0,5,faceZ-1],P.brown);
      head.line([0,5,faceZ-1],[1,4,faceZ],P.brown);head.line([1,4,faceZ],[2,5,faceZ-1],P.brown);
      armX=4;armColor=P.light;body.ball(0,-2,0,4+k*.3,1,3.8,P.mint);
      if(k>=2)body.line([2,-2,4],[2,-5,4],P.mint);
      if(k===3){flower(extra,2,-3,5);body.line([-3,-4,-3],[-3,-6,-3],P.brown);}
    }else if(id==='banh-sung-bo'){
      // Hợp bảy ellipsoid chồng sâu, đốt giữa giữ nguyên trong cả ba dáng.
      var lobes=[{x:0,y:1,rx:5,ry:6,rz:4.5}];
      [-1,1].forEach(function(sign){
        [[3.5,.5,.8],[6,-.5,.55],[7.8,-1,.3]].forEach(function(v,i){
          lobes.push({x:sign*v[0],y:pose==='vuon-vai'&&i>0?v[1]+(i===1?2:5):v[1],
            rx:5*v[2],ry:6*v[2],rz:4.5*v[2]});
        });
      });
      var owners=new Map();
      for(var bx=-10;bx<=10;bx++)for(var by=-5;by<=8;by++)for(var bz=-5;bz<=5;bz++){
        var distances=lobes.map(function(l){return Math.pow((bx-l.x)/l.rx,2)+Math.pow((by-l.y)/l.ry,2)+Math.pow(bz/l.rz,2);});
        var best=Math.min.apply(null,distances);
        if(best<=1&&by<7){
          var owner=distances.indexOf(best);owners.set([bx,by,bz].join(','),owner);
          var l=lobes[owner],color=by>l.y+l.ry*.65?'#f8d88a':(by<-2?'#d89b4a':'#eab65f');
          head.put(bx,by,bz,color);
        }
      }
      // Một lớp ở biên giao thực của hai đốt, chạy vòng trước và sau.
      Array.from(head.cells.entries()).forEach(function(entry){
        var key=entry[0],v=entry[1];
        var inward=[v[0]-Math.sign(v[0]),v[1],v[2]].join(',');
        var surface=[[1,0,0],[-1,0,0],[0,1,0],[0,-1,0],[0,0,1],[0,0,-1]].some(function(d){return !owners.has([v[0]+d[0],v[1]+d[1],v[2]+d[2]].join(','));});
        if(surface&&owners.has(inward)&&owners.get(inward)!==owners.get(key)){
          // Khoét một voxel theo chiều sâu, lộ đáy rãnh sáng hơn.
          head.cells.delete(key);
          head.put(v[0],v[1],v[2]-Math.sign(v[2]),'#c48a4e');
        }
      });
      [-1,1].forEach(function(sign){body.ball(sign*1.8,-6,0,1.2,1,1.5,'#d89b4a');});
      faceZ=4;faceY=2;armColor='#eab65f';
      if(k>=2&&pose!=='chao'){
        // Nơ bướm gọn dưới miệng, cùng chuyển động với mặt.
        [-1,1].forEach(function(sign){
          bow.line([sign*2,-3,5],[sign*2,-1,5],P.mint);
          bow.put(sign,-2,5,P.mint);
        });
        bow.put(0,-2,5,P.leaf);
      }
      if(k===3)flower(head,-3,6,2);
    }else if(id==='rua-cham-rai'){
      // Các ô lục giác so le theo vòm mai.
      body.ball(0,-2,-2,r,5+k*.4,r,function(x,y,z){
        var band=Math.floor((y+12)/3),hx=((x+(band%2)*2)%4+4)%4;
        return hx===0||((y+12)%3===0&&(hx===1||hx===3))?'#528964':P.leaf;
      });
      body.ball(0,-6,-2,r,1,r,P.cream);
      body.ball(0,-2,4,2,2.8,3,P.mint);
      head.ball(0,0,7,3+k*.3,3.5,3,P.mint);faceZ=10;faceY=1;
      [-1,1].forEach(function(sign){[-5,2].forEach(function(z){body.ball(sign*(r-1),-7,z,1.7,1.2,2,P.mint);});});
      body.line([0,-5,-r-1],[0,-6,-r-4],P.mint);
      armX=r-1;armY=-2;armZ=5;armColor=P.mint;
      if(k>=2)flower(extra,0,4,-2);
      if(k===3){flower(extra,-3,2,-5);flower(extra,3,2,-5);}
    }else if(id==='than-den'){
      var brass='#e9b949', brassLight='#ffe09a', smokeY=pose==='ngu'?4:7;
      var tube=function(v,a,b,color,radius){
        var steps=Math.ceil(Math.hypot(b[0]-a[0],b[1]-a[1],b[2]-a[2])*4);
        for(var step=0;step<=steps;step++){
          var t=steps?step/steps:0;
          v.ball(a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t,a[2]+(b[2]-a[2])*t,radius,radius,radius,color);
        }
      }
      body.ball(-1,-11,0,4.8,2.5,3.2,brass);
      body.ball(-1,-13,0,3,.65,2,brass);
      body.ball(-1,-9,0,2.8,.7,2,brassLight);
      body.ball(-1,-8,0,.8,.8,.8,brass);
      for(var loop=0;loop<Math.PI*2;loop+=.1)
        body.ball(-6+Math.cos(loop)*2,-10+Math.sin(loop)*2,0,.7,.7,.8,brass);
      tube(body,[2,-11,0],[5,-10,0],brass,1.1);
      tube(body,[5,-10,0],[7,-7,0],brass,1);
      body.ball(7,-7,0,1.3,.6,1.3,brassLight);
      // Đuôi chữ S liên tục, to ở bụng và thon dần tới vòi đèn.
      var chestY=smokeY-6;
      for(var t=0;t<=1.001;t+=.025){
        var sx=7*(1-t)-4*Math.sin(Math.PI*t*2)*Math.sin(Math.PI*t);
        var sy=-7+(chestY+7)*t, sr=.7+1.5*t;
        head.ball(sx,sy,0,sr,sr,sr,t<.2?'#c9f1fb':(t<.52?'#52d8f0':(t<.78?'#58c4ec':'#3a9fd6')));
      }
      head.ball(0,chestY,0,2.7,2.7,2.5,'#58c4ec');
      // Từng hàng thu vào ở trán và cằm, tránh vách má thẳng thành hình vuông.
      [2,3,4,5,5,5,4,3,2,0].forEach(function(width,row){
        var y=smokeY+row-4;
        for(var x=-width;x<=width;x++)for(var z=-4;z<=4;z++)
          if(width===0?z===0:x*x/(width*width)+z*z/Math.pow(Math.max(1,width*.85),2)<=1)
            head.put(x,y,z,'#8fdcf5');
      });
      if(pose==='chao')head.ball(0,smokeY-5,1,1.5,.7,2,'#58c4ec');
      // Khăn sen hồng, nếp quấn và chỏm tròn thấp.
      [3,2,1].forEach(function(width,row){
        for(var x=-width;x<=width;x++)for(var z=-width;z<=width;z++)
          if(x*x+z*z<=width*width)head.put(x,smokeY+3+row,z,P.pink);
      });
      for(var wrap=-2;wrap<=2;wrap++){
        var wz=Math.floor(Math.sqrt(4-wrap*wrap));
        head.put(wrap,smokeY+4,wz,'#e58fb0');
        head.put(wrap,smokeY+4,-wz,'#e58fb0');
      }
      head.ball(0,smokeY+5,0,1.5,1,1.5,P.pink);
      faceY=smokeY;faceZ=4;armColor='#3fa9dc';
      function wishStar(x,y,z){
        var v=voxels(),shape=['...#...','...#...','#######','.#####.','..###..','.##.##.','.#...#.'];
        shape.forEach(function(row,iy){for(var ix=0;ix<row.length;ix++)if(row[ix]==='#')v.put(ix-3,3-iy,0,P.gold);});
        var g=new THREE.Group();mesh(v,g);g.scale.setScalar(.4);g.position.set(x,y,z);root.add(g);
      }
      if(k>=2)wishStar(-7,smokeY+3,0);
      if(k===3){
        wishStar(7,smokeY+4,0);wishStar(-6,smokeY-3,0);
        [-1,1].forEach(function(side){
          [-3,-1,1].forEach(function(x){body.put(x,-11,side*3,'#fff0b8');});
        });
      }
    }
    // Đầu ngủ nghiêng quanh tâm riêng, giữ bụng và đuôi nguyên tại vòi.
    if(id==='than-den'&&pose==='ngu'){
      var tilted=voxels(),tilt=-.16;
      head.cells.forEach(function(v){if(v[1]<smokeY-4)tilted.put(v[0],v[1],v[2],v[3]);});
      for(var tx=-7;tx<=7;tx++)for(var ty=smokeY-4;ty<=smokeY+7;ty++)for(var tz=-5;tz<=5;tz++){
        var dy=ty-smokeY;
        var ox=Math.round(tx*Math.cos(tilt)+dy*Math.sin(tilt));
        var oy=Math.round(smokeY-tx*Math.sin(tilt)+dy*Math.cos(tilt));
        var original=head.cells.get([ox,oy,tz].join(','));
        if(original)tilted.put(tx,ty,tz,original[3]);
      }
      // Bỏ điểm biên đơn lẻ do lấy mẫu lại lưới sau khi nghiêng.
      tilted.cells.forEach(function(v,key){
        if(![[1,0,0],[-1,0,0],[0,1,0],[0,-1,0],[0,0,1],[0,0,-1]].some(function(d){return tilted.cells.has([v[0]+d[0],v[1]+d[1],v[2]+d[2]].join(','));}))tilted.cells.delete(key);
      });
      head=tilted;
    }
    // Nét mặt dùng lưới nhỏ hơn, khối thân vẫn kín khít.
    var bodyMesh=mesh(body,root);if(bodyMesh)bodyMesh.userData.part='body';
    var faceGroup=new THREE.Group();faceGroup.userData.part="head";mesh(head,faceGroup,id==='than-den');root.add(faceGroup);
    mesh(bow,faceGroup);
    var detail=voxels(),unit=.25, eyeX=id==='banh-sung-bo'?1.75:(id==='be-sen'?1.5:2);
    // Nét mặt bám đúng bề mặt cong, không treo ngoài đầu khi nhìn bên.
    var surfaces=new Map();
    head.cells.forEach(function(v){var key=v[0]+','+v[1];surfaces.set(key,Math.max(surfaces.has(key)?surfaces.get(key):-Infinity,v[2]));});
    function dot(x,y,z,c,anchor){
      if(id==='than-den'&&pose==='ngu'){
        var dy=y-smokeY,px=x;
        x=px*Math.cos(-.16)-dy*Math.sin(-.16);
        y=smokeY+px*Math.sin(-.16)+dy*Math.cos(-.16);
      }
      if(id==='than-den'){x=Math.round(x/unit)*unit;y=Math.round(y/unit)*unit;}
      var surface=surfaces.get(Math.round(x)+','+Math.round(y));
      if(surface===undefined)return;
      if(id==='than-den'){
        // Lấp liền từ mặt đầu tới mặt trước của mắt, không có khối rời khi nhìn nghiêng.
        var eyeFront=anchor===undefined?surface:Math.max(surface,anchor);
        for(var ed=surface+.5;ed<=eyeFront+.51;ed+=unit)detail.put(x/unit,y/unit,ed/unit,c);
        return;
      }
      if(id!=='chu-tieu'){
        detail.put(x/unit,y/unit,(surface+.625+(z-faceZ>.75?.25:0))/unit,c);return;
      }
      var front=anchor===undefined?surface:Math.max(surface,anchor);
      var depth=front+.625;
      for(var dz=surface+.625;dz<=depth+.01;dz+=unit)detail.put(x/unit,y/unit,dz/unit,c);
    }
    if(id==='than-den'){
      ['..#..','#####','.###.','.#.#.'].forEach(function(row,iy){
        for(var ix=0;ix<row.length;ix++)if(row[ix]==='#')
          dot((ix-2)*.25,smokeY+4.5-iy*.25,faceZ,P.gold);
      });
    }
    [-1,1].forEach(function(sign){
      var ex=sign*eyeX,eyeSurface=-Infinity;
      for(var ey=-2;ey<=4;ey++)for(var xx=-2;xx<=2;xx++){
        var ez=surfaces.get(Math.round(ex+xx*.25)+','+Math.round(faceY+ey*.25));
        if(ez!==undefined)eyeSurface=Math.max(eyeSurface,ez);
      }
      // Đầu Thần Đèn nghiêng khi ngủ, nên lấy chung mặt trước của đầu cho cả hai mắt.
      if(id==='than-den')eyeSurface=faceZ;
      if(pose==='ngu'){
        // Mi cong xuống, nét một phần tư khối, hai mắt cách nhau rõ.
        for(var j=-3;j<=3;j++)dot(ex+j*.25,faceY-.25+(Math.abs(j)>=2?.25:0),faceZ+.6,P.ink,eyeSurface);
      }else{
        for(var dx=-2;dx<=2;dx++)for(var dy=-2;dy<=4;dy++)
          if(Math.abs(dx)<2||(dy>-2&&dy<4))dot(ex+dx*.25,faceY+dy*.25,faceZ+.6,P.ink,eyeSurface);
        dot(ex-.25,faceY+.75,faceZ+.85,P.cream,eyeSurface);dot(ex,faceY+.75,faceZ+.85,P.cream,eyeSurface);
      }
      for(var cx=-2;cx<=2;cx++)for(var cy=0;cy<2;cy++)dot(sign*(eyeX+1)+cx*.25,faceY-1+cy*.25,faceZ+.5,P.cheek);
    });
    {
      dot(-.5,faceY-1.25,faceZ+.65,P.brown);dot(.5,faceY-1.25,faceZ+.65,P.brown);
      for(var smile=-1;smile<=1;smile++)dot(smile*.25,faceY-1.5,faceZ+.65,P.brown);
    }
    var features=new THREE.Group();mesh(detail,features);features.scale.setScalar(unit);faceGroup.add(features);
    if(pose==='ngu'&&id!=='than-den'){faceGroup.rotation.x=id==='banh-sung-bo'?.12:.30;faceGroup.position.y=-.7;}
    if(pose==='ngu'&&id==='banh-sung-bo')faceGroup.rotation.z=.08;
    // Tay liền trục lưới: tay áo tới ngực, bàn tay nhỏ dựng đứng, không chạm mặt.
    var arms=voxels(),chestY=id==='banh-sung-bo'?0:(id==='rua-cham-rai'||id==='chu-tieu'?-4:-3);
    [-1,1].forEach(function(sign){
      var z=id==='chu-tieu'?4:Math.max(faceZ,armZ)+1;
      if(id==='than-den'){
        var shoulder=[sign*2,smokeY-5,0];
        var elbow=[sign*3.8,smokeY-6,3];
        var hand=[sign*.7,smokeY-7,5];
        if(pose==='vuon-vai'){
          elbow=[sign*7,smokeY-2,0];hand=[sign*8,smokeY+3,0];
        }
        if(pose==='ngu'){
          elbow=[sign*4,smokeY-6,1];hand=[sign*4,smokeY-7,2];
        }
        tube(arms,shoulder,elbow,armColor,1.25);tube(arms,elbow,hand,armColor,1.25);
        if(pose==='chao')arms.ball(sign,smokeY-7,5,.65,1.5,1,'#8fdcf5');
        else arms.ball(hand[0],hand[1],hand[2],1.25,1.25,1.25,'#8fdcf5');
        return;
      }
      if(id==='rua-cham-rai'){
        var shoulder=id==='rua-cham-rai'?[sign*(r-2),-3,2]:[sign*2,armY,1];
        var elbow=[sign*armX,armY,armZ];
        var hand=pose==='vuon-vai'?[sign*(armX+2),armY+6,armZ]:
          (pose==='ngu'?[sign*(armX+1),armY-2,armZ]:[sign,armY-1,id==='rua-cham-rai'?10:4]);
        // Khối tay dày nối nhau qua mặt voxel từ vai đến bàn tay.
        [ [shoulder,elbow], [elbow,hand] ].forEach(function(segment){
          var a=segment[0],b=segment[1],steps=Math.ceil(Math.hypot(b[0]-a[0],b[1]-a[1],b[2]-a[2])*3);
          for(var j=0;j<=steps;j++){
            var t=j/steps;arms.ball(a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t,a[2]+(b[2]-a[2])*t,1.2,1.2,1.2,armColor);
          }
        });
        return;
      }
      if(id==='banh-sung-bo'){
        if(pose==='chao')[-2,-1].forEach(function(y){
          // Hai lòng bàn tay chạm nhau, lệch sâu một phần tư khối để có đường ráp.
          arms.cells.set(sign+','+y,[sign*.5,y,5+(sign>0?.25:0),'#f8d88a']);
        });
        return;
      }
      if(pose==='chao'){
        arms.line([sign*armX,chestY+1,armZ],[sign*2,chestY,z],armColor);
        arms.line([sign*armX,chestY,armZ],[sign*2,chestY-1,z],armColor);
        if(id==='be-sen')arms.ball(sign,chestY,z,1,1.6,1,P.leaf);
        else arms.line([sign,chestY-1,z],[sign,chestY+1,z],id==='chu-tieu'?P.skin:P.cream);
      }else if(pose==='vuon-vai'){
        var headTop=-Infinity;head.cells.forEach(function(v){headTop=Math.max(headTop,v[1]);});
        var top=armY+Math.round((headTop+3-armY)*2/3),side=Math.max(armX,r)+2;
        for(var thickness=0;thickness<2;thickness++)for(var deep=0;deep<2;deep++){
          arms.line([sign*(armX+thickness),armY,armZ+deep],
            [sign*(side+thickness),top,armZ+deep],armColor);
          arms.put(sign*(side+thickness),top,armZ+deep,id==='chu-tieu'?P.skin:armColor);
        }
        if(id==='be-sen')arms.ball(sign*side,top,armZ,2,1.2,1,P.leaf);
      }else{
        arms.line([sign*armX,armY,armZ],[sign*(armX+1),armY-2,armZ],armColor);
      }
    });
    if(pose==='chao'&&(id==='banh-sung-bo'||id==='than-den')){
      // Khe giữa hai lòng bàn tay lùi một khối để đọc rõ dáng chắp.
      Array.from(arms.cells.entries()).forEach(function(entry){
        var v=entry[1];if(v[0]===0&&v[2]>=5){arms.cells.delete(entry[0]);arms.put(0,v[1],4,v[3]);}
      });
    }
    var armMesh=mesh(arms,root,id==='than-den');if(armMesh)armMesh.userData.part='arms';
    if(pose==='ngu'){
      var sleepTop=id==='rua-cham-rai'?2:(id==='chu-tieu'?r+4:r+2);
      var sleepColor=id==='than-den'?'#b79ae0':P.blue;
      [[r+1,sleepTop-1,2],[r+3,sleepTop+2,0]].forEach(function(c){extra.line([c[0],c[1]+2,c[2]],[c[0]+2,c[1]+2,c[2]],sleepColor);extra.line([c[0]+2,c[1]+2,c[2]],[c[0],c[1],c[2]],sleepColor);extra.line([c[0],c[1],c[2]],[c[0]+2,c[1],c[2]],sleepColor);});
    }
    mesh(extra,root);
    // Thể tích lớn dần theo cấp, camera giữ đúng tỉ lệ chiếm khung.
    root.scale.setScalar([.82,.94,1][k-1]);return root;
  }
  function rebuild(s){
    if(s.group){s.group.traverse(function(o){if(o.isInstancedMesh)o.dispose();});}
    s.group=build(s.pet[0],s.pose,s.level,s.step,s.turn);
    // Lấy tám đỉnh thật của từng voxel, kể cả nét mặt, đầu gật và chữ z.
    s.points=[];s.group.updateMatrixWorld(true);
    s.group.traverse(function(o){if(!o.userData.voxels)return;
      o.userData.voxels.forEach(function(v){[-.5,.5].forEach(function(x){[-.5,.5].forEach(function(y){[-.5,.5].forEach(function(z){
        var p=new THREE.Vector3(v[0]+x,v[1]+y,v[2]+z).applyMatrix4(o.matrixWorld);s.points.push(p);
      });});});});
    });
    var bounds=rotationBounds(s.points);
    if(calmMode)bounds=window.TINH_TAM.bounds(s.pet[0]);
    s.cameraBounds=bounds;
    if(calmMode){s.canvas.dataset.nv=s.pet[0];s.canvas.dataset.buoc=String(s.step);s.canvas.dataset.nac=String(s.turn);}
    s.canvas.dataset.dang=s.pose;s.canvas.dataset.cap=s.level;
  }
  function fitCamera(s){
    var bounds=s.cameraBounds,fill=[.65,.78,.88][Number(s.level)-1];
    var half=Math.max(bounds.maxX-bounds.minX,bounds.maxY-bounds.minY)/fill/2;
    var cx=(bounds.minX+bounds.maxX)/2,cy=(bounds.minY+bounds.maxY)/2;
    var tilt=.22,c=Math.cos(tilt),n=Math.sin(tilt);
    camera.left=-half;camera.right=half;camera.top=half;camera.bottom=-half;
    camera.position.set(cx,cy*c+40*n,-cy*n+40*c);
    camera.lookAt(cx,cy*c,-cy*n);camera.updateProjectionMatrix();
  }
  function rotationBounds(points){
    // Cực trị giải tích qua mọi góc, không lấy mẫu nên không bỏ sót góc chéo.
    var c=Math.cos(.22),n=Math.sin(.22),radius=0;
    var b={minX:0,maxX:0,minY:Infinity,maxY:-Infinity};
    points.forEach(function(p){
      var r=Math.hypot(p.x,p.z);radius=Math.max(radius,r);
      b.minY=Math.min(b.minY,p.y*c-r*n-.16);
      b.maxY=Math.max(b.maxY,p.y*c+r*n+.16);
    });
    b.minX=-radius;b.maxX=radius;return b;
  }
  function wake(){if(renderer&&!raf&&!document.hidden)raf=requestAnimationFrame(frame);}
  function frame(time){
    raf=0;var dt=Math.min((time-last)/1000,.05);last=time;var animate=!paused&&(!calmMode||!reduce.matches);
    states.forEach(function(s){
      if(!s.visible)return;
      if(calmMode){var changed=window.TINH_TAM.tick(s,time,reduce.matches);if(changed||s.refresh){rebuild(s);s.refresh=false;s.dirty=true;}}
      if(!s.group)rebuild(s);
      if(!s.dirty&&!animate)return;
      if(animate&&!s.drag){if(calmMode){s.swing+=dt*.45;var goal=(s.pet[0]==='go-mo'?window.TINH_TAM.viewAngle:0)+Math.sin(s.swing)*25*Math.PI/180;s.angle+=(goal-s.angle)*Math.min(1,dt*2);}else s.angle+=dt*.19;}
      s.group.rotation.y=s.angle;
      s.group.position.y=animate&&!calmMode?Math.sin(time*.0018)*.16:0;
      fitCamera(s);
      scene.add(s.group);renderer.render(scene,camera);
      s.ctx.clearRect(0,0,128,128);s.ctx.drawImage(renderer.domElement,0,0);scene.remove(s.group);
      s.dirty=false;s.canvas.dataset.goc=String(s.angle*180/Math.PI);s.drawn=true;
    });
    var ready=target?states.find(function(s){return s.pet[0]===target;}).drawn:states.some(function(s){return s.drawn;});
    if(ready)document.documentElement.dataset.sanSang='1';
    if(states.some(function(s){return s.visible&&(animate||(calmMode&&(s.queue||s.holdUntil)));}))wake();
  }
  function start(){
    try{
      renderer=new THREE.WebGLRenderer({alpha:true,antialias:false,preserveDrawingBuffer:true,powerPreference:'low-power'});
      renderer.setPixelRatio(1);renderer.setSize(128,128,false);renderer.setClearColor(0x000000,0);
      renderer.outputColorSpace=THREE.SRGBColorSpace;
      renderer.domElement.addEventListener('webglcontextlost',function(e){e.preventDefault();fail('Phần vẽ 3D vừa tạm ngưng. Hãy tải lại trang để gặp lại các bạn nhỏ.');});
      scene=new THREE.Scene();camera=new THREE.OrthographicCamera(-12.6,12.6,12.6,-12.6,.1,150);
      camera.position.set(0,10,40);camera.lookAt(0,1,0);
      // Nền pastel sáng, đèn phía trước cho mặt bên tối hơn khoảng 11%.
      scene.add(new THREE.AmbientLight(0xffffff,2.0));
      scene.add(new THREE.HemisphereLight(0xfffaf4,0xe8d9ca,.55));
      var light=new THREE.DirectionalLight(0xfffaf2,.85);light.position.set(0,12,25);scene.add(light);
      geometry=new THREE.BoxGeometry(1,1,1);material=new THREE.MeshLambertMaterial();
      var observer=new IntersectionObserver(function(entries){entries.forEach(function(e){var s=states.find(function(v){return v.card===e.target;});s.visible=e.isIntersecting;if(s.visible)s.dirty=true;});wake();},{rootMargin:'80px'});
      states.forEach(function(s){observer.observe(s.card);});
      if(target)document.getElementById(target).scrollIntoView({block:'start',behavior:'instant'});
      document.addEventListener('visibilitychange',function(){if(document.hidden){cancelAnimationFrame(raf);raf=0;}else{last=performance.now();wake();}});
      wake();
    }catch(e){fail('Trình duyệt chưa mở được hình 3D (WebGL). Hãy thử trình duyệt hỗ trợ WebGL hoặc bật tăng tốc đồ họa rồi tải lại trang.');}
  }
  // Không nạp module: tránh hạn chế CORS của file:// cho tệp nhan-vat.js.
  var script=document.createElement('script');
  script.src='https://cdn.jsdelivr.net/npm/three@0.160.1/build/three.min.js';
  var timedOut=false;
  var timer=setTimeout(function(){timedOut=true;fail('Chưa tải được thư viện vẽ 3D. Bạn cần kết nối mạng để nạp three.js, sau đó tải lại trang.');},15000);
  script.onload=function(){clearTimeout(timer);if(timedOut)return;if(window.THREE)start();else fail('Thư viện three.js chưa sẵn sàng. Hãy kiểm tra kết nối mạng rồi tải lại trang.');};
  script.onerror=function(){clearTimeout(timer);fail('Không tải được three.js. Hãy kiểm tra kết nối mạng rồi tải lại trang để xem các bạn nhỏ.');};
  document.head.appendChild(script);
})();
