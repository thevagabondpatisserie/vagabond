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
      var hit=pose==='go',dy=hit?-.6:0,wood='#d08b4a',edge='#e5ab6c',ink='#a8652f';
      // Mọi tọa độ hình học dùng đơn vị gốc; lưới nhỏ nửa đơn vị.
      function dot(p,x,y,z,c){p.v.put(x*2,y*2,z*2,c);}
      function radius(x){if(x>=-3)return Math.sqrt(Math.max(0,144-(x-3)*(x-3)));var t=(x+15)/12;return 3+(Math.sqrt(108)-3)*t*t;}
      function smile(x){return -3+2.5*Math.pow(Math.max(0,(15-x)/19),2);}
      var shell=part('body',.5);
      for(var x=-15;x<=15;x+=.5)for(var y=-11;y<=13;y+=.5)for(var z=-12;z<=12;z+=.5){
        var r=radius(x),rr=Math.hypot(y-1,z);if(rr>r)continue;
        var radial=Math.hypot(x-3,y-1,z),depth=12-radial;
        var cut=(x>=-4&&Math.abs(y-smile(x))<=1.3)||((x+4)*(x+4)+(y+.5)*(y+.5)<=2.6*2.6);
        if(cut&&depth<4)continue;
        var c=cut?'#4a2414':y<-6?'#b87338':wood;
        if(!cut&&x>=-4&&Math.abs(Math.abs(y-smile(x))-1.6)<.26&&depth<.7)c=edge;
        if(!cut&&y>10.2+.7*Math.sin(x*.16)&&z>1&&z<6)c=edge;
        dot(shell,x,y,z,c);
      }
      // Nét liền bám theo mặt gỗ, không thêm nhiễu ngẫu nhiên.
      function skin(p,x,y,sign,c){var z=Math.sqrt(Math.max(0,radius(x)*radius(x)-(y-1)*(y-1)));dot(p,x,y,sign*(z+.1),c);}
      for(var sign of [-1,1]){
        for(var q=0;q<=180;q++){var t=q/180*Math.PI*3,r=2.5*q/180;for(var w=-.25;w<=.25;w+=.25)skin(shell,-7+(r+w)*Math.cos(t),3+(r+w)*Math.sin(t),sign,ink);}
        for(var row=0;row<2;row++)for(var col=0;col<3;col++)for(var q=0;q<=30;q++){var t=q*Math.PI/30;skin(shell,-13+col*1.4+.85*Math.cos(t),row*2-.8-.8*Math.sin(t),sign,ink);}
        for(var line=0;line<3;line++)for(var q=0;q<120;q++){var xx=-3+q*.12;skin(shell,xx,-5.2-line*1.2+.55*Math.sin(q/50),sign,'#c78547');}
      }
      done(shell);shell.g.position.y=dy;
      var tail=part('tail',.5);
      function duoi(x,y){var d=-14.5-x,v=Math.abs(y-1.5-d*.12),cao=2.8+d*.62,hom=Math.max(0,(d-3.5)*.75);return d>=0&&v<=cao&&v>=hom&&Math.hypot(d-1,v*.55)<=8.4;}
      for(var x=-23;x<=-14.5;x+=.5)for(var y=-8;y<=11;y+=.5)for(var z=-1.5;z<=1.5;z+=.5){
        var inside=duoi(x,y)&&(Math.abs(z)<1.5||(duoi(x-.5,y)&&duoi(x,y+.5)&&duoi(x,y-.5)));
        if(inside)dot(tail,x,y,z,wood);
      }
      for(var sign of [-1,1])for(var l of [-1,1])for(var line=0;line<2;line++)for(var q=0;q<=48;q++){
        var d=1+q*.125,xx=-14.5-d,yy=1.5+d*.12+l*(line?1.9+d*.42:.9+d*.6*.62+Math.max(0,(d-3.5)*.4));if(duoi(xx-.5,yy)&&duoi(xx,yy+.5)&&duoi(xx,yy-.5))dot(tail,xx,yy,sign*1.5,ink);
      }
      done(tail);tail.g.position.y=dy+(hit?1:0);
      var fins=part('fins',.5);
      for(var sign of [-1,1])for(var q=0;q<=40;q++){var a=q*Math.PI/80;for(var r=0;r<=3;r+=.25)skin(fins,-5-r*Math.sin(a),-4-r*Math.cos(a),sign,q%10===0?ink:wood);}done(fins);fins.g.position.y=dy;
      var features=part('features',.5);
      function patch(sign,angle,cy,w,h,color,closed){
        for(var u=-w/2;u<=w/2;u+=.125)for(var v=-h/2;v<=h/2;v+=.125){
          if(closed?Math.abs(v-(.8-1.6*Math.pow(u/(w/2),2)))>.35:u*u/(w*w/4)+v*v/(h*h/4)>1)continue;
          var y=cy+v,a=sign*angle+u/12,rr=Math.sqrt(144-(y-1)*(y-1))+.22;
          dot(features,3+rr*Math.cos(a),y,rr*Math.sin(a),color);
        }
      }
      [-1,1].forEach(function(sign){patch(sign,50*Math.PI/180,3.6,hit?5:4.4,5.6,'#3b2f2a',hit);if(!hit){patch(sign,50*Math.PI/180-sign*.05,4.8,1.7,1.7,'#ffffff',false);patch(sign,50*Math.PI/180+sign*.07,2.2,.8,.8,'#ffffff',false);}patch(sign,78*Math.PI/180,1.6,3.6,2,pink,false);});done(features);features.g.position.y=dy;
      var cushion=part('cushion',.5);
      for(var x=-10;x<=12;x+=.5)for(var y=-12.25;y<=-10.25;y+=.5)for(var z=-11;z<=11;z+=.5){
        var rr=Math.hypot(x-1,z);if(rr>10+Math.sqrt(Math.max(0,1-Math.pow((y+11.25)/1.25,2))))continue;if(Math.abs(y+11.25)>1.25)continue;
        dot(cushion,x,y,z,Math.abs(y+11.25)<.26&&rr>10.3?'#e8c15f':'#8f2f45');
      }done(cushion);cushion.g.position.y=-.25;
      // Trục xoay tại đuôi cán, đầu chày bổ theo cung tròn.
      var mallet=part('mallet',.5),angle=40*Math.PI/180;
      var hx=-8,hy=18,px=hx+16*Math.cos(angle),py=hy+16*Math.sin(angle);
      tube(mallet.v,[-32*Math.cos(angle),-32*Math.sin(angle),0],[0,0,0],1.6,'#b87338');
      mallet.v.ball(-32*Math.cos(angle),-32*Math.sin(angle),0,5,4,4,'#d8485e');
      for(var q=0;q<100;q++){var t=q*Math.PI/50;mallet.v.put(-28*Math.cos(angle)+1.8*Math.cos(t),-28*Math.sin(angle),1.8*Math.sin(t),'#e8c15f');}
      done(mallet);mallet.g.position.set(px,py,0);mallet.g.userData.pivot=[px,py,0];
      // Góc gõ đưa đầu chày xuống mặt cầu.
      mallet.g.rotation.z=hit?.58:0;
      if(hit){var sound=part('sound',.5);for(var ring=0;ring<3;ring++)for(var q=0;q<180;q++){var t=q*Math.PI/90,r=7+ring*3;dot(sound,3+r*Math.cos(t),13+r*Math.sin(t),-14,'#e8c15f');}done(sound);}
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
    var pose=s.queue?(bead?'lan':(elapsed<60?'nghi':elapsed<260?'go':'nghi')):'nghi',step=s.queue&&bead?Math.min(3,Math.floor(elapsed/125)):0;
    var changed=pose!==s.pose||step!==s.step||s.lastTurn!==s.turn;s.pose=pose;s.step=step;s.lastTurn=s.turn;if(!s.queue)s.started=null;return changed;
  }
  function bounds(id){return id==='lan-chuoi'?{minX:-23,maxX:23,minY:-29,maxY:37}:{minX:-26,maxX:30,minY:-17,maxY:38};}
  window.TINH_TAM={viewAngle:-.27,bounds:bounds,pets:pets,build:build,controls:controls,tick:tick,toggleSound:function(){muted=!muted;return muted;}};
})();
