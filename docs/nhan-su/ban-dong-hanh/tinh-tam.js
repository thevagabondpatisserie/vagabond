/* Hai khoảng lặng nhỏ. Dữ liệu voxel độc lập với các bộ đã duyệt. */
(function(){
  'use strict';
  var pets=[['lan-chuoi','Lần chuỗi tịnh tâm','Chạm một hạt, trở về một hơi thở.','#f2e2d4'],['go-mo','Gõ mõ tịnh khẩu','Lắng nghe một tiếng, giữ một nụ cười.','#f8e4cc']];
  function build(id,api,pose,step,turn){
    var root=new api.THREE.Group(),wood='#c8935f',dark='#a56f4d',light='#e0b184',pink='#f58fa8',gold='#f6d27a';
    function part(name,scale){var v=api.voxels(),g=new api.THREE.Group();g.userData.part=name;g.scale.setScalar(scale||1);root.add(g);return {v:v,g:g};}
    function done(p){api.mesh(p.v,p.g,true);return p.g;}
    function tube(v,a,b,r,c){var n=Math.ceil(Math.hypot(b[0]-a[0],b[1]-a[1],b[2]-a[2])*4);for(var i=0;i<=n;i++){var t=i/(n||1);v.ball(a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t,a[2]+(b[2]-a[2])*t,r,r,r,c);}}
    function face(body,cy,closed,zfront){
      var p=part('features',.25),surface=new Map();body.cells.forEach(function(v){var k=v[0]+','+v[1];surface.set(k,Math.max(surface.get(k)===undefined?-Infinity:surface.get(k),v[2]));});
      function dot(x,y,c){var z=surface.get(Math.round(x)+','+Math.round(y));if(z===undefined)return;for(var d=z*4+2;d<=Math.max(z*4+2,zfront*4);d++)p.v.put(x*4,y*4,d,c);}
      [-1,1].forEach(function(s){var ex=s*2.5;
        for(var x=-4;x<=4;x++)for(var y=-6;y<=6;y++)if(closed?y===Math.round(x*x/6)-2:(Math.abs(x)<4||Math.abs(y)<5))dot(ex+x/4,cy+y/4,'#3b2f2a');
        if(!closed)for(var hx=-1;hx<=0;hx++)for(var hy=2;hy<=3;hy++)dot(ex+hx/4,cy+hy/4,'#ffffff');
        for(var bx=-3;bx<=3;bx++)for(var by=0;by<3;by++)dot(ex+s*.75+bx/4,cy-1.75+by/4,pink);
      });
      for(var mx=-3;mx<=3;mx++)for(var my=0;my<2;my++)dot(mx/4,cy-1.75+(Math.abs(mx)===3?.25:0)+my/4,'#3b2f2a');done(p);
    }
    if(id==='lan-chuoi'){
      // Chu kỳ màu gồm hai nấc. Bước 4 nối về bước 0 của nấc kế.
      var phase=((Number(turn)||0)+(Number(step)||0)/4)%2;
      var cord=part('cord');for(var c=0;c<720;c++){var ca=c*Math.PI/360;cord.v.put(19.6*Math.sin(ca),13+20.1*Math.cos(ca),0,gold);}done(cord);
      for(var i=0;i<18;i++){
        var a=(i+phase)*Math.PI*2/18,p=part('bead-'+i);
        p.v.ball(0,0,0,2.35,2.35,2.35,i%2?dark:wood);p.v.put(-1,1,1,light);
        var g=done(p);g.position.set(19.6*Math.sin(a),13+20.1*Math.cos(a),0);
      }
      var body=part('body');body.v.ball(0,-8,1,7.2,6.5,5.5,light);done(body);face(body.v,-7,pose==='lan',6.5);
      var arms=part('arms');[-1,1].forEach(function(s){tube(arms.v,[s*6,-7,2],[s*8.5,-3,1],1,dark);arms.v.ball(s*8.5,-3,1,1.4,1.4,1.4,dark);arms.v.ball(s*8.5,-2.5,2,1,.7,.7,wood);});done(arms);
      var tassel=part('tassel',.5);tassel.v.ball(.5,-29,2,3,2,2.5,gold);
      // Cổ 2 khối, chân xoè 5 khối; từng sợi kết thúc so le.
      for(var ty=-31;ty>=-46;ty--){
        var width=4+2*Math.min(3,Math.floor((-31-ty)/4));
        for(var tx=1-width/2;tx<=width/2;tx++){
          var end=-44-(Math.abs(tx)%3);if(ty<end)continue;
          for(var tz=-1;tz<=4;tz++)tassel.v.put(tx,ty,tz,tx%2===0?'#ffc2d3':pink);
        }
      }
      done(tassel);
      // Sen cài ngay đỉnh hạt cái, lòng vòng để trống.
      var lotus=part('lotus',.5);
      [-1,1].forEach(function(s){lotus.v.ball(s*4,-2,3,2.5,2.8,2,pink);lotus.v.ball(s*2,-.5,3,2,3,2,'#ffc2d3');});
      lotus.v.ball(0,1,3,1.7,3,2,'#ffadc5');lotus.v.ball(0,-4,3,6.5,1,2,'#80ba95');done(lotus);
      // Phóng cả cụm hạt cái quanh cổ để mắt và nụ cười còn rõ ở canvas 128 px; tua hạ theo cằm.
      root.children.forEach(function(g){var n=g.userData.part;if(['body','features','arms','lotus'].includes(n)){g.scale.setScalar(g.scale.x*1.45);g.position.y+=-5*(1-1.45);}if(n==='tassel')g.position.y-=3.6;});
    }else if(id==='go-mo'){
      var hit=pose==='go',dy=hit?-.5:0;
      var cushion=part('cushion');
      cushion.v.ball(.5,-10,0,12,1.4,9,'#a8dccb');
      // Cánh sen chỉ viền quanh gối, không xếp thành các tầng ngang.
      for(var petal=0;petal<10;petal++){var pa=petal*Math.PI/5;cushion.v.ball(.5+10*Math.cos(pa),-10,7*Math.sin(pa),2,1,2,'#f7c3d0');}
      done(cushion);
      var shell=part('body');
      // Thân 20 x 18 khối, bụng dưới nở và vai thu. Chiều sâu giữ tròn ở góc cạnh.
      for(var x=-9;x<=10;x++)for(var y=-8;y<=9;y++)for(var z=-9;z<=9;z++){
        var yy=(y-.5)/9,rx=y>1?9.8-(y-1)*.12:10;
        if(Math.pow((x-.5)/rx,2)+yy*yy+Math.pow(z/9,2)<=1)
          shell.v.put(x,y,z,'#b9633f');
      }
      function front(x,y){var z=-Infinity;shell.v.cells.forEach(function(v){if(v[0]===x&&v[1]===y)z=Math.max(z,v[2]);});return z;}
      // Vệt sáng bầu dục 4 x 5 ở vai trái, chỉ tô mặt vỏ.
      for(var lx=-7;lx<=-4;lx++)for(var ly=3;ly<=7;ly++)if(Math.pow((lx+5.5)/2,2)+Math.pow((ly-5)/2.5,2)<=1){
        var lz=front(lx,ly);if(Number.isFinite(lz))shell.v.put(lx,ly,lz,'#d5855c');
      }
      // Khe cong một khối, dưới khe còn ba hàng gỗ nâu đỏ.
      for(var sx=-7;sx<=8;sx++){var sy=-5+Math.round(2*Math.pow((sx-.5)/7.5,2));shell.v.put(sx,sy,front(sx,sy),'#5a2c1c');}
      [-7,8].forEach(function(cx){for(var hx=-1;hx<=1;hx++)for(var hy=-1;hy<=1;hy++){if(Math.abs(hx)+Math.abs(hy)>1)continue;var z=front(cx+hx,-3+hy);if(Number.isFinite(z))shell.v.put(cx+hx,-3+hy,z,'#5a2c1c');}});
      done(shell);face(shell.v,3,hit,9.5);
      var handle=part('handle',.5);
      for(var h=0;h<=48;h++){var a=h/48*Math.PI;handle.v.ball(1+6.5*Math.cos(a),19+6*Math.sin(a),0,1.4,1.4,2,'#8f4a30');}
      [-1,1].forEach(function(s){handle.v.ball(1+s*6,19,0,2,2,2,'#8f4a30');handle.v.ball(1+s*6,19,2,1,1,.5,'#d5855c');});done(handle);
      // Vân mây 5 x 5 ô, bám lớp vỏ nên còn đọc được khi xoay.
      var curls=part('curls',.5),cloud=[[0,0],[1,0],[2,0],[2,1],[2,2],[1,2],[0,2],[-1,2],[-2,1],[-2,0],[-2,-1],[-1,-2],[0,-2],[1,-2]];
      [-1,1].forEach(function(s){cloud.forEach(function(p,i){var q=cloud[Math.max(0,i-1)];
        var ax=s*(6+p[0]),ay=1+p[1],bx=s*(6+q[0]),by=1+q[1];
        var n=Math.ceil(Math.hypot(ax-bx,ay-by)*8);for(var j=0;j<=n;j++){var t=j/(n||1),xx=bx+(ax-bx)*t,yy=by+(ay-by)*t,zz=front(Math.round(xx),Math.round(yy));if(Number.isFinite(zz))curls.v.ball(xx*2,yy*2,zz*2+1,.7,.7,.7,gold);}
      });});done(curls);
      var arm=part('arms');tube(arm.v,[8,0,5],[11,1,8],1,dark);arm.v.ball(11,1,8,1.3,1.3,1.3,light);done(arm);
      var mallet=part('mallet',.5),end=hit?[7,6,5]:[13,12,5];
      tube(mallet.v,[22,2,16],end.map(function(v){return v*2;}),1.8,light);
      mallet.v.ball(end[0]*2,end[1]*2,end[2]*2,4.8,4.8,4.8,'#d8485e');
      mallet.v.ball(end[0]*2-1,end[1]*2+2,end[2]*2+3,2,1.2,1.2,'#f7c3d0');done(mallet);
      if(hit){var sound=part('sound',.5);for(var arc=0;arc<3;arc++)for(var t=0;t<=48;t++){
        var a=.15+t*.023,r=5+arc*3;sound.v.ball(13+r*Math.cos(a),12+r*Math.sin(a),5,.65,.65,.65,gold);
      }done(sound);}
      // Nhún chung để giữ quai, mặt, khe và vân cùng gắn trên vỏ.
      if(dy)root.children.forEach(function(g){if(['body','features','handle','curls'].indexOf(g.userData.part)>=0)g.position.y=dy;});
    }else throw Error('Không có hình Tịnh tâm: '+id);
    return root;
  }
  // Chỉ khởi tạo âm thanh từ thao tác chủ động; âm ngắn, giảm nhanh như mõ gỗ.
  var audio,muted=false;
  function sound(){if(muted)return;try{var A=window.AudioContext||window.webkitAudioContext;if(!A)return;audio=audio||new A();audio.resume().catch(function(){});var now=audio.currentTime;[180,287,413].forEach(function(f,i){var o=audio.createOscillator(),g=audio.createGain();o.type='sine';o.frequency.setValueAtTime(f,now);g.gain.setValueAtTime(.0001,now);g.gain.exponentialRampToValueAtTime(.16/(i+1),now+.004);g.gain.exponentialRampToValueAtTime(.0001,now+.22);o.connect(g);g.connect(audio.destination);o.start(now);o.stop(now+.24);o.onended=function(){o.disconnect();g.disconnect();};});}catch(e){/* Thiết bị không hỗ trợ âm thanh vẫn dùng được hình. */}}
  function controls(s,host,changed,reduced){
    s.step=s.step||0;s.turn=s.turn||0;s.count=0;s.queue=0;
    var b=document.createElement('button');b.type='button';b.className='action';b.textContent=s.pet[0]==='lan-chuoi'?'Lần một hạt':'Gõ một tiếng';host.appendChild(b);
    var count=document.createElement('p');count.className='count';count.setAttribute('aria-live','polite');count.textContent=s.pet[0]==='lan-chuoi'?'0 hạt':'0 tiếng';host.appendChild(count);
    b.onclick=function(){var bead=s.pet[0]==='lan-chuoi';s.count++;count.textContent=s.count+(bead?' hạt':' tiếng');if(!bead)sound();if(reduced()){s.turn++;s.step=0;s.pose=bead?'lan':'go';s.holdUntil=performance.now()+(bead?500:400);s.queue=0;s.started=null;changed();return;}s.queue++;changed();};
  }
  function tick(s,time,reduced){
    if(s.holdUntil){if(time<s.holdUntil)return false;s.holdUntil=0;s.pose='nghi';return true;}
    if(!s.queue)return false;
    if(reduced){s.turn+=s.queue;s.queue=0;s.started=null;s.pose='nghi';s.step=0;return true;}
    var bead=s.pet[0]==='lan-chuoi',duration=bead?500:400;
    if(s.started==null)s.started=time;
    var elapsed=time-s.started;
    while(elapsed>=duration&&s.queue){s.queue--;s.turn++;s.started+=duration;elapsed=time-s.started;}
    var pose=s.queue?(bead?'lan':(elapsed<100?'nghi':elapsed<260?'go':'nghi')):'nghi',step=s.queue&&bead?Math.min(3,Math.floor(elapsed/125)):0;
    var changed=pose!==s.pose||step!==s.step||s.lastTurn!==s.turn;s.pose=pose;s.step=step;s.lastTurn=s.turn;if(!s.queue)s.started=null;return changed;
  }
  function bounds(id){return id==='lan-chuoi'?{minX:-23,maxX:23,minY:-29,maxY:37}:{minX:-14,maxX:14,minY:-12,maxY:16};}
  window.TINH_TAM={bounds:bounds,pets:pets,build:build,controls:controls,tick:tick,toggleSound:function(){muted=!muted;return muted;}};
})();
