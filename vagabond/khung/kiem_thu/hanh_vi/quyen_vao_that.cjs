/* Nạp nguyên phần quyền thật cho ca chỉ dựng một màn, không giả qvChan/qvCo. */
'use strict';
const fs=require('fs'),path=require('path');
const dir=path.resolve(__dirname,'../../../public/js');
const home=fs.readFileSync(path.join(dir,'bep/02-trang-chu.js'),'utf8');
const app=fs.readFileSync(path.join(dir,'app_bep.js'),'utf8');
const end=home.indexOf('function tcNhanQuyen('),start=home.indexOf('function qvHieuLuc(');
if(end<0||start<0)throw Error('Không tìm thấy phần quyền thật');
module.exports=app.match(/var TC_DU_PHONG = [^\n]+/)[0]+'\n'+home.slice(0,end)+'\n'+home.slice(start);
