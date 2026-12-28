/* v1133: kết quả rà ngay trong màn từng hồ sơ thanh toán. Nạp NGUYÊN 19-ho-so-tt.js cùng hộp thoại
 * thật trên DOM giả; chỉ thay máy chủ, khung màn và điều hướng. Dữ liệu giả.
 *   node vagabond/khung/kiem_thu/hanh_vi/ra_trong_ho_so_1133.js
 */
'use strict';
const fs = require('fs'), path = require('path'), vm = require('vm'), assert = require('assert');
const dg = require('./dom_gia.js');
const BEP = path.resolve(__dirname, '../../../public/js/bep');
const doc = t => fs.readFileSync(path.join(BEP, t), 'utf8');
const MA = 'APP-261221-000901';

function hang(muc, them) {
  return Object.assign({ ma: MA, ten: 'CÔNG TY GIẢ', loai_nhan: 'Công nợ', tien: 1000000, so_khoan: 1, muc,
    nhan: { Dat: 'Nên duyệt', 'Can xem': 'Cần xem', 'Bi chan': 'Chưa nên duyệt' }[muc], ly: [], nhac: [], tien_ra: 'chua', ky_duoc: 1, dau: 'd' }, them || {});
}
function hoSo(tt, gd) {
  return { ho_so: { ma: MA, loai: 'Hoan ung HD', trang_thai: tt, nhan: 'Chờ giám đốc duyệt', ten_ncc: 'CÔNG TY GIẢ', ngay: '2026-12-21',
    tong_tien: 16000000, con_lai: 16000000, da_tam_ung: 0, so_ncc: 1 }, dong: [], unc: [], ho_so_dinh_kem: [], hd_sau: [], quyen: { lap: 1, fin: 1, gd: gd } };
}
function dung(o) {
  o = Object.assign({ tt: 'Cho giam doc', gd: 1 }, o);
  const tai = dg.taiLieuGia(), goi = [], treo = [], hoi = [], khung = [];
  const g = {
    document: tai, console, Math, JSON, Date, String, Number, Array, Object, RegExp, Promise, Error, isNaN, parseInt, parseFloat, encodeURIComponent, setTimeout, clearTimeout,
    localStorage: { getItem: () => null, setItem() {} }, location: { pathname: '/bep', search: '' }, S: {}, busy() {}, toast() {}, baoTin() {},
    vgbManNay: () => () => true, go: fn => fn(), errMsg: e => e.message, oTep: () => '', rndXemAnh() {},
    h: s => String(s == null ? '' : s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/"/g, '&quot;'),
    money: n => String(Math.round(Number(n || 0))).replace(/\B(?=(\d{3})+$)/g, '.'),
    xacNhan: async c => { hoi.push(c); return o.dongY !== 0; }, hoiNhap: async () => 'lý do',
    frame(tua, than, opt) {
      const cu = tai.getElementById('khung'); if (cu) cu.remove();
      const k = tai.createElement('div'); k.id = 'khung';
      k.innerHTML = '<div id="vgbBody">' + than + '</div><div id="day">' + ((opt && opt.footer) || '') + '</div>';
      tai.body.appendChild(k); khung.push(than);
      return tai.getElementById('vgbBody');
    },
    api(duong, ts) {
      goi.push({ duong, ts: JSON.parse(JSON.stringify(ts || {})) });
      if (duong === 'vagabond.ho_so_tt.chi_tiet') return Promise.resolve(hoSo(o.tt, o.gd));
      if (duong === 'vagabond.ra_app.mot') return new Promise((tra, loi) => treo.push({ tra: r => tra({ row: r }), loi: c => loi(new Error(c)) }));
      return Promise.resolve({});
    },
  };
  g.window = g; g.globalThis = g; g.addEventListener = () => {};
  vm.createContext(g); vm.runInContext(doc('19-ho-so-tt.js'), g, { filename: '19-ho-so-tt.js' });
  return { g, tai, goi, treo, hoi, khung, the: () => tai.getElementById('raMot'), than: () => tai.getElementById('vgbBody'), nut: () => tai.querySelector('[data-hsv="gd"]') };
}
async function cho() { for (let i = 0; i < 30; i++) await new Promise(r => setImmediate(r)); }
const duyet = m => m.goi.filter(x => x.duong === 'vagabond.ho_so_tt.duyet');
async function bamGd(m) { m.nut().onclick({ stopPropagation() {} }); await cho(); }

let dat = 0, hong = 0;
async function ca(ten, f) { try { await f(); dat++; console.log('  DAT   ' + ten); } catch (e) { hong++; console.log('  HONG  ' + ten + '\n   ' + String(e.stack || e).split('\n').slice(0, 5).join('\n   ')); } }

(async () => {
  await ca('giam doc mo ho so cho duyet: hien dang ra, roi muc, trang thai tien va ly do; the nam truoc Chuoi duyet', async () => {
    const m = dung(); await m.g.scrHoSoTTView(MA);
    assert(m.the().textContent.includes('Đang rà hồ sơ') && m.nut(), m.the().textContent);
    m.treo[0].tra(hang('Can xem', { ly: [{ muc: 'Can xem', cau: 'Chổi mẫu: <b>0 đ, chưa so 5 điểm' }], nhac: ['Lưu ý một'] })); await cho();
    const c = m.the().textContent;
    assert(c.includes('Cần xem') && c.includes('Chưa chuyển tiền') && c.includes('0\u00a0đ, chưa so 5 điểm') && c.includes('Xem đủ 2 điểm') && !m.the().innerHTML.includes('<b>0 đ'), c);
    assert(m.khung[1].indexOf('id="raMot"') > 0 && m.khung[1].indexOf('id="raMot"') < m.khung[1].indexOf('Chuỗi duyệt'));
    assert.deepStrictEqual(m.goi.filter(x => x.duong === 'vagabond.ra_app.mot').map(x => x.ts), [{ name: MA }]);
  });
  await ca('nen duyet: noi khong thay diem bat thuong; chua nen duyet van con nut va van duyet duoc, cau hoi lai neu ly do', async () => {
    let m = dung(); await m.g.scrHoSoTTView(MA); m.treo[0].tra(hang('Dat')); await cho();
    assert(m.the().textContent.includes('Nên duyệt') && m.the().textContent.includes('Không thấy điểm bất thường'));
    m = dung(); await m.g.scrHoSoTTView(MA); m.treo[0].tra(hang('Bi chan', { ly: [{ muc: 'Bi chan', cau: 'Tài khoản chưa khai' }] })); await cho();
    await bamGd(m);
    assert(m.hoi[0].includes('Kết quả rà: Chưa nên duyệt.') && m.hoi[0].includes('- Tài khoản chưa khai'), m.hoi[0]);
    assert.deepStrictEqual(duyet(m).map(x => x.ts.buoc), ['gd']);
  });
  await ca('nhieu diem hay mot cau dai: tren khung chi diem dau gon hai dong, con lai dong san, cham mo roi dong', async () => {
    const m = dung(); await m.g.scrHoSoTTView(MA);
    m.treo[0].tra(hang('Can xem', { ly: [1, 2, 3].map(i => ({ muc: 'Can xem', cau: 'Điểm số ' + i })), nhac: ['Lưu ý một'] })); await cho();
    const o = m.the().querySelector('[data-rathem]'), nut = m.the().querySelector('[data-ra="mo"]');
    const tren = m.the().innerHTML.split('data-ra="mo"')[0];
    assert(tren.includes('-webkit-line-clamp:2') && tren.includes('Điểm số 1') && !tren.includes('Điểm số 2'), tren);
    assert(nut.textContent.includes('Xem đủ 4 điểm') && o.textContent.includes('Điểm số 1') && o.textContent.includes('Lưu ý một') && o.style.display === 'none');
    m.than().dispatchEvent({ type: 'click', target: nut }); assert.notEqual(o.style.display, 'none');
    m.than().dispatchEvent({ type: 'click', target: nut }); assert.equal(o.style.display, 'none');
    const dai = m.g.raMotThan(hang('Can xem', { ly: [{ muc: 'Can xem', cau: 'Câu dài '.repeat(30) }] }));
    assert(dai.includes('Xem đủ 1 điểm') && dai.includes('-webkit-line-clamp:2'));
    assert(!m.g.raMotThan(hang('Can xem', { ly: [{ muc: 'Can xem', cau: 'Câu ngắn' }] })).includes('Xem đủ'));
  });
  await ca('ra loi hoac chua xong: khong chan nut, cau hoi lai noi chua ra xong; bam Ra lai goi lai', async () => {
    const m = dung({ dongY: 0 }); await m.g.scrHoSoTTView(MA);
    await bamGd(m); assert(m.hoi[0].includes('chưa rà xong'), m.hoi[0]); assert.equal(duyet(m).length, 0);
    m.treo[0].loi('mất mạng'); await cho();
    assert(m.the().textContent.includes('Chưa rà được') && m.the().textContent.includes('mất mạng') && m.nut());
    m.than().dispatchEvent({ type: 'click', target: m.the().querySelector('[data-ralai]') }); await cho();
    assert.equal(m.treo.length, 2); m.treo[1].tra(hang('Dat')); await cho();
    assert(m.the().textContent.includes('Nên duyệt'));
  });
  await ca('man ve lai: ket qua cu ghi ro dang ra lai va khong vao cau hoi; loi dap muon cua luot truoc khong de luot moi', async () => {
    const m = dung({ dongY: 0 }); await m.g.scrHoSoTTView(MA); m.treo[0].tra(hang('Dat')); await cho();
    await m.g.scrHoSoTTView(MA);
    assert(m.the().textContent.includes('Đang rà lại'));
    await bamGd(m); assert(m.hoi[0].includes('chưa rà xong') && !m.hoi[0].includes('Nên duyệt'), m.hoi[0]);
    await m.g.scrHoSoTTView(MA);
    m.treo[2].tra(hang('Can xem', { ly: [{ muc: 'Can xem', cau: 'Mới' }] })); await cho();
    m.treo[1].tra(hang('Dat')); await cho();
    assert(m.the().textContent.includes('Cần xem') && !m.the().textContent.includes('Nên duyệt'), m.the().textContent);
  });
  await ca('khong phai giam doc, hoac ho so khong cho giam doc: khong co the, khong goi may chu', async () => {
    for (const o of [{ gd: 0 }, { tt: 'Da duyet' }, { tt: 'Cho ke toan' }]) {
      const m = dung(o); await m.g.scrHoSoTTView(MA); await cho();
      assert(!m.the()); assert(!m.goi.some(x => x.duong === 'vagabond.ra_app.mot'));
    }
  });
  await ca('ho so vua duoc duyet o may khac: noi ro khong con cho', async () => {
    const m = dung(); await m.g.scrHoSoTTView(MA); m.treo[0].tra(null); await cho();
    assert(m.the().textContent.includes('không còn chờ giám đốc duyệt'));
  });
  console.log('\n  v1133 Ket qua ra trong tung ho so: ' + dat + ' ca dat, ' + hong + ' ca hong');
  process.exit(hong ? 1 : 0);
})();
