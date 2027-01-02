/* v547: chạy THẬT màn Ghi sổ kiểm kê (scrKkPost, kkpSubmit) trong DOM giả. Không đo CSS.
   Ca 1: giá lấy từ goi_y_gia (sổ kho đúng kho), mặc định Điều chỉnh tồn, ghi sổ gửi đúng giá.
   Ca 2 (Codex #401 F3): goi_y_gia lỗi thì CHẶN ghi sổ, không rơi về Item.valuation_rate.
   Vòng 3: tra giá và ghi sổ dùng CÙNG một mốc ngày giờ. */
const fs=require('fs'), vm=require('vm'), assert=require('assert');
const {taiLieuGia,ElementGia}=require('./dom_gia.js');
async function canh(loiGia, demKhong=false, khongDoi=false, moc=null, kieu='hang_ngay', am=false){
 const document=taiLieuGia(),goi=[],toast=[],xacNhan=[];
 /* Codex #401 vong 3: moi lan goi hmOf ra mot gio KHAC, nen code nao goi hmOf
    hai lan (mot lan tra gia, mot lan ghi so) se lo ra gio lech. */
 let soGio=0;
 const c={document,console,Date,Math,JSON,Promise,setTimeout,clearTimeout,S:{me:{full_name:"Người đếm"}},pad2:x=>String(x),COMPANY:'CTY',
  h:x=>String(x==null?'':x),num:String,dmy:String,shortWh:String,vgbCss:()=>{},busy:()=>{},
  toast:m=>toast.push(m),errMsg:e=>String(e&&e.message||e),back:()=>{},go:()=>{},reset:()=>{},scrHome:()=>{},scrKkList:()=>{},kk:{},
  sheet:()=>{},confirmSheet:async(t,m)=>{xacNhan.push(m);return true;},ymdOf:()=> '2026-10-01',hmOf:()=> '08:'+String(10+(soGio++))+':00',
  inChunks:async(a,n,f)=>f(a),
  getList:async(dt)=>{
   if(dt==='Item')return [{name:'M',item_name:'Món',stock_uom:'Gram',has_batch_no:0,valuation_rate:0,last_purchase_rate:0}];
   if(dt==='Account')return [{name:'TK'}];
   return [];},
  frame:(t,html,o={})=>{document.body.innerHTML='';const b=new ElementGia('div');b.setAttribute('id','vgbBody');b.innerHTML=html+(o.footer||'');b.parentNode=document.body;document.body.children.push(b);return b;},
  api:async(url,args)=>{
   goi.push({url,args});
   if(url==='vagabond.kiem_ke.mo_phieu')return {name:'KK-1',kho:'Kho D1',pham_vi:'Tất cả',ngay_kiem:'2026-09-30',trang_thai:'Chờ duyệt',ly_do_lech:[],moc_ghi_so:moc||[],moc_kieu:moc?kieu:'',
     items:[{name:'R1',item_code:'M',item_name:'Món',dvt:'Gram',da_dem:1,so_luong:demKhong?0:5,ton_he_thong:demKhong?0:5},{name:'R2',item_code:'CHUA',item_name:'Chưa đếm',dvt:'Gram',da_dem:0,so_luong:0,ton_he_thong:11}]};
   if(url==='frappe.client.get_value')return {stock_adjustment_account:'632',cost_center:'CC'};
   if(url==='vagabond.gia_von_kiem_ke.goi_y_gia'){if(loiGia)throw Error('hết giờ');return {M:{gia:400,nguon:'so_kho'}};}
   if(url==='vagabond.kiem_ke.ghi_so'&&am&&!JSON.parse(args.phieu).bo_mon_am){const e=Error('Chưa ghi sổ được');e.exc_type='NegativeStockError';e.day_du='Chưa ghi sổ được. 1 món\nMón: đếm 5';throw e;}
   if(url==='vagabond.kiem_ke.ghi_so')return khongDoi?{name:null,khong_doi:true}:{name:'PKK-1'};
   if(url==='frappe.client.save')return args.doc;
   if(url==='frappe.client.submit')return {};
   throw Error('API ngoài dự kiến '+url);
  }};
 vm.createContext(c); vm.runInContext(fs.readFileSync('vagabond/public/js/bep/06-nhap-kho-kiem-ke.js','utf8'),c);
 if(demKhong){
  const d=await c.api('vagabond.kiem_ke.mo_phieu',{});
  d.trang_thai='Đang kiểm';c.kk.doc=d;c.kk.rows=d.items;c.kk.cat=d.items;c.kk.dirty=1;
  c.kkLive=()=>true;
  Object.assign(c,{srchBox:()=>'',shortDep:()=>'',hasRole:()=>true,r3:x=>x,kl:String,anhMon:()=>'',vgbKhop:()=>true});
  c.kk.tab='da';c.kk.q='';c.kkTouch=()=>{c.kk.dirty=1;};
  c.kkDraw();
  const body=document.getElementById('vgbBody');
  const input=body.querySelector('[data-q="0"]');assert(input,'ô đếm thật đã dựng');
  for(const event of ['input','change']){
   input.value='5';body.dispatchEvent({type:event,target:input});assert.strictEqual(c.kk.rows[0].da_dem,1);
   input.value='';body.dispatchEvent({type:event,target:input});assert.strictEqual(c.kk.rows[0].da_dem,0,'gõ 5 rồi xoá phải chưa đếm');
   assert(!c.kk.rows.filter(r=>r.da_dem).length,'dòng trống không vào bộ ghi sổ');
   input.value='0';body.dispatchEvent({type:event,target:input});assert.strictEqual(c.kk.rows[0].da_dem,1,'gõ rõ 0 là đã đếm');
  }
  c.kkDraw=()=>{};
  await c.kkFinish();
  assert.strictEqual(c.kk.doc.trang_thai,'Chờ duyệt','chốt số 0 sang chờ duyệt');
  assert.strictEqual(c.kk.doc.items[0].so_luong,0,'lưu số đếm 0');
  goi.length=0;xacNhan.length=0;
 }
 await c.scrKkPost('KK-1');
 const kkp=vm.runInContext('kkp',c);
 assert.strictEqual(kkp.opening,0,'mặc định Điều chỉnh tồn, không phải Tồn đầu kỳ');
 let gy=goi.find(x=>x.url==='vagabond.gia_von_kiem_ke.goi_y_gia');assert(gy,'đã gọi goi_y_gia');assert.strictEqual(gy.args.kho,'Kho D1','tra đúng kho');
 if(loiGia){
  assert(!document.getElementById('kkpgo'),'không hiện nút ghi sổ khi tra lỗi');
  assert(!document.querySelector('[data-rate]'),'không mời nhập giá tay khi tra lỗi');
  assert(document.getElementById('vgbBody').innerHTML.includes('Chưa tra được giá vốn'),'hiện lỗi ngay');
  await c.kkpSubmit();
  assert(!goi.some(x=>x.url==='frappe.client.insert'),'chặn cả gọi submit trực tiếp');
  loiGia=false;
  await document.getElementById('kkpthulai').onclick();
  gy=goi.filter(x=>x.url==='vagabond.gia_von_kiem_ke.goi_y_gia').slice(-1)[0];
 }
 const xemLai=document.getElementById('vgbBody').innerHTML;
 await document.getElementById('kkpgo').onclick();
 /* v1375: sổ kho từ chối vì âm: danh sách món đứng yên trên màn, có lối ghi các món còn lại. */
 if(am){
  const man=document.getElementById('vgbBody').innerHTML;
  assert(man.includes('Món: đếm 5'),'danh sách món thiếu nằm trên màn');
  assert(!toast.length,'không dùng toast tự tắt');
  await document.getElementById('kkpboam').onclick();
  const lan2=goi.filter(x=>x.url==='vagabond.kiem_ke.ghi_so');
  assert.strictEqual(lan2.length,2);assert.strictEqual(JSON.parse(lan2[1].args.phieu).bo_mon_am,1,'báo máy chủ để riêng món âm');
  assert(toast.some(x=>x.includes('PKK-1')),'ghi được thì báo số phiếu');
  return;
 }
 const gui=goi.find(x=>x.url==='vagabond.kiem_ke.ghi_so');
 if(kieu==='cuoi_ngay'){assert(xemLai.includes('Ghi sổ theo tồn cuối ngày kiểm'),'nói rõ cuối ngày');assert.strictEqual(JSON.parse(gui.args.phieu).posting_time,'23:59:59');return;}
 const ins=gui&&{args:{doc:JSON.parse(gui.args.phieu)}};
 assert(!goi.some(x=>x.url==='frappe.client.submit'||x.url==='frappe.client.save'),'không đóng phiếu bằng giao dịch thứ hai');
 if(demKhong){assert(ins,'#472 dòng đã đếm 0 không được bỏ khỏi ghi sổ');assert.strictEqual(ins.args.doc.items[0].qty,0,'#472 số 0 đã đếm phải tới core');assert(xacNhan[0].includes('1 món đếm bằng 0'),'xác nhận nói số món về 0');}
 if(khongDoi)assert(toast.some(x=>x.includes('không cần phiếu điều chỉnh')),'no-op nói rõ đã kiểm xong');
 {
  assert(ins,'đã tạo phiếu điều chỉnh');
  assert.strictEqual(ins.args.doc.items.length,1,'không gửi dòng bên cạnh chưa đếm');
  assert.strictEqual(ins.args.doc.purpose,'Stock Reconciliation','kiểu Điều chỉnh tồn');
  assert.strictEqual(ins.args.doc.items[0].valuation_rate,400,'giá sổ kho 400, không phải Item.valuation_rate 0');
  assert.strictEqual(gy.args.ngay,ins.args.doc.posting_date,'tra giá đúng ngày ghi sổ');
  assert.strictEqual(gy.args.ngay,'2026-09-30','ngày ghi sổ là ngày kiểm');
  assert.strictEqual(gy.args.gio,ins.args.doc.posting_time,'tra giá đúng giờ ghi sổ (Codex #401 vòng 3)');
 }
 /* Codex #527 vòng 5: phiếu đếm hằng ngày tra giá và ghi sổ theo mốc bếp chốt máy chủ trả về,
    không theo giờ bấm Ghi sổ; màn nói rõ giờ đó. */
 if(moc){
  assert.strictEqual(gy.args.gio,'07:45:12','tra giá theo giờ bếp chốt');
  assert.strictEqual(ins.args.doc.posting_time,'07:45:12','gửi ghi sổ theo giờ bếp chốt');
  assert(xemLai.includes('Ghi sổ theo giờ bếp chốt đếm')&&xemLai.includes('07:45 30/09/2026'),'màn nói giờ ghi sổ');
 }
}
(async()=>{await canh(false);await canh(true);await canh(false,true);await canh(false,true,true);await canh(false,false,false,['2026-09-30','07:45:12']);await canh(false,false,false,['2026-09-30','23:59:59'],'cuoi_ngay');await canh(false,false,false,['2026-09-30','23:59:59'],'cuoi_ngay',true);console.log('PASS 547: gia von tu goi_y_gia, mac dinh dieu chinh ton, tra gia loi thi chan');})().catch(e=>{console.error(e);process.exit(1);});
