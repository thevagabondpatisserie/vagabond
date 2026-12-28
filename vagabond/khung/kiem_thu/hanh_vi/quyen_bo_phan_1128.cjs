'use strict';
const assert=require('assert');
// Nạp toàn app và DOM cùng bộ đã kiểm PR A. Không thay frame, sheet hoặc màn nghiệp vụ.
const {run,g,tl}=require('./phan_quyen_a_1113.cjs');
const {tao}=require('../../../../cong_cu/ui_b/du_lieu_quyen_bo_phan_1128.cjs');
const dom=require('./dom_gia.js');
dom.ElementGia.prototype.scrollIntoView=function(){};
const P=dom.ElementGia.prototype;
const create=tl.createElement.bind(tl);
tl.createElement=t=>{const e=create(t);if(t==='template')Object.defineProperty(e,'content',{get:()=>e});return e;};
for(const [k,d] of [['previousSibling',-1],['nextSibling',1]])Object.defineProperty(P,k,{configurable:true,get(){return this.parentNode?.children[this.parentNode.children.indexOf(this)+d]||null;}});
Object.defineProperty(P,'defaultValue',{configurable:true,get(){return this.getAttribute('value')||'';},set(v){this.setAttribute('value',v);}});
let dl,calls=[],fail='',wait=null;
g.reply=async(m,a)=>{calls.push({m,a});if(m===fail)throw Error('Lỗi thử có chủ ý');if(wait&&m===wait.m)return wait.promise;return JSON.parse(JSON.stringify((dl.du_lieu[m]||{}).message||{}));};
run('rawCall=function(m,a){return window.reply(m,a);}; S.roles=["System Manager","Giám đốc"]; S.user="quanly@example.invalid"; S.stack=[];');
const flush=async()=>{for(let i=0;i<100;i++)await Promise.resolve();};
const el=s=>{const e=tl.querySelector(s);assert(e,'không thấy '+s);return e;};
async function click(s){el(s).click();await flush();}
function text(){return tl.getElementById('vgbBody').textContent;}
async function main(){
 let so=0;
 for(const n of [0,1,60]){
  dl=tao(n); await run('scrNsCdGom()');await flush();assert(!tl.getElementById('qbCaiDat'));
  await click('[data-nsgmo="quyen:0"]');assert(el('#qbCaiDat'));assert(!text().includes('cửa máy chủ'));
  assert.strictEqual(tl.querySelectorAll('[data-qbdong]').length,Math.min(20,Math.floor(n/3)*2));
  assert.strictEqual(el('[data-qbloc="doi"]').getAttribute('aria-pressed'),'true');assert(el('[data-qbloc="doi"]').textContent.includes('Có thay đổi '+Math.floor(n/3)*2));
  await click('[data-qbloc="tat"]');assert.strictEqual(tl.querySelectorAll('[data-qbdong]').length,Math.min(n,20));
  if(n===60){await click('[data-qbthemdong]');assert.strictEqual(tl.querySelectorAll('[data-qbdong]').length,40);
   await click('[data-qbloc="them"]');assert.strictEqual(tl.querySelectorAll('[data-qbdong]').length,20);
   let inp=el('#qbTimNguoi');inp.focus();inp.value='02';tl.dispatchEvent(dom.suKien('input',{},inp));inp.dispatchEvent(dom.suKien('input',{},inp));await flush();assert.strictEqual(tl.querySelectorAll('[data-qbdong]').length,1);assert(el('#qbTimNguoi')===inp);
   await click('[data-qbdong="0"]');assert(text().includes('Bán tại quầy'));}
  assert(!text().includes('Thêm 0')&&!text().includes('Bớt 0'));
  so++;
 }
 dl=tao(1);dl.du_lieu['vagabond.quyen_bo_phan.soan_de_xuat'].message.thong_bao='1 nhóm cần người khác xem';dl.cau.da_soan=0;await run('scrQbDeXuat()');await flush();assert(el('[data-qbsoan]'));await click('[data-qbsoan]');assert(calls.some(x=>x.m.endsWith('.soan_de_xuat')&&x.a.ban===1));assert(text().includes('1 nhóm cần người khác xem'));so++;
 dl=tao(1);await run('scrQbDeXuat()');await flush();await click('[data-qbsoanlai]');assert(el('#qbSoanGiu').getAttribute('checked')!==null);await click('[data-qbxacnhan]');assert(calls.filter(x=>x.m.endsWith('.soan_de_xuat')).at(-1).a.tu_dau===0);so++;
 await click('[data-qbsoanlai]');el('#qbSoanMoi').checked=true;await click('[data-qbxacnhan]');assert(calls.filter(x=>x.m.endsWith('.soan_de_xuat')).at(-1).a.tu_dau===1);so++;
 fail='vagabond.quyen_bo_phan.xem_truoc';await run('scrQbDeXuat()');await flush();assert(text().includes('Lỗi thử'));fail='';await click('[data-qbthu]');so++;
 // Cả hai chiều phải đếm ở cả hai chip, cùng hiển thị hai số.
 dl.nguoi[0].them=['POS','KIT'];dl.nguoi[0].bot=['CRMCD','BRIEF','TCTQ'];await run('scrQbDeXuat()');await flush();assert(text().includes('Thêm 2, bớt 3'));assert(el('[data-qbloc="them"]').textContent.includes('1'));assert(el('[data-qbloc="bot"]').textContent.includes('1'));so++;
 // Đi nguyên đường Cài đặt nhân sự tới chi tiết bộ phận.
 await run('scrNsCdGom()');await flush();await click('[data-nsgmo="bp:0"]');await click('[data-cdcbp="Bếp thử"]');await click('[data-qbmo="BH"]');
 let checkbox=el('[data-qbo="POS"]');checkbox.checked=true;checkbox.dispatchEvent(dom.suKien('change',{},checkbox));await flush();
 const khung=el('#vgbBody').textContent;assert(khung.indexOf('Tên bộ phận')<khung.indexOf('Phân hệ được vào'));assert(khung.indexOf('NGƯỜI THUỘC BỘ PHẬN')<khung.indexOf('Phân hệ được vào'));
 assert(el('[data-qbbpluu]').className.includes('gh'));
 await click('[data-qbcap="ql_bo_phan"]');assert.strictEqual(run('QB.bp.cap'),'nhan_vien');assert(tl.body.textContent.includes('Phần phân hệ được vào chưa lưu'));
 const before=calls.length;await click('[data-cdcbpluu]');assert(!calls.slice(before).some(x=>x.m.endsWith('.luu')||x.m.endsWith('.cai_dat_luu')));assert(run('QB.bp.sua'));
 run('cdcBpVe()');await flush();assert(run('QB.bp.dong.some(x=>x.ma_o==="POS")'));so++;
 await click('[data-qbbpluu]');
 let req=calls.filter(x=>x.m.endsWith('.luu_bo_phan')).at(-1);assert.deepStrictEqual(JSON.parse(req.a.cac_o).sort(),['KIT','POS']);assert.strictEqual(req.a.ban,1);so++;
 // Chạm nhóm chỉ đổi nhóm đó; ô con nằm trong nhãn riêng, không nằm trong nhãn nhóm.
 await click('[data-qbmo="SX"]');
 let ph=el('[data-qbph="SX"]'), con=el('[data-qbo="KIT"]');assert(ph.closest('label')!==con.closest('label'));assert(!ph.closest('label').contains(con));
 ph.checked=false;ph.dispatchEvent(dom.suKien('change',{},ph));await flush();assert(!run('QB.bp.dong.some(x=>x.ma_o==="KIT")'));assert(run('QB.bp.dong.some(x=>x.ma_o==="POS")'));
 con=el('[data-qbo="KIT"]');con.checked=true;con.dispatchEvent(dom.suKien('change',{},con));await flush();assert(run('QB.bp.dong.some(x=>x.ma_o==="KIT")'));await click('[data-qbbpluu]');so++;
 fail='vagabond.quyen_bo_phan.luu_bo_phan';await click('[data-qbbpluu]');assert(el('#qbBpLoi').textContent.includes('Thử lại'));fail='';el('#qbBpLoi').querySelector('[data-qbthu]').click();await flush();so++;
 await run('scrNv()');const search=el('#nv_tim');await click('[data-nvdong="0"]');tl.querySelectorAll('.shi').find(x=>x.textContent.includes('Bộ phận kiêm nhiệm')).click();await flush();assert(el('#nv_tim')===search);assert(el('#qbNhanVien').closest('.sh'));assert(!el('#qbNhanVien').textContent.includes('Đóng chi tiết quyền'));assert(!el('#qbNhanVien').textContent.includes('Nhân viên thử 01')); 
 await click('[data-qbnvthem]');tl.querySelectorAll('.shi').find(x=>x.textContent.includes('Quầy thử')).click();await flush();await click('[data-qbnvcap="0"]');tl.querySelectorAll('.shi').find(x=>x.textContent.includes('Quản lý điểm bán')).click();await flush();await click('[data-qbnvluu]');req=calls.filter(x=>x.m.endsWith('.luu_nguoi')).at(-1);assert.deepStrictEqual(JSON.parse(req.a.kiem_nhiem),[{bo_phan:'Quầy thử',cap:'ql_diem'}]);so++;
 dl.p.bao_ve=true;dl.p.sua_duoc=false;await run('qbNvMo(nvKq.dong[0])');await flush();assert(el('[data-qbnvluu]').getAttribute('disabled')!==null);assert(el('#qbNhanVien').textContent.includes('Người này giữ nguyên quyền hiện nay, không đổi theo bảng'));so++;
 el('#qbNhanVien').closest('.shb').querySelector('.x').click();await flush();assert(!tl.getElementById('qbNhanVien'));assert(el('#nv_tim')===search);so++;
 assert(calls.every(x=>!/(add_roles|remove_roles|frappe.client.save)/.test(x.m)));
 console.log(JSON.stringify({ok:true,ca:so}));
}
module.exports={main};
