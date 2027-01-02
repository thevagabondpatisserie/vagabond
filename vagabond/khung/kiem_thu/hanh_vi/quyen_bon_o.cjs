'use strict';
const assert=require('assert');
const {run,g,tl}=require('./phan_quyen_a_1113.cjs');
(async()=>{
 let calls=[];
 g.reply=async(m,a)=>{
  calls.push([m,a]);
  if(m.endsWith('.suc_khoe')) return [];
  if(m.endsWith('.chi_tiet')) return {nguon:{name:'NGUON-THU',nhom:'Tiền bán'},dong:[{name:'DONG-THU',trang_thai_khop:'Nối theo tiền',sales_invoice:'HD-THU'}],quyen:{},them:{},buoc:{tt:'',nhan:[],hien:1}};
  return {hang:[],ds:[],dem:{},vendor:[],dem_vendor:{},cong_ty_nhan:[],nhan_cong_ty:{}};
 };
 run('rawCall=function(m,a){return window.reply(m,a);};S.roles=[];TC_QUYEN={user:S.user,ma:{DSVN:true},trang_thai:"xong",hieu_luc:1};');
 await run('scrDsvn()');assert(calls.some(x=>x[0].endsWith('.ds')));assert(!tl.getElementById('dsvnDocThu'));assert(!tl.getElementById('dsvnTai'));
 await run('scrDsvnCt()');assert(!tl.getElementById('dsvnLai'));assert(!tl.querySelector('[data-dsvnxn]'));
 run('TC_QUYEN.ma={};');
 for(const fn of ['scrDsvn','scrDsvnCt','scrDsvnBill','scrDsvnThu']){
  calls=[];await run(fn+'()');assert(!calls.length,fn);assert(tl.querySelector('[data-qvhome]'),fn);
 }

 g.reply=async(m,a)=>{calls.push([m,a]);return m.endsWith('.chi_tiet_ht')||m.endsWith('.chi_tiet') ? {name:'HT-THU',trang_thai:'Cho chi',chi_doc:1,anh:[],unc:[]} : {ds:[{name:'HT-THU',trang_thai:'Cho chi',anh:[]}],dem:{},chi_doc:1};};
 run('TC_QUYEN.ma={HT:true};');calls=[];
 await run('scrHoanTien()');assert(calls.some(x=>x[0]==='vagabond.hoan_tien.ds'));assert(!tl.getElementById('htDsSoat'));assert(!tl.querySelector('.htmb'));
 await run('htChiTiet("HT-THU", "HT")');assert(calls.some(x=>x[0].endsWith('.chi_tiet_ht')));assert(!tl.getElementById('htCtMb'));assert(!tl.querySelector('[data-htgoanh]'));
 run('TC_QUYEN.ma={};');calls=[];await run('htChiTiet("HT-THU", "HT")');assert(!calls.length);
 await run('htChiTiet("HT-THU")');assert(calls.some(x=>x[0]==='vagabond.hoan_tien.chi_tiet'),'màn gọi khác vẫn dùng cửa cũ');

 g.reply=async(m,a)=>{calls.push([m,a]);return m.endsWith('.xem_bt')||m.endsWith('.xem') ? {ma:'JE-THU',dong:[{no:100,tk:'112',ten_tk:'Tiền gửi'}],ghi_duoc:0,sua_duoc:0} : {rows:[{name:'JE-THU',total_debit:100}],dem:{},lap_duoc:0};};
 run('TC_QUYEN.ma={BT:true};');calls=[];await run('scrButToan()');assert(calls.some(x=>x[0]==='vagabond.but_toan.danh_sach'));
 await run('scrButToanXem("JE-THU", "BT")');assert(calls.some(x=>x[0].endsWith('.xem_bt')));assert(!tl.getElementById('btGhi'));assert(!tl.getElementById('btHuy'));
 run('TC_QUYEN.ma={};');calls=[];await run('scrButToanXem("JE-THU", "BT")');assert(!calls.length);
 await run('scrButToanXem("JE-THU")');assert(calls.some(x=>x[0]==='vagabond.but_toan.xem'));
 g.reply=async(m,a)=>{calls.push([m,a]);return {rows:[{name:'GD-THU',chieu:'vao',tien:100,but_toan_duoc:1,may_soan:1,soan:[]}],dem_chieu:{},dem_nhom:[],tong:{vao:100},lap_duoc:0,duyet_duoc:0};};
 run('TC_QUYEN.ma={SKCHO:true};');calls=[];await run('scrSaoKeCho()');assert(calls.some(x=>x[0]==='vagabond.sao_ke_cho.danh_sach'));
 run('scrSaoKeChoXem(skcKq.rows[0])');for(const id of ['skcDuyet','skcLap','skcGan','skcTraTruoc'])assert(!tl.getElementById(id),id);
 run('TC_QUYEN.ma={};');calls=[];await run('scrSaoKeCho()');assert(!calls.length);assert(tl.querySelector('[data-qvhome]'));
 run('scrSaoKeChoXem({})');assert(tl.querySelector('[data-qvhome]'));
 console.log('Bốn ô: app thật chỉ đọc, thu ô và nút thao tác đạt');
})().catch(e=>{console.error(e);process.exit(1);});
