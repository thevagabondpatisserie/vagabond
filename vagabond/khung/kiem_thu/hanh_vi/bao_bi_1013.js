/* v1013 thông tin mua bao bì: nạp NGUYÊN app_bep.js, mở đúng bốn màn thật, bấm đúng nút, đọc tham
 * số app gửi máy chủ giả. Dữ liệu giả. In OK khi đạt.
 *   node bao_bi_1013.js */
'use strict';
const fs = require('fs'), path = require('path'), vm = require('vm'), assert = require('assert');
const dom = require('./dom_gia.js');
const qsa = dom.ElementGia.prototype.querySelectorAll;
dom.ElementGia.prototype.querySelectorAll = function (q) {
  try { return qsa.call(this, q); } catch (e) { if (/khong hieu/.test(e.message)) return []; throw e; }
};
async function nghi() { for (let i = 0; i < 80; i++) await Promise.resolve(); await new Promise(r => setImmediate(r)); }
let src = fs.readFileSync(path.resolve(__dirname, '../../../public/js/app_bep.js'), 'utf8');
const k = src.lastIndexOf('\n})();');
const KICH = new vm.Script(src.slice(0, k) + '\nwindow.__k = { chay: function (c) { return eval(c); } };' + src.slice(k), { filename: 'app_bep.js' });
const ban = x => JSON.parse(JSON.stringify(x));
const bang = (a, b, c) => assert.strictEqual(JSON.stringify(a), JSON.stringify(b), c);

function app(tra) {
  const tl = dom.taiLieuGia(), goi = []; let hen = {}, soHen = 0;
  tl.addEventListener = () => {}; tl.readyState = 'loading';
  if (!tl.head) tl.head = tl.createElement('head');
  if (!tl.documentElement) tl.documentElement = tl.createElement('html');
  const vgb = tl.createElement('div'); vgb.id = 'vgb'; tl.body.appendChild(vgb);
  const kho = () => { const x = {}; return { getItem: i => (i in x ? x[i] : null), setItem: (i, v) => { x[i] = String(v); }, removeItem: i => { delete x[i]; }, key: i => Object.keys(x)[i] || null, get length() { return Object.keys(x).length; } }; };
  const g = { console: { log() {}, warn() {}, error() {}, info() {} }, document: tl, navigator: { userAgent: 'node', onLine: true },
    location: { href: 'https://app.x/bep', pathname: '/bep', hostname: 'app.x', search: '', hash: '', origin: 'https://app.x', replace() {}, reload() {} },
    history: { pushState() {}, replaceState() {}, back() {}, state: null }, frappe: { session: { user: 'mua@vagabond.invalid' }, csrf_token: 'x' },
    localStorage: kho(), sessionStorage: kho(), fetch: () => new Promise(() => {}), setTimeout: f => { hen[++soHen] = f; return soHen; }, clearTimeout: i => { delete hen[i]; },
    setInterval: () => 0, clearInterval() {}, requestAnimationFrame: f => f(), matchMedia: () => ({ matches: false, addEventListener() {}, addListener() {} }),
    addEventListener() {}, removeEventListener() {}, getComputedStyle: () => ({}), URL, URLSearchParams, Blob, Intl, TextEncoder };
  g.window = g; g.self = g; g.__bao = []; g.__chon = [];
  g.__api = (m, a) => { goi.push({ m, a: ban(a || {}) }); const r = tra[m]; return Promise.resolve(ban((typeof r === 'function' ? r(a) : r) || {})); };
  vm.createContext(g); KICH.runInContext(g);
  const chay = c => g.__k.chay(c);
  chay('rawCall = function (m, a) { return window.__api(m, a); }; S.user = "mua@vagabond.invalid"; S.roles = ["System Manager"];' +
    'toast = function (c) { window.__bao.push(String(c)); }; confirmSheet = function () { return Promise.resolve(true); }; chonSheet = confirmSheet;' +
    'hoiChon = function (t, mo, ds) { var x = window.__chon.shift(); return Promise.resolve(x === undefined ? null : x); }; hoiNhap = function () { return Promise.resolve(window.__nhap); }; go = function () {};');
  const tim = q => tl.body.querySelector(q);
  return { g, chay, goi, tim, chu: () => String(tl.body.innerHTML),
    bam: async q => { const e = tim(q); assert(e, 'không thấy ' + q); e.click(); await nghi(); },
    go: async (q, v) => { const e = tim(q); assert(e, 'không thấy ' + q); e.value = v; e.dispatchEvent({ type: 'input', bubbles: true, target: e }); await nghi(); },
    hen: async () => { const ds = Object.values(hen); hen = {}; ds.forEach(f => f()); await nghi(); },
    cuoi: m => { const d = goi.filter(x => x.m === m); return d.length ? d[d.length - 1].a : null; } };
}

const CAI = { nhom: 'Bao bì', phan: ['Hộp lớn', 'Hộp con', 'Đế, khay', 'Túi', 'Thiệp, tem'], dong: ['Thùng riêng', 'Lồng sẵn cả bộ'],
  bo_phan: [{ ma: 'Bếp Giả - TV', ten: 'Bếp Giả' }, { ma: 'Sales Giả - TV', ten: 'Sales Giả' }], bo: ['Hộp Tết 2026'] };
const RIENG = 'Đóng thùng riêng, ghi tên hàng và số lượng ngoài thùng.';
function mon(ma, ten, xin, bb, them) {
  return Object.assign({ ma, ten, dvt: 'Cái', xin, mua: xin, gia: 1000, ton: 0, cho_ve: 0, thue: 8, ngay_can: '2099-01-20', hang: [], hang_chon: -1, phieu: [{ phieu: 'YC-1', bo_phan: '', xin, ngay: '2099-01-20' }],
    dan: '', giao: '', lam_ngay: 0, it_nhat: 0, bb }, them);
}
const GOM = () => ({ so_phieu: 1, bao_bi: { cai: CAI, bo: { 'Hộp Tết 2027': [{ ma: 'LON', ten: 'Hộp lớn' }, { ma: 'CON', ten: 'Hộp con' }, { ma: 'DE', ten: 'Đế hộp con' }] } }, nhom: [
  { ncc: 'NCC-A', ten_ncc: 'Bao bì Giả A', so_mon: 3, so_phieu: 1, vuong: [{ loai: 'Đóng chung, phải tách', lan: 3, ngay: '2026-12-12', ghi: 'Hộp và đế' }], mon: [
    mon('LON', 'Hộp lớn Tết 2027', 500, { phan: 'Hộp lớn', bo: 'Hộp Tết 2027', so: 1 }, { dan: RIENG, giao: 'Sales Giả - TV', lam_ngay: 25, it_nhat: 800 }),
    mon('CON', 'Hộp con Tết 2027', 2000, { phan: 'Hộp con', bo: 'Hộp Tết 2027', so: 4 }, { dan: RIENG, giao: 'Bếp Giả - TV' }),
    mon('BOT', 'Bột mì giả', 7, null)] },
  { ncc: 'NCC-B', ten_ncc: 'Nhà Giả B', so_mon: 1, so_phieu: 1, vuong: [], mon: [mon('DUONG', 'Đường giả', 5, null)] }] });

async function gom() {
  const a = app({ 'vagabond.gom_mua.ds': GOM(), 'vagabond.gom_mua.chot': { ghi_chu: 'xong', don: '' } });
  await a.chay('scrGomMua()'); await nghi();
  assert(/Kho từng báo với nhà cung cấp này[\s\S]*Đóng chung, phải tách · 3 lần, gần nhất 12\/12\/2026\. Hộp và đế/.test(a.chu()), 'vướng cũ dưới tên nhà cung cấp');
  assert(/Chưa ai xin 1 phần: Đế hộp con/.test(a.chu()), 'nhắc phần còn thiếu của bộ');
  assert(/Đặt trước 26\/12/.test(a.chu()), 'ngày cần 20/01 trừ 25 ngày');
  assert(/Ít nhất 800/.test(a.chu()), 'dưới mức đặt ít nhất');
  assert(!a.tim('[data-gmdan="BOT"]'), 'món thường chưa có lời dặn thì không chiếm chỗ');
  assert.strictEqual(a.tim('[data-gmbosl="0"]').value, '500');
  /* Đặt theo bộ: 900 bộ ra 900 hộp lớn, 3.600 hộp con, ô số và chip đổi ngay. */
  await a.go('[data-gmbosl="0"]', '900');
  bang([a.tim('[data-gmsl="LON"]').value, a.tim('[data-gmsl="CON"]').value], ['900', '3.600']);
  assert(!/Ít nhất 800/.test(a.tim('[data-gmchips="LON"]').innerHTML), 'đủ mức thì hết nhắc');
  await a.go('[data-gmsl="CON"]', '100');
  assert(/lệch số bộ/.test(a.tim('[data-gmbotrong="0"]').innerHTML), 'sửa lẻ một phần thì báo lệch');
  await a.go('[data-gmbosl="0"]', '900');
  /* Sửa lời dặn, đổi bộ phận nhận. */
  await a.bam('[data-gmdan="CON"]');
  await a.bam('[data-gmdmau="0"]');
  await a.bam('[data-gmdmau="1"]');
  a.g.__chon = ['Sales Giả - TV'];
  await a.bam('[data-gmdgiao]');
  await a.bam('[data-gmdok]');
  bang(a.chay('SD_MAN.gom_mua.lay()').dan, { CON: { dan: 'Lồng sẵn thành bộ.', giao: 'Sales Giả - TV' } }, 'bản nháp giữ lời dặn');
  /* Tải lại trang: lời dặn đã sửa quay lại. */
  const nhap = JSON.stringify(a.chay('SD_MAN.gom_mua.lay()'));
  const b = app({ 'vagabond.gom_mua.ds': GOM() });
  b.chay('SD_MAN.gom_mua.dat(' + nhap + ')'); await b.chay('scrGomMua()'); await nghi();
  assert(/Lồng sẵn thành bộ/.test(b.chu()), 'mở lại bản nháp');
  await a.bam('[data-gmchot="0"]'); await nghi();
  bang(JSON.parse(a.cuoi('vagabond.gom_mua.chot').dong), [
    { ma: 'LON', sl: 900, dan: RIENG, giao: 'Sales Giả - TV' }, { ma: 'CON', sl: 3600, dan: 'Lồng sẵn thành bộ.', giao: 'Sales Giả - TV' }, { ma: 'BOT', sl: 7, dan: '', giao: '' }]);
  bang(a.chay('GM.dan'), {}, 'chốt xong thì bỏ lời dặn đã sửa');
  /* Hàng mua của nhà khác mà chưa sửa lời dặn: không gửi, máy chủ điền theo nhà đó. */
  const h = { ten: 'X', ncc: 'NCC-B', ten_ncc: 'B', gia: 1, dvt: '', he_so: 0, ngay: '' };
  const c = a.chay('GM.d = { bao_bi: {}, nhom: [] }; GM.dan = {}; gmDongChot({ ncc: "NCC-A", mon: [' + JSON.stringify(mon('Z', 'Z', 3, null, { hang: [h], hang_chon: 0, dan: 'câu của A' })) + '] })');
  bang(c, [{ ma: 'Z', sl: 3, ten: 'X', ncc: 'NCC-B' }]);
  /* Máy chủ không đọc được phần bao bì: màn vẫn chốt như cũ. */
  bang(a.chay('GM.d = { bao_bi: null, nhom: [] }; gmDongChot({ ncc: "NCC-A", mon: [{ ma: "Q", mua: 2 }] })'), [{ ma: 'Q', sl: 2 }]);
}

async function danhMuc() {
  let gy = { phan: 'Hộp con', bo: 'Hộp Tết 2027', so: 4, giu: 'Bếp Giả - TV', dong: 'Thùng riêng', ngay: 25, it_nhat: 500, tu: 'Hộp con Tết 2026' };
  const a = app({ 'vagabond.danh_muc.cai_dat': { nhom: [{ ten: 'Bao bì' }, { ten: 'Bột' }], loai: [{ k: 'nvl', ten: 'Nguyên vật liệu', mua: 1, ban: 0, ton: 1 }, { k: 'thanh_pham', ten: 'Thành phẩm', mua: 0, ban: 1, ton: 1 }], ly_do: [], tao_duoc: 1, diem_gia: [], bao_bi: CAI },
    'vagabond.danh_muc.xem_truoc': x => ({ trung: [], canh_bao: [], bao_bi: x.nhom === 'Bao bì' ? gy : null }), 'vagabond.danh_muc.tao': { ma: 'BPKG90001', ten: 'x', nhom: 'Bao bì', dvt: 'Cái' },
    'vagabond.danh_muc.gan_day': { mon: [{ name: 'BPKG90009', item_name: 'Túi giả', item_group: 'Bao bì', day_duoc: 0 }, { name: 'NVLT90009', item_name: 'Bột giả', item_group: 'Bột', day_duoc: 0 }] },
    'vagabond.bao_bi.xem': { ma: 'BPKG90009', ten: 'Túi giả', v: { phan: 'Túi', bo: '', so: 0, giu: '', dong: '', ngay: 0, it_nhat: 0 }, tu: '', cai: CAI }, 'vagabond.bao_bi.luu': { ok: 1 } });
  await a.chay('scrDanhMuc()'); await nghi();
  a.chay('dmVe = { nhom: "Bao bì", loai: "thanh_pham", ten: "Hộp con Tết 2027", quy_cach: "", gia: "", bep: "", mo_ta: "", dvt: "", tien_to: "" }; dmDraw()');
  assert(!a.tim('[data-bbkhung]'), 'hàng bán ra không hỏi thông tin mua');
  a.chay('dmVe.loai = "nvl"; dmDraw()'); await a.hen();
  assert(/Đã chép sẵn từ <b>Hộp con Tết 2026<\/b>/.test(a.tim('[data-bbkhung]').innerHTML), 'báo chép từ mùa trước');
  assert.strictEqual(a.tim('[data-bbso="so"]').value, '4');
  /* Người dùng sửa thì gợi ý về sau không đè. */
  await a.bam('[data-bbchip="dong"][data-bbv="Lồng sẵn cả bộ"]');
  await a.go('[data-bbso="ngay"]', '30');
  gy = Object.assign({}, gy, { ngay: 40, it_nhat: 700 });
  a.chay('dmHoiXem()'); await a.hen();
  await a.bam('#dmTao');
  bang(JSON.parse(a.cuoi('vagabond.danh_muc.tao').bao_bi), { phan: 'Hộp con', bo: 'Hộp Tết 2027', so: 4, giu: 'Bếp Giả - TV', dong: 'Lồng sẵn cả bộ', ngay: 30, it_nhat: 700, banh: '' });
  bang(a.chay('dmVe.bb').cham, {}, 'mã sau bắt đầu lại');
  /* Mã cũ: chỉ bao bì có nút, lưu đúng mã, số gõ hỏng thì không gửi. */
  await a.chay('dmTimChay()'); await nghi();
  assert(a.tim('[data-dmbb="BPKG90009"]') && !a.tim('[data-dmbb="NVLT90009"]'));
  await a.bam('[data-dmbb="BPKG90009"]');
  a.g.__chon = ['moi']; a.g.__nhap = ' Bộ  mới giả ';
  const trongHop = q => { const ds = a.g.document.body.querySelectorAll(q); return ds[ds.length - 1]; };
  trongHop('[data-bbchon="bo"]').click(); await nghi();
  let o = trongHop('[data-bbso="so"]'); o.value = 'abc'; o.dispatchEvent({ type: 'input', bubbles: true, target: o });
  await a.bam('[data-bbluu]');
  assert(!a.cuoi('vagabond.bao_bi.luu'), 'số hỏng không gửi');
  o = trongHop('[data-bbso="so"]'); o.value = '2'; o.dispatchEvent({ type: 'input', bubbles: true, target: o });
  await a.bam('[data-bbluu]');
  const l = a.cuoi('vagabond.bao_bi.luu');
  bang([l.item_code, JSON.parse(l.bao_bi).bo, JSON.parse(l.bao_bi).so], ['BPKG90009', 'Bộ mới giả', 2]);
}

const PNK = ten => ({ doctype: 'Purchase Receipt', name: ten, docstatus: 0, supplier: 'N', supplier_name: 'Nhà Giả', posting_date: '2099-01-01', modified: 'm',
  items: [{ name: ten + '-1', item_code: 'BOT', item_name: 'Bột giả', qty: 10, uom: 'Kg', rate: 1, warehouse: 'Kho Giả - TV', vgb_giao_cho: 'Bếp Giả - TV', vgb_dan_ncc: 'Để riêng' }] });
async function nhapKho() {
  const tra = { 'frappe.client.get': x => PNK(x.name), 'vagabond.nhan_hang.ghi_phieu_nhap': { phieu: 'P1' }, 'vagabond.nhan_hang.ghi_nhieu_phieu': { phieu: ['P1', 'P2'] }, 'vagabond.nhan_hang.tao_phieu': { dot: 1, phieu: 'P3', con_lai: 0 },
    'vagabond.nhan_hang.chi_tiet': { name: 'PO1', ncc: 'Nhà Giả', dot_toi: 1, so_mon_con: 1, lich_su: [], mon: [{ dong: 'd1', ma: 'BOT', ten: 'Bột giả', dvt: 'Kg', kho: 'Kho Giả - TV', sl_dat: 5, sl_da_nhan: 0, sl_con: 5, giao: 'Bếp Giả', dan: 'Để riêng' }] } };
  let a = app(tra);
  await a.chay('scrRecvDoc("P1")'); await nghi();
  assert(/Giao cho <b>Bếp Giả<\/b>[\s\S]*Đã dặn: Để riêng/.test(a.chu()), 'Kho thấy giao cho ai, đã dặn gì');
  assert(!a.tim('#nhkVuongGhi'), 'chưa chọn thì không bày ô chữ');
  await a.bam('#rcvSub');
  assert(!('vgb_vuong' in a.cuoi('vagabond.nhan_hang.ghi_phieu_nhap').doc), 'hàng ổn thì không gửi gì');
  await a.bam('[data-nhkv="Thiếu"]'); await a.bam('[data-nhkv="Gần hết hạn"]'); await a.go('#nhkVuongGhi', ' 2 bao rách ');
  bang([a.chay('SD_MAN.nhap_kho.lay()').vuong, a.chay('SD_MAN.nhap_kho.lay()').vuong_ghi], [['Thiếu', 'Gần hết hạn'], ' 2 bao rách '], 'bản nháp giữ vướng');
  /* Codex #988: mở lại bản nháp thì vấn đề đã báo phải còn, cả hai màn. */
  ['nhap_kho', 'nhan_hang'].forEach(k => {
    const m = a.chay('SD_MAN.' + k + '.ghep({ vuong: [], vuong_ghi: "", lines: [] }, { vuong: ["Thiếu"], vuong_ghi: "2 bao", lines: [] })');
    bang([m.vuong, m.vuong_ghi], [['Thiếu'], '2 bao'], k + ' mở lại bản nháp');
    bang(a.chay('SD_MAN.' + k + '.ghep({ vuong: [], vuong_ghi: "", lines: [] }, { lines: [] })'), { vuong: [], vuong_ghi: '', lines: [] }, k + ' bản nháp cũ chưa có ô này');
  });
  await a.bam('#rcvSub');
  let d = a.cuoi('vagabond.nhan_hang.ghi_phieu_nhap').doc;
  bang([d.vgb_vuong, d.vgb_vuong_ghi], ['Thiếu;Gần hết hạn', '2 bao rách']);
  a = app(tra);
  await a.chay('scrRecvDoc(["P1", "P2"])'); await nghi();
  a.chay('rcvD.tat = {}');
  await a.bam('[data-nhkv="Thiếu"]'); await a.bam('#rcvSub');
  d = a.cuoi('vagabond.nhan_hang.ghi_nhieu_phieu');
  assert.strictEqual(d.vuong, 'Thiếu', 'cả chuyến gửi một lần');
  assert(!/vgb_vuong/.test(d.phieu));
  a = app(tra);
  await a.chay('scrNhpDon("PO1")'); await nghi();
  assert(/Giao cho <b>Bếp Giả<\/b>/.test(a.chu()));
  await a.bam('[data-nhkv="Khác"]'); await a.go('#nhkVuongGhi', 'về trễ'); await a.bam('#nhpSub');
  d = a.cuoi('vagabond.nhan_hang.tao_phieu');
  bang([d.vuong, d.vuong_ghi], ['Khác', 'về trễ']);
  bang(a.chay('nhkVuongGui({ vuong: [], vuong_ghi: "chữ cũ" })'), { vuong: '', vuong_ghi: '' });
  return a.chay('NHK_VUONG');
}

/* Codex #988, luật 17: khối chỉ đọc nằm trên nút Chốt không dài theo số phần, số loại vấn đề. */
async function gomDai() {
  const g = GOM(), bo = g.bao_bi.bo['Hộp Tết 2027'];
  for (let i = 1; i <= 6; i++) bo.push({ ma: 'THEM' + i, ten: 'Phần thêm ' + i });
  g.nhom[0].mon.push(mon('TUI', 'Túi Tết 2027', 500, { phan: 'Túi', bo: 'Hộp Tết 2027', so: 1 }), mon('THIEP', 'Thiệp Tết 2027', 500, { phan: 'Thiệp, tem', bo: 'Hộp Tết 2027', so: 1 }));
  g.nhom[0].vuong.push({ loai: 'Thiếu', lan: 1, ngay: '2026-11-01', ghi: 'thiếu 5 cái' }, { loai: 'Khác', lan: 1, ngay: '2026-10-01', ghi: '' });
  const a = app({ 'vagabond.gom_mua.ds': g });
  await a.chay('scrGomMua()'); await nghi();
  let o = a.tim('[data-gmbotrong="0"]').innerHTML;
  assert(/Chưa ai xin 7 phần/.test(o) && !/Phần thêm 3/.test(o), 'thu gọn phần chưa ai xin: ' + o);
  assert(/và 2 phần nữa/.test(o) && !/Thiệp/.test(o), 'thu gọn phần đang mua: ' + o);
  assert(!/thiếu 5 cái/.test(a.chu()), 'chỉ hiện vấn đề hay gặp nhất');
  await a.bam('[data-gmdu="bo:Hộp Tết 2027"]'); await a.bam('[data-gmdu="ncc:NCC-A"]');
  o = a.tim('[data-gmbotrong="0"]').innerHTML;
  assert(/Phần thêm 6/.test(o) && /Thiệp/.test(o) && /thiếu 5 cái/.test(a.chu()), 'bấm thì xem đủ');
  await a.go('[data-gmbosl="0"]', '900');
  assert(/Phần thêm 6/.test(a.tim('[data-gmbotrong="0"]').innerHTML), 'gõ số bộ không tự thu lại');
  await a.bam('[data-gmdu="bo:Hộp Tết 2027"]');
  assert(!/Phần thêm 6/.test(a.tim('[data-gmbotrong="0"]').innerHTML), 'bấm lần nữa thì thu lại');
}

async function tongKet() {
  const ds = [{ name: 'M3', ten_mua: 'Tết giả', tu_ngay: '2099-01-01', den_ngay: '2099-02-01' }, { name: 'M1', ten_mua: 'Trung thu giả', tu_ngay: '2020-08-01', den_ngay: '2020-09-01' }, { name: 'M2', ten_mua: 'Noel giả', tu_ngay: '2020-12-01', den_ngay: '2020-12-25' }];
  const a = app({ 'vagabond.mua_vu.danh_sach': { ds }, 'vagabond.bao_bi.tong_ket': x => ({ mua: x.mua, ten: x.mua, tu: '2020-09-02', den: '2020-12-25', so_bao_bi: 2, dong: [{ tua: 'T1', phu: 'P1', nhan: 'Cần chốt khi họp', xong: 0 }, { tua: 'T2', phu: 'P2', nhan: 'Đã thành lời dặn', xong: 1 }] }) });
  await a.chay('scrMuaVuDs()'); await nghi();
  assert.strictEqual(a.cuoi('vagabond.bao_bi.tong_ket').mua, 'M2', 'mùa vừa xong, không lấy mùa chưa tới');
  assert(/1 việc cần chốt[\s\S]*1 việc hệ thống đã nhớ/.test(a.tim('#mvTk').innerHTML));
  a.g.__chon = ['M1']; await a.bam('[data-mvtk="chon"]'); await nghi();
  assert.strictEqual(a.cuoi('vagabond.bao_bi.tong_ket').mua, 'M1');
  const c = app({ 'vagabond.mua_vu.danh_sach': { ds }, 'vagabond.bao_bi.tong_ket': { mua: 'M2', ten: 'M2', tu: '2020-09-02', den: '2020-12-25', so_bao_bi: 9,
    dong: Array.from({ length: 9 }, (_, i) => ({ tua: 'Dòng ' + (i + 1), phu: '', nhan: 'x', xong: i < 8 ? 1 : 0 })) } });
  await c.chay('scrMuaVuDs()'); await nghi();
  assert(/Dòng 9[\s\S]*Dòng 4/.test(c.tim('#mvTk').innerHTML) && !/Dòng 5/.test(c.tim('#mvTk').innerHTML), 'năm dòng, việc cần chốt đứng trước');
  await c.bam('[data-mvtk="them"]');
  assert(/Dòng 8/.test(c.tim('#mvTk').innerHTML), 'xem thêm thì đủ');
  const b = app({ 'vagabond.mua_vu.danh_sach': { ds: ds.slice(0, 1) } });
  await b.chay('scrMuaVuDs()'); await nghi();
  assert(!b.cuoi('vagabond.bao_bi.tong_ket') && !b.tim('#mvTk'), 'chưa mùa nào xong thì không có thẻ');
}

/* 30/12/2026: hộp bánh mùa đặt vượt số hệ thống tính. Chỉ nhắc, chọn lý do là đặt được; quay lại thì không gọi máy chủ. */
async function nenDat() {
  const nd = o => Object.assign({ chua_biet: 0, nen: 20, it_nhat: 0, giai: 'Còn cần 60 cái tới 14/01, đang có 40 (đếm 09:10 29/12).' }, o);
  const ds = { so_phieu: 1, bao_bi: { cai: Object.assign({ banh: [{ ma: 'B1', ten: 'Bánh giả lớn' }, { ma: 'B2', ten: 'Bánh giả nhỏ' }] }, CAI), bo: {} }, nhom: [{ ncc: 'NCC-A', ten_ncc: 'Bao bì Giả A', so_mon: 4, so_phieu: 1, vuong: [], mon: [
    mon('H1', 'Hộp giả lớn', 78, { phan: '', bo: '', so: 0 }, { nen_dat: nd() }), mon('H2', 'Hộp giả nhỏ', 5, { phan: '', bo: '', so: 0 }, { nen_dat: nd({ nen: 0 }) }),
    mon('H3', 'Hộp giả Noel', 9, { phan: '', bo: '', so: 0 }, { nen_dat: { chua_biet: 1 } }), mon('BOT', 'Bột mì giả', 7, null),
    mon('DUONG', 'Đường giả', 9000, null, { dvt: 'Gram', nen_dat: nd({ nen: 5000, muc: 9000, giai: 'dùng đều' }) }), mon('KEO', 'Kéo giả', 2, null, { nen_dat: { chua_biet: 3 } })] }] };
  const vuot = { vuot: [{ ma: 'H1', ten: 'Hộp giả lớn', dvt: 'Cái', dat: 78, nen: 20, giai: 'x' }], ly_do: [{ k: 'Để dành mùa sau', mo_ta: '' }, { k: 'Khác', mo_ta: '' }] };
  const a = app({ 'vagabond.gom_mua.ds': ds, 'vagabond.nen_dat.xem': vuot, 'vagabond.gom_mua.chot': { ghi_chu: 'xong', don: '' },
    'vagabond.bao_bi.xem': { ma: 'H3', ten: 'Hộp giả Noel', v: { phan: '', bo: '', so: 0, giu: '', dong: '', ngay: 0, it_nhat: 0, banh: 'CU9' }, ten_banh: { CU9: 'Bánh mùa cũ' }, tu: '', cai: ds.bao_bi.cai }, 'vagabond.bao_bi.luu': { ok: 1 } });
  await a.chay('scrGomMua()'); await nghi();
  const chip = m => a.tim('[data-gmchips="' + m + '"]').innerHTML, khoi = m => a.tim('[data-gmnenk="' + m + '"]').innerHTML;
  assert(/Nên đặt 20/.test(khoi('H1')) && /Chưa khai bánh/.test(khoi('H3')) && !a.tim('[data-gmnenk="BOT"]'), 'khối số nên đặt');
  assert(!/Kho tổng/.test(chip('H1')) && /Kho tổng/.test(chip('BOT')), 'có số nên đặt thì không nhắc riêng Kho tổng');
  /* Món nào cũng có số nên đặt, không riêng bao bì. Tới mức đủ dùng thì chưa nhắc, quá mới nhắc. */
  assert(/Nên đặt 5 kg/.test(khoi('DUONG')) && !/#fff6e5/.test(khoi('DUONG')) && !a.tim('[data-gmnen="DUONG"]'), 'nguyên liệu có số nên đặt, còn trong mức thì khung xanh');
  await a.go('[data-gmsl="DUONG"]', '9001');
  assert(/#fff6e5/.test(khoi('DUONG')) && a.tim('[data-gmnen="DUONG"]'), 'quá mức thì nhắc');
  assert(/Chưa tính được/.test(khoi('KEO')) && !/Nên đặt \d/.test(khoi('KEO')) && /Kho tổng/.test(chip('KEO')), 'chưa đủ số liệu thì nói thẳng');
  assert(!/class="st/.test(chip('BOT')) && /Cần 20\/01 · Kho tổng hết/.test(chip('BOT')) && !/VAT/.test(chip('BOT')) && /1 phiếu ▾/.test(a.tim('[data-gmmon="BOT"]').innerHTML), 'thông tin thường là một dòng chữ, không phải chip');
  assert(/#fff6e5/.test(khoi('H1')) && a.tim('[data-gmnen="H1"]'), 'vượt thì nói vì sao và có nút lấy số');
  assert(/Chưa cần mua thêm/.test(khoi('H2')) && !a.tim('[data-gmnen="H2"]'), 'nên đặt 0 thì không có nút điền 0');
  await a.go('[data-gmsl="H1"]', '20');
  assert(/Nên đặt 20/.test(khoi('H1')) && !/#fff6e5/.test(khoi('H1')), 'gõ đúng số thì hết nhắc ngay');
  await a.go('[data-gmsl="H1"]', '78'); await a.bam('[data-gmnen="H1"]');
  assert.strictEqual(a.tim('[data-gmsl="H1"]').value, '20', 'nút lấy số');
  await a.go('[data-gmsl="H1"]', '78');
  await a.bam('[data-gmchot]');
  bang(JSON.parse(a.cuoi('vagabond.nen_dat.xem').mon)[0], { ma: 'H1', sl: 78 });
  assert(!a.cuoi('vagabond.gom_mua.chot'), 'bấm quay lại thì chưa đặt gì');
  a.g.__chon = ['Để dành mùa sau']; await a.bam('[data-gmchot]');
  assert.strictEqual(a.cuoi('vagabond.gom_mua.chot').ly_do_vuot, 'Để dành mùa sau', 'chọn lý do là đặt được');
  /* Đọc số hỏng thì vẫn đặt được, không giữ người mua lại. */
  const b = app({ 'vagabond.gom_mua.ds': ds, 'vagabond.gom_mua.chot': { ghi_chu: 'xong', don: '' }, 'vagabond.nen_dat.xem': () => { throw new Error('hỏng'); } });
  await b.chay('scrGomMua()'); await nghi(); await b.bam('[data-gmchot]');
  assert.strictEqual(b.cuoi('vagabond.gom_mua.chot').ly_do_vuot, '');
  /* Khai bánh ngay từ thẻ món: bánh mùa cũ đã khai thì giữ, không mất vì không còn trong danh sách. */
  const c = app({ 'vagabond.gom_mua.ds': ds, 'vagabond.bao_bi.xem': { ma: 'H3', ten: 'Hộp giả Noel', v: { phan: '', bo: '', so: 0, giu: '', dong: '', ngay: 0, it_nhat: 0, banh: 'CU9' }, ten_banh: { CU9: 'Bánh mùa cũ' }, tu: '', cai: ds.bao_bi.cai }, 'vagabond.bao_bi.luu': { ok: 1 } });
  await c.chay('scrGomMua()'); await nghi();
  c.chay('hoiChonNhieu = function () { return Promise.resolve(["B2"]); }');
  await c.bam('[data-gmbb="H3"]');
  const cuoi = q => { const x = c.g.document.body.querySelectorAll(q); return x[x.length - 1]; };
  assert(/Bánh mùa cũ/.test(cuoi('[data-bbchon="banh"]').innerHTML), 'hiện tên bánh, không hiện mã');
  cuoi('[data-bbchon="banh"]').click(); await nghi();
  cuoi('[data-bbluu]').click(); await nghi();
  assert.strictEqual(JSON.parse(c.cuoi('vagabond.bao_bi.luu').bao_bi).banh, 'CU9,B2');
}

/* Phiếu đếm bao bì: ô Đang đựng bánh gửi riêng, không cộng vào số đếm; phiếu thường không có ô này. */
async function demBaoBi() {
  const phieu = bb => ({ name: 'KK-GIA-1', doctype: 'Phieu Kiem Ke', kho: 'Kho Giả - TV', ngay_kiem: '2026-12-30', pham_vi: 'Tất cả', trang_thai: 'Đang kiểm', dem_mu: 1, dem_bao_bi: bb,
    items: [{ name: 'd1', item_code: 'H1', item_name: 'Hộp giả lớn', dvt: 'Cái', so_luong: 0, da_dem: 0 }] });
  for (const bb of [1, 0]) {
    const a = app({ 'vagabond.kiem_ke.mo_phieu': phieu(bb), 'frappe.client.save': x => x.doc });
    a.chay('loadMasters = function () { return Promise.resolve(); }; getList = function (dt) { return Promise.resolve(dt === "Item" ? [{ name: "H1", item_name: "Hộp giả lớn" }, { name: "X9", item_name: "Món khác" }] : []); }; kkCanEditWh = function () { return true; };');
    await a.chay('scrKkDoc("KK-GIA-1")'); await nghi();
    assert.strictEqual(!!a.tim('[data-kktb="0"]'), !!bb);
    assert.strictEqual(/Chưa đếm \(0\)/.test(a.chu()), !!bb, 'phiếu bao bì chỉ bày đúng mã của phiếu');
    if (!bb) continue;
    await a.go('[data-kktb="0"]', '12');
    a.chay('kkFinish()'); await nghi();
    assert(/chưa nhập số/.test(a.g.__bao.join(' ')) && !a.goi.some(x => x.m === 'frappe.client.save' && x.a.doc.trang_thai === 'Chờ duyệt'), 'chưa đếm đủ thì chưa chốt');
    await a.go('[data-q="0"]', '30');
    await a.chay('kkSave(1)'); await nghi();
    const d = a.cuoi('frappe.client.save').doc.items[0];
    bang([d.so_luong, d.vgb_tren_banh, d.da_dem], [30, 12, 1]);
  }
}

(async function () {
  await nenDat(); await demBaoBi();
  await gom(); await gomDai(); await danhMuc(); const v = await nhapKho(); await tongKet();
  console.log(JSON.stringify(v));
})().catch(e => { console.error(e.stack); process.exit(1); });
