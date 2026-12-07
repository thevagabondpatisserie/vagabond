/* v731: màu bánh Candle trên trang đặt bánh (anh Việt duyệt plan 07/12/2026).

   Chạy THẬT kho trang đặt bánh (kho-banh.js) với Vue thật: khách mở bánh Candle, chọn
   màu, thêm vào giỏ, đổi màu từng chiếc, sửa size, tải lại trang, mua lại từ trang
   Thành viên. In JSON kết quả; thu_mau_banh_731.py đọc và so với số máy chủ chốt.
   Mã món màu và giá là dữ liệu GIẢ cùng dạng danh mục.
   Chạy: node vagabond/khung/kiem_thu/hanh_vi/mau_banh_731.mjs */
import {reactive, nextTick} from '../../../public/web_vue/lib/vue.esm-browser.prod.js';
import {taoKho} from '../../../public/web_vue/banh/kho-banh.js';
import {t0} from '../../../public/web_vue/kho/thuan.js';

const BANG = JSON.parse(process.argv[2] || '{}');

function moiTruong(kho = {}) {
  const nd = reactive({daTai: true, loiTai: false, nhan: {}, san_pham: {}, khoi: []});
  const luuTru = {getItem: k => kho[k] || null, setItem: (k, v) => { kho[k] = v; }, removeItem: k => { delete kho[k]; }};
  return {t: t0, tMon: (ma, tr, d) => d || '', bayGio: () => new Date('2026-12-07T10:00:00+07:00'), hen: () => 0, huyHen: () => {},
    doc: async () => ({}), ghi: async () => ({ok: true}), luuTru, suKien: () => {}, nd, kho};
}
const gui = k => ({hang: k.T.hangGui(k.S.CART, k.S.DC, () => '', k.bangMau.value).filter(h => !/^BAPK000(18|20)$/.test(h.variation_id)),
  chiec: k.T.chiecGui(k.S.CART).map(c => [c.ma, c.mau]), tien: k.T.cartTotal(k.S.CART, 0, k.bangMau.value)});
const candle = k => k.S.CAKES.find(c => c.k === 'CANDLE');
const kq = {};

/* 1. Bánh không có bảng màu: không có hàng Màu bánh, giỏ và tiền như trước. */
{
  const k = taoKho(moiTruong()); k.S.cauHinh = {mau_banh: BANG};
  const khac = k.S.CAKES.find(c => c.k !== 'CANDLE' && c.sizes.length);
  k.moBanh(khac); await nextTick();
  kq.khac = {so_mau: k.mauSheet.value.length, nut: k.tienNutThem.value, gia: k.curSize.value.p};
  k.addToCart();
  kq.khac.gui = gui(k); kq.khac.ma = k.curSize.value ? k.curSize.value.id : khac.sizes[0].id;
}

/* 2. Candle 16 cm: mặc định màu gốc; chọn Đỏ thì nút cộng phụ phí; thêm 2 chiếc. */
{
  const k = taoKho(moiTruong()); k.S.cauHinh = {mau_banh: BANG};
  k.moBanh(candle(k)); k.setSize('BAWC00140'); await nextTick();
  kq.sheet = {mau: k.mauSheet.value.map(m => [m.mau, m.gia, m.on, m.phu]), nut_goc: k.tienNutThem.value};
  k.chonMauSheet('Đỏ'); k.chonMauSheet('Màu Không Có'); await nextTick();
  kq.sheet.nut_do = k.tienNutThem.value;
  k.doiSoLuong(1); k.addToCart(); await nextTick();
  kq.hai_do = gui(k);
  /* Đổi màu chiếc thứ hai ở bước Thông tin đơn hàng; mã màu của cỡ khác bị từ chối. */
  const c2 = k.S.CART[0].chiec[1];
  k.datMau(c2.id, 'MAU18-DO'); const sauSai = c2.mau;
  k.datMau(c2.id, 'MAU16-GOC'); await nextTick();
  kq.mot_do_mot_goc = Object.assign(gui(k), {sau_ma_sai: sauSai, dong_gio: k.dsChiec.value.map(x => x.mau.filter(m => m.on).map(m => m.mau)[0])});
  /* Sửa dòng: đổi sang 18 cm, không đụng màu ở bảng: từng chiếc giữ màu theo TÊN. */
  k.suaDongGio(0); await nextTick(); k.setSize('BAWC00141'); await nextTick(); k.addToCart(); await nextTick();
  kq.doi_size = gui(k);
  /* Sửa dòng lần nữa, chọn Hồng ở bảng: mọi chiếc theo màu mới; tăng lên 3 chiếc. */
  k.suaDongGio(0); await nextTick(); k.chonMauSheet('Hồng'); k.doiSoLuong(1); k.addToCart(); await nextTick();
  kq.doi_mau_bang = gui(k);
  /* Tải lại trang: giỏ khôi phục giữ màu từng chiếc. */
  k.S.CART[0].chiec[0].mau = 'MAU18-GOC'; k.S.daPhucHoi = true; k.luuGio();
}

/* 3. Tải lại trang, bảng màu về SAU khi khôi phục giỏ. */
{
  const mt0 = moiTruong();
  const k0 = taoKho(mt0); k0.S.cauHinh = {mau_banh: BANG};
  k0.moBanh(candle(k0)); k0.setSize('BAWC00140'); k0.chonMauSheet('Đỏ'); k0.doiSoLuong(1); k0.addToCart();
  k0.S.CART[0].chiec[1].mau = 'MAU16-GOC'; k0.S.daPhucHoi = true; k0.luuGio();
  const k = taoKho(moiTruong(mt0.kho)); k.phucHoiGio(); await nextTick();
  const truoc = gui(k);
  k.S.cauHinh = {mau_banh: BANG}; await nextTick();
  kq.tai_lai = {truoc_khi_bang_ve: truoc, sau: gui(k)};
}

/* 4. Mua lại từ trang Thành viên: dòng giỏ kèm tên màu theo cỡ (mau_co). */
{
  const kho = {'vgb-gio-v1': JSON.stringify({luc: new Date('2026-12-07T09:59:00+07:00').getTime(),
    gio: [{id: 'BAWC00140', qty: 2, cm: 1, nguon: 'order', mau_co: {16: ['Đỏ', 'Màu Đã Ngừng'], 12: ['Hồng']}}]})};
  const k = taoKho(moiTruong(kho)); k.phucHoiGio(); await nextTick();
  k.S.cauHinh = {mau_banh: BANG}; await nextTick();
  kq.mua_lai = gui(k);
}

/* 4b. Codex #673: Mua lại khi bánh đã có trong giỏ. Ô trống ở đầu là chiếc cũ, giữ nguyên màu đang có. */
{
  const kho = {'vgb-gio-v1': JSON.stringify({luc: new Date('2026-12-07T09:59:00+07:00').getTime(),
    gio: [{id: 'BAWC00140', qty: 3, cm: 16, nguon: 'order', chiec: [{id: 'c1', mau: 'MAU16-HONG'}], mau_ten: ['Đỏ'],
      mau_co: {16: ['', 'Đỏ', 'Màu Đã Ngừng']}}]})};
  const k = taoKho(moiTruong(kho)); k.phucHoiGio(); await nextTick();
  k.S.cauHinh = {mau_banh: BANG}; await nextTick();
  kq.mua_lai_gop = gui(k);
}

/* 4c. Codex #673 vòng 2: giỏ đã có Candle 16 màu sẵn, khách thêm cùng bánh với màu Đỏ (gộp vào dòng đã có),
   rồi thêm hai chiếc Hồng nữa. Chiếc mới phải giữ màu vừa chọn, chiếc cũ giữ nguyên. */
{
  const k = taoKho(moiTruong()); k.S.cauHinh = {mau_banh: BANG};
  k.moBanh(candle(k)); k.setSize('BAWC00140'); await nextTick(); k.addToCart();
  k.moBanh(candle(k)); k.setSize('BAWC00140'); await nextTick(); k.chonMauSheet('Đỏ'); k.addToCart();
  k.moBanh(candle(k)); k.setSize('BAWC00140'); await nextTick(); k.chonMauSheet('Hồng'); k.doiSoLuong(1); k.addToCart();
  await nextTick();
  kq.them_trung = Object.assign(gui(k), {so_dong: k.S.CART.length, so_luong: k.S.CART[0].qty});
}

/* 5. Bảng màu rỗng (máy chủ đọc hỏng): Candle đặt như trước, không dòng màu. */
{
  const k = taoKho(moiTruong()); k.S.cauHinh = {mau_banh: {}};
  k.moBanh(candle(k)); k.setSize('BAWC00140'); await nextTick();
  kq.rong = {so_mau: k.mauSheet.value.length}; k.addToCart(); kq.rong.gui = gui(k);
}
process.stdout.write(JSON.stringify(kq));
