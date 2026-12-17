/* Bảy món cảm ơn, dùng voxel và renderer chung. Không có cấp hay điểm. */
(function () {
  'use strict';
  var pets = [
    ['dau-cam-on','Đậu Cảm Ơn','Chỉ một lời cảm ơn, gửi riêng tới bạn.','#e7f1dc'],
    ['dau-tra-sua','Tặng kèm trà sữa','Một ly ngọt dịu sau ca làm.','#f7e2dc'],
    ['dau-ca-phe','Tặng kèm cà phê','Một tách thơm, cảm ơn bạn hôm nay.','#f1e5d8'],
    ['dau-bua-trua','Tặng kèm bữa trưa mai','Bữa trưa mai, để mình mời nhé.','#fbefcc'],
    ['dau-banh-trang-tron','Tặng kèm bánh tráng trộn','Một bịch bánh tráng trộn, mời bạn cùng vui.','#fbe7d7'],
    ['dau-do-tay','Tặng kèm một lần đỡ ca bận','Ca tới bận, mình cùng đỡ một tay.','#dff4f2'],
    ['dau-mon-khac','Tặng kèm món khác','Một món quà nhỏ, dành riêng cho bạn.','#eee5fa']
  ];
  var colors=['#a9d98c','#e58a7b','#c99a6b','#f2cb5e','#f3ad78','#7fdcec','#c3aae8'];
  function tint(hex, amount) {
    return '#'+[1,3,5].map(function(i){var c=parseInt(hex.slice(i,i+2),16);return Math.round(amount>0?c+(255-c)*amount:c*(1+amount)).toString(16).padStart(2,'0');}).join('');
  }
  function build(id, api) {
    var THREE=api.THREE,voxels=api.voxels,mesh=api.mesh;
    var index=pets.findIndex(function(p){return p[0]===id;});
    if(index<0)throw new Error('Không có hạt đậu: '+id);
    var color=colors[index],dark=tint(color,-.15),light=tint(color,.38);
    var root=new THREE.Group(),body=voxels(),arms=voxels(),sprout=voxels(),fine=voxels(),props=voxels();
    function attach(v,name,scale){var g=new THREE.Group();g.userData.part=name;mesh(v,g,true);g.scale.setScalar(scale||1);root.add(g);return g;}
    function tube(v,a,b,r,c){var n=Math.ceil(Math.hypot(b[0]-a[0],b[1]-a[1],b[2]-a[2])*4);for(var j=0;j<=n;j++){var t=n?j/n:0;v.ball(a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t,a[2]+(b[2]-a[2])*t,r,r,r,c);}}
    // Eo lõm bên phải, đỉnh nghiêng trái. Thân kín một khối như hạt đậu.
    for(var y=-9;y<=9;y++){
      var radius=7.8*Math.sqrt(Math.max(0,1-y*y/96));
      var center=-1.2*Math.sin(y/9*Math.PI/2),dent=1.6*Math.exp(-y*y/9);
      for(var x=-9;x<=9;x++)for(var z=-5;z<=5;z++){
        var dx=x-center+(x>center?dent:0);
        if(dx*dx/(radius*radius)+z*z/(28*(1-y*y/100))<=1){
          var c=color;
          // Bốn đốm elip rời nhau trên vỏ, không đổi dáng thân.
          if((z>=2&&((x+5.5)*(x+5.5)/3.5+(y-5)*(y-5)/5<=1||
              (x+6)*(x+6)/1.8+(y-.5)*(y-.5)/2.3<=1))||
             (z<=-2&&((x-3.5)*(x-3.5)/3.5+(y+1)*(y+1)/5<=1||
              (x+3.5)*(x+3.5)/2.3+(y-5)*(y-5)/1.8<=1)))c=light;
          body.put(x,y,z,c);
        }
      }
    }
    [-1,1].forEach(function(sign){body.ball(sign*2.5,-9.5,.5,1.5,1,2,dark);});
    tube(sprout,[-1,9,0],[-1,11,0],.65,'#689b65');
    sprout.ball(-3,11,0,2,.9,1.1,'#80ba95');sprout.ball(1,12,0,2,1,1.1,'#a9d98c');
    // Nét mặt 1/4 khối, lấp từ mặt thân tới mặt mắt chung để không hở khi xoay.
    var surfaces=new Map();body.cells.forEach(function(v){var key=v[0]+','+v[1];surfaces.set(key,Math.max(surfaces.get(key)===undefined?-Infinity:surfaces.get(key),v[2]));});
    function dot(x,y,c,front){var z=surfaces.get(Math.round(x)+','+Math.round(y));if(z===undefined)return;for(var d=z+.5;d<=(front===undefined?z+.5:Math.max(z+.5,front))+.01;d+=.25)fine.put(x*4,y*4,d*4,c);}
    [-1,1].forEach(function(sign){
      var ex=sign*2.5-.5;
      for(var dx=-3;dx<=3;dx++)for(var dy=-5;dy<=5;dy++)
        if(Math.abs(dx)<3||Math.abs(dy)<4)dot(ex+dx*.25,3.75+dy*.25,'#3b2f2a',4.75);
      for(var hx=-1;hx<=0;hx++)for(var hy=2;hy<=3;hy++)
        dot(ex+hx*.25,3.75+hy*.25,'#ffffff',5);
      var blush=index===1?'#ffc2c8':'#ef7899';
      for(var xx=-4;xx<=4;xx++)for(var yy=-1;yy<=2;yy++)
        if(Math.abs(xx)<4||yy===0||yy===1)dot(ex+sign+xx*.25,1.75+yy*.25,blush);
    });
    // Miệng cười dày nét, dưới mắt và cao hơn các món quà.
    [-1,1].forEach(function(sign){
      for(var my=0;my<2;my++)dot(-.5+sign*.75,2+my*.25,'#3b2f2a');
    });
    for(var smile=-2;smile<=2;smile++)for(var thick=0;thick<2;thick++)
      dot(smile*.25-.5,1.75+thick*.25,'#3b2f2a');
    [-1,1].forEach(function(sign){
      var shoulder=[sign*5,-1,1],elbow=index===5?[sign*8,1,1]:[sign*5,-3,4];
      var hand=index===5?[sign*8,4,1]:[sign*2.8,-3.5,6];
      tube(arms,shoulder,elbow,1.35,dark);tube(arms,elbow,hand,1.35,dark);
      arms.ball(hand[0],hand[1],hand[2],1.6,1.6,1.4,color);
    });
    // Món quà dùng lưới nửa voxel để đọc rõ khi thu nhỏ.
    function box(x1,x2,y1,y2,z1,z2,c){for(var x=x1;x<=x2;x++)for(var y=y1;y<=y2;y++)for(var z=z1;z<=z2;z++)props.put(x,y,z,c);}
    var cream='#fff4e3',pink='#f58fa8',brown='#79513f';
    if(index===0){
      ['..###.###..','.#########.','###########','.#########.','..#######..','...#####...','....###....','.....#.....'].forEach(function(row,iy){for(var ix=0;ix<row.length;ix++)if(row[ix]==='#')box(ix-5,ix-5,-4-iy,-4-iy,12,15,pink);});
      box(-2,-1,-5,-5,16,16,'#ffd4df');
    }else if(index===1){
      box(-4,4,-13,-4,11,16,'#ead0aa');box(-3,3,-14,-14,12,15,'#caab88');
      props.ball(0,-4,13,4.6,3,3,'#fff4e3');box(-4,4,-4,-4,10,17,'#bfe8df');
      [[-2,-12],[2,-12],[0,-10],[-3,-9],[3,-9]].forEach(function(p){props.ball(p[0],p[1],17,.7,.7,.6,brown);});
      tube(props,[2,-3,14],[3,1,14],.65,pink);tube(props,[3,1,14],[5,2,14],.65,pink);
    }else if(index===2){
      props.ball(0,-13,14,6,1,4,'#e4c9a3');box(-4,3,-11,-5,11,16,cream);
      props.ball(0,-11,14,4,2,3,cream);box(-3,2,-4,-4,12,15,brown);
      tube(props,[4,-5,13],[6,-6,13],.75,cream);tube(props,[6,-6,13],[6,-9,13],.75,cream);tube(props,[6,-9,13],[4,-10,13],.75,cream);
      tube(props,[-2,-2,13],[-3,0,13],.55,'#e9dfd2');tube(props,[-3,0,13],[-2,2,13],.55,'#e9dfd2');
      tube(props,[1,-2,13],[2,0,13],.55,'#e9dfd2');
    }else if(index===3){
      // Khay thấp, mặt khay nghiêng ra trước; đáy, viền và vách liền nhau.
      var rim='#a8553c';
      for(var bz=10;bz<=18;bz++){
        var top=-7-Math.round((bz-10)*.5);
        box(-6,6,top-2,top,bz,bz,rim);
        box(-5,-1,top+1,top+1,bz,bz,'#ffffff');
        box(1,5,top+1,top+1,bz,bz,cream);
        box(-6,-6,top+1,top+1,bz,bz,rim);
        box(0,0,top+1,top+1,bz,bz,rim);
        box(6,6,top+1,top+1,bz,bz,rim);
        if(bz===10||bz===18)box(-6,6,top+1,top+1,bz,bz,rim);
      }
      props.put(-3,-8,14,'#3b2f2a');
      props.ball(3,-9,16,1.5,.8,1,'#f3c34c');
      props.ball(3,-6,12,1.5,1,1.2,'#55985b');
      props.ball(2,-6,12,1,1,1,'#73b76a');
      props.ball(4,-6,12,1,1,1,'#73b76a');
      tube(props,[-6,-11,20],[6,-11,20],.5,brown);
      tube(props,[-6,-13,20],[6,-13,20],.5,brown);
    }else if(index===4){
      // Túi mở loe, đáy thu nhỏ. Viền mỏng và nếp sáng gợi nilon trong.
      var bag='#f7efe2',rice='#eba04f',mango='#b9d66b',herb='#4f9a5b';
      for(var by=-14;by<=-5;by++){
        var bw=3+Math.floor((by+14)/3);
        box(-bw,bw,by,by,11,16,'#f3d4a9');
        box(-bw,-bw,by,by,10,17,bag);box(bw,bw,by,by,10,17,bag);
        box(-bw,bw,by,by,10,10,bag);
      }
      box(-3,3,-15,-15,11,16,bag);
      // Các sợi đan chéo hiện qua mặt túi và ló cao khỏi miệng.
      [[-5,-6,4,-12],[-4,-11,5,-7],[-3,-4,3,-10],[-5,-9,4,-5],[-2,-13,5,-9],[-4,-7,1,-3],[0,-12,4,-3],[-5,-4,2,-8]].forEach(function(p){
        tube(props,[p[0],p[1],17],[p[2],p[3],17],.55,rice);
      });
      [[-4,-5,2,-8],[-2,-10,4,-7]].forEach(function(p){
        tube(props,[p[0],p[1],18],[p[2],p[3],18],.5,mango);
      });
      // Hai mép bung không bít phần nhân bên trong.
      tube(props,[-6,-5,11],[-7,-3,12],.55,bag);
      tube(props,[6,-5,11],[7,-3,12],.55,bag);
      tube(props,[-6,-6,18],[-4,-14,18],.5,bag);
      tube(props,[6,-6,18],[3,-14,18],.5,bag);
      [[-4,-4],[4,-8]].forEach(function(p){props.ball(p[0],p[1],19,.7,.7,.5,herb);});
      props.ball(3,-4,18,1.8,2,1,'#fffdf5');
      props.ball(3,-4,19,1,1,.5,'#f6c64e');
      [[-3,-9],[1,-11],[4,-7]].forEach(function(p){props.put(p[0],p[1],19,'#d8483e');});
      tube(props,[-2,-9,12],[7,1,12],.5,'#c79757');
      tube(props,[2,-9,13],[-7,0,13],.5,'#d8b77d');
    }else if(index===6){
      // Hộp quà kem thấp, nơ hồng và trái tim nhỏ trên nắp.
      box(-5,5,-13,-7,11,17,cream);
      box(-6,6,-7,-6,10,18,'#f7e5cb');
      box(-1,1,-13,-6,18,18,pink);
      box(-1,1,-5,-5,10,18,pink);
      box(-5,5,-10,-9,18,18,pink);
      tube(props,[-1,-5,14],[-4,-3,14],.65,pink);
      tube(props,[-4,-3,14],[-4,-5,14],.65,pink);
      tube(props,[-4,-5,14],[0,-5,14],.65,pink);
      tube(props,[1,-5,14],[4,-3,14],.65,pink);
      tube(props,[4,-3,14],[4,-5,14],.65,pink);
      tube(props,[4,-5,14],[0,-5,14],.65,pink);
      ['##.##','#####','.###.','..#..'].forEach(function(row,iy){
        for(var ix=0;ix<row.length;ix++)if(row[ix]==='#')props.put(ix-2,-2-iy,19,pink);
      });
    }else{
      body.cells.forEach(function(v){if(v[1]===6||v[1]===7){var key=v[0]+','+v[1];if(v[2]===surfaces.get(key)||v[2]<-2)body.put(v[0],v[1],v[2],'#bdeedd');}});
      sprout.ball(5,6,-2,1,1.5,1,'#bdeedd');
    }
    attach(body,'body');attach(arms,'arms');attach(sprout,'sprout');attach(fine,'features',.25);attach(props,'props',.5);
    return root;
  }
  window.HAT_DAU={pets:pets,build:build};
})();
