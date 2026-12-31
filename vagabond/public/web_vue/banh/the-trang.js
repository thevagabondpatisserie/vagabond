/* v980 (anh Việt 23/12/2026): mở một bánh rồi bấm chia sẻ của trình duyệt thì ra trang
   chủ. Lý do: trang đổi màn không tải lại nên địa chỉ đổi đúng, nhưng tên trang,
   link chính thức (canonical) và ảnh xem trước vẫn của trang nạp đầu; Chrome,
   Safari trên iPhone lấy link chính thức để chia sẻ.

   Ở đây: đổi màn nào thì các thẻ đó theo màn đó. Về lại đúng màn máy chủ đã in thì
   trả nguyên thẻ máy chủ, không tự đè: trang bánh mùa máy chủ trỏ link chính thức
   về /mon/<bánh> cho Google, máy tìm kiếm mở thẳng link vẫn đọc đúng thẻ đó.

   theCuaMan THUẦN (ca node hanh_vi/chia_se_tim_mon_980.mjs). */
import {linkChiaSe, chuanMan, MAN_HOM_NAY} from './duong-sach.js';

const TIEM = 'The Vagabond Pâtisserie';
const TRAN_TD = 65, SAN_MT = 70, TRAN_MT = 155;
const gon = s => String(s || '').split(/\s+/).filter(Boolean).join(' ');
/* Cùng luật máy chủ (in_san_web.cat_chu, tieu_de_seo, mo_ta_seo). */
export function catChu(s, tran) {
  const x = gon(s);
  if (x.length <= tran) return x;
  const c = x.slice(0, tran - 1), i = c.lastIndexOf(' ');
  return (i > 20 ? c.slice(0, i) : c).replace(/[ ,.;:·-]+$/, '') + '…';
}
const boChuBanh = ten => gon(ten).replace(/^bánh\s+/i, '');
function tieuDe(day, ten) {
  return [gon(day), ten + ' · ' + TIEM, ten].find(x => x.length <= TRAN_TD) || catChu(ten, TRAN_TD);
}
const moTa = (mau, chinh) => (gon(chinh).length >= SAN_MT ? catChu(chinh, TRAN_MT) : catChu(gon(mau) + ' ' + gon(chinh), TRAN_MT));

/* Thẻ của màn đang mở. x: {loai, ten, moTa, gia, anh, mua, noi} do app.js gom từ kho.
   Trả {title, description, man, image}; `man` là màn mà link chia sẻ trỏ tới. THUẦN. */
export function theCuaMan(man, x, t) {
  const d = x || {}, m = chuanMan(man), ten = boChuBanh(d.ten);
  const thay = {ten, gia: d.gia || '', mua: d.mua || '', noi: d.noi || TIEM};
  const moTaChung = t('seo_mt_trang_chu', 'Tiệm bánh ngọt Pháp thủ công tại 9 Trần Cao Vân, trung tâm Sài Gòn. Xem bánh có sẵn hôm nay, đặt bánh sinh nhật online, nhận tại The Vagabond hoặc giao tận nơi.');
  if (ten && d.loai === 'banh') return {man: m, image: d.anh || '', title: tieuDe(t('seo_td_banh', 'Bánh {ten} · The Vagabond Pâtisserie', thay), ten),
    description: moTa(t('seo_mt_banh', 'Đặt bánh {ten} tại The Vagabond Pâtisserie, 9 Trần Cao Vân, Sài Gòn, giá từ {gia}.', thay), d.moTa)};
  if (ten && d.loai === 'mua') return {man: m, image: d.anh || '', title: tieuDe(t('seo_td_mua_banh', 'Đặt {ten} {mua} · The Vagabond Pâtisserie', thay), ten),
    description: catChu(t('seo_mt_mua_banh', 'Đặt {ten} {mua} tại The Vagabond Pâtisserie, giá từ {gia}.', thay) + ' ' + gon(d.moTa), TRAN_MT)};
  if (ten && d.loai === 'uu_dai') return {man: m, image: d.anh || '', title: tieuDe(t('seo_td_uu_dai_ct', '{ten} · Ưu đãi The Vagabond Pâtisserie', thay), ten),
    description: moTa(t('seo_mt_uu_dai_ct', 'Ưu đãi {ten} tại The Vagabond Pâtisserie, 9 Trần Cao Vân, Sài Gòn.', thay), d.moTa)};
  if (ten && d.loai === 'tuyen_dung') return {man: m, image: d.anh || '', title: tieuDe(t('seo_td_tuyen_ct', 'Tuyển {ten} · The Vagabond Pâtisserie', thay), ten),
    description: moTa(t('seo_mt_tuyen_ct', 'The Vagabond Pâtisserie tuyển {ten}, làm việc tại {noi}. Gửi hồ sơ trực tuyến trong 3 phút.', thay), d.moTa)};
  if (ten && d.loai === 'muc') return {man: m, image: d.anh || '', title: tieuDe(ten + ' · ' + TIEM, ten), description: gon(d.moTa) ? moTa(moTaChung, d.moTa) : moTaChung};
  if (m === MAN_HOM_NAY) return {man: m, image: '', title: t('seo_td_hom_nay', 'Bánh có sẵn hôm nay · The Vagabond Pâtisserie'),
    description: t('seo_mt_hom_nay', 'Bánh sinh nhật, entremet có sẵn hôm nay tại The Vagabond Pâtisserie, trung tâm Sài Gòn. Chọn bánh, đặt ngay trên web, nhận tại The Vagabond hoặc giao tận nơi.')};
  if (m === '/dat-truoc') return {man: m, image: '', title: t('seo_td_dat_truoc', 'Đặt bánh trước · The Vagabond Pâtisserie'),
    description: t('seo_mt_dat_truoc', 'Đặt trước bánh sinh nhật, entremet của The Vagabond Pâtisserie: chọn ngày và khung giờ nhận, nhận tại The Vagabond ở trung tâm Sài Gòn hoặc giao tận nơi.')};
  if (m === '/uu-dai') return {man: m, image: '', title: t('seo_td_uu_dai', 'Ưu đãi · The Vagabond Pâtisserie'),
    description: t('seo_mt_uu_dai', 'Ưu đãi và mã giảm giá đang áp dụng tại The Vagabond Pâtisserie, tiệm bánh ngọt Pháp ở trung tâm Sài Gòn. Xem điều kiện và thời gian từng chương trình.')};
  if (m === '/tuyen-dung') return {man: m, image: '', title: t('seo_td_tuyen_dung', 'Tuyển dụng · The Vagabond Pâtisserie'),
    description: t('seo_mt_tuyen_dung', 'Xem các vị trí đang tuyển, mô tả công việc, quyền lợi và nộp hồ sơ trực tuyến tại The Vagabond Pâtisserie, tiệm bánh ngọt Pháp ở TP.HCM.')};
  /* Trang chủ, và giỏ hàng: giỏ là của riêng từng khách nên chia sẻ thì ra trang chủ. */
  return {man: '/', image: '', title: t('seo_td_trang_chu', 'The Vagabond Pâtisserie · Tiệm bánh ngọt thủ công tại Sài Gòn'), description: moTaChung};
}

const CHON = {description: 'meta[name="description"]', canonical: 'link[rel="canonical"]', ogTitle: 'meta[property="og:title"]',
  ogDescription: 'meta[property="og:description"]', ogUrl: 'meta[property="og:url"]', ogImage: 'meta[property="og:image"]'};
const thuoc = k => (k === 'canonical' ? 'href' : 'content');

/* Giữ thẻ máy chủ đã in (của màn `manGoc`) và gắn thẻ theo màn đang mở. */
export function taoTheTrang({doc, manGoc, sach, origin, pathname}) {
  const goc = {title: doc.title};
  Object.keys(CHON).forEach(k => { const el = doc.querySelector(CHON[k]); goc[k] = el ? el.getAttribute(thuoc(k)) : null; });
  /* Tên miền trong link chia sẻ lấy theo link chính thức máy chủ đã in. */
  let mien = origin;
  if (sach && goc.canonical) { try { mien = new URL(goc.canonical).origin; } catch (e) { /* giữ origin */ } }
  const link = man => linkChiaSe(sach, man, mien, pathname, '');
  function dat(k, v) {
    let el = doc.querySelector(CHON[k]);
    if (v === null) { if (el) el.remove(); return; }
    if (!el) {
      el = doc.createElement(k === 'canonical' ? 'link' : 'meta');
      if (k === 'canonical') el.setAttribute('rel', 'canonical');
      else if (k === 'description') el.setAttribute('name', 'description');
      else el.setAttribute('property', 'og:' + k.slice(2).toLowerCase());
      doc.head.appendChild(el);
    }
    if (el.getAttribute(thuoc(k)) !== v) el.setAttribute(thuoc(k), v);
  }
  return {link,
    gan(man, the) {
      if (chuanMan(man) === manGoc) { if (doc.title !== goc.title) doc.title = goc.title; Object.keys(CHON).forEach(k => dat(k, goc[k])); return; }
      const url = link(the.man);
      let anh = goc.ogImage;
      if (the.image) { try { anh = new URL(the.image, mien).href; } catch (e) { /* ảnh lạ: giữ ảnh chung */ } }
      if (doc.title !== the.title) doc.title = the.title;
      dat('description', the.description); dat('canonical', url); dat('ogTitle', the.title);
      dat('ogDescription', the.description); dat('ogUrl', url); dat('ogImage', anh);
    }};
}

/* Bấm nút Chia sẻ: mở bảng chia sẻ của máy; máy không có thì chép link. Trả 'mo', 'chep', 'huy' hoặc 'loi'. */
export async function chiaSe({title, url}, nav) {
  if (nav && typeof nav.share === 'function') {
    try { await nav.share({title, url}); return 'mo'; } catch (e) { if (e && e.name === 'AbortError') return 'huy'; }
  }
  try { await nav.clipboard.writeText(url); return 'chep'; } catch (e) { return 'loi'; }
}
