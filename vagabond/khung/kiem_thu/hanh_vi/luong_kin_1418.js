/* Ca kiểm HÀNH VI v1418: phiếu thưởng nằm ở Biến động nhân sự. Nạp hàm thật từ bep/, dữ liệu giả.
 * Chạy: node vagabond/khung/kiem_thu/hanh_vi/luong_kin_1418.js */
'use strict';
const fs = require('fs'), vm = require('vm'), path = require('path'), assert = require('assert'), dg = require('./dom_gia');
const BEP = path.resolve(__dirname, '../../../public/js/bep'), doc = f => fs.readFileSync(path.join(BEP, f), 'utf8');
const D = { ma: 'TTNB-THU', loai: 'Phiếu thưởng', tt: 'Đã duyệt', nhan_tt: 'Cộng lương 03/2001', mau: 'g', ho_ten: '2 người', ngay: '2001-03-10', noi_dung: 'Tiệc mẫu', tien: 300000, ten_bo_phan: '' };
const P = { ma: 'PP-THU', loai: 'Phiếu phạt', tt: 'Chờ duyệt', mau: 'y', ho_ten: 'Người Mẫu', ngay: '2001-03-11', noi_dung: 'Trễ', ten_bo_phan: 'Bếp' };

function may(tra) {
  const document = dg.taiLieuGia(), m = { goi: [], den: [], td: [], lui: 0 };
  const c = { document, console, window: {}, setTimeout, S: { stack: [1, 2] }, h: x => String(x == null ? '' : x), money: x => String(x || 0), dmy: x => x, obDmy: x => x,
    soTien: Number, vgbKhop: () => true, locKhop: (a, b) => !a || a === b, locGon: ds => ds.map(x => x.html).join(''), ccHang: x => x, ccCho: x => x, ccLoi: x => x,
    ccNutChip: (a, t, n) => '<button ' + a + '>' + t + ' ' + n + '</button>', ccChip: (t, mau) => '<i class="' + mau + '">' + t + '</i>',
    ccGanBam: () => {}, kmHangChip: x => x, posChipNut: (a, t) => '<button ' + a + '>' + t + '</button>', toast: () => {}, busy: () => {},
    frame: (t, html, o) => { m.td.push(t); document.body.innerHTML = '<button id="vgbBack"></button>' + html + ((o || {}).footer || '');
      document.getElementById('vgbBack').onclick = () => { m.lui++; }; return document.body; },
    api: async (u, a) => { m.goi.push([u, a]); const r = tra[u.split('.').pop()]; if (r instanceof Error) throw r; return r || {}; },
    go: (fn, r) => { m.den.push([fn, r]); } };
  vm.createContext(c); vm.runInContext(doc('16-mua-hang.js'), c); vm.runInContext(doc('94-nhan-su-them.js'), c);
  c.ppGoiY = () => {}; c.ppGoiYHtml = () => '';
  m.c = c; m.chu = () => document.body.innerHTML; m.el = i => document.getElementById(i);
  m.cham = (thuoc, ma) => c.bdBam({ target: { closest: s => s === '[' + thuoc + ']' ? { getAttribute: () => ma } : null } });
  return m;
}

(async () => {
  let m = may({ ds: { thuong: 1, hom_nay: '2001-03-12', dong: [D, P] } });
  await m.c.scrBienDong();
  await m.cham('data-bdtt', '');
  assert(/data-bdloai="Phiếu thưởng">Phiếu thưởng 1</.test(m.chu()), 'có chip Phiếu thưởng đếm 1');
  assert(m.chu().includes('2 người · Phiếu thưởng') && m.chu().includes('300000 đ') && m.chu().includes('Cộng lương 03/2001'), 'dòng đủ số người, tiền, kỳ lương');
  await m.cham('data-bdmo', 'TTNB-THU');
  assert.strictEqual(m.den.length, 1, 'chạm dòng thì mở phiếu');
  await m.cham('data-bdloai', 'Phiếu phạt');
  assert(!m.chu().includes('300000'), 'lọc loại khác thì không còn phiếu thưởng');

  m = may({ ds: { thuong: 0, hom_nay: '2001-03-12', dong: [P] } });
  await m.c.scrBienDong();
  assert(!m.chu().includes('Phiếu thưởng'), 'quản lý không thấy chữ Phiếu thưởng nào');

  const CT = { name: 'TTNB-THU', la_thuong: 1, tien: 300000, trang_thai: 'Cho giam doc', duoc_duyet_buoc_nay: 1, cac_khoan: [{ noi_dung: 'Người Mẫu', so_tien: 300000 }] };
  m = may({ chi_tiet: CT });
  await m.c.ttnbCt('TTNB-THU', false, true);
  assert.deepStrictEqual([...new Set(m.td)], ['Phiếu thưởng'], 'không lúc nào hiện tên Phiếu thanh toán nội bộ');
  assert(m.chu().includes('Duyệt, cộng vào lương') && !m.chu().includes('Đối soát ngân hàng'), 'nút và khối đúng loại');
  m.el('ttnbVeDanhSach').onclick();
  assert.deepStrictEqual([m.lui, m.den.length], [1, 0], 'Quay lại về đúng màn vừa mở, không sang Thanh toán nội bộ');

  m = may({ chi_tiet: new Error('Thông tin lương, thưởng chỉ mở cho kế toán trưởng và giám đốc.') });
  await m.c.ttnbCt('TTNB-THU', false, true);
  assert(m.chu().includes('chỉ mở cho kế toán trưởng'), 'bị chặn thì nói rõ');

  m = may({ chi_tiet: Object.assign({}, CT, { la_thuong: 0, trang_thai: 'Cho ke toan' }) });
  await m.c.ttnbCt('TTNB-THU');
  assert(m.td.every(t => t === 'Phiếu thanh toán nội bộ') && m.chu().includes('Duyệt và chi'), 'phiếu chi thường giữ nguyên');
  console.log('DAT');
})().catch(e => { console.error(e); process.exit(1); });
