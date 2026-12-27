'use strict';
/* v1117 khối Điểm thành viên trên trang/tt.html: chạy THẬT mã trang trên DOM giả, máy chủ giả. */
const vm = require('vm'), {doc, nap} = require('./qr_474_chung'), {taiLieuGia} = require('./dom_gia');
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
(async () => {
  const ra = {}, X = {tt: 'can_xac_thuc', duoi: '117', kenh: ['zalo', 'whatsapp']}, D = {tt: 'dung_duoc', so_du: 500000, diem: 200000, tien: 200000}, R = {tt: 'da_dung', diem: 200000, tien: 200000, bo: 1};
  let sai = true;
  const c = trang(cho(430000, X), (ham, t) => {
    if (ham === 'gui_ma') return {ok: 1, kenh: t.kenh};
    if (ham === 'xac_thuc') { if (sai) { sai = false; return {ok: 0, ly_do: 'ma_khong_dung'}; } c.tl = cho(430000, D); return {ok: 1}; }
    if (ham === 'dung') { c.tl = cho(230000, R); return {ok: 1, trang: c.tl}; }
    c.tl = cho(430000, D); return {ok: 1, trang: c.tl};
  });
  const $ = id => c.document.getElementById(id), chu = () => $('than').innerHTML.replace(/<[^>]*>/g, ' ');
  await nghi();
  ra.moi = chu().includes('Dùng điểm thành viên') && !!$('ttDiemMo');
  ra.khong_lo = !/500\.000|200\.000/.test(chu());
  $('ttDiemMo').onclick();
  const bang = () => $('ttBang').innerHTML;
  $('ttMa_zalo').onclick(); await nghi();
  ra.gui = bang().includes('ba số cuối là 117') && c.goi[0][0] === 'gui_ma' && c.goi[0][1].kenh === 'zalo' && c.goi[0][1].m === 'vgb2612e0042-k7m2xq9p' && !('sdt' in c.goi[0][1]) && c.goi[0][2] === 'POST' && c.goi[0][3] === 'giả' && $('ttMaO').hidden === false;
  $('ttMa_whatsapp').onclick(); await nghi(); ra.whatsapp = c.goi[1][0] === 'gui_ma' && c.goi[1][1].kenh === 'whatsapp' && $('ttMaBao').textContent.includes('qua WhatsApp');
  $('ttMa').value = '111111'; c.nhip(); await nghi(); ra.giu_hop = !!$('ttMa') && $('ttMa').value === '111111';
  $('ttMaXac').onclick(); await nghi(); ra.sai_ma = $('ttMaBao').textContent.includes('Mã chưa đúng') && !!$('ttMa');
  $('ttMa').value = '222222'; $('ttMaXac').onclick(); await nghi();
  ra.vao = bang() === '' && chu().includes('Quý khách có 500.000 điểm') && chu().includes('Dùng 200.000 điểm');
  $('ttDiemDung').onclick(); await nghi();
  ra.dung = c.goi[c.goi.length - 1][1].diem === '200000' && chu().includes('230.000') && chu().includes('Đã dùng 200.000 điểm') && !chu().includes('430.000') && /Tiền bánh\s+400\.000/.test(chu()) && /Điểm thành viên\s+-200\.000/.test(chu());
  $('ttDiemBo').onclick(); await nghi(); ra.bo = chu().includes('430.000') && !!$('ttDiemDung');
  c.tra = () => { c.tl = cho(430000, Object.assign({}, D, {diem: 90000, tien: 90000})); return {ok: 0, cau: 'Đơn hàng vừa có thay đổi.', trang: c.tl}; };
  $('ttDiemDung').onclick(); await nghi(); ra.da_doi = chu().includes('Dùng 90.000 điểm') && $('toast').textContent.includes('vừa có thay đổi');
  const k = trang(cho(430000, null), () => ({})); await nghi(); ra.khong_khoi = !k.document.getElementById('than').innerHTML.includes('Điểm thành viên');
  const n = trang(cho(230000, R, 'hanh'), () => ({})); await nghi(); ra.tra_khi_nhan = n.document.getElementById('than').innerHTML.includes('Đã dùng 200.000 điểm') && !!n.document.getElementById('ttDiemBo');
  process.stdout.write(JSON.stringify(ra));
})().catch(e => { console.error(e); process.exit(1); });
