/* v1028: đính uỷ nhiệm chi báo đúng kết quả tự ghi nhận; tin gộp mở thẳng màn Rà.
 * Chạy THẬT mã trong 19-ho-so-tt.js, chỉ thay máy chủ, hộp chọn tệp và khung màn. Dữ liệu giả.
 *   node vagabond/khung/kiem_thu/hanh_vi/may_lam_thay_1028.js
 */
'use strict';
const fs = require('fs'), path = require('path'), vm = require('vm'), assert = require('assert');
const HS = fs.readFileSync(path.resolve(__dirname, '../../../public/js/bep/19-ho-so-tt.js'), 'utf8');
function layHam(ten) {
  let dau = HS.indexOf('\nfunction ' + ten + '(');
  if (dau < 0) dau = HS.indexOf('\nasync function ' + ten + '(');
  if (dau < 0) throw new Error('Khong thay ham ' + ten);
  const het = HS.indexOf('\n}', dau);
  return HS.slice(dau + 1, het + 2);
}
function dung(tra, them) {
  const nhat = [];
  const that = Object.assign({
    console, JSON, Math, Date, String, Number, Array, Object, RegExp, Promise, Error, URLSearchParams,
    busy() {}, toast: m => nhat.push('toast:' + m), baoTin: m => nhat.push('bao:' + m), errMsg: e => e.message,
    huChonTep: async () => ({ size: 10, name: 'unc.pdf' }), huUpTep: async () => 'TEP-GIA',
    go: fn => { nhat.push('go:' + (fn.name || 'ham')); return fn(); }, frame: () => nhat.push('khung'),
    scrHoSoTTView: ma => nhat.push('hs:' + ma), scrRaHoSo: function scrRaHoSo() { nhat.push('man-ra'); },
    vgbManNay: () => () => false, hsKhoangNgay: () => ({}), hsNcc: '', hsTim: '', hsLoai: '', hsCpThue: '', hsTkChi: '',
    HS_MO: null, hsBuocTin: {}, HS_MO_RA: false,
    api: async (d, ts) => { nhat.push('api:' + d); if (tra instanceof Error) throw tra; return tra; },
  }, them || {});
  that.globalThis = that; vm.createContext(that);
  vm.runInContext(['hsCauTuGhi', 'hsMoRa', 'scrHoSoTT', 'hsHanh'].map(layHam).join('\n'), that);
  return { g: that, nhat };
}
let dat = 0, hong = 0;
async function ca(ten, f) { try { await f(); dat++; console.log('  DAT   ' + ten); } catch (e) { hong++; console.log('  HONG  ' + ten + '\n   ' + e.stack); } }

(async () => {
  const bam = async tra => { const m = dung(tra); await m.g.hsHanh('dinhunc', { ma: 'APP-GIA' }); return m.nhat; };
  await ca('da ghi nhan: bao Da thanh toan, but toan, thu chua gui; ve lai ho so', async () => {
    const n = await bam({ tep: [], tu_ghi_nhan: { ok: 1, but_toan: 'PE-GIA', thu: { gui: 0, vi_sao: 'chưa có email.' } } });
    const b = n.find(x => x.startsWith('bao:'));
    assert(b.includes('Đã đính uỷ nhiệm chi.') && b.includes('Đã thanh toán (bút toán PE-GIA)') && b.includes('chưa có email.'), b);
    assert(!n.some(x => x.startsWith('toast:')) && n.includes('hs:APP-GIA'));
  });
  await ca('chua ghi nhan duoc: noi da dinh va ly do, khong noi da thanh toan', async () => {
    const b = (await bam({ tep: [], tu_ghi_nhan: { ok: 0, vi_sao: 'Chưa thấy dòng sao kê.' } })).find(x => x.startsWith('bao:'));
    assert(b.includes('Đã đính uỷ nhiệm chi, hồ sơ chờ kế toán') && b.includes('Chưa thấy dòng sao kê.') && !b.includes('Đã thanh toán'), b);
  });
  await ca('giam doc chua duyet: chi bao da dinh', async () => {
    const n = await bam({ tep: [] });
    assert(n.some(x => x.startsWith('toast:Đã đính')) && !n.some(x => x.startsWith('bao:')), n.join('|'));
  });
  await ca('may chu loi: bao loi, khong ve lai nhu da dinh', async () => {
    const n = await bam(new Error('mất mạng'));
    assert(n.includes('bao:mất mạng') && !n.some(x => x.startsWith('hs:')), n.join('|'));
  });
  await ca('link ra=1: dung duong moi nhan, vao man Ra mot lan, lui ve la danh sach', async () => {
    const m = dung({}, { HS_MO_RA: true });
    assert.deepStrictEqual([['?ra=1', '/ho-so-thanh-toan'], ['?a=2&ra=1', '/ho-so-thanh-toan/'], ['?ra=10', '/ho-so-thanh-toan'], ['', '/ho-so-thanh-toan'], ['?ra=1', '/bep']]
      .map(x => m.g.hsMoRa(x[0], x[1])), [true, true, false, false, false]);
    await m.g.scrHoSoTT(); assert(m.nhat.includes('man-ra') && !m.nhat.some(x => x.startsWith('api:')));
    await m.g.scrHoSoTT(); assert.deepStrictEqual(m.nhat.filter(x => x === 'man-ra').length, 1);
    assert(m.nhat.includes('api:vagabond.ho_so_tt.danh_sach'));
  });
  console.log(dat + ' ca dat, ' + hong + ' ca hong');
  process.exit(hong ? 1 : 0);
})();
