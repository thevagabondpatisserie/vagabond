/* Ca kiểm HÀNH VI v821 (15/12/2026): banner chữ "Mời vào Club" trên trang đặt bánh và
   phép kiểm ngày sinh ở giỏ hàng.

   Khối đi qua ĐÚNG cửa máy chủ: python3 chạy noi_dung_web.chuan_hoa (Frappe giả); chạy
   THẬT KhoiNoiDung, BannerMoiClub của web_vue/banh/noi-dung.js với Vue thật, và
   loiSinhNhat của web_vue/kho/thuan.js. Bộ nhớ trình duyệt là bản giả trong node.

   Chạy: node vagabond/khung/kiem_thu/hanh_vi/moi_club_821.mjs */
import {execFileSync} from 'node:child_process';
import {fileURLToPath} from 'node:url';
import path from 'node:path';

const KHO = new Map();
globalThis.localStorage = {getItem: k => (KHO.has(k) ? KHO.get(k) : null), setItem: (k, v) => KHO.set(k, String(v)), removeItem: k => KHO.delete(k)};

const {ND} = await import('../../../public/web_vue/kho/chu.js');
const {KhoiNoiDung, ngayVN, moiClubDaAn, MOI_CLUB_AN, HO_SO_DU, MOI_CLUB_AN_NGAY} = await import('../../../public/web_vue/banh/noi-dung.js');
const {loiSinhNhat} = await import('../../../public/web_vue/kho/thuan.js');
const {nextTick} = await import('../../../public/web_vue/lib/vue.esm-browser.prod.js');

const GOC = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..', '..', '..', '..');
const HN = ngayVN();
const MAY = JSON.parse(execFileSync('python3', ['-B', '-c', `
import copy, datetime, json, sys
sys.path.insert(0, sys.argv[1])
from vagabond.khung.kiem_thu import nen
nen.gia_lap()
from vagabond import noi_dung_web as nw
hn = datetime.date.fromisoformat(sys.argv[2])
d = lambda n: str(hn + datetime.timedelta(days=n))
def mc(i, vi, **k):
    m = {"id": i, "loai": "banner", "kieu": "moi_club", "vi_tri": vi, "hien": True, "tieu_de": "Mời " + i, "nhan": "The Vagabond Club",
         "noi_dung": "Thêm ngày sinh, nhận quà sinh nhật theo hạng", "nut": "", "lien_ket": "/thanh-vien#ho-so", "bat_dau": "", "ket_thuc": ""}
    m.update(k)
    return m
nd = copy.deepcopy(nw.MAC_DINH)
nd["khoi"] = [mc("dau", "dau_trang"), mc("nut-rieng", "dau_trang", nut="Thêm ngay", lien_ket=""), mc("an", "dau_trang", hien=False),
    mc("het", "dau_trang", ket_thuc=d(-1)), mc("rong", "dau_trang", hien=False, noi_dung=""), mc("gio", "gio_hang")] + nd["khoi"]
nd = nw.chuan_hoa(nd)
print(json.dumps({"khoi": nd["khoi"]}, ensure_ascii=False))
`, GOC, HN]).toString());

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
const veGoc = viTri => KhoiNoiDung.render.call({viTri});
const ve = viTri => cay(veGoc(viTri));
const moi = c => tim(c, n => lop(n, 'web-moi-club'));
function nap(xemThu) { ND.khoi = JSON.parse(JSON.stringify(MAY.khoi)); ND.xemThu = !!xemThu; KHO.clear(); }

await ca('Máy chủ giữ kiểu moi_club; đầu trang chỉ vẽ lời mời đang bật, trong ngày, có câu mời', async () => {
  nap();
  la('kiểu sau chuan_hoa', MAY.khoi.filter(k => k.loai === 'banner').map(k => k.kieu), ['moi_club', 'moi_club', 'moi_club', 'moi_club', 'moi_club', 'moi_club']);
  la('đúng hai lời mời', moi(ve('dau_trang')).map(n => n.props['data-khoi']), ['dau', 'nut-rieng']);
  la('giỏ hàng một lời mời', moi(ve('gio_hang')).map(n => n.props['data-khoi']), ['gio']);
});

await ca('Lời mời có dòng nhỏ, câu mời, nút là thẻ a mở đúng link; link trống thì mở /thanh-vien#ho-so; nút trống ghi Nhận quà', async () => {
  nap();
  const [a, b] = moi(ve('dau_trang'));
  dung('có câu mời', chu(a).includes('Thêm ngày sinh, nhận quà sinh nhật theo hạng'));
  dung('có dòng nhỏ', tim(a, n => lop(n, 'mc-nhan')).length === 1);
  const nutA = tim(a, n => lop(n, 'mc-nut'))[0], nutB = tim(b, n => lop(n, 'mc-nut'))[0];
  la('nút thứ nhất', [nutA.the, nutA.props.href, chu(nutA)], ['a', '/thanh-vien#ho-so', 'Nhận quà']);
  la('nút thứ hai', [nutB.the, nutB.props.href, chu(nutB)], ['a', '/thanh-vien#ho-so', 'Thêm ngay']);
  const x = tim(a, n => lop(n, 'mc-an'))[0];
  la('nút ẩn là button có tên đọc', [x.the, x.props.type, x.props['aria-label']], ['button', 'button', 'Ẩn lời mời 30 ngày']);
});

await ca('Bấm X: ghi giờ ẩn vào bộ nhớ và mọi lời mời biến mất ngay', async () => {
  nap();
  const goc = veGoc('dau_trang').find(Boolean);
  const x = cay(goc); const nut = tim(x, n => lop(n, 'mc-an'))[0];
  nut.props.onClick({stopPropagation() {}});
  await nextTick();
  dung('đã ghi giờ', Number(KHO.get(MOI_CLUB_AN)) > 0);
  la('không còn lời mời', moi(ve('dau_trang')).length + moi(ve('gio_hang')).length, 0);
});

await ca('Đã ẩn trong 30 ngày thì không vẽ; quá 30 ngày thì vẽ lại; hồ sơ đủ thì không vẽ', async () => {
  const bay = Date.now();
  dung('29 ngày trước: còn ẩn', moiClubDaAn(String(bay - 29 * 86400000), null, bay));
  dung('31 ngày trước: hết ẩn', !moiClubDaAn(String(bay - 31 * 86400000), null, bay));
  dung('giờ lạ: không ẩn', !moiClubDaAn('abc', null, bay) && !moiClubDaAn(null, null, bay));
  dung('giờ ở tương lai (đồng hồ máy lệch): không ẩn mãi', !moiClubDaAn(String(bay + 86400000), null, bay));
  dung('hồ sơ đủ: ẩn', moiClubDaAn(null, '1', bay));
  la('số ngày ẩn', MOI_CLUB_AN_NGAY, 30);
  // Khối đã ẩn bằng X ở ca trước là trạng thái của trang; ca này đi qua bộ nhớ với trang mới nạp.
  const m = await import('../../../public/web_vue/banh/noi-dung.js?lan=2');
  ND.khoi = JSON.parse(JSON.stringify(MAY.khoi)); ND.xemThu = false;
  KHO.clear(); KHO.set(MOI_CLUB_AN, String(bay - 31 * 86400000));
  la('quá 30 ngày: vẽ lại', moi(cay(m.KhoiNoiDung.render.call({viTri: 'dau_trang'}))).length, 2);
  KHO.clear(); KHO.set(HO_SO_DU, '1');
  la('hồ sơ đủ: không vẽ', moi(cay(m.KhoiNoiDung.render.call({viTri: 'dau_trang'}))).length, 0);
});

await ca('Xem thử trong trình biên tập: vẽ cả lời mời hết hạn, nút không mở trang, X không ghi bộ nhớ', async () => {
  const m = await import('../../../public/web_vue/banh/noi-dung.js?lan=3');
  ND.khoi = JSON.parse(JSON.stringify(MAY.khoi)); ND.xemThu = true; KHO.clear(); KHO.set(HO_SO_DU, '1');
  const ds = moi(cay(m.KhoiNoiDung.render.call({viTri: 'dau_trang'})));
  la('vẽ cả lời mời hết hạn và khi hồ sơ đủ (khối đang tắt thì như banner ảnh: không vẽ)', ds.map(n => n.props['data-khoi']), ['dau', 'nut-rieng', 'het']);
  la('nút là span', tim(ds[0], n => lop(n, 'mc-nut'))[0].the, 'span');
  tim(ds[0], n => lop(n, 'mc-an'))[0].props.onClick({stopPropagation() {}});
  dung('không ghi giờ ẩn', !KHO.has(MOI_CLUB_AN));
});

await ca('Ngày sinh ở giỏ hàng: trống cả hai hợp lệ; thiếu một ô; ngày không có thật; 29/02 nhận', async () => {
  la('trống', loiSinhNhat('', ''), '');
  la('null', loiSinhNhat(null, undefined), '');
  la('đủ', loiSinhNhat('5', '12'), '');
  la('29/02 (năm nhuận như máy chủ)', loiSinhNhat('29', '2'), '');
  la('chỉ ngày', loiSinhNhat('5', ''), 'thieu');
  la('chỉ tháng', loiSinhNhat('', '3'), 'thieu');
  la('31/04', loiSinhNhat('31', '4'), 'sai');
  la('30/02', loiSinhNhat('30', '2'), 'sai');
  la('tháng 13', loiSinhNhat('1', '13'), 'sai');
  la('ngày 0', loiSinhNhat('0', '1'), 'sai');
  la('chữ', loiSinhNhat('a', '1'), 'sai');
});

console.log('moi_club_821: ' + dat + ' ca đạt, ' + hong + ' ca hỏng');
if (hong) { console.error(loi.join('\n')); process.exit(1); }
