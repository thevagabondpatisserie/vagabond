/* node cong_cu/ui_b/chup.cjs --kich-ban cong_cu/ui_b/kich_ban_quyen_ap_dung.cjs --che-do bat --khung 390x844 --ra /tmp/quyen-ap-dung */
'use strict';
const {tao}=require('./du_lieu_quyen_bo_phan_1128.cjs');
const soMuc=Number(require('child_process').execFileSync('python3',['-B','-c','from vagabond.quyen_vao_thuan import O_THU_DUOC; print(len(O_THU_DUOC))'],{encoding:'utf8'}).trim());
const cases=['chua-ap-dung','xem-lai','60-nguoi','khong-doi','da-sua-2-nguoi-moi','lich-su','tat','loi-ban','ap-chi-xem'];
module.exports=cases.map(ten=>{
 const du_lieu=tao(60).du_lieu;
 const state={duoc_ap_dung:ten!=='ap-chi-xem',ban:ten==='chua-ap-dung'?'':'BAN-THU',da_tung_bat:ten!=='chua-ap-dung',so_muc:soMuc,luc:'2026-12-28 08:00:00',de_xuat_da_doi:ten==='da-sua-2-nguoi-moi',chua_co_trong_ban:ten==='da-sua-2-nguoi-moi'?2:0,su_co:ten==='loi-ban'};
 const nguoi=Array.from({length:ten==='60-nguoi'?60:3},(_,i)=>({user:'thu'+i+'@example.invalid',ten:'Nhân viên thử '+(i+1),them:ten==='khong-doi'?[]:i%3!==1?['CRMCD']:[],bot:ten==='khong-doi'?[]:i%3!==0?['CRMNHOM']:[],chua_them:['tat','lich-su'].includes(ten)?[]:['KIT'],chua_bot:[]}));
 du_lieu['vagabond.quyen_hieu_luc.trang_thai']={message:state};
 du_lieu['vagabond.quyen_hieu_luc.xem_truoc']={message:{nguoi,phien_ban:1,the_he:1,ma_xem:'xem-thu',so_muc:soMuc,ten_muc:{CRMCD:'Chiến dịch',CRMNHOM:'Nhóm khách',KIT:'Bảng bếp hôm nay'}}};
 du_lieu['vagabond.quyen_hieu_luc.lich_su']={message:[{name:'BAN-CU',loai:'Áp dụng',ten_nguoi:'Người duyệt thử',luc:'2026-12-27 08:00:00'},{name:'TAT-THU',loai:'Tắt',ten_nguoi:'Người duyệt thử',luc:'2026-12-27 09:00:00'}]};
 return {ten:'quyen-'+ten,du_lieu,cho:'.gwrap',mo:async t=>{
  await t.fill('.vgbtim','cài đặt nhân sự');await t.waitForSelector('#vgbKQ .hub');await t.locator('#vgbKQ .hub').filter({hasText:'Cài đặt nhân sự'}).first().click();await t.click('[data-nsgmo="quyen:0"]');await t.waitForSelector('[data-qhls]');
  if(['xem-lai','60-nguoi','khong-doi'].includes(ten)){await t.click('[data-qhap]');await t.waitForSelector('[data-qhghi]');}
  if(['lich-su','tat'].includes(ten)){await t.click('[data-qhls]');await t.waitForSelector('[data-qhtat]');if(ten==='tat'){await t.click('[data-qhtat]');await t.waitForSelector('[data-qhghi]');}}
 },kiem:async t=>t.evaluate(()=>document.documentElement.scrollWidth>innerWidth+1?['Tràn ngang']:[])};
});
