'use strict';
const assert=require('assert');
const {run,g,tl}=require('./phan_quyen_a_1113.cjs');
(async()=>{
 let calls=[];
 const row={name:'EV-THU',ma:'EV-THU',ten:'Tiệc thử',ngay:'2099-01-01',tt:'sap_toi',mon:[],chi_doc:1,ban_so:1,bep_xem_ban:0,sdt_khach:'Đang ẩn. Chỉ người có vai đọc đơn sự kiện xem được.',ten_khach:'Khách thử'};
 g.reply=async(m,a)=>{
  if(m==='vagabond.chuong.dem')return {};
  calls.push([m,a]);
  if(m.includes('don_event.danh_sach'))return {rows:[row],tt:[],hom_nay:'2099-01-01'};
  if(m.includes('don_event.chi_tiet'))return {...row,tt_ds:[],viec:[],lich_su:[]};
  if(m==='vagabond.so_don.danh_sach')return {rows:[{ma:'DON-THU',nguon:'web',khach:'Khách thử',sdt:'Đang ẩn',ngay:'2099-01-01',mon:[],chi_doc:1}],hom_nay:'2099-01-01',chi_doc:1,diem:[]};
  if(m==='vagabond.thiet_ke_rieng.ds_don')return {rows:[],hom_nay:'2099-01-01',chi_doc:1};
  if(m==='vagabond.tang_qua.ds_dot')return {ds:[],chi_doc:1};
  if(m==='vagabond.tang_qua.danh_sach')return {ds:[],chi_doc:1,dot:{ten_dot:'Đợt thử'},dem:{},tong:{}};
  if(m==='vagabond.dat_ban.ds_dat_ban')return {rows:[{name:'BAN-THU',ten:'Khách thử',ngay:'2099-01-01',gio:'10:00',sdt:'Đang ẩn',so_khach:2,trang_thai:'Chờ xác nhận',chi_doc:1}],hom_nay:'2099-01-01',dem:{}};
  if(m==='vagabond.bien_tap_menu.mo')return {diem:'DIEM-THU',ten_diem:'Điểm thử',chi_doc:1,dang_chay:{nhom:[]},nhap:{nhom:[{ten:'Trà',hien:1,mon:['TRA-THU']}]},mon:[{ma:'TRA-THU',ten:'Trà thử'}],thay_doi:[]};
  if(m==='vagabond.khuyen_mai.ds_ctkm_km')return {km:[{name:'KM-THU',ten:'Chương trình thử',bat:1}],chi_doc:1};
  if(m==='vagabond.khuyen_mai.ds_combo_km')return {combo:[],chi_doc:1};
  if(m==='vagabond.khuyen_mai.danh_muc')return {};
  if(m==='vagabond.khuyen_mai.xem_ctkm')return {km:{name:'KM-THU',ten:'Chương trình thử',chi_doc:1,dong_mon:[]}};
  if(m==='vagabond.don_dau_web.doc_cai_dat')return {};
  if(m==='vagabond.goi_mon_ban.diem_in_qr')return [{ma:'DIEM-THU',ten:'Điểm thử',chi_doc:1,da_khai:1,nhom:[{ten:'A',ban:['A1']}]}];
  throw Error('Cửa chưa dự kiến: '+m);
 };
 run('rawCall=function(m,a){return window.reply(m,a);};S.roles=[];TC_QUYEN={user:S.user,ma:{},trang_thai:"xong",hieu_luc:1};');
 for(const [cell,fn] of [['EVT','scrDonEvent()'],['EVSAP','scrEventSapToi()']]){
  calls=[];await run(fn);assert(!calls.length);assert(tl.querySelector('[data-qvhome]'));
  run('TC_QUYEN.ma={'+cell+':true};');await run(fn);assert(calls.length);
  await run('scrEvXem("EV-THU","'+cell+'")');
  assert(calls.at(-1)[0]==='vagabond.don_event.chi_tiet'+(cell==='EVSAP'?'_evsap':''));
  for(const id of ['evSua','evHuy','evDaXem','evXuat'])assert(!tl.getElementById(id),id);
  assert(tl.getElementById('vgbBody').textContent.includes('Đang ẩn'));
  run('TC_QUYEN.ma={};');
 }
 const cases={QLDT:'scrSoDonDatTruoc()',DDT:'scrDonDatTruoc()',TQV:'scrTqDot()',DATBAN:'scrDatBan()',BTM:'scrBienTapMenu()',KM:'scrKhuyenMai()',GMBQR:'scrGmbInQr()'};
 for(const [cell,fn] of Object.entries(cases)){
  run('TC_QUYEN.ma={};');calls=[];await run(fn);assert(!calls.length,cell);assert(tl.querySelector('[data-qvhome]'),cell);
  run('TC_QUYEN.ma={'+cell+':true};');calls=[];await run(fn);assert(calls.length,cell);
  assert(!tl.querySelector('[data-qvhome]'),cell);
  assert(!tl.getElementById('vgbBody').textContent.includes('Cửa chưa dự kiến'),cell);
  assert(!calls.some(x=>/luu|cap_nhat|dong_bo|doi_trang|len_don|xuat_ban/.test(x[0])),cell+' không ghi bù');
  if(cell==='QLDT'){
   /* Chỉ xem: không in cờ, không tạo cờ, không tìm đơn ngoài danh sách, không ghi ai đã mở đơn. */
   const nut='[data-sddinco],[data-conhanh],[data-sddco1],[data-sddxa]';
   assert(!tl.querySelector(nut),'nút cờ ở màn');
   run('sdd.tim="DON-LA-12345";');await run('scrSoDonDatTruoc()');assert(!tl.querySelector(nut),'khối tìm mọi ngày');
   run('sdd.tim="";');await run('scrSoDonDatTruoc()');
   await run('sddXem(sdd.kq.rows[0],sdd.kq)');assert(tl.body.textContent.includes('Chỉ xem đơn'));assert(!tl.querySelector(nut),'nút cờ trong đơn');
   assert(!calls.some(x=>/da_mo|tim_ma_don|co_banh/.test(x[0])),'không gọi cửa thao tác');
  }
  if(cell==='BTM'){
   assert(tl.getElementById('vgbBody').textContent.includes('Trà thử'));
   calls=[];await run('btmDoi();btmLuu();scrBtmXuat();');assert(!calls.length,'menu không tự lưu hoặc xuất');
  }
  if(cell==='KM'){
   assert(tl.querySelector('[data-kmdoc]'));await run('kmSheetCtkm("KM-THU")');
   assert(tl.body.textContent.includes('Đang ẩn số điện thoại'));assert(!tl.getElementById('kmLuu'));
  }
  if(cell==='TQV'){
   calls=[];run('tq.dot="DOT-THU";');await run('scrTqDs()');
   assert(!calls.some(x=>x[0].includes('cap_nhat_tu_don')));
  }
  if(cell==='DATBAN')for(const attr of ['dbxn','dbden','dbhuy'])assert(!tl.querySelector('[data-'+attr+']'));
  if(cell==='GMBQR')assert(!run('gqSua'));
 }
 run('TC_QUYEN.ma={EVSAP:true};S.roles=["Sales User"];');calls=[];
 await run('evMoSua("EV-THU","EVSAP")');
 assert(calls.some(x=>x[0]==='vagabond.don_event.chi_tiet_evsap'));
 assert(run('evF.cua')==='EVSAP','giữ cửa khi mở biểu mẫu sửa');
 console.log('Giao diện chín ô đạt, không gọi ghi bù, không tự lưu nháp');
})().catch(e=>{console.error(e);process.exitCode=1;});
