/* v830: nút "Gỡ hoá đơn đã nối" chạy THẬT từ điểm vào màn Duyệt phiếu chi.
 *
 * Codex 4933306668 (PR 796): bản đầu chỉ cắt hai hàm và thay hộp thoại bằng hàm
 * giả, nên màn phiếu không gọi tới khối mới thì ca vẫn xanh. Bản này nạp THẬT:
 *   - scrPayView, pvKhoiGoHd, pvNoiGoHd, pvHoiGoHd, pvLaTraTruoc, payNhan,
 *     PAYFLOW, PAYNHAN (04-tao-phieu.js);
 *   - hopKhung, hoiChon, hoiChu, hoiCo, baoTin, ô tìm (07-hop-thoai.js);
 *   - hsCoQuyenCanCoc, hsMaLanCanCoc (19-ho-so-tt.js), sinhMaLanNhan, errMsg
 *     (03-kho-chung-tu.js), h, money, dmy, getList (00-nen.js).
 * Chỉ thay: api (máy chủ giả giữ trạng thái phiếu), frame (vẽ thân và thanh
 * đáy vào #vgb như bản thật, bỏ phần đầu trang và cuộn), go (chạy lại màn như
 * render của bản thật), busy, toast, hasRole. Ngữ cảnh vm thường: tên chưa
 * nạp thì JavaScript tự ném ReferenceError, không nuốt.
 *
 * Mỗi ca bấm đúng chuỗi của kế toán: mở phiếu, bấm nút, chọn tờ trong hộp,
 * gõ lý do vào ô, bấm Tiếp tục, bấm Gỡ hoá đơn; rồi đọc yêu cầu gửi đi và
 * màn mở lại. Dữ liệu giả.
 *
 *   node vagabond/khung/kiem_thu/hanh_vi/go_hoa_don_830.js
 */
'use strict';
const fs = require('fs'), path = require('path'), vm = require('vm'), assert = require('assert');
const dg = require('./dom_gia.js');

const BEP = path.resolve(__dirname, '../../../public/js/bep');
function doc(t) { return fs.readFileSync(path.join(BEP, t), 'utf8'); }
const TP = process.env.NGUON_TAO_PHIEU ? fs.readFileSync(process.env.NGUON_TAO_PHIEU, 'utf8') : doc('04-tao-phieu.js');
const HOP = doc('07-hop-thoai.js'), NEN = doc('00-nen.js'), KCT = doc('03-kho-chung-tu.js'), HS = doc('19-ho-so-tt.js');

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
  const mo = src[src.indexOf('=', a) + 2];
  const dong = mo === '[' ? '\n];' : '\n};';
  return src.slice(a + 1, src.indexOf(dong, a) + 3);
}

const MA = [
  require('./tim_chung.js'),
  layHam(NEN, 'h'), layHam(NEN, 'money'), layHam(NEN, 'dmy'), layHam(NEN, 'getList'),
  layHam(KCT, 'errMsg'), layHam(KCT, 'sinhMaLanNhan'),
  layHam(HS, 'hsCoQuyenCanCoc'), layHam(HS, 'hsMaLanCanCoc'),
  'var VGB_NGUONG_TIM = 7;', layHam(HOP, 'vgbCanOTim'), layHam(HOP, 'vgbOTim'), layHam(HOP, 'vgbNoiOTim'),
  layHam(HOP, 'hopKhung'), layHam(HOP, 'hoiChon'), layHam(HOP, 'hoiChu'), layHam(HOP, 'hoiCo'), layHam(HOP, 'baoTin'),
  layBien(TP, 'PAYFLOW'), layBien(TP, 'PAYNHAN'), layHam(TP, 'payNhan'), layHam(TP, 'payKhongCo'),
  layHam(TP, 'pvLaTraTruoc'), layHam(TP, 'pvRutGon'), layHam(TP, 'pvKhoiGoHd'), layHam(TP, 'pvNoiGoHd'), layHam(TP, 'pvHoiGoHd'), layHam(TP, 'pvCauGoHd'),
  layHam(TP, 'pvKhoiTraTruoc'), layHam(TP, 'pvNoiTraTruoc'),
  layBien(HS, 'hsMau'), layHam(TP, 'pvTheLo'), layHam(TP, 'pvGon'),
  /* v1187: phieu tra truoc ve bang man Ho so thanh toan. */
  'var hsBuocTin = {}, hsMoDong = {}, pvTh = null;', layHam(HS, 'scrHoSoTTView'), layHam(HS, 'hsHanh'),
  layHam(HS, 'hsDaQuaBuoc'), layHam(HS, 'hsCanhBaoDoiChieu'), layHam(HS, 'hsKhoiChoDoiChieu'), layHam(HS, 'hsKhoiNguonChi'),
  layHam(HS, 'hsTenTk'), layHam(HS, 'hsKhoiHdSau'), layHam(HS, 'hsDongChuaHd'), layHam(HS, 'hsNutGanHd'), layHam(HS, 'hsNgayVn'), layHam(HS, 'hsCauTuGhi'),
  layHam(TP, 'pvNapPhieu'), layHam(TP, 'pvDongDon'), layHam(TP, 'pvDongPO'), layHam(TP, 'pvKhoiViec'), layHam(TP, 'pvNoiPhieu'),
  layHam(TP, 'pvBuocDuoc'), layHam(TP, 'pvNutBuoc'), layHam(TP, 'pvBamBuoc'), layHam(TP, 'pvChonTkNhan'), layHam(TP, 'pvXacNhan'),
  layHam(TP, 'pvKhoiThemCT'), layHam(TP, 'pvNoiThemCT'),
  layHam(TP, 'scrPayView'),
].join('\n;\n');

let dat = 0, hong = 0;
async function ca(ten, f) {
  try { await f(); dat++; console.log('  DAT   ' + ten); }
  catch (e) { hong++; console.log('  HONG  ' + ten + '\n        ' + (e && e.stack || e).toString().split('\n').slice(0, 4).join('\n        ')); }
}
async function cho(n) { for (let i = 0; i < (n || 12); i++) await new Promise(r => setImmediate(r)); }

/* Máy chủ giả: phiếu chi đã ghi sổ, nối bằng app hai tờ; go_duoc đọc đúng
   các dòng còn lại; gỡ xong thì dòng đó mất khỏi phiếu. */
function mayChu(o) {
  const pe = {
    name: 'APP-GIA-1', doctype: 'Payment Entry', docstatus: 1, payment_type: 'Pay', party_type: 'Supplier',
    party: 'NCC-GIA', party_name: 'Nhà cung cấp giả', paid_amount: 3650000, posting_date: '2026-11-05',
    workflow_state: 'Đã duyệt - Đã ghi sổ', mode_of_payment: 'Chuyển khoản', paid_from: 'TK giả', owner: 'kt@gia',
    vgb_lan_can_coc: o.coLan === false ? '' : '{"CC-cu":{}}',
    remarks: o.remarks || '',
    references: o.refsTho || (o.refs || [['PI-GIA-1', 50000], ['PI-GIA-2', 150000]]).map(r => ({ reference_doctype: 'Purchase Invoice', reference_name: r[0], allocated_amount: r[1] })),
  };
  Object.assign(pe, o.pe || {});
  /* Bản đọc của vagabond.phieu_tra_truoc_app.doc_chi_tiet, đúng khoá máy chủ trả (ca bench 1187 đối chiếu khoá thật). */
  const TT = { 'Nháp': 'Nhap', 'Chờ FIN kiểm tra': 'Cho ke toan', 'Chờ giám đốc duyệt': 'Cho giam doc', 'Đã duyệt chi - chờ chuyển tiền': 'Da duyet', 'Đã duyệt - Đã ghi sổ': 'Da thanh toan', 'Bị trả lại': 'Tu choi' };
  const NH = { 'Chờ giám đốc duyệt': 'Chờ giám đốc duyệt chi', 'Đã duyệt - Đã ghi sổ': 'Đã chuyển tiền, đã ghi sổ', 'Đã duyệt chi - chờ chuyển tiền': 'Đã duyệt chi, chờ chuyển tiền' };
  const vai = o.vai || ['Accounts User'], co = ds => ds.some(v => vai.indexOf(v) >= 0) ? 1 : 0;
  const chiTiet = () => {
    if (o.khongPhai) return { khong_phai: 1, ma: pe.name };
    const hd = pe.references.filter(r => r.reference_doctype === 'Purchase Invoice'), fin = co(['Accounts User', 'AP Kiểm soát (FIN)']), gd = co(['AP Giám đốc']);
    const k = { po: [], pnk: [], scan: [], hddt: [], hoa_don: '', so_hd_ncc: '', ngay_hd: '' }, da = pe.docstatus === 1 ? 1 : 0;
    return { ho_so: Object.assign({ la_phieu_chi: 1, ma: pe.name, loai: 'Tra truoc', ngay: pe.posting_date, ncc: pe.party, ten_ncc: pe.party_name, so_ncc: 1,
      trang_thai: TT[pe.workflow_state], nhan: NH[pe.workflow_state] || pe.workflow_state, buoc: pe.workflow_state, da_ghi_so: da, tong_tien: pe.paid_amount, con_lai: pe.paid_amount, da_tam_ung: 0,
      ten_nhan: 'NCC GIA', stk_nhan: '0000111122', ngan_hang_nhan: 'Ngân hàng Mẫu', tk_nhan: 'BA-NCC-1', noi_dung_ck: 'VAGABOND APP-GIA-1 TRA TRUOC', ma_giao_dich: '',
      nguon_chi: { ma: 'BA-1', ten: 'Tiền gửi', ngan_hang: 'MB Bank', so_tk: '0000001111', mac_dinh: 0, doi_duoc: !da && fin }, tep_dinh_kem: [], don_mua: ['PO-GIA-9'], tong_don: 7300000,
      da_can: hd.reduce((a, r) => a + r.allocated_amount, 0), chuoi: (o.cd || { buoc: [] }).buoc, lo: '', co_lan_can: pe.vgb_lan_can_coc ? 1 : 0, dien_giai: pe.remarks, dau: 'DAU-GIA' }, o.hs || {}),
      dong: [Object.assign({}, k, { don_mua: 'PO-GIA-9', noi_dung: 'Đơn mua PO-GIA-9', tong_don: 7300000, so_tien: 0 })].concat(hd.map(r => Object.assign({}, k, { hoa_don: r.reference_name, so_tien: r.allocated_amount }))),
      hd_sau: [], phu_hd_sau: { can: 0, da_noi: 0, du: true }, ho_so_dinh_kem: [], unc: o.unc || [], unc_go_duoc: !da && (fin || gd) ? 1 : 0,
      quyen: { lap: o.lap === undefined ? (co(['Purchase User', 'Accounts User']) || pe.owner === (o.user || 'kt@gia') ? 1 : 0) : o.lap, fin, gd } };
  };
  return { pe, loi: o.loi || 0, goi: [], chiTiet };
}

function dung(o) {
  o = o || {};
  const tai = dg.taiLieuGia();
  const may = mayChu(o);
  const toast = [], hoi = [];
  let soVe = 0;
  const root = tai.createElement('div'); root.setAttribute('id', 'vgb'); tai.body.appendChild(root);
  const that = {
    document: tai, root, console, Math, JSON, Date, String, Number, Array, Object, RegExp, Promise, Error,
    setTimeout, clearTimeout, sessionStorage: { getItem: () => null, setItem() {} },
    window: { open: u => { may.goi.push({ duong: 'cua:' + u, ts: {} }); return { document: { write: h => may.goi.push({ duong: 'to', ts: h }), close() {} } }; } },
    hasRole: v => (o.vai || ['Accounts User']).indexOf(v) >= 0,
    busy() {}, toast: m => toast.push(String(m)),
    /* Khoi Tra truoc goi khung dinh tep va hop can coc: ngoai pham vi ca, de rong. */
    tdkNap() {}, tdkKhoi: () => '', tdkNoi() {}, tdkDs: () => (o.tep || []), S: { user: o.user || 'kt@gia' }, hsNoiSaoKeCoc() {}, hsChonCanCoc() {},
    frame(title, body, opt) {
      soVe++;
      root.innerHTML = '<div class="vb" id="vgbBody">' + body + '</div>' + (opt && opt.footer ? '<div class="vf">' + opt.footer + '</div>' : '');
      return tai.getElementById('vgbBody');
    },
    go(fn) { return fn(); }, vgbManNay: () => () => true, oTep: x => '<i data-tep="' + x.ten + '" ' + (x.go || '') + '>' + x.ten + '</i>',
    promptSheet: async () => (o.nhap === undefined ? '' : o.nhap), confirmSheet: async (t, m) => { hoi.push(m); return true; }, soTien: Number,
    huChonTep: async () => o.tepUnc || null, huUpTep: async f => ({ ma: 'FILE-GIA', ten: f.name, url: '/private/files/' + f.name }),
    scrLoChiXem: m => { may.goi.push({ duong: 'man:lo', ts: m }); }, scrNoiDungCK: (hs, ck) => { may.goi.push({ duong: 'man:ck', ts: ck }); },
    api: async (duong, ts) => {
      may.goi.push({ duong, ts: JSON.parse(JSON.stringify(ts || {})) });
      await new Promise(r => setImmediate(r));
      if (duong === 'frappe.client.get') return JSON.parse(JSON.stringify(may.pe));
      if (duong === 'frappe.client.get_list') return [];
      if (duong === 'vagabond.duyet_chi.them_chung_tu') return { ok: 1, so_tep: JSON.parse(ts.tep).length };
      if (duong === 'vagabond.ho_so_tt.chi_tiet') {
        if (o.ctLoi) throw new Error(o.ctLoi);
        return JSON.parse(JSON.stringify(may.chiTiet()));
      }
      if (duong === 'vagabond.duyet_chi.tinh_hinh') return JSON.parse(JSON.stringify(o.th || {}));
      if (o.dap && o.dap[duong] !== undefined) return JSON.parse(JSON.stringify(o.dap[duong]));
      if (duong === 'vagabond.coc_app.tra_truoc_xem') return JSON.parse(JSON.stringify(o.ttXem || { la_tra_truoc: 0 }));
      if (duong === 'vagabond.coc_app.go_duoc') {
        return { rows: may.pe.references.map(r => Object.assign({ hoa_don: r.reference_name, tien: r.allocated_amount },
          (o.them || {})[r.reference_name] || {})) };
      }
      if (duong === 'vagabond.coc_app.go_hoa_don_da_noi') {
        if (may.loi > 0) { may.loi--; throw new Error('Mất kết nối'); }
        const r = may.pe.references.filter(x => x.reference_name === ts.hoa_don)[0];
        may.pe.references = may.pe.references.filter(x => x !== r);
        return { ok: 1, payment_entry: ts.payment_entry, hoa_don: ts.hoa_don, tien: r ? r.allocated_amount : 0 };
      }
      throw new Error('api chua gia lap: ' + duong);
    },
  };
  that.globalThis = that;
  /* Ngu canh thuong, khong Proxy (Codex 4933683467: Node 20 goi bay get khi
     khai bao ham, nem loi oan). Ten chua nap thi chinh JavaScript nem
     ReferenceError khi goi toi, nen thieu ham van do ca. */
  vm.createContext(that);
  vm.runInContext(MA, that, { filename: 'go_hoa_don_830' });
  return { g: that, tai, may, toast, hoi, soVe: () => soVe };
}

function hop(m) { const ds = m.tai.body.querySelectorAll('.shb'); return ds[ds.length - 1] || null; }
function soHop(m) { return m.tai.body.querySelectorAll('.shb').length; }
function nut(m) { return m.tai.getElementById('pvGoHd'); }
function bam(el, mo) { assert(el, 'khong co phan tu de bam: ' + (mo || '')); el.click(); }
function goiGo(m) { return m.may.goi.filter(x => x.duong === 'vagabond.coc_app.go_hoa_don_da_noi'); }
function chu(m) { return m.tai.getElementById('vgbBody').textContent; }
async function moPhieu(m) { await m.g.scrPayView('APP-GIA-1'); await cho(); }
async function chonTo(m, to) { bam(hop(m).querySelector('[data-hc="' + to + '"]'), 'to ' + to); await cho(); }
async function goLyDo(m, v) { hop(m).querySelector('#hqIn').value = v; bam(hop(m).querySelector('[data-hqok]'), 'Tiep tuc'); await cho(); }
async function dongY(m) { bam(hop(m).querySelector('[data-hkok]'), 'Go hoa don'); await cho(); }

(async () => {
  await ca('mo phieu tu scrPayView: khoi Hoa don da noi co hai to va nut Go, thanh day khong ghi Khong co thao tac', async () => {
    const m = dung();
    await moPhieu(m);
    assert(nut(m), 'nut Go hoa don da noi');
    assert(chu(m).includes('Hoá đơn đã nối') && chu(m).includes('PI-GIA-1') && chu(m).includes('PI-GIA-2'));
    /* Anh Viet 16/12: co nut Go trong than thi thanh day khong ghi "Khong co thao tac". */
    assert(!m.tai.querySelector('.vf'), 'khong con thanh day Khong co thao tac');
    assert.deepStrictEqual(m.may.goi.filter(x => x.duong === 'vagabond.coc_app.go_duoc').map(x => x.ts), [{ payment_entry: 'APP-GIA-1' }]);
  });

  await ca('chuoi day du: chon to, ly do ngan bi chan, ly do dung, xac nhan -> mot yeu cau, man mo lai con mot to', async () => {
    const m = dung();
    await moPhieu(m);
    bam(nut(m)); await cho();
    await chonTo(m, 'PI-GIA-2');
    await goLyDo(m, 'abc');
    assert.equal(hop(m).querySelector('#hqLoi').textContent, 'Ghi rõ lý do, ít nhất 5 ký tự.');
    assert.equal(goiGo(m).length, 0);
    await goLyDo(m, 'nối nhầm, đúng ra phiếu trả trước');
    assert(hop(m).textContent.includes('Gỡ PI-GIA-2 (150.000 đ) khỏi phiếu APP-GIA-1'), hop(m).textContent);
    assert.equal(goiGo(m).length, 0, 'chua gui truoc khi xac nhan');
    await dongY(m);
    const g = goiGo(m);
    assert.equal(g.length, 1);
    assert.equal(g[0].ts.payment_entry, 'APP-GIA-1');
    assert.equal(g[0].ts.hoa_don, 'PI-GIA-2');
    assert.equal(g[0].ts.ly_do, 'nối nhầm, đúng ra phiếu trả trước');
    assert(/^CC-/.test(g[0].ts.ma_lan), g[0].ts.ma_lan);
    assert.equal(soHop(m), 0, 'het hop');
    assert(m.toast.join(' ').includes('Đã gỡ PI-GIA-2'));
    assert(chu(m).includes('PI-GIA-1') && !chu(m).includes('PI-GIA-2'), 'man mo lai con mot to');
    assert(nut(m), 'van con nut cho to con lai');
  });

  await ca('go to cuoi cung: man mo lai khong con khoi, khong con nut', async () => {
    const m = dung({ refs: [['PI-GIA-1', 50000]] });
    await moPhieu(m);
    bam(nut(m)); await cho();
    assert(!hop(m).querySelector('[data-hc]'), 'mot to thi khong hoi chon to');
    await goLyDo(m, 'nối nhầm hoá đơn');
    await dongY(m);
    assert.equal(goiGo(m)[0].ts.hoa_don, 'PI-GIA-1');
    assert(!nut(m) && !chu(m).includes('Hoá đơn đã nối'));
    assert(m.tai.querySelector('.vf').textContent.includes('Không có thao tác'), 'go het to thi thanh day bao lai');
  });

  await ca('cham hai lan lien vao nut: chi mo mot hop, chi mot yeu cau', async () => {
    const m = dung();
    await moPhieu(m);
    const n = nut(m);
    n.click(); n.click(); await cho();
    assert.equal(soHop(m), 1, 'mot hop');
    await chonTo(m, 'PI-GIA-1');
    await goLyDo(m, 'nối nhầm hoá đơn');
    await dongY(m);
    assert.equal(goiGo(m).length, 1);
    assert.equal(soHop(m), 0);
  });

  await ca('bam Thoi o tung hop: khong goi may chu, man giu nguyen', async () => {
    for (const buoc of ['chon', 'lydo', 'xacnhan']) {
      const m = dung();
      await moPhieu(m);
      bam(nut(m)); await cho();
      if (buoc === 'chon') { bam(hop(m).querySelector('[data-hcx]')); await cho(); }
      else {
        await chonTo(m, 'PI-GIA-1');
        if (buoc === 'lydo') { bam(hop(m).querySelector('[data-hqx]')); await cho(); }
        else { await goLyDo(m, 'nối nhầm hoá đơn'); bam(hop(m).querySelector('[data-hkx]')); await cho(); }
      }
      assert.equal(goiGo(m).length, 0, buoc);
      assert.equal(soHop(m), 0, buoc);
      assert(chu(m).includes('PI-GIA-2'), buoc);
      bam(nut(m)); await cho();
      assert.equal(soHop(m), 1, 'bam lai mo duoc hop: ' + buoc);
    }
  });

  await ca('mat phan hoi: bao loi, bam lai cung to cung ly do giu dung ma lan, man mo lai sau khi xong', async () => {
    const m = dung({ loi: 1 });
    await moPhieu(m);
    bam(nut(m)); await cho();
    await chonTo(m, 'PI-GIA-2'); await goLyDo(m, 'nối nhầm hoá đơn'); await dongY(m);
    assert(hop(m) && hop(m).textContent.includes('Mất kết nối'), 'hop bao loi');
    bam(hop(m).querySelector('[data-hbok]')); await cho();
    assert.equal(nut(m).disabled, false);
    bam(nut(m)); await cho();
    await chonTo(m, 'PI-GIA-2'); await goLyDo(m, 'nối nhầm hoá đơn'); await dongY(m);
    const g = goiGo(m);
    assert.equal(g.length, 2);
    assert.equal(g[0].ts.ma_lan, g[1].ts.ma_lan);
    assert(!chu(m).includes('PI-GIA-2'));
  });

  await ca('phieu khong co lan can tren app hoac nguoi khong co vai ke toan: khong goi go_duoc, khong co nut', async () => {
    for (const o of [{ coLan: false }, { vai: ['AP Officer'] }]) {
      const m = dung(o);
      await moPhieu(m);
      assert(!nut(m), JSON.stringify(o));
      assert(m.tai.querySelector('.vf').textContent.includes('Không có thao tác cho vai trò của bạn'), 'khong co viec thi van bao: ' + JSON.stringify(o));
      assert.equal(m.may.goi.filter(x => x.duong === 'vagabond.coc_app.go_duoc').length, 0, JSON.stringify(o));
    }
  });

  await ca('60 to da noi: khoi go dung truoc danh sach tham chieu cua man, mot dong dem so, nut ngay sau, danh sach day du thu vao Xem (luat 17)', async () => {
    const refs = [];
    for (let i = 1; i <= 60; i++) refs.push(['PI-GIA-' + String(i).padStart(3, '0'), 10000]);
    const m = dung({ refs });
    await moPhieu(m);
    const than = m.tai.getElementById('vgbBody');
    const the = nut(m).parentNode;
    /* Codex 4934100205: khoi go dung TRUOC danh sach "Hoa don thanh toan" 60 dong cua man. */
    const tep = than.children.map(e => e.textContent.slice(0, 20));
    const iKhoi = than.children.indexOf(the), iRefs = tep.findIndex(x => x.indexOf('Hoá đơn thanh toán') === 0);
    assert(iRefs > 0 && iKhoi >= 0 && iKhoi < iRefs, 'khoi go truoc danh sach tham chieu: ' + iKhoi + ' / ' + iRefs);
    const con = the.children.map(e => e.tagName + '#' + (e.getAttribute('id') || ''));
    const iNut = con.indexOf('BUTTON#pvGoHd'), iDs = con.indexOf('DETAILS#pvGoDs');
    assert(iNut >= 0 && iDs > iNut, 'nut truoc danh sach: ' + con.join(','));
    assert.equal(the.querySelectorAll('[data-gods]').length, 60);
    const truocNut = the.children.slice(0, iNut).map(e => e.textContent).join(' ');
    assert(truocNut.includes('60 hoá đơn') && truocNut.includes('600.000') && truocNut.includes('và 58 tờ nữa'), truocNut);
    assert(!truocNut.includes('PI-GIA-003'), 'khong in het truoc nut');
    bam(nut(m)); await cho();
    assert(hop(m).querySelector('#hcTim'), 'hop chon 60 to co o tim');
  });

  /* Chi Dung 16/12/2026 (APP-261210-000219): go hoa don tren Desk lam phieu tra
     truoc mat dong don mua, man khong hien khoi Tra truoc va thanh day bao
     "Khong co thao tac". Man phai nhan phieu theo dien giai (may chu kiem lai). */
  const DG = 'Trả trước 3.650.000 đ cho đơn mua PO-GIA-9 (Nhà cung cấp giả), tổng giá trị đơn 7.300.000 đ.';
  const XEM = { la_tra_truoc: 1, payment_entry: 'APP-GIA-1', ncc: 'NCC-GIA', ten_ncc: 'Nhà cung cấp giả', tien: 3650000,
    con_coc: 3650000, don_mua: ['PO-GIA-9'], sao_ke: ['BT-GIA-1'], can_noi_sao_ke: 0, so_unc: 1, da_can: [],
    hoa_don: [{ name: 'PI-GIA-9', bill_no: '123', ngay: '2026-12-12', tong: 3650000, con_no: 3650000, cung_don: 1 }], nhap: [] };
  await ca('phieu tra truoc bi go het hoa don (khong con dong nao, dien giai co don mua): hien khoi Tra truoc va nut Noi hoa don, thanh day khong bao Khong co thao tac', async () => {
    const m = dung({ refsTho: [], remarks: DG, ttXem: XEM });
    await moPhieu(m);
    assert.equal(m.may.goi.filter(x => x.duong === 'vagabond.coc_app.tra_truoc_xem').length, 1, 'goi tra_truoc_xem');
    assert(chu(m).includes('Chi trước, hoá đơn về sau'), chu(m));
    assert(m.tai.getElementById('pvNoiHd'), 'co nut Noi hoa don ve sau');
    assert(!m.tai.querySelector('.vf'), 'thanh day khong bao Khong co thao tac');
  });

  await ca('phieu tra truoc da can het (dong hoa don mang dau don goc) cung hien khoi Tra truoc', async () => {
    const m = dung({ refsTho: [{ reference_doctype: 'Purchase Invoice', reference_name: 'PI-GIA-9', allocated_amount: 3650000,
      advance_voucher_type: 'Purchase Order', advance_voucher_no: 'PO-GIA-9' }], coLan: false,
      ttXem: Object.assign({}, XEM, { con_coc: 0, da_can: [{ hoa_don: 'PI-GIA-9', tien: 3650000 }] }) });
    await moPhieu(m);
    assert(chu(m).includes('Chi trước, hoá đơn về sau'), chu(m));
    assert(!m.tai.querySelector('.vf'), 'thanh day khong bao Khong co thao tac');
  });

  await ca('phieu cong no thuong, dien giai khong co cau tra truoc: khong hoi man chung; may chu tra khong phai thi van bao Khong co thao tac', async () => {
    for (const o of [{ refsTho: [], remarks: 'Thanh toán công nợ tháng 11 theo đơn mua PO-GIA-9 (X)' },
                     { refsTho: [], remarks: DG, khongPhai: 1 }]) {
      const m = dung(o);
      await moPhieu(m);
      assert.equal(m.may.goi.filter(x => x.duong === 'vagabond.ho_so_tt.chi_tiet').length, o.khongPhai ? 1 : 0, JSON.stringify(o));
      assert.equal(m.may.goi.filter(x => x.duong === 'vagabond.coc_app.tra_truoc_xem').length, 0, JSON.stringify(o));
      assert(!chu(m).includes('Chi trước, hoá đơn về sau'), JSON.stringify(o));
      assert(m.tai.querySelector('.vf').textContent.includes('Không có thao tác cho vai trò của bạn'), JSON.stringify(o));
    }
  });

  /* v837 (anh Viet duyet anh 16/12): phieu tra truoc ve theo khuon ho so APP. */
  const CD = { buoc: [
    { ma: 'lap', nhan: 'Lập phiếu', xong: 1, ai: 'Người lập giả', luc: '2026-12-10' },
    { ma: 'fin', nhan: 'Kế toán kiểm tra', xong: 1, ai: 'Kế toán giả', luc: '2026-12-10' },
    { ma: 'gd', nhan: 'Giám đốc duyệt chi', xong: 0, ai: '', luc: '' },
    { ma: 'chi', nhan: 'Chuyển tiền, ghi sổ', xong: 0, ai: '', luc: '' }] };
  const DG2 = DG + ' Khoản này KHÔNG phải chi phí. Chứng từ kèm theo: Bảng báo giá.';
  function con(m) { return m.tai.getElementById('vgbBody').children; }
  await ca('v837 tra truoc da ghi so: the trang thai dau man (so tien, don mua, ty le, da can/con), viec con lai ngay sau, chuoi duyet, phan dai thu gon', async () => {
    const m = dung({ refsTho: [{ reference_doctype: 'Purchase Invoice', reference_name: 'PI-GIA-9', allocated_amount: 1650000,
      advance_voucher_type: 'Purchase Order', advance_voucher_no: 'PO-GIA-9' }], remarks: DG2, coLan: false, cd: CD,
      ttXem: Object.assign({}, XEM, { con_coc: 2000000, da_can: [{ hoa_don: 'PI-GIA-9', tien: 1650000 }] }) });
    await moPhieu(m);
    const c = con(m);
    const the = c[0].textContent;
    for (const x of ['Đã chuyển tiền, đã ghi sổ', 'Trả trước · Nhà cung cấp giả', '3.650.000 đ', 'Đơn mua', 'PO-GIA-9', 'tổng 7.300.000 đ', 'trả trước 50%', 'Đã cấn vào hoá đơn 1.650.000 đ', 'còn 2.000.000 đ'])
      assert(the.includes(x), 'the trang thai thieu "' + x + '": ' + the);
    assert(c[1].textContent.includes('Chi trước, hoá đơn về sau'), 'viec con lai ngay sau the: ' + c[1].textContent);
    assert(m.tai.getElementById('pvNoiHd'), 'nut noi hoa don');
    const chuoi = chu(m);
    assert(chuoi.includes('Chuỗi duyệt') && chuoi.includes('Kế toán giả') && chuoi.includes('Giám đốc duyệt chi'), 'chuoi duyet');
    assert(chuoi.includes('PI-GIA-9') && chuoi.includes('Đơn mua PO-GIA-9'), 'dong don mua va hoa don');
    const dg = Array.from(m.tai.body.querySelectorAll('details')).filter(e => e.textContent.includes('Bảng báo giá'))[0];
    assert(dg && dg.getAttribute('open') == null, 'dien giai thu gon');
    assert(!chuoi.includes('Số tiền chi'), 'khong con bang kv cu');
    assert(!m.tai.querySelector('.vf'), 'khong bao Khong co thao tac');
    assert(m.tai.getElementById('pvPrint'), 'nut ban in');
  });

  await ca('v837 tra truoc cho giam doc duyet: cung khuon, khong hoi tra_truoc_xem, nut Duyet chi o thanh day', async () => {
    const m = dung({ refsTho: [{ reference_doctype: 'Purchase Order', reference_name: 'PO-GIA-9', allocated_amount: 3650000 }], remarks: DG2,
      coLan: false, cd: CD, vai: ['AP Giám đốc'], pe: { docstatus: 0, workflow_state: 'Chờ giám đốc duyệt' } });
    await moPhieu(m);
    assert(con(m)[0].textContent.includes('Chờ giám đốc duyệt chi'), con(m)[0].textContent);
    assert(con(m)[0].textContent.includes('Đơn mua') && con(m)[0].textContent.includes('PO-GIA-9'));
    assert.equal(m.may.goi.filter(x => x.duong === 'vagabond.coc_app.tra_truoc_xem').length, 0);
    assert(m.tai.querySelector('.vf').querySelector('[data-hsv="pv|Duyệt chi"]'), 'nut Duyet chi o thanh day');
    assert.equal(chu(m).split('✅').length - 1, 2, 'hai buoc da xong');
  });

  await ca('v837 phieu cong no thuong va phieu may chu bao khong phai tra truoc: giu man cu, khong hoi chuoi duyet', async () => {
    for (const o of [{ coLan: false }, { refsTho: [], remarks: DG2, khongPhai: 1, coLan: false }]) {
      const m = dung(o);
      await moPhieu(m);
      assert(chu(m).includes('Số tiền chi'), 'man cu: ' + JSON.stringify(o));
      assert(!chu(m).includes('Chuỗi duyệt'), JSON.stringify(o));
    }
  });

  await ca('v1187 doc phieu loi: bao bang chu, khong roi ve man cu', async () => {
    const m = dung({ refsTho: [], remarks: DG2, ttXem: XEM, coLan: false, ctLoi: 'Mất kết nối' });
    await moPhieu(m);
    assert(chu(m).includes('Mất kết nối') && !chu(m).includes('Số tiền chi'), chu(m));
  });

  /* Thu mua Uyen 16/12 (APP-261210-000218): nguoi lap phieu bo sung chung tu, ke toan duyet sau. */
  const UYEN = { refsTho: [{ reference_doctype: 'Purchase Invoice', reference_name: 'PI-GIA-9', allocated_amount: 3650000,
    advance_voucher_type: 'Purchase Order', advance_voucher_no: 'PO-GIA-9' }], remarks: DG2, coLan: false, cd: CD,
    user: 'tm@gia', vai: ['Purchase User'], pe: { owner: 'tm@gia' } };
  await ca('v837 nguoi lap phieu (Thu mua, khong vai ke toan): co khoi Viec cua ban de them chung tu, khong bao Khong co thao tac', async () => {
    const m = dung(UYEN);
    await moPhieu(m);
    assert.equal(m.may.goi.filter(x => x.duong === 'vagabond.coc_app.tra_truoc_xem').length, 0, 'khong vai ke toan thi khong doc tra_truoc_xem');
    assert(chu(m).includes('Việc của bạn') && chu(m).includes('Kế toán nối hoá đơn và duyệt sau'), chu(m));
    assert(m.tai.getElementById('pvLuuCT'), 'nut Luu chung tu');
    assert(!m.tai.querySelector('.vf'), 'khong bao Khong co thao tac');
    assert(!m.tai.getElementById('pvNoiHd') && !m.tai.getElementById('pvGoHd'), 'khong co nut cua ke toan');
  });

  await ca('v837 them chung tu: chua chon tep thi bao, chon roi bam hai lan chi goi mot lan, man mo lai', async () => {
    let m = dung(UYEN);
    await moPhieu(m);
    bam(m.tai.getElementById('pvLuuCT')); await cho();
    assert.equal(m.may.goi.filter(x => x.duong === 'vagabond.duyet_chi.them_chung_tu').length, 0);
    assert(m.tai.body.textContent.includes('Chọn tệp chứng từ trước'), 'bao chua chon tep');
    m = dung(Object.assign({}, UYEN, { tep: ['/private/files/hd-gia.pdf'] }));
    await moPhieu(m);
    const truoc = m.soVe();
    const n = m.tai.getElementById('pvLuuCT');
    n.click(); n.click(); await cho();
    const g = m.may.goi.filter(x => x.duong === 'vagabond.duyet_chi.them_chung_tu');
    assert.equal(g.length, 1, 'bam hai lan chi goi mot lan');
    assert.deepEqual(JSON.parse(g[0].ts.tep), ['/private/files/hd-gia.pdf']);
    assert(m.toast.some(t => t.includes('Đã thêm 1 chứng từ')), m.toast.join('|'));
    assert(m.soVe() > truoc, 'man mo lai');
  });

  await ca('v837 nguoi lap phieu khong co vai Thu mua van them duoc chung tu cua phieu minh', async () => {
    const m = dung(Object.assign({}, UYEN, { vai: ['Sales User'] }));
    await moPhieu(m);
    assert(m.tai.getElementById('pvLuuCT'), 'chu phieu co khoi them chung tu');
  });

  await ca('v837 nguoi khong lap phieu, khong vai: chi xem, khong nut nao ghi du lieu', async () => {
    const m = dung(Object.assign({}, UYEN, { user: 'nguoi-khac@gia', vai: ['Sales User'] }));
    await moPhieu(m);
    assert(!m.tai.getElementById('pvLuuCT'));
    assert.deepEqual(Array.from(m.tai.querySelectorAll('[data-hsv]')).map(e => e.getAttribute('data-hsv')).filter(k => k !== 'xemto'), [], 'chi con nut xem');
  });

  await ca('v837 ke toan: them chung tu thu gon mot dong, khoi viec con lai van dung dau', async () => {
    const m = dung({ refsTho: UYEN.refsTho, remarks: DG2, coLan: false, cd: CD, ttXem: XEM });
    await moPhieu(m);
    const k = m.tai.getElementById('pvThemCT');
    assert(k && k.tagName === 'DETAILS' && k.getAttribute('open') == null, 'thu gon');
    assert(con(m)[1].textContent.includes('Chi trước, hoá đơn về sau'));
  });

  /* v1187 (chị Dung báo lần hai 29/12/2026): phiếu trả trước thao tác được như hồ sơ thanh toán. */
  const PO9 = [{ reference_doctype: 'Purchase Order', reference_name: 'PO-GIA-9', allocated_amount: 3650000 }];
  const CHO_GD = { docstatus: 0, workflow_state: 'Chờ giám đốc duyệt' }, DA_DUYET = { docstatus: 0, workflow_state: 'Đã duyệt chi - chờ chuyển tiền' };
  const GOC = { refsTho: PO9, remarks: DG2, coLan: false, cd: CD, pe: CHO_GD };
  const viec = (m, k) => m.tai.getElementById('vgbBody').querySelector('[data-hsv="' + k + '"]');
  const goi = (m, d) => m.may.goi.filter(x => x.duong === d);

  await ca('v1187 cho giam doc duyet: ke toan co du Dinh uy nhiem chi, Chon tai khoan chi, Chon TK nhan, Tao noi dung; khong Go tay; thu bao chi xem truoc va gui thu', async () => {
    const m = dung(GOC);
    await moPhieu(m);
    for (const k of ['dinhunc', 'chontkchi', 'chontk', 'noidungck', 'xemto', 'xemthu', 'guithuthu']) assert(viec(m, k), 'thieu nut ' + k);
    for (const k of ['suatk', 'guithu', 'xuatbo', 'noihds', 'datra']) assert(!viec(m, k), 'thua nut ' + k);
    const t = chu(m), vt = x => { const i = t.indexOf(x); assert(i >= 0, 'thieu khoi ' + x); return i; };
    const thuTu = ['Chuỗi duyệt', 'Tiền đi từ', 'Chuyển tiền tới', 'đơn mua, hoá đơn trong phiếu', 'Chưa có uỷ nhiệm chi'].map(vt);
    assert.deepEqual(thuTu, thuTu.slice().sort((a, b) => a - b), 'dung thu tu nhu ho so');
    assert(t.includes('0000111122') && t.includes('Ngân hàng Mẫu'), 'hien noi nhan tien');
  });

  await ca('v1300 bam Xem to de nghi: di cung cua voi ho so, in dung to may chu dung, khong mo ban in rieng', async () => {
    const m = dung(Object.assign({}, GOC, { dap: { 'vagabond.ho_so_tt.xem_to_app': { html: '<p>TO GIA</p>' } } }));
    await moPhieu(m);
    assert.equal(viec(m, 'xemto').textContent.includes('Xem tờ đề nghị'), true);
    bam(viec(m, 'xemto')); await cho();
    assert.deepEqual(goi(m, 'vagabond.ho_so_tt.xem_to_app').map(x => x.ts), [{ name: 'APP-GIA-1' }]);
    assert.deepEqual(goi(m, 'to').map(x => x.ts), ['<p>TO GIA</p>']);
    assert.deepEqual(m.may.goi.filter(x => x.duong.startsWith('cua:')).map(x => x.duong), ['cua:']);
  });

  await ca('v1187 bam Dinh uy nhiem chi khi cho giam doc duyet: goi dung cua cua ho so, man mo lai', async () => {
    const m = dung(Object.assign({}, GOC, { tepUnc: { name: 'unc.pdf', size: 1000 }, dap: { 'vagabond.tra_tien_app.dinh_unc': { tep: [] } } }));
    await moPhieu(m);
    const truoc = m.soVe();
    bam(viec(m, 'dinhunc')); await cho(40);
    const g = goi(m, 'vagabond.tra_tien_app.dinh_unc');
    assert.equal(g.length, 1); assert.equal(g[0].ts.name, 'APP-GIA-1');
    assert.equal(JSON.parse(g[0].ts.tep)[0].ma, 'FILE-GIA');
    assert(m.soVe() > truoc, 'man mo lai');
  });

  await ca('v1187 chon tai khoan nhan khi da duyet chi: bao truoc phai ky lai, gui dung cua', async () => {
    const m = dung(Object.assign({}, GOC, { pe: DA_DUYET, dap: { 'vagabond.ho_so_tt.doi_tk_nhan': { ok: 1, ky_lai: 1 },
      'vagabond.phieu_tra_truoc_app.ds_tk_nhan': { tk: [{ ma: 'BA-NCC-1', ten: 'NCC GIA', ngan_hang: 'A', so_tk: '1' }, { ma: 'BA-NCC-2', ten: 'NCC GIA', ngan_hang: 'B', so_tk: '2' }] } } }));
    await moPhieu(m);
    bam(viec(m, 'chontk')); await cho();
    assert(hop(m).textContent.includes('Chờ giám đốc duyệt để ký lại'), hop(m).textContent);
    await chonTo(m, 'BA-NCC-2'); await cho();
    assert.deepEqual(goi(m, 'vagabond.ho_so_tt.doi_tk_nhan').map(x => x.ts), [{ name: 'APP-GIA-1', tk_hoan: 'BA-NCC-2' }]);
    assert(m.toast.join('|').includes('ký lại'), m.toast.join('|'));
  });

  await ca('v1187 phieu dang trong lo: khong cho doi tai khoan nhan, the lo bam mo dung lo', async () => {
    const m = dung(Object.assign({}, GOC, { hs: { lo: 'LC-GIA-1' } }));
    await moPhieu(m);
    assert(!viec(m, 'chontk') && viec(m, 'chontkchi') && viec(m, 'dinhunc'));
    assert(chu(m).includes('bỏ phiếu khỏi lô trước'));
    bam(m.tai.body.querySelector('[data-pvlo]')); await cho();
    assert.deepEqual(goi(m, 'man:lo').map(x => x.ts), ['LC-GIA-1']);
  });

  await ca('v1187 giam doc duyet chi: gui dau cua so tien va noi nhan dang nhin, hop hoi noi ro tai khoan', async () => {
    const m = dung(Object.assign({}, GOC, { vai: ['AP Giám đốc'], lap: 0, dap: { 'vagabond.phieu_tra_truoc_app.duyet': { ok: 1 } } }));
    await moPhieu(m);
    assert(viec(m, 'dinhunc') && !viec(m, 'chontkchi') && !viec(m, 'chontk'), 'giam doc dinh duoc UNC, khong doi tai khoan');
    bam(m.tai.querySelector('.vf').querySelector('[data-hsv="pv|Duyệt chi"]')); await cho(30);
    assert.deepEqual(goi(m, 'vagabond.phieu_tra_truoc_app.duyet').map(x => x.ts), [{ name: 'APP-GIA-1', nut: 'Duyệt chi', dau: 'DAU-GIA', ly_do: '' }]);
    assert(m.hoi.join('|').includes('0000111122'), m.hoi.join('|'));
    assert.equal(goi(m, 'frappe.model.workflow.apply_workflow').length, 0);
  });

  await ca('v1198 giam doc duyet: may ghi so luon thi noi ro da ghi so va thu; thieu dieu kien thi noi ly do, van la da ky', async () => {
    for (const [tu, co, khong] of [
      [{ ok: 1, but_toan: 'APP-GIA-1', thu: { gui: 1 } }, ['máy đã ghi sổ phiếu', 'đã xếp hàng gửi'], ['chờ kế toán']],
      [{ ok: 1, but_toan: 'APP-GIA-1', thu: { gui: 0, vi_sao: 'Chưa có email NCC.' } }, ['máy đã ghi sổ phiếu', 'chưa gửi: Chưa có email NCC.'], ['đã xếp hàng']],
      [{ ok: 0, vi_sao: 'Chưa đính uỷ nhiệm chi.' }, ['Đã duyệt và ký', 'chờ kế toán xác nhận đã chuyển tiền: Chưa đính uỷ nhiệm chi.'], ['đã ghi sổ']]]) {
      const m = dung(Object.assign({}, GOC, { vai: ['AP Giám đốc'], lap: 0, dap: { 'vagabond.phieu_tra_truoc_app.duyet': { ok: 1, tu_ghi_nhan: tu } } }));
      const tin = []; m.g.baoTin = t => { tin.push(t); };
      await moPhieu(m);
      const truoc = m.soVe();
      bam(m.tai.querySelector('.vf').querySelector('[data-hsv="pv|Duyệt chi"]')); await cho(30);
      const t = tin.join('|');
      for (const x of co) assert(t.includes(x), 'thieu "' + x + '" trong ' + t);
      for (const x of khong) assert(!t.includes(x), 'thua "' + x + '" trong ' + t);
      assert(m.soVe() > truoc, 'man mo lai');
    }
  });

  await ca('v1198 phieu da ghi so: co nut Gui thu bao, goi dung cua thu; da gui roi thi khong gui lai', async () => {
    const DA_TRA = { docstatus: 1, workflow_state: 'Đã duyệt - Đã ghi sổ' };
    const m = dung(Object.assign({}, GOC, { pe: DA_TRA, hs: { trang_thai: 'Da thanh toan', da_ghi_so: 1, email_ncc: 'a@ncc.example.com' }, dap: { 'vagabond.ho_so_tt.gui_email_ncc': { ok: 1 } } }));
    m.g.hoiNhap = async () => 'a@ncc.example.com';
    await moPhieu(m);
    assert(viec(m, 'guithu').textContent.includes('Gửi thư báo'));
    bam(viec(m, 'guithu')); await cho(30);
    assert.deepEqual(goi(m, 'vagabond.ho_so_tt.gui_email_ncc').map(x => x.ts), [{ name: 'APP-GIA-1', email: 'a@ncc.example.com', gui_that: 1 }]);
    const m2 = dung(Object.assign({}, GOC, { pe: DA_TRA, hs: { trang_thai: 'Da thanh toan', da_ghi_so: 1, email_da_gui: 1, email_gui_toi: 'a@ncc.example.com' } }));
    await moPhieu(m2);
    assert(chu(m2).includes('Đã ghi nhận yêu cầu gửi tới') && chu(m2).includes('a@ncc.example.com') && viec(m2, 'guithu').textContent.includes('Kiểm thư đã tạo'), chu(m2).slice(-600));
    bam(viec(m2, 'guithu')); await cho(30);
    assert.equal(goi(m2, 'vagabond.ho_so_tt.gui_email_ncc').length, 0);
  });

  await ca('v1187 da duyet chi, da co uy nhiem chi va tien ra: xac nhan mot lan, khong bat dinh lai', async () => {
    const m = dung(Object.assign({}, GOC, { pe: DA_DUYET, vai: ['Accounts User', 'AP Kiểm soát (FIN)'], th: { so_unc: 1, du_tien: 1, da_chi: 3650000, tong_tien: 3650000 },
      dap: { 'vagabond.duyet_chi.xac_nhan_da_chuyen': { ok: 1 } } }));
    m.g.back = () => {};
    await moPhieu(m);
    assert(chu(m).includes('Ngân hàng báo đã chi'));
    bam(m.tai.querySelector('.vf').querySelector('[data-hsv="pv|Xác nhận đã chuyển tiền"]')); await cho(30);
    const g = goi(m, 'vagabond.duyet_chi.xac_nhan_da_chuyen');
    assert.equal(g.length, 1); assert.equal(g[0].ts.name, 'APP-GIA-1'); assert.deepEqual(JSON.parse(g[0].ts.unc), []);
  });

  await ca('#793 hop xac nhan ghi so truoc va sau: hoa don con no, phieu chua phan bo, nhac Du chi', async () => {
    const m = dung({ refs: [['PI-GIA-1', 50000]], them: { 'PI-GIA-1': { xem_truoc: { tien: 50000, hd_truoc: 20000, hd_sau: 70000, pe_truoc: 0, pe_sau: 50000 }, khoa: '' } } });
    await moPhieu(m);
    bam(nut(m)); await cho();
    await goLyDo(m, 'nối nhầm hoá đơn');
    const t = hop(m).textContent;
    assert(t.includes('Hoá đơn còn nợ: 20.000 đ → 70.000 đ'), t);
    assert(t.includes('Phiếu chưa phân bổ: 0 đ → 50.000 đ'), t);
    assert(t.includes('Dự chi công nợ'), t);
  });

  await ca('#793 to nam trong vung so da khoa: khong co nut Go, ghi ly do; khong goi go', async () => {
    const LY = 'Phiếu chi ngày 05/11/2026 nằm trong vùng sổ đã khoá đến 30/11/2026.';
    const m = dung({ refs: [['PI-GIA-1', 50000]], them: { 'PI-GIA-1': { khoa: LY } } });
    await moPhieu(m);
    assert(!nut(m), 'khong co nut Go');
    assert(m.tai.querySelector('[data-gokhoa]').textContent.includes(LY));
    assert.equal(goiGo(m).length, 0);
  });

  await ca('#793 hai to, mot to khoa: con nut, chon to khoa thi bao ly do, khong hoi ly do go', async () => {
    const LY = 'Hoá đơn ngày 01/11/2026 nằm trong vùng sổ đã khoá.';
    const m = dung({ them: { 'PI-GIA-2': { khoa: LY } } });
    await moPhieu(m);
    bam(nut(m)); await cho();
    await chonTo(m, 'PI-GIA-2');
    assert(m.tai.body.textContent.includes(LY), 'bao ly do');
    assert(!m.tai.body.querySelector('#hqIn'), 'khong hoi ly do');
    assert.equal(goiGo(m).length, 0);
  });

  console.log('\n' + dat + ' ca dat, ' + hong + ' ca hong');
  process.exit(hong ? 1 : 0);
})();
