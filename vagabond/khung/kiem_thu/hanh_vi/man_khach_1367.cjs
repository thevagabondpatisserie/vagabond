/* v1367: màn hình khách ở quầy. Nạp NGUYÊN app_bep.js và NGUYÊN trang man-hinh-khach.html,
 * nối hai bên bằng một kênh giả, bấm đúng nút thu ngân bấm. Chỉ máy chủ và giờ là giả, tên và mã bịa.
 * Chạy: node vagabond/khung/kiem_thu/gia_lap_trang.js --man-khach */
'use strict';
const assert = require('assert'), fs = require('fs'), path = require('path'), vm = require('vm');
const { run, g, tl } = require('./phan_quyen_a_1113.cjs');
const { taiLieuGia } = require('./dom_gia');
const QR = fs.readFileSync(path.join(__dirname, '../../../public/js/vendor/qrcode.js'), 'utf8');
const VQR = fs.readFileSync(path.join(__dirname, '../../../public/js/qr_chuyen_khoan.js'), 'utf8');
const TRANG = fs.readFileSync(path.join(__dirname, '../../../www/man-hinh-khach.html'), 'utf8').match(/<script>([\s\S]*?)<\/script>/)[1];
const cho = async () => { for (let i = 0; i < 12; i++) await new Promise(r => setImmediate(r)); };

/* Giờ giả chung: tới(ms) chạy đúng các hẹn đến lượt. */
let gio = Date.UTC(2027, 0, 1, 9), hen = [], so = 0;
const dat = lap => (f, ms) => { hen.push({ id: ++so, f, ms: ms || 0, luc: gio + (ms || 0), lap }); return so; };
const bo = id => { hen = hen.filter(x => x.id !== id); };
async function toi(ms) {
  const het = gio + ms;
  for (;;) {
    const x = hen.filter(y => y.luc <= het).sort((a, b) => a.luc - b.luc)[0];
    if (!x) break;
    gio = Math.max(gio, x.luc);
    if (x.lap) x.luc = gio + Math.max(1, x.ms); else bo(x.id);
    x.f(); await cho();
  }
  gio = het;
}
class Ngay extends Date { constructor(...a) { a.length ? super(...a) : super(gio); } static now() { return gio; } }
const gioGia = { Date: Ngay, setTimeout: dat(0), setInterval: dat(1), clearTimeout: bo, clearInterval: bo };

/* Kênh giả: phát cho mọi bên trừ người gửi, chép sâu như trình duyệt thật. */
const ben = new Set(); let tin = [];
function Kenh() { ben.add(this); this.postMessage = m => { m = JSON.parse(JSON.stringify(m)); tin.push(m); [...ben].forEach(k => { if (k !== this && k.onmessage) k.onmessage({ data: m }); }); }; }

const khoMay = {}; /* localStorage của trang khách, giữ qua lần mở lại */
let anhHong = new Set();
function moTrang() {
  const d = taiLieuGia();
  for (const id of ['man', 'qc', 'nutTo']) { const o = d.createElement('div'); o.setAttribute('id', id); d.body.appendChild(o); }
  d.addEventListener = () => {};
  const c = Object.assign({ document: d, console, URLSearchParams, navigator: {}, location: { search: '' }, addEventListener() {}, innerWidth: 1366, innerHeight: 768, BroadcastChannel: Kenh,
    localStorage: { getItem: k => khoMay[k] ?? null, setItem: (k, v) => { khoMay[k] = String(v); } },
    Image: function () { Object.defineProperty(this, 'src', { set: u => setImmediate(() => anhHong.has(u) ? this.onerror() : this.onload()) }); } }, gioGia);
  c.window = c; vm.createContext(c); vm.runInContext(QR, c); vm.runInContext(VQR, c); vm.runInContext(TRANG, c);
  const kenhCuaTrang = [...ben].slice(-1)[0];
  return { man: () => d.getElementById('man').innerHTML, qc: () => d.getElementById('qc').innerHTML, che: () => d.body.getAttribute('data-che'), nhan: m => kenhCuaTrang.onmessage({ data: m }), dong: () => ben.delete(kenhCuaTrang) };
}

const QC = [{ loai: 'mua', ten: 'Hộp mẫu "Tên Mẫu"', anh: '/files/mau-1.jpg', gia: 500000, nhan: 'Mùa mẫu', den: '2027-02-01' }, { loai: 'moi', ten: 'Món mới mẫu', anh: '/files/mau-2.jpg', gia: 60000, nhan: 'Món mới' },
  { loai: 'moi', ten: 'Trang hết hạn', anh: '/files/mau-3.jpg', den: '2026-12-31' }, { loai: 'moi', ten: 'Trang hỏng hình', anh: '/files/hong.jpg' }, { loai: 'moi', ten: 'Trang chen mã', anh: 'javascript:alert(1)' }];
const BILL = them => Object.assign({ doctype: 'Sales Invoice', name: 'HD-MAU-1', docstatus: 0, vgb_tam_tinh: 1, vgb_huy: 0, vgb_quay: 'TCV', vgb_so_ban: '8', custom_nguon: 'QR tại bàn', vgb_pt_thanh_toan: '', customer: 'KL9000001', customer_name: 'Khách Mẫu Kín Tên',
  contact_mobile: '0900000001', tax_id: '0000000001', creation: '2027-01-01 15:00:00', posting_date: '2027-01-01', grand_total: 235000, net_total: 235000, discount_amount: 0, custom_pancake_display_id: 'TCVMAU01',
  items: [{ name: 'a', item_code: 'TPM-90001', item_name: 'Bánh mẫu dâu', item_group: 'Entremet', qty: 2, rate: 90000, amount: 180000 }, { name: 'b', item_code: 'TPM-90002', item_name: 'Trà mẫu', item_group: 'Trà', qty: 1, rate: 55000, amount: 55000 }] }, them || {});
let bill = BILL(), sepay = { nhan: 0, du: 0 }, hoi = [];
g.reply = async (m, a) => {
  const t = m.split('.').pop(); hoi.push([t, a || {}]);
  if (t === 'cau_hinh_ban_hang') return { quay: [{ ma: 'TCV', ten: 'Quầy mẫu', tai_cho: 'Tại chỗ', mang_ve: 'Mang về' }], nguon: [{ v: 'Tại chỗ', pt: ['Tiền mặt', 'Chuyển khoản'] }, { v: 'QR tại bàn', pt: ['Tiền mặt', 'Chuyển khoản'] }],
    pt: [{ v: 'Tiền mặt', ten: 'Tiền mặt' }, { v: 'Chuyển khoản', ten: 'Chuyển khoản' }], tien_to: { TCV: 'TCV' }, qr_quay: { bank: 'MB', bin: '970422', stk: 'VQRQALEAF2999', ten: 'CONG TY MAU' } };
  if (t === 'quang_cao') return { ds: QC };
  if (m === 'frappe.client.get') return JSON.parse(JSON.stringify(Object.assign({}, bill, { name: (a && a.name) || bill.name })));
  if (m === 'frappe.client.get_list') return a && a.doctype === 'Item' ? [{ name: 'TPM-90001', image: '/files/banh-mau.jpg', item_name: 'Bánh mẫu dâu' }] : [];
  if (t === 'pos_kiem_sepay') return sepay;
  if (t === 'pos_chot') { bill.docstatus = 0; bill.vgb_tam_tinh = 0; bill.vgb_pt_thanh_toan = a.pt; return { grand_total: 235000 }; }
  if (t === 'pos_ds_bill') return { bill: [], tam_cu: [] };
  return {};
};
const mo = async ten => { await run('go(function(){return scrPosBill("' + ten + '");})'); await cho(); };
const bam = async s => { const o = tl.querySelectorAll(s); assert(o.length, 'có ' + s); o[0].click(); await cho(); };
const goiCuoi = () => tin.filter(x => x.loai === 'trang_thai').slice(-1)[0];
const KIN = ['Khách Mẫu Kín Tên', '0900000001', 'KL9000001', '0000000001'];

exports.main = async function () {
  Object.assign(g, gioGia, { BroadcastChannel: Kenh, screen: { isExtended: true } });
  vm.runInContext(QR, g); vm.runInContext(VQR, g);
  run('rawCall=function(m,a){return window.reply(m,a);};S.roles=["System Manager","Sales User"];confirmSheet=async function(){return true;};');
  anhHong = new Set(['/files/hong.jpg']);
  await run('cfgBanHang()'); run('posQuay=CFGBH.quay[0];posDon=posMoi();');

  /* 1. Khách ăn tại bàn ra quầy: mở bill là màn khách hiện món, tiền; chọn Chuyển khoản là có mã QR. */
  const k = moTrang();
  assert(k.man().includes('Kính chào Quý khách'));
  await mo('HD-MAU-1');
  assert(k.man().includes('Bánh mẫu dâu') && k.man().includes('235.000 đ'), 'mở bill của bàn thì màn khách hiện bill');
  assert(k.man().includes('/files/banh-mau.jpg'), 'dòng bill thiếu ảnh thì máy tự hỏi ảnh món');
  assert.strictEqual(k.che(), 'don');
  await bam('[data-pt="Chuyển khoản"]');
  assert.strictEqual(k.che(), 'qr');
  const nd = goiCuoi().qr;
  assert(k.man().includes('data:image/svg+xml') && nd.tien === 235000, 'chọn Chuyển khoản thì hiện mã QR đúng số tiền');
  assert(tl.getElementById('pbQr').innerHTML.includes(nd.nd), 'nội dung chuyển khoản trùng với mã trên màn thu ngân');
  KIN.forEach(x => assert(!JSON.stringify(tin).includes(x) && !k.man().includes(x), 'không lộ ' + x));

  /* 2. Nhịp ba giây gửi lại đúng gói cũ: không vẽ lại, mã QR không chớp. */
  const nut = k.man(); await toi(4000); assert.strictEqual(k.man(), nut);

  /* 3. Tiền về: cả hai màn báo đã nhận; không rò sang giỏ hàng đang dở ở màn Tính tiền. */
  run('posSepayMa="GIOKHAC";posSepayNhan=7;posSepayGoiY=3;posSepayNhieu=null;');
  sepay = { nhan: 235000, du: 1 }; await toi(6000);
  assert(k.man().includes('Đã nhận 235.000 đ'), 'tiền về thì màn khách báo ngay');
  assert.deepStrictEqual(JSON.parse(run('JSON.stringify([posSepayMa,posSepayNhan,posSepayGoiY,posSepayNhieu])')), ['GIOKHAC', 7, 3, null], 'số tiền của bill không ghi đè giỏ đang dở');
  const dem = hoi.filter(x => x[0] === 'pos_kiem_sepay').length; await toi(20000);
  assert.strictEqual(hoi.filter(x => x[0] === 'pos_kiem_sepay').length, dem, 'đã đủ tiền thì thôi hỏi');

  /* 4. Chốt: cảm ơn rồi về quảng cáo. */
  await bam('#pbChot');
  assert(k.man().includes('<h1>Cảm ơn Quý khách</h1>') && k.man().includes('235.000'), 'chốt xong thì cảm ơn');
  await toi(9000);
  assert(!k.man().includes('235.000')); assert.strictEqual(k.che(), 'ranh');

  /* 5. Rời màn bill mà chưa thu: số tiền của bàn này không nằm lại. */
  bill = BILL(); sepay = { nhan: 0, du: 0 };
  await mo('HD-MAU-1'); assert(k.man().includes('Bánh mẫu dâu'));
  await run('go(scrPosDs)'); await cho(); await toi(3500);
  assert(!k.man().includes('Bánh mẫu dâu'), 'quay ra danh sách thì màn khách về quảng cáo');

  /* 6. Xem bill KHÔNG chờ thu thì màn khách đứng yên. */
  for (const [ten, doi] of [['đã ghi sổ', { docstatus: 1 }], ['đã huỷ', { vgb_huy: 1 }], ['đã chốt chờ ghi sổ', { vgb_tam_tinh: 0, vgb_pt_thanh_toan: 'Tiền mặt' }]]) {
    bill = BILL(doi); tin = []; await mo('HD-MAU-2'); await toi(4000);
    assert(!JSON.stringify(tin).includes('Bánh mẫu dâu') && !k.man().includes('Bánh mẫu dâu'), 'bill ' + ten + ' không lên màn khách');
  }

  /* 6b. Codex PR 1441: câu trả lời tiền về của lần mở TRƯỚC đến muộn, sau khi bill đã sửa và mở lại. */
  bill = BILL({ vgb_pt_thanh_toan: 'Chuyển khoản' }); let tra = null; sepay = new Promise(r => { tra = r; });
  await mo('HD-MAU-1'); await toi(5500);
  bill = BILL({ vgb_pt_thanh_toan: 'Chuyển khoản', grand_total: 300000, net_total: 300000 }); await mo('HD-MAU-1');
  assert(k.man().includes('300.000 đ')); sepay = { nhan: 0, du: 0 };
  tra({ nhan: 235000, du: 1 }); await cho();
  assert(k.man().includes('300.000 đ') && !k.man().includes('Đã nhận'), 'trả lời muộn không kéo màn khách về số cũ');
  const hoiTruoc = hoi.filter(x => x[0] === 'pos_kiem_sepay').length; await toi(11000);
  assert(hoi.filter(x => x[0] === 'pos_kiem_sepay').length >= hoiTruoc + 2, 'nhịp hỏi của lần mở mới vẫn chạy');
  sepay = { nhan: 300000, du: 1 }; await toi(5500); assert(k.man().includes('Đã nhận 300.000 đ'));
  await run('go(scrPosDs)'); await cho(); await toi(3500);

  /* 7. Combo giữ tiền thật của dòng. */
  const cb = JSON.parse(run('JSON.stringify(cfdDungGoi({mon:cfdMonBill([{ten:"Combo mẫu",item_code:"X",qty:2,rate:99999,combo_tien:150000}],{})},{},150000,null,"T",1,""))'));
  assert.deepStrictEqual([cb.mon[0].tien, cb.tong, cb.giam], [150000, 150000, 0]);

  /* 8. Quảng cáo: bỏ trang hết hạn, trang hỏng hình, trang có địa chỉ lạ; chạy vòng. */
  const thay = new Set();
  for (let i = 0; i < 12; i++) { await toi(8000); ['Hộp mẫu', 'Món mới mẫu', 'Trang hết hạn', 'Trang hỏng hình', 'Trang chen mã', 'hong.jpg', 'javascript'].forEach(x => { if (k.qc().includes(x)) thay.add(x); }); }
  assert.deepStrictEqual([...thay].sort(), ['Hộp mẫu', 'Món mới mẫu']);

  /* 9. Dữ liệu lạ không làm trắng màn. */
  for (const m of [null, {}, { gt: 9, loai: 'trang_thai' }, { gt: 1, loai: 'quang_cao', ds: 'x' }, { gt: 1, loai: 'quang_cao', luc: gio, ds: [null, 5, { anh: 3 }] }, { gt: 1, loai: 'la' }]) k.nhan(m);
  assert(k.man().includes('Kính chào Quý khách'));
  assert.strictEqual(k.che(), 'loi', 'hết trang dùng được thì về lời chào');
  k.nhan({ gt: 1, loai: 'quang_cao', luc: gio, ds: QC });

  /* 10. Hai tab tính tiền cùng mở: bám một tab, tab đó im quá chín mươi giây mới nhường. */
  const don = (tab, ten) => ({ gt: 1, loai: 'trang_thai', tab, luc: gio, man: 'don', quay: 'Q', mon: [{ ten, sl: 1, tien: 1000, anh: '' }], tong: 1000, giam: 0, tra: 1000, pt: '', qr: null });
  await run('go(scrPosDs)'); await toi(95000);
  k.nhan(don('A', 'Món tab A')); k.nhan(don('B', 'Món tab B')); assert(k.man().includes('Món tab A'));
  await toi(95000); assert(!k.man().includes('Món tab A'), 'tab tính tiền tắt thì bill không nằm lại');
  k.nhan(don('B', 'Món tab B')); assert(k.man().includes('Món tab B'));

  /* 11. Đóng mở lại trang, chưa ai phát: vẫn chạy quảng cáo đã nhớ. Quá ba ngày thì thôi, giá có thể đã đổi. */
  k.dong(); ben.clear();
  const k2 = moTrang(); await cho(); assert.strictEqual(k2.che(), 'ranh'); assert(k2.qc().includes('Hộp mẫu'));
  k2.dong(); gio += 4 * 86400000;
  const k3 = moTrang(); await cho(); assert.strictEqual(k3.che(), 'loi');

  /* 12. Codex PR 1441: đang hiện đúng trang hết hạn lúc qua ngày, danh sách từ hai trang còn một. */
  k3.dong(); ben.clear(); hen = []; anhHong = new Set();
  const ngay = new Date(gio).toISOString().slice(0, 10);
  const k4 = moTrang(); k4.nhan({ gt: 1, loai: 'quang_cao', luc: gio, ds: [{ loai: 'hinh', ten: 'Banner hết hôm nay', anh: '/files/mau-a.jpg', den: ngay }, { loai: 'moi', ten: 'Món còn bán', anh: '/files/mau-b.jpg' }] });
  await toi(2000); assert(k4.qc().includes('mau-a.jpg'), 'đang hiện banner');
  gio += 86400000; await toi(20000);
  assert(!k4.qc().includes('mau-a.jpg'), 'banner hết hạn không được nằm lại'); assert(k4.qc().includes('Món còn bán'));
  const giu = k4.qc(); await toi(40000); assert.strictEqual(k4.qc(), giu, 'còn một trang thì giữ yên, không nháy');
  console.log('man_khach_1367: đạt');
};
