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
const context={window:{},THREE:{Group,InstancedMesh,Matrix4,Color},Map,Math,Number,geometry:{},material:{}};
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
const symbols={'#fff7ec':'.','#e6ddd2':':','#4a4246':'D','#4b5c7a':'N','#ffffff':'*','#f2a24a':'C','#9caab5':'w','#dce4e8':'w','#bbc8d1':'w','#eab65f':'B','#f8d88a':'b','#d89b4a':'d','#c48a4e':'r','#3fa9dc':'a','#8fdcf5':'A','#58c4ec':'a','#3a9fd6':'s','#c9f1fb':'c','#e9b949':'G','#ffe09a':'g','#fff0b8':'g','#e58fb0':'p','#b79ae0':'z','#3b2f2a':'O','#fff4e3':'.','#f9b7b0':'+','#f3cfa8':'S','#f7b6c8':'P','#dc88a6':'p','#f5d2bc':'F','#bdeedd':'L','#80ba95':'l','#528964':'H','#a56f4d':'B','#c8935f':'b','#e8bf91':'t','#f6d27a':'G','#f9e5ac':'M','#e6cb86':'o','#d8aa62':'b','#a9744f':'B','#52d8f0':'Z','#c99b55':'D','#e5bc77':'d','#e5cfdc':'v','#f8e7b9':'c'};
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
  'banh-sung-bo':'dc39de75ecc6194d868e38ebd453a38e7bc63cb53bb58845992ed0a4e790fd51',
  'than-den':'c503f9df73bd38dc8d72ab8bc7cbfe5901bb616263a348b7e35d719dc5e0ab98'
};
for(const [id,expected] of Object.entries(unchanged)){
  const data=[];
  for(const pose of ['chao','vuon-vai','ngu'])for(let k=1;k<=3;k++)data.push(collect(context.build(id,pose,k)).cells);
  const actual=require('node:crypto').createHash('sha256').update(JSON.stringify(data)).digest('hex');
  if(actual!==expected)throw Error('Đổi hình bạn cần giữ nguyên: '+id);
}
// Mắt liền mặt, tay liền thân qua mặt chung, mọi cấp và dáng của hai bạn mới.
function checkCompanion(root,id,pose,level){
  const data=shell(root),part=name=>root.children.find(o=>o.userData.part===name).userData.voxels;
  const body=part('body'),arms=part('arms'),props=part('props');
  const key=v=>v.slice(0,3).join(','),all=new Set([...data,...body,...arms].map(key));
  const start=body[0].slice(0,3),queue=[start],seen=new Set([key(start)]);
  for(let i=0;i<queue.length;i++)for(let axis=0;axis<3;axis++)for(const sign of [-1,1]){
    const p=queue[i].slice();p[axis]+=sign;const k=key(p);
    if(all.has(k)&&!seen.has(k)){seen.add(k);queue.push(p);}
  }
  if(arms.some(v=>!seen.has(key(v))))throw Error('Tay mới rời thân');
  if(data.some(v=>!seen.has(key(v))))throw Error('Đầu hoặc phụ kiện rời thân');
  const head=root.children.find(o=>o.userData.part==='head');
  const features=head.children.find(o=>o.userData.part==='features').children[0].userData.voxels;
  const columns=new Map();
  for(const v of features){const k=v[0]+','+v[1];if(!columns.has(k))columns.set(k,[]);columns.get(k).push(v);}
  const eyeY=id==='gau-truc'?3:1,fronts={'-1':new Set(),'1':new Set()};
  for(const col of columns.values()){
    const [x,y]=col[0],zs=col.map(v=>v[2]).sort((a,b)=>a-b);
    const surface=Math.max(...data.filter(v=>v[0]===Math.round(x/4)&&v[1]===Math.round(y/4)).map(v=>v[2]));
    if(Math.abs(zs[0]/4-surface-.625)>.001||zs.some((z,i)=>i&&z!==zs[i-1]+1)||zs.at(-1)-zs[0]>8)throw Error('Mắt mới rời mặt');
    if(Math.abs(Math.abs(x/4)-2)<=(pose==='ngu'?.75:.5)&&y/4>=eyeY-.5&&y/4<=eyeY+.75&&col.some(v=>['#3b2f2a','#2b2422','#ffffff','#fff7ec'].includes(v[3])))fronts[Math.sign(x)].add(zs.at(-1));
  }
  if(Object.values(fronts).some(v=>v.size!==1))throw Error('Mắt mới tách khối '+[id,pose,level,JSON.stringify(Object.values(fronts).map(s=>[...s]))]);
  if(pose!=='ngu'&&features.filter(v=>v[3]==='#ffffff').length<4)throw Error('Thiếu đốm sáng mắt');
  if(pose==='ngu'&&id==='gau-truc'&&!features.some(v=>v[3]==='#fff7ec'))throw Error('Mi ngủ gấu chìm');
  for(const sign of [-1,1]){
    if(!arms.some(v=>v[0]*sign>2))throw Error('Thiếu tay mới');
    if(pose==='vuon-vai'){
      if(!arms.some(v=>v[0]*sign>=8&&v[1]>=(id==='gau-truc'?6:4)))throw Error('Tay mới chưa giơ');
      for(const v of arms.filter(v=>v[1]>=eyeY&&v[1]<=eyeY+1)){
        const cheek=data.filter(w=>w[1]===v[1]);
        if(Math.abs(v[0])-Math.max(...cheek.map(w=>Math.abs(w[0])))<1)throw Error('Tay mới sát má '+[id,pose,level,v]);
      }
    }
  }
  if(pose==='chao'&&Math.max(...arms.filter(v=>v[2]>=4).map(v=>v[1]))>=0)throw Error('Tay mới che miệng');
  if(!props.some(v=>v[3]===(id==='gau-truc'?'#bdeedd':'#dce4e8')))throw Error('Thiếu tre hoặc phới');
}
// Các nét tinh chỉnh được kiểm bằng hình học, không đổi hash sáu bạn cũ.
function checkSoftDetails(root,id,pose){
  const head=root.children.find(o=>o.userData.part==='head'),data=shell(root);
  const part=name=>root.children.find(o=>o.userData.part===name).userData.voxels;
  const arms=part('arms'),props=part('props'),body=part('body');
  if(pose==='vuon-vai'){
    const top=Math.max(...arms.map(v=>v[1]));
    if(top>(id==='gau-truc'?11:5))throw Error('Tay hoặc cánh còn quá dài');
    // Trục tay tăng đều theo chiều cao, không còn đoạn dựng đứng ở đầu.
    for(const side of [-1,1]){
      const band=y=>arms.filter(v=>v[0]*side>0&&v[1]===y);
      const mean=y=>band(y).reduce((sum,v)=>sum+Math.abs(v[0]),0)/band(y).length;
      if(mean(3)-mean(0)<1.5)throw Error('Tay chưa chếch chữ V');
    }
  }
  if(id==='gau-truc'){
    const fine=head.children.find(o=>o.userData.part==='features').children[0].userData.voxels;
    const patches=fine.filter(v=>v[3]==='#4a4246'&&Math.abs(v[0])>=3);
    if(!patches.length||patches.some(v=>v[1]<10))throw Error('Quầng mắt chồng má');
    if(!props.some(v=>v[3]==='#80ba95')||!props.some(v=>v[3]==='#528964'))throw Error('Tre thiếu thân hoặc đốt');
    if(pose==='chao'){
      if(props.some(v=>v[1]>=0&&v[2]>=0&&Math.abs(v[0])<5))throw Error('Tre che mặt');
      for(const side of [-1,1])if(!arms.some(v=>v[0]===side&&v[1]===-2&&v[2]===6&&v[3]==='#f9b7b0'))throw Error('Thiếu đệm bàn tay chắp');
    }
  }else{
    const beak=head.children.find(o=>o.userData.part==='beak');
    if(!beak)throw Error('Thiếu mỏ nổi');
    const columns=new Map();
    for(const v of beak.userData.voxels){const key=v[0]+','+v[1];if(!columns.has(key))columns.set(key,[]);columns.get(key).push(v);}
    let reach=0;
    for(const col of columns.values()){
      const [x,y]=col[0],base=Math.max(...data.filter(v=>v[0]===Math.round(x/4)&&v[1]===Math.round(y/4)).map(v=>v[2]));
      const zs=col.map(v=>v[2]).sort((a,b)=>a-b);
      if(zs[0]!==base*4+2||zs.some((v,i)=>i&&v!==zs[i-1]+1))throw Error('Mỏ rời mặt');
      reach=Math.max(reach,zs.at(-1)/4-base);
    }
    if(reach<1.75)throw Error('Mỏ chưa nhô đủ');
    const top=Math.max(...data.map(v=>v[1]));
    if(top<12||top>13)throw Error('Mũ sai chiều cao');
    if(data.some(v=>v[1]>=8&&Math.abs(v[0])>5))throw Error('Mũ rộng quá đầu');
    const pastry=body.filter(v=>['#f6d27a','#d89b4a'].includes(v[3]));
    if(pastry.length!==7||pastry.some(v=>v[1]<-4||v[1]>-2))throw Error('Croissant lệch khỏi bụng');
    if(!props.some(v=>v[3]==='#9caab5')||new Set(props.filter(v=>v[3]==='#dce4e8').map(v=>v[0])).size<8)throw Error('Phới thiếu cán hoặc lồng bầu');
  }
}
// Kiểm màu mặt trước, độc lập với hàm tô của nhân vật.
function checkForehead(root){
  const data=shell(root),front=new Map();
  for(const v of data){const key=v[0]+','+v[1];if(!front.has(key)||v[2]>front.get(key)[2])front.set(key,v);}
  const brim=Math.min(...data.filter(v=>v[3]==='#ddd3c8').map(v=>v[1]));
  const faceTop=Math.max(...data.filter(v=>v[3]==='#fff7ec').map(v=>v[1]));
  if(!Number.isFinite(brim)||!Number.isFinite(faceTop)||brim-faceTop-1<2)throw Error('Trán thiếu hai hàng xanh than');
  for(let y=faceTop+1;y<brim;y++)for(let x=-2;x<=2;x++){
    if(front.get(x+','+y)?.[3]!=='#4b5c7a')throw Error('Trán thiếu hai hàng xanh than');
  }
  // Rãnh giữa hai thùy phải nối lên trán, không có chấm xanh cô lập.
  for(let y=2;y<brim;y++)if(front.get('0,'+y)?.[3]!=='#4b5c7a')throw Error('Rãnh tim không nối trán');
}
function checkSolidPatches(root,pose){
  const head=root.children.find(o=>o.userData.part==='head');
  const fine=head.children.find(o=>o.userData.part==='features').children[0].userData.voxels;
  const front=new Map();
  for(const v of fine){const key=v[0]+','+v[1];if(!front.has(key)||v[2]>front.get(key)[2])front.set(key,v);}
  for(const side of [-1,1])for(let x=3;x<=16;x++)for(let y=10;y<=21;y++){
    const dx=x/4-(2.1+(3.8-y/4)*.38),dy=y/4-3.8;
    if(dx*dx/1.56+dy*dy/2.1>1)continue;
    const v=front.get(side*x+','+y);
    const lid=pose==='ngu'&&Math.abs(x-8)<=3&&[Math.abs(x-8)>1?12:11,Math.abs(x-8)>1?13:12].includes(y);
    const color=lid?'#fff7ec':null;
    const allowed=pose==='ngu'?['#4a4246']:['#4a4246','#2b2422','#ffffff'];
    if(!v||v[2]!==18.5||(color?v[3]!==color:!allowed.includes(v[3])))throw Error('Quầng mắt không đặc');
  }
  if(pose==='ngu'&&fine.some(v=>['#2b2422','#ffffff'].includes(v[3])))throw Error('Mắt ngủ còn con ngươi');
}
let silhouetteMutations=0;
for(const pose of ['chao','vuon-vai','ngu'])for(let k=1;k<=3;k++){
  checkForehead(context.build('canh-cut-dau-bep',pose,k));
  checkSolidPatches(context.build('gau-truc',pose,k),pose);
  for(const kind of ['forehead-color','forehead-hole','patch-cream','patch-hole','patch-depth']){
    const penguin=kind.startsWith('forehead'),root=context.build(penguin?'canh-cut-dau-bep':'gau-truc',pose,k);
    const data=penguin?shell(root):root.children.find(o=>o.userData.part==='head').children.find(o=>o.userData.part==='features').children[0].userData.voxels;
    const targets=data.filter(v=>penguin?v[0]===2&&v[1]===5:v[0]===11&&v[1]===16);
    if(!targets.length)throw Error('Đột biến không có đích');
    if(kind.endsWith('hole'))for(const v of targets)data.splice(data.indexOf(v),1);
    else for(const v of targets){if(kind.endsWith('depth'))v[2]-=1;else v[3]='#fff7ec';}
    try{if(penguin)checkForehead(root);else checkSolidPatches(root,pose);}
    catch(e){if(e.message!==(penguin?'Trán thiếu hai hàng xanh than':'Quầng mắt không đặc'))throw e;silhouetteMutations++;continue;}
    throw Error('Lọt đột biến trán hoặc quầng: '+kind);
  }
}
if(silhouetteMutations!==45)throw Error('Thiếu thử phá trán và quầng');
let detailMutations=0;
for(const id of ['gau-truc','canh-cut-dau-bep'])for(const pose of ['chao','vuon-vai','ngu'])for(let k=1;k<=3;k++){
  checkSoftDetails(context.build(id,pose,k),id,pose);
  const broken=context.build(id,pose,k);
  if(id==='gau-truc')broken.children.find(o=>o.userData.part==='props').userData.voxels.forEach(v=>{if(v[3]==='#80ba95')v[3]='#bdeedd';});
  else broken.children.find(o=>o.userData.part==='head').children.find(o=>o.userData.part==='beak').userData.voxels.forEach(v=>v[2]+=4);
  try{checkSoftDetails(broken,id,pose);}catch(e){detailMutations++;continue;}
  throw Error('Lọt đột biến thân tre hoặc mỏ rời');
}
if(detailMutations!==18)throw Error('Thiếu đột biến nét mềm');
let newMutations=0;
for(const id of ['gau-truc','canh-cut-dau-bep'])for(const pose of ['chao','vuon-vai','ngu'])for(let k=1;k<=3;k++){
  checkCompanion(context.build(id,pose,k),id,pose,k);
  for(const kind of ['eye','left','right']){
    const root=context.build(id,pose,k);
    if(kind==='eye')root.children.find(o=>o.userData.part==='head').children.find(o=>o.userData.part==='features').children[0].userData.voxels.forEach(v=>{v[2]+=12;});
    else root.children.find(o=>o.userData.part==='arms').userData.voxels.forEach(v=>{if(v[0]*(kind==='left'?-1:1)>0)v[0]+=30;});
    try{checkCompanion(root,id,pose,k);}catch(e){newMutations++;continue;}
    throw Error('Lọt đột biến hai bạn mới: '+kind);
  }
}
if(newMutations!==54)throw Error('Thiếu đột biến mắt và tay mới');
if(context.pets[5][0]!=='gau-truc'||context.pets[7][0]!=='canh-cut-dau-bep')throw Error('Sai vị trí thay hai bạn');

let output=['LƯỚI VOXEL: trước (0), bên (90), sau (180). Mỗi ký tự khoảng một voxel.',
  'S da; B/b nâu; P/p cánh sen; F mặt sen; t lông; L/l xanh; H ô mai;',
  'G vàng; D đen gấu; N xanh than; C cam; w phới; O mắt; + má; . kem; Z chữ ngủ.',''];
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
    if(level===2&&['gau-truc','canh-cut-dau-bep'].includes(pet[0])){
      output.push(pet[1]+' | '+pose+' | cấp 2','TRƯỚC                          | BÊN                            | SAU');
      const views=[0,Math.PI/2,Math.PI].map(a=>project(cells,a));
      for(let i=0;i<views[0].length;i++)output.push(views.map(v=>v[i]).join(' | '));
      output.push('');
    }
  }
}
output.push(`Đạt: ${silhouetteMutations}/45 đột biến trán và quầng mắt; ${variants} biến thể, ${angles} góc kiểm biên và camera cố định, ${min} tới ${max} voxel/biến thể; bắt 18/18 đột biến tay Rùa và ${correctedMutations}/12 đột biến rãnh bánh, mặt, khói nối vòi, tay khói; ${detailMutations}/18 đột biến thân tre và mỏ liền mặt; ${newMutations}/54 đột biến mắt và tay hai bạn mới; ${finalMutations}/5 đột biến màu tay, khe má, cổ, đầu tròn, nơ.`);
if(process.argv.includes('--luoi'))console.log(output.join('\n'));
console.log(output.at(-1));

// Dấu vân tay thu trước khi thêm đậu: cả voxel, màu, đỉnh khối và biến đổi.
const fingerprints={"chu-tieu":"229b4dfcd34c4d28dd976de54d45da931d1bd333ec029bc42617380e10e8853a","be-sen":"7cc8a0cc9100829f85106f352649c00b57b7e195eaaef6ae25ff791037fc9ea2","meo-muop":"a26f69942525f4dbf5ccc58bdda9cf5f6c265cf5dcfb81c33e5fcceb2890036a","banh-sung-bo":"aa687205eb071669897a10af1d229f7368b6dc536779915ea4b870921195e48a","rua-cham-rai":"840ef1c290f46690ecee520b80c68979f1169fc50a69ca14536fc076697fc4a5","gau-truc":"36221fc82e78cc41ea68e36846ad4290b6250f8666c9ae85cf93de9ea766914c","than-den":"045846e80fd40ae048dde5f49f45e3a147ff45ae00197e4c9644d2f4167e955c","canh-cut-dau-bep":"2687a461d8b7c250a06575317027efac5a3b66097696ee6c548e999e99ae1df0"};
for(const pet of context.pets){
  const data=[];for(const pose of ['chao','vuon-vai','ngu'])for(let k=1;k<=3;k++)data.push(collect(context.build(pet[0],pose,k)));
  if(require('node:crypto').createHash('sha256').update(JSON.stringify(data)).digest('hex')!==fingerprints[pet[0]])throw Error('Đổi bạn cũ: '+pet[0]);
}
vm.runInContext(fs.readFileSync(path.join(__dirname,'hat-dau.js'),'utf8'),context);
context.beanMode=true;
// Dấu vân tay bảy hạt trước khi thêm Tịnh tâm, gồm tọa độ và màu từng khối.
const beanFingerprints={"dau-banh-trang-tron":"10f161a8f87d78b6000fdbd9150a4f47ffa35d6f509f4f4a99990a89ae98a3b0","dau-mon-khac":"a6ec96863d9c52fe13ca50f9c7ae4882c071f76960775ba8c57da8bbae8b7130","dau-cam-on":"5684836b117b3becca29920c3427db12f71d720198da1460fe3776c5b6fa1f3a","dau-tra-sua":"7f3d0aeab76265b4898d7550842c7e55fbbd5eb5010dc721413c53b70db2c018","dau-ca-phe":"48ed5ea0e2d24a72d942cd3bf1a433903893ecac263820ca71ebd3fa6f1880e2","dau-bua-trua":"6340a4227b5010257839c38cd9655cffea7b5d5c7102adc7208d1a0363cc12fe","dau-do-tay":"f0e6cc5558adbd80a14321adc9308399d04d215fd445d79bf16b5410888b7054"};
for(const [id,expected] of Object.entries(beanFingerprints)){
  const actual=require('node:crypto').createHash('sha256').update(JSON.stringify(collect(context.build(id,'chao',2)))).digest('hex');
  if(actual!==expected)throw Error('Đổi khối hạt cũ: '+id);
}
const expectedBeans=[['dau-cam-on','Đậu Cảm Ơn'],['dau-tra-sua','Tặng kèm trà sữa'],['dau-ca-phe','Tặng kèm cà phê'],['dau-bua-trua','Tặng kèm bữa trưa mai'],['dau-banh-trang-tron','Tặng kèm bánh tráng trộn'],['dau-do-tay','Tặng kèm một lần đỡ ca bận'],['dau-mon-khac','Tặng kèm món khác']];
if(JSON.stringify(context.window.HAT_DAU.pets.map(p=>p.slice(0,2)))!==JSON.stringify(expectedBeans))throw Error('Sai tên hoặc thứ tự bảy hạt');
function beanPart(root,name){return root.children.find(o=>o.userData.part===name).children[0]?.userData.voxels||[];}
function checkBean(root){
  const body=beanPart(root,'body'),arms=beanPart(root,'arms'),fine=beanPart(root,'features');
  const all=new Set([...body,...arms].map(v=>v.slice(0,3).join(',')));
  const queue=[body[0].slice(0,3)],seen=new Set([queue[0].join(',')]);
  for(let i=0;i<queue.length;i++)for(let axis=0;axis<3;axis++)for(const sign of [-1,1]){
    const next=queue[i].slice();next[axis]+=sign;const key=next.join(',');if(all.has(key)&&!seen.has(key)){seen.add(key);queue.push(next);}
  }
  if(seen.size!==all.size)throw Error('Tay đậu rời thân');
  const columns=new Map();for(const v of fine){const key=v[0]+','+v[1];if(!columns.has(key))columns.set(key,[]);columns.get(key).push(v[2]);}
  if(!fine.some(v=>v[3]==='#ffffff')||!fine.some(v=>v[3]==='#3b2f2a'))throw Error('Thiếu mắt đậu');
  for(const [key,zs] of columns){
    const [x,y]=key.split(',').map(Number);const base=Math.max(...body.filter(v=>v[0]===Math.round(x/4)&&v[1]===Math.round(y/4)).map(v=>v[2]));
    zs.sort((a,b)=>a-b);if(zs[0]!==base*4+2||zs.some((z,i)=>i&&z!==zs[i-1]+1))throw Error('Mắt đậu rời mặt');
  }
}
// Kiểm khả năng đọc mặt và khoảng trống giữa miệng với món quà.
function checkBeanDetails(root,id){
  const fine=beanPart(root,'features'),props=beanPart(root,'props');
  const mouth=fine.filter(v=>v[3]==='#3b2f2a'&&v[1]<10);
  if(mouth.length<12)throw Error('Miệng đậu thiếu nét đậm');
  for(const sign of [-1,1]){
    const eye=fine.filter(v=>v[3]==='#3b2f2a'&&v[1]>=10&&Math.sign(v[0]+2)===sign);
    const width=(Math.max(...eye.map(v=>v[0]))-Math.min(...eye.map(v=>v[0]))+1)/4;
    const height=(Math.max(...eye.map(v=>v[1]))-Math.min(...eye.map(v=>v[1]))+1)/4;
    if(width<1.7||height<2.7||height<=width)throw Error('Mắt đậu quá nhỏ');
    const glints=fine.filter(v=>v[3]==='#ffffff'&&Math.sign(v[0]+2)===sign);
    if(new Set(glints.map(v=>v[0]+','+v[1])).size<4)throw Error('Mắt thiếu đốm sáng');
  }
  const blush=fine.filter(v=>['#ffc2c8','#df668b','#ef7899'].includes(v[3]));
  if(new Set(blush.map(v=>v[0]+','+v[1])).size<56)throw Error('Má đậu quá nhỏ');
  if(id==='dau-tra-sua'&&!blush.every(v=>v[3]==='#ffc2c8'))throw Error('Má đậu đỏ thiếu tương phản');
  for(const deg of [0,25,90,180,270]){
    const a=deg*Math.PI/180;
    const project=(v,scale)=>{
      const x=scale*(v[0]*Math.cos(a)+v[2]*Math.sin(a));
      const z=scale*(-v[0]*Math.sin(a)+v[2]*Math.cos(a));
      return [x,scale*v[1]*Math.cos(.22)-z*Math.sin(.22),scale*v[1]*Math.sin(.22)+z*Math.cos(.22)];
    };
    const halfX=.375*(Math.abs(Math.cos(a))+Math.abs(Math.sin(a)));
    const halfY=.375*(Math.cos(.22)+Math.sin(.22)*(Math.abs(Math.cos(a))+Math.abs(Math.sin(a))));
    for(const m of mouth){const mp=project(m,.25);
      for(const p of props){const pp=project(p,.5);
        if(pp[2]>mp[2]&&Math.abs(pp[0]-mp[0])<halfX&&Math.abs(pp[1]-mp[1])<halfY)
          throw Error('Món quà che miệng: '+id+' '+deg);
      }
    }
  }
  if(id==='dau-bua-trua'){
    if(props.some(v=>v[1]>-4))throw Error('Bento còn nắp cao');
    for(const color of ['#a8553c','#ffffff','#3b2f2a','#f3c34c','#55985b'])
      if(!props.some(v=>v[3]===color))throw Error('Bento thiếu cơm, mè, trứng hoặc rau');
    const divider=props.filter(v=>v[0]===0&&v[3]==='#a8553c');
    if(new Set(divider.map(v=>v[2])).size<9)throw Error('Bento thiếu vách ngăn');
    const sticks=props.filter(v=>v[3]==='#79513f');
    if(new Set(sticks.map(v=>v[1])).size!==2||new Set(sticks.map(v=>v[2])).size!==1)
      throw Error('Đũa chưa nằm ngang');
  }
}
function checkNewGift(root,id){
  const props=beanPart(root,'props');
  const palette=id==='dau-banh-trang-tron'?['#f7efe2','#eba04f','#b9d66b','#4f9a5b','#fffdf5','#f6c64e','#d8483e','#c79757','#d8b77d']:['#fff4e3','#f58fa8'];
  for(const color of palette)if(!props.some(v=>v[3]===color))throw Error('Thiếu chi tiết quà: '+color);
  if(id==='dau-banh-trang-tron'){
    const bag=props.filter(v=>v[3]==='#f7efe2');
    const width=vs=>Math.max(...vs.map(v=>v[0]))-Math.min(...vs.map(v=>v[0]));
    if(width(bag.filter(v=>v[1]>=-5))<=width(bag.filter(v=>v[1]<=-14)))throw Error('Miệng túi chưa loe');
    if(props.filter(v=>v[3]==='#eba04f'&&v[1]>-5).length<3)throw Error('Sợi chưa ló khỏi túi');
  }
  // Hai hạt mới giữ cùng hình học thân, mặt, tay và mầm của đậu cảm ơn.
  const reference=context.build('dau-cam-on','chao',2);
  for(const part of ['body','arms','sprout','features']){
    const coords=r=>beanPart(r,part).map(v=>v.slice(0,3));
    if(JSON.stringify(coords(root))!==JSON.stringify(coords(reference)))throw Error('Đổi khuôn đậu mới: '+part);
  }
}
for(const id of ['dau-banh-trang-tron','dau-mon-khac'])checkNewGift(context.build(id,'chao',2),id);
let giftMutations=0;
for(const [id,color] of [['dau-banh-trang-tron','#eba04f'],['dau-banh-trang-tron','#f7efe2'],['dau-mon-khac','#f58fa8']]){
  const root=context.build(id,'chao',2);
  beanPart(root,'props').filter(v=>v[3]===color).forEach(v=>v[3]='#000000');
  try{checkNewGift(root,id);}catch(e){giftMutations++;continue;}
  throw Error('Lọt đột biến món quà');
}
console.log(`Quà mới: khuôn đậu giữ nguyên, túi loe có sợi ló lên; bắt ${giftMutations}/3 đột biến.`);
let beanAngles=0,beanMutations=0;
for(const pet of context.window.HAT_DAU.pets){
  const root=context.build(pet[0],'chao',2);checkBean(root);checkBeanDetails(root,pet[0]);
  const {corners}=collect(root),cameraBounds=context.rotationBounds(corners);
  context.camera={position:{set(){}},lookAt(x,y,z){this.target={x,y,z};},updateProjectionMatrix(){}};
  context.fitCamera({cameraBounds,level:'2'});const camera=context.camera,c=Math.cos(.22),n=Math.sin(.22),cy=camera.target.y*c-camera.target.z*n;
  // Một vòng đủ 360 độ, kể cả biên nhún. rotationBounds dùng cực trị giải tích.
  for(let deg=0;deg<360;deg++){
    const a=deg*Math.PI/180;
    for(const p of corners){const x=p.x*Math.cos(a)+p.z*Math.sin(a);const z=-p.x*Math.sin(a)+p.z*Math.cos(a);const y=p.y*c-z*n-cy;
      if(x<=camera.left||x>=camera.right||y-.16<=camera.bottom||y+.16>=camera.top)throw Error('Đậu cắt khung: '+pet[0]+' '+deg);
    }beanAngles++;
  }
  for(const kind of ['eye','left','right']){
    const broken=context.build(pet[0],'chao',2);
    if(kind==='eye')beanPart(broken,'features').forEach(v=>v[2]+=8);
    else beanPart(broken,'arms').forEach(v=>{if(v[0]*(kind==='left'?-1:1)>0)v[0]+=30;});
    try{checkBean(broken);}catch(e){beanMutations++;continue;}throw Error('Lọt đột biến đậu: '+kind);
  }
}
console.log(`Đậu: 7 hình, ${beanAngles} góc không cắt khung; mắt và tay liền; bắt ${beanMutations}/21 đột biến; 7 hạt và 8 dấu vân tay cũ giữ nguyên.`);

let beanDetailMutations=0;
for(const kind of ['mouth','eye','blush','lid','divider','chopsticks']){
  const root=context.build('dau-bua-trua','chao',2);
  const fine=beanPart(root,'features'),props=beanPart(root,'props');
  if(kind==='mouth')fine.filter(v=>v[1]<10&&v[3]==='#3b2f2a').forEach(v=>v[3]='#936045');
  if(kind==='eye')fine.filter(v=>v[1]>=10).forEach(v=>v[1]=15);
  if(kind==='blush')fine.filter(v=>v[3]==='#ef7899').forEach(v=>v[3]='#f2cb5e');
  if(kind==='lid')props.push([0,2,10,'#a8553c']);
  if(kind==='divider')props.filter(v=>v[0]===0&&v[3]==='#a8553c').forEach(v=>v[3]='#ffffff');
  if(kind==='chopsticks')props.find(v=>v[3]==='#79513f')[1]+=1;
  try{checkBeanDetails(root,'dau-bua-trua');}catch(e){beanDetailMutations++;continue;}
  throw Error('Lọt đột biến chi tiết đậu: '+kind);
}
console.log(`Chi tiết đậu: mặt rõ, món quà cách miệng ở năm góc, bento hai ngăn; bắt ${beanDetailMutations}/6 đột biến.`);

// Bộ Tịnh tâm: kiểm khối thật, không chỉ metadata.
vm.runInContext(fs.readFileSync(path.join(__dirname,'tinh-tam.js'),'utf8'),context);
context.beanMode=false;context.calmMode=true;
const calm=(id,pose='nghi',step=0,turn=0)=>context.build(id,pose,2,step,turn);
function checkCalmFace(root){
  const body=beanPart(root,'body'),fine=beanPart(root,'features'),columns=new Map();
  for(const v of fine){const k=v[0]+','+v[1];if(!columns.has(k))columns.set(k,[]);columns.get(k).push(v[2]);}
  if(!fine.some(v=>v[3]==='#3b2f2a')||!fine.some(v=>v[3]==='#f58fa8'))throw Error('Thiếu mặt Tịnh tâm');
  for(const [key,zs] of columns){const [x,y]=key.split(',').map(Number),base=Math.max(...body.filter(v=>v[0]===Math.round(x/4)&&v[1]===Math.round(y/4)).map(v=>v[2]));zs.sort((a,b)=>a-b);if(zs[0]!==base*4+2||zs.some((z,i)=>i&&z!==zs[i-1]+1))throw Error('Mắt Tịnh tâm rời mặt');}
}
function checkBeads(root){
  const beads=root.children.filter(g=>g.userData.part.startsWith('bead-'));
  if(beads.length!==18)throw Error('Sai 18 hạt');
  const world=beads.map(b=>collect({...root,children:[b]}).cells);
  for(let i=0;i<beads.length;i++){
    const data=beads[i].children[0].userData.voxels;
    if(data.filter(v=>v[3]==='#e0b184').length!==1)throw Error('Hạt thiếu một đốm sáng');
    // Khoảng cách giữa hai hộp voxel, kể cả tiếp xúc cạnh hoặc góc.
    let gap=Infinity;
    for(const a of world[i])for(const b of world[(i+1)%18]){
      const d=a.slice(0,3).map((n,k)=>Math.max(0,Math.abs(n-b[k])-1));
      gap=Math.min(gap,Math.hypot(...d));
    }
    if(gap<1||gap>2)throw Error('Hai hạt kề nhau chạm khối hoặc khe ngoài 1 tới 2 khối');
  }
  const cord=beanPart(root,'cord');
  if(cord.some(v=>v[3]!=='#f6d27a')||extent(cord,2)!==1)throw Error('Dây không mảnh một khối màu vàng');
}
function checkContact(root,hit){
  const world=name=>collect({...root,children:root.children.filter(g=>g.userData.part===name)}).cells;
  const body=world('body'),head=world('mallet').filter(v=>v[3]==='#d8485e');
  const touches=head.some(v=>body.some(b=>v.slice(0,3).every((n,i)=>Math.abs(n-b[i])<=.75)));
  if(touches!==hit)throw Error('Sai tiếp xúc chày');
}
// Tỉ lệ và các chi tiết nhận diện: chặn thân dẹt, đệm nóng, quai kín, tua mỏng.
function extent(data,axis,scale=1){return (Math.max(...data.map(v=>v[axis]))-Math.min(...data.map(v=>v[axis]))+1)*scale;}
function checkCalmShape(root,id,pose){
  const body=beanPart(root,'body');
  if(id==='go-mo'){
    if(extent(body,0)!==20||extent(body,1)/extent(body,0)<.85||extent(body,2)<17)throw Error('Mõ còn dẹt');
    for(const color of ['#b9633f','#d5855c'])if(!body.some(v=>v[3]===color))throw Error('Thiếu màu gỗ');
    const pad=beanPart(root,'cushion');
    if(extent(pad,0)!==24||extent(pad,1)>3||pad.some(v=>!['#a8dccb','#f7c3d0'].includes(v[3])))throw Error('Sai gối bạc hà sen hồng');
    const handle=beanPart(root,'handle');
    if(extent(handle,0,.5)<8||extent(handle,1,.5)<4||!handle.some(v=>v[1]>=24)||handle.some(v=>Math.abs(v[0]-1)<3&&v[1]===22))throw Error('Quai thiếu lỗ rỗng');
    const slit=body.filter(v=>v[3]==='#5a2c1c');
    if(!slit.some(v=>v[0]===0&&v[1]===-5)||![-7,8].every(x=>slit.filter(v=>Math.abs(v[0]-x)<=1&&Math.abs(v[1]+3)<=1).length>=5))throw Error('Khe không cong hoặc thiếu lỗ cuối');
    const frontCell=(x,y)=>body.filter(v=>v[0]===x&&v[1]===y).sort((a,b)=>b[2]-a[2])[0];
    for(let x=-5;x<=6;x++){
      const column=slit.filter(v=>v[0]===x);
      if(column.length!==1)throw Error('Khe không dày đúng một khối');
      for(const dy of [-1,1])if(frontCell(x,column[0][1]+dy)?.[3]!=='#b9633f')throw Error('Thiếu gỗ trên hoặc dưới khe');
    }
    if(body.some(v=>v[1]<-5&&v[3]!=='#b9633f'))throw Error('Đáy còn mảng tối');
    const shine=body.filter(v=>v[3]==='#d5855c');
    if(extent(shine,0)!==4||extent(shine,1)!==5||shine.some(v=>v[0]>-4||v[1]<3)||shine.length>=20)throw Error('Vai sáng chưa bo tròn hoặc chạm mặt');
    const curls=beanPart(root,'curls');
    for(const sign of [-1,1]){const side=curls.filter(v=>v[0]*sign>0);if(side.length<35||extent(side,0,.5)<4||extent(side,1,.5)<4)throw Error('Vân mây thành chấm');}
    const mallet=beanPart(root,'mallet'),red=mallet.filter(v=>v[3]==='#d8485e');
    if(extent(red,0,.5)<4.5||extent(red,1,.5)<4.5)throw Error('Đầu chày nhỏ');
    if(pose==='go'){
      const sound=beanPart(root,'sound'),remaining=new Set(sound.map(v=>v.slice(0,3).join(',')));let components=0;
      while(remaining.size){components++;const queue=[[...remaining][0].split(',').map(Number)];remaining.delete(queue[0].join(','));
        for(let i=0;i<queue.length;i++)for(let x=-1;x<=1;x++)for(let y=-1;y<=1;y++)for(let z=-1;z<=1;z++){const p=queue[i].map((n,k)=>n+[x,y,z][k]),key=p.join(',');if(remaining.delete(key))queue.push(p);}
      }
      if(components!==3)throw Error('Ba vạch âm thanh chưa liền nét');
    }
  }else{
    if(extent(body,0)!==15)throw Error('Sai cỡ hạt cái');
    for(const bead of root.children.filter(g=>g.userData.part.startsWith('bead-')))if(extent(bead.children[0].userData.voxels,0,bead.scale.x)!==5)throw Error('Sai cỡ hạt nhỏ');
    const lotus=beanPart(root,'lotus'),tassel=beanPart(root,'tassel'),threads=tassel.filter(v=>v[3]!=='#f6d27a');
    if(extent(lotus,0,.5)<6.5||Math.max(...lotus.map(v=>v[1]))*.5>2||Math.min(...lotus.map(v=>v[1]))*.5>Math.max(...body.map(v=>v[1]))+.5)throw Error('Sen chưa cài đầu');
    if(extent(threads,2,.5)<3||extent(threads,1,.5)<7.5||!tassel.some(v=>v[3]==='#f6d27a'))throw Error('Tua quá mỏng hoặc thiếu nút');
    const row=y=>threads.filter(v=>v[1]===y);
    if(extent(row(-31),0,.5)!==2||extent(row(-43),0,.5)!==5||extent(tassel.filter(v=>v[3]==='#f6d27a'),0,.5)!==3)throw Error('Tua chưa xoè hoặc sai nút vàng');
    const ends=new Map();for(const v of threads)ends.set(v[0],Math.min(ends.get(v[0])??Infinity,v[1]));
    if(new Set(ends.values()).size<3)throw Error('Đáy tua chưa so le');
    for(const sign of [-1,1])if(beanPart(root,'arms').filter(v=>v[0]*sign>=7&&v[3]==='#a56f4d').length<8)throw Error('Thiếu bàn tay nắm hạt');
  }
}
let shapeMutations=0;
for(const kind of ['flat','pad','handle','slit','cloud','mallet','sound','lotus','tassel']){
  const id=['lotus','tassel'].includes(kind)?'lan-chuoi':'go-mo',r=calm(id,'go');
  if(kind==='flat')beanPart(r,'body').forEach(v=>v[1]*=.5);
  if(kind==='pad')beanPart(r,'cushion')[0][3]='#f3b24f';
  if(kind==='handle')beanPart(r,'handle').push([1,22,0,'#8f4a30']);
  if(kind==='slit')beanPart(r,'body').filter(v=>v[3]==='#5a2c1c').forEach(v=>v[1]=-3);
  if(kind==='cloud')beanPart(r,'curls').forEach(v=>v[1]=0);
  if(kind==='mallet')beanPart(r,'mallet').filter(v=>v[3]==='#d8485e').forEach(v=>v[1]=0);
  if(kind==='sound')beanPart(r,'sound').push([99,99,99,'#f6d27a']);
  if(kind==='lotus')beanPart(r,'lotus').forEach(v=>v[1]+=15);
  if(kind==='tassel')beanPart(r,'tassel').forEach(v=>v[2]=0);
  try{checkCalmShape(r,id,'go');}catch(e){shapeMutations++;continue;}throw Error('Lọt đột biến hình: '+kind);
}
console.log(`Nhận diện mõ và chuỗi: bắt ${shapeMutations}/9 đột biến hình.`);
let calmAngles=0;
for(const id of ['lan-chuoi','go-mo'])for(const pose of ['nghi',id==='lan-chuoi'?'lan':'go'])for(let step=0;step<(id==='lan-chuoi'?4:1);step++)for(let turn=0;turn<(id==='lan-chuoi'?2:1);turn++){
  const root=calm(id,pose,step,turn);checkCalmShape(root,id,pose);checkCalmFace(root);if(id==='lan-chuoi')checkBeads(root);else checkContact(root,pose==='go');
  const {corners}=collect(root),cameraBounds=context.window.TINH_TAM.bounds(id);
  context.fitCamera({cameraBounds,level:'2'});const cam=context.camera,ct=Math.cos(.22),st=Math.sin(.22),cy=cam.target.y*ct-cam.target.z*st;
  for(let deg=0;deg<360;deg++){const a=deg*Math.PI/180,ca=Math.cos(a),sa=Math.sin(a);for(const p of corners){const x=p.x*ca+p.z*sa,z=-p.x*sa+p.z*ca,y=p.y*ct-z*st-cy;if(x<=cam.left||x>=cam.right||y<=cam.bottom||y>=cam.top)throw Error('Tịnh tâm cắt khung');}calmAngles++;}
}
function signature(root,parts){return JSON.stringify(collect({...root,children:root.children.filter(g=>!parts||parts.some(p=>g.userData.part.startsWith(p)))}).cells.map(v=>v.map(n=>typeof n==='number'?Number(n.toFixed(7)):n)).sort((a,b)=>JSON.stringify(a).localeCompare(JSON.stringify(b))));}
for(let turn=0;turn<2;turn++){
  if(signature(calm('lan-chuoi','lan',4,turn))!==signature(calm('lan-chuoi','lan',0,turn+1)))throw Error('Bước 4 không nối bước 0');
  for(let step=1;step<=4;step++)if(signature(calm('lan-chuoi','lan',step,turn),['body','tassel','arms'])!==signature(calm('lan-chuoi','lan',0,turn),['body','tassel','arms']))throw Error('Hạt cái hoặc tua bị trượt');
}
if(signature(calm('lan-chuoi','lan',0,0))!==signature(calm('lan-chuoi','lan',0,2)))throw Error('Chu kỳ hai nấc bị giật');
if(signature(calm('lan-chuoi','lan',0,0),['bead-'])===signature(calm('lan-chuoi','lan',0,1),['bead-']))throw Error('Thiếu chẵn lẻ màu');
let calmMutations=0;
for(const kind of ['eye','bead','touch','rest','hit']){const r=calm(['bead','touch'].includes(kind)?'lan-chuoi':'go-mo',kind==='hit'?'go':'nghi');if(kind==='eye')beanPart(r,'features').forEach(v=>v[2]+=3);if(kind==='bead')r.children.splice(r.children.findIndex(g=>g.userData.part==='bead-0'),1);if(kind==='touch'){const beads=r.children.filter(g=>g.userData.part.startsWith('bead-'));Object.assign(beads[1].position,beads[0].position);}if(kind==='rest'||kind==='hit')beanPart(r,'mallet').forEach(v=>{v[0]+=kind==='rest'?-16:40;v[1]+=kind==='rest'?-14:0;});try{if(kind==='eye')checkCalmFace(r);else if(['bead','touch'].includes(kind))checkBeads(r);else checkContact(r,kind==='hit');}catch(e){calmMutations++;continue;}throw Error('Lọt đột biến Tịnh tâm: '+kind);}
for(const id of ['lan-chuoi','go-mo']){const s={pet:[id],pose:'nghi',step:0,turn:0,queue:7},tick=context.window.TINH_TAM.tick;for(let t=0;t<=4000;t+=25)tick(s,t,false);if(s.queue||s.turn!==7||s.pose!=='nghi'||s.step!==0)throw Error('Mất lượt bấm nhanh');s.queue=3;tick(s,4100,true);if(s.queue||s.turn!==10||s.pose!=='nghi')throw Error('Giảm chuyển động còn hàng đợi');}
console.log(`Tịnh tâm: ${calmAngles} góc, mắt liền mặt, 18 hạt, tiếp xúc chày, nối vòng hai nấc, 7 lượt liên tục; bắt ${calmMutations}/5 đột biến.`);
// Kiểm nút thật của bộ mới, giảm chuyển động và âm thanh chỉ sau thao tác.
const uiContext={window:{},performance:{now:()=>100},document:{createElement(){return {children:[],appendChild(c){this.children.push(c);},setAttribute(){}};}}};
vm.createContext(uiContext);vm.runInContext(fs.readFileSync(path.join(__dirname,'tinh-tam.js'),'utf8'),uiContext);
for(const id of ['lan-chuoi','go-mo']){
  const s={pet:[id],pose:'nghi'},host={children:[],appendChild(c){this.children.push(c);}};let redraws=0;
  uiContext.window.TINH_TAM.controls(s,host,()=>redraws++,()=>true);
  for(let i=0;i<7;i++)host.children[0].onclick();
  if(s.count!==7||s.turn!==7||s.queue!==0||s.pose!==(id==='lan-chuoi'?'lan':'go')||redraws!==7)throw Error('Nút giảm chuyển động sai');
  uiContext.window.TINH_TAM.tick(s,1000,true);if(s.pose!=='nghi'||s.holdUntil)throw Error('Dáng giảm chuyển động chưa về nghỉ');
  if(host.children[1].textContent!==(id==='lan-chuoi'?'7 hạt':'7 tiếng'))throw Error('Đếm lượt sai');
}
console.log('Nút: bảy lần bấm, bộ đếm và đổi dáng ngay khi giảm chuyển động đạt.');
let audioContexts=0,oscillators=0;
uiContext.window.AudioContext=class {
  constructor(){audioContexts++;this.currentTime=0;this.destination={};}
  resume(){return Promise.resolve();}
  createOscillator(){oscillators++;return {frequency:{setValueAtTime(){}},connect(){},start(){},stop(){},disconnect(){}};}
  createGain(){return {gain:{setValueAtTime(){},exponentialRampToValueAtTime(){}},connect(){},disconnect(){}};}
};
const soundHost={children:[],appendChild(c){this.children.push(c);}},soundState={pet:['go-mo'],pose:'nghi'};
uiContext.window.TINH_TAM.controls(soundState,soundHost,()=>{},()=>false);
if(audioContexts||oscillators)throw Error('Âm thanh tự phát');
uiContext.window.TINH_TAM.toggleSound();soundHost.children[0].onclick();
if(audioContexts||oscillators)throw Error('Tắt tiếng vẫn phát');
uiContext.window.TINH_TAM.toggleSound();soundHost.children[0].onclick();soundHost.children[0].onclick();
if(audioContexts!==1||oscillators!==6)throw Error('Âm thanh không tái dùng context');
console.log('Âm thanh: chỉ tạo từ nút gõ, tắt tiếng có hiệu lực, tái dùng một AudioContext.');
