/* v1183 hành vi: ba ô Nhãn hiệu, Xuất xứ, Quy cách ở Gom yêu cầu mua và trên đơn mua. Nạp thật các hàm của 70 và 16.
 * Chạy: node vagabond/khung/kiem_thu/hanh_vi/dac_diem_hang_1183.js */
'use strict';
const fs = require('fs'), path = require('path'), vm = require('vm'), assert = require('assert/strict');
const doc = n => fs.readFileSync(path.resolve(__dirname, '../../../public/js/bep', n), 'utf8');
const GOM = doc('70-gom-mua.js'), DON = doc('16-mua-hang.js'), NHAP = doc('06-nhap-kho-kiem-ke.js');
function lay(dau, MA) {
  const i = MA.indexOf(dau + '(');
  assert(i >= 0, 'thiếu ' + dau);
  let sau = 0;
  for (let j = MA.indexOf('{', i); j < MA.length; j++) {
    if (MA[j] === '{') sau++;
    else if (MA[j] === '}' && !--sau) return MA.slice(i, j + 1);
  }
  throw new Error(dau);
}
const o = (ten, gia, khac) => ({ ten, ncc: 'A', ten_ncc: 'Nhà A', dvt: 'Kg', he_so: 1000, gia, ngay: '2026-12-01', khac_hang: khac || 0 });
const F = 'Trà mẫu F50', M = 'Trà <mẫu> MOK4';
const mon = (hang, chon) => ({ ma: 'TRA', ten: 'Trà F50', dvt: 'Gram', xin: 2000, mua: 2000, gia: 190, thue: 8, dv_gia: { dvt: 'Kg', he_so: 1000 }, hang, hang_chon: chon, phieu: [] });
function moi(m, traLoi) {
  const g = { console, JSON, Math, Number, String, Object, Array, isNaN, GM: { d: { nhom: [{ ncc: 'A', mon: [m] }] }, sua: {}, hang: {}, dan: {}, dvm: {}, trung: {} },
    h: s => String(s == null ? '' : s).replace(/&/g, '&amp;').replace(/</g, '&lt;'), kl: (s, d) => s + ' ' + d, num: String, money: v => String(Math.round(v)), dmy: String, slChuoi: String,
    hdmDong: () => '', errMsg: e => e.message, busy: () => 0, toast: t => { g.baoTin = t; }, scrGomMua: async () => 0, scrDonMuaXem: 'XEM', go: f => { g.den = f; }, poXem: 'PO-1', gui: [],
    hoiChon: async (t, m2, ds) => { g.ds = ds; return traLoi; }, api: async (ten, a) => { g.gui.push([ten, a]); return ten.endsWith('.xem') ? { gom: 1, hang: [o(F, 205200)] } : {}; },
    hopKhung: (t, than, chan) => {
      const oSo = { value: (than.match(/id="sgGia"[^>]*value="([^"]*)"/) || [])[1] }, loi = { textContent: '' }, nutTen = { innerHTML: '' };
      const oDd = [0, 1, 2].map(i => ({ value: (than.match(new RegExp('id="sgDd' + i + '"[^>]*value="([^"]*)"')) || [])[1] })), khoi = { hidden: / hidden>/.test(than) };
      return g.hop = { oDd, khoi, than, chan, oSo, loi, nutTen, dongRoi: false, ov: {}, dong() { this.dongRoi = true; },
        box: { querySelector: s => s === '#sgGia' ? oSo : /^#sgDd/.test(s) ? oDd[+s.slice(5)] : s === '[data-sgkhoidd]' ? khoi : s === '[data-sgloi]' ? loi : s === '[data-sgten]' ? nutTen : /^\[data-sg(nhac|them)\]$/.test(s) ? {} : null } };
    } };
  g.bam = async attr => g.hop.box.onclick({ target: { closest: s => s === '[' + attr + ']' ? {} : null } });
  vm.createContext(g);
  vm.runInContext(['function gmSoMua', 'function gmTimHang', 'function gmPhan', 'function gmGiaPhan', 'function gmDvGia', 'function gmDongChot', 'function gmTienMon', 'function gmMoTaHang',
    'function gmChuGia', 'function gmNutGia', 'function gmNhacHang', 'function gmKhoiHang', 'function gmNutDan', 'function gmTimMon', 'async function gmDoiHang', 'function gmSuaGia', 'function gmDacDiem', 'function gmHangMoi', 'function gmGhiHang', 'function gmTenHang', 'function gmQuyCach', 'function gmDatHang', 'function gmHopMoi', 'function gmNhanHieuMoi'].map(t => lay(t, GOM)).join('\n') + '\n' +
    ['function sgHop', 'function sgLuaChon', 'async function sgMoDon', 'function sgDoc', 'function sgDaSua', 'function sgBo', 'function sgChuBo'].map(t => lay(t, DON)).join('\n') + '\n' + lay('function ddhDoc', NHAP) + '\n' + lay('function ddhDong', NHAP) + '\n' + /var SG_DD = .*/.exec(DON)[0], g);
  g.chot = () => JSON.parse(JSON.stringify(g.gmDongChot(g.GM.d.nhom[0])));
  return g;
}
const DX = 'Nhãn hiệu: Mẫu\nQuy cách: Túi 1 kg\nTên hàng: ' + F;
(async () => {
  let g = moi(mon([], -1));
  /* Dòng hiện ra: có nhãn, thoát chữ; đơn cũ hiện tên hàng; trống thì không có gì. */
  const x = g.ddhDong({ dd: 'Nhãn hiệu: <Mẫu>: A\nXuất xứ:\nghi tay', hang: 'dài' });
  assert(/Nhãn hiệu:<\/span>/.test(x) && x.includes('&lt;Mẫu>: A') && x.includes('ghi tay') && !x.includes('Xuất xứ') && !x.includes('dài'), x);
  assert(g.ddhDong({ dd: '', hang: 'Tên <dài>' }).includes('Tên &lt;dài>'));
  assert.equal(g.ddhDong({}), '');

  /* Đơn mua: mở hộp có ba ô điền sẵn; chỉ sửa giá thì không gửi ba ô. */
  const d = { name: 'PO-1' }, r = { dong: 'R1', ten: 'Trà F50', dvt: 'Kg', gia: 300000, hang: F, dd: DX };
  const may = suaDuoc => { g = moi(mon([], -1), '0'); const cu = g.api;
    g.api = async (t, a) => { const kq = await cu(t, a); return t.endsWith('.xem') ? { gom: 0, dd: DX, dd_sua: suaDuoc, hang: [Object.assign(o(M, 205200), { dd: 'Nhãn hiệu: Khác\nXuất xứ: Pháp' })] } : kq; }; };
  may(1); await g.sgMoDon(d, r);
  assert.deepEqual(g.hop.oDd.map(v => v.value), ['Mẫu', '', 'Túi 1 kg']);
  assert(!g.hop.khoi.hidden);
  g.hop.oSo.value = '290000'; await g.bam('data-sgluu');
  assert(!('dac_diem' in g.gui.at(-1)[1]), 'không sửa ba ô thì không gửi');
  /* Ghi xuất xứ: chỉ gửi ô đã sửa kèm chữ lúc mở, không gửi hai ô kia. */
  await g.sgMoDon(d, r); g.hop.oDd[1].value = ' Nhật Bản '; await g.bam('data-sgluu');
  assert.deepEqual(JSON.parse(g.gui.at(-1)[1].dac_diem), { 'Xuất xứ': ['', 'Nhật Bản'] });
  assert.equal(g.baoTin, 'Đã sửa đơn PO-1');
  /* Tên hàng chưa nối: nói rõ đơn sau chưa tự điền, không báo như đã nhớ. */
  const cuApi = g.api; g.api = async (t, a) => t.endsWith('.sua') ? { ok: 1, doi: 1, nho: 0 } : cuApi(t, a);
  await g.sgMoDon(d, r); g.hop.oDd[1].value = 'Pháp'; await g.bam('data-sgluu');
  assert(/đơn sau chưa tự điền/.test(g.baoTin), g.baoTin); g.api = cuApi;
  /* Đổi hàng thì ba ô đổi theo hàng mới, không mang nhãn hiệu cũ sang; bỏ tên thì ẩn ba ô và không gửi. */
  await g.sgMoDon(d, r); g.hop.oDd[1].value = 'Nhật'; await g.bam('data-sgten');
  assert.deepEqual(g.hop.oDd.map(v => v.value), ['Khác', 'Pháp', '']);
  await g.bam('data-sgluu');
  assert(g.gui.at(-1)[1].ten === M && !('dac_diem' in g.gui.at(-1)[1]));
  g.hoiChon = async () => 'khong'; await g.sgMoDon(d, r); await g.bam('data-sgten');
  assert(g.hop.khoi.hidden); await g.bam('data-sgluu');
  assert(g.gui.at(-1)[1].ten === '' && !('dac_diem' in g.gui.at(-1)[1]));
  /* Bao bì lấy từ ô Quy cách trên Món: không có ba ô. */
  may(0); await g.sgMoDon(d, r);
  assert(!/sgDd0/.test(g.hop.than));

  /* Gom yêu cầu mua: hiện ba dòng, sửa ba ô thì gọi lưu nhớ, không biến giá lần trước thành giá sửa tay. */
  const m = Object.assign(mon([Object.assign(o(F, 190), { dd: DX })], 0), { dd_sua: 1 }); g = moi(m);
  let html = g.gmKhoiHang(m, 'A');
  assert(/Nhãn hiệu: Mẫu<br>Quy cách: Túi 1 kg/.test(html) && !/Tên hàng: /.test(html) && /Sửa giá, nhãn hiệu/.test(html), html);
  g.api = async (t, a) => { g.gui.push([t, a]); return { dd: 'Nhãn hiệu: Mẫu\nXuất xứ: Nhật' }; };
  g.gmSuaGia('TRA', 0); g.hop.oDd[1].value = 'Nhật'; await g.bam('data-sgluu');
  assert.equal(g.gui[0][0], 'vagabond.dac_diem_hang.luu');
  assert.deepEqual([g.gui[0][1].ma, g.gui[0][1].ncc, g.gui[0][1].ten], ['TRA', 'A', F]);
  assert(/Xuất xứ: Nhật/.test(g.gmKhoiHang(m, 'A')));
  assert.deepEqual(g.chot(), [{ ma: 'TRA', sl: 2000, ten: F, ncc: 'A' }]);
  /* Máy chủ từ chối thì hộp còn mở, giá chưa đổi. */
  g.api = async () => { throw new Error('không còn trong danh sách'); };
  g.gmSuaGia('TRA', 0); g.hop.oDd[0].value = 'B'; g.hop.oSo.value = '1'; await g.bam('data-sgluu');
  assert(!g.hop.dongRoi && /không còn/.test(g.hop.loi.textContent) && g.chot()[0].gia === undefined);
  console.log('dac_diem_hang_1183: đạt');
})().catch(e => { console.error(e.stack); process.exit(1); });
