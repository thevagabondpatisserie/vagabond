/* Trang đặt bánh bản Vue. Giao diện giữ ĐÚNG Rocca đã duyệt: cùng CSS, cùng
   thẻ và lớp như banh.html (a20e85054). Khác bản cũ ở phần chạy bên trong:
   mọi chỗ hiện số đọc từ kho (kho-banh.js), đổi dữ liệu là màn tự đổi.

   Đường dẫn giữ như cũ để link đã gửi khách vẫn mở đúng:
     #/            bánh có sẵn hôm nay       #/dat-truoc   đặt bánh trước
     #/banh/<ten>  chi tiết một bánh         #/gio-hang    thông tin đơn
     #/in-season[/<ma>]  hàng mùa vụ         #/in-store    bánh trên tủ quầy
     #/uu-dai  #/ve-su-kien  #/tuyen-dung    ba chuyên mục (#/tiec cũ mở Vé sự kiện)
     #/tuyen-dung/<mã vị trí>                chi tiết một vị trí (v625) */
import {createApp, computed, ref, watch, nextTick} from '../lib/vue.esm-browser.prod.js';
import {ND, t, boSo, tMon, napNoiDung, laXemThu, zaloTiem, mxh, anhWeb, docMoi, apMoi} from '../kho/chu.js';
import {doc, ghi} from '../kho/api.js';
import {taoKho} from './kho-banh.js';
import {DAYS, NUMS, ADDONS, PAYS, ANH_NEN, HUONG_SIZE, DUNG_CU_DON, THIEP_EP_KIM, ANH_CO, LOGO_TT, kemCho, THIEP_MUA} from './du-lieu.js';
import {LOGO} from './anh.js';
import {DongChu, BieuTuong, AnhMon, RailCuon} from './thanh-phan.js';
import {OPhuong} from './o-phuong.js';
import {KhoiNoiDung, TieuDeMuc, KenhNoi, ChuyenMuc, dsMuc, TD, UD} from './noi-dung.js';
import {thuong} from './chu-giau.js';
import {MAU} from './mau.js';
import {ChanTrang, locChinhSach} from './chan-trang.js';
import {ThietKeRieng, TKR, moTacPham, veDanhSach, dsTacPham} from './thiet-ke-rieng.js';
import {GoiTaiBan, GoiTaiBanNoi} from './goi-tai-ban.js';
import {dungQuayHien, tenQuayHaiDong} from './kho-goi-ban.js';
import {MenuMuc, xepMuc, duongMuc} from './menu-muc.js';
import {VeSuKien, dongSheet as dongSheetVe} from './ve-su-kien.js';
import {DacBietTuan} from './dac-biet-tuan.js';
import {GoiYMua} from './goi-y-mua.js';
import {gaTuMeta} from '../kho/thuan.js';
import {laMienSach, manHienTai, diaChiMan, doiLinkCu, hrefMan, docCo, boCo, canVeMuc, MAN_HOM_NAY} from './duong-sach.js';
import {nhipDoc} from './nhip-doc.js';
import {TimMon} from './tim-mon.js';
import {theCuaMan, taoTheTrang, chiaSe} from './the-trang.js';

function luuTruAnToan() {
  try { const s = window.sessionStorage; s.getItem('x'); return s; } catch (e) { return null; }
}
function ngauNhien(n) {
  try { const a = new Uint8Array(n); (window.crypto || self.crypto).getRandomValues(a); return Array.from(a); } catch (e) { return null; }
}

export function khoiDong(goc = '#app') {
  /* Codex #489 P2: biết mình là khung xem thử của Editor NGAY từ đầu, trước khi
     kho phục hồi giỏ của phiên (cùng sessionStorage với tab Editor). Trước đây
     cờ này chỉ được đặt trong napNoiDung, chạy SAU phucHoiGio, nên khung xem
     thử hiện giỏ và thông tin khách cũ. Cùng một hàm laXemThu với napNoiDung. */
  ND.xemThu = laXemThu(window);
  const pixel = {id: ''};
  const suKien = (ten, du) => {
    try { if (pixel.id && typeof window.fbq === 'function') window.fbq('track', ten, du); } catch (e) { /* im lặng */ }
    /* v664: cùng chỗ bắn Pixel thì bắn GA4. Thẻ GA trong <head> chỉ nạp khi Cài đặt có mã
       và không ở khung xem thử, nên không có window.gtag là không gửi. */
    try { const g = ND.xemThu ? null : gaTuMeta(ten, du); if (g && typeof window.gtag === 'function') window.gtag('event', g[0], g[1]); } catch (e) { /* im lặng */ }
  };
  const kho = taoKho({t, tMon, doc, ghi, luuTru: luuTruAnToan(), suKien, ngauNhien, xemThu: () => ND.xemThu, mxh, nd: ND,
    cookie: () => document.cookie, timKiem: () => location.search,
    /* v835: dấu khách đến từ đâu (nguon_den.THE_GHI_NGUON ghi); null khi trình duyệt chặn kho lưu. */
    nguonDen: () => { try { return window.localStorage.getItem('vgb_nguon') || ''; } catch (e) { return null; } }});
  const S = kho.S;

  /* v598 (port v597): hộp Cách chọn size. Đóng bảng chi tiết hay đổi đường dẫn thì hộp đóng theo. */
  function moHuongSize() { S.huongSize = true; }
  function dongHuongSize() { S.huongSize = false; }
  watch(() => S.trang, v => { if (v !== 'banh') S.huongSize = false; });
  watch(() => S.huongSize, mo => document.body.classList.toggle('hs-mo', !!mo));
  /* Escape chỉ đóng hộp, không đóng luôn bảng chi tiết phía sau: bắt ở pha capture
     và chặn lan truyền khi hộp đang mở. */
  document.addEventListener('keydown', e => {
    if (e.key !== 'Escape' || !(S.hoiBo || S.mauCo || S.huongSize)) return;
    e.stopImmediatePropagation(); e.preventDefault();
    /* Codex #603: Escape đóng hộp trên cùng; hỏi bỏ chiếc thì Escape là Giữ lại. */
    if (S.hoiBo) kho.giuLai(); else if (S.mauCo) kho.moMauCo(''); else dongHuongSize();
  }, true);

  const app = createApp({
    template: MAU,
    components: {DongChu, BieuTuong, AnhMon, RailCuon, OPhuong, KhoiNoiDung, TieuDeMuc, KenhNoi, ChuyenMuc, ChanTrang, ThietKeRieng, GoiTaiBan, GoiTaiBanNoi, MenuMuc, VeSuKien, DacBietTuan, GoiYMua, TimMon},
    setup() {
      const tab = computed(() => S.tab);
      const gioMo = computed(() => S.trang === 'gio');
      const coTiec = computed(() => dsMuc('tiec').length > 0);
      /* v630: tab Thiết kế riêng chỉ hiện khi có tác phẩm đang nhận đặt. */
      const coTkr = computed(() => dsTacPham().length > 0);
      const tacPham = computed(() => dsTacPham());
      const coQuay = computed(() => true);
      /* v662 (anh Việt 15/11/2026): O2O là trang riêng chỉ mở bằng QR dán trên bàn.
         Link QR đúng thì vành chỉ còn Tại quầy (menu của đúng quầy đó), khách không
         lạc sang đặt bánh trước; link QR đã in vẫn dùng được, không in lại. */
      const coQr = computed(() => !!(kho.goiBan.G.ban && kho.goiBan.G.ban.ok));
      /* v722: các mục của bảng chọn mục (menu-muc.js) = các tab đang hiện, cùng điều
         kiện ẩn hiện như Vành nghiêng v658 (In season, Tại quầy, Thiết kế riêng bật tắt
         theo dữ liệu), xếp theo thứ tự anh Việt duyệt (menu-muc.js THU_TU_MUC). Tên
         mục anh Việt đổi 05/12/2026: Bánh ổ hôm nay, Đặt bánh ổ trước, Đặt bánh của
         mùa, Giao bánh tại tiệm. */
      const mucVanh = computed(() => xepMuc([
        {tab: 'season', nhan: t('mm_dat_banh_cua_mua', 'Đặt bánh của mùa'), hien: !!kho.coMua.value, lop: 'mua'},
        {tab: 'store', nhan: t('mm_giao_banh_tai_tiem', 'Giao bánh tại The Vagabond'), hien: !!(S.storeDaTai || S.storeLoi), lop: 'store'},
        {tab: 'uu_dai', nhan: t('tab_uu_dai', 'Ưu đãi'), hien: true},
        /* Tab Tiệc nâng thành Vé sự kiện (anh Việt chọn A 14/11/2026): luôn hiện, chưa có sự kiện thì mời theo dõi tiệm. */
        {tab: 'tiec', nhan: t('tab_ve_su_kien', 'Vé sự kiện'), hien: true, moi: true},
        /* v667: Đặc biệt tuần này, chỉ hiện khi có đợt đang hiện (trình biên tập, thẻ Cuối tuần). */
        {tab: 'dac_biet', nhan: t('tab_dac_biet', 'Đặc biệt tuần này'), hien: !!kho.dotDbt.value},
        {tab: 'tuyen_dung', nhan: t('tab_tuyen_dung', 'Tuyển dụng'), hien: true},
        {tab: 'today', nhan: t('mm_banh_o_hom_nay', 'Bánh ổ hôm nay'), hien: true},
        {tab: 'order', nhan: t('mm_dat_banh_o_truoc', 'Đặt bánh ổ trước'), hien: true},
        {tab: 'thiet_ke_rieng', nhan: t('tab_thiet_ke_rieng', 'Thiết kế riêng'), hien: coTkr.value},
      ].filter(m => m.hien && (!coQr.value || m.tab === 'store'))));
      /* v638: tab Tại quầy có bánh trên tủ và đồ uống; chip Tất cả, Bánh trên tủ,
         Đồ uống; mở từ QR một bàn thì chỉ còn quầy của bàn đó (kho-goi-ban.js). */
      const quayHien = computed(() => dungQuayHien(S, kho.goiBan.G, t));
      /* v639: nút chuông nổi chỉ khi đang ở tab Tại quầy ở chế độ gọi món; banner
         nhắc quét QR khi mở tab mà không có mã bàn (biểu thức && để ngoài khuôn). */
      const chuongQuay = computed(() => (kho.goiBan.cheDo.value === 'goi' && S.tab === 'store') ? kho.goiBan.moChuong : null);
      const nhacQr = computed(() => kho.goiBan.G.daKiem && !!quayHien.value);
      /* v667 (anh Việt 17/11/2026): tab Tại quầy trên trang chủ (chế độ giao) bỏ khung chú
         thích đầu tab; khung vẫn giữ cho gọi món tại bàn và ngoài giờ. */
      const gbDauHien = computed(() => !!kho.goiBan.cheDo.value && kho.goiBan.cheDo.value !== 'giao');
      const nhacQrHien = computed(() => nhacQr.value && !kho.goiBan.cheDo.value);
      const chinhSach = computed(() => locChinhSach(S.cauHinh && S.cauHinh.chinh_sach, location.pathname));
      const baoMat = computed(() => chinhSach.value.find(c => c.khoa === 'chinh_sach_bao_mat') || null);
      const ngayBan = computed(() => { void S.nhip; const b = new Date(); return DAYS[b.getDay()] + ', ' + kho.T.dmy(b); });
      const theHomNay = computed(() => kho.banhHomNay.value.map(c => kho.theBanh(c, 'today')));
      const theDatTruoc = computed(() => kho.banhDatTruoc.value.map(c => kho.theBanh(c, 'order')));
      const kichThuoc = computed(() => (S.cur ? kho.kichThuocDangBan(S.cur) : []));
      const chiTiet = computed(() => {
        const c = S.cur, sz = kho.curSize.value;
        if (!c || !sz) return null;
        const ma = sz.id, banh = t('dat_banh_3556aabb5', 'bánh');
        /* v677 (Codex và anh Việt 19/11/2026): mở bánh từ tab Đặt bánh trước thì
           không ghi "Có sẵn hôm nay" theo tủ hôm nay; ghi số của ngày nhận đang
           chọn, cùng số với thẻ và giỏ (kho.soDatTruoc). */
        const homNay = S.tab === 'today';
        const avail = homNay ? c.sizes.filter(s => S.TODAY[s.id] > 0) : [];
        const nTruoc = homNay ? null : kho.soDatTruoc(ma);
        const nh = kho.nhanNgayDangChon();
        const nhanMua = tMon(c.sizes[0].id, 'theo_mua', c.seasonal);
        const tangChu = tMon(ma, 'tang', '');
        /* v644: bánh có bộ nội dung web thì chữ riêng từng mã ở mục Nội dung bánh (Nâng cao) không đè lên. */
        const tang = !c.tuWeb && tangChu ? tangChu.split('\n').filter(x => x.trim()).map(x => [x, '']) : c.layers;
        const anhs = (c.anhs && c.anhs.length ? c.anhs : (c.img ? [c.img] : [])).slice(0, 5);
        return {c, ten: tMon(ma, 'ten', c.k), vi: kho.T.laChuViet(c.k), moTa: c.tuWeb ? c.desc : tMon(ma, 'mo_ta', c.desc), tang, anhs, diUng: c.diUng || '', baoQuan: c.baoQuan || '',
          /* v697: đồ kèm theo mỗi bánh Marketing chọn ở thẻ Bánh (theo size đang xem); chưa chọn thì bộ mặc định. */
          kem: kemCho(c.kemTheo, '', ma, ''),
          tinhTrang: avail.length ? 'co' : (nTruoc !== null ? 'dat' : (nhanMua ? 'mua' : 'truoc')), nhanMua,
          datChu: nTruoc === null ? '' : t('ct677_dat_truoc_ngay', 'Đặt trước, nhận {ngay}', {ngay: nh.ngay}) + ' · '
            + (nTruoc > 0 ? kho.T.nhanTon(nTruoc, banh, t) : t('ct677_het_ngay_nay', 'hết ngày này, quý khách chọn ngày khác')),
          tonChu: avail.length ? kho.T.nhanTon(avail.reduce((a, s) => a + S.TODAY[s.id], 0), banh, t) : ''};
      });
      const anhChon = computed({get: () => S.anhChon || 0, set: v => { S.anhChon = v; }});
      /* 28/12/2026: vuốt ngang trên ảnh lớn để đổi ảnh, chung cho bánh ổ và bánh theo mùa.
         Vuốt dọc là cuộn trang nên bỏ qua. Hết ảnh thì đứng lại, không quay vòng. */
      let vuotTu = null;
      const vuotBat = e => { const c = e.touches.length === 1 ? e.touches[0] : null; vuotTu = c ? {x: c.clientX, y: c.clientY} : null; };
      const vuotTha = (e, so) => {
        const c = e.changedTouches[0], tu = vuotTu; vuotTu = null;
        if (!tu || !c) return;
        const dx = c.clientX - tu.x, dy = c.clientY - tu.y;
        if (Math.abs(dx) < 40 || Math.abs(dx) <= Math.abs(dy)) return;
        S.anhChon = Math.max(0, Math.min(so - 1, (S.anhChon || 0) + (dx < 0 ? 1 : -1)));
      };
      const kichThuocDong = computed(() => kichThuoc.value.map(s => {
        /* v677: tab Có sẵn hôm nay theo tủ; tab khác theo số của ngày đang chọn (kho.soDatTruoc). */
        const homNay = S.tab === 'today', banh = t('dat_banh_3556aabb5', 'bánh');
        const n = homNay ? (S.TODAY[s.id] || 0) : 0;
        const so = homNay ? null : kho.soDatTruoc(s.id);
        const tr = so === null ? (homNay ? 0 : (S.TRUOC[s.id] || 0)) : so;
        const kp = tMon(s.id, 'khau_phan', s.serve);
        /* v703 (Minh Vũ 30/11/2026): kích thước từng mã Marketing ghi ở Nội dung bánh, mọi bánh đều hiện được. */
        return {s, gia: kho.T.tienVN(s.p), kt: tMon(s.id, 'kich_thuoc', ''), nhan: s.cm ? t('dat_banh_2540d6d0f', 'Ø {gia_tri_a}cm{gia_tri_b}', {gia_tri_a: s.cm, gia_tri_b: kp ? ' · ' + kp : ''})
          : t('dat_banh_8a6c6356d', '1 cỡ') + (kp ? ' · ' + kp : ''),
          em: n ? kho.T.nhanTon(n, banh, t) : (tr > 0 ? (kho.nhanRefill(s.id) || t('san_pham_dat_truoc', 'Đặt trước')) + ' · ' + kho.T.nhanTon(tr, banh, t)
            : (so !== null ? kho.chuHetNgay() : ''))};
      }));
      const tomTatLich = computed(() => { const nh = kho.nhanNgayDangChon(); return nh.ten + ', ' + nh.ngay + ' · ' + kho.slotDangChon.value.t; });
      const hangTomTat = computed(() => {
        const ra = [];
        S.CART.forEach(o => {
          const x = o.qty > 1 ? ' ' + t('dat_banh_67fba2f35', '×') + ' ' + o.qty : '';
          ra.push({k: o.id + 'b' + ra.length, nhan: kho.tenMonGio(o) + (o.cm ? ' · Ø ' + o.cm + 'cm' : '') + x, gia: kho.T.tienVN(o.price * o.qty)});
          o.adds.forEach(a => ra.push({k: a.id + 'a' + ra.length, nhan: '+ ' + a.n + x, gia: kho.T.tienVN(a.p * o.qty)}));
          /* v731: màu bánh của từng chiếc, gộp theo màu. */
          kho.T.demMauDong(o, kho.bangMau.value).forEach(m => ra.push({k: m.ma + 'm' + ra.length, nhan: '+ ' + t('mau_tt_ten', 'Màu bánh {mau}', {mau: m.mau}) + (m.sl > 1 ? ' ' + t('dat_banh_67fba2f35', '×') + ' ' + m.sl : ''), gia: kho.T.tienVN(m.gia * m.sl)}));
        });
        return ra;
      });
      /* v693: mỗi thẻ của tab In season là một nhóm bánh (gộp size). Thẻ nhiều size hoặc có
         lựa chọn (sốt, phụ kiện) thì bấm vào mới chọn; thẻ một mã như mùa cũ vẫn có nút thêm nhanh. */
      const tinhSize = (g, z) => (z.het ? t('dat_banh_053152152', 'Tạm hết') : kho.T.nhanTon(z.con, g.loai ? t('dat_banh_3556aabb5', 'bánh') : t('dat_banh_d2cd4ec77', 'phần'), t));
      const monMua = computed(() => kho.nhomMua.value.map(g => ({g, ten: tMon(g.sizes[0].ma, 'ten', g.ten), moTa: g.gop ? '' : tMon(g.sizes[0].ma, 'mo_ta', g.ruot),
        tu: g.sizes.length > 1, gia: tienTom(g.gia_tu || 0), nhanh: g.sizes.length === 1 && !g.loai && !g.het,
        chips: g.sizes.map(z => ({ma: z.ma, has: !z.het, chu: g.sizes.length > 1 && z.nhan ? (z.het ? z.nhan + ' · ' + tinhSize(g, z) : z.nhan) : tinhSize(g, z)}))})));
      const muaXem = computed(() => {
        const x = kho.muaDangXem.value; if (!x) return null;
        const {g, z} = x, ma = g.sizes[0].ma;
        const moTaCu = g.gop ? '' : tMon(ma, 'mo_ta', g.ruot);
        const tang = (g.tang || []).filter(l => String(l).trim());
        const anhs = (g.anhs && g.anhs.length ? g.anhs : [z.anh || g.anh].filter(Boolean)).slice(0, 5);
        return {g, z, sl: x.sl, ten: tMon(ma, 'ten', g.ten), anhs, anh: (g.anhs && g.anhs[0]) || z.anh || g.anh,
          ruot: g.loai ? [] : kho.T.tachRuot(moTaCu),
          moTa: g.mo_ta || '', tang, vi: g.vi_hinh || [], diUng: g.di_ung || '', baoQuan: g.bao_quan || '',
          coNoiDung: !!(g.mo_ta || tang.length || (g.vi_hinh || []).length || g.di_ung || g.bao_quan),
          tinh: z.het ? t('dat_banh_7fbd55eb5', 'Hết hàng mùa này') : (S.MUA.ten_mua || t('dat_banh_d7e8f3298', 'Hàng theo mùa')) + ' · ' + tinhSize(g, z),
          sizes: g.sizes.map(s => ({s, on: s.ma === z.ma, gia: tienTom(s.gia || 0), nhan: s.nhan || t('dat_banh_8a6c6356d', '1 cỡ'), em: tinhSize(g, s),
            kp: tMon(s.ma, 'khau_phan', ''), kt: tMon(s.ma, 'kich_thuoc', '')})),
          /* v703 (Minh Vũ 30/11/2026): bánh mùa vụ (bûche, panettone) cũng có ô size như bánh sinh nhật:
             kích thước và khẩu phần của size đang xem, Marketing ghi ở Nội dung bánh. Trống thì không hiện. */
          co: {kt: tMon(z.ma, 'kich_thuoc', ''), kp: tMon(z.ma, 'khau_phan', '')},
          kem: kemCho(g.kem_theo, g.loai, z.ma, z.nhan), luat: kho.chuLuatLoai(g.loai),
          sot: kho.duocChonSot.value ? kho.sotMua.value.map(y => ({y, ten: tMon(y.ma, 'ten', y.ten), gia: y.gia > 0 ? tienTom(y.gia) : t('mv_sot_mien_phi', 'Miễn phí'), so: x.sot[y.ma] || 0})) : [],
          /* 28/12/2026: câu miễn phí giao theo số hộp, chỉ hiện ở đúng hộp đó. */
          mpHop: S.MUA.mien_phi_hop && g.sizes.some(s => s.ma === S.MUA.mien_phi_hop.ma) ? kho.T.cauHop(S.MUA.mien_phi_hop, t) : '',
          laBuche: g.loai === 'buche'};
      });
      const tienTom = n => kho.T.tienVN(n);
      /* v980: tên trang, link chính thức, ảnh xem trước theo màn đang mở (the-trang.js). */
      const theMan = computed(() => {
        void S.nhip; const man = manHien.value, ct = chiTiet.value, mx = muaXem.value;
        const ds = TD.mo ? dsMuc('tuyen_dung').find(k => k.ma === TD.mo) : UD.mo ? dsMuc('uu_dai').find(k => k.id === UD.mo) : null;
        const tkr = /^\/thiet-ke-rieng\/./.test(man) ? dsTacPham().find(k => k.id === TKR.id) : null;
        const muc = mucVanh.value.find(m => m.tab === S.tab);
        const x = S.trang === 'banh' && ct ? {loai: 'banh', ten: ct.ten, moTa: ct.moTa, anh: ct.anhs[0], gia: tienTom(Math.min(...ct.c.sizes.map(s => s.p || 0)))}
          : S.trang === 'mua' && mx ? {loai: 'mua', ten: mx.ten, moTa: mx.moTa, anh: mx.anh, mua: S.MUA.ten_mua || '', gia: tienTom(mx.g.gia_tu || 0)}
            : TD.mo && ds ? {loai: 'tuyen_dung', ten: ds.tieu_de, moTa: ds.noi_dung, anh: ds.anh_the || ds.anh, noi: ds.noi_lam}
              : UD.mo && ds ? {loai: 'uu_dai', ten: ds.tieu_de, moTa: ds.noi_dung, anh: ds.anh}
                : tkr ? {loai: 'muc', ten: tkr.tieu_de, moTa: tkr.noi_dung, anh: tkr.anh}
                  : S.trang === 'danh_muc' && muc && !['today', 'order', 'uu_dai', 'tuyen_dung'].includes(S.tab) ? {loai: 'muc', ten: muc.nhan} : null;
        return {man, the: theCuaMan(man, x, t)};
      });
      if (!ND.xemThu) watch(theMan, x => { if (x.man) theTrang.gan(x.man, x.the); }, {flush: 'post', immediate: true});
      return {S, ND, TD, UD, tacPham, moTim, moMonTim, chiaSeBanh, kho, t, boSo, tMon, zaloTiem, LOGO, ANH_NEN, NUMS, ADDONS, DUNG_CU_DON, PAYS, HUONG_SIZE, THIEP_EP_KIM, ANH_CO, LOGO_TT, anhWeb, moHuongSize, dongHuongSize, tab, gioMo, coTiec, coTkr, coQuay, mucVanh, quayHien, tenQuayHaiDong, chuongQuay, nhacQr, gbDauHien, nhacQrHien, chinhSach, baoMat,
        ngayBan, theHomNay, theDatTruoc, chiTiet, anhChon, vuotBat, vuotTha, kichThuocDong, tomTatLich, hangTomTat, monMua, muaXem, tienTom, thuong,
        go, nav, navBack, hm: x => hrefMan(SACH, x), moBanh: c => nav('#/banh/' + kho.T.slug(c.k)), themNhanh, themVaoGio, suaDongGio, moGio, guiDon,
        moMua: g => nav('#/in-season/' + encodeURIComponent(g.khoa)), themTuMua, THIEP_MUA, tgl, gioMo2: () => nav('#/gio-hang'), mxh, chonNguoiNhan, cuonToi, dongYBo, nhapOMa, phimOMa, doiSoDt};
    }
  });

  /* ---------------- điều hướng ---------------- */
  /* v692: tên miền khách dùng đường sạch /<màn>, tên miền khác giữ #/<màn> (duong-sach.js). */
  const SACH = laMienSach(location.hostname);
  function man() { return manHienTai(SACH, location.pathname, location.hash); }
  /* v980: màn máy chủ đã in thẻ (tên trang, link chính thức) là màn của địa chỉ LÚC nạp trang. */
  const theTrang = taoTheTrang({doc: document, manGoc: SACH ? manHienTai(true, location.pathname, '') : '/', sach: SACH, origin: location.origin, pathname: location.pathname});
  const manHien = ref('');
  /* v1017 (anh Việt 24/12/2026): đang xem Bánh ổ hôm nay thì địa chỉ là /banh-co-san-hom-nay, chia sẻ ra đúng mục này. Chỉ
     đổi khi khách đã chạm vào trang: máy tìm kiếm không chạm nên vẫn đọc "/" là trang chủ. */
  let daCham = false;
  function doiHomNay() {
    if (!SACH || !daCham || ND.xemThu || S.trang !== 'danh_muc' || S.tab !== 'today' || man() !== '/') return;
    history.replaceState(history.state, '', diaChiMan(SACH, MAN_HOM_NAY, location.pathname, location.search));
    manHien.value = MAN_HOM_NAY;
  }
  function khiCham() { if (daCham) return; daCham = true; doiHomNay(); }
  ['pointerdown', 'touchstart', 'wheel', 'keydown'].forEach(k => window.addEventListener(k, khiCham, {capture: true, passive: true}));
  /* Mở thẳng link một mục: đưa tới thanh Đang xem của mục, giữ đúng chỗ khi banner, bánh nạp xong đẩy trang
     xuống; dừng ngay khi khách chạm, hoặc sau 8 giây. */
  function veThangMuc() {
    const ve = () => { const el = document.getElementById('ngayBan'); if (el && !daCham && S.trang === 'danh_muc') window.scrollTo({top: el.getBoundingClientRect().top + window.scrollY, behavior: 'instant'}); };
    nextTick(ve);
    if (typeof ResizeObserver !== 'function') return;
    const ob = new ResizeObserver(() => { if (daCham) ob.disconnect(); else ve(); });
    ob.observe(document.body); setTimeout(() => ob.disconnect(), 8000);
  }
  function nav(h, thay) {
    /* v784: cỡ gửi kèm link (?co=) chỉ áp cho lần mở link, đi màn khác thì bỏ. */
    const url = diaChiMan(SACH, h, location.pathname, boCo(location.search));
    /* BL-15 (kiểm thử Sales 11/12): trang mở thẳng từ link (form Zalo, tab mới) ghi dấu "dau" khi
       thay mục lịch sử chưa phải của trang: Quay lại không lùi ra khỏi trang (trang trắng, Zalo). */
    const dau = thay && !(history.state && history.state.vgb && !history.state.dau);
    if (thay) history.replaceState(dau ? {vgb: 1, dau: 1} : {vgb: 1}, '', url); else history.pushState({vgb: 1}, '', url);
    apDuongDan();
  }
  function navBack() {
    if (history.state && history.state.vgb && !history.state.dau) history.back();
    else nav(S.tab === 'order' ? '#/dat-truoc' : S.tab === 'dac_biet' ? '#/dac-biet-tuan-nay' : '#/', true);
  }
  /* v722: đường của từng mục lấy MỘT nguồn (menu-muc.js DUONG_MUC). Bốn màn chuyên mục
     về đầu trang ngay; các màn mua bánh cuộn êm lên đầu như dải tab cũ. */
  const VE_DAU_NGAY = ['uu_dai', 'tuyen_dung', 'tiec', 'dac_biet', 'thiet_ke_rieng'];
  function go(tab) {
    nav(duongMuc(tab));
    if (VE_DAU_NGAY.includes(tab)) window.scrollTo(0, 0); else window.scrollTo({top: 0, behavior: 'smooth'});
  }
  S.trang = 'danh_muc';
  /* v784: khai trước apDuongDan, vì lượt mở trang đầu gọi apDuongDan trước dòng khai phía dưới. */
  let coDaBao = '', coDaAp = '';
  function apDuongDan() {
    kho.nhip();
    const h = man();
    manHien.value = h; S.timMo = false;
    const mBanh = h.match(/^\/banh\/(.+)$/), mMua = h.match(/^\/in-season\/(.+)$/);
    const truocDo = S.trang;
    /* v625: trang chi tiết một vị trí tuyển dụng. */
    const mTd = h.match(/^\/tuyen-dung\/(.+)$/);
    TD.mo = mTd ? decodeURIComponent(mTd[1]) : '';
    if (mTd) { dongHet(); S.tab = 'tuyen_dung'; return; }
    /* v645: trang chi tiết một ưu đãi. */
    const mUd = h.match(/^\/uu-dai\/(.+)$/);
    UD.mo = mUd ? decodeURIComponent(mUd[1]) : '';
    if (mUd) { dongHet(); S.tab = 'uu_dai'; return; }
    /* v630: #/thiet-ke-rieng (danh sách) và #/thiet-ke-rieng/<mã tác phẩm>. */
    const mTkr = h.match(/^\/thiet-ke-rieng(?:\/(.+))?$/);
    if (mTkr) { dongHet(); S.tab = 'thiet_ke_rieng'; if (mTkr[1]) moTacPham(decodeURIComponent(mTkr[1])); else veDanhSach(); return; }
    if (h === '/uu-dai' || h === '/tuyen-dung') { dongHet(); S.tab = h.slice(1).replace('-', '_'); return; }
    /* v658: Vé sự kiện; link #/tiec cũ đã gửi khách vẫn mở đúng tab. */
    if (h === '/ve-su-kien' || h === '/tiec') { dongHet(); S.tab = 'tiec'; return; }
    if (h === '/dac-biet-tuan-nay') { dongHet(); S.tab = 'dac_biet'; return; }
    if (mBanh) {
      const c = S.CAKES.find(x => kho.T.slug(x.k) === mBanh[1]);
      /* Codex #462: bánh bếp thêm tay chỉ có sau lần nạp tồn đầu. Chưa nạp
         xong thì GIỮ đường dẫn, napTon().then(apDuongDanNeuBanh) mở lại sau. */
      if (!c) { if (S.tonDaThu) nav('#/', true); return; }
      /* Link chia sẻ mở mới: bánh không còn hôm nay vẫn cho chọn cỡ đặt trước. */
      /* v675: chỉ kết luận "không còn hôm nay" SAU khi đã nạp tồn. Trước: mở thẳng link bánh thì tồn chưa
         về, bánh có sẵn hôm nay bị thêm vào giỏ thành bánh đặt trước nhận ngày mai dù trang ghi Có sẵn hôm nay. */
      if (S.tab === 'today' && S.tonDaThu && !c.sizes.some(s => S.TODAY[s.id] > 0)) S.tab = 'order';
      if (!(S.dongDangSua >= 0 && S.cur === c)) { S.dongDangSua = -1; kho.moBanh(c); coDaAp = ''; }
      apCo(c);
      S.anhChon = 0;
      if (truocDo === 'gio') kho.roiGio();
      kho.dongMuaXem(); S.trang = 'banh';
      return;
    }
    if (mMua) {
      const cu = S.muaXem && S.muaXem.khoa, m = kho.moMua(decodeURIComponent(mMua[1]));
      if (m && m.khoa !== cu) S.anhChon = 0;
      S.cur = null; if (truocDo === 'gio') kho.roiGio();
      S.tab = 'season'; S.trang = m ? 'mua' : 'danh_muc';
      return;
    }
    if (/^\/gio-hang/.test(h)) {
      /* v761: link form hỏng hay hết hạn vẫn mở trang này để khách đọc câu báo ở đầu trang. */
      if (!S.CART.length && !S.FORM) { nav('#/', true); return; }
      S.cur = null; kho.dongMuaXem(); S.trang = 'gio';
      if (truocDo !== 'gio') { kho.moGio(); nextTick(() => { const co = document.getElementById('checkout'); if (co) co.scrollTop = 0; }); }
      return;
    }
    dongHet();
    S.tab = /^\/in-season/.test(h) ? 'season' : /^\/in-store/.test(h) ? 'store' : /^\/dat-truoc/.test(h) ? 'order' : 'today';
    doiHomNay();
  }
  function dongHet() {
    dongSheetVe();
    if (S.trang === 'gio') kho.roiGio();
    S.cur = null; S.dongDangSua = -1; kho.dongMuaXem(); S.trang = 'danh_muc';
  }
  window.addEventListener('popstate', apDuongDan);

  /* v980: bảng Tìm món. Bánh mở đúng khung chọn bánh theo mục đã tìm thấy; món của quầy thì
     mở đúng cửa hàng, cuộn tới món và viền sáng để khách bấm +. */
  function moTim() { S.timMo = true; }
  function moMonTim({tab, duong, quay, ma}) {
    if (!ma) { S.tab = tab; nav(duong); if (/^#\/(thiet-ke-rieng|dac-biet)/.test(duong)) window.scrollTo(0, 0); return; }
    if (!(kho.goiBan.G.ban && kho.goiBan.G.ban.ok)) S.quayChon = quay;
    S.nhomQuay = ''; S.tangQuay = ''; S.timQuay = '';
    nav(duong, man() === '/in-store');
    nextTick(() => {
      const el = [...document.querySelectorAll('#storeLuoi [data-ma]')].find(x => x.dataset.ma === ma); if (!el) return;
      el.scrollIntoView({block: 'center', behavior: 'instant'}); el.classList.add('tm-noi'); setTimeout(() => el.classList.remove('tm-noi'), 2600);
    });
  }
  /* Nút Chia sẻ trên ảnh bánh: đúng link của bánh đang mở. */
  async function chiaSeBanh(ten) {
    const kq = await chiaSe({title: ten + ' · The Vagabond Pâtisserie', url: theTrang.link(man())}, navigator);
    if (kq === 'chep') kho.toast(t('cs_da_chep', 'Đã chép link bánh, quý khách dán để gửi.'), true);
    else if (kq === 'loi') kho.toast(t('cs_loi', 'Máy chưa cho chép link. Quý khách chép trên thanh địa chỉ.'));
  }

  function themNhanh(c, cheDo) { if (kho.themNhanh(c, cheDo) === 'mo') nav('#/banh/' + kho.T.slug(c.k)); else nhichThanh(); }
  function themVaoGio() {
    const kq = kho.addToCart();
    /* v681: 'hoi' là đang hỏi lại khách trước khi bỏ chiếc có lời chúc (hộp #hoiBo). */
    if (kq === 'sua') nav('#/gio-hang', true);
    else if (kq === 'them') { nhichThanh(); navBack(); }
  }
  function suaDongGio(i) { const c = kho.suaDongGio(i); if (!c) return; const giu = S.dongDangSua; nav('#/banh/' + kho.T.slug(c.k)); S.dongDangSua = giu; }
  function moGio() { if (!S.CART.length) { kho.toast(t('dat_banh_28c1cf2d1', 'Giỏ chưa có bánh nào')); return; } nav('#/gio-hang'); }
  function themTuMua() { if (kho.themTuMuaXem()) { nhichThanh(); nav('#/in-season'); } }
  function tgl(k) {
    S.CO[k] = !S.CO[k];
    if ((k === 'other' || k === 'vat') && S.CO[k]) nextTick(() => { const o = document.querySelector(k === 'other' ? '#otherBlock input' : '#vatBlock input'); if (o) o.focus(); });
  }
  function nhichThanh() { S.nhich = (S.nhich || 0) + 1; }
  /* v681: Người nhận chọn MỘT (nút tròn). Chọn Người khác nhận thì mở ô và đưa con trỏ vào. */
  /* v682 (BẢN 2 mục 2.2): sáu ô mã Zalo. Kho giữ mã, ở đây chỉ dời con trỏ giữa các ô. */
  const oMa = i => document.getElementById(i === 0 ? 'ddMa' : 'ddMa' + (i + 1));
  function nhapOMa(i, e) {
    const toi = kho.nhapMa(i, e.target.value);
    e.target.value = (S.CO.dd.ma || '')[i] || '';
    nextTick(() => { const o = oMa(toi); if (o && S.CO.dd.buoc === 'ma') o.focus(); });
  }
  function phimOMa(i, e) {
    if (e.key === 'Backspace' && !e.target.value && i > 0) { e.preventDefault(); const toi = kho.xoaLuiMa(i); nextTick(() => { const o = oMa(toi); if (o) o.focus(); }); }
    else if (e.key === 'ArrowLeft' && i > 0) { e.preventDefault(); oMa(i - 1).focus(); }
    else if (e.key === 'ArrowRight' && i < 5) { e.preventDefault(); oMa(i + 1).focus(); }
    else if (e.key === 'Enter') { e.preventDefault(); kho.xacThucDonDau(); }
  }
  function doiSoDt() { kho.doiSo(); nextTick(() => { const o = document.getElementById('f-phone'); if (o) { o.focus(); if (o.select) o.select(); } }); }
  function chonNguoiNhan(khac) {
    S.CO.other = !!khac;
    if (khac) nextTick(() => { const o = document.querySelector('#otherBlock input'); if (o) o.focus(); });
  }
  function dongYBo() { if (kho.dongYBo() === 'sua') nav('#/gio-hang', true); }

  const CHO = {lich: '#c-days', ten: '#f-name', sdt: '#f-phone', diem_nhan: '#pickList', dia_chi: '#f-addr', cach_nhan: '#m-pick', dong_y: '#c-dongy', sinh_nhat: '#gioSn', uu_dai: '#sum', ghi_chu: '#f-note'};
  async function guiDon() {
    const kq = await kho.submitOrder();
    if (kq.buoc === 'xong' && kq.duong_dan) { location.assign(location.pathname.startsWith('/web_moi/') ? '/web_moi' + kq.duong_dan : kq.duong_dan); return; }
    await cuonToi(kq.buoc, kq.sel);
  }
  /* Cuộn tới ô cần sửa. v681: thẻ tóm tắt bấm "Chọn giờ", "Nhập địa chỉ" cũng về đây;
     bước gửi đơn có thể chỉ đúng ô (kq.sel, ví dụ thẻ lời chúc của một chiếc). */
  async function cuonToi(buoc, selRieng) {
    if (buoc === 'lich') kho.doiLich();
    const sel = selRieng || CHO[buoc]; if (!sel) return;
    await nextTick();
    const o = document.querySelector(sel); if (!o) return;
    if (o.scrollIntoView) o.scrollIntoView({behavior: 'smooth', block: 'center'});
    const f = buoc === 'lich' ? (o.querySelector('.day.on') || o.querySelector('.day')) : o;
    if (f && f.focus) f.focus();
  }
  /* v681 (BẢN 2 mục 1.2): dòng Mua thêm phụ kiện lấp lánh MỘT lần khi lần đầu lọt vào
     màn hình rồi đứng yên. Máy đặt giảm chuyển động thì không chạy. */
  const giamChuyenDong = () => { try { return !!(window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches); } catch (e) { return true; } };
  watch(() => S.cur, () => nextTick(() => {
    const el = document.getElementById('s-phu-kien');
    if (!el || el.dataset.daLap || giamChuyenDong() || typeof IntersectionObserver !== 'function') return;
    el.dataset.daLap = '1';
    const ob = new IntersectionObserver(ds => {
      if (!ds.some(d => d.isIntersecting)) return;
      el.classList.add('lap'); ob.disconnect();
    }, {threshold: 0.6});
    ob.observe(el);
  }), {flush: 'post'});

  /* Bàn phím trong bảng đang mở (thao-tac.js #460): mở bảng thì đưa con trỏ
     vào nút đầu tiên, Tab quay vòng trong bảng, đóng bảng thì trả con trỏ về
     chỗ cũ. */
  const CHON = 'button:not([disabled]),a[href],input:not([disabled]),select:not([disabled]),textarea:not([disabled]),summary,[tabindex="0"]';
  const nutTrong = el => Array.from(el.querySelectorAll(CHON)).filter(n => n.getClientRects().length);
  /* Hộp nổi nằm trên bảng (Cách chọn size, Mẫu cờ, Hỏi bỏ chiếc; Codex #603): hộp đang mở là
     lớp trên cùng, Tab quay vòng trong hộp. Đóng hộp mà bảng dưới vẫn mở thì con trỏ về đúng
     nút đã mở hộp; đóng hết thì về chỗ cũ trên trang. Ngăn xếp giữ chỗ trả về của từng lớp. */
  const HOP_NOI = ['#hoiBo', '#mauCo', '#huongSize'].map(s => s + ':not([hidden])');
  const BANG = '#sheet.open,#sheetMua.open,#checkout.open';
  const bangMo = () => { for (const s of HOP_NOI) { const el = document.querySelector(s); if (el) return el; } return document.querySelector(BANG); };
  const dangMo = el => el.isConnected && el.matches(HOP_NOI.join(',') + ',' + BANG);
  const dungDuoc = el => !!(el && el.isConnected && el.getClientRects().length && !el.closest('[hidden]'));
  let ngan = [];
  watch(() => [S.trang, S.huongSize, !!S.hoiBo, !!S.mauCo], () => nextTick(() => {
    const moi = bangMo(), dinh = ngan[ngan.length - 1];
    if ((dinh ? dinh.bang : null) === moi) return;
    let traVe = null, dongId = '';
    while (ngan.length && !dangMo(ngan[ngan.length - 1].bang)) { const x = ngan.pop(); traVe = x.truoc; dongId = x.bang.id; }
    ngan = ngan.filter(x => dangMo(x.bang));
    const dinh2 = ngan[ngan.length - 1];
    if (moi && (!dinh2 || dinh2.bang !== moi)) {
      /* Lớp mới: bảng thay bảng (giỏ sang thanh toán) thì giữ chỗ trả về của bảng cũ. */
      ngan.push({bang: moi, truoc: traVe || document.activeElement});
      const n = nutTrong(moi)[0]; if (n) n.focus({preventScroll: true});
      return;
    }
    const nutHs = dongId === 'huongSize' ? document.getElementById('s-huongsize') : null;
    const dich = dungDuoc(traVe) && (!moi || moi.contains(traVe)) ? traVe
      : moi ? (dungDuoc(nutHs) ? nutHs : nutTrong(moi)[0]) : null;
    if (dich) dich.focus({preventScroll: true});
  }), {flush: 'post'});
  document.addEventListener('keydown', e => {
    const bang = bangMo();
    if (e.key !== 'Tab' || !bang) return;
    const nuts = nutTrong(bang); if (!nuts.length) return;
    const dau = nuts[0], cuoi = nuts[nuts.length - 1], hien = document.activeElement;
    if (e.shiftKey && (hien === dau || !bang.contains(hien))) { e.preventDefault(); cuoi.focus(); }
    else if (!e.shiftKey && (hien === cuoi || !bang.contains(hien))) { e.preventDefault(); dau.focus(); }
  });

  /* Hết giờ thì nhãn ngày, khung giờ, tồn đọc lại (đồng hồ tiến mỗi 30 giây). */
  setInterval(() => kho.nhip(), 30000);
  /* Thanh giỏ nhích nhẹ 150 ms khi vừa thêm bánh. */
  watch(() => S.nhich, () => { const b = document.getElementById('bar'); if (!b) return; b.classList.remove('nhich'); void b.offsetWidth; b.classList.add('nhich'); });
  /* Có bảng mở thì khoá cuộn trang nền; Escape đóng bảng. */
  watch(() => S.trang, v => { document.body.style.overflow = (v === 'banh' || v === 'mua') ? 'hidden' : ''; });
  watch(() => S.CART.length > 0, co => document.body.classList.toggle('has-bar', co), {immediate: true});
  document.addEventListener('keydown', e => { if (e.key === 'Escape' && S.trang !== 'danh_muc') navBack(); });
  /* Điểm nhận bánh đến từ thẻ Cửa hàng của nội dung web (Codex #453). */
  watch(() => ND.diem_nhan, ds => kho.capNhatDiemNhan(ds));
  /* Trình biên tập chọn khối ưu đãi/tuyển dụng thì mở đúng chuyên mục. */
  window.addEventListener('vgb-xem-thu-chon', e => {
    const nd = e.detail && e.detail.noi_dung, chon = ((nd && nd.khoi) || []).find(k => k.id === e.detail.chon);
    if (chon && ['uu_dai', 'tuyen_dung'].includes(chon.loai) && man() !== '/' + chon.loai.replace('_', '-')) go(chon.loai);
    if (chon && chon.loai === 'tiec' && man() !== '/ve-su-kien') go('tiec');
    if (chon && chon.loai === 'thiet_ke_rieng' && man() !== '/thiet-ke-rieng/' + encodeURIComponent(chon.id)) nav('#/thiet-ke-rieng/' + encodeURIComponent(chon.id));
  });

  /* v714, v715: màn máy chủ đã in sẵn thì lấy dữ liệu mồi trước khi dựng, để nội dung
     không biến mất rồi hiện lại lúc mạng chậm. Khung xem thử của trình biên tập dùng
     bản nháp nên bỏ qua. */
  const moi = laXemThu(window) ? null : docMoi(document);
  if (moi) { apMoi(moi); if (moi.mua && moi.mua.co) S.MUA = moi.mua; if (moi.ton) kho.apTonMoi(moi.ton, moi.gio_ton); }
  const vm = app.mount(goc);

  /* ---------------- nạp dữ liệu ---------------- */
  kho.phucHoiGio();
  /* v692: link cũ /banh#/<màn> (đã gửi khách, in trên QR bàn) đổi ngay sang đường sạch. */
  const kieuNap = ((performance.getEntriesByType && performance.getEntriesByType('navigation')[0]) || {}).type;
  const cu = doiLinkCu(SACH, location.pathname, location.hash, location.search);
  if (cu) history.replaceState(history.state, '', cu);
  /* Thẻ <a href="#/..."> trong mẫu: đường sạch thì chặn lại, đi bằng nav để không gắn #. */
  if (SACH) document.addEventListener('click', e => {
    const a = e.target && e.target.closest ? e.target.closest('a[href^="#/"]') : null;
    if (!a || e.defaultPrevented || e.button || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return;
    e.preventDefault(); nav(a.getAttribute('href')); window.scrollTo(0, 0);
  });
  apDuongDan();
  if (!laXemThu(window) && canVeMuc(SACH, man(), location.hash, location.search, kieuNap)) veThangMuc();
  /* v761: link form đặt bánh Sales gửi từ Chat tư vấn khách (?f=<mã>): mở thẳng trang Thông tin
     đơn hàng khi máy chủ đã trả bánh, tên, số, sổ địa chỉ để điền sẵn. */
  const maForm = new URLSearchParams(location.search).get('f');
  if (maForm && !laXemThu(window)) kho.napForm(maForm).then(() => {
    if (kho.S.FORM_DEN) { location.replace(location.pathname.startsWith('/web_moi/') ? '/web_moi' + kho.S.FORM_DEN : kho.S.FORM_DEN); return; }
    nav('#/gio-hang', true);
  });
  napNoiDung().then(() => {
    if (ND.diem_nhan) kho.capNhatDiemNhan(ND.diem_nhan);
    /* Link chia sẻ #/thiet-ke-rieng/<mã> mở trước khi nội dung về: chọn sẵn size sau khi có tác phẩm. */
    const m = man().match(/^\/thiet-ke-rieng\/(.+)$/); if (m) moTacPham(decodeURIComponent(m[1]));
  });
  /* v693 (sự cố 25/11/2026, site hết trần thời gian máy chủ): mỗi loại số một nhịp
     duy nhất (nhipDoc). Tab đang ẩn (máy khoá, chuyển app, tab nền) thì không hỏi máy
     chủ; hiện lại thì đọc ngay nếu số đã cũ. Lượt đang chạy chưa xong thì không gửi
     thêm, vừa đọc xong thì nhịp kế tiếp bỏ qua: không có yêu cầu trùng. */
  const ton = nhipDoc(kho.napTon, 60000), mua = nhipDoc(kho.napMua, 300000), quay = nhipDoc(kho.napQuay, 60000);
  ton.chay().then(apDuongDanNeuBanh);
  mua.chay().then(() => { if (/^\/in-season\//.test(man())) apDuongDan(); });
  quay.chay();
  const cacNhip = [ton, mua, quay];
  setInterval(() => cacNhip.forEach(n => n.nhip()), 5000);
  document.addEventListener('visibilitychange', () => { if (!document.hidden) cacNhip.forEach(n => n.hien()); });
  /* v638: link QR một bàn. Đúng thì mở thẳng tab Tại quầy ở chế độ gọi món;
     mất phần #/in-store (vài app quét QR cắt) thì tự thêm lại. */
  kho.goiBan.kiemLink().then(b => {
    if (b && b.ok && !/^\/in-store/.test(man())) nav('#/in-store', true);
  });
  kho.napCauHinh().then(ch => {
    const px = ch ? String(ch.pixel_id || '').replace(/\D/g, '') : '';
    if (px && !pixel.id && !ND.xemThu) { pixel.id = px; napPixel(px); }
  });
  function apDuongDanNeuBanh() {
    if (!/^\/banh\//.test(man())) return;
    if (!S.cur) { apDuongDan(); return; }
    if (S.tab === 'today' && !S.cur.sizes.some(s => S.TODAY[s.id] > 0)) S.tab = 'order';
    apCo(S.cur);
  }
  /* v784 (Codex #726): link mang cỡ Sales gửi (?co=<mã cỡ>) chọn sẵn đúng cỡ đó. Cỡ đã hết (sau khi
     nạp tồn) thì giữ cỡ còn bán và báo đúng cỡ khách được gửi đã hết, để khách tự chọn. */
  /* Codex #726 vòng 3: cỡ từ link chỉ áp MỘT lần mỗi lần mở bánh. Khách tự đổi cỡ trong lúc tồn chưa về
     thì lượt áp lại sau khi tồn về (apDuongDanNeuBanh) không được chọn lại cỡ của link. */
  function apCo(c) {
    const co = docCo(location.search), s = co && c ? c.sizes.find(x => x.id === co) : null;
    if (!s) return;
    const dang = kho.kichThuocDangBan(c), khoa = c.k + '|' + co;
    if (dang.some(x => x.id === co)) { if (coDaAp !== khoa) { coDaAp = khoa; kho.setSize(co); } return; }
    coDaAp = khoa;
    /* Trước khi nạp tồn cỡ này có thể đã được chọn: chuyển về cỡ còn bán đầu tiên. */
    if (S.curSizeId === co && dang.length) kho.setSize(dang[0].id);
    if (S.tonDaThu && coDaBao !== co) {
      coDaBao = co;
      kho.toast(t('co784_da_het', 'Cỡ {co} đã hết. Quý khách chọn cỡ khác nhé.', {co: s.cm ? s.cm + 'cm' : ''}).replace(/\s+\./, '.').replace(/\s{2,}/g, ' '));
    }
  }
  window.addEventListener('pagehide', kho.luuGio);
  return {app, vm, kho};
}

function napPixel(id) {
  if (window.fbq) return;
  const n = window.fbq = function () { n.callMethod ? n.callMethod.apply(n, arguments) : n.queue.push(arguments); };
  if (!window._fbq) window._fbq = n;
  n.push = n; n.loaded = true; n.version = '2.0'; n.queue = [];
  const s = document.createElement('script'); s.async = true; s.src = 'https://connect.facebook.net/en_US/fbevents.js';
  document.head.appendChild(s);
  window.fbq('init', id); window.fbq('track', 'PageView');
}
