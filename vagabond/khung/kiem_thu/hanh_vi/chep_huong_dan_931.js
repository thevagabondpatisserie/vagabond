/* v931 Chép hướng dẫn chế biến từ món khác (anh Việt 21/12/2026 chọn "Chép từ
   món khác"). Chạy THẬT 32-huong-dan.js trong node, máy chủ giả. Chốt:
     1. Nút Chép từ món khác mở hộp: danh sách món đã soạn (trừ chính món này),
        có ảnh món, ô tìm lọc theo chữ; chưa chọn món thì nút Chép tắt.
     2. Bỏ tích một phần thì không xin phần đó; món này đang có bước thì hỏi
        lại trước khi thay; bấm Huỷ thì không chép gì.
     3. Chép xong: bước, thời gian, hạn dùng đổi theo món nguồn; tiêu chí QC,
        định lượng, lẫn vết, ăn kiêng của món này giữ nguyên; KHÔNG tự lưu.
     4. Ba trạng thái phụ: đang tải, rỗng, lỗi có câu chữ.
   Dữ liệu gửi lưu in ra dòng cuối để ca Python đưa qua chuan_hoa. */
'use strict';
const fs = require('fs'), path = require('path'), vm = require('vm'), assert = require('assert');
const { taiLieuGia, ElementGia } = require('./dom_gia.js');
const DM = JSON.parse(fs.readFileSync(process.argv[2], 'utf8'));
const BEP = path.resolve(__dirname, '../../../public/js/bep');
const NGUON = fs.readFileSync(path.join(BEP, '32-huong-dan.js'), 'utf8');
const NEN = fs.readFileSync(path.join(BEP, '00-nen.js'), 'utf8');
function layHam(src, ten) {
  const dau = src.indexOf('function ' + ten + '(');
  assert(dau >= 0, 'không thấy hàm ' + ten);
  let sau = 0;
  for (let j = src.indexOf('{', dau); j < src.length; j++) {
    if (src[j] === '{') sau++;
    else if (src[j] === '}' && !--sau) return src.slice(dau, j + 1);
  }
}

const document = taiLieuGia(), calls = [];
let luuCuoi = null, hoi = [], traLoiHoi = true, nguonLoi = null, nguonDs = null;
// Danh sách phần lấy từ máy chủ thật (ca Python ghi vào argv[3]) để ô "sẽ thay" là một nguồn.
const PHAN = JSON.parse(fs.readFileSync(process.argv[3], 'utf8'));
const ngayTruoc = n => { const d = new Date(Date.now() - n * 86400000); return d.toISOString().slice(0, 19).replace('T', ' '); };
const DS = [
  { name: 'HDCB-A', ma_mon: 'TP1', ten_mon: 'Bánh Su Mẫu', nhom_mon: 'Bánh su', trang_thai: 'Đang dùng', modified: ngayTruoc(2), anh: '/files/su.jpg', so_buoc: 2, so_tieu_chi: 1 },
  { name: 'HDCB-B', ma_mon: 'TP3', ten_mon: 'Tart Chanh Mẫu', nhom_mon: 'Tart', trang_thai: 'Nháp', modified: ngayTruoc(40), anh: '', so_buoc: 5, so_tieu_chi: 0 }
];
// 9 nguồn để kiểm ba hàng chip (2b.3: từ 8 lựa chọn phải có bộ lọc).
const DS9 = DS.concat([3, 4, 5, 6, 7, 8, 9].map(i => ({ name: 'HDCB-' + i, ma_mon: 'TP' + (10 + i), ten_mon: 'Bánh Mẫu ' + i,
  nhom_mon: i % 2 ? 'Bánh su' : 'Cake', trang_thai: i < 6 ? 'Đang dùng' : (i < 9 ? 'Nháp' : 'Ngừng dùng'), modified: ngayTruoc(i * 15), anh: '', so_buoc: 1, so_tieu_chi: 0 })));
let chiTiet = null;
const MAY = {
  'vagabond.huong_dan_che_bien.chi_tiet': () => chiTiet ? JSON.parse(JSON.stringify(chiTiet)) : ({
    name: 'HDCB-2', ma_mon: 'TP2', ten_mon: 'Bánh Su Trà Xanh Mẫu', trang_thai: 'Nháp', phien_ban: 1,
    dinh_luong: [{ ten: 'Bột mì Mẫu', so_luong: 100, dvt: 'Gram' }],
    buoc: [{ cong_doan: 'Bước cũ', mo_ta: 'cũ' }], tieu_chi: [{ tieu_chi: 'Màu vỏ', xu_ly: 'Làm lại' }],
    dm: DM, an_toan: { tt: { vet: ['sua'], an_kieng: ['chay'], khac: { vet: 'Hạt thông' }, chang: {} },
      di_ung: { co: [], nguon: {}, chua_gan: [], la: [], co_cong_thuc: 1 } }
  }),
  'vagabond.huong_dan_che_bien.nguon_chep': () => { if (nguonLoi) throw Error(nguonLoi); return { ds: nguonDs || DS, phan: PHAN }; },
  'vagabond.huong_dan_che_bien.lay_ban_chep': a => ({
    ten_nguon: 'Bánh Su Mẫu',
    buoc: [{ cong_doan: 'Nấu choux', mo_ta: 'Nấu bột' }, { cong_doan: 'Nướng', mo_ta: '170 độ', nhiet_do: '170 độ C' }],
    tg_chuan_bi: 15, tg_lam: 30, tg_nghi: 0, dung_cu: 'Túi bắt kem',
    an_toan: { moc: 'ra_lo', chang: { chinh: 48, trung_bay: 4 }, bao_quan: 'mat', dung: [], khach: [], khac: {} }
  }),
  'vagabond.huong_dan_che_bien.luu': a => { luuCuoi = JSON.parse(a.du_lieu); return { name: 'HDCB-2', phien_ban: 2 }; }
};

const box = {
  document, console, Date, Math, JSON, Promise, Object, Array, String, Number, RegExp, parseInt, setTimeout, clearTimeout,
  h: x => String(x == null ? '' : x).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;'),
  hasRole: r => r === 'Bếp phó', busy: () => {}, toast: () => {}, errMsg: e => e.message,
  anhMon: u => u ? '<img class="imm" src="' + u + '">' : '<div class="imm immp">🍰</div>',
  confirmSheet: async (t, m) => { hoi.push(t + ' | ' + m); return traLoiHoi; },
  api: async (url, args) => { calls.push({ url, args }); if (!MAY[url]) throw Error('Máy chủ giả chưa có ' + url); return MAY[url](args); },
  frame: (t, html, o = {}) => {
    document.body.innerHTML = '';
    const b = new ElementGia('div'); b.setAttribute('id', 'vgbBody'); b.innerHTML = html + (o.footer || '');
    document.body.children.push(b); b.parentNode = document.body; return b;
  }
};
vm.createContext(box);
vm.runInContext(layHam(NEN, 'vgbChuan') + '\n' + layHam(NEN, 'vgbKhop'), box);
vm.runInContext(NGUON, box);

const than = () => document.getElementById('vgbBody');
const nghi = async () => { for (let i = 0; i < 8; i++) await Promise.resolve(); await new Promise(r => setImmediate(r)); };
const sheet = () => document.body.children.filter(c => (c.getAttribute('class') || '') === 'sh').slice(-1)[0];
const bamSh = sel => { const sh = sheet(); const el = sh.querySelector(sel); assert(el, 'hộp không có ' + sel); return sh.onclick({ target: el }); };
const dongSheet = () => { const sh = sheet(); if (sh) sh.onclick({ target: sh }); };
const goi = u => calls.filter(c => c.url.endsWith(u));

(async () => {
  await box.scrHuongDanSoan('TP2', 'Bánh Su Trà Xanh Mẫu');
  const nut = than().querySelector('#hdChep');
  assert(nut, 'Bếp phó thấy nút Chép từ món khác');

  /* 4a. Lỗi và rỗng có câu chữ */
  nguonLoi = 'Mất mạng giả';
  await nut.onclick(); await nghi();
  assert(/Mất mạng giả/.test(sheet().innerHTML), 'hộp báo lỗi bằng chữ');
  dongSheet(); assert(!sheet(), 'chạm ngoài hộp là đóng');
  nguonLoi = null; nguonDs = [];
  await nut.onclick(); await nghi();
  assert(/Chưa có hướng dẫn của món nào khác/.test(sheet().innerHTML), 'hộp rỗng có câu chữ');
  dongSheet(); nguonDs = null;

  /* 1. Danh sách, ảnh, tìm, nút tắt khi chưa chọn */
  const dangMo = nut.onclick();
  assert(/Đang tải/.test(sheet().innerHTML), 'đang tải có câu chữ');
  await dangMo; await nghi();
  assert.strictEqual(goi('.nguon_chep').slice(-1)[0].args.ma_mon, 'TP2', 'xin nguồn trừ chính món này');
  let sh = sheet();
  assert.strictEqual(sh.querySelectorAll('[data-cn]').length, 2);
  assert(/\/files\/su\.jpg/.test(sh.innerHTML), 'có ảnh món nguồn');
  assert(sh.querySelector('#hdChepGo').hasAttribute('disabled'), 'chưa chọn món thì nút Chép tắt');
  const tim = sh.querySelector('#hdChepTim'); tim.value = 'tart'; tim.oninput();
  assert.deepStrictEqual(sh.querySelectorAll('[data-cn]').map(x => x.getAttribute('data-cn')), ['HDCB-B'], 'tìm không dấu ra đúng món');
  tim.value = ''; tim.oninput();
  await bamSh('[data-cn="HDCB-A"]');
  sh = sheet();
  assert(!sh.querySelector('#hdChepGo').hasAttribute('disabled'), 'chọn món thì nút Chép bật');
  assert(/Chép 3 phần/.test(sh.querySelector('#hdChepGo').innerHTML), 'mặc định tích đủ 3 phần');

  /* 2. Bỏ tích Tiêu chí QC; bấm Huỷ ở câu hỏi thì không chép */
  await bamSh('[data-cp="tieu_chi"]');
  assert(/Chép 2 phần/.test(sheet().querySelector('#hdChepGo').innerHTML));
  traLoiHoi = false;
  await bamSh('#hdChepGo'); await nghi();
  assert.strictEqual(hoi.length, 1, 'món này đang có bước thì hỏi lại');
  assert(/Các bước làm/.test(hoi[0]) && !/Tiêu chí QC/.test(hoi[0]), 'câu hỏi nói đúng phần sẽ thay: ' + hoi[0]);
  assert.strictEqual(goi('.lay_ban_chep').length, 0, 'Huỷ thì không chép');
  assert.strictEqual(box.hdE.buoc[0].cong_doan, 'Bước cũ');

  /* 3. Đồng ý: chép đúng phần, giữ phần riêng của món, không tự lưu */
  traLoiHoi = true;
  await bamSh('#hdChepGo'); await nghi();
  const xin = goi('.lay_ban_chep');
  assert.strictEqual(xin.length, 1);
  assert.deepStrictEqual(JSON.parse(xin[0].args.phan), ['buoc', 'an_toan']);
  assert.strictEqual(xin[0].args.nguon, 'HDCB-A');
  assert(!sheet(), 'chép xong đóng hộp');
  const e = box.hdE;
  assert.deepStrictEqual(e.buoc.map(b => b.cong_doan), ['Nấu choux', 'Nướng']);
  assert.strictEqual(e.tg_lam, 30);
  assert.strictEqual(e.tieu_chi[0].tieu_chi, 'Màu vỏ', 'không tích QC thì giữ QC');
  assert.strictEqual(e.dinh_luong.length, 1, 'định lượng giữ của món này');
  assert.strictEqual(e.an_toan.moc, 'ra_lo');
  assert.strictEqual(e.an_toan.chang.chinh, 48);
  assert.deepStrictEqual(JSON.parse(JSON.stringify([e.an_toan.vet, e.an_toan.an_kieng, e.an_toan.khac.vet])), [['sua'], ['chay'], 'Hạt thông'], 'lẫn vết, ăn kiêng giữ của món này');
  assert.strictEqual(goi('.luu').length, 0, 'chép xong chưa lưu');
  assert(/Nấu choux/.test(than().innerHTML), 'màn vẽ lại với bước đã chép');

  /* Lưu như thường */
  than().querySelector('#hdLuu').onclick(); await nghi();
  assert(luuCuoi, 'bấm Lưu thì gửi');
  /* 5. Codex #916 P1 2b.3: từ 8 nguồn có ba hàng chip; đếm đúng; lọc đúng */
  nguonDs = DS9;
  await than().querySelector('#hdChep').onclick(); await nghi();
  sh = sheet();
  const soDong = () => sheet().querySelectorAll('[data-cn]').length;
  assert.strictEqual(soDong(), 9);
  const chu = sel => sheet().querySelector(sel).innerHTML;
  assert(/Tất cả 9/.test(chu('[data-clt=""]')) && /Đang dùng 4/.test(chu('[data-clt="Đang dùng"]')) && /Nháp 4/.test(chu('[data-clt="Nháp"]')) && /Ngừng dùng 1/.test(chu('[data-clt="Ngừng dùng"]')), 'chip trạng thái có đếm');
  await bamSh('[data-clt="Đang dùng"]'); assert.strictEqual(soDong(), 4, 'lọc Đang dùng');
  await bamSh('[data-cln="Cake"]'); assert.strictEqual(soDong(), 1, 'lọc nhóm Cake + Đang dùng (chỉ Bánh Mẫu 4)');
  assert(/Tất cả 3/.test(chu('[data-clt=""]')), 'đếm trạng thái theo nhóm đang chọn');
  await bamSh('[data-clt=""]'); await bamSh('[data-cln=""]');
  await bamSh('[data-clg="30"]'); assert.strictEqual(soDong(), 1, 'trong 30 ngày chỉ còn món sửa 2 ngày trước');
  dongSheet(); nguonDs = null;

  /* 6. Codex #916 P1 2b.17: giải thích gọn một dòng, nằm DƯỚI nút Chép, bấm mới mở */
  await than().querySelector('#hdChep').onclick(); await nghi();
  let html = sheet().innerHTML;
  assert(html.indexOf('data-cgiai') > html.indexOf('id="hdChepGo"'), 'giải thích nằm dưới nút Chép');
  assert(!/Mốc tính hạn/.test(html), 'chưa bấm thì chưa hiện giải thích dài');
  await bamSh('[data-cgiai]'); assert(/Mốc tính hạn/.test(sheet().innerHTML), 'bấm thì mở');
  dongSheet();

  /* 7. Codex #916 P2: món đích chưa có bước, mốc, bảo quản nhưng đã gõ thời gian,
        dụng cụ, số giờ: vẫn hỏi lại trước khi thay */
  chiTiet = MAY['vagabond.huong_dan_che_bien.chi_tiet']();
  chiTiet = Object.assign(JSON.parse(JSON.stringify(chiTiet)), { buoc: [], tieu_chi: [], tg_lam: 45, dung_cu: 'Khuôn 18cm' });
  chiTiet.an_toan.tt = { chang: { chinh: 72 }, vet: ['sua'] };
  chiTiet.dm = DM;
  await box.scrHuongDanSoan('TP2', 'Bánh Su Trà Xanh Mẫu');
  hoi = []; traLoiHoi = false;
  await than().querySelector('#hdChep').onclick(); await nghi();
  await bamSh('[data-cn="HDCB-A"]');
  await bamSh('#hdChepGo'); await nghi();
  assert.strictEqual(hoi.length, 1, 'có thời gian, dụng cụ, số giờ thì phải hỏi');
  assert(/Các bước làm/.test(hoi[0]) && /Hạn dùng, bảo quản/.test(hoi[0]) && !/Tiêu chí QC/.test(hoi[0]), hoi[0]);
  assert.strictEqual(box.hdE.tg_lam, 45, 'Huỷ thì giữ thời gian');
  dongSheet();
  // Chỉ có lẫn vết (giữ của món này) thì phần hạn dùng không tính là sẽ thay.
  chiTiet.tg_lam = null; chiTiet.dung_cu = ''; chiTiet.an_toan.tt = { chang: {}, vet: ['sua'], khac: { vet: 'Hạt thông' } };
  await box.scrHuongDanSoan('TP2', 'Bánh Su Trà Xanh Mẫu');
  hoi = []; traLoiHoi = true;
  await than().querySelector('#hdChep').onclick(); await nghi();
  await bamSh('[data-cn="HDCB-A"]');
  await bamSh('#hdChepGo'); await nghi();
  assert.strictEqual(hoi.length, 0, 'chỉ có lẫn vết thì không hỏi (không bị thay)');
  chiTiet = null;

  console.log('PASS chep huong dan: hop chon co anh, tim, ba hang chip loc co dem, giai thich gon duoi nut, hoi lai khi thay moi o, huy, chep dung phan, giu phan rieng, khong tu luu, ba trang thai phu');
  console.log(JSON.stringify({ an_toan: luuCuoi.an_toan, buoc: luuCuoi.buoc, tieu_chi: luuCuoi.tieu_chi }));
})().catch(e => { console.error(e); process.exitCode = 1; });
