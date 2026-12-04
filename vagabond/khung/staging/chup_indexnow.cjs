// v715: chụp mục "IndexNow cho Bing" ở Cài đặt Vagabond trên site preview của CI (ảnh JPEG làm
// bằng chứng nghiệm thu: ô bật, ô khoá, hai nút, dòng Lần gửi gần nhất).
const path = require('path');
const {chromium} = require('playwright');

(async () => {
  if (process.env.GITHUB_ACTIONS !== 'true') throw new Error('Chỉ chạy trên CI riêng.');
  const goc = 'http://127.0.0.1:8000', dich = process.env.VGB_ARTIFACTS;
  if (!dich) throw new Error('Thiếu thư mục bằng chứng.');
  const trinh = await chromium.launch({headless: true});
  try {
    const canh = await trinh.newContext({viewport: {width: 1280, height: 900}, serviceWorkers: 'block'});
    await canh.route('**/*', r => new URL(r.request().url()).origin === goc ? r.continue() : r.abort());
    const dn = await canh.request.post(goc + '/api/method/login', {form: {usr: 'Administrator', pwd: 'bench-only-admin'}});
    if (!dn.ok()) throw new Error('Không đăng nhập được site CI: ' + dn.status());
    const trang = await canh.newPage();
    await trang.goto(goc + '/app/vagabond-settings', {waitUntil: 'domcontentloaded'});
    await trang.locator('.form-tabs .nav-link', {hasText: 'Web'}).first().click({timeout: 60000});
    const o = trang.locator('[data-fieldname="indexnow_lan_gui"]').first();
    await o.scrollIntoViewIfNeeded({timeout: 30000});
    for (const f of ['indexnow_bat', 'indexnow_khoa', 'indexnow_tao_khoa', 'indexnow_gui_het', 'indexnow_lan_gui']) {
      if (!(await trang.locator('[data-fieldname="' + f + '"]').first().isVisible())) throw new Error('Không thấy ô ' + f + ' ở Cài đặt Vagabond.');
    }
    await trang.locator('[data-fieldname="sec_indexnow"]').first().scrollIntoViewIfNeeded().catch(() => {});
    await trang.waitForTimeout(800);
    await trang.screenshot({path: path.join(dich, 'cai-dat-indexnow.jpg'), type: 'jpeg', quality: 85});
    console.log('Đã chụp mục IndexNow ở Cài đặt Vagabond.');
    // TAM: in ảnh ra log một lần để gửi anh Việt nghiệm thu, gỡ ở commit sau.
    await trang.screenshot({path: '/tmp/idx.jpg', type: 'jpeg', quality: 55});
    console.log('ANH_B64 ' + require('fs').readFileSync('/tmp/idx.jpg').toString('base64'));
  } finally { await trinh.close(); }
})().catch(e => { console.error(e); process.exitCode = 1; });
