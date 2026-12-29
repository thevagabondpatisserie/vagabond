'use strict';
const assert=require('assert');
const {run,g,tl}=require('./phan_quyen_a_1113.cjs');
(async()=>{
 let calls=[];
 g.reply=async(m,a)=>{
  if(m==='vagabond.chuong.dem')return {};
  calls.push([m,a]);
  if(m.endsWith('.doi_soat_cod')) return [{shipper:'giao@example.invalid',ten:'Người giao thử',don:[{name:'VD-THU',ma_don:'DON-THU',tien_thu_ho:100}],tong_cod:100,so_don:1,so_don_chua:1,chua_doi_soat:100}];
  if(m.endsWith('.ds_bill_ck'))return {rows:[{name:'SI-THU',ma:'DON-THU',tong:100,tt:'chua',khach:'Khách thử'}],diem_ds:[]};
  if(m.endsWith('.cai_dat')) return {duoc_sua:false,mac_dinh:{},trang_thai:[],phan_loai:[],mau_in:[]};
  if(m.endsWith('.cd_doc'))return {};
  if(m.endsWith('.chi_tiet')&&m.includes('.hop_dong.'))return {hop_dong:{name:'HD-THU',trang_thai:'Nhap'},hoa_don:[],chi_doc:1};
  if(m.endsWith('.xem_phieu'))return {name:'PT-THU',chi_doc:1,qr:{},dot:[]};
  if(m.endsWith('.bang_gia'))return {khach:{name:'KH-THU',customer_name:'Quán thử',nguoi:[]},gia:[],goi_y:[],ds_bang:[],hd:[],ngung:[],san_mon:{}};
  if(m.endsWith('.xem_don'))return {name:'SO-THU',khach:'Quán thử',dong:[],phieu:[],trang_thai:'cho_tt'};
  if(m.endsWith('.ds_phieu')&&m.includes('.don_huy.'))return {dong:[{name:'PH-THU',trang_thai:'Cho chi',unc:[],bang_chung:[]}],chip:{diem:[],loai:[],trang_thai:[]},dem:{diem:{},loai:{},trang_thai:{}},buoc:[],diem:[],loai:[],trang_thai:[]};
  if(m.endsWith('.phi_book_app'))return {thang:'2026-12',rows:[],don:[],nhom:[],chi_tiet:[],tong_tien:100};
  return {rows:[],ds:[],dem:{},chi_doc:1,trang_thai:[],hom_nay:'2026-12-28',khach:{},buoc:[]};
 };
 run('rawCall=function(m,a){return window.reply(m,a);};S.roles=[];TC_QUYEN={user:S.user,ma:{},trang_thai:"xong",hieu_luc:1};');
 const cases={BSI:['scrDonSiWeb()','scrDonSiWebCt()'],BSIKH:['scrKhachSiWeb()','scrGiaSi()'],HDG:['scrHopDongHub()','scrHopDong()','scrHdView("HD-THU")','scrHdPhieu("PT-THU")','scrBaoGia()','scrBgXem("BG-THU")','scrMauBg()','scrThuVien()','scrTvSua("TV-THU")','scrBgCaiDat()'],DSCK:['scrDoiSoatCk()'],DSCOD:['scrVdCod()'],PHIAPP:['scrVdPhiApp()','paChiTiet("2026-12")'],CBTT:['scrCanhBaoTT()'],PHHUY:['scrPhieuHoanHuy()']};
 for(const [cell,fns] of Object.entries(cases))for(const fn of fns){calls=[];await run(fn);assert(!calls.length,cell+': '+fn);assert(tl.querySelector('[data-qvhome]'),fn);}
 async function open(cell,fn){run('TC_QUYEN.ma={'+cell+':true};');calls=[];await run(fn);assert(calls.length,cell);assert(!tl.querySelector('[data-qvhome]'),cell);}
 await open('BSI','scrDonSiWeb()');run('bsiMo="SO-THU"');await open('BSI','scrDonSiWebCt()');assert(!tl.querySelector('[data-bsigiao]'));
 await open('BSIKH','scrKhachSiWeb()');assert(!tl.getElementById('bsiThemQuan'));run('bsiKhMo="KH-THU"');await open('BSIKH','scrGiaSi()');assert(!tl.getElementById('bsiThemMon'));
 await open('HDG','scrHopDongHub()');await open('HDG','scrHopDong()');await open('HDG','scrHdView("HD-THU")');assert(tl.getElementById('hdGan').disabled);assert(!tl.getElementById('hdThuTien'));await open('HDG','scrHdPhieu("PT-THU")');assert(!tl.getElementById('hdPhMail'));
 await open('HDG','scrBaoGia()');await open('HDG','scrMauBg()');await open('HDG','scrBgCaiDat()');assert(!tl.getElementById('cdLuu'));
 await open('DSCK','scrDoiSoatCk()');assert(!tl.getElementById('vgbBody').textContent.includes('Dò tiền'));calls=[];tl.querySelector('[data-dsckmo]').onclick();assert(!calls.length,'chỉ xem không mở dò tiền');
 await open('DSCOD','scrVdCod()');assert(!tl.querySelector('[data-cod]'));
 await open('PHIAPP','scrVdPhiApp()');await open('CBTT','scrCanhBaoTT()');await open('PHHUY','scrPhieuHoanHuy()');assert(!tl.querySelector('[data-phb="lap"]'));

 // Codex #1228: liên hệ và tệp đã che ở máy chủ thì màn nói rõ đang ẩn, không vẽ link gọi, link mở tệp, nút tải.
 const AN='Đang ẩn. Chỉ Bán hàng và Kế toán xem được.',TEP='Tệp đang ẩn vì có thông tin liên hệ của khách. Chỉ Bán hàng và Kế toán mở được.',cu=g.reply;
 g.reply=async(m,a)=>{
  if(m.endsWith('.ds_dang_ky')){calls.push([m,a]);return {rows:[{name:'DK-THU',ten:'Quán thử',ten_khach:'Quán thử',sdt:AN,luc:'2026-12-28 10:00:00',trang_thai:'Chờ duyệt'}],dem:{}};}
  if(m.endsWith('.bang_gia')){calls.push([m,a]);return {khach:{name:'KH-THU',customer_name:'Quán thử',vgb_si_gpkd:TEP,vgb_si_sdt:AN,nguoi:[]},gia:[],goi_y:[],ds_bang:[],hd:[{name:'HD-GIA',tep:TEP}],ngung:[],san_mon:{}};}
  if(m.endsWith('.chi_tiet')&&m.includes('.hop_dong.')){calls.push([m,a]);return {hop_dong:{name:'HD-THU',trang_thai:'Đã ký',bao_gia:'BG-THU',phu_luc_scan:TEP,tep_hop_dong_chot:TEP},hoa_don:[],chi_doc:1};}
  if(m.endsWith('.ds_phieu')&&m.includes('.don_huy.')){const k=await cu(m,a);k.dong=[{name:'PH-THU',trang_thai:'Da chi',chi_doc:1,co_unc:1,so_unc:2,unc:[],bang_chung:[]}];return k;}
  return cu(m,a);
 };
 const than=()=>tl.getElementById('vgbBody');
 const sachLink=ten=>{for(const el of than().querySelectorAll('a'))assert(!/^tel:|ẩn|%E1%BA%A9n/.test(el.getAttribute('href')||''),ten+': '+el.outerHTML);};
 await open('BSIKH','scrKhachSiWeb()');sachLink('khách sỉ');
 await open('BSIKH','scrGiaSi()');sachLink('bảng giá');assert(than().textContent.includes(TEP),'giấy phép báo đang ẩn');assert(tl.querySelector('[data-bsigpkd]').disabled);
 await open('HDG','scrHdView("HD-THU")');sachLink('hợp đồng');assert(than().textContent.includes(TEP),'bản ký báo đang ẩn');
 assert(!tl.getElementById('hdTaiChot'),'không có nút tải bản đã chốt');
 await open('PHHUY','scrPhieuHoanHuy()');assert(than().textContent.includes('2 chứng từ chi'));
 run('phMoRong["PH-THU"]=1');await open('PHHUY','scrPhieuHoanHuy()');assert(than().textContent.includes('Đang ẩn vì có số tài khoản của khách'));
 console.log('B2b2: tám ô chạy app thật, chặn trước gọi API và giữ nút thao tác theo vai cũ');
})().catch(e=>{console.error(e);process.exit(1);});
