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
  'vagabond.mua_hang.ds_po':{chi_doc:1,don:[{name:'PO-THU',supplier:'NCC-THU',supplier_name:'Nhà cung cấp thử',ngay:'2099-01-01',hen:'2099-01-02',nhom:'nhan_mot_phan'}],dem:{'':1,nhan_mot_phan:1},nhom:[{k:'',ten:'Tất cả',ic:'📋'},{k:'nhan_mot_phan',ten:'Nhận một phần',ic:'📦'}],tong_dong:1},
  'vagabond.mua_hang.xem_po':{chi_doc:1,name:'PO-THU',ncc:'NCC-THU',ten_ncc:'Nhà cung cấp thử',ngay:'2099-01-01',hen:'2099-01-02',nhom:'nhap',docstatus:0,mon:[{...mon,sl:10,da_nhan:3,con_lai:7}]},
  'vagabond.de_xuat_cong_thuc.chi_tiet':{chi_doc:1,name:'DX-THU',ten_banh:'Bánh thử',loai:'Mới',trang_thai:'Nháp',quyen:{},du_lieu:{sizes:['16','20'],dong:[{id:'d1',ma:'NL-THU',ten:'Bột thử',dvt:'Gram',gram:{16:2,20:3},dich:'NVL'}]},anh_so:[]},
  'vagabond.de_xuat_cong_thuc.danh_sach':{chi_doc:1,ds:[{name:'DX-THU',ten_banh:'Bánh thử',trang_thai:'Nháp',loai:'Mới'}],dem:{tat_ca:1}},
  'vagabond.tiec.don_tiec':{ds:[{chi_doc:1,hop_dong:'HD-THU',ten:'Tiệc thử',so_lan_xuat:1}],tong:1},
  'vagabond.tiec.chi_tiet_tiec':{chi_doc:1,hop_dong:'HD-THU',ten:'Tiệc thử',ngay_su_kien:'2099-01-01',phieu:[{phieu:'SE-THU',ngay:'2099-01-01',dong:[mon]}],duoc_xuat:0},
  'vagabond.gom_mua.ds':{chi_doc:1,so_phieu:1,nhom:[{ncc:'NCC-THU',ten_ncc:'Nhà cung cấp thử',mon:[{...mon,xin:2,ngay_can:'2099-01-01'}]}]}
 };
 g.reply=async(m,a)=>{if(m==='vagabond.chuong.dem')return {};calls.push([m,a]);assert(m in reply,'API chưa dự kiến '+m);return JSON.parse(JSON.stringify(reply[m]));};
 run('rawCall=function(m,a){return window.reply(m,a);};S.roles=[];S.masterUser=S.user;TC_QUYEN={user:S.user,ma:{},trang_thai:"xong",hieu_luc:1};');
 const cases={KHSX:'scrKeHoachSX',INGIAY:'scrInGiay',BILLBEP:'scrBillBep',CTBOM:'scrCongThuc',DXCT:'scrDxDs',TIEC:'scrDonTiec',GOMMUA:'scrGomMua',KHMUA:'scrKeHoachMua',PO:'scrDonMua'};
 for(const [cell,fn] of Object.entries(cases)){
  run('S.stack=['+fn+'];TC_QUYEN.ma={};');calls=[];await run(fn+'()');assert.strictEqual(calls.length,0,cell+' bị thu không đọc');
  run('TC_QUYEN.ma={'+cell+':true};');calls=[];await run(fn+'()');
  const body=tl.getElementById('vgbBody');assert(!body.textContent.includes('API chưa dự kiến'),cell);
  if(cell==='INGIAY'){await run('igNapDs(false)');assert(calls.some(c=>c[0]==='vagabond.giay_bep.danh_sach_btp'));}
  else assert(calls.length,cell+' đã đọc');
  assert(!tl.querySelector('[data-bblai]')&&!tl.getElementById('bbCai'),cell+' không in hoặc cài');
  assert(!tl.getElementById('khmNhap')&&!tl.getElementById('khmTao')&&!tl.getElementById('khsxLap')&&!tl.getElementById('dxChup')&&!tl.querySelector('[data-gmchot]'),cell+' không lập hoặc chốt');
  if(cell!=='INGIAY')assert(!tl.getElementById('vgbFab')||tl.getElementById('vgbFab').style.display==='none',cell+' không dấu cộng lập');
  if(cell==='CTBOM')assert(!tl.getElementById('ctExcel'),'CTBOM không mở Excel');
  if(cell==='PO'){
   assert(!tl.querySelector('[data-bgmmo]'),'PO không soạn đơn');
   assert(body.textContent.includes('Nhận một phần')&&!body.textContent.includes('NaN'),'PO nhận một phần giữ trạng thái, không tính phần trăm từ trường đã ẩn');
  }
  if(cell==='GOMMUA')assert(body.textContent.includes('01/01/2099'),'ngày đúng định dạng');
 }
 run('TC_QUYEN.ma={PO:true,DXCT:true};poXem="PO-THU";');calls=[];await run('scrDonMuaXem()');
 assert(tl.getElementById('vgbBody').textContent.includes('Bánh thử'));
 assert(!tl.getElementById('bgmXn')&&!tl.querySelector('[data-bgmthem]')&&!tl.querySelector('[data-sgdong]'));
 assert(!tl.querySelector('a[href*="tai_bo"]')&&!tl.getElementById('vgbBody').textContent.includes('Tổng cộng'));
 assert.strictEqual(calls.length,1,'PO chỉ đọc chi tiết, không hỏi hồ sơ hay dữ liệu ghi');
 calls=[];await run('dxMo("DX-THU")');
 assert(!calls.some(c=>/\.(tu_cong_thuc|goi_y_ma|goi_y_size_dong|gia_ma)$/.test(c[0])),'DXCT chỉ đọc không gọi cửa chuẩn bị ghi');
 assert(!tl.getElementById('dxThemCo')&&!tl.getElementById('dxLuu'),'DXCT không mở soạn');
 run('TC_QUYEN.ma={CTBOM:true,TIEC:true};');await run('scrCongThucXem("BOM-THU")');assert(tl.getElementById('vgbBody').textContent.includes('Đang ẩn giá vốn'));assert(!tl.getElementById('ctDc')&&!tl.getElementById('ctExcelMot')); await run('scrTiecXem("HD-THU")');assert(!tl.querySelector('[data-huy]'));
 // Các màn có bộ nhớ cũ chỉ gọi một lần khi mở lại, cả trước và sau áp dụng.
 for(const effective of [0,1]){
  run('TC_QUYEN.hieu_luc='+effective+';TC_QUYEN.ma={KHSX:true,CTBOM:true,TIEC:true,GOMMUA:true,KHMUA:true};S.roles=["Purchase User"];khsx.d=null;ctD.ds=null;tcD.ds=null;GM.d=null;KHM.d=null;');
  for(const fn of ['scrKeHoachSX()','scrCongThuc()','scrDonTiec()','scrGomMua(1)','scrKeHoachMua(null,1)']){
   calls=[];await run(fn);const first=calls.length;await run(fn);assert.strictEqual(calls.length,first,fn+' giữ bộ nhớ');
  }
 }
 assert(!calls.some(c=>/\.luu|\.ghi_so|\.chot|\.in_lai|\.doc_anh/.test(c[0])));
 console.log('B2b3 phần cuối: chín ô, chi tiết, nút thao tác và bộ nhớ đạt');
})().catch(e=>{console.error(e);process.exitCode=1;});
