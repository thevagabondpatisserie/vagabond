'use strict';
const assert=require('assert');
const {run,g,tl}=require('./phan_quyen_a_1113.cjs');
(async()=>{
 let calls=[];
 const row={name:'PHIEU-THU',posting_date:'2099-01-01',docstatus:1,from_warehouse:'Kho thử',to_warehouse:'Kho thử',nguoi_tao:'Người thử',so_dong:1,chi_doc:1,total_outgoing_value:null,grand_total:null,remarks:'',vgb_muc_dich_xuat:'an_ca'};
 const detail={...row,ngay:'2099-01-01',loai:'Material Issue',trang_thai:'Đã ghi sổ',kho_xuat:'Kho thử',kho_nhan:'Kho thử',anh:'',dong:[{ma:'BANH-THU',ten:'Bánh thử',sl:2,dvt:'Cái',tien:null}],tong_tien:null,duoc_duyet:0,la_cua_toi:0};
 g.reply=async(m,a)=>{
  if(m==='vagabond.chuong.dem')return {};
  calls.push([m,a]);
  if(m.endsWith('.khoi_dong'))return {chi_doc:1,kho:[],muc_dich:[],ncc:[],bo_phan:[],nhom:[],duoc_duyet:0};
  if(m.endsWith('.ds_phieu'))return [row];
  if(m.endsWith('.ds_da_huy'))return [];
  if(m.endsWith('.chi_tiet'))return {...detail,loai:a.cua==='chuyen'?'Material Transfer':'Material Issue'};
  if(m==='vagabond.tra_ton.ton_kho')return {ds:[],dem:{},loai:[],xem_gia_tri:0};
  if(m==='vagabond.tra_ton.chi_tiet_ma')return {ma:'BANH-THU',ten:'Bánh thử',kho:[],lo:[]};
  if(m==='vagabond.xuat_kho.hang_chuyen_ve')return {co_kho:1,kho:['Kho thử'],ds:[{ma:'DC-THU',chi_doc:1,ngay:'2099-01-01',hang:[{ma:'BANH-THU',ten:'Bánh thử',sl:2}],so_dong:1,tong_sl:2}]};
  if(m==='vagabond.nhan_banh.diem_nhan')return {ds:['Kho thử'],mac_dinh:'Kho thử'};
  if(m==='vagabond.nhan_banh.bang')return {chi_doc:1,ngay:'2099-01-01',diem:'Kho thử',dong:[{ma_hang:'BANH-THU',ten_banh:'Bánh thử',ton_dau:0,tong_co:2,tong_nhan:2,dot:[]}],cho:[],so_dot:1,noi_in:{}};
  if(m==='vagabond.ton_chang.ton_theo_chang')return {ds:[],thu_tu:[],bang:{},ten_chang:{},lap_duoc:0};
  throw Error('API chưa dự kiến '+m);
 };
 run('rawCall=function(m,a){return window.reply(m,a);};S.roles=[];S.stack=[scrHome];TC_QUYEN={user:S.user,ma:{},trang_thai:"xong",hieu_luc:1};');
 const cases={STOCK:'scrStock()',NHANDC:'scrHangVeKho()',NBANH:'scrNhanBanh()',XKH:'scrXkHuyList()',XKNB:'scrXkNbList()',XKPV:'scrXkPvList()',XKD:'scrXkCkList()',XKTRA:'scrXkTraList()',XKSI:'scrXkSiList()',TONCHANG:'scrTonChang()'};
 for(const [cell,fn] of Object.entries(cases)){
  run('TC_QUYEN.ma={};');calls=[];await run(fn);assert(!calls.length,cell+' thu trước API');
  run('TC_QUYEN.ma={'+cell+':true};');calls=[];
  if(cell==='NBANH')run('S.stack=[scrNhanBanh];nb.diem="Kho thử";nb.ngay="2099-01-01";');

  await run(fn);
  assert(calls.length,cell+' đọc được');
  assert(!tl.getElementById('vgbBody').textContent.includes('API chưa dự kiến'),cell);
  if(cell!=='NHANDC')assert(!tl.querySelector('[data-hvx]'),cell+' không nhận');
  assert(!tl.getElementById('nbIn')&&!tl.getElementById('nbThem')&&!tl.getElementById('nbChot'),cell+' không ghi/in');
  assert(!calls.some(x=>/in_ngam|\.ghi_|\.luu|\.xac_nhan|in_tem/.test(x[0])),cell+' không tự ghi/in');
  if(['XKH','XKD'].includes(cell)){
   const cua=cell==='XKH'?'huy':'chuyen';calls=[];await run('scrXkView("PHIEU-THU","'+cua+'")');
   assert(calls.at(-1)[1].cua===cua);assert(!tl.getElementById('vxHuyTiep'));assert(!tl.getElementById('vxGhi'));assert(!tl.getElementById('vxGoAnh'));
  }
  const view={XKNB:'scrXkNbView',XKPV:'scrXkPvView',XKTRA:'scrXkTraView',XKSI:'scrXkSiView'}[cell];
  if(view){await run(view+'("PHIEU-THU")');assert(tl.getElementById('vgbBody').textContent.includes('Đang ẩn'),cell+' nói rõ che');}
 }
 for(const effective of [0,1]) {
  run('TC_QUYEN.hieu_luc='+effective+';TC_QUYEN.ma={XKH:true,XKD:true,XKNB:true,XKTRA:true,XKSI:true,XKPV:true};XK.boot=null;XKT.bootNb=null;XKT.bootTra=null;XKT.bootSi=null;XPV.boot=null;');
  for(const fn of ['scrXkHuyList()','scrXkCkList()','scrXkNbList()','scrXkTraList()','scrXkSiList()','scrXkPvList()']) {
   const before=calls.length;await run(fn);const once=calls.slice(before).filter(x=>x[0].endsWith('.khoi_dong')).length;
   const second=calls.length;await run(fn);const twice=calls.slice(second).filter(x=>x[0].endsWith('.khoi_dong')).length;
   assert.strictEqual(twice,effective?1:0,fn+' giữ bộ nhớ trước áp dụng');
   if(effective)assert.strictEqual(once,1);
  }
 }
 calls=[];run('TC_QUYEN.hieu_luc=1;');
 const reply=g.reply;g.reply=async(m,a)=>{calls.push([m,a]);throw Error('Kho thử lỗi');};
 await assert.rejects(()=>run('stkTai()'));assert.strictEqual(calls.length,1,'không gọi lại tồn khi lỗi');g.reply=reply;
 console.log('B2b3 giao diện và bộ nhớ 10 ô đạt');
})().catch(e=>{console.error(e);process.exitCode=1;});
