/* So HTML cả màn rỗng và lỗi, cùng dữ liệu trên app nền và app mới. */
const RealDate=Date;global.Date=class extends RealDate {constructor(...a){super(...(a.length?a:['2026-12-28T09:00:00Z']));}static now(){return 1798448400000;}};
const {run,g}=require('./phan_quyen_a_1113.cjs');
g.Date=global.Date;
const screens=['scrHomNay','scrCrmGoi','scrCrmNhom','scrCrmDongY','scrCrmCdDs','scrCrmHqDs','scrCrmZalo','scrMauZalo','scrQcMeta','scrGrabLai','scrGga','scrMonDiKem'];
(async()=>{
 const out=[];g.html=[];
 run('var htmlFrame=frame;frame=function(t,h,o){window.html.push([t,h,o||null]);return htmlFrame(t,h,o);};rawCall=(m,a)=>window.reply(m,a);');
 for(const roles of [[],['Sales User'],['System Manager']]) for(const error of [false,true]) for(const screen of screens){
  g.roles=roles;g.html=[];
  run('S.roles=window.roles;S.stack=[];TC_QUYEN={user:S.user,ma:{},trang_thai:"xong",hieu_luc:0};MDK.phan="cap";');
  g.reply=async()=>{if(error)throw new Error('Lỗi thử cố định');return {ds:[],nhom:[],bo_loc:[],dong:[],cap:[],mon:[],kich_ban:[],dem:{},tong:{},tong_ket:{},quy_tac:[],cai_dat:{},cau_hinh:{},kenh:[],tk:[],tai_khoan:[],trang_thai:[],kenh_ds:[],cua_hang:[],duoc_lap:0};};
  let fault='';await run(screen+'()');
  out.push({screen,roles,error,html:g.html,fault});
 }
 process.stdout.write(JSON.stringify(out));
})().catch(e=>{console.error(e);process.exit(1);});
