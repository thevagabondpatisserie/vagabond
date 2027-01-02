/* v1249 (cửa hàng báo 30/12/2026): bấm đếm một món ở Kiểm bánh thì sổ ra danh sách món khác, phải tìm lại.
   Đo trên Chromium thật vì DOM giả không có vị trí cuộn, không mất con trỏ khi ô bị thay.
   Chuỗi bấm bằng chuột, bàn phím thật. Dữ liệu giả, chặn mọi mạng ngoài. NODE_PATH trỏ tới Playwright.
   VGB_JS=<tệp kiem-banh.js khác>, VGB_BTP=<tệp btp.js khác> để chạy trên mã cũ; VGB_ANH=<thư mục> để chụp màn. */
const {chromium} = require('playwright');
const fs = require('node:fs'), path = require('node:path');
const goc = path.resolve(__dirname, '../vagabond/trang');
const doc = (t, khac) => fs.readFileSync(khac || path.join(goc, t), 'utf8');
const kbHtml = doc('kiem-banh.html'), kbJs = doc('kiem-banh.js', process.env.VGB_JS);
const btHtml = doc('btp.html'), btJs = doc('btp.js', process.env.VGB_BTP);
let hong = 0;
const la = (ten, duoc, mong) => {
  const ok = JSON.stringify(duoc) === JSON.stringify(mong);
  if (!ok) hong++;
  console.log((ok ? '  DAT   ' : '  HONG  ') + ten + (ok ? '' : '\n        duoc ' + JSON.stringify(duoc) + '\n        mong ' + JSON.stringify(mong)));
};
const nghi = ms => new Promise(r => setTimeout(r, ms));

async function mo(trinh, rong) {
  const dong = Array.from({length: 47}, (_, i) => ({ma: 'THU' + String(i).padStart(5, '0'), ten: 'Bánh Thử Số ' + i, size: '', hinh: '',
    co: i === 46 ? 0 : 1, lo: [{o: 'dem', nhan: '', so: null}], ket: null}));
  const st = {dong, tre: 0, hong: 0, ghi: [], btp: Array.from({length: 6}, (_, i) => ({ma_hang: 'THU0000' + i, ten_banh: 'Bánh Thử Số ' + i, so_btp: 0, web: []}))};
  const phieu = () => ({diem: 'D1', ten: 'Quầy Thử', ngay: '2026-12-30', sua: 1, ly_do: [{k: 'hong', ten: 'Hỏng, bỏ'}, {k: 'chua_ro', ten: 'Chưa rõ'}], dong});
  const p = await trinh.newPage({viewport: {width: rong, height: 844}, timezoneId: 'Asia/Ho_Chi_Minh'});
  st.loi = []; p.on('pageerror', e => st.loi.push(String(e)));
  await p.route('**/*', async r => {
    const u = r.request().url(), ten = u.split('.').pop();
    let b = {}, m = {};
    try { b = JSON.parse(r.request().postData() || '{}'); } catch (e) {}
    if (u.includes('/api/')) {
      if (ten === 'diem_ds') m = [{ma: 'D1', ten: 'Quầy Thử'}];
      else if (u.includes('kiem_kho.luu_o') || ten === 'luu_btp') {
        st.noi = b.diem + ' ' + b.ngay; st.ghi.push([b.ma_hang, b.truong || 'so_btp', String(b.gia_tri === undefined ? b.so_btp : b.gia_tri)]);
        if (ten === 'luu_btp') { st.btp.find(x => x.ma_hang === b.ma_hang).so_btp = b.so_btp; await nghi(st.tre); m = {dong: st.btp, cap_nhat_luc: ''}; }
      } else if (u.includes('kiem_kho.bang')) {
        st.ngayBang = b.ngay; st.ngayMo = st.ngayMo || b.ngay;
        await nghi(st.tre);
        m = {tinh_trang: 'Dang ban', sua_duoc: 1, ngay: '2026-12-30', do_uong: [], dong: dong.map(x => ({ma_hang: x.ma, ten_banh: x.ten, hinh: '', theo_doi: 1,
          ton_dau: 3, nhap: [2, 0, 0], tong_nhap: 2, da_ban: 1, hong: 0, dieu_chinh: 0, co_the_ban: 4, da_kiem: x.ket ? 1 : 0, kiem_tay: x.ket ? x.ket.dem : 0, lech: x.ket ? x.ket.lech : 0}))};
      } else if (ten === 'phieu_dem') m = phieu();
      else if (ten === 'luu_dem') {
        await nghi(st.tre);
        if (st.hong) return r.fulfill({status: 417, json: {}});
        JSON.parse(b.dong).forEach(x => { const d = dong.find(y => y.ma === x.ma), n = Number(x.so.dem); d.lo[0].so = n;
          d.ket = {dem: n, may: 9, lech: n - 9, sau: 0, ly_do: '', luc: '20:00', boi: 'Người Thử'}; });
        m = phieu();
      } else if (ten === 'bang_btp') m = {dong: st.btp, cap_nhat_luc: ''};
      else if (u.includes('kiem_banh.')) m = {ngay: '2026-12-30', tinh_trang: 'Dang ban', dong: []};
      return r.fulfill({json: {message: m}});
    }
    const trang = (h, j) => r.fulfill({contentType: 'text/html', body: '<!doctype html><meta charset=utf-8><meta name=viewport content="width=device-width"><body style="margin:0">' + h + '<script>' + j + '</script>'});
    if (u.includes('/kiem-banh')) return trang(kbHtml, kbJs);
    if (u.includes('/btp')) return trang(btHtml, btJs);
    return r.abort();
  });
  st.p = p;
  return st;
}
/* Nhấn chuột, giữ một nhịp rồi mới nhả như ngón tay thật: màn vẽ lại đúng lúc đang nhấn. */
async function nhan(p, chon) {
  const b = await p.locator(chon).first().boundingBox();
  if (!b) return false;
  await p.mouse.move(b.x + b.width / 2, b.y + b.height / 2); await p.mouse.down(); await nghi(120); await p.mouse.up(); await nghi(120);
  return true;
}
const thay = p => p.evaluate(() => {
  const k = document.querySelector('#db-ds').getBoundingClientRect();
  return [...document.querySelectorAll('#db-ds [data-mon]')].filter(n => { const r = n.getBoundingClientRect(); return r.height && r.bottom > k.top + 5 && r.top < k.bottom - 5; }).map(n => n.dataset.mon);
});
const o = (ma, t) => `#kk-luoi [data-ma="${ma}"][data-truong="${t}"]`, trongO = p => p.evaluate(() => { const i = document.activeElement; return [i.closest('[data-mon],[data-ma]')?.dataset.mon || i.closest('[data-ma]')?.dataset.ma, i.value]; });

(async () => {
  const trinh = await chromium.launch({headless: true, ...(process.env.PLAYWRIGHT_CHROMIUM_EXECUTABLE_PATH ? {executablePath: process.env.PLAYWRIGHT_CHROMIUM_EXECUTABLE_PATH} : {})});
  const anh = (p, ten, rong) => process.env.VGB_ANH ? p.screenshot({path: path.join(process.env.VGB_ANH, ten + '-' + rong + '.png')}) : null;
  try {
    for (const rong of [390, 1280]) {
      console.log('Bề ngang ' + rong);
      const st = await mo(trinh, rong), p = st.p, A = 'THU00025', B = 'THU00026', C = 'THU00027';
      await p.goto('http://kb.test/kiem-banh?diem=D1'); await p.waitForSelector('#kk-luoi .kb-the');
      await p.locator(o(A, 'kiem_tay')).scrollIntoViewIfNeeded();
      const y0 = (await p.locator(o(A, 'kiem_tay')).boundingBox()).y;
      await p.locator(o(A, 'kiem_tay')).click(); await p.waitForSelector('#db-ds [data-mon]'); await nghi(100);
      la('bấm Kiểm tay của một món: chỉ thấy đúng món đó, con trỏ nằm sẵn trong ô', [await thay(p), await trongO(p)], [[A], [A, '']]);
      await anh(p, '1-mot-mon', rong);
      await p.keyboard.type('4'); await p.keyboard.press('Enter'); await nghi(150);
      la('gõ xong, Enter: vẫn đứng ở món đó, thấy lệch', [await thay(p), /Thiếu 5 \(máy 9, đếm 4\)/.test(await p.locator('#db-ds').textContent())], [[A], true]);
      await anh(p, '2-lech', rong);
      await nhan(p, '[data-ke]');
      la('Đếm tiếp: sang món kế chưa đếm, gõ được ngay', [await thay(p), await trongO(p)], [[B], [B, '']]);
      await p.keyboard.type('9'); st.tre = 60; await nhan(p, '[data-ke]'); st.tre = 0;
      la('gõ xong bấm Đếm tiếp luôn: số được lưu, sang món sau ngay lần bấm đầu', [st.dong[26].lo[0].so, await thay(p)], [9, [C]]);
      await p.keyboard.type('3'); await nhan(p, '[data-ke]'); await nghi(150);
      la('món vừa rồi lệch mà đã sang món khác thì vẫn được báo tên', /Bánh Thử Số 27: máy 9, đếm 3/.test(await p.locator('#db-bao').textContent()), true);
      await nhan(p, '[data-tatca]');
      const ds = await thay(p);
      la('Xem cả danh sách: đứng đúng món vừa đếm và tô nền món đó', [ds.length > 3 && ds.includes('THU00028'), await p.evaluate(() => document.querySelector('.db-mon.dang')?.dataset.mon)], [true, 'THU00028']);
      await anh(p, '3-ca-danh-sach', rong);
      const q = ma => `#db-ds [data-mon="${ma}"] input`;
      await p.locator(q('THU00028')).click(); await p.keyboard.type('5');
      const t1 = (await p.locator(q('THU00029')).boundingBox()).y;
      await nhan(p, q('THU00029')); await nghi(100);
      la('món trên hiện kết quả lệch, món đang chạm không chạy đi', Math.abs((await p.locator(q('THU00029')).boundingBox()).y - t1) < 2, true);
      await p.keyboard.type('9'); await nhan(p, '#db-loc [data-loc="lech"]'); await nghi(100);
      la('gõ xong bấm Lệch luôn: lọc ngay lần bấm đầu, về đầu danh sách', [await p.locator('#db-loc .on').textContent(), await p.evaluate(() => document.querySelector('#db-ds').scrollTop), (await thay(p))[0]], ['Lệch 3', 0, A]);
      await nhan(p, '#db-loc [data-loc=""]'); await p.locator('[data-kinh]').click(); await p.fill('#db-tim', 'so 4'); await nghi(50);
      la('tìm món thì kết quả đứng từ đầu', (await thay(p))[0], 'THU00004');
      await p.locator('[data-dong]').click(); await nghi(200);
      la('đóng tấm: bảng còn đúng chỗ cũ', Math.abs((await p.locator(o(A, 'kiem_tay')).boundingBox()).y - y0) < 2, true);
      await p.locator(o('THU00046', 'kiem_tay')).click(); await p.waitForSelector('#db-ds [data-mon]'); await nghi(100);
      la('món không có số hôm nay cũng mở đúng một món', [await thay(p), (await trongO(p))[0]], [['THU00046'], 'THU00046']);
      st.hong = 1; st.tre = 200; await p.keyboard.type('2'); await nhan(p, '[data-ke]'); await nghi(250); st.tre = 0;
      la('lưu hỏng khi đã sang món khác: nói tên món, còn nút Lưu', [/^Bánh Thử Số 46: /.test(await p.locator('#db-bao').textContent()), await p.locator('[data-luuhet]').count()], [true, 1]);
      st.hong = 0; await p.locator('[data-luuhet]').click(); await nghi(100); await p.locator('[data-dong]').click(); await nghi(150);
      la('bấm Lưu lại thì vào sổ', st.dong[46].lo[0].so, 2);

      st.tre = 300; st.ghi = [];
      await p.locator(o(A, 'hong')).click(); await p.keyboard.type('1'); await p.locator(o(A, 'dieu_chinh')).click(); await p.keyboard.type('7'); await nghi(500);
      la('bảng: ô trước lưu xong không xoá số đang gõ ở ô này', await p.evaluate(() => document.getElementById('kk-inp')?.value), '7');
      await p.keyboard.press('Enter'); await nghi(50);
      la('hai ô ghi đúng hai số', st.ghi, [[A, 'hong', '1'], [A, 'dieu_chinh', '7']]);
      await nghi(700); st.tre = 0; st.ghi = [];
      await p.locator(o(A, 'hong')).click(); await p.keyboard.type('2');
      await p.evaluate(c => document.querySelector(c).click(), o(B, 'hong')); await nghi(50); await p.keyboard.type('3'); await p.keyboard.press('Enter'); await nghi(100);
      la('iPhone chạm sang ô khác khi ô cũ còn con trỏ: số nào vào ô đó', st.ghi, [[A, 'hong', '2'], [B, 'hong', '3']]);
      const cham = c => p.evaluate(c => document.querySelector(c).click(), c);
      await nghi(200); st.ghi = [];
      await p.locator(o(A, 'hong')).click(); await p.keyboard.type('4'); await cham('#kk-chips [data-ngay]:not(.on)'); await nghi(100);
      la('đổi ngày khi ô còn con trỏ: số vào đúng ngày cũ', [st.ghi, st.noi], [[[A, 'hong', '4']], 'D1 ' + st.ngayMo]);
      st.ghi = [];
      const bangChon = () => p.evaluate(() => [document.querySelectorAll('.vkb-lop').length, document.activeElement?.getAttribute('data-loc') || document.activeElement?.getAttribute('data-chon')]);
      await p.locator('#kk-loc [data-loc="tt"]').scrollIntoViewIfNeeded(); await nhan(p, '#kk-loc [data-loc="tt"]');
      la('chip Trạng thái mở bảng chọn, con trỏ ở lựa chọn đang dùng', await bangChon(), [1, '']);
      await p.keyboard.press('Escape'); la('Escape đóng bảng, con trỏ về chip', await bangChon(), [0, 'tt']);
      await nhan(p, '#kk-loc [data-loc="tt"]'); await nhan(p, '.vkb-lop [data-chon="chua_kiem"]');
      la('chọn Chưa kiểm tay: lọc ngay, chip đổi chữ, có Bỏ lọc', [await bangChon(), /Chưa kiểm tay/.test(await p.locator('#kk-loc [data-loc="tt"]').textContent()), await p.locator('#kk-luoi .kb-the').count() < 47], [[0, 'tt'], true, true]);
      await nhan(p, '#kk-loc [data-boloc]');
      la('Bỏ lọc: hiện lại đủ 47 món', await p.locator('#kk-luoi .kb-the').count(), 47);
      await p.locator(o(A, 'hong')).click(); await p.keyboard.type('5'); const ng = st.ngayBang; await cham('#kb-tabs [data-diem=""]'); await nghi(100);
      la('sang tab Sales khi ô còn con trỏ: số vào đúng quầy cũ', [st.ghi, st.noi], [[[A, 'hong', '5']], 'D1 ' + ng]);
      la('Kiểm bánh không lỗi mã', st.loi, []);

      await p.goto('http://kb.test/btp'); await p.waitForSelector('.bt-o.sua'); st.tre = 300; st.ghi = [];
      const bt = ma => `.bt-o.sua[data-id="${ma}"]`;
      await p.locator(bt('THU00001')).click(); await p.keyboard.type('6'); await p.locator(bt('THU00002')).click(); await p.keyboard.type('8'); await nghi(500);
      la('BTP: ô trước lưu xong không xoá số đang gõ', await p.evaluate(() => document.getElementById('bt-inp')?.value), '8');
      await p.keyboard.press('Enter'); await nghi(400);
      la('BTP: hai mã ghi đúng hai số', st.ghi, [['THU00001', 'so_btp', '6'], ['THU00002', 'so_btp', '8']]);
      st.tre = 0; st.ghi = [];
      await p.locator(bt('THU00001')).click(); await p.keyboard.type('9'); await p.evaluate(c => document.querySelector(c).click(), bt('THU00002')); await nghi(100);
      la('BTP: chạm ô khác khi ô cũ còn con trỏ', st.ghi, [['THU00001', 'so_btp', '9']]);
      la('BTP không lỗi mã', st.loi, []);
      await p.close();
    }
  } finally { await trinh.close(); }
  console.log(hong ? hong + ' ca hỏng' : 'Đạt hết');
  process.exitCode = hong ? 1 : 0;
})().catch(e => { console.error(e); process.exitCode = 1; });
