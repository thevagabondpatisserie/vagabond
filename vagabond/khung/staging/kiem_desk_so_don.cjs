// v1350: sổ đơn ERP mở được trên Desk ở hai khổ, không lỗi JS; phiếu đẩy sang Pancake (#210) đã gỡ hẳn, không còn loại phiếu đó.
const fs=require('fs'),path=require('path');
const {chromium}=require('playwright');
(async()=>{
  if(process.env.GITHUB_ACTIONS!=='true'||!process.env.VGB_ARTIFACTS)throw Error('Chỉ CI riêng');
  const base='http://127.0.0.1:8000',out=process.env.VGB_ARTIFACTS;
  const browser=await chromium.launch({headless:true});
  try{
    for(const width of [390,1280]){
      const ctx=await browser.newContext({viewport:{width,height:900},serviceWorkers:'block'});
      await ctx.route('**/*',r=>new URL(r.request().url()).origin===base?r.continue():r.abort());
      const login=await ctx.request.post(base+'/api/method/login',{form:{usr:'Administrator',pwd:'bench-only-admin'}});
      if(!login.ok())throw Error('Đăng nhập CI lỗi');
      const con=dt=>ctx.request.get(base+'/api/resource/'+encodeURIComponent(dt)+'?limit_page_length=1');
      if(!(await con('Vagabond So Don')).ok())throw Error('Không đọc được sổ đơn ERP');
      if((await con('Vagabond Day Pancake')).ok())throw Error('Phiếu đẩy sang Pancake vẫn còn');
      const page=await ctx.newPage();
      const errors=[];page.on('pageerror',e=>errors.push(e.message));
      if(process.env.VGB_KIEM_PAGEERROR==='1'){
        await ctx.addInitScript(()=>setTimeout(()=>{throw Error('THU210_PAGEERROR');},0));
      }
      try {
        const response=await page.goto(base+'/app/vagabond-so-don',{waitUntil:'load'});
        if(!response.ok())throw Error('Desk HTTP '+response.status());
        await page.locator('.frappe-list:visible').first().waitFor({timeout:60000});
        await page.screenshot({path:path.join(out,'desk-so-don-'+width+'.png'),fullPage:true});
        if(errors.length)throw Error(errors.join('\n'));
      }catch(e){
        await page.screenshot({path:path.join(out,'desk-so-don-loi-'+width+'.png'),fullPage:true});
        fs.writeFileSync(path.join(out,'desk-so-don-loi-'+width+'.json'),JSON.stringify({errors,message:e.message,text:(await page.locator('body').innerText()).slice(0,4000)}));
        throw e;
      }finally{await ctx.close();}
    }
    fs.writeFileSync(path.join(out,'desk-so-don.json'),JSON.stringify({dat:true,widths:[390,1280]}));
    console.log('PASS sổ đơn ERP trên Desk, không còn phiếu đẩy Pancake');
  }finally{await browser.close();}
})().catch(e=>{console.error(e);process.exitCode=1;});
