/* v638: khách gọi món tại bàn qua QR, trang khách Vue (anh Việt duyệt 04/11/2026).

   MOUNT THẬT bằng Vue thật của repo qua bộ dựng cây tối giản (như
   thanh_toan_web_638.mjs): cắt ĐÚNG khối <main id="store"> của khuôn MAU, kho
   là kho thật (taoKho, kho-goi-ban), phần tab Tại quầy tính bằng đúng
   dungQuayHien mà app.js dùng, thành phần GoiTaiBan thật. Mạng giả. Khách bấm
   đúng chuỗi: mở link, bấm +, chọn đá đường, mở giỏ, gõ ghi chú, tên, mã giới
   thiệu, rời ô, bấm Gọi món; đọc đúng thân gửi máy chủ, rồi trạng thái đơn.
   Hai khối nội dung marketing (khoi-noi-dung, tieu-de-muc) thay bằng khối rỗng:
   chúng không dính gì tới gọi món.

   Chạy: node vagabond/khung/kiem_thu/hanh_vi/goi_mon_ban_638.mjs */
import {createRenderer, nextTick, computed} from '../../../public/web_vue/lib/vue.esm-browser.prod.js';
import {MAU} from '../../../public/web_vue/banh/mau.js';
import {taoKho} from '../../../public/web_vue/banh/kho-banh.js';
import {dungQuayHien, tenQuayHaiDong} from '../../../public/web_vue/banh/kho-goi-ban.js';
import {GoiTaiBan, GoiTaiBanNoi} from '../../../public/web_vue/banh/goi-tai-ban.js';
import {gomSize, gomNhiet, nhietCua, cacNhiet, khoiO2O, tachSize, khopTim, chipNhom, LY_DO_GOI, LY_DO_CAN_NGUOI} from '../../../public/web_vue/banh/kho-goi-ban.js';
import {ManO2o} from '../../../public/web_vue/banh/o2o.js';
import {AnhMon} from '../../../public/web_vue/banh/thanh-phan.js';
import {t, boSo, tMon} from '../../../public/web_vue/kho/chu.js';
import * as T from '../../../public/web_vue/kho/thuan.js';

let dat = 0, hong = 0;
const loi = [];
async function ca(ten, ham) {
  try { await ham(); dat++; console.log('  DAT   ' + ten); } catch (e) { hong++; loi.push(ten + '\n      ' + (e && e.stack ? e.stack.split('\n').slice(0, 3).join('\n      ') : e)); }
}
function la(ten, co, can) { const a = JSON.stringify(co), b = JSON.stringify(can); if (a !== b) throw new Error(ten + ': được ' + a + ', cần ' + b); }
function dung(ten, x) { if (!x) throw new Error(ten); }

const nut = the => ({the, props: {}, con: [], cha: null, nghe: {}, value: '',
  addEventListener(ev, f) { (this.nghe[ev] = this.nghe[ev] || []).push(f); },
  removeEventListener(ev, f) { this.nghe[ev] = (this.nghe[ev] || []).filter(x => x !== f); }});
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
const theoId = (goc, i) => tim(goc, n => n.props.id === i)[0];
const cho = async () => { for (let i = 0; i < 5; i++) { await nextTick(); await new Promise(r => setTimeout(r, 0)); } };
function goVa(n, gt) { go(n, gt); if (n.props.onInput) n.props.onInput({target: n}); }
function go(n, gt) { n.value = gt; (n.nghe.input || []).forEach(f => f({target: n})); }
const bam = async n => { dung('có nút để bấm', n); n.props.onClick(); await cho(); };

/* v-model của Vue hỏi document.activeElement lúc cập nhật ô; trình duyệt nào
   cũng có, node thì không. Chỉ cấp đúng ô đó, không dựng DOM giả. */
globalThis.document = globalThis.document || {activeElement: null, documentElement: {lang: 'vi'}};

/* v639: phần nổi (thanh giỏ, bảng chọn, giỏ, chuông) nằm NGOÀI main để không bị
   dải tab đè; cắt cả hai khối của khuôn thật. */
const KHOI = MAU.match(/<main id="store"[\s\S]*?<\/main>/)[0] + MAU.match(/<goi-tai-ban-noi[^>]*>/)[0];
dung('cắt được khối Tại quầy', KHOI.includes('storeBody') && KHOI.includes('<goi-tai-ban ') && KHOI.includes('<goi-tai-ban-noi'));
const Rong = {template: '<span></span>', props: ['viTri', 'dong']};

const K = 'c14c0648854b57a1';
const STORE = {ngay: '2026-11-04', cap_nhat: '2026-11-04 10:00', quay: [
  {ma: 'TCV', ten: 'The Vagabond District 1', ten_ngan: 'District 1', dia_chi: '9 Trần Cao Vân',
    mon: [{ma: 'BAWC00115', ten: 'Mousse Chanh Dây', gia: 95000, anh: '', con: 1, nhom: 'Bánh lạnh'}],
    do_uong: [
      {ma: 'NUTR00021', ten: 'Trà Hoa Lài', gia: 45000, anh: '', nhom: 'Đồ uống',
        tc: [{nhom: 'Đá', lua_chon: ['Ít đá', 'Không đá']}, {nhom: 'Đường', lua_chon: ['50% đường']}]},
      {ma: 'NUIC00002', ten: 'Kem Vani', gia: 30000, anh: '', nhom: 'Đồ uống', tc: []}]},
  {ma: 'NVHTN', ten: 'Nhà Văn Hóa Thanh Niên', ten_ngan: 'NVHTN', dia_chi: '21 Phạm Ngọc Thạch', mon: [], do_uong: []}]};

function moiTruong({tim: timKiem = '?diem=TCV&ban=5&k=' + K, mo = {ok: 1, diem: 'TCV', ten: 'District 1', ban: 5, mo_cua: 1, gio: '7:00 - 22:00'},
  them = {}, goi = () => ({ok: 1, ma: 'TQ-261104-0001', token: 'a'.repeat(32)}), tt = () => ({ok: 1, trang_thai: 'Chờ nhận', mon: []})} = {}) {
  const vet = [], hen = [];
  const mang = {
    'vagabond.kiem_kho.con_tren_quay_web': () => JSON.parse(JSON.stringify(STORE)),
    'vagabond.goi_mon_ban.mo_ban': () => mo,
    'vagabond.goi_mon_ban.trang_thai': th => tt(th),
    'vagabond.gioi_thieu.kiem': th => (th.sdt === '0909123456' ? {ok: 1, ten: 'Chị Dễ'} : {ok: 0}),
    'vagabond.goi_mon_ban.goi': th => goi(th)
  };
  const mt = {
    t, tMon, bayGio: () => new Date('2026-11-04T10:00:00'),
    hen: (f, ms) => { hen.push({f, ms}); return hen.length; }, huyHen: () => {},
    doc: async (p, th) => { vet.push(['GET', p, th]); return mang[p] ? mang[p](th) : {}; },
    ghi: async (p, th) => { vet.push(['POST', p, th]); return mang[p] ? mang[p](th) : {ok: true}; },
    luuTru: null, suKien: () => {}, nd: {nhan: {}}, timKiem: () => timKiem,
    ngauNhien: n => Array.from({length: n}, () => Math.floor(Math.random() * 256)),
    ...them
  };
  const chayHen = async () => { await nextTick(); const ds = hen.splice(0); for (const x of ds) await x.f(); await cho(); };
  return {mt, vet, chayHen, mang};
}

async function moTrang(o = {}) {
  const m = moiTruong(o);
  const kho = taoKho(m.mt);
  await kho.napQuay();
  await kho.goiBan.kiemLink();
  const goc = nut('goc');
  createApp({
    template: '<div>' + KHOI + '</div>',
    components: {AnhMon, GoiTaiBan, GoiTaiBanNoi, ManO2o, KhoiNoiDung: Rong, TieuDeMuc: Rong},
    setup: () => {
      const quayHien = computed(() => dungQuayHien(kho.S, kho.goiBan.G, t));
      return {S: kho.S, kho, t, boSo, tMon, tab: computed(() => 'store'), quayHien, nhacQr: computed(() => kho.goiBan.G.daKiem && !!quayHien.value), tenQuayHaiDong,
        LOGO: '', laO2O: computed(() => !!(kho.goiBan.G.ban && kho.goiBan.G.ban.ok)),
        nhacQrHien: computed(() => kho.goiBan.G.daKiem && !!quayHien.value && !kho.goiBan.cheDo.value),
        tienTom: n => T.tienVN(n), mxh: (k, d) => d, zaloTiem: () => 'https://zalo.me/thevagabondsaigon'};
    }
  }).mount(goc);
  await cho();
  return {...m, kho, goc};
}
const nutThem = goc => tim(goc, n => n.props['data-them']);
/* 31/12/2026: một hàng nhóm món thay hai hàng (tầng lớn, chip nhỏ); chạm nhóm là cuộn tới mục. */
const nhom = goc => tim(theoId(goc, 'ooNhom'), n => n.the === 'button').map(chu);
/* Các mục đang bày: "tên mục: mã món, mã món". */
const mucBay = goc => tim(theoId(goc, 'storeLuoi'), n => n.props['data-muc']).map(m => m.props['aria-label'] + ': ' + tim(m, n => n.props['data-ma']).map(n => n.props['data-ma']).join(', '));

await ca('Link có k: chế độ gọi món của ĐÚNG quầy, nhãn "District 1 · Bàn 5", không còn chọn quầy khác, mỗi nhóm một mục, nút + trên từng món, nút Trợ giúp trên đầu trang', async () => {
  const {goc, kho} = await moTrang();
  la('chế độ', kho.goiBan.cheDo.value, 'goi');
  dung('nhãn bàn', chu(theoId(goc, 'gbDau')).includes('Bàn 5District 1'));
  la('không còn hàng chọn quầy', tim(goc, n => n.props.class === 'quay-gat').length, 0);
  la('một hàng nhóm món', nhom(goc), ['Bánh lạnh', 'Đồ uống']);
  la('mỗi nhóm một mục', mucBay(goc), ['Bánh lạnh: BAWC00115', 'Đồ uống: NUTR00021, NUIC00002']);
  la('nút + cho cả ba món', nutThem(goc).map(n => n.props['data-them']), ['BAWC00115', 'NUTR00021', 'NUIC00002']);
  dung('bánh có số còn, đồ uống không', chu(tim(goc, n => n.props['data-ma'] === 'BAWC00115')[0]).includes('Chỉ còn 1')
    && !chu(tim(goc, n => n.props['data-ma'] === 'NUTR00021')[0]).includes('Còn'));
  dung('đầu trang có nút Trợ giúp, bấm là mở bảng', chu(theoId(goc, 'gbChuongNut')) === 'Trợ giúp');
  await bam(theoId(goc, 'gbChuongNut'));
  dung('bảng chuông mở', String(theoId(goc, 'gbChuong').props.class).includes('open'));
});

await ca('Không có link, hay link sai khoá: tab giữ chế độ xem như hiện nay (chọn quầy, không nút +, không thanh giỏ)', async () => {
  for (const o of [{tim: ''}, {mo: {ok: 0}}, {tim: '?diem=TCV&ban=5&k=xyz'}]) {
    const {goc, kho, vet} = await moTrang(o);
    la('chế độ xem', kho.goiBan.cheDo.value, '');
    la('không nút +', nutThem(goc).length, 0);
    la('còn chọn quầy (thanh gạt v667)', tim(goc, n => n.props.class === 'quay-gat').length, 1);
    dung('không thanh giỏ gọi món', !theoId(goc, 'gbBar'));
    if (o.tim !== undefined) la('link thiếu, sai dạng thì không hỏi máy chủ', vet.filter(x => x[1] === 'vagabond.goi_mon_ban.mo_ban').length, 0);
  }
});

await ca('Ngoài giờ mở cửa: link đúng nhưng chỉ xem, nói rõ giờ, không nút +', async () => {
  const {goc, kho} = await moTrang({mo: {ok: 1, diem: 'TCV', ten: 'District 1', ban: 5, mo_cua: 0, gio: '7:00 - 22:00'}});
  la('chế độ', kho.goiBan.cheDo.value, 'dong');
  dung('câu ngoài giờ', chu(theoId(goc, 'gbNgoaiGio')).includes('ngoài giờ mở cửa (7:00 - 22:00)'));
  la('không nút +', nutThem(goc).length, 0);
});

await ca('Thêm món: bánh thêm thẳng và không quá số còn; đồ uống mở bảng chọn đá đường, chọn Ít đá rồi Thêm vào giỏ; thanh giỏ "2 món · 140.000 đ"', async () => {
  const {goc, kho} = await moTrang();
  const G = kho.goiBan.G;
  await bam(nutThem(goc).find(n => n.props['data-them'] === 'BAWC00115'));
  la('giỏ có bánh', G.gio.map(x => [x.ma, x.sl]), [['BAWC00115', 1]]);
  await bam(nutThem(goc).find(n => n.props['data-them'] === 'BAWC00115'));
  la('còn 1 thì không thêm cái thứ hai', G.gio.map(x => [x.ma, x.sl]), [['BAWC00115', 1]]);
  dung('báo khách', kho.S.toast.chu.includes('chỉ còn 1'));
  await bam(nutThem(goc).find(n => n.props['data-them'] === 'NUTR00021'));
  dung('bảng chọn mở', String(theoId(goc, 'gbChon').props.class).includes('open'));
  la('hai nhóm lựa chọn', tim(theoId(goc, 'gbChon'), n => n.the === 'h3').map(chu), ['Đá', 'Đường']);
  await bam(tim(goc, n => n.props['data-tc'] === 'Đá=Ít đá')[0]);
  dung('lựa chọn sáng', String(tim(goc, n => n.props['data-tc'] === 'Đá=Ít đá')[0].props.class).includes('on'));
  await bam(theoId(goc, 'gbThemLy'));
  dung('bảng chọn đóng', !String(theoId(goc, 'gbChon').props.class).includes('open'));
  la('giỏ', G.gio.map(x => [x.ma, x.sl, x.tc]), [['BAWC00115', 1, {}], ['NUTR00021', 1, {'Đá': 'Ít đá'}]]);
  dung('thanh giỏ hiện', String(theoId(goc, 'gbBar').props.class).includes('on'));
  la('thanh giỏ', chu(tim(theoId(goc, 'gbBar'), n => n.the === 'b')[0]), '2 món · 140.000 đ');
});

await ca('Giỏ và gọi món: ghi chú, tên, mã giới thiệu (rời ô hỏi gioi_thieu.kiem, hiện tên); Gọi món gửi đúng điểm, bàn, k, nonce, món không kèm giá; xong thì giỏ trống, đơn hiện Chờ quầy nhận rồi Đã nhận', async () => {
  let tt = {ok: 1, trang_thai: 'Chờ nhận', mon: [{ten: 'Trà Hoa Lài', sl: 2, tc: ['Ít đá']}]};
  const {goc, kho, vet, chayHen} = await moTrang({tt: () => tt});
  const G = kho.goiBan.G;
  await bam(nutThem(goc).find(n => n.props['data-them'] === 'NUTR00021'));
  await bam(tim(goc, n => n.props['data-tc'] === 'Đá=Ít đá')[0]);
  await bam(theoId(goc, 'gbThemLy'));
  await bam(theoId(goc, 'gbXemGio'));
  dung('giỏ mở', String(theoId(goc, 'gbGio').props.class).includes('open'));
  const dong = tim(theoId(goc, 'gbGio'), n => n.props['data-dong'] === 'NUTR00021')[0];
  dung('dòng ghi lựa chọn', chu(dong).includes('Ít đá'));
  await bam(tim(dong, n => n.the === 'button')[1]);
  la('nút + trong giỏ', G.gio[0].sl, 2);
  dung('v1370: giỏ dặn trả ngay trên điện thoại, không bảo ra quầy', chu(theoId(goc, 'gbCuoi')) === 'Nhân viên mang món ra bàn 5. Dùng xong, quý khách thanh toán trên điện thoại này.');
  dung('nút gọi có tổng', chu(theoId(goc, 'gbGoi')) === 'Gọi món · 90.000 đ');
  dung('không còn ô gõ ghi chú', !theoId(goc, 'gb-ghi'));
  const gc = c => tim(goc, n => n.props['data-gc'] === c)[0];
  await bam(gc('Mang ra cùng lúc')); await bam(gc('Xin nước lọc')); await bam(gc('Đồ uống ra trước'));
  la('hai ý trái nhau: ý sau thay ý trước', G.ghiChu.slice(), ['Xin nước lọc', 'Đồ uống ra trước']);
  await bam(gc('Mang đi cả đơn')); await bam(gc('Mang đi cả đơn'));
  dung('bấm lại thì bỏ', !String(gc('Mang đi cả đơn').props.class).includes('on'));
  go(theoId(goc, 'gb-ten'), 'Lan'); go(theoId(goc, 'gb-gt'), '0909 123 456');
  await cho();
  theoId(goc, 'gb-gt').props.onBlur(); await cho();
  la('hỏi giới thiệu bằng chữ số', vet.filter(x => x[1] === 'vagabond.gioi_thieu.kiem').map(x => x[2]), [{sdt: '0909123456'}]);
  la('hiện tên nhân viên', chu(theoId(goc, 'gbGtHint')), 'Nhân viên giới thiệu: Chị Dễ');
  await bam(theoId(goc, 'gbGoi'));
  const gui = vet.filter(x => x[1] === 'vagabond.goi_mon_ban.goi');
  la('gửi một lần', gui.length, 1);
  const th = gui[0][2];
  la('thân gửi', [th.diem, th.ban, th.k, th.ghi_chu, th.ten, th.sdt_gioi_thieu], ['TCV', 5, K, 'Xin nước lọc, Đồ uống ra trước', 'Lan', '0909123456']);
  dung('nonce 32 ký tự', /^[A-Za-z0-9_-]{32}$/.test(th.nonce));
  la('món gửi không kèm giá', JSON.parse(th.mon), [{ma: 'NUTR00021', sl: 2, tc: {'Đá': 'Ít đá'}}]);
  la('giỏ trống, giỏ đóng, ghi chú sạch cho lượt sau', [G.gio.length, G.moGio, G.ghiChu.length], [0, false, 0]);
  dung('đơn hiện Chờ quầy nhận', chu(theoId(goc, 'gbDon')).includes('Chờ quầy nhận'));
  dung('có nút Gọi thêm món', theoId(goc, 'gbGoiThem'));
  tt = {ok: 1, trang_thai: 'Đã nhận', nhan_luc: '10:02', mon: [{ten: 'Trà Hoa Lài', sl: 2, tc: ['Ít đá']}]};
  await chayHen();
  la('hỏi trạng thái bằng mã và khoá khách', vet.filter(x => x[1] === 'vagabond.goi_mon_ban.trang_thai').map(x => x[2]).slice(-1),
    [{ma: 'TQ-261104-0001', token: 'a'.repeat(32)}]);
  dung('đã nhận lúc ... đang pha chế (ngay trên dòng tóm tắt)', chu(theoId(goc, 'gbDon')).includes('Đã nhận lúc 10:02, đang pha chế'));
  dung('đơn đã nhận: chi tiết còn gập', !theoId(goc, 'gbDonChiTiet'));
  await bam(theoId(goc, 'gbDonXem'));
  dung('dòng món của đơn sau khi mở', chu(theoId(goc, 'gbDon')).includes('2 Trà Hoa Lài (Ít đá)'));
});

await ca('v1321: chip Ghi chú pha chế đi cùng tuỳ chọn của ly; ly nóng không hỏi mức đá; bấm + ở khối gợi ý thì mở bảng chọn, thêm xong mới tính là gợi ý đã mua', async () => {
  const {goc, kho, vet} = await moTrang();
  const gb = kho.goiBan, G = gb.G;
  const tc = [{nhom: 'Đá', lua_chon: ['Bình thường', '50% đá'], mac_dinh: 'Bình thường'}, {nhom: 'Đường', lua_chon: ['50% đường']},
    {nhom: 'Cà phê đậm nhạt', lua_chon: ['Ít cà phê', 'Nhiều cà phê'], gc: 1}, {nhom: 'Mang đi', lua_chon: ['Mang đi'], gc: 1}];
  const da = {ma: 'CFD', ten: 'Latte, Đá/Iced', size: '', gia: 70000, nhiet: 'da', tc}, nong = {ma: 'CFN', ten: 'Latte, Nóng/Hot', size: '', gia: 70000, nhiet: 'nong', tc};
  const m = {ma: 'CFD', ten: 'Latte', loai: 'nuoc', gia: 70000, tc, tp: [], bienThe: [da, nong]};
  la('mở bảng chọn, chưa thêm gì', [gb.themGoiYQuay({ma: 'CFN', m, bt: nong}), G.gio.length, G.gy.da.length], ['chon', 0, 0]);
  await cho();
  const h3 = () => tim(theoId(goc, 'gbChon'), n => n.the === 'h3').map(chu);
  la('đúng loại nóng của gợi ý, không hỏi mức đá', [G.chon.bt.ma, h3()], ['CFN', ['Đá hay nóng', 'Đường', 'Ghi chú pha chế']]);
  gb.chonBienThe(da); await cho();
  la('đổi sang đá thì hỏi mức đá', h3(), ['Đá hay nóng', 'Đá', 'Đường', 'Ghi chú pha chế']);
  const nutTc = k => tim(goc, n => n.props['data-tc'] === k)[0];
  for (const k of ['Đá=50% đá', 'Đường=50% đường', 'Cà phê đậm nhạt=Ít cà phê', 'Cà phê đậm nhạt=Nhiều cà phê', 'Mang đi=Mang đi']) await bam(nutTc(k));
  await bam(theoId(goc, 'gbThemLy'));
  la('chọn được cả đá, đường và ghi chú; Ít và Nhiều chỉ giữ một', G.gio.map(x => x.tc), [{'Đá': '50% đá', 'Đường': '50% đường', 'Cà phê đậm nhạt': 'Nhiều cà phê', 'Mang đi': 'Mang đi'}]);
  la('đánh dấu gợi ý', G.gy.da.slice(), ['CFN']);
});

await ca('Codex PR #542 vòng 1 (AGENTS.md 2b.17): khối đã gọi thu thành một dòng đếm số kèm trạng thái đơn mới nhất, nút Gọi thêm đứng trước chi tiết; đơn bị từ chối tự mở; dòng món hai món đầu rồi "và N nữa"', async () => {
  let lan = 0;
  const TT = {};
  const {goc, kho, chayHen} = await moTrang({
    goi: () => ({ok: 1, ma: 'TQ-' + (++lan), token: String(lan).repeat(32)}),
    tt: th => TT[th.ma] || {ok: 1, trang_thai: 'Chờ nhận', mon: []}});
  for (let i = 0; i < 3; i++) {
    await bam(nutThem(goc).find(n => n.props['data-them'] === 'NUIC00002'));
    await bam(theoId(goc, 'gbXemGio'));
    await bam(theoId(goc, 'gbGoi'));
  }
  la('ba đơn', kho.goiBan.G.don.length, 3);
  const don = theoId(goc, 'gbDon');
  dung('một dòng đếm số', chu(theoId(goc, 'gbDonXem')).includes('Đã gọi 3 đơn'));
  dung('kèm trạng thái đơn mới nhất', chu(theoId(goc, 'gbDonXem')).includes('Chờ quầy nhận'));
  dung('chưa có thẻ đơn nào khi gập', !theoId(goc, 'gbDonChiTiet') && tim(don, n => n.props && n.props['data-don']).length === 0);
  dung('nhãn mở là Xem chi tiết', chu(theoId(goc, 'gbDonXem')).includes('Xem chi tiết'));
  /* nút Gọi thêm nằm TRƯỚC chi tiết trong cây, cùng dòng tóm tắt */
  const tom = tim(don, n => n.props && n.props.class === 'gb-tom')[0];
  dung('Gọi thêm nằm trong dòng tóm tắt', tom && tim(tom, n => n.props && n.props.id === 'gbGoiThem').length === 1);
  await bam(theoId(goc, 'gbDonXem'));
  la('mở ra đủ ba thẻ, mới nhất trước', tim(theoId(goc, 'gbDonChiTiet'), n => n.props && n.props['data-don']).map(n => n.props['data-don']), ['TQ-3', 'TQ-2', 'TQ-1']);
  dung('nhãn đổi thành Thu gọn', chu(theoId(goc, 'gbDonXem')).includes('Thu gọn'));
  await bam(theoId(goc, 'gbDonXem'));
  dung('gập lại được', !theoId(goc, 'gbDonChiTiet'));
  /* đơn giữa bị từ chối: khách phải xử lý nên tự mở, dù đơn mới nhất vẫn chờ */
  TT['TQ-2'] = {ok: 1, trang_thai: 'Từ chối', ly_do: 'Hết Trà Hoa Lài', mon: []};
  TT['TQ-3'] = {ok: 1, trang_thai: 'Đã nhận', nhan_luc: '10:05', mon: [
    {ten: 'Trà Hoa Lài', sl: 2, tc: ['Ít đá']}, {ten: 'Cà Phê Sữa', sl: 1, tc: []}, {ten: 'Matcha Latte', sl: 1, tc: ['Ít ngọt']}, {ten: 'Bánh Mì', sl: 3, tc: []}]};
  await chayHen();
  dung('tự mở khi có đơn từ chối', !!theoId(goc, 'gbDonChiTiet'));
  dung('thẻ từ chối ghi lý do', chu(theoId(goc, 'gbDon')).includes('Quầy từ chối: Hết Trà Hoa Lài'));
  const the3 = tim(theoId(goc, 'gbDonChiTiet'), n => n.props && n.props['data-don'] === 'TQ-3')[0];
  la('dòng món: hai món đầu rồi và N nữa', chu(tim(the3, n => n.the === 'span')[0]), '2 Trà Hoa Lài (Ít đá), 1 Cà Phê Sữa và 2 nữa');
  dung('không nối cả bốn món', !chu(the3).includes('Matcha'));
});

await ca('Gọi thêm món: đơn mới là lần gửi mới (nonce khác); quầy bận hết hạn thì báo nhắn nhân viên; máy chủ chặn thì giữ giỏ và nói lý do', async () => {
  let lan = 0;
  const {goc, kho, vet, chayHen} = await moTrang({
    goi: () => (++lan === 3 ? {ok: 0, cau: 'Mousse Chanh Dây vừa hết trên tủ. Quý khách bỏ món này ra khỏi giỏ.'} : {ok: 1, ma: 'TQ-' + lan, token: String(lan).repeat(32)}),
    tt: th => ({ok: 1, trang_thai: th.ma === 'TQ-1' ? 'Hết hạn' : 'Chờ nhận', mon: []})});
  const G = kho.goiBan.G;
  for (let i = 0; i < 2; i++) {
    await bam(nutThem(goc).find(n => n.props['data-them'] === 'NUIC00002'));
    await bam(theoId(goc, 'gbXemGio'));
    await bam(theoId(goc, 'gbGoi'));
  }
  const nonce = vet.filter(x => x[1] === 'vagabond.goi_mon_ban.goi').map(x => x[2].nonce);
  dung('hai lần gửi hai nonce', nonce.length === 2 && nonce[0] !== nonce[1]);
  la('hai đơn', G.don.map(d => d.ma), ['TQ-1', 'TQ-2']);
  await chayHen();
  dung('đơn hết hạn: quầy đang bận', chu(theoId(goc, 'gbDon')).includes('Quầy đang bận, quý khách nhắn nhân viên gần nhất'));
  await bam(nutThem(goc).find(n => n.props['data-them'] === 'BAWC00115'));
  await bam(theoId(goc, 'gbXemGio'));
  await bam(theoId(goc, 'gbGoi'));
  dung('nói lý do', chu(theoId(goc, 'gbLoi')).includes('vừa hết trên tủ'));
  la('giữ giỏ để khách sửa', G.gio.map(x => x.ma), ['BAWC00115']);
});

await ca('Đồ uống không có bảng chọn (kem) thêm thẳng; lựa chọn lạ không lọt vào giỏ', async () => {
  const {goc, kho} = await moTrang();
  await bam(nutThem(goc).find(n => n.props['data-them'] === 'NUIC00002'));
  la('kem thêm thẳng', kho.goiBan.G.gio.map(x => [x.ma, x.tc]), [['NUIC00002', {}]]);
  kho.goiBan.them(STORE.quay[0].do_uong[0], {'Đá': 'Nhiều đá', 'Size': 'L'});
  la('lựa chọn lạ bị bỏ', kho.goiBan.G.gio[1].tc, {});
});

/* ====================== v639 vòng 2 (anh Việt duyệt mẫu 05/11/2026) ====================== */
const EMOJI = /[\u{1F300}-\u{1FAFF}\u{2600}-\u{27BF}]/u;
const STORE2 = {ngay: '2026-11-05', cap_nhat: '2026-11-05 10:00', quay: [
  {ma: 'TCV', ten: 'The Vagabond District 1', ten_ngan: 'District 1', dia_chi: '9 Trần Cao Vân',
    mon: [{ma: 'BAWC00115', ten: 'Mousse Chanh Dây', gia: 95000, anh: '', con: 3, nhom: 'Bánh lạnh', mo_ta: 'Chanh dây Đà Lạt'}],
    do_uong: [
      {ma: 'NUTR00031', ten: 'Trà Sữa Lài Kem Phô Mai, Size M, Đá/Iced', gia: 75000, anh: '/files/tsl.jpg', nhom: 'Đồ uống', nhom_goc: 'Trà', mo_ta: 'Trà lài ủ lạnh', khong_pha: 0,
        tc: [{nhom: 'Đá', lua_chon: ['Ít đá', 'Không đá']}]},
      {ma: 'NUTR00032', ten: 'Trà Sữa Lài Kem Phô Mai, Size L, Đá/Iced', gia: 85000, anh: '', nhom: 'Đồ uống', nhom_goc: 'Trà', mo_ta: '', khong_pha: 0,
        tc: [{nhom: 'Đá', lua_chon: ['Ít đá', 'Không đá']}]},
      {ma: 'NUCF00003', ten: 'Cà phê sữa', gia: 40000, anh: '', nhom: 'Đồ uống', nhom_goc: 'Cà phê', mo_ta: '', khong_pha: 0, tc: []},
      {ma: 'NUTR00040', ten: 'Kombucha Chill , Chai 300ml', gia: 100000, anh: '', nhom: 'Đồ uống', nhom_goc: 'Trà', mo_ta: '', khong_pha: 1, tc: []}],
    topping: [{ma: 'TPNC00001', ten: 'Trân châu ô long', gia: 10000}, {ma: 'TPNC00002', ten: 'Thay sữa yến mạch', gia: 20000}]},
  {ma: 'NVHTN', ten: 'Nhà Văn Hóa Thanh Niên', ten_ngan: 'NVHTN', dia_chi: '21 Phạm Ngọc Thạch', mon: [], do_uong: [], topping: []}]};

async function moTrang2(o = {}) {
  const m = moiTruong(o);
  m.mang['vagabond.kiem_kho.con_tren_quay_web'] = () => JSON.parse(JSON.stringify(o.store || STORE2));
  m.mang['vagabond.goi_mon_ban.goi_nhan_vien'] = th => (o.chuong ? o.chuong(th) : {ok: 1, ma: 'GNV-261105-0001', luc: '10:58'});
  const kho = taoKho(m.mt);
  await kho.napQuay();
  await kho.goiBan.kiemLink();
  const g = nut('goc');
  createApp({
    template: '<div>' + KHOI + '</div>',
    components: {AnhMon, GoiTaiBan, GoiTaiBanNoi, ManO2o, KhoiNoiDung: Rong, TieuDeMuc: Rong},
    setup: () => {
      const quayHien = computed(() => dungQuayHien(kho.S, kho.goiBan.G, t));
      return {S: kho.S, kho, t, boSo, tMon, tab: computed(() => 'store'), quayHien, nhacQr: computed(() => kho.goiBan.G.daKiem && !!quayHien.value), tenQuayHaiDong,
        LOGO: '', laO2O: computed(() => !!(kho.goiBan.G.ban && kho.goiBan.G.ban.ok)),
        nhacQrHien: computed(() => kho.goiBan.G.daKiem && !!quayHien.value && !kho.goiBan.cheDo.value),
        tienTom: n => T.tienVN(n), mxh: (k, d) => d, zaloTiem: () => 'https://zalo.me/thevagabondsaigon'};
    }
  }).mount(g);
  await cho();
  return {...m, kho, goc: g};
}

await ca('v639 phép thuần: tách size khỏi tên, gộp size cùng tên một dòng (M trước L, giá thấp nhất), tìm bỏ dấu, chip theo nhóm gốc', async () => {
  /* Ảnh anh Việt chụp 05/11: bảng nằm trong <main> (z-index riêng) bị dải tab đè. Phần nổi phải đứng sau mọi </main>. */
  dung('phần nổi (thanh giỏ, bảng chọn, giỏ, chuông) nằm ngoài mọi <main>', MAU.lastIndexOf('</main>') < MAU.indexOf('<goi-tai-ban-noi') && MAU.indexOf('<goi-tai-ban-noi') > 0);
  dung('phần trong dòng (món đã gọi) nằm trước danh sách món của tab Tại quầy', MAU.indexOf('<goi-tai-ban ') < MAU.indexOf('id="gbTim"'));
  la('tách size', tachSize('Hồng Trà Vải Thiều, Size L, Đá/Iced'), {goc: 'Hồng Trà Vải Thiều', size: 'L', nong: false});
  la('set trà nóng', tachSize('Trà Earl Grey, Set trà 2 người, Nóng/Hot'), {goc: 'Trà Earl Grey, Set trà 2 người', size: '', nong: true});
  la('không size', tachSize('Cà phê sữa'), {goc: 'Cà phê sữa', size: '', nong: false});
  const ds = gomSize([{ma: 'B', ten: 'Trà Lài, Size L, Đá/Iced', gia: 85000, anh: ''}, {ma: 'A', ten: 'Trà Lài, Size M, Đá/Iced', gia: 75000, anh: '/x.jpg', mo_ta: 'mô tả'},
    {ma: 'C', ten: 'Cà phê sữa', gia: 40000, anh: ''}, {ma: 'D', ten: 'Trà Lài, Size M, Nóng/Hot', gia: 70000, anh: ''}]);
  la('ba dòng: lạnh gộp, nóng riêng, cà phê riêng', ds.map(x => [x.ma, x.ten, x.gia, x.gop, x.bienThe.map(b => b.size + ':' + b.ma)]),
    [['A', 'Trà Lài', 75000, true, ['M:A', 'L:B']], ['C', 'Cà phê sữa', 40000, false, [':C']], ['D', 'Trà Lài, Size M, Nóng/Hot', 70000, false, ['M:D']]]);
  la('ảnh, mô tả lấy từ size có', [ds[0].anh, ds[0].mo_ta], ['/x.jpg', 'mô tả']);
  dung('tìm bỏ dấu, từng từ', khopTim('Trà Sữa Lài Kem Phô Mai', '', 'tra lai') && khopTim('Bánh Canelé', '', 'CANELE') && !khopTim('Cà phê sữa', '', 'trà'));
  dung('tìm trong mô tả', khopTim('Mousse', 'Chanh dây Đà Lạt', 'chanh day'));
  la('chip', chipNhom([{loai: 'banh'}], [{nhom_goc: 'Trà'}, {nhom_goc: 'Trà'}, {nhom_goc: 'Cacao'}, {nhom_goc: ''}], t).map(n => n.n + '=' + n.ten + '·' + n.so),
    ['=Tất cả·5', 'banh=Bánh trên tủ·1', 'nuoc:Trà=Trà·2', 'nuoc:Cacao=Cacao·1', 'nuoc=Đồ uống·1']);
});

await ca('v639 thực đơn: mỗi nhóm một mục (Bánh lạnh, Trà, Cà phê), size M và L gộp một thẻ ghi giá "từ", ô tìm lọc bỏ dấu và báo khi không khớp', async () => {
  const {goc, kho} = await moTrang2();
  la('mục theo nhóm, size gộp', mucBay(goc), ['Bánh lạnh: BAWC00115', 'Trà: NUTR00031, NUTR00040', 'Cà phê: NUCF00003']);
  const the = tim(goc, n => n.props['data-ma'] === 'NUTR00031')[0];
  dung('tên gộp không còn size, đá; giá thấp nhất kèm chữ từ', chu(the).includes('Trà Sữa Lài Kem Phô Mai') && !/Size|Iced/.test(chu(the)) && chu(the).includes('từ75.000 đ'));
  const ma = () => tim(goc, n => n.props['data-ma']).map(n => n.props['data-ma']);
  go(theoId(goc, 'gbTimO'), 'ca phe'); await cho();
  la('tìm bỏ dấu, chỉ một khối kết quả', mucBay(goc), ['Kết quả tìm: NUCF00003']);
  dung('đang tìm thì cất hàng nhóm', !theoId(goc, 'ooNhom'));
  go(theoId(goc, 'gbTimO'), 'chanh day'); await cho();
  la('tìm theo mô tả bánh', ma(), ['BAWC00115']);
  go(theoId(goc, 'gbTimO'), 'pizza'); await cho();
  dung('báo không khớp', chu(theoId(goc, 'gbTimRong')).includes('"pizza"') && !ma().length);
  kho.S.timQuay = ''; await cho();
  la('xoá chữ tìm', ma().length, 4);
});

await ca('v639 bảng chọn: size đổi giá, đá đường, topping có giá cộng vào, số lượng; giỏ ghi size và topping; Gọi món gửi mã topping; thanh giỏ tính đủ', async () => {
  const {goc, kho, vet} = await moTrang2();
  const G = kho.goiBan.G;
  await bam(nutThem(goc).find(n => n.props['data-them'] === 'NUTR00031'));
  dung('bảng chọn mở', String(theoId(goc, 'gbChon').props.class).includes('open'));
  la('hai size', tim(theoId(goc, 'gbSize'), n => n.props['data-size']).map(n => n.props['data-size']), ['NUTR00031', 'NUTR00032']);
  la('giá size M trước', chu(theoId(goc, 'gbGiaChon')), '75.000 đ');
  await bam(tim(goc, n => n.props['data-size'] === 'NUTR00032')[0]);
  la('chọn L', chu(theoId(goc, 'gbGiaChon')), '85.000 đ');
  await bam(tim(goc, n => n.props['data-tc'] === 'Đá=Ít đá')[0]);
  la('hai topping có giá', tim(theoId(goc, 'gbTopping'), n => n.props['data-tp']).map(n => chu(n)), ['Trân châu ô long+10.000 đ', 'Thay sữa yến mạch+20.000 đ']);
  await bam(tim(goc, n => n.props['data-tp'] === 'TPNC00001')[0]);
  la('topping cộng giá', chu(theoId(goc, 'gbGiaChon')), '95.000 đ');
  la('ô tích sáng', tim(goc, n => n.props['data-tp'] === 'TPNC00001')[0].props['aria-checked'], 'true');
  await bam(tim(goc, n => n.props['data-tp'] === 'TPNC00001')[0]);
  await bam(tim(goc, n => n.props['data-tp'] === 'TPNC00001')[0]);
  const qty = tim(theoId(goc, 'gbChon'), n => n.props.class === 'gb-step')[0];
  await bam(tim(qty, n => n.the === 'button')[1]);
  la('số lượng 2, nút ghi tổng', [chu(theoId(goc, 'gbSlChon')), chu(theoId(goc, 'gbThemLy'))], ['2', 'Thêm · 190.000 đ']);
  await bam(theoId(goc, 'gbThemLy'));
  la('giỏ: mã size L, tên có (L), đá, topping, 2 ly', G.gio.map(x => [x.ma, x.ten, x.sl, x.tc, x.tp.map(y => y.ma), x.gia]),
    [['NUTR00032', 'Trà Sữa Lài Kem Phô Mai, Đá (L)', 2, {'Đá': 'Ít đá'}, ['TPNC00001'], 85000]]);
  la('thanh giỏ', chu(tim(theoId(goc, 'gbBar'), n => n.the === 'b')[0]), '2 món · 190.000 đ');
  dung('thẻ món gộp hiện bộ đếm 2 ly', chu(tim(tim(goc, n => n.props['data-ma'] === 'NUTR00031')[0], n => n.the === 'b')[0]) === '2');
  await bam(nutThem(goc).find(n => n.props['data-them'] === 'NUCF00003'));
  dung('cà phê không đá đường nhưng có topping quầy: vẫn mở bảng', String(theoId(goc, 'gbChon').props.class).includes('open') && !theoId(goc, 'gbSize'));
  await bam(theoId(goc, 'gbThemLy'));
  await bam(nutThem(goc).find(n => n.props['data-them'] === 'NUTR00040'));
  dung('Kombucha chai: thêm thẳng, không hỏi gì', !String(theoId(goc, 'gbChon').props.class).includes('open'));
  la('giỏ ba dòng', G.gio.map(x => [x.ma, x.tp.length]), [['NUTR00032', 1], ['NUCF00003', 0], ['NUTR00040', 0]]);
  await bam(theoId(goc, 'gbXemGio'));
  const d = tim(theoId(goc, 'gbGio'), n => n.props['data-dong'] === 'NUTR00032')[0];
  dung('dòng giỏ ghi topping và thành tiền', chu(d).includes('Ít đá · + Trân châu ô long') && chu(d).includes('190.000 đ'));
  await bam(theoId(goc, 'gbGoi'));
  const th = vet.filter(x => x[1] === 'vagabond.goi_mon_ban.goi')[0][2];
  la('thân gửi có tp theo mã, dòng không topping không có khoá tp', JSON.parse(th.mon),
    [{ma: 'NUTR00032', sl: 2, tc: {'Đá': 'Ít đá'}, tp: ['TPNC00001']}, {ma: 'NUCF00003', sl: 1, tc: {}}, {ma: 'NUTR00040', sl: 1, tc: {}}]);
  la('bảng thuần: tối đa 5 topping', (() => { kho.goiBan.moBangChon(dungQuayHien(kho.S, G, t).mon.find(m => m.ma === 'NUTR00031')); ['a', 'b', 'c', 'd', 'e', 'f'].forEach(x => kho.goiBan.chonTp(x)); return Object.keys(G.chon.tp).length; })(), 5);
});

await ca('v639 chuông gọi nhân viên: chọn lý do một chạm, Việc khác có ô chữ, gửi đúng điểm bàn khoá nonce lý do; xong hiện giờ báo; Tính tiền trong giỏ mở bảng Thanh toán, không gọi ai; máy chủ chặn thì nói lý do; ngoài giờ không mở', async () => {
  const {goc, kho, vet} = await moTrang2();
  dung('mở chuông', kho.goiBan.moChuong(''));
  await cho();
  dung('bảng chuông mở', String(theoId(goc, 'gbChuong').props.class).includes('open'));
  la('bốn việc cần người, không còn Xin tính tiền', tim(theoId(goc, 'gbChuong'), n => n.props['data-lydo']).map(n => n.props['data-lydo']), LY_DO_CAN_NGUOI);
  la('việc máy làm được đứng trước', tim(theoId(goc, 'gbChuong'), n => n.props['data-tulam']).map(n => n.props['data-tulam']), ['tra', 'hd']);
  la('bốn việc cần người + Xin tính tiền = năm lý do máy chủ nhận', LY_DO_CAN_NGUOI.concat('Xin tính tiền').sort(), LY_DO_GOI.slice().sort());
  dung('chưa chọn thì nút Báo quầy khoá', theoId(goc, 'gbChuongGui').props.disabled === true);
  await bam(tim(goc, n => n.props['data-lydo'] === 'Việc khác')[0]);
  dung('Việc khác có ô chữ', theoId(goc, 'gb-chuong-chi-tiet'));
  go(theoId(goc, 'gb-chuong-chi-tiet'), 'xin thêm ghế em bé'); await cho();
  await bam(theoId(goc, 'gbChuongGui'));
  const gui = vet.filter(x => x[1] === 'vagabond.goi_mon_ban.goi_nhan_vien');
  la('gửi một lần', gui.length, 1);
  la('thân gửi', [gui[0][2].diem, gui[0][2].ban, gui[0][2].k, gui[0][2].ly_do, gui[0][2].chi_tiet], ['TCV', 5, K, 'Việc khác', 'xin thêm ghế em bé']);
  dung('nonce 32 ký tự', /^[A-Za-z0-9_-]{32}$/.test(gui[0][2].nonce));
  dung('hiện đã báo', chu(theoId(goc, 'gbChuongXong')).includes('Đã báo quầy lúc 10:58. Nhân viên tới bàn 5'));
  kho.goiBan.dongChuong(); await cho();
  await bam(nutThem(goc).find(n => n.props['data-them'] === 'NUTR00040'));
  await bam(theoId(goc, 'gbXemGio'));
  await bam(theoId(goc, 'gbGioTinhTien'));
  la('giỏ đóng, mở Thanh toán, không mở chuông, không gọi thêm ai', [kho.goiBan.G.moGio, kho.goiBan.G.chuong.mo, kho.goiBan.G.tra.mo, kho.goiBan.G.tra.cach, vet.filter(x => x[1] === 'vagabond.goi_mon_ban.goi_nhan_vien').length], [false, false, true, 'ck', 1]);
});

await ca('v639 chuông: máy chủ chặn thì giữ bảng và nói câu của máy chủ; ngoài giờ mở cửa không mở được chuông', async () => {
  const {goc, kho} = await moTrang2({chuong: () => ({ok: 0, cau: 'Bàn này vừa gọi 3 lần. Nhân viên đang tới.'})});
  kho.goiBan.moChuong('Xin thêm nước lọc, đá'); await cho();
  await bam(theoId(goc, 'gbChuongGui'));
  la('bị chặn, vẫn mở bảng, không "đã báo"', [kho.goiBan.G.chuong.mo, chu(theoId(goc, 'gbChuongLoi')), kho.goiBan.G.chuong.xong],
    [true, 'Bàn này vừa gọi 3 lần. Nhân viên đang tới.', null]);
  const {kho: k2} = await moTrang2({mo: {ok: 1, diem: 'TCV', ten: 'District 1', ban: 5, mo_cua: 0, gio: '7:00 - 22:00'}});
  la('ngoài giờ', k2.goiBan.moChuong(''), false);
});

await ca('v639 không có mã QR: tab Tại quầy hiện banner nhắc quét mã, lưới thẻ như cũ; có mã thì không có banner', async () => {
  const {goc} = await moTrang2({tim: ''});
  dung('banner nhắc', chu(theoId(goc, 'gbNhacQr')).includes('Quét mã QR dán trên bàn'));
  la('tên gộp size cả ở chế độ xem', chu(tim(goc, n => n.props['data-ma'] === 'NUTR00031')[0]).includes('Size M · L'), true);
  const {goc: g2} = await moTrang2();
  dung('có mã thì không banner', !theoId(g2, 'gbNhacQr'));
});

await ca('Codex PR #542 vòng 1: gửi chuông mất phản hồi rồi khách đổi lý do: lần gửi mới phải mang nonce MỚI (máy chủ không trả nhầm lời cũ); thử lại cùng nội dung thì giữ nonce', async () => {
  let lan = 0;
  const {kho, vet} = await moTrang2({chuong: th => (++lan === 1 ? (() => { throw new Error('mất mạng'); })() : {ok: 1, ma: 'GNV-' + lan, luc: '10:5' + lan})});
  kho.goiBan.moChuong('Gọi nhân viên tới bàn');
  await kho.goiBan.goiNhanVien();
  dung('lần đầu lỗi, chưa đã báo', !!kho.goiBan.G.chuong.loi && !kho.goiBan.G.chuong.xong);
  kho.goiBan.dongChuong();
  kho.goiBan.moChuong('Xin tính tiền');
  await kho.goiBan.goiNhanVien();
  const gui = vet.filter(x => x[1] === 'vagabond.goi_mon_ban.goi_nhan_vien').map(x => x[2]);
  la('hai lần gửi, hai lý do', gui.map(x => x.ly_do), ['Gọi nhân viên tới bàn', 'Xin tính tiền']);
  dung('đổi lý do thì nonce khác', gui[0].nonce !== gui[1].nonce);
  la('đã báo với đúng lý do', kho.goiBan.G.chuong.xong.lyDo, 'Xin tính tiền');
  /* thử lại cùng nội dung sau khi lỗi: giữ nonce để máy chủ gộp */
  lan = 0;
  const m2 = await moTrang2({chuong: th => (++lan === 1 ? (() => { throw new Error('mất mạng'); })() : {ok: 1, ma: 'GNV-9', luc: '11:00'})});
  m2.kho.goiBan.moChuong('Xin thêm nước lọc, đá');
  await m2.kho.goiBan.goiNhanVien();
  await m2.kho.goiBan.goiNhanVien();
  const g2 = m2.vet.filter(x => x[1] === 'vagabond.goi_mon_ban.goi_nhan_vien').map(x => x[2]);
  dung('cùng nội dung thì cùng nonce', g2.length === 2 && g2[0].nonce === g2[1].nonce);
});

/* v640: menu đang chạy của điểm (Biên tập menu) gửi nhom_menu theo thứ tự quản lý
   kéo thả; đồ uống mang nhom_hien, tc có mac_dinh, tp là mã topping kèm được. */
const STORE3 = JSON.parse(JSON.stringify(STORE2));
{
  const q = STORE3.quay[0];
  const tcTs = [{nhom: 'Đá', lua_chon: ['Bình thường', 'Ít đá', 'Không đá'], mac_dinh: 'Bình thường'},
    {nhom: 'Đường', lua_chon: ['Bình thường', '50% đường'], mac_dinh: 'Bình thường'}];
  q.nhom_menu = [{ma: 'n-tra-sua', ten: 'Trà sữa', loai: 'nuoc'}, {ma: 'banh', ten: 'Bánh trên tủ', loai: 'banh'}, {ma: 'n-ca-phe', ten: 'Cà phê', loai: 'nuoc'}];
  q.do_uong = [
    {...q.do_uong[0], nhom_hien: 'n-tra-sua', tc: tcTs, tp: ['TPNC00001', 'TPNC00002']},
    {...q.do_uong[1], nhom_hien: 'n-tra-sua', tc: tcTs, tp: ['TPNC00001']},
    {...q.do_uong[2], nhom_hien: 'n-ca-phe', tc: [], tp: ['TPNC00002']}];
}

await ca('v640 trang bàn theo menu của điểm: chip và món theo thứ tự quản lý kéo thả; Đá, Đường mỗi nhóm chọn một, mặc định sáng sẵn và không gửi lên; topping theo món và theo size; giỏ có ảnh; icon riêng, không emoji; nút đóng nằm trong tiêu đề', async () => {
  const {goc, kho, vet} = await moTrang2({store: STORE3});
  const G = kho.goiBan.G;
  la('mục theo thứ tự quản lý kéo thả', mucBay(goc), ['Trà sữa: NUTR00031', 'Bánh lạnh: BAWC00115', 'Cà phê: NUCF00003']);
  la('món theo thứ tự nhóm', nutThem(goc).map(n => n.props['data-them']), ['NUTR00031', 'BAWC00115', 'NUCF00003']);
  await bam(nutThem(goc).find(n => n.props['data-them'] === 'NUTR00031'));
  const chon = theoId(goc, 'gbChon');
  dung('tiêu đề bảng ghi nhóm', chu(tim(chon, n => n.the === 'small')[0]) === 'Trà sữa');
  const dau = tim(chon, n => n.props.class === 'gb-dau-bang')[0];
  dung('nút đóng nằm trong dòng tiêu đề', dau && tim(dau, n => n.props.class === 'gb-x').length === 1);
  dung('không còn lớp close, qty dính luật chung thao-tac.css', !tim(chon, n => /\b(close|qty)\b/.test(String(n.props.class || ''))).length);
  const nutTc = k => tim(goc, n => n.props['data-tc'] === k)[0];
  la('mặc định sáng sẵn', [nutTc('Đá=Bình thường').props['aria-pressed'], nutTc('Đường=Bình thường').props['aria-pressed']], ['true', 'true']);
  await bam(nutTc('Đá=Ít đá'));
  la('chọn Ít đá thì Bình thường tắt', [nutTc('Đá=Ít đá').props['aria-pressed'], nutTc('Đá=Bình thường').props['aria-pressed']], ['true', 'false']);
  await bam(nutTc('Đá=Ít đá'));
  la('bấm lại Ít đá thì về mặc định', nutTc('Đá=Bình thường').props['aria-pressed'], 'true');
  await bam(nutTc('Đường=50% đường'));
  la('size M: hai topping', tim(theoId(goc, 'gbTopping'), n => n.props['data-tp']).map(n => n.props['data-tp']), ['TPNC00001', 'TPNC00002']);
  await bam(tim(goc, n => n.props['data-tp'] === 'TPNC00002')[0]);
  dung('ô tích có dấu tick SVG đặt trong ô', tim(tim(goc, n => n.props['data-tp'] === 'TPNC00002')[0], n => n.the === 'svg' && n.props['data-bt'] === 'tick').length === 1);
  await bam(tim(goc, n => n.props['data-size'] === 'NUTR00032')[0]);
  la('size L: topping riêng của L, topping không kèm được bị bỏ', [tim(theoId(goc, 'gbTopping'), n => n.props['data-tp']).map(n => n.props['data-tp']), Object.keys(G.chon.tp)], [['TPNC00001'], []]);
  await bam(theoId(goc, 'gbThemLy'));
  la('giỏ: chỉ gửi mức khác mặc định', G.gio.map(x => [x.ma, x.tc]), [['NUTR00032', {'Đường': '50% đường'}]]);
  await bam(nutThem(goc).find(n => n.props['data-them'] === 'NUCF00003'));
  la('cà phê: chỉ topping khai cho cà phê', tim(theoId(goc, 'gbTopping'), n => n.props['data-tp']).map(n => n.props['data-tp']), ['TPNC00002']);
  await bam(theoId(goc, 'gbThemLy'));
  await bam(theoId(goc, 'gbXemGio'));
  const gio = theoId(goc, 'gbGio');
  const dong = tim(gio, n => n.props['data-dong'] === 'NUTR00032')[0];
  la('dòng giỏ có ảnh món', tim(dong, n => n.the === 'img')[0].props.src, '/files/tsl.jpg');
  dung('dòng giỏ ghi mức đã chọn', chu(dong).includes('50% đường'));
  la('hai nút cuối giỏ dùng icon riêng', ['gbGioChuong', 'gbGioTinhTien'].map(i => tim(theoId(goc, i), n => n.the === 'svg')[0].props['data-bt']), ['chuong', 'hoaDon']);
  dung('không còn emoji trong giỏ', !EMOJI.test(chu(gio)));
  await bam(theoId(goc, 'gbGioChuong'));
  la('mỗi ô, mỗi chip một icon riêng', tim(theoId(goc, 'gbChuong'), n => n.props.class === 'gb-ly-ic' || (n.the === 'i' && n.props['aria-hidden'] && n.props.class !== 'rule')).map(n => tim(n, x => x.the === 'svg')[0].props['data-bt']),
    ['theNganHang', 'hoaDon', 'lyDa', 'daoNia', 'chat', 'vayTay']);
  dung('không còn emoji trong bảng chuông', !EMOJI.test(chu(theoId(goc, 'gbChuong'))));
  dung('vết gửi chưa có gì', !vet.some(x => x[1] === 'vagabond.goi_mon_ban.goi'));
});

/* Codex PR #543: quản lý tắt riêng tuỳ chọn cho size L nhưng giữ cho size M. Đổi
   size trong bảng phải đổi luôn nhóm tuỳ chọn, bỏ mức không còn hợp lệ; giỏ và
   lần gửi chỉ mang tuỳ chọn của đúng size đã chọn (cửa gọi món từ chối nếu sai). */
const STORE4 = JSON.parse(JSON.stringify(STORE3));
STORE4.quay[0].do_uong[1].tc = [];
await ca('v640 Codex #543: đổi size thì đổi nhóm tuỳ chọn theo size; size L không có tuỳ chọn thì không mang mức của M vào giỏ', async () => {
  const {goc, kho} = await moTrang2({store: STORE4});
  const G = kho.goiBan.G;
  await bam(nutThem(goc).find(n => n.props['data-them'] === 'NUTR00031'));
  const nutTc = k => tim(goc, n => n.props['data-tc'] === k)[0];
  await bam(nutTc('Đá=Ít đá'));
  la('size M: có Đá, Đường', tim(theoId(goc, 'gbChon'), n => n.props['data-tc']).length, 5);
  await bam(tim(goc, n => n.props['data-size'] === 'NUTR00032')[0]);
  la('size L: không còn nhóm tuỳ chọn nào', tim(theoId(goc, 'gbChon'), n => n.props['data-tc']).length, 0);
  await bam(theoId(goc, 'gbThemLy'));
  la('giỏ: L không mang Ít đá của M', G.gio.map(x => [x.ma, x.tc]), [['NUTR00032', {}]]);
  await bam(nutThem(goc).find(n => n.props['data-them'] === 'NUTR00031'));
  await bam(tim(goc, n => n.props['data-size'] === 'NUTR00032')[0]);
  await bam(tim(goc, n => n.props['data-size'] === 'NUTR00031')[0]);
  /* Lớp thứ hai: them() tự lọc theo nhóm của đúng size, kể cả khi lựa chọn cũ lọt
     tới (gọi thẳng, không qua bảng chọn). */
  const mGop = G.chon.m, btL = mGop.bienThe.find(b => b.ma === 'NUTR00032');
  G.gio.splice(0);
  kho.goiBan.them(mGop, {'Đá': 'Ít đá'}, {bt: btL});
  la('them(): size L bỏ mức Đá không có', G.gio.map(x => [x.ma, x.tc]), [['NUTR00032', {}]]);
  la('quay lại M: nhóm của M hiện lại, mặc định sáng sẵn', [nutTc('Đá=Bình thường') && nutTc('Đá=Bình thường').props['aria-pressed'], nutTc('Đường=Bình thường') && nutTc('Đường=Bình thường').props['aria-pressed']], ['true', 'true']);
});

/* Codex PR #543 vòng 2: menu có mặt nhưng RỖNG (quản lý tắt hết nhóm, kể cả Bánh
   trên tủ) không được coi là máy chủ bản cũ; bánh đã tắt không hiện lại. */
await ca('v640 Codex #543: menu rỗng thì không hiện món nào; menu không có nhóm Bánh thì bánh ẩn và đầu mục không đếm; máy chủ cũ không gửi menu thì như trước', async () => {
  const quay = x => ({STORE: {quay: [Object.assign({ma: 'TCV', mon: [{ma: 'B1', ten: 'Canelé', gia: 65000, con: 5}],
    do_uong: [{ma: 'N1', ten: 'Cà phê sữa', gia: 40000, nhom_hien: 'n-ca-phe', tc: [], tp: []}]}, x)]}, quayChon: 'TCV', timQuay: '', nhomQuay: ''});
  const r0 = dungQuayHien(quay({nhom_menu: []}), null, t);
  la('menu rỗng: không món, không đếm bánh', [r0.mon.map(m => m.ma), r0.tong, r0.soBanh], [[], 0, 0]);
  const r1 = dungQuayHien(quay({nhom_menu: [{ma: 'n-ca-phe', ten: 'Cà phê', loai: 'nuoc'}]}), null, t);
  la('tắt nhóm Bánh: chỉ cà phê, không có tầng Bánh', [r1.mon.map(m => m.ma), r1.tong, r1.tang.map(n => n.n)], [['N1'], 0, ['', 'nuoc']]);
  const r2 = dungQuayHien(quay({}), null, t);
  la('máy chủ cũ: bày như trước', [r2.mon.map(m => m.ma), r2.tong], [['B1', 'N1'], 5]);
});

await ca('v642 gọi xong (anh Việt 06/11/2026: màn co lại, không xem được đơn, không có chỗ tính tiền): thanh đơn luôn hiện ở đáy; màn Đơn của bàn có từng lượt, giờ, trạng thái, tiền từng dòng, tạm tính bỏ lượt bị từ chối; Thanh toán chọn mang bill ra bàn hay trả tại quầy, ô mã số thuế hoặc email, báo quầy bằng chuông Xin tính tiền', async () => {
  const theoMa = {
    'TQ-1': {ok: 1, trang_thai: 'Chờ nhận', luc: '10:00', tam_tinh: 45000, mon: [{ten: 'Trà Hoa Lài', sl: 1, tc: ['Ít đá'], gia: 45000, tien: 45000}]},
    'TQ-2': {ok: 1, trang_thai: 'Từ chối', luc: '10:05', ly_do: 'Hết kem', tam_tinh: 30000, mon: [{ten: 'Kem Vani', sl: 1, tc: [], gia: 30000, tien: 30000}]}};
  let so = 0;
  const {goc, kho, vet, chayHen, mang} = await moTrang({tt: th => theoMa[th.ma], goi: () => ({ok: 1, ma: 'TQ-' + (++so), token: String(so).repeat(32)})});
  let traLoi = {ok: 1, ma: 'TG-1', luc: '10:58'};
  mang['vagabond.goi_mon_ban.goi_nhan_vien'] = () => traLoi;
  const G = kho.goiBan.G;
  const on = id => String(theoId(goc, id).props.class).split(/\s+/).includes('on');
  const mo = id => String(theoId(goc, id).props.class).includes('open');
  dung('chưa gọi: không có thanh đơn', !on('gbBarDon'));
  await bam(nutThem(goc).find(n => n.props['data-them'] === 'NUTR00021'));
  await bam(tim(goc, n => n.props['data-tc'] === 'Đá=Ít đá')[0]);
  await bam(theoId(goc, 'gbThemLy'));
  await bam(theoId(goc, 'gbXemGio'));
  await bam(theoId(goc, 'gbGoi'));
  la('giỏ trống sau khi gọi', G.gio.length, 0);
  dung('thanh đơn hiện ngay, không co lại', on('gbBarDon'));
  const bar = chu(theoId(goc, 'gbBarDon'));
  dung('thanh đơn: bàn và số lượt ' + bar, bar.includes('Bàn 5 · Đã gọi 1 lượt'));
  dung('thanh đơn: tạm tính và lượt chờ ' + bar, bar.includes('Tạm tính 45.000 đ') && bar.includes('1 lượt chờ quầy nhận'));
  await bam(theoId(goc, 'gbXemDon'));
  dung('mở màn Đơn của bàn', mo('gbDonBan'));
  dung('màn đơn mở thì thanh đơn nhường chỗ', !on('gbBarDon'));
  const d1 = chu(theoId(goc, 'gbDonBan'));
  dung('lượt có giờ và trạng thái ' + d1, d1.includes('Lượt 1 · 10:00') && d1.includes('Chờ quầy nhận'));
  dung('dòng có tuỳ chọn và tiền ' + d1, d1.includes('1 × Trà Hoa Lài') && d1.includes('Ít đá') && d1.includes('45.000 đ'));
  dung('tạm tính và cần thanh toán ' + d1, d1.includes('Món gọi từ máy này (1 món)') && d1.includes('Cần thanh toán'));
  dung('nút Thanh toán có số tiền', chu(theoId(goc, 'gbDonTra')) === 'Thanh toán · 45.000 đ');
  dung('có Gọi thêm món, Gọi nhân viên', theoId(goc, 'gbDonGoiThem') && theoId(goc, 'gbDonChuong'));
  await bam(theoId(goc, 'gbDonGoiThem'));
  dung('Gọi thêm món: đóng màn đơn, về danh sách', !mo('gbDonBan') && on('gbBarDon'));
  theoMa['TQ-1'] = Object.assign({}, theoMa['TQ-1'], {trang_thai: 'Đã nhận', nhan_luc: '10:02'});
  await bam(nutThem(goc).find(n => n.props['data-them'] === 'NUIC00002'));
  dung('giỏ có món: thanh giỏ đứng chỗ thanh đơn', on('gbBar') && !on('gbBarDon'));
  await bam(theoId(goc, 'gbXemGio'));
  await bam(theoId(goc, 'gbGoi'));
  await chayHen();
  await bam(theoId(goc, 'gbXemDon'));
  await cho();
  la('lượt mới nhất trên cùng', tim(theoId(goc, 'gbDonBan'), n => n.props && n.props['data-luot']).map(n => n.props['data-luot']), ['TQ-2', 'TQ-1']);
  const l2 = tim(theoId(goc, 'gbDonBan'), n => n.props && n.props['data-luot'] === 'TQ-2')[0];
  dung('lượt bị từ chối hiện mờ, ghi lý do', String(l2.props.class).includes('tat') && chu(l2).includes('Quầy từ chối: Hết kem'));
  const d2 = chu(theoId(goc, 'gbDonBan'));
  dung('lượt đã nhận ghi giờ nhận ' + d2, d2.includes('Đã nhận lúc 10:02'));
  dung('tạm tính bỏ lượt bị từ chối', chu(theoId(goc, 'gbTongBan')).includes('Món gọi từ máy này (1 món)') && chu(theoId(goc, 'gbDonTra')) === 'Thanh toán · 45.000 đ');
  await bam(theoId(goc, 'gbDonTra'));
  dung('mở Thanh toán, đóng màn đơn', mo('gbTra') && !mo('gbDonBan'));
  /* v678: Chuyển khoản ngay đứng đầu (anh Việt 20/11/2026), hai cách cũ giữ nguyên. */
  la('v1370: mở ra là chuyển khoản, chưa bày cách cần người', [kho.goiBan.G.tra.cach, tim(theoId(goc, 'gbTra'), n => n.props['data-cach']).length], ['ck', 0]);
  await bam(theoId(goc, 'gbTraKhac'));
  la('bấm Gọi nhân viên mới thấy, chọn sẵn nhân viên tới bàn', [kho.goiBan.G.tra.cach].concat(tim(theoId(goc, 'gbTra'), n => n.props['data-cach']).map(n => n.props['data-cach'])), ['ban', 'ban', 'quay']);
  await bam(theoId(goc, 'gbTraVat'));
  await bam(tim(goc, n => n.props['data-cach'] === 'ban')[0]);
  go(theoId(goc, 'gb-tra-hd'), '12345'); await cho();
  await bam(theoId(goc, 'gbTraGui'));
  dung('mã số thuế sai dạng: nói rõ, không gửi', chu(theoId(goc, 'gbTraLoi')).includes('10 số') && !vet.some(x => x[1] === 'vagabond.goi_mon_ban.goi_nhan_vien'));
  go(theoId(goc, 'gb-tra-hd'), '0100 000 001'); await cho();
  traLoi = {ok: 0, cau: 'Bàn này vừa gọi 3 lần. Nhân viên đang tới, quý khách đợi một chút hoặc nhắn Zalo.'};
  await bam(theoId(goc, 'gbTraGui'));
  dung('máy chủ chặn: nói câu máy chủ, giữ bảng', chu(theoId(goc, 'gbTraLoi')).includes('vừa gọi 3 lần') && mo('gbTra'));
  traLoi = {ok: 1, ma: 'TG-1', luc: '10:58'};
  await bam(theoId(goc, 'gbTraGui'));
  const gui = vet.filter(x => x[1] === 'vagabond.goi_mon_ban.goi_nhan_vien').map(x => x[2]);
  la('gửi đúng chuông Xin tính tiền kèm cách trả và mã số thuế', gui.map(x => [x.diem, x.ban, x.k, x.ly_do, x.chi_tiet]),
    [['TCV', 5, K, 'Xin tính tiền', 'Thu tại bàn, tiền mặt hoặc thẻ · Xuất hoá đơn: 0100000001'], ['TCV', 5, K, 'Xin tính tiền', 'Thu tại bàn, tiền mặt hoặc thẻ · Xuất hoá đơn: 0100000001']]);
  la('thử lại cùng nội dung: giữ nonce để máy chủ gộp', gui[0].nonce === gui[1].nonce && /^[A-Za-z0-9_-]{32}$/.test(gui[0].nonce), true);
  dung('báo đã gửi, nói gọi thêm thành bill mới', chu(theoId(goc, 'gbTraXong')).includes('Nhân viên tới bàn 5 thu tiền') && chu(theoId(goc, 'gbTraXong')).includes('bill mới'));
});

await ca('v642 combo quán đang chạy (anh Việt 06/11/2026): chip Combo đứng sau Tất cả, combo đầu danh sách có giá bộ, giá gốc gạch, món thành phần; bấm + vào giỏ thẳng, giỏ ghi món thành phần; Gọi món gửi mã combo không kèm giá; không có QR thì không bày combo', async () => {
  const CB = {ma: 'KMCB00001', ten: 'Trà chiều', gia: 120000, goc: 140000, mo_ta: '', anh: '', con: 2, loai: 'combo',
    thanh_phan: [{ma: 'NUTR00021', ten: 'Trà Hoa Lài', sl: 1, loai: 'nuoc'}, {ma: 'BAWC00115', ten: 'Mousse Chanh Dây', sl: 2, loai: 'banh'}]};
  const goc = JSON.parse(JSON.stringify(STORE));
  goc.quay[0].combo = [CB, Object.assign({}, CB, {ma: 'KMCB00009', con: 0})];
  const m = moiTruong();
  m.mang['vagabond.kiem_kho.con_tren_quay_web'] = () => JSON.parse(JSON.stringify(goc));
  const kho = taoKho(m.mt);
  await kho.napQuay();
  await kho.goiBan.kiemLink();
  const q = dungQuayHien(kho.S, kho.goiBan.G, t);
  la('tầng Combo sau Tất cả, chỉ combo còn bộ', q.tang.slice(0, 2).map(n => [n.n, n.so]), [['', q.mon.length], ['combo', 1]]);
  la('combo đứng đầu', [q.mon[0].ma, q.mon[0].gia, q.mon[0].gocHien, q.mon[0].mo_ta], ['KMCB00001', 120000, 140000, 'Trà Hoa Lài, 2 Mousse Chanh Dây']);
  kho.S.tangQuay = 'combo';
  la('tầng Combo chỉ còn combo', dungQuayHien(kho.S, kho.goiBan.G, t).mon.map(x => x.ma), ['KMCB00001']);
  kho.S.tangQuay = '';
  la('không có QR: không bày combo', dungQuayHien(kho.S, null, t).mon.some(x => x.loai === 'combo'), false);
  la('bấm + combo: thêm thẳng', kho.goiBan.bamThem(q.mon[0]), true);
  la('giỏ: giá bộ, ghi món thành phần', [kho.goiBan.G.gio[0].ma, kho.goiBan.G.gio[0].gia, kho.goiBan.G.gio[0].thanhPhan.length], ['KMCB00001', 120000, 2]);
  kho.goiBan.bamThem(q.mon[0]);
  la('tối đa 2 bộ theo bánh còn', kho.goiBan.bamThem(q.mon[0]), false);
  await kho.goiBan.goiMon();
  const gui = m.vet.filter(x => x[1] === 'vagabond.goi_mon_ban.goi');
  la('gửi mã combo, không giá', JSON.parse(gui[0][2].mon), [{ma: 'KMCB00001', sl: 2, tc: {}}]);
  la('đơn của bàn chép món thành phần', kho.goiBan.G.don[0].tt.mon[0].tc, ['Trà Hoa Lài, 2 Mousse Chanh Dây']);
});

await ca('v642 Codex #545 vòng 1: khách trả bill xong rồi gọi tiếp mà không tải lại trang: lượt đã tính tiền không cộng vào bill mới, thanh đơn và Đơn của bàn chỉ còn lượt của bill đang mở', async () => {
  const theoMa = {
    'TQ-1': {ok: 1, trang_thai: 'Đã nhận', nhan_luc: '10:02', luc: '10:00', tam_tinh: 90000, mon: [{ten: 'Trà Hoa Lài', sl: 2, tc: [], gia: 45000, tien: 90000}]},
    'TQ-2': {ok: 1, trang_thai: 'Chờ nhận', luc: '11:00', tam_tinh: 30000, mon: [{ten: 'Kem Vani', sl: 1, tc: [], gia: 30000, tien: 30000}]}};
  let so = 0;
  const {goc, kho, chayHen} = await moTrang({tt: th => theoMa[th.ma], goi: () => ({ok: 1, ma: 'TQ-' + (++so), token: String(so).repeat(32)})});
  const G = kho.goiBan.G;
  await bam(nutThem(goc).find(n => n.props['data-them'] === 'NUTR00021'));
  await bam(theoId(goc, 'gbThemLy'));
  await bam(theoId(goc, 'gbXemGio'));
  await bam(theoId(goc, 'gbGoi'));
  await chayHen();
  dung('bill đầu: tạm tính 90.000 đ', chu(theoId(goc, 'gbBarDon')).includes('Tạm tính 90.000 đ'));
  theoMa['TQ-1'] = Object.assign({}, theoMa['TQ-1'], {da_tra: 1});
  await bam(nutThem(goc).find(n => n.props['data-them'] === 'NUIC00002'));
  await bam(theoId(goc, 'gbXemGio'));
  await bam(theoId(goc, 'gbGoi'));
  await chayHen();
  const bar = chu(theoId(goc, 'gbBarDon'));
  dung('bill mới chỉ tính lượt mới: ' + bar, bar.includes('Tạm tính 30.000 đ') && bar.includes('Đã gọi 1 lượt'));
  la('lượt đã tính tiền rời khỏi đơn của bàn', G.don.map(d => d.ma), ['TQ-2']);
});

await ca('v642 Codex #545 vòng 4: bàn gọi hơn mười lượt chưa trả, tải lại trang vẫn đủ mọi lượt, tổng cần thanh toán không hụt', async () => {
  const kho = new Map();
  const luuTru = {getItem: k => (kho.has(k) ? kho.get(k) : null), setItem: (k, v) => { kho.set(k, String(v)); }, removeItem: k => kho.delete(k)};
  let so = 0;
  const tt = () => ({ok: 1, trang_thai: 'Đã nhận', nhan_luc: '10:02', luc: '10:00', tam_tinh: 30000, mon: [{ten: 'Kem Vani', sl: 1, tc: [], gia: 30000, tien: 30000}]});
  const m1 = moiTruong({tt, goi: () => ({ok: 1, ma: 'TQ-' + (++so), token: String(so % 10).repeat(32)})});
  m1.mt.luuTru = luuTru;
  const k1 = taoKho(m1.mt);
  await k1.napQuay();
  await k1.goiBan.kiemLink();
  const kem = dungQuayHien(k1.S, k1.goiBan.G, t).mon.find(x => x.ma === 'NUIC00002');
  for (let i = 0; i < 12; i++) { k1.goiBan.bamThem(kem); await k1.goiBan.goiMon(); }
  await m1.chayHen();
  la('trước khi tải lại: 12 lượt, 360.000 đ', [k1.goiBan.G.don.length, k1.goiBan.tom.value.tamTinh], [12, 360000]);
  const m2 = moiTruong({tt});
  m2.mt.luuTru = luuTru;
  const k2 = taoKho(m2.mt);
  await k2.napQuay();
  await k2.goiBan.kiemLink();
  await m2.chayHen();
  la('sau khi tải lại: vẫn 12 lượt, 360.000 đ', [k2.goiBan.G.don.length, k2.goiBan.tom.value.tamTinh], [12, 360000]);
  const K3 = await import('../../../public/web_vue/banh/kho-goi-ban.js');
  const nhieu = Array.from({length: 205}, (_, i) => ({ma: 'TQ-' + i, tt: {trang_thai: i < 10 ? 'Từ chối' : 'Đã nhận'}}));
  const giu = K3.donCanLuu(nhieu);
  la('quá trần: chỉ bỏ lượt từ chối cũ, giữ mọi lượt còn tính tiền', [giu.length, giu.filter(d => d.tt.trang_thai === 'Đã nhận').length], [200, 195]);
  const song = Array.from({length: 210}, (_, i) => ({ma: 'TQ-' + i, tt: {trang_thai: 'Đã nhận'}}));
  la('toàn lượt còn tính tiền: không cắt lượt nào', K3.donCanLuu(song).length, 210);
});

await ca('v642 phép thuần thanh toán tại bàn: ô hoá đơn nhận mã số thuế 10, 12, 10-3 số hoặc email; chi tiết gửi quầy không quá 120 ký tự; tạm tính bỏ lượt từ chối, hết hạn', async () => {
  const K2 = await import('../../../public/web_vue/banh/kho-goi-ban.js');
  la('rỗng là hợp lệ', K2.chuanHoaDon('  '), {ok: true, gt: ''});
  la('10 số có dấu cách', K2.chuanHoaDon('0311 638 525').gt, '0311638525');
  la('12 số', K2.chuanHoaDon('079123456789').gt, '079123456789');
  la('chi nhánh', [K2.chuanHoaDon('0311638525-027').gt, K2.chuanHoaDon('0311638525027').gt], ['0311638525-027', '0311638525-027']);
  la('email chữ thường', K2.chuanHoaDon(' KeToan@CongTy.vn ').gt, 'ketoan@congty.vn');
  la('sai dạng', [K2.chuanHoaDon('12345').ok, K2.chuanHoaDon('a@b').ok], [false, false]);
  la('trả tại quầy', K2.chiTietTra('quay', ''), 'Khách ra quầy trả');
  la('cách lạ: rỗng', K2.chiTietTra('online', ''), '');
  dung('không quá 120 ký tự', K2.chiTietTra('ban', 'x'.repeat(200) + '@a.vn').length === 120);
  la('tạm tính', K2.tomDon([{tt: {trang_thai: 'Đã nhận', tam_tinh: 100, mon: [{sl: 2}]}}, {tt: {trang_thai: 'Hết hạn', tam_tinh: 50, mon: [{sl: 1}]}},
    {tt: {trang_thai: 'Từ chối', tam_tinh: 70}}, {tt: null}]), {soLuot: 2, soMon: 2, tamTinh: 100, choNhan: 1, coHoaDon: false, hoaDon: 0, ngoaiHoaDon: 100, coNgoai: false, canTra: 100,
    giamUd: 0, giamDiem: 0, uuDai: null}); /* v643: thêm hai khoá ưu đãi, không đổi số cũ. */
});

await ca('v642 Codex #545 vòng 6: hai điện thoại cùng bàn, quầy thêm món: cần thanh toán lấy theo hoá đơn của bàn trên máy chủ, không chỉ món gọi từ máy này; lượt chờ quầy nhận cộng thêm, ghi rõ chưa vào hoá đơn', async () => {
  /* Đúng chuỗi của khách: máy A gọi 1 lượt 100.000 đ, quầy nhận vào phiếu tạm
     của bàn; máy B (hay thu ngân) thêm 40.000 đ vào CÙNG phiếu. Máy chủ trả
     hoá đơn của bàn kèm lượt của máy A. */
  const theoMa = {'TQ-1': {ok: 1, trang_thai: 'Đã nhận', nhan_luc: '10:02', luc: '10:00', tam_tinh: 100000,
    mon: [{ten: 'Trà Hoa Lài', sl: 2, tc: [], gia: 50000, tien: 100000}], bill: {khoa: 'b1', tong: 140000}}};
  let so = 0;
  const {goc, kho, chayHen, mang} = await moTrang({tt: th => theoMa[th.ma] || {ok: 1, trang_thai: 'Chờ nhận', luc: '10:20', tam_tinh: 30000,
    mon: [{ten: 'Kem Vani', sl: 1, tc: [], gia: 30000, tien: 30000}]}, goi: () => ({ok: 1, ma: 'TQ-' + (++so), token: String(so).repeat(32)})});
  await bam(nutThem(goc).find(n => n.props['data-them'] === 'NUTR00021'));
  await bam(theoId(goc, 'gbThemLy'));
  await bam(theoId(goc, 'gbXemGio'));
  await bam(theoId(goc, 'gbGoi'));
  await chayHen();
  await bam(theoId(goc, 'gbBarDonChu'));
  await cho();
  const tb = chu(theoId(goc, 'gbTongBan'));
  dung('màn Đơn của bàn: cần thanh toán theo hoá đơn của bàn ' + tb, tb.includes('Cần thanh toán140.000 đ'));
  dung('ghi rõ món gọi từ máy này và hoá đơn của bàn ' + tb, tb.includes('Món gọi từ máy này (2 món)100.000 đ') && tb.includes('Hoá đơn của bàn140.000 đ'));
  la('nút Thanh toán theo hoá đơn của bàn', chu(theoId(goc, 'gbDonTra')), 'Thanh toán · 140.000 đ');
  mang['vagabond.ck_ban.thong_tin'] = () => ({ok: 0, cau: 'Mạng chập chờn'});
  await bam(theoId(goc, 'gbDonTra'));
  dung('màn Thanh toán: 140.000 đ', chu(theoId(goc, 'gbTra')).includes('Cần thanh toán140.000 đ'));
  await bam(tim(theoId(goc, 'gbTra'), n => n.the === 'button' && String(n.props.class).includes('gb-x'))[0]);
  dung('thanh đơn: 140.000 đ ' + chu(theoId(goc, 'gbBarDon')), chu(theoId(goc, 'gbBarDon')).includes('Bàn 5 · 140.000 đ'));
  /* Máy A gọi thêm một lượt, quầy chưa nhận: chưa vào hoá đơn, cộng thêm. */
  await bam(nutThem(goc).find(n => n.props['data-them'] === 'NUIC00002'));
  await bam(theoId(goc, 'gbXemGio'));
  await bam(theoId(goc, 'gbGoi'));
  await chayHen();
  await bam(theoId(goc, 'gbXemDon'));
  await cho();
  const tb2 = chu(theoId(goc, 'gbTongBan'));
  dung('lượt chờ nhận cộng thêm, ghi chưa vào hoá đơn ' + tb2, tb2.includes('Chưa vào hoá đơn30.000 đ') && tb2.includes('Cần thanh toán170.000 đ'));
  /* Thu ngân thêm món nữa vào phiếu: mở lại màn đơn là thấy số mới. */
  theoMa['TQ-1'] = Object.assign({}, theoMa['TQ-1'], {bill: {khoa: 'b1', tong: 185000}});
  await bam(theoId(goc, 'gbDonGoiThem'));
  await bam(theoId(goc, 'gbXemDon'));
  await cho();
  dung('mở lại màn đơn: hỏi lại hoá đơn của bàn ' + chu(theoId(goc, 'gbTongBan')), chu(theoId(goc, 'gbTongBan')).includes('Cần thanh toán215.000 đ'));
  la('kho', kho.goiBan.tom.value.canTra, 215000);
});

await ca('v642 Codex #545 vòng 6 phép thuần: cần thanh toán = các hoá đơn mở của bàn (mỗi hoá đơn một lần) + lượt chưa vào hoá đơn; lượt đã nhận mà máy chủ không báo hoá đơn thì tính theo lượt; từ chối, hết hạn không tính', async () => {
  const K2 = await import('../../../public/web_vue/banh/kho-goi-ban.js');
  const r = K2.tomDon([
    {tt: {trang_thai: 'Đã nhận', tam_tinh: 100, mon: [{sl: 2}], bill: {khoa: 'b1', tong: 140}}},
    {tt: {trang_thai: 'Đã nhận', tam_tinh: 20, mon: [{sl: 1}], bill: {khoa: 'b1', tong: 150}}},
    {tt: {trang_thai: 'Chờ nhận', tam_tinh: 30, mon: [{sl: 1}], bill: {khoa: 'b9', tong: 999}}},
    {tt: {trang_thai: 'Từ chối', tam_tinh: 70, mon: [{sl: 1}]}}]);
  la('một hoá đơn tính một lần, số mới nhất; lượt chờ nhận cộng thêm', [r.tamTinh, r.hoaDon, r.coHoaDon, r.ngoaiHoaDon, r.canTra], [150, 150, true, 30, 180]);
  const r2 = K2.tomDon([{tt: {trang_thai: 'Đã nhận', tam_tinh: 100, mon: [{sl: 2}]}}, {tt: {trang_thai: 'Chờ nhận', tam_tinh: 30, mon: [{sl: 1}]}}]);
  la('máy chủ chưa báo hoá đơn: tính theo lượt', [r2.coHoaDon, r2.canTra], [false, 130]);
  const r3 = K2.tomDon([{tt: {trang_thai: 'Đã nhận', tam_tinh: 50, bill: {khoa: 'b1', tong: 80}}}, {tt: {trang_thai: 'Đã nhận', tam_tinh: 60, bill: {khoa: 'b2', tong: 90}}}]);
  la('hai hoá đơn mở khác nhau: cộng cả hai', r3.canTra, 170);
});

await ca('v642 Codex #545 vòng 7: quầy nhận lượt MỚI trước rồi lượt CŨ sau; nhịp tự động chỉ hỏi lượt còn chờ; thanh đơn phải theo số phiếu hỏi sau cùng (140.000 đ), không theo lượt đứng cuối danh sách (40.000 đ)', async () => {
  const BILL = 'k-bill-ban-5';
  const theoMa = {
    'TQ-1': {ok: 1, trang_thai: 'Chờ nhận', luc: '10:00', tam_tinh: 100000, mon: [{ten: 'Trà Hoa Lài', sl: 2, tc: [], gia: 50000, tien: 100000}]},
    'TQ-2': {ok: 1, trang_thai: 'Chờ nhận', luc: '10:05', tam_tinh: 40000, mon: [{ten: 'Kem Vani', sl: 1, tc: [], gia: 40000, tien: 40000}]}};
  let so = 0;
  const {goc, kho, chayHen, vet} = await moTrang({tt: th => Object.assign({}, theoMa[th.ma]), goi: () => ({ok: 1, ma: 'TQ-' + (++so), token: String(so).repeat(32)})});
  for (const ma of ['NUTR00021', 'NUIC00002']) {
    await bam(nutThem(goc).find(n => n.props['data-them'] === ma));
    if (ma === 'NUTR00021') await bam(theoId(goc, 'gbThemLy'));
    await bam(theoId(goc, 'gbXemGio'));
    await bam(theoId(goc, 'gbGoi'));
  }
  await chayHen();
  /* Quầy nhận lượt 2 (40.000 đ) trước: phiếu của bàn 40.000 đ. */
  theoMa['TQ-2'] = Object.assign({}, theoMa['TQ-2'], {trang_thai: 'Đã nhận', nhan_luc: '10:06', bill: {khoa: BILL, tong: 40000}});
  await chayHen();
  dung('nhận lượt 2: thanh đơn 40.000 đ + lượt 1 chờ 100.000 đ ' + chu(theoId(goc, 'gbBarDon')), chu(theoId(goc, 'gbBarDon')).includes('Tạm tính 140.000 đ'));
  /* Rồi nhận lượt 1 vào CÙNG phiếu: phiếu 140.000 đ. Nhịp tự động không hỏi lại lượt 2 (đã xong). */
  theoMa['TQ-1'] = Object.assign({}, theoMa['TQ-1'], {trang_thai: 'Đã nhận', nhan_luc: '10:07', bill: {khoa: BILL, tong: 140000}});
  theoMa['TQ-2'] = Object.assign({}, theoMa['TQ-2'], {bill: {khoa: BILL, tong: 140000}});
  const truoc = vet.filter(x => x[1] === 'vagabond.goi_mon_ban.trang_thai').length;
  await chayHen();
  /* v643: nhịp tự động hỏi lượt còn chờ (lượt 1) và lượt đại diện của hoá đơn còn mở (lượt 2), không hỏi lại mọi lượt. */
  /* Bộ hẹn giờ giả không huỷ hẹn cũ nên có thể chạy lặp: so theo tập lượt được hỏi. */
  la('nhịp tự động hỏi lượt chờ và lượt đại diện hoá đơn', [...new Set(vet.filter(x => x[1] === 'vagabond.goi_mon_ban.trang_thai').slice(truoc).map(x => x[2].ma))].sort(), ['TQ-1', 'TQ-2']);
  const bar = chu(theoId(goc, 'gbBarDon'));
  dung('thanh đơn theo số phiếu mới nhất: ' + bar, bar.includes('Bàn 5 · 140.000 đ') && bar.includes('Tự trả, dùng điểm, voucher'));
  la('kho', [kho.goiBan.tom.value.canTra, kho.goiBan.tom.value.hoaDon], [140000, 140000]);
});

await ca('v642 Codex #545 vòng 7: máy chủ đọc tổng phiếu lỗi ở một lượt vẫn báo khoá phiếu; lượt khác cùng phiếu đọc được tổng thì không cộng trùng (140.000 đ, không phải 240.000 đ); cả phiếu chưa đọc được thì tạm tính theo lượt', async () => {
  const K2 = await import('../../../public/web_vue/banh/kho-goi-ban.js');
  const l1 = (bill, hoi) => ({tt: {trang_thai: 'Đã nhận', tam_tinh: 100000, mon: [{sl: 2}], bill, hoi}});
  const l2 = (bill, hoi) => ({tt: {trang_thai: 'Đã nhận', tam_tinh: 40000, mon: [{sl: 1}], bill, hoi}});
  la('lượt 1 đọc lỗi, lượt 2 đọc được', K2.tomDon([l1({khoa: 'b1', tong: null}, 1), l2({khoa: 'b1', tong: 140000}, 2)]).canTra, 140000);
  la('lượt đọc lỗi hỏi sau cùng: giữ số đọc được', K2.tomDon([l2({khoa: 'b1', tong: 140000}, 1), l1({khoa: 'b1', tong: null}, 2)]).canTra, 140000);
  const r = K2.tomDon([l1({khoa: 'b1', tong: null}, 1), l2({khoa: 'b1', tong: null}, 2), {tt: {trang_thai: 'Chờ nhận', tam_tinh: 30000}}]);
  la('cả phiếu chưa đọc được: theo lượt, không ghi là hoá đơn của bàn', [r.coHoaDon, r.hoaDon, r.canTra], [false, 0, 170000]);
  la('số hỏi sau cùng thắng dù lượt đứng trước', K2.tomDon([l1({khoa: 'b1', tong: 140000}, 5), l2({khoa: 'b1', tong: 40000}, 3)]).canTra, 140000);
  la('tổng 0 đ (quầy giảm hết) vẫn là số đọc được', K2.tomDon([l1({khoa: 'b1', tong: 0}, 1)]).canTra, 0);
});

await ca('v643 (còn tồn v642): không còn lượt chờ, bàn còn hoá đơn mở: thanh đơn vẫn tự hỏi lại tổng hoá đơn theo nhịp thưa, máy khác gọi thêm hay quầy thêm món là thanh đơn đổi số; hoá đơn đã chốt thì thôi hỏi', async () => {
  const K3 = await import('../../../public/web_vue/banh/kho-goi-ban.js');
  const theoMa = {'TQ-1': {ok: 1, trang_thai: 'Chờ nhận', luc: '10:00', tam_tinh: 100000, mon: [{ten: 'Trà Hoa Lài', sl: 2, tc: [], gia: 50000, tien: 100000}]}};
  let so = 0;
  const {goc, chayHen, vet, kho} = await moTrang({tt: th => Object.assign({}, theoMa[th.ma]), goi: () => ({ok: 1, ma: 'TQ-' + (++so), token: String(so).repeat(32)})});
  await bam(nutThem(goc).find(n => n.props['data-them'] === 'NUTR00021'));
  await bam(theoId(goc, 'gbThemLy'));
  await bam(theoId(goc, 'gbXemGio'));
  await bam(theoId(goc, 'gbGoi'));
  await chayHen();
  theoMa['TQ-1'] = Object.assign({}, theoMa['TQ-1'], {trang_thai: 'Đã nhận', nhan_luc: '10:02', bill: {khoa: 'b1', tong: 100000}});
  await chayHen();
  dung('quầy nhận: 100.000 đ', chu(theoId(goc, 'gbBarDon')).includes('Bàn 5 · 100.000 đ'));
  /* Máy khác gọi thêm 40.000 đ vào cùng hoá đơn; máy này không còn lượt chờ. */
  theoMa['TQ-1'] = Object.assign({}, theoMa['TQ-1'], {bill: {khoa: 'b1', tong: 140000}});
  await chayHen();
  const bar = chu(theoId(goc, 'gbBarDon'));
  dung('thanh đơn tự đổi sang 140.000 đ: ' + bar, bar.includes('Bàn 5 · 140.000 đ') && bar.includes('Tự trả, dùng điểm, voucher'));
  /* Thu ngân chốt bill: lượt rời đơn, thôi hỏi. */
  theoMa['TQ-1'] = Object.assign({}, theoMa['TQ-1'], {da_tra: 1, bill: undefined});
  await chayHen();
  const truoc = vet.filter(x => x[1] === 'vagabond.goi_mon_ban.trang_thai').length;
  await chayHen();
  la('bill đã chốt: không hỏi nữa', vet.filter(x => x[1] === 'vagabond.goi_mon_ban.trang_thai').length - truoc, 0);
  la('nhịp hoá đơn thưa hơn nhịp lượt chờ', K3.NHIP_HOA_DON > K3.NHIP_TRANG_THAI, true);
  la('kho không còn lượt', kho.goiBan.G.don.length, 0);
});

await ca('v643 ưu đãi tại bàn (mẫu anh Việt duyệt 07/11/2026, "Máy tự trừ ngay"): Đơn của bàn có ô Ưu đãi; chưa đăng nhập thì gửi mã Zalo, nhập sai báo lỗi, đúng thì ra Ví quà và chương trình; chọn là máy chủ trừ ngay, Cần thanh toán và thanh đơn đổi theo hoá đơn; bỏ thì về số cũ; máy chủ từ chối thì nói lý do, màn ở lại', async () => {
  let bill = {khoa: 'b1', tong: 185000};
  const tt = () => ({ok: 1, trang_thai: 'Đã nhận', nhan_luc: '10:02', luc: '10:00', tam_tinh: 185000, bill,
    mon: [{ten: 'Trà Hoa Lài', sl: 2, tc: [], gia: 45000, tien: 90000}, {ten: 'Mousse Chanh Dây', sl: 1, tc: [], gia: 95000, tien: 95000}]});
  const {goc, vet, mang, chayHen} = await moTrang({tt});
  await bam(nutThem(goc).find(n => n.props['data-them'] === 'BAWC00115'));
  await bam(theoId(goc, 'gbXemGio'));
  await bam(theoId(goc, 'gbGoi'));
  await chayHen();
  let dangNhap = 0, chonCo = null;
  const DS = [{loai: 'ma', ma: 'VC-8K2Q', nhom: 'vi', ten: 'Giảm 10% hoá đơn', phu: 'Mã VC-8K2Q · hạn 30/11', giam: 18500, ly_do: '', dung_duoc: 1},
    {loai: 'ctkm', ma: 'CTKM-HH', nhom: 'ctkm', ten: 'Happy hour trà', phu: 'Giảm 20% đồ uống', giam: 0, ly_do: 'ngoài khung giờ 15:00 - 17:00', dung_duoc: 0}];
  mang['vagabond.uu_dai_ban.ds'] = () => (dangNhap ? {ok: 1, dang_nhap: 1, sdt: '0909 *** 412', co_hoa_don: 1, chon: chonCo, ds: DS} : {ok: 1, dang_nhap: 0});
  mang['vagabond.thanh_vien.gui_ma'] = () => ({ok: 1, song_giay: 300});
  mang['vagabond.thanh_vien.xac_thuc'] = th => (th.ma === '482913' ? (dangNhap = 1, {ok: 1}) : {ok: 0, ly_do: 'ma_khong_dung'});
  await bam(theoId(goc, 'gbBarDonChu'));
  const o = chu(theoId(goc, 'gbUdO'));
  /* v677 (anh Việt duyệt 20/11/2026): chưa đăng nhập thì thẻ The Vagabond Club mời
     đăng nhập Zalo, cùng một cửa cho tích điểm và ưu đãi. */
  const club = chu(theoId(goc, 'gbClub'));
  dung('thẻ Club mời đăng nhập: ' + club, o === 'Đăng nhập thành viên' && club.includes('Tích điểm cho hoá đơn này') && club.includes('Đăng nhập bằng mã Zalo hoặc WhatsApp'));
  await bam(theoId(goc, 'gbUdO'));
  dung('màn ưu đãi mở, Đơn của bàn đóng', String(theoId(goc, 'gbUd').props.class).includes('open') && !String(theoId(goc, 'gbDonBan').props.class).includes('open'));
  dung('bước số điện thoại', theoId(goc, 'gb-ud-sdt') && theoId(goc, 'gbUdGuiMa') && !theoId(goc, 'gb-ud-ma'));
  /* v767: nút Nhận mã qua WhatsApp đứng cạnh nút Zalo. */
  la('hai nút nhận mã', [chu(theoId(goc, 'gbUdGuiMa')), chu(theoId(goc, 'gbUdGuiMaWa'))], ['Nhận mã qua Zalo', 'Nhận mã qua WhatsApp']);
  go(theoId(goc, 'gb-ud-sdt'), '0909 123 412');
  await cho();
  await bam(theoId(goc, 'gbUdGuiMa'));
  la('gửi mã qua cửa Thành viên, số chỉ còn chữ số, kênh Zalo khách bấm', vet.filter(x => x[1] === 'vagabond.thanh_vien.gui_ma').map(x => [x[0], x[2]]), [['POST', {sdt: '0909123412', kenh: 'zalo'}]]);
  dung('bước nhập mã, có Sửa số', theoId(goc, 'gb-ud-ma') && theoId(goc, 'gbUdXacMinh') && theoId(goc, 'gbUdSuaSo'));
  dung('báo đã gửi', chu(theoId(goc, 'gbUdBao')).includes('Đã gửi mã qua Zalo'));
  go(theoId(goc, 'gb-ud-ma'), '482910');
  await cho();
  await bam(theoId(goc, 'gbUdXacMinh'));
  dung('mã sai: ' + chu(theoId(goc, 'gbUdLoi')), chu(theoId(goc, 'gbUdLoi')).includes('Mã chưa đúng'));
  go(theoId(goc, 'gb-ud-ma'), '482913');
  await cho();
  await bam(theoId(goc, 'gbUdXacMinh'));
  la('xác minh đúng số đúng mã', vet.filter(x => x[1] === 'vagabond.thanh_vien.xac_thuc').map(x => x[2]).pop(), {sdt: '0909123412', ma: '482913'});
  const k = tim(theoId(goc, 'gbUd'), n => n.props['data-ud']);
  la('ví trước, chương trình sau', k.map(n => n.props['data-ud']), ['ma:VC-8K2Q', 'ctkm:CTKM-HH']);
  la('chọn sẵn mã giảm nhiều nhất dùng được', k.map(n => n.props['aria-pressed']), ['true', 'false']);
  dung('chương trình ngoài giờ mờ, không bấm được, có lý do', k[1].props.disabled && chu(k[1]).includes('ngoài khung giờ 15:00 - 17:00'));
  dung('thẻ số giảm', chu(k[0]).includes('Giảm 18.500 đ'));
  dung('đầu màn có số che', chu(theoId(goc, 'gbUd')).includes('Số 0909 *** 412'));
  /* Máy chủ từ chối (số khác cùng bàn đã chọn): báo đúng câu, màn ở lại. */
  mang['vagabond.uu_dai_ban.chon'] = () => ({ok: 0, cau: 'Bàn đã dùng ưu đãi của số 0912 *** 111. Mỗi hoá đơn một ưu đãi.'});
  await bam(theoId(goc, 'gbUdDung'));
  dung('từ chối có lý do', chu(theoId(goc, 'gbUdLoi')).includes('0912 *** 111') && String(theoId(goc, 'gbUd').props.class).includes('open'));
  mang['vagabond.uu_dai_ban.chon'] = th => { bill = {khoa: 'b1', tong: 166500, ud: {ten: 'Giảm 10% hoá đơn', giam: 18500, ly_do: '', sdt: '0909 *** 412'}};
    chonCo = {ten: 'Giảm 10% hoá đơn', giam: 18500}; return {ok: 1, chon: chonCo, tong: 166500}; };
  await bam(theoId(goc, 'gbUdDung'));
  la('gửi đúng bàn, đúng ưu đãi', vet.filter(x => x[1] === 'vagabond.uu_dai_ban.chon').map(x => [x[0], x[2]]).pop(),
    ['POST', {diem: 'TCV', ban: 5, k: K, loai: 'ma', ma: 'VC-8K2Q'}]);
  dung('về lại Đơn của bàn', String(theoId(goc, 'gbDonBan').props.class).includes('open') && !String(theoId(goc, 'gbUd').props.class).includes('open'));
  dung('hoá đơn của bàn trước ưu đãi', chu(theoId(goc, 'gbHoaDonBan')).includes('185.000 đ'));
  dung('dòng ưu đãi đã trừ', chu(theoId(goc, 'gbUdTru')).includes('- 18.500 đ'));
  const tong = chu(theoId(goc, 'gbTongBan'));
  dung('Cần thanh toán 166.500 đ: ' + tong, tong.includes('Cần thanh toán166.500 đ'));
  dung('nút Thanh toán theo số mới', chu(theoId(goc, 'gbDonTra')).includes('166.500 đ'));
  const o2 = chu(theoId(goc, 'gbUdO'));
  dung('ô Ưu đãi đã chọn: ' + o2, o2.includes('Giảm 10% hoá đơn') && o2.includes('Đã trừ 18.500 đ') && o2.includes('Đổi'));
  await bam(theoId(goc, 'gbUd').con[0] && tim(theoId(goc, 'gbUd'), n => n.props.class === 'gb-x')[0]);
  await bam(tim(theoId(goc, 'gbDonBan'), n => n.props.class === 'gb-x')[0]);
  dung('thanh đơn theo số mới', chu(theoId(goc, 'gbBarDon')).includes('Bàn 5 · 166.500 đ'));
  /* Quầy bớt món dưới mức: máy chủ giữ lựa chọn, giảm 0 kèm lý do. */
  bill = {khoa: 'b1', tong: 90000, ud: {ten: 'Giảm 10% hoá đơn', giam: 0, ly_do: 'hoá đơn chưa đủ 150.000 đ', sdt: '0909 *** 412'}};
  await bam(theoId(goc, 'gbBarDonChu'));
  dung('chưa trừ kèm lý do', chu(theoId(goc, 'gbUdO')).includes('Chưa trừ: hoá đơn chưa đủ 150.000 đ') && !theoId(goc, 'gbUdTru'));
  /* Bỏ ưu đãi. */
  bill = {khoa: 'b1', tong: 166500, ud: {ten: 'Giảm 10% hoá đơn', giam: 18500, ly_do: '', sdt: '0909 *** 412'}};
  await chayHen();
  mang['vagabond.uu_dai_ban.bo'] = () => { bill = {khoa: 'b1', tong: 185000}; chonCo = null; return {ok: 1, tong: 185000}; };
  await bam(theoId(goc, 'gbUdO'));
  await bam(theoId(goc, 'gbUdBo'));
  la('bỏ qua đúng cửa', vet.filter(x => x[1] === 'vagabond.uu_dai_ban.bo').map(x => [x[0], x[2]]).pop(), ['POST', {diem: 'TCV', ban: 5, k: K}]);
  dung('về 185.000 đ, không còn dòng ưu đãi', chu(theoId(goc, 'gbTongBan')).includes('Cần thanh toán185.000 đ') && !theoId(goc, 'gbUdTru'));
  dung('ô Ưu đãi mời chọn lại', chu(theoId(goc, 'gbUdO')).includes('Chọn'));
});

await ca('v677 tích điểm tại bàn (Dễ báo 20/11/2026, anh Việt chọn A): đã đăng nhập Zalo thì mở Đơn của bàn là tự gắn số vào hoá đơn bàn còn đứng tên khách chung, chip Đã gắn, Thanh toán ghi tích điểm cho số đó; bàn chưa có hoá đơn thì chờ, quầy nhận món là tự gắn; hoá đơn của số khác thì báo, không gửi; gắn lỗi thì có nút thử lại', async () => {
  let tt1 = 'Chờ nhận';
  const tt = () => ({ok: 1, trang_thai: tt1, nhan_luc: '10:02', luc: '10:00', tam_tinh: 95000, bill: tt1 === 'Đã nhận' ? {khoa: 'b1', tong: 95000} : null,
    mon: [{ten: 'Mousse Chanh Dây', sl: 1, tc: [], gia: 95000, tien: 95000}]});
  const {goc, vet, mang, chayHen} = await moTrang({tt});
  await bam(nutThem(goc).find(n => n.props['data-them'] === 'BAWC00115'));
  await bam(theoId(goc, 'gbXemGio'));
  await bam(theoId(goc, 'gbGoi'));
  await chayHen();
  let tv = 'cho', ganTra = {ok: 1, tv: {trang_thai: 'gan', sdt: '0909 *** 412'}};
  mang['vagabond.uu_dai_ban.ds'] = () => ({ok: 1, dang_nhap: 1, sdt: '0909 *** 412', co_hoa_don: tv === 'cho' ? 0 : 1, chon: null, ds: [], tv: {trang_thai: tv, sdt: '0909 *** 412'}});
  mang['vagabond.tich_diem_ban.gan'] = () => ganTra;
  const gan = () => vet.filter(x => x[1] === 'vagabond.tich_diem_ban.gan');
  await bam(theoId(goc, 'gbBarDonChu'));
  await cho();
  const c1 = chu(theoId(goc, 'gbClub'));
  dung('chờ quầy: ' + c1, c1.includes('0909 *** 412') && c1.includes('Quầy nhận món xong') && c1.includes('Chờ quầy'));
  la('chưa gửi gắn', gan().length, 0);
  /* Quầy nhận món: nhịp hỏi trạng thái thấy lượt đã nhận thì hỏi lại ưu đãi, hoá đơn còn trống là tự gắn. */
  tt1 = 'Đã nhận'; tv = 'trong';
  await chayHen();
  await cho();
  la('tự gắn đúng bàn', gan().map(x => [x[0], x[2]]), [['POST', {diem: 'TCV', ban: 5, k: K}]]);
  const c2 = chu(theoId(goc, 'gbClub'));
  dung('đã gắn: ' + c2, c2.includes('Đã gắn') && c2.includes('đang tích điểm cho số này') && c2.includes('Điểm vào tài khoản khi quầy chốt bill'));
  dung('thẻ sáng', String(theoId(goc, 'gbClub').props.class).includes('gan'));
  await bam(theoId(goc, 'gbDonTra'));
  dung('Thanh toán ghi tích điểm', chu(theoId(goc, 'gbTraTich')).includes('Tích điểm cho 0909 *** 412'));
  await bam(tim(theoId(goc, 'gbTra'), n => n.props.class === 'gb-x')[0]);
  /* Mở lại Đơn: máy chủ báo đã gắn thì không gửi lại. */
  tv = 'gan';
  await bam(theoId(goc, 'gbBarDonChu'));
  await cho();
  la('không gửi lại', gan().length, 1);
  await bam(tim(theoId(goc, 'gbDonBan'), n => n.props.class === 'gb-x')[0]);
  /* Hoá đơn của số khác: báo, không gửi. */
  tv = 'khac';
  await bam(theoId(goc, 'gbBarDonChu'));
  await cho();
  const c3 = chu(theoId(goc, 'gbClub'));
  dung('số khác: ' + c3, c3.includes('Số khác') && c3.includes('một số khác') && !theoId(goc, 'gbTraTich') && !theoId(goc, 'gbTvGan'));
  la('vẫn một lần gửi', gan().length, 1);
  await bam(tim(theoId(goc, 'gbDonBan'), n => n.props.class === 'gb-x')[0]);
  /* Gắn lỗi: câu của máy chủ, nút thử lại; thử lại được thì Đã gắn. */
  tv = 'trong'; ganTra = {ok: 0, cau: 'Số này cần quầy đối chiếu hồ sơ trước khi tích điểm. Quý khách báo nhân viên giúp.'};
  await bam(theoId(goc, 'gbBarDonChu'));
  await cho();
  dung('lỗi có câu', chu(theoId(goc, 'gbTvLoi')).includes('đối chiếu hồ sơ') && theoId(goc, 'gbTvGan'));
  ganTra = {ok: 1, tv: {trang_thai: 'gan', sdt: '0909 *** 412'}};
  await bam(theoId(goc, 'gbTvGan'));
  dung('thử lại được', chu(theoId(goc, 'gbClub')).includes('Đã gắn') && !theoId(goc, 'gbTvLoi') && !theoId(goc, 'gbTvGan'));
  la('ba lần gửi', gan().length, 3);
});

await ca('v1114 khách tự dùng điểm tại bàn (anh Việt 27/12/2026): số đã gắn thì thẻ Club có ô Điểm tích lũy; bấm Dùng là máy chủ trừ, không gửi số điểm, Cần thanh toán giảm, có dòng đã trừ; bấm Bỏ thì về số cũ; máy chủ từ chối thì nói lý do; không đủ mức thì mờ; hoá đơn số khác thì ẩn', async () => {
  let bill = {khoa: 'b1', tong: 185000}, the = {so_du: 120000, toi_da: 92500, da_tru: 0, tien: 92500, ly_do: ''}, tv = 'trong';
  const tt = () => ({ok: 1, trang_thai: 'Đã nhận', nhan_luc: '10:02', luc: '10:00', tam_tinh: 185000, bill, mon: [{ten: 'Mousse Chanh Dây', sl: 1, tc: [], gia: 185000, tien: 185000}]});
  const {goc, vet, mang, chayHen, kho} = await moTrang({tt});
  await bam(nutThem(goc).find(n => n.props['data-them'] === 'BAWC00115'));
  await bam(theoId(goc, 'gbXemGio'));
  await bam(theoId(goc, 'gbGoi'));
  await chayHen();
  mang['vagabond.uu_dai_ban.ds'] = () => ({ok: 1, dang_nhap: 1, sdt: '0909 *** 412', co_hoa_don: 1, chon: null, ds: [], tv: {trang_thai: tv, sdt: '0909 *** 412'}, diem: tv === 'gan' ? the : null});
  mang['vagabond.tich_diem_ban.gan'] = () => ({ok: 1, tv: {trang_thai: 'gan', sdt: '0909 *** 412'}, diem: the});
  mang['vagabond.tich_diem_ban.dung_diem'] = () => ({ok: 0, cau: 'Hoá đơn chưa đủ mức để dùng điểm.', diem: the});
  const cua = x => vet.filter(y => y[1] === 'vagabond.tich_diem_ban.' + x).map(y => [y[0], y[2]]);
  const dongDon = () => bam(tim(theoId(goc, 'gbDonBan'), n => n.props.class === 'gb-x')[0]);
  await bam(theoId(goc, 'gbBarDonChu'));
  await cho();
  const o1 = chu(theoId(goc, 'gbDiem'));
  dung('vừa gắn số là có ô điểm: ' + o1, o1.includes('Điểm tích lũy: 120.000') && o1.includes('Dùng 92.500 điểm, giảm 92.500 đ') && !theoId(goc, 'gbDiem').props.disabled);
  la('chưa bấm thì chưa trừ', cua('dung_diem').length, 0);
  await bam(theoId(goc, 'gbDiem'));
  dung('từ chối có lý do', chu(theoId(goc, 'gbDiemLoi')).includes('chưa đủ mức') && !theoId(goc, 'gbDiemTru'));
  mang['vagabond.tich_diem_ban.dung_diem'] = () => { bill = {khoa: 'b1', tong: 92500, diem: 92500}; the = {so_du: 27500, toi_da: 0, da_tru: 92500, tien: 92500, ly_do: ''}; return {ok: 1, diem: the, tong: 92500}; };
  await bam(theoId(goc, 'gbDiem'));
  la('chỉ gửi bàn, không gửi số điểm', cua('dung_diem').pop(), ['POST', {diem: 'TCV', ban: 5, k: K}]);
  const tong = chu(theoId(goc, 'gbTongBan'));
  dung('trừ vào tổng: ' + tong, tong.includes('Cần thanh toán92.500 đ') && chu(theoId(goc, 'gbDiemTru')).includes('- 92.500 đ') && chu(theoId(goc, 'gbHoaDonBan')).includes('185.000 đ'));
  dung('nút Thanh toán theo số mới', chu(theoId(goc, 'gbDonTra')).includes('92.500 đ'));
  const o2 = chu(theoId(goc, 'gbDiem'));
  dung('đang dùng: ' + o2, o2.includes('Đang dùng 92.500 điểm') && o2.includes('Bỏ') && !theoId(goc, 'gbDiemLoi'));
  mang['vagabond.tich_diem_ban.bo_diem'] = () => { bill = {khoa: 'b1', tong: 185000}; the = {so_du: 120000, toi_da: 92500, da_tru: 0, tien: 92500, ly_do: ''}; return {ok: 1, diem: the, tong: 185000}; };
  await bam(theoId(goc, 'gbDiem'));
  la('bỏ đúng cửa', cua('bo_diem'), [['POST', {diem: 'TCV', ban: 5, k: K}]]);
  dung('về số cũ', chu(theoId(goc, 'gbTongBan')).includes('Cần thanh toán185.000 đ') && !theoId(goc, 'gbDiemTru'));
  /* Mất mạng: máy chủ có thể đã trừ, trang đọc lại rồi mới cho bấm tiếp. */
  tv = 'gan';
  mang['vagabond.tich_diem_ban.dung_diem'] = () => { bill = {khoa: 'b1', tong: 92500, diem: 92500}; the = {so_du: 27500, toi_da: 0, da_tru: 92500, tien: 92500, ly_do: ''}; throw new Error('mất mạng'); };
  await bam(theoId(goc, 'gbDiem'));
  await cho();
  dung('đọc lại thấy đã trừ', chu(theoId(goc, 'gbDiem')).includes('Đang dùng 92.500 điểm'));
  await dongDon();
  /* Lượt đọc ưu đãi gửi trước lúc bấm Bỏ mà về sau: không đè số mới. */
  const dsCu = mang['vagabond.uu_dai_ban.ds'];
  let traMuon;
  const cu = dsCu();
  mang['vagabond.uu_dai_ban.ds'] = () => new Promise(r => { traMuon = () => r(cu); });
  await bam(theoId(goc, 'gbBarDonChu'));
  await bam(theoId(goc, 'gbDiem'));
  traMuon(); await cho();
  dung('giữ số sau khi bỏ: ' + chu(theoId(goc, 'gbDiem')), chu(theoId(goc, 'gbDiem')).includes('Điểm tích lũy: 120.000'));
  mang['vagabond.uu_dai_ban.ds'] = dsCu;
  /* Đang dùng điểm mà chọn thêm ưu đãi: máy chủ áp luôn, trả phần điểm vượt mức; màn theo số máy chủ và nói rõ. */
  bill = {khoa: 'b1', tong: 92500, diem: 92500}; the = {so_du: 27500, toi_da: 0, da_tru: 92500, tien: 92500, ly_do: ''};
  mang['vagabond.uu_dai_ban.ds'] = () => Object.assign(dsCu(), {ds: [{loai: 'ma', ma: 'VC-8K2Q', nhom: 'vi', ten: 'Giảm 10% hoá đơn', phu: '', giam: 18500, ly_do: '', dung_duoc: 1}]});
  mang['vagabond.uu_dai_ban.chon'] = () => { bill = {khoa: 'b1', tong: 83250, diem: 83250, ud: {ten: 'Giảm 10% hoá đơn', giam: 18500, ly_do: '', sdt: '0909 *** 412'}};
    the = {so_du: 36750, toi_da: 0, da_tru: 83250, tien: 83250, ly_do: ''}; return {ok: 1, chon: {ten: 'Giảm 10% hoá đơn', giam: 18500}, tong: 83250, tra_diem: 9250, diem: the}; };
  await dongDon();
  await bam(theoId(goc, 'gbBarDonChu'));
  await cho();
  await bam(theoId(goc, 'gbUdO'));
  await cho();
  await bam(theoId(goc, 'gbUdDung'));
  dung('điểm hạ theo máy chủ: ' + chu(theoId(goc, 'gbDiem')), chu(theoId(goc, 'gbDiem')).includes('Đang dùng 83.250 điểm') && chu(theoId(goc, 'gbTongBan')).includes('Cần thanh toán83.250 đ'));
  dung('nói rõ đã trả lại điểm', kho.S.toast.chu.includes('Phần điểm vượt mức đã trả lại'));
  await dongDon();
  bill = {khoa: 'b1', tong: 185000}; the = {so_du: 0, toi_da: 0, da_tru: 0, tien: 0, ly_do: 'Quý khách chưa có điểm để dùng.'};
  await bam(theoId(goc, 'gbBarDonChu'));
  await cho();
  dung('không có điểm thì mờ kèm lý do', theoId(goc, 'gbDiem').props.disabled && chu(theoId(goc, 'gbDiem')).includes('chưa có điểm'));
  await dongDon();
  tv = 'khac';
  await bam(theoId(goc, 'gbBarDonChu'));
  await cho();
  dung('hoá đơn của số khác thì ẩn', !theoId(goc, 'gbDiem'));
});

await ca('v643 ưu đãi tại bàn phép thuần: Cần thanh toán = hoá đơn sau ưu đãi + lượt chưa vào hoá đơn; chọn sẵn; số điện thoại; câu lỗi đăng nhập', async () => {
  const K4 = await import('../../../public/web_vue/banh/kho-goi-ban.js');
  const d = (ma, tt, tam, bill, hoi) => ({ma, tt: {trang_thai: tt, tam_tinh: tam, bill, hoi, mon: []}});
  const r = K4.tomDon([d('A', 'Đã nhận', 185000, {khoa: 'b1', tong: 166500, ud: {ten: 'X', giam: 18500}}, 2), d('B', 'Chờ nhận', 40000, null, 3)]);
  la('hoá đơn trước ưu đãi, giảm, cần trả', [r.hoaDon, r.giamUd, r.ngoaiHoaDon, r.canTra, r.uuDai.ten], [185000, 18500, 40000, 206500, 'X']);
  const r2 = K4.tomDon([d('A', 'Đã nhận', 185000, {khoa: 'b1', tong: 185000}, 2)]);
  la('không ưu đãi thì như cũ', [r2.hoaDon, r2.giamUd, r2.canTra, r2.uuDai], [185000, 0, 185000, null]);
  la('ưu đãi theo lần hỏi mới nhất', K4.tomDon([d('A', 'Đã nhận', 1, {khoa: 'b1', tong: 166500, ud: {giam: 18500}}, 5), d('B', 'Đã nhận', 1, {khoa: 'b1', tong: 185000}, 2)]).canTra, 166500);
  la('chọn sẵn', [K4.chonSanUd([{loai: 'ma', ma: 'A', giam: 1, dung_duoc: 1}, {loai: 'ctkm', ma: 'B', giam: 5, dung_duoc: 1}, {loai: 'ma', ma: 'C', giam: 9, dung_duoc: 0}]),
    K4.chonSanUd([{loai: 'ma', ma: 'A', ten: 'Đang dùng', giam: 1, dung_duoc: 1}, {loai: 'ctkm', ma: 'B', giam: 5, dung_duoc: 1}], {ten: 'Đang dùng'}), K4.chonSanUd([], null)],
    ['ctkm:B', 'ma:A', '']);
  la('số điện thoại', ['0909 123 412', '+84909123412', '12345', ''].map(K4.soDt), ['0909123412', '84909123412', '', '']);
  la('mỗi lý do đăng nhập có câu', K4.LY_DO_DN.every(x => K4.cauDn(x, t).length > 5), true);
  la('lý do lạ không câu', K4.cauDn('khac', t), '');
});

await ca('v655, đổi 31/12/2026: bánh chia mục theo nhóm món (Bánh lạnh, Bánh nướng, Bánh khô trước, nhóm khác sau), đồ uống giữ thứ tự menu quản lý xếp', async () => {
  const st = JSON.parse(JSON.stringify(STORE3));
  st.quay[0].mon = [{ma: 'B1', ten: 'Canelé', gia: 65000, con: 4, nhom: 'Bánh nướng'}, {ma: 'B2', ten: 'Mousse Chanh Dây', gia: 95000, con: 2, nhom: 'Bánh lạnh'},
    {ma: 'B3', ten: 'Entremet Xoài', gia: 120000, con: 1, nhom: 'Entremets'}, {ma: 'B4', ten: 'Cookie', gia: 45000, con: 6, nhom: 'Bánh khô'},
    {ma: 'B5', ten: 'Tart Chanh', gia: 85000, con: 3, nhom: 'Bánh lạnh'}];
  const {goc} = await moTrang2({store: st});
  la('các mục', mucBay(goc), ['Trà sữa: NUTR00031', 'Bánh lạnh: B2, B5', 'Bánh nướng: B1', 'Bánh khô: B4', 'Entremets: B3', 'Cà phê: NUCF00003']);
  la('hàng nhóm cùng thứ tự', nhom(goc), ['Trà sữa', 'Bánh lạnh', 'Bánh nướng', 'Bánh khô', 'Entremets', 'Cà phê']);
});

/* 31/12/2026 (anh Việt: trang quét QR phải nhìn như app đồ ăn). */
const uong = (ma, ten, them = {}) => ({ma, ten, gia: 65000, anh: '/files/' + ma + '.jpg', nhom_goc: 'Cà phê', tc: [], tp: [], ...them});
await ca('O2O phép thuần: ly đá và ly nóng cùng món gộp một thẻ, mã riêng giữ nguyên; khác nhóm menu, trùng nhiệt độ hay bánh thì không gộp; tên bỏ đuôi Đá, Nóng', async () => {
  const g = ds => gomNhiet(gomSize(ds.map(x => ({...x, loai: x.loai || 'nuoc'}))));
  la('nhận đuôi tên', ['Latte, Đá/Iced', 'Latte, Nóng/Hot', 'Latte (nóng)', 'Kombucha', 'Đá Me Hot Dog', 'Bánh nóng giòn'].map(nhietCua), ['da', 'nong', 'nong', '', '', '']);
  const [a, ...du] = g([uong('N', 'Cà Phê Latte, Nóng/Hot', {gia: 60000}), uong('D', 'Cà Phê Latte, Đá/Iced')]);
  la('một thẻ, đá trước', [a.ten, a.ma, a.gia, a.bienThe.map(b => b.nhiet + ':' + b.ma + ':' + b.gia), du.length], ['Cà Phê Latte', 'D', 60000, ['da:D:65000', 'nong:N:60000'], 0]);
  la('ảnh theo từng loại', a.bienThe.map(b => b.anh), ['/files/D.jpg', '/files/N.jpg']);
  la('chỉ có đá: vẫn bỏ đuôi và còn nhãn', g([uong('D', 'Cold Brew, Đá/Iced')]).map(m => [m.ten, cacNhiet(m)]), [['Cold Brew', ['da']]]);
  la('hai nhóm menu khác nhau: hai thẻ', g([uong('N', 'Latte, Nóng/Hot', {nhom_hien: 'x'}), uong('D', 'Latte, Đá/Iced', {nhom_hien: 'y'})]).length, 2);
  la('hai mã trùng tên, cùng đá: không nuốt mã nào', g([uong('D1', 'Latte, Đá/Iced'), uong('D2', 'Latte, Đá/Iced')]).flatMap(m => m.bienThe.map(b => b.ma)).sort(), ['D1', 'D2']);
  la('bánh giữ nguyên', gomNhiet([{loai: 'banh', ma: 'B', ten: 'Bánh Nóng'}]), [{loai: 'banh', ma: 'B', ten: 'Bánh Nóng'}]);
});

await ca('O2O phép thuần: Được gọi nhiều theo đúng thứ tự máy chủ đếm, chỉ món có ảnh, dưới 3 món thì không bày; món vẫn còn ở nhóm của nó; đang tìm thì một khối kết quả', async () => {
  const m = (ma, x = {}) => ({ma, ten: ma, loai: 'nuoc', nhomTen: 'Trà', anh: '/' + ma, bienThe: [{ma}], ...x});
  const mon = [m('A'), m('B'), m('C', {bienThe: [{ma: 'C'}, {ma: 'C2'}]}), m('D', {anh: ''}), {ma: 'K', loai: 'combo', ten: 'K', anh: '/k', bienThe: [{ma: 'K'}]}];
  const bay = (hot, x = {}) => khoiO2O({mon, ...x}, hot, t).map(k => k.k + ':' + k.mon.map(y => y.ma).join(','));
  la('thứ tự theo máy chủ, mã nóng C2 tính cho thẻ C', bay(['C2', 'D', 'K', 'B', 'LA', 'A']), ['hot:C,B,A', 'combo:K', 'n:Trà:A,B,C,D']);
  la('hai món thì thôi', bay(['A', 'B']), ['combo:K', 'n:Trà:A,B,C,D']);
  la('máy chủ bản cũ không gửi', bay(undefined), ['combo:K', 'n:Trà:A,B,C,D']);
  la('đang tìm', bay(['A', 'B', 'C'], {tim: 'x'}), ['tim:A,B,C,D,K']);
  la('chưa có quầy', khoiO2O(null, [], t), []);
});

await ca('O2O: chọn Nóng thì gửi đúng mã ly nóng; bộ đếm trên thẻ cộng cả hai loại, nút trừ bớt loại vừa thêm; bánh hết số còn thì không thêm được; chạm ảnh ngoài giờ vẫn xem được mà không thêm được', async () => {
  const st = JSON.parse(JSON.stringify(STORE3)), q = st.quay[0];
  delete q.nhom_menu; q.topping = [];
  q.do_uong = [uong('DA', 'Cà Phê Latte, Đá/Iced', {tc: [{nhom: 'Lượng đá', lua_chon: ['Bình thường', 'Ít đá'], mac_dinh: 'Bình thường'}]}), uong('NG', 'Cà Phê Latte, Nóng/Hot', {gia: 60000})];
  const {goc, kho, vet} = await moTrang2({store: st});
  const G = kho.goiBan.G, the = ma => tim(goc, n => n.props['data-ma'] === ma)[0], dem = ma => chu(tim(the(ma), n => n.the === 'b')[0]);
  const chon = async ma => { await bam(nutThem(goc).find(n => n.props['data-them'] === 'DA')); await bam(tim(goc, n => n.props['data-size'] === ma)[0]); await bam(theoId(goc, 'gbThemLy')); };
  await bam(nutThem(goc).find(n => n.props['data-them'] === 'DA'));
  dung('bảng ghi Đá hay nóng, mở ra ở Đá, ảnh ly đá', chu(theoId(goc, 'gbSize')).includes('Đá hay nóng') && tim(theoId(goc, 'gbChon'), n => n.the === 'img')[0].props.src === '/files/DA.jpg');
  await bam(tim(goc, n => n.props['data-size'] === 'NG')[0]);
  la('chọn Nóng: đổi ảnh, đổi giá, bỏ Lượng đá', [tim(theoId(goc, 'gbChon'), n => n.the === 'img')[0].props.src, chu(theoId(goc, 'gbGiaChon')), tim(theoId(goc, 'gbChon'), n => n.props['data-tc']).length], ['/files/NG.jpg', '60.000 đ', 0]);
  await bam(theoId(goc, 'gbThemLy'));
  await chon('DA'); await chon('NG');
  la('giỏ', G.gio.map(x => [x.ma, x.ten, x.sl]), [['NG', 'Cà Phê Latte, Nóng', 2], ['DA', 'Cà Phê Latte, Đá', 1]]);
  la('bộ đếm', dem('DA'), '3');
  await bam(tim(goc, n => n.props['data-bot'] === 'DA')[0]);
  la('nút trừ: bớt dòng cuối giỏ', G.gio.map(x => [x.ma, x.sl]), [['NG', 2]]);
  const plus = () => nutThem(goc).find(n => n.props['data-them'] === 'BAWC00115');
  for (let i = 0; i < 4; i++) await bam(plus());
  la('bánh còn 3: dừng ở 3', [dem('BAWC00115'), kho.S.toast.chu.includes('chỉ còn 3')], ['3', true]);
  await bam(tim(the('BAWC00115'), n => n.props.class === 'oo-anh')[0]);
  await bam(theoId(goc, 'gbThemLy'));
  la('mở từ ảnh cũng không vượt số còn', dem('BAWC00115'), '3');
  G.chon = null; await cho();
  await bam(theoId(goc, 'gbXemGio')); await bam(theoId(goc, 'gbGoi'));
  la('gửi đúng mã ly nóng, không kèm giá', JSON.parse(vet.filter(x => x[1] === 'vagabond.goi_mon_ban.goi')[0][2].mon)[0], {ma: 'NG', sl: 2, tc: {}});
  const dong = await moTrang2({store: st, mo: {ok: 1, diem: 'TCV', ten: 'District 1', ban: 5, mo_cua: 0, gio: '7:00 - 22:00'}});
  await bam(tim(dong.goc, n => n.props.class === 'oo-anh')[0]);
  dung('ngoài giờ: xem được món', String(theoId(dong.goc, 'gbChon').props.class).includes('open'));
  dung('ngoài giờ: không có nút thêm, gọi thẳng hàm cũng không vào giỏ', !theoId(dong.goc, 'gbThemLy') && (dong.kho.goiBan.xongChon(), dong.kho.goiBan.G.gio.length === 0));
});

await ca('O2O (Codex #1333): tìm được theo loại đá, nóng dù thẻ đã gộp, mở ra đúng loại đang tìm; đủ 20 ly đá vẫn gọi thêm được ly nóng; bộ tăng số lượng theo đúng loại đang chọn', async () => {
  const st = JSON.parse(JSON.stringify(STORE3)), q = st.quay[0];
  delete q.nhom_menu; q.topping = [];
  q.do_uong = [uong('DA', 'Cà Phê Latte, Đá/Iced'), uong('NG', 'Cà Phê Latte, Nóng/Hot'), uong('CB', 'Cold Brew, Đá/Iced')];
  const {goc, kho} = await moTrang2({store: st});
  const G = kho.goiBan.G, gb = kho.goiBan, ds = () => tim(goc, n => n.the === 'article' && n.props['data-ma']).map(n => n.props['data-ma']);
  const them = async (ma, sl) => { await bam(nutThem(goc).find(n => n.props['data-them'] === 'DA')); await bam(tim(goc, n => n.props['data-size'] === ma)[0]); for (let i = 1; i < sl; i++) gb.doiSlChon(1); const so = G.chon.sl; await bam(theoId(goc, 'gbThemLy')); return so; };
  kho.S.timQuay = 'latte nong'; await cho();
  la('tìm latte nóng', ds(), ['DA']);
  await bam(nutThem(goc).find(n => n.props['data-them'] === 'DA'));
  la('mở ra ở Nóng', G.chon.bt.ma, 'NG');
  G.chon = null; kho.S.timQuay = 'nóng'; await cho();
  la('tìm nóng', ds(), ['DA']);
  kho.S.timQuay = ''; await cho();
  la('20 ly đá', [await them('DA', 25), G.chon], [20, null]);
  la('thêm 3 ly nóng', [await them('NG', 3), G.chon], [3, null]);
  la('giỏ', G.gio.map(x => x.ma + ':' + x.sl), ['DA:20', 'NG:3']);
  await bam(nutThem(goc).find(n => n.props['data-them'] === 'DA'));
  await bam(tim(goc, n => n.props['data-size'] === 'NG')[0]);
  for (let i = 0; i < 25; i++) gb.doiSlChon(1);
  la('nóng còn thêm tối đa 17', G.chon.sl, 17);
  await bam(tim(goc, n => n.props['data-size'] === 'DA')[0]);
  la('đổi sang đá đã đủ: số lượng về 1', G.chon.sl, 1);
  await bam(theoId(goc, 'gbThemLy'));
  la('đá đã đủ 20 thì không thêm', G.gio.map(x => x.ma + ':' + x.sl), ['DA:20', 'NG:3']);
  await bam(tim(goc, n => n.props['data-size'] === 'NG')[0]);
  for (let i = 0; i < 25; i++) gb.doiSlChon(1);
  await bam(theoId(goc, 'gbThemLy'));
  la('đủ cả hai', G.gio.map(x => x.ma + ':' + x.sl), ['DA:20', 'NG:20']);
  await bam(nutThem(goc).find(n => n.props['data-them'] === 'DA'));
  la('hết chỗ cho mọi loại thì báo, không mở bảng', [G.chon, kho.S.toast.chu.includes('tối đa 20 ly')], [null, true]);
});

await ca('O2O: giỏ tại bàn có gợi ý Uống kèm từ món bán tại bàn, bấm + vào giỏ ngay; tắt gợi ý trong Cài đặt thì không hiện; không có khối miễn phí giao', async () => {
  const st = JSON.parse(JSON.stringify(STORE2)), q = st.quay[0];
  q.topping = [];
  q.do_uong = [uong('CHAI', 'Kombucha', {khong_pha: 1}), uong('GIAO', 'Nước chỉ bán giao', {khong_pha: 1, tai_ban: 0, giao: 1})];
  const {goc, kho, mang} = await moTrang2({store: st});
  const G = kho.goiBan.G;
  mang['vagabond.goi_y_mua.cap_quay'] = () => ({bat: 1, toi_da: 4, nguong: 3, thanh_mien_phi: 1, mien_phi_tu: 500000, cap: [], ly_do_nhom: {}});
  await bam(nutThem(goc).find(n => n.props['data-them'] === 'BAWC00115'));
  await bam(theoId(goc, 'gbXemGio'));
  const k = () => theoId(goc, 'gyBan');
  la('chỉ món bán tại bàn', tim(k(), n => n.the === 'article').map(n => n.props['data-ma']), ['CHAI']);
  dung('không nói phí giao', !chu(k()).includes('giao'));
  await bam(tim(k(), n => n.the === 'button')[0]);
  la('vào giỏ ngay', G.gio.map(x => x.ma), ['BAWC00115', 'CHAI']);
  G.gy.cfg = {bat: 0}; await cho();
  dung('tắt thì ẩn', !k());
});

await ca('v678 chuyển khoản ngay tại bàn (anh Việt 20/11/2026), v1370 mở bảng là có ngay: máy chủ trả số tiền, mã QR, năm app tự điền đứng đầu, Ngân hàng khác mở thêm; app không tự điền thì chép sẵn nội dung; trả lời cũ đến muộn bị bỏ; nhịp hỏi thấy số tiền đổi thì lấy mã mới; tiền về thì chip Đã nhận tiền, nút Đóng, hỏi lại trạng thái đơn', async () => {
  const theoMa = {'TQ-1': {ok: 1, trang_thai: 'Đã nhận', luc: '10:00', nhan_luc: '10:01', tam_tinh: 45000,
    mon: [{ten: 'Trà Hoa Lài', sl: 1, tc: [], gia: 45000, tien: 45000}], bill: {khoa: 'b1', tong: 45000}}};
  const APP = [{ma: 'mb', ten: 'MB Bank', tu_dien: 1, link: 'https://dl.vietqr.io/pay?app=mb'},
    {ma: 'icb', ten: 'VietinBank', tu_dien: 1, link: 'https://dl.vietqr.io/pay?app=icb'},
    {ma: 'vcb', ten: 'Vietcombank', tu_dien: 0, link: 'https://dl.vietqr.io/pay?app=vcb'}];
  let soTien = 45000, tt = 'cho';
  const tin = {ok: 1, ma: 'TCVQ4PFX', tien: 45000, noi_dung: 'TCVQ4PFX', ngan_hang: 'MB Bank', stk: 'VQRQ00033k5p6', chu_tk: 'PATISSERIE VAGABOND', anh: 'data:image/svg+xml,x', app: APP};
  const {goc, kho, vet, chayHen, mang, mt} = await moTrang({tt: th => theoMa[th.ma], goi: () => ({ok: 1, ma: 'TQ-1', token: '1'.repeat(32)})});
  const chep = [];
  mt.chep = s => chep.push(s);
  let treo = null;
  mang['vagabond.ck_ban.thong_tin'] = () => (treo ? treo : Object.assign({}, tin, {tien: soTien}));
  mang['vagabond.ck_ban.trang_thai'] = () => ({ok: 1, tt, tien: tt === 'cho' ? soTien : undefined});
  const G = kho.goiBan.G;
  await bam(nutThem(goc).find(n => n.props['data-them'] === 'NUTR00021'));
  await bam(tim(goc, n => n.props['data-tc'] === 'Đá=Ít đá')[0]);
  await bam(theoId(goc, 'gbThemLy'));
  await bam(theoId(goc, 'gbXemGio'));
  await bam(theoId(goc, 'gbGoi'));
  await chayHen();
  await bam(theoId(goc, 'gbBarDonChu'));
  await bam(theoId(goc, 'gbDonTra'));
  await cho();
  const gui = vet.filter(x => x[1] === 'vagabond.ck_ban.thong_tin').map(x => x[2]);
  la('mở bảng là lấy mã ngay, đúng link bàn', gui.map(x => [x.diem, x.ban, x.k, x.hd]), [['TCV', 5, K, undefined]]);
  dung('không gọi chuông Xin tính tiền', !vet.some(x => x[1] === 'vagabond.goi_mon_ban.goi_nhan_vien'));
  const ck = theoId(goc, 'gbCk');
  dung('khối chuyển khoản có số tiền, chip Chờ tiền về', chu(theoId(goc, 'gbTraSo')).includes('45.000 đ') && ck && chu(theoId(goc, 'gbCkChip')) === 'Chờ tiền về');
  la('chỉ app tự điền đứng đầu', tim(theoId(goc, 'gbCkApp'), n => n.props['data-app']).map(n => n.props['data-app']), ['mb', 'icb']);
  la('nút mở app là liên kết thật', tim(theoId(goc, 'gbCkApp'), n => n.props['data-app'] === 'mb')[0].props.href, APP[0].link);
  await bam(theoId(goc, 'gbCkThem'));
  la('Ngân hàng khác: đủ app', tim(theoId(goc, 'gbCkApp'), n => n.props['data-app']).map(n => n.props['data-app']), ['mb', 'icb', 'vcb']);
  await bam(tim(theoId(goc, 'gbCkApp'), n => n.props['data-app'] === 'mb')[0]);
  la('app tự điền: không chép', chep, []);
  await bam(tim(theoId(goc, 'gbCkApp'), n => n.props['data-app'] === 'vcb')[0]);
  la('app không tự điền: chép sẵn nội dung', chep, ['TCVQ4PFX']);
  await bam(theoId(goc, 'gbCkChepStk'));
  la('chép số tài khoản', [chep[1], chu(theoId(goc, 'gbCkChepStk'))], ['VQRQ00033k5p6', 'Đã chép']);
  la('nút đáy: kiểm tra tiền về', chu(theoId(goc, 'gbTraGui')), 'Kiểm tra tiền về');
  /* Bàn gọi thêm món: nhịp hỏi thấy số tiền mới thì lấy mã mới. */
  soTien = 75000;
  await chayHen();
  const gui2 = vet.filter(x => x[1] === 'vagabond.ck_ban.thong_tin');
  dung('số tiền đổi: lấy lại mã ' + gui2.length, gui2.length === 2 && chu(theoId(goc, 'gbTraSo')).includes('75.000 đ'));
  /* Sổ mẫu lỗi loại 8: lượt lấy mã cũ đến muộn không ghi đè lượt mới. */
  let mo1 = null;
  treo = new Promise(r => { mo1 = r; });
  G.tra.ck.info = null;
  const p1 = kho.goiBan.napCk();
  treo = null; G.tra.ck.dang = false;
  const p2 = kho.goiBan.napCk();
  await p2;
  mo1(Object.assign({}, tin, {tien: 1}));
  await p1; await cho();
  la('trả lời cũ bị bỏ', G.tra.ck.info.tien, 75000);
  /* Tiền về: máy chủ báo đã trả. */
  tt = 'da_tra';
  const truoc = vet.filter(x => x[1] === 'vagabond.goi_mon_ban.trang_thai').length;
  await bam(theoId(goc, 'gbTraGui'));
  await cho();
  dung('chip Đã nhận tiền và câu đã thanh toán', chu(theoId(goc, 'gbCkChip')) === 'Đã nhận tiền' && chu(theoId(goc, 'gbCkXong')).includes('Bill bàn 5 đã thanh toán'));
  dung('nút đáy thành Đóng, không còn nút kiểm tra', !theoId(goc, 'gbTraGui'));
  dung('hỏi lại trạng thái đơn để bỏ lượt đã trả', vet.filter(x => x[1] === 'vagabond.goi_mon_ban.trang_thai').length > truoc);
  kho.goiBan.dongTra();
  dung('đóng bảng: thôi hẹn hỏi', !G.tra.mo);
});

await ca('v1370 tự tính tiền (anh Việt 01/01/2027): máy CHƯA gọi món nào vẫn xem và trả được hoá đơn của bàn; xem món thay tờ in; hoá đơn công ty tự tra, tự lưu; chưa có hoá đơn thì nói rõ và vẫn còn đường gọi người', async () => {
  const {goc, kho, vet, chayHen, mang} = await moTrang();
  const G = kho.goiBan.G;
  let hdCau = '';
  mang['vagabond.ck_ban.thong_tin'] = th => ({ok: 1, ma: 'TCVQ4PFX', tien: 140000, noi_dung: 'TCVQ4PFX', ngan_hang: 'MB Bank', stk: '1', chu_tk: 'A', anh: 'data:image/svg+xml,x', app: [], giam: 10000,
    mon: [{ten: 'Trà Hoa Lài', sl: 2, tien: 90000}, {ten: 'Kem Vani', sl: 1, tien: 60000}], hd_luu: th.hd && !hdCau ? 1 : 0, hd_cau: hdCau});
  mang['vagabond.ck_ban.trang_thai'] = () => ({ok: 1, tt: 'cho', tien: 140000});
  mang['vagabond.api.tra_mst'] = th => (th.mst === '0100000001' ? {ok: 1, ten: 'CÔNG TY TNHH MẪU', dia_chi: '1 Đường Mẫu'} : {ok: 0});
  la('máy này chưa gọi món nào', G.don.length, 0);
  await bam(theoId(goc, 'gbChuongNut'));
  await bam(tim(goc, n => n.props['data-tulam'] === 'tra')[0]); await cho();
  la('đóng Trợ giúp, mở Thanh toán', [G.chuong.mo, G.tra.mo], [false, true]);
  dung('đúng tiền hoá đơn của bàn', chu(theoId(goc, 'gbTraSo')).includes('140.000 đ'));
  dung('chưa bấm thì gọn', !theoId(goc, 'gbTraMon') && chu(theoId(goc, 'gbTraXem')) === 'Xem 3 món trong hoá đơn');
  await bam(theoId(goc, 'gbTraXem'));
  dung('đủ món, đủ giảm', /Trà Hoa Lài90.000 đ.*Kem Vani60.000 đ.*- 10.000 đ/.test(chu(theoId(goc, 'gbTraMon'))));
  await bam(theoId(goc, 'gbTraVat'));
  await bam(theoId(goc, 'gbTraHdLuu'));
  dung('trống thì nhắc', chu(theoId(goc, 'gbTraHdLoi')).includes('nhập mã số thuế'));
  goVa(theoId(goc, 'gb-tra-hd'), '0100000001'); await chayHen();
  dung('tra ra tên, không bắt gõ tên', chu(theoId(goc, 'gbTraMstBao')).includes('CÔNG TY TNHH MẪU') && !theoId(goc, 'gb-tra-cty'));
  go(theoId(goc, 'gb-tra-mail'), 'sai@'); await cho();
  await bam(theoId(goc, 'gbTraHdLuu'));
  dung('email sai thì nói, không gửi', chu(theoId(goc, 'gbTraHdLoi')).includes('Email') && !vet.some(x => x[2] && x[2].hd));
  go(theoId(goc, 'gb-tra-mail'), 'ketoan@congty.vn'); await cho();
  hdCau = 'Hoá đơn của bàn đã có thông tin xuất hoá đơn.';
  await bam(theoId(goc, 'gbTraHdLuu'));
  dung('máy chủ không lưu thì không báo đã lưu', chu(theoId(goc, 'gbTraHdLoi')).includes('đã có thông tin') && !theoId(goc, 'gbTraHdXong'));
  hdCau = '';
  await bam(theoId(goc, 'gbTraHdLuu'));
  const g = vet.filter(x => x[1] === 'vagabond.ck_ban.thong_tin' && x[2].hd).pop()[2];
  la('gửi đủ bốn ô', [g.hd, g.mail, g.ten, g.dia_chi], ['0100000001', 'ketoan@congty.vn', 'CÔNG TY TNHH MẪU', '1 Đường Mẫu']);
  dung('báo đã ghi, kèm tên', chu(theoId(goc, 'gbTraHdXong')).includes('CÔNG TY TNHH MẪU'));
  await bam(theoId(goc, 'gbTraHdSua'));
  /* Codex PR #1444: xoá ô đã ghi, bỏ chọn, và bill khác. */
  const cuoi = () => vet.filter(x => x[1] === 'vagabond.ck_ban.thong_tin').pop()[2];
  let maBill = 'TCVQ4PFX';
  const cu = mang['vagabond.ck_ban.thong_tin'];
  mang['vagabond.ck_ban.thong_tin'] = th => Object.assign(cu(th), {ma: maBill, hd_luu: (th.hd || th.mail || th.xoa) && !hdCau ? 1 : 0});
  goVa(theoId(goc, 'gb-tra-hd'), ''); await chayHen();
  await bam(theoId(goc, 'gbTraHdLuu'));
  la('bỏ mã số thuế, giữ email: báo máy chủ xoá công ty', [cuoi().hd, cuoi().mail, cuoi().xoa], ['', 'ketoan@congty.vn', 'cty']);
  await bam(theoId(goc, 'gbTraHdSua')); await bam(theoId(goc, 'gbTraHdLuu'));
  la('đã xoá rồi thì không xoá lại', cuoi().xoa, undefined);
  hdCau = 'Máy chủ chưa bỏ được.';
  await bam(theoId(goc, 'gbTraVat'));
  dung('bỏ chọn mà máy chủ chưa bỏ: còn mở, nói rõ', G.tra.vat.mo && chu(theoId(goc, 'gbTraHdLoi')).includes('chưa bỏ được'));
  hdCau = '';
  await bam(theoId(goc, 'gbTraVat'));
  la('bỏ chọn là bỏ luôn trên bill', [G.tra.vat.mo, cuoi().xoa, cuoi().hd], [false, 'mail', undefined]);
  const soLan = vet.length;
  await bam(theoId(goc, 'gbTraVat')); await bam(theoId(goc, 'gbTraVat'));
  la('chưa ghi gì thì bật tắt không gọi máy chủ', vet.length, soLan);
  await bam(theoId(goc, 'gbTraVat'));
  goVa(theoId(goc, 'gb-tra-hd'), '0100000001'); await chayHen();
  await bam(theoId(goc, 'gbTraHdLuu'));
  dung('bill A đã ghi', !!theoId(goc, 'gbTraHdXong'));
  kho.goiBan.moTra(); await cho(); await cho();
  dung('mở lại cùng bill: vẫn đã ghi', !!theoId(goc, 'gbTraHdXong'));
  maBill = 'TCVMOI01';
  kho.goiBan.moTra(); await cho(); await cho();
  dung('sang bill khác: thôi báo đã ghi, mời lưu lại, giữ chữ đã gõ', !theoId(goc, 'gbTraHdXong') && !!theoId(goc, 'gbTraHdLuu') && chu(theoId(goc, 'gbTraHdLoi')).includes('hoá đơn mới') && G.tra.vat.mst === '0100000001');
  await bam(theoId(goc, 'gbTraHdLuu'));
  la('lưu cho bill mới', [cuoi().hd, cuoi().xoa, !!theoId(goc, 'gbTraHdXong'), G.tra.vat.bill], ['0100000001', undefined, true, 'TCVMOI01']);
  /* Mạng chậm: khách sửa ô trong lúc đang lưu. */
  const nhanh = mang['vagabond.ck_ban.thong_tin'];
  for (const [ten, id, moi] of [['email', 'gb-tra-mail', 'moi@congty.vn'], ['mã số thuế', 'gb-tra-hd', '0100000003']]) {
    await bam(theoId(goc, 'gbTraHdSua'));
    let tra; const cho1 = new Promise(r => { tra = r; });
    mang['vagabond.ck_ban.thong_tin'] = async th => { await cho1; return nhanh(th); };
    await bam(theoId(goc, 'gbTraHdLuu'));
    (id === 'gb-tra-hd' ? goVa : go)(theoId(goc, id), moi); await cho();
    la('sửa ' + ten + ' lúc đang lưu: chưa gửi chồng', G.tra.vat.luu, 'dang');
    tra(); await cho(); await cho();
    dung('sửa ' + ten + ' lúc đang lưu: không báo đã ghi, mời lưu lại', !theoId(goc, 'gbTraHdXong') && chu(theoId(goc, 'gbTraHdLoi')).includes('vừa được sửa'));
    mang['vagabond.ck_ban.thong_tin'] = nhanh; await chayHen();
    if (G.tra.vat.tay) { go(theoId(goc, 'gb-tra-cty'), 'CÔNG TY MẪU BA'); go(theoId(goc, 'gb-tra-dc'), '3 Đường Mẫu'); await cho(); }
    await bam(theoId(goc, 'gbTraHdLuu'));
    dung('lưu lại thì gửi thứ mới', !!theoId(goc, 'gbTraHdXong') && [cuoi().hd, cuoi().mail].includes(moi));
  }
  await bam(theoId(goc, 'gbTraHdSua'));
  goVa(theoId(goc, 'gb-tra-hd'), '0100000002'); await chayHen();
  dung('tra không ra thì hiện ô tên, không giữ tên công ty cũ', !!theoId(goc, 'gb-tra-cty') && G.tra.vat.cty === '' && !theoId(goc, 'gbTraHdXong'));
  /* Codex PR #1452: cổng thuế trả tên bị cắt, hay không có địa chỉ: phải mở ô cho khách điền rồi lưu được. */
  const traCu = mang['vagabond.api.tra_mst'];
  mang['vagabond.api.tra_mst'] = th => (th.mst === '0100000004' ? {ok: 1, ten: 'CÔNG TY CỔ PHẦN', dia_chi: '4 Đường Mẫu', nghi_thieu: 1}
    : th.mst === '0100000005' ? {ok: 1, ten: 'CÔNG TY TNHH MẪU NĂM', dia_chi: ''} : traCu(th));
  for (const [mst, bao, id, chuGo, ten, dc] of [
    ['0100000004', 'bị thiếu', 'gb-tra-cty', 'CÔNG TY CỔ PHẦN MẪU BỐN', 'CÔNG TY CỔ PHẦN MẪU BỐN', '4 Đường Mẫu'],
    ['0100000005', 'chưa có địa chỉ', 'gb-tra-dc', '5 Đường Mẫu', 'CÔNG TY TNHH MẪU NĂM', '5 Đường Mẫu']]) {
    goVa(theoId(goc, 'gb-tra-hd'), mst); await chayHen();
    dung('tra về thiếu (' + bao + '): nói rõ và mở ô điền', chu(theoId(goc, 'gbTraMstBao')).includes(bao) && !!theoId(goc, id));
    go(theoId(goc, id), chuGo); await cho();
    await bam(theoId(goc, 'gbTraHdLuu'));
    la('điền xong lưu đúng tên, địa chỉ', [cuoi().hd, cuoi().ten, cuoi().dia_chi, !!theoId(goc, 'gbTraHdXong')], [mst, ten, dc, true]);
    await bam(theoId(goc, 'gbTraHdSua'));
  }
  /* Anh Việt 01/01/2027: điểm, voucher có sẵn mà khách không biết, nên mời ngay trong bảng trả tiền. */
  let daUd = 0, daDiem = 0;
  const soDu = () => ({so_du: 200, toi_da: 50, tien: daDiem ? 50000 : 50000, da_tru: daDiem ? 50 : 0});
  mang['vagabond.ck_ban.thong_tin'] = () => ({ok: 1, ma: 'TCVQ4PFX', tien: 140000 - (daUd ? 14000 : 0) - (daDiem ? 50000 : 0), noi_dung: 'TCVQ4PFX', app: [], mon: [], giam: 0});
  mang['vagabond.uu_dai_ban.ds'] = () => ({ok: 1, dang_nhap: 0});
  kho.goiBan.moTra(); await cho(); await cho();
  dung('chưa đăng nhập: mời đăng nhập để trừ', chu(theoId(goc, 'gbTraUdO')).includes('Điểm và voucher') && chu(theoId(goc, 'gbTraUdO')).includes('Đăng nhập thành viên') && !theoId(goc, 'gbTraDiem'));
  mang['vagabond.uu_dai_ban.ds'] = () => ({ok: 1, dang_nhap: 1, sdt: '0900 *** 001', co_hoa_don: 1, chon: daUd ? {ten: 'Giảm 10%', giam: 14000} : null, tv: {trang_thai: 'gan'}, diem: soDu(),
    ds: [{loai: 'ma', ma: 'M10', nhom: 'vi', ten: 'Giảm 10%', phu: '', giam: 14000, dung_duoc: 1}]});
  await bam(theoId(goc, 'gbTraUdO')); await cho();
  la('mở bảng ưu đãi có sẵn, máy chưa gọi món vẫn mở được', [G.ud.mo, G.tra.mo, G.moDon], [true, false, false]);
  mang['vagabond.uu_dai_ban.chon'] = () => { daUd = 1; return {ok: 1, chon: {ten: 'Giảm 10%', giam: 14000}, diem: soDu()}; };
  await bam(theoId(goc, 'gbUdDung')); await cho();
  la('xong thì VỀ bảng Thanh toán với số mới', [G.ud.mo, G.tra.mo, G.moDon, chu(theoId(goc, 'gbTraSo')).includes('126.000 đ')], [false, true, false, true]);
  dung('ghi đã trừ voucher nào', chu(theoId(goc, 'gbTraUdO')).includes('Giảm 10%') && chu(theoId(goc, 'gbTraUdO')).includes('Đã trừ 14.000 đ'));
  mang['vagabond.tich_diem_ban.dung_diem'] = () => { daDiem = 1; return {ok: 1, diem: soDu()}; };
  await bam(theoId(goc, 'gbTraDiem')); await cho();
  dung('dùng điểm ngay tại đây, số tiền và mã đổi theo', chu(theoId(goc, 'gbTraSo')).includes('76.000 đ') && chu(theoId(goc, 'gbTraDiem')).includes('Đang dùng 50 điểm'));
  await bam(theoId(goc, 'gbTraUdO')); await cho(); kho.goiBan.dongUd(); await cho();
  la('đóng bảng ưu đãi cũng về Thanh toán', [G.tra.mo, G.moDon], [true, false]);
  dung('không gọi ai suốt lượt', !vet.some(x => x[1] === 'vagabond.goi_mon_ban.goi_nhan_vien'));
  kho.goiBan.dongTra();
  mang['vagabond.ck_ban.thong_tin'] = () => ({ok: 0, cau: 'Bàn chưa có hoá đơn. Quý khách chờ quầy nhận món rồi chuyển khoản.'});
  kho.goiBan.moTra(); await cho();
  la('chưa có hoá đơn: nói rõ, cho thử lại, không hiện số cũ', [chu(theoId(goc, 'gbTraLoi')).includes('chưa có hoá đơn'), chu(theoId(goc, 'gbTraGui')), chu(theoId(goc, 'gbTraSo')).includes('140.000')], [true, 'Thử lại', false]);
  await bam(theoId(goc, 'gbTraKhac'));
  await bam(tim(goc, n => n.props['data-cach'] === 'ban')[0]);
  la('vẫn gọi được nhân viên', chu(theoId(goc, 'gbTraGui')), 'Gọi nhân viên tới thu');
});

await ca('v1320 wifi trên trang quét QR: một lần bấm là chép mật khẩu, Android mở thẳng trang Wifi, iPhone và trình duyệt trong Zalo chỉ chỉ cách; chép hỏng thì nói thật; điểm chưa nhập, link sai thì không có dòng wifi', async () => {
  const UA = {
    ios: 'Mozilla/5.0 (iPhone; CPU iPhone OS 18_6 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/18.6 Mobile/15E148 Safari/604.1',
    android: 'Mozilla/5.0 (Linux; Android 10; K) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/143.0.0.0 Mobile Safari/537.36',
    zalo: 'Mozilla/5.0 (Linux; Android 14; SM-A546E; wv) AppleWebKit/537.36 (KHTML, like Gecko) Version/4.0 Chrome/143.0.0.0 Mobile Safari/537.36 Zalo android/12345'};
  const mo = wifi => ({ok: 1, diem: 'TCV', ten: 'District 1', ban: 5, mo_cua: 1, gio: '7:00 - 22:00', wifi});
  const trang = async (ua, wifi, chepHong) => {
    const chep = [], di = [];
    const goc = await moTrang({mo: mo(wifi), them: {ua: () => ua, diToi: u => di.push(u), chep: s => { if (chepHong) return Promise.reject(new Error('chặn')); chep.push(s); return Promise.resolve(); }}});
    return {...goc, chep, di};
  };
  const W = {ten: 'Wifi Mẫu', mk: 'matkhaumau'};
  let p = await trang(UA.ios, W);
  dung('chưa bấm: có tên wifi, chưa mở phần chỉ', chu(theoId(p.goc, 'gbWifiNut')).includes('Wifi Mẫu') && !theoId(p.goc, 'gbWifiChi'));
  await bam(theoId(p.goc, 'gbWifiNut')); await cho();
  la('iPhone: chép, không chuyển trang', [p.chep, p.di], [['matkhaumau'], []]);
  dung('iPhone: thấy mật khẩu, lời chỉ có tên wifi, không nút mở cài đặt', chu(theoId(p.goc, 'gbWifiMk')) === 'matkhaumau'
    && /^Đã chép mật khẩu.*Wifi Mẫu.*Dán/.test(chu(theoId(p.goc, 'gbWifiBao'))) && !theoId(p.goc, 'gbWifiCaiDat'));
  p = await trang(UA.android, W);
  await bam(theoId(p.goc, 'gbWifiNut')); await cho();
  la('Android: chép rồi mở trang Wifi của máy', [p.chep, p.di], [['matkhaumau'], ['intent:#Intent;action=android.settings.WIFI_SETTINGS;end']]);
  dung('Android: có nút mở lại', !!theoId(p.goc, 'gbWifiCaiDat'));
  p = await trang(UA.zalo, W);
  await bam(theoId(p.goc, 'gbWifiNut')); await cho();
  la('trong Zalo: chỉ chép, không mở link lạ', [p.chep, p.di, !!theoId(p.goc, 'gbWifiCaiDat')], [['matkhaumau'], [], false]);
  p = await trang(UA.android, W, true);
  await bam(theoId(p.goc, 'gbWifiNut')); await cho();
  la('chép hỏng: không báo đã chép, không rời trang khi khách chưa có mật khẩu', [chu(theoId(p.goc, 'gbWifiBao')).startsWith('Máy chưa chép được'), p.di], [true, []]);
  p = await trang(UA.ios, {ten: 'Wifi Mẫu', mk: ''});
  await bam(theoId(p.goc, 'gbWifiNut')); await cho();
  la('wifi không mật khẩu', [p.chep, !!theoId(p.goc, 'gbWifiMk'), chu(theoId(p.goc, 'gbWifiBao'))], [[], false, 'Vào Cài đặt, Wifi, chọn Wifi Mẫu.']);
  p = await trang(UA.ios, null);
  dung('điểm chưa nhập wifi: không có dòng wifi', !theoId(p.goc, 'gbWifi'));
  const {goc} = await moTrang({mo: {ok: 0}});
  dung('link sai: không có dòng wifi', !theoId(goc, 'gbWifi'));
});

console.log('\n' + dat + ' ca dat, ' + hong + ' ca hong');
if (hong) { console.log(loi.join('\n')); process.exit(1); }
