'use strict';
const assert=require('assert');
const {run,g,tl}=require('./phan_quyen_a_1113.cjs');
async function main(){
 if(process.env.B2A_BO_NUT) run('crmVeHoSo=eval("("+crmVeHoSo.toString().replace("qvGhi(coQuyenCrm())","true")+")")');
 let calls=[];g.reply=async(m,a)=>{calls.push({m,a});return {ds:[],dem:{},dong:[],tong:{},phan_he:[]};};
 run('rawCall=function(m,a){return window.reply(m,a);};S.roles=[];S.stack=[];TC_QUYEN={user:S.user,ma:{ACC:true,CRMCD:true},trang_thai:"xong",luot:1,hieu_luc:1};');
 await run('scrCrmCdDs()');assert(calls.some(x=>x.m==='vagabond.crm.ds_chien_dich'));
 assert(!tl.querySelector('[data-crmcdnew]'));
 calls=[];await run('scrCrmNhom()');assert.strictEqual(calls.length,0);assert(tl.querySelector('[data-qvhome]'));
 assert(tl.getElementById('vgbBody').textContent.includes('Bạn chưa được vào mục này.'));
 run('TC_QUYEN.hieu_luc=0;S.roles=["Sales User"];');
 calls=[];await run('scrCrmHqDs()');assert(calls.some(x=>x.m==='vagabond.crm.ds_chien_dich'));
 run('TC_QUYEN.hieu_luc=1;TC_QUYEN.ma.CRMHQ=true;');
 calls=[];await run('scrCrmHqDs()');assert(calls.some(x=>x.m==='vagabond.crm.ds_chien_dich_hieu_qua'));
 // Mỗi màn bị thu phải có lối về nhà, không gọi API dữ liệu.
 const screens=['scrHomNay','scrCrmGoi','scrCrmNhom','scrCrmDongY','scrCrmCdDs','scrCrmHqDs','scrCrmZalo','scrMauZalo','scrQcMeta','scrGrabLai','scrGga','scrMonDiKem'];
 run('TC_QUYEN.ma={ACC:true};');
 for(const screen of screens){calls=[];await run(screen+'()');assert.strictEqual(calls.length,0,screen);assert(tl.querySelector('[data-qvhome]'),screen);}
 // Máy chủ thu quyền sau khi màn đã nạp danh bạ cũ.
 run('TC_QUYEN.ma.CRMCD=true;');
 g.reply=async()=>{throw Object.assign(new Error('Lỗi quyền thử'),{exc_type:'PermissionError'});};
 await run('scrCrmCdDs()');assert(tl.querySelector('[data-qvhome]'));
 // Chỉ đọc Nhóm khách không thấy nút lưu bộ lọc.
 run('S.roles=[];TC_QUYEN.ma.CRMNHOM=true;');
 g.reply=async(m,a)=>{calls.push({m,a});return {nhom:[],bo_loc:[],duoc_lap:0};};
 await run('scrCrmNhom()');assert(!tl.querySelector('[data-crmblmoi]'));
 // Hồ sơ và trang tiếp vẫn qua cửa hẹp, không hiện nút ghi sau khi vẽ lại.
 g.reply=async(m,a)=>{calls.push({m,a});return {khac:{},dong_y:{},mon:[],dip:[],lien_he:[],oa:{},lh_con_nua:1};};
 calls=[];await run('scrCrmHoSo("KH-THU","Khách thử",{ham:"vagabond.crm.ho_so_nhom",tham:{khach:"KH-THU",loc:"{}"}})');
 assert(calls.some(x=>x.m==='vagabond.crm.ho_so_nhom'));
 assert(!tl.querySelector('[data-crmhsdy]'));
 await tl.getElementById('crmHs').onclick({target:tl.querySelector('[data-crmlhthem]')});
 assert(calls.length===2&&calls.every(x=>x.m==='vagabond.crm.ho_so_nhom'));
 assert(!tl.querySelector('[data-crmhsdy]'));
 // Mẫu đã soạn có bảng và nút xem trước, không mở bản để ghi.
 run('TC_QUYEN.ma.MAUZL=true;');calls=[];
 g.reply=async(m,a)=>{calls.push({m,a});return {ban:{name:'BAN-THU',mau:{ten_mau:'Mẫu thử',tieu_de:'Tiêu đề',doan:['Nội dung'],bang:[{nhan:'Mục thử',gia_tri:'Giá trị thử'}],doan_cuoi:'Cuối tin',nut:[{chu:'Nút thử'}],o:[]}}};};
 await run('scrMauZaloSoan("BAN-THU")');assert.deepEqual(calls.map(x=>x.m),['vagabond.mau_zalo.doc_ban']);
 assert(tl.getElementById('vgbBody').textContent.includes('Giá trị thử'));assert(!tl.querySelector('[data-mzluu]'));
 // Tab cài đặt cũ không làm lộ nút lưu cho người chỉ được đọc Món đi kèm.
 run('TC_QUYEN.ma.MONDK=true;MDK.phan="cd";');
 g.reply=async()=>({cap:[],dem:{},cai_dat:{},sua_cai_dat:0});
 await run('scrMonDiKem()');assert.equal(run('MDK.phan'),'cap');assert(!tl.querySelector('[data-mdkmoi]'));
 run('MDK.phan="muc";');g.reply=async()=>({mon:[],co_muc:0,sua_muc:0});
 await run('scrMonDiKem()');assert(!tl.getElementById('mdkMucLuu'));
 // Cả 12 màn xử lý lỗi quyền theo loại, không phụ thuộc chữ máy chủ.
 run('TC_QUYEN.ma={CRMGOI:true,CRMNHOM:true,CRMDY:true,CRMCD:true,CRMHQ:true,CRMZL:true,MAUZL:true,HOMNAY:true,QCMETA:true,GRABLAI:true,GIAMGIA:true,MONDK:true};MDK.phan="cap";');
 g.reply=async()=>{throw Object.assign(new Error('Quyền đã đổi'),{exc_type:'PermissionError'});};
 for(const screen of screens){await run(screen+'()');assert(tl.querySelector('[data-qvhome]'),screen);}
 // Dựng lại cả khối có dữ liệu, không dựa vào frame để xoá nút.
 run('S.roles=[];TC_QUYEN.ma={CRMGOI:true,CRMNHOM:true,CRMDY:true,CRMCD:true,CRMHQ:true,CRMZL:true,MAUZL:true,HOMNAY:true,QCMETA:true,GRABLAI:true,GIAMGIA:true,MONDK:true};');
 for(const can of [false,true]){
  g.can=can;run('S.roles=window.can?["System Manager"]:[];');
  const hs=run('crmVeHoSo({khac:{},dong_y:{},mon:[],dip:[],lien_he:[],lh_con_nua:1})');
  assert.equal(hs.includes('data-crmhsdy'),can);assert.equal(hs.includes('data-crmhslh'),can);
  const zl=run('crmZlThe({ma:"thu",ten:"Thử",dem:{},hom_nay:{},ba_muoi:{}},window.can)');
  assert.equal(zl.includes('data-crmzlkiem'),can);
  run('MDK.chon={};mdkVeCap("Món đi kèm",{cap:[{name:"CAP-THU",mon_goc:"GOC",mon_goi_y:"GOI"}],dem:{}})');
  assert.equal(!!tl.querySelector('[data-mdkchon]'),can);
  assert.equal(!!tl.querySelector('[data-mdksua]'),can);
  assert.equal(!!tl.querySelector('[data-mdkmoi]'),can);
  // Trạng thái form còn đệm không được làm hiện nút lập Food App.
  run('GL.merchant="THU";GLQ.mo=1;glQc={duoc_lap:window.can,ds:[]};');
  assert.equal(run('glQcHtml()').includes('data-glqlap'),can);
  assert.equal(run('hnQuyTacHtml({duoc_doi:window.can,quy_tac:[{ma:"THU",ten:"Thử"}]})').includes('data-hncd'),can);
  const meta=run('qcgTheGy({duoc_ap:window.can,duoc_danh_dau:window.can,goi_y:[{hanh_dong:{},tieu_de:"Thử"}]})');
  assert.equal(meta.includes('data-qcgap'),can);assert.equal(meta.includes('data-qcgdd'),can);
  assert.equal(run('ggaMon({item:"THU",nhom:"chua",bang:[{}]},window.can)').includes('data-ggalap'),can);
 }
 // Trừ thẻ: tab, hồ sơ và PDF dùng đúng lối vào; phiên cũ giữ API cũ.
 const mt='vagabond.meta_tru_the.';
 g.atob=x=>Buffer.from(x,'base64').toString('binary');g.Blob=Blob;
 for(const active of [false,true]){
  run('S.roles=["Marketing"];TC_QUYEN.ma.QCMETA=true;QCM.tab="the";TC_QUYEN.hieu_luc='+Number(active)+';');
  calls=[];
  g.reply=async(m,a)=>{
   calls.push({m,a});
   if(m.includes('danh_sach'))return {rows:[{name:'HS-THU',ma_gd:'GD-THU',trang_thai:'Chưa lập',so_tien:100,luc_tru:'2026-12-28 10:00:00'}],dem:{},duoc_lap:0,duoc_duyet:0};
   if(m.includes('tai_bien_lai'))return {mime:'application/pdf',b64:Buffer.from('%PDF-1.4 thu').toString('base64')};
   return {name:'HS-THU',trang_thai:'Chưa lập',so_tien:100,bien_lai:'/private/files/thu.pdf',duoc_lap:0,duoc_duyet:0};
  };
  await run('scrQcMeta()');
  assert(calls.some(x=>x.m===mt+(active?'danh_sach_qc':'danh_sach')));
  await run('qmtHoSo("HS-THU",true)');
  assert(calls.some(x=>x.m===mt+(active?'xem_qc':'xem')));
  assert(!tl.getElementById('qmtGui'));assert(!tl.getElementById('qmtDuyet'));
  g.open=()=>({closed:false,location:{},close(){this.closed=true;}});
  g.URL.createObjectURL=()=> 'blob:thu';g.URL.revokeObjectURL=()=>{};
  await run('qmtXemBienLai("HS-THU",null,true,true)');
  assert(calls.some(x=>x.m===mt+(active?'tai_bien_lai_qc':'tai_bien_lai')));
  // Việc cần làm của kế toán giữ API cũ khi hiệu lực.
  calls=[];await run('qmtHoSo("HS-THU")');
  assert(calls.some(x=>x.m===mt+'xem'));
 }
 run('TC_QUYEN.hieu_luc=1;');
 g.reply=async()=>{throw Object.assign(new Error('Lỗi quyền thử'),{exc_type:'PermissionError'});};
 await run('qmtHoSo("HS-THU",true)');assert(tl.querySelector('[data-qvhome]'));
 // Lỗi gửi chỉ báo, giữ nội dung đang soạn và không thay màn bằng qvLoi.
 g.reply=async(m)=>{
  if(m===mt+'lap_ho_so')throw Object.assign(new Error('Không gửi được'),{exc_type:'PermissionError'});
  return {name:'HS-THU',trang_thai:'Chưa lập',so_tien:100,bien_lai:'/private/files/thu.pdf',co_bien_lai:1,duoc_lap:1,duoc_duyet:0};
 };
 await run('qmtHoSo("HS-THU",true)');
 tl.getElementById('qmtGc').value='Ghi chú thử còn nguyên';
 await tl.getElementById('qmtGui').onclick();
 assert.equal(tl.getElementById('qmtGc').value,'Ghi chú thử còn nguyên');assert(!tl.querySelector('[data-qvhome]'));
 // Cùng tập ô nhưng phiên bản thay đổi vẫn báo cần vẽ lại; đổi người không mượn dấu active.
 run('TC_QUYEN.user=S.user;');
 const boot=run('({user:S.user,ma:["ACC","CRMCD"],hieu_luc:2,vai:[],danh_muc:{}})');
 run('tcNhanQuyen')(boot,run('S.user'));assert(!run('tcNhanQuyen')(boot,run('S.user')));
 boot.hieu_luc=3;assert(run('tcNhanQuyen')(boot,run('S.user')));
 run('S.user="khac@example.invalid";');assert(!run('qvHieuLuc()'));
 console.log('B2a hành vi: 14 nhóm ca đạt, gồm 12 màn bị thu');
}
module.exports={main};
