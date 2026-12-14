// v808 (#772): chụp màn Desk Món có ô "Bếp phụ trách (ưu tiên hơn nhóm)" chọn D1,
// trên bench CI riêng (bench-ci.localhost, dữ liệu giả từ bep_d1_ci.py). Không phải site thật.
const fs = require('fs');
const path = require('path');
const {chromium} = require('playwright');

(async () => {
  if (process.env.GITHUB_ACTIONS !== 'true') throw new Error('Chỉ chạy trên CI riêng.');
  const goc = 'http://127.0.0.1:8000';
  const dich = process.env.VGB_ARTIFACTS;
  if (!dich) throw new Error('Thiếu thư mục bằng chứng.');
  const ma = 'KT808-ANH-D1';
  const trinh = await chromium.launch({headless: true});
  const ket = {moi_truong: 'bench CI bench-ci.localhost, dữ liệu giả, không phải site thật'};
  try {
    for (const rong of [390, 1280]) {
      const canh = await trinh.newContext({viewport: {width: rong, height: 900}, serviceWorkers: 'block', deviceScaleFactor: 2});
      await canh.route('**/*', r => new URL(r.request().url()).origin === goc ? r.continue() : r.abort());
      const dn = await canh.request.post(goc + '/api/method/login', {form: {usr: 'Administrator', pwd: 'bench-only-admin'}});
      if (!dn.ok()) throw new Error('Không đăng nhập được site CI: ' + dn.status());
      const trang = await canh.newPage();
      const loi = [];
      trang.on('pageerror', e => loi.push(e.message));
      for (const luot of ['mo', 'tai_lai']) {
        if (luot === 'mo') await trang.goto(goc + '/app/item/' + ma, {waitUntil: 'networkidle'});
        else await trang.reload({waitUntil: 'networkidle'});
        const o = trang.locator('select[data-fieldname="custom_bep_phu_trach"]').first();
        await o.waitFor({state: 'attached', timeout: 30000});
        await o.scrollIntoViewIfNeeded();
        const doc = await o.evaluate(e => ({gia_tri: e.value, lua_chon: [...e.options].map(x => x.value)}));
        const nhan = await trang.locator('[data-fieldname="custom_bep_phu_trach"] .control-label').first().innerText().catch(() => '');
        ket[rong + '_' + luot] = {...doc, nhan};
        if (doc.gia_tri !== 'D1') throw new Error('Ô không hiện D1 (' + luot + ', ' + rong + 'px): ' + JSON.stringify(doc));
        if (doc.lua_chon.filter(x => x === 'D1').length !== 1) throw new Error('D1 không đúng một lần: ' + JSON.stringify(doc));
        for (const cu of ['Bếp Pastry', 'Bếp Baker', 'Bếp Lab']) {
          if (!doc.lua_chon.includes(cu)) throw new Error('Mất lựa chọn cũ ' + cu);
        }
      }
      // Ảnh vùng ô cùng nhãn, không chụp cả trang (thanh đầu Desk không cần).
      const khung = trang.locator('[data-fieldname="custom_bep_phu_trach"].frappe-control').first();
      const vung = await khung.boundingBox();
      await trang.screenshot({
        path: path.join(dich, 'bep-d1-' + rong + '.jpg'), type: 'jpeg', quality: 85,
        clip: {x: 0, y: Math.max(0, vung.y - 220), width: rong, height: Math.min(520, vung.y + vung.height + 80)}
      });
      if (loi.length) ket['loi_' + rong] = loi;
      await canh.close();
    }
  } finally {
    await trinh.close();
  }
  fs.writeFileSync(path.join(dich, 'bep-d1.json'), JSON.stringify(ket, null, 2));
  console.log(JSON.stringify(ket));
})().catch(e => { console.error(e); process.exit(1); });
