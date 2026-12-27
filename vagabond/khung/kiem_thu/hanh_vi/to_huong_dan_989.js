/* v989: chạy THẬT màn 32-huong-dan.js, máy chủ giả.
   1. Nạp từ công thức gửi đúng Mẻ chuẩn đang gõ, nhận số đã nhân; huỷ thì không đổi gì; lỗi đơn vị hiện câu máy chủ.
   2. Dòng lệch tỷ lệ hiện sau khi lưu, đủ số đang ghi và số theo công thức.
   3. Hạn dùng từ tờ giấy: có câu báo kèm số tem đang in; Lưu phải hỏi, không đồng ý thì KHÔNG gọi máy chủ;
      đồng ý thì gửi da_soat_giay một lần, lần lưu sau không hỏi nữa. */
'use strict';
const fs = require('fs'), path = require('path'), vm = require('vm'), assert = require('assert');
const { taiLieuGia, ElementGia } = require('./dom_gia.js');
const DM = JSON.parse(fs.readFileSync(process.argv[2], 'utf8'));
const NGUON = fs.readFileSync(path.resolve(__dirname, '../../../public/js/bep/32-huong-dan.js'), 'utf8');
const document = taiLieuGia(), goi = [], hoi = [], tin = [];
let dongY = true, loiNap = null, choSoat = null;
const MAY = {
  'vagabond.huong_dan_che_bien.chi_tiet': () => ({
    name: 'HDCB-1', ma_mon: 'TP1', ten_mon: 'Bánh Mẫu', trang_thai: 'Nháp', phien_ban: 1, me_chuan: 6000, dvt_me: 'Gram',
    dinh_luong: [{ ma_hang: 'CU', ten: 'Dòng cũ', so_luong: 1, dvt: 'Gram' }], buoc: [], tieu_chi: [], dm: DM, cho_soat: choSoat,
    an_toan: { tt: { moc: 'ra_lo', bao_quan: 'mat', chang: { chinh: 48 } }, di_ung: { co: [], nguon: {}, chua_gan: [], la: [] } } }),
  'vagabond.huong_dan_che_bien.nap_cong_thuc': a => {
    if (loiNap) throw new Error(loiNap);
    return { bom: 'BOM-1', me_chuan: a.me_chuan, dvt_me: a.dvt_me, me_ct: 1000, dvt_ct: 'Gram', he_so: 6,
      dong: [{ ma_hang: 'DUONG', ten: 'Đường thử', so_luong: 480, dvt: 'Gram', tach_tu: '', ghi_chu: '' }] };
  },
  'vagabond.huong_dan_che_bien.luu': () => ({ name: 'HDCB-1', phien_ban: 2,
    lech_ct: [{ ten: 'Đường <thử>', co: 540, dung: 480, dvt: 'Gram', phan_tram: 12 }] })
};
const box = {
  document, console, Date, Math, JSON, Promise, Object, Array, String, Number, parseInt, setTimeout, clearTimeout,
  h: x => String(x == null ? '' : x).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;'),
  num: x => String(x), hasRole: r => r === 'Bếp phó', busy: () => {}, toast: s => tin.push(s), errMsg: e => e.message,
  confirmSheet: async (t, m, ok) => { hoi.push({ t, m, ok }); return dongY; },
  api: async (url, args) => { goi.push({ url, args }); if (!MAY[url]) throw Error('Máy chủ giả chưa có ' + url); return MAY[url](args); },
  frame: (t, html, o = {}) => {
    document.body.innerHTML = '';
    const b = new ElementGia('div'); b.setAttribute('id', 'vgbBody'); b.innerHTML = html + (o.footer || '');
    document.body.children.push(b); b.parentNode = document.body; return b;
  }
};
vm.createContext(box); vm.runInContext(NGUON, box);
const html = () => document.getElementById('vgbBody').innerHTML;
const nghi = async () => { for (let i = 0; i < 12; i++) await Promise.resolve(); await new Promise(r => setImmediate(r)); };
const lanLuu = () => goi.filter(x => x.url.endsWith('.luu'));

(async () => {
  await box.scrHuongDanSoan('TP1', 'Bánh Mẫu');
  assert(html().indexOf('chưa lên tem') < 0, 'không có tờ giấy chờ soát thì không báo');
  /* 1. Nạp theo mẻ */
  dongY = false; await box.hdNapTuBom(); await nghi();
  assert.strictEqual(box.hdE.dinh_luong[0].ma_hang, 'CU', 'huỷ thì giữ định lượng cũ');
  dongY = true; await box.hdNapTuBom(); await nghi();
  const nap = goi.filter(x => x.url.endsWith('nap_cong_thuc')).slice(-1)[0].args;
  assert.deepStrictEqual([nap.ma_mon, nap.me_chuan, nap.dvt_me], ['TP1', 6000, 'Gram']);
  assert.strictEqual(box.hdE.dinh_luong[0].so_luong, 480, 'số đã nhân theo mẻ');
  assert.strictEqual(box.hdE.bom_soan_theo, 'BOM-1');
  assert(/6000 Gram/.test(hoi[1].m) && /1000 Gram/.test(hoi[1].m), 'hộp hỏi nói rõ hai cỡ mẻ');
  loiNap = 'Mẻ chuẩn ghi bằng Gram, công thức tính theo Cái'; const truoc = hoi.length;
  await box.hdNapTuBom(); await nghi();
  assert.strictEqual(hoi.length, truoc, 'lỗi đơn vị thì không hỏi thay'); assert.strictEqual(tin.slice(-1)[0], loiNap);
  /* 2. Lưu thường: không hỏi, hiện dòng lệch */
  await box.hdLuu(); await nghi();
  assert.strictEqual(hoi.length, truoc, 'không có tờ giấy thì lưu không hỏi'); assert.strictEqual(lanLuu().length, 1);
  assert(html().indexOf('1 dòng lệch tỷ lệ công thức') >= 0 && html().indexOf('đang ghi 540, theo công thức 480 Gram (+12%)') >= 0, 'hiện dòng lệch');
  assert(html().indexOf('Đường &lt;thử&gt;') >= 0, 'tên được thoát');
  assert(/<details[^>]*><summary[^>]*min-height:44px[^>]*>[^<]*1 dòng lệch/.test(html()) && !/<details[^>]* open/.test(html()), 'cảnh báo lệch thu gọn một dòng, bấm mới mở (Codex #969)');
  /* 3. Tờ giấy chờ soát */
  choSoat = { gio: 72, bao_quan: 'BẢO QUẢN TỦ MÁT 2 - 4°C' };
  await box.scrHuongDanSoan('TP1', 'Bánh Mẫu');
  assert(html().indexOf('chưa lên tem. Tem đang in: 72 giờ, bảo quản tủ mát 2 - 4°C') >= 0, 'báo số tem đang in');
  dongY = false; await box.hdLuu(); await nghi();
  assert.strictEqual(lanLuu().length, 1, 'chưa đồng ý thì không lưu');
  assert(/Tem sẽ in 48 giờ, Tủ mát 2 - 4°C\. Trước đó: 72 giờ/.test(hoi.slice(-1)[0].m), hoi.slice(-1)[0].m);
  dongY = true; await box.hdLuu(); await nghi();
  assert.strictEqual(JSON.parse(lanLuu()[1].args.du_lieu).da_soat_giay, 1);
  assert(html().indexOf('chưa lên tem') < 0, 'soát xong hết câu báo');
  const h2 = hoi.length; await box.hdLuu(); await nghi();
  assert.strictEqual(hoi.length, h2, 'lần sau không hỏi'); assert(!JSON.parse(lanLuu()[2].args.du_lieu).da_soat_giay);
  console.log('PASS');
})().catch(e => { console.error(e); process.exit(1); });
