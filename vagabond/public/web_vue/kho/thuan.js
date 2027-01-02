/* Các phép THUẦN của trang đặt bánh bản Vue. Không chạm DOM, không gọi mạng,
   không đọc biến toàn cục: node chạy thẳng được (vagabond/khung/kiem_thu/
   hanh_vi/web_vue_thuan.mjs).

   Phần lớn chép NGUYÊN luật từ banh.html cũ (#205, #367, v589), đổi duy nhất
   một chỗ: chữ hiện cho khách đi qua tham số `t(khoa, macDinh, thay)` thay vì
   gọi thẳng chuWeb toàn cục. */

export const NGUONG_TON = 10; /* trên mức này thì không khoe số nữa */

export const t0 = (k, macDinh, thay) => String(macDinh || '').replace(/\{([a-z_]+)\}/g,
  (g, x) => (thay && Object.prototype.hasOwnProperty.call(thay, x) ? String(thay[x]) : g));

export function tienVN(n) {
  /* 1250000 -> "1.250.000 đ". Không dùng toLocaleString vì node của máy CI có
     thể thiếu dữ liệu ngôn ngữ vi-VN. */
  return String(Math.round(Number(n) || 0)).replace(/\B(?=(\d{3})+(?!\d))/g, '.') + ' đ';
}

export function dmy(d) {
  return String(d.getDate()).padStart(2, '0') + '/' + String(d.getMonth() + 1).padStart(2, '0');
}

export function isoNgay(d) {
  /* yyyy-mm-dd theo giờ địa phương. KHÔNG dùng toISOString vì quy về UTC,
     ở múi +07 buổi tối bị lùi mất một ngày. */
  return d.getFullYear() + '-' + String(d.getMonth() + 1).padStart(2, '0') + '-' + String(d.getDate()).padStart(2, '0');
}

export function lechNgay(homNayIso, ngayIso) {
  if (!homNayIso || !ngayIso) return null;
  const a = new Date(homNayIso + 'T00:00:00'), b = new Date(ngayIso + 'T00:00:00');
  if (isNaN(a.getTime()) || isNaN(b.getTime())) return null;
  return Math.round((b - a) / 86400000);
}

export function ngayTuNeo(ngayIso, lech, moc) {
  /* NGÀY THẬT đang chọn. Ưu tiên ngày đã neo; không có neo mới tính từ độ lệch
     (#205: độ lệch tự nó sai sau nửa đêm). */
  if (ngayIso) {
    const a = new Date(ngayIso + 'T00:00:00');
    if (!isNaN(a.getTime())) return a;
  }
  const t = moc ? new Date(moc) : new Date();
  t.setHours(0, 0, 0, 0);
  const d = new Date(t);
  d.setDate(t.getDate() + (Number(lech) || 0));
  return d;
}

export function nhanNgay(lech, moc, tenThu, t = t0) {
  const tg = moc ? new Date(moc) : new Date();
  tg.setHours(0, 0, 0, 0);
  const d = new Date(tg);
  d.setDate(tg.getDate() + (Number(lech) || 0));
  const thu = (tenThu && tenThu.length === 7) ? tenThu[d.getDay()] : '';
  return {
    ten: lech === 0 ? t('dat_banh_0048b6a40', 'Hôm nay') : lech === 1 ? t('dat_banh_b2d702504', 'Ngày mai') : thu,
    ngay: dmy(d)
  };
}

export function gioToiThieu(lech, gioHienTai, prepHours, tomorrowFrom) {
  if (lech === 0) return Number(gioHienTai) + Number(prepHours);
  if (lech === 1) return Number(tomorrowFrom);
  return 0;
}

export function lichConHopLe(lech, gioBatDau, gioHienTai, prepHours, tomorrowFrom) {
  if (lech === null || lech === undefined) return false;
  if (Number(lech) < 0) return false;
  return Number(gioBatDau) >= gioToiThieu(Number(lech), gioHienTai, prepHours, tomorrowFrom);
}

export function daChotLich(daChonNgay, daChonGio) { return !!daChonNgay && !!daChonGio; }

export function hienTomTatLich(daChon, dangMoLich, gioConHopLe) { return !!daChon && !dangMoLich && !!gioConHopLe; }

export function nhanTon(con, donVi, t = t0) {
  /* Nhãn tồn cho khách đọc, không đổi số thật. Chưa tải hay lỗi thì rỗng:
     không đoán bừa còn hay hết. */
  if (con === null || con === undefined || con === '') return '';
  const n = Number(con);
  if (!isFinite(n)) return '';
  if (n <= 0) return t('dat_banh_053152152', 'Tạm hết');
  if (n <= NGUONG_TON) return t('dat_banh_65a87a844', 'Chỉ còn') + ' ' + n + (donVi ? ' ' + donVi : '');
  return t('dat_banh_9c6b482c5', 'Còn hàng');
}

export function laMienPhi(tienBanh, nguong) {
  const g = Number(nguong) || 0;
  return g > 0 && (Number(tienBanh) || 0) >= g;
}

/* v675 (giám đốc chốt 19/11/2026): miễn phí giao chỉ trong bán kính `kmMien` km
   tính đường thẳng từ điểm xuất hàng. kmMien 0 là không giới hạn; chưa biết
   khoảng cách (chưa có địa chỉ) thì chưa loại. Cùng luật don_web.trong_km_mien_phi. */
export function trongKmMienPhi(km, kmMien) {
  const gh = Number(kmMien) || 0;
  if (gh <= 0 || km === null || km === undefined || km === '') return true;
  const x = Number(km);
  return !Number.isFinite(x) || x <= gh;
}
/* 28/12/2026 (anh Việt chọn): hộp Tết miễn phí giao theo SỐ HỘP, bánh thường giữ mức tiền; đơn có
   cả hai thì đủ một trong hai mức, tiền hộp không cộng vào mức của bánh thường. Cùng luật
   mien_phi_km.xet_hop. hop = {ma, tu, ten, km} do máy chủ trả, null là mùa không khai mức. */
export function xetMienPhi(tienBanh, giam, gio, hop) {
  const tong = Math.trunc(Number(tienBanh) || 0), g = Math.trunc(Number(giam) || 0);
  let so = 0, tienHop = 0;
  if (hop) (gio || []).forEach(o => { if (o.id === hop.ma) { so += o.qty; tienHop += o.qty * (Number(o.price) || 0); } });
  if (so <= 0) return {coHop: false, coThuong: tong > 0, duHop: false, tien: tong - g};
  const thuong = Math.max(0, tong - tienHop);
  return {coHop: true, coThuong: thuong > 0, duHop: so >= hop.tu, tien: thuong - (tong > 0 ? Math.floor(g * thuong / tong) : 0)};
}
export function cauHop(hop, t = t0) {
  const thay = {ten: hop.ten, so: hop.tu, km: Number(hop.km) || 0};
  return thay.km > 0 ? t('mp_hop_km', '{ten}: miễn phí giao nội thành từ {so} hộp, trong bán kính {km} km.', thay)
    : t('mp_hop', '{ten}: miễn phí giao nội thành từ {so} hộp.', thay);
}
/* Dòng miễn phí giao của giỏ có hộp theo mùa. x là kết quả xetMienPhi. */
export function dongMienPhiHop(x, hop, nguong, t = t0, kmMien = 0, trongKm = true, chuaBietKm = false) {
  const g = Number(nguong) || 0, km = Number(kmMien) || 0;
  const dk = cauHop(hop, t) + (x.coThuong && g > 0 ? ' ' + t('mp_hop_banh_thuong', 'Bánh khác: miễn phí giao từ {tien}, không tính tiền hộp.', {tien: tienVN(g)}) : '');
  if (km > 0 && chuaBietKm) return dk;
  if (km > 0 && !trongKm) return t('mien_phi_ngoai_km', 'Địa chỉ ngoài bán kính {km} km nên đơn tính phí giao', {km});
  return x.duHop || laMienPhi(x.tien, g) ? t('dat_banh_7cdc938e9', 'Đơn này được miễn phí giao') : dk;
}
export function dongMienPhi(tienBanh, nguong, t = t0, kmMien = 0, trongKm = true, chuaBietKm = false) {
  const g = Number(nguong) || 0;
  const km = Number(kmMien) || 0;
  if (g <= 0) return t('dat_banh_8b2c2134b', 'chưa gồm phí giao');
  /* Codex #594: chưa biết khoảng cách thì chỉ nêu điều kiện, không hứa đơn này miễn phí. */
  if (km > 0 && chuaBietKm) return t('mien_phi_tu_trong_km', 'Miễn phí giao cho đơn từ {tien} trong bán kính {km} km', {tien: tienVN(g), km});
  if (km > 0 && !trongKm) return t('mien_phi_ngoai_km', 'Địa chỉ ngoài bán kính {km} km nên đơn tính phí giao', {km});
  if (laMienPhi(tienBanh, g)) return t('dat_banh_7cdc938e9', 'Đơn này được miễn phí giao');
  if (km > 0) return t('mien_phi_tu_trong_km', 'Miễn phí giao cho đơn từ {tien} trong bán kính {km} km', {tien: tienVN(g), km});
  return t('dat_banh_d6d862911', 'Miễn phí giao cho đơn từ') + ' ' + tienVN(g);
}

export function trangThaiPhi(tuLay, mienPhi, phi, kieu, t = t0) {
  /* Bốn trạng thái như máy chủ (don_web.quyet_phi_giao) cộng "dự kiến" và
     "chưa chọn". Chưa rõ thì KHÔNG hiện 0 và KHÔNG hiện miễn phí. */
  const p = Number(phi) || 0;
  const phiGiao = t('dat_banh_06a446f5c', 'Phí giao'), tong = t('dat_banh_de995d836', 'Tổng');
  const tamTinh = t('dat_banh_a68e4733f', 'Tạm tính, chưa gồm phí giao');
  if (tuLay) return {nhan: phiGiao, gia_tri: t('dat_banh_750c8c2d4', 'Tự lấy, không tính phí'), phi: 0, tong_nhan: tong};
  if (mienPhi) return {nhan: phiGiao, gia_tri: t('dat_banh_18b7b9c03', 'Miễn phí giao'), phi: 0, tong_nhan: tong};
  if (kieu === 'chinh_xac' && p > 0) return {nhan: phiGiao, gia_tri: tienVN(p), phi: p, tong_nhan: tong};
  if (kieu === 'du_kien' && p > 0) return {nhan: t('dat_banh_c78196e46', 'Phí giao dự kiến'), gia_tri: tienVN(p), phi: p, tong_nhan: t('dat_banh_d38ede0d6', 'Tạm tính, theo phí dự kiến')};
  if (kieu === 'chua_ro') return {nhan: phiGiao, gia_tri: t('dat_banh_a3dc0c8d7', 'Chúng tôi báo phí khi xác nhận'), phi: 0, tong_nhan: tamTinh};
  return {nhan: phiGiao, gia_tri: t('dat_banh_05ba51b4a', 'Chọn khu vực hoặc nhập địa chỉ'), phi: 0, tong_nhan: tamTinh};
}

export function laChuViet(s) {
  return /[àáạảãâầấậẩẫăằắặẳẵèéẹẻẽêềếệểễìíịỉĩòóọỏõôồốộổỗơờớợởỡùúụủũưừứựửữỳýỵỷỹđ]/i.test(String(s || ''));
}

export function taoNonce(ngauNhien) {
  let b = ngauNhien ? ngauNhien(24) : null;
  if (!b || b.length < 24) { b = []; for (let i = 0; i < 24; i++) b.push(Math.floor(Math.random() * 256)); }
  const bang = 'ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789-_';
  let ra = '';
  for (let j = 0; j < 24; j += 3) {
    const n = (b[j] << 16) | (b[j + 1] << 8) | b[j + 2];
    ra += bang[(n >> 18) & 63] + bang[(n >> 12) & 63] + bang[(n >> 6) & 63] + bang[n & 63];
  }
  return ra;
}

export function docFb(cookie, timKiem, bayGioMs) {
  const lay = ten => { const m = String(cookie || '').match(new RegExp('(?:^|;\\s*)' + ten + '=([^;]*)')); return m ? decodeURIComponent(m[1]) : ''; };
  let fbp = lay('_fbp'), fbc = lay('_fbc');
  if (!fbc) {
    const m = String(timKiem || '').match(/[?&]fbclid=([^&#]+)/);
    if (m) fbc = 'fb.1.' + Math.floor(Number(bayGioMs) || 0) + '.' + decodeURIComponent(m[1]);
  }
  return {fbp, fbc};
}

/* v835: dấu "khách đến từ đâu" do đoạn ghi nguồn trong <head> lưu (nguon_den.THE_GHI_NGUON,
   localStorage vgb_nguon). Gửi kèm đơn để máy chủ phân loại Google Shopping, Facebook...
   null: không đọc được kho lưu (máy chủ ghi Chưa rõ). {}: không có dấu, hoặc dấu quá 30 ngày. */
export const NGUON_HAN_MS = 30 * 24 * 3600 * 1000;
export function docNguonDen(tho, bayGioMs) {
  if (tho === null || tho === undefined) return null;
  let d = null;
  try { d = JSON.parse(String(tho || '') || '{}'); } catch (e) { return {}; }
  if (!d || typeof d !== 'object' || Array.isArray(d)) return {};
  const t = Number(d.t) || 0;
  if (!t || Number(bayGioMs) - t > NGUON_HAN_MS) return {};
  const ra = {};
  ['s', 'g', 'f'].forEach(k => { if (d[k] === 1 || d[k] === '1' || d[k] === true) ra[k] = 1; });
  ['us', 'um', 'uc', 'r'].forEach(k => { const v = String(d[k] || '').toLowerCase().replace(/[^a-z0-9._-]+/g, '').slice(0, k === 'r' ? 80 : 60); if (v) ra[k] = v; });
  if (/^[ftg]\d{6,14}$/.test(String(d.b || ''))) ra.b = String(d.b);
  return ra;
}

export function slug(s) {
  return String(s || '').toLowerCase().normalize('NFD').replace(/[̀-ͯ]/g, '')
    .replace(/đ/g, 'd').replace(/[^a-z0-9]+/g, '-').replace(/^-+|-+$/g, '');
}

export function vgbChuan(s) {
  return String(s || '').toLowerCase().normalize('NFD').replace(/[̀-ͯ]/g, '').replace(/đ/g, 'd').replace(/[^a-z0-9]/g, '');
}

/* ---------------- Phường giao (v684, BẢN 2 mục 2.3) ---------------- */
/* Chữ thường, bỏ dấu, đ thành d, gom khoảng trắng. */
export function boDauPhuong(s) {
  return String(s || '').toLowerCase().replace(/đ/g, 'd').normalize('NFD').replace(/[\u0300-\u036f]/g, '')
    .replace(/[^a-z0-9 ]+/g, ' ').replace(/\s+/g, ' ').trim();
}
const tenTran = p => boDauPhuong(String(p.ten || '').replace(/^(Phường|Xã) /, ''));
/* Lọc bảng phường theo chữ khách gõ: tên phường mới, quận cũ, phường cũ; không dấu cũng khớp.
   Thứ tự: khớp đầu tên mới, khớp trong tên mới, rồi khớp quận cũ hay phường cũ.
   `khop` là chữ cũ đã khớp (để tô Robin). */
export function locPhuong(ds, q, toiDa = 8) {
  let k = boDauPhuong(q).replace(/^(phuong|xa|p) /, '');
  if (!k) return [];
  const so = /^\d+$/.test(k) ? 'phuong ' + k : '';
  const hang = [];
  (ds || []).forEach(p => {
    const ten = tenTran(p);
    if (ten.startsWith(k)) { hang.push([0, p, '']); return; }
    if (ten.includes(k)) { hang.push([1, p, '']); return; }
    const qc = boDauPhuong(p.quan_cu);
    if (qc.includes(k) || ('quan ' + qc).includes(k)) { hang.push([2, p, p.quan_cu]); return; }
    const c = (p.cu || []).find(x => { const b = boDauPhuong(x); return so ? b === so || b.startsWith(so + ' ') : b.includes(k); });
    if (c) hang.push([3, p, c]);
  });
  hang.sort((a, b) => a[0] - b[0] || String(a[1].ten).localeCompare(String(b[1].ten), 'vi'));
  return hang.slice(0, toiDa).map(([, p, khop]) => Object.assign({}, p, {khop}));
}
/* Phường mới ghi trong một địa chỉ (gợi ý Goong, địa chỉ đã lưu). Chỉ trả khi chắc chắn:
   đúng MỘT phường trong bảng có tên đứng sau chữ "Phường"/"Xã" trong địa chỉ. Không đoán. */
/* Địa chỉ ghi theo kiểu cũ (còn Quận, Huyện, TP Thủ Đức): tên phường trong đó là
   phường CŨ, có thể trùng tên một phường mới ở nơi khác (Phường Tân Phú, Quận 7 cũ
   nay là Tân Mỹ, không phải phường Tân Phú mới). Codex #606. */
export function laDiaChiCu(diaChi) {
  const a = ' ' + boDauPhuong(diaChi) + ' ';
  return / (quan|huyen) /.test(a) || / (thanh pho|tp) thu duc /.test(a);
}
/* Địa chỉ đã ghi phường `p` như MỘT phần riêng giữa hai dấu phẩy ("Phường Tân Sơn",
   "P. Tân Sơn", "p tan son"), không phải chữ trùng tên nằm trong tên đường hay trong
   tên phường dài hơn (Tân Sơn và Tân Sơn Nhì). Cùng luật với phuong_giao.co_phuong. */
export function coPhuong(diaChi, p) {
  const ten = tenTran(p);
  if (!ten) return false;
  return String(diaChi || '').split(',').some(phan => {
    const c = boDauPhuong(phan);
    return ['phuong ', 'xa ', 'p ', 'p'].some(t => c === t + ten);
  });
}
export function phuongTrongDiaChi(ds, diaChi) {
  if (laDiaChiCu(diaChi)) return null;
  const thay = (ds || []).filter(p => coPhuong(diaChi, p));
  return thay.length === 1 ? thay[0] : null;
}

/* ---------------- Giỏ ---------------- */

/* v598: MỘT nguồn cho dụng cụ tặng theo yêu cầu (nĩa gỗ, dĩa bã mía, thiệp nhỏ),
   như chuanDungCu của banh.html v597. Mỗi loại kẹp 0 tới 30. */
export function chuanDungCu(d) {
  const so = x => Math.min(30, Math.max(0, parseInt(x) || 0));
  d = d || {};
  return {nia: so(d.nia), dia: so(d.dia), thiep: so(d.thiep)};
}
export function cartKey(o) {
  /* v681: dòng có từng chiếc thì lời chúc nằm ở chiếc, không làm hai dòng khác nhau. */
  return [o.id, Array.isArray(o.chiec) ? '' : o.wish, (o.adds || []).map(a => a.id).join('+'), [o.dung_cu?.nia || 0, o.dung_cu?.dia || 0, o.dung_cu?.thiep || 0].join(',')].join('|');
}
export function lineUnit(o) { return o.price + (o.adds || []).reduce((a, x) => a + x.p, 0); }
export function cartCount(gio) { return gio.reduce((a, x) => a + x.qty, 0); }
/* v681: tiền một dòng giỏ gồm thiệp ép kim của từng chiếc (giá máy chủ trả, cau_hinh_web). */
/* v731: cộng phụ phí màu bánh của từng chiếc (bảng màu máy chủ trả, cau_hinh_web). */
export function tienDong(o, giaThiep = 0, bangMau = null) { return lineUnit(o) * o.qty + soEpKim(o) * (Number(giaThiep) || 0) + tienMau(o, bangMau); }
export function cartTotal(gio, giaThiep = 0, bangMau = null) { return gio.reduce((a, x) => a + tienDong(x, giaThiep, bangMau), 0); }

/* ---------------- Từng chiếc bánh (v681, BẢN 2 mục 2.0, 2.1) ----------------
   Mỗi CHIẾC bánh (không phải mỗi dòng giỏ) giữ lời chúc, cờ, loại thiệp, lời
   thiệp của riêng nó trong o.chiec, dài đúng o.qty. Định danh id ổn định qua
   tăng giảm số lượng, sửa bánh, tải lại trang. Chỉ dòng bánh (có nguồn hôm nay
   hoặc đặt trước, không phải món gợi ý) mới có chiếc. */
export const MA_THIEP_EP_KIM = 'BAPK00002';
export const LOAI_THIEP = ['khong', 'nho', 'ep_kim'];
export const LOI_CHUC_TOI_DA = 60, LOI_THIEP_TOI_DA = 80;
export function laDongBanh(o) { return !!o && ((o.nguon === 'today' || o.nguon === 'order') || laMuaCoChiec(o)) && !o.goi_y; }
/* v693 (anh Việt chốt 26/11/2026): bánh mùa vụ Giáng sinh. Dòng giỏ của hàng mùa vụ
   không có nguon, mang mua: 1 và loai ('panettone', 'buche' hoặc ''). Panettone và
   Bûche có thiệp theo TỪNG CHIẾC như bánh sinh nhật; Panettone không cắm cờ lời chúc
   và không được dĩa, nĩa tặng. Loại khác (hàng mùa cũ) giữ như trước, không có chiếc. */
export const LOAI_MUA_CO_LUAT = ['panettone', 'buche'];
export function laDongMua(o) { return !!o && !o.nguon && !!o.mua; }
export function laMuaCoChiec(o) { return laDongMua(o) && LOAI_MUA_CO_LUAT.includes(o.loai); }
export function khongCamCo(o) { return laDongMua(o) && o.loai === 'panettone'; }
let demChiec = 0;
export function taoIdChiec(luc = Date.now()) {
  demChiec = (demChiec + 1) % 1679616;
  return 'c' + Number(luc).toString(36) + demChiec.toString(36) + Math.floor(Math.random() * 1296).toString(36);
}
export function chiecMoi(id) { return {id: id || taoIdChiec(), co: true, wish: '', thiep: 'khong', loi_thiep: '', mau: ''}; }
export function chuanChiec(x) {
  /* Một chiếc đọc từ giỏ lưu hay từ đâu không tin được: kẹp độ dài, loại thiệp hợp lệ. */
  x = x && typeof x === 'object' ? x : {};
  const id = typeof x.id === 'string' && /^[A-Za-z0-9_-]{1,40}$/.test(x.id) ? x.id : taoIdChiec();
  return {id, co: x.co !== false, wish: String(x.wish || '').slice(0, LOI_CHUC_TOI_DA),
    thiep: LOAI_THIEP.includes(x.thiep) ? x.thiep : 'khong', loi_thiep: String(x.loi_thiep || '').slice(0, LOI_THIEP_TOI_DA),
    mau: typeof x.mau === 'string' && /^[A-Za-z0-9_-]{1,40}$/.test(x.mau) ? x.mau : ''};
}
/* Chiếc đã có lời chúc hoặc thiệp: bỏ chiếc này phải hỏi lại khách. */
export function chiecCoNoiDung(c) { return !!c && (!!String(c.wish || '').trim() || c.thiep !== 'khong' || !!String(c.loi_thiep || '').trim()); }
/* v693: chiếc bánh mùa vụ chọn sẵn thiệp miễn phí, nên chỉ hỏi lại khi khách đã gõ lời. */
export function chiecCanHoi(o, c) { return laDongMua(o) ? (!!c && (!!String(c.wish || '').trim() || !!String(c.loi_thiep || '').trim())) : chiecCoNoiDung(c); }
export function dongBoChiec(o, taoId = taoIdChiec) {
  /* Giữ o.chiec dài đúng o.qty: thừa thì bỏ chiếc CUỐI, thiếu thì thêm chiếc mới. */
  if (!laDongBanh(o)) return o;
  if (!Array.isArray(o.chiec)) o.chiec = [];
  if (o.chiec.length > o.qty) o.chiec.splice(o.qty);
  /* v693: bánh mùa vụ có thiệp kèm trong hộp nên chiếc mới chọn sẵn thiệp miễn phí. */
  while (o.chiec.length < o.qty) o.chiec.push(Object.assign(chiecMoi(taoId()), laDongMua(o) ? {thiep: 'nho'} : null));
  /* v693: hàng mùa vụ chỉ có thiệp miễn phí; Panettone không cắm cờ, không lời chúc. */
  if (laDongMua(o)) o.chiec.forEach(c => {
    if (c.thiep === 'ep_kim') c.thiep = 'nho';
    if (khongCamCo(o)) { c.co = false; c.wish = ''; }
  });
  return o;
}
/* ---------------- Màu bánh (v731, anh Việt duyệt plan 07/12/2026) ----------------
   Bánh Candle chọn màu theo TỪNG CHIẾC. bang là bảng máy chủ trả (cau_hinh_web.mau_banh):
   {mã bánh: [{ma, mau, gia}]}, phần tử đầu là màu gốc 0 đ. Chiếc giữ MÃ món màu ở c.mau;
   để trống hoặc mã không thuộc bảng của bánh thì tính màu gốc (máy chủ chốt cùng luật,
   mau_banh.chot; ca thu_mau_banh_731 chạy cùng bộ số). */
export function mauCuaDong(bang, o) {
  const ds = bang && o ? bang[o.id] : null;
  return laDongBanh(o) && Array.isArray(ds) && ds.length ? ds : [];
}
export function mauChiec(bang, o, c) {
  const ds = mauCuaDong(bang, o);
  return ds.length ? (ds.find(d => d.ma === (c && c.mau)) || ds[0]) : null;
}
export function tienMau(o, bang) {
  if (!mauCuaDong(bang, o).length || !Array.isArray(o.chiec)) return 0;
  return o.chiec.reduce((a, c) => a + (Number(mauChiec(bang, o, c).gia) || 0), 0);
}
/* Màu của các chiếc trong một dòng, gộp theo màu, giữ thứ tự bảng: [{ma, mau, gia, sl}]. */
export function demMauDong(o, bang) {
  const ds = mauCuaDong(bang, o);
  if (!ds.length || !Array.isArray(o.chiec)) return [];
  const dem = {};
  o.chiec.forEach(c => { const m = mauChiec(bang, o, c); dem[m.ma] = (dem[m.ma] || 0) + 1; });
  return ds.filter(d => dem[d.ma]).map(d => ({ma: d.ma, mau: d.mau, gia: Number(d.gia) || 0, sl: dem[d.ma]}));
}
/* Mã món màu cùng TÊN màu ở bánh khác cỡ (khách đổi size khi sửa dòng giỏ): giữ màu đã chọn. */
export function maMauTheoTen(bang, id, ten) {
  const ds = bang && Array.isArray(bang[id]) ? bang[id] : [];
  const x = ds.find(d => d.mau === ten);
  return x ? x.ma : '';
}
export function doiMauTheoCo(bang, idCu, idMoi, chiec) {
  if (idCu === idMoi) return chiec;
  const cu = bang && Array.isArray(bang[idCu]) ? bang[idCu] : [];
  (chiec || []).forEach(c => { const d = cu.find(x => x.ma === c.mau); c.mau = d ? maMauTheoTen(bang, idMoi, d.mau) : ''; });
  return chiec;
}
export function soEpKim(o) { return laDongBanh(o) && Array.isArray(o.chiec) ? o.chiec.filter(c => c.thiep === 'ep_kim').length : 0; }
export function soThiepNho(o) { return laDongBanh(o) && Array.isArray(o.chiec) ? o.chiec.filter(c => c.thiep === 'nho').length : 0; }
export function chiecTuDongCu(o) {
  /* Giỏ lưu trước v681: lời chúc ghi theo dòng, thiệp ép kim là món mua thêm
     BAPK00002 nhân số bánh, thiệp nhỏ là số theo từng bánh. Chuyển sang từng
     chiếc để không mất gì khách đã nhập. Dòng đã có chiếc thì chỉ chuẩn hoá. */
  if (!laDongBanh(o)) return o;
  if (Array.isArray(o.chiec)) {
    o.chiec = o.chiec.slice(0, 99).map(chuanChiec);
  } else {
    const epKim = (o.adds || []).some(a => a.id === MA_THIEP_EP_KIM);
    const nho = !!(o.dung_cu && parseInt(o.dung_cu.thiep) > 0);
    const wish = String(o.wish || '').slice(0, LOI_CHUC_TOI_DA);
    o.chiec = [];
    for (let i = 0; i < o.qty; i++) o.chiec.push(Object.assign(chiecMoi(), {wish, thiep: epKim ? 'ep_kim' : nho ? 'nho' : 'khong'}));
  }
  o.adds = (o.adds || []).filter(a => a.id !== MA_THIEP_EP_KIM);
  o.wish = '';
  if (o.dung_cu) o.dung_cu = Object.assign({}, o.dung_cu, {thiep: 0});
  return dongBoChiec(o);
}
export function chiecGui(gio, tenFn = o => o.k) {
  /* Danh sách từng chiếc gửi máy chủ (tao_don kiểm lại và chốt số thiệp ép kim).
     ten: tên như trên web lúc đặt, biên nhận hiện lại đúng tên này. */
  const ra = [];
  (gio || []).forEach(o => {
    if (!laDongBanh(o) || !Array.isArray(o.chiec)) return;
    const ten = String(tenFn(o) || o.k || '') + (o.cm ? ' · Ø ' + o.cm + 'cm' : '');
    o.chiec.forEach(c => ra.push({ma: o.id, ten, co: c.co !== false, loi_chuc: c.co === false ? '' : String(c.wish || '').trim(),
      thiep: c.thiep, loi_thiep: c.thiep === 'khong' ? '' : String(c.loi_thiep || '').trim(), mau: String(c.mau || '')}));
  });
  return ra;
}
/* Ghi chú chọn nhanh (BẢN 2 mục 2.5): giờ trễ nhất chỉ trong khung giờ đã chọn,
   bước 30 phút, sau giờ bắt đầu và trước giờ kết thúc khung. */
export function gioTreTrongKhung(slot) {
  if (!slot || !Number.isFinite(slot.from)) return [];
  const hh = m => String(Math.floor(m / 60)).padStart(2, '0') + ':' + String(m % 60).padStart(2, '0');
  const ra = [];
  for (let m = slot.from * 60 + 30; m < (slot.from + 2) * 60; m += 30) ra.push(hh(m));
  return ra;
}
export function daCoTrongGio(gio, id) { return gio.filter(x => x.id === id).reduce((a, x) => a + x.qty, 0); }

/* v649 (Loan Anh báo, anh Việt chọn tách đơn 11/11/2026): bánh đặt trước nhận
   từ ngày mai; bánh nhận trong ngày lấy ở tab Có sẵn hôm nay. Một giỏ không
   trộn hai loại. Phân loại theo NGUỒN của dòng giỏ: dòng bánh luôn mang nguon
   'today' hoặc 'order' (addToCart, themNhanh, dongGioTuLuu); hàng mùa vụ, hàng
   quầy không có nguon. Không dựa vào đường kính: bánh một cỡ có cm 0 (Codex
   #552 vòng 4). */
export function laBanhDatTruoc(o) { return !!o && o.nguon === 'order'; }
export function laBanhHomNay(o) { return !!o && o.nguon === 'today'; }
export function chanHomNay(gio) { return (gio || []).some(laBanhDatTruoc); }
export function gioTron(gio) { return chanHomNay(gio) && (gio || []).some(laBanhHomNay); }
export function xungDotGio(gio, o, boQua = -1) {
  /* Thêm dòng o vào giỏ có làm giỏ trộn hai loại không. boQua: dòng đang sửa. */
  if (!laBanhDatTruoc(o) && !laBanhHomNay(o)) return '';
  const con = (gio || []).filter((x, i) => i !== boQua);
  if (laBanhDatTruoc(o) && con.some(laBanhHomNay)) return 'co_hom_nay';
  if (laBanhHomNay(o) && con.some(laBanhDatTruoc)) return 'co_dat_truoc';
  return '';
}

/* Anh Việt 20/11/2026: dĩa, nĩa tặng kèm theo yêu cầu chọn MỘT lần cho cả đơn ở
   trang Thông tin đơn hàng, gửi thành dòng món giá 0 để Pancake in đơn. Mã món
   có sẵn trên hệ thống, anh chọn dùng Nĩa gỗ (không tạo món Nĩa giấy). Trần 20
   mỗi loại, bằng MAX_SL của máy chủ (don_hang.py). */
export const MA_DIA_TANG = 'BAPK00020', MA_NIA_TANG = 'BAPK00018', DC_TOI_DA = 20;
/* v692 (giám đốc chốt 24/11/2026, Sales báo khách size nhỏ xin quá nhiều): trần dĩa,
   nĩa theo cỡ bánh trong giỏ. Bánh tới 16cm được 10 bộ, bánh 18cm trở lên 15 bộ, nhân
   số chiếc; món không có cỡ (bánh một cỡ, đồ uống) 1 bộ mỗi món; phụ kiện (mã BAPK:
   nến, thiệp) không tính. Cộng cả giỏ, không quá DC_TOI_DA. Trùng
   don_hang.tran_dung_cu (ca thu_dia_nia_theo_co_692 chạy cùng bộ số hai phía). */
export const DC_CO_NHO = 16, DC_BO_NHO = 10, DC_BO_LON = 15;
/* v705 (anh Việt 01/12/2026, Marketing báo Bûche một cỡ chỉ chọn được 1 bộ): Bûche mùa này
   mặc định 10 bộ mỗi chiếc; Marketing ghi số riêng cho TỪNG bánh ở Nội dung bánh (ô dung_cu,
   số 0 tới 20, trống là theo luật). Số riêng thắng mọi luật mặc định, kể cả Panettone 0 và
   Bûche 10. Trùng don_hang.tran_dung_cu và noi_dung_web.so_dung_cu (ca thu_dung_cu_theo_banh_705). */
export const DC_BO_BUCHE = 10;
export function soDungCu(v) {
  /* Ô dung_cu của Nội dung bánh: chuỗi số 0..DC_TOI_DA. Trống hay sai thì null (theo luật). */
  const x = typeof v === 'number' ? String(v) : (typeof v === 'string' ? v.trim() : '');
  if (!/^[0-9]{1,2}$/.test(x)) return null;
  const n = parseInt(x, 10);
  return n <= DC_TOI_DA ? n : null;
}
/* rieng: hàm mã -> số riêng (hoặc null), hoặc đối tượng {mã: số}. */
function layRieng(rieng, id) {
  if (typeof rieng === 'function') return soDungCu(rieng(id));
  if (rieng && Object.prototype.hasOwnProperty.call(rieng, id)) return soDungCu(rieng[id]);
  return null;
}
export function tranDcDong(id, cm, qty, loai, rieng) {
  const q = Math.max(0, parseInt(qty) || 0);
  if (String(id || '').toUpperCase().startsWith('BAPK')) return 0;
  const r = layRieng(rieng, id);
  if (r !== null) return q * r;
  /* v693: Panettone không có dĩa, nĩa tặng (trùng don_hang.tran_dung_cu, khong_dc). */
  if (loai === 'panettone') return 0;
  if (loai === 'buche') return q * DC_BO_BUCHE;
  const c = parseInt(cm) || 0;
  return q * (c > 0 ? (c <= DC_CO_NHO ? DC_BO_NHO : DC_BO_LON) : 1);
}
export function tranDcGio(gio, rieng) {
  const tong = (gio || []).reduce((s, o) => s + tranDcDong(o && o.id, o && o.cm, o && o.qty, o && laDongMua(o) ? o.loai : '', rieng), 0);
  return Math.min(DC_TOI_DA, tong);
}
export function chuanDcDon(d, tran) {
  const tr = tran === undefined || tran === null ? DC_TOI_DA : Math.min(DC_TOI_DA, Math.max(0, parseInt(tran) || 0));
  const so = x => Math.min(tr, Math.max(0, parseInt(x) || 0));
  d = d || {};
  return {dia: so(d.dia), nia: so(d.nia)};
}
/* Giỏ lưu từ bản trước (nĩa, dĩa ghi theo từng bánh): cộng về số của đơn, nhân số
   bánh, rồi xoá số ở dòng để không gửi hai lần. Trả số mới của đơn. */
/* v692 (Codex #619 P2): tranGio là MỌI dòng sẽ được khôi phục (kể cả hàng mùa vụ và
   món gợi ý được thêm lại sau), để trần không tính thiếu rồi làm mất số khách đã chọn. */
export function gomDcCu(gio, dc, tranGio, rieng) {
  const tr = tranDcGio(tranGio || gio, rieng);
  const ra = chuanDcDon(dc, tr);
  (gio || []).forEach(o => {
    const d = o && o.dung_cu;
    if (!d) return;
    const q = Math.max(1, parseInt(o.qty) || 1);
    ra.dia += (parseInt(d.dia) || 0) * q; ra.nia += (parseInt(d.nia) || 0) * q;
    if (d.dia || d.nia) o.dung_cu = Object.assign({}, d, {nia: 0, dia: 0});
  });
  return chuanDcDon(ra, tr);
}
export function hangGui(gio, dc, rieng, bangMau) {
  /* v589: MỘT nguồn cho danh sách món gửi máy chủ, dùng chung lúc gửi đơn và
     lúc hỏi ưu đãi. Gộp dòng trùng mã. Dĩa, nĩa tặng chỉ đi kèm khi giỏ có món. */
  const qty = {};
  gio.forEach(o => {
    qty[o.id] = (qty[o.id] || 0) + o.qty;
    (o.adds || []).forEach(a => { qty[a.id] = (qty[a.id] || 0) + o.qty; });
    /* v681: thiệp ép kim TÍNH LẠI TỪ ĐẦU theo số chiếc đang chọn, không cộng dồn. */
    const ek = soEpKim(o);
    if (ek) qty[MA_THIEP_EP_KIM] = (qty[MA_THIEP_EP_KIM] || 0) + ek;
    /* v731: mỗi chiếc Candle một dòng món màu (kể cả màu gốc 0 đ), tính lại từ đầu. */
    demMauDong(o, bangMau).forEach(m => { qty[m.ma] = (qty[m.ma] || 0) + m.sl; });
  });
  if (gio.length) {
    const x = chuanDcDon(dc, tranDcGio(gio, rieng));
    if (x.dia) qty[MA_DIA_TANG] = (qty[MA_DIA_TANG] || 0) + x.dia;
    if (x.nia) qty[MA_NIA_TANG] = (qty[MA_NIA_TANG] || 0) + x.nia;
  }
  return Object.keys(qty).map(id => ({variation_id: id, quantity: qty[id]}));
}

export function themVaoGio(gio, o) {
  /* Cấu hình giống hệt thì cộng dồn số lượng. Trả về dòng trùng (nếu có). */
  const key = cartKey(o);
  const hit = gio.find(x => cartKey(x) === key);
  if (hit) {
    /* v681: chiếc mới nối sau các chiếc đã có, không đè lời chúc của chiếc cũ.
       Codex #673 vòng 2: nối chiếc TRƯỚC rồi mới tăng số lượng. Trang theo dõi số lượng và bù ngay chiếc
       trống (đồng bộ tức thì); tăng số trước thì chiếc trống chiếm chỗ, chiếc mới mang màu bị cắt ở cuối. */
    if (laDongBanh(hit)) {
      dongBoChiec(hit);
      hit.chiec = hit.chiec.concat(Array.isArray(o.chiec) ? o.chiec.slice(0, o.qty) : []);
    }
    hit.qty += o.qty;
    dongBoChiec(hit);
  } else { dongBoChiec(o); gio.push(o); }
  return hit || null;
}

/* Hình cắt bánh của hộp Cách chọn size: n đường từ tâm ra mép vòng bán kính 44
   trong khung 100 x 100, cùng phép vẽ veHinhCat của banh.html v597. */
export function duongCat(n) {
  const ra = [];
  for (let i = 0; i < n; i++) {
    const g = 2 * Math.PI * i / n;
    ra.push({x2: (50 + 44 * Math.cos(g)).toFixed(1), y2: (50 + 44 * Math.sin(g)).toFixed(1)});
  }
  return ra;
}
/* v681: nĩa, dĩa của dòng giỏ bản cũ (thiệp nay theo từng chiếc, ghi ở dòng của chiếc). */
export function chuDungCuNiaDia(o) {
  const d = (o && o.dung_cu) || {};
  return (d.nia || d.dia) ? `${(d.nia || 0) * o.qty} nĩa gỗ, ${(d.dia || 0) * o.qty} dĩa bã mía` : '';
}
export function chuDungCu(o) {
  /* Chữ in phiếu bếp: nhân số lượng bánh, cùng chữ với banh.html v597. */
  if (!o || !o.dung_cu) return '';
  const d = o.dung_cu;
  /* v681: dòng có từng chiếc thì thiệp nhỏ đếm đúng số chiếc chọn thiệp nhỏ. */
  const thiep = Array.isArray(o.chiec) ? soThiepNho(o) : (d.thiep || 0) * o.qty;
  return [(d.nia || d.dia) ? `${(d.nia || 0) * o.qty} nĩa gỗ, ${(d.dia || 0) * o.qty} dĩa bã mía` : '',
    thiep ? `${thiep} thiệp nhỏ` : ''].filter(Boolean).join(', ');
}

/* v839 (chị Dung 16/12/2026): dòng hoá đơn trong ghi chú đơn chỉ còn MST và tên. Địa chỉ, email
   đã đi riêng (invoice_info_list của Pancake, bản ghi Vagabond Hoa Don). Dòng cũ có cả địa chỉ;
   khách bỏ trống email thì dòng không có "@" và kịch bản nạp hoá đơn trên Desk lấy NGUYÊN DÒNG
   làm địa chỉ người mua (tờ HĐĐT 30908). Không có MST thì không ghi dòng nào. */
export function dongHoaDonGhiChu(vat) {
  const mst = soMst(vat && vat.tax_code);
  if (!mst) return '';
  /* Codex #812: Server Script nạp hoá đơn lấy dòng KHÔNG nhãn có dấu phẩy + chữ địa danh
     ("quan" khớp cả tên "QUANG") làm địa chỉ. Dòng này không được có dấu phẩy nào, kể cả trong tên. */
  const ten = String((vat && vat.name) || '').replace(/,/g, ' ').replace(/\s+/g, ' ').trim();
  return `[HOÁ ĐƠN] MST ${mst}${ten ? ' · ' + ten : ''} (địa chỉ và email ở mục hoá đơn của đơn)`;
}

/* v1121: mã số thuế khách gõ, chỉ còn chữ số. Gõ 0 hay 000 là đơn vị không có mã, như ô trống
   (cùng luật hoa_don_vat.doc_mst ở máy chủ). THUẦN. */
export function soMst(v) {
  const so = String(v || '').replace(/[^0-9]/g, '');
  return /^0*$/.test(so) ? '' : so;
}
/* v1121: ô nào của khối hoá đơn công ty còn thiếu: 'mst' gõ dở, 'ten', 'dia_chi' (chỉ cần khi không có mã), '' là đủ. THUẦN. */
export function thieuHoaDon(mst, ten, diaChi) {
  const so = soMst(mst);
  if (so && ![10, 12, 13].includes(so.length)) return 'mst';
  if (!String(ten || '').trim()) return 'ten';
  return !so && !String(diaChi || '').trim() ? 'dia_chi' : '';
}

/* ---------------- Danh mục ---------------- */

export function tronMon(cakes, nhom) {
  /* Gom danh sách "có thể bán" của máy chủ vào CAKES (BANHVER 6, 08/08/2026).
     Mã bếp thêm tay ở màn kiểm bánh cũng tự lên đây. */
  if (!nhom || !nhom.length) return;
  nhom.forEach(g => {
    if (!g.sizes || !g.sizes.length) return;
    const ten = vgbChuan(g.ten);
    let c = cakes.find(x => vgbChuan(x.k) === ten) || cakes.find(x => x.sizes.some(s => g.sizes.some(y => y.ma === s.id))) || null;
    if (!c) { c = {k: g.ten, img: g.anh || '', sizes: [], themTay: 1}; cakes.push(c); }
    g.sizes.forEach(y => {
      const s = c.sizes.find(z => z.cm === y.cm);
      if (s) { s.id = y.ma; if (Number.isFinite(y.gia) && y.gia >= 0) s.p = y.gia; }
      else c.sizes.push({cm: y.cm, p: y.gia || 0, id: y.ma});
    });
    c.sizes.sort((a, b) => (a.cm || 0) - (b.cm || 0));
    if (g.anh) c.img = g.anh;
    if (g.anhs && g.anhs.length) c.anhs = g.anhs;
    /* v644: bánh có bộ nội dung web (Marketing sửa ở trình biên tập, thẻ Bánh)
       thì mô tả, tầng hương vị chỉ lấy từ đó, kể cả khi để trống. */
    if (g.tu_web) {
      c.tuWeb = 1; c.desc = g.mo_ta || ''; c.layers = [];
      /* Codex #594: nhóm không mang hai khoá này (nguồn cũ) thì giữ giá trị đã có, không xoá. */
      if ('di_ung' in g) c.diUng = g.di_ung || '';
      if ('bao_quan' in g) c.baoQuan = g.bao_quan || '';
      /* v697: đồ kèm theo mỗi bánh Marketing chọn ở thẻ Bánh; null là chưa chọn (bộ mặc định). */
      if ('kem_theo' in g) c.kemTheo = Array.isArray(g.kem_theo) ? g.kem_theo : null;
    }
    else if (g.mo_ta) c.desc = g.mo_ta;
    if (g.tang && g.tang.length) {
      c.layers = g.tang.map(x => {
        const v = String(x).split(/\s*[:–—-]\s+/);
        return v.length > 1 ? [v[0], v.slice(1).join(' - ')] : [x, ''];
      });
    }
  });
}

export function tachRuot(moTa) {
  /* "1 x Dừa, 80gram, 1 x ..." -> [[so, ten], ...] cho bảng hàng mùa vụ. */
  if (!moTa) return [];
  return String(moTa).split(/,\s*(?=\d+\s*x\s)/).map(d => {
    const c = d.trim().match(/^(\d+)\s*x\s*(.+)$/);
    return c ? [c[1] + ' x', c[2]] : ['', d.trim()];
  });
}

export function lienKetAnToan(u) {
  u = String(u || '').trim();
  if (/^https:\/\/[^\s"'<>]+$/i.test(u) || /^\/[A-Za-z0-9\/_-]*$/.test(u)) return u;
  return '';
}

export function linkHopLe(u) { u = String(u || ''); return (/^https:\/\/[^\s/@\\]+(\/|$)/.test(u) && !/\s/.test(u)) ? u : ''; }

export function maskAddr(s) { return String(s || '').replace(/^\s*[0-9]+([\/\-][0-9A-Za-z]+)*/, '***'); }
export function maskPhone(s) { return String(s || '').replace(/(\d{3})$/, '***'); }

/* ---------- v630: bánh thiết kế riêng ----------
   Bản JS của thiet_ke_rieng.tien_coc, tinh_gia, so_ngay_cua. Màn chỉ HIỆN tạm
   trước khi gửi; máy chủ tính lại và số trên màn QR là số máy chủ trả về.
   Ca thu_thiet_ke_rieng_630 chạy hai bản trên cùng một bảng ca. */
export const TKR_NGAY_TOI_THIEU = 7;
export function tkrCoc(tong) {
  const t = Math.round(Number(tong) || 0);
  return t > 0 ? Math.ceil(t / 2 / 1000) * 1000 : 0;
}
export function tkrSoNgay(tp) {
  const n = parseInt(String((tp && tp.so_ngay) || TKR_NGAY_TOI_THIEU), 10);
  return Math.max(TKR_NGAY_TOI_THIEU, isNaN(n) ? TKR_NGAY_TOI_THIEU : n);
}
export function tkrNgaySomNhat(homNayIso, tp) {
  const p = String(homNayIso || '').slice(0, 10).split('-').map(Number);
  const d = new Date(Date.UTC(p[0], (p[1] || 1) - 1, p[2] || 1));
  d.setUTCDate(d.getUTCDate() + tkrSoNgay(tp));
  return d.toISOString().slice(0, 10);
}
export function tkrTuGia(tp) {
  const ds = ((tp && tp.kich_co) || []).map(x => parseInt(x.gia, 10) || 0).filter(x => x > 0);
  return ds.length ? Math.min(...ds) : 0;
}
/* Trả {tong, coc, con_lai} hoặc {loi}. Cùng luật nhóm trang trí với máy chủ. */
export function tkrTinh(tp, tenKichCo, dsTrangTri) {
  const kc = ((tp && tp.kich_co) || []).find(x => x.ten === tenKichCo);
  if (!kc) return {loi: 'Chọn một size của tác phẩm.'};
  const co = {};
  ((tp && tp.trang_tri) || []).forEach(x => { co[x.ten] = x; });
  const chon = [], nhom = {};
  for (const t of dsTrangTri || []) {
    if (!co[t]) return {loi: 'Trang trí "' + String(t).slice(0, 60) + '" không còn trong danh sách. Tải lại trang.'};
    if (!chon.includes(t)) chon.push(t);
  }
  for (const t of chon) {
    const n = String(co[t].nhom || '');
    if (n) { if (nhom[n]) return {loi: 'Nhóm ' + n + ' chỉ chọn một: ' + nhom[n] + ' hoặc ' + t + '.'}; nhom[n] = t; }
  }
  const giaKc = parseInt(kc.gia, 10) || 0;
  const tong = giaKc + chon.reduce((a, t) => a + (parseInt(co[t].gia_them, 10) || 0), 0);
  if (giaKc <= 0 || tong <= 0) return {loi: 'Tác phẩm này chưa có giá. Nhờ Sales tư vấn trước.'};
  const coc = tkrCoc(tong);
  return {tong, coc, con_lai: tong - coc};
}
/* Bấm một chip trang trí: cùng nhóm thì thay, khác nhóm (hoặc không nhóm) thì bật tắt. */
export function tkrBatTrangTri(tp, dang, ten) {
  const co = {};
  ((tp && tp.trang_tri) || []).forEach(x => { co[x.ten] = x; });
  if (!co[ten]) return (dang || []).slice();
  if ((dang || []).includes(ten)) return dang.filter(x => x !== ten);
  const n = String(co[ten].nhom || '');
  return [...(dang || []).filter(x => !n || String((co[x] || {}).nhom || '') !== n), ten];
}

/* v664 (Minh Vũ 16/11/2026): sự kiện Meta Pixel -> sự kiện GA4 cùng chỗ bắn.
   ViewContent -> view_item, AddToCart -> add_to_cart, InitiateCheckout -> begin_checkout.
   Sự kiện khác trả null (không gửi GA). Không đưa tên, số điện thoại khách. */
export function gaTuMeta(ten, du) {
  const ten_ga = {ViewContent: 'view_item', AddToCart: 'add_to_cart', InitiateCheckout: 'begin_checkout'}[ten];
  if (!ten_ga) return null;
  const d = du || {};
  const tenMon = d.content_name ? {item_name: String(d.content_name)} : {};
  /* Codex #575: có contents (id, quantity) thì giữ số lượng, gộp dòng cùng mã;
     không có (xem bánh) thì mỗi mã một món, GA hiểu số lượng 1. */
  const items = Array.isArray(d.contents) && d.contents.length
    ? gopSoLuong(d.contents.map(c => ({ma: c && c.id, sl: c && c.quantity}))).map(x => ({item_id: x.ma, quantity: x.sl, ...tenMon}))
    : (Array.isArray(d.content_ids) ? d.content_ids : []).map(id => ({item_id: String(id), ...tenMon}));
  return [ten_ga, {currency: 'VND', value: Number(d.value) || 0, items}];
}

/* [{ma, sl}] -> gộp cùng mã, số lượng nguyên dương (thiếu là 1). */
export function gopSoLuong(ds) {
  const gop = new Map();
  for (const x of ds || []) {
    const ma = String((x && x.ma) || '').trim();
    if (!ma) continue;
    const sl = Math.max(1, Math.floor(Number(x.sl) || 0));
    gop.set(ma, (gop.get(ma) || 0) + sl);
  }
  return [...gop].map(([ma, sl]) => ({ma, sl}));
}

/* Món của sự kiện gửi đơn (biên nhận) cho GA4: mon_sl của máy chủ; bản máy chủ cũ
   chỉ có ma_mon thì mỗi mã số lượng 1. */
export function itemsGuiDon(ev) {
  const e = ev || {};
  const ds = Array.isArray(e.mon_sl) && e.mon_sl.length ? e.mon_sl : (e.ma_mon || []).map(ma => ({ma, sl: 1}));
  return gopSoLuong(ds).map(x => ({item_id: x.ma, quantity: x.sl}));
}

/* ---------------- v693: lịch nhận và sốt chấm của hàng mùa vụ ----------------
   Cùng luật với máy chủ (vagabond/mua_vu_web.py: luat_don, ngay_hop_le, tran_sot);
   ca thu_mua_vu_web_693 chạy cùng bộ số hai phía. Thứ ghi kiểu Việt: 2 là thứ Hai
   ... 7 là thứ Bảy, 8 là Chủ nhật. luat: {panettone: {truoc, thu}, buche: {...}},
   thu null là ngày nào cũng nhận. */
export const SOT_MOI_BANH = 2;
export function thuVN(d) { const g = d.getDay(); return g === 0 ? 8 : g + 1; }
export function luatGioMua(gio, luat) {
  /* Luật của CẢ giỏ: đặt trước theo loại cần nhiều ngày nhất, thứ là phần chung. */
  const loai = LOAI_MUA_CO_LUAT.filter(l => (gio || []).some(o => laDongMua(o) && o.loai === l) && luat && luat[l]);
  if (!loai.length) return null;
  let truoc = 0, thu = null;
  loai.forEach(l => {
    const x = luat[l];
    truoc = Math.max(truoc, parseInt(x.truoc) || 0);
    if (Array.isArray(x.thu)) thu = thu === null ? x.thu.slice() : thu.filter(t => x.thu.includes(t));
  });
  return {loai, truoc, thu};
}
export function ngayMuaChan(lech, ngay, ld, denNgayIso) {
  /* lech: số ngày từ hôm nay tới ngày nhận; ngay: Date của ngày nhận. Trả '' khi
     nhận được, hoặc 'som', 'qua_mua', 'sai_thu'. */
  if (!ld) return '';
  if (lech < ld.truoc) return 'som';
  if (denNgayIso && isoNgay(ngay) > denNgayIso) return 'qua_mua';
  if (Array.isArray(ld.thu) && !ld.thu.includes(thuVN(ngay))) return 'sai_thu';
  return '';
}
/* v697 (anh Việt chốt 27/11/2026): trần số bánh mỗi ngày nhận (ô "Trần mỗi ngày" của
   màn Kiểm bánh theo mùa, đếm mọi kênh) và ngày đã bấm Ngưng nhận. hn là han_ngay máy
   chủ trả ({tran: {mã: n}, da: {mã: {ngày: số}}, ngung: [ngày]}). Trả null khi ngày
   `iso` nhận được cả phần mùa vụ của giỏ, hoặc {ly: 'ngung'} / {ly: 'day', ma, con}.
   Máy chủ xét lại dưới khoá ngày lúc tạo đơn (mua_vu_web.xet_ngay, cùng luật). */
export function ngayMuaDay(gio, iso, hn) {
  if (!hn) return null;
  const mua = (gio || []).filter(laDongMua);
  if (!mua.length) return null;
  if ((hn.ngung || []).includes(iso)) return {ly: 'ngung'};
  const gop = {};
  mua.forEach(o => { gop[o.id] = (gop[o.id] || 0) + Math.max(0, parseInt(o.qty) || 0); });
  for (const ma of Object.keys(gop)) {
    const tr = parseInt((hn.tran || {})[ma]) || 0;
    if (tr <= 0) continue;
    const da = parseInt(((hn.da || {})[ma] || {})[iso]) || 0;
    if (da + gop[ma] > tr) return {ly: 'day', ma, con: Math.max(0, tr - da)};
  }
  return null;
}
export function chuThuMua(thu) { return (thu || []).map(x => (x === 8 ? 'Chủ nhật' : 'thứ ' + x)).join(', '); }
export function tranSot(soPanettone, moiBanh = SOT_MOI_BANH) { return Math.max(0, parseInt(soPanettone) || 0) * Math.max(0, parseInt(moiBanh) || 0); }
/* Bảng chọn sốt của MỘT bánh ({mã: số hũ}): đổi `ma` thêm `d`, tổng không quá `toiDa`. */
export function doiSot(chon, ma, d, toiDa = SOT_MOI_BANH) {
  const ra = Object.assign({}, chon);
  const tong = Object.values(ra).reduce((a, n) => a + (parseInt(n) || 0), 0);
  const moi = (parseInt(ra[ma]) || 0) + d;
  if (moi < 0 || (d > 0 && tong + d > toiDa)) return ra;
  if (moi === 0) delete ra[ma]; else ra[ma] = moi;
  return ra;
}
/* Tên các món mua thêm của một dòng, món trùng gộp lại: "Sốt Trứng Muối × 2, Nón sinh nhật". */
export function tenAddsGop(adds) {
  const dem = new Map();
  (adds || []).forEach(a => dem.set(a.n, (dem.get(a.n) || 0) + 1));
  return [...dem].map(([n, so]) => (so > 1 ? n + ' × ' + so : n)).join(', ');
}
/* v693 (Codex #625 vòng 2): máy chủ giữ tối đa 20 cho MỖI MÃ trong một đơn (MAX_SL ở
   don_hang.py, _lam_sach_hang lặng lẽ cắt phần dư). Giỏ mùa vụ phải dừng ở đúng con số đó,
   tính trên danh sách món sẽ gửi (bánh, sốt, phụ kiện đã nhân số bánh), để tiền khách thấy
   khớp đơn máy chủ tạo. Trả các mã vượt trần. */
export const SL_MA_TOI_DA = 20;
export function maVuotSl(gio, tran = SL_MA_TOI_DA) {
  return hangGui(gio || [], null).filter(h => h.quantity > tran).map(h => h.variation_id);
}
/* v756 (anh Việt duyệt 09/12/2026, Loan Anh báo "chỉ chọn được tới 22/12"): trang Thông
   tin đơn hàng hiện ngày nhận thành LỊCH THÁNG thay hàng cuộn ngang, để khách thấy hết
   ngày nhận được trong một màn. Phép thuần: xếp các ngày của lịch (ngay: [{i, on, off,
   best}], i là số ngày tính từ hôm nay `moc`) vào lưới tháng, tuần bắt đầu Thứ 2.
   Mỗi tháng có ngày của lịch thì có một khối; chỉ giữ các tuần có ít nhất một ngày
   của lịch. Ô ngoài lịch là {d, ngoai: true}. Ô của lịch giữ nguyên thứ tự i, nên ngày
   thứ k của lịch luôn là nút .day thứ k trong khối (các ca DOM bấm theo thứ tự đó).
   nhan(iso) trả chữ nhỏ dưới số ngày ('' khi không có). */
export function lichThang(ngay, moc, nhan) {
  const goc = moc ? new Date(moc) : new Date();
  goc.setHours(0, 0, 0, 0);
  const theoIso = new Map();
  (ngay || []).forEach(x => {
    const d = new Date(goc); d.setDate(goc.getDate() + (Number(x.i) || 0));
    theoIso.set(isoNgay(d), {x, d});
  });
  const thang = [];
  [...theoIso.values()].forEach(({d}) => {
    const k = d.getFullYear() * 12 + d.getMonth();
    if (!thang.includes(k)) thang.push(k);
  });
  thang.sort((a, b) => a - b);
  return thang.map(k => {
    const nam = Math.floor(k / 12), th = k % 12;
    const dau = new Date(nam, th, 1);
    const lech = (dau.getDay() + 6) % 7;
    const soNgay = new Date(nam, th + 1, 0).getDate();
    const o = [];
    for (let j = 0; j < lech; j++) o.push({trong: true});
    for (let d = 1; d <= soNgay; d++) {
      const iso = isoNgay(new Date(nam, th, d));
      const c = theoIso.get(iso);
      const ghi = nhan ? (nhan(iso) || '') : '';
      o.push(c ? {d, iso, i: c.x.i, on: !!c.x.on, off: !!c.x.off, ten: c.x.ten || '', ngay: c.x.ngay || '', ghi} : {d, iso, ngoai: true, ghi: ''});
    }
    while (o.length % 7) o.push({trong: true});
    const tuan = [];
    for (let j = 0; j < o.length; j += 7) {
      const hang = o.slice(j, j + 7);
      if (hang.some(c => c.i !== undefined)) tuan.push(hang);
    }
    return {nam, thang: th + 1, tuan};
  });
}

/* v821: ngày sinh người đặt ở giỏ hàng (không có năm). THUẦN, trùng luật
   thanh_vien.chuan_sinh_nhat (năm nhuận 1904 để nhận 29/02). Trả '' khi hợp lệ
   hoặc trống cả hai, 'thieu' khi chỉ chọn một ô, 'sai' khi ngày không có thật. */
export function loiSinhNhat(ngay, thang) {
  const so = x => (/^\d{1,2}$/.test(String(x == null ? '' : x).trim()) ? parseInt(String(x).trim(), 10) : null);
  const coD = String(ngay == null ? '' : ngay).trim() !== '', coM = String(thang == null ? '' : thang).trim() !== '';
  if (!coD && !coM) return '';
  if (!coD || !coM) return 'thieu';
  const d = so(ngay), m = so(thang);
  if (d === null || m === null || m < 1 || m > 12 || d < 1) return 'sai';
  const cuoi = new Date(Date.UTC(1904, m, 0)).getUTCDate();
  return d > cuoi ? 'sai' : '';
}
