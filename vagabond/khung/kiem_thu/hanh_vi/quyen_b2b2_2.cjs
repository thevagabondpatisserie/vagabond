'use strict';
const assert=require('assert');
const {run,g,tl}=require('./phan_quyen_a_1113.cjs');
(async()=>{
 let calls=[];
 const vd={name:'VD-THU',ma_don:'DON-THU',khach:'Khách thử',ngay_giao:'2099-01-01',trang_thai:'Chờ giao',mon:[],chi_doc:1};
 const mua={co_so:1,mua:'MUA-THU',ten_mua:'Mùa thử',tu_ngay:'2099-01-01',den_ngay:'2099-01-31',tinh_trang:'Dang chay',dong:[{ma_hang:'BANH-THU',ten_banh:'Bánh thử',san_xuat:10,co_the_ban:8,ten_khach_cho:'Đang ẩn. Chỉ Bán hàng xem được.'}],lich:{ngay:[],o:{},muc:{},tai:{},tran:{}},san_luong:[],dot:[],doi_ruot:[],dinh_muc:[]};
 g.reply=async(m,a)=>{
  if(m==='vagabond.chuong.dem')return {};
  calls.push([m,a]);
  if(m.endsWith('.ds_khach'))return {khach:[{ma:'KH-THU',ten:'Khách thử',dt:'Đang ẩn. Chỉ Bán hàng và Kế toán xem được.',tien:100}],tong_khach:1,tong_tien:100};
  if(/\.ds_hang(_kh)?$/.test(m))return {hang:[]};
  if(/\.ho_so(_kh)?$/.test(m))return {khach:{name:'KH-THU',customer_name:'Khách thử'},lien_he:{sdt:'Đang ẩn. Chỉ Bán hàng và Kế toán xem được.'},chi_doc:m.endsWith('_kh')?1:0,la_gop:1,don_gan_day:[]};
  if(m.endsWith('.ds_su_kien'))return {su_kien:[{id:'SK-THU',ten:'Sự kiện thử',so_ve:2}],hom_nay:'2099-01-01'};
  if(m.endsWith('.khach_su_kien'))return {khach:[{name:'VE-THU',ten:'Khách thử',ma_ve:'VE-THU',sdt:'Đang ẩn. Chỉ Bán hàng xem được.',so_ve:2,trang_thai:'Đã xác nhận'}],tong:{so_ve:2}};
  if(m.endsWith('.danh_sach_vd'))return [vd];
  if(m.endsWith('.chi_tiet_vd')||m==='frappe.client.get')return {...vd,chi_doc:m==='frappe.client.get'?0:1};
  if(m.includes('.ds_shipper')||m.includes('.ds_diem_pickup'))return [];
  if(m.endsWith('.bo_loc_vd'))return {tong:1};
  if(m.endsWith('.chi_phi_danh_sach'))return {rows:[{name:'CP-THU',loai:'Đổ xăng',so_tien:100,ngay:'2099-01-01',trang_thai:'Chờ duyệt'}],la_ke_toan:0,dem:{},tong_tien:100};
  if(m.endsWith('.otp_muc'))return {dang_an:1,thong_bao:'Đang ẩn. Chỉ quản lý được cấp mã xem được.'};
  if(m.endsWith('.danh_sach_tdw'))return {ds:[{ma:'DW-THU',ten:'Khách thử',tt:'chua_thu',tt_chu:'Chưa thu',tong:100,con:100,chi_doc:1}],chi_doc:1,diem:'DIEM-THU',cac_diem:[],pt:[]};
  if(m==='vagabond.don_quay.danh_sach')return {ds:[{ma:'DW-THU',ten:'Khách thử',tt:'Chờ quầy xác nhận',bill:'SI-THU',chi_doc:1}],diem:'DIEM-THU',cac_diem:[]};
  if(m==='vagabond.mua_vu.danh_sach')return {ds:[{name:'MUA-THU',ten_mua:'Mùa thử',tu_ngay:'2099-01-01',den_ngay:'2099-01-31'}]};
  if(m==='vagabond.mua_vu.bang')return mua;
  if(m==='vagabond.mua_vu.bang_ngay')return {co_so:1,dong:mua.dong,ngay:'2099-01-01'};
  if(m.endsWith('.dau_chong_nham')||m.endsWith('.go_anh'))return {};
  throw Error('Cửa chưa dự kiến: '+m);
 };
 run('rawCall=function(m,a){return window.reply(m,a);};S.roles=[];TC_QUYEN={user:S.user,ma:{},trang_thai:"xong",hieu_luc:1};');
 const cases={KH:['scrKhachHang()','scrKhachChiTiet("KH")'],KSK:['scrKhachSuKien()','scrKhachSuKienCt()'],VD:['scrVanDon()','scrVdView("VD-THU","VD")'],CPX:['scrVdChiPhi()'],OTP:['scrOtp()'],TDW:['scrThuDonWeb()'],DGQ:['scrDonGiaoQuay()'],KBM:['scrMuaVuDs()','scrMuaVu()']};
 for(const [cell,fns] of Object.entries(cases))for(const fn of fns){calls=[];await run(fn);assert(!calls.length,cell+': '+fn);assert(tl.querySelector('[data-qvhome]'),fn);}
 async function open(cell,fn){run('TC_QUYEN.ma={'+cell+':true};');calls=[];await run(fn);assert(calls.length,cell);assert(!tl.querySelector('[data-qvhome]'),cell);assert(!tl.getElementById('vgbBody').textContent.includes('Cửa chưa dự kiến'),cell);}
 await open('KH','scrKhachHang()');assert(tl.querySelector('[data-khx]'));
 run('khMa="KH-THU"');await open('KH','scrKhachChiTiet("KH")');assert(!tl.getElementById('khSuaTt'));assert(!tl.querySelector('[data-khsh]'));assert(tl.getElementById('vgbBody').textContent.includes('Đang ẩn'));
 run('TC_QUYEN.ma={};S.roles=["Sales User"];');calls=[];await run('scrKhachChiTiet()');assert(calls.some(x=>x[0]==='vagabond.khach_hang.ho_so'),'hồ sơ màn khác còn cửa riêng');run('S.roles=[]');
 await open('KSK','scrKhachSuKien()');run('skMo="SK-THU"');await open('KSK','scrKhachSuKienCt()');assert(!tl.querySelector('[data-skvao]'));assert(!tl.querySelector('[data-skbo]'));
 await open('VD','scrVanDon()');assert(calls.some(x=>x[0].endsWith('.danh_sach_vd')));assert(!tl.querySelector('[data-va="dongbo"]'));assert(run('vdChiXem()')===true);assert(!tl.getElementById('vgbTop')?.textContent.includes('➕') && !tl.body.textContent.includes('➕'),'chỉ xem không có nút lập vận đơn');
 await open('VD','scrVdView("VD-THU","VD")');assert(!tl.querySelector('[data-va="ky"]'));assert(!tl.querySelector('[data-va="giao"]'));assert(!calls.some(x=>x[0].endsWith('.dau_chong_nham')));
 run('TC_QUYEN.ma={};S.roles=["Shipper"];');calls=[];await run('scrVdView("VD-THU")');assert(calls.some(x=>x[0]==='frappe.client.get'),'QR in sẵn giữ cửa cũ');run('S.roles=[]');
 // Thao tác vai cũ quay lại đúng cửa VD; QR không mang ngữ cảnh vẫn giữ cửa cũ.
 run('TC_QUYEN.ma={};S.roles=["Shipper"];xacNhan=async function(){return true;};go=function(fn){return fn();};');calls=[];
 await run('vdGoAnh({name:"VD-THU"},"anh_giao","VD")');
 assert(calls.length===1 && calls[0][0]==='vagabond.van_don.go_anh');assert(tl.querySelector('[data-qvhome]'));
 calls=[];await run('scrVdGoiXe("VD-THU","GreenSM","VD")');assert(!calls.length);run('S.roles=[]');
 await open('VD','scrVdGoiXe("VD-THU","GreenSM","VD")');assert(calls.every(x=>x[0]==='vagabond.van_don.chi_tiet_vd'));
 await open('CPX','scrVdChiPhi()');assert(!tl.getElementById('cpGui'));assert(tl.getElementById('cpXuat'));
 await open('OTP','scrOtp()');assert(tl.getElementById('vgbBody').textContent.includes('Đang ẩn'));assert(!calls.some(x=>x[0].endsWith('.otp_hien_tai')));
 await open('TDW','scrThuDonWeb()');assert(tl.querySelector('[data-tdw]'));assert(!tl.querySelector('[data-tdwthu]'));assert(!tl.querySelector('[data-tdwhuy]'));
 await open('DGQ','scrDonGiaoQuay()');assert(tl.querySelector('[data-dq]'));for(const k of ['xn','tc','xe','xong','bill'])assert(!tl.querySelector('[data-dq'+k+']'),k);
 await open('KBM','scrMuaVuDs()');assert(!tl.getElementById('mvMoi'));run('MV.mua="MUA-THU"');await open('KBM','scrMuaVu()');assert(!tl.getElementById('mvSoat'));assert(!tl.getElementById('mvThem'));assert(!tl.getElementById('mvDuBan'));assert(!calls.some(x=>x[0].endsWith('.xin_dong_bo')));
 for(const tab of ['sp','sl','lich','dot','dr','dm']){run('MV.xem='+JSON.stringify(tab)+';mvVe();');for(const attr of ['mvsx','mvnhain','mvgo','mvdotve','mvdotxoa','mvdrxoa','mvdmxoa','cbweb','cbton','cbsua'])assert(!tl.querySelector('[data-'+attr+']'),tab+': '+attr);}

 // Codex #1228: địa chỉ, số điện thoại đã che thì không có nút chỉ đường, link gọi; vai cũ vẫn có.
 vd.dia_chi='Đang ẩn. Chỉ Bán hàng và Kế toán xem được.';await open('VD','scrVanDon()');assert(!tl.querySelector('[data-di]'));
 const goi=()=>[...tl.querySelectorAll('a')].filter(x=>/^tel:/.test(x.getAttribute('href')||''));
 Object.assign(vd,{nguoi_nhan:'Người nhận thử',sdt_nhan:vd.dia_chi});await open('VD','scrVdView("VD-THU","VD")');assert(!tl.querySelector('[data-va="chiduong"]'));assert(!goi().length);
 await open('KSK','scrKhachSuKienCt()');assert(!goi().length);
 assert(run('qvGoi("0900000009","LINK")')==='LINK');
 assert(run('vdNutDong({dia_chi:"9 Đường Thử",trang_thai:"Chờ giao"},false)').includes('data-di='));
 await open('DGQ','scrDonGiaoQuay()');assert(!goi().length);
 console.log('B2b2.2: tám ô trên app thật, cửa riêng KH/QR và nút ghi theo vai cũ đạt');
})().catch(e=>{console.error(e);process.exit(1);});
