/* v1334: ảnh nhẹ trên trang khách. Chạy phép vẽ thật của AnhMon và GoiYMua. */
import {AnhMon} from '../../../public/web_vue/banh/thanh-phan.js';
import {GoiYMua} from '../../../public/web_vue/banh/goi-y-mua.js';
const la = (ten, co, can) => { if (JSON.stringify(co) !== JSON.stringify(can)) throw new Error(ten + ': ' + JSON.stringify(co) + ' khác ' + JSON.stringify(can)); };
const hien = nhe => {
  const c = {src: '/files/g.jpg', nhe, alt: '', lazy: true, ...AnhMon.data()}, ra = [];
  for (let i = 0; i < 4; i++) { const v = AnhMon.render.call(c); ra.push(v.props.src); v.props.onError(); }
  return {c, ra};
};
const a = hien('/files/vgb_khach/n.webp');
la('nhẹ, gốc, rồi ảnh nền đứng yên', [a.ra[0], a.ra[1], a.ra[2] === a.ra[3], a.ra[2] !== a.ra[1]], ['/files/vgb_khach/n.webp', '/files/g.jpg', true, true]);
AnhMon.watch.src.call(a.c);
la('đổi món thì thử lại bản nhẹ', AnhMon.render.call(a.c).props.src, '/files/vgb_khach/n.webp');
const b = hien('');
la('không có bản nhẹ: gốc rồi nền', [b.ra[0], b.ra[1] !== b.ra[0], b.ra[1] === b.ra[2]], ['/files/g.jpg', true, true]);

const tim = (v, loai) => !v || typeof v !== 'object' ? null : v.type === loai ? v : (Array.isArray(v) ? v : Array.isArray(v.children) ? v.children : []).reduce((r, x) => r || tim(x, loai), null);
const mon = nhe => tim(GoiYMua.render.call({ds: [{ma: 'A', ten: 'A', anh: '/files/g.jpg', nhe, gia: 1000}], tieu: 'X'}), 'img').props;
const the = src => ({style: {}, src, getAttribute() { return this.src; }});
let p = mon('/n.webp'), e = the(p.src);
la('gợi ý dùng bản nhẹ', p.src, '/n.webp');
p.onError({target: e}); la('hỏng thì về gốc, chưa giấu', [e.src, e.style.display || ''], ['/files/g.jpg', '']);
p.onError({target: e}); la('gốc cũng hỏng thì giấu', e.style.display, 'none');
p = mon(''); e = the(p.src); la('không có bản nhẹ thì dùng gốc', p.src, '/files/g.jpg');
p.onError({target: e}); la('gốc hỏng thì giấu', e.style.display, 'none');
