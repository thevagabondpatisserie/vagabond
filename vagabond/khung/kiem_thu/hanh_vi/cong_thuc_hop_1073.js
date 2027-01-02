/* v1073: chạy màn Sửa công thức thật (26-cong-thuc.js) với máy chủ giả. Dữ liệu giả. */
const fs=require('fs'),vm=require('vm'),assert=require('assert');
const {taiLieuGia,ElementGia}=require('./dom_gia.js');
const document=taiLieuGia(),toasts=[];
let tra=[],hong=false,ve=0,cho=null;
const box={document,console,Date,Math,JSON,Promise,setTimeout,clearTimeout,h:x=>String(x==null?'':x),num:String,
 r3:v=>Math.round((v||0)*1000)/1000,hasRole:()=>false,go:f=>f(),toast:t=>toasts.push(t),errMsg:e=>e.message,busy:()=>{},
 api:async(url,args)=>{assert.strictEqual(url,'vagabond.cong_thuc.banh_trong_hop');if(cho)await cho;if(hong)throw Error('hỏng');return tra;},
 frame:(t,html,o={})=>{ve++;document.body.innerHTML='';const b=new ElementGia('div');b.setAttribute('id','vgbBody');b.innerHTML=html+(o.footer||'');document.body.children.push(b);return b;}};
vm.createContext(box);require('./loc_gon_that.js')(box);
vm.runInContext(fs.readFileSync('vagabond/public/js/bep/26-cong-thuc.js','utf8'),box);
const cho1=()=>new Promise(r=>setTimeout(r,5));
const mo=(ma,dong,sl)=>{box.ctE={bom:'',ma,ten:'Hộp Thử',so_luong:sl,dvt:'Hộp',moi:1,dong};ve=0;box.scrCongThucSua();};
(async()=>{
 tra=[{ma:'B1',ten:'Bánh Một',sl:2,dvt:'Cái'},{ma:'B2',ten:'Bánh Hai',sl:1,dvt:'Cái'}];
 mo('HOP',[{ma:'B2',ten:'Bánh Hai',sl:7,dvt:'Cái'}],10);
 await cho1();
 assert.strictEqual(ve,1,'đọc xong chỉ vẽ khối nút, không vẽ lại cả màn');
 let nut=document.getElementById('ctHop');assert(nut,'có nút');
 box.ctE.so_luong=0;nut.onclick();assert(/mẻ ra/.test(toasts.pop()));assert.strictEqual(box.ctE.dong.length,1);
 box.ctE.so_luong=10;nut.onclick();
 assert.deepStrictEqual(JSON.parse(JSON.stringify(box.ctE.dong)),[{ma:'B2',ten:'Bánh Hai',sl:7,dvt:'Cái'},{ma:'B1',ten:'Bánh Một',sl:20,dvt:'Cái'}]);
 assert(!document.getElementById('ctHop'),'đủ bánh thì nút ẩn');
 // Món thường mở ngay sau hộp: không được hiện nút của hộp trước, kể cả lúc đang đọc.
 let xong;cho=new Promise(r=>xong=r);tra=[];mo('MON',[],1);
 assert(!document.getElementById('ctHop'));xong();cho=null;await cho1();assert(!document.getElementById('ctHop'));
 // Mở lại đúng hộp sau khi Định mức đổi 2 thành 4, mạng chậm: chưa có nút, rồi điền theo số mới; lượt cũ về muộn thì bỏ.
 let cu1;cho=new Promise(r=>cu1=r);tra=[{ma:'B1',ten:'Bánh Một',sl:2,dvt:'Cái'}];
 mo('HOP',[],10);assert(!document.getElementById('ctHop'),'chưa đọc xong thì không có nút');
 const cham=cho;cho=null;tra=[{ma:'B1',ten:'Bánh Một',sl:4,dvt:'Cái'}];mo('HOP',[],10);await cho1();
 tra=[{ma:'B1',ten:'Bánh Một',sl:2,dvt:'Cái'}];cu1();await cham;await cho1();
 document.getElementById('ctHop').onclick();assert.strictEqual(box.ctE.dong[0].sl,40);
 hong=true;mo('HOP3',[],1);await cho1();
 assert(!document.getElementById('ctHop'));assert(document.getElementById('ctThem'),'đọc hỏng màn vẫn dùng được');
 console.log('PASS');
})().catch(e=>{console.error(e);process.exit(1);});
