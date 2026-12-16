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
const symbols={'#eab65f':'B','#f8d88a':'b','#d89b4a':'d','#c48a4e':'r','#3fa9dc':'a','#8fdcf5':'A','#58c4ec':'a','#3a9fd6':'s','#c9f1fb':'c','#e9b949':'G','#ffe09a':'g','#fff0b8':'g','#e58fb0':'p','#b79ae0':'z','#3b2f2a':'O','#fff4e3':'.','#f9b7b0':'+','#f3cfa8':'S','#f7b6c8':'P','#dc88a6':'p','#f5d2bc':'F','#bdeedd':'L','#80ba95':'l','#528964':'H','#a56f4d':'B','#c8935f':'b','#e8bf91':'t','#f6d27a':'G','#f9e5ac':'M','#e6cb86':'o','#d8aa62':'b','#a9744f':'B','#52d8f0':'Z','#c99b55':'D','#e5bc77':'d','#e5cfdc':'v','#f8e7b9':'c'};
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
function shell(root){return root.children.find(o=>o.userData.part==='head').children[0].userData.voxels;}
function checkBread(root){
  const data=shell(root),map=new Map(data.map(v=>[v.slice(0,3).join(','),v[3]]));
  const ys=data.filter(v=>v[0]===0).map(v=>v[1]);
  const low=Math.min(...data.map(v=>v[1]));
  if(Math.min(...ys)-low>1)throw Error('Đáy bánh thành vòm');
  if(data.some(v=>Math.abs(v[0])<=2&&v[1]>=0&&v[1]<=4&&v[3]==='#c48a4e'))throw Error('Rãnh cắt mặt');
  for(const sign of [-1,1]){
    const visible=new Map();
    for(const v of data){const key=v[0]+','+v[1];if(!visible.has(key)||v[2]*sign>visible.get(key)[2]*sign)visible.set(key,v);}
    if([...visible.values()].filter(v=>v[3]==='#c48a4e').length<8)throw Error('Thiếu rãnh trước hoặc sau');
  }
  const width=Math.max(...data.map(v=>v[0]))-Math.min(...data.map(v=>v[0]))+1;
  const height=Math.max(...data.map(v=>v[1]))+7.5;
  if(height/width<.70||height/width>.85)throw Error('Sai tỉ lệ bánh: '+height/width);
}
function checkSmoke(root,pose){
  const data=shell(root),arms=root.children.find(o=>o.userData.part==='arms').userData.voxels;
  for(const color of ['#8fdcf5','#58c4ec','#3a9fd6','#c9f1fb'])if(!data.some(v=>v[3]===color))throw Error('Thiếu màu khói');
  if(arms.some(v=>!['#3fa9dc','#8fdcf5'].includes(v[3])))throw Error('Sai màu tay');
  for(const sign of [-1,1])for(const color of ['#3fa9dc','#8fdcf5'])
    if(!arms.some(v=>v[0]*sign>0&&v[3]===color))throw Error('Thiếu màu cánh tay hoặc bàn tay');
  const body=root.children.find(o=>o.userData.part==='body').userData.voxels;
  const all=new Set([...data,...arms,...body].map(v=>v.slice(0,3).join(',')));
  const start=[7,-7,0],queue=[start],seen=new Set([start.join(',')]);
  if(!data.some(v=>v.slice(0,3).join(',')===start.join(',')))throw Error('Khói hở vòi');
  for(let i=0;i<queue.length;i++)for(let axis=0;axis<3;axis++)for(const sign of [-1,1]){
    const next=queue[i].slice();next[axis]+=sign;const key=next.join(',');
    if(all.has(key)&&!seen.has(key)){seen.add(key);queue.push(next);}
  }
  if([...all].some(key=>!seen.has(key)))throw Error('Khối rời ở Thần Đèn');
  const fy=pose==='ngu'?4:7;
  for(const sign of [-1,1]){
    if(!arms.some(v=>v[0]*sign>=3))throw Error('Thiếu tay');
    if(pose==='vuon-vai'&&!arms.some(v=>v[0]*sign>=6&&v[1]>=fy+3))throw Error('Tay chưa giơ');
  }
  if(pose==='chao'&&Math.max(...arms.map(v=>v[1]))>=fy-2)throw Error('Tay che miệng');
}
function checkFinalShape(root,pose){
  const data=shell(root),arms=root.children.find(o=>o.userData.part==='arms').userData.voxels;
  const fy=pose==='ngu'?4:7;
  if(pose==='vuon-vai')for(const v of arms.filter(v=>v[1]>=fy)){
    const cheek=data.filter(w=>w[1]===v[1]&&w[3]==='#8fdcf5');
    if(cheek.length&&Math.abs(v[0])-Math.max(...cheek.map(w=>Math.abs(w[0])))<2)
      throw Error('Tay sát má, thiếu một khối trống');
  }
  if(pose==='chao'){
    const neck=data.filter(v=>v[0]===0&&v[1]===fy-5).sort((a,b)=>b[2]-a[2])[0];
    if(!neck||neck[3]!=='#58c4ec'||arms.some(v=>v[0]===0&&v[1]===neck[1]&&v[2]>=neck[2]))
      throw Error('Ngấn cổ bị che');
  }
  if(pose!=='ngu'){
    const width=dy=>Math.max(...data.filter(v=>v[1]===fy+dy).map(v=>Math.abs(v[0])));
    if(!(width(0)>width(2)&&width(2)>width(3)&&width(3)>width(4)&&
        width(0)>width(-2)&&width(-2)>width(-3)&&width(-3)>width(-4)))
      throw Error('Đầu chưa thu tròn ở trán và cằm');
  }
}
function checkLevels(root,pose,level){
  const stars=root.children.filter(o=>o.scale.x===.4);
  if(stars.length!==[0,1,3][level-1])throw Error('Sai số sao theo cấp');
  if(stars.some(o=>o.children[0].userData.voxels.length<20))throw Error('Sao mất cánh');
  if(pose==='ngu'){
    const cells=collect(root).cells;
    if(!cells.some(v=>v[3]==='#b79ae0'))throw Error('Sai màu chữ ngủ Thần Đèn');
  }
}
for(let level=1;level<=3;level++)for(const pose of ['chao','vuon-vai','ngu']){
  checkBread(context.build('banh-sung-bo',pose,level));
  const genie=context.build('than-den',pose,level);
  checkSmoke(genie,pose);checkLevels(genie,pose,level);checkFinalShape(genie,pose);
}
// Tay phải nổi trước bề mặt và còn thấy ở hai góc chào chính.
function checkRefinements(id,pose,level,root){
  const data=shell(root),arms=root.children.find(o=>o.userData.part==='arms')?.userData.voxels||[];
  if(id==='banh-sung-bo'){
    if(data.some(v=>v[0]===0&&v[1]>=7))throw Error('Đỉnh bánh còn khối lẻ');
    const head=root.children.find(o=>o.userData.part==='head');
    const mint=head.children.flatMap(o=>o.userData.voxels||[]).filter(v=>v[3]==='#bdeedd');
    if((mint.length>0)!==(level>=2&&pose!=='chao'))throw Error('Sai nơ bánh theo cấp/dáng');
    if(mint.length){
      const bow=head.children[1].userData.voxels;
      const expected=['-2,-3,5,#bdeedd','-2,-2,5,#bdeedd','-2,-1,5,#bdeedd','-1,-2,5,#bdeedd',
        '0,-2,5,#80ba95','1,-2,5,#bdeedd','2,-3,5,#bdeedd','2,-2,5,#bdeedd','2,-1,5,#bdeedd'];
      if(JSON.stringify(bow.map(v=>v.join(',')).sort())!==JSON.stringify(expected.sort()))throw Error('Sai nơ bướm 5 x 3');
    }
    const grooves=data.filter(v=>v[3]==='#c48a4e'&&Math.abs(v[2])>=2);
    if(!grooves.some(v=>!data.some(w=>w[0]===v[0]&&w[1]===v[1]&&w[2]===v[2]+Math.sign(v[2]))))throw Error('Rãnh chưa lõm');
  }else{
    for(const color of ['#f7b6c8','#e58fb0','#52d8f0'])if(!data.some(v=>v[3]===color))throw Error('Thiếu khăn hoặc chuyển màu khói');
    const body=root.children.find(o=>o.userData.part==='body').userData.voxels;
    if(body.some(v=>v[3]==='#b9763f'))throw Error('Đèn còn hoa văn nâu');
    if(level===3&&body.filter(v=>v[3]==='#fff0b8').length!==6)throw Error('Thiếu ba chấm mỗi mặt đèn');
    if(pose==='ngu'&&arms.some(v=>Math.abs(v[0])<2&&v[2]>=3))throw Error('Tay ngủ chưa buông');
    const features=root.children.find(o=>o.userData.part==='head').children.at(-1).children[0].userData.voxels;
    // Mỗi cột nét mặt phải liền từ mặt đầu ra trước; mặt trước mỗi mắt phẳng để không tách khối khi nhìn nghiêng.
    const columns=new Map();
    for(const v of features){const key=v[0]+','+v[1];if(!columns.has(key))columns.set(key,[]);columns.get(key).push(v);}
    const eyeFronts={'-1':new Set(),'1':new Set()};
    for(const column of columns.values()){
      const [x,y,,color]=column[0],zs=column.map(v=>v[2]).sort((p,q)=>p-q);
      const front=Math.max(...data.filter(w=>w[0]===Math.round(x*.25)&&w[1]===Math.round(y*.25)).map(w=>w[2]));
      if(Math.abs(zs[0]*.25-front-.5)>.001||zs.some((z,i)=>i&&z!==zs[i-1]+1)||zs.at(-1)-zs[0]>8)throw Error('Nét mặt rời đầu');
      if(color==='#3b2f2a')eyeFronts[Math.sign(x)].add(zs.at(-1));
    }
    if(Object.values(eyeFronts).some(set=>set.size!==1))throw Error('Mắt tách khối');
  }
  if(pose==='chao'){
    const mouthY=id==='banh-sung-bo'?.5:5.5;
    if(Math.max(...arms.map(v=>v[1]+.5))>mouthY-1)throw Error('Tay sát miệng');
    for(const angle of [0,25*Math.PI/180]){
      const projected=new Map(),c=Math.cos(angle),s=Math.sin(angle);
      for(const [part,cells] of [['head',data],['arms',arms]])for(const v of cells){
        const key=Math.round((v[0]*c+v[2]*s)*2)+','+v[1],depth=-v[0]*s+v[2]*c;
        if(!projected.has(key)||depth>projected.get(key).depth)projected.set(key,{part,depth,v});
      }
      for(const sign of [-1,1])if(![...projected.values()].some(o=>o.part==='arms'&&o.v[0]*sign>0&&Math.abs(o.v[0])<=1&&o.v[2]>=5))throw Error('Bàn tay chìm khi chào');
    }
  }
}
for(const id of ['banh-sung-bo','than-den'])for(const pose of ['chao','vuon-vai','ngu'])for(let level=1;level<=3;level++)checkRefinements(id,pose,level,context.build(id,pose,level));
for(let level=1;level<=3;level++){
  const middle=pose=>shell(context.build('banh-sung-bo',pose,level)).filter(v=>Math.abs(v[0])<=2);
  if(JSON.stringify(middle('chao'))!==JSON.stringify(middle('vuon-vai')))throw Error('Vươn vai đổi đốt giữa');
}
let correctedMutations=0;
for(let level=1;level<=3;level++){
  for(const kind of ['groove','face','gap','arm']){
    const id=kind==='groove'||kind==='face'?'banh-sung-bo':'than-den';
    const root=context.build(id,'chao',level),data=shell(root);
    if(kind==='groove')data.forEach(v=>{if(v[3]==='#c48a4e')v[3]='#eab65f';});
    if(kind==='face')data.find(v=>v[0]===0&&v[1]===2)[3]='#c48a4e';
    if(kind==='gap')data.find(v=>v.slice(0,3).join(',')==='7,-7,0')[0]+=40;
    if(kind==='arm')root.children.find(o=>o.userData.part==='arms').userData.voxels.forEach(v=>{if(v[0]>0)v[0]+=40;});
    try{if(id==='banh-sung-bo')checkBread(root);else checkSmoke(root,'chao');}catch(e){correctedMutations++;continue;}
    throw Error('Lọt đột biến '+kind);
  }
}
let finalMutations=0;
for(const kind of ['color','cheek','neck','round','bow']){
  const pose=kind==='cheek'||kind==='bow'?'vuon-vai':'chao';
  const id=kind==='bow'?'banh-sung-bo':'than-den',root=context.build(id,pose,3);
  const arms=root.children.find(o=>o.userData.part==='arms')?.userData.voxels||[],data=shell(root);
  if(kind==='color')arms.forEach(v=>{v[3]='#8fdcf5';});
  if(kind==='cheek')arms.push([6,7,0,'#3fa9dc']);
  if(kind==='neck')data.filter(v=>v[0]===0&&v[1]===2).forEach(v=>{v[3]='#8fdcf5';});
  if(kind==='round')data.push([5,10,0,'#8fdcf5']);
  if(kind==='bow')root.children.find(o=>o.userData.part==='head').children[1].userData.voxels.find(v=>v[0]===0)[3]='#bdeedd';
  try{
    if(kind==='bow')checkRefinements(id,pose,3,root);
    else if(kind==='color')checkSmoke(root,pose);
    else checkFinalShape(root,pose);
  }catch(e){finalMutations++;continue;}
  throw Error('Lọt đột biến tinh chỉnh '+kind);
}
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
    if(level===2&&['banh-sung-bo','than-den'].includes(pet[0])){
      output.push(pet[1]+' | '+pose+' | cấp 2','TRƯỚC                          | BÊN                            | SAU');
      const views=[0,Math.PI/2,Math.PI].map(a=>project(cells,a));
      for(let i=0;i<views[0].length;i++)output.push(views.map(v=>v[i]).join(' | '));
      output.push('');
    }
  }
}
output.push(`Đạt: ${variants} biến thể, ${angles} góc kiểm biên và camera cố định, ${min} tới ${max} voxel/biến thể; bắt 18/18 đột biến tay Rùa và ${correctedMutations}/12 đột biến rãnh bánh, mặt, khói nối vòi, tay khói; ${finalMutations}/5 đột biến màu tay, khe má, cổ, đầu tròn, nơ.`);
if(process.argv.includes('--luoi'))console.log(output.join('\n'));
console.log(output.at(-1));
