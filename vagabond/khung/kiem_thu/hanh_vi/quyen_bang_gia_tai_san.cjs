'use strict';
const assert=require('assert');
const {run,g,tl}=require('./phan_quyen_a_1113.cjs');
(async()=>{
 let calls=[];
 g.reply=async(m,a)=>{calls.push(m);return {rows:[],sua:0,sua_duoc:0,dem:{},nhom:[]};};
 run('rawCall=function(m,a){return window.reply(m,a);};S.roles=[];TC_QUYEN={user:S.user,ma:{BGSI:true,TS:true},trang_thai:"xong",hieu_luc:1};');
 await run('scrBangGiaSi("")');assert(calls.includes('vagabond.gia_si.ds_bang'));assert(!tl.querySelector('[data-gsmoi]'));
 calls=[];await run('scrTaiSan()');assert(calls.includes('vagabond.tai_san.danh_sach'));assert(!tl.getElementById('tsCaiDat'));
 run('TC_QUYEN.ma={};');calls=[];await run('scrBangGiaSi("")');assert(!calls.length);assert(tl.querySelector('[data-qvhome]'));
 await run('scrTaiSan()');assert(!calls.length);assert(tl.querySelector('[data-qvhome]'));
 const {execFileSync}=require('child_process');
 for(const [name,file,end] of [['scrBangGiaSi','64-banh-si.js','function gsVe'],['scrTaiSan','21-ke-toan-khac.js','async function scrTaiSanXem']]){
  const old=execFileSync('git',['show','HEAD:vagabond/public/js/bep/'+file],{encoding:'utf8'});
  const from=old.indexOf('async function '+name+'('),to=old.indexOf(end,from);
  assert(from>=0&&to>from);
  run('S.roles=["Sales User"];TC_QUYEN.hieu_luc=0;GS.ten="";');
  await run(name+'()');const html=tl.getElementById('vgbBody').innerHTML;
  run('window.savedScreen='+name+';');run(old.slice(from,to));
  await run(name+'()');assert.equal(tl.getElementById('vgbBody').innerHTML,html,'HTML nền '+name);
  run(name+'=window.savedScreen;');
 }
 console.log('BGSI và TS chỉ đọc: đạt');
})().catch(e=>{console.error(e);process.exit(1);});
