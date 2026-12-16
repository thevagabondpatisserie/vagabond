/* v848: nút "+ Khai tài khoản này" trên lệnh của lô chi, chạy THẬT.
 *
 * Codex 4941639909 (PR 815): bản đầu chỉ dò chuỗi trong mã nguồn. Bản này nạp
 * THẬT lcXemDong, lcGoi, lcChip, LC_MAU, LC_UNC, lcSauChi, lcChiaSeDuoc
 * (19-ho-so-tt.js), hopKhung, hoiCo, hoiChu, baoTin (07-hop-thoai.js), h, money
 * (00-nen.js). Chỉ thay: api (máy chủ giả), lcVeLo (ghi lô vừa nhận rồi mở
 * lại đúng lệnh như kế toán bấm lại), scrLoChiXem, busy, toast, go.
 *
 * Mỗi ca bấm đúng chuỗi của kế toán: mở lệnh, bấm nút, đọc hộp hỏi, bấm Thôi
 * hay Khai tài khoản; rồi đọc yêu cầu gửi đi và lệnh mở lại. Dữ liệu giả.
 *
 *   node vagabond/khung/kiem_thu/hanh_vi/khai_tk_848.js
 */
'use strict';
const fs = require('fs'), path = require('path'), vm = require('vm'), assert = require('assert');
const dg = require('./dom_gia.js');

const BEP = path.resolve(__dirname, '../../../public/js/bep');
function doc(t) { return fs.readFileSync(path.join(BEP, t), 'utf8'); }
const HS = process.env.NGUON_HO_SO_TT ? fs.readFileSync(process.env.NGUON_HO_SO_TT, 'utf8') : doc('19-ho-so-tt.js');
const HOP = doc('07-hop-thoai.js'), NEN = doc('00-nen.js');

function layHam(src, ten) {
  let dau = src.indexOf('\nfunction ' + ten + '(');
  if (dau < 0) dau = src.indexOf('\nasync function ' + ten + '(');
  if (dau < 0) throw new Error('Khong thay ham ' + ten);
  dau += 1;
  const i = src.indexOf('{', dau); let sau = 0;
  for (let j = i; j < src.length; j++) {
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
  require('./tim_chung.js'),
  layHam(NEN, 'h'), layHam(NEN, 'money'),
  'var VGB_NGUONG_TIM = 7;', layHam(HOP, 'vgbCanOTim'), layHam(HOP, 'vgbOTim'), layHam(HOP, 'vgbNoiOTim'),
  layHam(HOP, 'hopKhung'), layHam(HOP, 'hoiChon'), layHam(HOP, 'hoiChu'), layHam(HOP, 'hoiCo'), layHam(HOP, 'baoTin'),
  layBien(HS, 'LC_MAU'), layBien(HS, 'LC_UNC'), layHam(HS, 'lcChip'), layHam(HS, 'lcSauChi'), layHam(HS, 'lcChiaSeDuoc'),
  layHam(HS, 'lcGoi'), layHam(HS, 'lcXemDong'),
].join('\n;\n');

let dat = 0, hong = 0;
async function ca(ten, f) {
  try { await f(); dat++; console.log('  DAT   ' + ten); }
  catch (e) { hong++; console.log('  HONG  ' + ten + '\n        ' + (e && e.stack || e).toString().split('\n').slice(0, 4).join('\n        ')); }
}
async function cho(n) { for (let i = 0; i < (n || 12); i++) await new Promise(r => setImmediate(r)); }

const CHAN = 'Số tài khoản trên hồ sơ không có trong danh sách tài khoản của nhà cung cấp. Bấm "+ Khai tài khoản này" ngay dưới, hoặc sửa tài khoản trên hồ sơ.';
function dongGia(them) {
  return Object.assign({ idx: 1, ho_so: 'APP-GIA-848', ncc: 'NCC-GIA', ten_ncc: 'Công ty Giả', ten_nhan: 'CONG TY GIA', stk4: '0011',
    ngan_hang: 'VCB - Ngân hàng TMCP Ngoại thương Việt Nam', so_tien: 4860000, noi_dung: 'VAGABOND APP GIA 848', ket_qua: 'Bi chan',
    ly_do: [{ muc: 'Bi chan', nhan: 'Bị chặn', cau: CHAN }], nhac: [], khai_tk: true, chap_nhan: false, chap_nhan_ly_do: '',
    nhan_hs: 'Chờ giám đốc duyệt', nhan_sau_chi: 'Chưa thấy tiền ra', sau_chi: 'chua' }, them || {});
}
function loGia(ban, dong) { return { ma: 'LC-GIA-1', ban: ban, trang_thai: 'Nhap', quyen: { fin: true }, dong: [dong] }; }

function dung(o) {
  o = o || {};
  const tai = dg.taiLieuGia();
  const goi = [], ve = [], toast = [], mo = [];
  const that = {
    document: tai, console, Math, JSON, Date, String, Number, Array, Object, RegExp, Promise, Error, setTimeout, clearTimeout,
    busy() {}, toast: m => toast.push(String(m)), go(fn) { return fn(); }, bcTaiVe() {},
    scrHoSoTTView() {}, lcChiaSe() {},
    scrLoChiXem: ma => mo.push(ma),
    /* lcVeLo thật vẽ cả màn lô; ở đây ghi lô vừa nhận và mở lại đúng lệnh, như kế toán bấm lại lệnh. */
    lcVeLo: lo => { ve.push(lo); that.lcXemDong(lo, lo.dong[0], true); },
    api: async (duong, ts) => {
      goi.push({ duong, ts: JSON.parse(JSON.stringify(ts || {})) });
      await new Promise(r => setImmediate(r));
      if (duong === 'vagabond.lo_chi.khai_tk_ncc') {
        if (o.loi) throw new Error(o.loi);
        return loGia(2, dongGia({ ket_qua: 'Can xem', khai_tk: false,
          ly_do: [{ muc: 'Can xem', nhan: 'Cần xem', cau: 'Tài khoản nhận mới khai hay sửa ngày 16/12/2026 (dưới 30 ngày). Gọi nhà cung cấp xác nhận trước khi chuyển.' }] }));
      }
      throw new Error('api chua gia lap: ' + duong);
    },
  };
  that.globalThis = that;
  vm.createContext(that);
  vm.runInContext(MA, that, { filename: 'khai_tk_848' });
  return { g: that, tai, goi, ve, toast, mo };
}
function hop(m) { const ds = m.tai.body.querySelectorAll('.shb'); return ds[ds.length - 1] || null; }
function soHop(m) { return m.tai.body.querySelectorAll('.shb').length; }
function bam(el, mo) { assert(el, 'khong co phan tu de bam: ' + (mo || '')); el.click(); }
function goiKhai(m) { return m.goi.filter(x => x.duong === 'vagabond.lo_chi.khai_tk_ncc'); }

(async () => {
  await ca('lenh bi chan vi tai khoan chua khai: co nut, bam Thoi thi khong gui gi', async () => {
    const m = dung();
    m.g.lcXemDong(loGia(1, dongGia()), dongGia(), true);
    bam(hop(m).querySelector('[data-lckt]'), 'nut khai');
    await cho();
    const hoi = hop(m).textContent;
    assert(hoi.includes('Khai tài khoản') && hoi.includes('···0011') && hoi.includes('VCB - Ngân hàng TMCP Ngoại thương Việt Nam') && hoi.includes('CONG TY GIA') && hoi.includes('Công ty Giả'), hoi);
    assert(hoi.includes('gọi xác nhận'), 'hop hoi nhac goi xac nhan');
    bam(hop(m).querySelector('[data-hkx]'), 'Thoi');
    await cho();
    assert.equal(goiKhai(m).length, 0, 'Thoi thi khong gui');
    assert.equal(soHop(m), 0);
  });

  await ca('bam Khai tai khoan: gui dung lo, ho so, ban va tai khoan da xem; lenh mo lai het nut, con Can xem', async () => {
    const m = dung();
    m.g.lcXemDong(loGia(1, dongGia()), dongGia(), true);
    bam(hop(m).querySelector('[data-lckt]'), 'nut khai'); await cho();
    assert.equal(goiKhai(m).length, 0, 'chua gui truoc khi xac nhan');
    bam(hop(m).querySelector('[data-hkok]'), 'Khai tai khoan'); await cho();
    const g = goiKhai(m);
    assert.equal(g.length, 1);
    assert.deepStrictEqual(g[0].ts, { ma: 'LC-GIA-1', ho_so: 'APP-GIA-848', ban: 1, stk4: '0011',
      ngan_hang: 'VCB - Ngân hàng TMCP Ngoại thương Việt Nam', ten_nhan: 'CONG TY GIA' });
    assert(m.toast.join(' ').includes('Đã khai tài khoản'));
    assert.equal(m.ve.length, 1, 've lai lo tu phan hoi');
    assert.equal(m.ve[0].ban, 2);
    assert(!hop(m).querySelector('[data-lckt]'), 'lenh mo lai khong con nut khai');
    assert(hop(m).textContent.includes('Cần xem') && hop(m).textContent.includes('mới khai'), hop(m).textContent);
  });

  await ca('may chu tu choi (tai khoan vua doi): bao loi, khong ve lo cu, tai lai lo', async () => {
    const m = dung({ loi: 'Tài khoản nhận của lệnh vừa đổi (số tài khoản). Mở lại lệnh, đọc tài khoản rồi bấm Khai tài khoản này lần nữa. Máy chưa khai gì.' });
    m.g.lcXemDong(loGia(1, dongGia()), dongGia(), true);
    bam(hop(m).querySelector('[data-lckt]')); await cho();
    bam(hop(m).querySelector('[data-hkok]')); await cho();
    assert(hop(m).textContent.includes('Máy chưa khai gì'), 'bao tin loi');
    assert.equal(m.ve.length, 0);
    assert.deepStrictEqual(m.mo, ['LC-GIA-1'], 'tai lai lo');
  });

  await ca('khong co nut: lenh khong co co khai, hay nguoi xem khong sua duoc lo', async () => {
    const m = dung();
    m.g.lcXemDong(loGia(1, dongGia({ khai_tk: false })), dongGia({ khai_tk: false }), true);
    assert(!hop(m).querySelector('[data-lckt]'), 'khong co co');
    bam(hop(m).querySelector('[data-hkx]')); await cho();
    m.g.lcXemDong(loGia(1, dongGia()), dongGia(), false);
    assert(!hop(m).querySelector('[data-lckt]'), 'khong sua duoc');
  });

  console.log('\n  v848 Khai tai khoan tren lo: ' + dat + ' ca dat, ' + hong + ' ca hong');
  process.exit(hong ? 1 : 0);
})();
