/* v929, v1113: chạy nguyên app, dùng danh sách ô máy chủ tính từ vai thật. */
const assert=require('assert');
const {measure}=require('./phan_quyen_a_1113.cjs');
const {tinh}=require('./du_lieu_o_1113.cjs');
(async()=>{
 const context={quyen_nen:null,cham_cong:{},ho_so_nv:null,brief:0,ke_hoach_mkt:0,tim_si:0,danh_muc:{}};
 for(const [vai,co]of [[['Manufacturing User'],true],[['Quầy Bar'],true],[['VGB - Quản lý công thức'],true],[[],false]]){
  const r=await measure({vai,context,payload:{user:'thu@example.invalid',ma:tinh(vai,context).ma,danh_muc:{}}});
  assert.strictEqual(r.keys.includes('INGIAY'),co,JSON.stringify(vai));
 }
 console.log('In giấy cho bếp: 4 vai đạt');
})().catch(e=>{console.error(e);process.exitCode=1;});
