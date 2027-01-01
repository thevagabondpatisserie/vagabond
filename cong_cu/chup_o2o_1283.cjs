/* Chụp trang khách quét QR gọi món tại bàn (O2O) bằng dữ liệu giả, không chạm site thật.
   node cong_cu/chup_o2o_1283.cjs --ra /tmp/o2o [--khung 390x844]
   VGB_MON_THU=<tệp json [{name,item_name,image,standard_rate,item_group}]> và
   VGB_ANH_THU=<thư mục ảnh> để xem với ảnh thật để ngoài repo. */
const {chromium} = require('playwright');
const {spawn} = require('node:child_process');
const fs = require('node:fs'), path = require('node:path');
const root = path.resolve(__dirname, '..');
const doi = (k, m) => { const i = process.argv.indexOf('--' + k); return i < 0 ? m : process.argv[i + 1]; };
const RA = doi('ra', '/tmp/o2o'), [W, H] = doi('khung', '390x844').split('x').map(Number), CONG = doi('cong', '8796');
const url = 'http://127.0.0.1:' + CONG;
const TC = [{nhom: 'Đường', lua_chon: ['Bình thường', '50% đường', '0% đường'], mac_dinh: 'Bình thường'}];
const DA = {nhom: 'Đá', lua_chon: ['Bình thường', 'Đá riêng', '50% đá', '0% đá'], mac_dinh: 'Bình thường'};
/* Cùng dạng bien_tap_menu.ghi_chu_pha trả về. */
const DAM = {'Cà phê': ['Ít cà phê', 'Nhiều cà phê'], 'Trà': ['Ít trà', 'Đậm trà'], 'Matcha': ['Ít matcha', 'Đậm matcha']};
const GC = g => (DAM[g] ? [{nhom: g + ' đậm nhạt', lua_chon: DAM[g], gc: 1}] : []).concat([{nhom: 'Đường để riêng', lua_chon: ['Đường riêng'], gc: 1}, {nhom: 'Mang đi', lua_chon: ['Mang đi'], gc: 1}]);
const NUOC = ['Cà phê', 'Trà', 'Matcha', 'Cacao', 'Ice Cream - Kem'];
const MO = ['Vỏ giòn nhiều lớp, nhân kem mịn, vị ngọt nhẹ.', 'Hương thơm dịu, hậu vị dài, hợp dùng cùng bánh nướng.'];
function mau() {
  const tep = process.env.VGB_MON_THU;
  if (tep && fs.existsSync(tep)) return JSON.parse(fs.readFileSync(tep, 'utf8'));
  const ra = [];
  [['Cà phê', 'Cà Phê Mẫu'], ['Trà', 'Trà Mẫu'], ['Matcha', 'Matcha Mẫu']].forEach(([g, t], i) => [1, 2, 3].forEach(n => ['Đá/Iced', 'Nóng/Hot'].forEach((x, j) => {
    if (n < 3 || !j) ra.push({name: 'N' + i + n + j, item_name: t + ' ' + n + ', ' + x, image: '', standard_rate: 65000 + n * 10000, item_group: g});
  })));
  ['Bánh lạnh', 'Bánh nướng', 'Bánh khô'].forEach((g, i) => [1, 2, 3, 4].forEach(n => ra.push({name: 'B' + i + n, item_name: g + ' mẫu số ' + n, image: '', standard_rate: 55000 + n * 10000, item_group: g})));
  return ra;
}
function quay() {
  const m = mau(), nuoc = m.filter(x => NUOC.includes(x.item_group)), banh = m.filter(x => !NUOC.includes(x.item_group));
  const chung = x => ({ma: x.name, ten: x.item_name, gia: x.standard_rate, anh: x.image || '', tai_ban: 1, giao: 1});
  const nhom = [...new Set(nuoc.map(x => x.item_group))];
  return {cap_nhat: '2026-12-31 10:00:00', quay: [{ma: 'TCV', ten: 'The Vagabond Quận 1', ten_ngan: 'Quận 1', dia_chi: '9 Trần Cao Vân',
    mon: banh.map((x, i) => ({...chung(x), nhom: x.item_group, con: i % 5 === 3 ? 2 : 6 + i, mo_ta: MO[0]})),
    do_uong: nuoc.map(x => ({...chung(x), nhom_goc: x.item_group, nhom_hien: x.item_group, tc: [DA].concat(TC, GC(x.item_group)), tp: ['T1', 'T2'], mo_ta: MO[1]})),
    nhom_menu: [{ma: 'banh', ten: 'Bánh', loai: 'banh', so: banh.length}].concat(nhom.map(n => ({ma: n, ten: n, loai: 'nuoc', so: 1}))),
    hot: [nuoc[0], banh[0], nuoc[2], banh[2], nuoc[4]].filter(Boolean).map(x => x.name),
    topping: [{ma: 'T1', ten: 'Trân châu ô long', gia: 15000}, {ma: 'T2', ten: 'Sữa yến mạch', gia: 20000}],
    combo: [{ma: 'KMCB1', ten: 'Combo mẫu: Croissant và Latte', gia: 119000, goc: 140000, con: 5, tai_ban: 1, giao: 1, anh: (banh[0] || {}).image || '',
      thanh_phan: [{ten: 'Croissant', sl: 1}, {ten: 'Cà phê Latte', sl: 1}]}]}]};
}
(async () => {
  fs.mkdirSync(RA, {recursive: true});
  const sv = spawn('python3', ['cong_cu/xem_thu_web_vue.py', CONG], {cwd: root, stdio: 'ignore'});
  let br;
  try {
    for (let i = 0; i < 80; i++) { try { await fetch(url + '/banh'); break; } catch (e) { await new Promise(r => setTimeout(r, 100)); } }
    br = await chromium.launch();
    const c = await br.newContext({viewport: {width: W, height: H}, deviceScaleFactor: 2, hasTouch: true, isMobile: W < 700, permissions: ['clipboard-write'], timezoneId: 'Asia/Ho_Chi_Minh'});
    await c.route('**/*', r => r.request().url().startsWith(url) ? r.continue() : r.abort());
    await c.route('**/files/**', r => { const f = path.join(process.env.VGB_ANH_THU || '/khong', path.basename(decodeURIComponent(new URL(r.request().url()).pathname))); return fs.existsSync(f) ? r.fulfill({path: f}) : r.fulfill({status: 404}); });
    const J = m => r => r.fulfill({json: {message: m}});
    /* Máy xem thử không dựng Jinja: bỏ thẻ mẫu cho khỏi lọt chữ lạ vào ảnh. */
    await c.route('**/web_moi/banh?*', async r => { const x = await r.fetch(); r.fulfill({response: x, body: (await x.text()).replace(/\{%[\s\S]*?%\}|\{\{[\s\S]*?\}\}/g, '')}); });
    const Q = quay();
    await c.route('**/api/method/vagabond.kiem_kho.con_tren_quay_web*', J(Q));
    let mo = 1;
    await c.route('**/api/method/vagabond.goi_mon_ban.mo_ban*', r => J({ok: 1, diem: 'TCV', ten: 'Quận 1', ban: 'A5', mo_cua: mo, gio: '7:00 - 22:00', gioi_thieu: 0, wifi: mo ? {ten: 'Wifi Mẫu  Cửa Hàng', mk: 'mat  khaumau'} : null})(r));
    await c.route('**/api/method/vagabond.goi_y_mua.cap_quay*', J({bat: 1, toi_da: 4, nguong: 3, thanh_mien_phi: 0, cap: Q.quay[0].do_uong.slice(4, 8).map((m, i) => ({mon_goc: Q.quay[0].mon[1].ma, mon_goi_y: m.ma, ly_do_vn: 'Hợp dùng cùng', uu_tien: i})), ly_do_nhom: {'Bánh trên tủ': ['Ngon khi dùng cùng nước', ''], 'Đồ uống': ['Hợp dùng cùng bánh', '']}}));
    await c.route('**/api/method/vagabond.goi_mon_ban.goi', J({ok: 1, ma: 'GMB-THU-1', token: 'x'}));
    /* v1369 tự tính tiền: quầy nhận món thì bàn có hoá đơn, khách tự trả; đăng nhập thì có điểm và voucher. */
    let nhan = 0, dn = 0;
    const QR = 'data:image/svg+xml;utf8,' + encodeURIComponent('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 21 21"><rect width="21" height="21" fill="#fff"/>' + Array.from({length: 200}, (_, i) => '<rect x="' + (i * i * 7 + i * 3) % 21 + '" y="' + (i * 13 + (i >> 2)) % 21 + '" width="1" height="1"/>').join('') + '</svg>');
    const UD = {ok: 1, dang_nhap: 1, sdt: '0900 *** 001', co_hoa_don: 1, chon: null, tv: {trang_thai: 'gan'}, diem: {so_du: 320, toi_da: 60, tien: 60000, da_tru: 0, ly_do: ''},
      ds: [{loai: 'ma', ma: 'MAU10', nhom: 'vi', ten: 'Giảm 10% hoá đơn', phu: 'Mã MAU10', giam: 23000, dung_duoc: 1}]};
    await c.route('**/api/method/vagabond.goi_mon_ban.trang_thai*', r => J(nhan ? {ok: 1, trang_thai: 'Đã nhận', luc: '10:20', nhan_luc: '10:21', tam_tinh: 230000, bill: {khoa: 'b1', tong: 230000}, mon: []} : {ok: 1, trang_thai: 'Chờ nhận', luc: '10:20', tam_tinh: 230000, mon: []})(r));
    await c.route('**/api/method/vagabond.uu_dai_ban.ds*', r => J(dn ? UD : {ok: 1, dang_nhap: 0})(r));
    await c.route('**/api/method/vagabond.ck_ban.trang_thai*', J({ok: 1, tt: 'cho', tien: 230000}));
    await c.route('**/api/method/vagabond.api.tra_mst*', J({ok: 1, ten: 'CÔNG TY TNHH MẪU', dia_chi: '1 Đường Mẫu, TP HCM'}));
    await c.route('**/api/method/vagabond.ck_ban.thong_tin*', r => J({ok: 1, ma: 'TCVA5MAU', tien: 230000, noi_dung: 'TCVA5MAU', ngan_hang: 'MB Bank', stk: '0000000000', chu_tk: 'TAI KHOAN MAU', anh: QR, giam: 0,
      mon: [{ten: 'Croissant', sl: 2, tien: 110000}, {ten: 'Cà phê Latte', sl: 2, tien: 120000}], hd_luu: /hd=\d|"hd":"\d/.test(r.request().postData() || '') ? 1 : 0, hd_cau: '',
      app: ['Vietcombank', 'BIDV', 'MB Bank', 'Techcombank', 'VietinBank', 'ACB'].map((t, i) => ({ma: 'a' + i, ten: t, link: '#', tu_dien: 1}))})(r));
    const p = await c.newPage(); const loi = []; p.on('pageerror', e => { loi.push(e.message); console.log('LỖI TRANG', e.message.slice(0, 400)); }); p.on('console', m => { if (/error|warn/.test(m.type()) && !/ERR_FAILED|404/.test(m.text())) console.log(m.text().slice(0, 300)); }); p.setDefaultTimeout(6000);
    const chup = async t => { await p.waitForTimeout(450); await p.screenshot({path: path.join(RA, t + '-' + W + '.png')}); };
    const do_ = async t => { const o = await p.evaluate(() => {
      const hien = e => { const r = e.getBoundingClientRect(), s = getComputedStyle(e); return r.width > 1 && r.height > 1 && s.visibility !== 'hidden' && s.display !== 'none' && r.bottom > 0 && r.top < innerHeight; };
      const a = [...document.querySelectorAll('#store *,.gb *')].filter(hien);
      /* Chữ chìm vào nền: tỉ lệ tương phản dưới 4,5 trên nền đặc gần nhất (nền ảnh, nền vẽ bằng gradient thì bỏ qua). */
      const so = v => (v.match(/[\d.]+/g) || []).map(Number), sang = c => { const f = c.map(v => { v /= 255; return v <= .03928 ? v / 12.92 : ((v + .055) / 1.055) ** 2.4; }); return .2126 * f[0] + .7152 * f[1] + .0722 * f[2]; };
      const nen = e => { for (; e; e = e.parentElement) { const s = getComputedStyle(e), c = so(s.backgroundColor); if (/gradient/.test(s.backgroundImage)) return null; if (c.length === 3 || c[3] > .95) return c.slice(0, 3); } return [255, 255, 255]; };
      const chim = a.filter(e => [...e.childNodes].some(n => n.nodeType === 3 && n.textContent.trim())).map(e => { const n = nen(e), m = so(getComputedStyle(e).color); if (!n) return ''; const al = m[3] === undefined ? 1 : m[3], c = m.slice(0, 3).map((v, i) => v * al + n[i] * (1 - al)), x = sang(c), y = sang(n), k = (Math.max(x, y) + .05) / (Math.min(x, y) + .05); return k < 4.5 ? (e.className || e.tagName) + ':' + k.toFixed(1) : ''; }).filter(Boolean).slice(0, 8);
      return {chim, tran: document.documentElement.scrollWidth - innerWidth,
        nut: a.filter(e => e.matches('button,a,input') && (e.getBoundingClientRect().height < 43.9)).map(e => (e.id || e.className) + ':' + Math.round(e.getBoundingClientRect().height)).slice(0, 8),
        chu: a.filter(e => [...e.childNodes].some(n => n.nodeType === 3 && n.textContent.trim()) && parseFloat(getComputedStyle(e).fontSize) < 13).map(e => e.className || e.tagName).slice(0, 8)}; });
      console.log(t, JSON.stringify(o)); };
    await p.goto(url + '/web_moi/banh?diem=TCV&ban=A5&k=0123456789abcdef#/in-store');
    await p.waitForSelector('#storeLuoi [data-them]'); await p.waitForTimeout(700);
    await chup('1-mo-trang'); await do_('mo trang');
    await p.click('#gbWifiNut'); await p.waitForSelector('#gbWifiBao');
    /* Khách phải gõ lại hoặc nhấn giữ để chép: innerText là chữ khách thấy, hai dấu cách liền nhau không được gộp thành một. */
    const wf = await p.evaluate(() => ['#gbWifiNut b', '#gbWifiMk', '#gbWifiBao'].map(k => document.querySelector(k).innerText));
    if (wf[0] !== 'Wifi Mẫu  Cửa Hàng' || wf[1] !== 'mat  khaumau' || !wf[2].includes('Wifi Mẫu  Cửa Hàng')) { console.log('HỎNG wifi mất dấu cách', JSON.stringify(wf)); process.exitCode = 1; }
    await chup('1b-wifi'); await do_('wifi');
    await p.locator('#ooNhom button').nth(3).click(); await p.waitForTimeout(900); await chup('2-danh-sach'); await do_('danh sach');
    const banh1 = p.locator('.oo-luoi [data-them="' + Q.quay[0].mon[1].ma + '"]').first();
    await banh1.scrollIntoViewIfNeeded(); await banh1.click(); await p.waitForTimeout(200);
    const uong = Q.quay[0].do_uong[0].ma; 
    const b = p.locator('.oo-luoi [data-them="' + uong + '"]').first();
    if (await b.count()) { await b.scrollIntoViewIfNeeded(); await b.click(); await p.waitForSelector('#gbChon.open'); await p.waitForTimeout(2600); await chup('3-chon-mon'); await do_('chon mon');
      for (const k of ['Đá=50% đá', 'Đường=50% đường', 'Đường để riêng=Đường riêng']) await p.click('#gbChon [data-tc="' + k + '"]');
      await p.locator('#gbGhiChuLy').scrollIntoViewIfNeeded(); await chup('3b-ghi-chu-ly'); await do_('ghi chu ly'); await p.click('#gbThemLy'); }
    await p.waitForTimeout(2600); await chup('4-co-gio'); await do_('co gio');
    await p.click('#gbXemGio'); await chup('5-gio'); await do_('gio');
    for (const k of ['Mang ra cùng lúc', 'Xin nước lọc']) await p.click('[data-gc="' + k + '"]');
    await chup('5b-ghi-chu-gio'); await do_('ghi chu gio');
    /* Bấm cộng món nước ở khối gợi ý: bảng chọn phải nằm trên giỏ. */
    const gy = p.locator('#gyBan button').first();
    if (await gy.count()) { await gy.click(); await p.waitForSelector('#gbChon.open'); await p.waitForTimeout(700); await chup('5c-chon-tu-goi-y'); await do_('chon tu goi y');
      const tren = await p.evaluate(() => { const n = document.querySelector('#gbThemLy').getBoundingClientRect(); return !!document.elementFromPoint(n.x + n.width / 2, n.y + n.height / 2).closest('#gbChon'); });
      console.log('bảng chọn nằm trên giỏ:', tren); await p.click('#gbThemLy'); await p.waitForTimeout(500); }
    await p.click('#gbGoi'); await p.waitForTimeout(1500); await p.evaluate(() => scrollTo(0, 0)); await chup('6-da-goi'); await do_('da goi');
    await p.click('#gbXemDon'); await chup('7-don-ban'); await do_('don ban'); await p.click('#gbDonBan .gb-x'); await p.waitForTimeout(400);
    nhan = 1; await p.waitForSelector('#gbBarTra', {timeout: 60000}); await chup('7b-moi-tu-tra'); await do_('moi tu tra');
    await p.click('#gbChuongNut'); await chup('8-tro-giup'); await do_('tro giup');
    await p.click('[data-lydo="Gọi nhân viên tới bàn"]'); await chup('8b-tro-giup-chon'); await do_('tro giup chon');
    await p.click('[data-tulam="tra"]'); await p.waitForSelector('#gbCkApp'); await chup('10-thanh-toan'); await do_('thanh toan'); await p.click('#gbTra .gb-x'); await p.waitForTimeout(300);
    dn = 1; await p.click('#gbBarTra'); await p.waitForSelector('#gbTraDiem'); await chup('10b-diem-voucher'); await do_('diem voucher');
    await p.click('#gbTraXem'); await p.click('#gbTraVat'); await p.fill('#gb-tra-hd', '0100000001'); await p.waitForTimeout(900); await p.fill('#gb-tra-mail', 'ketoan@congty.vn');
    await p.locator('#gbTraHdLuu').scrollIntoViewIfNeeded(); await chup('10c-hoa-don'); await do_('hoa don');
    await p.locator('#gbTraKhac').scrollIntoViewIfNeeded(); await chup('10d-ma-qr'); await do_('ma qr');
    await p.click('#gbTraKhac'); await p.locator('#gbTraVeCk').scrollIntoViewIfNeeded(); await chup('10e-tien-mat-the'); await do_('tien mat the'); await p.click('#gbTra .gb-x'); await p.waitForTimeout(300);
    await p.fill('#gbTimO', 'tra'); await chup('9-tim'); await do_('tim');
    mo = 0; const p2 = await c.newPage(); await p2.goto(url + '/web_moi/banh?diem=TCV&ban=A5&k=0123456789abcdef#/in-store'); await p2.waitForSelector('#gbNgoaiGio'); await p2.waitForTimeout(900);
    await p2.screenshot({path: path.join(RA, '11-ngoai-gio-' + W + '.png')});
    if (loi.length) console.log('LỖI JS', loi);
  } finally { if (br) await br.close(); sv.kill(); }
})().catch(e => { console.error(e); process.exit(1); });
