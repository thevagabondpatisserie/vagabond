/* v980 (anh Việt chọn phương án A 23/12/2026): kính lúp trong thanh Đang xem mở bảng
   Tìm món toàn trang. Mở rộng từ ô Tìm món của mục Giao bánh tại tiệm: cùng phép tìm
   khopTim (không dấu, mọi từ đều khớp, tìm cả mô tả), cùng ô nhập .gb-tim, cùng khung
   phủ màn của bảng chọn mục (.mm-bang).

   Mỗi mục đang hiện trên thanh là một nhóm kết quả, đúng món mục đó đang bày. Món
   của quầy lấy qua dungQuayHien, cùng hàm với danh sách của mục Giao bánh tại tiệm.
   Không có nút nhắn tin trong bảng (anh Việt 23/12/2026: khuyến khích đặt qua web).

   gomMon, locMon THUẦN theo dữ liệu kho; ca node hanh_vi/chia_se_tim_mon_980.mjs. */
import {h, ref, watch, nextTick, onBeforeUnmount} from '../lib/vue.esm-browser.prod.js';
import {t, tMon, tagline, taglineDong} from '../kho/chu.js';
import {tkrTuGia} from '../kho/thuan.js';
import {AnhMon} from './thanh-phan.js';
import {khopTim, chuTimCua, dungQuayHien} from './kho-goi-ban.js';
import {theMon} from './dac-biet-tuan.js';
import {xepMuc} from './menu-muc.js';

const GOI_Y = 6;
const noi = ds => ds.flat(2).filter(Boolean).join(' ');

/* Danh sách món theo từng mục đang hiện: [{tab, nhan, mon: [{khoa, ten, moTa, gia, anh, chip, mo, phu, di}]}].
   di = {duong, quay, ma}: chỗ mở món. */
export function gomMon(kho, muc, tacPham = []) {
  const S = kho.S, tien = kho.T.tienVN, tu = t('dat_banh_c826c3782', 'từ') + ' ';
  const banh = (c, cheDo) => {
    const x = kho.theBanh(c, cheDo), ma = c.sizes[0].id;
    return {khoa: c.k, ten: x.ten, moTa: noi([c.k, c.tuWeb ? c.desc : tMon(ma, 'mo_ta', c.desc), c.layers || []]), gia: x.gia, anh: c.img,
      chip: cheDo === 'today' ? t('tm_co_hom_nay', 'Có hôm nay') : t('san_pham_dat_truoc', 'Đặt trước'), di: {duong: '#/banh/' + kho.T.slug(c.k)}};
  };
  const lay = {
    today: () => kho.banhHomNay.value.map(c => banh(c, 'today')),
    order: () => kho.banhDatTruoc.value.map(c => banh(c, 'order')),
    season: () => kho.nhomMua.value.map(g => ({khoa: g.khoa, ten: tMon(g.sizes[0].ma, 'ten', g.ten), moTa: noi([g.mo_ta, g.tang || [], g.ruot, g.sizes.map(z => z.ten)]),
      gia: (g.sizes.length > 1 ? tu : '') + tien(g.gia_tu || 0), anh: g.anh, chip: g.het ? t('dat_banh_053152152', 'Tạm hết') : t('san_pham_dat_truoc', 'Đặt trước'), mo: !!g.het,
      di: {duong: '#/in-season/' + encodeURIComponent(g.khoa)}})),
    dac_biet: () => {
      const dot = kho.dotDbt.value, luc = kho.lucDbt();
      return ((dot && dot.mon_dt) || []).map(m => theMon(kho, dot, m, luc)).filter(Boolean).map(x => ({khoa: x.m.khoa, ten: x.ten, moTa: noi([x.m.mo_ta, x.c.desc, x.tang]), gia: tu + tien(x.gia), anh: x.anh,
        chip: x.tt === 'mo' ? t('san_pham_dat_truoc', 'Đặt trước') : t('tm_xem_lich', 'Xem lịch đặt'), mo: x.tt !== 'mo',
        di: {duong: x.tt === 'mo' ? '#/banh/' + kho.T.slug(x.c.k) : '#/dac-biet-tuan-nay'}}));
    },
    thiet_ke_rieng: () => tacPham.map(k => ({khoa: k.id, ten: k.tieu_de, moTa: noi([k.noi_dung, k.mo_ta_anh]), gia: tu + tien(tkrTuGia(k)), anh: k.anh,
      chip: t('san_pham_dat_truoc', 'Đặt trước'), di: {duong: '#/thiet-ke-rieng/' + encodeURIComponent(k.id)}})),
    store: () => {
      const G = kho.goiBan.G, qr = G.ban && G.ban.ok;
      const ds = ((S.STORE && S.STORE.quay) || []).filter(q => !qr || q.ma === G.ban.diem);
      const chon = ds.find(q => q.ma === S.quayChon) || ds[0];
      const da = new Set(), ra = [];
      /* Cửa hàng khách đang chọn đứng trước; món chỉ có ở cửa hàng khác thì ghi tên cửa hàng đó. */
      [chon].concat(ds.filter(q => q !== chon)).filter(Boolean).forEach(q => {
        const x = dungQuayHien({STORE: {quay: [q]}, quayChon: q.ma, tab: 'store', nhomQuay: '', tangQuay: '', timQuay: ''}, G, t);
        ((x && x.mon) || []).forEach(m => {
          const khoa = m.loai + m.ma; if (da.has(khoa)) return; da.add(khoa);
          const nuoc = m.loai === 'nuoc', het = !nuoc && !(Number(m.con) > 0);
          ra.push({khoa, ten: m.loai === 'banh' ? tMon(m.ma, 'ten', m.ten) : m.ten, moTa: noi([chuTimCua(m), m.mo_ta]), gia: m.gia ? ((m.bienThe || []).length > 1 ? tu : '') + tien(m.gia) : '', anh: m.anh,
            chip: nuoc ? t('quay_chip_nuoc', 'Đồ uống') : het ? t('dat_banh_053152152', 'Tạm hết') : m.loai === 'combo' ? t('goi_ban_chip_combo', 'Combo') : t('dat_banh_75f5cf26e', 'Còn') + ' ' + m.con,
            mo: het, phu: q === chon ? '' : q.ten, di: {duong: '#/in-store', quay: q.ma, ma: m.ma}});
        });
      });
      return ra;
    },
  };
  return xepMuc(muc).filter(m => lay[m.tab]).map(m => ({tab: m.tab, nhan: m.nhan, mon: lay[m.tab]()})).filter(n => n.mon.length);
}

/* Lọc theo chữ khách gõ; món và nhóm khớp ngay ở tên đứng trước món chỉ khớp ở mô tả. */
export function locMon(nhom, q) {
  const co = (nhom || []).map(n => {
    const ten = n.mon.filter(m => khopTim(m.ten, '', q)), moTa = n.mon.filter(m => !ten.includes(m) && khopTim(m.ten, m.moTa, q));
    return {trung: ten.length > 0, n: {...n, mon: ten.concat(moTa)}};
  }).filter(x => x.n.mon.length);
  const ra = co.filter(x => x.trung).concat(co.filter(x => !x.trung)).map(x => x.n);
  return {nhom: ra, so: new Set(ra.flatMap(n => n.mon.map(m => m.ten))).size};
}
export const goiYDau = nhom => (nhom && nhom[0] ? [{...nhom[0], mon: nhom[0].mon.slice(0, GOI_Y)}] : []);

const svg = d => h('svg', {viewBox: '0 0 24 24', 'aria-hidden': 'true'}, d.map(x => h(x[0], x[1])));
const KINH = [['circle', {cx: 11, cy: 11, r: 7}], ['path', {d: 'M20 20l-3.5-3.5'}]];

export const TimMon = {
  name: 'TimMon',
  props: {kho: Object, muc: {type: Array, default: () => []}, tacPham: {type: Array, default: () => []}, logo: {type: String, default: ''}, href: {type: Function, default: d => d}},
  emits: ['chon'],
  setup(props, {emit}) {
    const S = props.kho.S, o = ref(null), bang = ref(null);
    let tranCuon = '';
    const nutMo = () => (typeof document === 'object' && document ? document.getElementById('mmTim') : null);
    function khoaCuon(khoa) {
      const g = typeof document === 'object' && document ? document.documentElement : null; if (!g) return;
      if (khoa) { tranCuon = g.style.overflow; g.style.overflow = 'hidden'; } else g.style.overflow = tranCuon;
    }
    function dong() { S.timMo = false; const n = nutMo(); if (n && n.focus) n.focus({preventScroll: true}); }
    watch(() => S.timMo, v => { khoaCuon(v); if (v) nextTick(() => { if (o.value && o.value.focus) o.value.focus(); }); });
    onBeforeUnmount(() => { if (S.timMo) khoaCuon(false); });
    function phim(e) {
      if (e.key === 'Escape') { e.preventDefault(); e.stopPropagation(); dong(); return; }
      if (e.key !== 'Tab' || !bang.value) return;
      const ds = [...bang.value.querySelectorAll('a[href],button,input')]; if (!ds.length) return;
      const dau = ds[0], cuoi = ds[ds.length - 1];
      if (e.shiftKey && document.activeElement === dau) { e.preventDefault(); cuoi.focus(); }
      else if (!e.shiftKey && document.activeElement === cuoi) { e.preventDefault(); dau.focus(); }
    }
    function chon(e, n, m) { e.preventDefault(); dong(); emit('chon', {tab: n.tab, ...m.di}); }
    function taiLai() { if (S.tonLoi) props.kho.napTon().then(() => {}); if (S.storeLoi) props.kho.napQuay(); }
    const nhomVe = ds => ds.map(n => h('section', {class: 'tm-nhom', key: n.tab, 'data-nhom': n.tab}, [
      h('h2', {class: 'tm-nhom-ten'}, n.nhan),
      ...n.mon.map(m => h('a', {key: m.khoa, class: 'tm-mon', 'data-tm': m.khoa, href: props.href(m.di.duong), onClick: e => chon(e, n, m)}, [
        h('span', {class: 'tm-anh'}, [h(AnhMon, {src: m.anh})]),
        h('span', {class: 'tm-chu'}, [h('b', null, m.ten), h('small', null, [m.gia, m.phu].filter(Boolean).join(' · '))]),
        h('span', {class: 'tm-chip' + (m.mo ? ' mo' : '')}, m.chip)]))]));

    return () => {
      if (!S.timMo) return h('div', {class: 'mm-bang tm-bang', id: 'timBang', hidden: true});
      const q = String(S.tuTim || '').trim(), het = gomMon(props.kho, props.muc, props.tacPham);
      const kq = q ? locMon(het, q) : null;
      const dangTai = !S.tonDaThu || !(S.storeDaTai || S.storeLoi), loi = S.tonLoi || S.storeLoi;
      const bao = !q ? t('tm_moi_go', 'Gõ tên bánh hoặc vị bánh, không dấu cũng được.')
        : kq.so ? t('tm_so_mon', '{so} món khớp "{tim}"', {so: kq.so, tim: q})
          : dangTai ? t('tm_dang_tai', 'Đang tải danh sách món...')
            : t('tm_khong_co', 'Không có món nào khớp "{tim}". Quý khách thử chữ khác, hoặc xem các món dưới đây.', {tim: q});
      return h('div', {ref: bang, class: 'mm-bang tm-bang', id: 'timBang', role: 'dialog', 'aria-modal': 'true', 'aria-label': t('goi_ban_tim_nut', 'Tìm món'), onKeydown: phim}, [
        h('div', {class: 'mm-dau'}, [
          h('p', {class: 'mm-tagline', 'aria-label': tagline()}, [h('span', {'aria-hidden': 'true'}, taglineDong().map(d => h('span', {class: 'mm-tagline-dong'}, d)))]),
          props.logo ? h('img', {class: 'mm-logo', src: props.logo, alt: t('dat_banh_913466c0d', 'The Vagabond Pâtisserie')}) : h('span'),
          h('button', {type: 'button', class: 'mm-dong', 'aria-label': t('mm_dong', 'Đóng'), onClick: dong}, [svg([['path', {d: 'M4 4l16 16M20 4L4 20'}]])]),
        ]),
        h('div', {class: 'tm-than'}, [
          h('form', {class: 'gb-tim', role: 'search', onSubmit: e => { e.preventDefault(); if (o.value) o.value.blur(); }}, [
            h('input', {ref: o, id: 'timO', type: 'search', autocomplete: 'off', enterkeyhint: 'search', value: S.tuTim, placeholder: t('tm_o_goi_y', 'Tìm món, ví dụ cherry, trà lài'),
              'aria-label': t('goi_ban_tim_nut', 'Tìm món'), onInput: e => { S.tuTim = e.target.value; }}),
            S.tuTim ? h('button', {type: 'button', class: 'gb-tim-xoa', 'aria-label': t('goi_ban_tim_xoa', 'Xoá chữ tìm'), onClick: () => { S.tuTim = ''; if (o.value) o.value.focus(); }}, h('svg', {class: 'dau-x', viewBox: '0 0 24 24', 'aria-hidden': 'true'}, [h('path', {d: 'M5 5l14 14M19 5L5 19'})])) : null,
            h('button', {type: 'submit', class: 'gb-tim-nut', 'aria-label': t('goi_ban_tim_nut', 'Tìm món')}, [svg(KINH)])]),
          h('p', {class: 'tm-bao', id: 'timBao', role: 'status'}, bao),
          loi ? h('p', {class: 'tm-loi'}, [t('tm_loi_tai', 'Một số mục chưa tải được nên có thể thiếu món.'), h('button', {type: 'button', class: 'tm-tai-lai', onClick: taiLai}, t('tm_tai_lai', 'Tải lại'))]) : null,
          ...nhomVe(kq && kq.so ? kq.nhom : goiYDau(het)),
        ]),
      ]);
    };
  },
};
