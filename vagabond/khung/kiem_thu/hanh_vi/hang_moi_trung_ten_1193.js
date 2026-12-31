/* v1202 hành vi: hàng mới chưa có hoá đơn, hai nhãn hiệu cùng một tên, quy cách bao bì. Nạp thật các hàm của 70 và 16.
 * Chạy: node vagabond/khung/kiem_thu/hanh_vi/hang_moi_trung_ten_1193.js */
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
      const oSo = { value: (than.match(/id="sgGia"[^>]*value="([^"]*)"/) || [])[1] }, loi = { textContent: '' }, nutTen = { innerHTML: '' }, nhac = {}, nutThem = {}, oQc = { value: (than.match(/id="sgQc"[^>]*>([^<]*)</) || [])[1] };
      const oDd = [0, 1, 2].map(i => ({ value: (than.match(new RegExp('id="sgDd' + i + '"[^>]*value="([^"]*)"')) || [])[1] })), khoi = { hidden: / hidden>/.test(than) };
      return g.hop = { oQc, nhac, nutThem, tuaDe: t, oDd, khoi, than, chan, oSo, loi, nutTen, dongRoi: false, ov: {}, dong() { this.dongRoi = true; },
        box: { querySelector: s => s === '#sgGia' ? oSo : /^#sgDd/.test(s) ? oDd[+s.slice(5)] : s === '#sgQc' ? oQc : s === '[data-sgnhac]' ? nhac : s === '[data-sgthem]' ? nutThem : s === '[data-sgkhoidd]' ? khoi : s === '[data-sgloi]' ? loi : s === '[data-sgten]' ? nutTen : /^\[data-sg(nhac|them)\]$/.test(s) ? {} : null } };
    } };
  g.bam = async attr => g.hop.box.onclick({ target: { closest: s => s === '[' + attr + ']' ? {} : null } });
  vm.createContext(g);
  vm.runInContext(['function gmSoMua', 'function gmTimHang', 'function gmPhan', 'function gmGiaPhan', 'function gmDvGia', 'function gmDongChot', 'function gmTienMon', 'function gmMoTaHang',
    'function gmChuGia', 'function gmNutGia', 'function gmNhacHang', 'function gmKhoiHang', 'function gmNutDan', 'function gmTimMon', 'async function gmDoiHang', 'function gmSuaGia', 'function gmDacDiem', 'function gmHangMoi', 'function gmGhiHang', 'function gmTenHang', 'function gmQuyCach', 'function gmDatHang', 'function gmHopMoi', 'function gmNhanHieuMoi'].map(t => lay(t, GOM)).join('\n') + '\n' +
    ['function sgHop', 'function sgLuaChon', 'async function sgMoDon', 'function sgDoc', 'function sgDaSua', 'function sgBo', 'function sgChuBo'].map(t => lay(t, DON)).join('\n') + '\n' + lay('function ddhDoc', NHAP) + '\n' + lay('function ddhDong', NHAP) + '\n' + /var SG_DD = .*/.exec(DON)[0], g);
  g.chot = () => JSON.parse(JSON.stringify(g.gmDongChot(g.GM.d.nhom[0])));
  return g;
}

const BO = { 'Nhãn hiệu': 'Mới', 'Xuất xứ': 'Ý', 'Quy cách': 'Hộp 1 lít' };
const ghi = (g, v) => v.forEach((x, i) => { g.hop.oDd[i].value = x; });
(async () => {
  /* Món chưa có tên hàng nào: ba ô nằm sẵn trong hộp sửa giá. Ghi nhãn hiệu thì thành hàng mới, chỉ sửa giá thì như cũ. */
  let m = Object.assign(mon([], -1), { dd_sua: 1 }), g = moi(m);
  g.gmSuaGia('TRA', 0);
  assert(g.hop.tuaDe === 'Sửa giá, nhãn hiệu' && /chưa có hoá đơn/.test(g.hop.nhac.textContent) && g.hop.nutThem.hidden);
  ghi(g, ['', 'Ý', '']); await g.bam('data-sgluu');
  assert(/Ghi Nhãn hiệu/.test(g.hop.loi.textContent) && !g.hop.dongRoi, 'ghi xuất xứ mà thiếu nhãn hiệu thì nhắc');
  ghi(g, ['', '', '']); g.hop.oSo.value = '200000'; await g.bam('data-sgluu');
  assert.deepEqual(g.chot(), [{ ma: 'TRA', sl: 2000, gia: 200 }]);
  g.gmSuaGia('TRA', 0); ghi(g, [' Mới ', 'Ý', 'Hộp 1 lít']); await g.bam('data-sgluu');
  assert.deepEqual(g.chot(), [{ ma: 'TRA', sl: 2000, ncc: 'A', moi: BO, gia: 200 }]);
  assert.equal(g.gui.length, 0, 'hàng mới đi theo đơn, không gọi lưu nhớ');
  let html = g.gmKhoiHang(m, 'A');
  assert(/Mới \(chưa có hoá đơn\)/.test(html) && /Xuất xứ: Ý/.test(html) && !/undefined/.test(html), html);
  /* Mở lại: ba ô, giá còn nguyên; bản nháp là chữ thuần nên lưu ra đọc lại như cũ. */
  g.GM.hang = JSON.parse(JSON.stringify(g.GM.hang)); g.gmSuaGia('TRA', 0);
  assert.deepEqual(g.hop.oDd.map(x => x.value), ['Mới', 'Ý', 'Hộp 1 lít']); assert.equal(g.hop.oSo.value, '200000');
  ghi(g, ['', 'Ý', 'Hộp 1 lít']); await g.bam('data-sgluu'); assert(!g.hop.dongRoi);

  /* Món đã có tên: Đổi, chọn Hàng chưa có trong danh sách. Giá để trống, phải gõ. */
  m = Object.assign(mon([o(F, 190)], 0), { dd_sua: 1 }); g = moi(m, 'moi');
  await g.gmDoiHang('TRA', 0);
  assert.deepEqual(JSON.parse(JSON.stringify(g.ds.map(x => x.k))), ['0', 'moi', 'khong']);
  ghi(g, ['Mới', 'Ý', 'Hộp 1 lít']); await g.bam('data-sgluu'); assert(/lớn hơn 0/.test(g.hop.loi.textContent));
  g.hop.oSo.value = '150000'; await g.bam('data-sgluu');
  assert.deepEqual(g.chot(), [{ ma: 'TRA', sl: 2000, ncc: 'A', moi: BO, gia: 150 }]);
  /* Mua thêm hàng mới bên cạnh tên đang có, giữ số mua đã gõ khi sửa lại. */
  g = moi(m, 'moi'); await g.gmDoiHang('TRA', -1);
  assert.deepEqual(JSON.parse(JSON.stringify(g.ds.map(x => x.k))), ['moi']);
  ghi(g, ['Mới', 'Ý', 'Hộp 1 lít']); g.hop.oSo.value = '150000'; await g.bam('data-sgluu');
  g.GM.hang.TRA.them[0].sl = 500;
  g.gmSuaGia('TRA', 1); g.hop.oSo.value = '160000'; await g.bam('data-sgluu');
  assert.deepEqual(g.chot(), [{ ma: 'TRA', sl: 1500, ten: F, ncc: 'A' }, { ma: 'TRA', sl: 500, ncc: 'A', moi: BO, gia: 160 }]);
  /* Đơn sau: hàng mới đã đặt nằm trong danh sách, có giá lần đặt trước. */
  const cu = { ten: '', moi: 1, ncc: 'A', ten_ncc: 'Nhà A', dvt: 'Kg', he_so: 1000, gia: 150, ngay: '2026-12-29', dd: g.sgChuBo(BO) };
  m = Object.assign(mon([cu, o(F, 190)], 0), { dd_sua: 1 }); g = moi(m, '1');
  assert.deepEqual(g.chot(), [{ ma: 'TRA', sl: 2000, ncc: 'A', moi: BO }]); assert.equal(g.gmTienMon(m), 300000);
  await g.gmDoiHang('TRA', 0); assert.equal(g.chot()[0].ten, F);
  g.hoiChon = async (t, x, ds) => { g.ds = ds; return '0'; };
  await g.gmDoiHang('TRA', 0); assert(/^Mới, Hộp 1 lít$/.test(g.ds[0].nhan) && /Chưa có hoá đơn/.test(g.ds[0].mo_ta));
  assert.deepEqual(g.chot(), [{ ma: 'TRA', sl: 2000, ncc: 'A', moi: BO }]);

  /* Thêm nhãn hiệu cùng tên: hộp giữ quy cách, máy chủ trả về thì danh sách tách hai dòng và chọn dòng mới. */
  m = Object.assign(mon([Object.assign(o(F, 190), { dd: 'Nhãn hiệu: Cũ\nQuy cách: Túi 1 kg' })], 0), { dd_sua: 1 }); g = moi(m);
  g.api = async (t, a) => { g.gui.push([t, a]); return { dd: 'Nhãn hiệu: Khác\nQuy cách: Túi 1 kg', hieu: 'Khác', hieu_cu: 'Cũ' }; };
  g.gmSuaGia('TRA', 0); assert(!g.hop.nutThem.hidden); await g.bam('data-sgthem');
  assert.deepEqual(g.hop.oDd.map(x => x.value), ['', '', 'Túi 1 kg']);
  await g.bam('data-sgluu'); assert(/Ghi Nhãn hiệu/.test(g.hop.loi.textContent));
  g.hop.oDd[0].value = 'Khác'; await g.bam('data-sgluu');
  assert.deepEqual([g.gui[0][1].them, JSON.parse(g.gui[0][1].dac_diem)], [1, { 'Nhãn hiệu': ['', 'Khác'], 'Quy cách': ['', 'Túi 1 kg'] }]);
  assert.deepEqual(m.hang.map(x => x.hieu), ['Cũ', 'Khác']);
  assert.deepEqual(g.chot(), [{ ma: 'TRA', sl: 2000, ten: F, ncc: 'A', hieu: 'Khác', gia: 190 }]);
  /* Mua cả hai nhãn hiệu trong một đơn. */
  g.hoiChon = async (t, x, ds) => { g.ds = ds; return '0'; }; await g.gmDoiHang('TRA', -1); g.GM.hang.TRA.them[0].sl = 500;
  assert.equal(g.ds[0].nhan, 'Cũ: ' + F);
  assert.deepEqual(g.chot().map(x => [x.hieu, x.sl]), [['Khác', 1500], ['Cũ', 500]]);
  /* Đổi nhãn hiệu của một dòng thì phần đang chọn đi theo, gửi đúng nhãn hiệu cũ để máy chủ tìm. */
  g.api = async (t, a) => { g.gui.push([t, a]); return { dd: 'Nhãn hiệu: Khác 2', hieu: 'Khác 2', hieu_cu: 'Khác' }; };
  g.gmSuaGia('TRA', 0); g.hop.oDd[0].value = 'Khác 2'; await g.bam('data-sgluu');
  assert.equal(g.gui.at(-1)[1].hieu, 'Khác'); assert.deepEqual(g.chot().map(x => x.hieu), ['Khác 2', 'Cũ']);

  /* Bao bì: một ô Quy cách, lưu vào mã hàng, không biến giá lần trước thành giá sửa tay. */
  m = Object.assign(mon([o(F, 190)], 0), { dd_sua: 0, qc: '10x10 mm' }); g = moi(m, null);
  assert(/Quy cách: 10x10 mm/.test(g.gmKhoiHang(m, 'A')) && /Sửa giá, quy cách/.test(g.gmKhoiHang(m, 'A')));
  g.api = async (t, a) => { g.gui.push([t, a]); return { qc: a.moi }; };
  g.gmSuaGia('TRA', 0); assert(!/sgDd0/.test(g.hop.than)); await g.bam('data-sgluu'); assert.equal(g.gui.length, 0);
  g.GM.hang = {}; g.gmSuaGia('TRA', 0); g.hop.oQc.value = '12x12  mm'; await g.bam('data-sgluu');
  assert.deepEqual(JSON.parse(JSON.stringify(g.gui)), [['vagabond.dac_diem_hang.luu_quy_cach', { ma: 'TRA', cu: '10x10 mm', moi: '12x12 mm' }]]);
  assert(m.qc === '12x12 mm' && g.chot()[0].gia === undefined);
  await g.gmDoiHang('TRA', 0); assert(!g.ds.some(x => x.k === 'moi'), 'bao bì không ghi nhãn hiệu');

  /* Đơn mua: chọn hàng mới, thêm nhãn hiệu, bỏ tên, bao bì. */
  const d = { name: 'PO-1' }, r = { dong: 'R1', ten: 'Trà', dvt: 'Kg', gia: 300000, hang: F };
  const mo = async (tra, dong, xem) => { g = moi(mon([], -1), tra); const cuApi = g.api;
    g.api = async (t, a) => { const kq = await cuApi(t, a); return t.endsWith('.xem') ? Object.assign({ gom: 0, dd: '', dd_sua: 1, qc: null, hang: [o(F, 205200)] }, xem) : kq; };
    await g.sgMoDon(d, dong); };
  await mo('moi', r, { dd: 'Nhãn hiệu: Cũ' }); await g.bam('data-sgten');
  assert(/Hàng chưa có hoá đơn/.test(g.hop.nutTen.innerHTML) && !g.hop.khoi.hidden && g.hop.nutThem.hidden);
  ghi(g, ['Mới', '', '']); await g.bam('data-sgluu');
  let a = g.gui.at(-1)[1]; assert.deepEqual([a.ten, a.moi, a.hieu, JSON.parse(a.dac_diem)], ['', 1, '', { 'Nhãn hiệu': ['', 'Mới'] }]);
  /* Hai hàng mới cùng nhãn hiệu, khác quy cách: chọn dòng thứ hai rồi Lưu ngay thì gửi đủ ba ô của dòng đó. */
  const hai = ['Hộp 1 lít', 'Hộp 2 lít'].map(c => ({ ten: '', moi: 1, hieu: 'Mới', gia: 1000, ngay: '2026-12-29', dd: g.sgChuBo(Object.assign({}, BO, { 'Quy cách': c })) }));
  await mo('1', Object.assign({}, r, { hang: '' }), { dd: hai[0].dd, hang: hai }); await g.bam('data-sgten'); await g.bam('data-sgluu');
  a = g.gui.at(-1)[1]; assert.deepEqual([a.moi, a.hieu, JSON.parse(a.dac_diem)], [1, 'Mới', { 'Nhãn hiệu': ['', 'Mới'], 'Xuất xứ': ['', 'Ý'], 'Quy cách': ['', 'Hộp 2 lít'] }]);
  await mo('khong', Object.assign({}, r, { hang: '' }), { dd: 'Nhãn hiệu: Mới' });
  assert(/Hàng chưa có hoá đơn/.test(g.hop.nutTen.innerHTML)); g.hop.oDd[1].value = 'Ý'; await g.bam('data-sgluu');
  a = g.gui.at(-1)[1]; assert.deepEqual([a.moi, 'hieu' in a, JSON.parse(a.dac_diem)], [1, false, { 'Xuất xứ': ['', 'Ý'] }]);
  await g.sgMoDon(d, Object.assign({}, r, { hang: '' })); await g.bam('data-sgten'); await g.bam('data-sgluu');
  assert.deepEqual([g.gui.at(-1)[1].moi, 'dac_diem' in g.gui.at(-1)[1]], [0, false]);
  await mo('0', r, { dd: 'Nhãn hiệu: Cũ' }); await g.bam('data-sgthem'); g.hop.oDd[0].value = 'Khác'; await g.bam('data-sgluu');
  assert.deepEqual([g.gui.at(-1)[1].them, g.gui.at(-1)[1].ten], [1, F]);
  await mo('0', r, { dd_sua: 0, qc: '10x10' }); g.hop.oQc.value = '12x12'; await g.bam('data-sgluu');
  assert.deepEqual(JSON.parse(g.gui.at(-1)[1].quy_cach), ['10x10', '12x12']);
  console.log('hang_moi_trung_ten_1193: đạt');
})().catch(e => { console.error(e.stack); process.exit(1); });
