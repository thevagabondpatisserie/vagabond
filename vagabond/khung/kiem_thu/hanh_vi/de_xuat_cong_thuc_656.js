/* v656 Phiếu đề xuất công thức (anh Việt 13/11/2026, chọn hướng A cho cả 3
   câu): chạy THẬT khung app (01) và màn phiếu (72) trong node, máy chủ giả.
   Chốt:
     1. Bếp lập phiếu mới: tên bánh, size 16 và 20, thành phần mới gõ tên thì
        máy báo mã gần giống, bấm dùng mã có sẵn; (v880: chip Vào đâu chỉ còn ở phần Kế toán); gram size 16
        rồi Gợi ý size còn trống ra size 20 theo diện tích khuôn (100 g thành
        156 g), dòng thành phẩm giữ nguyên.
     2. Lưu nháp gửi đúng dữ liệu; máy chủ trả giá vốn và dòng thiếu giá, màn
        hiện chữ đỏ Thiếu giá. Gửi Kế toán gọi lưu rồi gửi.
     3. Khải mở phiếu Chờ Kế toán: chọn mã thành phẩm từng size, Tạo mã và công
        thức gửi đúng mã từng size; thiếu mã size nào thì màn ghi đỏ.
     4. Đề xuất điều chỉnh: lấy dòng từ công thức đang dùng, sửa số lượng, Lưu
        ra bảng trước và sau kèm giá vốn; Khải bấm Duyệt và ghi sổ.
     5. Chuẩn chạm: mọi nút, ô, chip mới cao từ 44 điểm, chữ từ 13 điểm.
     6. Rời màn khi máy chủ chưa trả mã gần giống: không vẽ đè màn mới.
     7. Codex #563: danh sách có tìm và trang; Khải sửa rồi Tạo, Duyệt thì lưu
        trước; Gửi Kế toán hỏng thì bấm lại vẫn là phiếu đã lưu. */
'use strict';
const fs = require('fs'), path = require('path'), vm = require('vm'), assert = require('assert');
const dom = require('./dom_gia.js');
const BEP = path.resolve(__dirname, '../../../public/js/bep');
const doc = n => fs.readFileSync(path.join(BEP, n), 'utf8');
const KHUNG = doc('01-khung-app.js'), DX = doc('72-de-xuat-cong-thuc.js');
function layHam(src, ten) {
  const dau = src.indexOf('function ' + ten + '(');
  if (dau < 0) throw new Error('Không thấy hàm ' + ten);
  let i = src.indexOf('{', dau), sau = 0;
  for (let j = i; j < src.length; j++) {
    if (src[j] === '{') sau++;
    else if (src[j] === '}') { sau--; if (!sau) return src.slice(dau, j + 1); }
  }
  throw new Error('Hàm ' + ten + ' không đóng ngoặc');
}
/* Thanh công cụ danh sách dùng chung, nạp THẬT từ 15, 09, 13. */
const K15 = doc('15-khuon-danh-sach.js');
const CONG_CU = [K15.match(/^var DS_KY = [\s\S]*?\]\];$/m)[0], layHam(K15, 'dsccHang'), layHam(K15, 'dsCongCu'), layHam(K15, 'dsCongCuNoi'),
  layHam(doc('09-tinh-tien-quay.js'), 'posChipNut'), layHam(doc('13-khuyen-mai.js'), 'kmHangChip')].join('\n');

async function nghi() { for (let i = 0; i < 12; i++) await Promise.resolve(); await new Promise(r => setImmediate(r)); }
const sao = x => JSON.parse(JSON.stringify(x));

function appMoi(may, vai) {
  const tl = dom.taiLieuGia();
  tl.addEventListener = () => {};
  tl.createEvent = () => ({ initEvent(t) { this.type = t; } });
  const vgb = tl.createElement('div'); vgb.id = 'vgb'; tl.body.appendChild(vgb);
  let hen = [], soHen = 0, bayGio = 1790000000000;
  const goi = [];
  const g = { console, JSON, Math, Number, String, Object, Array, Promise, Error, RegExp, parseFloat, parseInt, isNaN, isFinite, Date,
    document: tl, frappe: { session: { user: 'han@vagabond.vn' } },
    location: { href: 'https://app.x/bep', pathname: '/bep', hostname: 'app.x', search: '', hash: '', replace() {} },
    history: { pushState() {}, replaceState() {}, back() {} }, requestAnimationFrame: f => f(),
    setTimeout: (f, ms) => { soHen++; hen.push({ id: soHen, f, luc: bayGio + (ms || 0) }); return soHen; },
    clearTimeout: id => { hen = hen.filter(x => x.id !== id); }, addEventListener() {} };
  g.window = g; g.localStorage = { getItem: () => null, setItem() {}, removeItem() {}, key: () => null, length: 0 };
  vm.createContext(g); require('./quyen_o_that.cjs')(g); require('./loc_gon_that.js')(g);
  g.__api = async (m, a) => { goi.push({ m, a: sao(a || {}) }); const f = may[m.split('.').pop()]; return f ? sao(await f(a)) : {}; };
  g.__chonMa = [];
  vm.runInContext([
    'var root = document.getElementById("vgb");',
    'function h(s) { return String(s == null ? "" : s).replace(/&/g,"&amp;").replace(/</g,"&lt;").replace(/"/g,"&quot;"); }',
    'var __tin = []; function toast(s) { __tin.push(String(s)); } function busy() {}',
    'function dSkin() {} function money(x) { return String(Math.round(Number(x) || 0)); } function num(x) { return String(x); }',
    'function errMsg(e) { return String((e && e.message) || e); }',
    'function confirmSheet() { return Promise.resolve(true); } function promptSheet() { return Promise.resolve("16 hay 18?"); }',
    'function sheet(t, ds, c, f) { f(ds[0]); }',
    'function leavesUnder(r) { return r; }',
    'function mfgPickItem(t, g, cb) { cb(__chonMa.shift()); }',
    'function api(m, a) { return __api(m, a); }',
    'var __vai = ' + JSON.stringify(vai) + ';',
    'function ctGhiSoDuoc() { return __vai.indexOf("ghi") >= 0; }',
    'function scrCongThucXem() {} async function scrHome() { frame(APPNAME, "<div></div>"); }',
  ].join('\n'), g);
  vm.runInContext(KHUNG, g);
  vm.runInContext(CONG_CU, g);
  vm.runInContext(DX, g);
  const than = () => tl.getElementById('vgbBody');
  const a = {
    g, tl, goi, than,
    html() { return than().innerHTML + ((tl.querySelector('.vf') || {}).innerHTML || ''); },
    async tua(ms) { bayGio += ms; for (let v = 0; v < 20; v++) { const toi = hen.filter(x => x.luc <= bayGio); if (!toi.length) break; hen = hen.filter(x => x.luc > bayGio); toi.forEach(x => x.f()); await nghi(); } },
    async bam(sel) { const el = tl.querySelector(sel); assert(el, 'thiếu chỗ bấm ' + sel); await than().onclick({ target: el }); await nghi(); await nghi(); },
    async nut(id) { const el = tl.getElementById(id); assert(el, 'thiếu nút ' + id); assert(el.onclick, 'nút ' + id + ' chưa nối'); await el.onclick(); await nghi(); await nghi(); await nghi(); },
    async go(sel, v) { const el = tl.querySelector(sel); assert(el, 'thiếu ô ' + sel); el.value = v; await than().oninput({ target: el }); await nghi(); },
    async mo(fn) { await g.reset(g.scrHome); await nghi(); await fn(); await nghi(); await nghi(); await nghi(); },
  };
  return a;
}

function chuanCham(a, chon, ten) {
  const nho = (a.html().match(/font-size:\s*(\d+(?:\.\d+)?)px/g) || []).map(x => parseFloat(x.replace(/[^\d.]/g, ''))).filter(x => x < 13);
  assert.deepEqual(nho, [], ten + ': không có chữ nhỏ hơn 13 điểm');
  chon.forEach(sel => {
    const ds = a.tl.querySelectorAll(sel);
    assert(ds.length, ten + ': có ' + sel);
    ds.forEach(el => {
      const m = (el.getAttribute('style') || '').match(/(?:^|;|\s)(?:min-)?height:\s*(\d+)px/);
      assert(m && +m[1] >= 44, ten + ': ' + sel + ' cao ít nhất 44 điểm');
    });
  });
}

const PHIEU = (tt, dl, them) => Object.assign({ name: 'DXCT-26-11-0001', loai: 'Mới', ten_banh: 'Bánh Pinkpom bưởi', trang_thai: tt, du_lieu: dl,
  bom_goc: '', ly_do: '', ghi_chu_khai: '', nguoi_de_xuat: 'han@vagabond.vn', ten_nguoi_de_xuat: 'Hân', ket_qua: {},
  gia: { '16': { von: 152000, ban: 0, ty_le: 0, ma_tp: '', ten_tp: '' }, '20': { von: 0, ban: 0, ty_le: 0, ma_tp: '', ten_tp: '' } },
  thieu_gia: ['Bột bưởi'], quyen: { sua: 1, duyet: 0 } }, them || {});

(async () => {
  {
    /* 1 và 2. Bếp lập phiếu mới. */
    let daLuu = null;
    const may = {
      danh_sach: a => ({ ds: a.tim ? [] : [{ name: 'DXCT-26-11-0009', loai: 'Mới', ten_banh: 'Bánh cũ', trang_thai: 'Nháp', ten_nguoi_de_xuat: 'Hân', modified: '2026-11-13 09:00' }],
        dem: { tat_ca: 120, 'Nháp': 70, 'Đã ghi sổ': 50 }, con_nua: a.trang ? 0 : 1 }),
      goi_y_ma: () => [{ ma: 'BTPB-0012', ten: 'Mousse bưởi hồng', dvt: 'Gram', diem: 3 }],
      luu: a => { daLuu = JSON.parse(a.du_lieu); return PHIEU('Nháp', daLuu); },
      gui: () => PHIEU('Chờ Kế toán', daLuu, { quyen: { sua: 0, duyet: 0 } }),
      /* Máy chủ giả trả đúng số goi_y_cac_size tính (ca Python chốt phép tính). */
      goi_y_size_dong: a => { const d = JSON.parse(a.dong), g = Object.assign({}, d.gram);
        g['20'] = d.dich === 'thanh_pham' ? g['16'] : Math.round(g['16'] * 400 / 256); return { goc: '16', gram: g }; },
    };
    const a = appMoi(may, ['soan']);
    await a.mo(() => a.g.go(a.g.scrDxDs));
    chuanCham(a, ['#dxDsTim', '[data-dxmo]', '#dxTruoc', '#dxSau'], 'danh sách');
    assert(a.html().indexOf('Nháp <b>70</b>') >= 0, 'chip trạng thái có đếm');
    /* Codex #563: hơn 50 phiếu thì có Trang sau; tìm theo mã hay tên lọc ở máy chủ. */
    await a.nut('dxSau');
    assert.deepEqual(a.goi.filter(x => x.m.endsWith('danh_sach')).map(x => x.a.trang), [0, 1], 'Trang sau hỏi trang 1');
    const oTim = a.tl.getElementById('dxDsTim'); oTim.value = 'DXCT-26-10-0001';
    oTim.dispatchEvent(dom.suKien('change', {}, oTim)); await nghi(); await nghi();
    const cuoi = a.goi.filter(x => x.m.endsWith('danh_sach')).pop().a;
    assert.deepEqual([cuoi.tim, cuoi.trang], ['DXCT-26-10-0001', 0], 'tìm gửi máy chủ, về trang đầu');
    assert(a.html().indexOf('Không có phiếu khớp bộ lọc') >= 0, 'không thấy thì nói cách mở rộng');
    a.g.dxMoi(); await nghi(); await nghi();
    await a.go('#dxTen', 'Bánh Pinkpom bưởi');
    await a.bam('[data-dxsize="16"]'); await a.bam('[data-dxsize="20"]');
    await a.nut('dxThemMoi'); await a.nut('dxThemMoi');
    const o = Array.from(a.tl.querySelectorAll('[data-dxten]'));
    const id1 = o[0].getAttribute('data-dxten'), id2 = o[1].getAttribute('data-dxten');
    await a.go('[data-dxten="' + id1 + '"]', 'mousse buoi');
    await a.tua(300);
    assert.equal(a.goi.filter(x => x.m.endsWith('goi_y_ma')).length, 0, 'chưa gọi tìm khi đang gõ dở (chờ ngừng gõ)');
    await a.tua(500);
    assert.deepEqual(a.goi.filter(x => x.m.endsWith('goi_y_ma')).map(x => x.a.ten), ['mousse buoi'], 'gõ xong mới tìm mã gần giống một lần');
    assert(a.html().indexOf('Đã có mã gần giống') >= 0 && a.html().indexOf('Mousse bưởi hồng') >= 0, 'báo mã gần giống');
    chuanCham(a, ['[data-dxdung]', '[data-dxboqua]', '[data-dxsize]', '[data-dxg]', '[data-dxbo]', '[data-dxme]', '[data-dxcco]', '[data-dxcmoi]', '#dxTen', '#dxLuu', '#dxGui', '#dxThemCo', '#dxThemMoi', '#dxSizeKhac'], 'phiếu mới');
    await a.bam('[data-dxdung="' + id1 + '|BTPB-0012"]');
    assert(a.html().indexOf('BTPB-0012 · mã có sẵn') >= 0, 'bấm dùng mã có sẵn');
    /* v880 (Khải 16/12: Bếp khai, Kế toán duyệt): Bếp không chọn cấp, chip Vào đâu chỉ Kế toán thấy. */
    assert(!a.tl.querySelector('[data-dxdich]'), 'Bếp không thấy chip Vào đâu');
    /* 21/12 (anh Việt chọn): Bếp chỉ ghi gram một size; size tròn còn lại máy tính lúc lưu (dien_size_may). */
    assert(a.tl.querySelector('[data-dxg="' + id1 + '|16"]') && !a.tl.querySelector('[data-dxg="' + id1 + '|20"]'), 'Bếp chỉ thấy ô size 16');
    assert(!a.tl.querySelector('[data-dxgy]'), 'Bếp không còn nút Gợi ý các size còn trống');
    assert(a.html().indexOf('Chỉ cần ghi một size. Size 20 máy tính theo diện tích khuôn') >= 0, 'nói rõ size 20 máy tính');
    await a.go('[data-dxg="' + id1 + '|16"]', '100');
    await a.go('[data-dxten="' + id2 + '"]', 'Hoa trang trí');
    await a.tua(800);
    await a.go('[data-dxg="' + id2 + '|16"]', '3');
    await a.nut('dxLuu');
    const l = a.goi.filter(x => x.m.endsWith('.luu'));
    assert.equal(l.length, 1, 'Lưu nháp gọi máy chủ một lần');
    assert.equal(l[0].a.ten_banh, 'Bánh Pinkpom bưởi');
    assert.deepEqual(daLuu.sizes, ['16', '20']);
    assert.deepEqual(daLuu.dong.map(x => [x.ma || '', x.ten, x.dich, x.gram['16'], x.gram['20']]),
      [['BTPB-0012', 'Mousse bưởi hồng', '', 100, undefined], ['', 'Hoa trang trí', '', 3, undefined]], 'gửi đúng dòng, chưa xếp cấp, gram một size');
    assert(a.html().indexOf('⚠️ Thiếu giá 1 nguyên liệu: Bột bưởi.') >= 0, 'thiếu giá hiện chữ đỏ');
    assert(a.html().indexOf('152000 đ') >= 0, 'hiện giá vốn dự kiến máy chủ tính');
    await a.nut('dxGui');
    assert.deepEqual(a.goi.slice(-2).map(x => x.m.split('.').pop()), ['luu', 'gui'], 'Gửi Kế toán lưu trước rồi gửi');
    assert(a.html().indexOf('Chờ Kế toán') >= 0 && !a.tl.getElementById('dxGui'), 'gửi xong thành Chờ Kế toán, hết nút sửa');
  }
  {
    /* 3. Khải lên mã. */
    const dl = { sizes: ['16', '20'], dong: [{ id: 'd1', ten: 'Mousse bưởi', dvt: 'Gram', dich: 'cap1', gram: { '16': 100, '20': 156 }, con: { me: 500, dong: [] } }] };
    let khaiLuu = null;
    const may = { chi_tiet: () => PHIEU('Chờ Kế toán', dl, { quyen: { sua: 1, duyet: 1 } }),
      luu: a => { khaiLuu = JSON.parse(a.du_lieu); return PHIEU('Chờ Kế toán', khaiLuu, { quyen: { sua: 1, duyet: 1 } }); },
      get_value: () => ({ item_name: 'Bánh Pinkpom size 16' }),
      tao_nhap: a => PHIEU('Đã tạo nháp', dl, { quyen: { sua: 0, duyet: 1 }, ket_qua: { bom: [{ bom: 'BOM-BTPB-0099-001', ma: 'BTPB-0099', bac: 0 }] } }) };
    const a = appMoi(may, ['ghi']);
    await a.mo(() => a.g.dxMo('DXCT-26-11-0001'));
    assert((a.html().match(/chưa chọn mã thành phẩm/g) || []).length === 2, 'hai size chưa có mã thì ghi đỏ cả hai');
    chuanCham(a, ['[data-dxtp]', '#dxTra', '#dxTao', '[data-dxdich]', '[data-dxgy]'], 'phần Khải');
    assert(a.tl.querySelector('[data-dxg="d1|20"]'), 'Kế toán thấy đủ ô từng size');
    /* v880: Kế toán xếp cấp lúc lên mã. */
    await a.bam('[data-dxdich="d1|cap2"]');
    assert(a.tl.querySelector('[data-dxdich="d1|cap2"]').className.indexOf('on') >= 0, 'Kế toán chọn cấp được');
    await a.bam('[data-dxdich="d1|cap1"]');
    a.g.__chonMa.push('TP-PINK-16'); await a.bam('[data-dxtp="16"]');
    a.g.__chonMa.push('TP-PINK-20'); await a.bam('[data-dxtp="20"]');
    assert((a.html().match(/chưa chọn mã thành phẩm/g) || []).length === 0, 'chọn đủ mã');
    /* Codex #563: Khải sửa gram rồi bấm Tạo ngay: phần sửa phải lưu TRƯỚC. */
    await a.go('[data-dxg="d1|20"]', '150');
    await a.nut('dxTao');
    assert.deepEqual(a.goi.slice(-2).map(x => x.m.split('.').pop()), ['luu', 'tao_nhap'], 'lưu phần Khải sửa rồi mới tạo');
    assert.equal(khaiLuu.dong[0].gram['20'], 150, 'máy chủ nhận đúng số Khải vừa sửa');
    const t = a.goi.filter(x => x.m.endsWith('tao_nhap'));
    assert.equal(t.length, 1);
    assert.deepEqual(JSON.parse(t[0].a.ma_thanh_pham), { '16': 'TP-PINK-16', '20': 'TP-PINK-20' }, 'gửi đúng mã từng size');
    assert(a.tl.getElementById('dxGhiSo') && a.html().indexOf('BOM-BTPB-0099-001') >= 0, 'Đã tạo nháp: hiện công thức đã tạo và nút Ghi sổ tất cả');
    chuanCham(a, ['#dxGhiSo', '[data-dxbom]'], 'đã tạo nháp');
  }
  {
    /* 4. Đề xuất điều chỉnh. */
    let dl = null;
    const tu = { ten_banh: 'Bánh Ổ Very Berry', du_lieu: { sizes: [], dong: [{ id: 'd1', ma: 'NVL-BO', ten: 'Bơ', dvt: 'Gram', gram: { '': 200 } }] }, me: 1, dvt: 'Cái' };
    const dc = d => PHIEU('Nháp', d, { loai: 'Điều chỉnh', ten_banh: 'Bánh Ổ Very Berry', bom_goc: 'BOM-X-001', ly_do: 'Bớt béo', gia: {}, thieu_gia: ['Bột bưởi'],
      doi_chieu: { bang: [{ ma: 'NVL-BO', ten: 'Bơ', cu: 200, moi: 180, kieu: 'doi' }], von_cu: 50000, von_moi: 46000 } });
    const may = { tu_cong_thuc: () => tu, luu: a => { dl = JSON.parse(a.du_lieu); return dc(dl); } };
    const a = appMoi(may, ['soan']);
    await a.mo(() => a.g.dxDieuChinh('BOM-X-001'));
    assert(!a.tl.querySelector('[data-dxdich]') && !a.tl.querySelector('[data-dxsize]'), 'điều chỉnh không có chip size, vào đâu');
    await a.go('[data-dxg="d1|"]', '180');
    await a.go('#dxLyDo', 'Bớt béo');
    await a.nut('dxLuu');
    const l = a.goi.filter(x => x.m.endsWith('.luu'))[0].a;
    assert.deepEqual([l.loai, l.bom_goc, l.ly_do, dl.dong[0].gram['']], ['Điều chỉnh', 'BOM-X-001', 'Bớt béo', 180], 'lưu đúng phiếu điều chỉnh');
    assert(a.html().indexOf('Bơ (đổi)') >= 0 && ['<b>50000 đ</b>', '<b>46000 đ</b>', '(-4000 đ)'].every(c => a.html().indexOf(c) >= 0), 'bảng trước sau và giá vốn chênh');
    assert(a.html().indexOf('⚠️ Thiếu giá 1 nguyên liệu: Bột bưởi.') >= 0, 'Codex #563: phiếu điều chỉnh cũng ghi đỏ dòng thiếu giá');
    chuanCham(a, ['[data-dxg]', '#dxLyDo', '#dxLuu', '#dxGui', '#dxHuy'], 'điều chỉnh');
    let dl2 = null;
    const may2 = { chi_tiet: () => Object.assign(dc(dl), { trang_thai: 'Chờ Kế toán', quyen: { sua: 1, duyet: 1 } }),
      luu: a => { dl2 = JSON.parse(a.du_lieu); return Object.assign(dc(dl2), { trang_thai: 'Chờ Kế toán', quyen: { sua: 1, duyet: 1 } }); },
      duyet_dieu_chinh: () => Object.assign(dc(dl), { trang_thai: 'Đã ghi sổ', quyen: { sua: 0, duyet: 1 } }) };
    const k = appMoi(may2, ['ghi']);
    await k.mo(() => k.g.dxMo('DXCT-26-11-0001'));
    await k.go('[data-dxg="d1|"]', '170');
    await k.nut('dxDuyet');
    assert.deepEqual(k.goi.slice(-2).map(x => x.m.split('.').pop()), ['luu', 'duyet_dieu_chinh'], 'lưu phần Khải sửa rồi mới duyệt');
    assert.equal(dl2.dong[0].gram[''], 170, 'duyệt đúng số đang hiện');
    assert.equal(k.goi.filter(x => x.m.endsWith('duyet_dieu_chinh')).length, 1, 'Khải duyệt và ghi sổ');
    assert(k.html().indexOf('Đã ghi sổ') >= 0, 'phiếu thành Đã ghi sổ');
  }
  {
    /* 5. Gõ tên rồi rời màn trước khi máy chủ trả mã gần giống: không vẽ đè màn mới. */
    const may = { danh_sach: () => [], goi_y_ma: () => [{ ma: 'BTPB-0012', ten: 'Mousse bưởi hồng', dvt: 'Gram' }] };
    const a = appMoi(may, ['soan']);
    await a.mo(() => a.g.go(a.g.scrDxDs));
    a.g.dxMoi(); await nghi(); await nghi();
    await a.nut('dxThemMoi');
    const id1 = a.tl.querySelector('[data-dxten]').getAttribute('data-dxten');
    await a.go('[data-dxten="' + id1 + '"]', 'mousse buoi');
    await a.g.scrDxDs(); await nghi(); await nghi();
    await a.tua(800);
    assert.equal(a.goi.filter(x => x.m.endsWith('goi_y_ma')).length, 1, 'vẫn hỏi máy chủ');
    assert(a.html().indexOf('Đã có mã gần giống') < 0 && !a.tl.querySelector('[data-dxten]'), 'màn danh sách không bị vẽ đè bằng phiếu cũ');
  }
  {
    /* 6. Codex #563: Gửi Kế toán hỏng lần đầu (phiếu thiếu) thì bấm lại vẫn là
       phiếu đã lưu, không đẻ thêm phiếu. */
    let lanGui = 0;
    const may = { luu: a => PHIEU('Nháp', JSON.parse(a.du_lieu), { name: a.name || 'DXCT-26-11-0042' }),
      gui: () => { if (!lanGui++) throw new Error('Phiếu còn thiếu: Chọn ít nhất một size.'); return PHIEU('Chờ Kế toán', { sizes: ['16'], dong: [] }, { name: 'DXCT-26-11-0042', quyen: { sua: 0, duyet: 0 } }); } };
    const a = appMoi(may, ['soan']);
    await a.mo(() => { a.g.dxMoi(); });
    await a.go('#dxTen', 'Bánh thử');
    await a.nut('dxGui');
    assert(a.g.__tin.some(t => t.indexOf('Phiếu còn thiếu') >= 0), 'báo lỗi gửi');
    await a.nut('dxGui');
    const luu = a.goi.filter(x => x.m.endsWith('.luu')).map(x => x.a.name);
    assert.deepEqual(luu, [null, 'DXCT-26-11-0042'], 'lần hai lưu vào đúng phiếu đã có');
    assert(a.html().indexOf('Chờ Kế toán') >= 0, 'lần hai gửi được');
  }
  {
    /* 7. Codex #564 (AGENTS 2b.17): khối chỉ để đọc không lấn khối để bấm.
       Phiếu có 6 nguyên liệu thiếu giá, 8 dòng: Khải thấy nút Tạo mã trước
       danh sách thành phần; cảnh báo thiếu giá chỉ một dòng đếm số, ba tên đầu,
       "và 3 nữa", nằm dưới nút; bấm mới mở đủ. Phiếu điều chỉnh 8 dòng mà chỉ
       đổi 1: bảng chỉ hiện dòng đổi, còn lại gom vào nút xem. */
    const ten = ['A1', 'A2', 'A3', 'A4', 'A5', 'A6'];
    const dl = { sizes: ['16'], dong: ten.concat(['B1', 'B2']).map((t, i) => ({ id: 'd' + i, ma: 'M' + i, ten: t, dvt: 'Gram', dich: 'cap2', gram: { '16': 10 } })) };
    const may = { chi_tiet: () => PHIEU('Chờ Kế toán', dl, { quyen: { sua: 1, duyet: 1 }, thieu_gia: ten }) };
    const a = appMoi(may, ['ghi']);
    await a.mo(() => a.g.dxMo('DXCT-26-11-0001'));
    const ht = a.html();
    const iTao = ht.indexOf('id="dxTao"'), iTp = ht.indexOf('>Thành phần<'), iCb = ht.indexOf('⚠️ Thiếu giá');
    assert(iTao > 0 && iTao < iTp, 'nút Tạo mã và công thức nằm trước danh sách thành phần');
    assert(iCb > iTao, 'cảnh báo thiếu giá nằm dưới khối hành động');
    assert(ht.indexOf('⚠️ Thiếu giá 6 nguyên liệu: A1, A2, A3 và 3 nữa.') >= 0 && ht.indexOf('A1, A2, A3, A4') < 0, 'chỉ ba tên đầu và đếm phần còn lại');
    chuanCham(a, ['[data-dxmothieu]'], 'nút xem đủ thiếu giá');
    await a.bam('[data-dxmothieu]');
    assert(a.html().indexOf('A1, A2, A3, A4, A5, A6.') >= 0, 'bấm mới mở đủ');
    const bang = ten.concat(['B1', 'B2']).map((t, i) => ({ ma: 'M' + i, ten: t, cu: 10, moi: i === 7 ? 12 : 10, kieu: i === 7 ? 'doi' : 'giu' }));
    const may2 = { chi_tiet: () => PHIEU('Chờ Kế toán', { sizes: [], dong: [] }, { loai: 'Điều chỉnh', bom_goc: 'BOM-X-001', quyen: { sua: 0, duyet: 1 }, gia: {}, thieu_gia: [],
      doi_chieu: { bang, von_cu: 1000, von_moi: 1020, thieu: [] } }) };
    const k = appMoi(may2, ['ghi']);
    await k.mo(() => k.g.dxMo('DXCT-26-11-0001'));
    const hk = k.html();
    assert(hk.indexOf('B2 (đổi)') >= 0 && hk.indexOf('>A1<') < 0, 'bảng chỉ hiện dòng đổi');
    assert(hk.indexOf('id="dxDuyet"') < hk.indexOf('B2 (đổi)'), 'nút Duyệt nằm trên bảng');
    assert(hk.indexOf('Xem cả 8 dòng (7 dòng đang ẩn)') >= 0, 'dòng giữ nguyên gom vào nút');
    await k.bam('[data-dxmobang]');
    assert(k.html().indexOf('>A1<') >= 0, 'bấm mới mở cả bảng');
  }
  {
    /* 8. Cùng loại trên màn Công thức: dòng Thiếu giá gọn một dòng. */
    const g = { h: x => String(x), money: x => String(x) };
    vm.createContext(g); require('./loc_gon_that.js')(g);
    vm.runInContext(layHam(doc('26-cong-thuc.js'), 'ctHopGiaVon'), g);
    const ht = g.ctHopGiaVon({ mot: 50000, ban: 0, thieu: ['A1', 'A2', 'A3', 'A4', 'A5'], dvt: 'Cái' });
    const dau = ht.split('<details')[0];
    assert(dau.indexOf('Thiếu giá 5 nguyên liệu: A1, A2, A3 và 2 nữa.') >= 0 && dau.indexOf('A4') < 0, 'màn Công thức: đếm số, ba tên đầu');
    /* Codex #564 vòng 2: phần còn lại bấm mới mở, không ẩn hẳn; ô bấm cao 44. */
    assert(/<details[^>]*><summary style="min-height:44px[^"]*">Xem đủ 5 nguyên liệu thiếu giá<\/summary><div[^>]*>A1, A2, A3, A4, A5<\/div><\/details>/.test(ht), 'có Xem đủ mở hết năm tên');
    assert(g.ctHopGiaVon({ mot: 1, thieu: ['A1'], dvt: 'Cái' }).indexOf('<details') < 0, 'ba tên trở xuống không cần nút');
  }
  {
    /* 9. v880 chụp sổ: danh sách có nút Chụp; đang đọc thì hỏi lại tới khi xong; dòng vàng chặn Gửi,
       chọn gợi ý thì có mã, chọn hết mới gọi lưu rồi gửi. Dữ liệu giả. */
    const cho = (ma, ten) => ({ ma, ten, dvt: 'Gram' });
    const DL = () => ({ sizes: [], dong: [{ id: 's0', ten: 'Đào confit', viet: 'Đào confit', dvt: 'Gram', dich: '', gram: {}, con: { me: 350, dong: [
      { viet: 'Đường', ten: 'Đường cát', ma: 'NVL-DUONG', sl: 100, dvt: 'Gram' },
      { viet: 'Đào', ten: 'Đào', sl: 250, dvt: 'Gram', can_chon: 1, chon: [cho('NVL-DAO-HOP', 'Đào ngâm hộp'), cho('NVL-DAO-TUOI', 'Đào tươi')] }] } }] });
    let lan = 0, daLuu = null;
    const may = {
      danh_sach: () => ({ ds: [], dem: { tat_ca: 0 }, con_nua: 0 }),
      chi_tiet: () => { lan++; return PHIEU('Nháp', lan < 3 ? { sizes: [], dong: [] } : DL(), { ten_banh: 'Bánh Đào Thử', anh_so: ['/private/files/so-1.jpg'], ai_trang_thai: lan < 3 ? 'Đang đọc' : 'Đã đọc', ai_loi: '' }); },
      luu: a => { daLuu = JSON.parse(a.du_lieu); return PHIEU('Nháp', daLuu, { anh_so: ['/private/files/so-1.jpg'], ai_trang_thai: 'Đã đọc' }); },
      gui: () => PHIEU('Chờ Kế toán', daLuu, { quyen: { sua: 0, duyet: 0 } }),
    };
    const a = appMoi(may, ['soan']);
    await a.mo(() => a.g.go(a.g.scrDxDs));
    chuanCham(a, ['#dxChup'], 'nút Chụp trang sổ');
    /* v887 (anh Việt 17/12): phiếu mới trống cũng có nút chụp; bấm thì mở chọn ảnh như ở danh sách. */
    await a.mo(() => a.g.dxMoi());
    chuanCham(a, ['#dxChupPhieu'], 'nút Chụp trang sổ trong phiếu trống');
    /* Codex #845: tên bánh, size đã nhập đi theo sang phiếu máy đọc. */
    await a.go('#dxTen', 'Bánh Đào Thử');
    await a.bam('[data-dxsize="16"]');
    const moChup = []; const cu = a.g.dxChupSo; a.g.dxChupSo = d => { moChup.push(d); };
    await a.bam('#dxChupPhieu');
    a.g.dxChupSo = cu;
    assert.deepEqual(moChup, [{ ten_banh: 'Bánh Đào Thử', sizes: ['16'] }], 'bấm nút trong phiếu trống mở chọn ảnh, mang theo tên và size');
    await a.nut('dxThemMoi');
    assert(!a.tl.getElementById('dxChupPhieu'), 'đã có thành phần thì thôi hiện nút chụp');
    await a.mo(() => a.g.dxMo('DXCT-26-12-0001'));
    assert(a.html().indexOf('Máy đang đọc 1 trang sổ') >= 0, 'đang đọc thì nói rõ');
    assert(!a.tl.getElementById('dxGui'), 'đang đọc thì chưa có nút Gửi');
    await a.tua(3100); await nghi();
    assert(a.html().indexOf('Máy đang đọc') >= 0 && lan === 2, 'lần hỏi đầu máy chưa đọc xong: vẫn chờ');
    await a.tua(3100); await nghi();
    assert(a.html().indexOf('1 dòng cần chọn') >= 0 && a.html().indexOf('1 dòng đã có mã') >= 0, 'đọc xong tự vẽ lại, đếm dòng');
    assert(a.html().indexOf('Sổ ghi "Đào"') >= 0, 'dòng vàng nói chữ sổ ghi');
    chuanCham(a, ['[data-dxcchon]', '[data-dxctim]', '#dxGui'], 'dòng vàng');
    const truoc = a.goi.length;
    await a.nut('dxGui');
    assert.equal(a.goi.length, truoc, 'còn dòng vàng: bấm Gửi không gọi máy chủ');
    assert(a.g.__tin.some(t => t.indexOf('Còn 1 dòng nền vàng') >= 0), 'báo còn dòng vàng');
    await a.bam('[data-dxcchon="s0|1|NVL-DAO-TUOI"]');
    assert(a.html().indexOf('Sổ ghi "Đào"') < 0 && a.html().indexOf('Đào tươi') >= 0, 'chọn gợi ý thì hết vàng, hiện tên mã');
    await a.nut('dxGui');
    assert.deepEqual(a.goi.slice(-2).map(x => x.m.split('.').pop()), ['luu', 'gui'], 'chọn hết: lưu rồi gửi');
    const y = daLuu.dong[0].con.dong[1];
    assert.deepEqual([y.ma, y.can_chon, y.chon], ['NVL-DAO-TUOI', undefined, undefined], 'dòng đã chọn gửi mã, bỏ dấu chờ');
    /* Codex #839: chọn mã khác đơn vị thì đổi cả số; không đổi được thì bắt nhập lại. */
    const kg = { viet: 'Bơ', sl: 1.5, dvt: 'Kg', dvt_so: 'Kg', can_chon: 1 };
    a.g.dxDatMa(kg, 'NVL-BO', 'Bơ lạt', 'Gram');
    assert.deepEqual([kg.sl, kg.dvt, kg.xem_so], [1500, 'Gram', undefined], '1,5 Kg thành 1500 Gram');
    const ml = { viet: 'Kem', sl: 400, dvt: 'Ml', dvt_so: 'Ml', can_chon: 1 };
    a.g.dxDatMa(ml, 'NVL-KEM', 'Kem phô mai', 'Gram');
    assert(ml.sl === 400 && ml.dvt === 'Gram' && /nhập lại số/.test(ml.xem_so), 'Ml sang Gram: giữ số, bắt nhập lại');
    const trong = { viet: 'Trứng', sl: 2, dvt: 'Gram', dvt_so: '', can_chon: 1 };
    a.g.dxDatMa(trong, 'NVL-TRUNG', 'Trứng gà', 'Quả');
    assert.deepEqual([trong.sl, trong.dvt, trong.xem_so], [2, 'Quả', undefined], 'sổ không ghi đơn vị: lấy đơn vị của mã');
    /* Codex #839 vòng 3: dòng trùng nhiều thành phần trong phiếu, Bếp chọn đúng thành phần. */
    const tr = { viet: 'Kem vani', ten: 'Kem vani', sl: 0.2, dvt: 'Kg', dvt_so: 'Kg', can_chon: 1, chon: [], chon_trong: [{ id: 's2', ten: 'Kem vani' }, { id: 's3', ten: 'Kem vani' }] };
    a.g.dxNoiTrong(tr, { id: 's3', ten: 'Kem vani' });
    assert.deepEqual([tr.dong_id, tr.sl, tr.dvt, tr.can_chon, tr.chon_trong, tr.xem_so], ['s3', 200, 'Gram', undefined, undefined, undefined], 'chọn thành phần: nối đúng, 0,2 Kg thành 200 g');
    const tm = { viet: 'Kem', sl: 30, dvt: 'Ml', dvt_so: 'Ml', can_chon: 1, chon_trong: [{ id: 's2', ten: 'Kem' }] };
    a.g.dxNoiTrong(tm, { id: 's2', ten: 'Kem' });
    assert(tm.dong_id === 's2' && /nhập lại số/.test(tm.xem_so), 'Ml sang thành phần gram: bắt nhập lại số');
    const tma = { viet: 'Kem', sl: 30, dvt: 'Gram', dvt_so: '', can_chon: 1, chon_trong: [{ id: 's2', ten: 'Kem' }] };
    a.g.dxDatMa(tma, 'NVL-KEM', 'Kem', 'Gram');
    assert.equal(tma.chon_trong, undefined, 'chọn mã danh mục thì bỏ lựa chọn thành phần');
    /* Codex #839 vòng 4: chọn mã không xoá cảnh báo số chưa chắc. */
    const cc = { viet: 'Đường', sl: 200, dvt: 'Gram', dvt_so: '', can_chon: 1, xem_so: 'Máy đọc dòng này chưa chắc: so với sổ rồi nhập lại số.' };
    a.g.dxDatMa(cc, 'NVL-DUONG', 'Đường cát', 'Gram');
    assert(cc.ma === 'NVL-DUONG' && cc.can_chon === undefined && /chưa chắc/.test(cc.xem_so), 'chọn mã: vẫn giữ cảnh báo nhập lại số');
    assert.equal(a.g.dxDem({ dong: [{ id: 's0', con: { dong: [cc] } }] }).cho, 1, 'vẫn đếm là dòng chờ');
  }
  {
    /* 10. Codex #839: dòng cần nhập lại số nền vàng, chặn Gửi; Bếp nhập số thì gửi được. */
    const DL = () => ({ sizes: [], dong: [{ id: 's0', ten: 'Kem bơ', dvt: 'Gram', dich: '', gram: {}, con: { me: 500, me_tu: 1, dong: [
      { viet: 'Bơ', ten: 'Bơ lạt', ma: 'NVL-BO', sl: 500, dvt: 'Gram' },
      { viet: 'Đường', ten: 'Đường cát', ma: 'NVL-DUONG', sl: 0, dvt: 'Gram', xem_so: 'Máy không đọc được số trên sổ: nhập số.' }] } }] });
    let daLuu = null;
    const may = {
      chi_tiet: () => PHIEU('Nháp', DL(), { anh_so: ['/private/files/so-2.jpg'], ai_trang_thai: 'Đã đọc' }),
      luu: a => { daLuu = JSON.parse(a.du_lieu); return PHIEU('Nháp', daLuu, { ai_trang_thai: 'Đã đọc' }); },
      gui: () => PHIEU('Chờ Kế toán', daLuu, { quyen: { sua: 0, duyet: 0 } }),
    };
    const a = appMoi(may, ['soan']);
    await a.mo(() => a.g.dxMo('DXCT-26-12-0002'));
    assert(a.html().indexOf('Máy không đọc được số trên sổ') >= 0 && a.html().indexOf('1 dòng cần chọn') >= 0, 'dòng thiếu số hiện vàng, đếm là dòng chờ');
    const truoc = a.goi.length;
    await a.nut('dxGui');
    assert.equal(a.goi.length, truoc, 'còn dòng thiếu số: không gửi');
    await a.go('[data-dxcsl="s0|1"]', '120');
    /* Codex #839 vòng 2: Bếp gõ mẻ thì bỏ dấu máy cộng, máy chủ giữ số Bếp nhập. */
    await a.go('[data-dxme="s0"]', '620');
    await a.nut('dxGui');
    assert.deepEqual(a.goi.slice(-2).map(x => x.m.split('.').pop()), ['luu', 'gui'], 'nhập số xong thì gửi');
    assert.deepEqual([daLuu.dong[0].con.dong[1].sl, daLuu.dong[0].con.dong[1].xem_so], [120, undefined], 'gửi số mới, bỏ dấu cần nhập');
    assert.deepEqual([daLuu.dong[0].con.me, daLuu.dong[0].con.me_tu], [620, undefined], 'mẻ Bếp gõ gửi lên không còn dấu máy cộng');
  }
  {
    /* 11. Codex #839 vòng 3: dòng sổ trùng tên hai thành phần trong phiếu: chip chọn thành phần, chọn xong mới gửi. */
    const DL = () => ({ sizes: [], dong: [
      { id: 's0', ten: 'Kem vani', dvt: 'Gram', dich: '', gram: {}, con: { me: 100, dong: [{ viet: 'Bơ', ten: 'Bơ lạt', ma: 'NVL-BO', sl: 100, dvt: 'Gram' }] } },
      { id: 's1', ten: 'Kem vani', dvt: 'Gram', dich: '', gram: {}, con: { me: 50, dong: [{ viet: 'Bơ', ten: 'Bơ lạt', ma: 'NVL-BO', sl: 50, dvt: 'Gram' }] } },
      { id: 's2', ten: 'Bánh', dvt: 'Gram', dich: '', gram: {}, con: { me: 0, dong: [
        { viet: 'Kem vani', ten: 'Kem vani', sl: 30, dvt: 'Gram', dvt_so: '', can_chon: 1, chon: [], chon_trong: [{ id: 's0', ten: 'Kem vani' }, { id: 's1', ten: 'Kem vani' }] }] } }] });
    let daLuu = null;
    const may = {
      chi_tiet: () => PHIEU('Nháp', DL(), { ai_trang_thai: 'Đã đọc' }),
      luu: a => { daLuu = JSON.parse(a.du_lieu); return PHIEU('Nháp', daLuu, { ai_trang_thai: 'Đã đọc' }); },
      gui: () => PHIEU('Chờ Kế toán', daLuu, { quyen: { sua: 0, duyet: 0 } }),
    };
    const a = appMoi(may, ['soan']);
    await a.mo(() => a.g.dxMo('DXCT-26-12-0003'));
    assert(a.html().indexOf('Trùng tên nhiều thành phần trong phiếu') >= 0, 'dòng trùng nói rõ phải chọn thành phần');
    chuanCham(a, ['[data-dxcnoi]'], 'chip chọn thành phần');
    const truoc = a.goi.length;
    await a.nut('dxGui');
    assert.equal(a.goi.length, truoc, 'chưa chọn thành phần: không gửi');
    await a.bam('[data-dxcnoi="s2|0|s1"]');
    await a.nut('dxGui');
    assert.deepEqual(a.goi.slice(-2).map(x => x.m.split('.').pop()), ['luu', 'gui'], 'chọn xong thì gửi');
    const y = daLuu.dong[2].con.dong[0];
    assert.deepEqual([y.dong_id, y.can_chon, y.chon_trong], ['s1', undefined, undefined], 'gửi đúng thành phần đã chọn');
  }
  {
    /* 12. 21/12 (Linh báo): Kế toán tạo mã BTP trước, chưa có công thức. Bếp gõ tên, bấm mã gần
       giống thì công thức con Bếp đang ghi PHẢI giữ (trước đây bị xoá, Bếp đành tạo mã trùng). */
    let daLuu = null;
    const may = {
      goi_y_ma: () => [{ ma: 'BTPB90293', ten: 'BTP Banana cremeux', dvt: 'Gram', chua_ct: 1 }, { ma: 'BTPB90200', ten: 'BTP Banana jam', dvt: 'Gram', chua_ct: 0 }],
      gia_ma: a => ({ ma: a.ma, ten: 'BTP Rice cream', dvt_kho: 'Gram', don_gia: 0, chua_ct: a.ma === 'BTPB90291' ? 1 : 0 }),
      luu: a => { daLuu = JSON.parse(a.du_lieu); return PHIEU('Nháp', daLuu); },
    };
    const a = appMoi(may, ['soan']);
    await a.mo(() => { a.g.dxMoi(); });
    await a.go('#dxTen', 'Bánh chuối');
    await a.nut('dxThemMoi'); await a.nut('dxThemMoi');
    const o = Array.from(a.tl.querySelectorAll('[data-dxten]'));
    const id1 = o[0].getAttribute('data-dxten'), id2 = o[1].getAttribute('data-dxten');
    a.g.__chonMa.push('NVL-CHUOI'); await a.bam('[data-dxcco="' + id1 + '"]');
    await a.go('[data-dxcsl="' + id1 + '|0"]', '600');
    await a.go('[data-dxten="' + id1 + '"]', 'Banana cremeux'); await a.tua(800);
    await a.bam('[data-dxdung="' + id1 + '|BTPB90293"]');
    assert(a.html().indexOf('BTPB90293 · mã có sẵn, chưa có công thức') >= 0, 'dòng thành mã có sẵn, nói rõ chưa có công thức');
    assert(a.tl.querySelector('[data-dxcsl="' + id1 + '|0"]') && a.tl.querySelector('[data-dxcsl="' + id1 + '|0"]').value === '600', 'công thức con Bếp đã ghi còn nguyên');
    chuanCham(a, ['[data-dxboct]'], 'nút bỏ công thức');
    /* Mã đã có công thức thì như cũ: bỏ công thức con. */
    a.g.__chonMa.push('NVL-MUT'); await a.bam('[data-dxcco="' + id2 + '"]');
    await a.go('[data-dxten="' + id2 + '"]', 'Banana jam'); await a.tua(800);
    await a.bam('[data-dxdung="' + id2 + '|BTPB90200"]');
    /* Nút + Mã có sẵn: mã chưa có công thức thì mở sẵn công thức con. */
    a.g.__chonMa.push('BTPB90291'); await a.nut('dxThemCo');
    a.g.__chonMa.push('NVL-BO'); await a.nut('dxThemCo');
    await a.nut('dxLuu');
    assert.deepEqual(daLuu.dong.map(x => [x.ma, x.ct_cho_ma, !!x.con, x.con ? x.con.dong.length : 0]),
      [['BTPB90293', 1, true, 1], ['BTPB90200', undefined, false, 0], ['BTPB90291', 1, true, 0], ['NVL-BO', undefined, false, 0]],
      'lưu: mã chưa có công thức mang công thức con, mã đã có thì không');
    await a.bam('[data-dxboct="' + daLuu.dong[2].id + '"]');
    await a.nut('dxLuu');
    assert.deepEqual([daLuu.dong[2].ct_cho_ma, daLuu.dong[2].con], [undefined, undefined], 'bấm Mã này đã có cách làm thì bỏ công thức con');
  }
  {
    /* 13. 21/12: Kế toán thấy trước mã cấp từng size, chọn được mã có sẵn, Bỏ chọn; Tạo gửi đúng mã. */
    const dl = { sizes: ['16', '20'], dong: [{ id: 'd1', ma: 'NVL-BO', ten: 'Bơ', dvt: 'Gram', dich: 'cap2', gram: { '16': 100, '20': 156 }, gram_may: ['20'] }] };
    const xem = { '16': { cap1: { chon: '', may: [] }, cap2: { chon: '', may: [{ ma: 'BTPB90286', ten: 'BTP CAP2 Monsoon Size 16' }], co_ct: 0 } },
      '20': { cap1: { chon: '', may: [] }, cap2: { chon: '', may: [{ ma: 'BTPB90288', ten: 'BTP CAP2 Monsoon Size 18' }, { ma: 'BTPB90289', ten: 'BTP CAP2 Monsoon Size 18' }], co_ct: 0 } } };
    let khaiLuu = null, capLuu = null;
    const ra = d => PHIEU('Chờ Kế toán', d, { quyen: { sua: 1, duyet: 1 }, ma_cap: xem });
    const may = { chi_tiet: () => ra(dl), luu: a => { khaiLuu = JSON.parse(a.du_lieu); capLuu = a.ma_cap; return ra(khaiLuu); },
      get_value: () => ({ item_name: 'BTP CAP2 Monsoon Size 20' }), tao_nhap: () => PHIEU('Đã tạo nháp', dl, { quyen: { sua: 0, duyet: 1 } }) };
    const a = appMoi(may, ['ghi']);
    await a.mo(() => a.g.dxMo('DXCT-26-12-0010'));
    const chu = () => a.html();
    const h0 = chu();
    assert(h0.indexOf('<b>BTP CAP2 Monsoon Size 16</b>') >= 0 && h0.indexOf(' · BTPB90286 · máy dùng mã có sẵn cùng tên') >= 0, 'size 16: máy báo trước mã cùng tên');
    assert(h0.indexOf('Có 2 mã cùng tên (BTPB90288, BTPB90289): chọn một') >= 0, 'size 20: hai mã cùng tên thì ghi đỏ, bắt chọn');
    assert(h0.indexOf('Ruột (cấp 1):') < 0 && a.html().indexOf('Chọn mã có sẵn') >= 0, 'không dòng nào vào cấp 1 thì không hiện dòng cấp 1');
    assert.equal(a.tl.querySelectorAll('[data-dxmay]').length, 1, 'Kế toán thấy ô nào máy tính (chỉ ô size 20)');
    chuanCham(a, ['[data-dxcap]'], 'dòng mã cấp');
    a.g.__chonMa.push('BTPB90290'); await a.bam('[data-dxcap="20|cap2"]');
    assert(chu().indexOf('<b>BTP CAP2 Monsoon Size 20</b>') >= 0 && chu().indexOf(' · BTPB90290 · Kế toán chọn') >= 0, 'chọn mã có sẵn cho size 20');
    chuanCham(a, ['[data-dxcapbo]'], 'nút bỏ chọn');
    /* Kế toán gõ vào ô máy tính: ô đó thôi là của máy. */
    await a.go('[data-dxg="d1|20"]', '150');
    a.g.__chonMa.push('TP-16'); await a.bam('[data-dxtp="16"]');
    a.g.__chonMa.push('TP-20'); await a.bam('[data-dxtp="20"]');
    await a.nut('dxTao');
    const t = a.goi.filter(x => x.m.endsWith('tao_nhap'))[0].a;
    assert.deepEqual([JSON.parse(capLuu), JSON.parse(t.ma_cap)], [{ '20': { cap2: 'BTPB90290' } }, { '20': { cap2: 'BTPB90290' } }], 'lưu và Tạo gửi đúng mã cấp đã chọn');
    assert.deepEqual([khaiLuu.dong[0].gram['20'], khaiLuu.dong[0].gram_may], [150, undefined], 'số Kế toán gõ giữ, không còn là ô máy');
    const b = appMoi(may, ['ghi']);
    await b.mo(() => b.g.dxMo('DXCT-26-12-0010'));
    b.g.__chonMa.push('BTPB90290'); await b.bam('[data-dxcap="20|cap2"]');
    await b.bam('[data-dxcapbo="20|cap2"]');
    await b.nut('dxLuu');
    assert.deepEqual(JSON.parse(capLuu), {}, 'Bỏ chọn thì máy tìm lại theo tên');
  }
  {
    /* 14. Bếp không gửi mã cấp (chỉ người duyệt), phiếu Bếp không có dòng mã cấp. */
    let tham = null;
    const may = { luu: a => { tham = a; return PHIEU('Nháp', JSON.parse(a.du_lieu)); } };
    const a = appMoi(may, ['soan']);
    await a.mo(() => { a.g.dxMoi(); });
    await a.go('#dxTen', 'Bánh thử');
    await a.nut('dxLuu');
    assert(!('ma_cap' in tham) && !a.tl.querySelector('[data-dxcap]'), 'Bếp không thấy, không gửi mã cấp');
  }
  {
    /* 15. Codex #900: số 0 người ghi ở một size không phải ô trống. Bếp vẫn thấy ô 0 đó; Kế toán gõ 0 vào ô máy thì gửi 0. */
    let khai = null;
    const dl = { sizes: ['16', '20'], dong: [{ id: 'd1', ma: 'NVL-BO', ten: 'Bơ', dvt: 'Gram', dich: '', gram: { '16': 100, '20': 0 } }] };
    const may = { chi_tiet: () => PHIEU('Nháp', dl, { quyen: { sua: 1 } }), luu: a => { khai = JSON.parse(a.du_lieu); return PHIEU('Nháp', khai, { quyen: { sua: 1 } }); } };
    const a = appMoi(may, ['soan']);
    await a.mo(() => a.g.dxMo('DXCT-26-12-0011'));
    const o = a.tl.querySelector('[data-dxg="d1|20"]');
    assert(o && String(o.value) === '0', 'Bếp thấy ô size 20 đã ghi 0 (không bị ẩn như ô máy tính)');
    const dl2 = { sizes: ['16', '20'], dong: [{ id: 'd1', ma: 'NVL-BO', ten: 'Bơ', dvt: 'Gram', dich: '', gram: { '16': 100, '20': 156 }, gram_may: ['20'] }] };
    const may2 = { chi_tiet: () => PHIEU('Chờ Kế toán', dl2, { quyen: { sua: 1, duyet: 1 } }), luu: a => { khai = JSON.parse(a.du_lieu); return PHIEU('Chờ Kế toán', khai, { quyen: { sua: 1, duyet: 1 } }); } };
    const b = appMoi(may2, ['ghi']);
    await b.mo(() => b.g.dxMo('DXCT-26-12-0012'));
    await b.go('[data-dxg="d1|20"]', '0');
    await b.nut('dxLuu');
    assert.deepEqual([khai.dong[0].gram['20'], khai.dong[0].gram_may], [0, undefined], 'Kế toán gõ 0 vào ô máy: gửi 0, không còn là ô máy');
  }
  {
    /* 16. v927 (anh Việt 21/12): Một mẻ ra được bắt buộc, máy không tự cộng tổng gram.
       Trống: nhắc đỏ, chặn gửi ở máy chủ. Bằng đúng tổng: nhắc cân lại. Mẻ máy cộng ở
       bản cũ (me_tu) hiện trống để Bếp cân. Điều chỉnh sửa được mẻ ra. */
    const DL = (me, tu) => ({ sizes: [], dong: [{ id: 's0', ten: 'Cốt bánh', dvt: 'Gram', dich: '', gram: {}, con: Object.assign({ me, dong: [
      { ten: 'Bột', ma: 'NVL-BOT', sl: 100, dvt: 'Gram' }, { ten: 'Đường', ma: 'NVL-DUONG', sl: 30, dvt: 'Gram' }] }, tu ? { me_tu: 1 } : {}) }] });
    let daLuu = null;
    const may = { chi_tiet: () => PHIEU('Nháp', DL(130, true)), luu: a => { daLuu = JSON.parse(a.du_lieu); return PHIEU('Nháp', daLuu); } };
    const a = appMoi(may, ['soan']);
    await a.mo(() => a.g.dxMo('DXCT-26-12-0009'));
    assert.equal(a.tl.querySelector('[data-dxme="s0"]').value, '', 'mẻ máy cộng bản cũ: ô trống để Bếp cân lại');
    assert(a.html().indexOf('Một mẻ ra được (gram), bắt buộc') >= 0 && a.html().indexOf('để trống thì máy cộng') < 0, 'nhãn nói bắt buộc, không còn máy cộng');
    assert(a.html().indexOf('Chưa ghi: phải cân và ghi số này mới gửi được.') >= 0, 'trống thì nhắc đỏ');
    chuanCham(a, ['[data-dxme]'], 'ô mẻ ra');
    const canh = () => a.tl.querySelector('[data-dxmecanh="s0"]').innerHTML;
    await a.go('[data-dxme="s0"]', '130');
    assert(/Bằng đúng tổng nguyên liệu \(130 g\)/.test(canh()), 'bằng tổng 100 + 30: nhắc không hao gram nào');
    /* Codex #899: sửa số lượng nguyên liệu thì câu nhắc tính lại theo tổng mới. */
    await a.go('[data-dxcsl="s0|0"]', '150');
    assert.equal(canh(), '', 'dòng 100 thành 150 (tổng 180): hết nhắc bằng tổng');
    await a.go('[data-dxcsl="s0|0"]', '100');
    assert(/Bằng đúng tổng nguyên liệu \(130 g\)/.test(canh()), 'sửa về 100 (tổng lại 130): nhắc lại');
    await a.go('[data-dxme="s0"]', '101.4');
    assert.equal(canh(), '', 'cân 101,4 g: hết nhắc');
    await a.nut('dxLuu');
    assert.deepEqual([daLuu.dong[0].con.me, daLuu.dong[0].con.me_tu], [101.4, undefined], 'lưu số Bếp cân, bỏ dấu máy cộng');
    assert.equal(a.g.dxMeCanh({ me: 50, dong: [{ sl: 50, dvt: 'Ml' }] }), '', 'dòng không phải gram: không so tổng');

    let dl = null;
    const tu = { ten_banh: 'Cốt bánh', du_lieu: { sizes: [], dong: [{ id: 'd1', ma: 'NVL-BOT', ten: 'Bột', dvt: 'Gram', gram: { '': 100 } }], me: 100 }, me: 100, dvt: 'Gram' };
    const dc = d => PHIEU('Nháp', d, { loai: 'Điều chỉnh', ten_banh: 'Cốt bánh', bom_goc: 'BOM-X-002', gia: {}, thieu_gia: [],
      doi_chieu: { bang: [{ ma: 'NVL-BOT', ten: 'Bột', cu: 100, moi: 100, kieu: 'giu' }], von_cu: 20000, von_moi: 20000, me: 100, me_moi: d.me, dvt: 'Gram' } });
    const k = appMoi({ tu_cong_thuc: () => tu, luu: x => { dl = JSON.parse(x.du_lieu); return dc(dl); } }, ['soan']);
    await k.mo(() => k.g.dxDieuChinh('BOM-X-002'));
    assert.equal(k.tl.getElementById('dxMeDc').value, '100', 'điều chỉnh hiện mẻ ra đang dùng');
    chuanCham(k, ['#dxMeDc'], 'ô mẻ ra điều chỉnh');
    await k.go('#dxMeDc', '78');
    await k.nut('dxLuu');
    assert.equal(dl.me, 78, 'lưu mẻ ra mới 78');
    /* DOM giả ghép chữ trước thẻ con: kiểm từng mảnh trong cùng khối. */
    const khoiMe = k.html().split('Một mẻ ra được: 100 →')[1] || '';
    assert(khoiMe && khoiMe.slice(0, khoiMe.indexOf('</div>')).indexOf('<b>78</b>') >= 0, 'bảng trước sau báo mẻ ra 100 thành 78');
    assert(k.html().indexOf('Giá vốn mỗi Gram: 200 đ → <b>256 đ</b>') >= 0, 'giá vốn mỗi gram tăng theo phần hao');
  }
  {
    /* 17. Codex #900 (2b.17): nhiều mã cấp cùng tên thì đếm số, 2 mã đầu, "và N mã nữa", không in cả danh sách. */
    const dl = { sizes: ['16'], dong: [{ id: 'd1', ma: 'NVL-BO', ten: 'Bơ', dvt: 'Gram', dich: 'cap2', gram: { '16': 100 } }] };
    const xem = { '16': { cap1: { chon: '', may: [], so_may: 0 }, cap2: { chon: '', may: [{ ma: 'BTPB91', ten: 'X' }, { ma: 'BTPB92', ten: 'X' }, { ma: 'BTPB93', ten: 'X' }], so_may: 7, co_ct: 0 } } };
    const a = appMoi({ chi_tiet: () => PHIEU('Chờ Kế toán', dl, { quyen: { sua: 1, duyet: 1 }, ma_cap: xem }) }, ['ghi']);
    await a.mo(() => a.g.dxMo('DXCT-26-12-0013'));
    const t = a.html();
    assert(t.indexOf('Có 7 mã cùng tên (BTPB91, BTPB92 và 5 mã nữa): chọn một') >= 0, 'đếm 7, hai mã đầu, và 5 mã nữa');
    assert(t.indexOf('BTPB93') < 0 && t.indexOf('Chọn mã có sẵn') >= 0, 'không in mã thứ ba; nút chọn mở danh sách đủ');
  }
  console.log('de_xuat_cong_thuc_656: 17 nhóm ca đạt');
})().catch(e => { console.error(e); process.exit(1); });
