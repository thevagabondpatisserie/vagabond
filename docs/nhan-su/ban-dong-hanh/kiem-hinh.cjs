/* Kiểm dữ liệu voxel và chiếu lưới chữ, không cần trình duyệt hay thư viện ngoài. */
const fs = require('node:fs');
const vm = require('node:vm');
const path = require('node:path');
const source = fs.readFileSync(path.join(__dirname, 'nhan-vat.js'), 'utf8');
new vm.Script(source);
class Group {
  constructor() {
    this.children=[]; this.userData={}; this.rotation={x:0,y:0,z:0};
    this.position={x:0,y:0,z:0,set(x,y,z){Object.assign(this,{x,y,z});}};
    this.scale={x:1,y:1,z:1,setScalar(s){this.x=this.y=this.z=s;}};
  }
  add(o){this.children.push(o);}
}
class InstancedMesh extends Group {
  constructor(){super();this.instanceMatrix={};this.instanceColor={};}
  setMatrixAt(){} setColorAt(){}
}
class Matrix4 { makeTranslation(){} }
class Color { set(){return this;} multiplyScalar(){return this;} }
const context={THREE:{Group,InstancedMesh,Matrix4,Color},Map,Math,Number,geometry:{},material:{}};
vm.createContext(context);
vm.runInContext(source.slice(source.indexOf('  var P ='),source.indexOf('  var hash ='))+
  source.slice(source.indexOf('  function voxels()'),source.indexOf('  function rebuild('))+
  source.slice(source.indexOf('  function fitCamera('),source.indexOf('  function wake(')),context);
function transform(p,o){
  let [x,y,z]=p.map((v,i)=>v*o.scale[['x','y','z'][i]]);
  let c=Math.cos(o.rotation.x),s=Math.sin(o.rotation.x); [y,z]=[y*c-z*s,y*s+z*c];
  c=Math.cos(o.rotation.z);s=Math.sin(o.rotation.z);[x,y]=[x*c-y*s,x*s+y*c];
  return [x+o.position.x,y+o.position.y,z+o.position.z];
}
function collect(root){
  const cells=[],corners=[];
  function visit(o,parents){
    const chain=[o,...parents];
    for(const v of o.userData.voxels||[]){
      const conv=p=>chain.reduce((a,b)=>transform(a,b),p);
      cells.push([...conv(v.slice(0,3)),v[3]]);
      for(const x of [-.5,.5])for(const y of [-.5,.5])for(const z of [-.5,.5]){
        const a=conv([v[0]+x,v[1]+y,v[2]+z]);corners.push({x:a[0],y:a[1],z:a[2]});
      }
    }
    o.children.forEach(c=>visit(c,chain));
  }
  visit(root,[]);return {cells,corners};
}
const symbols={'#3b2f2a':'O','#fff4e3':'.','#f9b7b0':'+','#f3cfa8':'S','#f7b6c8':'P','#dc88a6':'p','#f5d2bc':'F','#bdeedd':'L','#80ba95':'l','#528964':'H','#a56f4d':'B','#c8935f':'b','#e8bf91':'t','#f6d27a':'G','#f9e5ac':'M','#e6cb86':'o','#d8aa62':'b','#a9744f':'B','#52d8f0':'Z'};
function project(cells,angle){
  const grid=new Map(),c=Math.cos(angle),s=Math.sin(angle);
  for(const [x,y,z,color] of cells){
    const xx=Math.round(x*c+z*s),yy=Math.round(y),depth=-x*s+z*c;
    const key=xx+','+yy,old=grid.get(key);
    if(!old||depth>old.depth)grid.set(key,{depth,char:symbols[color]||'?'});
  }
  const out=[];
  for(let y=15;y>=-12;y--){let row='';for(let x=-15;x<=15;x++)row+=(grid.get(x+','+y)||{}).char||' ';out.push(row);}
  return out;
}
function checkCroissant(level){
  const root=context.build('banh-sung-bo','chao',level);
  const shell=root.children.find(o=>o.children.some(c=>c.userData.voxels));
  const data=shell.children[0].userData.voxels;
  const map=new Map(data.map(v=>[v.slice(0,3).join(','),v[3]]));
  const grooves=data.filter(v=>v[3]==='#c8935f');
  if(!grooves.length)throw Error('Mất rãnh bánh');
  for(const [x,y,z,color] of data){
    if(map.get([-x,y,z].join(','))!==color)throw Error('Vỏ bánh mất đối xứng');
  }
  for(const axis of [0,2])for(const sign of [-1,1]){
    const visible=new Map();
    for(const v of data){
      const key=v.filter((_,i)=>i<3&&i!==axis).join(',');
      if(!visible.has(key)||v[axis]*sign>visible.get(key)[axis]*sign)visible.set(key,v);
    }
    if([...visible.values()].filter(v=>v[3]==='#c8935f').length<4)
      throw Error('Rãnh bị vùi ở mặt ngoài: '+[level,axis,sign]);
  }
}
for(let level=1;level<=3;level++)checkCroissant(level);
let output=['LƯỚI VOXEL: trước (0), bên (90), sau (180). Mỗi ký tự khoảng một voxel.',
  'S da; B/b nâu; P/p cánh sen; F mặt sen; t lông; L/l xanh; H ô mai;',
  'G vàng; M trăng; o hõm trăng; O mắt; + má; . kem; Z chữ ngủ.',''];
let variants=0,angles=0,min=Infinity,max=0;
for(const pet of context.pets){
  for(const pose of ['chao','vuon-vai','ngu'])for(let level=1;level<=3;level++){
    const {cells,corners}=collect(context.build(pet[0],pose,level));
    if(!cells.length||cells.some(c=>c.slice(0,3).some(v=>!Number.isFinite(v))))throw Error('Voxel sai: '+pet[0]);
    min=Math.min(min,cells.length);max=Math.max(max,cells.length);variants++;
    const cameraBounds=context.rotationBounds(corners);
    let fixedCamera;
    for(let deg=0;deg<360;deg+=5){
      const angle=deg*Math.PI/180,fill=[.65,.78,.88][level-1];
      context.camera={position:{set(){}},lookAt(x,y,z){this.target={x,y,z};},updateProjectionMatrix(){}};
      context.fitCamera({points:corners,cameraBounds,angle,level:String(level)});
      const camera=context.camera,c=Math.cos(.22),n=Math.sin(.22);
      const cx=camera.target.x,cy=camera.target.y*c-camera.target.z*n,ca=Math.cos(angle),sa=Math.sin(angle);
      let minX=Infinity,maxX=-Infinity,minY=Infinity,maxY=-Infinity;
      // Chiếu độc lập từng đỉnh vào camera thật do fitCamera vừa đặt.
      for(const p of corners){
        const x=p.x*ca+p.z*sa-cx;
        const z=-p.x*sa+p.z*ca;
        const y=p.y*c-z*n-cy;
        if(x<=camera.left||x>=camera.right||y-.16<=camera.bottom||y+.16>=camera.top)
          throw Error('Cắt hình: '+[pet[0],pose,level,deg]);
        minX=Math.min(minX,x);maxX=Math.max(maxX,x);minY=Math.min(minY,y);maxY=Math.max(maxY,y);
      }
      const signature=[camera.left,camera.right,camera.top,camera.bottom,cx,cy];
      if(fixedCamera&&signature.some((v,i)=>Math.abs(v-fixedCamera[i])>1e-10))
        throw Error('Tỉ lệ hoặc tâm camera đổi theo góc: '+[pet[0],pose,level,deg]);
      fixedCamera=signature;
      const actual=Math.max(maxX-minX,maxY-minY)/(camera.right-camera.left);
      if(actual>fill+1e-10)throw Error('Vượt tỉ lệ khung: '+[pet[0],pose,level,deg]);
      angles++;
    }
    if(level===2){
      output.push(pet[1]+' | '+pose+' | cấp 2','TRƯỚC                          | BÊN                            | SAU');
      const views=[0,Math.PI/2,Math.PI].map(a=>project(cells,a));
      for(let i=0;i<views[0].length;i++)output.push(views.map(v=>v[i]).join(' | '));
      output.push('');
    }
  }
}
output.push(`Đạt: ${variants} biến thể, ${angles} góc kiểm biên và camera cố định, ${min} tới ${max} voxel/biến thể.`);
if(process.argv.includes('--luoi'))console.log(output.join('\n'));
console.log(output.at(-1));
