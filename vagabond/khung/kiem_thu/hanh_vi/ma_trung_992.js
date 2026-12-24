/* v992: khối "Vẫn cần mã riêng? Chọn vì sao" trên màn Danh mục sản phẩm, và nút Duyệt của Đề
 * xuất món mới. Chạy NGUYÊN app_bep.js trên cây trang giả lập, chỉ thay máy chủ và đồng hồ:
 * mở màn, chọn nhóm, gõ tên, chờ xem trước, chạm chip, bấm Tạo. Ca không tự gọi hàm nào của
 * màn sau khi mở (Codex PR 972 vòng 2: gọi hộ hàm nối sự kiện thì che mất chỗ quên nối).
 * Chạy: node vagabond/khung/kiem_thu/hanh_vi/ma_trung_992.js */
'use strict';
const fs = require('fs'), path = require('path'), vm = require('vm'), assert = require('assert');
const dom = require('./dom_gia.js');
const APP = process.env.NGUON_APP || path.resolve(__dirname, '../../../public/js/app_bep.js');
{
  const qsa = dom.ElementGia.prototype.querySelectorAll;
  dom.ElementGia.prototype.querySelectorAll = function (q) {
    try { return qsa.call(this, q); } catch (e) { if (/khong hieu/.test(e.message)) return []; throw e; }
  };
  dom.ElementGia.prototype.scrollIntoView = function () { this._daCuon = true; };
}
async function nghi() { for (let i = 0; i < 80; i++) await Promise.resolve(); await new Promise(r => setImmediate(r)); }

let src = fs.readFileSync(APP, 'utf8');
const k = src.lastIndexOf('\n})();');
src = src.slice(0, k) + '\nwindow.__k = { chay: function (c) { return eval(c); } };' + src.slice(k);
const KICH = new vm.Script(src, { filename: 'app_bep.js' });

function appMoi(tra) {
  const tl = dom.taiLieuGia();
  tl.readyState = 'loading'; tl.head = tl.createElement('head'); tl.documentElement = tl.createElement('html');
  const vgb = tl.createElement('div'); vgb.id = 'vgb'; tl.body.appendChild(vgb);
  const kho = () => { const x = {}; return { getItem: a => (a in x ? x[a] : null), setItem: (a, v) => { x[a] = String(v); }, removeItem: a => { delete x[a]; }, key: i => Object.keys(x)[i] || null, get length() { return Object.keys(x).length; } }; };
  const hen = new Map(); let so = 0;
  const g = {
    console: { log() {}, warn() {}, error() {}, info() {} }, document: tl, navigator: { userAgent: 'node', onLine: true },
    location: { href: 'https://app.x/bep', pathname: '/bep', hostname: 'app.x', search: '', hash: '', origin: 'https://app.x', replace() {}, reload() {} },
    history: { pushState() {}, replaceState() {}, back() {}, state: null }, frappe: { session: { user: 'thu@vagabond.invalid' }, csrf_token: 'x' },
    localStorage: kho(), sessionStorage: kho(), fetch: () => new Promise(() => {}),
    setTimeout: (f, ms) => { hen.set(++so, { f, ms }); return so; }, clearTimeout: i => { hen.delete(i); },
    setInterval: () => 0, clearInterval() {}, requestAnimationFrame: f => f(),
    matchMedia: () => ({ matches: false, addEventListener() {}, addListener() {} }), addEventListener() {}, removeEventListener() {},
    getComputedStyle: () => ({}), URL, URLSearchParams, Blob, Intl, TextEncoder, TextDecoder
  };
  g.window = g; g.self = g; g.__bao = []; const goi = [];
  g.__api = (m, a) => {
    const v = m.replace('vagabond.', ''); goi.push({ v, a: JSON.parse(JSON.stringify(a || {})) });
    return v in tra ? Promise.resolve().then(() => tra[v](a)) : Promise.resolve({});
  };
  vm.createContext(g); KICH.runInContext(g);
  g.__k.chay('rawCall = function (m, a) { return window.__api(m, a); }; S.user = "thu@vagabond.invalid"; S.roles = [];' +
    'toast = function (c) { window.__bao.push(String(c)); }; baoTin = function (c) { window.__bao.push("HỘP " + c); }; busy = function () {};' +
    'confirmSheet = function (t) { window.__bao.push("HỎI " + t); return Promise.resolve(true); };');
  const tim = q => { const el = tl.body.querySelector(q); assert(el, 'không thấy ' + q); return el; };
  const ban = async (q, loai, v) => { const el = tim(q); el.value = v; el.dispatchEvent(dom.suKien(loai, {}, el)); await nghi(); };
  return {
    tl, goi, bao: g.__bao, tim, co: q => !!tl.body.querySelector(q),
    lan: v => goi.filter(x => x.v === v).map(x => x.a),
    mo: async c => { g.__k.chay(c); await nghi(); await nghi(); },
    bam: async q => { tim(q).click(); await nghi(); },
    chon: (q, v) => ban(q, 'change', v), go: (q, v) => ban(q, 'input', v),
    /* Người dùng ngừng gõ: chạy các hẹn 320 ms còn hiệu lực (hẹn xem trước của màn). */
    choXem: async () => { for (const [i, x] of [...hen]) if (x.ms === 320) { hen.delete(i); x.f(); } await nghi(); }
  };
}

const LY_DO = [{ k: 'Khác dị ứng', mo: 'Nhãn dị ứng khác.' }, { k: 'Khác bảo quản', mo: 'Khác nhiệt độ.' }];
function mayChu(them) {
  return Object.assign({
    'danh_muc.cai_dat': () => ({ tao_duoc: 1, co_bep: 0, diem_gia: [], nhom: [{ ten: 'Nguyên liệu ví dụ' }], ly_do: LY_DO,
      loai: [{ k: 'thanh_pham', ten: 'Thành phẩm', mo: '', mua: 0, ban: 1, ton: 1 }, { k: 'nvl', ten: 'Nguyên vật liệu', mo: '', mua: 1, ban: 0, ton: 1 }] }),
    'danh_muc.xem_truoc': a => /^Kem/.test(a.ten)
      ? { ma_du_kien: 'NVLT00999', ten_day_du: a.ten, can_ly_do: 1, chan: 0, canh_bao: [], trung: [{ ma: 'NVLT00902', ten: 'Kem sữa béo, Hãng X', nhom: 'Nguyên liệu ví dụ', muc: 2, vi_sao: 'cùng loại' }] }
      : { ma_du_kien: 'NVLT00999', ten_day_du: a.ten, can_ly_do: 0, chan: 0, canh_bao: [], trung: [] },
    'danh_muc.tao': a => ({ ma: 'NVLT00999', ten: a.ten, nhom: a.nhom, dvt: 'Gram' })
  }, them || {});
}
const CHIP = v => '[data-dmlydo="' + v + '"]';
const chon = (m, v) => m.tim(CHIP(v)).getAttribute('aria-pressed') === 'true';

async function moMan(them, ten) {
  const m = appMoi(mayChu(them));
  await m.mo('go(scrDanhMuc)');
  await m.chon('#dmNhom', 'Nguyên liệu ví dụ');
  await m.bam('[data-dmloai="nvl"]');
  await m.go('#dmTen', ten);
  await m.choXem();
  return m;
}

(async function () {
  /* 1. Thiếu lý do thì chưa gửi; chạm chip rồi Tạo thì gửi đúng lý do. */
  let m = await moMan({}, 'Kem sữa béo, Hãng Z');
  assert.deepStrictEqual(m.lan('danh_muc.xem_truoc').pop(), { nhom: 'Nguyên liệu ví dụ', loai: 'nvl', ten: 'Kem sữa béo, Hãng Z', quy_cach: '', thuong_hieu: '' });
  assert.strictEqual(m.tl.body.querySelectorAll('[data-dmlydo]').length, 2);
  assert(/NVLT00902/.test(m.tim('#dmXem').textContent) && /CÙNG LOẠI/.test(m.tim('#dmXem').textContent));
  await m.bam('#dmTao');
  assert.strictEqual(m.lan('danh_muc.tao').length, 0, 'thiếu lý do mà vẫn gửi');
  assert(/cùng loại/.test(m.bao.join()) && m.tim('#dmLyDo')._daCuon, 'phải báo và cuộn tới chỗ chọn');

  await m.bam(CHIP('Khác dị ứng'));
  assert(chon(m, 'Khác dị ứng') && /Nhãn dị ứng khác/.test(m.tim('#dmLyDo').textContent), 'chạm chip mà không chọn được');
  await m.bam(CHIP('Khác dị ứng')); assert(!chon(m, 'Khác dị ứng'), 'chạm lần hai phải bỏ chọn');
  await m.bam(CHIP('Khác bảo quản')); assert(chon(m, 'Khác bảo quản'));

  /* v1004: hàng mua vào có ô thương hiệu, gõ xong là hỏi lại máy chủ; loại bán ra không có ô này. */
  await m.go('#dmHang', 'Hãng Z'); await m.choXem();
  assert.strictEqual(m.lan('danh_muc.xem_truoc').pop().thuong_hieu, 'Hãng Z');
  await m.bam('[data-dmloai="thanh_pham"]'); await m.choXem();
  assert(!m.co('#dmHang'), 'loại bán ra không có ô thương hiệu');
  await m.bam('[data-dmloai="nvl"]'); await m.choXem();

  /* 2. Đổi tên thì bỏ lý do của tên cũ; vẽ lại màn mà tên không đổi thì giữ. */
  await m.go('#dmTen', 'Kem sữa béo, Hãng Q'); await m.choXem();
  assert(!chon(m, 'Khác bảo quản'), 'đổi tên mà còn giữ lý do của tên cũ');
  await m.bam('#dmTao'); assert.strictEqual(m.lan('danh_muc.tao').length, 0);
  await m.bam(CHIP('Khác bảo quản'));
  await m.bam('[data-dmnc]'); await m.choXem();
  assert(chon(m, 'Khác bảo quản'), 'vẽ lại màn mà mất lý do');
  await m.bam('#dmTao');
  const gui = m.lan('danh_muc.tao');
  assert.deepStrictEqual([gui.length, gui[0].ten, gui[0].nhom, gui[0].ly_do, gui[0].thuong_hieu], [1, 'Kem sữa béo, Hãng Q', 'Nguyên liệu ví dụ', 'Khác bảo quản', 'Hãng Z']);
  assert(!('bo_qua_trung' in gui[0]));

  /* 3. Tạo xong gõ tiếp món khác: không mang lý do cũ theo. */
  await m.go('#dmTen', 'Kem sữa béo, Hãng R'); await m.choXem();
  assert(!chon(m, 'Khác bảo quản'), 'tạo xong phải xoá lý do');

  /* 4. Không có mã cùng loại thì không hỏi, tạo thẳng. */
  m = await moMan({}, 'Muối hồng ví dụ');
  assert(!m.co('#dmLyDo'));
  await m.bam('#dmTao'); assert.strictEqual(m.lan('danh_muc.tao')[0].ly_do, '');

  /* 5. Máy chủ báo trùng tên: chỉ báo, không mời "vẫn tạo". Cả nút Duyệt của Đề xuất món mới. */
  const trung = () => { throw new Error('Đã có mã BANU00011 đang dùng đúng tên này.'); };
  m = await moMan({ 'danh_muc.tao': trung }, 'Muối hồng ví dụ');
  await m.bam('#dmTao');
  assert.deepStrictEqual([m.lan('danh_muc.tao').length, m.bao], [1, ['HỘP Đã có mã BANU00011 đang dùng đúng tên này.']]);

  m = appMoi({
    'de_xuat_mon.cai_dat': () => ({ nhom: ['Bánh lạnh'], la_duyet: 1 }), 'de_xuat_mon.duyet': trung,
    'de_xuat_mon.goi_y': () => ({ gia: null, trung: [] }), 'de_xuat_mon.ma_du_kien': () => ({ tien_to: 'BANU', ma_du_kien: 'BANU00099' }),
    'de_xuat_mon.chi_tiet': () => ({ name: 'DXM-1', ten_mon: 'Bánh ví dụ', nhom: 'Bánh lạnh', quy_cach: '', gia_ban: 95000, anh: '', thanh_phan: '', mo_ta: '', trang_thai: 'Chờ Kế toán', mau: 'vang',
      quyen: { sua: false, gui: false, huy: false, duyet: true, tra: true }, tien_to: 'BANU', ma_du_kien: 'BANU00099' })
  });
  await m.mo('dxmMo("DXM-1")');
  await m.bam('#dxmDuyet');
  const d = m.lan('de_xuat_mon.duyet');
  assert.strictEqual(d.length, 1); assert(!('bo_qua_trung' in d[0]) && d[0].name === 'DXM-1');
  assert.deepStrictEqual(m.bao, ['HỘP Đã có mã BANU00011 đang dùng đúng tên này.']);
  console.log('đạt');
})().catch(function (e) { console.error(e.stack || e.message); process.exit(1); });
