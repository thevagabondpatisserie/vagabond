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
    ['chim-se','Chim Sẻ','Một cục bông mang theo chuyện nhỏ.','#ede0ce'],
    ['than-den','Thần Đèn','Mỗi ngày một điều ước nhỏ.','#eee1d7'],
    ['trang-ram','Trăng Rằm','Dịu dàng soi một góc ngày của bạn.','#f1eccd']
  ];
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
    if (p[0] === target) {
      if (poses.some(function(v){return v[0]===hash.get('dang');})) s.pose=hash.get('dang');
      if (levels.some(function(v){return v[0]===hash.get('cap');})) s.level=hash.get('cap');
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
    controls.appendChild(chips(s,poses,'pose','Một nhịp trong ngày'));
    controls.appendChild(chips(s,levels,'level','Lớn lên cùng bạn','growth'));
    controls.appendChild(s.note);card.appendChild(controls);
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
  function build(id,pose,level){
    var root=new THREE.Group(),body=voxels(),head=voxels(),extra=voxels();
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
      // Vòm ngoài tròn rộng, khoét hõm cong ở giữa, hai mũi quặp vào trong.
      var width=r+1, topRows=[9,9,9,9,8,7,6,4,1], bottomRows=[1,1,0,-1,-2,-4,-5,-4,-2];
      for(var bx=-width;bx<=width;bx++){
        var ax=Math.abs(bx),u=ax*8/width,index=Math.min(7,Math.floor(u)),fraction=u-index;
        var top=Math.round((topRows[index]*(1-fraction)+topRows[index+1]*fraction)*width/8);
        var bottom=Math.round((bottomRows[index]*(1-fraction)+bottomRows[index+1]*fraction)*width/8);
        for(var by=bottom;by<=top;by++){
          var middle=(top+bottom)/2,half=(top-bottom+1)/2;
          var depth=Math.max(1,Math.round((4.2-u*.28)*Math.sqrt(Math.max(0,1-Math.pow((by-middle)/(half+.5),2)))));
          // Bốn rãnh cong chéo, mỗi hàng một khối, chừa đỉnh vàng liền.
          var groove=by<top-1&&[4.5,7].some(function(edge){return ax===Math.round((edge-.42*(by-2)+.012*Math.pow(by-2,2))*width/8);});
          if(ax<=2&&by>=0&&by<=4)groove=false;
          for(var bz=-depth;bz<=depth;bz++){
            var color=groove?P.wood:(by===top||(!groove&&by===top-1&&Math.abs(bz)>=depth)?'#ffe3a3':P.gold);
            head.put(bx,by,bz,color);
          }
        }
      }
      [-1,1].forEach(function(sign){
        body.ball(sign*2,-1,1, .8,1,1,'#d8aa62');
      });
      faceZ=4;faceY=3;armX=r-1;armY=0;armColor=P.gold;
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
    }else if(id==='chim-se'){
      head.ball(0,0,0,r,r+1,r*.8,P.light);head.ball(0,-2,3,r-1,4,2,P.cream);
      faceZ=Math.round(r*.8);faceY=2;head.ball(0,0,faceZ,1.5,1,2,P.gold);head.put(0,0,faceZ+2,P.wood);
      [-1,1].forEach(function(sign){head.ball(sign*(r-1),-1,-1,1.5,3,3,P.brown);});
      body.line([-2,-7,0],[-2,-8,2],P.wood);body.line([2,-7,0],[2,-8,2],P.wood);
      for(var t=-1;t<=1;t++)body.line([t,-3,-3],[t*2,-1,-r-4],t===0?P.brown:P.wood);
      armX=r-1;armY=-2;armColor=P.brown;armShape=[1.5,3,2.5];
      if(k>=2)head.line([0,6,0],[1,8,-1],P.brown);
      if(k===3){flower(extra,3,5,2);body.ball(0,-5,0,4,1,4,P.mint);}
    }else if(id==='than-den'){
      // Đèn đồng có chân, quai rỗng và vòi; khói luôn mọc trực tiếp từ vòi.
      var brass='#c99b55', brassLight='#e5bc77', smokeEdge='#d9c6ee';
      var lampR=3+k*.35, smokeY=pose==='ngu'?0:(pose==='vuon-vai'?6:4);
      body.ball(0,-7,0,lampR,1.8,2.6,brass);
      body.ball(0,-9,0,2.5, .8,2,brassLight);
      body.ball(0,-5,0,2, .7,1.8,brassLight);
      for(var loop=0;loop<Math.PI*2;loop+=.12)
        body.ball(-lampR+Math.cos(loop)*2,-6.5+Math.sin(loop)*1.8,0,.7,.7,.8,brass);
      var tube=function(v,a,b,color,radius){
        var steps=Math.ceil(Math.hypot(b[0]-a[0],b[1]-a[1],b[2]-a[2])*3);
        for(var step=0;step<=steps;step++){
          var t=steps?step/steps:0;
          v.ball(a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t,a[2]+(b[2]-a[2])*t,radius,radius,radius,color);
        }
      };
      tube(body,[2,-7,0],[6,-4,0],brassLight,1.1);
      // Thân xoáy thu nhỏ liên tục tới miệng vòi, đầu một màu cả mặt sau.
      var smokeR=(3+k*.45)*1.2, neckY=smokeY-smokeR;
      var smokePath=[[6,-4,0],[5,-3,0],[3,-3,-1],[-1,Math.max(neckY-2,-5),0],[0,neckY,0]];
      for(var si=1;si<smokePath.length;si++)
        tube(head,smokePath[si-1],smokePath[si],smokeEdge,.8+si*.35);
      head.ball(0,neckY,0,2.3,.55,2.3,'#f9c9a8');
      tube(head,[0,smokeY+smokeR-.5,0],[1,smokeY+smokeR+1,0],'#f9c9a8',.9);
      tube(head,[1,smokeY+smokeR+1,0],[2,smokeY+smokeR+1.2,0],'#f9c9a8',.7);
      head.ball(0,smokeY,0,smokeR,smokeR,smokeR,'#ffe3a3');
      faceY=smokeY;faceZ=4;armX=Math.ceil(smokeR);armY=smokeY-6;armZ=2;armColor='#f9c9a8';
      function wishStar(x,y,z){
        extra.put(x,y,z,P.gold);extra.put(x-1,y,z,P.gold);extra.put(x+1,y,z,P.gold);
        extra.put(x,y-1,z,P.gold);extra.put(x,y+1,z,P.gold);
      }
      if(k>=2)wishStar(-6,smokeY+2,0);
      if(k===3){
        wishStar(5,smokeY+4,-1);wishStar(-5,smokeY-3,2);
        [-1,1].forEach(function(side){
          body.line([-2,-7,side*2],[0,-6,side*3],brassLight);
          body.line([0,-6,side*3],[2,-7,side*2],brassLight);
        });
      }
      if(pose==='vuon-vai')wishStar(0,smokeY+6,0);
    }else{
      r+=1;head.ball(0,1,0,r,r,4,P.moon);faceZ=4;faceY=2;armColor=P.moon;armX=r-1;armY=-2;
      [[-2,3,-3],[3,0,-3],[-2,-2,-3]].forEach(function(c){head.ball(c[0],c[1],c[2],1.5,1.5,1,'#e6cb86');});
      // Miệng hõm trăng và cụm mây liền, không có chân.
      body.ball(0,-r,0,4,1.3,2,P.cream);body.ball(-3,-r+1,0,2,1.5,2,P.cream);body.ball(2,-r+1,0,2,1.5,2,P.cream);
      function star(x,y,z){
        // Sao năm cánh đặc ở giữa, dùng nửa voxel để giữ dáng nhỏ gọn.
        var v=voxels(),shape=['...#...','...#...','#######','.#####.','..###..','.##.##.','.#...#.'];
        shape.forEach(function(row,iy){for(var ix=0;ix<row.length;ix++)
          if(row[ix]==='#')v.put(ix-3,3-iy,0,P.gold);
        });
        v.put(0,0,0,P.cream);
        var starGroup=new THREE.Group();mesh(v,starGroup);starGroup.scale.setScalar(.5);
        starGroup.position.set(x,y,z);root.add(starGroup);
      }
      head.ball(-3,4,3,1.2,.8,.5,'#e6cb86');head.ball(3,-1,3,1,1,.5,'#e6cb86');
      star(-r,4,2);if(k>=2)star(r,0,2);if(k===3)star(3,r,1);
    }
    // Nét mặt dùng lưới nhỏ hơn, khối thân vẫn kín khít.
    var bodyMesh=mesh(body,root);if(bodyMesh)bodyMesh.userData.part='body';
    var faceGroup=new THREE.Group();mesh(head,faceGroup,id==='than-den');root.add(faceGroup);
    var detail=voxels(),unit=.25, eyeX=id==='banh-sung-bo'?1.75:(id==='be-sen'?1.5:2);
    // Nét mặt bám đúng bề mặt cong, không treo ngoài đầu khi nhìn bên.
    var surfaces=new Map();
    head.cells.forEach(function(v){var key=v[0]+','+v[1];surfaces.set(key,Math.max(surfaces.has(key)?surfaces.get(key):-Infinity,v[2]));});
    function dot(x,y,z,c,anchor){
      var surface=surfaces.get(Math.round(x)+','+Math.round(y));
      if(surface===undefined)return;
      if(id!=='chu-tieu'){
        detail.put(x/unit,y/unit,(surface+.625+(z-faceZ>.75?.25:0))/unit,c);return;
      }
      var front=anchor===undefined?surface:Math.max(surface,anchor);
      var depth=front+.625;
      for(var dz=surface+.625;dz<=depth+.01;dz+=unit)detail.put(x/unit,y/unit,dz/unit,c);
    }
    [-1,1].forEach(function(sign){
      var ex=sign*eyeX,eyeSurface=-Infinity;
      for(var ey=-2;ey<=4;ey++)for(var xx=-2;xx<=2;xx++){
        var ez=surfaces.get(Math.round(ex+xx*.25)+','+Math.round(faceY+ey*.25));
        if(ez!==undefined)eyeSurface=Math.max(eyeSurface,ez);
      }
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
    if(id!=='chim-se'){
      dot(-.5,faceY-1.25,faceZ+.65,P.brown);dot(.5,faceY-1.25,faceZ+.65,P.brown);
      for(var smile=-1;smile<=1;smile++)dot(smile*.25,faceY-1.5,faceZ+.65,P.brown);
    }
    var features=new THREE.Group();mesh(detail,features);features.scale.setScalar(unit);faceGroup.add(features);
    if(id==='than-den'&&pose==='chao'){faceGroup.rotation.x=.06;}
    if(pose==='ngu'&&id!=='than-den'){faceGroup.rotation.x=.30;faceGroup.position.y=-.7;}
    // Tay liền trục lưới: tay áo tới ngực, bàn tay nhỏ dựng đứng, không chạm mặt.
    var arms=voxels(),chestY=id==='banh-sung-bo'?0:(id==='rua-cham-rai'||id==='chu-tieu'?-4:-3);
    [-1,1].forEach(function(sign){
      var z=id==='chu-tieu'?4:Math.max(faceZ,armZ)+1;
      if(id==='than-den'){
        var shoulder=[sign*2,armY,1];
        var elbow=[sign*3,armY-1,3];
        var hand=[sign,armY,4];
        if(pose==='vuon-vai'){
          shoulder=[sign*(armX-1),smokeY-2,1];
          elbow=[sign*(armX+1),smokeY,1];hand=[sign*(armX+2),smokeY+4,1];
        }
        if(pose==='ngu'){
          shoulder=[sign*(armX-1),smokeY-2,1];
          elbow=[sign*armX,smokeY-3,3];hand=[sign*armX,smokeY-4,3];
        }
        tube(arms,shoulder,elbow,armColor,1.2);tube(arms,elbow,hand,armColor,1.2);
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
        if(pose==='vuon-vai'){
          // Hai tay dày hai khối, gốc ngang má, vươn ra khỏi vòm bánh.
          for(var thick=0;thick<2;thick++)for(var deep=0;deep<2;deep++)
            arms.line([sign*(r+thick),faceY-1,deep],
              [sign*(r+4+thick),faceY+5,deep],P.gold);
        }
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
    var armMesh=mesh(arms,root,id==='than-den');if(armMesh)armMesh.userData.part='arms';
    if(pose==='ngu'){
      var sleepTop=id==='rua-cham-rai'?2:(id==='chu-tieu'?r+4:r+2);
      [[r+1,sleepTop-1,2],[r+3,sleepTop+2,0]].forEach(function(c){extra.line([c[0],c[1]+2,c[2]],[c[0]+2,c[1]+2,c[2]],P.blue);extra.line([c[0]+2,c[1]+2,c[2]],[c[0],c[1],c[2]],P.blue);extra.line([c[0],c[1],c[2]],[c[0]+2,c[1],c[2]],P.blue);});
    }
    mesh(extra,root);
    // Thể tích lớn dần theo cấp, camera giữ đúng tỉ lệ chiếm khung.
    root.scale.setScalar([.82,.94,1][k-1]);return root;
  }
  function rebuild(s){
    if(s.group){s.group.traverse(function(o){if(o.isInstancedMesh)o.dispose();});}
    s.group=build(s.pet[0],s.pose,s.level);
    // Lấy tám đỉnh thật của từng voxel, kể cả nét mặt, đầu gật và chữ z.
    s.points=[];s.group.updateMatrixWorld(true);
    s.group.traverse(function(o){if(!o.userData.voxels)return;
      o.userData.voxels.forEach(function(v){[-.5,.5].forEach(function(x){[-.5,.5].forEach(function(y){[-.5,.5].forEach(function(z){
        var p=new THREE.Vector3(v[0]+x,v[1]+y,v[2]+z).applyMatrix4(o.matrixWorld);s.points.push(p);
      });});});});
    });
    s.cameraBounds=rotationBounds(s.points);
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
    raf=0;var dt=Math.min((time-last)/1000,.05);last=time;var animate=!paused;
    states.forEach(function(s){
      if(!s.visible)return;
      if(!s.group)rebuild(s);
      if(!s.dirty&&!animate)return;
      if(animate&&!s.drag)s.angle+=dt*.19;
      s.group.rotation.y=s.angle;
      s.group.position.y=animate?Math.sin(time*.0018)*.16:0;
      fitCamera(s);
      scene.add(s.group);renderer.render(scene,camera);
      s.ctx.clearRect(0,0,128,128);s.ctx.drawImage(renderer.domElement,0,0);scene.remove(s.group);
      s.dirty=false;s.canvas.dataset.goc=String(s.angle*180/Math.PI);s.drawn=true;
    });
    var ready=target?states.find(function(s){return s.pet[0]===target;}).drawn:states.some(function(s){return s.drawn;});
    if(ready)document.documentElement.dataset.sanSang='1';
    if(animate&&states.some(function(s){return s.visible;}))wake();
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
