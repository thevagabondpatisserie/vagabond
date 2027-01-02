'use strict';
const assert=require('assert');
const {run,g,tl}=require('./phan_quyen_a_1113.cjs');
(async()=>{
 let calls=[];
 run('rawCall=function(m,a){return window.reply(m,a);};S.roles=[];TC_QUYEN={user:S.user,ma:{},trang_thai:"xong",hieu_luc:1};');
 const grant=cell=>{g.cell=cell;run('TC_QUYEN.ma={};TC_QUYEN.ma[window.cell]=true;TC_QUYEN.hieu_luc++;');calls=[];};
 const blocked=async code=>{run('TC_QUYEN.ma={};');calls=[];await run(code);assert(!calls.length,code);assert(tl.querySelector('[data-qvhome]'),code);};
 const absent=sels=>sels.forEach(s=>assert(!tl.querySelector(s),s));
 grant('DUCHI');
 g.reply=async(m,a)=>{calls.push(m);if(m.endsWith('.lich'))return {chua_gom_nhap_tay:1,quyen:{sua:0},ngay:[],muc:[],lich:[],so_du:{an:1},du_kien_ve:{}};if(m.endsWith('.ds'))return {dot:[{name:'DOT-THU',ngay_dot:'2026-12-20',tong_tra:100}],quyen:{sua:0}};return {ma:'DOT-THU',ngay_dot:'2026-12-20',trang_thai:'Nhap',dong:[{hoa_don:'PI-THU',ncc:'NCC-THU',co_the_tra:100,so_tra:60,gia_han:40}],quyen:{sua:0,fin:0,gd:0}};};
 await run('scrDuChi()');assert(calls.includes('vagabond.lich_du_chi.lich'));assert(tl.getElementById('vgbBody').innerHTML.includes('Chưa gồm khoản nhập tay'));
 absent(['#dcnSoan','#ldcThem']);run('DCN.ma="DOT-THU";');await run('scrDuChiXem()');absent(['[data-dcntra]','#dcnGui','#dcnChot']);
 await blocked('scrDuChi()');await blocked('scrDuChiXem()');
 grant('APPTT');
 g.reply=async(m,a)=>{calls.push(m);if(m.includes('.danh_sach'))return {rows:[{name:'APP-THU',ma:'APP-THU',tong_tien:100,loai:'NCC',trang_thai:'Nhap'}],quyen:{lap:0,fin:0,gd:0}};return {ho_so:{ma:'APP-THU',loai:'NCC',trang_thai:'Nhap',tong_tien:100},dong:[{noi_dung:'Khoản thử',so_tien:100,tep_dong:[],po:[],pnk:[],scan:[]}],quyen:{lap:0,fin:0,gd:0},tep_dinh_kem:[]};};
 await run("scrHoSoTT('apptt')");assert(calls.includes('vagabond.ho_so_tt.danh_sach_apptt'));absent(['#hsSepay','#hsLoChi','#hsCapQuy']);
 // Đi qua cửa Kế toán thật sau khi đã đứng ở Chờ chi; lùi vẫn giữ APPTT.
 const nghi=async()=>{for(let i=0;i<50;i++)await Promise.resolve();};
 run('hsCuaDoc="";S.stack=[scrHome];');
 await run('vgbGo("APPTT")');await nghi();
 assert.equal(run('hsCuaDoc'),'apptt');
 const dong=tl.querySelector('[data-hs]');
 assert(dong, 'danh sách phải có dòng để mở chi tiết');
 tl.getElementById("vgbBody").dispatchEvent({type:"click",target:dong});await nghi();
 assert(calls.includes('vagabond.ho_so_tt.chi_tiet_apptt'));
 calls=[];run('back()');await nghi();
 assert(calls.includes('vagabond.ho_so_tt.danh_sach_apptt'));
 assert(!calls.includes('vagabond.ho_so_tt.danh_sach'));
 await run("scrHoSoTTView('APP-THU','apptt')");assert(calls.includes('vagabond.ho_so_tt.chi_tiet_apptt'));
 absent(['[data-hsv="noidungck"]','[data-hsv="chontk"]','[data-hsv="suatk"]','[data-hsv="duyet"]','[data-hsv="gui"]','[data-hsv="canung"]']);
 await blocked("scrHoSoTT('apptt')");await blocked("scrHoSoTTView('APP-THU','apptt')");
 // Màn khác gọi chi tiết cũ, kể cả vừa mở APPTT rồi bị thu ô.
 calls=[];await run("scrHoSoTTView('APP-THU')");assert(calls.includes('vagabond.ho_so_tt.chi_tiet'));assert(!calls.includes('vagabond.ho_so_tt.chi_tiet_apptt'));
 grant('APPTT');
 g.reply=async(m,a)=>{calls.push(m);if(m.endsWith('.chi_tiet_apptt'))return {ho_so:{la_phieu_chi:1,chi_doc:1,ma:'PE-THU',loai:'Tra truoc',trang_thai:'Nhap',nhan:'Nháp',tong_tien:100,don_mua:['PO-THU'],chuoi:[]},dong:[],quyen:{}};return {name:'PE-THU',docstatus:0,payment_type:'Pay',party_type:'Supplier',party:'NCC-THU',paid_amount:100,chi_doc:1,references:[],tep:[]};};
 await run("scrPayView('PE-THU','apptt')");assert(calls.includes('vagabond.ho_so_tt.phieu_tra_truoc_apptt'));assert(!calls.some(x=>x.startsWith('frappe.client')));assert(calls.includes('vagabond.ho_so_tt.chi_tiet_apptt'));absent(['#pvPrint','[data-act]','[data-hsv]','#pvLuuCT']);
 // Dòng trả trước từ danh sách phải mở phiếu chi, không đi thẳng hồ sơ APP.
 g.reply=async(m,a)=>{calls.push(m);if(m.includes('.danh_sach'))return {rows:[{name:'PE-THU',tong_tien:100,loai:'Tra truoc',la_phieu_chi:1,trang_thai:'Nhap'}],quyen:{}};
   if(m.endsWith('.phieu_tra_truoc_apptt'))return {name:'PE-THU',docstatus:0,payment_type:'Pay',party_type:'Supplier',party:'NCC-THU',paid_amount:100,chi_doc:1,references:[],tep:[]};
   if(m.endsWith('.chi_tiet_apptt'))return {ho_so:{la_phieu_chi:1,chi_doc:1,ma:'PE-THU',loai:'Tra truoc',trang_thai:'Nhap',nhan:'Nháp',tong_tien:100,don_mua:['PO-THU'],chuoi:[]},dong:[],quyen:{}};
   throw Error('Gọi sai cửa '+m);};
 calls=[];await run("scrHoSoTT('apptt')");
 const traTruoc=tl.querySelector('[data-hspc="1"]');assert(traTruoc);
 tl.getElementById('vgbBody').dispatchEvent({type:'click',target:traTruoc});await nghi();
 assert(calls.includes('vagabond.ho_so_tt.phieu_tra_truoc_apptt'));
 // v1187: cùng một màn với hồ sơ, máy chủ trả bản chỉ xem.
 assert(calls.includes('vagabond.ho_so_tt.chi_tiet_apptt'));absent(['[data-hsv]','#pvPrint']);
 g.reply=async(m,a)=>{calls.push(m);if(m.endsWith('.phieu_tra_truoc_apptt')){let e=Error('Không tìm thấy');e.exc_type='DoesNotExistError';throw e;}
   if(m.endsWith('.chi_tiet_apptt'))return {ho_so:{ma:'APP-THU',loai:'NCC',trang_thai:'Nhap',tong_tien:100},dong:[],quyen:{}};
   throw Error('Gọi sai cửa '+m);};
 calls=[];await run("scrPayView('APP-THU','apptt')");
 assert.deepEqual(calls,['vagabond.ho_so_tt.phieu_tra_truoc_apptt','vagabond.ho_so_tt.chi_tiet_apptt']);
 await blocked("scrPayView('PE-THU','apptt')");
 grant('DSTTNB');
 g.reply=async(m,a)=>{calls.push(m);if(m.includes('.ds_man'))return {ds:[{name:'DNC-THU',tien:100,trang_thai:'Nhap'}],chi_doc:1,dem:{},duoc_duyet:0};return {name:'DNC-THU',tien:100,trang_thai:'Nhap',chi_doc:1,cac_khoan:[],tep:[],trung_anh:[],gui_duoc:0,khop_duoc:0,huy_duoc:0,duoc_duyet_buoc_nay:0};};
 await run('scrTTNB()');absent(['#ttnbMoi','#ttnbUng','#ttnbSoat']);assert(calls.includes('vagabond.de_nghi_chi.ds_man_dsttnb'));await run("ttnbCt('DNC-THU',true)");assert(calls.includes('vagabond.de_nghi_chi.chi_tiet_dsttnb'));absent(['#ttnbGui','#ttnbDuyet','#ttnbHuy','#ttnbKsAuto','#ttnbKsTay','#ttnbChep']);
 await blocked('scrTTNB()');await blocked("ttnbCt('DNC-THU',true)");calls=[];await run("ttnbCt('DNC-THU')");assert(calls.includes('vagabond.de_nghi_chi.chi_tiet'));
 grant('HDMUA');
 g.reply=async(m,a)=>{calls.push(m);return {hd:[{name:'PI-THU',grand_total:100,chi_doc:1,docstatus:0,custom_minvoice_id:'MI-THU',vgb_chu_ky_cqt:'Chưa có XML'}],tong:100,nhom:[],hop_thu:{quyen:0},dem:{}};};
 await run('scrHdMua()');assert(calls.includes('vagabond.ke_toan.ds_hoa_don_mua'));absent(['[data-hdxml]','#hdDocNgay','#hdQuetLai']);await blocked('scrHdMua()');
 grant('DCM');
 g.reply=async(m,a)=>{calls.push(m);if(m.endsWith('.danh_sach'))return {hd:[{name:'PI-THU',grand_total:100}],dem:{},lam_duoc:0,ghi_so_duoc:0};if(m.endsWith('.xem'))return {hd:{name:'PI-THU',total:100,docstatus:0},goi_y:[{name:'PR-THU',tien:100,dong:[]}],may_chon:['PR-THU'],lam_duoc:0,ghi_so_duoc:0};return {dong:[],tien_hd:100,tien_pnk:100,khop:1,vuot_lech_gia_duoc:0};};
 await run('scrDoiChieuMua()');run('dcmPhieu=[];');await run("scrDcmXem('PI-THU')");await new Promise(r=>setImmediate(r));assert(calls.includes('vagabond.doi_chieu_mua.so_sanh'));absent(['#dcmNoi','#dcmGhiSo','#dcmBoNoi']);
 await blocked('scrDoiChieuMua()');await blocked("scrDcmXem('PI-THU')");
 console.log('Năm ô chi mua: chỉ đọc, thu ô, trả trước và cửa dùng chung đạt');
})().catch(e=>{console.error(e);process.exit(1);});
