'use strict';
/* v1117 thẻ Điểm thành viên trên trang/tt.html và bước đăng nhập ở trang Club (/thanh-vien?don=): chạy THẬT mã trang trên DOM giả, máy chủ giả. */
const vm = require('vm'), {doc, nap} = require('./qr_474_chung'), {taiLieuGia} = require('./dom_gia'), K = require('./tv_khung');
function trang(tl, tra) {
  const document = taiLieuGia(); document.hidden = false;
  for (const id of ['than', 'toast', 'ttBang']) { const x = document.createElement('div'); x.setAttribute('id', id); document.body.appendChild(x); }
  const c = {document, console, URLSearchParams, location: {pathname: '/don-hang/vgb2612e0042-k7m2xq9p', search: ''}, navigator: {}, setTimeout: () => 1, Date: {now: () => 1e12}, setInterval: f => { c.nhip = f; return 1; }, clearInterval() {}, goi: [], tl, tra};
  c.window = c; c.csrf_token = 'giả'; nap(c);
  c.fetch = async (u, o) => { if (!/diem_don\./.test(u)) return {json: async () => ({message: c.tl})};
    const ham = u.split('diem_don.')[1], than = Object.fromEntries(new URLSearchParams(o.body)); c.goi.push([ham, than, o.method, o.headers['X-Frappe-CSRF-Token']]); return {json: async () => ({message: c.tra(ham, than)})}; };
  for (const s of doc('vagabond/trang/tt.html').matchAll(/<script([^>]*)>([\s\S]*?)<\/script>/g)) if (!s[1]) vm.runInContext(s[2], c);
  return c;
}
const nghi = async () => { for (let i = 0; i < 8; i++) await new Promise(r => setImmediate(r)); };
const don = {mon: [{ten: 'Bánh Giả', sl: 4, anh: ''}], ngay: '2026-12-31', khung_gio: '11h - 13h', noi_nhan: 'Phường Mẫu'};
const cho = (tien, diem, man) => ({ok: 1, ma_don: 'VGB2612E0042', so_tien: tien, tien_hang: tien - 30000, phi_giao: 30000, noi_dung_ck: 'VGB2612E0042', tinh_trang: 'Cho thanh toan', qr_text: '', ngan_hang: {}, app: [], don, diem,
  hanh: {man: man || 'tra', tieu: 'Đang chờ thanh toán', cau: '', buoc: [], tong: tien, da_tra: 0, con_tra: man ? 0 : 1, con_giay: 80000}});
async function club(ra) {
  const L = 'vgb2612e0042-k7m2xq9p'; let sai = true, xem = {tt: 'can_xac_thuc', duoi: '117', kenh: ['zalo', 'whatsapp']};
  const tra = {san_sang: () => ({otp: 1, kenh_ma: {zalo: 1, whatsapp: 1}}), the_le: () => ({}), ['thanh_toan.xem?m=' + L]: () => ({ok: 1, ma_don: 'VGB2612E0042', diem: xem}),
    'diem_don.gui_ma': a => ({ok: 1, kenh: a.kenh}), 'diem_don.xac_thuc': () => { if (sai) { sai = false; return {ok: 0, ly_do: 'ma_khong_dung'}; } return {ok: 1}; }};
  const t = await K.dungTrang(tra, '?don=' + L), tim = t.tim;
  ra.club = !K.an(tim('dang-nhap')) && !K.an(tim('gui-ma')) && K.an(tim('nut-dang-ky')) && tim('sdt').readOnly === true && tim('sdt').value === '*** *** 117' && t.tl.querySelector('.cl-cau').textContent.includes('cho đơn VGB2612E0042');
  for (const [kenh, nut] of [['zalo', 'nut-gui'], ['whatsapp', 'nut-gui-wa']]) {
    await tim('gui-ma').onsubmit({preventDefault() {}, submitter: {dataset: {kenh}}}); await K.nghi();
    const g = t.cac('diem_don.gui_ma').pop();
    ra['club_' + kenh] = !K.an(tim(nut)) && JSON.stringify(g.a) === JSON.stringify({m: L, kenh}) && !K.an(tim('xac-thuc')) && tim('trang-thai').textContent.includes(kenh === 'zalo' ? 'Zalo' : 'WhatsApp tới số *** *** 117');
  }
  tim('ma').value = '111111'; await tim('xac-thuc').onsubmit({preventDefault() {}}); await K.nghi();
  ra.club_sai = tim('trang-thai').textContent.length > 5 && !t.cac('__di').length;
  tim('ma').value = '222222'; await tim('xac-thuc').onsubmit({preventDefault() {}}); await K.nghi();
  ra.club_ve = JSON.stringify(t.cac('diem_don.xac_thuc').pop().a) === JSON.stringify({m: L, ma: '222222'}) && t.cac('__di').map(x => x.a).join() === '/don-hang/' + L && !t.cac('toi').length;
  xem = null; const n = await K.dungTrang(tra, '?don=' + L); ra.club_khong_can = n.cac('__di').map(x => x.a).join() === '/don-hang/' + L;
}
(async () => {
  const ra = {}, X = {tt: 'can_xac_thuc', duoi: '117', kenh: ['zalo', 'whatsapp']}, D = {tt: 'dung_duoc', so_du: 500000, diem: 200000, tien: 200000}, R = {tt: 'da_dung', diem: 200000, tien: 200000, bo: 1};
  const m = trang(cho(430000, X), () => ({})), than = c => c.document.getElementById('than').innerHTML; await nghi();
  ra.moi = than(m).includes('href="/thanh-vien?don=vgb2612e0042-k7m2xq9p"') && than(m).includes('Dùng điểm thành viên');
  ra.khong_lo = !/500\.000|200\.000|117/.test(than(m));
  const c = trang(cho(430000, D), ham => { if (ham === 'dung') c.tl = cho(230000, R); else c.tl = cho(430000, D); return {ok: 1, trang: c.tl}; });
  const $ = id => c.document.getElementById(id), chu = () => than(c).replace(/<[^>]*>/g, ' ');
  await nghi();
  ra.vao = chu().includes('Quý khách có 500.000 điểm') && chu().includes('Dùng 200.000 điểm cho đơn này') && chu().includes('Giảm giá 200.000 đ') && $('ttDiem').getAttribute('aria-checked') === 'false';
  $('ttDiem').onclick(); await nghi();
  const g = c.goi[0];
  ra.dung = g[0] === 'dung' && g[1].diem === '200000' && g[1].m === 'vgb2612e0042-k7m2xq9p' && g[2] === 'POST' && g[3] === 'giả' && chu().includes('230.000') && $('ttDiem').getAttribute('aria-checked') === 'true'
    && !chu().includes('430.000') && /Tiền bánh\s+400\.000/.test(chu()) && /Điểm thành viên\s+-200\.000/.test(chu());
  $('ttDiem').onclick(); await nghi(); ra.bo = c.goi[1][0] === 'bo' && chu().includes('430.000') && $('ttDiem').getAttribute('aria-checked') === 'false';
  c.tra = () => { c.tl = cho(430000, Object.assign({}, D, {diem: 90000, tien: 90000})); return {ok: 0, cau: 'Đơn hàng vừa có thay đổi.', trang: c.tl}; };
  $('ttDiem').onclick(); await nghi(); ra.da_doi = chu().includes('Dùng 90.000 điểm') && $('toast').textContent.includes('vừa có thay đổi');
  const k = trang(cho(430000, null), () => ({})); await nghi(); ra.khong_khoi = !than(k).includes('tv-the');
  const n = trang(cho(230000, R, 'hanh'), () => ({})); await nghi(); ra.tra_khi_nhan = than(n).includes('Đã dùng 200.000 điểm') && !!n.document.getElementById('ttDiem');
  const f = trang(cho(230000, Object.assign({}, R, {bo: 0})), () => ({})); await nghi(); ra.het_doi = than(f).includes('Đã dùng 200.000 điểm') && !f.document.getElementById('ttDiem');
  await club(ra);
  process.stdout.write(JSON.stringify(Object.keys(ra).filter(x => ra[x] !== true).concat('đủ ' + Object.keys(ra).length)));
})().catch(e => { console.error(e); process.exit(1); });
