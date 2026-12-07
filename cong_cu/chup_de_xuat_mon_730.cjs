/* v730: chụp và đo màn Đề xuất món mới (danh sách, phiếu mới, Kế toán duyệt, đã có mã,
 * trả lại, đổi nhóm) trên Chromium 390x844. Chạy ĐÚNG app_bep.js đã ghép, API giả lập,
 * dữ liệu giả. Đo: không cuộn ngang, nút và ô cao từ 44 điểm, chữ từ 13 điểm (chip
 * hàng lọc dùng chung posChipNut lên 44 điểm ở giao diện mới ui-b, không đo ở đây).
 * Chạy: node cong_cu/chup_de_xuat_mon_730.cjs /thu/muc/anh
 */
'use strict';
const fs = require('fs'), path = require('path');
let pw;
try { pw = require('playwright'); } catch (e) { console.log('THIẾU Playwright, chưa đo được'); process.exit(2); }
const GOC = path.resolve(__dirname, '..'), RA = process.argv[2] || '/tmp';
let src = fs.readFileSync(GOC + '/vagabond/public/js/app_bep.js', 'utf8');
const k = src.lastIndexOf('})();');
src = src.slice(0, k) + '\nwindow.__t = {vgbCss:vgbCss, scrDxMon:scrDxMon, scrDxmPhieu:scrDxmPhieu, dxmMo:dxmMo, DXM:DXM, go:go};\n' + src.slice(k);
const CAI = {nhom: ['Bánh lạnh', 'Bánh nướng', 'Bánh khô', 'Cà phê', 'Trà'], la_duyet: 0};
function ds(n) { return Array.from({length: n}, (_, i) => ({name: 'DXM-26-12-000' + (i+1), ten_mon: ['Bánh Tart Chanh Dây Phô Mai', 'Cà phê Muối Hạt Dẻ', 'Bánh Mousse Xoài'][i%3], nhom: ['Bánh lạnh','Cà phê','Bánh lạnh'][i%3], quy_cach: i%2 ? '' : 'size 16', gia_ban: 85000 + i*10000, anh: '', trang_thai: ['Chờ Kế toán','Trả lại','Đã tạo mã','Đã huỷ'][i%4], mau: ['vang','do','xanh','xam'][i%4], ma_mon: i%4==2 ? 'BANU00099' : '', nguoi_de_xuat: 'Người Thử ' + i, ngay_gui: '2026-12-07 10:1' + i})); }
const PHIEU = {name: 'DXM-26-12-0001', ten_mon: 'Bánh Tart Chanh Dây Phô Mai', nhom: 'Bánh lạnh', quy_cach: 'size 16', gia_ban: 95000, gia_goi_y: 90000, anh: '', thanh_phan: 'Bột mì, bơ, chanh dây, phô mai kem', mo_ta: '', trang_thai: 'Chờ Kế toán', mau: 'vang', ly_do_tra: '', ma_mon: '', nguoi_de_xuat: 'Người Thử', nguoi_duyet: '', ngay_gui: '2026-12-07 10:10', ngay_duyet: '', quyen: {sua:false,gui:false,huy:false,duyet:true,tra:true}, tien_to: 'BANU', ma_du_kien: 'BANU00099'};
const GOIY = {gia: {gia: 85000, nguon: 'gan', thap: 60000, cao: 120000, so_mon_nhom: 24, mon_gan: [{ma:'BANU00011', ten:'Bánh Tart Chanh', gia: 85000}]}, trung: [{ma:'BANU00011', ten:'Bánh Tart Chanh', quy_cach: 'size 16', nhom: 'Bánh lạnh', muc: 2}, {ma:'BANU00012', ten:'Bánh Tart Chanh Leo', muc: 1}]};
let LA_DUYET = 0, CT = PHIEU;
(async () => {
  const b = await pw.chromium.launch();
  const p = await b.newPage({viewport: {width: 390, height: 844}, deviceScaleFactor: 1});
  const loi = [];
  p.on('pageerror', e => loi.push(e.message));
  await p.route('**/*', async r => {
    const u = r.request().url();
    if (u.endsWith('/bep')) return r.fulfill({contentType: 'text/html', body: '<!doctype html><html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"></head><body><div id="vgb"></div></body></html>'});
    const m = u.match(/api\/method\/([^?]+)/);
    let msg = {};
    if (m) {
      const f = m[1];
      if (f.endsWith('de_xuat_mon.cai_dat')) msg = Object.assign({}, CAI, {la_duyet: LA_DUYET});
      else if (f.endsWith('de_xuat_mon.danh_sach')) msg = {ds: ds(8), con_nua: 1, dem_tt: {'Chờ Kế toán': 2, 'Trả lại': 2, 'Đã tạo mã': 2, 'Đã huỷ': 2}, dem_nhom: {'Bánh lạnh': 5, 'Cà phê': 3}, la_duyet: LA_DUYET};
      else if (f.endsWith('de_xuat_mon.chi_tiet')) msg = CT;
      else if (f.endsWith('de_xuat_mon.goi_y')) msg = GOIY;
      else if (f.endsWith('de_xuat_mon.ma_du_kien')) { await new Promise(r => setTimeout(r, 300)); msg = {tien_to: '', ma_du_kien: ''}; }
      else if (f.endsWith('get_logged_user')) msg = 'thu@example.com';
      return r.fulfill({contentType: 'application/json', body: JSON.stringify({message: msg})});
    }
    return r.fulfill({status: 404, body: ''});
  });
  await p.goto('http://app.test/bep');
  await p.addScriptTag({content: 'window.frappe={csrf_token:"x",session:{user:"thu@example.com"},boot:{}};'}); await p.addScriptTag({content: src}).catch(e => console.log('TAG', e.message)); console.log('LOI0', JSON.stringify(loi.slice(0,3)), await p.evaluate(() => typeof window.__t));
  await p.waitForTimeout(1500);
  const chup = async (ten) => { await p.waitForTimeout(600); await p.screenshot({path: path.join(RA, ten + '.png'), fullPage: true}); };
  const doDo = async (ten) => console.log(ten, JSON.stringify(await p.evaluate(() => {
    const r = {tran: document.scrollingElement.scrollWidth > innerWidth + 1, nho: [], chu: []};
    document.querySelectorAll('#vgb button, #vgb [role=button], #vgb input, #vgb textarea, #vgb .chip').forEach(n => { const c = n.getBoundingClientRect(); if (c.width && c.height < 43.5) r.nho.push((n.textContent||n.id||n.className).trim().slice(0,25) + ' ' + Math.round(c.height)); });
    const tw = document.createTreeWalker(document.getElementById('vgb'), NodeFilter.SHOW_TEXT);
    while (tw.nextNode()) { const t = tw.currentNode, s = (t.nodeValue||'').trim(); if (!s || !t.parentElement) continue; const px = parseFloat(getComputedStyle(t.parentElement).fontSize); if (px < 12.95 && t.parentElement.getBoundingClientRect().width) r.chu.push(s.slice(0,20)+' '+px); }
    return r; })));
  await p.evaluate(() => { window.__t.vgbCss(); window.__t.go(window.__t.scrDxMon); }); await chup('1-danh-sach'); await doDo('ds');
  await p.evaluate(() => { const b = [...document.querySelectorAll('button')].find(x => x.textContent.includes('Đề xuất món mới')); b && b.click(); });
  await p.waitForTimeout(400);
  await p.evaluate(() => { const s = (id, v) => { const o = document.getElementById(id); if (o) { o.value = v; o.dispatchEvent(new Event('input')); } }; s('dxmTen', 'Bánh Tart Chanh Dây'); s('dxmQc','size 16'); });
  await p.waitForTimeout(1200); await chup('2-phieu-moi'); await doDo('moi');
  LA_DUYET = 1; CT = PHIEU;
  await p.evaluate(() => (window.__t.DXM.cai = null, window.__t.dxmMo('DXM-26-12-0001'))); await chup('3-ke-toan'); await doDo('kt');
  CT = Object.assign({}, PHIEU, {trang_thai: 'Đã tạo mã', mau: 'xanh', ma_mon: 'BANU00099', nguoi_duyet: 'Kế toán', ngay_duyet: '2026-12-07 11:00', quyen: {sua:false,gui:false,huy:false,duyet:false,tra:false}});
  await p.evaluate(() => (window.__t.DXM.cai = null, window.__t.dxmMo('DXM-26-12-0001'))); await chup('4-da-co-ma'); await doDo('xong');
  LA_DUYET = 0; CT = Object.assign({}, PHIEU, {trang_thai: 'Trả lại', mau: 'do', ly_do_tra: 'Giá cao hơn món cùng size, xem lại giá.', quyen: {sua:true,gui:true,huy:true,duyet:false,tra:false}});
  await p.evaluate(() => (window.__t.DXM.cai = null, window.__t.dxmMo('DXM-26-12-0001'))); await chup('5-tra-lai'); await p.evaluate(() => { document.querySelectorAll('*').forEach(e => { if (e.scrollHeight > e.clientHeight + 5) e.scrollTop = 99999; }); }); await chup('5b-tra-lai-duoi'); await doDo('tra');
  LA_DUYET = 1; CT = PHIEU;
  await p.evaluate(() => (window.__t.DXM.cai = null, window.__t.dxmMo('DXM-26-12-0001'))); await p.waitForTimeout(500);
  await p.click('#dxmNhomKt'); await p.waitForTimeout(400);
  await p.evaluate(() => { const it = [...document.querySelectorAll('.shi')].find(x => x.textContent.includes('Cà phê')); it && it.click(); });
  await p.waitForTimeout(100); console.log('dang doc', await p.evaluate(() => document.body.innerText.includes('đang đọc...')), await p.evaluate(() => !!document.getElementById('dxmTt')));
  await chup('6-doi-nhom'); await doDo('doinhom');
  console.log('o tien to', await p.evaluate(() => !!document.getElementById('dxmTt')), await p.evaluate(() => document.body.innerText.includes('chưa đoán được')));
  console.log('LOI', JSON.stringify(loi.slice(0,5)));
  await b.close();
})();
