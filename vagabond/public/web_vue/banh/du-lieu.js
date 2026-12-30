/* Dữ liệu tĩnh của trang đặt bánh, chép nguyên từ banh.html cũ (nguồn gốc
   và lý do từng con số ghi ở bản cũ). Tên, giá, ảnh thật được làm tươi từ
   máy chủ qua tronMon(); danh sách ở đây chỉ là nền khi máy chủ chưa trả. */
import {ROSE, ANH_DUNG_CU, ANH_NEN_SO, ANH_PHU_KIEN} from './anh.js';

export const CONFIG = {
  messenger: 'https://m.me/thevagabond.saigon',
  prepHours: 4,      /* bếp cần tối thiểu 4 tiếng cho đơn trong ngày */
  tomorrowFrom: 13   /* đơn cho NGÀY MAI chỉ nhận từ 13h */
};

/* Thẻ Pancake shop 67355: xuất hoá đơn, bánh tặng. */
export const THE_XUAT_HOA_DON = 74;
export const THE_BANH_TANG = 68;
const CDN = 'https://content.pancake.vn/';
export const ANH_NEN = '/assets/vagabond/web_order/anh-bia.jpg';

/* Khung giờ = thẻ Pancake, id = giờ bắt đầu + 76. */
export const SLOTS = [
  {id: 83, t: '7h - 9h', from: 7}, {id: 84, t: '8h - 10h', from: 8}, {id: 85, t: '9h - 11h', from: 9},
  {id: 86, t: '10h - 12h', from: 10}, {id: 87, t: '11h - 13h', from: 11}, {id: 88, t: '12h - 14h', from: 12},
  {id: 89, t: '13h - 15h', from: 13}, {id: 90, t: '14h - 16h', from: 14}, {id: 91, t: '15h - 17h', from: 15},
  {id: 92, t: '16h - 18h', from: 16}, {id: 93, t: '17h - 19h', from: 17}, {id: 94, t: '18h - 20h', from: 18},
  {id: 95, t: '19h - 21h', from: 19}, {id: 96, t: '20h - 22h', from: 20}
];

export function cakesGoc() {
  return [
    {k: 'CANDLE', img: CDN + '2-2606/2026/6/30/139b1df386ce67703afce4788cf08cdef7a420be.png',
      desc: 'Nền 70% Callebaut Dark Chocolate Crunch giòn đậm vị, Extra Brute Cocoa Biscuit Sponge đắng sâu. Pistachio Chantilly Cream và Pistachio Praliné bùi béo tạo lớp tương phản. Mocha Ganache Montée cà phê chocolate phủ mượt trên cùng. Thổi bay đi rồi nếm.',
      layers: [['70% Callebaut Dark Chocolate Crunch', 'Lớp sô cô la đen 70% giòn'], ['Extra Brute Cocoa Biscuit Sponge', 'Cốt bánh bông lan ca cao đắng sâu'],
        ['Pistachio Chantilly Cream', 'Kem Chantilly hạt dẻ cười'], ['Pistachio Praliné', 'Praliné hạt dẻ cười'], ['Mocha Ganache Montée', 'Ganache đánh bông vị cà phê sô cô la']],
      sizes: [{cm: 12, p: 650000, id: 'BAWC00139'}, {cm: 16, p: 880000, id: 'BAWC00140'}, {cm: 18, p: 1100000, id: 'BAWC00141'}]},
    {k: 'Phi Tử Tiếu', img: CDN + '2-2606/2026/6/15/91be1cf434f8adadd8782baab5422eee03463a84.png',
      desc: 'Phi Tử Tiếu, nụ cười Dương Quý Phi, cũng là giống vải thiều quý nhất. Almond Ladyfinger và Castella Sponge ẩm mềm, Butter Streusel giòn bùi. Earl Grey Chantilly thơm bergamot, Raspberry Lychee Confit và Pu Nhi Plum Compote chua ngọt.',
      layers: [['Almond Ladyfinger', 'Vòng bánh sâm-panh hạnh nhân'], ['Castella Sponge', 'Cốt bánh bông lan Castella'], ['Pure Butter Streusel', 'Lớp vụn bơ giòn'],
        ['Earl Grey Chantilly', 'Kem Chantilly vị trà Bá tước'], ['Raspberry & Lychee Confit', 'Vải hầm phúc bồn tử'], ['Pu Nhi Plum Compote', 'Mận hậu Pu Nhi nấu chậm'], ['Fresh Cherry', 'Cherry tươi theo mùa']],
      sizes: [{cm: 12, p: 660000, id: 'BAWC00135'}, {cm: 16, p: 880000, id: 'BAWC00136'}, {cm: 18, p: 1060000, id: 'BAWC00137'}, {cm: 20, p: 1300000, id: 'BAWC00138'}]},
    {k: 'Roman de la Rose', img: ROSE, seasonal: 'Bánh theo mùa',
      desc: 'Sô cô la đen nguyên chất gặp cherry dại và phúc bồn tử. Bánh đọc như một bài thơ tình thời Trung cổ.',
      layers: [['80% Dark Chocolate Biscuit', 'Bánh giòn sô cô la đen nguyên chất 80%'], ['Wild Cherry Compoté', 'Mứt quả cherry dại nấu chậm'],
        ['Raspberry Ganache Monteé', 'Kem mềm vị phúc bồn tử'], ['36% Milk Chocolate Cremeux', 'Kem mềm vị sô cô la sữa 36% cacao']],
      sizes: [{cm: 12, p: 660000, id: 'BAWC00066', serve: '2-4 người'}, {cm: 16, p: 880000, id: 'BAWC00067', serve: '6-8 người'}, {cm: 18, p: 1060000, id: 'BAWC00068', serve: '8-10 người'}]},
    {k: 'Kankin', img: CDN + '2-2604/2026/4/16/17b4c63d0601ba527e237131c0860ad0f167cb8b.jpg',
      desc: 'Avocado Mousse béo mịn bao trọn thân bánh hình dạng Saint-Honoré, nền Vanilla Sponge ẩm mềm. Pistachio Kataifi Crunch giòn sợi và 70% Dark Chocolate Crunch tạo lớp giòn tương phản. Avocado Chantilly mát nhẹ, điểm Craquelin Choux vỏ giòn rụm trên cùng.',
      layers: [['Avocado Mousse', 'Mousse bơ'], ['Vanilla Sponge', 'Cốt bánh bông lan vani'], ['Pistachio Kataifi Crunch', 'Sợi Kataifi hạt dẻ cười giòn'],
        ['70% Dark Chocolate Crunch', 'Lớp sô cô la đen 70% giòn'], ['Avocado Chantilly', 'Kem Chantilly bơ'], ['Craquelin Choux', 'Bánh su vỏ giòn']],
      sizes: [{cm: 12, p: 680000, id: 'BAWC00122'}, {cm: 16, p: 910000, id: 'BAWC00123'}, {cm: 18, p: 1090000, id: 'BAWC00124'}]},
    {k: 'BOHOL Cheesecake', img: CDN + '2-2604/2026/4/8/85760695886bee709e8e23064b23c69891918140.jpg',
      sizes: [{cm: 12, p: 600000, id: 'BAWC00125'}, {cm: 16, p: 750000, id: 'BAWC00126'}, {cm: 18, p: 1060000, id: 'BAWC00120'}]},
    {k: 'MEKONG Cheesecake', img: CDN + '2-2604/2026/4/14/9a782d9a301b7f2be3bfd2891f699943f786ffdf.png',
      sizes: [{cm: 12, p: 600000, id: 'BAWC00117'}, {cm: 16, p: 750000, id: 'BAWC00118'}, {cm: 18, p: 1060000, id: 'BAWC00119'}]},
    {k: 'VERGER Cheesecake', img: CDN + '2-2605/2026/5/8/23464664f9a9f707557968343d22124a6f43a076.jpg',
      sizes: [{cm: 12, p: 600000, id: 'BAWC00127'}, {cm: 16, p: 750000, id: 'BAWC00128'}, {cm: 18, p: 1060000, id: 'BAWC00129'}]},
    {k: 'Meraki', img: CDN + '2-2604/2026/4/29/ef3303b65f4a7a68064cf6590eb223ad51a93be6.png',
      sizes: [{cm: 16, p: 740000, id: 'BAWC00131'}, {cm: 18, p: 1060000, id: 'BAWC00132'}]}
  ];
}

/* Đồ kèm theo mỗi bánh, đã gồm trong giá (chỉ để hiện). Tên, dòng phụ đi qua t()
   lúc vẽ; ảnh là ô ảnh `ka` Marketing tải ở trình biên tập (thẻ Trang và chữ), ô
   trống thì dùng ảnh có sẵn `i`, không có ảnh có sẵn thì hiện chữ.
   v597 (Minh Vũ báo): khách tưởng phải mua thêm hộp, túi; hộp và túi lấy đúng ảnh
   của dòng mua thêm, một nguồn ảnh.
   v693 (anh Việt chốt 26/11/2026): đồ kèm bánh mùa Giáng sinh. Chữ "nâu champagne",
   "xanh turquoise" đúng như anh chốt.
   v697 (anh Việt chốt 27/11/2026, Danh sách cố định): danh mục cố định MỘT nguồn
   cho trang khách, giỏ hàng và trình biên tập (thẻ Bánh). Mỗi bánh Marketing tích
   chọn đồ kèm, bánh nhiều size chọn áp cho size nào; chưa chọn thì theo KEM_MAC_DINH.
   Túi Panettone tách hai ô ảnh (Minh Vũ báo 27/11): bánh lớn giữ ô cũ anh_mv_tui_pan
   (ảnh đã tải không mất), bánh Mini có ô mới. Mã `ma` trùng banh_web.MA_KEM. */
export const DO_KEM = [
  {ma: 'hop_banh', k: 'pk_hop_banh', ka: 'anh_pk_hop_banh', n: 'Hộp bánh', ks: 'pk_hop_banh_mo', sub: 'hộp giấy Vagabond, vừa size bánh', i: ANH_PHU_KIEN.BAPK00016},
  {ma: 'tui_vai', k: 'pk_tui_vai', ka: 'anh_pk_tui_vai', n: 'Túi vải đen The Vagabond', ks: 'pk_tui_vai_mo', sub: 'xách đi tiện, dùng lại được', i: ANH_PHU_KIEN.BAPK00015},
  {ma: 'dao_go', k: 'phu_kien_262b4eaaa', ka: 'anh_pk_dao', n: 'Dao gỗ cắt bánh', ks: '', sub: '', i: ANH_DUNG_CU[2]},
  {ma: 'nen_xoan', k: 'phu_kien_e0fe21772', ka: 'anh_pk_nen_xoan', n: 'Nến xoắn', ks: 'pk_nen_xoan_mo', sub: 'vỉ 6 cây', i: ANH_DUNG_CU[0]},
  {ma: 'co_cam', k: 'phu_kien_8034a0777', ka: 'anh_pk_co_cam', n: 'Cờ cắm in lời chúc', ks: 'pk_co_cam_mo_681', sub: 'lời chúc chọn ở bước Thông tin đơn hàng', i: ANH_DUNG_CU[1]},
  {ma: 'hop_pan_lon', k: 'mv_kem_hop_pan_lon', ka: 'anh_mv_hop_pan_lon', n: 'Hộp màu nâu champagne', ks: 'mv_kem_hop_pan_lon_mo', sub: 'hộp riêng cho bánh lớn', i: ''},
  {ma: 'hop_pan_mini', k: 'mv_kem_hop_pan_mini', ka: 'anh_mv_hop_pan_mini', n: 'Hộp màu xanh turquoise', ks: 'mv_kem_hop_pan_mini_mo', sub: 'hộp riêng cho bánh Mini', i: ''},
  {ma: 'tui_pan_lon', k: 'mv_kem_tui_pan', ka: 'anh_mv_tui_pan', n: 'Túi Panettone', ks: 'mv_kem_tui_pan_mo', sub: 'túi riêng cho hộp bánh lớn', i: ''},
  {ma: 'tui_pan_mini', k: 'mv_kem_tui_pan_mini', ka: 'anh_mv_tui_pan_mini', n: 'Túi Panettone Mini', ks: 'mv_kem_tui_pan_mini_mo', sub: 'túi riêng cho hộp bánh Mini', i: ''},
  {ma: 'thiep_noel', k: 'mv_kem_thiep_noel', ka: 'anh_mv_thiep_noel', n: 'Thiệp Giáng sinh', ks: 'mv_kem_thiep_mo', sub: 'miễn phí, ghi lời ở bước Thông tin đơn hàng', i: ''},
  {ma: 'hop_buche', k: 'mv_kem_hop_buche', ka: 'anh_mv_hop_buche', n: 'Hộp Bûche', ks: 'mv_kem_hop_buche_mo', sub: 'hộp riêng cho bánh Bûche', i: ''},
  {ma: 'tui_buche', k: 'mv_kem_tui_buche', ka: 'anh_mv_tui_buche', n: 'Túi Bûche', ks: 'mv_kem_tui_buche_mo', sub: 'túi riêng cho hộp Bûche', i: ''},
  {ma: 'thiep_buche', k: 'mv_kem_thiep_buche', ka: 'anh_mv_thiep_buche', n: 'Thiệp Bûche', ks: 'mv_kem_thiep_mo', sub: 'miễn phí, ghi lời ở bước Thông tin đơn hàng', i: ''}
];
const KEM_THEO_MA = Object.fromEntries(DO_KEM.map(x => [x.ma, x]));
/* Đồ kèm khi Marketing chưa chọn cho bánh (bản ghi chưa có ô kem_theo). `chi`: chỉ
   size lớn ('lon') hay chỉ size Mini ('mini'), nhận theo chữ "Mini" trong Nhãn size.
   v697 (nhân viên báo 27/11): Bûche có thêm nến xoắn, dao gỗ, cờ cắm như bánh kem. */
export const KEM_MAC_DINH = {
  thuong: ['hop_banh', 'tui_vai', 'dao_go', 'nen_xoan', 'co_cam'].map(ma => ({ma})),
  panettone: [{ma: 'hop_pan_lon', chi: 'lon'}, {ma: 'hop_pan_mini', chi: 'mini'}, {ma: 'tui_pan_lon', chi: 'lon'}, {ma: 'tui_pan_mini', chi: 'mini'}, {ma: 'thiep_noel'}],
  buche: ['hop_buche', 'tui_buche', 'thiep_buche', 'dao_go', 'nen_xoan', 'co_cam'].map(ma => ({ma}))
};
export const laSizeMini = nhan => /mini/i.test(String(nhan || ''));
/* MỘT phép cho mục Kèm theo mỗi bánh (trang bánh thường, tab In season), dòng "Đã
   gồm" trong giỏ và ô chọn ở trình biên tập.
   dsDat: ô kem_theo của bánh ([{ma, size}], size '' là mọi size) hoặc null khi
   Marketing chưa chọn. Mảng rỗng là bánh không kèm gì (giá trị người dùng đã chọn).
   loai: '' bánh thường, 'panettone', 'buche'. sizeMa, nhanSize: size đang xem. */
export function kemCho(dsDat, loai, sizeMa, nhanSize) {
  if (Array.isArray(dsDat)) {
    const thay = new Set();
    return dsDat.filter(x => x && KEM_THEO_MA[x.ma] && (!x.size || x.size === sizeMa) && !thay.has(x.ma) && thay.add(x.ma)).map(x => KEM_THEO_MA[x.ma]);
  }
  const mini = laSizeMini(nhanSize);
  const ds = KEM_MAC_DINH[loai === 'panettone' || loai === 'buche' ? loai : 'thuong'];
  return ds.filter(x => !x.chi || x.chi === (mini ? 'mini' : 'lon')).map(x => KEM_THEO_MA[x.ma]);
}
/* Mặc định trải ra từng mã size (trình biên tập hiện ô đã tích theo mặc định).
   sizes: [{ma, nhan}]. Đồ áp cho mọi size thì size ''. */
export function kemMacDinhTheoSize(loai, sizes) {
  const ds = KEM_MAC_DINH[loai === 'panettone' || loai === 'buche' ? loai : 'thuong'];
  const ra = [];
  ds.forEach(x => {
    if (!x.chi) { ra.push({ma: x.ma, size: ''}); return; }
    (sizes || []).filter(s => laSizeMini(s.nhan) === (x.chi === 'mini')).forEach(s => ra.push({ma: x.ma, size: s.ma}));
  });
  return ra;
}
/* Ô ảnh thiệp của từng chiếc bánh mùa vụ ở bước Thông tin đơn hàng (cùng ô ảnh với mục Kèm theo). */
export const THIEP_MUA = {panettone: KEM_THEO_MA.thiep_noel, buche: KEM_THEO_MA.thiep_buche};

/* Dĩa, nĩa tặng kèm cho cả đơn ở trang Thông tin đơn hàng (anh Việt 20/11/2026).
   Mã món lấy từ kho/thuan.js (một nguồn với danh sách gửi máy chủ). Ảnh là ảnh
   dụng cụ đang dùng trên web. */
export const DUNG_CU_DON = [
  {k: 'dia', ka: 'anh_dc_dia', kt: 'dc_don_dia', n: 'Dĩa giấy bã mía', i: ANH_DUNG_CU[4]},
  {k: 'nia', ka: 'anh_dc_nia', kt: 'dc_don_nia', n: 'Nĩa gỗ', i: ANH_DUNG_CU[3]}
];

/* Hướng dẫn chọn size (poster Serving & Cutting Guide của bếp). Chữ sửa trong Editor. */
export const HUONG_SIZE = [
  {cm: 12, lat: 4, mieng: '4', nguoi: '2 - 4'},
  {cm: 16, lat: 8, mieng: '8', nguoi: '6 - 8'},
  {cm: 18, lat: 12, mieng: '12', nguoi: '8 - 10'},
  {cm: 20, lat: 16, mieng: '14 - 16', nguoi: '10 - 12'}
];

/* Nến số BAPK00003..12 và phụ kiện mua thêm (nhóm BAPK Pancake). */
export const NUMS = [0, 1, 2, 3, 4, 5, 6, 7, 8, 9].map(n => ({n, id: 'BAPK000' + String(3 + n).padStart(2, '0'), ka: 'anh_nen_so_' + n, p: 17000, img: ANH_NEN_SO[n]}));
/* v731: chấm màu của hàng Màu bánh, theo TÊN màu trong danh mục món (viết thường). Màu
   chưa có ở đây vẫn chọn được, chỉ không có chấm. Danh sách màu và giá máy chủ trả. */
export const MAU_BANH_HEX = {'xanh dương': '#5B9BD5', 'đỏ': '#D8342C', 'hồng': '#F2A7C3', 'xanh lá': '#6DBE7B', 'vàng': '#F4CF4E', 'đen': '#1A1A1A', 'tím': '#9B7FD1'};
export const ADDONS = [
  {k: 'phu_kien_9908ba265', n: 'Nến xoắn (vỉ 6 cây)', id: 'BAPK00001', p: 11000, du_phong: true},
  {k: 'phu_kien_f5af63739', n: 'Nón sinh nhật', id: 'BAPK00024', p: 20000},
  {k: 'phu_kien_55065e4f5', n: 'Sash sinh nhật', id: 'BAPK00025', p: 40000},
  {k: 'phu_kien_9ed7b3e1a', n: 'Hộp bánh kem', id: 'BAPK00016', p: 22000, du_phong: true},
  {k: 'phu_kien_4decf2ff4', n: 'Túi vải đen The Vagabond', id: 'BAPK00015', p: 17000, du_phong: true}
].map(a => ({...a, ka: 'anh_mua_' + a.id.toLowerCase(), img: ANH_PHU_KIEN[a.id]}));
/* v681 (BẢN 2 mục 1.2, 2.1): thiệp ép kim không còn là món mua thêm ở trang chọn
   bánh; khách chọn cho TỪNG CHIẾC ở bước Thông tin đơn hàng. Mã món giữ nguyên
   trên ERPNext, chỉ đổi tên hiện trên web. Giá thật máy chủ trả (cau_hinh_web
   gia_thiep_ep_kim); số dưới đây chỉ dùng tới lúc nạp xong cấu hình. */
export const THIEP_EP_KIM = {id: 'BAPK00002', ka: 'anh_thiep_ep_kim', k: 'thiep_ep_kim_ten', n: 'Thiệp sinh nhật ép kim', p: 17000, img: ANH_PHU_KIEN.BAPK00002};

/* v681 (BẢN 2 mục 2.5): viên chọn nhanh của Ghi chú cho bếp và người giao. Chức
   năng chạy theo MÃ (ma), nhãn marketing sửa ở trình biên tập (khoá k). giao:
   chỉ hiện khi Giao tận nơi. the: thẻ Pancake gắn kèm (van_don đọc ra cờ Gọi
   trước, Chụp ảnh trước). */
export const GHI_CHU_NHANH = [
  {ma: 'goi_truoc', k: 'gc_goi_truoc', n: 'Gọi trước khi giao', giao: true, the: 33},
  {ma: 'gui_le_tan', k: 'gc_gui_le_tan', n: 'Không ai nghe máy thì gửi lễ tân', giao: true},
  {ma: 'chup_hinh', k: 'gc_chup_hinh', n: 'Chụp hình bánh gửi trước', giao: true, the: 32},
  {ma: 'gio_tre_nhat', k: 'gc_gio_tre_nhat', n: 'Có giờ trễ nhất', giao: true},
  {ma: 'di_ung', k: 'gc_di_ung', n: 'Có người dị ứng', giao: false}
];
/* Thẻ Pancake "Viết thiệp" (TEN_THE ở don_hang.py): gắn khi có chiếc cần viết lời lên thiệp. */
export const THE_VIET_THIEP = 98;
/* Ảnh mẫu cờ cắm lời chúc (ảnh web đang dùng, 240 x 166). Marketing thay ở trình biên
   tập, ô ảnh anh_co_mau (thẻ Trang và chữ, nhóm Ảnh trên trang). */
export const ANH_CO = ANH_DUNG_CU[1];
/* v681 (anh Việt 21/11/2026): ảnh có sẵn của từng ô ảnh sửa được ở trình biên tập.
   MỘT nguồn: trang dùng anhWeb(ka, ảnh có sẵn), trình biên tập nạp bảng này để
   hiện ảnh đang dùng. Khoá trùng sổ nhãn chu-mac-dinh.json (cờ "anh"). */
export const ANH_O_MAC_DINH = Object.fromEntries([
  ...DO_KEM.map(x => [x.ka, x.i]), ...DUNG_CU_DON.map(x => [x.ka, x.i]),
  ...NUMS.map(x => [x.ka, x.img]), ...ADDONS.map(x => [x.ka, x.img]),
  [THIEP_EP_KIM.ka, THIEP_EP_KIM.img], ['anh_co_mau', ANH_CO], ['anh_thiep_nho', ''],
  /* v769 (#704): hai ảnh phần mở đầu trang Bánh sỉ (si/app.js ANH_SI); chưa tải thì không có khối ảnh. */
  ['anh_si_croissant', ''], ['anh_si_mat_cat', ''],
  /* v1225 (#760): banner Birthday Concierge ở trang Thành viên (thanh-vien.js anhO). */
  ['anh_tv_bellboy', '/assets/vagabond/web_order/hoa-tiet/bellboy.webp?v=1225'],
  /* v1224 (#760): Hộ chiếu bánh ở trang Thành viên (thanh-vien.js anhO). */
  ...['bia', 'troi', 'sao'].map(x => ['anh_hc_' + x, '/assets/vagabond/web_order/ho-chieu/' + x + '.webp?v=1224']),
  ...[0, 1, 2, 3, 4, 5, 6, 7, 8, 9].map(i => ['anh_hc_hanh_tinh_' + i, '/assets/vagabond/web_order/ho-chieu/hanh-tinh-' + i + '.webp?v=1224'])
]);
/* v681 (BẢN 2 mục 2.7): logo cách thanh toán là tệp trong repo, không gọi link ngoài
   lúc chạy. Visa, Mastercard, JCB: payrexx/payment-logos (CC0). Napas, VietQR: logo chính
   thức tải từ napas.com.vn, bọc trong SVG cùng tên (ảnh nhúng, không gọi link ngoài). */
const logo = ten => new URL('./logo-tt/' + ten + '.svg', import.meta.url).href;
export const LOGO_TT = {
  vietqr: {src: logo('vietqr'), ten: 'VietQR'}, visa: {src: logo('visa'), ten: 'Visa'},
  mastercard: {src: logo('mastercard'), ten: 'Mastercard'}, jcb: {src: logo('jcb'), ten: 'JCB'}, napas: {src: logo('napas'), ten: 'Napas'},
  /* v799 (anh Việt 13/12/2026): OnePay đã bật Apple Pay, Google Pay, Samsung Pay cho tiệm. Logo lấy từ bộ
     logo OnePay gửi tiệm, giữ nguyên hình. Amex, UnionPay chưa bật nên không hiện. */
  applepay: {src: logo('applepay'), ten: 'Apple Pay'}, googlepay: {src: logo('googlepay'), ten: 'Google Pay'}, samsungpay: {src: logo('samsungpay'), ten: 'Samsung Pay'}
};

export const DAYS = ['Chủ nhật', 'Thứ 2', 'Thứ 3', 'Thứ 4', 'Thứ 5', 'Thứ 6', 'Thứ 7'];

export const PICKUPS_GOC = [
  {id: 'bep-tan-son-hoa', n: 'Bếp Tân Sơn Hoà', a: '307/1 Nguyễn Văn Trỗi, P. Tân Sơn Hoà'},
  {id: 'cua-hang-sai-gon', n: 'Cửa hàng Sài Gòn', a: '9 Trần Cao Vân, P. Sài Gòn'}
];

/* v638 (anh Việt 04/11/2026): khách trả ngay trên web (v675: ba cách, không còn tiền mặt). `the`: đi qua
   cổng OnePay (cổng tắt thì ẩn). Giá trị gửi máy chủ đúng như `k`. */
export const PAYS = [
  {k: 'bank', kn: 'dat_banh_983bba817', n: 'Chuyển khoản', kd: 'pt_ck_mo_681', d: 'Mở app ngân hàng hoặc quét mã QR để chuyển khoản.', ic: 'landmark', logo: ['vietqr'], logoChu: 'pt_ck_logo_chu'},
  {k: 'card', the: true, ic: 'credit-card', logo: ['visa', 'mastercard', 'jcb', 'applepay', 'googlepay', 'samsungpay'], kn: 'dat_banh_pt_the_qt', n: 'Thẻ tín dụng, ghi nợ quốc tế', kd: 'dat_banh_pt_the_qt_mo', d: 'Visa, Mastercard, JCB, Apple Pay, Google Pay, Samsung Pay. Trả ngay trên trang bảo mật OnePay sau khi gửi đơn'},
  {k: 'atm', the: true, ic: 'wallet-cards', logo: ['napas'], kn: 'dat_banh_pt_atm', n: 'Thẻ ATM nội địa', kd: 'dat_banh_pt_atm_mo', d: 'Thẻ ngân hàng Việt Nam (Napas) đã mở thanh toán trực tuyến, qua cổng OnePay'},
  /* v808 (anh Việt 14/12/2026): khách đặt cùng nhân viên ở quầy. `quay`: chỉ hiện khi ô Mã giới thiệu là số
     nhân viên (máy chủ trả tên), máy chủ kiểm lại khi nhận đơn. */
  {k: 'quay', quay: true, ic: 'store', logo: [], kn: 'dat_banh_pt_quay', n: 'Trả tại cửa hàng', kd: 'dat_banh_pt_quay_mo', d: 'Tiền mặt hoặc quẹt thẻ tại quầy. Dành cho đơn đặt cùng nhân viên cửa hàng'}
];
/* v675 (anh Việt 19/11/2026): đơn web chỉ nhận thanh toán trước, bỏ Tiền mặt khi
   nhận bánh. Đơn cũ đã chọn tiền mặt vẫn đọc được ở biên nhận (máy chủ giữ nhãn). */

/* Điểm lấy hàng máy chủ trả về (diem_lay) -> tên cho khách. */
export const TEN_DIEM = {
  'Bep Vagabond': ['dat_banh_bd6afbdb9', 'Bếp Nguyễn Văn Trỗi'],
  'Cua hang Sai Gon': ['dat_banh_5dda87f4a', 'Cửa hàng Trần Cao Vân']
};

/* Lý do máy chủ trả về -> câu cho khách. */
export const LY_DO = {
  khong_con_diem_nhan: ['dat_banh_khong_con_diem_nhan', 'Hiện chưa nhận tự đến lấy. Quý khách chọn giao tận nơi.'],
  diem_nhan_khong_con: ['dat_banh_diem_nhan_khong_con', 'Điểm nhận bánh vừa thay đổi. Quý khách tải lại trang rồi chọn lại điểm nhận.'],
  chua_dien_khoa_pancake: ['dat_banh_dda0df2c0', 'Hệ thống của chúng tôi đang trục trặc.'],
  gio_hang_rong: ['dat_banh_d3470ca1b', 'Giỏ hàng trống hoặc món đã hết mã.'],
  thieu_ten_hoac_so_dien_thoai: ['dat_banh_3261b803a', 'Thiếu tên hoặc số điện thoại.'],
  thieu_dia_chi_giao: ['dat_banh_1c040d123', 'Thiếu địa chỉ giao.'],
  ngoai_vung_giao: ['dat_banh_f578cc0d6', 'Địa chỉ này chưa hỗ trợ giao hàng đảm bảo, vui lòng nhận tại cửa hàng'],
  khong_tim_thay_ma_hang: ['dat_banh_35ec19a18', 'Một món trong giỏ không tra được mã bán hàng, chúng tôi sẽ kiểm tra lại ngay.'],
  chua_dien_toa_do_diem_lay: ['dat_banh_dda0df2c0', 'Hệ thống của chúng tôi đang trục trặc.'],
  pancake_tu_choi: ['dat_banh_3baaae33b', 'Hệ thống bán hàng của chúng tôi từ chối đơn này.'],
  pancake_loi: ['dat_banh_4d688887d', 'Không kết nối được với hệ thống bán hàng.'],
  du_lieu_khong_doc_duoc: ['dat_banh_dd0cf091b', 'Dữ liệu đơn bị lỗi.'],
  thieu_du_lieu: ['dat_banh_cdfac34b3', 'Dữ liệu đơn bị thiếu.'],
  can_tai_lai_trang: ['dat_banh_b608d6713', 'Trang đặt bánh vừa được cập nhật. Quý khách tải lại trang rồi gửi lại, giỏ hàng cần chọn lại.'],
  chua_dong_y_chinh_sach: ['dat_banh_ea9153cee', 'Quý khách chọn ô đồng ý ngay trên nút gửi.'],
  het_hang_mua_vu: ['dat_banh_b221cfead', 'Một món mùa vụ trong giỏ vừa hết phần. Quý khách bớt số lượng rồi gửi lại.'],
  /* v693: lịch nhận và sốt chấm của hàng mùa vụ (mua_vu_web.py); máy chủ gửi kèm câu cụ thể. */
  ngay_mua_vu: ['mv_ly_ngay', 'Ngày nhận chưa đúng lịch của bánh mùa Giáng sinh trong giỏ. Quý khách chọn lại ngày nhận.'],
  sot_qua_so: ['mv_ly_sot', 'Mỗi bánh Panettone chọn tối đa 2 hũ sốt. Quý khách bớt sốt rồi gửi lại.'],
  sl_mua_qua_tran: ['mv_ly_sl', 'Mỗi đơn trên web nhận tối đa 20 cho mỗi loại bánh hoặc sốt mùa vụ. Quý khách bớt số lượng rồi gửi lại.'],
  /* v667: món của đợt Đặc biệt tuần này (dac_biet_tuan.py). */
  dac_biet_chua_mo: ['dbt_ly_chua_mo', 'Món cuối tuần chưa mở đơn. Quý khách quay lại khi mở đơn nhé.'],
  dac_biet_da_chot: ['dbt_ly_da_chot', 'Món cuối tuần đã chốt đơn tuần này. Quý khách bỏ món này khỏi giỏ để gửi phần còn lại.'],
  dac_biet_sai_ngay: ['dbt_ly_sai_ngay', 'Món cuối tuần chỉ giao, nhận vào ngày giao của đợt. Quý khách chọn lại ngày nhận.'],
  dac_biet_het_suat: ['dbt_ly_het_suat', 'Món cuối tuần vừa hết số lượng nhận. Quý khách bớt số lượng hoặc bỏ món này rồi gửi lại.'],
  /* v761: link form đặt bánh Sales gửi (form_khach_thuan.LOI, cùng câu). */
  form_khong_co: ['form_ly_khong_co', 'Link đặt bánh này không đúng. Quý khách nhắn chúng tôi để nhận link mới.'],
  form_het_han: ['form_ly_het_han', 'Link đặt bánh đã hết hạn. Quý khách nhắn chúng tôi để nhận link mới.'],
  form_da_gui: ['form_ly_da_gui', 'Đơn từ link này đã gửi tới chúng tôi. Quý khách cần đổi gì xin nhắn chúng tôi.'],
  form_da_huy: ['form_ly_da_huy', 'Link đặt bánh này đã được thay bằng link mới. Quý khách mở link mới nhất chúng tôi gửi.'],
  form_dia_chi: ['form_ly_dia_chi', 'Địa chỉ đã chọn không còn trong sổ. Quý khách chọn lại hoặc gõ địa chỉ mới.']
};

/* Nhãn câu có số (v532), mặc định TRÙNG noi_dung_web.NHAN. */
export const NHAN_MAC_DINH = {
  cau_co_san: '{so} bánh có sẵn',
  cau_nhan_tu: 'nhận từ {khung}',
  cau_het_khung: 'hôm nay đã hết khung giờ nhận',
  cau_chuan_bi: 'Bếp cần khoảng {gio} tiếng để chuẩn bị và đóng gói, nên hôm nay nhận được từ khung {khung} trở đi.',
  cau_chuan_bi_het: 'Hôm nay đã hết khung giờ nhận. Quý khách vui lòng chọn ngày mai.'
};
