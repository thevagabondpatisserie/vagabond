/* Codex #639 P2 (v705): khách tải lại trang, giỏ được khôi phục TRƯỚC khi nội dung đã xuất bản về.
   Bûche Marketing ghi 15 bộ, khách đã chọn 15 dĩa, 15 nĩa: trước bản sửa, lúc khôi phục bị kẹp về trần
   mặc định 10 và không tự lên lại khi nội dung về, đơn gửi thiếu.

   Chạy THẬT kho trang đặt bánh (kho-banh.js) với Vue thật và kho nội dung phản ứng như trang:
   phucHoiGio() chạy trước, nội dung về sau. In JSON kết quả.
   Chạy: node vagabond/khung/kiem_thu/hanh_vi/dung_cu_khoi_phuc_705.mjs */
import {reactive, nextTick} from '../../../public/web_vue/lib/vue.esm-browser.prod.js';
import {taoKho} from '../../../public/web_vue/banh/kho-banh.js';
import {t0} from '../../../public/web_vue/kho/thuan.js';

function chay(soRieng, loiTai) {
  const nd = reactive({daTai: false, loiTai: false, nhan: {}, san_pham: {}, khoi: []});
  const tMon = (ma, tr, d) => { const c = nd.san_pham[ma]; return c && typeof c[tr] === 'string' && c[tr].trim() ? c[tr] : (d || ''); };
  const kho = {};
  const luuTru = {getItem: k => kho[k] || null, setItem: (k, v) => { kho[k] = v; }, removeItem: k => { delete kho[k]; }};
  const bayGio = () => new Date('2026-12-01T10:00:00+07:00');
  const buche = {k: 'Bûche thử', img: '', id: 'BU1', cm: 0, price: 1600000, qty: 1, mua: 1, loai: 'buche', adds: [], wish: ''};
  const mt = {t: t0, tMon, bayGio, hen: () => 0, huyHen: () => {}, doc: async () => ({}), ghi: async () => ({ok: true}),
    luuTru, suKien: () => {}, nd};
  return {nd, mt, buche};
}

const kq = {};
for (const [ten, soRieng, loiTai] of [['ghi_15', '15', false], ['ghi_6', '6', false], ['tai_loi', null, true], ['khong_ghi', null, false]]) {
  const {nd, mt, buche} = chay();
  const k0 = taoKho(mt);
  /* Lưu giỏ bằng đúng hàm của trang: đưa Bûche vào giỏ, chọn số, cho phép lưu. */
  k0.S.CART.push(Object.assign({}, buche)); k0.S.DC.dia = 15; k0.S.DC.nia = 15;
  k0.S.daPhucHoi = true; k0.luuGio();
  const daLuu = mt.luuTru.getItem('vgb-gio-v1');
  /* Trang mới: kho mới, nội dung CHƯA về, khôi phục giỏ trước. */
  const nd2 = reactive({daTai: false, loiTai: false, nhan: {}, san_pham: {}, khoi: []});
  const tMon2 = (ma, tr, d) => { const c = nd2.san_pham[ma]; return c && typeof c[tr] === 'string' && c[tr].trim() ? c[tr] : (d || ''); };
  const k = taoKho(Object.assign({}, mt, {nd: nd2, tMon: tMon2}));
  k.phucHoiGio();
  await nextTick();
  const truocKhiVe = [k.S.DC.dia, k.S.DC.nia];
  if (loiTai) nd2.loiTai = true;
  else { if (soRieng !== null) nd2.san_pham = {BU1: {dung_cu: soRieng}}; nd2.daTai = true; }
  await nextTick(); await nextTick();
  kq[ten] = {da_luu_15: !!daLuu && JSON.parse(daLuu).dc && JSON.parse(daLuu).dc.dia === 15, truoc_khi_ve: truocKhiVe, sau_khi_ve: [k.S.DC.dia, k.S.DC.nia], tran: k.tranDc.value,
    gui: k.T.hangGui(k.S.CART.concat(k.S.gioCho.mua), k.S.DC, ma => tMon2(ma, 'dung_cu', '')).filter(h => /^BAPK000(18|20)$/.test(h.variation_id)).map(h => h.quantity)};
}
process.stdout.write(JSON.stringify(kq));
