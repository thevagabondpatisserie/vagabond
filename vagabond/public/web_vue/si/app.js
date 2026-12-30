/* v630: trang Bánh sỉ (/banh-si) bản Vue, mẫu m2 anh Việt duyệt 02/11/2026.

   Ba màn: (1) trang hợp tác công khai, KHÔNG hiện giá, form đăng ký; (2) đặt
   hàng sỉ sau khi đăng nhập mã Zalo: ngày giao, bảng giá riêng, đặt lại như
   đơn trước; (3) tài khoản: công nợ và QR gộp, đơn sắp giao, lịch sử.
   Mọi chữ qua t(khoá, mặc định) trong sổ nhãn; không v-html. */
import {createApp, h} from '../lib/vue.esm-browser.prod.js';
import {t, napNoiDung, zaloTiem, docMoi, apMoi, anhWeb} from '../kho/chu.js';
import {LOGO} from '../banh/anh.js';
import {BieuTuong} from '../banh/bieu-tuong.js';
import {AnhMon, RailCuon} from '../banh/thanh-phan.js';
import {OPhuong} from '../banh/o-phuong.js';
import {ChanTrang} from '../banh/chan-trang.js';
import {SI, LOAI_HINH, LUONG, NHU_CAU, khoiDong as khoiDongKho, dsNgay, dm, thu, tienVN, tamTinh, phiDon, chonNgay, datSl, cong,
  datLai, guiDon, moQrNo, moQrDon, moLaiTrang, donChoChuyen, donChoDongY, dongYLich, guiDangKy, guiMa, xacThuc, thoat, sangMan, giaSl, mucKhac, PHUONG} from './kho-si.js';

const anToan = u => typeof u === 'string' && !/[\s\\]/.test(u) && !u.startsWith('/private/') && ((u[0] === '/' && u[1] !== '/') || /^https:\/\/[^/@]+(?:\/|$)/.test(u));
const nut = (lop, chu, bam, them) => h('button', Object.assign({class: lop, type: 'button', onClick: bam}, them || {}), chu);
/* v1188: ô của màn đặt hàng cùng khung với ô đăng ký; đuôi "(không bắt buộc)" của nhãn tách sang phải. */
const nhanO = (nhan, o) => { const k = /^(.*?)\s*\(([^()]+)\)$/.exec(nhan); return k ? oKhung(k[1], o, {phu: k[2].charAt(0).toUpperCase() + k[2].slice(1)}) : oKhung(nhan, o); };

function dauTrang() {
  const toi = SI.toi;
  /* v722: khách chưa đăng nhập không có thanh đầu trang; logo nằm giữa phần mở đầu (phương án H). */
  if (!toi) return null;
  return h('header', null, [h('div', {class: 'hd wrap si-hd'}, [
    h('a', {class: 'logo-anh', href: '/'}, [h('img', {src: LOGO, alt: t('dat_banh_913466c0d', 'The Vagabond Pâtisserie'), width: 63, height: 26})]),
    h('nav', {class: 'si-nav'}, [
      nut(SI.man === 'dat' ? 'on' : '', t('bsi_tab_dat', 'Đặt hàng'), () => sangMan('dat'), {'data-si-tab': 'dat'}),
      nut(SI.man === 'tai_khoan' ? 'on' : '', t('bsi_tab_tk', 'Tài khoản'), () => sangMan('tai_khoan'), {'data-si-tab': 'tai_khoan'})])
  ])]);
}

/* ---------------- (1) trang ngoài: phương án H anh Việt chọn 06/12/2026 ----------------
   v769 (#704): đầu trang có logo và nút Đăng nhập đặt sỉ; phần mở đầu croissant Échiré (chữ, hai
   ảnh, ba bước, nút Đăng ký thử bánh và Nhận bảng giá); một thẻ có nút gạt "Đã có tài khoản" /
   "Quán mới đăng ký", bốn lý do, nút Zalo. Máy chủ in sẵn đúng bố cục này
   (in_san_web.html_banh_si), mặc định mở thẻ đăng ký. */
const ZALO_ANH = '/assets/vagabond/web_order/logo-kenh/zalo.png';
/* Biểu tượng loại hình: MỘT nguồn cho trang Vue và trang in sẵn (in_san_web.SI_BIEU_TUONG chép lại, ca thu_menu_muc_722 so hai bên). */
export const BIEU_TUONG = {
  cafe: [['path', {d: 'M4 9h12v5a5 5 0 0 1-5 5H9a5 5 0 0 1-5-5V9z'}], ['path', {d: 'M16 10h1.5a2.5 2.5 0 0 1 0 5H16'}], ['path', {d: 'M8 3c0 1.5 1 1.5 1 3M12 3c0 1.5 1 1.5 1 3'}]],
  khach_san: [['path', {d: 'M3 18V7M3 13h18v5M21 18v-3a3 3 0 0 0-3-3h-8v1'}], ['circle', {cx: '7', cy: '10', r: '2'}]],
  nha_hang: [['path', {d: 'M7 3v8M5 3v5a2 2 0 0 0 4 0V3M7 11v10'}], ['path', {d: 'M17 3c-2 2-2 6 0 8v10'}]],
  khac: [['circle', {cx: '6', cy: '12', r: '1.2'}], ['circle', {cx: '12', cy: '12', r: '1.2'}], ['circle', {cx: '18', cy: '12', r: '1.2'}]],
};
/* Khoảng trắng dính (U+00A0) giữ các từ ghép "giấy phép", "hoá đơn", "The Vagabond" không bị cắt đôi ở cuối dòng thẻ hẹp. */
export const LY_DO_SI = [
  ['bsi_ly_do_1', 'Bánh chất lượng với tiêu chuẩn khắt khe'],
  ['bsi_ly_do_2', 'Nguyên liệu tuyển lựa từ các vùng tốt nhất trên thế giới'],
  ['bsi_ly_do_3', 'Quảng cáo kéo khách cùng The Vagabond trên mọi nền tảng'],
  ['bsi1188_ly_do_4', 'Xuất hoá đơn đúng mặt hàng, đầy đủ giấy phép khi được yêu cầu thanh tra'],
];
const bieuTuong = k => h('svg', {class: 'si-bt', viewBox: '0 0 24 24', 'aria-hidden': 'true'}, (BIEU_TUONG[k] || []).map(([the, a]) => h(the, a)));
/* Ô nhập đóng khung: nhãn và chữ phụ ("Không bắt buộc") ở hàng trên, ô gõ ở hàng dưới. */
const oKhung = (nhan, o, them = {}) => h('label', {class: 'si-o2'}, [
  h('span', {class: 'si-o2-dau'}, [h('small', null, nhan), them.phu ? h('em', null, them.phu) : null]),
  h('span', {class: 'si-o2-than'}, [o])]);
const oChon = (on, chu, bam, them, bt) => h('button', Object.assign({type: 'button', class: 'si-o-chon' + (on ? ' on' : ''), 'aria-pressed': String(!!on), onClick: bam}, them),
  [bt ? bieuTuong(bt) : null, h('span', null, chu)]);
function gat(k, chu) {
  return h('button', {type: 'button', role: 'tab', class: SI.the === k ? 'on' : '', 'aria-selected': String(SI.the === k), 'data-si-the': k,
    onClick: () => { SI.the = k; SI.dn.loi = ''; SI.dk.loi = ''; }}, chu);
}

function veDangNhap() {
  const d = SI.dn;
  if (!SI.otp) return h('div', {class: 'si-dn', id: 'siDangNhap'}, [h('p', {class: 'si-goi-y'}, t('tv767_si_dn_tat', 'Đăng nhập bằng mã xác thực đang tạm tắt. Nhắn Zalo cho Sales để đặt hàng.'))]);
  return h('div', {class: 'si-dn', id: 'siDangNhap'}, [
    d.buoc === 'sdt'
      ? h('form', {onSubmit: e => { e.preventDefault(); guiMa(SI.kenhMa.zalo ? 'zalo' : 'whatsapp'); }}, [
        oKhung(t('tv767_si_dn_sdt', 'Số điện thoại đã đăng ký'), h('input', {type: 'tel', inputmode: 'tel', autocomplete: 'tel', name: 'si_dn_sdt', value: d.sdt,
          placeholder: t('bsi_dk_sdt_vd', '09xx xxx xxx'), onInput: e => { d.sdt = e.target.value; d.loi = ''; }})),
        h('p', {class: 'si-goi-y'}, t('bsi_dn_chu', 'Chỉ số đã được Sales mở đặt sỉ mới nhận mã. Không cần mật khẩu.')),
        /* v767: khách chọn nhận mã qua Zalo hay WhatsApp. v1188 (anh Việt 29/12/2026): hai nút cùng một kiểu, không logo kênh nào. */
        h('div', {class: 'si-hai-nut-ma'}, [
          SI.kenhMa.zalo ? h('button', {class: 'si-btn', type: 'submit', disabled: d.gui, 'data-si-gui-ma': 'zalo', onClick: e => { e.preventDefault(); guiMa('zalo'); }},
            h('span', null, d.gui && d.kenh === 'zalo' ? t('bsi_dang_gui', 'Đang gửi...') : t('tv767_nut_zalo', 'Nhận mã qua Zalo'))) : null,
          SI.kenhMa.whatsapp ? h('button', {class: 'si-btn', type: 'button', disabled: d.gui, 'data-si-gui-ma': 'whatsapp', onClick: () => guiMa('whatsapp')},
            h('span', null, d.gui && d.kenh === 'whatsapp' ? t('bsi_dang_gui', 'Đang gửi...') : t('tv767_nut_wa', 'Nhận mã qua WhatsApp'))) : null])])
      : h('form', {onSubmit: e => { e.preventDefault(); xacThuc(); }}, [
        oKhung(t('bsi_dn_ma', 'Mã xác thực 6 số'), h('input', {inputmode: 'numeric', autocomplete: 'one-time-code', maxlength: 6, name: 'si_dn_ma', value: d.ma,
          onInput: e => { d.ma = e.target.value; d.loi = ''; }})),
        h('button', {class: 'si-btn', type: 'submit', disabled: d.gui, 'data-si-xac-thuc': '1'}, d.gui ? t('bsi_dang_gui', 'Đang gửi...') : t('bsi_dn_xac_nhan', 'Xác nhận')),
        nut('si-btn2', t('bsi_dn_doi_so', 'Đổi số khác'), () => { d.buoc = 'sdt'; d.ma = ''; d.loi = ''; })]),
    d.loi ? h('p', {class: 'si-loi', role: 'alert', 'data-si-loi-dn': '1'}, d.loi) : null,
    h('p', {class: 'si-chuyen'}, [h('span', null, t('bsi_dn_chua_tk', 'Quán chưa có tài khoản?')), ' ',
      h('button', {type: 'button', class: 'si-lk', 'data-si-sang-dk': '1', onClick: () => { SI.the = 'dk'; SI.dk.nhu_cau = 'thu_banh'; d.loi = ''; }}, t('bsi769_nut_thu', 'Đăng ký thử bánh'))])]);
}

function veDangKy() {
  const d = SI.dk;
  const ncXong = d.xong_nc || d.nhu_cau;
  if (d.xong) return h('section', {class: 'si-the si-xong', id: 'siDangKyXong', role: 'status', 'data-si-xong': ncXong}, [
    h('p', {class: 'si-lbl'}, t('bsi_dk_da_nhan', 'Đã nhận đăng ký')),
    h('p', {'data-si-bang-da-gui': ncXong === 'bang_gia' && d.xong_bang ? '1' : '0'}, ncXong === 'thu_banh'
      ? t('bsi769_xong_thu', 'Chúng tôi đã nhận đăng ký. Sales sẽ nhắn Zalo để trao đổi mẫu bánh và lịch phù hợp.')
      /* v890 (anh Việt 17/12): bảng giá gửi ngay qua Zalo, Sales không phải làm gì. Zalo chưa gửi được thì như cũ. */
      : (d.xong_bang
        ? t('bsi890_xong_gia', 'Đã gửi bảng giá vào Zalo số {sdt}. Quý khách mở tin nhắn để xem và tải bảng giá.', {sdt: d.sdt.trim()})
        : t('bsi_dk_cam_on', 'Cảm ơn {ten}. Sales nhắn Zalo trong một ngày làm việc để gửi bảng giá và mở tài khoản.', {ten: d.ten_quan.trim()})))]);
  const o = (k, them) => h('input', Object.assign({value: d[k], name: 'si_dk_' + k, onInput: e => { d[k] = e.target.value; d.loi = ''; }}, them));
  const phu = t('bsi_khong_bat_buoc', 'Không bắt buộc');
  return h('form', {class: 'si-dk', id: 'siDangKy', onSubmit: e => { e.preventDefault(); guiDangKy(); }}, [
    /* v769 (#704): nhu cầu đứng đầu form, ghi vào phiếu để Sales biết quán muốn thử bánh hay chỉ xin giá. */
    h('div', {class: 'si-nhom'}, [h('p', {class: 'si-lbl'}, t('bsi769_nhom_nc', 'Quý khách cần')),
      h('div', {class: 'si-o-luoi', role: 'radiogroup', 'aria-label': t('bsi769_nhom_nc', 'Quý khách cần')},
        NHU_CAU.map(([k, kk, md]) => oChon(d.nhu_cau === k, t(kk, md), () => { d.nhu_cau = k; d.loi = ''; }, {'data-si-nc': k})))]),
    h('div', {class: 'si-nhom'}, [h('p', {class: 'si-lbl'}, t('bsi_nhom_quan', 'Về quán')),
      oKhung(t('bsi_dk_ten', 'Tên quán hoặc công ty'), o('ten_quan', {maxlength: 140, autocomplete: 'organization', placeholder: t('bsi_dk_ten_vd', 'Ví dụ: Café Lá Me')})),
      h('div', {class: 'si-o-luoi', role: 'radiogroup', 'aria-label': t('bsi_dk_loai', 'Loại hình')},
        LOAI_HINH.map(([k, kk, md]) => oChon(d.loai_hinh === k, t(kk, md), () => { d.loai_hinh = k; d.loi = ''; }, {'data-si-loai': k}, k)))]),
    h('div', {class: 'si-nhom'}, [h('p', {class: 'si-lbl'}, t('bsi_nhom_lien_he', 'Liên hệ')),
      oKhung(t('bsi_dk_sdt', 'Số Zalo'), o('sdt', {type: 'tel', inputmode: 'tel', autocomplete: 'tel', placeholder: t('bsi_dk_sdt_vd', '09xx xxx xxx')})),
      h('p', {class: 'si-goi-y'}, t('bsi_dk_sdt_goi_y', 'Dùng số này để đăng nhập sau này, không cần mật khẩu.'))]),
    h('div', {class: 'si-nhom'}, [h('p', {class: 'si-lbl'}, t('bsi_nhom_nhu_cau', 'Nhu cầu')),
      h('p', {class: 'si-goi-y'}, t('bsi_dk_luong', 'Dự kiến mỗi tuần')),
      h('div', {class: 'si-o-luoi ba', role: 'radiogroup', 'aria-label': t('bsi_dk_luong', 'Dự kiến mỗi tuần')},
        LUONG.map(([k, kk, md]) => oChon(d.luong === k, t(kk, md), () => { d.luong = k; d.loi = ''; }, {'data-si-luong': k}))),
      oKhung(t('bsi_dk_ghi_chu', 'Ghi chú'), h('textarea', {rows: 2, maxlength: 500, name: 'si_dk_ghi_chu', value: d.ghi_chu,
        placeholder: t('bsi_dk_ghi_chu_vd', 'Món quan tâm, giờ giao mong muốn'), onInput: e => { d.ghi_chu = e.target.value; }}), {phu})]),
    h('button', {class: 'si-btn', type: 'submit', disabled: d.gui, 'data-si-gui-dk': '1'}, d.gui ? t('bsi_dang_gui', 'Đang gửi...') : t('bsi_dk_gui', 'Gửi đăng ký')),
    d.loi ? h('p', {class: 'si-loi', role: 'alert', 'data-si-loi-dk': '1'}, d.loi) : null,
    h('p', {class: 'si-note'}, d.nhu_cau === 'thu_banh' ? t('bsi769_note_thu', 'Sales nhắn Zalo để trao đổi mẫu bánh và lịch phù hợp.')
      : t('bsi_dk_note', 'Sales nhắn Zalo trong một ngày làm việc, gửi bảng giá và mở tài khoản.'))]);
}

/* v769 (#704): nút ở đầu trang mở đúng thẻ rồi cuộn tới thẻ đó. */
function toiCua(the, nc) {
  SI.the = the; SI.dn.loi = ''; SI.dk.loi = '';
  if (nc) SI.dk.nhu_cau = nc;
  try {
    const c = document.getElementById('siCua');
    if (c && c.scrollIntoView) c.scrollIntoView({behavior: 'smooth', block: 'start'});
  } catch (e) { /* không có DOM */ }
}
/* Hai ảnh Marketing tải ở Biên tập web (nhóm Ảnh trên trang). Chưa tải ảnh nào thì không có khối ảnh. */
export const ANH_SI = [['anh_si_croissant', 'bsi769_anh_1', 'Croissant bơ Échiré'], ['anh_si_mat_cat', 'bsi769_anh_2', 'Mặt cắt croissant']];
export const BUOC_SI = [['bsi769_buoc_1', 'Thử bánh tại quán'], ['bsi769_buoc_2', 'Chọn món và nhận giá riêng'], ['bsi769_buoc_3', 'Đặt hàng từ tài khoản sỉ']];
function veMoDau() {
  const anh = ANH_SI.map(([ka, kc, md]) => [anhWeb(ka, ''), t(kc, md), ka]).filter(x => x[0]);
  return h('section', {class: 'si-mo-dau', id: 'siMoDau'}, [
    h('p', {class: 'si-ks'}, t('bsi_khach_si', 'Khách sỉ')),
    h('h1', {class: 'si-h1-mo'}, t('bsi769_h1', 'Croissant bơ Échiré cho quán cà phê')),
    h('p', {class: 'si-dan'}, t('bsi769_dan', 'Vỏ giòn, ruột tách lớp, thơm bơ Échiré AOP. Quý khách có thể đăng ký thử bánh trước khi chọn món cho quán.')),
    anh.length ? h('div', {class: 'si-anh-mo' + (anh.length === 1 ? ' mot' : ''), 'data-si-anh': String(anh.length)}, anh.map(([u, chu, ka]) =>
      h('figure', {'data-si-anh-khoa': ka}, [h('img', {src: u, alt: chu, width: 600, height: 750, loading: 'eager', decoding: 'async'}), h('figcaption', null, chu)]))) : null,
    h('ul', {class: 'si-buoc'}, BUOC_SI.map(([k, md]) => h('li', null, t(k, md)))),
    h('div', {class: 'si-nut-mo'}, [
      h('button', {type: 'button', class: 'si-btn', 'data-si-thu-banh': '1', onClick: () => toiCua('dk', 'thu_banh')}, t('bsi769_nut_thu', 'Đăng ký thử bánh')),
      h('button', {type: 'button', class: 'si-btn2', 'data-si-bang-gia': '1', onClick: () => toiCua('dk', 'bang_gia')}, t('bsi769_nut_gia', 'Nhận bảng giá'))])]);
}

function veNgoai() {
  return h('main', {class: 'wrap si-main si-ngoai', id: 'siNgoai'}, [
    /* v769 (#704): logo bên trái, nút Đăng nhập đặt sỉ bên phải cho khách cũ; phần mở đầu là croissant Échiré. */
    h('div', {class: 'si-dau'}, [
      h('a', {class: 'si-logo', href: '/'}, [h('img', {src: LOGO, alt: t('dat_banh_913466c0d', 'The Vagabond Pâtisserie'), width: 78, height: 32})]),
      h('button', {type: 'button', class: 'si-dn-dau', 'data-si-mo-dn': '1', onClick: () => toiCua('dn')}, t('bsi769_mo_dn', 'Đăng nhập đặt sỉ'))]),
    veMoDau(),
    h('section', {class: 'si-cua', id: 'siCua'}, [
      h('div', {class: 'si-gat', role: 'tablist'}, [gat('dn', t('bsi_the_dn', 'Đã có tài khoản')), gat('dk', t('bsi769_the_dk', 'Quán mới đăng ký'))]),
      SI.the === 'dn' ? veDangNhap() : veDangKy()]),
    h('section', {class: 'si-vi-sao'}, [h('p', {class: 'si-lbl'}, t('bsi_vi_sao', 'Vì sao chọn Vagabond')),
      h('ol', {class: 'si-ly-do'}, LY_DO_SI.map(([k, md], i) => h('li', null, [h('b', null, '0' + (i + 1)), h('span', null, t(k, md))])))]),
    h('div', {class: 'si-hoi'}, [h('span', null, t('bsi_hoi_them', 'Cần hỏi thêm?')),
      h('a', {class: 'si-zalo', href: zaloTiem(), target: '_blank', rel: 'noopener noreferrer'}, [h('img', {src: ZALO_ANH, alt: '', width: 30, height: 30}), h('span', null, t('nut_zalo', 'Zalo'))])])]);
}

/* v1248 (Minh Vũ xin, anh Việt duyệt 30/12/2026): màn sau đăng nhập dàn hết bề ngang như trang đặt bánh.
   Đầu màn, tiêu đề mục, lưới món dùng lớp chung ở banh/khoi-chung.css; hai cột chỉ mở ở máy tính. */
const muc = (chu, so) => h('div', {class: 'sec'}, [so ? h('span', {class: 'n'}, so) : null, h('h2', null, [h('span', null, chu)]), h('i', {class: 'rule'})]);
const dauMan = (ten, phu, them) => h('section', {class: 'hero si-hero'}, [h('h1', {class: 'h1 si-h1'}, [ten, h('em', null, phu)]), them || null]);
const haiCot = (trai, phai, lop = '') => h('div', {class: 'si-chia' + lop}, [h('div', {class: 'si-cot'}, trai), h('div', {class: 'si-cot'}, phai)]);

/* ---------------- (2) đặt hàng ---------------- */
function theMon(m) {
  const sl = SI.sl[m.ma] || 0, gia = giaSl(m, sl);
  return h('div', {class: ['card', 'si-mon', {co: sl > 0}], key: m.ma, 'data-si-mon': m.ma}, [
    h('div', {class: 'ph'}, [h(AnhMon, {src: anToan(m.anh) ? m.anh : '', alt: ''})]),
    h('div', {class: 'c-body'}, [h('div', {class: 'c-name'}, m.ten),
      h('div', {class: 'c-price'}, [m.dvt ? m.dvt + ' · ' : '', h('b', null, tienVN(gia))]),
      /* v890: món có mức theo số cái thì ghi các mức; mức đang được tính sáng lên. */
      mucKhac(m).length ? h('div', {class: 'c-sizes', 'data-si-muc': m.ma}, mucKhac(m).map(x => h('i', {class: ['sz', {has: sl >= x.tu && gia === x.gia}]},
        t('bsi890_muc', 'Từ {so} cái {gia}', {so: x.tu, gia: tienVN(x.gia)})))) : null]),
    h('span', {class: 'si-qty'}, [
      nut('', [h(BieuTuong, {ten: 'tru'})], () => cong(m.ma, -1), {'aria-label': t('bsi_bot', 'Bớt một'), 'data-si-tru': m.ma, disabled: !(sl > 0)}),
      h('input', {inputmode: 'numeric', 'aria-label': t('bsi_so_luong', 'Số lượng'), value: String(sl), 'data-si-sl': m.ma, onInput: e => datSl(m.ma, e.target.value)}),
      nut('', [h(BieuTuong, {ten: 'cong'})], () => cong(m.ma, 1), {'aria-label': t('bsi_them', 'Thêm một'), 'data-si-cong': m.ma})])]);
}
/* v1255: dòng Phí giao và câu điều khoản trong Tóm tắt đơn. */
function chuPhi(p) {
  return p.tt === 'mien_phi' ? t('bsi1255_mien_phi', 'Miễn phí') : p.tt === 'co_phi' ? tienVN(p.phi) : p.tt === 'dang' ? t('bsi1255_dang_tinh', 'Đang tính...')
    : p.tt === 'cho_dia_chi' ? t('bsi1255_cho_dia_chi', 'Điền địa chỉ để xem phí') : t('bsi1255_sales_bao', 'Sales báo phí sau');
}
function cauPhi(p) {
  if (p.nguong === null || p.tt === 'mien_phi') return null;
  return p.tt ? t('bsi1255_con_thieu', 'Đặt thêm {thieu} để được miễn phí giao hàng (đơn từ {muc}).', {thieu: tienVN(p.thieu), muc: tienVN(p.nguong)})
    : t('bsi1255_dieu_khoan', 'Đơn từ {muc} được miễn phí giao hàng. Đơn dưới mức này tính phí giao theo quãng đường.', {muc: tienVN(p.nguong)});
}
function veDat() {
  const toi = SI.toi, mon = toi.mon || [], tt = tamTinh(), phi = phiDon(), ngay = dsNgay(toi.ngay_som, toi.hom_nay);
  if (!mon.length) return h('main', {class: 'wrap si-main', id: 'siDat'}, [
    dauMan(toi.ten, t('bsi_khach_si', 'Khách sỉ')),
    h('p', {class: 'si-the', 'data-si-rong': '1'}, t('bsi_chua_gia', 'Sales chưa mở giá món nào cho quý khách. Nhắn Zalo cho chúng tôi để Sales gửi bảng giá.'))]);
  const dt = toi.don_truoc, choCk = donChoChuyen();
  return h('main', {class: 'wrap si-main', id: 'siDat'}, [
    dauMan(toi.ten, toi.cuoi_ky ? t('bsi_cuoi_ky', 'Khách sỉ, trả cuối kỳ {so} ngày', {so: toi.ky_no}) : t('bsi_tra_truoc', 'Khách sỉ, chuyển khoản trước khi giao'),
      h('div', {class: 'si-hero-phu'}, [
        choCk.length ? h('p', {class: 'si-note si-bao', role: 'status', 'data-si-nhac-cho-tt': '1'}, [
          choCk.length > 1 ? t('bsi_nhac_cho_ck_n', '{so} đơn đang chờ chuyển khoản.', {so: choCk.length}) : t('bsi_nhac_cho_ck', 'Đơn {ma} đang chờ chuyển khoản.', {ma: choCk[0].ma}),
          ' ', h('a', {href: '#', onClick: e => { e.preventDefault(); sangMan('tai_khoan'); }}, t('bsi_xem_ma_qr', 'Xem mã QR'))]) : null,
        dt && (dt.dong || []).length ? nut('si-btn2', t('bsi_dat_lai', 'Đặt lại như đơn {ngay}', {ngay: dm(dt.ngay)}), datLai, {'data-si-dat-lai': '1'}) : null,
        SI.bao ? h('p', {class: 'si-note si-bao', role: 'status'}, SI.bao) : null])),
    muc(t('bsi770_ngay_muon', 'Ngày muốn nhận'), 'A'),
    /* v1188 (anh Việt 29/12/2026): đúng hàng ngày cuộn ngang của màn Đặt bánh trước. */
    h(RailCuon, {idRail: 'siNgay'}, () => ngay.map(n => h('button', {type: 'button', key: n.iso, class: ['day', {on: SI.ngay === n.iso}], 'aria-pressed': String(SI.ngay === n.iso),
      'data-si-ngay': n.iso, onClick: () => chonNgay(n.iso)}, [h('span', null, n.ten), h('b', null, n.ngay)]))),
    h('div', {class: 'si-ngay-khac'}, [
      oKhung(t('bsi_ngay_khac', 'Ngày khác'), h('input', {type: 'date', min: toi.ngay_som, value: ngay.some(n => n.iso === SI.ngay) ? '' : SI.ngay, name: 'si_ngay',
        onInput: e => chonNgay(e.target.value)})),
      h('div', {class: 'note'}, [h('p', null, t('bsi_ngay_note', 'Giao sớm nhất sau {so} ngày kể từ ngày đặt.', {so: toi.so_ngay})),
        h('p', {'data-si-ngay-note': '1'}, t('bsi770_ngay_note', 'Sales xem lịch Bếp rồi xác nhận ngày giao. Quý khách theo dõi trong Tài khoản.'))])]),
    muc(t('bsi1244_chon_banh', 'Chọn bánh'), 'B'),
    h('div', {class: 'grid si-luoi'}, mon.map(theMon)),
    haiCot([
      muc(t('bsi1102_noi_giao', 'Nơi giao'), 'C'),
      /* v1188 (anh Việt 29/12/2026): phường tách riêng, dùng đúng ô Phường giao của màn Thông tin đơn hàng. */
      h(OPhuong, {kho: PHUONG, co: SI.oPh, coBang: PHUONG.dsPhuong().length > 0}),
      nhanO(t('dat_banh_c67579097', 'Địa chỉ chi tiết'), h('textarea', {rows: 2, maxlength: 500, name: 'si_dia_chi', autocomplete: 'street-address', placeholder: t('bsi1188_dia_chi_vd', 'Số nhà, tên đường'), value: SI.giao.dia_chi, onInput: e => { SI.giao.dia_chi = e.target.value; SI.loi = ''; }})),
      h('div', {class: 'si-hai-o'}, [
        nhanO(t('bsi1102_nguoi_nhan', 'Người nhận (không bắt buộc)'), h('input', {maxlength: 140, name: 'si_nguoi_nhan', autocomplete: 'name', value: SI.giao.nguoi_nhan, onInput: e => { SI.giao.nguoi_nhan = e.target.value; }})),
        nhanO(t('bsi1102_sdt_nhan', 'Số điện thoại người nhận (không bắt buộc)'), h('input', {type: 'tel', inputmode: 'tel', maxlength: 20, name: 'si_sdt_nhan', autocomplete: 'tel', value: SI.giao.sdt_nhan, onInput: e => { SI.giao.sdt_nhan = e.target.value; SI.loi = ''; }}))]),
      h('p', {class: 'si-note'}, t('bsi1102_nho', 'Địa chỉ được lưu cho các đơn sau.')),
      nhanO(t('bsi_ghi_chu', 'Ghi chú cho đơn (không bắt buộc)'), h('textarea', {rows: 2, maxlength: 500, name: 'si_ghi_chu', value: SI.ghiChu, onInput: e => { SI.ghiChu = e.target.value; }}))], [
      muc(t('bsi1244_tom_tat', 'Tóm tắt đơn'), 'D'),
      h('div', {class: 'si-sum', 'data-si-tong': '1'}, [
        h('div', null, [h('span', null, t('bsi_so_cai', '{so} cái, {mon} món', {so: tt.so_cai, mon: tt.so_mon})), h('span', null, tienVN(tt.tong))]),
        phi.tt ? h('div', {'data-si-phi': phi.tt}, [h('span', null, t('bsi1255_phi_giao', 'Phí giao')), h('span', null, chuPhi(phi))]) : null,
        h('div', null, [h('span', null, t('bsi770_ngay_muon', 'Ngày muốn nhận')), h('span', null, SI.ngay ? thu(SI.ngay) + ' ' + dm(SI.ngay) : '')]),
        h('div', {class: 't'}, [h('span', null, t('bsi_tong_tam', 'Tạm tính (đã gồm VAT)')), h('b', {'data-si-tam': '1'}, tienVN(tt.tong + phi.phi))]),
        h('div', null, [h('span', null, t('bsi_thanh_toan', 'Thanh toán')), h('span', null, toi.cuoi_ky ? t('bsi_tt_cuoi_ky', 'Cuối kỳ ({so} ngày)', {so: toi.ky_no}) : t('bsi_tt_truoc', 'Chuyển khoản qua QR sau khi đặt'))])]),
      cauPhi(phi) ? h('p', {class: 'si-note', 'data-si-dieu-khoan': '1'}, cauPhi(phi)) : null,
      h('button', {class: 'si-btn', type: 'button', disabled: SI.dangGui, 'data-si-gui': '1', onClick: guiDon},
        SI.dangGui ? t('bsi_dang_gui', 'Đang gửi...') : t('bsi1188_gui_don', 'Gửi đơn')),
      SI.loi ? h('p', {class: 'si-loi', role: 'alert', 'data-si-loi': '1'}, SI.loi) : null,
      h('p', {class: 'si-note'}, t('bsi_vat_note', 'Giá đã gồm VAT. Hoá đơn VAT tách thuế theo từng món, xuất theo mã số thuế của quán.'))], ' si-chia-dat')]);
}

function veQr(q, nhan) {
  return h('div', {class: 'si-qr'}, [
    q.anh ? h('img', {src: q.anh, alt: nhan, width: 220, height: 220}) : h('p', {class: 'si-loi'}, t('bsi_qr_khong_ve', 'Không vẽ được mã QR. Chuyển tay theo thông tin bên dưới.')),
    h('dl', {class: 'si-ck'}, [
      h('dt', null, t('bsi_so_tien', 'Số tiền')), h('dd', {'data-si-qr-tien': '1'}, tienVN(q.so_tien)),
      h('dt', null, t('bsi_noi_dung', 'Nội dung chuyển khoản')), h('dd', {'data-si-qr-nd': '1'}, q.noi_dung),
      h('dt', null, t('bsi_ngan_hang', 'Ngân hàng')), h('dd', null, q.ngan_hang),
      h('dt', null, t('bsi_so_tk', 'Số tài khoản')), h('dd', null, q.stk),
      h('dt', null, t('bsi_ten_tk', 'Tên tài khoản')), h('dd', null, q.ten_tk)])]);
}

function veXong() {
  const k = SI.kq, cho = SI.trangThai === 'cho_tt';
  return h('main', {class: 'wrap si-main', id: 'siXong'}, [
    h('div', {class: 'meta'}, [h('span', null, t('bsi_ma_don', 'Mã đơn {ma}', {ma: k.ma})), h('span', null, t('bsi770_muon_ngay', 'Muốn nhận {ngay}', {ngay: dm(k.ngay_muon || k.ngay)}))]),
    haiCot([
      h('p', {class: 'si-tt ' + (cho || k.cu ? 'cho' : 'ok'), role: 'status', 'data-si-tt': SI.trangThai},
        k.cu ? t('bsi1256_dang_cap_nhat', 'Số tiền của đơn vừa thay đổi. Mã QR mới đang được cập nhật, Quý khách vui lòng chờ trong giây lát.') : cho ? t('bsi_cho_tt', 'Đơn đã nhận. Chuyển khoản theo mã QR để giữ đơn, trang tự cập nhật khi tiền về.')
          : (k.tra_truoc ? t('bsi_da_tt', 'Đã nhận tiền. Sales xác nhận ngày giao với quý khách.') : t('bsi_da_nhan_no', 'Đơn đã nhận, thanh toán cuối kỳ. Sales xác nhận ngày giao với quý khách.'))),
      k.cu ? nut('si-btn2', t('bsi1256_thu_lai', 'Cập nhật lại'), () => moLaiTrang(), {'data-si-cap-nhat': '1'}) : cho && k.qr ? veQr(k.qr, t('bsi_qr_alt', 'Mã QR chuyển khoản đơn sỉ')) : null], [
      k.cu ? null : h('div', {class: 'si-sum'}, [
        ...(k.dong || []).map(d => h('div', null, [h('span', null, d.ten + ' x ' + d.sl), h('span', null, tienVN(d.tien))])),
        k.phi_tt ? h('div', {'data-si-kq-phi': k.phi_tt}, [h('span', null, t('bsi1255_phi_giao', 'Phí giao')), h('span', null, chuPhi({tt: k.phi_tt, phi: k.phi_giao}))]) : null,
        h('div', null, [h('span', null, k.phi_giao ? t('bsi1255_chua_vat', 'Tiền hàng và phí giao chưa VAT') : t('bsi_chua_vat', 'Tiền hàng chưa VAT')), h('span', null, tienVN(k.chua_vat))]),
        h('div', null, [h('span', null, t('bsi_vat', 'VAT')), h('span', {'data-si-vat': '1'}, tienVN(k.vat))]),
        h('div', {class: 't'}, [h('span', null, t('bsi_tong_don', 'Tổng đơn (đã gồm VAT)')), h('b', {'data-si-kq-tong': '1'}, tienVN(k.tong))])]),
      nut('si-btn2', t('bsi_ve_dat', 'Đặt đơn khác'), () => sangMan('dat'), {'data-si-ve-dat': '1'}),
      nut('si-btn2', t('bsi_xem_tk', 'Xem tài khoản'), () => sangMan('tai_khoan'))])]);
}

/* ---------------- (3) tài khoản ---------------- */
/* Codex #531 f4: đơn trả trước chưa chuyển tiền, mỗi đơn một nút mở lại QR. */
function dongChoChuyen(d) {
  return h('tr', {'data-si-cho-tt': d.ma}, [h('td', {class: 'n'}, [thu(d.ngay) + ' ' + dm(d.ngay) + ' · ' + d.ma,
    h('small', null, t('bsi_dong_cho_ck', '{so} cái, cần chuyển {tien}', {so: d.so_cai, tien: tienVN(d.con_lai)}))]),
  h('td', {class: 'p'}, [h('button', {class: 'si-btn2', type: 'button', disabled: !!SI.dangQrDon, 'data-si-qr-don': d.ma,
    onClick: () => moQrDon(d.ma)}, SI.dangQrDon === d.ma ? t('bsi_dang_tao', 'Đang tạo mã...') : t('bsi_tt_qr', 'Thanh toán qua QR'))])]);
}
/* v770: đơn xếp theo ngày đang hẹn; chưa chốt thì ghi trạng thái lịch (máy chủ trả chữ). */
function dongDon(d) {
  const n = d.ngay_hen || d.ngay, chot = !d.lich || d.lich === 'da_chot' || d.trang_thai === 'da_giao' || d.trang_thai === 'da_huy';
  return h('tr', {'data-si-don': d.ma}, [h('td', {class: 'n'}, [thu(n) + ' ' + dm(n) + ' · ' + d.ma,
    h('small', {'data-si-lich': d.lich || ''}, t('bsi_dong_don', '{so} cái, {tt}', {so: d.so_cai, tt: chot ? d.nhan : d.lich_khach}))]), h('td', {class: 'p'}, tienVN(d.tong))]);
}
/* v770 (#704 đợt 2): Sales đề xuất ngày khác ngày khách muốn, khách đồng ý ngay
   trong tài khoản, không đặt lại đơn. Gửi kèm đúng ngày đang thấy. */
function dongDongY(d) {
  const dang = SI.dangDongY === d.ma;
  return h('div', {class: 'si-the', 'data-si-dong-y': d.ma}, [
    h('p', {class: 'si-note'}, [h('b', null, d.ma), ' · ', t('bsi770_de_xuat_dong', 'Quý khách muốn nhận {muon}. Sales đề xuất giao {ngay}.',
      {muon: thu(d.ngay_muon) + ' ' + dm(d.ngay_muon), ngay: thu(d.ngay_xn) + ' ' + dm(d.ngay_xn)})]),
    h('button', {class: 'si-btn', type: 'button', disabled: !!SI.dangDongY, 'data-si-dong-y-nut': d.ma, onClick: () => dongYLich(d.ma, d.ngay_xn)},
      dang ? t('bsi_dang_gui', 'Đang gửi...') : t('bsi770_dong_y', 'Đồng ý giao {ngay}', {ngay: thu(d.ngay_xn) + ' ' + dm(d.ngay_xn)})),
    h('p', {class: 'si-note'}, t('bsi770_dong_y_note', 'Ngày này chưa hợp, nhắn Zalo cho chúng tôi để đổi.'))]);
}
function veTaiKhoan() {
  const toi = SI.toi, no = toi.no;
  const khoiNo = toi.cuoi_ky && no ? [
    muc(t('bsi_cong_no', 'Công nợ')),
    h('p', {class: 'si-note'}, t('bsi_ky', 'Kỳ {so} ngày', {so: toi.ky_no})),
    h('div', {class: 'h1 si-h1 si-so', 'data-si-no': '1'}, [tienVN(no.tong),
      h('em', null, no.tong > 0 ? (no.han_gan ? t('bsi_han_gan', 'Còn phải trả, hạn gần nhất {ngay}', {ngay: dm(no.han_gan)}) : t('bsi_con_tra', 'Còn phải trả')) : t('bsi_het_no', 'Không còn hoá đơn chưa trả'))]),
    no.so_qua_han ? h('p', {class: 'si-loi'}, t('bsi_qua_han', '{so} hoá đơn đã quá hạn.', {so: no.so_qua_han})) : null,
    no.tong > 0 ? h('button', {class: 'si-btn', type: 'button', disabled: SI.dangQr, 'data-si-qr-no': '1', onClick: moQrNo},
      SI.dangQr ? t('bsi_dang_tao', 'Đang tạo mã...') : t('bsi_tt_qr', 'Thanh toán qua QR')) : null,
    SI.loiQr ? h('p', {class: 'si-loi', role: 'alert'}, SI.loiQr) : null,
    ...(SI.qrNo || []).map(p => h('div', {class: 'si-the', 'data-si-phieu': p.ma_phieu}, [
      h('p', {class: 'si-note'}, t('bsi_phieu_no', 'Phiếu {ma}: {so} hoá đơn, còn {tien}', {ma: p.ma_phieu, so: (p.hoa_don || []).length, tien: tienVN(p.con_thieu)})),
      veQr(p.qr || {}, t('bsi_qr_no_alt', 'Mã QR thanh toán công nợ'))])),
    (no.dong || []).length ? muc(t('bsi_hd_chua_tra', 'Hoá đơn chưa trả')) : null,
    (no.dong || []).length ? h('table', {class: 'si-tbl'}, [h('tbody', null, no.dong.slice(0, 30).map(d => h('tr', {'data-si-hd': d.hoa_don}, [
      h('td', {class: 'n'}, [d.hoa_don, h('small', {class: d.han && d.han < toi.hom_nay ? 'amber' : ''}, d.han ? t('bsi_han', 'Hạn {ngay}', {ngay: dm(d.han)}) : '')]),
      h('td', {class: 'p'}, d.phieu ? t('bsi_trong_phieu', 'trong phiếu {ma}', {ma: d.phieu}) : tienVN(d.tien))])))]) : null,
    /* Codex #531 v8: bảng chỉ vẽ 30 dòng, tổng và QR tính đủ: nói rõ phần không hiện. */
    (no.dong || []).length > 30 ? h('p', {class: 'si-note', 'data-si-hd-con': '1'}, t('bsi_hd_con', 'Còn {so} hoá đơn nữa không hiện ở đây, đã tính trong tổng và mã QR.', {so: no.dong.length - 30})) : null] : [];
  const choCk = donChoChuyen(), choDy = donChoDongY();
  const sapGiao = [muc(t('bsi_sap_giao', 'Đơn sắp giao')),
    (toi.sap_giao || []).length ? h('table', {class: 'si-tbl'}, [h('tbody', null, toi.sap_giao.map(dongDon))]) : h('p', {class: 'si-note'}, t('bsi_chua_don', 'Chưa có đơn nào sắp giao.'))];
  const lichSu = [muc(t('bsi_lich_su', 'Lịch sử đơn')),
    (toi.lich_su || []).length ? h('table', {class: 'si-tbl'}, [h('tbody', null, toi.lich_su.map(dongDon))]) : h('p', {class: 'si-note'}, t('bsi_chua_lich_su', 'Chưa có đơn đã giao.'))];
  const canLam = [
    choDy.length ? muc(t('bsi770_de_xuat', 'Sales đề xuất ngày giao mới')) : null,
    ...choDy.map(dongDongY),
    SI.loiDongY ? h('p', {class: 'si-loi', role: 'alert', 'data-si-loi-dong-y': '1'}, SI.loiDongY) : null,
    choCk.length ? muc(t('bsi_cho_ck', 'Đơn chờ chuyển khoản')) : null,
    choCk.length ? h('table', {class: 'si-tbl'}, [h('tbody', null, choCk.map(dongChoChuyen))]) : null,
    SI.loiQrDon ? h('p', {class: 'si-loi', role: 'alert', 'data-si-loi-qr-don': '1'}, SI.loiQrDon) : null,
    ...khoiNo];
  /* v1248: việc quán cần làm (đồng ý ngày, chuyển khoản, công nợ) bên trái, đơn bên phải; không có việc gì thì
     đơn sắp giao bên trái, lịch sử bên phải để không bỏ trống nửa màn. */
  const coViec = canLam.some(Boolean);
  return h('main', {class: 'wrap si-main', id: 'siTaiKhoan'}, [
    dauMan(toi.ten, t('bsi_tai_khoan', 'Tài khoản khách sỉ')),
    coViec ? haiCot(canLam, [...sapGiao, ...lichSu]) : haiCot(sapGiao, lichSu),
    h('div', {class: 'si-cuoi'}, [nut('si-btn2', t('bsi_thoat', 'Đăng xuất'), thoat, {'data-si-thoat': '1'}),
      h('p', {class: 'si-note'}, t('bsi_hd_note', 'Hoá đơn VAT gửi qua email kế toán của quán. Cần bản in, nhắn Zalo cho chúng tôi.'))])]);
}

export const TrangSi = {
  name: 'TrangSi',
  render() {
    let than;
    if (SI.man === 'cho') than = h('main', {class: 'wrap si-main'}, [h('p', {class: 'si-note', role: 'status'}, t('bsi_dang_tai', 'Đang tải...'))]);
    else if (SI.man === 'xong' && SI.kq) than = veXong();
    else if (SI.toi && SI.man === 'tai_khoan') than = veTaiKhoan();
    else if (SI.toi) than = veDat();
    else than = veNgoai();
    return h('div', {class: 'si'}, [dauTrang(), than,
      /* v1188: chân trang của trang đặt bánh, thay dòng "Về trang đặt bánh · Zalo". */
      h(ChanTrang, {si: true, kho: {S: {cauHinh: SI.cauHinh}}})]);
  }
};

export function khoiDong(goc = '#app') {
  try { document.title = t('bsi_title', 'Bánh sỉ cho quán - The Vagabond Pâtisserie'); } catch (e) { /* không có DOM */ }
  /* v715: máy chủ đã in sẵn màn hợp tác công khai (in_san_web.html_banh_si) thì dựng ngay
     màn đó với đúng nhãn đã in, không qua dòng "Đang tải..."; khách sỉ đã đăng nhập vẫn
     được chuyển sang màn đặt hàng khi máy chủ trả lời. */
  const moi = docMoi(document);
  if (moi && moi.si) { apMoi(moi); SI.man = 'ngoai'; if (Array.isArray(moi.chinh_sach)) SI.cauHinh = {chinh_sach: moi.chinh_sach}; }
  napNoiDung(window);
  khoiDongKho();
  document.addEventListener('visibilitychange', () => { if (!document.hidden) moLaiTrang(); });
  return createApp(TrangSi).mount(goc);
}
