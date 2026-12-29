'use strict';
/* v1185 (anh Việt 29/12/2026: "sao cứ phải nhấn 2 lần thì nó mới ra cái chỗ để duyệt"): nút Duyệt có sẵn trên thẻ, chạm một lần
   là mở, chạm lần hai lúc đang tải không đóng đơn, tích và mở đơn không tải lại danh sách. Nạp nguyên app, máy chủ giả. */
const assert=require('assert');
const {run,g,tl}=require('./phan_quyen_a_1113.cjs');
const cho=async()=>{for(let i=0;i<6;i++)await new Promise(r=>setImmediate(r));};
(async()=>{
 const cc=(du,xem)=>({du,can_xem:xem||[],muc:[]});
 const don=(n,o)=>Object.assign({name:n,grand_total:100000,chang:'cho_duyet',customer_name:'Khách '+n,vgb_tang_duyet:'Chờ duyệt'},o);
 let DS=[don('T1',{chung_cu:cc(1)}),don('T2',{chung_cu:cc(0,['Giá chưa xác minh','Người nhận đã được tặng'])}),don('T3',{chang:'chua_khai',con_thieu:['ly_do']}),
  don('T5',{chang:'chua_khai',con_thieu:[]}),
  don('T4',{chang:'hoan_tat',da_ghi_so:1,vgb_tang_duyet:'Đã duyệt'})];
 let goi=[],giuCt=null,duyetDuoc=1,hong=0;
 const CT={mon:[{item_code:'B1',item_name:'Bánh giả',qty:2,amount:100000,anh:'/files/gia.jpg'}],chung_cu:cc(1)};
 g.reply=(m,a)=>{const t=m.split('.').pop();goi.push([t,a]);
  if(/^ds_/.test(t))return Promise.resolve({dong:DS,dem_chang:{tat_ca:4,cho_duyet:2},duyet_duoc:duyetDuoc});
  if(/^chi_tiet/.test(t)){if(hong)return Promise.reject(new Error('Mất mạng'));return giuCt?new Promise(r=>{giuCt.push(()=>r(CT));}):Promise.resolve(CT);}
  return Promise.resolve({ok:1,trang_thai:'Đã duyệt'});};
 run('rawCall=function(m,a){return window.reply(m,a);};dtgCua="DTQ";dtgChang="";window.bao=[];baoTin=async function(t){window.bao.push(t);};hoiChu=async function(t,m){window.hoi=m;return "";};');
 const dem=t=>goi.filter(x=>x[0].startsWith(t)).length;
 const q=s=>tl.querySelectorAll(s), nut=(k,m)=>q('['+k+']').filter(o=>o.getAttribute(k)===m);
 const bam=o=>{g.t=o;assert(o);const p=run('dtgBam({target:window.t})');return Promise.race([p,cho()]).then(cho);};
 const the=m=>q('[data-dtgm]').find(o=>o.getAttribute('data-dtgm')===m);
 const than=()=>tl.getElementById('vgbBody').innerHTML;

 await run('scrDuyetTang()');await cho();
 assert.strictEqual(dem('chi_tiet'),0,'chưa mở đơn thì không đọc chi tiết');
 assert.strictEqual(nut('data-dtgok','T1').length,1,'nút Duyệt có sẵn khi chưa mở đơn');
 assert.strictEqual(nut('data-dtgtc','T2').length,1,'nút Từ chối có sẵn');
 assert.strictEqual(nut('data-dtgok','T3').length,0,'đơn chưa khai xong không có nút Duyệt');
 assert.strictEqual(nut('data-dtgnhac','T3').length,1,'đơn thiếu lý do thì nhắc người lập');
 // Đơn khai đủ, chỉ chưa chọn quản lý: máy chủ cho giám đốc duyệt nên thẻ thu gọn và thẻ mở phải cùng có nút Duyệt.
 const t5=()=>[nut('data-dtgok','T5').length,nut('data-dtgnhac','T5').length,than().includes('chưa chọn quản lý')];
 assert.deepStrictEqual(t5(),[1,0,true],'thu gọn');await bam(the('T5'));assert.deepStrictEqual(t5(),[1,0,true],'mở ra');await bam(the('T5'));goi=[['ds_',{}]];
 assert.strictEqual(nut('data-dtgok','T4').length+nut('data-dtgtc','T4').length,0,'đơn đã ghi sổ không có nút quyết');
 assert(than().includes('Đề xuất duyệt')&&than().includes('Đề xuất xem lại'));

 // Chạm một lần: mở ngay, chưa cần máy chủ đáp. Chạm lần hai trong lúc tải: vẫn mở, không đọc thêm.
 giuCt=[];await bam(the('T1'));
 assert(than().includes('Đang đọc từng món'),'mở ngay lúc chạm');
 await bam(the('T1'));assert(than().includes('Đang đọc từng món'),'chạm lần hai không đóng đơn');
 assert.strictEqual(dem('chi_tiet'),1);
 giuCt.splice(0).forEach(f=>f());await cho();
 assert(than().includes('Bánh giả')&&than().includes('/files/gia.jpg'),'có món và ảnh món');
 assert.strictEqual(nut('data-dtgok','T1').length,1,'mở đơn thì nút Duyệt không vẽ hai lần');
 await bam(the('T1'));assert(!than().includes('Bánh giả'),'chạm lại thì thu gọn');
 await bam(nut('data-dtgck','T1')[0]);await bam(nut('data-dtgck','T1')[0]);
 assert.strictEqual(dem('ds_'),1,'mở, thu, tích đơn không tải lại danh sách');

 // Chi tiết về sau khi danh sách đã tải lại cùng màn thì vẫn hiện.
 run('dtgChiTiet={};');await bam(the('T1'));await run('go(scrDuyetTang,true)');await cho();
 giuCt.splice(0).forEach(f=>f());await cho();giuCt=null;
 assert(than().includes('Bánh giả')&&!than().includes('Đang đọc từng món'),'không kẹt ở câu đang đọc');

 // Duyệt đơn đang mở: tải lại rồi đọc lại chi tiết.
 await bam(nut('data-dtgok','T2')[0]);await cho();
 assert(g.hoi.includes('Khách T2, 100.000 đ')&&g.hoi.includes('Cần xem: Giá chưa xác minh; Người nhận đã được tặng'),g.hoi);
 await bam(nut('data-dtgok','T1')[0]);await cho();
 assert(than().includes('Bánh giả')&&!than().includes('Đang đọc từng món'),'duyệt xong đơn đang mở vẫn đọc được chi tiết');

 // Đọc hỏng thì đơn tự thu lại, có câu báo, không gọi lặp.
 run('dtgMo={};dtgChiTiet={};');await run('scrDuyetTang()');hong=1;const n=dem('chi_tiet');await bam(the('T2'));
 assert.strictEqual(dem('chi_tiet'),n+1);assert(g.bao.pop().includes('Mất mạng'));assert(!than().includes('Đang đọc từng món'));hong=0;

 // Rời màn trong lúc tải chi tiết thì không vẽ đè màn mới.
 giuCt=[];await bam(the('T2'));run('frame("Màn khác","<p>khác</p>")');giuCt.splice(0).forEach(f=>f());await cho();giuCt=null;
 assert(than().includes('khác')&&!than().includes('Bánh giả'),'không vẽ đè');

 // Đổi cửa lúc đang đọc: cửa mới đọc lượt của mình, lượt cũ về muộn không ghi gì lên cửa mới.
 giuCt=[];run('dtgCua="DTQ";dtgMo={};dtgChiTiet={};dtgDoc={};');await run('scrDuyetTang()');await bam(the('T2'));
 run('dtgCua="DUYETTANG";');await run('scrDuyetTang()');await cho();await bam(the('T2'));
 assert.strictEqual(goi.filter(x=>x[0]==='chi_tiet_duyet_tang').length,1,'cửa mới tự đọc');
 const [cu,moi]=giuCt.splice(0);cu();await cho();
 assert(than().includes('Đang đọc từng món'),'lượt cũ không vẽ lên cửa mới');
 await bam(the('T2'));assert(than().includes('Đang đọc từng món'),'lượt cũ không xoá dấu đang đọc của lượt mới');
 assert.strictEqual(goi.filter(x=>x[0]==='chi_tiet_duyet_tang').length,1);
 moi();await cho();giuCt=null;assert(than().includes('Bánh giả')&&!than().includes('Đang đọc từng món'),'không kẹt sau khi đổi cửa');
 run('dtgCua="DTQ";');

 // Ô số là bộ lọc.
 run('dtgMo={};');await run('scrDuyetTang()');await bam(nut('data-dtgthe','cho_duyet')[0]);assert.strictEqual(goi[goi.length-1][1].chang,'cho_duyet');
 await bam(nut('data-dtgthe','cho_duyet')[0]);assert.strictEqual(goi[goi.length-1][1].chang,'','bấm lại là bỏ lọc');

 // Mở từ Việc cần làm: bày sẵn đơn, một lần chạm là thấy món.
 run('dtgChiTiet={};vclMo({loai:"hang_tang",ma:"T1"});');await cho();await cho();
 assert.strictEqual(goi.filter(x=>x[0].startsWith('ds_')).pop()[1].tim,'T1');
 assert(than().includes('Bánh giả'),'bày sẵn chi tiết');

 // Người không phải giám đốc: thẻ không có nút quyết nào.
 duyetDuoc=0;run('dtgMo={};');await run('scrDuyetTang()');
 ['data-dtgok','data-dtgtc','data-dtgnhac','data-dtgck','data-dtgqlok','data-dtgqltc'].forEach(k=>assert.strictEqual(q('['+k+']').length,0,k));
 assert(!than().includes('Đề xuất duyệt'));
 console.log('đạt');
})().catch(e=>{console.error(e);process.exit(1);});
