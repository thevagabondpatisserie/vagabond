/* ============================================================ bài đăng
   v662 Bài đăng mạng xã hội, phân hệ Khách hàng & Marketing (anh Việt 15/11/2026).

   Designer làm ảnh, Marketing tải lên rồi tự viết chữ cho từng kênh và đăng tay,
   không có chỗ nhìn cả tuần đã đăng gì, hẹn gì. Anh Việt duyệt ảnh bản 2 ngày
   15/11 (tham khảo lịch Hootsuite và Notion: trực quan, nhanh, hạn chế nhầm,
   không trùng):
   - Màn chính là LỊCH (Tuần, Tháng, Danh sách). Khung giờ vàng còn trống hiện
     sẵn, chạm là soạn bài cho đúng giờ đó.
   - Soạn bài: ảnh designer tải lên (nhiều ảnh), ba dòng thuộc tính (Kiểu bài,
     Lúc đăng, Kênh), AI SOẠN CHỮ từ vài dòng ý chính, xem trước từng kênh vuốt
     ngang như bài thật. AI chỉ soạn chữ, không sửa ảnh.
   - Tự lưu, không có nút Lưu nháp. Một nút chính ở đáy nói rõ việc sẽ làm.
   - Chống trùng: chọn giờ thấy ngay giờ nào cùng kênh đã có bài; bảng Kiểm
     trước khi duyệt; máy chủ khoá theo bài (bấm hai lần không đăng hai).
   - Đợt này mọi kênh đăng tay: "Chép và mở app" rồi "Đã đăng".

   Luật nằm ở máy chủ (vagabond/bai_dang.py); màn chỉ HIỆN số và trạng thái máy
   chủ trả về (QT-19). Bài tự lưu trên máy chủ nên không cần bản nháp trên máy
   (48-ban-soan-do.js). Trên nút và trạng thái chỉ ghi bộ phận, không ghi tên.

   v664 (anh Việt 16/11/2026):
   - Kênh đã nối (Facebook, Instagram, Threads) hệ thống TỰ ĐĂNG đúng giờ hẹn; lỗi thì
     kênh chuyển Chờ đăng tay kèm lý do, có nút Thử lại. v666: Zalo OA tự đăng thành Bài viết khi đã nối.
   - Máy tính (rộng từ 900 px): màn soạn hai cột như trang Tạo bài viết của Meta,
     trái là ảnh, thuộc tính, nội dung; phải là xem trước MỘT kênh, chạm tên kênh để
     đổi. Điện thoại giữ một cột, vuốt ngang xem từng kênh.
   - Kho bản thảo thay cho gửi ghi chú qua lại: bài chưa hẹn giờ, cùng sửa một chỗ;
     nhập tệp Word, Excel thành bản thảo. */

var BD_P = 'vagabond.bai_dang.';
/* Chỉ để ẩn ô trên trang chủ; phải trùng tuyệt đối bai_dang.QUYEN_SOAN (ca thu_bai_dang_662 chốt). */
var BD_QUYEN = ['Marketing', 'System Manager', 'Giám đốc', 'AP Giám đốc', 'Sales Manager', 'VGB - Quản lý cửa hàng'];
function coQuyenBaiDang() { return BD_QUYEN.some(function (v) { return hasRole(v); }); }
var BD_KENH = [
  { k: 'fb', ten: 'Facebook', anh: '/assets/vagabond/images/kenh-mxh/facebook.svg', cham: '#1877F2', tran: 5000, web: 'https://www.facebook.com/',
    giai: 'Bài trên Trang Facebook của tiệm. Nhiều ảnh thì Facebook tự xếp lưới theo ảnh đầu.' },
  { k: 'ig', ten: 'Instagram', anh: '/assets/vagabond/images/kenh-mxh/instagram.svg', cham: '#DD2A7B', tran: 2200, web: 'https://www.instagram.com/',
    giai: 'Bài hoặc Story trên tài khoản Instagram của tiệm. Nhiều ảnh thành băng chuyền 4:5, tối đa 10 ảnh.' },
  { k: 'th', ten: 'Threads', anh: '/assets/vagabond/images/kenh-mxh/threads.svg', cham: '#101828', tran: 500, tong: 4000, web: 'https://www.threads.net/',
    giai: 'Giọng trò chuyện, tối đa 20 ảnh. AI viết riêng một ý dưới 500 ký tự, không kèm chân bài; bạn tự viết dài hơn thì hệ thống tách thành chuỗi bài nối tiếp. Threads không có Story.' },
  { k: 'zl', ten: 'Zalo OA', anh: '/assets/vagabond/web_order/logo-kenh/zalo.png', cham: '#0068FF', tran: 5000, web: 'https://oa.zalo.me/',
    giai: 'Bài viết trên trang Zalo OA, có tiêu đề. Không gửi tin cho khách, không tốn phí tin. Zalo OA không có Story.' },
  /* v672 (anh Việt duyệt 18/11/2026): bài Google Posts trên Google Business Profile của tiệm. Bài mới không bật sẵn. */
  { k: 'gg', ten: 'Google Posts', anh: '/assets/vagabond/images/kenh-mxh/google.svg', cham: '#4285F4', tran: 1500, web: 'https://business.google.com/',
    giai: 'Bài Google Posts (Cập nhật, Ưu đãi, Sự kiện) trên Google Business Profile của tiệm, hiện ở Google Maps và Google Tìm kiếm. Một ảnh, không ghi số điện thoại.' }
];
/* v672: ba loại Google Posts theo đúng tên của Google; trùng tuyệt đối bai_dang.GG_LOAI. */
var BD_GG_LOAI = [
  { k: 'cap_nhat', ten: 'Cập nhật', giai: 'Tin mới, bánh mới, lịch nghỉ. Có nút Đặt hàng mở trang đặt bánh.' },
  { k: 'uu_dai', ten: 'Ưu đãi', giai: 'Có tiêu đề, giờ bắt đầu, kết thúc, mã giảm giá và điều khoản. Google tự gắn nút của Ưu đãi.' },
  { k: 'su_kien', ten: 'Sự kiện', giai: 'Có tiêu đề, giờ bắt đầu, kết thúc. Google hiện bài tới khi sự kiện kết thúc.' }
];
/* Khối chọn loại và các ô của Ưu đãi, Sự kiện trong thẻ xem trước Google Posts. */
function bdKhoiGg(ban, khoa) {
  var loai = ban.loai || 'cap_nhat', chon = BD_GG_LOAI.filter(function (x) { return x.k === loai; })[0] || BD_GG_LOAI[0];
  var o = 'display:block;width:100%;box-sizing:border-box;min-height:44px;border:1px solid #e4e7ec;border-radius:10px;padding:8px 12px;font:inherit;font-size:15px;margin:0 0 8px;background:#fff';
  var nhan = function (t) { return '<div style="font-size:13px;font-weight:700;color:#475467;margin:0 0 4px">' + t + '</div>'; };
  var dis = khoa ? ' disabled' : '';
  var html = '<div style="padding:10px 12px 2px"><div style="display:flex;gap:6px;flex-wrap:wrap;margin-bottom:6px">' + BD_GG_LOAI.map(function (x) {
    var on = x.k === loai;
    return '<button data-bdggloai="' + x.k + '"' + dis + ' style="min-height:44px;padding:0 14px;border-radius:999px;font:inherit;font-size:14px;font-weight:700;cursor:pointer;' +
      (on ? 'background:#1a73e8;color:#fff;border:1px solid #1a73e8' : 'background:#fff;color:#344054;border:1px solid #d0d5dd') + '">' + x.ten + '</button>';
  }).join('') + '</div><div style="font-size:13px;color:#667085;line-height:1.45;margin:0 0 8px">' + chon.giai + '</div>';
  if (loai !== 'cap_nhat') {
    html += nhan('Tiêu đề ' + chon.ten.toLowerCase() + ' (tối đa 58 ký tự)') +
      '<input data-bdgg="tieu_de"' + dis + ' maxlength="80" value="' + h(ban.tieu_de || '') + '" style="' + o + ';font-weight:800">' +
      nhan('Bắt đầu') + '<input type="datetime-local" data-bdgg="bat_dau"' + dis + ' value="' + h(ban.bat_dau || '') + '" style="' + o + '">' +
      nhan('Kết thúc') + '<input type="datetime-local" data-bdgg="ket_thuc"' + dis + ' value="' + h(ban.ket_thuc || '') + '" style="' + o + '">';
    if (loai === 'uu_dai') html += nhan('Mã giảm giá (không bắt buộc)') + '<input data-bdgg="ma_giam"' + dis + ' maxlength="58" value="' + h(ban.ma_giam || '') + '" style="' + o + '">' +
      nhan('Điều khoản (không bắt buộc)') + '<textarea data-bdgg="dieu_khoan"' + dis + ' rows="2" maxlength="1000" style="' + o + ';resize:none">' + h(ban.dieu_khoan || '') + '</textarea>';
  }
  return html + '</div>';
}
/* Màu trạng thái dùng chung mọi màn: thanh trái của thẻ, chấm trên ảnh kênh, chú thích lịch tháng. */
var BD_TT = {
  'Nháp': { ten: 'Nháp', mau: '#98a2b3', nen: '#f2f4f7' },
  'Chờ duyệt': { ten: 'Chờ Marketing duyệt', mau: '#f79009', nen: '#fffaeb' },
  'Đã hẹn giờ': { ten: 'Đã hẹn giờ', mau: '#2e90fa', nen: '#eff8ff' },
  'Chờ đăng tay': { ten: 'Chờ đăng tay', mau: '#7a5af8', nen: '#f4f3ff' },
  'Đang đăng': { ten: 'Đang đăng', mau: '#2e90fa', nen: '#eff8ff' },
  'Đã đăng': { ten: 'Đã đăng', mau: '#12b76a', nen: '#ecfdf3' },
  'Chưa đăng': { ten: 'Chưa đăng', mau: '#98a2b3', nen: '#f2f4f7' }
};
var BD_THU = ['CN', 'T2', 'T3', 'T4', 'T5', 'T6', 'T7'];
var BD_DS_LOC = [['', 'Mọi bài'], ['chua_gio', 'Chưa hẹn giờ'], ['Chờ duyệt', 'Chờ duyệt'], ['Chờ đăng tay', 'Chờ đăng tay'],
  ['Đã hẹn giờ', 'Đã hẹn giờ'], ['Đã đăng', 'Đã đăng'], ['Nháp', 'Nháp']];
var BD = { aiGoi: {}, vuaDien: {}, dienHong: {}, veGoi: {}, dk: {}, dkSo: 0, cd: '', theLoc: '', chon: {}, xemK: '', td: 0, tdCho: 5000, xem: 'tuan', moc: '', ngay: '', loc: [], tt: '', dl: null, bai: null, ban: 0, cho: null, thay: {}, thayMa: '', banMa: {}, loiMa: {}, xdLan: {}, chuoi: Promise.resolve(), tab: 0 };

/* Bố cục: một cột trên điện thoại; từ 900 px hai cột kiểu trang Tạo bài viết của Meta.
   Điện thoại dùng display:contents cho cột trái để thứ tự các khối giữ như cũ. */
function bdCss() {
  var cha = document.head;
  if (!cha || document.getElementById('bdCss')) return;
  var st = document.createElement('style'); st.id = 'bdCss';
  st.textContent = '.bd-hep{max-width:1100px;margin:0 auto}' +
    '.bd-2c{display:flex;flex-direction:column}.bd-trai{display:contents}.bd-chonxem{display:none}' +
    '@media (min-width:900px){' +
    '.bd-2c{display:grid;grid-template-columns:minmax(0,560px) minmax(0,460px);gap:28px;justify-content:center;align-items:start}' +
    '.bd-trai{display:block;min-width:0}.bd-phai{position:sticky;top:12px;min-width:0}' +
    '.bd-chonxem{display:flex}.bd-chidt{display:none}' +
    '.bd-phai [data-bdcuon]{display:block!important;overflow:visible!important;margin:0!important;padding:0!important}' +
    '.bd-phai [data-bdthe]{display:none}.bd-phai [data-bdthe].on{display:block}' +
    '.bd-bt{display:grid;grid-template-columns:240px minmax(0,1fr);gap:16px;align-items:start}.bd-cot{display:block!important;position:sticky;top:12px}.bd-chipcd{display:none!important}}';
  cha.appendChild(st);
}

function bdKenh(k) { return BD_KENH.filter(function (x) { return x.k === k; })[0] || {}; }
function bdThu(ngay) { var p = String(ngay).split('-'); return BD_THU[new Date(+p[0], +p[1] - 1, +p[2]).getDay()]; }
function bdNgayChu(ngay) { return bdThu(ngay) + ' ' + String(ngay).slice(8, 10) + '/' + String(ngay).slice(5, 7); }
function bdLucChu(s) { s = String(s || ''); return s.length >= 16 ? bdNgayChu(s.slice(0, 10)) + ' · ' + s.slice(11, 16) : ''; }
function bdTtMau(tt) { return BD_TT[tt] || BD_TT['Nháp']; }

/* Logo của kênh, dùng đúng tệp logo gốc của hãng (images/kenh-mxh), không vẽ lại.
   tt: trạng thái của kênh trong bài, hiện thành chấm góc. */
var BD_LOGO_TIEM = '/assets/vagabond/images/logo-vagabond-vuong.jpg';
/* v672 Thương hiệu (anh Việt 18/11/2026): bài thuộc chủ đề Sonneto đi kênh Sonneto.
   Kênh của thương hiệu lấy từ máy chủ (bai.kenh_hieu), Sonneto không có Zalo OA. */
var BD_HIEU = [
  { k: 'vagabond', ten: 'The Vagabond', giai: 'Bài đăng lên Trang Facebook, Instagram, Threads, Zalo OA, Google Business Profile của tiệm The Vagabond.' },
  { k: 'sonneto', ten: 'Sonneto', giai: 'Bài đăng lên Trang Facebook, Instagram, Threads của Sonneto. Sonneto chưa có Zalo OA và Google Business Profile.' }
];
function bdKenhBai(bai) {
  var co = (bai && bai.kenh_hieu) || ['fb', 'ig', 'th', 'zl', 'gg'];
  return BD_KENH.filter(function (x) { return co.indexOf(x.k) >= 0; });
}
function bdTranKenh(kn) { return kn.tong || kn.tran; }
function bdDemChu(kn, n) {
  var tong = bdTranKenh(kn), qua = n > tong;
  return { chu: money(n) + '/' + money(tong) + (qua ? ' · quá dài' : kn.k === 'th' && n > kn.tran ? ' · tách thành chuỗi bài nối tiếp' : ''), mau: qua ? '#b42318' : '#667085' };
}
/* Chip thương hiệu cho bài Sonneto (bài The Vagabond không gắn, để thẻ gọn). */
function bdChipHieu(hieu) {
  return hieu === 'sonneto' ? '<span style="flex:none;font-size:13px;font-weight:800;color:#fff;background:#3b2a20;border-radius:999px;padding:2px 9px">Sonneto</span>' : '';
}
function bdAvatar(k, co, tt, tat) {
  var kn = bdKenh(k); co = co || 28;
  var cham = tt ? '<span style="position:absolute;right:-2px;bottom:-2px;width:' + Math.round(co * .42) + 'px;height:' + Math.round(co * .42) + 'px;border-radius:50%;' +
    'border:2px solid #fff;background:' + bdTtMau(tt).mau + '"></span>' : '';
  return '<span title="' + h(kn.ten) + '" style="position:relative;flex:0 0 ' + co + 'px;width:' + co + 'px;height:' + co + 'px;display:inline-flex' +
    (tat ? ';opacity:.28;filter:grayscale(1)' : '') + '"><img src="' + kn.anh + '" alt="' + h(kn.ten) + '" width="' + co + '" height="' + co + '" ' +
    'style="display:block;width:' + co + 'px;height:' + co + 'px;object-fit:contain">' + cham + '</span>';
}
/* Dãy logo kênh của một bài. Logo là tệp gốc có nền trong, đặt chồng lên nhau thì dính
   chùm (anh Việt 17/11/2026), nên xếp cách nhau, không chồng. */
function bdChongAvatar(ds) {
  return '<span style="display:inline-flex;align-items:center;gap:6px">' + (ds || []).map(function (x) {
    return bdAvatar(x.k, 22, x.tt);
  }).join('') + '</span>';
}
/* Nút phân đoạn (Tuần, Tháng, Danh sách; Bài đăng, Story): một nhóm, một lựa chọn. */
function bdPhanDoan(attr, ds, chon) {
  return '<div role="tablist" style="display:flex;background:#eef0f5;border-radius:12px;padding:3px;gap:3px">' + ds.map(function (x) {
    var on = x[0] === chon;
    return '<button role="tab" aria-selected="' + on + '" ' + attr + '="' + h(x[0]) + '" style="flex:1;min-height:44px;border:0;border-radius:10px;font:inherit;font-size:14px;' +
      'font-weight:' + (on ? 800 : 600) + ';background:' + (on ? '#fff' : 'transparent') + ';color:' + (on ? '#05323C' : '#4b5563') +
      ';box-shadow:' + (on ? '0 1px 3px rgba(0,0,0,.12)' : 'none') + '">' + h(x[1]) + '</button>';
  }).join('') + '</div>';
}
/* Chip lọc của màn này cao 44 điểm (AGENTS 2b.13), không dùng posChipNut 37 điểm. */
function bdChip(attr, chu, on) {
  return '<button ' + attr + ' aria-pressed="' + !!on + '"' + ' style="min-height:44px;border:1.5px solid ' + (on ? '#05323C' : '#d7dce5') + ';background:' + (on ? '#05323C' : '#fff') +
    ';color:' + (on ? '#fff' : '#374151') + ';border-radius:999px;padding:0 14px;font:inherit;font-size:14px;font-weight:' + (on ? 800 : 600) + ';white-space:nowrap;cursor:pointer">' + chu + '</button>';
}
function bdCongTac(bat) {
  return '<span aria-hidden="true" style="flex:0 0 50px;width:50px;height:30px;border-radius:15px;position:relative;background:' + (bat ? '#12a150' : '#d0d5dd') + '">' +
    '<span style="position:absolute;top:3px;' + (bat ? 'right:3px' : 'left:3px') + ';width:24px;height:24px;border-radius:50%;background:#fff"></span></span>';
}
function bdLoi(e) { toast(errMsg(e) || 'Chưa làm được. Thử lại sau ít phút.', 4000); }

/* ------------------------------------------------------------ lịch */

function bdTheLich(b) {
  var tt = bdTtMau(b.trang_thai);
  return '<div class="card" data-bdbai="' + h(b.name) + '" style="display:flex;flex-direction:row;gap:10px;align-items:center;padding:8px 10px 8px 0;margin:0 0 8px;' +
    'border-left:4px solid ' + tt.mau + ';cursor:pointer;min-height:64px">' +
    '<div style="flex:0 0 52px;text-align:center;font-size:15px;font-weight:800;color:#05323C">' + h(b.gio || '--:--') +
    (b.kieu === 'Story' ? '<div style="font-size:13px;font-weight:700;color:#7a5af8">Story</div>' : '') + '</div>' +
    '<div style="flex:0 0 48px;height:48px;border-radius:10px;background:#f2f4f7 center/cover no-repeat' + (b.anh ? ' url(' + h(b.anh) + ')' : '') + '"></div>' +
    '<div style="flex:1;min-width:0"><div style="font-size:14px;font-weight:700;line-height:1.3;display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden">' + h(b.tieu_de || 'Bài chưa có ý chính') + '</div>' +
    '<div style="display:flex;align-items:center;gap:8px;margin-top:4px;flex-wrap:wrap">' + bdChongAvatar(b.kenh) +
    '<span style="font-size:13px;color:' + tt.mau + ';font-weight:700">' + h(tt.ten) + '</span>' + bdChipHieu(b.hieu) + '</div>' +
    (b.trung ? '<div style="font-size:13px;color:#b42318;margin-top:3px">⚠️ ' + h(b.trung) + '</div>' : '') + '</div></div>';
}
function bdOTrong(gio, ngay) {
  return '<button data-bdtrong="' + h(ngay + ' ' + gio) + '" style="display:flex;align-items:center;gap:10px;width:100%;min-height:48px;margin:0 0 8px;padding:0 10px 0 0;' +
    'border:1.5px dashed #b9e9f3;border-radius:14px;background:#fbfeff;font:inherit;color:#0B7C93;text-align:left;cursor:pointer">' +
    '<span style="flex:0 0 52px;text-align:center;font-size:15px;font-weight:800">' + h(gio) + '</span>' +
    '<span style="font-size:14px;font-weight:700">＋ Soạn bài cho khung này</span>' +
    '<span style="margin-left:auto;font-size:13px;color:#667085">Giờ vàng</span></button>';
}

/* Các dòng của một ngày trên lịch tuần: bài có giờ, xen với khung giờ vàng còn
   trống. Khung nào trống do máy chủ tính (bai_dang.khung_trong), màn chỉ xếp theo giờ. */
function bdDongNgay(n) {
  var dong = (n.bai || []).map(function (b) { return { gio: b.gio, bai: b }; });
  (n.trong || []).forEach(function (g) { dong.push({ gio: g, trong: 1 }); });
  return dong.sort(function (a, b) { return a.gio < b.gio ? -1 : a.gio > b.gio ? 1 : (a.trong ? 1 : -1); });
}

function bdLichTuan(dl) {
  var ngay = dl.ngay || [];
  var chon = ngay.filter(function (n) { return n.ngay === BD.ngay; })[0] || ngay.filter(function (n) { return n.hom_nay; })[0] || ngay[0];
  if (!chon) return '';
  var dai = '<div style="display:flex;gap:4px;margin:10px 0 12px">' + ngay.map(function (n) {
    var on = n === chon, kenhNgay = {};
    (n.bai || []).forEach(function (b) { (b.kenh || []).forEach(function (x) { kenhNgay[x.k] = 1; }); });
    return '<button data-bdngay="' + n.ngay + '" aria-pressed="' + on + '" style="flex:1;min-width:0;min-height:68px;border-radius:14px;font:inherit;cursor:pointer;padding:6px 0;' +
      'border:' + (on ? '0' : n.hom_nay ? '2px solid #0B7C93' : '1px solid #e4e7ec') + ';background:' + (on ? '#05323C' : '#fff') + ';color:' + (on ? '#fff' : n.da_qua ? '#98a2b3' : '#101828') + '">' +
      '<div style="font-size:13px;font-weight:700;opacity:.8">' + bdThu(n.ngay) + '</div>' +
      '<div style="font-size:18px;font-weight:800;line-height:1.25">' + n.ngay.slice(8, 10) + '</div>' +
      '<div style="display:flex;justify-content:center;gap:2px;height:8px;margin-top:2px">' + BD_KENH.filter(function (x) { return kenhNgay[x.k]; }).map(function (x) {
        return '<span style="width:6px;height:6px;border-radius:50%;background:' + x.cham + ';box-shadow:0 0 0 1px #fff"></span>';
      }).join('') + '</div></button>';
  }).join('') + '</div>';
  var dong = bdDongNgay(chon);
  return dai + '<div style="font-size:13px;font-weight:700;color:#667085;margin:0 2px 8px">' + h(bdNgayChu(chon.ngay).toUpperCase()) + ' · ' + (chon.bai || []).length + ' bài</div>' +
    (dong.length ? dong.map(function (x) { return x.trong ? bdOTrong(x.gio, chon.ngay) : bdTheLich(x.bai); }).join('')
      : '<div class="card"><div class="emp" style="padding:18px">Ngày này chưa có bài.</div></div>');
}

function bdLichThang(dl) {
  return '<div style="display:grid;grid-template-columns:repeat(7,1fr);gap:4px;margin-top:10px">' +
    ['T2', 'T3', 'T4', 'T5', 'T6', 'T7', 'CN'].map(function (t) { return '<div style="text-align:center;font-size:13px;font-weight:700;color:#667085;padding:4px 0">' + t + '</div>'; }).join('') +
    (dl.thang || []).map(function (n) {
      if (!n) return '<div></div>';
      var bai = n.bai || [];
      return '<button data-bdngay="' + n.ngay + '" style="min-height:76px;min-width:0;padding:4px;border-radius:10px;border:' + (n.hom_nay ? '2px solid #0B7C93' : '1px solid #e4e7ec') +
        ';background:' + (n.da_qua ? '#f9fafb' : '#fff') + ';font:inherit;text-align:left;cursor:pointer;display:flex;flex-direction:column;gap:3px">' +
        '<span style="font-size:13px;font-weight:800;color:' + (n.da_qua ? '#98a2b3' : '#101828') + '">' + (+n.ngay.slice(8, 10)) + '</span>' +
        (bai.length ? '<span style="display:flex;gap:2px;flex-wrap:wrap">' + bai.slice(0, 2).map(function (b) {
          return '<span style="width:22px;height:22px;border-radius:6px;background:#f2f4f7 center/cover' + (b.anh ? ' url(' + h(b.anh) + ')' : '') +
            ';box-shadow:inset 0 -3px 0 ' + bdTtMau(b.trang_thai).mau + '"></span>';
        }).join('') + (bai.length > 2 ? '<span style="font-size:13px;color:#667085;font-weight:700">+' + (bai.length - 2) + '</span>' : '') + '</span>' : '') + '</button>';
    }).join('') + '</div>' +
    '<div style="display:flex;flex-wrap:wrap;gap:10px;font-size:13px;color:#475467;margin:10px 2px">' + ['Nháp', 'Chờ duyệt', 'Đã hẹn giờ', 'Chờ đăng tay', 'Đã đăng'].map(function (k) {
      return '<span style="display:inline-flex;align-items:center;gap:5px"><span style="width:10px;height:10px;border-radius:3px;background:' + BD_TT[k].mau + '"></span>' + BD_TT[k].ten + '</span>';
    }).join('') + '</div>';
}

/* Ô tìm nhanh đầu danh sách (AGENTS 2b.5): gõ là lọc ngay trên máy, không dấu cũng khớp.
   Chỉ vẽ lại phần danh sách nên ô tìm giữ con trỏ. */
function bdBoDau(s) { return String(s || '').normalize('NFD').replace(/[\u0300-\u036f]/g, '').replace(/đ/g, 'd').replace(/Đ/g, 'D').toLowerCase(); }
function bdKhopTim(chu, q) {
  var t = bdBoDau(chu);
  return bdBoDau(q).split(/\s+/).filter(Boolean).every(function (w) { return t.indexOf(w) >= 0; });
}
function bdOTim(goiY) {
  return '<input class="tin" id="bdTim" type="search" placeholder="' + h(goiY) + '" value="' + h(BD.tim || '') + '" style="font-size:16px;text-align:left;padding:0 12px;margin-top:10px">';
}
function bdDsLoc(dl) {
  var q = BD.tim || '';
  if (BD.xem === 'bt' && dl.kho) return bdKhoDs(dl);
  if (BD.xem === 'bt') {
    var bt = (dl.bt || []).filter(function (b) { return !q || bdKhopTim(b.tieu_de + ' ' + b.trich + ' ' + b.nguoi + ' ' + (b.the || []).map(function (t) { return '#' + t; }).join(' '), q); });
    return bt.length ? bt.map(bdTheBanThao).join('') : '<div class="card"><div class="emp" style="padding:18px">' + (q ? 'Không thấy bản thảo nào khớp "' + h(q) + '".' : 'Chưa có bản thảo nào.') + '</div></div>';
  }
  var ds = (dl.ds || []).filter(function (b) {
    return !q || bdKhopTim(b.tieu_de + ' ' + bdTtMau(b.trang_thai).ten + ' ' + (b.kenh || []).map(function (k) { return bdKenh(k.k).ten; }).join(' '), q);
  });
  var truoc = '';
  return ds.length ? ds.map(function (b) {
    var dau = b.ngay && b.ngay !== truoc ? '<div style="font-size:13px;font-weight:700;color:#667085;margin:4px 2px">' + h(bdNgayChu(b.ngay)) + '</div>' : '';
    truoc = b.ngay || truoc;
    return dau + bdTheLich(b);
  }).join('') : '<div class="card"><div class="emp" style="padding:18px">' + (q ? 'Không thấy bài nào khớp "' + h(q) + '".' : 'Chưa có bài nào ở mục này.') + '</div></div>';
}
/* v670 (anh Việt 17/11): dải chip trạng thái ở đầu màn thay thẻ "2 bài chưa hẹn giờ"
   lệch dòng. Đủ mọi loại chip lọc của Danh sách, mỗi chip một số đếm canh giữa trong
   viên tròn; bấm chip nào cũng mở Danh sách lọc đúng loại đó. Số đếm lấy từ máy chủ
   (viec.dem, một nguồn với câu lọc), không tự đếm ở máy. Chip đang chọn tô đậm khi đang
   ở Danh sách; Danh sách không còn hàng chip riêng. */
var BD_DAI_MAU = { '': '#05323C', chua_gio: '#667085' };
function bdDaiTrangThai(dl) {
  var v = dl.viec || {}, dem = v.dem || { chua_gio: v.chua_gio || 0, 'Chờ duyệt': v.cho_duyet || 0 };
  var o = BD_DS_LOC;
  return '<div class="card bd-dai" style="padding:8px;margin-bottom:10px"><div style="display:flex;flex-direction:row;flex-wrap:nowrap;gap:8px;overflow-x:auto;-webkit-overflow-scrolling:touch;scrollbar-width:none">' +
    o.map(function (x) {
      var k = x[0], so = +dem[k] || 0, on = BD.xem === 'ds' && BD.tt === k;
      var mau = BD_DAI_MAU[k] || bdTtMau(k).mau;
      return '<button data-bdviec="' + h(k) + '" aria-pressed="' + on + '" aria-label="' + h(x[1]) + ': ' + so + ' bài" ' +
        'style="flex:0 0 auto;display:inline-flex;align-items:center;gap:8px;min-height:44px;padding:0 6px 0 14px;border-radius:999px;cursor:pointer;font:inherit;white-space:nowrap;' +
        'border:1.5px solid ' + (on ? '#05323C' : '#d7dce5') + ';background:' + (on ? '#05323C' : '#fff') + ';color:' + (on ? '#fff' : so ? '#1d2939' : '#98a2b3') + '">' +
        '<span style="font-size:14px;font-weight:' + (on ? 800 : 600) + ';line-height:1">' + h(x[1]) + '</span>' +
        '<span style="display:inline-flex;align-items:center;justify-content:center;min-width:28px;height:28px;padding:0 7px;box-sizing:border-box;border-radius:14px;' +
        'font-size:13.5px;font-weight:800;line-height:28px;padding-top:1px;font-variant-numeric:tabular-nums;background:' + (on ? '#fff' : so ? mau : '#f2f4f7') + ';color:' + (on ? '#05323C' : so ? '#fff' : '#98a2b3') + '">' + so + '</span></button>';
    }).join('') + '</div></div>';
}
function bdDanhSach(dl) {
  return bdOTim('Tìm theo tên bài, kênh, trạng thái') +
    '<div style="font-size:13px;color:#667085;margin:10px 2px 8px">' + h(dl.ky_chu || '') + '</div>' +
    '<div id="bdDsO">' + bdDsLoc(dl) + '</div>';
}

function bdTheBanThao(b) {
  var nhan = b.cho_gd ? ' · Chờ giám đốc duyệt' : b.tra ? ' · Giám đốc trả lại' : b.trang_thai === 'Chờ duyệt' ? ' · Chờ duyệt' : '';
  return '<div style="position:relative;margin:0 0 8px">' +
    '<button data-bdbai="' + h(b.name) + '" class="card" style="display:flex;flex-direction:row;gap:12px;width:100%;box-sizing:border-box;text-align:left;border:0;font:inherit;color:inherit;cursor:pointer;padding:12px 52px 12px 12px;align-items:flex-start;margin:0">' +
    (b.anh ? '<span style="flex:0 0 56px;height:56px;border-radius:10px;background:#f2f4f7 center/cover no-repeat url(' + h(b.anh) + ')"></span>'
      : '<span style="flex:0 0 56px;height:56px;border-radius:10px;background:#f2f4f7;display:flex;align-items:center;justify-content:center;font-size:22px">📝</span>') +
    '<span style="flex:1;min-width:0"><span style="display:flex;align-items:center;gap:6px;min-width:0"><b style="flex:1;min-width:0;font-size:15px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis">' + h(b.tieu_de) + '</b>' + bdChipHieu(b.hieu) + '</span>' +
    (b.trich ? '<span style="display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden;font-size:13.5px;color:#475467;line-height:1.4;margin-top:2px">' + h(b.trich) + '</span>' : '') +
    ((b.the || []).length ? '<span style="display:block;font-size:13px;font-weight:700;color:#0B7C93;margin-top:4px;line-height:1.5">' + b.the.map(function (t) { return '#' + h(t); }).join(' ') + '</span>' : '') +
    '<span style="display:block;font-size:13px;color:#98a2b3;margin-top:4px">Sửa ' + h(bdLucChu(b.luc)) + ' · ' + h(b.nguoi || '') + (b.so_anh ? ' · ' + b.so_anh + ' ảnh' : ' · chưa có ảnh') +
    '<b style="color:' + (b.tra ? '#b42318' : '#b54708') + '">' + h(nhan) + '</b></span></span></button>' +
    '<button data-bdsao="' + h(b.name) + '" aria-pressed="' + (b.sao ? 'true' : 'false') + '" aria-label="' + (b.sao ? 'Bỏ sao' : 'Gắn sao') + '" ' +
    'style="position:absolute;top:4px;right:4px;width:44px;height:44px;border:0;background:none;font-size:22px;cursor:pointer;color:' + (b.sao ? '#f79009' : '#c0c5cf') + '">' + (b.sao ? '★' : '☆') + '</button></div>';
}
/* Sổ chủ đề (anh Việt 17/11/2026, phương án A như sổ Evernote): máy tính có cột chủ đề
   bên trái, điện thoại là dải chip. Lọc chủ đề, sao, thẻ ở máy chủ (trước giới hạn 200). */
function bdMucCd(cdl) {
  var ds = [['*', '⭐', 'Gắn sao', cdl.so_sao], ['', '🗂️', 'Tất cả', cdl.tong]];
  (cdl.ds || []).forEach(function (x) { ds.push([x.ma, x.bt || '🗂️', x.ten, x.so]); });
  if (cdl.khong_chu_de) ds.push(['-', '📂', 'Chưa có chủ đề', cdl.khong_chu_de]);
  return ds;
}
function bdTenCd(cdl, ma) {
  var m = bdMucCd(cdl).filter(function (x) { return x[0] === ma; })[0];
  return m ? m[1] + ' ' + m[2] : '🗂️ Tất cả';
}
function bdKhoBanThao(dl) {
  var cdl = dl.chu_de || { ds: [] }, muc = bdMucCd(cdl), cdThat = (cdl.ds || []).some(function (x) { return x.ma === BD.cd; });
  var cot = '<div class="bd-cot card" style="display:none;padding:8px">' +
    '<div style="font-size:13px;font-weight:800;color:#667085;margin:4px 8px 6px">CHỦ ĐỀ</div>' +
    muc.map(function (x, i) {
      var on = x[0] === BD.cd;
      return (i === 2 ? '<div style="border-top:1px solid #eaecf0;margin:4px 8px"></div>' : '') +
        '<button data-bdcd="' + h(x[0]) + '" aria-pressed="' + on + '" style="display:flex;align-items:center;gap:8px;width:100%;min-height:44px;border:0;border-radius:10px;padding:0 10px;font:inherit;font-size:14px;text-align:left;cursor:pointer;' +
        'background:' + (on ? '#E4F9FD' : 'none') + ';font-weight:' + (on ? 800 : 600) + ';color:#101828"><span style="flex:0 0 22px">' + x[1] + '</span><span style="flex:1;min-width:0;overflow:hidden;text-overflow:ellipsis;white-space:nowrap">' + h(x[2]) + '</span>' +
        '<span style="font-size:13px;color:#98a2b3;font-weight:600">' + (x[3] || '') + '</span></button>';
    }).join('') +
    (cdl.sua ? '<button class="btn gh" data-bdcdmoi="1" style="margin:8px 0 0;width:100%;min-height:44px;font-size:14px">＋ Chủ đề mới</button>' : '') + '</div>';
  var chip = '<div class="bd-chipcd" style="margin-top:10px">' + locGon([{ ten: 'Chủ đề', html: '<div class="chips">' + muc.map(function (x) { return bdChip('data-bdcd="' + h(x[0]) + '"', x[1] + ' ' + h(x[2]) + (x[3] ? ' <span style="opacity:.7">' + x[3] + '</span>' : ''), x[0] === BD.cd); }).join('') + '</div>' }],
    { nut: cdl.sua ? bdChip('data-bdcdmoi="1" aria-label="Chủ đề mới"', '＋', false) : '' }) + '</div>';
  var the = {};
  (dl.bt || []).forEach(function (b) { (b.the || []).forEach(function (t) { the[t] = (the[t] || 0) + 1; }); });
  var theDs = Object.keys(the).sort(function (a, c) { return the[c] - the[a] || (a < c ? -1 : 1); }).slice(0, 12);
  if (BD.theLoc && theDs.indexOf(BD.theLoc) < 0) theDs.unshift(BD.theLoc);
  var phai = '<div>' + chip +
    '<div style="display:flex;align-items:center;gap:8px;margin:12px 2px 0"><b style="flex:1;min-width:0;font-size:16px">' + h(bdTenCd(cdl, BD.cd)) + '</b>' +
    (cdThat && cdl.sua ? '<button data-bdcdsua="' + h(BD.cd) + '" style="min-height:44px;border:0;background:none;font:inherit;font-size:14px;font-weight:700;color:#0B7C93;padding:0 6px">✏️ Sửa chủ đề</button>' : '') + '</div>' +
    (bdCdStory(cdl) ? '<div style="margin-top:8px">' + bdPhanDoan('data-bdkho', [['0', 'Bản thảo'], ['1', 'Đã đăng']], BD.kho ? '1' : '0') + '</div>' : '') +
    (dl.kho ? bdKhoDau(dl) + '<div id="bdDsO">' + bdDsLoc(dl) + '</div></div>' :
    '<button class="btn gh" data-bdnhap="1" style="margin:8px 0 0;width:100%;min-height:44px;font-size:15px">📄 Nhập tệp Word, Excel thành bản thảo' + (cdThat ? ' vào chủ đề này' : '') + '</button>' +
    '<div style="font-size:13px;color:#667085;margin-top:6px;line-height:1.45">Word hoặc tệp chữ: mỗi tệp một bản thảo. Excel: mỗi dòng một bản thảo, cột Nội dung bắt buộc; có cột Tiêu đề, Ngày, Giờ, Kênh thì hệ thống điền sẵn.</div>' +
    bdOTim('Tìm trong ' + bdTenCd(cdl, BD.cd).replace(/^\S+ /, '') + ': tên, nội dung, #thẻ') +
    (theDs.length ? '<div style="margin-top:8px">' + locGon([{ ten: 'Lọc thẻ', chon: 1, html: '<div class="chips">' +
      theDs.map(function (t) { var on = t === BD.theLoc; return '<button data-bdlocthe="' + h(t) + '" aria-pressed="' + on + '" style="min-height:44px;border:0;border-radius:999px;padding:0 12px;font:inherit;font-size:13.5px;font-weight:700;cursor:pointer;background:' + (on ? '#05323C' : '#E4F9FD') + ';color:' + (on ? '#fff' : '#0B7C93') + '">#' + h(t) + (on ? ' ✕' : '') + '</button>'; }).join('') + '</div>' }]) + '</div>' : '') +
    '<div style="font-size:13px;color:#667085;margin:10px 2px 8px">' + h(dl.ky_chu || '') + '</div>' +
    '<div id="bdDsO">' + bdDsLoc(dl) + '</div></div>');
  return '<div class="bd-bt" style="margin-top:10px">' + cot + phai + '</div>';
}
/* ---------- v1311 Kho story (anh Việt chọn 31/12/2026): story đã đăng nằm lại ở chủ đề Story ----------
   Không thêm màn: thẻ Đã đăng cạnh Bản thảo khi đang mở chủ đề Story. Món, hạn dùng ghi ngay
   trong màn soạn bài; Dùng lại ra một bản nháp mới có hình riêng, vẫn phải duyệt. */
var KS_P = 'vagabond.kho_story.';
var KS = { chang: '', mon: '', luc: '', hien: 60 };
var KS_HAN = { con: ['Còn dùng được', '#067647', '#ecfdf3'], chua: ['Chưa kiểm hạn', '#b54708', '#fffaeb'], het: ['Hết hạn', '#b42318', '#fef3f2'] };
var KS_LUC = [{ k: 'moi', ten: '30 ngày qua' }, { k: 'vua', ten: '1 đến 3 tháng' }, { k: 'lau', ten: 'Hơn 3 tháng' }];
function bdCdStory(cdl) { return ((cdl && cdl.ds) || []).some(function (x) { return x.ma === BD.cd && x.story; }); }
/* THUẦN: khoảng cách từ lần đăng gần nhất tới hôm nay, theo ngày lịch. */
function ksLuc(luc, homNay) {
  var so = function (s) { var p = String(s || '').slice(0, 10).split('-'); return Date.UTC(+p[0], (+p[1] || 1) - 1, +p[2] || 1) / 86400000; };
  if (!luc) return 'lau';
  var n = so(homNay) - so(luc);
  return n <= 30 ? 'moi' : n <= 90 ? 'vua' : 'lau';
}
function ksChipHan(han) {
  var m = KS_HAN[(han || {}).k] || KS_HAN.chua;
  return '<span style="display:inline-block;font-size:13px;font-weight:800;color:' + m[1] + ';background:' + m[2] + ';border-radius:999px;padding:3px 9px">' + h((han || {}).chu || m[0]) + '</span>';
}
function ksTenMon(x) { return (x.mon || []).map(function (m) { return m.ten + (m.ngung ? ' (ngừng bán)' : ''); }).join(', '); }
function bdKhoCc(dl) {
  var ds = dl.kho || [], dem = { tat_ca: ds.length }, demMon = { tat_ca: ds.length }, demLuc = { tat_ca: ds.length }, ten = {};
  ds.forEach(function (x) {
    dem[x.han.k] = (dem[x.han.k] || 0) + 1;
    var l = ksLuc(x.luc, dl.hom_nay); demLuc[l] = (demLuc[l] || 0) + 1;
    (x.mon || []).forEach(function (m) { ten[m.ma] = m.ten; demMon[m.ma] = (demMon[m.ma] || 0) + 1; });
    if (!(x.mon || []).length) { var k = x.khong_mon ? '-' : '?'; demMon[k] = (demMon[k] || 0) + 1; }
  });
  var mon = Object.keys(ten).sort(function (a, b) { return demMon[b] - demMon[a] || (ten[a] < ten[b] ? -1 : 1); }).map(function (k) { return { k: k, ten: ten[k] }; });
  if (demMon['?']) mon.push({ k: '?', ten: 'Chưa ghi món' });
  if (demMon['-']) mon.push({ k: '-', ten: 'Không gắn món' });
  return { ma: 'ks', chang: { ten: 'Hạn dùng', tatCa: 'Mọi hạn dùng', nhieu: 1, chon: KS.chang, dem: dem, ds: ['con', 'chua', 'het'].map(function (k) { return { k: k, ten: KS_HAN[k][0] }; }) },
    ho: [{ k: 'mon', ten: 'Món', tatCa: 'Mọi món', nhieu: 1, chon: KS.mon, dem: demMon, ds: mon },
      { k: 'luc', ten: 'Đăng gần nhất', tatCa: 'Mọi lúc', nhieu: 1, chon: KS.luc, dem: demLuc, ds: KS_LUC }] };
}
function bdKhoDau(dl) {
  return bdOTim('Tìm story: tên, món') + '<div style="margin-top:8px">' + dsCongCu(bdKhoCc(dl)) + '</div>';
}
function bdKhoDs(dl) {
  var ds = (dl.kho || []).filter(function (x) {
    return locKhop(KS.chang, x.han.k) && locKhop(KS.luc, ksLuc(x.luc, dl.hom_nay)) &&
      locKhop(KS.mon, (x.mon || []).length ? x.mon.map(function (m) { return m.ma; }) : [x.khong_mon ? '-' : '?']) &&
      (!BD.tim || bdKhopTim(x.tieu_de + ' ' + ksTenMon(x), BD.tim));
  });
  if (!ds.length) return '<div class="card" style="margin-top:8px"><div class="emp" style="padding:18px">' + ((dl.kho || []).length ? 'Không có story nào khớp bộ lọc.' : 'Chưa có story nào lên kênh. Story đăng từ màn này xong sẽ nằm lại ở đây để dùng lại.') + '</div></div>';
  return '<div style="font-size:13px;color:#667085;margin:10px 2px 8px">' + ds.length + ' story đã đăng, mới nhất trước</div>' + ds.slice(0, KS.hien).map(bdTheKho).join('') +
    (ds.length > KS.hien ? '<button class="btn gh" data-kshon="1" style="margin:4px 0 0;min-height:44px">Xem thêm ' + Math.min(60, ds.length - KS.hien) + ' story</button>' : '');
}
function bdTheKho(x) {
  var mon = ksTenMon(x);
  return '<div class="card" style="display:flex;flex-direction:row;gap:12px;align-items:stretch;padding:10px;margin:0 0 8px">' +
    '<button data-bdbai="' + h(x.name) + '" aria-label="Xem story ' + h(x.tieu_de) + '" style="flex:0 0 84px;height:149px;border:0;border-radius:10px;padding:0;overflow:hidden;background:#f2f4f7;cursor:pointer">' +
    (x.anh ? '<img src="' + h(x.anh) + '" alt="" loading="lazy" style="display:block;width:84px;height:149px;object-fit:cover">' : '') + '</button>' +
    '<div style="flex:1;min-width:0;display:flex;flex-direction:column;gap:5px"><div style="display:flex;gap:6px;align-items:flex-start"><b style="flex:1;min-width:0;font-size:15px;line-height:1.3;display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden">' + h(x.tieu_de) + '</b>' + bdChipHieu(x.hieu) + '</div>' +
    '<div style="font-size:13px;color:#475467;line-height:1.4;display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden">' + (mon ? h(mon) : x.khong_mon ? 'Không gắn món' : '<span style="color:#b54708">Chưa ghi món</span>') + '</div>' +
    '<div style="display:flex;align-items:center;gap:6px;flex-wrap:wrap;font-size:13px;color:#667085">' + bdChongAvatar(x.kenh) + '<span>' + (x.luc ? h(bdNgayChu(x.luc.slice(0, 10)) + '/' + x.luc.slice(0, 4)) : '') + (x.so_lan > 1 ? ' · đã đăng ' + x.so_lan + ' lần' : '') + '</span></div>' +
    '<div>' + ksChipHan(x.han) + '</div>' +
    '<button class="btn" data-bddunglai="' + h(x.name) + '" style="margin:auto 0 0;min-height:44px;font-size:15px">🔁 Dùng lại</button></div></div>';
}
/* Dùng lại: máy chủ tạo bản nháp có hình riêng (đang có bản nháp của hình này thì trả bản đó). */
async function bdDungLai(ma, han) {
  if (han && han.k === 'het' && !(await confirmSheet('Hình này đã hết hạn dùng', han.chu + '. Hình có thể ghi ngày hoặc ưu đãi đã hết. Vẫn tạo bản nháp để sửa hay thay hình?', 'Vẫn dùng lại'))) return;
  var dl;
  busy(true);
  try { dl = await api(KS_P + 'dung_lai', { ma: ma }); } catch (e) { busy(false); return bdLoi(e); }
  busy(false);
  toast(dl.da_co ? 'Hình này đang có một bản nháp chưa đăng, đã mở bản đó.' : 'Đã tạo bản nháp mới từ story này. Xem lại, chọn giờ rồi duyệt.', 4000);
  go(function () { return scrBaiDangSoan(dl.bai.name, dl); });
}
/* Các dòng riêng của Story trong thẻ thuộc tính. Món, hạn dùng sửa được cả khi story đã đăng. */
function bdDongStory(bai, khoa) {
  if (bai.kieu !== 'Story' || !bai.han) return '';
  var huy = bai.trang_thai === 'Đã huỷ', mon = bai.mon || [], tay = !!bai.dang_tay, lt = bai.lan_truoc;
  var chuMon = mon.length ? mon.slice(0, 3).map(function (m) { return '<span style="display:inline-flex;align-items:center;gap:6px;max-width:100%">' + anhMon(m.anh) + '<span style="min-width:0">' + h(m.ten) + '</span></span>'; }).join('') + (mon.length > 3 ? '<span>+' + (mon.length - 3) + '</span>' : '')
    : '<span style="color:#98a2b3;font-weight:600">' + (bai.khong_mon ? 'Không gắn món' : 'Chọn món trong hình') + '</span>';
  return (lt ? '<div style="border-top:1px solid #f2f4f7;padding:10px 0 10px 32px;font-size:13.5px;color:#475467;line-height:1.45">🔁 Dùng lại từ story cũ' + (lt.so ? ': hình này đã đăng ' + lt.so + ' lần, gần nhất ' + h(bdLucChu(lt.luc)) : '') + '</div>' : '') +
    bdDongTinh(huy, '🍰', 'Món', chuMon, 'data-ksmon="1"') +
    bdDongTinh(huy, '⏳', 'Hạn dùng lại', ksChipHan(bai.han), 'data-kshan="1"') +
    /* Bài đã khoá mà không chọn đăng tay thì dòng này không còn nghĩa: ẩn. */
    (khoa && !tay ? '' : '<button ' + (khoa ? 'disabled ' : '') + 'data-kstay="1" role="switch" aria-checked="' + tay + '" style="display:flex;align-items:center;gap:10px;width:100%;min-height:56px;border:0;border-top:1px solid #f2f4f7;background:none;font:inherit;text-align:left;padding:6px 0;color:#101828;cursor:' + (khoa ? 'default' : 'pointer') + '">' +
    '<span style="flex:0 0 22px;font-size:17px">✋</span><span style="flex:1;min-width:0"><b style="display:block;font-size:15px">Đăng tay để gắn sticker</b><span style="display:block;font-size:13px;color:#667085;line-height:1.4">' +
    (tay ? 'Hệ thống không tự đăng. Tới giờ hẹn nhóm Marketing nhận tin nhắc.' : 'Bật khi cần sticker link, nhạc, bình chọn. Tắt thì hệ thống tự đăng.') + '</span></span>' + bdCongTac(tay) + '</button>') +
    (tay ? bdDongTinh(khoa, '🔗', 'Link cần gắn', bai.link_gan ? '<span style="overflow-wrap:anywhere;font-size:14px">' + h(bai.link_gan) + '</span>' : '<span style="color:#98a2b3;font-weight:600">' + (khoa ? 'Không có' : 'Dán link cho sticker') + '</span>', 'data-kslink="1"') : '');
}
async function ksGhi(ts) {
  var ma = BD.bai.name, dl;
  if (BD.bai.sua && !(await bdLuuChac())) return null;
  try { dl = await api(KS_P + 'ghi', Object.assign({ ma: ma }, ts)); } catch (e) { bdLoi(e); return null; }
  bdVeLai(dl);
  return dl;
}
async function ksThemMon() {
  var ds = await vgbChonMon({ tieu_de: 'Món trong hình', nhieu: true });
  if (ds && ds.length) return ksGhi({ them: JSON.stringify(ds.map(function (m) { return m.ma; })) });
}
function bdSheetMon() {
  var bai = BD.bai, mon = bai.mon || [];
  var ov = crmMoSheet('<div class="shl" style="flex:1 1 auto;min-height:0;margin:0 -16px;padding:0 16px"><div style="font-size:17px;font-weight:800;margin:0 2px 4px">Món trong hình</div><div style="font-size:13px;color:#667085;margin:0 2px 10px">Để tìm lại story theo món. Không đăng lên kênh.</div>' +
    mon.map(function (m) {
      return '<div style="display:flex;align-items:center;gap:10px;min-height:52px;border-top:1px solid #f2f4f7">' + anhMon(m.anh) + '<span style="flex:1;min-width:0;font-size:15px;font-weight:700">' + h(m.ten) + (m.ngung ? '<span style="display:block;font-size:13px;font-weight:600;color:#b42318">Đã ngừng bán</span>' : '') + '</span>' +
        '<button data-ksbo="' + h(m.ma) + '" style="min-height:44px;border:0;background:none;font:inherit;font-size:14px;font-weight:700;color:#b42318;padding:0 8px;cursor:pointer">Bỏ</button></div>';
    }).join('') +
    '<button class="btn" data-ksthem="1" style="margin:12px 0 0">' + (mon.length ? '＋ Thêm món' : '🍰 Chọn món') + '</button>' +
    (mon.length ? '' : '<button class="btn gh" data-kskhong="1" style="margin:8px 0 0">' + (bai.khong_mon ? '✓ ' : '') + 'Không gắn món (không gian, lời chúc)</button>') + '</div>');
  ov.onclick = function (e) {
    var t;
    if (e.target === ov) return ov.remove();
    if (e.target.closest('[data-ksthem]')) { ov.remove(); return bdMotLan(ksThemMon); }
    if (e.target.closest('[data-kskhong]')) { ov.remove(); return bdMotLan(function () { return ksGhi({ khong_mon: 1 }); }); }
    if ((t = e.target.closest('[data-ksbo]'))) { ov.remove(); var ma = t.getAttribute('data-ksbo'); return bdMotLan(function () { return ksGhi({ bo: ma }); }); }
  };
}
function bdSheetHan() {
  var han = BD.bai.han || {};
  var ov = crmMoSheet('<div style="font-size:17px;font-weight:800;margin:0 2px 10px">Hạn dùng lại của hình</div>' +
    [['Chưa kiểm', 'Chưa xem hình có ghi ngày, giá hay ưu đãi không. Vẫn duyệt và đăng bình thường.'],
      ['Dùng tới ngày', 'Hình có ghi ngày, ưu đãi, hoặc món chỉ bán theo mùa. Qua ngày đó hệ thống nhắc trước khi dùng lại.'],
      ['Dùng quanh năm', 'Hình không ghi ngày, giá hay ưu đãi. Lúc nào cũng dùng lại được.']].map(function (x) {
      var on = han.kieu === x[0];
      return '<button data-kschonhan="' + x[0] + '" aria-pressed="' + on + '" style="display:block;width:100%;text-align:left;min-height:56px;border:' + (on ? '2px solid #05323C' : '1px solid #e4e7ec') + ';border-radius:14px;background:' + (on ? '#E4F9FD' : '#fff') + ';font:inherit;padding:10px 12px;margin-bottom:8px;cursor:pointer">' +
        '<b style="font-size:15px">' + x[0] + (on ? ' ✓' : '') + '</b><span style="display:block;font-size:13px;color:#667085;line-height:1.45">' + x[1] + '</span></button>';
    }).join(''));
  ov.onclick = async function (e) {
    var t = e.target.closest('[data-kschonhan]'), ngay = '';
    if (!t) { if (e.target === ov) ov.remove(); return; }
    ov.remove();
    var kieu = t.getAttribute('data-kschonhan');
    if (kieu === 'Dùng tới ngày') {
      ngay = await hoiChu('Dùng tới ngày nào?', 'Ngày cuối còn đăng được hình này.', han.ngay || '', { kieu: 'date', bat_buoc: true, nut: 'Lưu hạn dùng' });
      if (!ngay) return;
    }
    return bdMotLan(function () { return ksGhi({ han_kieu: kieu, han_ngay: ngay }); });
  };
}
async function bdSuaLinkGan() {
  var ma = BD.bai.name, v = await hoiChu('Link cần gắn', 'Link dán vào sticker Link của story. Tới giờ đăng, tin nhắc có sẵn link này.', bdGt('link_gan') || '', { kieu: 'url', goi_y: 'https://...', nut: 'Lưu link', kiem: bdKiemLink });
  if (v === null || !BD.bai || BD.bai.name !== ma || v === (bdGt('link_gan') || '')) return;
  return bdLuuVeLai({ link_gan: v });
}
/* Bấm trong màn soạn: trả true là đã xử. */
function bdBamStory(e) {
  if (e.target.closest('[data-ksmon]')) { bdSheetMon(); return true; }
  if (e.target.closest('[data-kshan]')) { bdSheetHan(); return true; }
  if (e.target.closest('[data-kstay]')) { bdLuuVeLai({ dang_tay: +bdGt('dang_tay') ? 0 : 1 }); return true; }
  if (e.target.closest('[data-kslink]')) { bdMotLan(bdSuaLinkGan); return true; }
  if (e.target.closest('[data-kschep]')) { bdChepChu(BD.bai.link_gan || '').then(function (ok) { toast(ok ? 'Đã chép link. Dán vào sticker Link trong app.' : 'Máy không cho chép tự động; giữ ngón tay trên link để chép.', 3500); }); return true; }
  return false;
}

function bdNhap() {
  var inp = document.createElement('input');
  inp.type = 'file'; inp.accept = '.docx,.xlsx,.txt,.md';
  inp.onchange = function () { var f = inp.files && inp.files[0]; if (f) bdMotLan(function () { return bdNhapTep(f); }); };
  inp.click();
}
async function bdNhapTep(f) {
  busy(true);
  var dl;
  try {
    var fd = new FormData();
    fd.append('file', f, f.name);
    fd.append('is_private', '1');
    var hd = {};
    hd['X-Frappe-' + 'CSRF-' + 'Token'] = frappe.csrf_token;
    var r = await fetch('/api/method/upload_file', { method: 'POST', headers: hd, body: fd }), j = {};
    try { j = await r.json(); } catch (e) { }
    if (!r.ok || !j.message || !j.message.file_url) throw new Error('Chưa tải được tệp ' + f.name + '. Tệp có thể quá nặng; thử tệp dưới 10 MB.');
    dl = await api(BD_P + 'nhap_tep', { file_url: j.message.file_url, chu_de: bdCdThat() });
  } catch (e) { busy(false); return bdLoi(e); }
  busy(false);
  toast('Đã tạo ' + dl.so + ' bản thảo' + (dl.hen ? '; ' + dl.hen + ' bản có sẵn giờ hẹn nằm trên lịch' : ''), 4500);
  if (dl.so === 1 && !dl.hen) return go(function () { return scrBaiDangSoan(dl.ma[0]); });
  BD.xem = 'bt';
  return scrBaiDang();
}

/* v1311: tin Zalo "Đến giờ đăng bài" mở thẳng đúng bài (?mo=<mã>), một lần; lùi về là lịch. */
var BD_MO = null;
try { BD_MO = vgbMoTuDiaChi(location.search, location.pathname, '/bai-dang-mang-xa-hoi'); } catch (eBdMo) { BD_MO = null; }
async function scrBaiDang(dl) {
  if (BD_MO) { var moBd = BD_MO; BD_MO = null; return go(function () { return scrBaiDangSoan(moBd); }); }
  var tieuDe = 'Bài đăng mạng xã hội';
  bdCss();
  bdBaoKetNoiGg();
  if (!dl) {
    /* Bấm đổi Tuần, Tháng, lọc kênh liên tiếp: lượt trả lời cũ đến muộn không được vẽ đè lượt mới. */
    var luot = BD.luot = (BD.luot || 0) + 1;
    frame(tieuDe, '<div class="emp"><div class="e1">⏳</div><div>Đang đọc lịch đăng bài...</div></div>');
    try { dl = await api(BD_P + 'lich', { xem: BD.xem, moc: BD.moc, kenh: BD.loc.join(','), trang_thai: BD.xem === 'ds' ? BD.tt : '', chu_de: BD.xem === 'bt' ? BD.cd : '', the: BD.xem === 'bt' ? BD.theLoc : '', kho: BD.xem === 'bt' && BD.kho ? 1 : 0 }); }
    catch (e) { if (luot !== BD.luot) return; return frame(tieuDe, crmTrong('⚠️', h(errMsg(e)) + '<div style="margin-top:6px">Mở lại màn, hoặc báo quản trị hệ thống.</div>')); }
    if (luot !== BD.luot) return;
  }
  BD.dl = dl; BD.moc = dl.moc;
  var html = bdDaiTrangThai(dl) +
    bdPhanDoan('data-bdxem', [['tuan', 'Tuần'], ['thang', 'Tháng'], ['ds', 'Danh sách'], ['bt', 'Bản thảo']], BD.xem) +
    (BD.xem === 'bt' ? bdKhoBanThao(dl) : (BD.xem === 'ds' ? '' : '<div style="display:flex;align-items:center;gap:6px;margin-top:10px">' +
      '<button class="btn gh" data-bdlui="-1" aria-label="Kỳ trước" style="margin:0;width:44px;min-height:44px;padding:0;font-size:20px">‹</button>' +
      '<b style="flex:1;text-align:center;font-size:16px">' + h(dl.ky_chu || '') + '</b>' +
      '<button class="btn gh" data-bdlui="1" aria-label="Kỳ sau" style="margin:0;width:44px;min-height:44px;padding:0;font-size:20px">›</button></div>') +
    '<div style="display:flex;align-items:center;gap:4px;margin-top:8px"><span style="font-size:13px;color:#667085;font-weight:700;margin-right:4px">KÊNH</span>' +
    BD_KENH.map(function (x) {
      var tat = BD.loc.length && BD.loc.indexOf(x.k) < 0;
      return '<button data-bdlockenh="' + x.k + '" aria-pressed="' + !tat + '" aria-label="Lọc ' + x.ten + '" title="' + x.ten + '" style="width:44px;height:44px;border:0;background:none;padding:0;cursor:pointer;display:inline-flex;align-items:center;justify-content:center">' + bdAvatar(x.k, 32, '', tat) + '</button>';
    }).join('') + (BD.loc.length ? '<button data-bdlockenh="" style="min-height:44px;border:0;background:none;font:inherit;font-size:13.5px;font-weight:700;color:#0B7C93;padding:0 6px">Mọi kênh</button>' : '') + '</div>' +
    (BD.xem === 'thang' ? bdLichThang(dl) : BD.xem === 'ds' ? bdDanhSach(dl) : bdLichTuan(dl)));
  var b = frame(tieuDe, '<div class="bd-hep">' + html + '</div>', { action: '⚙️',
    footer: '<div class="bd-hep"><button class="btn" data-bdmoi="1" style="margin:0">' + (BD.xem === 'bt' ? '＋ Bản thảo mới' : '＋ Bài mới') + '</button></div>' });
  /* Nút Bài mới nằm ở chân màn (khối .vf), ngoài thân màn: nghe thẳng trên khối đó. */
  var vf = document.querySelector('.vf'); if (vf) vf.onclick = function (e) { if (e.target.closest('[data-bdmoi]')) bdTaoBai(''); };
  var cd = document.getElementById('vgbAct'); if (cd) cd.onclick = function () { bdSheetCaiDat(); };
  if (BD.xem === 'bt' && dl.kho) dsCongCuNoi(b, bdKhoCc(dl), function (k, v) { KS[k] = v || ''; KS.hien = 60; scrBaiDang(BD.dl); });
  b.onclick = async function (e) {
    var t;
    if ((t = e.target.closest('[data-bddunglai]'))) {
      var mdl = t.getAttribute('data-bddunglai'), xdl = (BD.dl.kho || []).filter(function (x) { return x.name === mdl; })[0] || {};
      return bdMotLan(function () { return bdDungLai(mdl, xdl.han); });
    }
    if ((t = e.target.closest('[data-bdkho]'))) { BD.kho = t.getAttribute('data-bdkho') === '1' ? 1 : 0; BD.tim = ''; BD.theLoc = ''; return scrBaiDang(); }
    if (e.target.closest('[data-kshon]')) { KS.hien += 60; b.querySelector('#bdDsO').innerHTML = bdDsLoc(BD.dl); return; }
    if ((t = e.target.closest('[data-bdxem]'))) { BD.xem = t.getAttribute('data-bdxem'); BD.kho = 0; BD.tim = ''; return scrBaiDang(); }
    if ((t = e.target.closest('[data-bdviec]'))) { BD.xem = 'ds'; BD.tt = t.getAttribute('data-bdviec'); return scrBaiDang(); }
    if ((t = e.target.closest('[data-bdngay]'))) { BD.ngay = t.getAttribute('data-bdngay'); if (BD.xem === 'thang') { BD.xem = 'tuan'; BD.moc = BD.ngay; return scrBaiDang(); } return scrBaiDang(BD.dl); }
    if ((t = e.target.closest('[data-bdlockenh]'))) {
      var k = t.getAttribute('data-bdlockenh');
      if (!k) BD.loc = [];
      else if (!BD.loc.length) BD.loc = [k];
      else BD.loc = BD.loc.indexOf(k) >= 0 ? BD.loc.filter(function (x) { return x !== k; }) : BD.loc.concat([k]);
      return scrBaiDang();
    }
    if ((t = e.target.closest('[data-bdlui]'))) {
      try { BD.moc = await api(BD_P + 'doi_moc', { moc: BD.moc, xem: BD.xem, buoc: +t.getAttribute('data-bdlui') }); BD.ngay = ''; } catch (er) { return bdLoi(er); }
      return scrBaiDang();
    }
    if ((t = e.target.closest('[data-bdbai]'))) { var ma = t.getAttribute('data-bdbai'); return go(function () { return scrBaiDangSoan(ma); }); }
    if ((t = e.target.closest('[data-bdtrong]'))) return bdTaoBai(t.getAttribute('data-bdtrong'));
    if (e.target.closest('[data-bdnhap]')) return bdNhap();
    if ((t = e.target.closest('[data-bdcd]'))) { BD.cd = t.getAttribute('data-bdcd'); BD.kho = 0; BD.theLoc = ''; BD.tim = ''; return scrBaiDang(); }
    if ((t = e.target.closest('[data-bdlocthe]'))) { var th = t.getAttribute('data-bdlocthe'); BD.theLoc = BD.theLoc === th ? '' : th; return scrBaiDang(); }
    if ((t = e.target.closest('[data-bdsao]'))) return bdSaoThe(t);
    if (e.target.closest('[data-bdcdmoi]')) return bdSheetChuDe(null, function () { scrBaiDang(); });
    if ((t = e.target.closest('[data-bdcdsua]'))) return bdSheetChuDe(t.getAttribute('data-bdcdsua'), function () { scrBaiDang(); });
  };
  b.oninput = function (e) {
    if (e.target.id !== 'bdTim') return;
    BD.tim = e.target.value;
    var o = b.querySelector('#bdDsO');
    if (o) o.innerHTML = bdDsLoc(BD.dl);
  };
}

/* Mã chủ đề đang mở ở Kho bản thảo (không tính Gắn sao, Tất cả, Chưa có chủ đề). */
function bdCdThat() {
  var cdl = (BD.dl && BD.dl.chu_de) || { ds: [] };
  return (cdl.ds || []).some(function (x) { return x.ma === BD.cd; }) ? BD.cd : '';
}
/* Gắn, bỏ sao ngay trên thẻ bản thảo: đổi tại chỗ, không vẽ lại cả danh sách. */
async function bdSaoThe(t) {
  var ma = t.getAttribute('data-bdsao'), moi = t.getAttribute('aria-pressed') === 'true' ? 0 : 1, dl;
  try { dl = await api(BD_P + 'gan_sao', { ma: ma, sao: moi }); } catch (e) { return bdLoi(e); }
  (BD.dl && BD.dl.bt || []).forEach(function (b) { if (b.name === ma) b.sao = dl.sao; });
  if (BD.dl && BD.dl.chu_de) BD.dl.chu_de.so_sao = Math.max(0, (BD.dl.chu_de.so_sao || 0) + (dl.sao ? 1 : -1));
  if (BD.cd === '*' && !dl.sao) return scrBaiDang();
  t.setAttribute('aria-pressed', dl.sao ? 'true' : 'false'); t.setAttribute('aria-label', dl.sao ? 'Bỏ sao' : 'Gắn sao');
  t.textContent = dl.sao ? '★' : '☆'; t.style.color = dl.sao ? '#f79009' : '#c0c5cf';
  toast(dl.sao ? 'Đã gắn sao' : 'Đã bỏ sao');
}
var BD_BT = ['🗂️', '🎉', '📱', '🥐', '🎂', '🍰', '🧋', '☕', '🏛️', '🍂', '🌸', '🍓', '📚', '🎓', '🤝', '🧺', '🎁', '📣', '⭐', '💡'];
/* Tạo hay sửa một chủ đề: tên, biểu tượng, chân bài mẫu (mỗi dòng một câu). */
async function bdSheetChuDe(ma, xong) {
  var cdl;
  try { cdl = await api(BD_P + 'chu_de_ds', {}); } catch (e) { return bdLoi(e); }
  var cd = (cdl.ds || []).filter(function (x) { return x.ma === ma; })[0] || { ten: '', bt: '🗂️', cta: [] };
  var chon = cd.bt || '🗂️', hieu = cd.hieu || 'vagabond';
  var veHieu = function () {
    return BD_HIEU.map(function (x) {
      var on = x.k === hieu;
      return '<button type="button" data-bdcdhieu="' + x.k + '" aria-pressed="' + on + '" style="display:block;width:100%;text-align:left;min-height:52px;border-radius:12px;padding:8px 12px;font:inherit;cursor:pointer;margin:0 0 6px;border:' +
        (on ? '2px solid #05323C' : '1px solid #e4e7ec') + ';background:' + (on ? '#E4F9FD' : '#fff') + '"><b style="font-size:15px">' + x.ten + (on ? ' ✓' : '') + '</b>' +
        '<span style="display:block;font-size:13px;color:#667085;line-height:1.4">' + x.giai + '</span></button>';
    }).join('');
  };
  /* v672: thêm mục Thương hiệu làm sheet dài hơn màn; bọc trong vùng cuộn (.shl). */
  var ov = crmMoSheet('<div class="shl" style="flex:1 1 auto;min-height:0;margin:0 -16px;padding:0 16px">' +
    '<div style="font-size:17px;font-weight:800;margin:0 2px 10px">' + (ma ? 'Sửa chủ đề' : 'Chủ đề mới') + '</div>' +
    '<div style="font-size:14px;font-weight:700;margin:0 2px 6px">Tên chủ đề</div>' +
    '<input class="tin" id="bdCdTen" value="' + h(cd.ten) + '" placeholder="Ví dụ: Giới thiệu bánh ổ" style="font-size:16px;text-align:left;padding:0 12px">' +
    '<div style="font-size:14px;font-weight:700;margin:12px 2px 6px">Biểu tượng</div>' +
    '<div id="bdCdBt" style="display:flex;flex-wrap:wrap;gap:4px">' + BD_BT.map(function (x) {
      return '<button data-bdcdbt="' + x + '" aria-pressed="' + (x === chon) + '" style="width:44px;height:44px;border-radius:10px;font-size:22px;cursor:pointer;border:' + (x === chon ? '2px solid #05323C' : '1px solid #e4e7ec') + ';background:' + (x === chon ? '#E4F9FD' : '#fff') + '">' + x + '</button>';
    }).join('') + '</div>' +
    '<div style="font-size:14px;font-weight:700;margin:12px 2px 2px">Thương hiệu</div>' +
    '<div style="font-size:13px;color:#667085;margin:0 2px 6px;line-height:1.45">Bài trong chủ đề này đăng lên kênh của thương hiệu nào, và AI viết theo giọng của thương hiệu đó.</div>' +
    '<div id="bdCdHieu">' + veHieu() + '</div>' +
    '<div style="font-size:14px;font-weight:700;margin:12px 2px 2px">Chân bài (CTA) mẫu</div>' +
    '<div style="font-size:13px;color:#667085;margin:0 2px 6px;line-height:1.45">Mỗi dòng một câu. Khi soạn bài thuộc chủ đề này, các câu hiện sẵn để tích thêm vào cuối chữ từng kênh, trừ Threads.</div>' +
    '<textarea class="nt" id="bdCdCta" rows="5" style="font-size:15px">' + h((cd.cta || []).join('\n')) + '</textarea>' +
    '<button class="btn" data-bdcdluu="1" style="margin:12px 0 0">' + (ma ? 'Lưu chủ đề' : 'Tạo chủ đề') + '</button></div>');
  ov.onclick = async function (e) {
    var t;
    if (e.target === ov) return ov.remove();
    if ((t = e.target.closest('[data-bdcdbt]'))) {
      chon = t.getAttribute('data-bdcdbt');
      ov.querySelectorAll('[data-bdcdbt]').forEach(function (b) { var on = b === t; b.setAttribute('aria-pressed', on); b.style.border = on ? '2px solid #05323C' : '1px solid #e4e7ec'; b.style.background = on ? '#E4F9FD' : '#fff'; });
      return;
    }
    if ((t = e.target.closest('[data-bdcdhieu]'))) {
      hieu = t.getAttribute('data-bdcdhieu');
      ov.querySelector('#bdCdHieu').innerHTML = veHieu();
      return;
    }
    if (!e.target.closest('[data-bdcdluu]')) return;
    var ten = ov.querySelector('#bdCdTen').value.trim();
    if (!ten) return toast('Ghi tên chủ đề.');
    var kq;
    try { kq = await api(BD_P + 'chu_de_luu', { ma: ma || '', ten: ten, bieu_tuong: chon, thuong_hieu: hieu, cta: JSON.stringify(ov.querySelector('#bdCdCta').value.split('\n')) }); }
    catch (er) { return bdLoi(er); }
    ov.remove();
    toast(ma ? 'Đã lưu chủ đề' : 'Đã tạo chủ đề ' + ten);
    if (!ma && BD.xem === 'bt') BD.cd = kq.ma;
    if (xong) xong(kq);
  };
}

async function bdTaoBai(hen) {
  busy(true);
  var dl;
  var ts = { hen_luc: hen || '' }, cd = BD.xem === 'bt' ? bdCdThat() : '';
  if (cd) ts.chu_de = cd;
  try { dl = await api(BD_P + 'tao', ts); } catch (e) { busy(false); return bdLoi(e); }
  busy(false);
  go(function () { return scrBaiDangSoan(dl.bai.name, dl); });
}

/* Kết nối kênh (hệ thống tự đăng kênh nào) và giờ vàng. Không bao giờ hiện token. */
async function bdSheetCaiDat(kiemLai) {
  var dl;
  try { dl = await api(BD_P + 'cai_dat', kiemLai ? { kiem_lai: 1 } : {}); } catch (e) { return bdLoi(e); }
  var khoi = function (ten, kn, ds) {
    return '<div style="font-size:14px;font-weight:800;color:#344054;margin:4px 2px 6px">' + ten + '</div>' +
      '<div class="card" style="padding:2px 14px;margin:0 0 10px">' + ds.map(function (x, i) {
      var v = kn[x.k] || {}, mau = v.ok ? '#067647' : v.loi ? '#b42318' : '#667085';
      return '<div style="display:flex;gap:10px;align-items:center;padding:10px 0;' + (i ? 'border-top:1px solid #f2f4f7' : '') + '">' + bdAvatar(x.k, 32) +
        '<div style="flex:1;min-width:0"><div style="font-size:15px;font-weight:700">' + x.ten + '</div><div style="font-size:13.5px;color:' + mau + ';line-height:1.4">' + h(v.chu || 'Đăng tay') + '</div></div>' +
        '<span style="flex:0 0 auto;font-size:13px;font-weight:800;border-radius:999px;padding:4px 10px;background:' + (v.ok ? '#ecfdf3' : v.loi ? '#fef3f2' : '#f2f4f7') + ';color:' + mau + '">' + (v.ok ? 'Tự đăng' : v.loi ? 'Lỗi' : 'Đăng tay') + '</span></div>';
    }).join('') + '</div>';
  };
  /* v672: hai khối kênh làm sheet cao hơn màn; bọc trong vùng cuộn (.shl), kẻo .shb
     (flex cột, overflow ẩn) bóp dẹt các thẻ và ô giờ vàng. */
  var ov = crmMoSheet('<div class="shl" style="flex:1 1 auto;min-height:0;margin:0 -16px;padding:0 16px">' +
    '<div style="font-size:17px;font-weight:800;margin:0 2px 6px">Kết nối kênh</div>' +
    khoi('The Vagabond', dl.ket_noi || {}, BD_KENH) +
    khoi('Sonneto (bài thuộc chủ đề Sonneto)', dl.ket_noi_so || {}, bdKenhBai({ kenh_hieu: dl.kenh_so || ['fb', 'ig', 'th'] })) +
    '<div style="font-size:13.5px;color:#667085;line-height:1.5;margin:0 2px 8px">' + (dl.quan_tri ? 'Token dán ở Cài đặt lõi và API, mục Đăng bài mạng xã hội (Meta) và mục Đăng bài kênh Sonneto (Meta). Hệ thống không bao giờ hiện lại token.' : 'Nối kênh do quản trị hệ thống làm.') + '</div>' +
    '<div style="display:flex;gap:8px;margin-bottom:16px"><button class="btn gh" data-bdkiemkn="1" style="margin:0;flex:1;min-height:44px;font-size:14px">Kiểm lại kết nối</button>' +
    (dl.quan_tri ? '<button class="btn gh" data-bdcdloi="1" style="margin:0;flex:1;min-height:44px;font-size:14px">Mở Cài đặt lõi</button>' : '') + '</div>' +
    (dl.quan_tri ? '<button class="btn gh" data-bdggnoi="1" style="margin:0 0 6px;min-height:44px;font-size:14px">' + ((dl.ket_noi || {}).gg && dl.ket_noi.gg.ok ? 'Kết nối Google lại' : 'Kết nối Google') + '</button>' +
      '<div style="font-size:13px;color:#667085;line-height:1.5;margin:0 2px 16px">Mở trang Google để đăng nhập tài khoản quản lý hồ sơ tiệm và bấm Cho phép. Cần dán Mã và Khoá ứng dụng Google ở Cài đặt lõi trước.</div>' : '') +
    '<div style="font-size:17px;font-weight:800;margin:0 2px 6px">Giờ vàng đăng bài</div>' +
    '<div style="font-size:13.5px;color:#667085;line-height:1.5;margin:0 2px 10px">Lịch tuần hiện sẵn khung trống ở các giờ này để soạn bài nhanh. Ghi giờ cách nhau bằng dấu phẩy, ví dụ 07:30, 11:30, 19:30.</div>' +
    '<input class="tin" id="bdGioVang" value="' + h((dl.gio_vang || []).join(', ')) + '" style="font-size:17px;text-align:left;padding:0 12px"' + (dl.sua ? '' : ' disabled') + '>' +
    (dl.sua ? '<button class="btn" data-bdluugv="1" style="margin:12px 0 0">Lưu giờ vàng</button>' : '<div style="font-size:13.5px;color:#667085;margin-top:8px">Chỉ Marketing sửa được giờ vàng.</div>') + '</div>');
  var nut = ov.querySelector('[data-bdluugv]');
  if (nut) nut.onclick = async function () {
    try { await api(BD_P + 'cai_dat', { gio_vang_moi: document.getElementById('bdGioVang').value }); }
    catch (e) { return bdLoi(e); }
    ov.remove(); toast('Đã lưu giờ vàng'); scrBaiDang();
  };
  var kl = ov.querySelector('[data-bdkiemkn]');
  if (kl) kl.onclick = function () { ov.remove(); bdSheetCaiDat(1); };
  var cd = ov.querySelector('[data-bdcdloi]');
  if (cd) cd.onclick = function () { ov.remove(); go(scrCaiDatLoi); };
  var gg = ov.querySelector('[data-bdggnoi]');
  if (gg) gg.onclick = async function () {
    var r; try { r = await api('vagabond.mxh.gg_bat_dau', {}); } catch (e) { return bdLoi(e); }
    if (r && r.url) location.href = r.url;
  };
}
/* v672: Google trả về màn Bài đăng kèm ?gg=<kết quả nối>; báo một lần rồi gỡ khỏi địa chỉ. */
function bdBaoKetNoiGg() {
  var kq = '';
  try { kq = new URLSearchParams(location.search).get('gg') || ''; } catch (e) { return; }
  if (!kq) return;
  try { history.replaceState(null, '', location.pathname + location.hash); } catch (e) { /* trình duyệt cũ */ }
  toast(kq);
}

/* ------------------------------------------------------------ soạn bài */

function bdKhung(tyLe) { var p = String(tyLe).split(':'); return (+p[1] / +p[0] * 100).toFixed(2) + '%'; }

/* THUẦN: lưới ảnh Facebook DỰ KIẾN theo số ảnh và khung ảnh đầu. Meta không công bố
   cách xếp; Facebook quyết định cuối cùng, màn ghi rõ như vậy. Trả các ô
   {x, y, w, h} theo phần trăm, và chiều cao khung theo phần trăm chiều rộng. */
function bdLuoiFb(n, khungDau) {
  /* v668: máy chủ đã đặt khung từng ô theo bảng cỡ ảnh Facebook (bo_cuc_fb):
     1 ảnh theo khung ảnh; 2 ảnh 2:1 chồng dọc, 1:2 hoặc vuông cạnh nhau;
     3 ảnh ảnh chính 2:1 trên, 1:2 trái, vuông lớn trái, hai ô vuông; 4 ảnh lưới
     vuông; 5 ảnh trở lên hai ô vuông lớn trên, ba ô vuông dưới. */
  var p = String(khungDau || '1:1').split(':'), ty = (+p[0] / +p[1]) || 1;
  var ngang = ty > 1.05, doc = ty < 0.95;
  if (n <= 1) return { cao: +(100 / ty).toFixed(2), o: [{ x: 0, y: 0, w: 100, h: 100 }] };
  if (n === 2) return ngang ? { cao: 100, o: [{ x: 0, y: 0, w: 100, h: 50 }, { x: 0, y: 50, w: 100, h: 50 }] }
    : { cao: doc ? 100 : 50, o: [{ x: 0, y: 0, w: 50, h: 100 }, { x: 50, y: 0, w: 50, h: 100 }] };
  if (n === 3) return ngang ? { cao: 100, o: [{ x: 0, y: 0, w: 100, h: 50 }, { x: 0, y: 50, w: 50, h: 50 }, { x: 50, y: 50, w: 50, h: 50 }] }
    : doc ? { cao: 100, o: [{ x: 0, y: 0, w: 50, h: 100 }, { x: 50, y: 0, w: 50, h: 50 }, { x: 50, y: 50, w: 50, h: 50 }] }
    : { cao: 66.67, o: [{ x: 0, y: 0, w: 66.67, h: 100 }, { x: 66.67, y: 0, w: 33.33, h: 50 }, { x: 66.67, y: 50, w: 33.33, h: 50 }] };
  if (n === 4) return { cao: 100, o: [{ x: 0, y: 0, w: 50, h: 50 }, { x: 50, y: 0, w: 50, h: 50 }, { x: 0, y: 50, w: 50, h: 50 }, { x: 50, y: 50, w: 50, h: 50 }] };
  return { cao: 83.33, o: [{ x: 0, y: 0, w: 50, h: 60 }, { x: 50, y: 0, w: 50, h: 60 }, { x: 0, y: 60, w: 33.33, h: 40 }, { x: 33.33, y: 60, w: 33.34, h: 40 }, { x: 66.67, y: 60, w: 33.33, h: 40 }] };
}

function bdAnhFb(anh) {
  if (!anh.length) return '<div style="padding-top:56%;background:#f2f4f7"></div>';
  var l = bdLuoiFb(anh.length, anh[0].khung);
  return '<div style="position:relative;width:100%;padding-top:' + l.cao + '%;background:#fff">' + l.o.map(function (o, i) {
    var a = anh[i]; if (!a) return '';
    var them = (i === l.o.length - 1 && anh.length > l.o.length) ? '<span style="position:absolute;inset:0;background:rgba(0,0,0,.45);color:#fff;font-size:26px;font-weight:800;display:flex;align-items:center;justify-content:center">+' + (anh.length - l.o.length) + '</span>' : '';
    return '<span style="position:absolute;left:' + o.x + '%;top:' + o.y + '%;width:' + o.w + '%;height:' + o.h + '%;box-sizing:border-box;border:1px solid #fff;background:#f2f4f7 center/cover no-repeat url(' + h(a.url) + ')">' + them + bdNhanMo(a, 'left:4px;bottom:4px') + '</span>';
  }).join('') + '</div>' + '<div style="font-size:13px;color:#667085;padding:4px 12px 0">Lưới dự kiến; Facebook tự xếp theo ảnh đầu.</div>';
}
function bdAnhBang(anh, khung, story) {
  if (!anh.length) return '<div style="padding-top:' + bdKhung(khung) + ';background:#f2f4f7"></div>';
  var a = anh[0];
  return '<div style="position:relative;width:100%;padding-top:' + bdKhung(khung) + ';background:#f2f4f7 center/cover no-repeat url(' + h(a.url) + ')">' +
    (anh.length > 1 && !story ? '<span style="position:absolute;right:8px;top:8px;background:rgba(16,24,40,.72);color:#fff;font-size:13px;font-weight:700;border-radius:999px;padding:3px 9px">1/' + anh.length + '</span>' +
      '<span style="position:absolute;left:0;right:0;bottom:8px;display:flex;justify-content:center;gap:4px">' + anh.slice(0, 10).map(function (x, i) {
        return '<span style="width:6px;height:6px;border-radius:50%;background:' + (i ? 'rgba(255,255,255,.6)' : '#fff') + '"></span>';
      }).join('') + '</span>' : '') +
    (a.cat ? '<span style="position:absolute;left:8px;top:8px;background:#fffaeb;color:#93370d;font-size:13px;font-weight:700;border-radius:999px;padding:3px 9px">Ảnh cắt tự động ' + h(khung) + '</span>' : '') +
    bdNhanMo(a, 'left:8px;bottom:22px') + '</div>';
}
/* v755: ảnh quá hẹp cho kênh (máy chủ tính sau khi cắt, a.mo 1 hơi nhỏ, 2 sẽ mờ). */
function bdNhanMo(a, viTri) {
  if (!a || !a.mo) return '';
  var nang = a.mo === 2;
  return '<span title="Ảnh rộng ' + (a.rong_ra || 0) + ' px, kênh hiện rộng ' + (a.nguong || 0) + ' px" style="position:absolute;' + viTri + ';background:' + (nang ? '#fef3f2' : '#fffaeb') + ';color:' + (nang ? '#b42318' : '#93370d') +
    ';font-size:13px;font-weight:700;border-radius:999px;padding:3px 9px;white-space:nowrap">' + (nang ? 'Ảnh nhỏ, sẽ mờ' : 'Ảnh hơi nhỏ') + '</span>';
}

/* Xem trước một kênh, dựng giống bài thật trên kênh đó. Chữ sửa thẳng tại chỗ. */
function bdTheXem(bai, k, on) {
  var kn = bdKenh(k), ban = (bai.ban || {})[k] || {}, anh = (bai.cho_kenh || {})[k] || [], story = bai.kieu === 'Story';
  var dai = String(ban.chu || '').length, dem = bdDemChu(kn, dai), khoa = !bai.sua, so = bai.hieu === 'sonneto';
  var dau = '<div style="display:flex;align-items:center;gap:8px;padding:10px 12px">' +
    (so ? '<span aria-hidden="true" style="flex:0 0 34px;width:34px;height:34px;border-radius:50%;background:#3b2a20;color:#f5e6d3;font-size:16px;font-weight:800;display:flex;align-items:center;justify-content:center">S</span>'
      : '<img src="' + BD_LOGO_TIEM + '" alt="The Vagabond Pâtisserie" width="34" height="34" style="flex:0 0 34px;width:34px;height:34px;border-radius:50%;object-fit:cover;border:1px solid #eaecf0">') +
    '<div style="flex:1;min-width:0;line-height:1.25"><div style="font-size:14px;font-weight:700">' + (so ? 'Sonneto' : k === 'ig' || k === 'th' ? 'thevagabondpatisserie' : 'The Vagabond Pâtisserie') + '</div>' +
    '<div style="font-size:13px;color:#667085">' + h(story ? 'Story · 24 giờ' : (bdLucChu(bai.hen_luc) || 'Ngay khi duyệt')) + '</div></div>' + bdAvatar(k, 26) + '</div>';
  if (story) {
    return '<div data-bdthe="' + k + '"' + (on ? ' class="on"' : '') + ' style="flex:0 0 62%;scroll-snap-align:center;background:#fff;border-radius:16px;overflow:hidden;box-shadow:0 1px 4px rgba(20,25,40,.12);border:1px solid #eef0f5">' +
      dau + bdAnhBang(anh, '9:16', 1) + '<div style="font-size:13px;color:#667085;padding:8px 12px">' + (bai.dang_tay ? 'Đăng tay: gắn sticker trong app rồi bấm Đã đăng.' : 'Không có sticker khi tự đăng. Cần sticker thì bật Đăng tay để gắn sticker.') + '</div></div>';
  }
  var dong = String(ban.chu || '').split('\n').reduce(function (a, d) { return a + Math.max(1, Math.ceil(d.length / 37)); }, 0);
  var chu = '<textarea data-bdchu="' + k + '"' + (khoa ? ' readonly' : '') + ' rows="' + Math.min(12, Math.max(3, dong + 1)) + '" placeholder="Chữ đăng ' + kn.ten + '" ' +
    'style="display:block;width:100%;box-sizing:border-box;border:0;padding:8px 12px;font:inherit;font-size:14.5px;line-height:1.5;resize:none;background:transparent">' + h(ban.chu || '') + '</textarea>';
  var nutK = function (kieu, nhan, kieuChu) {
    return '<button data-bdkieuchu="' + kieu + '" data-k="' + k + '" style="min-height:44px;border:1px solid #e4e7ec;border-radius:10px;background:#fff;font:inherit;font-size:14px;padding:0 12px;cursor:pointer;' + kieuChu + '">' + nhan + '</button>';
  };
  /* Thanh kiểu chữ: bôi đen rồi chạm. Không hiện khi bài đã khoá. */
  var thanhKieu = khoa ? '' : '<div style="display:flex;gap:6px;flex-wrap:wrap;padding:6px 10px 0">' +
    nutK('d', 'Đậm', 'font-weight:800') + nutK('n', 'Nghiêng', 'font-style:italic') + nutK('dn', 'Đậm nghiêng', 'font-weight:800;font-style:italic') + nutK('bo', 'Bỏ kiểu', 'color:#667085') +
    '<button data-bdbieutuong="' + k + '" style="min-height:44px;border:1px solid #e4e7ec;border-radius:10px;background:#fff;font:inherit;font-size:14px;padding:0 12px;cursor:pointer">✨ Biểu tượng</button></div>';
  chu = thanhKieu + chu;
  var anhHtml = k === 'fb' ? bdAnhFb(anh) : bdAnhBang(anh, k === 'zl' ? '16:9' : k === 'gg' ? '4:3' : '4:5');
  var tieuDeZl = k === 'zl' ? '<input data-bdtieude="zl"' + (khoa ? ' readonly' : '') + ' value="' + h(ban.tieu_de || '') + '" placeholder="Tiêu đề bài viết Zalo OA" style="display:block;width:100%;box-sizing:border-box;border:0;padding:10px 12px 0;font:inherit;font-size:16px;font-weight:800;min-height:44px">' : '';
  /* Facebook: chữ trên ảnh; Instagram: ảnh trước chữ; Threads: chữ trước ảnh; Zalo OA: ảnh bìa, tiêu đề, chữ;
     Google Posts: ảnh, chữ, nút Đặt hàng. */
  var nutGg = k === 'gg' && ban.loai !== 'uu_dai' ? '<div style="margin:2px 12px 8px;min-height:44px;border:1px solid #dadce0;border-radius:999px;display:flex;align-items:center;justify-content:center;font-size:14px;font-weight:700;color:#1a73e8">Đặt hàng</div>' : '';
  var than = k === 'gg' ? anhHtml + bdKhoiGg(ban, khoa) + chu + nutGg : k === 'ig' ? anhHtml + chu : k === 'zl' ? anhHtml + tieuDeZl + chu : chu + anhHtml;
  return '<div data-bdthe="' + k + '"' + (on ? ' class="on"' : '') + ' style="flex:0 0 86%;scroll-snap-align:center;background:#fff;border-radius:16px;overflow:hidden;box-shadow:0 1px 4px rgba(20,25,40,.12);border:1px solid #eef0f5">' +
    dau + than +
    '<div style="display:flex;align-items:center;gap:6px;padding:6px 8px 8px 12px;border-top:1px solid #f2f4f7">' +
    '<span data-bddem="' + k + '" style="flex:1;font-size:13px;font-weight:700;color:' + dem.mau + '">' + dem.chu + '</span>' +
    (khoa ? '' : '<button data-bdsuaai="' + k + '" style="min-height:44px;border:0;background:none;font:inherit;font-size:14px;font-weight:700;color:#0B7C93;padding:0 8px">✨ Sửa bằng AI</button>') +
    '<button data-bdchep="' + k + '" style="min-height:44px;border:0;background:none;font:inherit;font-size:14px;font-weight:700;color:#0B7C93;padding:0 8px">📋 Chép</button></div></div>';
}

/* Bảng kiểm trước khi duyệt. Đỏ khoá nút Duyệt; vàng phải xác nhận đã đọc; xanh đạt. */
function bdBangKiem(kiem) {
  if (!kiem || !kiem.length) return '';
  var MAU = { ok: ['#12b76a', '✓'], nhac: ['#f79009', '!'], chan: ['#d92d20', '✕'] };
  return '<div class="card" data-bdkiem="1" style="padding:6px 14px"><div style="font-size:13px;font-weight:800;color:#667085;margin:8px 0 2px">KIỂM TRƯỚC KHI DUYỆT</div>' +
    kiem.map(function (x) {
      var m = MAU[x.muc] || MAU.ok;
      return '<div style="display:flex;gap:10px;align-items:flex-start;padding:9px 0;border-top:1px solid #f2f4f7">' +
        '<span style="flex:0 0 22px;height:22px;border-radius:50%;background:' + m[0] + ';color:#fff;font-size:13px;font-weight:800;display:flex;align-items:center;justify-content:center">' + m[1] + '</span>' +
        '<div style="flex:1;font-size:14px;line-height:1.4">' + h(x.chu) + (x.goi_y ? '<div style="font-size:13px;color:#667085">' + h(x.goi_y) + '</div>' : '') + '</div>' +
        (x.nut ? '<button data-bdsua="' + h(x.nut[0]) + '" style="flex:0 0 auto;min-height:44px;border:0;background:none;font:inherit;font-size:14px;font-weight:700;color:#0B7C93">' + h(x.nut[1]) + '</button>' : '') + '</div>';
    }).join('') + '</div>';
}

/* Sau khi duyệt: kênh đã nối hệ thống tự đăng; kênh còn đăng tay thì MỘT nút gom chép chữ,
   lưu ảnh đúng khung, mở app. Tự đăng lỗi: hiện lý do, nút Thử lại. */
function bdViecDangTay(bai) {
  var ds = bai.kenh || [];
  if (!ds.length) return '';
  var dem = function (tt) { return ds.filter(function (x) { return x.tt === tt; }).length; };
  var con = dem('Chờ đăng tay'), dang = dem('Đang đăng'), hen = dem('Đã hẹn giờ');
  var henTu = ds.some(function (x) { return x.tt === 'Đã hẹn giờ' && x.tu; });
  var dau = con ? 'CÒN ' + con + ' KÊNH PHẢI ĐĂNG TAY' : dang ? 'HỆ THỐNG ĐANG ĐĂNG' :
    hen ? (bai.hen_luc ? 'ĐÃ HẸN ' + h(bdLucChu(bai.hen_luc)).toUpperCase() : henTu ? 'HỆ THỐNG SẮP ĐĂNG' : 'ĐÃ HẸN') : 'ĐÃ LÊN ĐỦ KÊNH';
  return '<div class="card" style="padding:6px 14px"><div style="font-size:13px;font-weight:800;color:#667085;margin:8px 0 2px">' + dau + '</div>' +
    (bai.dang_tay && bai.link_gan && (con || hen) ? '<div style="display:flex;gap:8px;align-items:center;border-top:1px solid #f2f4f7;padding:6px 0"><span style="flex:1;min-width:0;font-size:13.5px;line-height:1.4;overflow-wrap:anywhere"><b>Link gắn vào sticker</b><br>' + h(bai.link_gan) + '</span>' +
      '<button class="btn gh" data-kschep="1" style="margin:0;width:auto;flex:none;min-height:44px;padding:0 12px;font-size:14px">📋 Chép link</button></div>' : '') +
    ds.map(function (x) {
      var kn = bdKenh(x.k);
      var phu = x.tt === 'Đã đăng' ? 'Đã đăng ' + (x.luc || '') + (x.tu ? ' · hệ thống tự đăng' : '') :
        x.tt === 'Đang đăng' ? 'Hệ thống đang đăng lên ' + kn.ten :
        x.tt === 'Đã hẹn giờ' ? (x.tu ? 'Hệ thống tự đăng ' + (bai.hen_luc ? 'lúc ' + bdLucChu(bai.hen_luc) : 'ngay') : 'Đến giờ hẹn hệ thống nhắn nhóm Marketing') :
        x.loi ? 'Hệ thống chưa tự đăng được' : 'Đăng tay trong app';
      return '<div style="border-top:1px solid #f2f4f7"><div style="display:flex;gap:10px;align-items:center;padding:8px 0;min-height:52px">' + bdAvatar(x.k, 32, x.tt) +
        '<div style="flex:1;min-width:0"><div style="font-size:15px;font-weight:700">' + kn.ten + '</div><div style="font-size:13px;color:#667085">' + h(phu) + '</div>' +
        /* v1250: số của đúng bài này trên đúng kênh, hệ thống đọc mỗi sáng. */
        (x.so ? '<div style="font-size:13px;font-weight:600;color:var(--ui-ink,#101828)">' + h(x.so) + '</div>' : '') + '</div>' +
        (x.link ? '<a href="' + h(x.link) + '" target="_blank" rel="noopener" style="min-height:44px;display:flex;align-items:center;flex:none;font-size:14px;font-weight:700;color:#0B7C93;text-decoration:none">Xem bài ›</a>' :
          x.tt === 'Đã đăng' ? '<button class="btn gh" data-bdthemlink="' + x.k + '" style="margin:0;width:auto;flex:none;min-height:44px;padding:0 12px;font-size:14px">Thêm link</button>' : '') + '</div>' +
        (x.do_loi && !x.loi ? '<div style="margin:0 0 8px 42px;font-size:13px;line-height:1.45;color:#93370d">' + h(x.do_loi) + '</div>' : '') +
        (x.loi && x.tt === 'Chờ đăng tay' ? '<div style="margin:0 0 8px 42px;background:#fef3f2;color:#b42318;border-radius:10px;padding:8px 10px;font-size:13.5px;line-height:1.45">' + h(x.loi) + '</div>' : '') +
        /* v672: Threads nhiều phần, phần đầu đã lên mà phần sau chưa: kênh vẫn Đã đăng, ghi chú vàng. */
        (x.loi && x.tt === 'Đã đăng' ? '<div style="margin:0 0 8px 42px;background:#fffaeb;color:#93370d;border-radius:10px;padding:8px 10px;font-size:13.5px;line-height:1.45">' + h(x.loi) + '</div>' : '') +
        (x.tt === 'Chờ đăng tay' && x.dang_duoc ? '<div style="padding:0 0 8px 42px"><button class="btn" data-bdthulai="' + x.k + '" style="margin:0;width:100%;min-height:44px;font-size:14px">' +
          (x.loi ? '🔁 Thử lại: hệ thống đăng lên ' : '⚡ Để hệ thống đăng lên ') + kn.ten + '</button></div>' : '') +
        (x.tt === 'Chờ đăng tay' ? '<div style="display:flex;gap:8px;padding:0 0 10px 42px">' +
          '<button class="btn gh" data-bdmotay="' + x.k + '" style="margin:0;flex:1.6;min-height:44px;padding:0 10px;font-size:14px">📋 Chép và mở app</button>' +
          '<button class="btn' + (x.dang_duoc ? ' gh' : '') + '" data-bddadang="' + x.k + '" style="margin:0;flex:1;min-height:44px;padding:0 10px;font-size:14px">Đã đăng</button></div>' : '') + '</div>';
    }).join('') + '</div>';
}

function bdKhayAnh(bai) {
  var anh = bai.anh || [], story = bai.kieu === 'Story';
  if (!anh.length) {
    return '<button data-bdtaianh="1"' + (bai.sua ? '' : ' disabled') + ' style="display:flex;flex-direction:column;align-items:center;justify-content:center;gap:6px;width:100%;min-height:150px;border:2px dashed #7FE5F6;border-radius:16px;background:#fbfeff;font:inherit;color:#0B7C93;cursor:pointer">' +
      '<span style="font-size:32px">📷</span><b style="font-size:17px">Tải ảnh designer lên</b>' +
      '<span style="font-size:13.5px;color:#667085;padding:0 16px;line-height:1.45">Chọn được nhiều ảnh một lần. Ảnh đăng nguyên bản, hệ thống không sửa ảnh.' +
      (story ? ' Story nên dùng ảnh 9:16.' : '') + '</span></button>';
  }
  return '<div style="display:flex;gap:8px;overflow-x:auto;padding:2px 0 6px">' + anh.map(function (a, i) {
    return '<button data-bdanh="' + h(a.ten) + '" aria-label="Ảnh ' + (i + 1) + '" style="position:relative;flex:0 0 92px;height:92px;border-radius:12px;border:' + (i ? '1px solid #e4e7ec' : '2px solid #05323C') +
      ';padding:0;background:#f2f4f7 center/cover no-repeat url(' + h(a.url) + ');cursor:pointer">' +
      '<span style="position:absolute;left:4px;top:4px;background:rgba(16,24,40,.72);color:#fff;font-size:13px;font-weight:800;border-radius:999px;min-width:20px;padding:1px 6px">' + (i + 1) + '</span>' +
      '<span style="position:absolute;left:4px;bottom:4px;background:#fff;color:#101828;font-size:13px;font-weight:700;border-radius:6px;padding:1px 5px">' + h(a.khung || 'khác') + '</span></button>';
  }).join('') + (bai.sua ? '<button data-bdtaianh="1" style="flex:0 0 92px;height:92px;border-radius:12px;border:2px dashed #7FE5F6;background:#fbfeff;font:inherit;font-size:13.5px;font-weight:700;color:#0B7C93;cursor:pointer">＋ Thêm ảnh</button>' : '') + '</div>' +
    '<div style="font-size:13px;color:#667085;margin:2px 2px 0">' + (story ? 'Story dùng ảnh số 1; nên là ảnh 9:16.' : 'Ảnh số 1 quyết định lưới ảnh Facebook. Chạm ảnh để đổi thứ tự hoặc bỏ ảnh.') + '</div>';
}

function bdNutDay(bai, duyet) {
  if (bai.sua) {
    var chan = (bai.kiem || []).filter(function (x) { return x.muc === 'chan'; }).length;
    var viec = bai.hen_luc ? 'hẹn ' + bdLucChu(bai.hen_luc) : (bai.tu_dong || []).length ? 'đăng ngay' : 'đăng tay ngay';
    if (!duyet) return bai.trang_thai === 'Chờ duyệt' ? '<button class="btn gh" disabled style="margin:0">Đã gửi, chờ ' + (bai.cho_gd ? 'giám đốc' : 'Marketing') + ' duyệt</button>'
      : '<button class="btn" data-bdgui="1"' + (chan ? ' disabled style="margin:0;background:#fef3f2;color:#b42318;border:1.5px solid #fda29b"' : ' style="margin:0"') + '>' +
        (chan ? 'Còn ' + chan + ' lỗi đỏ, sửa xong mới gửi được' : 'Gửi Marketing duyệt') + '</button>';
    var soK = (bai.kenh_chon || []).length;
    /* v666: giám đốc mở bài đang chờ mình duyệt. Đồng ý nội dung (bài chưa đủ ảnh, giờ vẫn
       được), Trả lại kèm góp ý; bài đủ điều kiện thì thêm nút Duyệt để đăng luôn. */
    var hangGd = bai.cho_gd && BD.laGd ? '<div style="display:flex;gap:8px;margin-top:' + (chan ? 0 : 8) + 'px">' +
      '<button class="btn" data-bdgdok="1" style="margin:0;flex:1;background:#067647;color:#fff">✓ Đồng ý nội dung</button>' +
      '<button class="btn gh" data-bdgdtra="1" style="margin:0;flex:1">↩ Trả lại</button></div>' : '';
    var nutDuyet = '<button class="btn" data-bdduyet="1"' + (chan ? ' disabled style="margin:0;flex:1;background:#fef3f2;color:#b42318;border:1.5px solid #fda29b"' : ' style="margin:0;flex:1"') + '>' +
      (chan ? 'Còn ' + chan + ' lỗi đỏ, sửa xong mới duyệt được' : 'Duyệt · ' + viec + ' · ' + soK + ' kênh') + '</button>';
    if (hangGd && chan) return hangGd;
    if (!bai.hen_luc) return nutDuyet + hangGd;
    /* Bài có giờ hẹn: thêm nút Đăng ngay (anh Việt 17/11/2026). Đăng ngay bỏ giờ hẹn nên lỗi
       đỏ về giờ (giờ hẹn đã qua, trùng giờ bài khác) không chặn nút này; máy chủ kiểm lại. */
    var chanNgay = (bai.kiem || []).filter(function (x) { return x.muc === 'chan' && !(x.nut && x.nut[0] === 'gio'); }).length;
    return '<div style="display:flex;gap:8px;flex-wrap:wrap">' + nutDuyet +
      '<button class="btn" data-bddangngay="1"' + (chanNgay ? ' disabled' : '') + ' style="margin:0;flex:0 0 auto;min-width:150px;background:' + (chanNgay ? '#f2f4f7;color:#98a2b3' : '#0B7C93;color:#fff') + '">⚡ Đăng ngay</button></div>' + hangGd;
  }
  var nutDl = bai.dung_lai_duoc ? '<button class="btn" data-bddunglai="1" style="margin:0">🔁 Dùng lại story này</button>' : '';
  if (bai.trang_thai === 'Đã hẹn giờ' || bai.trang_thai === 'Chờ đăng tay') {
    var daLen = (bai.kenh || []).some(function (x) { return x.tt === 'Đã đăng'; });
    return daLen ? nutDl : '<button class="btn gh" data-bdtrave="1" style="margin:0">Trả về nháp để sửa</button>';
  }
  return nutDl;
}

/* v666: dải trạng thái giám đốc duyệt ở đầu bài. */
function bdBangGd(bai) {
  var o = function (nen, vien, chu, than) {
    return '<div class="card" style="order:0;margin:0 0 12px;padding:12px 14px;background:' + nen + ';border:1px solid ' + vien + '"><div style="font-size:14px;font-weight:800;color:' + chu + '">' + than[0] + '</div>' +
      (than[1] ? '<div style="font-size:14px;line-height:1.5;color:#344054;margin-top:4px;white-space:pre-line">' + than[1] + '</div>' : '') + '</div>';
  };
  if (bai.cho_gd) return o('#fffaeb', '#fedf89', '#b54708', ['🕐 Đang chờ giám đốc duyệt', h((bai.gui_gd ? bai.gui_gd + ' gửi ' : 'Gửi ') + (bdLucChu(bai.gui_gd_luc) || '')) +
    (BD.laGd ? '<br>Bấm Đồng ý nội dung khi chữ đã ổn, Duyệt để đăng luôn, hoặc Trả lại kèm góp ý. Sửa chữ trực tiếp được.' : '')]);
  if (bai.ly_do_tra && bai.sua) return o('#fef3f2', '#fecdca', '#b42318', ['↩ Giám đốc trả lại, góp ý:', h(bai.ly_do_tra) + '<br><span style="color:#667085">Sửa xong bấm Gửi giám đốc duyệt, hoặc tự duyệt.</span>']);
  if (bai.gd_dong_y_luc && bai.sua) return o('#ecfdf3', '#abefc6', '#067647', ['✓ Giám đốc đã đồng ý nội dung ' + h(bdLucChu(bai.gd_dong_y_luc)), 'Thêm ảnh, chọn giờ rồi bấm Duyệt để đăng.']);
  return '';
}
/* v773: người duyệt (giám đốc, Marketing duyệt) sửa bài người khác gửi duyệt. Dải này
   hiện cho mọi người mở bài, cả khi bài đã duyệt, để người gửi biết bài đã được sửa. */
function bdBangDaSua(bai) {
  var s = bai.da_sua;
  if (!s) return '';
  return '<div class="card" data-bddasua="1" style="order:0;margin:0 0 12px;padding:12px 14px;background:#eff8ff;border:1px solid #b2ddff">' +
    '<div style="font-size:14px;font-weight:800;color:#175cd3">✏️ ' + (s.gd ? 'Giám đốc' : 'Người duyệt') + ' đã sửa bài khi duyệt</div>' +
    '<div style="font-size:14px;line-height:1.5;color:#344054;margin-top:4px">' + h(s.nguoi || '') + ' sửa ' + h(s.phan || 'bài') + (s.luc ? ' lúc ' + h(bdLucChu(s.luc)) : '') + '.</div>' +
    (s.goc_truoc ? '<details style="margin-top:2px"><summary style="padding:12px 0;font-size:14px;font-weight:700;color:#0B7C93;cursor:pointer">Xem nội dung gốc lúc gửi duyệt</summary>' +
      '<div style="white-space:pre-line;font-size:14px;line-height:1.5;color:#475467;background:#fff;border-radius:10px;padding:8px 10px">' + h(s.goc_truoc) + '</div></details>' : '') + '</div>';
}
/* v773: nội dung gốc sửa sau khi soạn chữ kênh: chọn chép xuống, AI soạn lại hay giữ.
   Bảng Kiểm có lỗi đỏ tương ứng nên chưa chọn thì chưa duyệt được. */
function bdKhoiLech(bai) {
  var ds = bai.lech || [];
  if (!ds.length || !bai.sua || bai.kieu === 'Story') return '';
  var ten = ds.map(function (k) { return bdKenh(k).ten; }).join(', ');
  var nut = function (attr, chinh, phu, dam) {
    return '<button ' + attr + ' style="display:block;width:100%;min-height:52px;text-align:left;border:' + (dam ? '0' : '1px solid #e4e7ec') + ';border-radius:12px;background:' + (dam ? '#05323C' : '#fff') +
      ';color:' + (dam ? '#fff' : '#101828') + ';font:inherit;padding:8px 12px;margin-top:8px;cursor:pointer"><b style="font-size:15px">' + chinh + '</b>' +
      '<div style="font-size:13px;line-height:1.4;color:' + (dam ? '#d1f4fa' : '#667085') + '">' + phu + '</div></button>';
  };
  return '<div style="margin:8px 6px 4px;background:#fef3f2;border:1px solid #fecdca;border-radius:12px;padding:10px 12px">' +
    '<div style="font-size:14px;font-weight:800;color:#b42318">Nội dung gốc đã sửa, chữ ' + h(ten) + ' vẫn theo bản cũ</div>' +
    '<div style="font-size:13px;color:#344054;line-height:1.45;margin-top:2px">Chọn một cách cho chữ các kênh khớp nội dung mới. Chưa chọn thì chưa duyệt được.</div>' +
    nut('data-bdgocchep="1"', '📋 Chép nội dung gốc xuống các kênh', 'Dùng nguyên văn nội dung gốc, giữ chân bài đã tích.', true) +
    nut('data-bdgocai="1"', '✨ AI soạn lại theo nội dung mới', 'AI viết lại chữ riêng cho từng kênh.') +
    nut('data-bdgocgiu="1"', 'Giữ chữ các kênh như hiện tại', 'Khi chữ các kênh đã đúng, chỉ ô gốc đổi.') + '</div>';
}
async function bdDongBoGoc(cach) {
  if (!(await bdLuuChac())) return;
  var ds = BD.bai.lech || [];
  if (!ds.length) return toast('Chữ các kênh đã khớp nội dung gốc.');
  if (cach === 'chep' && !(await confirmSheet('Chép nội dung gốc xuống các kênh?', 'Chữ ' + ds.map(function (k) { return bdKenh(k).ten; }).join(', ') +
    ' sẽ được thay bằng nguyên văn nội dung gốc, kèm chân bài đã tích. Kênh chưa có chữ cũng nhận nội dung gốc.', 'Chép xuống'))) return;
  busy(true);
  var dl;
  try { dl = await api(BD_P + 'dong_bo_goc', { ma: BD.bai.name, ban_luu: BD.ban, cach: cach }); }
  catch (e) { busy(false); return bdLoi(e); }
  busy(false);
  toast(dl.xung_dot ? 'Bài vừa được sửa ở máy khác, đã nạp bản mới nhất. Xem lại rồi bấm lại.' : cach === 'chep' ? 'Đã chép nội dung gốc xuống các kênh.' : 'Đã giữ chữ các kênh.', 3500);
  bdVeLai(dl);
}
/* v666: chân bài (CTA). Câu mẫu của chủ đề cộng câu bài đang dùng; tích là thêm vào cuối
   chữ các kênh trừ Threads, bỏ tích là gỡ. Máy chủ đổi chữ (một nguồn), màn vẽ lại bằng chữ trả về. */
function bdCacCta(bai) {
  var ds = ((bai.chu_de || {}).cta || []).slice();
  (bai.chan_bai || []).forEach(function (x) { if (ds.indexOf(x) < 0) ds.push(x); });
  return ds;
}
function bdTheCta(bai) {
  var ds = bdCacCta(bai), dang = bai.chan_bai || [];
  var moiTrongMau = dang.filter(function (x) { return ((bai.chu_de || {}).cta || []).indexOf(x) < 0; }).length;
  return '<div style="font-size:13px;font-weight:800;color:#667085;margin:14px 2px 2px">CHÂN BÀI (CTA)</div>' +
    '<div style="font-size:13px;color:#667085;margin:0 2px 6px;line-height:1.45">Tích để thêm vào cuối chữ từng kênh, trừ Threads' + (bai.chu_de ? '. Gợi ý theo chủ đề ' + h(bai.chu_de.ten) : '. Chọn chủ đề để có câu mẫu') + '.</div>' +
    '<div class="card" style="padding:6px 8px">' +
    ds.map(function (x, i) {
      var on = dang.indexOf(x) >= 0;
      return '<button data-bdcta="' + i + '" aria-pressed="' + on + '" style="display:flex;align-items:center;gap:10px;width:100%;min-height:48px;border:1px solid ' + (on ? '#05323C' : '#eaecf0') + ';border-radius:12px;background:' + (on ? '#E4F9FD' : '#fff') + ';font:inherit;font-size:14px;line-height:1.4;text-align:left;padding:6px 10px;margin:4px 0;cursor:pointer;color:#101828">' +
        '<span style="flex:0 0 22px;height:22px;border-radius:6px;border:2px solid ' + (on ? '#05323C' : '#c0c5cf') + ';background:' + (on ? '#05323C' : '#fff') + ';color:#fff;font-size:14px;display:flex;align-items:center;justify-content:center">' + (on ? '✓' : '') + '</span>' +
        '<span style="flex:1;min-width:0">' + h(x) + '</span></button>';
    }).join('') +
    '<div style="display:flex;gap:6px;margin:6px 0 2px"><input id="bdCtaMoi" placeholder="Thêm câu chân bài khác" style="flex:1;min-width:0;min-height:44px;border:1px solid #e4e7ec;border-radius:10px;padding:0 10px;font:inherit;font-size:15px">' +
    '<button class="btn gh" data-bdctathem="1" style="margin:0;flex:0 0 auto;min-height:44px;width:auto;padding:0 14px;font-size:14px">Thêm</button></div>' +
    (bai.chu_de && BD.duyet && moiTrongMau ? '<button data-bdctamau="1" style="width:100%;min-height:44px;border:0;background:none;font:inherit;font-size:14px;font-weight:700;color:#0B7C93">＋ Lưu ' + moiTrongMau + ' câu mới thành mẫu của chủ đề</button>' : '') + '</div>';
}
async function bdCtaDoi(ds) { return bdLuuVeLai({ chan_bai: ds }); }
async function bdSheetChonChuDe() {
  var cdl;
  try { cdl = await api(BD_P + 'chu_de_ds', {}); } catch (e) { return bdLoi(e); }
  /* v957: chủ đề hợp với bài đứng đầu danh sách, kèm lý do. */
  var dang = bdGt('chu_de') || '', goi = {}, thu = [];
  bdGoiYCd(BD.bai).forEach(function (x) { var c = (cdl.ds || []).filter(function (y) { return y.ma === x.ma; })[0]; if (c) { goi[c.ma] = x.vi || ''; thu.push(c); } });
  thu = thu.concat((cdl.ds || []).filter(function (x) { return goi[x.ma] == null; }));
  var nut = function (ma, ic, ten, phu) {
    var on = ma === dang;
    return '<button data-bdchoncd="' + h(ma) + '" data-bdcdten="' + h(ten) + '" style="display:flex;align-items:center;gap:10px;width:100%;text-align:left;min-height:52px;border:' + (on ? '2px solid #05323C' : '1px solid #e4e7ec') + ';border-radius:14px;background:' + (on ? '#E4F9FD' : '#fff') + ';font:inherit;padding:6px 12px;margin-bottom:6px;cursor:pointer">' +
      '<span style="font-size:20px">' + ic + '</span><span style="flex:1;min-width:0"><b style="font-size:15px">' + h(ten) + (on ? ' ✓' : '') + '</b>' + (phu ? '<div style="font-size:13px;color:#667085">' + h(phu) + '</div>' : '') + '</span></button>';
  };
  var ov = crmMoSheet('<div style="font-size:17px;font-weight:800;margin:0 2px 4px">Chủ đề</div>' +
    '<div style="font-size:13px;color:#667085;margin:0 2px 10px;line-height:1.45">Bản thảo nằm trong sổ chủ đề này ở Kho bản thảo, AI viết đúng loại bài, và chân bài mẫu của chủ đề hiện sẵn để tích.</div>' +
    /* Codex #585: hơn 8 chủ đề thì phải có ô tìm (AGENTS mục 2b.2). Lọc tại chỗ, bỏ dấu,
       khớp mọi từ; dòng "Không thuộc chủ đề nào" luôn hiện. */
    ((cdl.ds || []).length > 8 ? '<input class="tin" id="bdCdTim" type="search" placeholder="Tìm chủ đề" style="font-size:16px;text-align:left;padding:0 12px;margin:0 0 8px">' : '') +
    '<div id="bdCdDs" style="max-height:56vh;overflow:auto">' + thu.map(function (x) { return nut(x.ma, x.bt || '🗂️', x.ten, goi[x.ma] != null ? 'Gợi ý cho bài này. ' + goi[x.ma] : [x.hieu === 'sonneto' ? 'Đăng kênh Sonneto' : '', x.cta.length ? x.cta.length + ' câu chân bài mẫu' : ''].filter(Boolean).join(' · ')); }).join('') +
    '<div id="bdCdRong" style="display:none;font-size:14px;color:#667085;padding:8px 4px 12px">Không thấy chủ đề nào khớp.</div>' +
    nut('', '📂', 'Không thuộc chủ đề nào', '') + '</div>' +
    (cdl.sua ? '<button class="btn gh" data-bdcdmoi2="1" style="margin:8px 0 0;min-height:44px">＋ Chủ đề mới</button>' : ''));
  var o = ov.querySelector('#bdCdTim');
  if (o) o.addEventListener('input', function () {
    var con = 0;
    ov.querySelectorAll('[data-bdchoncd]').forEach(function (b) {
      if (!b.getAttribute('data-bdchoncd')) return;
      var khop = bdKhopTim(b.getAttribute('data-bdcdten'), o.value);
      b.style.display = khop ? 'flex' : 'none';
      if (khop) con++;
    });
    ov.querySelector('#bdCdRong').style.display = con ? 'none' : 'block';
  });
  ov.onclick = function (e) {
    var t;
    if (e.target.closest('[data-bdcdmoi2]')) { ov.remove(); return bdSheetChuDe(null, function (kq) { bdLuuVeLai({ chu_de: kq.ma }); }); }
    if (!(t = e.target.closest('[data-bdchoncd]'))) return;
    ov.remove();
    var ma = t.getAttribute('data-bdchoncd');
    if (ma !== (bdGt('chu_de') || '')) bdLuuVeLai({ chu_de: ma });
  };
}

function bdDongTinh(khoa, ic, nhan, gt, attr) {
  return '<button ' + (khoa ? 'disabled ' : '') + attr + ' style="display:flex;align-items:center;gap:10px;width:100%;min-height:50px;border:0;border-top:1px solid #f2f4f7;' +
    'background:none;font:inherit;text-align:left;padding:0;cursor:' + (khoa ? 'default' : 'pointer') + ';color:#101828">' +
    '<span style="flex:0 0 22px;font-size:17px">' + ic + '</span><span style="flex:0 0 86px;font-size:14px;color:#667085">' + nhan + '</span>' +
    '<span style="flex:1;min-width:0;display:flex;align-items:center;gap:6px;font-size:15px;font-weight:700;flex-wrap:wrap">' + gt + '</span>' +
    (khoa ? '' : '<span style="color:#98a2b3;font-size:20px">›</span>') + '</button>';
}

/* v957 (anh Việt 22/12/2026): tiêu đề riêng của bài như sổ Evernote, và chủ đề hệ thống đoán
   sẵn để chỉ việc bấm chọn. Tiêu đề chỉ để tìm bài trong app, không đăng lên kênh. */
/* So với nội dung ĐANG GÕ, không phải bản đã lưu: sửa một chữ là gợi ý cũ hết dùng ngay (Codex #944). */
function bdYDang(bai) { return (BD.bai && BD.bai.name === bai.name ? bdGt('y_chinh') : bai.y_chinh) || ''; }
function bdAiGoi(bai) { var x = BD.aiGoi[bai.name]; return x && x.y === bdYDang(bai) ? x : { tieu_de: [], chu_de: [] }; }
function bdTenPhu(bai) {
  if (bai.ten_tay || !bai.tieu_de) return 'Tên để tìm bài trên lịch và Kho bản thảo, không đăng lên kênh.';
  return 'Chưa đặt nên đang lấy dòng đầu: ' + bai.tieu_de;
}
function bdTenDs(bai) {
  var ds = bdAiGoi(bai).tieu_de;
  if (!ds.length) return '';
  return '<div style="padding:4px 6px 8px"><div style="font-size:13px;font-weight:700;color:#667085;margin:0 2px 6px">' + (bai.ten_tay ? 'Tiêu đề khác, chạm để đổi' : 'Chạm một tiêu đề để dùng, vẫn sửa được') + '</div>' + ds.map(function (x, i) {
    return '<button data-bdchonten="' + i + '" style="display:block;width:100%;text-align:left;min-height:44px;border:1px solid #e4e7ec;border-radius:12px;background:#fff;font:inherit;font-size:15px;font-weight:700;color:#101828;padding:8px 12px;margin-bottom:6px;line-height:1.35;cursor:pointer">' + h(x) + '</button>';
  }).join('') + '</div>';
}
function bdKhoiTen(bai, khoa, ai) {
  if (khoa) return bai.tieu_de ? '<div style="font-size:19px;font-weight:800;line-height:1.35;padding:10px;overflow-wrap:anywhere">' + h(bai.tieu_de) + '</div>' : '';
  return '<input id="bdTen" maxlength="100" enterkeyhint="next" aria-label="Tiêu đề bài viết" value="' + h(bai.ten_tay ? bai.tieu_de : '') + '" placeholder="Tiêu đề bài viết" style="display:block;width:100%;box-sizing:border-box;border:0;background:transparent;min-height:48px;padding:8px 10px 2px;font:inherit;font-size:19px;font-weight:800;color:#101828">' +
    '<div style="display:flex;align-items:center;gap:8px;padding:0 10px"><div id="bdTenPhu" style="flex:1;min-width:0;font-size:13px;color:#667085;line-height:1.4;display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden">' + h(bdTenPhu(bai)) + '</div>' +
    (ai ? '<button data-bdgoiten="1" style="flex:0 0 auto;min-height:44px;border:0;background:none;font:inherit;font-size:14px;font-weight:700;color:#0B7C93;padding:0 2px;cursor:pointer">✨ Gợi ý tiêu đề</button>' : '') + '</div>' +
    '<div id="bdTenDs">' + bdTenDs(bai) + '</div>';
}
/* Chủ đề AI chọn đứng trước (đọc cả bài), rồi tới chủ đề đoán theo chữ; tối đa ba. */
function bdGoiYCd(bai) {
  var co = {};
  return bdAiGoi(bai).chu_de.concat(bai.goi_y_cd || []).filter(function (x) { return co[x.ma] ? false : (co[x.ma] = true); }).slice(0, 3);
}
/* Dòng Chủ đề nằm trên khối gợi ý khá xa: nói luôn ở đây là đã có gợi ý, chạm vào là thấy. */
function bdCdTrong(bai) {
  var so = bai.sua ? bdGoiYCd(bai).length : 0;
  return '<span style="color:#98a2b3;font-weight:600">Chưa chọn</span>' + (so ? '<span style="color:#0B7C93;font-weight:700">, có ' + so + ' gợi ý</span>' : '');
}
function bdKhoiGoiYCd(bai) {
  var ds = bai.sua && !bai.chu_de ? bdGoiYCd(bai) : [];
  if (!ds.length) return '';
  return '<div style="margin:4px 6px 8px;padding:10px 10px 4px;border-radius:14px;background:#E4F9FD"><div style="font-size:14px;font-weight:800;color:#05323C;margin:0 2px 8px">Bài chưa có chủ đề. Chạm để chọn:</div>' +
    '<div style="display:flex;flex-wrap:wrap;gap:6px">' + ds.map(function (x) {
      return '<button data-bdgoicd="' + h(x.ma) + '" style="display:inline-flex;align-items:center;gap:6px;min-height:44px;max-width:100%;border:1px solid #9ADCE8;border-radius:999px;background:#fff;font:inherit;font-size:14px;font-weight:700;color:#05323C;padding:4px 14px;margin-bottom:6px;text-align:left;cursor:pointer"><span>' + (x.bt || '🗂️') + '</span><span>' + h(x.ten) + '</span>' + bdChipHieu(x.hieu) + '</button>';
    }).join('') + '</div></div>';
}
/* v957 Điền giúp cả bài (anh Việt 22/12/2026): dán nội dung, bấm một lần, hệ thống điền các ô
   còn trống. Ô đã điền tay giữ nguyên; bài vẫn phải có người duyệt mới đăng. */
function bdConTrong(bai) { return !bai.ten_tay || !bai.chu_de || !(bai.the || []).length || !bai.hen_luc || (bai.kenh_trong || []).length > 0; }
function bdKhoiDien(bai) {
  var da = BD.vuaDien[bai.name];
  /* Bảng đã điền KHÔNG thay nút: còn ô trống (lượt soạn chữ lỗi, hết giờ) thì nút vẫn nằm dưới
     bảng để bấm tiếp, chỉ điền chỗ còn thiếu (Codex #944). */
  var bang = !da ? '' : '<div style="margin:4px 6px 10px;padding:10px 12px 4px;border-radius:14px;background:#E4F9FD;color:#05323C"><div style="font-size:14px;font-weight:800;margin-bottom:6px">' +
    (da.length ? 'Hệ thống vừa điền ' + da.length + ((bai.kenh_trong || []).length ? ' ô, còn thiếu chữ ' + bai.kenh_trong.map(function (k) { return bdKenh(k).ten; }).join(', ') + '.' : ' ô. Đọc lại, sửa chỗ chưa ưng rồi gửi duyệt.') : 'Các ô đã đủ hoặc chưa có căn cứ để điền thêm.') + '</div>' +
    da.map(function (x) { return '<div style="display:flex;gap:8px;font-size:13.5px;line-height:1.45;padding:3px 0"><b style="flex:0 0 76px">' + h(x[0]) + '</b><span style="flex:1;min-width:0;overflow-wrap:anywhere">' + h(x[1]) + '</span></div>'; }).join('') +
    (BD.dienHong[bai.name] ? '<div style="font-size:13.5px;line-height:1.45;padding:3px 0;font-weight:700">AI chưa trả lời đúng dạng nên tiêu đề, thẻ, chân bài có thể còn trống. Bấm nút bên dưới để thử lại.</div>' : '') +
    '<button data-bdandien="1" style="min-height:44px;border:0;background:none;font:inherit;font-size:14px;font-weight:700;color:#0B7C93;padding:0;cursor:pointer">Đã xem, ẩn bảng này</button></div>';
  if (!bdConTrong(bai)) return bang;
  return bang + '<button class="btn" data-bddien="1" style="margin:6px 6px 0;width:calc(100% - 12px);min-height:48px;font-size:15px">' + (da ? '✨ Điền tiếp ô còn trống' : '✨ Điền giúp cả bài') + '</button>' +
    '<div style="font-size:13px;color:#667085;margin:6px 8px 10px;line-height:1.45">Điền các ô còn trống: tiêu đề, chủ đề, thẻ, kênh, giờ đăng, chân bài, chữ từng kênh. Ô bạn đã điền giữ nguyên.</div>';
}
async function bdDienGiup() {
  var y = document.getElementById('bdY');
  if (y && !y.value.trim()) { y.focus(); return toast('Ghi vài dòng nội dung trước: món, dịp, có ưu đãi không.', 3500); }
  if (!(await bdLuuChac())) return;
  var ma = BD.bai.name, dl, da, trong, hong;
  busy(true);
  try { dl = await api(BD_P + 'dien_giup', { ma: ma, ban_luu: BD.ban }); }
  catch (e) { busy(false); return bdLoi(e); }
  if (dl.xung_dot) { busy(false); toast('Bài vừa được sửa ở máy khác, đã nạp bản mới nhất. Bấm lại nếu cần.', 4000); return bdVeLai(dl); }
  hong = !!dl.ai_hong; da = dl.da_dien || []; trong = dl.bai.kenh_trong || [];
  BD.aiGoi[ma] = { y: dl.goi_y.y_chinh || '', tieu_de: dl.goi_y.tieu_de || [], chu_de: [] };
  /* Các ô đã lưu xong; chữ kênh là lượt AI thứ hai, hỏng thì phần đã điền vẫn còn. */
  if (trong.length) {
    try {
      var d2 = await api(BD_P + 'soan_ai', { ma: ma, ban_luu: dl.bai.ban_luu, chi_trong: 1 });
      if (d2.xung_dot) toast('Bài vừa được sửa ở máy khác nên chữ các kênh chưa điền. Bấm Điền tiếp ô còn trống.', 4500);
      else da = da.concat([['Chữ kênh', trong.map(function (k) { return bdKenh(k).ten; }).join(', ')]]);
      dl = d2;
    } catch (e) { toast('Đã điền các ô, riêng chữ các kênh chưa soạn được: ' + (errMsg(e) || 'thử lại sau ít phút.'), 5000); }
  }
  busy(false);
  /* Bấm tiếp khi bảng còn mở: giữ dòng của lần trước, ô trùng tên lấy lần mới. */
  BD.dienHong[ma] = hong;
  BD.vuaDien[ma] = (BD.vuaDien[ma] || []).filter(function (x) { return !da.some(function (m) { return m[0] === x[0]; }); }).concat(da);
  bdVeLai(dl);
}
async function bdGoiYAi() {
  var y = document.getElementById('bdY');
  if (y && !y.value.trim()) { y.focus(); return toast('Ghi vài dòng nội dung trước: món, dịp. AI đặt tiêu đề theo nội dung đó.', 3500); }
  if (!(await bdLuuChac())) return;
  var ma = BD.bai.name, dl;
  busy(true);
  try { dl = await api(BD_P + 'goi_y_ai', { ma: ma }); }
  catch (e) { busy(false); return bdLoi(e); }
  busy(false);
  BD.aiGoi[ma] = { y: dl.y_chinh || '', tieu_de: dl.tieu_de || [], chu_de: dl.chu_de || [] };
  /* Chỉ thay hai khối gợi ý, không vẽ lại màn: chữ đang gõ dở không mất. */
  if (!BD.bai || BD.bai.name !== ma || !bdDangMo(ma)) return;
  bdVeGoiY(BD.bai);
  if (!bdAiGoi(BD.bai).tieu_de.length) toast('Nội dung vừa đổi trong lúc AI đọc. Bấm Gợi ý tiêu đề lần nữa.', 3500);
}
/* Chủ đề đoán theo bản đã lưu. Nội dung còn đang sửa thì lưu xong mới xét: chủ đề vừa chạm
   không còn hợp thì vẽ gợi ý mới, để người soạn chọn lại (Codex #944). */
async function bdChonGoiYCd(ma) {
  if (bdYDang(BD.bai) !== (BD.bai.y_chinh || '')) {
    if (!(await bdLuuChac())) return;
    if (!bdGoiYCd(BD.bai).some(function (x) { return x.ma === ma; })) {
      bdVeGoiY(BD.bai);
      return toast('Nội dung vừa đổi nên gợi ý đã cập nhật. Chọn lại chủ đề.', 3500);
    }
  }
  return bdLuuVeLai({ chu_de: ma });
}
/* Khối không đổi thì không đụng DOM: lượt tự lưu trả lời đúng lúc ngón tay đang chạm một
   gợi ý mà thay nút thì lần chạm đó mất. */
function bdVeGoiY(bai) {
  [['bdTenDs', bdTenDs(bai)], ['bdGoiYO', bdKhoiGoiYCd(bai)], ['bdTenPhu', h(bdTenPhu(bai))], ['bdCdTrong', bdCdTrong(bai)]].forEach(function (x) {
    var o = document.getElementById(x[0]);
    if (!o || BD.veGoi[x[0]] === x[1]) return;
    BD.veGoi[x[0]] = x[1]; o.innerHTML = x[1];
  });
}

function bdNhanBai(dl) {
  BD.bai = dl.bai; BD.ban = dl.bai.ban_luu; BD.duyet = dl.duyet; BD.laGd = !!dl.la_gd; BD.gioVang = dl.gio_vang || [];
  BD.banMa[dl.bai.name] = dl.bai.ban_luu;
  /* Phần sửa đang chờ thuộc về MỘT bài. Mở bài khác, hoặc đã chọn "Rời đi, bỏ thay đổi"
     (câu hỏi Chưa lưu đã bị xoá) thì phần chờ cũ bỏ đi, không bao giờ ghi sang bài này. */
  if (BD.thayMa !== dl.bai.name || !S.chuaLuu) { BD.thay = {}; BD.thayMa = dl.bai.name; }
}

async function scrBaiDangSoan(ma, dl) {
  bdCss();
  if (!dl) {
    /* Mở bài từ lịch: kết quả lưu hỏng cũ của bài này (đã bỏ thay đổi) không còn giá trị. */
    delete BD.loiMa[ma]; delete BD.dk[ma];
    frame('Bài đăng', '<div class="emp"><div class="e1">⏳</div><div>Đang mở bài...</div></div>');
    try { dl = await api(BD_P + 'xem', { ma: ma }); }
    catch (e) { return frame('Bài đăng', crmTrong('⚠️', h(errMsg(e)))); }
  }
  bdNhanBai(dl);
  var bai = dl.bai, tt = bdTtMau(bai.trang_thai), khoa = !bai.sua, story = bai.kieu === 'Story';
  if (bai.cho_gd) tt = { ten: 'Chờ giám đốc duyệt', mau: tt.mau, nen: tt.nen };
  var chon = bai.kenh_chon || [];
  var tuDong = bai.tu_dong || [];
  var xemK = chon.indexOf(BD.xemK) >= 0 ? BD.xemK : chon[0];
  var dongY = String(bai.y_chinh || '').split('\n').reduce(function (a, d) { return a + Math.max(1, Math.ceil(d.length / 60)); }, 0);
  /* Cột trái: ảnh, thuộc tính, nội dung gốc, kiểm. Cột phải: xem trước. Mỗi khối có
     order để điện thoại (một cột) giữ thứ tự cũ: xem trước đứng trước bảng Kiểm. */
  var trai = bdBangDaSua(bai) + bdBangGd(bai) + '<div style="order:1">' + bdKhayAnh(bai) + '</div>' +
    '<div class="card" style="order:2;padding:0 14px;margin-top:12px">' +
    '<div style="display:flex;align-items:center;gap:10px;min-height:50px"><span style="flex:0 0 22px;font-size:17px">🏷️</span><span style="flex:0 0 86px;font-size:14px;color:#667085">Trạng thái</span>' +
    '<span style="font-size:13px;font-weight:800;color:' + tt.mau + ';background:' + tt.nen + ';border-radius:999px;padding:5px 10px">' + h(tt.ten) + '</span>' +
    '<span id="bdLuuChu" style="margin-left:auto;font-size:13px;color:#98a2b3">' + (khoa ? '' : 'Đã tự lưu ' + h(bai.luu_luc || '')) + '</span></div>' +
    bdDongTinh(khoa, '🖼️', 'Kiểu bài', h(bai.kieu || 'Bài đăng'), 'data-bdkieu="1"') +
    bdDongTinh(khoa, '📅', 'Lúc đăng', bai.hen_luc ? h(bdLucChu(bai.hen_luc)) : '<span style="color:#98a2b3;font-weight:600">Ngay khi duyệt</span>', 'data-bdgio="1"') +
    bdDongTinh(khoa, '📣', 'Kênh', bdKenhBai(bai).filter(function (x) { return !story || x.k === 'fb' || x.k === 'ig'; }).map(function (x) { return bdAvatar(x.k, 28, '', chon.indexOf(x.k) < 0); }).join('') +
      '<span style="font-size:13px;color:#667085;font-weight:600">' + chon.length + ' kênh' + (tuDong.length ? ', ' + tuDong.length + ' tự đăng' : '') + '</span>', 'data-bdchonkenh="1"') +
    bdDongTinh(khoa, '📁', 'Chủ đề', (bai.chu_de ? h((bai.chu_de.bt || '') + ' ' + bai.chu_de.ten) : '<span id="bdCdTrong">' + bdCdTrong(bai) + '</span>') + bdChipHieu(bai.hieu), 'data-bdchude="1"') +
    bdDongStory(bai, khoa) +
    (bai.hieu === 'sonneto' ? '<div style="font-size:13px;color:#667085;line-height:1.45;margin:-4px 0 8px 32px">Chủ đề của Sonneto: bài đăng lên Trang Facebook, Instagram, Threads của Sonneto.</div>' : '') +
    '<label style="display:flex;align-items:center;gap:10px;min-height:50px;border-top:1px solid #f2f4f7"><span style="flex:0 0 22px;font-size:17px">#</span><span style="flex:0 0 86px;font-size:14px;color:#667085">Thẻ</span>' +
    '<input data-bdthevao="1"' + (khoa ? ' readonly' : '') + ' value="' + h((bai.the || []).map(function (t) { return '#' + t; }).join(' ')) + '" placeholder="#peachruby #millecrepes" ' +
    'style="flex:1;min-width:0;min-height:44px;border:0;font:inherit;font-size:15px;font-weight:700;color:#0B7C93;background:transparent"></label>' +
    '<button data-bdsaobai="1" aria-pressed="' + (bai.sao ? 'true' : 'false') + '" style="display:flex;align-items:center;gap:10px;width:100%;min-height:50px;border:0;border-top:1px solid #f2f4f7;background:none;font:inherit;text-align:left;padding:0;cursor:pointer;color:#101828">' +
    '<span style="flex:0 0 22px;font-size:17px;color:#f79009">' + (bai.sao ? '★' : '☆') + '</span><span style="flex:0 0 86px;font-size:14px;color:#667085">Gắn sao</span>' +
    '<span style="flex:1;font-size:13.5px;color:#667085">Bản thảo hay dùng lại, hiện ở mục Gắn sao</span>' + bdCongTac(bai.sao) + '</button></div>' +
    (khoa || story ? (khoa && !bai.tieu_de ? '' : '<div style="order:2;margin-top:12px"><div style="font-size:13px;font-weight:800;color:#667085;margin:0 2px 6px">TIÊU ĐỀ</div><div class="card" style="padding:4px 4px 8px">' + bdKhoiTen(bai, khoa, false) +
      (khoa ? '' : '<div id="bdGoiYO">' + bdKhoiGoiYCd(bai) + '</div>') + '</div></div>') : '') +
    (khoa ? '<div style="order:3">' + bdViecDangTay(bai) + '</div>' : '') +
    (!khoa && !story ? '<div style="order:4"><div style="font-size:13px;font-weight:800;color:#667085;margin:14px 2px 6px">TIÊU ĐỀ VÀ NỘI DUNG GỐC</div>' +
      '<div class="card" style="padding:4px 4px 8px">' + bdKhoiTen(bai, false, true) + '<div style="border-top:1px solid #f2f4f7;margin:4px 6px"></div><textarea id="bdY" rows="' + Math.min(14, Math.max(3, dongY + 1)) + '" placeholder="Gõ hoặc dán nội dung: món, dịp, câu chuyện, ưu đãi nếu có. AI viết chữ từng kênh theo đúng nội dung này." style="display:block;width:100%;box-sizing:border-box;border:0;padding:8px 10px;font:inherit;font-size:15px;line-height:1.5;resize:vertical">' + h(bai.y_chinh || '') + '</textarea>' +
      '<div id="bdGoiYO">' + bdKhoiGoiYCd(bai) + '</div><div id="bdDienO">' + bdKhoiDien(bai) + '</div>' +
      '<div id="bdLechO">' + bdKhoiLech(bai) + '</div>' +
      '<div style="border-top:1px solid #f2f4f7;margin:4px 6px 0;padding-top:6px"><div style="font-size:13px;font-weight:700;color:#667085;padding:0 4px">Muốn AI viết thế nào (không bắt buộc)</div>' +
      '<textarea id="bdYc" rows="2" placeholder="Ví dụ: giọng khoa học, kể nguồn gốc Ruby Chocolate; Facebook dài, Threads một câu." style="display:block;width:100%;box-sizing:border-box;border:0;padding:6px 4px;font:inherit;font-size:15px;line-height:1.5;resize:vertical">' + h(bai.yeu_cau_ai || '') + '</textarea></div>' +
      '<button class="btn' + (bdConTrong(bai) || Object.keys(bai.ban || {}).some(function (k) { return (bai.ban[k] || {}).chu; }) ? ' gh' : '') + '" data-bdsoan="1" style="margin:0 6px;width:calc(100% - 12px);min-height:44px;font-size:15px">✨ AI soạn chữ cho ' + chon.length + ' kênh</button>' +
      '<div style="font-size:13px;color:#667085;margin:6px 8px 0;line-height:1.45">AI viết theo giọng văn ' + h(bai.ten_hieu || 'The Vagabond') + ', học cách viết từ bài ' + (bai.chu_de ? 'chủ đề ' + h(bai.chu_de.ten) : 'của tiệm') + ' đã gắn sao ★ hoặc đã đăng; tên bánh, vị, giá chỉ lấy từ Nội dung gốc' + ((bai.chan_bai || []).length ? ', rồi gắn chân bài đã tích' : '') + '. Chưa ưng thì bấm ✨ Sửa bằng AI dưới từng kênh.</div>' +
      '<button data-bdgiong="1" style="display:flex;align-items:center;gap:8px;width:calc(100% - 12px);margin:6px 6px 0;min-height:44px;border:0;border-top:1px solid #f2f4f7;background:none;font:inherit;font-size:14px;font-weight:700;color:#0B7C93;text-align:left;padding:0 2px;cursor:pointer">✍️ Giọng văn AI ' + h(bai.ten_hieu || 'The Vagabond') + '<span style="margin-left:auto;color:#98a2b3;font-size:20px">›</span></button></div>' +
      bdTheCta(bai) + '</div>' : '') +
    (khoa ? '' : '<div id="bdKiemO" style="order:6">' + bdBangKiem(bai.kiem) + '</div>') +
    (khoa || bai.cho_gd || BD.laGd ? '' : '<div style="order:7;margin-top:12px"><button class="btn gh" data-bdguigd="1" style="margin:0;min-height:44px;font-size:15px">👔 Gửi giám đốc duyệt</button>' +
      '<div style="font-size:13px;color:#667085;margin:6px 2px 0;line-height:1.45">Bài vào Việc cần làm của giám đốc. Giám đốc duyệt hay trả lại, nhóm Zalo Marketing nhận tin. Bạn vẫn tự duyệt được.</div></div>');
  var phai = chon.length ? '<div class="bd-phai" style="order:5"><div style="display:flex;align-items:baseline;margin:14px 2px 6px"><span style="font-size:13px;font-weight:800;color:#667085">XEM TRƯỚC TỪNG KÊNH</span>' +
      (chon.length > 1 ? '<span class="bd-chidt" style="margin-left:auto;font-size:13px;color:#98a2b3">vuốt ngang ‹ ›</span>' : '') + '</div>' +
      '<div class="bd-chonxem" style="gap:6px;flex-wrap:wrap;margin:0 0 8px">' + chon.map(function (k) {
        var on = k === xemK;
        return '<button data-bdxemk="' + k + '" aria-pressed="' + on + '" style="min-height:44px;border-radius:999px;border:1px solid ' + (on ? '#05323C' : '#e4e7ec') + ';background:' + (on ? '#E4F9FD' : '#fff') +
          ';padding:0 14px 0 6px;display:inline-flex;align-items:center;gap:6px;font:inherit;font-size:14px;font-weight:700;color:#101828;cursor:pointer">' + bdAvatar(k, 28) + bdKenh(k).ten + '</button>';
      }).join('') + '</div>' +
      '<div data-bdcuon="1" style="display:flex;align-items:flex-start;gap:10px;overflow-x:auto;scroll-snap-type:x mandatory;margin:0 -12px;padding:2px 12px 8px">' +
      chon.map(function (k) { return bdTheXem(bai, k, k === xemK); }).join('') + '</div></div>' : '';
  var html = '<div data-bdman="' + h(bai.name) + '"></div><div class="bd-2c"><div class="bd-trai">' + trai + '</div>' + phai + '</div>';
  var chan = bdNutDay(bai, dl.duyet);
  var b = frame('Bài đăng', html, { action: (bai.sua || bai.trang_thai === 'Đã hẹn giờ') ? '🗑' : '', footer: chan ? '<div id="bdDay" class="bd-hep" style="max-width:1048px">' + chan + '</div>' : '' });
  BD.veGoi = { bdTenDs: bdTenDs(bai), bdGoiYO: bdKhoiGoiYCd(bai), bdTenPhu: h(bdTenPhu(bai)), bdCdTrong: bdCdTrong(bai) };
  bdTheoDoi(bai);
  bdCaoChu(b);
  var nh = document.getElementById('vgbAct'); if (nh) { nh.setAttribute('aria-label', 'Huỷ bài'); nh.onclick = function () { bdHuy(); }; }
  var vf = document.querySelector('.vf'); if (vf) vf.onclick = function (e) { return bdMotLan(function () { return bdBamDay(e); }); };
  b.oninput = function (e) {
    var t = e.target, k;
    if (t.id === 'bdY') { bdHenLuu({ y_chinh: t.value }); return bdVeGoiY(BD.bai); }
    if (t.id === 'bdTen') return bdHenLuu({ tieu_de: t.value });
    if (t.id === 'bdYc') return bdHenLuu({ yeu_cau_ai: t.value });
    if (t.getAttribute('data-bdthevao')) return bdHenLuu({ the_bai: t.value });
    if ((k = t.getAttribute('data-bdchu'))) {
      var kn = bdKenh(k), n = t.value.length, dem = b.querySelector('[data-bddem="' + k + '"]');
      if (dem) { var dc = bdDemChu(kn, n); dem.textContent = dc.chu; dem.style.color = dc.mau; }
      var thay = { ban: {} }; thay.ban[k] = { chu: t.value };
      return bdHenLuu(thay);
    }
    if (t.getAttribute('data-bdtieude')) return bdHenLuu({ ban: { zl: { tieu_de: t.value } } });
    if ((k = t.getAttribute('data-bdgg'))) { var tg = { ban: { gg: {} } }; tg.ban.gg[k] = t.value; return bdHenLuu(tg); }
  };
  b.addEventListener('focusout', function () { bdLuuNgay(); });
  /* Gõ xong tiêu đề bấm Enter là xuống ô nội dung, như Evernote. */
  var oTen = document.getElementById('bdTen');
  if (oTen) oTen.addEventListener('keydown', function (e) {
    var y = document.getElementById('bdY');
    if (e.key === 'Enter' && !e.isComposing && y) { e.preventDefault(); y.focus(); }
  });
  b.onclick = async function (e) {
    var t;
    if (bdBamStory(e)) return;
    if ((t = e.target.closest('[data-bdxemk]'))) return bdChonXem(b, t.getAttribute('data-bdxemk'));
    if ((t = e.target.closest('[data-bdggloai]'))) { BD.xemK = 'gg'; bdHenLuu({ ban: { gg: { loai: t.getAttribute('data-bdggloai') } } }); return bdLuuNgay(true); }
    if ((t = e.target.closest('[data-bdthulai]'))) { var kt = t.getAttribute('data-bdthulai'); return bdMotLan(function () { return bdThuLai(kt); }); }
    if ((t = e.target.closest('[data-bdtaianh]'))) return bdChonAnh();
    if ((t = e.target.closest('[data-bdanh]'))) return bdSheetAnh(t.getAttribute('data-bdanh'));
    if (e.target.closest('[data-bdkieu]')) return bdSheetKieu();
    if (e.target.closest('[data-bdgio]')) return bdSheetGio();
    if (e.target.closest('[data-bdchonkenh]')) return bdSheetKenh();
    if (e.target.closest('[data-bdsoan]') || e.target.closest('[data-bdgocai]')) return bdMotLan(function () { return bdSoanAi(''); });
    if (e.target.closest('[data-bdgocchep]')) return bdMotLan(function () { return bdDongBoGoc('chep'); });
    if (e.target.closest('[data-bdgocgiu]')) return bdMotLan(function () { return bdDongBoGoc('giu'); });
    if ((t = e.target.closest('[data-bdsuaai]'))) return bdSheetSuaAi(t.getAttribute('data-bdsuaai'));
    if (e.target.closest('[data-bdgiong]')) return bdMotLan(function () { return bdSheetGiong(); });
    if ((t = e.target.closest('[data-bdchep]'))) return bdChep(t.getAttribute('data-bdchep'));
    if ((t = e.target.closest('[data-bdmotay]'))) return bdMoTay(t.getAttribute('data-bdmotay'));
    if ((t = e.target.closest('[data-bddadang]'))) return bdDaDang(t.getAttribute('data-bddadang'));
    if ((t = e.target.closest('[data-bdthemlink]'))) return bdThemLink(t.getAttribute('data-bdthemlink'));
    if ((t = e.target.closest('[data-bdsua]'))) return bdSuaTheoKiem(t.getAttribute('data-bdsua'));
    if (e.target.closest('[data-bdchude]')) return bdSheetChonChuDe();
    if (e.target.closest('[data-bddien]')) return bdMotLan(bdDienGiup);
    if ((t = e.target.closest('[data-bdandien]'))) { delete BD.vuaDien[BD.bai.name]; document.getElementById('bdDienO').innerHTML = bdKhoiDien(BD.bai); return; }
    if (e.target.closest('[data-bdgoiten]')) return bdMotLan(bdGoiYAi);
    if ((t = e.target.closest('[data-bdchonten]'))) {
      var tenMoi = bdAiGoi(BD.bai).tieu_de[+t.getAttribute('data-bdchonten')];
      if (!tenMoi) return bdVeGoiY(BD.bai);
      BD.aiGoi[BD.bai.name].tieu_de = [];
      return bdLuuVeLai({ tieu_de: tenMoi });
    }
    if ((t = e.target.closest('[data-bdgoicd]'))) { var cdGoi = t.getAttribute('data-bdgoicd'); return bdMotLan(function () { return bdChonGoiYCd(cdGoi); }); }
    if (e.target.closest('[data-bdsaobai]')) return bdMotLan(bdSaoBai);
    if ((t = e.target.closest('[data-bdcta]'))) {
      var cx = bdCacCta(BD.bai)[+t.getAttribute('data-bdcta')], dang = (bdGt('chan_bai') || []).slice();
      if (cx == null) return;
      return bdCtaDoi(dang.indexOf(cx) >= 0 ? dang.filter(function (y) { return y !== cx; }) : dang.concat([cx]));
    }
    if (e.target.closest('[data-bdctathem]')) {
      var o = b.querySelector('#bdCtaMoi'), v = o ? o.value.trim() : '';
      if (!v) return toast('Gõ câu chân bài trước, ví dụ giờ mở cửa hay số hotline.');
      return bdCtaDoi((bdGt('chan_bai') || []).filter(function (y) { return y !== v; }).concat([v]));
    }
    if (e.target.closest('[data-bdctamau]')) return bdMotLan(bdCtaLuuMau);
    if (e.target.closest('[data-bdguigd]')) return bdMotLan(bdGuiGd);
    if ((t = e.target.closest('[data-bdkieuchu]'))) return bdApKieu(b, t.getAttribute('data-k'), t.getAttribute('data-bdkieuchu'));
    if ((t = e.target.closest('[data-bdbieutuong]'))) return bdSheetBieuTuong(b, t.getAttribute('data-bdbieutuong'));
  };
  /* Kiểu chữ: nhớ vùng đang bôi đen của từng ô chữ, vì chạm nút trên điện thoại làm ô mất focus. */
  ['select', 'keyup', 'mouseup', 'touchend'].forEach(function (ev) {
    b.addEventListener(ev, function (e) { var k = e.target && e.target.getAttribute && e.target.getAttribute('data-bdchu'); if (k) BD.chon[k] = [e.target.selectionStart, e.target.selectionEnd]; });
  });
  b.addEventListener('mousedown', function (e) { if (e.target.closest('[data-bdkieuchu],[data-bdbieutuong]')) e.preventDefault(); });
  if (!BD.ngheChon && document.addEventListener) {
    BD.ngheChon = 1;
    document.addEventListener('selectionchange', function () {
      var a = document.activeElement, k = a && a.getAttribute && a.getAttribute('data-bdchu');
      if (k) BD.chon[k] = [a.selectionStart, a.selectionEnd];
    });
  }
  BD.chon = {};
}

/* ---------- v666: sao, chân bài mẫu, gửi giám đốc, kiểu chữ ---------- */

async function bdSaoBai() {
  var dl;
  try { dl = await api(BD_P + 'gan_sao', { ma: BD.bai.name, sao: BD.bai.sao ? 0 : 1 }); } catch (e) { return bdLoi(e); }
  BD.bai.sao = dl.sao;
  var t = document.querySelector('[data-bdsaobai]');
  if (t) { t.setAttribute('aria-pressed', dl.sao ? 'true' : 'false'); t.firstChild.textContent = dl.sao ? '★' : '☆'; t.lastChild.outerHTML = bdCongTac(dl.sao); }
  toast(dl.sao ? 'Đã gắn sao' : 'Đã bỏ sao');
}
/* Câu chân bài người soạn tự thêm cho bài này: lưu luôn vào mẫu của chủ đề để bài sau dùng lại. */
async function bdCtaLuuMau() {
  /* Lưu xong phần đang chờ (câu chân bài vừa tích) rồi mới đọc chân bài của bài. */
  if (!(await bdLuuChac())) return;
  var cd = BD.bai.chu_de;
  if (!cd) return;
  var moi = (cd.cta || []).concat((BD.bai.chan_bai || []).filter(function (x) { return (cd.cta || []).indexOf(x) < 0; }));
  try { await api(BD_P + 'chu_de_luu', { ma: cd.ma, ten: cd.ten, bieu_tuong: cd.bt, cta: JSON.stringify(moi) }); } catch (e) { return bdLoi(e); }
  toast('Đã lưu vào mẫu của chủ đề ' + cd.ten);
  var dl;
  try { dl = await api(BD_P + 'xem', { ma: BD.bai.name }); } catch (e) { return; }
  bdVeLai(dl);
}
async function bdGuiGd() {
  if (!(await confirmSheet('Gửi giám đốc duyệt?', 'Bài vào Việc cần làm của giám đốc. Giám đốc sửa chữ, đồng ý nội dung, duyệt đăng hoặc trả lại kèm góp ý; nhóm Zalo Marketing nhận tin.', 'Gửi giám đốc duyệt'))) return;
  if (!(await bdLuuChac())) return;
  var dl;
  try { dl = await api(BD_P + 'gui_giam_doc', { ma: BD.bai.name, ban_luu: BD.ban }); } catch (e) { return bdLoi(e); }
  if (dl.xung_dot) { toast('Bài vừa được sửa ở máy khác, đã nạp bản mới.', 4000); return bdVeLai(dl); }
  toast('Đã gửi giám đốc duyệt');
  bdVeLai(dl);
}

/* Chữ đậm, nghiêng kiểu YayText: đổi chữ cái Latinh sang ký tự toán học Unicode (sans-serif).
   Tách dấu tiếng Việt ra (NFD) rồi gắn lại sau chữ đã đổi, nên chữ có dấu vẫn giữ dấu;
   chữ Đ, đ không có bản đậm nên giữ nguyên. Đây là ký tự, không phải định dạng: Facebook
   không tìm được chữ kiểu này, máy đọc màn hình đọc sai, nên chỉ dùng cho tiêu đề, điểm nhấn. */
var BD_KIEU = { d: [0x1D5D4, 0x1D5EE, 0x1D7EC], n: [0x1D608, 0x1D622, 0], dn: [0x1D63C, 0x1D656, 0] };
function bdBoKieu(s) {
  return Array.from(String(s || '')).map(function (ch) {
    var c = ch.codePointAt(0);
    for (var k in BD_KIEU) {
      var g = BD_KIEU[k];
      if (c >= g[0] && c < g[0] + 26) return String.fromCharCode(65 + c - g[0]);
      if (c >= g[1] && c < g[1] + 26) return String.fromCharCode(97 + c - g[1]);
      if (g[2] && c >= g[2] && c < g[2] + 10) return String.fromCharCode(48 + c - g[2]);
    }
    return ch;
  }).join('').normalize('NFC');
}
function bdKieuChu(s, kieu) {
  var goc = bdBoKieu(s), g = BD_KIEU[kieu];
  if (!g) return goc;
  return Array.from(goc.normalize('NFD')).map(function (ch) {
    var c = ch.charCodeAt(0);
    if (ch.length === 1 && c >= 65 && c <= 90) return String.fromCodePoint(g[0] + c - 65);
    if (ch.length === 1 && c >= 97 && c <= 122) return String.fromCodePoint(g[1] + c - 97);
    if (ch.length === 1 && c >= 48 && c <= 57 && g[2]) return String.fromCodePoint(g[2] + c - 48);
    return ch;
  }).join('');
}
function bdOChu(b, k) { return b.querySelector('[data-bdchu="' + k + '"]'); }
function bdThayVung(b, k, doi) {
  var t = bdOChu(b, k);
  if (!t || t.readOnly) return;
  var c = BD.chon[k] || [t.value.length, t.value.length], dau = Math.min(c[0], t.value.length), cuoi = Math.min(c[1], t.value.length);
  var moi = doi(t.value.slice(dau, cuoi), dau === cuoi);
  if (moi == null) return;
  t.value = t.value.slice(0, dau) + moi + t.value.slice(cuoi);
  BD.chon[k] = [dau, dau + moi.length];
  try { t.focus({ preventScroll: true }); t.setSelectionRange(dau, dau + moi.length); } catch (e) { }
  t.dispatchEvent(new Event('input', { bubbles: true }));
}
function bdApKieu(b, k, kieu) {
  bdThayVung(b, k, function (vung, trong) {
    if (trong) { toast('Bôi đen chữ cần đổi kiểu rồi chạm lại nút.'); return null; }
    return bdKieuChu(vung, kieu);
  });
}
var BD_BIEU_TUONG = ['✨', '🌸', '🍓', '🍑', '🍋', '🥭', '🍫', '☕', '🧁', '🍰', '🎂', '🥐', '🎁', '🎉', '🎄', '🌙', '🔥', '⭐', '❤️', '🤍',
  '⏰', '📍', '🛒', '💬', '📞', '🚚', '👉', '✅', '•', '◦', '✦', '✧', '★', '☆', '→', '➤', '✿', '❀', '·', '×'];
function bdSheetBieuTuong(b, k) {
  var ov = crmMoSheet('<div style="font-size:17px;font-weight:800;margin:0 2px 4px">Biểu tượng</div>' +
    '<div style="font-size:13px;color:#667085;margin:0 2px 10px">Chạm để chèn vào chỗ con trỏ trong chữ ' + h(bdKenh(k).ten) + '.</div>' +
    /* v691 (Codex #614): bảng chèn giữ nguyên emoji ở giao diện mới, vì ❤️ và 🤍 cùng thành một hình
       tim thì người soạn không phân biệt được ký tự sẽ chèn. */
    '<div data-giu-emoji style="display:flex;flex-wrap:wrap;gap:4px">' + BD_BIEU_TUONG.map(function (x) {
      return '<button data-bdchen="' + h(x) + '" style="width:48px;height:48px;border:1px solid #e4e7ec;border-radius:10px;background:#fff;font-size:22px;cursor:pointer">' + h(x) + '</button>';
    }).join('') + '</div>');
  ov.onclick = function (e) {
    var t = e.target.closest('[data-bdchen]');
    if (!t) return;
    ov.remove();
    var x = t.getAttribute('data-bdchen');
    bdThayVung(b, k, function () { return x; });
  };
}

/* Ô chữ trong thẻ xem trước cao vừa đủ chữ (máy tính rộng hơn điện thoại nên số dòng khác). */
function bdCaoChu(b) {
  b.querySelectorAll('[data-bdchu]').forEach(function (t) {
    if (!t.scrollHeight) return;
    t.style.height = 'auto'; t.style.height = (t.scrollHeight + 2) + 'px';
  });
}

/* Máy tính: chạm tên kênh để đổi bài xem trước, không vẽ lại cả màn (giữ chữ đang gõ). */
function bdChonXem(b, k) {
  BD.xemK = k;
  b.querySelectorAll('[data-bdthe]').forEach(function (el) { el.classList.toggle('on', el.getAttribute('data-bdthe') === k); });
  b.querySelectorAll('[data-bdxemk]').forEach(function (el) {
    var on = el.getAttribute('data-bdxemk') === k;
    el.setAttribute('aria-pressed', on); el.style.background = on ? '#E4F9FD' : '#fff'; el.style.borderColor = on ? '#05323C' : '#e4e7ec';
  });
  bdCaoChu(b);
}

/* Hệ thống đang đăng (hoặc sắp đăng ngay): đọc lại bài vài giây một lần để hiện kết quả,
   tối đa 3 phút. Chỉ một vòng đọc cho mỗi lần mở; lượt trả lời muộn sau khi rời bài bị bỏ. */
function bdChoKetQua(bai) {
  var hen = bai.hen_luc ? new Date(String(bai.hen_luc).replace(' ', 'T')) : null;
  return (bai.kenh || []).some(function (x) {
    return x.tt === 'Đang đăng' || (x.tt === 'Đã hẹn giờ' && x.tu && (!hen || hen <= new Date()));
  });
}
function bdTheoDoi(bai) {
  var luot = ++BD.td;
  if (!bdChoKetQua(bai)) { BD.tdLan = 0; return; }
  if ((BD.tdMa !== bai.name)) { BD.tdMa = bai.name; BD.tdLan = 0; }
  if ((BD.tdLan = (BD.tdLan || 0) + 1) > 36) return;
  setTimeout(async function () {
    if (luot !== BD.td || !bdDangMo(bai.name)) return;
    var dl;
    try { dl = await api(BD_P + 'xem', { ma: bai.name }); } catch (e) { return; }
    if (luot !== BD.td) return;
    bdVeLai(dl);
  }, BD.tdCho);
}

async function bdThuLai(k) {
  var kn = bdKenh(k), x = (BD.bai.kenh || []).filter(function (y) { return y.k === k; })[0] || {};
  var hoi = x.loi ? 'Chỉ bấm khi đã mở ' + kn.ten + ' kiểm và chưa thấy bài, để không đăng hai lần.'
    : 'Hệ thống đăng ngay bài này lên ' + kn.ten + '. Đã đăng tay rồi thì bấm Đã đăng thay vì nút này.';
  if (!(await confirmSheet('Để hệ thống đăng lên ' + kn.ten + '?', hoi, 'Đăng lên ' + kn.ten))) return;
  var dl;
  try { dl = await api(BD_P + 'thu_lai', { ma: BD.bai.name, kenh: k }); } catch (e) { return bdLoi(e); }
  toast('Hệ thống đang đăng lên ' + kn.ten + '. Màn tự cập nhật khi xong.', 3500);
  bdVeLai(dl);
}

/* Vẽ lại màn soạn CHỈ khi người dùng vẫn đang ở đúng bài đó: lượt lưu trả lời muộn
   sau khi đã rời màn không được kéo người dùng quay lại bài cũ. */
function bdDangMo(ma) { return !!document.querySelector('[data-bdman="' + ma + '"]'); }
function bdVeLai(dl) { if (!bdDangMo(dl.bai.name)) return; return scrBaiDangSoan(dl.bai.name, dl); }

/* ---------- tự lưu: một hàng đợi, mỗi lần một lượt, gửi kèm số lần lưu đang thấy ---------- */

function bdGop(a, b) {
  Object.keys(b).forEach(function (k) {
    if (k === 'ban') { a.ban = a.ban || {}; Object.keys(b.ban).forEach(function (kk) { a.ban[kk] = Object.assign(a.ban[kk] || {}, b.ban[kk]); }); }
    else a[k] = b[k];
  });
  return a;
}
/* v670 (Codex #577, H8 loại 4 và 8): giá trị người dùng vừa chọn mà máy chủ chưa xác
   nhận (đang chờ hoặc đang gửi). Mọi phép bật tắt, đổi thứ tự, so "có đổi không" đọc
   qua bdGt, không đọc thẳng BD.bai: bấm chọn A rồi B khi lượt lưu A chưa về thì B
   tính từ [A], không từ bản cũ, nên không xoá mất A. Mỗi lần ghi mang một số thứ tự;
   máy chủ xác nhận đúng số đang giữ thì bỏ; lưu hỏng thì giữ (phần sửa được gửi lại);
   xung đột hay mở lại bài thì bỏ hết của bài đó. */
function bdDkGhi(ma, thay) {
  if (!ma) return;
  var d = BD.dk[ma] = BD.dk[ma] || {};
  Object.keys(thay || {}).forEach(function (k) { if (k !== 'ban') d[k] = { v: thay[k], so: ++BD.dkSo }; });
}
function bdGt(k) {
  var b = BD.bai || {}, d = BD.dk[b.name] || {};
  if (d[k]) return d[k].v;
  if (k === 'chu_de') return (b.chu_de || {}).ma || '';
  if (k === 'thu_tu_anh') return (b.anh || []).map(function (a) { return a.ten; });
  return b[k];
}
/* Ảnh theo thứ tự người dùng vừa xếp (kể cả lượt xếp chưa lưu xong). */
function bdAnhDangXep() {
  var anh = (BD.bai && BD.bai.anh) || [], thu = bdGt('thu_tu_anh') || [];
  var theo = {}; anh.forEach(function (a) { theo[a.ten] = a; });
  var ra = thu.filter(function (t) { return theo[t]; }).map(function (t) { return theo[t]; });
  anh.forEach(function (a) { if (thu.indexOf(a.ten) < 0) ra.push(a); });
  return ra;
}
function bdHenLuu(thay) {
  var ma = BD.bai && BD.bai.name;
  if (!ma) return;
  if (BD.thayMa !== ma) { BD.thay = {}; BD.thayMa = ma; }
  BD.thay = bdGop(BD.thay || {}, thay);
  bdDkGhi(ma, thay);
  S.chuaLuu = 'Bài đang lưu dở. Ở lại vài giây để hệ thống lưu xong.';
  var o = document.getElementById('bdLuuChu'); if (o) o.textContent = 'Đang lưu...';
  clearTimeout(BD.cho);
  BD.cho = setTimeout(bdLuuNgay, 800);
}
/* Lưu ngay phần đang chờ. Lượt sau chỉ chạy khi lượt trước xong, để số lần lưu
   gửi lên luôn là số máy chủ vừa trả (không tự báo xung đột với chính mình).
   Phần chờ, mã bài và số lần lưu đi cùng nhau theo TỪNG bài (Codex #572): mở bài B
   sau khi bài A lưu hỏng không được gửi nội dung A dưới mã B hay số lần lưu của B.
   Lưu hỏng: BD.loiMa[mã] = 1 và phần sửa trả lại BD.thay của đúng bài đó (nếu người
   dùng còn ở bài đó). Máy khác vừa sửa: tăng BD.xdLan[mã]; lượt nào của bài đó viết
   TRƯỚC lần xung đột này (người dùng chưa thấy bản mới) bị bỏ, không ghi đè bản mới;
   việc nào đang chờ lưu lúc xung đột xảy ra thì dừng (bdLuuChac).
   Lượt sau của chính bài đó lưu được thì xoá; mở lại bài từ lịch cũng xoá. Kết quả
   của bài A không bao giờ chặn việc trên bài B. */
function bdLuuNgay(veLai) {
  clearTimeout(BD.cho);
  var ma = BD.thayMa || (BD.bai && BD.bai.name);
  var thay = BD.thay; BD.thay = {};
  if ((!thay || !Object.keys(thay).length) && !veLai) return BD.chuoi;
  var xdTruoc = BD.xdLan[ma] || 0, soGui = {}, d0 = BD.dk[ma] || {};
  Object.keys(thay || {}).forEach(function (k) { if (d0[k]) soGui[k] = d0[k].so; });
  var boDk = function () { var d1 = BD.dk[ma]; if (d1) Object.keys(soGui).forEach(function (k) { if (d1[k] && d1[k].so === soGui[k]) delete d1[k]; }); };
  BD.chuoi = BD.chuoi.then(function () {}, function () {}).then(async function () {
    if (!ma) return;
    if ((BD.xdLan[ma] || 0) !== xdTruoc) { boDk(); return; }
    var dl;
    try { dl = await api(BD_P + 'luu', { ma: ma, ban_luu: BD.banMa[ma] != null ? BD.banMa[ma] : BD.ban, thay: JSON.stringify(thay || {}) }); }
    catch (e) {
      BD.loiMa[ma] = 1;
      /* Chỉ giữ lại để lưu lần sau khi người dùng vẫn ở đúng bài này. */
      if (BD.bai && BD.bai.name === ma && (BD.thayMa === ma || !Object.keys(BD.thay || {}).length)) { BD.thay = bdGop(thay || {}, BD.thay || {}); BD.thayMa = ma; }
      var o0 = document.getElementById('bdLuuChu'); if (o0) o0.textContent = 'Chưa lưu được'; bdLoi(e); return;
    }
    if (dl && dl.bai) BD.banMa[ma] = dl.bai.ban_luu;
    delete BD.loiMa[ma];
    boDk();
    if (dl.xung_dot) { BD.xdLan[ma] = (BD.xdLan[ma] || 0) + 1; delete BD.dk[ma]; }
    if (!BD.bai || BD.bai.name !== ma || !bdDangMo(ma)) return;
    if (!Object.keys(BD.thay || {}).length) vgbBoChuaLuu();
    if (dl.xung_dot) { toast('Bài vừa được sửa ở máy khác, đã nạp bản mới nhất.', 4000); BD.thay = {}; vgbBoChuaLuu(); bdVeLai(dl); return; }
    bdNhanBai(dl);
    if (veLai) { bdVeLai(dl); return; }
    var o = document.getElementById('bdLuuChu'); if (o) o.textContent = 'Đã tự lưu ' + (dl.bai.luu_luc || '');
    var k = document.getElementById('bdKiemO'); if (k) k.innerHTML = bdBangKiem(dl.bai.kiem);
    bdVeGoiY(dl.bai);
    var lo = document.getElementById('bdLechO'); if (lo) lo.innerHTML = bdKhoiLech(dl.bai);
    var d = document.getElementById('bdDay'); if (d) d.innerHTML = bdNutDay(dl.bai, dl.duyet);
  });
  return BD.chuoi;
}
/* Việc dựa trên bản đã lưu (Duyệt, Gửi duyệt, AI soạn, thêm hay bỏ ảnh): lưu hết phần
   đang chờ và đợi tới khi hàng lưu THẬT SỰ yên (lượt nào nối thêm trong lúc chờ cũng
   phải xong, Codex #572 vòng 4). Lượt cuối của CHÍNH bài này hỏng, còn phần chưa lưu,
   hoặc có xung đột xảy ra TRONG lúc việc này đang chờ (máy khác vừa sửa, đã nạp bản mới)
   thì dừng; người dùng xem lại bản mới rồi bấm lại là việc mới. Mỗi việc chỉ chạy một lượt (bdMotLan). */
async function bdLuuChac() {
  var ma = BD.bai && BD.bai.name, xdTruoc = BD.xdLan[ma] || 0;
  for (var vong = 0; vong < 50; vong++) {
    var c = bdLuuNgay();
    await c;
    if (c !== BD.chuoi) continue;
    if (BD.loiMa[ma]) break;
    if (BD.thayMa === ma && Object.keys(BD.thay || {}).length) continue;
    break;
  }
  if (!ma || !BD.bai || BD.bai.name !== ma) return false;
  if ((BD.xdLan[ma] || 0) !== xdTruoc) {
    toast('Bài vừa được sửa ở máy khác, đã nạp bản mới. Xem lại rồi bấm lại.', 4500);
    return false;
  }
  if (BD.loiMa[ma] || (BD.thayMa === ma && Object.keys(BD.thay || {}).length)) {
    toast('Phần vừa sửa chưa lưu được nên chưa làm tiếp. Kiểm mạng rồi bấm lại.', 4500);
    return false;
  }
  return true;
}
/* Một việc dựa trên bản đã lưu chạy một lượt: bấm đúp hay bấm việc khác khi việc trước
   chưa xong thì bỏ qua (H8 loại 4). */
async function bdMotLan(viec) {
  if (BD.dangLam) return;
  BD.dangLam = true;
  try { return await viec(); } finally { BD.dangLam = false; }
}
/* Đổi thuộc tính (kiểu bài, kênh, giờ, thứ tự ảnh): lưu ngay rồi vẽ lại cả màn. */
async function bdLuuVeLai(thay) {
  var ma = BD.bai && BD.bai.name;
  if (!ma) return false;
  if (BD.thayMa !== ma) { BD.thay = {}; BD.thayMa = ma; }
  BD.thay = bdGop(BD.thay || {}, thay);
  bdDkGhi(ma, thay);
  return bdLuuNgay(true);
}

/* ---------- ảnh ---------- */

function bdChonAnh() {
  var inp = document.createElement('input');
  inp.type = 'file'; inp.accept = 'image/jpeg,image/png,image/webp'; inp.multiple = true;
  inp.style.display = 'none'; document.body.appendChild(inp);
  inp.onchange = function () { return bdMotLan(bdTaiCacAnh); };
  async function bdTaiCacAnh() {
    var tep = [].slice.call(inp.files || []); inp.remove();
    if (!tep.length) return;
    if (!(await bdLuuChac())) return;
    /* Ảnh thuộc về bài lúc chọn ảnh: mã bài và số lần lưu giữ theo bài đó suốt vòng tải,
       kể cả khi người dùng đã sang bài khác giữa chừng (H8 loại 8). */
    var ma = BD.bai.name, dl = null, loi = 0, daTai = [];
    for (var i = 0; i < tep.length; i++) {
      busy(true);
      try {
        var url = await bdTaiTep(tep[i], ma);
        dl = await api(BD_P + 'them_anh', { ma: ma, ban_luu: BD.banMa[ma] != null ? BD.banMa[ma] : BD.ban, file_url: url });
        daTai.push(url);
        if (dl && dl.bai) BD.banMa[ma] = dl.bai.ban_luu;
        if (dl.xung_dot) { busy(false); toast('Bài vừa được sửa ở máy khác, đã nạp bản mới nhất. Tải lại ảnh còn thiếu.', 4000); return bdVeLai(dl); }
        if (BD.bai && BD.bai.name === ma) bdNhanBai(dl);
      } catch (e) { loi++; bdLoi(e); }
      busy(false);
    }
    if (dl) {
      var baoMo = bdBaoMoTai(dl, daTai);
      toast((loi ? 'Đã tải ' + (tep.length - loi) + '/' + tep.length + ' ảnh' : 'Đã tải ' + tep.length + ' ảnh') + baoMo, baoMo ? 6000 : undefined);
      bdVeLai(dl);
    }
  }
  inp.click();
}
/* v755: ảnh vừa gắn quá nhỏ cho kênh đã chọn thì báo ngay lúc tải, khỏi đợi bảng Kiểm.
   Mức mờ lấy đúng từ máy chủ (cho_kenh[k][i].mo, cùng nguồn với bảng Kiểm), không tự
   tính lại ngưỡng ở đây (Codex #692). Trả { mo: mức nặng nhất, kenh: [tên kênh] }. */
function bdAnhMoTai(dl, url) {
  var ck = (dl && dl.bai && dl.bai.cho_kenh) || {}, mo = 0, kenh = [];
  Object.keys(ck).forEach(function (k) {
    (ck[k] || []).forEach(function (a) {
      if (a.url !== url || !a.mo) return;
      mo = Math.max(mo, a.mo);
      var ten = bdKenh(k).ten;
      if (kenh.indexOf(ten) < 0) kenh.push(ten);
    });
  });
  return { mo: mo, kenh: kenh };
}
/* Báo mờ cho các ảnh vừa tải, tính từ trạng thái CUỐI của bài (dl sau lượt tải cuối):
   thêm ảnh có thể đổi ảnh Story được chọn hay lưới Facebook, nên không gom mức mờ của
   các lượt giữa chừng (Codex #692 vòng 2). */
function bdBaoMoTai(dl, urls) {
  return bdChuAnhMo((urls || []).map(function (u) { return bdAnhMoTai(dl, u); }));
}
/* Câu nối sau "Đã tải N ảnh": rỗng khi mọi ảnh vừa tải đủ cỡ. */
function bdChuAnhMo(ds) {
  var nang = (ds || []).filter(function (x) { return x && x.mo === 2; }), nhe = (ds || []).filter(function (x) { return x && x.mo === 1; });
  var ten = function (l) { var r = []; l.forEach(function (x) { x.kenh.forEach(function (t) { if (r.indexOf(t) < 0) r.push(t); }); }); return r.join(', '); };
  if (nang.length) return '. ' + nang.length + ' ảnh quá nhỏ, sẽ mờ trên ' + ten(nang) + ': xin designer bản rộng từ 1080 px';
  if (nhe.length) return '. ' + nhe.length + ' ảnh hơi nhỏ cho ' + ten(nhe) + ', xem bảng Kiểm';
  return '';
}
async function bdTaiTep(f, ma) {
  var fd = new FormData();
  fd.append('file', f, f.name || ('anh-' + Date.now() + '.jpg'));
  fd.append('is_private', '0');
  fd.append('doctype', 'Vagabond Bai Dang');
  fd.append('docname', ma || BD.bai.name);
  var hd = {};
  hd['X-Frappe-' + 'CSRF-' + 'Token'] = frappe.csrf_token;
  var r = await fetch('/api/method/upload_file', { method: 'POST', headers: hd, body: fd });
  var j = {};
  try { j = await r.json(); } catch (e) { }
  if (!r.ok || !j.message || !j.message.file_url) throw new Error('Chưa tải được ảnh ' + (f.name || '') + '. Ảnh có thể quá nặng; thử ảnh dưới 10 MB.');
  return j.message.file_url;
}
function bdSheetAnh(ten) {
  var anh = bdAnhDangXep(), i = anh.map(function (a) { return a.ten; }).indexOf(ten);
  if (i < 0 || !BD.bai.sua) return;
  var nut = function (attr, chu, phu, dg) {
    return '<button ' + attr + ' style="display:block;width:100%;text-align:left;min-height:52px;border:0;border-top:1px solid #f2f4f7;background:none;font:inherit;padding:8px 2px;cursor:pointer">' +
      '<b style="font-size:15px;color:' + (dg ? '#b42318' : '#101828') + '">' + chu + '</b><div style="font-size:13px;color:#667085">' + phu + '</div></button>';
  };
  var ov = crmMoSheet('<div style="display:flex;gap:12px;align-items:center;margin-bottom:8px"><span style="flex:0 0 64px;height:64px;border-radius:10px;background:#f2f4f7 center/cover url(' + h(anh[i].url) + ')"></span>' +
    '<div><b style="font-size:16px">Ảnh số ' + (i + 1) + '</b><div style="font-size:13px;color:#667085">Khung ' + h(anh[i].khung || 'khác') + ' · ' + anh[i].rong + 'x' + anh[i].cao + '</div></div></div>' +
    (i ? nut('data-bdthu="dau"', 'Đưa lên đầu', 'Thành ảnh số 1: ảnh bìa và quyết định lưới Facebook.') : '') +
    (i ? nut('data-bdthu="-1"', 'Sang trái', 'Đổi chỗ với ảnh số ' + i + '.') : '') +
    (i < anh.length - 1 ? nut('data-bdthu="1"', 'Sang phải', 'Đổi chỗ với ảnh số ' + (i + 2) + '.') : '') +
    nut('data-bdboanh="1"', 'Bỏ ảnh khỏi bài', 'Tệp vẫn còn trên máy chủ, chỉ bỏ khỏi bài này.', 1));
  ov.onclick = async function (e) {
    var t = e.target.closest('[data-bdthu],[data-bdboanh]');
    if (!t) { if (e.target === ov) ov.remove(); return; }
    ov.remove();
    var ds = anh.map(function (a) { return a.ten; });
    if (t.hasAttribute('data-bdboanh')) {
      return bdMotLan(async function () {
        if (!(await bdLuuChac())) return;
        var dl;
        try { dl = await api(BD_P + 'xoa_anh', { ma: BD.bai.name, ban_luu: BD.ban, dong: ten }); } catch (er) { return bdLoi(er); }
        if (dl.xung_dot) toast('Bài vừa được sửa ở máy khác, đã nạp bản mới nhất.', 4000);
        return bdVeLai(dl);
      });
    }
    var v = t.getAttribute('data-bdthu'), j = v === 'dau' ? 0 : i + (+v);
    ds.splice(i, 1); ds.splice(j, 0, ten);
    bdLuuVeLai({ thu_tu_anh: ds });
  };
}

/* ---------- thuộc tính ---------- */

function bdSheetKieu() {
  var ov = crmMoSheet('<div style="font-size:17px;font-weight:800;margin:0 2px 10px">Kiểu bài</div>' +
    [['Bài đăng', 'Bài trên tường của Trang. Một hoặc nhiều ảnh, có chữ. Đăng được cả bốn kênh.'],
      ['Story', 'Ảnh 9:16, mất sau 24 giờ, chỉ Facebook và Instagram. Không có chữ kèm theo; chữ và lời mời in sẵn trên ảnh. Cần sticker (link, bình chọn, nhạc) thì bật Đăng tay để gắn sticker trong bài.']].map(function (x) {
      var on = bdGt('kieu') === x[0];
      return '<button data-bdchonkieu="' + x[0] + '" style="display:block;width:100%;text-align:left;min-height:56px;border:' + (on ? '2px solid #05323C' : '1px solid #e4e7ec') + ';border-radius:14px;background:' + (on ? '#E4F9FD' : '#fff') + ';font:inherit;padding:10px 12px;margin-bottom:8px;cursor:pointer">' +
        '<b style="font-size:15px">' + x[0] + (on ? ' ✓' : '') + '</b><div style="font-size:13px;color:#667085;line-height:1.45">' + x[1] + '</div></button>';
    }).join(''));
  ov.onclick = function (e) {
    var t = e.target.closest('[data-bdchonkieu]');
    if (!t) { if (e.target === ov) ov.remove(); return; }
    ov.remove();
    if (t.getAttribute('data-bdchonkieu') !== bdGt('kieu')) bdLuuVeLai({ kieu: t.getAttribute('data-bdchonkieu') });
  };
}
function bdSheetKenh() {
  var story = bdGt('kieu') === 'Story', chon = (bdGt('kenh_chon') || []).slice(), dsK = bdKenhBai(BD.bai);
  var ve = function () {
    return '<div style="font-size:17px;font-weight:800;margin:0 2px 4px">Đăng lên kênh' + (BD.bai && BD.bai.hieu === 'sonneto' ? ' Sonneto' : '') + '</div>' +
      '<div style="font-size:13px;color:#667085;margin:0 2px 10px">Bật kênh nào thì bài có bản xem trước và chữ riêng cho kênh đó.' + (BD.bai && BD.bai.hieu === 'sonneto' ? ' Sonneto chưa có Zalo OA và Google Business Profile.' : '') + '</div>' +
      dsK.map(function (x) {
        var duoc = !story || x.k === 'fb' || x.k === 'ig', bat = chon.indexOf(x.k) >= 0;
        /* Cả dòng là nút bật tắt (cao từ 52 điểm), công tắc chỉ để nhìn trạng thái. */
        return '<button type="button" role="switch" aria-checked="' + bat + '"' + (duoc ? ' data-bdbatkenh="' + x.k + '"' : ' disabled') +
          ' style="display:flex;gap:10px;align-items:center;width:100%;min-height:52px;padding:10px 0;border:0;border-top:1px solid #f2f4f7;background:none;font:inherit;text-align:left;cursor:pointer;opacity:' + (duoc ? 1 : .45) + '">' + bdAvatar(x.k, 32) +
          '<span style="flex:1;min-width:0"><b style="font-size:15px">' + x.ten + '</b><span style="display:block;font-size:13px;color:#667085;line-height:1.4">' + (duoc ? x.giai : x.ten + ' không có Story.') + '</span></span>' +
          (duoc ? bdCongTac(bat) : '') + '</button>';
      }).join('') + '<button class="btn" data-bdxongkenh="1" style="margin:12px 0 0">Xong</button>';
  };
  var ov = crmMoSheet('<div id="bdKenhSh">' + ve() + '</div>');
  ov.onclick = function (e) {
    var t;
    if ((t = e.target.closest('[data-bdbatkenh]'))) {
      var k = t.getAttribute('data-bdbatkenh');
      chon = chon.indexOf(k) >= 0 ? chon.filter(function (x) { return x !== k; }) : chon.concat([k]);
      ov.querySelector('#bdKenhSh').innerHTML = ve();
      return;
    }
    if (e.target.closest('[data-bdxongkenh]') || e.target === ov) {
      ov.remove();
      var cu = (bdGt('kenh_chon') || []).join(','), moi = dsK.filter(function (x) { return chon.indexOf(x.k) >= 0; }).map(function (x) { return x.k; });
      if (moi.join(',') !== cu) bdLuuVeLai({ kenh_chon: moi });
    }
  };
}

/* Chọn giờ: ngày trên, ô giờ dưới. Ô đỏ là kênh đó đã có bài trong 2 giờ, ghi rõ
   trùng bài nào; chạm vẫn được (máy chủ nhắc lại ở bảng Kiểm). Ô kênh đã có bài ĐÚNG
   giờ đó thì khoá (máy chủ cũng chặn Duyệt). Giờ vàng có sao. */
bdSheetGio.luot = 0;
async function bdSheetGio(ngay) {
  await bdLuuNgay();
  var dl;
  try { dl = await api(BD_P + 'gio_trong', { ma: BD.bai.name, ngay: ngay || '' }); } catch (e) { return bdLoi(e); }
  var chon = { ngay: dl.chon, gio: (BD.bai.hen_luc || '').slice(0, 10) === dl.chon ? dl.gio : '' };
  var ve = function () {
    return '<div style="font-size:17px;font-weight:800;margin:0 2px 10px">Lúc đăng</div>' +
      '<div style="display:flex;gap:4px;margin-bottom:12px">' + (dl.ngay || []).map(function (n) {
        var on = n === chon.ngay;
        return '<button data-bdsgngay="' + n + '" style="flex:1;min-width:0;min-height:60px;border-radius:12px;font:inherit;border:' + (on ? 0 : '1px solid #e4e7ec') +
          ';background:' + (on ? '#05323C' : '#fff') + ';color:' + (on ? '#fff' : '#101828') + '"><div style="font-size:13px;font-weight:700;opacity:.8">' + bdThu(n) + '</div>' +
          '<div style="font-size:17px;font-weight:800">' + n.slice(8, 10) + '</div></button>';
      }).join('') + '</div>' +
      '<div style="display:grid;grid-template-columns:repeat(3,1fr);gap:8px">' + (dl.khung || []).map(function (x) {
        var on = x.gio === chon.gio, ban = !!x.trung, tat = x.qua || !!x.da_co;
        return '<button data-bdsggio="' + x.gio + '"' + (tat ? ' disabled' : '') + ' style="min-height:56px;border-radius:12px;font:inherit;padding:4px;opacity:' + (x.qua ? .35 : x.da_co ? .6 : 1) + ';' +
          'border:' + (on ? '2px solid #05323C' : ban ? '1px dashed #fda29b' : '1px solid #e4e7ec') + ';background:' + (on ? '#E4F9FD' : ban ? '#fef3f2' : '#fff') + '">' +
          '<div style="font-size:16px;font-weight:800;color:' + (ban ? '#b42318' : '#101828') + '">' + x.gio + (x.vang ? ' ★' : '') + '</div>' +
          (x.qua ? '<div style="font-size:13px;color:#667085">Đã qua</div>' : x.da_co ? '<div style="font-size:13px;color:#b42318;line-height:1.2">' + h(x.da_co) + ' đã có bài giờ này</div>' : ban ? '<div style="font-size:13px;color:#b42318;line-height:1.2">Trùng ' + h(x.trung) + '</div>' : (x.vang ? '<div style="font-size:13px;color:#0B7C93">Giờ vàng</div>' : '')) + '</button>';
      }).join('') + '</div>' +
      '<div style="font-size:13px;color:#667085;margin:10px 2px;line-height:1.45">★ Giờ vàng: khung Marketing đặt sẵn. Đỏ: kênh đó đã có bài trong vòng 2 giờ, đăng sát nhau dễ làm bài trước bị chìm. Ô mờ: kênh đó đã có bài đúng giờ này, không chọn được.</div>' +
      '<div style="display:flex;gap:8px"><button class="btn gh" data-bdsgngaykhi="1" style="margin:0;flex:1;min-height:48px;font-size:15px">Ngay khi duyệt</button>' +
      '<button class="btn" data-bdsgok="1"' + (chon.gio ? '' : ' disabled') + ' style="margin:0;flex:1.3;min-height:48px;font-size:15px">' + (chon.gio ? 'Chọn ' + chon.gio + ' · ' + bdNgayChu(chon.ngay) : 'Chọn một ô giờ') + '</button></div>';
  };
  var ov = crmMoSheet('<div id="bdGioSh">' + ve() + '</div>');
  ov.onclick = async function (e) {
    var t;
    if ((t = e.target.closest('[data-bdsgngay]'))) {
      var n = t.getAttribute('data-bdsgngay'), luot = ++bdSheetGio.luot;
      try { var d2 = await api(BD_P + 'gio_trong', { ma: BD.bai.name, ngay: n }); } catch (er) { return bdLoi(er); }
      /* Chạm ngày khác trước khi lượt này trả về: lượt cũ không được vẽ đè ô giờ của ngày mới. */
      if (luot !== bdSheetGio.luot) return;
      dl.khung = d2.khung;
      chon.ngay = n; chon.gio = '';
      ov.querySelector('#bdGioSh').innerHTML = ve(); return;
    }
    if ((t = e.target.closest('[data-bdsggio]'))) { chon.gio = t.getAttribute('data-bdsggio'); ov.querySelector('#bdGioSh').innerHTML = ve(); return; }
    if (e.target.closest('[data-bdsgngaykhi]')) { ov.remove(); return bdLuuVeLai({ hen_luc: '' }); }
    if (e.target.closest('[data-bdsgok]') && chon.gio) { ov.remove(); return bdLuuVeLai({ hen_luc: chon.ngay + ' ' + chon.gio }); }
    if (e.target === ov) ov.remove();
  };
}

/* ---------- AI soạn chữ ---------- */

async function bdSoanAi(kenh) {
  var y = document.getElementById('bdY');
  if (y && !y.value.trim()) { y.focus(); return toast('Ghi vài dòng ý chính trước: món, dịp, có ưu đãi không.', 3500); }
  if (!(await bdLuuChac())) return;
  var coChu = kenh ? ((BD.bai.ban || {})[kenh] || {}).chu : Object.keys(BD.bai.ban || {}).some(function (k) { return (BD.bai.ban[k] || {}).chu; });
  if (coChu && !(await confirmSheet('Soạn lại chữ?', 'Chữ đang có của ' + (kenh ? bdKenh(kenh).ten : 'các kênh') + ' sẽ được thay bằng chữ AI mới soạn.', 'Soạn lại'))) return;
  busy(true);
  var dl;
  try { dl = await api(BD_P + 'soan_ai', { ma: BD.bai.name, ban_luu: BD.ban, kenh: kenh || '' }); }
  catch (e) { busy(false); return bdLoi(e); }
  busy(false);
  if (dl.xung_dot) toast('Bài vừa được sửa ở máy khác, đã nạp bản mới nhất. Bấm soạn lại nếu cần.', 4000);
  bdVeLai(dl);
}
/* v774 B (Marketing chê AI viết chán, không đổi được; anh chọn 10/12/2026): sửa chữ MỘT kênh
   theo góp ý trên bản đang có, gợi ý ba câu mở bài, hoặc soạn lại từ đầu. */
var BD_GOP_Y = [['ngan', 'Ngắn lại'], ['dai', 'Dài hơn'], ['chuyen', 'Kể chuyện hơn'], ['gan', 'Gần gũi hơn'], ['it_icon', 'Bớt biểu tượng']];
function bdSheetSuaAi(k) {
  var kn = bdKenh(k), co = !!(((BD.bai.ban || {})[k] || {}).chu), chon = [];
  var nut = function (attr, chu, phu, chinh) {
    return '<button ' + attr + ' class="btn' + (chinh ? '' : ' gh') + '" style="margin:8px 0 0;min-height:48px;font-size:15px;display:block;width:100%;text-align:left;padding:8px 14px">' + chu +
      '<span style="display:block;font-size:13px;font-weight:500;color:' + (chinh ? '#05323C' : '#667085') + ';margin-top:2px;line-height:1.4">' + phu + '</span></button>';
  };
  var ov = crmMoSheet('<div style="font-size:17px;font-weight:800;margin:0 2px 4px">Sửa chữ ' + h(kn.ten) + ' bằng AI</div>' +
    (co ? '<div style="font-size:13px;color:#667085;margin:0 2px 10px;line-height:1.45">Chạm góp ý nhanh hoặc gõ điều chưa ưng. AI sửa trên chữ đang có, giữ đúng thông tin bán hàng.</div>' +
      '<div style="display:flex;gap:6px;flex-wrap:wrap">' + BD_GOP_Y.map(function (x) {
        return '<button data-bdgopy="' + x[0] + '" aria-pressed="false" style="min-height:44px;border:1px solid #e4e7ec;border-radius:999px;background:#fff;font:inherit;font-size:14px;font-weight:700;padding:0 14px;cursor:pointer;color:#101828">' + x[1] + '</button>';
      }).join('') + '</div>' +
      '<textarea id="bdGopY" rows="3" maxlength="600" placeholder="Ví dụ: mở bằng chuyện quế Trà My, bỏ câu về giao hàng, giọng vui hơn." style="display:block;width:100%;box-sizing:border-box;margin-top:10px;border:1px solid #e4e7ec;border-radius:12px;padding:10px 12px;font:inherit;font-size:15px;line-height:1.5;resize:vertical"></textarea>' +
      nut('data-bdsuagop="1"', '✨ Sửa theo góp ý', 'Thay chữ ' + h(kn.ten) + ' bằng bản AI vừa sửa.', true) +
      nut('data-bdmobai="1"', '💡 Gợi ý 3 câu mở bài', 'Chọn một câu để thay đoạn mở đầu, phần còn lại giữ nguyên.')
      : '<div style="font-size:13px;color:#667085;margin:0 2px 6px;line-height:1.45">Kênh ' + h(kn.ten) + ' chưa có chữ. Soạn từ đầu trước, rồi mới sửa theo góp ý.</div>') +
    nut('data-bdsoanmoi="1"', '↻ Soạn lại từ đầu', 'AI viết lại cả chữ ' + h(kn.ten) + ' từ nội dung gốc.'));
  ov.onclick = function (e) {
    var t;
    if (e.target === ov) return ov.remove();
    if ((t = e.target.closest('[data-bdgopy]'))) {
      var g = t.getAttribute('data-bdgopy'), i = chon.indexOf(g), on = i < 0;
      if (on) chon.push(g); else chon.splice(i, 1);
      t.setAttribute('aria-pressed', on ? 'true' : 'false');
      t.style.background = on ? '#E4F9FD' : '#fff'; t.style.borderColor = on ? '#05323C' : '#e4e7ec';
      return;
    }
    if (e.target.closest('[data-bdsoanmoi]')) { ov.remove(); return bdMotLan(function () { return bdSoanAi(k); }); }
    if (e.target.closest('[data-bdmobai]')) { ov.remove(); return bdMotLan(function () { return bdMoBai(k); }); }
    if (e.target.closest('[data-bdsuagop]')) {
      var o = ov.querySelector('#bdGopY'), gy = o ? String(o.value || '').trim() : '';
      if (!chon.length && !gy) { if (o) o.focus(); return toast('Chạm một góp ý nhanh hoặc gõ điều chưa ưng trước.', 3000); }
      ov.remove();
      return bdMotLan(function () { return bdSuaGopY(k, chon.slice(), gy); });
    }
  };
}
async function bdSuaGopY(k, nhanh, gopY) {
  if (!(await bdLuuChac())) return;
  busy(true);
  var dl;
  try { dl = await api(BD_P + 'viet_lai_ai', { ma: BD.bai.name, ban_luu: BD.ban, kenh: k, nhanh: JSON.stringify(nhanh), gop_y: gopY, kieu: 'sua' }); }
  catch (e) { busy(false); return bdLoi(e); }
  busy(false);
  if (dl.xung_dot) toast('Bài vừa được sửa ở máy khác, đã nạp bản mới nhất. Sửa lại nếu cần.', 4000);
  else toast('Đã sửa chữ ' + bdKenh(k).ten + ' theo góp ý.', 2500);
  BD.xemK = k;
  bdVeLai(dl);
}
async function bdMoBai(k) {
  if (!(await bdLuuChac())) return;
  busy(true);
  var dl;
  try { dl = await api(BD_P + 'viet_lai_ai', { ma: BD.bai.name, ban_luu: BD.ban, kenh: k, kieu: 'mo_bai' }); }
  catch (e) { busy(false); return bdLoi(e); }
  busy(false);
  var mo = (dl && dl.mo) || [];
  if (!mo.length) return toast('AI chưa gợi ý được câu mở. Thử lại sau ít phút.', 3500);
  var ov = crmMoSheet('<div style="font-size:17px;font-weight:800;margin:0 2px 4px">Chọn câu mở bài ' + h(bdKenh(k).ten) + '</div>' +
    '<div style="font-size:13px;color:#667085;margin:0 2px 10px;line-height:1.45">Câu chọn thay đoạn mở đầu hiện tại, phần còn lại giữ nguyên.</div>' +
    mo.map(function (c, i) {
      return '<button data-bdchonmo="' + i + '" style="display:block;width:100%;text-align:left;min-height:56px;border:1px solid #e4e7ec;border-radius:14px;background:#fff;font:inherit;font-size:15px;line-height:1.5;color:#101828;padding:10px 12px;margin-bottom:8px;cursor:pointer;white-space:pre-wrap">' + h(c) + '</button>';
    }).join('') +
    '<button data-bdgiumo="1" class="btn gh" style="margin:4px 0 0;min-height:44px">Giữ câu mở cũ</button>');
  ov.onclick = function (e) {
    var t;
    if (e.target === ov || e.target.closest('[data-bdgiumo]')) return ov.remove();
    if ((t = e.target.closest('[data-bdchonmo]'))) {
      var c = mo[+t.getAttribute('data-bdchonmo')];
      ov.remove();
      return bdMotLan(function () { return bdDungMoBai(k, c); });
    }
  };
}
async function bdDungMoBai(k, mo) {
  if (!(await bdLuuChac())) return;
  busy(true);
  var dl;
  try { dl = await api(BD_P + 'dung_mo_bai', { ma: BD.bai.name, ban_luu: BD.ban, kenh: k, mo: mo }); }
  catch (e) { busy(false); return bdLoi(e); }
  busy(false);
  if (dl.xung_dot) toast('Bài vừa được sửa ở máy khác, đã nạp bản mới nhất. Chọn lại câu mở nếu cần.', 4000);
  BD.xemK = k;
  bdVeLai(dl);
}
/* v774 C: Marketing tự sửa giọng văn AI của thương hiệu (trước đây nằm trong mã nguồn). */
async function bdSheetGiong() {
  if (!(await bdLuuChac())) return;
  var dl;
  busy(true);
  try { dl = await api(BD_P + 'giong_ai', { hieu: (BD.bai && BD.bai.hieu) || '' }); }
  catch (e) { busy(false); return bdLoi(e); }
  busy(false);
  var sua = !!dl.sua;
  var ov = crmMoSheet('<div style="font-size:17px;font-weight:800;margin:0 2px 4px">Giọng văn AI ' + h(dl.ten_hieu) + '</div>' +
    '<div style="font-size:13px;color:#667085;margin:0 2px 8px;line-height:1.45">AI đọc phần này mỗi lần soạn chữ: cách xưng hô, nhịp câu, điều nên và không nên viết. ' +
    (dl.rieng ? 'Đang dùng bản Marketing đã sửa.' : 'Đang dùng giọng mặc định của tiệm.') + ' Luật không bịa giá, ưu đãi, trích dẫn luôn đứng trước và không sửa ở đây.</div>' +
    '<textarea id="bdGiongChu" rows="14"' + (sua ? '' : ' readonly') + ' maxlength="' + (dl.tran || 30000) + '" placeholder="Viết giọng văn cho AI: xưng hô, độ dài, cách mở bài, chữ nên tránh." style="display:block;width:100%;box-sizing:border-box;border:1px solid #e4e7ec;border-radius:12px;padding:10px 12px;font:inherit;font-size:14px;line-height:1.5;resize:vertical">' + h(dl.chu || '') + '</textarea>' +
    (sua ? '<button data-bdluugiong="1" class="btn" style="margin:10px 0 0;min-height:48px">Lưu giọng văn</button>' +
      (dl.rieng ? '<button data-bdgiongmd="1" class="btn gh" style="margin:8px 0 0;min-height:44px">Về giọng mặc định của tiệm</button>' : '')
      : '<div style="font-size:13px;color:#667085;margin:8px 2px 0">Chỉ Marketing hoặc giám đốc sửa được giọng văn.</div>'));
  ov.onclick = async function (e) {
    if (e.target === ov) return ov.remove();
    var md = !!e.target.closest('[data-bdgiongmd]');
    if (!md && !e.target.closest('[data-bdluugiong]')) return;
    var o = ov.querySelector('#bdGiongChu');
    if (md && !(await confirmSheet('Về giọng mặc định?', 'Bản giọng văn Marketing đã sửa sẽ bỏ, AI viết lại theo giọng mặc định của tiệm.', 'Về mặc định'))) return;
    busy(true);
    try { await api(BD_P + 'luu_giong_ai', { hieu: dl.hieu, chu: o ? o.value : '', mac_dinh: md ? 1 : 0 }); }
    catch (er) { busy(false); return bdLoi(er); }
    busy(false);
    ov.remove();
    toast(md ? 'Đã về giọng mặc định.' : 'Đã lưu giọng văn. Lần soạn sau AI viết theo bản này.', 3000);
  };
}
function bdSuaTheoKiem(viec) {
  if (viec === 'anh') return bdChonAnh();
  if (viec === 'kenh') return bdSheetKenh();
  if (viec === 'gio') return bdSheetGio();
  if (viec === 'han') return bdSheetHan();
  if (viec === 'goc') { var lo = document.getElementById('bdLechO'); if (lo) lo.scrollIntoView({ behavior: 'smooth', block: 'center' }); return; }
  if (viec.indexOf('chu:') === 0) {
    var k = viec.slice(4), the = document.querySelector('[data-bdthe="' + k + '"]');
    if (the) { the.scrollIntoView({ behavior: 'smooth', inline: 'center', block: 'nearest' }); var o = the.querySelector('textarea'); if (o) setTimeout(function () { o.focus(); }, 300); }
  }
}

/* ---------- chép, đăng tay ---------- */

function bdChuKenh(k) {
  var ban = (BD.bai.ban || {})[k] || {};
  return k === 'zl' && ban.tieu_de ? ban.tieu_de + '\n\n' + (ban.chu || '') : (ban.chu || '');
}
async function bdChepChu(chu) {
  try { await navigator.clipboard.writeText(chu); return true; }
  catch (e) {
    var t = document.createElement('textarea'); t.value = chu; t.style.position = 'fixed'; t.style.opacity = '0';
    document.body.appendChild(t); t.select();
    var ok = false; try { ok = document.execCommand('copy'); } catch (e2) { }
    t.remove(); return ok;
  }
}
async function bdChep(k) {
  var chu = bdChuKenh(k);
  if (!chu) return toast('Kênh này chưa có chữ.');
  toast((await bdChepChu(chu)) ? 'Đã chép chữ ' + bdKenh(k).ten + '. Dán vào ô viết bài.' : 'Máy không cho chép tự động; giữ ngón tay trên chữ để chép.', 3500);
}
/* Ảnh cho một kênh đúng khung: ảnh đúng khung dùng nguyên tệp, ảnh lệch khung cắt giữa. */
async function bdTepKenh(k) {
  var ds = (BD.bai.cho_kenh || {})[k] || [], ra = [];
  for (var i = 0; i < ds.length; i++) {
    var a = ds[i], r = await fetch(a.url), blob = await r.blob(), ten = 'vagabond-' + k + '-' + (i + 1) + '.jpg';
    if (a.cat) blob = await bdCatKhung(blob, a.khung);
    ra.push(new File([blob], ten, { type: blob.type || 'image/jpeg' }));
  }
  return ra;
}
function bdCatKhung(blob, khung) {
  return new Promise(function (ok) {
    var img = new Image(), url = URL.createObjectURL(blob);
    img.onload = function () {
      var p = String(khung).split(':'), ty = (+p[0]) / (+p[1]), w = img.naturalWidth, hh = img.naturalHeight, cw = w, ch = hh;
      if (w / hh > ty) cw = Math.round(hh * ty); else ch = Math.round(w / ty);
      var c = document.createElement('canvas'); c.width = cw; c.height = ch;
      c.getContext('2d').drawImage(img, (w - cw) / 2, (hh - ch) / 2, cw, ch, 0, 0, cw, ch);
      URL.revokeObjectURL(url);
      c.toBlob(function (b) { ok(b || blob); }, 'image/jpeg', 0.92);
    };
    img.onerror = function () { URL.revokeObjectURL(url); ok(blob); };
    img.src = url;
  });
}
async function bdMoTay(k) {
  /* Story không có chữ kèm: chép link cần gắn vào sticker thay cho chữ. */
  var kn = bdKenh(k), story = BD.bai.kieu === 'Story', chu = story ? BD.bai.link_gan || '' : bdChuKenh(k), tep = [], ten = story ? 'link' : 'chữ';
  busy(true);
  try { tep = await bdTepKenh(k); } catch (e) { tep = []; }
  busy(false);
  var daChep = chu ? await bdChepChu(chu) : false;
  /* Điện thoại có bảng Chia sẻ thì đưa thẳng ảnh và chữ sang app; không có thì tải ảnh về máy và mở trang web của kênh. */
  if (tep.length && navigator.canShare && navigator.canShare({ files: tep })) {
    try { await navigator.share(story ? { files: tep } : { files: tep, text: chu }); toast((daChep ? 'Đã chép ' + ten + '. ' : '') + 'Đăng xong quay lại bấm Đã đăng.', 4000); return; }
    catch (e) { if (e && e.name === 'AbortError') return; }
  }
  tep.forEach(function (f) {
    var a = document.createElement('a'); a.href = URL.createObjectURL(f); a.download = f.name;
    document.body.appendChild(a); a.click(); setTimeout(function () { URL.revokeObjectURL(a.href); a.remove(); }, 1500);
  });
  try { window.open(kn.web, '_blank', 'noopener'); } catch (e) { }
  toast((daChep ? 'Đã chép ' + ten : story && !chu ? 'Đã mở ' + kn.ten : 'Chưa chép được ' + ten) + (tep.length ? ', đã lưu ' + tep.length + ' ảnh' : '') + '. Đăng xong quay lại bấm Đã đăng.', 4500);
}
function bdKiemLink(v) { return v && !/^https?:\/\/\S+$/i.test(v) ? 'Link phải bắt đầu bằng https:// và không có dấu cách.' : ''; }
/* Đã đăng: hỏi link bài ngay trong hộp xác nhận (không bắt buộc); kênh đã đăng mà chưa
   có link thì có nút Thêm link để dán sau. */
async function bdDaDang(k) {
  var kn = bdKenh(k);
  var link = await hoiChu('Đã đăng ' + kn.ten + '?', 'Chỉ bấm khi bài đã hiện trên ' + kn.ten + '. Dán link bài để mở lại sau (không bắt buộc).', '',
    { kieu: 'url', goi_y: 'https://...', nut: 'Đã đăng ' + kn.ten, kiem: bdKiemLink });
  if (link === null) return;
  var dl;
  try { dl = await api(BD_P + 'da_dang', { ma: BD.bai.name, kenh: k, link: link }); } catch (e) { return bdLoi(e); }
  toast('Đã ghi ' + kn.ten + ' đã đăng');
  bdVeLai(dl);
}
async function bdThemLink(k) {
  var kn = bdKenh(k);
  var link = await hoiChu('Link bài ' + kn.ten, 'Dán link bài đã đăng để mở lại sau.', '', { kieu: 'url', goi_y: 'https://...', nut: 'Lưu link', bat_buoc: true, kiem: bdKiemLink });
  if (!link) return;
  var dl;
  try { dl = await api(BD_P + 'da_dang', { ma: BD.bai.name, kenh: k, link: link }); } catch (e) { return bdLoi(e); }
  toast('Đã lưu link ' + kn.ten);
  bdVeLai(dl);
}

/* ---------- nút đáy, huỷ ---------- */

async function bdBamDay(e) {
  var t, dl;
  if (e.target.closest('[data-bddunglai]')) return bdDungLai(BD.bai.name, BD.bai.han);
  if ((t = e.target.closest('[data-bdduyet]'))) {
    if (!(await bdLuuChac())) return;
    try { dl = await api(BD_P + 'duyet', { ma: BD.bai.name, ban_luu: BD.ban }); } catch (er) { return bdLoi(er); }
    if (dl.can_doc_nhac && dl.can_doc_nhac.length) {
      if (!(await confirmSheet('Duyệt dù còn ' + dl.can_doc_nhac.length + ' điều cần để ý?', dl.can_doc_nhac.join('\n'), 'Vẫn duyệt'))) return bdVeLai(dl);
      try { dl = await api(BD_P + 'duyet', { ma: BD.bai.name, ban_luu: dl.bai.ban_luu, da_doc_nhac: 1 }); } catch (er) { return bdLoi(er); }
    }
    if (dl.xung_dot) { toast('Bài vừa được sửa ở máy khác, đã nạp bản mới. Xem lại rồi bấm Duyệt.', 4500); return bdVeLai(dl); }
    var tuK = (dl.bai.kenh || []).filter(function (x) { return x.tu; }).length, tayK = (dl.bai.kenh || []).length - tuK;
    toast(dl.bai.hen_luc && dl.bai.trang_thai === 'Đã hẹn giờ' ? 'Đã duyệt, hẹn ' + bdLucChu(dl.bai.hen_luc) + (tuK ? '. Tới giờ hệ thống tự đăng ' + tuK + ' kênh.' : '') :
      tuK ? 'Đã duyệt. Hệ thống đang đăng ' + tuK + ' kênh' + (tayK ? ', còn ' + tayK + ' kênh đăng tay bên dưới.' : '.') : 'Đã duyệt. Đăng tay từng kênh bên dưới.', 4000);
    return bdVeLai(dl);
  }
  if ((t = e.target.closest('[data-bddangngay]'))) {
    var soKenh = (bdGt('kenh_chon') || []).length;
    if (!(await confirmSheet('Đăng ngay ' + soKenh + ' kênh?', 'Bỏ giờ hẹn ' + bdLucChu(BD.bai.hen_luc) + (+bdGt('dang_tay') && bdGt('kieu') === 'Story' ? '. Story này đăng tay để gắn sticker nên các kênh chuyển sang Chờ đăng tay.' : '. Kênh đã nối hệ thống đăng ngay; kênh chưa nối chuyển sang Chờ đăng tay.'), 'Đăng ngay ' + soKenh + ' kênh'))) return;
    if (!(await bdLuuChac())) return;
    try { dl = await api(BD_P + 'duyet', { ma: BD.bai.name, ban_luu: BD.ban, dang_ngay: 1 }); } catch (er) { return bdLoi(er); }
    if (dl.can_doc_nhac && dl.can_doc_nhac.length) {
      if (!(await confirmSheet('Đăng dù còn ' + dl.can_doc_nhac.length + ' điều cần để ý?', dl.can_doc_nhac.join('\n'), 'Vẫn đăng ngay'))) return bdVeLai(dl);
      try { dl = await api(BD_P + 'duyet', { ma: BD.bai.name, ban_luu: dl.bai.ban_luu, da_doc_nhac: 1, dang_ngay: 1 }); } catch (er) { return bdLoi(er); }
    }
    if (dl.xung_dot) { toast('Bài vừa được sửa ở máy khác, đã nạp bản mới. Xem lại rồi bấm Đăng ngay.', 4500); return bdVeLai(dl); }
    var tuN = (dl.bai.kenh || []).filter(function (x) { return x.tu; }).length, tayN = (dl.bai.kenh || []).length - tuN;
    toast(tuN ? 'Hệ thống đang đăng ' + tuN + ' kênh' + (tayN ? ', còn ' + tayN + ' kênh đăng tay bên dưới.' : '.') : 'Đã duyệt. Đăng tay từng kênh bên dưới.', 4000);
    return bdVeLai(dl);
  }
  if ((t = e.target.closest('[data-bdgui]'))) {
    if (!(await bdLuuChac())) return;
    try { dl = await api(BD_P + 'gui_duyet', { ma: BD.bai.name, ban_luu: BD.ban }); } catch (er) { return bdLoi(er); }
    if (dl.xung_dot) { toast('Bài vừa được sửa ở máy khác, đã nạp bản mới.', 4000); return bdVeLai(dl); }
    toast('Đã gửi Marketing duyệt'); return bdVeLai(dl);
  }
  if ((t = e.target.closest('[data-bdgdok]'))) {
    if (!(await confirmSheet('Đồng ý nội dung bài này?', 'Bài về Nháp để Marketing thêm ảnh, chọn giờ rồi duyệt đăng. Nhóm Zalo Marketing nhận tin.', 'Đồng ý nội dung'))) return;
    if (!(await bdLuuChac())) return;
    try { dl = await api(BD_P + 'gd_dong_y', { ma: BD.bai.name, ban_luu: BD.ban }); } catch (er) { return bdLoi(er); }
    if (dl.xung_dot) { toast('Bài vừa được sửa ở máy khác, đã nạp bản mới.', 4000); return bdVeLai(dl); }
    toast('Đã đồng ý nội dung, Marketing nhận tin trên Zalo'); return bdVeLai(dl);
  }
  if ((t = e.target.closest('[data-bdgdtra]'))) {
    var lyDo = await promptSheet('Trả lại bài: góp ý cho Marketing', 'Ví dụ: đoạn đầu dài quá, thêm nguồn gốc Ruby Chocolate, bỏ hashtag thứ ba.');
    if (lyDo == null) return;
    if (!lyDo) return toast('Ghi góp ý để Marketing biết cần sửa gì.');
    if (!(await bdLuuChac())) return;
    try { dl = await api(BD_P + 'gd_tra_lai', { ma: BD.bai.name, ban_luu: BD.ban, ly_do: lyDo }); } catch (er) { return bdLoi(er); }
    if (dl.xung_dot) { toast('Bài vừa được sửa ở máy khác, đã nạp bản mới.', 4000); return bdVeLai(dl); }
    toast('Đã trả lại, Marketing nhận góp ý trên Zalo'); return bdVeLai(dl);
  }
  if ((t = e.target.closest('[data-bdtrave]'))) {
    if (!(await confirmSheet('Trả về nháp để sửa?', 'Bài thôi hẹn giờ và các kênh thôi chờ đăng. Sửa xong Marketing phải duyệt lại.', 'Trả về nháp'))) return;
    try { dl = await api(BD_P + 'tra_ve', { ma: BD.bai.name }); } catch (er) { return bdLoi(er); }
    return bdVeLai(dl);
  }
}
async function bdHuy() {
  if (!(await confirmSheet('Huỷ bài này?', 'Bài không lên kênh nào và rời khỏi lịch. Bài huỷ vẫn tra được trên Desk.', 'Huỷ bài', true))) return;
  await bdLuuNgay();
  try { await api(BD_P + 'huy', { ma: BD.bai.name }); } catch (e) { return bdLoi(e); }
  vgbBoChuaLuu(); BD.bai = null;
  toast('Đã huỷ bài');
  back();
}

/* ================= v949 Brief thiết kế (anh Việt 22/12/2026) =================

   Phần đầu của app Marketing: giao việc cho designer trong app thay nhắn lắt nhắt qua
   Zalo. Ba màn: danh sách (scrBrief), form giao hoặc sửa yêu cầu (scrBrfSoan, bản nháp tự
   lưu ở 48), và màn theo dõi một brief (scrBrfXem): xem từng bản, chạm ảnh để ghim góp ý,
   nộp bản, trả lại, duyệt. Quyền và bước do máy chủ quyết (brief_thiet_ke.quyen), màn chỉ
   vẽ nút theo quyen máy chủ trả về. */

var BRF_P = 'vagabond.brief_thiet_ke.';
var BRF = { cai: null, tt: 'mo', loai: '', han: '', tim: '', trang: 1, kq: null, f: null, d: null, xem: null, nop: null };
var brfKhoiPhuc = null;
var BRF_MAU = { 'Chờ nhận': 'n', 'Đang làm': 'w', 'Chờ duyệt': 'w', 'Cần sửa': 'r', 'Chờ giám đốc': 'w', 'Đã duyệt': 'g', 'Đã huỷ': 'n' };
var BRF_LOAI = [
  { k: 'Mạng xã hội', ic: '📱', giai: 'Ảnh bài đăng, story, banner. Marketing duyệt là xong.' },
  { k: 'Bao bì', ic: '📦', giai: 'Hộp, túi, tem. Marketing, giám đốc duyệt mẫu; Thu mua duyệt giá in.' },
  { k: 'Video', ic: '▶️', giai: 'Reels, TikTok, video ngang. Người quay nhận link tham khảo, nhạc và từng cảnh cần quay.' },
  { k: 'In ấn', ic: '🖨️', giai: 'Menu, poster, standee, thiệp. Marketing duyệt mẫu; Thu mua duyệt giá in.' }
];
var BRF_O = ['ten', 'muc_dich', 'chu_bat_buoc', 'luu_y', 'dai', 'rong', 'cao', 'co_khac', 'chat_lieu', 'thoi_luong', 'don_khach'];
var BRF_THU = ['CN', 'T2', 'T3', 'T4', 'T5', 'T6', 'T7'];
var BRF_NHAN_TEP = '.jpg,.jpeg,.png,.webp,.gif,.pdf,.ai,.psd,.svg,.zip,image/*,application/pdf';

/* Địa chỉ /brief-thiet-ke?mo=<mã> từ tin Zalo: mở thẳng đúng brief. THUẦN. */
function brfMoTuDiaChi(tim, duong) {
  if (String(duong || '').replace(/\/+$/, '') !== '/brief-thiet-ke') return '';
  var mo = '';
  try { mo = new URLSearchParams(String(tim || '')).get('mo') || ''; } catch (e) { return ''; }
  mo = String(mo).trim();
  return /^[A-Za-z0-9-]{3,40}$/.test(mo) ? mo : '';
}
var BRF_MO = '';
try { BRF_MO = brfMoTuDiaChi(location.search, location.pathname); } catch (eBrfMo) { BRF_MO = ''; }

/* 'T4 23/12'. THUẦN. */
function brfNgay(iso) {
  var p = String(iso || '').slice(0, 10).split('-');
  if (p.length < 3) return '';
  var d = new Date(Date.UTC(+p[0], (+p[1] || 1) - 1, +p[2] || 1));
  return BRF_THU[d.getUTCDay()] + ' ' + p[2] + '/' + p[1];
}
/* Cộng ngày trên chuỗi ISO, không qua múi giờ máy. THUẦN. */
function brfCong(iso, n) {
  var p = String(iso).split('-'), d = new Date(Date.UTC(+p[0], +p[1] - 1, +p[2] + n));
  return d.toISOString().slice(0, 10);
}
function brfIcon(loai) {
  for (var i = 0; i < BRF_LOAI.length; i++) if (BRF_LOAI[i].k === loai) return BRF_LOAI[i].ic;
  return '🎨';
}
/* Tệp của một bản (vong 0 là ảnh mẫu của brief). THUẦN. */
function brfTepCua(d, vong) { return (d.tep || []).filter(function (t) { return +t.vong === +vong && t.loai !== 'Bản gốc'; }); }
/* Tệp gốc nộp thêm sau khi duyệt bản này, để đăng (v1314). THUẦN. */
function brfGocCua(d, vong) { return (d.tep || []).filter(function (t) { return +t.vong === +vong && t.loai === 'Bản gốc'; }); }
function brfTenGoc(loai) { return loai === 'Video' ? 'Video gốc để đăng' : 'Ảnh gốc để đăng'; }
/* Góp ý cần xem khi đứng ở một bản: góp ý ghi cho bản đó, và góp ý của các bản trước mà
   tới lúc nộp bản này còn mở hoặc vừa được sửa trong bản này. THUẦN. */
function brfGopYCua(d, vong) {
  return (d.gop_y || []).filter(function (g) {
    if (+g.vong === +vong) return true;
    return +g.vong < +vong && (!+g.sua_vong || +g.sua_vong >= +vong);
  });
}
/* Ghim nằm trên ảnh nào của bản đang xem: góp ý bản trước đặt lên ảnh cùng thứ tự. THUẦN. */
function brfGhimAnh(d, vong) {
  var ra = {}, anh = brfTepCua(d, vong).filter(function (t) { return t.anh; });
  brfGopYCua(d, vong).forEach(function (g) {
    if (!g.tep) return;
    var i = brfTepCua(d, g.vong).filter(function (t) { return t.anh; }).map(function (t) { return t.ma; }).indexOf(g.tep);
    if (i < 0 || !anh[i]) return;
    (ra[anh[i].ma] = ra[anh[i].ma] || []).push(g);
  });
  return ra;
}
function brfSoMo(d) { return (d.gop_y || []).filter(function (g) { return !+g.sua_vong; }).length; }
/* Bước đang đứng cho thanh tiến độ. Đã sang đặt in thì hiện các bước in. THUẦN. */
function brfBuoc(d) {
  if (d.dat_in) return { ds: [{ ten: 'Thiết kế' }, { ten: 'Báo giá', loi: d.dat_in.tt === 'Chờ báo giá' && !!d.dat_in.ly_do }, { ten: 'Duyệt giá' }, { ten: 'Đặt in' }], o: DIN_BUOC[d.dat_in.tt] || 0 };
  var ds = [{ ten: 'Nhận việc' }, { ten: d.loai === 'Video' ? 'Quay, dựng' : 'Thiết kế', loi: d.trang_thai === 'Cần sửa' }, { ten: 'Marketing duyệt' }];
  if (d.can_gd) ds.push({ ten: 'Giám đốc duyệt' });
  var o = { 'Chờ nhận': 0, 'Đang làm': 1, 'Cần sửa': 1, 'Chờ duyệt': 2, 'Chờ giám đốc': 3, 'Đã duyệt': ds.length }[d.trang_thai];
  return { ds: ds, o: o == null ? 0 : o };
}
function brfLoaiIn(loai) { return loai === 'Bao bì' || loai === 'In ấn'; }
/* Ô còn thiếu trên form, cùng luật với brief_thiet_ke.thieu ở máy chủ (máy chủ kiểm lại). THUẦN. */
function brfThieu(f, homNay) {
  var so = function (v) { return parseFloat(String(v == null ? '' : v).replace(',', '.')) > 0; }, co = function (v) { return !!String(v || '').trim(); };
  if (!f.loai) return ['Cần làm gì'];
  var ra = [];
  if (!co(f.ten)) ra.push('Tên việc');
  if ((f.loai === 'Mạng xã hội' || f.loai === 'Video') && !(f.co || []).length) ra.push(f.loai === 'Video' ? 'Khổ video' : 'Đăng ở đâu');
  if (f.loai === 'Bao bì' && !(so(f.dai) && so(f.rong) && so(f.cao))) ra.push('Dài, Rộng, Cao của hộp');
  if (f.loai === 'In ấn' && !co(f.co_khac)) ra.push('Khổ cần in');
  if (f.loai === 'In ấn' && !f.dung_cho) ra.push('In cho ai');
  if (f.co_file && brfLoaiIn(f.loai) && !(f.tep || []).length) ra.push('File in');
  if (f.loai !== 'Video' && !co(f.chu_bat_buoc)) ra.push('Chữ bắt buộc có');
  if (!f.han) ra.push('Cần xong trước');
  else if (f.han < homNay && f.han !== f.han_cu) ra.push('Cần xong trước (ngày đã qua)');
  if (!f.nguoi_lam) ra.push('Giao cho');
  return ra;
}

function brfCss() {
  if (document.getElementById('brfCss')) return;
  var s = document.createElement('style'); s.id = 'brfCss';
  s.textContent = '.brf-n{font-size:13px;font-weight:700;color:#4b5563;margin:16px 0 6px}.brf-n:first-child{margin-top:0}.brf-n span{font-weight:400;color:#5a6070}' +
    '.brf-c{display:flex;flex-direction:row;flex-wrap:wrap;gap:8px}' +
    '.brf-g{font-size:13px;color:#5a6070;line-height:1.5;margin-top:6px}' +
    '.brf-d{display:flex;flex-direction:row;gap:12px;align-items:center;min-height:44px;padding:12px 0;border-bottom:1px solid #eef0f4;cursor:pointer}.brf-d:last-child{border-bottom:0}' +
    '.brf-i{width:60px;height:60px;border-radius:12px;flex:none;object-fit:cover;background:#eef4f6;display:flex;align-items:center;justify-content:center;font-size:26px;overflow:hidden}' +
    '.brf-i img{width:100%;height:100%;object-fit:cover;display:block}' +
    '.brf-t{font-size:15px;font-weight:700;line-height:1.35;overflow-wrap:anywhere}.brf-p{font-size:13px;color:#5a6070;line-height:1.45;margin-top:4px}' +
    '.brf-a{position:relative;border-radius:14px;overflow:hidden;background:#eef0f4;margin-top:10px}.brf-a img{width:100%;display:block}.brf-a.ghim{cursor:crosshair}' +
    '.brf-v{width:100%;max-height:46vh;display:block;background:#121619;border-radius:14px;margin-top:10px}' +
    '.brf-gh{position:absolute;width:44px;height:44px;margin:-22px 0 0 -22px;padding:0;border:0;background:transparent;display:flex;align-items:center;justify-content:center;cursor:pointer}' +
    '.brf-s{flex:none;width:28px;height:28px;border-radius:14px;background:#c0262b;border:2px solid #fff;color:#fff;font-weight:700;font-size:13px;display:flex;align-items:center;justify-content:center;box-sizing:border-box}' +
    '.brf-s.ok{background:#0f7a43}' +
    '.brf-r{display:flex;flex-direction:row;gap:10px;align-items:flex-start;padding:10px 0;border-bottom:1px solid #eef0f4}.brf-r:last-child{border-bottom:0}' +
    '.brf-r .nd{flex:1;min-width:0;font-size:15px;line-height:1.45;overflow-wrap:anywhere;white-space:pre-line}' +
    '.vb .btn.brf-nho{min-height:44px;width:auto!important;flex:none;margin:0;padding:0 16px;font-size:14px}' +
    /* Chữ trạng thái đậm hơn .st chung để đọc rõ (tương phản từ 4,5). */
    '.st.brf-tt{font-size:13px;margin:0}.st.brf-tt.w{color:#8a5200}.st.brf-tt.g{color:#0b6b36}.st.brf-tt.r{color:#a82626}.st.brf-tt.n{color:#4b5563}' +
    '.brf-tep{display:flex;flex-direction:row;align-items:center;gap:10px;min-height:44px;padding:6px 0;font-size:14px;overflow-wrap:anywhere}' +
    '.brf-f{display:flex;flex-direction:row;gap:10px}.brf-f .btn{flex:1;margin:0;padding-left:8px;padding-right:8px}' +
    '.brf-m{position:relative;width:76px;height:76px}.brf-m .brf-i{width:76px;height:76px}.brf-m button{position:absolute;right:-8px;top:-8px;width:44px;height:44px;border:0;background:transparent;padding:0;display:flex;align-items:flex-start;justify-content:flex-end;cursor:pointer}' +
    '.brf-m button span{width:24px;height:24px;border-radius:12px;background:#121619;color:#fff;font-size:15px;line-height:1;display:flex;align-items:center;justify-content:center}' +
    '.brf-o{display:flex;flex-direction:row;align-items:center;gap:10px;min-height:48px;padding:8px 12px;border:1.5px solid #d7dce5;border-radius:11px;cursor:pointer;background:#fff}';
  s.textContent += '.din-g{border:1.5px solid #e3e7ee;border-radius:14px;padding:12px;margin-top:10px}.din-n{font-size:14px;line-height:1.5;border-radius:10px;padding:9px 12px;margin:8px 0 0;background:#f2f7f8;color:#33505a;overflow-wrap:anywhere}' +
    '.din-n.w{background:#fff6e5;color:#7a4d00}.din-n.r{background:#fef2f2;color:#7f1d1d}';
  document.head.appendChild(s);
}
function brfTai(tieuDe, chu) { return frame(tieuDe, '<div class="emp"><div class="e1">⏳</div><div class="e2">' + h(chu) + '</div></div>'); }
function brfLoi(tieuDe, e, lai) {
  var b = frame(tieuDe, '<div class="emp"><div class="e1">⚠️</div><div class="e2">' + h(errMsg(e)) + '</div><button class="btn gh" id="brfLai" style="margin-top:12px;min-height:48px">Thử lại</button></div>');
  b.querySelector('#brfLai').onclick = lai;
}
async function brfCai() {
  if (!BRF.cai) BRF.cai = await api('vagabond.brief_thiet_ke.cai_dat', {});
  return BRF.cai;
}
function brfNut(b, id, fn) { var o = document.getElementById(id); if (o) o.onclick = fn; }

/* ---------------- danh sách ---------------- */
function brfCongCu(kq) {
  var tt = [['mo', 'Đang mở'], ['qua_han', 'Quá hạn'], ['Chờ nhận', 'Chờ nhận'], ['Đang làm', 'Đang làm'], ['Chờ duyệt', 'Chờ duyệt'], ['Cần sửa', 'Cần sửa'],
    ['Chờ giám đốc', 'Chờ giám đốc'], ['Chờ báo giá', 'Chờ báo giá in'], ['Chờ duyệt giá', 'Chờ duyệt giá'], ['Đã duyệt giá', 'Đã duyệt giá'], ['Đã đặt in', 'Đã đặt in'], ['Không in', 'Không in'],
    ['Đã duyệt', 'Đã duyệt mẫu'], ['Đã huỷ', 'Đã huỷ']];
  return { ma: 'brf',
    ho: [
      { k: 'tt', nhieu: 1, ds: tt.map(function (x) { return { k: x[0], ten: x[1] }; }), dem: kq.dem_tt, chon: BRF.tt, tatCa: 'Mọi trạng thái', mau: '#0d9488' },
      { k: 'loai', nhieu: 1, ds: BRF_LOAI.map(function (x) { return { k: x.k, ten: x.k }; }), dem: kq.dem_loai, chon: BRF.loai, tatCa: 'Mọi loại' },
      { k: 'han', ds: [{ k: 'tuan_nay', ten: 'Hạn tuần này' }, { k: 'thang_nay', ten: 'Hạn tháng này' }], chon: BRF.han, tatCa: 'Mọi ngày', mau: '#b45309' }
    ],
    tim: { gt: BRF.tim, goiY: 'Tìm tên việc, người làm' } };
}
function brfDong(r) {
  var han = r.han ? (r.trang_thai === 'Đã duyệt' || r.trang_thai === 'Đã huỷ' ? '' : 'Hạn ' + brfNgay(r.han)) : '';
  return '<div class="brf-d" role="button" tabindex="0" data-phim="1" data-brf="' + h(r.name) + '">' +
    '<div class="brf-i">' + (r.anh ? '<img src="' + h(r.anh) + '" alt="" loading="lazy">' : brfIcon(r.loai)) + '</div>' +
    '<div style="flex:1;min-width:0"><div class="brf-t">' + h(r.ten) + '</div>' +
    '<div class="brf-c" style="gap:6px;margin-top:6px">' +
    '<span class="st brf-tt ' + ((r.in_tt ? DIN_MAU[r.in_tt] : BRF_MAU[r.trang_thai]) || 'n') + '">' + h(r.in_tt || r.trang_thai) + '</span>' +
    (r.qua_han ? '<span class="st brf-tt r">Quá hạn ' + r.qua_han + ' ngày</span>' : '') + '</div>' +
    '<div class="brf-p">' + h([r.loai, r.kenh, r.vong ? 'bản ' + r.vong : '', han].filter(Boolean).join(' · ')) + '</div>' +
    '<div class="brf-p" style="margin-top:0">' + h((r.giu ? 'Đang ở: ' + r.giu + ' · ' : '') + (r.ten_lam || '') + ' làm') + '</div></div></div>';
}
async function scrBrief() {
  if (BRF_MO) {
    var mo = BRF_MO; BRF_MO = '';
    return go(function () { return scrBrfXem(mo); });
  }
  var tieu = 'Brief thiết kế', con = vgbManNay(scrBrief), kq;
  brfCss();
  brfTai(tieu, 'Đang đọc brief...');
  try { kq = await api('vagabond.brief_thiet_ke.danh_sach', { trang_thai: BRF.tt, loai: BRF.loai, han: BRF.han, tim: BRF.tim, trang: BRF.trang }); }
  catch (e) { if (con()) brfLoi(tieu, e, function () { scrBrief(); }); return; }
  if (!con()) return;
  BRF.kq = kq;
  var cc = brfCongCu(kq), coLoc = BRF.loai || BRF.han || BRF.tim || BRF.tt !== 'mo', trong = !(kq.dem_tt || {}).tat_ca && !BRF.loai && !BRF.han && !BRF.tim;
  var html = dsCongCu(cc) + (kq.ds.length ? '<div class="card" style="padding:2px 14px">' + kq.ds.map(brfDong).join('') + '</div>'
    : '<div class="emp"><div class="e1">🎨</div><div class="e2">' + (trong
      ? (kq.soan ? 'Chưa có brief nào. Bấm Brief mới, điền việc cần thiết kế rồi gửi Designer.' : 'Chưa có brief nào giao cho bạn.')
      : (coLoc ? 'Không có brief khớp bộ lọc. Bấm Mọi trạng thái, Mọi loại, Mọi ngày hoặc xoá ô tìm.' : 'Không còn brief nào đang mở. Bấm Mọi trạng thái để xem brief đã xong.')) + '</div></div>') +
    (kq.trang > 1 || kq.con_nua ? '<div class="brf-f" style="margin-top:10px"><button class="btn gh" id="brfTruoc"' + (kq.trang > 1 ? '' : ' disabled') + '>Trang trước</button>' +
      '<button class="btn gh" id="brfSau"' + (kq.con_nua ? '' : ' disabled') + '>Trang sau</button></div>' : '');
  var b = frame(tieu, html, kq.soan ? { footer: kq.soan_video ? '<div class="brf-f"><button class="btn gh" id="brfMoiVideo">Quay video</button><button class="btn" id="brfMoi">＋ Brief mới</button></div>'
    : '<button class="btn" id="brfMoi" style="margin:0">＋ Brief mới</button>' } : null);
  b.onclick = function (e) {
    var t = e.target.closest('[data-brf]');
    if (t) { var ma = t.getAttribute('data-brf'); go(function () { return scrBrfXem(ma); }); }
  };
  brfNut(b, 'brfMoi', function () { brfMoi(); });
  brfNut(b, 'brfMoiVideo', function () { brfMoi({ loai: 'Video' }); });
  brfNut(b, 'brfTruoc', function () { BRF.trang = Math.max(1, kq.trang - 1); scrBrief(); });
  brfNut(b, 'brfSau', function () { BRF.trang = kq.trang + 1; scrBrief(); });
  dsCongCuNoi(b, cc, function (k, v) {
    if (k === 'tt' || k === 'loai' || k === 'han' || k === 'tim') BRF[k] = v || '';
    BRF.trang = 1;
    scrBrief();
  });
}

/* ---------------- tải tệp gốc ---------------- */
/* Không nén, không cắt: bản thiết kế phải giữ nguyên tệp designer xuất ra. Tệp riêng tư,
   máy chủ gắn vào brief lúc gửi hay nộp. */
async function brfUp(f) {
  function ban() {
    var fd = new FormData();
    fd.append('file', f, f.name || ('anh-' + Date.now() + '.jpg'));
    fd.append('is_private', '1');
    fd.append('folder', 'Home');
    return fetch('/api/method/upload_file', { method: 'POST', credentials: 'same-origin', headers: { 'X-Frappe-CSRF-Token': csrfTok() }, body: fd });
  }
  var r = await ban();
  if (r.status === 400 || r.status === 403) { if (await refreshCsrf()) r = await ban(); }
  var j = {};
  try { j = await r.json(); } catch (e) { }
  if (r.status === 413) throw new Error('Tệp ' + (f.name || '') + ' quá nặng. Đưa lên Drive rồi bấm Dán link.');
  if (!r.ok || !j.message || !j.message.name) throw new Error('Chưa tải được tệp ' + (f.name || '') + '. Kiểm mạng rồi chọn lại; tệp quá nặng thì đưa lên Drive rồi bấm Dán link.');
  return { ma: j.message.name, ten: j.message.file_name || f.name, url: j.message.file_url };
}
function brfLaAnh(ten) { return /\.(jpe?g|png|webp|gif)$/i.test(String(ten || '')); }
/* ---------------- video của brief quay (video_brief.py) ---------------- */
var BRF_VD = { mb: 50, so: 3, khuc: 2 * 1024 * 1024, cho: [1000, 3000, 6000, 10000] };
function brfLaVideo(ten) { return /\.(mp4|mov)$/i.test(String(ten || '')); }
/* 75.4 giây thành '1:15'. THUẦN. */
function brfPhutGiay(s) { s = Math.max(0, Math.floor(+s || 0)); return Math.floor(s / 60) + ':' + ('0' + s % 60).slice(-2); }
/* Góp ý mở đầu bằng phút giây ('0:12 cắt nhanh hơn') thành {giay, moc, chu}; không có thì null. THUẦN. */
function brfMoc(chu) {
  var m = /^\s*(\d{1,3}):([0-5]\d)(?!\d)[\s,.:-]*/.exec(String(chu || ''));
  return m ? { giay: +m[1] * 60 + +m[2], moc: +m[1] + ':' + m[2], chu: String(chu).slice(m[0].length) } : null;
}
/* Câu báo khi video chưa nộp được, '' là nộp được. THUẦN. */
function brfVideoChan(ten, byte, daCo) {
  if (daCo >= BRF_VD.so) return 'Mỗi lần nộp tối đa ' + BRF_VD.so + ' video.';
  if (!byte) return 'Video ' + ten + ' trống. Chọn lại.';
  if (byte > BRF_VD.mb * 1048576) return 'Video ' + ten + ' nặng ' + Math.ceil(byte / 1048576) + ' MB, app nhận tối đa ' + BRF_VD.mb + ' MB. Xuất lại 1080p hoặc bấm Dán link.';
  return '';
}
/* Một lượt gửi: khúc của video, hoặc hỏi máy chủ đã nhận tới đâu (khuc trống). Lỗi mạng ném {mang: 1} để thử lại. */
async function brfVdGui(ma, t, tu, khuc) {
  function ban() {
    var fd = new FormData();
    fd.append('ma', ma); fd.append('khoa', t.khoa); fd.append('vi_tri', String(tu)); fd.append('tong', String(t.f.size));
    if (khuc) fd.append('khuc', khuc, 'khuc.bin');
    return fetch('/api/method/vagabond.brief_thiet_ke.tai_video', { method: 'POST', credentials: 'same-origin', headers: { 'X-Frappe-CSRF-Token': csrfTok() }, body: fd });
  }
  var r, j = {};
  try {
    r = await ban();
    if (r.status === 400 || r.status === 403) { if (await refreshCsrf()) r = await ban(); }
  } catch (e) { throw { mang: 1 }; }
  try { j = await r.json(); } catch (e) { }
  if (r.ok && j.message) return j.message;
  if (r.status >= 500 || r.status === 429 || r.ok) throw { mang: 1 };
  var cau = '';
  try { cau = JSON.parse(JSON.parse(j._server_messages)[0]).message; } catch (e) { }
  throw { cau: cau || 'Chưa tải được video. Chọn lại video.' };
}
function brfVdHien(n) {
  var t = n.tai, o = document.getElementById('brfVdTai');
  if (t && o && BRF.nop === n) { o.textContent = brfVdChu(t); var v = document.getElementById('brfVdVach'); if (v) v.style.width = t.pt + '%'; }
}
function brfVdChu(t) { return t.loi || (t.pt >= 100 ? 'Đang cất video...' : 'Đang tải video ' + t.pt + '%' + (t.lai ? ', mạng yếu, đang gửi lại' : '')); }
/* Gửi lần lượt từng khúc. Rớt mạng thì thử lại vài lần, vẫn hỏng thì dừng để bấm Tải tiếp: máy chủ nhớ đã nhận tới đâu. */
async function brfVdTai(n, xong) {
  var t = n.tai, tu = null, lan = 0, con = function () { return BRF.nop === n && n.tai === t; };
  t.loi = ''; xong();
  while (con()) {
    try {
      var r = tu === null ? await brfVdGui(n.ma, t, 0, null) : await brfVdGui(n.ma, t, tu, t.f.slice(tu, Math.min(t.f.size, tu + BRF_VD.khuc)));
      if (!con()) return;
      lan = 0; t.lai = 0;
      if (r.ma) { n.tep.push({ ma: r.ma, ten: r.ten, url: r.url }); n.tai = null; return brfVdTiep(n, xong); }
      tu = +r.nhan || 0; t.pt = Math.floor(tu / t.f.size * 100); brfVdHien(n);
    } catch (e) {
      if (!con()) return;
      if (e && e.cau) { n.tai = null; toast(e.cau, 6000); return brfVdTiep(n, xong); }
      if (lan >= BRF_VD.cho.length) { t.lai = 0; t.loi = 'Mất mạng, đã tải ' + t.pt + '%. Có mạng thì bấm Tải tiếp.'; return xong(); }
      t.lai = 1; brfVdHien(n);
      await new Promise(function (k) { setTimeout(k, BRF_VD.cho[lan]); });
      lan++; tu = null;
    }
  }
}
function brfVdTiep(n, xong) {
  var f = (n.hang || []).shift();
  if (!f) return xong();
  n.tai = { f: f, pt: 0, khoa: (Date.now().toString(36) + Math.random().toString(36).slice(2, 12) + '000000').slice(0, 20) };
  return brfVdTai(n, xong);
}
function brfVdNhan(n, ds, xong) {
  var co = n.tep.filter(function (t) { return brfLaVideo(t.ten); }).length + (n.tai ? 1 : 0) + (n.hang || []).length;
  n.hang = n.hang || [];
  ds.forEach(function (f) { var c = brfVideoChan(f.name, f.size, co); if (c) return toast(c, 6000); co++; n.hang.push(f); });
  if (!n.tai) brfVdTiep(n, xong);
}
/* Khối video của một bản. Vẽ lại màn thì phát tiếp từ giây đang dừng (BRF.giay). */
function brfHtmlVideo(t, gopY) {
  if (t.da_xoa) return '<div class="din-n">Video này đã tự xoá cho nhẹ app. Cần xem lại thì hỏi người quay bản gốc.</div>';
  return '<video class="brf-v" data-brfvid="' + h(t.ma) + '" controls playsinline preload="metadata" src="' + h(t.url) + '#t=' + ((BRF.giay || {})[t.ma] || 0.1) + '"></video>' +
    '<div class="din-n w" data-brfvidloi="' + h(t.ma) + '" style="display:none">Máy này không phát được video. Bấm Tải về để xem, hoặc nhờ người quay xuất lại MP4 (H.264).</div>' +
    '<div class="brf-c" style="margin-top:10px">' + (gopY ? '<button type="button" class="btn brf-nho" data-brfgiay="' + h(t.ma) + '">Góp ý ở giây đang dừng</button>' : '') +
    '<a class="btn gh brf-nho" href="' + h(t.url) + '" download="' + h(t.ten) + '" style="display:inline-flex;align-items:center;text-decoration:none">Tải về</a></div>';
}
function brfVdO(ma) { return document.querySelector('[data-brfvid="' + ma + '"]'); }
function brfVdNho() {
  BRF.giay = BRF.giay || {};
  Array.prototype.forEach.call(document.querySelectorAll('[data-brfvid]'), function (v) { if (v.currentTime > 0) BRF.giay[v.getAttribute('data-brfvid')] = Math.round(v.currentTime * 10) / 10; });
}
function brfVdNoi() {
  Array.prototype.forEach.call(document.querySelectorAll('[data-brfvid]'), function (v) {
    var hong = function () { var o = document.querySelector('[data-brfvidloi="' + v.getAttribute('data-brfvid') + '"]'); if (o) o.style.display = ''; };
    v.onerror = hong;
    /* Có tiếng mà không có hình: máy không đọc được kiểu nén của video. */
    v.onloadedmetadata = function () { if (!v.videoWidth) hong(); };
  });
}
/* Bấm mốc giây ở góp ý: nhảy tới đúng chỗ. Góp ý của bản trước thì mở lại bản đó. */
function brfVdDen(d, g) {
  var m = brfMoc(g.chu), ds = brfTepCua(d, g.vong).filter(function (t) { return t.video && !t.da_xoa; });
  if (!m) return;
  var t = ds.filter(function (x) { return x.ma === g.tep; })[0] || (g.tep ? null : ds[0]);
  if (!t) return toast('Video bản ' + g.vong + ' không còn trong app.');
  brfVdNho(); BRF.giay[t.ma] = m.giay || 0.1;
  if (BRF.xem !== +g.vong && !brfVdO(t.ma)) { BRF.xem = +g.vong; brfVe(d); }
  var v = brfVdO(t.ma);
  if (!v) return;
  try { v.pause(); v.currentTime = m.giay; } catch (e) { }
  v.scrollIntoView({ block: 'center', behavior: 'smooth' });
}
/* kho: mảng đang giữ tệp ({ma, ten, url}). xong() gọi sau khi thêm xong. nVideo: phần nộp của brief quay, nhận thêm video. */
function brfChonTep(kho, xong, nVideo) {
  var o = document.createElement('input');
  o.type = 'file'; o.multiple = true; o.accept = (nVideo ? 'video/mp4,video/quicktime,.mp4,.mov,' : '') + BRF_NHAN_TEP;
  o.onchange = async function () {
    var ds = Array.prototype.slice.call(o.files || []);
    if (!ds.length) return;
    if (kho.length + ds.length > 10) return toast('Mỗi lần tối đa 10 tệp.');
    if (nVideo) {
      var vd = ds.filter(function (f) { return brfLaVideo(f.name); });
      ds = ds.filter(function (f) { return !brfLaVideo(f.name); });
      if (vd.length) brfVdNhan(nVideo, vd, xong);
      if (!ds.length) return;
    }
    busy(true);
    try { for (var i = 0; i < ds.length; i++) kho.push(await brfUp(ds[i])); }
    catch (e) { toast((e && e.message) || 'Chưa tải được tệp.', 6000); }
    busy(false);
    xong();
  };
  o.click();
}
function brfTepNho(ds, thuoc) {
  return ds.map(function (t, i) {
    return '<div class="brf-m"><div class="brf-i" style="font-size:13px;color:#4b5563">' + (brfLaAnh(t.ten) ? '<img src="' + h(t.url) + '" alt="' + h(t.ten) + '">' : h((String(t.ten || '').split('.').pop() || 'tệp').toUpperCase())) + '</div>' +
      '<button type="button" ' + thuoc + '="' + i + '" aria-label="Bỏ tệp ' + h(t.ten) + '"><span>&times;</span></button></div>';
  }).join('');
}

/* ---------------- form giao việc, sửa yêu cầu ---------------- */
function brfTrang() {
  return { name: '', ban_luu: 0, khoa: Date.now().toString(36) + Math.random().toString(36).slice(2, 10), loai: 'Mạng xã hội', ten: '', muc_dich: '', chu_bat_buoc: '', luu_y: '',
    co: [], dai: '', rong: '', cao: '', co_khac: '', nha_in: '', dung_cho: '', don_khach: '', co_file: 0, chat_lieu: '', thoi_luong: '', han: '', han_cu: '', nguoi_lam: '', tep: [], tu_viec: '', kenh: '', kich_ban: kbvForm(null) };
}
/* san: ô điền sẵn khi viết brief từ một việc của Kế hoạch marketing (v954). */
function brfMoi(san) { BRF.f = Object.assign(brfTrang(), san || {}); go(function () { return scrBrfSoan(''); }); }
/* Ô của form lấy từ brief máy chủ trả về. THUẦN. */
var BRF_GHEP = ['loai', 'han', 'nguoi_lam', 'nha_in', 'dung_cho', 'co', 'kenh', 'kich_ban'].concat(BRF_O);
function brfTu(d) {
  var f = {};
  BRF_GHEP.forEach(function (k) { f[k] = d[k] || ''; });
  ['dai', 'rong', 'cao', 'thoi_luong'].forEach(function (k) { f[k] = d[k] ? String(d[k]).replace('.', ',') : ''; });
  f.co = String(d.co || '').split(',').filter(Boolean);
  f.kich_ban = kbvForm(d.kich_ban);
  return f;
}
function brfSua(d) {
  BRF.f = Object.assign(brfTrang(), brfTu(d), { name: d.name, ban_luu: d.ban_luu, han_cu: d.han, goc: brfTu(d) });
  go(function () { return scrBrfSoan(d.name); });
}
/* Người khác vừa đổi brief trong lúc mình đang sửa (Codex #932): ô mình chưa đụng lấy bản mới,
   ô mình đã gõ giữ nguyên, trả về tên các ô cả hai cùng đổi để người dùng đối chiếu. THUẦN. */
function brfGhep(f, d) {
  var moi = brfTu(d), goc = f.goc || {}, chung = [], chuoi = function (x) { return x == null ? '' : typeof x === 'object' && !Array.isArray(x) ? JSON.stringify(x) : String(x); },
    bang = function (a, b) { return chuoi(a) === chuoi(b); };
  var ten = { loai: 'Cần làm gì', han: 'Cần xong trước', nguoi_lam: 'Giao cho', nha_in: 'Nhà in', co: 'Khổ', ten: 'Tên việc', muc_dich: 'Để làm gì', chu_bat_buoc: 'Chữ bắt buộc có',
    luu_y: 'Lưu ý', dai: 'Dài', rong: 'Rộng', cao: 'Cao', co_khac: 'Khổ cần in', chat_lieu: 'Chất liệu', thoi_luong: 'Thời lượng', dung_cho: 'In cho ai', don_khach: 'Đơn của khách', kenh: 'Kênh đăng', kich_ban: 'Kịch bản quay' };
  BRF_GHEP.forEach(function (k) {
    if (bang(f[k], goc[k])) f[k] = moi[k];
    else if (!bang(moi[k], goc[k]) && !bang(moi[k], f[k])) chung.push(ten[k]);
  });
  f.goc = brfTu(d); f.ban_luu = d.ban_luu; f.han_cu = d.han;
  return chung;
}
function brfDoc() {
  var f = BRF.f; if (!f) return;
  BRF_O.forEach(function (k) { var o = document.getElementById('brf' + k.charAt(0).toUpperCase() + k.slice(1).replace(/_/g, '')); if (o) f[k] = o.value; });
  kbvDoc(f);
}
function brfO(k, nhan, phu, goiY, dong, so) {
  var id = 'brf' + k.charAt(0).toUpperCase() + k.slice(1).replace(/_/g, ''), v = h(BRF.f[k] || '');
  return '<label class="brf-n" for="' + id + '" style="display:block">' + nhan + (phu ? ' <span>' + phu + '</span>' : '') + '</label>' +
    (dong ? '<textarea class="nt" id="' + id + '" rows="' + dong + '" placeholder="' + h(goiY) + '" style="margin:0">' + v + '</textarea>'
      : '<input class="nt" id="' + id + '"' + (so ? ' data-oso="1" inputmode="decimal"' : '') + ' value="' + v + '" placeholder="' + h(goiY) + '" style="margin:0;min-height:48px">');
}
function brfOChon(id, chu, goiY, phu) {
  return '<div class="brf-o" id="' + id + '" role="button" tabindex="0" data-phim="1"><div style="flex:1;min-width:0"><div style="font-size:15px;font-weight:600;color:' + (chu ? '#101828' : '#5a6070') + '">' + h(chu || goiY) + '</div>' +
    (phu ? '<div class="brf-g" style="margin-top:0">' + h(phu) + '</div>' : '') + '</div><span aria-hidden="true" style="color:#5a6070;font-size:20px">&#8250;</span></div>';
}
function scrBrfSoan(ma) {
  ma = ma || '';
  var con = vgbManNay(scrBrfSoan);
  brfCss();
  if (brfKhoiPhuc) { BRF.f = Object.assign(brfTrang(), brfKhoiPhuc); brfKhoiPhuc = null; }
  if (!BRF.f || (BRF.f.name || '') !== ma) {
    if (ma) return go(function () { return scrBrfXem(ma); }, true);
    BRF.f = brfTrang();
  }
  var laVideo = BRF.f.loai === 'Video', tieu = ma ? 'Sửa yêu cầu' : laVideo ? 'Brief quay video' : 'Brief mới';
  if (!BRF.cai) {
    brfTai(tieu, 'Đang đọc danh mục...');
    return brfCai().then(function () { if (con()) scrBrfSoan(ma); }, function (e) { if (con()) brfLoi(tieu, e, function () { scrBrfSoan(ma); }); });
  }
  var f = BRF.f, c = BRF.cai, nguoi = c.nguoi || [], loaiDuoc = BRF_LOAI.filter(function (x) { return !c.loai_tao || c.loai_tao.indexOf(x.k) >= 0; });
  if (!ma && loaiDuoc.length && !loaiDuoc.some(function (x) { return x.k === f.loai; })) f.loai = loaiDuoc[0].k;
  if (laVideo && !ma && !f.san_video) { f.san_video = 1; f.kenh = f.kenh || 'The Vagabond'; if (!f.co.length) f.co = ['v916']; if (!f.thoi_luong) f.thoi_luong = '30'; }
  if (!f.nguoi_lam && !ma) {
    /* Người vừa giao gần nhất (video nhớ riêng); chưa giao ai thì người có chức danh Designer, hoặc quay, dựng video. */
    var vua = laVideo ? c.nguoi_gan_video : c.nguoi_gan, nghe = laVideo ? /video|quay|dựng|editor|film|media/i : /design|thiết kế/i;
    var gan = nguoi.filter(function (x) { return x.user === vua; })[0] || nguoi.filter(function (x) { return nghe.test(x.chuc_danh || ''); })[0];
    if (gan) f.nguoi_lam = gan.user;
  }
  var lam = nguoi.filter(function (x) { return x.user === f.nguoi_lam; })[0], hn = today();
  var chip = function (tt, chu, chon) { return posChipNut(tt, chu, chon, false, '#0d9488'); };
  var kho = (c.kho || []).filter(function (x) { return x.loai === f.loai; });
  var html = '<div class="card" style="padding:14px">' +
    '<div class="brf-n">Cần làm gì</div><div class="brf-c">' + loaiDuoc.map(function (x) { return chip('data-brfloai="' + h(x.k) + '"', x.ic + ' ' + h(x.k), f.loai === x.k); }).join('') + '</div>' +
    '<div class="brf-g">' + h((BRF_LOAI.filter(function (x) { return x.k === f.loai; })[0] || {}).giai || '') + '</div>' +
    (laVideo ? '<div class="brf-n">Quay cho kênh nào</div><div class="brf-c">' + ((c.video || {}).kenh || []).map(function (x) { return chip('data-kbvkenh="' + h(x) + '"', h(x), f.kenh === x); }).join('') + '</div>' : '') +
    brfO('ten', 'Tên việc', '', f.loai === 'Bao bì' ? 'Ví dụ: Hộp bánh Tết 6 món' : laVideo ? 'Ví dụ: Reel cắt khúc cây sô cô la' : 'Ví dụ: Bài Facebook khúc cây Giáng sinh') +
    brfO('muc_dich', 'Để làm gì, cho ai xem', '', laVideo ? 'Ví dụ: người xem thấy lớp bánh giòn, muốn ghé tiệm cuối tuần' : 'Ví dụ: nhắc khách đặt bánh Giáng sinh trước 24/12', 2);
  if (kho.length) {
    html += '<div class="brf-n">' + (f.loai === 'Video' ? 'Khổ video' : 'Đăng ở đâu') + ' <span>(chọn được nhiều, khổ tự điền)</span></div><div class="brf-c">' +
      kho.map(function (x) { return chip('data-brfco="' + x.k + '"', h(x.ten), f.co.indexOf(x.k) >= 0); }).join('') + '</div>' +
      kho.filter(function (x) { return f.co.indexOf(x.k) >= 0; }).map(function (x) { return '<div class="brf-g">' + h(x.ten + ': ' + x.co + ', ' + x.dang) + '</div>'; }).join('');
  }
  if (laVideo) html += brfO('thoi_luong', 'Thời lượng', '(giây, để trống nếu tuỳ người quay)', 'Ví dụ: 30', 0, 1) + '</div>' + kbvSoanVe(f, c) + '<div class="card" style="padding:14px">';
  if (f.loai === 'Bao bì') {
    html += '<div class="brf-n">Kích thước hộp <span>(cm)</span></div><div style="display:flex;flex-direction:row;gap:8px">' + [['dai', 'Dài'], ['rong', 'Rộng'], ['cao', 'Cao']].map(function (x) {
      return '<label style="flex:1;min-width:0;font-size:13px;color:#4b5563">' + x[1] + '<input class="nt" id="brf' + x[0].charAt(0).toUpperCase() + x[0].slice(1) + '" data-oso="1" inputmode="decimal" value="' + h(f[x[0]] || '') + '" style="margin:4px 0 0;min-height:48px;width:100%;box-sizing:border-box"></label>';
    }).join('') + '</div>';
  }
  if (f.loai === 'In ấn') html += brfO('co_khac', 'Khổ cần in', '', 'Ví dụ: A5 dọc, in hai mặt');
  if (brfLoaiIn(f.loai)) {
    var cho = f.dung_cho || (f.loai === 'Bao bì' ? 'Tiệm dùng' : '');
    html += '<div class="brf-n">In cho ai</div><div class="brf-c">' + ['Tiệm dùng', 'In để tặng', 'In cho đơn khách'].map(function (x) { return chip('data-brfcho="' + x + '"', x, cho === x); }).join('') + '</div>' +
      '<div class="brf-g">' + (cho === 'In cho đơn khách' ? 'Tiền in tính vào đơn của khách và lên hoá đơn xuất cho khách.' : cho === 'In để tặng' ? 'Tờ rơi, decal, thiệp đi kèm hộp bánh: ghi thẳng chi phí, không nhập kho. Lịch, túi, ly tặng riêng thì chọn Tiệm dùng.' : 'Hàng in nhập kho như thường. Lịch, túi, ly để tặng riêng cũng chọn ở đây, khi tặng thì lập đơn Hàng tặng.') + '</div>' +
      (cho === 'In cho đơn khách' ? brfO('don_khach', 'Đơn của khách', '(mã đơn hoặc tên khách)', 'Ví dụ: mã đơn event') : '');
    var ni = (c.nha_in || []).filter(function (x) { return x.name === f.nha_in; })[0];
    html += '<div class="brf-n">Nhà in <span>(nếu đã biết)</span></div>' + brfOChon('brfNhaIn', ni ? ni.ten : '', 'Chọn nhà cung cấp') +
      brfO('chat_lieu', 'Chất liệu, số lượng in', '(nếu đã biết)', 'Ví dụ: giấy ivory 300, 1.000 hộp');
  }
  html += brfO('chu_bat_buoc', 'Chữ bắt buộc có', laVideo ? '(nếu có, chép đúng từng chữ)' : '(chép đúng từng chữ)', f.loai === 'Bao bì' ? 'Ví dụ: thành phần, hạn dùng, nơi sản xuất' : 'Ví dụ: Nhận đặt tới hết 23/12. Không có chữ thì ghi Không có chữ', 3) + brfGoiYVe(f) +
    brfO('luu_y', 'Lưu ý', '(nếu có)', laVideo ? 'Không khí, ánh sáng, điều cần tránh' : 'Màu, phong cách, điều cần tránh', 2) +
    (brfLoaiIn(f.loai) && !ma ? '<div class="brf-n">File in</div><div class="brf-c">' + chip('data-brfcofile="0"', 'Cần thiết kế', !f.co_file) + chip('data-brfcofile="1"', 'Đã có file in', !!f.co_file) + '</div>' +
      (f.co_file ? '<div class="brf-g">Bỏ qua bước thiết kế: đính kèm file in bên dưới, gửi là vào thẳng bước duyệt mẫu.</div>' : '') : '') +
    '<div class="brf-n">' + (f.co_file && brfLoaiIn(f.loai) && !ma ? 'File in đính kèm' : 'Ảnh mẫu, ảnh món') + (ma ? ' <span>(thêm vào ảnh đã có)</span>' : '') + '</div><div class="brf-c" style="gap:14px 12px;align-items:center">' + brfTepNho(f.tep, 'data-brfbo') +
    '<button type="button" class="btn gh brf-nho" id="brfThemTep">＋ Thêm ảnh, tệp</button></div>' +
    '</div><div class="card" style="padding:14px">' +
    '<div class="brf-n">Cần xong trước</div><div class="brf-c">' + [[2, '2 ngày nữa'], [4, '4 ngày nữa'], [7, '1 tuần nữa']].map(function (x) {
      var n = brfCong(hn, x[0]); return chip('data-brfhan="' + n + '"', x[1], f.han === n);
    }).join('') + chip('data-brfhan=""', 'Chọn ngày', !!f.han && [2, 4, 7].map(function (n) { return brfCong(hn, n); }).indexOf(f.han) < 0) + '</div>' +
    '<div class="brf-g">' + (f.han ? 'Hạn: <b>' + brfNgay(f.han) + '</b>.' : 'Chưa chọn ngày.') + (brfLoaiIn(f.loai) ? ' Ngày này chưa tính thời gian nhà in làm.' : '') + '</div>' +
    '<div class="brf-n">Giao cho</div>' + brfOChon('brfNguoi', lam ? lam.ten : '', 'Chọn người làm', lam ? [lam.chuc_danh, lam.bo_phan].filter(Boolean).join(' · ') : 'Người được chọn nhận thông báo app và thấy ở Việc cần làm') + '</div>';
  var b = frame(tieu, html, { footer: '<button class="btn" id="brfGui" style="margin:0">' + (ma ? (laVideo ? 'Lưu và báo người quay' : 'Lưu và báo Designer') : laVideo ? 'Gửi người quay' : f.co_file && brfLoaiIn(f.loai) ? 'Gửi duyệt file in' : 'Gửi Designer') + '</button>' });
  var veLai = function () { brfDoc(); scrBrfSoan(ma); };
  b.onclick = function (e) {
    var t;
    if ((t = e.target.closest('[data-brfloai]'))) { brfDoc(); f.loai = t.getAttribute('data-brfloai'); f.co = []; f.san_video = 0; if (!f.nguoi_chon && !ma) f.nguoi_lam = ''; return scrBrfSoan(ma); }
    if (laVideo && kbvBam(e, f, ma)) return;
    if ((t = e.target.closest('[data-brfco]'))) {
      var k = t.getAttribute('data-brfco'), i = f.co.indexOf(k);
      if (i < 0) f.co.push(k); else f.co.splice(i, 1);
      return veLai();
    }
    if ((t = e.target.closest('[data-brfcho]'))) { f.dung_cho = t.getAttribute('data-brfcho'); return veLai(); }
    if ((t = e.target.closest('[data-brfcofile]'))) { f.co_file = +t.getAttribute('data-brfcofile'); return veLai(); }
    if ((t = e.target.closest('[data-brfgy]'))) { brfDoc(); return brfDungChu(ma, brfChuBo(BRF.gy.bo[+t.getAttribute('data-brfgy')])); }
    if ((t = e.target.closest('[data-brfbo]'))) { f.tep.splice(+t.getAttribute('data-brfbo'), 1); return veLai(); }
    if ((t = e.target.closest('[data-brfhan]'))) {
      var n = t.getAttribute('data-brfhan');
      if (n) { f.han = n; return veLai(); }
      brfDoc();
      return hoiNgay(f.han || brfCong(hn, 3), 'Cần xong trước ngày nào').then(function (v) { if (v && BRF.f === f) { f.han = v; if (con()) scrBrfSoan(ma); } });
    }
  };
  b.oninput = brfDoc;
  brfNut(b, 'brfGoiY', function () { brfGoiY(ma); });
  brfNut(b, 'brfKhongChu', function () { brfDoc(); brfDungChu(ma, 'Không có chữ'); });
  brfNut(b, 'brfThemTep', function () { brfDoc(); brfChonTep(f.tep, function () { if (BRF.f === f && con()) veLai(); }); });
  brfNut(b, 'brfNguoi', function () {
    brfDoc();
    sheet('Giao cho', nguoi.map(function (x) { return { value: x.user, label: x.ten, phu: [x.chuc_danh, x.bo_phan].filter(Boolean).join(' · ') }; }), f.nguoi_lam, function (it) { f.nguoi_lam = it.value; f.nguoi_chon = 1; veLai(); }, 'tim');
  });
  brfNut(b, 'brfNhaIn', function () {
    brfDoc();
    sheet('Nhà in', [{ value: '', label: 'Chưa chọn nhà in' }].concat((c.nha_in || []).map(function (x) { return { value: x.name, label: x.ten || x.name, phu: x.nhom || '' }; })), f.nha_in, function (it) { f.nha_in = it.value; veLai(); }, 'tim');
  });
  brfNut(b, 'brfGui', brfGui);
}
/* ---------------- AI gợi ý chữ lên hình (chu_len_hinh.py) ---------------- */
/* Một bộ gợi ý thành chữ của ô: mỗi phần một dòng. THUẦN. */
function brfChuBo(x) { return [x.chinh, x.phu, x.keu_goi].filter(Boolean).join('\n'); }
/* Gợi ý nằm ngoài form (không vào bản nháp tự lưu), gắn với đúng form đang mở qua khoá. */
function brfGoiYVe(f) {
  var g = BRF.gy && BRF.gy.khoa === f.khoa ? BRF.gy : null;
  return '<div class="brf-c" style="margin-top:10px"><button type="button" class="btn gh brf-nho" id="brfGoiY">' + (g ? '✨ Gợi ý khác' : '✨ Gợi ý chữ') + '</button>' +
    '<button type="button" class="btn gh brf-nho" id="brfKhongChu">Không có chữ</button></div>' +
    (g ? g.bo.map(function (x, i) {
      var dung = f.chu_bat_buoc === brfChuBo(x);
      return '<div style="border:1.5px solid ' + (dung ? '#0d9488' : '#d8dde5') + ';border-radius:14px;padding:12px;margin-top:10px"><div style="font-size:18px;font-weight:700;line-height:1.3">' + h(x.chinh) + '</div>' +
        (x.phu ? '<div style="font-size:15px;margin-top:4px">' + h(x.phu) + '</div>' : '') + (x.keu_goi ? '<div style="font-size:14px;font-weight:600;color:#0b6b63;margin-top:4px">' + h(x.keu_goi) + '</div>' : '') +
        '<div style="margin-top:10px"><button type="button" class="btn gh brf-nho" data-brfgy="' + i + '"' + (dung ? ' disabled' : '') + '>' + (dung ? 'Đang dùng' : 'Dùng chữ này') + '</button></div></div>';
    }).join('') + (g.hoi.length ? '<div class="brf-g"><b>Cần bổ sung:</b> ' + h(g.hoi.join(' ')) + ' Ghi vào ô Để làm gì rồi bấm Gợi ý khác.</div>' : '') +
      '<div class="brf-g">Chọn xong vẫn sửa được ở ô trên. Đọc lại giá, ngày trước khi gửi.</div>'
      : '<div class="brf-g">Chưa biết ghi gì thì bấm Gợi ý chữ: AI viết ba bộ chữ từ Tên việc và Để làm gì.</div>');
}
async function brfDungChu(ma, chu) {
  var f = BRF.f, cu = String(f.chu_bat_buoc || '').trim(), g = BRF.gy;
  var cuaMay = !cu || cu === 'Không có chữ' || (g && g.khoa === f.khoa && g.da.indexOf(cu) >= 0);
  if (!cuaMay && cu !== chu && !(await xacNhan('Thay chữ bạn đang ghi bằng chữ này?', 'Thay chữ', 'Thay chữ'))) return;
  if (BRF.f !== f) return;
  f.chu_bat_buoc = chu;
  scrBrfSoan(ma);
}
async function brfGoiY(ma) {
  brfDoc();
  var f = BRF.f, top = S.stack[S.stack.length - 1], cu = BRF.gy && BRF.gy.khoa === f.khoa ? BRF.gy : { da: [], dong: [] }, gui = { loai: f.loai, co: f.co }, r;
  if (String(f.ten || '').trim().length < 4 && String(f.muc_dich || '').trim().length < 8) return toast('Ghi Tên việc hoặc Để làm gì trước, AI viết chữ từ hai ô đó.', 5000);
  if (BRF.dangGoi) return;
  BRF_O.forEach(function (k) { gui[k] = f[k]; });
  if (cu.da.indexOf(String(f.chu_bat_buoc || '').trim()) >= 0) gui.chu_bat_buoc = '';
  BRF.dangGoi = 1; busy(true);
  try { r = await api('vagabond.chu_len_hinh.goi_y', { du_lieu: JSON.stringify(gui), da_co: JSON.stringify(cu.dong) }); }
  catch (e) { BRF.dangGoi = 0; busy(false); return baoTin(errMsg(e)); }
  BRF.dangGoi = 0; busy(false);
  if (BRF.f !== f) return;
  BRF.gy = { khoa: f.khoa, bo: r.bo, hoi: r.hoi || [], da: cu.da.concat(r.bo.map(brfChuBo)), dong: cu.dong.concat(r.bo.map(function (x) { return x.chinh; })).slice(-12) };
  if (S.stack[S.stack.length - 1] === top) { brfDoc(); scrBrfSoan(ma); }
}
async function brfGui() {
  brfDoc();
  var f = BRF.f, thieu = brfThieu(f, today()), top = S.stack[S.stack.length - 1];
  if (thieu.length) return toast('Còn thiếu: ' + thieu.join(', ') + '.', 5000);
  if (BRF.dangGui) return;
  var gui = { loai: f.loai, co: f.co, han: f.han, nha_in: f.nha_in, dung_cho: f.dung_cho, kenh: f.kenh, kich_ban: f.kich_ban }, tep = JSON.stringify(f.tep.map(function (t) { return t.ma; })), d;
  BRF_O.forEach(function (k) { gui[k] = f[k]; });
  /* Cờ đang gửi nằm ngoài form: form được tự lưu nháp, cờ lọt vào nháp thì mở lại không gửi được (Codex #932). */
  BRF.dangGui = 1;
  busy(true);
  try {
    d = f.name ? await api('vagabond.brief_thiet_ke.sua', { ma: f.name, ban_luu: f.ban_luu, du_lieu: JSON.stringify(gui), nguoi_lam: f.nguoi_lam, tep: tep })
      : await api('vagabond.brief_thiet_ke.tao', { du_lieu: JSON.stringify(gui), nguoi_lam: f.nguoi_lam, tep: tep, khoa_tao: f.khoa, tu_viec: f.tu_viec || '', co_file: f.co_file && brfLoaiIn(f.loai) ? 1 : 0 });
  } catch (e) { busy(false); BRF.dangGui = 0; return baoTin(errMsg(e)); }
  busy(false); BRF.dangGui = 0;
  if (BRF.f !== f) return;
  /* Đã rời form trong lúc chờ (nút Quay lại của trình duyệt): giữ kết quả, không dựng hay lùi màn đang xem (Codex #940). */
  var roi = S.stack[S.stack.length - 1] !== top;
  if (d.xung_dot) {
    var chung = brfGhep(f, d);
    if (roi) return toast('Brief vừa đổi ở máy khác nên chưa lưu. Mở lại brief để sửa tiếp.', 5000);
    scrBrfSoan(f.name);
    return baoTin('Người khác vừa đổi brief này nên chưa lưu. Chữ bạn đang sửa vẫn còn' + (chung.length ? '; hai bên cùng đổi: ' + chung.join(', ') + '. Bấm Lưu lần nữa thì lấy bản của bạn.' : ', ô kia đã lấy bản mới. Xem lại rồi bấm Lưu lần nữa.'));
  }
  BRF.f = null;
  var ma = d.name;
  if (BRF.cai && !f.name) BRF.cai[f.loai === 'Video' ? 'nguoi_gan_video' : 'nguoi_gan'] = f.nguoi_lam;
  toast(d.viec_da_co ? 'Việc này đã có brief do ' + d.ten_giao + ' gửi nên không gửi thêm.' : f.name ? 'Đã lưu, ' + (f.loai === 'Video' ? 'người quay' : 'designer') + ' nhận tin ' + (d.cho_thu_hai ? 'sáng thứ Hai.' : 'những ô vừa đổi.') : d.trang_thai === 'Chờ duyệt' ? 'Đã gửi, file in chờ duyệt.' : 'Đã gửi ' + d.ten_lam + (d.cho_thu_hai ? ', máy báo sáng thứ Hai.' : '.'), d.viec_da_co ? 5000 : undefined);
  if (roi) return;
  if (f.name) return back();
  go(function () { return scrBrfXem(ma); }, true);
}

/* ---------------- theo dõi một brief ---------------- */
async function scrBrfXem(ma) {
  var con = vgbManNay(scrBrfXem), d;
  brfCss();
  brfTai('Brief thiết kế', 'Đang mở brief...');
  try { d = await api('vagabond.brief_thiet_ke.chi_tiet', { ma: ma }); }
  catch (e) { if (con()) brfLoi('Brief thiết kế', e, function () { scrBrfXem(ma); }); return; }
  if (!con()) return;
  /* Quay lại đúng brief đang nộp dở thì giữ tệp vừa chọn; brief khác thì bắt đầu trống. */
  if (!BRF.nop || BRF.nop.ma !== ma) BRF.nop = { ma: ma, tep: [], link: '' };
  BRF.xem = null;
  brfVe(d);
}
function brfDongTep(t) {
  var url = t.link || t.url;
  return '<div class="brf-tep"><span aria-hidden="true">' + (t.link ? '🔗' : '📎') + '</span><span style="flex:1;min-width:0">' + h(t.ten || t.link) + '</span>' +
    '<a class="btn gh brf-nho" href="' + h(url) + '" target="_blank" rel="noopener" style="display:inline-flex;align-items:center;text-decoration:none">' + (t.link ? 'Mở link' : 'Mở tệp') + '</a></div>';
}
/* Một tệp gốc: ảnh có hình nhỏ, tải về nguyên gốc; nộp nhầm thì người làm hay Marketing bỏ được. */
function brfHtmlGoc(t, boDuoc) {
  var bo = boDuoc ? '<button type="button" class="btn gh brf-nho" data-brfgocbo="' + h(t.ma) + '" aria-label="Bỏ ' + h(t.ten || 'link') + '">Bỏ</button>' : '';
  if (t.video && !t.da_xoa) return brfHtmlVideo(t, 0) + '<div class="brf-g">App tự xoá video ' + brfNgay(t.xoa) + '. Cần dùng thì bấm Tải về trước ngày đó.</div>' + bo;
  if (t.da_xoa) return brfHtmlVideo(t, 0) + bo;
  return '<div class="brf-tep" style="align-items:flex-start;gap:12px;padding:10px 0">' + (t.anh ? '<img src="' + h(t.url) + '" alt="" loading="lazy" style="width:56px;height:56px;object-fit:cover;border-radius:8px;flex:0 0 56px">' : '<span aria-hidden="true">' + (t.link ? '🔗' : '📎') + '</span>') +
    '<div style="flex:1;min-width:0">' + h(t.ten || t.link) + '<div class="brf-c" style="margin-top:8px"><a class="btn gh brf-nho" href="' + h(t.link || t.url) + '"' + (t.link ? ' target="_blank" rel="noopener"' : ' download="' + h(t.ten) + '"') + ' style="display:inline-flex;align-items:center;text-decoration:none">' + (t.link ? 'Mở link' : 'Tải về') + '</a>' + bo + '</div></div></div>';
}
/* Danh sách tệp gốc: hiện 3 tệp mới nhất, còn lại bấm mới mở (danh sách dài đẩy mất bản đã duyệt). */
function brfHtmlGocDs(d, ds, boDuoc) {
  if (!ds.length) return '';
  var moi = ds.slice().reverse(), mo = BRF.gocMo === d.name, an = moi.length - 3;
  return '<div class="brf-n" style="margin-top:14px">Đã nộp ' + ds.length + ' tệp</div>' + (mo ? moi : moi.slice(0, 3)).map(function (t) { return brfHtmlGoc(t, boDuoc); }).join('') +
    (an > 0 ? '<button type="button" class="btn gh brf-nho" data-brfgocmo="1" aria-expanded="' + (mo ? 'true' : 'false') + '" style="margin-top:8px">' + (mo ? 'Thu gọn' : 'Xem thêm ' + an + ' tệp') + '</button>' : '');
}
function brfHtmlBan(d, v) {
  var ghim = brfGhimAnh(d, v), tep = brfTepCua(d, v), moi = v === +d.vong, choGhim = moi && d.quyen.duyet;
  return tep.map(function (t) {
    if (t.video) return brfHtmlVideo(t, choGhim);
    if (!t.anh) return brfDongTep(t);
    return '<div class="brf-a' + (choGhim ? ' ghim' : '') + '" data-brfanh="' + h(t.ma) + '"><img src="' + h(t.url) + '" alt="' + h(t.ten) + '">' +
      (ghim[t.ma] || []).map(function (g) {
        return '<button type="button" class="brf-gh" data-brfghim="' + h(g.ma) + '" aria-label="Góp ý ' + g.so + '" style="left:' + (+g.x || 0) + '%;top:' + (+g.y || 0) + '%"><span class="brf-s' + (+g.sua_vong ? ' ok' : '') + '">' + g.so + '</span></button>';
      }).join('') + '</div>' + brfDongTep(t);
  }).join('') + (choGhim ? '<div class="brf-g">' + (tep.some(function (t) { return t.anh; }) ? 'Chạm vào ảnh để góp ý đúng chỗ đó.' : tep.some(function (t) { return t.video; }) ? 'Dừng video ở chỗ cần sửa rồi bấm Góp ý ở giây đang dừng.' : d.loai === 'Video' ? 'Bấm Góp ý chung, ghi phút giây trước rồi tới chỗ cần sửa. Ví dụ: 0:12 cắt nhanh hơn.' : 'Bản này không phải ảnh: bấm Góp ý chung để ghi chỗ cần sửa.') + '</div>' : '');
}
function brfHtmlBrief(d) {
  var dong = function (t, v) { return v ? '<div style="display:flex;flex-direction:row;gap:12px;padding:9px 0;border-top:1px solid #eef0f4"><div style="font-size:13px;color:#5a6070;flex:0 0 96px">' + t + '</div><div style="font-size:15px;line-height:1.5;flex:1;min-width:0;white-space:pre-line;overflow-wrap:anywhere">' + h(v) + '</div></div>' : ''; };
  return (d.loai === 'Video' ? kbvXemVe(d) + '<div class="brf-n">Yêu cầu chung</div>' : '') + dong('Loại', d.loai) + dong('Kênh', d.kenh) + dong('Khổ', d.kho_chu) + dong('Đăng ở', d.dang_o) + dong('Chữ bắt buộc có', d.chu_bat_buoc) + dong('Để làm gì', d.muc_dich) + dong('Lưu ý', d.luu_y) +
    dong('Nhà in', d.ten_nha_in) + dong('Chất liệu', d.chat_lieu) + dong('In cho ai', [d.dung_cho, d.don_khach].filter(Boolean).join(': ')) + dong('Người giao', d.ten_giao) + dong('Người làm', d.ten_lam) +
    (brfTepCua(d, 0).length ? '<div class="brf-n">Ảnh mẫu</div>' + brfTepCua(d, 0).map(function (t) { return (t.anh ? '<div class="brf-a"><img src="' + h(t.url) + '" alt="' + h(t.ten) + '"></div>' : '') + brfDongTep(t); }).join('') : '');
}
function brfVe(d) {
  brfVdNho();
  BRF.d = d;
  var q = d.quyen, lam = d.nguoi_lam === S.user, vong = +d.vong || 0, chip = function (tt, chu, chon) { return posChipNut(tt, chu, chon, false, '#0d9488'); };
  /* Mở ra thấy ngay thứ cần xem: có bản thì bản mới nhất, chưa có bản thì đọc brief. */
  var xem = BRF.xem == null ? (vong ? vong : 'brief') : BRF.xem, bc = brfBuoc(d), n = BRF.nop, dangNop = q.nop && ((lam && !q.nhan) || n.mo), ai = d.loai === 'Video' ? 'người quay' : 'designer';
  var gy = xem === 'brief' ? [] : brfGopYCua(d, xem), so = brfSoMo(d);
  var html = '<div class="card" style="padding:14px"><div class="brf-c" style="align-items:center;justify-content:space-between">' +
    '<div class="brf-c" style="gap:6px"><span class="st brf-tt ' + ((d.dat_in ? DIN_MAU[d.dat_in.tt] : BRF_MAU[d.trang_thai]) || 'n') + '">' + h(d.dat_in ? d.dat_in.tt : d.trang_thai) + '</span>' +
    (d.qua_han ? '<span class="st brf-tt r">Quá hạn ' + d.qua_han + ' ngày</span>' : '') + '</div>' +
    '<span style="font-size:14px;color:#4b5563">' + (d.trang_thai === 'Đã duyệt' ? 'Duyệt mẫu ' + brfNgay(d.duyet_luc) : 'Hạn ' + brfNgay(d.han)) + '</span></div>' +
    '<div class="brf-t" style="font-size:17px;margin-top:10px">' + h(d.ten) + '</div>' +
    '<div class="brf-p">' + h((d.giu || (d.dat_in || {}).giu ? 'Đang ở: ' + (d.giu || d.dat_in.giu) + ' · ' : '') + d.ten_lam + ' làm, ' + d.ten_giao + ' giao') + '</div>' +
    (d.trang_thai === 'Đã huỷ' ? '<div class="brf-g">Lý do huỷ: ' + h(d.ly_do_huy) + '</div>' : (d.dat_in || {}).tt === 'Không in' ? '' : '<div style="margin-top:12px">' + veBuoc(bc.ds, bc.o, 'Tiến độ brief') + '</div>') + '</div>';
  if (d.dat_in) html += dinKhoi(d);
  if (d.trang_thai === 'Cần sửa' && (d.ly_do_tra || so)) {
    html += '<div class="card" style="padding:12px 14px;background:#fef2f2;border:1.5px solid #fecaca"><div style="font-size:14px;font-weight:700;color:#991b1b">' + (d.sua_in ? 'Cần sửa mẫu in' : 'Bản ' + vong + ' bị trả lại') + (so ? ', còn ' + so + ' góp ý chưa sửa' : '') + '</div>' +
      (d.ly_do_tra ? '<div style="font-size:14px;color:#7f1d1d;margin-top:4px;line-height:1.5;white-space:pre-line">' + h(d.ly_do_tra) + '</div>' : '') +
      (d.sua_in ? '<div style="font-size:14px;color:#4b5563;margin-top:8px;line-height:1.5">' + (q.sua ? 'Đổi kích thước: bấm Sửa yêu cầu.' : 'Đổi kích thước: nhờ người giao brief.') + ' Đổi file: nộp bản mới.</div>' : '') + '</div>';
  }
  /* Chưa có bản nào của brief video thì người quay cần đọc phiếu quay trước, ô nộp nằm dưới. */
  var oNop = '', nopSau = d.loai === 'Video' && !vong;
  /* Đã duyệt thì cùng ô chọn tệp đó nộp tệp gốc: không ra bản mới, bản đã duyệt giữ nguyên. */
  var goc = brfGocCua(d, vong), nopGoc = q.nop_goc && (lam || goc.length || n.mo), tenGoc = brfTenGoc(d.loai);
  /* Người chỉ xem: bản đã duyệt đứng trước, tệp gốc ở dưới. */
  if (!dangNop && !nopGoc) nopSau = true;
  if (dangNop || nopGoc || goc.length) {
    oNop = '<div class="card" style="padding:14px"><div class="brf-n">' + (dangNop ? 'Bản ' + (vong + 1) : tenGoc) + (lam || !(dangNop || nopGoc) ? '' : ' <span>(nộp giúp ' + ai + ')</span>') + '</div>';
    if (dangNop || nopGoc) oNop +=
      (n.tep.length ? '<div class="brf-c" style="gap:14px 12px;margin:12px 0">' + brfTepNho(n.tep, 'data-brfnbo') + '</div>' : '') +
      (n.link ? '<div class="brf-tep"><span aria-hidden="true">🔗</span><span style="flex:1;min-width:0">' + h(n.link) + '</span><button class="btn gh brf-nho" id="brfBoLink">Bỏ link</button></div>' : '') +
      (n.tai ? '<div class="brf-tep" style="flex-wrap:wrap"><span id="brfVdTai" role="status" style="flex:1 1 180px;min-width:0">' + h(brfVdChu(n.tai)) + '</span>' + (n.tai.loi ? '<button class="btn brf-nho" id="brfVdTiep">Tải tiếp</button>' : '') + '<button class="btn gh brf-nho" id="brfVdThoi">Thôi</button>' +
        '<div style="flex:0 0 100%;height:6px;border-radius:3px;background:#e3e7ee;overflow:hidden"><div id="brfVdVach" style="height:6px;background:#0d9488;width:' + n.tai.pt + '%"></div></div></div>' : '') +
      '<div class="brf-c"><button class="btn gh brf-nho" id="brfNTep">' + (d.loai === 'Video' ? '＋ Chọn video' : '＋ Chọn tệp') + '</button><button class="btn gh brf-nho" id="brfNLink">' + (n.link ? 'Đổi link' : 'Dán link') + '</button></div>' +
      '<div class="brf-g">' + (d.loai === 'Video' ? 'MP4 hoặc MOV, mỗi video tối đa ' + BRF_VD.mb + ' MB. Nặng hơn thì xuất lại 1080p hoặc dán link Drive. ' + (nopGoc ? 'Nộp xong' : 'Duyệt xong') + ' 7 ngày app tự xoá video, nhớ giữ bản gốc.' : 'Tệp gửi nguyên gốc, không nén. Video và tệp nặng thì dán link Drive, Canva.') + '</div>' +
      (nopGoc ? '<div class="brf-g">' + (d.bai_dang ? 'Bài đăng đã tạo trước đó: mở bài để đổi ảnh.' : 'Bản đã duyệt giữ nguyên, không phải duyệt lại.') + '</div>' + (n.tep.length || n.link ? '<button class="btn" id="brfNopGoc" style="margin:12px 0 0"' + (n.tai ? ' disabled' : '') + '>Nộp ' + tenGoc.toLowerCase() + '</button>' : '') : '');
    oNop += brfHtmlGocDs(d, goc, q.nop_goc) + '</div>';
    if (!nopSau) html += oNop;
  }
  html += '<div class="card" style="padding:14px"><div class="brf-c">';
  for (var v = vong; v >= 1; v--) html += chip('data-brfxem="' + v + '"', 'Bản ' + v + (v === vong && vong > 1 ? ' (mới)' : ''), xem === v);
  html += chip('data-brfxem="brief"', 'Xem brief', xem === 'brief') + '</div>' + (xem === 'brief' ? '<div style="margin-top:12px">' + brfHtmlBrief(d) + '</div>' : brfHtmlBan(d, xem) + (d.xoa_video && brfTepCua(d, xem).some(function (t) { return t.video && !t.da_xoa; }) ? '<div class="brf-g">App tự xoá video ' + brfNgay(d.xoa_video) + '. Cần dùng thì bấm Tải về trước ngày đó.</div>' : '')) + '</div>' + (nopSau ? oNop : '');
  if (xem !== 'brief' && (gy.length || q.duyet)) {
    html += '<div class="card" style="padding:14px"><div class="brf-n">Góp ý' + (gy.length ? ' (' + gy.length + ')' : '') + '</div>' +
      (gy.length ? gy.map(function (g) {
        var sua = +g.sua_vong, m = d.loai === 'Video' && brfTepCua(d, g.vong).some(function (t) { return t.video && !t.da_xoa; }) ? brfMoc(g.chu) : null;
        return '<div class="brf-r" id="brfGy_' + h(g.ma) + '"><span class="brf-s' + (sua ? ' ok' : '') + '">' + g.so + '</span><div class="nd">' + (m ? '<button type="button" class="btn gh brf-nho" data-brfden="' + h(g.ma) + '" aria-label="Xem ở ' + m.moc + '" style="margin:0 8px 4px 0;padding:0 12px">▶ ' + m.moc + '</button>' + h(m.chu) : h(g.chu)) +
          '<div class="brf-g" style="margin-top:2px;white-space:normal">' + (sua ? (d.loai === 'Video' ? 'Người quay' : 'Designer') + ' đã sửa ở bản ' + sua : 'Chưa sửa') + (+g.vong !== xem ? ' · góp ý từ bản ' + g.vong : '') + '</div>' +
          (q.danh_dau && xem === vong && (!sua || sua === vong + 1) ? '<button class="btn gh brf-nho" data-brfsua="' + h(g.ma) + '" data-xong="' + (sua ? 0 : 1) + '" style="margin-top:6px">' + (sua ? 'Chưa sửa xong' : 'Đánh dấu đã sửa') + '</button>' : '') + '</div>' +
          (g.xoa ? '<button class="btn gh brf-nho" data-brfxoa="' + h(g.ma) + '" aria-label="Bỏ góp ý ' + g.so + '">Bỏ</button>' : '') + '</div>';
      }).join('') : '<div class="brf-g" style="margin-top:0">Chưa có góp ý.</div>') +
      (q.duyet && xem === vong ? '<button class="btn gh brf-nho" id="brfGyChung" style="margin-top:8px">＋ Góp ý chung</button>' : '') + '</div>';
  }
  var phu = [];
  if (q.nop_goc && !nopGoc) phu.push('<button class="btn gh" id="brfNopGiup" style="margin:0">Nộp ' + tenGoc.toLowerCase() + ' giúp ' + ai + '</button>');
  if (q.nop && !lam && !dangNop) phu.push('<button class="btn gh" id="brfNopGiup" style="margin:0">' + (d.loai === 'Video' ? 'Nộp bản giúp người quay' : 'Nộp bản giúp designer') + '</button>');
  if (q.sua) phu.push('<button class="btn gh" id="brfSuaYc" style="margin:0">Sửa yêu cầu, đổi hạn, đổi người</button>');
  if (q.huy) phu.push('<button class="btn dg" id="brfHuy" style="margin:0">Huỷ brief</button>');
  if (phu.length) html += '<div style="display:flex;flex-direction:column;gap:10px;margin:4px 0 12px">' + phu.join('') + '</div>';
  if ((d.nhat_ky || []).length) {
    html += '<details class="card" style="padding:4px 14px"' + (BRF.nkMo ? ' open' : '') + ' id="brfNk"><summary style="min-height:44px;display:flex;align-items:center;font-size:14px;font-weight:600;cursor:pointer">Nhật ký (' + d.nhat_ky.length + ')</summary>' +
      d.nhat_ky.map(function (x) { return '<div style="font-size:14px;line-height:1.5;padding:8px 0;border-top:1px solid #eef0f4">' + h(x.chu) + '<div class="brf-g" style="margin-top:0">' + h(x.nguoi) + ' · ' + h(String(x.luc).slice(11, 16)) + ' ' + brfNgay(x.luc) + '</div></div>'; }).join('') + '</details>';
  }
  var chan = '';
  if (q.nhan) chan = '<button class="btn" id="brfNhan" style="margin:0">Nhận việc</button>';
  else if (dangNop) chan = '<button class="btn" id="brfNop" style="margin:0"' + ((n.tep.length || n.link) && !n.tai ? '' : ' disabled') + '>Nộp bản ' + (vong + 1) + '</button>';
  else if (q.duyet) chan = '<div class="brf-f"><button class="btn gh" id="brfTra">' + (so ? 'Trả lại ' + so + ' góp ý' : 'Trả lại') + '</button><button class="btn" id="brfDuyet">Duyệt</button></div>';
  else if (q.tao_bai) chan = '<button class="btn" id="brfBai" style="margin:0">' + (d.bai_dang ? 'Mở bài đăng' : 'Tạo bài đăng') + '</button>';
  if (!chan && d.dat_in) chan = dinChan(d);
  var b = frame('Brief thiết kế', html, chan ? { footer: chan } : null);
  brfVdNoi();
  if (d.dat_in) dinNoi(b, d);
  var nk = document.getElementById('brfNk'); if (nk) nk.ontoggle = function () { BRF.nkMo = nk.open; };
  b.onclick = function (e) { brfBam(e, d, xem); };
  brfNut(b, 'brfNhan', function () { brfLam('nhan', { ma: d.name }, 'Đã nhận việc.'); });
  brfNut(b, 'brfNopGiup', function () { n.mo = 1; brfVe(d); });
  brfNut(b, 'brfSuaYc', function () { brfSua(d); });
  var veNop = function () { if (BRF.nop === n && BRF.d && BRF.d.name === d.name && document.getElementById('brfNTep')) brfVe(BRF.d); };
  brfNut(b, 'brfNTep', function () { brfChonTep(n.tep, veNop, d.loai === 'Video' ? n : null); });
  brfNut(b, 'brfVdTiep', function () { brfVdTai(n, veNop); });
  brfNut(b, 'brfVdThoi', function () { n.tai = null; brfVdTiep(n, veNop); });
  brfNut(b, 'brfBoLink', function () { n.link = ''; brfVe(d); });
  brfNut(b, 'brfNLink', async function () {
    var v = await hoiChu(d.loai === 'Video' ? 'Dán link video' : 'Dán link bản thiết kế', 'Link Drive, Canva, Figma. Mở quyền xem cho người có link.', n.link, { goi_y: 'https://', bat_buoc: 1, kiem: function (x) { return /^https?:\/\/[^\s"'<>]{4,}$/i.test(x) ? '' : 'Chép nguyên link bắt đầu bằng https://.'; } });
    if (v && BRF.d === d) { n.link = v; brfVe(d); }
  });
  brfNut(b, 'brfNop', brfNopBan);
  brfNut(b, 'brfNopGoc', brfNopGoc);
  brfNut(b, 'brfGyChung', function () { brfGhiGopY(d, '', null, null); });
  brfNut(b, 'brfTra', brfTraLai);
  brfNut(b, 'brfDuyet', async function () {
    var chuyen = d.chuyen_gd;
    if (!(await confirmSheet('Duyệt bản ' + vong + '?', (so ? 'Còn ' + so + ' góp ý chưa sửa. ' : '') + (chuyen ? 'Bản này chuyển giám đốc duyệt cuối.' : brfLoaiIn(d.loai) ? 'Designer nhận tin, gửi nhà in xin báo giá.' : 'Brief đóng lại, ' + ai + ' nhận tin đã duyệt.'), 'Duyệt bản ' + vong))) return;
    brfLam('duyet', { ma: d.name, ban_luu: d.ban_luu }, chuyen ? 'Đã duyệt, chờ giám đốc duyệt.' : 'Đã duyệt bản ' + vong + '.');
  });
  brfNut(b, 'brfHuy', async function () {
    var v = await hoiChu('Huỷ brief này', (d.loai === 'Video' ? 'Người quay' : 'Designer') + ' thôi làm việc này. Brief và các bản đã nộp vẫn xem lại được.', brfNho('huy', d), { goi_y: 'Lý do huỷ', nhieu_dong: 1, bat_buoc: 1, nut: 'Huỷ brief' });
    if (!v) return;
    brfNho('huy', d, v);
    if (await brfLam('huy', { ma: d.name, ly_do: v }, 'Đã huỷ brief.')) brfNho('huy', d, '');
  });
  brfNut(b, 'brfBai', async function () {
    if (d.bai_dang) return go(function () { return scrBaiDangSoan(d.bai_dang); });
    var r = await brfLam('tao_bai', { ma: d.name }, '');
    if (!r || !r.bai_dang) return;
    if (r.khong_anh) toast('Bản duyệt không có ảnh JPG, PNG nên bài chưa có ảnh. Tải ảnh lên trong bài.', 5000);
    else if (r.du_anh) toast('Bài đã đủ số ảnh, còn ' + r.du_anh + ' ảnh trong brief chưa đưa vào. Muốn dùng thì bỏ bớt ảnh trong bài rồi tải ảnh đó lên.' + (r.bo_anh ? ' Có ' + r.bo_anh + ' ảnh không đọc được.' : ''), 7000);
    else if (r.anh_goc) toast('Bài dùng ' + r.anh_goc + ' ảnh gốc' + (r.bo_anh ? ', ' + r.bo_anh + ' ảnh không đọc được, tải lại trong bài.' : ' để đăng.'), 5000);
    else if (r.bo_anh) toast(r.bo_anh + ' ảnh không đọc được, tải lại trong bài.', 5000);
    go(function () { return scrBaiDangSoan(r.bai_dang); });
  });
}
/* Một đường cho mọi thao tác: gọi máy chủ, vẽ lại bằng bản máy chủ trả về. Trả lời muộn khi
   người dùng đã sang màn hay brief khác thì không vẽ đè. */
async function brfLam(viec, tham, xong, duong) {
  if (BRF.dang) return null;
  var d0 = BRF.d, top = S.stack[S.stack.length - 1], r;
  BRF.dang = 1; busy(true);
  try { r = await api((duong || BRF_P) + viec, tham); }
  catch (e) { BRF.dang = 0; busy(false); baoTin(errMsg(e)); return null; }
  BRF.dang = 0; busy(false);
  if (S.stack[S.stack.length - 1] !== top || BRF.d !== d0) return null;
  if (r.xung_dot) { toast('Brief vừa đổi ở máy khác, đã nạp bản mới. Xem lại rồi bấm tiếp.', 5000); BRF.xem = null; }
  else if (xong) toast(xong);
  brfVe(r);
  return r.xung_dot ? null : r;
}
async function brfBam(e, d, xem) {
  var t;
  if (d.dat_in && dinBam(e, d)) return;
  if (d.loai === 'Video' && kbvBamXem(e, d)) return;
  if ((t = e.target.closest('[data-brfxem]'))) { var k = t.getAttribute('data-brfxem'); BRF.xem = k === 'brief' ? k : +k; return brfVe(d); }
  if ((t = e.target.closest('[data-brfnbo]'))) { BRF.nop.tep.splice(+t.getAttribute('data-brfnbo'), 1); return brfVe(d); }
  if (e.target.closest('[data-brfgocmo]')) { BRF.gocMo = BRF.gocMo === d.name ? '' : d.name; return brfVe(d); }
  if ((t = e.target.closest('[data-brfgocbo]'))) {
    if (!(await confirmSheet('Bỏ tệp này?', 'Tệp bị xoá khỏi brief. Bản đã duyệt giữ nguyên.', 'Bỏ tệp')) || BRF.d !== d) return;
    return brfLam('bo_goc', { ma: d.name, dong: t.getAttribute('data-brfgocbo') }, 'Đã bỏ tệp.');
  }
  if ((t = e.target.closest('[data-brfden]'))) { var gd = (d.gop_y || []).filter(function (g) { return g.ma === t.getAttribute('data-brfden'); })[0]; return gd && brfVdDen(d, gd); }
  if ((t = e.target.closest('[data-brfgiay]'))) {
    var o1 = brfVdO(t.getAttribute('data-brfgiay'));
    if (o1) try { o1.pause(); } catch (e1) { }
    return brfGhiGopY(d, t.getAttribute('data-brfgiay'), null, null, brfPhutGiay(o1 && o1.currentTime) + ' ');
  }
  if ((t = e.target.closest('[data-brfghim]'))) { var o = document.getElementById('brfGy_' + t.getAttribute('data-brfghim')); if (o) o.scrollIntoView({ block: 'center', behavior: 'smooth' }); return; }
  if ((t = e.target.closest('[data-brfsua]'))) return brfLam('danh_dau', { ma: d.name, dong: t.getAttribute('data-brfsua'), xong: t.getAttribute('data-xong') }, '');
  if ((t = e.target.closest('[data-brfxoa]'))) return brfLam('xoa_gop_y', { ma: d.name, dong: t.getAttribute('data-brfxoa') }, 'Đã bỏ góp ý.');
  if ((t = e.target.closest('.brf-a.ghim')) && xem === +d.vong) {
    var r = t.getBoundingClientRect();
    if (!r.width || !r.height) return;
    var tron = function (x) { return Math.round(Math.max(0, Math.min(100, x)) * 10) / 10; };
    return brfGhiGopY(d, t.getAttribute('data-brfanh'), tron((e.clientX - r.left) / r.width * 100), tron((e.clientY - r.top) / r.height * 100));
  }
}
/* Chữ vừa gõ trong hộp hỏi: lượt gửi hỏng hay brief vừa đổi thì mở lại hộp vẫn còn, gửi được mới bỏ. */
function brfNho(viec, d, v) {
  var k = viec + ':' + d.name;
  BRF.nho = BRF.nho || {};
  if (v !== undefined) BRF.nho[k] = v;
  return BRF.nho[k] || '';
}
async function brfGhiGopY(d, tep, x, y, dau) {
  var v = await hoiChu(tep ? 'Góp ý chỗ này' : 'Góp ý chung', '', brfNho('gop_y', d) || dau || '', { viet_tiep: 1, kiem: function (s) { var m = brfMoc(s); return m && !m.chu.trim() ? 'Ghi thêm cần sửa gì ở giây này.' : ''; }, goi_y: d.loai === 'Video' ? 'Ví dụ: 0:12 cắt nhanh hơn' : 'Ví dụ: cho bánh sáng hơn một chút', nhieu_dong: 1, bat_buoc: 1, nut: 'Ghi góp ý' });
  if (!v || BRF.d !== d) return;
  brfNho('gop_y', d, v);
  if (await brfLam('gop_y', { ma: d.name, vong: d.vong, chu: v, tep: tep, x: x, y: y }, '')) brfNho('gop_y', d, '');
}
async function brfTraLai() {
  var d = BRF.d, so = brfSoMo(d);
  var ai = d.loai === 'Video' ? 'người quay' : 'designer';
  var v = await hoiChu('Trả lại ' + ai, so ? so + ' góp ý chưa sửa sẽ gửi ' + ai + '. Ghi thêm lời nhắn nếu cần.' : 'Chưa ghim góp ý nào, ghi rõ cần sửa gì.', brfNho('tra', d), { goi_y: 'Lời nhắn cho ' + ai, nhieu_dong: 1, bat_buoc: !so, nut: 'Trả lại' });
  if (v === null || BRF.d !== d) return;
  brfNho('tra', d, v);
  if (await brfLam('tra_lai', { ma: d.name, ban_luu: d.ban_luu, loi_nhan: v }, 'Đã trả lại, ' + ai + ' nhận thông báo app.')) brfNho('tra', d, '');
}
async function brfNopBan() {
  var d = BRF.d, n = BRF.nop, so = brfSoMo(d), v = (+d.vong || 0) + 1;
  if (n.tai) return toast('Video đang tải, chờ xong rồi nộp.');
  if (!n.tep.length && !n.link) return toast('Chọn tệp hoặc dán link ' + (d.loai === 'Video' ? 'video.' : 'bản thiết kế.'));
  if (d.trang_thai === 'Cần sửa' && so && !(await confirmSheet('Còn ' + so + ' góp ý chưa đánh dấu đã sửa', 'Nộp bản ' + v + ' thì người duyệt vẫn thấy các góp ý đó là Chưa sửa.', 'Vẫn nộp bản ' + v))) return;
  if (BRF.d !== d) return;
  var r = await brfLam('nop', { ma: d.name, ban_luu: d.ban_luu, tep: JSON.stringify(n.tep.map(function (t) { return t.ma; })), link: n.link }, 'Đã nộp bản ' + v + ', chờ duyệt.');
  if (r) { BRF.nop = { ma: d.name, tep: [], link: '' }; BRF.xem = null; brfVe(r); }
}
/* Nộp tệp gốc cho brief đã duyệt. Hỏng thì giữ tệp vừa chọn để bấm lại. */
async function brfNopGoc() {
  var d = BRF.d, n = BRF.nop;
  if (n.tai) return toast('Video đang tải, chờ xong rồi nộp.');
  var r = await brfLam('nop_goc', { ma: d.name, ban_luu: d.ban_luu, tep: JSON.stringify(n.tep.map(function (t) { return t.ma; })), link: n.link }, 'Đã nộp ' + brfTenGoc(d.loai).toLowerCase() + '.');
  if (r) { BRF.nop = { ma: d.name, tep: [], link: '' }; brfVe(r); }
}

/* ================= v1288 Kịch bản quay trong brief Video (anh Việt 30/12/2026) =================

   Phần của form Brief mới khi chọn Video, và phiếu quay trong màn xem brief: không có màn riêng.
   Form giữ BRF.f.kich_ban (kbvForm); máy chủ chuẩn lại ở kich_ban_video.chuan. Người quay tích cảnh,
   ghi góc của mình qua ghi_quay, không đi chung đường với form nên hai bên không ghi đè nhau. */
var KBV_P = 'vagabond.kich_ban_video.';
var KBV = { mo: '', hoi: null, dang: 0 };

function kbvMa() { return 'c' + Date.now().toString(36).slice(-6) + Math.random().toString(36).slice(2, 6); }
/* Kịch bản đủ khoá cho form, bỏ phần của người quay; số giây thành chuỗi để so với ô đang gõ. THUẦN. */
function kbvForm(k) {
  k = k || {};
  var n = k.nhac || {}, q = k.quay || {};
  return {
    tham_khao: (k.tham_khao || []).map(function (x) { return { link: x.link || '', hoc: (x.hoc || []).slice(), ghi: x.ghi || '' }; }),
    nhac: { bai: n.bai || '', doan: n.doan || '', cach: n.cach || '' }, giong: k.giong || '',
    quay: { noi: q.noi || '', ngay: q.ngay || '', nguoi: q.nguoi || '', mon: q.mon || '' },
    canh: (k.canh || []).map(function (x) { return { id: x.id || kbvMa(), hinh: x.hinh || '', goc: x.goc || '', loi: x.loi || '', chu: x.chu || '', giay: +x.giay ? String(x.giay) : '' }; })
  };
}
/* 'nhac.bai', 'canh.2.loi': ô trên form trỏ thẳng vào kịch bản. THUẦN. */
function kbvDat(k, duong, v) {
  var p = String(duong).split('.'), o = k;
  for (var i = 0; i < p.length - 1; i++) { o = o && o[p[i]]; }
  if (o) o[p[p.length - 1]] = v;
}
function kbvDoc(f) {
  if (!f.kich_ban || f.loai !== 'Video') return;
  Array.prototype.forEach.call(document.querySelectorAll('[data-kbv]'), function (o) { kbvDat(f.kich_ban, o.getAttribute('data-kbv'), o.value); });
}
/* Bỏ, đổi chỗ link hay cảnh thì số thứ tự trong mã ô đổi theo: rời ô đang gõ để frame không giữ ô cũ cho cảnh khác. */
function kbvRoi() { brfDoc(); var o = document.activeElement; if (o && o.blur && o.getAttribute && o.getAttribute('data-kbv')) o.blur(); }
function kbvTieng(s) { return String(s || '').split(/\s+/).filter(function (x) { return /[0-9A-Za-zÀ-ỹ]/.test(x); }).length; }
/* Tổng giây các cảnh và số giây cần để đọc lời, so với thời lượng. THUẦN. */
function kbvDoDai(k, thoiLuong, tiengGiay) {
  var tong = 0, tieng = 0, tl = parseInt(thoiLuong, 10) || 0;
  k.canh.forEach(function (x) { tong += parseInt(x.giay, 10) || 0; tieng += kbvTieng(x.loi); });
  var doc = k.giong === 'Không có giọng đọc' ? 0 : Math.round(tieng / (tiengGiay || 3));
  return { tong: tong, doc: doc, qua: !!tl && (tong > tl || doc > tl),
    chu: [tong ? 'Các cảnh cộng lại ' + tong + ' giây' : '', doc ? 'lời đọc cần khoảng ' + doc + ' giây' : ''].filter(Boolean).join(', ') + (tl && (tong || doc) ? ', video dài ' + tl + ' giây.' : '.') };
}
function kbvO(duong, nhan, phu, goiY, v, dong, so) {
  var id = 'kbv_' + duong.replace(/\./g, '_');
  return '<label class="brf-n" for="' + id + '" style="display:block">' + nhan + (phu ? ' <span>' + phu + '</span>' : '') + '</label>' +
    (dong ? '<textarea class="nt" id="' + id + '" data-kbv="' + duong + '" rows="' + dong + '" placeholder="' + h(goiY) + '" style="margin:0">' + h(v) + '</textarea>'
      : '<input class="nt" id="' + id + '" data-kbv="' + duong + '"' + (so ? ' data-oso="1" inputmode="numeric"' : '') + ' value="' + h(v) + '" placeholder="' + h(goiY) + '" style="margin:0;min-height:48px">');
}
/* Tên trang của link cho gọn: 'instagram.com/reel/Cx12'. THUẦN. */
function kbvTenLink(s) { return String(s || '').replace(/^https?:\/\/(www\.)?/i, '').replace(/[?#].*$/, '').replace(/\/$/, '').slice(0, 48); }
function kbvNutLink(url, chu) { return '<a class="btn gh brf-nho" href="' + h(url) + '" target="_blank" rel="noopener" style="display:inline-flex;align-items:center;text-decoration:none">' + chu + '</a>'; }
function kbvLaLink(s) { return /^https?:\/\/[^\s"'<>]{4,}$/i.test(String(s || '')); }

/* ---------------- phần của form ---------------- */
function kbvSoanVe(f, c) {
  var k = f.kich_ban, v = c.video || {}, chip = function (tt, chu, chon) { return posChipNut(tt, h(chu), chon, false, '#0d9488'); };
  var html = '<div class="card" style="padding:14px"><div class="brf-n">Video tham khảo <span>(dán link Instagram, TikTok, YouTube)</span></div>' +
    k.tham_khao.map(function (x, i) {
      return '<div style="border:1.5px solid #e3e7ee;border-radius:14px;padding:4px 12px 12px;margin-bottom:10px"><div class="brf-tep"><span aria-hidden="true">🔗</span><span style="flex:1;min-width:0">' + h(kbvTenLink(x.link)) + '</span>' +
        '<button type="button" class="btn gh brf-nho" data-kbvbolink="' + i + '" aria-label="Bỏ link ' + (i + 1) + '">Bỏ</button></div>' +
        '<div class="brf-g" style="margin:0 0 8px">Người quay cần học gì ở video này?</div><div class="brf-c">' +
        (v.hoc || []).map(function (y) { return chip('data-kbvhoc="' + i + '|' + h(y) + '"', y, x.hoc.indexOf(y) >= 0); }).join('') + '</div>' +
        kbvO('tham_khao.' + i + '.ghi', 'Ghi chú', '(nếu có)', 'Ví dụ: đoạn 0:05 máy lướt sát mặt bánh', x.ghi) + '</div>';
    }).join('') +
    (k.tham_khao.length < (v.tran_tham_khao || 5) ? '<button type="button" class="btn gh brf-nho" id="kbvThemLink">＋ Dán link</button>' : '') +
    '</div><div class="card" style="padding:14px">' +
    kbvO('nhac.bai', 'Nhạc', '(tên bài hoặc link)', k.tham_khao.some(function (x) { return x.hoc.indexOf('Nhạc') >= 0; }) ? 'Để trống thì dùng nhạc trong video tham khảo' : 'Ví dụ: tên bài, hoặc link nhạc trên Instagram', k.nhac.bai) +
    kbvO('nhac.doan', 'Đoạn dùng', '(nếu có)', 'Ví dụ: 0:15 tới 0:45', k.nhac.doan) +
    '<div class="brf-n">Dùng nhạc thế nào</div><div class="brf-c">' + (v.cach_nhac || []).map(function (x) { return chip('data-kbvcach="' + h(x) + '"', x, k.nhac.cach === x); }).join('') + '</div>' + kbvBanQuyen(f.kenh) +
    '<div class="brf-n">Giọng đọc</div><div class="brf-c">' + (v.giong || []).map(function (x) { return chip('data-kbvgiong="' + h(x) + '"', x, k.giong === x); }).join('') + '</div></div>' +
    '<div class="card" style="padding:14px">' + kbvO('quay.noi', 'Quay ở đâu', '', 'Ví dụ: bếp bánh, quầy, bàn gần cửa sổ', k.quay.noi) + kbvO('quay.ngay', 'Quay lúc nào', '(nếu đã biết)', 'Ví dụ: sáng thứ Năm, lúc bếp ra lò', k.quay.ngay) +
    kbvO('quay.nguoi', 'Người trong hình', '(nếu có)', 'Ví dụ: bếp trưởng, chỉ quay tay', k.quay.nguoi) + kbvO('quay.mon', 'Bánh, đồ cần chuẩn bị', '', 'Ví dụ: 1 khúc cây sô cô la, dao dài, thớt gỗ', k.quay.mon, 2) +
    '<div class="brf-g">Cần bếp làm bánh để quay: lập Phiếu yêu cầu sản xuất, ô Làm bánh để chọn Chụp hình.</div></div>';
  var dd = kbvDoDai(k, f.thoi_luong, v.tieng_giay), hoi = KBV.hoi && KBV.hoi.khoa === f.khoa ? KBV.hoi.ds : [];
  html += '<div class="card" style="padding:14px"><div class="brf-n">Từng cảnh <span>(để trống nếu cho người quay tự nghĩ)</span></div>' +
    k.canh.map(function (x, i) {
      if (KBV.mo !== x.id) {
        return '<div class="brf-r" data-kbvmo="' + h(x.id) + '" role="button" tabindex="0" data-phim="1" style="cursor:pointer;min-height:44px"><span class="brf-s ok" style="background:#0b6b63">' + (i + 1) + '</span><div class="nd">' + h(x.hinh || 'Cảnh chưa ghi hình') +
          '<div class="brf-g" style="margin-top:2px">' + h([x.giay ? x.giay + ' giây' : '', x.goc, x.loi ? 'Đọc: ' + x.loi : '', x.chu ? 'Chữ: ' + x.chu : ''].filter(Boolean).join(' · ')) + '</div></div><span aria-hidden="true" style="color:#5a6070;font-size:20px">&#8250;</span></div>';
      }
      return '<div style="border:1.5px solid #0d9488;border-radius:14px;padding:12px;margin:10px 0"><div style="font-size:15px;font-weight:700">Cảnh ' + (i + 1) + '</div>' +
        kbvO('canh.' + i + '.hinh', 'Hình', '(chuyện gì diễn ra)', 'Ví dụ: dao cắt qua khúc cây, lộ từng lớp', x.hinh, 2) + kbvO('canh.' + i + '.goc', 'Góc máy', '(nếu đã nghĩ ra)', 'Ví dụ: cận cảnh, máy trượt ngang', x.goc) +
        kbvO('canh.' + i + '.loi', 'Lời đọc', '(nếu có)', 'Câu ngắn, đọc chậm được', x.loi, 2) + kbvO('canh.' + i + '.chu', 'Chữ trên hình', '(nếu có)', 'Dưới 8 từ', x.chu) + kbvO('canh.' + i + '.giay', 'Số giây', '', 'Ví dụ: 4', x.giay, 0, 1) +
        '<div class="brf-c" style="margin-top:12px"><button type="button" class="btn gh brf-nho" data-kbvmo="">Xong cảnh này</button>' + (i ? '<button type="button" class="btn gh brf-nho" data-kbvlen="' + i + '">Đưa lên trước</button>' : '') +
        '<button type="button" class="btn gh brf-nho" data-kbvbocanh="' + i + '">Bỏ cảnh</button></div></div>';
    }).join('') +
    '<div class="brf-c" style="margin-top:10px"><button type="button" class="btn gh brf-nho" id="kbvAi">' + (k.canh.length ? '✨ AI soạn lại cảnh' : '✨ AI soạn cảnh') + '</button>' +
    (k.canh.length < (v.tran_canh || 12) ? '<button type="button" class="btn gh brf-nho" id="kbvThemCanh">＋ Thêm cảnh</button>' : '') + '</div>' +
    (k.canh.length && (dd.tong || dd.doc) ? '<div class="din-n' + (dd.qua ? ' w' : '') + '">' + h(dd.chu) + '</div>' : '') +
    (hoi.length ? '<div class="brf-g"><b>AI hỏi thêm:</b> ' + h(hoi.join(' ')) + '</div>' : '') +
    '<div class="brf-g">AI soạn từ Tên việc, Để làm gì và ghi chú kèm link. AI không xem được video trong link, nên ghi vài chữ về video đó. Đọc lại trước khi gửi.</div></div>';
  return html;
}
function kbvBanQuyen(kenh) {
  return kenh === 'Pastry Monk Ted' ? '' : '<div class="brf-g">Tài khoản tiệm là tài khoản kinh doanh: nhạc đang nổi có thể bị tắt tiếng. An toàn hơn là nhạc trong Meta Sound Collection có nhịp gần giống.</div>';
}
/* Bấm trong phần kịch bản của form. Trả true là đã lo xong. */
function kbvBam(e, f, ma) {
  var t, k = f.kich_ban, lai = function () { scrBrfSoan(ma); return true; }, lay = function (x) { t = e.target.closest('[data-' + x + ']'); return t ? t.getAttribute('data-' + x) : null; }, v;
  if ((v = lay('kbvkenh')) !== null) { brfDoc(); f.kenh = v; return lai(); }
  if ((v = lay('kbvhoc')) !== null) {
    brfDoc();
    var p = v.split('|'), hoc = k.tham_khao[+p[0]].hoc, i = hoc.indexOf(p[1]), thu = ((BRF.cai || {}).video || {}).hoc || [];
    if (i < 0) hoc.push(p[1]); else hoc.splice(i, 1);
    hoc.sort(function (a, b) { return thu.indexOf(a) - thu.indexOf(b); });
    return lai();
  }
  if ((v = lay('kbvbolink')) !== null) { kbvRoi(); k.tham_khao.splice(+v, 1); return lai(); }
  if ((v = lay('kbvcach')) !== null) { brfDoc(); k.nhac.cach = k.nhac.cach === v ? '' : v; return lai(); }
  if ((v = lay('kbvgiong')) !== null) { brfDoc(); k.giong = k.giong === v ? '' : v; return lai(); }
  if ((v = lay('kbvbocanh')) !== null) { kbvRoi(); k.canh.splice(+v, 1); KBV.mo = ''; return lai(); }
  if ((v = lay('kbvlen')) !== null) { kbvRoi(); k.canh.splice(+v - 1, 0, k.canh.splice(+v, 1)[0]); return lai(); }
  if ((v = lay('kbvmo')) !== null) { brfDoc(); KBV.mo = v; return lai(); }
  if (e.target.closest('#kbvThemCanh')) { brfDoc(); var c = kbvForm({ canh: [{}] }).canh[0]; k.canh.push(c); KBV.mo = c.id; return lai(); }
  if (e.target.closest('#kbvThemLink')) { kbvThemLink(f, ma); return true; }
  if (e.target.closest('#kbvAi')) { kbvAi(f, ma); return true; }
  return false;
}
async function kbvThemLink(f, ma) {
  brfDoc();
  var top = S.stack[S.stack.length - 1];
  var v = await hoiChu('Dán link video tham khảo', 'Trên Instagram bấm Chia sẻ, chọn Sao chép liên kết rồi dán vào đây.', '', { goi_y: 'https://', bat_buoc: 1, kiem: function (x) { return kbvLaLink(x) ? '' : 'Chép nguyên link bắt đầu bằng https://.'; } });
  if (!v || BRF.f !== f) return;
  if (f.kich_ban.tham_khao.some(function (x) { return x.link === v; })) return toast('Link này đã có trong brief.');
  f.kich_ban.tham_khao.push({ link: v, hoc: [], ghi: '' });
  if (S.stack[S.stack.length - 1] === top) scrBrfSoan(ma);
}
async function kbvAi(f, ma) {
  brfDoc();
  var top = S.stack[S.stack.length - 1], gui = { loai: 'Video', co: f.co, kenh: f.kenh, kich_ban: f.kich_ban }, r;
  if (String(f.ten || '').trim().length < 4 && String(f.muc_dich || '').trim().length < 8) return toast('Ghi Tên việc hoặc Để làm gì trước, AI soạn cảnh từ hai ô đó.', 5000);
  if (KBV.dang) return;
  BRF_O.forEach(function (k) { gui[k] = f[k]; });
  if (f.kich_ban.canh.length && !(await xacNhan('AI soạn lại thì các cảnh đang có được thay bằng cảnh mới.', 'Soạn lại', 'Soạn lại cảnh'))) return;
  if (BRF.f !== f || KBV.dang) return;
  KBV.dang = 1; busy(true);
  try { r = await api(KBV_P + 'goi_y', { du_lieu: JSON.stringify(gui) }); }
  catch (e) { KBV.dang = 0; busy(false); return baoTin(errMsg(e)); }
  KBV.dang = 0; busy(false);
  if (BRF.f !== f) return;
  /* Còn đứng ở form thì đọc chữ vừa gõ trong lúc chờ trước khi thay cảnh. */
  var con = S.stack[S.stack.length - 1] === top;
  if (con) kbvRoi();
  /* Mã mới cho mọi cảnh: cảnh máy soạn không được nhận dấu đã quay hay góc của cảnh cũ. */
  f.kich_ban.canh = kbvForm({ canh: r.canh.map(function (x) { return Object.assign({}, x, { id: '' }); }) }).canh;
  KBV.mo = ''; KBV.hoi = { khoa: f.khoa, ds: r.hoi || [] };
  if (con) scrBrfSoan(ma);
}

/* ---------------- phiếu quay trong màn xem brief ---------------- */
function kbvLoiDoc(k) { return (k.canh || []).map(function (x) { return x.loi; }).filter(Boolean).join('\n'); }
function kbvXemVe(d) {
  var k = d.kich_ban || {}, q = d.quyen || {}, n = k.nhac || {}, y = k.quay || {}, canh = k.canh || [], them = k.canh_them || [], tk = k.tham_khao || [];
  var dong = function (t, v) { return v ? '<div style="font-size:15px;line-height:1.5;padding:4px 0;overflow-wrap:anywhere"><span style="color:#5a6070;font-size:13px">' + t + ': </span>' + h(v) + '</div>' : ''; };
  var tich = function (viec, x) {
    return q.quay ? '<button type="button" class="btn gh brf-nho" data-kbvxong="' + viec + '|' + h(x.id) + '|' + (x.xong ? 0 : 1) + '" aria-pressed="' + !!x.xong + '"' + (x.xong ? ' style="background:#e7f6ec;border-color:#0f7a43;color:#0b6b36"' : '') + '>' + (x.xong ? '✓ Đã quay' : 'Đánh dấu đã quay') + '</button>'
      : (x.xong ? '<span class="st brf-tt g">✓ Đã quay</span>' : '');
  };
  var so = canh.concat(them).filter(function (x) { return x.xong; }).length, nhacTu = tk.filter(function (x) { return (x.hoc || []).indexOf('Nhạc') >= 0; })[0];
  var html = tk.length ? '<div class="brf-n">Video tham khảo</div>' + tk.map(function (x) {
    return '<div class="brf-r"><div class="nd">' + h(x.hoc.length ? 'Học: ' + x.hoc.join(', ') : 'Xem để tham khảo') + (x.ghi ? '<div class="brf-g" style="margin-top:2px">' + h(x.ghi) + '</div>' : '') + '<div class="brf-g" style="margin-top:2px">' + h(kbvTenLink(x.link)) + '</div></div>' + kbvNutLink(x.link, 'Mở video') + '</div>';
  }).join('') : '';
  if (n.bai || n.doan || n.cach || k.giong || nhacTu) {
    html += '<div class="brf-n">Nhạc, giọng đọc</div>' + (kbvLaLink(n.bai) ? '<div class="brf-tep"><span style="flex:1;min-width:0">Nhạc: ' + h(kbvTenLink(n.bai)) + '</span>' + kbvNutLink(n.bai, 'Mở nhạc') + '</div>'
      : dong('Nhạc', n.bai || (nhacTu ? 'dùng nhạc trong video tham khảo' : ''))) + dong('Đoạn dùng', n.doan) + dong('Cách dùng', n.cach) + dong('Giọng đọc', k.giong) + ((n.bai || nhacTu) ? kbvBanQuyen(d.kenh) : '');
  }
  if (y.noi || y.ngay || y.nguoi || y.mon) html += '<div class="brf-n">Buổi quay</div>' + dong('Ở đâu', y.noi) + dong('Lúc nào', y.ngay) + dong('Người trong hình', y.nguoi) + dong('Chuẩn bị', y.mon);
  if (canh.length || them.length || q.quay) {
    html += '<div class="brf-n">Cảnh quay' + (canh.length + them.length ? ' <span>(đã quay ' + so + ' trên ' + (canh.length + them.length) + ')</span>' : '') + '</div>' +
      canh.map(function (x, i) {
        return '<div class="brf-r"><span class="brf-s" style="background:' + (x.xong ? '#0f7a43' : '#4b5563') + '">' + (i + 1) + '</span><div class="nd">' + h(x.hinh || x.loi || x.chu || x.goc) + (x.giay ? ' <span style="color:#5a6070;font-size:13px">' + x.giay + ' giây</span>' : '') +
          (x.goc ? '<div class="brf-g" style="margin-top:2px">Góc máy: ' + h(x.goc) + '</div>' : '') + (x.loi ? '<div class="din-n">Đọc: ' + h(x.loi) + '</div>' : '') + (x.chu ? '<div class="brf-g">Chữ trên hình: <b>' + h(x.chu) + '</b></div>' : '') +
          (x.y_quay ? '<div class="din-n w">Góc của người quay: ' + h(x.y_quay) + '</div>' : '') +
          '<div class="brf-c" style="margin-top:8px">' + tich('xong', x) + (q.quay ? '<button type="button" class="btn gh brf-nho" data-kbvgoc="' + h(x.id) + '">' + (x.y_quay ? 'Sửa góc quay' : 'Ghi góc quay') + '</button>' : '') + '</div></div></div>';
      }).join('') +
      them.map(function (x) {
        return '<div class="brf-r"><span class="brf-s" style="background:' + (x.xong ? '#0f7a43' : '#b45309') + '">＋</span><div class="nd">' + h(x.hinh) + '<div class="brf-g" style="margin-top:2px">Cảnh người quay thêm</div><div class="brf-c" style="margin-top:8px">' + tich('xong_them', x) +
          (q.quay ? '<button type="button" class="btn gh brf-nho" data-kbvthem="' + h(x.id) + '">Sửa, bỏ</button>' : '') + '</div></div></div>';
      }).join('') +
      (!canh.length && !them.length ? '<div class="brf-g" style="margin-top:0">Người giao để bạn tự nghĩ cảnh. Thêm cảnh bạn định quay để người giao xem trước.</div>' : '') +
      '<div class="brf-c" style="margin-top:10px">' + (q.quay ? '<button type="button" class="btn gh brf-nho" data-kbvthem="">＋ Thêm cảnh của bạn</button>' : '') + (kbvLoiDoc(k) ? '<button type="button" class="btn gh brf-nho" data-kbvchep="1">Chép lời đọc</button>' : '') +
      (q.quay && (them.length || canh.some(function (x) { return x.y_quay; })) ? '<button type="button" class="btn gh brf-nho" data-kbvgui="1">Gửi góc quay</button>' : '') + '</div>' +
      (q.quay ? '<div class="brf-g">Gửi góc quay để người giao xem trước. Không phải chờ trả lời, bạn vẫn quay được.</div>' : '');
  }
  if ((d.nhac_quay || []).length && (q.quay || q.sua)) html += '<div class="din-n w" style="margin-top:12px">' + h(d.nhac_quay.join('. ')) + '. ' + (q.sua ? 'Bấm Sửa yêu cầu để ghi thêm.' : 'Hỏi người giao trước khi quay.') + '</div>';
  return html;
}
/* Bấm trong phiếu quay. Trả true là đã lo xong. */
function kbvBamXem(e, d) {
  var t, k = d.kich_ban || {}, tim = function (ds, id) { return (ds || []).filter(function (x) { return x.id === id; })[0] || {}; };
  if ((t = e.target.closest('[data-kbvxong]'))) {
    var p = t.getAttribute('data-kbvxong').split('|');
    brfLam('ghi_quay', { ma: d.name, viec: p[0], canh: p[1], gia_tri: p[2], thay: tim(p[0] === 'xong' ? k.canh : k.canh_them, p[1]).hinh || '' }, '', KBV_P);
    return true;
  }
  if ((t = e.target.closest('[data-kbvgoc]'))) { var id = t.getAttribute('data-kbvgoc'); kbvGhi(d, 'goc', id, 'Góc quay của bạn', tim(k.canh, id).hinh || '', tim(k.canh, id).y_quay || '', 'Ví dụ: quay từ trên xuống, dao vào từ bên phải'); return true; }
  if ((t = e.target.closest('[data-kbvthem]'))) { var it = t.getAttribute('data-kbvthem'); kbvGhi(d, 'them', it, it ? 'Sửa cảnh thêm' : 'Thêm cảnh của bạn', it ? 'Xoá hết chữ rồi lưu là bỏ cảnh này.' : '', it ? tim(k.canh_them, it).hinh || '' : '', 'Ví dụ: hơi nóng bay lên lúc mở lò'); return true; }
  if (e.target.closest('[data-kbvchep]')) { kbvChep(kbvLoiDoc(k)); return true; }
  if (e.target.closest('[data-kbvgui]')) { brfLam('gui_goc', { ma: d.name }, 'Đã gửi, người giao nhận thông báo app.', KBV_P); return true; }
  return false;
}
async function kbvGhi(d, viec, canh, tua, nhan, cu, goiY) {
  var nho = 'kbv_' + viec + '_' + canh, v = await hoiChu(tua, h(nhan), brfNho(nho, d) || cu, { goi_y: goiY, nhieu_dong: 1, bat_buoc: viec === 'them' && !canh, nut: 'Lưu' });
  if (v === null || BRF.d !== d) return;
  brfNho(nho, d, v);
  if (await brfLam('ghi_quay', { ma: d.name, viec: viec, canh: canh, gia_tri: v }, '', KBV_P)) brfNho(nho, d, '');
}
async function kbvChep(chu) {
  try { await navigator.clipboard.writeText(chu); toast('Đã chép lời đọc.'); }
  catch (e) { baoTin(chu); }
}

/* ================= v1200 Đặt in (anh Việt 29/12/2026) =================

   Bao bì, In ấn đã duyệt thiết kế thì đi tiếp ngay trên màn brief: ghi báo giá của nhà in, Thu mua
   duyệt giá, đặt in, in lại mẫu cũ. Quyền và bước do máy chủ quyết (dat_in.quyen), màn chỉ vẽ theo
   d.dat_in. Mọi nút gọi dat_in.* qua brfLam nên trả lời muộn không vẽ đè. */
var DIN_P = 'vagabond.dat_in.';
var DIN = { g: null };
var DIN_MAU = { 'Chờ báo giá': 'w', 'Chờ duyệt giá': 'w', 'Đã duyệt giá': 'g', 'Đã đặt in': 'g', 'Không in': 'n', 'Chờ duyệt': 'w', 'Đã duyệt': 'g', 'Chưa đồng ý': 'r', 'Không chọn': 'n', 'Đã thay': 'n' };
var DIN_BUOC = { 'Chờ báo giá': 1, 'Chờ duyệt giá': 2, 'Đã duyệt giá': 3, 'Đã đặt in': 4 };

/* '6.960' hay '6.960,5'. THUẦN. */
function dinSo(n) { return slChuoi(Math.round((+n || 0) * 10) / 10); }
/* 'cao hơn lần trước 34,4%'. THUẦN. */
function dinLech(x) {
  if (x == null) return '';
  return +x === 0 ? 'bằng lần trước' : (x > 0 ? 'cao' : 'thấp') + ' hơn lần trước ' + dinSo(Math.abs(x)) + '%';
}
/* Tin nhắn gửi nhà in, có link xem quy cách và gửi giá. THUẦN. */
function dinLoiNho(d) {
  return ['The Vagabond nhờ báo giá in: ' + d.ten + '.', 'Quy cách, file in và chỗ gửi giá ở link này:', d.dat_in.link.url].join('\n');
}
/* Lời nhắn thương lượng để Thu mua gửi nhà in. Không nêu tên nhà in khác. THUẦN. */
function dinLoiTraGia(d, g, m) {
  var vi = { lan_truoc: 'Lần trước The Vagabond đặt mẫu này giá ', nha_nay: 'Lần trước Quý đơn vị làm mẫu này cho The Vagabond giá ', tung_dat: 'The Vagabond từng đặt mẫu này giá ', bao_gia_khac: 'The Vagabond đang có mức giá khác cho cùng quy cách là ' }[m.vi];
  return ['The Vagabond đã nhận báo giá ' + d.ten + ': ' + dinSo(g.so_luong) + ' cái, tổng ' + money(g.tong) + ' đ, tức ' + dinSo(g.don_gia) + ' đ một cái.',
    vi + dinSo(m.don_gia) + ' đ một cái.', 'Nhờ Quý đơn vị xem lại giúp mức tổng ' + money(m.tong) + ' đ, đã gồm thuế. Trân trọng cảm ơn.'].join('\n');
}
/* Kết quả soát của một báo giá, chỉ người duyệt giá thấy: một dòng tóm tắt, chi tiết bấm mới mở (AGENTS bep điều 17). */
function dinSoat(x, s) {
  if (!s) return '';
  var m = s.muc_tieu, n = s.dau.length, nut = m ? '<div class="brf-c" style="margin-top:8px"><button class="btn gh brf-nho" data-dintra="' + h(x.ma) + '">Chép lời thương lượng</button></div>' : '';
  if (!n) return '<div class="din-n">Không thấy điểm bất thường.</div>';
  return '<div class="din-n ' + (s.dau[0].muc === 'r' ? 'r' : 'w') + '"><b>' + h(s.dau[0].ngan) + '</b>' + (n > 1 ? ', ' + (n - 1) + ' điểm khác' : '') + (m ? '<br>Đề nghị ' + dinSo(m.don_gia) + ' đ/cái, bớt ' + money(m.bot) + ' đ' : '') + nut + '</div>' +
    '<details><summary style="min-height:44px;display:flex;align-items:center;font-size:14px;font-weight:600;cursor:pointer">Xem ' + n + ' điểm cần hỏi</summary>' + s.dau.map(function (c) { return '<div style="font-size:14px;line-height:1.5;padding:6px 0;border-top:1px solid #eef0f4">' + h(c.chu) + '</div>'; }).join('') + '</details>';
}
/* Lịch sử mua đúng mẫu này, hoặc hàng gần giống khi mẫu chưa có giá cũ. */
function dinLichSu(x) {
  var s = x.soat; if (!s) return '';
  if (s.loi) return '<div class="din-n w">Chưa soát được giá cũ. So tay trước khi duyệt.</div>';
  var dong = function (r, tua, nut) {
    return '<div class="brf-tep" style="align-items:flex-start"><span style="flex:1;min-width:0">' + (tua ? '<b style="font-weight:600">' + h(tua) + '</b><br>' : '') + dinSo(r.don_gia) + ' đ một cái' + (r.so_luong ? ', in ' + dinSo(r.so_luong) + ' cái' : '') +
      '<br><span class="brf-g">' + h(r.nha_in) + (r.ngay ? ', ' + brfNgayNam(r.ngay) : '') + (r.cung_co ? ', cùng kích thước' : '') + '</span></span>' + (nut || '') + '</div>';
  };
  var ht = '';
  if (s.lich_su.length) ht += '<details' + (DIN.lsMo ? ' open' : '') + ' id="dinLs"><summary style="min-height:44px;display:flex;align-items:center;font-size:14px;font-weight:600;cursor:pointer">Đã mua mẫu này ' + s.so_lan + ' lần</summary>' +
    s.lich_su.map(function (r) { return dong(r); }).join('') + (s.so_lan > s.lich_su.length ? '<div class="brf-g">Đang hiện ' + s.lich_su.length + ' lần gần nhất.</div>' : '') + '</details>';
  if (s.gan_giong.length) ht += '<details' + (DIN.ggMo ? ' open' : '') + ' id="dinGg"><summary style="min-height:44px;display:flex;align-items:center;font-size:14px;font-weight:600;cursor:pointer">Hàng gần giống đã mua (' + s.gan_giong.length + ')</summary><div class="brf-g" style="margin-top:0">Đúng mặt hàng nào thì bấm So giá, hệ thống soát lại theo giá cũ của mặt hàng đó.</div>' +
    s.gan_giong.map(function (r) { return dong(r, r.ten, r.ma ? '<button class="btn gh brf-nho" data-dinma="' + h(r.ma) + '">So giá</button>' : ''); }).join('') + '</details>';
  if (x.ma_hang) ht += '<div class="din-n">Đang so theo mặt hàng <b>' + h(x.ten_hang || x.ma_hang) + '</b>' + (s.lich_su.length ? '' : ', chưa có đơn mua nào') + '.<div class="brf-c" style="margin-top:8px"><button class="btn gh brf-nho" data-dinma="">Không phải mặt hàng này</button></div></div>';
  return ht;
}
function dinDongGia(x, q, nhieu, soat) {
  var phu = [x.so_luong ? dinSo(x.so_luong) + ' cái' : '', x.don_gia ? dinSo(x.don_gia) + ' đ một cái' : '', x.ngay_giao ? 'giao ' + brfNgay(x.ngay_giao) : ''].filter(Boolean).join(' · ');
  return '<div class="din-g" id="dinG_' + h(x.ma) + '"><div class="brf-c" style="justify-content:space-between;align-items:center"><b class="brf-t" style="flex:1;min-width:0">' + h(x.nha_in) + '</b>' +
    '<span class="st brf-tt ' + (DIN_MAU[x.tt] || 'n') + '">' + h(x.tt) + '</span></div>' +
    '<div style="font-size:19px;font-weight:700;margin-top:6px">' + money(x.tong) + ' đ <span style="font-size:13px;font-weight:400;color:#5a6070">đã gồm thuế</span></div>' +
    (phu ? '<div class="brf-p" style="font-size:14px">' + h(phu) + '</div>' : '') +
    (x.lech != null && !soat ? '<div style="font-size:14px;font-weight:700;margin-top:4px;color:' + (x.lech > 0 ? '#a82626' : '#0b6b36') + '">Đơn giá ' + dinLech(x.lech) + '</div>' : '') +
    (x.ghi_chu ? '<div class="brf-g">' + h(x.ghi_chu) + '</div>' : '') + (x.ly_do ? '<div class="brf-g" style="color:#7f1d1d">Lý do: ' + h(x.ly_do) + '</div>' : '') +
    (x.tt === 'Chờ duyệt' ? dinSoat(x, soat) : '') +
    (x.url ? brfDongTep({ url: x.url, ten: x.ten_tep || 'Báo giá' }) : '') +
    '<div class="brf-g">' + (x.tu_link ? 'Nhà in gửi qua link ' : h(x.nguoi) + ' ghi ') + brfNgay(x.luc) + '</div>' +
    (x.bo || (nhieu && q.duyet_gia && x.tt === 'Chờ duyệt') ? '<div class="brf-c" style="margin-top:8px">' +
      (nhieu && q.duyet_gia && x.tt === 'Chờ duyệt' ? '<button class="btn gh brf-nho" data-dinduyet="' + h(x.ma) + '">Duyệt giá này</button>' : '') +
      (x.bo ? '<button class="btn gh brf-nho" data-dinbo="' + h(x.ma) + '">Bỏ báo giá</button>' : '') + '</div>' : '') + '</div>';
}
/* Khối Đặt in, đứng ngay dưới thẻ đầu của brief. */
function dinKhoi(d) {
  var x = d.dat_in, q = x.quyen, mo = x.bao_gia.filter(function (g) { return g.tt === 'Chờ duyệt' || g.tt === 'Đã duyệt'; }), cu = x.bao_gia.filter(function (g) { return mo.indexOf(g) < 0; });
  var ht = '<div class="card" style="padding:14px"><div class="brf-n">Đặt in</div>', lt = x.lan_truoc;
  if (x.ly_do && x.tt === 'Chờ báo giá') ht += '<div class="din-n r"><b>Cần báo giá khác.</b> ' + h(x.ly_do) + '</div>';
  if (x.tt === 'Chờ duyệt giá') ht += '<div class="din-n"><b>' + (q.duyet_gia ? 'Bạn duyệt giá ở đây.' : 'Đang chờ Thu mua duyệt giá.') + '</b> Kế toán không duyệt giá in, chỉ thanh toán khi có hoá đơn.</div>';
  if (x.tt === 'Không in') ht += '<div class="din-n">Không in: ' + h(x.ly_do) + '</div>';
  if (d.dung_cho === 'In cho đơn khách') {
    ht += '<div class="din-n w"><b>In cho đơn khách' + (d.don_khach ? ' ' + h(d.don_khach) : '') + '.</b> Đơn của khách phải có dòng tiền in thì hoá đơn xuất cho khách mới có khoản này.</div>';
  }
  if (lt) ht += '<div class="din-n">Lần trước: <b>' + (lt.don_gia ? dinSo(lt.don_gia) + ' đ một cái' : money(lt.tong) + ' đ') + '</b>' + (lt.so_luong ? ', in ' + dinSo(lt.so_luong) + ' cái' : '') + ', ' + h(lt.nha_in) + (lt.ngay ? ', ' + brfNgayNam(lt.ngay) : '') + '</div>';
  if (!x.bao_gia.length && x.tt !== 'Không in') {
    ht += '<div class="brf-g" style="margin-top:0">' + (q.them_gia && !x.link ? 'Bấm Gửi nhà in để có link gửi qua Zalo: nhà in xem file, quy cách rồi điền giá ngay trên link. Có báo giá giấy hay PDF thì bấm Ghi báo giá.' : 'Chưa có báo giá nào.') + '</div>';
  }
  ht += mo.map(function (g) { return dinDongGia(g, q, mo.length > 1, x.soat && x.soat.gia[g.ma]); }).join('');
  if (x.link) {
    ht += '<div class="din-n"><b>Link gửi nhà in</b> mở được tới ' + brfNgay(x.link.het) + (q.them_gia ? '. Một link gửi được nhiều nhà in.' : ', đã ngưng nhận giá.') + '<div class="brf-c" style="margin-top:8px">' +
      (q.them_gia && navigator.share ? '<button class="btn brf-nho" id="dinChiaSe">Chia sẻ link</button>' : '') +
      (q.them_gia ? '<button class="btn gh brf-nho" id="dinChep">Chép lời nhắn và link</button>' : '') + '<a class="btn gh brf-nho" href="' + h(x.link.url) + '" target="_blank" rel="noopener" style="display:inline-flex;align-items:center;text-decoration:none">Xem như nhà in</a>' +
      '<button class="btn gh brf-nho" id="dinTat">Tắt link</button></div></div>';
  }
  if (cu.length) ht += '<details' + (DIN.cuMo ? ' open' : '') + ' id="dinCu"><summary style="min-height:44px;display:flex;align-items:center;font-size:14px;font-weight:600;cursor:pointer">Báo giá không dùng (' + cu.length + ')</summary>' + cu.map(function (g) { return dinDongGia(g, q); }).join('') + '</details>';
  if (x.duyet_luc) ht += '<div class="brf-g">' + h(x.nguoi_duyet) + ' duyệt giá ' + brfNgay(x.duyet_luc) + (x.ngay_giao ? '. Nhà in hẹn giao ' + brfNgay(x.ngay_giao) : '') + '</div>';
  if (x.don_mua) {
    ht += '<div class="brf-tep"><span aria-hidden="true">🧾</span><span style="flex:1;min-width:0">Đơn mua ' + h(x.don_mua) + '<br><span class="brf-g">' + h(x.don_tt) + ' · ' + money(x.don_tong) + ' đ</span></span>' +
      (x.xem_mua ? '<button class="btn gh brf-nho" id="dinMoDon">Mở đơn</button>' : '') + '</div>';
  }
  ht += x.hoa_don.map(function (r) {
    var duyet = (x.bao_gia.filter(function (g) { return g.tt === 'Đã duyệt'; })[0] || {}).tong || 0, lech = Math.round(r.tong - duyet);
    return '<div class="brf-tep"><span aria-hidden="true">📄</span><span style="flex:1;min-width:0">Hoá đơn ' + brfNgay(r.ngay) + ', ' + money(r.tong) + ' đ<br><span class="brf-g"' + (Math.abs(lech) > 1 ? ' style="color:#a82626"' : '') + '>' +
      (Math.abs(lech) <= 1 ? 'Khớp giá đã duyệt' : (lech > 0 ? 'Cao' : 'Thấp') + ' hơn giá đã duyệt ' + money(Math.abs(lech)) + ' đ') + '</span></span><span class="st brf-tt ' + (r.tt === 'Đã trả đủ' ? 'g' : 'w') + '">' + h(r.tt) + '</span></div>';
  }).join('');
  var nut = [];
  if (q.them_gia && x.tt === 'Chờ duyệt giá') nut.push('<button class="btn gh brf-nho" id="dinThem">＋ Báo giá khác</button>');
  if (q.them_gia && (x.link || x.tt === 'Chờ duyệt giá')) nut.push('<button class="btn gh brf-nho" id="dinGui">' + (x.link ? 'Sửa quy cách gửi nhà in' : 'Gửi nhà in khác') + '</button>');
  if (q.doi_gia) nut.push('<button class="btn gh brf-nho" id="dinDoi">Đổi giá</button>');
  if (q.sua_mau) nut.push('<button class="btn gh brf-nho" id="dinSuaMau">Đổi file, kích thước</button>');
  if (q.in_lai) nut.push('<button class="btn gh brf-nho" id="dinLai">In lại mẫu này</button>');
  if (q.khong_in) nut.push('<button class="btn gh brf-nho" id="dinThoi">Không in nữa</button>');
  return ht + (nut.length ? '<div class="brf-c" style="margin-top:12px">' + nut.join('') + '</div>' : '') + dinLichSu(x) + '</div>';
}
/* 'T4 23/12/2026': giá lần trước có khi từ năm ngoái. THUẦN. */
function brfNgayNam(iso) { var n = brfNgay(iso); return n ? n + '/' + String(iso).slice(0, 4) : ''; }
/* Nút chính ở đáy màn theo bước. */
function dinChan(d) {
  var x = d.dat_in, q = x.quyen;
  if (q.duyet_gia) return '<div class="brf-f"><button class="btn gh" id="dinChe">Chưa đồng ý</button><button class="btn" id="dinDuyet">Duyệt giá</button></div>';
  if (q.them_gia && x.tt === 'Chờ báo giá') return x.link ? '<button class="btn" id="dinThem1" style="margin:0">Ghi báo giá</button>' : '<div class="brf-f"><button class="btn gh" id="dinThem1">Ghi báo giá</button><button class="btn" id="dinGui1">Gửi nhà in</button></div>';
  var don = q.don_mua ? '<button class="btn' + (q.da_dat && !x.mo_don ? ' gh' : '') + '" id="dinDon" style="margin:0">Soạn đơn mua</button>' : '', dat = q.da_dat ? '<button class="btn' + (don && x.mo_don ? ' gh' : '') + '" id="dinDat" style="margin:0">Đã đặt in</button>' : '';
  return don && dat ? '<div class="brf-f">' + (x.mo_don ? dat + don : don + dat) + '</div>' : don || dat;
}
function dinNoi(b, d) {
  var x = d.dat_in, t = { ma: d.name, ban_luu: d.ban_luu };
  var cu = document.getElementById('dinCu'); if (cu) cu.ontoggle = function () { DIN.cuMo = cu.open; };
  [['dinLs', 'lsMo'], ['dinGg', 'ggMo']].forEach(function (o) { var e = document.getElementById(o[0]); if (e) e.ontoggle = function () { DIN[o[1]] = e.open; }; });
  var lyDo = async function (khoa, tua, nhan, goiY, nut, xong) {
    var v = await hoiChu(tua, nhan, brfNho(khoa, d), { goi_y: goiY, nhieu_dong: 1, bat_buoc: 1, nut: nut });
    if (!v || BRF.d !== d) return;
    brfNho(khoa, d, v);
    if (await brfLam(khoa, Object.assign({ ly_do: v }, t), xong, DIN_P)) brfNho(khoa, d, '');
  };
  ['dinThem', 'dinThem1'].forEach(function (id) { brfNut(b, id, function () { dinGhiGia(d); }); });
  ['dinGui', 'dinGui1'].forEach(function (id) { brfNut(b, id, function () { dinGuiNhaIn(d); }); });
  brfNut(b, 'dinChep', function () { dinChep(d); });
  brfNut(b, 'dinChiaSe', function () { dinChiaSe(d); });
  brfNut(b, 'dinTat', async function () {
    if (await confirmSheet('Tắt link gửi nhà in?', 'Nhà in mở lại link này sẽ không xem được nữa. Báo giá đã nhận vẫn còn.', 'Tắt link') && BRF.d === d) brfLam('tat_link', t, 'Đã tắt link.', DIN_P);
  });
  brfNut(b, 'dinDuyet', async function () {
    var ds = x.bao_gia.filter(function (g) { return g.tt === 'Chờ duyệt'; }), ma = (ds[0] || {}).ma;
    if (ds.length > 1) ma = await hoiChon('Duyệt giá của nhà in nào', '', ds.map(function (g) { return { k: g.ma, nhan: g.nha_in + ': ' + money(g.tong) + ' đ', mo_ta: [g.don_gia ? dinSo(g.don_gia) + ' đ một cái' : '', dinLech(g.lech)].filter(Boolean).join(', ') }; }));
    if (ma && BRF.d === d) dinDuyetGia(d, ma, ds.length > 1);
  });
  brfNut(b, 'dinChe', function () { lyDo('chua_dong_y', 'Chưa đồng ý giá này', 'Designer nhận lý do để hỏi lại hoặc hỏi nhà in khác.', 'Ví dụ: cao hơn lần trước, hỏi thêm nhà in khác', 'Gửi designer', 'Đã báo designer.'); });
  brfNut(b, 'dinDoi', function () { lyDo('doi_gia', 'Nhà in đổi giá', 'Giá đã duyệt thôi dùng. Ghi báo giá mới rồi Thu mua duyệt lại.', 'Ví dụ: tăng số lượng lên 2.000', 'Mở lại báo giá', 'Đã mở lại. Ghi báo giá mới.'); });
  brfNut(b, 'dinSuaMau', function () {
    lyDo('sua_mau', 'Đổi file, kích thước', 'Brief quay lại bước thiết kế: sửa kích thước, nộp file mới rồi duyệt lại mẫu.' + (x.bao_gia.some(function (g) { return g.tt === 'Chờ duyệt' || g.tt === 'Đã duyệt'; }) ? ' Báo giá theo mẫu cũ thôi dùng.' : '') + (x.link ? ' Link đã gửi nhà in giữ nguyên.' : ''),
      'Ví dụ: đổi kích thước thành 20 x 12 cm', 'Mở lại để sửa', 'Đã mở lại. Sửa rồi nộp file mới.');
  });
  brfNut(b, 'dinThoi', function () { lyDo('khong_in', 'Không in nữa', 'File và báo giá vẫn xem lại được, sau này in thì bấm In lại mẫu này.', 'Lý do không in', 'Không in nữa', 'Đã đóng việc in.'); });
  brfNut(b, 'dinDat', async function () {
    var g = x.bao_gia.filter(function (y) { return y.tt === 'Đã duyệt'; })[0] || {}, n = await hoiNgay(g.ngay_giao || brfCong(today(), 7), 'Nhà in hẹn giao ngày nào');
    if (n && BRF.d === d) brfLam('da_dat', Object.assign({ ngay_giao: n }, t), 'Đã ghi đặt in.', DIN_P);
  });
  brfNut(b, 'dinLai', function () { dinInLai(d); });
  brfNut(b, 'dinDon', function () { bgmTuBrief(d.name); });
  brfNut(b, 'dinMoDon', function () { poXem = x.don_mua; go(scrDonMuaXem); });
}
async function dinChep(d) { toast(await bdChepChu(dinLoiNho(d)) ? (navigator.share ? 'Đã chép. Dán vào Zalo, hoặc bấm Chia sẻ link.' : 'Đã chép. Mở Zalo, dán vào khung chat với nhà in.') : 'Máy không cho chép. Bấm Xem như nhà in rồi chép địa chỉ.', 4000); }
/* Mở bảng chia sẻ của điện thoại để chọn Zalo. Địa chỉ nằm trong chữ: gửi riêng ô url thì Zalo bỏ mất lời nhắn. */
async function dinChiaSe(d) {
  try { await navigator.share({ text: dinLoiNho(d) }); }
  catch (e) { if (!(e && e.name === 'AbortError')) dinChep(d); }
}
/* Màn con của scrBrfXem: đúng những chữ nhà in sẽ thấy, bấm xong có link và lời nhắn để dán vào Zalo. */
function dinGuiNhaIn(d) {
  var x = d.dat_in, nho = brfNho('gui_nha_in', d) || {}, coTep = brfTepCua(d, +d.vong).length;
  var o = function (id, nhan, phu, v, goiY) { return '<label class="brf-n" for="' + id + '" style="display:block">' + nhan + ' <span>' + phu + '</span></label><textarea class="nt" id="' + id + '" style="margin:0;min-height:76px" placeholder="' + goiY + '">' + h(v) + '</textarea>'; };
  var k = hopKhung('Gửi nhà in', '<div class="brf-g" style="margin-top:0">Nhà in thấy: ' + h(d.ten) + ', ' + h(d.kho_chu) + ', ' + (coTep ? 'file in đã duyệt' : 'không có file in') + ', cần trước ' + brfNgay(d.han) + ' và hai ô dưới đây. Giá cũ, đơn khách và báo giá của nhà khác không hiện.</div>' +
    o('dinCl', 'Chất liệu, số lượng', '(bắt buộc)', nho.cl == null ? d.chat_lieu || '' : nho.cl, 'Ví dụ: giấy ivory 300, 1.000 hộp') +
    o('dinQc', 'Quy cách, lưu ý', '(nếu có)', nho.qc == null ? x.link_loi || d.luu_y || '' : nho.qc, 'Ví dụ: in một mặt, cán mờ, ép kim logo, bế thành phẩm'),
    '<button class="btn" data-dintao style="flex:1;margin:0">' + (x.link ? 'Lưu và chép link' : 'Tạo link và chép') + '</button>');
  var doc = function () { return { cl: k.box.querySelector('#dinCl').value, qc: k.box.querySelector('#dinQc').value }; };
  k.box.oninput = function () { brfNho('gui_nha_in', d, doc()); };
  k.box.onclick = async function (e) {
    if (e.target.closest('.x')) return k.dong();
    if (!e.target.closest('[data-dintao]')) return;
    var v = doc();
    if (!v.cl.trim()) return toast('Ghi chất liệu, số lượng để nhà in báo giá.', 4000);
    if (BRF.d !== d) return k.dong();
    if (await brfLam('gui_nha_in', { ma: d.name, ban_luu: d.ban_luu, chat_lieu: v.cl, loi: v.qc }, 'Đã tạo link.', DIN_P)) {
      brfNho('gui_nha_in', d, null); k.dong();
      if (BRF.d && BRF.d.name === d.name && (BRF.d.dat_in || {}).link) dinChep(BRF.d);
    } else if (BRF.d !== d) k.dong();
  };
}
async function dinDuyetGia(d, ma, chac) {
  var g = d.dat_in.bao_gia.filter(function (x) { return x.ma === ma; })[0]; if (!g) return;
  var khac = d.dat_in.bao_gia.filter(function (x) { return x.tt === 'Chờ duyệt' && x.ma !== ma; }).length;
  if (!chac && !(await confirmSheet('Duyệt giá ' + money(g.tong) + ' đ?', g.nha_in + (g.lech != null ? ', đơn giá ' + dinLech(g.lech) : '') + '.' + (khac ? ' ' + khac + ' báo giá kia thành Không chọn.' : '') + ' Designer nhận tin để đặt in.' + (d.dat_in.mo_don ? ' Đơn mua soạn sẵn hiện ngay sau đó.' : ''), 'Duyệt giá'))) return;
  if (BRF.d !== d) return;
  var r = await brfLam('duyet_gia', { ma: d.name, ban_luu: d.ban_luu, dong: ma }, 'Đã duyệt giá, designer nhận tin đặt in.', DIN_P);
  if (r && r.dat_in && r.dat_in.mo_don && r.dat_in.quyen.don_mua) return bgmTuBrief(d.name);
}
/* Bấm trong thân màn. Trả 1 khi đã nhận. */
function dinBam(e, d) {
  var t;
  if ((t = e.target.closest('[data-dinduyet]'))) { dinDuyetGia(d, t.getAttribute('data-dinduyet')); return 1; }
  if ((t = e.target.closest('[data-dintra]'))) {
    var ma = t.getAttribute('data-dintra'), g = d.dat_in.bao_gia.filter(function (x) { return x.ma === ma; })[0], s = ((d.dat_in.soat || {}).gia || {})[ma];
    if (g && s && s.muc_tieu) bdChepChu(dinLoiTraGia(d, g, s.muc_tieu)).then(function (ok) { toast(ok ? 'Đã chép. Mở Zalo, dán vào khung chat với nhà in.' : 'Máy không cho chép.', 4000); });
    return 1;
  }
  if ((t = e.target.closest('[data-dinma]'))) { var mh = t.getAttribute('data-dinma'); brfLam('gan_ma', { ma: d.name, ban_luu: d.ban_luu, ma_hang: mh }, mh ? 'Đã so theo giá cũ của mặt hàng này.' : 'Đã bỏ.', DIN_P); return 1; }
  if ((t = e.target.closest('[data-dinbo]'))) { brfLam('bo_gia', { ma: d.name, ban_luu: d.ban_luu, dong: t.getAttribute('data-dinbo') }, 'Đã bỏ báo giá.', DIN_P); return 1; }
  return 0;
}

/* Hộp ghi một báo giá. Chọn tệp thì hệ thống đọc và chỉ điền vào ô đang trống: chữ người dùng đã gõ không bị thay.
   Bản đang ghi dở giữ ở DIN.g tới khi lưu được, đóng hộp mở lại vẫn còn. */
async function dinGhiGia(d) {
  var c;
  try { c = await brfCai(); } catch (e) { return baoTin(errMsg(e)); }
  if (BRF.d !== d) return;
  if (!DIN.g || DIN.g.brief !== d.name) DIN.g = { brief: d.name, tep: null, nha_in: d.nha_in || '', ten_nha_in: '', so_luong: '', tong: '', ngay_giao: '', ghi_chu: '', ma_hang: '', nhac: [], doc: '' };
  var g = DIN.g, o = function (id, nhan, phu, tt) { return '<label class="brf-n" for="' + id + '" style="display:block">' + nhan + (phu ? ' <span>' + phu + '</span>' : '') + '</label><input class="nt" id="' + id + '" ' + tt + ' style="margin:0;min-height:48px">'; };
  var k = hopKhung('Ghi báo giá nhà in', '<div id="dinTep"></div><div class="brf-n">Nhà in</div><div id="dinNha"></div>' +
    o('dinTong', 'Tổng tiền phải trả', '(đ, đã gồm thuế)', 'data-oso="tien" inputmode="numeric" placeholder="Ví dụ: 6.960.000"') +
    o('dinSl', 'Số lượng', '(nếu có, để so giá một cái)', 'data-oso="tien" inputmode="numeric" placeholder="Ví dụ: 1.000"') +
    '<div class="brf-n">Nhà in hẹn giao <span>(nếu có)</span></div><div id="dinNgay"></div>' + o('dinGhi', 'Ghi chú', '(nếu có)', 'placeholder="Ví dụ: giá chưa gồm phí giao"'),
    '<button class="btn" data-dinluu style="flex:1;margin:0">' + (d.dat_in.quyen.duyet_gia || c.thu_mua ? 'Lưu báo giá' : 'Gửi Thu mua duyệt') + '</button>');
  var tim = function (q) { return k.box.querySelector(q); }, O = { dinTong: 'tong', dinSl: 'so_luong', dinGhi: 'ghi_chu' };
  var doc = function () { Object.keys(O).forEach(function (id) { g[O[id]] = tim('#' + id).value; }); };
  var ve = function () {
    var ni = (c.nha_in || []).filter(function (x) { return x.name === g.nha_in; })[0];
    tim('#dinTep').innerHTML = (g.tep ? '<div class="brf-tep"><span aria-hidden="true">📎</span><span style="flex:1;min-width:0">' + h(g.tep.ten) + '</span><button class="btn gh brf-nho" data-dintep>Đổi tệp</button></div>'
      : '<button class="btn gh" data-dintep style="margin:0">📎 Chọn ảnh, PDF báo giá</button><div class="brf-g">Hệ thống đọc và điền giúp các ô bên dưới. Không có tệp thì điền tay.</div>') +
      (g.doc === 'dang' ? '<div class="din-n">Đang đọc báo giá, thường dưới một phút. Điền tay trước cũng được.</div>' : g.doc === 'loi' ? '<div class="din-n w">' + h(g.loi) + '</div>' : g.doc === 'xong' ? '<div class="din-n">Đã đọc xong. So lại số với tờ báo giá trước khi lưu.</div>' : '') +
      (g.nhac || []).map(function (x) { return '<div class="din-n w">' + h(x) + '</div>'; }).join('');
    tim('#dinNha').innerHTML = brfOChon('dinChonNha', ni ? ni.ten : g.ten_nha_in, 'Chọn nhà in', !ni && g.ten_nha_in ? 'Chưa có trong danh mục nhà cung cấp' : '');
    tim('#dinNgay').innerHTML = brfOChon('dinChonNgay', g.ngay_giao ? brfNgay(g.ngay_giao) : '', 'Chọn ngày');
  };
  var dien = function () { Object.keys(O).forEach(function (id) { tim('#' + id).value = g[O[id]] || ''; }); };
  dien(); ve();
  var song = function () { return DIN.g === g && k.box.parentNode && k.box.parentNode.parentNode; };
  k.box.oninput = doc;
  k.box.onclick = async function (e) {
    if (e.target.closest('.x')) { doc(); return k.dong(); }
    if (e.target.closest('[data-dintep]')) {
      var kho = [];
      return brfChonTep(kho, function () {
        if (!kho.length || DIN.g !== g) return;
        if (kho.length > 1) toast('Mỗi báo giá một tệp, đã lấy tệp đầu.', 4000);
        g.tep = kho[0]; g.nhac = []; if (song()) { doc(); ve(); }
        dinDocGia(d, g, function () { if (!song()) return; var cu = {}; Object.keys(O).forEach(function (id) { cu[id] = tim('#' + id).value; });
          Object.keys(O).forEach(function (id) { if (!cu[id] && g[O[id]]) tim('#' + id).value = g[O[id]]; else g[O[id]] = cu[id]; }); ve(); });
      });
    }
    if (e.target.closest('#dinChonNha')) {
      doc();
      var ds = [{ value: '', label: 'Nhà in mới, ghi tên', phu: 'Chưa có trong danh mục nhà cung cấp' }].concat((c.nha_in || []).map(function (x) { return { value: x.name, label: x.ten || x.name, phu: x.nhom || '' }; }));
      return sheet('Nhà in', ds, g.nha_in, async function (it) {
        if (it.value) { g.nha_in = it.value; g.ten_nha_in = ''; }
        else { var v = await hoiChu('Tên nhà in', '', g.ten_nha_in, { goi_y: 'Ví dụ: In Bao Bì Mẫu', bat_buoc: 1 }); if (!v) return; g.nha_in = ''; g.ten_nha_in = v; }
        if (song()) ve();
      }, 'tim');
    }
    if (e.target.closest('#dinChonNgay')) { doc(); return pickDate(g.ngay_giao || brfCong(today(), 7), function (v) { g.ngay_giao = v || ''; if (song()) ve(); }, 'Nhà in hẹn giao ngày nào'); }
    if (!e.target.closest('[data-dinluu]')) return;
    doc();
    if (!g.nha_in && !g.ten_nha_in) return toast('Chọn nhà in.', 4000);
    if (!(+slDoc(g.tong) > 0)) return toast('Ghi tổng tiền phải trả, đã gồm thuế.', 4000);
    if (BRF.d !== d) return k.dong();
    var gui = { nha_in: g.nha_in, ten_nha_in: g.ten_nha_in, so_luong: g.so_luong ? slDoc(g.so_luong) : '', tong: slDoc(g.tong), ngay_giao: g.ngay_giao, ghi_chu: g.ghi_chu, ma_hang: g.ma_hang };
    if (await brfLam('them_gia', { ma: d.name, ban_luu: d.ban_luu, du_lieu: JSON.stringify(gui), tep: g.tep ? g.tep.ma : '' }, c.thu_mua ? 'Đã lưu báo giá.' : 'Đã gửi Thu mua duyệt giá.', DIN_P)) { DIN.g = null; k.dong(); }
    else if (BRF.d !== d) k.dong();
  };
}
/* Xếp lượt đọc rồi hỏi kết quả. Đổi tệp giữa chừng thì lượt cũ bỏ. */
async function dinDocGia(d, g, xong) {
  var tep = g.tep, r;
  if (!/\.(pdf|jpe?g|png|webp)$/i.test(tep.ten || '')) { g.doc = 'loi'; g.loi = 'Tệp này hệ thống không đọc được, điền tay các ô bên dưới.'; return xong(); }
  g.doc = 'dang'; xong();
  try { r = await api('vagabond.dat_in.doc_gia', { ma: d.name, tep: tep.ma }); }
  catch (e) { if (g.tep === tep) { g.doc = 'loi'; g.loi = errMsg(e); xong(); } return; }
  for (var i = 0; i < 60; i++) {
    await new Promise(function (ok) { setTimeout(ok, i < 5 ? 1500 : 3000); });
    if (DIN.g !== g || g.tep !== tep) return;
    var kq;
    try { kq = await api('vagabond.dat_in.ket_qua_doc', { luot: r.luot }); } catch (e) { continue; }
    if (DIN.g !== g || g.tep !== tep) return;
    if (kq.trang_thai === 'dang') continue;
    if (kq.trang_thai !== 'xong') { g.doc = 'loi'; g.loi = (kq.loi || 'Chưa đọc được.') + ' Điền tay các ô bên dưới.'; return xong(); }
    var v = kq.kq;
    g.doc = 'xong'; g.nhac = v.nhac || [];
    if (!g.nha_in && !g.ten_nha_in) { if (v.nha_in) g.nha_in = v.nha_in; else g.ten_nha_in = v.ten_nha_in || ''; }
    ['so_luong', 'tong', 'ngay_giao'].forEach(function (o) { if (!g[o] && v[o]) g[o] = o === 'ngay_giao' ? v[o] : String(Math.round(v[o])); });
    if (v.ma_hang) g.ma_hang = v.ma_hang;
    return xong();
  }
  g.doc = 'loi'; g.loi = 'Đọc lâu quá chưa xong. Điền tay các ô bên dưới.'; xong();
}
async function dinInLai(d) {
  /* Mẫu từng in cho đơn khách: hỏi đơn lần này, brief mới duyệt sẵn nên không sửa lại được. */
  var cho = d.dung_cho, don = '';
  if (cho === 'In cho đơn khách') {
    cho = await hoiChon('Lần này in cho ai', '', [{ k: 'In cho đơn khách', nhan: 'Đơn khách khác', mo_ta: 'Ghi mã đơn ở bước sau' }, { k: 'Tiệm dùng', nhan: 'Tiệm dùng', mo_ta: 'Chi phí của tiệm' }, { k: 'In để tặng', nhan: 'In để tặng', mo_ta: 'Ghi thẳng chi phí, không nhập kho' }]);
    if (!cho || BRF.d !== d) return;
    if (cho === 'In cho đơn khách') {
      don = await hoiChu('Đơn của khách lần này', 'Lần trước in cho ' + (d.don_khach || 'đơn chưa ghi mã') + '.', brfNho('in_lai_don', d), { goi_y: 'Mã đơn hoặc tên sự kiện', bat_buoc: 1, nut: 'Tiếp' });
      if (!don || BRF.d !== d) return;
      brfNho('in_lai_don', d, don);
    }
  }
  var v = await hoiChu('In lại mẫu này', (d.dat_in.nen_dat ? d.dat_in.nen_dat + ' ' : '') + 'Dùng đúng file đã duyệt, vào thẳng bước báo giá. Ghi chất liệu và số lượng lần này.', brfNho('in_lai', d) || d.chat_lieu, { goi_y: 'Ví dụ: giấy ivory 300, 2.000 hộp', bat_buoc: 1, nut: 'Chọn ngày cần hàng' });
  if (!v || BRF.d !== d) return;
  brfNho('in_lai', d, v);
  var n = await hoiNgay(brfCong(today(), 14), 'Cần có hàng trước ngày nào');
  if (!n || BRF.d !== d) return;
  /* Một khoá cho một lần in lại: gửi hỏng rồi bấm lại vẫn một brief. */
  DIN.khoa = DIN.khoa || {};
  var kh = DIN.khoa[d.name] = DIN.khoa[d.name] || Date.now().toString(36) + Math.random().toString(36).slice(2, 10), r;
  if (BRF.dang) return;
  var top = S.stack[S.stack.length - 1];
  BRF.dang = 1; busy(1);
  try { r = await api('vagabond.dat_in.in_lai', { ma: d.name, chat_lieu: v, han: n, khoa_tao: kh, dung_cho: cho, don_khach: don }); }
  catch (e) { return baoTin(errMsg(e)); } finally { BRF.dang = 0; busy(0); }
  delete DIN.khoa[d.name]; brfNho('in_lai', d, ''); brfNho('in_lai_don', d, '');
  toast('Đã mở việc in lại, ' + r.ten_lam + ' xin báo giá.', 4000);
  if (S.stack[S.stack.length - 1] === top && BRF.d === d) go(function () { return scrBrfXem(r.name); });
}

/* ================= v954 Kế hoạch marketing (anh Việt 22/12/2026) =================

   Phần hai của app Marketing. Bốn màn: danh sách kế hoạch (scrKmk), lịch các dịp (scrKmkLich),
   form lập hoặc sửa (scrKmkSoan, bản nháp tự lưu ở 48) và một kế hoạch (scrKmkXem): việc theo ngày,
   ngân sách, khoản đã chi. Mẫu việc, lịch âm, quyền do máy chủ quyết (ke_hoach_marketing.py). */

var KMK = { cai: null, tt: 'mo', mau: '', khoang: '', tim: '', trang: 1, f: null, d: null, lich: null, loaiDip: 'chinh', lx: 'thang', lm: '', lh: '', sv: null, sc: null, cuaToi: 0 };
var kmkKhoiPhuc = null;
var KMK_MAU = { 'Chờ giám đốc': 'w', 'Trả lại': 'r', 'Đang chạy': 'w', 'Đã xong': 'g', 'Đã huỷ': 'n' };

/* Địa chỉ /ke-hoach-marketing?mo=<mã> từ tin Zalo: mở thẳng đúng kế hoạch. THUẦN. */
function kmkMoTuDiaChi(tim, duong) {
  if (String(duong || '').replace(/\/+$/, '') !== '/ke-hoach-marketing') return '';
  var mo = '';
  try { mo = new URLSearchParams(String(tim || '')).get('mo') || ''; } catch (e) { return ''; }
  mo = String(mo).trim();
  return /^[A-Za-z0-9-]{3,40}$/.test(mo) ? mo : '';
}
var KMK_MO = '';
try { KMK_MO = kmkMoTuDiaChi(location.search, location.pathname); } catch (eKmkMo) { KMK_MO = ''; }

/* 'còn 12 ngày', 'hôm nay', 'đã qua 3 ngày'. THUẦN. */
function kmkCon(n) { n = +n || 0; return n > 1 ? 'còn ' + n + ' ngày' : n === 1 ? 'ngày mai' : n === 0 ? 'hôm nay' : 'đã qua ' + (-n) + ' ngày'; }
/* 'T7 06/02/2027'. THUẦN. */
function kmkNgayNam(iso) { return iso ? brfNgay(iso) + '/' + String(iso).slice(0, 4) : ''; }
/* Việc theo mẫu với ngày cụ thể để xem trước; việc lỡ ngày dồn về hôm nay, đúng luật viec_tu_mau ở máy chủ. THUẦN. */
function kmkXemTruoc(mau, ngay, homNay) {
  if (!mau || !ngay) return [];
  return (mau.viec || []).map(function (v) { var n = brfCong(ngay, -v.lech); return { ten: v.ten, han: n < homNay ? homNay : n, don: n < homNay }; });
}
/* Ô còn thiếu trên form, cùng luật với ke_hoach_marketing.thieu. THUẦN. */
function kmkThieu(f, homNay) {
  var ra = [];
  if (!f.mau) ra.push('Mẫu việc');
  if (!String(f.ten || '').trim()) ra.push('Tên kế hoạch');
  if (!f.ngay) ra.push('Ngày chính');
  else if (f.ngay < homNay && f.ngay !== f.ngay_cu) ra.push('Ngày chính (ngày đã qua)');
  if (!f.name && !f.nguoi) ra.push('Người phụ trách');
  return ra;
}
function kmkCss() {
  brfCss();
  if (document.getElementById('kmkCss')) return;
  var s = document.createElement('style'); s.id = 'kmkCss';
  s.textContent = '.kmk-v{height:8px;border-radius:4px;background:#e6eaf0;overflow:hidden;margin-top:8px}.kmk-v i{display:block;height:100%;background:#0f7a43}.kmk-v.qua i{background:#c0262b}' +
    '.kmk-x{flex:none;width:44px;height:44px;margin:-8px 0 0 -8px;border:0;background:transparent;padding:0;display:flex;align-items:center;justify-content:center;cursor:pointer}' +
    '.kmk-x span{width:26px;height:26px;border-radius:8px;border:2px solid #667085;box-sizing:border-box;display:flex;align-items:center;justify-content:center;color:#fff;font-size:16px;font-weight:700;background:#fff}' +
    '.kmk-x.ok span{background:#0f7a43;border-color:#0f7a43}.kmk-x[disabled]{cursor:default;opacity:.55}' +
    '.kmk-w{display:flex;flex-direction:row;gap:6px;align-items:flex-start;padding:12px 0;border-bottom:1px solid #eef0f4}.kmk-w:last-child{border-bottom:0}' +
    '.kmk-w .nd{flex:1;min-width:0}.kmk-w.ok .brf-t{color:#5a6070;font-weight:500;text-decoration:line-through}' +
    '.kmk-n{flex:0 0 62px;text-align:center}.kmk-n b{display:block;font-size:17px}.kmk-n span{font-size:13px;color:#5a6070}' +
    '.kmk-2{display:flex;flex-direction:row;gap:12px;margin-top:12px}.kmk-2>div{flex:1;min-width:0;font-size:13px;color:#5a6070}.kmk-2 b{display:block;font-size:16px;color:#101828;margin-top:2px}.kmk-2 b.do{color:#a82626}';
  document.head.appendChild(s);
}
async function kmkCai() {
  if (!KMK.cai) KMK.cai = await api('vagabond.ke_hoach_marketing.cai_dat', {});
  return KMK.cai;
}
/* Ba mục đầu màn: Kế hoạch, Lịch, Ý tưởng (chỉ người lập kế hoạch). */
function kmkMuc(o) {
  return '<div class="brf-c" style="margin-bottom:10px">' + posChipNut('data-kmkmuc="ke"', 'Kế hoạch', o === 'ke', false, '#121619') + posChipNut('data-kmkmuc="lich"', '🗓️ Lịch', o === 'lich', false, '#121619') + posChipNut('data-kmkmuc="y"', '💡 Ý tưởng', o === 'y', false, '#121619') + '</div>';
}
/* Lịch đứng ngang hàng danh sách: Quay lại từ đây về trang chủ, không chồng màn. */
function kmkMucBam(e) {
  var t = e.target.closest('[data-kmkmuc]'); if (!t) return false;
  var m = t.getAttribute('data-kmkmuc');
  if (m === 'lich') go(function () { return scrKmkLich(); }, true); else if (m === 'y') go(function () { return scrKmkY(); }, true); else go(function () { return scrKmk(); }, true);
  return true;
}

/* ---------------- danh sách ---------------- */
function kmkCongCu(kq, cai) {
  var tt = [['mo', 'Đang mở'], ['tre', 'Có việc trễ'], ['Chờ giám đốc', 'Chờ giám đốc'], ['Trả lại', 'Trả lại'], ['Đang chạy', 'Đang chạy'], ['Đã xong', 'Đã xong'], ['Đã huỷ', 'Đã huỷ']];
  return { ma: 'kmk',
    ho: [
      { k: 'tt', nhieu: 1, ds: tt.map(function (x) { return { k: x[0], ten: x[1] }; }), dem: kq.dem_tt, chon: KMK.tt, tatCa: 'Mọi trạng thái', mau: '#0d9488' },
      { k: 'mau', nhieu: 1, ds: (cai.mau || []).map(function (x) { return { k: x.k, ten: x.ten }; }), dem: kq.dem_mau, chon: KMK.mau, tatCa: 'Mọi mẫu' },
      { k: 'khoang', ds: [{ k: 'thang_nay', ten: 'Tháng này' }, { k: 'thang_sau', ten: 'Tháng sau' }], chon: KMK.khoang, tatCa: 'Mọi ngày', mau: '#b45309' }
    ],
    tim: { gt: KMK.tim, goiY: 'Tìm tên kế hoạch' } };
}
function kmkDong(r) {
  var dong = r.trang_thai === 'Đã xong' || r.trang_thai === 'Đã huỷ';
  return '<div class="brf-d" role="button" tabindex="0" data-phim="1" data-kmk="' + h(r.name) + '">' +
    '<div class="kmk-n"><b>' + h(brfNgay(r.ngay).slice(3)) + '</b><span>' + h(brfNgay(r.ngay).slice(0, 2)) + '</span></div>' +
    '<div style="flex:1;min-width:0"><div class="brf-t">' + h(r.ten) + '</div>' +
    '<div class="brf-c" style="gap:6px;margin-top:6px"><span class="st brf-tt ' + (KMK_MAU[r.trang_thai] || 'n') + '">' + h(r.trang_thai) + '</span>' +
    (r.so_tre ? '<span class="st brf-tt r">' + r.so_tre + ' việc trễ</span>' : '') + '</div>' +
    '<div class="brf-p">' + h([r.ten_mau, dong ? '' : kmkCon(r.con_ngay), r.so_xong + '/' + r.so_viec + ' việc xong'].filter(Boolean).join(' · ')) + '</div>' +
    (r.tiep ? '<div class="brf-p" style="margin-top:0">' + h('Việc kế tiếp: ' + r.tiep.ten + ', hạn ' + brfNgay(r.tiep.han)) + '</div>' : '') + '</div></div>';
}
/* v1229 (anh Việt 30/12/2026 "không biết bánh nào còn"): bánh mùa còn bán, nên đăng món nào, ngay trên Kế hoạch marketing.
   Máy chủ quyết nhóm và số (ke_hoach_marketing.banh_con), màn chỉ vẽ. Chỉ người soạn thấy. */
var KMK_NEN = { day: 'r', ban: 'g', dem: 'w', ngung: 'n' };
function kmkBanh(kq) {
  if (!kq || !(kq.ds || []).length) return '';
  var ten = {}; (kq.nen || []).forEach(function (x) { ten[x.k] = x.ten; });
  var dong = function (d) {
    var phu = [d.chua_so ? 'Chưa biết còn bao nhiêu' : 'Còn bán ' + money(d.con), 'đã bán ' + money(d.da_ban), d.nhip == null ? '' : 'khách đặt ' + String(d.nhip).replace('.', ',') + ' cái/ngày'].filter(Boolean).join(' · ');
    var vi = d.nen === 'day' ? 'Có thể thừa ' + money(d.thua) + ' cái khi hết mùa' : d.nen === 'dem' ? 'Số chưa chắc: ' + d.dem_cu : d.nen === 'ngung' ? (d.con <= 0 ? 'Đã hết' : !d.tren_web ? 'Web đang tắt món này' : 'Còn chưa đủ bán một ngày') : '';
    return '<div class="brf-r" style="align-items:flex-start">' + bsAnh({ doi: { anh: d.hinh } }) + '<div style="flex:1;min-width:0"><div class="brf-t">' + h(d.ten) + '</div>' +
      '<div style="margin:6px 0 2px"><span class="st brf-tt ' + KMK_NEN[d.nen] + '">' + h(ten[d.nen]) + '</span></div><div class="brf-p" style="margin-top:4px">' + h(phu) + (vi ? '<br>' + h(vi) : '') + '</div>' +
      (d.nen === 'day' || d.nen === 'ban' ? '<div class="brf-c" style="margin-top:8px"><button class="btn gh brf-nho" data-kmkbanh="' + h(d.ma) + '">Soạn bài nháp</button></div>' : '') + '</div></div>';
  };
  var dau = kq.ds.slice(0, 3), sau = kq.ds.slice(3);
  return '<div class="card" style="padding:4px 14px 8px;margin-top:12px"><div style="padding:10px 0 2px;font-size:16px;font-weight:700">Bánh mùa còn bán</div>' + dau.map(dong).join('') +
    (sau.length ? '<details><summary style="min-height:44px;display:flex;align-items:center;font-size:14px;font-weight:600;color:#0B7C93;cursor:pointer">Xem thêm ' + sau.length + ' món</summary>' + sau.map(dong).join('') + '</details>' : '') + '</div>';
}
async function kmkSoanBanh(ma) {
  var r;
  busy(true);
  try { r = await api('vagabond.ke_hoach_marketing.soan_bai_banh', { ma: ma }); } catch (e) { busy(false); return toast(errMsg(e), 5000); }
  busy(false);
  go(function () { return scrBaiDangSoan(r.bai); });
}
async function scrKmk() {
  if (KMK_MO) {
    var mo = KMK_MO; KMK_MO = '';
    return go(function () { return scrKmkXem(mo); });
  }
  var tieu = 'Kế hoạch marketing', con = vgbManNay(scrKmk), kq, cai, banh = null;
  kmkCss();
  brfTai(tieu, 'Đang đọc kế hoạch...');
  try {
    cai = await kmkCai();
    kq = await api('vagabond.ke_hoach_marketing.danh_sach', { trang_thai: KMK.tt, mau: KMK.mau, khoang: KMK.khoang, tim: KMK.tim, trang: KMK.trang });
    if (kq.soan && KMK.trang === 1) try { banh = await api('vagabond.ke_hoach_marketing.banh_con', {}); } catch (e) { banh = null; }
  } catch (e) { if (con()) brfLoi(tieu, e, function () { scrKmk(); }); return; }
  if (!con()) return;
  var cc = kmkCongCu(kq, cai), trong = !(kq.dem_tt || {}).tat_ca && !KMK.mau && !KMK.khoang && !KMK.tim, coLoc = KMK.mau || KMK.khoang || KMK.tim || KMK.tt !== 'mo';
  var html = (kq.soan ? kmkMuc('ke') : '') + kmkBanh(banh) + dsCongCu(cc) + (kq.ds.length ? '<div class="card" style="padding:2px 14px">' + kq.ds.map(kmkDong).join('') + '</div>'
    : '<div class="emp"><div class="e1">🗓️</div><div class="e2">' + (trong
      ? (kq.soan ? 'Chưa có kế hoạch nào. Bấm Lịch để chọn dịp sắp tới, hoặc bấm Lập kế hoạch.' : 'Chưa có kế hoạch nào giao việc cho bạn.')
      : (coLoc ? 'Không có kế hoạch khớp bộ lọc. Bấm Mọi trạng thái, Mọi mẫu, Mọi ngày hoặc xoá ô tìm.' : 'Không còn kế hoạch nào đang mở. Bấm Mọi trạng thái để xem kế hoạch đã xong.')) + '</div></div>') +
    (kq.trang > 1 || kq.con_nua ? '<div class="brf-f" style="margin-top:10px"><button class="btn gh" id="kmkTruoc"' + (kq.trang > 1 ? '' : ' disabled') + '>Trang trước</button>' +
      '<button class="btn gh" id="kmkSau"' + (kq.con_nua ? '' : ' disabled') + '>Trang sau</button></div>' : '');
  var b = frame(tieu, html, kq.soan ? { footer: '<button class="btn" id="kmkMoi" style="margin:0">＋ Lập kế hoạch</button>' } : null);
  b.onclick = function (e) {
    if (kmkMucBam(e)) return;
    var t = e.target.closest('[data-kmkbanh]');
    if (t) return kmkSoanBanh(t.getAttribute('data-kmkbanh'));
    t = e.target.closest('[data-kmk]');
    if (t) { var ma = t.getAttribute('data-kmk'); go(function () { return scrKmkXem(ma); }); }
  };
  brfNut(b, 'kmkMoi', function () { kmkMoi(); });
  brfNut(b, 'kmkTruoc', function () { KMK.trang = Math.max(1, kq.trang - 1); scrKmk(); });
  brfNut(b, 'kmkSau', function () { KMK.trang = kq.trang + 1; scrKmk(); });
  dsCongCuNoi(b, cc, function (k, v) {
    if (k === 'tt' || k === 'mau' || k === 'khoang' || k === 'tim') KMK[k] = v || '';
    KMK.trang = 1;
    scrKmk();
  });
}

/* ---------------- lịch dịp ---------------- */
function kmkLocDip(ds, loai) {
  return (ds || []).filter(function (x) { return locQua(loai, function (k) { return k === 'tat' || (k === 'chinh' ? x.loai !== 'Ngày đôi' : x.loai === k); }); });
}
async function scrKmkLich() {
  var tieu = 'Kế hoạch marketing', con = vgbManNay(scrKmkLich), kq;
  kmkCss();
  if (KMK.lx !== 'dip') return kmkTaiKy(tieu, con);
  brfTai(tieu, 'Đang đọc lịch dịp...');
  try { kq = await api('vagabond.ke_hoach_marketing.lich', {}); }
  catch (e) { if (con()) brfLoi(tieu, e, function () { scrKmkLich(); }); return; }
  if (!con()) return;
  KMK.lich = kq.ds;
  kmkVeLich();
}
function kmkVeLich() {
  var hn = today(), ds = kmkLocDip(KMK.lich, KMK.loaiDip), loai = [['chinh', 'Dịp chính']].concat(['Tặng quà', 'Âm lịch', 'Nghỉ lễ', 'Ngày đôi'].map(function (x) { return [x, x]; }), [['tat', 'Tất cả']]);
  var html = kmkMuc('lich') + kmkLichDoan() + '<div style="margin:10px 0">' + locGon([{ ten: 'Loại dịp', tap: KMK.loaiDip === 'tat' ? '' : KMK.loaiDip, html: kmHangChip(loai.map(function (x) {
    return posChipNut('data-kmkloai="' + x[0] + '"', x[1] + ' (' + kmkLocDip(KMK.lich, x[0]).length + ')', KMK.loaiDip === x[0], false, '#0d9488');
  }).join('')) }]) + '</div>' + (ds.length ? '<div class="card" style="padding:2px 14px">' + ds.map(function (x) {
    var i = KMK.lich.indexOf(x), nen = x.ke_hoach.length ? '' : x.bat_dau > hn ? 'Nên bắt đầu từ ' + brfNgay(x.bat_dau) : 'Nên bắt đầu ngay';
    return '<div class="brf-r"><div class="kmk-n"><b>' + h(brfNgay(x.ngay).slice(3)) + '</b><span>' + h(brfNgay(x.ngay).slice(0, 2)) + '</span></div><div style="flex:1;min-width:0"><div class="brf-t">' + h(x.ten) + '</div>' +
      '<div class="brf-p">' + h([x.loai, kmkCon(x.con)].join(' · ')) + (nen ? '<br>' + h(nen) : '') + '</div>' +
      '<div class="brf-c" style="margin-top:8px">' + x.ke_hoach.map(function (k) { return '<button class="btn gh brf-nho" data-kmkmo="' + h(k.name) + '">Mở: ' + h(k.ten.length > 26 ? k.ten.slice(0, 25) + '…' : k.ten) + '</button>'; }).join('') +
      '<button class="btn gh brf-nho" data-kmkdip="' + i + '">' + (x.ke_hoach.length ? 'Lập thêm' : 'Lập kế hoạch') + '</button></div></div></div>';
  }).join('') + '</div>' : '<div class="emp"><div class="e1">🗓️</div><div class="e2">Không có dịp nào loại này trong 13 tháng tới.</div></div>') +
    '<div class="brf-g">Lịch âm hệ thống tự tính. Dịp riêng của tiệm thì bấm Lập kế hoạch rồi chọn Ngày chính.</div>';
  var b = frame('Kế hoạch marketing', html, { footer: '<button class="btn" id="kmkMoi" style="margin:0">＋ Lập kế hoạch</button>' });
  b.onclick = function (e) {
    var t;
    if (kmkMucBam(e) || kmkLichBam(e)) return;
    if ((t = e.target.closest('[data-kmkloai]'))) { KMK.loaiDip = t.getAttribute('data-kmkloai'); return kmkVeLich(); }
    if ((t = e.target.closest('[data-kmkmo]'))) { var ma = t.getAttribute('data-kmkmo'); return go(function () { return scrKmkXem(ma); }); }
    if ((t = e.target.closest('[data-kmkdip]'))) { var x = KMK.lich[+t.getAttribute('data-kmkdip')]; kmkMoi({ mau: x.mau, ten: x.ten + ' ' + x.ngay.slice(0, 4), ngay: x.ngay }); }
  };
  brfNut(b, 'kmkMoi', function () { kmkMoi(); });
}

/* ---------------- v964 lịch nhìn cả tháng, cả quý ----------------
   Anh Việt 22/12/2026: nhìn cả tháng, cả quý để biết ngày nào trống chưa lên bài thì nhét việc vào.
   Màu ô và số ngày trống do máy chủ tính (ke_hoach_marketing.lich_ky), màn không tự đếm. */
var KMK_LM = { chac: ['#d1fadf', '#05603a', 'Đã đăng, đã hẹn'], dang_soan: ['#fef0c7', '#7a2e0e', 'Đang soạn, chờ duyệt'], trong: ['#fff', '#101828', 'Còn trống'], qua: ['#f2f4f7', '#5a6070', ''] };
function kmkLichDoan() { return bdPhanDoan('data-kmklx', [['thang', 'Tháng'], ['quy', 'Quý'], ['dip', 'Danh sách dịp']], KMK.lx); }
function kmkLichBam(e) {
  var t = e.target.closest('[data-kmklx]'); if (!t) return false;
  KMK.lx = t.getAttribute('data-kmklx'); scrKmkLich(); return true;
}
/* Lưới tuần từ Thứ Hai, liền mạch qua các tháng để cả quý gọn trong một màn. THUẦN. */
function kmkLuoi(ds, veO) {
  var p = ds[0].ngay.split('-'), lech = (new Date(Date.UTC(+p[0], +p[1] - 1, +p[2])).getUTCDay() + 6) % 7, dau = '';
  for (var i = 0; i < lech; i++) dau += '<div></div>';
  return '<div style="display:grid;grid-template-columns:repeat(7,minmax(0,1fr));gap:4px;margin-top:10px">' + ['T2', 'T3', 'T4', 'T5', 'T6', 'T7', 'CN'].map(function (x) {
    return '<div style="text-align:center;font-size:13px;font-weight:700;color:#5a6070;padding:2px 0">' + x + '</div>'; }).join('') + dau + ds.map(veO).join('') + '</div>';
}
function kmkONgay(kq) {
  var quy = kq.xem === 'quy';
  return function (n) {
    var m = KMK_LM[n.muc], hn = n.ngay === kq.hom_nay, d = +n.ngay.slice(8), t = +n.ngay.slice(5, 7), mo = n.viec.filter(function (v) { return !v.xong; }).length;
    var chu = kmkNgayNam(n.ngay) + (n.muc === 'trong' ? ', còn trống' : '') + (n.bai.length ? ', ' + n.bai.length + ' bài' : '') + (mo ? ', ' + mo + ' việc' : '') + n.dip.map(function (x) { return ', ' + x.ten; }).join('');
    return '<button type="button" data-kmkng="' + n.ngay + '" aria-label="' + h(chu) + '" style="min-width:0;box-sizing:border-box;min-height:' + (quy ? 44 : 66) + 'px;padding:4px 2px;border-radius:10px;font:inherit;cursor:pointer;display:flex;flex-direction:' + (quy ? 'row' : 'column') +
      ';align-items:center;justify-content:' + (quy ? 'center' : 'flex-start') + ';gap:' + (quy ? 3 : 1) + 'px;background:' + m[0] + ';color:' + m[1] + ';border:' + (hn ? '2px solid #0B7C93' : n.muc === 'trong' ? '1.5px dashed #98a2b3' : '1px solid transparent') + '">' +
      '<b style="font-size:' + (quy && d === 1 ? 13 : 15) + 'px;white-space:nowrap">' + (d === 1 && quy ? '1/' + t : d) + (n.dip.length ? '<span aria-hidden="true" style="color:#b42318">★</span>' : '') + '</b>' +
      (quy ? '' : (n.bai.length ? '<span style="font-size:13px;font-weight:700;white-space:nowrap">' + n.bai.length + ' bài</span>' : '') + (mo ? '<span style="font-size:13px;white-space:nowrap;color:#0B5C6D">' + mo + ' việc</span>' : '')) + '</button>';
  };
}
async function kmkTaiKy(tieu, con) {
  var kq;
  brfTai(tieu, 'Đang đọc lịch...');
  try { kq = await api('vagabond.ke_hoach_marketing.lich_ky', { xem: KMK.lx, moc: KMK.lm, hieu: KMK.lh }); }
  catch (e) { if (con()) brfLoi(tieu, e, function () { scrKmkLich(); }); return; }
  if (con()) kmkVeKy(kq);
}
function kmkVeKy(kq) {
  var o = function (k) { var m = KMK_LM[k]; return '<span style="display:inline-flex;align-items:center;gap:6px"><span style="width:16px;height:16px;box-sizing:border-box;border-radius:5px;background:' + m[0] + ';border:' + (k === 'trong' ? '1.5px dashed #98a2b3' : '1px solid ' + m[1]) + '"></span>' + m[2] + '</span>'; };
  var dip = [], daQua = kq.ngay[kq.ngay.length - 1].ngay < kq.hom_nay;
  kq.ngay.forEach(function (n) { n.dip.forEach(function (x) { dip.push('<div class="brf-r"><div class="kmk-n"><b>' + h(brfNgay(n.ngay).slice(3)) + '</b><span>' + h(brfNgay(n.ngay).slice(0, 2)) + '</span></div><div class="brf-t" style="flex:1;min-width:0;align-self:center">' + h(x.ten) + '</div></div>'); }); });
  var nut = function (id, chu, nhan) { return '<button class="btn gh" id="' + id + '" aria-label="' + nhan + '" style="margin:0;width:44px;min-height:44px;padding:0;font-size:20px">' + chu + '</button>'; };
  var html = kmkMuc('lich') + kmkLichDoan() + '<div style="margin-top:10px">' + locGon([{ ten: 'Thương hiệu', html: kmHangChip([['', 'Tất cả'], ['vagabond', 'The Vagabond'], ['sonneto', 'Sonneto']].map(function (x) { return posChipNut('data-kmklh="' + x[0] + '"', x[1], kq.hieu === x[0], false, '#0d9488'); }).join('')) }]) + '</div>' +
    '<div style="display:flex;flex-direction:row;align-items:center;gap:6px;margin-top:10px">' + nut('kmkKyTruoc', '‹', 'Kỳ trước') + '<div style="flex:1;text-align:center"><b style="font-size:16px">' + h(kq.ten) + '</b><div style="font-size:14px;color:' + (kq.so_trong ? '#93370d' : '#4b5563') + '">' +
    (daQua ? 'Đã qua' : kq.so_trong ? 'Còn ' + kq.so_trong + ' ngày trống từ hôm nay' : 'Không còn ngày trống') + '</div></div>' + nut('kmkKySau', '›', 'Kỳ sau') + '</div>' +
    kmkLuoi(kq.ngay, kmkONgay(kq)) +
    '<div style="display:flex;flex-direction:row;flex-wrap:wrap;gap:8px 14px;font-size:13px;color:#475467;margin:10px 2px">' + ['trong', 'dang_soan', 'chac'].map(o).join('') + '<span><span style="color:#b42318">★</span> Có dịp</span></div>' +
    '<div class="brf-g" style="margin:0 2px 10px">Bấm một ngày để xem bài, việc của ngày đó hoặc thêm vào.</div>' + (dip.length ? '<div class="card" style="padding:2px 14px">' + kmkGon(dip, 'dịp') + '</div>' : '');
  var b = frame('Kế hoạch marketing', html, { footer: '<button class="btn" id="kmkMoi" style="margin:0">＋ Lập kế hoạch</button>' });
  b.onclick = function (e) {
    var t;
    if (kmkMucBam(e) || kmkLichBam(e)) return;
    if ((t = e.target.closest('[data-kmklh]'))) { KMK.lh = t.getAttribute('data-kmklh'); return scrKmkLich(); }
    if ((t = e.target.closest('[data-kmkng]'))) { var ma = t.getAttribute('data-kmkng'); kmkMoNgay(kq, kq.ngay.filter(function (n) { return n.ngay === ma; })[0]); }
  };
  brfNut(b, 'kmkKyTruoc', function () { KMK.lm = kq.truoc; scrKmkLich(); });
  brfNut(b, 'kmkKySau', function () { KMK.lm = kq.sau; scrKmkLich(); });
  brfNut(b, 'kmkMoi', function () { kmkMoi(); });
}
/* Một ngày: dịp, bài, việc đang có; ngày từ hôm nay thì thêm bài hoặc thêm việc. */
function kmkMoNgay(kq, n) {
  var toi = n.ngay >= kq.hom_nay, dong = function (attr, dau, chu, phu, mau) {
    return '<button type="button" ' + attr + ' style="display:flex;flex-direction:row;align-items:center;gap:10px;width:100%;min-height:52px;padding:8px 0;border:0;border-bottom:1px solid #eef0f4;background:none;font:inherit;text-align:left;cursor:pointer"><b style="flex:0 0 48px;font-size:15px">' + h(dau) + '</b>' +
      '<span style="flex:1;min-width:0"><span class="brf-t" style="display:block">' + h(chu) + '</span><span style="display:block;font-size:13px;color:' + (mau || '#4b5563') + '">' + h(phu) + '</span></span><span aria-hidden="true" style="color:#5a6070;font-size:20px">&#8250;</span></button>';
  };
  var html = '<div class="shl" style="flex:1 1 auto;min-height:0;margin:0 -16px;padding:0 16px"><div style="font-size:17px;font-weight:700">' + kmkNgayNam(n.ngay) + '</div>' +
    n.dip.map(function (x, i) { return '<div class="brf-c" style="align-items:center;justify-content:space-between;margin-top:8px"><span style="font-size:15px;font-weight:600">★ ' + h(x.ten) + '</span>' + (toi && !n.ke_hoach.length ? '<button class="btn gh brf-nho" data-kmkndip="' + i + '">Lập kế hoạch</button>' : '') + '</div>'; }).join('') +
    '<div class="brf-n">Bài đăng (' + n.bai.length + ')</div>' + (n.bai.length ? kmkGon(n.bai.map(function (x) { return dong('data-kmknb="' + h(x.name) + '"', x.gio || '--:--', x.tieu_de, bdTtMau(x.trang_thai).ten + (x.kieu === 'Story' ? ' · Story' : '') + (x.hieu === 'sonneto' ? ' · Sonneto' : '')); }), 'bài') : '<div class="brf-g" style="margin-top:0">' + (toi ? 'Ngày này còn trống.' : 'Ngày này không có bài.') + '</div>') +
    (n.ke_hoach.length || n.viec.length ? '<div class="brf-n">Kế hoạch và việc (' + (n.ke_hoach.length + n.viec.length) + ')</div>' + kmkGon(n.ke_hoach.map(function (x) { return dong('data-kmknk="' + h(x.name) + '"', '🎯', x.ten, 'Ngày chính của kế hoạch'); }).concat(n.viec.map(function (x) { return dong('data-kmknk="' + h(x.ma) + '"', x.xong ? '✓' : '○', x.ten, x.ke_hoach + (x.xong ? ' · đã xong' : '')); })), 'việc') : '') +
    (toi ? '<button class="btn" data-kmknsoan="1" style="margin:16px 0 0">＋ Soạn bài cho ngày này' + (n.gio ? ', ' + n.gio : '') + '</button>' + (n.gio ? '' : '<div class="brf-g">Ngày này hết giờ trống nên bài chưa hẹn giờ. Mở bài rồi tự chọn Lúc đăng.</div>') +
      (kq.hieu === 'sonneto' ? '<div class="brf-g">Bài mới là bài The Vagabond cho tới khi chọn chủ đề Sonneto.</div>' : '') +
      '<button class="btn gh" data-kmknviec="1" style="margin:10px 0 0">＋ Thêm việc vào ngày này</button>' : '') + '</div>';
  var ov = crmMoSheet(html);
  ov.onclick = function (e) {
    var t, mo = function (ma) { ov.remove(); go(function () { return scrKmkXem(ma); }); };
    if ((t = e.target.closest('[data-kmknb]'))) { ov.remove(); var bai = t.getAttribute('data-kmknb'); return go(function () { return scrBaiDangSoan(bai); }); }
    if ((t = e.target.closest('[data-kmknk]'))) return mo(t.getAttribute('data-kmknk'));
    if ((t = e.target.closest('[data-kmkndip]'))) { var x = n.dip[+t.getAttribute('data-kmkndip')]; ov.remove(); return kmkMoi({ mau: x.mau, ten: x.ten + ' ' + n.ngay.slice(0, 4), ngay: n.ngay }); }
    if (e.target.closest('[data-kmknsoan]')) return bdMotLan(function () { return kmkSoanNgay(n, ov); });
    if (e.target.closest('[data-kmknviec]')) {
      ov.remove();
      if (!kq.ke_hoach_mo.length) { toast('Chưa có kế hoạch nào đang mở. Lập kế hoạch trước rồi thêm việc.'); return kmkMoi(); }
      return sheet('Thêm việc vào kế hoạch nào', kq.ke_hoach_mo.map(function (k) { return { value: k.name, label: k.ten, phu: 'Ngày chính ' + kmkNgayNam(k.ngay) }; }), '', function (it) {
        KMK.sv = { kh: it.value, ma: '', ten: '', han: n.ngay, nguoi: S.user };
        mo(it.value);
      }, 'tim');
    }
  };
}
async function kmkSoanNgay(n, ov) {
  var con = vgbManNay(), dl;
  try { dl = await api(BD_P + 'tao', { hen_luc: n.gio ? n.ngay + ' ' + n.gio : '' }); } catch (e) { return bdLoi(e); }
  ov.remove();
  if (con()) go(function () { return scrBaiDangSoan(dl.bai.name, dl); });
}

/* ---------------- ý tưởng (y_tuong_marketing.py) ---------------- */
var KMKY = { d: null, nhom: 'bep', f: null };
async function scrKmkY() {
  var tieu = 'Kế hoạch marketing', con = vgbManNay(scrKmkY), kq;
  kmkCss();
  brfTai(tieu, 'Đang đọc ý tưởng...');
  try { kq = await api('vagabond.y_tuong_marketing.danh_sach', {}); }
  catch (e) { if (con()) brfLoi(tieu, e, function () { scrKmkY(); }); return; }
  if (!con()) return;
  KMKY.d = kq;
  kmkVeY();
}
function kmkDongY(y) {
  return '<div class="brf-r"><div style="flex:1;min-width:0"><div class="brf-t">' + h(y.ten) + '</div>' +
    (y.mo ? '<div class="brf-p" style="white-space:pre-line">' + h(y.mo) + '</div>' : '') +
    (y.viet ? '<div class="brf-c" style="margin-top:6px"><span class="st brf-tt g">Có bài ' + h(kmkNgayNam(y.viet).slice(3)) + '</span></div>' : '') +
    '<div class="brf-c" style="margin-top:8px"><button class="btn gh brf-nho" data-kmkyv="' + h(y.k) + '">' + (y.viet ? 'Viết bài nữa' : 'Viết bài') + '</button>' +
    (y.bo ? '<button class="btn gh brf-nho" data-kmkyb="' + h(y.k) + '">Bỏ ý này</button>' : '') + '</div></div></div>';
}
/* v1250: đề xuất của tuần, hệ thống lập sáng thứ Hai (de_xuat_tuan.py). Bấm Viết bài thì cả phòng chung một bài nháp. */
function kmkTuan(t) {
  if (!t || (!t.y.length && !t.ket_luan)) return '';
  return '<div class="brf-n" style="margin:16px 2px 8px">Tuần này nên đăng</div><div class="card" style="padding:2px 14px">' + t.y.map(function (y) {
    return '<div class="brf-r" style="align-items:center">' + anhMon(y.anh) + '<div style="flex:1;min-width:0"><div class="brf-t">' + h(y.ten) + '</div><div class="brf-p" style="margin-top:2px">' + h(y.mo) + '</div>' +
      '<div class="brf-p" style="margin-top:2px">' + h(y.viet ? 'Đã có bài nháp' : y.hen ? 'Nên đăng ' + bdLucChu(y.hen) : 'Bạn tự chọn giờ đăng') + '</div></div>' +
      '<button class="btn gh brf-nho" data-kmkyv="' + h(y.k) + '">' + (y.viet ? 'Mở bài' : 'Viết bài') + '</button></div>';
  }).join('') + (t.y.length ? '' : '<div class="brf-p" style="padding:12px 0">Bánh mùa còn bán đều vừa có bài, tuần này chưa cần thêm.</div>') +
    (t.ket_luan ? '<div class="brf-p" style="padding:4px 0 12px">' + h(t.ket_luan) + '</div>' : '') + '</div>';
}
/* v1367: câu khách hỏi trong chat thành gợi ý bài (khach_hoi.py). Chỉ có con số, không có câu chat hay tên khách. */
function kmkHoi(t) {
  var ds = (t && t.hoi) || [];
  if (!ds.length) return '';
  return '<div class="brf-n" style="margin:16px 2px 8px">Khách đang hỏi trong chat</div><div class="card" style="padding:2px 14px">' + ds.map(function (y) {
    return '<div class="brf-r" style="align-items:center">' + (y.loai === 'mon' ? anhMon(y.anh) : '') + '<div style="flex:1;min-width:0"><div class="brf-t">' + h(y.ten) + '</div><div class="brf-p" style="margin-top:2px;color:#0B5C6D;font-weight:600">' + h(y.mo) + '</div>' +
      '<div class="brf-p" style="margin-top:2px">' + h(y.cach) + '</div><div class="brf-p" style="margin-top:2px">' + h(y.viet ? 'Đã có bài nháp' : y.hen ? 'Nên đăng ' + bdLucChu(y.hen) : 'Bạn tự chọn giờ đăng') + '</div></div>' +
      '<button class="btn gh brf-nho" data-kmkyv="' + h(y.k) + '">' + (y.viet ? 'Mở bài' : 'Viết bài') + '</button></div>';
  }).join('') + '</div>';
}
function kmkVeY() {
  var d = KMKY.d, f = KMKY.f, nh = d.nam.filter(function (g) { return g.k === KMKY.nhom; })[0] || d.nam[0];
  var the = function (ds) { return '<div class="card" style="padding:2px 14px">' + ds.map(kmkDongY).join('') + '</div>'; };
  var dau = function (t) { return '<div class="brf-n" style="margin:16px 2px 8px">' + h(t) + '</div>'; };
  var html = kmkMuc('y') + kmkTuan(d.tuan) + kmkHoi(d.tuan) + (f ? '<div class="card" style="padding:14px;border:1.5px solid #0d9488">' + kmkO('kmkYTen', 'Ý tưởng mới', f.ten, 'Ví dụ: Quay cảnh khách mở hộp quà') +
      kmkO('kmkYMo', 'Cách làm (nếu có)', f.mo, 'Dạng bài, cảnh cần quay') +
      '<div class="brf-f" style="margin-top:12px"><button class="btn gh" id="kmkYThoi">Thôi</button><button class="btn" id="kmkYLuu">Lưu ý tưởng</button></div></div>' : '') +
    (d.luu.length ? dau('Ý đã lưu (' + d.luu.length + ')') + the(d.luu) : '') +
    d.dip.map(function (g) { return dau(g.ten + ' · ' + brfNgay(g.ngay) + ' · ' + kmkCon(g.con)) + the(g.y); }).join('') +
    dau('Quanh năm') + '<div style="margin-bottom:10px">' + locGon([{ ten: 'Nhóm ý', phai: 1, html: kmHangChip(d.nam.map(function (g) { return posChipNut('data-kmkyn="' + h(g.k) + '"', h(g.ten), g === nh, false, '#0d9488'); }).join('')) }]) + '</div>' + the(nh.y);
  var b = frame('Kế hoạch marketing', html, f ? null : { footer: '<button class="btn" id="kmkYMoi" style="margin:0">＋ Lưu ý tưởng mới</button>' });
  b.onclick = function (e) {
    var t;
    if (kmkMucBam(e)) return;
    if ((t = e.target.closest('[data-kmkyn]'))) { KMKY.nhom = t.getAttribute('data-kmkyn'); return kmkVeY(); }
    if ((t = e.target.closest('[data-kmkyv]'))) return kmkYLam('viet_bai', { k: t.getAttribute('data-kmkyv') });
    if ((t = e.target.closest('[data-kmkyb]'))) {
      var ma = t.getAttribute('data-kmkyb');
      return xacNhan('Bỏ ý tưởng này? Bài đã viết từ ý này giữ nguyên.', 'Bỏ ý tưởng').then(function (ok) { if (ok) return kmkYLam('bo', { ma: ma }); });
    }
  };
  b.oninput = function (e) { if (!KMKY.f) return; if (e.target.id === 'kmkYTen') KMKY.f.ten = e.target.value; if (e.target.id === 'kmkYMo') KMKY.f.mo = e.target.value; };
  brfNut(b, 'kmkYMoi', function () { KMKY.f = { ten: '', mo: '', khoa: Date.now().toString(36) + Math.random().toString(36).slice(2, 10) }; kmkVeY(); });
  brfNut(b, 'kmkYThoi', function () { KMKY.f = null; kmkVeY(); });
  brfNut(b, 'kmkYLuu', function () {
    if (!KMKY.f.ten.trim()) return toast('Ghi ý tưởng trước khi lưu.');
    kmkYLam('luu', { ten: KMKY.f.ten, mo: KMKY.f.mo, khoa_tao: KMKY.f.khoa });
  });
}
async function kmkYLam(viec, tham) {
  if (KMKY.dang) return;
  var top = S.stack[S.stack.length - 1], r;
  KMKY.dang = 1; busy(true);
  try { r = await api('vagabond.y_tuong_marketing.' + viec, tham); }
  catch (e) { KMKY.dang = 0; busy(false); baoTin(errMsg(e)); return; }
  KMKY.dang = 0; busy(false);
  if (viec === 'luu') KMKY.f = null;
  if (S.stack[S.stack.length - 1] !== top) return;
  if (viec === 'viet_bai') { if (r.da_co) toast('Đã có bài từ ý này, mở lại bài đó.'); return go(function () { return scrBaiDangSoan(r.bai); }); }
  toast(viec === 'luu' ? 'Đã lưu ý tưởng.' : 'Đã bỏ ý tưởng.');
  KMKY.d = r;
  kmkVeY();
}

/* ---------------- form lập, sửa ---------------- */
function kmkTrang() {
  return { name: '', ban_luu: 0, khoa: Date.now().toString(36) + Math.random().toString(36).slice(2, 10), mau: 'letang', ten: '', ngay: '', ngay_cu: '', ngan_sach: '', nguoi: '', tt: '' };
}
function kmkMoi(san) { KMK.f = Object.assign(kmkTrang(), san || {}); go(function () { return scrKmkSoan(''); }); }
function kmkTu(d) { return { ten: d.ten, ngay: d.ngay, ngan_sach: d.ngan_sach ? money(d.ngan_sach) : '' }; }
function kmkSua(d) {
  KMK.f = Object.assign(kmkTrang(), kmkTu(d), { name: d.name, ban_luu: d.ban_luu, mau: d.mau, ngay_cu: d.ngay, tt: d.trang_thai, ns_cu: d.ngan_sach, goc: kmkTu(d) });
  go(function () { return scrKmkSoan(d.name); });
}
/* Người khác vừa đổi kế hoạch lúc mình đang sửa: ô chưa đụng lấy bản mới, ô đã gõ giữ nguyên. THUẦN. */
function kmkGhep(f, d) {
  var moi = kmkTu(d), goc = f.goc || {}, chung = [], ten = { ten: 'Tên kế hoạch', ngay: 'Ngày chính', ngan_sach: 'Ngân sách' };
  ['ten', 'ngay', 'ngan_sach'].forEach(function (k) {
    if (String(f[k] || '') === String(goc[k] || '')) f[k] = moi[k];
    else if (String(moi[k] || '') !== String(goc[k] || '') && String(moi[k] || '') !== String(f[k] || '')) chung.push(ten[k]);
  });
  f.goc = moi; f.ban_luu = d.ban_luu; f.ngay_cu = d.ngay; f.tt = d.trang_thai; f.ns_cu = d.ngan_sach;
  return chung;
}
function kmkDoc() {
  var f = KMK.f, a = document.getElementById('kmkTen'), b = document.getElementById('kmkNs');
  if (!f) return;
  if (a) f.ten = a.value;
  if (b) f.ngan_sach = b.value;
}
/* Câu dưới ô ngân sách: ai duyệt. THUẦN. */
function kmkChuNs(f, gd) {
  var n = soTien(f.ngan_sach);
  if (!n) return 'Để trống là không chi tiền, chạy được ngay.';
  if (gd) return 'Bạn là giám đốc nên ngân sách được duyệt luôn.';
  if (f.name && f.tt === 'Đang chạy' && n <= (+f.ns_cu || 0)) return 'Không tăng so với mức đã duyệt nên không phải duyệt lại.';
  return 'Giám đốc duyệt rồi mới ghi được khoản chi. Việc không tốn tiền vẫn làm trước được.';
}
function scrKmkSoan(ma) {
  ma = ma || '';
  var tieu = ma ? 'Sửa kế hoạch' : 'Lập kế hoạch', con = vgbManNay(scrKmkSoan);
  kmkCss();
  if (kmkKhoiPhuc) { KMK.f = Object.assign(kmkTrang(), kmkKhoiPhuc); kmkKhoiPhuc = null; }
  if (!KMK.f || (KMK.f.name || '') !== ma) {
    if (ma) return go(function () { return scrKmkXem(ma); }, true);
    KMK.f = kmkTrang();
  }
  if (!KMK.cai) {
    brfTai(tieu, 'Đang đọc mẫu việc...');
    return kmkCai().then(function () { if (con()) scrKmkSoan(ma); }, function (e) { if (con()) brfLoi(tieu, e, function () { scrKmkSoan(ma); }); });
  }
  var f = KMK.f, c = KMK.cai, nguoi = c.nguoi || [], hn = today();
  if (!ma && !f.nguoi && nguoi.some(function (x) { return x.user === S.user; })) f.nguoi = S.user;
  var pt = nguoi.filter(function (x) { return x.user === f.nguoi; })[0], mau = (c.mau || []).filter(function (x) { return x.k === f.mau; })[0], xt = kmkXemTruoc(mau, f.ngay, hn);
  var don = xt.filter(function (x) { return x.don; }).length;
  var html = '<div class="card" style="padding:14px">' +
    (ma ? '' : '<div class="brf-n">Mẫu việc</div><div class="brf-c">' + c.mau.map(function (x) { return posChipNut('data-kmkmau="' + x.k + '"', h(x.ten), f.mau === x.k, false, '#0d9488'); }).join('') + '</div>' +
      '<div class="brf-g">' + h(mau ? mau.mo + (mau.viec.length ? ' ' + mau.viec.length + ' việc, bắt đầu trước ' + mau.viec[0].lech + ' ngày.' : '') : 'Chọn mẫu gần nhất, việc nào thừa thì bỏ sau.') + '</div>') +
    '<label class="brf-n" for="kmkTen" style="display:block">Tên kế hoạch</label><input class="nt" id="kmkTen" value="' + h(f.ten) + '" placeholder="Ví dụ: Valentine 2027" style="margin:0;min-height:48px">' +
    '<div class="brf-n">Ngày chính <span>(ngày lễ, ngày lên kệ, ngày sự kiện)</span></div>' + brfOChon('kmkNgay', f.ngay ? kmkNgayNam(f.ngay) : '', 'Chọn ngày') +
    (ma && f.ngay !== f.ngay_cu ? '<div class="brf-g">Các việc chưa xong dời theo cùng số ngày.</div>' : '') +
    '<label class="brf-n" for="kmkNs" style="display:block">Ngân sách <span>(đồng, nếu có chi)</span></label><input class="nt tien" id="kmkNs" inputmode="numeric" value="' + h(f.ngan_sach) + '" placeholder="Ví dụ: 5.000.000" style="margin:0;min-height:48px">' +
    '<div class="brf-g" id="kmkNsChu">' + h(kmkChuNs(f, c.gd)) + '</div>' +
    (ma ? '' : '<div class="brf-n">Người phụ trách</div>' + brfOChon('kmkNguoi', pt ? pt.ten : '', 'Chọn người phụ trách', pt ? [pt.chuc_danh, pt.bo_phan].filter(Boolean).join(' · ') : '') +
      '<div class="brf-g">Mọi việc giao cho người này trước, vào kế hoạch rồi đổi từng việc sau.</div>') + '</div>';
  if (!ma && xt.length) {
    html += '<div class="card" style="padding:14px"><div class="brf-n">Việc sẽ tạo (' + xt.length + ')</div>' + (don ? '<div class="brf-g" style="margin:0 0 6px;color:#8a5200">' + don + ' việc đã lỡ ngày so với mẫu nên dồn về hôm nay.</div>' : '') +
      xt.map(function (x) { return '<div class="brf-tep"><span style="flex:0 0 72px;color:' + (x.don ? '#8a5200' : '#4b5563') + '">' + brfNgay(x.han) + '</span><span style="flex:1;min-width:0">' + h(x.ten) + '</span></div>'; }).join('') + '</div>';
  }
  var b = frame(tieu, html, { footer: '<button class="btn" id="kmkGui" style="margin:0">' + (ma ? (f.tt === 'Trả lại' && soTien(f.ngan_sach) && !c.gd ? 'Lưu và gửi giám đốc' : 'Lưu') : 'Tạo kế hoạch') + '</button>' });
  var veLai = function () { kmkDoc(); scrKmkSoan(ma); };
  b.onclick = function (e) {
    var t = e.target.closest('[data-kmkmau]');
    if (t) { kmkDoc(); f.mau = t.getAttribute('data-kmkmau'); scrKmkSoan(ma); }
  };
  b.oninput = function () { kmkDoc(); var o = document.getElementById('kmkNsChu'); if (o) o.textContent = kmkChuNs(f, c.gd); };
  brfNut(b, 'kmkNgay', function () {
    kmkDoc();
    hoiNgay(f.ngay || brfCong(hn, 28), 'Ngày chính của kế hoạch').then(function (v) { if (v && KMK.f === f) { f.ngay = v; if (con()) veLai(); } });
  });
  brfNut(b, 'kmkNguoi', function () { kmkDoc(); kmkChonNguoi('Người phụ trách', f.nguoi, function (u) { f.nguoi = u; veLai(); }); });
  brfNut(b, 'kmkGui', kmkGui);
}
function kmkChonNguoi(tua, dang, xong) {
  sheet(tua, ((KMK.cai || {}).nguoi || []).map(function (x) { return { value: x.user, label: x.ten, phu: [x.chuc_danh, x.bo_phan].filter(Boolean).join(' · ') }; }), dang, function (it) { xong(it.value); }, 'tim');
}
async function kmkGui() {
  kmkDoc();
  var f = KMK.f, thieu = kmkThieu(f, today()), top = S.stack[S.stack.length - 1], d;
  if (thieu.length) return toast('Còn thiếu: ' + thieu.join(', ') + '.', 5000);
  if (KMK.dangGui) return;
  var gui = JSON.stringify({ mau: f.mau, ten: f.ten, ngay: f.ngay, ngan_sach: soTien(f.ngan_sach) });
  /* Cờ đang gửi nằm ngoài form để không lọt vào bản nháp (bài học Codex #932). */
  KMK.dangGui = 1; busy(true);
  try {
    d = f.name ? await api('vagabond.ke_hoach_marketing.sua', { ma: f.name, ban_luu: f.ban_luu, du_lieu: gui })
      : await api('vagabond.ke_hoach_marketing.tao', { du_lieu: gui, nguoi: f.nguoi, khoa_tao: f.khoa });
  } catch (e) { busy(false); KMK.dangGui = 0; return baoTin(errMsg(e)); }
  busy(false); KMK.dangGui = 0;
  if (KMK.f !== f) return;
  var roi = S.stack[S.stack.length - 1] !== top;
  if (d.xung_dot) {
    var chung = kmkGhep(f, d);
    if (roi) return toast('Kế hoạch vừa đổi ở máy khác nên chưa lưu. Mở lại kế hoạch để sửa tiếp.', 5000);
    scrKmkSoan(f.name);
    return baoTin('Người khác vừa đổi kế hoạch này nên chưa lưu. Chữ bạn đang sửa vẫn còn' + (chung.length ? '; hai bên cùng đổi: ' + chung.join(', ') + '. Bấm Lưu lần nữa thì lấy bản của bạn.' : ', ô kia đã lấy bản mới. Xem lại rồi bấm Lưu lần nữa.'));
  }
  KMK.f = null;
  toast(d.trang_thai === 'Chờ giám đốc' ? 'Đã lưu, giám đốc nhận tin duyệt ngân sách.' : f.name ? 'Đã lưu kế hoạch.' : 'Đã tạo ' + d.viec.length + ' việc.');
  if (roi) return;
  if (f.name) return back();
  var ma = d.name;
  go(function () { return scrKmkXem(ma); }, true);
}

/* ---------------- một kế hoạch ---------------- */
async function scrKmkXem(ma) {
  var con = vgbManNay(scrKmkXem), d;
  kmkCss();
  brfTai('Kế hoạch marketing', 'Đang mở kế hoạch...');
  try { d = await api('vagabond.ke_hoach_marketing.chi_tiet', { ma: ma }); if (d.quyen.viec) await kmkCai(); }
  catch (e) { if (con()) brfLoi('Kế hoạch marketing', e, function () { scrKmkXem(ma); }); return; }
  if (!con()) return;
  /* Quay lại đúng kế hoạch đang sửa dở một việc hay một khoản chi thì giữ chữ đã gõ. */
  if (KMK.sv && KMK.sv.kh !== ma) KMK.sv = null;
  if (KMK.sc && KMK.sc.kh !== ma) KMK.sc = null;
  kmkVe(d);
}
function kmkO(id, nhan, gt, goiY, lop) {
  return '<label class="brf-n" for="' + id + '" style="display:block">' + nhan + '</label><input class="nt' + (lop ? ' ' + lop : '') + '" id="' + id + '"' + (lop === 'tien' ? ' inputmode="numeric"' : '') + ' value="' + h(gt || '') + '" placeholder="' + h(goiY || '') + '" style="margin:0;min-height:48px">';
}
function kmkFormViec(v) {
  var ng = ((KMK.cai || {}).nguoi || []).filter(function (x) { return x.user === v.nguoi; })[0];
  return '<div class="card" id="kmkFv" style="padding:14px;border:1.5px solid #0d9488"><div class="brf-n">' + (v.ma ? 'Sửa việc' : 'Thêm việc') + '</div>' + kmkO('kmkVTen', 'Tên việc', v.ten, 'Ví dụ: Chụp ảnh hộp quà') +
    '<div class="brf-n">Hạn</div>' + brfOChon('kmkVHan', v.han ? kmkNgayNam(v.han) : '', 'Chọn ngày') + '<div class="brf-n">Người làm</div>' + brfOChon('kmkVNguoi', ng ? ng.ten : (v.ten_nguoi || ''), 'Chọn người làm') +
    '<div class="brf-f" style="margin-top:14px"><button class="btn gh" id="kmkVThoi">Thôi</button><button class="btn" id="kmkVLuu">Lưu việc</button></div>' +
    (v.ma ? '<button class="btn dg" id="kmkVBo" style="margin:10px 0 0">Bỏ việc này</button>' : '') + '</div>';
}
function kmkDongViec(v, q) {
  var nut = '';
  if (v.loai === 'brief' || v.brief) nut = v.brief ? (q.viec ? '<button class="btn gh brf-nho" data-kmkbrf="' + h(v.brief) + '">Mở brief' + (v.tt_brief ? ' · ' + h(v.tt_brief) : '') + '</button>' : '') : (q.viec && !v.xong ? '<button class="btn gh brf-nho" data-kmkvb="' + h(v.ma) + '">Viết brief</button>' : '');
  else if (v.loai === 'bai' || v.bai_dang) nut = q.viec ? (v.bai_dang ? '<button class="btn gh brf-nho" data-kmkbai="' + h(v.bai_dang) + '">Mở bài đăng</button>' : (!v.xong ? '<button class="btn gh brf-nho" data-kmkvd="' + h(v.ma) + '">Viết bài</button>' : '')) : '';
  if (q.viec) nut += '<button class="btn gh brf-nho" data-kmksua="' + h(v.ma) + '" aria-label="Sửa việc ' + h(v.ten) + '">Sửa</button>';
  return '<div class="kmk-w' + (v.xong ? ' ok' : '') + '"><button type="button" class="kmk-x' + (v.xong ? ' ok' : '') + '" role="checkbox" aria-checked="' + !!v.xong + '" aria-label="Xong: ' + h(v.ten) + '" data-kmkx="' + h(v.ma) + '" data-xong="' + (v.xong ? 0 : 1) + '"' + (v.danh_dau ? '' : ' disabled') + '><span>' + (v.xong ? '✓' : '') + '</span></button>' +
    '<div class="nd"><div class="brf-t">' + h(v.ten) + '</div><div class="brf-p" style="margin-top:2px">' + h((v.xong ? 'Xong ' + brfNgay(v.xong_luc) : 'Hạn ' + brfNgay(v.han)) + ' · ' + (v.ten_nguoi || 'chưa giao ai')) + '</div>' +
    (v.tre ? '<div style="margin-top:6px"><span class="st brf-tt r">Trễ ' + v.tre + ' ngày</span></div>' : '') + (nut ? '<div class="brf-c" style="margin-top:8px">' + nut + '</div>' : '') + '</div></div>';
}
function kmkDocO() {
  var o, v = KMK.sv, c = KMK.sc;
  if (v && (o = document.getElementById('kmkVTen'))) v.ten = o.value;
  if (c && (o = document.getElementById('kmkCNd'))) c.noi_dung = o.value;
  if (c && (o = document.getElementById('kmkCTien'))) c.so_tien = o.value;
}
/* Danh sách chỉ đọc có thể dài: năm mục đầu, phần còn lại đếm số và bấm mới mở (luật 17). THUẦN. */
function kmkGon(ds, ten) {
  if (ds.length <= 5) return ds.join('');
  return ds.slice(0, 5).join('') + '<details data-kmkgon="' + ds.length + '"><summary style="min-height:44px;display:flex;align-items:center;font-size:14px;font-weight:600;cursor:pointer">Xem ' + (ds.length - 5) + ' ' + ten + ' nữa</summary>' + ds.slice(5).join('') + '</details>';
}
function kmkVe(d) {
  KMK.d = d;
  var q = d.quyen, xong = d.viec.filter(function (v) { return v.xong; }).length, n = d.viec.length, qua = d.da_chi > d.ngan_sach, toi = d.viec.filter(function (v) { return v.nguoi === S.user; }), sv = KMK.sv, sc = KMK.sc;
  var coNhieu = toi.length && toi.length < n, ds = KMK.cuaToi && coNhieu ? toi : d.viec, ve = function () { kmkDocO(); kmkVe(d); };
  var html = '<div class="card" style="padding:14px"><div class="brf-c" style="align-items:center;justify-content:space-between"><span class="st brf-tt ' + (KMK_MAU[d.trang_thai] || 'n') + '">' + h(d.trang_thai) + '</span><span style="font-size:14px;color:#4b5563">' + h(d.ten_mau) + '</span></div>' +
    '<div class="brf-t" style="font-size:17px;margin-top:10px">' + h(d.ten) + '</div>' +
    '<div class="kmk-2"><div>Ngày chính<b>' + kmkNgayNam(d.ngay) + '</b>' + (d.trang_thai === 'Đã huỷ' ? '' : kmkCon(d.con_ngay)) + '</div><div>Đã xong<b>' + xong + ' / ' + n + ' việc</b>' + h(d.ten_lap) + ' lập</div></div>' +
    '<div class="kmk-v" role="img" aria-label="Xong ' + xong + ' trên ' + n + ' việc"><i style="width:' + (n ? Math.round(xong / n * 100) : 0) + '%"></i></div>' +
    (d.trang_thai === 'Đã huỷ' ? '<div class="brf-g">Lý do huỷ: ' + h(d.ly_do_huy) + '</div>' : '') + '</div>';
  if (d.trang_thai === 'Trả lại') html += '<div class="card" style="padding:12px 14px;background:#fef2f2;border:1.5px solid #fecaca"><div style="font-size:14px;font-weight:700;color:#991b1b">Giám đốc trả lại ngân sách ' + money(d.ngan_sach) + ' đ</div><div style="font-size:14px;color:#7f1d1d;margin-top:4px;line-height:1.5;white-space:pre-line">' + h(d.ly_do_tra) + '</div></div>';
  if (d.ngan_sach) {
    html += '<div class="card" style="padding:14px"><div class="kmk-2" style="margin-top:0"><div>Ngân sách<b>' + money(d.ngan_sach) + ' đ</b></div><div>Đã chi<b' + (qua ? ' class="do"' : '') + '>' + money(d.da_chi) + ' đ</b></div></div>' +
      '<div class="kmk-v' + (qua ? ' qua' : '') + '"><i style="width:' + Math.min(100, Math.round(d.da_chi / d.ngan_sach * 100)) + '%"></i></div>' +
      '<div class="brf-g">' + (d.trang_thai === 'Chờ giám đốc' ? 'Chờ giám đốc duyệt nên chưa ghi khoản chi được. Việc không tốn tiền vẫn làm.' : d.trang_thai === 'Trả lại' ? 'Sửa ngân sách rồi gửi lại.' : (qua ? 'Vượt ngân sách ' + money(d.da_chi - d.ngan_sach) + ' đ. ' : 'Còn ' + money(d.ngan_sach - d.da_chi) + ' đ. ') + 'Số đã chi để theo dõi, không ghi sổ kế toán.') + '</div>' +
      kmkGon(d.chi.map(function (c) { return '<div class="brf-r" style="align-items:center"><div class="nd">' + h(c.noi_dung) + '<div class="brf-g" style="margin-top:2px">' + brfNgay(c.ngay) + ' · ' + h(c.nguoi) + '</div></div><b style="font-size:15px;white-space:nowrap">' + money(c.so_tien) + ' đ</b>' + (c.xoa ? '<button class="btn gh brf-nho" data-kmkcbo="' + h(c.ma) + '" aria-label="Bỏ khoản chi ' + h(c.noi_dung) + '">Bỏ</button>' : '') + '</div>'; }), 'khoản chi') +
      (q.chi ? (sc ? kmkO('kmkCNd', 'Chi cho việc gì', sc.noi_dung, 'Ví dụ: thuê chụp ảnh') + kmkO('kmkCTien', 'Số tiền', sc.so_tien, 'Ví dụ: 1.500.000', 'tien') + '<div class="brf-n">Ngày chi</div>' + brfOChon('kmkCNgay', kmkNgayNam(sc.ngay), 'Chọn ngày') +
        '<div class="brf-f" style="margin-top:14px"><button class="btn gh" id="kmkCThoi">Thôi</button><button class="btn" id="kmkCLuu">Lưu khoản chi</button></div>' : '<button class="btn gh brf-nho" id="kmkCThem" style="margin-top:8px">＋ Ghi khoản đã chi</button>') : '') + '</div>';
  }
  if (sv && !sv.ma && q.viec) html += kmkFormViec(sv);
  html += '<div class="card" style="padding:4px 14px"><div class="brf-c" style="align-items:center;justify-content:space-between;padding:8px 0"><div class="brf-n" style="margin:0">Việc theo ngày</div>' + (q.viec && !(sv && !sv.ma) ? '<button class="btn gh brf-nho" id="kmkVThem">＋ Thêm việc</button>' : '') + '</div>' +
    (coNhieu ? '<div style="padding-bottom:6px">' + locGon([{ ten: 'Người làm', html: kmHangChip(posChipNut('data-kmktoi="0"', 'Mọi việc (' + n + ')', !KMK.cuaToi, false, '#0d9488') + posChipNut('data-kmktoi="1"', 'Của tôi (' + toi.length + ')', !!KMK.cuaToi, false, '#0d9488')) }]) + '</div>' : '') +
    (ds.length ? ds.map(function (v) { return sv && sv.ma === v.ma && q.viec ? kmkFormViec(sv) : kmkDongViec(v, q); }).join('') : '<div class="brf-g" style="padding-bottom:12px">Chưa có việc nào.' + (q.viec ? ' Bấm Thêm việc.' : '') + '</div>') + '</div>';
  var phu = [];
  if (q.sua) phu.push('<button class="btn gh" id="kmkSua" style="margin:0">Sửa tên, Ngày chính, ngân sách</button>');
  if (q.huy) phu.push('<button class="btn dg" id="kmkHuy" style="margin:0">Huỷ kế hoạch</button>');
  if (phu.length) html += '<div style="display:flex;flex-direction:column;gap:10px;margin:4px 0 12px">' + phu.join('') + '</div>';
  if ((d.nhat_ky || []).length) html += '<details class="card" style="padding:4px 14px" id="kmkNk"' + (KMK.nkMo ? ' open' : '') + '><summary style="min-height:44px;display:flex;align-items:center;font-size:14px;font-weight:600;cursor:pointer">Nhật ký (' + d.nhat_ky.length + ')</summary>' +
    d.nhat_ky.map(function (x) { return '<div style="font-size:14px;line-height:1.5;padding:8px 0;border-top:1px solid #eef0f4;overflow-wrap:anywhere">' + h(x.chu) + '<div class="brf-g" style="margin-top:0">' + h(x.nguoi) + ' · ' + h(String(x.luc).slice(11, 16)) + ' ' + brfNgay(x.luc) + '</div></div>'; }).join('') + '</details>';
  var b = frame('Kế hoạch marketing', html, q.duyet ? { footer: '<div class="brf-f"><button class="btn gh" id="kmkTra">Trả lại</button><button class="btn" id="kmkDuyet">Duyệt ngân sách</button></div>' } : null);
  var nk = document.getElementById('kmkNk'); if (nk) nk.ontoggle = function () { KMK.nkMo = nk.open; };
  b.oninput = kmkDocO;
  b.onclick = function (e) { kmkBam(e, d); };
  brfNut(b, 'kmkVThem', function () { kmkDocO(); KMK.sv = { kh: d.name, ma: '', ten: '', han: '', nguoi: S.user }; kmkVe(d); var o = document.getElementById('kmkFv'); if (o && o.scrollIntoView) o.scrollIntoView({ block: 'center' }); });
  brfNut(b, 'kmkVThoi', function () { KMK.sv = null; ve(); });
  brfNut(b, 'kmkVHan', function () { kmkDocO(); hoiNgay(sv.han || today(), 'Hạn của việc').then(function (v) { if (v && KMK.sv === sv && KMK.d === d) { sv.han = v; ve(); } }); });
  brfNut(b, 'kmkVNguoi', function () { kmkDocO(); kmkChonNguoi('Người làm', sv.nguoi, function (u) { if (KMK.sv === sv && KMK.d === d) { sv.nguoi = u; ve(); } }); });
  brfNut(b, 'kmkVLuu', async function () {
    kmkDocO();
    if (!String(sv.ten || '').trim() || !sv.han || !sv.nguoi) return toast('Điền tên việc, chọn hạn và người làm.');
    kmkLam('luu_viec', { ma: d.name, dong: sv.ma, ten: sv.ten, han: sv.han, nguoi: sv.nguoi }, 'Đã lưu việc.', function () { if (KMK.sv === sv) KMK.sv = null; });
  });
  brfNut(b, 'kmkVBo', async function () {
    if (!(await confirmSheet('Bỏ việc này?', 'Việc "' + sv.ten + '" không còn trong kế hoạch. Nhật ký vẫn ghi lại.', 'Bỏ việc', true)) || KMK.d !== d) return;
    kmkLam('xoa_viec', { ma: d.name, dong: sv.ma }, 'Đã bỏ việc.', function () { if (KMK.sv === sv) KMK.sv = null; });
  });
  brfNut(b, 'kmkCThem', function () { kmkDocO(); KMK.sc = { kh: d.name, noi_dung: '', so_tien: '', ngay: today(), khoa: Date.now().toString(36) + Math.random().toString(36).slice(2, 8) }; kmkVe(d); });
  brfNut(b, 'kmkCThoi', function () { KMK.sc = null; ve(); });
  brfNut(b, 'kmkCNgay', function () { kmkDocO(); hoiNgay(sc.ngay, 'Ngày chi').then(function (v) { if (v && KMK.sc === sc && KMK.d === d) { sc.ngay = v; ve(); } }); });
  brfNut(b, 'kmkCLuu', function () {
    kmkDocO();
    if (!String(sc.noi_dung || '').trim() || !soTien(sc.so_tien)) return toast('Ghi chi cho việc gì và số tiền.');
    kmkLam('ghi_chi', { ma: d.name, so_tien: soTien(sc.so_tien), noi_dung: sc.noi_dung, ngay_chi: sc.ngay, khoa: sc.khoa }, 'Đã ghi khoản chi.', function () { if (KMK.sc === sc) KMK.sc = null; });
  });
  brfNut(b, 'kmkSua', function () { kmkSua(d); });
  brfNut(b, 'kmkDuyet', async function () {
    if (!(await confirmSheet('Duyệt ngân sách ' + money(d.ngan_sach) + ' đ?', 'Marketing được chi trong mức này cho kế hoạch ' + d.ten + '. Tăng thêm thì phải duyệt lại.', 'Duyệt ' + money(d.ngan_sach) + ' đ')) || KMK.d !== d) return;
    kmkLam('duyet', { ma: d.name, ban_luu: d.ban_luu }, 'Đã duyệt ngân sách.');
  });
  brfNut(b, 'kmkTra', async function () {
    var v = await hoiChu('Trả lại ngân sách', 'Marketing nhận tin kèm lý do này.', brfNho('kmk_tra', d), { goi_y: 'Ví dụ: giảm xuống dưới 5 triệu', nhieu_dong: 1, bat_buoc: 1, nut: 'Trả lại' });
    if (!v || KMK.d !== d) return;
    brfNho('kmk_tra', d, v);
    kmkLam('tra_lai', { ma: d.name, ban_luu: d.ban_luu, ly_do: v }, 'Đã trả lại, Marketing nhận tin.', function () { brfNho('kmk_tra', d, ''); });
  });
  brfNut(b, 'kmkHuy', async function () {
    var v = await hoiChu('Huỷ kế hoạch này', 'Người đang có việc nhận tin và thôi làm. Kế hoạch vẫn xem lại được.', brfNho('kmk_huy', d), { goi_y: 'Lý do huỷ', nhieu_dong: 1, bat_buoc: 1, nut: 'Huỷ kế hoạch' });
    if (!v || KMK.d !== d) return;
    brfNho('kmk_huy', d, v);
    kmkLam('huy', { ma: d.name, ly_do: v }, 'Đã huỷ kế hoạch.', function () { brfNho('kmk_huy', d, ''); });
  });
}
/* Một đường cho mọi thao tác: gọi máy chủ, vẽ lại bằng bản trả về; trả lời muộn không vẽ đè màn khác.
   sauOk chỉ chạy khi máy chủ đã ghi, trước lúc vẽ lại: gửi hỏng thì chữ đang gõ còn nguyên. */
async function kmkLam(viec, tham, xong, sauOk) {
  if (KMK.dang) return null;
  var d0 = KMK.d, top = S.stack[S.stack.length - 1], r;
  KMK.dang = 1; busy(true);
  try { r = await api('vagabond.ke_hoach_marketing.' + viec, tham); }
  catch (e) { KMK.dang = 0; busy(false); baoTin(errMsg(e)); return null; }
  KMK.dang = 0; busy(false);
  if (!r.xung_dot && sauOk) sauOk();
  if (S.stack[S.stack.length - 1] !== top || KMK.d !== d0) return null;
  if (r.xung_dot) toast('Kế hoạch vừa đổi ở máy khác, đã nạp bản mới. Xem lại rồi bấm tiếp.', 5000);
  else if (xong) toast(xong);
  kmkDocO();
  kmkVe(r);
  return r.xung_dot ? null : r;
}
async function kmkBam(e, d) {
  var t, tim = function (ma) { return d.viec.filter(function (v) { return v.ma === ma; })[0]; }, v;
  if ((t = e.target.closest('[data-kmkx]'))) return kmkLam('danh_dau', { ma: d.name, dong: t.getAttribute('data-kmkx'), xong: t.getAttribute('data-xong') }, '');
  if ((t = e.target.closest('[data-kmktoi]'))) { kmkDocO(); KMK.cuaToi = +t.getAttribute('data-kmktoi'); return kmkVe(d); }
  if ((t = e.target.closest('[data-kmksua]'))) { kmkDocO(); v = tim(t.getAttribute('data-kmksua')); KMK.sv = { kh: d.name, ma: v.ma, ten: v.ten, han: v.han, nguoi: v.nguoi, ten_nguoi: v.ten_nguoi }; return kmkVe(d); }
  if ((t = e.target.closest('[data-kmkbrf]'))) { var br = t.getAttribute('data-kmkbrf'); return go(function () { return scrBrfXem(br); }); }
  if ((t = e.target.closest('[data-kmkbai]'))) { var bd = t.getAttribute('data-kmkbai'); return go(function () { return scrBaiDangSoan(bd); }); }
  /* Brief viết từ kế hoạch: điền sẵn tên và mục đích, gửi xong thì việc này tự đánh dấu xong. */
  if ((t = e.target.closest('[data-kmkvb]'))) { v = tim(t.getAttribute('data-kmkvb')); return brfMoi({ ten: d.ten, muc_dich: d.ten + ', ngày chính ' + kmkNgayNam(d.ngay), tu_viec: d.name + '|' + v.ma }); }
  if ((t = e.target.closest('[data-kmkvd]'))) {
    var r = await kmkLam('tao_bai', { ma: d.name, dong: t.getAttribute('data-kmkvd') }, '');
    if (r && r.bai_moi) { var bm = r.bai_moi; go(function () { return scrBaiDangSoan(bm); }); }
    return;
  }
  if ((t = e.target.closest('[data-kmkcbo]'))) {
    var c = d.chi.filter(function (x) { return x.ma === t.getAttribute('data-kmkcbo'); })[0];
    if (!(await confirmSheet('Bỏ khoản chi này?', c.noi_dung + ', ' + money(c.so_tien) + ' đ.', 'Bỏ khoản chi', true)) || KMK.d !== d) return;
    return kmkLam('xoa_chi', { ma: d.name, dong: c.ma }, 'Đã bỏ khoản chi.');
  }
}
