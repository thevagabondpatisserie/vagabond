/* v1149: kết quả rà ngay trên đợt dự chi chờ duyệt. Nạp NGUYÊN 19-ho-so-tt.js và 71-du-chi.js
 * trên DOM giả; chỉ thay máy chủ, khung màn, hộp hỏi. Dữ liệu giả.
 *   node vagabond/khung/kiem_thu/hanh_vi/ra_du_chi_1149.js */
'use strict';
const fs = require('fs'), path = require('path'), vm = require('vm'), assert = require('assert');
const dg = require('./dom_gia.js');
const BEP = path.resolve(__dirname, '../../../public/js/bep');
const doc = t => fs.readFileSync(path.join(BEP, t), 'utf8');
const MA = 'DC-26-12-28';
function dong(ncc, hd, tra, co) {
  return { idx: 1, ncc, ten_ncc: 'NHÀ ' + ncc, nhom: '', hoa_don: hd, so_hd: hd, ngay_hd: '2026-12-01', han: '2026-12-20', con_no: co, dang_giu: 0,
    co_the_tra: co, so_tra: tra, gia_han: co - tra, ghi_chu: '', hen_dot: '', app: '', ket_qua: '' };
}
function dot(o) {
  return Object.assign({ ma: MA, ngay_dot: '2026-12-28', trang_thai: 'Cho giam doc', nhan: 'Chờ giám đốc duyệt', so_du: 9000000, so_du_thieu: [], an_so_du: 0,
    dong: [dong('A', 'PI-1', 3000000, 3000000), dong('B', 'PI-2', 1000000, 1000000), dong('C', 'PI-3', 0, 500000)],
    so_ngay_no: {}, tra_truoc: {}, quyen: { sua: 0, fin: 0, gd: 1 } }, o || {});
}
const KET = { ma: MA, muc: 'Can xem', nhan: 'Cần xem', qua_han: [{ ten: 'NHÀ C', tien: 500000, so: 1 }],
  rows: [{ ncc: 'A', ten: 'NHÀ A', tien: 3000000, so_hd: 1, muc: 'Can xem', nhan: 'Cần xem', ly: [{ muc: 'Can xem', cau: 'Số tiền gấp 3,0 lần <b>mức' }], nhac: ['Chưa nối phiếu nhập'] },
    { ncc: 'B', ten: 'NHÀ B', tien: 1000000, so_hd: 1, muc: 'Dat', nhan: 'Nên duyệt', ly: [], nhac: [] }] };
function dung(d) {
  const tai = dg.taiLieuGia(), goi = [], treo = [], hoi = [];
  const g = {
    document: tai, console, Math, JSON, Date, String, Number, Array, Object, RegExp, Promise, Error, isNaN, parseInt, parseFloat, encodeURIComponent, setTimeout, clearTimeout,
    localStorage: { getItem: () => null, setItem() {} }, location: { pathname: '/bep', search: '' }, S: {}, busy() {}, toast() {}, baoTin() {},
    vgbManNay: () => () => true, go: fn => fn(), errMsg: e => e.message, today: () => '2026-12-28', dmy: s => String(s || '').slice(0, 10).split('-').reverse().join('/'),
    vgbChuan: s => String(s).toLowerCase(), vgbKhop: (a, q) => a.toLowerCase().includes(q), vgbOTim: () => '', locGon: ds => ds.map(x => x.html).join(''),
    h: s => String(s == null ? '' : s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/"/g, '&quot;'),
    money: n => String(Math.round(Number(n || 0))).replace(/\B(?=(\d{3})+$)/g, '.'),
    confirmSheet: async (t, c) => { hoi.push(c); return false; },
    frame(tua, than, opt) {
      const cu = tai.getElementById('khung'); if (cu) cu.remove();
      const k = tai.createElement('div'); k.id = 'khung';
      k.innerHTML = '<div id="vgbBody">' + than + '</div><div id="day">' + ((opt && opt.footer) || '') + '</div>';
      tai.body.appendChild(k); return tai.getElementById('vgbBody');
    },
    api(duong, ts) {
      goi.push({ duong, ts });
      if (duong === 'vagabond.du_chi.chi_tiet') return Promise.resolve(JSON.parse(JSON.stringify(d)));
      if (duong === 'vagabond.ra_du_chi.dot') return new Promise((tra, loi) => treo.push({ tra: k => tra({ ket: k }), loi: c => loi(new Error(c)) }));
      return Promise.resolve({});
    },
  };
  g.window = g; g.globalThis = g; g.addEventListener = () => {};
  vm.createContext(g);
  require('./quyen_o_that.cjs')(g);
  require('./loc_gon_that.js')(g);
  ['19-ho-so-tt.js', '71-du-chi.js'].forEach(t => vm.runInContext(doc(t), g, { filename: t }));
  vm.runInContext('DCN.ma = "' + MA + '"', g);
  return { g, tai, goi, treo, hoi, the: () => tai.getElementById('dcnRa'), than: () => tai.getElementById('vgbBody'),
    bam: async o => { tai.getElementById('vgbBody').dispatchEvent({ type: 'click', target: o }); await cho(); }, soRa: () => goi.filter(x => x.duong === 'vagabond.ra_du_chi.dot').length };
}
async function cho() { for (let i = 0; i < 30; i++) await new Promise(r => setImmediate(r)); }
let dat = 0, hong = 0;
async function ca(ten, f) { try { await f(); dat++; console.log('  DAT   ' + ten); } catch (e) { hong++; console.log('  HONG  ' + ten + '\n   ' + String(e.stack || e).split('\n').slice(0, 6).join('\n   ')); } }

(async () => {
  await ca('giam doc mo dot: dang ra, roi so nha can xem, ly do, nhom con lai, nha qua han; loc san da chon tra', async () => {
    const m = dung(dot()); await m.g.scrDuChiXem();
    assert(m.the().textContent.includes('Đang rà đợt')); assert(m.tai.getElementById('dcnGd'));
    m.treo[0].tra(KET); await cho();
    const c = m.the().textContent;
    assert(c.includes('Cần xem 1 nhà cung cấp') && c.includes('Số tiền gấp 3,0 lần') && c.includes('Xem đủ 2 điểm'), c);
    assert(c.includes('1 nhà cung cấp còn lại, 1.000.000\u00a0đ') && c.includes('1 nhà cung cấp quá hạn chưa chọn trả, 500.000'), c);
    assert(!m.the().innerHTML.includes('<b>mức'));
    const an = Array.from(m.than().querySelectorAll('[data-dcnnhom]')).map(x => x.style.display === 'none');
    assert.deepStrictEqual(an, [false, false, true]);
  });
  await ca('cham loc hay mo nha cung cap: ve lai tu ket qua dang co, khong ra lai; mo du diem duoc', async () => {
    const m = dung(dot()); await m.g.scrDuChiXem(); m.treo[0].tra(KET); await cho();
    await m.bam(m.than().querySelector('[data-dcnloc=""]'));
    assert.equal(m.soRa(), 1); assert(m.the().textContent.includes('Cần xem 1 nhà cung cấp'));
    assert.equal(m.than().querySelectorAll('[data-dcnnhom]')[2].style.display, '');
    const o = m.the().querySelector('[data-rathem]'); assert.equal(o.style.display, 'none');
    await m.bam(m.the().querySelector('[data-ra="mo"]')); assert.notEqual(m.the().querySelector('[data-rathem]').style.display, 'none');
  });
  await ca('cau hoi lai: chua ra xong thi noi ro; ra xong thi neu nha can xem', async () => {
    const m = dung(dot()); await m.g.scrDuChiXem();
    await m.g.dcnDuyet('gd'); assert(m.hoi[0].includes('chưa rà xong'), m.hoi[0]);
    m.treo[0].tra(KET); await cho();
    await m.g.dcnDuyet('gd'); assert(m.hoi[1].includes('cần xem 1 nhà cung cấp') && m.hoi[1].includes('- NHÀ A: 3.000.000 đ') && !m.hoi[1].includes('NHÀ B'), m.hoi[1]);
  });
  await ca('nhieu nha can xem (Codex #1149): chi hien 3 nha dau, con lai dong san, cham mo, mo tiep diem cua mot nha ben trong', async () => {
    const m = dung(dot()); await m.g.scrDuChiXem();
    m.treo[0].tra(Object.assign({}, KET, { rows: Array.from({ length: 12 }, (_, i) => Object.assign({}, KET.rows[0], { ncc: 'X' + i, ten: 'NHÀ X' + i })) })); await cho();
    const con = m.the().querySelector('[data-rathem="con"]');
    assert.equal(m.the().querySelectorAll('[data-dcnrancc]').length - con.querySelectorAll('[data-dcnrancc]').length, 3);
    assert.equal(con.querySelectorAll('[data-dcnrancc]').length, 9); assert.equal(con.style.display, 'none');
    assert(m.the().textContent.includes('Xem 9 nhà cần xem còn lại, 27.000.000'));
    await m.bam(con.parentNode.querySelector('[data-ra="mo"]')); assert.notEqual(con.style.display, 'none');
    const trong = con.querySelector('[data-ra="mo"]'); await m.bam(trong);
    assert.notEqual(trong.parentNode.querySelector('[data-rathem]').style.display, 'none'); assert.notEqual(con.style.display, 'none');
  });
  await ca('ra loi: khong chan nut, bam Ra lai goi lai; loi dap muon cua luot cu khong de', async () => {
    const m = dung(dot()); await m.g.scrDuChiXem(); m.treo[0].loi('mất mạng'); await cho();
    assert(m.the().textContent.includes('Chưa rà được') && m.tai.getElementById('dcnGd'));
    await m.bam(m.the().querySelector('[data-dcnralai]')); assert.equal(m.soRa(), 2);
    m.g.dcnRaTai(MA); m.treo[2].tra(KET); await cho(); m.treo[1].tra(Object.assign({}, KET, { rows: [], muc: 'Dat', nhan: 'Nên duyệt' })); await cho();
    assert(m.the().textContent.includes('Cần xem 1 nhà'), m.the().textContent);
  });
  await ca('dot nhap, dot da chot, nguoi khong duyet: khong the ra, khong goi may chu, khong loc san', async () => {
    for (const o of [{ trang_thai: 'Nhap' }, { trang_thai: 'Da chot' }, { quyen: { sua: 1, fin: 0, gd: 0 } }]) {
      const m = dung(dot(o)); await m.g.scrDuChiXem();
      assert(!m.the()); assert.equal(m.soRa(), 0); assert.equal(m.g.DCN.loc, '');
    }
    const m = dung(dot({ trang_thai: 'Cho ke toan', quyen: { sua: 0, fin: 1, gd: 0 } })); await m.g.scrDuChiXem(); assert(m.the());
  });
  await ca('so du: thieu tai khoan thi neu ten, khong bao Thieu oan; khong doc duoc thi khong so', async () => {
    let m = dung(dot({ so_du: 9000000, so_du_thieu: ['NH GIẢ 2'] })); await m.g.scrDuChiXem();
    let c = m.than().textContent; assert(c.includes('Còn dư 5.000.000 đ') && c.includes('Chưa gồm NH GIẢ 2') && !c.includes('Thiếu'), c);
    m = dung(dot({ so_du: null })); await m.g.scrDuChiXem();
    c = m.than().textContent; assert(c.includes('Chưa đọc được') && !c.includes('Còn dư') && !c.includes('Thiếu'), c);
  });
  console.log(dat + ' dat, ' + hong + ' hong'); process.exit(hong ? 1 : 0);
})();
