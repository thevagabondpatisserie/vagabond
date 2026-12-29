/* v1086: màn Xem và Sửa công thức thật (26-cong-thuc.js) với máy chủ giả. Dữ liệu giả. */
const fs=require('fs'),vm=require('vm'),assert=require('assert');
const {taiLieuGia,ElementGia}=require('./dom_gia.js');
const document=taiLieuGia(),toasts=[],goi=[];let ve='';
const ct=n=>({bom:n,ma:'BTPB90001',ten:'Nhân Thử',trang_thai:n==='BOM-N'?'nhap':'dang_dung',so_luong:100,dvt:'Gram',ban_truoc:[],ban_sau:[],lich_su:[],
 dong:[{ma:'NVLT90001',ten:'Socola Cũ',sl:5,dvt:'Gram',ngung:1},{ma:'NVLT90002',ten:'Sữa Thử',sl:9,dvt:'Gram',ngung:0}]});
const box={S:{},document,console,Date,Math,JSON,Promise,setTimeout,clearTimeout,h:x=>String(x==null?'':x),num:String,money:String,
 r3:v=>Math.round((v||0)*1000)/1000,hasRole:()=>true,go:f=>f(),toast:t=>toasts.push(t),errMsg:e=>e.message,busy:()=>{},confirmSheet:async()=>true,
 api:async(url,a)=>{goi.push(url);if(/chi_tiet$/.test(url))return ct(a.name);if(/dieu_chinh$/.test(url))return{bom_nhap:'BOM-N',ghi_chu:'cần chọn món thay: Socola Cũ.'};return[];},
 frame:(t,html,o={})=>{ve=html;document.body.innerHTML='';const b=new ElementGia('div');b.setAttribute('id','vgbBody');b.innerHTML=html+(o.footer||'');document.body.children.push(b);return b;}};
vm.createContext(box);require('./quyen_o_that.cjs')(box);require('./loc_gon_that.js')(box);
vm.runInContext(fs.readFileSync('vagabond/public/js/bep/26-cong-thuc.js','utf8'),box);
const cho=()=>new Promise(r=>setTimeout(r,5));
const dem=()=>ve.split('Đã ngừng dùng').length-1;
(async()=>{
 await box.scrCongThucXem('BOM-1');
 assert.strictEqual(dem(),1,'màn xem chỉ đánh dấu đúng dòng đã ngừng');
 await document.getElementById('ctDc').onclick();await cho();
 assert(toasts.some(t=>/Socola Cũ/.test(t)));
 assert.strictEqual(box.ctE.bom,'BOM-N');assert.strictEqual(dem(),1,'màn sửa vẫn đánh dấu');
 document.getElementById('ctLuu').onclick();await cho();
 assert(/Socola Cũ/.test(toasts.pop()));assert(!goi.some(u=>/sua_nhap$/.test(u)),'còn món đã ngừng thì chưa gửi');
 box.ctE.dong.splice(0,1);document.getElementById('ctLuu').onclick();await cho();
 assert(goi.some(u=>/sua_nhap$/.test(u)),'xoá dòng đó thì lưu được');
 console.log('PASS');
})().catch(e=>{console.error(e);process.exit(1);});
