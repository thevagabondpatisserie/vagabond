'use strict';
const assert=require('assert');
const {run,g,tl}=require('./phan_quyen_a_1113.cjs');
(async()=>{
 let calls=[];
 const mon={ma:'BANH-THU',ten:'Bánh thử',sl:2,dvt:'Cái'};
 const reply={
  'vagabond.ke_hoach_mua.xem':{chi_doc:1,quyen:{mua:0,du_ban:0},mua:{name:'MUA-THU',ten_mua:'Mùa thử'},cac_mua:[],banh:[],btp:[],nvl:[{...mon,trang_thai:'thieu',can:24,can_hao:24,ton:2,cho_ve:0,cho_duyet:0,thieu:22,so_mua:22,he_so:1,dvt_mua:'Cái',gia_mua:null,tien:null,dung_cho:['Bánh thử']}],tong:{so_thieu:1,tien:null}},
  'vagabond.ke_hoach_sx.xem':{chi_doc:1,co_phieu:0,ngay:'2099-01-01',tom_tat:'Chưa có phiếu kế hoạch.'},
  'vagabond.giay_bep.danh_sach_btp':{ds:[{...mon,bom:'BOM-THU',anh:''}]},
  'vagabond.in_bep.danh_sach':{chi_doc:1,ds:[{name:'BILL-THU',phieu:'MR-THU',mon:'Bánh thử',loai:'Mới',trang_thai:'Đã in',creation:'2099-01-01 10:00',in_luc:'2099-01-01 10:01',chi_doc:1}],may:[],hop:{},duoc_cai:0},
  'vagabond.cong_thuc.danh_sach':{chi_doc:1,ds:[{...mon,bom:'BOM-THU',trang_thai:'dang_dung',so_luong:1,tab:'pastry',sua_luc:'2099-01-01'}],tong:1,theo_tab:{}},
  'vagabond.cong_thuc.chi_tiet':{chi_doc:1,bom:'BOM-THU',...mon,dong:[mon],ban_truoc:[],ban_sau:[],lich_su:[],trang_thai:'dang_dung'},
  'vagabond.de_xuat_cong_thuc.danh_sach':{chi_doc:1,ds:[{name:'DX-THU',ten_banh:'Bánh thử',trang_thai:'Nháp',loai:'Mới'}],dem:{tat_ca:1}},
  'vagabond.tiec.don_tiec':{ds:[{chi_doc:1,hop_dong:'HD-THU',ten:'Tiệc thử',so_lan_xuat:1}],tong:1},
  'vagabond.tiec.chi_tiet_tiec':{chi_doc:1,hop_dong:'HD-THU',ten:'Tiệc thử',ngay_su_kien:'2099-01-01',phieu:[{phieu:'SE-THU',ngay:'2099-01-01',dong:[mon]}],duoc_xuat:0},
  'vagabond.gom_mua.ds':{chi_doc:1,so_phieu:1,nhom:[{ncc:'NCC-THU',ten_ncc:'Nhà cung cấp thử',mon:[{...mon,xin:2,ngay_can:'2099-01-01'}]}]}
 };
 g.reply=async(m,a)=>{if(m==='vagabond.chuong.dem')return {};calls.push([m,a]);assert(m in reply,'API chưa dự kiến '+m);return JSON.parse(JSON.stringify(reply[m]));};
 run('rawCall=function(m,a){return window.reply(m,a);};S.roles=[];S.masterUser=S.user;TC_QUYEN={user:S.user,ma:{},trang_thai:"xong",hieu_luc:1};');
 const cases={KHSX:'scrKeHoachSX',INGIAY:'scrInGiay',BILLBEP:'scrBillBep',CTBOM:'scrCongThuc',DXCT:'scrDxDs',TIEC:'scrDonTiec',GOMMUA:'scrGomMua',KHMUA:'scrKeHoachMua'};
 for(const [cell,fn] of Object.entries(cases)){
  run('S.stack=['+fn+'];TC_QUYEN.ma={};');calls=[];await run(fn+'()');assert.strictEqual(calls.length,0,cell+' bị thu không đọc');
  run('TC_QUYEN.ma={'+cell+':true};');calls=[];await run(fn+'()');
  const body=tl.getElementById('vgbBody');assert(!body.textContent.includes('API chưa dự kiến'),cell);
  if(cell==='INGIAY'){await run('igNapDs(false)');assert(calls.some(c=>c[0]==='vagabond.giay_bep.danh_sach_btp'));}
  else assert(calls.length,cell+' đã đọc');
  assert(!tl.querySelector('[data-bblai]')&&!tl.getElementById('bbCai'),cell+' không in hoặc cài');
  assert(!tl.getElementById('khmNhap')&&!tl.getElementById('khmTao')&&!tl.getElementById('khsxLap')&&!tl.getElementById('dxChup')&&!tl.querySelector('[data-gmchot]'),cell+' không lập hoặc chốt');
  if(cell!=='INGIAY')assert(!tl.getElementById('vgbFab')||tl.getElementById('vgbFab').style.display==='none',cell+' không dấu cộng lập');
  if(cell==='GOMMUA')assert(body.textContent.includes('01/01/2099'),'ngày đúng định dạng');
 }
 run('TC_QUYEN.ma={CTBOM:true,TIEC:true};');await run('scrCongThucXem("BOM-THU")');assert(tl.getElementById('vgbBody').textContent.includes('Đang ẩn giá vốn'));await run('scrTiecXem("HD-THU")');assert(!tl.querySelector('[data-huy]'));
 // Các màn có bộ nhớ cũ chỉ gọi một lần khi mở lại, cả trước và sau áp dụng.
 for(const effective of [0,1]){
  run('TC_QUYEN.hieu_luc='+effective+';TC_QUYEN.ma={KHSX:true,CTBOM:true,TIEC:true,GOMMUA:true,KHMUA:true};S.roles=["Purchase User"];khsx.d=null;ctD.ds=null;tcD.ds=null;GM.d=null;KHM.d=null;');
  for(const fn of ['scrKeHoachSX()','scrCongThuc()','scrDonTiec()','scrGomMua(1)','scrKeHoachMua(null,1)']){
   calls=[];await run(fn);const first=calls.length;await run(fn);assert.strictEqual(calls.length,first,fn+' giữ bộ nhớ');
  }
 }
 assert(!calls.some(c=>/\.luu|\.ghi_so|\.chot|\.in_lai|\.doc_anh/.test(c[0])));
 console.log('B2b3 phần cuối: tám ô, chi tiết, nút thao tác và bộ nhớ đạt');
})().catch(e=>{console.error(e);process.exitCode=1;});
