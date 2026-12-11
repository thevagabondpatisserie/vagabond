/* v788 (kiểm thử Sales 11/12/2026, BL-15): link form Sales gửi có Panettone (hàng mùa vụ) và món
   không bán qua trang đặt bánh. Trước bản này: Panettone và món lạ bị bỏ im lặng, khách thấy giỏ trống.
   Chạy THẬT kho trang đặt bánh với Vue thật, mạng giả, dữ liệu GIẢ.
   Chạy: node vagabond/khung/kiem_thu/hanh_vi/form_mon_788.mjs */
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

const MA = 'G'.repeat(43);
const MUA = {co: 1, mon: [{ma: 'MUA-PAN-250', ten: 'Panettone Thử 250g', gia: 320000, con: 5, het: 0}],
  nhom: [{khoa: 'pan-thu', ten: 'Panettone Thử', loai: 'panettone', anh: '', sizes: [{ma: 'MUA-PAN-250', nhan: '250g', ten: 'Panettone Thử 250g', gia: 320000, con: 5, het: 0}]}]};
function moiTruong(mang = {}) {
  const mt = {t, tMon, bayGio: () => new Date('2026-12-11T08:00:00'), hen: () => 0, huyHen: () => {},
    doc: async p => (mang[p] ? mang[p]() : {}), ghi: async (p, th) => (mang[p] ? mang[p](th) : {ok: true}),
    luuTru: null, suKien: () => {}, nd: {nhan: {}}};
  return mt;
}
const MO = k => ({ok: 1, tieu_de: 'Đặt bánh cùng tiệm', loi_dan: '', an: [], ten: 'Khách Giả', sdt: '0900000111', het_han: '2026-12-12 08:00:00',
  mon: [{id: k.S.CAKES.find(c => c.sizes.length).sizes[0].id, qty: 1, ten: 'Bánh có trên web'},
    {id: 'MUA-PAN-250', qty: 2, ten: 'Panettone Thử 250g'}, {id: 'MINI-QUAY', qty: 1, ten: 'Croissant Mini Thử'}], dia_chi: []});

await ca('bảng mùa đã có lúc mở form: Panettone vào giỏ như tab In season; món không bán qua web báo tên cho khách', async () => {
  let k;
  k = taoKho(moiTruong({'vagabond.form_khach.mo_form': () => MO(k)}));
  k.S.MUA = MUA; k.S.muaDaTai = true;
  await k.napForm(MA);
  dung('Panettone trong giỏ, đủ số', k.S.CART.some(o => o.id === 'MUA-PAN-250' && o.qty === 2 && o.mua === 1));
  la('chưa tải xong danh mục: chưa báo', k.formThieu.value, []);
  k.apTonMoi({}); await nextTick();
  la('báo đúng món thiếu, có tên', k.formThieu.value.map(o => o.ten), ['Croissant Mini Thử']);
  la('món thiếu không còn chờ', [k.S.gioCho.banh.length, k.S.gioCho.mua.length], [0, 0]);
});

await ca('bảng mùa về SAU khi mở form: Panettone chờ rồi vào giỏ, không báo nhầm lúc đang chờ', async () => {
  let k;
  k = taoKho(moiTruong({'vagabond.form_khach.mo_form': () => MO(k), 'vagabond.mua_vu.hang_theo_mua': () => MUA}));
  await k.napForm(MA);
  k.apTonMoi({}); await nextTick();
  la('đang chờ bảng mùa: Panettone chưa bị báo thiếu', k.formThieu.value.map(o => o.id), []);
  await k.napMua(); await nextTick();
  dung('Panettone vào giỏ', k.S.CART.some(o => o.id === 'MUA-PAN-250' && o.qty === 2));
  la('sau cùng chỉ còn món không bán qua web', k.formThieu.value.map(o => o.id), ['MINI-QUAY']);
});

await ca('form chỉ có bánh trên web: không báo thiếu', async () => {
  let k;
  k = taoKho(moiTruong({'vagabond.form_khach.mo_form': () => Object.assign(MO(k), {mon: MO(k).mon.slice(0, 1)})}));
  k.S.muaDaTai = true;
  await k.napForm(MA); k.apTonMoi({}); await nextTick();
  la('không thiếu', k.formThieu.value, []);
  la('một dòng', k.S.CART.length, 1);
});

await ca('Codex #735: khách tự bỏ món đã vào giỏ thì không bị báo là món chưa đặt được', async () => {
  let k;
  k = taoKho(moiTruong({'vagabond.form_khach.mo_form': () => MO(k)}));
  k.S.MUA = MUA; k.S.muaDaTai = true;
  await k.napForm(MA); k.apTonMoi({}); await nextTick();
  la('ban đầu chỉ thiếu món không bán qua web', k.formThieu.value.map(o => o.id), ['MINI-QUAY']);
  k.cartRemove(k.S.CART.findIndex(o => o.id === 'MUA-PAN-250')); await nextTick();
  la('bỏ Panettone: vẫn chỉ báo món không bán qua web', k.formThieu.value.map(o => o.id), ['MINI-QUAY']);
  k.cartRemove(0); await nextTick();
  la('bỏ hết: vẫn chỉ báo món không bán qua web', k.formThieu.value.map(o => o.id), ['MINI-QUAY']);
});

const MUA_IT = JSON.parse(JSON.stringify(MUA));
MUA_IT.mon[0].con = 2; MUA_IT.nhom[0].sizes[0].con = 2;
const MO5 = k => Object.assign(MO(k), {mon: MO(k).mon.map(o => (o.id === 'MUA-PAN-250' ? Object.assign({}, o, {qty: 5}) : o))});

await ca('Codex #735 vòng 3: bánh mùa còn ít hơn form (bảng mùa đã có): giỏ giữ số còn và báo rõ cho khách', async () => {
  let k;
  k = taoKho(moiTruong({'vagabond.form_khach.mo_form': () => MO5(k)}));
  k.S.MUA = MUA_IT; k.S.muaDaTai = true;
  await k.napForm(MA); k.apTonMoi({}); await nextTick();
  la('giỏ giữ theo số còn', k.S.CART.find(o => o.id === 'MUA-PAN-250').qty, 2);
  la('báo món, số còn, số form chọn', k.formGiam.value.map(o => [o.ten, o.con, o.muon]), [['Panettone Thử 250g', 2, 5]]);
  la('không lẫn vào món chưa đặt được', k.formThieu.value.map(o => o.id), ['MINI-QUAY']);
});

await ca('Codex #735 vòng 3: bảng mùa về SAU khi mở form, còn ít hơn form: cũng báo rõ', async () => {
  let k;
  k = taoKho(moiTruong({'vagabond.form_khach.mo_form': () => MO5(k), 'vagabond.mua_vu.hang_theo_mua': () => MUA_IT}));
  await k.napForm(MA); k.apTonMoi({}); await nextTick();
  la('đang chờ bảng mùa: chưa báo', k.formGiam.value, []);
  await k.napMua(); await nextTick();
  la('giỏ giữ theo số còn', k.S.CART.find(o => o.id === 'MUA-PAN-250').qty, 2);
  la('báo món, số còn, số form chọn', k.formGiam.value.map(o => [o.ten, o.con, o.muon]), [['Panettone Thử 250g', 2, 5]]);
});

await ca('Codex #735 vòng 3: còn đủ số thì không báo; giỏ thường (không form) giảm số không báo', async () => {
  let k;
  k = taoKho(moiTruong({'vagabond.form_khach.mo_form': () => MO(k)}));
  k.S.MUA = MUA_IT; k.S.muaDaTai = true;
  await k.napForm(MA); k.apTonMoi({}); await nextTick();
  la('form 2, còn 2: không báo', k.formGiam.value, []);
  const k2 = taoKho(moiTruong({'vagabond.mua_vu.hang_theo_mua': () => MUA_IT}));
  k2.S.gioCho.mua.push({id: 'MUA-PAN-250', qty: 5, cm: 0, adds: []});
  await k2.napMua(); await nextTick();
  la('không có form: không báo', k2.formGiam.value, []);
});

console.log('form_mon_788: ' + dat + ' đạt, ' + hong + ' hỏng');
if (hong) { console.log(loi.join('\n')); process.exit(1); }
