/* Ca kiểm HÀNH VI v878 (16/12/2026, anh Việt chọn kiểu A): khối Thông báo trên trang đặt
   bánh vẽ thành thẻ ảnh bánh + nút Đặt bánh. Chạy THẬT KhoiNoiDung, ThongBaoThe của
   web_vue/banh/noi-dung.js với Vue thật. Dữ liệu giả.

   Chạy: node vagabond/khung/kiem_thu/hanh_vi/thong_bao_the_878.mjs */
const KHO = new Map();
globalThis.localStorage = {getItem: k => (KHO.has(k) ? KHO.get(k) : null), setItem: (k, v) => KHO.set(k, String(v)), removeItem: k => KHO.delete(k)};

const {ND} = await import('../../../public/web_vue/kho/chu.js');
const {KhoiNoiDung} = await import('../../../public/web_vue/banh/noi-dung.js');

let dat = 0, hong = 0;
const loi = [];
async function ca(ten, ham) {
  try { await ham(); dat++; } catch (e) { hong++; loi.push(ten + '\n      ' + (e && e.stack ? e.stack.split('\n').slice(0, 3).join('\n      ') : e)); }
}
function la(ten, co, can) { const a = JSON.stringify(co), b = JSON.stringify(can); if (a !== b) throw new Error(ten + ': được ' + a + ', cần ' + b); }
function dung(ten, x) { if (!x) throw new Error(ten); }
function cay(v) {
  if (v == null || v === false) return null;
  if (Array.isArray(v)) return v.map(cay).filter(Boolean);
  if (typeof v !== 'object') return String(v);
  const con = typeof v.children === 'string' ? [v.children] : cay(v.children || []);
  return {the: typeof v.type === 'string' ? v.type : '', props: v.props || {}, con};
}
function tim(n, dk, ra = []) {
  if (!n || typeof n === 'string') return ra;
  if (Array.isArray(n)) { n.forEach(x => tim(x, dk, ra)); return ra; }
  if (dk(n)) ra.push(n);
  tim(n.con, dk, ra);
  return ra;
}
const chu = n => (typeof n === 'string' ? n : (n.con || []).map(chu).join(''));
const lop = (n, l) => String(n.props.class || '').split(' ').includes(l);
const ve = viTri => cay(KhoiNoiDung.render.call({viTri}));
const tb = (o = {}) => Object.assign({id: 'tb-noel', loai: 'thong_bao', vi_tri: 'dau_trang', hien: true, nhan: 'Mùa Giáng sinh', tieu_de: 'Bánh Giáng sinh',
  noi_dung: 'Panettone, Bûche de Noël. Số lượng có giới hạn.', anh: '/files/banh-gia.jpg', mo_ta_anh: 'Bánh khúc cây giả', nut: 'Đặt bánh ngay', lien_ket: '#/in-season'}, o);
function nap(khoi, xemThu) { ND.khoi = JSON.parse(JSON.stringify(khoi)); ND.xemThu = !!xemThu; KHO.clear(); }

await ca('Thẻ đủ: ảnh, nhãn, tiêu đề, câu phụ, nút là thẻ a mở đúng link; không còn vẽ kiểu khối cũ', async () => {
  nap([tb()]);
  const c = ve('dau_trang');
  const [s] = tim(c, n => lop(n, 'web-thong-the'));
  dung('có thẻ', !!s);
  la('data-khoi để trình biên tập chọn', s.props['data-khoi'], 'tb-noel');
  dung('không dùng lớp web-khoi cũ', tim(c, n => lop(n, 'web-khoi')).length === 0);
  const img = tim(c, n => n.the === 'img')[0];
  la('ảnh', [img.props.src, img.props.alt, img.props.loading], ['/files/banh-gia.jpg', 'Bánh khúc cây giả', 'eager']);
  la('nhãn', chu(tim(c, n => lop(n, 'tbt-nhan'))[0]), 'Mùa Giáng sinh');
  la('tiêu đề', chu(tim(c, n => lop(n, 'tbt-tieu-de'))[0]), 'Bánh Giáng sinh');
  dung('câu phụ', chu(tim(c, n => lop(n, 'tbt-doan'))[0]).includes('Bûche de Noël'));
  const nut = tim(c, n => lop(n, 'tbt-nut'))[0];
  la('nút', [nut.the, nut.props.href, chu(nut)], ['a', '#/in-season', 'Đặt bánh ngay']);
  dung('có hai ngôi sao trang trí ẩn với trình đọc màn hình', tim(c, n => lop(n, 'tbt-sao')).every(n => n.props['aria-hidden'] === 'true'));
});

await ca('Không có ảnh thì thẻ chỉ còn chữ; ảnh không an toàn bị bỏ; ảnh ở chỗ khác tải lười', async () => {
  nap([tb({anh: ''}), tb({id: 'x', anh: 'javascript:alert(1)'}), tb({id: 'y', vi_tri: 'cuoi_trang'})]);
  const a = ve('dau_trang');
  la('hai thẻ đầu trang', tim(a, n => lop(n, 'web-thong-the')).length, 2);
  la('không ảnh nào', tim(a, n => n.the === 'img').length, 0);
  dung('thẻ không ảnh không có lớp co-anh', tim(a, n => lop(n, 'tbt-the')).every(n => !lop(n, 'co-anh')));
  la('chỗ khác tải lười', tim(ve('cuoi_trang'), n => n.the === 'img')[0].props.loading, 'lazy');
});

await ca('Nút: link ngoài không an toàn thì chỉ còn chữ; không có chữ nút thì không vẽ nút; khối tắt thì không vẽ', async () => {
  nap([tb({lien_ket: 'javascript:alert(1)'})]);
  const n = tim(ve('dau_trang'), x => lop(x, 'tbt-nut'))[0];
  la('nút không phải thẻ a', [n.the, n.props.href], ['span', undefined]);
  nap([tb({nut: ''})]);
  la('không có nút', tim(ve('dau_trang'), x => lop(x, 'tbt-nut')).length, 0);
  nap([tb({hien: false})]);
  la('khối tắt', tim(ve('dau_trang'), x => lop(x, 'web-thong-the')).length, 0);
});

await ca('Xem thử trong trình biên tập: bấm thẻ chọn khối, nút không mở trang', async () => {
  nap([tb()], true);
  const c = ve('dau_trang');
  const [s] = tim(c, n => lop(n, 'web-thong-the'));
  dung('có trình xử lý bấm', typeof s.props.onClick === 'function');
  const nut = tim(c, n => lop(n, 'tbt-nut'))[0];
  la('nút là span khi xem thử', [nut.the, nut.props.href], ['span', undefined]);
});

await ca('Chữ người soạn luôn là chữ (không chèn mã)', async () => {
  nap([tb({tieu_de: '<img src=x onerror=alert(1)>'})]);
  const t = tim(ve('dau_trang'), n => lop(n, 'tbt-tieu-de'))[0];
  la('là chuỗi thường', t.con, ['<img src=x onerror=alert(1)>']);
});

console.log('thong_bao_the_878: ' + dat + ' ca đạt, ' + hong + ' ca hỏng');
if (hong) { console.error(loi.join('\n')); process.exit(1); }
