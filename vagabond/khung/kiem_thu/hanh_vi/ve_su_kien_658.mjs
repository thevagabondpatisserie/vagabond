/* Ca kiểm HÀNH VI v658: Vé sự kiện của trang đặt bánh (anh Việt chọn A 14/11/2026).

   Chạy THẬT các hàm thuần của web_vue/banh/ve-su-kien.js (sự kiện khách thấy, còn
   chỗ, số vé tối đa). Thao tác trên trình duyệt thật (sheet chọn vé) kiểm ở
   cong_cu/kiem_web_vue_dom.cjs F47. v722: Vành nghiêng bỏ (thay bằng bảng chọn mục,
   ca ở hanh_vi/menu_muc_722.mjs), các ca của vành bỏ theo. */
import {ND} from '../../../public/web_vue/kho/chu.js';
import {LOAI_SU_KIEN, dsSuKien, trangThaiVe, veToiDa, oNgay, loaiCua} from '../../../public/web_vue/banh/ve-su-kien.js';

let dat = 0, hong = 0;
const dung = (ten, ok) => { if (!ok) throw new Error(ten); };
const la = (ten, a, b) => { const x = JSON.stringify(a), y = JSON.stringify(b); if (x !== y) throw new Error(ten + ': được ' + x + ' mong ' + y); };
async function ca(ten, fn) { try { await fn(); dat++; console.log('  DAT  ' + ten); } catch (e) { hong++; console.log('  HONG ' + ten + ' -> ' + e.message); } }

console.log('Bo ca kiem HANH VI v658 (Vé sự kiện)');

await ca('Vé sự kiện: chỉ sự kiện đang hiện và chưa diễn ra ra web, xếp ngày gần trước', () => {
  ND.xemThu = false;
  ND.khoi = [
    {id: 'a', loai: 'tiec', hien: true, tieu_de: 'Sau', bat_dau: '2026-12-20'},
    {id: 'b', loai: 'tiec', hien: true, tieu_de: 'Đã qua', bat_dau: '2026-11-01'},
    {id: 'c', loai: 'tiec', hien: false, tieu_de: 'Nháp', bat_dau: '2026-12-01'},
    {id: 'd', loai: 'tiec', hien: true, tieu_de: 'Gần', bat_dau: '2026-11-20'},
    {id: 'e', loai: 'uu_dai', hien: true, tieu_de: 'Không phải sự kiện'}];
  la('khách thấy', dsSuKien('2026-11-14').map(k => k.id), ['d', 'a']);
});

await ca('Vé sự kiện: còn chỗ đọc từ máy chủ, không âm; hết chỗ, hết hạn thì khoá nút; chọn vé không vượt số còn và 10', () => {
  ND.ve = {s1: 12, s2: 7};
  const k1 = {id: 's1', so_ve: '10', bat_dau: '2026-12-01'};
  la('bán lố từ trước vẫn không âm', trangThaiVe(k1, '2026-11-14').con, 0);
  dung('hết vé khoá', !trangThaiVe(k1, '2026-11-14').mo);
  const k2 = {id: 's2', so_ve: '10', bat_dau: '2026-12-01', han_ban: '2026-11-10'};
  dung('hết hạn khoá', !trangThaiVe(k2, '2026-11-14').mo);
  dung('còn hạn mở', trangThaiVe(k2, '2026-11-09').mo);
  la('tối đa', [veToiDa(3), veToiDa(null), veToiDa(25), veToiDa(0)], [3, 10, 10, 0]);
});

await ca('Vé sự kiện: ô ngày (tháng, ngày, thứ); loại trống là Tiệc; loại trùng máy chủ', () => {
  la('ô ngày', oNgay('2026-11-22'), {thang: 'Tháng 11', ngay: '22', thu: 'CN'});
  la('chưa có ngày', oNgay(''), null);
  la('loại trống', loaiCua({}), 'tiec');
  la('loại lạ', loaiCua({loai_su_kien: 'x'}), 'tiec');
  la('ba loại', LOAI_SU_KIEN, {tiec: 'Tiệc', ra_mat: 'Ra mắt món', dien_gia: 'Diễn giả'});
});

console.log(`${dat} ca dat, ${hong} ca hong, tong ${dat + hong} ca.`);
if (hong) process.exitCode = 1;
