/* #471: thao tác DOM thật, HTTP fixture tại localhost; không gọi hàm kho phụ.
   NODE_PATH trỏ tới Playwright đã cài. Không gửi dữ liệu ra Internet. */
const {chromium} = require('playwright');
const {spawn} = require('node:child_process');
const assert = require('node:assert/strict');
const root = require('node:path').resolve(__dirname, '..');
const url = 'http://127.0.0.1:8797';
const server = spawn(process.env.PYTHON || 'python3', ['cong_cu/xem_thu_web_vue.py', '8797'], {cwd:root, stdio:'ignore'});
const sleep = ms => new Promise(r=>setTimeout(r,ms));
let browser, passed=0;
// Đối chứng bằng hai hàm tiền/phí thật của Python, bảng giá fixture độc lập.
// Hàm này chỉ đọc kết quả, không cập nhật hay trợ giúp trạng thái Vue.
function tongMayChu(tuLay,nguong,baoPhi) {
  const code=`import ast,json,sys
from pathlib import Path
cay=ast.parse(Path('vagabond/don_web.py').read_text())
names=('tinh_tien_banh','quyet_phi_giao')
g={}
exec(compile(ast.Module(body=[n for n in cay.body if isinstance(n,ast.FunctionDef) and n.name in names],type_ignores=[]),'don_web.py','exec'),g)
x=json.loads(sys.argv[1])
hang=[{'variation_id':'BAWC00139','quantity':1},{'variation_id':'BAPK00005','quantity':1},{'variation_id':'BAPK00002','quantity':1}]
tien,thieu=g['tinh_tien_banh'](hang,{'BAWC00139':650000,'BAPK00005':17000,'BAPK00002':17000})
phi=g['quyet_phi_giao'](tien,x['nguong'],x['tuLay'],x['baoPhi'])
print(json.dumps({'tong':tien+(phi['phi_khach'] or 0),'phi':phi}))`;
  const r=require('node:child_process').spawnSync(process.env.PYTHON||'python3',['-c',code,JSON.stringify({tuLay,nguong,baoPhi})],{cwd:root,encoding:'utf8'});
  assert.equal(r.status,0,r.stderr);return JSON.parse(r.stdout);
}
async function soTong(page,tuLay,nguong,baoPhi){
  /* v681: thẻ tóm tắt mới, số tổng ở #ttTong. */
  const actual=Number((await page.locator('#ttTong').innerText()).replace(/\D/g,''));
  assert.equal(actual,tongMayChu(tuLay,nguong,baoPhi).tong);
}
/* VGB_CA=F36 chỉ chạy ca có tên bắt đầu như vậy (dùng khi chạy đột biến); mặc định chạy hết. */
async function test(name, fn) { if (process.env.VGB_CA && !name.startsWith(process.env.VGB_CA)) return; await fn(); console.log('PASS '+name); passed++; }
(async()=>{try {
  for(let i=0;i<60;i++){try{await fetch(url+'/banh');break;}catch(e){await sleep(100);}}
  browser=await chromium.launch({headless:true, ...(process.env.PLAYWRIGHT_CHROMIUM_EXECUTABLE_PATH ? {executablePath:process.env.PLAYWRIGHT_CHROMIUM_EXECUTABLE_PATH} : {})});
  /* Đóng ngữ cảnh khi còn yêu cầu giả đang chạy dở thì r.fetch() ném "Request context disposed" và cả bộ dừng
     dù ca đã đạt (F42, 31/12/2026). Gỡ mọi route trước khi đóng, một chỗ cho mọi ca. */
  const moNguCanh=browser.newContext.bind(browser);
  browser.newContext=async(...a)=>{const c=await moNguCanh(...a), dong=c.close.bind(c);
    c.close=async(...b)=>{for(const p of c.pages()) await p.unrouteAll({behavior:'ignoreErrors'}); await c.unrouteAll({behavior:'ignoreErrors'}); return dong(...b);}; return c;};
  const context=await browser.newContext({viewport:{width:390,height:844},timezoneId:'Asia/Ho_Chi_Minh'});
  await context.route('**/*',r=>r.request().url().startsWith(url)?r.continue():r.abort());
  const page=await context.newPage();
  let nguong=0;
  await page.route('**/api/method/vagabond.don_web.cau_hinh_web*',async r=>{
    const data=await (await r.fetch()).json(); data.message.pixel_id='123'; data.message.mien_phi_tu=nguong;
    return r.fulfill({json:data});
  });
  const errors=[]; page.on('pageerror',e=>errors.push(e.message));
  await test('F02/F03 đổi D1/NVHTN: đúng món, số lượng, không trộn quầy', async()=>{
    await page.route('**/api/method/vagabond.kiem_kho.con_tren_quay_web*',r=>r.fulfill({json:{message:{quay:[
      /* v663: tab Tại quầy không quét QR là kênh Giao, chỉ bày món quản lý đã tick Giao
         (giao:1). Món chưa tick (D1M) không được hiện; khách vẫn chọn được quầy. */
      {ma:'TCV',ten:'D1 fixture',mon:[{ma:'D1',ten:'Bánh D1 riêng',nhom:'Nhẹ',gia:10000,con:12,giao:1},{ma:'D1M',ten:'Bánh mong manh D1',nhom:'Nhẹ',gia:15000,con:4}]},
      {ma:'NVHTN',ten:'NVHTN fixture',mon:[{ma:'NV',ten:'Bánh NV riêng',nhom:'Mặn',gia:20000,con:3,giao:1}]}]}}}));
    await page.goto(url+'/web_moi/banh');
    /* v722: chọn mục qua liên kết của bảng chọn mục (nằm sẵn trong trang lúc bảng đóng). */
    await page.locator('.mm-ds [data-tab="store"]').dispatchEvent('click'); await page.waitForURL(/#\/in-store/);
    await page.locator('.quay-gat button').filter({hasText:/^D1/}).click();
    assert.match(await page.locator('#storeBody').innerText(),/Bánh D1 riêng/i);
    assert.doesNotMatch(await page.locator('#storeBody').innerText(),/mong manh D1/i);
    assert.equal(await page.locator('#storeBody .gb-mon').count(),1);
    /* v667: khối tên quầy lớn (.quay) thay bằng một dòng nhãn dưới thanh gạt. */
    assert.match(await page.locator('#quayDong').innerText(),/CÒN 12 BÁNH · 1 LOẠI/i);
    assert.equal(await page.locator('#storeBody .quay').count(),0);
    assert.equal(await page.locator('#gbDau').count(),0);
    await page.locator('.quay-gat button').filter({hasText:/^NVHTN/}).click();
    assert.match(await page.locator('#storeBody').innerText(),/Bánh NV riêng/i);
    assert.doesNotMatch(await page.locator('#storeBody').innerText(),/Bánh D1 riêng/i);
    assert.match(await page.locator('#quayDong').innerText(),/CÒN 3 BÁNH/i);
    await page.locator('.quay-gat button').filter({hasText:/^D1/}).click();
    assert.doesNotMatch(await page.locator('#storeBody').innerText(),/Bánh NV riêng/i);
  });
  await test('F06/F09 thêm bánh qua DOM, tăng giảm giỏ và tổng cập nhật',async()=>{
    await page.goto(url+'/web_moi/banh#/banh/candle');
    await page.locator('#sheet.open').waitFor({state:'visible'});
    /* v681: trang chọn bánh không còn ô lời chúc, ô thiệp; hai thứ này chọn theo từng chiếc ở giỏ. */
    assert.equal(await page.locator('#s-wish, #s-thiep').count(),0);
    await page.locator('#s-sizes button').last().click();
    await page.locator('#s-sizes button').first().click();
    await page.locator('#s-phu-kien > summary').click();
    /* 20/11/2026: ô nĩa, dĩa không còn trong chi tiết bánh, chuyển ra trang Thông tin đơn hàng. */
    assert.equal(await page.locator('#s-nia, #s-dia').count(),0);
    await page.getByRole('button',{name:'Nến số 2',exact:true}).click();
    /* v681: thiệp ép kim không còn ở Mua thêm phụ kiện; màu nón, sash ghi giao ngẫu nhiên. */
    assert.doesNotMatch(await page.locator('#s-addons').innerText(),/Thiệp/);
    assert.match(await page.locator('#s-mau-ngau-nhien').innerText(),/ngẫu nhiên/);
    await page.locator('#s-cta').click();
    await page.locator('#bar .go').click();
    await page.locator('#checkout.open').waitFor();
    /* Lời chúc và thiệp ép kim chọn trên thẻ của chiếc bánh. */
    await page.locator('#c-loi-chuc').waitFor();
    await page.locator('.lc-the input[id^="lcw-"]').fill('Chúc vui');
    await page.getByRole('radio',{name:'Cần thiệp',exact:true}).click();
    await page.locator('.lc-the [data-thiep="ep_kim"]').click();
    assert.match(await page.locator('#sum').innerText(),/Thiệp sinh nhật ép kim × 1/);
    /* Dĩa, nĩa tặng kèm: hai dòng có ảnh, bấm + 2 dĩa, 1 nĩa; nút − ở 0 bị khoá. */
    await page.locator('#c-dc').waitFor({state:'visible'});
    assert.equal(await page.locator('#c-dc li img').count(),2);
    assert.equal(await page.locator('#c-dc-nia button[aria-label="Bớt 1"]').isDisabled(),true);
    await page.locator('#c-dc-dia button[aria-label="Thêm 1"]').click();
    await page.locator('#c-dc-dia button[aria-label="Thêm 1"]').click();
    await page.locator('#c-dc-nia button[aria-label="Thêm 1"]').click();
    assert.equal(await page.locator('#c-dc-dia output').innerText(),'2');
    assert.equal(await page.locator('#c-dc-nia output').innerText(),'1');
    const before=await page.locator('#sum').innerText();
    /* 20/11/2026: bộ số lượng chung .sl-vien, nút đọc "Thêm 1", "Bớt 1"; Sửa bánh, Bỏ khỏi giỏ là nút tròn có nhãn. */
    assert.equal(await page.locator('#cartList .sl-vien').count(),1);
    assert.equal(await page.getByRole('button',{name:'Sửa bánh',exact:true}).count(),1);
    assert.equal(await page.getByRole('button',{name:'Bỏ khỏi giỏ',exact:true}).count(),1);
    await page.locator('#cartList .sl-vien button[aria-label="Thêm 1"]').click();
    assert.notEqual(await page.locator('#sum').innerText(),before);
    await page.locator('#cartList .sl-vien button[aria-label="Bớt 1"]').click();
    assert.equal(await page.locator('#sum').innerText(),before);
    /* v692: trần dĩa, nĩa theo cỡ bánh. Một bánh 12cm được 10 bộ: bấm tới 10 thì nút Thêm 1
       khoá, hiện dòng tối đa; thêm chiếc thứ hai thì trần 20; bớt về một chiếc thì số tự hạ về 10. */
    const dia=page.locator('#c-dc-dia'), themDia=dia.locator('button[aria-label="Thêm 1"]');
    assert.match(await page.locator('.dc-tran').innerText(),/Tối đa 10 bộ/);
    for(let i=0;i<12;i++){ if(await themDia.isDisabled()) break; await themDia.click(); }
    assert.equal(await dia.locator('output').innerText(),'10');
    assert.equal(await themDia.isDisabled(),true,'tới trần thì khoá Thêm 1');
    assert.equal(await dia.locator('.dc-het').innerText(),'Đã chọn tối đa số lượng cho phép');
    assert.equal(await page.locator('#c-dc-nia .dc-het').count(),0,'nĩa chưa tới trần thì không báo');
    await page.locator('#cartList .sl-vien button[aria-label="Thêm 1"]').click();
    assert.match(await page.locator('.dc-tran').innerText(),/Tối đa 20 bộ/);
    assert.equal(await themDia.isDisabled(),false); assert.equal(await dia.locator('.dc-het').count(),0);
    await themDia.click(); await themDia.click();
    assert.equal(await dia.locator('output').innerText(),'12');
    await page.locator('#cartList .sl-vien button[aria-label="Bớt 1"]').click();
    assert.equal(await dia.locator('output').innerText(),'10','bớt bánh thì số dĩa hạ theo trần');
    assert.equal(await dia.locator('.dc-het').count(),1);
    const ev=await page.evaluate(()=>Array.from(window.fbq?.queue||[],a=>Array.from(a)[1]));
    for(const e of ['PageView','ViewContent','AddToCart','InitiateCheckout']) assert(ev.includes(e),e);
    /* v664: cùng chỗ bắn Pixel thì bắn GA4 (thẻ GA thật của máy chủ, mã thử G-THU12345). */
    const ga=await page.evaluate(()=>Array.from(window.dataLayer||[],a=>Array.from(a)));
    assert.deepEqual(ga.find(a=>a[0]==='config').slice(0,2),['config','G-THU12345']);
    const gaEv=ga.filter(a=>a[0]==='event').map(a=>a[1]);
    for(const e of ['view_item','add_to_cart','begin_checkout']) assert(gaEv.includes(e),'GA '+e);
    const them=ga.find(a=>a[0]==='event'&&a[1]==='add_to_cart')[2];
    assert.equal(them.currency,'VND'); assert(them.value>0 && them.items.length>0,'add_to_cart có tiền và món');
    /* Codex #575: số lượng đi theo món (bánh và thiệp thêm 1 cái mỗi món). */
    assert(them.items.every(x=>x.quantity>=1),'add_to_cart có quantity');
    const tt=ga.find(a=>a[0]==='event'&&a[1]==='begin_checkout')[2];
    assert(tt.items.length>0 && tt.items.every(x=>x.quantity>=1),'begin_checkout có quantity');
  });
  await test('F08/F10/F18/F33 nhập người nhận, hóa đơn, thanh toán rồi reload giữ đủ',async()=>{
    await page.locator('#f-phone').fill('0900000000'); await page.locator('#f-name').fill('Khách thử');
    await page.locator('#c-other').click(); await page.locator('#f-rname').fill('Người nhận');
    await page.locator('#f-rphone').fill('0911111111'); await page.locator('#c-gift').click();
    await page.locator('#c-vat').click();
    for(const code of ['0312345678','123456789012','0312345678001']) {
      await page.locator('#f-mst').fill(code);
      await page.waitForResponse(r=>r.url().includes('tra_mst')&&r.url().includes(code));
    }
    await page.waitForFunction(()=>document.querySelector('#f-cname').value !== '');
    await page.locator('#f-cname').fill('Công ty thử'); await page.locator('#f-caddr').fill('Địa chỉ thử');
    await page.locator('#payList button').last().click();
    const pay=await page.locator('#payList .on').innerText();
    await page.waitForTimeout(450); await page.reload();
    await page.locator('#f-name').waitFor({state:'visible'});
    assert.equal(await page.locator('#f-name').inputValue(),'Khách thử');
    assert.equal(await page.locator('#f-rname').inputValue(),'Người nhận');
    assert.equal(await page.locator('#f-cname').inputValue(),'Công ty thử');
    assert.equal(await page.locator('#payList .on').innerText(),pay);
  });
  await test('F13/F14 giao đúng phí, tự lấy phí0, địa chỉ sửa bỏ tọa độ cũ',async()=>{
    await page.locator('#f-addr').fill('12 Nguyễn Huệ');
    await page.locator('#addrGoiY button').first().click();
    await page.waitForFunction(()=>document.querySelector('#sum').innerText.includes('42.000'));
    await soTong(page,false,0,{ok:1,total_fee:42000});
    await page.locator('#m-pick').click(); await page.locator('#pickList button').first().click();
    await soTong(page,true,0,null);
    assert.doesNotMatch(await page.locator('#sum').innerText(),/42.000/);
    await page.locator('#m-ship').click();
    await page.locator('#f-addr').fill('Địa chỉ mới');
    await page.locator('#addrGoiY button').first().waitFor();
    assert.equal(await page.locator('#f-addr').inputValue(),'Địa chỉ mới');
    await page.route('**/api/method/vagabond.giao_hang.phi_giao*',r=>r.fulfill({json:{message:{ok:false}}}));
    await page.locator('#addrGoiY button').first().click();
    await page.waitForFunction(()=>document.querySelector('#shipHint').innerText.includes('Chưa lấy được'));
    assert.match(await page.locator('#sum').innerText(),/Tạm tính/i);
    await soTong(page,false,0,{ok:0});
    await page.unroute('**/api/method/vagabond.giao_hang.phi_giao*');
    await page.locator('#shipHint button').click();
    await page.waitForFunction(()=>document.querySelector('#sum').innerText.includes('42.000'));
    await page.route('**/api/method/vagabond.giao_hang.phi_giao*',r=>r.fulfill({json:{message:{ok:false,ly_do:'ngoai_vung_giao',ban_kinh:12}}}));
    await page.locator('#f-addr').fill('Địa chỉ ngoài vùng'); await page.locator('#addrGoiY button').first().click();
    await page.waitForFunction(()=>document.querySelector('#shipHint').innerText.includes('chưa hỗ trợ'));
    await page.unroute('**/api/method/vagabond.giao_hang.phi_giao*');
    nguong=1; await page.reload(); await page.locator('#f-addr').fill('12 Nguyễn Huệ');
    await page.locator('#addrGoiY button').first().click();
    await page.waitForFunction(()=>!!document.querySelector('#ttGiao .phi-mien'));
    await soTong(page,false,1,{ok:1,total_fee:42000});
    nguong=0; await page.reload(); await page.locator('#f-name').waitFor({state:'visible'});
  });
  await test('F19/F20 DOM mạng lỗi giữ giỏ, thử lại cùng nonce và chuyển biên nhận',async()=>{
    await page.locator('#m-pick').click(); await page.locator('#pickList button').first().click();
    /* v671: bánh đặt trước chỉ nhận ngày mai (ô 1); ô 2 trở đi mờ. */
    await page.locator('#c-days button').nth(1).click();
    await page.locator('#c-slots button:not([disabled])').first().click();
    await page.locator('#c-dongy').click();
    await page.locator('#f-ma').fill('GIAM10'); await page.locator('#btnMa').click();
    await page.waitForFunction(()=>document.querySelector('#sum').innerText.includes('100.000'));
    const calls=[];
    await page.route('**/api/method/vagabond.don_hang.tao_don',async r=>{
      calls.push(JSON.parse(r.request().postDataJSON().don));
      if(calls.length===1) {await sleep(100);return r.abort('connectionreset');}
      if(calls.length===2) return r.fulfill({json:{message:{ok:0,ly_do:'uu_dai_doi',uu:{giam:0,ap:[]}}}});
      return r.fulfill({json:{message:{ok:1,duong_dan:'/banh/xong/token-cu'}}});
    });
    await page.route('**/web_moi/banh/xong/token-cu',r=>r.fulfill({contentType:'text/html',body:'<p>Biên nhận cũ</p>'}));
    await Promise.all([page.locator('#btnSend').dispatchEvent('click'),page.locator('#btnSend').dispatchEvent('click')]);
    await page.waitForFunction(()=>document.querySelector('#sendHint').innerText.includes('Chưa gửi'));
    assert.equal(calls.length,1);
    assert(await page.locator('#cartList li').count()>0);
    await page.locator('#btnSend').click();
    await page.waitForFunction(()=>document.querySelector('#sendHint').innerText.includes('Tổng tiền vừa cập nhật'));
    await sleep(150); assert.equal(calls.length,2);
    assert.doesNotMatch(await page.locator('#sum').innerText(),/100.000/);
    await page.locator('#btnSend').click(); await page.waitForURL('**/web_moi/banh/xong/token-cu');
    assert.equal(calls.length,3); assert.equal(calls[2].nonce,calls[0].nonce);
    assert.equal(calls[2].giam_da_xem,0); assert.equal(calls[0].nonce,calls[1].nonce);
    assert(calls[0].nonce); assert.equal(calls[0].tu_lay,true);
    assert.equal(calls[0].hoa_don.tax_code,'0312345678001');
    assert.equal(calls[0].nguoi_nhan.ho_ten,'Người nhận');
    const dcGui=calls[2].items.filter(x=>/^BAPK0001[8]|^BAPK00020/.test(x.variation_id));
    /* v692: F06 đã đưa dĩa lên trần 10 của một bánh 12cm. */
    assert.deepEqual(dcGui,[{variation_id:'BAPK00020',quantity:10},{variation_id:'BAPK00018',quantity:1}]);
    assert.doesNotMatch(String(calls[2].note||''),/nĩa/i);
  });
  await test('F22/F23 biên nhận DOM, gỡ token, reload cùng biên nhận, Pixel một GuiDon',async()=>{
    const fs=require('node:fs');
    const bn={ma:'DW-FIXTURE',ten:'K. T.',mon:[{ten:'CANDLE',sl:1,thanh_tien:'650.000 đ'}],
      tien_banh:'650.000 đ',giam:'- 50.000 đ',phi_giao:'42.000 đ',tong:'642.000 đ',trang_thai:'Đã nhận'};
    const doc={loai:'bien_nhan',bien_nhan:bn,pixel_id:'123',su_kien:{ban:true,event_id:'ev-capi-fixture',gia_tri:650000,ma_mon:['BAWC00139']},
      /* Codex #484 F2: nút liên hệ đọc nhãn Editor đã xuất bản. */
      nhan:{bien_nhan_ed312c8e3:'Chat Zalo nhé'},lien_he:[{href:'https://zalo.me/1',khoa:'bien_nhan_ed312c8e3',ten:'Nhắn Zalo'}]};
    await page.addInitScript(()=>{window.suKienThu=[];window.fbq=(...args)=>window.suKienThu.push({args,path:location.pathname});});
    /* v598: dùng hàm so đường dẫn, không dùng glob '**' dính chữ: Playwright 1.55 (CI) không khớp
       '/xong**' với '/xong/TOKEN' còn 1.56 thì khớp, ca xanh trên máy mà đỏ trên CI. */
    await page.route(u=>new URL(String(u)).pathname.startsWith('/web_moi/banh/xong'),r=>{
      const d=r.request().url().endsWith('/TOKEN')?doc:{loai:'bien_nhan',khong_token:1};
      const html=fs.readFileSync(root+'/vagabond/www/web_moi/xong.html','utf8')
        .replace('{{ du_lieu }}',JSON.stringify(d)).replace('{{ csrf_token }}','fixture').replace('{{ chan_trang }}','');
      return r.fulfill({contentType:'text/html',body:html});
    });
    await page.goto(url+'/web_moi/banh/xong/TOKEN'); await page.locator('.bn-in').waitFor();
    assert.equal(new URL(page.url()).pathname,'/web_moi/banh/xong');
    assert.match(await page.locator('.bn6-tong').innerText(),/642.000/);
    assert.equal(await page.locator('.bn-nut a.nut').first().innerText(),'Chat Zalo nhé');
    const events=await page.evaluate(()=>window.suKienThu);
    assert.equal(events.filter(x=>x.args[1]==='GuiDon').length,1);
    assert.equal(events.find(x=>x.args[1]==='GuiDon').args[3].eventID,'ev-capi-fixture');
    assert(events.every(x=>!x.path.includes('TOKEN')));
    await page.reload(); await page.locator('.bn-in').waitFor();
    assert.match(await page.locator('#bn-ma').innerText(),/DW-FIXTURE/);
    assert.equal((await page.evaluate(()=>window.suKienThu)).length,0);
  });
  await test('F37 Codex #484: biên nhận Vue đọc nhãn Editor cho câu nghiệp vụ, trang hết token, tiêu đề tab, nút Gọi',async()=>{
    /* Bảng câu nghiệp vụ lấy từ hàm Python THẬT (một nguồn với trang cũ), không chép tay vào ca kiểm. */
    const r=require('node:child_process').spawnSync(process.env.PYTHON||'python3',['-c',
      'import json,sys;sys.path.insert(0,".");from vagabond.khung.kiem_thu import nen;nen.gia_lap();from vagabond import web_vue;print(json.dumps(web_vue.bang_bien_nhan(),ensure_ascii=False))'],{cwd:root,encoding:'utf8'});
    assert.equal(r.status,0,r.stderr); const bang=JSON.parse(r.stdout);
    const fs=require('node:fs');
    const nhan={bien_nhan_tu_lay_tai:'Lấy ở',bien_nhan_chuyen_khoan:'Chuyển khoản QR',bien_nhan_phi_mien:'Không tính phí giao',
      bien_nhan_8d4e8c5d8:'Biên nhận Vagabond',bien_nhan_37a6f269e:'Mở lại từ tin nhắn nhé',bien_nhan_6be58a5f5:'Quay về đặt bánh'};
    const bn={ma:'DW-F37',mon:[{ten:'CANDLE',sl:1,thanh_tien:'650.000 đ'}],tien_banh:'650.000 đ',phi_giao:'Miễn phí giao',tong:'650.000 đ',
      cach_nhan:'Tự lấy tại Cửa hàng Sài Gòn',thanh_toan:'Chuyển khoản (mã VietQR)',trang_thai:'Đã nhận'};
    const c=await browser.newContext({viewport:{width:390,height:844},timezoneId:'Asia/Ho_Chi_Minh'});
    await c.route('**/*',r2=>r2.request().url().startsWith(url)?r2.continue():r2.abort());
    const loiF37=[]; c.on('weberror',e=>loiF37.push(String(e.error())));
    const p=await c.newPage(); p.on('console',m=>{if(m.type()==='error')loiF37.push(m.text());});
    await c.route(u=>new URL(String(u)).pathname.startsWith('/web_moi/banh/xong'),r2=>{
      const co=r2.request().url().endsWith('/TOKEN');
      const d=co?{loai:'bien_nhan',bien_nhan:bn,nhan,bang,lien_he:[{href:'tel:0931224334',khoa:'',ten:'Gọi 0931 224 334',lop:'phu'}]}
        :{loai:'bien_nhan',khong_token:1,nhan,bang};
      return r2.fulfill({contentType:'text/html',body:fs.readFileSync(root+'/vagabond/www/web_moi/xong.html','utf8')
        .replace('{{ du_lieu }}',JSON.stringify(d)).replace('{{ csrf_token }}','fixture').replace('{{ chan_trang }}','')});
    });
    await p.goto(url+'/web_moi/banh/xong/TOKEN'); await p.locator('.bn-in').waitFor({timeout:8000}).catch(e=>{throw new Error('F37 trang co token: '+loiF37.join(' | ')+' '+e.message.slice(0,80));});
    /* v684: biên nhận mới, cách nhận ở thẻ NHẬN BÁNH, cách trả và phí ở thẻ ĐƠN HÀNG. */
    const dong=(await p.locator('#bn-nhan').innerText())+' '+(await p.locator('#bn-don').innerText()), tien=await p.locator('#bn-don .bn6-tien').innerText();
    assert.match(dong,/Lấy ở Cửa hàng Sài Gòn/); assert.match(dong,/Chuyển khoản QR/);
    assert.doesNotMatch(dong,/Tự lấy tại|mã VietQR/);
    assert.match(tien,/Không tính phí giao/);
    assert.equal(await p.title(),'Biên nhận Vagabond');
    assert.equal(await p.locator('.bn-nut a.nut.phu').getAttribute('href'),'tel:0931224334');
    /* Tab mới không có bản lưu trong phiên: trang hết token đọc đủ bốn nhãn như trang cũ. */
    const p2=await c.newPage(); await p2.goto(url+'/web_moi/banh/xong'); await p2.locator('.bn-in').waitFor();
    assert.equal(await p2.locator('h1').innerText(),'Mở lại từ tin nhắn nhé');
    assert.equal(await p2.locator('.bn-nut a').innerText(),'Quay về đặt bánh');
    assert.match(await p2.locator('.bn-cau').innerText(),/tin nhắn của The Vagabond/);
    await c.close();
  });
  await test('F27 chính sách DOM giữ chữ như text, không thực thi ngoặc Vue',async()=>{
    const fs=require('node:fs');
    for(const route of ['chinh-sach-bao-mat','dieu-khoan','giao-hang-doi-tra']) {
      await page.route('**/web_moi/'+route,r=>r.fulfill({contentType:'text/html',body:
        fs.readFileSync(root+'/vagabond/www/web_moi/chinh-sach.html','utf8')
          .replace('{{ du_lieu }}',JSON.stringify({loai:'chinh_sach',ten:route,cay:[{tag:'p',con:['{{alert(1)}} chữ đã xuất bản']}]}))
          .replace('{{ csrf_token }}','fixture').replace('{{ chan_trang }}','').replace('{{ doi_ngon_ngu }}','')}));
      await page.goto(url+'/web_moi/'+route); await page.locator('.cs-in p').last().waitFor();
      assert.match(await page.locator('.cs-in').innerText(),/\{\{alert\(1\)\}\}/);
      assert.equal(await page.locator('meta[name=robots]').getAttribute('content'),'noindex,nofollow');
    }
  });
  await test('F05 hàng mùa vụ hết hàng và còn hàng; F01 tải tồn lỗi có đường thử lại',async()=>{
    await page.goto(url+'/web_moi/banh'); await page.locator('.mm-ds [data-tab="season"]').dispatchEvent('click'); await page.waitForURL(/#\/in-season/);
    assert.match(await page.locator('#muaLuoi').innerText(),/Hộp Trăng Rằm/i);
    assert.match(await page.locator('#muaLuoi').innerText(),/Hộp Sương Thu/i);
    await page.goto(url+'/web_moi/banh#/in-season/TTHOP02');
    await page.locator('#sheetMua.open').waitFor(); assert(await page.locator('#sm-cta').isDisabled());
    await page.goto(url+'/web_moi/banh#/in-season/TTHOP01');
    /* v693: thêm xong thì sheet mùa vụ tự đóng về tab In season, như sheet bánh thường (không còn phải bấm ✕). */
    await page.locator('#sm-cta').click(); await page.locator('#sheetMua.open').waitFor({state:'detached'}).catch(()=>{}); await page.waitForURL(/#\/in-season$/); await page.locator('#bar .go').click();
    assert.match(await page.locator('#cartList').innerText(),/Hộp Trăng Rằm/i);
    await page.route('**/api/method/vagabond.kiem_banh.co_the_ban_hom_nay*',r=>r.fulfill({status:500,json:{}}));
    await page.goto(url+'/web_moi/banh');
    await page.locator('#tonLoi').waitFor({state:'visible'});
    assert.match(await page.locator('#tonLoi').innerText(),/Chưa cập nhật/);
    await page.unroute('**/api/method/vagabond.kiem_banh.co_the_ban_hom_nay*');
    await page.locator('#tonLoi button').click();
    await page.locator('#tonLoi').waitFor({state:'hidden'});
    assert(await page.locator('#grid-today .card').count()>0);
  });
  await test('F11 bản cũ sang Vue rồi quay lại giữ giỏ và thông tin cùng phiên',async()=>{
    const c=await browser.newContext({viewport:{width:390,height:844},timezoneId:'Asia/Ho_Chi_Minh'});
    await c.route('**/*',r=>r.request().url().startsWith(url)?r.continue():r.abort());
    const p=await c.newPage();
    await p.goto(url+'/banh#/banh/candle'); await p.locator('#s-cta').waitFor({state:'visible'});
    await p.locator('#s-wish').fill('Nháp cũ'); await p.locator('#s-cta').click(); await p.locator('#bar .go').click();
    await p.locator('#f-name').fill('Tên từ bản cũ'); await p.locator('#f-phone').fill('0900000000');
    await p.goto(url+'/web_moi/banh#/gio-hang'); await p.locator('#f-name').waitFor({state:'visible'});
    assert.equal(await p.locator('#f-name').inputValue(),'Tên từ bản cũ');
    /* v681: lời chúc giỏ bản cũ chuyển sang thẻ của chiếc bánh. */
    assert.equal(await p.locator('.lc-the input[id^="lcw-"]').inputValue(),'Nháp cũ');
    await p.locator('#f-name').fill('Tên từ Vue'); await p.goto(url+'/banh#/gio-hang');
    await p.locator('#f-name').waitFor({state:'visible'}); assert.equal(await p.locator('#f-name').inputValue(),'Tên từ Vue');
    assert.match(await p.locator('#cartList').innerText(),/Nháp cũ/); await c.close();
  });
  await test('F21 cả trang cũ và Vue: hết lúc gửi giữ giỏ, nonce và nạp lại tồn',async()=>{
    for(const route of ['/banh','/web_moi/banh']) {
      const c=await browser.newContext({viewport:{width:390,height:844},timezoneId:'Asia/Ho_Chi_Minh'});
      await c.route('**/*',r=>r.request().url().startsWith(url)?r.continue():r.abort());
      const p=await c.newPage();let nap=0;const gui=[];
      await p.route('**/api/method/vagabond.kiem_banh.co_the_ban_hom_nay*',async r=>{nap++;return r.continue();});
      await p.route('**/api/method/vagabond.don_hang.tao_don',r=>{
        gui.push(JSON.parse(r.request().postDataJSON().don));
        return r.fulfill({json:{message:{ok:0,ly_do:'het_hang',nhac:['CANDLE ngày 13/10/2026 chỉ còn 0 cái.']}}});
      });
      await p.goto(url+route+'#/banh/candle');await p.locator('#s-cta').waitFor({state:'visible'});
      if(route.includes('web_moi')){await p.locator('#s-cta').click();await p.locator('#bar .go').click();await p.locator('.lc-the input[id^="lcw-"]').fill('Giữ lời chúc');}
      else{await p.locator('#s-wish').fill('Giữ lời chúc');await p.locator('#s-cta').click();await p.locator('#bar .go').click();}
      await p.locator('#f-name').fill('Khách thử');await p.locator('#f-phone').fill('0900000000');
      await p.locator('#m-pick').click();await p.locator('#pickList button').first().click();
      await p.locator('#c-days button').nth(1).click();await p.locator('#c-slots button:not([disabled])').first().click();
      await p.locator('#c-dongy').click();
      const truoc=await p.locator('#cartList').innerText(),cu=nap;
      await p.locator('#btnSend').click();await p.waitForFunction(()=>document.querySelector('#sendHint').innerText.includes('chỉ còn 0'));
      assert.equal(await p.locator('#cartList').innerText(),truoc);
      assert.match(await p.locator('#sendHint').innerText(),/giảm số lượng, đổi ngày nhận hoặc nhắn Sales/);
      await p.waitForTimeout(250);assert(nap>cu);
      await p.locator('#btnSend').click();await p.waitForTimeout(250);
      assert.equal(gui.length,2);assert.equal(gui[0].nonce,gui[1].nonce);
      assert.equal(await p.locator('#cartList').innerText(),truoc);
      if (process.env.VGB_F21_ANH) {
        const fs=require('node:fs'),path=require('node:path');
        fs.mkdirSync(process.env.VGB_F21_ANH,{recursive:true});
        for (const width of [390,1440]) {
          await p.setViewportSize({width,height:width===390?844:1000});
          await p.locator('#sendHint').scrollIntoViewIfNeeded();
          await p.screenshot({path:path.join(process.env.VGB_F21_ANH,`f21-${route.includes('web_moi')?'vue':'cu'}-${width}.jpg`),type:'jpeg',quality:85});
        }
      }
      await c.close();
    }
  });
  await test('F36 v598 port v597 cả trang cũ và Vue: đồ có sẵn luôn hiện, hộp Cách chọn size, dự phòng gấp, thiệp nhỏ vào giỏ và ghi chú',async()=>{
    /* Chuỗi thao tác của khách, không gọi hàm kho nào ngoài chuỗi (điều 15). */
    for(const route of ['/banh','/web_moi/banh']) {
      const ten=route.includes('web_moi')?'Vue':'cũ';
      const c=await browser.newContext({viewport:{width:390,height:844},timezoneId:'Asia/Ho_Chi_Minh'});
      await c.route('**/*',r=>r.request().url().startsWith(url)?r.continue():r.abort());
      const p=await c.newPage();const gui=[];const loi=[];p.on('pageerror',e=>loi.push(e.message));
      await p.route('**/api/method/vagabond.don_hang.tao_don',r=>{
        gui.push(JSON.parse(r.request().postDataJSON().don));
        return r.fulfill({json:{message:{ok:0,ly_do:'pancake_tu_choi'}}});
      });
      await p.goto(url+route+'#/banh/candle');await p.locator('#s-cta').waitFor({state:'visible'});
      /* Đồ có sẵn hiện ngay, không cần mở mục gấp nào. */
      assert(await p.locator('#s-acc').isVisible(),ten+': khung đồ có sẵn phải hiện');
      const acc=await p.locator('#s-acc').innerText();
      for(const chu of ['Hộp bánh','Túi vải đen','Dao gỗ','Nến xoắn','Cờ cắm']) assert.match(acc,new RegExp(chu),ten+': thiếu '+chu);
      /* v675: bản Vue gộp nhãn Có sẵn, Tặng kèm thành một tiêu đề Kèm theo mỗi bánh; bản cũ giữ nguyên. */
      assert.equal(await p.locator('#s-acc .tag-co-san').count(),route.includes('web_moi')?0:5,ten);
      if(route.includes('web_moi')) assert.match(await p.locator('#sheet, body').first().innerText(),/Kèm theo mỗi bánh/i,ten+': tiêu đề Kèm theo mỗi bánh');
      /* Hộp Cách chọn size: mở bằng nút, Escape đóng hộp nhưng bảng bánh vẫn mở, con trỏ về nút. */
      await p.locator('#s-huongsize').click();
      await p.locator('#huongSize').waitFor({state:'visible'});
      assert.equal(await p.locator('#hs-luoi .hs-o').count(),4,ten);
      assert.match(await p.locator('#hs-luoi').innerText(),/Ø 20 cm[\s\S]*14 - 16 miếng[\s\S]*10 - 12 người/,ten);
      assert.equal(await p.locator('#hs-luoi .hs-o').last().locator('line').count(),16,ten+': size 4 cắt 16 lát');
      await p.keyboard.press('Escape');
      await p.locator('#huongSize').waitFor({state:'hidden'});
      assert.equal(await p.locator('#sheet.open').count(),1,ten+': Escape không được đóng luôn bảng bánh');
      assert.equal(await p.evaluate(()=>document.activeElement&&document.activeElement.id),'s-huongsize',ten+': con trỏ về nút mở hộp');
      /* Đồ dự phòng nằm trong dòng gấp đang đóng, không lẫn vào đồ trang trí. */
      if(await p.locator('#s-phu-kien > summary').count()) await p.locator('#s-phu-kien > summary').click();
      assert.equal(await p.locator('#s-duphong').evaluate(d=>d.open),false,ten);
      assert.doesNotMatch(await p.locator('#s-addons').innerText(),/Hộp bánh kem|Túi vải/,ten);
      assert.equal(await p.locator('#s-addons-dp li').count(),3,ten);
      const vue=route.includes('web_moi');
      /* v681: bản Vue chọn thiệp nhỏ trên thẻ của chiếc bánh ở giỏ; bản cũ còn ô Số thiệp nhỏ. */
      if(!vue) await p.locator('#s-thiep').fill('2');
      else assert.equal(await p.locator('#s-thiep').count(),0,ten);
      await p.locator('#s-cta').click();await p.locator('#bar .go').click();
      await p.locator('#checkout.open').waitFor();
      if(vue){
        await p.getByRole('radio',{name:'Không cần cờ',exact:true}).click();
        await p.getByRole('radio',{name:'Cần thiệp',exact:true}).click();
        assert.equal(await p.locator('.lc-the [data-thiep="nho"]').getAttribute('aria-checked'),'true',ten+': bật thiệp thì chọn sẵn thiệp nhỏ');
      } else assert.match(await p.locator('#cartList').innerText(),/2 thiệp nhỏ/,ten+': giỏ phải ghi thiệp nhỏ');
      await p.locator('#f-name').fill('Khách thử');await p.locator('#f-phone').fill('0900000000');
      await p.locator('#m-pick').click();await p.locator('#pickList button').first().click();
      await p.locator('#c-days button').nth(1).click();await p.locator('#c-slots button:not([disabled])').first().click();
      await p.locator('#c-dongy').click();
      await p.locator('#btnSend').click();await p.waitForTimeout(300);
      assert.equal(gui.length,1,ten);
      assert.match(String(gui[0].note||''),vue?/1 thiệp nhỏ/:/2 thiệp nhỏ/,ten+': ghi chú bếp phải có thiệp nhỏ');
      if(vue) assert.match(String(gui[0].note_print||''),/không cắm cờ \| thiệp nhỏ: để trắng/,ten+': phiếu bếp ghi đúng chiếc');
      assert.deepEqual(loi,[],ten);
      await c.close();
    }
  });
  await test('F38 v601/v603 tráo Vue: phát tại đúng /banh thì chính sách đi đường công khai, biên nhận /banh/xong là bản Vue có logo, không lọt về /web_moi',async()=>{
    /* Máy chủ thật (trang_banh_vue.TrangBanhVue) dựng ĐÚNG tệp www/web_moi/banh.html tại /banh. Ở đây trả đúng tệp đó
       tại /banh, cong_khai đúng (Jinja bỏ dòng robots). Chuỗi khách: mở /banh, đọc chân trang, đặt đơn tự lấy, gửi. */
    const fs=require('node:fs');
    const c=await browser.newContext({viewport:{width:390,height:844},timezoneId:'Asia/Ho_Chi_Minh'});
    await c.route('**/*',r=>r.request().url().startsWith(url)?r.continue():r.abort());
    const loi=[]; c.on('weberror',e=>loi.push(String(e.error())));
    const html=fs.readFileSync(root+'/vagabond/www/web_moi/banh.html','utf8').replace('{{ csrf_token }}','thu')
      .replace('{% if not cong_khai %}<meta name="robots" content="noindex,nofollow">{% endif %}','').replace('{% if cong_khai and seo.khong_tim %}<meta name="robots" content="noindex,follow">{% endif %}','');
    await c.route(u=>new URL(String(u)).pathname==='/banh',r=>r.fulfill({contentType:'text/html; charset=utf-8',body:html}));
    const di=[];
    /* v603: máy chủ thật dựng www/web_moi/xong.html tại /banh/xong/<token> khi công tắc bật; trang_chu là giá trị
       get_context đặt cho đường /banh/xong (web_vue.trang_chu_dat_banh, kiểm ở thu_trao_vue_601.py). */
    const bnF38={ma:'YC-THU-0001',ten:'K. T.',mon:[{ten:'CANDLE',sl:1,thanh_tien:'650.000 đ'}],tien_banh:'650.000 đ',phi_giao:'Miễn phí',tong:'650.000 đ',
      cach_nhan:'Tự lấy tại Cửa hàng Sài Gòn',thanh_toan:'Chuyển khoản (mã VietQR)'};
    await c.route(u=>new URL(String(u)).pathname.startsWith('/banh/xong/'),r=>{di.push(new URL(r.request().url()).pathname);
      return r.fulfill({contentType:'text/html; charset=utf-8',body:fs.readFileSync(root+'/vagabond/www/web_moi/xong.html','utf8')
        .replace('{{ du_lieu }}',JSON.stringify({loai:'bien_nhan',bien_nhan:bnF38,nhan:{},lien_he:[],trang_chu:'/'}))
        .replace('{{ csrf_token }}','thu').replace('{{ chan_trang }}','').replace('{{ trang_chu }}','/')});});
    await c.route(u=>new URL(String(u)).pathname.startsWith('/web_moi/banh/xong'),r=>{di.push(new URL(r.request().url()).pathname);return r.fulfill({contentType:'text/html',body:'<h1>Lạc</h1>'});});
    const p=await c.newPage();
    await p.goto(url+'/banh'); await p.locator('#fChinhSach a').first().waitFor({state:'attached'});
    const cs=await p.locator('#fChinhSach a').evaluateAll(a=>a.map(x=>x.getAttribute('href')));
    assert(cs.length>0); assert(cs.every(h=>!h.startsWith('/web_moi')),'chính sách lọt về /web_moi: '+cs.join(','));
    assert.equal(await p.locator('meta[name=robots]').count(),0);
    await p.goto(url+'/banh#/banh/candle'); await p.locator('#sheet.open').waitFor({state:'visible'});
    await p.locator('#s-sizes button').first().click(); await p.locator('#s-cta').click();
    await p.locator('#bar .go').click(); await p.locator('#checkout.open').waitFor();
    await p.locator('#f-name').fill('Khách thử'); await p.locator('#f-phone').fill('0900000000');
    await p.locator('#m-pick').click(); await p.locator('#pickList button').first().click();
    await p.locator('#c-days button').nth(1).click(); await p.locator('#c-slots button:not([disabled])').first().click();
    await p.getByRole('radio',{name:'Không cần cờ',exact:true}).click();
    await p.locator('#c-dongy').click();
    await p.locator('#btnSend').click(); await p.waitForURL(u=>new URL(String(u)).pathname.startsWith('/banh/xong/')||new URL(String(u)).pathname.startsWith('/web_moi/banh/xong'));
    assert.deepEqual(di.map(x=>x.split('/').slice(0,3).join('/')),['/banh/xong']);
    await p.locator('.bn-in').waitFor({timeout:8000});
    assert.match(await p.locator('#bn-ma').innerText(),/YC-THU-0001/);
    assert.equal(new URL(p.url()).pathname,'/banh/xong','gỡ token khỏi đường dẫn');
    /* Logo ở đầu trang và hai nút về trang đặt bánh: về / (v1196), không lọt về /web_moi. */
    assert.equal(await p.locator('header.tk-dau a.tk-logo img').count(),1);
    const ve=await p.locator('a').evaluateAll(a=>a.map(x=>x.getAttribute('href')));
    assert(ve.includes('/'),'thiếu nút về trang chủ: '+ve.join(','));
    assert(ve.every(h=>!String(h).startsWith('/web_moi')),'biên nhận lọt về /web_moi: '+ve.join(','));
    assert.deepEqual(loi,[]);
    await c.close();
  });

  await test('F39 v603 Editor xem trước: khung /banh?bien_tap=1 bản Vue nhận bản nháp, tô khối đang chọn, bấm khối báo về Editor, không tải bản công khai, không Pixel',async()=>{
    /* Chuỗi của Editor thật (web_order/bien-tap.js): iframe /banh?bien_tap=1, chờ vgb-san-sang, gửi vgb-noi-dung, nghe vgb-chon-khoi.
       Trang cha ở đây làm đúng ba việc đó, không gọi hàm nào của Vue. */
    const fs=require('node:fs');
    const c=await browser.newContext({viewport:{width:1280,height:900},timezoneId:'Asia/Ho_Chi_Minh'});
    await c.route('**/*',r=>r.request().url().startsWith(url)?r.continue():r.abort());
    const loi=[]; c.on('weberror',e=>loi.push(String(e.error())));
    const html=fs.readFileSync(root+'/vagabond/www/web_moi/banh.html','utf8').replace('{{ csrf_token }}','thu')
      .replace('{% if not cong_khai %}<meta name="robots" content="noindex,nofollow">{% endif %}','').replace('{% if cong_khai and seo.khong_tim %}<meta name="robots" content="noindex,follow">{% endif %}','');
    await c.route(u=>new URL(String(u)).pathname==='/banh',r=>r.fulfill({contentType:'text/html; charset=utf-8',body:html}));
    const congKhai=[];
    c.on('request',r=>{ if(r.url().includes('vagabond.noi_dung_web.cong_khai') && r.frame() && r.frame().parentFrame()) congKhai.push(r.url()); });
    const nd=(await (await fetch(url+'/api/method/vagabond.noi_dung_web.cong_khai')).json()).message;
    nd.khoi=(nd.khoi||[]).concat([
      {id:'f39-a',loai:'gioi_thieu',hien:true,vi_tri:'cuoi_trang',nhan:'NHÃN',tieu_de:'NHÁP F39 MỘT',noi_dung:'Chữ nháp chưa xuất bản'},
      {id:'f39-b',loai:'gioi_thieu',hien:true,vi_tri:'cuoi_trang',nhan:'NHÃN',tieu_de:'NHÁP F39 HAI',noi_dung:'Khối thứ hai'}]);
    await c.route(u=>new URL(String(u)).pathname==='/editor-thu',r=>r.fulfill({contentType:'text/html; charset=utf-8',body:
      `<!doctype html><meta charset="utf-8"><iframe id="preview" style="width:1200px;height:800px"></iframe><script>
      window.__chon=[]; const nd=${JSON.stringify(nd)};
      const xem=()=>document.getElementById('preview').contentWindow.postMessage({loai:'vgb-noi-dung',noi_dung:nd,chon:'f39-a'},location.origin);
      addEventListener('message',e=>{ if(e.origin!==location.origin) return;
        if(e.data&&e.data.loai==='vgb-san-sang') xem(); if(e.data&&e.data.loai==='vgb-chon-khoi') window.__chon.push(e.data.id); });
      try{sessionStorage.setItem('vgb-gio-v1',JSON.stringify({luc:Date.now(),gio:[{id:'BAWC00139',qty:2,cm:12,price:650000}],truong:{'f-name':'KHÁCH CŨ F39','f-phone':'0911111111','f-addr':'12 Đường Một'},co:{mode:'ship'}}));}catch(e){}
      document.getElementById('preview').src='/banh?bien_tap=1';</script>`}));
    const p=await c.newPage(); await p.goto(url+'/editor-thu');
    const f=p.frameLocator('#preview');
    const khoiA=f.locator('[data-khoi="f39-a"]');
    await khoiA.waitFor({timeout:8000});
    assert.equal(await khoiA.locator('.web-tieu-de').innerText(),'NHÁP F39 MỘT');
    assert.match(await khoiA.getAttribute('class'),/vgb-dang-chon/);
    assert.doesNotMatch(await f.locator('[data-khoi="f39-b"]').getAttribute('class'),/vgb-dang-chon/);
    await f.locator('[data-khoi="f39-b"]').click();
    await p.waitForFunction(()=>window.__chon.length>0);
    assert.deepEqual(await p.evaluate(()=>window.__chon),['f39-b']);
    assert.deepEqual(congKhai,[],'khung xem thử không được tải bản công khai');
    /* Codex #489 P2: tab Editor có sẵn giỏ của phiên trước (cùng sessionStorage với iframe). Khung xem thử
       không được phục hồi giỏ, tên, số điện thoại, địa chỉ của khách; cũng không được ghi đè giỏ đó. */
    const fr=p.frames()[1];
    assert.equal(await fr.evaluate(()=>document.body.innerText.includes('KHÁCH CŨ F39')||[...document.querySelectorAll('input')].some(i=>i.value.includes('KHÁCH CŨ'))),false,'xem thử phục hồi thông tin khách');
    assert.equal(await fr.evaluate(()=>document.querySelector('#bar .go')?getComputedStyle(document.querySelector('#bar')).display!=='none'&&document.body.classList.contains('has-bar'):false),false,'xem thử phục hồi giỏ');
    assert.match(await p.evaluate(()=>sessionStorage.getItem('vgb-gio-v1')),/KHÁCH CŨ F39/,'giỏ thật của tab bị ghi đè');
    assert.equal(await p.frames()[1].evaluate(()=>typeof window.fbq),'undefined');
    assert.deepEqual(loi,[]);
    await c.close();
  });
  await test('F34 v603 tra số điện thoại: đổi số bỏ ngay kết quả số cũ, phản hồi muộn của số cũ bị bỏ, lỗi tra vẫn cho nhập tay',async()=>{
    const c=await browser.newContext({viewport:{width:390,height:844},timezoneId:'Asia/Ho_Chi_Minh'});
    await c.route('**/*',r=>r.request().url().startsWith(url)?r.continue():r.abort());
    const loi=[]; c.on('weberror',e=>loi.push(String(e.error())));
    const hoi=[]; let treSo=null;
    await c.route('**/api/method/vagabond.api.tra_khach*',async r=>{
      const so=new URL(r.request().url()).searchParams.get('phone') || JSON.parse(r.request().postData()||'{}').phone; hoi.push(so);
      if(so==='0911111111'){ if(treSo) await treSo; return r.fulfill({json:{message:{addresses:[
        {ho_ten:'Khách Một',phone:'0911111111',dia_chi:'12 Đường Một, Quận 1'},{ho_ten:'Khách Một',phone:'0911111111',dia_chi:'34 Đường Hai, Quận 3'}]}}}); }
      if(so==='0922222222') return r.fulfill({status:500,json:{exc_type:'Loi'}});
      return r.fulfill({json:{message:{addresses:[]}}});
    });
    /* v682: máy chủ không trả phần đơn đầu thì không có thẻ Thành viên, dòng gợi ý cũ vẫn hiện. */
    await c.route('**/api/method/vagabond.don_hang.xem_uu_dai*',r=>r.fulfill({json:{message:{ok:1,giam:0,ap:[]}}}));
    const p=await c.newPage();
    await p.goto(url+'/web_moi/banh#/banh/candle'); await p.locator('#sheet.open').waitFor({state:'visible'});
    await p.locator('#s-sizes button').first().click(); await p.locator('#s-cta').click();
    await p.locator('#bar .go').click(); await p.locator('#checkout.open').waitFor();
    const goiY=p.locator('#phoneHint');
    await p.locator('#f-phone').fill('0911111111');
    await p.waitForFunction(()=>/Tìm thấy/.test(document.querySelector('#phoneHint').innerText));
    assert.match(await goiY.innerText(),/2 địa chỉ/);
    /* Xoá bớt một số: câu "Tìm thấy 2 địa chỉ" của số cũ phải mất ngay, không chờ tra. */
    await p.locator('#f-phone').press('Backspace');
    assert.doesNotMatch(await goiY.innerText(),/Tìm thấy/);
    assert.equal(await p.getByText('Đường Một',{exact:false}).count(),0);
    /* Phản hồi muộn: số cũ trả về sau khi khách đã đổi sang số khác thì bị bỏ. */
    let tha; treSo=new Promise(r=>tha=r);
    await p.locator('#f-phone').fill('0911111111'); await p.waitForTimeout(500);
    await p.locator('#f-phone').fill('0933333333'); await p.waitForTimeout(600);
    tha(); await p.waitForTimeout(300);
    assert.doesNotMatch(await goiY.innerText(),/Tìm thấy/);
    assert.match(await goiY.innerText(),/nhập địa chỉ bên dưới/);
    /* Tra lỗi (máy chủ 500): vẫn nhập tay được địa chỉ. */
    await p.locator('#f-phone').fill('0922222222');
    await p.waitForFunction(()=>/nhập địa chỉ bên dưới/.test(document.querySelector('#phoneHint').innerText));
    await p.locator('#m-ship').click();
    await p.locator('#f-addr').fill('99 Đường Tay, Quận 1');
    assert.equal(await p.locator('#f-addr').inputValue(),'99 Đường Tay, Quận 1');
    assert(hoi.includes('0922222222') && hoi.includes('0933333333'));
    assert.deepEqual(loi,[]);
    await c.close();
  });

  await test('F40 v603 Codex #489: đặt ở trang cũ ?ban=cu thì biên nhận giữ ?ban=cu; biên nhận Vue tải lại mà tab chỉ có bản cũ thì chuyển sang trang cũ',async()=>{
    const fs=require('node:fs');
    const c=await browser.newContext({viewport:{width:390,height:844},timezoneId:'Asia/Ho_Chi_Minh'});
    await c.route('**/*',r=>r.request().url().startsWith(url)?r.continue():r.abort());
    const loi=[]; c.on('weberror',e=>loi.push(String(e.error())));
    const den=[];
    await c.route(u=>new URL(String(u)).pathname.startsWith('/banh/xong'),r=>{const u=new URL(r.request().url());den.push(u.pathname+u.search);
      return r.fulfill({contentType:'text/html; charset=utf-8',body:'<h1>bien nhan</h1>'});});
    const p=await c.newPage();
    /* Chuỗi khách ở trang cũ (?ban=cu), như F21 nhưng gửi được. */
    await p.goto(url+'/banh?ban=cu#/banh/candle');await p.locator('#s-cta').waitFor({state:'visible'});
    await p.locator('#s-sizes button').first().click();await p.locator('#s-cta').click();await p.locator('#bar .go').click();
    await p.locator('#f-name').fill('Khách thử');await p.locator('#f-phone').fill('0900000000');
    await p.locator('#m-pick').click();await p.locator('#pickList button').first().click();
    await p.locator('#c-days button').nth(1).click();await p.locator('#c-slots button:not([disabled])').first().click();
    await p.locator('#c-dongy').click();
    await p.locator('#btnSend').click();await p.waitForURL(u=>new URL(String(u)).pathname.startsWith('/banh/xong/'));
    assert.deepEqual(den,['/banh/xong/thu0001?ban=cu']);
    /* Biên nhận Vue không token, tab chỉ có bản tóm tắt của biên nhận trang cũ. */
    den.length=0;
    await c.unroute(u=>true).catch(()=>{});
    await c.route('**/*',r=>r.request().url().startsWith(url)?r.continue():r.abort());
    await c.route(u=>new URL(String(u)).pathname==='/banh/xong',r=>{const u=new URL(r.request().url());den.push(u.pathname+u.search);
      if(u.search.includes('ban=cu')) return r.fulfill({contentType:'text/html; charset=utf-8',body:'<h1>trang cu</h1>'});
      return r.fulfill({contentType:'text/html; charset=utf-8',body:fs.readFileSync(root+'/vagabond/www/web_moi/xong.html','utf8')
        .replace('{{ du_lieu }}',JSON.stringify({loai:'bien_nhan',khong_token:1,nhan:{},trang_chu:'/'}))
        .replace('{{ csrf_token }}','thu').replace('{{ chan_trang }}','').replace('{{ trang_chu }}','/')});});
    const p2=await c.newPage();
    await p2.goto(url+'/web_moi/banh');
    await p2.evaluate(()=>{sessionStorage.setItem('vgb_bien_nhan','<main>cu</main>');sessionStorage.removeItem('vgb_bien_nhan_vue');});
    await p2.goto(url+'/banh/xong');
    await p2.waitForURL(u=>new URL(String(u)).search.includes('ban=cu'),{timeout:8000});
    assert.equal(await p2.locator('h1').innerText(),'trang cu');
    assert.deepEqual(den,['/banh/xong','/banh/xong?ban=cu']);
    /* Có bản Vue của chính mình thì ở lại. */
    den.length=0;
    await p2.evaluate(()=>sessionStorage.setItem('vgb_bien_nhan_vue',JSON.stringify({ma:'DW-F40',mon:[]})));
    await p2.goto(url+'/banh/xong'); await p2.locator('.bn-in').waitFor({timeout:8000});
    assert.match(await p2.locator('#bn-ma').innerText(),/DW-F40/);
    assert.deepEqual(den,['/banh/xong']);
    assert.deepEqual(loi,[]);
    await c.close();
  });
  await test('F41 v644 ảnh lớn của trang bánh khít hai mép trên điện thoại và máy tính bảng, không lệch trái 20px',async()=>{
    /* Anh Việt 07/11/2026 (Roman De La Rose, Very Berry trên iPhone): khung ảnh vừa rộng 100% vừa giữ lề âm -20px
       của banh.css nên lệch trái 20px, hở dải đen bên phải. Đo đúng khung sau khi khách mở bánh. */
    for (const width of [390,800]) {
      const c=await browser.newContext({viewport:{width,height:844},timezoneId:'Asia/Ho_Chi_Minh'});
      await c.route('**/*',r=>r.request().url().startsWith(url)?r.continue():r.abort());
      const p=await c.newPage();
      await p.goto(url+'/web_moi/banh#/banh/candle'); await p.locator('#sheet.open').waitFor({state:'visible'});
      await p.waitForTimeout(600);
      const h=await p.evaluate(()=>{const r=document.querySelector('#sheet .hero-img').getBoundingClientRect();return {l:r.left,r:r.right,vw:document.documentElement.clientWidth};});
      assert.equal(Math.round(h.l),0,width+'px: ảnh lớn phải bắt đầu ở mép trái, đang '+h.l);
      assert.equal(Math.round(h.r),h.vw,width+'px: ảnh lớn phải chạm mép phải, đang '+h.r+' trên '+h.vw);
      await c.close();
    }
  });
  await test('F72 v703 Minh Vũ: mọi bánh hiện được size từ Nội dung bánh; bûche một cỡ có ô Size bánh dưới giá; bánh sinh nhật thêm dòng kích thước; trống thì ẩn',async()=>{
    const c=await browser.newContext({viewport:{width:390,height:844},timezoneId:'Asia/Ho_Chi_Minh'});
    await c.route('**/*',r=>r.request().url().startsWith(url)?r.continue():r.abort());
    await c.route('**/api/method/vagabond.mua_vu.hang_theo_mua*',r=>r.continue({url:url+'/api/method/vagabond.mua_vu.hang_theo_mua?vgb_mua=noel'}));
    const p=await c.newPage(); const loi=[]; p.on('pageerror',e=>loi.push(e.message));
    await p.route('**/api/method/vagabond.noi_dung_web.cong_khai*',async r=>{
      const d=await (await r.fetch()).json();
      d.message.san_pham=Object.assign(d.message.san_pham||{},{NOELBU01:{kich_thuoc:'L: 24cm W: 10cm H: 5cm',khau_phan:'phù hợp 10-12 người'},
        NOELPA01:{kich_thuoc:'Ø 15cm cao 18cm'},BAWC00139:{kich_thuoc:'Cao 10cm'}});
      return r.fulfill({json:d});
    });
    await p.goto(url+'/web_moi/banh#/in-season'); await p.locator('#muaLuoi .card').first().waitFor();
    await p.locator('#muaLuoi [data-nhom="NOELBU01"]').click(); await p.locator('#sheetMua.open').waitFor();
    const o=p.locator('#sm-size'); await o.waitFor();
    assert.match(await o.innerText(),/Size bánh/i); assert.match(await o.innerText(),/L: 24cm W: 10cm H: 5cm/); assert.match(await o.innerText(),/phù hợp 10-12 người/);
    const do1=await o.evaluate(e=>({co:Math.min(...[...e.querySelectorAll('*')].map(x=>parseFloat(getComputedStyle(x).fontSize))),tran:e.scrollWidth>e.clientWidth+1}));
    assert(do1.co>=13,'chữ ô Size bánh '+do1.co); assert.equal(do1.tran,false);
    await p.goto(url+'/web_moi/banh#/in-season'); await p.locator('#muaLuoi .card').first().waitFor();
    await p.locator('#muaLuoi [data-nhom="classic-panettone"]').click(); await p.locator('#sheetMua.open').waitFor();
    assert.match(await p.locator('#sm-sizes [data-ma="NOELPA01"]').innerText(),/Ø 15cm cao 18cm/,'thẻ size nhiều cỡ có dòng kích thước');
    assert.equal(await p.locator('#sm-sizes [data-ma="NOELPA02"] .size-kt').count(),0,'size chưa ghi thì không hiện dòng trống');
    await p.goto(url+'/web_moi/banh#/banh/candle'); await p.locator('#sheet.open').waitFor({state:'visible'});
    assert.match(await p.locator('#s-sizes').innerText(),/Cao 10cm/,'bánh sinh nhật cũng hiện kích thước');
    assert.deepEqual(loi,[]); await c.close();
  });
  await test('F42 v644 bánh có bộ nội dung web: trang bánh hiện đúng bộ ảnh và mô tả thẻ Bánh, chữ riêng từng mã cũ không đè lên',async()=>{
    const c=await browser.newContext({viewport:{width:390,height:844},timezoneId:'Asia/Ho_Chi_Minh'});
    await c.route('**/*',r=>r.request().url().startsWith(url)?r.continue():r.abort());
    const p=await c.newPage();
    await p.route('**/api/method/vagabond.kiem_banh.co_the_ban_hom_nay*',async r=>{
      const d=await (await r.fetch()).json();
      d.message.dat_truoc.nhom.forEach(g=>{ if(g.ten==='CANDLE') Object.assign(g,{anh:'/assets/vagabond/web_order/anh-bia.png',
        anhs:['/assets/vagabond/web_order/anh-bia.png','/assets/vagabond/web_order/og-banh.jpg'],mo_ta:'Mô tả thẻ Bánh',tang:['Vỏ - shell'],tu_web:1}); });
      return r.fulfill({json:d});
    });
    await p.route('**/api/method/vagabond.noi_dung_web.cong_khai*',async r=>{
      const d=await (await r.fetch()).json();
      d.message.san_pham=Object.assign(d.message.san_pham||{},{BAWC00139:{mo_ta:'Chữ riêng mã cũ',tang:'Tầng cũ'},BAWC00140:{mo_ta:'Chữ riêng mã cũ',tang:'Tầng cũ'}});
      return r.fulfill({json:d});
    });
    await p.goto(url+'/web_moi/banh#/banh/candle'); await p.locator('#sheet.open').waitFor({state:'visible'});
    await p.waitForTimeout(500);
    assert.equal((await p.locator('#s-desc').textContent()).trim(),'Mô tả thẻ Bánh');
    const tang=await p.locator('#s-layers').textContent();
    assert.ok(/Vỏ/.test(tang) && !/Tầng cũ/.test(tang),'tầng hương vị từ thẻ Bánh: '+tang);
    const anh=await p.$$eval('#s-thumbs img',ds=>ds.map(i=>new URL(i.src).pathname));
    assert.deepEqual(anh,['/assets/vagabond/web_order/anh-bia.png','/assets/vagabond/web_order/og-banh.jpg']);
    await c.close();
  });
  await test('F43 v645/v682 đơn đầu tiên trên web trong thẻ Thành viên: gõ số, Gửi mã, sáu ô mã, dán mã sai rồi mã đúng tự xác nhận, thẻ Đã xác thực và tổng trừ 50.000',async()=>{
    const c=await browser.newContext({viewport:{width:390,height:844},timezoneId:'Asia/Ho_Chi_Minh'});
    await c.route('**/*',r=>r.request().url().startsWith(url)?r.continue():r.abort());
    const loi=[]; c.on('weberror',e=>loi.push(String(e.error())));
    let phien=''; const gui=[], xac=[];
    const p=await c.newPage();
    await p.route('**/api/method/vagabond.don_hang.xem_uu_dai*',r=>{
      const d=JSON.parse(JSON.parse(r.request().postData()||'{}').don||'{}');
      const so=String(d.dien_thoai||'').replace(/\D/g,'');
      const base={giam:50000,toi_thieu:300000,bo_ma:0};
      if(phien && phien===so) return r.fulfill({json:{message:{ok:1,giam:50000,ap:[{ten:'Ưu đãi đơn đầu tiên trên web',giam:50000}],don_dau:{...base,trang_thai:'du',ap_dung:1}}}});
      return r.fulfill({json:{message:{ok:1,giam:0,ap:[],don_dau:{...base,trang_thai:'can_xac_thuc',ap_dung:0}}}});
    });
    await p.route('**/api/method/vagabond.thanh_vien.gui_ma*',r=>{gui.push(JSON.parse(r.request().postData()||'{}'));return r.fulfill({json:{message:{ok:1,song_giay:300}}});});
    await p.route('**/api/method/vagabond.thanh_vien.xac_thuc*',r=>{const b=JSON.parse(r.request().postData()||'{}');xac.push(b);
      if(b.ma!=='123456') return r.fulfill({json:{message:{ok:0,ly_do:'ma_khong_dung'}}});
      phien=String(b.sdt); return r.fulfill({json:{message:{ok:1}}});});
    await p.goto(url+'/web_moi/banh#/banh/candle'); await p.locator('#sheet.open').waitFor({state:'visible'});
    await p.locator('#s-sizes button').first().click(); await p.locator('#s-cta').click();
    await p.locator('#bar .go').click(); await p.locator('#checkout.open').waitFor();
    await p.locator('#f-phone').fill('0931224334');
    /* v682: ưu đãi đơn đầu nằm trong thẻ Thành viên ngay dưới ô số điện thoại. */
    await p.locator('#theTv').waitFor({state:'visible',timeout:8000});
    assert.match(await p.locator('#theTv').innerText(),/50\.000/);
    assert.ok(await p.evaluate(()=>{const a=document.getElementById('f-phone'),b=document.getElementById('theTv'),c=document.getElementById('f-name');return a.compareDocumentPosition(b)&4&&b.compareDocumentPosition(c)&4}),'thẻ nằm giữa ô số và ô họ tên');
    assert.equal(await p.locator('#phoneHint').count(),0,'thẻ hiện thì ẩn dòng gợi ý cũ');
    const truoc=Number((await p.locator('#ttTong').innerText()).replace(/\D/g,''));
    await p.locator('#ddGuiMa').click();
    await p.locator('#ddMa').waitFor({state:'visible'});
    assert.equal(await p.locator('#theTv .tv-o').count(),6,'sáu ô mã');
    assert.match(await p.locator('#ddGuiLai').innerText(),/Gửi lại sau [01]:[0-9]{2}/);
    assert.deepEqual(gui.map(x=>x.sdt),['0931224334']);
    await p.locator('#ddMa').fill('111111');
    await p.waitForFunction(()=>document.querySelector('#theTv .tv-loi'));
    assert.match(await p.locator('#theTv .tv-loi').innerText(),/Mã chưa đúng/);
    await p.locator('#ddMa').fill('123456');
    await p.waitForFunction(()=>document.querySelector('#theTv.tv-xac'),null,{timeout:8000});
    assert.match(await p.locator('#theTv').innerText(),/ĐÃ XÁC THỰC SỐ 0931224334/i);
    /* Dòng ưu đãi hiện khi máy chủ trả lượt hỏi lại sau xác thực. */
    await p.waitForFunction(()=>/Đã giảm 50\.000/.test(document.querySelector('#theTv').innerText),null,{timeout:8000});
    await p.waitForFunction(t=>Number(document.querySelector('#ttTong').innerText.replace(/\D/g,''))===t-50000,truoc,{timeout:8000});
    assert.equal(await p.locator('#ddGuiMa').count(),0,'đã áp thì không còn nút gửi mã');
    assert.equal(xac.length,2);
    if(process.env.VGB_ANH) await p.locator('#theTv').screenshot({path:process.env.VGB_ANH});
    assert.deepEqual(loi,[]);
    await c.close();
  });
  await test('F44 v645 mục Ưu đãi kiểu Tuyển dụng: thẻ ảnh gọn, bấm mở chi tiết, chép mã, nút quay lại, mở thẳng link, ưu đãi đã hết',async()=>{
    const hn=new Intl.DateTimeFormat('en-CA',{timeZone:'Asia/Ho_Chi_Minh',year:'numeric',month:'2-digit',day:'2-digit'}).format(new Date());
    const d=n=>{const x=new Date(hn+'T00:00:00Z');x.setUTCDate(x.getUTCDate()+n);return x.toISOString().slice(0,10);};
    const THE=[
      {id:'erp-SN10',loai:'uu_dai',vi_tri:'uu_dai',hien:true,nguon:'erp',tieu_de:'Giảm 10% sinh nhật',noi_dung:'Mừng sinh nhật cùng Vagabond.',
        anh:'/assets/vagabond/web_order/og-banh.jpg',mo_ta_anh:'Giảm 10% sinh nhật',nhom:'Mã giảm giá',ma_uu_dai:'SN10',don_toi_thieu:500000,
        bat_dau:d(-7),ket_thuc:d(3),gio_bat_dau:'',gio_ket_thuc:'',dieu_kien:'Giảm 10%\nĐặt bánh trên web: nhập mã ở bước thanh toán.',dung_web:1},
      {id:'erp-QUA-SINH-NHAT',loai:'uu_dai',vi_tri:'uu_dai',hien:true,nguon:'erp',tieu_de:'Quà sinh nhật thành viên',noi_dung:'Tặng 1 bánh entremet trong tháng sinh nhật.',
        anh:'',mo_ta_anh:'',nhom:'Mã giảm giá',ma_uu_dai:'',don_toi_thieu:'',bat_dau:d(-7),ket_thuc:'',gio_bat_dau:'',gio_ket_thuc:'',
        dieu_kien:'Giảm 100%, tối đa 185.000đ cho món áp dụng\nMã dùng một lần, tiệm gửi riêng cho từng khách.\nChương trình theo hạng hoặc nhóm khách chỉ dùng tại cửa hàng.',dung_web:0}];
    const c=await browser.newContext({viewport:{width:390,height:844},timezoneId:'Asia/Ho_Chi_Minh',permissions:['clipboard-read','clipboard-write']});
    await c.route('**/*',r=>r.request().url().startsWith(url)?r.continue():r.abort());
    const loi=[]; c.on('weberror',e=>loi.push(String(e.error())));
    const p=await c.newPage();
    await p.route('**/api/method/vagabond.noi_dung_web.cong_khai*',async r=>{
      const x=await (await r.fetch()).json();
      x.message.khoi=(x.message.khoi||[]).filter(k=>k.loai!=='uu_dai').concat(THE);
      return r.fulfill({json:x});
    });
    await p.goto(url+'/web_moi/banh#/uu-dai');
    await p.locator('.ud-the').first().waitFor({state:'visible',timeout:8000});
    assert.equal(await p.locator('#noi-uu_dai .td-ds .ud-the').count(),2);
    assert.match(await p.locator('.ud-the').first().innerText(),/Còn 3 ngày[\s\S]*Giảm 10% sinh nhật[\s\S]*Giảm 10%/i);
    const ngang=await p.evaluate(()=>document.documentElement.scrollWidth-window.innerWidth);
    assert.ok(ngang<=0,'không cuộn ngang ở 390px: '+ngang);
    if(process.env.VGB_ANH_UD) {await p.evaluate(()=>window.scrollTo(0,document.querySelector('#noi-uu_dai').getBoundingClientRect().top+scrollY-120));await p.waitForTimeout(300);await p.screenshot({path:process.env.VGB_ANH_UD+'/ud-ds-390.png'});await p.evaluate(()=>window.scrollTo(0,0));}
    await p.locator('.ud-the').first().click();
    await p.waitForFunction(()=>location.hash==='#/uu-dai/erp-SN10' && document.querySelector('.ud-chi-tiet'));
    assert.equal(await p.locator('.ud-the').count(),0,'chi tiết thay danh sách');
    assert.equal(await p.evaluate(()=>window.scrollY),0,'cuộn về đầu');
    assert.match(await p.locator('.ud-chi-tiet .td-luoi').innerText(),/Ưu đãi\s*Giảm 10%[\s\S]*Áp dụng\s*Đặt bánh trên web[\s\S]*Mã\s*SN10/);
    await p.locator('.ud-chep').click();
    await p.waitForFunction(()=>/Đã chép mã/.test(document.querySelector('.ud-ma-bao').textContent));
    assert.equal(await p.evaluate(()=>navigator.clipboard.readText()),'SN10');
    const nut=await p.locator('.ud-chep').boundingBox(); assert.ok(nut.height>=44,'nút chép cao '+nut.height);
    if(process.env.VGB_ANH_UD) await p.screenshot({path:process.env.VGB_ANH_UD+'/ud-ct-390.png'});
    await p.locator('.td-lui').click();
    await p.waitForFunction(()=>location.hash==='#/uu-dai' && document.querySelectorAll('.ud-the').length===2);
    await p.goBack(); await p.waitForFunction(()=>location.hash==='#/uu-dai/erp-SN10' && document.querySelector('.ud-chi-tiet'));
    await p.goto(url+'/web_moi/banh#/uu-dai/erp-QUA-SINH-NHAT'); await p.reload();
    await p.locator('.ud-chi-tiet').waitFor({state:'visible',timeout:8000});
    assert.match(await p.locator('.ud-chi-tiet').innerText(),/Tại cửa hàng[\s\S]*The Vagabond gửi riêng từng khách/);
    assert.equal(await p.locator('.ud-chi-tiet .td-ung').count(),0,'quà tại cửa hàng không mời đặt web');
    await p.goto(url+'/web_moi/banh#/uu-dai/erp-CU-DA-HET');
    await p.waitForFunction(()=>/Ưu đãi này đã kết thúc/.test(document.body.innerText));
    await p.locator('.td-het a').click();
    await p.waitForFunction(()=>location.hash==='#/uu-dai' && document.querySelectorAll('.ud-the').length===2);
    if(process.env.VGB_ANH_UD){
      await p.setViewportSize({width:1440,height:900});
      await p.screenshot({path:process.env.VGB_ANH_UD+'/ud-ds-1440.png'});
      await p.locator('.ud-the').first().click(); await p.locator('.ud-chi-tiet').waitFor();
      await p.screenshot({path:process.env.VGB_ANH_UD+'/ud-ct-1440.png'});
    }
    assert.deepEqual(loi,[]);
    await c.close();
  });
  /* v647 (anh Việt 10/11/2026): banner ảnh Marketing ở Đầu trang và Giỏ hàng. Khách
     mở trang thấy banner đầu trang; chọn bánh, mở giỏ thấy banner trên phần tổng
     tiền; bấm banner mở trang thành viên. Banner hết hạn, đang ẩn, chưa có ảnh không
     ra. Điện thoại dùng ảnh điện thoại. */
  await test('F45 v647 banner: Đầu trang và Giỏ hàng hiện đúng ảnh và link trang thành viên, banner hết hạn hay đang ẩn không ra',async()=>{
    const c=await browser.newContext({viewport:{width:390,height:844},timezoneId:'Asia/Ho_Chi_Minh'});
    await c.route('**/*',r=>r.request().url().startsWith(url)?r.continue():r.abort());
    const loi=[]; c.on('weberror',e=>loi.push(String(e.error())));
    const p=await c.newPage();
    const bn=(id,vi,them)=>Object.assign({id,loai:'banner',vi_tri:vi,hien:true,tieu_de:'Sinh nhật',anh:'/assets/vagabond/web_order/anh-bia.png',
      anh_dt:'/assets/vagabond/web_order/og-banh.jpg',mo_ta_anh:'Cập nhật ngày sinh nhận quà',lien_ket:'/thanh-vien',bat_dau:'',ket_thuc:''},them||{});
    await p.route('**/api/method/vagabond.noi_dung_web.cong_khai*',async r=>{
      const d=await (await r.fetch()).json();
      d.message.khoi=[bn('b-dau','dau_trang'),bn('b-gio','gio_hang'),bn('b-het','gio_hang',{ket_thuc:'2020-01-01'}),
        bn('b-an','dau_trang',{hien:false}),bn('b-xong','dat_xong')].concat(d.message.khoi||[]);
      return r.fulfill({json:d});
    });
    await p.goto(url+'/web_moi/banh'); await p.locator('#noi-dung-marketing .web-banner').first().waitFor();
    const dau=await p.$$eval('#noi-dung-marketing .web-banner',ds=>ds.map(a=>({id:a.dataset.khoi,href:a.getAttribute('href'),the:a.tagName,
      src:a.querySelector('img').currentSrc?new URL(a.querySelector('img').currentSrc).pathname:'',alt:a.querySelector('img').alt})));
    assert.deepEqual(dau,[{id:'b-dau',href:'/thanh-vien',the:'A',src:'/assets/vagabond/web_order/og-banh.jpg',alt:'Cập nhật ngày sinh nhận quà'}],'đầu trang chỉ banner đang bật, điện thoại dùng ảnh điện thoại');
    assert.equal(await p.locator('.web-banner[data-khoi="b-xong"]').count(),0,'banner Đặt xong không ra ở trang chọn bánh');
    await p.goto(url+'/web_moi/banh#/banh/candle'); await p.locator('#sheet.open').waitFor({state:'visible'});
    await p.locator('#s-sizes button').first().click(); await p.locator('#s-cta').click();
    await p.locator('#bar .go').click(); await p.locator('#checkout.open').waitFor();
    const gio=await p.$$eval('#checkout .noi-dung-gio .web-banner',ds=>ds.map(a=>a.dataset.khoi));
    assert.deepEqual(gio,['b-gio'],'giỏ hàng chỉ banner còn hạn');
    const truocTong=await p.evaluate(()=>{const b=document.querySelector('#checkout .noi-dung-gio');const s=document.querySelector('#sum');
      return !!(b&&s&&(b.compareDocumentPosition(s)&Node.DOCUMENT_POSITION_FOLLOWING));});
    assert.ok(truocTong,'banner giỏ hàng nằm ngay trên phần tổng tiền');
    await p.setViewportSize({width:1440,height:900}); await p.waitForTimeout(200);
    const pc=await p.$eval('#checkout .noi-dung-gio img',i=>new URL(i.currentSrc).pathname);
    assert.equal(pc,'/assets/vagabond/web_order/anh-bia.png','máy tính dùng ảnh máy tính');
    await p.locator('#checkout .noi-dung-gio a.web-banner').click();
    await p.waitForURL(u=>new URL(String(u)).pathname==='/thanh-vien');
    assert.deepEqual(loi,[]);
    await c.close();
  });
  await test('F46 v722 thanh Đang xem và bảng chọn mục (anh Việt duyệt Figma E2 05/12/2026): bấm thanh mở bảng phủ màn, chọn mục đổi màn không tải lại, Esc đóng và trả tiêu điểm, 390 không tràn, mọi nút 44, không số điện thoại; vòng báo chọn nút Khách sỉ ôm sát viên',async()=>{
    const c=await browser.newContext({viewport:{width:390,height:844},hasTouch:true,isMobile:true,timezoneId:'Asia/Ho_Chi_Minh'});
    await c.route('**/*',r=>r.request().url().startsWith(url)?r.continue():r.abort());
    const p=await c.newPage(); const loi=[]; p.on('pageerror',e=>loi.push(e.message));
    await p.goto(url+'/web_moi/banh'); await p.waitForSelector('.mm-thanh'); await sleep(500);
    assert.match(await p.$eval('.mm-dang-ten',e=>e.textContent),/Bánh ổ hôm nay/,'thanh ghi mục đang xem');
    assert.match(await p.$eval('.mm-dang-nhan',e=>e.textContent),/^Đang xem · 01 \/ \d\d$/);
    assert.equal(await p.$eval('#mmBang',e=>e.hidden),true,'bảng đóng lúc mở trang');
    const thuTu=await p.$$eval('.mm-ds [data-tab]',a=>a.map(x=>x.dataset.tab));
    assert.deepEqual(thuTu.filter(x=>['today','order','store','tiec','uu_dai','tuyen_dung'].includes(x)),['today','order','store','tiec','uu_dai','tuyen_dung'],'thứ tự anh duyệt');
    /* Giả như giỏ đã có bánh: thanh giỏ (z 50) hiện ở đáy màn, bảng mở phải nằm trên nó. */
    assert.equal(await p.evaluate(()=>{const b=document.querySelector('.bar');if(!b)return false;b.style.transform='none';b.style.visibility='visible';return true;}),true,'có thanh giỏ để thử');
    await p.tap('.mm-thanh'); await sleep(300);
    assert.equal(await p.$eval('#mmBang',e=>e.hidden),false,'bấm thanh mở bảng');
    assert.equal(await p.evaluate(()=>document.activeElement.className),'mm-dong','tiêu điểm vào nút Đóng');
    assert.equal(await p.evaluate(()=>getComputedStyle(document.documentElement).overflow),'hidden','khoá cuộn nền');
    const hop=await p.$eval('#mmBang',e=>{const b=e.getBoundingClientRect();return [b.left,b.top,b.width,b.height];});
    assert.deepEqual(hop,[0,0,390,844],'bảng phủ cả màn');
    assert.deepEqual(await p.evaluate(()=>[[195,4],[195,420],[195,838],[4,600],[386,600]].filter(([x,y])=>!document.elementFromPoint(x,y).closest('#mmBang'))),[],'không lớp nào (thanh giỏ, đầu trang) đè lên bảng');
    /* Máy tính: cột 560 px sát mép phải, cao cả màn, phần trang còn lại phủ tối. */
    const pc=await browser.newPage({viewport:{width:1440,height:900}}); await pc.route('**/*',r=>r.request().url().startsWith(url)?r.continue():r.abort());
    await pc.goto(url+'/web_moi/banh'); await pc.waitForSelector('.mm-thanh'); await sleep(400); await pc.click('.mm-thanh'); await sleep(300);
    assert.deepEqual(await pc.$eval('#mmBang',e=>{const b=e.getBoundingClientRect();return [b.left,b.top,b.width,b.height];}),[880,0,560,900],'máy tính: cột phải cao cả màn');
    assert.equal(await pc.evaluate(()=>!!document.elementFromPoint(1000,880).closest('#mmBang')),true,'máy tính: đáy cột không bị đè');
    await pc.close();
    assert.equal(await p.evaluate(()=>document.documentElement.scrollWidth),390,'390 không tràn ngang');
    const thap=await p.$$eval('#mmBang a,#mmBang button',a=>a.filter(x=>x.getBoundingClientRect().height<44).map(x=>x.textContent.trim()||x.className));
    assert.deepEqual(thap,[],'mọi nút, liên kết trong bảng cao từ 44');
    const nhoChu=await p.$$eval('#mmBang *',a=>a.filter(x=>x.childElementCount===0&&x.textContent.trim()&&parseFloat(getComputedStyle(x).fontSize)<13).map(x=>x.textContent.trim()));
    assert.deepEqual(nhoChu,[],'chữ từ 13');
    assert.equal(await p.$eval('#mmBang .mm-zalo',e=>e.href),'https://zalo.me/thevagabondsaigon');
    assert.ok(!/0931|tel:/.test(await p.content()),'trang không còn số điện thoại');
    await p.tap('#mmBang [data-tab="order"]'); await p.waitForURL(/#\/dat-truoc$/);
    assert.equal(await p.$eval('#mmBang',e=>e.hidden),true,'chọn mục thì bảng đóng');
    assert.match(await p.$eval('.mm-dang-ten',e=>e.textContent),/Đặt bánh ổ trước/);
    await p.tap('.mm-thanh'); await sleep(200); await p.keyboard.press('Escape'); await sleep(200);
    assert.equal(await p.$eval('#mmBang',e=>e.hidden),true,'Esc đóng bảng');
    assert.equal(await p.evaluate(()=>document.activeElement.id),'mmThanh','tiêu điểm về thanh');
    assert.notEqual(await p.evaluate(()=>getComputedStyle(document.documentElement).overflow),'hidden','mở lại cuộn nền');
    /* Cuộn xuống: thanh dính đầu màn. */
    await p.evaluate(()=>scrollTo(0,1400)); await sleep(300);
    assert.ok(Math.abs(await p.$eval('.mm-khung',e=>e.getBoundingClientRect().top))<1,'thanh dính đầu màn khi cuộn');
    /* Ảnh anh Việt 05/12: vòng báo chọn của nút Khách sỉ phải ôm sát viên 32 px, không vẽ vòng ngoài 44 px. */
    await p.evaluate(()=>scrollTo(0,0)); await p.focus('nav.dich-vu a[href="/dat-ban"]'); await p.keyboard.press('Tab');
    const v=await p.evaluate(()=>{const a=document.activeElement,s=getComputedStyle(a),b=getComputedStyle(a,'::before');return {chu:a.textContent,fv:a.matches(':focus-visible'),ol:s.outlineStyle,bw:b.borderTopWidth,inset:b.top};});
    assert.deepEqual(v,{chu:'Khách sỉ',fv:true,ol:'none',bw:'2px',inset:'6px'},'vòng báo chọn ôm sát viên');
    assert.deepEqual(loi,[]); await c.close();
  });
  await test('F46b v722 Codex #660: chữ liên kết Zalo trên trang Thành viên và trang đặt bánh cũ đổi theo nhãn nut_zalo (vgbApChu thật trong trình duyệt)',async()=>{
    const fs=require('node:fs'), path=require('node:path');
    const chuJs=fs.readFileSync(path.join(root,'vagabond/public/web_order/chu.js'),'utf8');
    for (const tep of ['vagabond/www/thanh-vien.html','vagabond/trang/banh.html']) {
      const p=await browser.newPage(); await p.route('**/*',r=>r.abort());
      const html=fs.readFileSync(path.join(root,tep),'utf8').replace(/<script[\s\S]*?<\/script>/g,'').replace(/\{\{[^}]*\}\}/g,'');
      await p.setContent(html); await p.addScriptTag({content:chuJs});
      const truoc=await p.$$eval('a[href*="zalo.me"]',a=>a.map(x=>x.textContent.trim()));
      assert.ok(truoc.length>0 && truoc.every(x=>x==='Zalo'),tep+': chữ mặc định '+JSON.stringify(truoc));
      await p.evaluate(()=>{window.vgbNhan={nut_zalo:'Nhắn Zalo đã sửa',zalo_ho_tro_dat_banh:'Hỗ trợ đã sửa'};window.vgbApChu();});
      const sau=await p.$$eval('a[href*="zalo.me"]',a=>a.map(x=>x.textContent.trim()));
      assert.deepEqual([...new Set(sau)],['Nhắn Zalo đã sửa'],tep+': mọi liên kết Zalo theo nhãn');
      await p.close();
    }
  });
  await test('F47 v658 Vé sự kiện: thẻ ô ngày, hết chỗ thì nút Hết vé, sheet chọn vé không vượt số chỗ còn, tạm tính đúng',async()=>{
    const c=await browser.newContext({viewport:{width:390,height:844},hasTouch:true,isMobile:true,timezoneId:'Asia/Ho_Chi_Minh'});
    await c.route('**/*',r=>r.request().url().startsWith(url)?r.continue():r.abort());
    const SK=[{id:'sk1',loai:'tiec',loai_su_kien:'tiec',hien:true,tieu_de:'Tiệc trà chiều',bat_dau:'2099-11-22',gio_bat_dau:'15:00',gio_ket_thuc:'17:00',gia_ve:'350000',so_ve:'10'},
      {id:'sk2',loai:'tiec',loai_su_kien:'dien_gia',hien:true,tieu_de:'Trò chuyện sô cô la',bat_dau:'2099-12-12',gio_bat_dau:'19:00',gio_ket_thuc:'21:00',gia_ve:'450000',so_ve:'12'},
      {id:'sk3',loai:'tiec',hien:true,tieu_de:'Đã qua',bat_dau:'2020-01-01',gia_ve:'1',so_ve:'5'},
      {id:'sk4',loai:'tiec',hien:false,tieu_de:'Nháp chưa đăng',bat_dau:'2099-12-30',gia_ve:'1',so_ve:'5'}];
    await c.route('**/*cong_khai*',async r=>{const f=await r.fetch();const d=await f.json();const m=d.message||d;m.khoi=(m.khoi||[]).filter(k=>k.loai!=='tiec').concat(SK);m.ve={sk1:7,sk2:12};await r.fulfill({response:f,body:JSON.stringify(d)});});
    const p=await c.newPage(); const loi=[]; p.on('pageerror',e=>loi.push(e.message));
    await p.goto(url+'/web_moi/banh#/ve-su-kien'); await p.waitForSelector('.vsk-the');
    assert.deepEqual(await p.$$eval('.vsk-the',a=>a.map(x=>x.dataset.vsk)),['sk1','sk2'],'sự kiện đã qua và đang ẩn không ra web');
    assert.match(await p.$eval('[data-vsk=sk2] .vsk-nut',e=>e.textContent+'|'+e.disabled),/Hết vé\|true/);
    assert.match(await p.$eval('[data-vsk=sk1] .vsk-ngay',e=>e.innerText.replace(/\s+/g,' ')),/Tháng 11 22/i);
    await p.locator('[data-vsk=sk1] .vsk-nut').click();
    for(let i=0;i<6;i++){const nut=p.locator('.vsk-dem button').nth(1); if(await nut.isDisabled())break; await nut.click();}
    assert.ok(await p.locator('.vsk-dem button').nth(1).isDisabled(),'nút thêm khoá khi đủ số chỗ còn');
    assert.equal(await p.$eval('.vsk-dem b',e=>e.textContent),'3','không chọn quá 3 chỗ còn');
    assert.match(await p.$eval('.vsk-tong b',e=>e.textContent),/1\.050\.000/);
    assert.equal(await p.evaluate(()=>document.documentElement.scrollWidth),390);
    assert.deepEqual(loi,[]); await c.close();
  });
  await test('F49 Codex #566 vòng 3: sheet chọn vé hiện đủ thông tin Marketing nhập (ảnh, địa điểm, hạn đăng ký, câu chuyện nhiều dòng, danh sách Bao gồm)',async()=>{
    const c=await browser.newContext({viewport:{width:390,height:844},hasTouch:true,isMobile:true,timezoneId:'Asia/Ho_Chi_Minh'});
    await c.route('**/*',r=>r.request().url().startsWith(url)?r.continue():r.abort());
    const SK=[{id:'sk9',loai:'tiec',loai_su_kien:'ra_mat',hien:true,tieu_de:'Ra mắt bánh mới',bat_dau:'2099-12-05',gio_bat_dau:'18:30',gio_ket_thuc:'20:00',gia_ve:'0',so_ve:'20',
      han_ban:'2099-12-03',dia_diem:'Tầng 2, 9 Trần Cao Vân, Quận 1',anh:'/files/ra-mat.jpg',mo_ta_anh:'Bàn bánh',
      noi_dung:'Dòng mở đầu ngắn.\nĐOẠN THỨ HAI CHỈ CÓ Ở NỘI DUNG ĐẦY ĐỦ',yeu_cau:'Bánh A\nBánh B\nTrà ô long'}];
    await c.route('**/*cong_khai*',async r=>{const f=await r.fetch();const d=await f.json();const m=d.message||d;m.khoi=(m.khoi||[]).filter(k=>k.loai!=='tiec').concat(SK);m.ve={};await r.fulfill({response:f,body:JSON.stringify(d)});});
    const p=await c.newPage(); const loi=[]; p.on('pageerror',e=>loi.push(e.message));
    await p.goto(url+'/web_moi/banh#/ve-su-kien'); await p.waitForSelector('.vsk-the');
    await p.locator('[data-vsk=sk9] .vsk-nut').click(); await p.waitForSelector('.vsk-sheet');
    const chu=await p.$eval('.vsk-sheet',e=>e.innerText);
    for(const x of ['Tầng 2, 9 Trần Cao Vân, Quận 1','03/12/2099','ĐOẠN THỨ HAI CHỈ CÓ Ở NỘI DUNG ĐẦY ĐỦ','Bánh A','Bánh B','Trà ô long']) assert.ok(chu.includes(x),'sheet thiếu: '+x);
    assert.equal(await p.$eval('.vsk-sheet img.vsk-sh-anh',e=>e.getAttribute('src')),'/files/ra-mat.jpg');
    assert.equal(await p.evaluate(()=>document.documentElement.scrollWidth),390);
    assert.deepEqual(loi,[]); await c.close();
  });
  await test('F50 anh Việt 14/11: ô nhập đang gõ sáng đúng viền của ô (không vẽ vòng lệch ra ngoài): ô trong sheet chọn vé và mọi ô nhập của trang',async()=>{
    const c=await browser.newContext({viewport:{width:390,height:844},hasTouch:true,isMobile:true,timezoneId:'Asia/Ho_Chi_Minh'});
    await c.route('**/*',r=>r.request().url().startsWith(url)?r.continue():r.abort());
    const SK=[{id:'sk7',loai:'tiec',loai_su_kien:'tiec',hien:true,tieu_de:'Tiệc thử',bat_dau:'2099-11-22',gia_ve:'1000',so_ve:'10'}];
    await c.route('**/*cong_khai*',async r=>{const f=await r.fetch();const d=await f.json();const m=d.message||d;m.khoi=(m.khoi||[]).filter(k=>k.loai!=='tiec').concat(SK);m.ve={};await r.fulfill({response:f,body:JSON.stringify(d)});});
    const p=await c.newPage();
    await p.goto(url+'/web_moi/banh#/ve-su-kien'); await p.waitForSelector('.vsk-the');
    await p.locator('[data-vsk=sk7] .vsk-nut').click(); await p.waitForSelector('.vsk-sheet input');
    await p.focus('.vsk-sheet input'); await p.keyboard.type('Lan');
    const o=await p.$eval('.vsk-sheet input',e=>{const s=getComputedStyle(e);return {ol:s.outlineStyle,bs:s.boxShadow,bc:s.borderTopColor};});
    assert.equal(o.ol,'none','không vẽ vòng outline cách ra ngoài');
    assert.match(o.bs,/inset/,'sáng viền phía trong ô');
    const quyTac=await p.evaluate(()=>[...document.styleSheets].flatMap(ss=>{try{return [...ss.cssRules].map(r=>r.cssText)}catch(e){return []}}).filter(t=>/input:not\(\[type="?checkbox"?\]\)/.test(t)&&/outline: none/.test(t)).length);
    assert.ok(quyTac>0,'luật chung cho mọi ô nhập có mặt');
    await c.close();
  });
  await test('F51 Codex #603: hộp Mẫu cờ và hộp Hỏi bỏ chiếc giữ con trỏ trong hộp, Tab quay vòng, Escape đóng hộp mà bảng vẫn mở, con trỏ về đúng nút đã mở',async()=>{
    const c=await browser.newContext({viewport:{width:390,height:844},timezoneId:'Asia/Ho_Chi_Minh'});
    await c.route('**/*',r=>r.request().url().startsWith(url)?r.continue():r.abort());
    const p=await c.newPage();const loi=[];p.on('pageerror',e=>loi.push(e.message));
    await p.goto(url+'/web_moi/banh#/banh/candle');await p.locator('#s-cta').waitFor({state:'visible'});
    await p.locator('#s-cta').click();await p.locator('#bar .go').click();
    await p.locator('#checkout.open').waitFor();
    const hien=()=>p.evaluate(()=>{const a=document.activeElement;return {id:a&&a.id,hop:a?(a.closest('#mauCo,#hoiBo')||{}).id||'':'',lop:a&&a.className}});
    /* Mẫu cờ: bấm hình cờ, con trỏ vào hộp, Tab và Shift+Tab không lọt ra bảng phía sau. */
    const nutMau=p.locator('.lc-mau').first();
    await nutMau.focus();await nutMau.press('Enter');
    await p.locator('#mauCo').waitFor({state:'visible'});
    assert.equal((await hien()).hop,'mauCo','mở hộp Mẫu cờ thì con trỏ vào hộp');
    for(let i=0;i<4;i++){await p.keyboard.press('Tab');assert.equal((await hien()).hop,'mauCo','Tab lần '+(i+1)+' vẫn trong hộp');}
    await p.keyboard.press('Shift+Tab');assert.equal((await hien()).hop,'mauCo','Shift+Tab vẫn trong hộp');
    await p.keyboard.press('Escape');await p.locator('#mauCo').waitFor({state:'hidden'});
    assert.equal(await p.locator('#checkout.open').count(),1,'Escape chỉ đóng hộp, bảng thanh toán vẫn mở');
    assert.match(String((await hien()).lop),/lc-mau/,'con trỏ về đúng hình cờ đã mở hộp');
    /* Hỏi bỏ chiếc: chiếc thứ hai có lời chúc, bấm Bớt 1 thì hộp hỏi lại; Escape là Giữ lại. */
    await p.getByRole('button',{name:'Thêm 1'}).first().click();
    await p.locator('.lc-the').nth(1).waitFor();
    await p.locator('.lc-the').nth(1).locator('.lc-o input').fill('Mừng sinh nhật');
    const bot=p.getByRole('button',{name:'Bớt 1'}).first();
    await bot.focus();await bot.press('Enter');
    await p.locator('#hoiBo').waitFor({state:'visible'});
    assert.equal((await hien()).hop,'hoiBo','mở hộp hỏi thì con trỏ vào hộp');
    for(let i=0;i<3;i++){await p.keyboard.press('Tab');assert.equal((await hien()).hop,'hoiBo','Tab vẫn trong hộp hỏi');}
    await p.keyboard.press('Escape');await p.locator('#hoiBo').waitFor({state:'hidden'});
    assert.equal(await p.locator('#checkout.open').count(),1,'Escape ở hộp hỏi không đóng bảng thanh toán');
    assert.equal(await p.locator('.lc-the').count(),2,'Escape là Giữ lại, chiếc thứ hai còn nguyên');
    assert.equal(await p.evaluate(()=>document.activeElement&&document.activeElement.getAttribute('aria-label')),'Bớt 1','con trỏ về nút Bớt 1');
    assert.deepEqual(loi,[]);
    await c.close();
  });
  await test('F52 v681 ảnh trên trang đổi ở trình biên tập: mẫu cờ và thiệp nhỏ hiện ảnh Marketing tải lên, ảnh lạ không lọt',async()=>{
    const c=await browser.newContext({viewport:{width:390,height:844},timezoneId:'Asia/Ho_Chi_Minh'});
    await c.route('**/*',r=>r.request().url().startsWith(url)?r.continue():r.abort());
    const p=await c.newPage();
    await p.route('**/api/method/vagabond.noi_dung_web.cong_khai*',async r=>{
      const d=await (await r.fetch()).json();
      Object.assign(d.message.nhan,{anh_co_mau:'/files/co-moi.webp',anh_thiep_nho:'/files/thiep-moi.png',anh_pk_hop_banh:'https://la.example/x.png'});
      return r.fulfill({json:d});
    });
    await p.goto(url+'/web_moi/banh#/banh/candle');await p.locator('#s-cta').waitFor({state:'visible'});
    assert.doesNotMatch(await p.locator('#s-acc img').first().getAttribute('src'),/la\.example/,'link ngoài không lọt vào ảnh Hộp bánh');
    await p.locator('#s-cta').click();await p.locator('#bar .go').click();await p.locator('#checkout.open').waitFor();
    assert.match(await p.locator('.lc-mau img').first().getAttribute('src'),/\/files\/co-moi\.webp$/);
    await p.getByRole('radio',{name:'Cần thiệp',exact:true}).first().click();
    assert.match(await p.locator('[data-thiep="nho"] .th-anh img').first().getAttribute('src'),/\/files\/thiep-moi\.png$/);
    await p.locator('.lc-mau').first().click();await p.locator('#mauCo').waitFor({state:'visible'});
    assert.match(await p.locator('#mauCo .mc-anh').getAttribute('src'),/\/files\/co-moi\.webp$/);
    await c.close();
  });
  await test('F53 v682 thẻ Thành viên: gõ từng số con trỏ tự sang ô kế, xoá lùi về ô trước, Đổi số đưa con trỏ về ô số điện thoại; đổi số thì mất xác thực',async()=>{
    const c=await browser.newContext({viewport:{width:390,height:844},timezoneId:'Asia/Ho_Chi_Minh'});
    await c.route('**/*',r=>r.request().url().startsWith(url)?r.continue():r.abort());
    const p=await c.newPage();let phien='';
    await p.route('**/api/method/vagabond.don_hang.xem_uu_dai*',r=>{const d=JSON.parse(JSON.parse(r.request().postData()||'{}').don||'{}');const so=String(d.dien_thoai||'').replace(/\D/g,'');
      return r.fulfill({json:{message:{ok:1,giam:0,ap:[],don_dau:{giam:50000,toi_thieu:300000,trang_thai:'khong',ap_dung:0,bo_ma:0},khach:{da_dat:1,xac_thuc:phien===so?1:0},diem:phien===so?{trang_thai:'dung_duoc',so_du:900,toi_da:300,tien_toi_da:300000,dung:0,tien:0}:{trang_thai:'can_xac_thuc'}}}});});
    await p.route('**/api/method/vagabond.thanh_vien.gui_ma*',r=>r.fulfill({json:{message:{ok:1}}}));
    await p.route('**/api/method/vagabond.thanh_vien.xac_thuc*',r=>{const b=JSON.parse(r.request().postData()||'{}');phien=String(b.sdt);return r.fulfill({json:{message:{ok:1}}});});
    await p.goto(url+'/web_moi/banh#/banh/candle');await p.locator('#s-cta').waitFor({state:'visible'});
    await p.locator('#s-cta').click();await p.locator('#bar .go').click();await p.locator('#checkout.open').waitFor();
    await p.locator('#f-phone').fill('0909111222');
    await p.locator('#theTv').waitFor({state:'visible',timeout:8000});
    assert.match(await p.locator('#theTv').innerText(),/Chào mừng quý khách quay lại/);
    await p.locator('#ddGuiMa').click();await p.locator('#ddMa').waitFor({state:'visible'});
    await p.locator('#ddMa').focus();await p.keyboard.type('12');
    assert.equal(await p.evaluate(()=>document.activeElement.id),'ddMa3','gõ 2 số thì con trỏ ở ô 3');
    await p.keyboard.press('Backspace');
    assert.equal(await p.evaluate(()=>document.activeElement.id),'ddMa2','xoá lùi về ô 2');
    assert.equal(await p.locator('#ddMa2').inputValue(),'');
    await p.locator('#ddDoiSo').click();
    assert.equal(await p.evaluate(()=>document.activeElement.id),'f-phone','Đổi số: con trỏ về ô số');
    assert.equal(await p.locator('#ddMa').count(),0);
    await p.locator('#ddGuiMa').click();await p.locator('#ddMa').waitFor({state:'visible'});
    await p.locator('#ddMa').fill('123456');
    await p.waitForFunction(()=>document.querySelector('#theTv.tv-xac'),null,{timeout:8000});
    await p.locator('#dvDung').waitFor({state:'visible',timeout:8000});
    assert.equal(await p.locator('#dvDung').getAttribute('role'),'switch');
    assert.equal(await p.locator('#dvDung').getAttribute('aria-checked'),'false');
    await p.locator('#f-phone').fill('0909111333');
    await p.waitForFunction(()=>{const t=document.querySelector('#theTv');return t&&!t.classList.contains('tv-xac')},null,{timeout:8000});
    assert.equal(await p.locator('#dvDung').count(),0,'đổi số: không còn công tắc điểm của số cũ');
    await c.close();
  });
  await test('F48 v658 Vé sự kiện: trả lời muộn của sự kiện A không hiện mã vé ở sheet sự kiện B; mở lại A thấy đúng mã',async()=>{
    const c=await browser.newContext({viewport:{width:390,height:844},hasTouch:true,isMobile:true,timezoneId:'Asia/Ho_Chi_Minh'});
    await c.route('**/*',r=>r.request().url().startsWith(url)?r.continue():r.abort());
    const SK=[{id:'a1',loai:'tiec',hien:true,tieu_de:'Sự kiện A',bat_dau:'2099-11-22',gia_ve:'100000',so_ve:'10'},
      {id:'b2',loai:'tiec',loai_su_kien:'ra_mat',hien:true,tieu_de:'Sự kiện B',bat_dau:'2099-11-23',gia_ve:'0',so_ve:'10'}];
    await c.route('**/*cong_khai*',async r=>{const f=await r.fetch();const d=await f.json();const m=d.message||d;m.khoi=(m.khoi||[]).filter(k=>k.loai!=='tiec').concat(SK);m.ve={};await r.fulfill({response:f,body:JSON.stringify(d)});});
    let tha; const cho=new Promise(r=>{tha=r;});
    await c.route('**/vagabond.tiec_web.dang_ky*',async r=>{await cho;await r.fulfill({json:{message:{ok:1,ma:'AAAA1111'}}});});
    const p=await c.newPage(); const loi=[]; p.on('pageerror',e=>loi.push(e.message));
    await p.goto(url+'/web_moi/banh#/ve-su-kien'); await p.waitForSelector('.vsk-the');
    await p.locator('[data-vsk=a1] .vsk-nut').click();
    await p.fill('.vsk-o input[autocomplete=name]','Lan'); await p.fill('.vsk-o input[autocomplete=tel]','0909123456');
    await p.locator('.vsk-form button[type=submit]').click(); await sleep(200);
    await p.locator('.vsk-dong').click();
    await p.locator('[data-vsk=b2] .vsk-nut').click();
    tha(); await sleep(400);
    assert.equal(await p.locator('.vsk-ma').count(),0,'sheet B không hiện mã vé của A');
    assert.equal(await p.locator('.vsk-bao').innerText(),'','sheet B không hiện câu báo của A');
    await p.locator('.vsk-dong').click(); await p.locator('[data-vsk=a1] .vsk-nut').click();
    assert.equal(await p.locator('.vsk-ma').innerText(),'AAAA1111','mở lại A thấy đúng mã vé');
    assert.deepEqual(loi,[]); await c.close();
  });
  await test('F60 v692 đường gọn trên tên miền khách: link cũ /banh#/x tự đổi, giữ chuỗi hỏi, Back và tải lại đúng màn',async()=>{
    const KH='http://thevagabondpatisserie.com';
    const c=await browser.newContext({viewport:{width:390,height:844},timezoneId:'Asia/Ho_Chi_Minh'});
    /* Mọi yêu cầu tới tên miền khách chuyển về máy thử, kèm X-Vgb-Host; nơi khác chặn. */
    await c.route('**/*',async r=>{
      const u=r.request().url();
      if(u.startsWith(url)) return r.continue();
      if(!u.startsWith(KH+'/')) return r.abort();
      /* Đóng ngữ cảnh lúc ảnh còn đang tải thì bỏ qua, không làm nổ cả bộ ca. */
      try{ const f=await r.fetch({url:url+u.slice(KH.length),headers:{...r.request().headers(),'x-vgb-host':'thevagabondpatisserie.com'}});
        await r.fulfill({response:f}); }catch(e){ try{ await r.abort(); }catch(e2){} }
    });
    const p=await c.newPage(); const loi=[]; p.on('pageerror',e=>loi.push(e.message));
    const dangO=async(duong,id)=>{
      await p.waitForFunction(([d,i])=>location.pathname===d&&!location.hash&&document.getElementById(i)&&!document.getElementById(i).hidden,[duong,id],{timeout:8000});
    };
    await p.goto(KH+'/banh?utm_source=zalo#/tuyen-dung');
    await dangO('/tuyen-dung','tuyen_dung');
    assert.equal(new URL(p.url()).search,'?utm_source=zalo','giữ chuỗi hỏi của link cũ');
    assert.doesNotMatch(p.url(),/banh#/);
    await p.goto(KH+'/banh#/uu-dai'); await dangO('/uu-dai','uu_dai');
    /* Bấm sang màn khác bằng Vành: đường gọn, không có #; Back về đúng màn cũ; tải lại giữ màn. */
    await p.locator('.mm-ds [data-tab="tuyen_dung"]').dispatchEvent('click');
    await dangO('/tuyen-dung','tuyen_dung');
    await p.goBack(); await dangO('/uu-dai','uu_dai');
    await p.reload(); await dangO('/uu-dai','uu_dai');
    /* Mở thẳng đường gọn (link mới) và trang chủ. */
    await p.goto(KH+'/tuyen-dung'); await dangO('/tuyen-dung','tuyen_dung');
    await p.goto(KH+'/banh'); await p.waitForFunction(()=>location.pathname==='/'&&!location.hash,null,{timeout:8000});
    /* Thẻ <a> trỏ màn dùng href gọn để Sao chép liên kết ra link gọn. */
    const hrefs=await p.evaluate(()=>Array.from(document.querySelectorAll('a[href]'),a=>a.getAttribute('href')).filter(h=>/^#\//.test(h)));
    assert.deepEqual(hrefs,[],'không còn href #/ trên tên miền khách');
    assert.deepEqual(loi,[]); await c.unrouteAll({behavior:'ignoreErrors'}); await c.close();
  });
  await test('F61 v693 tab ẩn không hỏi máy chủ theo nhịp; mở lại thì đọc ngay một lượt',async()=>{
    const c=await browser.newContext({viewport:{width:390,height:844},timezoneId:'Asia/Ho_Chi_Minh'});
    await c.route('**/*',r=>r.request().url().startsWith(url)?r.continue():r.abort());
    const p=await c.newPage(); await p.clock.install();
    const dem={ton:0,quay:0}; p.on('request',q=>{const u=q.url(); if(/co_the_ban_hom_nay/.test(u))dem.ton++; if(/con_tren_quay_web/.test(u))dem.quay++;});
    await p.goto(url+'/web_moi/banh#/'); await p.waitForFunction(()=>document.querySelector('#bar'),null,{timeout:8000});
    await p.clock.runFor(1000);
    const dau={...dem}; assert.deepEqual(dau,{ton:1,quay:1},'lúc mở trang: đọc đúng một lượt mỗi loại');
    /* Mười phút tab hiện: mỗi phút đúng một lượt (một bộ hẹn giờ, không lượt trùng). */
    await p.clock.runFor(10*60000);
    assert.ok(dem.ton-dau.ton>=9&&dem.ton-dau.ton<=10,'tab hiện 10 phút: 9 tới 10 lượt tồn, được '+(dem.ton-dau.ton));
    assert.ok(dem.quay-dau.quay>=9&&dem.quay-dau.quay<=10,'tab hiện 10 phút: 9 tới 10 lượt quầy, được '+(dem.quay-dau.quay));
    const an=v=>p.evaluate(h=>{Object.defineProperty(document,'hidden',{configurable:true,get:()=>h});Object.defineProperty(document,'visibilityState',{configurable:true,get:()=>h?'hidden':'visible'});document.dispatchEvent(new Event('visibilitychange'));},v);
    await an(true); const truoc={...dem};
    await p.clock.runFor(5*60000);
    assert.deepEqual(dem,truoc,'tab ẩn năm phút: không gọi máy chủ');
    await an(false); await an(false); await p.clock.runFor(500);
    assert.equal(dem.ton,truoc.ton+1,'mở lại: đọc tồn ngay đúng một lượt dù sự kiện hiện lại đến hai lần'); assert.equal(dem.quay,truoc.quay+1,'mở lại: đọc quầy ngay đúng một lượt');
    await p.clock.runFor(30000);
    assert.deepEqual([dem.ton,dem.quay],[truoc.ton+1,truoc.quay+1],'vừa đọc lúc hiện lại thì nhịp kế không gửi trùng');
    await c.unrouteAll({behavior:'ignoreErrors'}); await c.close();
  });
  await test('F62 v695 chữ web: không chữ nào dưới 13 px ở các màn chính, Tại quầy dùng Qualy, nút Xem giỏ đủ chữ, thẻ Đã thêm mới',async()=>{
    const c=await browser.newContext({viewport:{width:390,height:844},timezoneId:'Asia/Ho_Chi_Minh'});
    await c.route('**/*',r=>r.request().url().startsWith(url)?r.continue():r.abort());
    /* Tên quầy và món giả; tên dài đủ để nút Xem giỏ bị ép nếu thanh giỏ co sai. */
    await c.route('**/api/method/vagabond.kiem_kho.con_tren_quay_web*',r=>r.fulfill({json:{message:{quay:[
      {ma:'TCV',ten:'Quầy fixture',mon:[
        {ma:'M1',ten:'Bánh mẫu nhân kem rất dài, Full size',nhom:'Bánh lạnh',gia:100000,con:26,giao:1,mo_ta:'Vỏ giòn, nhân kem mẫu.'},
        {ma:'M2',ten:'Bánh mẫu thứ hai, Mini size',nhom:'Bánh lạnh',gia:40000,con:4,giao:1}]}]}}}));
    const p=await c.newPage(); const loi=[]; p.on('pageerror',e=>loi.push(e.message));
    const nhoHon13=()=>p.evaluate(()=>{const o=[];for(const e of document.querySelectorAll('body *')){
      const st=getComputedStyle(e); if(st.display==='none'||st.visibility==='hidden') continue;
      const r=e.getBoundingClientRect(); if(!r.width||!r.height) continue;
      if([...e.childNodes].some(n=>n.nodeType===3&&n.textContent.trim())&&parseFloat(st.fontSize)<13) o.push((e.className||e.tagName)+' '+st.fontSize);}
      return o;});
    for(const man of ['#/','#/dat-truoc','#/in-season','#/uu-dai','#/tuyen-dung']){
      await p.goto(url+'/web_moi/banh'+man); await p.waitForTimeout(400);
      assert.deepEqual(await nhoHon13(),[],'màn '+man+' có chữ dưới 13 px');
    }
    await p.goto(url+'/web_moi/banh#/in-store'); await p.waitForTimeout(400);
    const ff=await p.locator('#storeBody .gb-mon-chu>b').first().evaluate(e=>getComputedStyle(e).fontFamily);
    assert.match(ff,/Qualy/,'tên món Tại quầy dùng Qualy như các màn khác');
    const nut=p.locator('#storeBody .gb-cong'); await nut.nth(0).click(); await nut.nth(1).click();
    const toast=p.locator('#toast'); await p.waitForFunction(()=>document.querySelector('#toast').classList.contains('on'));
    const tst=await toast.evaluate(e=>{const s=getComputedStyle(e);return {nen:s.backgroundColor,vien:s.borderTopColor,bo:parseFloat(s.borderTopLeftRadius),ff:s.fontFamily,co:parseFloat(s.fontSize)};});
    assert.notEqual(tst.nen,'rgb(79, 219, 242)','thẻ Đã thêm không còn khối nền xanh cũ');
    assert.equal(tst.vien,'rgb(79, 219, 242)'); assert.ok(tst.bo>=20); assert.match(tst.ff,/Qualy/); assert.ok(tst.co>=13);
    await p.waitForSelector('#gbBar.on');
    const go=await p.locator('#gbXemGio').evaluate(b=>{const s=b.querySelector('span:not(.vt-so)'),v=b.querySelector('.vt-so');
      const rs=s.getBoundingClientRect(),rv=v.getBoundingClientRect();return {chu:s.innerText,tran:s.scrollWidth>s.clientWidth+1,de:rs.right>rv.left+1,co:parseFloat(getComputedStyle(b).fontSize)};});
    assert.equal(go.tran,false,'chữ Xem giỏ bị cắt'); assert.equal(go.de,false,'vòng số đè lên chữ Xem giỏ');
    assert.match(go.chu,/xem giỏ/i); assert.ok(go.co>=16);
    assert.deepEqual(await nhoHon13(),[],'màn Tại quầy có chữ dưới 13 px');
    /* v693 (ảnh anh Việt 26/11): bảng Đặt giao, mỗi ô nhập phải có nhãn nhìn thấy (ô không có chữ gợi ý). */
    await p.locator('#gbXemGio').click(); await p.waitForTimeout(500);
    const oNhap=await p.evaluate(()=>[...document.querySelectorAll('.gb-sheet .fld')].filter(f=>{const i=f.querySelector('input,textarea');return i&&i.offsetParent&&getComputedStyle(i).visibility==='visible'&&i.closest('.gb-sheet').getBoundingClientRect().width>0&&getComputedStyle(i.closest('.gb-sheet')).visibility==='visible';}).map(f=>{const l=f.querySelector('label');const r=l&&l.getBoundingClientRect();return {id:f.querySelector('input,textarea').id,nhan:l?l.innerText.trim():'',cao:r?r.height:0};}));
    assert.ok(oNhap.length>=3,'bảng Đặt giao có ô nhập');
    for(const o of oNhap){ assert.ok(o.nhan&&o.cao>0,'ô '+o.id+' mất nhãn'); }
    assert.deepEqual(loi,[]); await c.close();
  });
  await test('F63 v696 tab In season mùa Giáng sinh: gộp size, đồ kèm theo size, sốt tối đa 2 hũ, giỏ Panettone không dĩa nĩa không cờ, lịch thứ 2 4 6 trước 3 ngày, máy chủ từ chối ngày sai',async()=>{
    /* Dữ liệu GIẢ của cong_cu/xem_thu_web_vue.py (mua_noel), ngày kết thúc mùa = hôm nay + 40 ngày. */
    const c=await browser.newContext({viewport:{width:390,height:844},timezoneId:'Asia/Ho_Chi_Minh'});
    await c.route('**/*',r=>r.request().url().startsWith(url)?r.continue():r.abort());
    await c.route('**/api/method/vagabond.mua_vu.hang_theo_mua*',r=>r.continue({url:url+'/api/method/vagabond.mua_vu.hang_theo_mua?vgb_mua=noel'}));
    const p=await c.newPage(); const loi=[]; p.on('pageerror',e=>loi.push(e.message));
    await p.goto(url+'/web_moi/banh#/in-season'); await p.locator('#muaLuoi .card').first().waitFor();
    assert.equal(await p.locator('#muaLuoi .card').count(),4,'6 mã thành 4 thẻ');
    const the=p.locator('#muaLuoi [data-nhom="classic-panettone"]');
    assert.match(await the.innerText(),/từ\s*320\.000/i); assert.match(await the.innerText(),/Bánh lớn 680gr/i); assert.match(await the.innerText(),/Bánh Mini 250gr/i);
    assert.equal(await p.locator('#muaLuoi .card-o').filter({has:the}).locator('.c-them').count(),0,'thẻ nhiều size không có nút thêm nhanh');
    assert.equal(await p.locator('#muaLuoi .card-o').filter({has:p.locator('[data-nhom="NOELKH01"]')}).locator('.c-them').count(),1,'hàng mùa thường vẫn thêm nhanh');
    assert.match(await p.locator('#muaLuat').innerText(),/Panettone: nhận thứ 2, thứ 4, thứ 6, đặt trước ít nhất 3 ngày · Bûche: đặt trước ít nhất 2 ngày/);
    assert.match(await p.locator('#muaLuoi [data-nhom="saigonettone"]').innerText(),/Bánh Mini 250gr · Tạm hết/i,'size hết ghi rõ bằng chữ');
    const chuTab=await p.evaluate(()=>Math.min(...[...document.querySelectorAll('#season .mua-hd *, #muaLuoi *')].filter(e=>e.children.length===0&&e.textContent.trim()&&e.offsetParent).map(e=>parseFloat(getComputedStyle(e).fontSize))));
    assert(chuTab>=13,'chữ nhỏ nhất của tab '+chuTab);
    assert.equal(await p.evaluate(()=>document.documentElement.scrollWidth>document.documentElement.clientWidth+1),false,'tab không tràn ngang ở 390 px');
    await the.click(); await p.locator('#sheetMua.open').waitFor();
    assert.equal(await p.locator('#sm-sizes .size').count(),2);
    assert.match(await p.locator('#sm-desc').innerText(),/men tự nhiên/i);
    assert.match(await p.locator('#sm-layers').innerText(),/Nguyên liệu/i);
    assert.match(await p.locator('#sm-di-ung').innerText(),/Gluten/); assert.match(await p.locator('#sm-bao-quan').innerText(),/7 ngày/);
    assert.match(await p.locator('#sm-acc').innerText(),/Hộp màu nâu champagne/); assert.match(await p.locator('#sm-acc').innerText(),/Thiệp Giáng sinh/);
    assert.equal(await p.locator('#sm-acc img').count(),0,'chưa có ảnh thì hiện chữ, không dùng ảnh mẫu');
    await p.locator('#sm-sizes [data-ma="NOELPA02"]').click();
    assert.match(await p.locator('#sm-acc').innerText(),/Hộp màu xanh turquoise/);
    assert.match(await p.locator('#sm-luat').innerText(),/thứ 2, thứ 4, thứ 6/);
    const cong=ma=>p.locator(`#sm-sot [data-sot="${ma}"] .sl-vien button`).last();
    await cong('NOELSO01').click(); await cong('NOELSO01').click();
    assert(await cong('NOELSO03').isDisabled(),'đủ 2 hũ thì khoá nút thêm của mọi sốt');
    assert.match(await p.locator('#sm-sot-du').innerText(),/đủ 2 hũ/);
    assert.match(await p.locator('#sm-sot [data-sot="NOELSO03"]').innerText(),/Miễn phí/);
    assert.match(await p.locator('#sm-cta').innerText(),/410\.000/,'320.000 + 2 hũ 45.000');
    /* Chuẩn chạm: nút size, nút cộng trừ, nút thêm cao từ 44 px; chữ trong sheet từ 13 px; không tràn ngang. */
    const do1=await p.evaluate(()=>{const s=document.querySelector('#sheetMua');
      const nut=[...s.querySelectorAll('button')].filter(b=>b.offsetParent).map(b=>Math.round(b.getBoundingClientRect().height));
      const chu=[...s.querySelectorAll('*')].filter(e=>e.children.length===0&&e.textContent.trim()&&e.offsetParent).map(e=>parseFloat(getComputedStyle(e).fontSize));
      return {nut:Math.min(...nut),chu:Math.min(...chu),tran:s.scrollWidth>s.clientWidth+1};});
    assert(do1.nut>=44,'nút thấp nhất '+do1.nut); assert(do1.chu>=13,'chữ nhỏ nhất '+do1.chu); assert.equal(do1.tran,false);
    await p.locator('#sm-plus').click(); await p.locator('#sm-plus').click(); await p.locator('#sm-plus').click();
    assert.equal(await p.locator('#sm-qty').innerText(),'3','size Mini còn 3: không vượt');
    await p.locator('#sm-minus').click(); await p.locator('#sm-minus').click();
    await p.locator('#sm-cta').click(); await p.waitForURL(/#\/in-season$/);
    await p.locator('#bar .go').click(); await p.locator('#checkout.open').waitFor();
    assert.match(await p.locator('#cartList').innerText(),/Classic Panettone · Bánh Mini 250gr/);
    assert.match(await p.locator('#cartList').innerText(),/Sốt Trứng Muối × 2/);
    assert.match(await p.locator('#cartList').innerText(),/Hộp màu xanh turquoise/);
    assert.equal(await p.locator('#c-dc').count(),0,'giỏ Panettone không có mục dụng cụ ăn');
    assert.equal((await p.locator('#c-loi-chuc').innerText()).replace(/\s+/g,' ').trim().toLowerCase(),'02 thiệp');
    assert.doesNotMatch(await p.locator('.lc-ds').innerText(),/cờ/i,'không có cờ lời chúc');
    await p.locator('[data-thiep-mua="panettone"]').waitFor();
    assert.equal(await p.locator('.lc-ds .th-luoi').count(),0,'không chọn loại thiệp, chỉ thiệp miễn phí');
    /* Lịch: mọi ngày còn sáng là thứ 2, 4, 6 và cách hôm nay từ 3 ngày; có 41 ô tới ngày kết thúc mùa. */
    const lich=await p.evaluate(()=>[...document.querySelectorAll('#c-days .day')].map((b,i)=>{const d=new Date();d.setHours(0,0,0,0);d.setDate(d.getDate()+i);return {i,thu:d.getDay(),off:b.classList.contains('off'),on:b.classList.contains('on')};}));
    assert.equal(lich.length,41);
    const sang=lich.filter(x=>!x.off);
    assert(sang.length>=15&&sang.every(x=>x.i>=3&&[1,3,5].includes(x.thu)),'ngày sáng sai luật: '+JSON.stringify(sang.slice(0,5)));
    assert(lich.filter(x=>x.i>=3&&[1,3,5].includes(x.thu)).every(x=>!x.off),'ngày đúng luật phải sáng');
    assert.equal(lich.find(x=>x.on).i,sang[0].i,'ngày tự chọn là ngày hợp lệ gần nhất');
    const mo=lich.find(x=>x.off&&x.i>3);
    await p.locator('#c-days .day').nth(mo.i).click();
    assert.equal(await p.locator('#c-days .day.on').count(),1); assert.equal((await p.evaluate(()=>[...document.querySelectorAll('#c-days .day')].findIndex(b=>b.classList.contains('on')))),sang[0].i,'bấm ngày mờ không đổi ngày');
    assert.match(await p.locator('#c-prep').innerText(),/Panettone chỉ nhận thứ 2, thứ 4, thứ 6 và cần đặt trước ít nhất 3 ngày/);
    /* Máy chủ từ chối ngày (đồng hồ hoặc cài đặt phía máy chủ khác): hiện câu máy chủ, mở lại lịch, giữ giỏ. */
    const gui=[];
    await p.route('**/api/method/vagabond.don_hang.tao_don',r=>{gui.push(JSON.parse(r.request().postDataJSON().don));return r.fulfill({json:{message:{ok:0,ly_do:'ngay_mua_vu',nhac:['Panettone chỉ nhận thứ 2, thứ 4, thứ 6 (máy chủ).']}}});});
    await p.locator('#c-days .day').nth(sang[1].i).click(); await p.locator('#c-slots button:not([disabled])').first().click();
    await p.locator('#m-pick').click(); await p.locator('#pickList button').first().click();
    await p.locator('#f-name').fill('KHÁCH THỬ F61'); await p.locator('#f-phone').fill('0900000061');
    await p.locator('#c-dongy').click(); await p.locator('#btnSend').click();
    await p.waitForFunction(()=>document.querySelector('#sendHint').innerText.includes('(máy chủ)'));
    assert.equal(gui.length,1);
    assert.deepEqual(gui[0].items.map(h=>[h.variation_id,h.quantity]),[['NOELPA02',1],['NOELSO01',2]],'mỗi size một dòng, sốt là dòng riêng, không dĩa nĩa');
    assert.deepEqual(gui[0].chiec.map(x=>[x.ma,x.co,x.thiep]),[['NOELPA02',false,'nho']]);
    assert.match(gui[0].note_print,/Classic Panettone Bánh Mini 250gr/); assert.doesNotMatch(gui[0].note_print,/cờ/i); assert.match(gui[0].note_print,/thiệp Giáng sinh/);
    await p.locator('#c-days').waitFor(); assert.match(await p.locator('#cartList').innerText(),/Classic Panettone/);
    /* Bûche: có cờ lời chúc, có dụng cụ ăn, có Mua thêm phụ kiện; đơn trộn theo lịch Panettone. */
    await p.goto(url+'/web_moi/banh#/in-season/NOELBU01'); await p.locator('#sheetMua.open').waitFor();
    assert.match(await p.locator('#sm-acc').innerText(),/Hộp Bûche/); assert.equal(await p.locator('#sm-sot').count(),0); assert.equal(await p.locator('#sm-phu-kien').count(),1);
    await p.locator('#sm-cta').click(); await p.waitForURL(/#\/in-season$/); await p.locator('#bar .go').click(); await p.locator('#checkout.open').waitFor();
    assert.equal(await p.locator('#c-dc').count(),1,'có Bûche thì có mục dụng cụ ăn');
    assert.match(await p.locator('.lc-ds').innerText(),/Cờ cắm lời chúc/i); await p.locator('[data-thiep-mua="buche"]').waitFor();
    assert.match(await p.locator('#c-prep').innerText(),/cả Panettone và Bûche/);
    assert.deepEqual(loi,[]); await c.unrouteAll({behavior:'ignoreErrors'}); await c.close();
  });
  await test('F64 v697 Kèm theo mỗi bánh theo thẻ Bánh: Bûche có nến xoắn, dao gỗ, cờ cắm; Panettone lớn và Mini mỗi size một túi; Marketing chọn riêng theo size hay bỏ hết thì trang, giỏ theo đúng',async()=>{
    /* Dữ liệu GIẢ của cong_cu/xem_thu_web_vue.py (mua_noel và bánh đặt trước CANDLE); ô kem_theo gắn bằng chặn phản hồi. */
    const c=await browser.newContext({viewport:{width:390,height:844},timezoneId:'Asia/Ho_Chi_Minh'});
    await c.route('**/*',r=>r.request().url().startsWith(url)?r.continue():r.abort());
    let kemPan=null, kemBu=null, kemCandle;
    await c.route('**/api/method/vagabond.mua_vu.hang_theo_mua*',async r=>{
      const d=await (await r.fetch({url:url+'/api/method/vagabond.mua_vu.hang_theo_mua?vgb_mua=noel'})).json();
      (d.message.nhom||[]).forEach(g=>{ if(g.ten==='Classic Panettone') g.kem_theo=kemPan; if(g.loai==='buche') g.kem_theo=kemBu; });
      return r.fulfill({json:d});
    });
    await c.route('**/api/method/vagabond.kiem_banh.co_the_ban_hom_nay*',async r=>{
      const d=await (await r.fetch()).json();
      d.message.dat_truoc.nhom.forEach(g=>{ if(g.ten==='CANDLE'){ Object.assign(g,{mo_ta:'Mô tả thẻ Bánh',tang:['Vỏ - shell'],tu_web:1}); if(kemCandle!==undefined) g.kem_theo=kemCandle; } });
      return r.fulfill({json:d});
    });
    const p=await c.newPage(); const loi=[]; p.on('pageerror',e=>loi.push(e.message));
    const kem=async()=>(await p.locator('#sm-acc li').evaluateAll(ds=>ds.map(x=>x.dataset.kem)));
    /* 1. Chưa chọn: bộ mặc định. */
    await p.goto(url+'/web_moi/banh#/in-season/NOELBU01'); await p.locator('#sheetMua.open').waitFor();
    assert.deepEqual(await kem(),['hop_buche','tui_buche','thiep_buche','dao_go','nen_xoan','co_cam'],'Bûche có nến xoắn, dao gỗ, cờ cắm');
    assert.match(await p.locator('#sm-acc').innerText(),/Nến xoắn[\s\S]*Cờ cắm in lời chúc/);
    assert.equal(await p.locator('#sm-acc img').count(),3,'đồ có ảnh có sẵn (dao, nến, cờ) hiện ảnh; hộp, túi, thiệp chưa có ảnh hiện chữ');
    await p.goto(url+'/web_moi/banh#/in-season/classic-panettone'); await p.locator('#sheetMua.open').waitFor();
    assert.deepEqual(await kem(),['hop_pan_lon','tui_pan_lon','thiep_noel']);
    await p.locator('#sm-sizes [data-ma="NOELPA02"]').click();
    assert.deepEqual(await kem(),['hop_pan_mini','tui_pan_mini','thiep_noel'],'Mini có túi riêng');
    assert.match(await p.locator('#sm-acc').innerText(),/Túi Panettone Mini/);
    /* 2. Marketing chọn riêng theo size, bỏ hết đồ kèm của Bûche. */
    kemPan=[{ma:'thiep_noel',size:''},{ma:'dao_go',size:'NOELPA02'},{ma:'la_khong_co',size:''}]; kemBu=[];
    await p.goto(url+'/web_moi/banh#/'); await p.reload(); await p.goto(url+'/web_moi/banh#/in-season/classic-panettone'); await p.locator('#sheetMua.open').waitFor();
    assert.deepEqual(await kem(),['thiep_noel'],'bánh lớn chỉ thiệp; mã lạ không hiện');
    await p.locator('#sm-sizes [data-ma="NOELPA02"]').click();
    assert.deepEqual(await kem(),['thiep_noel','dao_go'],'Mini có thêm dao gỗ');
    await p.locator('#sm-cta').click(); await p.waitForURL(/#\/in-season$/);
    await p.locator('#bar .go').click(); await p.locator('#checkout.open').waitFor();
    assert.match(await p.locator('#cartList').innerText(),/Đã gồm: Thiệp Giáng sinh, Dao gỗ cắt bánh/,'giỏ theo đúng đồ kèm của size');
    await p.goto(url+'/web_moi/banh#/in-season/NOELBU01'); await p.locator('#sheetMua.open').waitFor();
    assert.equal(await p.locator('#sm-acc').count(),0,'bỏ hết đồ kèm thì không hiện mục Kèm theo mỗi bánh');
    /* 3. Bánh thường có thẻ Bánh: chưa chọn thì bộ có sẵn; chọn riêng thì theo thẻ; bỏ hết thì ẩn mục. */
    const keThuong=async()=>(await p.locator('#s-acc li').evaluateAll(ds=>ds.map(x=>x.dataset.kem)));
    await p.goto(url+'/web_moi/banh#/banh/candle'); await p.locator('#sheet.open').waitFor({state:'visible'});
    assert.deepEqual(await keThuong(),['hop_banh','tui_vai','dao_go','nen_xoan','co_cam']);
    kemCandle=[{ma:'hop_banh',size:''},{ma:'thiep_noel',size:''}];
    await p.reload(); await p.locator('#sheet.open').waitFor({state:'visible'}); await p.waitForTimeout(300);
    assert.deepEqual(await keThuong(),['hop_banh','thiep_noel']);
    kemCandle=[];
    await p.reload(); await p.locator('#sheet.open').waitFor({state:'visible'}); await p.waitForTimeout(300);
    assert.equal(await p.locator('#s-acc').count(),0);
    assert.deepEqual(loi,[]); await c.unrouteAll({behavior:'ignoreErrors'}); await c.close();
  });
  await test('F65 v697 trần mỗi ngày và Ngưng nhận ngày này: ngày đủ bánh và ngày đã ngưng mờ trên lịch, bấm vào nói rõ vì sao, thêm số lượng thì ngày vừa đủ cũng mờ',async()=>{
    const c=await browser.newContext({viewport:{width:390,height:844},timezoneId:'Asia/Ho_Chi_Minh'});
    await c.route('**/*',r=>r.request().url().startsWith(url)?r.continue():r.abort());
    /* v704: ngày tính ở node phải theo giờ Việt Nam như trình duyệt kiểm (timezoneId); giờ máy CI là UTC nên
       từ 17:00 tới 24:00 UTC lệch một ngày và ca đọc nhầm ô lịch. */
    const iso=i=>{const [y,m,dd]=new Intl.DateTimeFormat('en-CA',{timeZone:'Asia/Ho_Chi_Minh',year:'numeric',month:'2-digit',day:'2-digit'}).format(new Date()).split('-').map(Number);const d=new Date(Date.UTC(y,m-1,dd+i));return d.toISOString().slice(0,10);};
    /* Bûche nhận được từ ngày thứ 2 kể từ hôm nay. Ngày 5 đã nhận 2 trên trần 3, ngày 6 đã ngưng. */
    await c.route('**/api/method/vagabond.mua_vu.hang_theo_mua*',async r=>{
      const d=await (await r.fetch({url:url+'/api/method/vagabond.mua_vu.hang_theo_mua?vgb_mua=noel'})).json();
      d.message.han_ngay={tran:{NOELBU01:3},da:{NOELBU01:{[iso(5)]:2}},ngung:[iso(6)]};
      return r.fulfill({json:d});
    });
    const p=await c.newPage(); const loi=[]; p.on('pageerror',e=>loi.push(e.message));
    await p.goto(url+'/web_moi/banh#/in-season/NOELBU01'); await p.locator('#sheetMua.open').waitFor();
    await p.locator('#sm-cta').click(); await p.waitForURL(/#\/in-season$/); await p.locator('#bar .go').click(); await p.locator('#checkout.open').waitFor();
    const tat=async i=>p.locator('#c-days .day').nth(i).evaluate(b=>b.classList.contains('off'));
    assert.deepEqual([await tat(4),await tat(5),await tat(6),await tat(7)],[false,false,true,false],'1 bánh: ngày 5 còn 1 chỗ, ngày 6 đã ngưng');
    await p.locator('#c-days .day').nth(6).click();
    await p.waitForFunction(()=>/đã nhận đủ đơn bánh mùa lễ/.test(document.querySelector('#toast').innerText));
    /* Thêm một bánh nữa: ngày 5 (2 đã nhận + 2) vượt trần 3, mờ theo. */
    await p.goto(url+'/web_moi/banh#/in-season/NOELBU01'); await p.locator('#sheetMua.open').waitFor();
    await p.locator('#sm-cta').click(); await p.waitForURL(/#\/in-season$/); await p.locator('#bar .go').click(); await p.locator('#checkout.open').waitFor();
    assert.equal(await tat(5),true,'2 bánh vượt trần ngày 5');
    await p.locator('#c-days .day').nth(5).click();
    await p.waitForFunction(()=>/chỉ còn nhận 1/.test(document.querySelector('#toast').innerText));
    assert.equal(await tat(7),false);
    assert.deepEqual(loi,[]); await c.unrouteAll({behavior:'ignoreErrors'}); await c.close();
  });
  await test('F66 v705 dĩa, nĩa Bûche: mặc định 10 bộ mỗi chiếc, + khoá ở 10; Marketing ghi 3 ở Nội dung bánh thì trần 3, gửi máy chủ đã kẹp',async()=>{
    for (const [ghi, tran] of [[null, 10], ['3', 3]]) {
      const c=await browser.newContext({viewport:{width:390,height:844},timezoneId:'Asia/Ho_Chi_Minh'});
      await c.route('**/*',r=>r.request().url().startsWith(url)?r.continue():r.abort());
      await c.route('**/api/method/vagabond.mua_vu.hang_theo_mua*',async r=>r.fulfill({json:await (await r.fetch({url:url+'/api/method/vagabond.mua_vu.hang_theo_mua?vgb_mua=noel'})).json()}));
      if (ghi !== null) await c.route('**/api/method/vagabond.noi_dung_web.cong_khai*',async r=>{
        const d=await (await r.fetch()).json(); d.message.san_pham=Object.assign({},d.message.san_pham,{NOELBU01:{dung_cu:ghi}}); return r.fulfill({json:d});
      });
      const p=await c.newPage(); const loi=[]; p.on('pageerror',e=>loi.push(e.message));
      await p.goto(url+'/web_moi/banh#/in-season/NOELBU01'); await p.locator('#sheetMua.open').waitFor();
      await p.locator('#sm-cta').click(); await p.waitForURL(/#\/in-season$/); await p.locator('#bar .go').click(); await p.locator('#checkout.open').waitFor();
      await p.locator('#c-dc').waitFor({state:'visible'});
      assert.match(await p.locator('#c-dc .dc-tran').innerText(),new RegExp('Tối đa '+tran+' bộ cho giỏ hiện tại'),'câu trần đúng số của giỏ');
      assert.doesNotMatch(await p.locator('#c-dc .dc-tran').innerText(),/12cm/,'không còn câu theo cm');
      const them=p.locator('#c-dc-dia button[aria-label="Thêm 1"]');
      for (let i=0;i<tran;i++) await them.click();
      assert.equal(await p.locator('#c-dc-dia output').innerText(),String(tran));
      assert.equal(await them.isDisabled(),true,'+ khoá ở trần');
      await p.locator('#c-dc-dia .dc-het').waitFor();
      assert.deepEqual(loi,[]); await c.close();
    }
  });
  await test('F67 v714 in sẵn màn In season: máy không chạy JS đọc được tên mùa, bánh, giá, link; Vue dựng xong bố cục và chữ y nguyên; mạng chậm không chớp',async()=>{
    const DO=()=>{const r=s=>{const e=document.querySelector(s);if(!e)return null;const b=e.getBoundingClientRect();return [Math.round(b.left),Math.round(b.top),Math.round(b.width),Math.round(b.height)];};
      const o={};['header .hd','header .logo','header .dich-vu','#ngayBan','.mm-khung','#muaSo','#muaTen','#muaHan','#muaLuat','#muaLuoi'].forEach(k=>{o[k]=r(k);});
      document.querySelectorAll('#muaLuoi .card').forEach((c,i)=>['','.ph','.tagline','.c-name','.c-price','.c-sizes','.c-go'].forEach(k=>{const e=k?c.querySelector(k):c;const b=e.getBoundingClientRect();o['the'+i+k]=[Math.round(b.left),Math.round(b.top),Math.round(b.width),Math.round(b.height)];}));
      o.chu=[...document.querySelectorAll('header .wrap, #ngayBan, #season .mua-hd, #muaLuoi .card')].map(x=>x.innerText.replace(/\s+/g,' ').trim());
      o.ngang=document.documentElement.scrollWidth; return o;};
    const dia=url+'/web_moi/banh?in_san=1&vgb_mua=noel#/in-season';
    for (const [w,h] of [[390,844],[768,1024],[1440,900]]) {
      const may=await browser.newContext({viewport:{width:w,height:h},timezoneId:'Asia/Ho_Chi_Minh',javaScriptEnabled:false});
      await may.route('**/*',r=>r.request().url().startsWith(url)?r.continue():r.abort());
      const pm=await may.newPage(); await pm.goto(dia); await pm.locator('#muaLuoi .card').first().waitFor();
      await pm.waitForFunction(()=>[...document.querySelectorAll('#muaLuoi img')].every(i=>i.complete));
      const truoc=await pm.evaluate(DO);
      if (w===390) {
        assert.equal(await pm.locator('h1').count(),1,'đúng một H1, là tên mùa khách thấy');
        assert.equal((await pm.locator('h1').innerText()).toLowerCase(),'giáng sinh (thử)');
        assert.deepEqual(await pm.locator('#muaLuoi a.card').evaluateAll(a=>a.map(x=>x.getAttribute('href'))),
          ['/in-season/NOELBU01','/in-season/classic-panettone','/in-season/saigonettone','/in-season/NOELKH01'],'mỗi thẻ là một đường link tới trang bánh');
        assert.deepEqual(await pm.locator('nav.mm-ds a').evaluateAll(a=>a.map(x=>x.getAttribute('href'))),['/','/dat-truoc','/in-season','/uu-dai','/tuyen-dung','/blog'],'v728: trang Blog cuối nhóm Trải nghiệm');
        assert.ok((await pm.locator('#muaLuoi img').evaluateAll(a=>a.every(x=>x.getAttribute('alt')))),'ảnh có tên bánh');
        assert.match(await pm.locator('#muaLuoi').innerText(),/1\.600\.000 đ/);
      }
      await may.close();
      const c=await browser.newContext({viewport:{width:w,height:h},timezoneId:'Asia/Ho_Chi_Minh'});
      await c.route('**/*',r=>r.request().url().startsWith(url)?r.continue():r.abort());
      await c.route('**/api/method/vagabond.mua_vu.hang_theo_mua*',r=>r.continue({url:url+'/api/method/vagabond.mua_vu.hang_theo_mua?vgb_mua=noel'}));
      const p=await c.newPage(); const loi=[]; p.on('pageerror',e=>loi.push(e.message));
      await p.goto(dia); await p.locator('.mm-thanh').first().waitFor(); await p.locator('#muaLuoi button.card').first().waitFor();
      await p.waitForFunction(()=>[...document.querySelectorAll('#muaLuoi img')].every(i=>i.complete));
      assert.deepEqual(await p.evaluate(DO),truoc,'bố cục và chữ sau khi Vue dựng trùng bản in sẵn ở '+w+' px');
      assert.equal(await p.locator('#vgb-in-san').count(),0,'Vue dựng xong thì bản in sẵn đã được thay');
      assert.deepEqual(loi,[]); await c.close();
    }
    /* Mạng chậm 1,2 giây: thẻ bánh in sẵn không được biến mất rồi hiện lại. */
    const c=await browser.newContext({viewport:{width:390,height:844},timezoneId:'Asia/Ho_Chi_Minh'});
    await c.route('**/*',r=>r.request().url().startsWith(url)?r.continue():r.abort());
    await c.route('**/api/method/**',async r=>{await new Promise(x=>setTimeout(x,1200));
      return /hang_theo_mua/.test(r.request().url())?r.continue({url:url+'/api/method/vagabond.mua_vu.hang_theo_mua?vgb_mua=noel'}):r.continue();});
    const p=await c.newPage();
    await p.addInitScript(()=>{window.__n=[];const ghi=()=>{const a=document.getElementById('app');if(!a)return;const k=a.querySelectorAll('#muaLuoi .card').length+':'+((a.querySelector('#muaTen')||{}).textContent||'-');if(window.__n[window.__n.length-1]!==k)window.__n.push(k);};
      new MutationObserver(ghi).observe(document,{childList:true,subtree:true,characterData:true});});
    await p.goto(dia); await p.locator('.mm-thanh').first().waitFor(); await p.waitForTimeout(2500);
    assert.deepEqual(await p.evaluate(()=>window.__n),['4:Giáng sinh (thử)'],'từ lúc in sẵn tới lúc số mới về, lúc nào cũng đủ 4 thẻ và đúng tên mùa');
    await c.close();
    /* Công tắc tắt (không có ?in_san=1): trang như cũ, #app trống trước khi Vue dựng. */
    const cu=await browser.newContext({viewport:{width:390,height:844},javaScriptEnabled:false});
    const pc=await cu.newPage(); await pc.goto(url+'/web_moi/banh#/in-season');
    assert.equal((await pc.locator('#app').innerHTML()).trim(),'','tắt thì không in gì');
    await cu.close();
  });
  await test('F68 v715 in sẵn các màn còn lại: máy không chạy JS đọc được bánh, giá, ưu đãi, vị trí tuyển; Vue dựng xong bố cục và chữ y nguyên; mạng chậm không chớp',async()=>{
    const hn=new Intl.DateTimeFormat('en-CA',{timeZone:'Asia/Ho_Chi_Minh',year:'numeric',month:'2-digit',day:'2-digit'}).format(new Date());
    const gio=new Date(hn+'T10:00:00+07:00');
    const MAN={
      '/':['header .hd','#ngayBan','.mm-khung','#today .meta','#today h1','#dongTrangThai','#prepNote','#grid-today','#grid-today .card-o *'],
      '/dat-truoc':['header .hd','#ngayBan','.mm-khung','#order .meta','#order h1','#rail','#rail *','.hom-nay-goi','#slots','#slots *','#orderNote','#grid-cake','#grid-cake .card-o *'],
      '/uu-dai':['header .hd','#ngayBan','.mm-khung','#uu_dai h1','#noi-uu_dai .cm-chips','#noi-uu_dai .cm-chips *','#noi-uu_dai .cm-danh-sach','#noi-uu_dai .td-the','#noi-uu_dai .td-the *'],
      '/tuyen-dung':['header .hd','#ngayBan','.mm-khung','#tuyen_dung h1','#noi-tuyen_dung .cm-danh-sach','#noi-tuyen_dung .td-the','#noi-tuyen_dung .td-the *'],
      '/in-season/classic-panettone':['#sheetMua .hero-img','#sm-img','#sm-name','#sm-avail','#sm-thong-tin','#sm-thong-tin *','#sm-sizes','#sm-sizes *','#sheetMua .fine','#sm-luat'],
      '/in-season/NOELBU01':['#sheetMua .hero-img','#sm-name','#sm-avail','#sm-thong-tin','#sm-gia','#sm-size','#sheetMua .fine','#sm-luat'],
      '/banh-si':['#siNgoai .si-dau','#siNgoai .si-dau *','#siMoDau','#siMoDau *','#siCua','.si-gat button','#siDangKy','#siDangKy *','.si-ly-do','.si-ly-do li','.si-hoi','#chanTrang','.ctr-moi','.ctr-moi *','.ctr-day *'],
      /* v769 (#704): phần mở đầu có hai ảnh Marketing tải (ô ảnh có khung 4:5 nên ảnh tải xong không đẩy trang). */
      '/banh-si?si_anh=1':['#siNgoai .si-dau','#siMoDau','#siMoDau *','#siCua','.si-gat button','#siDangKy','.si-ly-do','.si-hoi','#chanTrang','.ctr-moi','.ctr-moi *','.ctr-day *']};
    /* Vị trí, cỡ và chữ của từng phần tử; thẻ bánh in sẵn là <a>, Vue là <button>, nên không so tên thẻ. Vành chuyển mục chỉ so khung. */
    const DO=ds=>{const o={};ds.forEach(s=>{[...document.querySelectorAll(s)].forEach((e,i)=>{const b=e.getBoundingClientRect();
      o[s+'#'+i]=[Math.round(b.left),Math.round(b.top+(e.closest('.sheet')?0:scrollY)),Math.round(b.width),Math.round(b.height),(s==='.mm-khung'||(e.children.length&&!(e.children.length===1&&e.children[0].tagName==='A'&&!e.children[0].children.length)))?'':e.textContent.replace(/\s+/g,' ').trim()].join('|');});});
      o.ngang=document.documentElement.scrollWidth;return o;};
    const mo=async(js,w,man)=>{
      const c=await browser.newContext({viewport:{width:w,height:900},timezoneId:'Asia/Ho_Chi_Minh',javaScriptEnabled:js});
      await c.route('**/*',r=>r.request().url().startsWith(url)?r.continue():r.abort());
      await c.route('**/api/method/vagabond.mua_vu.hang_theo_mua*',r=>r.continue({url:url+'/api/method/vagabond.mua_vu.hang_theo_mua?vgb_mua=noel'}));
      await c.route('**/api/method/vagabond.noi_dung_web.cong_khai*',r=>r.continue({url:url+'/api/method/vagabond.noi_dung_web.cong_khai?ud=mau'+(man.includes('si_anh=1')?'&si_anh=1':'')}));
      const p=await c.newPage(); const loi=[]; p.on('pageerror',e=>loi.push(e.message));
      if (js) await p.clock.setFixedTime(gio);
      await p.goto(man.startsWith('/banh-si')?url+'/web_moi/banh-si?in_san=1&ud=mau'+(man.includes('si_anh=1')?'&si_anh=1':''):url+'/web_moi/banh?in_san=1&vgb_mua=noel&ud=mau&gio=10&man='+encodeURIComponent(man)+'#'+man);
      return {c,p,loi};};
    for (const man of Object.keys(MAN)) for (const w of [390,1440]) {
      const m=await mo(false,w,man); await m.p.locator('#vgb-in-san').waitFor({state:'attached'}); await m.p.waitForTimeout(300);
      const truoc=await m.p.evaluate(DO,MAN[man]);
      assert.ok(Object.keys(truoc).length>=6,'bản in sẵn của '+man+' có nội dung');
      assert.equal(await m.p.locator('h1').count(),1,man+' in sẵn đúng một H1');
      if (w===390 && man==='/') {
        assert.deepEqual(await m.p.locator('#grid-today a.card').evaluateAll(a=>a.map(x=>x.getAttribute('href'))),['/banh/candle','/banh/kankin'],'thẻ bánh là link tới trang bánh');
        assert.match(await m.p.locator('#dongTrangThai').innerText(),/18 bánh có sẵn · nhận từ 14h - 16h ·\s*cập nhật 10:00/);
        assert.match(await m.p.locator('#grid-today').innerText(),/từ 650\.000 đ[\s\S]*12cm · Chỉ còn 4 bánh[\s\S]*680\.000 đ/i);
      }
      if (w===390 && man==='/dat-truoc') {
        assert.match(await m.p.locator('#rail').innerText(),/Ngày mai/i);
        assert.match(await m.p.locator('#orderNote').innerText(),/Đơn cho ngày mai chỉ nhận từ 13h trở đi/);
        assert.deepEqual(await m.p.locator('#grid-cake a.card').evaluateAll(a=>a.map(x=>x.getAttribute('href'))),['/banh/candle','/banh/phi-tu-tieu','/banh/kankin']);
      }
      if (w===390 && man==='/uu-dai') {
        assert.deepEqual(await m.p.locator('#noi-uu_dai a.td-the').evaluateAll(a=>a.map(x=>x.getAttribute('href'))),['/uu-dai/erp-THU10','/uu-dai/erp-QUA-THU','/uu-dai/ud-tay-thu'],'ưu đãi hết hạn không in');
        assert.match(await m.p.locator('#noi-uu_dai').innerText(),/Giảm 10% sinh nhật \(thử\)[\s\S]*Giảm 10%[\s\S]*Còn 3 ngày|Còn 3 ngày[\s\S]*Giảm 10% sinh nhật/i);
      }
      if (w===390 && man==='/tuyen-dung') assert.ok(await m.p.locator('#noi-tuyen_dung a.td-the[href^="/tuyen-dung/"]').count()>0,'có link tới từng vị trí');
      if (w===390 && man==='/in-season/classic-panettone') {
        assert.equal(await m.p.locator('#sm-name a').getAttribute('href'),'/mon/classic-panettone','tên bánh là link sang trang /mon');
        assert.match(await m.p.locator('#sheetMua').innerText(),/780\.000 đ[\s\S]*320\.000 đ[\s\S]*Lịch nhận bánh: nhận thứ 2, thứ 4, thứ 6, đặt trước ít nhất 3 ngày/);
      }
      if (w===390 && man==='/banh-si') assert.match(await m.p.locator('#siNgoai').innerText(),/Đăng nhập đặt sỉ[\s\S]*Croissant bơ Échiré cho quán cà phê[\s\S]*Đăng ký thử bánh[\s\S]*Nhận bảng giá[\s\S]*Gửi đăng ký[\s\S]*Vì sao chọn Vagabond/i);
      if (w===390 && man==='/banh-si?si_anh=1') assert.deepEqual(await m.p.locator('#siMoDau img').evaluateAll(a=>a.map(x=>x.getAttribute('src'))),['/files/si-croissant-mau.jpg','/files/si-mat-cat-mau.jpg'],'in sẵn hai ảnh');
      await m.c.close();
      const v=await mo(true,w,man);
      await v.p.locator(man.startsWith('/banh-si')?'#siNgoai':(man.startsWith('/in-season/')?'#sheetMua.open #sm-name':'.mm-thanh')).first().waitFor();
      await v.p.waitForFunction(()=>!document.getElementById('vgb-in-san')); await v.p.waitForTimeout(/^\/(in-season|banh)\//.test(man)?1200:400);
      /* Toạ độ lẻ nửa điểm ảnh làm tròn có thể lệch 1 px giữa hai lần mở; chữ và số phần tử phải trùng hẳn. */
      /* Bảng chi tiết bánh chỉ in phần đầu (ảnh, tên, mô tả, size, giá, lịch nhận); phần chọn mua bên dưới Vue thêm vào làm cột chữ trên máy tính xê dịch tới 3 px. */
      const sau=await v.p.evaluate(DO,MAN[man]);
      /* v1171: khung giờ mặc định của máy không được sáng như khách đã chọn; bấm rồi mới sáng. */
      if (man==='/dat-truoc') {
        assert.equal(await v.p.locator('#slots .slot.on').count(),0,'chưa chọn giờ thì không khung nào sáng');
        await v.p.locator('#slots .slot:not([disabled])').first().click(); assert.equal(await v.p.locator('#slots .slot.on').count(),1,'bấm một khung thì khung đó sáng');
      }
      const lech=Object.keys(Object.assign({},truoc,sau)).filter(k=>{const a=String(truoc[k]).split('|'),b=String(sau[k]).split('|');
        return truoc[k]===undefined||sau[k]===undefined||a[4]!==b[4]||[0,1,2,3].some(i=>Math.abs(a[i]-b[i])>(man.startsWith('/in-season/')&&k.indexOf('#sm-name')!==0?4:1));}).map(k=>k+': in sẵn '+truoc[k]+' ¦ Vue '+sau[k]);
      assert.deepEqual(lech.filter(k=>!k.startsWith('ngang')),[],'bố cục và chữ sau khi Vue dựng trùng bản in sẵn: '+man+' ở '+w+' px');
      assert.equal(sau.ngang,truoc.ngang,'bề ngang trang không đổi');
      assert.deepEqual(v.loi,[]); await v.c.close();
    }
    /* Mạng chậm 1,2 giây: nội dung in sẵn không được biến mất rồi hiện lại. */
    for (const [man,dem,mong] of [['/','#grid-today .card',2],['/dat-truoc','#grid-cake .card',3],['/uu-dai','#noi-uu_dai .td-the',3],['/tuyen-dung','#noi-tuyen_dung .td-the',null]]) {
      const c=await browser.newContext({viewport:{width:390,height:844},timezoneId:'Asia/Ho_Chi_Minh'});
      await c.route('**/*',r=>r.request().url().startsWith(url)?r.continue():r.abort());
      await c.route('**/api/method/**',async r=>{await new Promise(x=>setTimeout(x,1200)); const u=r.request().url();
        return /hang_theo_mua/.test(u)?r.continue({url:url+'/api/method/vagabond.mua_vu.hang_theo_mua?vgb_mua=noel'}):(/cong_khai/.test(u)?r.continue({url:url+'/api/method/vagabond.noi_dung_web.cong_khai?ud=mau'}):r.continue());});
      const p=await c.newPage(); await p.clock.setFixedTime(gio);
      await p.addInitScript(d=>{window.__n=[];const ghi=()=>{const a=document.getElementById('app');if(!a)return;const k=a.querySelectorAll(d).length;if(window.__n[window.__n.length-1]!==k)window.__n.push(k);};
        new MutationObserver(ghi).observe(document,{childList:true,subtree:true,characterData:true});},dem);
      await p.goto(url+'/web_moi/banh?in_san=1&vgb_mua=noel&ud=mau&gio=10&man='+encodeURIComponent(man)+'#'+man); await p.locator('.mm-thanh').first().waitFor(); await p.waitForTimeout(2600);
      const n=await p.evaluate(()=>window.__n);
      assert.equal(n.length,1,man+': số thẻ không đổi từ lúc in sẵn tới lúc số mới về, được '+JSON.stringify(n));
      if (mong!==null) assert.equal(n[0],mong); else assert.ok(n[0]>0);
      await c.close();
    }
    /* Công tắc tắt (không có ?in_san=1): #app trống như cũ; trang sỉ vẫn mở bình thường. */
    const cu=await browser.newContext({viewport:{width:390,height:844},javaScriptEnabled:false});
    const pc=await cu.newPage();
    for (const d of ['#/','#/dat-truoc','#/uu-dai','#/tuyen-dung']) { await pc.goto(url+'/web_moi/banh'+d); assert.equal((await pc.locator('#app').innerHTML()).trim(),'','tắt thì không in gì: '+d); }
    await cu.close();
  });
  await test('F69 v728 trang một bánh, một ưu đãi, một vị trí tuyển in sẵn: máy không chạy JS đọc được tên (H1), mô tả, cỡ và giá, điều kiện, việc làm; Vue dựng xong bố cục và chữ y nguyên',async()=>{
    const hn=new Intl.DateTimeFormat('en-CA',{timeZone:'Asia/Ho_Chi_Minh',year:'numeric',month:'2-digit',day:'2-digit'}).format(new Date());
    const gio=new Date(hn+'T10:00:00+07:00');
    const BANH=['#sheet .hero-img','#s-img','#s-thumbs','#s-thumbs *','#s-name','#s-avail','#s-thong-tin','#s-thong-tin *','#s-huongsize','#s-sizes','#s-sizes *','#sheet .fine'];
    /* Chân trang và khối cuối trang cũng in sẵn (link mạng xã hội, cửa hàng, chỉ đường). */
    const CHAN=['[data-vgb-vi-tri="cuoi_trang"]','#chanTrang .ctr-moi','#chanTrang .ctr-moi *','#chanTrang .ctr-thuong-hieu','#chanTrang .ctr-thuong-hieu *','#chanTrang .ctr-muc[data-muc="cua_hang"]','#ctrCuaHang *','#chanTrang .ctr-muc[data-muc="lien_he"]','#chanTrang .ctr-muc[data-muc="mua"]','#ctrMua a','#ctrCamKet','#ctrCamKet li','#fPhapNhan','#fPhapNhan *'];
    const BAI=l=>['header .hd','#ngayBan','.mm-khung','#'+l+' .sec-head .h1','#noi-'+l+' .td-chi-tiet','#noi-'+l+' .td-chi-tiet *'].concat(CHAN);
    const MAN={'/banh/candle':BANH,'/banh/phi-tu-tieu':BANH,'/uu-dai/erp-THU10':BAI('uu_dai'),'/uu-dai/erp-QUA-THU':BAI('uu_dai'),'/uu-dai/ud-tay-thu':BAI('uu_dai'),'/tuyen-dung/VTT-0002':BAI('tuyen_dung'),'/tuyen-dung/VTT-0001':BAI('tuyen_dung')};
    const DO=ds=>{const o={};ds.forEach(s=>{[...document.querySelectorAll(s)].forEach((e,i)=>{const b=e.getBoundingClientRect();
      o[s+'#'+i]=[Math.round(b.left),Math.round(b.top+(e.closest('.sheet')?0:scrollY)),Math.round(b.width),Math.round(b.height),(s==='.mm-khung'||e.children.length)?'':e.textContent.replace(/\s+/g,' ').trim()].join('|');});});
      o.ngang=document.documentElement.scrollWidth;return o;};
    const mo=async(js,w,man)=>{
      const c=await browser.newContext({viewport:{width:w,height:900},timezoneId:'Asia/Ho_Chi_Minh',javaScriptEnabled:js});
      await c.route('**/*',r=>r.request().url().startsWith(url)?r.continue():r.abort());
      await c.route('**/api/method/vagabond.noi_dung_web.cong_khai*',r=>r.continue({url:url+'/api/method/vagabond.noi_dung_web.cong_khai?ud=mau'}));
      await c.route('**/api/method/vagabond.kiem_banh.co_the_ban_hom_nay*',r=>r.continue({url:url+'/api/method/vagabond.kiem_banh.co_the_ban_hom_nay?ct=mau'}));
      const p=await c.newPage(); const loi=[]; p.on('pageerror',e=>loi.push(e.message));
      if (js) await p.clock.setFixedTime(gio);
      await p.goto(url+'/web_moi/banh?in_san=1&ud=mau&ct=mau&gio=10&man='+encodeURIComponent(man)+'#'+man);
      return {c,p,loi};};
    for (const man of Object.keys(MAN)) for (const w of [390,1440]) {
      const m=await mo(false,w,man); await m.p.locator('#vgb-in-san').waitFor({state:'attached'}); await m.p.waitForTimeout(300);
      const truoc=await m.p.evaluate(DO,MAN[man]);
      assert.ok(Object.keys(truoc).length>=8,'bản in sẵn của '+man+' có nội dung');
      assert.equal(await m.p.locator('h1').count(),1,man+' in sẵn đúng một H1');
      /* Thứ tự tiêu đề không nhảy cấp: tiêu đề đầu tiên là H1, sau đó mỗi bước xuống tối đa một cấp. */
      const cap=await m.p.locator('h1,h2,h3,h4').evaluateAll(a=>a.map(x=>+x.tagName[1]));
      assert.equal(cap[0],1,man+' tiêu đề đầu tiên trong mã là H1: '+cap.join(''));
      assert.ok(cap.every((c,i)=>i===0||c-cap[i-1]<=1),man+' tiêu đề không nhảy cấp: '+cap.join(''));
      if (w===390 && man==='/banh/candle') {
        assert.equal(await m.p.locator('h1').innerText(),'CANDLE');
        assert.match(await m.p.locator('#s-avail').innerText(),/Có sẵn hôm nay · Chỉ còn 6 bánh/i);
        assert.match(await m.p.locator('#sheet').textContent(),/Bánh mẫu sô cô la và hạt dẻ cười[\s\S]*Mousse sô cô la[\s\S]*lớp kem nhẹ[\s\S]*Sữa, trứng, gluten[\s\S]*Giữ lạnh 2 đến 6 độ C[\s\S]*650\.000 đ[\s\S]*Ø 12cm[\s\S]*880\.000 đ[\s\S]*Ø 16cm/);
        assert.equal(await m.p.locator('#sheet a.close').getAttribute('href'),'/','nút đóng về màn Có sẵn hôm nay');
      }
      if (w===390 && man==='/banh/phi-tu-tieu') {
        assert.match(await m.p.locator('h1').innerText(),/^phi tử tiếu$/i);
        assert.match(await m.p.locator('#s-avail').innerText(),/Đặt trước, nhận \d\d\/\d\d · Chỉ còn 8 bánh/i);
        assert.match(await m.p.locator('#s-sizes').innerText(),/660\.000 đ[\s\S]*Đặt trước · Chỉ còn 8 bánh[\s\S]*880\.000 đ[\s\S]*hết ngày \d\d\/\d\d/i);
      }
      if (w===390 && man==='/uu-dai/erp-THU10') {
        assert.equal(await m.p.locator('h1').innerText(),'Giảm 10% sinh nhật (thử)');
        assert.match(await m.p.locator('#noi-uu_dai').innerText(),/Giảm 10%[\s\S]*Đặt bánh trên web[\s\S]*THU10[\s\S]*Chép mã[\s\S]*Mừng sinh nhật cùng tiệm[\s\S]*Đơn từ 500\.000 đ[\s\S]*Đặt bánh ngay/i);
        assert.equal(await m.p.locator('#noi-uu_dai a.td-ung').getAttribute('href'),'/dat-truoc');
      }
      if (w===390 && man==='/uu-dai/erp-QUA-THU') assert.equal(await m.p.locator('#noi-uu_dai a.td-ung').count(),0,'ưu đãi chỉ dùng tại cửa hàng không mời đặt bánh trên web');
      if (w===390 && man==='/uu-dai/ud-tay-thu') {
        assert.deepEqual(await m.p.locator('#ctrMxh a').evaluateAll(a=>a.map(x=>x.getAttribute('data-mxh')+' '+x.getAttribute('href'))),
          ['instagram https://instagram.com/vagabond.thu','facebook https://facebook.com/vagabond.thu','zalo https://zalo.me/vagabondthu','tiktok https://www.tiktok.com/@vagabond.thu'],'chân trang in sẵn link mạng xã hội của tiệm');
        assert.equal(await m.p.locator('#ctrCuaHang a.ctr-chi-duong').getAttribute('href'),'https://maps.app.goo.gl/vagabond','chân trang in sẵn link chỉ đường (Google Maps)');
        assert.match(await m.p.locator('#ctrCuaHang').innerText(),/9 Trần Cao Vân[\s\S]*7:00 - 22:00[\s\S]*Bếp trung tâm/i);
      }
      if (w===390 && man==='/tuyen-dung/VTT-0002') {
        assert.match(await m.p.locator('h1').innerText(),/Nhân Viên Bán Hàng Online/i);
        assert.match(await m.p.locator('#noi-tuyen_dung').innerText(),/Lương[\s\S]*Nơi làm[\s\S]*Hình thức[\s\S]*Hạn nhận hồ sơ[\s\S]*Quy trình chỉ 3 bước[\s\S]*Ứng tuyển ngay/i);
        assert.equal(await m.p.locator('#noi-tuyen_dung a.td-ung').getAttribute('href'),'/ung-tuyen?vt=VTT-0002');
      }
      await m.c.close();
      const v=await mo(true,w,man);
      await v.p.locator(man.startsWith('/banh/')?'#sheet.open #s-name':'.td-chi-tiet h1').first().waitFor();
      await v.p.waitForFunction(()=>!document.getElementById('vgb-in-san')); await v.p.waitForTimeout(/^\/(in-season|banh)\//.test(man)?1200:400);
      assert.equal(await v.p.locator('h1:visible').count(),1,man+' sau khi Vue dựng khách vẫn thấy đúng một H1');
      const sau=await v.p.evaluate(DO,MAN[man]);
      /* Bảng chi tiết bánh chỉ in phần đầu (ảnh, tên, mô tả, cỡ, giá); phần chọn mua bên dưới Vue thêm vào làm cột chữ trên máy tính xê dịch vài px. */
      const lech=Object.keys(Object.assign({},truoc,sau)).filter(k=>{const a=String(truoc[k]).split('|'),b=String(sau[k]).split('|');
        return truoc[k]===undefined||sau[k]===undefined||a[4]!==b[4]||[0,1,2,3].some(i=>Math.abs(a[i]-b[i])>(man.startsWith('/banh/')&&k.indexOf('#s-name')!==0?4:1));}).map(k=>k+': in sẵn '+truoc[k]+' ¦ Vue '+sau[k]);
      assert.deepEqual(lech.filter(k=>!k.startsWith('ngang')),[],'bố cục và chữ sau khi Vue dựng trùng bản in sẵn: '+man+' ở '+w+' px');
      assert.equal(sau.ngang,truoc.ngang,'bề ngang trang không đổi');
      assert.deepEqual(v.loi,[]); await v.c.close();
    }
  });
  await test('F70 v757 lịch tháng ở Thông tin đơn hàng: nút ngày thứ k là đúng hôm nay + k, tuần 7 ô bắt đầu Thứ 2, ô 44 điểm, 390 px không tràn; tab Đặt bánh trước có mũi tên trên máy tính, câu nhắc ngày cuối, điện thoại không mũi tên',async()=>{
    /* Loan Anh 09/12/2026: hàng ngày cuộn ngang giấu thanh cuộn, máy tính chỉ thấy tới 22/12. Dữ liệu GIẢ của mua_noel (hết mùa = hôm nay + 40). */
    for (const [w,h,dt] of [[390,844,true],[1280,860,false]]) {
      const c=await browser.newContext({viewport:{width:w,height:h},timezoneId:'Asia/Ho_Chi_Minh',hasTouch:dt,isMobile:dt});
      await c.route('**/*',r=>r.request().url().startsWith(url)?r.continue():r.abort());
      await c.route('**/api/method/vagabond.mua_vu.hang_theo_mua*',r=>r.continue({url:url+'/api/method/vagabond.mua_vu.hang_theo_mua?vgb_mua=noel'}));
      const p=await c.newPage(); const loi=[]; p.on('pageerror',e=>loi.push(e.message));
      await p.goto(url+'/web_moi/banh#/in-season/NOELBU01'); await p.locator('#sheetMua.open').waitFor();
      await p.locator('#sm-cta').click(); await p.waitForURL(/#\/in-season$/); await p.locator('#bar .go').click(); await p.locator('#checkout.open').waitFor();
      const lich=await p.evaluate(()=>{const g=new Date();g.setHours(0,0,0,0);const dm=d=>String(d.getDate()).padStart(2,'0')+'/'+String(d.getMonth()+1).padStart(2,'0');
        return {nut:[...document.querySelectorAll('#c-days .day')].map((b,i)=>{const d=new Date(g);d.setDate(g.getDate()+i);return {nhan:b.getAttribute('aria-label'),so:b.querySelector('b').textContent.trim(),mong:dm(d),thu:(d.getDay()+6)%7,cot:[...b.parentElement.children].indexOf(b),h:b.getBoundingClientRect().height,w:b.getBoundingClientRect().width};}),
          hang:[...document.querySelectorAll('#c-days .lich-luoi')].map(x=>x.children.length), rail:document.querySelectorAll('#c-days.rail,#c-days .rail').length,
          tran:document.querySelector('#checkout').scrollWidth-document.querySelector('#checkout').clientWidth, rong:document.querySelector('#c-days').getBoundingClientRect().right};});
      assert.equal(lich.nut.length,41,'đủ 41 ngày tới hết mùa');
      assert.equal(lich.rail,0,'không còn hàng cuộn ngang ở mục 03');
      assert(lich.hang.length>=6&&lich.hang.every(n=>n===7),'mỗi tuần 7 ô: '+lich.hang);
      lich.nut.forEach((x,i)=>{assert(x.nhan.endsWith(x.mong),'nút '+i+' là '+x.nhan+', phải là '+x.mong); assert.equal(Number(x.so),Number(x.mong.slice(0,2)));
        assert.equal(x.cot,x.thu,'ngày '+x.mong+' phải ở cột thứ '+x.thu+' (Thứ 2 là cột 0)'); assert(x.h>=44&&x.w>=44,'ô '+x.mong+' nhỏ hơn 44 điểm');});
      assert(lich.tran<=0&&lich.rong<=w,'không tràn ngang ở '+w+' px');
      const sang=await p.evaluate(()=>[...document.querySelectorAll('#c-days .day')].map((b,i)=>b.classList.contains('off')?-1:i).filter(i=>i>=0));
      const k=sang[sang.length-1];
      await p.locator('#c-days .day').nth(k).click();
      assert.equal(await p.locator('#c-days .day.on').count(),1); assert.equal(await p.locator('#c-days .day').nth(k).getAttribute('aria-pressed'),'true');
      assert.match(await p.locator('#c-prep').innerText(),new RegExp(lich.nut[k].mong.replace('/','\\/')),'chọn ngày cuối mùa trên lịch thì câu dưới lịch theo đúng ngày');
      const noel=lich.nut.findIndex(x=>x.mong==='24/12');
      if (noel>=0) assert.match(await p.locator('#c-days .day').nth(noel).innerText(),/Noel/);
      /* Tab Đặt bánh trước: giỏ Bûche giữ hàng cuộn, có câu nhắc ngày cuối; mũi tên chỉ trên máy dùng chuột. */
      await p.goto(url+'/web_moi/banh#/dat-truoc'); await p.locator('#rail .day').first().waitFor(); await p.waitForTimeout(300);
      const r=await p.evaluate(()=>{const r=document.querySelector('#rail');return {tran:r.scrollWidth>r.clientWidth,mui:[...document.querySelectorAll('.rail-mui')].map(m=>getComputedStyle(m).display),nhac:document.querySelector('.rail-nhac')?.innerText||'',cuoi:[...r.querySelectorAll('.day:not(.off) b')].pop().textContent.trim()};});
      assert(r.tran,'hàng ngày tràn (giỏ có bánh mùa)');
      assert.match(r.nhac,new RegExp('Nhận được tới hết '+r.cuoi.replace('/','\\/')+'\\. '+(dt?'Vuốt sang trái':'Bấm ›')));
      if (dt) assert.deepEqual(r.mui,['none','none'],'điện thoại không có mũi tên che chữ ngày');
      else {
        assert.deepEqual(r.mui,['grid','grid']); assert.equal(await p.locator('.rail-mui.t').isDisabled(),true,'đang ở đầu hàng thì ‹ tắt');
        await p.locator('.rail-mui.p').click(); await p.waitForFunction(()=>document.querySelector('#rail').scrollLeft>200);
        await p.waitForFunction(()=>!document.querySelector('.rail-mui.t').disabled);
      }
      assert.deepEqual(loi,[]); await c.close();
    }
  });
  await test('F71 v784 nút Đặt bánh của trang /mon: link /banh#/in-season/<mã size> mở khung chọn bánh mùa đúng size Mini; /banh#/banh/<tên thẻ món tuần> mở đúng món, không về trang chủ',async()=>{
    /* Link do google_merchant.duong_dat dựng (ca Python thu_nut_dat_mon_784 chốt cùng chuỗi). */
    const c=await browser.newContext({viewport:{width:390,height:844},timezoneId:'Asia/Ho_Chi_Minh'});
    await c.route('**/*',r=>r.request().url().startsWith(url)?r.continue():r.abort());
    await c.route('**/api/method/vagabond.mua_vu.hang_theo_mua*',async r=>r.fulfill({json:await (await r.fetch({url:url+'/api/method/vagabond.mua_vu.hang_theo_mua?vgb_mua=noel'})).json()}));
    const p=await c.newPage(); const loi=[]; p.on('pageerror',e=>loi.push(e.message));
    /* Trang cũ (/banh của bộ xem thử) cũng mở đúng bánh Mini. */
    await p.goto(url+'/banh#/in-season/NOELPA02'); await p.locator('#sheetMua.open').waitFor();
    assert.match(await p.locator('#sm-name').innerText(),/Mini/i,'trang cũ mở đúng bánh Mini');
    for(const goc of ['/web_moi/banh']){
      await p.goto(url+goc+'#/in-season/NOELPA02'); await p.locator('#sheetMua.open').waitFor();
      assert.equal(await p.locator('#sm-sizes .size.on').getAttribute('data-ma'),'NOELPA02','trang Mini mở đúng size Mini ('+goc+')');
      await p.goto(url+goc+'#/'); await p.goto(url+goc+'#/in-season/NOELPA01'); await p.locator('#sheetMua.open').waitFor();
      assert.equal(await p.locator('#sm-sizes .size.on').getAttribute('data-ma'),'NOELPA01','trang size lớn mở đúng size lớn ('+goc+')');
      await p.goto(url+goc+'#/'); await p.goto(url+goc+'#/banh/phi-tu-tieu'); await p.locator('#sheet.open').waitFor({state:'visible'});
      assert.match(await p.locator('#sheet.open').innerText(),/phi tử tiếu/i,'món tuần mở đúng món ('+goc+')');
    }
    /* Codex #726: link Gửi món mang cỡ (?co=). Thẻ 16 cm mở đúng 16 cm, giá 16 cm; làm mới trang vẫn giữ;
       đi màn khác thì bỏ ?co=. Cỡ 16 cm hết: giữ cỡ còn bán, báo đúng cỡ được gửi đã hết. */
    const coOn=async()=>p.locator('#s-sizes .size.on').innerText();
    await p.goto(url+'/web_moi/banh?co=BAWC00136#/banh/phi-tu-tieu'); await p.locator('#sheet.open').waitFor({state:'visible'}); await p.waitForTimeout(400);
    assert.match(await coOn(),/880\.000/,'thẻ 16 cm mở cỡ 16 cm');
    await p.reload(); await p.locator('#sheet.open').waitFor({state:'visible'}); await p.waitForTimeout(400);
    assert.match(await coOn(),/880\.000/,'làm mới vẫn giữ cỡ 16 cm');
    await p.goto(url+'/web_moi/banh?co=BAWC00135#/banh/phi-tu-tieu'); await p.locator('#sheet.open').waitFor({state:'visible'}); await p.waitForTimeout(400);
    assert.match(await coOn(),/660\.000/,'thẻ 12 cm mở cỡ 12 cm');
    await p.locator('.mm-ds [data-tab="order"]').dispatchEvent('click'); await p.waitForURL(/#\/dat-truoc/);
    assert(!/co=/.test(await p.evaluate(()=>location.search)),'đi màn khác thì bỏ ?co=: '+await p.evaluate(()=>location.href));
    await c.route('**/api/method/vagabond.kiem_banh.co_the_ban_hom_nay*',async r=>{
      const d=await (await r.fetch()).json();
      (d.message.dat_truoc.nhom||[]).forEach(g=>(g.sizes||[]).forEach(z=>{ if(z.ma==='BAWC00136') z.con=0; }));
      return r.fulfill({json:d});
    });
    const p2=await c.newPage(); p2.on('pageerror',e=>loi.push(e.message));
    await p2.goto(url+'/web_moi/banh?co=BAWC00136#/banh/phi-tu-tieu'); await p2.locator('#sheet.open').waitFor({state:'visible'});
    await p2.waitForFunction(()=>document.querySelector('#toast')?.innerText.includes('đã hết'));
    assert.match(await p2.locator('#toast').innerText(),/Cỡ 16cm đã hết/,'báo đúng cỡ 16 cm đã hết');
    assert.match(await p2.locator('#s-sizes .size.on').innerText(),/660\.000/,'giữ cỡ còn bán');
    /* Codex #726 vòng 3: khách tự đổi sang 12 cm khi tồn chưa về thì tồn về KHÔNG được chọn lại 16 cm. */
    const c3=await browser.newContext({viewport:{width:390,height:844},timezoneId:'Asia/Ho_Chi_Minh'});
    await c3.route('**/*',r=>r.request().url().startsWith(url)?r.continue():r.abort());
    let thaTon; const choTon=new Promise(x=>thaTon=x);
    await c3.route('**/api/method/vagabond.kiem_banh.co_the_ban_hom_nay*',async r=>{ await choTon; return r.continue(); });
    const p3=await c3.newPage(); p3.on('pageerror',e=>loi.push(e.message));
    await p3.goto(url+'/web_moi/banh?co=BAWC00136#/banh/phi-tu-tieu'); await p3.locator('#sheet.open').waitFor({state:'visible'});
    assert.match(await p3.locator('#s-sizes .size.on').innerText(),/880\.000/,'tồn chưa về: mở cỡ 16 cm');
    await p3.locator('#s-sizes .size',{hasText:'660.000'}).click();
    assert.match(await p3.locator('#s-sizes .size.on').innerText(),/660\.000/,'khách đổi sang 12 cm');
    const tonVe=p3.waitForResponse(r=>r.url().includes('co_the_ban_hom_nay')); thaTon(); await tonVe; await p3.waitForTimeout(600);
    assert.match(await p3.locator('#s-sizes .size.on').innerText(),/660\.000/,'tồn về vẫn giữ 12 cm khách đã chọn');
    await c3.close();
    assert.deepEqual(loi,[]); await c.close();
  });
  await test('F88 v788 BL-15 mở link form trong tab mới (từ Zalo): giỏ hiện, nút Quay lại về danh mục, không lùi ra trang trắng',async()=>{
    const c=await browser.newContext({viewport:{width:390,height:844},timezoneId:'Asia/Ho_Chi_Minh'});
    await c.route('**/*',r=>r.request().url().startsWith(url)?r.continue():r.abort());
    const loi=[]; const t=await c.newPage(); t.on('pageerror',e=>loi.push(e.message));
    /* Máy chủ giả trả form: một bánh có trên danh mục fixture. Dữ liệu giả. */
    await t.route('**/api/method/vagabond.form_khach.mo_form*',r=>r.fulfill({contentType:'application/json',body:JSON.stringify({message:{
      ok:1,tieu_de:'Đặt bánh cùng tiệm',loi_dan:'',an:[],ten:'Khách Giả',sdt:'0900000111',het_han:'2099-01-01 08:00:00',
      mon:[{id:'BAWC00139',qty:1,ten:'Bánh giả'},{id:'BAWC99999',qty:1,ten:'Bánh ngoài danh mục giả'}],dia_chi:[]}})}));
    await t.goto(url+'/web_moi/banh?f='+'G'.repeat(43)); await t.waitForURL(/gio-hang/);
    /* Món không có trên trang: giỏ giữ món còn lại, dòng báo nêu tên món thiếu. */
    await t.locator('#formThieu').waitFor({state:'visible'});
    assert.match(await t.locator('#formThieu').innerText(),/Bánh ngoài danh mục giả/);
    assert.doesNotMatch(await t.locator('#formThieu').innerText(),/Bánh giả,|Bánh giả$/);
    await t.locator('.co-top .bk').waitFor({state:'visible'});
    await t.locator('.co-top .bk').click(); await t.waitForTimeout(600);
    assert.ok(t.url().startsWith(url+'/web_moi/banh')&&!/gio-hang/.test(t.url()),'Quay lại về danh mục, không ra trang trắng: '+t.url());
    assert.deepEqual(loi,[]); await c.close();
  });
  await test('F1145 form Sales gửi: checkout y trang web (cờ, dĩa, nĩa, ngày, phí, tổng), bánh Sales không sửa bỏ, không có mục cách trả; link đã gửi mở biên nhận',async()=>{
    const c=await browser.newContext({viewport:{width:390,height:844},timezoneId:'Asia/Ho_Chi_Minh'});
    await c.route('**/*',r=>r.request().url().startsWith(url)?r.continue():r.abort());
    const loi=[]; const t=await c.newPage(); t.on('pageerror',e=>loi.push(e.message));
    let goi={ok:1,khoa_gio:1,tieu_de:'Đặt bánh cùng The Vagabond',loi_dan:'',an:[],ten:'Khách Giả',sdt:'0900000111',het_han:'2099-01-01 08:00:00',
      mon:[{id:'BAWC00139',qty:2,ten:'Bánh giả'}],dia_chi:[]};
    await t.route('**/api/method/vagabond.form_khach.mo_form*',r=>r.fulfill({contentType:'application/json',body:JSON.stringify({message:goi})}));
    await t.goto(url+'/web_moi/banh?f=k7m2xq9p'); await t.waitForURL(/gio-hang/);
    await t.locator('#formGioKhoa').waitFor({state:'visible'});
    assert.match(await t.locator('.sl-khoa').innerText(),/Số lượng: 2/);
    assert.deepEqual(await Promise.all(['.nut-bo','.nut-sua','.cart-add','#payList','#checkout .bk'].map(x=>t.locator(x).count())),[0,0,0,0,0]);
    const chu=await t.locator('#checkout').innerText();
    for(const x of [/Cờ cắm lời chúc/i,/Dĩa giấy/i,/Nĩa gỗ/i,/Ngày và giờ nhận/i,/Mã ưu đãi/i,/chưa cần thanh toán ở bước này/i])assert.match(chu,x);
    assert.match(await t.locator('#sum').innerText(),/1.300.000/);
    assert.match(await t.locator('#btnSend').innerText(),/gửi đơn/i);
    const rong=await t.evaluate(()=>document.documentElement.scrollWidth); assert.ok(rong<=390,'390 px không tràn: '+rong);
    goi={ok:0,ly_do:'form_da_gui',den:'/banh/xong/'+'b'.repeat(43)};
    await t.route(u=>new URL(String(u)).pathname.startsWith('/web_moi/banh/xong/'),r=>r.fulfill({contentType:'text/html',body:'<p>Biên nhận giả</p>'}));
    await t.goto(url+'/web_moi/banh?f=k7m2xq9q'); await t.waitForURL('**/web_moi/banh/xong/'+'b'.repeat(43));
    assert.deepEqual(loi,[]); await c.close();
  });
  await test('F89 v788 Codex #735: nhiều món chưa đặt được thì báo 3 tên đầu và số món còn lại, bấm Xem đủ mới hiện cả danh sách',async()=>{
    const c=await browser.newContext({viewport:{width:390,height:844},timezoneId:'Asia/Ho_Chi_Minh'});
    await c.route('**/*',r=>r.request().url().startsWith(url)?r.continue():r.abort());
    const loi=[]; const t=await c.newPage(); t.on('pageerror',e=>loi.push(e.message));
    const thieu=[1,2,3,4,5].map(i=>({id:'BAWC9990'+i,qty:1,ten:'Bánh thiếu giả '+i}));
    await t.route('**/api/method/vagabond.form_khach.mo_form*',r=>r.fulfill({contentType:'application/json',body:JSON.stringify({message:{
      ok:1,tieu_de:'Đặt bánh',loi_dan:'',an:[],ten:'Khách Giả',sdt:'0900000111',het_han:'2099-01-01 08:00:00',
      mon:[{id:'BAWC00139',qty:1,ten:'Bánh giả'}].concat(thieu),dia_chi:[]}})}));
    await t.goto(url+'/web_moi/banh?f='+'G'.repeat(43)); await t.waitForURL(/gio-hang/);
    await t.locator('#formThieu').waitFor({state:'visible'});
    const p1=await t.locator('#formThieu p').innerText();
    assert.match(p1,/Bánh thiếu giả 1, Bánh thiếu giả 2, Bánh thiếu giả 3 và 2 món nữa/);
    assert.doesNotMatch(p1,/Bánh thiếu giả 4/);
    assert.match(await t.locator('#formThieu summary').innerText(),/Xem đủ 5 món/);
    assert.equal(await t.locator('#formThieu li').first().isVisible(),false,'danh sách đủ gập sẵn');
    await t.locator('#formThieu summary').click();
    assert.equal(await t.locator('#formThieu li').count(),5);
    assert.ok(await t.locator('#formThieu li').nth(4).isVisible(),'bấm Xem đủ thì thấy cả 5 món');
    assert.deepEqual(loi,[]); await c.close();
  });
  await test('F90 v788 Codex #735 vòng 3, 4: bánh mùa vụ còn ít hơn số trong form thì giỏ giữ số còn, báo 3 món đầu (món, số còn, số form chọn) và số món còn lại, bấm Xem đủ mới hiện cả danh sách',async()=>{
    const c=await browser.newContext({viewport:{width:390,height:844},timezoneId:'Asia/Ho_Chi_Minh'});
    await c.route('**/*',r=>r.request().url().startsWith(url)?r.continue():r.abort());
    const loi=[]; const t=await c.newPage(); t.on('pageerror',e=>loi.push(e.message));
    const sz=[1,2,3,4,5].map(i=>({ma:'MUA-PAN-25'+i,nhan:'250g',ten:'Panettone Giả '+i,gia:320000,con:2,het:0}));
    await t.route('**/api/method/vagabond.mua_vu.hang_theo_mua*',r=>r.fulfill({contentType:'application/json',body:JSON.stringify({message:{
      co:1,mon:sz,nhom:sz.map((z,i)=>({khoa:'pan-gia-'+i,ten:z.ten,loai:'panettone',anh:'',sizes:[z]}))}})}));
    await t.route('**/api/method/vagabond.form_khach.mo_form*',r=>r.fulfill({contentType:'application/json',body:JSON.stringify({message:{
      ok:1,tieu_de:'Đặt bánh',loi_dan:'',an:[],ten:'Khách Giả',sdt:'0900000111',het_han:'2099-01-01 08:00:00',
      mon:sz.map(z=>({id:z.ma,qty:5,ten:z.ten})),dia_chi:[]}})}));
    await t.goto(url+'/web_moi/banh?f='+'G'.repeat(43)); await t.waitForURL(/gio-hang/);
    await t.locator('#formGiam').waitFor({state:'visible'});
    const p1=await t.locator('#formGiam p').innerText();
    assert.match(p1,/Panettone Giả 1 còn 2 \(form chọn 5\), Panettone Giả 2 còn 2 \(form chọn 5\), Panettone Giả 3 còn 2 \(form chọn 5\) và 2 món nữa/);
    assert.doesNotMatch(p1,/Panettone Giả 4/);
    assert.equal(await t.locator('#formThieu').count(),0,'món đã vào giỏ không bị báo chưa đặt được');
    const rong=await t.evaluate(()=>document.documentElement.scrollWidth);
    assert.ok(rong<=390,'390 px không tràn: '+rong);
    assert.equal(await t.locator('#formGiam li').first().isVisible(),false,'danh sách đủ gập sẵn');
    const cao=await t.locator('#formGiam').evaluate(e=>e.getBoundingClientRect().height);
    assert.ok(cao<=200,'khối báo gọn: '+cao);
    if(process.env.CHUP_F90)await t.screenshot({path:process.env.CHUP_F90});
    await t.locator('#formGiam summary').click();
    assert.equal(await t.locator('#formGiam li').count(),5);
    assert.ok(await t.locator('#formGiam li').nth(4).isVisible(),'bấm Xem đủ thì thấy cả 5 món');
    assert.deepEqual(loi,[]); await c.close();
  });
  await test('N822 v822 tab In season: câu ngưng nhận đặt ngay dưới dòng lịch nhận; Biên tập web đổi được, nhãn trống dùng câu mặc định; mùa không có lịch thì ẩn',async()=>{
    const CAU='Bánh có thể ngưng nhận đặt do đã nhận đủ đơn hàng mà không thể báo trước';
    /* v879: đóng trang rồi mới đóng ngữ cảnh. Lời gọi nhãn Biên tập web (p.route cong_khai) về sau khung mùa; máy CI chậm
       thì lời gọi còn bay lúc ca đóng ngữ cảnh, route.fetch ném TargetClosedError chưa bắt và cả bộ dừng với mã 1 (ngã hai lần
       trên PR 835, tám mươi ca trước đó đã đạt). Gỡ route trước, bỏ qua lời gọi đang bay. */
    const dongCa=async(p,c)=>{await p.unrouteAll({behavior:'ignoreErrors'}); await c.unrouteAll({behavior:'ignoreErrors'}); await c.close();};
    const mo=async(nhan,boLuat)=>{
      const c=await browser.newContext({viewport:{width:390,height:844},timezoneId:'Asia/Ho_Chi_Minh'});
      await c.route('**/*',r=>r.request().url().startsWith(url)?r.continue():r.abort());
      await c.route('**/api/method/vagabond.mua_vu.hang_theo_mua*',async r=>{
        const d=await (await r.fetch({url:url+'/api/method/vagabond.mua_vu.hang_theo_mua?vgb_mua=noel'})).json();
        if(boLuat) d.message.luat={};
        return r.fulfill({json:d});});
      const p=await c.newPage(); const loi=[]; p.on('pageerror',e=>loi.push(e.message));
      if(nhan) await p.route('**/api/method/vagabond.noi_dung_web.cong_khai*',async r=>{
        const d=await (await r.fetch()).json(); d.message.nhan=Object.assign(d.message.nhan||{},nhan); return r.fulfill({json:d});});
      await p.goto(url+'/web_moi/banh#/in-season'); await p.locator('#muaLuoi .card').first().waitFor();
      return {c,p,loi};
    };
    let {c,p,loi}=await mo(null,false);
    await p.locator('#muaNgung').waitFor();
    assert.equal((await p.locator('#muaNgung').innerText()).trim(),CAU,'câu mặc định');
    const vt=await p.evaluate(()=>{const l=document.getElementById('muaLuat'),n=document.getElementById('muaNgung');
      return {ke:l.nextElementSibling===n,duoi:n.getBoundingClientRect().top>=l.getBoundingClientRect().bottom,
        co:parseFloat(getComputedStyle(n).fontSize),ngang:document.documentElement.scrollWidth};});
    assert.ok(vt.ke&&vt.duoi,'câu nằm ngay dưới dòng lịch nhận');
    assert.ok(vt.co>=13,'chữ từ 13 px: '+vt.co); assert.ok(vt.ngang<=390,'390 px không tràn: '+vt.ngang);
    assert.deepEqual(loi,[]); await dongCa(p,c);
    ({c,p,loi}=await mo({mv_ngung_bao:'Câu Marketing đổi <thử>'},false));
    await p.locator('#muaNgung').waitFor();
    /* v839: nhãn Biên tập web về sau khung mùa (hai lời gọi song song); chờ nhãn áp rồi mới đọc,
       không thì ca đọc câu mặc định khi máy CI chậm (ngã hai lần trên PR 812). */
    await p.waitForFunction(()=>{const n=document.getElementById('muaNgung');return n&&n.innerText.trim()==='Câu Marketing đổi <thử>';},null,{timeout:8000}).catch(()=>{});
    assert.equal((await p.locator('#muaNgung').innerText()).trim(),'Câu Marketing đổi <thử>','nhãn Biên tập web thắng, hiện như chữ thường');
    await dongCa(p,c);
    ({c,p,loi}=await mo({mv_ngung_bao:'   '},false));
    await p.locator('#muaNgung').waitFor();
    assert.equal((await p.locator('#muaNgung').innerText()).trim(),CAU,'nhãn trống thì dùng câu mặc định');
    await dongCa(p,c);
    ({c,p,loi}=await mo(null,true));
    assert.equal(await p.locator('#muaLuat').count(),0,'mùa không có lịch nhận thì không có dòng lịch');
    assert.equal(await p.locator('#muaNgung').count(),0,'và không có câu ngưng nhận');
    assert.deepEqual(loi,[]); await dongCa(p,c);
  });
  await test('T1043 hộp Tết mượn lịch Panettone: dòng lịch, bảng chi tiết và câu nhắc trong giỏ gọi đúng tên hộp, không có chữ Panettone hay Giáng sinh', async()=>{
    const c=await browser.newContext({viewport:{width:390,height:844},timezoneId:'Asia/Ho_Chi_Minh'});
    await c.route('**/*',r=>r.request().url().startsWith(url)?r.continue():r.abort());
    await c.route('**/api/method/vagabond.mua_vu.hang_theo_mua*',r=>r.continue({url:r.request().url().split('?')[0]+'?vgb_mua=tet'}));
    const p=await c.newPage(); const loi=[]; p.on('pageerror',e=>loi.push(e.message));
    await p.goto(url+'/web_moi/banh#/in-season'); await p.locator('#muaLuoi .card').first().waitFor();
    assert.equal((await p.locator('#muaLuat').innerText()).trim(),'Hộp Tết Thử: nhận thứ 2, thứ 4, thứ 6, đặt trước ít nhất 3 ngày');
    if(process.env.VGB_ANH) await p.screenshot({path:process.env.VGB_ANH});
    /* Link cũ (khoá trước khi đổi tên thẻ) vẫn mở đúng hộp. */
    await p.goto(url+'/web_moi/banh#/in-season/tet-thu'); await p.locator('#sm-cta').waitFor();
    assert.match(await p.locator('#sm-name').innerText(),/Hộp Tết Thử/i,'link cũ mở đúng hộp');
    await p.locator('#sm-cta').click();
    await p.goto(url+'/web_moi/banh#/gio-hang'); await p.locator('#c-days').waitFor();
    const chu=await p.locator('body').innerText();
    assert.doesNotMatch(chu,/Panettone|bánh mùa Giáng sinh/i,'giỏ hàng không gọi nhầm tên');
    assert.match(chu,/Hộp Tết Thử chỉ nhận thứ 2, thứ 4, thứ 6/);
    assert.ok(await p.evaluate(()=>document.documentElement.scrollWidth)<=390,'390 px không tràn');
    assert.deepEqual(loi,[]); await c.close();
  });
  await test('T1135 hộp Tết: dải ảnh vuốt được, thẻ vị có hình thay danh sách chữ, mô tả giữ xuống dòng, tiêu đề xanh Robin, giỏ nói đúng mức 5 hộp', async()=>{
    const c=await browser.newContext({viewport:{width:390,height:844},timezoneId:'Asia/Ho_Chi_Minh',hasTouch:true,isMobile:true});
    await c.route('**/*',r=>r.request().url().startsWith(url)?r.continue():r.abort());
    let mpHop={ma:'TETHOP01',tu:5,ten:'Hộp Tết Thử',km:7};
    await c.route('**/api/method/vagabond.mua_vu.hang_theo_mua*',async r=>{ const q=await r.fetch({url:r.request().url().split('?')[0]+'?vgb_mua=tet'}); const d=await q.json(); d.message.mien_phi_hop=mpHop; await r.fulfill({response:q,json:d}); });
    await c.route('**/api/method/vagabond.don_web.cau_hinh_web*',async r=>{ const q=await r.fetch(); const d=await q.json(); Object.assign(d.message,{mien_phi_tu:1000000,mien_phi_km:7,mien_phi_hop:mpHop}); await r.fulfill({response:q,json:d}); });
    const p=await c.newPage(); const loi=[]; p.on('pageerror',e=>loi.push(e.message));
    await p.goto(url+'/web_moi/banh#/in-season/tet-thu'); await p.locator('#sm-vi').waitFor(); await sleep(700); /* bảng trượt lên xong mới vuốt */
    assert.equal(await p.locator('#sm-thumbs button').count(),3,'ba ảnh thì ba ô chọn');
    const anh=()=>p.locator('#sm-img').getAttribute('src'); const dau=await anh();
    const cdp=await c.newCDPSession(p);
    const keo=async(x1,y1,x2,y2)=>{ await cdp.send('Input.dispatchTouchEvent',{type:'touchStart',touchPoints:[{x:x1,y:y1}]});
      for(let i=1;i<=5;i++) await cdp.send('Input.dispatchTouchEvent',{type:'touchMove',touchPoints:[{x:x1+(x2-x1)*i/5,y:y1+(y2-y1)*i/5}]});
      await cdp.send('Input.dispatchTouchEvent',{type:'touchEnd',touchPoints:[]}); await sleep(150); };
    await keo(320,180,90,184); assert.match(await anh(),/og-banh/,'vuốt trái sang ảnh kế');
    await keo(90,180,320,184); assert.equal(await anh(),dau,'vuốt phải về ảnh trước');
    await p.locator('#sm-thumbs button').nth(2).click(); assert.match(await anh(),/croquembouche/,'chạm ô nhỏ mở đúng ảnh');
    assert.equal(await p.locator('#sm-vi .vi-the').count(),2); assert.equal(await p.locator('#sm-layers').count(),0,'có thẻ vị thì bỏ danh sách chữ');
    assert.match(await p.locator('#sm-vi .vi-the').first().innerText(),/Bánh Thử Một\s+2 bánh, 35 g mỗi bánh\s+Vỏ vàng, nhân thử/);
    await p.locator('#sm-vi img').first().scrollIntoViewIfNeeded(); await p.waitForFunction(()=>document.querySelector('#sm-vi img').naturalWidth>0);
    assert.match(await p.locator('#sm-desc').innerText(),/Dòng một\.\nDòng hai\.\n\nĐoạn hai\./,'mô tả giữ dấu xuống dòng');
    assert.equal(await p.locator('#sm-name').evaluate(e=>getComputedStyle(e).color),await p.locator('#sm-vi h2').evaluate(e=>getComputedStyle(e).color),'tiêu đề cùng màu xanh Robin');
    assert.match(await p.locator('#sm-mp-hop').innerText(),/Hộp Tết Thử: miễn phí giao nội thành từ 5 hộp, trong bán kính 7 km\./);
    assert.ok(await p.evaluate(()=>document.documentElement.scrollWidth)<=390,'390 px không tràn');
    await p.locator('#sm-cta').click(); await p.waitForURL(/#\/in-season$/); await p.locator('#bar .go').click(); await p.locator('#checkout.open').waitFor();
    assert.match(await p.locator('#c-mp-hop').innerText(),/từ 5 hộp/);
    /* Mùa không khai mức và giỏ hàng thường: không có dòng này. */
    mpHop=null; await p.goto('about:blank'); await p.goto(url+'/web_moi/banh#/in-season/tet-thu'); await p.locator('#sm-cta').waitFor();
    assert.equal(await p.locator('#sm-mp-hop').count(),0,'mùa không khai mức thì không có câu');
    assert.deepEqual(loi,[]); await c.close();
  });
  await test('L794 biên nhận trên iPhone: bảng Khác có logo ngân hàng (VPBank, HDBank) tải được, không app nào thiếu logo, dòng cao từ 44 px, 390 px không tràn', async()=>{
    const fs=require('node:fs');
    const c=await browser.newContext({viewport:{width:390,height:844},timezoneId:'Asia/Ho_Chi_Minh',
      userAgent:'Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.0 Mobile/15E148 Safari/604.1'});
    await c.route('**/*',r=>r.request().url().startsWith(url)?r.continue():r.abort());
    const bn={ma:'YC-THU-0794',ten:'K. T.',mon:[{ten:'CANDLE',sl:1,thanh_tien:'650.000 đ'}],tien_banh:'650.000 đ',phi_giao:'Miễn phí',tong:'650.000 đ',
      cach_nhan:'Tự lấy tại Cửa hàng Sài Gòn',thanh_toan:'Chuyển khoản (mã VietQR)',
      tt:{trang_thai:'cho',con:650000,con_chu:'650.000 đ',so_chu:'650.000 đ',ck:{stk:'000000794',ma_nh:'mb',noi_dung:'YC THU 0794',ten:'CONG TY KIEM',ngan_hang:'MB'}}};
    await c.route(u=>new URL(String(u)).pathname.startsWith('/banh/xong'),r=>r.fulfill({contentType:'text/html; charset=utf-8',
      body:fs.readFileSync(root+'/vagabond/www/web_moi/xong.html','utf8').replace('{{ du_lieu }}',JSON.stringify({loai:'bien_nhan',bien_nhan:bn,nhan:{},lien_he:[],trang_chu:'/'}))
        .replace('{{ csrf_token }}','thu').replace('{{ chan_trang }}','').replace('{{ trang_chu }}','/').replace('{{ vgb_ga_head or "" }}','')}));
    const p=await c.newPage(); const loi=[]; p.on('pageerror',e=>loi.push(String(e)));
    await p.goto(url+'/banh/xong/TOKEN794'); await p.locator('[data-app=khac]').click(); await p.locator('.bn6-bang').waitFor();
    const dong=await p.locator('.bn6-dong').evaluateAll(a=>a.map(x=>{const i=x.querySelector('.bn6-lg');
      return {ma:x.getAttribute('data-app'),h:x.getBoundingClientRect().height,anh:i&&i.tagName==='IMG'?i.getAttribute('src'):'',rong:i&&i.tagName==='IMG'?i.naturalWidth:-1,chu:i&&i.tagName!=='IMG'?i.textContent:''};}));
    await p.waitForFunction(()=>[...document.querySelectorAll('.bn6-dong img')].every(i=>i.complete));
    const tai=await p.locator('.bn6-dong img').evaluateAll(a=>a.filter(i=>!i.naturalWidth).map(i=>i.getAttribute('src')));
    assert.deepEqual(tai,[],'ảnh logo vỡ');
    const theo=m=>dong.find(x=>x.ma===m)||{};
    for(const m of ['vpb','hdb','ocb','vba']) assert.match(theo(m).anh,new RegExp('logo-nh/'+m+'\\.webp$'),'thiếu logo '+m);
    /* v1082: mọi app trong bảng đều có logo thật, không còn ô chữ viết tắt (anh Việt 26/12/2026). */
    for(const m of ['cake','timo','cimb']) assert.match(theo(m).anh,new RegExp('logo-nh/'+m+'\\.webp$'),'thiếu logo '+m);
    assert.deepEqual(dong.filter(x=>!x.anh).map(x=>x.ma),[],'còn app chưa có logo');
    assert.ok(dong.every(x=>x.h>=44),'dòng thấp hơn 44 px');
    assert.ok(await p.evaluate(()=>document.documentElement.scrollWidth)<=390,'390 px tràn');
    assert.deepEqual(loi,[]); await c.close();
  });
  await test('L799 thanh toán thẻ: có logo Visa, Mastercard, JCB, Apple Pay, Google Pay, Samsung Pay tải được (OnePay đã bật); không hiện Amex, UnionPay; 390 px không tràn', async()=>{
    const c=await browser.newContext({viewport:{width:390,height:844},timezoneId:'Asia/Ho_Chi_Minh'});
    await c.route('**/*',r=>r.request().url().startsWith(url)?r.continue():r.abort());
    /* Bật cổng OnePay trên cấu hình fixture (máy chủ thật trả onepay=1 khi cổng bật). */
    await c.route('**/api/method/vagabond.*.cau_hinh_web*',async r=>{const g=await r.fetch();const j=await g.json();j.message=Object.assign({},j.message,{onepay:1});r.fulfill({response:g,json:j});});
    const p=await c.newPage(); const loi=[]; p.on('pageerror',e=>loi.push(String(e)));
    await p.goto(url+'/web_moi/banh#/banh/candle'); await p.locator('#sheet.open').waitFor({state:'visible'});
    await p.locator('#s-sizes button').first().click(); await p.locator('#s-cta').click();
    await p.locator('#bar .go').click(); await p.locator('#checkout.open').waitFor();
    const the=p.locator('#payList [data-pt=card]'); await the.waitFor({state:'attached'});
    await the.scrollIntoViewIfNeeded();
    await p.waitForFunction(()=>[...document.querySelectorAll('#payList [data-pt=card] .pt-logo img')].every(i=>i.complete));
    const anh=await the.locator('.pt-logo img').evaluateAll(a=>a.map(i=>({ten:i.getAttribute('alt'),rong:i.naturalWidth,phai:i.getBoundingClientRect().right})));
    assert.deepEqual(anh.map(x=>x.ten),['Visa','Mastercard','JCB','Apple Pay','Google Pay','Samsung Pay']);
    assert.ok(anh.every(x=>x.rong>0),'logo vỡ: '+JSON.stringify(anh));
    assert.ok(anh.every(x=>x.phai<=390),'logo tràn mép: '+JSON.stringify(anh));
    const chu=await the.innerText();
    assert.match(chu,/Apple Pay, Google Pay, Samsung Pay/); assert.doesNotMatch(chu,/Amex|American Express|UnionPay/);
    assert.ok(await p.evaluate(()=>document.documentElement.scrollWidth)<=390,'390 px tràn');
    if(process.env.CHUP_L799)await the.screenshot({path:process.env.CHUP_L799});
    assert.deepEqual(loi,[]); await c.close();
  });
  await test('L808 Trả tại cửa hàng: chỉ hiện khi Mã giới thiệu là số nhân viên; đổi sang số lạ thì ẩn và về Chuyển khoản; biên nhận ghi TRẢ TẠI CỬA HÀNG, không mã QR', async()=>{
    const fs=require('node:fs');
    const c=await browser.newContext({viewport:{width:390,height:844},timezoneId:'Asia/Ho_Chi_Minh'});
    await c.route('**/*',r=>r.request().url().startsWith(url)?r.continue():r.abort());
    /* Máy chủ thật: gioi_thieu.kiem trả tên gọi khi số là nhân viên đang làm. Số giả 0900000808. */
    await c.route('**/api/method/vagabond.gioi_thieu.kiem*',r=>{const b=r.request().postData()||'';
      r.fulfill({json:{message:/0900000808/.test(b)?{ok:1,ten:'Thu'}:{ok:0}}});});
    const p=await c.newPage(); const loi=[]; p.on('pageerror',e=>loi.push(String(e)));
    await p.goto(url+'/web_moi/banh#/banh/candle'); await p.locator('#sheet.open').waitFor({state:'visible'});
    await p.locator('#s-sizes button').first().click(); await p.locator('#s-cta').click();
    await p.locator('#bar .go').click(); await p.locator('#checkout.open').waitFor();
    await p.locator('#payList [data-pt=bank]').waitFor({state:'attached'});
    assert.equal(await p.locator('#payList [data-pt=quay]').count(),0,'khách chưa gõ số nhân viên mà đã thấy Trả tại cửa hàng');
    await p.locator('#f-gt').fill('0900 000 808'); await p.locator('#f-gt').press('Enter');
    const quay=p.locator('#payList [data-pt=quay]'); await quay.waitFor({state:'attached'});
    assert.match(await quay.innerText(),/Trả tại cửa hàng/);
    await quay.scrollIntoViewIfNeeded(); await quay.click();
    await p.waitForFunction(()=>{const x=document.querySelector('#payList [data-pt=quay]');return x&&x.getAttribute('aria-checked')==='true';},null,{timeout:5000});
    const h=await quay.evaluate(x=>x.getBoundingClientRect().height); assert.ok(h>=44,'dòng thấp hơn 44 px');
    assert.ok(await p.evaluate(()=>document.documentElement.scrollWidth)<=390,'390 px tràn');
    if(process.env.CHUP_L808)await p.locator('#payList').screenshot({path:process.env.CHUP_L808});
    await p.locator('#f-gt').fill('0911111111'); await p.locator('#f-gt').press('Enter');
    await p.waitForFunction(()=>!document.querySelector('#payList [data-pt=quay]'));
    assert.equal(await p.locator('#payList [data-pt=bank]').getAttribute('aria-checked'),'true','số lạ mà vẫn giữ Trả tại cửa hàng');
    await p.locator('#payBao').waitFor();
    const bn={ma:'YC-THU-0808',ten:'K. T.',mon:[{ten:'CANDLE',sl:1,thanh_tien:'650.000 đ'}],tien_banh:'650.000 đ',phi_giao:'Miễn phí',tong:'650.000 đ',
      cach_nhan:'Tự lấy tại Cửa hàng Sài Gòn',thanh_toan:'Trả tại cửa hàng',tt:{cach:'quay',trang_thai:'tai_quay',con:650000,con_chu:'650.000 đ',so_chu:'650.000 đ'}};
    await c.route(u=>new URL(String(u)).pathname.startsWith('/banh/xong'),r=>r.fulfill({contentType:'text/html; charset=utf-8',
      body:fs.readFileSync(root+'/vagabond/www/web_moi/xong.html','utf8').replace('{{ du_lieu }}',JSON.stringify({loai:'bien_nhan',bien_nhan:bn,nhan:{},lien_he:[],trang_chu:'/'}))
        .replace('{{ csrf_token }}','thu').replace('{{ chan_trang }}','').replace('{{ trang_chu }}','/').replace('{{ vgb_ga_head or "" }}','')}));
    const b=await c.newPage(); b.on('pageerror',e=>loi.push(String(e)));
    await b.goto(url+'/banh/xong/TOKEN808'); await b.locator('#bn-tt').waitFor();
    const chu=await b.locator('#bn-tt').innerText();
    assert.match(chu,/TRẢ TẠI CỬA HÀNG/); assert.match(chu,/650\.000/);
    assert.equal(await b.locator('#nut-the, .bn6-app, .bn6-chep').count(),0,'biên nhận Trả tại cửa hàng còn nút OnePay hay chuyển khoản');
    if(process.env.CHUP_L808_BN)await b.screenshot({path:process.env.CHUP_L808_BN});
    assert.deepEqual(loi,[]); await c.close();
  });
  await test('F98 v980 chia sẻ đúng bánh và tìm món toàn trang (anh Việt 23/12/2026): trên tên miền khách mở bánh thì tên trang, link chính thức, og theo bánh, đóng thì trả thẻ máy chủ; nút Chia sẻ đưa đúng link; kính lúp mở bảng tìm, bấm món mở đúng món; khung chọn bánh không còn nút Zalo',async()=>{
    const mien='https://thevagabondpatisserie.com';
    const c=await browser.newContext({viewport:{width:390,height:844},hasTouch:true,isMobile:true,timezoneId:'Asia/Ho_Chi_Minh'});
    /* Tên miền khách thật (đường sạch) phục vụ bằng máy chủ thử; thẻ máy chủ giả như trang chủ in ra. */
    await c.route('**/*',async r=>{
      const u=new URL(r.request().url()); if(u.origin!==mien)return r.abort();
      const man=!/^\/(assets|api|files)\//.test(u.pathname);
      let q=u.search; if(/hang_theo_mua/.test(u.pathname))q='?vgb_mua=noel';
      const f=await r.fetch({url:url+(man?'/web_moi/banh':u.pathname)+(man?'':q),headers:{}}).catch(()=>null); if(!f)return r.abort().catch(()=>{});
      if(!man)return r.fulfill({response:f}).catch(()=>{});
      const goc=mien+(u.pathname==='/in-season/classic-panettone'?'/mon/classic-panettone':u.pathname);
      return r.fulfill({response:f,body:(await f.text()).replace(/\{%[^%]*%\}/g,'').replace(/\{\{ seo\.title \| e \}\}/g,'Thẻ máy chủ').replace(/\{\{ seo\.url \| e \}\}/g,goc).replace(/\{\{ seo\.\w+ \| e \}\}/g,'')});
    });
    await c.route('**/api/method/vagabond.kiem_kho.con_tren_quay_web*',r=>r.fulfill({json:{message:{quay:[
      {ma:'TCV',ten:'Quầy Một',mon:[{ma:'M1',ten:'Sừng bò thử',gia:10000,con:12,giao:1}]},
      {ma:'NVHTN',ten:'Quầy Hai',mon:Array.from({length:30},(x,i)=>({ma:'NV'+i,ten:i===29?'Bánh thử nghiệm':'Món thứ '+i,gia:20000,con:3,giao:1}))}]}}}));
    await c.addInitScript(()=>{window.__chiaSe=[];Object.defineProperty(navigator,'share',{configurable:true,value:async x=>{window.__chiaSe.push(x);}});});
    const p=await c.newPage(); const loi=[]; p.on('pageerror',e=>loi.push(e.message));
    const the=()=>p.evaluate(()=>[document.title,document.querySelector('link[rel="canonical"]').href,document.querySelector('meta[property="og:url"]').content,document.querySelector('meta[property="og:title"]').content]);
    const cho=async(t,u)=>{await p.waitForFunction(([t,u])=>document.title.includes(t)&&document.querySelector('link[rel="canonical"]').href===u,[t,u],{timeout:5000}).catch(async()=>{throw new Error('chờ '+t+' '+u+', được '+JSON.stringify(await the()));});};
    await p.goto(mien+'/?utm_source=thu'); await p.locator('#grid-today button.card').first().waitFor(); await sleep(400);
    assert.deepEqual(await the(),['Thẻ máy chủ',mien+'/',mien+'/','Thẻ máy chủ'],'màn đầu giữ thẻ máy chủ');
    await p.locator('#grid-today button.card').first().tap(); await p.waitForURL(/\/banh\//);
    const link=mien+new URL(p.url()).pathname, ten=await p.locator('#s-name').innerText();
    await cho('The Vagabond Pâtisserie',link);
    assert.ok((await the())[0].toLowerCase().includes(ten.toLowerCase()),'tên trang có tên bánh');
    assert.equal(await p.locator('#sheet .cta a, #sheetMua .cta a').count(),0,'không còn nút Zalo cạnh Thêm vào giỏ');
    const hop=await p.evaluate(()=>['.chia-se','.close'].map(s=>{const b=document.querySelector('#sheet '+s).getBoundingClientRect();return [b.width,b.height,b.left,b.right].map(x=>Math.round(x*100)/100);})); // máy CI đo ra 43,99999
    assert.ok(hop.every(h=>h[0]>=44&&h[1]>=44)&&hop[0][3]<hop[1][2]&&hop[1][3]<=390,'nút Chia sẻ, Đóng 44 điểm, không đè nhau '+JSON.stringify(hop));
    await p.locator('#sheet .chia-se').tap(); await p.waitForFunction(()=>window.__chiaSe.length===1);
    assert.equal(await p.evaluate(()=>window.__chiaSe[0].url),link,'link chia sẻ đúng bánh, không kèm utm');
    await p.locator('#sheet .close').tap(); await cho('Bánh có sẵn hôm nay',mien+'/banh-co-san-hom-nay');
    /* Tìm món: con trỏ vào ô, khoá cuộn nền, không dấu, bấm mở đúng bánh mùa. */
    await p.locator('#mmTim').tap(); await p.waitForFunction(()=>document.activeElement&&document.activeElement.id==='timO');
    assert.equal(await p.evaluate(()=>getComputedStyle(document.documentElement).overflow),'hidden');
    await p.fill('#timO','PANET'); await p.locator('[data-nhom="season"] .tm-mon').first().waitFor();
    const nho=await p.$$eval('#timBang a,#timBang button',a=>a.filter(x=>x.getBoundingClientRect().height<44).map(x=>x.className));
    assert.deepEqual(nho,[],'nút, dòng trong bảng tìm từ 44');
    assert.deepEqual(await p.$$eval('#timBang *',a=>a.filter(x=>x.childElementCount===0&&x.textContent.trim()&&parseFloat(getComputedStyle(x).fontSize)<13).map(x=>x.textContent)),[],'chữ từ 13');
    assert.equal(await p.locator('#timBang a[href*="zalo"]').count(),0,'bảng tìm không có nút nhắn tin');
    await p.locator('[data-nhom="season"] .tm-mon').first().tap(); await p.waitForURL(/\/in-season\/classic-panettone$|\/in-season\/classic-panettone\?/);
    await cho('Panettone',mien+'/in-season/classic-panettone');
    assert.equal(await p.locator('#sheetMua .cta a').count(),0);
    await p.keyboard.press('Escape'); await cho('Bánh có sẵn hôm nay',mien+'/banh-co-san-hom-nay');
    /* Món chỉ có ở cửa hàng thứ hai: mở đúng cửa hàng, cuộn tới món. */
    await p.locator('#mmTim').tap(); await p.fill('#timO','thu nghiem'); await p.locator('[data-nhom="store"] .tm-mon').tap(); await p.waitForURL(/\/in-store/);
    await p.locator('.tm-noi[data-ma="NV29"]').waitFor(); const y=await p.$eval('[data-ma="NV29"]',e=>e.getBoundingClientRect().top); assert.ok(y>0&&y<844,'món nằm trong màn');
    /* Esc đóng, trả con trỏ về kính lúp; không khớp thì có câu báo. */
    await p.locator('#mmTim').tap(); await p.fill('#timO','khongcomon'); await p.waitForFunction(()=>/Không có món nào khớp/.test(document.getElementById('timBao').textContent));
    await p.keyboard.press('Escape'); assert.equal(await p.evaluate(()=>[document.getElementById('timBang').hidden,document.activeElement.id].join()),'true,mmTim');
    assert.equal(await p.evaluate(()=>document.documentElement.scrollWidth),390,'390 không tràn');
    /* Mở thẳng link bánh mùa: giữ link chính thức /mon máy chủ in cho Google. */
    await p.goto(mien+'/in-season/classic-panettone'); await p.locator('#sheetMua.open #sm-name').waitFor(); await sleep(500);
    assert.deepEqual((await the()).slice(0,2),['Thẻ máy chủ',mien+'/mon/classic-panettone'],'nạp thẳng không đè thẻ máy chủ');
    assert.deepEqual(loi,[]); await c.unrouteAll({behavior:'ignoreErrors'}); await c.close();
  });
  await test('F99 v1017 link từng mục (anh Việt 24/12/2026): chạm vào trang chủ thì địa chỉ, link chính thức thành /banh-co-san-hom-nay, giữ utm; mở thẳng link mục nào thì thanh Đang xem ở đầu màn, đúng mục; mở trang chủ thì vẫn ở đầu trang; khách chạm rồi thì trang không tự cuộn',async()=>{
    const mien='https://thevagabondpatisserie.com';
    const c=await browser.newContext({viewport:{width:390,height:844},hasTouch:true,isMobile:true,timezoneId:'Asia/Ho_Chi_Minh'});
    await c.route('**/*',async r=>{
      const u=new URL(r.request().url()); if(u.origin!==mien)return r.abort();
      const man=!/^\/(assets|api|files)\//.test(u.pathname);
      let q=u.search; if(/hang_theo_mua/.test(u.pathname))q='?vgb_mua=noel';
      const f=await r.fetch({url:url+(man?'/web_moi/banh':u.pathname)+(man?'':q),headers:{}}).catch(()=>null); if(!f)return r.abort().catch(()=>{});
      if(!man)return r.fulfill({response:f}).catch(()=>{});
      return r.fulfill({response:f,body:(await f.text()).replace(/\{%[^%]*%\}/g,'').replace(/\{\{ seo\.title \| e \}\}/g,'Thẻ máy chủ').replace(/\{\{ seo\.url \| e \}\}/g,mien+u.pathname).replace(/\{\{ seo\.\w+ \| e \}\}/g,'')});
    });
    const p=await c.newPage(); const loi=[]; p.on('pageerror',e=>loi.push(e.message));
    /* Banner cao nạp sau: chỗ đứng phải giữ đúng khi banner đẩy trang xuống. */
    await p.addInitScript(()=>{window.addEventListener('DOMContentLoaded',()=>setTimeout(()=>{const b=document.getElementById('noi-dung-marketing');if(b)b.style.minHeight='700px';},900));});
    const link=()=>p.evaluate(()=>document.querySelector('link[rel="canonical"]').href);
    await p.goto(mien+'/?utm_source=thu'); await p.locator('#grid-today button.card').first().waitFor(); await sleep(1300);
    assert.deepEqual([await link(),p.url(),await p.evaluate(()=>scrollY)],[mien+'/',mien+'/?utm_source=thu',0],'chưa chạm: trang chủ nguyên');
    await p.locator('#ngayBan').tap(); await p.waitForURL(mien+'/banh-co-san-hom-nay?utm_source=thu'); await sleep(100);
    assert.equal(await link(),mien+'/banh-co-san-hom-nay','link chia sẻ của trình duyệt');
    await p.locator('.mm-nut-mo').tap(); await p.locator('#mmBang [data-tab="order"]').tap(); await p.waitForURL(/\/dat-truoc/);
    await p.locator('.mm-nut-mo').tap(); await p.locator('#mmBang [data-tab="today"]').tap(); await p.waitForURL(/\/banh-co-san-hom-nay/);
    for(const [d,ten] of [['/banh-co-san-hom-nay','Bánh ổ hôm nay'],['/dat-truoc','Đặt bánh ổ trước'],['/in-season','Đặt bánh của mùa'],['/ve-su-kien','Vé sự kiện'],['/uu-dai','Ưu đãi'],['/tuyen-dung','Tuyển dụng']]){
      await p.goto(mien+d); await sleep(1700);
      const x=await p.evaluate(()=>[document.querySelector('.mm-dang-ten').innerText,document.querySelector('.mm-hang').getBoundingClientRect().top]);
      assert.equal(x[0],ten); assert.ok(x[1]>=0&&x[1]<90,d+' thanh Đang xem phải ở đầu màn, đang ở '+x[1]);
      assert.equal(await link(),mien+d);
    }
    await p.goto(mien+'/dat-truoc'); await p.locator('.mm-nut-mo').waitFor(); await sleep(300);
    await p.evaluate(()=>{window.dispatchEvent(new Event('touchstart'));window.scrollTo(0,0);}); await sleep(1500);
    assert.equal(await p.evaluate(()=>scrollY),0,'khách đã chạm thì không giật trang');
    assert.deepEqual(loi,[]); await c.unrouteAll({behavior:'ignoreErrors'}); await c.close();
  });
  await test('F100 v1171 Codex #1172: nhãn dài Marketing tự soạn thì xuống dòng trong khung 390 px, nhãn ngắn vẫn một dòng',async()=>{
    const p=await context.newPage(); await p.goto(url+'/web_moi/banh'); await p.locator('.dtt-phan').first().waitFor();
    const x=await p.evaluate(()=>{
      const dai='Hôm nay đã hết khung giờ nhận bánh. Quý khách vui lòng đặt trước để nhận bánh vào ngày mai.';
      const o=document.querySelector('.dtt-phan'); o.textContent='Khung nhận kế tiếp ·';
      const mot=o.getBoundingClientRect().height, dong=parseFloat(getComputedStyle(o).lineHeight);
      const ra=[]; const do_=(ten,e)=>{e.textContent=dai+' '+dai;const r=e.getBoundingClientRect();ra.push([ten,r.left>=0&&r.right<=innerWidth&&e.scrollWidth<=e.clientWidth+1]);};
      do_('dòng trạng thái',o);
      const sz=[...document.querySelectorAll('.c-sizes .sz')].find(e=>e.getClientRects().length); if(sz)do_('cỡ bánh',sz);
      const m=document.querySelector('.c-sizes')||document.body,t=document.createElement('span');t.className='tag-co-san';m.appendChild(t);do_('nhãn có sẵn',t);
      return {ra,mot:mot<dong*1.6};});
    for(const m of ['#/','#/dat-truoc','#/in-season','#/in-store','#/ve-su-kien']){ await p.goto(url+'/web_moi/banh'+m); await p.waitForTimeout(250);
      assert.deepEqual(await p.evaluate(()=>[...document.querySelectorAll('.meta .num')].map(e=>e.textContent.trim()).filter(c=>/^\d/.test(c))),[],m+' còn số mục riêng, lệch thanh Đang xem'); }
    assert.equal(x.mot,true,'nhãn ngắn phải nằm trên một dòng');
    assert.deepEqual(x.ra,[['dòng trạng thái',true],['cỡ bánh',true],['nhãn có sẵn',true]]); await p.close();
  });
  await test('F101 v1188 Bánh sỉ (anh Việt 29/12/2026): chỗ nhận mã không logo kênh nào, hai nút Zalo và WhatsApp cùng cỡ cùng kiểu',async()=>{
    const p=await context.newPage();
    await p.route('**/api/method/vagabond.banh_si.*',r=>r.fulfill({json:{message:r.request().url().includes('san_sang')?{otp:1,kenh_ma:{zalo:1,whatsapp:1}}:{ok:0}}}));
    await p.goto(url+'/web_moi/banh-si'); await p.locator('[data-si-the=dn]').click();
    await p.locator('[data-si-gui-ma=whatsapp]').waitFor();
    assert.equal(await p.locator('#siCua img').count(),0,'thẻ đăng nhập không còn logo');
    const kieu=await p.locator('[data-si-gui-ma]').evaluateAll(ds=>ds.map(e=>{const r=e.getBoundingClientRect(),s=getComputedStyle(e),v=getComputedStyle(e,'::before');
      return [Math.round(r.width),Math.round(r.height),s.fontFamily,s.fontSize,s.fontWeight,s.color,s.borderRadius,v.backgroundColor].join('|');}));
    assert.equal(kieu.length,2); assert.equal(kieu[0],kieu[1],'hai nút phải giống hệt nhau');
    await p.locator('[data-si-the=dk]').click(); assert.equal(await p.locator('#siCua img').count(),0,'thẻ đăng ký không còn logo');
    await p.close();
  });
  await test('F102 v1188 Codex #1199: nhãn trang Bánh sỉ Marketing sửa dài hơn thì xuống dòng, không đẩy nút ra ngoài màn 390 px; nhãn ngắn vẫn một dòng',async()=>{
    const don=(ma,them)=>({ma,ngay:'2027-01-05',so_cai:80,tong:2560000,con_lai:2560000,trang_thai:'cho_giao',nhan:'Chờ giao',lich_khach:'chờ Sales chốt ngày',tra_truoc:1,...them});
    const toi={ok:1,ten:'Café Thử Nghiệm',cuoi_ky:0,ky_no:15,hom_nay:'2026-12-29',ngay_som:'2026-12-31',so_ngay:2,giao:null,no:null,lich_su:[],don_truoc:{ma:'SI-000',ngay:'2026-12-20',dong:[{ma:'A1',sl:5}],bo:0},
      mon:[{ma:'A1',ten:'Croissant bơ Échiré',nhom:'',gia:32000,muc:[[1,32000],[50,30000],[200,28000]],anh:'',dvt:'Cái'}],
      sap_giao:[don('SI-001',{trang_thai:'cho_tt'}),don('SI-002',{lich:'cho_khach',ngay_muon:'2027-01-05',ngay_xn:'2027-01-06'})]};
    for (const [ten,m,bam] of [['đăng ký',{ok:0},null],['đăng nhập',{ok:0},'[data-si-the=dn]'],['đặt hàng',toi,'[data-si-tab=dat]'],['tài khoản',toi,'[data-si-tab=tai_khoan]']]) {
      const c=await browser.newContext({viewport:{width:390,height:844},timezoneId:'Asia/Ho_Chi_Minh'}), p=await c.newPage();
      await p.route('**/api/method/vagabond.banh_si.*',r=>r.fulfill({json:{message:r.request().url().includes('san_sang')?{otp:1,kenh_ma:{zalo:1,whatsapp:1}}:m}}));
      await p.goto(url+'/web_moi/banh-si'); if(bam) await p.locator(bam).click(); await p.waitForTimeout(400);
      const kq=await p.evaluate(()=>{
        const S='.si button:not(.si-qty button),.si a:not(.logo-anh):not(.si-logo),.si small,.si em,.si-lbl,.si-note,.si-goi-y,.si-mon .c-name,.si-mon .sz,.si .sec h2,.si-ngay-khac .note p,.si-sum span,.si-ly-do span';
        const la=[...document.querySelectorAll(S)].map(e=>{while(e.children.length&&[...e.childNodes].every(n=>n.nodeType===1||!n.textContent.trim()))e=[...e.children].reverse().find(x=>x.textContent.trim())||e.lastElementChild;return e;}).filter(e=>e&&e.tagName!=='IMG'&&!e.closest('svg'));
        const dong=e=>{const r=document.createRange();r.selectNodeContents(e);return new Set([...r.getClientRects()].map(x=>Math.round(x.top))).size;};
        const ngan=[...document.querySelectorAll('.si-gat button,.si-mon .sz,.si-o-chon span,.si-btn2,.si-dn-dau')].filter(e=>dong(e)>1).map(e=>e.textContent);
        const loi=[];
        for(const e of new Set(la)){const cu=e.innerHTML; e.textContent=(e.textContent+' (đã gồm VAT, áp dụng cho mọi đơn của quý khách trong tháng này)');
          for(const x of document.querySelectorAll('.si button:not(.rail button),.si a,.si td,.si label,.si-sum,.si-mon,.si-mon .c-body,.si .sec,.si-ngay-khac .note')){const r=x.getBoundingClientRect(); if(r.width&&(r.right>innerWidth+1||r.left<-1)){loi.push((e.className||e.tagName)+' > '+(x.className||x.tagName));break;}}
          const o=e.closest('button,a')||e; if(o.scrollWidth>o.clientWidth+2&&o.clientWidth)loi.push('chữ tràn '+(o.className||o.tagName));
          e.innerHTML=cu;}
        return {so:la.length,ngan,loi:[...new Set(loi)]};});
      assert.ok(kq.so>5,ten+' có nhãn để thử'); assert.deepEqual(kq.loi,[],ten+': nhãn dài'); assert.deepEqual(kq.ngan,[],ten+': nhãn mặc định phải một dòng'); await c.close(); }
  });
  await test('F103 v1188 Bánh sỉ (anh Việt ghim 29/12/2026): hàng ngày, ô phường, chân trang giống hệt trang đặt bánh; gửi đơn mang đúng ngày và phường; địa chỉ đã lưu không sửa thì gửi nguyên',async()=>{
    const kieu=(p,ds)=>p.evaluate(ds=>ds.map(s=>{const e=document.querySelector(s); if(!e)return s+' thiếu'; const c=getComputedStyle(e);
      return [s,c.padding,c.margin,c.fontFamily,c.fontSize,c.fontWeight,c.color,c.borderRadius,c.backgroundColor,c.minHeight.replace('auto','0px')].join('|');}),ds);
    const NGAY=['.rail','.rail .day.on','.rail .day.on span','.rail .day.on b'], CHAN=['#chanTrang','.ctr-moi','.ctr-moi-h','#ctrChonBanh','#ctrDatBan','.ctr-day'];
    const b=await context.newPage(); await b.goto(url+'/web_moi/banh#/dat-truoc'); await b.locator('#rail .day.on').waitFor(); await b.waitForTimeout(600); const mauNgay=await kieu(b,NGAY), mauChan=await kieu(b,CHAN); await b.close();
    for (const giao of [null,{nguoi_nhan:'Người Thử',sdt_nhan:'0900000000',dia_chi:'12 Đường Thử, Phường Thử Nghiệm',duong:'12 Đường Thử',phuong_ma:'P2'}]) {
      const p=await context.newPage(), gui=[]; await p.setViewportSize({width:390,height:844});
      await p.route('**/api/method/vagabond.don_web.cau_hinh_web*',async r=>{const q=await r.fetch(),d=await q.json(); d.message.phuong=[{ma:'P1',ten:'Phường Bến Thử',khu:'q1',quan_cu:'Quận 1',cu:[],loai:''},{ma:'P2',ten:'Phường Thử Nghiệm',khu:'q1',quan_cu:'Quận 1',cu:[],loai:''}]; await r.fulfill({response:q,json:d});});
      await p.route('**/api/method/vagabond.banh_si.*',r=>{const u=r.request().url(); if(/dat_hang|gui_don|\.dat(\?|$)/.test(u))gui.push(r.request().postData()||u);
        return r.fulfill({json:{message:u.includes('san_sang')?{otp:1,kenh_ma:{zalo:1,whatsapp:1}}:{ok:1,ten:'Café Thử',ky_no:15,hom_nay:'2026-12-29',ngay_som:'2026-12-31',so_ngay:2,giao,no:null,lich_su:[],sap_giao:[],
          mon:[{ma:'A1',ten:'Croissant bơ Échiré',nhom:'',gia:32000,muc:[[1,32000]],anh:'',dvt:'Cái'}]}}});});
      await p.goto(url+'/web_moi/banh-si'); await p.locator('#siDat').waitFor(); await p.locator('.si-qty button').last().click(); await p.locator('#siNgay .day').nth(2).click(); await p.locator('#siNgay .day.on').waitFor(); await p.waitForTimeout(600);
      assert.deepEqual(await kieu(p,NGAY),mauNgay,'hàng ngày'); {const x=await kieu(p,CHAN); assert.deepEqual(x.filter((v,i)=>v!==mauChan[i]).concat(mauChan.filter((v,i)=>v!==x[i])),[],'chân trang')};
      assert.equal(await p.locator('[name=si_ngay]').inputValue(),'','ngày đã chọn trên hàng ngày thì ô Ngày khác để trống'); assert.equal(await p.locator('[data-si-gui]').innerText().then(x=>x.trim().toLowerCase()),'gửi đơn');
      assert.equal(await p.evaluate(()=>document.documentElement.scrollWidth),390);
      if(!giao){ await p.locator('[name=si_dia_chi]').fill('5 Đường Mới'); await p.locator('#f-phuong').fill('ben thu'); await p.locator('#phuongDs button').first().click(); }
      await p.locator('[data-si-gui]').click(); await p.waitForFunction(()=>1); for(let i=0;i<30&&!gui.length;i++)await p.waitForTimeout(100);
      assert.equal(gui.length,1); const than=decodeURIComponent(gui[0].replace(/\+/g,' '));
      assert.match(than,/2027-01-02/); assert.match(than,giao?/12 Đường Thử, Phường Thử Nghiệm/:/5 Đường Mới/); if(!giao)assert.match(than,/P1/);
      await p.close(); }
  });
  await test('F104 v1248 Bánh sỉ trên máy tính dàn hết bề ngang như trang đặt bánh: cùng lề, cùng lưới thẻ món, hai cột; điện thoại một cột không tràn; đủ số thì sáng đúng mức giá',async()=>{
    const mon=['Croissant bơ Échiré','Pain au chocolat','Kouign amann caramel muối biển Guérande','Croissant hạnh nhân','Pain suisse'].map((ten,i)=>({ma:'A'+i,ten,nhom:'',gia:32000,muc:i?[[1,32000]]:[[1,32000],[50,30000],[200,28000]],anh:'',dvt:'Cái'}));
    const toi={ok:1,ten:'Café Thử',cuoi_ky:0,ky_no:15,hom_nay:'2026-12-29',ngay_som:'2026-12-31',so_ngay:2,giao:null,no:null,lich_su:[],sap_giao:[],mon};
    const mo=async(rong,m)=>{const c=await browser.newContext({viewport:{width:rong,height:900},timezoneId:'Asia/Ho_Chi_Minh'}),p=await c.newPage();
      await p.route('**/api/method/vagabond.banh_si.*',r=>r.fulfill({json:{message:r.request().url().includes('san_sang')?{otp:1,kenh_ma:{zalo:1,whatsapp:1}}:m}}));
      await p.goto(url+'/web_moi/banh-si'); await p.locator(m.ok?'#siDat':'#siDangKy').waitFor(); await p.waitForTimeout(300); return p;};
    const o=(p,s,i=0)=>p.locator(s).nth(i).evaluate(e=>{const r=e.getBoundingClientRect();return {x:Math.round(r.left),p:Math.round(r.right),y:Math.round(r.top),w:Math.round(r.width)};});
    const tran=p=>p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth);
    const kieu=(p,ds)=>p.evaluate(ds=>ds.map(s=>{const e=document.querySelector(s),c=getComputedStyle(e);return [c.fontFamily,c.fontSize,c.lineHeight,c.color,c.letterSpacing,c.textTransform].join('|');}),ds);
    for (const rong of [768,1024,1440]) {
      const c=await browser.newContext({viewport:{width:rong,height:900},timezoneId:'Asia/Ho_Chi_Minh'}),b=await c.newPage(); await b.goto(url+'/web_moi/banh#/dat-truoc'); await b.locator('#grid-cake .card').first().waitFor(); await b.waitForTimeout(500);
      const luoi=e=>e.evaluate(x=>getComputedStyle(x).gridTemplateColumns), mau=await luoi(b.locator('#grid-cake')), moc=await o(b,'#grid-cake'), chu=await kieu(b,['#order .h1','#order .sec h2','#grid-cake .c-name','#grid-cake .c-price']);
      const anh=await b.locator('#grid-cake .ph').first().evaluate(e=>getComputedStyle(e).borderRadius);
      const p=await mo(rong,toi); assert.equal(await luoi(p.locator('.si-luoi')),mau,rong+': số cột và bề ngang thẻ'); const l=await o(p,'.si-luoi'); assert.deepEqual([l.x,l.p],[moc.x,moc.p],rong+': cùng lề');
      assert.deepEqual(await kieu(p,['#siDat .h1','#siDat .sec h2','.si-luoi .c-name','.si-luoi .c-price']),chu,rong+': cùng kiểu chữ'); assert.equal(await p.locator('.si-luoi .ph').first().evaluate(e=>getComputedStyle(e).borderRadius),anh,'góc ảnh');
      const t=await o(p,'.si-cot',0),f=await o(p,'.si-cot',1); if(rong>=900){assert.equal(t.y,f.y); assert.ok(f.x>t.p); assert.equal(f.p,moc.p);} else assert.ok(f.y>t.y);
      assert.ok(await tran(p)); const n=await mo(rong,{ok:0}),mo_dau=await o(n,'#siMoDau'),cua=await o(n,'#siCua'),chan=await o(n,'.ctr-luoi');
      if(rong>=900){assert.equal(mo_dau.y,cua.y,'thẻ đăng ký cạnh phần giới thiệu'); assert.deepEqual([mo_dau.x,cua.p],[chan.x,chan.p],'thẳng lề chân trang'); assert.ok(Math.abs(mo_dau.w-cua.w)<=1,'hai cột bằng nhau');} else assert.ok(cua.y>mo_dau.y);
      assert.ok(await tran(n)); await c.close(); await p.context().close(); await n.context().close(); }
    for (const rong of [320,390]) { const p=await mo(rong,toi); assert.ok(await tran(p),rong+' tràn'); const x=await o(p,'.si-mon',0),y=await o(p,'.si-mon',1); assert.equal(x.x,y.x); assert.ok(y.y>x.y,'mỗi món một dòng');
      await p.locator('[data-si-sl=A0]').fill('60'); await p.waitForTimeout(100); assert.deepEqual(await p.locator('.si-mon .sz.has').allInnerTexts(),['Từ 50 cái 30.000 đ']); assert.equal(await p.locator('[data-si-tam]').innerText(),'1.800.000 đ');
      const s=await p.locator('.si-mon').evaluateAll(ds=>ds.flatMap(d=>[...d.querySelectorAll('.si-qty button')].map(e=>e.getBoundingClientRect())).every(r=>r.width>=44&&r.height>=44)); assert.ok(s,'nút 44'); await p.context().close(); }
  });
  await test('F105 v1336 ảnh nhẹ trên trang quét QR (anh Việt 01/01/2027): thẻ món, bảng chọn, giỏ tải bản nhẹ, không tải ảnh gốc; bản nhẹ mất thì về ảnh gốc; món chưa có bản nhẹ dùng ảnh gốc',async()=>{
    const c=await browser.newContext({viewport:{width:390,height:844},hasTouch:true,isMobile:true,timezoneId:'Asia/Ho_Chi_Minh'});
    const tai=[],anh=Buffer.from('iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNkYPhfDwAChwGA60e6kgAAAABJRU5ErkJggg==','base64');
    await c.route('**/files/**',r=>{const u=new URL(r.request().url()).pathname;tai.push(u);return /mat\.webp$/.test(u)?r.fulfill({status:404}):r.fulfill({body:anh,contentType:'image/png'});});
    const J=m=>r=>r.fulfill({json:{message:m}}), mon=(ma,ten,a)=>({ma,ten,anh:a,gia:50000,con:9,nhom:'Bánh nướng',tai_ban:1,giao:1});
    await c.route('**/api/method/vagabond.kiem_kho.con_tren_quay_web*',J({anh_nhe:{'/files/a.jpg':'/files/vgb_khach/a.webp','/files/b.jpg':'/files/vgb_khach/mat.webp'},quay:[{ma:'TCV',ten:'Quầy Một',ten_ngan:'Một',
      mon:[mon('A','Bánh thử A','/files/a.jpg'),mon('B','Bánh thử B','/files/b.jpg'),mon('C','Bánh thử C','/files/c.jpg')],do_uong:[],topping:[],combo:[],hot:[]}]}));
    await c.route('**/api/method/vagabond.goi_mon_ban.mo_ban*',J({ok:1,diem:'TCV',ten:'Quầy Một',ban:'1',mo_cua:1,gio:'7:00 - 22:00',gioi_thieu:0}));
    const p=await c.newPage(); await p.goto(url+'/web_moi/banh?diem=TCV&ban=1&k=0123456789abcdef#/in-store');
    const src=ma=>p.locator('.oo-the[data-ma="'+ma+'"] img').first().getAttribute('src');
    await p.locator('.oo-the[data-ma="C"] img').first().waitFor();
    for(const ma of ['A','B','C'])await p.locator('.oo-the[data-ma="'+ma+'"]').first().scrollIntoViewIfNeeded();
    await p.waitForFunction(()=>{const i=document.querySelector('.oo-the[data-ma="B"] img');return i.getAttribute('src')==='/files/b.jpg'&&i.naturalWidth>0;},null,{timeout:5000});
    assert.deepEqual([await src('A'),await src('B'),await src('C')],['/files/vgb_khach/a.webp','/files/b.jpg','/files/c.jpg']);
    await p.locator('.oo-the[data-ma="A"] .oo-anh').first().tap(); await p.locator('#gbChon.open').waitFor();
    assert.equal(await p.locator('#gbChon .gb-anh img').getAttribute('src'),'/files/vgb_khach/a.webp','bảng chọn');
    await p.locator('#gbThemLy').tap(); await p.locator('#gbXemGio').tap(); await p.locator('#gbGio.open').waitFor();
    assert.equal(await p.locator('#gbGio .gb-dong-anh img').getAttribute('src'),'/files/vgb_khach/a.webp','giỏ');
    assert.ok(!tai.includes('/files/a.jpg'),'không tải ảnh gốc khi đã có bản nhẹ '+tai.join());
    await c.close();
  });
  assert.deepEqual(errors,[]);
  console.log(`${passed} ca DOM đạt`);
} finally {if(browser)await browser.close();server.kill();}})().catch(e=>{console.error(e);process.exitCode=1;});
