/* v1288: phiếu hoàn tiền khách trong Lô chi, chạy THẬT mã màn.
 * Nạp lcVeTao, lcXemDong (19-ho-so-tt.js), pvTheLo (04-tao-phieu.js), htCtVe (11-khach-ca-hop-dong.js). Dữ liệu giả.
 *   node vagabond/khung/kiem_thu/hanh_vi/lo_chi_hoan_tien_1288.js
 */
'use strict';
const fs = require('fs'), path = require('path'), vm = require('vm'), assert = require('assert');
const dg = require('./dom_gia.js');
const BEP = path.resolve(__dirname, '../../../public/js/bep');
const doc = t => fs.readFileSync(path.join(BEP, t), 'utf8');
const HS = doc('19-ho-so-tt.js'), HOP = doc('07-hop-thoai.js'), NEN = doc('00-nen.js'), PV = doc('04-tao-phieu.js'), HT = doc('11-khach-ca-hop-dong.js');

function layHam(src, ten) {
  const dau = src.indexOf('\nfunction ' + ten + '(') + 1;
  if (!dau) throw new Error('Khong thay ham ' + ten);
  let sau = 0;
  for (let j = src.indexOf('{', dau); j < src.length; j++) {
    if (src[j] === '{') sau++;
    else if (src[j] === '}') { sau--; if (!sau) return src.slice(dau, j + 1); }
  }
  throw new Error('Ham ' + ten + ' khong dong ngoac');
}
function layBien(src, ten) {
  const a = src.indexOf('\nvar ' + ten + ' = ');
  if (a < 0) throw new Error('Khong thay bien ' + ten);
  return src.slice(a + 1, src.indexOf('\n};', a) + 3);
}
const MA = [
  require('./tim_chung.js'), layHam(NEN, 'h'), layHam(NEN, 'money'),
  'var VGB_NGUONG_TIM = 7;', layHam(HOP, 'vgbCanOTim'), layHam(HOP, 'vgbOTim'), layHam(HOP, 'vgbNoiOTim'), layHam(HOP, 'hopKhung'),
  layBien(HS, 'LC_MAU'), layBien(HS, 'LC_UNC'), layHam(HS, 'lcChip'), layHam(HS, 'lcSauChi'), layHam(HS, 'lcChiaSeDuoc'),
  layHam(HS, 'lcVeTao'), layHam(HS, 'lcXemDong'), layHam(PV, 'pvTheLo'), layHam(HT, 'htCtDong'), layHam(HT, 'htCtVe')
].join('\n;\n');

function dung() {
  const tai = dg.taiLieuGia(), m = { tai, khung: '', mo: [] };
  const that = {
    document: tai, console, Math, JSON, Date, String, Number, Array, Object, RegExp, Promise, Error, setTimeout, clearTimeout,
    LC: { uvTt: '', uvLoai: '', uvTim: '', chon: {} },
    locTim: (ds, k) => ds.find(x => x.k === k) || ds[0],
    locHang: (ds, k, thuoc, rows) => ds.map(x => '<i ' + thuoc + '="' + x.k + '">' + x.nhan + ' ' + rows.filter(x.loc).length + '</i>').join(''),
    locGon: ds => ds.map(x => x.html).join(''), posChipNut: (a, b) => '<b ' + a + '>' + b + '</b>', vgbKhop: () => true,
    frame: (t, html) => { m.khung = html; const b = tai.createElement('div'); b.id = 'vgbBody'; b.innerHTML = html; tai.body.appendChild(b); return b; },
    busy() {}, toast() {}, go: fn => fn(), back() {}, scrHoSoTTView: t => m.mo.push(['hs', t]), scrPayView: t => m.mo.push(['pc', t]),
    htChiTiet: t => m.mo.push(['ht', t]), scrLoChiXem: t => m.mo.push(['lo', t]),
    htDsTen: t => t, htLyDoTen: t => t, htCtTep: () => '', htSoatVe() {}, htCtData: null, htCtHoaDon: () => '', htDsUnc: () => ''
  };
  that.globalThis = that;
  /* Màn phiếu hoàn gọi nhiều hàm phụ không liên quan: hàm nào chưa nạp thì trả chuỗi rỗng. */
  const vo = new Proxy(that, { has: () => true, get: (o, k) => (k in o || typeof k === 'symbol' ? o[k] : (k in globalThis ? globalThis[k] : (o[k] = () => ''))) });
  m.g = new Function('vo', 'with (vo) {' + MA + '\n;return { lcVeTao, lcXemDong, lcChiaSeDuoc, pvTheLo, htCtVe }; }')(vo);
  m.that = that;
  return m;
}
const ROWS = [
  { ho_so: 'HT-990101-000001', ten_ncc: 'KHACH GIA', so_tien: 90000, nhom: 'ht', loai_nhan: 'Hoàn tiền khách', nhan: 'Chờ chi', trang_thai: 'Da duyet', co_tk: true },
  { ho_so: 'APP-GIA-2', ten_ncc: 'Công ty Mẫu', so_tien: 1000000, nhom: 'ncc', nhan: 'Đã duyệt', trang_thai: 'Da duyet', co_tk: true }];
const DONG = { ho_so: 'HT-990101-000001', ten_nhan: 'KHACH GIA', stk4: '0011', ngan_hang: 'MB', so_tien: 90000, noi_dung: '', ket_qua: 'Dat', ly_do: [], nhac: [], nhan_hs: '', nhan_sau_chi: '' };
const LO = { ma: 'LC-GIA-1', ban: 1, trang_thai: 'Nhap', quyen: { fin: true } };
let dat = 0, hong = 0;
function ca(ten, f) {
  try { f(); dat++; console.log('  DAT   ' + ten); }
  catch (e) { hong++; console.log('  HONG  ' + ten + '\n        ' + (e && e.stack || e).toString().split('\n').slice(0, 4).join('\n        ')); }
}
ca('chip Hoan tien dem dung, loc dung', () => {
  const m = dung();
  m.g.lcVeTao(ROWS);
  assert(m.khung.includes('data-uvloai="lo_ht">Hoàn tiền 1<'), m.khung.slice(0, 900));
  m.that.LC.uvLoai = 'lo_ht';
  m.g.lcVeTao(ROWS);
  assert(m.khung.includes('data-uv="HT-990101-000001"') && !m.khung.includes('data-uv="APP-GIA-2"'));
});
ca('lenh hoan tien mo phieu hoan, khong moi Chia se UNC cho nha cung cap', () => {
  const m = dung(), d = Object.assign({}, DONG, { la_hoan_tien: 1 });
  m.g.lcXemDong(LO, d, true);
  const nut = m.tai.body.querySelector('[data-lcmo]');
  assert.equal(nut.textContent, 'Mở phiếu hoàn');
  nut.click();
  assert.deepStrictEqual(m.mo, [['ht', 'HT-990101-000001']]);
  const co = { co_unc: 1, unc: 'khong_email' };
  assert.equal(m.g.lcChiaSeDuoc(co, { fin: true }), true);
  assert.equal(m.g.lcChiaSeDuoc(Object.assign({}, co, { la_hoan_tien: 1 }), { fin: true }), false);
});
ca('phieu hoan dang o lo co dong nhac; xong, tu choi, ngoai lo thi khong', () => {
  for (const [lo, tt, co] of [['LC-GIA-1', 'Cho chi', true], ['', 'Cho chi', false], ['LC-GIA-1', 'Hoan thanh', false], ['LC-GIA-1', 'Da huy', false]]) {
    const m = dung();
    m.that.htCtData = { name: 'HT-990101-000001', so_tien: 90000, trang_thai: tt, lo_chi: lo, anh: [], unc: [] };
    m.g.htCtVe();
    assert.equal(m.khung.includes('nằm trong lô LC-GIA-1') && m.khung.includes('không chuyển lẻ'), co, tt + ' ' + lo);
    assert(!m.khung.includes('data-pvlo='), 'Sales khong vao duoc Lo chi, khong moi bam');
  }
});
console.log('\n  v1288 Hoan tien trong lo chi: ' + dat + ' ca dat, ' + hong + ' ca hong');
process.exit(hong ? 1 : 0);
