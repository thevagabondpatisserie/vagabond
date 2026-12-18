const fs=require('node:fs'),vm=require('node:vm'),path=require('node:path');
// Chiếu màu SVG tự chứa, không cần cài thư viện, không tạo PNG hoặc JPEG.
const pieces=[];
const ctx={fillStyle:'',font:'',fillRect(x,y,w,h){pieces.push(`<rect x="${x}" y="${y}" width="${w}" height="${h}" fill="${this.fillStyle}"/>`);},fillText(t,x,y){pieces.push(`<text x="${x}" y="${y}" fill="${this.fillStyle}" style="font:${this.font}">${t}</text>`);},beginPath(){this.points=[];},moveTo(x,y){this.points.push([x,y]);},lineTo(x,y){this.points.push([x,y]);},closePath(){},fill(){pieces.push(`<polygon points="${this.points.map(p=>p.map(n=>n.toFixed(2)).join(',')).join(' ')}" fill="${this.fillStyle}"/>`);}};
let harness=fs.readFileSync(path.join(__dirname,'kiem-hinh.cjs'),'utf8');
harness=harness.slice(0,harness.indexOf('const symbols='));
harness+=`\nvm.runInContext(fs.readFileSync(path.join(__dirname,'tinh-tam.js'),'utf8'),context);context.calmMode=true;globalThis.model=context;`;
const sandbox={require,__dirname};vm.runInNewContext(harness,sandbox);
const model=sandbox.model;
const height=100+4*235;

ctx.fillStyle='#f7f3ea';ctx.fillRect(0,0,1140,height);ctx.fillStyle='#3b2f2a';ctx.font='bold 24px Arial';ctx.fillText('Tịnh tâm',24,36);
ctx.font='15px Arial';ctx.fillText('Chiếu voxel: 0°, 25°, 90°, 335° và hình 64 px. Không phải ảnh chụp WebGL.',24,62);
function cells(root){const out=[];function visit(o,chain){const next=[o,...chain];for(const v of o.userData.voxels||[]){let p=v.slice(0,3),size=1;for(const g of next){p=p.map((n,i)=>n*g.scale.x+g.position[['x','y','z'][i]]);size*=g.scale.x;}out.push([...p,v[3],size]);}o.children.forEach(c=>visit(c,next));}visit(root,[]);return out;}
function draw(data,angle,x0,y0,size,id){
  // Cùng khung cố định theo mọi góc, giống công thức camera của renderer.
  const a=angle*Math.PI/180,ca=Math.cos(a),sa=Math.sin(a),ct=Math.cos(.22),st=Math.sin(.22);
  function project(x,y,z){const xx=x*ca+z*sa,zz=-x*sa+z*ca;return [xx,y*ct-zz*st,y*st+zz*ct];}
  let radius=0,lo=Infinity,hi=-Infinity;
  for(const [x,y,z,,s] of data)for(const dx of [-.5,.5])for(const dy of [-.5,.5])for(const dz of [-.5,.5]){const r=Math.hypot(x+dx*s,z+dz*s);radius=Math.max(radius,r);lo=Math.min(lo,(y+dy*s)*ct-r*st-.16);hi=Math.max(hi,(y+dy*s)*ct+r*st+.16);}
  const b=model.window.TINH_TAM.bounds(id),bounds=[b.minX,b.maxX,b.minY,b.maxY];
  const scale=size*.78/Math.max(bounds[1]-bounds[0],bounds[3]-bounds[2]),mid=(bounds[2]+bounds[3])/2,faces=[];
  const key=(x,y,z,s)=>[x,y,z,s].map(n=>n.toFixed(5)).join(',');
  const occupied=new Set(data.map(v=>key(v[0],v[1],v[2],v[4])));
  for(const [x,y,z,color,s] of data){
    const verts=[[-1,-1,-1],[1,-1,-1],[1,1,-1],[-1,1,-1],[-1,-1,1],[1,-1,1],[1,1,1],[-1,1,1]].map(v=>project(x+v[0]*s/2,y+v[1]*s/2,z+v[2]*s/2));
    for(const [indices,shade] of [[[4,5,6,7],1],[[0,3,2,1],.88],[[0,4,7,3],.85],[[1,2,6,5],.91],[[3,7,6,2],1.04],[[0,1,5,4],.8]]){
      const normal=indices[0]===4?[0,0,1]:indices[0]===1?[1,0,0]:indices[0]===3?[0,1,0]:indices[1]===3?[0,0,-1]:indices[1]===4?[-1,0,0]:[0,-1,0];
      if(project(...normal)[2]<=0||occupied.has(key(x+normal[0]*s,y+normal[1]*s,z+normal[2]*s,s)))continue;
      const pts=indices.map(i=>verts[i]);faces.push({depth:pts.reduce((n,p)=>n+p[2],0)/4,pts,color:'#'+[1,3,5].map(i=>Math.min(255,Math.round(parseInt(color.slice(i,i+2),16)*shade)).toString(16).padStart(2,'0')).join('')});
    }
  }
  for(const f of faces.sort((a,b)=>a.depth-b.depth)){ctx.beginPath();f.pts.forEach((p,i)=>{const x=x0+size/2+p[0]*scale,y=y0+size/2-(p[1]-mid)*scale;i?ctx.lineTo(x,y):ctx.moveTo(x,y);});ctx.closePath();ctx.fillStyle=f.color;ctx.fill();}
}
let row=0;
model.window.TINH_TAM.pets.forEach(p=>{for(const pose of ['nghi',p[0]==='lan-chuoi'?'lan':'go']){
  const y=90+row++*235,data=cells(model.build(p[0],pose,2,0,0));ctx.fillStyle='#3b2f2a';ctx.font='bold 17px Arial';ctx.fillText(p[1]+' / '+pose,24,y+16);
  [0,25,90,335].forEach((angle,j)=>{draw(data,angle,15+j*235,y+20,210,p[0]);ctx.fillStyle='#77695e';ctx.font='13px Arial';ctx.fillText(angle+'°',30+j*235,y+215);});
  draw(data,0,1010,y+82,64,p[0]);ctx.fillStyle='#77695e';ctx.font='13px Arial';ctx.fillText('64 px',1010,y+171);
}});
const dest=process.argv[2]||path.join(__dirname,'tinh-tam-cac-goc.html');
fs.writeFileSync(dest,'<!doctype html><html lang="vi"><meta charset="utf-8"><title>Tịnh tâm: chiếu màu</title><body style="margin:0;background:#f7f3ea"><svg xmlns="http://www.w3.org/2000/svg" width="1140" height="'+height+'" viewBox="0 0 1140 '+height+'">'+pieces.join('')+'</svg></body></html>');console.log(dest);
