/* v1096 (anh Việt chọn 27/12/2026): web nhận bánh ổ đặt trước tới 31/01, từ ngày thứ tư mỗi cỡ
   tối đa một số bánh mỗi ngày. Chạy THẬT kho trang đặt bánh (kho-banh.js), đồng hồ cố định, máy
   chủ giả trả tồn đúng hình dạng kiem_banh._dat_truoc_theo_decor.

   Chạy: node vagabond/khung/kiem_thu/hanh_vi/dat_xa_web_1096.mjs */
import {taoKho} from '../../../public/web_vue/banh/kho-banh.js';
import {t0} from '../../../public/web_vue/kho/thuan.js';

let dat = 0, hong = 0;
async function ca(ten, ham) {
  try { await ham(); dat++; console.log('  DAT   ' + ten); } catch (e) { hong++; console.log('  HONG  ' + ten + '\n        ' + (e && e.message || e)); }
}
function la(ten, co, can) { const a = JSON.stringify(co), b = JSON.stringify(can); if (a !== b) throw new Error(ten + ': được ' + a + ', cần ' + b); }
function dung(ten, x) { if (!x) throw new Error(ten); }

const CANDLE = 'BAWC00139';
const xa = (them = {}) => Object.assign({cm: 12, ma: CANDLE, gia: 650000, con: 3, con_mai: 3, con_xa: 2, xa_ngay: {'2026-12-31': 0, '2027-01-02': 2}}, them);
/* `ton.dt` đổi được giữa chừng, như máy chủ vừa có đơn mới. */
async function moi(ton, gio = '2026-12-27T10:00:00') {
  const mt = {
    t: t0, tMon: (ma, tr, d) => d || '', bayGio: () => new Date(gio), hen: () => 0, huyHen: () => {},
    doc: async p => (/co_the_ban_hom_nay/.test(p) ? {banh: {}, chi_hien: 1, dat_truoc: ton.dt} : {}), ghi: async () => ({ok: true}),
    luuTru: {getItem: () => null, setItem: () => {}, removeItem: () => {}}, suKien: () => {}, nd: {nhan: {}}
  };
  const k = taoKho(mt);
  k.phucHoiGio();
  k.S.tab = 'order';
  await k.napTon();
  return k;
}
const mo = (size = xa()) => ({dt: {xa: {den: '2027-01-31', tran: 5}, nhom: [{ten: 'CANDLE', sizes: [size]}]}});
const them = k => { k.moBanh(k.S.CAKES.find(c => c.k === 'CANDLE')); return k.addToCart(); };
const lichTab = k => k.ngayRailDatTruoc.value.map(d => d.i);
const dai = (a, b) => Array.from({length: b - a + 1}, (_x, i) => a + i);

await ca('1. Lịch tab Đặt bánh trước: ngày mai tới 31/01/2027, bỏ 31/12 đã đủ; sau 31/01 không có ô nào', async () => {
  const k = await moi(mo());
  la('các ngày', lichTab(k), [1, 2, 3].concat(dai(5, 35)));
});

await ca('1b. Ngày cuối gần hơn hai tuần: lịch giỏ vẫn dài 14 ô nhưng ngày sau ngày cuối thì khoá', async () => {
  const t = mo(); t.dt.xa.den = '2027-01-03';
  const k = await moi(t);
  la('các ngày của tab', lichTab(k), [1, 2, 3, 5, 6, 7]);
  them(k);
  la('04/01 khoá', k.ngayRail.value.find(d => d.i === 8).off, true);
});

await ca('1c. v1100 mỗi tháng một số: tháng 12 không nhận thì ẩn, tháng 1 nhận 2 bánh một ngày, ngày đã có đơn theo số còn', async () => {
  const k = await moi(mo(xa({xa_ngay: {'2027-01-02': 1}, xa_thang: {'2027-01': 2}})));
  la('các ngày của tab', lichTab(k), [1, 2, 3].concat(dai(5, 35)));
  them(k);
  k.pick(9);
  la('đặt cái thứ hai cho 05/01', them(k), 'them');
  la('02/01 còn 1 mà giỏ có 2: khoá; 03/01 còn 2: mở', [6, 7].map(i => k.ngayRail.value.find(d => d.i === i).off), [true, false]);
  la('cái thứ ba quá số của tháng', them(k) === 'them', false);
});

await ca('2. Chưa mở (máy chủ không gửi xa): lịch ba ngày tới như trước, bấm ngày xa báo câu cũ', async () => {
  const s = xa(); delete s.xa_ngay;
  const k = await moi({dt: {nhom: [{ten: 'CANDLE', sizes: [s]}]}});
  la('các ngày', lichTab(k), [1, 2, 3]);
  them(k); k.pick(5);
  dung('câu cũ', /trong 3 ngày tới/.test(k.S.toast.chu));
});

await ca('3. Chọn 05/01: đặt được, ngày 31/12 và 01/02 khoá, câu báo mới không nhắc 3 ngày hay Zalo', async () => {
  const k = await moi(mo());
  la('thêm vào giỏ', them(k), 'them');
  k.pick(9);
  la('nhận 05/01', k.S.ngayChon, '2027-01-05');
  k.pick(4);
  la('31/12 đã đủ: giữ ngày cũ', k.S.ngayChon, '2027-01-05');
  la('câu báo', k.S.toast.chu, 'Ngày này đã đủ số lượng nhận hoặc chưa mở nhận đặt trước. Quý khách vui lòng chọn ngày khác còn sáng trên lịch.');
  la('31/12 mờ trên lịch giỏ', k.ngayRail.value.find(d => d.i === 4).off, true);
  la('lịch giỏ dừng ở 31/01', k.ngayRail.value.length, 36);
});

await ca('4. Giỏ đặt 3 cái: 02/01 chỉ còn 2 thì khoá, 03/01 còn 5 thì mở', async () => {
  const k = await moi(mo());
  them(k); k.S.CART[0].qty = 3;
  la('02/01', k.ngayRail.value.find(d => d.i === 6).off, true);
  la('03/01', k.ngayRail.value.find(d => d.i === 7).off, false);
});

await ca('5. Bánh hết phiếu ngày mai và hết BTP sẵn, chỉ còn ngày xa: tab vẫn có bánh, thêm vào giỏ thì ngày nhận nhảy tới ngày xa còn nhận', async () => {
  const k = await moi(mo(xa({con: 5, con_mai: 0, con_xa: 0})));
  la('thêm vào giỏ', them(k), 'them');
  la('ngày nhận', k.S.ngayChon, '2027-01-01');
});

await ca('6. Ngày đang chọn vừa có khách khác đặt hết: số tồn mới về thì dời ngày và nhờ khách xác nhận lại', async () => {
  const ton = mo();
  const k = await moi(ton);
  them(k); k.pick(9);
  la('đã chọn 05/01', [k.S.ngayChon, k.S.daChonNgay], ['2027-01-05', true]);
  ton.dt = mo(xa({xa_ngay: {'2027-01-05': 0}})).dt;
  await k.napTon();
  dung('rời 05/01', k.S.ngayChon !== '2027-01-05');
  la('nhờ chọn lại', k.S.daChonNgay, false);
});

await ca('7. Mã không nhận xa (không có xa_ngay): ngày xa khoá dù bánh khác đang mở', async () => {
  const s = xa(); delete s.xa_ngay;
  const t = mo(s);
  t.dt.nhom.push({ten: 'Kankin', sizes: [xa({cm: 16, ma: 'BAWC00124', xa_ngay: {}})]});
  const k = await moi(t);
  them(k);
  la('05/01 khoá', k.ngayRail.value.find(d => d.i === 9).off, true);
  la('ngày mai mở', k.ngayRail.value.find(d => d.i === 1).off, false);
});

console.log('\n' + dat + ' dat, ' + hong + ' hong');
process.exit(hong ? 1 : 0);
