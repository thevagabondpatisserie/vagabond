/* v638: khách đặt bánh trên web thanh toán NGAY trên web (anh Việt 04/11/2026).

   MOUNT THẬT bằng Vue thật của repo (bộ dịch khuôn có trong bản esm-browser),
   qua một bộ dựng cây tối giản (createRenderer của Vue, nút là đối tượng JS):
   - Bước đặt bánh: khối Thanh toán, Mã ưu đãi, Mã giới thiệu và câu dưới tổng
     cắt từ ĐÚNG khuôn MAU, kho là kho thật (taoKho) với mạng giả. Khách bấm,
     gõ, rời ô; gửi đơn đi qua submitOrder thật, đọc đúng thân gửi máy chủ.
   - Biên nhận: thành phần taoTrang thật (trang/app.js), hẹn giờ bấm tay, mạng
     giả trả lời lượt hỏi trạng thái.
   Không dò chuỗi trong mã nguồn. Bố cục 390 px, vùng bấm đo trên Chromium thật.

   Chạy: node vagabond/khung/kiem_thu/hanh_vi/thanh_toan_web_638.mjs */
import {createRenderer, nextTick} from '../../../public/web_vue/lib/vue.esm-browser.prod.js';
import {MAU} from '../../../public/web_vue/banh/mau.js';
import {PAYS, LOGO_TT} from '../../../public/web_vue/banh/du-lieu.js';
import {taoKho} from '../../../public/web_vue/banh/kho-banh.js';
import {DongChu} from '../../../public/web_vue/banh/thanh-phan.js';
import {t, tMon} from '../../../public/web_vue/kho/chu.js';
import {taoTrang, NHIP_HOI} from '../../../public/web_vue/trang/app.js';

let dat = 0, hong = 0;
const loi = [];
async function ca(ten, ham) {
  try { await ham(); dat++; } catch (e) { hong++; loi.push(ten + '\n      ' + (e && e.stack ? e.stack.split('\n').slice(0, 3).join('\n      ') : e)); }
}
function la(ten, co, can) { const a = JSON.stringify(co), b = JSON.stringify(can); if (a !== b) throw new Error(ten + ': được ' + a + ', cần ' + b); }
function dung(ten, x) { if (!x) throw new Error(ten); }

/* ---------- bộ dựng cây của Vue, nút là đối tượng thường ---------- */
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
const cho = async () => { for (let i = 0; i < 4; i++) { await nextTick(); await new Promise(r => setTimeout(r, 0)); } };
/* Khách gõ vào ô có v-model: đặt giá trị rồi phát sự kiện input như trình duyệt. */
function go(n, gt) { n.value = gt; (n.nghe.input || []).forEach(f => f({target: n})); }

/* ---------- bước đặt bánh: cắt đúng khuôn MAU ---------- */
/* v681: dòng thanh toán mới (biểu tượng, tên, logo, nút tròn) và thẻ tóm tắt mới. */
const TT = MAU.slice(MAU.indexOf('<div id="payList"'), MAU.indexOf('<div class="sum the-tt" id="sum">'));
const CANH = MAU.match(/<div class="warn" id="warn">[\s\S]*?<\/div>/)[0];
dung('cắt được khối thanh toán', TT.includes('payList') && TT.includes('f-gt'));

function moiTruong(mang = {}, gio = '2026-10-11T08:00:00') {
  const vet = [], hen = [];
  const mt = {
    t, tMon, bayGio: () => new Date(gio),
    hen: (f, ms) => { hen.push({f, ms}); return hen.length; }, huyHen: () => {},
    doc: async (p, th) => { vet.push(['GET', p, th]); if (!mang[p]) return {}; return mang[p](th); },
    ghi: async (p, th) => { vet.push(['POST', p, th]); return mang[p] ? mang[p](th) : {ok: true}; },
    luuTru: null, suKien: () => {}, nd: {nhan: {}}
  };
  const chayHen = async () => { await nextTick(); const ds = hen.splice(0); for (const x of ds) await x.f(); await cho(); };
  return {mt, vet, hen, chayHen};
}
async function veBuocDat(kho) {
  const goc = nut('goc');
  createApp({template: '<div>' + TT + CANH + '</div>', components: {DongChu}, setup: () => ({S: kho.S, kho, t, PAYS, LOGO_TT})}).mount(goc);
  await cho();
  return goc;
}
const cauHinh = onepay => ({mien_phi_tu: 1000000, onepay, lien_he: {}, chinh_sach: [], quan: []});
const nutPt = goc => tim(theoId(goc, 'payList'), n => n.the === 'button').map(b => b.props['data-pt']);

await ca('Bước đặt bánh (v675 chỉ trả trước, không còn Tiền mặt): cổng thẻ tắt thì chỉ Chuyển khoản; bật thì đủ 3 cách, mỗi cách một dòng giải thích; mặc định Chuyển khoản', async () => {
  for (const [bat, can] of [[0, ['bank']], [1, ['bank', 'card', 'atm']]]) {
    const {mt} = moiTruong({'vagabond.don_web.cau_hinh_web': () => cauHinh(bat)});
    const kho = taoKho(mt); await kho.napCauHinh();
    const goc = await veBuocDat(kho);
    la('các cách khi onepay=' + bat, nutPt(goc), can);
    tim(theoId(goc, 'payList'), n => n.the === 'button').forEach(b => {
      la('mỗi nút có tên và dòng giải thích', [tim(b, n => n.the === 'b').length, tim(b, n => n.the === 'small').length], [1, 1]);
      dung('dòng giải thích có chữ', chu(tim(b, n => n.the === 'small')[0]).length > 10);
      /* v681: mỗi dòng có logo (tệp trong repo, có chữ thay) và vòng chọn. */
      dung('có logo có chữ thay', tim(b, n => n.the === 'img').length >= 1 && tim(b, n => n.the === 'img').every(i => i.props.alt && /\/logo-tt\/[a-z]+\.svg$/.test(i.props.src)));
      la('vai radio', b.props.role, 'radio');
    });
    la('mặc định', kho.S.CO.pay, 'bank');
  }
  const {mt} = moiTruong();
  const kho = taoKho(mt);
  la('chưa nạp cấu hình: chưa hứa cách thẻ', nutPt(await veBuocDat(kho)), ['bank']);
});

await ca('Bước đặt bánh: bấm Thẻ ATM nội địa là chọn, câu dưới tổng nói đúng việc sau khi gửi (không còn hứa 15 phút, tự huỷ); cổng tắt giữa chừng thì về Chuyển khoản', async () => {
  const ch = {v: cauHinh(1)};
  const {mt} = moiTruong({'vagabond.don_web.cau_hinh_web': () => ch.v});
  const kho = taoKho(mt); await kho.napCauHinh();
  const goc = await veBuocDat(kho);
  const atm = tim(theoId(goc, 'payList'), n => n.props['data-pt'] === 'atm')[0];
  atm.props.onClick(); await cho();
  la('đã chọn', kho.S.CO.pay, 'atm');
  dung('nút sáng', String(atm.props.class).includes('on'));
  const canh = chu(theoId(goc, 'warn'));
  dung('nói bấm Thanh toán bằng thẻ trên biên nhận', canh.includes('Thanh toán bằng thẻ') && canh.includes('OnePay'));
  dung('không hứa 15 phút, tự huỷ', !/15 phút|tự huỷ/.test(canh));
  la('v675: không còn nút Tiền mặt', tim(theoId(goc, 'payList'), n => n.props['data-pt'] === 'cash').length, 0);
  kho.S.CO.pay = 'cash'; await cho();
  la('v675: giỏ lưu cũ còn chọn tiền mặt thì về chuyển khoản', kho.S.CO.pay, 'bank');
  tim(theoId(goc, 'payList'), n => n.props['data-pt'] === 'bank')[0].props.onClick(); await cho();
  /* v681 (BẢN 2 mục 2.8): câu dưới thẻ khi chọn chuyển khoản. */
  dung('chuyển khoản: mở app ngân hàng hoặc quét QR sau khi gửi', /mở app ngân hàng hoặc quét mã QR/.test(chu(theoId(goc, 'warn'))));
  kho.S.CO.ship = null; kho.S.CO.shipTrangThai = 'chua_ro'; await cho();
  la('phí chưa rõ: thêm câu phí giao trả khi nhận', kho.cauThanhToan.value.length, 2);
  tim(theoId(goc, 'payList'), n => n.props['data-pt'] === 'card')[0].props.onClick(); await cho();
  ch.v = cauHinh(0); await kho.napCauHinh(); await cho();
  la('cổng tắt: cách đang chọn về chuyển khoản', [kho.S.CO.pay, nutPt(goc)], ['bank', ['bank']]);
});

await ca('Mã giới thiệu: gõ số nhân viên rồi rời ô thì hiện tên; không thấy thì câu nhẹ; cửa lỗi hay chưa có thì im lặng; số sai độ dài không hỏi', async () => {
  const tra = {v: {ok: 1, ten: 'Lan'}};
  const {mt, vet} = moiTruong({'vagabond.gioi_thieu.kiem': () => { if (tra.v instanceof Error) throw tra.v; return tra.v; }});
  const kho = taoKho(mt);
  const goc = await veBuocDat(kho);
  const o = theoId(goc, 'f-gt');
  dung('ô có nhãn không bắt buộc', chu(goc).includes('Mã giới thiệu (không bắt buộc)'));
  go(o, '0909 123 456'); await cho();
  la('v-model nhận số', kho.S.f.gt, '0909 123 456');
  o.props.onBlur(); await cho();
  la('hỏi đúng cửa bằng POST, chỉ chữ số', vet.filter(x => x[1] === 'vagabond.gioi_thieu.kiem').map(x => [x[0], x[2]]), [['POST', {sdt: '0909123456'}]]);
  la('hiện tên', chu(theoId(goc, 'gtHint')), 'Nhân viên giới thiệu: Lan');
  tra.v = {ok: 0}; o.props.onBlur(); await cho();
  dung('không thấy', chu(theoId(goc, 'gtHint')).startsWith('Không tìm thấy nhân viên'));
  tra.v = new Error('HTTP 404'); o.props.onBlur(); await cho();
  la('cửa chưa có: im lặng', chu(theoId(goc, 'gtHint')), '');
  tra.v = {ok: 0, tat: 1}; o.props.onBlur(); await cho();
  la('công tắc vừa tắt: im lặng', chu(theoId(goc, 'gtHint')), '');
  tra.v = {exc_type: 'TooManyRequestsError'}; o.props.onBlur(); await cho();
  la('bị giới hạn lượt (lỗi máy chủ): im lặng, không báo nhầm là không thấy', chu(theoId(goc, 'gtHint')), '');
  const n = vet.length;
  go(o, '12345'); o.props.onBlur(); await cho();
  la('số quá ngắn không hỏi', [vet.length, chu(theoId(goc, 'gtHint'))], [n, '']);
});

await ca('v638 công tắc Hoa hồng giới thiệu tắt (cau_hinh_web.gioi_thieu = 0): ô Mã giới thiệu ẩn, không hỏi máy chủ, đơn gửi mã rỗng; bật lại thì ô hiện', async () => {
  const gui = [], ch = {v: Object.assign(cauHinh(1), {gioi_thieu: 0})};
  const {mt, vet} = moiTruong({'vagabond.don_web.cau_hinh_web': () => ch.v,
    'vagabond.don_hang.tao_don': th => { gui.push(JSON.parse(th.don)); return {ok: 1}; }});
  const kho = taoKho(mt);
  const goc0 = await veBuocDat(kho);
  dung('chưa nạp cấu hình: ô vẫn hiện', !!theoId(goc0, 'f-gt'));
  await kho.napCauHinh(); await cho();
  dung('tắt: không còn ô', !theoId(goc0, 'f-gt') && !chu(goc0).includes('Mã giới thiệu'));
  kho.S.f.gt = '0909123456'; await kho.kiemGioiThieu(); await cho();
  la('tắt: không hỏi cửa kiem', vet.filter(x => x[1] === 'vagabond.gioi_thieu.kiem').length, 0);
  kho.moBanh(kho.S.CAKES.find(c => c.k === 'CANDLE')); kho.addToCart(); kho.S.CART[0].chiec.forEach(c => { c.co = false; }); kho.pick(3); kho.pickSlot(6);
  Object.assign(kho.S.f, {name: 'Khách', phone: '0901234567', addr: '12 Nguyễn Huệ'});
  kho.S.CO.dongy = true;
  await kho.submitOrder();
  la('tắt: đơn gửi mã rỗng dù khách đã gõ trước đó', gui[0].ma_gioi_thieu, '');
  ch.v = cauHinh(1); await kho.napCauHinh(); await cho();
  la('bật lại (cấu hình không có cờ tắt): ô hiện', !!theoId(goc0, 'f-gt'), true);
});

await ca('Gửi đơn: thân gửi máy chủ mang đúng thanh_toan khách chọn và ma_gioi_thieu chỉ chữ số; cách bị ẩn thì gửi bank', async () => {
  const gui = [];
  const {mt} = moiTruong({'vagabond.don_web.cau_hinh_web': () => cauHinh(1),
    'vagabond.don_hang.tao_don': th => { gui.push(JSON.parse(th.don)); return {ok: 1, duong_dan: '/banh/xong/' + 'a'.repeat(43)}; }});
  const kho = taoKho(mt); await kho.napCauHinh();
  const goc = await veBuocDat(kho);
  kho.moBanh(kho.S.CAKES.find(c => c.k === 'CANDLE')); kho.addToCart(); kho.S.CART[0].chiec.forEach(c => { c.co = false; }); kho.pick(3); kho.pickSlot(6);
  Object.assign(kho.S.f, {name: 'Khách', phone: '0901234567', addr: '12 Nguyễn Huệ'});
  kho.S.CO.dongy = true;
  tim(theoId(goc, 'payList'), n => n.props['data-pt'] === 'atm')[0].props.onClick();
  go(theoId(goc, 'f-gt'), '0909-123-456'); await cho();
  la('gửi được', (await kho.submitOrder()).buoc, 'xong');
  la('thân gửi', [gui[0].thanh_toan, gui[0].ma_gioi_thieu], ['atm', '0909123456']);
  const {mt: mt2} = moiTruong({'vagabond.don_hang.tao_don': th => { gui.push(JSON.parse(th.don)); return {ok: 1}; }});
  const k2 = taoKho(mt2);
  k2.moBanh(k2.S.CAKES.find(c => c.k === 'CANDLE')); k2.addToCart(); k2.S.CART[0].chiec.forEach(c => { c.co = false; }); k2.pick(3); k2.pickSlot(6);
  Object.assign(k2.S.f, {name: 'Khách', phone: '0901234567', addr: '12 Nguyễn Huệ', gt: '12'});
  k2.S.CO.dongy = true; k2.S.CO.pay = 'card';
  await k2.submitOrder();
  la('chưa biết cổng thẻ: gửi bank; mã sai bỏ', [gui[1].thanh_toan, gui[1].ma_gioi_thieu], ['bank', '']);
});

/* ---------- biên nhận Vue ---------- */
const TOKEN = 'T'.repeat(43);
const CK = {ma_nh: 'MB', ngan_hang: 'MB Bank', stk: '0931224334', ten: 'CONG TY VAGABOND', noi_dung: 'S67355O91853T DW261100123',
  anh: 'data:image/svg+xml;base64,QUJD'};
function bienNhan(tt, them = {}) {
  return Object.assign({loai: 'bien_nhan', nhan: {}, bang: {gia_tri: {}, tien_to: []}, lien_he: [{href: 'https://zalo.me/thevagabondsaigon', khoa: '', ten: 'Nhắn Zalo'}],
    bien_nhan: {ma: 'DW-2611-00123', mon: [], tien_banh: '900.000 đ', phi_giao: '36.000 đ', tong: '936.000 đ', thanh_toan: 'Chuyển khoản (mã VietQR)', tt}}, them);
}
function cuaSo(duong = '/banh/xong/' + TOKEN, kho = new Map()) {
  const win = {location: {pathname: duong, replace() {}}, document: {title: ''},
    history: {replaceState(a, b, p) { win.location.pathname = p; }},
    sessionStorage: {getItem: k => (kho.has(k) ? kho.get(k) : null), setItem: (k, v) => kho.set(k, v)}};
  return {win, kho};
}
async function veBienNhan(D, mang = {}, win = cuaSo().win) {
  const vet = [], hen = [], di = [], chep = [];
  const mt = {win, hen: (f, ms) => { hen.push({f, ms}); }, dieuHuong: u => di.push(u), chep: async s => { chep.push(s); },
    ghi: async (p, th) => { vet.push([p, th]); return mang[p] ? mang[p](th) : {}; }};
  const goc = nut('goc');
  createApp(taoTrang(D, mt)).mount(goc);
  await cho();
  const chayHen = async () => { const ds = hen.splice(0); for (const x of ds) await x.f(); await cho(); };
  return {goc, vet, hen, di, chep, chayHen, win};
}
const ttCho = (them = {}) => Object.assign({cach: 'bank', trang_thai: 'cho', so: 936000, so_chu: '936.000 đ', con: 936000, con_chu: '936.000 đ',
  phi_sau: false, da_thu_chu: '', cach_thu: '', ck: CK}, them);

await ca('Biên nhận chuyển khoản: hiện VietQR, tài khoản, nội dung khớp đơn, nút chép; không còn câu "chưa thu tiền"; Zalo là hỗ trợ phụ', async () => {
  const b = await veBienNhan(bienNhan(ttCho()));
  const khoi = theoId(b.goc, 'bn-tt');
  dung('có khối thanh toán', khoi);
  la('ảnh QR (v684: logo cách trả là ảnh khác)', tim(khoi, n => n.the === 'img' && n.props.id === 'bn-qr').map(n => n.props.src), [CK.anh]);
  const s = chu(khoi);
  dung('số tiền, số tài khoản, nội dung', s.includes('936.000 đ') && s.includes(CK.stk) && s.includes(CK.noi_dung));
  dung('không còn câu chưa thu tiền', !chu(b.goc).includes('chưa thu tiền'));
  theoId(b.goc, 'nut-chep').props.onClick(); await cho();
  la('chép đúng nội dung', b.chep, [CK.noi_dung]);
  dung('báo đã chép', chu(theoId(b.goc, 'nut-chep')).endsWith('Đã chép'));
  dung('câu hỗ trợ đứng trước nút Zalo', chu(b.goc).indexOf('Cần hỗ trợ thanh toán') < chu(b.goc).indexOf('Nhắn Zalo'));
  const img = theoId(b.goc, 'bn-qr');
  la('ảnh có kích thước', [img.props.width, img.props.height], [220, 220]);
});

await ca('Biên nhận chuyển khoản: hỏi lại mỗi 5 giây bằng token của tab; còn chờ thì hỏi tiếp; tiền về thì đổi sang Đã nhận tiền, bỏ QR, thôi hỏi; tải lại vẫn thấy đã nhận', async () => {
  const tra = [ttCho(), ttCho({trang_thai: 'da_thu', da_thu_chu: '936.000 đ', cach_thu: 'Chuyển khoản', ck: undefined})];
  const cs = cuaSo();
  const b = await veBienNhan(bienNhan(ttCho()), {'vagabond.thanh_toan_web.trang_thai': () => tra.shift()}, cs.win);
  la('hẹn hỏi sau 5 giây', b.hen.map(x => x.ms), [NHIP_HOI]);
  la('đường dẫn đã gỡ token', cs.win.location.pathname, '/banh/xong');
  await b.chayHen();
  la('hỏi đúng cửa, đúng token', b.vet, [['vagabond.thanh_toan_web.trang_thai', {token: TOKEN}]]);
  la('còn chờ: hẹn tiếp', b.hen.length, 1);
  dung('vẫn có QR', !!theoId(b.goc, 'bn-qr'));
  await b.chayHen();
  const s = chu(theoId(b.goc, 'bn-tt'));
  dung('đã nhận (v684: thẻ Đã thanh toán)', s.includes('ĐÃ THANH TOÁN') && s.includes('936.000 đ') && s.includes('Chuyển khoản'));
  la('bỏ QR', !!theoId(b.goc, 'bn-qr'), false);
  la('thôi hỏi', b.hen.length, 0);
  const r = await veBienNhan({loai: 'bien_nhan', khong_token: 1, nhan: {}, bang: {}}, {}, cuaSo('/banh/xong', cs.kho).win);
  dung('tải lại không token: đọc bản đã nhận trong tab', chu(theoId(r.goc, 'bn-tt')).includes('ĐÃ THANH TOÁN'));
  la('không hỏi nữa', r.hen.length, 0);
});

await ca('Biên nhận thẻ: nút Thanh toán bằng thẻ tạo giao dịch đúng mã, khoá rồi chuyển sang OnePay; máy chủ từ chối thì hiện câu của máy chủ, cho bấm lại', async () => {
  const the = {ma: 'DW261100123', k: 'abcdef0123456789', duong: '/tra-the/DW261100123?k=abcdef0123456789'};
  let lan = 0;
  const b = await veBienNhan(bienNhan(ttCho({cach: 'atm', ck: undefined, the})), {'vagabond.onepay.tao_gd': () => (++lan === 1
    ? {_server_messages: JSON.stringify([JSON.stringify({message: 'Thanh toán thẻ đang tạm ngưng. Quý khách vui lòng chuyển khoản theo mã trên biên nhận.'})])}
    : {url: 'https://mtf.onepay.vn/paygate/vpcpay.op?vpc_CardList=DOMESTIC'})});
  la('không QR', !!theoId(b.goc, 'bn-qr'), false);
  theoId(b.goc, 'nut-the').props.onClick(); await cho();
  la('gửi đúng mã, khoá', b.vet.filter(x => x[0] === 'vagabond.onepay.tao_gd').map(x => x[1]), [{ma: the.ma, k: the.k}]);
  dung('hiện câu máy chủ', chu(theoId(b.goc, 'bn-tt')).includes('Thanh toán thẻ đang tạm ngưng'));
  la('chưa chuyển trang, nút bấm lại được', [b.di, !!theoId(b.goc, 'nut-the').props.disabled], [[], false]);
  theoId(b.goc, 'nut-the').props.onClick(); await cho();
  la('chuyển sang OnePay', b.di, ['https://mtf.onepay.vn/paygate/vpcpay.op?vpc_CardList=DOMESTIC']);
});

await ca('v675 biên nhận tách ba bước: chưa trả tiền thì đang ở Chờ thanh toán và nói rõ đơn chỉ xác nhận sau khi thanh toán; tiền về đủ thì Đã xác nhận; đơn huỷ không vẽ bước', async () => {
  /* v684 (BẢN 2 mục 3.1): ba bước mới Nhận đơn, Thanh toán, Nhận bánh. */
  const lop = goc => tim(theoId(goc, 'bn-buoc'), n => n.the === 'li').map(n => [chu(n), n.props.class]);
  const c = await veBienNhan(bienNhan(ttCho()));
  la('chờ tiền', lop(c.goc), [['Nhận đơn', 'xong'], ['Thanh toán', 'dang'], ['Nhận bánh', '']]);
  dung('câu nói rõ điều kiện xác nhận', chu(c.goc).includes('Đơn được xác nhận sau khi quý khách thanh toán'));
  const x = await veBienNhan(bienNhan(ttCho({trang_thai: 'da_thu', da_thu_chu: '936.000 đ', cach_thu: 'Chuyển khoản', ck: undefined})));
  la('tiền về đủ: đang ở Nhận bánh', lop(x.goc), [['Nhận đơn', 'xong'], ['Thanh toán', 'xong'], ['Nhận bánh', 'dang']]);
  dung('câu đã xác nhận', chu(x.goc).includes('đã nhận thanh toán và xác nhận đơn'));
  const h = await veBienNhan(bienNhan({cach: 'bank', trang_thai: 'huy'}, {da_huy: true}));
  la('đơn huỷ: không vẽ bước', !!theoId(h.goc, 'bn-buoc'), false);
});

await ca('Biên nhận tiền mặt: một câu, không QR, không nút thẻ, không hỏi lại; đơn huỷ không đòi tiền', async () => {
  const b = await veBienNhan(bienNhan({cach: 'cash', trang_thai: 'tien_mat', so: 936000, so_chu: '936.000 đ', con: 0, phi_sau: false}));
  const s = chu(theoId(b.goc, 'bn-tt'));
  dung('câu tiền mặt', s.includes('thanh toán tiền mặt khi nhận bánh'));
  la('không QR, không nút thẻ, không hỏi', [tim(b.goc, n => n.the === 'img').length, !!theoId(b.goc, 'nut-the'), b.hen.length], [0, false, 0]);
  const h = await veBienNhan(bienNhan({cach: 'bank', trang_thai: 'huy'}));
  la('đơn huỷ: không khối thanh toán', [!!theoId(h.goc, 'bn-tt'), h.hen.length], [false, 0]);
});

await ca('v808 Codex #771: biên nhận Trả tại cửa hàng hỏi lại mỗi 5 giây; quầy thu xong thì Đã thanh toán, sang bước Nhận bánh, thôi hỏi', async () => {
  const quay = {cach: 'quay', trang_thai: 'tai_quay', so: 650000, so_chu: '650.000 đ', con: 650000, con_chu: '650.000 đ', phi_sau: false, da_thu_chu: '', cach_thu: ''};
  const tra = [quay, Object.assign({}, quay, {trang_thai: 'da_thu', con: 0, con_chu: '0 đ', da_thu_chu: '650.000 đ', cach_thu: 'Tiền mặt tại cửa hàng'})];
  const b = await veBienNhan(bienNhan(quay), {'vagabond.thanh_toan_web.trang_thai': () => tra.shift()});
  dung('câu Trả tại cửa hàng, không QR, không nút thẻ', chu(theoId(b.goc, 'bn-tt')).includes('TRẢ TẠI CỬA HÀNG') && !theoId(b.goc, 'bn-qr') && !theoId(b.goc, 'nut-the'));
  la('hẹn hỏi sau 5 giây', b.hen.map(x => x.ms), [NHIP_HOI]);
  await b.chayHen();
  la('còn chờ quầy thu: hẹn tiếp', b.hen.length, 1);
  await b.chayHen();
  const s = chu(theoId(b.goc, 'bn-tt'));
  dung('quầy thu xong: Đã thanh toán', s.includes('ĐÃ THANH TOÁN') && s.includes('Tiền mặt tại cửa hàng'));
  la('bước Nhận bánh', tim(theoId(b.goc, 'bn-buoc'), n => n.the === 'li').map(n => n.props.class), ['xong', 'xong', 'dang']);
  la('thôi hỏi', b.hen.length, 0);
});

await ca('Biên nhận phí giao chưa rõ: QR đòi tiền bánh, nói phí giao trả khi nhận; quay về từ trang thẻ (không token) thì hỏi ngay', async () => {
  const cs = cuaSo();
  const b = await veBienNhan(bienNhan(ttCho({phi_sau: true, so_chu: '900.000 đ', con_chu: '900.000 đ'})), {}, cs.win);
  dung('câu phí giao', chu(theoId(b.goc, 'bn-tt')).includes('Phí giao quý khách trả khi nhận bánh'));
  const r = await veBienNhan({loai: 'bien_nhan', khong_token: 1, nhan: {}, bang: {}}, {}, cuaSo('/banh/xong', cs.kho).win);
  la('khôi phục từ tab, hỏi ngay', r.hen.map(x => x.ms), [0]);
});

console.log('Bo ca kiem thanh toan ngay tren web (v638)');
loi.forEach(d => console.log('  HONG  ' + d));

/* ---------- v684 (BẢN 2 mục 3): biên nhận mới, mở app ngân hàng ---------- */
function cuaSoDt(ua, luu = new Map()) {
  const {win} = cuaSo();
  win.navigator = {userAgent: ua};
  win.location.origin = 'https://thevagabondpatisserie.com';
  win.localStorage = {getItem: k => (luu.has(k) ? luu.get(k) : null), setItem: (k, v) => luu.set(k, v)};
  return win;
}
const IPHONE = 'Mozilla/5.0 (iPhone; CPU iPhone OS 18_1 like Mac OS X) AppleWebKit/605.1.15 Mobile/15E148';
await ca('v684 điện thoại: lưới 7 app và ô Khác; chọn MB thì nút MỞ APP MB BANK đi qua VietQR deeplink đúng tài khoản Vagabond, số còn phải trả, nội dung; link không có thông tin khách; app tự điền nói đã điền sẵn', async () => {
  const luu = new Map();
  const D = bienNhan(ttCho({con: 500000, con_chu: '500.000 đ'}));
  D.bien_nhan.ten = 'N. V. An';
  const b = await veBienNhan(D, {}, cuaSoDt(IPHONE, luu));
  const app = tim(b.goc, n => n.props && n.props['data-app']).map(n => n.props['data-app']);
  la('lưới', app, ['mb', 'vcb', 'tcb', 'bidv', 'icb', 'acb', 'tpb', 'khac']);
  dung('chưa chọn app: chưa có nút mở', !theoId(b.goc, 'nut-mo-app'));
  la('điện thoại: mã QR ẩn tới khi bấm', !!theoId(b.goc, 'bn-qr'), false);
  tim(b.goc, n => n.props && n.props['data-app'] === 'mb')[0].props.onClick(); await cho();
  const nut = theoId(b.goc, 'nut-mo-app');
  la('chữ nút', chu(nut), 'MỞ APP MB BANK');
  const u = new URL(nut.props.href);
  la('VietQR deeplink', [u.origin + u.pathname, u.searchParams.get('app'), u.searchParams.get('ba'), u.searchParams.get('am'), u.searchParams.get('tn')],
    ['https://dl.vietqr.io/pay', 'mb', '0931224334@mb', '500000', CK.noi_dung]);
  la('quay về biên nhận không token', u.searchParams.get('url'), 'https://thevagabondpatisserie.com/banh/xong');
  dung('link không có tên, số điện thoại của khách', !nut.props.href.includes('An') && !nut.props.href.includes('0901234567') && !nut.props.href.includes(TOKEN));
  dung('MB tự điền', chu(theoId(b.goc, 'bn-cau-app')).includes('đã điền sẵn'));
  la('nhớ app trên máy', luu.get('vgb_app_nh'), 'mb');
  theoId(b.goc, 'nut-hien-qr').props.onClick(); await cho();
  dung('bấm thì hiện QR dự phòng', !!theoId(b.goc, 'bn-qr'));
  const c = await veBienNhan(D, {}, cuaSoDt(IPHONE, luu));
  const mb = tim(c.goc, n => n.props && n.props['data-app'] === 'mb')[0];
  dung('mở lại: đánh dấu Lần trước và chọn sẵn', chu(mb).includes('Lần trước') && !!theoId(c.goc, 'nut-mo-app'));
  tim(c.goc, n => n.props && n.props['data-app'] === 'vcb')[0].props.onClick(); await cho();
  dung('Vietcombank chỉ mở app: dặn dán thông tin đã chép', chu(theoId(c.goc, 'bn-cau-app')).includes('dán số tài khoản'));
  dung('luôn có câu giữ nguyên nội dung', chu(c.goc).includes('Vui lòng giữ nguyên nội dung chuyển khoản'));
});

await ca('v684 ô Khác: bảng đủ app theo iOS, có ô tìm; chọn app ngoài lưới thì nút mở đúng app đó', async () => {
  const b = await veBienNhan(bienNhan(ttCho()), {}, cuaSoDt(IPHONE));
  tim(b.goc, n => n.props && n.props['data-app'] === 'khac')[0].props.onClick(); await cho();
  const ma = () => tim(b.goc, n => n.props && n.props.class === 'bn6-dong').map(n => n.props['data-app']);
  dung('iOS không có app chỉ chạy Android', !ma().includes('nab') && ma().includes('shbvn'));
  tim(b.goc, n => n.the === 'input' && n.props.class === 'bn6-tim')[0].props.onInput({target: {value: 'shinhan'}}); await cho();
  la('tìm không dấu', ma(), ['shbvn']);
  tim(b.goc, n => n.props && n.props['data-app'] === 'shbvn' && n.props.class === 'bn6-dong')[0].props.onClick(); await cho();
  la('nút mở Shinhan', new URL(theoId(b.goc, 'nut-mo-app').props.href).searchParams.get('app'), 'shbvn');
});

await ca('v684 trả một phần: thẻ ghi Đã nhận và Còn thiếu, số yêu cầu là số còn phải trả; ĐƠN HÀNG có dòng Đã trả, Còn thiếu', async () => {
  const b = await veBienNhan(bienNhan(ttCho({trang_thai: 'thieu', da_thu_chu: '400.000 đ', con: 536000, con_chu: '536.000 đ'})));
  const s = chu(theoId(b.goc, 'bn-tt'));
  dung('thẻ', s.includes('536.000 đ') && s.includes('Đã nhận 400.000 đ, còn thiếu 536.000 đ'));
  la('số tiền chép là số còn phải trả', chu(tim(b.goc, n => n.props && n.props['data-chep'] === 'so')[0]).includes('536000'), true);
  const d = chu(theoId(b.goc, 'bn-don'));
  dung('đơn hàng', d.includes('Đã trả') && d.includes('400.000 đ') && d.includes('Còn thiếu'));
});

await ca('v684 thẻ ĐƠN HÀNG và NHẬN BÁNH: từng chiếc có cờ, thiệp; dĩa, nĩa mỗi món một dòng tặng kèm có ảnh; nhận bánh chỉ có phường, tên viết tắt, không số điện thoại', async () => {
  const D = bienNhan(ttCho());
  Object.assign(D.bien_nhan, {ngay_nhan: 'Thứ 3, 24/11', khung_gio: '14h - 16h', cach_nhan: 'Giao tận nơi', ten: 'N. V. An',
    nhan_banh: {tu_lay: false, noi: 'Phường Bến Thành', nguoi_nhan: 'T. Bình', la_nguoi_dat: false},
    dong: [{loai: 'banh', ma: 'BAWC00139', ten: 'Epi · Ø 12cm', sl: 2, gia: '900.000 đ', chiec: [{co: true, loi_chuc: 'Happy 30', thiep: 'ep_kim', loi_thiep: 'Thương em'}, {co: false, loi_chuc: '', thiep: '', loi_thiep: ''}]},
      {loai: 'them', ma: 'BAPK00010', ten: 'Nến số 3', sl: 1, gia: '10.000 đ'}, {loai: 'tang', muc: [{ma: 'dia', ma_mon: 'BAPK00020', sl: 5}, {ma: 'nia', ma_mon: 'BAPK00018', sl: 5}]}],
    anh: {BAWC00139: '/files/epi.webp', BAPK00020: '/files/dia.jpg', BAPK00018: '/files/nia.jpg'}});
  const b = await veBienNhan(D);
  const d = chu(theoId(b.goc, 'bn-don'));
  dung('tên web lúc đặt, cờ, thiệp', d.includes('Epi · Ø 12cm x2') && d.includes('Happy 30') && d.includes('Thiệp ép kim: “Thương em”') && d.includes('Không cờ'));
  dung('mua thêm và tặng kèm', d.includes('Nến số 3') && d.includes('Dĩa giấy bã mía x5') && d.includes('Nĩa gỗ x5') && d.includes('tặng kèm'));
  la('ảnh món, có cả dĩa, nĩa', tim(theoId(b.goc, 'bn-don'), n => n.the === 'img').map(n => n.props.src), ['/files/epi.webp', '/files/dia.jpg', '/files/nia.jpg']);
  la('món chưa có ảnh giữ ô trống cho thẳng cột', tim(theoId(b.goc, 'bn-don'), n => n.props && n.props.class === 'bn6-anh-trong').length, 1);
  const n = chu(theoId(b.goc, 'bn-nhan'));
  dung('nhận bánh', n.includes('Thứ 3, 24/11 · 14h - 16h') && n.includes('Giao tận nơi · Phường Bến Thành') && n.includes('T. Bình'));
  dung('không số điện thoại', !/\d{9,}/.test(n));
  theoId(b.goc, 'bn-ma').props.onClick(); await cho();
  la('bấm mã đơn: chép, báo đã chép', [b.chep[b.chep.length - 1], chu(theoId(b.goc, 'bn-ma'))], ['DW-2611-00123', 'Đã chép mã đơn']);
  /* Codex #606: Marketing sửa chữ ở bảng chữ thì biên nhận đổi theo; lựa chọn đã lưu và lời của khách giữ nguyên. */
  D.nhan = Object.assign({}, D.nhan, {bn684_khong_co: 'Không gắn cờ', bn684_co: 'Cờ ghi', bn684_khong_thiep: 'Không kèm thiệp',
    bn684_thiep_ep_kim: 'Thiệp vàng', bn684_dia: 'đĩa giấy', bn684_nia: 'nĩa tre', bn684_tang_kem: 'quà kèm'});
  const s2 = chu(theoId((await veBienNhan(D)).goc, 'bn-don'));
  dung('chữ theo bảng chữ', s2.includes('Không gắn cờ') && s2.includes('Cờ ghi: “Happy 30”') && s2.includes('Thiệp vàng: “Thương em”')
    && s2.includes('Không kèm thiệp') && s2.includes('Đĩa giấy x5') && s2.includes('Nĩa tre x5') && s2.includes('quà kèm'));
  dung('không còn chữ mặc định', !s2.includes('Không cờ') && !s2.includes('tặng kèm') && !s2.includes('bã mía'));
});

await ca('v684 đơn huỷ: dải xám thay tiến trình, có Nhắn The Vagabond, không nút trả tiền', async () => {
  const h = await veBienNhan(bienNhan({cach: 'bank', trang_thai: 'huy'}));
  dung('dải xám', !!theoId(h.goc, 'bn-huy') && !theoId(h.goc, 'bn-buoc') && chu(theoId(h.goc, 'bn-huy')).includes('Nhắn The Vagabond'));
  la('không nút trả tiền', [!!theoId(h.goc, 'bn-tt'), !!theoId(h.goc, 'nut-mo-app'), !!theoId(h.goc, 'nut-the')], [false, false, false]);
});

await ca('v731 thẻ ĐƠN HÀNG: chiếc có màu bánh thì màu đứng đầu dòng của chiếc; chiếc không màu và đơn cũ giữ nguyên; chữ Màu theo bảng chữ', async () => {
  const D = bienNhan(ttCho());
  Object.assign(D.bien_nhan, {dong: [
    {loai: 'banh', ma: 'BAWC00140', ten: 'CANDLE · Ø 16cm', sl: 2, gia: '1.760.000 đ', chiec: [{co: false, loi_chuc: '', thiep: '', loi_thiep: '', mau: 'Đỏ'}, {co: true, loi_chuc: 'Happy 30', thiep: '', loi_thiep: '', mau: 'Xanh Dương'}]},
    {loai: 'them', ma: 'MAU16-DO', ten: 'Chọn bánh màu Đỏ, Size 16 cm', sl: 1, gia: '120.000 đ'},
    {loai: 'banh', ma: 'BAWC00135', ten: 'Epi · Ø 12cm', sl: 1, gia: '660.000 đ', chiec: [{co: false, loi_chuc: '', thiep: '', loi_thiep: ''}]}]});
  const d = chu(theoId((await veBienNhan(D)).goc, 'bn-don'));
  dung('màu đứng đầu từng chiếc', d.includes('Màu Đỏ · Không cờ · Không thiệp') && d.includes('Màu Xanh Dương · Cờ: “Happy 30”'));
  dung('màu có phụ phí là dòng có giá', d.includes('Chọn bánh màu Đỏ, Size 16 cm') && d.includes('120.000 đ'));
  la('chỉ hai chiếc có chữ Màu', d.split('Màu ').length - 1, 2);
  D.nhan = Object.assign({}, D.nhan, {bn731_mau: 'Bánh màu {mau}'});
  const s2 = chu(theoId((await veBienNhan(D)).goc, 'bn-don'));
  dung('chữ theo bảng chữ', s2.includes('Bánh màu Đỏ · Không cờ') && !s2.includes('Màu Đỏ ·'));
});

await ca('v1146 đơn khách lên qua form: chờ Sales xác nhận thì không có gì để trả, hỏi lại mỗi 5 giây; xác nhận xong cùng trang mời trả, chọn chuyển khoản hoặc thẻ', async () => {
  const cho_xn = ttCho({trang_thai: 'cho_xn'}); delete cho_xn.ck;
  const the = {ma: 'DW261100123', k: 'khoa'};
  const b = await veBienNhan(bienNhan(cho_xn), {'vagabond.thanh_toan_web.trang_thai': () => ttCho({da_xn: 1, the})});
  const c1 = chu(b.goc);
  dung('nói chờ xác nhận, có số tiền', chu(theoId(b.goc, 'bn-tt')).includes('CHỜ XÁC NHẬN ĐƠN') && c1.includes('936.000 đ') && c1.includes('chưa cần thanh toán'));
  dung('không hứa xác nhận sau khi trả', !c1.includes('xác nhận sau khi quý khách thanh toán') && !c1.includes('Chuyển khoản'));
  dung('bỏ hẳn câu dưới tiến trình (anh Việt 28/12)', !c1.includes('đặt lại') && tim(b.goc, n => n.props && n.props.class === 'bn-cau').length === 0);
  la('không có đường trả', ['nut-the', 'nut-chep', 'bn-qr', 'bn-cach'].map(i => !!theoId(b.goc, i)), [false, false, false, false]);
  la('hẹn hỏi lại', b.hen.map(x => x.ms), [NHIP_HOI]);
  await b.chayHen();
  dung('đã xác nhận, mời trả', chu(b.goc).includes('đã xác nhận đơn') && !!theoId(b.goc, 'nut-chep'));
  la('mở sẵn chuyển khoản', [!!theoId(b.goc, 'bn-cach'), !!theoId(b.goc, 'nut-the')], [true, false]);
  tim(theoId(b.goc, 'bn-cach'), n => n.props['data-cach'] === 'the')[0].props.onClick(); await cho();
  la('chọn thẻ: hai loại thẻ', [!!theoId(b.goc, 'nut-the'), !!theoId(b.goc, 'nut-atm'), !!theoId(b.goc, 'nut-chep')], [true, true, false]);
  for (const id of ['nut-the', 'nut-atm']) { theoId(b.goc, id).props.onClick(); await cho(); }
  la('gửi đúng loại thẻ khách bấm', b.vet.filter(x => x[0] === 'vagabond.onepay.tao_gd').map(x => x[1].the), ['card', 'atm']);
  const t2 = await veBienNhan(bienNhan(ttCho()));
  la('đơn web thường không có ô chọn cách', !!theoId(t2.goc, 'bn-cach'), false);
});

console.log(dat + ' ca dat, ' + hong + ' ca hong, tong ' + (dat + hong) + ' ca.');
process.exit(hong ? 1 : 0);
