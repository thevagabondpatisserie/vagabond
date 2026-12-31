/* v630: kho của trang Bánh sỉ (/banh-si) bản Vue (anh Việt chốt 02/11/2026).

   Hai lớp: người ngoài thấy trang hợp tác KHÔNG có giá và form đăng ký; khách
   sỉ đã duyệt đăng nhập bằng mã Zalo (cookie riêng vgb_khach_si, phiên Guest)
   rồi đặt theo bảng giá RIÊNG của mình.

   Mọi số tiền của đơn đã gửi đọc từ máy chủ (banh_si.dat, banh_si.toi). Số
   tạm tính trước khi gửi là bản HIỆN: giá lấy từ bảng giá máy chủ trả trong
   phiên, máy chủ đọc lại giá riêng lúc lập đơn và không nhận giá từ đây.
   Không v-html: chữ của khách và của Marketing luôn là chữ. */
import {reactive, watch} from '../lib/vue.esm-browser.prod.js';
import {t} from '../kho/chu.js';
import {doc as docApi, ghi as ghiApi} from '../kho/api.js';
import * as T from '../kho/thuan.js';
import {taoPhuong} from '../banh/o-phuong.js';
import {DAYS} from '../banh/du-lieu.js';

const PHUT_HOI = 8000, LAN_HOI_TOI_DA = 90, SL_TOI_DA = 5000;

function homNayVN() { return new Intl.DateTimeFormat('en-CA', {timeZone: 'Asia/Ho_Chi_Minh', year: 'numeric', month: '2-digit', day: '2-digit'}).format(new Date()); }
function uuid() {
  try { if (window.crypto && crypto.randomUUID) return crypto.randomUUID(); } catch (e) { /* trình duyệt cũ */ }
  return 'xxxxxxxx-xxxx-4xxx-8xxx-xxxxxxxxxxxx'.replace(/x/g, () => (Math.random() * 16 | 0).toString(16));
}

/* Môi trường: ca kiểm thay mạng, đồng hồ, hẹn giờ. */
const MT = {ghi: ghiApi, doc: docApi, hen: (f, ms) => setTimeout(f, ms), huyHen: id => clearTimeout(id), homNay: homNayVN, uuid};
export function datMoiTruong(m) { Object.assign(MT, m || {}); }

export const LOAI_HINH = [['cafe', 'bsi_lh_cafe', 'Quán cà phê'], ['khach_san', 'bsi_lh_ks', 'Khách sạn'], ['nha_hang', 'bsi_lh_nh', 'Nhà hàng'], ['khac', 'bsi_lh_khac', 'Khác']];
export const LUONG = [['duoi_50', 'bsi_luong_1', 'Dưới 50 cái'], ['50_200', 'bsi_luong_2', '50 - 200 cái'], ['tren_200', 'bsi_luong_3', 'Trên 200 cái']];
/* v769 (#704): quán mới chọn nhu cầu khi đăng ký. Mã trùng banh_si.NHU_CAU (ca thu_banh_si_thu_769 so hai bên). */
export const NHU_CAU = [['thu_banh', 'bsi769_nc_thu', 'Thử bánh'], ['bang_gia', 'bsi769_nc_gia', 'Nhận bảng giá']];

export const SI = reactive({
  man: 'cho',            /* cho | ngoai | dat | tai_khoan | xong */
  otp: 1,
  kenhMa: {zalo: 1, whatsapp: 1}, /* v767: kênh nhận mã đang mở (banh_si.san_sang). */
  /* v769 (#704): bỏ ô mã số thuế khỏi đăng ký (lấy khi cần xuất hoá đơn), thêm nhu cầu, mặc định Thử bánh. */
  dk: {nhu_cau: 'thu_banh', ten_quan: '', sdt: '', loai_hinh: '', luong: '', ghi_chu: '', gui: false, xong: '', xong_nc: '', xong_bang: 0, loi: '', maLan: ''},
  /* v722: thẻ đang mở ở trang ngoài: 'dk' Quán mới đăng ký (mặc định), 'dn' Đã có tài khoản. */
  the: 'dk',
  dn: {sdt: '', ma: '', buoc: 'sdt', gui: false, loi: '', song: 0, kenh: 'zalo'},
  toi: null,
  /* v1188: địa chỉ tách như màn Thông tin đơn hàng: giao.dia_chi là số nhà, tên đường; oPh.phuong là mã phường ở
     ô Phường giao. oPh.goc là địa chỉ quán đã lưu lúc điền sẵn, để đơn không sửa gì thì gửi lại đúng từng chữ. */
  cauHinh: {},
  ngay: '', sl: {}, ghiChu: '', giao: {dia_chi: '', nguoi_nhan: '', sdt_nhan: ''}, oPh: {phuong: '', phTim: '', phMo: false, goc: null}, dangGui: false, loi: '', maLan: '', bao: '',
  /* v1255: phí giao hãng báo cho đúng nơi giao và ngày trong khoa; so null là hãng chưa báo được. */
  phi: {khoa: '', so: null, dang: false},
  kq: null, trangThai: '', lanHoi: 0, henHoi: null,
  qrNo: null, dangQr: false, loiQr: '',
  dangQrDon: '', loiQrDon: '',
  dangDongY: '', loiDongY: ''
});

/* ---------------- phép thuần (ca kiểm gọi thẳng) ---------------- */
export function chuanSdt(s) { let x = String(s || '').replace(/[\s.()+-]/g, ''); if (x.startsWith('84')) x = '0' + x.slice(2); return /^0[35789][0-9]{8}$/.test(x) ? x : ''; }
export function congNgay(iso, n) {
  const p = String(iso || '').split('-').map(Number);
  const d = new Date(Date.UTC(p[0], (p[1] || 1) - 1, p[2] || 1) + n * 86400000);
  return d.toISOString().slice(0, 10);
}
export function dm(iso) { const p = String(iso || '').slice(0, 10).split('-'); return p.length === 3 ? p[2] + '/' + p[1] : ''; }
const THU = ['CN', 'T2', 'T3', 'T4', 'T5', 'T6', 'T7'];
export function thu(iso) { const p = String(iso || '').split('-').map(Number); return THU[new Date(Date.UTC(p[0], p[1] - 1, p[2])).getUTCDay()]; }
/* Các ngày giao đầu tiên còn nhận, bắt đầu từ ngày sớm nhất máy chủ trả. v1188: hàng ngày cuộn ngang nên bày hai
   tuần; chữ trên ô (Ngày mai, Thứ 5) lấy từ đúng hàm nhanNgay của màn Đặt bánh trước. */
export function dsNgay(som, homNay, so = 14) {
  if (!som) return [];
  const goc = homNay || som, lech = Math.round((Date.parse(som) - Date.parse(goc)) / 86400000);
  return Array.from({length: so}, (_, i) => Object.assign({iso: congNgay(som, i)}, T.nhanNgay(lech + i, goc + 'T00:00:00', DAYS, t)));
}

/* v1188: ô Phường giao dùng chung với màn Thông tin đơn hàng (banh/o-phuong.js). */
export const PHUONG = taoPhuong({co: SI.oPh, ds: () => (SI.cauHinh && SI.cauHinh.phuong) || [], khiDoi: () => { SI.loi = ''; }, baoNgoai: false});
/* Nơi giao gửi máy chủ. Quán không đổi gì so với địa chỉ đã lưu thì gửi lại nguyên văn dòng đã lưu, để sổ địa chỉ
   không sinh thêm dòng; có đổi thì gửi số nhà, tên đường kèm mã phường, máy chủ ghép tên phường. */
export function giaoGui() {
  const g = SI.giao, {phuong, goc} = SI.oPh, dc = g.dia_chi.trim(), nguoi = {nguoi_nhan: g.nguoi_nhan.trim(), sdt_nhan: g.sdt_nhan.trim()};
  if (goc && goc.dia_chi && dc === goc.duong && phuong === goc.phuong) return {dia_chi: goc.dia_chi, ...nguoi};
  return {dia_chi: dc, ...(phuong ? {phuong} : {}), ...nguoi};
}
function dienGiao(r) {
  const phuong = r.phuong_ma || '', duong = phuong ? (r.duong || '') : (r.dia_chi || '');
  Object.assign(SI.giao, {dia_chi: duong, nguoi_nhan: r.nguoi_nhan || '', sdt_nhan: r.sdt_nhan || ''});
  Object.assign(SI.oPh, {phuong, goc: {dia_chi: r.dia_chi || '', duong, phuong}});
}
export function tienVN(n) { return Math.round(Number(n) || 0).toLocaleString('vi-VN').replace(/,/g, '.') + ' đ'; }
export function kepSl(v) { const n = Math.floor(Number(String(v).replace(/[^0-9]/g, '')) || 0); return Math.max(0, Math.min(SL_TOI_DA, n)); }

/* v890: giá một cái theo số cái của món trong đơn, cùng luật gia_si.gia_theo_sl ở máy chủ
   (máy chủ vẫn tính lại lúc gửi). Món không có mức thì giá phẳng. */
export function giaSl(m, sl) {
  const muc = (m.muc && m.muc.length) ? m.muc : [[1, m.gia]];
  let g = 0;
  for (const [tu, gia] of muc) if (sl >= tu || !g) g = gia;
  return g;
}
/* v890: chữ mức giá dưới tên món: "Từ 50 cái 32.000 đ · Từ 200 cái 30.000 đ". */
export function mucKhac(m) { return (m.muc || []).slice(1).map(([tu, gia]) => ({tu, gia})); }

export function dongChon() {
  const mon = (SI.toi && SI.toi.mon) || [];
  return mon.filter(m => (SI.sl[m.ma] || 0) > 0).map(m => {
    const sl = SI.sl[m.ma], gia = giaSl(m, sl);
    return {ma: m.ma, ten: m.ten, sl, gia, tien: gia * sl};
  });
}
export function tamTinh() {
  const d = dongChon();
  return {so_mon: d.length, so_cai: d.reduce((a, x) => a + x.sl, 0), tong: d.reduce((a, x) => a + x.tien, 0)};
}

/* v1255 (anh Việt 30/12/2026): đơn từ mức phi_nguong trở lên miễn phí giao, dưới mức thì cộng phí theo quãng
   đường. Trang chỉ hiện; máy chủ tính lại lúc gửi, khác số đang hiện thì trả số mới để quán xem lại. */
const CHO_GO = 700;
function duDiaChi() { return SI.giao.dia_chi.trim().length >= (SI.oPh.phuong ? 4 : 8); }
function khoaPhi() { const g = giaoGui(); return [SI.ngay, g.phuong || '', g.dia_chi].join('|'); }
function nguongPhi() { return SI.toi && SI.toi.phi_nguong != null ? Number(SI.toi.phi_nguong) : null; }
/* tt: '' (chưa chọn món) | mien_phi | cho_dia_chi | dang | co_phi | chua_ro. phi: số tiền cộng vào đơn. */
export function phiDon() {
  const tong = tamTinh().tong, nguong = nguongPhi();
  const ra = (tt, phi = 0) => ({tt, phi, nguong, thieu: Math.max(0, nguong - tong)});
  if (nguong === null || !tong) return ra('');
  if (tong >= nguong) return ra('mien_phi');
  if (!duDiaChi() || !SI.ngay) return ra('cho_dia_chi');
  if (SI.phi.khoa !== khoaPhi()) return ra('dang');
  return SI.phi.so === null ? ra('chua_ro') : ra('co_phi', SI.phi.so);
}
export async function napPhi() {
  const khoa = khoaPhi();
  if (SI.phi.dang === khoa) return;
  SI.phi.dang = khoa;
  let so = null;
  try {
    const r = await MT.ghi('vagabond.si_phi_giao.bao_phi', {giao: giaoGui(), ngay: SI.ngay});
    if (r && r.phi != null) so = Number(r.phi);
  } catch (e) { /* chưa báo được phí: Sales báo sau, đơn vẫn gửi được */ }
  /* Quán đã đổi địa chỉ hoặc ngày trong lúc chờ thì bỏ câu trả lời cũ. */
  if (SI.phi.dang === khoa) SI.phi.dang = false;
  if (khoa === khoaPhi()) Object.assign(SI.phi, {khoa, so});
}
let henPhi = null;
watch(() => (phiDon().tt === 'dang' ? khoaPhi() : ''), k => {
  if (henPhi) { MT.huyHen(henPhi); henPhi = null; }
  if (k) henPhi = MT.hen(() => { henPhi = null; if (phiDon().tt === 'dang') return napPhi(); }, CHO_GO);
});

export function loiTruocGui() {
  if (!SI.ngay) return t('bsi_loi_ngay', 'Chọn ngày giao.');
  if (SI.toi && SI.ngay < SI.toi.ngay_som) return t('bsi_loi_ngay_som', 'Ngày giao sớm nhất là {ngay}.', {ngay: dm(SI.toi.ngay_som)});
  if (!dongChon().length) return t('bsi_loi_mon', 'Chọn ít nhất một món với số lượng lớn hơn 0.');
  if (SI.giao.dia_chi.trim().length < (SI.oPh.phuong ? 4 : 8)) return t('bsi1102_loi_dc', 'Quý khách vui lòng điền địa chỉ giao: số nhà, tên đường, phường.');
  if (SI.giao.sdt_nhan.trim() && !/^0\d{8,10}$/.test(SI.giao.sdt_nhan.replace(/[\s.()+-]/g, '').replace(/^84/, '0'))) return t('bsi1102_loi_sdt', 'Số điện thoại người nhận chưa đúng.');
  return '';
}

/* ---------------- hành động ---------------- */
function docLoi(kq) {
  try { return JSON.parse((kq && kq._server_messages) || '[]').map(x => JSON.parse(x).message).join(' '); } catch (e) { return ''; }
}

/* Bảng phường và các trang chính sách của chân trang: cùng một nguồn với trang đặt bánh. Đọc hỏng thì ô Phường
   giao ẩn, khách ghi phường trong ô địa chỉ như trước. */
async function napCauHinh() {
  try { const c = await MT.doc('vagabond.don_web.cau_hinh_web'); if (c && typeof c === 'object') SI.cauHinh = c; } catch (e) { /* giữ rỗng */ }
}

export async function khoiDong() {
  napCauHinh();
  try { const s = await MT.doc('vagabond.banh_si.san_sang'); SI.otp = s && s.otp ? 1 : 0; if (s && s.kenh_ma) SI.kenhMa = {zalo: s.kenh_ma.zalo ? 1 : 0, whatsapp: s.kenh_ma.whatsapp ? 1 : 0}; } catch (e) { SI.otp = 1; }
  await napToi();
}

export async function napToi() {
  let r = null;
  try { r = await MT.doc('vagabond.banh_si.toi'); } catch (e) { r = null; }
  if (!r || !r.ok) { SI.toi = null; if (SI.man !== 'xong') SI.man = 'ngoai'; return r; }
  SI.toi = r;
  if (!SI.ngay || SI.ngay < r.ngay_som) SI.ngay = r.ngay_som;
  /* Nơi giao lấy từ sổ địa chỉ của quán; quán đang gõ thì giữ chữ đang gõ. */
  if (!SI.giao.dia_chi && !SI.oPh.phuong && r.giao && r.giao.dia_chi) dienGiao(r.giao);
  const co = new Set((r.mon || []).map(m => m.ma));
  for (const k of Object.keys(SI.sl)) if (!co.has(k)) delete SI.sl[k];
  if (SI.man === 'cho' || SI.man === 'ngoai') SI.man = 'dat';
  return r;
}

export function chonNgay(iso) { SI.ngay = iso; SI.loi = ''; }
export function datSl(ma, v) { SI.sl[ma] = kepSl(v); SI.loi = ''; SI.bao = ''; }
export function cong(ma, d) { datSl(ma, (SI.sl[ma] || 0) + d); }

/* "Đặt lại như đơn trước": số lượng đơn cũ, giá hôm nay (máy chủ đã lọc món
   thôi bán). Không mang giá cũ. */
export function datLai() {
  const dt = SI.toi && SI.toi.don_truoc;
  if (!dt) return;
  SI.sl = {};
  for (const d of dt.dong || []) SI.sl[d.ma] = kepSl(d.sl);
  SI.bao = dt.bo ? t('bsi_dat_lai_bo', 'Đã chép đơn {ma}. {so} món thôi bán nên không chép.', {ma: dt.ma, so: dt.bo})
    : t('bsi_dat_lai_xong', 'Đã chép số lượng đơn {ma}, giá theo bảng giá hôm nay.', {ma: dt.ma});
  SI.loi = '';
}

function cauPhiDoi(phi) { return t('bsi1255_phi_moi', 'Phí giao của đơn là {phi}. Quý khách vui lòng xem lại tổng tiền rồi bấm Gửi đơn.', {phi: tienVN(phi)}); }
export async function guiDon() {
  if (SI.dangGui) return;
  const loi = loiTruocGui();
  if (loi) { SI.loi = loi; return; }
  SI.maLan = SI.maLan || MT.uuid();
  SI.dangGui = true; SI.loi = '';
  try {
    /* Bấm gửi khi phí chưa hiện xong: đợi phí, cho quán thấy tổng mới rồi mới gửi. */
    if (phiDon().tt === 'dang') {
      SI.phi.dang = false;
      await napPhi();
      if (phiDon().tt === 'co_phi') { SI.loi = cauPhiDoi(phiDon().phi); return; }
    }
    const p = phiDon();
    const kq = await MT.ghi('vagabond.banh_si.dat', {ma_lan_gui: SI.maLan, du_lieu: {ngay: SI.ngay, ghi_chu: SI.ghiChu.trim(),
      giao: giaoGui(),
      ...(p.nguong === null ? {} : {phi_giao: p.tt === 'co_phi' ? p.phi : null}),
      dong: dongChon().map(d => ({ma: d.ma, sl: d.sl}))}});
    if (kq && kq.ly_do === 'phi_doi') {
      /* Mức miễn phí có thể vừa đổi lúc quán đang mở trang: nhận cùng số phí, không thì trang vẫn hiện Miễn phí. */
      if (SI.toi && kq.nguong != null) SI.toi.phi_nguong = kq.nguong;
      Object.assign(SI.phi, {khoa: khoaPhi(), so: kq.phi == null ? null : Number(kq.phi)});
      SI.loi = kq.phi == null ? t('bsi1255_phi_chua_ro', 'Phí giao hiện chưa báo được. Quý khách bấm Gửi đơn lần nữa, Sales sẽ báo phí sau.') : cauPhiDoi(kq.phi);
      return;
    }
    if (!kq || !kq.ma) throw new Error(docLoi(kq) || t('bsi_loi_gui', 'Chưa gửi được đơn. Kiểm tra mạng rồi bấm lại, đơn không bị gửi trùng.'));
    SI.kq = kq; SI.man = 'xong'; SI.trangThai = kq.trang_thai; SI.lanHoi = 0; SI.maLan = ''; SI.sl = {}; SI.ghiChu = '';
    if (kq.trang_thai === 'cho_tt') henHoi();
    napToi();
  } catch (e) { SI.loi = e.message || t('bsi_loi_gui', 'Chưa gửi được đơn. Kiểm tra mạng rồi bấm lại, đơn không bị gửi trùng.'); }
  finally { SI.dangGui = false; }
}

/* v1256 (Codex #1292): Sales điền, đổi phí giao trong lúc quán đang mở màn này thì tổng đơn, phí, mã QR phải theo số mới. */
function lechSoTien(k, r) {
  return (r.tong != null && r.tong !== k.tong) || (r.phi_tt != null && r.phi_tt !== k.phi_tt) ||
    (r.trang_thai === 'cho_tt' && (k.trang_thai !== 'cho_tt' || (r.con_lai != null && !!k.qr && r.con_lai !== k.qr.so_tien)));
}
/* Quán quay lại trang (máy ngủ, hết lượt tự hỏi, đơn đã thu đủ mà Sales tăng phí) hoặc bấm Cập nhật lại: hỏi lại, để không quét mã QR cũ. */
export function moLaiTrang() {
  if (SI.man !== 'xong' || !SI.kq) return;
  dungHoi(); SI.lanHoi = 0;
  return hoiTrangThai();
}
/* Codex #1292: hai lượt hỏi chồng nhau thì chỉ lượt gửi sau cùng được ghi, phản hồi cũ về muộn bỏ. */
let luotHoi = 0;
export async function hoiTrangThai() {
  const k = SI.kq;
  if (!k) return;
  const luot = ++luotHoi, cu = () => SI.kq !== k || luot !== luotHoi;
  SI.lanHoi += 1;
  try {
    const r = await MT.ghi('vagabond.banh_si.trang_thai_don', {ma: k.ma});
    if (cu()) return;
    if (r && r.trang_thai) SI.trangThai = r.trang_thai;
    if (r) k.cu = lechSoTien(k, r) ? 1 : 0;
    if (k.cu) { /* số đang hiện đã cũ: màn ẩn mã QR và số tiền cho tới khi lấy được đơn mới */
      const moi = await MT.ghi('vagabond.banh_si.qr_don', {ma: k.ma});
      if (cu()) return;
      if (moi && moi.ma === k.ma) { SI.kq = moi; SI.trangThai = moi.trang_thai; }
    }
  } catch (e) { if (cu()) return; /* mạng chập chờn: hỏi lại lượt sau */ }
  if ((SI.trangThai === 'cho_tt' || k.cu) && SI.lanHoi < LAN_HOI_TOI_DA) { dungHoi(); henHoi(); }
}
function henHoi() { SI.henHoi = MT.hen(hoiTrangThai, PHUT_HOI); }
export function dungHoi() { if (SI.henHoi) MT.huyHen(SI.henHoi); SI.henHoi = null; }

export async function moQrNo() {
  if (SI.dangQr) return;
  SI.dangQr = true; SI.loiQr = '';
  try {
    const r = await MT.ghi('vagabond.banh_si.qr_no', {});
    if (!r || !r.ok) throw new Error(docLoi(r) || t('bsi_qr_loi', 'Chưa tạo được mã QR. Nhắn Zalo cho Sales để nhận phiếu thanh toán.'));
    SI.qrNo = r.phieu || [];
    if (SI.toi && r.no) SI.toi.no = r.no;
  } catch (e) { SI.loiQr = e.message; }
  finally { SI.dangQr = false; }
}

/* Codex #531 f4: mở lại QR của MỘT đơn trả trước chưa chuyển tiền (khách đã
   tải lại trang hoặc sang Tài khoản nên SI.kq rỗng). Chỉ gửi mã đơn; máy chủ
   kiểm đơn thuộc khách phiên này và tự tính số tiền, trả đúng hình dạng của
   banh_si.dat nên dùng lại màn kết quả và nhịp hỏi trạng thái. */
export function donChoChuyen() {
  return ((SI.toi && SI.toi.sap_giao) || []).filter(d => d.tra_truoc && d.trang_thai === 'cho_tt' && Number(d.con_lai) > 0);
}
export async function moQrDon(ma) {
  if (SI.dangQrDon) return;
  SI.dangQrDon = ma; SI.loiQrDon = '';
  try {
    const r = await MT.ghi('vagabond.banh_si.qr_don', {ma});
    if (!r || !r.ma) throw new Error(docLoi(r) || t('bsi_qr_don_loi', 'Chưa mở được mã QR của đơn. Tải lại trang rồi thử lại.'));
    dungHoi();
    SI.kq = r; SI.trangThai = r.trang_thai; SI.lanHoi = 0; SI.man = 'xong';
    if (r.trang_thai === 'cho_tt') henHoi();
  } catch (e) { SI.loiQrDon = e.message || t('bsi_qr_don_loi', 'Chưa mở được mã QR của đơn. Tải lại trang rồi thử lại.'); }
  finally { SI.dangQrDon = ''; }
}

/* v770 (#704 đợt 2): đơn Sales đề xuất ngày giao khác ngày khách muốn. */
export function donChoDongY() {
  return ((SI.toi && SI.toi.sap_giao) || []).filter(d => d.lich === 'cho_khach' && d.ngay_xn);
}
export async function dongYLich(ma, ngay) {
  if (SI.dangDongY) return;
  SI.dangDongY = ma; SI.loiDongY = '';
  try {
    const r = await MT.ghi('vagabond.banh_si.dong_y_lich', {ma, ngay});
    if (!r || !r.ok) throw new Error(docLoi(r) || t('bsi770_dong_y_loi', 'Chưa lưu được. Tải lại trang rồi thử lại.'));
    await napToi();
  } catch (e) { SI.loiDongY = e.message || t('bsi770_dong_y_loi', 'Chưa lưu được. Tải lại trang rồi thử lại.'); }
  finally { SI.dangDongY = ''; }
}

/* Đăng ký hợp tác (người ngoài). */
export function loiDangKy() {
  const d = SI.dk;
  if (!NHU_CAU.some(x => x[0] === d.nhu_cau)) return t('bsi769_loi_nc', 'Chọn Thử bánh hoặc Nhận bảng giá.');
  if (d.ten_quan.trim().length < 2) return t('bsi_dk_loi_ten', 'Điền tên quán hoặc tên công ty.');
  if (!chuanSdt(d.sdt)) return t('bsi_dk_loi_sdt', 'Điền số điện thoại di động có Zalo.');
  if (!d.loai_hinh) return t('bsi_dk_loi_loai', 'Chọn loại hình.');
  if (!d.luong) return t('bsi_dk_loi_luong', 'Chọn lượng bánh dự kiến mỗi tuần.');
  return '';
}
export async function guiDangKy() {
  const d = SI.dk;
  if (d.gui) return;
  const loi = loiDangKy();
  if (loi) { d.loi = loi; return; }
  d.maLan = d.maLan || MT.uuid();
  d.gui = true; d.loi = '';
  /* Biên nhận theo nhu cầu ĐÃ GỬI, không theo nút bấm sau đó (Codex #707). */
  const nc = d.nhu_cau;
  try {
    const r = await MT.ghi('vagabond.banh_si.dang_ky', {ma_lan_gui: d.maLan, du_lieu: {nhu_cau: nc, ten_quan: d.ten_quan.trim(),
      sdt: d.sdt.trim(), loai_hinh: d.loai_hinh, luong: d.luong, ghi_chu: d.ghi_chu.trim()}});
    if (!r || !r.ok) throw new Error(docLoi(r) || t('bsi_dk_loi_gui', 'Chưa gửi được. Bấm gửi lại hoặc gọi cho chúng tôi.'));
    d.xong = r.ma || 'ok'; d.xong_nc = nc; d.xong_bang = r.bang_gia ? 1 : 0;
  } catch (e) { d.loi = e.message; }
  finally { d.gui = false; }
}

/* Đăng nhập bằng mã Zalo. */
const LY_DO = {
  chua_mo_si: ['bsi_dn_chua_mo', 'Số này chưa được mở đặt sỉ. Bấm Đăng ký nhận bảng giá, Sales sẽ nhắn Zalo cho quý khách.'],
  can_doi_chieu: ['bsi_dn_doi_chieu', 'Số này đang gắn với nhiều khách. Nhắn Zalo cho Sales để đối chiếu.'],
  gui_qua_nhieu: ['bsi_dn_qua_nhieu', 'Đã gửi nhiều mã. Chờ 30 phút rồi thử lại.'],
  khong_gui_duoc: ['bsi_dn_khong_gui', 'Chưa gửi được mã qua Zalo. Kiểm tra số có dùng Zalo rồi thử lại.'],
  ma_khong_dung: ['tv767_si_sai_ma', 'Mã chưa đúng. Kiểm tra tin nhắn vừa nhận rồi gõ lại.'],
  ma_het_han: ['bsi_dn_het_han', 'Mã đã hết hạn. Bấm gửi lại mã.'],
  sai_qua_nhieu: ['bsi_dn_sai_nhieu', 'Gõ sai quá nhiều lần. Bấm gửi lại mã mới.'],
  chua_mo: ['tv767_si_dn_tat', 'Đăng nhập bằng mã xác thực đang tạm tắt. Nhắn Zalo cho Sales để đặt hàng.']
};
/* v767: gửi hỏng thì mời khách bấm nút kênh còn lại, không tự gửi kênh kia. */
function cauKenhLoi(k) {
  return k === 'whatsapp' ? t('tv767_loi_wa', 'Chưa gửi được mã qua WhatsApp. Kiểm tra số có dùng WhatsApp, hoặc bấm Nhận mã qua Zalo.')
    : t('tv767_loi_zalo', 'Chưa gửi được mã qua Zalo. Bấm Nhận mã qua WhatsApp để nhận bằng cách khác.');
}
function cauLyDo(ly) { const x = LY_DO[ly]; return x ? t(x[0], x[1]) : t('bsi_dn_loi', 'Chưa đăng nhập được. Thử lại sau ít phút.'); }

export async function guiMa(kenh) {
  const d = SI.dn;
  if (d.gui) return;
  d.kenh = kenh === 'whatsapp' ? 'whatsapp' : 'zalo';
  if (!chuanSdt(d.sdt)) { d.loi = t('bsi_dk_loi_sdt', 'Điền số điện thoại di động có Zalo.'); return; }
  d.gui = true; d.loi = '';
  try {
    const r = await MT.ghi('vagabond.banh_si.gui_ma', {sdt: d.sdt.trim(), kenh: d.kenh});
    if (r && r.ok) { d.buoc = 'ma'; d.song = r.song_giay || 300; }
    else d.loi = r && (r.ly_do === 'khong_gui_duoc' || (r.ly_do === 'chua_mo' && r.kenh)) ? cauKenhLoi(r.kenh || d.kenh) : cauLyDo(r && r.ly_do);
  } catch (e) { d.loi = cauLyDo(''); }
  finally { d.gui = false; }
}
export async function xacThuc() {
  const d = SI.dn;
  if (d.gui) return;
  if (!/^[0-9]{6}$/.test(String(d.ma || '').trim())) { d.loi = t('bsi_dn_6so', 'Mã gồm 6 số.'); return; }
  d.gui = true; d.loi = '';
  try {
    const r = await MT.ghi('vagabond.banh_si.xac_thuc', {sdt: d.sdt.trim(), ma: String(d.ma).trim()});
    if (r && r.ok) { d.buoc = 'sdt'; d.ma = ''; await napToi(); }
    else d.loi = cauLyDo(r && r.ly_do);
  } catch (e) { d.loi = cauLyDo(''); }
  finally { d.gui = false; }
}
export async function thoat() {
  try { await MT.ghi('vagabond.banh_si.thoat', {}); } catch (e) { /* vẫn đưa về trang ngoài */ }
  dungHoi();
  Object.assign(SI, {toi: null, man: 'ngoai', sl: {}, kq: null, qrNo: null, ngay: '', loiQrDon: '', giao: {dia_chi: '', nguoi_nhan: '', sdt_nhan: ''}});
  Object.assign(SI.oPh, {phuong: '', phTim: '', phMo: false, goc: null});
}
export function sangMan(m) { SI.man = m; SI.loi = ''; SI.loiQrDon = ''; if (m !== 'xong') dungHoi(); }
