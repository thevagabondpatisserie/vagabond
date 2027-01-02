'use strict';
const assert=require('assert');
const {run,g,tl}=require('./phan_quyen_a_1113.cjs');
(async()=>{
 let calls=[];
 g.reply=async(m,a)=>{calls.push(m);if(m.endsWith('ds_khach_no'))return {khach:[{khach:'KH-THU',ten:'Khách thử',hd:[{name:'HD-THU',tien:100,ngay:'2026-12-01'}]}]};if(m.endsWith('ds_phieu'))return {phieu:[]};if(m.endsWith('ds_tien_da_ve'))return {dong:[{pe:'PE-THU',tien:100,ngay_ve:'2026-12-01',tep_unc:[]}],dem:{}};return {ma_phieu:'CN-THU',tong_tien:100,trang_thai:'Cho thu',dong:[],qr:{},huy_duoc:0};};
 run('rawCall=function(m,a){return window.reply(m,a);};S.roles=[];TC_QUYEN={user:S.user,ma:{CN:true},trang_thai:"xong",hieu_luc:1};cnKhachMo="KH-THU";');
 await run('scrCongNo()');assert(calls.includes('vagabond.cong_no.ds_khach_no'));assert(!tl.querySelector('[data-cngom]'));assert(!tl.querySelector('[data-cnnhan]'));
 run('cnTab="ve";');await run('scrCongNo()');assert(!tl.querySelector('[data-cnunc]'));assert(!tl.querySelector('[data-cngs]'));
 await run('scrCnPhieu("CN-THU")');assert(!tl.getElementById('cnKiem'));assert(!tl.getElementById('cnKhop'));assert(!tl.getElementById('cnHuy'));assert(!tl.getElementById('cnThu'));assert(tl.getElementById('cnXuat'));
 run('TC_QUYEN.ma={};');calls=[];await run('scrCongNo()');assert(!calls.length);assert(tl.querySelector('[data-qvhome]'));
 // Cùng app thật, chuyển từng ô và kiểm các nút thao tác trên dữ liệu có dòng.
 const grant=cell=>{g.cell=cell;run('TC_QUYEN.ma={};TC_QUYEN.ma[window.cell]=true;TC_QUYEN.hieu_luc++;');calls=[];};
 const blocked=async code=>{run('TC_QUYEN.ma={};');calls=[];await run(code);assert(!calls.length,code);assert(tl.querySelector('[data-qvhome]'),code);};
 grant('CNPT');
 g.reply=async(m,a)=>{calls.push(m);return {cong_ty:'CT-THU',cac_cong_ty:['CT-THU'],dem:{tat_ca:1},so_hd:1,so_ncc:1,dong:[{name:'PI-THU',supplier_name:'Nhà cung cấp thử',con_no:100,account_currency:'VND',cho_duyet:[{je:'JE-THU',so_tien:100,unc:['/api/method/vagabond.cong_no_ncc.tai_unc?hoa_don=PI-THU&tep=FILE-THU']}]}]};};
 run('cntThe="hd";');await run('scrNoPhaiTra()');assert(calls.includes('vagabond.cong_no_ncc.danh_sach'));
 for(const sel of ['[data-cntbo]','[data-cntduyet]','[data-cntcan]','[data-cntdong]','#cntSo'])assert(!tl.querySelector(sel),sel);
 await blocked('scrNoPhaiTra()');
 grant('CNPT');
 g.reply=async(m,a)=>{calls.push(m);return {cong_ty:'CT-THU',ky:'2026-12',cac_ky:[],dem:{chua_gui:1},dong:[{ncc:'NCC-THU',ten:'Nhà cung cấp thử',chip:'chua_gui',tong:{}}],tong:{},cho_duyet:1};};
 await run('scrDoiChieuNcc()');assert(calls.includes('vagabond.doi_chieu_ncc.danh_sach'));assert(!tl.getElementById('dcLoat'));assert(!tl.getElementById('dcDuyet'));
 g.reply=async(m,a)=>{calls.push(m);return {cong_ty:'CT-THU',ky:'2026',ncc:'NCC-THU',ten:'Nhà cung cấp thử',chip:'chua_gui',bb:'BB-THU',khoi:[],tong:{},xm:{},xn:{},tep:[]};};
 await run('scrDoiChieuCt({ma:"BB-THU"})');
 for(const id of ['dcGui','dcLink','dcDoi','dcNhanMa'])assert(!tl.getElementById(id),id);assert(tl.getElementById('dcPdf'));
 await blocked('scrDoiChieuNcc()');await blocked('scrDoiChieuCt({ma:"BB-THU"})');
 for(const [cell,suffix] of [['SOTANG','so_tang'],['DUYETTANG','duyet_tang']]){
  grant(cell);run('dtgCua=window.cell;dtgChang="";');
  g.reply=async(m,a)=>{calls.push(m);if(m.includes('.ds_'))return {dong:[{name:'TANG-THU',grand_total:100,chang:'cho_duyet'}],dem_chang:{tat_ca:1},duyet_duoc:0};if(m.includes('.chi_tiet'))return {name:'TANG-THU',items:[],anh:[{url:'/api/method/vagabond.hang_tang.tai_anh_'+suffix+'?name=TANG-THU&tep=FILE-THU'}]};return {tien:100,so:1};};
  await run('scrDuyetTang()');assert(calls.includes('vagabond.hang_tang.ds_'+suffix));
  g.target=tl.querySelector('[data-dtgm]');assert(g.target);await run('dtgBam({target:window.target})');await new Promise(resolve=>setImmediate(resolve));
  assert(calls.includes('vagabond.hang_tang.chi_tiet_'+suffix));
  assert(tl.getElementById('vgbBody').innerHTML.includes('tai_anh_'+suffix),'ảnh theo cửa riêng');
  run('TC_QUYEN.luc=Date.now();');await run('scrDuyetTang()');assert.strictEqual(run('Object.keys(dtgChiTiet).length'),0,'đổi bản quyền bỏ chi tiết cũ');
  for(const sel of ['[data-dtgok]','[data-dtgtc]','[data-dtgqlok]','[data-dtgqltc]','[data-dtgnhac]','[data-dtgbill]'])assert(!tl.querySelector(sel),sel);
  await run('scrTangBaoCao()');assert(calls.includes('vagabond.hang_tang.bao_cao_'+suffix));
  await blocked('scrDuyetTang()');await blocked('scrTangBaoCao()');
 }
 for(const [cell,suffix] of [['BNTM','_bntm'],['NQ','']]){
  grant(cell);run('BNT_TOI=window.cell==="BNTM"?1:0;');
  g.reply=async(m,a)=>{calls.push(m);if(m.includes('.diem_'))return {diem:[]};if(m.includes('.danh_sach'))return {ds:[{name:'NQ-THU',trang_thai:'Nháp',tong_thuc_nhan:100}],dem:{}};return {ma:'NQ-THU',trang_thai:'Nháp',tong_thuc_nhan:100,ca:[],menh_gia:[],anh_minh_chung:'/api/method/vagabond.nop_quy.tai_anh'+(suffix||'_nq')+'?ma=NQ-THU'};};
  await run('scrBntDs()');assert(calls.includes('vagabond.nop_quy.danh_sach'+suffix));assert(!tl.getElementById('bntTao'));
  run('nqXem="NQ-THU";');await run('scrNopQuyXem()');assert(calls.includes('vagabond.nop_quy.chi_tiet'+suffix));
  for(const id of ['nqKyGiao','nqKyNhan','nqSua','nqHuy'])assert(!tl.getElementById(id),id);assert(tl.getElementById('nqPdf'));
  run('bcTaiVe=function(){};');await tl.getElementById('nqPdf').onclick();assert(calls.includes('vagabond.nop_quy.xuat_pdf'+suffix));
  await blocked('scrBntDs()');await blocked('scrNopQuyXem()');
 }
 grant('NQ');await run('scrNopQuy()');assert(!tl.getElementById('nqTao'));await blocked('scrNopQuy()');
 console.log('CN, CNPT, SOTANG, DUYETTANG, BNTM, NQ: cửa đúng ô, chỉ đọc và bị thu đạt');
})().catch(e=>{console.error(e);process.exit(1);});
