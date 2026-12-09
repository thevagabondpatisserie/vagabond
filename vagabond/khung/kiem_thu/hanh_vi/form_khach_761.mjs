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
  k.S.CART[0].chiec.forEach(c => { c.co = false; }); chonNgay(k); k.S.CO.dongy = true;
  k.S.CO.vat = true; k.S.f.mst = '0300000000';
  la('gửi được', (await k.submitOrder()).buoc, 'xong');
  la('thân gửi mang mã form, mã sổ, không gửi hoá đơn đã ẩn', [gui[0].form, gui[0].ma_dia_chi, gui[0].hoa_don, gui[0].dia_chi],
    [MA, 'DC-2', null, '5 Đường Giả, Phường Thử']);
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
  const {mt} = moiTruong({'vagabond.form_khach.mo_form': () => MO(k),
    'vagabond.don_hang.tao_don': () => ({ok: 0, ly_do: 'form_da_gui'})});
  k = taoKho(mt);
  await k.napForm(MA);
  k.S.CART[0].chiec.forEach(c => { c.co = false; }); chonNgay(k); k.S.CO.dongy = true;
  la('dừng ở lỗi', (await k.submitOrder()).buoc, 'loi');
  la('câu báo', k.S.FORM.loi, 'Đơn từ link này đã gửi tới chúng tôi. Quý khách cần đổi gì xin nhắn chúng tôi.');
  dung('nút gửi mở lại', !k.S.dangGui && !k.S.guiXong);
});

console.log('form_khach_761: ' + dat + ' đạt, ' + hong + ' hỏng');
if (hong) { console.log(loi.join('\n')); process.exit(1); }
