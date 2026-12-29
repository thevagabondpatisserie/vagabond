'use strict';
const assert=require('assert');
const {run,g,tl}=require('./phan_quyen_a_1113.cjs');
const data=require('../cua_doc_b2b4.json');
(async()=>{
 let calls=[];
 run('rawCall=function(m,a){return window.reply(m,a);}; S.roles=[];S.masterUser=S.user; TC_QUYEN={user:S.user,ma:{},trang_thai:"xong",hieu_luc:1};');
 const row={ten:'Dòng thử',phu:'Thông số thử',bo_phan:'Cài đặt',tt:'Đang bật'};
 for(const [screen,r] of Object.entries(data.man_cai_dat)) {
   const cell=r.ma_o;
   g.reply=async(m,a)=>{if(m==="vagabond.chuong.dem") return {};calls.push(m);return {chi_doc:1,dong:[row],an:'thông tin riêng. Chỉ người có quyền cũ xem được.'};};
   run('TC_QUYEN.ma={};TDH.d=null;dmCai=null;');calls=[];
   await run(screen+'()');assert.deepStrictEqual(calls,[],cell+' bị thu phải chặn trước API');
   run('TC_QUYEN.ma={'+cell+':true};TDH.d=null;dmCai=null;');calls=[];
   await run(screen+'()');assert.strictEqual(calls.length,1,cell+' chỉ đọc một cửa');
   const body=tl.getElementById('vgbBody');assert(body.textContent.includes('Dòng thử'),cell+' có dòng');
   assert(!/undefined|null|NaN/.test(body.textContent),cell+' chữ rác');
   assert.strictEqual((body.textContent.match(/Đang ẩn/g)||[]).length,1,cell+' có thông báo');
   for(const input of body.querySelectorAll('input'))assert.strictEqual(input.getAttribute('type'),'search',cell+' chỉ ô tìm');
   assert(!body.querySelector('select')&&!body.querySelector('textarea')&&!body.querySelector('input[type="file"]'),cell+' không nhập');
   assert(!body.querySelector('[role="switch"]'),cell+' không công tắc');
   assert(!body.querySelector('a'),cell+' không tải tệp');
   assert(!tl.querySelector('.vf'),cell+' không thanh nút trống');
   for(const button of body.querySelectorAll('button'))assert(button.getAttribute('data-nsdc-loc')!==null||button.getAttribute('data-nsdc-bo')!==null,cell+' chỉ nút lọc');
   // Danh sách dài dùng chính khung có tìm và chip, nhập không mất tiêu điểm.
   g.reply=async()=>({chi_doc:1,dong:Array.from({length:60},(_,i)=>({...row,ten:'Dòng '+i})),an:'thông tin riêng.'});
   run('TDH.d=null;dmCai=null;');await run(screen+'()');
   const input=tl.getElementById('nsdcTim');assert(input,cell+' ô tìm');input.value='Dòng 59';input.oninput();
   assert.strictEqual(tl.querySelectorAll('[data-nsdc-dong]').length,1,cell+' lọc đúng');
   assert.strictEqual(tl.getElementById('nsdcTim'),input);
   g.reply=async()=>({chi_doc:1,dong:[],an:'thông tin riêng.'});run('TDH.d=null;dmCai=null;');await run(screen+'()');
   assert(tl.getElementById('vgbBody').textContent.includes('Chưa có dữ liệu'),cell+' trạng thái rỗng');
 }
 // Hai màn con được mở khi còn quyền cha.
 for(const [cell,screen] of [['CDDB','scrBangGiaDiem'],['BGDB','scrDiemBan']]){
   run('TC_QUYEN.ma={'+cell+':true};');calls=[];
   g.reply=async m=>{if(m==="vagabond.chuong.dem") return {};calls.push(m);return {chi_doc:1,dong:[row],an:'thông tin riêng.'};};
   await run(screen+'()');assert.strictEqual(calls.length,1);
 }
 console.log('18 màn cài đặt: thu/thêm, 0/1/60 dòng, tìm, chỉ đọc và lối cha đạt');
})().catch(e=>{console.error(e);process.exitCode=1;});
