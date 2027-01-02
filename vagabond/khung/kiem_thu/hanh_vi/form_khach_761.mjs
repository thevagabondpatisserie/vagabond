/* v761: form đặt bánh Sales gửi khách từ Chat tư vấn khách (anh Việt chọn 09/12/2026).

   Chạy THẬT kho trang đặt bánh (kho-banh.js) với Vue thật, mạng giả: khách mở link
   /banh?f=<mã>, máy chủ trả bánh, tên, số, sổ địa chỉ; khách chọn ngày giờ rồi gửi qua
   submitOrder thật; đọc đúng thân gửi máy chủ. Link hết hạn thì trang báo khách và vẫn
   cho đặt như đơn web thường. Dữ liệu GIẢ.
   Chạy: node vagabond/khung/kiem_thu/hanh_vi/form_khach_761.mjs */
import {nextTick} from '../../../public/web_vue/lib/vue.esm-browser.prod.js';
import {taoKho} from '../../../public/web_vue/banh/kho-banh.js';
import {t, tMon} from '../../../public/web_vue/kho/chu.js';

let dat = 0, hong = 0;
const loi = [];
async function ca(ten, ham) {
  try { await ham(); dat++; } catch (e) { hong++; loi.push(ten + '\n      ' + (e && e.stack ? e.stack.split('\n').slice(0, 3).join('\n      ') : e)); }
}
function la(ten, co, can) { const a = JSON.stringify(co), b = JSON.stringify(can); if (a !== b) throw new Error(ten + ': được ' + a + ', cần ' + b); }
function dung(ten, x) { if (!x) throw new Error(ten); }

const MA = 'F'.repeat(43);
function moiTruong(mang = {}) {
  const vet = [];
  const mt = {t, tMon, bayGio: () => new Date('2026-10-11T08:00:00'), hen: () => 0, huyHen: () => {},
    doc: async (p, th) => { vet.push(['GET', p, th]); return mang[p] ? mang[p](th) : {}; },
    ghi: async (p, th) => { vet.push(['POST', p, th]); return mang[p] ? mang[p](th) : {ok: true}; },
    luuTru: null, suKien: () => {}, nd: {nhan: {}}};
  return {mt, vet};
}
/* Bánh đặt trước: chọn ngày đầu tiên nhận được trên lịch (ngày đóng đơn bị bỏ qua). */
const chonNgay = k => { for (let i = 1; i < 15 && !k.S.daChonNgay; i++) k.pick(i); k.pickSlot(6); };
const banhDau = k => k.S.CAKES.find(c => c.k === 'CANDLE');
const MO = k => ({ok: 1, tieu_de: 'Đặt bánh cùng tiệm', loi_dan: 'Quý khách chọn địa chỉ rồi gửi.', an: ['hoa_don'],
  ten: 'Nguyễn Giả', sdt: '0900000111', het_han: '2026-10-12 08:00:00.000000',
  mon: [{id: banhDau(k).sizes[0].id, qty: 2}, {id: 'KHONG-CO-TREN-WEB', qty: 1}],
  dia_chi: [
    {ma: 'DC-1', ten_goi: 'Nhà', dia_chi: '9 Đường Mẫu, Phường Mẫu', nguoi_nhan: '', sdt_nhan: '', lat: 10.77, lng: 106.69, mac_dinh: 1},
    {ma: 'DC-2', ten_goi: 'Công ty', dia_chi: '5 Đường Giả, Phường Thử', nguoi_nhan: 'Lê Thử', sdt_nhan: '0912 *** 678', lat: null, lng: null, mac_dinh: 0}]});

await ca('mở link form: giỏ là bánh Sales chọn, tên, số điền sẵn, sổ địa chỉ của khách, địa chỉ mặc định đã chọn kèm toạ độ', async () => {
  const gui = [];
  let k;
  const {mt, vet} = moiTruong({'vagabond.form_khach.mo_form': () => MO(k),
    'vagabond.don_hang.tao_don': th => { gui.push(JSON.parse(th.don)); return {ok: 1, duong_dan: '/banh/xong/' + 'a'.repeat(43)}; }});
  k = taoKho(mt);
  /* Giỏ cũ trong máy của khách: link form thay hẳn. */
  k.moBanh(k.S.CAKES.find(c => c.k !== 'CANDLE' && c.sizes.length)); k.addToCart();
  const f = await k.napForm(MA); await nextTick();
  dung('form mở được', f.ok && k.dangForm());
  la('hỏi đúng cửa', vet.filter(x => x[1] === 'vagabond.form_khach.mo_form').map(x => x[2]), [{ma: MA}]);
  la('giỏ là bánh của form', k.S.CART.map(o => [o.id, o.qty]), [[banhDau(k).sizes[0].id, 2]]);
  la('bánh không bán trên web chờ ở giỏ chờ, không bịa', k.S.gioCho.banh.map(o => o.id), ['KHONG-CO-TREN-WEB']);
  la('tên, số', [k.S.f.name, k.S.f.phone], ['Nguyễn Giả', '0900000111']);
  la('sổ địa chỉ hiện đủ chữ (link riêng), địa chỉ mặc định đã chọn', k.diaChiLuu.value.map(a => [a.on, a.dau, a.duoi]),
    [[true, 'Nhà', '9 Đường Mẫu, Phường Mẫu'], [false, 'Công ty · 0912 *** 678', '5 Đường Giả, Phường Thử']]);
  la('toạ độ của sổ', k.S.CO.pickedLoc, {lat: 10.77, lng: 106.69});
  la('ô ẩn', [k.anForm('hoa_don'), k.anForm('nguoi_nhan')], [true, false]);
  la('hạn link', k.hanForm.value, '08:00 12/10');
  /* Gõ lại số: không tra sổ theo số, giữ sổ của form. */
  k.S.f.phone = '0900000222'; k.lookupPhone();
  la('đổi số giữ sổ', k.S.CO.addrList.length, 2);
  /* Khách chọn địa chỉ thứ hai, chọn ngày giờ, gửi. */
  k.selAddr(1);
  la('địa chỉ thứ hai không toạ độ', [k.S.f.addr, k.S.CO.pickedLoc], ['5 Đường Giả, Phường Thử', null]);
  /* Codex #697: địa chỉ trong sổ có người nhận riêng thì điền luôn người nhận (số che, máy chủ thay số thật). */
  la('người nhận theo sổ', [k.S.CO.other, k.S.f.rname, k.S.f.rphone], [true, 'Lê Thử', '0912 *** 678']);
  k.selAddr(0);
  la('chọn lại địa chỉ không người nhận: bỏ người nhận sổ vừa điền', [k.S.CO.other, k.S.f.rname, k.S.f.rphone], [false, '', '']);
  k.selAddr(1);
  k.S.CART[0].chiec.forEach(c => { c.co = false; }); chonNgay(k); k.S.CO.dongy = true;
  k.S.CO.vat = true; k.S.f.mst = '0300000000';
  la('gửi được', (await k.submitOrder()).buoc, 'xong');
  la('thân gửi mang mã form, mã sổ, không gửi hoá đơn đã ẩn', [gui[0].form, gui[0].ma_dia_chi, gui[0].hoa_don, gui[0].dia_chi],
    [MA, 'DC-2', null, '5 Đường Giả, Phường Thử']);
  la('thân gửi có người nhận của sổ', gui[0].nguoi_nhan, {ho_ten: 'Lê Thử', dien_thoai: '0912 *** 678'});
});

await ca('người nhận theo sổ rồi đổi sang tự lấy hay sửa địa chỉ: gửi mã sổ của người nhận riêng, máy chủ khôi phục số thật', async () => {
  const gui = [];
  let k;
  const {mt} = moiTruong({'vagabond.form_khach.mo_form': () => MO(k),
    'vagabond.don_hang.tao_don': th => { gui.push(JSON.parse(th.don)); return {ok: 1, duong_dan: '/banh/xong/' + 'a'.repeat(43)}; }});
  k = taoKho(mt);
  await k.napForm(MA);
  k.selAddr(1); k.S.f.addr = '5 Đường Giả, Phường Thử, lầu 3';
  k.S.CART[0].chiec.forEach(c => { c.co = false; }); chonNgay(k); k.S.CO.dongy = true;
  la('sửa địa chỉ gửi được', (await k.submitOrder()).buoc, 'xong');
  la('mã người nhận, không mã địa chỉ', [gui[0].ma_nguoi_nhan, 'ma_dia_chi' in gui[0], gui[0].nguoi_nhan.dien_thoai], ['DC-2', false, '0912 *** 678']);
  /* Khách tự sửa số người nhận thì không gửi mã người nhận. */
  const k2 = taoKho(mt);
  k = k2; await k2.napForm(MA); k2.selAddr(1); k2.S.f.rphone = '0901111222';
  k2.S.CART[0].chiec.forEach(c => { c.co = false; }); chonNgay(k2); k2.S.CO.dongy = true;
  la('số gõ tay gửi được', (await k2.submitOrder()).buoc, 'xong');
  dung('không mã người nhận', !('ma_nguoi_nhan' in gui[1]));
});

await ca('khách tự sửa người nhận rồi chọn địa chỉ khác: giữ chữ khách gõ', async () => {
  let k;
  const {mt} = moiTruong({'vagabond.form_khach.mo_form': () => MO(k)});
  k = taoKho(mt);
  await k.napForm(MA);
  k.selAddr(1); k.S.f.rname = 'Người Khác'; k.S.f.rphone = '0901111222';
  k.selAddr(0);
  la('giữ người nhận khách gõ', [k.S.CO.other, k.S.f.rname, k.S.f.rphone], [true, 'Người Khác', '0901111222']);
});

await ca('khách sửa chữ địa chỉ đã chọn: không gửi mã sổ (máy chủ không thay bằng bản trong sổ)', async () => {
  const gui = [];
  let k;
  const {mt} = moiTruong({'vagabond.form_khach.mo_form': () => MO(k),
    'vagabond.don_hang.tao_don': th => { gui.push(JSON.parse(th.don)); return {ok: 1, duong_dan: '/banh/xong/' + 'a'.repeat(43)}; }});
  k = taoKho(mt);
  await k.napForm(MA);
  k.S.f.addr = '9 Đường Mẫu, Phường Mẫu, cổng sau';
  k.S.CART[0].chiec.forEach(c => { c.co = false; }); chonNgay(k); k.S.CO.dongy = true;
  la('gửi được', (await k.submitOrder()).buoc, 'xong');
  la('có mã form, không mã sổ', [gui[0].form, 'ma_dia_chi' in gui[0]], [MA, false]);
});

await ca('link hết hạn lúc mở: báo khách, đặt như đơn web thường (không gửi mã form)', async () => {
  const gui = [];
  const {mt} = moiTruong({'vagabond.form_khach.mo_form': () => ({ok: 0, ly_do: 'form_het_han'}),
    'vagabond.don_hang.tao_don': th => { gui.push(JSON.parse(th.don)); return {ok: 1, duong_dan: '/banh/xong/' + 'a'.repeat(43)}; }});
  const k = taoKho(mt);
  const f = await k.napForm(MA);
  la('câu báo', f.loi, 'Link đặt bánh đã hết hạn. Quý khách nhắn chúng tôi để nhận link mới.');
  dung('không ở chế độ form', !k.dangForm());
  la('mã sai dạng không hỏi máy chủ', (await k.napForm('ngan')).loi, 'Link đặt bánh này không đúng. Quý khách nhắn chúng tôi để nhận link mới.');
  k.moBanh(banhDau(k)); k.addToCart(); k.S.CART[0].chiec.forEach(c => { c.co = false; }); k.pick(3); k.pickSlot(6);
  Object.assign(k.S.f, {name: 'Khách', phone: '0901234567', addr: '12 Đường Giả'}); k.S.CO.dongy = true;
  la('gửi được', (await k.submitOrder()).buoc, 'xong');
  dung('không mã form', !('form' in gui[0]));
});

await ca('máy chủ báo form đã gửi lúc khách bấm gửi: đầu trang đổi câu báo, không chuyển sang biên nhận', async () => {
  let k;
  const {mt, vet} = moiTruong({'vagabond.form_khach.mo_form': () => MO(k),
    'vagabond.don_hang.tao_don': () => ({ok: 0, ly_do: 'form_da_gui'})});
  k = taoKho(mt);
  await k.napForm(MA);
  k.S.CART[0].chiec.forEach(c => { c.co = false; }); chonNgay(k); k.S.CO.dongy = true;
  la('dừng ở lỗi', (await k.submitOrder()).buoc, 'loi');
  la('câu báo', k.S.FORM.loi, 'Đơn từ link này đã gửi tới chúng tôi. Quý khách cần đổi gì xin nhắn chúng tôi.');
  dung('không treo nút', !k.S.dangGui && !k.S.guiXong);
  /* Codex #697: thẻ thứ hai của cùng link bấm gửi lại không được thành đơn web thường (đơn trùng). */
  la('bấm lại vẫn chặn', (await k.submitOrder()).buoc, 'loi');
  la('chỉ hỏi máy chủ một lần', vet.filter(x => x[1] === 'vagabond.don_hang.tao_don').length, 1);
  dung('khoá form', k.S.FORM.khoa);
});

await ca('mở link đã gửi đơn: khoá gửi, không mời đặt như đơn web thường', async () => {
  const {mt, vet} = moiTruong({'vagabond.form_khach.mo_form': () => ({ok: 0, ly_do: 'form_da_gui'})});
  const k = taoKho(mt);
  const f = await k.napForm(MA);
  dung('khoá', f.khoa);
  k.moBanh(banhDau(k)); k.addToCart(); k.S.CART[0].chiec.forEach(c => { c.co = false; }); chonNgay(k);
  Object.assign(k.S.f, {name: 'Khách', phone: '0901234567', addr: '12 Đường Giả'}); k.S.CO.dongy = true;
  la('không gửi', (await k.submitOrder()).buoc, 'loi');
  la('không hỏi máy chủ', vet.filter(x => x[1] === 'vagabond.don_hang.tao_don').length, 0);
});

await ca('máy chủ báo địa chỉ trong sổ không còn: giữ form, khách chọn lại rồi gửi được', async () => {
  let k, lan = 0;
  const {mt} = moiTruong({'vagabond.form_khach.mo_form': () => MO(k),
    'vagabond.don_hang.tao_don': () => (++lan === 1 ? {ok: 0, ly_do: 'form_dia_chi'} : {ok: 1, duong_dan: '/banh/xong/' + 'a'.repeat(43)})});
  k = taoKho(mt);
  await k.napForm(MA);
  k.S.CART[0].chiec.forEach(c => { c.co = false; }); chonNgay(k); k.S.CO.dongy = true;
  la('lần đầu báo lỗi', (await k.submitOrder()).buoc, 'loi');
  dung('vẫn ở chế độ form, không khoá', k.dangForm() && !k.S.FORM.khoa);
  la('chọn lại rồi gửi được', (await k.submitOrder()).buoc, 'xong');
});

await ca('link ngắn tám ký tự (v1082, /dat-banh/<mã>): trang hỏi máy chủ, không tự báo link không đúng', async () => {
  let k;
  const NGAN = 'k7m2xq9p';
  const {mt, vet} = moiTruong({'vagabond.form_khach.mo_form': () => MO(k)});
  k = taoKho(mt);
  const f = await k.napForm(NGAN);
  la('hỏi máy chủ đúng mã', vet.filter(x => x[1] === 'vagabond.form_khach.mo_form').map(x => x[2]), [{ma: NGAN}]);
  dung('mở được form', f.ok && k.dangForm() && !f.loi);
});

/* v1146 (anh Việt 28/12/2026): bánh do Sales chọn, phần còn lại y trang đặt bánh, thanh toán tách ra. */
await ca('v1146 giỏ khoá: dòng Sales chọn thì khoá, món khách thêm từ gợi ý thì không; gửi bằng cách mặc định dù máy từng chọn thẻ; form cũ không khoá', async () => {
  const gui = [];
  let k, khoa = 1;
  const {mt} = moiTruong({'vagabond.form_khach.mo_form': () => Object.assign(MO(k), khoa ? {khoa_gio: 1} : {}),
    'vagabond.don_hang.tao_don': th => { gui.push(JSON.parse(th.don)); return {ok: 1, duong_dan: '/banh/xong/' + 'a'.repeat(43)}; }});
  k = taoKho(mt);
  await k.napForm(MA);
  const dong = k.S.CART[0];
  la('khoá dòng Sales', [k.gioKhoa(), k.khoaDong(dong), k.khoaDong(Object.assign({}, dong, {goi_y: 1})), k.khoaDong({id: 'KHAC'})], [true, true, false, false]);
  k.S.cauHinh = Object.assign({}, k.S.cauHinh, {onepay: 1}); k.S.CO.pay = 'card';
  dung('cổng thẻ đang bật', k.paysHien.value.some(p => p.k === 'card'));
  dung('câu dưới tổng nói chưa cần trả', k.cauThanhToan.value.join(' ').includes('chưa cần thanh toán'));
  dong.chiec.forEach(c => { c.co = true; c.wish = 'Chúc mừng'; }); chonNgay(k); k.S.CO.dongy = true;
  la('gửi được', (await k.submitOrder()).buoc, 'xong');
  la('không gửi cách trả khách chưa thấy', gui[0].thanh_toan, 'bank');
  la('bánh, số lượng, cờ đúng như trang web', [gui[0].items[0].quantity, JSON.stringify(gui[0]).includes('Chúc mừng')], [2, true]);
  khoa = 0;
  await k.napForm(MA);
  la('form phát trước bản này', [k.gioKhoa(), k.khoaDong(k.S.CART[0])], [false, false]);
});

await ca('v1146 Codex #1141: lùi ra danh mục khi giỏ khoá thì không thêm, không đổi được bánh Sales chọn; gợi ý ở giỏ vẫn thêm; form cũ và đơn web thường thêm như trước', async () => {
  for (const [khoa, them] of [[1, false], [0, true]]) {
    let k;
    const {mt} = moiTruong({'vagabond.form_khach.mo_form': () => Object.assign(MO(k), khoa ? {khoa_gio: 1} : {})});
    k = taoKho(mt);
    await k.napForm(MA);
    const gio = () => k.S.CART.filter(o => !o.goi_y).map(o => [o.id, o.qty]);
    const dau = gio();
    k.S.tab = 'order'; k.moBanh(banhDau(k));
    la('thêm từ trang bánh, khoá ' + khoa, k.addToCart(), them ? 'them' : false);
    la('nút + trên thẻ, khoá ' + khoa, k.themNhanh(Object.assign({}, banhDau(k), {sizes: banhDau(k).sizes.slice(0, 1)}), 'order'), them ? 'them' : 'chan');
    la('giỏ giữ nguyên, khoá ' + khoa, JSON.stringify(gio()) === JSON.stringify(dau), !them);
    if (khoa) dung('báo khách nhắn lại trong khung chat', k.S.toast.chu.includes('khung chat'));
    k.S.MUA = Object.assign({}, k.S.MUA, {mon: [{ma: 'MUA-GIA', ten: 'Bánh Mùa Giả', gia: 100000, con: 9}]});
    dung('bảng mùa giả đọc được', !!k.timMonMua('MUA-GIA'));
    la('thêm hàng mùa vụ, khoá ' + khoa, k.themHangMua('MUA-GIA'), them);
    la('món gợi ý ở giỏ', k.themGoiY({ma: 'GOI-Y-GIA', ten: 'Nến giả', gia: 20000}), true);
  }
});

await ca('v1146 mở lại link đã gửi: chỉ theo đường biên nhận đúng dạng, đường lạ thì đứng yên', async () => {
  for (const [den, mong] of [['/banh/xong/' + 'b'.repeat(43), '/banh/xong/' + 'b'.repeat(43)], ['https://xau.example/' + 'b'.repeat(43), ''], ['//xau.example', ''], ['', '']]) {
    const {mt} = moiTruong({'vagabond.form_khach.mo_form': () => ({ok: 0, ly_do: 'form_da_gui', den})});
    const k = taoKho(mt);
    await k.napForm(MA);
    la('den ' + den.slice(0, 14), k.S.FORM_DEN, mong);
  }
});

console.log('form_khach_761: ' + dat + ' đạt, ' + hong + ' hỏng');
if (hong) { console.log(loi.join('\n')); process.exit(1); }
