/* v1143: chạy THẬT vgbDocNhanHub, vgbTimNghiepVu của 02-trang-chu.js với ô đã có tên sẵn từ danh bạ quyền.
   node tim_madeleine_1143.js <02-trang-chu.js>. DOM giả chỉ đọc ba lớp h1, h2, hi. */
const fs = require('fs'), vm = require('vm');
const s = fs.readFileSync(process.argv[2], 'utf8');
function ham(ten) {
  const i = s.indexOf('\nfunction ' + ten + '('), j = s.indexOf('\n}\n', i);
  if (i < 0 || j < 0) throw new Error('không thấy hàm ' + ten);
  return s.slice(i, j + 3);
}
const the = s.match(/card\('💬', '([^']+)', '([^']+)', htk, 'HTK'\)/);
const document = { createElement: () => ({ innerHTML: '', querySelector(l) {
  const m = this.innerHTML.match(new RegExp('class="' + l.slice(1) + '">([^<]*)<'));
  return m ? { textContent: m[1] } : null;
} }) };
const html = (a, b) => '<div class="hub"><div class="hi">*</div><div class="h1">' + a + '</div><div class="h2">' + b + '</div></div>';
const g = { document, VGB_HUB: {
  HTK: { ten: the[1], html: html(the[1], the[2]) },
  QLDT: { ten: 'Đơn hàng Madeleine', html: html('Đơn hàng Madeleine', 'Mọi đơn của mọi nguồn') },
  LA: { html: html('Ô chưa có tên', 'mô tả') } } };
vm.createContext(g);
vm.runInContext(ham('vgbBoDau') + ham('vgbTimNghiepVu') + ham('vgbDocNhanHub') + 'vgbDocNhanHub();', g);
const ds = Object.keys(g.VGB_HUB).map(k => ({ k, ten: g.VGB_HUB[k].ten, mo: g.VGB_HUB[k].mo, phanHe: 'Bán hàng' }));
const tim = t => g.vgbTimNghiepVu(t, ds).map(x => x.k);
console.log(JSON.stringify({ cu: tim('chat tư vấn'), khong_dau: tim('chat tu van khach'), moi: tim('madeleine'), ten: g.VGB_HUB.LA.ten, ic: g.VGB_HUB.HTK.ic }));
