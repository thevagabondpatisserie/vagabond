/* v1230 màn khoá app khi chưa bật thông báo, đơn chờ duyệt trong Nhân sự, công tắc ở Cài đặt chấm công. Dữ liệu giả.
 *   node cong_cu/ui_b/chup.cjs --kich-ban cong_cu/ui_b/kich_ban_1230_khoa_app.cjs --che-do bat --khung 390x844 --ra <thư mục> */
'use strict';
var g = require('./kich_ban_1196_nhac_duyet.cjs')[0];
var CD=require('./kich_ban_1022_cham_hoi.cjs').filter(function(m){return m.ten==='8-cai-dat-4g';})[0].du_lieu;
var IOS='Mozilla/5.0 (iPhone; CPU iPhone OS 18_7 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/26.0 Mobile/15E148 Safari/604.1';
var AND='Mozilla/5.0 (Linux; Android 15; K) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0 Mobile Safari/537.36';
var DL=Object.assign({},g.du_lieu,{'vagabond.thong_bao.tinh_hinh':{message:{may_cua_toi:0,may_iphone:0,khoa_app:1,hoi_vi_tri:0,dong_y_tat:[]}}});
var DL0=Object.assign({},g.du_lieu);
function khoa(ua,quyen,cai){return async function(t){
  await t.addInitScript(function(a){
    var that=window.navigator, sw={register:function(){return Promise.resolve({});},addEventListener:function(){},ready:new Promise(function(){})};
    var p=new Proxy({}, {get:function(o,k){if(k==='userAgent')return a[0];if(k==='serviceWorker')return sw;var v=that[k];return typeof v==='function'?v.bind(that):v;},has:function(o,k){return k in that;}});
    Object.defineProperty(window,'navigator',{configurable:true,get:function(){return p;}});
    window.Notification={permission:a[1],requestPermission:function(){return Promise.resolve(a[1]);}};window.PushManager=function(){};
    if(a[2]){var m=window.matchMedia.bind(window);window.matchMedia=function(q){return /standalone/.test(q)?{matches:true,addEventListener:function(){},addListener:function(){}}:m(q);};}
  },[ua,quyen,cai]);
  await t.goto('http://vgb.thu/bep');await t.waitForSelector('#qdKhoa',{timeout:15000});await t.waitForTimeout(500);};}
module.exports=[
 {ten:'1-iphone-safari',cho:'.gwrap',mo:khoa(IOS,'default',0),du_lieu:DL},
 {ten:'2-app-ghim',cho:'.gwrap',mo:khoa(IOS,'default',1),du_lieu:DL},
 {ten:'3-android-chan',cho:'.gwrap',mo:khoa(AND,'denied',0),du_lieu:DL},
 {ten:'4-nhan-su',cho:'.gwrap',mo:async function(t){await t.goto('http://vgb.thu/bep');await t.waitForSelector('[data-dysau]',{timeout:15000});await t.click('[data-dysau]');await t.waitForTimeout(300);await t.evaluate(function(){document.querySelector('[data-nhom="NS"]').click();});await t.waitForTimeout(800);await t.waitForSelector('#dyKhoi [data-dymo]',{timeout:9000});},du_lieu:DL0},
 {ten:'5-cong-tac',cho:'.gwrap',mo:async function(t){await t.goto('http://vgb.thu/cai-dat-cham-cong');await t.waitForSelector('[data-cdcnhom="cham"]');await t.click('[data-cdcnhom="cham"]');await t.waitForSelector('[data-cdcb="khoa_app_thong_bao"]');
   await t.evaluate('document.querySelector(\'[data-cdcb="khoa_app_thong_bao"]\').scrollIntoView({ block: "center" }); 0');await t.waitForTimeout(400);},du_lieu:CD}
];
