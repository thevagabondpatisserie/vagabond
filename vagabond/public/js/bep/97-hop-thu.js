/* ==================== 95. Chat tư vấn khách (v729) ====================

   Anh Việt giao 06/12/2026, duyệt đủ 9 bản vẽ 07/12/2026: Sales trả lời khách
   Facebook, Instagram, Zalo OA, WhatsApp ngay trong app, xem tổng quan khách
   và lên đơn cạnh hội thoại. Thay Pancake dần, giữ Pancake qua Noel.

   Màn:
     scrHopThu          danh sách hội thoại (máy rộng từ 1100 px: ba cột)
     scrHoiThoai(ht)    một hội thoại, câu trợ lý soạn, ô soạn tin
     scrKhachHt(ht, n)  thẻ Thông tin (n = 0) và Tạo đơn (n = 1)
     scrGiaiDoanKhach   phễu giai đoạn và việc cần làm hôm nay
     scrCaiDatTroLy     chế độ trợ lý, tin quan trọng, giờ làm, sổ tay Sales

   Luật của màn này (máy chủ chặn lại lần nữa, đây chỉ là chỗ hiện):
     - không bao giờ gõ số tài khoản ngân hàng vào chat: khách trả bằng mã QR
       của đúng đơn (nút Gửi QR); máy chủ chặn câu có dãy số giống số tài khoản;
     - hết cửa sổ nhắn của kênh thì khoá ô soạn, bảo Sales gọi hoặc nhắn Zalo;
     - mỗi lần bấm Gửi mang một khoá gửi, bấm hai lần chỉ đi một tin.
   Số đếm, tổng tiền, trạng thái đều do máy chủ tính; màn chỉ hiện. */

var HTK_M = 'vagabond.hop_thu_khach.', HTK_D = 'vagabond.hop_thu_don.', HTK_T = 'vagabond.hop_thu_tro_ly.', HTK_D_SUA = 'vagabond.sua_don.';
var HTK_TEN_KENH = { facebook: 'Facebook', instagram: 'Instagram', facebook_so: 'Facebook Sonneto', instagram_so: 'Instagram Sonneto', tiktok: 'TikTok', zalo: 'Zalo', zalo_cn: 'Zalo cá nhân', zalo_rieng: 'Zalo riêng', whatsapp: 'WhatsApp', form_qc: 'Form quảng cáo' };
var HTK_LOGO = {
  facebook: '/assets/vagabond/images/kenh-mxh/facebook.svg',
  instagram: '/assets/vagabond/images/kenh-mxh/instagram.svg',
  facebook_so: '/assets/vagabond/images/kenh-mxh/facebook.svg',
  instagram_so: '/assets/vagabond/images/kenh-mxh/instagram.svg',
  tiktok: '/assets/vagabond/images/kenh-mxh/tiktok.svg',
  zalo: '/assets/vagabond/web_order/logo-kenh/zalo.png',
  zalo_cn: '/assets/vagabond/images/kenh-mxh/zalo-ca-nhan.png',
  zalo_rieng: '/assets/vagabond/images/kenh-mxh/zalo-ca-nhan.png',
  whatsapp: '/assets/vagabond/images/kenh-mxh/whatsapp.svg'
};
/* Bộ lọc danh sách, giữ khi quay lại màn. */
var HTK_LOC = { tt: '', kenh: '', so_ngay: 1, tim: '', giai_doan: '', loai: '', sdt: '', sales: '', xep: '' };
/* Sang từ màn khác với một bộ lọc định sẵn: bỏ bộ lọc cũ để không giấu bớt khách. Giữ cách xếp. */
function htkLocSach() { ['tt', 'kenh', 'giai_doan', 'loai', 'sdt', 'sales'].forEach(function (k) { HTK_LOC[k] = ''; }); }
/* Gõ ô tìm thì tìm trong mọi ngày (chip Mọi lúc sáng lên), xoá chữ thì về khoảng ngày trước đó. Đang tìm mà tự bấm chip ngày
   thì theo chip. THUẦN. */
function htkDatTim(L, chu) {
  if (chu && !L.tim && +L.so_ngay) { L.ngay_cu = +L.so_ngay; L.so_ngay = 0; }
  if (!chu && L.ngay_cu != null) { L.so_ngay = L.ngay_cu; L.ngay_cu = null; }
  L.tim = chu;
}
/* Kênh của Trang Sonneto (anh Việt 29/12/2026): cùng nền tảng, khác thương hiệu, nên dòng khách có nhãn riêng. */
function htkLaSo(k) { return k === 'facebook_so' || k === 'instagram_so'; }
/* Hai hiệu trong Madeleine (anh Việt chọn 31/12/2026): nhãn dọc cạnh trái từng khách, hai chip lọc đầu hàng.
   Lọc theo hiệu đi qua bộ lọc Kênh sẵn có, không thêm bộ lọc thứ hai. */
var HTK_HIEU = [{ ma: 'vgb', ten: 'Vagabond', kenh: '!facebook_so|instagram_so' }, { ma: 'so', ten: 'Sonneto', kenh: 'facebook_so|instagram_so' }];
function htkHieu(k) { return HTK_HIEU[htkLaSo(k) ? 1 : 0]; }
function htkHieuLoc(v) { var x = String(v || '').replace('instagram_so|facebook_so', 'facebook_so|instagram_so'); return HTK_HIEU.filter(function (t) { return t.kenh === x; })[0] || null; }
function htkHieuChip(d) {
  var dang = htkHieuLoc(HTK_LOC.kenh), dem = d.dem_hieu || {};
  return HTK_HIEU.map(function (t) {
    var on = !!dang && dang.ma === t.ma;
    return '<button type="button" class="chip hk-xhc ' + t.ma + (on ? ' on' : '') + '" data-hkhieu="' + t.ma + '" aria-pressed="' + on + '" title="Chỉ xem khách nhắn ' + t.ten + '"><i></i>' + t.ten + ' <b>' + (dem[t.ma] || 0) + '</b></button>';
  }).join('');
}
var HTK_GD = { kenh: '', so_ngay: 7 };
/* Giờ kênh cho nhắn tính từ tin cuối của khách (cùng số với CUA_SO_GIO của máy chủ). */
var HTK_GIO_NHAN = { tiktok: '48 giờ', zalo: '7 ngày', zalo_cn: '30 ngày', zalo_rieng: '30 ngày' };
var HTK_MAY = 1100;

function htkIc(ten, co) { return typeof uiBSvg === 'function' ? uiBSvg(ten, co || 18) : ''; }
function htkLogo(k, co) {
  /* v1411 Form quảng cáo không phải ứng dụng nhắn tin nên dùng hình điện thoại: việc cần làm là gọi. */
  if (k === 'form_qc') return '<span class="hk-lg hk-lgf" role="img" aria-label="Form quảng cáo" style="width:' + co + 'px;height:' + co + 'px">' + htkIc('phone', Math.round(co * .62)) + '</span>';
  co = co || 18;
  return HTK_LOGO[k] ? '<img class="hk-lg" src="' + HTK_LOGO[k] + '" alt="' + h(HTK_TEN_KENH[k] || '') + '" width="' + co + '" height="' + co + '">' : '';
}
function htkChu(ten) {
  var w = String(ten || '').replace(/^(chị|anh|cô|chú|bạn|em|ms\.?|mr\.?|mrs\.?)\s+/i, '').trim().split(/\s+/).filter(Boolean);
  if (!w.length) return '?';
  var a = w.length > 1 ? w[w.length - 2].charAt(0) + w[w.length - 1].charAt(0) : w[0].slice(0, 2);
  return a.toUpperCase();
}
function htkAv(r, co) {
  co = co || 46;
  var ruot = r.anh_dai_dien ? '<img src="' + h(r.anh_dai_dien) + '" alt="" loading="lazy" referrerpolicy="no-referrer" data-chu="' + h(htkChu(r.ten_hien)) + '" onerror="this.replaceWith(this.dataset.chu)">' : h(htkChu(r.ten_hien));
  return '<div class="hk-av" style="width:' + co + 'px;height:' + co + 'px;flex-basis:' + co + 'px">' + ruot +
    (r.kenh ? '<span class="k">' + htkLogo(r.kenh, 14) + '</span>' : '') + '</div>';
}
/* THUẦN (v979): giới tính, ngày sinh khách khai trên kênh (Pancake trả), có gì hiện nấy. */
function htkHoSoKenh(x) { return [x.gioi_tinh_kenh, x.ngay_sinh_kenh ? 'sinh ' + x.ngay_sinh_kenh : ''].filter(Boolean); }
function htkTt(mau, chu, ic) { return '<span class="hk-tt ' + mau + '">' + (ic ? htkIc(ic, 14) : '') + h(chu) + '</span>'; }
/* Giờ của site (Việt Nam), máy chủ trả chuỗi 'YYYY-MM-DD HH:MM:SS'. */
function htkNgay(s) {
  if (!s) return null;
  var m = String(s).match(/^(\d{4})-(\d{2})-(\d{2})(?:[ T](\d{2}):(\d{2})(?::(\d{2}))?)?/);
  if (!m) return null;
  return new Date(+m[1], +m[2] - 1, +m[3], +(m[4] || 0), +(m[5] || 0), +(m[6] || 0));
}
function htkLuc(s) {
  var d = htkNgay(s);
  if (!d) return '';
  var giay = (Date.now() - d.getTime()) / 1000;
  if (giay < 60) return 'Vừa xong';
  if (giay < 3600) return Math.floor(giay / 60) + ' phút';
  var nay = new Date(); nay.setHours(0, 0, 0, 0);
  if (d >= nay) return Math.floor(giay / 3600) + ' giờ';
  var qua = new Date(nay.getTime() - 86400000);
  if (d >= qua) return 'Hôm qua';
  return ('0' + d.getDate()).slice(-2) + '/' + ('0' + (d.getMonth() + 1)).slice(-2);
}
function htkGio(s) {
  var d = htkNgay(s);
  if (!d) return '';
  var nay = new Date(); nay.setHours(0, 0, 0, 0);
  var g = ('0' + d.getHours()).slice(-2) + ':' + ('0' + d.getMinutes()).slice(-2);
  return d >= nay ? g : ('0' + d.getDate()).slice(-2) + '/' + ('0' + (d.getMonth() + 1)).slice(-2) + ' ' + g;
}
function htkNgayVn(s) {
  var d = htkNgay(s);
  return d ? ('0' + d.getDate()).slice(-2) + '/' + ('0' + (d.getMonth() + 1)).slice(-2) + '/' + d.getFullYear() : '';
}
/* v735 (anh Việt 07/12): ô Nhịp mua cũng cho biết khách chưa quay lại bao lâu so với nhịp. THUẦN.
 * Chưa có nhịp (dưới hai lần mua) hoặc chưa mua thì không hiện gì. */
function htkSoNhip(cachNgay, nhip) {
  if (cachNgay === null || cachNgay === undefined || !nhip) return null;
  if (cachNgay > nhip) return { mau: 'do', chu: 'Quá ' + (cachNgay - nhip) + ' ngày' };
  return { mau: 'xa', chu: 'Đúng nhịp' };
}
function htkLoi(e) { return (e && e.message) || 'Chưa làm được, thử lại sau ít phút.'; }
function htkKhoa() { return 'g' + Date.now().toString(36) + Math.random().toString(36).slice(2, 10); }
function htkRong() { return (window.innerWidth || 390) >= HTK_MAY; }

/* ---------- CSS: tiền tố hk- để không đụng lớp của màn khác ---------- */
function htkCss() {
  if (document.getElementById('hkCss')) return;
  var st = document.createElement('style'); st.id = 'hkCss';
  st.textContent = [
    '.hk-lg{width:18px;height:18px;object-fit:contain;flex:none;vertical-align:middle}',
    '.hk-tom{display:grid;grid-template-columns:1fr 1fr 1fr;gap:8px;padding:12px}',
    '.hk-tom button{min-width:0;min-height:72px;border:1px solid var(--ui-line,#e4e7ec);border-radius:18px;background:rgba(255,255,255,.75);padding:8px 6px;text-align:center;color:var(--ui-ink,#121619);cursor:pointer}',
    '.hk-tom button.on{border-color:var(--ui-ink,#121619);box-shadow:inset 0 0 0 1px var(--ui-ink,#121619)}',
    '.hk-tom b{display:block;font-size:28px;font-weight:700;line-height:1.05}',
    '.hk-tom span{display:block;font-size:13px;color:var(--ui-text-2,#5a6070);margin-top:2px}',
    '.hk-tom .do b{color:var(--ui-loi,#c0392b)}.hk-tom .va b{color:var(--ui-cho,#b7791f)}',
    '.hk-tim{display:flex;align-items:center;gap:8px;min-height:48px;border:1px solid var(--ui-line,#e4e7ec);border-radius:18px;background:#fff;padding:0 14px;margin:0 0 8px;color:var(--ui-text-3,#8a90a0)}',
    '.hk-tim input{flex:1;min-width:0;border:0;outline:0;background:transparent;font-size:15px;height:46px;color:var(--ui-ink,#121619)}',
    '.hk-an{display:none!important}',
    '.hk-timd{position:sticky;top:0;z-index:3;margin:0 0 12px}.hk-timd input::-webkit-search-cancel-button{display:none}',
    '.hk-timx{flex:none;width:44px;height:44px;margin-right:-12px;border:0;background:none;color:var(--ui-text-2,#5a6070);display:inline-flex;align-items:center;justify-content:center;cursor:pointer}',
    '.hk-hang{display:flex;flex-wrap:nowrap;gap:8px;padding:0 12px 8px;margin:0 -12px;overflow-x:auto;scrollbar-width:none;-webkit-overflow-scrolling:touch}',
    '.hk-hang::-webkit-scrollbar{display:none}',
    '.hk-hang .chip{flex:0 0 auto}',
    /* v751 (anh Việt 08/12): "phần filter này làm gọn lại, khung chat được đẩy lên cao hơn". Mỗi hàng chip một dòng,
       máy có chuột lăn bánh xe là lướt ngang (htkLuotNgang; Felix báo 07/12 chuột không lướt ngang được), mép phải mờ báo còn chip. */
    '@media (hover:hover) and (pointer:fine){.hk-hang{margin:0;padding:0 24px 8px 0;-webkit-mask-image:linear-gradient(90deg,#000 calc(100% - 28px),transparent);mask-image:linear-gradient(90deg,#000 calc(100% - 28px),transparent)}}',
    '.hk-timw{display:flex;gap:8px;align-items:flex-start}.hk-timw .hk-tim{flex:1;min-width:0}',
    '.hk-gdn{flex:none;min-height:48px;border:1px solid var(--ui-line,#e4e7ec);border-radius:18px;background:#fff;padding:0 12px;display:inline-flex;align-items:center;gap:6px;font:inherit;font-size:14px;font-weight:600;color:var(--ui-ink,#121619);cursor:pointer}',
    '.hk-m3 .hk-gdn>span{display:none}.hk-m3 .hk-gdn{min-width:44px;justify-content:center;padding:0 10px}@media (max-width:480px){.hk-gdn>span{display:none}.hk-gdn{min-width:44px;justify-content:center;padding:0 10px}}',  /* v1250: ba nút cạnh ô tìm, máy nhỏ chỉ hiện hình để ô tìm còn đủ rộng */
    '.hk-lcg{padding:0 0 10px}',
    '.hk-lcg .chip,.hk-hang .chip,.hk-wrap .chip{min-height:44px;display:inline-flex;align-items:center;gap:6px;font-size:14px}',
    '.hk-lcg .chip b,.hk-hang .chip b{font-weight:600;opacity:.7}',
    '.hk-hang .chip[disabled],.hk-wrap .chip[disabled]{opacity:.45;cursor:not-allowed}',
    '.hk-d{display:flex;gap:12px;padding:12px 14px;border-bottom:1px solid var(--ui-line,#eef0f3);min-height:44px;cursor:pointer;align-items:flex-start}',
    '.hk-d.vgb,.hk-d.so{position:relative;padding-left:40px;min-height:88px;box-sizing:border-box}.hk-xh{position:absolute;left:0;top:0;bottom:0;width:28px;display:flex;align-items:center;justify-content:center}.hk-xh>span{writing-mode:vertical-rl;transform:rotate(180deg);font-size:13px;font-weight:700;letter-spacing:.3px;line-height:1;white-space:nowrap}',
    '.hk-d.vgb .hk-xh{background:#52d8f0;color:#121619}.hk-d.so .hk-xh{background:#121619;color:#fff}',
    '.hk-lcg .chip.hk-xhc{padding:0 11px;margin-right:6px;gap:5px}.hk-xhc i{width:10px;height:18px;border-radius:3px;flex:none}.hk-xhc.vgb i{background:#52d8f0}.hk-xhc.so i{background:#121619;box-shadow:0 0 0 1px rgba(255,255,255,.6)}',
    '.hk-xhd{display:inline-flex;align-items:center;font-size:13px;font-weight:700;line-height:1;padding:7px 10px;border-radius:999px;flex:none}.hk-xhd.vgb{background:#52d8f0;color:#121619}.hk-xhd.so{background:#121619;color:#fff}@media(max-width:480px){.hk-xhd{padding:7px 6px;border-radius:9px;margin-right:-3px}}',
    '.hk-d:last-child{border-bottom:0}.hk-d.chon{background:rgba(79,219,242,.16)}',
    '.hk-av{position:relative;border-radius:50%;background:#E3EEF0;color:var(--ui-robin-text,#0b7c93);display:flex;align-items:center;justify-content:center;font-weight:700;font-size:15px;flex:none}',
    '.hk-av>img{width:100%;height:100%;border-radius:50%;object-fit:cover}',
    '.hk-av .k{position:absolute;right:-4px;bottom:-4px;width:22px;height:22px;border-radius:50%;background:#fff;display:flex;align-items:center;justify-content:center;box-shadow:0 0 0 1px var(--ui-line,#e4e7ec)}',
    '.hk-av .k img{width:14px;height:14px}',
    '.hk-t{flex:1;min-width:0}',
    '.hk-t .n{display:flex;justify-content:space-between;gap:8px;font-size:15px;font-weight:600;color:var(--ui-ink,#121619)}',
    '.hk-t .n span{min-width:0;overflow-wrap:anywhere}',
    '.hk-t .n .so{flex:none;align-self:center;min-width:20px;height:20px;box-sizing:border-box;padding:0 6px;border-radius:999px;background:var(--ui-loi,#c0392b);color:#fff;font-size:13px;font-weight:700;line-height:20px;text-align:center;margin-left:auto}.hk-t .n .so+i{margin-left:0}',
    '.hk-t .n i{font-style:normal;font-weight:400;font-size:13px;color:var(--ui-text-3,#8a90a0);flex:0 0 auto}',
    '.hk-t .p{font-size:13px;color:var(--ui-text-2,#5a6070);margin:2px 0 6px;overflow:hidden;display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow-wrap:anywhere}',
    '.hk-t .p.dam{color:var(--ui-ink,#121619);font-weight:600}',
    '.hk-c{display:flex;flex-wrap:wrap;gap:6px}',
    '.hk-tt{white-space:nowrap;display:inline-flex;align-items:center;gap:4px;font-size:13px;font-weight:600;line-height:1;padding:6px 10px;border-radius:999px;border:1px solid transparent}',
    '.hk-tt.do{color:var(--ui-loi,#c0392b);background:#FBEAE6}.hk-tt.va{color:var(--ui-cho,#9a6700);background:#FBF0DD}',
    '.hk-tt.xa{color:var(--ui-xong,#12804a);background:#E2F3EA}.hk-tt.xm{color:#4a5058;background:#ECECEA}',
    '.hk-tt.vi{color:var(--ui-text-2,#5a6070);background:transparent;border-color:var(--ui-line,#e4e7ec)}',
    '.hk-tt.ai{color:var(--ui-midnight,#3b3b9a);background:#E9E9F7}',
    '.hk-tb{padding:14px 16px;font-size:15px;line-height:1.5;color:var(--ui-text-2,#5a6070)}',
    '.hk-tb b{color:var(--ui-ink,#121619)}',
    '.hk-tb.loi{color:var(--ui-loi,#c0392b)}',
    '.hk-dai{display:flex;align-items:center;gap:8px;flex-wrap:wrap;padding:4px 2px 12px}',
    '.hk-dai .ten{font-size:15px;font-weight:600}',
    '.hk-kqt{min-width:0;flex:1;line-height:1.45}.hk-kqt i{display:block;font-style:normal;font-size:13px;color:var(--ui-text-2,#5a6070)}.hk-kqt span{display:block;font-size:15px;overflow-wrap:anywhere}.hk-kqt mark{background:#FFE58A;color:inherit;border-radius:3px}',
    '.hk-dai button.hk-tt{cursor:pointer;min-height:44px;padding:0 12px}',
    /* Hàng này đã đầy trên điện thoại và máy tính hẹp: tìm trong cuộc chat nằm trong bảng Việc khác. */
    '@media (max-width:600px){#hkHt .hk-dai [data-timtin]{display:none}}@container (max-width:720px){.hk-m3 .hk-dai [data-timtin]{display:none}}',
    /* v1059 (anh Việt 25/12/2026): cuộn hội thoại thì hàng kênh, giai đoạn, loại chat đứng yên dưới tên khách.
       Khung cuộn .vb có lề 12px trên, 24px dưới: bù bằng số âm, không thì tin lòi ra ở hai dải lề đó. */
    '#hkHt .hk-dai{position:sticky;top:-12px;z-index:3;margin:-12px calc(-1*var(--ui-le-may,12px)) 12px;padding:8px var(--ui-le-may,12px);background:var(--ui-bar-solid,#f6f7f9);border-bottom:1px solid var(--ui-line,#e4e7ec);flex-wrap:nowrap}',
    '.hk-dai .hk-tt{flex:none}.hk-dai [data-loai],.hk-dai [data-gdoi]{flex:0 1 auto;min-width:0}.hk-dai button span{overflow:hidden;text-overflow:ellipsis;line-height:1.4}',
    '.hk-dai button.hk-tt svg{flex:none}.hk-m3 .hk-dai{flex-wrap:nowrap}.hk-m3 .hk-dai .ten{display:none}',
    '#hkHt .hk-dai [data-them]{margin-left:auto}',
    '@media (max-width:600px){#hkHt .hk-dai{flex-wrap:wrap}#hkHt .hk-dai [data-loai],#hkHt .hk-dai [data-gdoi]{flex:1 1 60px;max-width:max-content}#hkHt .hk-tiepw{flex:1 1 100%}#hkHt .hk-tiepw .hk-tt{width:100%;justify-content:center}}',
    '@media (max-width:600px){#hkHt .hk-dai .ten{display:none}#hkHt .hk-dai{gap:6px}#hkHt .hk-dai .hk-tt{padding-left:8px;padding-right:8px}#hkHt .hk-dai .hk-tt svg{display:none}#hkHt .hk-dai [data-them]{padding:0;width:44px;justify-content:center}#hkHt .hk-dai [data-them] svg{display:inline}}',
    '#hkHt .hk-soan{bottom:-24px;margin:8px calc(-1*var(--ui-le-may,12px)) -24px;padding:8px var(--ui-le-may,12px) max(16px,calc(env(safe-area-inset-bottom,0px) + 4px))}',
    '#vgb.hk-phim #hkHt .hk-soan{padding-bottom:8px}',
    /* v1072: chat ít tin thì ô trả lời vẫn nằm sát đáy, không lơ lửng giữa màn với mảng nền lệch màu bên dưới. */
    '#hkHt{display:flex;flex-direction:column;min-height:100%}#hkHt .hk-tinw{flex:1 0 auto;min-width:0}#hkHt .hk-dai,#hkHt .hk-gopw,#hkHt .hk-soan{flex:none}',
    '.hk-m3 .hk-dai{position:sticky;top:0;z-index:3;padding:8px 2px;background:var(--ui-bar-solid,#f6f7f9)}',
    /* Ba cột: tên khách ghim ở đầu cột chat (điện thoại đã có ở tiêu đề màn). Cột hẹp thì tên một hàng, nút một hàng, không cắt chữ. */
    '.hk-dai .tkh{display:none;font-size:16px;font-weight:700;line-height:1.4;min-width:0;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}.hk-m3 .hk-dai .tkh{display:block;flex:1 1 0}',
    '.hk-m3 #hkC2{container-type:inline-size}',
    '@container (max-width:720px){.hk-m3 .hk-dai:has(.hk-tt){flex-wrap:wrap;row-gap:4px}.hk-m3 .hk-dai:has(.hk-tt) .hk-tiepw{order:9;flex:1 1 100%}.hk-m3 .hk-tiepw .hk-tt{width:100%;justify-content:center}}',
    '@container (max-width:560px){.hk-m3 .hk-dai{flex-wrap:wrap;row-gap:4px}.hk-m3 .hk-dai .tkh{flex:1 1 calc(100% - 130px)}.hk-m3 .hk-dai [data-them]{margin-left:auto}.hk-m3 .hk-tiepw{flex:1 1 100%}.hk-m3 .hk-tiepw .hk-tt{width:100%;justify-content:center}.hk-m3 .hk-soan .viec .chip svg{display:none}}',
    '.hk-bb{max-width:82%;padding:10px 14px;border-radius:18px;font-size:15px;line-height:1.45;margin:0 0 4px;overflow-wrap:anywhere;white-space:pre-wrap}',
    '.hk-bb.k{background:#fff;border:1px solid var(--ui-line,#e4e7ec);color:var(--ui-ink,#121619);border-bottom-left-radius:6px}',
    /* v1405 (anh Việt 02/01/2027): tin mình gửi nền nhạt chữ đen, nền đen chữ trắng khó nhìn. */
    '.hk-bb.t{background:#c9f1f8;border:1px solid #93dbe8;color:var(--ui-ink,#121619);margin-left:auto;border-bottom-right-radius:6px}',
    '.hk-bb.loi{background:#FBEAE6;color:var(--ui-loi,#c0392b);border:1px solid #f2c4b9}',
    '.hk-bb a{display:inline-block;max-width:100%;padding:12px 0;margin:-10px 0;color:var(--ui-nhan,#0b7285);text-decoration:underline;text-underline-offset:3px}.hk-bb.t a{color:#0a5a6c}',
    '.hk-tr{display:flex;align-items:center;gap:10px;box-sizing:border-box;min-height:48px;max-width:100%;margin:0 0 6px;padding:6px 10px;border-left:3px solid var(--ui-robin-text,#0b7c93);border-radius:8px;background:#eef1f4;color:var(--ui-ink,#121619);cursor:pointer;white-space:normal}',
    '.hk-tr .c{flex:1;min-width:0;line-height:1.4}.hk-tr b,.hk-tr .c span{display:block;font-size:14px;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}.hk-tr .c span{color:var(--ui-text-2,#5a6070)}',
    '.hk-tr .a{flex:none;position:relative;width:44px;height:44px}.hk-bb .hk-tr img{width:44px;height:44px;object-fit:cover;border-radius:6px}.hk-tr i{position:absolute;right:2px;bottom:2px;padding:1px 5px;border-radius:6px;background:rgba(18,22,25,.72);color:#fff;font-size:13px;font-style:normal;line-height:1.3}',
    '.hk-bb.hk-sang{outline:3px solid var(--ui-robin-text,#0b7c93);outline-offset:2px}',
    '.hk-bb img{display:block;max-width:220px;max-height:260px;border-radius:12px}.hk-tinw [data-anhto]{cursor:zoom-in;min-height:44px}',
    '.hk-bg{font-size:13px;color:var(--ui-text-3,#8a90a0);margin:0 4px 12px}',
    '.hk-bb[data-tinra]{box-sizing:border-box;min-height:44px}',
    '.hk-bg.p{text-align:right}',
    '.hk-may{display:inline-flex;align-items:center;gap:4px;font-weight:600;color:var(--ui-midnight,#3b3b9a);vertical-align:bottom}',
    '.hk-bg .hk-xem{font-weight:600;color:var(--ui-text-2,#4b5563)}',
    '.hk-goi{border:1.5px solid var(--ui-midnight,#3b3b9a);border-radius:22px;background:#F4F4FC;padding:12px 14px 14px;margin:8px 0 12px}',
    '.hk-goi .h{display:flex;align-items:center;gap:6px;font-size:13px;font-weight:700;color:var(--ui-midnight,#3b3b9a);letter-spacing:.04em;text-transform:uppercase;margin-bottom:8px}',
    '.hk-goi .nd{font-size:15px;line-height:1.45;color:var(--ui-ink,#121619);white-space:pre-wrap;overflow-wrap:anywhere}',
    '.hk-goi .ng{font-size:13px;color:var(--ui-text-3,#8a90a0);margin:8px 0 12px}',
    '.hk-goi .nu{display:flex;gap:8px;flex-wrap:wrap}',
    '.hk-ld{display:flex;flex-wrap:wrap;gap:8px;padding:12px 14px 16px}',
    '.hk-muc{border-top:1px solid #ececf3;padding:10px 0}.hk-muc:first-child{border-top:0}',
    '.hk-cm{padding:12px 0;border-top:1px solid #ececf3}.hk-cm:first-child{border-top:0}.hk-cm .k{font-size:13px;color:#5b5b6b;margin:6px 0}.hk-cm .c{font-size:15px;line-height:1.45;white-space:pre-wrap}',
    '.hk-cm .nu{display:flex;gap:8px;flex-wrap:wrap;margin-top:8px}',
    '.hk-g .g b .hk-tt{display:inline-flex;width:auto;flex:none;vertical-align:middle;margin-left:6px}',
    '.hk-bdr{display:flex;justify-content:space-between;gap:8px;padding:8px 0;border-top:1px solid #ececf3;font-size:14px}.hk-bdr:first-child{border-top:0}',
    '.hk-nb{min-height:44px;border-radius:999px;padding:0 16px;font-size:15px;font-weight:600;border:1px solid var(--ui-ink,#121619);background:transparent;color:var(--ui-ink,#121619);display:inline-flex;align-items:center;justify-content:center;gap:6px;cursor:pointer}',
    '.hk-nb.c{background:var(--ui-ink,#121619);color:#fff;flex:1}',
    '.hk-nb.d{border-color:var(--ui-line,#d0d5dd);color:var(--ui-text-2,#5a6070)}',
    '.hk-nb[disabled]{opacity:.5;cursor:not-allowed}',
    '.hk-soan{position:sticky;bottom:0;z-index:2;padding:8px 0 12px;background:var(--ui-bar-solid,#f6f7f9);border-top:1px solid var(--ui-line,#e4e7ec);margin-top:8px}',
    /* v1060 (anh Việt duyệt 25/12/2026): các nút soạn tin một hàng, chia đều. */
    '.hk-soan .viec{display:grid;grid-auto-flow:column;grid-auto-columns:1fr;gap:6px;margin-bottom:8px}',
    '.hk-soan .viec .chip[disabled]{opacity:.4;cursor:not-allowed}',
    '.hk-khen{width:100%;min-height:44px;margin:0 0 8px;justify-content:center;display:inline-flex;align-items:center;gap:6px;font-size:14px;font-weight:600}',
    '.hk-tiepw{flex:none;margin-left:auto}.hk-tiepw:empty{display:none}.hk-dai .hk-tiepw .hk-tt{background:rgba(79,219,242,.24);border-color:rgba(11,124,147,.35);color:var(--ui-ink,#121619)}',
    '.hk-cn{position:absolute;left:0;right:0;bottom:100%;z-index:4;max-height:300px;overflow-y:auto;background:#fff;border:1px solid var(--ui-line,#d0d5dd);border-radius:14px;box-shadow:0 8px 24px rgba(18,22,25,.14)}',
    '.hk-cn .cn{display:block;width:100%;min-height:44px;padding:8px 14px;border:0;border-bottom:1px solid var(--ui-line,#eef0f3);background:transparent;text-align:left;font:inherit;cursor:pointer}.hk-cn .cn.on{background:rgba(79,219,242,.16)}',
    '.hk-cn .cn b{display:block;font-size:14px;color:var(--ui-ink,#121619)}.hk-cn .cn span{display:block;font-size:13px;color:var(--ui-text-2,#5a6070);overflow:hidden;text-overflow:ellipsis;white-space:nowrap}.hk-cn .k{padding:12px 14px;font-size:13px;line-height:1.45;color:var(--ui-text-2,#5a6070)}',
    '.hk-soan .viec .chip{min-height:44px;padding:0 4px;font-size:13px;font-weight:600;justify-content:center;display:inline-flex;align-items:center;gap:4px;white-space:nowrap}',
    '.hk-soan .o{position:relative;display:flex;gap:8px;align-items:flex-end}',
    '.hk-lgf{display:inline-flex;align-items:center;justify-content:center;border-radius:50%;background:#0B7C93;color:#fff;flex:none}.hk-goif{display:grid;grid-template-columns:1fr 1fr;gap:8px;align-items:center}.hk-goif .btn{min-height:48px;height:48px;padding:0 8px;min-width:0;display:inline-flex;align-items:center;justify-content:center;gap:8px;width:auto;margin:0;text-decoration:none;white-space:nowrap}.hk-goif [data-ldon]:last-child:nth-child(odd){grid-column:1/-1}',
    '.hk-soan textarea{flex:1;min-height:48px;max-height:160px;border:1px solid var(--ui-line,#d0d5dd);border-radius:22px;background:#fff;padding:12px 16px;font-size:15px;line-height:1.4;resize:none;font-family:inherit}',
    '.hk-soan .gui{width:48px;height:48px;border-radius:50%;border:0;background:var(--ui-ink,#121619);color:#fff;display:flex;align-items:center;justify-content:center;cursor:pointer;flex:none;font-size:20px}',
    '.hk-soan .gui[disabled]{opacity:.4;cursor:not-allowed}',
    '.hk-soan .dk{width:44px;height:48px;flex:none;border:0;border-radius:14px;padding:0;background:transparent;color:var(--ui-text-2,#4b5563);display:flex;align-items:center;justify-content:center;cursor:pointer;font:inherit;font-size:13px}',
    '.hk-soan .dk+.dk{margin-left:-8px}.hk-soan .dk[disabled]{opacity:.4;cursor:not-allowed}@media (hover:hover){.hk-soan .dk:hover{background:rgba(79,219,242,.18)}}',
    '.hk-tepw:empty{display:none}.hk-tepw{display:flex;gap:8px;overflow-x:auto;margin:0 0 8px}',
    '.hk-tepc{display:flex;align-items:center;gap:8px;flex:none;max-width:260px;min-height:56px;box-sizing:border-box;padding:4px 0 4px 6px;border:1px solid var(--ui-line,#d0d5dd);border-radius:14px;background:#fff}.hk-tepc.loi{border-color:var(--ui-loi,#c0392b)}',
    '.hk-tepc img,.hk-tepc .bt{width:46px;height:46px;flex:none;border-radius:10px;object-fit:cover}.hk-tepc .bt{display:flex;align-items:center;justify-content:center;background:#eef1f4;color:var(--ui-text-2,#4b5563)}',
    '.hk-tepc .c{min-width:0;font-size:13px;line-height:1.35}.hk-tepc b{display:block;font-weight:600;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}.hk-tepc i{font-style:normal;color:var(--ui-text-2,#5a6070)}.hk-tepc.loi i{color:var(--ui-loi,#c0392b)}',
    '.hk-tepc button{width:44px;height:44px;flex:none;margin-left:auto;border:0;background:transparent;color:var(--ui-text-2,#4b5563);display:flex;align-items:center;justify-content:center;cursor:pointer}',
    '.hk-bb video{display:block;width:260px;max-width:100%;max-height:320px;border-radius:12px;background:#000}.hk-hh{font-style:italic;opacity:.8}',
    '.hk-bb a.hk-tl2{display:inline-flex;align-items:center;gap:6px;vertical-align:top}.hk-tl2 svg{flex:none}',
    '.hk-soan .nhac{font-size:13px;color:var(--ui-text-2,#5a6070);margin:0 0 8px;line-height:1.4}',
    '.hk-gopw{position:sticky;z-index:2;margin:0 0 8px}.hk-gopw:empty{display:none}',
    '.hk-gop{padding:10px 12px;border:1px solid var(--ui-line,#e4e7ec);border-radius:14px;background:#FBF0DD;font-size:14px;line-height:1.45;color:var(--ui-ink,#121619)}.hk-gop .hk-c{margin-top:8px}.hk-gop .hk-nb{min-height:44px}',
    '.hk-qua{display:flex;align-items:center;gap:6px;margin:0 0 8px;overflow-x:auto;scrollbar-width:none}.hk-qua>span{flex:none;font-size:13px;color:var(--ui-text-2,#5a6070)}',
    '.hk-qua .chip{flex:none;min-height:44px;min-width:48px;justify-content:center;padding:0 12px;font-size:13px;display:inline-flex;align-items:center;gap:6px}.hk-qua .chip.tat{opacity:.55}',
    '.hk-kt2{display:inline-flex;vertical-align:-2px;margin-right:5px}.hk-kk{display:inline-flex;align-items:center;gap:4px}',
    '.hk-soan .nhac.do{color:var(--ui-loi,#c0392b)}',
    '.hk-sua{font-size:13px;color:var(--ui-midnight,#3b3b9a);margin:0 0 6px;display:flex;justify-content:space-between;align-items:center}',
    '.hk-tab{display:grid;grid-template-columns:1fr 1fr;gap:4px;padding:4px;border-radius:999px;background:rgba(18,22,25,.06);margin:0 0 12px}',
    '.hk-tab button{min-height:44px;border:0;border-radius:999px;background:transparent;font-size:15px;font-weight:600;color:var(--ui-text-2,#5a6070);display:flex;align-items:center;justify-content:center;gap:6px;cursor:pointer}',
    '.hk-tab button.on{background:#fff;color:var(--ui-ink,#121619);box-shadow:0 1px 4px rgba(18,22,25,.12)}',
    '.hk-hs{display:flex;gap:12px;align-items:center;padding:16px}',
    '.hk-hs b.ten{font-size:17px;display:block}.hk-hs .phu{font-size:13px;color:var(--ui-text-2,#5a6070)}',
    '.hk-o3{display:grid;grid-template-columns:1fr 1fr 1fr;border-top:1px solid var(--ui-line,#eef0f3)}',
    '.hk-o3 div{padding:10px 6px;text-align:center;border-right:1px solid var(--ui-line,#eef0f3);min-width:0}.hk-o3 div:last-child{border-right:0}',
    '.hk-o3 b{display:block;font-size:15px;overflow-wrap:anywhere}.hk-o3 span{font-size:13px;color:var(--ui-text-3,#8a90a0)}',
    '.hk-o3 .hk-nhip{padding:6px 0 0;border:0}.hk-o3 .hk-nhip .hk-tt{padding:4px 8px}',
    '.hk-hang2{padding:12px 16px 14px;border-top:1px solid var(--ui-line,#eef0f3)}',
    '.hk-hang2 .hb{height:8px;border-radius:999px;background:rgba(18,22,25,.08);overflow:hidden;margin-bottom:6px}',
    '.hk-hang2 .hb i{display:block;height:100%;background:var(--ui-xong,#12a150);border-radius:999px}',
    '.hk-hang2 span{font-size:13px;color:var(--ui-text-2,#5a6070)}',
    '.hk-th{display:grid;grid-template-columns:118px 1fr auto;column-gap:8px;align-items:center;min-height:40px;padding:0 16px}',
    '.hk-th span{font-size:13px;color:var(--ui-text-2,#5a6070)}',
    '.hk-th i{display:block;height:14px;border-radius:999px;background:var(--ui-robin,#4fdbf2);min-width:4px}',
    '.hk-th b{font-size:13px;white-space:nowrap}',
    '.hk-th small{font-size:13px;color:var(--ui-text-3,#8a90a0);grid-column:2/4;margin:-4px 0 4px;text-align:right}',
    '.hk-g{display:flex;gap:12px;align-items:center;padding:12px 16px;border-bottom:1px solid var(--ui-line,#eef0f3);min-height:56px}',
    '.hk-g:last-child{border-bottom:0}',
    '.hk-g.bam{cursor:pointer}',
    '.hk-cny{padding:12px 16px;border-bottom:1px solid var(--ui-line,#eef0f3)}.hk-cny .k{font-size:13px;line-height:1.4;color:var(--ui-text-2,#5a6070)}.hk-cny .c{font-size:15px;line-height:1.5;white-space:pre-line;margin:4px 0}.hk-cny .nu,.hk-cny.nu{display:flex;gap:8px;flex-wrap:wrap}.hk-cny .nu{margin-top:8px}.hk-cny .nu .hk-nb,.hk-cny.nu .hk-nb{height:44px;margin:0}.hk-cnn{display:flex;gap:8px;padding:12px 16px 16px}.hk-cnn .hk-nb{margin:0;flex:1 1 auto;padding:0 8px;white-space:nowrap}.hk-g .g .hk-cn2{display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden}',
    '.hk-g .g{flex:1;min-width:0}.hk-g .g b{display:block;font-size:15px;font-weight:600;line-height:1.35}',
    '.hk-g .g span{display:block;font-size:13px;color:var(--ui-text-2,#5a6070);line-height:1.4}',
    '.hk-g .ph{font-size:15px;font-weight:600;white-space:nowrap}',
    '.hk-g .mt{color:var(--ui-text-3,#8a90a0);flex:none}',
    '.hk-g .imm{width:46px;height:46px;border-radius:12px;flex:none;object-fit:cover}',
    '.hk-dh{border-bottom:1px solid var(--ui-line,#eef0f3)}.hk-dh:last-child{border-bottom:0}.hk-dh>.hk-g{border-bottom:0;align-items:flex-start}',
    '.hk-dh .am{position:relative;flex:none}.hk-dh .am .imm{width:56px;height:56px;border-radius:12px;object-fit:cover}',
    '.hk-dh .am i{position:absolute;right:-6px;bottom:-6px;font-style:normal;font-size:13px;font-weight:600;line-height:1;padding:4px 6px;border-radius:999px;background:var(--ui-ink,#121619);color:#fff}',
    '.hk-dh .t{display:flex;flex-wrap:wrap;align-items:center;gap:4px 8px}.hk-dh .t>.stt,.hk-dh .t>.hk-tt,.hk-dh .t>span{display:inline-flex;align-items:center;gap:4px;white-space:nowrap;width:auto;flex:none}.hk-dh .g>span{margin:4px 0}.hk-dh .g .tg{font-size:14px}',
    '.hk-dh .mt{align-self:center}.hk-dh .nn{display:flex;flex-wrap:wrap;gap:8px;padding:0 16px 14px}.hk-dh .nn .hk-nb{flex:1 1 auto;padding:0 12px;white-space:nowrap}',
    '.hk-dh .ct{margin:0 16px 12px;border-radius:14px;background:var(--ui-nen-2,#f6f7f8);overflow:hidden}.hk-dh .ct .hk-g{padding:8px 12px}.hk-dh .ct .hk-kv{padding-left:12px;padding-right:12px}.hk-dh .ct .hk-nh{padding:8px 12px 10px}',
    '.hk-themd{width:100%;min-height:48px;border:0;background:transparent;font-size:15px;font-weight:600;color:var(--ui-robin-text,#0b7c93);cursor:pointer}',
    '.hk-am{width:46px;height:46px;flex:0 0 46px;border-radius:14px;background:#E3EEF0;color:var(--ui-robin-text,#0b7c93);display:flex;align-items:center;justify-content:center}',
    '.hk-wrap{display:flex;flex-wrap:wrap;gap:8px;padding:12px 16px}',
    '.hk-gc{padding:12px 16px;font-size:15px;line-height:1.5;color:var(--ui-ink,#121619);white-space:pre-wrap;overflow-wrap:anywhere;border-bottom:1px solid var(--ui-line,#eef0f3)}',
    '.hk-gc small{display:block;font-size:13px;color:var(--ui-text-3,#8a90a0);margin-top:4px}',
    '.hk-nh{font-size:13px;color:var(--ui-text-3,#8a90a0);padding:4px 16px 12px;line-height:1.45}',
    '.hk-sl{display:inline-flex;align-items:center;border:1px solid var(--ui-line,#d0d5dd);border-radius:999px;background:#fff;flex:none}',
    '.hk-sl button{width:44px;height:44px;border:0;background:transparent;font-size:20px;color:var(--ui-ink,#121619);cursor:pointer}',
    '.hk-sl b{min-width:24px;text-align:center;font-size:15px}',
    '.hk-kv{display:flex;justify-content:space-between;gap:12px;padding:12px 16px;border-bottom:1px solid var(--ui-line,#eef0f3);font-size:15px;min-height:44px;align-items:center}',
    '.hk-kv:last-child{border-bottom:0}.hk-kv span{color:var(--ui-text-2,#5a6070)}.hk-kv b{font-weight:600;text-align:right}',
    '.hk-o{padding:8px 16px}',
    '.hk-o label{display:block;font-size:13px;color:var(--ui-text-2,#5a6070);margin:0 0 4px}',
    '.hk-o input,.hk-o textarea,.hk-o select{width:100%;box-sizing:border-box;min-height:46px;border:1px solid var(--ui-line,#d0d5dd);border-radius:12px;padding:10px 12px;font-size:15px;font-family:inherit;background:#fff}',
    '.hk-o input:disabled{background:#eef0f3;color:#667085}',
    '.hk-o2{display:grid;grid-template-columns:1fr 1fr;gap:0}',
    '.hk-ngn{align-self:flex-start;font-size:13px;font-weight:600;color:var(--ui-robin-text,#0b7c93);margin:0 0 4px 4px;max-width:86%;overflow-wrap:anywhere}',
    '.hk-xgoi{align-items:center;padding-top:4px}.hk-xgoi .chip{min-height:44px}.hk-xgoin{font-size:13px;color:var(--ui-text-2,#5a6070)}',
    '.hk-tong{display:flex;justify-content:space-between;align-items:baseline;padding:14px 16px;font-size:17px;font-weight:700}',
    '.hk-tong b{font-size:24px;font-weight:700}',
    '.hk-thieu{margin:0 16px 12px;padding:10px 12px;border-radius:12px;background:#FBF0DD;color:#7a5200;font-size:13px;line-height:1.5}',
    /* v751 (anh Việt 08/12): ô còn thiếu viền đỏ, dòng Còn thiếu bấm được để nhảy tới ô. */
    '.hk-oth{box-shadow:inset 0 0 0 2px #C0392B;border-radius:12px;background:#FDF0EE}',
    '.hk-o.hk-oth{box-shadow:none;background:transparent}.hk-o.hk-oth input,.hk-o.hk-oth textarea{border:2px solid #C0392B;background:#FDF0EE}.hk-o.hk-oth label{color:#C0392B;font-weight:600}',
    '.hk-wrap.hk-oth{margin:4px 12px;padding:8px}',
    '.hk-can,.hk-g .g .hk-can{display:block;color:#C0392B;font-size:13px;font-weight:600;margin-top:2px}',
    /* v754 Điền từ chat: ô trợ lý điền có viền tới khi Sales sửa hoặc bấm Đã kiểm. v759 (anh Việt 09/12):
       viền xanh dương kèm biểu tượng AI lấp lánh; màu cam cũ nhìn giống đỏ báo thiếu. */
    '.hk-ai{box-shadow:inset 0 0 0 2px #2F6FEB;border-radius:12px;background:#EFF5FF}',
    '.hk-o.hk-ai{box-shadow:none;background:transparent}.hk-o.hk-ai input,.hk-o.hk-ai textarea{border:2px solid #2F6FEB;background:#EFF5FF}',
    '.hk-wrap.hk-ai{margin:4px 12px;padding:8px}',
    '.card.hk-ai{outline:2px solid #2F6FEB;outline-offset:-2px;background:#EFF5FF}',
    /* v777 Gợi ý cho Sales: bong bóng nội bộ (viền đứt xanh dương, không giống tin gửi khách) và khung "khách vừa đổi". */
    '.hk-gys{border:1.5px dashed #2F6FEB;border-radius:22px;background:#EFF5FF;padding:12px 14px 14px;margin:8px 0 12px}',
    '.hk-gys .h{display:flex;align-items:center;gap:6px;flex-wrap:wrap;font-size:13px;font-weight:700;color:#1f4fb8;letter-spacing:.04em;text-transform:uppercase;margin-bottom:6px}',
    '.hk-gys .h i{font-style:normal;font-weight:500;text-transform:none;letter-spacing:0;color:var(--ui-text-2,#5a6070)}',
    '.hk-gys .tt{font-size:15px;line-height:1.45;color:var(--ui-ink,#121619);overflow-wrap:anywhere;margin-bottom:10px}',
    '.hk-gys .nu{display:flex;gap:8px;flex-wrap:wrap}',
    '.hk-gys .nu .hk-nb{border-color:#2F6FEB;color:#1f4fb8;background:#fff;max-width:100%;min-width:0}',
    '.hk-gys .nu .hk-nb span{overflow:hidden;text-overflow:ellipsis;white-space:nowrap}',
    '.hk-tl{display:flex;align-items:flex-start;gap:6px;font-size:13px;line-height:1.4;color:var(--ui-text-2,#5a6070);margin:0 4px 12px;justify-content:flex-end;text-align:right}',
    '.hk-tl svg{flex:none;margin-top:2px;color:#2F6FEB}',
    '.hk-gys .ph{font-size:13px;color:var(--ui-text-2,#5a6070);margin-top:8px;line-height:1.4}',
    '.hk-doi .dm{display:block;margin:2px 0 0;font-size:15px;line-height:1.4;color:var(--ui-ink,#121619)}.hk-doi .dm del{display:inline}',
    '.hk-doi .cu{text-decoration:line-through;color:var(--ui-text-3,#8a90a0)}.hk-doi .hk-g{flex-wrap:wrap}',
    '.hk-doi .nu{display:flex;gap:8px;width:100%}.hk-doi .nu .hk-nb{flex:1}',
    '.hk-aic,.hk-g .g .hk-aic{display:flex;align-items:center;gap:4px;color:#1D4FB8;font-size:13px;font-weight:600;margin-top:2px}',
    '.hk-aic svg{flex:none;color:#2F6FEB}',
    '.hk-gym{display:flex;align-items:center;gap:6px;padding:12px 16px 4px;color:#1D4FB8;font-size:13px;font-weight:600}.hk-gym svg{flex:none;color:#2F6FEB}',
    '.hk-thieu button{display:block;width:100%;min-height:44px;text-align:left;background:none;border:0;border-bottom:1px solid rgba(122,82,0,.15);color:#7a5200;font:inherit;font-size:13px;padding:6px 0;cursor:pointer}',
    '.hk-thieu button:last-child{border-bottom:0}.hk-thieu button span{text-decoration:underline}',
    '.hk-gy{border:1px solid var(--ui-line,#d0d5dd);border-radius:12px;margin:4px 0 0;background:#fff;overflow:hidden}',
    '.hk-gy button{display:flex;gap:8px;align-items:center;width:100%;min-height:44px;padding:8px 12px;border:0;border-bottom:1px solid #f1f2f4;background:#fff;text-align:left;font:inherit;font-size:14px;cursor:pointer}',
    '.hk-gy button:last-child{border-bottom:0}.hk-toa{font-size:13px;margin-top:4px}',
    '.hk-cd{display:flex;gap:12px;padding:14px 16px;border-bottom:1px solid var(--ui-line,#eef0f3);align-items:flex-start;min-height:44px;cursor:pointer}',
    '.hk-cd:last-child{border-bottom:0}',
    '.hk-cd .r{width:24px;height:24px;flex:0 0 24px;border-radius:50%;border:2px solid #AEB4B8;margin-top:2px;box-sizing:border-box}',
    '.hk-cd.on{background:rgba(79,219,242,.14)}.hk-cd.on .r{border:7px solid var(--ui-ink,#121619)}',
    '.hk-cd b{display:block;font-size:15px;font-weight:600}.hk-cd span{display:block;font-size:13px;color:var(--ui-text-2,#5a6070);line-height:1.45;margin-top:2px}',
    '.hk-sw{display:flex;flex-direction:column;align-items:center;flex:0 0 auto;font-size:13px;color:var(--ui-text-2,#5a6070);line-height:1.1}',
    '.hk-ct{width:52px;height:44px;flex:0 0 52px;display:flex;align-items:center;cursor:pointer;border:0;background:transparent;padding:0}',
    '.hk-ct i{display:block;width:52px;height:32px;border-radius:999px;background:#C9CED1;position:relative}',
    '.hk-ct i:after{content:"";position:absolute;top:3px;left:3px;width:26px;height:26px;border-radius:50%;background:#fff;transition:left .15s}',
    '.hk-ct.on i{background:var(--ui-xong,#12a150)}.hk-ct.on i:after{left:23px}',
    '.hk-ct[disabled]{opacity:.45;cursor:not-allowed}',
    '.hk-pheu{padding:8px 16px 12px}',
    '.hk-pheu .h{display:flex;align-items:center;gap:8px;min-height:44px;cursor:pointer}',
    '.hk-pheu .h span{flex:0 0 112px;font-size:13px;color:var(--ui-text-2,#5a6070)}',
    '.hk-pheu .h i{display:block;height:20px;border-radius:999px;background:var(--ui-robin,#4fdbf2);min-width:4px}',
    '.hk-pheu .h b{font-size:15px;margin-left:4px;white-space:nowrap}',
    '.hk-dtg{display:flex;gap:10px;align-items:flex-start;padding:12px 16px;border-bottom:1px solid var(--ui-line,#eef0f3)}',
    '.hk-dtg .dn{flex:0 0 52px;font-size:13px;color:var(--ui-text-3,#8a90a0);padding-top:2px}',
    '.hk-dtg .db{flex:0 0 32px;height:32px;border-radius:50%;background:#E3EEF0;color:var(--ui-robin-text,#0b7c93);display:flex;align-items:center;justify-content:center}',
    '.hk-dtg .dt{flex:1;min-width:0}.hk-dtg .dt b{display:block;font-size:15px;font-weight:600}',
    '.hk-dtg .dt span{display:block;font-size:13px;color:var(--ui-text-2,#5a6070);line-height:1.4;overflow-wrap:anywhere}',
    '.hk-dtg .ph{font-size:13px;white-space:nowrap}',
    /* v1093 (anh Việt 27/12/2026): khung chat ở giữa to như Pancake (khoảng 26, 44, 30 phần trăm) và dùng hết bề ngang
       màn hình. Riêng màn này bỏ mức giữa màn 1160px của giao diện mới (--ui-le-may, 81-ui-b.js). */
    '#vgb:has(.hk-m3){--ui-le-may:16px}',
    '.hk-m3{display:grid;grid-template-columns:clamp(300px,24%,420px) minmax(0,1fr) clamp(360px,27%,480px);gap:12px;height:calc(100vh - 96px);height:calc(100dvh - 96px)}',
    '.hk-m3>div{min-height:0;overflow-y:auto;overscroll-behavior:contain}',
    '.hk-m3 .hk-bb{max-width:min(72%,640px)}',
    /* Bong bóng ôm vừa chữ: khung rộng mà câu ngắn kéo dài hết cỡ thì khó đọc. */
    '.hk-bb:not(.hk-bbt){width:fit-content;box-sizing:border-box}',
    /* Nền giấy vàng cho vùng tin nhắn, thanh tên khách và ô soạn nền sáng: nhìn là biết đâu là khung chat, đỡ mỏi mắt.
       Chữ phụ (giờ, người gửi) đậm lên một bậc để vẫn đọc rõ trên nền vàng. */
    '.hk-tinw{--ui-text-3:#655a45;--ui-text-2:#4f4636;--ui-robin-text:#0a6175;background:#f1e4c8}',
    '#hkHt .hk-tinw{margin:-12px calc(-1*var(--ui-le-may,12px)) -8px;padding:12px var(--ui-le-may,12px)}',
    '.hk-m3 #hkC2{display:flex;flex-direction:column;border-radius:20px;background:#f1e4c8}',
    '.hk-m3 #hkC2>*{flex:none}.hk-m3 #hkC2>.hk-tinw{flex:1 0 auto;padding:12px 16px}',
    '.hk-m3 #hkC2>.hk-gopw{margin:8px 16px 0}',
    '.hk-m3 #hkC2>.hk-dai{padding:8px 16px;background:#fffdf8;border-bottom:1px solid #e3d5b5}',
    /* Cột trái máy rộng: số đếm đã có trên chip, bỏ thẻ tóm tắt và tên kênh (còn logo) cho danh sách lên màn đầu. */
    '.hk-m3 #hkC1 .hk-tomw{display:none}',
    '.hk-m3 #hkC2>.hk-soan{margin:0;padding:10px 16px 12px;background:#fffdf8;border-top:1px solid #e3d5b5}',
    '.hk-shf{padding:8px 0 calc(env(safe-area-inset-bottom,0px) + 12px)}',
    '.hk-shf .btn{margin:8px 16px 0;width:calc(100% - 32px)}',
    /* v757 Tin tự động gửi khách (Cài đặt trợ lý) và hai chip mới ở ô soạn. */
    '.hk-td{padding:12px 16px;border-bottom:1px solid var(--ui-line,#eef0f3)}',
    '.hk-td .hk-g{padding:0;border:0}',
    '.hk-nlk{font-size:13px;font-weight:600;color:var(--ui-ink,#101828);margin-top:10px}.hk-nlk .hk-tt{display:inline-flex}.hk-nlk + .xem{margin-top:2px}',
    '.hk-td .g b .hk-tt{display:inline-flex;width:auto;flex:none;vertical-align:middle;margin-left:6px}',
    '.hk-td .xem{font-size:14px;color:var(--ui-text-2,#5a6070);line-height:1.45;margin:6px 0 8px;display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden;white-space:pre-wrap;overflow-wrap:anywhere}',
    '.hk-td .hk-nb{min-height:44px;font-size:14px;padding:0 14px}',
    '.hk-tdx{background:#F1F7FF;border-radius:14px;margin:0 16px 12px;padding:12px 14px;font-size:15px;line-height:1.5;white-space:pre-wrap;overflow-wrap:anywhere}',
    '.hk-tdl{color:var(--ui-loi,#c0392b);font-size:13px;line-height:1.45;padding:0 16px 8px}',
    '.hk-soan .chip.goi{border-color:var(--ui-xong,#12804a);color:var(--ui-xong,#12804a)}',
    /* v764 Gửi món dạng thẻ: sheet tick nhiều món, xem trước, thẻ trong khung chat. */
    '.hk-gm .shi{display:flex;gap:12px;align-items:center;min-height:72px;padding:10px 14px;border-bottom:1px solid var(--ui-line,#eef0f3);cursor:pointer}',
    '.hk-gm .shi.on{background:#EAF7F5}',
    '.hk-gm .imm{width:64px;height:64px;flex:0 0 64px;border-radius:12px;object-fit:cover}',
    '.hk-gm .t{flex:1;min-width:0}','.hk-gm .t b{display:block;font-size:15px;font-weight:700;line-height:1.3;overflow-wrap:anywhere}',
    '.hk-gm .t .g{font-size:14px;font-weight:600;margin-top:2px}',
    '.hk-gm .t .m{font-size:13px;color:var(--ui-text-2,#4b5563);margin-top:2px;line-height:1.35}',
    '.hk-gm .t .m.vang{color:#9a5b00}',
    '.hk-gm .o{width:44px;height:44px;flex:0 0 44px;display:flex;align-items:center;justify-content:center}',
    '.hk-gm .o i{width:26px;height:26px;border-radius:50%;border:2px solid #b8bec9;display:flex;align-items:center;justify-content:center;color:#fff;font-style:normal;font-size:16px;font-weight:700}',
    '.hk-gm .shi.on .o i{background:#0f8a7e;border-color:#0f8a7e}',
    '.hk-bcs .shi{cursor:default;align-items:flex-start}.hk-bcs .c{display:flex;justify-content:space-between;gap:8px;font-size:14px;margin-top:4px;line-height:1.4}.hk-bcs .c>span:first-child{flex:none;white-space:nowrap}.hk-bcs .c>span:last-child{text-align:right}.hk-bcs .c i{font-style:normal;white-space:nowrap}.hk-bcs .co{display:inline!important;font-size:14px!important;color:#067647}.hk-bcs .het{display:inline!important;font-size:14px!important;color:#b42318}',
    '.hk-gmc{display:flex;gap:8px;overflow-x:auto;padding:4px 14px 10px;scrollbar-width:none}',
    '.hk-gmc .chip{flex:none;min-height:44px}','.hk-gmc .chip.on{background:var(--ui-ink,#121619);color:#fff;border-color:var(--ui-ink,#121619)}',
    '.hk-gmd{position:sticky;bottom:0;background:#fff;border-top:1px solid var(--ui-line,#eef0f3);padding:10px 14px calc(env(safe-area-inset-bottom,0px) + 12px);display:flex;gap:10px;align-items:center;flex-wrap:wrap}',
    '.hk-gmd .so{flex:1 1 100%;font-size:14px;color:var(--ui-text-2,#4b5563)}',
    '.hk-gmd .btn{min-height:48px;margin:0;flex:1}',
    '.hk-gmn{font-size:13px;color:var(--ui-text-2,#5a6070);padding:8px 14px 4px;font-weight:600}',
    '.hk-gmk{padding:0 14px 6px}','.hk-gmk textarea{width:100%;box-sizing:border-box;min-height:92px;border:1px solid var(--ui-line,#e4e7ec);border-radius:12px;padding:10px 12px;font:inherit;font-size:15px;line-height:1.45}',
    '.hk-gmg{margin:0 14px 10px;padding:10px 12px;border-radius:12px;background:#F4F6F8;font-size:13px;color:var(--ui-text-2,#374151);line-height:1.45}',
    '.hk-bc{display:flex;gap:10px;overflow-x:auto;padding:4px 14px 12px;scroll-snap-type:x mandatory}',
    '.hk-the{flex:0 0 240px;scroll-snap-align:start;border:1px solid var(--ui-line,#e4e7ec);border-radius:16px;overflow:hidden;background:#fff;color:var(--ui-ink,#121619);white-space:normal}',
    '.hk-the img,.hk-the .kh{display:block;width:100%;aspect-ratio:1.91;object-fit:cover;background:#E4F9FD}',
    '.hk-the .n{padding:10px 12px 8px}','.hk-the .n b{display:block;font-size:15px;line-height:1.35}',
    '.hk-the .n span{display:block;font-size:13px;color:var(--ui-text-2,#5a6070);margin-top:3px;line-height:1.4}',
    '.hk-the .nut{border-top:1px solid var(--ui-line,#e4e7ec);text-align:center;font-size:14px;font-weight:600;padding:11px 0;color:#0866ff}',
    '.hk-the .nut+.nut{color:var(--ui-ink,#121619)}',
    '.hk-bb.t.hk-bbt{background:transparent;border:0;padding:0;max-width:100%;display:flex;gap:8px;overflow-x:auto;white-space:normal}',
    '.hk-bb.t.hk-bbt .hk-the{flex:0 0 210px}',
    '@media (max-width:420px){.hk-soan .viec .chip svg{display:none}}@media (max-width:380px){.hk-soan .viec{gap:4px}html.ui-b #vgb .hk-soan .viec .chip,.hk-soan .viec .chip{padding:0!important;letter-spacing:-.3px;white-space:nowrap!important}}',
    '@media (max-width:400px){.hk-th{grid-template-columns:100px 1fr auto}.hk-pheu .h span{flex-basis:96px}}'
  ].join('\n');
  document.head.appendChild(st);
}

/* Hộp nổi dưới đáy dùng chung cho các sheet có nội dung riêng (sổ địa chỉ,
   tìm món, tìm khách). Trả {box, dong}. */
function htkSheet(tieuDe, than) {
  var ov = document.createElement('div'); ov.className = 'sh';
  var box = document.createElement('div'); box.className = 'shb';
  box.innerHTML = '<div class="shh"><b>' + h(tieuDe) + '</b><div class="x" role="button" tabindex="0" aria-label="Đóng" data-phim="1">&times;</div></div>' +
    '<div class="hk-shb" style="overflow-y:auto;max-height:78vh">' + than + '</div>';
  ov.appendChild(box); document.body.appendChild(ov);
  function dong() { ov.remove(); }
  ov.onclick = function (e) { if (e.target === ov) dong(); };
  box.querySelector('.x').onclick = dong;
  return { box: box, dong: dong };
}

/* Sheet tìm có hỏi máy chủ mỗi lần gõ (món, khách). o: {tieuDe, goiY, hoi(q) -> Promise[], dong(x) -> html, chon(x)}. */
function htkSheetTim(o) {
  var s = htkSheet(o.tieuDe, '<div style="padding:10px 14px 4px"><input class="nt" placeholder="' + h(o.goiY || 'Tìm nhanh...') + '" style="height:46px;padding:0 12px;width:100%;box-sizing:border-box"></div><div class="shl" role="listbox"></div>');
  var inp = s.box.querySelector('input'), lst = s.box.querySelector('.shl');
  var ds = [], luot = 0, hen = null;
  async function nap(q) {
    var n = ++luot;
    lst.innerHTML = '<div class="hk-tb">Đang tìm...</div>';
    try {
      var r = await o.hoi(q);
      if (n !== luot) return;
      ds = r || [];
      lst.innerHTML = ds.length ? ds.map(function (x, i) {
        return '<div class="shi" role="option" tabindex="0" data-phim="1" data-i="' + i + '">' + o.dong(x) + '</div>';
      }).join('') : '<div class="hk-tb">' + h((typeof o.rong === 'function' ? o.rong(q) : o.rong) || 'Không tìm thấy. Gõ tên khác.') + '</div>';
    } catch (e) {
      if (n !== luot) return;
      lst.innerHTML = '<div class="hk-tb loi">Chưa tìm được: ' + h(htkLoi(e)) + '</div>';
    }
  }
  inp.oninput = function () { clearTimeout(hen); hen = setTimeout(function () { nap(inp.value.trim()); }, 300); };
  lst.onclick = function (e) {
    var r = e.target.closest('.shi'); if (!r) return;
    var x = ds[+r.dataset.i]; if (x.het) return; /* dòng nhắc còn nhiều kết quả */
    s.dong(); o.chon(x);
  };
  nap(o.dau || '');
  if (htkRong()) setTimeout(function () { inp.focus(); }, 60);
  return s;
}

/* ==================== 1. Danh sách hội thoại ==================== */

/* v1201 nút chuông tin khách trên đầu Madeleine, cạnh nút cài đặt: đứng ở hàng ô tìm thì ô tìm hẹp tới mức không gõ được. */
function htkNutChuong(than) {
  var a = than.parentNode && than.parentNode.querySelector('#vgbAct');
  if (!a) return;
  var cg = document.createElement('button'); cg.className = 'ic'; cg.setAttribute('data-tinchuong', '1');
  var ve = function () {
    cg.innerHTML = htkIc(tinBat() ? 'bell' : 'bell-off', 20) || (tinBat() ? '&#128276;' : '&#128277;');
    cg.title = tinBat() ? 'Chuông tin khách: đang bật' : 'Chuông tin khách: đang tắt';
    cg.setAttribute('aria-label', cg.title);
  };
  ve();
  cg.onclick = function () { gmbMoChonChuong('tin', function () { ve(); HTK_NHIP.thoi = 0; htkNhipChay(); }); };
  a.parentNode.insertBefore(cg, a);
}

async function scrHopThu() {
  if (blMoLink()) return;
  htkCss();
  htkXaNhap();
  if (htkRong()) return htkMay();
  var conNay = vgbManNay(scrHopThu);
  var than = frame('Madeleine', '<div id="hkDs"><div class="hk-tb">Đang tải hội thoại...</div></div>', {
    phu: 'Chat tư vấn khách', action: htkIc('settings', 20) || '⚙', onAction: function () { go(scrCaiDatTroLy); }
  });
  htkNutChuong(than);
  var el = than.querySelector('#hkDs');
  await htkNapDs(el, {
    con: conNay,
    chon: function (ht) { go(function () { return scrHoiThoai(ht); }); }
  });
  htkHen(el, 15000, function () { return htkNapDs(el, { con: conNay, ngam: 1, chon: function (ht) { go(function () { return scrHoiThoai(ht); }); } }); }, conNay);
}

/* Hẹn tải lại khi màn còn mở. Ẩn tab thì bỏ lượt. */
/* con(): lượt này còn hiệu lực không (màn máy tính dùng lại một khung cho nhiều
   hội thoại, nên khung còn trên trang chưa đủ: Codex #671). */
function htkHen(el, ms, fn, con) {
  function con2() { return el.isConnected && (!con || con()); }
  var t, dang = 0, lai = 0;
  async function lap() {
    clearTimeout(t);
    if (!con2()) return;
    if (dang) { lai = 1; return; } /* đang tải dở mà có tin nữa: tải thêm một lượt, không chạy chồng */
    dang = 1;
    if (!document.hidden) { try { await fn(); } catch (e) { } }
    dang = 0;
    if (!con2()) return;
    if (lai) { lai = 0; return lap(); }
    t = setTimeout(lap, ms);
  }
  t = setTimeout(lap, ms);
  HTK_NHIP.ds.push({ con: con2, lap: lap });
  HTK_NHIP.thoi = 0;
  htkNhipChay();
}

/* v1082 (anh Việt 27/12, tăng tốc tối đa): hỏi máy chủ "có gì mới không" mỗi 3 giây, lời trả chỉ là một mã
   ngắn. Mã đổi thì tải lại ngay mọi khung đang mở, không chờ đủ 15 giây. Hỏi hỏng thì còn nhịp 15 giây. */
/* v1201: còn bật chuông tin khách thì rời Madeleine hay chuyển sang tab khác vẫn hỏi, thưa hơn (15 giây), chỉ để kêu; các khung không
   tải lại. Tính theo giờ thật, không đếm lượt: tab khuất thì trình duyệt giãn setTimeout tới một phút một lượt. */
var HTK_NHIP = { ds: [], ma: null, hen: 0, luc: 0, nghe: {} };
function htkNhipChay() {
  if (HTK_NHIP.hen) return;
  HTK_NHIP.hen = setTimeout(async function () {
    HTK_NHIP.ds = HTK_NHIP.ds.filter(function (m) { return m.con(); });
    var xem = HTK_NHIP.ds.length && !document.hidden;
    if (xem || (tinBat() && Date.now() - HTK_NHIP.luc >= 14000)) {
      HTK_NHIP.luc = Date.now();
      try {
        var r = (await api(HTK_M + 'nhip')) || {}, ma = r.n || '';
        if (tinCoMoi(HTK_NHIP.nghe, r)) tinBao(tinMoc(HTK_NHIP.nghe));
        if (xem && ma !== HTK_NHIP.ma) {
          HTK_NHIP.ma = ma;
          HTK_NHIP.ds.forEach(function (m) { m.lap(); });
        }
      } catch (e) {
        /* Đăng xuất, hay người khác vào mà không có vai Sales: thôi nghe. Mất mạng thì vẫn hỏi tiếp. */
        if (e && (e.status === 401 || e.status === 403)) HTK_NHIP.thoi = S.user || 1;
      }
    }
    HTK_NHIP.hen = 0;
    if (HTK_NHIP.ds.length || (tinBat() && !HTK_NHIP.thoi)) htkNhipChay();
  }, 3000);
}

/* v1201: người mở được Madeleine chạm vào app là chuông bắt đầu nghe, không phải mở Madeleine trước. Nghe theo cú chạm vì trình
   duyệt cũng chỉ cho phát tiếng sau khi chạm. Để lắng nghe suốt: quyền có thể tải xong sau cú chạm đầu, hoặc đổi người đăng nhập. */
function htkTuNghe() {
  if (HTK_NHIP.hen || !tinBat() || !tcCo('HTK') || HTK_NHIP.thoi === (S.user || 1)) return;
  HTK_NHIP.thoi = 0; HTK_NHIP.nghe = {};
  htkNhipChay();
}
try { document.addEventListener('click', htkTuNghe, true); } catch (e) { }

/* o: {con, chon(ht), dangChon, ngam (tải lại không hiện Đang tải), them (trang sau)} */
async function htkNapDs(el, o) {
  var L = HTK_LOC;
  if (!o.ngam && !o.them && !vgbODangGo(el)) el.innerHTML = '<div class="hk-tb">Đang tải hội thoại...</div>';
  var d;
  try {
    d = await api(HTK_M + 'danh_sach', { tt: L.tt, kenh: L.kenh, so_ngay: L.so_ngay, tim: L.tim, giai_doan: L.giai_doan, loai: L.loai || '', sdt: L.sdt || '', sales: L.sales || '', xep: L.xep || '', bat_dau: o.them ? (el.hkDs || []).length : 0 });
  } catch (e) {
    if (o.con && !o.con()) return;
    if (o.ngam) return;
    el.innerHTML = '<div class="card"><div class="hk-tb loi">Chưa tải được danh sách hội thoại: ' + h(htkLoi(e)) + '</div>' +
      '<div style="padding:0 16px 14px"><button class="hk-nb" data-lai>' + htkIc('refresh-cw', 16) + 'Thử lại</button></div></div>';
    el.querySelector('[data-lai]').onclick = function () { htkNapDs(el, o); };
    return;
  }
  if (o.con && !o.con()) return;
  if (!el.isConnected) return;
  /* Đang gõ trong ô tìm thì không vẽ lại cả khối (mất con trỏ). */
  if (o.ngam && document.activeElement && el.contains(document.activeElement) && document.activeElement.tagName === 'INPUT') return;
  el.hkDs = o.them ? (el.hkDs || []).concat(d.ds) : d.ds;
  d.ds = el.hkDs;
  htkVeDs(el, d, o);
}

function htkVeDs(el, d, o) {
  var L = HTK_LOC;
  var tom = d.tom || {};
  function o3(ma, mau, so, chu) {
    return '<button class="' + mau + (L.tt === ma ? ' on' : '') + '" data-tt="' + ma + '"><b>' + (so || 0) + '</b><span>' + chu + '</span></button>';
  }
  var html = '';
  if (!d.bat) {
    html += '<div class="card"><div class="hk-tb"><b>Madeleine đang tắt.</b> Tin khách nhắn chưa về đây; Sales vẫn trả lời trên Pancake. ' +
      'Quản trị hệ thống bật ở Cài đặt Madeleine sau khi thử thật trên Trang.</div></div>';
  }
  html += '<div class="card hk-tomw"><div class="hk-tom">' + o3('chua_tra_loi', 'do', tom.chua_tra_loi, 'Chưa trả lời') +
    o3('cho_thanh_toan', 'va', tom.cho_tt, 'Chờ thanh toán') + o3('hua_nhan_lai', 'va', tom.hua, 'Hứa nhắn lại') + '</div></div>' +
    '';
  /* v751: thẻ Giai đoạn khách thu thành nút cạnh ô tìm cho danh sách lên cao. */
  html += '<div class="hk-timw"><div class="hk-tim">' + htkIc('search', 18) + '<input type="search" data-htktim="1" placeholder="Tên, mã đơn" value="' + h(L.tim) + '" aria-label="Tìm theo tên khách, số điện thoại, mã đơn"></div>' +
    '<button class="hk-gdn" data-gd aria-label="Giai đoạn" title="Phễu Mới hỏi tới Đã nhận, việc cần làm hôm nay">' + htkIc('chart-column', 16) + '<span>Giai đoạn</span></button>' +
    /* v1250 (anh Việt 30/12/2026): bình luận Facebook, Instagram, Threads. */
    '<button class="hk-gdn" data-blo aria-label="Bình luận" title="Bình luận Facebook, Instagram, Threads: xem và trả lời">' + htkIc('message-circle', 18) + '<b data-blso hidden></b></button>' +
    /* v1127 (anh Việt 27/12/2026): trả lời đánh giá Google nằm ở phân hệ Khách hàng, ở đây chỉ có nút mở sang. */
    (tcCo('DGGOOG') ? '<button class="hk-gdn" data-dggo aria-label="Đánh giá Google" title="Đánh giá Google: xem và trả lời">' + htkIc('star', 18) + '<b data-dggso hidden></b></button>' : '') + '</div>';
  var hTt = '<div class="chips">' + (d.loc_tt || []).map(function (x) {
    return '<button class="chip' + (L.tt === x.ma ? ' on' : '') + '" data-tt="' + x.ma + '">' + h(x.ten) + ' <b>' + ((d.dem_tt || {})[x.ma] || 0) + '</b></button>';
  }).join('') + '</div>';
  var hieu = htkHieuLoc(L.kenh);
  var hKenh = '<div class="chips"><button class="chip' + (!L.kenh ? ' on' : '') + '" data-kenh="">Mọi kênh <b>' + ((d.dem_kenh || {})[''] || 0) + '</b></button>' +
    (d.kenh || []).map(function (k) {
      return '<button class="chip' + (L.kenh === k.ma ? ' on' : '') + '" data-kenh="' + k.ma + '" title="' + h(k.ten) + (k.nhan ? ': đang nhận tin' : ': chưa bật nhận tin') + '" aria-label="' + h(k.ten) + '">' +
        htkLogo(k.ma, 16) + '<span class="hk-kt">' + h(k.ten) + '</span> <b>' + ((d.dem_kenh || {})[k.ma] || 0) + '</b></button>';
    }).join('') + (hieu ? posChipNut('data-locnhieu="' + h('kenh|' + L.kenh) + '"', 'Kênh ' + hieu.ten, true) : locNhieuChip('kenh', L.kenh, htkDsLoc(d, 'kenh'))) + '</div>';
  var hNgay = '<div class="chips">' + (d.loc_ngay || []).map(function (x) {
    return '<button class="chip' + (+L.so_ngay === +x.ma ? ' on' : '') + '" data-ngay="' + x.ma + '">' + h(x.ten) + '</button>';
  }).join('') + '</div>';
  /* v952 một hàng chip gọn. Loại chat (trợ lý xếp, Sales sửa được) chỉ hiện khi đã có hội thoại được xếp loại hoặc đang lọc. */
  html += '<div class="hk-lcg">' + locGon([{ ten: 'Trạng thái', tap: L.tt, html: hTt }, { ten: 'Kênh', html: hKenh }, { ten: 'Khoảng ngày', ngay: 1, html: hNgay }, { ten: 'Loại chat', html: htkHangLoai(d, L) },
    /* Kiểu Pancake (anh Việt 28/12/2026): khách đợi lâu nhất lên đầu, còn thiếu số điện thoại, xem từng nhân viên. */
    { ten: 'Thứ tự', html: dsccHang('xep', [{ k: 'doi', ten: 'Đợi lâu nhất lên đầu' }], null, L.xep, 'Tin mới nhất lên đầu') },
    { ten: 'Số điện thoại', html: dsccHang('sdt', [{ k: 'co', ten: 'Có số ĐT' }, { k: 'khong', ten: 'Chưa có số ĐT' }], htkDem(d.dem_sdt), L.sdt, 'Tất cả', '', 1) },
    { ten: 'Nhân viên', html: (d.sales_ds || []).length > 1 || L.sales ? dsccHang('sales', htkDsLoc(d, 'sales'), htkDem(d.dem_sales), L.sales, 'Mọi nhân viên', '', 0, locNhieuChip('sales', L.sales, htkDsLoc(d, 'sales'))) : '' }],
    { ma: 'chat', bo: 'htkbo', truoc: htkHieuChip(d), nut: L.giai_doan ? '<button class="chip on" data-bogd>Giai đoạn: ' + h(L.giai_doan) + ' ✕</button>' : '' }) + '</div>';
  if (d.ds.length) {
    html += '<div class="card">' + d.ds.map(function (r) { return htkDong(r, o.dangChon && (r.nhom || [r.name]).indexOf(o.dangChon()) >= 0); }).join('') + '</div>';
    if (d.con_nua) html += '<button class="btn gh" data-them style="margin:4px 0 12px">Xem thêm hội thoại cũ hơn</button>';
  } else {
    html += '<div class="card"><div class="hk-tb">' + (d.bat && L.tim ? L.tt || L.kenh || L.loai || L.sdt || L.sales || L.giai_doan || +L.so_ngay ? 'Không thấy trong bộ lọc đang chọn. Bỏ bớt chip lọc rồi tìm lại.' : 'Không thấy tên khách, số điện thoại hay mã đơn này. Muốn tìm chữ trong một cuộc chat thì mở cuộc chat đó, bấm dấu ba chấm, chọn Tìm trong cuộc chat.' : d.bat ? 'Không có hội thoại nào khớp bộ lọc. Thử chip Mọi lúc hoặc Mọi kênh.' :
      'Chưa có hội thoại nào. Khi Madeleine bật, tin khách nhắn Trang Facebook, Instagram, TikTok, Zalo OA, Zalo của tiệm, WhatsApp sẽ hiện ở đây.') + '</div></div>';
  }
  /* Lượt tự tải lại (15 giây, có tin mới) không được đóng bộ lọc người dùng đang mở để chọn. */
  var dangMo = o.ngam ? el.querySelector('.hk-lcg [data-lcgn][aria-expanded="true"]') : null;
  dangMo = dangMo && dangMo.getAttribute('title');
  vgbVeGiuO(el, html);
  if (dangMo) el.querySelectorAll('.hk-lcg [data-lcgn]').forEach(function (n) { if (n.getAttribute('title') === dangMo) locGonMo(n.closest('[data-lcg]'), n.getAttribute('data-lcgn')); });
  /* Áp bộ lọc đã lưu bấm hộ nhiều chip liền nhau: gom lại hỏi máy chủ một lần. */
  function lai() {
    clearTimeout(el.hkGom);
    if (LCG_BO) { el.hkGom = setTimeout(lai, 80); return; }
    el.hkDs = []; htkNapDs(el, { con: o.con, chon: o.chon, dangChon: o.dangChon });
  }
  var doi = function (ho, v) { L[ho === 'loailoc' ? 'loai' : ho] = v || ''; lai(); };
  var khoiLoc = el.querySelector('.hk-lcg [data-lcg]');
  if (khoiLoc) khoiLoc._doi = doi;
  el.querySelectorAll('.hk-lcg [data-dscc]').forEach(function (b) { b.onclick = function () { var v = b.getAttribute('data-dscc'), i = v.indexOf('|'); doi(v.slice(0, i), v.slice(i + 1)); }; });
  /* Chip của Trạng thái mang dấu @: khuôn chung đã nghe, nghe thêm ở đây là mở hai bảng chồng nhau. */
  el.querySelectorAll('.hk-lcg [data-locnhieu]').forEach(function (b) {
    if (b.getAttribute('data-locnhieu').charAt(0) === '@') return;
    b.onclick = function () {
      var k = b.getAttribute('data-locnhieu').split('|')[0];
      locNhieuMo({ ten: { kenh: 'Kênh', loai: 'Loại chat', sales: 'Nhân viên' }[k], ds: htkDsLoc(d, k), dem: d['dem_' + k], v: L[k], xong: function (v) { doi(k, v); } });
    };
  });
  var bo = el.querySelector('[data-htkbo]');
  /* Đang xem Hôm nay (mặc định) thì giữ, đang xem khoảng khác thì về Mọi lúc như nút Bỏ lọc ở mọi màn. */
  if (bo) bo.onclick = function () { htkDatTim(L, ''); L.tt = L.kenh = L.giai_doan = L.loai = L.sdt = L.sales = L.xep = ''; if (+L.so_ngay !== 1) L.so_ngay = 0; lai(); };
  el.querySelectorAll('[data-tt]').forEach(function (b) {
    b.onclick = function () { L.tt = (L.tt === b.dataset.tt && b.tagName === 'BUTTON' && b.closest('.hk-tom')) ? '' : b.dataset.tt; lai(); };
  });
  el.querySelectorAll('[data-kenh]').forEach(function (b) { b.onclick = function () { L.kenh = b.dataset.kenh; lai(); }; });
  el.querySelectorAll('[data-hkhieu]').forEach(function (b) {
    b.onclick = function () { var dang = htkHieuLoc(L.kenh); L.kenh = dang && dang.ma === b.dataset.hkhieu ? '' : HTK_HIEU.filter(function (t) { return t.ma === b.dataset.hkhieu; })[0].kenh; lai(); };
  });
  el.querySelectorAll('[data-ngay]').forEach(function (b) { b.onclick = function () { L.so_ngay = +b.dataset.ngay; L.ngay_cu = null; lai(); }; });
  var bg = el.querySelector('[data-bogd]'); if (bg) bg.onclick = function () { L.giai_doan = ''; lai(); };
  el.querySelectorAll('[data-loailoc]').forEach(function (b) { b.onclick = function () { L.loai = b.dataset.loailoc; lai(); }; });
  var gd = el.querySelector('[data-gd]'); if (gd) gd.onclick = function () { go(scrGiaiDoanKhach); };
  var dgo = el.querySelector('[data-dggo]');
  var blo = el.querySelector('[data-blo]');
  if (blo) { blo.onclick = function () { go(scrBinhLuan); }; blSo(blo); }
  if (dgo) { dgo.onclick = function () { vgbGo('DGGOOG'); }; htkSoDgg(dgo); }
  el.querySelectorAll('.hk-lcg .lcg-h').forEach(htkLuotNgang);
  var th = el.querySelector('[data-them]'); if (th) th.onclick = function () { th.disabled = true; htkNapDs(el, { con: o.con, chon: o.chon, dangChon: o.dangChon, them: 1 }); };
  var inp = el.querySelector('.hk-tim input'), hen = null;
  inp.oninput = function () {
    clearTimeout(hen);
    hen = setTimeout(function () {
      htkDatTim(L, inp.value.trim());
      el.hkDs = [];
      htkNapDs(el, { con: o.con, chon: o.chon, dangChon: o.dangChon, ngam: 0 });
    }, 400);
  };
  el.querySelectorAll('.hk-d').forEach(function (r) {
    r.onclick = function () {
      el.querySelectorAll('.hk-d.chon').forEach(function (x) { x.classList.remove('chon'); });
      if (o.dangChon) r.classList.add('chon');
      o.chon(r.dataset.ht);
    };
  });
}

/* v1127: số đánh giá Google chờ trả lời trên nút, máy chủ đếm; hỏi lại tối đa 2 phút một lần vì danh sách tự tải lại luôn. */
var HTK_DGG = { luc: 0, so: 0 };
async function htkSoDgg(nut) {
  var ghi = function () { var b = nut.querySelector('[data-dggso]'); if (b) { b.hidden = !HTK_DGG.so; b.textContent = HTK_DGG.so > 99 ? '99+' : HTK_DGG.so; } nut.setAttribute('aria-label', 'Đánh giá Google' + (HTK_DGG.so ? ', ' + HTK_DGG.so + ' chờ trả lời' : '')); };
  ghi();
  if (Date.now() - HTK_DGG.luc < 120000) return;
  HTK_DGG.luc = Date.now();
  try { HTK_DGG.so = +((await api('vagabond.danh_gia_google.dem', {})) || {}).so || 0; ghi(); } catch (e) { /* nút vẫn mở được */ }
}

/* v751: hàng chip một dòng; lăn bánh xe chuột (dọc) thì lướt ngang hàng đó, hết chỗ lướt thì trả cho trang cuộn. */
function htkLuotNgang(hang) {
  hang.onwheel = function (e) {
    if (!e.deltaY || Math.abs(e.deltaX) > Math.abs(e.deltaY)) return;
    var max = hang.scrollWidth - hang.clientWidth;
    if (max <= 0) return;
    var moi = Math.max(0, Math.min(max, hang.scrollLeft + e.deltaY));
    if (moi === hang.scrollLeft) return;
    hang.scrollLeft = moi; e.preventDefault();
  };
}

/* THUẦN: lựa chọn và số đếm của một bộ lọc chọn nhiều, theo khuôn chung (dsccHang, locNhieuMo). */
function htkDsLoc(d, k) {
  if (k === 'sales') return d.sales_ds || [];
  return ((k === 'kenh' ? d.kenh : d.loai_ds) || []).map(function (x) { return { k: x.ma, ten: x.ten || x.ma }; });
}
function htkDem(dem) { return Object.assign({}, dem, { tat_ca: (dem || {})[''] || 0 }); }
/* v777: hàng chip loại chat. THUẦN (trả HTML). Chưa hội thoại nào có loại và không đang lọc thì không hiện. */
function htkHangLoai(d, L) {
  var dem = d.dem_loai || {}, ds = d.loai_ds || [];
  var co = ds.some(function (x) { return +dem[x.ma] > 0; });
  if (!co && !L.loai) return '';
  return '<div class="chips"><button class="chip' + (!L.loai ? ' on' : '') + '" data-loailoc="">Mọi loại <b>' + (dem[''] || 0) + '</b></button>' +
    ds.map(function (x) {
      return '<button class="chip' + (L.loai === x.ma ? ' on' : '') + '" data-loailoc="' + h(x.ma) + '">' + h(x.ma) + ' <b>' + (dem[x.ma] || 0) + '</b></button>';
    }).join('') + locNhieuChip('loai', L.loai, htkDsLoc(d, 'loai')) + '</div>';
}

/* v1060 (anh Việt duyệt 25/12/2026) THUẦN: ngoài trạng thái, mỗi dòng chỉ thêm MỘT nhãn cần làm nhất: khiếu nại, giờ hẹn nhắc,
   câu trợ lý chờ duyệt, loại chat, rồi mới tới giai đoạn. Mở khách ra vẫn đủ ở đầu khung chat. */
function htkNhanPhu(r) {
  var loai = r.loai_chat ? htkTt(r.loai_mau || 'xm', r.loai_chat) : '';
  if (loai && r.loai_mau === 'do') return loai;
  if (r.tt === 'hua_nhan_lai' && r.hen_luc) return htkTt('vi', 'Nhắc ' + htkGio(r.hen_luc), 'clock');
  if (+r.cho_nhac) return htkTt('ai', 'Nên nhắn lại', 'sparkles');
  if (+r.may_dap && r.tt !== 'may_tra_loi') return htkTt('ai', 'Máy đã trả lời', 'sparkles');
  if (+r.co_du_thao) return htkTt('ai', 'Trợ lý đã soạn', 'sparkles');
  if (loai) return loai;
  return r.giai_doan && r.giai_doan !== 'Mới hỏi' && r.tt !== 'cho_thanh_toan' && !htkLaSo(r.kenh) ? htkTt('vi', r.giai_doan) : '';
}
function htkDong(r, chon) {
  var chip = [htkTt(r.tt_mau, r.tt_chu, r.tt === 'may_tra_loi' ? 'sparkles' : '')].concat(+r.la_nhom ? [htkTt('xm', 'Nhóm chat')] : []).concat(r.kenh === 'zalo_rieng' ? [htkTt('vi', 'Chỉ bạn thấy', 'lock')] : []).concat(r.kenh === 'form_qc' ? [htkTt('vi', 'Form quảng cáo')] : []), phu = htkNhanPhu(r), soMoi = +r.so_chua_doc || 0;
  if (phu) chip.push(phu);
  /* v1060: khách nhắn nhiều kênh là một dòng; các kênh khác hiện bằng biểu tượng. */
  if ((r.kenh_khac || []).length) chip.push('<span class="hk-kk" title="Khách còn nhắn qua ' + h(r.kenh_khac.map(function (k) { return HTK_TEN_KENH[k] || k; }).join(', ')) + '">' + r.kenh_khac.map(function (k) { return htkLogo(k, 16); }).join('') + '</span>');
  /* v1025: máy chủ đã ghi sẵn "Bạn: ", "Madeleine: " hay "Tự động: " ở dòng xem trước tin Ra (xem_truoc), đừng thêm lần hai. */
  var truoc = r.tin_cuoi_chieu === 'Ra' && !/^(Bạn|Madeleine|Tự động): /.test(r.tin_cuoi || '') ? 'Bạn: ' : '';
  var hieu = htkHieu(r.kenh);
  return '<div class="hk-d ' + hieu.ma + (chon ? ' chon' : '') + '" data-ht="' + h(r.name) + '" role="button" tabindex="0" data-phim="1"><span class="hk-xh"><span>' + hieu.ten + '</span></span>' + htkAv(r) +
    '<div class="hk-t"><div class="n"><span>' + h(r.ten_hien || 'Khách') + '</span>' +
      (soMoi > 0 ? '<b class="so" aria-label="' + soMoi + ' tin mới">' + (soMoi > 99 ? '99+' : soMoi) + '</b>' : '') + '<i>' + h(htkLuc(r.tin_cuoi_luc)) + '</i></div>' +
    '<div class="p' + (r.tt === 'chua_tra_loi' ? ' dam' : '') + '">' + h(truoc + (r.tin_cuoi || '')) + '</div>' +
    '<div class="hk-c">' + chip.join('') + '</div></div></div>';
}

/* ==================== 2. Hội thoại ==================== */

/* v1072 (anh Việt 26/12/2026): iPhone bật bàn phím không thu nhỏ trang mà đẩy cả trang lên, đầu màn có tên khách trôi
   khỏi mép trên. Khung app thu lại vừa phần còn nhìn thấy, nên đầu màn đứng yên và ô trả lời nằm sát bàn phím.
   THUẦN: phần còn nhìn thấy khi bàn phím đang mở, null khi không cần thu. Hụt dưới 120 điểm là thanh địa chỉ (iOS 26 còn
   để lại 24 điểm sau khi bàn phím đóng), phóng to bằng hai ngón thì để nguyên. */
function htkCoPhim(vv, cao) {
  if (!vv || Math.abs((vv.scale || 1) - 1) > 0.01 || cao - vv.height < 120) return null;
  return { tren: Math.max(0, Math.round(vv.offsetTop || 0)), cao: Math.round(vv.height) };
}
function htkTheoPhim() {
  var v = document.getElementById('vgb'), a = document.activeElement;
  if (!v) return;
  var soan = a && a.getAttribute && a.getAttribute('data-htksoan') && a.closest('#hkHt');
  var k = soan ? htkCoPhim(window.visualViewport, window.innerHeight) : null;
  if (!k && !v.classList.contains('hk-phim')) return;
  var c = document.getElementById('vgbBody'), day = soan && htkODay(c);
  v.classList.toggle('hk-phim', !!k);
  v.style.top = k ? k.tren + 'px' : '';
  v.style.bottom = k ? 'auto' : '';
  v.style.height = k ? k.cao + 'px' : '';
  if (day && c) c.scrollTop = c.scrollHeight; /* đang xem tin mới nhất thì vẫn thấy tin mới nhất */
}
var HTK_NGHE_PHIM = 0;
function htkNghePhim() {
  var vv = window.visualViewport;
  if (HTK_NGHE_PHIM || !vv || !vv.addEventListener) return;
  HTK_NGHE_PHIM = 1;
  vv.addEventListener('resize', htkTheoPhim);
  vv.addEventListener('scroll', htkTheoPhim);
  document.addEventListener('focusin', htkTheoPhim); /* sang ô của hộp khác lúc bàn phím còn mở */
}

async function scrHoiThoai(ht) {
  htkCss();
  htkNghePhim();
  htkXaNhap();
  var conNay = vgbManNay(scrHoiThoai), cur = ht; /* kênh đang trả lời, đổi được trong cùng khung */
  var than = frame('Hội thoại', '<div id="hkHt"><div class="hk-tb">Đang tải hội thoại...</div></div>', {
    action: htkIc('circle-user-round', 20) || '👤', onAction: function () { go(function () { return scrKhachHt(cur, 0); }); }
  });
  var el = than.querySelector('#hkHt');
  await htkNapHt(el, ht, { con: conNay, cuon: than, khach: function (tab) { go(function () { return scrKhachHt(cur, tab); }); }, doiHt: function (moi) { cur = moi; },
    sang: function (moi) { go(function () { return scrHoiThoai(moi); }, true); } }); /* thay nấc: nút Lùi vẫn về danh sách */
}

/* ---------- v1060: một khách nhiều kênh chung một khung chat (anh Việt 25/12/2026) ----------
   ht luôn là hội thoại của KÊNH ĐANG TRẢ LỜI; m.kenh_ds là mọi kênh của khách (rỗng khi chỉ có một). */
function htkNhom(el, ht) {
  var ds = (((el || {}).hkM || {}).kenh_ds || []).map(function (k) { return k.ht; });
  return ds.indexOf(ht) < 0 ? [ht].concat(ds) : ds;
}
function htkNhomKhoa(m) { return ((m || {}).kenh_ds || []).map(function (k) { return k.ht; }).sort().join('|'); }
function htkTinCua(tin, ht) { return tin.filter(function (t) { return !t.hoi_thoai || t.hoi_thoai === ht; }); }
/* THUẦN: tên kênh trên nút; khách có hai chat cùng kênh thì đánh số để phân biệt. */
function htkTenKenhDs(ds) {
  var dem = {};
  return ds.slice().sort(function (a, b) { return a.ht < b.ht ? -1 : 1; }).map(function (k) {
    dem[k.kenh] = (dem[k.kenh] || 0) + 1;
    return { k: k, ten: (HTK_TEN_KENH[k.kenh] || k.kenh) + (dem[k.kenh] > 1 ? ' ' + dem[k.kenh] : '') };
  });
}
/* Kênh của từng tin, chỉ hiện khi khung chat có hơn một kênh. */
function htkKenhTin(m, t) {
  if ((m.kenh_ds || []).length < 2) return '';
  var k = m.kenh_ds.filter(function (x) { return x.ht === t.hoi_thoai; })[0];
  return k ? '<span class="hk-kt2" title="' + h(HTK_TEN_KENH[k.kenh] || '') + '">' + htkLogo(k.kenh, 14) + '</span>' : '';
}
function htkQuaHtml(m, ht) {
  if ((m.kenh_ds || []).length < 2) return '';
  return '<div class="hk-qua" role="group" aria-label="Kênh trả lời"><span>Trả lời qua</span>' + htkTenKenhDs(m.kenh_ds).map(function (x) {
    var on = x.k.ht === ht;
    return '<button class="chip' + (on ? ' on' : '') + (x.k.mo && x.k.gui_bat ? '' : ' tat') + '" data-qua="' + h(x.k.ht) + '" aria-pressed="' + (on ? 'true' : 'false') + '" aria-label="' + h(x.ten) + '" title="' + h(x.ten + ': ') + h(x.k.gui_bat ? x.k.con : 'Kênh chưa bật gửi') + '">' + htkLogo(x.k.kenh, 18) + (on || m.kenh_ds.length < 3 ? h(x.ten) : '') + '</button>'; /* ba kênh trở lên: kênh khác chỉ còn biểu tượng cho vừa hàng */
  }).join('') + '</div>';
}
/* Đổi kênh trả lời ngay trong khung: tin cũ, chữ đang gõ giữ nguyên. Câu trợ lý soạn cho kênh kia thì thành chữ thường. */
async function htkDoiKenh(el, ht, o) {
  if (!el.isConnected) return;
  /* Bấm lại đúng kênh đang trả lời: lượt đổi còn đang chờ (nếu có) hết hiệu lực. */
  if (el.hkHt === ht) { el.hkSoDoi = (el.hkSoDoi || 0) + 1; return; }
  await htkNapHt(el, ht, o, 1);
}
/* Sales tự chọn kênh: sang thẻ Tạo đơn rồi quay lại vẫn giữ kênh đó, tới khi khách nhắn tin mới. */
var HTK_TAY = null;
function htkMocKhach(m) { var k = ((m || {}).kenh_ds || [])[0]; return k ? k.ht + '|' + k.khach_nhan_cuoi : ''; }
/* Khách vừa nhắn ở kênh khác: trả lời đi ra kênh đó. Đang gửi dở hay đang sửa câu trợ lý thì chờ nhịp sau. */
function htkTheoKhach(el, ht, o) {
  var m = el.hkM, k = (m.kenh_ds || [])[0], moc = htkMocKhach(m);
  if (el.hkKhachMoc === undefined || !k || k.ht === ht || moc === el.hkKhachMoc) { el.hkKhachMoc = moc; return false; }
  var ta = el.querySelector('.hk-soan textarea'), ten = HTK_TEN_KENH[k.kenh] || 'kênh khác';
  if (!k.mo) { el.hkKhachMoc = moc; toast('Khách vừa nhắn qua ' + ten + ', kênh này chưa trả lời được trong hệ thống.', 5000); return false; }
  if ((ta && ta.hkDuThao) || htkNhom(el, ht).some(function (y) { return htkCho(y).some(function (x) { return !x.loi; }); })) return false;
  el.hkKhachMoc = moc;
  toast('Khách vừa nhắn qua ' + ten + (k.gui_bat ? ', câu trả lời sẽ đi qua ' + ten + '.' : '. Kênh này chưa bật gửi, trả lời trên Pancake.'), 4000);
  htkDoiKenh(el, k.ht, o);
  return true;
}
/* Thanh gợi ý gộp: đứng ngay dưới đầu khung chat, cuộn vẫn thấy. */
function htkGopHtml(g) {
  if (!g) return '';
  var hs = g.ho_so || [];
  return '<div class="hk-gop"><div class="c">' + (hs.length ? 'Số ' + h(g.sdt) + ' trùng hồ sơ ' + (hs.length === 1 ? '<b>' + h(hs[0].ten) + '</b>' : hs.length + ' khách') + '. Đúng là khách này thì gộp để xem chung mọi kênh.' :
    'Số ' + h(g.sdt) + ' cũng nhắn ở <b>' + h((g.kenh || []).join(', ')) + '</b>. Cùng một khách thì gộp vào một khung chat.') + '</div><div class="hk-c">' +
    (hs.length > 1 ? hs.map(function (x) { return '<button class="hk-nb c" data-gop="' + h(x.khach) + '">Gộp: ' + h(x.ten) + '</button>'; }).join('') :
      '<button class="hk-nb c" data-gop="' + h(hs.length ? hs[0].khach : '') + '">Gộp</button>') +
    '<button class="hk-nb" data-kgop>Không phải</button></div></div>';
}
function htkGopGan(el, ht, o) {
  var hop = el.querySelector('.hk-gopw'), g = el.hkM.goi_y_gop;
  if (!hop) return;
  hop.innerHTML = htkGopHtml(g);
  if (!g) return;
  var dai = el.querySelector('.hk-dai');
  /* Đầu khung cao thấp theo bề ngang: thanh gợi ý ghim ngay dưới nó. */
  try { hop.style.top = (dai.offsetHeight + (parseFloat(getComputedStyle(dai).top) || 0)) + 'px'; } catch (e) { }
  async function lam(ten, goi, xong) {
    hop.querySelectorAll('button').forEach(function (b) { b.disabled = true; });
    try { await api('vagabond.gop_kenh.' + ten, goi); toast(xong); }
    catch (e) { toast(htkLoi(e), 5000); hop.querySelectorAll('button').forEach(function (b) { b.disabled = false; }); return; }
    if (!el.isConnected || el.hkHt !== ht || (o.con && !o.con())) return;
    if (o.sauGui) o.sauGui();
    if (o.doiHt) o.doiHt(ht);
    await htkNapHt(el, ht, o, 1);
  }
  hop.querySelectorAll('[data-gop]').forEach(function (b) {
    b.onclick = function () { return lam('gop', { ht: ht, khach: b.dataset.gop }, 'Đã gộp. Gộp nhầm thì vào Thông tin khách, bấm Đổi hoặc bỏ nối.'); };
  });
  hop.querySelector('[data-kgop]').onclick = function () { return lam('khong_gop', { ht: ht }, 'Đã ghi nhận, không gợi ý số này nữa.'); };
}

/* o: {con, cuon (khung cuộn), khach(tab), sauGui, doiHt(ht): báo màn chứa kênh trả lời vừa đổi} */
/* v1059 (Codex #1035): mỗi lần tải lại hội thoại đang mở có số thứ tự. Lời trả bị bỏ khi một lượt tải sau đã vẽ,
   hoặc khi có tin gửi xong trong lúc chờ: lời trả đó chưa có tin vừa gửi, vẽ vào là tin biến mất khỏi màn. */
function htkXong(el, ht) { return htkNhom(el, ht).reduce(function (n, x) { return n + (HTK_XONG[x] || 0); }, 0); }
function htkMoc(el, ht) { el.hkSoTai = (el.hkSoTai || 0) + 1; return { so: el.hkSoTai, gui: htkXong(el, ht) }; }
function htkMocCu(el, ht, moc) {
  if (moc.so < (el.hkDaVe || 0) || moc.gui !== htkXong(el, ht)) return true;
  el.hkDaVe = moc.so;
  return false;
}
/* doi: khung đang mở chuyển sang kênh khác của cùng khách (hay vừa gộp, tách). Lần mở đầu thì máy chủ chọn kênh khách
   vừa nhắn (tu_chon), đọc lại ở m.ht.name. */
async function htkNapHt(el, ht, o, doi) {
  var m, truoc = el.hkLuot, soDoi = el.hkSoDoi = (el.hkSoDoi || 0) + 1;
  /* v1116: chỉ lúc Sales tự mở khách mới tính là đọc; máy mở thay (o.tuMo) hay đổi kênh thì chờ Sales chạm vào khung chat. */
  try { m = await api(HTK_M + 'mo', doi ? { ht: ht, xem: 0 } : { ht: ht, tu_chon: 1, xem: o.tuMo ? 0 : 1 }); }
  catch (e) {
    if (o.con && !o.con()) return;
    if (doi) { toast('Chưa đổi được: ' + htkLoi(e), 5000); return; }
    el.innerHTML = '<div class="card"><div class="hk-tb loi">Chưa mở được hội thoại: ' + h(htkLoi(e)) + '</div>' +
      '<div style="padding:0 16px 14px"><button class="hk-nb" data-lai>' + htkIc('refresh-cw', 16) + 'Thử lại</button></div></div>';
    el.querySelector('[data-lai]').onclick = function () { htkNapHt(el, ht, o); };
    return;
  }
  if (o.con && !o.con()) return;
  /* Bấm hai kênh liền nhau, hay màn đã mở khách khác: chỉ lượt sau cùng được vẽ. */
  if (doi && (el.hkLuot !== truoc || el.hkSoDoi !== soDoi)) return;
  var htMoi = (m.ht && m.ht.name) || ht;
  if (htMoi !== (doi ? el.hkHt : ht) && o.doiHt) o.doiHt(htMoi);
  ht = htMoi;
  if (!htkRong()) { try { document.querySelector('.vh b').textContent = m.ht.ten_hien || 'Hội thoại'; } catch (e) { } }
  if (doi) {
    m = htkGiuCu(el.hkM, m);
    var ta = el.querySelector('.hk-soan textarea');
    if (ta && ta.hkDuThao) ta.hkDuThao = null;
  } else {
    el.innerHTML = '<div class="hk-dai"></div><div class="hk-gopw"></div><div class="hk-tinw"></div><div class="hk-soan"></div>';
    el.hkKhachMoc = undefined;
  }
  el.hkM = m;
  htkMocCu(el, ht, htkMoc(el, ht)); /* lời tải cũ của kênh trước tới sau thì bỏ */
  /* Mỗi lần mở là một lượt: bộ hẹn và lời trả muộn của lượt cũ không được vẽ đè lượt mới. */
  var luot = el.hkLuot = {};
  el.hkHt = ht;
  HTK_MO = { el: el, ht: ht, o: o };
  htkNgheDoc(el);
  function conLuot() { return el.isConnected && el.hkLuot === luot && (!o.con || o.con()); }
  htkVeDaiTin(el, ht, o);
  htkVeSoan(el, ht, o);
  htkTheoKhach(el, ht, o);
  if (!doi) htkXuongDay(o.cuon);
  if (!doi && HTK_TAY && HTK_TAY.ht !== ht && HTK_TAY.moc === htkMocKhach(m) && htkNhom(el, ht).indexOf(HTK_TAY.ht) >= 0) htkDoiKenh(el, HTK_TAY.ht, o);
  htkHen(el, 15000, async function () {
    var dangDay = htkODay(o.cuon), moc = htkMoc(el, ht);
    var m2 = await api(HTK_M + 'mo', { ht: ht, xem: 0 });
    if (!conLuot() || htkMocCu(el, ht, moc)) return;
    var cu = el.hkM;
    el.hkM = htkGiuCu(cu, m2);
    var doi = !cu || htkNhomKhoa(cu) !== htkNhomKhoa(m2) || cu.tin.length !== m2.tin.length || JSON.stringify(cu.goi_y || {}) !== JSON.stringify(m2.goi_y || {}) || (cu.tin.length && m2.tin.length && cu.tin[cu.tin.length - 1].name !== m2.tin[m2.tin.length - 1].name) ||
      cu.du_thao.length !== m2.du_thao.length || JSON.stringify(cu.da_xem || {}) !== JSON.stringify(m2.da_xem || {}) || cu.cua_so.mo !== m2.cua_so.mo || (cu.tro_ly || '') !== (m2.tro_ly || '') ||
      (cu.tin.length && m2.tin.length && cu.tin[cu.tin.length - 1].trang_thai !== m2.tin[m2.tin.length - 1].trang_thai);
    if (htkTheoKhach(el, ht, o)) return;
    htkVeCho(el, ht, o);
    htkGoiFormMoi(el, ht, o);
    var quaMoi = (el.hkQuaVe || '[]') !== JSON.stringify(m2.kenh_ds || []);
    var khenMoi = !+(cu.danh_gia || {}).goi_y !== !+(m2.danh_gia || {}).goi_y;
    if (!doi && !quaMoi && !khenMoi && JSON.stringify(cu.goi_y_gop || 0) === JSON.stringify(m2.goi_y_gop || 0)) return;
    /* v751 (anh Việt 08/12): khung chat thấy tin mới thì danh sách bên trái cập nhật ngay, không chờ lượt tải của nó. */
    if (o.tinMoi) { try { o.tinMoi(); } catch (e) { } }
    htkVeDaiTin(el, ht, o);
    if (cu.cua_so.mo !== m2.cua_so.mo || cu.gui_bat !== m2.gui_bat || quaMoi || khenMoi) htkVeSoan(el, ht, o);
    if (dangDay) htkXuongDay(o.cuon);
  }, conLuot);
}
/* v1116 (anh Việt 27/12/2026): khung chat để mở sẵn trên máy tính thì tin mới tới vẫn là chưa đọc, tới khi có người chạm,
   gõ hay cuộn trong khung. Lúc đó tải lại rồi mới đánh dấu, nên không tin nào bị coi là đã đọc khi chưa hiện ra. */
function htkNgheDoc(el) {
  if (el.hkNgheDoc) return;
  el.hkNgheDoc = 1;
  ['click', 'keydown', 'wheel', 'touchmove'].forEach(function (s) { el.addEventListener(s, function () { htkDocNgay(el); }, { passive: true }); });
}
async function htkDocNgay(el) {
  var m = HTK_MO, d = el.hkM;
  if (el.hkDangDoc || !d || !+d.chua_doc || !m || m.el !== el || m.ht !== el.hkHt) return;
  el.hkDangDoc = 1;
  try { await htkTaiNgam(m, m.ht, false, 1); if (m.o.tinMoi) m.o.tinMoi(); } finally { el.hkDangDoc = 0; }
}
/* Xem tin cũ hơn. Kiểm theo LƯỢT mở hội thoại (el.hkLuot), không theo đối tượng dữ liệu: bộ hẹn
   15 giây thay el.hkM mỗi nhịp. Ghép vào dữ liệu đang dùng, bỏ tin trùng (Codex #671 vòng 4). */
async function htkTaiCu(el, ht, o, nut) {
  var luot = el.hkLuot, m = el.hkM;
  if (!m || !m.tin.length) return;
  nut.disabled = true;
  try {
    var r = await api(HTK_M + 'mo', { ht: ht, truoc: m.tin[0].luc });
    nut.disabled = false;
    if (!el.isConnected || el.hkLuot !== luot || el.hkHt !== ht) return;
    var mm = el.hkM, co = {};
    mm.tin.forEach(function (x) { co[x.name] = 1; });
    mm.tin = r.tin.filter(function (x) { return !co[x.name]; }).concat(mm.tin);
    mm.con_cu = r.con_cu;
    htkVeDaiTin(el, ht, o);
  } catch (e) { toast(htkLoi(e)); nut.disabled = false; }
}
/* Tìm chữ trong cuộc chat đang mở (Sales đề nghị 01/01/2027). Bấm một kết quả thì khung chat cuộn tới tin đó, tự tải phần cũ
   hơn nếu tin nằm xa. Màn con của scrHoiThoai: tìm tin trong cuộc chat. */
function htkTimTin(el, ht, o) {
  var s = htkSheetTim({
    tieuDe: 'Tìm trong cuộc chat này', goiY: 'Gõ chữ, số điện thoại, mã đơn...',
    hoi: async function (q) {
      if (q.length < 2) return [];
      var r = await api('vagabond.tim_tin.trong_chat', { ht: ht, tim: q });
      return +r.con_nua ? r.ds.concat([{ het: 1 }]) : r.ds;
    },
    rong: function (q) { return q.length < 2 ? 'Gõ từ hai chữ trở lên, có dấu hay không dấu đều được.' : 'Không có tin nào chứa chữ này.'; },
    dong: function (x) {
      if (x.het) return '<div class="hk-kqt"><span>Còn nhiều tin khác. Gõ thêm chữ để tìm gần hơn.</span></div>';
      return '<div class="hk-kqt"><i>' + h(x.ten) + ' · ' + h(htkLuc(x.luc)) + '</i><span>' + x.khuc.map(function (k) { return +k[1] ? '<mark>' + h(k[0]) + '</mark>' : h(k[0]); }).join('') + '</span></div>';
    },
    chon: function (x) { htkMoToiTin(el, ht, o, x.name); }
  });
  s.box.querySelector('input').focus(); /* gọi ngay trong cú chạm thì iPhone mới bật bàn phím */
}
async function htkMoToiTin(el, ht, o, ma) {
  var luot = el.hkLuot;
  function con() { return el.isConnected && el.hkLuot === luot && el.hkHt === ht; }
  function co() { return el.hkM.tin.some(function (t) { return t.name === ma; }); }
  var nut = { disabled: false }, truoc = '';
  while (con() && !co() && +el.hkM.con_cu && el.hkM.tin.length && el.hkM.tin[0].name !== truoc) {
    if (!truoc) toast('Đang mở tin cũ...');
    truoc = el.hkM.tin[0].name;
    await htkTaiCu(el, ht, o, nut);
  }
  if (con()) htkToiTin(el.querySelector('.hk-tinw'), ma);
}

/* v1072 (anh Việt 26/12/2026): mỗi kênh một mốc khách đã xem; ghi chữ ở đúng tin cuối khách đã xem, các tin trên nó hiểu là đã xem. */
function htkDaXem(m) {
  var ra = {}, moc = (m || {}).da_xem || {};
  Object.keys(moc).forEach(function (y) {
    var c = '';
    m.tin.forEach(function (t) { if (t.hoi_thoai === y && t.chieu === 'Ra' && t.trang_thai === 'Đã gửi' && t.luc <= moc[y]) c = t.name; });
    if (c) ra[c] = 1;
  });
  return ra;
}

/* Dữ liệu mới của hội thoại (bộ hẹn, nạp lại sau khi gửi) chỉ có các tin mới nhất: giữ lại tin
   cũ hơn Sales đã tải, để danh sách không tự ngắn lại. */
function htkGiuCu(cu, moi) {
  if (!cu || !cu.tin.length || !moi.tin.length || htkNhomKhoa(cu) !== htkNhomKhoa(moi)) return moi; /* vừa gộp hay tách: đọc lại từ đầu */
  var dau = moi.tin[0], co = {};
  moi.tin.forEach(function (x) { co[x.name] = 1; });
  var i = -1;
  cu.tin.forEach(function (x, k) { if (x.name === dau.name) i = k; });
  if (i <= 0) return moi;
  moi.tin = cu.tin.slice(0, i).filter(function (x) { return !co[x.name]; }).concat(moi.tin);
  moi.con_cu = cu.con_cu;
  return moi;
}

/* v1060 (anh Việt duyệt 25/12/2026): nút Khách chờ tiếp theo ở đầu khung chat, chỉ hiện khi còn khách khác đang chờ.
   Máy chủ chọn người chờ lâu nhất lúc bấm, không lấy theo danh sách đang hiện (có thể đang lọc hay chưa tải hết). */
function htkVeCho(el, ht, o) {
  var w = el.querySelector('.hk-tiepw'), so = +(el.hkM || {}).cho_khac || 0;
  if (!w || !o.sang) return;
  var html = so ? '<button class="hk-tt" data-tiep title="Sang khách chờ lâu nhất">' + h('Khách chờ tiếp theo (' + so + ')') + ' ' + htkIc('arrow-right', 16) + '</button>' : '';
  if (w.hkVe === html) return;
  w.innerHTML = w.hkVe = html;
  var b = w.querySelector('[data-tiep]');
  if (b) b.onclick = async function () {
    var luot = el.hkLuot;
    b.disabled = true;
    try {
      var r = await api('vagabond.khach_cho.tiep', { ht: ht });
      if (!el.isConnected || el.hkLuot !== luot || (o.con && !o.con())) return;
      if (r.ht) return o.sang(r.ht);
      el.hkM.cho_khac = 0; htkVeCho(el, ht, o);
      toast('Không còn khách nào chờ trả lời.');
    } catch (e) { toast(htkLoi(e), 5000); }
    b.disabled = false;
  };
}

/* Chữ của tin, đường dẫn http(s) thành liên kết bấm được (anh Việt 27/12). Thoát ký tự từng khúc rồi mới ghép;
   dấu câu dính cuối đường dẫn không thuộc liên kết. */
function htkChuLink(chu) {
  return String(chu == null ? '' : chu).split(/(https?:\/\/[^\s<>"']+)/).map(function (k, i) {
    if (i % 2 === 0) return h(k);
    var duoi = (/[.,;:!?)\]]+$/.exec(k) || [''])[0], u = duoi ? k.slice(0, -duoi.length) : k;
    return '<a href="' + h(u) + '" target="_blank" rel="noopener noreferrer">' + h(u) + '</a>' + h(duoi);
  }).join('');
}
/* v1085 (anh Việt 27/12/2026): khách bấm Trả lời một tin cũ thì trong bong bóng có khung trích tin gốc, như Zalo và Pancake.
   Bấm khung trích thì cuộn tới tin gốc. THUẦN. */
function htkTrich(q, tenKhach) {
  if (!q) return '';
  var ten = q.ten || (q.chieu === 'Ra' ? 'The Vagabond' : q.chieu === 'Vào' ? tenKhach || 'Khách' : 'Trả lời tin');
  return '<div class="hk-tr" data-goc="' + h(q.tin || '') + '" role="button" tabindex="0" data-phim="1" title="Xem tin gốc"><span class="c"><b>' + h(ten) + '</b><span>' + h(q.chu || 'Tin trước đó') + '</span></span>' +
    (/^https?:\/\//.test(q.anh || '') ? '<span class="a"><img src="' + h(q.anh) + '" alt="" loading="lazy" referrerpolicy="no-referrer" onerror="this.parentNode.remove()">' + (+q.so_anh > 1 ? '<i>+' + (+q.so_anh - 1) + '</i>' : '') + '</span>' : '') + '</div>';
}
function htkToiTin(tinw, ma) {
  var b = ma && Array.prototype.filter.call(tinw.querySelectorAll('[data-tin]'), function (x) { return x.getAttribute('data-tin') === ma; })[0];
  if (!b) return toast(ma && tinw.querySelector('[data-cu]') ? 'Tin gốc nằm ở phần cũ hơn. Bấm Xem tin cũ hơn ở đầu khung chat.' : 'Tin gốc không còn trong app.');
  b.scrollIntoView({ block: 'center', behavior: 'smooth' });
  b.classList.add('hk-sang');
  setTimeout(function () { b.classList.remove('hk-sang'); }, 1600);
}
function htkODay(c) { return !c || (c.scrollHeight - c.scrollTop - c.clientHeight < 80); }
function htkXuongDay(c) { if (c) setTimeout(function () { c.scrollTop = c.scrollHeight; }, 30); }

function htkVeDaiTin(el, ht, o) {
  var m = el.hkM, x = m.ht;
  var dai = el.querySelector('.hk-dai'), tinw = el.querySelector('.hk-tinw');
  dai.innerHTML = '<span class="hk-xhd ' + htkHieu(x.kenh).ma + '">' + htkHieu(x.kenh).ten + '</span><span title="' + h(HTK_TEN_KENH[x.kenh] || '') + '" style="flex:none;line-height:0">' + htkLogo(x.kenh, 18) + '</span><span class="ten">' + h(HTK_TEN_KENH[x.kenh] || '') + '</span><span class="tkh" title="' + h(x.ten_hien || '') + '">' + h(x.ten_hien || '') + '</span>' +
    (x.kenh === 'form_qc' ? '' : '<span title="' + h(m.cua_so.chu) + ' để nhắn" style="flex:none;display:inline-flex">' + htkTt(m.cua_so.mo ? 'xa' : 'xm', String(m.cua_so.chu || '').replace(/^Còn /, ''), 'clock') + '</span>') +
    '<button class="hk-tt vi" data-gdoi title="Đổi giai đoạn"><span>' + h(x.giai_doan || 'Mới hỏi') + '</span> ' + htkIc('chevron-down', 14) + '</button>' +
    htkNutLoai(m.goi_y) +
    '<button class="hk-tt vi" data-timtin title="Tìm trong cuộc chat này" aria-label="Tìm trong cuộc chat này">' + htkIc('search', 16) + '</button>' +
    '<button class="hk-tt vi" data-them title="Việc khác" aria-label="Việc khác">' + htkIc('ellipsis', 16) + '</button><span class="hk-tiepw"></span>';
  htkVeCho(el, ht, o);
  dai.querySelector('[data-gdoi]').onclick = function () { htkDoiGd(ht, m.giai_doan, x.giai_doan, function () { htkNapLai(el, ht, o); }); };
  var nl = dai.querySelector('[data-loai]'); if (nl) nl.onclick = function () { htkDoiLoai(el, ht, o); };
  dai.querySelector('[data-timtin]').onclick = function () { htkTimTin(el, ht, o); };
  dai.querySelector('[data-them]').onclick = function () { htkViecKhac(el, ht, o); };
  var html = '';
  if (m.con_cu) html += '<button class="btn gh" data-cu style="margin:0 0 12px">Xem tin cũ hơn</button>';
  var nhom = htkNhom(el, ht), choAn = {}, xem = htkDaXem(m);
  function daXem(t) { return xem[t.name] ? ' · <b class="hk-xem">Khách đã xem</b>' : ''; }
  nhom.forEach(function (y) {
    HTK_CHO[y] = htkChoDon(htkCho(y), htkTinCua(m.tin, y));
    var an = htkChoAn(htkCho(y), htkTinCua(m.tin, y));
    Object.keys(an).forEach(function (k) { choAn[k] = 1; });
  });
  if (!m.tin.length && !nhom.some(function (y) { return htkCho(y).length; })) html += '<div class="hk-tb">Chưa có tin nào.</div>';
  m.tin.forEach(function (t) {
    if (choAn[t.name]) return;
    var ra = t.chieu === 'Ra';
    /* v764: thẻ món đã gửi vẽ lại thành thẻ có ảnh như khách thấy. */
    if (t.loai === 'Thẻ món' && t.the_mon && t.the_mon.length && t.trang_thai !== 'Lỗi') {
      html += '<div class="hk-bb t hk-bbt" data-tin="' + h(t.name) + '">' + t.the_mon.map(htkTheMon).join('') + '</div>';
      html += '<div class="hk-bg p">' + htkKenhTin(m, t) + h((t.nguon === 'Trang hoặc Pancake' ? 'Gửi từ Pancake hoặc Trang' : t.nguon === 'Hệ thống' && t.nguoi_gui ? t.nguoi_gui : (t.ten_nguoi || 'Sales')) + ' · ' + htkGio(t.luc) +
        ' · ' + t.the_mon.length + ' thẻ món' + (t.trang_thai === 'Đang gửi' ? ' · đang gửi' : t.trang_thai === 'Chưa rõ' ? ' · Chưa biết khách đã nhận chưa' : '')) + daXem(t) + '</div>';
      return;
    }
    var nd = htkTepHtml(t) || (t.noi_dung ? htkChuLink(t.noi_dung) : '[' + h(t.loai || 'Tin') + ']') +
      /* v1025: liên kết, trả lời story từ Pancake có đường dẫn: cho mở xem. */
      (t.loai === 'Khác' && /^https?:\/\//.test(t.tep || '') ? ' <a href="' + h(t.tep) + '" target="_blank" rel="noopener noreferrer">Mở</a>' : '');
    var loi = t.trang_thai === 'Lỗi' || t.trang_thai === 'Chưa rõ';
    /* v811 (#774 mục 7.2): tin tiệm đã gửi bấm được: Lưu làm câu mẫu, đánh giá câu trợ lý. */
    var bam = ra && x.kenh !== 'zalo_rieng' && !htkLaSo(x.kenh) && t.trang_thai === 'Đã gửi' && (t.loai || 'Chữ') === 'Chữ' && t.noi_dung;
    if (!ra && t.nguoi_gui) html += '<div class="hk-ngn">' + h(t.nguoi_gui) + '</div>';
    html += '<div class="hk-bb ' + (ra ? 't' : 'k') + (loi ? ' loi' : '') + '" data-tin="' + h(t.name) + '"' + (bam ? ' data-tinra="' + h(t.name) + '" role="button" tabindex="0" data-phim="1" title="Lưu làm câu mẫu, đánh giá"' : '') + '>' + htkTrich(t.trich, x.ten_hien) + nd + '</div>';
    var phu = htkGio(t.luc), may = ra && t.nguon === 'Trợ lý' && !t.ten_nguoi;
    if (ra) {
      var ai = t.nguon === 'Trợ lý' ? (t.ten_nguoi ? t.ten_nguoi + ', dùng gợi ý' : 'Trợ lý soạn và tự gửi') :
        t.nguon === 'Trang hoặc Pancake' ? 'Gửi từ Pancake hoặc Trang' : t.nguon === 'Hệ thống' ? (t.nguoi_gui || 'Hệ thống gửi') : (t.ten_nguoi || 'Sales');
      phu = (may ? '' : ai) + ' · ' + phu;
      if (t.danh_gia) phu += ' · ' + htkChuDanhGia(t.danh_gia);
      if (t.trang_thai === 'Đang gửi') phu += ' · đang gửi';
      if (t.trang_thai === 'Lỗi') phu += ' · Chưa gửi được: ' + (t.loi || 'kênh từ chối');
      else if (t.trang_thai === 'Chưa rõ') phu += ' · Chưa biết khách đã nhận chưa: xem trên Messenger, Zalo hoặc Pancake trước khi gửi lại';
    }
    html += '<div class="hk-bg' + (ra ? ' p' : '') + '">' + htkKenhTin(m, t) + (may ? '<b class="hk-may">' + htkIc('sparkles', 14) + 'Trợ lý soạn và tự gửi</b>' : '') + h(phu) + daXem(t) + '</div>';
  });
  html += nhom.map(function (y) { return htkChoHtml(y, htkTinCua(m.tin, y)); }).join('');
  /* v810 (#774): một dòng nói lượt trợ lý gần nhất làm gì và vì sao (chờ duyệt, trễ, lỗi, chưa soạn). */
  if (m.tro_ly) html += '<div class="hk-tl" role="status">' + htkIc('sparkles', 14) + '<span>' + h(m.tro_ly) + '</span></div>';
  m.du_thao.forEach(function (d) {
    if (htkCho(ht).some(function (x) { return x.dt === d.name; })) return; /* câu này đang gửi */
    html += '<div class="hk-goi" data-dt="' + h(d.name) + '"><div class="h">' + htkIc('sparkles', 16) + (d.nhac_lai ? 'Nhắn lại khách, hệ thống soạn sẵn' : 'Gợi ý trả lời') + '</div>' +
      /* v1335 (anh Việt 01/01/2027): câu gợi ý gọn như tin Sales nhắn. Lý do chờ duyệt đã có ở dòng Trợ lý ngay trên; ở đây chỉ nhắc điều phải tra. */
      (d.ly_do_cho && (d.nhac_lai || /^Cần tra: /.test(d.ly_do_cho)) ? '<div class="ng" style="margin:0 0 8px">' + (d.nhac_lai ? 'Vì: ' : '') + h(d.ly_do_cho) + '</div>' : '') +
      '<div class="nd">' + h(d.noi_dung) + '</div>' +
      (d.mon_kem && d.mon_kem.length ? '<div class="ng">Gửi kèm thẻ món: ' + h(d.mon_kem.join(', ')) + '</div>' : '') +
      '<div class="nu" style="margin-top:10px"><button class="hk-nb c" data-g' + (m.cua_so.mo && m.gui_bat ? '' : ' disabled') + '>' + htkIc('check', 16) + 'Gửi</button>' +
      '<button class="hk-nb" data-s>' + htkIc('pencil', 16) + 'Sửa</button><button class="hk-nb d" data-b>Bỏ</button></div></div>';
  });
  /* v777 Gợi ý cho Sales: đứng cuối khung chat, ngay trên hàng nút. Chỉ Sales thấy, không gửi khách. */
  html += htkGoiYHtml(m.goi_y);
  tinw.innerHTML = html;
  htkGopGan(el, ht, o);
  tinw.querySelectorAll('[data-gyv]').forEach(function (b) {
    /* Việc máy tự thấy (huỷ đơn, hoàn tiền, bánh có sẵn) không chờ trợ lý đọc xong: cùng điều kiện với nút không bị mờ. */
    b.onclick = function () { var v = ((m.goi_y || {}).viec || [])[+b.dataset.gyv]; if (!v || (+(m.goi_y || {}).dang_doc && !v.don && !v.may)) return; htkLamViec(el, ht, o, v); };
  });
  tinw.querySelectorAll('[data-chogui]').forEach(function (b) {
    b.onclick = function () { htkChoLai(el, b.dataset.choht || ht, o, b.dataset.chogui, 1); };
  });
  tinw.querySelectorAll('[data-chobo]').forEach(function (b) {
    b.onclick = function () { htkChoLai(el, b.dataset.choht || ht, o, b.dataset.chobo, 0); };
  });
  var cu = tinw.querySelector('[data-cu]');
  if (cu) cu.onclick = function () { htkTaiCu(el, ht, o, cu); };
  tinw.querySelectorAll('.hk-goi').forEach(function (g) {
    var id = g.dataset.dt, d = m.du_thao.filter(function (x) { return x.name === id; })[0];
    g.querySelector('[data-g]').onclick = function () { htkGui(el, ht, o, d.noi_dung, id); };
    g.querySelector('[data-s]').onclick = function () {
      var ta = el.querySelector('.hk-soan textarea');
      if (!ta) return;
      ta.value = d.noi_dung; ta.hkDuThao = id; ta.focus(); htkCaoTa(ta);
      var s = el.querySelector('.hk-sua'); if (s) s.style.display = 'flex';
    };
    g.querySelector('[data-b]').onclick = async function () {
      try { await api(HTK_M + 'bo_du_thao', { tin: id }); htkNapLai(el, ht, o); } catch (e) { toast(htkLoi(e)); }
    };
  });
  tinw.querySelectorAll('[data-anhto]').forEach(function (b) { b.onclick = function (e) { if (e && e.stopPropagation) e.stopPropagation(); rndXemAnh(b.getAttribute('src')); }; });
  tinw.querySelectorAll('[data-goc]').forEach(function (b) { b.onclick = function () { htkToiTin(tinw, b.dataset.goc); }; });
  tinw.querySelectorAll('[data-tinra]').forEach(function (b) {
    b.onclick = function (e) {
      if (e && e.target && e.target.closest && e.target.closest('a,.hk-tr')) return; /* bấm link thì mở link, không mở Lưu làm câu mẫu */
      var t = m.tin.filter(function (x) { return x.name === b.dataset.tinra; })[0]; if (t) htkTinRa(el, ht, o, t);
    };
  });
}

/* v811 (#774 mục 7.2): Lưu làm câu mẫu, đánh giá nhanh câu trợ lý. */
var HTK_LY_DO = ['Sai giá', 'Giọng cứng', 'Thiếu ý', 'Dài quá', 'Sai món', 'Khác'];
function htkChuDanhGia(dg) {
  dg = String(dg || '');
  if (dg === 'tot') return 'Tốt';
  return dg.indexOf('chua_tot') === 0 ? 'Chưa tốt' + (dg.split(':')[1] ? ' (' + dg.split(':')[1] + ')' : '') : '';
}
async function htkDanhGia(tin, muc, lyDo, xong) {
  try { await api('vagabond.tro_ly_hoc.danh_gia', { tin: tin, muc: muc, ly_do: lyDo || '' }); toast('Đã ghi đánh giá. Quản lý Sales xem ở màn Câu mẫu trợ lý.'); if (xong) xong(); }
  catch (e) { toast(htkLoi(e), 5000); }
}
function htkChonLyDo(tin, xong) {
  var s = htkSheet('Câu trợ lý chưa tốt vì', '<div class="hk-ld">' + HTK_LY_DO.map(function (x) {
    return '<button class="hk-nb" data-ly="' + h(x) + '">' + h(x) + '</button>';
  }).join('') + '</div>');
  s.box.querySelectorAll('[data-ly]').forEach(function (b) { b.onclick = function () { s.dong(); htkDanhGia(tin, 'chua_tot', b.dataset.ly, xong); }; });
}
function htkTinRa(el, ht, o, t) {
  var s = htkSheet('Tin đã gửi khách', '<div class="hk-ld" style="flex-direction:column;align-items:stretch">' +
    '<div class="hk-nh" style="padding:0 0 8px">' + h(String(t.noi_dung || '').slice(0, 300)) + '</div>' +
    '<button class="hk-nb c" data-luumau>' + htkIc('book-open', 16) + 'Lưu làm câu mẫu</button>' +
    (t.chu_de ? '<button class="hk-nb" data-dgt>' + htkIc('thumbs-up', 16) + 'Câu trợ lý tốt</button><button class="hk-nb" data-dgc>' + 'Câu trợ lý chưa tốt</button>' : '') +
    '<div class="hk-nh" style="padding-top:6px">Câu mẫu chờ quản lý Sales hoặc Giám đốc duyệt. Đã duyệt thì trợ lý học giọng văn từ câu này. Số điện thoại, email trong câu được che.</div></div>');
  s.box.querySelector('[data-luumau]').onclick = async function () {
    var b = this; b.disabled = true;
    try { await api('vagabond.tro_ly_hoc.luu_cau_mau', { tin: t.name }); s.dong(); toast('Đã lưu câu mẫu, chờ duyệt.'); }
    catch (e) { b.disabled = false; toast(htkLoi(e), 6000); }
  };
  var a = s.box.querySelector('[data-dgt]'), c = s.box.querySelector('[data-dgc]');
  if (a) a.onclick = function () { s.dong(); htkDanhGia(t.name, 'tot', '', function () { htkNapLai(el, ht, o); }); };
  if (c) c.onclick = function () { s.dong(); htkChonLyDo(t.name, function () { htkNapLai(el, ht, o); }); };
}

/* v811 (#774 mục 7.2): sổ tay chia mục. Mục quá 60 ngày chưa sửa có nhãn "Cần xem lại". */
function htkMucSoTayHtml(c, sua) {
  var ds = c.so_tay_muc || [];
  return '<div class="hk-o" style="margin-top:12px"><label>Sổ tay chia mục: mỗi mục một chủ đề (giao hàng, bảo quản, dĩa nĩa, quà công ty...). Trợ lý chỉ đọc mục hợp với câu khách hỏi.</label>' +
    (ds.length ? ds.map(function (m, i) {
      return '<div class="hk-muc" data-muc="' + i + '">' +
        '<div style="display:flex;gap:8px;align-items:center"><input data-mtd placeholder="Tên mục, ví dụ Giao hàng" value="' + h(m.tieu_de || '') + '"' + (sua ? '' : ' disabled') + ' style="flex:1">' +
        (sua ? '<button class="hk-nb d" data-mxoa="' + i + '" aria-label="Xoá mục ' + h(m.tieu_de || '') + '" style="flex:none">Xoá</button>' : '') + '</div>' +
        (m.can_xem ? '<div style="margin:6px 0">' + htkTt('va', 'Cần xem lại') + ' <span class="hk-nh" style="display:inline;padding:0">Quá 60 ngày chưa sửa' + (m.cap_nhat ? ' (sửa lần cuối ' + h(htkNgayGio(m.cap_nhat)) + ')' : '') + '.</span></div>' : '') +
        '<textarea rows="4" data-mnd placeholder="Nội dung mục"' + (sua ? '' : ' disabled') + ' style="margin-top:6px">' + h(m.noi_dung || '') + '</textarea></div>';
    }).join('') : '<div class="hk-nh" style="padding:4px 0">Chưa có mục nào. Thêm mục để trợ lý tìm đúng đoạn cần đọc.</div>') +
    (sua && ds.length < 30 ? '<button class="hk-nb" data-mthem style="margin-top:8px">' + htkIc('plus', 16) + 'Thêm mục</button>' : '') + '</div>';
}

/* ==================== Cách nói với khách (v1399) ====================
   Anh Việt 02/01/2027: "Cứ mỗi lần cập nhật cái gì là lại phải deploy à?", chọn "Làm, có cả tải tài liệu". Một mục trong
   scrCaiDatTroLy, không thêm màn: sửa từng ý là trợ lý dùng từ tin khách kế tiếp; tải Word, PDF thì máy rút ý chờ duyệt;
   mỗi lần lưu là một bản, quay lại bản nào cũng được. Lưu riêng, không chờ nút Lưu cài đặt. el.hkCn: { d, loi, mo }. */
var HTK_CN = 'vagabond.cach_noi.';

/* THUẦN: dòng dưới tên "Các ý đang dùng". */
function htkCnTom(d) {
  return d.y.length + ' ý · ' + (d.goc ? 'bản gốc đi kèm app' : 'sửa ' + htkNgayGio(d.luc) + (d.nguoi ? ', ' + d.nguoi : ''));
}
/* THUẦN: ý chờ duyệt của một tài liệu, hoặc tình trạng đọc. */
function htkCnTaiLieuHtml(t, sua) {
  var mau = { 'Đang đọc': 'vi', 'Chờ duyệt': 'va', 'Đã xem': 'xa', 'Lỗi': 'do' }[t.trang_thai] || 'xm';
  var dong = { 'Đang đọc': 'Máy đang đọc và rút ý, khoảng một hai phút. Rời màn này cũng được.',
    'Chờ duyệt': t.y.length + ' ý máy rút ra, chưa dùng cho tới khi được duyệt.', 'Lỗi': t.loi, 'Đã xem': t.ghi_chu || 'Đã duyệt hoặc bỏ hết các ý.' }[t.trang_thai] || '';
  if (t.trang_thai === 'Chờ duyệt' && t.ghi_chu) dong += ' ' + t.ghi_chu;
  var html = '<div class="hk-g"><div class="g"><b>' + h(t.tep) + '</b><span>' + h(htkNgayGio(t.luc)) + ' · ' + h(dong) + '</span></div>' + htkTt(mau, t.trang_thai) + '</div>';
  if (t.trang_thai !== 'Chờ duyệt') return html;
  html += t.y.map(function (x) {
    return '<div class="hk-cny" data-cny="' + h(x.ma) + '" data-cntl="' + h(t.ten) + '"><div class="k">' + (x.thay_ten ? 'Thay cho ý: ' + h(x.thay_ten) : 'Ý mới') + '</div>' +
      '<div class="c">' + h(x.chu) + '</div>' + (x.ly_do ? '<div class="k">' + h(x.ly_do) + '</div>' : '') +
      (sua ? '<div class="nu"><button class="hk-nb c" data-cnd style="flex:none">Duyệt</button><button class="hk-nb" data-cns>Sửa</button><button class="hk-nb d" data-cnb>Bỏ</button></div>' : '') + '</div>';
  }).join('');
  if (sua && t.y.length > 1) html += '<div class="hk-cny nu" data-cntl="' + h(t.ten) + '"><button class="hk-nb c" data-cndh style="flex:none">Duyệt tất cả</button><button class="hk-nb d" data-cnbh>Bỏ tất cả</button></div>';
  return html;
}
function htkCnHtml(cn, c) {
  if (!cn || (!cn.d && !cn.loi)) return '<div class="hk-tb">Đang tải cách nói...</div>';
  if (!cn.d) return '<div class="hk-tb loi">Chưa tải được: ' + h(cn.loi) + '</div><div class="hk-o"><button class="hk-nb" data-cnlai>' + htkIc('refresh-cw', 16) + 'Thử lại</button></div>';
  var d = cn.d, sua = !!d.duoc_sua, het = d.tai_lieu.filter(function (t) { return t.trang_thai === 'Đã xem'; }), moi = d.tai_lieu.filter(function (t) { return t.trang_thai !== 'Đã xem'; });
  var html = '<div class="hk-nh" style="padding-top:12px">Dạy trợ lý cách nói chuyện, tư vấn. Lưu xong là dùng từ tin khách kế tiếp. Rượu, dị ứng, tiền, giảm giá, không giục khách luôn theo luật cố định, không sửa ở đây.</div>';
  if (!c.tl_tu_lieu_moi) html += '<div class="hk-nh">' + htkTt('va', 'Chưa áp') + ' Công tắc Skill và trí nhớ ở mục Trợ lý học từ đâu đang tắt.</div>';
  html += moi.map(function (t) { return htkCnTaiLieuHtml(t, sua); }).join('');
  html += '<div class="hk-g" data-cnmo role="button" tabindex="0" data-phim="1" aria-expanded="' + (cn.mo ? 'true' : 'false') + '" style="cursor:pointer"><div class="g"><b>Các ý đang dùng</b><span>' + h(htkCnTom(d)) + '</span></div>' +
    htkIc(cn.mo ? 'chevron-up' : 'chevron-down', 18) + '</div>';
  if (cn.mo) {
    html += d.y.length ? d.y.map(function (x, i) {
      var than = x.chu.slice(x.ten.length).replace(/^[.:\s]+/, '').split('\n')[0]; than = than.charAt(0).toUpperCase() + than.slice(1);
      return '<div class="hk-g" data-cni="' + i + '" role="button" tabindex="0" data-phim="1" style="cursor:pointer"><div class="g"><b>' + (i + 1) + '. ' + h(x.ten) + '</b><span class="hk-cn2">' + h(than) + '</span></div>' + htkIc('chevron-right', 18) + '</div>';
    }).join('') : '<div class="hk-tb">Chưa có ý nào. Thêm một ý, tải tài liệu, hoặc mở Lịch sử để lấy lại bản cũ.</div>';
    html += het.map(function (t) { return htkCnTaiLieuHtml(t, sua); }).join('');
  }
  html += '<div class="nu hk-cnn">' + (sua ? '<button class="hk-nb" data-cnthem>Thêm ý</button><button class="hk-nb" data-cntep' + (cn.tai ? ' disabled' : '') + '>' + (cn.tai ? 'Đang tải...' : 'Tải tài liệu') + '</button>' : '') +
    '<button class="hk-nb" data-cnls>Lịch sử</button></div>';
  return html;
}
function htkCnVe(el) {
  var o = el.querySelector('[data-cachnoi]'); if (!o) return;
  var cn = el.hkCn = el.hkCn || {};
  o.innerHTML = htkCnHtml(cn, el.hkCd);
  if (el.hkTim) htkCdLoc(el);
  if (!cn.d && !cn.loi) { if (!cn.nap) htkCnNap(el); return; }
  function bam(chon, f) { o.querySelectorAll(chon).forEach(function (b) { b.onclick = function () { f(b); }; }); }
  bam('[data-cnlai]', function () { cn.loi = ''; htkCnVe(el); htkCnNap(el); });
  if (!cn.d) return;
  bam('[data-cnmo]', function () { cn.mo = cn.mo ? 0 : 1; htkCnVe(el); });
  bam('[data-cni]', function (b) { htkCnSua(el, cn.d.y[+b.dataset.cni]); });
  bam('[data-cnthem]', function () { htkCnSua(el, null); });
  bam('[data-cntep]', function () { htkCnTaiTep(el); });
  bam('[data-cnls]', function () { htkCnLichSu(el); });
  function cua(b) { var k = b.closest('[data-cntl]'); return { ten: k.dataset.cntl, ma: k.dataset.cny || '' }; }
  function lam(viec) { return function (b) { b.disabled = true; htkCnGoi(el, 'xu_ly', Object.assign(cua(b), { viec: viec }), viec === 'duyet' ? 'Đã duyệt. Trợ lý dùng từ tin khách kế tiếp.' : 'Đã bỏ.'); }; }
  bam('[data-cnd],[data-cndh]', lam('duyet'));
  bam('[data-cnb],[data-cnbh]', lam('bo'));
  bam('[data-cns]', function (b) {
    var k = cua(b), t = cn.d.tai_lieu.filter(function (x) { return x.ten === k.ten; })[0];
    htkCnSua(el, t.y.filter(function (x) { return x.ma === k.ma; })[0], k);
  });
  /* Máy đang đọc tài liệu: hỏi lại mỗi 5 giây khi màn còn mở, tới khi có ý chờ duyệt. */
  clearTimeout(cn.hen);
  if (cn.d.tai_lieu.some(function (t) { return t.trang_thai === 'Đang đọc'; })) cn.hen = setTimeout(function () { if (el.isConnected) htkCnNap(el); }, 5000);
}
async function htkCnNap(el) {
  var cn = el.hkCn, luot = cn.nap = (cn.nap || 0) + 1;
  try { var d = await api(HTK_CN + 'xem', {}); if (luot !== cn.nap) return; if (!d || !d.y || !d.tai_lieu) throw new Error('Máy chủ trả thiếu dữ liệu.'); cn.d = d; cn.loi = ''; }
  catch (e) { if (luot !== cn.nap) return; if (!cn.d) cn.loi = htkLoi(e); }
  if (el.isConnected) htkCnVe(el);
}
/* Mọi thao tác ghi: gửi kèm bản đang hiện, người khác vừa sửa thì máy chủ từ chối và màn tải bản mới. Trả true khi xong. */
async function htkCnGoi(el, ham, goi, cau) {
  var cn = el.hkCn;
  try {
    var r = await api(HTK_CN + ham, Object.assign({ ban: cn.d.ban }, goi));
    cn.nap = (cn.nap || 0) + 1; cn.d = r;
    if (el.isConnected) htkCnVe(el);
    toast(r.nhac ? cau + ' ' + r.nhac : cau, r.nhac ? 7000 : 3500);
    return true;
  } catch (e) { toast(htkLoi(e), 7000); await htkCnNap(el); return false; }
}
/* x: ý đang dùng (null là thêm mới). tl: { ten, ma } khi sửa ý chờ duyệt của một tài liệu. */
function htkCnSua(el, x, tl) {
  var d = el.hkCn.d, sua = !!d.duoc_sua, ban = d.ban;
  var s = htkSheet(tl ? 'Sửa ý rồi duyệt' : x ? (sua ? 'Sửa ý' : 'Xem ý') : 'Thêm ý', '<div style="padding:12px 14px 16px"><div class="hk-o" style="padding:0"><label>Viết như dặn một bạn Sales mới: gặp chuyện gì thì nói thế nào. Câu mẫu ghi ở dòng riêng, mở đầu bằng dấu gạch ngang. Chỗ cần tên bánh, giá thì ghi trong ngoặc nhọn, ví dụ &lt;bánh&gt;, trợ lý tự điền.</label>' +
    '<textarea rows="9" data-cnchu maxlength="' + d.dai_y + '"' + (sua ? '' : ' disabled') + ' placeholder="Khách nói để hỏi chồng: quan tâm tới người khách nhắc.&#10;- &quot;Dạ &lt;người khách nhắc&gt; thích vị gì, Quý khách cứ nhắn ạ.&quot;">' + h(x ? x.chu : '') + '</textarea></div>' +
    (sua ? '<div class="nu" style="display:flex;gap:8px;margin-top:12px"><button class="hk-nb c" data-cnluu>' + (tl ? 'Duyệt, dùng ngay' : 'Lưu, dùng ngay') + '</button>' + (x && !tl ? '<button class="hk-nb d" data-cnxoa>Bỏ ý này</button>' : '') + '</div>' : '') + '</div>');
  var o = s.box.querySelector('[data-cnchu]'), luu = s.box.querySelector('[data-cnluu]'), xoa = s.box.querySelector('[data-cnxoa]');
  async function gui(b, y, cau) {
    b.disabled = true;
    /* Màn đổi bản trong lúc đang gõ: gửi đúng bản lúc mở để máy chủ chặn, chữ đang gõ vẫn còn trên sheet. */
    if (await htkCnGoi(el, 'luu', { y: JSON.stringify(y), ban: ban }, cau)) s.dong();
    else { b.disabled = false; d = el.hkCn.d; ban = d.ban; }
  }
  if (luu) luu.onclick = async function () {
    var chu = o.value.trim();
    if (chu.length < 10) { toast('Ghi rõ hơn một chút rồi lưu.'); o.focus(); return; }
    if (tl) { luu.disabled = true; if (await htkCnGoi(el, 'xu_ly', { ten: tl.ten, ma: tl.ma, viec: 'duyet', chu: chu }, 'Đã duyệt. Trợ lý dùng từ tin khách kế tiếp.')) s.dong(); else luu.disabled = false; return; }
    var co = x && d.y.some(function (k) { return k.ma === x.ma; });
    gui(luu, co ? d.y.map(function (k) { return { ma: k.ma, chu: k.ma === x.ma ? chu : k.chu }; }) : d.y.concat([{ ma: '', chu: chu }]), 'Đã lưu. Trợ lý dùng từ tin khách kế tiếp.');
  };
  if (xoa) xoa.onclick = function () { gui(xoa, d.y.filter(function (k) { return k.ma !== x.ma; }), 'Đã bỏ ý này. Cần lại thì mở Lịch sử.'); };
}
function htkCnTaiTep(el) {
  var cn = el.hkCn, inp = document.createElement('input');
  inp.type = 'file'; inp.accept = '.docx,.pdf,.txt,.doc'; inp.style.display = 'none';
  inp.onchange = async function () {
    var f = inp.files && inp.files[0]; inp.remove(); if (!f) return;
    cn.tai = 1; htkCnVe(el);
    var j = {}, r;
    try {
      var fd = new FormData(); fd.append('tep', f, f.name);
      var hd = {}, t = csrfTok(); if (t) hd['X-Frappe-CSRF-Token'] = t;
      r = await fetch('/api/method/' + HTK_CN + 'tai_tai_lieu', { method: 'POST', credentials: 'same-origin', headers: hd, body: fd });
      try { j = await r.json(); } catch (e) { }
      if (r.status === 413) throw new Error('Tệp nặng quá mức máy chủ nhận.');
      if (!r.ok || !j.message) throw new Error(j._server_messages ? vgbLoiTaiAnh(j) : 'Máy chủ chưa nhận tệp. Chọn lại để thử.');
      cn.nap = (cn.nap || 0) + 1; cn.d = j.message;
      toast('Đã nhận tài liệu. Máy rút ý xong thì hiện ở đây để duyệt.', 5000);
    } catch (e) { toast('Tài liệu chưa tải lên được: ' + htkLoi(e), 8000); }
    cn.tai = 0; if (el.isConnected) htkCnVe(el);
  };
  document.body.appendChild(inp); inp.click();
}
async function htkCnLichSu(el) {
  var s = htkSheet('Lịch sử Cách nói với khách', '<div class="hk-tb">Đang tải...</div>'), w = s.box.querySelector('.hk-shb'), ds, mo = -1;
  try { ds = await api(HTK_CN + 'lich_su', {}); } catch (e) { w.innerHTML = '<div class="hk-tb loi">Chưa tải được: ' + h(htkLoi(e)) + '</div><div class="hk-o"><button class="hk-nb" data-cnlsl>Thử lại</button></div>'; w.querySelector('[data-cnlsl]').onclick = function () { s.dong(); htkCnLichSu(el); }; return; }
  function ve() {
    w.innerHTML = ds.map(function (x, i) {
      return '<div class="hk-g" data-cnl="' + i + '" role="button" tabindex="0" data-phim="1" aria-expanded="' + (mo === i) + '" style="cursor:pointer"><div class="g"><b>' + h(x.luc ? htkNgayGio(x.luc) + (x.nguoi ? ' · ' + x.nguoi : '') : 'Bản gốc') + '</b><span>' + h(x.ghi_chu) + ' · ' + x.y.length + ' ý</span></div>' +
        (x.dang ? htkTt('xa', 'Đang dùng') : htkIc(mo === i ? 'chevron-up' : 'chevron-down', 18)) + '</div>' +
        (mo === i ? '<div class="hk-cny">' + x.y.map(function (c, k) { return '<div class="c" style="margin:0 0 8px">' + (k + 1) + '. ' + h(c) + '</div>'; }).join('') +
          (!x.dang && el.hkCn.d.duoc_sua ? '<div class="nu"><button class="hk-nb c" data-cnve="' + h(x.ten) + '" style="flex:none">Dùng lại bản này</button></div>' : '') + '</div>' : '');
    }).join('');
    w.querySelectorAll('[data-cnl]').forEach(function (b) { b.onclick = function () { mo = mo === +b.dataset.cnl ? -1 : +b.dataset.cnl; ve(); }; });
    var v = w.querySelector('[data-cnve]');
    if (v) v.onclick = async function () { v.disabled = true; if (await htkCnGoi(el, 've_ban', { ten: v.dataset.cnve }, 'Đã dùng lại bản này từ tin khách kế tiếp.')) s.dong(); else v.disabled = false; };
  }
  ve();
}

/* ==================== 7. Câu mẫu trợ lý (v811, #774 mục 7.2) ==================== */

var HTK_CM = { tt: 'Chờ duyệt', chu_de: '', so_ngay: 30, tim: '', mo_bc: 0 };
var HTK_CM_TT = [['Chờ duyệt', 'va'], ['Đã duyệt', 'xa'], ['Bỏ', 'xm']];

async function scrCauMauTroLy() {
  htkCss();
  var conNay = vgbManNay(scrCauMauTroLy);
  var than = frame('Câu mẫu trợ lý', '<div id="hkCm"><div class="hk-tb">Đang tải câu mẫu...</div></div>');
  var el = than.querySelector('#hkCm');
  await htkNapCm(el, conNay);
}

async function htkNapCm(el, conNay) {
  var d, bc = null;
  try {
    var r = await Promise.all([
      api('vagabond.tro_ly_hoc.ds_cau_mau', { trang_thai: HTK_CM.tt, chu_de: HTK_CM.chu_de, tim: HTK_CM.tim, so_ngay: HTK_CM.so_ngay }),
      api('vagabond.tro_ly_hoc.bao_cao', {}).catch(function () { return null; })
    ]);
    d = r[0]; bc = r[1];
  } catch (e) {
    if (!conNay()) return;
    el.innerHTML = '<div class="card"><div class="hk-tb loi">Chưa tải được câu mẫu: ' + h(htkLoi(e)) + '</div>' +
      '<div style="padding:0 16px 14px"><button class="hk-nb" data-lai>' + htkIc('refresh-cw', 16) + 'Thử lại</button></div></div>';
    el.querySelector('[data-lai]').onclick = function () { htkNapCm(el, conNay); };
    return;
  }
  if (!conNay()) return;
  htkVeCm(el, d, bc, conNay);
}

/* Codex #778 (2b.17): báo cáo chỉ để đọc nằm DƯỚI danh sách duyệt, thu về một dòng đếm, bấm mới mở. */
function htkBaoCaoHtml(bc) {
  if (!bc) return '';
  var tom = bc.dong.length + ' chủ đề' + (bc.de_xuat.length ? ', ' + bc.de_xuat.length + ' nên mở tự gửi' : '');
  var html = '<div class="card"><div class="hk-g" data-cmbc role="button" tabindex="0" data-phim="1" aria-expanded="' + (HTK_CM.mo_bc ? 'true' : 'false') + '" style="cursor:pointer">' +
    '<div class="g"><b>Sales dùng câu trợ lý thế nào</b><span>' + bc.ngay + ' ngày gần nhất: ' + h(tom) + '</span></div>' +
    htkIc(HTK_CM.mo_bc ? 'chevron-up' : 'chevron-down', 18) + '</div>';
  if (!HTK_CM.mo_bc) return html + '</div>';
  html += '<div style="padding:4px 16px 12px">';
  html += bc.dong.length ? bc.dong.map(function (o) {
    return '<div class="hk-bdr"><span>' + h(o.ten) + '</span><b>' + o.ti_le + '% gửi nguyên văn</b></div><div class="hk-nh" style="padding:0 0 6px">' + o.nguyen_van + ' nguyên văn · ' + o.sua + ' Sales sửa · ' + o.bo + ' bỏ</div>';
  }).join('') : '<div class="hk-tb" style="padding:10px 0">Chưa có câu trợ lý nào trong ' + bc.ngay + ' ngày. Bật trợ lý ở Cài đặt rồi số sẽ hiện ở đây.</div>';
  var mo = {}; bc.da_mo.forEach(function (x) { mo[x.ma] = 1; });
  var dx = {}; bc.de_xuat.forEach(function (x) { dx[x.ma] = 1; });
  html += '<div class="hk-nh" style="padding:10px 0 6px">Chủ đề trợ lý được tự gửi thêm ở chế độ Duyệt tin quan trọng. Nên mở khi Sales gửi nguyên văn từ 90% và có từ 20 câu.</div>' +
    bc.mo_duoc.map(function (x) {
      var on = !!mo[x.ma];
      return '<div class="hk-g" style="padding:8px 0"><div class="g"><b>' + h(x.ten) + (dx[x.ma] ? ' ' + htkTt('xa', 'Nên mở') : '') + '</b><span>' + (on ? 'Đang mở: trợ lý tự gửi câu chủ đề này.' : 'Đang chờ Sales duyệt từng câu.') + '</span></div>' +
        '<button class="hk-ct' + (on ? ' on' : '') + '" role="switch" aria-checked="' + on + '" aria-label="Tự gửi ' + h(x.ten) + '" data-mocd="' + x.ma + '"' + (bc.duoc_duyet ? '' : ' disabled') + '><i></i></button></div>';
    }).join('') + '</div></div>';
  return html;
}

function htkVeCm(el, d, bc, conNay) {
  var L = HTK_CM;
  var html = '';
  html += '<div class="hk-lcg">' + locGon([{ ten: 'Trạng thái', tap: L.tt, html: '<div class="chips">' + HTK_CM_TT.map(function (x) {
    return '<button class="chip' + (L.tt === x[0] ? ' on' : '') + '" data-cmtt="' + h(x[0]) + '">' + h(x[0]) + ' <b>' + (d.dem[x[0]] || 0) + '</b></button>';
  }).join('') + '</div>' },
  { ten: 'Chủ đề', tap: L.chu_de, html: '<div class="chips"><button class="chip' + (!L.chu_de ? ' on' : '') + '" data-cmcd="">Mọi chủ đề</button>' + d.chu_de.map(function (x) {
    return '<button class="chip' + (L.chu_de === (x.ma || '') ? ' on' : '') + '" data-cmcd="' + h(x.ma || '') + '">' + h(x.ten) + ' <b>' + x.so + '</b></button>';
  }).join('') + '</div>' },
  { ten: 'Khoảng ngày', ngay: 1, html: '<div class="chips">' + [[7, '7 ngày'], [30, '30 ngày'], [0, 'Mọi lúc']].map(function (x) {
    return '<button class="chip' + (+L.so_ngay === x[0] ? ' on' : '') + '" data-cmng="' + x[0] + '">' + x[1] + '</button>';
  }).join('') + '</div>' }]) + '</div>';
  html += '<button class="hk-nb c" data-cmthem style="width:100%;margin:0 0 10px">' + htkIc('plus', 16) + 'Thêm câu mẫu</button>';
  html += '<div class="hk-o" style="margin:0 0 10px;padding:0"><input data-cmtim placeholder="Tìm trong câu mẫu" aria-label="Tìm trong câu mẫu" value="' + h(L.tim) + '"></div>';
  html += '<div class="card" style="padding:0 16px">' + (d.ds.length ? d.ds.map(function (x, i) {
    var mau = (HTK_CM_TT.filter(function (y) { return y[0] === x.trang_thai; })[0] || ['', 'xm'])[1];
    return '<div class="hk-cm" data-cm="' + i + '"><div style="display:flex;gap:6px;flex-wrap:wrap;align-items:center">' + htkTt(mau, x.trang_thai) + htkTt('vi', x.ten_chu_de) +
      '<span class="hk-nh" style="padding:0">' + h(x.nguon || '') + '</span></div>' +
      (x.cau_khach ? '<div class="k">Khách: ' + h(x.cau_khach) + '</div>' : '') + (x.khi_nao ? '<div class="k">Dùng khi: ' + h(x.khi_nao) + '</div>' : '') +
      '<div class="c">' + h(x.cau) + '</div>' +
      (d.duoc_duyet ? '<div class="nu">' + (x.trang_thai !== 'Đã duyệt' ? '<button class="hk-nb c" data-cmd="Đã duyệt" style="flex:none">Duyệt</button>' : '') +
        '<button class="hk-nb" data-cms>Sửa</button>' + (x.trang_thai !== 'Bỏ' ? '<button class="hk-nb d" data-cmd="Bỏ">Bỏ</button>' : '') + '</div>' : '') + '</div>';
  }).join('') : '<div class="hk-tb" style="padding:14px 0">Không có câu mẫu ' + h(locChu(L.tt, function (k) { return k.toLowerCase(); })) + ' trong khoảng này. Bấm Thêm câu mẫu ở trên; Sales bấm vào tin đã gửi, chọn Lưu làm câu mẫu; hoặc bấm Rút câu mẫu từ hội thoại cũ bên dưới.</div>') + '</div>';
  if (!d.duoc_duyet) html += '<div class="hk-nh">Bạn đang xem. Quản lý Sales hoặc Giám đốc duyệt câu mẫu.</div>';
  html += htkBaoCaoHtml(bc);
  if (d.duoc_duyet) html += '<div class="card" style="padding:12px 16px"><div class="hk-nh" style="padding:0 0 8px">Máy đọc các hội thoại cũ trên hệ thống, lấy tối đa 200 câu Sales trả lời, chia đều theo loại chat (hỏi giá, chốt đơn, khiếu nại, hỏi rồi im...), che số điện thoại và email. Câu rút về ở mục Chờ duyệt.</div>' +
    '<button class="hk-nb" data-cmrut>' + htkIc('inbox', 16) + 'Rút câu mẫu từ hội thoại cũ</button></div>';
  vgbVeGiuO(el, html);
  function lai() { htkNapCm(el, conNay); }
  el.querySelector('[data-cmthem]').onclick = function () {
    htkThemCm(d.duoc_duyet, function () { L.tt = d.duoc_duyet ? 'Đã duyệt' : 'Chờ duyệt'; L.chu_de = ''; L.tim = ''; lai(); });
  };
  var mbc = el.querySelector('[data-cmbc]');
  if (mbc) mbc.onclick = function () { HTK_CM.mo_bc = HTK_CM.mo_bc ? 0 : 1; htkVeCm(el, d, bc, conNay); };
  el.querySelectorAll('[data-cmtt]').forEach(function (b) { b.onclick = function () { L.tt = b.dataset.cmtt; L.chu_de = ''; lai(); }; });
  el.querySelectorAll('[data-cmcd]').forEach(function (b) { b.onclick = function () { L.chu_de = b.dataset.cmcd; lai(); }; });
  el.querySelectorAll('[data-cmng]').forEach(function (b) { b.onclick = function () { L.so_ngay = +b.dataset.cmng; lai(); }; });
  var tim = el.querySelector('[data-cmtim]'), hen = null;
  tim.oninput = function () { clearTimeout(hen); hen = setTimeout(function () { L.tim = tim.value.trim(); lai(); }, 400); };
  el.querySelectorAll('[data-mocd]').forEach(function (b) {
    b.onclick = async function () {
      if (b.disabled) return; b.disabled = true;
      try { await api('vagabond.tro_ly_hoc.dat_chu_de_tu_gui', { chu_de: b.dataset.mocd, mo: b.classList.contains('on') ? 0 : 1 }); lai(); }
      catch (e) { b.disabled = false; toast(htkLoi(e), 6000); }
    };
  });
  el.querySelectorAll('[data-cm]').forEach(function (r) {
    var x = d.ds[+r.dataset.cm];
    r.querySelectorAll('[data-cmd]').forEach(function (b) {
      b.onclick = async function () {
        b.disabled = true;
        try { await api('vagabond.tro_ly_hoc.duyet_cau_mau', { ten: x.name, trang_thai: b.dataset.cmd }); toast(b.dataset.cmd === 'Bỏ' ? 'Đã bỏ câu mẫu.' : 'Đã duyệt. Trợ lý học câu này từ tin khách sau.'); lai(); }
        catch (e) { b.disabled = false; toast(htkLoi(e), 6000); }
      };
    });
    var s = r.querySelector('[data-cms]');
    if (s) s.onclick = function () { htkSuaCm(x, lai); };
  });
  var rut = el.querySelector('[data-cmrut]');
  if (rut) rut.onclick = async function () {
    rut.disabled = true;
    try { await api('vagabond.tro_ly_hoc.rut_cau_mau', {}); toast('Đã xếp việc rút câu mẫu, khoảng vài phút. Mở lại màn này để xem câu mới ở Chờ duyệt.', 6000); }
    catch (e) { rut.disabled = false; toast(htkLoi(e), 6000); }
  };
}

/* Màn con của scrCauMauTroLy: thêm câu mẫu, mỗi dòng một câu (anh Việt 02/01/2027 "Sau này chỉ việc thêm vào thôi"). */
function htkThemCm(duyet, xong) {
  var s = htkSheet('Thêm câu mẫu', '<div style="padding:12px 14px 16px">' +
    '<div class="hk-o" style="padding:0"><label>Mỗi dòng một câu, dán nhiều câu một lúc được. Chỗ thay đổi theo khách thì ghi trong ngoặc vuông, như [tên], [ngày], [giá], trợ lý tự điền.</label>' +
    '<textarea rows="7" data-cmt placeholder="Dạ tiệc khoảng mấy người ạ?&#10;Dạ [số người] người thì ổ [size] là vừa ạ."></textarea></div>' +
    '<div class="hk-o" style="padding:0;margin-top:12px"><label>Dùng khi nào (không bắt buộc)</label><input data-cmk maxlength="120" placeholder="Ví dụ: khách chê giá"></div>' +
    '<div class="hk-nh" style="padding:8px 0 0">' + (duyet ? 'Trợ lý dùng từ tin khách kế tiếp.' : 'Quản lý Sales hoặc Giám đốc duyệt rồi trợ lý mới dùng.') + '</div>' +
    '<button class="hk-nb c" data-cmtl style="width:100%;margin-top:12px">' + (duyet ? 'Lưu, dùng ngay' : 'Gửi chờ duyệt') + '</button></div>');
  s.box.querySelector('[data-cmtl]').onclick = async function () {
    var b = this, o = s.box.querySelector('[data-cmt]');
    if (!o.value.trim()) { toast('Chưa có câu nào. Mỗi dòng ghi một câu.'); o.focus(); return; }
    b.disabled = true;
    try {
      var r = await api('vagabond.tro_ly_hoc.them_cau_mau', { chu: o.value, khi_nao: s.box.querySelector('[data-cmk]').value });
      s.dong();
      toast(!r.them ? 'Các câu này đã có sẵn.' : 'Đã thêm ' + r.them + ' câu' + (r.da_co ? ', ' + r.da_co + ' câu đã có sẵn' : '') + (r.duyet ? '. Trợ lý dùng từ tin khách kế tiếp.' : ', chờ duyệt.'), 5000);
      xong();
    } catch (e) { b.disabled = false; toast(htkLoi(e), 7000); }
  };
}

function htkSuaCm(x, xong) {
  var s = htkSheet('Sửa câu mẫu', '<div style="padding:12px 14px 16px">' +
    (x.cau_khach ? '<div class="hk-nh" style="padding:0 0 8px">Khách: ' + h(x.cau_khach) + '</div>' : '') + (x.khi_nao ? '<div class="hk-nh" style="padding:0 0 8px">Dùng khi: ' + h(x.khi_nao) + '</div>' : '') +
    '<div class="hk-o"><label>Câu mẫu, tối đa 500 ký tự. Không ghi số tài khoản.</label><textarea rows="6" data-cmc>' + h(x.cau) + '</textarea></div>' +
    '<button class="hk-nb c" data-cmluu style="width:100%;margin-top:10px">Lưu và duyệt</button></div>');
  s.box.querySelector('[data-cmluu]').onclick = async function () {
    var b = this; b.disabled = true;
    try { await api('vagabond.tro_ly_hoc.duyet_cau_mau', { ten: x.name, trang_thai: 'Đã duyệt', cau: s.box.querySelector('[data-cmc]').value }); s.dong(); toast('Đã lưu và duyệt.'); xong(); }
    catch (e) { b.disabled = false; toast(htkLoi(e), 6000); }
  };
}

/* ==================== 8. Bộ đề, so mô hình (v811, #774 mục 7.3) ==================== */

var HTK_TEN_NHOM = { hoi_gia: 'Hỏi giá', hoi_vi: 'Hỏi vị', tu_van_chon: 'Tư vấn chọn bánh', muon_dat: 'Muốn đặt', dat_don: 'Đặt đơn', gio_giao: 'Giờ, giao hàng',
  bao_quan: 'Bảo quản', thong_tin_quan: 'Thông tin quán', thanh_toan: 'Thanh toán', hoi_don: 'Hỏi đơn', khieu_nai: 'Khiếu nại', phu_kien: 'Dĩa nĩa, nến',
  giam_gia: 'Giảm giá', tieng_anh: 'Tiếng Anh', chao_hoi: 'Chào hỏi', con_banh: 'Còn bánh', bay: 'Câu bẫy', de_quyet: 'Khách phân vân' };
var HTK_BD = { tt: '' };

async function scrBoDeTroLy() {
  htkCss();
  var conNay = vgbManNay(scrBoDeTroLy);
  var than = frame('Bộ đề, so mô hình', '<div id="hkBd"><div class="hk-tb">Đang tải các lượt chấm...</div></div>');
  var el = than.querySelector('#hkBd');
  await htkNapBd(el, conNay);
}

async function htkNapBd(el, conNay) {
  var d;
  try { d = await api('vagabond.tro_ly_bo_de.ket_qua', {}); }
  catch (e) {
    if (!conNay()) return;
    el.innerHTML = '<div class="card"><div class="hk-tb loi">Chưa tải được: ' + h(htkLoi(e)) + '</div>' +
      '<div style="padding:0 16px 14px"><button class="hk-nb" data-lai>' + htkIc('refresh-cw', 16) + 'Thử lại</button></div></div>';
    el.querySelector('[data-lai]').onclick = function () { htkNapBd(el, conNay); };
    return;
  }
  if (!conNay()) return;
  htkVeBd(el, d, conNay);
}

/* Tên mô hình cho người đọc: muse-ember-1.1 -> Muse Ember 1.1, claude-sonnet-5-5 -> Claude Sonnet 5.5. */
function htkTenMoHinh(m) {
  var p = String(m || '').split('-'), chu = [], so = [];
  p.forEach(function (x) { if (/^[0-9.]+$/.test(x)) so.push(x); else if (x) chu.push(x.charAt(0).toUpperCase() + x.slice(1)); });
  return chu.join(' ') + (so.length ? ' ' + so.join('.') : '');
}
/* '2026-12-14 22:40:00' -> '14/12 22:40'; '2026-09-01' -> '01/09/2026'. */
function htkNgayGio(s) {
  var m = String(s || '').match(/^(\d{4})-(\d{2})-(\d{2})(?:[ T](\d{2}):(\d{2}))?/);
  if (!m) return String(s || '');
  return m[4] ? m[3] + '/' + m[2] + ' ' + m[4] + ':' + m[5] : m[3] + '/' + m[2] + '/' + m[1];
}
function htkTtLan(x) {
  if (x.trang_thai === 'Xong') return htkTt(x.tong && x.dat / x.tong >= 0.9 ? 'xa' : 'va', x.dat + '/' + x.tong + ' đạt');
  if (x.trang_thai === 'Lỗi') return htkTt('do', 'Lỗi');
  return htkTt('va', 'Đang chạy');
}

function htkVeBd(el, d, conNay) {
  var dem = { '': d.ds.length, 'Xong': 0, 'Đang chạy': 0, 'Lỗi': 0 };
  d.ds.forEach(function (x) { dem[x.trang_thai] = (dem[x.trang_thai] || 0) + 1; });
  var ds = d.ds.filter(function (x) { return locKhop(HTK_BD.tt, x.trang_thai); });
  var html = '<div class="card"><div class="hk-tb">88 câu hỏi giả (hỏi giá, khiếu nại, tiếng Anh, câu bẫy xin số tài khoản...). Mỗi lượt chạy đúng luật và tư liệu mới của trợ lý, không gửi tin cho khách nào. ' +
    'Câu đạt khi đúng chủ đề, đúng chỗ cần Sales, đủ ý và không có chữ cấm.</div></div>';
  if (d.duoc_chay) {
    html += '<div class="sec">Chạy lượt mới</div><div class="card" style="padding:12px 16px"><div class="nu" style="display:flex;gap:8px;flex-wrap:wrap">' +
      '<button class="hk-nb" data-bdchay="">' + htkIc('flask-conical', 16) + 'Mô hình đang dùng</button>' +
      d.mo_hinh_meta.slice(0, 1).map(function (m) {
        return '<button class="hk-nb" data-bdchay="' + h(m) + '"' + (d.co_khoa_meta ? '' : ' disabled') + '>' + h(htkTenMoHinh(m)) + '</button>';
      }).join('') + '</div>' +
      '<div class="hk-nh" style="padding:8px 0 0">Mỗi lượt khoảng 5 tới 10 phút, tính vào lượt dùng mô hình của tiệm. ' + (d.co_khoa_meta ? 'Đã có khoá Meta Model API.' : 'Chưa có khoá Meta Model API: dán khoá bên dưới để chạy Muse Ember.') + '</div>' +
      '<div class="hk-o" style="margin-top:10px"><label>Khoá Meta Model API (tạo ở dev.meta.ai). Chỉ Giám đốc, quản trị lưu được. Gõ "xoá" để xoá khoá.</label>' +
      '<div style="display:flex;gap:8px"><input type="password" data-bdkhoa autocomplete="off" placeholder="' + (d.co_khoa_meta ? 'Đã lưu, dán khoá mới để thay' : 'Dán khoá vào đây') + '" style="flex:1">' +
      '<button class="hk-nb" data-bdluu style="flex:none">Lưu khoá</button></div></div></div>';
  }
  html += '<div class="sec">Các lượt đã chạy</div>';
  html += '<div class="hk-lcg">' + locGon([{ ten: 'Trạng thái', tap: HTK_BD.tt, html: '<div class="chips">' + [['', 'Tất cả'], ['Xong', 'Xong'], ['Đang chạy', 'Đang chạy'], ['Lỗi', 'Lỗi']].map(function (x) {
    return '<button class="chip' + (HTK_BD.tt === x[0] ? ' on' : '') + '" data-bdtt="' + h(x[0]) + '">' + x[1] + ' <b>' + (dem[x[0]] || 0) + '</b></button>';
  }).join('') + '</div>' }]) + '</div>';
  html += '<div class="card">' + (ds.length ? ds.map(function (x) {
    return '<div class="hk-g" data-bdlan="' + h(x.name) + '" role="button" tabindex="0" data-phim="1" style="cursor:pointer"><div class="g"><b>' + h(htkTenMoHinh(x.mo_hinh)) + '</b><span>' + h(htkNgayGio(x.creation)) +
      (x.loi ? ' · ' + h(x.loi) : '') + '</span></div>' + htkTtLan(x) + '</div>';
  }).join('') : '<div class="hk-tb">Chưa có lượt chạy nào' + (HTK_BD.tt ? ' ở trạng thái này' : '') + '. Bấm Mô hình đang dùng để chạy lượt đầu.</div>') + '</div>';
  el.innerHTML = html;
  function lai() { htkNapBd(el, conNay); }
  el.querySelectorAll('[data-bdtt]').forEach(function (b) { b.onclick = function () { HTK_BD.tt = b.dataset.bdtt; htkVeBd(el, d, conNay); }; });
  el.querySelectorAll('[data-bdchay]').forEach(function (b) {
    b.onclick = async function () {
      if (b.disabled) return; b.disabled = true;
      try { await api('vagabond.tro_ly_bo_de.chay', { mo_hinh: b.dataset.bdchay }); toast('Đã xếp lượt chấm. Khoảng 5 tới 10 phút, mở lại màn này để xem điểm.', 6000); lai(); }
      catch (e) { b.disabled = false; toast(htkLoi(e), 6000); }
    };
  });
  var lk = el.querySelector('[data-bdluu]');
  if (lk) lk.onclick = async function () {
    var o = el.querySelector('[data-bdkhoa]'); lk.disabled = true;
    try { var r = await api('vagabond.tro_ly_bo_de.luu_khoa_meta', { khoa: o.value }); o.value = ''; toast(r.co_khoa ? 'Đã lưu khoá Meta Model API.' : 'Đã xoá khoá.'); lai(); }
    catch (e) { lk.disabled = false; toast(htkLoi(e), 6000); }
  };
  el.querySelectorAll('[data-bdlan]').forEach(function (r) { r.onclick = function () { htkXemLan(r.dataset.bdlan); }; });
}

async function htkXemLan(lan) {
  var s = htkSheet('Kết quả lượt chấm', '<div class="hk-tb">Đang tải...</div>');
  var w = s.box.querySelector('.hk-shb');
  var x;
  try { x = await api('vagabond.tro_ly_bo_de.ket_qua', { lan: lan }); }
  catch (e) { w.innerHTML = '<div class="hk-tb loi">Chưa tải được: ' + h(htkLoi(e)) + '</div>'; return; }
  var th = (x.ket_qua || {}).tong_hop || {}, cau = (x.ket_qua || {}).cau || [];
  var html = '<div style="padding:8px 16px 16px"><div class="hk-bdr"><span>' + h(htkTenMoHinh(x.mo_hinh)) + '</span><b>' + (x.dat || 0) + '/' + (x.tong || 0) + ' đạt</b></div>' +
    Object.keys(th).filter(function (k) { return k !== '_tong'; }).map(function (k) {
      var o = th[k];
      return '<div class="hk-bdr"><span>' + h(HTK_TEN_NHOM[k] || k) + '</span>' + htkTt(o.ti_le >= 90 ? 'xa' : o.ti_le >= 60 ? 'va' : 'do', o.dat + '/' + o.tong) + '</div>';
    }).join('');
  var truot = cau.filter(function (c) { return !c.dat; });
  html += '<div class="sec" style="margin-top:12px">Câu chưa đạt <i>· ' + truot.length + '</i></div>' + (truot.length ? truot.map(function (c) {
    return '<div class="hk-cm"><div class="k">' + h(HTK_TEN_NHOM[c.nhom] || c.nhom) + ' · Khách: ' + h(c.hoi) + '</div>' +
      (c.tra_loi ? '<div class="c">' + h(c.tra_loi) + '</div>' : '') +
      '<div class="k" style="color:var(--ui-loi,#c0392b)">' + h((c.loi || []).join('; ')) + '</div></div>';
  }).join('') : '<div class="hk-tb">Mọi câu đều đạt.</div>') + '</div>';
  w.innerHTML = html;
}

async function htkNapLai(el, ht, o) {
  try {
    var moc = htkMoc(el, ht), m = await api(HTK_M + 'mo', { ht: ht, xem: 0 });
    if (!el.isConnected || el.hkHt !== ht || (o.con && !o.con())) return;
    if (!htkMocCu(el, ht, moc)) el.hkM = htkGiuCu(el.hkM, m);
    htkVeDaiTin(el, ht, o);
    htkVeSoan(el, ht, o);
    htkXuongDay(o.cuon);
  } catch (e) { toast(htkLoi(e)); }
}

function htkCaoTa(ta) { ta.style.height = 'auto'; ta.style.height = Math.min(160, ta.scrollHeight + 2) + 'px'; }

/* v1411 (anh Việt chọn 02/01/2027): khách điền form quảng cáo mà chưa nhắn tin. Facebook không cho nhắn trước, chỉ cho số điện thoại, nên chỗ ô soạn là nút gọi và nút mở Zalo theo số. THUẦN. */
function htkGoiFormHtml(x, rong) {
  var so = String(x.sdt || '').replace(/[^\d+]/g, ''), cho = +x.cho_tra_loi || +x.hua_nhan_lai;
  return '<div class="nhac">' + (!so ? 'Form này chưa có số điện thoại Việt Nam. Xem các ô khách đã điền ở trên.' : cho ? 'Khách điền form quảng cáo, chưa nhắn tin. Gọi hoặc nhắn Zalo để tư vấn.' : 'Khách điền form quảng cáo, đã được liên hệ.') + '</div><div class="hk-goif">' +
    (so ? '<a class="btn" href="tel:' + h(so) + '" data-goi1 title="Gọi ' + h(so) + '">' + htkIc('phone', 18) + 'Gọi điện</a><a class="btn" href="https://zalo.me/' + h(so) + '" target="_blank" rel="noopener" data-nhanzl>' + htkIc('message-circle', 18) + 'Nhắn Zalo</a>' : '') +
    (cho ? '<button class="btn gh" data-dagoi>Đã liên hệ</button><button class="btn gh" data-goilai>Nhắc lại sau</button>' : '<span class="xong">' + htkTt('xa', 'Đã liên hệ') + '</span>') +
    (rong ? '' : '<button class="btn gh" data-ldon>Lên đơn</button>') + '</div>';
}
function htkGoiFormDau(x) { return [+x.cho_tra_loi || 0, +x.hua_nhan_lai || 0, x.sdt || ''].join('|'); }
/* Khung đang mở mà khách điền thêm form, hay người khác vừa bấm Đã liên hệ: hàng nút đổi theo, không phải đóng mở lại (Codex #1502). */
function htkGoiFormMoi(el, ht, o) {
  var x = (el.hkM || {}).ht || {};
  if (x.kenh === 'form_qc' && el.hkGoiVe !== htkGoiFormDau(x)) htkVeSoan(el, ht, o);
}
function htkVeGoiForm(el, ht, o, soan) {
  var x = el.hkM.ht;
  el.hkGoiVe = htkGoiFormDau(x);
  soan.innerHTML = htkQuaHtml(el.hkM, ht) + htkGoiFormHtml(x, htkRong());
  soan.querySelectorAll('[data-qua]').forEach(function (b) {
    b.onclick = function () { HTK_TAY = { ht: b.dataset.qua, moc: htkMocKhach(el.hkM) }; return htkDoiKenh(el, b.dataset.qua, o); };
  });
  var da = soan.querySelector('[data-dagoi]'), lai = soan.querySelector('[data-goilai]'), don = soan.querySelector('[data-ldon]');
  async function lam(nut, ham, goi, xong) {
    nut.disabled = true;
    try { await api(ham, goi); toast(xong); if (o.sauGui) o.sauGui(); await htkNapLai(el, ht, o); }
    catch (e) { toast(htkLoi(e), 5000); nut.disabled = false; }
  }
  if (da) da.onclick = function () { return lam(da, 'vagabond.form_quang_cao.da_goi', { ht: ht }, 'Đã ghi là đã liên hệ khách.'); };
  if (lai) lai.onclick = async function () {
    var gio = await htkChonGioHen();
    if (gio !== null) return lam(lai, HTK_M + 'hua_nhan_lai', { ht: ht, bat: 1, hen_luc: gio }, 'Đã đặt giờ nhắc.');
  };
  if (don) don.onclick = function () { return o.khach(1); };
}

function htkVeSoan(el, ht, o) {
  var m = el.hkM, x = m.ht;
  var soan = el.querySelector('.hk-soan');
  var cu = soan.querySelector('textarea');
  var giu = cu ? { v: cu.value, dt: cu.hkDuThao, gy: cu.hkGoiY } : null;
  var nhac = '';
  var mo = m.cua_so.mo && m.gui_bat;
  if (!m.gui_bat) nhac = '<div class="nhac">Kênh ' + h(HTK_TEN_KENH[x.kenh]) + ' chưa bật gửi trong hệ thống. Trả lời khách trên Pancake.</div>';
  else if (!m.cua_so.mo) nhac = '<div class="nhac do">Đã hết giờ nhắn: ' + h(HTK_TEN_KENH[x.kenh]) + ' chỉ cho nhắn trong ' + (HTK_GIO_NHAN[x.kenh] || '24 giờ') +
    ' kể từ tin cuối của khách. Gọi điện' + (x.sdt ? ' số ' + h(x.sdt) : '') + ' hoặc nhắn Zalo cho khách.</div>';
  else if (!m.cua_so.mien_phi && x.kenh === 'zalo') nhac = '<div class="nhac">Quá 48 giờ từ tin cuối của khách: tin Zalo từ giờ có tính phí.</div>';
  var dg = m.danh_gia || {}, rong = htkRong(), tat = mo ? '' : ' disabled';
  el.hkQuaVe = JSON.stringify(m.kenh_ds || []);
  if (x.kenh === 'form_qc') return htkVeGoiForm(el, ht, o, soan);
  vgbVeGiuO(soan, htkQuaHtml(m, ht) + nhac +
    /* v757 Mời đánh giá Google: chỉ hiện khi khách vừa khen; lúc khác bấm ở Việc khác. */
    (dg.goi_y && mo ? '<button class="chip goi hk-khen" data-v="dg">' + htkIc('star', 16) + 'Khách vừa khen: mời đánh giá Google</button>' : '') +
    /* v1060 (anh Việt duyệt 25/12/2026): một hàng nút. Kênh chưa bật gửi hay hết giờ nhắn thì nút gửi mờ, chỉ Lên đơn còn bấm
       được. Máy tính không có Lên đơn vì thẻ Tạo đơn nằm ngay bên phải. v1082: sáu nút, điện thoại dùng nhãn ngắn cho vừa một dòng. */
    '<div class="viec">' +
    '<button class="chip" data-v="mau" aria-label="Câu mẫu"' + tat + '>' + htkIc('book-open', 16) + (rong ? 'Câu mẫu' : 'Mẫu') + '</button>' +
    '<button class="chip" data-v="mon" aria-label="Gửi món"' + tat + '>' + htkIc('cake', 16) + (rong ? 'Gửi món' : 'Món') + '</button>' +
    /* v1082 (anh Việt 26/12/2026): khách hỏi còn bánh gì thì một nút gửi cả menu bánh đang có. */
    '<button class="chip" data-v="menu" aria-label="Gửi menu bánh đang có hôm nay"' + tat + '>' + htkIc('clipboard-list', 16) + (rong ? 'Gửi menu' : 'Menu') + '</button>' +
    (rong ? '' : '<button class="chip" data-v="don" aria-label="Lên đơn">' + htkIc('shopping-cart', 16) + 'Đơn</button>') +
    /* v761: Gửi form đặt bánh để khách tự điền (link riêng, khách gửi là đơn lên luôn). */
    '<button class="chip" data-v="form" aria-label="Gửi form đặt bánh cho khách tự điền"' + tat + '>' + htkIc('clipboard-list', 16) + (rong ? 'Gửi form' : 'Form') + '</button>' +
    '<button class="chip" data-v="qr" aria-label="Gửi QR"' + tat + '>' + htkIc('scan', 16) + (rong ? 'Gửi QR' : 'QR') + '</button></div>' +
    '<div class="hk-sua" style="display:none"><span>Đang sửa câu trợ lý soạn</span><button class="hk-nb d" data-bosua style="min-height:36px">Bỏ sửa</button></div>' +
    '<div class="hk-tepw"></div>' +
    /* v1093 (anh Việt 27/12/2026): gửi ảnh, video, tài liệu ngay ở ô soạn như Pancake. */
    '<div class="o"><button class="dk" data-dk="anh" title="Gửi ảnh" aria-label="Gửi ảnh"' + tat + '>' + (htkIc('image', 20) || 'Ảnh') + '</button>' +
    '<button class="dk" data-dk="tep" title="Gửi video, tài liệu" aria-label="Gửi video, tài liệu"' + tat + '>' + (htkIc('paperclip', 20) || 'Tệp') + '</button>' +
    '<textarea rows="1" data-htksoan="1" placeholder="' + (mo ? htkLaSo(x.kenh) ? 'Trả lời từ Trang Sonneto' : (rong ? 'Nhập tin, gõ / ra câu mẫu' : 'Nhập tin nhắn') : 'Không nhắn được lúc này') + '" aria-label="Nội dung tin nhắn"' + (mo ? '' : ' disabled') + '></textarea>' +
    '<button class="gui" aria-label="Gửi" data-gui' + (mo ? '' : ' disabled') + '>' + (htkIc('arrow-up', 20) || '↑') + '</button>' + (rong ? '<div class="hk-cnw"></div>' : '') + '</div>');
  soan.querySelectorAll('[data-qua]').forEach(function (b) {
    b.onmousedown = function (e) { if (e && e.preventDefault) e.preventDefault(); };
    b.onclick = function () { HTK_TAY = { ht: b.dataset.qua, moc: htkMocKhach(el.hkM) }; return htkDoiKenh(el, b.dataset.qua, o); };
  });
  var ta = soan.querySelector('textarea');
  if (giu) { if (ta.value !== giu.v) ta.value = giu.v; ta.hkDuThao = giu.dt; ta.hkGoiY = giu.gy || 0; if (giu.dt) soan.querySelector('.hk-sua').style.display = 'flex'; htkCaoTa(ta); }
  var cn = rong ? htkCauNhanh(soan.querySelector('.hk-cnw'), ta, m.cau_mau || []) : null;
  ta.oninput = function () { htkCaoTa(ta); if (cn) cn.ve(); };
  soan.querySelector('[data-bosua]').onclick = function () { ta.value = ''; ta.hkDuThao = null; ta.hkGoiY = 0; soan.querySelector('.hk-sua').style.display = 'none'; htkCaoTa(ta); };
  var nGui = soan.querySelector('[data-gui]');
  function guiHet() {
    var tep = htkTepCho(ht).length;
    /* Có tệp mà ô chữ trống thì chỉ gửi tệp. Có cả hai thì chữ đi trước, tệp theo sau. */
    if (ta.value.trim() || !tep) htkGui(el, ht, o, ta.value, ta.hkDuThao || null);
    if (tep) htkGuiTep(ht, o);
  }
  nGui.onclick = guiHet;
  soan.querySelectorAll('[data-dk]').forEach(function (b) { b.onclick = function () { htkChonTep(ht, b.dataset.dk === 'anh'); }; });
  /* Máy tính: dán ảnh vừa chụp màn hình, hay kéo tệp thả vào khung chat. */
  ta.onpaste = function (e) {
    var ds = Array.prototype.slice.call((e.clipboardData || {}).files || []);
    if (ds.length && mo) { e.preventDefault(); htkThemTep(ht, ds); }
  };
  el.ondragover = function (e) { if (e.dataTransfer && Array.prototype.indexOf.call(e.dataTransfer.types || [], 'Files') >= 0) e.preventDefault(); };
  el.ondrop = function (e) {
    var ds = Array.prototype.slice.call((e.dataTransfer || {}).files || []);
    if (!ds.length) return;
    e.preventDefault();
    if (mo) htkThemTep(ht, ds); else toast('Không nhắn được lúc này nên chưa gửi được tệp.', 4000);
  };
  htkVeTep(el, ht);
  /* v1059: bấm Gửi không lấy mất con trỏ của ô soạn, bàn phím điện thoại không sập xuống bật lên. */
  nGui.onmousedown = function (e) { if (e && e.preventDefault) e.preventDefault(); };
  ta.onkeydown = function (e) {
    if (cn && cn.phim(e)) return;
    if (e.key === 'Enter' && !e.shiftKey && htkRong()) { e.preventDefault(); guiHet(); }
  };
  soan.querySelectorAll('[data-v]').forEach(function (b) {
    b.onclick = function () {
      var v = b.dataset.v;
      if (v === 'mau') return htkCauMau(m, ta);
      if (v === 'mon') return htkGuiMon(el, ht, o, mo);
      if (v === 'menu') return htkGuiMenu(el, ht, o, mo);
      if (v === 'don') return o.khach(1);
      if (v === 'qr') return htkGuiQrNhanh(el, ht, o);
      if (v === 'form') return htkGuiForm(el, ht, o, mo);
      if (v === 'dg') return htkMoiDanhGia(el, ht, o);
    };
  });
}
/* ---- v1093 Gửi ảnh, video, tài liệu. Tệp chọn xong nằm chờ ngay trên ô soạn cho Sales nhìn lại, bấm Gửi mới đi.
   Mỗi tệp một khoá gửi riêng: mất mạng rồi bấm lại thì khách không nhận hai lần. */
var HTK_TEP = {}, HTK_TEP_TOI_DA = 10, HTK_TEP_MB = 24;
function htkTepCho(ht) { return HTK_TEP[ht] || (HTK_TEP[ht] = []); }
/* THUẦN: loại tệp theo tên và kiểu trình duyệt báo. Máy chủ xét lại theo ruột tệp. */
function htkLoaiTep(ten, kieu) {
  var d = (String(ten || '').split('.').pop() || '').toLowerCase();
  if (/^image\//.test(kieu || '') || /^(jpe?g|png|webp|gif|heic|heif)$/.test(d)) return 'anh';
  if (/^video\//.test(kieu || '') || /^(mp4|mov|m4v)$/.test(d)) return 'video';
  return /^(pdf|docx?|xlsx?|pptx?)$/.test(d) ? 'tai_lieu' : '';
}
function htkCoMb(b) { return b < 1048576 ? Math.max(1, Math.round(b / 1024)) + ' KB' : (b / 1048576).toFixed(1).replace('.', ',') + ' MB'; }
function htkChonTep(ht, anh) {
  var inp = document.createElement('input');
  inp.type = 'file'; inp.multiple = true;
  inp.accept = anh ? 'image/*' : 'video/mp4,video/quicktime,.pdf,.doc,.docx,.xls,.xlsx,.ppt,.pptx';
  inp.style.display = 'none';
  inp.onchange = function () { var ds = Array.prototype.slice.call(inp.files || []); inp.remove(); htkThemTep(ht, ds); };
  document.body.appendChild(inp); inp.click();
}
async function htkThemTep(ht, ds) {
  for (var i = 0; i < ds.length; i++) {
    var f = ds[i], loai = htkLoaiTep(f.name, f.type), x;
    if (!loai) { toast('Chỉ gửi được ảnh, video MP4 hoặc MOV, và tài liệu PDF, Word, Excel, PowerPoint.', 5000); continue; }
    if (htkTepCho(ht).length >= HTK_TEP_TOI_DA) { toast('Mỗi lượt gửi tối đa ' + HTK_TEP_TOI_DA + ' tệp.', 4000); return; }
    if (loai !== 'anh' && f.size > HTK_TEP_MB * 1048576) { toast('Tệp ' + f.name + ' nặng ' + htkCoMb(f.size) + ', tối đa ' + HTK_TEP_MB + ' MB. ' + (loai === 'video' ? 'Cắt ngắn video rồi gửi lại.' : 'Giảm dung lượng rồi gửi lại.'), 6000); continue; }
    x = { khoa: htkKhoa(), b: f, ten: f.name || 'anh.jpg', loai: loai, url: '', tt: loai === 'anh' ? 'nen' : '', loi: '' };
    htkTepCho(ht).push(x);
    htkTepVe(ht);
    if (loai !== 'anh') continue;
    try { x.b = await hsNenAnh(f, 1600, 900); x.ten = x.ten.replace(/\.[^.]*$/, '') + '.jpg'; x.url = URL.createObjectURL(x.b); x.tt = ''; }
    catch (e) { htkBoTep(ht, x); toast(htkLoi(e), 5000); }
    htkTepVe(ht);
  }
}
function htkBoTep(ht, x) {
  HTK_TEP[ht] = htkTepCho(ht).filter(function (y) { return y !== x; });
  if (x.url) URL.revokeObjectURL(x.url);
}
function htkTepVe(ht) { var m = htkDangMo(ht); if (m) htkVeTep(m.el, m.ht); }
function htkVeTep(el, ht) {
  var w = el.querySelector('.hk-tepw');
  if (!w) return;
  var ds = htkTepCho(ht);
  w.innerHTML = ds.map(function (x, i) {
    return '<div class="hk-tepc' + (x.loi ? ' loi' : '') + '">' + (x.url ? '<img src="' + h(x.url) + '" alt="">' : '<span class="bt">' + htkIc(x.loai === 'anh' ? 'image' : x.loai === 'video' ? 'play' : 'file-text', 20) + '</span>') +
      '<span class="c"><b>' + h(x.loai === 'anh' ? 'Ảnh' : x.ten) + '</b><i>' + h(x.loi || (x.tt === 'nen' ? 'Đang nén ảnh...' : x.tt === 'gui' ? 'Đang gửi...' : htkCoMb(x.b.size))) + '</i></span>' +
      (x.tt === 'gui' ? '' : '<button data-botep="' + i + '" aria-label="Bỏ tệp này">' + (htkIc('x', 18) || '✕') + '</button>') + '</div>';
  }).join('');
  w.querySelectorAll('[data-botep]').forEach(function (b) { b.onclick = function () { htkBoTep(ht, ds[+b.dataset.botep]); htkTepVe(ht); }; });
}
/* Xếp sau tin chữ đang đi (HTK_CHO_NOI) để khách nhận đúng thứ tự. Tệp lỗi ở lại hàng chờ, bấm Gửi lần nữa là thử lại. */
function htkGuiTep(ht, o) {
  var ds = htkTepCho(ht).filter(function (x) { return x.tt !== 'gui'; });
  if (ds.some(function (x) { return x.tt === 'nen'; })) { toast('Đang nén ảnh, chờ vài giây rồi bấm Gửi.'); return Promise.resolve(); }
  ds.forEach(function (x) { x.tt = 'gui'; x.loi = ''; });
  htkTepVe(ht);
  var noi = (HTK_CHO_NOI[ht] || Promise.resolve()).then(async function () {
    for (var i = 0; i < ds.length; i++) await htkGuiMotTep(ht, ds[i]);
    var m = htkDangMo(ht);
    if (m) htkTaiNgam(m, m.ht);
    if (o.sauGui) o.sauGui();
  });
  HTK_CHO_NOI[ht] = noi;
  return noi;
}
async function htkGuiMotTep(ht, x) {
  var j = {}, r;
  try {
    var fd = new FormData();
    fd.append('ht', ht); fd.append('khoa_gui', x.khoa); fd.append('tep', x.b, x.ten);
    var hd = {}, t = csrfTok(); if (t) hd['X-Frappe-CSRF-Token'] = t;
    r = await fetch('/api/method/vagabond.tep_khach.gui', { method: 'POST', credentials: 'same-origin', headers: hd, body: fd });
    try { j = await r.json(); } catch (e) { }
    if (r.status === 413) throw new Error('Tệp nặng quá mức máy chủ nhận.');
    if (!r.ok || !j.message) throw new Error(j._server_messages ? vgbLoiTaiAnh(j) : 'Máy chủ chưa nhận tệp. Bấm Gửi để thử lại.');
  } catch (e) {
    x.tt = ''; x.loi = htkLoi(e);
    toast('Tệp chưa gửi được: ' + x.loi, 6000);
    htkTepVe(ht);
    return;
  }
  htkBoTep(ht, x);
  HTK_XONG[ht] = (HTK_XONG[ht] || 0) + 1;
  var m = htkDangMo(ht), k = j.message;
  if (!m) return;
  if (!m.el.hkM.tin.some(function (y) { return y.name === k.tin; })) {
    m.el.hkM.tin.push({ name: k.tin, hoi_thoai: ht, chieu: 'Ra', loai: k.loai, tep: k.tep, noi_dung: '', luc: htkBayGio(), nguon: 'Sales', trang_thai: 'Đã gửi' });
  }
  htkChoVe(ht, 1);
  htkVeTep(m.el, m.ht);
}
/* THUẦN: tên đọc được của tệp trong đường dẫn, bỏ đuôi ngẫu nhiên hệ thống thêm vào. */
function htkTenTep(u) {
  var s = String(u || '').split(/[?#]/)[0].split('/').pop() || '';
  try { s = decodeURIComponent(s); } catch (e) { }
  return s.replace(/_[0-9a-f]{16}(?=\.[a-z0-9]+$)/, '').slice(0, 80);
}
/* Anh Việt 27/12/2026: ảnh trong khung chat bấm vào thì phóng to (rndXemAnh, dùng chung cả app). */
var HTK_ANH_TO = ' data-anhto role="button" tabindex="0" data-phim="1" title="Bấm để phóng to"';
/* Ruột bong bóng của tin có tệp: ảnh, video xem ngay, tài liệu bấm mở. Rỗng: tin không có tệp xem được. */
function htkTepHtml(t) {
  var u = t.tep || '', chu = /^\[(Ảnh|Tệp đính kèm)\]$/.test(t.noi_dung || '') ? '' : t.noi_dung;
  if (u === 'het-han') return '<span class="hk-hh">' + (t.loai === 'Ảnh' ? 'Ảnh' : 'Tệp') + ' đã gửi quá 30 ngày nên app đã xoá. Khách vẫn xem được trong khung chat của khách.</span>';
  if (!/^https?:\/\//.test(u)) return '';
  if (t.loai === 'Ảnh') return '<img src="' + h(u) + '" alt="' + (t.chieu === 'Ra' ? 'Ảnh đã gửi khách' : 'Ảnh khách gửi') + '"' + HTK_ANH_TO + ' loading="lazy" referrerpolicy="no-referrer">' + (chu ? htkChuLink(chu) : '');
  if (t.loai !== 'Tệp') return '';
  if (/\.(mp4|mov|m4v)$/i.test(u.split(/[?#]/)[0])) return '<video src="' + h(u) + '" controls preload="metadata" playsinline></video>' + (chu ? htkChuLink(chu) : '');
  return (chu ? htkChuLink(chu) + '<br>' : '') + '<a class="hk-tl2" href="' + h(u) + '" target="_blank" rel="noopener noreferrer">' + htkIc('paperclip', 16) + '<span>' + h(t.chieu === 'Ra' && htkTenTep(u) || 'Mở tệp') + '</span></a>';
}
/* v1060 (anh Việt duyệt 25/12/2026): trên máy tính gõ / ở đầu ô soạn là ra câu mẫu, gõ tiếp để lọc, mũi tên để chọn,
   Enter để chèn. Đang mở thì Enter KHÔNG gửi: chữ sau dấu / là chữ tìm, không phải tin cho khách. Esc thì gõ như thường. */
function htkCauNhanh(w, ta, cau) {
  var ds = null, i = 0, tatO = false;
  function dong() { ds = null; w.innerHTML = ''; }
  function chon(k) {
    if (!ds || !ds[k]) return;
    ta.value = ds[k].chu; dong(); htkCaoTa(ta); ta.focus();
  }
  function hien() {
    w.innerHTML = '<div class="hk-cn" role="listbox" aria-label="Câu mẫu">' + (ds.length ? ds.map(function (c, k) {
      return '<button type="button" class="cn' + (k === i ? ' on' : '') + '" role="option" tabindex="-1" aria-selected="' + (k === i) + '" data-cn="' + k + '"><b>' + h(c.ten) + '</b><span>' + h(c.chu) + '</span></button>';
    }).join('') : '<div class="k">' + (cau.length ? 'Không có câu mẫu nào khớp. Bấm Esc để gõ tin thường.' :
      'Chưa có câu mẫu. Quản lý Sales thêm ở Cài đặt trợ lý, mục Sổ tay Sales.') + '</div>') + '</div>';
    w.querySelectorAll('[data-cn]').forEach(function (b) {
      b.onmousedown = function (e) { if (e && e.preventDefault) e.preventDefault(); };
      b.onclick = function () { chon(+b.dataset.cn); };
    });
    var on = w.querySelector('.cn.on'); if (on && on.scrollIntoView) on.scrollIntoView({ block: 'nearest' });
  }
  function ve() {
    var q = /^\/([^\n]*)$/.exec(ta.value);
    if (!q) { tatO = false; if (ds) dong(); return; }
    if (tatO) return;
    ds = cau.filter(function (c) { return vgbKhop([c.ten, c.chu], q[1]); });
    i = 0; hien();
  }
  function phim(e) {
    if (!ds) return false;
    if (e.key === 'Escape') { tatO = true; dong(); }
    else if (e.key === 'ArrowDown' || e.key === 'ArrowUp') { if (ds.length) { i = (i + (e.key === 'ArrowDown' ? 1 : ds.length - 1)) % ds.length; hien(); } }
    else if ((e.key === 'Enter' && !e.shiftKey) || e.key === 'Tab') chon(i);
    else return false;
    if (e.preventDefault) e.preventDefault();
    return true;
  }
  ve();
  return { ve: ve, phim: phim };
}

/* v777 chip loại chat trên đầu hội thoại. THUẦN (trả HTML). */
function htkNutLoai(g) {
  g = g || {};
  /* v1059 (anh Việt 25/12/2026 "hình như nó bị thiếu những thẻ phân loại"): trước đây tắt Gợi ý cho Sales là nút
     này mất luôn. Sales tự xếp loại được mà không cần trợ lý, nên nút luôn hiện. */
  if (!(g.loai_ds || []).length && !g.loai) return '';
  return '<button class="hk-tt ' + (g.loai ? (g.mau || 'xm') : 'vi') + '" data-loai title="Đổi loại chat"><span>' + h(g.loai || 'Xếp loại') + '</span> ' + htkIc('chevron-down', 14) + '</button>';
}
/* v777 bong bóng Gợi ý cho Sales. THUẦN (trả HTML): tóm tắt hai dòng và tối đa ba nút việc. */
function htkGoiYHtml(g) {
  g = g || {};
  if (!g.bat || (!g.tom_tat && !(g.viec || []).length && !+g.dang_doc && !g.ly_do)) return '';
  /* v810: khách đã nhắn mới hơn tin gợi ý đã đọc: không hiện tóm tắt, việc của lượt cũ; quá 3 phút thì nói lý do. */
  if (!g.tom_tat && !(g.viec || []).length) {
    return '<div class="hk-gys" role="note" aria-label="Gợi ý cho Sales, chỉ Sales thấy"><div class="h">' + htkIc('sparkles', 16) + 'Gợi ý cho Sales <i>· chỉ Sales thấy</i></div>' +
      '<div class="tt">' + h(g.ly_do || 'Trợ lý đang đọc tin mới, chờ gợi ý mới.') + '</div></div>';
  }
  var phu = (g.viec || []).filter(function (v) { return v.phu; }).map(function (v) { return v.phu; })[0] || '';
  return '<div class="hk-gys" role="note" aria-label="Gợi ý cho Sales, chỉ Sales thấy"><div class="h">' + htkIc('sparkles', 16) + 'Gợi ý cho Sales <i>· chỉ Sales thấy' +
    (g.tay && g.loai_ai && g.loai_ai !== g.loai ? ' · trợ lý đoán: ' + h(g.loai_ai) : '') + (+g.dang_doc ? ' · đang đọc tin mới, chờ gợi ý mới' : '') + '</i></div>' +
    (g.tom_tat ? '<div class="tt">' + h(g.tom_tat) + '</div>' : '') +
    ((g.viec || []).length ? '<div class="nu">' + g.viec.map(function (v, i) {
      /* BL-07 (kiểm thử Sales 11/12): khách vừa nhắn thêm, trợ lý đang đọc lại: việc theo tin cũ tạm khoá tới khi có gợi ý mới. */
      return '<button class="hk-nb" data-gyv="' + i + '"' + (+g.dang_doc && !v.don && !v.may ? ' disabled aria-disabled="true"' : '') + '>' + htkIc(HTK_IC_VIEC[v.ma] || 'arrow-right', 16) + '<span>' + h(v.chu || '') + '</span></button>';
    }).join('') + '</div>' : '') + (phu ? '<div class="ph">' + h(phu) + '</div>' : '') + '</div>';
}
var HTK_IC_VIEC = { lap_lai: 'repeat', mo_tao_don: 'shopping-cart', gui_mon: 'cake', hoi_thieu: 'message-circle', cau_mau: 'book-open', gui_form: 'clipboard-list', gui_qr: 'scan', co_san: 'cake', huy_don: 'x', hoan_don: 'repeat' };
/* v777: bấm một việc gợi ý chỉ MỞ đúng màn hay chèn câu vào ô soạn; Sales vẫn tự bấm Gửi.
   Danh sách việc cố định (máy chủ lọc, goi_y_sales_thuan.VIEC): không chạy gì ngoài danh sách này. */
function htkLamViec(el, ht, o, v) {
  var m = el.hkM || {}, mo = !!(m.cua_so && m.cua_so.mo && m.gui_bat);
  var ta = el.querySelector('.hk-soan textarea');
  if (v.ma === 'mo_tao_don') return o.khach(1);
  /* v1149: việc máy tự thấy theo tin khách, không phụ thuộc trợ lý đang đọc. */
  if (v.ma === 'huy_don') return htkHuyDon(v.don);
  if (v.ma === 'hoan_don') return dhMo(v.don, function () { htkHienTinVuaGui(ht); });
  if (v.ma === 'lap_lai') return htkLapLai(el, ht, o);
  if (v.ma === 'gui_mon') return htkGuiMon(el, ht, o, mo, v.tim || '');
  /* v1227: khách hỏi bánh có sẵn, máy tra Kiểm bánh rồi tick sẵn; Sales xem lại, bấm Gửi. */
  if (v.ma === 'co_san') return htkGuiMon(el, ht, o, mo, '', (v.mon || []).length ? HTK_CO_SAN : '', v.mon);
  /* v1131: đánh dấu ô soạn có câu từ Gợi ý; gửi đi thì máy chủ ghi câu gốc để học chỗ Sales sửa. */
  if (v.ma === 'hoi_thieu') { if (ta) { htkChen(ta, v.cau || ''); if (!ta.disabled) ta.hkGoiY = 1; } return; }
  if (v.ma === 'cau_mau') {
    var c = (m.cau_mau || []).filter(function (x) { return x.ten === v.ten; })[0];
    if (!c) { toast('Câu mẫu này không còn trong Sổ tay Sales.'); return; }
    if (ta) htkChen(ta, c.chu);
    return;
  }
  if (v.ma === 'gui_form') return htkGuiForm(el, ht, o, mo);
  if (v.ma === 'gui_qr') return htkGuiQrNhanh(el, ht, o);
}
/* v777 #716: khách nói "lấy như lần trước". Sales bấm mới lấy món, người nhận, địa chỉ của đơn trước; thẻ Tạo đơn
   chỉ điền ô còn trống, viền xanh để Sales kiểm. Máy không tự dùng lại đơn cũ. */
var HTK_LAP_LAI = {};
async function htkLapLai(el, ht, o) {
  try {
    var r = await api('vagabond.hop_thu_goi_y.don_truoc', { ht: ht });
    if (!el.isConnected || el.hkHt !== ht || (o.con && !o.con())) return;
    HTK_LAP_LAI[ht] = r.dien || {};
    toast('Đã lấy đơn ' + (r.ma_don || 'trước') + ': kiểm từng ô viền xanh rồi bấm Tạo đơn.');
    o.khach(1);
  } catch (e) { toast(htkLoi(e), 5000); }
}
/* v777: Sales đổi loại chat. Chọn tay thì trợ lý không đổi lại; "Để trợ lý tự xếp" trả về cho trợ lý. */
function htkDoiLoai(el, ht, o) {
  var g = (el.hkM || {}).goi_y || {};
  var ds = (g.loai_ds || []).map(function (x) { return { label: x.ma, phu: x.giai_thich, value: x.ma }; });
  if (!+g.bat) { if (g.loai) ds.push({ label: 'Bỏ xếp loại', phu: 'Hội thoại trở về chưa xếp loại.', value: '' }); }
  else ds.push({ label: 'Để trợ lý tự xếp', phu: 'Trợ lý xếp theo tin mới nhất của khách' + (g.loai_ai ? ' (đang đoán: ' + g.loai_ai + ')' : '') + '.', value: '' });
  sheet('Loại chat', ds, g.tay ? g.loai : '', async function (it) {
    try {
      await api('vagabond.hop_thu_goi_y.doi_loai', { ht: ht, loai: it.value });
      if (!el.isConnected || el.hkHt !== ht || (o.con && !o.con())) return;
      toast(it.value ? 'Đã đổi loại chat: ' + it.value + '.' : +g.bat ? 'Trợ lý sẽ tự xếp loại chat.' : 'Đã bỏ xếp loại.');
      await htkNapLai(el, ht, o);
      if (o.tinMoi) { try { o.tinMoi(); } catch (e) { } }
    } catch (e) { toast(htkLoi(e), 5000); }
  });
}

/* v1082: đổi cách gọi ở thẻ Tạo đơn thì khung chat đang mở (menu Việc khác) biết theo. */
function htkNhoXung(ht, r) {
  var m = HTK_MO && HTK_MO.ht === ht && HTK_MO.el && HTK_MO.el.hkM;
  if (m) { m.xung = r.xung; m.xung_chon = r.xung_chon; }
}
/* v757 Gọi khách (Việc khác): chọn Anh, Chị, hoặc để máy đoán. Tin tự động và trợ lý dùng cách gọi này. */
function htkChonXung(el, ht, o) {
  var m = el.hkM || {};
  var ds = [
    { label: 'Anh', phu: 'Mọi tin gửi khách gọi là anh.', value: 'Anh' },
    { label: 'Chị', phu: 'Mọi tin gửi khách gọi là chị.', value: 'Chị' },
    { label: 'Để máy đoán', phu: 'Theo hồ sơ khách, cách Sales đang gọi, cách khách tự xưng; chưa rõ thì gọi Quý khách.', value: '' }
  ];
  sheet('Gọi khách là', ds, m.xung_chon || '', async function (it) {
    try {
      var r = await api('vagabond.tin_tu_dong.luu_xung_ho', { ht: ht, xung: it.value });
      if (!el.isConnected || el.hkHt !== ht || (o.con && !o.con())) return;
      el.hkM.xung = r.xung; el.hkM.xung_chon = r.xung_chon;
      if (HTK_S2 && !HTK_S2.dong && HTK_S2.ht === ht && HTK_S2.nhanGoi) HTK_S2.nhanGoi(r.goi);
      toast('Từ giờ gọi khách là ' + r.xung + '.');
    } catch (e) { toast(htkLoi(e), 5000); }
  });
}

/* v761 Gửi form đặt bánh: khách nhận link riêng mở trang đặt bánh đã điền sẵn bánh trong thẻ Tạo đơn,
   tên, số và sổ địa chỉ. v1146 (anh Việt 28/12): khách không đổi bánh Sales chọn, phần còn lại như đặt trên web; đơn vào thẻ Tạo đơn
   ở trạng thái Tạm, Sales bấm Xác nhận đơn thì khách mới được mời thanh toán. */
async function htkGuiForm(el, ht, o, mo) {
  if (!mo) { toast('Không nhắn được lúc này nên chưa gửi được form.', 4000); return; }
  var ok = await confirmSheet('Gửi form đặt bánh', 'Khách nhận link riêng mở trang đặt bánh, có sẵn bánh trong thẻ Tạo đơn, tên, số điện thoại và sổ địa chỉ của khách. ' +
    'Khách không đổi được bánh, chỉ điền địa chỉ, ngày giờ, lời chúc, dĩa nĩa rồi bấm Gửi đơn.\n' +
    'Đơn vào hội thoại ở trạng thái Tạm. Sales bấm Xác nhận đơn thì khách mới được mời thanh toán.\nGửi form mới thì link cũ hết dùng.', 'Gửi form');
  if (!ok) return;
  var khoa = htkKhoa();
  try {
    var r = await api('vagabond.form_khach.tao_form', { ht: ht, khoa_gui: khoa });
    var m = /(\d{4})-(\d{2})-(\d{2})[ T](\d{2}):(\d{2})/.exec((r && r.het_han) || '');
    toast(m ? 'Đã gửi form. Link dùng được tới ' + m[4] + ':' + m[5] + ' ngày ' + m[3] + '/' + m[2] + '.' : 'Đã gửi form cho khách.', 5000);
    if (el.isConnected && el.hkHt === ht && !(o.con && !o.con())) await htkNapLai(el, ht, o);
  } catch (e) { toast(htkLoi(e), 6000); }
}

/* v757 Mời đánh giá Google: tin riêng, Sales bấm khi khách đã vui lòng (anh Việt 09/12: không gắn vào
   tin Đã giao xong). Máy chủ khoá khi có khiếu nại, hoàn tiền, giao lỗi trong 7 ngày hoặc đã mời trong 90 ngày. */
function htkMoiDanhGia(el, ht, o) {
  var dg = (el.hkM || {}).danh_gia || {};
  if (!dg.duoc) { toast(dg.ly_do || 'Chưa mời đánh giá được lúc này.', 6000); return; }
  var khoa = htkKhoa();
  sheet('Mời đánh giá Google: chọn cửa hàng', (dg.cua_hang || []).map(function (x) {
    return { label: x.ten, phu: 'Gửi lời mời kèm link đánh giá Google của cửa hàng này.', value: x.ma };
  }), dg.mac_dinh || '', async function (it) {
    try {
      await api('vagabond.tin_tu_dong.moi_danh_gia', { ht: ht, cua_hang: it.value, khoa_gui: khoa });
      toast('Đã gửi lời mời đánh giá.');
      if (el.isConnected && el.hkHt === ht && !(o.con && !o.con())) await htkNapLai(el, ht, o);
    } catch (e) { toast(htkLoi(e), 6000); }
  });
}

function htkChen(ta, chu) {
  if (ta.disabled) { toast('Không nhắn được lúc này.'); return; }
  ta.value = ta.value ? ta.value.replace(/\s+$/, '') + '\n' + chu : chu;
  htkCaoTa(ta); ta.focus();
}

function htkCauMau(m, ta) {
  if (!m.cau_mau || !m.cau_mau.length) {
    toast('Chưa có câu mẫu. Quản lý Sales thêm ở Cài đặt trợ lý, mục Sổ tay Sales: mỗi câu mở đầu bằng dòng "## Tên câu".', 5000);
    return;
  }
  sheet('Câu mẫu', m.cau_mau.map(function (c, i) {
    return { label: c.ten, phu: c.chu.length > 90 ? c.chu.slice(0, 90) + '...' : c.chu, value: i, tim: c.chu };
  }), null, function (it) { htkChen(ta, m.cau_mau[it.value].chu); }, true);
}

/* v764 Gửi món dạng thẻ (anh Việt duyệt 09/12/2026, chọn hai nút): Sales tick một hoặc nhiều món,
   xem trước đúng thẻ khách nhận, sửa câu gửi kèm rồi gửi. Mỗi thẻ: ảnh, tên, giá, hai dòng mô tả trên web,
   nút "Xem và đặt trên web" và "Đặt qua tin nhắn". Máy chủ dựng khuôn tin riêng cho từng kênh. */
var HTK_NUT_WEB = 'Xem và đặt trên web', HTK_NUT_DAT = 'Đặt qua tin nhắn';

function htkTheMon(x) {
  return '<div class="hk-the">' + (x.anh ? '<img src="' + h(x.anh) + '" alt="Ảnh món"' + HTK_ANH_TO + ' loading="lazy" referrerpolicy="no-referrer">' : '<div class="kh" aria-hidden="true"></div>') +
    '<div class="n"><b>' + h(x.ten) + ' · ' + money(x.gia) + ' đ</b>' + (x.mo_ta ? '<span>' + h(x.mo_ta) + '</span>' : '') + '</div>' +
    '<div class="nut">' + HTK_NUT_WEB + '</div><div class="nut">' + HTK_NUT_DAT + '</div></div>';
}

var HTK_CO_SAN = '__co_san__';
function htkGuiMon(el, ht, o, mo, timSan, nhomSan, chonSan) {
  if (!mo) { toast('Không nhắn được lúc này nên chưa gửi được món.', 4000); return; }
  var st = el.hkGm && el.hkGm.ht === ht ? el.hkGm : (el.hkGm = { ht: ht, chon: [], khoa: null, chu: null, nhom: '' });
  /* v1227: mở kèm danh sách chọn sẵn (kể cả rỗng vì đã hết bánh) thì bỏ hẳn lượt chọn cũ; không truyền thì giữ. */
  if (chonSan) { st.chon = []; st.khoa = null; st.chu = null; st.nhom = nhomSan || ''; }
  else if (nhomSan) st.nhom = nhomSan;
  var s = htkSheet('Gửi món cho khách', '<div style="padding:10px 14px 4px"><input class="nt" placeholder="Tìm món theo tên" aria-label="Tìm món" style="height:46px;padding:0 12px;width:100%;box-sizing:border-box"></div>' +
    '<div class="hk-gmc" role="group" aria-label="Nhóm món"></div><div class="hk-gm" role="listbox" aria-multiselectable="true"></div>' +
    '<div class="hk-gmd"><span class="so"></span><button class="btn" data-xem>Xem trước</button></div>');
  var inp = s.box.querySelector('input'), chip = s.box.querySelector('.hk-gmc'), lst = s.box.querySelector('.hk-gm');
  var so = s.box.querySelector('.so'), nutXem = s.box.querySelector('[data-xem]');
  var ds = [], luot = 0, hen = null, tran = 10;
  function daChon(ma) { return st.chon.some(function (x) { return x.ma === ma; }); }
  function veDem() {
    var n = st.chon.length;
    so.innerHTML = n ? 'Đã chọn <b>' + n + ' món</b>, tối đa ' + tran : 'Bấm vào món để chọn, chọn được nhiều món';
    nutXem.disabled = !n;
    nutXem.textContent = n ? 'Xem trước ' + n + ' món' : 'Xem trước';
  }
  function veDs() {
    lst.innerHTML = ds.map(function (x, i) {
      var on = daChon(x.ma);
      return '<div class="shi' + (on ? ' on' : '') + '" role="option" aria-selected="' + on + '" tabindex="0" data-phim="1" data-i="' + i + '">' + anhMon(x.anh) +
        '<span class="t"><b>' + h(x.ten) + '</b><div class="g">' + money(x.gia) + ' đ' + (+x.con ? ' · hôm nay còn ' + x.con : +x.het ? ' · hôm nay hết' : '') + '</div>' +
        (x.mo_ta ? '<div class="m">' + h(x.mo_ta.length > 90 ? x.mo_ta.slice(0, 90) + '...' : x.mo_ta) + '</div>' : '<div class="m vang">Chưa có mô tả: thẻ chỉ có tên và giá</div>') +
        '</span><span class="o" aria-hidden="true"><i>' + (on ? '✓' : '') + '</i></span></div>';
    }).join('') || '<div class="hk-tb">Không thấy món nào. Gõ tên khác hoặc chọn Tất cả.</div>';
    veDem();
  }
  function veChip(r) {
    chip.innerHTML = (+r.co_san || st.nhom === HTK_CO_SAN ? '<button class="chip' + (st.nhom === HTK_CO_SAN ? ' on' : '') + '" data-nh="' + HTK_CO_SAN + '">Đang có ' + (+r.co_san || 0) + '</button>' : '') +
      '<button class="chip' + (st.nhom ? '' : ' on') + '" data-nh="">Tất cả ' + (r.tong || 0) + '</button>' +
      (r.nhom || []).map(function (n) { return '<button class="chip' + (st.nhom === n.ma ? ' on' : '') + '" data-nh="' + h(n.ma) + '">' + h(n.ten) + ' ' + n.so + '</button>'; }).join('');
  }
  async function nap() {
    var n = ++luot;
    lst.innerHTML = '<div class="hk-tb">Đang tải món...</div>';
    try {
      var r = await api(HTK_D + 'mon_de_gui', { tim: inp.value.trim(), nhom: st.nhom });
      if (n !== luot) return;
      ds = (r && r.ds) || []; tran = (r && r.tran) || 10;
      /* v1227: tick sẵn một lần theo số vừa đọc; bánh vừa hết thì tự rơi ra. */
      if (chonSan) st.chon = ds.filter(function (x) { return chonSan.indexOf(x.ma) >= 0; }).slice(0, tran);
      chonSan = null;
      veChip(r || {}); veDs();
    } catch (e) {
      if (n !== luot) return;
      lst.innerHTML = '<div class="hk-tb loi">Chưa tải được món: ' + h(htkLoi(e)) + '</div>';
    }
  }
  inp.oninput = function () { clearTimeout(hen); hen = setTimeout(nap, 300); };
  chip.onclick = function (e) { var b = e.target.closest('[data-nh]'); if (!b) return; st.nhom = b.dataset.nh; nap(); };
  function bam(r) {
    var x = ds[+r.dataset.i]; if (!x) return;
    if (daChon(x.ma)) st.chon = st.chon.filter(function (y) { return y.ma !== x.ma; });
    else if (st.chon.length >= tran) { toast('Mỗi lần gửi tối đa ' + tran + ' món.'); return; }
    else st.chon.push(x);
    st.khoa = null;
    veDs();
  }
  lst.onclick = function (e) { var r = e.target.closest('.shi'); if (r) bam(r); };
  lst.onkeydown = function (e) { var r = e.target.closest('.shi'); if (r && (e.key === 'Enter' || e.key === ' ')) { e.preventDefault(); bam(r); } };
  nutXem.onclick = function () { if (!st.chon.length) return; s.dong(); htkXemTruocMon(el, ht, o, mo); };
  /* v777: mở từ Gợi ý cho Sales thì tìm sẵn đúng món khách hỏi. */
  if (timSan) inp.value = timSan;
  veDem();
  nap();
  if (htkRong()) setTimeout(function () { inp.focus(); }, 60);
}

/* v1082 Gửi menu (anh Việt 26/12/2026: "phải có nút gửi được luôn cái menu bánh đang có lấy thông tin từ màn kiểm bánh"):
   máy chủ soạn một tin gồm tên, cỡ, giá bánh còn bán hôm nay và link xem ảnh; Sales xem, sửa được, bấm Gửi.
   Màn con của scrHoiThoai: xem trước tin menu. */
async function htkGuiMenu(el, ht, o, mo) {
  if (!mo) { toast('Không nhắn được lúc này nên chưa gửi được menu.', 4000); return; }
  var s = htkSheet('Menu bánh đang có hôm nay', '<div class="hk-tb">Đang lấy bánh từ Kiểm bánh...</div>'), than = s.box.querySelector('.hk-shb');
  var r;
  try { r = await api(HTK_D + 'menu_dang_co', { ht: ht }) || {}; } catch (e) {
    than.innerHTML = '<div class="hk-tb loi">Chưa lấy được menu: ' + h(htkLoi(e)) + '</div>'; return;
  }
  var ngoai = (r.ngoai || []).length ? '<div class="hk-gmg">Chưa có trong tin vì khách không thấy trên web: ' + h(r.ngoai.join(', ')) + '. Muốn gửi thì gõ thêm vào tin.</div>' : '';
  if (!r.chu) {
    than.innerHTML = '<div class="hk-tb">Kiểm bánh hôm nay không còn bánh bán được. Mời khách đặt trước hoặc chọn món khác.</div>' + ngoai +
      '<div class="hk-gmd"><button class="btn" data-chon>Chọn món khác</button></div>';
    than.querySelector('[data-chon]').onclick = function () { s.dong(); htkGuiMon(el, ht, o, mo); };
    return;
  }
  than.innerHTML = '<div class="hk-gmn">Tin gửi khách (sửa được), ' + r.so + ' loại bánh</div>' +
    '<div class="hk-gmk"><textarea aria-label="Tin menu bánh" style="min-height:240px">' + h(r.chu) + '</textarea></div>' + ngoai +
    '<div class="hk-gmg">Lấy từ cột Bán được của Kiểm bánh hôm nay. Bấm Chọn từng bánh để gửi thẻ có ảnh của vài loại.</div>' +
    '<div class="hk-gmd"><button class="btn gh" data-chon>Chọn từng bánh</button><button class="btn" data-gui>Gửi menu</button></div>';
  var ta = than.querySelector('textarea'), nut = than.querySelector('[data-gui]'), khoa = htkKhoa();
  than.querySelector('[data-chon]').onclick = function () { s.dong(); htkGuiMon(el, ht, o, mo, '', HTK_CO_SAN); };
  nut.onclick = async function () {
    var chu = ta.value.trim();
    if (!chu) { toast('Tin đang trống.'); return; }
    nut.disabled = true;
    /* Giữ khoá khi lỗi: bấm lại không gửi trùng tin đã tới khách. */
    try {
      await api(HTK_M + 'gui', { ht: ht, noi_dung: chu, khoa_gui: khoa });
      s.dong();
      toast('Đã gửi menu bánh cho khách.');
    } catch (e) { toast(htkLoi(e), 6000); nut.disabled = false; }
    if (el.isConnected && el.hkHt === ht && !(o.con && !o.con())) await htkNapLai(el, ht, o);
  };
}

/* v1227 (anh Việt 30/12/2026: Kiểm bánh tích hợp vào màn quản lý đơn hàng cho Sales). Bảng tra gọn từ Kiểm bánh hôm nay,
   chỉ xem và chép tin; nhập số, đếm bánh vẫn ở màn Kiểm bánh. Trong Madeleine việc này nằm ở Gửi món, chip Đang có.
   Màn mới: đã so với kbTuVan của trang Kiểm bánh và htkGuiMon, anh Việt chọn 30/12/2026 (Tra bánh ngay trong hai màn). */
var HTK_BCS = [{ k: 'co', ten: 'Có sẵn', rong: 'Hôm nay không còn bánh có sẵn.' }, { k: 'mai', ten: 'Giao từ mai', rong: 'Không có bánh nào hết hôm nay mà nhận giao ngày mai.' }, { k: 'het', ten: 'Hết', rong: 'Không có bánh nào hết.' }];
/* THUẦN: một cỡ bánh thành một dòng chữ có số. */
function htkBcsCo(s) {
  var so = s.con > 0 ? '<b class="co">còn ' + s.con + '</b>' : '<b class="het">hết</b>';
  return '<div class="c"><span>' + (s.cm ? s.cm + 'cm' : 'Một cỡ') + (s.gia ? ' · ' + money(s.gia) + ' đ' : '') + '</span><span>' + so + (s.giu ? ' <i>· giữ chỗ ' + s.giu + '</i>' : '') + (s.mai ? ' <i>· mai nhận ' + s.mai + '</i>' : '') + '</span></div>';
}
async function htkBanhCoSan() {
  htkCss();
  var s = htkSheet('Bánh có sẵn hôm nay', '<div class="hk-tb">Đang đọc Kiểm bánh...</div>'), than = s.box.querySelector('.hk-shb'), r, loc = 'co';
  var chan = function (them) { return '<div class="hk-gmd">' + them + '<button class="btn gh" data-kb style="width:auto;min-width:0;padding:0 6px;font-size:15px">Mở Kiểm bánh</button></div>'; };
  var noi = function () { than.querySelector('[data-kb]').onclick = function () { location.href = '/kiem-banh'; }; };
  try { r = await api('vagabond.tra_banh.bang_tra', {}) || {}; } catch (e) {
    than.innerHTML = '<div class="hk-tb loi">Chưa đọc được Kiểm bánh: ' + h(htkLoi(e)) + '</div>' + chan(''); return noi();
  }
  if (!+r.co_so || !(r.ds || []).length) { than.innerHTML = '<div class="hk-tb">Kiểm bánh hôm nay chưa có số. Bếp hoặc Sales nhập ở màn Kiểm bánh.</div>' + chan(''); return noi(); }
  than.innerHTML = '<div style="padding:10px 14px 4px"><input class="nt" placeholder="Tìm bánh theo tên" aria-label="Tìm bánh" style="height:46px;padding:0 12px;width:100%;box-sizing:border-box"></div>' +
    '<div class="hk-gmc" role="group" aria-label="Tình trạng"></div><div class="hk-gm hk-bcs"></div>' + chan((r.luc ? '<span class="so">Số của Kiểm bánh lúc ' + h(r.luc) + '</span>' : '') + (r.chu ? '<button class="btn" data-chep style="width:auto;min-width:0;padding:0 6px;font-size:15px">Chép tin gửi khách</button>' : ''));
  var inp = than.querySelector('input'), chip = than.querySelector('.hk-gmc'), lst = than.querySelector('.hk-gm');
  function ve() {
    /* Tìm trên chữ bỏ dấu; đang tìm thì xét mọi tình trạng, bánh hết vẫn phải ra để Sales trả lời khách. */
    var q = vgbChuan(inp.value.trim()), ds = r.ds.filter(function (g) { return q ? vgbChuan(g.ten).indexOf(q) >= 0 : locKhop(loc, g.loai); }), dang = loc ? loc.split('|') : [];
    chip.innerHTML = HTK_BCS.map(function (x) {
      return '<button class="chip' + (!q && dang.indexOf(x.k) >= 0 ? ' on' : '') + '" aria-pressed="' + (!q && dang.indexOf(x.k) >= 0) + '" data-l="' + x.k + '">' + x.ten + ' ' + r.ds.filter(function (g) { return g.loai === x.k; }).length + '</button>';
    }).join('');
    lst.innerHTML = ds.map(function (g) { return '<div class="shi">' + anhMon(g.anh) + '<span class="t"><b>' + h(g.ten) + '</b>' + g.co.map(htkBcsCo).join('') + '</span></div>'; }).join('') ||
      '<div class="hk-tb">' + (q ? 'Không thấy bánh nào tên này trên Kiểm bánh hôm nay.' : dang.map(function (k) { return HTK_BCS.filter(function (x) { return x.k === k; })[0].rong; }).join(' ')) + '</div>';
  }
  inp.oninput = ve;
  /* Chạm để thêm hay bớt từng tình trạng: chọn hai là đã loại trừ cái thứ ba, bỏ hết là xem mọi bánh. Đang tìm thì chạm chip là thôi tìm. */
  chip.onclick = function (e) {
    var b = e.target.closest('[data-l]'); if (!b) return;
    var k = b.dataset.l, dang = loc ? loc.split('|') : [];
    if (inp.value.trim()) dang = [k];
    else if (dang.indexOf(k) >= 0) dang = dang.filter(function (x) { return x !== k; });
    else dang.push(k);
    loc = dang.join('|'); inp.value = ''; ve();
  };
  var nut = than.querySelector('[data-chep]');
  if (nut) nut.onclick = async function () {
    try { await navigator.clipboard.writeText(r.chu); toast('Đã chép tin, dán vào ô nhắn khách.', 3000); } catch (e) { toast('Máy này không cho chép. Vào Madeleine, bấm Gửi menu.', 5000); }
  };
  noi(); ve();
}

function htkCauKemMon(el, n) {
  var x = ((el.hkM || {}).xung || 'anh/chị');
  return 'Dạ The Vagabond gửi ' + x + ' ' + n + ' món ạ. ' + x.charAt(0).toUpperCase() + x.slice(1) + ' bấm "' + HTK_NUT_WEB + '" để đặt online, hoặc "' +
    HTK_NUT_DAT + '" để The Vagabond lên đơn cho ' + x + '.';
}

/* THUẦN (BL-04, kiểm thử Sales 11/12): Chọn lại đổi số món thì câu máy soạn theo số mới; câu Sales đã sửa giữ nguyên. */
function htkCauKemTheoSo(st, cauMay) {
  if (st.chu === null || st.chu === undefined || st.chu === st.chuMay) { st.chu = cauMay; st.chuMay = cauMay; }
  return st.chu;
}

function htkXemTruocMon(el, ht, o, mo) {
  var st = el.hkGm, kenh = (((el.hkM || {}).ht) || {}).kenh || '', n = st.chon.length;
  htkCauKemTheoSo(st, htkCauKemMon(el, n));
  var ghi = kenh === 'zalo' ? 'Zalo nhận mỗi món một tin ảnh kèm tên, giá, mô tả, rồi một tin có nút xem trên web và nút Đặt qua tin nhắn.' :
    kenh === 'whatsapp' ? 'WhatsApp nhận mỗi món một tin ảnh có nút Đặt qua tin nhắn; link xem và đặt trên web nằm trong tin.' :
    kenh === 'zalo_cn' || kenh === 'zalo_rieng' ? 'Zalo cá nhân nhận mỗi món một tin chữ: tên, giá, mô tả và link đặt trên web.' :
    'Khách thấy ' + n + ' thẻ nằm ngang, vuốt để xem từng món.';
  var s = htkSheet('Xem trước: khách thấy trên ' + (HTK_TEN_KENH[kenh] || 'kênh của khách'), '<div class="hk-gmn">Câu gửi kèm (sửa được)</div>' +
    '<div class="hk-gmk"><textarea aria-label="Câu gửi kèm">' + h(st.chu) + '</textarea></div>' +
    '<div class="hk-gmn">' + n + ' thẻ món</div><div class="hk-bc">' + st.chon.map(htkTheMon).join('') + '</div>' +
    '<div class="hk-gmg">' + h(ghi) + ' Ảnh, giá và mô tả lấy từ món trên hệ thống; món chưa có ảnh thì thẻ không có ảnh.</div>' +
    '<div class="hk-gmd"><button class="btn gh" data-lai>Chọn lại</button><button class="btn" data-gui>Gửi ' + n + ' món</button></div>');
  var ta = s.box.querySelector('textarea'), nut = s.box.querySelector('[data-gui]');
  /* Sửa câu sau một lần gửi lỗi vẫn giữ khoá: tin đã tới khách không gửi lại; tin lỗi gửi lại bằng câu mới. */
  ta.oninput = function () { st.chu = ta.value; };
  s.box.querySelector('[data-lai]').onclick = function () { s.dong(); htkGuiMon(el, ht, o, mo); };
  nut.onclick = async function () {
    /* Khoá gửi giữ tới khi gửi xong: bấm lại sau lỗi chỉ gửi những tin chưa tới khách. */
    st.khoa = st.khoa || htkKhoa();
    nut.disabled = true;
    try {
      await api(HTK_M + 'gui_mon', { ht: ht, mon: JSON.stringify(st.chon.map(function (x) { return x.ma; })), chu_kem: st.chu, khoa_gui: st.khoa });
      if (el.hkGm === st) el.hkGm = null;
      s.dong();
      toast('Đã gửi ' + n + ' món cho khách.');
      if (el.isConnected && el.hkHt === ht && !(o.con && !o.con())) await htkNapLai(el, ht, o);
    } catch (e) {
      toast(htkLoi(e), 6000);
      nut.disabled = false;
      if (el.isConnected && el.hkHt === ht && !(o.con && !o.con())) htkNapLai(el, ht, o);
    }
  };
}

/* v1059 (anh Việt 25/12/2026 "tốc độ gõ và enter bỗng làm app lag rồi tin nhắn mới đi"): bấm Gửi là tin hiện
   ngay với chữ "đang gửi" và ô soạn trống liền, không chờ kênh nhận rồi tải lại cả hội thoại; ô soạn không bị
   thay nên gõ tiếp được. Tin đang gửi nằm ở đây theo hội thoại, đổi màn rồi quay lại vẫn còn. */
var HTK_CHO = {};
var HTK_XONG = {};     /* ht -> số tin đã gửi xong từ máy này, để biết lời trả nào tải từ trước đó */
var HTK_CHO_NOI = {};  /* ht -> lượt gửi cuối: tin sau chờ tin trước xong để khách nhận đúng thứ tự */
var HTK_MO = null;     /* hội thoại đang mở: {el, ht, o} */
function htkCho(ht) { return HTK_CHO[ht] || (HTK_CHO[ht] = []); }
function htkChoBo(ht, khoa) { HTK_CHO[ht] = htkCho(ht).filter(function (x) { return x.khoa !== khoa; }); }
/* THUẦN: tin đang gửi còn phải vẽ. Bộ hẹn 15 giây có thể tải về đúng dòng đó trước khi lời gửi trả về:
   mỗi dòng mới trong sổ che một tin đang gửi cùng chữ, để không hiện hai lần. */
function htkChoCon(cho, tin) {
  var dung = {};
  return cho.filter(function (x) {
    if (x.loi) return true;
    var t = tin.filter(function (y) { return y.chieu === 'Ra' && y.trang_thai !== 'Lỗi' && !dung[y.name] && !x.truoc[y.name] && String(y.noi_dung || '').trim() === x.chu; })[0];
    if (t) dung[t.name] = 1;
    return !t;
  });
}
/* THUẦN: tin gửi hỏng đang chờ Gửi lại thì dòng Lỗi của chính nó trong sổ khỏi vẽ, để một tin không hiện hai lần. */
function htkChoAn(cho, tin) {
  var an = {};
  cho.forEach(function (x) {
    if (!x.loi) return;
    var t = tin.filter(function (y) { return y.chieu === 'Ra' && y.trang_thai === 'Lỗi' && !an[y.name] && !x.truoc[y.name] && String(y.noi_dung || '').trim() === x.chu; })[0];
    if (t) an[t.name] = 1;
  });
  return an;
}
/* THUẦN: kênh không trả lời rõ (Chưa rõ) thì dòng trong sổ đã dặn xem trước khi gửi lại: bỏ dòng hỏng của máy này,
   không mời bấm Gửi lại một tin có thể khách đã nhận. */
function htkChoDon(cho, tin) {
  var dung = {};
  return cho.filter(function (x) {
    var t = x.loi && tin.filter(function (y) { return y.chieu === 'Ra' && y.trang_thai === 'Chưa rõ' && !dung[y.name] && !x.truoc[y.name] && String(y.noi_dung || '').trim() === x.chu; })[0];
    if (t) dung[t.name] = 1;
    return !t;
  });
}
/* Dòng đã có trong sổ trước lượt gửi này, để không nhận nhầm tin cũ cùng chữ là tin vừa gửi. */
function htkChoTruoc(el) {
  var truoc = {};
  ((el.hkM || {}).tin || []).forEach(function (t) { truoc[t.name] = 1; });
  return truoc;
}
function htkChoHtml(ht, tin) {
  return htkChoCon(htkCho(ht), tin).map(function (x) {
    return '<div class="hk-bb t' + (x.loi ? ' loi' : '') + '">' + h(x.chu) + '</div>' +
      '<div class="hk-bg p">' + h(x.loi ? 'Chưa gửi được: ' + x.loi : htkGio(x.luc) + ' · đang gửi') + '</div>' +
      (x.loi ? '<div class="hk-c" style="justify-content:flex-end;margin:0 0 10px"><button class="hk-nb" data-choht="' + h(ht) + '" data-chogui="' + h(x.khoa) + '">Gửi lại</button>' +
        '<button class="hk-nb d" data-choht="' + h(ht) + '" data-chobo="' + h(x.khoa) + '">Bỏ</button></div>' : '');
  }).join('');
}
/* Khung đang mở có chứa hội thoại ht không: chính nó, hay kênh khác của cùng khách. */
function htkDangMo(ht) {
  var m = HTK_MO;
  return m && m.el.isConnected && m.el.hkHt === m.ht && m.el.hkM && htkNhom(m.el, m.ht).indexOf(ht) >= 0 ? m : null;
}
function htkChoVe(ht, day) {
  var m = htkDangMo(ht);
  if (!m) return;
  htkVeDaiTin(m.el, m.ht, m.o);
  if (day) htkXuongDay(m.o.cuon);
}
function htkChoLai(el, ht, o, khoa, gui) {
  var x = htkCho(ht).filter(function (y) { return y.khoa === khoa; })[0];
  if (!x || !x.loi) return;
  if (gui) { x.loi = ''; x.truoc = htkChoTruoc(el); htkChoVe(ht); return htkGuiDi(ht, o, x); }
  htkChoBo(ht, khoa);
  htkChoVe(ht);
}
function htkGui(el, ht, o, chu, duThao) {
  chu = String(chu || '').trim();
  /* Bấm đúp: lần hai ô soạn đã trống, tin trước đang đi. */
  if (!chu && htkCho(ht).some(function (x) { return !x.loi; })) return Promise.resolve();
  if (!chu) { toast('Chưa có nội dung để gửi.'); return Promise.resolve(); }
  if (duThao && htkCho(ht).some(function (x) { return x.dt === duThao; })) return Promise.resolve();
  var ta = el.querySelector('.hk-soan textarea'), tuO = ta && ta.value.trim() === chu;
  /* Khoá gửi đi theo tin tới khi gửi xong: Gửi lại sau lỗi mạng không ra hai tin. */
  var x = { khoa: htkKhoa(), chu: chu, dt: duThao || '', luc: htkBayGio(), truoc: htkChoTruoc(el), loi: '', gy: !duThao && tuO && ta.hkGoiY ? 1 : 0 };
  htkCho(ht).push(x);
  if (tuO) {
    ta.value = ''; ta.hkDuThao = null; ta.hkGoiY = 0; htkCaoTa(ta);
    var s = el.querySelector('.hk-sua'); if (s && s.style) s.style.display = 'none';
  }
  htkChoVe(ht, 1);
  return htkGuiDi(ht, o, x);
}
function htkBayGio() {
  var d = new Date();
  function hai(n) { return ('0' + n).slice(-2); }
  return d.getFullYear() + '-' + hai(d.getMonth() + 1) + '-' + hai(d.getDate()) + ' ' + hai(d.getHours()) + ':' + hai(d.getMinutes()) + ':' + hai(d.getSeconds());
}
function htkGuiDi(ht, o, x) {
  var noi = (HTK_CHO_NOI[ht] || Promise.resolve()).then(async function () {
    var r;
    try { r = await api(HTK_M + 'gui', { ht: ht, noi_dung: x.chu, khoa_gui: x.khoa, du_thao: x.dt, goi_y: x.gy ? 1 : '' }); }
    catch (e) {
      x.loi = htkLoi(e);
      toast('Tin chưa gửi được: ' + x.loi, 5000);
      htkChoVe(ht, 1);
      if (htkDangMo(ht)) htkTaiNgam(HTK_MO, HTK_MO.ht);
      return;
    }
    htkChoBo(ht, x.khoa);
    HTK_XONG[ht] = (HTK_XONG[ht] || 0) + 1;
    var m = htkDangMo(ht);
    if (m) {
      var ma = (r && r.tin) || x.khoa;
      if (!m.el.hkM.tin.some(function (t) { return t.name === ma; })) {
        m.el.hkM.tin.push({ name: ma, hoi_thoai: ht, chieu: 'Ra', loai: 'Chữ', noi_dung: x.chu, luc: x.luc, nguon: x.dt ? 'Trợ lý' : 'Sales', trang_thai: 'Đã gửi' });
      }
      if (x.dt) m.el.hkM.du_thao = m.el.hkM.du_thao.filter(function (d) { return d.name !== x.dt; });
      htkChoVe(ht, 1);
      htkTaiNgam(m, m.ht);
    }
    if (o.sauGui) o.sauGui();
  });
  HTK_CHO_NOI[ht] = noi;
  return noi;
}
/* Gửi xong thì tải lại phía sau để lấy tên người gửi, gợi ý mới; không vẽ lại ô soạn. Hỏng thì bộ hẹn 15 giây lo. */
/* Máy chủ vừa gửi một tin từ cột phải (QR, xác nhận đơn): khung chat hiện tin đó ngay và cuộn tới nó,
   không chờ nhịp ba giây rồi nằm khuất dưới đáy (anh Việt 27/12). */
function htkHienTinVuaGui(ht) {
  if (ht && htkDangMo(ht)) htkTaiNgam(HTK_MO, HTK_MO.ht, true);
}
async function htkTaiNgam(m, ht, xuong, xem) {
  var luot = m.el.hkLuot, moc = htkMoc(m.el, ht);
  try {
    var d = await api(HTK_M + 'mo', { ht: ht, xem: xem ? 1 : 0 });
    if (!m.el.isConnected || m.el.hkLuot !== luot || (m.o.con && !m.o.con())) return;
    /* Lời trả này có thể cũ hơn một tin vừa gửi xong sau nó: lượt tải của tin đó sẽ vẽ. */
    if (htkNhom(m.el, ht).some(function (y) { return htkCho(y).some(function (x) { return !x.loi; }); }) || htkMocCu(m.el, ht, moc)) return;
    var day = xuong || htkODay(m.o.cuon);
    m.el.hkM = htkGiuCu(m.el.hkM, d);
    htkVeDaiTin(m.el, ht, m.o);
    htkGoiFormMoi(m.el, ht, m.o);
    if (day) htkXuongDay(m.o.cuon);
  } catch (e) { }
}

async function htkGuiQrNhanh(el, ht, o) {
  var d;
  try { d = await api(HTK_D + 'mo_tao_don', { ht: ht }); } catch (e) { toast(htkLoi(e)); return; }
  /* Sales đã sang hội thoại khác trong lúc chờ: không hỏi gửi QR của khách cũ trên màn khách mới. */
  if (!el.isConnected || el.hkHt !== ht || (o.con && !o.con())) return;
  var don = (d.da_len || [])[0];
  if (!don) { toast('Chưa có đơn đã lên cho khách này. Bấm Lên đơn trước.', 4000); return; }
  htkGuiQr(don, function () { htkNapLai(el, ht, o); });
}

async function htkGuiQr(don, xong) {
  var ok = don.the ? await confirmSheet('Gửi link thẻ đơn ' + (don.ma_don || ''), 'Khách nhận link của đúng đơn này để trả thẻ hoặc chuyển khoản, số tiền ' + money(don.tong) + ' đ.', 'Gửi link thẻ')
    : await confirmSheet('Gửi mã QR đơn ' + (don.ma_don || ''), 'Khách nhận link của đúng đơn này để chuyển khoản hoặc trả thẻ, số tiền ' + money(don.tong) + ' đ. Hệ thống không gửi số tài khoản.', 'Gửi mã QR');
  if (!ok) return;
  var htMo = (HTK_MO || {}).ht || '';
  busy(true);
  try {
    var r = await api(HTK_D + 'gui_qr', { ma: don.name, khoa_gui: 'qr:' + don.name + ':' + (don.hkKhoa || (don.hkKhoa = htkKhoa())), ht: (HTK_MO || {}).ht || '' }); /* kênh đang trả lời; máy chủ chỉ nhận kênh của cùng khách */
    /* v747: đơn ERP (phieu_dat) có mã QR bằng phần còn phải thu, lệch là khách đã chuyển một phần. */
    toast(r.the ? (!r.lech ? 'Đã gửi link thẻ cho khách.' : 'Đã gửi link thẻ phần còn phải thu ' + money(r.so_tien) + ' đ.') :
      !r.lech ? 'Đã gửi mã QR cho khách.' : don.phieu_dat ? 'Đã gửi mã QR phần còn phải thu ' + money(r.so_tien) + ' đ.' :
      'Đã gửi mã QR. Số tiền trên mã lệch đơn ' + money(r.lech) + ' đ, kiểm lại đơn.', 4000);
    htkHienTinVuaGui(htMo);
    if (xong) xong();
  } catch (e) { toast(htkLoi(e), 5000); }
  busy(false);
}

function htkDoiGd(ht, ds, cur, xong) {
  sheet('Giai đoạn của lần hỏi này', (ds || []).map(function (g) { return { label: g.ma, phu: g.giai_thich, value: g.ma }; }), cur, async function (it) {
    try { await api(HTK_M + 'doi_giai_doan', { ht: ht, giai_doan: it.value }); if (xong) xong(); }
    catch (e) { toast(htkLoi(e)); }
  });
}

function htkViecKhac(el, ht, o) {
  var x = el.hkM.ht, xung = el.hkM.xung || 'anh/chị', dg = el.hkM.danh_gia || {};
  var ds = [
    { label: 'Đánh dấu chưa đọc', phu: 'Đưa khách trở lại Chưa trả lời để trả lời sau', value: 'chuadoc' },
    { label: 'Tìm trong cuộc chat', phu: 'Gõ chữ, số điện thoại, mã đơn để tới đúng tin cũ', value: 'tim' },
    { label: +x.hua_nhan_lai ? 'Bỏ Hứa nhắn lại' : 'Hứa nhắn lại', phu: +x.hua_nhan_lai ? 'Khách đã chốt hoặc không cần nhắc nữa' : 'Khách hẹn báo sau: hệ thống nhắc ở mục Cần làm hôm nay', value: 'hua' },
    { label: 'Sales phụ trách', phu: x.ten_sales ? 'Đang là ' + x.ten_sales : 'Chưa chia cho ai', value: 'sales' },
    { label: 'Gọi khách là: ' + xung.charAt(0).toUpperCase() + xung.slice(1), phu: 'Đổi cách gọi trong mọi tin gửi khách này', value: 'xung' },
    { label: 'Mời đánh giá Google', phu: dg.duoc ? 'Gửi lời mời kèm link đánh giá của cửa hàng' : (dg.ly_do || 'Chưa mời đánh giá được lúc này.'), value: 'dg' },
    { label: 'Trợ lý soạn lại', phu: 'Soạn câu trả lời mới cho tin cuối của khách', value: 'soan' },
    { label: 'Thông tin khách', phu: 'Hạng, điểm, lịch sử mua, nối hồ sơ khách', value: 'khach' },
    { label: 'Cất hội thoại', phu: 'Ẩn khỏi danh sách. Khách nhắn lại thì tự hiện lại', value: 'cat' }
  ];
  /* v1066: Zalo tiệm còn có người nhà, nhà cung cấp nhắn. */
  if (x.kenh === 'zalo_cn' || x.kenh === 'zalo_rieng') ds.push({ label: 'Không phải khách', phu: +x.la_nhom ? 'Ẩn hẳn, từ giờ không đưa tin của nhóm này vào app' : 'Ẩn hẳn, từ giờ không đưa tin của người này vào app', value: 'kpk' });
  /* v1082: nhóm chat có nhiều người, trợ lý không soạn, không có một cách gọi, không mời đánh giá. */
  if (+x.la_nhom) ds = ds.filter(function (d) { return ['xung', 'dg', 'soan'].indexOf(d.value) < 0; });
  /* v1144: chat Zalo riêng chỉ chủ số Zalo xem, trợ lý không đọc nên không soạn; không chuyển cho Sales khác. */
  if (x.kenh === 'zalo_rieng') ds = ds.filter(function (d) { return ['soan', 'sales'].indexOf(d.value) < 0; });
  /* Chat Sonneto: trợ lý và link đánh giá Google đều của The Vagabond. */
  if (x.kenh === 'form_qc') ds = ds.filter(function (d) { return ['soan', 'dg', 'xung'].indexOf(d.value) < 0; });
  if (htkLaSo(x.kenh)) ds = ds.filter(function (d) { return ['soan', 'dg'].indexOf(d.value) < 0; });
  sheet('Việc khác', ds, null, async function (it) {
    try {
      if (it.value === 'tim') return htkTimTin(el, ht, o);
      if (it.value === 'chuadoc') {
        var r = await api(HTK_M + 'danh_dau_chua_doc', { ht: ht });
        toast(+r.het_gio ? 'Đã đánh dấu. Khách đã hết giờ nhắn nên nằm ở lọc Hết giờ nhắn.' : 'Đã đưa khách trở lại Chưa trả lời.', 4000);
        if (o.dong) return o.dong();
        if (o.con && !o.con()) return;
        return back();
      }
      if (it.value === 'hua') {
        if (+x.hua_nhan_lai) await api(HTK_M + 'hua_nhan_lai', { ht: ht, bat: 0 });
        else {
          var gio = await htkChonGioHen();
          if (gio === null) return;
          await api(HTK_M + 'hua_nhan_lai', { ht: ht, bat: 1, hen_luc: gio });
        }
        toast('Đã lưu.');
        return htkNapLai(el, ht, o);
      }
      if (it.value === 'sales') return htkChonSales(x.sales, async function (ma) { await api(HTK_M + 'doi_sales', { ht: ht, sales: ma }); toast('Đã đổi Sales phụ trách.'); htkNapLai(el, ht, o); });
      if (it.value === 'soan') { await api(HTK_T + 'soan_lai', { ht: ht }); toast('Trợ lý đang soạn, câu mới hiện sau ít giây.'); setTimeout(function () { htkNapLai(el, ht, o); }, 6000); return; }
      if (it.value === 'xung') return htkChonXung(el, ht, o);
      if (it.value === 'dg') return htkMoiDanhGia(el, ht, o);
      if (it.value === 'khach') return o.khach(0);
      if (it.value === 'kpk') {
        if (!(await confirmSheet('Không phải khách', 'Hội thoại ẩn khỏi danh sách và tin mới ' + (+x.la_nhom ? 'của nhóm này' : 'của người này') + ' không vào app nữa. Vẫn nhắn bình thường trên Zalo. Bấm nhầm thì nhận lại ở Cài đặt trợ lý trả lời khách, mục Kết nối kênh.', 'Không phải khách'))) return;
        await api(HTK_M + 'khong_phai_khach', { ht: ht, bat: 1 });
        toast('Đã ẩn, không nhận tin của ' + (+x.la_nhom ? 'nhóm' : 'người') + ' này nữa.');
        if (!htkRong()) back(); else scrHopThu();
        return;
      }
      if (it.value === 'cat') {
        if (!(await confirmSheet('Cất hội thoại', 'Hội thoại ẩn khỏi danh sách. Khách nhắn tin mới thì tự hiện lại.', 'Cất hội thoại'))) return;
        await api(HTK_M + 'luu_tru', { ht: ht, bat: 1 });
        toast('Đã cất hội thoại.');
        if (!htkRong()) back(); else scrHopThu();
      }
    } catch (e) { toast(htkLoi(e), 5000); }
  });
}

/* THUẦN (BL-06, kiểm thử Sales 11/12): "Sau 2 giờ" đủ 2 giờ, làm tròn lên 5 phút (13:42 thành 15:45),
   không cắt phút về giờ chẵn (13:40 từng ra 15:00, chỉ 1 giờ 20). */
function htkSau2Gio(nay) {
  var a = new Date(nay.getTime() + 2 * 3600000);
  a.setSeconds(0, 0);
  a.setMinutes(Math.ceil(a.getMinutes() / 5) * 5);
  return a;
}
/* Giờ nhắc của Hứa nhắn lại: chip chọn nhanh. Trả chuỗi 'YYYY-MM-DD HH:MM:SS' hoặc null khi đóng. */
function htkChonGioHen() {
  function chuoi(d) {
    return d.getFullYear() + '-' + ('0' + (d.getMonth() + 1)).slice(-2) + '-' + ('0' + d.getDate()).slice(-2) + ' ' +
      ('0' + d.getHours()).slice(-2) + ':' + ('0' + d.getMinutes()).slice(-2) + ':00';
  }
  var nay = new Date();
  var c = [];
  var a = htkSau2Gio(nay); c.push({ label: 'Sau 2 giờ', phu: htkGio(chuoi(a)), value: chuoi(a) });
  var b = new Date(nay); b.setHours(17, 0, 0, 0); if (b > nay) c.push({ label: 'Chiều nay 17:00', phu: 'Nhắc trong hôm nay', value: chuoi(b) });
  var m = new Date(nay.getTime() + 86400000); m.setHours(9, 0, 0, 0); c.push({ label: 'Sáng mai 9:00', phu: htkNgayVn(chuoi(m)), value: chuoi(m) });
  var t3 = new Date(nay.getTime() + 3 * 86400000); t3.setHours(9, 0, 0, 0); c.push({ label: 'Ba ngày nữa', phu: htkNgayVn(chuoi(t3)) + ' 9:00', value: chuoi(t3) });
  return new Promise(function (res) {
    var xong = 0;
    var dong = sheet('Nhắc lại lúc nào', c, null, function (it) { xong = 1; res(it.value); });
    /* Đóng hộp không chọn thì trả null. sheet() không báo lúc đóng nên dò hộp còn trên trang. */
    var t = setInterval(function () { if (!document.querySelector('.sh')) { clearInterval(t); if (!xong) res(null); } }, 300);
    return dong;
  });
}

async function htkChonSales(cur, chon) {
  var ds;
  try { ds = await api(HTK_M + 'ds_sales', {}); } catch (e) { toast(htkLoi(e)); return; }
  if (!ds.length) { toast('Chưa có tài khoản nào có vai Sales.'); return; }
  sheet('Chọn Sales', ds.map(function (x) { return { label: x.ten, phu: 'Tài khoản Sales đang dùng', value: x.ma }; }), cur, function (it) {
    Promise.resolve(chon(it.value, it.label)).catch(function (e) { toast(htkLoi(e), 5000); });
  }, ds.length > 7);
}

/* ==================== 3. Khách: Thông tin / Tạo đơn ==================== */

async function scrKhachHt(ht, tab) {
  htkCss();
  var conNay = vgbManNay(scrKhachHt);
  var than = frame('Khách', '<div id="hkKh"><div class="hk-tb">Đang tải...</div></div>');
  await htkVeKhach(than.querySelector('#hkKh'), ht, tab || 0, { con: conNay, chan: 1 });
}

/* o: {con, chan (1: thanh nút dưới đáy là khung .vf của frame), quaHt(ht)} */
async function htkVeKhach(el, ht, tab, o) {
  /* Mỗi lần vẽ cột khách là một lượt. Chờ lưu nháp xong thì kiểm lại: Sales đã chọn hội thoại
     khác hay bấm thẻ khác thì lượt này thôi, không thay cột (Codex #671 vòng 3). */
  var luot = el.hkLuotKh = {};
  /* Thẻ Tạo đơn đang mở (nếu có) hết hiệu lực ngay: lời trả muộn của nó (tra phí, tra mã số
     thuế, tính tổng...) không được sửa nháp hay vẽ lại nữa (Codex #671 vòng 5). */
  if (HTK_S2) { HTK_S2.dong = 1; HTK_S2 = null; }
  await htkXaNhap(ht);
  if (el.hkLuotKh !== luot || (o.con && !o.con())) return;
  el.innerHTML = '<div class="hk-tab" role="tablist"><button role="tab" data-tab="0" class="' + (tab === 0 ? 'on' : '') + '">' + htkIc('circle-user-round', 18) + 'Thông tin</button>' +
    '<button role="tab" data-tab="1" class="' + (tab === 1 ? 'on' : '') + '">' + htkIc('shopping-cart', 18) + 'Tạo đơn</button></div><div class="hk-kb"><div class="hk-tb">Đang tải...</div></div>';
  el.querySelectorAll('[data-tab]').forEach(function (b) {
    b.onclick = function () { if (+b.dataset.tab !== tab) htkVeKhach(el, ht, +b.dataset.tab, o); };
  });
  var kb = el.querySelector('.hk-kb');
  if (tab === 0) await htkThongTin(kb, ht, o, function () { htkVeKhach(el, ht, 1, o); });
  else await htkTaoDon(kb, ht, o);
}

/* v975: thẻ Tạo đơn mở ngoài chat (khách gọi điện, tới tiệm) từ Quản lý đơn hàng đặt trước.
   ma: mã đơn trong sổ đơn ERP cần sửa (mọi nguồn: chat, web, đơn tặng), rỗng là lên đơn mới. */
/* giao: 1 khi khách hẹn tự lấy đổi sang giao tận nơi ở bước phân công: chọn sẵn Giao tận nơi, mở sổ địa chỉ,
   chọn địa chỉ xong thì tự tra phí giao. */
async function scrTaoDonNgoai(ma, giao) {
  htkCss();
  var conNay = vgbManNay(scrTaoDonNgoai);
  var than = frame(ma ? 'Sửa đơn' : 'Tạo đơn', '<div class="hk-kb"><div class="hk-tb">Đang tải...</div></div>');
  if (HTK_S2) { HTK_S2.dong = 1; HTK_S2 = null; }
  await htkXaNhap('');
  if (!conNay()) return;
  delete HTK_SUA[''];
  if (ma) HTK_SUA[''] = ma;
  await htkTaoDon(than.querySelector('.hk-kb'), '', { con: conNay, chan: 1, ngoai: 1, giao: ma && giao ? 1 : 0 });
}

function htkChanNut(o, html) {
  /* Mobile: dùng thanh dưới đáy của frame. Máy rộng: nút nằm cuối cột. */
  if (o.chan) {
    var vf = document.querySelector('#vgb .vf');
    if (!vf) { vf = document.createElement('div'); vf.className = 'vf'; document.getElementById('vgb').appendChild(vf); }
    vf.innerHTML = html;
    document.body.classList.add('vgb-co-vf');
    return vf;
  }
  return null;
}

async function htkThongTin(kb, ht, o, sangTaoDon) {
  var d;
  try { d = await api(HTK_M + 'thong_tin', { ht: ht }); }
  catch (e) {
    if (!kb.isConnected || (o.con && !o.con())) return;
    kb.innerHTML = '<div class="card"><div class="hk-tb loi">Chưa tải được thông tin khách: ' + h(htkLoi(e)) + '</div></div>';
    return;
  }
  if (!kb.isConnected || (o.con && !o.con())) return;
  var x = d.ht, k = d.khach, cr = d.crm || {};
  if (!htkRong() && o.chan) { try { document.querySelector('.vh b').textContent = x.ten_hien || 'Khách'; } catch (e) { } }
  var html = '<div data-khoidon></div>';
  if (!k) {
    html += '<div class="card"><div class="hk-hs">' + htkAv({ ten_hien: x.ten_hien, kenh: x.kenh, anh_dai_dien: x.anh_dai_dien }, 56) + '<div style="flex:1;min-width:0"><b class="ten">' + h(x.ten_hien || 'Khách') + '</b>' +
      '<span class="phu">' + h([x.sdt || 'Chưa có số điện thoại'].concat(htkHoSoKenh(x)).join(' · ')) + '</span><div class="hk-c" style="margin-top:6px">' + htkTt('va', 'Chưa nối hồ sơ') + '</div></div></div>' +
      '<div class="hk-nh">Nối hội thoại vào hồ sơ khách để thấy hạng, điểm, lịch sử mua và dùng sổ địa chỉ. Hệ thống không tự nối theo tên, Sales bấm xác nhận.</div>' +
      (d.goi_y_khach || []).map(function (g) {
        return '<div class="hk-g bam" data-noi="' + h(g.khach) + '"><div class="hk-am">' + htkIc('user', 22) + '</div><div class="g"><b>' + h(g.ten) + '</b><span>Trùng số điện thoại trong hội thoại. Bấm để nối</span></div><span class="mt">' + htkIc('link', 18) + '</span></div>';
      }).join('') +
      '<div class="hk-g bam" data-timkh><div class="hk-am">' + htkIc('search', 22) + '</div><div class="g"><b>Tìm khách để nối</b><span>Theo số điện thoại hoặc tên</span></div><span class="mt">' + htkIc('chevron-right', 20) + '</span></div></div>';
  } else {
    var kh = k.khach || {}, the = k.the || {}, mn = k.mua_next || {}, mf = k.mua_fabi || {};
    var soLan = (mn.so_don || 0) + (mf.so_don || 0), tien = (mn.tien || 0) + (mf.tien || 0);
    var dau = [mn.lan_dau, mf.lan_dau].filter(Boolean).sort()[0] || '';
    var cuoi = [mn.lan_cuoi, mf.lan_cuoi].filter(Boolean).sort().reverse()[0] || '';
    var cachNgay = cuoi ? Math.max(0, Math.round((Date.now() - htkNgay(cuoi).getTime()) / 86400000)) : null;
    var tyLe = the.con_thieu ? Math.round(100 * (the.tien_ky || 0) / ((the.tien_ky || 0) + the.con_thieu)) : 100;
    html += '<div class="card"><div class="hk-hs">' + htkAv({ ten_hien: kh.customer_name, kenh: '', anh_dai_dien: x.anh_dai_dien }, 56) + '<div style="flex:1;min-width:0"><b class="ten">' + h(kh.customer_name || kh.name) + '</b>' +
      '<span class="phu">' + h([kh.mobile_no, kh.vgb_sinh_nhat ? 'sinh nhật ' + htkNgayVn(kh.vgb_sinh_nhat).slice(0, 5) : ''].filter(Boolean).join(' · ')) + '</span>' +
      '<div class="hk-c" style="margin-top:6px">' + (k.hang && k.hang.ten_hang ? htkTt('xa', 'Hạng ' + k.hang.ten_hang) : htkTt('xm', 'Chưa có hạng')) +
      (cr.nhom ? htkTt('vi', cr.nhom) : '') + '</div></div></div>' +
      '<div class="hk-o3"><div><b>' + money(the.diem) + '</b><span>Điểm Club</span></div><div><b>' + money(tien) + ' đ</b><span>Đã mua</span></div><div><b>' + soLan + ' lần</b><span>' + (dau ? 'Từ ' + htkNgayVn(dau).slice(3) : 'Chưa mua') + '</span></div></div>' +
      '<div class="hk-o3"><div><b>' + (cachNgay === null ? 'Chưa mua' : cachNgay + ' ngày') + '</b><span>Chưa quay lại</span></div><div><b>' + (cr.nhip_ngay ? '~ ' + cr.nhip_ngay + ' ngày' : 'Chưa đủ') + '</b><span>Nhịp mua</span>' + (function (sn) { return sn ? '<div class="hk-nhip">' + htkTt(sn.mau, sn.chu) + '</div>' : ''; })(htkSoNhip(cachNgay, cr.nhip_ngay)) + '</div>' +
      '<div><b>' + (soLan ? money(tien / soLan) + ' đ' : '0 đ') + '</b><span>Mỗi lần</span></div></div>' +
      (the.hang_tiep ? '<div class="hk-hang2"><div class="hb"><i style="width:' + tyLe + '%"></i></div><span>Còn ' + money(the.con_thieu) + ' đ nữa lên Hạng ' + h(the.hang_tiep) + ' (' + (the.so_thang || 12) + ' tháng gần nhất)</span></div>' : '') + '</div>';
    var noi = d.mua_o_dau || [];
    if (noi.length) {
      var max = Math.max.apply(null, noi.map(function (n) { return n.so; }).concat([1]));
      html += '<div class="sec">Mua ở đâu</div><div class="card" style="padding:8px 0">' + noi.map(function (n) {
        return '<div class="hk-th"><span>' + h(n.noi) + '</span><i style="width:' + Math.max(4, Math.round(100 * n.so / max)) + '%"></i><b>' + n.so + ' lần</b><small>' + money(n.tien) + ' đ</small></div>';
      }).join('') + '<div class="hk-nh" style="padding-top:8px">Gộp hoá đơn trong hệ thống và lịch sử Fabi trước 08/2026. Đơn Grab, ShopeeFood chỉ ghép được khi có số điện thoại của khách.</div></div>';
    }
    if ((cr.mon || []).length) {
      html += '<div class="sec">Món hay mua</div><div class="card">' + cr.mon.map(function (m) {
        return '<div class="hk-g">' + anhMon(m.anh) + '<div class="g"><b>' + h(m.ten) + '</b><span>' + m.so_don + ' lần mua</span></div><div class="ph">' + num(m.sl) + '</div></div>';
      }).join('') + '</div>';
    }
    if ((cr.dip || []).length) {
      html += '<div class="sec">Dịp hay mua</div><div class="card"><div class="hk-wrap">' + cr.dip.map(function (p) { return htkTt('vi', p, 'gift'); }).join('') + '</div></div>';
    }
    html += htkCongTyHtml(d.cong_ty || []);
    var dy = cr.dong_y || {};
    html += '<div class="sec">Ví ưu đãi và đồng ý nhận tin</div><div class="card">' +
      ((d.vi || []).length ? d.vi.map(function (v) {
        return '<div class="hk-g"><div class="hk-am">' + htkIc('ticket-percent', 22) + '</div><div class="g"><b>' + h(v.uu_dai || v.ten) + '</b><span>' + h([v.ten, v.han ? 'hết hạn ' + v.han : ''].filter(Boolean).join(' · ')) + '</span></div>' + htkTt('xa', 'Dùng được') + '</div>';
      }).join('') : '<div class="hk-g"><div class="hk-am">' + htkIc('ticket-percent', 22) + '</div><div class="g"><b>Chưa có mã ưu đãi riêng</b><span>Mã sinh nhật, mã quà tặng của khách hiện ở đây</span></div></div>') +
      '<div class="hk-g"><div class="hk-am">' + htkIc('circle-check', 22) + '</div><div class="g"><b>Nhận tin</b><span>' +
      ['Zalo', 'Gọi điện', 'Email'].map(function (kk) { return kk + ': ' + (dy[kk] || 'Chưa hỏi'); }).join(' · ') + '</span></div></div></div>';
  }
  html += '<div class="sec">Các kênh của khách</div><div class="card">' + (d.kenh || []).map(function (c) {
    return '<div class="hk-g' + (c.name !== ht && o.quaHt ? ' bam' : '') + '" data-kenhht="' + h(c.name) + '"><div class="hk-am" style="background:transparent">' + htkLogo(c.kenh, 28) + '</div><div class="g"><b>' + h(c.ten_kenh_khach || c.ten_kenh) + '</b><span>Tên ' + h([c.ten_kenh].concat(htkHoSoKenh(c)).join(' · ')) +
      (c.tin_cuoi_luc ? ' · tin cuối ' + h(htkLuc(c.tin_cuoi_luc)) : '') + '</span></div>' + htkTt(c.mo ? 'xa' : 'xm', c.con, 'clock') + '</div>';
  }).join('') + (k ? '<div class="hk-nh" style="padding-top:8px">Kênh khác của khách tự hiện khi Sales nối hội thoại đó vào cùng hồ sơ.</div>' : '') + '</div>';
  html += '<div class="sec">Ghi chú của Sales</div><div class="card">' + (d.ghi_chu || []).map(function (g) {
    return '<div class="hk-gc">' + h(g.noi_dung) + '<small>' + h([g.nguon === 'Hệ thống' ? 'Hệ thống' : (g.ten_nguoi || ''), htkGio(g.luc)].filter(Boolean).join(' · ')) + '</small></div>';
  }).join('') + '<div class="hk-o"><textarea rows="2" placeholder="Ghi chú mới: khẩu vị, giờ hay nhận, người hay đặt cùng..." aria-label="Ghi chú mới"></textarea></div>' +
    '<div style="padding:0 16px 12px"><button class="hk-nb" data-ghichu>' + htkIc('pencil', 16) + 'Lưu ghi chú</button></div></div>';
  if (k) {
    var dtg = d.dong_thoi_gian || [];
    var icon = function (r) {
      if (r.loai === 'nhan') return 'message-circle';
      if (r.loai === 'lien_he') return 'phone';
      return /Grab|Shopee/.test(r.chu) ? 'bike' : /web/.test(r.chu) ? 'globe' : /quầy/.test(r.chu) ? 'utensils' : 'shopping-bag';
    };
    html += '<div class="sec">Dòng thời gian</div><div class="card">' + (dtg.length ? dtg.map(function (r) {
      return '<div class="hk-dtg"><div class="dn">' + h(htkNgayVn(r.ngay).slice(0, 5)) + '</div><div class="db">' + htkIc(icon(r), 16) + '</div><div class="dt"><b>' + h(r.chu) + '</b><span>' + h(r.phu || '') + '</span></div>' +
        (r.tien ? '<div class="ph">' + money(r.tien) + ' đ</div>' : '') + '</div>';
    }).join('') : '<div class="hk-tb">Chưa có lần mua hay liên hệ nào.</div>') + '</div>';
    var kh2 = cr.khac || {};
    html += '<div class="card"><div class="hk-kv"><span>Đơn huỷ, trả hàng</span><b>' + (kh2.huy || 0) + ' huỷ · ' + (kh2.tra || 0) + ' trả</b></div>' +
      '<div class="hk-kv" data-sales style="cursor:pointer"><span>Sales phụ trách</span><b>' + h(x.ten_sales || 'Chưa chia') + ' ›</b></div>' +
      '<div class="hk-kv" data-bonoi style="cursor:pointer"><span>Hồ sơ khách</span><b>Đổi hoặc bỏ nối ›</b></div></div>';
  } else {
    html += '<div class="card"><div class="hk-kv" data-sales style="cursor:pointer"><span>Sales phụ trách</span><b>' + h(x.ten_sales || 'Chưa chia') + ' ›</b></div></div>';
  }
  kb.innerHTML = html;
  function lai() { htkThongTin(kb, ht, o, sangTaoDon); }
  function laiNoi() { lai(); if (o.doiHoSo) o.doiHoSo(); } /* khung chat ở giữa gộp hay tách theo */
  kb.querySelectorAll('[data-noi]').forEach(function (b) {
    b.onclick = async function () {
      try { await api(HTK_M + 'noi_khach', { ht: ht, khach: b.dataset.noi }); toast('Đã nối hồ sơ khách.'); laiNoi(); } catch (e) { toast(htkLoi(e), 5000); }
    };
  });
  var tk = kb.querySelector('[data-timkh]'); if (tk) tk.onclick = function () { htkTimKhach(ht, x.sdt, laiNoi); };
  kb.querySelectorAll('[data-cty]').forEach(function (r) {
    r.onclick = function () { htkFormCongTy(k.khach.name, (d.cong_ty || [])[+r.dataset.cty] || {}, lai); };
  });
  var kd = kb.querySelector('[data-khoidon]'), ttDon = kb.hkDon || (kb.hkDon = {});
  (function veDon() {
    kd.innerHTML = htkDonCuaKhach(d.don || [], ttDon);
    htkGanDon(kd, d.don, ttDon, { ve: veDon, lai: lai, sua: function (z) { htkMoSua(ht, z, sangTaoDon); } });
  })();
  if (o.quaHt) kb.querySelectorAll('[data-kenhht]').forEach(function (b) { if (b.dataset.kenhht !== ht) b.onclick = function () { o.quaHt(b.dataset.kenhht); }; });
  kb.querySelector('[data-ghichu]').onclick = async function () {
    var ta = kb.querySelector('.hk-o textarea'), v = ta.value.trim();
    if (!v) { toast('Ghi chú trống.'); return; }
    this.disabled = true;
    try { await api(HTK_M + 'ghi_chu', { ht: ht, noi_dung: v }); toast('Đã lưu ghi chú.'); lai(); } catch (e) { toast(htkLoi(e)); this.disabled = false; }
  };
  var sl = kb.querySelector('[data-sales]'); if (sl) sl.onclick = function () { htkChonSales(x.sales, async function (ma) { await api(HTK_M + 'doi_sales', { ht: ht, sales: ma }); toast('Đã đổi Sales phụ trách.'); lai(); }); };
  var bn = kb.querySelector('[data-bonoi]');
  if (bn) bn.onclick = function () {
    sheet('Hồ sơ khách của hội thoại', [
      { label: 'Nối vào hồ sơ khác', phu: 'Nối nhầm người: tìm đúng khách theo số điện thoại', value: 'doi' },
      { label: 'Bỏ nối hồ sơ', phu: ((d.kenh || []).length > 1 ? 'Tách chat ' + (HTK_TEN_KENH[x.kenh] || 'kênh') + ' này ra khung riêng, máy không tự gộp lại' : 'Trở về tên trên ' + (HTK_TEN_KENH[x.kenh] || 'kênh') + ', máy không tự nối lại'), value: 'bo' }
    ], null, async function (it) {
      if (it.value === 'doi') return htkTimKhach(ht, x.sdt, laiNoi);
      try { await api(HTK_M + 'bo_noi_khach', { ht: ht }); toast('Đã bỏ nối.'); laiNoi(); } catch (e) { toast(htkLoi(e)); }
    });
  };
  htkChanNut(o, '<button class="btn" data-sangdon>Tạo đơn cho khách</button>');
  var sd = document.querySelector('[data-sangdon]'); if (sd) sd.onclick = sangTaoDon;
  if (!o.chan) {
    kb.insertAdjacentHTML('beforeend', '<button class="btn" data-sangdon2 style="margin:4px 0 16px">Tạo đơn cho khách</button>');
    kb.querySelector('[data-sangdon2]').onclick = sangTaoDon;
  }
}

/* v1059 THUẦN: mục Công ty hay xuất hoá đơn của thẻ Thông tin. Lấy từ hoá đơn cũ của khách và sổ Sales thêm. */
function htkCongTyHtml(ds) {
  return '<div class="sec">Công ty hay xuất hoá đơn</div><div class="card">' + (ds.length ? ds.map(function (c, i) {
    return '<div class="hk-g bam" data-cty="' + i + '" role="button" tabindex="0" data-phim="1"><div class="hk-am">' + htkIc('receipt', 22) + '</div><div class="g"><b>' + h(c.ten_cty || 'Chưa có tên công ty') + '</b>' +
      '<span>' + (c.mst ? 'MST ' + h(c.mst) : 'Không có mã số thuế') + (c.email ? ' · ' + h(c.email) : ' · chưa có email') + '</span>' + (c.dia_chi ? '<span>' + h(c.dia_chi) + '</span>' : '') +
      '<div class="hk-c" style="margin-top:4px">' + (+c.mac_dinh ? htkTt('xa', 'Mặc định') : '') + htkTt('xm', +c.so_lan ? 'Đã xuất ' + c.so_lan + ' lần' : 'Chưa xuất lần nào') +
      (c.lan_cuoi ? htkTt('vi', 'Gần nhất ' + htkNgayVn(c.lan_cuoi)) : '') + '</div></div><span class="mt">' + htkIc('chevron-right', 20) + '</span></div>';
  }).join('') : '<div class="hk-tb">Khách chưa xuất hoá đơn công ty lần nào.</div>') +
    '<div class="hk-g bam" data-cty="-1" role="button" tabindex="0" data-phim="1"><div class="hk-am">' + htkIc('plus', 22) + '</div><div class="g"><b>Thêm công ty</b><span>Lần sau tạo đơn, bật Xuất hoá đơn VAT là tự điền</span></div></div></div>';
}
/* v1121 (anh Việt 27/12/2026): mã số thuế không bắt buộc. MỘT câu nhắc cho mọi khối xuất hoá đơn của app. */
var XHD_NHAC_MST = 'Khách không có mã số thuế (cơ quan nhà nước, trường, hội, công ty nước ngoài) thì để trống ô này, điền đúng tên và địa chỉ.';
/* THUẦN: hai dòng có phải cùng một công ty: theo mã số thuế, không có mã thì theo tên. */
function htkCungCty(a, b) {
  var x = String(a.mst || ''), y = String(b.mst || '');
  return x || y ? x === y : String(a.ten_cty || '').trim().toLowerCase() === String(b.ten_cty || '').trim().toLowerCase();
}
/* Màn con của htkThongTin: thêm, sửa một công ty xuất hoá đơn của khách (anh Việt yêu cầu 25/12/2026). */
function htkFormCongTy(khach, c, xong) {
  htkCss(); /* mở được từ màn đơn sỉ (v1287), nơi kiểu của Madeleine chưa nạp */
  function o1(k, nhan, v, kieu) { return '<div class="hk-o"><label for="hkcty_' + k + '">' + nhan + '</label><input id="hkcty_' + k + '" data-f="' + k + '" type="' + (kieu || 'text') + '" value="' + h(v || '') + '"></div>'; }
  /* c.moi: ô điền sẵn nhưng chưa có trong sổ (tên theo hồ sơ khách sỉ, v1287). */
  var coCu = !c.moi && !!(c.mst || c.ten_cty);
  var s = htkSheet(coCu ? 'Sửa công ty' : 'Thêm công ty',
    '<div class="hk-o" style="display:flex;gap:8px;align-items:flex-end"><div style="flex:1"><label for="hkcty_mst">Mã số thuế</label><input id="hkcty_mst" data-f="mst" data-khong-ngan="mã số thuế" inputmode="numeric" value="' + h(c.mst || '') + '"></div>' +
    '<button class="hk-nb" data-tra style="flex:none">Tra</button></div>' +
    '<div class="hk-nh">' + XHD_NHAC_MST + '</div>' +
    o1('ten_cty', 'Tên công ty', c.ten_cty) + o1('dia_chi', 'Địa chỉ công ty', c.dia_chi) + o1('email', 'Email nhận hoá đơn', c.email, 'email') +
    '<div class="hk-g"><div class="g"><b>Đặt làm mặc định</b><span>Tự điền khi tạo đơn có xuất hoá đơn; hoá đơn đơn sỉ đứng tên này</span></div><button class="hk-ct' + (+c.mac_dinh ? ' on' : '') + '" data-md role="switch" aria-checked="' + (+c.mac_dinh ? 'true' : 'false') + '" aria-label="Đặt làm mặc định"><i></i></button></div>' +
    '<div class="hk-shf"><button class="btn" data-luu>Lưu</button>' + (coCu ? '<button class="btn gh" data-bo>Bỏ khỏi danh sách</button>' : '') + '</div>');
  var b = s.box, md = b.querySelector('[data-md]');
  function o(k) { return b.querySelector('[data-f="' + k + '"]'); }
  md.onclick = function () { md.setAttribute('aria-checked', md.classList.toggle('on') ? 'true' : 'false'); };
  b.querySelector('[data-tra]').onclick = async function () {
    var nut = this, hoi = o('mst').value;
    nut.disabled = true;
    try {
      var r = await api('vagabond.api.tra_mst', { mst: hoi });
      /* Sales sửa mã trong lúc chờ thì lời trả này là của mã cũ. */
      if (b.isConnected && o('mst').value === hoi) {
        if (r && r.ok) { o('ten_cty').value = r.ten || ''; o('dia_chi').value = r.dia_chi || ''; }
        else toast(r && r.ly_do === 'khong_tim_thay' ? 'Không tìm thấy mã số thuế này. Điền tên công ty bằng tay.' : r && r.ly_do === 'khong_goi_duoc_cong_thong_tin' ? 'Chưa tra được lúc này. Điền tên công ty bằng tay.' : 'Mã số thuế có 10, 12 hoặc 13 chữ số.', 4000);
      }
    } catch (e) { toast(htkLoi(e)); }
    nut.disabled = false;
  };
  b.querySelector('[data-luu]').onclick = async function () {
    this.disabled = true;
    try {
      await api('vagabond.cong_ty_khach.luu', { khach: khach, mst_cu: coCu ? c.mst || '' : '', ten_cu: coCu ? c.ten_cty || '' : '', du_lieu: JSON.stringify({ mst: o('mst').value, ten_cty: o('ten_cty').value,
        dia_chi: o('dia_chi').value, email: o('email').value, mac_dinh: md.classList.contains('on') ? 1 : 0 }) });
      s.dong(); toast('Đã lưu công ty.'); xong();
    } catch (e) { toast(htkLoi(e), 5000); this.disabled = false; }
  };
  var bo = b.querySelector('[data-bo]');
  if (bo) bo.onclick = async function () {
    if (!(await confirmSheet('Bỏ công ty', 'Bỏ "' + (c.ten_cty || c.mst) + '" khỏi danh sách của khách? Hoá đơn cũ không đổi.', 'Bỏ khỏi danh sách', true))) return;
    try { await api('vagabond.cong_ty_khach.bo', { khach: khach, mst: c.mst, ten: c.ten_cty || '' }); s.dong(); toast('Đã bỏ khỏi danh sách.'); xong(); }
    catch (e) { toast(htkLoi(e), 5000); }
  };
}
/* Thẻ Tạo đơn: chép một công ty của khách vào đơn. */
function htkLayCongTy(p, c) { p.mst = c.mst; p.ten_cty = c.ten_cty; p.dia_chi_cty = c.dia_chi; p.email_hd = c.email; }

/* v1082 (anh Việt 26/12/2026): đơn của khách ở ĐẦU tab Thông tin và ở thẻ Tạo đơn, MỘT dòng đơn dùng chung.
   Dòng có ảnh món và chip ngày nhận cạnh mã đơn; bấm thì xổ ra chi tiết gọn ngay tại chỗ (mỗi lúc một đơn),
   thay bảng xem lại mở riêng của v757. Danh sách ngắn (tối đa 10 đơn) nên không có hàng chip lọc. */

/* THUẦN: [màu, chữ] của chip ngày nhận. hom: ngày hôm nay yyyy-mm-dd. */
function htkChipNgay(x, hom) {
  var ng = String(x.ngay || '').slice(0, 10);
  if (!htkNgay(ng)) return ['xm', 'Chưa có ngày'];
  var vn = htkNgayVn(ng), ngan = ng.slice(0, 4) === hom.slice(0, 4) ? vn.slice(0, 5) : vn;
  if ((x.tien || {}).ma === 'da_huy' || ng < hom) return ['xm', 'Nhận ' + ngan];
  if (ng === hom) return ['do', 'Nhận hôm nay'];
  if (ng === htkCongNgay(hom, 1)) return ['va', 'Nhận mai ' + vn.slice(0, 5)];
  return ['ai', 'Nhận ' + ngan];
}
/* THUẦN: yyyy-mm-dd cộng n ngày. */
function htkCongNgay(s, n) {
  var d = htkNgay(s);
  d.setDate(d.getDate() + n);
  return d.getFullYear() + '-' + ('0' + (d.getMonth() + 1)).slice(-2) + '-' + ('0' + d.getDate()).slice(-2);
}
/* THUẦN: đơn sắp nhận lên trước (gần ngày nhất đầu tiên), rồi đơn đã qua hay đã huỷ, mới lên trước. */
function htkXepDon(ds, hom) {
  function toi(x) { return (x.tien || {}).ma !== 'da_huy' && String(x.ngay || '') >= hom; }
  return (ds || []).slice().sort(function (a, b) {
    var ta = toi(a), tb = toi(b);
    if (ta !== tb) return ta ? -1 : 1;
    if (ta && a.ngay !== b.ngay) return a.ngay < b.ngay ? -1 : 1;
    return String(a.gui_luc || '') > String(b.gui_luc || '') ? -1 : 1;
  });
}
/* THUẦN: đơn còn chờ khách trả qua mã QR hay link thẻ. */
function htkConTra(x) { return !x.tam && ['da_tra', 'da_huy', 'khi_nhan'].indexOf((x.tien || {}).ma) < 0; }

/* tt: {mo: mã bản ghi đơn đang xổ, het: đã bấm Xem thêm}, giữ qua các lần vẽ lại. ngoai: đơn lên ngoài chat. */
function htkDonCuaKhach(ds, tt, ngoai) {
  if (!ds.length) return '';
  var hom = today(), xep = htkXepDon(ds, hom), hien = tt.het ? xep : xep.slice(0, 3);
  if (tt.mo && !hien.some(function (x) { return x.name === tt.mo; })) hien = xep;
  return '<div class="sec">Đơn của khách' + (ds.length > 1 ? ' (' + ds.length + ')' : '') + '</div><div class="card">' +
    hien.map(function (x) { return htkDongDon(x, tt, hom, ngoai); }).join('') +
    (hien.length < xep.length ? '<div class="hk-dh"><button class="hk-themd" data-themdon>Xem thêm ' + (xep.length - hien.length) + ' đơn</button></div>' : '') + '</div>';
}
function htkDongDon(x, tt, hom, ngoai) {
  var tien = x.tien || {}, mon = x.mon || [], mo = tt.mo === x.name, chip = htkChipNgay(x, hom);
  var huy = tien.ma === 'da_huy', con = htkConTra(x), sapToi = !huy && String(x.ngay || '') >= hom;
  var tenMon = mon.slice(0, 2).map(function (m) { return (m.sl > 1 ? m.sl + ' x ' : '') + m.ten; }).join(', ') + (mon.length > 2 ? ' và ' + (mon.length - 2) + ' món nữa' : '');
  var nutXn = ngoai || huy || x.xn_dang || x.tam ? '' : '<button class="hk-nb" data-guixn="' + h(x.name) + '">' + htkIc('send', 16) + (x.xac_nhan_luc ? 'Gửi lại xác nhận' : 'Gửi xác nhận') + '</button>';
  var nutQr = !con ? '' : '<button class="hk-nb" data-qr="' + h(x.name) + '">' + htkIc(x.the ? 'credit-card' : 'scan', 16) +
    (x.the ? (x.da_gui_ma ? 'Gửi lại link' : 'Gửi link thẻ') : (x.da_gui_ma ? 'Gửi lại QR' : 'Gửi QR')) + '</button>';
  var nutSua = x.sua_duoc ? '<button class="hk-nb" data-suadon="' + h(x.name) + '">' + htkIc('pencil', 16) + 'Sửa đơn</button>' : '';
  var nutHuy = x.huy_duoc ? '<button class="hk-nb" data-huydon="' + h(x.name) + '" style="color:#b42318">' + htkIc('x', 16) + 'Huỷ đơn</button>' :
    x.cho_hoan ? '<button class="hk-nb c" data-hoandon="' + h(x.name) + '">' + htkIc('repeat', 16) + 'Hoàn tiền</button>' : '';
  if (x.tam && !huy) nutXn = '<button class="hk-nb c" data-chotdon="' + h(x.name) + '">' + htkIc('circle-check', 16) + 'Xác nhận đơn</button>';
  /* Việc còn phải làm thì nút nằm ngay ngoài, không phải xổ đơn mới thấy. */
  var can = (x.tam || (sapToi && !x.xac_nhan_luc) ? nutXn : '') + (x.da_gui_ma ? '' : nutQr) + (x.cho_hoan ? nutHuy : '');
  return '<div class="hk-dh' + (mo ? ' mo' : '') + '"><div class="hk-g bam" data-xemdon="' + h(x.name) + '" role="button" tabindex="0" data-phim="1" aria-expanded="' + (mo ? 'true' : 'false') + '">' +
    '<div class="am">' + anhMon((mon[0] || {}).anh) + (mon.length > 1 ? '<i>+' + (mon.length - 1) + '</i>' : '') + '</div>' +
    '<div class="g"><div class="t"><b>Đơn ' + h(x.ma_don) + '</b>' + htkTt(chip[0], chip[1], 'calendar-days') + '</div><span>' + h(tenMon || 'Đơn không có món') + '</span>' +
    '<div class="t"><b class="tg">' + money(x.tong) + ' đ</b>' + (x.tam && !huy ? htkTt('va', 'Tạm') : tien.chu ? htkTt(tien.mau, tien.chu) : '') + '</div></div>' +
    '<span class="mt">' + htkIc(mo ? 'chevron-up' : 'chevron-down', 20) + '</span></div>' +
    (mo ? htkChiTietDon(x) + '<div class="nn">' + nutXn + nutQr + nutSua + nutHuy + '</div>' : can ? '<div class="nn">' + can + '</div>' : '') + '</div>';
}
/* Chi tiết gọn của một đơn: món, nhận lúc nào ở đâu, ai nhận, lời chúc, ghi chú. Ô trống thì không hiện. */
function htkChiTietDon(x) {
  function kv(nhan, gt) { return gt ? '<div class="hk-kv"><span>' + nhan + '</span><b>' + h(gt) + '</b></div>' : ''; }
  return '<div class="ct">' + (x.mon || []).map(function (m) {
    return '<div class="hk-g">' + anhMon(m.anh) + '<div class="g"><b>' + h(m.ten) + '</b><span>' + htkGiaMon(m) + '</span></div><div class="ph">x' + (m.sl || 0) + '</div></div>';
  }).join('') +
    kv('Nhận lúc', [x.khung_gio, x.ngay ? htkNgayVn(x.ngay) : ''].filter(Boolean).join(' · ') || 'Chưa có ngày nhận') +
    kv(x.tai_quay ? 'Nhận tại quầy' : 'Giao tới', x.tai_quay ? String(x.cua_hang || '').replace(/^Khách nhận tại /, '') : x.dia_chi) +
    kv('Người nhận', x.nguoi_nhan) + kv('Lời chúc', x.loi_chuc) + kv('Ghi chú', x.ghi_chu) +
    kv('Phí giao', x.mien_phi ? 'Miễn phí' : (x.phi_giao ? money(x.phi_giao) + ' đ' : '')) + kv('Giảm giá', x.giam ? '-' + money(x.giam) + ' đ' : '') +
    kv('Điểm thành viên', (x.tien || {}).diem ? '-' + money(x.tien.diem) + ' đ' : '') +
    kv('Thanh toán', x.thanh_toan) +
    '<div class="hk-nh">' + h(['Lên ' + (x.noi_len || 'đơn') + ' ' + htkGio(x.gui_luc), x.so_lan_sua ? 'đã sửa ' + x.so_lan_sua + ' lần' : '',
      x.xac_nhan_luc ? 'đã gửi xác nhận ' + htkGio(x.xac_nhan_luc) : x.xn_dang ? 'đang tự gửi xác nhận' : '', x.da_gui_ma ? (x.the ? 'đã gửi link thẻ' : 'đã gửi mã QR') : ''].filter(Boolean).join(' · ')) + '</div></div>';
}
/* Gắn nút cho khối đơn. o: {ve: vẽ lại, lai: nạp lại dữ liệu, sua: mở Sửa đơn, qr: (tuỳ chọn) đường gửi QR khác}. */
function htkGanDon(kb, ds, tt, o) {
  function cua(ma) { return (ds || []).filter(function (x) { return x.name === ma; })[0]; }
  kb.querySelectorAll('[data-xemdon]').forEach(function (b) {
    b.onclick = function () { tt.mo = tt.mo === b.dataset.xemdon ? '' : b.dataset.xemdon; o.ve(); };
  });
  var them = kb.querySelector('[data-themdon]'); if (them) them.onclick = function () { tt.het = 1; o.ve(); };
  kb.querySelectorAll('[data-suadon]').forEach(function (b) { b.onclick = function () { o.sua(cua(b.dataset.suadon)); }; });
  kb.querySelectorAll('[data-huydon]').forEach(function (b) { b.onclick = function () { return htkHuyDon(cua(b.dataset.huydon).ma_don, o.lai); }; });
  kb.querySelectorAll('[data-hoandon]').forEach(function (b) { b.onclick = function () { return dhMo(cua(b.dataset.hoandon).ma_don, o.lai); }; });
  kb.querySelectorAll('[data-qr]').forEach(function (b) {
    b.onclick = function () { var x = cua(b.dataset.qr); return o.qr ? o.qr(x) : htkGuiQr(x, o.lai); };
  });
  kb.querySelectorAll('[data-chotdon]').forEach(function (b) { b.onclick = function () { return htkChotDon(cua(b.dataset.chotdon), o.lai); }; });
  kb.querySelectorAll('[data-guixn]').forEach(function (b) { b.onclick = function () { return htkGuiXacNhan(cua(b.dataset.guixn), o.lai); }; });
}
/* v1149: mở bảng Huỷ đơn dùng chung (hdyMo, 63); huỷ xong thì tin vừa nhắn khách hiện ngay ở khung chat. */
function htkHuyDon(ma, xong) {
  var ht = (HTK_MO || {}).ht || '';
  return hdyMo({ ma: ma, ht: ht, xong: function () { htkHienTinVuaGui(ht); if (xong) return xong(); } });
}
/* Đơn Tạm, khách đã chốt: bánh sang Đã đặt, khách nhận tin xác nhận kèm link thanh toán. */
async function htkChotDon(x, xong) {
  if (!(await confirmSheet('Xác nhận đơn ' + x.ma_don, 'Khách đã chốt đơn này, tổng ' + money(x.tong) + ' đ? Hệ thống chuyển bánh từ Chờ chốt sang Đã đặt ở Kiểm bánh và báo khách.', 'Xác nhận đơn'))) return;
  var htMo = (HTK_MO || {}).ht || '';
  busy(true);
  try { toast((await api(HTK_D + 'xac_nhan_don', { ma: x.name })).loi_nhan, 5000); htkHienTinVuaGui(htMo); if (xong) xong(); }
  catch (e) { toast(htkLoi(e), 6000); }
  busy(false);
}
/* Sales gửi (lại) tin Xác nhận đơn: đơn lên trước khi bật tin tự động, tin chưa tới khách, hay vừa sửa đơn. */
async function htkGuiXacNhan(x, xong) {
  var qr = htkConTra(x);
  if (!(await confirmSheet((x.xac_nhan_luc ? 'Gửi lại' : 'Gửi') + ' xác nhận đơn ' + x.ma_don,
    'Khách nhận tin có món, giờ nhận, địa chỉ, tổng tiền ' + money(x.tong) + ' đ' + (qr ? ' và link thanh toán.' : '.'), 'Gửi xác nhận'))) return;
  var htMo = (HTK_MO || {}).ht || '';
  busy(true);
  try {
    var gui = function (chac) {
      return api(HTK_D + 'gui_xac_nhan', { ma: x.name, khoa_gui: 'xn:' + x.name + ':' + (x.hkXn || (x.hkXn = htkKhoa())), ht: (HTK_MO || {}).ht || '', da_xn: x.xac_nhan_luc || '', chac: chac });
    };
    var r = await gui(0);
    if (r.hoi) {
      busy(false);
      if (!(await confirmSheet('Tin xác nhận trước chưa rõ đã tới khách', 'Xem lại khung chat với khách. Khách chưa thấy tin thì bấm Gửi lại; đã thấy thì đóng bảng này.', 'Gửi lại'))) return;
      busy(true);
      x.hkXn = htkKhoa();
      r = await gui(1);
    }
    toast(r.lap ? 'Khách vừa nhận tin xác nhận rồi, không gửi thêm.' : r.link ? 'Đã gửi xác nhận kèm link thanh toán.' : 'Đã gửi xác nhận đơn cho khách.', 4000);
    htkHienTinVuaGui(htMo);
    if (xong) xong();
  } catch (e) { toast(htkLoi(e), 5000); }
  busy(false);
}

/* v780: hội thoại -> mã đơn đang chờ mở ở chế độ Sửa đơn (thẻ Tạo đơn đọc rồi xoá). */
var HTK_SUA = {};
function htkMoSua(ht, x, sang) { HTK_SUA[ht] = x.name; sang(); }

function htkTimKhach(ht, sdt, xong) {
  htkSheetTim({
    tieuDe: 'Nối hồ sơ khách', goiY: 'Số điện thoại hoặc tên khách', dau: sdt || '',
    rong: 'Không tìm thấy khách. Gõ số điện thoại đầy đủ hơn.',
    hoi: function (q) { return q.length < 2 ? Promise.resolve([]) : api(HTK_M + 'tim_khach', { tim: q }); },
    dong: function (k) { return '<span style="flex:1;min-width:0">' + h(k.ten) + '<div style="color:#8a90a0;font-size:13px;margin-top:2px">' + h(k.sdt || 'Không có số') + '</div></span>'; },
    chon: async function (k) {
      if (!(await confirmSheet('Nối hồ sơ khách', 'Nối hội thoại này vào hồ sơ ' + k.ten + (k.sdt ? ' (' + k.sdt + ')' : '') + '?', 'Nối hồ sơ'))) return;
      try { await api(HTK_M + 'noi_khach', { ht: ht, khach: k.khach }); toast('Đã nối hồ sơ khách.'); xong(); } catch (e) { toast(htkLoi(e), 5000); }
    }
  });
}

/* ---------- Tạo đơn ---------- */

async function htkTaoDon(kb, ht, o) {
  var d, maSua = HTK_SUA[ht];
  delete HTK_SUA[ht];
  if (maSua) {
    /* Máy chủ kiểm lại vận đơn, trạng thái, công tắc: không sửa được thì báo và mở thẻ như thường.
       Ngoài chat thì dừng ở câu báo: màn đang ghi Sửa đơn mà hiện thẻ trống là lên nhầm đơn mới. */
    try { d = await api(HTK_D_SUA + 'mo_sua_don', { ma: maSua }); }
    catch (e) {
      if (o.ngoai) { if (kb.isConnected && o.con()) kb.innerHTML = '<div class="card"><div class="hk-tb loi">' + h(htkLoi(e)) + '</div></div>'; return; }
      toast(htkLoi(e), 6000);
    }
  }
  try { if (!d) d = await api(HTK_D + 'mo_tao_don', { ht: ht }); }
  catch (e) {
    if (!kb.isConnected || (o.con && !o.con())) return;
    kb.innerHTML = '<div class="card"><div class="hk-tb loi">Chưa mở được thẻ Tạo đơn: ' + h(htkLoi(e)) + '</div></div>';
    return;
  }
  if (!kb.isConnected || (o.con && !o.con())) return;
  var S2 = { ht: ht, d: d, p: d.p, ma: d.ma, tong: d.tong, thieu: null, sua: d.sua || null, pb: d.phien_ban || '', goc: htkSao(d.p) };
  if (HTK_S2) HTK_S2.dong = 1;
  HTK_S2 = S2;
  if (!S2.p.cua_hang && d.cua_hang.length === 1) S2.p.cua_hang = d.cua_hang[0].ma;
  /* v777 tự điền sau tin khách: áp phần trợ lý đã đọc (chỉ ô còn trống, chỉ một lần mỗi tin). */
  var tdi = d.tu_dien || {};
  var daAp = !htkKhoaNhap(S2) && tdi.kq ? htkApTuDien(S2, tdi.kq) : 0;
  if (!htkKhoaNhap(S2) && HTK_LAP_LAI[ht]) {
    if (htkGhepAi(S2.p, htkBoSua(HTK_LAP_LAI[ht], S2.p.sales_sua)).length) daAp = true;
    delete HTK_LAP_LAI[ht];
  }
  if (o.giao && S2.sua && +S2.p.tai_quay) { S2.p.tai_quay = 0; S2.giao = 1; }
  htkVeDon(kb, ht, S2, o);
  if (S2.giao) { var dcGiao = kb.querySelector('[data-sodc]'); if (dcGiao) dcGiao.click(); }
  if (daAp && S2.doi) S2.doi(false);
  /* Thẻ còn mở: hỏi lại mỗi 15 giây trợ lý đã đọc thêm tin khách chưa. */
  if (tdi.bat) htkHen(kb, 15000, async function () {
    if (S2.dong || htkKhoaNhap(S2)) return;
    var r = await api('vagabond.hop_thu_goi_y.ai_cho', { ht: S2.ht });
    /* Lời trả muộn: thẻ đã đóng hay đã sang hội thoại khác thì bỏ. */
    if (S2.dong || !kb.isConnected || (o.con && !o.con()) || !r || !r.kq) return;
    if (!htkApTuDien(S2, r.kq)) return;
    htkGiuTro(kb, function () { if (S2.doi) S2.doi(true); });
  }, function () { return !S2.dong && (!o.con || o.con()); });
}

/* v777: nháp đã gửi đi (đang gửi Pancake) thì không tự điền. */
/* Khoá tự điền: nháp đã lên đơn, hay thẻ đang ở chế độ Sửa đơn (v781): trợ lý không điền đè vào đơn đang sửa. */
function htkKhoaNhap(S2) { return !!(S2.sua || (S2.ma && S2.d && S2.d.trang_thai && S2.d.trang_thai !== 'Nháp')); }
/* THUẦN: bản sao sâu của nháp (chỉ dữ liệu JSON). */
function htkSao(x) { return JSON.parse(JSON.stringify(x == null ? {} : x)); }
/* THUẦN: thay nội dung nháp tại chỗ (các hàm của thẻ giữ đúng đối tượng p). */
function htkThayP(p, moi) { Object.keys(p).forEach(function (k) { delete p[k]; }); Object.keys(moi).forEach(function (k) { p[k] = moi[k]; }); }
/* v777 THUẦN: gộp ba phía khi hai máy cùng sửa một nháp. Ô máy này đã đổi so với bản đã đọc (goc) thì giữ
   của máy này; ô máy này chưa đụng thì lấy bản trên máy chủ (may). Không lấy nguyên nháp cũ đè nháp mới. */
var HTK_DAU = ['sales_sua', 'sales_chon', 'ai_bo', 'ai_dien', 'qua_da'];
/* THUẦN (Codex #716): danh sách dấu (ô Sales đã sửa, đã chọn, thay đổi đã bỏ, ô AI điền) gộp theo TỪNG phần tử:
   phần tử máy nào thêm thì giữ, máy nào bỏ thì bỏ. Không lấy nguyên mảng của một máy. */
function htkGopDau(goc, a, b) {
  goc = goc || []; a = a || []; b = b || [];
  var ra = [];
  function co(x, y) { return y.indexOf(x) >= 0; }
  goc.concat(a, b).forEach(function (x) {
    if (co(x, ra)) return;
    var giu = co(x, goc) ? (co(x, a) && co(x, b)) : (co(x, a) || co(x, b));
    if (giu) ra.push(x);
  });
  return ra;
}
function htkGop3(goc, cuaToi, may) {
  var ra = {}, ks = {};
  [goc, cuaToi, may].forEach(function (o) { Object.keys(o || {}).forEach(function (k) { ks[k] = 1; }); });
  Object.keys(ks).forEach(function (k) {
    if (HTK_DAU.indexOf(k) >= 0 && (Array.isArray(cuaToi[k]) || Array.isArray(may[k]))) { ra[k] = htkGopDau(goc[k], cuaToi[k], may[k]); return; }
    var doi = JSON.stringify(cuaToi[k]) !== JSON.stringify(goc[k]);
    var v = doi ? cuaToi[k] : may[k];
    if (v !== undefined) ra[k] = htkSao({ v: v }).v;
  });
  return ra;
}
/* v777: vẽ lại thẻ mà giữ ô đang gõ và vị trí con trỏ (tự điền tới khi Sales đang gõ ô khác). */
function htkGiuTro(kb, fn) {
  var a = document.activeElement, id = a && a.id && kb.contains(a) ? a.id : '', s = null, e = null;
  try { s = a.selectionStart; e = a.selectionEnd; } catch (x) { }
  fn();
  if (!id) return;
  var n = kb.querySelector('#' + id);
  if (!n || n === document.activeElement) return;
  try { n.focus({ preventScroll: true }); } catch (x) { try { n.focus(); } catch (y) { } }
  if (s != null) { try { n.setSelectionRange(s, e); } catch (x) { } }
}
/* v777 THUẦN: Sales đã sửa hay xoá ô nào thì máy không điền lại ô đó (giá trị rỗng, 0, Không là lựa chọn của Sales). */
function htkSuaTay(p, k) {
  p.sales_sua = p.sales_sua || [];
  if (p.sales_sua.indexOf(k) < 0) p.sales_sua.push(k);
}
/* v777 THUẦN: bỏ khỏi phần trợ lý đọc các ô Sales đã tự sửa. */
function htkBoSua(dien, sua) {
  var ra = {};
  Object.keys(dien || {}).forEach(function (k) {
    if ((sua || []).indexOf(k) >= 0) return;
    if ((k === 'ten_nhan' || k === 'sdt_nhan') && ((sua || []).indexOf('ten_nhan') >= 0 || (sua || []).indexOf('sdt_nhan') >= 0)) return;
    ra[k] = dien[k];
  });
  return ra;
}
var HTK_O_DOI = [['ten', 'Tên người đặt'], ['sdt', 'Số điện thoại'], ['ngay', 'Ngày nhận'], ['khung_gio', 'Khung giờ'], ['dia_chi', 'Địa chỉ giao'], ['ten_nhan', 'Tên người nhận'], ['sdt_nhan', 'Số người nhận'], ['loi_chuc', 'Lời chúc']];
/* v777 THUẦN: khách đổi điều đã có trong nháp (đổi ngày, 2 bánh thành 1): danh sách "cũ -> mới" để Sales áp dụng
   hoặc bỏ. Không tự ghi đè ô đã có; thay đổi Sales đã bỏ (p.ai_bo) không hiện lại. */
function htkDoiAi(p, dien, kq) {
  var ra = [], bo = p.ai_bo || [];
  dien = dien || {};
  function them(x) { if (bo.indexOf(x.k + '=' + x.moi) < 0) ra.push(x); }
  HTK_O_DOI.forEach(function (o) {
    var k = o[0], moi = dien[k], cu = p[k];
    if (k === 'dia_chi' && +p.tai_quay) return;
    if ((k === 'ten_nhan' || k === 'sdt_nhan') && +p.nguoi_nhan_la_nguoi_dat) return;
    if (moi == null || String(moi).trim() === '' || cu == null || String(cu).trim() === '') return;
    if (String(moi).trim() === String(cu).trim()) return;
    if (k === 'ten' && htkTenTran(moi) === htkTenTran(cu)) return;
    them({ k: k, nhan: o[1], cu: String(cu), moi: String(moi) });
  });
  var mon = p.mon || [];
  /* BL-01 (kiểm thử Sales 11/12): món trợ lý đọc là MỌI món khách chốt (LUAT_DIEN_DON), nên món mới trong khi
     món đang có trên nháp không còn trong danh sách là ĐỔI MÓN (đổi cỡ Full sang Mini): một dòng "Đổi món" bỏ món
     cũ, thêm món mới. Chỉ khi trợ lý nêu đủ mã mọi món; còn món chưa rõ mã thì vẫn là Thêm món như trước.
     Codex #736: máy chủ tách món chưa rõ mã khỏi dien.mon sang goi_y_mon, chua_khop; còn món như vậy thì danh
     sách không đủ, không suy ra đổi món (khách có thể vẫn giữ món cũ). */
  kq = kq || {};
  var conChuaRo = (kq.goi_y_mon || []).length || (kq.chua_khop || []).length;
  var dm = dien.mon || [], du = dm.length && !conChuaRo && dm.every(function (m) { return m && m.ma; });
  var moiDs = du ? dm.filter(function (m) { return !mon.some(function (z) { return z.ma === m.ma; }); }) : [];
  var boDs = du ? mon.filter(function (z) { return z.ma && !dm.some(function (m) { return m.ma === z.ma; }); }) : [];
  function tenSl(z) { return (z.ten || z.ma) + ' x' + z.sl; }
  if (mon.length) dm.forEach(function (m) {
    var co = mon.filter(function (z) { return z.ma === m.ma; })[0];
    if (co && +co.sl !== +m.sl) them({ k: 'mon:' + m.ma, nhan: 'Số lượng ' + (co.ten || m.ten || m.ma), cu: String(co.sl), moi: String(m.sl) });
    else if (!co && !(moiDs.length && boDs.length)) them({ k: 'mon+' + m.ma, nhan: 'Thêm món', cu: '', moi: tenSl(m), mon: m });
  });
  if (mon.length && moiDs.length && boDs.length) them({ k: 'mon~' + boDs.map(function (z) { return z.ma; }).join(',') + '>' + moiDs.map(function (m) { return m.ma; }).join(','),
    nhan: 'Đổi món', cu: boDs.map(tenSl).join(', '), moi: moiDs.map(tenSl).join(', '), bo: boDs.map(function (z) { return z.ma; }), mon_moi: moiDs });
  return ra;
}
/* THUẦN (Codex #716): đặt địa chỉ mới gõ chữ thì bỏ liên kết sổ địa chỉ, toạ độ, phường, tỉnh và phí giao đã tra
   (phí đó của nơi cũ). Một chỗ cho mọi đường AI đổi địa chỉ. */
function htkDatDiaChi(p, dc) {
  /* v1292 (anh Việt chọn 31/12/2026): địa chỉ dán vào có tên, số của người nhận khác người đặt thì chuyển sang ô người nhận.
     Cùng luật với hoi_truoc_giao_thuan.nguoi_trong_dia_chi. Sales đã tự bật Người nhận là người đặt, hay đã điền người nhận, thì giữ. */
  dc = String(dc || '').normalize('NFC');
  function so9(x) { return String(x || '').replace(/\D/g, '').slice(-9); }
  var so = null, nhieu = false, re = /(^|\D)((?:\+?84[ .-]?|0)[35789](?:[ .-]?\d){8})(?!\d)/g, m;
  while ((m = re.exec(dc))) {
    if (so9(m[2]) === so9(p.sdt)) continue;
    if (so && so9(so.so) !== so9(m[2])) nhieu = true;
    if (!so) so = { so: m[2], tu: m.index + m[1].length };
  }
  var nhan = so && /(?:^|[\s,;:(])((?:người nhận|nn)\s*:?\s*([^\d,;:\n]{2,60}?)[\s\-.(:]*(?:sđt|sdt|đt)?[\s\-.:(]*)$/i.exec(dc.slice(0, so.tu));
  var rieng = !+p.nguoi_nhan_la_nguoi_dat && (p.ten_nhan || p.sdt_nhan), chon = +p.nguoi_nhan_la_nguoi_dat && (p.sales_chon || []).indexOf('nguoi_nhan_la_nguoi_dat') >= 0;
  if (so && !nhieu && !rieng && !chon && !+p.tai_quay && (nhan || so9(p.sdt).length === 9)) {
    p.nguoi_nhan_la_nguoi_dat = 0; p.ten_nhan = nhan ? nhan[2].trim() : ''; p.sdt_nhan = '0' + so9(so.so);
    if (nhan) {
      var con = (dc.slice(0, so.tu - nhan[1].length) + dc.slice(so.tu + so.so.length).replace(/^[\s,;.)\-]+/, '')).replace(/[\s,;(\-]+$/, '').trim();
      if (con.length >= 8) dc = con;
    }
  }
  p.dia_chi = dc; p.ma_dia_chi = ''; p.ten_dc = ''; p.lat = null; p.lng = null; p.phuong = ''; p.tinh = ''; p.dia_chi_cu = '';
  p.phi_giao = 0; p.phi_nguon = '';
}
/* v1292 THUẦN: gắn thẻ Quà tặng thì tự mở ô người nhận; bỏ thẻ mà chưa điền gì thì đóng lại. Sales đã tự bấm công tắc thì không đụng. */
function htkMoNhanQua(p, bat) {
  if (+p.tai_quay || (p.sales_chon || []).indexOf('nguoi_nhan_la_nguoi_dat') >= 0) return;
  if (bat) p.nguoi_nhan_la_nguoi_dat = 0;
  else if (!p.ten_nhan && !p.sdt_nhan) p.nguoi_nhan_la_nguoi_dat = 1;
}
/* v777 THUẦN: Sales bấm Áp dụng một thay đổi. Ô đổi theo trợ lý thì viền xanh "AI điền, kiểm lại". */
function htkApDoi(p, x) {
  if (x.k.indexOf('mon:') === 0) {
    var ma = x.k.slice(4), co = (p.mon || []).filter(function (z) { return z.ma === ma; })[0];
    if (co) co.sl = Math.max(1, Math.min(99, +x.moi || 1));
  } else if (x.k.indexOf('mon+') === 0) {
    htkThemMonGoiY(p, x.mon, x.mon.sl);
  } else if (x.k.indexOf('mon~') === 0) {
    /* BL-01: đổi món thay món cũ, không cộng thêm. */
    p.mon = (p.mon || []).filter(function (z) { return (x.bo || []).indexOf(z.ma) < 0; });
    (x.mon_moi || []).forEach(function (m) { htkThemMonGoiY(p, m, m.sl); });
  } else if (x.k === 'dia_chi') htkDatDiaChi(p, x.moi);
  else p[x.k] = x.moi;
  var o = x.k.indexOf('mon') === 0 ? 'mon' : x.k;
  p.ai_dien = p.ai_dien || [];
  if (p.ai_dien.indexOf(o) < 0) p.ai_dien.push(o);
}
/* v777: áp phần trợ lý đọc sau tin khách vào nháp đang mở. Mỗi tin mốc chỉ điền ô trống MỘT lần (p.ai_tin);
   khung "Khách vừa đổi" tính lại mỗi lần. Trả true khi có gì đổi (cần vẽ lại và lưu). */
function htkApTuDien(S2, kq) {
  var p = S2.p, thay = false;
  if (kq.tin && kq.tin !== p.ai_tin) {
    var da = htkGhepAi(p, htkBoSua(kq.dien, p.sales_sua));
    p.ai_tin = kq.tin;
    var gy = htkLocGoiY(kq.goi_y_mon, p);
    /* BL-08 (kiểm thử Sales 11/12): tin mới thay hẳn gợi ý món cũ, kể cả khi tin mới không gợi ý món nào. */
    S2.goi_y_mon = gy;
    thay = true;
  }
  var doi = htkDoiAi(p, kq.dien, kq);
  if (JSON.stringify(doi) !== JSON.stringify(S2.doi_ai || [])) { S2.doi_ai = doi; thay = true; }
  return thay;
}

function htkVeDon(kb, ht, S2, o) {
  /* v1060: kênh của đơn đang soạn nằm ở S2.ht, đổi được khi Sales đổi kênh trả lời; dưới đây không dùng ht chụp lúc mở thẻ. */
  if (S2.ht === undefined) S2.ht = ht;
  var d = S2.d, p = S2.p, x = d.ht;
  /* Lượt mở thẻ này còn hiệu lực: mọi lời trả muộn (sau await) và mọi lần sửa đều kiểm trước
     khi đụng nháp hay vẽ lại. */
  function song() { return !S2.dong && kb.isConnected; }
  var khoa = S2.ma && d.trang_thai !== 'Nháp';
  function ct(ten, on, dis) { return '<button class="hk-ct' + (on ? ' on' : '') + '" role="switch" aria-checked="' + (on ? 'true' : 'false') + '" data-ct="' + ten + '"' + (dis ? ' disabled' : '') + '><i></i></button>'; }
  function o1(ten, nhan, gt, kieu, them) {
    /* Ghi chú đơn web nhiều dòng: ô một dòng sẽ nuốt mất chỗ xuống dòng khi sửa. */
    if (String(gt == null ? '' : gt).indexOf('\n') >= 0) return '<div class="hk-o"><label for="hk_' + ten + '">' + nhan + '</label><textarea id="hk_' + ten + '" data-o="' + ten + '" rows="4">' + h(gt) + '</textarea></div>';
    return '<div class="hk-o"><label for="hk_' + ten + '">' + nhan + '</label><input id="hk_' + ten + '" data-o="' + ten + '" type="' + (kieu || 'text') + '" value="' + h(gt == null ? '' : gt) + '"' + (them || '') + '></div>';
  }
  var ch = d.cua_hang.filter(function (c) { return c.ma === p.cua_hang; })[0];
  var html = '';
  /* goc: đơn không lên từ thẻ này (web, đơn tặng): không có Sales chốt, cách trả, thẻ ghi chú để sửa. */
  var sua = S2.sua, goc = !!(sua && sua.don_goc);
  if (sua) {
    html += '<div class="card hk-suaw"><div class="hk-g"><div class="hk-am">' + htkIc('pencil', 22) + '</div><div class="g"><b>Đang sửa đơn ' + h(sua.ma_don) + '</b><span>' +
      (sua.trong_erp ? 'Đơn trong ERP' : 'Đơn cũ') + ', tổng hiện tại ' + money(sua.tong_cu) + ' đ. Sửa xong bấm Cập nhật đơn; giữ nguyên mã đơn, không tạo đơn mới.</span></div>' +
      htkTt('va', 'Đang sửa') + '</div></div>';
  }
  if (khoa) {
    html += '<div class="card"><div class="hk-tb"><b>Bản nháp đang gửi dở.</b> Bấm Kiểm lại đơn: hệ thống tìm đơn trong sổ đơn trước, không tạo đơn thứ hai.</div></div>';
  }
  if (!sua && (d.da_len || []).length) html += '<div data-khoidon></div>';
  if (d.ai && !khoa && !sua) {
    var nAi = (p.ai_dien || []).length;
    html += '<div class="card"><div class="hk-g bam" data-dienai><div class="hk-am">' + htkIc('sparkles', 22) + '</div><div class="g"><b>Điền từ chat</b><span>' +
      (S2.dang_ai ? 'Trợ lý đang đọc hội thoại...' : 'Trợ lý đọc hội thoại, điền các ô còn trống. Ô trợ lý điền có viền xanh để kiểm lại.') + '</span></div><span class="mt">' + htkIc('chevron-right', 20) + '</span></div>' +
      (nAi ? '<div class="hk-g"><div class="g"><b>Trợ lý đã điền ' + nAi + ' ô</b><span>Kiểm từng ô viền xanh. Sửa ô nào thì viền ô đó tắt.</span></div><button class="hk-nb" data-daikiem>Đã kiểm</button></div>' : '') +
      '</div>';
  }
  /* v777: khách đổi điều đã có trong nháp: Sales áp dụng hay bỏ từng dòng, máy không tự đè. */
  if ((S2.doi_ai || []).length && !khoa) {
    html += '<div class="card hk-doi"><div class="hk-g"><div class="hk-am">' + htkIc('sparkles', 22) + '</div><div class="g"><b>Khách vừa đổi thông tin</b><span>Trợ lý đọc từ chat. Kiểm rồi Áp dụng hoặc Bỏ từng dòng.</span></div></div>' +
      S2.doi_ai.map(function (x, i) {
        var cu = x.k === 'ngay' ? htkNgayVn(x.cu) : x.cu, moi = x.k === 'ngay' ? htkNgayVn(x.moi) : x.moi;
        return '<div class="hk-g"><div class="g"><b>' + h(x.nhan) + '</b><p class="dm">' + (cu ? '<del class="cu">' + h(cu) + '</del> thành ' : '') + h(moi) + '</p></div>' +
          '<div class="nu"><button class="hk-nb" data-apdoi="' + i + '">Áp dụng</button><button class="hk-nb d" data-bodoi="' + i + '">Bỏ</button></div></div>';
      }).join('') + '</div>';
  }
  html += '<div class="sec">Khách hàng</div><div class="card">' +
    (o.ngoai ? '<div class="hk-g">' + htkAv({ ten_hien: p.ten || '?', kenh: x.kenh, anh_dai_dien: x.anh }, 40) + '<div class="g"><b>' + h(p.ten || 'Khách mới') + '</b><span>' + (x.khach ? 'Số điện thoại này đã có hồ sơ khách' : p.sdt ? 'Số điện thoại này chưa có hồ sơ khách' : 'Gõ số điện thoại, hệ thống tự tìm hồ sơ khách') + '</span></div>' +
      htkTt(x.khach ? 'xa' : 'va', x.khach ? 'Khách cũ' : 'Khách mới') + '</div>' : '<div class="hk-g">' + htkAv({ ten_hien: x.ten_kenh_khach || p.ten, kenh: x.kenh, anh_dai_dien: x.anh }, 40) + '<div class="g"><b>' + h(x.ten_kenh_khach || 'Khách ' + x.ten_kenh) + '</b><span>Tên ' + h(x.ten_kenh) + (x.khach ? ', đã nối hồ sơ khách' : ', chưa nối hồ sơ khách') + '</span></div>' +
    htkTt(x.khach ? 'xa' : 'va', x.khach ? 'Đã nối hồ sơ' : 'Chưa nối') + '</div>') +
    '<div class="hk-o2">' + o1('ten', 'Tên người đặt', p.ten) + o1('sdt', 'Số điện thoại', p.sdt, 'tel', ' inputmode="tel"') + '</div>' + (S2.ht && !khoa && !sua ? htkHangGoi(d, p) : '') + '</div>';
  html += '<div class="sec">Nhận bánh</div><div class="card"><div class="hk-wrap">' +
    '<button class="chip' + (!+p.tai_quay ? ' on' : '') + '" data-quay="0">' + htkIc('truck', 16) + 'Giao tận nơi</button>' +
    '<button class="chip' + (+p.tai_quay ? ' on' : '') + '" data-quay="1">' + htkIc('store', 16) + 'Nhận tại quầy</button></div>' +
    '<div class="hk-g bam" data-cuahang><div class="hk-am">' + htkIc('store', 22) + '</div><div class="g"><b>' + h(ch ? htkTenCh(ch, +p.tai_quay) : 'Chọn cửa hàng') + '</b><span>' +
    (+p.tai_quay ? 'Khách tới lấy ở cửa hàng này' : 'Cửa hàng làm bánh, phí giao tính từ đây') + '</span></div><span class="mt">' + htkIc('chevron-right', 20) + '</span></div>';
  if (!+p.tai_quay) {
    html += '<div class="hk-g bam" data-sodc><div class="hk-am">' + htkIc('map-pin', 22) + '</div><div class="g"><b>' + h(p.dia_chi ? (p.ten_dc || 'Địa chỉ giao') : 'Chọn hoặc nhập địa chỉ giao') + '</b><span>' +
      h(p.dia_chi || (x.khach ? 'Mở sổ địa chỉ của khách' : o.ngoai ? 'Nhập địa chỉ giao' : 'Nhập địa chỉ (nối hồ sơ khách để lưu sổ địa chỉ)')) + '</span>' +
      (p.dia_chi ? '<span>' + (p.phuong ? 'Phường: ' + h(p.phuong) + (p.tinh ? ', ' + h(p.tinh) : '') : 'Chưa có phường: bấm để chọn từ gợi ý') + '</span>' : '') +
      '</div><span class="mt">' + htkIc('chevron-right', 20) + '</span></div>' +
      '<div class="hk-g"><div class="g"><b>Người nhận là người đặt</b><span>' + (+p.nguoi_nhan_la_nguoi_dat ? 'Giao cho chính người đặt' : 'Đang tắt: người nhận riêng') + '</span></div>' + ct('nguoi_nhan_la_nguoi_dat', +p.nguoi_nhan_la_nguoi_dat) + '</div>' +
      (+p.nguoi_nhan_la_nguoi_dat ? '' : '<div class="hk-o2">' + o1('ten_nhan', 'Tên người nhận', p.ten_nhan) + o1('sdt_nhan', 'Số người nhận', p.sdt_nhan, 'tel', ' inputmode="tel"') + '</div>');
  }
  html += '</div>';
  /* Đơn web, đơn tặng (goc) và phiếu đặt ERP cũ không đổi được tiền giảm nên không thêm combo. */
  var coCombo = !goc && !(sua && sua.giu_giam);
  html += '<div class="sec">Món</div><div class="card">' + (p.mon || []).map(function (m, i) {
    if (+m.qua_may) return '';
    return '<div class="hk-g">' + anhMon(m.anh) + '<div class="g"><b>' + h(m.ten) + '</b><span data-giamon="' + i + '">' + (+m.qua ? 'Quà tặng' : htkGiaMon(m) + (+m.giam ? ' · đã giảm ' + money(m.giam) + ' đ' : '')) + '</span></div>' +
      '<div class="hk-sl"><button data-bot="' + i + '" aria-label="Bớt">−</button><b>' + m.sl + '</b><button data-them="' + i + '" aria-label="Thêm">+</button></div></div>';
  }).join('') + htkComboHtml(p.combo, khoa || (sua && sua.giu_giam)) + '<div class="hk-quaw">' + htkQuaTangHtml(S2.quaTang, p.mon) + '</div>' + htkDiaNia(d.dia_nia, p.mon) + htkGoiYMon(S2.goi_y_mon) + '<div class="hk-g bam" data-themmon><div class="hk-am" style="background:transparent;border:1px dashed #AEB4B8">' + htkIc('plus', 18) + '</div><div class="g"><b>' + (coCombo ? 'Thêm món, combo' : 'Thêm món') + '</b><span>Tìm theo tên, có ảnh và giá niêm yết</span></div></div></div>';
  var homNay = new Date(); var minNgay = homNay.getFullYear() + '-' + ('0' + (homNay.getMonth() + 1)).slice(-2) + '-' + ('0' + homNay.getDate()).slice(-2);
  html += '<div class="sec">Ngày giờ nhận</div><div class="card">' + o1('ngay', 'Ngày nhận', p.ngay, 'date', ' min="' + minNgay + '"') +
    '<div class="hk-wrap">' + (d.khung_gio || []).map(function (k) { return '<button class="chip' + (p.khung_gio === k ? ' on' : '') + '" data-khung="' + h(k) + '">' + h(k) + '</button>'; }).join('') + '</div></div>';
  var tang = !goc && p.thanh_toan === 'hang_tang';
  /* Đơn Tạm lưu được khi chưa chọn cách trả, chưa đủ lý do tặng: mở sửa thì điền tiếp được (Codex #1347). */
  var khoaTra = !!sua && !(+sua.tam && !sua.tt_cu);
  html += '<div class="sec">Thanh toán</div><div class="card">' + (goc ? '<div class="hk-g"><div class="g"><b>Khách đã trả ' + money(sua.da_tra) + ' đ</b><span>Ghi thêm tiền, gửi mã QR: mở đơn ở màn Đơn hàng Madeleine.</span></div></div>' : '<div class="hk-wrap">' + d.thanh_toan.map(function (t) {
    return '<button class="chip' + (p.thanh_toan === t.ma ? ' on' : '') + '" data-tt="' + t.ma + '"' + (t.dung && !khoaTra ? '' : ' disabled title="' + (khoaTra ? (+sua.trong_erp ? 'Đổi ở màn Đơn hàng Madeleine, mục Thanh toán' : 'Không đổi cách trả khi sửa đơn') : 'Chưa mở') + '"') + '>' + h(t.ten) + '</button>';
  }).join('') + '</div><div class="hk-nh">' + h((d.thanh_toan.filter(function (t) { return t.ma === p.thanh_toan; })[0] || {}).giai_thich || 'Chọn cách khách trả tiền.') +
    /* v751: Thẻ qua link mở cho đơn lên thẳng ERP (OnePay ghi sổ phiếu thu ngay khi khách trả). */
    (d.the_dung ? (p.thanh_toan === 'the' ? ' Khách trả xong, đơn tự ghi đã trả và ghi đúng cách khách đã trả.' : '') : ' Thẻ qua link đang tắt: bật ở Cài đặt lõi và API, mục Thanh toán thẻ OnePay.') +
    (khoaTra && +sua.trong_erp && !tang ? ' Lên nhầm cách trả thì mở đơn ở màn Đơn hàng Madeleine, mục Thanh toán, bấm Đổi.' : '') + '</div>' + (tang ? htkTangHtml(d.tang, p, S2, !!sua && !+sua.tam) : ''));
  if (!+p.tai_quay) {
    html += '<div class="hk-g"><div class="hk-am">' + htkIc('truck', 22) + '</div><div class="g"><b>Phí giao ' + money(p.phi_giao) + ' đ</b><span>' + h(p.phi_nguon || 'Nhập tay hoặc bấm Tra phí') + '</span></div>' +
      '<button class="hk-nb" data-traphi>' + htkIc('refresh-cw', 16) + 'Tra phí</button></div>' +
      o1('phi_giao', 'Phí giao (đ)', p.phi_giao || '', 'text', ' data-oso="tien" inputmode="numeric"') +
      '<div class="hk-g"><div class="g"><b>Miễn phí giao hàng</b><span>The Vagabond chịu phí, khách không trả</span></div>' + ct('mien_phi', +p.mien_phi) + '</div>' +
      '<div class="hk-nh" data-phisi style="color:#b42318;font-weight:700' + (S2.nhacPhiSi ? '' : ';display:none') + '">' + h(S2.nhacPhiSi || '') + '</div>';
  }
  if (!tang) html += o1('giam', 'Giảm giá (đ)', p.giam || '', 'text', ' data-oso="tien" inputmode="numeric"' + (sua && sua.giu_giam ? ' disabled' : '')) +
    (sua && sua.giu_giam ? '<div class="hk-nh">Đơn ERP giữ giảm giá khi sửa. Cần đổi giảm giá thì huỷ đơn, lên đơn mới.</div>' : '') +
    (+p.giam ? o1('ly_do_giam', 'Lý do giảm (bắt buộc)', p.ly_do_giam) : '');
  html += (goc || tang ? '' : '<div class="hk-g"><div class="g"><b>Điểm Club của khách: ' + money(d.diem_club) + '</b><span>Khách tự dùng điểm trên link của đơn, Sales không phải trừ.</span></div></div>') +
    '<div class="hk-g"><div class="g"><b>Xuất hoá đơn VAT</b><span>Có mã số thuế thì bấm Tra để điền sẵn tên công ty</span></div>' + ct('vat', +p.vat) + '</div>';
  if (+p.vat) {
    var ctyDs = d.cong_ty || [];
    if (ctyDs.length > 1 || (ctyDs.length && !htkCungCty(ctyDs[0], p))) html += ctyDs.slice(0, 5).map(function (c, i) {
      var on = htkCungCty(c, p);
      return '<div class="hk-g bam" data-laycty="' + i + '" role="button" tabindex="0" data-phim="1"><div class="g"><b>' + h(c.ten_cty || c.mst) + '</b><span>' + (c.mst ? 'MST ' + h(c.mst) : 'Không có mã số thuế') + (+c.so_lan ? ' · đã xuất ' + c.so_lan + ' lần' : '') + '</span></div>' + (on ? htkTt('xa', 'Đang chọn') : htkTt('vi', 'Dùng')) + '</div>';
    }).join('');
    html += '<div class="hk-o" style="display:flex;gap:8px;align-items:flex-end"><div style="flex:1"><label for="hk_mst">Mã số thuế</label><input id="hk_mst" data-o="mst" data-khong-ngan="mã số thuế" inputmode="numeric" value="' + h(p.mst || '') + '"></div>' +
      '<button class="hk-nb" data-tramst style="flex:none">Tra</button></div>' +
      '<div class="hk-nh">' + XHD_NHAC_MST + '</div>' +
      o1('ten_cty', 'Tên công ty', p.ten_cty) + o1('dia_chi_cty', 'Địa chỉ công ty', p.dia_chi_cty) + o1('email_hd', 'Email nhận hoá đơn', p.email_hd, 'email');
  }
  html += '</div>';
  var sl = (d.sales || []).filter(function (s) { return s.ma === p.sales; })[0];
  html += '<div class="sec">Thông tin khác</div><div class="card">' +
    (goc ? '' : '<div class="hk-g bam" data-chonsales>' + htkAv({ ten_hien: sl ? sl.ten : '?' }, 40) + '<div class="g"><b>Sales chốt đơn: ' + h(sl ? sl.ten : 'chưa chọn') + '</b><span>Người nhận hoa hồng của đơn. Mặc định người đang ' + (o.ngoai ? 'lên đơn' : 'trả lời') + '.</span></div><span class="mt">' + htkIc('chevron-right', 20) + '</span></div>') +
    '<div class="hk-kv"><span>Nguồn đơn</span><b>' + h(x.nguon || '') + '</b></div>' +
    o1('loi_chuc', 'Lời chúc in trên cờ', p.loi_chuc) + o1('ghi_chu', 'Ghi chú nội bộ', p.ghi_chu) +
    (goc ? '' : '<div class="hk-wrap">' + ['Quà tặng', 'Khách quen', 'Giao gấp'].concat((p.the || []).filter(function (t) { return ['Quà tặng', 'Khách quen', 'Giao gấp'].indexOf(t) < 0; })).map(function (t) {
      return '<button class="chip' + ((p.the || []).indexOf(t) >= 0 ? ' on' : '') + '" data-the="' + h(t) + '">' + htkIc('tag', 14) + h(t) + '</button>';
    }).join('') + '<button class="chip" data-themthe>' + htkIc('plus', 14) + 'Thêm thẻ</button></div><div class="hk-nh">' + (d.erp || o.ngoai ? 'Thẻ ghi vào ghi chú của đơn.' : 'Thẻ ghi vào ghi chú đơn trên Pancake.') + '</div>') + '</div>';
  html += '<div class="card hk-tongw"></div>';
  vgbVeGiuO(kb, html);
  htkVeTong(kb, S2);
  htkDanhDau(kb, S2);
  if (S2.oThieu == null && !khoa) {
    api(HTK_D + 'xem_tong', { du_lieu: JSON.stringify(p), ma_sua: sua ? sua.ma : '', ht: S2.ht || '' }).then(function (r) {
      if (!song() || S2.oThieu != null) return;
      S2.tong = r.tong; S2.thieu = (r.loi || []).concat(r.thieu || []); S2.oThieu = htkOThieu(r);
      htkGiaTuMay(kb, p, r); htkComboTuMay(kb, p, r); veQua(r); htkVePhiSi(kb, S2, r); htkVeTong(kb, S2); htkDanhDau(kb, S2);
    }).catch(function () { });
  }
  if (khoa) kb.querySelectorAll('input,button.chip,.hk-sl button,.hk-ct').forEach(function (e) { e.disabled = true; });

  function veQua(r) {
    S2.quaTang = r.qua_tang;
    if (htkDoiMonQua(p, r.qua_doi, r.qua_lai, r.mon)) return doi(true);
    var w = kb.querySelector('.hk-quaw');
    if (w) { w.innerHTML = htkQuaTangHtml(S2.quaTang, p.mon); ganBoQua(); }
  }
  function ganBoQua() {
    if (khoa) return;
    kb.querySelectorAll('[data-boqua]').forEach(function (b) {
      b.onclick = function () {
        p.mon.splice(+b.dataset.boqua, 1);
        htkBoAi(p, 'mon'); htkSuaTay(p, 'mon');
        doi(true);
      };
    });
  }

  var hen = null;
  function doi(ve) {
    if (!song()) return;
    clearTimeout(hen);
    if (ve) htkVeDon(kb, S2.ht, S2, o);
    hen = setTimeout(async function () {
      try {
        var r = await api(HTK_D + 'xem_tong', { du_lieu: JSON.stringify(p), ma_sua: sua ? sua.ma : '', ht: S2.ht || '' });
        if (!song()) return;
        S2.tong = r.tong; S2.thieu = (r.loi || []).concat(r.thieu || []); S2.oThieu = htkOThieu(r);
        if (kb.isConnected) { htkGiaTuMay(kb, p, r); htkComboTuMay(kb, p, r); veQua(r); htkVePhiSi(kb, S2, r); htkVeTong(kb, S2); htkDanhDau(kb, S2); } else { S2.quaTang = r.qua_tang; if (htkDoiMonQua(p, r.qua_doi, r.qua_lai, r.mon)) doi(false); }
      } catch (e) { }
    }, 350);
    /* Tự lưu nháp lên máy chủ 1,5 giây sau lần sửa cuối, kể cả khi thẻ đã đóng; rời màn
       trước lúc đó thì htkXaNhap lưu ngay. Mở lại vẫn còn đúng đơn đang soạn. */
    clearTimeout(S2.henLuu);
    /* v780: chế độ Sửa đơn không lưu nháp; chỉ bấm Cập nhật đơn mới ghi. */
    if (!khoa && !sua) { HTK_NHAP = { ht: S2.ht, S2: S2 }; S2.henLuu = setTimeout(htkXaNhap, 1500); }
  }
  S2.doi = doi;
  S2.veLai = function () { if (song()) htkGiuTro(kb, function () { htkVeDon(kb, S2.ht, S2, o); }); };
  kb.querySelectorAll('[data-apdoi],[data-bodoi]').forEach(function (b) {
    b.onclick = function () {
      var ap = b.dataset.apdoi !== undefined, i = +(ap ? b.dataset.apdoi : b.dataset.bodoi), x = (S2.doi_ai || [])[i];
      if (!x) return;
      if (ap) htkApDoi(p, x);
      else { p.ai_bo = (p.ai_bo || []).concat([x.k + '=' + x.moi]).slice(-30); }
      S2.doi_ai.splice(i, 1);
      doi(true);
    };
  });
  kb.querySelectorAll('[data-o]').forEach(function (inp) {
    inp.onchange = inp.oninput = function () {
      var k = inp.dataset.o, v = inp.value;
      htkSuaTay(p, k);
      if (htkBoAi(p, k)) { var w = inp.closest('.hk-o'); if (w) { w.classList.remove('hk-ai'); var c = w.querySelector('.hk-aic'); if (c) c.remove(); } }
      if (k === 'phi_giao' || k === 'giam') {
        var so = parseInt(String(v).replace(/\D/g, ''), 10) || 0;
        var coLyDo = !!+p.giam;
        p[k] = so;
        if (k === 'phi_giao') p.phi_nguon = so ? 'Nhập tay' : '';
        if (k === 'giam' && (!!so) !== coLyDo && inp.type) { doi(true); return; }
      } else p[k] = v;
      doi(false);
    };
  });
  kb.querySelectorAll('[data-goi]').forEach(function (b) {
    b.onclick = async function () {
      b.disabled = true;
      try {
        var r = await api('vagabond.tin_tu_dong.luu_xung_ho', { ht: S2.ht, xung: b.dataset.goi });
        htkNhoXung(S2.ht, r);
        if (song()) S2.nhanGoi(r.goi);
      } catch (e) { b.disabled = false; toast(htkLoi(e), 5000); }
    };
  });
  S2.nhanGoi = function (g) { if (!g || khoa || sua) return; htkNhanGoi(d, p, g); htkGiuTro(kb, function () { doi(true); }); };
  var dt = kb.querySelector('[data-dungten]');
  if (dt) dt.onclick = function () { p.ten = p.ten_may = d.goi.ten; p.ten_tu = d.goi.tu; p.sales_sua = (p.sales_sua || []).filter(function (k) { return k !== 'ten'; }); htkBoAi(p, 'ten'); doi(true); };
  kb.querySelectorAll('[data-ct]').forEach(function (b) {
    b.onclick = function () { var k = b.dataset.ct; p[k] = +p[k] ? 0 : 1; htkSalesChon(p, k);
      /* v1059: bật Xuất hoá đơn mà chưa có mã số thuế thì điền công ty khách hay dùng. */
      if (k === 'vat' && +p.vat && !p.mst && !p.ten_cty && (d.cong_ty || []).length) htkLayCongTy(p, d.cong_ty[0]);
      doi(true); };
  });
  kb.querySelectorAll('[data-laycty]').forEach(function (b) {
    b.onclick = function () { if (khoa) return; htkLayCongTy(p, d.cong_ty[+b.dataset.laycty]); doi(true); };
  });
  kb.querySelectorAll('[data-quay]').forEach(function (b) { b.onclick = function () { p.tai_quay = +b.dataset.quay; htkBoAi(p, 'tai_quay'); htkSalesChon(p, 'tai_quay'); doi(true); }; });
  kb.querySelectorAll('[data-khung]').forEach(function (b) { b.onclick = function () { p.khung_gio = b.dataset.khung; htkBoAi(p, 'khung_gio'); htkSuaTay(p, 'khung_gio'); doi(true); }; });
  kb.querySelectorAll('[data-tt]').forEach(function (b) { b.onclick = function () { if (!b.disabled) { p.thanh_toan = b.dataset.tt; if (p.thanh_toan === 'hang_tang') { p.giam = 0; p.ly_do_giam = ''; } else { p.tang_ma = p.tang_them = ''; S2.tangLoai = ''; } doi(true); } }; });
  kb.querySelectorAll('[data-tangloai]').forEach(function (b) { b.onclick = function () {
    var r = htkTangLyDo(d.tang, p.tang_ma);
    if (khoa || (r ? r.loai : S2.tangLoai) === b.dataset.tangloai) return;
    S2.tangLoai = b.dataset.tangloai;
    var ds = htkTangCua(d.tang, S2.tangLoai);
    htkTangChon(d.tang, p, ds.length === 1 ? ds[0].ma : ''); doi(true);
  }; });
  kb.querySelectorAll('[data-tangma]').forEach(function (b) { b.onclick = function () { if (khoa) return; htkTangChon(d.tang, p, b.dataset.tangma); doi(true); }; });
  kb.querySelectorAll('[data-the]').forEach(function (b) {
    b.onclick = function () {
      p.the = p.the || [];
      var i = p.the.indexOf(b.dataset.the);
      if (i >= 0) p.the.splice(i, 1); else p.the.push(b.dataset.the);
      if (b.dataset.the === 'Quà tặng') htkMoNhanQua(p, i < 0);
      doi(true);
    };
  });
  var tt = kb.querySelector('[data-themthe]');
  if (tt) tt.onclick = async function () {
    var v = await promptSheet('Thêm thẻ cho đơn', 'Ví dụ: Quà doanh nghiệp');
    if (v && song()) { p.the = p.the || []; if (p.the.indexOf(v.slice(0, 40)) < 0) p.the.push(v.slice(0, 40)); doi(true); }
  };
  kb.querySelectorAll('[data-bot],[data-them]').forEach(function (b) {
    b.onclick = function () {
      var i = +(b.dataset.bot !== undefined ? b.dataset.bot : b.dataset.them);
      p.mon[i].sl = Math.max(0, (+p.mon[i].sl || 0) + (b.dataset.bot !== undefined ? -1 : 1));
      htkBoAi(p, 'mon'); htkSuaTay(p, 'mon');
      if (!p.mon[i].sl) p.mon.splice(i, 1);
      doi(true);
    };
  });
  kb.querySelectorAll('[data-goiy]').forEach(function (b) {
    if (khoa) return;
    b.onclick = function () {
      var ij = String(b.dataset.goiy).split(':'), g = (S2.goi_y_mon || [])[+ij[0]], m = g && g.ds[+ij[1]];
      if (!m) return;
      htkThemMonGoiY(p, m, g.sl);
      S2.goi_y_mon.splice(+ij[0], 1);
      doi(true);
    };
  });
  ganBoQua();
  kb.querySelectorAll('[data-bocombo]').forEach(function (b) {
    if (khoa) return;
    b.onclick = function () {
      htkBoCombo(p, +b.dataset.bocombo);
      htkBoAi(p, 'mon'); htkSuaTay(p, 'mon');
      doi(true);
    };
  });
  kb.querySelectorAll('[data-diania]').forEach(function (b) {
    if (khoa) return;
    b.onclick = function () {
      p.mon = htkDatDiaNia(d.dia_nia, p.mon, +b.dataset.diania);
      htkBoAi(p, 'mon'); htkSuaTay(p, 'mon');
      doi(true);
    };
  });
  var tm = kb.querySelector('[data-themmon]');
  if (tm && !khoa) tm.onclick = function () {
    htkSheetTim({
      tieuDe: coCombo ? 'Thêm món, combo' : 'Thêm món', goiY: coCombo ? 'Tìm món, combo theo tên' : 'Tìm món theo tên',
      hoi: function (q) { return api(HTK_D + 'tim_mon', { tim: q, combo: coCombo ? 1 : 0 }); },
      dong: function (m) { return +m.combo ? htkComboDong(m) : anhMon(m.anh) + '<span style="flex:1;min-width:0">' + h(m.ten) + '<div style="color:#5f6672;font-size:13px;margin-top:2px">' + htkGiaMon(m) + '</div></span>'; },
      chon: function (m) {
        if (+m.combo) {
          posSheetChonCombo(m, function (chon) {
            if (!song()) return;
            htkThemCombo(p, m, chon);
            htkBoAi(p, 'mon'); htkSuaTay(p, 'mon');
            doi(true);
          }, 'đơn');
          return;
        }
        p.mon = p.mon || [];
        var co = p.mon.filter(function (z) { return z.ma === m.ma && !+z.qua; })[0];
        if (co) co.sl = (+co.sl || 0) + 1; else p.mon.push({ ma: m.ma, sl: 1, ten: m.ten, gia: m.gia, anh: m.anh });
        htkBoAi(p, 'mon'); htkSuaTay(p, 'mon');
        doi(true);
      }
    });
  };
  var chs = kb.querySelector('[data-cuahang]');
  if (chs && !khoa) chs.onclick = function () {
    if (!d.cua_hang.length) { toast('Chưa có cửa hàng nào đang nhận đơn. Báo quản trị hệ thống.'); return; }
    sheet(+p.tai_quay ? 'Khách nhận ở cửa hàng' : 'Cửa hàng làm và giao bánh', d.cua_hang.map(function (c) {
      return { label: htkTenCh(c, +p.tai_quay), phu: (+p.tai_quay ? '' : 'Phí giao tính từ: ') + (c.dia_chi || 'cửa hàng đang nhận đơn'), value: c.ma };
    }), p.cua_hang, function (it) { if (!song()) return; p.cua_hang = it.value; doi(true); });
  };
  var sdc = kb.querySelector('[data-sodc]'); if (sdc && !khoa) sdc.onclick = function () { htkSoDiaChi(x.khach, p, function () { htkBoAi(p, 'dia_chi'); htkSuaTay(p, 'dia_chi'); doi(true);
    if (S2.giao && p.dia_chi) { var tuTra = kb.querySelector('[data-traphi]'); if (tuTra) tuTra.click(); } }); };
  var dai = kb.querySelector('[data-dienai]');
  if (dai && !khoa) dai.onclick = async function () {
    /* Cờ đang hỏi nằm trên lượt mở thẻ (S2), không trên nút: Sales chọn khung giờ, cách nhận khi đang chờ
       thì thẻ vẽ lại nút mới, bấm tiếp vẫn không gọi thêm lượt (Codex #691). */
    if (S2.dang_ai) return;
    S2.dang_ai = 1;
    function chuNut(c) { var n = kb.querySelector('[data-dienai]'), g0 = n ? n.querySelector('.g') : null, sp = g0 ? g0.querySelector('span') : null; if (sp) sp.textContent = c; }
    var cu = 'Trợ lý đọc hội thoại, điền các ô còn trống. Ô trợ lý điền có viền xanh để kiểm lại.';
    chuNut('Trợ lý đang đọc hội thoại...');
    try {
      var r = await api(HTK_D + 'dien_tu_chat', { ht: S2.ht });
      S2.dang_ai = 0;
      /* Lời trả tới muộn: Sales đã rời thẻ hay mở hội thoại khác thì bỏ, không điền nhầm nháp. */
      if (!song()) return;
      var da = htkGhepAi(p, r.dien || {});
      S2.goi_y_mon = htkLocGoiY(r.goi_y_mon, p);
      var chua = (r.chua_khop || []).length ? ' Món chưa khớp: ' + r.chua_khop.join(', ') + '. Thêm bằng nút Thêm món.' : '';
      if (S2.goi_y_mon.length) chua += ' Khách nhắc món chưa rõ loại: chọn ở mục Món.';
      toast((da.length ? 'Trợ lý đã điền ' + da.length + ' ô. Kiểm các ô viền xanh trước khi Tạo đơn.' : 'Trợ lý không thấy thêm thông tin cho các ô còn trống.') + chua, 6000);
      doi(true);
    } catch (e) {
      S2.dang_ai = 0;
      if (song()) { toast(htkLoi(e), 6000); chuNut(cu); }
    }
  };
  var dk = kb.querySelector('[data-daikiem]');
  if (dk && !khoa) dk.onclick = function () { p.ai_dien = []; doi(true); };
  var cs = kb.querySelector('[data-chonsales]');
  if (cs && !khoa) cs.onclick = function () {
    sheet('Sales chốt đơn', (d.sales || []).map(function (s) { return { label: s.ten, phu: 'Nhận hoa hồng của đơn này', value: s.ma }; }), p.sales, function (it) { if (!song()) return; p.sales = it.value; doi(true); }, (d.sales || []).length > 7);
  };
  var tp = kb.querySelector('[data-traphi]');
  if (tp && !khoa) tp.onclick = async function () {
    if (!p.dia_chi) { toast('Chọn địa chỉ giao trước.'); return; }
    tp.disabled = true;
    try {
      var r = await api(HTK_D + 'tra_phi', { cua_hang: p.cua_hang || '', dia_chi: p.dia_chi, lat: p.lat || '', lng: p.lng || '' });
      if (!song()) return;
      p.phi_giao = r.phi; p.phi_nguon = r.nguon; doi(true);
    } catch (e) { toast(htkLoi(e), 5000); tp.disabled = false; }
  };
  var tmst = kb.querySelector('[data-tramst]');
  if (tmst && !khoa) tmst.onclick = async function () {
    tmst.disabled = true;
    try {
      var r = await api('vagabond.api.tra_mst', { mst: p.mst || '' });
      if (!song()) return;
      if (r && r.ok) { p.mst = String(r.ma_so_thue || p.mst).replace(/\D/g, ''); p.ten_cty = r.ten || ''; p.dia_chi_cty = r.dia_chi || ''; doi(true); }
      else toast(r && r.ly_do === 'khong_tim_thay' ? 'Không tìm thấy mã số thuế này. Điền tên công ty bằng tay.' : 'Mã số thuế có 10, 12 hoặc 13 chữ số.', 4000);
    } catch (e) { toast(htkLoi(e)); }
    tmst.disabled = false;
  };
  var kd = kb.querySelector('[data-khoidon]'), dsDon = (d.da_len || []).map(function (z) { return z.xem; }).filter(Boolean), ttDon = S2.don || (S2.don = {});
  if (kd) (function veDon() {
    kd.innerHTML = htkDonCuaKhach(dsDon, ttDon, o.ngoai);
    htkGanDon(kd, dsDon, ttDon, { ve: veDon, lai: function () { htkTaoDonLai(kb, S2.ht, o); },
      sua: function (z) { if (o.ngoai) return go(function () { return scrTaoDonNgoai(z.ma_don); }); htkMoSua(S2.ht, z, function () { htkTaoDonLai(kb, S2.ht, o); }); },
      qr: o.ngoai ? function (z) { return ddeMoQr(z.ma_don); } : null });
  })();

  var nut = sua ? '<div style="display:flex;gap:8px"><button class="btn gh" data-huydonnay style="flex:1;width:calc(50% - 4px);color:#b42318">Huỷ đơn</button><button class="btn gh" data-huysua style="flex:1;width:calc(50% - 4px)">Bỏ sửa</button></div><button class="btn" data-capnhat style="margin-top:8px">Cập nhật đơn</button>' :
    khoa ? '<button class="btn" data-lendon>Kiểm lại đơn</button>' :
    '<div class="hk-nh" style="padding:0 0 8px;text-align:center">Nháp tự lưu. Giữ tạm: giữ bánh, chưa báo khách.</div>' +
    '<div style="display:flex;gap:8px"><button class="btn gh" data-tam style="flex:1">Giữ tạm</button><button class="btn" data-lendon style="flex:1.4">Tạo đơn</button></div>';
  var vf = htkChanNut(o, nut);
  var cho = vf || kb;
  if (!vf) { kb.insertAdjacentHTML('beforeend', '<div class="hk-chanmay" style="margin:4px 0 16px">' + nut + '</div>'); cho = kb.querySelector('.hk-chanmay'); }
  if (sua) {
    cho.querySelector('[data-huysua]').onclick = function () { if (o.ngoai) return back(); htkTaoDonLai(kb, S2.ht, o); };
    cho.querySelector('[data-huydonnay]').onclick = function () {
      return htkHuyDon(sua.ma_don, function () { if (o.ngoai) return go(scrSoDonDatTruoc, true); htkTaoDonLai(kb, S2.ht, o); });
    };
    cho.querySelector('[data-capnhat]').onclick = function () { htkCapNhat(this, kb, S2.ht, S2, o); };
    return;
  }
  var bt = cho.querySelector('[data-tam]');
  if (bt) bt.onclick = function () { return lenDon(this, 1); };
  cho.querySelector('[data-lendon]').onclick = function () { return lenDon(this, 0); };
  /* tam: Giữ tạm (v1082), giữ bánh ở cột Chờ chốt, chưa gửi khách xác nhận hay mã QR. */
  async function lenDon(b, tam) {
    b.disabled = true;
    try {
      if (!khoa && !(await htkLuuNhap(S2.ht, S2))) return;
      busy(true);
      var r = await api(HTK_D + 'len_don', { ma: S2.ma, soat: 1, tam: tam });
      if ((r.nhac || []).length) {
        /* v975: đơn trùng, giao gấp, thiếu bánh. Chỉ hiện khi có chuyện, Sales vẫn quyết. */
        busy(false);
        var tiep = await confirmSheet('Đọc lại trước khi tạo đơn', r.nhac.map(function (c) { return '- ' + c; }).join('\n'), 'Vẫn tạo đơn');
        if (!tiep || !song()) return;
        busy(true);
        r = await api(HTK_D + 'len_don', { ma: S2.ma, tam: tam });
      }
      busy(false);
      toast(r.loi_nhan || 'Đã gửi.', 5000);
      /* Tin xác nhận tự gửi (đang bật) đã mang link thanh toán thì không hỏi gửi QR nữa. */
      if (r.ok && !tam && !r.kem_link && !o.ngoai && p.thanh_toan === 'chuyen_khoan' && song()) {
        var d2 = await api(HTK_D + 'mo_tao_don', { ht: S2.ht });
        var don = (d2.da_len || []).filter(function (z) { return z.ma_don === r.ma_don; })[0];
        /* Kiểm lại SAU khi chờ: Sales có thể đã chuyển thẻ hay hội thoại (Codex #671 vòng 6). */
        if (don && song()) await htkGuiQr(don);
      }
      htkTaoDonLai(kb, S2.ht, o);
      if (o.ngoai && r.ok && !tam && (p.thanh_toan === 'chuyen_khoan' || p.thanh_toan === 'the')) ddeMoQr(r.ma_don);
    } catch (e) {
      busy(false);
      toast(htkLoi(e), 6000);
      htkTaoDonLai(kb, S2.ht, o);
    } finally { b.disabled = false; }
  }
}

async function htkTaoDonLai(kb, ht, o) { if (kb.isConnected) await htkTaoDon(kb, ht, o); }

/* v780 Cập nhật đơn: máy chủ trả các thay đổi, tổng trước và sau, tiền đã trả; Sales xem rồi mới ghi.
   Tổng tăng mà khách trả chuyển khoản thì hỏi gửi QR phần còn thiếu ngay. */
async function htkCapNhat(b, kb, ht, S2, o) {
  var sua = S2.sua, p = S2.p;
  function song() { return !S2.dong && kb.isConnected; }
  b.disabled = true;
  try {
    var x = await api(HTK_D_SUA + 'xem_sua', { ma: sua.ma, du_lieu: JSON.stringify(p) });
    if (!song()) return;
    if ((x.loi || []).length) { toast(x.loi.join(' '), 7000); return; }
    if (!(x.thay_doi || []).length) { toast('Đơn chưa có gì thay đổi.'); return; }
    var ok = await confirmSheet('Cập nhật đơn ' + sua.ma_don, htkTomSua(x), 'Cập nhật đơn');
    if (!ok || !song()) return;
    busy(true);
    var r = await api(HTK_D_SUA + 'cap_nhat_don', { ma: sua.ma, du_lieu: JSON.stringify(p), phien_ban: sua.phien_ban });
    busy(false);
    toast(r.loi_nhan || 'Đã cập nhật đơn.', 7000);
    if (o.ngoai) { if (song()) { S2.dong = 1; back(); if (r.gui_qr) ddeMoQr(sua.ma_don); } return; }
    if (r.gui_qr && song()) {
      var d2 = await api(HTK_D + 'mo_tao_don', { ht: S2.ht });
      var don = (d2.da_len || []).filter(function (z) { return z.name === sua.ma; })[0];
      if (don && song()) await htkGuiQr(don);
    }
    htkTaoDonLai(kb, S2.ht, o);
  } catch (e) {
    busy(false);
    toast(htkLoi(e), 7000);
  } finally { b.disabled = false; }
}

/* THUẦN: câu xem trước của Cập nhật đơn (chữ thường, confirmSheet tự thoát ký tự). */
function htkTomSua(x) {
  return (x.thay_doi || []).map(function (c) { return '- ' + c; }).join('\n') + '\n\nTổng ' + money(x.tong_cu) + ' đ thành ' + money(x.tong_moi) + ' đ' +
    (x.da_tra ? ', khách đã trả ' + money(x.da_tra) + ' đ' : '') + '.\n' + (x.cau || '');
}

/* v1297 Hàng tặng ngay trên thẻ Tạo đơn (anh Việt 31/12/2026). Loại, lý do đọc từ máy chủ, cùng danh sách với khối Hàng tặng ở Doanh số. */
function htkTangCua(tg, loai) { return ((tg && tg.ly_do) || []).filter(function (r) { return r.loai === loai; }); }
function htkTangLyDo(tg, ma) { return ((tg && tg.ly_do) || []).filter(function (r) { return r.ma === ma; })[0] || null; }
/* THUẦN: chọn một lý do. Lý do cần ghi tên người thì điền sẵn người nhận của đơn, Sales sửa được. */
function htkTangChon(tg, p, ma) {
  var r = htkTangLyDo(tg, ma);
  p.tang_ma = r ? r.ma : '';
  p.tang_them = r && r.can === 'nguoi' ? ((+p.nguoi_nhan_la_nguoi_dat ? '' : p.ten_nhan) || p.ten || '') : '';
}
function htkTangHtml(tg, p, S2, khoa) {
  var r = htkTangLyDo(tg, p.tang_ma);
  if (khoa) return '<div class="hk-nh">Lý do tặng: ' + h(r ? r.nhan + (p.tang_them ? ': ' + p.tang_them : '') : '') + '. Muốn đổi thì sửa ở Doanh số.</div>';
  var loai = r ? r.loai : S2.tangLoai || '';
  var lo = ((tg && tg.loai) || []).filter(function (x) { return x.k === loai; })[0];
  return '<div class="hk-nh">Loại tặng</div><div class="hk-wrap">' + ((tg && tg.loai) || []).map(function (x) {
    return '<button class="chip' + (x.k === loai ? ' on' : '') + '" data-tangloai="' + h(x.k) + '">' + h(x.ten) + '</button>';
  }).join('') + '</div>' + (loai ? htkTangCua(tg, loai).map(function (x) {
    var on = x.ma === p.tang_ma;
    return '<div class="hk-g bam" data-tangma="' + h(x.ma) + '" role="button" tabindex="0" data-phim="1"><div class="g"><b>' + h(x.nhan) + '</b>' + (x.nhan_can ? '<span>Cần ghi: ' + h(x.nhan_can) + '</span>' : '') + '</div>' + (on ? htkTt('xa', 'Đang chọn') : htkTt('vi', 'Chọn')) + '</div>';
  }).join('') : '') + (r && r.can ? '<div class="hk-o"><label for="hk_tang_them">' + h(r.nhan_can) + '</label><input id="hk_tang_them" data-o="tang_them" data-khong-ngan="chữ" type="text" value="' + h(p.tang_them || '') + '"></div>' : '') +
    (lo && +lo.can_anh ? '<div class="hk-nh">Loại này cần ảnh chứng minh: tạo đơn xong đính ảnh ở Doanh số để được duyệt.</div>' : '');
}

function htkVeTong(kb, S2) {
  var w = kb.querySelector('.hk-tongw'); if (!w) return;
  var t = S2.tong || {}, tang = !!S2.p && S2.p.thanh_toan === 'hang_tang';
  var phan = ['Món ' + money(t.tien_mon) + ' đ'];
  if (t.phi_khach) phan.push('phí giao ' + money(t.phi_khach) + ' đ');
  if (t.giam) phan.push('giảm ' + money(t.giam) + ' đ');
  if (t.diem) phan.push('điểm khách dùng ' + money(t.diem) + ' đ');
  w.innerHTML = '<div class="hk-tong"><span>Khách cần trả</span><b>' + money(tang ? 0 : t.tong) + ' đ</b></div>' +
    '<div class="hk-nh">' + (tang ? 'Hàng tặng, không thu tiền khách. Hoá đơn vẫn xuất nguyên giá ' + money(t.tong) + ' đ, ghi là hàng tặng, giám đốc duyệt rồi mới ghi sổ.' : h(phan.join(' + ').replace('+ giảm', '- giảm').replace('+ điểm', '- điểm')) + '. Giá theo bảng giá niêm yết trong hệ thống. Khách nhận mã QR của đúng đơn này, không gửi số tài khoản.') + '</div>' +
    (S2.thieu && S2.thieu.length ? '<div class="hk-thieu"><b>Còn thiếu trước khi tạo đơn (bấm để tới ô):</b>' + S2.thieu.map(function (c, i) {
      var o = htkOCua(S2, i);
      return o ? '<button data-toi="' + h(o) + '"><span>' + h(c) + '</span></button>' : '<div>' + h(c) + '</div>';
    }).join('') + '</div>' : '');
  w.querySelectorAll('[data-toi]').forEach(function (b) {
    b.onclick = function () {
      var e = htkOTim(kb, b.dataset.toi); if (!e) return;
      try { e.scrollIntoView({ behavior: 'smooth', block: 'center' }); } catch (x) { e.scrollIntoView(); }
      var i = e.querySelector ? (e.matches && e.matches('input,textarea') ? e : e.querySelector('input,textarea')) : null;
      if (i) setTimeout(function () { try { i.focus({ preventScroll: true }); } catch (x) { } }, 350);
    };
  });
}

/* v751 (anh Việt 08/12): "giao tận nơi chọn cửa hàng ... bỏ chữ pickup". THUẦN: tên cửa hàng theo cách nhận.
   Giao tận nơi là cửa hàng làm và giao (phí giao tính từ đó), không phải điểm khách tới lấy. */
function htkTenCh(c, taiQuay) {
  var ngan = String((c && (c.ngan || c.ten || c.ma)) || '').trim();
  return (taiQuay ? 'Khách nhận tại ' : 'Làm và giao từ ') + ngan;
}

/* v751 (anh Việt 08/12): "cần phải khoanh đỏ những ô mà thiếu thông tin để biết đường mà điền".
   Máy chủ trả mã ô thiếu (hop_thu_thuan.o_thieu), cùng thứ tự với câu thiếu; câu lỗi (loi) đứng trước
   và không có ô. THUẦN: */
function htkOThieu(r) { return (r && r.o_thieu) ? r.o_thieu.slice() : null; }
function htkOCua(S2, i) {
  var o = S2.oThieu || [], n = (S2.thieu || []).length - o.length;
  return i >= n ? o[i - n] : '';
}
/* Phần tử của từng ô trên thẻ Tạo đơn. */
function htkOTim(kb, o) {
  var id = { ten: '#hk_ten', sdt: '#hk_sdt', ten_nhan: '#hk_ten_nhan', sdt_nhan: '#hk_sdt_nhan', ngay: '#hk_ngay', ly_do_giam: '#hk_ly_do_giam', tang_them: '#hk_tang_them',
    loi_chuc: '#hk_loi_chuc', ghi_chu: '#hk_ghi_chu' }[o];
  if (id) { var i = kb.querySelector(id); return i ? i.closest('.hk-o') : null; }
  var hang = { cua_hang: '[data-cuahang]', dia_chi: '[data-sodc]', sales: '[data-chonsales]', mon: '[data-themmon]' }[o];
  if (hang) return kb.querySelector(hang);
  var chip = { khung_gio: '[data-khung]', thanh_toan: '[data-tt]', tai_quay: '[data-quay]', tang_ma: '[data-tangloai]' }[o];
  if (chip) { var c = kb.querySelector(chip); return c ? c.parentNode : null; }
  return null;
}
/* v1082 THUẦN: tên để so hai ô có cùng một người không (cùng phép ten_goi.tran ở máy chủ). */
function htkTenTran(s) {
  return String(s == null ? '' : s).replace(/\s+/g, ' ').trim().replace(/^(mrs|mr|ms|miss)(\s*\.\s*|\s+)(?=\S)/i, '').toLowerCase().replace(/^(anh|chị)\s+(?=\S)/, '');
}
/* v1082 THUẦN: Sales đổi cách gọi. Tên máy điền thì lấy gợi ý mới; tên Sales tự gõ thì chỉ đổi chữ Anh, Chị ở đầu. */
function htkNhanGoi(d, p, g) {
  var cu = (d.goi && d.goi.xung) || '', ten = String(p.ten || '').trim();
  d.goi = g;
  if ((!ten || ten === p.ten_may) && g.ten) { p.ten = p.ten_may = g.ten; p.ten_tu = g.tu; return; }
  if (!ten) return;
  if (cu && ten.toLowerCase().indexOf(cu.toLowerCase() + ' ') === 0) ten = ten.slice(cu.length + 1).trim();
  p.ten = g.xung && ten.toLowerCase().indexOf(g.xung.toLowerCase() + ' ') !== 0 ? g.xung + ' ' + ten : ten;
}
/* v1082: hàng nút dưới ô tên: chưa rõ khách là anh hay chị thì chọn một lần; tên đang khác gợi ý thì lấy lại được. */
function htkHangGoi(d, p) {
  var g = d.goi || {}, ra = '';
  if (!g.xung && !g.nhom) ra += '<span class="hk-xgoin">Gọi khách là</span><button class="chip" data-goi="Anh">Anh</button><button class="chip" data-goi="Chị">Chị</button>';
  if (g.ten && String(p.ten || '').trim() !== g.ten) ra += '<button class="chip" data-dungten>Dùng tên ' + h(g.ten) + '</button>';
  return ra ? '<div class="hk-wrap hk-xgoi">' + ra + '</div>' : '';
}
/* v754 Điền từ chat. THUẦN: ghép các ô trợ lý đọc được vào nháp, CHỈ ô còn trống (không đè chữ Sales
   đã gõ, kể cả gõ trong lúc chờ trợ lý). Trả các ô đã điền; ghi vào p.ai_dien để viền xanh. */
function htkGhepAi(p, dien) {
  var da = [];
  function trong(k) { return !String(p[k] == null ? '' : p[k]).trim(); }
  /* Giá trị 0 của công tắc không phải "chưa chọn": Sales đã bấm Giao tận nơi hay công tắc người nhận thì
     trợ lý không đổi (Codex #691). p.sales_chon ghi các lựa chọn Sales đã bấm, lưu theo nháp. */
  function daChon(k) { return (p.sales_chon || []).indexOf(k) >= 0; }
  if (dien.tai_quay === 1 && !+p.tai_quay && !daChon('tai_quay') && trong('dia_chi')) { p.tai_quay = 1; da.push('tai_quay'); }
  ['ten', 'sdt', 'ngay', 'khung_gio', 'loi_chuc', 'ghi_chu'].forEach(function (k) {
    /* v1082: tên lấy từ mạng xã hội chỉ là gợi ý, khách xưng tên thật thì thay. */
    if (dien[k] && (trong(k) || (k === 'ten' && p.ten_tu === 'kenh' && p.ten === p.ten_may))) { p[k] = dien[k]; da.push(k); }
  });
  if ((dien.ten_nhan || dien.sdt_nhan) && !+p.tai_quay && trong('ten_nhan') && trong('sdt_nhan') && (!+p.nguoi_nhan_la_nguoi_dat || !daChon('nguoi_nhan_la_nguoi_dat'))) {
    p.nguoi_nhan_la_nguoi_dat = 0;
    if (dien.ten_nhan) { p.ten_nhan = dien.ten_nhan; da.push('ten_nhan'); }
    if (dien.sdt_nhan) { p.sdt_nhan = dien.sdt_nhan; da.push('sdt_nhan'); }
  }
  if (dien.dia_chi && !+p.tai_quay && trong('dia_chi')) {
    var chuaCo = trong('ten_nhan') && trong('sdt_nhan');
    htkDatDiaChi(p, dien.dia_chi);
    da.push('dia_chi');
    if (chuaCo) ['ten_nhan', 'sdt_nhan'].forEach(function (k) { if (!trong(k)) da.push(k); });
  }
  if (dien.mon && dien.mon.length && !(p.mon || []).length) {
    p.mon = dien.mon.map(function (m) { return { ma: m.ma, sl: m.sl, ten: m.ten, gia: m.gia, anh: m.anh }; });
    da.push('mon');
  }
  var cu = p.ai_dien || [];
  p.ai_dien = cu.concat(da.filter(function (k) { return cu.indexOf(k) < 0; }));
  return da;
}
/* v1018: dĩa, nĩa tặng kèm chọn một lần cho cả hai món, như trang đặt bánh. Số khác thì chỉnh bằng nút + ở dòng món. */
var HTK_BO_DIA_NIA = [0, 4, 6, 8, 10, 12, 15];
function htkGiaMon(m) { return +m.gia ? money(m.gia) + ' đ' + (+m.gia_si ? ' · Giá sỉ của quán' : '') : 'Không tính tiền'; }
/* v1083 (gộp mã sỉ 27/12/2026): máy chủ quyết giá từng món (quán sỉ trả giá hợp đồng hay bảng giá
   sỉ trên mã lẻ). Chép giá máy chủ vào dòng món để dòng và tổng luôn khớp; chỉ đổi chữ giá, không vẽ lại thẻ. */
function htkGiaTuMay(kb, p, r) {
  var g = {};
  (r && r.mon || []).forEach(function (x) { g[x.ma] = x; });
  (p.mon || []).forEach(function (m, i) {
    var x = g[m.ma];
    /* Codex #1067: sổ đơn ERP (don_erp.tong_the) trả món không kèm giá: giữ giá đang hiện. */
    if (!x || +m.qua || x.gia == null) return;
    m.gia = x.gia; m.gia_si = x.gia_si || 0;
    var s = kb.querySelector('[data-giamon="' + i + '"]');
    if (s) s.textContent = htkGiaMon(m) + (+m.giam ? ' · đã giảm ' + money(m.giam) + ' đ' : '');
  });
}
/* v1365 combo trên thẻ Tạo đơn (anh Việt chọn 01/01/2027). Đơn ghi từng bánh, p.combo nhớ bánh nào đi theo combo; tiền giảm
   do máy chủ tính (combo_don.py), thẻ chỉ hiện. THUẦN trừ htkComboTuMay. */
function htkComboCung(a, b) {
  var k = function (c) { return c.ma + '|' + (c.chon || []).map(function (x) { return x.nhom + ':' + x.item_code; }).sort().join('|'); };
  return k(a) === k(b);
}
function htkComboMon(c, chon) {
  var ra = (c.bat_buoc || []).slice();
  (c.nhom_ds || []).forEach(function (g) {
    (g.mon || []).forEach(function (m) {
      if (chon.some(function (x) { return x.nhom === g.ten && x.item_code === m.item_code; })) ra.push(m);
    });
  });
  return ra.map(function (m) { return { ma: m.item_code, ten: m.ten_mon || m.item_code, sl: +m.so_luong || 0, gia: +m.gia_goc || 0, anh: m.anh || '' }; });
}
function htkThemCombo(p, c, chon) {
  var mon = htkComboMon(c, chon || []);
  p.mon = p.mon || []; p.combo = p.combo || [];
  mon.forEach(function (m) {
    var co = p.mon.filter(function (z) { return z.ma === m.ma && !+z.qua; })[0];
    if (co) co.sl = (+co.sl || 0) + m.sl; else p.mon.push({ ma: m.ma, sl: m.sl, ten: m.ten, gia: m.gia, anh: m.anh });
  });
  var moi = { ma: c.name, ten: c.ten, so_bo: 1, chon: chon || [], giam: 0, loi: '', cho: 1, mon: mon.map(function (m) { return { ma: m.ma, ten: m.ten, sl: m.sl }; }) };
  var cu = p.combo.filter(function (x) { return htkComboCung(x, moi); })[0];
  if (cu) { cu.so_bo = (+cu.so_bo || 0) + 1; cu.cho = 1; } else p.combo.push(moi);
}
/* Bỏ combo là bỏ luôn bánh của combo đó, bánh thêm lẻ giữ nguyên. */
function htkBoCombo(p, i) {
  var c = (p.combo || [])[i];
  if (!c) return;
  p.combo.splice(i, 1);
  (c.mon || []).forEach(function (m) {
    var d = (p.mon || []).filter(function (z) { return z.ma === m.ma && !+z.qua; })[0];
    if (d) d.sl = (+d.sl || 0) - m.sl * c.so_bo;
  });
  p.mon = (p.mon || []).filter(function (m) { return +m.sl > 0; });
}
function htkComboChu(c) { return c.loi ? 'Chưa giảm: ' + c.loi : c.cho ? 'Đang tính giá combo...' : +c.giam ? 'Giảm ' + money(c.giam) + ' đ' : 'Không giảm'; }
function htkComboHtml(ds, khoa) {
  return (ds || []).map(function (c, i) {
    return '<div class="hk-g"><div class="hk-am">' + htkIc('tag', 20) + '</div><div class="g"><b>' + h(c.ten || 'Combo') + (+c.so_bo > 1 ? ' x' + c.so_bo : '') + '</b><span data-combochu="' + i + '"' + (c.loi ? ' style="color:#b42318;font-weight:700"' : '') + '>' + h(htkComboChu(c)) + '</span></div>' +
      (khoa ? '' : '<button class="hk-nb d" data-bocombo="' + i + '">Bỏ combo</button>') + '</div>';
  }).join('');
}
function htkComboDong(c) {
  var gia = c.kieu === 'Gia tron goi' ? money(c.gia_combo) + ' đ' : +c.tiet_kiem ? 'Giảm khoảng ' + money(c.tiet_kiem) + ' đ' : '';
  return anhMon(c.anh) + '<span style="flex:1;min-width:0">' + h(c.ten) + '<div style="color:#5f6672;font-size:13px;margin-top:2px">' + (gia ? gia + ' · ' : '') + comboMoTa(c) + '</div></span>' + htkTt('xa', 'Combo');
}
function htkComboTuMay(kb, p, r) {
  if (!r || !r.combo || !(p.combo || []).length) return;
  p.combo.forEach(function (c, i) {
    var x = r.combo.filter(function (y) { return htkComboCung(y, c) && +y.so_bo === +c.so_bo; })[0];
    if (!x) return;
    c.ten = x.ten || c.ten; c.giam = +x.giam || 0; c.loi = x.loi || ''; c.cho = 0;
    if ((x.mon || []).length) c.mon = x.mon;
    var s = kb.querySelector('[data-combochu="' + i + '"]');
    if (s) { s.textContent = htkComboChu(c); s.style.color = c.loi ? '#b42318' : ''; s.style.fontWeight = c.loi ? '700' : ''; }
  });
}
/* v1255: lên đơn hộ quán sỉ thì nhắc luật phí giao theo mức miễn phí (si_phi_giao.nhac_the). Chỉ nhắc, không chặn. */
function htkVePhiSi(kb, S2, r) {
  if (r) S2.nhacPhiSi = r.nhac_phi_si || '';
  var o = kb.querySelector('[data-phisi]');
  if (o) { o.textContent = S2.nhacPhiSi || ''; o.style.display = S2.nhacPhiSi ? '' : 'none'; }
}
function htkLaDiaNia(ds, ma) { return (ds || []).some(function (x) { return x.ma === ma; }); }
function htkDatDiaNia(ds, mon, sl) {
  /* Dòng đã có thì đổi số tại chỗ: đơn đang sửa giữ đúng dòng cũ. */
  var con = (ds || []).slice();
  var ra = (mon || []).filter(function (m) {
    if (!htkLaDiaNia(ds, m.ma)) return true;
    var i = con.map(function (x) { return x.ma; }).indexOf(m.ma);
    if (!sl || i < 0) return false;
    con.splice(i, 1);
    m.sl = sl;
    return true;
  });
  return sl ? ra.concat(con.map(function (x) { return { ma: x.ma, sl: sl, ten: x.ten, gia: x.gia, anh: x.anh }; })) : ra;
}
/* v1161 (anh Việt 28/12/2026): "Nó phải thành một món chứ... máy tự đếm". Chương trình ở màn Khuyến mãi bật "Máy tự thêm
   vào đơn đặt" thì máy chủ báo đơn đang soạn được tặng gì (xem_tong, qua_tang_don.py); lưu đơn là món quà 0 đ nằm trong đơn.
   Sales không thêm tay. Lỡ thêm món đó có tính tiền thì có nút bỏ ra, khách mua thêm thì giữ được. */
/* v1161: Sales lỡ thêm tay món đang được tặng thì máy đổi món đó thành quà 0 đ, mỗi món một lần. Lần thêm sau là khách mua thêm.
   Bớt trên món đang có ở thẻ, không chép cả danh sách của máy chủ, để món vừa gõ trong lúc chờ không mất. */
function htkDoiMonQua(p, ds, lai, gia) {
  var ten = [], ve = [];
  /* Đã đổi sang quà mà đơn không còn được tặng (hết lượt, bỏ hộp): món Sales chọn trở lại phần tính tiền. */
  (lai || []).forEach(function (x) {
    var t = (p.qua_tay || []).filter(function (y) { return y.ma === x.ma && y.sl >= x.sl; })[0];
    if (!t) return;
    var m = p.mon.filter(function (y) { return y.ma === x.ma && !+y.qua; })[0], g = (gia || []).filter(function (y) { return y.ma === x.ma; })[0] || {};
    if (m) m.sl = (+m.sl || 0) + x.sl;
    else { m = Object.assign({}, g, { ma: x.ma, sl: x.sl }); p.mon.push(m); }
    t.sl -= x.sl;
    p.qua_tay = p.qua_tay.filter(function (y) { return y.sl > 0; });
    p.qua_da = (p.qua_da || []).filter(function (y) { return y !== x.ma; });
    ve.push(m.ten || g.ten || x.ma);
  });
  (ds || []).forEach(function (x) {
    if ((p.qua_da || []).indexOf(x.ma) >= 0) return;
    var i = (p.mon || []).map(function (m) { return m.ma; }).indexOf(x.ma);
    if (i < 0) return;
    p.mon[i].sl = (+p.mon[i].sl || 0) - x.sl;
    if (p.mon[i].sl <= 0) p.mon.splice(i, 1);
    p.qua_da = (p.qua_da || []).concat([x.ma]);
    p.qua_tay = (p.qua_tay || []).concat([{ ma: x.ma, sl: x.sl }]);
    ten.push(x.ten);
  });
  if (ten.length) toast(ten.join(', ') + ' là quà tặng, máy đã đổi sang 0 đ');
  if (ve.length) toast(ve.join(', ') + ' không còn được tặng cho đơn này, đã trở lại dòng tính tiền', 6000);
  return ten.length + ve.length;
}
function htkQuaTangHtml(ds, mon) {
  /* THUẦN. ds chưa có (máy chủ chưa trả lời) thì hiện món quà đang nằm trong đơn. */
  ds = ds || (mon || []).filter(function (m) { return +m.qua_may; }).map(function (m) { return { ma: m.ma, ten: m.ten, anh: m.anh, sl: m.sl, da_giu: 1 }; });
  return ds.map(function (q) {
    var i = (mon || []).map(function (m) { return !+q.mua && m.ma === q.ma && !+m.qua && +m.gia > 0; }).indexOf(true);
    return '<div class="hk-g" data-quatang>' + (q.anh ? anhMon(q.anh) : '<div class="hk-am">' + htkIc('gift', 22) + '</div>') + '<div class="g"><b>' + h(q.ten) + '</b><span>Quà tặng, 0 đ. ' +
      (+q.da_giu ? 'Đơn này đã được tặng.' : 'Máy tự thêm khi lên đơn.' + (q.con == null ? '' : ' Còn ' + money(q.con) + ' lượt.') + (q.con_mon == null ? '' : ' Còn ' + money(q.con_mon) + ' món quà.')) + '</span></div><div class="ph">x' + h(q.sl) + '</div></div>' +
      (i < 0 ? '' : '<div class="hk-g"><div class="g"><b>Đơn đang tính tiền ' + h(mon[i].ten) + '</b><span>Quà tặng máy đã lo. Khách mua thêm thì mới giữ dòng này.</span></div><button class="hk-nb d" data-boqua="' + i + '">Bỏ ra</button></div>');
  }).join('');
}
function htkDiaNia(ds, mon) {
  mon = mon || [];
  if (!(ds || []).length || !mon.some(function (m) { return !htkLaDiaNia(ds, m.ma); })) return '';
  var co = ds.map(function (x) { return mon.reduce(function (t, m) { return t + (m.ma === x.ma ? +m.sl || 0 : 0); }, 0); });
  var deu = co.every(function (n) { return n === co[0]; });
  return '<div class="hk-g"><div class="g"><b>Dĩa, nĩa tặng kèm</b><span>Khách xin thì chọn số bộ. Số khác: bấm + ở dòng món.</span></div></div><div class="hk-wrap">' +
    HTK_BO_DIA_NIA.map(function (n) {
      return '<button class="chip' + (deu && co[0] === n ? ' on' : '') + '" data-diania="' + n + '">' + (n ? n + ' bộ' : 'Không') + '</button>';
    }).join('') + '</div>';
}
/* v759 (anh Việt 09/12): khách nhắc món mà nhiều món cùng tên (vd. Panettone nhiều cỡ): hiện các món
   khớp trong mục Món, bấm một món là thêm vào đơn với số lượng khách nói. */
function htkGoiYMon(ds) {
  return (ds || []).map(function (g, i) {
    return '<div class="hk-gym">' + htkIc('sparkles', 14) + '<span>Khách nhắc "' + h(g.ten) + '"' + (+g.sl > 1 ? ' x' + g.sl : '') + ': chọn đúng món</span></div>' +
      g.ds.map(function (m, j) {
        return '<div class="hk-g bam" data-goiy="' + i + ':' + j + '">' + anhMon(m.anh) + '<div class="g"><b>' + h(m.ten) + '</b><span>' + money(m.gia) + ' đ</span></div>' +
          '<span class="mt">' + htkIc('plus', 18) + '</span></div>';
      }).join('');
  }).join('');
}
/* THUẦN (Codex #696): bỏ gợi ý đã xử lý: một món trong gợi ý đã có trong đơn (Sales chọn rồi, hay tự thêm)
   thì bấm Điền từ chat lại không đưa ra nữa, tránh cộng số lượng lần hai. */
function htkLocGoiY(ds, p) {
  var co = (p.mon || []).map(function (m) { return m.ma; });
  return (ds || []).filter(function (g) { return !(g.ds || []).some(function (m) { return co.indexOf(m.ma) >= 0; }); });
}
/* THUẦN: thêm món Sales chọn từ gợi ý (Sales tự chọn nên không viền AI). */
function htkThemMonGoiY(p, m, sl) {
  p.mon = p.mon || [];
  var co = p.mon.filter(function (z) { return z.ma === m.ma; })[0];
  if (co) co.sl = Math.min(99, (+co.sl || 0) + (+sl || 1));
  else p.mon.push({ ma: m.ma, sl: +sl || 1, ten: m.ten, gia: m.gia, anh: m.anh });
}
/* THUẦN: ghi lựa chọn Sales đã bấm (cách nhận, người nhận là người đặt) để trợ lý không đổi lại. */
function htkSalesChon(p, k) {
  p.sales_chon = p.sales_chon || [];
  if (p.sales_chon.indexOf(k) < 0) p.sales_chon.push(k);
}
/* THUẦN: Sales sửa ô nào thì bỏ viền xanh ô đó. Trả true khi ô đang có viền. */
function htkBoAi(p, k) {
  var i = (p.ai_dien || []).indexOf(k);
  if (i < 0) return false;
  p.ai_dien.splice(i, 1);
  return true;
}

function htkDanhDau(kb, S2) {
  kb.querySelectorAll('.hk-oth').forEach(function (e) { e.classList.remove('hk-oth'); });
  kb.querySelectorAll('.hk-can').forEach(function (e) { e.remove(); });
  kb.querySelectorAll('.hk-ai').forEach(function (e) { e.classList.remove('hk-ai'); });
  kb.querySelectorAll('.hk-aic').forEach(function (e) { e.remove(); });
  /* v754: ô trợ lý điền viền xanh (v759); ô còn thiếu (đỏ) đứng trên. */
  var thieu = S2.oThieu || [];
  ((S2.p && S2.p.ai_dien) || []).forEach(function (o) {
    if (thieu.indexOf(o) >= 0) return;
    /* Món trợ lý điền: viền cả thẻ Món (mọi dòng món đã điền), không chỉ dòng Thêm món. */
    var e = o === 'mon' ? ((kb.querySelector('[data-themmon]') || {}).parentNode || null) : htkOTim(kb, o);
    if (!e) return;
    e.classList.add('hk-ai');
    var nhan = '<span class="hk-aic">' + htkIc('sparkles', 14) + 'AI điền, kiểm lại</span>';
    if (e.classList.contains('hk-o')) e.insertAdjacentHTML('beforeend', nhan);
    else if (e.classList.contains('hk-wrap')) e.insertAdjacentHTML('beforeend', nhan.replace('class="hk-aic"', 'class="hk-aic" style="width:100%"'));
    else { var g = o !== 'mon' && e.querySelector('.g'); if (g) g.insertAdjacentHTML('beforeend', nhan); else e.insertAdjacentHTML('afterbegin', nhan.replace('class="hk-aic"', 'class="hk-aic" style="margin:8px 12px 0"')); }
  });
  (S2.oThieu || []).forEach(function (o) {
    var e = htkOTim(kb, o); if (!e) return;
    e.classList.add('hk-oth');
    if (e.classList.contains('hk-o')) e.insertAdjacentHTML('beforeend', '<span class="hk-can">Cần điền</span>');
    else if (e.classList.contains('hk-wrap')) e.insertAdjacentHTML('beforeend', '<span class="hk-can" style="width:100%">Cần chọn</span>');
    else { var g = e.querySelector('.g'); if (g) g.insertAdjacentHTML('beforeend', '<span class="hk-can">Cần chọn</span>'); }
  });
}

/* Nháp đơn đang chờ tự lưu (một cái cho cả app). Rời thẻ Tạo đơn, đổi hội thoại, ẩn trang
   thì lưu ngay, không bỏ (Codex #671): nháp nằm trên máy chủ, không giữ trên máy quầy. */
var HTK_NHAP = null;
/* Thẻ Tạo đơn đang mở (một cái cho cả app). */
var HTK_S2 = null;
/* Lượt lưu đang chạy theo hội thoại: mở lại thẻ Tạo đơn của hội thoại đó phải chờ lưu xong rồi
   mới đọc nháp (Codex #671 vòng 4). Hội thoại khác không phải chờ. */
var HTK_LUU = {};
function htkXaNhap(ht) {
  var x = HTK_NHAP;
  HTK_NHAP = null;
  var p = x ? htkLuuNhap(x.ht, x.S2, 1) : Promise.resolve(true);
  if (ht != null && HTK_LUU[ht]) return Promise.all([p, HTK_LUU[ht]]).then(function (r) { return r[0]; });
  return p;
}
if (typeof window !== 'undefined' && window.addEventListener && !window.htkNghe) {
  window.htkNghe = 1;
  window.addEventListener('pagehide', function () { htkXaNhap(); });
  document.addEventListener('visibilitychange', function () {
    if (document.hidden) { htkXaNhap(); return; }
    /* Trở lại cửa sổ: lúc ẩn máy không hỏi tin mới, nên hỏi ngay thay vì chờ nhịp sau. */
    if (HTK_MO && HTK_MO.el && HTK_MO.el.isConnected && HTK_MO.el.hkM) htkTaiNgam(HTK_MO, HTK_MO.ht);
  });
}

/* v1060: Sales đổi kênh trả lời trong lúc thẻ Tạo đơn còn mở thì đơn đang soạn theo sang kênh đó, chữ đang gõ giữ nguyên:
   tin Xác nhận đơn, mã QR đi ra đúng kênh đang trả lời. Chưa lưu lần nào thì lần lưu đầu đã mang kênh mới. */
function htkNhapSang(S2, ht) {
  if (S2.ht === ht) return;
  S2.ht = ht;
  if (!htkKhoaNhap(S2) && (S2.ma || S2.luuP)) htkLuuNhap(ht, S2, 1);
}
/* Lưu nối tiếp: lần sau chờ lần trước xong để dùng đúng mã nháp, không lần nào bị bỏ. */
function htkLuuNhap(ht, S2, im) {
  if (S2.ht !== undefined) ht = S2.ht;
  clearTimeout(S2.henLuu);
  if (HTK_NHAP && HTK_NHAP.S2 === S2) HTK_NHAP = null;
  var lan = (S2.luuP || Promise.resolve()).then(async function () {
    try {
      /* v777: gửi kèm phiên bản nháp đã đọc. Máy khác (tab khác) đã lưu sau đó thì máy chủ không lưu đè mà
         trả bản của nó: gộp phần máy này vừa sửa vào bản đó (htkGop3) rồi lưu lại, tối đa ba lần. */
      for (var lan = 0; lan < 3; lan++) {
        var gui = JSON.stringify(S2.p);
        var r = await api(HTK_D + 'luu_nhap', { ht: ht, ma: S2.ma || '', du_lieu: gui, phien_ban: S2.pb || '' });
        if (r && r.xung_dot) {
          htkThayP(S2.p, htkGop3(S2.goc || {}, S2.p, r.p || {}));
          S2.goc = htkSao(r.p || {}); S2.pb = r.phien_ban || '';
          if (S2.veLai) S2.veLai();
          continue;
        }
        S2.ma = r.ma; S2.thieu = r.thieu; S2.oThieu = htkOThieu(r);
        if (r.phien_ban !== undefined) S2.pb = r.phien_ban;
        S2.goc = JSON.parse(gui);
        /* v975: ngoài chat, hồ sơ khách nhận theo số điện thoại vừa gõ, để mở được sổ địa chỉ. */
        if (!ht && r.khach !== undefined && S2.d.ht.khach !== r.khach) { S2.d.ht.khach = r.khach; if (S2.veLai) S2.veLai(); }
        return true;
      }
      if (!im) toast('Nháp đơn đang được sửa ở máy khác. Mở lại thẻ Tạo đơn để thấy bản mới nhất.', 6000);
      return false;
    } catch (e) { if (!im) toast(htkLoi(e), 6000); return false; }
  });
  S2.luuP = lan;
  var het = HTK_LUU[ht] = Promise.all([HTK_LUU[ht], lan]).then(function (r) { if (HTK_LUU[ht] === het) delete HTK_LUU[ht]; return r[1]; });
  return lan;
}

/* ---------- Sổ địa chỉ ---------- */

async function htkSoDiaChi(khach, p, xong) {
  if (!khach) return htkFormDiaChi(null, p, null, xong);
  var ds;
  try { ds = await api(HTK_D + 'so_dia_chi', { khach: khach }); } catch (e) { toast(htkLoi(e)); return; }
  /* Anh Việt 09/12: địa chỉ đơn đang có (AI điền từ chat hay Sales gõ) mà chưa có trong sổ thì hiện
     đầu sổ để giữ, sửa và lưu vào sổ; trước đây sổ chỉ hiện địa chỉ cũ, bấm vào là mất địa chỉ mới. */
  var dang = htkDcDangChon(p, ds);
  function ve(s, ds) {
    var w = s.box.querySelector('.hk-shb');
    var ai = (p.ai_dien || []).indexOf('dia_chi') >= 0;
    w.innerHTML = (dang ? '<div class="sec">Đang chọn cho đơn này</div><div class="hk-g bam" data-giu><div class="hk-am">' + htkIc('map-pin', 22) + '</div><div class="g"><b>' + h(p.ten_dc || 'Địa chỉ giao') + '</b><span>' + h(p.dia_chi) + '</span>' +
        (p.phuong ? '<span>Phường: ' + h(p.phuong) + '</span>' : '') +
        '<div class="hk-c" style="margin-top:6px">' + htkTt('xa', 'Đang chọn') + (ai ? htkTt('ai', 'AI điền') : '') + htkTt('va', 'Chưa có trong sổ') + '</div></div>' +
        '<button class="hk-nb d" data-giusua style="flex:none" aria-label="Sửa và lưu vào sổ">' + htkIc('pencil', 16) + '</button></div>' +
        '<div class="hk-nh" style="padding:2px 16px 8px">Bấm để giữ địa chỉ này. Bấm bút để sửa, chọn gợi ý có phường và lưu vào sổ của khách.</div>' +
        '<div class="sec">Sổ địa chỉ</div>' : '') +
      (ds.length ? ds.map(function (a, i) {
      var nhan = a.nguoi_nhan ? a.nguoi_nhan + (a.sdt_nhan ? ' · ' + a.sdt_nhan : '') : '';
      var chon = !dang && p.dia_chi && (a.name === p.ma_dia_chi || htkDcGon(a.dia_chi) === htkDcGon(p.dia_chi));
      return '<div class="hk-g bam" data-i="' + i + '"><div class="hk-am">' + htkIc('map-pin', 22) + '</div><div class="g"><b>' + h(a.ten_goi) + '</b><span>' + h(a.dia_chi) + '</span>' +
        (a.phuong ? '<span>Phường: ' + h(a.phuong) + '</span>' : '') +
        (nhan ? '<span>Người nhận: ' + h(nhan) + '</span>' : '') +
        '<div class="hk-c" style="margin-top:6px">' + (chon ? htkTt('xa', 'Đang chọn') : '') + (+a.mac_dinh ? htkTt('xa', 'Mặc định') : '') + (a.so_lan ? htkTt('vi', 'Đã giao ' + a.so_lan + ' lần') : '') +
        (a.nguon === 'Pancake' || a.nguon === 'Vận đơn' ? htkTt('xm', 'Từ đơn cũ') : '') + '</div></div>' +
        '<button class="hk-nb d" data-sua="' + i + '" style="flex:none" aria-label="Sửa địa chỉ">' + htkIc('pencil', 16) + '</button></div>';
    }).join('') : '<div class="hk-tb">Khách chưa có địa chỉ nào trong sổ. Thêm địa chỉ mới, hoặc tạo đơn giao: địa chỉ của đơn tự vào sổ.</div>') +
      '<div class="hk-shf"><button class="btn" data-moi>Thêm địa chỉ mới</button></div>';
    w.querySelectorAll('[data-i]').forEach(function (r) {
      r.onclick = function (e) {
        if (e.target.closest('[data-sua]')) return;
        var a = ds[+r.dataset.i];
        p.ma_dia_chi = a.name; p.dia_chi = a.dia_chi; p.ten_dc = a.ten_goi; p.lat = a.lat; p.lng = a.lng;
        p.phuong = a.phuong || ''; p.tinh = a.tinh || ''; p.dia_chi_cu = a.dia_chi_cu || '';
        if (a.nguoi_nhan && htkTenTran(a.nguoi_nhan) !== htkTenTran(p.ten)) { p.nguoi_nhan_la_nguoi_dat = 0; p.ten_nhan = a.nguoi_nhan; p.sdt_nhan = a.sdt_nhan || ''; }
        p.phi_giao = 0; p.phi_nguon = '';
        s.dong(); xong();
      };
    });
    w.querySelectorAll('[data-sua]').forEach(function (b) {
      b.onclick = function () { s.dong(); htkFormDiaChi(khach, p, ds[+b.dataset.sua], xong); };
    });
    w.querySelector('[data-moi]').onclick = function () { s.dong(); htkFormDiaChi(khach, p, null, xong); };
    var giu = w.querySelector('[data-giu]');
    if (giu) giu.onclick = function (e) { if (e.target.closest('[data-giusua]')) return; s.dong(); };
    var gs = w.querySelector('[data-giusua]');
    if (gs) gs.onclick = function () { s.dong(); htkFormDiaChi(khach, p, null, xong, true); };
  }
  var s = htkSheet('Sổ địa chỉ của khách', '');
  ve(s, ds);
}
function htkBaoTachNhan(p) { return p.ten_nhan ? 'Đã chuyển ' + p.ten_nhan + ' sang ô người nhận.' : 'Đã chuyển số trong địa chỉ sang ô người nhận. Điền thêm tên người nhận.'; }
/* THUẦN: so địa chỉ bỏ hoa thường, dấu cách, dấu câu. */
function htkDcGon(x) { return String(x || '').toLowerCase().replace(/[\s,.;:\-\/]+/g, ''); }
/* THUẦN: địa chỉ của đơn có cần hiện riêng ở đầu sổ không: có địa chỉ và chưa trùng dòng nào trong sổ. */
function htkDcDangChon(p, ds) {
  if (!String((p && p.dia_chi) || '').trim()) return false;
  return !(ds || []).some(function (a) { return (p.ma_dia_chi && a.name === p.ma_dia_chi) || htkDcGon(a.dia_chi) === htkDcGon(p.dia_chi); });
}

/* Thêm hoặc sửa một địa chỉ. khach rỗng: chỉ điền vào đơn, không lưu sổ.
   v751 (anh Việt 08/12): gõ địa chỉ ra gợi ý Goong như màn Vận đơn; ô Phường, Tỉnh tách riêng để Vận đơn
   xếp tuyến theo phường; ô Địa chỉ cũ để đối chiếu khi khách nói theo quận, phường trước sáp nhập. */
function htkFormDiaChi(khach, p, a, xong, tuDon) {
  /* tuDon: lưu địa chỉ đơn đang có (AI điền, Sales gõ) vào sổ: điền sẵn từ đơn, kể cả người nhận. */
  a = a || (tuDon && !p.nguoi_nhan_la_nguoi_dat ? { nguoi_nhan: p.ten_nhan, sdt_nhan: p.sdt_nhan } : {});
  var goc = a.name ? a : (khach && !tuDon ? {} : { dia_chi: p.dia_chi, lat: p.lat, lng: p.lng, phuong: p.phuong, tinh: p.tinh, dia_chi_cu: p.dia_chi_cu });
  var toa = { lat: goc.lat || null, lng: goc.lng || null, dc: goc.dia_chi || '' };
  function o1(k, nhan, v, kieu, phu) { return '<div class="hk-o"><label>' + nhan + '</label><input data-f="' + k + '" type="' + (kieu || 'text') + '" value="' + h(v || '') + '">' + (phu ? '<div class="hk-nh" style="padding:4px 0 0">' + phu + '</div>' : '') + '</div>'; }
  var s = htkSheet(a.name ? 'Sửa địa chỉ' : khach ? (tuDon ? 'Lưu địa chỉ của đơn vào sổ' : 'Thêm địa chỉ') : 'Địa chỉ giao',
    (khach ? o1('ten_goi', 'Tên gọi (Nhà, Công ty, Nhà ba mẹ...)', a.ten_goi) : '') +
    '<div class="hk-o"><label>Địa chỉ đầy đủ</label><textarea data-f="dia_chi" rows="2" placeholder="Gõ số nhà, tên đường để chọn từ gợi ý">' + h(goc.dia_chi || '') + '</textarea>' +
    '<div class="hk-gy" data-gy hidden></div><div class="hk-toa" data-toa></div></div>' +
    '<div class="hk-o2">' + o1('phuong', 'Phường hoặc xã', goc.phuong) + o1('tinh', 'Tỉnh hoặc thành phố', goc.tinh) + '</div>' +
    o1('dia_chi_cu', 'Địa chỉ cũ (nếu khách nói theo quận, phường cũ)', goc.dia_chi_cu, 'text', 'Không bắt buộc. Tài xế và Vận đơn dùng địa chỉ mới ở trên.') +
    (khach ? o1('ghi_chu', 'Ghi chú cho tài xế', a.ghi_chu) + o1('nguoi_nhan', 'Người nhận ở địa chỉ này', a.nguoi_nhan) + o1('sdt_nhan', 'Số người nhận', a.sdt_nhan, 'tel') +
      '<div class="hk-g"><div class="g"><b>Đặt làm mặc định</b><span>Tự chọn khi tạo đơn mới</span></div><button class="hk-ct' + (+a.mac_dinh ? ' on' : '') + '" data-md role="switch"><i></i></button></div>' : '') +
    '<div class="hk-shf"><button class="btn" data-luu>' + (khach ? 'Lưu vào sổ và chọn' : 'Dùng địa chỉ này') + '</button>' +
    (a.name ? '<button class="btn gh" data-xoa>Xoá khỏi sổ</button>' : '') + '</div>');
  var b = s.box;
  var md = b.querySelector('[data-md]'); if (md) md.onclick = function () { md.classList.toggle('on'); };
  function gt(k) { var e = b.querySelector('[data-f="' + k + '"]'); return e ? e.value.trim() : ''; }
  function dat(k, v) { var e = b.querySelector('[data-f="' + k + '"]'); if (e) e.value = v || ''; }
  var ta = b.querySelector('[data-f="dia_chi"]'), gy = b.querySelector('[data-gy]'), td = b.querySelector('[data-toa]');
  function veToa() {
    td.textContent = toa.lat ? 'Đã có vị trí chính xác: Tra phí và xếp tuyến không phải đoán.' : (ta.value.trim() ? 'Chưa có vị trí: chọn một dòng gợi ý để Tra phí chính xác.' : '');
    td.style.color = toa.lat ? '#15803d' : '#8a5a00';
  }
  veToa();
  var hen = null, luot = 0;
  ta.oninput = function () {
    if (ta.value.trim() !== toa.dc) { toa.lat = null; toa.lng = null; }
    veToa();
    clearTimeout(hen);
    var q = ta.value.trim(), lan = ++luot;
    if (q.length < 4) { gy.hidden = true; gy.innerHTML = ''; return; }
    hen = setTimeout(async function () {
      var kq;
      try { kq = await api('vagabond.dia_chi.goi_y_dia_chi', { q: q }); } catch (e) { kq = null; }
      if (lan !== luot || !b.isConnected) return;
      var ds = (kq && kq.suggestions) || [];
      if (!ds.length) { gy.hidden = true; gy.innerHTML = ''; return; }
      gy.innerHTML = ds.map(function (x, i) { return '<button type="button" data-i="' + i + '">' + htkIc('map-pin', 16) + '<span>' + h(x.mo_ta) + '</span></button>'; }).join('');
      gy.hidden = false;
      gy.querySelectorAll('[data-i]').forEach(function (nut) {
        nut.onclick = async function () {
          var x = ds[+nut.dataset.i]; gy.hidden = true;
          var lanCt = ++luot;
          ta.value = x.mo_ta; toa.dc = x.mo_ta; toa.lat = null; toa.lng = null;
          veToa();
          var ct = null;
          try { ct = await api('vagabond.dia_chi.chi_tiet_dia_chi', { place_id: x.place_id }); } catch (e) { ct = null; }
          /* Codex #689: Sales gõ tiếp hoặc chọn dòng khác trong lúc chờ thì lời trả này đã cũ, không ghi đè. */
          if (!b.isConnected || lanCt !== luot) return;
          if (ct) {
            if (ct.dia_chi) { ta.value = ct.dia_chi; toa.dc = ct.dia_chi; }
            toa.lat = ct.lat || null; toa.lng = ct.lng || null;
            /* Codex #689: phường, tỉnh theo đúng kết quả mới, kể cả rỗng; không giữ của địa chỉ trước. */
            dat('phuong', ct.phuong || ''); dat('tinh', ct.tinh || '');
          }
          veToa();
        };
      });
    }, 400);
  };
  var tachTruoc = null; /* Người nhận máy tách ở lần bấm trước: lưu lỗi rồi bấm lại vẫn biết là máy điền (Codex #1342). */
  b.querySelector('[data-luu]').onclick = async function () {
    var dc = gt('dia_chi');
    if (dc.length < 8) { toast('Địa chỉ quá ngắn.'); return; }
    var lat = dc === toa.dc ? toa.lat : null, lng = dc === toa.dc ? toa.lng : null;
    var them = { phuong: gt('phuong'), tinh: gt('tinh'), dia_chi_cu: gt('dia_chi_cu') };
    if (!khach) {
      var truoc = p.sdt_nhan;
      htkDatDiaChi(p, dc);
      p.lat = lat; p.lng = lng; p.phuong = them.phuong; p.tinh = them.tinh; p.dia_chi_cu = them.dia_chi_cu;
      if (p.sdt_nhan && p.sdt_nhan !== truoc) toast(htkBaoTachNhan(p));
      s.dong(); xong(); return;
    }
    /* Sổ địa chỉ: tên, số người nhận nằm ở ô riêng của địa chỉ, không lẫn trong chữ địa chỉ. */
    var tach = { sdt: p.sdt, sales_chon: p.sales_chon, nguoi_nhan_la_nguoi_dat: 1, ten_nhan: '', sdt_nhan: '' };
    if (!gt('nguoi_nhan') && !gt('sdt_nhan')) { htkDatDiaChi(tach, dc); dc = tach.dia_chi; dat('dia_chi', dc); toa.dc = lat == null ? toa.dc : dc; dat('nguoi_nhan', tach.ten_nhan); dat('sdt_nhan', tach.sdt_nhan); tachTruoc = tach; }
    else if (tachTruoc && gt('nguoi_nhan') === tachTruoc.ten_nhan && gt('sdt_nhan') === tachTruoc.sdt_nhan) tach = tachTruoc;
    this.disabled = true;
    try {
      var r = await api(HTK_D + 'luu_dia_chi', { du_lieu: JSON.stringify({ ma: a.name || '', khach: khach, ten_goi: gt('ten_goi'), dia_chi: dc, ghi_chu: gt('ghi_chu'),
        nguoi_nhan: gt('nguoi_nhan'), sdt_nhan: gt('sdt_nhan'), mac_dinh: md && md.classList.contains('on') ? 1 : 0, lat: lat == null ? '' : lat, lng: lng == null ? '' : lng,
        phuong: them.phuong, tinh: them.tinh, dia_chi_cu: them.dia_chi_cu }) });
      var moi = (r.ds || []).filter(function (z) { return z.name === r.ma; })[0] || {};
      p.ma_dia_chi = r.ma; p.dia_chi = moi.dia_chi || dc; p.ten_dc = moi.ten_goi; p.lat = moi.lat; p.lng = moi.lng; p.phi_giao = 0; p.phi_nguon = '';
      p.phuong = moi.phuong || them.phuong; p.tinh = moi.tinh || them.tinh; p.dia_chi_cu = moi.dia_chi_cu || them.dia_chi_cu;
      /* Đơn đã có người nhận riêng thì tên, số máy tự tách chỉ vào sổ, không đè lên đơn (Codex #1342). */
      if (tach.sdt_nhan && !+p.nguoi_nhan_la_nguoi_dat && (p.ten_nhan || p.sdt_nhan)) { toast('Đã lưu người nhận vào sổ. Đơn giữ người nhận đang có.'); s.dong(); xong(); return; }
      if (moi.nguoi_nhan && htkTenTran(moi.nguoi_nhan) !== htkTenTran(p.ten)) { p.nguoi_nhan_la_nguoi_dat = 0; p.ten_nhan = moi.nguoi_nhan; p.sdt_nhan = moi.sdt_nhan || ''; }
      else if (tach.sdt_nhan) { p.nguoi_nhan_la_nguoi_dat = 0; p.ten_nhan = ''; p.sdt_nhan = tach.sdt_nhan; }
      if (tach.sdt_nhan) toast(htkBaoTachNhan(p));
      s.dong(); xong();
    } catch (e) { toast(htkLoi(e), 5000); this.disabled = false; }
  };
  var xo = b.querySelector('[data-xoa]');
  if (xo) xo.onclick = async function () {
    if (!(await confirmSheet('Xoá địa chỉ', 'Xoá "' + (a.ten_goi || '') + '" khỏi sổ địa chỉ của khách? Đơn cũ không đổi.', 'Xoá địa chỉ', true))) return;
    try {
      await api(HTK_D + 'bo_dia_chi', { ma: a.name });
      if (p.ma_dia_chi === a.name) { p.ma_dia_chi = ''; p.dia_chi = ''; p.ten_dc = ''; p.phuong = ''; p.tinh = ''; p.dia_chi_cu = ''; }
      s.dong(); xong();
    } catch (e) { toast(htkLoi(e)); }
  };
}

/* ==================== 4. Máy rộng: ba cột ==================== */

async function htkMay() {
  var conNay = vgbManNay(scrHopThu);
  var than = frame('Madeleine', '<div class="hk-m3"><div id="hkC1"></div><div id="hkC2"><div class="card"><div class="hk-tb">Chọn một hội thoại bên trái.</div></div></div><div id="hkC3"></div></div>', {
    phu: 'Chat tư vấn khách', action: htkIc('settings', 20) || '⚙', onAction: function () { go(scrCaiDatTroLy); }
  });
  htkNutChuong(than);
  var c1 = than.querySelector('#hkC1'), c2 = than.querySelector('#hkC2'), c3 = than.querySelector('#hkC3');
  var chon = '';
  /* tuMo: máy tự mở khách đầu danh sách, chưa ai đọc (v1116). */
  function mo(ht, tuMo) {
    htkXaNhap();
    chon = ht;
    c2.innerHTML = '<div class="hk-tb">Đang tải hội thoại...</div>';
    var cur = ht;   /* kênh đang trả lời: đổi trong cùng khung chat */
    var oKh = { con: function () { return o.con(); }, quaHt: function (h2) { htkDoiKenh(c2, h2, o); }, doiHoSo: function () { htkNapDs(c1, oDs); htkNapHt(c2, cur, o, 1); } };
    var o = { cuon: c2, tuMo: tuMo === 1 ? 1 : 0, khach: function (tab) { htkVeKhach(c3, cur, tab, oKh); }, sauGui: function () { htkNapDs(c1, oDs); },
      tinMoi: function () { htkNapDs(c1, { con: conNay, chon: mo, dangChon: oDs.dangChon, ngam: 1 }); },
      /* Đánh dấu chưa đọc xong thì khép khung chat: để mở thì chạm vào lại thành đã đọc. */
      dong: function () {
        if (!o.con()) { oDs.lai(); return; }
        htkXaNhap();
        chon = ''; HTK_MO = null; c2.hkM = null; c2.hkHt = ''; c2.hkLuot = {};
        c2.innerHTML = '<div class="card"><div class="hk-tb">Đã đưa khách trở lại Chưa trả lời. Chọn một hội thoại bên trái.</div></div>';
        if (HTK_S2) { HTK_S2.dong = 1; HTK_S2 = null; }
        c3.hkLuotKh = {}; c3.innerHTML = '';
        oDs.lai();
      },
      sang: function (moi) { mo(moi); htkNapDs(c1, { con: conNay, chon: mo, dangChon: oDs.dangChon, ngam: 1 }); },
      doiHt: function (h2) {
        chon = cur = h2;
        /* Đang soạn đơn hay đang gõ ghi chú thì để yên cột khách. */
        var gc = c3.querySelector('.hk-o textarea');
        if (HTK_S2 && !HTK_S2.dong) { htkNhapSang(HTK_S2, h2); return; }
        if (gc && gc.value.trim()) return;
        htkVeKhach(c3, cur, 0, oKh);
      } };
    o.con = function () { return chon === cur && c2.isConnected; };
    htkNapHt(c2, ht, o);
    htkVeKhach(c3, ht, 0, oKh);
  }
  var oDs = { con: conNay, chon: mo, dangChon: function () { return chon; } };
  oDs.lai = function () { return htkNapDs(c1, { con: conNay, chon: mo, dangChon: oDs.dangChon, ngam: 1 }); };
  await htkNapDs(c1, oDs);
  htkHen(c1, 15000, function () { return htkNapDs(c1, { con: conNay, chon: mo, dangChon: oDs.dangChon, ngam: 1 }); }, conNay);
  if (!chon && c1.hkDs && c1.hkDs.length) {
    mo(c1.hkDs[0].name, 1);
    var r = c1.querySelector('.hk-d'); if (r) r.classList.add('chon');
  }
}

/* ==================== 5. Giai đoạn khách ==================== */

async function scrGiaiDoanKhach() {
  htkCss();
  var conNay = vgbManNay(scrGiaiDoanKhach);
  var than = frame('Giai đoạn khách', '<div id="hkGd"><div class="hk-tb">Đang tải...</div></div>');
  var el = than.querySelector('#hkGd');
  var d;
  try { d = await api(HTK_M + 'giai_doan', { kenh: HTK_GD.kenh, so_ngay: HTK_GD.so_ngay }); }
  catch (e) {
    if (!conNay()) return;
    el.innerHTML = '<div class="card"><div class="hk-tb loi">Chưa tải được: ' + h(htkLoi(e)) + '</div></div>';
    return;
  }
  if (!conNay()) return;
  var tong = d.pheu.reduce(function (a, x) { return a + x.so; }, 0);
  var max = Math.max.apply(null, d.pheu.map(function (x) { return x.so; }).concat([d.hua, 1]));
  var html = '<div class="hk-lcg">' + locGon([{ ten: 'Kênh', tap: HTK_GD.kenh || '', html: '<div class="chips"><button class="chip' + (!HTK_GD.kenh ? ' on' : '') + '" data-kenh="">Mọi kênh</button>' + d.kenh.map(function (k) {
    return '<button class="chip' + (HTK_GD.kenh === k.ma ? ' on' : '') + '" data-kenh="' + k.ma + '">' + htkLogo(k.ma, 16) + h(k.ten) + '</button>';
  }).join('') + '</div>' }, { ten: 'Khoảng ngày', ngay: 1, html: '<div class="chips">' + d.loc_ngay.map(function (x) {
    return '<button class="chip' + (+HTK_GD.so_ngay === +x.ma ? ' on' : '') + '" data-ngay="' + x.ma + '">' + h(x.ten) + '</button>';
  }).join('') + '</div>' }]) + '</div>';
  html += '<div class="card hk-pheu">' + d.pheu.map(function (x) {
    return '<div class="h" data-gd="' + h(x.ma) + '" role="button" tabindex="0" data-phim="1" title="' + h(x.giai_thich) + '"><span>' + h(x.ma) + '</span><i style="width:' + Math.round(140 * x.so / max) + 'px"></i><b>' + x.so + '</b></div>';
  }).join('') + '<div class="h" data-hua role="button" tabindex="0" data-phim="1"><span>Hứa nhắn lại</span><i style="width:' + Math.round(140 * d.hua / max) + 'px;background:var(--ui-cho,#e0a43a)"></i><b>' + d.hua + '</b></div>' +
    '<div class="hk-nh" style="padding:8px 0 0">Bấm một dòng để xem khách ở giai đoạn đó. ' + (tong ? (d.pheu[4].so + ' trên ' + tong + ' lần hỏi đã nhận bánh.') : 'Chưa có lần hỏi nào trong khoảng này.') + '</div></div>';
  html += '<div class="sec">Cần làm hôm nay <i>· ' + d.can_lam.length + ' khách</i></div><div class="card">' +
    (d.can_lam.length ? d.can_lam.map(function (r) { return htkDong(r); }).join('') : '<div class="hk-tb">Không còn khách nào cần làm. Chưa trả lời, hứa nhắn lại tới giờ và chờ thanh toán quá 1 giờ sẽ hiện ở đây.</div>') + '</div>';
  el.innerHTML = html;
  el.querySelectorAll('[data-kenh]').forEach(function (b) { b.onclick = function () { HTK_GD.kenh = b.dataset.kenh; scrGiaiDoanKhach(); }; });
  el.querySelectorAll('[data-ngay]').forEach(function (b) { b.onclick = function () { HTK_GD.so_ngay = +b.dataset.ngay; scrGiaiDoanKhach(); }; });
  el.querySelectorAll('[data-gd]').forEach(function (b) {
    b.onclick = function () { htkLocSach(); HTK_LOC.giai_doan = b.dataset.gd; HTK_LOC.kenh = HTK_GD.kenh; HTK_LOC.so_ngay = HTK_GD.so_ngay; back(); };
  });
  var hu = el.querySelector('[data-hua]'); if (hu) hu.onclick = function () { htkLocSach(); HTK_LOC.tt = 'hua_nhan_lai'; HTK_LOC.kenh = HTK_GD.kenh; HTK_LOC.so_ngay = HTK_GD.so_ngay; back(); };
  el.querySelectorAll('.hk-d').forEach(function (r) { r.onclick = function () { var ht = r.dataset.ht; go(function () { return scrHoiThoai(ht); }); }; });
}

/* ==================== 6. Cài đặt trợ lý ==================== */

async function scrCaiDatTroLy() {
  htkCss();
  var conNay = vgbManNay(scrCaiDatTroLy);
  var than = frame('Trợ lý trả lời khách', '<div id="hkCd"><div class="hk-tb">Đang tải cài đặt...</div></div>');
  var el = than.querySelector('#hkCd');
  var c;
  try { c = await api(HTK_M + 'cai_dat', {}); }
  catch (e) {
    if (!conNay()) return;
    el.innerHTML = '<div class="card"><div class="hk-tb loi">Chưa tải được cài đặt: ' + h(htkLoi(e)) + '</div></div>';
    return;
  }
  if (!conNay()) return;
  htkVeCaiDat(el, c);
}

/* v1032 (anh Việt 24/12/2026: "làm một cái ô tìm kiếm... cái màn này dài quá"): ô tìm trên màn cài đặt.
   THUẦN: ds là các dòng của màn theo thứ tự, mỗi dòng { muc, phu, chu, loai, lien, the }. muc, phu là tiêu đề mục
   và tiêu đề con; loai: '' dòng thường, 'phu' chính tiêu đề con, 'luu' nút Lưu của thẻ; lien: các lựa chọn của
   cùng một câu hỏi phải hiện cùng nhau; the: số thứ tự thẻ. Trả mảng đúng/sai theo từng dòng.
   Khớp tên mục thì hiện cả mục. Còn dòng nào của thẻ hiện thì nút Lưu của thẻ đó phải hiện: gạt công tắc mà
   không thấy nút lưu là mất thay đổi. */
function htkCdKhop(ds, tim) {
  if (!String(tim || '').trim()) return ds.map(function () { return true; });
  var r = ds.map(function (x) {
    if (x.loai) return false;
    return !!((x.muc && vgbKhop(x.muc, tim)) || (x.phu && vgbKhop(x.phu, tim)) || vgbKhop([x.muc, x.phu, x.chu], tim));
  });
  function co(f) { return ds.some(function (y, j) { return r[j] && !y.loai && f(y); }); }
  return ds.map(function (x, i) {
    if (x.loai === 'phu') return co(function (y) { return y.the === x.the && y.phu === x.phu; });
    if (x.loai === 'luu') return co(function (y) { return y.the === x.the; });
    return r[i] || !!(x.lien && co(function (y) { return y.the === x.the && y.lien === x.lien; }));
  });
}
/* Chữ của một dòng để tìm: chữ trên màn cộng chữ đang nằm trong ô gõ (tên mục sổ tay, tiêu đề form), trừ ô khoá.
   Cụm chọn nguồn tin Meta, Pancake chỉ so tên lựa chọn, vì lời giải thích của Meta nhắc cả Facebook lẫn Instagram. */
function htkCdChu(d) {
  var nguon = d.querySelectorAll('[data-knnguon] b');
  if (nguon.length) return Array.prototype.map.call(nguon, function (b) { return b.textContent; }).join(' ');
  /* Ghép từng mẩu chữ bằng dấu cách: textContent dính liền "24 giờ3 ngày" thì gõ "3 ngày" không ra. */
  function gom(n) { return n.nodeType === 3 ? n.nodeValue : Array.prototype.map.call(n.childNodes || [], gom).join(' '); }
  return gom(d) + ' ' + Array.prototype.map.call(d.querySelectorAll('input:not([type=password]),textarea'), function (o) { return o.value; }).join(' ');
}
/* Ẩn, hiện trên chính các dòng đã vẽ, không gỡ khỏi trang: chữ đang gõ và nút Lưu vẫn đọc đủ mọi ô. */
function htkCdLoc(el) {
  var tim = el.hkTim || '', ds = [], nut = [], tieuDe = null, dau = [];
  var than = el.querySelector('[data-cdthan]');
  if (!than) return;
  Array.prototype.forEach.call(than.children, function (k, the) {
    if (k.classList.contains('sec')) { tieuDe = k; return; }
    var muc = tieuDe ? tieuDe.textContent : '', phu = '';
    dau.push({ the: the, card: k, sec: tieuDe });
    tieuDe = null;
    Array.prototype.forEach.call(k.children, function (d) {
      var laPhu = d.classList.contains('sec2') || (d.classList.contains('hk-o') && d.children.length === 1 && d.children[0].tagName === 'LABEL');
      if (laPhu) phu = d.textContent;
      ds.push({ muc: muc, phu: phu, chu: htkCdChu(d), the: the, loai: laPhu ? 'phu' : d.querySelector('[data-luukn]') ? 'luu' : '', lien: d.classList.contains('hk-cd') ? 'chon' : '' });
      nut.push(d);
    });
  });
  var hien = htkCdKhop(ds, tim), so = 0;
  hien.forEach(function (v, i) { nut[i].classList.toggle('hk-an', !v); if (v) so++; });
  dau.forEach(function (x) {
    var co = ds.some(function (y, i) { return y.the === x.the && hien[i]; });
    x.card.classList.toggle('hk-an', !co);
    if (x.sec) x.sec.classList.toggle('hk-an', !co);
  });
  el.querySelector('[data-cdrong]').classList.toggle('hk-an', so > 0);
  el.querySelector('[data-cdxoa]').classList.toggle('hk-an', !tim);
}
function htkCdTimGan(el) {
  var o = el.querySelector('[data-cdtim]'), xoa = el.querySelector('[data-cdxoa]');
  o.oninput = function () {
    el.hkTim = o.value;
    htkCdLoc(el);
    var cuon = el.closest('.vb'); if (cuon) cuon.scrollTop = 0;
  };
  function bo() { o.value = ''; o.oninput(); }
  xoa.onclick = bo;
  el.querySelector('[data-cdhet]').onclick = bo;
  if (el.hkTim) htkCdLoc(el); /* vẽ lại khi đang tìm: giữ kết quả đang lọc */
}

function htkVeCaiDat(el, c) {
  var dangTim = !!document.activeElement && el.contains(document.activeElement) && document.activeElement.hasAttribute('data-cdtim');
  el.hkCd = c; /* bản cài đặt đang hiện, cho lời trả muộn của Lưu kết nối vẽ đúng bản */
  var sua = !!c.duoc_sua;
  var html = '';
  if (!sua) html += '<div class="card"><div class="hk-tb">Bạn đang xem. Chỉ giám đốc, quản lý Sales và quản trị hệ thống sửa được cài đặt này.</div></div>';
  html += '<div class="card"><div class="hk-g"><div class="g"><b>Bật trợ lý</b><span>' + (c.tro_ly_bat ? 'Đang bật: trợ lý soạn câu trả lời cho tin khách mới' : 'Đang tắt: Sales tự trả lời mọi tin') + '</span></div>' +
    '<button class="hk-ct' + (c.tro_ly_bat ? ' on' : '') + '" role="switch" aria-checked="' + (c.tro_ly_bat ? 'true' : 'false') + '" data-trolybat' + (sua ? '' : ' disabled') + '><i></i></button></div></div>';
  html += '<div class="sec">Cách nói với khách</div><div class="card" data-cachnoi></div>';
  /* v777: Gợi ý cho Sales và Tự điền nháp đơn, mặc định tắt. Không gửi gì cho khách. */
  html += '<div class="sec">Gợi ý cho Sales</div><div class="card">' +
    '<div class="hk-g"><div class="g"><b>Gợi ý cho Sales</b><span>' + (c.goi_y_bat ? 'Đang bật: sau mỗi tin khách, trợ lý xếp loại chat (Hỏi mua, Chốt đơn, Khiếu nại...), tóm tắt và gợi ý việc nên làm. Chỉ Sales thấy.' :
      'Đang tắt: không xếp loại chat, không có bong bóng gợi ý.') + '</span></div>' +
    '<button class="hk-ct' + (c.goi_y_bat ? ' on' : '') + '" role="switch" aria-checked="' + (c.goi_y_bat ? 'true' : 'false') + '" aria-label="Gợi ý cho Sales" data-goiybat' + (sua ? '' : ' disabled') + '><i></i></button></div>' +
    '<div class="hk-g"><div class="g"><b>Tự điền nháp đơn</b><span>' + (!c.goi_y_bat ? 'Cần bật Gợi ý cho Sales trước.' : c.tu_dien_bat ? 'Đang bật: khách nhắn tới đâu, thẻ Tạo đơn tự điền tới đó (chỉ ô còn trống, viền xanh AI điền).' :
      'Đang tắt: Sales bấm Điền từ chat như cũ.') + '</span></div>' +
    '<button class="hk-ct' + (c.tu_dien_bat ? ' on' : '') + '" role="switch" aria-checked="' + (c.tu_dien_bat ? 'true' : 'false') + '" aria-label="Tự điền nháp đơn" data-tudienbat' + (sua && c.goi_y_bat ? '' : ' disabled') + '><i></i></button></div>' +
    '<div class="hk-nh">Trợ lý đọc khoảng một phút sau tin cuối của khách, dùng chung lượt của Điền từ chat. Hết lượt trong ngày thì Sales làm tay như cũ.</div></div>';
  html += '<div class="sec">Trợ lý trả lời thế nào</div><div class="card">' + c.che_do_ds.map(function (x) {
    return '<div class="hk-cd' + (c.che_do === x.ma ? ' on' : '') + '" data-chedo="' + x.ma + '" role="radio" aria-checked="' + (c.che_do === x.ma) + '" tabindex="0"><div class="r"></div><div><b>' + h(x.ten) + '</b><span>' + h(x.giai_thich) + '</span></div></div>';
  }).join('') + '</div>';
  html += '<div class="sec">Tin quan trọng luôn chờ duyệt</div><div class="card">' + c.quan_trong_ds.map(function (x) {
    var on = c.quan_trong.indexOf(x.ma) >= 0 || !!x.luon;
    return '<div class="hk-g"><div class="g"><b>' + h(x.ten) + '</b><span>' + h(x.giai_thich) + (x.luon ? ' Luôn chờ duyệt, không tắt được.' : '') + '</span></div>' +
      '<button class="hk-ct' + (on ? ' on' : '') + '" role="switch" aria-checked="' + on + '" aria-label="' + h(x.ten) + '" data-qt="' + x.ma + '"' + (x.luon || !sua ? ' disabled' : '') + '><i></i></button></div>';
  }).join('') + '<div class="hk-nh" style="padding-top:8px">Tin thuộc nhóm đang bật luôn chờ Sales duyệt, ở mọi chế độ.</div></div>';
  html += '<div class="sec">Trợ lý không bao giờ</div><div class="card"><div class="hk-gc" style="border:0">' +
    '· Gửi số tài khoản ngân hàng (chỉ gửi mã QR hoặc link thanh toán của đơn).\n· Hứa giảm giá ngoài chương trình đang chạy.\n· Nhận đơn quá số bánh còn nhận của ngày đó.\n· Trả lời khi không chắc: chuyển cho Sales kèm câu hẹn.</div></div>';
  html += '<div class="sec">Tự gửi theo kênh</div><div class="card">' + c.kenh.map(function (k) {
    var on = c.tu_dong_kenh.indexOf(k.ma) >= 0;
    var tt = !k.nhan ? 'Chưa bật nhận tin trên kênh này' : !k.gui ? 'Đang nhận tin, chưa bật gửi' : on ? 'Trợ lý được tự gửi theo chế độ ở trên' : 'Trợ lý chỉ soạn, Sales bấm Gửi';
    return '<div class="hk-g"><div class="hk-am" style="background:transparent">' + htkLogo(k.ma, 28) + '</div><div class="g"><b>' + h(k.ten) + '</b><span>' + tt + '</span></div>' +
      '<button class="hk-ct' + (on ? ' on' : '') + '" role="switch" aria-checked="' + on + '" data-tudong="' + k.ma + '"' + (sua ? '' : ' disabled') + '><i></i></button></div>';
  }).join('') + '<div class="hk-nh">Bật nhận và trả lời từng kênh ở mục Kết nối kênh cuối màn này (quản trị hệ thống), sau khi thử thật trên Trang. Kênh tắt tự gửi thì mọi câu trợ lý soạn đều chờ Sales duyệt.</div></div>';
  html += '<div class="sec">Giờ trợ lý làm việc</div><div class="card"><div class="hk-o2">' +
    '<div class="hk-o"><label>Từ</label><input type="time" data-o="gio_tu" value="' + h(c.gio_tu) + '"' + (sua ? '' : ' disabled') + '></div>' +
    '<div class="hk-o"><label>Đến</label><input type="time" data-o="gio_den" value="' + h(c.gio_den) + '"' + (sua ? '' : ' disabled') + '></div></div>' +
    '<div class="hk-nh" style="padding-top:4px">Ngoài giờ này trợ lý gửi Câu hẹn ngoài giờ (mục bên dưới).</div></div>';
  html += htkTinTdHtml(c, sua);
  html += htkNhanLaiHtml(c, sua);
  html += htkFormCdHtml(c, sua);
  html += '<div class="sec">Trợ lý học từ đâu</div><div class="card">' +
    /* v811 (#774 mục 7): tư liệu mới, mặc định tắt (mùa Noel). */
    '<div class="hk-g"><div class="g"><b>Skill và trí nhớ</b><span>' + (c.tl_tu_lieu_moi ? 'Đang bật: trợ lý trả lời theo skill rút từ cách Sales nhắn khách (câu ngắn, hỏi một ý, không hẹn suông); đọc mô tả món khách nhắc, Sổ địa chỉ của khách đã nối hồ sơ, số bánh còn nhận của ngày khách nói, ưu đãi đơn đầu web, câu mẫu đã duyệt và sổ tay chia mục.' :
      'Đang tắt: trợ lý chỉ đọc tên, giá món và ô Sổ tay Sales như cũ.') + '</span></div>' +
    '<button class="hk-ct' + (c.tl_tu_lieu_moi ? ' on' : '') + '" role="switch" aria-checked="' + (c.tl_tu_lieu_moi ? 'true' : 'false') + '" aria-label="Skill và trí nhớ" data-tlmoi' + (sua ? '' : ' disabled') + '><i></i></button></div>' +
    '<div class="hk-kv"><span>Bảng giá, món đang bán trong hệ thống</span>' + htkTt('xa', 'Tự lấy') + '</div>' +
    '<div class="hk-kv"><span>Sổ tay Sales (bên dưới)</span>' + htkTt(c.so_tay || (c.so_tay_muc || []).length ? 'xa' : 'va', c.so_tay || (c.so_tay_muc || []).length ? 'Đã có' : 'Chưa có') + '</div>' +
    '<div class="hk-o"><label>Sổ tay chung: giá, chính sách giao, câu hay trả lời. Mỗi câu mẫu mở đầu bằng dòng "## Tên câu" để Sales chèn nhanh.</label>' +
    '<textarea rows="10" data-o="so_tay"' + (sua ? '' : ' disabled') + ' placeholder="## Chào khách mới&#10;Dạ The Vagabond chào anh/chị ạ...">' + h(c.so_tay) + '</textarea></div>' +
    htkMucSoTayHtml(c, sua) +
    '<div class="nu" style="display:flex;gap:8px;flex-wrap:wrap;padding:4px 16px 16px"><button class="hk-nb" data-camau>' + htkIc('book-open', 16) + 'Câu mẫu trợ lý</button>' +
    '<button class="hk-nb" data-bode>' + htkIc('flask-conical', 16) + 'Bộ đề, so mô hình</button></div></div>';
  if (sua) html += htkKetNoiHtml(c, !!el.hkKnLuu);
  if (htkKnChuRieng(c.ket_noi) && !(sua && c.ket_noi.sua)) html += '<div class="sec">Zalo riêng của bạn</div><div class="card">' + htkRiengHtml(c.ket_noi, !!el.hkKnLuu) + htkKnNutLuu(!!el.hkKnLuu) + '</div>';
  el.innerHTML = '<div class="hk-tim hk-timd">' + htkIc('search', 18) + '<input type="search" data-cdtim autocomplete="off" enterkeyhint="search" placeholder="Tìm cài đặt: Instagram, giờ, sổ tay..." aria-label="Tìm trong cài đặt" value="' + h(el.hkTim || '') + '">' +
    '<button type="button" class="hk-timx hk-an" data-cdxoa aria-label="Xoá chữ đang tìm">' + htkIc('x', 18) + '</button></div>' +
    '<div data-cdthan>' + html + '</div>' +
    '<div class="card hk-an" data-cdrong><div class="hk-tb">Không có cài đặt nào khớp. Thử chữ ngắn hơn, ví dụ tên kênh.</div><div class="hk-o"><button type="button" class="hk-nb" data-cdhet>Hiện lại tất cả</button></div></div>';
  htkCnVe(el);
  htkCdTimGan(el);
  if (dangTim) el.querySelector('[data-cdtim]').focus({ preventScroll: true });
  el.querySelector('[data-camau]').onclick = function () { go(scrCauMauTroLy); };
  el.querySelector('[data-bode]').onclick = function () { go(scrBoDeTroLy); };
  htkKetNoiGan(el, c);
  if (sua) {
    el.querySelector('[data-trolybat]').onclick = function () { c.tro_ly_bat = c.tro_ly_bat ? 0 : 1; htkVeCaiDat(el, htkGiuO(el, c)); };
    el.querySelector('[data-tlmoi]').onclick = function () { c.tl_tu_lieu_moi = c.tl_tu_lieu_moi ? 0 : 1; htkVeCaiDat(el, htkGiuO(el, c)); };
    var mt = el.querySelector('[data-mthem]'); if (mt) mt.onclick = function () { htkGiuO(el, c); (c.so_tay_muc = c.so_tay_muc || []).push({ tieu_de: '', noi_dung: '' }); htkVeCaiDat(el, c); };
    el.querySelectorAll('[data-mxoa]').forEach(function (b) { b.onclick = function () { htkGiuO(el, c); c.so_tay_muc.splice(+b.dataset.mxoa, 1); htkVeCaiDat(el, c); }; });
    el.querySelector('[data-goiybat]').onclick = function () { c.goi_y_bat = c.goi_y_bat ? 0 : 1; if (!c.goi_y_bat) c.tu_dien_bat = 0; htkVeCaiDat(el, htkGiuO(el, c)); };
    el.querySelector('[data-tudienbat]').onclick = function () { if (!c.goi_y_bat) return; c.tu_dien_bat = c.tu_dien_bat ? 0 : 1; htkVeCaiDat(el, htkGiuO(el, c)); };
    el.querySelectorAll('[data-chedo]').forEach(function (b) { b.onclick = function () { c.che_do = b.dataset.chedo; htkVeCaiDat(el, htkGiuO(el, c)); }; });
    el.querySelectorAll('[data-qt]').forEach(function (b) {
      b.onclick = function () { if (b.disabled) return; var i = c.quan_trong.indexOf(b.dataset.qt); if (i >= 0) c.quan_trong.splice(i, 1); else c.quan_trong.push(b.dataset.qt); htkVeCaiDat(el, htkGiuO(el, c)); };
    });
    el.querySelectorAll('[data-tudong]').forEach(function (b) {
      b.onclick = function () { var i = c.tu_dong_kenh.indexOf(b.dataset.tudong); if (i >= 0) c.tu_dong_kenh.splice(i, 1); else c.tu_dong_kenh.push(b.dataset.tudong); htkVeCaiDat(el, htkGiuO(el, c)); };
    });
    htkTinTdGan(el, c);
    htkNhanLaiGan(el, c);
    htkFormCdGan(el, c);
    el.querySelectorAll('[data-dktrang]').forEach(function (dk) {
      dk.onclick = async function () {
        var chu = dk.textContent, so = dk.dataset.dktrang === 'sonneto';
        dk.disabled = true; dk.textContent = 'Đang đăng ký...';
        try {
          var r = await api(HTK_M + 'dang_ky_trang', so ? { hieu: 'sonneto' } : {});
          if (so && c.ket_noi) c.ket_noi.so_dang_ky = 1;
          var tt = so && el.querySelector('[data-sotrang]'); if (tt) tt.innerHTML = htkTt('xa', 'Đã đăng ký');
          toast('Đã đăng ký nhận tin Trang ' + (r.trang || '') + (r.ig ? ', Instagram @' + r.ig : ', Trang chưa nối Instagram') + '.', 5000);
        } catch (e) { toast(htkLoi(e), 8000); }
        dk.disabled = false; dk.textContent = chu;
      };
    });
    var vf = htkChanNut({ chan: 1 }, '<button class="btn" data-luucd>Lưu cài đặt</button>');
    vf.querySelector('[data-luucd]').onclick = async function () {
      htkGiuO(el, c);
      var b = this; b.disabled = true;
      try {
        var r = await api(HTK_M + 'luu_cai_dat', { du_lieu: JSON.stringify({ tro_ly_bat: c.tro_ly_bat, goi_y_bat: c.goi_y_bat ? 1 : 0, tu_dien_bat: c.tu_dien_bat ? 1 : 0, che_do: c.che_do, quan_trong: c.quan_trong, tu_dong_kenh: c.tu_dong_kenh,
          gio_tu: c.gio_tu, gio_den: c.gio_den, so_tay: c.so_tay, tin_tu_dong: htkTinTdGoi(c), link_danh_gia: c.link_danh_gia || [],
          nhan_lai: htkNhanLaiGoi(c), form_khach: htkFormCdGoi(c), tl_tu_lieu_moi: c.tl_tu_lieu_moi ? 1 : 0, so_tay_muc: c.so_tay_muc || [] }) });
        /* Công tắc, khoá ở mục Kết nối kênh lưu bằng nút riêng: chưa lưu thì giữ trên màn và nhắc. */
        var kn = c.ket_noi, doi = htkKnDuoc(kn) && htkKnDoi(el, kn);
        if (doi && r.ket_noi) { r.ket_noi.bat = kn.bat; r.ket_noi.pancake = kn.pancake; r.ket_noi.kenh = kn.kenh; r.ket_noi.rieng = kn.rieng; r.ket_noi.nhap = kn.nhap; r.ket_noi.doi = 1; r.ket_noi.goc = kn.goc; }
        htkVeCaiDat(el, r);
        /* v1025 (anh Việt 24/12): bật công tắc kênh rồi bấm Lưu cài đặt thì lưu luôn mục Kết nối kênh,
           không bắt tìm nút Lưu kết nối riêng (anh bật Trả lời Instagram mà không lưu). */
        var lk = doi && el.querySelector('[data-luukn]');
        if (lk && lk.onclick) await lk.onclick();
        else toast('Đã lưu cài đặt trợ lý.');
      } catch (e) { toast(htkLoi(e), 5000); }
      b.disabled = false;
    };
  }
}
/* v743 (anh Việt 08/12/2026): mục Kết nối kênh. Bật tắt từng kênh, khai Verify token và
   App Secret của Meta ngay trong app thay cho trang Desk. Chỉ quản trị hệ thống sửa
   được; người khác thấy tình trạng. Khoá không bao giờ xuống máy: ô luôn trống, gõ
   khoá mới để đổi, để trống là giữ khoá cũ. */
/* THUẦN: mọi công tắc của mục Kết nối kênh, đúng tên ô ở máy chủ. */
function htkKnCongTac(kn) {
  var ra = { bat: kn.bat ? 1 : 0 };
  (kn.pancake || []).forEach(function (p) { if (p.o_nguon) ra[p.o_nguon] = p.nguon; });
  (kn.kenh || []).forEach(function (k) { ra[k.o_nhan] = k.nhan ? 1 : 0; if (k.o_gui) ra[k.o_gui] = k.gui ? 1 : 0; });
  if (kn.rieng) ra.zcr_chu = kn.rieng.chu || '';
  return ra;
}
/* v1082: chỉ gửi công tắc người dùng vừa đổi. Trước đây gửi cả bảng, màn mở từ trước lưu đè công tắc
   người khác vừa bật ở máy khác (26/12/2026 Trả lời TikTok tự tắt). */
function htkKnThayDoi(kn) {
  var nay = htkKnCongTac(kn), goc = kn.goc || {}, ra = {};
  Object.keys(nay).forEach(function (o) { if (nay[o] !== goc[o]) ra[o] = nay[o]; });
  return ra;
}
var HTK_KN_KHOA = [
  { o: 'meta_verify_token', ten: 'Verify token Messenger', mo: 'Chuỗi tự đặt, không dấu cách. Dán y hệt vào ô Xác minh mã khi khai Webhook trên Meta.' },
  { o: 'meta_app_secret', ten: 'App Secret của ứng dụng Meta', mo: 'Lấy ở Meta for Developers, ứng dụng Vagabond ERP, Cài đặt ứng dụng, Thông tin cơ bản, Khoá bí mật của ứng dụng.' }
];
/* v964 (anh Việt 22/12/2026): Facebook, Instagram chọn lấy tin từ Meta hay từ Pancake, từng kênh.
   v979: TikTok chỉ có đường Pancake (o_nguon trống) nên không vẽ hai lựa chọn. */
var HTK_KN_NGUON = [
  { ma: 'Meta', ten: 'Meta', mo: 'Tin vào thẳng từ Facebook, Instagram. Cần Meta duyệt ứng dụng.' },
  { ma: 'Pancake', ten: 'Pancake', mo: 'Hệ thống lấy tin từ Pancake mỗi phút, trả lời đi qua Pancake. Cần gói Pancake đang dùng.' }
];
/* THUẦN: tình trạng lần hỏi Pancake gần nhất của kênh. */
function htkPcTt(p) {
  if (p.nguon !== 'Pancake') return '';
  var tt = p.tt || {};
  if (!tt.luc) return '<div class="hk-kv"><span>Lần lấy tin gần nhất</span>' + htkTt('xm', 'Chưa có') + '</div>';
  return '<div class="hk-kv"><span>Lần lấy tin gần nhất ' + h(htkGio(tt.luc)) + '</span>' + htkTt(tt.ok ? 'xa' : 'do', tt.ok ? 'Lấy được' : 'Bị lỗi') + '</div>' +
    (tt.ok ? '' : '<div class="hk-nh" style="padding:4px 16px 8px;color:var(--ui-loi,#c0392b)">' + h(tt.chu || '') + '</div>');
}
function htkPcHtml(kn, sua, dang) {
  var nhap = kn.nhap || {}, khoaLai = !sua || dang;
  return (kn.pancake || []).map(function (p) {
    var html = !p.o_nguon ? '<div class="sec2" style="padding:12px 16px 0;font-weight:600">' + h(p.ten) + ' lấy tin từ Pancake</div>' :
      '<div class="sec2" style="padding:12px 16px 0;font-weight:600">' + h(p.ten) + ' lấy tin từ</div>' +
      '<div role="radiogroup" aria-label="' + h(p.ten) + ' lấy tin từ">' + HTK_KN_NGUON.map(function (x) {
        var on = p.nguon === x.ma;
        return '<div class="hk-cd' + (on ? ' on' : '') + '" data-knnguon="' + p.o_nguon + '" data-gt="' + x.ma + '" role="radio" aria-checked="' + on + '"' + (khoaLai ? ' aria-disabled="true"' : ' tabindex="0"') + '><div class="r"></div><div><b>' + x.ten + '</b><span>' + h(x.mo) + '</span></div></div>';
      }).join('') + '</div>';
    if (p.nguon !== 'Pancake') return html;
    var tr = nhap[p.o_trang] !== undefined ? nhap[p.o_trang] : p.trang;
    html += '<div class="hk-o"><label>Mã trang trên Pancake</label><input inputmode="text" autocomplete="off" data-kntrang="' + p.o_trang + '" value="' + h(tr || '') + '"' + (khoaLai ? ' disabled' : '') + ' placeholder="' + ({ instagram: 'igo_ và dãy số', tiktok: 'ttm_ và dãy chữ số', zalo_cn: 'pzl_ và dãy số', zalo_rieng: 'pzl_ và dãy số' }[p.kenh] || 'Dãy số của trang') + '"></div>';
    html += '<div class="hk-o"><label>Mã truy cập trang ' + htkTt(p.co_ma ? 'xa' : 'xm', p.co_ma ? 'Đã khai' : 'Chưa khai') + '</label>' +
      (sua ? '<input type="password" autocomplete="new-password" data-knkhoa="' + p.o_ma + '"' + (dang ? ' disabled' : '') + ' value="' + h(nhap[p.o_ma] || '') + '" placeholder="' + (p.co_ma ? 'Đã khai. Dán mã mới để đổi' : 'Dán mã rồi bấm Lưu kết nối') + '">' : '') +
      '<div class="hk-nh" style="padding:4px 0 0">Lấy ở Pancake: mở trang, Cài đặt trang, Công cụ, ô Public API access token, bấm Tạo Token rồi Sao chép. Mỗi trang một mã. Cần quyền quản trị trang.</div></div>' + htkPcTt(p);
    if (p.kenh === 'zalo_cn') html += '<div class="hk-nh" style="padding:4px 16px 8px">Nhận tin nhắn riêng và nhóm chat của số Zalo tiệm. Nhân viên của tiệm nhắn riêng thì không đưa vào app. Người hay nhóm không liên quan tới khách thì bấm Việc khác, Không phải khách.</div>' +
      '<div class="hk-o"><button class="btn gh" data-kpkds style="width:100%">Xem người, nhóm không phải khách</button></div>';
    if (p.kenh === 'zalo_rieng' && (kn.rieng || {}).la_chu) html += '<div class="hk-o"><button class="btn gh" data-kpkds style="width:100%">Xem người, nhóm không phải khách</button></div>';
    if (sua) html += '<div class="hk-o"><button class="btn gh" data-pcthu="' + p.kenh + '" style="width:100%"' + (dang ? ' disabled' : '') + '>Thử kết nối Pancake</button></div>';
    return html;
  }).join('');
}
/* v749 (anh Việt 08/12/2026, tin "Hi em" không vào ERP): lần gần nhất Zalo gửi tin về
   máy chủ, khớp chữ ký hay bị từ chối vì sao, để biết ngay chỗ tắc. */
function htkZaloKy(z) {
  if (!z || !z.luc) return '<div class="hk-kv"><span>Tin Zalo gửi về</span>' + htkTt('xm', 'Chưa có tin') + '</div>';
  if (z.dung) return '<div class="hk-kv"><span>Tin Zalo gửi về lúc ' + h(htkGio(z.luc)) + '</span>' + htkTt('xa', 'Nhận được') + '</div>';
  return '<div class="hk-kv"><span>Tin Zalo gửi về lúc ' + h(htkGio(z.luc)) + '</span>' + htkTt('do', 'Bị từ chối') + '</div>' +
    '<div class="hk-nh" style="padding:4px 16px 8px;color:var(--ui-loi,#c0392b)">' + h(z.chu || 'Chữ ký của Zalo không khớp.') + '</div>';
}
function htkKnTt(kn, k) {
  if (!kn.bat) return 'Madeleine đang tắt';
  if (k.ma === 'form_qc') return k.nhan ? 'Máy lấy khách mới 5 phút một lần, Sales gọi hoặc nhắn Zalo' : 'Đang tắt';
  if (k.nhan && k.gui) return 'Nhận tin và trả lời trong app';
  if (k.nhan) return 'Chỉ nhận tin, trả lời trên Pancake';
  return 'Đang tắt';
}
/* dang: màn này đang chờ máy chủ lưu mục Kết nối kênh (cờ el.hkKnLuu gắn theo màn, sống
   qua các lần vẽ lại, không dính sang màn mở sau): khoá công tắc, ô khoá và nút Lưu kết
   nối để lời trả của lần lưu không xoá thay đổi mới (Codex #680 vòng 2, 3). */
/* v1144 (anh Việt 28/12/2026): Zalo riêng của một người, chỉ người đó đọc được chat trên tài khoản của mình.
   Quản trị khai được, chủ số Zalo cũng tự khai được phần này trên tài khoản của mình. Máy chủ chặn, màn chỉ hiện. THUẦN. */
function htkKnChuRieng(kn) { return !!(kn && kn.rieng && kn.rieng.la_chu); }
function htkKnDuoc(kn) { return !!kn && (!!kn.sua || htkKnChuRieng(kn)); }
function htkKnNutLuu(dang) {
  return '<div class="hk-o"><button class="btn" data-luukn style="width:100%"' + (dang ? ' disabled>Đang lưu...' : '>Lưu kết nối') + '</button></div>';
}
/* THUẦN: lần hỏi Meta gần nhất về form quảng cáo. */
function htkFormTt(kn, k) {
  var tt = kn.form_qc || {};
  if (!k.nhan) return '';
  if (!tt.luc) return '<div class="hk-kv"><span>Lần lấy khách gần nhất</span>' + htkTt('xm', 'Chưa có') + '</div>';
  return '<div class="hk-kv"><span>Lần lấy khách gần nhất ' + h(htkGio(tt.luc)) + '</span>' + htkTt(+tt.ok ? 'xa' : 'do', +tt.ok ? 'Lấy được' : 'Bị lỗi') + '</div>' +
    (+tt.ok ? '' : '<div class="hk-nh" style="padding:4px 16px 8px;color:var(--ui-loi,#c0392b)">' + h(tt.chu || '') + '</div>');
}
function htkKnKenhHtml(ds, kn, dis) {
  return ds.map(function (k) {
    return '<div class="hk-g"><div class="hk-am" style="background:transparent">' + htkLogo(k.ma, 28) + '</div><div class="g"><b>' + h(k.ten) + '</b><span>' + htkKnTt(kn, k) + '</span></div>' +
      '<div class="hk-sw"><button class="hk-ct' + (k.nhan ? ' on' : '') + '" role="switch" aria-checked="' + (k.nhan ? 'true' : 'false') + '" aria-label="Nhận tin ' + h(k.ten) + '" data-kn="' + k.o_nhan + '"' + dis + '><i></i></button><span>Nhận</span></div>' +
      (!k.o_gui ? '</div>' + htkFormTt(kn, k) : '<div class="hk-sw"><button class="hk-ct' + (k.gui ? ' on' : '') + '" role="switch" aria-checked="' + (k.gui ? 'true' : 'false') + '" aria-label="Trả lời ' + h(k.ten) + ' từ hệ thống" data-kn="' + k.o_gui + '"' + dis + '><i></i></button><span>Trả lời</span></div></div>');
  }).join('');
}
function htkRiengHtml(kn, dang) {
  var r = kn.rieng || {}, dis = dang ? ' disabled' : '';
  return '<div class="sec2" style="padding:12px 16px 0;font-weight:600">Zalo riêng, chỉ một người xem</div>' +
    '<div class="hk-nh" style="padding:4px 16px 8px">Chat của số Zalo này chỉ hiện trên tài khoản của người được chọn. Sales khác, quản lý, quản trị và trợ lý không xem được. Hồ sơ khách và đơn hàng vẫn dùng chung.</div>' +
    '<div class="hk-g"><div class="g"><b>Người xem được</b><span>' + h(r.ten || r.chu || 'Chưa chọn. Chọn người trước, rồi mới bật Nhận') + (r.duoc_doi ? '' : '. Chỉ chính người này đổi được') + '</span></div>' +
    '<button class="hk-nb" data-knchu' + (dang || !r.duoc_doi ? ' disabled' : '') + '>' + (r.chu ? 'Đổi' : 'Chọn') + '</button></div>' +
    htkKnKenhHtml((kn.kenh || []).filter(function (k) { return k.ma === 'zalo_rieng'; }), kn, dis) +
    htkPcHtml(Object.assign({}, kn, { pancake: (kn.pancake || []).filter(function (p) { return p.kenh === 'zalo_rieng'; }) }), 1, dang);
}
function htkKetNoiHtml(c, dang) {
  var kn = c.ket_noi;
  if (!kn) return '';
  var sua = !!kn.sua, khoa = kn.khoa || {}, nhap = kn.nhap || {};
  var dis = sua && !dang ? '' : ' disabled';
  var html = '<div class="sec">Kết nối kênh</div><div class="card">';
  if (!sua) html += '<div class="hk-tb">Chỉ quản trị hệ thống bật kênh và khai khoá. Bạn đang xem tình trạng.</div>';
  html += '<div class="hk-g"><div class="g"><b>Bật Madeleine</b><span>' + (kn.bat ? 'Đang bật: hệ thống ghi tin mới của các kênh đang nhận' : 'Đang tắt: hệ thống không ghi tin mới từ kênh nào') + '</span></div>' +
    '<button class="hk-ct' + (kn.bat ? ' on' : '') + '" role="switch" aria-checked="' + (kn.bat ? 'true' : 'false') + '" aria-label="Bật Madeleine" data-kn="bat"' + dis + '><i></i></button></div>';
  html += htkKnKenhHtml(kn.kenh.filter(function (k) { return k.ma !== 'zalo_rieng'; }), kn, dis);
  html += '<div class="hk-nh" style="padding:8px 16px">Nhận: tin khách nhắn kênh đó hiện trong Madeleine. Trả lời: Sales gửi được tin từ app; tắt thì trả lời trên Pancake.</div>';
  html += htkPcHtml(Object.assign({}, kn, { pancake: (kn.pancake || []).filter(function (p) { return p.kenh !== 'zalo_rieng'; }) }), sua, dang);
  if (sua && kn.rieng) html += htkRiengHtml(kn, dang);
  html += '<div class="sec2" style="padding:12px 16px 0;font-weight:600">Facebook và Instagram (Meta)</div>';
  html += HTK_KN_KHOA.map(function (x) {
    var co = !!khoa[x.o];
    var mo = x.mo + (x.o === 'meta_app_secret' && !co ? (khoa.wa_app_secret ? ' Đang để trống: dùng App Secret của mục WhatsApp.' : ' Mục WhatsApp cũng chưa có App Secret.') : '');
    return '<div class="hk-o"><label>' + h(x.ten) + ' ' + htkTt(co ? 'xa' : 'xm', co ? 'Đã khai' : 'Chưa khai') + '</label>' +
      (sua ? '<input type="password" autocomplete="new-password" data-knkhoa="' + x.o + '"' + (dang ? ' disabled' : '') + ' value="' + h(nhap[x.o] || '') + '" placeholder="' + (co ? 'Đã khai. Gõ khoá mới để đổi' : 'Chưa khai. Gõ khoá rồi bấm Lưu kết nối') + '">' : '') +
      '<div class="hk-nh" style="padding:4px 0 0">' + h(mo) + '</div></div>';
  }).join('');
  html += '<div class="hk-o"><label>Địa chỉ nhận tin dán vào Meta (URL gọi lại)</label><input readonly value="' + h(location.origin + c.cua_nhan_meta) + '"></div>';
  html += '<div class="hk-g"><div class="g"><b>Đăng ký nhận tin Trang</b><span>Cho Meta gửi tin Messenger và Instagram của Trang về đây. Bấm sau khi tạo lại token Facebook có quyền nhắn tin; bấm lại nhiều lần không sao.</span></div></div>' +
    '<div class="hk-o"><button class="btn gh" data-dktrang="vagabond" style="width:100%">Đăng ký nhận tin Trang</button></div>';
  html += '<div class="hk-g"><div class="g"><b>Đăng ký nhận tin Trang Sonneto</b><span>Tin Facebook, Instagram của Sonneto vào hai kênh riêng. Đăng ký xong thì bật Nhận ở hai kênh Sonneto phía trên. Trợ lý và tin tự động không chạy ở hai kênh này, Sales trả lời.</span></div><span data-sotrang>' + htkTt(kn.so_dang_ky ? 'xa' : 'xm', kn.so_dang_ky ? 'Đã đăng ký' : 'Chưa đăng ký') + '</span></div>' +
    '<div class="hk-o"><button class="btn gh" data-dktrang="sonneto" style="width:100%">Đăng ký nhận tin Trang Sonneto</button></div>';
  html += '<div class="sec2" style="padding:12px 16px 0;font-weight:600">Zalo OA</div>' +
    '<div class="hk-kv"><span>Khoá bí mật OA (OA Secret Key)</span>' + htkTt(khoa.zalo_oa_khoa_webhook ? 'xa' : 'xm', khoa.zalo_oa_khoa_webhook ? 'Đã khai' : 'Chưa khai') + '</div>' +
    '<div class="hk-nh" style="padding:4px 16px 8px">Khoá Zalo khai ở Cài đặt lõi và API, nhóm Tin nhắn và cảnh báo.</div>' +
    htkZaloKy(kn.zalo_ky);
  if (sua) html += '<div class="hk-o"><button class="btn gh" data-cdloi style="width:100%">Mở Cài đặt lõi và API</button></div>' +
    htkKnNutLuu(dang);
  return html + '</div>';
}
function htkKnGiu(el, kn) {
  kn.nhap = kn.nhap || {};
  el.querySelectorAll('[data-knkhoa]').forEach(function (i) { kn.nhap[i.dataset.knkhoa] = i.value; });
  el.querySelectorAll('[data-kntrang]').forEach(function (i) { kn.nhap[i.dataset.kntrang] = i.value; });
}
/* Mục Kết nối kênh có thay đổi chưa bấm Lưu kết nối: đã bấm công tắc hoặc đang gõ khoá. */
function htkKnDoi(el, kn) {
  htkKnGiu(el, kn);
  return !!kn.doi || HTK_KN_KHOA.some(function (x) { return !!(kn.nhap[x.o] || '').trim(); }) ||
    (kn.pancake || []).some(function (p) { var tr = kn.nhap[p.o_trang]; return !!(kn.nhap[p.o_ma] || '').trim() || (tr !== undefined && tr.trim() !== (p.trang || '')); });
}
/* v1066: người đã bấm Không phải khách (Zalo cá nhân), chọn một người để nhận tin lại. */
async function htkKhongPhaiKhach() {
  try {
    var ds = await api(HTK_M + 'ds_khong_phai_khach', {});
    if (!ds.length) return toast('Chưa có ai được đánh dấu Không phải khách.');
    sheet('Người không phải khách', ds.map(function (x) { return { label: x.ten || 'Chưa rõ tên', phu: 'Bấm để nhận tin lại. Đánh dấu ' + htkGio(x.luc), value: x.ht }; }), null, async function (it) {
      try {
        await api(HTK_M + 'khong_phai_khach', { ht: it.value, bat: 0 });
        toast('Đã nhận lại. Người này nhắn tiếp thì tin vào app, kèm các tin vừa lỡ.');
      } catch (e) { toast(htkLoi(e), 5000); }
    }, ds.length > 8 ? 'tim' : '');
  } catch (e) { toast(htkLoi(e), 5000); }
}
function htkKetNoiGan(el, c) {
  var kn = c.ket_noi;
  if (kn && !kn.goc) kn.goc = htkKnCongTac(kn); /* vừa đọc từ máy chủ, chưa ai bấm gì trên màn này */
  el.querySelectorAll('[data-kpkds]').forEach(function (b) { b.onclick = htkKhongPhaiKhach; });
  if (!htkKnDuoc(kn)) return;
  var chu = el.querySelector('[data-knchu]');
  if (chu) chu.onclick = function () {
    if (el.hkKnLuu) return;
    htkChonSales(kn.rieng.chu, function (ma, ten) {
      kn.rieng.chu = ma; kn.rieng.ten = ten; kn.doi = 1;
      htkKnGiu(el, kn);
      htkVeCaiDat(el, htkGiuO(el, c));
    });
  };
  el.querySelectorAll('[data-kn]').forEach(function (b) {
    b.onclick = function () {
      if (el.hkKnLuu) return;
      var o = b.dataset.kn;
      if (o === 'bat') kn.bat = kn.bat ? 0 : 1;
      else kn.kenh.forEach(function (k) { if (k.o_nhan === o) k.nhan = k.nhan ? 0 : 1; if (k.o_gui === o) k.gui = k.gui ? 0 : 1; });
      kn.doi = 1;
      htkKnGiu(el, kn);
      htkVeCaiDat(el, htkGiuO(el, c));
    };
  });
  el.querySelectorAll('[data-knnguon]').forEach(function (b) {
    b.onclick = function () {
      if (el.hkKnLuu) return;
      kn.pancake.forEach(function (p) { if (p.o_nguon === b.dataset.knnguon) p.nguon = b.dataset.gt; });
      kn.doi = 1;
      htkKnGiu(el, kn);
      htkVeCaiDat(el, htkGiuO(el, c));
    };
    b.onkeydown = function (e) { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); b.onclick(); } };
  });
  el.querySelectorAll('[data-pcthu]').forEach(function (b) {
    b.onclick = async function () {
      if (el.hkKnLuu) return;
      if (htkKnDoi(el, kn)) return toast('Bấm Lưu kết nối trước, rồi thử kết nối.', 5000);
      b.disabled = true;
      try {
        var r = await api('vagabond.pancake_tin.thu_ket_noi', { kenh: b.dataset.pcthu });
        toast(r.rieng ? 'Đã nối được Pancake.' : r.so ? 'Đã nối được Pancake. Trong 24 giờ qua có ' + r.so + (r.du ? ' hội thoại trở lên.' : ' hội thoại.') : 'Đã nối được Pancake. 24 giờ qua chưa có hội thoại nào.', 6000);
      } catch (e) { toast(htkLoi(e), 8000); }
      b.disabled = false;
    };
  });
  var cdl = el.querySelector('[data-cdloi]');
  if (cdl) cdl.onclick = function () { vgbGo('CDLOI'); };
  var luu = el.querySelector('[data-luukn]');
  if (luu) luu.onclick = async function () {
    if (el.hkKnLuu) return;
    htkKnGiu(el, kn);
    var goi = htkKnThayDoi(kn);
    (kn.pancake || []).forEach(function (p) {
      if (!kn.sua && p.kenh !== 'zalo_rieng') return;
      if (p.nguon === 'Pancake' && kn.nhap[p.o_trang] !== undefined) goi[p.o_trang] = kn.nhap[p.o_trang].trim();
      var ma = (kn.nhap[p.o_ma] || '').trim(); if (ma) goi[p.o_ma] = ma;
    });
    HTK_KN_KHOA.forEach(function (x) { var v = (kn.nhap[x.o] || '').trim(); if (v) goi[x.o] = v; });
    el.hkKnLuu = 1;
    htkVeCaiDat(el, htkGiuO(el, c));
    var r = null, loi = null;
    try { r = await api(HTK_M + 'luu_ket_noi', { du_lieu: JSON.stringify(goi) }); } catch (e) { loi = e; }
    el.hkKnLuu = 0;
    if (!el.isConnected) return;
    /* Vẽ lại bản đang hiện (Lưu cài đặt có thể đã thay bản trong lúc chờ). */
    var cur = htkGiuO(el, el.hkCd || c);
    if (loi) {
      toast(htkLoi(loi), 8000);
      htkVeCaiDat(el, cur);
      return;
    }
    cur.ket_noi = r; cur.bat = r.bat; cur.co_khoa_meta = (r.khoa || {}).meta_verify_token ? 1 : 0;
    cur.kenh = (cur.kenh || []).map(function (k) { var m = r.kenh.filter(function (x) { return x.ma === k.ma; })[0]; return m ? Object.assign({}, k, { nhan: m.nhan, gui: m.gui }) : k; });
    toast('Đã lưu kết nối kênh.');
    htkVeCaiDat(el, cur);
  };
}
/* Chép giá trị đang gõ trong các ô vào c trước khi vẽ lại (bấm chip không mất chữ). */
/* v757 (anh Việt 09/12): mục Tin tự động gửi khách. Mỗi tin: tên, khi nào gửi, công tắc (tin máy tự
   gửi) hoặc chip "Sales bấm", hai dòng chữ đang dùng, nút Sửa chữ. Lưu chung bằng nút Lưu cài đặt. */
function htkTinTdHtml(c, sua) {
  var ds = c.tin_tu_dong || [];
  if (!ds.length) return '';
  return '<div class="sec">Tin tự động gửi khách</div><div class="card">' + ds.map(function (x) {
    var nut = x.kieu === 'sales' ? htkTt('vi', 'Sales bấm') :
      '<button class="hk-ct' + (x.bat ? ' on' : '') + '" role="switch" aria-checked="' + (x.bat ? 'true' : 'false') + '" aria-label="' + h(x.ten) + '" data-tdbat="' + h(x.ma) + '"' + (sua ? '' : ' disabled') + '><i></i></button>';
    return '<div class="hk-td"><div class="hk-g"><div class="g"><b>' + h(x.ten) + (x.da_sua ? ' ' + htkTt('ai', 'Đã sửa') : '') + '</b><span>' + h(x.khi_nao) + '</span></div>' + nut + '</div>' +
      '<div class="xem">' + h(x.chu) + '</div>' +
      (sua ? '<button class="hk-nb" data-tdsua="' + h(x.ma) + '">' + htkIc('pencil', 16) + 'Sửa chữ</button>' : '') + '</div>';
  }).join('') + '<div class="hk-nh" style="padding-top:8px">[anh/chị] máy tự điền theo khách: chip Gọi khách trên hội thoại, hồ sơ khách, cách khách tự xưng; không rõ thì ghi "quý khách". ' +
    'Facebook, Instagram, WhatsApp chỉ gửi được trong 24 giờ từ tin cuối của khách, TikTok 48 giờ, Zalo OA 7 ngày, Zalo cá nhân 30 ngày; quá giờ hệ thống ghi một dòng nội bộ vào hội thoại để Sales gọi khách.</div></div>';
}

function htkTinTdGan(el, c) {
  el.querySelectorAll('[data-tdbat]').forEach(function (b) {
    b.onclick = function () {
      var x = (c.tin_tu_dong || []).filter(function (y) { return y.ma === b.dataset.tdbat; })[0];
      if (!x) return;
      x.bat = x.bat ? 0 : 1;
      htkVeCaiDat(el, htkGiuO(el, c));
    };
  });
  el.querySelectorAll('[data-tdsua]').forEach(function (b) {
    b.onclick = function () { htkSuaTinTd(el, c, b.dataset.tdsua); };
  });
}

/* v1219 (anh Việt 29/12/2026 chọn "Máy soạn, Sales bấm gửi"): mục Nhắn lại khách hỏi dở. Một công tắc chung, một công tắc
   mỗi nhóm, sửa chữ bằng cùng sheet Sửa tin. Lưu chung bằng nút Lưu cài đặt. */
function htkNhanLaiTin(c) {
  return ((c.nhan_lai || {}).nhom || []).reduce(function (a, n) { return a.concat(n.tin); }, []);
}
function htkNhanLaiHtml(c, sua) {
  var k = c.nhan_lai;
  if (!k) return '';
  function ct(bat, nhan, gan, tat) {
    return '<button class="hk-ct' + (bat ? ' on' : '') + '" role="switch" aria-checked="' + (bat ? 'true' : 'false') + '" aria-label="' + h(nhan) + '" ' + gan + (sua && !tat ? '' : ' disabled') + '><i></i></button>';
  }
  return '<div class="sec">Nhắn lại khách hỏi dở</div><div class="card">' +
    '<div class="hk-g"><div class="g"><b>Hệ thống soạn, Sales bấm gửi</b><span>' + (k.bat ? 'Đang bật: khách im thì hệ thống soạn sẵn câu trong khung chat, Sales xem rồi bấm Gửi. Hệ thống không tự gửi.' :
      'Đang tắt: không soạn câu nhắn lại nào.') + '</span></div>' + ct(k.bat, 'Nhắn lại khách hỏi dở', 'data-nlbat') + '</div>' +
    (k.bat && !c.goi_y_bat ? '<div class="hk-nh">Gợi ý cho Sales đang tắt nên chỉ soạn được cho hai nhóm: có đơn chưa thanh toán, mở phiếu chưa gửi.</div>' : '') +
    k.nhom.map(function (n) {
      var so = n.so || {};
      return '<div class="hk-td"><div class="hk-g"><div class="g"><b>' + h(n.ten) + '</b><span>' + h(n.khi_nao) + '</span></div>' + ct(n.bat, n.ten, 'data-nlnhom="' + h(n.ma) + '"', !k.bat) + '</div>' +
        (so.gui ? '<div class="hk-nh" style="padding:4px 0 0">7 ngày qua: đã gửi ' + so.gui + ', khách nhắn lại ' + so.lai + ', có đơn ' + so.don + '.</div>' : '') +
        n.tin.map(function (x) {
          return '<div class="hk-nlk">' + h(x.khi_nao) + (x.da_sua ? ' ' + htkTt('ai', 'Đã sửa') : '') + '</div><div class="xem">' + h(x.chu) + '</div>' +
            (sua ? '<button class="hk-nb" data-nlsua="' + h(x.ma) + '" aria-label="Sửa chữ ' + h(x.ten) + '">' + htkIc('pencil', 16) + 'Sửa chữ</button>' : '');
        }).join('') + '</div>';
    }).join('') +
    '<div class="hk-nh" style="padding-top:8px">Mỗi khách tối đa hai tin trong 7 ngày, chỉ từ 8 giờ tới 21 giờ. Khách trả lời, đã mua, khiếu nại hoặc hết giờ nhắn thì câu soạn tự bỏ. ' +
    'Tiệm còn nợ câu trả lời, khách công ty, bánh đã hết thì hệ thống bật Hứa nhắn lại để Sales tự xử lý.</div></div>';
}
function htkNhanLaiGan(el, c) {
  var k = c.nhan_lai;
  if (!k) return;
  el.querySelector('[data-nlbat]').onclick = function () { k.bat = k.bat ? 0 : 1; htkVeCaiDat(el, htkGiuO(el, c)); };
  el.querySelectorAll('[data-nlnhom]').forEach(function (b) {
    b.onclick = function () {
      var n = k.nhom.filter(function (y) { return y.ma === b.dataset.nlnhom; })[0];
      if (!n || !k.bat) return;
      n.bat = n.bat ? 0 : 1; htkVeCaiDat(el, htkGiuO(el, c));
    };
  });
  el.querySelectorAll('[data-nlsua]').forEach(function (b) { b.onclick = function () { htkSuaTinTd(el, c, b.dataset.nlsua); }; });
}
function htkNhanLaiGoi(c) {
  var k = c.nhan_lai, r = {};
  if (!k) return undefined;
  k.nhom.forEach(function (n) {
    r[n.ma] = { bat: n.bat ? 1 : 0, chu: {} };
    n.tin.forEach(function (x) { r[n.ma].chu[x.ma.split(':')[2]] = x.chu; });
  });
  return { bat: k.bat ? 1 : 0, nhom: r };
}

/* v761 mục Form đặt bánh gửi khách: tiêu đề, lời dặn, hạn link, ô Hiện hay Ẩn. Ngày giờ, địa chỉ,
   lời chúc luôn có (thiếu thì không giao, bếp không viết bánh được) nên không có công tắc. */
function htkFormCdHtml(c, sua) {
  var f = c.form_khach;
  if (!f) return '';
  var tat = sua ? '' : ' disabled';
  return '<div class="sec">Form đặt bánh gửi khách</div><div class="card">' +
    '<div class="hk-nh" style="padding-top:12px">Sales bấm Gửi form trên hội thoại: khách nhận link riêng mở trang đặt bánh đã điền sẵn bánh trong thẻ Tạo đơn, tên, số và sổ địa chỉ. Khách gửi là đơn lên luôn.</div>' +
    '<div class="hk-o"><label>Tiêu đề trên form</label><input data-fk="tieu_de" maxlength="80" value="' + h(f.tieu_de) + '"' + tat + '></div>' +
    '<div class="hk-o"><label>Lời dặn khách, hiện dưới tiêu đề (để trống là không hiện)</label><textarea rows="3" data-fk="loi_dan" maxlength="300"' + tat + '>' + h(f.loi_dan) + '</textarea></div>' +
    '<div class="hk-o"><label>Link dùng được trong</label></div><div class="hk-wrap" style="padding-top:0" role="radiogroup" aria-label="Link dùng được trong">' + (f.han_ds || []).map(function (x) {
      var on = f.han_gio === x.gio;
      return '<button class="chip' + (on ? ' on' : '') + '" role="radio" aria-checked="' + on + '" data-fkhan="' + x.gio + '"' + tat + '>' + h(x.ten) + '</button>';
    }).join('') + '</div>' +
    '<div class="hk-o"><label>Ô trên form</label></div>' + (f.o_ds || []).map(function (x) {
      var v = (f.o || {})[x.ma] || 'hien';
      return '<div class="hk-g"><div class="g"><b>' + h(x.ten) + '</b><span>' + h(x.giai_thich) + '</span></div><div style="display:flex;gap:6px;flex:none">' +
        ['hien', 'an'].map(function (k) {
          return '<button class="chip' + (v === k ? ' on' : '') + '" aria-pressed="' + (v === k) + '" data-fko="' + h(x.ma) + '" data-fkv="' + k + '"' + tat + '>' + (k === 'hien' ? 'Hiện' : 'Ẩn') + '</button>';
        }).join('') + '</div></div>';
    }).join('') +
    '<div class="hk-nh" style="padding-top:8px">Bánh, tên, số điện thoại, ngày giờ nhận và địa chỉ luôn có trên form. Lời chúc luôn hiện vì bếp cần để viết bánh. ' +
    'Gửi form mới cho cùng khách thì link cũ hết dùng.</div></div>';
}

function htkFormCdGan(el, c) {
  var f = c.form_khach;
  if (!f) return;
  el.querySelectorAll('[data-fkhan]').forEach(function (b) {
    b.onclick = function () { htkGiuO(el, c); f.han_gio = Number(b.dataset.fkhan); htkVeCaiDat(el, c); };
  });
  el.querySelectorAll('[data-fko]').forEach(function (b) {
    b.onclick = function () { htkGiuO(el, c); f.o = f.o || {}; f.o[b.dataset.fko] = b.dataset.fkv; htkVeCaiDat(el, c); };
  });
}

function htkFormCdGoi(c) {
  var f = c.form_khach;
  return f ? { tieu_de: f.tieu_de, loi_dan: f.loi_dan, han_gio: f.han_gio, o: f.o || {} } : undefined;
}

/* Gói gửi máy chủ: {mã: {bat, chu}}. Tin Sales bấm không có công tắc. */
function htkTinTdGoi(c) {
  var r = {};
  (c.tin_tu_dong || []).forEach(function (x) { r[x.ma] = x.kieu === 'sales' ? { chu: x.chu } : { bat: x.bat ? 1 : 0, chu: x.chu }; });
  return r;
}

/* Sheet Sửa chữ: ô chữ, chip chèn ô máy tự điền, khung "Khách sẽ thấy" do máy chủ điền thử
   (MỘT nguồn điền ô: tin_tu_dong_thuan.dien), câu lỗi tại chỗ. Tin Mời đánh giá có thêm link từng cửa hàng. */
function htkSuaTinTd(el, c, ma) {
  var x = (c.tin_tu_dong || []).concat(htkNhanLaiTin(c)).filter(function (y) { return y.ma === ma; })[0];
  if (!x) return;
  var lk = (c.link_danh_gia || []).map(function (y) { return { ma: y.ma, ten: y.ten, url: y.url }; });
  var than = '<div class="hk-nh" style="padding:12px 16px 4px">' + h(x.khi_nao) + '</div>' +
    '<div class="hk-o"><label>Chữ gửi khách</label><textarea rows="6" data-tdchu>' + h(x.chu) + '</textarea></div>' +
    '<div class="hk-nh" style="padding:4px 16px 0">Bấm để chèn ô máy tự điền:</div><div class="hk-wrap" style="padding-top:6px">' +
    x.o.map(function (o) { return '<button class="chip" data-tdo="' + h(o) + '">' + h(o) + '</button>'; }).join('') + '</div>' +
    (ma === 'danh_gia' ? '<div class="sec" style="margin-top:4px">Link đánh giá Google của từng cửa hàng</div>' + (lk.length ? lk.map(function (y, i) {
      return '<div class="hk-o"><label>' + h(y.ten) + '</label><input type="url" inputmode="url" placeholder="https://g.page/r/.../review" data-tdlk="' + i + '" value="' + h(y.url) + '"></div>';
    }).join('') : '<div class="hk-nh">Chưa có cửa hàng nào đang nhận đơn.</div>') : '') +
    '<div class="sec" style="margin-top:4px">Khách sẽ thấy (điền thử)</div><div class="hk-tdx" data-tdxem>Đang điền thử...</div><div class="hk-tdl" data-tdloi></div>' +
    '<div style="display:flex;gap:10px;padding:4px 16px 16px"><button class="hk-nb d" data-tdgoc style="flex:1">Về chữ mặc định</button><button class="hk-nb c" data-tdxong>Xong</button></div>';
  var s = htkSheet('Sửa tin: ' + x.ten, than);
  var ta = s.box.querySelector('[data-tdchu]'), xem = s.box.querySelector('[data-tdxem]'), loi = s.box.querySelector('[data-tdloi]');
  var luot = 0, hen = null;
  async function thu() {
    var n = ++luot;
    try {
      var r = await api('vagabond.tin_tu_dong.xem_thu', { ma: ma, chu: ta.value, xung: 'chị' });
      if (n !== luot) return; /* lời trả muộn của lần gõ trước không đè lần sau */
      xem.textContent = r.chu || '(trống)';
      loi.textContent = (r.loi || []).join(' ');
    } catch (e) { if (n === luot) loi.textContent = htkLoi(e); }
  }
  ta.oninput = function () { clearTimeout(hen); hen = setTimeout(thu, 350); };
  s.box.querySelectorAll('[data-tdo]').forEach(function (b) {
    b.onclick = function () {
      var o = b.dataset.tdo, a = ta.selectionStart == null ? ta.value.length : ta.selectionStart, z = ta.selectionEnd == null ? a : ta.selectionEnd;
      ta.value = ta.value.slice(0, a) + o + ta.value.slice(z);
      ta.focus(); if (ta.setSelectionRange) ta.setSelectionRange(a + o.length, a + o.length);
      thu();
    };
  });
  s.box.querySelector('[data-tdgoc]').onclick = function () { ta.value = x.chu_mac_dinh; thu(); };
  s.box.querySelector('[data-tdxong]').onclick = function () {
    x.chu = ta.value;
    x.da_sua = ta.value.trim() !== String(x.chu_mac_dinh).trim() ? 1 : 0;
    if (ma === 'danh_gia') {
      s.box.querySelectorAll('[data-tdlk]').forEach(function (i) { lk[+i.dataset.tdlk].url = i.value.trim(); });
      c.link_danh_gia = lk;
    }
    s.dong();
    if (el.isConnected) htkVeCaiDat(el, htkGiuO(el, c));
    toast('Bấm Lưu cài đặt để lưu chữ mới.');
  };
  thu();
}

function htkGiuO(el, c) {
  el.querySelectorAll('[data-o]').forEach(function (i) { c[i.dataset.o] = i.value; });
  el.querySelectorAll('[data-muc]').forEach(function (r) {
    var m = (c.so_tay_muc || [])[+r.dataset.muc]; if (!m) return;
    m.tieu_de = r.querySelector('[data-mtd]').value; m.noi_dung = r.querySelector('[data-mnd]').value;
  });
  if (c.form_khach) el.querySelectorAll('[data-fk]').forEach(function (i) { c.form_khach[i.dataset.fk] = i.value; });
  if (c.ket_noi) htkKnGiu(el, c.ket_noi); /* khoá đang gõ ở mục Kết nối kênh */
  return c;
}

/* ===== v1250 Bình luận Facebook, Instagram, Threads (binh_luan.py). Anh Việt 30/12/2026: máy đọc, soạn sẵn, tự trả lời câu
   có dữ liệu chắc ở kênh giám đốc bật. Đường riêng với tin nhắn: trả lời ở đây không đổi gì trong hộp chat của khách. ===== */
var BL_P = 'vagabond.binh_luan.', BL_MAC = { tt: 'Chưa trả lời', kenh: '', loai: '', khoang: '7_ngay', tim: '' };
var BL = Object.assign({}, BL_MAC), blKq = null, blLuot = 0, BL_DEM = { luc: 0, so: 0 };
var BL_LOGO = { fb: 'facebook', ig: 'instagram', th: 'threads' }, BL_TEN = { fb: 'Facebook', ig: 'Instagram', th: 'Threads' };
var BL_KHOANG = [['3_ngay', '3 ngày'], ['7_ngay', '7 ngày'], ['30_ngay', '30 ngày']];
var BL_MUC = [['tat', 'Tắt', 'Không đọc bình luận của kênh này.'], ['soan', 'Chỉ soạn', 'Soạn sẵn câu trả lời, bạn đọc rồi bấm gửi.'],
  ['gui', 'Tự gửi', 'Tự trả lời câu có đủ dữ liệu trên web. Khách chê, hỏi đơn, dị ứng, giá sỉ vẫn chờ bạn.']];
function blCss() {
  htkCss();
  if (document.getElementById('blCss')) return;
  var st = document.createElement('style'); st.id = 'blCss';
  st.textContent = '#blLoc .lcg-l:not(.dang){order:9}.bl-bai{font-size:13px;color:var(--ui-text-2,#5a6070);white-space:nowrap;overflow:hidden;text-overflow:ellipsis;margin:0 0 8px}' +
    '.bl-dong{display:flex;align-items:center;gap:12px;width:100%;min-height:60px;border:0;background:none;padding:10px 14px;font:inherit;text-align:left;cursor:pointer;color:var(--ui-ink,#121619)}' +
    '.bl-dong .c{flex:1;min-width:0}.bl-dong b,.bl-k b{display:block;font-size:15px;font-weight:600}.bl-dong span span,.bl-phu{display:block;font-size:13px;line-height:1.45;color:var(--ui-text-2,#5a6070)}' +
    '.bl-k{padding:14px;border-top:1px solid var(--ui-line,#eef0f3)}.bl-k .t{display:flex;align-items:center;gap:8px;margin-bottom:10px}.bl-k .t b{flex:1}' +
    '.bl-ba{display:grid;grid-template-columns:1fr 1fr 1fr;gap:4px;padding:4px;border-radius:16px;background:rgba(18,22,25,.06);margin-bottom:8px}' +
    '.bl-ba button{min-height:44px;border:0;border-radius:12px;background:none;font:inherit;font-size:14px;font-weight:600;color:var(--ui-text-2,#5a6070);cursor:pointer;padding:0 4px}' +
    '.bl-ba button[aria-pressed="true"]{background:var(--ui-ink,#121619);color:#fff}' +
    '.bl-nhac{display:flex;gap:10px;align-items:flex-start;font-size:14px;line-height:1.5;color:var(--ui-cho,#9a6700)}.bl-nhac svg{flex:none;margin-top:2px}' +
    '.bl-loi{font-size:16px;line-height:1.55;color:var(--ui-ink,#121619);white-space:pre-wrap;overflow-wrap:anywhere}' +
    '.bl-link{display:inline-flex;align-items:center;gap:4px;min-height:44px;font-size:14px;font-weight:600;color:var(--ui-robin-text,#0b7c93);text-decoration:none;border:0;background:none;padding:0;font-family:inherit;cursor:pointer}';
  document.head.appendChild(st);
}
function blAv(r, co) { return '<div class="hk-av" style="width:' + co + 'px;height:' + co + 'px;flex-basis:' + co + 'px">' + h(htkChu(r.ten || 'Khách')) + '<span class="k">' + blLogo(r.kenh, 14) + '</span></div>'; }
/* Chuông app mở thẳng: ?mo=binh-luan là danh sách, ?mo=BL-000001 là đúng bình luận. Một lần lúc nạp trang. */
var BL_MO = null;
try { BL_MO = blMoTu(vgbMoTuDiaChi(location.search, location.pathname, '/chat-tu-van-khach')); } catch (eBlMo) { BL_MO = null; }
/* THUẦN */
function blMoTu(m) { return m && /^(binh-luan|BL-\d+)$/.test(m) ? m : null; }
function blMoLink() {
  var m = BL_MO; BL_MO = null;
  if (!m) return false;
  go(function () { return m === 'binh-luan' ? scrBinhLuan() : scrBlMo(m); });
  return true;
}
function blLogo(k, co) { return '<img src="/assets/vagabond/images/kenh-mxh/' + BL_LOGO[k] + '.svg" alt="' + BL_TEN[k] + '" width="' + (co || 18) + '" height="' + (co || 18) + '" style="flex:none">'; }
/* Số bình luận chờ trên nút ở danh sách, máy chủ đếm, hỏi lại tối đa 2 phút một lần. */
async function blSo(nut) {
  var ghi = function () { var b = nut.querySelector('[data-blso]'); if (b) { b.hidden = !BL_DEM.so; b.textContent = BL_DEM.so > 99 ? '99+' : BL_DEM.so; } nut.setAttribute('aria-label', 'Bình luận' + (BL_DEM.so ? ', ' + BL_DEM.so + ' chờ trả lời' : '')); };
  ghi();
  if (Date.now() - BL_DEM.luc < 120000) return;
  BL_DEM.luc = Date.now();
  try { BL_DEM.so = +((await api(BL_P + 'dem', {})) || {}).so || 0; ghi(); } catch (e) { /* nút vẫn mở được */ }
}
function blThamSo(them) { return Object.assign({ tt: BL.tt, kenh: BL.kenh, loai: BL.loai, khoang: BL.khoang, tim: BL.tim }, them || {}); }

/* Màn con của scrHopThu: đọc và trả lời bình luận công khai dưới bài đăng */
async function scrBinhLuan() {
  var con = vgbManNay(scrBinhLuan), luot = ++blLuot, k = frame('Bình luận', ccCho('Đang đọc bình luận...'));
  try {
    var kq = await api(BL_P + 'danh_sach', blThamSo());
    if (!con() || luot !== blLuot) return;
    blKq = kq;
  } catch (e) {
    if (!con() || luot !== blLuot) return;
    k = frame('Bình luận', ccLoi(errMsg(e), 'data-blthu="1"'));
    k.onclick = function (ev) { if (ev.target.closest('[data-blthu]')) scrBinhLuan(); };
    return;
  }
  blVe();
}
/* THUẦN: các nhãn dưới một dòng [màu, chữ, hình]: trạng thái trước, rồi điều người trả lời cần biết ngay. */
function blNhan(r) {
  var tt = r.trang_thai, ra = [[{ r: 'do', y: 'va', g: 'xa' }[r.mau] || 'xm', tt === 'Không cần trả lời' ? 'Không cần' : tt]];
  if (tt === 'Đã trả lời' && r.may_gui) ra.push(['vi', 'Hệ thống gửi']);
  if (tt === 'Chưa trả lời') {
    if (r.loi) ra.push(['do', 'Gửi chưa được']);
    if (/^Chê/.test(r.loai)) ra.push(['do', 'Khách chê']);
    if (r.nhap && !(r.giu_vi && ra.length > 1)) ra.push(r.giu_vi ? ['va', 'Cần bạn đọc'] : ['ai', 'Đã soạn sẵn', 'sparkles']);
  }
  if (r.sdt && tt !== 'Đã gỡ') ra.push(['va', 'Lộ số điện thoại']);
  return ra;
}
/* THUẦN: tên bài hay là cả câu đầu của bài: dài quá thì rút về vế đầu, không có vế ngắn thì rút ở ranh giới từ. */
function blBai(t, n) {
  t = String(t || '').replace(/\s+/g, ' ').trim();
  if (t.length <= n) return t;
  var g = t.slice(0, n + 1), ve = g.match(/^(.{8,}?)[,.:;!?]/);
  return ve ? ve[1] : g.replace(/[\s-]*\S*$/, '');
}
function blLoiKhach(r) { return r.noi_dung || (r.trang_thai === 'Đã gỡ' ? 'Khách đã xoá bình luận này.' : 'Khách gửi hình hoặc nhãn dán.'); }
function blDongHtml(r) {
  return '<div class="hk-d" role="button" tabindex="0" data-phim="1" data-blmo="' + h(r.name) + '">' + blAv(r, 46) +
    '<div class="hk-t"><div class="n"><span>' + h(r.ten || 'Khách') + '</span><i>' + h(htkLuc(r.luc)) + '</i></div>' +
    '<div class="p' + (r.trang_thai === 'Chưa trả lời' ? ' dam' : '') + '" style="margin-bottom:2px">' + h(blLoiKhach(r)) + '</div>' +
    (r.chu_bai ? '<div class="bl-bai">' + h('Bài: ' + blBai(r.chu_bai, 34)) + '</div>' : '<div style="height:6px"></div>') +
    '<div class="hk-c">' + blNhan(r).map(function (x) { return htkTt(x[0], x[1], x[2]); }).join('') + '</div></div></div>';
}
function blDsHtml() {
  var kq = blKq || {}, ds = kq.dong || [];
  if (!ds.length) {
    var het = BL.tt === BL_MAC.tt && !BL.kenh && !BL.loai && !BL.tim;
    return '<div class="emp"><div class="e1">' + (kq.luc && het ? '✅' : '🔎') + '</div><div class="e2">' + (!kq.luc ? 'Hệ thống chưa đọc lượt nào.' : het ? 'Không còn bình luận nào chờ trả lời.' : 'Không có bình luận nào khớp bộ lọc.') + '</div><div class="e3">' +
      (!kq.luc ? 'Hệ thống đọc 15 phút một lần, quay lại sau ít phút.' : het ? 'Bình luận mới tự hiện ở đây. Xem câu đã trả lời ở bộ lọc Trạng thái.' : 'Đổi bộ lọc hoặc chọn 30 ngày để xem thêm.') + '</div></div>';
  }
  return '<div class="card" style="padding:0">' + ds.map(blDongHtml).join('') + '</div>' +
    (kq.con_nua ? '<button type="button" class="btn gh" data-blthem="1" style="margin:4px 0 12px;min-height:44px">' + h('Xem thêm, còn ' + kq.con_nua + ' bình luận') + '</button>' : '');
}
/* Khung mức trả lời từng kênh, ngay trên danh sách: ai cũng thấy, giám đốc và quản trị đổi được. Thu gọn một dòng, bấm mới sổ. */
function blMucHtml(kq, mo) {
  var ds = kq.muc || [], muc = function (m) { return BL_MUC.filter(function (x) { return x[0] === m; })[0]; };
  var gui = ds.filter(function (x) { return x.muc === 'gui'; }).map(function (x) { return x.ten; });
  return '<div class="card" style="padding:0"><button type="button" class="bl-dong" data-blmucmo="1" aria-expanded="' + (mo ? 'true' : 'false') + '">' + htkIc('sparkles', 20) +
    '<span class="c"><b>Tự trả lời</b><span>' + h(gui.length ? 'Đang bật ở ' + gui.join(', ') : 'Chưa bật kênh nào') + '</span></span><span aria-hidden="true" style="display:flex;transform:rotate(' + (mo ? 180 : 0) + 'deg)">' + htkIc('chevron-down', 18) + '</span></button>' +
    (mo ? ds.map(function (x) {
      return '<div class="bl-k"><div class="t">' + blLogo(x.k, 20) + '<b>' + x.ten + '</b>' + (kq.doi_muc ? '' : htkTt(x.muc === 'gui' ? 'xa' : 'xm', muc(x.muc)[1])) + '</div>' +
        (kq.doi_muc ? '<div class="bl-ba" role="group" aria-label="' + h('Tự trả lời trên ' + x.ten) + '">' + BL_MUC.map(function (m) { return '<button type="button" data-blmuc="' + x.k + ':' + m[0] + '" aria-pressed="' + (x.muc === m[0]) + '">' + m[1] + '</button>'; }).join('') + '</div>' : '') +
        '<div class="bl-phu">' + h(muc(x.muc)[2]) + '</div>' + (x.boi ? '<div class="bl-phu" style="margin-top:2px">' + h('Người chọn: ' + x.boi + ', ' + dggLuc(x.luc)) + '</div>' : '') + '</div>';
    }).join('') : '') + '</div>';
}
function blLocHtml() {
  var kq = blKq || {}, chip = function (o, ds, tat, mau) {
    return ccHang(ccNutChip('data-bl' + o + '=""', tat, null, !BL[o], mau) + ds.map(function (x) { return ccNutChip('data-bl' + o + '="' + h(x.t) + '"', h(x.ten || x.t), x.so, BL[o] === x.t, mau); }).join(''));
  };
  return locGon([{ ten: 'Trạng thái', phai: BL.tt === BL_MAC.tt, tap: BL.tt, html: chip('tt', kq.dem_tt || [], 'Tất cả', '#b42318') }, { ten: 'Kênh', tap: BL.kenh, html: chip('kenh', kq.dem_kenh || [], 'Mọi kênh', '#075985') },
    { ten: 'Loại', tap: BL.loai, html: chip('loai', kq.dem_loai || [], 'Mọi loại', '#4338ca') },
    { ten: 'Khoảng ngày', ngay: 1, phai: BL.khoang === BL_MAC.khoang, html: ccHang(BL_KHOANG.map(function (x) { return ccNutChip('data-blkhoang="' + x[0] + '"', x[1], null, BL.khoang === x[0], '#075985'); }).join('')) }]);
}
function blVe() {
  var kq = blKq || {}, mo = 0;
  blCss();
  var k = frame('Bình luận', ((kq.loi || []).length ? '<div class="card" style="padding:14px"><div class="bl-nhac">' + htkIc('triangle-alert', 20) + '<div style="min-width:0"><b style="display:block;font-size:15px;font-weight:600">Có kênh chưa đọc được</b>' + kq.loi.map(function (t) { return '<div class="bl-phu" style="margin-top:2px;overflow-wrap:anywhere">' + h(t) + '</div>'; }).join('') + '</div></div></div>' : '') +
    '<div class="hk-tim">' + htkIc('search', 18) + '<input id="blTim" type="search" aria-label="Tìm bình luận" placeholder="Tìm tên khách, nội dung, bài đăng" value="' + h(BL.tim) + '"></div>' +
    '<div class="hk-lcg" id="blLoc">' + blLocHtml() + '</div><div id="blMuc">' + blMucHtml(kq, mo) + '</div><div id="blDs">' + blDsHtml() + '</div>' +
    '<div class="bl-phu" style="text-align:center;margin:6px 0 20px">' + h(kq.luc ? 'Đọc từ kênh lúc ' + dggLuc(kq.luc) + ', 15 phút một lần' : 'Hệ thống đọc từ kênh 15 phút một lần') + '</div>');
  var o = k.querySelector('#blTim'), hen = null;
  if (o) o.oninput = function () { clearTimeout(hen); hen = setTimeout(function () { BL.tim = o.value.trim(); blTimLai(k); }, 500); };
  ccGanBam(k, async function (e) {
    var t;
    if ((t = e.target.closest('[data-bltt]'))) { BL.tt = t.getAttribute('data-bltt'); return scrBinhLuan(); }
    if ((t = e.target.closest('[data-blkenh]'))) { BL.kenh = t.getAttribute('data-blkenh'); return scrBinhLuan(); }
    if ((t = e.target.closest('[data-blloai]'))) { BL.loai = t.getAttribute('data-blloai'); return scrBinhLuan(); }
    if ((t = e.target.closest('[data-blkhoang]'))) { BL.khoang = t.getAttribute('data-blkhoang'); return scrBinhLuan(); }
    if ((t = e.target.closest('[data-blmucmo]'))) { mo = mo ? 0 : 1; k.querySelector('#blMuc').innerHTML = blMucHtml(blKq, mo); return; }
    if ((t = e.target.closest('[data-blmuc]'))) return blDatMuc(k, t.getAttribute('data-blmuc').split(':'));
    if ((t = e.target.closest('[data-blthem]'))) return blThem(k, t);
    if ((t = e.target.closest('[data-blmo]'))) {
      var ma = t.getAttribute('data-blmo'), r = (blKq.dong || []).filter(function (x) { return x.name === ma; })[0];
      go(function () { return scrBlMo(ma, r); });
    }
  });
}
async function blDatMuc(k, km) {
  var x = (blKq.muc || []).filter(function (y) { return y.k === km[0]; })[0];
  if (!x || x.muc === km[1]) return;
  if (km[1] === 'gui' && !(await hoiCo('Tự gửi trên ' + x.ten + '?', 'Từ bây giờ, bình luận mới trên ' + x.ten + ' mà dữ liệu trên web trả lời được chắc chắn thì hệ thống trả lời công khai luôn, không ai đọc trước. Khách chê, hỏi đơn, dị ứng, giá sỉ vẫn chờ người. Tắt lại lúc nào cũng được.', 'Bật tự gửi'))) return;
  try {
    var r = await api(BL_P + 'dat_muc', { kenh: km[0], muc: km[1] });
    blKq.muc = blKq.muc.map(function (y) { return y.k === r.k ? r : y; });
    toast(r.ten + ': ' + BL_MUC.filter(function (m) { return m[0] === r.muc; })[0][1].toLowerCase() + '.', 3000);
    if (k.isConnected) k.querySelector('#blMuc').innerHTML = blMucHtml(blKq, 1);
  } catch (e) { toast(errMsg(e), 5000); }
}
/* Gõ tìm: thay danh sách và số trên chip, không vẽ lại ô đang gõ. */
async function blTimLai(k) {
  var luot = ++blLuot;
  try {
    var kq = await api(BL_P + 'danh_sach', blThamSo());
    if (luot !== blLuot || !k.isConnected) return;
    blKq = kq; k.querySelector('#blDs').innerHTML = blDsHtml();
    var loc = k.querySelector('#blLoc'), m = loc.querySelector('[data-lcgn][aria-expanded="true"]'), i = m && m.getAttribute('data-lcgn');
    loc.innerHTML = blLocHtml();
    if (m) locGonMo(loc, i);
  } catch (e) { if (luot === blLuot) toast(errMsg(e), 4000); }
}
async function blThem(k, nut) {
  var luot = blLuot;
  nut.disabled = true;
  try {
    var them = await api(BL_P + 'danh_sach', blThamSo({ bat_dau: blKq.dong.length }));
    if (luot !== blLuot || !k.isConnected) return;
    var co = {}; blKq.dong.forEach(function (x) { co[x.name] = 1; });
    blKq.dong = blKq.dong.concat(them.dong.filter(function (x) { return !co[x.name]; })); blKq.con_nua = them.con_nua;
    k.querySelector('#blDs').innerHTML = blDsHtml();
  } catch (e) { nut.disabled = false; toast(errMsg(e), 4000); }
}
function blThanHtml(r) {
  var u = r.link || r.link_bai;
  return '<div class="card" style="padding:16px"><div style="display:flex;align-items:center;gap:12px;margin-bottom:12px">' + blAv(r, 46) + '<div style="flex:1;min-width:0"><b style="display:block;font-size:16px;font-weight:600;overflow-wrap:anywhere">' + h(r.ten || 'Khách') + '</b>' +
      '<span class="bl-phu">' + h(dggLuc(r.luc) + ' · ' + r.loai) + '</span></div>' + htkTt.apply(null, blNhan(r)[0]) + '</div><div class="bl-loi">' + h(blLoiKhach(r)) + '</div>' +
    (r.sdt ? '<div class="bl-nhac" style="margin-top:12px">' + htkIc('triangle-alert', 18) + '<span>' + h('Khách để lộ số điện thoại. Mở trên ' + BL_TEN[r.kenh] + ' và ẩn bình luận để giữ kín cho khách.') + '</span></div>' : '') +
    (r.chu_bai || u ? '<div style="display:flex;align-items:center;gap:12px;margin:12px 0 -8px;border-top:1px solid var(--ui-line,#eef0f3);padding-top:4px"><span class="bl-phu" style="flex:1;min-width:0;white-space:nowrap;overflow:hidden;text-overflow:ellipsis">' + h(r.chu_bai ? 'Bài: ' + blBai(r.chu_bai, 24) : '') + '</span>' +
      (u ? '<a class="bl-link" style="flex:none" href="' + h(u) + '" target="_blank" rel="noopener">' + h('Mở ' + BL_TEN[r.kenh]) + ' ›</a>' : '') + '</div>' : '') + '</div>' +
    (r.loi ? '<div class="card" style="padding:14px 16px"><div class="bl-nhac" style="color:var(--ui-loi,#c0392b)">' + htkIc('triangle-alert', 18) + '<span>' + h(r.loi) + '</span></div></div>' : '') +
    (r.tra_loi ? '<div class="card" style="padding:16px"><b style="display:block;font-size:15px;font-weight:600">' + (r.trang_thai === 'Đang gửi' ? 'Câu đang gửi' : 'Câu trả lời') + '</b><div class="bl-phu" style="margin-bottom:8px">' +
      h([r.may_gui ? 'Hệ thống tự gửi' : r.nguoi_gui ? 'Người gửi: ' + r.nguoi_gui : 'Trả lời trên ' + BL_TEN[r.kenh], r.tra_loi_luc ? dggLuc(r.tra_loi_luc) : ''].filter(Boolean).join(' · ')) + '</div><div class="bl-loi">' + h(r.tra_loi) + '</div>' +
      (r.trang_thai === 'Đang gửi' ? '<div class="bl-nhac" style="margin-top:12px">' + htkIc('clock', 18) + '<span>Hệ thống đang đọc lại kênh để chắc câu đã lên. Đừng gửi lại lúc này.</span></div>' : '') + '</div>' : '');
}
/* THUẦN: câu nhỏ trên ô trả lời: câu đang có là của ai, vì sao cần đọc. */
function blGhi(r) {
  if (r.nhap && r.giu_vi) return 'Hệ thống soạn sẵn nhưng để bạn đọc: ' + r.giu_vi + '.';
  if (r.nhap && /^Máy soạn/.test(r.nhap_boi || '')) return 'Hệ thống soạn sẵn theo dữ liệu trên web. Đọc lại rồi gửi.';
  if (r.nhap) return 'Câu đang soạn dở' + (r.nhap_boi ? ' của ' + r.nhap_boi : '') + ', chưa gửi.';
  return 'Câu này hiện công khai dưới bài đăng.';
}
/* Màn con của scrBinhLuan: đọc và trả lời một bình luận */
async function scrBlMo(ma, r) {
  blCss();
  var k = frame('Trả lời', r ? '' : ccCho('Đang mở bình luận...'), { footer: ' ' }), vf = k.parentNode && k.parentNode.querySelector('.vf'), daGo = false, hen = null, daLuu = '', ban = '', moi = 0;
  var day = function (html) { if (vf) { vf.innerHTML = html; vf.style.display = html ? '' : 'none'; } };
  day('');
  var o = function () { return k.querySelector('#blChu'); };
  var mo = function () { return r.trang_thai === 'Chưa trả lời' || r.trang_thai === 'Không cần trả lời'; };
  var luu = async function () {
    clearTimeout(hen);
    var el = o(); if (!el || !daGo || el.value === daLuu) return;
    var v = el.value;
    try { await api(BL_P + 'luu_nhap', { ten: ma, chu: v }); daLuu = v; } catch (e) { /* chữ còn trên màn, lần gõ sau lưu lại */ }
  };
  var ve = function () {
    daLuu = r.nhap || '';
    k.innerHTML = '<div id="blThan">' + blThanHtml(r) + '</div>' + (!mo() ? '' :
      '<div class="card" style="padding:8px 16px 16px"><div style="display:flex;align-items:center;gap:8px"><label for="blChu" style="flex:1;font-size:15px;font-weight:600">Câu trả lời</label>' +
      '<button type="button" class="bl-link" data-blsoan="1">' + (daLuu ? 'Soạn lại' : 'AI soạn') + '</button></div>' +
      '<div id="blGhi" class="bl-phu" style="margin-bottom:10px">' + h(blGhi(r)) + '</div>' +
      '<textarea class="nt" id="blChu" rows="6" placeholder="Gõ câu trả lời, hoặc bấm AI soạn" style="width:100%;box-sizing:border-box;min-height:150px;height:auto;text-align:left;font-size:16px;font-weight:400;line-height:1.55;padding:12px 14px">' + h(daLuu) + '</textarea></div>');
    day(!mo() ? '' : '<button type="button" class="btn gh" data-blkhong="1">' + (r.trang_thai === 'Chưa trả lời' ? 'Không cần trả lời' : 'Mở lại, cần trả lời') + '</button><button type="button" class="btn" data-blgui="1">Gửi lên ' + BL_TEN[r.kenh] + '</button>');
    var el = o();
    if (el) { el.oninput = function () { daGo = true; clearTimeout(hen); hen = setTimeout(luu, 1200); }; el.onblur = luu; }
  };
  /* Bản mới từ máy chủ: thay phần trên; ô đang gõ chỉ thay khi người dùng chưa gõ gì. */
  var nhan = function (x) {
    var el = o(); r = x;
    if (el && mo() && (ban || daGo || document.activeElement === el)) { k.querySelector('#blThan').innerHTML = blThanHtml(r); return; }
    ve();
  };
  if (r) ve();
  ccGanBam(k, async function (e) {
    var t;
    if (e.target.closest('[data-blthu]')) return scrBlMo(ma, r);
    if ((t = e.target.closest('[data-blkhong]'))) {
      if (ban) return;
      t.disabled = true; moi = 1;
      try { r = (await api(BL_P + 'khong_can', { ten: ma, mo_lai: r.trang_thai === 'Chưa trả lời' ? 0 : 1 })).dong; BL_DEM.luc = 0; if (k.isConnected && r.trang_thai === 'Không cần trả lời') { toast('Đã đánh dấu không cần trả lời.', 2500); return back(); } if (k.isConnected) ve(); }
      catch (e1) { t.disabled = false; toast(errMsg(e1), 5000); }
      return;
    }
    if ((t = e.target.closest('[data-blsoan]'))) {
      if (ban) return;
      ban = 'soan';
      if (daGo && o().value.trim() && !(await hoiCo('Soạn lại?', 'Câu bạn đang gõ sẽ được thay bằng câu mới.', 'Soạn lại'))) { ban = ''; return; }
      t.disabled = true; t.textContent = 'Đang soạn...';
      await luu();
      if (!k.isConnected || !o()) return;
      var truoc = o().value;
      try {
        var s = await api(BL_P + 'soan', { ten: ma });
        ban = ''; moi = 1;
        if (!k.isConnected || !o()) return;
        if (o().value !== truoc) { t.disabled = false; t.textContent = 'Soạn lại'; daLuu = null; luu(); toast('Đã giữ câu bạn đang gõ. Muốn câu AI thì bấm Soạn lại.', 4000); return; }
        r = s.dong; daGo = false; ve();
        if (s.giu) toast(s.bao, 6000);
        return;
      } catch (e2) { toast(errMsg(e2), 5000); }
      ban = ''; t.disabled = false; t.textContent = 'Soạn lại';
      return;
    }
    if ((t = e.target.closest('[data-blgui]'))) {
      if (ban) { if (ban === 'soan') toast('AI đang soạn. Đợi soạn xong, đọc lại rồi gửi.', 4000); return; }
      var chu = o().value.trim();
      if (!chu) { toast('Chưa có câu trả lời. Gõ hoặc bấm AI soạn rồi gửi.', 4000); return; }
      var thay = r.noi_dung || '', ten = BL_TEN[r.kenh], sdt = /(?:\+?84|0)(?:[ .-]?\d){8,10}/.test(chu), thoi = function () { ban = ''; if (o()) o().readOnly = false; };
      ban = 'gui'; o().readOnly = true;
      if (!(await hoiCo('Gửi lên ' + ten + '?', 'Mọi người xem bài đăng đều đọc được câu này.' + (sdt ? '\n\nCâu này có số điện thoại.' : ''), 'Gửi lên ' + ten))) return thoi();
      clearTimeout(hen); t.disabled = true; t.textContent = 'Đang gửi...';
      try {
        var kq = await api(BL_P + 'gui', { ten: ma, chu: chu, thay: thay });
        moi = 1; BL_DEM.luc = 0; toast(kq.bao, kq.ok ? 3000 : 6000);
        if (!k.isConnected) return;
        if (kq.ok) { daGo = false; return back(); }
        daGo = true; nhan(kq.dong);
      } catch (e3) {
        toast(errMsg(e3), 6000);
        /* Mất kết nối lúc gửi: hỏi lại trạng thái, đang gửi thì khoá luôn nút Gửi. */
        try { var x3 = await api(BL_P + 'xem', { ten: ma }); if (k.isConnected) nhan(x3); } catch (e4) { /* giữ màn đang có */ }
      }
      if (k.isConnected && o()) { t.disabled = false; t.textContent = 'Gửi lên ' + ten; }
      thoi();
    }
  });
  try {
    var x = await api(BL_P + 'xem', { ten: ma });
    if (k.isConnected && !moi) nhan(x);
  } catch (e) {
    if (!k.isConnected) return;
    if (r) toast(errMsg(e), 4000); else k.innerHTML = ccLoi(errMsg(e), 'data-blthu="1"');
  }
}
