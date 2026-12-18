/* Chiếu màu dữ liệu voxel bằng canvas có sẵn, không cần WebGL hay tải gói.
 * node chieu-hat-dau.cjs [đường dẫn JPEG]
 * Đây là bản chiếu hình học, không phải ảnh chụp trình duyệt.
 */
const fs=require('node:fs'),vm=require('node:vm'),path=require('node:path');
const {createCanvas}=require('@napi-rs/canvas');
let harness=fs.readFileSync(path.join(__dirname,'kiem-hinh.cjs'),'utf8');
harness=harness.slice(0,harness.indexOf('const symbols='));
harness+=`\nvm.runInContext(fs.readFileSync(path.join(__dirname,'hat-dau.js'),'utf8'),context);context.beanMode=true;globalThis.model=context;`;
const sandbox={require,__dirname};vm.runInNewContext(harness,sandbox);
const model=sandbox.model;
const height=100+model.window.HAT_DAU.pets.length*235;
const canvas=createCanvas(1355,height),ctx=canvas.getContext('2d');
ctx.fillStyle='#f7f3ea';ctx.fillRect(0,0,1355,height);ctx.fillStyle='#3b2f2a';ctx.font='bold 24px Arial';ctx.fillText('Đậu tích phước',24,36);
ctx.font='15px Arial';ctx.fillText('Chiếu voxel: 0°, 25°, 90°, 180°, 270° và hình 64 px. Không phải ảnh chụp WebGL.',24,62);
function cells(root){const out=[];for(const group of root.children)for(const mesh of group.children)for(const v of mesh.userData.voxels||[])out.push([v[0]*group.scale.x,v[1]*group.scale.x,v[2]*group.scale.x,v[3],group.scale.x]);return out;}
function draw(data,angle,x0,y0,size){
  // Cùng khung cố định theo mọi góc, giống công thức camera của renderer.
  const a=angle*Math.PI/180,ca=Math.cos(a),sa=Math.sin(a),ct=Math.cos(.22),st=Math.sin(.22);
  function project(x,y,z){const xx=x*ca+z*sa,zz=-x*sa+z*ca;return [xx,y*ct-zz*st,y*st+zz*ct];}
  let radius=0,lo=Infinity,hi=-Infinity;
  for(const [x,y,z,,s] of data)for(const dx of [-.5,.5])for(const dy of [-.5,.5])for(const dz of [-.5,.5]){const r=Math.hypot(x+dx*s,z+dz*s);radius=Math.max(radius,r);lo=Math.min(lo,(y+dy*s)*ct-r*st-.16);hi=Math.max(hi,(y+dy*s)*ct+r*st+.16);}
  const scale=size*.78/Math.max(radius*2,hi-lo),mid=(lo+hi)/2,faces=[];
  for(const [x,y,z,color,s] of data){
    const verts=[[-1,-1,-1],[1,-1,-1],[1,1,-1],[-1,1,-1],[-1,-1,1],[1,-1,1],[1,1,1],[-1,1,1]].map(v=>project(x+v[0]*s/2,y+v[1]*s/2,z+v[2]*s/2));
    for(const [indices,shade] of [[[4,5,6,7],1],[[0,3,2,1],.88],[[0,4,7,3],.85],[[1,2,6,5],.91],[[3,7,6,2],1.04],[[0,1,5,4],.8]]){
      const pts=indices.map(i=>verts[i]);faces.push({depth:pts.reduce((n,p)=>n+p[2],0)/4,pts,color:'#'+[1,3,5].map(i=>Math.min(255,Math.round(parseInt(color.slice(i,i+2),16)*shade)).toString(16).padStart(2,'0')).join('')});
    }
  }
  for(const f of faces.sort((a,b)=>a.depth-b.depth)){ctx.beginPath();f.pts.forEach((p,i)=>{const x=x0+size/2+p[0]*scale,y=y0+size/2-(p[1]-mid)*scale;i?ctx.lineTo(x,y):ctx.moveTo(x,y);});ctx.closePath();ctx.fillStyle=f.color;ctx.fill();}
}
model.window.HAT_DAU.pets.forEach((p,i)=>{
  const y=90+i*235,data=cells(model.build(p[0],'chao',2));ctx.fillStyle='#3b2f2a';ctx.font='bold 17px Arial';ctx.fillText(p[1],24,y+16);
  [0,25,90,180,270].forEach((angle,j)=>{draw(data,angle,15+j*235,y+20,210);ctx.fillStyle='#77695e';ctx.font='13px Arial';ctx.fillText(angle+'°',30+j*235,y+215);});
  draw(data,0,1225,y+82,64);ctx.fillStyle='#77695e';ctx.font='13px Arial';ctx.fillText('64 px',1239,y+171);
});
const dest=process.argv[2]||path.join(__dirname,'hat-dau-cac-goc.jpg');fs.writeFileSync(dest,canvas.toBuffer('image/jpeg',92));console.log(dest);
