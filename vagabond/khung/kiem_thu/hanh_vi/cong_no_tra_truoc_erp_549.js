/* v549: hóa đơn trả TRƯỚC KHI LÊN ERP (ca Printeco 04/04/2026). Chạy màn thật
   Công nợ phải trả với API giả, bấm đúng nút "Cấn trừ công nợ" như anh Việt.
   Bản v548 rơi về hộp hướng dẫn khi không có phiếu chi nào trên ERP; ca 2 chốt
   lại đường đó. Không ghi tiền thật. */
'use strict';
const fs=require('fs'),path=require('path'),vm=require('vm'),assert=require('assert');
const dom=require('./dom_gia');
const bep=path.resolve(__dirname,'../../../public/js/bep');
function doc(n){return fs.readFileSync(path.join(bep,n),'utf8');}
async function nghi(){for(let i=0;i<10;i++)await Promise.resolve();await new Promise(r=>setImmediate(r));}
async function moi(vai,{pe=[],cho=[],keToan=false,loiLap=false}={}){
 const document=dom.taiLieuGia(),root=document.createElement('div');root.id='vgb';document.body.appendChild(root);
 const calls=[],tin=[],xacNhan=[];
 const row={name:'ACC-PINV-2026-01226',bill_no:'74',supplier:'NCC',supplier_name:'PRINTECO',ma_ncc:'NC000277',ngay:'2026-04-04',con_no:212090400,account_currency:'VND',currency:'VND',company:'CTY',credit_to:'331',trang_thai:'Còn nợ',tre_ngay:180,cho_duyet:cho};
 let soLan=0;
 const g={frappe:{session:{user:'test'}},document,console,Promise,JSON,Math,Number,String,Object,Array,Date,Error,RegExp,parseInt,parseFloat,setTimeout,clearTimeout,
  location:{href:'https://erp/bep',pathname:'/bep',hostname:'erp',search:'',hash:''},history:{pushState(){},replaceState(){},back(){}},requestAnimationFrame:f=>f(),
  h:s=>String(s==null?'':s).replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/"/g,'&quot;'),money:String,ngayNgan:String,
  toast(){},busy(){},baoTin:s=>tin.push(s),dSkin(){},errMsg:e=>e.message,
  posChipNut:(a,n)=>'<button '+a+'>'+n+'</button>',kmHangChip:s=>'<div>'+s+'</div>',
  tdkNap:(id,a)=>{g.files=a;},tdkDs:()=>g.files||[],tdkKhoi:()=>'<div></div>',tdkNoi(){},tdkVeLai(){},hsChonCanCoc(){},
  hasRole:r=>vai.indexOf(r)>=0,hsCoQuyenCanCoc:()=>vai.some(v=>['Accounts User','Accounts Manager','AP Kiểm soát (FIN)','System Manager'].indexOf(v)>=0),
  hsCocLan:null,hsThuLaiCanCoc(){},bcTaiVe(){},open(){},
  confirmSheet:async(t,m)=>{xacNhan.push(m);return true;},
  /* v552: hộp Duyệt ghi sổ là hộp chọn vế Có; mặc định chọn dòng đang tô. */
  hoiChon:async(t,m,ds,k)=>{g.hop={t,m,ds,k};return g.chonCo===undefined?(k||(ds[0]&&ds[0].k)):g.chonCo;},sinhMaLanNhan:()=>'LN-ma'+(++soLan),
  sheet:(t,ds,chon,cb)=>{g.choices=ds;g.pick=cb;},
  api:async(m,a)=>{calls.push({m,a});
   if(m.endsWith('khoan_da_tra'))return {ncc:'NCC',con_no:212090400,rows:pe};
   if(m.endsWith('xem_truoc_erp'))return {hoa_don:row.name,con_no:212090400,dang_cho:0,cho_duyet:[],ke_toan:keToan,tk_tam:'Temporary Opening - TV',tk_co:'11211 - Tiền gửi MB Bank 31561568'};
   if(m.endsWith('lap_truoc_erp')){if(loiLap)throw new Error('Mất mạng');return {je:'PKT-1',da_ghi_so:keToan};}
   if(m.endsWith('duyet_truoc_erp')||m.endsWith('bo_truoc_erp'))return {ok:1};
   return {cong_ty:'CTY',cac_cong_ty:['CTY'],cac_nhom:['Hàng'],ngay_doc:'2026-10-01',so_hd:1,so_ncc:1,tong_theo_tien:{VND:212090400},dem:{tat_ca:1,con_no:1,qua_han:1},con_nua:false,dong:[row],ke_toan:keToan,tk_co_chon:keToan?[{ma:'11211 - MB - TV',ten:'11211 - Tiền gửi MB Bank 31561568'},{ma:'Temporary Opening - TV',ten:'Temporary Opening'}]:[]};}
 };
 g.window=g;g.root=root;vm.createContext(g);
 vm.runInContext(doc('01-khung-app.js'),g);vm.runInContext(doc('15-khuon-danh-sach.js'),g);
 /* hasRole thật của khung đọc S.roles: đặt vai ở đó, không thay hàm. */
 vm.runInContext('S.roles='+JSON.stringify(vai),g);
 require('./nap_quyen_vao_that.cjs')(g);
 const src=doc('16-mua-hang.js');vm.runInContext(src.slice(src.indexOf('/* Công nợ NCC:'),src.indexOf('/* ---------------- Hoa don ban ra')),g);
 await g.scrNoPhaiTra();
 const m={g,root,document,calls,tin,xacNhan,row,
  async click(sel){const el=document.querySelector(sel)||root.querySelector(sel);assert(el,'thiếu '+sel);el.dispatchEvent(dom.suKien('click',{},el));await nghi();},
  goi:t=>calls.filter(c=>c.m.endsWith(t))};
 return m;
}
(async()=>{
 // Ca 1: Uyên (thu mua) bấm Cấn trừ công nợ: mở màn khai, bắt UNC, gửi nháp.
 const u=await moi(['Purchase User']);
 await u.click('[data-cntcan]');
 assert.equal(u.goi('xem_truoc_erp').length,1,'thu mua mở được màn khai, không rơi về hướng dẫn');
 assert.equal(u.tin.length,0,'không hiện hộp hướng dẫn');
 assert(u.document.getElementById('cntTeGui').textContent.includes('Gửi kế toán duyệt'));
 // v552: màn khai nói đúng vế Có mặc định MB Bank, không còn chữ tài khoản tạm.
 assert(u.root.innerHTML.includes('Có 11211 - Tiền gửi MB Bank 31561568.'),'màn khai nói vế Có MB Bank');
 assert(!/tài khoản tạm/.test(u.root.innerHTML),'không còn chữ tài khoản tạm trên màn khai');
 u.document.getElementById('cntTeNgay').value='2026-04-10';
 await u.click('#cntTeGui');
 assert.equal(u.goi('lap_truoc_erp').length,0,'thiếu UNC thì chưa gửi');
 assert(/UNC/.test(u.tin.at(-1)));
 u.g.files=['/private/files/unc-printeco.pdf'];
 u.document.getElementById('cntTeTien').value='300000000';await u.click('#cntTeGui');
 assert.equal(u.goi('lap_truoc_erp').length,0,'vượt dư thì chưa gửi');
 u.document.getElementById('cntTeTien').value='212090400';await u.click('#cntTeGui');
 const lap=u.goi('lap_truoc_erp');assert.equal(lap.length,1);
 assert.equal(lap[0].a.hoa_don,'ACC-PINV-2026-01226');assert.equal(lap[0].a.so_tien,212090400);
 assert.equal(lap[0].a.ngay_tra,'2026-04-10');assert.deepEqual(JSON.parse(lap[0].a.unc),['/private/files/unc-printeco.pdf']);
 assert(/^TE-/.test(lap[0].a.ma_lan),'có mã lần chống gửi hai lần');
 // v552 (chị Dung 02/10/2026): vế Có mặc định 11211 MB Bank thay tài khoản tạm.
 assert(/Có 11211 - Tiền gửi MB Bank/.test(u.xacNhan.at(-1)),'hộp xác nhận nói rõ vế Có MB Bank, không chuyển tiền');
 assert(/Không chuyển tiền/.test(u.xacNhan.at(-1)));

 // Ca 2 (đúng ca anh Việt): kế toán, hóa đơn KHÔNG có phiếu chi trên ERP.
 // v548 rơi về hướng dẫn; nay mở thẳng màn khai và ghi sổ luôn, không bắt UNC.
 const k=await moi(['System Manager'],{keToan:true});
 await k.click('[data-cntcan]');
 assert.equal(k.goi('khoan_da_tra').length,1);
 assert.equal(k.tin.length,0,'không còn hộp hướng dẫn khi không có phiếu chi');
 assert(k.document.getElementById('cntTeGui').textContent.includes('Ghi sổ cấn trừ'));
 k.document.getElementById('cntTeNgay').value='2026-04-10';await k.click('#cntTeGui');
 assert.equal(k.goi('lap_truoc_erp').length,1,'kế toán ghi được không cần UNC');

 // Ca 3: mất phản hồi rồi bấm lại: CÙNG mã lần, máy chủ nhận ra lần cũ.
 const r=await moi(['System Manager'],{keToan:true,loiLap:true});
 await r.click('[data-cntcan]');r.document.getElementById('cntTeNgay').value='2026-04-10';
 await r.click('#cntTeGui');await r.click('#cntTeGui');
 const hai=r.goi('lap_truoc_erp');assert.equal(hai.length,2);assert.equal(hai[0].a.ma_lan,hai[1].a.ma_lan,'bấm lại giữ mã lần');

 // Ca 4: kế toán có phiếu chi trên ERP vẫn thấy lối trả trước ERP trong danh sách.
 const p=await moi(['Accounts User'],{pe:[{name:'PE-1',con_coc:60,ngay:'2026-09-01',unc:[]}],keToan:true});
 await p.click('[data-cntcan]');
 assert(p.g.choices.some(x=>x.value==='__truoc_erp'),'có lối trả trước ERP');
 assert(p.g.choices.some(x=>x.value==='PE-1'),'vẫn giữ phiếu chi cũ');

 // Ca 5: dòng có nháp chờ duyệt: kế toán thấy Duyệt, thu mua chỉ thấy Rút lại.
 const c=await moi(['Accounts User'],{cho:[{je:'PKT-9',so_tien:1000,unc:['/private/files/unc-9.pdf'],nguoi_gui:'Uyên',luc_gui:'2026-10-01 15:00',ngay_tra:'2026-04-10',dien_giai:'MB 1234'}],keToan:true});
 assert(c.root.innerHTML.includes('Chờ kế toán duyệt'));
 // Codex #403 vòng 3: kế toán thấy bằng chứng trước khi duyệt.
 assert(c.root.innerHTML.includes('href="/private/files/unc-9.pdf"'),'có liên kết UNC');
 assert(c.root.innerHTML.includes('Uyên')&&c.root.innerHTML.includes('MB 1234'),'có người gửi, ghi chú');
 // Codex #403 vòng 4: ngày theo dd/mm/yyyy, không để ISO của máy chủ.
 assert(c.root.innerHTML.includes('Đã trả ngày 10/04/2026'),'ngày trả dd/mm/yyyy');
 assert(c.root.innerHTML.includes('lúc 01/10/2026 15:00'),'lúc gửi dd/mm/yyyy hh:mm');
 assert(!/2026-04-10|2026-10-01/.test(c.root.innerHTML),'không còn ngày ISO trên thẻ');
 // Vòng 4: ghi chú 300 ký tự và 3 UNC không được đẩy nút duyệt xuống: tóm tắt
 // đúng hai dòng cắt gọn, chỉ UNC đầu ở trên nút, phần đủ nằm dưới nút.
 const dai='x'.repeat(300);
 const l=await moi(['Accounts User'],{cho:[{je:'PKT-7',so_tien:1000,unc:['/f/a.pdf','/f/b.pdf','/f/c.pdf'],nguoi_gui:'Uyên',luc_gui:'2026-10-01 15:00:09.5',ngay_tra:'2026-04-10',dien_giai:dai}],keToan:true});
 const th=l.root.innerHTML,nut=th.indexOf('data-cntduyet="PKT-7"');
 assert(nut>0,'có nút duyệt');
 const truoc=th.slice(th.indexOf('Chờ kế toán duyệt'),nut);
 assert.equal((truoc.match(/text-overflow:ellipsis/g)||[]).length,2,'tóm tắt đúng hai dòng cắt gọn');
 assert(truoc.includes('href="/f/a.pdf"')&&!truoc.includes('href="/f/b.pdf"')&&!truoc.includes('href="/f/c.pdf"'),'trên nút chỉ UNC đầu');
 assert(truoc.includes('và 2 UNC khác'),'báo còn UNC khác');
 const sau=th.slice(nut);
 assert(sau.indexOf('<details')>0&&sau.includes('href="/f/b.pdf"')&&sau.includes('href="/f/c.pdf"')&&sau.includes(dai),'đủ ghi chú và UNC nằm dưới nút');
 const c0=await moi(['Accounts User'],{cho:[{je:'PKT-8',so_tien:1000,unc:[]}],keToan:true});
 assert(c0.root.innerHTML.includes('Chưa có UNC'),'không có UNC thì nói rõ');
 await c.click('[data-cntduyet="PKT-9"]');assert.equal(c.goi('duyet_truoc_erp')[0].a.je,'PKT-9');

 // v552: thẻ chờ duyệt cho kế toán thấy vế Có hiện tại và có nút Sửa định
 // khoản mở màn Bút toán của đúng bút toán đó; hộp duyệt nói đúng vế Có.
 const s5=await moi(['Accounts Manager'],{cho:[{je:'PKT-2026-00067',so_tien:37584000,unc:[],tk_co:'Temporary Opening',tk_co_ma:'Temporary Opening - TV'}],keToan:true});
 assert(s5.root.innerHTML.includes('Nợ 331 / Có <b>Temporary Opening</b>'),'thấy vế Có đang là tài khoản tạm');
 // Anh Việt 02/10 "nhiều nút quá": thẻ chỉ còn Duyệt và Từ chối, không còn nút Sửa định khoản.
 assert(!s5.root.querySelector('[data-cntsua]'),'không còn nút Sửa định khoản');
 assert.equal(s5.root.querySelectorAll('[data-cntduyet]').length+s5.root.querySelectorAll('[data-cntbo]').length+s5.root.querySelectorAll('[data-cntsua]').length,2,'thẻ chờ duyệt đúng hai nút');
 // Chị Dung bấm Duyệt: một hộp chọn vế Có, tài khoản đang có được tô sẵn; chọn MB là ghi sổ luôn.
 s5.g.chonCo='11211 - MB - TV';
 await s5.click('[data-cntduyet="PKT-2026-00067"]');
 assert.equal(s5.g.hop.k,'Temporary Opening - TV','tô sẵn tài khoản đang có');
 assert(s5.g.hop.ds.some(x=>x.k==='11211 - MB - TV'),'có MB Bank trong hộp');
 const dy5=s5.goi('duyet_truoc_erp');assert.equal(dy5.length,1);
 assert.deepEqual(dy5[0].a,{je:'PKT-2026-00067',tk_co:'11211 - MB - TV'},'gửi đúng vế Có đã chọn');
 // Bấm Thôi thì không ghi gì.
 const s7=await moi(['Accounts Manager'],{cho:[{je:'PKT-2026-00068',so_tien:1,tk_co_ma:'Temporary Opening - TV'}],keToan:true});
 s7.g.chonCo=null;await s7.click('[data-cntduyet="PKT-2026-00068"]');
 assert.equal(s7.goi('duyet_truoc_erp').length,0,'Thôi thì không ghi sổ');
 const s6=await moi(['Purchase User'],{cho:[{je:'PKT-2026-00067',so_tien:1,tk_co:'Temporary Opening'}]});
 assert(!s6.root.querySelector('[data-cntduyet]'),'thu mua không duyệt được');
 const t=await moi(['Purchase User'],{cho:[{je:'PKT-9',so_tien:1000}]});
 assert(!t.root.querySelector('[data-cntduyet]'),'thu mua không duyệt được');
 assert(t.root.querySelector('[data-cntbo="PKT-9"]'));

 // Ca 6: không có vai thao tác thì ẩn nút; gọi hàm cũ cũng không gọi API ghi.
 const n=await moi([]);assert(!n.root.querySelector('[data-cntcan]'));
 await n.g.cntCanTru(n.row);
 assert.equal(n.tin.length,1);assert.equal(n.goi('xem_truoc_erp').length,0);
 console.log('PASS 549+552: cấn hóa đơn trả trước ERP, thu mua gửi nháp, kế toán chọn vế Có ngay trong hộp duyệt, chống gửi hai lần');
})().catch(e=>{console.error(e);process.exit(1);});
