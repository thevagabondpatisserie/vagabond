/* v930 Hướng dẫn chế biến, phần hạn dùng, bảo quản, dị ứng (Codex #914): chạy
   THẬT màn 32-huong-dan.js trong node, máy chủ giả, không dò chuỗi mã nguồn.
   Chốt:
     1. Mỗi nhóm một dòng; bấm dòng mới xổ chip; chọn một xong tự gộp, dòng
        tóm tắt đổi theo lựa chọn.
     2. Chip Khác: số giờ tự gõ, chữ bảo quản Khác, chữ lẫn vết Khác vào đúng
        ô an_toan.khac / an_toan.chang, chip trong danh mục không còn sáng.
     3. Gắn nhãn dị ứng: hộp liệt kê mọi nguyên liệu, chưa gắn lên đầu; bấm
        chip rồi Lưu nhãn gửi đúng nhãn; đủ nhãn vẫn mở lại để sửa nhãn đã
        gắn (bỏ nhãn sai thì gửi danh sách rỗng).
     4. Tiêu chí QC: chữ xử lý cũ ngoài danh mục vào ô Khác, bấm chip không
        làm mất; gửi xu_ly_chon và xu_ly_khac.
     5. Lưu rồi mở lại: màn hiện đúng lựa chọn đã lưu.
   Danh mục (argv[2]) do ca Python sinh từ an_toan_mon.danh_muc(); dữ liệu
   gửi lưu in ra dòng cuối để ca Python đưa qua cửa kiểm thật chuan_hoa. */
'use strict';
const fs = require('fs'), path = require('path'), vm = require('vm'), assert = require('assert');
const { taiLieuGia, ElementGia } = require('./dom_gia.js');
const DM = JSON.parse(fs.readFileSync(process.argv[2], 'utf8'));
const NGUON = fs.readFileSync(path.resolve(__dirname, '../../../public/js/bep/32-huong-dan.js'), 'utf8');

const document = taiLieuGia(), calls = [];
let luuCuoi = null, nhanNl = { NL1: null, NL2: null, NL3: ['gluten'] };
const TEN = { NL1: 'Bơ lạt Mẫu', NL2: 'Đường Mẫu', NL3: 'Bột mì Mẫu' };

function diUng() {
  const la = Object.keys(nhanNl).map(m => ({ ma: m, ten: TEN[m], nhan: nhanNl[m], goi_y: m === 'NL1' ? ['sua'] : [] }));
  la.sort((a, b) => (a.nhan !== null) - (b.nhan !== null) || a.ten.localeCompare(b.ten));
  const co = [], nguon = {};
  la.forEach(x => (x.nhan || []).forEach(g => { if (co.indexOf(g) < 0) co.push(g); (nguon[g] = nguon[g] || []).push(x.ten); }));
  return { co, nguon, chua_gan: la.filter(x => x.nhan === null).map(x => ({ ma: x.ma, ten: x.ten, goi_y: x.goi_y })), la, co_cong_thuc: 1 };
}

const MAY = {
  'vagabond.huong_dan_che_bien.chi_tiet': () => {
    const d = luuCuoi ? Object.assign({}, luuCuoi) : {
      name: 'HDCB-1', ma_mon: 'TP1', ten_mon: 'Bánh Mẫu', trang_thai: 'Nháp', phien_ban: 1,
      dinh_luong: [], buoc: [], tieu_chi: [{ tieu_chi: 'Màu vỏ', xu_ly: 'đổ bỏ, Làm lại' }]
    };
    const tt = luuCuoi ? luuCuoi.an_toan : {}, nhom = luuCuoi ? '' : 'Canelé Mẫu';
    delete d.an_toan;
    return Object.assign(d, { dm: DM, an_toan: { tt, di_ung: diUng(), nhom_chuan: nhom } });
  },
  'vagabond.huong_dan_che_bien.luu_nhan_nl': a => {
    const n = JSON.parse(a.nhan);
    Object.keys(n).forEach(m => { nhanNl[m] = n[m]; });
    return { ok: 1, so_ma: Object.keys(n).length, di_ung: diUng() };
  },
  'vagabond.huong_dan_che_bien.luu': a => { luuCuoi = JSON.parse(a.du_lieu); luuCuoi.phien_ban = 2; return { name: 'HDCB-1', phien_ban: 2 }; }
};

const box = {
  document, console, Date, Math, JSON, Promise, Object, Array, String, Number, parseInt, setTimeout, clearTimeout,
  h: x => String(x == null ? '' : x).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;'),
  hasRole: r => r === 'Bếp phó', busy: () => {}, toast: () => {}, errMsg: e => e.message,
  api: async (url, args) => { calls.push({ url, args }); if (!MAY[url]) throw Error('Máy chủ giả chưa có ' + url); return MAY[url](args); },
  frame: (t, html, o = {}) => {
    document.body.innerHTML = '';
    const b = new ElementGia('div'); b.setAttribute('id', 'vgbBody'); b.innerHTML = html + (o.footer || '');
    document.body.children.push(b); b.parentNode = document.body; return b;
  }
};
vm.createContext(box);
vm.runInContext(NGUON, box);

const than = () => document.getElementById('vgbBody');
const bam = sel => { const el = than().querySelector(sel); assert(el, 'không thấy ' + sel); than().onclick({ target: el }); return el; };
const tom = khoa => { const d = than().querySelector('[data-hdmo="' + khoa + '"]'); assert(d, 'không thấy dòng ' + khoa); return d.querySelector('.hd-gon-tom').innerHTML; };
const go = (sel, v) => { const o = than().querySelector(sel); assert(o, 'không thấy ô ' + sel); o.value = v; o.oninput(); };
const on = sel => { const el = than().querySelector(sel); return !!el && /(^| )on( |$)/.test(el.getAttribute('class') || ''); };
const nghi = async () => { for (let i = 0; i < 8; i++) await Promise.resolve(); await new Promise(r => setImmediate(r)); };
function sheet() { return document.body.children.filter(c => (c.getAttribute('class') || '') === 'sh').slice(-1)[0]; }

(async () => {
  await box.scrHuongDanSoan('TP1', 'Bánh Mẫu');
  const at = () => box.hdE.an_toan;

  assert(than().querySelector('#hdDeXuat').innerHTML.indexOf('theo nhóm Canelé Mẫu') > 0, 'v1390: số của hệ thống phải ghi rõ là đề xuất');

  /* 1. Gộp một dòng */
  assert(!than().querySelector('[data-atmoc]'), 'chưa bấm thì chip mốc chưa xổ');
  assert.strictEqual(tom('moc'), 'Chưa chọn');
  bam('[data-hdmo="moc"]');
  assert(than().querySelector('[data-atmoc="ra_lo"]'), 'bấm dòng thì xổ chip');
  bam('[data-atmoc="ra_lo"]');
  assert.strictEqual(at().moc, 'ra_lo');
  assert(!than().querySelector('[data-atmoc]'), 'chọn xong tự gộp');
  assert.strictEqual(tom('moc'), 'Ra lò');
  bam('[data-hdmo="c_chinh"]'); bam('[data-atc="chinh"][data-atv="72"]');
  assert.strictEqual(at().chang.chinh, 72);
  assert.strictEqual(tom('c_chinh'), '72 giờ (3 ngày)');

  /* 2. Khác */
  bam('[data-hdmo="c_trung_bay"]'); bam('[data-atc="trung_bay"][data-atv="4"]');
  bam('[data-hdmo="c_trung_bay"]'); bam('[data-atgk="trung_bay"]');
  assert.strictEqual(at().chang.trung_bay, null, 'mở Khác thì bỏ chip 4 giờ đang chọn');
  go('[data-khacgio="trung_bay"]', '5');
  assert.strictEqual(at().chang.trung_bay, 5);
  assert(!on('[data-atc="trung_bay"][data-atv="4"]'), 'chip 4 giờ không còn sáng');
  bam('[data-hdmo="bao_quan"]'); bam('[data-atbq="khac"]');
  go('[data-khac="bao_quan"]', 'Tủ 10°C, tránh gió');
  assert.strictEqual(at().bao_quan, 'khac');
  assert.strictEqual(at().khac.bao_quan, 'Tủ 10°C, tránh gió');
  assert.strictEqual(tom('bao_quan'), 'Tủ 10°C, tránh gió', 'dòng tóm tắt đổi theo chữ đang gõ');
  bam('[data-hdmo="vet"]'); bam('[data-atkn="vet"]'); go('[data-khac="vet"]', 'Hạt thông');
  assert.strictEqual(at().khac.vet, 'Hạt thông');

  /* 3. Gắn nhãn, rồi sửa lại nhãn đã gắn */
  assert(than().querySelector('#hdGanNhan').innerHTML.indexOf('(2)') >= 0, 'nút báo 2 nguyên liệu chưa gắn');
  bam('#hdGanNhan');
  let sh = sheet();
  const the = sh.querySelectorAll('[data-gn][data-gg="gluten"]').map(x => x.getAttribute('data-gn'));
  assert.deepStrictEqual(the.filter((x, i) => the.indexOf(x) === i), ['NL1', 'NL2', 'NL3'], 'mọi nguyên liệu, chưa gắn lên đầu');
  assert(/ on/.test(sh.querySelector('[data-gn="NL1"][data-gg="sua"]').getAttribute('class')), 'chưa gắn thì tô sẵn gợi ý');
  sh.onclick({ target: sh.querySelector('[data-gn="NL2"][data-gg="trung"]') });
  sh = sheet();
  sh.onclick({ target: sh.querySelector('#hdLuuNhan') });
  await nghi();
  let gui = JSON.parse(calls.filter(c => c.url.endsWith('luu_nhan_nl')).slice(-1)[0].args.nhan);
  assert.deepStrictEqual(gui, { NL1: ['sua'], NL2: ['trung'], NL3: ['gluten'] });
  assert(!than().querySelector('.hd-canh'), 'đủ nhãn thì hết cảnh báo');
  assert(than().querySelector('#hdGanNhan').innerHTML.indexOf('Xem, sửa nhãn 3') >= 0, 'đủ nhãn vẫn có nút mở lại');
  bam('#hdGanNhan');
  sh = sheet();
  assert(/ on/.test(sh.querySelector('[data-gn="NL3"][data-gg="gluten"]').getAttribute('class')), 'mở lại thấy nhãn đang lưu');
  sh.onclick({ target: sh.querySelector('[data-gn="NL3"][data-gg="gluten"]') });
  sh = sheet();
  sh.onclick({ target: sh.querySelector('#hdLuuNhan') });
  await nghi();
  gui = JSON.parse(calls.filter(c => c.url.endsWith('luu_nhan_nl')).slice(-1)[0].args.nhan);
  assert.deepStrictEqual(gui.NL3, [], 'bỏ nhãn sai gửi danh sách rỗng (đã xác nhận không có)');

  /* 4. Tiêu chí QC: chữ cũ vào Khác, không mất khi bấm chip */
  bam('[data-hdmo="xl_0"]');
  assert.strictEqual(than().querySelector('[data-k="xu_ly_khac"]').value, 'đổ bỏ');
  bam('[data-xl="Báo bếp trưởng"]');
  const r0 = box.hdE.tieu_chi[0];
  assert.strictEqual(JSON.stringify(r0.xu_ly_chon), JSON.stringify(['Làm lại', 'Báo bếp trưởng']));
  assert.strictEqual(r0.xu_ly, 'Làm lại, Báo bếp trưởng, đổ bỏ');

  /* 5. Lưu rồi mở lại */
  document.getElementById('hdLuu').onclick(); await nghi();
  const daGui = JSON.parse(calls.filter(c => c.url.endsWith('.luu')).slice(-1)[0].args.du_lieu);
  await box.scrHuongDanSoan('TP1', 'Bánh Mẫu');
  assert.strictEqual(tom('moc'), 'Ra lò');
  assert.strictEqual(tom('c_trung_bay'), '5 giờ');
  assert.strictEqual(tom('bao_quan'), 'Tủ 10°C, tránh gió');
  assert.strictEqual(tom('vet'), 'Hạt thông');
  console.log('PASS huong dan an toan: gop dong, Khac, gan va sua nhan, QC, luu mo lai');
  console.log(JSON.stringify({ an_toan: daGui.an_toan, tieu_chi: daGui.tieu_chi }));
})().catch(e => { console.error(e); process.exit(1); });
