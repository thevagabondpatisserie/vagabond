/* v1164 hành vi: sửa giá, đổi hoặc bỏ tên hàng ở Gom yêu cầu mua và trên đơn mua. Nạp thật các hàm của 70 và 16.
 * Chạy: node vagabond/khung/kiem_thu/hanh_vi/sua_gia_mua_1164.js */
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
      return g.hop = { than, chan, oSo, loi, nutTen, dongRoi: false, ov: {}, dong() { this.dongRoi = true; },
        box: { querySelector: s => s === '#sgGia' ? oSo : s === '[data-sgloi]' ? loi : s === '[data-sgten]' ? nutTen : /^\[data-sg(nhac|them|khoidd)\]$/.test(s) ? {} : null } };
    } };
  g.bam = async attr => g.hop.box.onclick({ target: { closest: s => s === '[' + attr + ']' ? {} : null } });
  vm.createContext(g);
  vm.runInContext(['function gmSoMua', 'function gmTimHang', 'function gmPhan', 'function gmGiaPhan', 'function gmDvGia', 'function gmDongChot', 'function gmTienMon', 'function gmMoTaHang',
    'function gmChuGia', 'function gmNutGia', 'function gmNhacHang', 'function gmKhoiHang', 'function gmNutDan', 'function gmTimMon', 'async function gmDoiHang', 'function gmSuaGia', 'function gmDacDiem', 'function gmGhiHang', 'function gmTenHang', 'function gmQuyCach', 'function gmDatHang'].map(t => lay(t, GOM)).join('\n') + '\n' +
    ['function sgHop', 'function sgLuaChon', 'async function sgMoDon', 'function sgDoc', 'function sgDaSua', 'function sgBo'].map(t => lay(t, DON)).join('\n') + '\n' + lay('function ddhDoc', NHAP) + '\n' + /var SG_DD = .*/.exec(DON)[0], g);
  g.chot = () => JSON.parse(JSON.stringify(g.gmDongChot(g.GM.d.nhom[0])));
  return g;
}
(async () => {
  /* Món chỉ có một tên hàng, lại là hạng khác: máy không điền, nói rõ vì sao, vẫn đổi được. */
  let m = mon([o(M, 300, 1)], -1), g = moi(m, 'khong');
  let html = g.gmKhoiHang(m, 'A');
  assert(/Chưa chọn tên hàng/.test(html) && /máy không điền/.test(html) && /data-gmhang="TRA"/.test(html) && /data-gmgia="TRA"/.test(html), html);
  assert(!html.includes('<mẫu>') && html.includes('&lt;mẫu>'), 'tên hàng phải thoát chữ');
  assert.deepEqual(g.chot(), [{ ma: 'TRA', sl: 2000 }]);

  /* Món một tên, máy điền sẵn: bỏ được tên, máy không điền lại, giá về giá chung. */
  m = mon([o(F, 190)], 0); g = moi(m, 'khong');
  assert.equal(g.chot()[0].ten, F);
  await g.gmDoiHang('TRA', 0);
  assert.equal(g.ds.at(-1).k, 'khong');
  assert.deepEqual(g.chot(), [{ ma: 'TRA', sl: 2000, khong_ten: 1 }]);
  assert(/Không ghi tên hàng/.test(g.gmKhoiHang(m, 'A')));

  /* Sửa giá gõ theo Kg, gửi theo Gram, tiền tạm tính theo giá sửa; giữ khi bỏ tên; đổi tên hàng thì bỏ giá cũ. */
  g.gmSuaGia('TRA', 0);
  assert(/Giá mỗi Kg, chưa VAT/.test(g.hop.than) && g.hop.oSo.value === '190000', g.hop.than);
  g.hop.oSo.value = '185000'; await g.bam('data-sgluu');
  assert(g.hop.dongRoi);
  assert.deepEqual(g.chot(), [{ ma: 'TRA', sl: 2000, gia: 185, khong_ten: 1 }]);
  assert.equal(g.gmTienMon(m), 370000);
  assert(/giá sửa 185000 đ\/Kg/.test(g.gmKhoiHang(m, 'A')));
  g.hoiChon = async () => '0'; await g.gmDoiHang('TRA', 0);
  assert.deepEqual(g.chot(), [{ ma: 'TRA', sl: 2000, ten: F, ncc: 'A' }]);
  g.gmSuaGia('TRA', 0); g.hop.oSo.value = '180000'; await g.bam('data-sgluu');
  assert.equal(g.chot()[0].gia, 180);
  g.GM.d.nhom[0].mon[0].hang = []; g.GM.d.nhom[0].mon[0].hang_chon = -1;
  assert.deepEqual(g.chot(), [{ ma: 'TRA', sl: 2000 }], 'tên không còn thì giá sửa cho tên đó cũng bỏ');

  /* Giá trống, giá 0: không lưu, không đóng hộp. */
  m = mon([], -1); g = moi(m);
  assert(/data-gmgia/.test(g.gmKhoiHang(m, 'A')), 'món chưa có tên hàng vẫn sửa giá được');
  for (const v of ['', '0', '-3']) {
    g.gmSuaGia('TRA', 0); g.hop.oSo.value = v; await g.bam('data-sgluu');
    assert(!g.hop.dongRoi && /lớn hơn 0/.test(g.hop.loi.textContent), 'giá ' + v);
  }
  assert.deepEqual(g.chot(), [{ ma: 'TRA', sl: 2000 }]);

  /* Hai hãng: sửa giá phần thêm không đụng phần đầu; phần thêm không được bỏ tên. */
  m = mon([o(F, 190), o('Trà mẫu GM50', 200)], 0); g = moi(m, '0');
  await g.gmDoiHang('TRA', -1);
  assert(!g.ds.some(x => x.k === 'khong'), 'mua thêm hãng phải có tên');
  g.GM.hang.TRA.them[0].sl = 500;
  g.gmSuaGia('TRA', 1); g.hop.oSo.value = '210000'; await g.bam('data-sgluu');
  assert.deepEqual(g.chot().map(x => [x.sl, x.gia]), [[1500, undefined], [500, 210]]);
  g.hoiChon = async () => '0'; await g.gmDoiHang('TRA', 1);
  assert.equal(g.chot()[1].gia, undefined, 'đổi hãng của phần thêm thì bỏ giá sửa tay của hãng cũ');

  /* Đơn mua: chọn tên thì điền giá của tên đó, gửi kèm giá và tên đang nhìn; lỗi máy chủ thì hộp còn mở. */
  g = moi(mon([], -1), '0');
  const d = { name: 'PO-1', thue_dong: { gom: 0 }, gui_thu: { trang_thai: 'Đã gửi' } }, r = { dong: 'R1', ten: 'Trà F50', dvt: 'Kg', gia: 300000, hang: M };
  await g.sgMoDon(d, r);
  assert(/đã gồm VAT/.test(g.hop.than) && g.hop.oSo.value === '300000');
  await g.bam('data-sgten');
  assert.equal(g.hop.oSo.value, '205200');
  const apiCu = g.api; g.api = async () => { throw new Error('Dòng này vừa có người sửa.'); };
  await g.bam('data-sgluu');
  assert(!g.hop.dongRoi && /vừa có người sửa/.test(g.hop.loi.textContent));
  g.api = apiCu; await g.bam('data-sgluu');
  assert.deepEqual(JSON.parse(JSON.stringify(g.gui.at(-1))), ['vagabond.sua_don_mua.sua', { don: 'PO-1', dong: 'R1', gia: 205200, ten: F, gia_cu: 300000, ten_cu: M }]);
  assert(g.hop.dongRoi && g.den === 'XEM' && /gửi lại bản mới/.test(g.baoTin));
  console.log('sua_gia_mua_1164: đạt');
})().catch(e => { console.error(e.stack); process.exit(1); });
