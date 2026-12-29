/* v976: màn Rà hồ sơ chờ duyệt, chạy THẬT mã trong 19-ho-so-tt.js trên DOM giả.
 * Chỉ thay api (máy chủ giả), frame (gắn thân và đáy vào DOM), go, busy, toast.
 * Dữ liệu giả.   node vagabond/khung/kiem_thu/hanh_vi/ra_ho_so_976.js
 */
'use strict';
const fs = require('fs'), path = require('path'), vm = require('vm'), assert = require('assert');
const dg = require('./dom_gia.js');
const BEP = path.resolve(__dirname, '../../../public/js/bep');
const doc = t => fs.readFileSync(path.join(BEP, t), 'utf8');
const HS = doc('19-ho-so-tt.js'), HOP = doc('07-hop-thoai.js'), NEN = doc('00-nen.js'), QUAY = doc('09-tinh-tien-quay.js'), CHU = doc('02-trang-chu.js');

function layHam(src, ten) {
  let dau = src.indexOf('\nfunction ' + ten + '(');
  if (dau < 0) dau = src.indexOf('\nasync function ' + ten + '(');
  if (dau < 0) throw new Error('Khong thay ham ' + ten);
  const i = src.indexOf('{', dau); let sau = 0;
  for (let j = i; j < src.length; j++) {
    if (src[j] === '{') sau++;
    else if (src[j] === '}' && !--sau) return src.slice(dau + 1, j + 1);
  }
}
function layBien(src, ten) { const a = src.indexOf('\nvar ' + ten + ' = '); return src.slice(a + 1, src.indexOf('\n};', a) + 3); }
const CUA_HS = HS.match(/^var hsCuaDoc = .*;$/m);
if (!CUA_HS) throw new Error('Thiếu khai báo cửa đọc hồ sơ thật');
const MA = [CUA_HS[0], require('./tim_chung.js'), layHam(NEN, 'h'), layHam(NEN, 'money'), 'var VGB_NGUONG_TIM = 7;',
  layHam(HOP, 'vgbCanOTim'), layHam(HOP, 'vgbOTim'), layHam(HOP, 'vgbNoiOTim'), layHam(HOP, 'hopKhung'), layHam(HOP, 'hoiChu'), layHam(HOP, 'hoiCo'), layHam(HOP, 'baoTin'),
  layHam(QUAY, 'locHang'), layHam(QUAY, 'locTim'), layHam(CHU, 'vclLaPhieuChi'), layBien(HS, 'LC_MAU'), layHam(HS, 'lcChip'),
  HS.slice(HS.indexOf('\nvar RA = {'))].join('\n;\n');

function hang(ma, muc, them) {
  return Object.assign({ ma, ten: 'CÔNG TY GIẢ ' + ma, loai: 'NCC', loai_nhan: 'Công nợ nhà cung cấp', tien: 1000000, so_khoan: 2, muc,
    nhan: muc, ly: muc === 'Dat' ? [] : [{ muc, cau: 'Lý do ' + ma }], nhac: [], tien_ra: 'chua', ky_duoc: 1, sinh_hd: 0, dau: 'd-' + ma }, them || {});
}
const MAC = () => [hang('X1', 'Bi chan'), hang('V1', 'Can xem'), hang('V2', 'Can xem', { ky_duoc: 0 }),
  hang('D1', 'Dat', { tien_ra: 'roi' }), hang('D2', 'Dat', { sinh_hd: 1 }), hang('D3', 'Dat'), hang('D4', 'Dat')];

function dung(rows, o) {
  o = o || {};
  const tai = dg.taiLieuGia(), goi = [], di = [], toast = [], khung = [];
  const that = {
    document: tai, console, Math, JSON, Date, String, Number, Array, Object, RegExp, Promise, Error, setTimeout, clearTimeout,
    busy() {}, toast: m => toast.push(String(m)), vgbManNay: () => () => true, scrHoSoTTView: ma => di.push('hs:' + ma),
    go(fn) { di.push(fn.name || 'ham'); return fn(); },
    frame(tua, than, opt) {
      const cu = tai.getElementById('khung'); if (cu) cu.remove();
      const k = tai.createElement('div'); k.id = 'khung';
      k.innerHTML = '<div id="vgbBody">' + than + '</div><div id="day">' + ((opt && opt.footer) || '') + '</div>';
      tai.body.appendChild(k); khung.push(than);
      return tai.getElementById('vgbBody');
    },
    api: async (duong, ts) => {
      goi.push({ duong, ts: JSON.parse(JSON.stringify(ts || {})) });
      await new Promise(r => setImmediate(r));
      if (duong === 'vagabond.ra_app.ds') { if (o.loiDs) throw new Error(o.loiDs); return { rows: rows, tong: 0, moi_luot: 2 }; }
      if (duong === 'vagabond.ra_app.duyet') {
        const ds = JSON.parse(ts.ds);
        if (o.dutTu && goi.filter(x => x.duong === duong).length >= o.dutTu) throw new Error('mất mạng');
        return { ket_qua: ds.map(d => (o.hong === d.ma ? { ma: d.ma, ok: 0, cau: 'vừa thay đổi' } : { ma: d.ma, ok: 1, da_tra: d.ma === 'D1' ? 1 : 0, cau: 'Đã duyệt.' })) };
      }
      return {};
    },
  };
  that.globalThis = that; vm.createContext(that); require('./loc_gon_that.js')(that); vm.runInContext(MA, that, { filename: 'ra_976' });
  return { g: that, tai, goi, di, toast, khung, than: () => tai.getElementById('vgbBody'), duyet: () => goi.filter(x => x.duong === 'vagabond.ra_app.duyet') };
}
async function cho(n) { for (let i = 0; i < (n || 30); i++) await new Promise(r => setImmediate(r)); }
const hop = m => { const d = m.tai.body.querySelectorAll('.shb'); return d[d.length - 1]; };
/* Nút trong thân màn nghe bằng ủy quyền trên thân. */
function bam(m, sel) { const el = m.than().querySelector(sel); assert(el, 'khong thay ' + sel); m.than().onclick({ target: el }); }

let dat = 0, hong = 0;
async function ca(ten, f) { try { await f(); dat++; console.log('  DAT   ' + ten); } catch (e) { hong++; console.log('  HONG  ' + ten + '\n   ' + String(e.stack || e).split('\n').slice(0, 5).join('\n   ')); } }

(async () => {
  await ca('nut ca nhom: hoi lai dung so, bam Thoi khong gui, bam Duyet chi gui nhom Nen duyet theo tung luot kem dau', async () => {
    const m = dung(MAC()); await m.g.scrRaHoSo();
    const nut = m.tai.getElementById('raCaNhom');
    assert(nut.textContent.includes('Duyệt 4 hồ sơ nên duyệt') && nut.textContent.includes('4.000.000'), nut.textContent);
    nut.onclick(); await cho();
    const chu = hop(m).textContent;
    assert(chu.includes('Duyệt 4 hồ sơ') && chu.includes('1 hồ sơ hoàn ứng không hoá đơn') && chu.includes('3 hồ sơ chưa chuyển tiền'), chu);
    hop(m).querySelector('[data-hkx]').click(); await cho();
    assert.equal(m.duyet().length, 0);
    nut.onclick(); await cho(); hop(m).querySelector('[data-hkok]').click(); await cho();
    assert.deepStrictEqual(m.duyet().map(x => JSON.parse(x.ts.ds)), [[{ ma: 'D1', dau: 'd-D1' }, { ma: 'D2', dau: 'd-D2' }], [{ ma: 'D3', dau: 'd-D3' }, { ma: 'D4', dau: 'd-D4' }]]);
    assert(m.duyet().every(x => x.ts.ca_nhom === 1));
    const kq = hop(m).textContent;
    assert(kq.includes('Đã duyệt 4 hồ sơ') && kq.includes('1 hồ sơ đã ghi nhận') && kq.includes('3 hồ sơ chờ Kế toán'), kq);
    assert.equal(m.goi.filter(x => x.duong === 'vagabond.ra_app.ds').length, 2, 'tai lai danh sach');
  });
  await ca('mot ho so doi, mot luot dut mang: noi ro, khong bao xong het', async () => {
    let m = dung(MAC(), { hong: 'D2' }); await m.g.scrRaHoSo();
    m.tai.getElementById('raCaNhom').onclick(); await cho(); hop(m).querySelector('[data-hkok]').click(); await cho();
    assert(hop(m).textContent.includes('D2: vừa thay đổi') && hop(m).textContent.includes('Còn hồ sơ chưa duyệt'), hop(m).textContent);
    m = dung(MAC(), { dutTu: 2 }); await m.g.scrRaHoSo();
    m.tai.getElementById('raCaNhom').onclick(); await cho(); hop(m).querySelector('[data-hkok]').click(); await cho();
    assert(hop(m).textContent.includes('Đã duyệt 2 hồ sơ') && hop(m).textContent.includes('Dừng giữa chừng: mất mạng'), hop(m).textContent);
  });
  await ca('tung ho so: Can xem co nut Duyet va hoi lai kem ly do; Chua nen duyet va nguoi khong ky duoc thi khong', async () => {
    const m = dung(MAC()); await m.g.scrRaHoSo();
    assert(!m.than().querySelector('[data-ra="duyet"][data-ma="X1"]') && !m.than().querySelector('[data-ra="duyet"][data-ma="V2"]'));
    bam(m, '[data-ra="duyet"][data-ma="V1"]'); await cho();
    assert(hop(m).textContent.includes('Lý do V1'), hop(m).textContent);
    hop(m).querySelector('[data-hkok]').click(); await cho();
    assert.deepStrictEqual([m.duyet()[0].ts.ca_nhom, JSON.parse(m.duyet()[0].ts.ds)], [0, [{ ma: 'V1', dau: 'd-V1' }]]);
  });
  await ca('tra lai: thieu ly do khong gui; co ly do di dung cua tu choi', async () => {
    const m = dung(MAC()); await m.g.scrRaHoSo();
    m.g.hoiChu = async () => '  '; bam(m, '[data-ra="tra"][data-ma="X1"]'); await cho();
    assert.equal(m.goi.filter(x => x.duong === 'vagabond.ho_so_tt.duyet').length, 0);
    m.g.hoiChu = async () => ' sai tài khoản '; bam(m, '[data-ra="tra"][data-ma="X1"]'); await cho();
    assert.deepStrictEqual(m.goi.filter(x => x.duong === 'vagabond.ho_so_tt.duyet').map(x => x.ts), [{ name: 'X1', buoc: 'tu_choi', ly_do: 'sai tài khoản' }]);
  });
  await ca('chip loc: loc danh sach nhung nut ca nhom giu nguyen; cham dong mo ho so', async () => {
    const m = dung(MAC()); await m.g.scrRaHoSo();
    bam(m, '[data-ramuc="Can xem"]');
    assert(m.than().querySelector('[data-ma="V1"]') && !m.than().querySelector('[data-ma="D1"]'));
    assert(m.tai.getElementById('raCaNhom').textContent.includes('4 hồ sơ'));
    bam(m, '[data-ramuc=""]'); bam(m, '[data-ratien="roi"]');
    assert(m.than().querySelector('[data-ma="D1"]') && !m.than().querySelector('[data-ma="D2"]'));
    bam(m, '[data-ra="xem"][data-ma="D1"]'); assert(m.di.includes('hs:D1'));
  });
  await ca('o tim: go ten, ma, so tien thi loc, an nhom trong, doi chip van giu chu; nut ca nhom khong doi', async () => {
    const m = dung(MAC()); await m.g.scrRaHoSo();
    const go = chu => { const o = m.than().querySelector('#raTim'); o.value = chu; o.dispatchEvent({ type: 'input', target: o }); };
    const hien = () => m.than().querySelectorAll('[data-rathe]').filter(e => e.style.display !== 'none').map(e => e.getAttribute('data-rathe'));
    const nhom = () => m.than().querySelectorAll('[data-ranhom]').filter(e => e.style.display !== 'none').length;
    go('cong ty gia v1'); assert.deepStrictEqual([hien(), nhom()], [['V1'], 1]);
    bam(m, '[data-ratien="chua"]'); assert.deepStrictEqual([m.than().querySelector('#raTim').value, hien()], ['cong ty gia v1', ['V1']]);
    assert(m.tai.getElementById('raCaNhom').textContent.includes('4 hồ sơ'));
    go(''); assert.equal(hien().length, 6);
  });
  await ca('ho so nhieu diem: tren nut chi mot diem, con lai dong san duoi nut, cham mo; cau hoi lai va loi chi vai muc dau', async () => {
    const ly = [1, 2, 3, 4, 5].map(i => ({ muc: 'Can xem', cau: 'Điểm số ' + i })), nhac = ['Lưu ý một', 'Lưu ý hai'];
    const m = dung([hang('V1', 'Can xem', { ly, nhac }), hang('D1', 'Dat', { nhac })]); await m.g.scrRaHoSo();
    const the = m.g.raThe(hang('V1', 'Can xem', { ly, nhac })), nut = the.indexOf('data-ra="duyet"');
    assert(the.indexOf('Điểm số 1') < nut && the.indexOf('Điểm số 2') > nut && the.indexOf('Lưu ý một') > nut && the.includes('Xem đủ 7 điểm'));
    const o = m.than().querySelector('[data-rathem="D1"]'); assert.equal(o.style.display, 'none');
    bam(m, '[data-ra="mo"][data-ma="D1"]'); assert.notEqual(o.style.display, 'none'); assert.equal(m.di.filter(x => /^hs:/.test(x)).length, 0);
    bam(m, '[data-ra="mo"][data-ma="D1"]'); assert.equal(o.style.display, 'none');
    bam(m, '[data-ra="duyet"][data-ma="V1"]'); await cho();
    assert(hop(m).textContent.includes('Điểm số 3') && !hop(m).textContent.includes('Điểm số 4') && hop(m).textContent.includes('và 2 điểm nữa'), hop(m).textContent);
  });
  await ca('rong, loi, khong co ho so nen duyet: co cau chu, khong co nut duyet', async () => {
    let m = dung([]); await m.g.scrRaHoSo();
    assert(m.than().textContent.includes('Không có hồ sơ nào') && !m.tai.getElementById('raCaNhom'));
    m = dung([], { loiDs: 'thiếu quyền' }); await m.g.scrRaHoSo();
    assert(m.than().textContent.includes('thiếu quyền') && m.than().querySelector('[data-ralai]'));
    m = dung([hang('V1', 'Can xem'), hang('D9', 'Dat', { ky_duoc: 0 })]); await m.g.scrRaHoSo();
    assert(!m.tai.getElementById('raCaNhom'));
  });
  await ca('the tren Viec can lam: chi hien khi co ho so cho giam doc (khong tinh phieu tra truoc), dem dung, cham mo man', async () => {
    const m = dung(MAC());
    const b = m.g.frame('v', '<div class="sec">Chờ giám đốc duyệt</div><div data-v="0"></div>');
    const viec = [{ loai: 'ho_so_tt', ma: 'APP-261222-000001', phieu_chi: 0, nhom: 'Chờ giám đốc duyệt' }];
    assert.equal(m.g.raGanThe(b, [Object.assign({}, viec[0], { phieu_chi: 1 })]), null);
    assert.equal(m.g.raGanThe(b, [Object.assign({}, viec[0], { nhom: 'Chờ kế toán duyệt' })]), null);
    const d = m.g.raGanThe(b, viec); assert(d.textContent.includes('đang rà')); await cho();
    assert(d.textContent.includes('đã rà 7 hồ sơ') && d.textContent.includes('4 nên duyệt') && d.textContent.includes('1 chưa nên duyệt'), d.textContent);
    d.onclick({}); await cho(); assert(m.di.includes('scrRaHoSo'));
  });
  await ca('the tren Viec can lam: ra loi van mo duoc man; ket qua giu hai phut', async () => {
    const viec = [{ loai: 'ho_so_tt', ma: 'APP-261222-000001', phieu_chi: 0, nhom: 'Chờ giám đốc duyệt' }];
    let m = dung([], { loiDs: 'lỗi' });
    let d = m.g.raGanThe(m.g.frame('v', '<div class="sec">Chờ giám đốc duyệt</div>'), viec); await cho();
    assert(d.textContent.includes('Xem kết quả và duyệt') && !d.textContent.includes('đang rà'));
    m = dung(MAC());
    m.g.raGanThe(m.g.frame('v', '<div class="sec">Chờ giám đốc duyệt</div>'), viec); await cho();
    m.g.raGanThe(m.g.frame('v', '<div class="sec">Chờ giám đốc duyệt</div>'), viec); await cho();
    assert.equal(m.goi.length, 1);
  });
  console.log('\n  v976 Ra ho so cho duyet: ' + dat + ' ca dat, ' + hong + ' ca hong');
  process.exit(hong ? 1 : 0);
})();
