/* v1023: khối Nối sao kê trên Phiếu hoàn cọc. Chạy THẬT 55-so-du-tra-truoc.js và màn Khớp SePay
   23-khop-sepay.js trên cây DOM giả, bấm như kế toán: mở phiếu, Nối sao kê, chọn hai lệnh, Gán.
   Dùng bởi thu_hoan_coc_851.py. Dữ liệu giả. */
'use strict';
const fs = require('fs'), path = require('path'), vm = require('vm'), assert = require('assert');
const { taiLieuGia } = require('./dom_gia');
const BEP = path.resolve(__dirname, '../../../public/js/bep');
const doc = t => fs.readFileSync(path.join(BEP, t), 'utf8');
let dat = 0, hong = 0;
async function ca(ten, fn) { try { await fn(); dat++; } catch (e) { hong++; console.error('HỎNG', ten, e.stack); } }
const nghi = () => new Promise(r => setImmediate(r));

function phieu(them) {
  return Object.assign({ name: 'HC-MAU-1', khach: 'KH-MAU', ten_khach: 'Công ty Mẫu', so_tien: 5000000, trang_thai: 'Da ghi so',
    ngay: '2026-12-16', phieu_ghi_so: 'JE-MAU', ngay_ghi_so: '2026-12-16 15:00', noi_dung_ck: 'ND', nhan_ly_do: 'Khác',
    la_ke_toan: 1, sao_ke: [], so_anh: 1, gd_ra: '', tk_gd: { ma: 'MB GD', nhan: 'MB · 0000', ten: 'TK Mẫu' } }, them || {});
}
const dong = (name, tien) => ({ name, con_lai: tien, tien, bank_account: 'MB GD', date: '2026-12-16', dung_duoc: 1 });

async function man(p, tl) {
  const document = taiLieuGia(), goi = [], tin = [], hoi = [], chong = []; let cuoi = '';
  tl = tl || {};
  const g = { document, console, Number, Math, JSON, Object, String, Array, Promise, setTimeout, clearTimeout, URLSearchParams,
    h: s => String(s == null ? '' : s), money: s => String(s), hsNgayVn: s => s, posNgayVn: s => s, errMsg: e => e.message,
    baoTin: (s, t) => { tin.push((t || '') + '|' + s); }, toast: s => { tin.push(s); }, busy: () => {},
    vgbManNay: () => () => true, confirmSheet: (t, s) => { hoi.push(s); return Promise.resolve(tl.dong_y !== false); },
    frame: (t, html, o) => { cuoi = html; document.body.innerHTML = html + ((o && o.footer) || ''); return document.body; },
    go: (fn, thay) => { if (thay) chong[chong.length - 1] = fn; else chong.push(fn); return fn(); },
    back: () => { chong.pop(); return chong[chong.length - 1](); },
    api: async (m, a) => {
      goi.push([m, JSON.parse(JSON.stringify(a || {}))]);
      if (m === 'vagabond.hoan_coc.chi_tiet') return p;
      if (m === 'vagabond.hoan_coc.ung_vien_sao_ke') return { rows: [dong('BT-1', 3000000), dong('BT-2', 2000000)], so_tien: 5000000, chon_bo: 1, tai_khoan_sepay: [{ ma: 'MB GD', nhan: 'MB' }] };
      if (m === 'vagabond.hoan_coc.noi_sao_ke') {
        if (tl.loi_noi) throw Error(tl.loi_noi);
        p.sao_ke = JSON.parse(a.dong).map(x => ({ name: x.name, tien: x.phan_bo, ngay: '2026-12-16', mo_ta: 'chuyen tra' }));
        return { ok: 1, loi: tl.loi_so || '', trang_thai: 'Da ghi so' };
      }
      if (m === 'vagabond.hoan_coc.cac_tk_gd') return tl.tk || [];
      if (m === 'vagabond.hoan_coc.luu_tk_gd') {
        if (tl.loi_tk) throw Error(tl.loi_tk);
        p.tk_gd = (tl.tk || []).filter(x => x.ma === a.tk)[0]; return p.tk_gd;
      }
      if (m === 'vagabond.hoan_coc.bo_noi_sao_ke') { p.sao_ke = []; return { ok: 1 }; }
      throw Error('api lạ ' + m);
    } };
  vm.createContext(g); require('./loc_gon_that.js')(g);
  vm.runInContext(doc('23-khop-sepay.js') + '\n' + doc('55-so-du-tra-truoc.js') + '\nhcMo = "HC-MAU-1";', g);
  g.go(g.scrPhieuHoanCoc); await nghi(); await nghi();
  const nut = id => document.getElementById(id);
  return { g, goi, tin, hoi, chong, nut, html: () => cuoi, chu: () => document.body.textContent,
    lan: m => goi.filter(x => x[0] === 'vagabond.hoan_coc.' + m),
    async noi() {
      nut('hcNoi').click(); await nghi(); await nghi();
      document.body.querySelector('[data-gd="BT-1"]').click();
      assert(nut('ksGan').disabled, 'một lệnh chưa đủ tiền thì chưa gán được');
      document.body.querySelector('[data-gd="BT-2"]').click();
      await nut('ksGan').onclick(); await nghi(); await nghi();
    } };
}

(async () => {
  await ca('phiếu đã ghi sổ: nối hai lệnh, về lại phiếu, thấy hai dòng', async () => {
    const m = await man(phieu());
    assert(m.chu().includes('Sao kê quỹ tạm ứng'), 'nói rõ các lệnh còn hiện ở đâu');
    await m.noi();
    assert.deepEqual(m.lan('ung_vien_sao_ke')[0][1].ten, 'HC-MAU-1');
    const gui = m.lan('noi_sao_ke');
    assert.equal(gui.length, 1); assert.equal(gui[0][1].ten, 'HC-MAU-1');
    assert.deepEqual(JSON.parse(gui[0][1].dong), [{ name: 'BT-1', phan_bo: 3000000 }, { name: 'BT-2', phan_bo: 2000000 }]);
    assert(m.hoi[0].includes('không ghi thêm bút toán'));
    assert.equal(m.chong.length, 1, 'lùi về đúng phiếu, không chồng thêm nấc');
    assert(m.nut('hcBoNoi') && !m.nut('hcNoi')); assert(m.chu().includes('Đã nối 2 dòng sao kê'));
  });
  await ca('phiếu chờ chuyển: báo trước là ghi sổ luôn; ghi sổ hỏng thì hiện câu lỗi', async () => {
    const m = await man(phieu({ trang_thai: 'Cho chuyen' }), { loi_so: 'Kỳ kế toán đã khoá' });
    assert(m.nut('hcGhiSo'), 'vẫn còn đường đính ảnh');
    await m.noi();
    assert(m.hoi[0].includes('ghi sổ hoàn cọc luôn')); assert(m.tin.some(x => x.includes('Kỳ kế toán đã khoá')));
  });
  await ca('máy chủ từ chối: ở lại màn chọn, giữ lựa chọn', async () => {
    const m = await man(phieu(), { loi_noi: 'Giao dịch đã được APP-MAU sử dụng.' });
    await m.noi();
    assert(m.tin.some(x => x.includes('APP-MAU'))); assert.equal(m.chong.length, 2); assert.equal(m.nut('ksGan').disabled, false);
  });
  await ca('bỏ nối: hỏi lại rồi mới bỏ', async () => {
    const m = await man(phieu({ sao_ke: [{ name: 'BT-1', tien: 5000000, ngay: '2026-12-16', mo_ta: '' }] }));
    m.nut('hcBoNoi').click(); await nghi(); await nghi();
    assert(m.hoi[0].includes('Bút toán hoàn cọc giữ nguyên')); assert.equal(m.lan('bo_noi_sao_ke').length, 1); assert(m.nut('hcNoi'));
    const k = await man(phieu({ sao_ke: [{ name: 'BT-1', tien: 5000000, ngay: '2026-12-16', mo_ta: '' }] }), { dong_y: false });
    k.nut('hcBoNoi').click(); await nghi(); assert.equal(k.lan('bo_noi_sao_ke').length, 0);
  });
  await ca('nhiều lệnh, nội dung dài: nút Bỏ nối đứng trước, chỉ bày hai lệnh, phần còn lại thu gọn', async () => {
    const m = await man(phieu({ sao_ke: [1, 2, 3, 4, 5].map(i => ({ name: 'BT-' + i, tien: 1000000, ngay: '2026-12-16', mo_ta: 'LENH' + i + ' ' + 'dai '.repeat(60) })) }));
    const html = m.html(), gon = html.indexOf('<details>');
    assert(html.indexOf('id="hcBoNoi"') < html.indexOf('LENH1'), 'nút trước danh sách');
    assert(html.indexOf('LENH2') < gon && gon < html.indexOf('LENH3'), 'từ lệnh thứ ba nằm trong khối thu gọn');
    assert(html.includes('và 3 lệnh nữa'));
  });
  await ca('không phải kế toán, phiếu đã huỷ: không có nút nối, bỏ nối', async () => {
    for (const them of [{ la_ke_toan: 0 }, { trang_thai: 'Da huy' }, { la_ke_toan: 0, sao_ke: [{ name: 'B', tien: 1, ngay: '', mo_ta: '' }] }]) {
      const m = await man(phieu(them)); assert(!m.nut('hcNoi')); assert(!m.nut('hcBoNoi'));
    }
  });
  await ca('màn Sao kê quỹ tạm ứng: nhắc phiếu chưa nối, mở phiếu, quay lại thì đọc lại và hết nhắc', async () => {
    const m = await man(phieu()), s = doc('19-ho-so-tt.js');
    const a = s.indexOf('function huMoHoanCoc('), b = s.indexOf('/* Sua mot khoan chi.', a);
    vm.runInContext('var huGdChon = {}, huDong = [];\n' + s.slice(a, b), m.g);
    const goc = m.g.api; let doc_lai = 0;
    m.g.api = async (h, p) => { if (h === 'vagabond.ho_so_tt.sepay_ocb') { doc_lai++; assert.equal(p.tai_khoan, 'MB GD'); return { rows: [], hoan_coc_cho: { so: 0, phieu: [] }, tai_khoan: 'MB GD' }; } return goc(h, p); };
    const kq = { tai_khoan: 'MB GD', rows: [{ ma_giao_dich: 'FT-1', so_tien: 3000000, ngay: '2026-12-16', noi_dung: 'x' }], hoan_coc_cho: { so: 1, phieu: [{ name: 'HC-MAU-1', ten_khach: 'Công ty Mẫu', so_tien: 5000000, nhan_tt: 'Đã ghi sổ' }] } };
    m.g.go(() => m.g.scrHuSepay(kq)); await nghi();
    assert(m.chu().includes('1 phiếu hoàn cọc chưa nối sao kê')); assert.equal(doc_lai, 0);
    m.nut('huHoanCoc').click(); await nghi(); await nghi();
    assert(m.nut('hcNoi'), 'mở đúng phiếu, có nút nối');
    m.g.back(); await nghi(); await nghi();
    assert.equal(doc_lai, 1); assert(!m.nut('huHoanCoc')); assert(!m.chu().includes('FT-1'));
    m.g.go(() => m.g.scrHuSepay({ rows: [], hoan_coc_cho: { so: 2, phieu: [] } })); await nghi();
    assert(m.chu().includes('nhờ kế toán nối trước')); assert(!m.nut('huHoanCoc'), 'không phải kế toán thì không có nút');
  });
  await ca('nhiều phiếu chưa nối: hộp chọn có ô tìm, gõ tên khách rồi chọn là mở đúng phiếu', async () => {
    const m = await man(phieu()), nen = doc('00-nen.js'), s = doc('19-ho-so-tt.js');
    const lay = (t, ten) => { const i = t.indexOf('\nfunction ' + ten + '('); assert(i >= 0, ten); return t.slice(i, t.indexOf('\n}', i) + 2); };
    vm.runInContext(['vgbChuan', 'vgbKhop', 'sheet'].map(x => lay(nen, x)).join('') + lay(s, 'huMoHoanCoc'), m.g);
    const ds = []; for (let i = 1; i <= 9; i++) ds.push({ name: 'HC-MAU-' + i, ten_khach: 'Khách Mẫu Số ' + i, so_tien: i * 1000, nhan_tt: 'Đã ghi sổ' });
    m.g.huMoHoanCoc({ hoan_coc_cho: { so: 9, phieu: ds } });
    const o = m.g.document.body.querySelector('.shb').querySelector('input'); assert(o, 'có ô tìm');
    assert(!m.nut('shQuet'), 'không phải hàng hoá thì không có nút quét mã');
    const dong = () => m.g.document.body.querySelectorAll('.shi'); assert.equal(dong().length, 9);
    o.value = 'khach mau so 7'; o.oninput(); assert.equal(dong().length, 1);
    dong()[0].click(); await nghi(); await nghi();
    assert.equal(m.lan('chi_tiet').pop()[1].ten, 'HC-MAU-7');
  });
  const TK2 = [{ ma: 'MB GD', nhan: 'MB · 0000', ten: 'TK Mẫu' }, { ma: 'OCB NV', nhan: 'OCB · 1111', ten: 'TK Mẫu 2' }];
  const napSheet = m => { const t = doc('00-nen.js'); vm.runInContext(['vgbChuan', 'vgbKhop', 'sheet'].map(x => { const i = t.indexOf('\nfunction ' + x + '('); return t.slice(i, t.indexOf('\n}', i) + 2); }).join(''), m.g); };
  await ca('v1045 chưa chọn TK Giám đốc: kế toán chọn ngay trên phiếu rồi vào thẳng màn chọn lệnh', async () => {
    const m = await man(phieu({ tk_gd: null }), { tk: TK2 }); napSheet(m);
    assert(m.chu().includes('Lần đầu')); assert(!m.nut('hcDoiTk'));
    m.nut('hcNoi').click(); await nghi(); await nghi();
    assert.equal(m.lan('ung_vien_sao_ke').length, 0, 'chưa có TK thì chưa gọi màn chọn lệnh');
    const ds = m.g.document.body.querySelectorAll('.shi'); assert.equal(ds.length, 2);
    ds[0].click(); for (let i = 0; i < 6; i++) await nghi();
    assert(m.hoi[0].includes('MB · 0000') && m.hoi[0].includes('tự ghi sổ'));
    assert.deepEqual(m.lan('luu_tk_gd').map(x => x[1]), [{ tk: 'MB GD' }]);
    assert.equal(m.lan('ung_vien_sao_ke').length, 1, 'đi tiếp luôn'); assert.equal(m.chong.length, 2);
  });
  await ca('v1045 chỉ một TK thì hỏi luôn; không đồng ý, lưu hỏng, không có TK nào thì không đi tiếp', async () => {
    const mot = async tl => { const m = await man(phieu({ tk_gd: null }), tl); napSheet(m); m.nut('hcNoi').click(); for (let i = 0; i < 6; i++) await nghi(); return m; };
    let m = await mot({ tk: [TK2[0]] }); assert.equal(m.lan('luu_tk_gd').length, 1); assert.equal(m.lan('ung_vien_sao_ke').length, 1);
    m = await mot({ tk: [TK2[0]], dong_y: false }); assert.equal(m.lan('luu_tk_gd').length, 0); assert.equal(m.lan('ung_vien_sao_ke').length, 0);
    m = await mot({ tk: [TK2[0]], loi_tk: 'Hỏng mẫu' }); assert(m.tin.some(x => x.includes('Hỏng mẫu'))); assert.equal(m.lan('ung_vien_sao_ke').length, 0);
    m = await mot({ tk: [] }); assert(m.tin.some(x => x.includes('Chưa có tài khoản cá nhân nào nối SePay'))); assert.equal(m.lan('luu_tk_gd').length, 0);
  });
  await ca('v1045 chọn nhầm: Đổi tài khoản Giám đốc luôn bày danh sách, đổi xong ở lại phiếu', async () => {
    const m = await man(phieu(), { tk: TK2 }); napSheet(m);
    assert(m.chu().includes('MB · 0000'));
    m.nut('hcDoiTk').click(); await nghi(); await nghi();
    m.g.document.body.querySelectorAll('.shi')[1].click(); for (let i = 0; i < 6; i++) await nghi();
    assert.deepEqual(m.lan('luu_tk_gd').map(x => x[1]), [{ tk: 'OCB NV' }]);
    assert.equal(m.chong.length, 1); assert(m.chu().includes('OCB · 1111'));
  });
  console.log(JSON.stringify({ dat, hong }));
  process.exit(hong ? 1 : 0);
})();
