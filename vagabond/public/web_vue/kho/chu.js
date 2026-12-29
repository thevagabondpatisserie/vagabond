/* Kho NỘI DUNG của web bản Vue: nhãn chữ marketing sửa ở /bien-tap-web, chữ
   riêng từng món, liên hệ, khối nội dung, cửa hàng, điểm nhận.

   Thay cho bộ ba chu.js + cua-hang.js + xem-thu.js của trang cũ. Ở trang cũ
   chữ được VÁ vào DOM sau khi vẽ (data-vgb-chu), nên chỗ nào vẽ lại mà quên
   gọi vgbApChu là chữ quay về mặc định. Ở đây mọi chữ đọc từ kho phản ứng:
   nhãn đổi là chỗ nào dùng nhãn đó tự vẽ lại, không có chỗ nào "quên gọi".

   Luật giữ nguyên trang cũ (#367, v532, v586):
   - Nhãn trống hoặc chưa tải thì dùng chữ mặc định trong mã.
   - Chữ của marketing chỉ là CHỮ: Vue tự thoát ký tự, không có v-html nào
     nhận chữ marketing.
   - v722: web không hiện số điện thoại; cần hỗ trợ thì mở chat Zalo OA (zaloTiem).
   - Mạng xã hội: chưa tải thì link mặc định, đã tải thì đúng link marketing
     khai, để trống là ẩn (Codex #453). */
import {reactive} from '../lib/vue.esm-browser.prod.js';
import {linkHopLe} from './thuan.js';

/* v722 (anh Việt 05/12/2026): tagline của tiệm, dịch từ tagline tiếng Pháp. MỘT nguồn cho
   mọi trang khách (bảng chọn mục, chân trang); hệ thiết kế (Design System) ghi cùng câu này. */
export const TAGLINE = 'Nhà sáng tạo bánh ngọt tại Sài Gòn từ 2015';
/* Ngắt hai dòng theo cụm nghĩa (luật xuống dòng của anh Việt): không tách "tại Sài Gòn". */
export const TAGLINE_DONG = ['Nhà sáng tạo bánh ngọt', 'tại Sài Gòn từ 2015'];
/* Codex #660: tagline phải sửa được trong trình biên tập (luật 2b.20). Mọi trang đọc qua
   tagline()/taglineDong(), KHÔNG dùng thẳng hằng ở trên: nhãn tagline_tiem, chữ mặc định là
   TAGLINE. Câu mặc định ngắt hai dòng theo cụm; câu Marketing đã sửa thì một khối, trình
   duyệt tự xuống dòng (không đoán chỗ ngắt của câu lạ). */
/* v1171: thanh "Đang xem 05 / 09" là nơi duy nhất đánh số mục. Dòng nhỏ đầu mỗi
   mục từng tự ghi số riêng ("00 / Giao bánh tại tiệm") nên lệch nhau; bỏ số lúc
   hiện, chữ Marketing đã soạn giữ nguyên. Máy chủ: in_san_web.bo_so. THUẦN. */
export function boSo(chu) { return String(chu ?? '').replace(/^\s*\d{1,2}\s*\/\s*/, ''); }
export function tagline() { return t('tagline_tiem', 'Nhà sáng tạo bánh ngọt tại Sài Gòn từ 2015'); }
export function taglineDong() { const c = tagline(); return c === TAGLINE ? TAGLINE_DONG : [c]; }
/* v722 (anh Việt 05/12/2026): web không đưa số điện thoại; mọi chỗ cần hỗ trợ mở chat Zalo
   OA của tiệm. Link OA lấy ở thẻ Liên hệ (trình biên tập, ô Zalo); chưa điền thì dùng OA gốc. */
export const ZALO_GOC = 'https://zalo.me/thevagabondsaigon';

export const ND = reactive({
  daTai: false,
  /* v625: tải nội dung lỗi thì mục Tuyển dụng báo lỗi thay vì "Đang tải" mãi (Codex/CI 31/10). */
  loiTai: false,
  nhan: {},
  san_pham: {},
  lien_he: null,
  khoi: [],
  thong_tin: {},
  diem_nhan: null,
  ve: {},
  dac_biet_da_dat: {},
  /* v625: phúc lợi chung và lời giới thiệu của trang tuyển dụng (trình biên tập). */
  tuyen_dung_chung: null,
  /* Đang được nhúng trong khung xem thử của trình biên tập. */
  xemThu: false,
  /* Khối đang được chọn trong trình biên tập (tô viền). */
  khoiChon: ''
});

/* t(khoa, macDinh, thay): chữ cho khách. `thay` điền chỗ {ten}. */
export function t(khoa, macDinh, thay) {
  const n = ND.nhan[khoa];
  const chu = typeof n === 'string' && n.trim() ? n : macDinh;
  return String(chu || '').replace(/\{([a-z_]+)\}/g, (goc, k) =>
    (thay && Object.prototype.hasOwnProperty.call(thay, k) ? String(thay[k]) : goc));
}

/* v681 (anh Việt 21/11/2026): ảnh nhỏ của trang sửa ở trình biên tập (ô ảnh trong
   sổ nhãn, cờ "anh"). Chỉ nhận đường dẫn /files/ PNG, JPG, WebP; còn lại dùng ảnh có sẵn. */
const RE_ANH_WEB = /^\/files\/[A-Za-z0-9][A-Za-z0-9._-]{0,150}\.(?:png|jpe?g|webp)$/;
export function anhWeb(khoa, macDinh) {
  const v = ND.nhan[khoa];
  return typeof v === 'string' && RE_ANH_WEB.test(v) ? v : (macDinh || '');
}

/* Chữ riêng của một món (tên, mô tả, tầng hương, khẩu phần, nhãn mùa). */
export function tMon(ma, truong, macDinh) {
  const nd = ND.san_pham || {};
  const chu = Object.prototype.hasOwnProperty.call(nd, ma) && nd[ma] && nd[ma][truong];
  return typeof chu === 'string' && chu.trim() ? chu : (macDinh || '');
}

export function mxh(k, macDinh) {
  return ND.lien_he ? linkHopLe(ND.lien_he[k]) : (macDinh || '');
}

/* Link zalo.me trỏ vào SỐ ĐIỆN THOẠI (zalo.me/<số>) thường mở ra "Trang này không tìm
   thấy" vì số không cho người lạ tìm (don_web.la_zalo_so_dien_thoai, anh Việt 04/11/2026), và
   cũng là đưa số lên web. Chỉ nhận link https không phải số; còn lại về rỗng. */
export function linkZaloOa(u) {
  const l = linkHopLe(u);
  if (!l) return '';
  try {
    const x = new URL(l);
    if (/^(www\.)?zalo\.me$/i.test(x.hostname) && /^\/\+?[0-9]{8,12}\/?$/.test(x.pathname)) return '';
  } catch (e) { return ''; }
  return l;
}
export function zaloTiem() { return linkZaloOa(ND.lien_he && ND.lien_he.zalo) || ZALO_GOC; }

/* v714, v715: máy chủ in sẵn nội dung màn đang mở kèm một thẻ dữ liệu mồi
   (in_san_web.the_moi): đúng dữ liệu vừa dùng để in (tồn bánh, mùa vụ, các nhãn, chữ
   bánh và khối nội dung có mặt trên màn đó, liên hệ). Đọc trước khi dựng trang để nhịp
   dựng đầu ra đúng nội dung đang in sẵn, không chớp. Hỏng hay thiếu thì null, trang
   chạy như cũ. Bản đầy đủ từ máy chủ về sau vẫn thay vào như thường. */
export const ID_MOI = 'vgb-in-san';
export function docMoi(doc) {
  try {
    const el = doc && doc.getElementById ? doc.getElementById(ID_MOI) : null;
    const d = el ? JSON.parse(el.textContent || '') : null;
    return d && typeof d === 'object' && !Array.isArray(d) ? d : null;
  } catch (e) { return null; }
}
export function apMoi(moi) {
  if (!moi) return;
  if (moi.nhan && typeof moi.nhan === 'object') ND.nhan = moi.nhan;
  if (moi.san_pham && typeof moi.san_pham === 'object') ND.san_pham = moi.san_pham;
  if (moi.lien_he && typeof moi.lien_he === 'object') ND.lien_he = moi.lien_he;
  if (Array.isArray(moi.khoi)) ND.khoi = moi.khoi;
  if (moi.thong_tin && typeof moi.thong_tin === 'object') ND.thong_tin = moi.thong_tin;
  if (moi.tuyen_dung_chung && typeof moi.tuyen_dung_chung === 'object') ND.tuyen_dung_chung = moi.tuyen_dung_chung;
  /* du: các thẻ của chuyên mục đang mở (ưu đãi, tuyển dụng) đã đủ trong dữ liệu mồi, vẽ
     ngay danh sách thay cho dòng "Đang tải...". */
  if (moi.du) ND.daTai = true;
}

export function apNoiDung(nd) {
  if (!nd || typeof nd !== 'object') return;
  ND.nhan = nd.nhan || {};
  ND.san_pham = nd.san_pham || {};
  ND.lien_he = nd.lien_he || null;
  ND.khoi = Array.isArray(nd.khoi) ? nd.khoi : [];
  ND.thong_tin = nd.thong_tin || {};
  ND.diem_nhan = Array.isArray(nd.diem_nhan) ? nd.diem_nhan : null;
  ND.ve = nd.ve || {};
  /* v667: số đã đặt từng món có giới hạn của đợt Đặc biệt tuần này. */
  ND.dac_biet_da_dat = nd.dac_biet_da_dat && typeof nd.dac_biet_da_dat === 'object' ? nd.dac_biet_da_dat : {};
  ND.tuyen_dung_chung = nd.tuyen_dung_chung && typeof nd.tuyen_dung_chung === 'object' ? nd.tuyen_dung_chung : null;
  ND.daTai = true;
  ND.loiTai = false;
}

/* Đang nằm trong khung xem thử của trình biên tập (?bien_tap=1 trong iframe). */
export function laXemThu(win) {
  try { return win.parent !== win && new URLSearchParams(win.location.search).get('bien_tap') === '1'; }
  catch (e) { return false; }
}

export function napNoiDung(win = window) {
  ND.xemThu = laXemThu(win);
  if (ND.xemThu) {
    /* Trình biên tập gửi bản nháp qua postMessage, không tải bản công khai. */
    win.addEventListener('message', e => {
      if (e.origin !== win.location.origin || e.source !== win.parent || !e.data) return;
      if (e.data.loai !== 'vgb-noi-dung') return;
      apNoiDung(e.data.noi_dung);
      ND.khoiChon = e.data.chon || '';
      win.dispatchEvent(new CustomEvent('vgb-xem-thu-chon', {detail: {noi_dung: e.data.noi_dung, chon: ND.khoiChon}}));
    });
    win.parent.postMessage({loai: 'vgb-san-sang'}, win.location.origin);
    return Promise.resolve();
  }
  return win.fetch('/api/method/vagabond.noi_dung_web.cong_khai', {headers: {Accept: 'application/json'}})
    .then(r => { if (!r.ok) throw new Error('HTTP ' + r.status); return r.json(); })
    .then(d => { if (!d.message) throw new Error('Thiếu nội dung'); apNoiDung(d.message); })
    .catch(e => { /* Lỗi CMS không được chặn đặt bánh: giữ chữ mặc định. */
      ND.loiTai = true;
      if (win.console) win.console.error('Không tải được nội dung website:', e); });
}

/* Bấm vào một khối trong khung xem thử thì báo trình biên tập chọn khối đó. */
export function chonKhoi(id, win = window) {
  if (!ND.xemThu || !id) return;
  win.parent.postMessage({loai: 'vgb-chon-khoi', id}, win.location.origin);
}
