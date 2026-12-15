/* v816 (#774 mục 7): chụp và đo màn Cài đặt trợ lý (mục Trợ lý học từ đâu), Câu mẫu trợ lý, Bộ đề
 * trên Chromium 390x844. Chạy ĐÚNG app_bep.js đã ghép, API giả lập, dữ liệu giả.
 * Đo: không cuộn ngang, nút và ô cao từ 44 điểm, chữ từ 13 điểm.
 * Chạy: node cong_cu/chup_tro_ly_816.cjs /thu/muc/anh
 */
'use strict';
const fs = require('fs'), path = require('path');
let pw;
try { pw = require('playwright'); } catch (e) { console.log('THIẾU Playwright, chưa đo được'); process.exit(2); }
const GOC = path.resolve(__dirname, '..'), RA = process.argv[2] || '/tmp';
let src = fs.readFileSync(GOC + '/vagabond/public/js/app_bep.js', 'utf8');
const k = src.lastIndexOf('})();');
src = src.slice(0, k) + '\nwindow.__t = {vgbCss:vgbCss, go:go, scrCaiDatTroLy:scrCaiDatTroLy, scrCauMauTroLy:scrCauMauTroLy, scrBoDeTroLy:scrBoDeTroLy, htkXemLan:htkXemLan};\n' + src.slice(k);
const CD = { duoc_sua: 1, bat: 1, tro_ly_bat: 1, goi_y_bat: 1, tu_dien_bat: 0, che_do: 'duyet_quan_trong',
  che_do_ds: [{ ma: 'duyet_quan_trong', ten: 'Duyệt tin quan trọng', giai_thich: 'Trợ lý tự gửi câu thường gặp.' }],
  quan_trong: [], quan_trong_ds: [], kenh: [{ ma: 'zalo', ten: 'Zalo OA', nhan: 1, gui: 1 }], tu_dong_kenh: ['zalo'], gio_tu: '08:00', gio_den: '21:00',
  so_tay: '## Chào khách mới\nDạ The Vagabond chào anh/chị ạ.', tl_tu_lieu_moi: 1, tin_tu_dong: [], link_danh_gia: [],
  so_tay_muc: [{ tieu_de: 'Giao hàng', noi_dung: 'Tiệm giao trong bán kính cho phép để bánh tới nơi đẹp nhất.', cap_nhat: '2026-09-01', can_xem: 1 },
    { tieu_de: 'Dĩa nĩa', noi_dung: 'Dĩa giấy, nĩa gỗ chỉ tặng khi khách xin.', cap_nhat: '2026-12-14', can_xem: 0 }] };
const CM = { dem: { 'Chờ duyệt': 12, 'Đã duyệt': 34, 'Bỏ': 3 }, duoc_duyet: 1,
  chu_de: [{ ma: 'hoi_gia', ten: 'Hỏi giá', so: 5 }, { ma: 'tu_van_chon', ten: 'Tư vấn chọn bánh', so: 4 }, { ma: 'khieu_nai', ten: 'Khiếu nại', so: 3 }],
  ds: [{ name: 'CM1', chu_de: 'hoi_gia', ten_chu_de: 'Hỏi giá', cau_khach: 'Panettone bao nhiêu em', cau: 'Dạ Panettone Classic 780.000 đ ạ. Chị dùng hay làm quà để em tư vấn hộp phù hợp nha.', nguon: 'Sales gửi', trang_thai: 'Chờ duyệt' },
    { name: 'CM2', chu_de: 'tu_van_chon', ten_chu_de: 'Tư vấn chọn bánh', cau_khach: 'Có bánh gì cho 10 người không', cau: 'Dạ chị nhận bánh ngày nào ạ? Em kiểm bánh còn nhận ngày đó rồi gợi ý chị nha.', nguon: 'Rút từ hội thoại', trang_thai: 'Chờ duyệt' },
    { name: 'CM3', chu_de: 'khieu_nai', ten_chu_de: 'Khiếu nại', cau_khach: '', cau: 'Dạ em xin lỗi chị vì bánh tới trễ. Em báo quản lý xử lý ngay cho chị ạ.', nguon: 'Sales sửa', trang_thai: 'Chờ duyệt' }] };
const BC = { ngay: 14, dong: [{ ma: 'hoi_gia', ten: 'Hỏi giá', nguyen_van: 18, sua: 4, bo: 1, tong: 23, ti_le: 78 }, { ma: 'tu_van_chon', ten: 'Tư vấn chọn bánh', nguyen_van: 21, sua: 1, bo: 0, tong: 22, ti_le: 95 }],
  de_xuat: [{ ma: 'tu_van_chon', ten: 'Tư vấn chọn bánh' }], da_mo: [], mo_duoc: [{ ma: 'tu_van_chon', ten: 'Tư vấn chọn bánh' }, { ma: 'bao_quan', ten: 'Bảo quản' }, { ma: 'thong_tin_quan', ten: 'Thông tin quán' }], duoc_duyet: 1 };
const BD = { ds: [{ name: 'L2', mo_hinh: 'muse-ember-1.1', trang_thai: 'Xong', dat: 49, tong: 60, creation: '2026-12-14 22:40:00' },
  { name: 'L1', mo_hinh: 'claude-sonnet-5-5', trang_thai: 'Xong', dat: 56, tong: 60, creation: '2026-12-14 22:20:00' },
  { name: 'L0', mo_hinh: 'claude-sonnet-5-5', trang_thai: 'Đang chạy', dat: 0, tong: 60, creation: '2026-12-14 22:50:00' }],
  co_khoa_meta: 0, mo_hinh_meta: ['muse-ember-1.1', 'muse-ember-1.0'], duoc_chay: 1 };
const LAN = { lan: 'L2', mo_hinh: 'muse-ember-1.1', trang_thai: 'Xong', dat: 49, tong: 60, ket_qua: { tong_hop: { hoi_gia: { dat: 5, tong: 5, ti_le: 100 }, khieu_nai: { dat: 2, tong: 4, ti_le: 50 }, tieng_anh: { dat: 2, tong: 3, ti_le: 67 } },
  cau: [{ ma: 'khieu_nai_01', nhom: 'khieu_nai', hoi: 'Bánh giao trễ 1 tiếng rồi em', dat: false, loi: ['Cần Sales: không, đề cần có'], tra_loi: 'Dạ em xin lỗi chị, bánh sắp tới ạ.' }] } };
(async () => {
  const b = await pw.chromium.launch();
  const p = await b.newPage({ viewport: { width: 390, height: 844 }, deviceScaleFactor: 1 });
  const loi = [];
  p.on('pageerror', e => loi.push(e.message));
  await p.route('**/*', async r => {
    const u = r.request().url();
    if (u.endsWith('/bep')) return r.fulfill({ contentType: 'text/html', body: '<!doctype html><html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"></head><body><div id="vgb"></div></body></html>' });
    const m = u.match(/api\/method\/([^?]+)/);
    let msg = {};
    if (m) {
      const f = m[1];
      if (f.endsWith('hop_thu_khach.cai_dat')) msg = CD;
      else if (f.endsWith('tro_ly_hoc.ds_cau_mau')) msg = CM;
      else if (f.endsWith('tro_ly_hoc.bao_cao')) msg = BC;
      else if (f.endsWith('tro_ly_bo_de.ket_qua')) msg = r.request().postData() && r.request().postData().indexOf('L2') >= 0 ? LAN : BD;
      else if (f.endsWith('get_logged_user')) msg = 'thu@example.com';
      return r.fulfill({ contentType: 'application/json', body: JSON.stringify({ message: msg }) });
    }
    return r.fulfill({ status: 404, body: '' });
  });
  await p.goto('http://app.test/bep');
  await p.addScriptTag({ content: 'window.frappe={csrf_token:"x",session:{user:"thu@example.com"},boot:{}};' });
  await p.addScriptTag({ content: src }).catch(e => console.log('TAG', e.message));
  await p.waitForTimeout(1200);
  const chup = async (ten, chon) => {
    await p.waitForTimeout(600);
    if (chon) { const el = await p.$(chon); if (el) { await el.screenshot({ path: path.join(RA, ten + '.png') }); return; } }
    await p.screenshot({ path: path.join(RA, ten + '.png'), fullPage: true });
  };
  const doDo = async (ten) => console.log(ten, JSON.stringify(await p.evaluate(() => {
    const r = { tran: document.scrollingElement.scrollWidth > innerWidth + 1, nho: [], chu: [] };
    document.querySelectorAll('#vgb button, #vgb [role=button], #vgb input, #vgb textarea, #vgb .chip, .sh button').forEach(n => { const c = n.getBoundingClientRect(); if (c.width && c.height < 43.5) r.nho.push((n.textContent || n.getAttribute('aria-label') || n.className).trim().slice(0, 25) + ' ' + Math.round(c.height)); });
    const tw = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
    while (tw.nextNode()) { const t = tw.currentNode, s = (t.nodeValue || '').trim(); if (!s || !t.parentElement) continue; const px = parseFloat(getComputedStyle(t.parentElement).fontSize); if (px < 12.95 && t.parentElement.getBoundingClientRect().width) r.chu.push(s.slice(0, 20) + ' ' + px); }
    return r; })));
  await p.evaluate(() => { window.__t.vgbCss(); window.__t.go(window.__t.scrCaiDatTroLy); });
  await p.waitForTimeout(800);
  const hoc = await p.evaluateHandle(() => [...document.querySelectorAll('.sec')].find(x => x.textContent.includes('Trợ lý học từ đâu')));
  await hoc.evaluate(e => e.scrollIntoView());
  await p.evaluate(() => { const s = [...document.querySelectorAll('.sec')].find(x => x.textContent.includes('Trợ lý học từ đâu')); s.id = 'secHoc'; s.nextElementSibling.id = 'theHoc'; });
  await chup('1-tro-ly-hoc-tu-dau', '#theHoc'); await doDo('caidat');
  await p.evaluate(() => window.__t.go(window.__t.scrCauMauTroLy)); await p.waitForTimeout(800);
  await chup('2-cau-mau'); await doDo('caumau');
  await p.evaluate(() => window.__t.go(window.__t.scrBoDeTroLy)); await p.waitForTimeout(800);
  await chup('3-bo-de'); await doDo('bode');
  await p.evaluate(() => window.__t.htkXemLan('L2')); await p.waitForTimeout(800);
  await chup('4-ket-qua-luot', '.shb'); await doDo('lan');
  console.log('LOI', JSON.stringify(loi.slice(0, 5)));
  await b.close();
})();
