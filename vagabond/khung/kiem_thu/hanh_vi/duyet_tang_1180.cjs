'use strict';
/* v1180: màn Duyệt đơn tặng chia Đủ chứng cứ / Cần xem, và Nhập đơn tay khi chọn Hàng tặng. Nạp nguyên app, máy chủ giả. */
const assert=require('assert');
const {run,g,tl}=require('./phan_quyen_a_1113.cjs');
const cho=()=>new Promise(r=>setImmediate(r));
(async()=>{
 const don=(n,o)=>Object.assign({name:n,grand_total:100000,chang:'cho_duyet',customer_name:'Khách giả',vgb_tang_duyet:'Chờ duyệt'},o);
 const DS=[don('T1',{chung_cu:{du:1,can_xem:[],muc:[]}}),don('T2',{chung_cu:{du:1,can_xem:[],muc:[]}}),
  don('T3',{chung_cu:{du:0,can_xem:['Khách đã trả 5.000 đ cho đơn này'],muc:[]}}),don('T4',{chang:'chua_khai'})];
 let goi=[],duyetDuoc=1;
 g.reply=async(m,a)=>{goi.push([m.split('.').pop(),a]);
  if(m.endsWith('.ds_don'))return {dong:DS,dem_chang:{tat_ca:4},duyet_duoc:duyetDuoc};
  if(m.endsWith('.duyet')){if(a.name==='T2')throw new Error('Đơn T2 cần xem lại');return {ok:1,trang_thai:'Đã duyệt',ghi_so:1,loi:''};}
  return {};};
 run('rawCall=function(m,a){return window.reply(m,a);};dtgCua="DTQ";dtgChang="";window.bao=[];baoTin=async function(t){window.bao.push(t);};xacNhan=async function(t){window.hoi=t;return true;};');
 await run('scrDuyetTang()');
 const than=()=>tl.getElementById('vgbBody').innerHTML;
 assert(than().includes('Đủ chứng cứ · 2 đơn'));assert(than().includes('Cần xem · 1 đơn'));assert(than().includes('Khách đã trả 5.000 đ'));
 assert(than().includes('Chưa khai xong'),'đơn chưa khai có nhãn riêng');
 assert.strictEqual(tl.querySelectorAll('[data-dtgck]').length,2,'chỉ đơn đủ mới chọn được');
 assert(than().includes('Chọn đơn để duyệt'));
 const bam=async sel=>{g.t=tl.querySelector(sel);assert(g.t,sel);await run('dtgBam({target:window.t})');await cho();await cho();};
 await bam('[data-dtgck]');assert(than().includes('Duyệt 1 đơn'));
 await bam('[data-dtgtat]');assert(than().includes('Duyệt 2 đơn'));assert(than().includes('Bỏ chọn tất cả'));
 await bam('[data-dtgtat]');assert(than().includes('Chọn đơn để duyệt'),'bỏ chọn tất cả');
 await bam('[data-dtgtat]');goi=[];await bam('[data-dtgduyetnhieu]');
 const d=goi.filter(x=>x[0]==='duyet');
 assert.deepStrictEqual(d.map(x=>[x[1].name,x[1].chi_khi_du]),[['T1',1],['T2',1]],'máy chủ xét lại từng đơn');
 assert(g.hoi.includes('tổng 200.000 đ'));assert(g.bao[0].includes('Đã duyệt 1 trên 2 đơn')&&g.bao[0].includes('Đơn T2 cần xem lại'));
 assert.strictEqual(run('Object.keys(dtgChon).length'),0);
 duyetDuoc=0;await run('scrDuyetTang()');
 assert(!tl.querySelector('[data-dtgck]')&&!tl.querySelector('[data-dtgduyetnhieu]'),'không phải giám đốc thì không có nút duyệt nhiều');

 // Nhập đơn tay.
 goi=[];g.mo=null;
 g.reply=async(m,a)=>{goi.push([m.split('.').pop(),a]);return {name:'HD-GIA-1'};};
 run('scrDsView=async function(n){window.mo=n;};scrDoanhSo=async function(){window.mo="DS";};dstDiemDs=function(){return [];};dsNgay="2026-12-29";');
 const luu=async pt=>{g.pt=pt;run('dsTay={nguon:"Zalo",bill:"VGB1",ma:"",ten:"",sdt:"",giam:"20000",ship:"",pt:window.pt,mtc:"ABC",mon:[{item_code:"A",qty:1,rate:100}],quay:""};dsTayDoc=function(){};');await run('dsTayLuu()');await cho();return goi.filter(x=>x[0]==='tao_don_tay').pop()[1];};
 let a=await luu('Hàng tặng');assert.strictEqual(a.giam_gia,0);assert.strictEqual(a.ma_tham_chieu,'');assert.strictEqual(g.mo,'HD-GIA-1','mở thẳng đơn để khai lý do');
 a=await luu('Tiền mặt');assert.strictEqual(a.giam_gia,20000);assert.strictEqual(a.ma_tham_chieu,'ABC');assert.strictEqual(g.mo,'DS');
 console.log('đạt');
})().catch(e=>{console.error(e);process.exit(1);});
