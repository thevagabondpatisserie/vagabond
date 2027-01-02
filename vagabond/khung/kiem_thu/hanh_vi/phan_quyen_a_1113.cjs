/* Chạy nguyên app qua gia_lap_trang.js, không chép luật quyền vào ca kiểm.
 * --ghi-mau dùng NGUON_APP là app của commit gốc. Không gọi mạng/site. */
'use strict';
const fs=require('fs'), path=require('path'), vm=require('vm'), assert=require('assert');
const dom=require('./dom_gia.js');
const qsa=dom.ElementGia.prototype.querySelectorAll;
dom.ElementGia.prototype.querySelectorAll=function(q){try{return qsa.call(this,q);}catch(e){if(/khong hieu/.test(e.message))return [];throw e;}};
const tl=dom.taiLieuGia();const nghe={};tl.addEventListener=(k,f)=>(nghe[k]||(nghe[k]=[])).push(f);tl.dispatchEvent=e=>(nghe[e.type]||[]).forEach(f=>f(e));tl.readyState='loading';
tl.head=tl.head||tl.createElement('head');tl.documentElement=tl.documentElement||tl.createElement('html');
const root=tl.createElement('div');root.id='vgb';tl.body.appendChild(root);
const kho=()=>{const m={};return{getItem:k=>m[k]??null,setItem:(k,v)=>{m[k]=String(v);},removeItem:k=>{delete m[k];}};};
const g={console,document:tl,navigator:{userAgent:'node',onLine:true},
 location:{href:'https://app.invalid/bep',pathname:'/bep',hostname:'app.invalid',search:'',hash:'',origin:'https://app.invalid',replace(){},reload(){}},
 history:{pushState(){},replaceState(){},back(){},state:null},frappe:{session:{user:'thu@example.invalid'},csrf_token:'x'},
 localStorage:kho(),sessionStorage:kho(),fetch:()=>{throw Error('Ca không gọi mạng');},
 setTimeout:()=>0,clearTimeout(){},setInterval:()=>0,clearInterval(){},requestAnimationFrame:f=>f(),
 matchMedia:()=>({matches:false,addEventListener(){},addListener(){}}),addEventListener(){},removeEventListener(){},getComputedStyle:()=>({}),URL,URLSearchParams,Blob,Intl,TextEncoder};
g.window=g;g.self=g;vm.createContext(g);
const app=process.env.NGUON_APP||path.resolve(__dirname,'../../../public/js/app_bep.js');
let src=fs.readFileSync(app,'utf8');const end=src.lastIndexOf('\n})();');assert(end>0);
src=src.slice(0,end)+'\nwindow.__run=function(c){return eval(c);};'+src.slice(end);
new vm.Script(src,{filename:'app_bep.js'}).runInContext(g);
const run=c=>g.__run(c);
run('rawCall=async function(){return {};}; S.user="thu@example.invalid"; S.wh=["Kho giả"]; S.me={full_name:"Ca thử",bo_phan:""};');
async function measure(c){
 g.caseData=c;
 run('VGB_ATL_TAO=!!window.caseData.context.atelier_tao; S.roles=window.caseData.vai; S.quyenNen=window.caseData.context.quyen_nen; S.chamCong=window.caseData.context.cham_cong; S.hoSoNv=window.caseData.context.ho_so_nv; S.coBrief=window.caseData.context.brief; S.coKeHoach=window.caseData.context.ke_hoach_mkt; S.coTimSi=window.caseData.context.tim_si; VGB_KHUNG_CO=window.caseData.context.danh_muc; VGB_DONG_GOC=null; VGB_HUB={};');
 if(c.payload){g.payload=c.payload;run('tcNhanQuyen(window.payload,S.user);');}
 const html=await run('tcDungHtml({})');run('frame(APPNAME, "")');
 tl.getElementById('vgbBody').innerHTML=html;
 run('vgbGomNhom()');
 return JSON.parse(JSON.stringify(run('({keys:Object.keys(VGB_HUB).sort(),nhom:VGB_NHOM,hub:VGB_HUB,dm:VGB_DM,rieng:VGB_O_RIENG,html:document.getElementById("vgbBody").innerHTML})')));
}
async function main(){
 if(process.argv[2]==='--trang-thai')return states();
 const cases=JSON.parse(fs.readFileSync(process.argv[2],'utf8'));const out=[];
 for(const c of cases){const r=await measure(c);out.push({ten:c.ten,vai:c.vai,context:c.context,keys:r.keys,bo_cuc:r.nhom.map(n=>({k:n.k,keys:n.keys.filter(k=>r.hub[k]),nhom:(n.nhom||[]).map(x=>({t:x.t,keys:x.keys.filter(k=>r.hub[k])}))})),nhan:Object.fromEntries(r.keys.map(k=>[k,r.hub[k].ten])),lon:/data-nhom="HNGD"/.test(r.html),app:/data-nhom="ATAPP"/.test(r.html)});}
 if(process.env.META){fs.writeFileSync(process.env.META,JSON.stringify(await measure(cases[cases.length-1]),null,2));}
 if(process.env.HELPERS){
 const names=JSON.parse(fs.readFileSync(process.env.HELPERS,'utf8'));let roles=[...new Set(cases.flatMap(c=>c.vai))];const h={};
 for(const n of names){h[n]=[];for(const r of roles){g.roles=[r];run('S.roles=window.roles; S.quyenNen=null; S.chamCong=null;');if(run(n+'()'))h[n].push(r);}}
 fs.writeFileSync('/tmp/phan-quyen-a/helpers.json',JSON.stringify(h,null,2));
 }
 console.log(JSON.stringify(out));
}
if(require.main===module)main().catch(e=>{console.error(e);process.exitCode=1;});
module.exports={measure,run,g,tl,main};

async function states(){
 const flush=async()=>{for(let i=0;i<80;i++)await Promise.resolve();};
 run('VGB_ATL["AT:dau"]={ten:"App giả"};tcCuaQuyen();');
 assert(run('!!VGB_ATL["AT:dau"]'),'khởi tạo quyền lần đầu không xoá app vừa mở bằng link');
 run('delete VGB_ATL["AT:dau"];');
 const waiting=[];g.apiCalls=[];
 g.reply=(m,a)=>{g.apiCalls.push(m);if(m==='vagabond.nhan_su.khoi_dong'||m==='vagabond.nhan_su.o_duoc_vao'||m==='vagabond.ghim.lay')return new Promise((yes,no)=>waiting.push({m,yes,no}));return Promise.resolve(m==='frappe.client.get_list'?[]:{});};
 run('rawCall=function(m,a){return window.reply(m,a);}; S.wh=[]; S.stack=[scrHome];');
 const opening=run('scrHome()');await flush();
 assert(!tl.getElementById('tcThuQuyen'),'đang tải không có Thử lại');
 assert(run('!!VGB_HUB.NSCC'),'tải chậm còn Chấm công');
 assert(!run('VGB_HUB.PAY'),'tải chậm không hiện Duyệt chi');
 const boot=waiting.find(x=>x.m==='vagabond.nhan_su.khoi_dong');assert(boot,'đã tới lời gọi boot');
 boot.no(new Error('Lỗi boot giả'));await opening;await flush();
 assert(tl.getElementById('tcThuQuyen'),'lỗi đầu có Thử lại');
 const retry=tl.getElementById('tcThuQuyen').onclick({type:'click'});await flush();
 const req=waiting.find(x=>x.m==='vagabond.nhan_su.o_duoc_vao');assert(req,'bấm Thử lại gọi API');
 assert(!tl.getElementById('tcThuQuyen'),'đang thử lại không giữ nút lỗi cũ');
 req.yes({user:'thu@example.invalid',ma:['NSCC','NSLV','ACC','PAY'],danh_muc:{}});await retry;
 assert(run('!!VGB_HUB.PAY'),'thử lại thành công nhận danh sách mới');
 assert.deepStrictEqual(JSON.parse(JSON.stringify(run('Object.keys(VGB_HUB).sort()'))),['ACC','NSCC','NSLV','PAY'],'lớp gom không tự thêm ô ngoài danh sách máy chủ');
 run('tcLoiQuyen();');await run('tcVeQuyen()');
 const failedRetry=tl.getElementById('tcThuQuyen').onclick({type:'click'});await flush();
 waiting.filter(x=>x.m==='vagabond.nhan_su.o_duoc_vao').at(-1).no(new Error('Mạng thử lỗi'));await failedRetry;
 assert.strictEqual(run('TC_QUYEN.trang_thai'),'loi');
 for(const reply of [null,{user:'thu@example.invalid',ma:[]},{user:'khac@example.invalid',ma:['PAY']},{user:'thu@example.invalid',ma:['PAY'],loi:true}]){
  g.data=reply;run('tcNhanQuyen(window.data,S.user);');await run('tcVeQuyen()');
  assert(!run('VGB_HUB.PAY'),'lỗi/rỗng/sai người phải đóng ô riêng');
  assert(!(await run('tcDungHtml({})')).includes('data-go="PAY"'),'lớp dựng HTML không chứa ô vượt quyền');
  assert(run('!!VGB_HUB.NSCC'),'lỗi/rỗng/sai người còn Chấm công');
  assert(tl.getElementById('tcThuQuyen'),'lỗi/rỗng phải có Thử lại');
 }
 const hrRetry=tl.getElementById('tcThuQuyen').onclick({type:'click'});await flush();
 waiting.filter(x=>x.m==='vagabond.nhan_su.o_duoc_vao').at(-1).yes({user:'thu@example.invalid',ma:['HSNS','NSCC'],danh_muc:{},cham_cong:{},ho_so_nv:{tt:'Chưa gửi',nhan:['Ca thử']}});
 await hrRetry;
 assert(run('!!VGB_HUB.HSNS'),'thử lại sau boot lỗi dựng được ô hồ sơ');
 assert.strictEqual(run('S.hoSoNv.nhan[0]'),'Ca thử','nhận ngữ cảnh hồ sơ cùng danh sách mới');
 run('tcNhanQuyen({user:S.user,ma:["PAY","NSCC"]},S.user);tcNhanQuyen({user:S.user,ma:["ACC"]},S.user,TC_QUYEN.luot-1);');
 assert(run('tcCo("PAY")'),'bỏ lời đáp cũ');
 run('tcNhanQuyen({user:S.user,ma:["PAY","ACC","NSCC"],danh_muc:{}},S.user);');await run('tcVeQuyen()');
 run('VGB_GHIM=["PAY"];vgbVeLaiGhim();');assert(tl.getElementById('vgbGhimW').innerHTML.includes('PAY'));
 run('tcNhanQuyen({user:S.user,ma:["ACC"],danh_muc:{}},S.user);');
 assert(!(await run('tcDungHtml({})')).includes('data-go="Purchase"'),'card vô điều kiện cũ cũng phải lọc');
 const old=run('TC_QUYEN');
 run('S.user="khac@example.invalid"; frappe.session.user=S.user;tcCuaQuyen();');
 assert.notStrictEqual(run('TC_QUYEN'),old);assert(!run('tcCo("PAY")'));assert.strictEqual(run('VGB_GHIM'),null);
 // Lời đáp ghim của người trước không được mang app riêng sang người sau.
 const pin=waiting.find(x=>x.m==='vagabond.ghim.lay');assert(pin);
 pin.yes({ghim:['PAY','AT:gia'],atelier:{'AT:gia':{ten:'App giả'}},atelier_tao:true});await flush();
 assert(!run('tcCo("AT:gia")'));assert.strictEqual(run('VGB_GHIM'),null);
 run('tcNhanQuyen({user:"thu@example.invalid",ma:["PAY"]},"thu@example.invalid");');assert(!run('tcCo("PAY")'));
 // Kiểm mọi khung vẽ lại, không chỉ trạng thái cuối, với quyền còn nhớ.
 run('tcNhanQuyen({user:S.user,ma:["PAY","NSCC","ACC"],danh_muc:{}},S.user); S.masterUser=S.user; S.wh=["Kho giả"]; S.stack=[scrHome];');
 g.frames=[];
 run('var veGoc=scrHomeVe,doiGoc=tcDoiDanhSach; scrHomeVe=function(h){window.frames.push(h);return veGoc(h);};tcDoiDanhSach=function(h){window.frames.push(h);return doiGoc(h);};');
 const calls=()=>g.apiCalls.filter(m=>m==='vagabond.nhan_su.o_duoc_vao').length;
 const before=calls();await run('scrHome()');await flush();
 assert.strictEqual(calls(),before,'dưới 5 phút không gọi quyền');
 assert(g.frames.length && g.frames.every(h=>h.includes('data-go="PAY"')),'không khung nào mất ô theo quyền');
 assert(!tl.getElementById('tcThuQuyen'));assert(!tl.getElementById('vgbBody').textContent.includes('Đang tải quyền'));
 const age=()=>run('TC_QUYEN.luc=Date.now()-TC_QUYEN_GIU_MS-1;');
 age();const reopen=run('scrHome()');await reopen;await flush();
 assert.strictEqual(calls(),before+1,'quá hạn hỏi đúng một lần, không chặn mở');
 await run('scrHome()');await flush();assert.strictEqual(calls(),before+1,'đang hỏi không gọi trùng');
 assert(g.frames.every(h=>h.includes('data-go="PAY"')),'đang hỏi nền vẫn đủ ô');
 const frameCount=g.frames.length;
 waiting.filter(x=>x.m==='vagabond.nhan_su.o_duoc_vao').at(-1).yes({user:'khac@example.invalid',ma:['ACC','NSCC','PAY'],danh_muc:{}});await flush();
 assert.strictEqual(g.frames.length,frameCount,'danh sách y nguyên không vẽ lại');
 assert(run('Date.now()-TC_QUYEN.luc<TC_QUYEN_GIU_MS'),'thành công cập nhật mốc');
 for(const bad of [new Error('Nền lỗi'),{user:'khac@example.invalid',ma:[],loi:true}]){
  age();await run('scrHome()');await flush();const n=g.frames.length;
  const r=waiting.filter(x=>x.m==='vagabond.nhan_su.o_duoc_vao').at(-1);
  if(bad instanceof Error)r.no(bad);else r.yes(bad);await flush();
  assert(run('tcCo("PAY")'),'lỗi nền giữ quyền');assert.strictEqual(g.frames.length,n,'lỗi nền không vẽ lại');
  assert(!tl.getElementById('tcThuQuyen'),'lỗi nền không hiện nút lỗi đầu');
 }
 age();await run('scrHome()');await flush();const n=g.frames.length;
 waiting.filter(x=>x.m==='vagabond.nhan_su.o_duoc_vao').at(-1).yes({user:'khac@example.invalid',ma:['ACC','NSCC'],vai:[],danh_muc:{}});await flush();
 assert(g.frames.length>n,'thu hồi vai phải vẽ lại ngay');
 assert(!run('tcCo("PAY")'));assert(run('tcCo("NSCC")'));
 await run('tcVeQuyen()');
 assert(!run('vgbDanhBaNghiepVu().some(function(o){return o.k==="PAY";})'),'ô tìm theo máy chủ');
 run('VGB_GHIM=["PAY","NSCC"];vgbVeLaiGhim();');assert(!tl.getElementById('vgbGhimW').innerHTML.includes('PAY'),'ô ghim không lọt quyền cũ');
 // Luật ai cũng vào chạy trên HTML/hub thật và lối điều hướng thật.
 run('tcLoiQuyen();');await run('tcVeQuyen()');
 const common=['NSCC','NSLV','NSDK','Purchase','DNC','DXMON','TBI','BMH','ACC','CDTB','CDZR','HHGT','NBANH'];
 for(const k of common)assert(run('!!VGB_HUB['+JSON.stringify(k)+']'),k+' vẫn có ô khi hỏng quyền');
 assert(run('scrNhom(VGB_NHOM.filter(function(n){return n.k==="NS";})[0]);true'));
 assert(tl.getElementById('vgbBody').innerHTML.includes('NSCC'),'nút Chấm công lớn trong Nhân sự');
 console.log(JSON.stringify({ok:true,chung:common}));
}
module.exports.states=states;
