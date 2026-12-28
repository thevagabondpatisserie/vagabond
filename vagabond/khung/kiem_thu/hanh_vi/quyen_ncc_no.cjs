'use strict';
const assert=require('assert');
const {run,g,tl}=require('./phan_quyen_a_1113.cjs');
(async()=>{
 let calls=[];
 const detail={ncc:{ma:'NCC-THU',ten:'Nhà cung cấp thử'},tai_khoan:{},chi_doc:1,mon_gan:[{ma:'NL-THU',ten:'Nguyên liệu thử'}],tung_mua:[{ma:'NL-2',ten:'Món thử',so_lan:1}],so_tung_mua:1};
 g.reply=async(m,a)=>{calls.push(m);return m.endsWith('chi_tiet')?detail:{rows:[],dem:{},nhom:[],quyen:0,chi_doc:1};};
 run('rawCall=function(m,a){return window.reply(m,a);};S.roles=[];TC_QUYEN={user:S.user,ma:{NCC:true},trang_thai:"xong",hieu_luc:1};');
 await run('scrNcc()');assert(calls.includes('vagabond.ncc.danh_sach'));assert(!tl.getElementById('nccGan'));
 await run('scrNccXem("NCC-THU")');assert(!tl.getElementById('nccSuaTk'));assert(!tl.getElementById('nccGanHet'));assert(!tl.querySelector('[data-nccbo]'));
 run('TC_QUYEN.ma={};');calls=[];await run('scrNcc()');assert(!calls.length);assert(tl.querySelector('[data-qvhome]'));
 g.reply=async(m,a)=>{calls.push(m);return {rows:[{name:'HD-THU',mon:'MON-THU',trang_thai:'Chờ Kế toán duyệt',gia:100}],dem_tt:{},dem_kh:{},trang_thai:[],duyet:0};};
 run('TC_QUYEN.ma={GHDSI:true};');calls=[];await run('scrGiaHdCho()');assert(calls.includes('vagabond.gia_si.ds_hd'));assert(!tl.querySelector('[data-ghdok]'));assert(!tl.querySelector('[data-ghdtra]'));
 run('TC_QUYEN.ma={};');calls=[];await run('scrGiaHdCho()');assert(!calls.length);assert(tl.querySelector('[data-qvhome]'));
 g.reply=async(m,a)=>{calls.push(m);return {khach:m.endsWith('.ds')?[]:'KH-THU',ten:'Khách thử',chi_doc:1,dong:[],hoan:[],name:'HC-THU',so_tien:10,trang_thai:'Cho chuyen',la_ke_toan:0};};
 run('TC_QUYEN.ma={SODU:true};sdtKhachMo="KH-THU";hcMo="HC-THU";');
 await run('scrSoDuTraTruoc()');assert(!tl.getElementById('sdtNapMoi'));
 await run('scrSoDuKhach()');assert(!tl.getElementById('sdtNapThem'));assert(!tl.getElementById('sdtHoanCoc'));
 await run('scrPhieuHoanCoc("KH-THU")');assert(calls.includes('vagabond.tra_truoc_khach.xem_hoan_coc'));assert(!tl.getElementById('hcChep'));assert(!tl.getElementById('hcDo'));assert(!tl.getElementById('hcHuy'));assert(!tl.getElementById('hcGhiSo'));
 run('TC_QUYEN.ma={};');calls=[];await run('scrSoDuTraTruoc()');assert(!calls.length);assert(tl.querySelector('[data-qvhome]'));
 // So HTML nền từ nguyên hàm ở HEAD, không tự dựng đáp án theo bản sửa.
 const {execFileSync}=require('child_process'),vm=require('vm'),parser={};
 vm.runInNewContext(process.binding('natives')['internal/deps/acorn/acorn/dist/acorn'],{exports:parser,module:{exports:parser}});
 const legacy={
  'scrNcc':{rows:[{name:'NCC-THU',supplier_name:'Nhà thử',so_mon:1,con_no:100}],dem:{},nhom:[],quyen:1},
  'scrNccXem':Object.assign({},detail,{chi_doc:undefined,tai_khoan:{so_tk:'TK-GIA-THU'}}),
  'scrGiaHdCho':{rows:[{name:'HD-THU',mon:'MON-THU',trang_thai:'Chờ Kế toán duyệt',gia:100}],dem_tt:{},dem_kh:{},trang_thai:[],duyet:1},
  'scrSoDuTraTruoc':{khach:[{khach:'KH-THU',ten:'Khách thử',kha_dung_tam:100,da_nap:100,da_tru:0}]},
  'scrSoDuKhach':{khach:'KH-THU',ten:'Khách thử',dong:[],hoan:[]},
  'scrPhieuHoanCoc':{name:'HC-THU',khach:'KH-THU',so_tien:10,trang_thai:'Da huy',sao_ke:[]}
 };
 for(const [name,file,args] of [['scrNcc','20-danh-muc-quyen.js',''],['scrNccXem','20-danh-muc-quyen.js','"NCC-THU"'],['scrGiaHdCho','64-banh-si.js',''],['scrSoDuTraTruoc','55-so-du-tra-truoc.js',''],['scrSoDuKhach','55-so-du-tra-truoc.js',''],['scrPhieuHoanCoc','55-so-du-tra-truoc.js','']]){
  const old=execFileSync('git',['show','HEAD:vagabond/public/js/bep/'+file],{encoding:'utf8'});
  const tree=parser.parse(old,{ecmaVersion:'latest'});
  const fn=tree.body.find(n=>n.type==='FunctionDeclaration'&&n.id.name===name);assert(fn);
  g.reply=async()=>JSON.parse(JSON.stringify(legacy[name]));
  run('S.roles=["Accounts User","Sales User"];TC_QUYEN.hieu_luc=0;');
  await run(name+'('+args+')');const html=tl.getElementById('vgbBody').innerHTML;
  run('window.savedScreen='+name+';');run(old.slice(fn.start,fn.end));
  await run(name+'('+args+')');assert.equal(tl.getElementById('vgbBody').innerHTML,html,'HTML nền '+name);
  run(name+'=window.savedScreen;');
 }
 console.log('NCC, GHDSI, SODU: chỉ đọc, bị thu và HTML nền đạt');
})().catch(e=>{console.error(e);process.exit(1);});
