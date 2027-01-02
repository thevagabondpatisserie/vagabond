/* B1, API giả và nguyên app, không dùng site thật.
 * node cong_cu/ui_b/chup.cjs --kich-ban cong_cu/ui_b/kich_ban_quyen_bo_phan_1128.cjs --che-do bat --khung 390x844 --ra /tmp/anh-quyen-b1
 * 12 cảnh: ba màn x 0/1/60 người, màn con 60 người, sheet bị bớt và phân hệ mở. Chạy bên ngoài hộp cát, xem ảnh cùng báo cáo đo.
 */
'use strict';
const {tao}=require('./du_lieu_quyen_bo_phan_1128.cjs');
async function mo(t,tu,ten){
  await t.fill('.vgbtim',tu);await t.waitForSelector('#vgbKQ .hub');
  const ok=await t.evaluate(ten=>{const x=[...document.querySelectorAll('#vgbKQ .hub')].find(x=>x.innerText.includes(ten));if(x)x.click();return !!x;},ten);
  if(!ok)throw Error('Không thấy ô '+ten);
}
async function kiem(t){
 return await t.evaluate(()=>{
  const loi=[];if(document.documentElement.scrollWidth>innerWidth+1)loi.push('Trang bị tràn ngang');
  const host=document.querySelector('#qbCaiDat,#qbBoPhan,#qbNhanVien');
  if(host){
   for(const el of host.querySelectorAll('button,input[type=search],summary,label')){
    if(el.getClientRects().length&&el.getBoundingClientRect().height<43.5)loi.push('Đích bấm dưới 44px: '+el.textContent.trim().slice(0,40));
   }
   for(const el of host.querySelectorAll('button,p,span,strong,label,small,input,textarea')){
    if(el.getClientRects().length&&parseFloat(getComputedStyle(el).fontSize)<13)loi.push('Chữ dưới 13px');
   }
   // Đo vùng bấm thật: nhãn nhóm và nhãn ô con không giao nhau.
   for(const input of host.querySelectorAll('[data-qbph]')){
    const nhom=input.closest('label'), rect=nhom.getBoundingClientRect();
    const group=nhom.parentElement.parentElement;
    for(const child of group.querySelectorAll('[data-qbo]')){
     const r=child.closest('label').getBoundingClientRect();
     if(Math.min(rect.bottom,r.bottom)>Math.max(rect.top,r.top)&&Math.min(rect.right,r.right)>Math.max(rect.left,r.left))loi.push('Vùng bấm phân hệ chồng ô con');
     if(r.left<rect.left+30)loi.push('Ô con chưa thụt vào rõ');
    }
    if(rect.top>80&&rect.bottom<innerHeight-100){
     const hit=document.elementFromPoint(rect.left+rect.width/2,rect.top+rect.height/2);
     if(!nhom.contains(hit))loi.push('Nhãn phân hệ bị phần tử khác che');
    }
   }
   if(host.innerText.includes('CRMCD')||host.innerText.includes('System Manager'))loi.push('Lộ mã ô hoặc tên vai');
  }
  return [...new Set(loi)];
 });
}
const scenes=[];
for(const n of [0,1,60]){
 const x=tao(n);
 x.du_lieu['vagabond.cham_cong.ds_nguoi']={message:[]};
 x.du_lieu['vagabond.bo_phan_ns.ds'].message.nguoi=x.nv.map((r,i)=>({k:'E:'+r.nhan_vien,ma:r.nhan_vien,ten:r.ho_ten,bo_phan:'Bếp thử',ten_bo_phan:'Bếp thử',loai:'nv',chuc_danh:''}));
 scenes.push({ten:'b1-cai-dat-'+n,du_lieu:x.du_lieu,cho:'.gwrap',mo:async t=>{
  await mo(t,'cài đặt nhân sự','Cài đặt nhân sự');await t.click('[data-nsgtoi="quyen"]');await t.waitForSelector('[data-nsgmo="quyen:0"]');
 },kiem});
 scenes.push({ten:'b1-bo-phan-'+n,du_lieu:x.du_lieu,cho:'.gwrap',mo:async t=>{
  await mo(t,'cài đặt nhân sự','Cài đặt nhân sự');await t.click('[data-nsgmo="bp:0"]');await t.waitForSelector('[data-cdcbp]');await t.click('[data-cdcbp="Bếp thử"]');await t.waitForSelector('[data-qbbpluu]');await t.click('[data-qbmo="SX"]');
 },kiem});
 scenes.push({ten:'b1-nhan-vien-'+n,du_lieu:x.du_lieu,cho:'.gwrap',mo:async t=>{
  await mo(t,'nhân viên','Nhân viên');await t.waitForSelector('#nv_tim');
  if(n){await t.click('[data-nvdong="0"]');await t.locator('.shi').filter({hasText:'Bộ phận kiêm nhiệm và ngoại lệ'}).click();await t.waitForSelector('[data-qbnvluu]');await t.locator('#qbNhanVien').scrollIntoViewIfNeeded();}
 },kiem});
}
const extra=tao(60);extra.nguoi[1].bot=['KIT'];
scenes.push({ten:'b1-man-con-60',du_lieu:extra.du_lieu,cho:'.gwrap',mo:async t=>{
 await mo(t,'cài đặt nhân sự','Cài đặt nhân sự');await t.click('[data-nsgmo="quyen:0"]');await t.waitForSelector('#qbTimNguoi');
},kiem});
const bot=tao(1);bot.p.ngoai_le=[{ma_o:'POS',cach:'Bớt',ly_do:'Điều chỉnh phân công thử',ten_nguoi_cap:'Người phụ trách thử',luc_cap:'2026-12-28 08:00:00'}];
scenes.push({ten:'b1-sheet-bi-bot',du_lieu:bot.du_lieu,cho:'.gwrap',mo:async t=>{
 await mo(t,'nhân viên','Nhân viên');await t.click('[data-nvdong="0"]');await t.locator('.shi').filter({hasText:'Bộ phận kiêm nhiệm và ngoại lệ'}).click();await t.waitForSelector('[data-qbnvluu]');
},kiem});
scenes.push({...scenes.find(x=>x.ten==='b1-bo-phan-60'),ten:'b1-bo-phan-mo-phan-he'});
module.exports=scenes;
