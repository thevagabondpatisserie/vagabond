/* Ca kiểm HÀNH VI v722: thanh "Đang xem" và bảng chọn mục của trang đặt bánh
   (anh Việt duyệt bản Figma E2 05/12/2026), thay Vành nghiêng v658.

   Chạy THẬT các hàm thuần của web_vue/banh/menu-muc.js (thứ tự, nhóm, số thứ tự,
   đường của mục) và MOUNT THẬT thành phần MenuMuc bằng Vue thật qua bộ dựng cây
   tối giản (createRenderer, nút là đối tượng JS) như chan_trang_630.mjs: bấm thanh
   mở bảng, bấm mục đổi mục và đóng bảng, nút Đóng, nút Zalo. Bố cục 390 px và
   phím Esc, vòng báo chọn nút Khách sỉ đo trên Chromium thật ở
   cong_cu/kiem_web_vue_dom.cjs F46.

   Chạy: node vagabond/khung/kiem_thu/hanh_vi/menu_muc_722.mjs */
import {readFileSync} from 'node:fs';
import {createRenderer, h, nextTick} from '../../../public/web_vue/lib/vue.esm-browser.prod.js';
import {ND, TAGLINE, TAGLINE_DONG, ZALO_GOC, zaloTiem, linkZaloOa} from '../../../public/web_vue/kho/chu.js';
import {THU_TU_MUC, NHOM_TRAI_NGHIEM, DUONG_MUC, duongMuc, xepMuc, chiaNhom, soDangXem, nhomCua, MenuMuc} from '../../../public/web_vue/banh/menu-muc.js';

let dat = 0, hong = 0;
const dung = (ten, ok) => { if (!ok) throw new Error(ten); };
const la = (ten, a, b) => { const x = JSON.stringify(a), y = JSON.stringify(b); if (x !== y) throw new Error(ten + ': được ' + x + ' mong ' + y); };
async function ca(ten, fn) { try { await fn(); dat++; console.log('  DAT  ' + ten); } catch (e) { hong++; console.log('  HONG ' + ten + ' -> ' + e.message); } }

/* ---------- bộ dựng cây của Vue, nút là đối tượng thường ---------- */
const nut = the => ({the, props: {}, con: [], cha: null});
const {createApp} = createRenderer({
  createElement: the => nut(the),
  createText: chu => ({chu, cha: null}),
  createComment: chu => ({ghiChu: chu, cha: null}),
  setText: (n, chu) => { n.chu = chu; },
  setElementText: (n, chu) => { n.con = chu ? [{chu, cha: n}] : []; },
  insert: (con, cha, moc) => {
    if (con.cha) con.cha.con.splice(con.cha.con.indexOf(con), 1);
    const i = moc ? cha.con.indexOf(moc) : -1;
    if (i >= 0) cha.con.splice(i, 0, con); else cha.con.push(con);
    con.cha = cha;
  },
  remove: con => { if (con.cha) { con.cha.con.splice(con.cha.con.indexOf(con), 1); con.cha = null; } },
  parentNode: n => n.cha,
  nextSibling: n => (n.cha ? n.cha.con[n.cha.con.indexOf(n) + 1] || null : null),
  patchProp: (n, k, cu, moi) => { if (moi == null) delete n.props[k]; else n.props[k] = moi; },
  setScopeId: () => {}, insertStaticContent: () => { throw new Error('không dùng'); }
});
const chu = n => (n == null ? '' : n.chu != null ? n.chu : (n.con || []).map(chu).join(''));
function tim(n, dk, ra = []) { if (!n || !n.con) return ra; if (n.the && dk(n)) ra.push(n); n.con.forEach(x => tim(x, dk, ra)); return ra; }
const lop = c => n => String(n.props.class || '').split(' ').includes(c);
const mot = (goc, dk, ten) => { const ds = tim(goc, dk); la('đúng một ' + ten, ds.length, 1); return ds[0]; };

/* Đúng danh sách app.js dựng (mucVanh) khi mọi mục đều hiện. */
const DU = [
  {tab: 'season', nhan: 'Đặt bánh của mùa'}, {tab: 'store', nhan: 'Giao bánh tại The Vagabond'}, {tab: 'uu_dai', nhan: 'Ưu đãi'},
  {tab: 'tiec', nhan: 'Vé sự kiện'}, {tab: 'dac_biet', nhan: 'Đặc biệt tuần này'}, {tab: 'tuyen_dung', nhan: 'Tuyển dụng'},
  {tab: 'today', nhan: 'Bánh ổ hôm nay'}, {tab: 'order', nhan: 'Đặt bánh ổ trước'}, {tab: 'thiet_ke_rieng', nhan: 'Thiết kế riêng'},
];
const TAM = DU.filter(m => m.tab !== 'dac_biet');

const demTim = {so: 0};
async function gan(muc, dang) {
  const chon = [];
  const goc = nut('goc');
  const app = createApp({render: () => h(MenuMuc, {muc, dang, logo: '/logo.png', href: d => '/web' + d.slice(1), onChon: tab => chon.push(tab), onTim: () => { demTim.so++; }})});
  app.mount(goc);
  await nextTick();
  return {goc, chon, app};
}

console.log('Bo ca kiem HANH VI v722 (thanh Đang xem, bảng chọn mục, Zalo thay số điện thoại)');

await ca('thứ tự anh Việt duyệt 05/12: nhóm Giao hàng (mọi đường mua bánh, kể cả Giao bánh tại The Vagabond) rồi Trải nghiệm; mục lạ đứng cuối', () => {
  la('đủ mục', xepMuc(DU).map(m => m.tab), ['today', 'order', 'season', 'dac_biet', 'thiet_ke_rieng', 'store', 'tiec', 'uu_dai', 'tuyen_dung']);
  la('danh sách thứ tự', THU_TU_MUC, ['today', 'order', 'season', 'dac_biet', 'thiet_ke_rieng', 'store', 'tiec', 'uu_dai', 'tuyen_dung']);
  la('mục lạ đứng cuối, giữ thứ tự', xepMuc([{tab: 'x'}, {tab: 'today'}, {tab: 'y'}]).map(m => m.tab), ['today', 'x', 'y']);
  la('nhóm', THU_TU_MUC.map(nhomCua), ['giao_hang', 'giao_hang', 'giao_hang', 'giao_hang', 'giao_hang', 'giao_hang', 'trai_nghiem', 'trai_nghiem', 'trai_nghiem']);
  la('nhóm Trải nghiệm', NHOM_TRAI_NGHIEM, ['tiec', 'uu_dai', 'tuyen_dung']);
});

await ca('chia nhóm: số thứ tự liền 01..N theo mục đang hiện; mục tắt thì số dồn lại; nhóm rỗng không hiện', () => {
  const n = chiaNhom(TAM);
  la('hai nhóm', n.map(x => x.k), ['giao_hang', 'trai_nghiem']);
  la('Giao hàng', n[0].muc.map(m => m.so + ' ' + m.nhan), ['01 Bánh ổ hôm nay', '02 Đặt bánh ổ trước', '03 Đặt bánh của mùa', '04 Thiết kế riêng', '05 Giao bánh tại The Vagabond']);
  la('Trải nghiệm', n[1].muc.map(m => m.so + ' ' + m.nhan), ['06 Vé sự kiện', '07 Ưu đãi', '08 Tuyển dụng', '09 Blog']);
  /* v728: Blog là trang riêng cuối nhóm Trải nghiệm: link thật tới /blog, không phải màn của trang. */
  la('mục Blog', [n[1].muc[3].href, n[1].muc[3].ngoai], ['/blog', true]);
  /* Trang mở từ QR tại bàn: chỉ còn Giao bánh tại The Vagabond (app.js coQr), không hiện nhóm Trải nghiệm rỗng. */
  const qr = chiaNhom(DU.filter(m => m.tab === 'store'));
  la('QR tại bàn', qr.map(x => [x.k, x.muc.map(m => m.so)]), [['giao_hang', ['01']]]);
  la('rỗng', chiaNhom([]), []);
});

await ca('thanh Đang xem: "03 / 08" theo mục đang hiện; màn không phải mục (chi tiết bánh, giỏ) thì không ghi số', () => {
  la('mục mùa (8 màn và trang Blog)', soDangXem(TAM, 'season'), '03 / 09');
  la('đủ 9 mục và trang Blog', soDangXem(DU, 'tuyen_dung'), '09 / 10');
  la('QR tại bàn chỉ một mục: không thêm Blog', soDangXem(DU.filter(m => m.tab === 'store'), 'store'), '01 / 01');
  la('không phải mục', soDangXem(TAM, 'gio_hang'), '');
});

await ca('đường của mục: MỘT nguồn cho bảng chọn, hàm go() của trang (app.js không còn ghi tay đường mục)', () => {
  la('đủ mục có đường', THU_TU_MUC.filter(t => !DUONG_MUC[t]), []);
  la('đường', THU_TU_MUC.map(duongMuc), ['#/', '#/dat-truoc', '#/in-season', '#/dac-biet-tuan-nay', '#/thiet-ke-rieng', '#/in-store', '#/ve-su-kien', '#/uu-dai', '#/tuyen-dung']);
  la('mục lạ về trang chủ', duongMuc('x'), '#/');
  const app = readFileSync(new URL('../../../public/web_vue/banh/app.js', import.meta.url), 'utf8');
  const go = app.slice(app.indexOf('function go(tab)'), app.indexOf('S.trang = \'danh_muc\''));
  dung('go() dùng duongMuc', /nav\(duongMuc\(tab\)\)/.test(go));
  dung('go() không ghi tay đường', !/#\/(dat-truoc|in-season|in-store|uu-dai|tuyen-dung|ve-su-kien|dac-biet|thiet-ke-rieng)/.test(go));
});

await ca('bảng đóng: thanh ghi mục đang xem, các mục là liên kết đường thật nằm sẵn trong trang (cho máy tìm kiếm), bảng ẩn', async () => {
  const {goc} = await gan(TAM, 'season');
  const thanh = mot(goc, lop('mm-thanh'), 'thanh');
  la('thanh', [chu(mot(thanh, lop('mm-dang-nhan'), 'dòng nhỏ')), chu(mot(thanh, lop('mm-dang-ten'), 'tên mục')), chu(mot(goc, lop('mm-nut-mo'), 'nút'))],
    ['Đang xem · 03 / 09', 'Đặt bánh của mùa', 'Mục']);
  /* v980: ba nút đứng cạnh nhau, không lồng nút trong nút. */
  la('không lồng nút', tim(goc, n => n.the === 'button' && tim(n, x => x !== n && ['button', 'a'].includes(x.the)).length > 0).length, 0);
  la('thanh báo đang đóng', [thanh.props['aria-expanded'], thanh.props['aria-haspopup']], ['false', 'dialog']);
  const bang = mot(goc, lop('mm-bang'), 'bảng');
  dung('bảng ẩn', bang.props.hidden === true);
  const muc = tim(bang, lop('mm-muc'));
  la('liên kết đường thật', muc.map(a => a.props.href), ['/web/', '/web/dat-truoc', '/web/in-season', '/web/thiet-ke-rieng', '/web/in-store', '/web/ve-su-kien', '/web/uu-dai', '/web/tuyen-dung', '/blog']);
  la('mục đang xem', muc.filter(a => a.props['aria-current'] === 'page').map(a => a.props['data-tab']), ['season']);
  la('chỉ mục đang xem màu xanh', muc.filter(a => lop('on')(a)).map(a => a.props['data-tab']), ['season']);
  la('tên nhóm', tim(bang, lop('mm-nhom-ten')).map(chu), ['Giao hàng', 'Trải nghiệm', 'Dịch vụ', 'Liên hệ']);
});

await ca('bấm thanh mở bảng; bấm một mục: chặn tải lại trang, báo đúng mục cho trang, bảng đóng; nút Đóng đóng bảng không đổi mục', async () => {
  const {goc, chon} = await gan(TAM, 'season');
  mot(goc, lop('mm-thanh'), 'thanh').props.onClick({});
  await nextTick();
  dung('bảng mở', mot(goc, lop('mm-bang'), 'bảng').props.hidden === false);
  la('thanh báo đang mở', mot(goc, lop('mm-thanh'), 'thanh').props['aria-expanded'], 'true');
  let chan = 0;
  /* v980: nút Mục mở cùng bảng; kính lúp báo trang mở bảng Tìm món, không mở bảng chọn mục. */
  mot(goc, lop('mm-dong'), 'nút Đóng').props.onClick({}); await nextTick();
  mot(goc, lop('mm-tim'), 'kính lúp').props.onClick({}); await nextTick();
  la('kính lúp', [demTim.so, mot(goc, lop('mm-bang'), 'bảng').props.hidden], [1, true]);
  mot(goc, lop('mm-nut-mo'), 'nút Mục').props.onClick({}); await nextTick();
  dung('nút Mục mở bảng', mot(goc, lop('mm-bang'), 'bảng').props.hidden === false);
  tim(goc, n => n.props['data-tab'] === 'order')[0].props.onClick({preventDefault: () => { chan++; }});
  await nextTick();
  la('chọn Đặt bánh ổ trước', [chon, chan], [['order'], 1]);
  dung('bảng đóng sau khi chọn', mot(goc, lop('mm-bang'), 'bảng').props.hidden === true);
  mot(goc, lop('mm-thanh'), 'thanh').props.onClick({}); await nextTick();
  mot(goc, lop('mm-dong'), 'nút Đóng').props.onClick({}); await nextTick();
  dung('nút Đóng đóng bảng', mot(goc, lop('mm-bang'), 'bảng').props.hidden === true);
  la('Đóng không đổi mục', chon, ['order']);
  la('nút Đóng có tên đọc', mot(goc, lop('mm-dong'), 'nút Đóng').props['aria-label'], 'Đóng');
});

await ca('đầu bảng có tagline của tiệm (một nguồn chu.js); chân bảng: Đặt bàn, Khách sỉ, Thành viên và nút Zalo OA, không có số điện thoại', async () => {
  ND.lien_he = {dien_thoai: '0931 224 334', dien_thoai_so: '0931224334', zalo: 'https://zalo.me/0931224334'};
  const {goc} = await gan(TAM, 'today');
  la('tagline', TAGLINE, 'Nhà sáng tạo bánh ngọt tại Sài Gòn từ 2015');
  la('tagline ngắt theo cụm', TAGLINE_DONG.join(' '), TAGLINE);
  const tg = mot(goc, lop('mm-tagline'), 'tagline');
  la('tagline trên bảng', [tg.props['aria-label'], tim(tg, lop('mm-tagline-dong')).map(chu)], [TAGLINE, TAGLINE_DONG]);
  la('dịch vụ', tim(goc, lop('mm-lk')).map(a => [chu(a), a.props.href]), [['Đặt bàn', '/dat-ban'], ['Khách sỉ', '/banh-si'], ['Thành viên', '/thanh-vien']]);
  const z = mot(goc, lop('mm-zalo'), 'nút Zalo');
  la('Zalo: ô Liên hệ là link theo số thì mở OA', [z.props.href, z.props.target, chu(z)], [ZALO_GOC, '_blank', 'Zalo']);
  dung('không có số điện thoại hay tel:', !/0931|tel:/.test(JSON.stringify(tim(goc, () => true).map(n => n.props)) + chu(goc)));
  ND.lien_he = null;
});

await ca('Codex #660: tagline và chữ nút Zalo sửa được trong trình biên tập (nhãn tagline_tiem, nut_zalo); câu đã sửa là một khối, không ngắt theo câu mặc định', async () => {
  ND.nhan = {tagline_tiem: 'Câu tagline Marketing vừa sửa', nut_zalo: 'Nhắn Zalo'};
  const {goc} = await gan(TAM, 'today');
  const tg = mot(goc, lop('mm-tagline'), 'tagline');
  la('tagline theo nhãn đã sửa', [tg.props['aria-label'], tim(tg, lop('mm-tagline-dong')).map(chu)], ['Câu tagline Marketing vừa sửa', ['Câu tagline Marketing vừa sửa']]);
  la('chữ nút Zalo theo nhãn', chu(mot(goc, lop('mm-zalo'), 'nút Zalo')), 'Nhắn Zalo');
  ND.nhan = {};
  const g2 = (await gan(TAM, 'today')).goc;
  la('nhãn trống thì về câu mặc định, hai dòng theo cụm', tim(mot(g2, lop('mm-tagline'), 'tagline'), lop('mm-tagline-dong')).map(chu), TAGLINE_DONG);
});

await ca('link Zalo: chỉ nhận https không phải số; link OA riêng dùng đúng link; trống hoặc bẩn về OA gốc', () => {
  ND.lien_he = {zalo: 'https://zalo.me/oa-rieng'}; la('OA riêng', zaloTiem(), 'https://zalo.me/oa-rieng');
  for (const x of ['https://zalo.me/0931224334', 'https://zalo.me/+84931224334/', 'http://zalo.me/thevagabondsaigon', 'javascript:alert(1)', '', null]) {
    ND.lien_he = {zalo: x}; la('về OA gốc: ' + x, zaloTiem(), ZALO_GOC);
  }
  ND.lien_he = null; la('chưa tải liên hệ', zaloTiem(), ZALO_GOC);
  la('linkZaloOa giữ link OA', linkZaloOa('https://www.zalo.me/thevagabondsaigon'), 'https://www.zalo.me/thevagabondsaigon');
});

console.log(dat + ' ca dat, ' + hong + ' ca hong, tong ' + (dat + hong) + ' ca.');
process.exit(hong ? 1 : 0);
