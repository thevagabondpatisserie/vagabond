/* v722 (anh Việt duyệt bản Figma "E2 - căn phải, kiểu tạp chí" 05/12/2026):
   thanh "Đang xem" và bảng chọn mục thay cho Vành nghiêng (vanh.js, v658).

   Thanh nằm dưới dòng ngày bán, ghi mục đang xem và số thứ tự, bên phải có kính lúp
   mở bảng Tìm món (tim-mon.js, v980) và nút "Mục". Bấm tên mục hay bấm nút Mục đều
   mở bảng chọn phủ cả màn: hai nhóm
   Giao hàng và Trải nghiệm, tên mục chữ Vagabond Sans căn phải, số đứng trước,
   mục đang xem màu xanh. Chân bảng có cột Dịch vụ (Đặt bàn, Khách sỉ, Thành
   viên) và cột Liên hệ (nút Zalo mở chat Zalo OA; anh Việt 05/12: không đưa số
   điện thoại lên web).

   Các mục vẫn là liên kết <a href> có đường sạch thật (/dat-truoc, /in-season...)
   nằm sẵn trong trang lúc bảng đóng, để máy tìm kiếm lần theo như danh sách mục
   cũ. Bấm thì trang tự chuyển màn, không tải lại.

   Phép thuần (xếp mục, nhóm, số thứ tự, đường của mục) ở đầu tệp; ca kiểm node
   hanh_vi/menu_muc_722.mjs chạy thẳng các hàm này. Không innerHTML. */
import {h, ref, watch, nextTick, onBeforeUnmount} from '../lib/vue.esm-browser.prod.js';
import {t, tagline, taglineDong, zaloTiem} from '../kho/chu.js';

/* Thứ tự anh Việt duyệt 05/12/2026. Nhóm Giao hàng gồm mọi đường mua bánh, kể cả
   Giao bánh tại tiệm (tab Tại quầy cũ); Trải nghiệm gồm các mục còn lại. */
export const THU_TU_MUC = ['today', 'order', 'season', 'dac_biet', 'thiet_ke_rieng', 'store', 'tiec', 'uu_dai', 'tuyen_dung'];
export const NHOM_TRAI_NGHIEM = ['tiec', 'uu_dai', 'tuyen_dung'];
export const NHOM = [
  {k: 'giao_hang', khoa: 'mm_nhom_giao_hang', ten: 'Giao hàng'},
  {k: 'trai_nghiem', khoa: 'mm_nhom_trai_nghiem', ten: 'Trải nghiệm'},
];
/* Đường màn của từng mục: MỘT nguồn cho bảng chọn, cho hàm go() của trang và
   cho trang in sẵn (in_san_web.MUC chép lại, ca thu_menu_muc_722 so hai bên). */
export const DUONG_MUC = {
  today: '#/', order: '#/dat-truoc', season: '#/in-season', dac_biet: '#/dac-biet-tuan-nay',
  thiet_ke_rieng: '#/thiet-ke-rieng', store: '#/in-store', tiec: '#/ve-su-kien',
  uu_dai: '#/uu-dai', tuyen_dung: '#/tuyen-dung',
};
export const duongMuc = tab => DUONG_MUC[tab] || '#/';
/* v728 (anh Việt 07/12/2026): mục là TRANG RIÊNG (không phải màn của trang đặt bánh), đứng cuối nhóm
   Trải nghiệm, số thứ tự nối tiếp. Bấm là mở trang đó, không đổi màn. Trang chỉ còn một mục (QR tại
   bàn) thì không thêm. */
export const MUC_NGOAI = [{tab: 'blog', khoa: 'mm_blog', ten: 'Blog', href: '/blog', nhom: 'trai_nghiem'}];
const ngoaiCua = ds => ((ds || []).length > 1 ? MUC_NGOAI : []);

export const nhomCua = tab => (NHOM_TRAI_NGHIEM.includes(tab) ? 'trai_nghiem' : 'giao_hang');

/* Xếp mục theo thứ tự đã duyệt; mục lạ (chưa có trong danh sách) đứng cuối, giữ thứ tự gốc. */
export function xepMuc(ds) {
  const vt = m => { const i = THU_TU_MUC.indexOf(m.tab); return i < 0 ? THU_TU_MUC.length : i; };
  return (ds || []).map((m, i) => ({m, i})).sort((a, b) => vt(a.m) - vt(b.m) || a.i - b.i).map(x => x.m);
}

/* Chia các mục ĐANG HIỆN thành nhóm, đánh số liền 01, 02... theo thứ tự hiện. Nhóm
   rỗng (vd. trang mở từ QR tại bàn chỉ còn một mục) không hiện tiêu đề nhóm. */
export function chiaNhom(ds) {
  const xep = xepMuc(ds);
  const ngoai = ngoaiCua(ds).map((m, i) => ({tab: m.tab, nhan: t(m.khoa, m.ten), href: m.href, ngoai: true, nhom: m.nhom, so: String(xep.length + i + 1).padStart(2, '0')}));
  return NHOM.map(n => ({...n, muc: xep.map((m, i) => ({...m, so: String(i + 1).padStart(2, '0')})).filter(m => nhomCua(m.tab) === n.k)
    .concat(ngoai.filter(m => m.nhom === n.k))}))
    .filter(n => n.muc.length);
}

/* Dòng "Đang xem · 03 / 08" của thanh. Mục đang xem không có trong danh sách (màn
   chi tiết một bánh, giỏ hàng) thì không ghi số. */
export function soDangXem(ds, dang) {
  const xep = xepMuc(ds), i = xep.findIndex(m => m.tab === dang);
  return i < 0 ? '' : String(i + 1).padStart(2, '0') + ' / ' + String(xep.length + ngoaiCua(ds).length).padStart(2, '0');
}

const X = () => h('svg', {viewBox: '0 0 24 24', 'aria-hidden': 'true'}, [h('path', {d: 'M4 4l16 16M20 4L4 20'})]);
const DS = () => h('svg', {viewBox: '0 0 18 18', 'aria-hidden': 'true'}, [h('path', {d: 'M3 5h12M3 9h12M3 13h12'})]);
const KINH = () => h('svg', {viewBox: '0 0 24 24', 'aria-hidden': 'true'}, [h('circle', {cx: 11, cy: 11, r: 7}), h('path', {d: 'M20 20l-3.5-3.5'})]);
const HANH_TINH = () => h('svg', {class: 'mm-hanh-tinh', viewBox: '0 0 18 18', 'aria-hidden': 'true'}, [
  h('circle', {cx: 9, cy: 9, r: 3}), h('ellipse', {cx: 9, cy: 9, rx: 8, ry: 3, transform: 'rotate(-20 9 9)'})]);
const ZALO_ANH = '/assets/vagabond/web_order/logo-kenh/zalo.png';

export const MenuMuc = {
  name: 'MenuMuc',
  props: {
    muc: {type: Array, default: () => []},
    dang: {type: String, default: ''},
    logo: {type: String, default: ''},
    /* Đổi '#/...' thành địa chỉ thật của tên miền đang mở (duong-sach.js hrefMan). */
    href: {type: Function, default: d => d},
  },
  emits: ['chon', 'tim'],
  setup(props, {emit}) {
    const mo = ref(false), nutDong = ref(null), nutMo = ref(null), bang = ref(null);
    let tranCuon = '';
    function khoaCuon(khoa) {
      const g = typeof document === 'object' && document ? document.documentElement : null;
      if (!g) return;
      if (khoa) { tranCuon = g.style.overflow; g.style.overflow = 'hidden'; } else g.style.overflow = tranCuon;
    }
    function moBang() { mo.value = true; }
    function dongBang(traTieuDiem = true) {
      if (!mo.value) return;
      mo.value = false;
      if (traTieuDiem) nextTick(() => { if (nutMo.value && nutMo.value.focus) nutMo.value.focus(); });
    }
    watch(mo, v => { khoaCuon(v); if (v) nextTick(() => { if (nutDong.value && nutDong.value.focus) nutDong.value.focus(); }); });
    onBeforeUnmount(() => { if (mo.value) khoaCuon(false); });
    function chon(e, m) {
      e.preventDefault();
      dongBang(false);
      emit('chon', m.tab);
    }
    /* Esc đóng bảng; Tab xoay vòng trong bảng (hộp thoại che cả màn). */
    function phim(e) {
      if (e.key === 'Escape') { e.preventDefault(); dongBang(); return; }
      if (e.key !== 'Tab' || !bang.value) return;
      const ds = [...bang.value.querySelectorAll('a[href],button')];
      if (!ds.length) return;
      const dau = ds[0], cuoi = ds[ds.length - 1];
      if (e.shiftKey && document.activeElement === dau) { e.preventDefault(); cuoi.focus(); }
      else if (!e.shiftKey && document.activeElement === cuoi) { e.preventDefault(); dau.focus(); }
    }

    return () => {
      const nhom = chiaNhom(props.muc);
      const dang = xepMuc(props.muc).find(m => m.tab === props.dang);
      const so = soDangXem(props.muc, props.dang);
      const nhanMo = t('mm_tat_ca_muc', 'Mục');
      return h('div', {class: 'mm-khung' + (mo.value ? ' mo' : '')}, [
        h('div', {class: 'mm-hang'}, [
          h('button', {ref: nutMo, type: 'button', class: 'mm-thanh', id: 'mmThanh', 'aria-haspopup': 'dialog', 'aria-expanded': mo.value ? 'true' : 'false',
            'aria-controls': 'mmBang', onClick: moBang}, [
            h('span', {class: 'mm-dang-nhan'}, so ? t('mm_dang_xem', 'Đang xem') + ' · ' + so : t('mm_dang_xem', 'Đang xem')),
            h('span', {class: 'mm-dang-ten'}, dang ? dang.nhan : t('mm_chon_muc', 'Chọn mục')),
          ]),
          h('button', {type: 'button', class: 'mm-tim', id: 'mmTim', 'aria-haspopup': 'dialog', 'aria-label': t('goi_ban_tim_nut', 'Tìm món'), onClick: () => emit('tim')}, [KINH()]),
          h('button', {type: 'button', class: 'mm-nut-mo', 'aria-haspopup': 'dialog', 'aria-controls': 'mmBang', onClick: moBang}, [DS(), h('span', null, nhanMo)]),
        ]),
        h('div', {ref: bang, class: 'mm-bang' + (mo.value ? ' mo' : ''), id: 'mmBang', role: 'dialog', 'aria-modal': 'true',
          'aria-label': t('vanh_nhan', 'Các mục của trang'), hidden: !mo.value, onKeydown: phim}, [
          h('div', {class: 'mm-dau'}, [
            h('p', {class: 'mm-tagline', 'aria-label': tagline()}, [HANH_TINH(), h('span', {'aria-hidden': 'true'}, taglineDong().map(d => h('span', {class: 'mm-tagline-dong'}, d)))]),
            props.logo ? h('img', {class: 'mm-logo', src: props.logo, alt: t('dat_banh_913466c0d', 'The Vagabond Pâtisserie')}) : h('span'),
            h('button', {ref: nutDong, type: 'button', class: 'mm-dong', 'aria-label': t('mm_dong', 'Đóng'), onClick: () => dongBang()}, [X()]),
          ]),
          h('nav', {class: 'mm-ds', 'aria-label': t('vanh_nhan', 'Các mục của trang')}, nhom.map(n => h('div', {class: 'mm-nhom', key: n.k, 'data-nhom': n.k}, [
            h('p', {class: 'mm-nhom-ten'}, t(n.khoa, n.ten)),
            ...n.muc.map(m => h('a', {key: m.tab, class: 'mm-muc' + (m.tab === props.dang ? ' on' : '') + (m.lop ? ' ' + m.lop : ''),
              href: m.ngoai ? m.href : props.href(duongMuc(m.tab)), 'data-tab': m.tab, 'aria-current': m.tab === props.dang ? 'page' : undefined,
              onClick: m.ngoai ? undefined : e => chon(e, m)}, [h('span', {class: 'mm-so'}, m.so), h('span', {class: 'mm-ten'}, m.nhan)])),
          ]))),
          h('div', {class: 'mm-chan'}, [
            h('div', {class: 'mm-cot'}, [
              h('p', {class: 'mm-nhom-ten'}, t('dat_banh_2c5093996', 'Dịch vụ')),
              h('a', {class: 'mm-lk', href: '/dat-ban'}, t('nut_dat_ban', 'Đặt bàn')),
              h('a', {class: 'mm-lk', href: '/banh-si'}, t('nut_khach_si', 'Khách sỉ')),
              h('a', {class: 'mm-lk', href: '/thanh-vien'}, t('nut_thanh_vien', 'Thành viên')),
            ]),
            h('div', {class: 'mm-cot'}, [
              h('p', {class: 'mm-nhom-ten'}, t('ct630_lien_he', 'Liên hệ')),
              h('a', {class: 'mm-zalo', href: zaloTiem(), target: '_blank', rel: 'noopener noreferrer', 'aria-label': t('mm_zalo_nhan', 'Mở chat Zalo của The Vagabond')}, [
                h('img', {src: ZALO_ANH, alt: '', width: 28, height: 28}), h('span', null, t('nut_zalo', 'Zalo'))]),
            ]),
          ]),
        ]),
      ]);
    };
  },
};
