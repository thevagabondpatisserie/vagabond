'use strict';
/* v1085 trang/tt.html ở đường /don-hang/<mã>: chạy THẬT mã trang trên DOM giả, máy chủ giả, đồng hồ bấm tay. */
const vm = require('vm'), {doc, nap} = require('./qr_474_chung'), {taiLieuGia} = require('./dom_gia');
function trang(tl) {
  const document = taiLieuGia(); document.hidden = false;
  for (const id of ['than', 'toast', 'ttBang']) { const x = document.createElement('div'); x.setAttribute('id', id); document.body.appendChild(x); }
  const c = {document, console, URLSearchParams, location: {pathname: '/don-hang/101450-k7m2xq9p', search: ''}, navigator: {}, setTimeout: (f, ms) => { if (ms === 1000) c.giay = f; return 1; }, Date: {now: () => c.gio}, gio: 1e12,
    setInterval: f => { c.nhip = f; return 1; }, clearInterval() { c.dung = 1; }, goi: []};
  c.window = c; nap(c);
  c.tl = tl; c.fetch = async u => { c.goi.push(u); return {json: async () => ({message: c.tl})}; };
  for (const s of doc('vagabond/trang/tt.html').matchAll(/<script([^>]*)>([\s\S]*?)<\/script>/g)) if (!s[1]) vm.runInContext(s[2], c);
  return c;
}
const nghi = async () => { for (let i = 0; i < 6; i++) await new Promise(r => setImmediate(r)); };
const buoc = [{ten: 'Nhận đơn', kieu: 'roi'}, {ten: 'Thanh toán', kieu: 'dang'}];
const don = {mon: [{ten: 'Bánh Giả', sl: 1, anh: ''}], ngay: '2026-12-31', khung_gio: '11h - 13h', noi_nhan: 'Phường Mẫu'};
const hanh = (o) => Object.assign({man: 'hanh', tieu: 'Đơn hàng đang được chuẩn bị', cau: 'Câu giả', buoc, the: null, tong: 593000, da_tra: 1, con_tra: 0, xong: 0}, o);
(async () => {
  const ra = {};
  const tra = {ok: 1, ma_don: '101450', so_tien: 593000, noi_dung_ck: '101450', tinh_trang: 'Cho thanh toan', qr_text: '', ngan_hang: {stk: '000000751'}, app: [], don,
    hanh: hanh({man: 'tra', da_tra: 0, con_tra: 1})};
  const c = trang(tra); await nghi();
  const chu = () => c.document.getElementById('than').innerHTML;
  ra.ma_link = c.goi[0].endsWith('m=101450-k7m2xq9p');
  ra.tra = chu().includes('Số tiền cần chuyển') && chu().includes('class="buoc"');
  c.tl = {ok: 1, ma_don: '101450', so_tien: 0, tinh_trang: 'Da thanh toan', don, hanh: hanh({})};
  c.nhip(); await nghi();
  ra.tu_doi = chu().includes('Đơn hàng đang được chuẩn bị') && !chu().includes('Số tiền cần chuyển') && chu().includes('Đã thanh toán');
  c.tl = Object.assign({}, c.tl, {hanh: hanh({tieu: 'Đơn hàng đang được giao', the: {dau: 'A', ten: 'Tài xế Ahamove', phu: '', link: 'https://hang.vi-du.test/x', nut: 'Theo dõi tài xế'}})});
  c.nhip(); await nghi();
  ra.tai_xe = chu().includes('href="https://hang.vi-du.test/x"') && chu().includes('Theo dõi tài xế');
  const x = trang({ok: 1, ma_don: '1', so_tien: 0, tinh_trang: 'Da thanh toan', don, hanh: hanh({the: {ten: '<b>x', link: 'javascript:alert(1)', nut: 'Bấm'}})}); await nghi();
  const hx = x.document.getElementById('than').innerHTML; ra.link_xau = !hx.includes('javascript:') && !hx.includes('<b>x');
  const y = trang(Object.assign({}, tra, {hanh: hanh({da_tra: 0, con_tra: 1})})); await nghi();
  const nut = y.document.getElementById('ttTra'); const truoc = y.document.getElementById('than').innerHTML.includes('Số tiền cần chuyển');
  nut.onclick(); ra.nut_tra = !truoc && y.document.getElementById('than').innerHTML.includes('Số tiền cần chuyển');
  /* Đếm ngược hạn 24 giờ: chạy theo số giây máy chủ báo, hết giờ thì hỏi lại; tiệm gửi lại link thì mã QR hiện lại. */
  const cho = {hanh: hanh({man: 'tra', tieu: 'Đang chờ thanh toán', da_tra: 0, con_tra: 1, con_giay: 86370})};
  const z = trang(Object.assign({}, tra, cho)); await nghi();
  const zt = () => z.document.getElementById('than').innerHTML, gio = () => zt().replace(/<[^>]*>/g, '');
  ra.dem = gio().includes('Đang chờ thanh toán') && gio().includes('trong 23:59:30');
  z.gio += 1000; z.giay(); ra.dem_xuong = z.document.getElementById('ttGio').innerHTML.replace(/<[^>]*>/g, '') === '23:59:29';
  z.tl = {ok: 1, ma_don: '101450', so_tien: 0, tinh_trang: 'Da thanh toan', don, hanh: hanh({tieu: 'Link thanh toán đã hết hạn', da_tra: 0, het_han: 1, con_giay: 0})};
  z.gio += 86400000; z.giay(); await nghi();
  ra.het_han = gio().includes('Link thanh toán đã hết hạn') && !gio().includes('Số tiền cần chuyển') && !gio().includes('Đã thanh toán');
  z.tl = Object.assign({}, tra, cho); z.nhip(); await nghi();
  ra.gui_lai = gio().includes('Số tiền cần chuyển') && gio().includes('trong 23:59:30');
  /* Sales sửa đơn rồi gửi lại QR khi khách đang mở trang: số tiền, nội dung mới hiện ra; không đổi gì thì không vẽ lại; gửi lại cùng số tiền thì hạn mới. */
  const v = trang(Object.assign({}, tra, cho)); await nghi(); const vh = () => v.document.getElementById('than').innerHTML;
  v.tl = Object.assign({}, tra, cho, {so_tien: 712000, noi_dung_ck: '101450 B'}); v.nhip(); await nghi();
  ra.doi_so_tien = vh().includes('712.000') && !vh().includes('593.000<small>') && vh().includes('101450 B');
  v.document.getElementById('than').innerHTML = 'giu'; v.gio += 20000; v.tl = Object.assign({}, v.tl, {hanh: Object.assign({}, cho.hanh, {con_giay: 86350})}); v.nhip(); await nghi();
  ra.tra_khong_ve_lai = vh() === 'giu';
  v.gio += 3600000; v.tl = Object.assign({}, v.tl, {hanh: Object.assign({}, cho.hanh, {con_giay: 86400})}); v.nhip(); await nghi();
  ra.han_moi = vh().replace(/<[^>]*>/g, '').includes('trong 24:00:00');
  /* Đơn trả thẻ còn nợ, tài xế đã nhận: trang có cả nút trả thẻ lẫn nút theo dõi. */
  const u = trang({ok: 1, ma_don: '1', so_tien: 0, don, hanh: hanh({da_tra: 0, tra_the: {ten: 'Thanh toán bằng thẻ', link: 'https://x.vi-du.test/tra-the/1', nut: 'Thanh toán bằng thẻ'}, the: {ten: 'Tài xế', link: 'https://hang.vi-du.test/x', nut: 'Theo dõi tài xế'}})}); await nghi();
  const hu = u.document.getElementById('than').innerHTML; ra.no_the_khi_giao = hu.includes('/tra-the/1"') && hu.includes('href="https://hang.vi-du.test/x"');
  const w = trang({ok: 1, ma_don: '1', so_tien: 0, don, hanh: hanh({da_tra: 0, con_giay: 500})}); await nghi();
  w.document.getElementById('than').innerHTML = 'giu'; w.tl = {ok: 1, ma_don: '1', so_tien: 0, don, hanh: hanh({da_tra: 0, con_giay: 480})}; w.nhip(); await nghi();
  ra.khong_ve_lai = w.document.getElementById('than').innerHTML === 'giu';
  process.stdout.write(JSON.stringify(ra));
})().catch(e => { console.error(e); process.exit(1); });
