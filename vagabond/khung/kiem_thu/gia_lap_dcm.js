/* Chay THAT man Doi chieu hoa don mua (18-doi-chieu-may-in.js) trong node,
   voi API gia va DOM toi thieu, roi in HTML da ve ra stdout dang JSON.

   Vi sao khong do chuoi: nut "Gan ma hang" ton tai trong ma nguon suot mot
   tuan ma khong ai thay no, vi no nam trong mot nhanh dieu kien khac. Do
   chuoi thay nut, chay that moi thay nut co ve ra hay khong (#252, 10/09).

   Cach dung:
     node gia_lap_dcm.js <ket qua xem JSON> <ket qua so_sanh JSON>

   Khong tinh CSS, khong lam bang chung giao dien. Chi tra loi cau hoi: voi
   du lieu nay, man hinh CO ve ra nut/chu do hay khong. */

const fs = require('fs');
const path = require('path');
const vm = require('vm');

const xem = JSON.parse(process.argv[2]);
const soSanh = JSON.parse(process.argv[3]);
/* Tuy chon (v526): bam mot nut sau khi ve. argv[4] = id nut, argv[5] = JSON
   bien toan cuc dat truoc khi bam (vd dcmPhieu). Ghi lai ca tham so API. */
const bamNut = process.argv[4] || '';
const datTruoc = process.argv[5] ? JSON.parse(process.argv[5]) : {};

const goc = path.join(__dirname, '..', '..', 'public', 'js', 'bep');
const nen = fs.readFileSync(path.join(goc, '00-nen.js'), 'utf8');
const man = fs.readFileSync(path.join(goc, '18-doi-chieu-may-in.js'), 'utf8');

/* Chi lay ba ham thuan h/money/num tu 00-nen.js, khong nap ca tep. */
function cat(ten) {
  const m = nen.match(new RegExp('\\nfunction ' + ten + '\\([^\\n]*\\n'));
  if (!m) throw new Error('khong thay ' + ten);
  return m[0];
}

const ghi = { html: [], footer: [], api: [], api_args: [] };
const phanTu = {};
let khungMoi = null;
function taoEl(id) {
  return phanTu[id] || (phanTu[id] = { id: id, innerHTML: '', onclick: null, addEventListener: function () {} });
}
const ctx = {
  console: console, S: {user: 'thu@example.invalid'}, window: {}, location: {pathname: '/bep', search: ''},
  document: {
    addEventListener: function () {},
    getElementById: function (id) { return taoEl(id); },
    querySelectorAll: function () { return []; },
  },
  frame: function (title, body, opt) {
    ghi.html.push(body);
    if (opt && opt.footer) ghi.footer.push(opt.footer);
    return (khungMoi = { onclick: null, addEventListener: function () {} });
  },
  api: async function (method, args) {
    ghi.api.push(method);
    ghi.api_args.push({ m: method, a: args || {} });
    if (method === 'vagabond.doi_chieu_mua.noi_phieu') return { da_noi: 1, da_ghi_so: 0, con_lai: [], loi_nhan: 'Đã nối 1 dòng.' };
    /* v666: ca kiểm có thể đặt sẵn dòng hạch toán (tờ có dòng chi phí). */
    if (method === 'vagabond.hach_toan_thang.xem') return { name: xem.hd.name, dong: xem.ht_dong || [], ghi_so_duoc: 1, tong: 0 };
    if (method === 'vagabond.doi_chieu_mua.xem') return xem;
    if (method === 'vagabond.doi_chieu_mua.so_sanh') return soSanh;
    return {};
  },
  ngayNgan: function (s) { return String(s || ''); },
  busy: function () {}, toast: function () {}, baoTin: function () {},
  /* v666: bấm ghi sổ xong màn quay về danh sách; ghi lại việc quay về, không
     vẽ danh sách (cần cả bộ ô chọn ngày, ngoài phạm vi giả lập này). */
  go: function (f) { if (f && f.name === 'scrDoiChieuMua') { ghi.ve_danh_sach = 1; return; } f(); }, confirmSheet: async function () { return true; },
  sheet: function () {}, mfgPickItem: function () {},
  /* v666: màn Hạch toán vẽ ảnh món bằng hàm của tệp khác. */
  anhMon: function () { return ''; },
  setTimeout: setTimeout,
};
vm.createContext(ctx);
vm.runInContext(cat('h') + cat('money') + cat('num'), ctx);
vm.runInContext(fs.readFileSync(path.join(goc, '../app_bep.js'), 'utf8').match(/var TC_DU_PHONG = [^\n]+/)[0], ctx);
vm.runInContext(fs.readFileSync(path.join(goc, '02-trang-chu.js'), 'utf8'), ctx);
/* v1304: khối Đặt in dùng chung với màn đơn mua, lấy đúng hàm thật. */
vm.runInContext(fs.readFileSync(path.join(goc, '16-mua-hang.js'), 'utf8').match(/\nfunction vinKhoi\([\s\S]*?\n}\n/)[0], ctx);
vm.runInContext(man, ctx);

(async function () {
  await ctx.scrDcmXem(xem.hd.name);
  /* veSoSanh ve vao #dcmSs sau mot vong await. */
  await new Promise(function (r) { setTimeout(r, 20); });
  if (bamNut) {
    Object.keys(datTruoc).forEach(function (k) { vm.runInContext(k + ' = ' + JSON.stringify(datTruoc[k]) + ';', ctx); });
    /* v1012: nút trong bảng so sánh bắt bằng uỷ quyền, viết "data-abc=giá trị". */
    const uy = /^(data-[a-z]+)=(.*)$/.exec(bamNut);
    if (uy) {
      if (taoEl('dcmSs').innerHTML.indexOf(uy[1] + '="' + uy[2] + '"') < 0) throw new Error('man khong ve nut ' + bamNut);
      const o = { getAttribute: function (a) { return a === uy[1] ? uy[2] : null; } };
      await khungMoi.onclick({ target: { closest: function (c) { return c === '[' + uy[1] + ']' ? o : null; } } });
    } else {
    const nut = taoEl(bamNut);
    if (!nut.onclick) throw new Error('nut ' + bamNut + ' khong co onclick');
    await nut.onclick();
    }
    await new Promise(function (r) { setTimeout(r, 20); });
  }
  process.stdout.write(JSON.stringify({
    khung: ghi.html.join('\n'),
    so_sanh: taoEl('dcmSs').innerHTML,
    footer: ghi.footer.join('\n'),
    api: ghi.api,
    api_args: ghi.api_args,
    ve_danh_sach: ghi.ve_danh_sach || 0,
  }));
})().catch(function (e) { console.error(e && e.stack || e); process.exit(1); });
