/* Không cài gói. Chạy với Node / NODE_PATH đã nêu trong README.md. */
const { chromium } = require('playwright');
const fs = require('node:fs');
const path = require('node:path');
const { pathToFileURL } = require('node:url');
const root = path.resolve(__dirname, '..');
const url = pathToFileURL(path.join(__dirname, 'index.html')).href;
const defaultChrome = path.join(process.env.HOME, 'Library/Caches/ms-playwright/chromium-1234/chrome-mac-arm64/Google Chrome for Testing.app/Contents/MacOS/Google Chrome for Testing');
(async () => {
  fs.mkdirSync(path.join(root, 'ra'), { recursive: true });
  const browser = await chromium.launch({ headless: true, executablePath: process.env.PU_CHROMIUM || defaultChrome });
  const errors = [], requests = [], checks = [];
  try {
    const context = await browser.newContext({viewport:{width:390,height:844},deviceScaleFactor:2,isMobile:true,hasTouch:true,reducedMotion:'reduce'});
    await context.route('**/*', route => {
      if (/^https?:/.test(route.request().url())) { requests.push(route.request().url()); return route.abort(); }
      return route.continue();
    });
    const page = await context.newPage();
    page.on('pageerror', e => errors.push(e.message));
    for(let n=1;n<=5;n++) {
      await page.goto('about:blank');
      await page.goto(url+'#man-'+n);
      await page.evaluate(async () => { await document.fonts.ready; await Promise.all([...document.images].map(img => img.decode())); });
      await page.locator('.screen').waitFor();
      const issues = await page.evaluate((n) => {
        const problems=[];
        if(document.documentElement.scrollWidth>390)problems.push('Tràn ngang');
        if(document.documentElement.scrollHeight>844)problems.push('Tràn dọc: '+document.documentElement.scrollHeight);
        const screenEl=document.querySelector('.screen');if(screenEl.scrollHeight>screenEl.clientHeight+1)problems.push('Nội dung vượt màn: '+screenEl.scrollHeight);
        document.querySelectorAll('img').forEach(img=>{if(!img.complete||!img.naturalWidth)problems.push('Thiếu hình: '+img.getAttribute('src'));});
        if(n===4&&(!document.querySelector('[data-answer=almonds].right')||document.querySelectorAll('.word').length!==3))problems.push('Thiếu câu đúng đã chọn hoặc từ mới');
        if(n===1||n===5){const p=document.querySelector('[role=progressbar]');if(p.getAttribute('aria-valuenow')!=='1'||p.getAttribute('aria-valuemax')!=='6')problems.push('Tiến độ không phải 1/6');}
        document.querySelectorAll('button').forEach(b=>{const r=b.getBoundingClientRect();if(r.height<44)problems.push('Nút thấp hơn 44 px: '+b.textContent);if(r.left<0||r.right>390||r.bottom>844)problems.push('Nút ra ngoài màn: '+b.textContent)});
        document.querySelectorAll('main *').forEach(e=>{if([...e.childNodes].some(t=>t.nodeType===3&&t.textContent.trim())&&parseFloat(getComputedStyle(e).fontSize)<13)problems.push('Chữ dưới 13 px');});
        const overlaps=(a,b)=>{const x=document.querySelector(a)?.getBoundingClientRect(),y=document.querySelector(b)?.getBoundingClientRect();return x&&y&&x.left<y.right&&x.right>y.left&&x.top<y.bottom&&x.bottom>y.top};
        const pairs=n===3?[['.party .pet','.party-cake']]:n===5?[['.croissants','.streak-number'],['.streak-stage .pet','.plus'],['.croissants','.streak-stage .pet']]:n===4?[['.quote','.cake-card'],['.cake-card','.tag']]:[];
        pairs.forEach(([a,b])=>{if(overlaps(a,b))problems.push('Hình/chữ chồng nhau: '+a+' / '+b)});
        if(n===5&&document.querySelectorAll('img.badge-art').length!==3)problems.push('Thiếu ba huy hiệu tạp dề riêng');
        if(n>=2&&n<=5&&!getComputedStyle(screenEl).backgroundImage.includes('nen-'))problems.push('Thiếu nền cảnh vòng 3');
        const text=document.body.innerText;if(/[\u2013\u2014]/.test(text))problems.push('Có dấu gạch dài');
        if(!text.includes(n===5?'13 ca':'12 ca'))problems.push('Sai chuỗi ca');
        return problems;
      }, n);
      checks.push({screen:n,issues});
      await page.screenshot({path:path.join(root,'ra',`pu-${n}.png`),fullPage:false});
    }
    await page.goto(url+'#man-1');await page.evaluate(()=>render(1));
    await page.getByRole('button',{name:'Chơi lượt hôm nay · 3 câu'}).click();
    await page.getByRole('button',{name:'Chọn bánh kem lạnh để chuyển tủ'}).click();
    await page.locator('[data-choice="show"]').click();
    if(!(await page.locator('.feedback').innerText()).includes('thử lại'))throw Error('Thiếu phản hồi thử lại');
    await page.locator('[data-choice="cool"]').click();
    await page.getByRole('button',{name:'Thử nói cùng khách'}).click();
    await page.getByRole('button',{name:'Lật thẻ'}).click();
    if(await page.locator('.word').count()!==3)throw Error('Thiếu từ vựng');
    await page.getByRole('button',{name:'Lật thẻ'}).click();
    await page.locator('[data-answer="almonds"]').click();
    await page.locator('#english-next').click();
    if(!(await page.locator('.stats').innerText()).includes('2/3'))throw Error('Điểm chưa phản ánh lần thử sai');
    await page.getByRole('button',{name:'Vào ca thôi'}).click();
    await page.getByRole('button',{name:'Về bản đồ học'}).click();
    const report={viewport:'390x844',deviceScaleFactor:2,checks,errors,externalRequests:requests,interaction:'passed'};
    fs.writeFileSync(path.join(root,'ra','kiem-tra.json'),JSON.stringify(report,null,2));
    if(errors.length||requests.length||checks.some(c=>c.issues.length))throw Error('Kiểm tra chưa đạt. Xem ra/kiem-tra.json và mở từng PNG để sửa.');
    console.log('Đã chụp 5 PNG 780x1688. Kiểm tra tự động đạt; cần mở từng ảnh để kiểm tra trực quan.');
  } finally {await browser.close();}
})().catch(error=>{console.error(error.message);process.exitCode=1});
