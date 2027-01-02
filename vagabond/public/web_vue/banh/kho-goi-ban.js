/* KHO gọi món tại bàn (v638, anh Việt duyệt 04/11/2026; v639 vòng 2 duyệt mẫu
   05/11/2026).

   Khách quét QR dán bàn: /banh?diem=TCV&ban=5&k=<16 hex>#/in-store. Link đúng
   (máy chủ kiểm khoá HMAC, goi_mon_ban.mo_ban) thì tab Tại quầy chuyển sang
   chế độ gọi món của ĐÚNG quầy đó: ô tìm món, chip theo nhóm (Bánh trên tủ,
   Trà, Cà phê, Matcha, Cacao, Kem), mỗi món một dòng có ảnh, mô tả, giá, nút
   "+"; đồ uống mở bảng chọn size (các size của cùng một tên gộp một dòng), đá
   đường, topping có giá, số lượng; thanh giỏ dưới cùng; giỏ có ghi chú, tên
   để quầy gọi, mã giới thiệu, nút Gọi món; chuông Gọi nhân viên (lý do một
   chạm). Link sai hay không có thì tab giữ chế độ xem, có banner nhắc quét QR.

   Giỏ này TÁCH khỏi giỏ đặt bánh (S.CART): đơn tại bàn trả tại quầy khi dùng
   xong, không đi Pancake. Mọi số trên màn là computed từ kho này; giá chỉ để
   hiện, máy chủ tính lại (QT-19). Phụ thuộc bên ngoài tiêm vào để bộ kiểm chạy
   được trong node với Vue thật. */
import {reactive, computed, watch} from '../lib/vue.esm-browser.prod.js';
import * as T from '../kho/thuan.js';
import {goiYQuay, monBay, thanhMienPhi} from './goi-y-mua.js';

export const NHIP_TRANG_THAI = 10000;
/* v643: không còn lượt chờ mà bàn còn hoá đơn mở thì vẫn hỏi lại tổng hoá đơn
   (món máy khác gọi, món quầy thêm) theo nhịp thưa này. */
export const NHIP_HOA_DON = 30000;
/* v678: hỏi tiền chuyển khoản đã về chưa, vài giây một lần khi bảng Thanh toán mở. */
export const NHIP_CK = 5000;
/* Năm app tự điền sẵn số tiền và nội dung đứng đầu (pt_ck.APP_NGAN_HANG); app
   khác ẩn sau nút Ngân hàng khác. THUẦN. */
export function appCk(ds, them) {
  const a = Array.isArray(ds) ? ds : [];
  return them ? a : a.filter(x => Number(x.tu_dien));
}
export const SL_TOI_DA = 20;
export const TOPPING_TOI_DA = 5;
/* Thứ tự chip đồ uống, trùng goi_mon_ban.NHOM_NUOC; nhãn ngắn cho chip. */
export const NHOM_NUOC = [['Trà', 'Trà'], ['Cà phê', 'Cà phê'], ['Matcha', 'Matcha'], ['Cacao', 'Cacao'], ['Ice Cream - Kem', 'Kem']];
/* Lý do bấm chuông, trùng goi_mon_ban.LY_DO_GOI (máy chủ chỉ nhận đúng các câu này). */
export const LY_DO_GOI = ['Gọi nhân viên tới bàn', 'Xin tính tiền', 'Xin thêm nước lọc, đá', 'Xin thêm dao, nĩa, khăn giấy', 'Việc khác'];

/* v642 (anh Việt 06/11/2026, mẫu 4 và 6 đã duyệt): hai cách thanh toán khi
   chưa mở trả online tại bàn. Khách chọn một, máy báo quầy qua đúng chuông
   "Xin tính tiền" (lý do LY_DO_GOI[1]); phần chi tiết nói cách trả và thông
   tin xuất hoá đơn để thu ngân chuẩn bị bill. */
/* v678 (anh Việt 20/11/2026): "Chuyển khoản ngay" mở app ngân hàng của khách với
   số tiền, nội dung điền sẵn (ck_ban.thong_tin); tiền về đủ thì máy tự chốt bill
   (tu_chot_ck). Hai cách cũ vẫn báo quầy như trước. */
export const CACH_TRA = [
  {ma: 'ck', ten: 'Chuyển khoản ngay', phu: 'Chọn app ngân hàng, số tiền và nội dung điền sẵn', chi: 'Khách chuyển khoản'},
  {ma: 'ban', ten: 'Nhân viên tới bàn thu', phu: 'Tiền mặt hoặc thẻ. Quý khách vui lòng chờ nhân viên', chi: 'Thu tại bàn, tiền mặt hoặc thẻ'},
  {ma: 'quay', ten: 'Trả tại quầy', phu: 'Tiền mặt hoặc thẻ. Quý khách báo số bàn với thu ngân', chi: 'Khách ra quầy trả'}];
/* v1370 (anh Việt 01/01/2027: "xin tính tiền thì app có mời khách tự tính tiền luôn được
   không... nếu khách vẫn muốn gọi nhân viên thì mới có thêm option"): mọi chỗ tính tiền mở
   bảng Thanh toán với Chuyển khoản ngay chọn sẵn; hai cách cần người nằm sau một nút phụ.
   Bảng Trợ giúp cũng vậy: việc máy làm được đứng trước, việc cần người đứng sau. */
export const LY_DO_CAN_NGUOI = [LY_DO_GOI[2], LY_DO_GOI[3], LY_DO_GOI[4], LY_DO_GOI[0]];
/* Đơn còn tính tiền: bỏ đơn quầy từ chối hoặc hết hạn (quầy chưa nhận nên
   không vào bill). */
export const TT_KHONG_TINH = ['Từ chối', 'Hết hạn'];

/* Ô xuất hoá đơn điện tử (không bắt buộc): mã số thuế 10 số, 12 số, 10-3 số
   chi nhánh, hoặc email. Trả {ok, gt (đã chuẩn), cau (lỗi)}. Rỗng là hợp lệ.
   THUẦN. Cùng luật mã số thuế của màn quầy (ban_hang._chuan_mst). */
export function chuanHoaDon(v) {
  const s = String(v || '').trim();
  if (!s) return {ok: true, gt: ''};
  if (s.includes('@')) {
    const e = s.toLowerCase().replace(/\s+/g, '');
    return /^[^@\s]+@[^@\s]+\.[a-z]{2,}$/.test(e) && e.length <= 80 ? {ok: true, gt: e} : {ok: false, cau: 'Email chưa đúng dạng, ví dụ ketoan@congty.vn.'};
  }
  const so = s.replace(/[\s.]/g, '');
  if (/^\d{10}$/.test(so) || /^\d{12}$/.test(so)) return {ok: true, gt: so};
  if (/^\d{10}-?\d{3}$/.test(so)) return {ok: true, gt: so.slice(0, 10) + '-' + so.replace('-', '').slice(10)};
  return {ok: false, cau: 'Mã số thuế gồm 10 số, 12 số, hoặc 10 số - 3 số cho chi nhánh.'};
}

/* Chi tiết gửi quầy khi khách bấm Thanh toán: cách trả, rồi thông tin hoá
   đơn. Cắt đúng trần 120 ký tự của máy chủ (goi_mon_ban.DAI_CHI_TIET). THUẦN. */
export function chiTietTra(cach, hd) {
  const c = CACH_TRA.find(x => x.ma === cach);
  if (!c) return '';
  return (c.chi + (hd ? ' · Xuất hoá đơn: ' + hd : '')).slice(0, 120);
}

/* Tổng hợp các lượt gọi của bàn cho thanh đơn và màn Đơn của bàn. THUẦN theo
   G.don. tamTinh: món gọi từ MÁY NÀY (số máy chủ chốt lúc gọi); lượt bị từ
   chối, hết hạn không tính.

   Codex PR #545 vòng 6: quầy nhận lượt nào thì nhập vào phiếu tạm tính CHUNG
   của bàn, phiếu đó có cả món máy khác cùng bàn gọi và món thu ngân thêm. Cần
   thanh toán vì vậy lấy tổng phiếu máy chủ báo kèm lượt đã nhận (tt.bill:
   khoa, tong); nhiều lượt cùng phiếu tính một lần. Lượt chưa vào phiếu (chờ
   quầy nhận, hoặc máy chủ chưa báo phiếu) cộng thêm theo tạm tính của lượt.

   Codex PR #545 vòng 7: (1) nhịp tự động chỉ hỏi lượt còn chờ, nên số phiếu
   của lượt hỏi SAU CÙNG mới đúng, không phải của lượt đứng cuối danh sách:
   mỗi lần hỏi được đóng số thứ tự tt.hoi, chọn số phiếu có tt.hoi lớn nhất.
   (2) Máy chủ đọc tổng phiếu lỗi vẫn báo khoá phiếu (tong rỗng): lượt đó vẫn
   thuộc phiếu, có lượt khác cùng phiếu đọc được tổng thì lượt này không cộng
   thêm; cả phiếu chưa đọc được tổng mới tạm tính theo các lượt của nó. */
export function tomDon(don) {
  const tinh = (don || []).filter(d => !TT_KHONG_TINH.includes((d.tt && d.tt.trang_thai) || 'Chờ nhận'));
  const tien = d => Number(d.tt && d.tt.tam_tinh) || 0;
  const coSo = v => v !== null && v !== undefined && v !== '' && Number.isFinite(Number(v));
  const bill = new Map();
  let ngoai = 0;
  for (const d of tinh) {
    const b = d.tt && d.tt.trang_thai === 'Đã nhận' && d.tt.bill;
    if (!(b && b.khoa)) { ngoai += tien(d); continue; }
    const k = String(b.khoa);
    const x = bill.get(k) || {tong: null, hoi: -1, theoLuot: 0, ud: null, diem: 0};
    x.theoLuot += tien(d);
    const hoi = Number(d.tt.hoi) || 0;
    if (coSo(b.tong) && hoi >= x.hoi) { x.tong = Number(b.tong); x.hoi = hoi; x.ud = b.ud || null; x.diem = Math.max(0, Number(b.diem) || 0); }
    bill.set(k, x);
  }
  /* v643: ưu đãi khách chọn đã trừ trong tong của hoá đơn (máy chủ trừ ngay);
     "Hoá đơn của bàn" hiện số TRƯỚC ưu đãi, dòng "Ưu đãi" hiện phần đã trừ. */
  let hoaDon = 0, coHoaDon = false, giamUd = 0, giamDiem = 0, uuDai = null;
  for (const x of bill.values()) {
    if (x.tong === null) { ngoai += x.theoLuot; continue; }
    const g = x.ud ? Math.max(0, Number(x.ud.giam) || 0) : 0;
    hoaDon += x.tong + g + x.diem; giamUd += g; giamDiem += x.diem; coHoaDon = true;
    if (x.ud && !uuDai) uuDai = {ten: String(x.ud.ten || ''), giam: g, lyDo: String(x.ud.ly_do || ''), sdt: String(x.ud.sdt || '')};
  }
  return {
    soLuot: tinh.length,
    soMon: tinh.reduce((a, d) => a + ((d.tt && d.tt.mon) || []).reduce((b, x) => b + (Number(x.sl) || 0), 0), 0),
    tamTinh: tinh.reduce((a, d) => a + tien(d), 0),
    choNhan: tinh.filter(d => ((d.tt && d.tt.trang_thai) || 'Chờ nhận') === 'Chờ nhận').length,
    coHoaDon, hoaDon, ngoaiHoaDon: ngoai, coNgoai: coHoaDon && ngoai > 0, canTra: hoaDon - giamUd - giamDiem + ngoai,
    giamUd, giamDiem, uuDai,
  };
}

/* Codex PR #545 vòng 4: trước đây chỉ lưu 10 lượt gần nhất, bàn gọi hơn mười
   lượt chưa trả mà tải lại trang thì tổng cần thanh toán hụt. Lượt còn tính
   tiền (chờ nhận, đã nhận mà bill chưa chốt) KHÔNG BAO GIỜ bị cắt; khi quá
   trần chỉ bỏ lượt cũ bị từ chối, hết hạn. Lượt đã trả đã rời G.don từ trước
   (boLuotDaTra). Trần chỉ để chặn bộ nhớ phình vô hạn. THUẦN. */
export const LUOT_LUU_TOI_DA = 200;
export function donCanLuu(don) {
  const ds = (don || []).slice();
  let thua = ds.length - LUOT_LUU_TOI_DA;
  if (thua <= 0) return ds;
  return ds.filter(d => {
    if (thua > 0 && TT_KHONG_TINH.includes((d.tt && d.tt.trang_thai) || 'Chờ nhận')) { thua -= 1; return false; }
    return true;
  });
}

/* Tên bàn chuẩn, cùng luật so_do_ban.chuan_ten_ban: "a01" -> "A1", "05" -> "5",
   "VIP2"; sai thì ''. v647: bàn đặt tên theo khu (A1, B1, VIP1). THUẦN. */
export function chuanTenBan(ban) {
  const s = String(ban == null ? '' : ban).toUpperCase().trim();
  const m = /^(?:([A-Z]{1,4})[ \-_.]?)?0*([0-9]{1,2})$/.exec(s);
  if (!m) return '';
  const n = Number(m[2]);
  return (n >= 1 && n <= 99) ? (m[1] || '') + n : '';
}

/* ?diem=TCV&ban=A1&k=... -> {diem, ban, k} hoặc null. THUẦN. */
export function docLinkBan(timKiem) {
  let q;
  try { q = new URLSearchParams(String(timKiem || '')); } catch (e) { return null; }
  const diem = String(q.get('diem') || '').toUpperCase().replace(/[^A-Z0-9]/g, '').slice(0, 20);
  const ban = chuanTenBan(String(q.get('ban') || '').trim());
  const k = String(q.get('k') || '').trim().toLowerCase();
  if (!diem || !ban || !/^[0-9a-f]{16}$/.test(k)) return null;
  return {diem, ban, k};
}

/* Khoá một dòng giỏ: cùng món cùng lựa chọn cùng topping thì gộp. THUẦN. */
export function khoaDong(ma, tc, tp) {
  const p = Object.keys(tc || {}).sort().filter(k => tc[k]).map(k => k + '=' + tc[k]);
  const q = (tp || []).map(x => x.ma).slice().sort();
  return ma + '|' + p.join(';') + (q.length ? '|' + q.join(',') : '');
}

/* Số đã có trong giỏ của một mã (mọi lựa chọn). THUẦN. */
export function daCo(gio, ma) { return (gio || []).filter(x => x.ma === ma).reduce((a, x) => a + x.sl, 0); }

/* Chuỗi lựa chọn hiện trên dòng giỏ, đúng thứ tự nhóm của món. THUẦN. */
export function chuTuyChon(tc, nhom) {
  return (nhom || []).map(n => (tc || {})[n.nhom]).filter(Boolean).join(', ');
}

/* Đơn giá một dòng giỏ kể cả topping. THUẦN. */
export function giaDong(x) { return (Number(x.gia) || 0) + (x.tp || []).reduce((a, t) => a + (Number(t.gia) || 0), 0); }

/* Chữ không dấu, thường, chỉ chữ số và khoảng trắng để tìm. THUẦN. */
export function chuanTim(s) {
  return String(s || '').toLowerCase().normalize('NFD').replace(/[̀-ͯ]/g, '').replace(/đ/g, 'd')
    .replace(/[^a-z0-9]+/g, ' ').trim();
}
/* Mọi từ khách gõ đều có trong tên (hoặc mô tả) món. THUẦN. */
export function khopTim(ten, moTa, q) {
  const tu = chuanTim(q).split(' ').filter(Boolean);
  if (!tu.length) return true;
  const trong = ' ' + chuanTim(ten) + ' ' + chuanTim(moTa) + ' ';
  return tu.every(x => trong.includes(x));
}

/* v667 (anh Việt 17/11/2026): tên cửa hàng trên thanh gạt Tại quầy ngắt dòng CỐ ĐỊNH,
   không để chữ tự rớt. Hai cửa hàng đã chốt chữ: "THE VAGABOND / QUẬN 1" (thay
   "The Vagabond District 1") và "NHÀ VĂN HOÁ / THANH NIÊN". Cửa hàng khác: ngắt ở chỗ
   hai dòng đều nhau nhất, dòng đầu không ngắn hơn dòng sau. THUẦN, trả 1 đến 2 dòng. */
export const TEN_QUAY_CHOT = [
  {khop: ['district 1', 'quan 1', 'tran cao van'], dong: ['THE VAGABOND', 'QUẬN 1']},
  {khop: ['nha van hoa', 'thanh nien', 'pham ngoc thach'], dong: ['NHÀ VĂN HOÁ', 'THANH NIÊN']}];
export function tenQuayHaiDong(ten) {
  const goc = String(ten || '').trim().replace(/\s+/g, ' ');
  if (!goc) return [];
  const c = ' ' + chuanTim(goc) + ' ';
  const chot = TEN_QUAY_CHOT.find(x => x.khop.some(k => c.includes(' ' + k + ' ')));
  if (chot) return chot.dong.slice();
  const tu = goc.toLocaleUpperCase('vi').split(' ');
  if (tu.length < 2) return [tu[0]];
  /* Chọn chỗ ngắt để dòng dài hơn ngắn nhất; bằng nhau thì dòng đầu dài hơn. */
  let tot = 1, dai = Infinity;
  for (let i = 1; i < tu.length; i++) {
    const a = tu.slice(0, i).join(' ').length, b = tu.slice(i).join(' ').length, m = Math.max(a, b);
    if (m < dai || (m === dai && a >= b)) { tot = i; dai = m; }
  }
  return [tu.slice(0, tot).join(' '), tu.slice(tot).join(' ')];
}

/* Tách size khỏi tên đồ uống của danh mục: "Hồng Trà Vải Thiều, Size L, Đá/Iced"
   -> {goc: "Hồng Trà Vải Thiều", size: "L", nong: false}. Tên không có size thì
   size rỗng. "Đá/Iced", "Nóng/Hot" là cách pha, bỏ khỏi tên hiện, giữ cờ nóng. THUẦN. */
export const MAU_SIZE = /,?\s*size\s*([SML]|XL)\b/i;
export function tachSize(ten) {
  let s = String(ten || '');
  const m = MAU_SIZE.exec(s);
  const size = m ? m[1].toUpperCase() : '';
  if (m) s = s.slice(0, m.index) + s.slice(m.index + m[0].length);
  const nong = /\b(?:nóng|hot)\b/i.test(s);
  s = s.replace(/,?\s*(?:đá\s*\/\s*iced|iced|nóng\s*\/\s*hot|hot)\s*$/i, '');
  s = s.replace(/\s*,\s*,/g, ',').replace(/\s+,/g, ',').replace(/\s{2,}/g, ' ').replace(/^[,\s]+|[,\s]+$/g, '');
  return {goc: s || String(ten || ''), size, nong};
}
const THU_TU_SIZE = {S: 0, M: 1, L: 2, XL: 3};
/* Gộp các size của cùng một tên thành MỘT dòng để danh sách ngắn một nửa.
   Mỗi dòng: ma (size rẻ nhất), ten gốc, bienThe [{ma, size, gia, ten}] theo
   S, M, L; gia là giá thấp nhất. Tên không size hay chỉ có một size thì giữ
   nguyên dòng, bienThe có đúng một phần tử. THUẦN. */
export function gomSize(ds) {
  const theoTen = new Map();
  for (const m of ds || []) {
    const {goc, size, nong} = tachSize(m.ten);
    /* v640: gộp size trong CÙNG một nhóm menu (quản lý có thể để M và L ở hai nhóm). */
    const k = chuanTim(goc) + (nong ? '|nong' : '') + '|' + (m.nhom_hien || '');
    if (!theoTen.has(k)) theoTen.set(k, {goc, nong, ds: []});
    theoTen.get(k).ds.push({m, size});
  }
  const ra = [];
  for (const g of theoTen.values()) {
    g.ds.sort((a, b) => (THU_TU_SIZE[a.size] ?? 9) - (THU_TU_SIZE[b.size] ?? 9) || (Number(a.m.gia) || 0) - (Number(b.m.gia) || 0));
    const bienThe = g.ds.map(x => ({ma: x.m.ma, size: x.size, gia: Number(x.m.gia) || 0, ten: x.m.ten, tp: x.m.tp, tc: x.m.tc}));
    const dau = g.ds[0].m;
    const gop = g.ds.length > 1;
    ra.push({...dau, ten: gop ? g.goc + (g.nong ? ' (nóng)' : '') : dau.ten, ma: dau.ma, gia: Math.min(...bienThe.map(b => b.gia)),
      bienThe, gop, nong: g.nong,
      mo_ta: g.ds.map(x => x.m.mo_ta).find(Boolean) || '', anh: g.ds.map(x => x.m.anh).find(Boolean) || ''});
  }
  return ra;
}

/* Gộp ly đá và ly nóng của cùng một món thành MỘT ô (anh Việt 31/12/2026: trang quét
   QR phải nhìn như app đồ ăn). Chỉ dùng ở trang gọi món tại bàn. Mỗi món vẫn giữ mã
   riêng trong bienThe; nhiet là 'da', 'nong' hoặc ''. Chỉ gộp trong cùng nhóm menu.
   Tên hiện bỏ đuôi Đá/Iced, Nóng/Hot vì đã có nhãn; tên vào giỏ ghép lại nhãn. THUẦN. */
export function nhietCua(ten) {
  const s = String(ten || '');
  if (/(?:nóng\s*\/\s*hot|\bhot|nóng)\s*\)?\s*$/i.test(s)) return 'nong';
  return /(?:đá\s*\/\s*iced|\biced)\s*$/i.test(s) ? 'da' : '';
}
export function gomNhiet(ds) {
  const ra = [], theo = new Map();
  for (const m of ds || []) {
    if (m.loai !== 'nuoc') { ra.push(m); continue; }
    const bt = (m.bienThe || []).map(b => ({...b, nhiet: nhietCua(b.ten), anh: m.anh || ''}));
    const goc = tachSize((m.bienThe[0] || {}).ten || m.ten).goc.replace(/\s+(?:nóng|đá)$/i, '');
    const k = chuanTim(goc) + '|' + (m.nhom_hien || '');
    const cu = theo.get(k);
    /* Hai món khác nhau tình cờ trùng tên và cùng nhiệt độ thì không được nuốt nhau. */
    if (cu && !bt.some(b => cu.bienThe.some(c => c.nhiet === b.nhiet && c.size === b.size))) {
      cu.bienThe = cu.bienThe.concat(bt).sort((a, b) => (a.nhiet === 'nong') - (b.nhiet === 'nong'));
      cu.ma = cu.bienThe[0].ma; cu.gia = Math.min(...cu.bienThe.map(b => b.gia));
      cu.anh = (cu.bienThe.find(b => b.anh) || {}).anh || ''; cu.mo_ta = cu.mo_ta || m.mo_ta; cu.gop = true;
      continue;
    }
    const x = {...m, ten: goc, bienThe: bt};
    if (!cu) theo.set(k, x);
    ra.push(x);
  }
  return ra;
}
/* Chữ để tìm của một thẻ: thẻ gộp bỏ đuôi Đá, Nóng, size khỏi tên nên phải tìm cả tên từng loại. THUẦN. */
export const chuTimCua = m => [m.ten].concat((m.bienThe || []).map(b => b.ten)).filter(Boolean).join(' ');
export const cacNhiet = m => [...new Set((m.bienThe || []).map(b => b.nhiet).filter(Boolean))];

/* Chia danh sách thành từng khối cho trang gọi món tại bàn: Được gọi nhiều (thứ tự
   máy chủ đếm từ hoá đơn thật của quầy), Combo, rồi từng nhóm bánh và đồ uống theo
   thứ tự menu. Đang tìm thì chỉ một khối kết quả. THUẦN. */
export const HOT_TOI_DA = 8;
export function khoiO2O(qh, hot, t) {
  if (!qh) return [];
  const mon = qh.mon || [];
  if (qh.tim) return mon.length ? [{k: 'tim', ten: t('o2o_ket_qua', 'Kết quả tìm'), kieu: 'luoi', mon}] : [];
  const ra = [], thuTu = new Map((hot || []).map((ma, i) => [ma, i]));
  const hang = m => Math.min(...(m.bienThe || [{ma: m.ma}]).map(b => (thuTu.has(b.ma) ? thuTu.get(b.ma) : Infinity)));
  const nong = mon.filter(m => m.loai !== 'combo' && m.anh && hang(m) < Infinity).sort((a, b) => hang(a) - hang(b)).slice(0, HOT_TOI_DA);
  if (nong.length >= 3) ra.push({k: 'hot', ten: t('o2o_goi_nhieu', 'Được gọi nhiều'), kieu: 'lon', mon: nong});
  const combo = mon.filter(m => m.loai === 'combo');
  if (combo.length) ra.push({k: 'combo', ten: t('goi_ban_chip_combo', 'Combo'), kieu: 'lon', mon: combo});
  const nhom = new Map();
  mon.filter(m => m.loai !== 'combo').forEach(m => {
    const banh = m.loai === 'banh', ten = String((banh ? m.nhom : (m.nhomTen || m.nhom_goc)) || '').trim() || (banh ? t('goi_ban_banh_khac', 'Bánh khác') : t('quay_chip_nuoc', 'Đồ uống'));
    const k = (banh ? 'b:' : 'n:') + ten;
    if (!nhom.has(k)) nhom.set(k, {k, ten, kieu: 'luoi', banh, mon: []});
    nhom.get(k).mon.push(m);
  });
  const cac = [...nhom.values()], viTri = g => { const i = THU_TU_NHOM_BANH.indexOf(g.ten); return i < 0 ? 99 : i; };
  const banh = cac.filter(g => g.banh).sort((a, b) => viTri(a) - viTri(b));
  let i = 0;
  return ra.concat(cac.map(g => (g.banh ? banh[i++] : g)));
}

/* v640: menu đang chạy của điểm (Đơn hàng và Sales > Biên tập menu) gửi kèm nhom_menu
   [{ma, ten, loai}] theo thứ tự quản lý kéo thả; mỗi đồ uống mang nhom_hien.
   Trả {nhom (chip), ds (món theo thứ tự nhóm rồi thứ tự món)}. THUẦN. */
export function theoMenu(nhomMenu, banh, nuoc, t) {
  const nhom = [{n: '', ten: t('tat_ca_muc', 'Tất cả'), so: 0}], ds = [];
  for (const g of nhomMenu || []) {
    if (g.loai === 'banh') {
      if (!banh.length) continue;
      nhom.push({n: 'banh', ten: g.ten || t('quay_chip_banh', 'Bánh trên tủ'), so: banh.length});
      ds.push(...banh.map(m => ({...m, nhomTen: g.ten || ''})));
      continue;
    }
    const cac = nuoc.filter(m => m.nhom_hien === g.ma);
    if (!cac.length) continue;
    nhom.push({n: 'g:' + g.ma, ten: g.ten, so: cac.length});
    ds.push(...cac.map(m => ({...m, nhomTen: g.ten})));
  }
  nhom[0].so = ds.length;
  return {nhom, ds};
}

/* Chip nhóm của tab Tại quầy: Tất cả, Bánh trên tủ, rồi từng nhóm đồ uống có
   món (theo nhom_goc); đồ uống không có nhom_goc (bản cũ) gom chip Đồ uống. THUẦN. */
export function chipNhom(banh, nuoc, t) {
  const nhom = [{n: '', ten: t('tat_ca_muc', 'Tất cả'), so: banh.length + nuoc.length}];
  if (banh.length) nhom.push({n: 'banh', ten: t('quay_chip_banh', 'Bánh trên tủ'), so: banh.length});
  for (const [goc, nhan] of NHOM_NUOC) {
    const so = nuoc.filter(m => m.nhom_goc === goc).length;
    if (so) nhom.push({n: 'nuoc:' + goc, ten: nhan, so});
  }
  const le = nuoc.filter(m => !NHOM_NUOC.some(([goc]) => goc === m.nhom_goc)).length;
  if (le) nhom.push({n: 'nuoc', ten: t('quay_chip_nuoc', 'Đồ uống'), so: le});
  return nhom;
}
/* v642: món thành phần của combo để hiện: "2 Trà Lài Đào (M), Canelé". THUẦN. */
export function moTaCombo(tp) {
  return (tp || []).map(x => ((Number(x.sl) || 0) > 1 ? x.sl + ' ' : '') + (x.ten || x.ma)).join(', ');
}
/* v642 (anh Việt 06/11/2026): combo cố định quầy đang chạy (máy chủ đã lọc theo
   luật bán của hoá đơn và theo bánh, nước đang bày) đứng đầu danh sách, có chip
   Combo riêng. Giá bộ do máy chủ tính, hoá đơn tự rã thành món. THUẦN. */
export function dungCombo(ds) {
  return (ds || []).filter(c => c && c.ma && Number(c.gia) > 0 && Number(c.con) > 0).map(c => ({
    ...c, loai: 'combo', con: Number(c.con) || 0, gia: Number(c.gia) || 0,
    gocHien: Number(c.goc) > Number(c.gia) ? Number(c.goc) : 0,
    mo_ta: moTaCombo(c.thanh_phan) + (c.mo_ta ? ' · ' + c.mo_ta : ''),
    bienThe: [{ma: c.ma, size: '', gia: Number(c.gia) || 0, ten: c.ten}]}));
}
/* v655 (Dễ báo 13/11, anh Việt chọn A): hai tầng trên trang gọi món tại bàn.
   Tầng lớn: Tất cả, Combo (nếu có), Bánh, Đồ uống. Chọn Bánh thì chip nhỏ chia
   theo nhóm món của danh mục (Bánh lạnh, Bánh nướng, Bánh khô trước, nhóm khác
   sau); chọn Đồ uống thì chip nhỏ là các nhóm đồ uống như cũ (theo Biên tập
   menu). Tầng chỉ có một nhóm nhỏ thì không bày hàng chip nhỏ. THUẦN. */
export const THU_TU_NHOM_BANH = ['Bánh lạnh', 'Bánh nướng', 'Bánh khô'];
export function tangCua(m) { return m.loai === 'combo' ? 'combo' : (m.loai === 'banh' ? 'banh' : 'nuoc'); }
export function chiaTang(ds, nhomNuoc, tangChon, t) {
  const dem = k => ds.filter(m => tangCua(m) === k).length;
  const tang = [{n: '', ten: t('tat_ca_muc', 'Tất cả'), so: ds.length}];
  if (dem('combo')) tang.push({n: 'combo', ten: t('goi_ban_chip_combo', 'Combo'), so: dem('combo')});
  if (dem('banh')) tang.push({n: 'banh', ten: t('goi_ban_tang_banh', 'Bánh'), so: dem('banh')});
  if (dem('nuoc')) tang.push({n: 'nuoc', ten: t('goi_ban_tang_nuoc', 'Đồ uống'), so: dem('nuoc')});
  const chon = tang.some(x => x.n === tangChon) ? tangChon : '';
  const banh = ds.filter(m => m.loai === 'banh');
  const tenNhom = m => String(m.nhom || '').trim() || t('goi_ban_banh_khac', 'Bánh khác');
  const cac = [...new Set(banh.map(tenNhom))];
  cac.sort((a, b) => {
    const ia = THU_TU_NHOM_BANH.indexOf(a), ib = THU_TU_NHOM_BANH.indexOf(b);
    return (ia < 0 ? 99 : ia) - (ib < 0 ? 99 : ib) || a.localeCompare(b, 'vi');
  });
  const chipBanh = cac.map(g => ({n: 'b:' + g, ten: g, so: banh.filter(m => tenNhom(m) === g).length}));
  const chipNuoc = (nhomNuoc || []).filter(x => x.n.startsWith('g:') || x.n === 'nuoc' || x.n.startsWith('nuoc:'));
  let nho = [];
  if (chon === 'banh') {
    nho = [{n: '', ten: t('goi_ban_tat_ca_banh', 'Tất cả bánh'), so: banh.length}].concat(chipBanh);
  } else if (chon === 'nuoc') {
    nho = [{n: '', ten: t('goi_ban_tat_ca_nuoc', 'Tất cả đồ uống'), so: dem('nuoc')}].concat(chipNuoc);
  } else if (!chon) {
    /* v670 (Minh Vũ 17/11): ở Tất cả bày luôn mọi nhóm món (Bánh lạnh, Bánh nướng,
       Bánh khô, rồi Trà, Cà phê...) để khách chạm thẳng vào nhóm, không phải chọn
       Bánh hay Đồ uống trước. */
    nho = [{n: '', ten: t('goi_ban_moi_nhom', 'Mọi nhóm'), so: ds.length}].concat(chipBanh, chipNuoc);
  }
  return {tang, tangChon: chon, nho: nho.length > 2 ? nho : []};
}
function thuocChip(m, chip) {
  if (!chip) return true;
  if (chip.startsWith('b:')) return m.loai === 'banh' && (String(m.nhom || '').trim() || 'Bánh khác') === chip.slice(2);
  if (chip === 'combo') return m.loai === 'combo';
  if (chip === 'banh') return m.loai === 'banh';
  if (chip.startsWith('g:')) return m.loai === 'nuoc' && m.nhom_hien === chip.slice(2);
  if (chip === 'nuoc') return m.loai === 'nuoc' && !NHOM_NUOC.some(([goc]) => goc === m.nhom_goc);
  if (chip.startsWith('nuoc:')) return m.loai === 'nuoc' && m.nhom_goc === chip.slice(5);
  return true;
}

/* Phần tab Tại quầy đang bày: quầy chọn, món theo chip và ô tìm, tổng bánh
   còn. THUẦN theo S và G. Bánh trên tủ (đếm "còn") và đồ uống (gộp size)
   chung một danh sách. Mở từ QR một bàn thì chỉ còn đúng quầy của bàn đó. */
/* v662: món có bán ở kênh này không. Máy chủ gửi cờ tai_ban, giao (0 hoặc 1);
   bản cũ không gửi cờ thì Tại bàn coi như bán, Giao coi như KHÔNG bán. THUẦN. */
export function banOKenh(m, kenh) {
  if (kenh === 'giao') return Number(m && m.giao) === 1;
  return !(m && m.tai_ban !== undefined && Number(m.tai_ban) === 0);
}
/* v668: mọi món GIAO được của một quầy (bánh trên tủ và đồ uống gộp size), dùng cho
   khối Uống kèm, Ăn kèm của khung Đặt giao. THUẦN. */
export function monGiaoCuaQuay(chon) {
  if (!chon) return [];
  const banh = (chon.mon || []).filter(m => banOKenh(m, 'giao')).map(m => ({...m, loai: 'banh', bienThe: [{ma: m.ma, size: '', gia: Number(m.gia) || 0, ten: m.ten}]}));
  return banh.concat(gomSize((chon.do_uong || []).filter(m => banOKenh(m, 'giao')).map(m => ({...m, loai: 'nuoc'}))));
}
/* Mọi món gọi được tại bàn của quầy, đã gộp đá nóng: nguồn cho khối Uống kèm, Ăn kèm của giỏ. THUẦN. */
export function monBanCuaQuay(chon) {
  if (!chon) return [];
  const banh = (chon.mon || []).filter(m => banOKenh(m, 'tai_ban')).map(m => ({...m, loai: 'banh', bienThe: [{ma: m.ma, size: '', gia: Number(m.gia) || 0, ten: m.ten}]}));
  return banh.concat(gomNhiet(gomSize((chon.do_uong || []).filter(m => banOKenh(m, 'tai_ban')).map(m => ({...m, loai: 'nuoc'})))));
}
/* v670: combo của một kênh. Bản máy chủ cũ không gửi cờ thì Tại bàn coi như bán,
   Giao coi như KHÔNG bán (cùng luật banOKenh của món). THUẦN. */
export function comboTheoKenh(ds, kenh) {
  if (kenh !== 'tai_ban' && kenh !== 'giao') return [];
  return (ds || []).filter(c => banOKenh(c, kenh)).map(c => (kenh === 'giao' && c.con_giao !== undefined ? {...c, con: c.con_giao} : c));
}
export function dungQuayHien(S, G, t) {
  let quay = (S.STORE && S.STORE.quay) || [];
  if (G && G.ban && G.ban.ok) quay = quay.filter(q => q.ma === G.ban.diem);
  if (!quay.length) return null;
  const chon = quay.find(q => q.ma === S.quayChon) || quay[0];
  /* v662: mở từ QR bàn là kênh Tại bàn; tab Tại quầy trên trang chủ là kênh Giao
     (WEBORDER), chỉ món quản lý đã tick Giao ở Biên tập menu. */
  /* Cùng điều kiện chế độ của taoGoiBan.cheDo: chưa ở tab Tại quầy thì chưa lọc. */
  const kenh = (G && G.ban && G.ban.ok) ? 'tai_ban' : (S.tab === 'store' ? 'giao' : '');
  const banh = (chon.mon || []).filter(m => !kenh || banOKenh(m, kenh)).map(m => ({...m, loai: 'banh', bienThe: [{ma: m.ma, size: '', gia: Number(m.gia) || 0, ten: m.ten}]}));
  const nuoc = gomSize((chon.do_uong || []).filter(m => !kenh || banOKenh(m, kenh)).map(m => ({...m, loai: 'nuoc'})));
  const nuocHien = kenh === 'tai_ban' ? gomNhiet(nuoc) : nuoc;
  const tim = (S.timQuay || '').trim();
  let ds, nhom;
  /* Có trường nhom_menu (kể cả mảng RỖNG: quản lý tắt hết nhóm) là đi theo menu;
     chỉ khi máy chủ bản cũ không gửi trường này mới bày kiểu cũ (Codex PR #543:
     coi mảng rỗng là bản cũ thì bánh đã tắt hiện lại cùng nút gọi món). */
  const coMenu = Array.isArray(chon.nhom_menu);
  if (coMenu) ({nhom, ds} = theoMenu(chon.nhom_menu, banh, nuocHien, t));
  else { ds = banh.concat(nuocHien); nhom = chipNhom(banh, nuocHien, t); }
  /* Combo bày ở gọi món tại bàn và (v670, Minh Vũ 17/11) ở tab Tại quầy đặt giao,
     mỗi kênh theo cờ máy chủ gửi (combo bán Giao khi mọi món thành phần tick Giao
     và luật bán cho phép nguồn phiếu của đơn giao). Số bộ của kênh Giao là con_giao.
     Xem tủ bánh thường (chưa vào tab Tại quầy) không bày combo. */
  const combo = dungCombo(comboTheoKenh(chon.combo, kenh));
  if (combo.length) {
    ds = combo.concat(ds);
    nhom.splice(1, 0, {n: 'combo', ten: t('goi_ban_chip_combo', 'Combo'), so: combo.length});
    nhom[0].so += combo.length;
  }
  /* Đầu mục "Còn N bánh" chỉ đếm bánh đang hiện theo menu. */
  const banhHien = coMenu && !chon.nhom_menu.some(g => g.loai === 'banh') ? [] : banh;
  /* v655: hai tầng. `nhom` trả ra là hàng chip NHỎ của tầng đang chọn (rỗng
     khi Tất cả, Combo, hay tầng chỉ có một nhóm). Tầng hay chip đang chọn
     không còn món (đổi quầy, bán hết) thì coi như Tất cả. */
  const hai = chiaTang(ds, nhom, S.tangQuay || '', t);
  const chip = hai.nho.some(n => n.n === S.nhomQuay) ? S.nhomQuay : '';
  const mon = ds.filter(m => (!hai.tangChon || tangCua(m) === hai.tangChon) && thuocChip(m, chip) && khopTim(chuTimCua(m), m.mo_ta, tim));
  const rong = mon.length ? '' : (tim ? 'tim' : 'het');
  return {quay, chon, mon, tong: banhHien.reduce((a, m) => a + (m.con || 0), 0), soBanh: banhHien.length,
    tang: hai.tang, tangChon: hai.tangChon, nhom: hai.nho, chip, tim, rong, topping: chon.topping || [], hot: chon.hot || []};
}

/* v643 ưu đãi tại bàn (anh Việt duyệt mẫu 07/11/2026, "Máy tự trừ ngay").
   Câu cho lý do đăng nhập máy chủ trả (dang_nhap.gui_ma, xac_thuc), cùng
   câu trang Thành viên. */
export const LY_DO_DN = ['chua_mo', 'so_dien_thoai_khong_dung', 'gui_qua_nhieu', 'khong_gui_duoc', 'ma_het_han', 'ma_khong_dung', 'sai_qua_nhieu'];
export function cauDn(ly, t) {
  switch (ly) {
    case 'chua_mo': return t('goi_ban_dn_chua_mo', 'Đăng nhập thành viên đang tạm đóng. Quý khách nhờ thu ngân áp ưu đãi.');
    case 'so_dien_thoai_khong_dung': return t('goi_ban_dn_sdt', 'Kiểm tra lại số điện thoại.');
    case 'gui_qua_nhieu': return t('goi_ban_dn_gui_nhieu', 'Đã gửi nhiều mã. Chờ 30 phút rồi thử lại.');
    case 'khong_gui_duoc': return t('tv767_dn_khong_gui', 'Chưa gửi được mã. Chờ một chút hoặc nhờ thu ngân hỗ trợ.');
    case 'ma_het_han': return t('goi_ban_dn_het_han', 'Mã đã hết hạn. Gửi mã mới để tiếp tục.');
    case 'ma_khong_dung': return t('tv767_dn_sai_ma', 'Mã chưa đúng. Kiểm tra tin nhắn vừa nhận.');
    case 'sai_qua_nhieu': return t('goi_ban_dn_sai_nhieu', 'Đã nhập sai quá nhiều lần. Gửi mã mới để tiếp tục.');
    default: return '';
  }
}
/* v767 (anh Việt 09/12/2026): khách chọn nhận mã qua Zalo hay WhatsApp; gửi
   hỏng thì mời bấm nút kênh còn lại, máy không tự gửi kênh kia. THUẦN. */
export const kenhMa = k => (k === 'whatsapp' ? 'whatsapp' : 'zalo');
export const tenKenhMa = k => (kenhMa(k) === 'whatsapp' ? 'WhatsApp' : 'Zalo');
export function cauKenhLoi(k, t) {
  return kenhMa(k) === 'whatsapp' ? t('tv767_loi_wa', 'Chưa gửi được mã qua WhatsApp. Kiểm tra số có dùng WhatsApp, hoặc bấm Nhận mã qua Zalo.') : t('tv767_loi_zalo', 'Chưa gửi được mã qua Zalo. Bấm Nhận mã qua WhatsApp để nhận bằng cách khác.');
}
/* Khoá một ưu đãi trong danh sách: loại + mã. THUẦN. */
export const khoaUd = x => (x ? String(x.loai) + ':' + String(x.ma) : '');
/* Số điện thoại khách gõ: chỉ giữ số, 9 tới 12 chữ số. THUẦN. */
export function soDt(v) { const so = String(v || '').replace(/\D/g, ''); return so.length >= 9 && so.length <= 12 ? so : ''; }
/* Ưu đãi chọn sẵn khi mở danh sách: đang dùng (nếu còn trong danh sách) rồi
   cái giảm nhiều nhất dùng được. THUẦN. */
export function chonSanUd(ds, hienTai) {
  const dung = (ds || []).filter(x => Number(x.dung_duoc));
  if (hienTai) { const k = (ds || []).find(x => x.ten === hienTai.ten && Number(x.dung_duoc)); if (k) return khoaUd(k); }
  return dung.length ? khoaUd(dung.slice().sort((a, b) => (Number(b.giam) || 0) - (Number(a.giam) || 0))[0]) : '';
}

/* Trang web không tự nối wifi được (iPhone, Android đều không cho). Android cho trình duyệt thật
   mở thẳng trang Wifi của máy; trình duyệt nằm trong Zalo, Facebook thì không, bấm vào là ra trang lỗi. */
export const LINK_CAI_DAT_WIFI = 'intent:#Intent;action=android.settings.WIFI_SETTINGS;end';
export function mayVaoWifi(ua) {
  const s = String(ua || '');
  if (/iPhone|iPad|iPod/.test(s)) return 'ios';
  if (/Android/.test(s) && /Chrome\//.test(s) && !/; wv\)|Version\/\d|Zalo|FBAN|FBAV|FB_IAB|Instagram|Line\/|musical_ly|TikTok/i.test(s)) return 'android';
  return 'khac';
}

export function taoGoiBan(moiTruong, S) {
  const {t, doc, ghi, luuTru = null, ngauNhien = null, hen = (f, ms) => setTimeout(f, ms), huyHen = id => clearTimeout(id),
    timKiem = () => '', toast = () => {}} = moiTruong;

  const G = reactive({
    link: docLinkBan(timKiem()),
    ban: null, daKiem: false,
    gio: [],
    gy: {cfg: null, dangHoi: false, da: []},   // v668 gợi ý mua thêm: cấu hình máy chủ, mã đã thêm từ gợi ý
    chon: null,          // bảng chọn một món: {m, bt (biến thể đang chọn), tc, tp: {ma: 1}, sl}
    moGio: false,
    ghiChu: [], ten: '', gt: '', gtHien: '',
    nonce: '', dangGui: false, loi: '',
    don: [],             // [{ma, token, tt}]
    wifi: {mo: false, chep: ''},   // dòng Wifi trên trang quét QR: chep '' | 'xong' | 'loi'
    chuong: {mo: false, lyDo: '', chiTiet: '', dangGui: false, loi: '', xong: null, nonce: '', nonceNd: ''},
    moDon: false,        // v642: màn "Đơn của bàn"
    tra: {mo: false, cach: 'ck', khac: false, xemMon: false, dangGui: false, loi: '', xong: null, nonce: '', nonceNd: '',
      /* v678 chuyển khoản ngay: info từ ck_ban.thong_tin, tt 'cho' | 'da_tra' | 'da_chot' | 'huy'. */
      ck: {info: null, dang: false, loi: '', tt: '', chep: '', them: false, lan: 0},
      /* v1370 hoá đơn công ty khách tự khai: luu '' | 'dang' | 'xong'; tay: tra không ra, khách điền tên và địa chỉ. */
      vat: {mo: false, mst: '', cty: '', dcCty: '', mail: '', mstBao: '', mstLoai: '', tay: false, luu: '', loi: '',
        /* Đã ghi lên bill nào, ghi nhóm nào: bill khác thì phải lưu lại; khách xoá ô đã ghi thì báo máy chủ xoá. */
        bill: '', da: {cty: false, mail: false}}},
    /* v643 ưu đãi tại bàn: buoc '' | 'dang' | 'sdt' | 'ma' | 'ds'. */
    ud: {mo: false, buoc: '', sdt: '', ma: '', ds: [], chon: '', hienTai: null, sdtCo: '', ve: 'don', coHoaDon: 0, dangGui: false, loi: '', bao: '', kenh: 'zalo'},
    /* v677 tích điểm (tich_diem_ban): trang_thai '' chưa biết | 'cho' bàn chưa có
       hoá đơn | 'trong' hoá đơn còn đứng tên khách chung | 'gan' | 'khac'. */
    tv: {trang_thai: '', dangGan: false, loi: '', hoi: 0},
    /* v1114 khách tự dùng điểm: the là {so_du, toi_da, da_tru, tien, ly_do} máy chủ báo, null thì ẩn ô. */
    diem: {the: null, dangGui: false, loi: '', lan: 0},
    /* v662 WEBORDER: đặt từ tab Tại quầy trên trang chủ, quầy giao hoặc khách tự lấy.
       diem: quầy của giỏ (đổi quầy thì giỏ cũ bỏ). gia: số máy chủ báo lần gần nhất. */
    web: {diem: '', tuLay: false, ten: '', sdt: '', diaChi: '', lat: null, lng: null, goiY: [], ma: '', pt: 'bank',
      dongY: false, ghiChu: '', gia: null, dangXem: false, dangGui: false, loi: '', nonce: '',
      /* v727 (Felix 07/12/2026): xuất hoá đơn công ty ngay trên form, cùng khối với trang Đặt bánh. */
      vat: false, mst: '', cty: '', dcCty: '', mailCty: '', mstBao: '', mstLoai: ''},
  });

  const khoaLuu = () => (G.link ? 'vgb-goi-ban-' + G.link.diem + '-' + G.link.ban : '');
  function luuDon() {
    if (!luuTru || !khoaLuu()) return;
    try { luuTru.setItem(khoaLuu(), JSON.stringify(donCanLuu(G.don).map(d => ({ma: d.ma, token: d.token})))); } catch (e) { /* bỏ qua */ }
  }
  function docDonLuu() {
    if (!luuTru || !khoaLuu()) return [];
    try {
      const v = JSON.parse(luuTru.getItem(khoaLuu()) || '[]');
      return Array.isArray(v) ? v.filter(d => d && /^[A-Za-z0-9-]{3,40}$/.test(d.ma || '') && /^[0-9a-f]{32}$/.test(d.token || '')) : [];
    } catch (e) { return []; }
  }

  /* Đang ở chế độ gọi món (link đúng) và quầy đang mở cửa. */
  /* v662: chưa mở từ QR bàn mà đang ở tab Tại quầy trên trang chủ là chế độ
     'giao' (WEBORDER): thêm món, giỏ, đặt giao hoặc tự lấy, trả trước. */
  const cheDo = computed(() => (!G.ban || !G.ban.ok) ? (G.daKiem && S.tab === 'store' ? 'giao' : '') : (G.ban.mo_cua ? 'goi' : 'dong'));
  const coGio = () => cheDo.value === 'goi' || cheDo.value === 'giao';
  const nhanBan = computed(() => (G.ban && G.ban.ok) ? (G.ban.ten + ' · ' + t('goi_ban_ban', 'Bàn') + ' ' + G.ban.ban)
    : (cheDo.value === 'giao' ? ((quayCua() || {}).ten || '') + ' · ' + t('web_giao_nhan', 'Giao tận nơi hoặc tự lấy') : ''));
  const soMon = computed(() => G.gio.reduce((a, x) => a + x.sl, 0));
  const tong = computed(() => G.gio.reduce((a, x) => a + giaDong(x) * x.sl, 0));
  const quayCua = () => {
    const ds = (S.STORE && S.STORE.quay) || [];
    if (G.ban && G.ban.ok) return ds.find(q => q.ma === G.ban.diem) || null;
    return ds.find(q => q.ma === S.quayChon) || ds[0] || null;
  };
  /* v1336: bản ảnh nhẹ máy chủ làm sẵn cho ảnh món tại quầy; chưa có thì '' (dùng ảnh gốc). */
  const anhNhe = url => { const b = (S.STORE && S.STORE.anh_nhe) || {}; return Object.prototype.hasOwnProperty.call(b, url) ? b[url] : ''; };
  const toppingQuay = () => ((quayCua() || {}).topping) || [];
  /* Thanh giỏ hiện khi có món và không bảng nào đang mở (nút nổi Zalo, Grab
     nâng lên theo, xem KenhNoi). */
  const coBang = () => G.moGio || !!G.chon || G.chuong.mo || G.moDon || G.tra.mo || G.ud.mo;
  const barMo = computed(() => coGio() && G.gio.length > 0 && !coBang());
  /* v642 (anh Việt 06/11/2026: gọi xong màn co lại, không xem được đơn, không
     có chỗ tính tiền): bàn đã gọi mà giỏ trống thì thanh đơn LUÔN hiện ở đáy
     (Bàn 5 · Đã gọi n lượt · Tạm tính · Xem đơn). Giỏ có món thì thanh giỏ
     đứng chỗ đó, vì việc trước mắt là gửi món. */
  const tom = computed(() => tomDon(G.don));
  const barDon = computed(() => cheDo.value === 'goi' && G.don.length > 0 && !G.gio.length && !coBang());

  async function kiemLink() {
    if (!G.link) { G.daKiem = true; return null; }
    let m = null;
    try { m = await doc('vagabond.goi_mon_ban.mo_ban', {diem: G.link.diem, ban: G.link.ban, k: G.link.k}); } catch (e) { m = null; }
    G.ban = m && m.ok ? m : {ok: 0};
    G.daKiem = true;
    if (G.ban.ok) {
      S.quayChon = G.ban.diem; S.nhomQuay = ''; S.tangQuay = ''; S.timQuay = '';
      G.don = docDonLuu().map(d => ({ma: d.ma, token: d.token, tt: null}));
      if (G.don.length) void hoiTrangThai();
    }
    return G.ban;
  }

  /* Món còn thêm được bao nhiêu: bánh theo số "còn", đồ uống theo trần dòng. Mỗi loại (đá, nóng, size)
     là một mã nên đếm riêng; không nói loại nào thì lấy loại còn thêm được nhiều nhất. */
  function conThem(m, bt) {
    const tran = m.loai === 'nuoc' ? SL_TOI_DA : Math.min(SL_TOI_DA, Number(m.con) || 0);
    const ma = bt ? [bt.ma] : (m.bienThe || []).length ? m.bienThe.map(b => b.ma) : [m.ma];
    return Math.max(...ma.map(x => tran - daCo(G.gio, x)));
  }
  /* Dòng món đã có trong giỏ (size nào cũng tính): nút + tô đặc. */
  const daChon = m => G.gio.some(x => (m.bienThe || [{ma: m.ma}]).some(b => b.ma === x.ma));
  /* Đồ uống pha (không phải chai, lon) được kèm topping của quầy; v640: chỉ
     các topping menu của điểm khai cho món đó (mã trong "tp", theo size đang chọn). */
  const toppingCho = (m, bt) => {
    if (m.loai !== 'nuoc' || m.khong_pha) return [];
    const cho = (bt && Array.isArray(bt.tp)) ? bt.tp : m.tp;
    return Array.isArray(cho) ? toppingQuay().filter(x => cho.includes(x.ma)) : toppingQuay();
  };
  /* Nhóm tuỳ chọn của đúng size đang chọn: quản lý có thể tắt riêng cho size L mà
     giữ cho size M (Codex PR #543). Món không gộp size dùng tc của chính món. */
  /* Ly nóng không hỏi mức đá; đơn giao thì ly nào cũng mang đi nên không hỏi Mang đi. */
  const tcCho = (m, bt) => ((bt && Array.isArray(bt.tc)) ? bt.tc : (m.tc || []))
    .filter(n => !(n.nhom === 'Đá' && nhietCua((bt && bt.ten) || m.ten) === 'nong') && !(n.gc && n.nhom === 'Mang đi' && cheDo.value === 'giao'));
  /* Mức mặc định của một nhóm tuỳ chọn ("Bình thường"): sáng sẵn, không ghi lên bill. */
  const macDinh = (m, nhom, bt) => ((tcCho(m, bt).find(n => n.nhom === nhom) || {}).mac_dinh || '');
  const coBangChon = m => m.loai === 'nuoc' && ((m.bienThe || []).length > 1 || (m.tc || []).length > 0 || toppingCho(m).length > 0);
  function baoHetCon(m) {
    toast(m.loai === 'nuoc' ? t('goi_ban_qua_nhieu', 'Mỗi lần gọi tối đa 20 ly một món.')
      : (m.loai === 'combo' ? t('goi_ban_combo_het', 'Combo này hiện gọi được tối đa {so} bộ.', {so: Number(m.con) || 0})
        : t('goi_ban_het_con', 'Món này trên tủ chỉ còn {so}.', {so: Number(m.con) || 0})));
  }
  /* Bấm "+" trên dòng: đồ uống có size, đá đường hay topping thì mở bảng chọn, còn lại thêm luôn. */
  function bamThem(m) {
    if (!coGio()) return false;
    if (cheDo.value === 'giao') {
      /* Giỏ WEBORDER thuộc MỘT quầy: đổi quầy thì giỏ cũ bỏ (quầy khác giao món khác). */
      const q = quayCua(); const ma = q ? q.ma : '';
      if (G.web.diem && G.web.diem !== ma && G.gio.length) { G.gio.splice(0); G.web.gia = null; }
      G.web.diem = ma;
    }
    if (conThem(m) <= 0) {
      baoHetCon(m);
      return false;
    }
    if (coBangChon(m)) { moBangChon(m); return 'chon'; }
    them(m, {});
    return true;
  }
  /* Số món này (mọi loại đá, nóng, size) đang nằm trong giỏ. */
  const slCua = m => G.gio.reduce((a, x) => a + ((m.bienThe || [{ma: m.ma}]).some(b => b.ma === x.ma) ? x.sl : 0), 0);
  /* Nút trừ trên ô món: bớt ở dòng vừa thêm sau cùng của món đó. */
  function bot(m) {
    for (let i = G.gio.length - 1; i >= 0; i--) if ((m.bienThe || [{ma: m.ma}]).some(b => b.ma === G.gio[i].ma)) { doiSl(i, -1); return true; }
    return false;
  }
  /* Chạm ảnh: xem ảnh lớn, mô tả rồi chọn. Quầy đóng hay món hết thì vẫn xem được. */
  function xemMon(m) { moBangChon(m); }
  function moBangChon(m, btSan) {
    /* Đang tìm "latte nóng" thì mở ra ở đúng loại khớp chữ tìm; không thì loại đầu. */
    const loai = m.bienThe || [];
    const bt = btSan || loai.find(b => khopTim(b.ten, m.mo_ta, S.timQuay)) || loai[0] || {ma: m.ma, size: '', gia: Number(m.gia) || 0, ten: m.ten};
    const tc = {}, nhomTc = tcCho(m, bt);
    nhomTc.forEach(n => { if (n.mac_dinh) tc[n.nhom] = n.mac_dinh; });
    G.chon = {m, bt, tc, nhomTc, tp: {}, sl: 1, topping: toppingCho(m, bt)};
  }
  function chonBienThe(bt) {
    if (!G.chon) return;
    G.chon.bt = bt;
    doiSlChon(0);
    /* Nhóm tuỳ chọn theo size mới: giữ mức đã chọn nếu size mới còn mức đó, nhóm
       mới thì sáng mặc định, nhóm size mới không có thì bỏ hẳn. */
    const nhomTc = tcCho(G.chon.m, bt), tc = {};
    nhomTc.forEach(n => {
      const cu = G.chon.tc[n.nhom];
      if (cu && n.lua_chon.includes(cu)) tc[n.nhom] = cu;
      else if (n.mac_dinh) tc[n.nhom] = n.mac_dinh;
    });
    G.chon.nhomTc = nhomTc;
    G.chon.tc = tc;
    G.chon.topping = toppingCho(G.chon.m, bt);
    Object.keys(G.chon.tp).forEach(ma => { if (!G.chon.topping.some(x => x.ma === ma)) delete G.chon.tp[ma]; });
  }
  /* Mỗi nhóm chọn MỘT mức; bấm lại mức đang chọn thì về mặc định. */
  function chonTc(nhom, lc) {
    if (!G.chon) return;
    const md = macDinh(G.chon.m, nhom, G.chon.bt);
    G.chon.tc[nhom] = G.chon.tc[nhom] === lc ? md : lc;
  }
  /* Ghi chú của cả lượt gọi tại bàn: những câu khách và quầy hay ghi nhất (đếm trên bill 90
     ngày), khách bấm chọn thay vì gõ (anh Việt 31/12/2026). Ghi chú của riêng một ly nằm trong
     bảng chọn món, do máy chủ trả (bien_tap_menu.ghi_chu_pha). Việc khác thì gọi nhân viên. */
  const ghiChuBan = () => [t('o2o_gc_mang_di', 'Mang đi cả đơn'), t('o2o_gc_cung_luc', 'Mang ra cùng lúc'), t('o2o_gc_nuoc_truoc', 'Đồ uống ra trước'),
    t('o2o_gc_goi_rieng', 'Gói riêng từng món'), t('o2o_gc_nuoc_loc', 'Xin nước lọc'), t('o2o_gc_ly_da', 'Xin thêm ly đá')];
  const GHI_CHU_TRAI = [1, 2];
  /* Ghi chú của cả lượt gọi: bấm chọn, bấm lại thì bỏ; hai ý trái nhau thì ý sau thay ý trước. */
  function chonGhiChu(chu) {
    if (G.ghiChu.includes(chu)) { G.ghiChu = G.ghiChu.filter(x => x !== chu); return; }
    const [a, b] = GHI_CHU_TRAI.map(i => ghiChuBan()[i]);
    G.ghiChu = G.ghiChu.filter(x => !(chu === a && x === b) && !(chu === b && x === a)).concat(chu);
  }
  function chonTp(ma) {
    if (!G.chon) return;
    if (G.chon.tp[ma]) { delete G.chon.tp[ma]; return; }
    if (Object.keys(G.chon.tp).length >= TOPPING_TOI_DA) { toast(t('goi_ban_tp_toi_da', 'Mỗi ly tối đa 5 topping.')); return; }
    G.chon.tp[ma] = 1;
  }
  const nhanNhiet = n => (n === 'nong' ? t('o2o_nong', 'Nóng') : (n === 'da' ? t('o2o_da', 'Đá') : ''));
  const nhanBienThe = b => [nhanNhiet(b.nhiet), b.size ? 'Size ' + b.size : ''].filter(Boolean).join(' · ') || b.size || b.ten;
  function doiSlChon(d) { if (G.chon) G.chon.sl = Math.max(1, Math.min(SL_TOI_DA, Math.max(1, conThem(G.chon.m, G.chon.bt)), G.chon.sl + d)); }
  /* Đơn giá đang chọn trong bảng (size + topping) và tổng theo số lượng. */
  const giaChon = computed(() => {
    if (!G.chon) return 0;
    const tp = G.chon.topping.filter(x => G.chon.tp[x.ma]);
    return (Number(G.chon.bt.gia) || 0) + tp.reduce((a, x) => a + (Number(x.gia) || 0), 0);
  });
  const tongChon = computed(() => (G.chon ? giaChon.value * G.chon.sl : 0));
  function xongChon() {
    if (!G.chon) return;
    const c = G.chon;
    if (!coGio()) { G.chon = null; return; }
    if (conThem(c.m, c.bt) <= 0) { baoHetCon(c.m); return; }
    const tp = c.topping.filter(x => c.tp[x.ma]);
    them(c.m, c.tc, {bt: c.bt, tp, sl: c.sl});
    if (c.goiY && !G.gy.da.includes(c.goiY)) G.gy.da.push(c.goiY);
    G.chon = null;
  }
  function them(m, tc, o = {}) {
    const bt = o.bt || (m.bienThe || [])[0] || {ma: m.ma, size: '', gia: Number(m.gia) || 0, ten: m.ten};
    /* Chỉ mang mức của nhóm mà ĐÚNG size này có (Codex PR #543). */
    const nhomTc = tcCho(m, bt), sach = {};
    nhomTc.forEach(n => {
      if (tc && tc[n.nhom] && n.lua_chon.includes(tc[n.nhom]) && tc[n.nhom] !== (n.mac_dinh || '')) sach[n.nhom] = tc[n.nhom];
    });
    const chuaCo = toppingCho(m, bt);
    const tp = (o.tp || []).filter(x => chuaCo.some(y => y.ma === x.ma)).map(x => ({ma: x.ma, ten: x.ten, gia: Number(x.gia) || 0}));
    const sl = Math.max(1, Math.min(SL_TOI_DA, Number(o.sl) || 1));
    const k = khoaDong(bt.ma, sach, tp);
    const cu = G.gio.find(x => x.khoa === k);
    const tenHien = m.ten + (bt.nhiet ? ', ' + nhanNhiet(bt.nhiet) : '') + (bt.size ? ' (' + bt.size + ')' : '');
    if (cu) cu.sl = Math.min(SL_TOI_DA, cu.sl + sl);
    else G.gio.push({khoa: k, ma: bt.ma, ten: tenHien, gia: Number(bt.gia) || 0, sl, tc: sach, tp, nhom: nhomTc, loai: m.loai, con: m.con,
      anh: bt.anh || m.anh || '', thanhPhan: m.loai === 'combo' ? (m.thanh_phan || []) : null});
    if (!G.nonce) G.nonce = T.taoNonce(ngauNhien);
    G.loi = '';
    toast(t('goi_ban_da_them', 'Đã thêm {ten}', {ten: tenHien}), true);
  }
  function doiSl(i, d) {
    const x = G.gio[i]; if (!x) return;
    if (d > 0) {
      const m = {ma: x.ma, loai: x.loai, con: x.con};
      if (conThem(m) <= 0) return;
    }
    x.sl += d;
    if (x.sl <= 0) G.gio.splice(i, 1);
    if (!G.gio.length) G.moGio = false;
  }

  /* Mã giới thiệu: số điện thoại nhân viên. Rời ô thì hỏi tên nhân viên qua
     cửa vagabond.gioi_thieu.kiem; lỗi hay cửa chưa có thì im lặng, không bao
     giờ chặn gọi món. Cùng luật ô Mã giới thiệu của bước đặt bánh. */
  const soGt = () => { const so = String(G.gt || '').replace(/\D/g, ''); return so.length >= 8 && so.length <= 12 ? so : ''; };
  let luotGt = 0;
  async function kiemGt() {
    const so = soGt(), luot = ++luotGt;
    G.gtHien = '';
    if (!so) return;
    let m = null;
    try { m = await ghi('vagabond.gioi_thieu.kiem', {sdt: so}, {choXemThu: true}); } catch (e) { return; }
    if (luot !== luotGt || so !== soGt() || !m || typeof m !== 'object') return;
    const ten = String(m.ten || '').trim();
    G.gtHien = ten ? t('goi_ban_gt_co', 'Nhân viên giới thiệu: {ten}', {ten}) : '';
  }

  async function goiMon() {
    if (G.dangGui || cheDo.value !== 'goi' || !G.gio.length) return null;
    if (!G.nonce) G.nonce = T.taoNonce(ngauNhien);
    G.dangGui = true; G.loi = '';
    const than = {diem: G.ban.diem, ban: G.ban.ban, k: G.link.k, nonce: G.nonce,
      mon: JSON.stringify(G.gio.map(x => Object.assign({ma: x.ma, sl: x.sl, tc: x.tc}, (x.tp || []).length ? {tp: x.tp.map(y => y.ma)} : {}))),
      ghi_chu: G.ghiChu.join(', ').slice(0, 300), ten: String(G.ten || '').trim().slice(0, 40), sdt_gioi_thieu: soGt()};
    let m = null;
    try { m = await ghi('vagabond.goi_mon_ban.goi', than); } catch (e) { m = null; }
    G.dangGui = false;
    if (!m || !m.ok) {
      G.loi = (m && m.cau) || t('goi_ban_loi', 'Chưa gửi được. Quý khách thử lại hoặc nhắn nhân viên gần nhất.');
      if (m && m.tai_lai && moiTruong.napQuay) void moiTruong.napQuay();
      return m;
    }
    /* Chép dòng vừa gọi để màn Đơn của bàn có ngay, trước lượt hỏi trạng thái
       đầu tiên; lượt hỏi thay bằng số máy chủ. */
    const tam = G.gio.map(x => ({ten: x.ten, sl: x.sl, tc: (x.thanhPhan ? [moTaCombo(x.thanhPhan)] : [chuTuyChon(x.tc, x.nhom)]).filter(Boolean)
      .concat((x.tp || []).map(y => '+ ' + y.ten)),
      gia: giaDong(x), tien: giaDong(x) * x.sl}));
    if (!G.don.some(d => d.ma === m.ma)) G.don.push({ma: m.ma, token: m.token, tt: {trang_thai: 'Chờ nhận', mon: tam, ban: G.ban.ban, tam_tinh: tong.value, luc: ''}});
    luuDon();
    G.gio.splice(0); G.ghiChu = []; G.nonce = ''; G.moGio = false;
    hen(() => hoiTrangThai(true), 1500);
    return m;
  }

  let henTt = null;
  /* Số thứ tự lần hỏi (Codex PR #545 vòng 7): tomDon chọn số phiếu mới nhất. */
  let soHoi = 0;
  /* tatCa: hỏi lại cả lượt đã xong (đã nhận), để biết bill của nó đã tính
     tiền chưa. Nhịp tự động chỉ hỏi lượt còn chờ (trần 120 lần hỏi mỗi 10
     phút của máy chủ); hỏi tất cả lúc vừa gọi thêm, mở Đơn của bàn, Thanh toán. */
  /* v643 (còn tồn v642): mỗi hoá đơn còn mở của bàn chọn MỘT lượt đại diện
     (lượt đứng sau cùng trỏ phiếu đó) để nhịp tự động hỏi lại tổng hoá đơn,
     không thì thanh đơn đứng yên ở số cũ khi máy khác gọi thêm hay quầy thêm
     món mà máy này không còn lượt chờ. */
  function luotDaiDien() {
    const m = new Map();
    for (const d of G.don) {
      const b = d.tt && d.tt.trang_thai === 'Đã nhận' && !d.tt.da_tra && d.tt.bill;
      if (b && b.khoa) m.set(String(b.khoa), d.ma);
    }
    return new Set(m.values());
  }
  async function hoiTrangThai(tatCa = false) {
    huyHen(henTt); henTt = null;
    const daiDien = luotDaiDien();
    for (const d of G.don.slice()) {
      if (!tatCa && d.tt && ['Đã nhận', 'Từ chối', 'Hết hạn'].includes(d.tt.trang_thai) && d.xong && !daiDien.has(d.ma)) continue;
      let m = null;
      try { m = await doc('vagabond.goi_mon_ban.trang_thai', {ma: d.ma, token: d.token}); } catch (e) { m = null; }
      if (m && m.ok) { m.hoi = ++soHoi; d.tt = m; d.xong = m.trang_thai !== 'Chờ nhận'; }
    }
    boLuotDaTra();
    /* v677: số đã đăng nhập đang chờ quầy nhận món; quầy vừa nhận (bàn có hoá
       đơn) thì hỏi lại để tự gắn số vào hoá đơn. */
    if (G.tv.trang_thai === 'cho' && !G.ud.mo && G.don.some(d => d.tt && d.tt.trang_thai === 'Đã nhận')
      && Date.now() - G.tv.hoi > 60000) { G.tv.hoi = Date.now(); void napUd(); }
    if (G.don.some(d => !d.tt || d.tt.trang_thai === 'Chờ nhận')) henTt = hen(() => hoiTrangThai(), NHIP_TRANG_THAI);
    else if (luotDaiDien().size) henTt = hen(() => hoiTrangThai(), NHIP_HOA_DON);
  }
  /* Codex PR #545 vòng 1: khách trả bill xong rồi gọi tiếp mà không tải lại
     trang thì lượt của bill cũ không được cộng vào bill mới. Máy chủ báo
     da_tra khi phiếu tạm tính của lượt đã chốt; bỏ các lượt tới lượt đã trả
     cuối cùng (kể cả lượt bị từ chối, hết hạn đứng trước nó), lưu lại. */
  function boLuotDaTra() {
    const cuoi = G.don.map(d => !!(d.tt && d.tt.da_tra)).lastIndexOf(true);
    if (cuoi < 0) return;
    /* Lượt đứng trước lượt đã trả cuối cùng: giữ lượt còn sống (chờ nhận, đã
       nhận mà bill chưa chốt), bỏ lượt đã trả và lượt từ chối, hết hạn cũ. */
    const giu = G.don.filter((d, i) => i > cuoi || (!(d.tt && d.tt.da_tra) && !TT_KHONG_TINH.includes((d.tt && d.tt.trang_thai) || 'Chờ nhận')));
    G.don.splice(0, G.don.length, ...giu);
    luuDon();
  }
  /* Câu trạng thái một đơn cho khách. THUẦN theo đơn. */
  function cauDon(d) {
    const tt = (d.tt && d.tt.trang_thai) || 'Chờ nhận';
    if (tt === 'Đã nhận') return t('goi_ban_tt_nhan', 'Đã nhận lúc {gio}, đang pha chế', {gio: (d.tt && d.tt.nhan_luc) || ''});
    if (tt === 'Từ chối') return t('goi_ban_tt_tu_choi', 'Quầy từ chối: {ly_do}', {ly_do: (d.tt && d.tt.ly_do) || ''});
    if (tt === 'Hết hạn') return t('goi_ban_tt_het_han', 'Quầy đang bận, quý khách nhắn nhân viên gần nhất');
    return t('goi_ban_tt_cho', 'Chờ quầy nhận');
  }

  /* ---------------- đơn của bàn và thanh toán (v642) ---------------- */
  function moDon() { if (cheDo.value !== 'goi' || !G.don.length) return false; G.moDon = true; void hoiTrangThai(true); void napUd(); return true; }
  function dongDon() { G.moDon = false; }
  /* Theo BÀN, không theo máy: máy chưa gọi món nào vẫn xem và trả được hoá đơn của bàn. */
  function moTra(o) {
    if (cheDo.value !== 'goi') return false;
    const c = G.tra, tuDon = G.moDon;  /* Đơn của bàn vừa đọc ưu đãi rồi */
    G.moDon = false; G.moGio = false; G.chuong.mo = false;
    c.mo = true; c.loi = ''; c.xong = null; c.cach = 'ck'; c.khac = false; c.xemMon = false;
    if (o && o.hoaDon) c.vat.mo = true;
    /* Mở lại bảng là đọc lại số tiền: bàn có thể vừa gọi thêm món. */
    c.ck.lan++; c.ck.info = null; c.ck.loi = ''; c.ck.tt = ''; c.ck.chep = ''; c.ck.dang = false;
    void hoiTrangThai(true);
    void napCk();
    /* Điểm và voucher dùng được thì bày ngay trước nút trả (anh Việt 01/01/2027). */
    if (!tuDon && !(o && o.giuUd)) void napUd();
    return true;
  }
  /* Mở, đóng phần tiền mặt và thẻ. Đóng thì về lại chuyển khoản. */
  function traKhac(mo) { G.tra.khac = !!mo; chonCach(mo ? 'ban' : 'ck'); }
  function dongTra() { G.tra.mo = false; huyHen(henCk); henCk = null; }
  function chonCach(ma) {
    G.tra.cach = ma; G.tra.loi = '';
    if (ma !== 'ck') { huyHen(henCk); henCk = null; } else henHoiCk();
  }

  /* ---------------- chuyển khoản ngay tại bàn (v678) ---------------- */
  let henCk = null;
  async function napCk(hoaDon) {
    const c = G.tra, k = c.ck;
    if (cheDo.value !== 'goi') return null;
    /* Sổ mẫu lỗi loại 8: mỗi lần bấm một lượt; trả lời của lượt cũ đến muộn bị bỏ. */
    const lan = ++k.lan;
    k.dang = true; k.loi = '';
    let m = null;
    try { m = await ghi('vagabond.ck_ban.thong_tin', Object.assign(thamBan(), hoaDon || {})); } catch (e) { m = null; }
    if (lan !== k.lan) return null;
    k.dang = false;
    if (!m || !m.ok) {
      k.info = null;
      k.loi = (m && m.cau) || t('goi_ban_ck_loi', 'Chưa lấy được thông tin chuyển khoản. Quý khách thử lại hoặc chọn cách khác.');
      return m;
    }
    k.info = m; k.tt = 'cho'; k.chep = '';
    hdTheoBill(m.ma);
    henHoiCk();
    return m;
  }
  /* Lưu hoá đơn công ty lên bill. Máy chủ kiểm lại mã số thuế, tên, địa chỉ, email. */
  async function luuHd() {
    const v = G.tra.vat;
    if (v.luu === 'dang') return null;
    const hd = chuanHoaDon(v.mst), mail = chuanHoaDon(v.mail);
    v.loi = !hd.ok ? hd.cau : (!mail.ok || (mail.gt && !mail.gt.includes('@')) ? t('goi_ban_hd_mail_sai', 'Email chưa đúng dạng, ví dụ ketoan@congty.vn.')
      : (!hd.gt && !mail.gt ? t('goi_ban_hd_trong', 'Quý khách vui lòng nhập mã số thuế hoặc email nhận hoá đơn.') : ''));
    if (v.loi) return null;
    v.luu = 'dang';
    const xoa = [!hd.gt && v.da.cty ? 'cty' : '', !mail.gt && v.da.mail ? 'mail' : ''].filter(Boolean).join(',');
    /* Nhớ trước khi gửi: mất mạng lúc nhận trả lời thì bill vẫn có thể đã ghi. */
    const nho = () => { v.da.cty = v.da.cty || !!hd.gt; v.da.mail = v.da.mail || !!mail.gt; };
    nho();
    /* Khách sửa ô trong lúc đang gửi: thứ vừa sửa chưa lên bill, không được báo đã ghi. Tên máy tự tra về thì không tính là sửa. */
    const chup = () => JSON.stringify([v.mst, v.mail].concat(v.tay ? [v.cty, v.dcCty] : ['', '']).map(x => String(x || '').trim()));
    const daGui = chup();
    const m = await napCk(Object.assign({hd: hd.gt, mail: mail.gt, ten: String(v.cty || '').trim(), dia_chi: String(v.dcCty || '').trim()}, xoa ? {xoa} : {}));
    const ok = !!(m && m.ok && Number(m.hd_luu));
    v.luu = ok && chup() === daGui ? 'xong' : '';
    if (m && m.ok) { v.bill = m.ma; nho(); }
    if (ok) v.da = {cty: !!hd.gt, mail: !!mail.gt};
    if (ok && !v.luu) v.loi = t('goi_ban_hd_vua_doi', 'Thông tin vừa được sửa. Quý khách vui lòng bấm Lưu thông tin hoá đơn một lần nữa.');
    else if (!v.luu) v.loi = (m && (m.hd_cau || m.cau)) || t('goi_ban_hd_loi', 'Chưa lưu được thông tin hoá đơn. Quý khách thử lại.');
    return m;
  }
  /* Bàn sang hoá đơn khác (trả xong rồi gọi thêm): lời "đã ghi" của bill cũ không còn đúng. Giữ chữ khách đã gõ, bấm Lưu một lần. */
  function hdTheoBill(ma) {
    const v = G.tra.vat;
    if (!v.bill || v.bill === ma) return;
    v.bill = ''; v.da = {cty: false, mail: false};
    if (v.luu === 'xong') { v.luu = ''; v.loi = t('goi_ban_hd_bill_moi', 'Đây là hoá đơn mới của bàn. Quý khách vui lòng bấm Lưu thông tin hoá đơn một lần nữa.'); }
  }
  /* Bỏ chọn Xuất hoá đơn cho công ty: thứ khách đã ghi lên bill cũng phải bỏ theo. */
  async function doiVat() {
    const v = G.tra.vat;
    if (v.luu === 'dang') return null;
    v.mo = !v.mo; v.loi = '';
    const xoa = [v.da.cty ? 'cty' : '', v.da.mail ? 'mail' : ''].filter(Boolean).join(',');
    if (v.mo || !xoa) return null;
    v.luu = 'dang';
    const m = await napCk({xoa});
    v.luu = '';
    if (m && m.ok && Number(m.hd_luu)) { v.da = {cty: false, mail: false}; v.bill = ''; return m; }
    v.mo = true;
    v.loi = (m && (m.hd_cau || m.cau)) || t('goi_ban_hd_loi', 'Chưa lưu được thông tin hoá đơn. Quý khách thử lại.');
    return m;
  }
  /* Đang gửi thì giữ nguyên trạng thái đang gửi, để không có hai lượt lưu chồng nhau. */
  function suaHd() { if (G.tra.vat.luu !== 'dang') G.tra.vat.luu = ''; G.tra.vat.loi = ''; }
  function henHoiCk() {
    huyHen(henCk); henCk = null;
    const c = G.tra;
    if (c.mo && c.cach === 'ck' && c.ck.info && c.ck.tt === 'cho') henCk = hen(() => hoiCk(), NHIP_CK);
  }
  async function hoiCk() {
    const k = G.tra.ck;
    huyHen(henCk); henCk = null;
    if (!k.info) return null;
    const lan = k.lan, ma = k.info.ma;
    let m = null;
    try { m = await doc('vagabond.ck_ban.trang_thai', Object.assign(thamBan(), {ma})); } catch (e) { m = null; }
    if (lan !== k.lan || !k.info) return null;
    if (m && m.ok && m.tt) {
      k.tt = m.tt;
      /* Bàn gọi thêm món sau khi lấy mã: số tiền đổi thì lấy mã mới. */
      if (m.tt === 'cho' && m.tien != null && Number(m.tien) !== Number(k.info.tien)) { k.info = null; return napCk(); }
      if (m.tt !== 'cho') void hoiTrangThai(true);
    }
    henHoiCk();
    return m;
  }
  function chepCk(loai) {
    const k = G.tra.ck;
    if (!k.info) return false;
    const gt = loai === 'stk' ? k.info.stk : k.info.noi_dung;
    try {
      if (moiTruong.chep) void Promise.resolve(moiTruong.chep(String(gt || ''))).catch(() => {});
    } catch (e) { /* trình duyệt chặn chép: khách vẫn đọc được trên màn */ }
    k.chep = loai;
    toast(loai === 'stk' ? t('goi_ban_ck_da_chep_stk', 'Đã chép số tài khoản') : t('goi_ban_ck_da_chep_nd', 'Đã chép nội dung chuyển khoản'));
    return true;
  }
  /* Dòng Wifi: một lần bấm là chép mật khẩu, mở phần chỉ cách vào và (Android) mở luôn trang Wifi của máy.
     Chỉ báo Đã chép khi máy chép được thật; không được thì chỉ khách giữ vào mật khẩu để chép. */
  const mayWifi = mayVaoWifi(moiTruong.ua ? moiTruong.ua() : (typeof navigator !== 'undefined' ? navigator.userAgent : ''));
  async function chepWifi() {
    const w = G.ban && G.ban.wifi;
    if (!w || !w.mk) return false;
    let ok = false;
    try {
      const kq = moiTruong.chep ? moiTruong.chep(String(w.mk)) : null;
      if (kq) { await kq; ok = true; }
    } catch (e) { ok = false; }
    G.wifi.chep = ok ? 'xong' : 'loi';
    return ok;
  }
  async function vaoWifi() {
    if (!(G.ban && G.ban.wifi)) return false;
    G.wifi.mo = true;
    const ok = await chepWifi();
    if (mayWifi === 'android' && (ok || !G.ban.wifi.mk) && moiTruong.diToi) moiTruong.diToi(LINK_CAI_DAT_WIFI);
    return ok;
  }
  /* App không tự điền thì chép sẵn nội dung trước khi mở, để khách dán vào. */
  function moApp(a) { if (a && !Number(a.tu_dien)) chepCk('nd'); return true; }

  async function guiTra() {
    const c = G.tra;
    if (c.dangGui || cheDo.value !== 'goi') return null;
    if (c.cach === 'ck') return c.ck.info ? hoiCk() : napCk();
    if (!CACH_TRA.some(x => x.ma === c.cach)) { c.loi = t('goi_ban_tra_chon', 'Quý khách chọn cách thanh toán.'); return null; }
    const hd = c.vat.mo ? chuanHoaDon(c.vat.mst || c.vat.mail) : {ok: true, gt: ''};
    if (!hd.ok) { c.loi = hd.cau; return null; }
    const chiTiet = chiTietTra(c.cach, hd.gt);
    const nonce = nonceTheo(c, LY_DO_GOI[1] + '|' + chiTiet);
    const cach = c.cach;
    c.dangGui = true; c.loi = '';
    const than = {diem: G.ban.diem, ban: G.ban.ban, k: G.link.k, nonce, ly_do: LY_DO_GOI[1], chi_tiet: chiTiet};
    let m = null;
    try { m = await ghi('vagabond.goi_mon_ban.goi_nhan_vien', than); } catch (e) { m = null; }
    c.dangGui = false;
    if (!m || !m.ok) {
      c.loi = (m && m.cau) || t('goi_ban_loi', 'Chưa gửi được. Quý khách thử lại hoặc nhắn nhân viên gần nhất.');
      return m;
    }
    c.xong = {ma: m.ma, cach, luc: m.luc || ''};
    c.nonce = ''; c.nonceNd = '';
    return m;
  }

  /* ---------------- ưu đãi khách tự chọn (v643) ----------------
     Mở từ màn Đơn của bàn. Chưa đăng nhập thì hai bước mã Zalo của trang
     Thành viên (cùng cửa thanh_vien.gui_ma, xac_thuc, cùng phiên 30 ngày);
     đã đăng nhập thì danh sách Ví quà và chương trình dùng được, số giảm máy
     chủ tính trên hoá đơn của bàn. Chọn là máy chủ trừ NGAY vào hoá đơn tạm
     tính; trang hỏi lại hoá đơn để Cần thanh toán đổi theo. */
  const thamBan = () => ({diem: G.ban.diem, ban: G.ban.ban, k: G.link.k});
  const udHienTai = () => tom.value.uuDai;
  async function napUd() {
    const c = G.ud, lanDiem = G.diem.lan;
    c.buoc = 'dang'; c.loi = '';
    let m = null;
    try { m = await doc('vagabond.uu_dai_ban.ds', thamBan()); } catch (e) { m = null; }
    if (!m || !m.ok) { c.buoc = 'ds'; c.ds = []; c.loi = (m && m.cau) || t('goi_ban_ud_loi_tai', 'Chưa tải được ưu đãi. Quý khách thử lại.'); return m; }
    if (!Number(m.dang_nhap)) { c.buoc = c.buoc === 'ma' ? 'ma' : 'sdt'; c.sdtCo = ''; G.tv.trang_thai = ''; return m; }
    c.buoc = 'ds';
    c.ds = Array.isArray(m.ds) ? m.ds.map(x => ({...x, khoa: khoaUd(x)})) : [];
    c.hienTai = m.chon || null; c.sdtCo = m.sdt || ''; c.coHoaDon = Number(m.co_hoa_don) || 0;
    c.chon = chonSanUd(c.ds, c.hienTai);
    /* v677 (anh Việt chọn phương án A 20/11/2026): đăng nhập Zalo rồi thì hoá
       đơn bàn còn đứng tên khách chung tự gắn số này để tích điểm. */
    G.tv.trang_thai = (m.tv && m.tv.trang_thai) || '';
    /* Khách vừa bấm Dùng hay Bỏ trong lúc chờ: câu trả lời này đọc từ trước, không đè số mới. */
    if (lanDiem === G.diem.lan) { G.diem.the = m.diem || null; G.diem.loi = ''; }
    if (G.tv.trang_thai === 'trong') void ganTv();
    return m;
  }
  async function ganTv() {
    const v = G.tv;
    if (v.dangGan || cheDo.value !== 'goi') return null;
    v.dangGan = true; v.loi = '';
    let m = null;
    try { m = await ghi('vagabond.tich_diem_ban.gan', thamBan()); } catch (e) { m = null; }
    v.dangGan = false;
    if (m && m.ok) { v.trang_thai = 'gan'; G.diem.the = m.diem || null; return m; }
    if (m && m.dang_nhap === 0) { v.trang_thai = ''; G.ud.sdtCo = ''; return m; }
    if (m && m.cho) v.trang_thai = 'cho';
    else if (m && m.tv && m.tv.trang_thai) v.trang_thai = m.tv.trang_thai;
    if (v.trang_thai !== 'cho' && v.trang_thai !== 'khac') v.loi = (m && m.cau) || t('goi_ban_club_loi', 'Chưa tích điểm được. Quý khách thử lại hoặc báo nhân viên.');
    return m;
  }
  /* v1114 (anh Việt 27/12/2026): khách tự dùng điểm tích lũy trên hoá đơn của bàn.
     Một lần bấm là máy chủ trừ số tối đa hoá đơn cho phép, bấm Bỏ thì trả lại. */
  async function doiDiem() {
    const c = G.diem;
    if (c.dangGui || !c.the || cheDo.value !== 'goi') return null;
    const dangDung = Number(c.the.da_tru) > 0;
    if (!dangDung && !(Number(c.the.toi_da) > 0)) return null;
    c.dangGui = true; c.loi = ''; c.lan++;
    let m = null;
    try { m = await ghi(dangDung ? 'vagabond.tich_diem_ban.bo_diem' : 'vagabond.tich_diem_ban.dung_diem', thamBan()); } catch (e) { m = null; }
    c.lan++;
    if (m && m.diem) c.the = m.diem;
    if (m && m.ok) toast(dangDung ? t('goi_ban_diem_da_bo', 'Đã trả lại điểm vào tài khoản của quý khách.') : t('goi_ban_diem_da_dung', 'Đã trừ điểm vào hoá đơn của bàn.'));
    else c.loi = (m && m.cau) || t('goi_ban_diem_loi', 'Chưa thực hiện được. Quý khách vui lòng thử lại hoặc báo nhân viên.');
    /* Mất mạng giữa chừng: máy chủ có thể đã trừ, đọc lại trước khi cho bấm tiếp. */
    if (!m) { const loi = c.loi; await napUd(); c.loi = loi; }
    await hoiTrangThai(true);
    if (G.tra.mo) await napCk();
    c.dangGui = false;
    return m;
  }
  /* Mở từ Đơn của bàn hoặc từ Thanh toán; đóng thì về đúng chỗ vừa mở. */
  function moUd() {
    if (cheDo.value !== 'goi') return false;
    const c = G.ud;
    c.ve = G.tra.mo ? 'tra' : 'don';
    G.moDon = false; if (G.tra.mo) dongTra();
    c.mo = true; c.loi = ''; c.bao = ''; c.ma = '';
    void napUd();
    return true;
  }
  function dongUd() { G.ud.mo = false; if (G.ud.ve === 'tra') moTra({giuUd: true}); else G.moDon = true; }
  async function guiMaUd(kenh) {
    const c = G.ud;
    if (c.dangGui) return null;
    c.kenh = kenhMa(kenh === undefined ? c.kenh : kenh);
    const so = soDt(c.sdt);
    if (!so) { c.loi = t('goi_ban_ud_sdt_sai', 'Kiểm tra lại số điện thoại.'); return null; }
    c.dangGui = true; c.loi = ''; c.bao = '';
    let m = null;
    try { m = await ghi('vagabond.thanh_vien.gui_ma', {sdt: so, kenh: c.kenh}); } catch (e) { m = null; }
    c.dangGui = false;
    if (!m || !m.ok) {
      c.loi = (m && (m.ly_do === 'khong_gui_duoc' || (m.ly_do === 'chua_mo' && m.kenh)) ? cauKenhLoi(m.kenh || c.kenh, t) : cauDn(m && m.ly_do, t)) || t('goi_ban_ud_chua_gui', 'Chưa gửi được mã. Quý khách thử lại sau.');
      return m;
    }
    c.buoc = 'ma'; c.ma = '';
    /* v767: câu báo nói đúng kênh khách đã chọn. */
    c.bao = m.kenh === 'whatsapp' ? t('tv653_da_gui_wa', 'Mã đã gửi qua WhatsApp tới số {so}. Mã có hiệu lực 5 phút.', {so: m.so || ''}) : t('goi_ban_ud_da_gui', 'Đã gửi mã qua Zalo. Mã có hiệu lực 5 phút.');
    return m;
  }
  function suaSoUd() { const c = G.ud; c.buoc = 'sdt'; c.ma = ''; c.loi = ''; c.bao = ''; }
  async function xacThucUd() {
    const c = G.ud;
    if (c.dangGui) return null;
    const ma = String(c.ma || '').replace(/\D/g, '');
    if (ma.length !== 6) { c.loi = t('tv767_ma_6', 'Mã gồm 6 số trong tin nhắn vừa nhận.'); return null; }
    c.dangGui = true; c.loi = '';
    let m = null;
    try { m = await ghi('vagabond.thanh_vien.xac_thuc', {sdt: soDt(c.sdt), ma}); } catch (e) { m = null; }
    c.dangGui = false;
    if (!m || !m.ok) { c.loi = cauDn(m && m.ly_do, t) || t('goi_ban_ud_chua_xac', 'Không xác minh được. Gửi mã mới.'); return m; }
    c.ma = ''; c.bao = '';
    await napUd();
    return m;
  }
  async function dungUd() {
    const c = G.ud;
    const x = c.ds.find(y => y.khoa === c.chon);
    if (c.dangGui || !x || !Number(x.dung_duoc)) return null;
    c.dangGui = true; c.loi = '';
    let m = null;
    try { m = await ghi('vagabond.uu_dai_ban.chon', {...thamBan(), loai: x.loai, ma: x.ma}); } catch (e) { m = null; }
    c.dangGui = false;
    if (!m || !m.ok) {
      c.loi = (m && m.cau) || t('goi_ban_ud_chua_ap', 'Chưa áp được ưu đãi. Quý khách thử lại.');
      if (m && m.dang_nhap === 0) c.buoc = 'sdt';
      return m;
    }
    c.hienTai = m.chon || null;
    dongUd();
    G.diem.lan++; G.diem.the = m.diem || null; G.diem.loi = '';
    toast(Number(m.tra_diem) > 0 ? t('goi_ban_ud_da_ap_diem', 'Đã trừ ưu đãi. Phần điểm vượt mức đã trả lại tài khoản của quý khách.') : t('goi_ban_ud_da_ap', 'Đã trừ ưu đãi vào hoá đơn của bàn.'));
    await hoiTrangThai(true);
    return m;
  }
  async function boUd() {
    const c = G.ud;
    if (c.dangGui) return null;
    c.dangGui = true; c.loi = '';
    let m = null;
    try { m = await ghi('vagabond.uu_dai_ban.bo', thamBan()); } catch (e) { m = null; }
    c.dangGui = false;
    if (!m || !m.ok) { c.loi = (m && m.cau) || t('goi_ban_ud_chua_bo', 'Chưa bỏ được ưu đãi. Quý khách thử lại.'); return m; }
    c.hienTai = null; c.chon = '';
    dongUd();
    await hoiTrangThai(true);
    return m;
  }

  /* ---------------- chuông gọi nhân viên (v639) ---------------- */
  function moChuong(lyDo = '') {
    if (cheDo.value !== 'goi') return false;
    G.moDon = false; G.tra.mo = false;
    const c = G.chuong;
    c.mo = true; c.loi = ''; c.lyDo = lyDo; c.chiTiet = ''; c.xong = null;
    return true;
  }
  function dongChuong() { G.chuong.mo = false; }
  /* Nonce gắn với NỘI DUNG (lý do + chi tiết): thử lại cùng nội dung sau khi mất mạng
     thì giữ nonce để máy chủ gộp; đổi lý do thì nonce mới, máy chủ không trả nhầm
     lời cũ (Codex PR #542 vòng 1). */
  function nonceTheo(c, nd) {
    if (!c.nonce || c.nonceNd !== nd) { c.nonce = T.taoNonce(ngauNhien); c.nonceNd = nd; }
    return c.nonce;
  }
  const nonceChuong = c => nonceTheo(c, c.lyDo + '|' + String(c.chiTiet || '').trim().slice(0, 120));
  async function goiNhanVien(lyDo) {
    const c = G.chuong;
    if (c.dangGui || cheDo.value !== 'goi') return null;
    if (lyDo) c.lyDo = lyDo;
    if (!LY_DO_GOI.includes(c.lyDo)) { c.loi = t('goi_ban_chuong_chon', 'Quý khách chọn một lý do.'); return null; }
    const nonce = nonceChuong(c);
    c.dangGui = true; c.loi = '';
    const than = {diem: G.ban.diem, ban: G.ban.ban, k: G.link.k, nonce, ly_do: c.lyDo, chi_tiet: String(c.chiTiet || '').trim().slice(0, 120)};
    let m = null;
    try { m = await ghi('vagabond.goi_mon_ban.goi_nhan_vien', than); } catch (e) { m = null; }
    c.dangGui = false;
    if (!m || !m.ok) {
      c.loi = (m && m.cau) || t('goi_ban_loi', 'Chưa gửi được. Quý khách thử lại hoặc nhắn nhân viên gần nhất.');
      return m;
    }
    c.xong = {ma: m.ma, lyDo: c.lyDo, luc: m.luc || ''};
    c.nonce = ''; c.nonceNd = ''; c.chiTiet = '';
    return m;
  }

  /* ---------------- v662 WEBORDER: đặt giao từ tab Tại quầy ---------------- */
  const monGui = () => JSON.stringify(G.gio.map(x => Object.assign({ma: x.ma, sl: x.sl, tc: x.tc}, (x.tp || []).length ? {tp: x.tp.map(y => y.ma)} : {})));
  /* ---------------- v668 gợi ý mua thêm trong khung Đặt giao ---------------- */
  async function napGoiYQuay() {
    if (G.gy.cfg || G.gy.dangHoi) return;
    G.gy.dangHoi = true;
    try { const m = await doc('vagabond.goi_y_mua.cap_quay'); if (m && typeof m === 'object') G.gy.cfg = m; } catch (e) { /* không có gợi ý thì thôi */ }
    G.gy.dangHoi = false;
  }
  const goiYQuayHien = computed(() => {
    if (!coGio() || !G.gio.length || !G.gy.cfg) return {loai: '', ds: []};
    const r = goiYQuay(G.gio.map(x => ({ma: x.ma, loai: x.loai})), cheDo.value === 'giao' ? monGiaoCuaQuay(quayCua()) : monBanCuaQuay(quayCua()), G.gy.cfg);
    return {loai: r.loai, ds: monBay(r.ds, G.gio.map(x => x.ma), Number(G.gy.cfg.toi_da) || 4)
      .map(u => (u.bt && u.bt.nhiet ? {...u, ten: u.m.ten + ', ' + nhanNhiet(u.bt.nhiet), anh: u.bt.anh || u.anh} : u)).map(u => ({...u, nhe: anhNhe(u.anh)}))};
  });
  const thanhMienPhiQuay = computed(() => (cheDo.value === 'giao' && G.gy.cfg && G.gio.length
    ? thanhMienPhi(tienTinhMienPhi(), G.gy.cfg.mien_phi_tu, !G.web.tuLay, !!Number(G.gy.cfg.thanh_mien_phi)) : null));
  /* Máy chủ xét miễn phí giao trên tiền hàng SAU ưu đãi (don_quay): có báo giá thì dùng đúng số đó. */
  function tienTinhMienPhi() {
    const g = G.web.gia;
    return g && g.tien_hang !== undefined ? Math.max(0, (Number(g.tien_hang) || 0) - (Number(g.giam) || 0)) : tong.value;
  }
  function themGoiYQuay(u) {
    /* Bánh và món không có gì để chọn thì thêm NGAY một cái. Ly nước có đá, đường, topping
       thì mở bảng chọn ở đúng size của cặp đã duyệt (anh Việt 31/12/2026). */
    if (!u || !u.m || !coGio()) return false;
    if (conThem(u.m, u.bt) <= 0) { baoHetCon(u.m); return false; }
    if (u.m.loai === 'nuoc' && (tcCho(u.m, u.bt).length || toppingCho(u.m, u.bt).length)) {
      moBangChon(u.m, u.bt); G.chon.goiY = u.ma;
      return 'chon';
    }
    them(u.m, {}, {bt: u.bt, sl: 1});
    if (!G.gy.da.includes(u.ma)) G.gy.da.push(u.ma);
    return true;
  }
  const thanWeb = () => ({diem: G.web.diem || ((quayCua() || {}).ma || ''), mon: JSON.parse(monGui()), tu_lay: !!G.web.tuLay,
    goi_y: G.gy.da.filter(ma => G.gio.some(x => x.ma === ma)),
    dia_chi: String(G.web.diaChi || '').trim(), lat: G.web.lat, lng: G.web.lng, dien_thoai: String(G.web.sdt || '').replace(/\D/g, ''),
    ma_uu_dai: String(G.web.ma || '').trim().toUpperCase()});
  /* Lần hỏi giá mới nhất thắng: trả lời muộn của lần cũ không ghi đè (H8 loại 8). */
  let luotGiaWeb = 0, henGiaWeb = null;
  function xemGiaWeb(ngay = false) {
    huyHen(henGiaWeb); henGiaWeb = null;
    const lam = async () => {
      if (cheDo.value !== 'giao' || !G.gio.length) { G.web.gia = null; return; }
      const luot = ++luotGiaWeb; G.web.dangXem = true;
      let m = null;
      try { m = await ghi('vagabond.don_quay.xem_gia', {don: JSON.stringify(thanWeb())}); } catch (e) { m = null; }
      if (luot !== luotGiaWeb) return;
      G.web.dangXem = false;
      G.web.gia = (m && m.ok) ? m : null;
      G.web.loi = (m && !m.ok && m.cau) ? m.cau : '';
    };
    if (ngay) return lam();
    henGiaWeb = hen(lam, 500);
    return null;
  }
  let luotDcWeb = 0, henDcWeb = null;
  function goiYDiaChiWeb() {
    const luot = ++luotDcWeb; G.web.lat = null; G.web.lng = null; G.web.gia = null;
    huyHen(henDcWeb);
    const q = String(G.web.diaChi || '').trim();
    if (q.length < 5) { G.web.goiY = []; return; }
    henDcWeb = hen(async () => {
      let m = null;
      try { m = await doc('vagabond.dia_chi.goi_y_dia_chi', {q}); } catch (e) { m = null; }
      if (luot !== luotDcWeb) return;
      G.web.goiY = ((m || {}).suggestions || []).slice(0, 6);
    }, 450);
  }
  async function chonGoiYWeb(i) {
    const g = G.web.goiY[i]; if (!g) return;
    const luot = ++luotDcWeb;
    G.web.diaChi = g.mo_ta; G.web.goiY = [];
    let m = null;
    try { m = await doc('vagabond.dia_chi.chi_tiet_dia_chi', {place_id: g.place_id}); } catch (e) { m = null; }
    if (luot !== luotDcWeb) return;
    if (m && m.lat && m.lng) { G.web.lat = m.lat; G.web.lng = m.lng; if (m.dia_chi) G.web.diaChi = m.dia_chi; }
    void xemGiaWeb(true);
  }
  /* Tổng khách trả theo số máy chủ vừa báo: tiền món - giảm + phí giao. THUẦN theo G.web.gia. */
  const tongWeb = computed(() => {
    const g = G.web.gia; if (!g) return null;
    if (!G.web.tuLay && (g.phi === null || g.phi === undefined)) return null;
    return Math.max(0, (Number(g.tien_hang) || 0) - (Number(g.giam) || 0) + (G.web.tuLay ? 0 : (Number(g.phi) || 0)));
  });
  /* Mở giỏ, đổi món, đổi số lượng ở chế độ giao: hỏi lại tổng của máy chủ. */
  if (typeof watch === 'function') {
    watch(() => G.moGio, v => { if (!v) return; if (cheDo.value === 'giao') void xemGiaWeb(true); if (coGio()) void napGoiYQuay(); });
    watch(() => G.gio.map(x => x.khoa + ':' + x.sl).join(','), () => { if (G.moGio && cheDo.value === 'giao') xemGiaWeb(); });
  }
  let luotDat = null;
  /* v727: gõ mã số thuế thì tra tên, địa chỉ công ty (cùng hàm máy chủ với trang Đặt bánh,
     vagabond.api.tra_mst). Lượt tra cũ về muộn sau khi khách đã gõ mã khác thì bỏ. */
  const mstTra = {hen: null, luot: 0}, mstWeb = {hen: null, luot: 0};
  const traMstWeb = () => traMst(G.web, mstWeb);
  const traMstBan = () => { suaHd(); G.tra.vat.tay = false; G.tra.vat.cty = ''; G.tra.vat.dcCty = ''; return traMst(G.tra.vat, mstTra); };
  function traMst(w, o) {
    const raw = String(w.mst || '').replace(/[^0-9]/g, '');
    if (raw !== w.mst) w.mst = raw;
    huyHen(o.hen);
    const luot = ++o.luot;
    if (raw.length !== 10 && raw.length !== 12 && raw.length !== 13) {
      w.mstLoai = T.soMst(raw) ? 'do' : '';
      w.mstBao = T.soMst(raw) ? t('mst_sai_do_dai', 'Mã số thuế phải là 10 số, 12 số nếu là hộ kinh doanh, hoặc 13 số nếu là chi nhánh.') : '';
      return null;
    }
    w.mstLoai = ''; w.mstBao = t('dat_banh_6566710b9', 'Đang tra mã số thuế...');
    return new Promise(xong => {
      o.hen = hen(async () => {
        let d = null;
        try { d = await doc('vagabond.api.tra_mst', {mst: raw}); } catch (e) { d = null; }
        if (luot !== o.luot) return xong(null);
        if (d && d.ok && d.ten) {
          w.cty = d.ten; w.dcCty = d.dia_chi || '';
          /* Codex PR #1452: tên bị cổng thuế cắt, hay thiếu địa chỉ, thì máy chủ không nhận. Mở ô cho khách sửa và nói rõ thiếu gì. */
          if (d.nghi_thieu) {
            w.mstLoai = 'do'; w.tay = true; w.mstBao = t('dat_banh_d329d680f', 'Tên công ty tra về bị thiếu.') + ' ' + t('dat_banh_e929e0d93', 'Cổng thuế chỉ trả về "{gia_tri_a}". Quý khách xem giấy phép kinh doanh rồi gõ đủ tên vào ô Tên công ty.', {gia_tri_a: d.ten});
          } else if (!w.dcCty) {
            w.mstLoai = ''; w.tay = true; w.mstBao = t('goi_ban_mst_thieu_dc', 'Đã tìm thấy {ten} nhưng chưa có địa chỉ. Quý khách điền địa chỉ trên hoá đơn.', {ten: d.ten});
          } else {
            w.mstLoai = 'ok'; w.mstBao = t('dat_banh_0f9188544', 'Đã tìm thấy') + ' ' + d.ten + '.';
          }
        } else {
          w.mstLoai = ''; w.tay = true; w.mstBao = t('dat_banh_179f87055', 'Không tra được mã số thuế này. Quý khách điền tay tên và địa chỉ công ty, kế toán sẽ kiểm tra lại.');
        }
        xong(d);
      }, 600);
    });
  }
  /* Khối hoá đơn gửi máy chủ: không tích thì null (máy chủ kiểm lại bằng don_quay.doc_hoa_don). */
  const hoaDonWeb = () => (G.web.vat ? {tax_code: T.soMst(G.web.mst), name: String(G.web.cty || '').trim(),
    address: String(G.web.dcCty || '').trim(), email: String(G.web.mailCty || '').trim()} : null);

  function datWeb() {
    if (luotDat) return luotDat;
    luotDat = datWebMotLan().finally(() => { luotDat = null; });
    return luotDat;
  }
  async function datWebMotLan() {
    const w = G.web;
    if (cheDo.value !== 'giao' || !G.gio.length) return null;
    if (!String(w.ten || '').trim()) { w.loi = t('web_giao_thieu_ten', 'Quý khách điền tên.'); return null; }
    if (String(w.sdt || '').replace(/\D/g, '').length < 9) { w.loi = t('dat_banh_971b60e8f', 'Số điện thoại chưa đúng'); return null; }
    if (!w.tuLay && String(w.diaChi || '').trim().length < 8) { w.loi = t('dat_banh_147c2c4a9', 'Quý khách điền địa chỉ giao'); return null; }
    if (w.vat) {
      const thieu = T.thieuHoaDon(w.mst, w.cty, w.dcCty);
      if (thieu === 'mst') { w.loi = t('mst_sai_do_dai', 'Mã số thuế phải là 10 số, 12 số nếu là hộ kinh doanh, hoặc 13 số nếu là chi nhánh.'); return null; }
      if (thieu === 'ten') { w.loi = t('web_giao_thieu_cty', 'Quý khách điền tên công ty để xuất hoá đơn.'); return null; }
      if (thieu === 'dia_chi') { w.loi = t('web_giao_thieu_dc_cty', 'Đơn vị không có mã số thuế vui lòng điền địa chỉ trên hoá đơn.'); return null; }
    }
    if (!w.dongY) { w.loi = t('dat_banh_ea9153cee', 'Quý khách chọn ô đồng ý ngay trên nút gửi.'); return null; }
    if (!w.gia) await xemGiaWeb(true);
    if (!w.gia || tongWeb.value === null) { w.loi = w.loi || t('web_giao_chua_gia', 'Chưa báo được tổng tiền. Quý khách thử lại sau ít phút.'); return null; }
    if (!w.nonce) w.nonce = T.taoNonce(ngauNhien);
    w.dangGui = true; w.loi = '';
    const than = Object.assign(thanWeb(), {ho_ten: String(w.ten || '').trim(), ghi_chu: String(w.ghiChu || '').trim().slice(0, 300),
      thanh_toan: w.pt, nonce: w.nonce, dong_y: true, tien_hang_da_xem: Number(w.gia.tien_hang) || 0,
      giam_da_xem: Number(w.gia.giam) || 0, phi_da_xem: w.tuLay ? null : w.gia.phi, hoa_don: hoaDonWeb()});
    let m = null;
    try { m = await ghi('vagabond.don_quay.tao_don', {don: JSON.stringify(than)}); } catch (e) { m = null; }
    w.dangGui = false;
    if (!m || !m.ok) {
      if (m && m.ly_do === 'gia_doi') { w.gia = Object.assign({}, w.gia, {tien_hang: m.tien_hang, giam: m.giam, phi: m.phi}); }
      w.loi = (m && m.cau) || t('web_giao_loi', 'Chưa gửi được đơn. Quý khách thử lại sau ít phút.');
      if (m && m.tai_lai && moiTruong.napQuay) void moiTruong.napQuay();
      return m;
    }
    G.gio.splice(0); w.nonce = ''; w.gia = null; G.moGio = false;
    return m;
  }

  return {G, cheDo, nhanBan, soMon, tong, barMo, quayCua, toppingQuay, macDinh, kiemLink, conThem, daChon, coBangChon, bamThem, moBangChon, xemMon, slCua, bot, nhanNhiet, nhanBienThe, chonBienThe,
    xemGiaWeb, goiYDiaChiWeb, chonGoiYWeb, tongWeb, datWeb, traMstWeb, hoaDonWeb, goiYQuayHien, anhNhe, thanhMienPhiQuay, themGoiYQuay, napGoiYQuay,
    chonTc, chonTp, chonGhiChu, ghiChuBan, doiSlChon, giaChon, tongChon, xongChon, them, doiSl, kiemGt, goiMon, hoiTrangThai, cauDon, chuTuyChon,
    moChuong, dongChuong, goiNhanVien, tom, barDon, moDon, dongDon, moTra, dongTra, guiTra, traKhac, luuHd, suaHd, doiVat, traMstBan,
    chonCach, napCk, hoiCk, chepCk, moApp,
    vaoWifi, chepWifi, mayWifi,
    moUd, dongUd, napUd, ganTv, guiMaUd, suaSoUd, xacThucUd, dungUd, boUd, doiDiem, udHienTai};
}
