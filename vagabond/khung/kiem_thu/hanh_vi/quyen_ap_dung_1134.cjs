'use strict';
const assert=require('assert');
const {run,g,tl}=require('./phan_quyen_a_1113.cjs');
const {tao}=require('../../../../cong_cu/ui_b/du_lieu_quyen_bo_phan_1128.cjs');
let data=tao(60).du_lieu,calls=[],err=false,wait=null;
let status={duoc_ap_dung:true,ban:'',so_muc:12};
const preview={phien_ban:1,the_he:0,ma_xem:'hash',so_muc:12,ten_muc:{CRMCD:'Chiến dịch'},nguoi:Array.from({length:60},(_,i)=>({ten:'Người thử '+i,them:i%2?['CRMCD']:[],bot:i%3?['CRMCD']:[],chua_them:[],chua_bot:[]}))};
g.reply=async(m,a)=>{calls.push({m,a});if(m.endsWith('.trang_thai'))return status;if(m==='vagabond.quyen_hieu_luc.xem_truoc')return wait||preview;if(m.endsWith('.lich_su'))return [{name:'cu',loai:'Áp dụng',ten_nguoi:'Người duyệt thử',luc:'2026-12-27'}];if(m.endsWith('.ap_dung')){if(err)throw Error(typeof err==='string'?err:'Mất mạng thử');return {};}return (data[m]||{}).message||{};};
run('rawCall=function(m,a){return window.reply(m,a);}; S.roles=["System Manager"]; S.stack=[]; xacNhan=async function(){return true;}; var testK=0; qhKhoa=function(){return "khoa-thu-"+(++testK);};');
const flush=async()=>{for(let i=0;i<150;i++)await Promise.resolve();};
const el=s=>{const x=tl.querySelector(s);assert(x,s);return x;};
async function main(){
 await run('scrQbDeXuat()');await flush();assert(el('#qhTrang').textContent.includes('Chưa áp dụng cho ai'));
 el('[data-qhap]').click();await flush();assert(el('#qhXem').textContent.includes('Chiến dịch'));assert(el('#qhTim'));assert(el('[data-qhthem]'));
 err=true;el('[data-qhghi]').click();await flush();assert(el('#qhLoi').textContent.includes('Mất mạng'));
 el('[data-qhghi]').click();await flush();let writes=calls.filter(x=>x.m.endsWith('.ap_dung'));assert.equal(writes.length,2);assert.equal(writes[0].a.khoa_bam,writes[1].a.khoa_bam);
 err=false;el('[data-qhghi]').click();await flush();assert(!tl.querySelector('#qhXem'));
 status={duoc_ap_dung:false,ban:'old',so_muc:12,de_xuat_da_doi:true,chua_co_trong_ban:2};await run('qhTai()');await flush();assert(!tl.querySelector('[data-qhap]'));assert(el('#qhTrang').textContent.includes('2 người mới'));

 status.duoc_ap_dung=true;await run('qhTai()');await flush();
 preview.nguoi=[];await run('qhMo("Áp dụng")');await flush();assert(el('[data-qhghi]').textContent.includes('không ai đổi quyền'));
 err='Phiên bản đã đổi. Xem lại trước khi áp dụng.';const n=calls.filter(x=>x.m.endsWith('.ap_dung')).length;
 el('[data-qhghi]').click();await flush();assert(el('#qhXem').textContent.includes('Bảng vừa có thay đổi'));assert.equal(calls.filter(x=>x.m.endsWith('.ap_dung')).length,n+1);
 await run('qhLichSu()');await flush();assert(el('[data-qhquay]'));assert(el('[data-qhtat]'));
 el('[data-qhtat]').click();await flush();assert(el('#qhLyDo'));assert(el('#qhXem').textContent.includes('Máy vẫn không tự cấp lại'));
 let done;wait=new Promise(r=>done=r);let pending=run('qhMo("Áp dụng")');await flush();run('frame("Màn khác","<p>Giữ màn này</p>")');done(preview);await pending;await flush();assert(el('#vgbBody').textContent.includes('Giữ màn này'));assert(el('#qhXem').textContent.includes('Đang xem lại'));
 console.log('11 nhóm hành vi áp dụng đạt');
}
main().catch(e=>{console.error(e);process.exit(1);});
