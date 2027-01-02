/* Ca kiểm HÀNH VI v630: trang Bánh sỉ (/banh-si) bản Vue (mẫu m2 anh Việt
   duyệt 02/11/2026).

   Chạy THẬT kho (web_vue/si/kho-si.js) và thành phần (web_vue/si/app.js) với
   Vue thật (bản ESM trong repo). Mạng, đồng hồ, hẹn giờ là bản giả ghi vết,
   trả ĐÚNG hình dạng của banh_si.toi / dat / qr_no. Mỗi ca bấm đúng chuỗi
   thao tác của khách, không gọi thêm hàm "cho chắc".

   Chạy: node vagabond/khung/kiem_thu/hanh_vi/banh_si_630.mjs */
import {readFileSync} from 'node:fs';
import {fileURLToPath} from 'node:url';
import path from 'node:path';
import {ND} from '../../../public/web_vue/kho/chu.js';
import {SI, PHUONG, datMoiTruong, khoiDong, dsNgay, tamTinh, napToi, thoat, moLaiTrang} from '../../../public/web_vue/si/kho-si.js';
import {TrangSi} from '../../../public/web_vue/si/app.js';

const GOC = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..', '..', '..', '..');
let dat = 0, hong = 0;
const loi = [];
async function ca(ten, ham) {
  try { await ham(); dat++; } catch (e) { hong++; loi.push(ten + '\n      ' + (e && e.stack ? e.stack.split('\n').slice(0, 3).join('\n      ') : e)); }
}
function la(ten, co, can) { const a = JSON.stringify(co), b = JSON.stringify(can); if (a !== b) throw new Error(ten + ': được ' + a + ', cần ' + b); }
function dung(ten, x) { if (!x) throw new Error(ten); }

function cay(v) {
  if (v == null || v === false) return null;
  if (Array.isArray(v)) return v.map(cay).filter(Boolean);
  if (typeof v !== 'object') return String(v);
  /* v1188: ô Phường giao và chân trang là thành phần của trang đặt bánh (có ca riêng), ở đây chỉ giữ tên và props;
     hàng ngày vẽ thật các nút nằm trong. */
  if (['OPhuong', 'ChanTrang'].includes(v.type.name)) return {the: v.type.name, props: v.props || {}, con: []};
  if (v.type.name === 'RailCuon') return {the: 'RailCuon', props: v.props || {}, con: cay(v.children.default())};
  if (typeof v.type === 'object' && v.type.render) return cay(v.type.render.call(Object.assign({}, v.props || {})));
  const con = typeof v.children === 'string' ? [v.children] : cay(v.children || []);
  return {the: typeof v.type === 'string' ? v.type : '', props: v.props || {}, con};
}
const chu = n => (n == null ? '' : typeof n === 'string' ? n : Array.isArray(n) ? n.map(chu).join('') : chu(n.con));
function tim(n, dk, ra = []) {
  if (!n || typeof n === 'string') return ra;
  if (Array.isArray(n)) { n.forEach(x => tim(x, dk, ra)); return ra; }
  if (dk(n)) ra.push(n);
  tim(n.con, dk, ra);
  return ra;
}
const co = (k, v) => n => n.props && Object.prototype.hasOwnProperty.call(n.props, k) && (v === undefined || n.props[k] === v);
const mot = (goc, dk, ten) => { const ds = tim(goc, dk); if (ds.length !== 1) throw new Error('cần đúng một ' + ten + ', thấy ' + ds.length); return ds[0]; };
const ve = () => cay(TrangSi.render.call({}));
const cho = () => new Promise(r => setTimeout(r, 0));

let VET = [], HEN = [], TRA = {};
datMoiTruong({
  homNay: () => '2026-11-02',
  uuid: () => '123e4567-e89b-42d3-a456-426614174000',
  hen: (f, ms) => { HEN.push({f, ms}); return HEN.length; },
  huyHen: id => { if (HEN[id - 1]) HEN[id - 1].huy = true; },
  ghi: async (p, than) => { VET.push([p, JSON.parse(JSON.stringify(than))]); const f = TRA[p]; return typeof f === 'function' ? f(than) : f; },
  doc: async p => { VET.push([p, null]); const f = TRA[p]; return typeof f === 'function' ? f() : f; }
});

const TOI = () => ({giao: {dia_chi: '12 Đường Thử, Phường Mẫu', nguoi_nhan: 'Quầy bar', sdt_nhan: '0900000111'}, ok: 1, ten: 'Café Lá Me', cuoi_ky: 1, ky_no: 15, hom_nay: '2026-11-02', ngay_som: '2026-11-05', so_ngay: 3,
  mon: [{ma: 'BANU00001', ten: 'Croissant bơ', gia: 28000, anh: '/files/cr.jpg', dvt: 'Cái', nhom: 'Bánh mì'},
    {ma: 'BANU00002', ten: 'Pain au chocolat', gia: 32000, anh: '', dvt: 'Cái', nhom: 'Bánh mì'}],
  sap_giao: [{ma: 'BSI26100007', ngay: '2026-11-03', so_cai: 50, nhan: 'Chờ giao', tong: 1500000, trang_thai: 'cho_giao'}],
  lich_su: [{ma: 'BSI26100003', ngay: '2026-10-31', so_cai: 74, nhan: 'Đã giao', tong: 2064960, trang_thai: 'da_giao'}],
  don_truoc: {ma: 'BSI26100003', ngay: '2026-10-31', dong: [{ma: 'BANU00001', sl: 30}], bo: 1},
  no: {tong: 6194880, han_gan: '2026-11-10', so_qua_han: 0, dong: [
    {hoa_don: 'HDB-1', ngay: '2026-10-26', tien: 2064960, han: '2026-11-10'}, {hoa_don: 'HDB-2', ngay: '2026-10-29', tien: 2064960, han: '2026-11-13'}]}});

const PH = [{ma: 'M1', ten: 'Phường Mẫu', quan_cu: 'Quận 1', cu: ['Phường Cũ'], loai: ''}, {ma: 'M2', ten: 'Phường Hai', quan_cu: 'Quận 3', cu: [], loai: 'mot_phan'}];
async function moi(toi) {
  VET = []; HEN = [];
  ND.nhan = {}; ND.daTai = true; ND.xemThu = false;
  Object.assign(SI.oPh, {phuong: '', phTim: '', phMo: false, goc: null}); SI.cauHinh = {};
  Object.assign(SI, {giao: {dia_chi: '', nguoi_nhan: '', sdt_nhan: ''}, man: 'cho', otp: 1, toi: null, ngay: '', sl: {}, ghiChu: '', dangGui: false, loi: '', maLan: '', bao: '', kq: null,
    phi: {khoa: '', so: null, dang: false}, trangThai: '', lanHoi: 0, henHoi: null, qrNo: null, dangQr: false, loiQr: '', dangQrDon: '', loiQrDon: ''});
  SI.dk = {nhu_cau: 'thu_banh', ten_quan: '', sdt: '', loai_hinh: '', luong: '', ghi_chu: '', gui: false, xong: '', xong_nc: '', loi: '', maLan: ''};
  SI.the = 'dk';
  SI.dn = {mo: false, sdt: '', ma: '', buoc: 'sdt', gui: false, loi: '', song: 0};
  TRA = {'vagabond.don_web.cau_hinh_web': {phuong: PH}, 'vagabond.banh_si.san_sang': {otp: 1, so_ngay: 3}, 'vagabond.banh_si.toi': toi || {ok: 0, ly_do: 'chua_dang_nhap'}};
  await khoiDong();
}

await ca('người ngoài (v722 phương án H, v769): KHÔNG hiện giá, không thanh đầu trang; thẻ mở sẵn Quán mới đăng ký, gạt sang Đã có tài khoản là ô số Zalo; bốn lý do mới', async () => {
  await moi();
  const c = ve();
  la('màn ngoài', SI.man, 'ngoai');
  dung('có form', tim(c, co('id', 'siDangKy')).length === 1);
  dung('không có số tiền nào', !/[0-9][0-9.]* ?đ\b/.test(chu(c)));
  dung('không có bảng món', tim(c, co('data-si-mon')).length === 0);
  la('không thanh đầu trang khi chưa đăng nhập', tim(c, x => x.the === 'header').length, 0);
  la('nút gạt', tim(c, co('data-si-the')).map(n => [n.props['data-si-the'], chu(n), n.props['aria-selected']]),
    [['dn', 'Đã có tài khoản', 'false'], ['dk', 'Quán mới đăng ký', 'true']]);
  la('bốn lý do', tim(tim(c, x => x.the === 'ol'), x => x.the === 'li').map(n => chu(n).replace(/\u00a0/g, ' ')), ['01Bánh chất lượng với tiêu chuẩn khắt khe', '02Nguyên liệu tuyển lựa từ các vùng tốt nhất trên thế giới',
    '03Quảng cáo kéo khách cùng The Vagabond trên mọi nền tảng', '04Xuất hoá đơn đúng mặt hàng, đầy đủ giấy phép khi được yêu cầu thanh tra']);
  la('bốn ô loại hình có biểu tượng', tim(c, co('data-si-loai')).map(n => [n.props['data-si-loai'], tim(n, x => x.the === 'svg').length]),
    [['cafe', 1], ['khach_san', 1], ['nha_hang', 1], ['khac', 1]]);
  dung('không mời gọi điện', !/[Gg]ọi Sales|gọi lại|tel:/.test(chu(c)));
  mot(c, co('data-si-the', 'dn'), 'nấc Đã có tài khoản').props.onClick();
  const c2 = ve();
  la('gạt sang đăng nhập', [tim(c2, co('id', 'siDangKy')).length, tim(c2, x => x.props.name === 'si_dn_sdt').length], [0, 1]);
  mot(c2, co('data-si-sang-dk'), 'dẫn sang đăng ký').props.onClick();
  la('dẫn về đăng ký', [SI.the, tim(ve(), co('id', 'siDangKy')).length], ['dk', 1]);
});

await ca('đăng ký: thiếu loại hình bị chặn ở máy khách, đủ thì gửi đúng gói, gửi lại cùng mã lần gửi', async () => {
  await moi();
  const o = n => tim(ve(), x => x.props.name === n)[0];
  o('si_dk_ten_quan').props.onInput({target: {value: 'Café Lá Me'}});
  o('si_dk_sdt').props.onInput({target: {value: '0909 123 456'}});
  mot(ve(), co('data-si-luong', '50_200'), 'chip lượng').props.onClick();
  mot(ve(), co('id', 'siDangKy'), 'form').props.onSubmit({preventDefault() {}});
  await cho();
  dung('báo thiếu loại hình', chu(mot(ve(), co('data-si-loi-dk'), 'lỗi')).includes('loại hình'));
  la('chưa gọi máy chủ', VET.filter(v => v[0] === 'vagabond.banh_si.dang_ky').length, 0);
  mot(ve(), co('data-si-loai', 'cafe'), 'chip loại').props.onClick();
  TRA['vagabond.banh_si.dang_ky'] = {ok: 1, ma: 'AB12CD34'};
  mot(ve(), co('id', 'siDangKy'), 'form').props.onSubmit({preventDefault() {}});
  await cho(); await cho();
  const g = VET.filter(v => v[0] === 'vagabond.banh_si.dang_ky');
  la('gói gửi (v769: có nhu cầu, không còn mã số thuế)', g[0][1], {ma_lan_gui: '123e4567-e89b-42d3-a456-426614174000', du_lieu: {nhu_cau: 'thu_banh', ten_quan: 'Café Lá Me', sdt: '0909 123 456', loai_hinh: 'cafe', luong: '50_200', ghi_chu: ''}});
  la('hiện đã nhận đăng ký thử bánh', chu(mot(ve(), co('id', 'siDangKyXong'), 'xong')), 'Đã nhận đăng kýChúng tôi đã nhận đăng ký. Sales sẽ nhắn Zalo để trao đổi mẫu bánh và lịch phù hợp.');
});

await ca('đăng nhập: số chưa mở đặt sỉ thì báo đăng ký; đúng mã thì tải bảng giá riêng và sang màn đặt hàng', async () => {
  await moi();
  mot(ve(), co('data-si-the', 'dn'), 'nấc Đã có tài khoản').props.onClick();
  tim(ve(), x => x.props.name === 'si_dn_sdt')[0].props.onInput({target: {value: '0909123456'}});
  TRA['vagabond.banh_si.gui_ma'] = {ok: 0, ly_do: 'chua_mo_si'};
  tim(ve(), co('data-si-gui-ma'))[0];
  tim(ve(), n => n.the === 'form' && tim(n, co('data-si-gui-ma')).length)[0].props.onSubmit({preventDefault() {}});
  await cho(); await cho();
  dung('báo chưa mở', chu(mot(ve(), co('data-si-loi-dn'), 'lỗi')).includes('chưa được mở đặt sỉ'));
  TRA['vagabond.banh_si.gui_ma'] = {ok: 1, song_giay: 300};
  tim(ve(), n => n.the === 'form' && tim(n, co('data-si-gui-ma')).length)[0].props.onSubmit({preventDefault() {}});
  await cho(); await cho();
  tim(ve(), x => x.props.name === 'si_dn_ma')[0].props.onInput({target: {value: '123456'}});
  TRA['vagabond.banh_si.xac_thuc'] = {ok: 1};
  TRA['vagabond.banh_si.toi'] = TOI();
  tim(ve(), n => n.the === 'form' && tim(n, co('data-si-xac-thuc')).length)[0].props.onSubmit({preventDefault() {}});
  for (let i = 0; i < 5; i++) await cho();
  la('màn đặt', SI.man, 'dat');
  la('hai món giá riêng', tim(ve(), co('data-si-mon')).map(n => n.props['data-si-mon']), ['BANU00001', 'BANU00002']);
  la('ngày chọn sẵn là ngày sớm nhất', SI.ngay, '2026-11-05');
});

await ca('v1188 ngày giao: hàng ngày cuộn ngang của màn Đặt bánh trước, hai tuần từ ngày sớm nhất, chữ Thứ 5 và 05/11, ô ngày khác có min đúng', async () => {
  await moi(TOI());
  const rail = mot(ve(), n => n.the === 'RailCuon', 'hàng ngày'), o = tim(rail, co('data-si-ngay'));
  la('nút cùng kiểu .day', o.map(n => String(n.props.class).split(' ')[0]).filter(x => x !== 'day'), []);
  la('ngày', o.map(n => n.props['data-si-ngay']), dsNgay('2026-11-05', '2026-11-02').map(d => d.iso));
  la('số ngày, chữ hai ngày đầu, qua tuần', [o.length, chu(o[0]), chu(o[1]), chu(o[3])], [14, 'Thứ 505/11', 'Thứ 606/11', 'Chủ nhật08/11']);
  la('ngày mai', dsNgay('2026-12-31', '2026-12-30', 2).map(d => d.ten + ' ' + d.ngay), ['Ngày mai 31/12', 'Thứ 6 01/01']);
  la('chỉ ngày sớm nhất sáng', o.filter(n => /\bon\b/.test(n.props.class)).map(n => n.props['data-si-ngay']), ['2026-11-05']);
  la('min ô ngày', tim(ve(), x => x.props.name === 'si_ngay')[0].props.min, '2026-11-05');
  mot(ve(), co('data-si-ngay', '2026-11-07'), 'chip').props.onClick();
  la('đổi ngày', SI.ngay, '2026-11-07');
});

await ca('số lượng: cộng trừ, gõ tay kẹp 0..5000, tổng tạm tính cập nhật ngay', async () => {
  await moi(TOI());
  mot(ve(), co('data-si-cong', 'BANU00001'), 'cộng').props.onClick();
  mot(ve(), co('data-si-cong', 'BANU00001'), 'cộng').props.onClick();
  mot(ve(), co('data-si-sl', 'BANU00002'), 'ô').props.onInput({target: {value: '20'}});
  la('tạm tính', tamTinh(), {so_mon: 2, so_cai: 22, tong: 2 * 28000 + 20 * 32000});
  dung('màn hiện tổng', chu(mot(ve(), co('data-si-tam'), 'tổng')).includes('696.000'));
  mot(ve(), co('data-si-sl', 'BANU00002'), 'ô').props.onInput({target: {value: '99999'}});
  la('kẹp trần', SI.sl.BANU00002, 5000);
  mot(ve(), co('data-si-sl', 'BANU00002'), 'ô').props.onInput({target: {value: '-3'}});
  la('không âm', SI.sl.BANU00002, 3);
});

await ca('đặt lại như đơn trước: chép số lượng, báo món thôi bán, không gửi giá', async () => {
  await moi(TOI());
  mot(ve(), co('data-si-dat-lai'), 'nút đặt lại').props.onClick();
  la('số lượng', SI.sl, {BANU00001: 30});
  dung('báo thôi bán', SI.bao.includes('1 món thôi bán'));
});

await ca('gửi đơn công nợ: gói chỉ có mã và số lượng (không giá), kết quả đọc tổng và VAT từ máy chủ, không hỏi trạng thái', async () => {
  await moi(TOI());
  mot(ve(), co('data-si-sl', 'BANU00001'), 'ô').props.onInput({target: {value: '30'}});
  TRA['vagabond.banh_si.dat'] = {ok: 1, ma: 'BSI26110001', ngay: '2026-11-05', trang_thai: 'cho_giao', tra_truoc: 0, tong: 840000, chua_vat: 777778, vat: 62222,
    dong: [{ma: 'BANU00001', ten: 'Croissant bơ', sl: 30, tien: 840000}]};
  mot(ve(), co('data-si-gui'), 'nút gửi').props.onClick();
  await cho(); await cho();
  const g = VET.filter(v => v[0] === 'vagabond.banh_si.dat')[0][1];
  la('gói', g, {ma_lan_gui: '123e4567-e89b-42d3-a456-426614174000', du_lieu: {ngay: '2026-11-05', ghi_chu: '', giao: {dia_chi: '12 Đường Thử, Phường Mẫu', nguoi_nhan: 'Quầy bar', sdt_nhan: '0900000111'}, dong: [{ma: 'BANU00001', sl: 30}]}});
  la('màn xong', SI.man, 'xong');
  dung('VAT máy chủ', chu(mot(ve(), co('data-si-vat'), 'vat')).includes('62.222'));
  la('không hẹn hỏi trạng thái', HEN.length, 0);
  dung('không QR', tim(ve(), n => n.the === 'img' && /QR/.test(n.props.alt || '')).length === 0);
});

await ca('gửi đơn trả trước: hiện QR mã đơn đúng số máy chủ, hỏi trạng thái mỗi 8 giây, tiền về thì đổi câu', async () => {
  const toi = TOI(); toi.cuoi_ky = 0; toi.no = null;
  await moi(toi);
  mot(ve(), co('data-si-sl', 'BANU00002'), 'ô').props.onInput({target: {value: '10'}});
  TRA['vagabond.banh_si.dat'] = {ok: 1, ma: 'BSI26110002', ngay: '2026-11-05', trang_thai: 'cho_tt', tra_truoc: 1, tong: 320000, chua_vat: 296296, vat: 23704,
    dong: [{ma: 'BANU00002', ten: 'Pain au chocolat', sl: 10, tien: 320000}],
    qr: {ngan_hang: 'MB', stk: '0931224334', ten_tk: 'PATISSERIE VAGABOND', so_tien: 320000, noi_dung: 'BSI26110002', anh: 'data:image/svg+xml;base64,AA'}};
  mot(ve(), co('data-si-gui'), 'nút gửi').props.onClick();
  await cho(); await cho();
  la('nội dung QR', chu(mot(ve(), co('data-si-qr-nd'), 'nd')), 'BSI26110002');
  dung('số tiền QR', chu(mot(ve(), co('data-si-qr-tien'), 'tiền')).includes('320.000'));
  la('hẹn 8 giây', HEN.map(x => x.ms), [8000]);
  TRA['vagabond.banh_si.trang_thai_don'] = {trang_thai: 'cho_giao', nhan: 'Chờ giao', con_lai: 0};
  await HEN[0].f();
  la('hỏi đúng mã', VET.filter(v => v[0] === 'vagabond.banh_si.trang_thai_don')[0][1], {ma: 'BSI26110002'});
  la('đổi trạng thái', mot(ve(), co('data-si-tt'), 'tt').props['data-si-tt'], 'cho_giao');
  la('không hẹn thêm', HEN.length, 1);
});

await ca('gửi lỗi mạng giữ mã lần gửi: bấm lại dùng CÙNG mã, máy chủ trả đơn cũ, không gửi trùng', async () => {
  await moi(TOI());
  mot(ve(), co('data-si-sl', 'BANU00001'), 'ô').props.onInput({target: {value: '5'}});
  let lan = 0;
  TRA['vagabond.banh_si.dat'] = () => { lan++; if (lan === 1) throw new Error('mất mạng'); return {ok: 1, ma: 'BSI26110003', trang_thai: 'cho_giao', dong: []}; };
  mot(ve(), co('data-si-gui'), 'nút').props.onClick(); await cho(); await cho();
  dung('báo lỗi', SI.loi.length > 0);
  mot(ve(), co('data-si-gui'), 'nút').props.onClick(); await cho(); await cho();
  const ma = VET.filter(v => v[0] === 'vagabond.banh_si.dat').map(v => v[1].ma_lan_gui);
  la('cùng mã lần gửi', ma, ['123e4567-e89b-42d3-a456-426614174000', '123e4567-e89b-42d3-a456-426614174000']);
});

await ca('chưa chọn món hoặc ngày trước ngày sớm nhất: chặn ở máy khách, không gọi máy chủ', async () => {
  await moi(TOI());
  mot(ve(), co('data-si-gui'), 'nút').props.onClick(); await cho();
  dung('báo chọn món', SI.loi.includes('ít nhất một món'));
  mot(ve(), co('data-si-sl', 'BANU00001'), 'ô').props.onInput({target: {value: '5'}});
  tim(ve(), x => x.props.name === 'si_ngay')[0].props.onInput({target: {value: '2026-11-04'}});
  mot(ve(), co('data-si-gui'), 'nút').props.onClick(); await cho();
  dung('báo ngày sớm nhất', SI.loi.includes('05/11'));
  la('không gọi dat', VET.filter(v => v[0] === 'vagabond.banh_si.dat').length, 0);
});

await ca('khách chưa có giá riêng nào: không có bảng món, câu chỉ gọi Sales', async () => {
  const toi = TOI(); toi.mon = [];
  await moi(toi);
  dung('câu rỗng', chu(mot(ve(), co('data-si-rong'), 'rỗng')).includes('chưa mở giá'));
  dung('không nút gửi', tim(ve(), co('data-si-gui')).length === 0);
});

await ca('tài khoản công nợ: tổng, hạn gần nhất; bấm Thanh toán qua QR thì hiện QR phiếu đòi nợ mã DNTT', async () => {
  await moi(TOI());
  mot(ve(), co('data-si-tab', 'tai_khoan'), 'tab').props.onClick();
  const c = ve();
  dung('tổng nợ', chu(mot(c, co('data-si-no'), 'nợ')).includes('6.194.880'));
  dung('hạn gần nhất', chu(mot(c, co('data-si-no'), 'nợ')).includes('10/11'));
  la('hoá đơn chưa trả', tim(c, co('data-si-hd')).map(n => n.props['data-si-hd']), ['HDB-1', 'HDB-2']);
  TRA['vagabond.banh_si.qr_no'] = {ok: 1, phieu: [{ma_phieu: 'DNTT-26-11-00003', con_thieu: 6194880, hoa_don: ['HDB-1', 'HDB-2', 'HDB-0'],
    qr: {so_tien: 6194880, noi_dung: 'DNTT-26-11-00003', anh: 'data:image/svg+xml;base64,BB', ngan_hang: 'MB', stk: '1', ten_tk: 'X'}}], no: TOI().no};
  mot(ve(), co('data-si-qr-no'), 'nút QR').props.onClick(); await cho(); await cho();
  la('QR phiếu đòi nợ', chu(mot(ve(), co('data-si-qr-nd'), 'nd')), 'DNTT-26-11-00003');
  la('gọi một lần, gói rỗng', VET.filter(v => v[0] === 'vagabond.banh_si.qr_no').map(v => v[1]), [{}]);
});

await ca('khách trả trước: tài khoản không có khối công nợ; đăng xuất về trang ngoài', async () => {
  const toi = TOI(); toi.cuoi_ky = 0; toi.no = null;
  await moi(toi);
  mot(ve(), co('data-si-tab', 'tai_khoan'), 'tab').props.onClick();
  dung('không khối nợ', tim(ve(), co('data-si-no')).length === 0);
  TRA['vagabond.banh_si.thoat'] = {ok: 1};
  mot(ve(), co('data-si-thoat'), 'thoát').props.onClick(); await cho();
  la('về ngoài', SI.man, 'ngoai');
  la('xoá phiên', SI.toi, null);
});

/* Codex #531 f4: QR chỉ nằm trong SI.kq ngay sau lúc đặt; khách tải lại trang
   (kho dựng lại từ đầu, SI.kq rỗng) là mất QR. Ca này dựng ĐÚNG chuỗi đó:
   khởi động mới với toi() có đơn chờ chuyển khoản, sang Tài khoản, bấm nút. */
const CHO_TT = {ma: 'BSI26110004', ngay: '2026-11-06', so_cai: 40, nhan: 'Chờ chuyển khoản', tong: 1120000, trang_thai: 'cho_tt',
  tra_truoc: 1, con_lai: 1120000};
await ca('Codex #531 f4: khách trả trước tải lại trang trước khi chuyển tiền: Tài khoản có đơn chờ chuyển khoản, bấm Thanh toán qua QR thì máy chủ trả QR đúng mã đơn và trang tự hỏi trạng thái', async () => {
  const toi = TOI(); toi.cuoi_ky = 0; toi.no = null; toi.sap_giao = [CHO_TT].concat(toi.sap_giao);
  await moi(toi);
  la('sau tải lại không còn QR trong bộ nhớ', SI.kq, null);
  dung('màn đặt nhắc đơn chờ chuyển khoản', chu(mot(ve(), co('data-si-nhac-cho-tt'), 'nhắc')).includes('BSI26110004'));
  mot(ve(), co('data-si-tab', 'tai_khoan'), 'tab').props.onClick();
  const c = ve();
  la('một nút cho đúng đơn chờ chuyển khoản', tim(c, co('data-si-qr-don')).map(n => n.props['data-si-qr-don']), ['BSI26110004']);
  dung('dòng ghi số tiền còn phải chuyển', chu(mot(c, co('data-si-cho-tt', 'BSI26110004'), 'dòng')).includes('1.120.000'));
  TRA['vagabond.banh_si.qr_don'] = th => ({ok: 1, ma: th.ma, ngay: '2026-11-06', trang_thai: 'cho_tt', tra_truoc: 1, tong: 1120000, chua_vat: 1037037, vat: 82963,
    con_lai: 1120000, dong: [{ma: 'BANU00001', ten: 'Croissant bơ', sl: 40, tien: 1120000}],
    qr: {ngan_hang: 'MB', stk: '0931224334', ten_tk: 'PATISSERIE VAGABOND', so_tien: 1120000, noi_dung: th.ma, anh: 'data:image/svg+xml;base64,CC'}});
  mot(c, co('data-si-qr-don', 'BSI26110004'), 'nút').props.onClick(); await cho(); await cho();
  la('hỏi máy chủ đúng mã đơn, không gửi số tiền', VET.filter(v => v[0] === 'vagabond.banh_si.qr_don').map(v => v[1]), [{ma: 'BSI26110004'}]);
  la('nội dung QR', chu(mot(ve(), co('data-si-qr-nd'), 'nd')), 'BSI26110004');
  dung('số tiền QR là số máy chủ', chu(mot(ve(), co('data-si-qr-tien'), 'tiền')).includes('1.120.000'));
  la('hẹn hỏi trạng thái', HEN.map(x => x.ms), [8000]);
  TRA['vagabond.banh_si.trang_thai_don'] = {trang_thai: 'cho_giao', nhan: 'Chờ giao', con_lai: 0};
  await HEN[0].f();
  la('hỏi trạng thái đúng mã', VET.filter(v => v[0] === 'vagabond.banh_si.trang_thai_don')[0][1], {ma: 'BSI26110004'});
  la('tiền về thì đổi trạng thái', mot(ve(), co('data-si-tt'), 'tt').props['data-si-tt'], 'cho_giao');
});

await ca('Codex #531 f4: máy chủ từ chối (đơn không còn chờ chuyển khoản hay không thuộc khách) thì báo câu tiếng Việt, ở lại Tài khoản; đơn công nợ không có nút QR đơn', async () => {
  const toi = TOI(); toi.cuoi_ky = 0; toi.no = null; toi.sap_giao = [CHO_TT];
  await moi(toi);
  mot(ve(), co('data-si-tab', 'tai_khoan'), 'tab').props.onClick();
  TRA['vagabond.banh_si.qr_don'] = {exc_type: 'ValidationError', _server_messages: JSON.stringify([JSON.stringify({message: 'Không tìm thấy đơn.'})])};
  mot(ve(), co('data-si-qr-don', 'BSI26110004'), 'nút').props.onClick(); await cho(); await cho();
  la('ở lại Tài khoản', SI.man, 'tai_khoan');
  la('câu lỗi máy chủ', chu(mot(ve(), co('data-si-loi-qr-don'), 'lỗi')), 'Không tìm thấy đơn.');
  /* Đơn công nợ và đơn trả trước ĐÃ nhận đủ tiền (chờ giao) đều không có nút QR đơn. */
  const t2 = TOI(); t2.sap_giao = [Object.assign({}, CHO_TT, {tra_truoc: 0, trang_thai: 'cho_giao', con_lai: 0}),
    Object.assign({}, CHO_TT, {ma: 'BSI26110005', trang_thai: 'cho_giao', con_lai: 0})];
  await moi(t2);
  mot(ve(), co('data-si-tab', 'tai_khoan'), 'tab').props.onClick();
  la('đơn công nợ, đơn đã đủ tiền không có nút', tim(ve(), co('data-si-qr-don')).length, 0);
  la('màn đặt không nhắc', tim((SI.man = 'dat', ve()), co('data-si-nhac-cho-tt')).length, 0);
});

/* Codex #531 v8: bảng hoá đơn chưa trả chỉ vẽ 30 dòng đầu; tổng và QR tính đủ,
   nên phải nói rõ còn bao nhiêu tờ không hiện, không để khách tưởng chỉ có 30. */
await ca('Codex #531 v8: công nợ 35 hoá đơn: bảng vẽ 30 dòng, câu nói còn 5 hoá đơn đã tính trong tổng', async () => {
  const toi = TOI();
  toi.no.dong = Array.from({length: 35}, (_, i) => ({hoa_don: 'HDB-' + i, ngay: '2026-10-01', tien: 100000, han: '2026-11-20'}));
  toi.no.tong = 3500000;
  await moi(toi);
  mot(ve(), co('data-si-tab', 'tai_khoan'), 'tab').props.onClick();
  la('30 dòng', tim(ve(), co('data-si-hd')).length, 30);
  dung('câu còn 5', chu(mot(ve(), co('data-si-hd-con'), 'câu còn')).includes('5'));
  toi.no.dong = toi.no.dong.slice(0, 3);
  await moi(toi);
  mot(ve(), co('data-si-tab', 'tai_khoan'), 'tab').props.onClick();
  la('ít hơn 30 thì không có câu', tim(ve(), co('data-si-hd-con')).length, 0);
});

await ca('mọi khoá chữ của trang gọi khi vẽ có trong sổ nhãn, chữ mặc định trùng, không đại từ cũ, không markup', async () => {
  const so = JSON.parse(readFileSync(path.join(GOC, 'vagabond/public/web_order/chu-mac-dinh.json'), 'utf8'));
  const doc = new Set();
  ND.nhan = new Proxy({}, {get: (o, k) => { if (typeof k === 'string' && /^[a-z][a-z0-9_]*$/.test(k)) doc.add(k); return undefined; }});
  await moi(); ND.nhan = new Proxy({}, {get: (o, k) => { if (typeof k === 'string' && /^[a-z][a-z0-9_]*$/.test(k)) doc.add(k); return undefined; }});
  ve(); SI.the = 'dn'; ve(); SI.otp = 0; ve(); SI.otp = 1; SI.the = 'dk'; SI.dk.xong = 'x'; ve();
  SI.toi = TOI(); SI.man = 'dat'; SI.ngay = '2026-11-05'; ve(); SI.man = 'tai_khoan'; ve();
  la('khoá thiếu', [...doc].filter(k => !so[k] && k !== 'dat_banh_913466c0d'), []);
  for (const f of ['si/app.js', 'si/kho-si.js']) {
    const nguon = readFileSync(path.join(GOC, 'vagabond/public/web_vue', f), 'utf8');
    for (const [, k, d] of nguon.matchAll(/\bt\(\s*'([a-z0-9_]+)'\s*,\s*'((?:[^'\\]|\\.)*)'/g)) la('mặc định ' + k, d, so[k] && so[k].mac_dinh);
  }
  for (const k of Object.keys(so).filter(k => /^bsi(769)?_/.test(k))) {
    dung(k + ' không có đại từ cũ', !/(^|[^\p{L}])(tiệm|mình|anh chị|em)([^\p{L}]|$)/iu.test(so[k].mac_dinh));
    dung(k + ' không có markup', !/[<>]/.test(so[k].mac_dinh));
    dung(k + ' không dấu gạch dài', !/[–—]/.test(so[k].mac_dinh + so[k].ten));
  }
  ND.nhan = {};
});

/* ---------------- v769 (#704): phần mở đầu cho quán mới ---------------- */
await ca('v769 mở đầu: Đăng nhập đặt sỉ ở đầu trang, H1 croissant Échiré, ba bước, hai nút; chưa tải ảnh thì không có khối ảnh', async () => {
  await moi();
  const c = ve();
  const dau = mot(c, co('class', 'si-dau'), 'đầu trang');
  la('nút đầu trang', tim(dau, co('data-si-mo-dn')).map(chu), ['Đăng nhập đặt sỉ']);
  la('một H1 là dòng croissant', tim(c, x => x.the === 'h1').map(chu), ['Croissant bơ Échiré cho quán cà phê']);
  dung('câu dẫn', chu(mot(c, co('class', 'si-dan'), 'câu dẫn')).startsWith('Vỏ giòn, ruột tách lớp, thơm bơ Échiré AOP.'));
  la('ba bước', tim(mot(c, co('class', 'si-buoc'), 'ba bước'), x => x.the === 'li').map(chu), ['Thử bánh tại quán', 'Chọn món và nhận giá riêng', 'Đặt hàng từ tài khoản sỉ']);
  la('chưa tải ảnh: không khối ảnh, không thẻ img nào trong phần mở đầu', tim(mot(c, co('id', 'siMoDau'), 'mở đầu'), x => x.the === 'img').length, 0);
  la('hai nút', [chu(mot(c, co('data-si-thu-banh'), 'nút thử')), chu(mot(c, co('data-si-bang-gia'), 'nút giá'))], ['Đăng ký thử bánh', 'Nhận bảng giá']);
  la('form mở sẵn nhu cầu Thử bánh', tim(c, co('data-si-nc')).map(n => [n.props['data-si-nc'], n.props['aria-pressed']]), [['thu_banh', 'true'], ['bang_gia', 'false']]);
  la('không còn ô mã số thuế', tim(c, x => x.props.name === 'si_dk_mst').length, 0);
});

await ca('v769 nút mở đầu: Nhận bảng giá chọn đúng nhu cầu, Đăng nhập đặt sỉ sang thẻ đăng nhập, Đăng ký thử bánh quay lại Thử bánh', async () => {
  await moi();
  mot(ve(), co('data-si-bang-gia'), 'nút giá').props.onClick();
  la('sau Nhận bảng giá', [SI.the, SI.dk.nhu_cau, tim(ve(), co('data-si-nc', 'bang_gia'))[0].props['aria-pressed']], ['dk', 'bang_gia', 'true']);
  dung('câu dưới nút gửi là câu bảng giá', chu(ve()).includes('gửi bảng giá và mở tài khoản'));
  mot(ve(), co('data-si-mo-dn'), 'nút đăng nhập').props.onClick();
  la('sau Đăng nhập đặt sỉ', [SI.the, tim(ve(), x => x.props.name === 'si_dn_sdt').length, tim(ve(), co('id', 'siDangKy')).length], ['dn', 1, 0]);
  mot(ve(), co('data-si-thu-banh'), 'nút thử').props.onClick();
  la('sau Đăng ký thử bánh', [SI.the, SI.dk.nhu_cau], ['dk', 'thu_banh']);
  SI.dk.nhu_cau = 'bang_gia';
  mot(ve(), co('data-si-mo-dn'), 'nút đăng nhập').props.onClick();
  mot(ve(), co('data-si-sang-dk'), 'link đăng ký trong thẻ đăng nhập').props.onClick();
  la('link trong thẻ đăng nhập về Thử bánh', [SI.the, SI.dk.nhu_cau], ['dk', 'thu_banh']);
});

await ca('v769 đăng ký Nhận bảng giá: gói gửi bang_gia, câu xong giữ câu bảng giá cũ; nhu cầu lạ bị chặn ở máy khách', async () => {
  await moi();
  const o = n => tim(ve(), x => x.props.name === n)[0];
  mot(ve(), co('data-si-nc', 'bang_gia'), 'chip giá').props.onClick();
  o('si_dk_ten_quan').props.onInput({target: {value: 'Café Lá Me'}});
  o('si_dk_sdt').props.onInput({target: {value: '0909123456'}});
  mot(ve(), co('data-si-loai', 'cafe'), 'chip loại').props.onClick();
  mot(ve(), co('data-si-luong', 'duoi_50'), 'chip lượng').props.onClick();
  SI.dk.nhu_cau = 'mau_mien_phi';
  mot(ve(), co('id', 'siDangKy'), 'form').props.onSubmit({preventDefault() {}});
  await cho();
  la('nhu cầu lạ: báo lỗi, chưa gọi máy chủ', [chu(mot(ve(), co('data-si-loi-dk'), 'lỗi')), VET.filter(v => v[0] === 'vagabond.banh_si.dang_ky').length],
    ['Chọn Thử bánh hoặc Nhận bảng giá.', 0]);
  mot(ve(), co('data-si-nc', 'bang_gia'), 'chip giá').props.onClick();
  TRA['vagabond.banh_si.dang_ky'] = {ok: 1, ma: 'AB12CD34'};
  mot(ve(), co('id', 'siDangKy'), 'form').props.onSubmit({preventDefault() {}});
  await cho(); await cho();
  la('gói gửi', VET.filter(v => v[0] === 'vagabond.banh_si.dang_ky').map(v => v[1].du_lieu.nhu_cau), ['bang_gia']);
  dung('câu xong bảng giá có tên quán', chu(mot(ve(), co('id', 'siDangKyXong'), 'xong')).includes('Cảm ơn Café Lá Me'));
});

await ca('Codex #707: đã gửi Nhận bảng giá rồi bấm Đăng ký thử bánh (đầu trang hay link trong thẻ đăng nhập): biên nhận vẫn là bảng giá đã gửi, không gửi thêm', async () => {
  await moi();
  const o = n => tim(ve(), x => x.props.name === n)[0];
  mot(ve(), co('data-si-nc', 'bang_gia'), 'chip giá').props.onClick();
  o('si_dk_ten_quan').props.onInput({target: {value: 'Café Lá Me'}});
  o('si_dk_sdt').props.onInput({target: {value: '0909123456'}});
  mot(ve(), co('data-si-loai', 'cafe'), 'chip loại').props.onClick();
  mot(ve(), co('data-si-luong', 'duoi_50'), 'chip lượng').props.onClick();
  TRA['vagabond.banh_si.dang_ky'] = {ok: 1, ma: 'AB12CD34'};
  mot(ve(), co('id', 'siDangKy'), 'form').props.onSubmit({preventDefault() {}});
  await cho(); await cho();
  mot(ve(), co('data-si-thu-banh'), 'nút thử').props.onClick();
  let x = mot(ve(), co('id', 'siDangKyXong'), 'xong');
  la('đầu trang: biên nhận theo nhu cầu đã gửi', [x.props['data-si-xong'], chu(x).includes('Cảm ơn Café Lá Me'), chu(x).includes('mẫu bánh')], ['bang_gia', true, false]);
  mot(ve(), co('data-si-mo-dn'), 'nút đăng nhập').props.onClick();
  mot(ve(), co('data-si-sang-dk'), 'link đăng ký').props.onClick();
  x = mot(ve(), co('id', 'siDangKyXong'), 'xong');
  la('link trong thẻ đăng nhập: vẫn bảng giá', [x.props['data-si-xong'], chu(x).includes('mẫu bánh')], ['bang_gia', false]);
  la('chỉ một lần gửi', VET.filter(v => v[0] === 'vagabond.banh_si.dang_ky').map(v => v[1].du_lieu.nhu_cau), ['bang_gia']);
});

await ca('v769 ảnh Marketing tải ở Biên tập web: hai ảnh hiện kèm chú thích; một ảnh thì khối một cột; đường dẫn không phải /files/ bị bỏ', async () => {
  await moi();
  ND.nhan = {anh_si_croissant: '/files/web-1a2b.jpg', anh_si_mat_cat: '/files/web-3c4d.webp'};
  let c = ve();
  la('hai ảnh', tim(c, x => x.the === 'img' && x.props.src && x.props.src.startsWith('/files/')).map(n => [n.props.src, n.props.alt]),
    [['/files/web-1a2b.jpg', 'Croissant bơ Échiré'], ['/files/web-3c4d.webp', 'Mặt cắt croissant']]);
  la('chú thích', tim(c, x => x.the === 'figcaption').map(chu), ['Croissant bơ Échiré', 'Mặt cắt croissant']);
  ND.nhan = {anh_si_croissant: 'https://la.example/anh.jpg', anh_si_mat_cat: '/files/web-3c4d.webp'};
  c = ve();
  const k = mot(c, co('data-si-anh'), 'khối ảnh');
  la('một ảnh hợp lệ', [k.props['data-si-anh'], k.props.class, tim(k, x => x.the === 'img').map(n => n.props.src)], ['1', 'si-anh-mo mot', ['/files/web-3c4d.webp']]);
  ND.nhan = {};
});

await ca('v1102 nơi giao: tự điền từ sổ của quán; để trống, số sai thì chặn ở máy khách; chữ đang gõ không bị ghi đè; đăng xuất thì xoá', async () => {
  const toi = TOI(); toi.giao = {dia_chi: '', nguoi_nhan: '', sdt_nhan: ''};
  await moi(toi);
  const o = n => tim(ve(), x => x.props.name === n)[0], soDat = () => VET.filter(v => v[0] === 'vagabond.banh_si.dat').length;
  mot(ve(), co('data-si-sl', 'BANU00001'), 'ô').props.onInput({target: {value: '5'}});
  const gui = async () => { mot(ve(), co('data-si-gui'), 'nút').props.onClick(); await cho(); await cho(); };
  await gui();
  dung('đòi địa chỉ', SI.loi.includes('Quý khách vui lòng điền địa chỉ giao'));
  o('si_dia_chi').props.onInput({target: {value: '34 Đường Mới'}});
  la('gõ là xoá câu lỗi', SI.loi, '');
  o('si_sdt_nhan').props.onInput({target: {value: '123'}});
  await gui();
  dung('số sai', SI.loi.includes('chưa đúng'));
  la('chưa gửi', soDat(), 0);
  o('si_sdt_nhan').props.onInput({target: {value: '+84 900 000 111'}});
  TRA['vagabond.banh_si.toi'] = TOI();
  await napToi();
  la('chữ đang gõ còn nguyên', SI.giao.dia_chi, '34 Đường Mới');
  TRA['vagabond.banh_si.dat'] = {ok: 1, ma: 'BSI26110009', trang_thai: 'cho_giao', dong: []};
  await gui();
  la('gửi kèm nơi giao', VET.filter(v => v[0] === 'vagabond.banh_si.dat')[0][1].du_lieu.giao, {dia_chi: '34 Đường Mới', nguoi_nhan: '', sdt_nhan: '+84 900 000 111'});
  await thoat();
  la('quán khác đăng nhập cùng máy không thấy địa chỉ cũ', SI.giao, {dia_chi: '', nguoi_nhan: '', sdt_nhan: ''});
});

await ca('v1188 nơi giao tách phường: địa chỉ đã lưu điền hai ô, không sửa thì gửi lại nguyên văn; đổi phường thì gửi mã phường; bấm nút chỉ còn Gửi đơn', async () => {
  const toi = TOI(); toi.giao = {dia_chi: '12 Đường Thử, Phường Mẫu, TP. Hồ Chí Minh', duong: '12 Đường Thử', phuong_ma: 'M1', nguoi_nhan: '', sdt_nhan: ''};
  await moi(toi); await cho();
  const o = n => tim(ve(), x => x.props.name === n)[0], giao = () => VET.filter(v => v[0] === 'vagabond.banh_si.dat').pop()[1].du_lieu.giao;
  la('hai ô', [SI.giao.dia_chi, PHUONG.theoPhuong.value.chu], ['12 Đường Thử', 'Phường Mẫu · Quận 1 cũ']);
  la('ô Phường giao của màn Thông tin đơn hàng', mot(ve(), n => n.the === 'OPhuong', 'ô phường').props.coBang, true);
  la('nút', chu(mot(ve(), co('data-si-gui'), 'nút')), 'Gửi đơn');
  const gui = async () => { SI.man = 'dat'; mot(ve(), co('data-si-sl', 'BANU00001'), 'ô').props.onInput({target: {value: '5'}}); mot(ve(), co('data-si-gui'), 'nút').props.onClick(); await cho(); await cho(); };
  TRA['vagabond.banh_si.dat'] = {ok: 1, ma: 'BSI26110010', trang_thai: 'cho_giao', dong: []};
  await gui();
  la('nguyên văn', giao(), {dia_chi: '12 Đường Thử, Phường Mẫu, TP. Hồ Chí Minh', nguoi_nhan: '', sdt_nhan: ''});
  PHUONG.moPhuong(); PHUONG.goPhuong('hai'); la('gõ không dấu, không báo phí', PHUONG.goiYPhuong.value.map(p => [p.ten, p.ngoai]), [['Phường Hai', false]]);
  PHUONG.chonPhuong('M2'); await gui();
  la('đổi phường', giao(), {dia_chi: '12 Đường Thử', phuong: 'M2', nguoi_nhan: '', sdt_nhan: ''});
  SI.man = 'dat'; o('si_dia_chi').props.onInput({target: {value: '5 D2'}}); await gui();
  la('số nhà, tên đường ngắn vẫn gửi được khi đã chọn phường', giao().dia_chi, '5 D2');
  await thoat();
  la('đăng xuất thì xoá phường', [SI.oPh.phuong, SI.oPh.goc], ['', null]);
});

await ca('v1188 địa chỉ cũ không tách được phường: giữ nguyên cả dòng, gửi lại đúng dòng đó; bảng phường tải hỏng thì ô Phường giao ẩn, vẫn đặt được', async () => {
  const toi = TOI(); toi.giao = {dia_chi: '5 Đường Cũ, Phường 5, Quận 7', duong: '5 Đường Cũ, Phường 5, Quận 7', phuong_ma: '', nguoi_nhan: '', sdt_nhan: ''};
  await moi(toi);
  SI.cauHinh = {};
  la('giữ nguyên', [SI.giao.dia_chi, SI.oPh.phuong], ['5 Đường Cũ, Phường 5, Quận 7', '']);
  la('ô phường ẩn', mot(ve(), n => n.the === 'OPhuong', 'ô phường').props.coBang, false);
  mot(ve(), co('data-si-sl', 'BANU00001'), 'ô').props.onInput({target: {value: '5'}});
  TRA['vagabond.banh_si.dat'] = {ok: 1, ma: 'BSI26110011', trang_thai: 'cho_giao', dong: []};
  mot(ve(), co('data-si-gui'), 'nút').props.onClick(); await cho(); await cho();
  la('gửi', VET.filter(v => v[0] === 'vagabond.banh_si.dat')[0][1].du_lieu.giao.dia_chi, '5 Đường Cũ, Phường 5, Quận 7');
});

const PHI = 'vagabond.si_phi_giao.bao_phi';
const oPhi = () => { const n = tim(ve(), co('data-si-phi')); return n.length ? [n[0].props['data-si-phi'], chu(n[0])] : null; };
const tam = () => chu(mot(ve(), co('data-si-tam'), 'tạm tính'));
async function chayHen() { await cho(); for (const h of HEN.filter(x => x.ms === 700 && !x.huy && !x.xong)) { h.xong = true; await h.f(); } await cho(); }
const goSl = v => mot(ve(), co('data-si-sl', 'BANU00001'), 'ô số').props.onInput({target: {value: String(v)}});
const bamGui = async () => { mot(ve(), co('data-si-gui'), 'gửi').props.onClick(); await cho(); await cho(); await cho(); };

await ca('v1255 phí giao: dưới 3 triệu cộng phí vào tạm tính và nói còn thiếu bao nhiêu; đủ đúng 3 triệu là miễn phí, không hỏi hãng', async () => {
  await moi(Object.assign(TOI(), {phi_nguong: 3000000, mon: [{ma: 'BANU00001', ten: 'Croissant bơ', gia: 30000, anh: '', dvt: 'Cái', nhom: 'Bánh mì'}]}));
  TRA[PHI] = {ok: 1, phi: 45000};
  la('chưa chọn món: chưa có dòng phí, có câu điều khoản', [oPhi(), chu(mot(ve(), co('data-si-dieu-khoan'), 'điều khoản'))], [null, 'Đơn từ 3.000.000 đ được miễn phí giao hàng. Đơn dưới mức này tính phí giao theo quãng đường.']);
  goSl(99);
  la('đang tính', oPhi(), ['dang', 'Phí giaoĐang tính...']);
  await chayHen();
  la('hỏi đúng nơi giao, ngày', VET.filter(v => v[0] === PHI).map(v => v[1]), [{giao: {dia_chi: '12 Đường Thử, Phường Mẫu', nguoi_nhan: 'Quầy bar', sdt_nhan: '0900000111'}, ngay: '2026-11-05'}]);
  la('có phí', [oPhi(), tam()], [['co_phi', 'Phí giao45.000 đ'], '3.015.000 đ']);
  la('còn thiếu', chu(mot(ve(), co('data-si-dieu-khoan'), 'điều khoản')), 'Đặt thêm 30.000 đ để được miễn phí giao hàng (đơn từ 3.000.000 đ).');
  goSl(50); await chayHen();
  la('đổi số lượng không hỏi lại hãng', [VET.filter(v => v[0] === PHI).length, tam()], [1, '1.545.000 đ']);
  goSl(100); await chayHen();
  la('đủ đúng 3 triệu', [oPhi(), tam(), tim(ve(), co('data-si-dieu-khoan')).length, VET.filter(v => v[0] === PHI).length], [['mien_phi', 'Phí giaoMiễn phí'], '3.000.000 đ', 0, 1]);
});

await ca('v1255 mức miễn phí tăng lúc quán đang mở trang: báo phí rồi trang thôi hiện Miễn phí, bấm lại thì gửi đúng phí (Codex PR 1308)', async () => {
  await moi(Object.assign(TOI(), {phi_nguong: 3000000, mon: [{ma: 'BANU00001', ten: 'Croissant bơ', gia: 35000, anh: '', dvt: 'Cái', nhom: 'Bánh mì'}]}));
  goSl(100); await chayHen();
  la('đang miễn phí', oPhi()[0], 'mien_phi');
  TRA['vagabond.banh_si.dat'] = {ok: 0, ly_do: 'phi_doi', phi: 45000, nguong: 4000000};
  await bamGui();
  la('hiện phí theo mức mới', [oPhi(), tam()], [['co_phi', 'Phí giao45.000 đ'], '3.545.000 đ']);
  await bamGui();
  la('lần đầu trống, lần sau đúng phí', VET.filter(v => v[0] === 'vagabond.banh_si.dat').map(v => v[1].du_lieu.phi_giao), [null, 45000]);
});

await ca('v1255 gửi đơn kèm số phí đang thấy; máy chủ tính ra số khác thì chưa có đơn, trang hiện số mới, bấm lại cùng mã lần gửi', async () => {
  await moi(Object.assign(TOI(), {phi_nguong: 3000000}));
  TRA[PHI] = {ok: 1, phi: 45000};
  goSl(10); await chayHen();
  TRA['vagabond.banh_si.dat'] = {ok: 0, ly_do: 'phi_doi', phi: 52000};
  await bamGui();
  la('ở lại màn đặt, hiện số mới', [SI.man, oPhi(), tam()], ['dat', ['co_phi', 'Phí giao52.000 đ'], '332.000 đ']);
  dung('nói rõ', chu(mot(ve(), co('data-si-loi'), 'lỗi')).includes('52.000 đ'));
  TRA['vagabond.banh_si.dat'] = {ok: 1, ma: 'BSI26110001', ngay: '2026-11-05', trang_thai: 'cho_giao', tra_truoc: 0, tong: 332000, chua_vat: 307407, vat: 24593, phi_giao: 52000, phi_tt: 'co_phi', dong: [{ma: 'BANU00001', ten: 'Croissant bơ', sl: 10, tien: 280000}]};
  await bamGui();
  const g = VET.filter(v => v[0] === 'vagabond.banh_si.dat').map(v => v[1]);
  la('hai lần gửi', g.map(x => [x.du_lieu.phi_giao, x.ma_lan_gui]), [[45000, g[0].ma_lan_gui], [52000, g[0].ma_lan_gui]]);
  la('màn kết quả có dòng phí', chu(mot(ve(), co('data-si-kq-phi'), 'phí')), 'Phí giao52.000 đ');
  dung('nhãn chưa VAT nói gồm phí', chu(ve()).includes('Tiền hàng và phí giao chưa VAT'));
});

await ca('v1255 bấm gửi khi phí chưa hiện: chờ phí, cho quán xem rồi mới gửi; hãng không báo được thì gửi luôn, ghi Sales báo phí', async () => {
  await moi(Object.assign(TOI(), {phi_nguong: 3000000}));
  TRA[PHI] = {ok: 1, phi: 45000}; TRA['vagabond.banh_si.dat'] = {ok: 0};
  goSl(10); await bamGui();
  la('chưa gửi', [VET.filter(v => v[0] === 'vagabond.banh_si.dat').length, oPhi()[0]], [0, 'co_phi']);
  dung('mời xem lại tổng', SI.loi.includes('45.000 đ'));
  await moi(Object.assign(TOI(), {phi_nguong: 3000000}));
  TRA[PHI] = () => { throw new Error('mất mạng'); }; TRA['vagabond.banh_si.dat'] = {ok: 0};
  goSl(10); await bamGui();
  la('vẫn gửi, phí rỗng', VET.filter(v => v[0] === 'vagabond.banh_si.dat').map(v => v[1].du_lieu.phi_giao), [null]);
  la('chữ', oPhi(), ['chua_ro', 'Phí giaoSales báo phí sau']);
});

await ca('v1256 Codex #1292: Sales đổi phí khi quán đang mở màn kết quả: tổng, phí, mã QR theo số mới; số không đổi thì không mở lại đơn; đã sang đơn khác thì không đè', async () => {
  const DON = (tong, phi, tt) => ({ok: 1, ma: 'BSI26120009', ngay: '2026-11-05', trang_thai: 'cho_tt', tra_truoc: 1, tong, con_lai: tong, chua_vat: 75000, vat: 6000, phi_tt: tt, phi_giao: phi,
    dong: [{ma: 'BANU00001', ten: 'Croissant bơ', sl: 3, tien: 81000}], qr: {ngan_hang: 'MB', stk: '0', ten_tk: 'THU', so_tien: tong, noi_dung: 'BSI26120009', anh: ''}});
  const TT = 'vagabond.banh_si.trang_thai_don', QR = 'vagabond.banh_si.qr_don';
  const so = () => { const c = ve(); return [chu(mot(c, co('data-si-qr-tien'), 'qr')), chu(mot(c, co('data-si-kq-tong'), 'tổng')), mot(c, co('data-si-kq-phi'), 'phí').props['data-si-kq-phi']]; };
  await moi(Object.assign(TOI(), {cuoi_ky: 0, no: null, phi_nguong: 3000000}));
  TRA[PHI] = () => { throw new Error('mất mạng'); }; TRA['vagabond.banh_si.dat'] = DON(81000, 0, 'chua_ro');
  goSl(3); await bamGui(); await cho();
  la('lúc đặt', so(), ['81.000 đ', '81.000 đ', 'chua_ro']);
  const hen = () => HEN.filter(x => x.ms === 8000);
  TRA[TT] = {trang_thai: 'cho_tt', con_lai: 81000, tong: 81000, phi_tt: 'chua_ro'};
  await hen().pop().f();
  la('không đổi thì không mở lại', VET.filter(v => v[0] === QR).length, 0);
  TRA[TT] = {trang_thai: 'cho_tt', con_lai: 126000, tong: 126000, phi_tt: 'co_phi'}; TRA[QR] = DON(126000, 45000, 'co_phi');
  await hen().pop().f();
  la('số mới', so(), ['126.000 đ', '126.000 đ', 'co_phi']);
  la('vẫn hỏi tiếp', hen().length, 3);
  SI.lanHoi = 90; TRA[TT] = {trang_thai: 'cho_tt', con_lai: 141000, tong: 141000, phi_tt: 'co_phi'}; TRA[QR] = DON(141000, 60000, 'co_phi');
  await moLaiTrang();
  la('quay lại trang sau khi hết lượt hỏi', so()[0], '141.000 đ');
  TRA[TT] = {trang_thai: 'cho_tt', con_lai: 150000, tong: 150000, phi_tt: 'co_phi'};
  let moQr; TRA[QR] = () => new Promise((ok, hong) => { moQr = {ok, hong}; });
  const an = () => { const c = ve(); return [tim(c, co('data-si-qr-tien')).length, tim(c, co('data-si-kq-tong')).length, tim(c, co('data-si-cap-nhat')).length, chu(c).includes('141.000')]; };
  const cho3 = hen().pop().f(); await cho();
  la('đang lấy mã mới: ẩn mã và số cũ', an(), [0, 0, 1, false]);
  moQr.hong(new Error('mất mạng')); await cho3;
  la('lấy mã hỏng: vẫn ẩn, có nút Cập nhật lại', an(), [0, 0, 1, false]);
  TRA[TT] = {trang_thai: 'cho_tt', con_lai: 141000, tong: 141000, phi_tt: 'co_phi'};
  await moLaiTrang();
  la('Sales trả về phí cũ: mã đang giữ lại đúng thì hiện lại', so(), ['141.000 đ', '141.000 đ', 'co_phi']);
  TRA[TT] = {trang_thai: 'cho_tt', con_lai: 150000, tong: 150000, phi_tt: 'co_phi'};
  TRA[QR] = () => Promise.reject(new Error('mất mạng')); await moLaiTrang();
  TRA[QR] = DON(150000, 69000, 'co_phi');
  mot(ve(), co('data-si-cap-nhat'), 'nút').props.onClick(); await cho(); await cho();
  la('lần sau được: hiện đúng số còn phải thu', so(), ['150.000 đ', '150.000 đ', 'co_phi']);
  { /* Codex #1292 vòng 3: hai lượt hỏi chồng nhau, phản hồi của lượt trước về muộn không được cho hiện lại số cũ */
    const tt = (tong) => ({trang_thai: 'cho_tt', con_lai: tong, tong, phi_tt: 'co_phi'}), doi = [];
    TRA[TT] = () => new Promise((ok, hong) => doi.push({ok, hong}));
    const l1 = moLaiTrang(), l2 = moLaiTrang(); await cho();
    TRA[QR] = () => Promise.reject(new Error('mất mạng'));
    doi[1].ok(tt(160000)); await l2;
    la('lượt mới báo đổi: ẩn', an().slice(0, 3), [0, 0, 1]);
    const soHen = hen().length;
    doi[0].ok(tt(150000)); await l1;
    la('lượt cũ về muộn: vẫn ẩn, không hẹn thêm', [an().slice(0, 3), hen().length], [[0, 0, 1], soHen]);
    const l3 = moLaiTrang(), l4 = moLaiTrang(); await cho();
    doi[3].ok(tt(160000)); await l4;
    const soHen2 = hen().length;
    doi[2].hong(new Error('mất mạng')); await l3;
    la('lượt cũ hỏng muộn: không hẹn thêm', hen().length, soHen2);
    TRA[TT] = tt(150000); await moLaiTrang();
    la('lượt mới xác nhận về mức trước: hiện lại', so(), ['150.000 đ', '150.000 đ', 'co_phi']);
  }
  TRA[TT] = {trang_thai: 'cho_giao', con_lai: 0, tong: 150000, phi_tt: 'co_phi'};
  await moLaiTrang();
  la('đã thu đủ', [SI.trangThai, tim(ve(), co('data-si-qr-tien')).length], ['cho_giao', 0]);
  TRA[TT] = {trang_thai: 'cho_tt', con_lai: 5000, tong: 155000, phi_tt: 'co_phi'};
  TRA[QR] = Object.assign(DON(155000, 74000, 'co_phi'), {con_lai: 5000}); TRA[QR].qr.so_tien = 5000;
  await moLaiTrang();
  la('thu đủ rồi Sales tăng phí: quay lại trang thấy khoản thiếu', so(), ['5.000 đ', '155.000 đ', 'co_phi']);
  let tra; TRA[TT] = () => new Promise(r => { tra = r; });
  const p = hen().pop().f(); await cho();
  SI.kq = Object.assign(DON(50000, 0, 'mien_phi'), {ma: 'BSI26120010'}); SI.trangThai = 'cho_tt';
  tra({trang_thai: 'cho_giao', con_lai: 0, tong: 141000, phi_tt: 'co_phi'}); await p;
  la('không đè đơn khác', [SI.kq.ma, SI.trangThai], ['BSI26120010', 'cho_tt']);
});

await ca('v1255 đổi địa chỉ, đổi ngày thì tính lại phí; câu trả lời cũ về muộn không đè', async () => {
  await moi(Object.assign(TOI(), {phi_nguong: 3000000}));
  const cho2 = [];
  TRA[PHI] = () => new Promise(r => cho2.push(r));
  goSl(10); await cho(); HEN.filter(x => x.ms === 700).pop().f();
  SI.giao.dia_chi = '99 Đường Khác, Phường Hai'; await cho(); HEN.filter(x => x.ms === 700).pop().f();
  la('hai lượt hỏi', cho2.length, 2);
  cho2[1]({ok: 1, phi: 80000}); await cho();
  cho2[0]({ok: 1, phi: 20000}); await cho();
  la('giữ phí của địa chỉ mới', oPhi(), ['co_phi', 'Phí giao80.000 đ']);
  SI.ngay = '2026-11-06'; la('đổi ngày: tính lại', oPhi()[0], 'dang');
  SI.giao.dia_chi = ''; la('xoá địa chỉ', oPhi(), ['cho_dia_chi', 'Phí giaoĐiền địa chỉ để xem phí']);
});

await ca('v1188 mọi màn sỉ dùng chân trang của trang đặt bánh, không còn dòng Về trang đặt bánh', async () => {
  await moi(TOI());
  for (const m of ['dat', 'tai_khoan', 'ngoai']) { SI.man = m; if (m === 'ngoai') SI.toi = null; la(m, [mot(ve(), n => n.the === 'ChanTrang', 'chân trang').props.si, chu(ve()).includes('Về trang đặt bánh')], [true, false]); }
});

for (const l of loi) console.log('  HONG  ' + l);
console.log('banh_si_630: ' + dat + ' ca dat, ' + hong + ' ca hong');
process.exit(hong ? 1 : 0);
