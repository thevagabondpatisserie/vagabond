/* Mẫu toàn trang đo bằng app thật tại 8733e429e5464f7202790afa1d8c8a39673e4f8c.
 * Đo lại: git show SHA:vagabond/public/js/app_bep.js > /tmp/app-goc.js
 * node <tệp này> --ghi-mau /tmp/app-goc.js. Không gọi site. */
'use strict';
const fs=require('fs'),path=require('path'),assert=require('assert');
const dom=require('./dom_gia.js');
// DOM giả bổ sung bộ chọn con cho các dòng phụ doanh thu, không bỏ qua chúng.
const query=dom.ElementGia.prototype.querySelectorAll;
dom.ElementGia.prototype.querySelectorAll=function(s){const m=s.match(/^(\[[^\]]+\]|[.#][\w-]+)\s+(.+)$/);return m?[...new Set(query.call(this,m[1]).flatMap(e=>e.querySelectorAll(m[2])))]:query.call(this,s);};
const desc=Object.getOwnPropertyDescriptor(dom.ElementGia.prototype,'innerHTML');
Object.defineProperty(dom.ElementGia.prototype,'innerHTML',{...desc,get(){function clear(x){delete x._html;x.children.forEach(clear);}clear(this);return desc.get.call(this);}});
for(const [name,delta] of [['previousSibling',-1],['nextSibling',1]]) Object.defineProperty(dom.ElementGia.prototype,name,{configurable:true,get(){return this.parentNode?.children[this.parentNode.children.indexOf(this)+delta]||null;}});
const doc=dom.taiLieuGia;
dom.taiLieuGia=()=>{const t=doc(),create=t.createElement;t.createElement=n=>{const e=create(n);if(n==='template')Object.defineProperty(e,'content',{get:()=>e});return e;};return t;};
const helper=require('./du_lieu_o_1113.cjs');
const cases=JSON.parse(fs.readFileSync(path.join(__dirname,'../mau_phan_quyen_a_1113.json'))).rows;
const target=require.resolve('./phan_quyen_a_1113.cjs');
async function settle(){for(let i=0;i<20;i++){for(let j=0;j<50;j++)await Promise.resolve();await new Promise(r=>setImmediate(r));}}
async function open(app,c,typing,mode,ui){
 process.env.NGUON_APP=app;delete require.cache[target];
 const {run,g,tl}=require(target);const calls=[];
 g.Date=class extends Date {constructor(...a){super(...(a.length?a:['2026-12-27T08:00:00Z']));}static now(){return 1798358400000;}};
 if(ui){tl.documentElement.classList.add("ui-b");g.__VGB_UI={v:run("APPVER")};run("uiBNap()");}
 const context={...c.context,quyen_nen:{bao_cao:true,bang_sang:true,ban_hang:true},cham_cong:{nv:1},ho_so_nv:null};
 const q={user:'thu@example.invalid',vai:c.vai,ma:helper.tinh(c.vai,context).ma,...context};
 let release;g.reply=(m,a)=>{calls.push([m,a]);if(m==='vagabond.nhan_su.khoi_dong')return new Promise(r=>release=r);
 if(m==='vagabond.nhan_su.o_duoc_vao')return Promise.resolve(q);
 if(m==='vagabond.khung.ds.danh_ba')return Promise.resolve(Object.entries(context.danh_muc||{}).map(([ma,ten])=>({ma,ten})));
 if(m==='vagabond.bao_cao.danh_sach')return new Promise(r=>setImmediate(()=>r({tong_doanh_thu:123456,so_hoa_don:7})));
 if(m==='vagabond.phan_tich.dem_trang_chu')return Promise.resolve({can_giao:3,tre:2});
 if(m==='vagabond.mua_vu.canh_bao')return Promise.resolve({so:1,nguong:10,ds:[{ten:'Món thử',ban_lo:1,con:-2,san_xuat:8}]});
 if(m==='vagabond.chuong.dem')return Promise.resolve({tong:5,viec:3,tin:2});
 if(m==='vagabond.hop_thu_khach.dem')return Promise.resolve({so:4});
 return Promise.resolve(m==='frappe.client.get_list'?[]:{});};
 run('rawCall=function(m,a){return window.reply(m,a);};S.wh=[];S.roles=[];S.stack=[scrHome];');
 const p=run('scrHome()');await settle();
 let input;
 if(mode==='child'){g.child=[];run('function thuManCon(){window.child.push({vai:S.roles.slice(),nen:S.quyenNen});frame("Màn thử","Đã mở");} go(thuManCon);');await settle();assert.equal(g.child.length,0,'màn con chờ quyền');}
 if(typing){input=tl.getElementById('vgbTim');input.value='công';input.focus();tl.dispatchEvent({type:'input',target:input});input.selectionStart=2;input.selectionEnd=2;input.oninput();tl.getElementById('vgbBody').scrollTop=123;}
 const initial=mode==='background'?{...q,vai:[],ma:helper.tinh([],context).ma}:q;
 release(mode==='retry'?null:{kho:['Kho thử'],nhom:[],vai:initial.vai,...context,o_trang_chu:initial});await p;await settle();
 if(mode==='retry') {await run('tcThuLaiQuyen(false)');await settle();}
 if(mode==='background') {await run('tcThuLaiQuyen(true)');await settle();}
 if(mode==='same') {const old=tl.getElementById('vgbBody');await run('tcThuLaiQuyen(true)');await settle();assert.strictEqual(tl.getElementById('vgbBody'),old,'quyền y nguyên không vẽ lại');}
 if(mode==='child'){assert.equal(g.child.length,1);assert.deepStrictEqual(Array.from(g.child[0].vai),c.vai);assert.equal(g.child[0].nen.bao_cao,true);assert.equal(calls.filter(x=>x[0]==='vagabond.nhan_su.khoi_dong').length,1);return;}
 if(typing){assert.strictEqual(tl.getElementById('vgbTim'),input);assert.equal(input.value,'công');assert.equal(input.selectionStart,2);assert.equal(tl.getElementById('vgbBody').scrollTop,123);}
 const dem=new Map();for(const call of calls){const k=JSON.stringify(call);dem.set(k,(dem.get(k)||0)+1);}for(const [k,n] of dem)assert(n<=1,'không gọi hai lần cùng việc: '+k);
 for(const m of ['vagabond.bao_cao.danh_sach','vagabond.phan_tich.dem_trang_chu','vagabond.mua_vu.canh_bao','vagabond.hop_thu_khach.dem']) assert(calls.filter(x=>x[0]===m).length<=1,m+' không gọi lặp');
 return {html:tl.getElementById('vgb').innerHTML.replace(/v110[013]/g,'vVERSION'),calls:calls.filter(x=>x[0]!=='vagabond.khung.ds.danh_ba').map(x=>JSON.stringify(x)).sort()};
}
(async()=>{
 const app=process.env.APP_MOI||path.resolve(__dirname,'../../../public/js/app_bep.js');
 const file=path.join(__dirname,'../mau_toan_trang_1113.json');
 const ghi=process.argv[2]==='--ghi-mau';
 const mau=ghi?{sha:'8733e429e5464f7202790afa1d8c8a39673e4f8c',canh:{}}:JSON.parse(fs.readFileSync(file));
 for(const ui of [false,true]) for(const name of ['sales','quay','marketing','ketoan','giamdoc']){
 const c=cases.find(x=>x.ten===name);assert(c,name);
 const key=name+'-'+ui;
 if(ghi){mau.canh[key]=await open(process.argv[3],c,false,null,ui);continue;}
 const before={...mau.canh[key]},after=await open(app,c,false,null,ui);
 // Sai khác đã đo ở nền: danh_ba gom lần hai làm mất dòng doanh thu.
 // Giữ nguyên mẫu gốc; chốt riêng giá trị mới đúng dữ liệu máy chủ.
 const bc=/(<div class="gn">Báo cáo<\/div><div class="gs">)[^<]*/;
 assert(bc.test(before.html),'mẫu phải có phân hệ Báo cáo');
 before.html=before.html.replace(bc,'$1123.456 đ hôm nay');
 // v1127 thêm đúng một ô Đánh giá Google (DGGOOG) vào phân hệ Khách hàng, kèm một lời đếm. Mẫu gốc giữ nguyên.
 const kh=/(<div class="gn">Khách hàng<\/div><div class="gs">)(\d+)( nghiệp vụ)/;
 if(kh.test(before.html)){before.html=before.html.replace(kh,(_,a,n,b)=>a+(+n+1)+b);
  before.calls=[...before.calls,JSON.stringify(['vagabond.danh_gia_google.dem',{}])].sort();}
 else if(name==='giamdoc'){
  // Giám đốc trước không có phân hệ Khách hàng, nay có vì nhận chuông đánh giá thấp: đúng một phân hệ, đúng một ô.
  const mkt='<div class="gt" data-nhom="MKT">';assert.equal(before.html.split(mkt).length,2,'mẫu giám đốc phải có một phân hệ Marketing');
  before.html=before.html.replace(mkt,'<div class="gt" data-nhom="KHG"><div class="gi">💝</div><div><div class="gn">Khách hàng</div><div class="gs">1 nghiệp vụ</div></div></div>'+mkt);
  before.calls=[...before.calls,JSON.stringify(['vagabond.danh_gia_google.dem',{}])].sort();}

 // v1217 (anh Việt 29/12/2026): ô Bán hàng tách thành Đơn hàng và Sales, Thu ngân POS. Số viết tay từng vai;
 // hai bên trừ ô chung phải đúng bằng số ô Bán hàng cũ trong mẫu. Tập API không đổi.
 const tach={sales:[17,11,7],quay:[16,11,7],marketing:[1,0,0],ketoan:[17,12,7],giamdoc:[2,2,1]}[name];
 const bh=/<div class="gn">Bán hàng<\/div><div class="gs">(\d+) nghiệp vụ<\/div><\/div><\/div>/;
 assert.equal(+bh.exec(before.html)[1],tach[0]+tach[1]-tach[2],name+' không mất, không thêm ô');
 before.html=before.html.replace(bh,'<div class="gn">Đơn hàng và Sales</div><div class="gs">'+tach[0]+' nghiệp vụ</div></div></div>'+
  (tach[1]?'<div class="gt" data-nhom="TN"><div class="gi">🏪</div><div><div class="gn">Thu ngân POS</div><div class="gs">'+tach[1]+' nghiệp vụ</div></div></div>':''));

 // v1290 (anh Việt 31/12/2026): bỏ ô Xuất bán sỉ, vai nào có phân hệ Xuất kho thì bớt đúng một nghiệp vụ. Tập API không đổi.
 const xk=/(<div class="gn">Xuất kho<\/div><div class="gs">)(\d+)( nghiệp vụ)/;
 before.html=before.html.replace(xk,(_,a,n,b)=>a+(+n-1)+b);
 // v1350 (anh Việt 01/01/2027): gỡ Pancake, bỏ ô Cài đặt web (chỉ còn việc đồng bộ Pancake) ở phân hệ Cài đặt của vai từng có ô này.
 const cw=/(<div class="gn">Cài đặt<\/div><div class="gs">)(\d+)( nghiệp vụ)/;
 if(['sales','quay','ketoan','giamdoc'].includes(name)) before.html=before.html.replace(cw,(_,a,n,b)=>a+(+n-1)+b);

 // v1343 (anh Việt 01/01/2027): thêm phân hệ R&D ngay sau Sản xuất. Chỉ người có ô Món đang thử mới thấy; quầy, Sales,
 // Marketing tuy có ô dùng chung (Yêu cầu mua...) vẫn không thấy. Tập API không đổi.
 const rd={ketoan:7,giamdoc:6}[name]; // giám đốc không có vai xuất kho nên không có ô Hàng dùng thử
 if(rd){
  const sx=/<div class="gt" data-nhom="SX">.*?<\/div><\/div><\/div>/;assert(sx.test(before.html),name+' mẫu phải có Sản xuất');
  before.html=before.html.replace(sx,x=>x+'<div class="gt" data-nhom="RD"><div class="gi">🧪</div><div><div class="gn">R&amp;D</div><div class="gs">'+rd+' nghiệp vụ</div></div></div>');
 }

 if(after.html!==before.html){fs.writeFileSync('/tmp/truoc-1113.html',before.html);fs.writeFileSync('/tmp/sau-1113.html',after.html);}
 assert.equal(after.html,before.html,name+' toàn trang');
 if(JSON.stringify([...new Set(after.calls)])!==JSON.stringify([...new Set(before.calls)])) console.error('EXTRA',after.calls.filter(x=>!before.calls.includes(x)),'MISSING',before.calls.filter(x=>!after.calls.includes(x)));
 assert.deepStrictEqual([...new Set(after.calls)],[...new Set(before.calls)],name+' tập API');
 for(const mode of ['retry','background','same']) {const r=await open(app,c,false,mode,ui);assert.equal(r.html,before.html,name+' '+mode+' toàn trang');}
 console.log(name+' '+ui+' đạt (ngoại lệ doanh thu nền đã khai)');
 }
 if(ghi){fs.writeFileSync(file,JSON.stringify(mau,null,2)+'\n');return;}
 await open(app,cases.find(x=>x.ten==='sales'),false,'child',true);
 for(const mode of [null,'retry','background']) await open(app,cases.find(x=>x.ten==='sales'),true,mode,true);
})().catch(e=>{console.error(e.message.slice(0,1500));process.exitCode=1;});
