/* Phần NỘI DUNG marketing của trang: khối giới thiệu, tiêu đề mục, ghé cửa
   hàng, nút kênh đặt hàng nổi, và ba chuyên mục Ưu đãi / Tiệc / Tuyển dụng.
   Chép luật từ khoi.js, cua-hang.js, kenh-noi.js, chuyen-muc.js của trang cũ;
   chữ người soạn luôn là chữ (Vue tự thoát), ảnh và link qua chuẩn hoá. */
import {h, reactive} from '../lib/vue.esm-browser.prod.js';
import {ND, t, chonKhoi} from '../kho/chu.js';
import {ghi} from '../kho/api.js';
import {BieuTuong} from './bieu-tuong.js';
import {laMienSach, diaChiMan, hrefMan} from './duong-sach.js';
/* v692: href của thẻ <a> theo kiểu đường của trang đang mở (node kiểm không có location). */
const hrefSach = man => hrefMan(laMienSach(globalThis.location && globalThis.location.hostname), man);

const LOAI_RIENG = ['tieu_de_muc', 'kenh_dat_hang', 'zalo_oa', 'nut_kenh', 'uu_dai', 'tuyen_dung', 'tiec'];
/* v667 (anh Việt 17/11/2026): trang /banh không còn khối Câu chuyện ở bất kỳ tab nào
   (chân trang đã có câu thương hiệu). Khối vẫn lưu trong trình biên tập, chỉ không vẽ ở đây. */
const LOAI_AN_O_BANH = ['cau_chuyen'];
const lopChon = k => (ND.xemThu && ND.khoiChon === k.id ? ' vgb-dang-chon' : '');
const bamKhoi = k => (ND.xemThu ? e => { e.preventDefault(); chonKhoi(k.id); } : undefined);

/* ---------- khối nội dung theo vị trí (khoi.js) ---------- */
export const KhoiNoiDung = {
  name: 'KhoiNoiDung',
  props: {viTri: String},
  render() {
    const ds = (ND.khoi || []).filter(k => k.hien && !LOAI_RIENG.includes(k.loai) && !LOAI_AN_O_BANH.includes(k.loai) && (k.vi_tri || 'cuoi_trang') === this.viTri);
    const hn = ngayVN();
    return ds.map(k => {
      if (k.loai === 'banner') return k.kieu === 'moi_club' ? BannerMoiClub(k, hn) : BannerAnh(k, hn);
      if (k.loai === 'thong_bao') return ThongBaoThe(k);
      if (k.loai === 'hoi_dap') {
        return h('details', {class: 'web-khoi web-hoi-dap' + lopChon(k), 'data-khoi': k.id, onClick: bamKhoi(k)},
          [h('summary', null, k.tieu_de), h('p', {class: 'web-doan'}, k.noi_dung)]);
      }
      const con = [];
      if (k.anh) con.push(h('img', {class: 'web-anh', src: k.anh, alt: k.mo_ta_anh || '', loading: k.loai === 'anh_bia' ? 'eager' : 'lazy'}));
      const chu = [h('p', {class: 'web-nhan'}, k.nhan), h('h2', {class: 'web-tieu-de'}, k.tieu_de), h('p', {class: 'web-doan'}, k.noi_dung)];
      if (k.nut && k.lien_ket) chu.push(h('a', {class: 'web-nut', href: k.lien_ket}, k.nut));
      con.push(h('div', {class: 'web-chu'}, chu));
      return h('section', {class: 'web-khoi web-' + k.loai + lopChon(k), 'data-khoi': k.id, onClick: bamKhoi(k)}, con);
    });
  }
};

/* ---------- banner ảnh (v647, anh Việt 10/11/2026) ----------
   Ảnh Marketing tự thiết kế, Minh Vũ thay ở thẻ Banner của trình biên tập. Có
   ảnh điện thoại thì màn hẹp dùng ảnh đó. Ngoài ngày hiện hoặc chưa có ảnh thì
   không vẽ gì; ở chế độ xem thử của trình biên tập thì vẫn vẽ để chọn được.
   Link qua anToan: chỉ đường dẫn trong web hoặc HTTPS. */
export function BannerAnh(k, homNay) {
  if (!k.anh || !anToan(k.anh) || (!ND.xemThu && !khachThay(k, homNay))) return null;
  const nguon = [];
  if (k.anh_dt && anToan(k.anh_dt)) nguon.push(h('source', {media: '(max-width: 640px)', srcset: k.anh_dt}));
  nguon.push(h('img', {class: 'web-banner-anh', src: k.anh, alt: k.mo_ta_anh || k.tieu_de || '', loading: k.vi_tri === 'dau_trang' ? 'eager' : 'lazy', decoding: 'async'}));
  const anh = h('picture', null, nguon);
  const chung = {class: 'web-banner' + lopChon(k), 'data-khoi': k.id, 'data-banner': k.vi_tri};
  if (anToan(k.lien_ket) && !ND.xemThu) return h('a', Object.assign(chung, {href: k.lien_ket}), [anh]);
  return h('div', Object.assign(chung, {onClick: bamKhoi(k)}), [anh]);
}

/* ---------- khối Thông báo kiểu thẻ ảnh (anh Việt chọn A, 16/12/2026) ----------
   Ảnh bánh vuông bên trái, nhãn cam, tiêu đề, câu phụ; nút Đặt bánh to bên dưới, thỉnh
   thoảng có vệt sáng lướt qua (tắt khi máy bật Giảm chuyển động). Marketing sửa chữ, ảnh,
   nút, link ở Biên tập web > Nâng cao (khối Thông báo, ô Tải ảnh từ máy). Không có ảnh thì
   thẻ chỉ còn chữ. Ảnh và link qua anToan. Chữ người soạn luôn là chữ (Vue tự thoát). */
export function ThongBaoThe(k) {
  const coAnh = !!k.anh && anToan(k.anh);
  const chuThe = [];
  if (k.nhan) chuThe.push(h('p', {class: 'tbt-nhan'}, k.nhan));
  if (k.tieu_de) chuThe.push(h('h2', {class: 'tbt-tieu-de'}, k.tieu_de));
  if (k.noi_dung) chuThe.push(h('p', {class: 'tbt-doan'}, k.noi_dung));
  const the = h('div', {class: 'tbt-the' + (coAnh ? ' co-anh' : '')}, [
    coAnh ? h('img', {class: 'tbt-anh', src: k.anh, alt: k.mo_ta_anh || '', loading: k.vi_tri === 'dau_trang' ? 'eager' : 'lazy', decoding: 'async'}) : null,
    h('div', {class: 'tbt-chu'}, chuThe),
    h('span', {class: 'tbt-sao tbt-sao-1', 'aria-hidden': 'true'}), h('span', {class: 'tbt-sao tbt-sao-2', 'aria-hidden': 'true'})
  ]);
  const lk = anToan(k.lien_ket) ? k.lien_ket : '';
  const nut = k.nut ? (lk && !ND.xemThu
    ? h('a', {class: 'tbt-nut', href: lk}, [k.nut, tbtMuiTen()])
    : h('span', {class: 'tbt-nut'}, [k.nut, tbtMuiTen()])) : null;
  return h('section', {class: 'web-thong-the' + lopChon(k), 'data-khoi': k.id, 'aria-label': k.tieu_de || 'Thông báo', onClick: bamKhoi(k)}, [the, nut]);
}
function tbtMuiTen() {
  return h('svg', {viewBox: '0 0 24 24', 'aria-hidden': 'true'}, [h('path', {d: 'M7 17L17 7M9 7h8v8'})]);
}

/* ---------- banner chữ Mời vào Club (v821, anh Việt chọn A 15/12/2026) ----------
   Mời khách thêm ngày sinh, tích nhận tin Zalo ở trang Thành viên để nhận quà sinh
   nhật. Marketing soạn ở thẻ Banner (kiểu Mời vào Club). Ẩn với khách đã bấm ✕ trong
   30 ngày và khách mà trang Thành viên đã ghi nhận hồ sơ đủ (cờ vgb_ho_so_du,
   thanh-vien.js ghi). Xem thử trong trình biên tập thì luôn vẽ. */
export const MOI_CLUB_AN = 'vgb_moi_club_an';
export const HO_SO_DU = 'vgb_ho_so_du';
export const MOI_CLUB_AN_NGAY = 30;
const MC = reactive({an: 0});
function khoLay(k) { try { return globalThis.localStorage ? globalThis.localStorage.getItem(k) : null; } catch (e) { return null; } }
function khoDat(k, v) { try { if (globalThis.localStorage) globalThis.localStorage.setItem(k, v); } catch (e) { /* trình duyệt chặn bộ nhớ: chỉ ẩn trong lần xem này */ } }
/* THUẦN: khách đã ẩn lời mời chưa (bấm ✕ trong N ngày, hoặc hồ sơ đã đủ). */
export function moiClubDaAn(luc, du, bay) {
  if (String(du || '') === '1') return true;
  const n = Number(luc);
  return Number.isFinite(n) && n > 0 && (bay - n) >= 0 && (bay - n) < MOI_CLUB_AN_NGAY * 86400000;
}
export function BannerMoiClub(k, homNay) {
  if (!ND.xemThu && (!khachThay(k, homNay) || !String(k.noi_dung || '').trim())) return null;
  if (!ND.xemThu && (MC.an || moiClubDaAn(khoLay(MOI_CLUB_AN), khoLay(HO_SO_DU), Date.now()))) return null;
  const lk = anToan(k.lien_ket) ? k.lien_ket : '/thanh-vien#ho-so';
  const ic = h('span', {class: 'mc-ic', 'aria-hidden': 'true'}, [h('svg', {viewBox: '0 0 24 24'}, [
    h('path', {d: 'M4 11h16v9H4zM3 7.5h18V11H3zM12 7.5V20'}), h('path', {d: 'M12 7.5c-1.5-3.5-5-3.5-5-1.2 0 1.6 2.7 1.2 5 1.2zM12 7.5c1.5-3.5 5-3.5 5-1.2 0 1.6-2.7 1.2-5 1.2z'})])]);
  const chu = h('span', {class: 'mc-chu'}, [k.nhan ? h('span', {class: 'mc-nhan'}, k.nhan) : null, k.noi_dung]);
  const nut = ND.xemThu
    ? h('span', {class: 'mc-nut'}, k.nut || t('moi_club_nut', 'Nhận quà'))
    : h('a', {class: 'mc-nut', href: lk}, k.nut || t('moi_club_nut', 'Nhận quà'));
  const an = h('button', {type: 'button', class: 'mc-an', 'aria-label': t('moi_club_an', 'Ẩn lời mời 30 ngày'),
    onClick: e => { e.stopPropagation(); if (ND.xemThu) return; khoDat(MOI_CLUB_AN, String(Date.now())); MC.an = 1; }},
    [h('svg', {viewBox: '0 0 24 24', 'aria-hidden': 'true'}, [h('path', {d: 'M6 6l12 12M18 6L6 18'})])]);
  return h('aside', {class: 'web-moi-club' + lopChon(k), 'data-khoi': k.id, 'data-banner': k.vi_tri, 'aria-label': k.tieu_de || t('moi_club_ten', 'Mời vào The Vagabond Club'), onClick: bamKhoi(k)}, [ic, chu, nut, an]);
}

/* ---------- tiêu đề mục có thể thay (data-vgb-tieu-de cũ) ---------- */
export const TieuDeMuc = {
  name: 'TieuDeMuc',
  props: {viTri: String, dong: Array},
  render() {
    const k = (ND.khoi || []).find(x => x.loai === 'tieu_de_muc' && x.vi_tri === this.viTri);
    if (k && k.hien) return h('span', {'data-vgb-tieu-de': this.viTri, 'data-khoi': k.id, class: lopChon(k).trim() || undefined, onClick: bamKhoi(k)}, k.tieu_de);
    const ra = [];
    (this.dong || []).forEach((d, i) => { if (i) ra.push(h('br')); ra.push(d); });
    return h('span', {'data-vgb-tieu-de': this.viTri, 'data-khoi': k ? k.id : undefined}, ra);
  }
};

/* ---------- ghé cửa hàng (cua-hang.js veCuaHang) ---------- */
/* v630: MỘT nguồn cho danh sách cửa hàng khách thấy và link chỉ đường an
   toàn, dùng chung cho khối Ghé cửa hàng và cột Cửa hàng ở chân trang. */
export function cuaHangHien() {
  const ds = Array.isArray((ND.thong_tin || {}).cua_hang) ? ND.thong_tin.cua_hang : [];
  return ds.filter(c => c && c.hien && c.dia_chi);
}
export function chiDuongAnToan(u) {
  return /^https:\/\/[^\s/@\\]+(\/|$)/.test(u || '') && !/\s/.test(u) ? u : '';
}
/* v667 (anh Việt 17/11/2026): bỏ khối Ghé cửa hàng cuối trang /banh; danh sách cửa hàng
   chỉ còn ở cột Cửa hàng của chân trang (cuaHangHien, chiDuongAnToan dùng chung). */

/* ---------- nút kênh đặt hàng nổi (kenh-noi.js) ---------- */
function linkAnToan(v, zalo) {
  try {
    const u = new URL(v);
    return u.protocol === 'https:' && !u.username && !u.password && (!zalo || (u.hostname === 'zalo.me' && /^\/(?:[0-9]{15,25}|[A-Za-z][A-Za-z0-9._-]{2,59})\/?$/.test(u.pathname))) ? u.href : '';
  } catch (_) { return ''; }
}
function anhAnToan(v) {
  if (!v || /[\s\\]/.test(v) || v.startsWith('/private/') || /\.svg(?:[?#]|$)/i.test(v)) return '';
  return (v.startsWith('/') && !v.startsWith('//')) || linkAnToan(v) ? v : '';
}
const LogoKenh = {
  props: {k: Object, lop: String, duPhong: String},
  data() { return {hong: false}; },
  render() {
    const src = anhAnToan(this.k.anh);
    const chu = this.duPhong || this.k.nut || (this.k.tieu_de || '').slice(0, 2) || '↗';
    return h('span', {class: this.lop, 'aria-hidden': 'true'}, [
      src && !this.hong ? h('img', {alt: '', src, decoding: 'async', onError: () => { this.hong = true; }}) : null,
      h('span', {class: 'kenh-logo-du-phong', hidden: !!(src && !this.hong)}, chu)
    ]);
  }
};
/* v662: trụ kênh nổi tự thu khi đè lên nút chính hoặc thanh nút dưới đáy. THUẦN:
   hai hình chữ nhật {top,bottom,left,right} cắt nhau (chừa 2 px mép) là đè. */
export const KENH_NOI_DUNG_MS = 600;
export function kenhNoiNenThu(tru, ds) {
  if (!tru || !(tru.bottom > tru.top)) return false;
  return (ds || []).some(r => r && r.bottom - 2 > tru.top && r.top + 2 < tru.bottom && r.right - 2 > tru.left && r.left + 2 < tru.right);
}
/* Chỗ trụ đứng khi KHÔNG thu: đang thu thì trụ đã trượt sang phải đúng bề rộng
   cộng 10 px (nut-ve-tinh.css), phải trừ lại, không thì thu, ra khỏi chỗ đè,
   hiện lại, đè lại, nhấp nháy mãi. */
function viTriGoc(el) {
  const r = el.getBoundingClientRect(), lech = el.classList && el.classList.contains('thu') ? r.width + 10 : 0;
  return {top: r.top, bottom: r.bottom, left: r.left - lech, right: r.right - lech};
}
/* Nút chính và thanh nút đang hiện trên màn (không tính phần tử ẩn, kích thước 0). */
const NUT_CHINH = '.cta, .bar.on, button.btn:not(.btn-xs), a.web-nut, .ctr-nut-chinh, a.td-ung, .td-day';
function dsNutChinh() {
  if (typeof document === 'undefined' || !document.querySelectorAll) return [];
  return Array.from(document.querySelectorAll(NUT_CHINH)).filter(el => !el.closest || !el.closest('.kenh-noi'))
    .map(el => el.getBoundingClientRect()).filter(r => r.width > 0 && r.height > 0);
}
export const KenhNoi = {
  name: 'KenhNoi',
  /* v639: chuong là hàm mở bảng Gọi nhân viên khi trang mở từ QR bàn (nút
     dưới Nhắn Zalo, anh Việt 05/11/2026); nang là số px nâng thêm khi thanh
     giỏ gọi món đang hiện (thanh đó nằm ngoài #bar nên không đo được). */
  props: {chuong: {type: Function, default: null}, nang: {type: Number, default: 0}},
  data() { return {mo: false, day: 0, thu: false}; },
  mounted() {
    /* v662 (anh Việt 15/11/2026): cuộn xuống thì trụ trượt ra mép phải, chừa
       chấm vàng; cuộn lên hoặc dừng 600 ms thì trượt lại. Trụ đè nút chính hay
       thanh nút dưới đáy thì tự thu như khi cuộn xuống (kenhNoiNenThu). */
    this._y = window.scrollY || 0;
    this._xet = () => {
      const el = this.$el, vuaCham = Date.now() - (this._chamLuc || 0) < 4000;
      this.thu = !vuaCham && (this._cuon || (!!el && !!el.getBoundingClientRect && kenhNoiNenThu(viTriGoc(el), dsNutChinh())));
    };
    this._cuonNghe = () => {
      const y = window.scrollY || 0, xuong = y > this._y + 4, len = y < this._y - 4;
      if (xuong) this._cuon = true; else if (len) this._cuon = false;
      this._y = y; this._xet();
      clearTimeout(this._dung);
      this._dung = setTimeout(() => { this._cuon = false; this._xet(); }, KENH_NOI_DUNG_MS);
    };
    window.addEventListener('scroll', this._cuonNghe, {passive: true});
    this._xetDinhKy = setInterval(this._xet, 700);
    /* Nút nổi đứng trên thanh giỏ: đo chiều cao thật của thanh (leDay cũ). */
    const bar = document.getElementById('bar');
    this._le = () => { this.day = bar && bar.classList.contains('on') ? bar.getBoundingClientRect().height : 0; };
    if (bar) { this._mo = new MutationObserver(this._le); this._mo.observe(bar, {attributes: true, attributeFilter: ['class']}); if (window.ResizeObserver) { this._ro = new ResizeObserver(this._le); this._ro.observe(bar); } }
    window.addEventListener('resize', this._le); this._le();
    this._phim = e => { if (e.key === 'Escape' && this.mo) { e.preventDefault(); e.stopImmediatePropagation(); this.dong(true); } };
    this._bam = e => { if (this.$el && this.$el.contains && !this.$el.contains(e.target)) this.dong(false); };
    this._hash = () => this.dong(false);
    document.addEventListener('keydown', this._phim, true);
    document.addEventListener('click', this._bam);
    window.addEventListener('hashchange', this._hash);
  },
  unmounted() {
    if (this._mo) this._mo.disconnect(); if (this._ro) this._ro.disconnect(); window.removeEventListener('resize', this._le);
    document.removeEventListener('keydown', this._phim, true);
    document.removeEventListener('click', this._bam);
    window.removeEventListener('hashchange', this._hash);
    window.removeEventListener('scroll', this._cuonNghe); clearTimeout(this._dung); clearInterval(this._xetDinhKy);
  },
  methods: {
    dong(layLai) { const da = this.mo; this.mo = false; if (da && layLai && this.$refs.nut) this.$refs.nut.focus(); },
    bat() { this.mo = !this.mo; if (this.mo) this.$nextTick(() => this.$refs.tat && this.$refs.tat.focus()); }
  },
  render() {
    const kenh = (ND.khoi || []).filter(k => k.loai === 'kenh_dat_hang' && k.hien && linkAnToan(k.lien_ket));
    const zalo = (ND.khoi || []).find(k => k.loai === 'zalo_oa' && k.hien && linkAnToan(k.lien_ket, true));
    const cauHinh = (ND.khoi || []).find(k => k.loai === 'nut_kenh') || {hien: true, anh: '/assets/vagabond/web_order/logo-kenh/grab.png'};
    const coApp = kenh.length && cauHinh.hien;
    const con = [];
    if (coApp) {
      const ten = cauHinh.tieu_de || t('kenh_noi_nut', 'Đặt qua app');
      con.push(h('div', {class: 'kenh-bang', id: 'kenh-dat-hang', hidden: !this.mo}, [
        h('div', {class: 'kenh-dau'}, [h('strong', null, t('kenh_noi_tieu_de', 'Đặt qua ứng dụng')),
          h('button', {class: 'kenh-dong', type: 'button', ref: 'tat', 'aria-label': t('kenh_noi_dong', 'Đóng kênh đặt hàng'), onClick: () => this.dong(true)}, h('svg', {class: 'dau-x', viewBox: '0 0 24 24', 'aria-hidden': 'true'}, [h('path', {d: 'M5 5l14 14M19 5L5 19'})]))]),
        h('p', {class: 'kenh-mo-ta'}, t('kenh_noi_mo_ta', 'Quý khách chọn ứng dụng để xem thực đơn và đặt món.')),
        h('div', {class: 'kenh-danh-sach'}, kenh.map(k => h('a', {class: 'kenh-lien-ket', href: linkAnToan(k.lien_ket), target: '_blank', rel: 'noopener noreferrer', 'data-khoi': k.id},
          [h(LogoKenh, {k, lop: 'kenh-logo'}), h('span', null, k.tieu_de), h('span', {class: 'kenh-mui-ten'}, '↗')]))),
        h('p', {class: 'kenh-chu-thich'}, t('kenh_noi_tab_moi', 'Liên kết mở trong tab mới.'))
      ]));
      con.push(h('button', {class: 'kenh-bong kenh-app', type: 'button', ref: 'nut', 'aria-expanded': String(this.mo), 'aria-controls': 'kenh-dat-hang',
        'aria-label': ten, title: ten, onClick: this.bat}, [h(LogoKenh, {k: cauHinh, lop: 'kenh-logo-nut', duPhong: '↗'})]));
    }
    if (zalo) con.push(h('a', {class: 'kenh-bong kenh-zalo', href: linkAnToan(zalo.lien_ket, true), target: '_blank', rel: 'noopener noreferrer', 'data-khoi': zalo.id, 'aria-label': zalo.tieu_de || 'Zalo'},
      [h(LogoKenh, {k: zalo, lop: 'kenh-logo-zalo', duPhong: zalo.nut || 'Zalo'}), h('span', null, zalo.tieu_de)]));
    if (this.chuong) con.push(h('button', {class: 'kenh-bong kenh-chuong', type: 'button', id: 'kenhChuong', 'aria-label': t('goi_ban_chuong_nut', 'Gọi nhân viên'), onClick: () => this.chuong('')},
      [h('span', {class: 'kenh-icon kenh-icon-chuong', 'aria-hidden': 'true'}, [h(BieuTuong, {ten: 'chuong'})]), h('span', null, t('goi_ban_chuong_nut', 'Gọi nhân viên'))]));
    /* Đang thu mà khách chạm chấm vàng: trụ trượt lại ngay. */
    return h('aside', {class: ['kenh-noi', this.thu && !this.mo ? 'thu' : ''], hidden: !coApp && !zalo && !this.chuong, 'aria-label': t('kenh_noi_nhan', 'Kênh đặt hàng và hỗ trợ'),
      onClickCapture: e => { if (this.thu && !this.mo) { e.preventDefault(); e.stopPropagation(); this._cuon = false; this._chamLuc = Date.now(); this.thu = false; } },
      style: 'bottom:calc(' + (this.day + (this.nang || 0) + 16) + 'px + env(safe-area-inset-bottom))'}, con);
  }
};

/* ---------- chuyên mục Ưu đãi / Tiệc / Tuyển dụng (chuyen-muc.js) ---------- */
export function ngayVN() { return new Intl.DateTimeFormat('en-CA', {timeZone: 'Asia/Ho_Chi_Minh', year: 'numeric', month: '2-digit', day: '2-digit'}).format(new Date()); }
export const anToan = u => typeof u === 'string' && !/[\s\\]/.test(u) && ((u[0] === '/' && u[1] !== '/') || u[0] === '#' || /^https:\/\/[^/@]+(?:\/|$)/.test(u));
const RE_EMAIL = /^[A-Za-z0-9_.+%-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$/;
export const ngay = s => String(s || '').split('-').reverse().join('/');
const gio = s => String(s || '').replace(/^0(\d)/, '$1').replace(':', 'g');
const tien = s => String(parseInt(s, 10) || 0).replace(/\B(?=(\d{3})+(?!\d))/g, '.') + ' đ';
export const dong = s => String(s || '').split('\n').map(x => x.trim()).filter(Boolean);
export function khachThay(k, homNay) {
  if (!k.hien) return false;
  // v647: banner chỉ hiện trong khoảng ngày, trùng noi_dung_web.trang_thai_muc.
  if (k.loai === 'banner') return (!k.bat_dau || k.bat_dau <= homNay) && (!k.ket_thuc || k.ket_thuc >= homNay);
  if (k.loai === 'tiec') return !k.bat_dau || k.bat_dau >= homNay;
  return !k.ket_thuc || k.ket_thuc >= homNay;
}
export function dieuKien(k) {
  const ra = [];
  if (k.don_toi_thieu && +k.don_toi_thieu > 0) ra.push(t('cm_don_tu', 'Đơn từ') + ' ' + tien(k.don_toi_thieu));
  if (k.gio_bat_dau && k.gio_ket_thuc) ra.push(t('cm_khung_gio', 'Khung giờ') + ' ' + gio(k.gio_bat_dau) + ' - ' + gio(k.gio_ket_thuc));
  return ra.join(' · ');
}
export function veVe(k) {
  const da = +((ND.ve || {})[k.id] || 0);
  if (!k.so_ve) return {con: null, chu: ''};
  const con = Math.max(0, +k.so_ve - da);
  return {con, chu: con ? t('cm_con_ve', 'Còn {so} vé', {so: con}) : t('cm_het_ve', 'Đã hết vé')};
}
const GAP_TU = 420, MON_HIEN = 8;
export const DoanGap = {
  props: {chu: String, lop: String},
  data() { return {mo: false}; },
  render() {
    const dai = String(this.chu || '').length > GAP_TU;
    return h('div', {class: 'cm-gap-khung'}, [
      h('p', {class: 'cm-doan' + (this.lop ? ' ' + this.lop : '') + (dai && !this.mo ? ' cm-gap' : '')}, this.chu),
      dai ? h('button', {class: 'cm-doc-tiep', type: 'button', 'aria-expanded': String(this.mo), onClick: () => { this.mo = !this.mo; }},
        this.mo ? t('cm_thu_gon', 'Thu gọn') : t('cm_doc_tiep', 'Đọc tiếp')) : null
    ]);
  }
};
export const NhanMon = {
  props: {ds: Array},
  data() { return {het: false}; },
  render() {
    const hien = this.het ? this.ds : this.ds.slice(0, MON_HIEN), con = this.ds.length - hien.length;
    return h('div', {class: 'cm-mon'}, [...hien.map(x => h('span', {class: 'cm-mon-nhan'}, x)),
      con > 0 ? h('button', {class: 'cm-mon-nhan cm-mon-them', type: 'button', onClick: () => { this.het = true; }}, t('cm_mon_nua', '+ {so} món nữa', {so: con})) : null]);
  }
};
const DangKyTiec = {
  props: {k: Object, conVe: Number},
  data() { return {ten: '', sdt: '', so: 1, ghi: '', bao: '', dangGui: false, xong: '', ma: ''}; },
  methods: {
    async gui(e) {
      e.preventDefault();
      if (ND.xemThu) { this.bao = 'Đây là bản xem trước, không gửi đăng ký.'; return; }
      this.ma = this.ma || (window.crypto && crypto.randomUUID ? crypto.randomUUID() : 'xxxxxxxx-xxxx-4xxx-8xxx-xxxxxxxxxxxx'.replace(/x/g, () => (Math.random() * 16 | 0).toString(16)));
      this.dangGui = true; this.bao = t('cm_dk_dang_gui', 'Đang gửi...');
      try {
        const m = await ghi('vagabond.tiec_web.dang_ky', {du_lieu: {tiec_id: this.k.id, ten: this.ten, sdt: this.sdt, so_ve: this.so, ghi_chu: this.ghi}, ma_lan_gui: this.ma});
        if (!m || !m.ma) throw new Error(t('cm_dk_loi', 'Chưa gửi được. Kiểm tra mạng rồi bấm Gửi lại.'));
        this.xong = t('cm_dk_xong', 'Đã nhận đăng ký, mã {ma}. Chúng tôi sẽ gọi xác nhận và hướng dẫn thanh toán.', {ma: m.ma});
      } catch (er) { this.bao = er.message || t('cm_dk_loi', 'Chưa gửi được. Kiểm tra mạng rồi bấm Gửi lại.'); this.dangGui = false; }
    }
  },
  render() {
    if (this.xong) return h('form', {class: 'cm-dk'}, [h('p', {class: 'cm-dk-xong'}, this.xong)]);
    const toi = Math.min(10, this.conVe == null ? 10 : this.conVe);
    const o = (nhan, ten, kieu, them) => h('label', null, [nhan, h(kieu === 'area' ? 'textarea' : 'input', {type: kieu === 'area' ? undefined : kieu, name: ten,
      value: this[ten === 'so_ve' ? 'so' : ten === 'ghi_chu' ? 'ghi' : ten], onInput: e => { this[ten === 'so_ve' ? 'so' : ten === 'ghi_chu' ? 'ghi' : ten] = e.target.value; }, ...them})]);
    return h('form', {class: 'cm-dk', onSubmit: this.gui}, [
      o(t('cm_dk_ten', 'Họ tên'), 'ten', 'text', {required: true, autocomplete: 'name', maxlength: 120}),
      o(t('cm_dk_sdt', 'Số điện thoại'), 'sdt', 'tel', {required: true, autocomplete: 'tel', inputmode: 'numeric'}),
      o(t('cm_dk_so_ve', 'Số vé') + ' (1 - ' + toi + ')', 'so_ve', 'number', {required: true, min: 1, max: toi}),
      o(t('cm_dk_ghi_chu', 'Ghi chú (không bắt buộc)'), 'ghi_chu', 'area', {maxlength: 500}),
      h('p', {class: 'cm-dk-luu-y'}, t('cm_dk_luu_y', 'Gửi đăng ký chưa phải đã có vé. Chúng tôi sẽ gọi xác nhận và hướng dẫn thanh toán.')),
      h('button', {class: 'cm-nut', type: 'submit', disabled: this.dangGui}, t('cm_dk_gui', 'Gửi đăng ký')),
      h('p', {class: 'cm-dk-bao', role: 'status'}, this.bao)
    ]);
  }
};
const TheTiec = {
  props: {k: Object, homNay: String},
  data() { return {moDk: false}; },
  render() {
    const k = this.k, v = veVe(k), han = k.han_ban || k.bat_dau, hetHan = !!(han && han < this.homNay);
    const nhan = [k.nhan || k.nhom, hetHan ? t('cm_het_han_dk', 'Đã hết hạn đăng ký') : (k.bat_dau && k.bat_dau > this.homNay ? t('sap_dien_ra', 'Sắp diễn ra') : ''), hetHan ? '' : v.chu].filter(Boolean).join(' · ');
    const thoi = [k.bat_dau ? ngay(k.bat_dau) : '', k.gio_bat_dau && k.gio_ket_thuc ? gio(k.gio_bat_dau) + ' - ' + gio(k.gio_ket_thuc) : ''].filter(Boolean).join(' · ');
    const hop = [h('p', {class: 'cm-nhan'}, nhan), h('h2', null, k.tieu_de)];
    if (thoi) hop.push(h('p', {class: 'cm-ngay'}, thoi));
    if (k.dia_diem) hop.push(h('p', {class: 'cm-thong-tin'}, k.dia_diem));
    hop.push(h('p', {class: 'cm-gia'}, +k.gia_ve > 0 ? tien(k.gia_ve) + ' / ' + t('cm_ve', 'vé') : t('cm_mien_phi', 'Miễn phí')));
    if (v.con != null) hop.push(h('p', {class: 'cm-vach'}, [h('span', {class: 'cm-vach-thanh'}, [h('i', {style: 'width:' + Math.round(100 * (+k.so_ve - v.con) / +k.so_ve) + '%'})]), h('span', null, v.chu)]));
    if (k.han_ban && !hetHan) hop.push(h('p', {class: 'cm-ngay cm-han'}, t('cm_han_dk', 'Đăng ký trước') + ' ' + ngay(k.han_ban)));
    if (!hetHan && v.con !== 0 && !this.moDk) hop.push(h('button', {class: 'cm-nut', type: 'button', onClick: () => { this.moDk = true; }}, t('cm_dang_ky', 'Đăng ký tham gia')));
    const ds = dong(k.yeu_cau);
    const than = [
      h('div', {class: 'cm-cau-chuyen'}, k.noi_dung ? [h('p', {class: 'cm-nhan'}, t('cm_cau_chuyen', 'Câu chuyện')), h(DoanGap, {chu: k.noi_dung})] : []),
      h('div', {class: 'cm-thuc-don'}, ds.length ? [h('p', {class: 'cm-nhan'}, [h('span', null, t('cm_bao_gom', 'Bao gồm')), h('span', {class: 'cm-dem'}, ds.length + ' ' + t('cm_mon', 'món'))]), h(NhanMon, {ds})] : [])
    ];
    if (this.moDk) than.push(h(DangKyTiec, {k, conVe: v.con}));
    return h('article', {class: 'cm-the cm-tiec' + lopChon(k), 'data-khoi': k.id, onClick: bamKhoi(k)}, [
      h('div', {class: 'cm-hero'}, [
        k.anh && anToan(k.anh) ? h('img', {class: 'cm-anh', src: k.anh, alt: k.mo_ta_anh || '', loading: 'lazy'})
          : h('div', {class: 'cm-anh cm-anh-nen', 'aria-hidden': 'true'}, [h('span', null, k.tieu_de)]),
        h('div', {class: 'cm-hop'}, hop)]),
      h('div', {class: 'cm-than'}, than)
    ]);
  }
};
export const TheMuc = {
  name: 'TheMuc',
  props: {k: Object, homNay: String},
  render() {
    const k = this.k, loai = k.loai, homNay = this.homNay;
    if (loai === 'tiec') return h(TheTiec, {k, homNay});
    const nd = [h('p', {class: 'cm-nhan'}, [k.nhan || k.nhom, k.bat_dau > homNay ? t('sap_dien_ra', 'Sắp diễn ra') : ''].filter(Boolean).join(' · ')), h('h2', null, k.tieu_de)];
    if (k.bat_dau || k.ket_thuc) nd.push(h('p', {class: 'cm-ngay'}, [...new Set([k.bat_dau, k.ket_thuc].filter(Boolean))].map(ngay).join(' - ')));
    nd.push(h(DoanGap, {chu: k.noi_dung}));
    if (loai === 'uu_dai') {
      if (k.ma_uu_dai) nd.push(h('p', {class: 'cm-ma'}, [h('span', null, t('ma_uu_dai', 'Mã ưu đãi')), h('b', null, k.ma_uu_dai)]));
      const dk = dieuKien(k); if (dk) nd.push(h('p', {class: 'cm-dieu-kien'}, dk));
    }
    const ds = dong(loai === 'uu_dai' ? k.dieu_kien : k.yeu_cau);
    if (ds.length) {
      if (loai !== 'uu_dai') nd.push(h('p', {class: 'cm-nhan'}, t('cm_yeu_cau', 'Yêu cầu và quyền lợi')));
      nd.push(h('ul', {class: 'cm-ds'}, ds.map(x => h('li', null, x))));
    }
    if (loai === 'tuyen_dung' && !k.ket_thuc) nd.push(h('p', {class: 'cm-ngay'}, t('chua_han', 'Đến khi đủ người')));
    if (loai === 'tuyen_dung') nd.push(h('p', {class: 'cm-thong-tin'}, [k.noi_lam, k.hinh_thuc].filter(Boolean).join(' · ')));
    let duong = anToan(k.lien_ket) ? k.lien_ket : '';
    const email = k.email || (((ND.thong_tin || {}).lien_he || {}).email) || '';
    if (loai === 'tuyen_dung' && !duong && RE_EMAIL.test(email)) duong = 'mailto:' + email + '?subject=' + encodeURIComponent('Ứng tuyển - ' + k.tieu_de);
    if (duong) nd.push(h('a', {class: 'cm-nut', href: duong}, k.nut || (loai === 'tuyen_dung' ? t('ung_tuyen', 'Ứng tuyển vị trí này') : t('xem_chi_tiet_muc', 'Xem chi tiết'))));
    return h('article', {class: 'cm-the cm-' + loai + lopChon(k), 'data-khoi': k.id, onClick: bamKhoi(k)}, [
      k.anh && anToan(k.anh) ? h('img', {class: 'cm-anh', src: k.anh, alt: k.mo_ta_anh || '', loading: 'lazy'})
        : (loai !== 'tuyen_dung' ? h('div', {class: 'cm-anh cm-anh-nen', 'aria-hidden': 'true'}, [h('span', null, k.tieu_de)]) : null),
      h('div', {class: 'cm-noi-dung'}, nd)
    ]);
  }
};
/* ---------- v625: Tuyển dụng phương án A (anh Việt duyệt 31/10/2026) ----------
   Danh sách chỉ còn thẻ ảnh: bộ phận, Tuyển gấp, tên vị trí, nơi làm, lương gọn.
   Bấm thẻ mở trang chi tiết #/tuyen-dung/<mã vị trí>: ảnh đầu trang, bốn ô tóm
   tắt, mô tả theo mục (dài thì Xem thêm), chúng tôi cần, quyền lợi dạng nhãn,
   ba bước tuyển và nút Ứng tuyển ngay luôn ở đáy màn. Chữ lấy từ phiếu Vị trí
   trên app (máy chủ đã tách lương, mục, quyền lợi ở tuyen_dung.the_web). */
export const TD = reactive({mo: ''});
const VIEC_HIEN = 4;
export function moViTri(ma, win = window) {
  /* v692: tên miền khách dùng đường sạch /tuyen-dung/<mã>, nơi khác giữ #/. */
  const url = diaChiMan(laMienSach(win.location.hostname), ma ? '#/tuyen-dung/' + encodeURIComponent(ma) : '#/tuyen-dung', win.location.pathname, win.location.search);
  win.history.pushState({vgb: 1}, '', url);
  win.dispatchEvent(new win.PopStateEvent('popstate', {state: {vgb: 1}}));
  if (win.scrollTo) win.scrollTo(0, 0);
}
/* THUẦN: số ngày còn nhận hồ sơ (âm là đã qua), theo ngày lịch. */
export function ngayCon(kt, homNay) {
  const a = Date.parse(String(kt || '').slice(0, 10) + 'T00:00:00Z'), b = Date.parse(String(homNay || '').slice(0, 10) + 'T00:00:00Z');
  return isNaN(a) || isNaN(b) ? null : Math.round((a - b) / 864e5);
}
/* THUẦN: bốn ô tóm tắt đầu trang chi tiết. */
export function oTomTat(k, homNay) {
  const con = ngayCon(k.ket_thuc, homNay);
  const han = k.ket_thuc ? ngay(k.ket_thuc).slice(0, 5) + (con === 0 ? ' · hôm nay' : con > 0 ? ' · còn ' + con + ' ngày' : '') : t('chua_han', 'Đến khi đủ người');
  return [
    {nhan: t('td_luong', 'Lương'), chu: k.luong_gon || k.luong || t('td_thoa_thuan', 'Thoả thuận khi phỏng vấn'), lop: 'luong'},
    {nhan: t('td_noi_lam', 'Nơi làm'), chu: k.noi_lam || 'The Vagabond Pâtisserie'},
    {nhan: t('td_hinh_thuc', 'Hình thức'), chu: k.hinh_thuc || t('td_trao_doi', 'Trao đổi khi phỏng vấn')},
    {nhan: t('td_han', 'Hạn nhận hồ sơ'), chu: han}
  ];
}
/* THUẦN: quyền lợi của vị trí cộng phúc lợi chung của tiệm, bỏ trùng. */
export function quyenLoi(k, chung) {
  const ra = [], thay = new Set();
  [...(k.quyen_loi || []), ...((chung && chung.phuc_loi) || [])].forEach(x => {
    const s = String(x || '').trim(), khoa = s.toLocaleLowerCase('vi');
    if (s && !thay.has(khoa)) { thay.add(khoa); ra.push(s); }
  });
  return ra;
}
const anhTuyen = k => (anToan(k.anh_the) ? k.anh_the : (anToan(k.anh) ? k.anh : ''));
export const TheTuyen = {
  name: 'TheTuyen',
  props: {k: Object},
  render() {
    const k = this.k, anh = anhTuyen(k);
    return h('a', {class: 'td-the' + lopChon(k), href: hrefSach('#/tuyen-dung/' + encodeURIComponent(k.ma)), 'data-khoi': k.id, 'data-vt': k.ma,
      onClick: e => { e.preventDefault(); moViTri(k.ma); }}, [
      h('div', {class: 'td-anh'}, [
        anh ? h('img', {src: anh, alt: '', loading: 'lazy'}) : null,
        k.nhom ? h('span', {class: 'td-bp'}, k.nhom) : null,
        k.tuyen_gap ? h('span', {class: 'td-gap'}, t('td_gap', 'Tuyển gấp')) : null]),
      h('div', {class: 'td-nd'}, [
        h('h2', null, k.tieu_de),
        h('p', {class: 'td-meta'}, [k.noi_lam, k.hinh_thuc].filter(Boolean).join(' · ')),
        h('div', {class: 'td-duoi'}, [
          h('span', {class: 'td-luong'}, k.luong_gon || t('td_thoa_thuan_gon', 'Lương thoả thuận')),
          h('span', {class: 'td-mui', 'aria-hidden': 'true'}, '→')])])
    ]);
  }
};
const MucViec = {
  props: {m: Object, dau: Boolean},
  data() { return {mo: false}; },
  render() {
    const ds = this.m.dong || [], gon = this.dau && !this.mo && ds.length > VIEC_HIEN + 1;
    const hien = gon ? ds.slice(0, VIEC_HIEN) : ds;
    return h('section', {class: 'td-muc'}, [
      h('h2', null, this.m.tieu_de),
      h('ul', null, hien.map(x => h('li', null, x))),
      gon ? h('button', {class: 'td-them', type: 'button', 'aria-expanded': 'false', onClick: () => { this.mo = true; }},
        t('td_xem_them', 'Xem thêm {so} việc', {so: ds.length - hien.length}) + ' ▾') : null
    ]);
  }
};
export const ChiTietTuyen = {
  name: 'ChiTietTuyen',
  props: {k: Object, homNay: String},
  render() {
    const k = this.k, anh = anhTuyen(k), ql = quyenLoi(k, ND.tuyen_dung_chung);
    const muc = (k.muc || []).length ? k.muc.map((m, i) => h(MucViec, {m, dau: i === 0, key: i}))
      : (k.noi_dung ? [h('section', {class: 'td-muc'}, [h('h2', null, t('td_ban_se_lam', 'Bạn sẽ làm')), h(DoanGap, {chu: k.noi_dung})])] : []);
    const ungTuyen = anToan(k.lien_ket) ? k.lien_ket : '/ung-tuyen?vt=' + encodeURIComponent(k.ma);
    return h('article', {class: 'td-chi-tiet' + lopChon(k), 'data-khoi': k.id, 'data-vt': k.ma}, [
      h('div', {class: 'td-hero'}, [
        anh ? h('img', {src: anh, alt: '', loading: 'eager'}) : null,
        h('a', {class: 'td-lui', href: hrefSach('#/tuyen-dung'), 'aria-label': t('td_ve_ds', 'Về danh sách vị trí'),
          onClick: e => { e.preventDefault(); moViTri(''); }}, '←'),
        h('div', {class: 'td-h'}, [
          h('p', {class: 'td-tren'}, [k.nhom, k.tuyen_gap ? t('td_gap', 'Tuyển gấp') : t('td_dang_tuyen', 'Đang tuyển')].filter(Boolean).join(' · ')),
          h('h1', null, k.tieu_de)])]),
      h('div', {class: 'td-luoi'}, oTomTat(k, this.homNay).map(o => h('div', {class: 'td-o' + (o.lop ? ' td-o-' + o.lop : '')}, [h('span', null, o.nhan), h('b', null, o.chu)]))),
      ...muc,
      /* Ô Lương chỉ có chỗ cho bản gọn; câu lương đầy đủ (thử việc, part-time) đọc ở đây. */
      k.luong && k.luong !== k.luong_gon ? h('section', {class: 'td-muc td-thu-nhap'}, [h('h2', null, t('td_thu_nhap', 'Thu nhập')), h('p', null, k.luong)]) : null,
      (k.can || []).length ? h('section', {class: 'td-muc'}, [h('h2', null, t('td_can', 'Chúng tôi cần')), h('ul', null, k.can.map(x => h('li', null, x)))]) : null,
      ql.length ? h('section', {class: 'td-muc'}, [h('h2', null, t('td_quyen_loi', 'Quyền lợi')), h('div', {class: 'td-ql'}, ql.map(x => h('span', null, x)))]) : null,
      h('section', {class: 'td-quy'}, [
        h('b', null, t('td_quy_tieu_de', 'Quy trình chỉ 3 bước')),
        h('p', null, t('td_quy_chu', 'Gửi hồ sơ khoảng 3 phút, không bắt buộc có CV. Quản lý bộ phận gọi lại để hẹn phỏng vấn.')),
        h('ol', {class: 'td-buoc'}, [t('td_b1', 'Gửi hồ sơ'), t('td_b2', 'Phỏng vấn'), t('td_b3', 'Làm thử có công')].map((x, i) => h('li', null, [h('i', null, String(i + 1)), x])))]),
      h('div', {class: 'td-day'}, [h('a', {class: 'td-ung', href: ungTuyen}, t('td_ung_tuyen', 'Ứng tuyển ngay'))])
    ]);
  }
};
function DanhSachTuyen(ds, homNay) {
  if (!ND.daTai && !ND.xemThu) {
    if (ND.loiTai) return h('p', {class: 'cm-rong td-loi-tai', role: 'status'}, t('td_loi_tai', 'Chưa tải được danh sách vị trí. Bạn tải lại trang hoặc nhắn fanpage The Vagabond nhé.'));
    return h('p', {class: 'cm-rong td-dang-tai', role: 'status'}, t('td_dang_tai', 'Đang tải các vị trí đang tuyển...'));
  }
  if (TD.mo) {
    const k = ds.find(x => x.ma === TD.mo);
    if (k) return h(ChiTietTuyen, {k, homNay, key: k.ma});
    return h('div', {class: 'td-het'}, [h('p', {class: 'cm-rong'}, t('td_het', 'Vị trí này đã ngừng nhận hồ sơ. Bạn xem các vị trí khác đang tuyển nhé.')),
      h('a', {class: 'cm-nut', href: hrefSach('#/tuyen-dung'), onClick: e => { e.preventDefault(); moViTri(''); }}, t('td_xem_khac', 'Xem các vị trí đang tuyển'))]);
  }
  return null;
}
/* ---------- v645: Ưu đãi theo kiểu Tuyển dụng (anh Việt 08/11/2026) ----------
   Danh sách thẻ ảnh gọn: nhóm, hạn (Sắp diễn ra, Còn N ngày), tên, thời gian,
   mức giảm. Bấm thẻ mở trang chi tiết #/uu-dai/<mã thẻ>: ảnh đầu trang, bốn ô
   tóm tắt (ưu đãi, thời gian, áp dụng, mã), mã kèm nút chép, chi tiết, điều
   kiện và nút Đặt bánh ở đáy màn. Chữ lấy từ thẻ máy chủ (khuyen_mai.the_web:
   dòng đầu "điều kiện" là mức giảm) hay thẻ Marketing soạn trong trình biên tập. */
export const UD = reactive({mo: ''});
function diToi(duong, win = window) {
  win.history.pushState({vgb: 1}, '', diaChiMan(laMienSach(win.location.hostname), duong, win.location.pathname, win.location.search));
  win.dispatchEvent(new win.PopStateEvent('popstate', {state: {vgb: 1}}));
  if (win.scrollTo) win.scrollTo(0, 0);
}
export function moUuDai(id, win = window) { diToi(id ? '#/uu-dai/' + encodeURIComponent(id) : '#/uu-dai', win); }
const MOT_LAN = /dùng một lần/i;
/* THUẦN: thẻ ERP ghi mức giảm ở dòng đầu điều kiện; còn lại là điều kiện. */
export function tachUuDai(k) {
  const ds = dong(k.dieu_kien), erp = k.nguon === 'erp';
  return {muc: erp ? (ds[0] || '') : '', dk: erp ? ds.slice(1) : ds};
}
/* THUẦN: thời gian chạy của ưu đãi, gọn một dòng. */
export function thoiGianUuDai(k) {
  if (k.bat_dau && k.ket_thuc) return k.bat_dau === k.ket_thuc ? ngay(k.bat_dau) : ngay(k.bat_dau) + ' - ' + ngay(k.ket_thuc);
  if (k.ket_thuc) return t('ud_den', 'Đến') + ' ' + ngay(k.ket_thuc);
  if (k.bat_dau) return t('ud_tu', 'Từ') + ' ' + ngay(k.bat_dau);
  return t('ud_dang_dien_ra', 'Đang diễn ra');
}
/* THUẦN: nhãn hạn trên thẻ: Sắp diễn ra, Ngày cuối, Còn N ngày (7 ngày cuối). */
export function hanUuDai(k, homNay) {
  if (k.bat_dau && k.bat_dau > homNay) return t('sap_dien_ra', 'Sắp diễn ra');
  const con = ngayCon(k.ket_thuc, homNay);
  if (con === 0) return t('ud_ngay_cuoi', 'Ngày cuối');
  if (con != null && con > 0 && con <= 7) return t('ud_con_ngay', 'Còn {so} ngày', {so: con});
  return '';
}
/* THUẦN: bốn ô tóm tắt đầu trang chi tiết. */
export function oUuDai(k) {
  const {muc, dk} = tachUuDai(k);
  /* dung_web 1 chỉ nói chắc được phần web (kênh có thể chỉ mở Website);
     dung_web 0 chỉ ghi "Tại cửa hàng" khi chính máy chủ nói vậy. */
  const ap = k.dung_web === 1 ? t('ud_dat_web', 'Đặt bánh trên web')
    : (k.dung_web === 0 && dk.some(x => /cửa hàng|quầy/i.test(x)) ? t('ud_tai_quay', 'Tại cửa hàng')
      : (dieuKien(k) || t('ud_xem_dk', 'Xem điều kiện bên dưới')));
  const ma = k.ma_uu_dai || (dk.some(x => MOT_LAN.test(x)) ? t('ud_ma_rieng', 'The Vagabond gửi riêng từng khách') : t('ud_khong_ma', 'Không cần mã'));
  return [
    {nhan: t('ud_o_uu_dai', 'Ưu đãi'), chu: muc || k.nhan || k.nhom || t('ud_o_uu_dai', 'Ưu đãi'), lop: 'luong'},
    {nhan: t('ud_o_thoi_gian', 'Thời gian'), chu: thoiGianUuDai(k)},
    {nhan: t('ud_o_ap_dung', 'Áp dụng'), chu: ap},
    {nhan: t('ud_o_ma', 'Mã'), chu: ma}
  ];
}
const anhUuDai = k => (anToan(k.anh) ? k.anh : '');
/* THUẦN: thẻ chưa có ảnh thì nền hiện mức giảm gọn (phần trước dấu phẩy), không lặp tên. */
export function chuNen(k, muc) { return String(muc || '').split(',')[0].trim() || k.nhan || k.nhom || t('ud_o_uu_dai', 'Ưu đãi'); }
export const TheUuDai = {
  name: 'TheUuDai',
  props: {k: Object, homNay: String},
  render() {
    const k = this.k, anh = anhUuDai(k), han = hanUuDai(k, this.homNay), {muc} = tachUuDai(k);
    return h('a', {class: 'td-the ud-the' + lopChon(k), href: hrefSach('#/uu-dai/' + encodeURIComponent(k.id)), 'data-khoi': k.id, 'data-ud': k.id,
      onClick: e => { e.preventDefault(); if (ND.xemThu) chonKhoi(k.id); else moUuDai(k.id); }}, [
      h('div', {class: 'td-anh ud-anh' + (anh ? '' : ' ud-nen')}, [
        anh ? h('img', {src: anh, alt: k.mo_ta_anh || '', loading: 'lazy'}) : h('span', {class: 'ud-nen-chu', 'aria-hidden': 'true'}, chuNen(k, muc)),
        (k.nhan || k.nhom) ? h('span', {class: 'td-bp'}, k.nhan || k.nhom) : null,
        han ? h('span', {class: 'td-gap'}, han) : null]),
      h('div', {class: 'td-nd'}, [
        h('h2', null, k.tieu_de),
        h('p', {class: 'td-meta'}, thoiGianUuDai(k)),
        h('div', {class: 'td-duoi'}, [
          h('span', {class: 'td-luong ud-muc'}, muc || (k.ma_uu_dai ? t('ma_uu_dai', 'Mã ưu đãi') + ' ' + k.ma_uu_dai : t('xem_chi_tiet_muc', 'Xem chi tiết'))),
          h('span', {class: 'td-mui', 'aria-hidden': 'true'}, '→')])])
    ]);
  }
};
export const ChepMa = {
  props: {ma: String},
  data() { return {bao: ''}; },
  methods: {
    async chep() {
      try {
        await navigator.clipboard.writeText(this.ma);
        this.bao = t('ud_da_chep', 'Đã chép mã');
      } catch (e) { this.bao = t('ud_chep_loi', 'Chưa chép được, quý khách giữ lâu vào mã để chép.'); }
    }
  },
  render() {
    return h('div', {class: 'ud-ma'}, [
      h('div', {class: 'ud-ma-chu'}, [h('span', null, t('ma_uu_dai', 'Mã ưu đãi')), h('b', null, this.ma)]),
      h('button', {class: 'ud-chep', type: 'button', onClick: this.chep}, t('ud_chep', 'Chép mã')),
      h('p', {class: 'ud-ma-bao', role: 'status'}, this.bao)
    ]);
  }
};
export const ChiTietUuDai = {
  name: 'ChiTietUuDai',
  props: {k: Object, homNay: String},
  render() {
    const k = this.k, anh = anhUuDai(k), han = hanUuDai(k, this.homNay), {dk} = tachUuDai(k), them = dieuKien(k);
    const dsDk = [...(them ? [them] : []), ...dk];
    const rieng = anToan(k.lien_ket) ? k.lien_ket : '';
    /* Ưu đãi chỉ dùng tại cửa hàng thì không mời đặt bánh trên web. */
    const duong = rieng || (k.dung_web === 0 ? '' : '#/dat-truoc');
    return h('article', {class: 'td-chi-tiet ud-chi-tiet' + lopChon(k), 'data-khoi': k.id, 'data-ud': k.id}, [
      h('div', {class: 'td-hero' + (anh ? '' : ' ud-nen')}, [
        anh ? h('img', {src: anh, alt: k.mo_ta_anh || '', loading: 'eager'}) : null,
        h('a', {class: 'td-lui', href: hrefSach('#/uu-dai'), 'aria-label': t('ud_ve_ds', 'Về danh sách ưu đãi'), onClick: e => { e.preventDefault(); moUuDai(''); }}, '←'),
        h('div', {class: 'td-h'}, [
          h('p', {class: 'td-tren'}, [k.nhan || k.nhom, han || t('ud_dang_dien_ra', 'Đang diễn ra')].filter(Boolean).join(' · ')),
          h('h1', null, k.tieu_de)])]),
      h('div', {class: 'td-luoi'}, oUuDai(k).map(o => h('div', {class: 'td-o' + (o.lop ? ' td-o-' + o.lop : '')}, [h('span', null, o.nhan), h('b', null, o.chu)]))),
      k.ma_uu_dai ? h(ChepMa, {ma: k.ma_uu_dai, key: k.ma_uu_dai}) : null,
      k.noi_dung ? h('section', {class: 'td-muc'}, [h('h2', null, t('ud_chi_tiet', 'Chi tiết')), h(DoanGap, {chu: k.noi_dung})]) : null,
      dsDk.length ? h('section', {class: 'td-muc'}, [h('h2', null, t('ud_dieu_kien', 'Điều kiện')), h('ul', null, dsDk.map(x => h('li', null, x)))]) : null,
      duong ? h('div', {class: 'td-day'}, [h('a', {class: 'td-ung', href: rieng ? duong : hrefSach(duong),
        onClick: rieng ? undefined : e => { e.preventDefault(); diToi(duong); }}, rieng ? (k.nut || t('xem_chi_tiet_muc', 'Xem chi tiết')) : t('ud_dat_banh', 'Đặt bánh ngay'))]) : null
    ]);
  }
};
/* Chưa có nội dung (đang tải hay tải lỗi) thì báo đúng trạng thái cho CẢ danh sách
   lẫn link chi tiết, không báo "chưa có ưu đãi" (Codex PR #548: lỗi 503 kẹt Đang tải). */
function ChiTietUuDaiNeuMo(ds, homNay) {
  if (!ND.daTai && !ND.xemThu) {
    if (ND.loiTai) return h('p', {class: 'cm-rong ud-loi-tai', role: 'status'}, t('ud_loi_tai', 'Chưa tải được ưu đãi. Quý khách tải lại trang hoặc nhắn fanpage The Vagabond nhé.'));
    return h('p', {class: 'cm-rong ud-dang-tai', role: 'status'}, t('ud_dang_tai', 'Đang tải ưu đãi...'));
  }
  if (!UD.mo) return null;
  const k = ds.find(x => x.id === UD.mo);
  if (k) return h(ChiTietUuDai, {k, homNay, key: k.id});
  return h('div', {class: 'td-het'}, [h('p', {class: 'cm-rong'}, t('ud_het', 'Ưu đãi này đã kết thúc. Quý khách xem các ưu đãi khác nhé.')),
    h('a', {class: 'cm-nut', href: hrefSach('#/uu-dai'), onClick: e => { e.preventDefault(); moUuDai(''); }}, t('ud_xem_khac', 'Xem các ưu đãi đang có'))]);
}
const LOC = reactive({uu_dai: {tim: '', nhom: ''}, tuyen_dung: {tim: '', nhom: ''}, tiec: {tim: '', nhom: ''}});
export function dsMuc(loai, homNay = ngayVN()) {
  return (ND.khoi || []).filter(k => k.loai === loai && (ND.xemThu || khachThay(k, homNay)));
}
const RONG = {uu_dai: 'Chưa có ưu đãi trong nhóm này. Quý khách có thể xem các nhóm khác.', tiec: 'Chưa có tiệc nào đang mở. Quý khách vui lòng quay lại sau.', tuyen_dung: 'Hiện chưa có vị trí nào đang tuyển trong nhóm này. Bạn quay lại sau nhé.'};
export const ChuyenMuc = {
  name: 'ChuyenMuc',
  props: {loai: String},
  render() {
    const loai = this.loai, homNay = ngayVN(), tt = LOC[loai], ds = dsMuc(loai, homNay);
    if (loai === 'tuyen_dung') { const rieng = DanhSachTuyen(ds, homNay); if (rieng) return h('div', {id: 'noi-' + loai}, [rieng]); }
    if (loai === 'uu_dai') { const rieng = ChiTietUuDaiNeuMo(ds, homNay); if (rieng) return h('div', {id: 'noi-' + loai}, [rieng]); }
    const nhom = [...new Set(ds.map(k => k.nhom).filter(Boolean))];
    const loc = ds.filter(k => (!tt.nhom || k.nhom === tt.nhom) && [k.tieu_de, k.nhom, k.noi_lam, k.dia_diem, k.noi_dung].join(' ').toLocaleLowerCase('vi').includes(tt.tim.toLocaleLowerCase('vi')));
    const goiY = t('tim_muc', 'Tìm theo tên, nhóm hoặc nơi làm');
    return h('div', {id: 'noi-' + loai}, [
      h('div', {class: 'cm-loc'}, ds.length > 3 ? [h('input', {type: 'search', placeholder: goiY, 'aria-label': goiY, value: tt.tim, onInput: e => { tt.tim = e.target.value; }})] : []),
      h('div', {class: 'cm-chips'}, nhom.length ? ['', ...nhom].map(n => h('button', {'aria-pressed': String(n === tt.nhom), onClick: () => { tt.nhom = n; }}, n || t('tat_ca_muc', 'Tất cả'))) : []),
      h('div', {class: 'cm-danh-sach' + (loai === 'tuyen_dung' || loai === 'uu_dai' ? ' td-ds' : '')}, loc.length ? loc.map(k => h(loai === 'tuyen_dung' && k.ma ? TheTuyen : (loai === 'uu_dai' ? TheUuDai : TheMuc), {k, homNay, key: k.id})) : [h('p', {class: 'cm-rong'}, t(loai + '_rong', RONG[loai]))])
    ]);
  }
};

