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
  ra.tra = chu().includes('Số tiền cần thanh toán') && chu().includes('class="buoc"');
  c.tl = {ok: 1, ma_don: '101450', so_tien: 0, tinh_trang: 'Da thanh toan', don, hanh: hanh({})};
  c.nhip(); await nghi();
  ra.tu_doi = chu().includes('Đơn hàng đang được chuẩn bị') && !chu().includes('Số tiền cần thanh toán') && chu().includes('Đã thanh toán');
  c.tl = Object.assign({}, c.tl, {hanh: hanh({tieu: 'Đơn hàng đang được giao', the: {dau: 'A', ten: 'Tài xế Ahamove', phu: '', link: 'https://hang.vi-du.test/x', nut: 'Theo dõi tài xế'}})});
  c.nhip(); await nghi();
  ra.tai_xe = chu().includes('href="https://hang.vi-du.test/x"') && chu().includes('Theo dõi tài xế');
  /* v1360: vị trí xe đổi thì chỉ dời bản đồ, không vẽ lại trang; hết vị trí thì bỏ bản đồ, còn nút. */
  const xe = (b, them) => Object.assign({}, c.tl, {hanh: hanh(Object.assign({tieu: 'Đơn hàng đang được giao', the: Object.assign({dau: 'G', ten: 'Tài xế GreenSM', phu: b ? 'Vị trí cập nhật lúc ' + b.luc : '', link: 'https://hang.vi-du.test/x', nut: 'Mở trang'}, b ? {ban_do: b} : {})}, them))});
  const bd = () => c.document.getElementById('ttBanDo');
  c.tl = xe({lat: 10.5, lng: 106.5, luc: '14:10'}); c.nhip(); await nghi();
  const cu = bd(), s1 = cu && cu.getAttribute('src');
  c.tl = xe({lat: 10.6, lng: 106.6, luc: '14:11'}); c.nhip(); await nghi();
  ra.ban_do_doi = /q=10\.5,106\.5&/.test(s1) && bd() === cu && /q=10\.6,106\.6&/.test(cu.getAttribute('src')) && c.document.getElementById('ttXePhu').textContent === 'Vị trí cập nhật lúc 14:11';
  c.tl = xe({lat: 10.6, lng: 106.6, luc: '14:11'}, {tieu: 'Tiêu đề khác'}); c.nhip(); await nghi();
  ra.ban_do_trang_doi = chu().includes('Tiêu đề khác');
  c.tl = xe(null); c.nhip(); await nghi();
  ra.het_vi_tri = !chu().includes('ttBanDo') && chu().includes('Mở trang');
  /* v1223 Le Petit Cadeau: khối quà dùng chữ máy chủ gửi (nhãn Marketing sửa được). */
  c.tl = Object.assign({}, c.tl, {hanh: hanh({}), qua_qr: {link: 'https://x.vi-du.test/q/abc', qua: '1 Quà mẫu', han: '29/01/2027', chu: {qua: 'Tiêu đề mới', han: 'Hạn mới ', nhan: 'Nút <mới>'}}});
  c.nhip(); await nghi();
  ra.qua_chu_marketing = ['Tiêu đề mới', '1 Quà mẫu', 'Hạn mới 29/01/2027', 'Nút &lt;mới&gt;</a>', 'href="https://x.vi-du.test/q/abc"'].every(s => chu().includes(s)) && !/Quà của Quý khách|Nhận quà/.test(chu());
  const x = trang({ok: 1, ma_don: '1', so_tien: 0, tinh_trang: 'Da thanh toan', don, hanh: hanh({the: {ten: '<b>x', link: 'javascript:alert(1)', nut: 'Bấm'}})}); await nghi();
  const hx = x.document.getElementById('than').innerHTML; ra.link_xau = !hx.includes('javascript:') && !hx.includes('<b>x');
  const y = trang(Object.assign({}, tra, {hanh: hanh({da_tra: 0, con_tra: 1})})); await nghi();
  const nut = y.document.getElementById('ttTra'); const truoc = y.document.getElementById('than').innerHTML.includes('Số tiền cần thanh toán');
  nut.onclick(); ra.nut_tra = !truoc && y.document.getElementById('than').innerHTML.includes('Số tiền cần thanh toán');
  /* Đếm ngược hạn 24 giờ: chạy theo số giây máy chủ báo, hết giờ thì hỏi lại; tiệm gửi lại link thì mã QR hiện lại. */
  const cho = {hanh: hanh({man: 'tra', tieu: 'Đang chờ thanh toán', da_tra: 0, con_tra: 1, con_giay: 86370})};
  const z = trang(Object.assign({}, tra, cho)); await nghi();
  const zt = () => z.document.getElementById('than').innerHTML, gio = () => zt().replace(/<[^>]*>/g, '');
  ra.dem = gio().includes('Đang chờ thanh toán') && gio().includes('trong 23:59:30');
  z.gio += 1000; z.giay(); ra.dem_xuong = z.document.getElementById('ttGio').innerHTML.replace(/<[^>]*>/g, '') === '23:59:29';
  z.tl = {ok: 1, ma_don: '101450', so_tien: 0, tinh_trang: 'Da thanh toan', don, hanh: hanh({tieu: 'Link thanh toán đã hết hạn', da_tra: 0, het_han: 1, con_giay: 0})};
  z.gio += 86400000; z.giay(); await nghi();
  ra.het_han = gio().includes('Link thanh toán đã hết hạn') && !gio().includes('Số tiền cần thanh toán') && !gio().includes('Đã thanh toán');
  z.tl = Object.assign({}, tra, cho); z.nhip(); await nghi();
  ra.gui_lai = gio().includes('Số tiền cần thanh toán') && gio().includes('trong 23:59:30');
  /* Sales sửa đơn rồi gửi lại QR khi khách đang mở trang: số tiền, nội dung mới hiện ra; không đổi gì thì không vẽ lại; gửi lại cùng số tiền thì hạn mới. */
  const v = trang(Object.assign({}, tra, cho)); await nghi(); const vh = () => v.document.getElementById('than').innerHTML;
  v.tl = Object.assign({}, tra, cho, {so_tien: 712000, noi_dung_ck: '101450 B'}); v.nhip(); await nghi();
  ra.doi_so_tien = vh().includes('712.000') && !vh().includes('593.000<small>') && vh().includes('101450 B');
  v.document.getElementById('than').innerHTML = 'giu'; v.gio += 20000; v.tl = Object.assign({}, v.tl, {hanh: Object.assign({}, cho.hanh, {con_giay: 86350})}); v.nhip(); await nghi();
  ra.tra_khong_ve_lai = vh() === 'giu';
  v.gio += 3600000; v.tl = Object.assign({}, v.tl, {hanh: Object.assign({}, cho.hanh, {con_giay: 86400})}); v.nhip(); await nghi();
  ra.han_moi = vh().replace(/<[^>]*>/g, '').includes('trong 24:00:00');
  /* Đơn còn nợ, tài xế đã nhận: trang có nút theo dõi lẫn nút trả, bấm vào có cả hai cách. */
  const LT = 'https://x.vi-du.test/tra-the/VGB2612E0042?k=0123456789abcdef';
  const u = trang(Object.assign({}, tra, {hanh: hanh({da_tra: 0, con_tra: 1, tra_the: {link: LT}, the: {ten: 'Tài xế', link: 'https://hang.vi-du.test/x', nut: 'Theo dõi tài xế'}})})); await nghi();
  const hu = u.document.getElementById('than').innerHTML; u.document.getElementById('ttTra').onclick();
  ra.no_the_khi_giao = hu.includes('href="https://hang.vi-du.test/x"') && !!u.document.getElementById('ttCach_the') && !!u.document.getElementById('ttCach_chuyen_khoan');
  /* Một trang thanh toán chung: mở ra ở cách Sales đã chọn, khách đổi được, đồng hồ không quay lại từ đầu; cổng thẻ báo lỗi thì hiện câu của máy chủ. */
  const haiCach = Object.assign({}, tra, {cach: 'chuyen_khoan', hanh: Object.assign({}, cho.hanh, {tra_the: {link: LT}})});
  const g = trang(haiCach); await nghi(); const gh = () => g.document.getElementById('than').innerHTML, id = x => g.document.getElementById(x);
  ra.mo_ra_chuyen_khoan = gh().includes('Mã QR chuyển khoản') && !id('ttThe');
  g.gio += 60000; id('ttCach_the').onclick();
  ra.sang_the = !!id('ttThe') && !gh().includes('Mã QR chuyển khoản') && !gh().includes('000000751') && gh().replace(/<[^>]*>/g, '').includes('trong 23:58:30');
  const goc = g.fetch, gui = []; let dap = {_server_messages: JSON.stringify([JSON.stringify({message: 'Đơn này đã được thanh toán.'})])};
  g.fetch = async (u2, o) => { if (!o || o.method !== 'POST') return goc(u2); gui.push([u2, o.body]); return {json: async () => dap}; };
  id('ttThe').onclick(); await nghi();
  ra.the_loi = id('ttLoiThe').textContent === 'Đơn này đã được thanh toán.' && !id('ttThe').disabled;
  dap = {message: {url: 'https://cong.vi-du.test/pay'}}; id('ttThe').onclick(); id('ttThe').onclick; await nghi();
  ra.sang_onepay = g.location.href === 'https://cong.vi-du.test/pay' && gui[1][0].endsWith('vagabond.onepay.tao_gd') && gui[1][1] === 'ma=VGB2612E0042&k=0123456789abcdef&the=card' && !gui[1][1].includes('593');
  const g2 = trang(Object.assign({}, haiCach, {cach: 'the'})); await nghi(); ra.mo_ra_the = !!g2.document.getElementById('ttThe') && !!g2.document.getElementById('ttCach_chuyen_khoan');
  g2.document.getElementById('ttCach_atm').onclick(); const h2 = g2.document.getElementById('than').innerHTML, gui2 = [];
  g2.fetch = async (u2, o) => { gui2.push(o.body); return {json: async () => ({message: {url: 'https://cong.vi-du.test/atm'}})}; };
  g2.document.getElementById('ttThe').onclick(); await nghi();
  ra.the_atm = h2.includes('Thanh toán bằng thẻ ATM nội địa') && !h2.includes('Mã QR chuyển khoản') && !h2.includes('Thông tin chuyển khoản') && gui2[0] === 'ma=VGB2612E0042&k=0123456789abcdef&the=atm' && g2.location.href === 'https://cong.vi-du.test/atm';
  const g3 = trang({ok: 1, ma_don: '1', so_tien: 593000, cach: 'the', don, hanh: haiCach.hanh}); await nghi(); const h3 = g3.document.getElementById('than').innerHTML;
  ra.chi_the = !!g3.document.getElementById('ttThe') && !!g3.document.getElementById('ttCach_the') && !!g3.document.getElementById('ttCach_atm') && !g3.document.getElementById('ttCach_chuyen_khoan') && !h3.includes('Mã QR chuyển khoản') && h3.includes('593.000');
  const g4 = trang(tra); await nghi(); ra.chi_ck = !g4.document.getElementById('ttCach_the') && g4.document.getElementById('than').innerHTML.includes('Mã QR chuyển khoản');
  const w = trang({ok: 1, ma_don: '1', so_tien: 0, don, hanh: hanh({da_tra: 0, con_giay: 500})}); await nghi();
  w.document.getElementById('than').innerHTML = 'giu'; w.tl = {ok: 1, ma_don: '1', so_tien: 0, don, hanh: hanh({da_tra: 0, con_giay: 480})}; w.nhip(); await nghi();
  ra.khong_ve_lai = w.document.getElementById('than').innerHTML === 'giu';
  process.stdout.write(JSON.stringify(ra));
})().catch(e => { console.error(e); process.exit(1); });
