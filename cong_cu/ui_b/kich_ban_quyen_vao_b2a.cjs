/* node cong_cu/ui_b/chup.cjs --kich-ban cong_cu/ui_b/kich_ban_quyen_vao_b2a.cjs --khung 390x844 --che-do bat --ra /tmp/anh-b2a
 * Mọi API đều giả. Cảnh từ chối trả HTTP 403 thật để qua srvErr và api.
 */
'use strict';
const boot = {message:{vai:[],o_trang_chu:{hieu_luc:1,ma:['ACC','CRMCD']}}};
async function mo(t, chan) {
  if (chan) await t.route('**/api/method/vagabond.crm.ds_chien_dich', route => route.fulfill({
    status:403,contentType:'application/json',body:JSON.stringify({exc_type:'PermissionError',
      _server_messages:JSON.stringify([JSON.stringify({message:'Bạn chưa được vào mục này.'})])})
  }));
  await t.fill('#vgbTim', 'Chiến dịch');
  await t.waitForSelector('#vgbKQ .hub');
  await t.locator('#vgbKQ .hub').filter({hasText:'Chiến dịch'}).first().click();
  await t.waitForFunction(() => {
    const b = document.getElementById('vgbBody');
    return b && (b.querySelector('[data-crmcdmo],[data-qvhome]') || b.innerText.includes('Chưa có chiến dịch nào.'));
  });
}
const scenes = [0,1,60].map(n => ({ten:'b2a-chi-doc-'+n,cho:'.gwrap',du_lieu:{
  'vagabond.nhan_su.khoi_dong':boot,
  'vagabond.crm.ds_chien_dich':{message:{ds:Array.from({length:n},(_,i)=>({
    name:'B2A-'+i,ten:'Chiến dịch thử '+(i+1),trang_thai:'Nháp',buoc:0
  })),dem:{tat_ca:n},duoc_lap:0}}
},mo:t=>mo(t,false),kiem:async t=>t.evaluate(()=>{
  const r=[];
  if(document.documentElement.scrollWidth>innerWidth+1)r.push('Tràn ngang');
  if(document.querySelector('[data-crmcdnew]'))r.push('Người chỉ đọc thấy nút lập');
  return r;
})}));
scenes.push({...scenes[0],ten:'b2a-bi-chan',mo:t=>mo(t,true),kiem:async t=>t.evaluate(()=>
  document.body.innerText.includes('Bạn chưa được vào mục này.') && document.querySelector('[data-qvhome]')
    ? [] : ['Thiếu lời báo hoặc nút về nhà'])});
module.exports=scenes;
