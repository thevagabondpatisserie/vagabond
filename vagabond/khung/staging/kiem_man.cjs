// #257: mở app thật qua HTTP trên bench CI, lưu lỗi và thời gian từng màn.
// Đây là kiểm mở màn, chưa thay các ca E2E ghi sổ và kiểm GL/SLE.
const fs = require('fs');
const path = require('path');
const {chromium} = require('playwright');

(async () => {
  if (process.env.GITHUB_ACTIONS !== 'true') throw new Error('Chỉ chạy trên CI riêng.');
  const goc = 'http://127.0.0.1:8000';
  const dich = process.env.VGB_ARTIFACTS;
  if (!dich) throw new Error('Thiếu thư mục bằng chứng.');
  const trinh = await chromium.launch({headless: true});
  const ket = [];
  try {
    for (const rong of [390, 1280]) {
      const canh = await trinh.newContext({viewport: {width: rong, height: 900}, serviceWorkers: 'block'});
      // Không gửi telemetry, ảnh ngoài hay API của nhà cung cấp thật.
      await canh.route('**/*', r => new URL(r.request().url()).origin === goc ? r.continue() : r.abort());
      const dangNhap = await canh.request.post(goc + '/api/method/login', {form: {usr: 'Administrator', pwd: 'bench-only-admin'}});
      if (!dangNhap.ok()) throw new Error('Không đăng nhập được site CI: ' + dangNhap.status());
      await canh.tracing.start({screenshots: true, snapshots: true});
      for (const [duong, nhan, sanSang] of [
        // v1097: người có quyền Bán hàng, Kế toán mở link Vận đơn thì vào màn Đơn hàng.
        ['van-don', 'Đơn hàng', '#sddNhieu'],
        ['ho-so-thanh-toan', 'Hồ sơ', '#hsTimO'],
        ['san-xuat', 'Lệnh sản xuất', '#mNoBom'],
        ['don-mua-hang', 'Đơn mua', '#poTim'],
        ['hoa-don-ban', 'Hoá đơn', '#ktBanTim']
      ]) {
        const trang = await canh.newPage();
        const loi = [], api = [], taiHong = [], phepDo = [];
        trang.on('pageerror', e => loi.push(e.message));
        trang.on('requestfailed', r => taiHong.push({
          duong: new URL(r.url()).pathname, loi: r.failure()?.errorText || 'requestfailed'
        }));
        trang.on('response', r => {if (r.url().includes('/api/')) api.push({duong: new URL(r.url()).pathname, status: r.status()});});
        // Chỉ đo metadata mạng, không lưu request/response body hoặc cookie.
        // requestfinished đến sau khi đọc đủ body, khác thời gian chỉ nhận headers.
        trang.on('requestfinished', r => {
          if (!r.url().includes('/api/')) return;
          phepDo.push((async () => {
            const moc = r.timing();
            const co = await r.sizes();
            return {duong: new URL(r.url()).pathname,
              ms: moc.responseEnd,
              ttfb_ms: moc.responseStart >= 0 && moc.requestStart >= 0
                ? moc.responseStart - moc.requestStart : null,
              response_body_bytes: co.responseBodySize,
              response_headers_bytes: co.responseHeadersSize};
          })().then(value => ({status: 'fulfilled', value}),
            reason => ({status: 'rejected', reason: String(reason)})));
        });
        const batDau = Date.now();
        let dat = false;
        try {
          const html = await trang.goto(goc + '/' + duong, {waitUntil: 'load', timeout: 60000});
          if (!html || !html.ok()) throw new Error('Trang trả HTTP ' + (html ? html.status() : 'không có phản hồi'));
          await trang.locator('#vgb .vh b').filter({hasText: nhan}).waitFor({timeout: 60000});
          // Chỉ nhận màn có control cuối cùng, không coi chữ "Đang tải" là sẵn sàng.
          await trang.locator(sanSang).waitFor({state: 'visible', timeout: 60000});
          const than = await trang.locator('#vgb').innerText();
          if (/Loi khoi dong|Traceback|Không tải được/.test(than)) throw new Error('Màn hiện lỗi tải.');
          if (loi.length || api.some(r => r.status >= 400)) throw new Error('Có lỗi JS/API.');
          dat = true;
        } catch (e) {loi.push(e.message);}
        const ms = Date.now() - batDau;
        const doMang = await Promise.all(phepDo);
        const kq = {duong, rong, dat, ms, api, loi, taiHong,
          mang: doMang.filter(x => x.status === 'fulfilled').map(x => x.value),
          loiDoMang: doMang.filter(x => x.status === 'rejected').map(x => String(x.reason))};
        ket.push(kq);
        // Xuất từng ca để log chỉ rõ màn nào hỏng, không đợi cả10 ca.
        console.log(JSON.stringify(kq));
        if (!dat) fs.writeFileSync(path.join(dich, duong + '-' + rong + '-loi.html'), await trang.content());
        await trang.screenshot({path: path.join(dich, duong + '-' + rong + '.png'), fullPage: true});
        await trang.close();
      }
      await canh.tracing.stop({path: path.join(dich, 'man-' + rong + '.zip')});
      await canh.close();
    }
  } finally {
    await trinh.close();
    fs.writeFileSync(path.join(dich, 'mo-man.json'), JSON.stringify(ket, null, 2));
  }
  console.log(JSON.stringify({tong: ket.length, dat: ket.filter(x => x.dat).length, ket}, null, 2));
  if (ket.length !== 10 || ket.some(x => !x.dat)) process.exitCode = 1;
})().catch(e => {console.error(e); process.exitCode = 1;});
