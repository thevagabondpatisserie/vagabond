/* v980: thẻ chia sẻ theo màn đang mở (the-trang.js) và bảng Tìm món toàn trang (tim-mon.js).
   Chạy THẬT hàm của trang; kho giả tối giản, món giả. Thao tác bấm, bố cục 390 px đo trên
   Chromium ở cong_cu/kiem_web_vue_dom.cjs F98.
   Chạy: node vagabond/khung/kiem_thu/hanh_vi/chia_se_tim_mon_980.mjs */
import {t} from '../../../public/web_vue/kho/chu.js';
import {tienVN} from '../../../public/web_vue/kho/thuan.js';
import {theCuaMan, taoTheTrang, chiaSe, catChu} from '../../../public/web_vue/banh/the-trang.js';
import {canVeMuc, linkChiaSe, MAN_HOM_NAY} from '../../../public/web_vue/banh/duong-sach.js';
import {gomMon, locMon, goiYDau} from '../../../public/web_vue/banh/tim-mon.js';

let dat = 0, hong = 0;
const la = (ten, a, b) => { const x = JSON.stringify(a), y = JSON.stringify(b); if (x !== y) throw new Error(ten + ': được ' + x + ' mong ' + y); };
async function ca(ten, fn) { try { await fn(); dat++; console.log('  DAT  ' + ten); } catch (e) { hong++; console.log('  HONG ' + ten + ' -> ' + e.message); } }

/* Trang giả: chỉ các thẻ trong <head>. */
function trang(the) {
  const ds = [];
  const el = (loai, thuoc) => ({loai, thuoc: {...thuoc}, getAttribute(k) { return this.thuoc[k] ?? null; }, setAttribute(k, v) { this.thuoc[k] = v; }, remove() { ds.splice(ds.indexOf(this), 1); }});
  the.forEach(x => ds.push(el(...x)));
  return {title: 'Máy chủ in', ds, head: {appendChild: e => ds.push(e)}, createElement: l => el(l, {}),
    querySelector: s => { const m = s.match(/^(\w+)\[(\w+)="([^"]+)"\]$/); return ds.find(e => e.loai === m[1] && e.thuoc[m[2]] === m[3]) || null; }};
}
const HEAD = [['meta', {name: 'description', content: 'mô tả máy chủ'}], ['link', {rel: 'canonical', href: 'https://thevagabondpatisserie.com/mon/x'}],
  ['meta', {property: 'og:title', content: 'og máy chủ'}], ['meta', {property: 'og:description', content: 'd'}], ['meta', {property: 'og:url', content: 'https://thevagabondpatisserie.com/mon/x'}]];
const doc4 = d => [d.title, d.querySelector('link[rel="canonical"]').thuoc.href, d.querySelector('meta[property="og:url"]').thuoc.content, (d.querySelector('meta[property="og:image"]') || {thuoc: {}}).thuoc.content || ''];

await ca('thẻ theo màn: bánh, bánh mùa, ưu đãi, mục; giỏ hàng ra trang chủ; tên dài không quá 65', () => {
  const x = theCuaMan('/banh/thu', {loai: 'banh', ten: 'Bánh Thử', moTa: 'ngắn', gia: '1.000 đ', anh: '/files/a.jpg'}, t);
  la('bánh', [x.man, x.title, x.image, x.description], ['/banh/thu', 'Bánh Thử · The Vagabond Pâtisserie', '/files/a.jpg', 'Đặt bánh Thử tại The Vagabond Pâtisserie, 9 Trần Cao Vân, Sài Gòn, giá từ 1.000 đ. ngắn']);
  la('mùa', theCuaMan('/in-season/x', {loai: 'mua', ten: 'X', mua: 'Mùa thử', gia: '2 đ'}, t).title, 'Đặt X Mùa thử · The Vagabond Pâtisserie');
  la('mục', theCuaMan('/in-store', {loai: 'muc', ten: 'Giao bánh tại The Vagabond'}, t).title, 'Giao bánh tại The Vagabond · The Vagabond Pâtisserie');
  la('giỏ', theCuaMan('/gio-hang', null, t).man, '/');
  la('chưa có tên bánh thì không ghép tên rỗng', theCuaMan('/banh/thu', {loai: 'banh', ten: ''}, t).title.includes('Bánh  ·'), false);
  const dai = theCuaMan('/banh/d', {loai: 'banh', ten: 'rất dài '.repeat(20), moTa: 'chữ '.repeat(90)}, t);
  la('trần', [dai.title.length <= 65, dai.description.length <= 155], [true, true]);
  la('cắt ở từ', catChu('một hai ba bốn năm sáu bảy tám', 28), 'một hai ba bốn năm sáu bảy…');
});

await ca('gắn thẻ: đổi màn thì link chính thức theo màn, về màn máy chủ in thì trả nguyên thẻ (giữ /mon cho Google)', () => {
  const d = trang(HEAD), g = taoTheTrang({doc: d, manGoc: '/in-season/x', sach: true, origin: 'https://www.thevagabondpatisserie.com', pathname: '/in-season/x'});
  g.gan('/in-season/x', theCuaMan('/in-season/x', {loai: 'mua', ten: 'X'}, t));
  la('màn đầu không đụng', doc4(d), ['Máy chủ in', 'https://thevagabondpatisserie.com/mon/x', 'https://thevagabondpatisserie.com/mon/x', '']);
  g.gan('/banh/thu', theCuaMan('/banh/thu', {loai: 'banh', ten: 'Thử', anh: '/files/a.jpg'}, t));
  la('bánh', doc4(d), ['Bánh Thử · The Vagabond Pâtisserie', 'https://thevagabondpatisserie.com/banh/thu', 'https://thevagabondpatisserie.com/banh/thu', 'https://thevagabondpatisserie.com/files/a.jpg']);
  g.gan('/in-season/x', theCuaMan('/in-season/x', null, t));
  la('về màn đầu', doc4(d), ['Máy chủ in', 'https://thevagabondpatisserie.com/mon/x', 'https://thevagabondpatisserie.com/mon/x', '']);
  la('link không kèm mã bàn, mã form, mã quảng cáo', g.link('/banh/thu'), 'https://thevagabondpatisserie.com/banh/thu');
  la('tên miền thử', taoTheTrang({doc: trang(HEAD), manGoc: '/', sach: false, origin: 'https://thu.invalid', pathname: '/banh'}).link('/banh/thu'), 'https://thu.invalid/banh#/banh/thu');
});

await ca('nút Chia sẻ: có bảng chia sẻ thì mở; khách đóng bảng thì im lặng; máy không có thì chép link', async () => {
  const goi = [], x = {title: 'Thử', url: 'https://a.invalid/banh/thu'};
  const chep = {writeText: async v => { goi.push('chep ' + v); }};
  la('mở', await chiaSe(x, {share: async v => { goi.push(v.url); }, clipboard: chep}), 'mo');
  la('huỷ', await chiaSe(x, {share: async () => { throw Object.assign(new Error('x'), {name: 'AbortError'}); }, clipboard: chep}), 'huy');
  la('chép', await chiaSe(x, {clipboard: chep}), 'chep');
  la('hỏng', await chiaSe(x, {}), 'loi');
  la('đã gọi', goi, [x.url, 'chep ' + x.url]);
});

await ca('v1017 Bánh ổ hôm nay có link và thẻ riêng; trang chủ, giỏ vẫn ra trang chủ', () => {
  const x = theCuaMan(MAN_HOM_NAY, null, t);
  la('thẻ', [x.man, x.title], ['/banh-co-san-hom-nay', 'Bánh có sẵn hôm nay · The Vagabond Pâtisserie']);
  la('link', linkChiaSe(true, x.man, 'https://a.invalid', '/', ''), 'https://a.invalid/banh-co-san-hom-nay');
  la('trang chủ, giỏ', [theCuaMan('/', null, t).man, theCuaMan('/gio-hang', null, t).man], ['/', '/']);
});

await ca('v1017 mở thẳng link mục thì vào mục; trang chủ, giỏ, một bánh, mã bàn, form Sales, neo, tải lại thì không', () => {
  const co = ['/banh-co-san-hom-nay', '/dat-truoc', '/in-season', '/in-store', '/thiet-ke-rieng', '/ve-su-kien', '/uu-dai', '/tuyen-dung', '/uu-dai/km-1'];
  la('vào mục', co.filter(m => !canVeMuc(true, m, '', '?utm_source=zalo', 'navigate')), []);
  la('không', ['/', '/gio-hang', '/banh/x', '/in-season/x'].filter(m => canVeMuc(true, m, '', '', 'navigate')), []);
  la('riêng', [canVeMuc(true, '/in-store', '', '?diem=A&ban=1', 'navigate'), canVeMuc(true, '/dat-truoc', '', '?f=abc', 'navigate'), canVeMuc(true, '/dat-truoc', '#x', '', 'navigate'),
    canVeMuc(true, '/dat-truoc', '', '', 'reload'), canVeMuc(true, '/dat-truoc', '', '', 'back_forward'), canVeMuc(false, '/dat-truoc', '', '', 'navigate')], Array(6).fill(false));
});

/* ---------- Tìm món ---------- */
const B = (k, id, desc, p = 100000) => ({k, desc, layers: [['Tầng ' + k, '']], img: '/files/b.jpg', sizes: [{id, p, cm: 16}]});
const cherry = B('Anh Đào', 'T1', 'kem cherry'), tra = B('Cheesecake', 'T2', 'vị trà sen');
const QUAY = [
  {ma: 'Q1', ten: 'Tiệm Một', mon: [{ma: 'M1', ten: 'Sừng bò cherry', gia: 50000, con: 4, giao: 1}, {ma: 'M2', ten: 'Cherry chưa giao', gia: 1, con: 4}], do_uong: [{ma: 'N1', ten: 'Trà lài', gia: 60000, giao: 1}]},
  {ma: 'Q2', ten: 'Tiệm Hai', mon: [{ma: 'M1', ten: 'Sừng bò cherry', gia: 50000, con: 9, giao: 1}, {ma: 'M3', ten: 'Bánh cherry riêng', gia: 70000, con: 2, giao: 1}], do_uong: []}];
const kho = (them = {}) => ({S: {STORE: {quay: QUAY}, quayChon: '', CAKES: [cherry, tra]}, T: {tienVN, slug: k => k.toLowerCase().replace(/ /g, '-')}, goiBan: {G: {ban: null}},
  banhHomNay: {value: [cherry]}, banhDatTruoc: {value: [cherry, tra]}, dotDbt: {value: null}, lucDbt: () => '',
  nhomMua: {value: [{khoa: 'mua-1', ten: 'Bánh mùa cherry', gia_tu: 9000, het: 1, anh: '', sizes: [{ma: 'S1', ten: 's'}]}]},
  theBanh: (c, d) => ({ten: c.k, gia: d === 'today' ? 'hn' : 'từ'}), ...them});
const MUC = ['store', 'season', 'today', 'order', 'uu_dai'].map(tab => ({tab, nhan: 'Mục ' + tab}));
const gon = n => n.map(x => [x.tab, x.mon.map(m => m.ten + '|' + m.chip + (m.phu ? '|' + m.phu : ''))]);

await ca('tìm trên mọi mục: không dấu, tìm cả mô tả, món khớp tên lên trước, món quản lý chưa tick Giao không lọt, món ở cửa hàng khác ghi tên cửa hàng', () => {
  const nhom = gomMon(kho(), MUC), r = locMon(nhom, 'CHERRY');
  la('cherry', gon(r.nhom), [['season', ['Bánh mùa cherry|Tạm hết']], ['store', ['Sừng bò cherry|Còn 4', 'Bánh cherry riêng|Còn 2|Tiệm Hai']], ['today', ['Anh Đào|Có hôm nay']], ['order', ['Anh Đào|Đặt trước']]]);
  la('đếm món không trùng tên', r.so, 4);
  la('không dấu, tên trước mô tả', gon(locMon(nhom, 'tra').nhom).map(x => x[0]), ['store', 'order']);
  la('không khớp', locMon(nhom, 'khongco'), {nhom: [], so: 0});
  la('gợi ý lúc chưa gõ là mục đầu', gon(goiYDau(nhom)), [['today', ['Anh Đào|Có hôm nay']]]);
  la('chỗ mở', [nhom.find(n => n.tab === 'store').mon[2].di, nhom[0].mon[0].di], [{duong: '#/in-store', quay: 'Q2', ma: 'M3'}, {duong: '#/banh/anh-đào'}]);
});

await ca('mở từ QR tại bàn: chỉ món của đúng quầy đó; cửa hàng khách đang chọn đứng trước', () => {
  const k = kho({goiBan: {G: {ban: {ok: 1, diem: 'Q2'}}}});
  la('QR', gomMon(k, [{tab: 'store', nhan: 'Quầy'}]).map(n => n.mon.map(m => m.di.quay)), [['Q2', 'Q2']]);
  const k2 = kho(); k2.S.quayChon = 'Q2';
  la('đang chọn Q2', gomMon(k2, [{tab: 'store', nhan: 'Quầy'}])[0].mon.map(m => m.ten + '|' + m.phu), ['Sừng bò cherry|', 'Bánh cherry riêng|', 'Trà lài|Tiệm Một']);
  la('dữ liệu chưa về', gomMon({...kho({banhHomNay: {value: []}, banhDatTruoc: {value: []}, nhomMua: {value: []}}), S: {STORE: null, CAKES: []}}, MUC), []);
});

console.log(dat + ' ca dat, ' + hong + ' ca hong');
process.exit(hong ? 1 : 0);
