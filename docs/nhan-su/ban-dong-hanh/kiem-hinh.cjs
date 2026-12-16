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
vm.runInContext('"use strict";\n'+source.slice(source.indexOf('  var P ='),source.indexOf('  var hash ='))+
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
const symbols={'#3b2f2a':'O','#fff4e3':'.','#f9b7b0':'+','#f3cfa8':'S','#f7b6c8':'P','#dc88a6':'p','#f5d2bc':'F','#bdeedd':'L','#80ba95':'l','#528964':'H','#a56f4d':'B','#c8935f':'b','#e8bf91':'t','#f6d27a':'G','#f9e5ac':'M','#e6cb86':'o','#d8aa62':'b','#a9744f':'B','#52d8f0':'Z','#c99b55':'D','#e5bc77':'d','#e5cfdc':'v','#f8e7b9':'c'};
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
function checkCrescent(root){
  const shell=root.children.find(o=>o.children.some(c=>c.userData.voxels)).children[0].userData.voxels;
  const columns=new Map();
  for(const [x,y] of shell){const old=columns.get(x)||[Infinity,-Infinity];columns.set(x,[Math.min(old[0],y),Math.max(old[1],y)]);}
  const center=columns.get(0),lowest=Math.min(...[...columns.values()].map(v=>v[0]));
  if(center[0]-lowest<4)throw Error('Mất hõm bánh');
  const top=Math.max(...shell.map(v=>v[1]));
  if([...columns.values()].filter(v=>v[1]===top).length<5)throw Error('Đỉnh bánh nhọn');
  if(shell.some(v=>v[1]>=top-1&&v[3]==='#c8935f'))throw Error('Rãnh cắt đỉnh bánh');
  if(shell.some(v=>Math.abs(v[0])<=2&&v[1]>=2&&v[1]<=4&&v[3]==='#c8935f'))throw Error('Rãnh cắt mắt');
}
function checkSmoke(root,pose,level){
  const arms=root.children.find(o=>o.userData.part==='arms').userData.voxels;
  const head=root.children.find(o=>o.children.some(c=>c.userData.voxels));
  const shell=head.children[0].userData.voxels;
  const faceY=pose==='ngu'?0:(pose==='vuon-vai'?6:4);
  for(const sign of [-1,1]){
    // Tay lộ ngoài bóng đầu ở góc trước; chắp tay nằm phía trước ngực.
    const visible=arms.filter(v=>v[0]*sign>0&&!shell.some(h=>h[0]===v[0]&&h[1]===v[1]&&h[2]>=v[2]));
    if(visible.length<12)throw Error('Tay khói bị che');
    if(pose==='chao'&&!visible.some(v=>Math.abs(v[0])<=2&&v[2]>=4))throw Error('Tay chưa chắp trước ngực');
    if(pose==='vuon-vai'&&!visible.some(v=>v[1]>=faceY+4))throw Error('Tay chưa giơ bên đầu');
    if(pose==='ngu'&&!visible.some(v=>v[1]<=faceY-4))throw Error('Tay ngủ chưa buông');
  }
  for(const color of ['#ffe3a3','#f9c9a8','#d9c6ee'])
    if(!shell.some(v=>v[3]===color))throw Error('Thiếu màu khói '+color);
  if(shell.some(v=>!['#ffe3a3','#f9c9a8','#d9c6ee'].includes(v[3]))||arms.some(v=>v[3]!=='#f9c9a8'))
    throw Error('Khói có viền hoặc màu lốm đốm');
  const radius=(3+level*.45)*1.2;
  for(const [x,y,z,color] of shell){
    if(x*x+(y-faceY)**2+z*z<=radius*radius&&y<faceY+radius-.5&&color!=='#ffe3a3')
      throw Error('Đầu chưa tròn trơn một màu');
  }
  if(pose==='chao'){
    const mouth=collect(head).cells.filter(v=>v[3]==='#a56f4d');
    const gap=Math.min(...mouth.map(v=>v[1]))-.125-Math.max(...arms.map(v=>v[1]))-.5;
    if(gap<2)throw Error('Tay chắp quá gần miệng');
  }
  const key=v=>v.slice(0,3).join(','),all=new Set(shell.map(key));
  const queue=[[6,-4,0]],seen=new Set(queue.map(key));
  if(!all.has(key(queue[0])))throw Error('Khói hở vòi đèn');
  for(let i=0;i<queue.length;i++)for(let axis=0;axis<3;axis++)for(const sign of [-1,1]){
    const next=queue[i].slice();next[axis]+=sign;
    if(all.has(key(next))&&!seen.has(key(next))){seen.add(key(next));queue.push(next);}
  }
  if(shell.some(v=>!seen.has(key(v))))throw Error('Khói đứt đoạn');
  const features=head.children[1].children[0].userData.voxels;
  if(features.filter(v=>v[3]==='#3b2f2a').length<10)throw Error('Mất mắt Thần Đèn');
}
function checkBreadStretch(level,stretch=context.build('banh-sung-bo','vuon-vai',level)){
  const greeting=context.build('banh-sung-bo','chao',level);
  const shell=root=>root.children.find(o=>o.children.some(c=>c.userData.voxels)).children[0].userData.voxels;
  if(JSON.stringify(shell(greeting))!==JSON.stringify(shell(stretch)))throw Error('Thân bánh Vươn vai khác Chào');
  checkCrescent(stretch);
  const arms=stretch.children.find(o=>o.userData.part==='arms');
  if(!arms)throw Error('Bánh thiếu tay vươn');
  const body=shell(stretch),edge=Math.max(...body.map(v=>v[0]));
  for(const sign of [-1,1]){
    const outside=arms.userData.voxels.filter(v=>v[0]*sign>edge);
    if(outside.length<12||!outside.some(v=>v[1]>=8))throw Error('Tay bánh chưa tách bóng thân');
    if(!arms.userData.voxels.some(v=>body.some(b=>v.slice(0,3).reduce((n,c,i)=>n+Math.abs(c-b[i]),0)<=1)))
      throw Error('Tay bánh rời thân');
  }
  if(arms.userData.voxels.some(v=>v[3]!=='#f6d27a'))throw Error('Sai màu tay bánh');
}
for(let k=1;k<=3;k++)checkBreadStretch(k);
const preservedBread=['chao','ngu'].flatMap(p=>[1,2,3].map(k=>collect(context.build('banh-sung-bo',p,k)).cells));
if(require('node:crypto').createHash('sha256').update(JSON.stringify(preservedBread)).digest('hex')!==
  '4814b17b450a626239e645217cbab8c1f1aa6095714bfeecf0e3db6a61c2dea6')throw Error('Đổi bánh Chào hoặc Ngủ');
let correctedMutations=0;
function mustReject(check,message){
  try{check();}catch(e){if(e.message===message){correctedMutations++;return;}throw e;}
  throw Error('Lọt đột biến: '+message);
}
for(let level=1;level<=3;level++){
  const bread=context.build('banh-sung-bo','vuon-vai',level);
  bread.children.find(o=>o.children.some(c=>c.userData.voxels)).children[0].userData.voxels[0][1]+=4;
  mustReject(()=>checkBreadStretch(level,bread),'Thân bánh Vươn vai khác Chào');
  for(const kind of ['color','mouth','gap']){
    const root=context.build('than-den','chao',level);
    const shell=root.children.find(o=>o.children.some(c=>c.userData.voxels)).children[0];
    if(kind==='color')shell.userData.voxels.find(v=>v[3]==='#ffe3a3')[3]='#e7b87c';
    if(kind==='mouth')root.children.find(o=>o.userData.part==='arms').userData.voxels.forEach(v=>{v[1]+=3;v[2]+=3;});
    if(kind==='gap')shell.userData.voxels=shell.userData.voxels.filter(v=>v.slice(0,3).join(',')!=='6,-4,0');
    mustReject(()=>checkSmoke(root,'chao',level),{color:'Khói có viền hoặc màu lốm đốm',mouth:'Tay chắp quá gần miệng',gap:'Khói hở vòi đèn'}[kind]);
  }
}
if(correctedMutations!==12)throw Error('Chưa bắt đủ 12 đột biến sửa theo ảnh');
let shapeMutations=0;
const lampData=[];
for(let level=1;level<=3;level++){
  checkCrescent(context.build('banh-sung-bo','chao',level));
  const broken=context.build('banh-sung-bo','chao',level);
  broken.children.find(o=>o.children.some(c=>c.userData.voxels)).children[0].userData.voxels.push([0,-6,0,'#f6d27a']);
  try{checkCrescent(broken);}catch(e){if(e.message==='Mất hõm bánh')shapeMutations++;else throw e;}
}
for(const pose of ['chao','vuon-vai','ngu'])for(let level=1;level<=3;level++){
  const root=context.build('than-den',pose,level);checkSmoke(root,pose,level);
  lampData.push(root.children.filter(o=>o.userData.part==='body'||(o.userData.voxels&&!o.userData.part)).map(o=>o.userData.voxels));
  for(const sign of [-1,1]){
    const broken=context.build('than-den',pose,level),arms=broken.children.find(o=>o.userData.part==='arms');
    arms.userData.voxels=arms.userData.voxels.filter(v=>v[0]*sign<=0);
    try{checkSmoke(broken,pose,level);}catch(e){if(e.message==='Tay khói bị che')shapeMutations++;else throw e;}
  }
}
if(shapeMutations!==21)throw Error('Chưa bắt đủ đột biến bánh và tay khói');
if(require('node:crypto').createHash('sha256').update(JSON.stringify(lampData)).digest('hex')!==
  '676df0a9fa055765e42f60bd8c83605c443784ec85a94fe635f50ad1a3b3f94c')throw Error('Đèn hoặc sao bị đổi');
function checkTurtle(root){
  const body=root.children.find(o=>o.userData.part==='body').userData.voxels;
  const arms=root.children.find(o=>o.userData.part==='arms').userData.voxels;
  const key=v=>v.slice(0,3).join(',');
  const all=new Set([...body,...arms].map(key));
  // Bắt đầu từ tâm mai, chỉ đi qua các mặt voxel chung.
  const start=[0,-3,-2],queue=[start],seen=new Set([key(start)]);
  for(let i=0;i<queue.length;i++)for(let axis=0;axis<3;axis++)for(const sign of [-1,1]){
    const next=queue[i].slice();next[axis]+=sign;const k=key(next);
    if(all.has(k)&&!seen.has(k)){seen.add(k);queue.push(next);}
  }
  if(!arms.length||arms.some(v=>!seen.has(key(v))))throw Error('Tay Rùa rời thân');
  for(const sign of [-1,1])if(!arms.some(v=>v[0]*sign>3))throw Error('Thiếu tay Rùa');
}
let caught=0;
for(let level=1;level<=3;level++){
  checkCroissant(level);
  const bread=context.build('banh-sung-bo','chao',level);
  const shape=collect(bread).cells;
  const width=Math.max(...shape.map(v=>v[0]))-Math.min(...shape.map(v=>v[0]))+bread.scale.x;
  const height=Math.max(...shape.map(v=>v[1]))-Math.min(...shape.map(v=>v[1]))+bread.scale.y;
  if(height/width<.83||height/width>.94)throw Error('Bánh chưa đủ cao: '+height/width);
  for(const pose of ['chao','vuon-vai','ngu']){
    checkTurtle(context.build('rua-cham-rai',pose,level));
    // Cố ý tách từng tay: phép kiểm phải bắt cả trái lẫn phải, ở mọi cấp/dáng.
    for(const sign of [-1,1]){
      const broken=context.build('rua-cham-rai',pose,level);
      broken.children.find(o=>o.userData.part==='arms').userData.voxels.forEach(v=>{if(v[0]*sign>0)v[0]+=sign*30;});
      try{checkTurtle(broken);}catch(e){if(e.message==='Tay Rùa rời thân')caught++;else throw e;}
    }
  }
}
if(caught!==18)throw Error('Kiểm tay Rùa không bắt đủ 18 đột biến');
if(context.pets.length!==8||context.pets[6][0]!=='than-den'||context.pets[6][2]!=='Mỗi ngày một điều ước nhỏ.')throw Error('Sai danh sách nhân vật');
// Dấu vân tay hình học và màu của cả chín biến thể mỗi bạn được giữ nguyên.
const unchanged={
  'rua-cham-rai':'6311608f2d70e5df786e26182770a66204ad09e99a26cded36652ef7eefaecdd',
  'chu-tieu':'2aeb14ad80bf3ca42ca4f037bb02a4f97578e142a052299d0385a60771aaaebf',
  'be-sen':'a721cc43466a6fb9e8591bf313d12d0876d7b10c5b1e428da9c482d2f1f9d713',
  'meo-muop':'2ae999d9b3d3a4ed0b16f5cb96f469fc03ee2c90cd1dd0a577450fc6dcba1676',
  'chim-se':'4cc94809e0c7e2a33aeea14f788c67e0ad7a7eabfc7c45640c66171e0ee4faaf',
  'trang-ram':'c9060c030963530e0cb786c8ba5df954494df8d734a4790a3c893b804959185c'
};
for(const [id,expected] of Object.entries(unchanged)){
  const data=[];
  for(const pose of ['chao','vuon-vai','ngu'])for(let k=1;k<=3;k++)data.push(collect(context.build(id,pose,k)).cells);
  const actual=require('node:crypto').createHash('sha256').update(JSON.stringify(data)).digest('hex');
  if(actual!==expected)throw Error('Đổi hình bạn cần giữ nguyên: '+id);
}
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
output.push(`Đạt: ${variants} biến thể, ${angles} góc kiểm biên và camera cố định, ${min} tới ${max} voxel/biến thể; bắt 18/18 đột biến tay Rùa và 21/21 đột biến hõm bánh, tay khói và 12/12 đột biến thân bánh, màu đầu, khoảng cách miệng, khói nối vòi.`);
if(process.argv.includes('--luoi'))console.log(output.join('\n'));
console.log(output.at(-1));
