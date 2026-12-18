/* v898 Máy gợi ý cấp (Codex #860 P1: chạy handler THẬT, không mô phỏng ở Python):
   nạp khung app (01) và màn phiếu (72) trong node, máy chủ giả.
   Chốt:
     1. Phiếu Chờ Kế toán: thẻ tóm tắt đếm dòng máy xếp, dòng chưa chắc nền vàng.
     2. Bấm Tạo khi còn dòng chưa chắc: KHÔNG gọi luu, tao_nhap; báo còn mấy dòng.
     3. Bấm chip đang sáng (đúng cấp máy đoán) thì gỡ cờ; Tạo lưu trước, payload
        luu không còn xem_cap, rồi mới tao_nhap.
     4. Dòng chưa đoán được cấp (dich rỗng) cũng chặn Tạo tới khi chọn chip. */
'use strict';
const fs = require('fs'), path = require('path'), vm = require('vm'), assert = require('assert');
const dom = require('./dom_gia.js');
const BEP = path.resolve(__dirname, '../../../public/js/bep');
const doc = n => fs.readFileSync(path.join(BEP, n), 'utf8');
const KHUNG = doc('01-khung-app.js'), DX = doc('72-de-xuat-cong-thuc.js');
function layHam(src, ten) {
  const dau = src.indexOf('function ' + ten + '(');
  if (dau < 0) throw new Error('Không thấy hàm ' + ten);
  let i = src.indexOf('{', dau), sau = 0;
  for (let j = i; j < src.length; j++) {
    if (src[j] === '{') sau++;
    else if (src[j] === '}') { sau--; if (!sau) return src.slice(dau, j + 1); }
  }
  throw new Error('Hàm ' + ten + ' không đóng ngoặc');
}
/* Thanh công cụ danh sách dùng chung, nạp THẬT từ 15, 09, 13. */
const K15 = doc('15-khuon-danh-sach.js');
const CONG_CU = [K15.match(/^var DS_KY = [\s\S]*?\]\];$/m)[0], layHam(K15, 'dsccHang'), layHam(K15, 'dsCongCu'), layHam(K15, 'dsCongCuNoi'),
  layHam(doc('09-tinh-tien-quay.js'), 'posChipNut'), layHam(doc('13-khuyen-mai.js'), 'kmHangChip')].join('\n');

async function nghi() { for (let i = 0; i < 12; i++) await Promise.resolve(); await new Promise(r => setImmediate(r)); }
const sao = x => JSON.parse(JSON.stringify(x));

function appMoi(may, vai) {
  const tl = dom.taiLieuGia();
  tl.addEventListener = () => {};
  tl.createEvent = () => ({ initEvent(t) { this.type = t; } });
  const vgb = tl.createElement('div'); vgb.id = 'vgb'; tl.body.appendChild(vgb);
  let hen = [], soHen = 0, bayGio = 1790000000000;
  const goi = [];
  const g = { console, JSON, Math, Number, String, Object, Array, Promise, Error, RegExp, parseFloat, parseInt, isNaN, isFinite, Date,
    document: tl, frappe: { session: { user: 'han@vagabond.vn' } },
    location: { href: 'https://app.x/bep', pathname: '/bep', hostname: 'app.x', search: '', hash: '', replace() {} },
    history: { pushState() {}, replaceState() {}, back() {} }, requestAnimationFrame: f => f(),
    setTimeout: (f, ms) => { soHen++; hen.push({ id: soHen, f, luc: bayGio + (ms || 0) }); return soHen; },
    clearTimeout: id => { hen = hen.filter(x => x.id !== id); }, addEventListener() {} };
  g.window = g; g.localStorage = { getItem: () => null, setItem() {}, removeItem() {}, key: () => null, length: 0 };
  vm.createContext(g);
  g.__api = async (m, a) => { goi.push({ m, a: sao(a || {}) }); const f = may[m.split('.').pop()]; return f ? sao(await f(a)) : {}; };
  g.__chonMa = [];
  vm.runInContext([
    'var root = document.getElementById("vgb");',
    'function h(s) { return String(s == null ? "" : s).replace(/&/g,"&amp;").replace(/</g,"&lt;").replace(/"/g,"&quot;"); }',
    'var __tin = []; function toast(s) { __tin.push(String(s)); } function busy() {}',
    'function dSkin() {} function money(x) { return String(Math.round(Number(x) || 0)); } function num(x) { return String(x); }',
    'function errMsg(e) { return String((e && e.message) || e); }',
    'function confirmSheet() { return Promise.resolve(true); } function promptSheet() { return Promise.resolve("16 hay 18?"); }',
    'function sheet(t, ds, c, f) { f(ds[0]); }',
    'function leavesUnder(r) { return r; }',
    'function mfgPickItem(t, g, cb) { cb(__chonMa.shift()); }',
    'function api(m, a) { return __api(m, a); }',
    'var __vai = ' + JSON.stringify(vai) + ';',
    'function ctGhiSoDuoc() { return __vai.indexOf("ghi") >= 0; }',
    'function scrCongThucXem() {} async function scrHome() { frame(APPNAME, "<div></div>"); }',
  ].join('\n'), g);
  vm.runInContext(KHUNG, g);
  vm.runInContext(CONG_CU, g);
  vm.runInContext(DX, g);
  const than = () => tl.getElementById('vgbBody');
  const a = {
    g, tl, goi, than,
    html() { return than().innerHTML + ((tl.querySelector('.vf') || {}).innerHTML || ''); },
    async tua(ms) { bayGio += ms; for (let v = 0; v < 20; v++) { const toi = hen.filter(x => x.luc <= bayGio); if (!toi.length) break; hen = hen.filter(x => x.luc > bayGio); toi.forEach(x => x.f()); await nghi(); } },
    async bam(sel) { const el = tl.querySelector(sel); assert(el, 'thiếu chỗ bấm ' + sel); await than().onclick({ target: el }); await nghi(); await nghi(); },
    async nut(id) { const el = tl.getElementById(id); assert(el, 'thiếu nút ' + id); assert(el.onclick, 'nút ' + id + ' chưa nối'); await el.onclick(); await nghi(); await nghi(); await nghi(); },
    async go(sel, v) { const el = tl.querySelector(sel); assert(el, 'thiếu ô ' + sel); el.value = v; await than().oninput({ target: el }); await nghi(); },
    async mo(fn) { await g.reset(g.scrHome); await nghi(); await fn(); await nghi(); await nghi(); await nghi(); },
  };
  return a;
}

function chuanCham(a, chon, ten) {
  const nho = (a.html().match(/font-size:\s*(\d+(?:\.\d+)?)px/g) || []).map(x => parseFloat(x.replace(/[^\d.]/g, ''))).filter(x => x < 13);
  assert.deepEqual(nho, [], ten + ': không có chữ nhỏ hơn 13 điểm');
  chon.forEach(sel => {
    const ds = a.tl.querySelectorAll(sel);
    assert(ds.length, ten + ': có ' + sel);
    ds.forEach(el => {
      const m = (el.getAttribute('style') || '').match(/(?:^|;|\s)(?:min-)?height:\s*(\d+)px/);
      assert(m && +m[1] >= 44, ten + ': ' + sel + ' cao ít nhất 44 điểm');
    });
  });
}

const PHIEU = (dl, them) => Object.assign({ name: 'DXCT-26-12-0001', loai: 'Mới', ten_banh: 'Bánh thử gợi ý cấp', trang_thai: 'Chờ Kế toán', du_lieu: dl,
  bom_goc: '', ly_do: '', ghi_chu_khai: '', nguoi_de_xuat: 'han@vagabond.vn', ten_nguoi_de_xuat: 'Hân', ket_qua: {},
  gia: { '16': { von: 0, ban: 0, ty_le: 0, ma_tp: 'TP-THU-16', ten_tp: 'Bánh thử size 16' } },
  thieu_gia: [], quyen: { sua: 1, duyet: 1 } }, them || {});

(async () => {
  const dl = { sizes: ['16'], dong: [
    { id: 'd1', ten: 'Confit dâu', dvt: 'Gram', dich: 'cap1', gram: { '16': 80 }, dich_may: { dich: 'cap1', chac: 1, ly_do: 'Mã này nằm ở Ruột bánh trong 3/3 công thức.' } },
    { id: 'd2', ten: 'Mousse sữa chua', dvt: 'Gram', dich: 'cap2', xem_cap: 1, gram: { '16': 200 }, dich_may: { dich: 'cap2', chac: 0, ly_do: 'Đoán theo chữ "mousse" trong tên.' } },
    { id: 'd3', ten: 'Lớp lạ', dvt: 'Gram', dich: '', xem_cap: 1, gram: { '16': 10 }, dich_may: { dich: '', chac: 0, ly_do: 'Chưa đủ căn cứ để đoán.' } },
  ] };
  const luu = [];
  const may = {
    chi_tiet: () => PHIEU(dl),
    luu: a => { const d = JSON.parse(a.du_lieu); luu.push(d); return PHIEU(d); },
    get_value: () => ({ item_name: 'Bánh thử size 16' }),
    tao_nhap: () => PHIEU(dl, { trang_thai: 'Đã tạo nháp', quyen: { sua: 0, duyet: 1 }, ket_qua: { bom: [] } }),
  };
  const a = appMoi(may, ['ghi']);
  a.g.__chonMa.push('TP-THU-16');
  await a.mo(() => a.g.dxMo('DXCT-26-12-0001'));
  if (a.tl.querySelector('[data-dxtp="16"]') && a.html().indexOf('chưa chọn mã thành phẩm') >= 0) await a.bam('[data-dxtp="16"]');
  /* 1. Tóm tắt và nền vàng. */
  assert(a.html().indexOf('Máy đã xếp cấp sẵn 3 thành phần') >= 0, 'thẻ tóm tắt đếm 3 dòng máy xếp');
  assert(a.html().indexOf('Còn 2 dòng nền vàng') >= 0, 'tóm tắt báo 2 dòng vàng');
  assert.equal(a.tl.querySelectorAll('[data-dxxemcap]').length, 2, 'hai dòng chưa chắc có nền vàng');
  assert(a.html().indexOf('✓ Máy chọn sẵn.') >= 0 && a.html().indexOf('⚠️ Máy đoán, chưa chắc') >= 0, 'chú thích chắc và chưa chắc');
  chuanCham(a, ['[data-dxdich]', '#dxTao'], 'phiếu gợi ý cấp');
  /* 2. Tạo bị chặn, không gọi máy chủ. */
  const truoc = a.goi.length;
  a.g.__tin.length = 0;
  await a.nut('dxTao');
  const sau = a.goi.slice(truoc).map(x => x.m.split('.').pop());
  assert(sau.indexOf('luu') < 0 && sau.indexOf('tao_nhap') < 0, 'còn dòng chưa chắc thì không lưu, không tạo: ' + sau.join(','));
  assert(a.g.__tin.some(t => t.indexOf('Còn 2 thành phần chưa chắc cấp') >= 0), 'báo còn 2 dòng: ' + a.g.__tin.join(' | '));
  /* 3. Bấm chip đang sáng của d2 thì gỡ cờ; d3 chưa có cấp vẫn chặn. */
  assert(a.tl.querySelector('[data-dxdich="d2|cap2"]').className.indexOf('on') >= 0, 'chip máy đoán đang sáng');
  await a.bam('[data-dxdich="d2|cap2"]');
  assert.equal(a.tl.querySelectorAll('[data-dxxemcap]').length, 1, 'bấm chip đang sáng gỡ nền vàng dòng đó');
  a.g.__tin.length = 0;
  await a.nut('dxTao');
  assert(a.goi.slice(truoc).every(x => !/\.(luu|tao_nhap)$/.test(x.m)), 'dòng chưa đoán được cấp vẫn chặn Tạo');
  assert(a.g.__tin.some(t => t.indexOf('Còn 1 thành phần') >= 0), 'báo còn 1 dòng');
  /* 4. Chọn cấp cho d3 rồi Tạo: lưu trước, payload sạch cờ. */
  await a.bam('[data-dxdich="d3|thanh_pham"]');
  assert.equal(a.tl.querySelectorAll('[data-dxxemcap]').length, 0, 'hết dòng vàng');
  await a.nut('dxTao');
  assert.deepEqual(a.goi.slice(-2).map(x => x.m.split('.').pop()), ['luu', 'tao_nhap'], 'lưu trước rồi mới tạo');
  const d = luu[luu.length - 1];
  assert.deepEqual(d.dong.map(x => [x.id, x.dich, !!x.xem_cap]), [['d1', 'cap1', false], ['d2', 'cap2', false], ['d3', 'thanh_pham', false]],
    'payload luu đúng cấp, không còn cờ xem_cap');
  console.log('goi_y_cap_898.js: đạt');
})().catch(e => { console.error(e && e.stack || e); process.exit(1); });
