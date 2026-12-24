/* v1020: phiếu trả trước nhà cung cấp trong Lô chi, chạy THẬT mã màn.
 * Nạp lcVeTao, lcXemDong (19-ho-so-tt.js), pvTheLo, pvXacNhan (04-tao-phieu.js).
 * Thay: frame (ghi HTML), api, hộp hỏi. Dữ liệu giả.
 *   node vagabond/khung/kiem_thu/hanh_vi/lo_chi_tra_truoc_1020.js
 */
'use strict';
const fs = require('fs'), path = require('path'), vm = require('vm'), assert = require('assert');
const dg = require('./dom_gia.js');
const BEP = path.resolve(__dirname, '../../../public/js/bep');
const doc = t => fs.readFileSync(path.join(BEP, t), 'utf8');
const HS = doc('19-ho-so-tt.js'), HOP = doc('07-hop-thoai.js'), NEN = doc('00-nen.js'), PV = doc('04-tao-phieu.js');

function layHam(src, ten) {
  let dau = src.indexOf('\nfunction ' + ten + '(');
  if (dau < 0) dau = src.indexOf('\nasync function ' + ten + '(');
  if (dau < 0) throw new Error('Khong thay ham ' + ten);
  dau += 1;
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
  layHam(HS, 'lcVeTao'), layHam(HS, 'lcXemDong'), layHam(PV, 'pvTheLo'), layHam(PV, 'pvXacNhan')
].join('\n;\n');

function dung() {
  const tai = dg.taiLieuGia(), m = { tai, khung: '', goi: [], mo: [], hoi: [] };
  const that = {
    document: tai, console, Math, JSON, Date, String, Number, Array, Object, RegExp, Promise, Error, setTimeout, clearTimeout,
    LC: { uvTt: '', uvLoai: '', uvTim: '', chon: {} },
    locTim: (ds, k) => ds.find(x => x.k === k) || ds[0],
    locHang: (ds, k, thuoc, rows) => ds.map(x => '<i ' + thuoc + '="' + x.k + '">' + x.nhan + ' ' + rows.filter(x.loc).length + '</i>').join(''),
    locGon: ds => ds.map(x => x.html).join(''), posChipNut: (a, b) => '<b ' + a + '>' + b + '</b>', vgbKhop: () => true,
    frame: (t, html) => { m.khung = html; const b = tai.createElement('div'); b.id = 'vgbBody'; tai.body.appendChild(b); },
    busy() {}, toast() {}, go: fn => fn(), back() {}, scrHoSoTTView: t => m.mo.push(['hs', t]), scrPayView: t => m.mo.push(['pc', t]),
    tdkDs: () => ['/private/files/unc-gia.pdf'], baoTin: c => m.hoi.push('BAO ' + c), errMsg: e => String(e && e.message || e),
    promptSheet: async t => { m.hoi.push(t); return 'FT-GIA'; }, confirmSheet: async () => true,
    api: async (d, ts) => { m.goi.push([d, ts]); return {}; }, pvTh: null
  };
  that.globalThis = that;
  vm.createContext(that);
  vm.runInContext(MA, that, { filename: 'lo_chi_tra_truoc_1020' });
  m.g = that;
  return m;
}
const ROWS = [
  { ho_so: 'APP-GIA-1', ten_ncc: 'Công ty Giả', so_tien: 9000000, nhom: 'tt', loai_nhan: 'Trả trước', nhan: 'Chờ giám đốc duyệt', trang_thai: 'Cho giam doc', co_tk: true },
  { ho_so: 'APP-GIA-2', ten_ncc: 'Công ty Mẫu', so_tien: 1000000, nhom: 'ncc', nhan: 'Đã duyệt', trang_thai: 'Da duyet', co_tk: true }];
const DONG = { ho_so: 'APP-GIA-1', ten_nhan: 'CONG TY GIA', stk4: '0011', ngan_hang: 'MB', so_tien: 9000000, noi_dung: '', ket_qua: 'Dat', ly_do: [], nhac: [], nhan_hs: '', nhan_sau_chi: '' };
const LO = { ma: 'LC-GIA-1', ban: 1, trang_thai: 'Nhap', quyen: { fin: true } };
let dat = 0, hong = 0;
async function ca(ten, f) {
  try { await f(); dat++; console.log('  DAT   ' + ten); }
  catch (e) { hong++; console.log('  HONG  ' + ten + '\n        ' + (e && e.stack || e).toString().split('\n').slice(0, 4).join('\n        ')); }
}

(async () => {
  await ca('chip Tra truoc dem dung, loc dung', async () => {
    const m = dung();
    m.g.lcVeTao(ROWS);
    assert(m.khung.includes('data-uvloai="lo_tt">Trả trước 1<') && m.khung.includes('data-uvloai="lo_ncc">Nhà cung cấp 1<'), m.khung.slice(0, 900));
    m.g.LC.uvLoai = 'lo_tt';
    m.g.lcVeTao(ROWS);
    assert(m.khung.includes('data-uv="APP-GIA-1"') && !m.khung.includes('data-uv="APP-GIA-2"'));
  });
  await ca('lenh tra truoc mo phieu chi, ho so mo ho so', async () => {
    for (const [phieu, nhan, dich] of [[1, 'Mở phiếu chi', 'pc'], [0, 'Mở hồ sơ', 'hs']]) {
      const m = dung(), d = Object.assign({}, DONG, { la_phieu_chi: phieu });
      m.g.lcXemDong(LO, d, true);
      const nut = m.tai.body.querySelector('[data-lcmo]');
      assert.equal(nut.textContent, nhan);
      nut.click();
      assert.deepStrictEqual(m.mo, [[dich, 'APP-GIA-1']]);
    }
  });
  await ca('phieu trong lo co dong nhac, ngoai lo thi khong', async () => {
    const m = dung();
    assert.equal(m.g.pvTheLo(''), '');
    const t = m.g.pvTheLo('LC-GIA-1');
    assert(t.includes('data-pvlo="LC-GIA-1"') && t.includes('không chuyển lẻ') && t.includes('min-height:44px'));
  });
  await ca('tien ra bang dong gop cua lo thi khong hoi ma giao dich; chuyen le van hoi', async () => {
    for (const [gop, so] of [['LC-GIA-1', 0], ['', 1]]) {
      const m = dung();
      m.g.pvTh = { so_unc: 1, du_tien: 1, lo_gop: gop };
      await m.g.pvXacNhan({ paid_amount: 9000000, party_name: 'Công ty Giả' }, 'APP-GIA-1');
      assert.equal(m.hoi.length, so, m.hoi.join('|'));
      assert.equal(m.goi[0][0], 'vagabond.duyet_chi.xac_nhan_da_chuyen');
      assert.equal(m.goi[0][1].ma_giao_dich, gop ? '' : 'FT-GIA');
    }
  });
  console.log('\n  v1020 Tra truoc trong lo chi: ' + dat + ' ca dat, ' + hong + ' ca hong');
  process.exit(hong ? 1 : 0);
})();
