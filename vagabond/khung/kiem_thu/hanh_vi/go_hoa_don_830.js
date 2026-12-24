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
  layBien(HS, 'hsMau'), layBien(TP, 'PV_MAU'), layHam(TP, 'pvTongDon'), layHam(TP, 'pvDonDienGiai'),
  layHam(TP, 'pvTheTraTruoc'), layHam(TP, 'pvTheLo'), layHam(TP, 'pvChuoiDuyet'), layHam(TP, 'pvGon'),
  layHam(TP, 'pvDuocThemCT'), layHam(TP, 'pvKhoiThemCT'), layHam(TP, 'pvNoiThemCT'),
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
  return { pe, loi: o.loi || 0, goi: [] };
}

function dung(o) {
  o = o || {};
  const tai = dg.taiLieuGia();
  const may = mayChu(o);
  const toast = [];
  let soVe = 0;
  const root = tai.createElement('div'); root.setAttribute('id', 'vgb'); tai.body.appendChild(root);
  const that = {
    document: tai, root, console, Math, JSON, Date, String, Number, Array, Object, RegExp, Promise, Error,
    setTimeout, clearTimeout, sessionStorage: { getItem: () => null, setItem() {} },
    window: { open() {} },
    hasRole: v => (o.vai || ['Accounts User']).indexOf(v) >= 0,
    busy() {}, toast: m => toast.push(String(m)),
    /* Khoi Tra truoc goi khung dinh tep va hop can coc: ngoai pham vi ca, de rong. */
    tdkNap() {}, tdkKhoi: () => '', tdkNoi() {}, tdkDs: () => (o.tep || []), S: { user: o.user || 'kt@gia' }, hsNoiSaoKeCoc() {}, hsChonCanCoc() {},
    frame(title, body, opt) {
      soVe++;
      root.innerHTML = '<div class="vb" id="vgbBody">' + body + '</div>' + (opt && opt.footer ? '<div class="vf">' + opt.footer + '</div>' : '');
      return tai.getElementById('vgbBody');
    },
    go(fn) { return fn(); },
    api: async (duong, ts) => {
      may.goi.push({ duong, ts: JSON.parse(JSON.stringify(ts || {})) });
      await new Promise(r => setImmediate(r));
      if (duong === 'frappe.client.get') return JSON.parse(JSON.stringify(may.pe));
      if (duong === 'frappe.client.get_list') return [];
      if (duong === 'vagabond.duyet_chi.them_chung_tu') return { ok: 1, so_tep: JSON.parse(ts.tep).length };
      if (duong === 'vagabond.duyet_chi.chuoi_duyet') {
        if (o.cdLoi) throw new Error(o.cdLoi);
        return JSON.parse(JSON.stringify(o.cd || { buoc: [] }));
      }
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
  return { g: that, tai, may, toast, soVe: () => soVe };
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

  await ca('phieu cong no thuong, dien giai khong co cau tra truoc: khong hoi tra_truoc_xem; may chu tra khong phai thi van bao Khong co thao tac', async () => {
    for (const o of [{ refsTho: [], remarks: 'Thanh toán công nợ tháng 11 theo đơn mua PO-GIA-9 (X)' },
                     { refsTho: [], remarks: DG, ttXem: { la_tra_truoc: 0 } }]) {
      const m = dung(o);
      await moPhieu(m);
      assert.equal(m.may.goi.filter(x => x.duong === 'vagabond.coc_app.tra_truoc_xem').length, o.ttXem ? 1 : 0, JSON.stringify(o));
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
    const gon = Array.from(m.tai.body.querySelectorAll('details')).filter(e => (e.getAttribute('class') || '').split(' ').indexOf('card') >= 0 && e.getAttribute('id') !== 'pvThemCT');
    assert.equal(gon.length, 2, 'hai phan thu gon (phieu gia khong co tep dinh kem)');
    assert(gon[0].textContent.includes('PI-GIA-9') && gon[1].textContent.includes('Bảng báo giá'), 'hoa don va dien giai nam trong phan thu gon');
    assert(gon[0].getAttribute('open') == null && gon[1].getAttribute('open') == null, 'thu gon mac dinh');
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
    assert(m.tai.querySelector('.vf').querySelector('[data-act="Duyệt chi"]'), 'nut Duyet chi o thanh day');
    assert.equal(chu(m).split('✅').length - 1, 2, 'hai buoc da xong');
  });

  await ca('v837 phieu cong no thuong va phieu may chu bao khong phai tra truoc: giu man cu, khong hoi chuoi duyet', async () => {
    for (const o of [{ coLan: false }, { refsTho: [], remarks: DG2, ttXem: { la_tra_truoc: 0 }, coLan: false }]) {
      const m = dung(o);
      await moPhieu(m);
      assert(chu(m).includes('Số tiền chi'), 'man cu: ' + JSON.stringify(o));
      assert(!chu(m).includes('Chuỗi duyệt'), JSON.stringify(o));
    }
    const m = dung({ coLan: false });
    await moPhieu(m);
    assert.equal(m.may.goi.filter(x => x.duong === 'vagabond.duyet_chi.chuoi_duyet').length, 0);
  });

  await ca('v837 doc chuoi duyet loi: bao bang chu, phan con lai van ve', async () => {
    const m = dung({ refsTho: [], remarks: DG2, ttXem: XEM, coLan: false, cdLoi: 'Mất kết nối' });
    await moPhieu(m);
    assert(chu(m).includes('Mất kết nối'), chu(m));
    assert(m.tai.getElementById('pvNoiHd'), 'van co nut noi hoa don');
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

  await ca('v837 nguoi khong lap phieu, khong vai: khong co khoi them chung tu, van bao Khong co thao tac', async () => {
    const m = dung(Object.assign({}, UYEN, { user: 'nguoi-khac@gia', vai: ['Sales User'] }));
    await moPhieu(m);
    assert(!m.tai.getElementById('pvLuuCT'));
    assert(m.tai.querySelector('.vf').textContent.includes('Không có thao tác cho vai trò của bạn'));
  });

  await ca('v837 ke toan: them chung tu thu gon mot dong, khoi viec con lai van dung dau', async () => {
    const m = dung({ refsTho: UYEN.refsTho, remarks: DG2, coLan: false, cd: CD, ttXem: XEM });
    await moPhieu(m);
    const k = m.tai.getElementById('pvThemCT');
    assert(k && k.tagName === 'DETAILS' && k.getAttribute('open') == null, 'thu gon');
    assert(con(m)[1].textContent.includes('Chi trước, hoá đơn về sau'));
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
