// #257: lỗi kho thật phải thả ô số; sửa rồi gửi lại phải ghi đúng một phiếu.
// v1172: nút Đã nhận hàng trên phiếu xin đã bỏ, kho xuất ghi sổ một lần ở màn Soạn hàng. Ca đi theo luồng mới,
// giữ đủ các điều cũ: kho 30 từ chối 50, ô số không khoá, sửa 20 ghi một phiếu, mở lại còn 30.
const fs = require('fs');
const path = require('path');
const {chromium} = require('playwright');

(async () => {
  if (process.env.GITHUB_ACTIONS !== 'true') throw new Error('Chỉ dùng CI riêng.');
  const dich = process.env.VGB_ARTIFACTS;
  const f = JSON.parse(fs.readFileSync(path.join(dich, 'nhan-hang-fixture.json')));
  const goc = 'http://127.0.0.1:8000';
  const trinh = await chromium.launch({headless: true});
  const c = await trinh.newContext({viewport: {width: 390, height: 900}, serviceWorkers: 'block'});
  const ket = {dat: false, buoc: []};
  try {
    await c.route('**/*', r => new URL(r.request().url()).origin === goc ? r.continue() : r.abort());
    const dn = await c.request.post(goc + '/api/method/login', {form: {usr: 'Administrator', pwd: 'bench-only-admin'}});
    if (!dn.ok()) throw new Error('Đăng nhập thất bại');
    await c.tracing.start({screenshots: true, snapshots: true});
    const p = await c.newPage();
    const loi = [];
    p.on('pageerror', e => loi.push(e.message));
    const GOI = '/api/method/vagabond.xuat_kho.luu_dieu_chuyen';
    async function moPhieu() {
      await p.goto(goc + '/phan-he-dat-hang');
      await p.locator('[data-go="Transfer"]').click();
      await p.locator('[data-n="' + f.phieu + '"]').click();
      await p.locator('#vSoan').waitFor();
      if (await p.locator('#vRecv').count()) throw new Error('Nút Đã nhận hàng cũ phải được bỏ (v1172)');
    }
    const o = p.locator('[data-xsl="0"]');
    async function moSoan(so) {
      await p.locator('#vSoan').click();
      await p.waitForFunction(v => { const x = document.querySelector('[data-xsl="0"]'); return x && x.value === v; }, so);
    }
    async function gui() {
      const doi = p.waitForResponse(r => r.url().includes(GOI));
      await p.locator('#vxLuu').click();
      const r = await doi;
      return {status: r.status(), body: await r.json()};
    }
    async function phieuCho(so) {
      const cho = p.locator('.stk', {hasText: 'Còn thiếu'}).first();
      await cho.waitFor();
      const chu = (await cho.innerText()).replace(/\s+/g, ' ');
      if (!new RegExp('Còn thiếu ' + so + ' ', 'i').test(chu + ' ')) throw new Error('Phiếu xin phải còn thiếu ' + so + ': ' + chu);
    }
    await moPhieu();
    await phieuCho(50);
    // Xin 50, kho có 30: máy điền 30. Gõ quá tồn thì màn báo, không gửi.
    await moSoan('30');
    let daGui = 0;
    p.on('request', r => { if (r.url().includes(GOI)) daGui++; });
    await o.fill('50');
    await o.press('Tab');
    await p.locator('#vxLuu').click();
    await p.locator('.xktd', {hasText: 'Vượt tồn 30'}).waitFor();
    if (daGui) throw new Error('Vượt tồn mà màn vẫn gửi lên máy chủ');
    ket.buoc.push('Điền 30 theo tồn; gõ 50 thì báo vượt tồn, chưa gửi');
    // Người khác vừa lấy hàng nên máy chủ thấy thiếu: gửi 50 thật lên máy chủ để nó từ chối.
    await o.fill('30');
    await o.press('Tab');
    await p.route('**' + GOI, r => {
      const than = r.request().postDataJSON();
      than.dong = JSON.stringify(JSON.parse(than.dong).map(d => Object.assign(d, {sl: 50})));
      return r.continue({postData: JSON.stringify(than)});
    }, {times: 1});
    const lan1 = await gui();
    const cau1 = JSON.stringify(lan1.body);
    const doc1 = [String(lan1.body.exception || '')].concat(JSON.parse(lan1.body._server_messages || '[]').map(m => {
      try { return String(JSON.parse(m).message || m); } catch (x) { return String(m); }
    })).join(' | ');
    if (lan1.status < 400 || !/vượt quá tồn kho/.test(doc1) || !/tồn 30(\.0)?,/.test(doc1)) {
      throw new Error('Máy chủ phải từ chối và nêu tồn thật 30: ' + lan1.status + ' ' + cau1);
    }
    ket.buoc.push('Câu báo của máy chủ: ' + doc1.slice(0, 160));
    await p.waitForFunction(() => { const n = document.querySelector('#vxLuu'); return n && !n.disabled; });
    if (await o.isDisabled()) throw new Error('Lỗi thiếu tồn làm khoá cứng ô số');
    if (await o.inputValue() !== '30') throw new Error('Lỗi thiếu tồn làm mất số đang soạn');
    await o.fill('20');
    await o.press('Tab');
    if (await o.inputValue() !== '20') throw new Error('Số sửa bị trả về số cũ');
    ket.buoc.push('Kho 30 từ chối 50, ô số còn mở và giữ số sửa 20');
    const lan2 = await gui();
    if (lan2.status !== 200 || !lan2.body.message || !lan2.body.message.name) throw new Error('Sửa rồi ghi sổ lại thất bại: ' + JSON.stringify(lan2.body));
    ket.phieu = lan2.body.message.name;
    // Mở lại từ trang mới: phiếu xin thấy đã giao 20, còn thiếu 30, và phiếu chuyển vừa lập.
    await moPhieu();
    await phieuCho(30);
    await p.locator('[data-dcx="' + ket.phieu + '"]').waitFor();
    const nho = await p.evaluate(() => Object.keys(localStorage).filter(k => k.startsWith('vgbMaGui:') && k.includes('luu_dieu_chuyen')));
    if (nho.length) throw new Error('Ghi sổ xong mà mã lần gửi còn lưu: ' + nho);
    await p.screenshot({path: path.join(dich, 'nhan-hang.png'), fullPage: true});
    // Soạn tiếp thì điền theo tồn còn lại 10, không phải 30 còn thiếu.
    await moSoan('10');
    ket.buoc.push('Giao 20 thành công, phiếu xin còn thiếu 30, soạn tiếp điền 10 theo tồn');
    if (loi.length) throw new Error(loi.join('\n'));
    ket.dat = true;
  } catch (e) {ket.loi = e.stack; throw e;}
  finally {
    await c.tracing.stop({path: path.join(dich, 'nhan-hang.zip')}).catch(() => {});
    await trinh.close();
    fs.writeFileSync(path.join(dich, 'nhan-hang-browser.json'), JSON.stringify(ket, null, 2));
  }
})().catch(e => {console.error(e); process.exitCode = 1;});
