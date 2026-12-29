/* ---------------- Duyệt đơn hàng tặng, phân hệ Kế toán

   Anh Việt giao 31/08/2026:

     *"Anh đang muốn làm thêm 1 phương thức thanh toán nữa là 'Hàng tặng'.
     Máy sẽ cho ghi sổ mà không cần đối soát, xuất hoá đơn nguyên giá sản
     phẩm và ghi trên hoá đơn ở phần ghi chú khi xuất hoá đơn. Nhưng với
     những đơn chọn phương thức này thì em cho anh luồng gửi giám đốc duyệt
     đơn được không để tránh gian lận. Lập 1 màn duyệt đơn tặng bên phân hệ
     kế toán để anh vào duyệt thì đơn sẽ để đó chờ ghi sổ."*

   MÀN NÀY LÀ CỬA CHẶN, KHÔNG PHẢI MÀN THÔNG BÁO
   ---------------------------------------------
   Đơn trả bằng Hàng tặng KHÔNG ghi sổ được cho tới khi có người bấm Duyệt ở
   đây. Chặn thật nằm ở máy chủ (`hang_tang.truoc_khi_ghi_so`), màn này chỉ
   là chỗ bấm. Giấu nút đi không phải là chặn.

   DUYỆT THÌ PHẢI THẤY MÌNH ĐANG DUYỆT CÁI GÌ
   ------------------------------------------
   Bấm vào một đơn là mở ra từng dòng hàng, kèm con số "người lập này đã
   tặng bao nhiêu trong tháng". Không có hai thứ đó thì duyệt chỉ là bấm một
   cái nút, mà cả hàng rào này sinh ra để không phải bấm mù.

   Ô tìm và chip đếm chạy Ở MÁY CHỦ (QT-19).

   Tiền tố dtg = duyệt tặng. Đã kiểm và chạm tên trước khi đặt (QT-28). */

var dtgCua = 'DTQ', dtgDauDoc = '';
var dtgDiem = '';      // chip điểm bán đang chọn, rỗng là tất cả
var dtgChang = '';     // chip chặng (v534): cho_duyet, cho_ghi_so, hoan_tat, tu_choi
var dtgKy = '';        // chip ngày (v534), khoá theo DS_KY ở 15-khuon-danh-sach.js
var dtgTu = '';        // hai ô ngày khi chọn Tuỳ chọn
var dtgDen = '';
var dtgLoai = '';      // chip loại tặng
var dtgTim = '';       // ô tìm
var dtgMo = {};        // mã đơn nào đang mở rộng
var dtgChiTiet = {};   // chi tiết đã đọc về, khỏi hỏi lại máy chủ
var dtgChon = {};      // v1183: đơn đủ chứng cứ đang được chọn để duyệt cùng lúc
var dtgTienChon = 0, dtgDangDuyet = false;

/* Khối chỉ đọc trên dòng tối đa hai dòng (AGENTS điều 17): lý do đầu trên một dòng, số lý do còn lại ở dòng hai.
   Đủ mọi lý do nằm ở mục Máy đã kiểm khi bấm mở đơn. */
function dtgCanXem(ds) {
  if (!ds.length) return '';
  return '<div style="margin-top:6px;font-size:13px;color:#9a3412;line-height:1.5"><div style="white-space:nowrap;overflow:hidden;text-overflow:ellipsis">' +
    h(ds[0]) + '</div>' + (ds.length > 1 ? '<div>Và ' + (ds.length - 1) + ' lý do nữa, bấm để xem</div>' : '') + '</div>';
}

function dtgMauTt(tt) {
  if (tt === 'Chưa khai xong') return ['#fef2f2', '#fecaca', '#b3261e'];
  if (tt === 'Chờ quản lý') return ['#fff7ed', '#fdba74', '#9a3412'];
  if (tt === 'Chờ duyệt') return ['#fffbeb', '#fcd34d', '#92400e'];
  if (tt === 'Đã duyệt') return ['#ecfdf3', '#a6f4c5', '#05603a'];
  if (tt === 'Từ chối') return ['#fef2f2', '#fecaca', '#b3261e'];
  return ['#f8fafc', '#e2e8f0', '#64748b'];
}

/* v534: bốn họ chip (chặng, điểm bán, loại tặng, ngày), ô tìm và nút Excel
   vẽ bằng thanh công cụ dùng chung `dsCongCu` (15-khuon-danh-sach.js). Hàm
   vẽ chip riêng của màn này bỏ đi, để màn tặng không lệch khỏi mọi màn khác. */
function dtgLoc() {
  return { diem: dtgDiem, chang: dtgChang, loai: dtgLoai, tim: dtgTim, ky: dtgKy, tu: dtgTu, den: dtgDen };
}

/* Nhãn nhỏ, mỗi nhãn không được gãy giữa chừng trên màn hình hẹp. Cùng bài
   học với `phNhanHang` ở màn phiếu hoàn (anh Việt bắt được 31/08/2026). */
function dtgNhan(cac) {
  var s = '<div class="h2" style="display:flex;flex-wrap:wrap;gap:5px;margin-top:6px">';
  (cac || []).forEach(function (o) {
    if (!o) return;
    s += '<span style="background:' + o[1] + ';border:1px solid ' + o[2] + ';color:' + o[3] +
      ';border-radius:20px;padding:2px 9px;font-size:11.5px;white-space:nowrap;' +
      'display:inline-block;line-height:1.5">' + h(o[0]) + '</span>';
  });
  return s + '</div>';
}

var DTG_TEN = 'Hàng tặng: duyệt và sổ đơn';

/* Cấu hình thanh công cụ cho màn này: đọc thẳng số đếm máy chủ trả về. */
function dtgCongCu(kq) {
  var tong = (kq.dem_chang || {}).tat_ca || 0;
  return {
    ma: 'dtg',
    chang: { nhieu: 1, ds: kq.cac_chang || [], dem: kq.dem_chang || {}, chon: dtgChang, tatCa: 'Mọi chặng' },
    ho: [
      { k: 'diem', nhieu: 1, ds: kq.diem || [], dem: kq.dem_diem || {}, chon: dtgDiem, tatCa: 'Mọi điểm bán', mau: '#4338ca' },
      { k: 'loai', nhieu: 1, ds: kq.loai || [], dem: kq.dem_loai || {}, chon: dtgLoai, tatCa: 'Mọi loại tặng', mau: '#b45309' },
    ],
    ky: { chon: dtgKy, tu: dtgTu, den: dtgDen },
    tim: { gt: dtgTim, goiY: 'Tìm mã đơn, tên khách, lý do' },
    xuat: { man: dtgCua === 'SOTANG' ? 'so_tang' : dtgCua === 'DUYETTANG' ? 'duyet_tang' : 'hang_tang', so: kq.tong_dong != null ? kq.tong_dong : tong, loc: dtgLoc },
  };
}

async function scrDuyetTang() {
  if (dtgCua === 'SOTANG' ? qvChan('SOTANG') : dtgCua === 'DUYETTANG' ? qvChan('DUYETTANG') : false) return;
  var dauDoc = JSON.stringify([S.user, S.roles, dtgCua, TC_QUYEN.hieu_luc, TC_QUYEN.luc]);
  if (dtgDauDoc !== dauDoc) { dtgChiTiet = {}; dtgMo = {}; dtgDauDoc = dauDoc; }
  frame(DTG_TEN, '<div class="emp"><div class="e1">⏳</div><div>Đang đọc danh sách...</div></div>');
  var conMan = vgbManNay(scrDuyetTang);
  var kq;
  try {
    if (dtgCua === 'SOTANG') kq = await api('vagabond.hang_tang.ds_so_tang', dtgLoc());
    else if (dtgCua === 'DUYETTANG') kq = await api('vagabond.hang_tang.ds_duyet_tang', dtgLoc());
    else kq = await api('vagabond.hang_tang.ds_don', dtgLoc());
  } catch (e) {
    if (!conMan()) return;
    frame(DTG_TEN, '<div class="emp"><div class="e1">⚠️</div><div>' +
      h(errMsg(e)) + '</div></div>');
    return;
  }
  if (!conMan()) return;
  var dong = kq.dong || [];

  var html = '<div class="card" style="padding:12px 13px">' +
    '<div style="font-size:13px;color:#344054;line-height:1.6">' +
    /* v534: lời giải thích thu về hai dòng (AGENTS mục 2b điều 17), khối
       chỉ để đọc không được đẩy thanh công cụ xuống khỏi màn đầu. */
    'Đơn tặng không thu tiền, hoá đơn xuất <b>nguyên giá</b>. ' +
    'Quản lý duyệt tại quầy trước khi giao, giám đốc duyệt khi ghi sổ.' +
    '</div>' +
    '<div style="margin-top:9px;display:flex;gap:18px;flex-wrap:wrap">' +
    /* v838: tiền đơn còn chờ quản lý duyệt tại quầy. */
    (kq.tien_cho_ql ? '<div><div style="font-size:12px;color:#8a8f9c">CHỜ QUẢN LÝ</div>' +
      '<b style="font-size:19px;color:#9a3412">' + money(kq.tien_cho_ql) + ' đ</b></div>' : '') +
    '<div><div style="font-size:12px;color:#8a8f9c">ĐANG CHỜ DUYỆT</div>' +
    '<b style="font-size:19px;color:#b54708">' + money(kq.tien_cho || 0) + ' đ</b></div>' +
    '<div><div style="font-size:12px;color:#8a8f9c">ĐÃ DUYỆT, CHỜ GHI SỔ</div>' +
    '<b style="font-size:19px;color:#05603a">' + money(kq.tien_duyet || 0) + ' đ</b></div>' +
    '</div>' +
    (kq.thieu_tai_khoan ? '<div style="margin-top:9px;padding:7px 9px;background:#fef2f2;' +
      'border:1px solid #fecaca;border-radius:8px;font-size:12.5px;color:#b3261e">' +
      '⚠️ <b>Chưa khai Tài khoản chi phí biếu tặng trong Cài đặt.</b> Duyệt được ' +
      'nhưng đơn vẫn chưa ghi sổ được, vì máy không biết hạch toán phần tặng vào ' +
      'đâu. Nhờ giám đốc và kế toán trưởng chọn tài khoản trước.</div>' : '') +
    (kq.duyet_duoc ? '' : '<div style="margin-top:9px;padding:7px 9px;background:#f8fafc;' +
      'border:1px solid #e2e8f0;border-radius:8px;font-size:12.5px;color:#475467">' +
      'Giám đốc duyệt lần cuối khi ghi sổ. Đơn quầy xin bạn duyệt nằm ở chip ' +
      '<b>Chờ quản lý</b>, mở đơn rồi bấm Duyệt cho giao.</div>') +
    '</div>';

  /* Ba họ chip ba màu, cùng bảng màu với màn Danh sách phiếu hoàn tiền:
     ba hàng xếp chồng mà cùng một màu thì không biết mình đang lọc theo
     cái gì. Anh Việt nhắc 31/08/2026. */
  var cc = dtgCongCu(kq);
  html += dsCongCu(cc);

  /* v1183: giám đốc thấy hai mục riêng. Đủ chứng cứ thì chọn rồi duyệt cùng lúc; Cần xem thì mở từng đơn. */
  var du = [], xem = [], khac = [];
  dong.forEach(function (r) { (!kq.duyet_duoc || !r.chung_cu ? khac : r.chung_cu.du ? du : xem).push(r); });
  var conChon = {};
  du.forEach(function (r) { if (dtgChon[r.name]) conChon[r.name] = 1; });
  dtgChon = conChon;
  if (!dong.length) {
    html += '<div class="sec">0 đơn</div><div class="card">' + '<div class="emp" style="padding:24px"><div class="e1">🎁</div>' +
      '<div>Không có đơn hàng tặng nào trong nhóm này.</div></div></div>';
  }
  var tenDiem = {};
  (kq.diem || []).forEach(function (o) { tenDiem[o.k] = o.ten; });
  var veDon = function (r) {
    var tt = r.chang === 'chua_khai' ? 'Chưa khai xong' : r.chang === 'cho_quan_ly' ? 'Chờ quản lý' : (r.vgb_tang_duyet || 'Chờ duyệt');
    var m = dtgMauTt(tt);
    var mo = !!dtgMo[r.name];
    var laDu = du.indexOf(r) >= 0;
    html += '<div class="hub" data-dtgm="' + h(r.name) + '" style="align-items:flex-start' +
      (r.cho_lau ? ';background:#fffbfb;border-left:3px solid #b3261e' : '') + '">' +
      (laDu ? '<button type="button" data-dtgck="' + h(r.name) + '" role="checkbox" aria-checked="' + (dtgChon[r.name] ? 'true' : 'false') +
        '" aria-label="Chọn đơn ' + h(r.custom_pancake_display_id || r.name) + '" style="flex:0 0 44px;width:44px;height:44px;border:0;background:transparent;' +
        'padding:0;font-size:22px;color:#0f766e;cursor:pointer">' + (dtgChon[r.name] ? '☑' : '☐') + '</button>' :
        '<div class="hi">' + (r.da_ghi_so ? '✅' : (r.cho_lau ? '⚠️' : '🎁')) + '</div>') +
      '<div class="ht"><div class="h1">' +
      h(r.custom_pancake_display_id ? '#' + r.custom_pancake_display_id : r.name) +
      ' · ' + h(r.customer_name || 'Khách lẻ') + '</div>' +
      '<div class="h2">' + h(r.vgb_tang_ly_do || 'Chưa ghi lý do') + '</div>' +
      dtgNhan([
        [tt, m[0], m[1], m[2]],
        [r.nhan_loai, '#f8fafc', '#e2e8f0', '#475467'],
        [tenDiem[r.diem_ban] || 'Chưa rõ điểm bán', '#f8fafc', '#e2e8f0', '#475467'],
        r.da_ghi_so ? ['Đã ghi sổ', '#ecfdf3', '#a6f4c5', '#05603a'] : null,
        r.cho_lau ? ['Chờ ' + r.cho_ngay + ' ngày', '#fef2f2', '#fecaca', '#b3261e'] : null,
      ]) + (xem.indexOf(r) >= 0 ? dtgCanXem(r.chung_cu.can_xem || []) : '') + '</div>' +
      '<div style="text-align:right;white-space:nowrap">' +
      '<b style="font-size:13.5px">' + money(r.grand_total) + '</b>' +
      '<div style="font-size:11px;color:#98a2b3">' + h(r.creation || '') + '</div></div></div>' +
      /* Khoi chi tiet nam NGOAI hang bam, chiem ca chieu ngang man hinh.
         Truoc 02/09/2026 no nam trong cot chu cua hang, tuc la bi ep giua
         cai bieu tuong ben trai va cot tien ben phai; tren dien thoai cot
         do con chung ba muoi ky tu nen chu xuong dong tung chu mot. Anh
         Viet gui anh chup: "no dang bi ep dong".
         Nam ngoai con duoc mot cai loi thu hai: bam vao trong phan chi
         tiet khong con lam dong sap hang lai. */
      (mo ? dtgThan(r, kq) : '');
  };
  var veMuc = function (tieuDe, ds, dau) {
    if (!ds.length) return;
    html += '<div class="sec">' + tieuDe + '</div>' + (dau || '') + '<div class="card">';
    ds.forEach(veDon);
    html += '</div>';
  };
  var soChon = Object.keys(dtgChon).length;
  dtgTienChon = du.reduce(function (t, r) { return t + (dtgChon[r.name] ? Number(r.grand_total) || 0 : 0); }, 0);
  veMuc('Đủ chứng cứ · ' + du.length + ' đơn', du,
    '<div style="display:flex;gap:9px;margin:0 0 9px"><button class="btn gh" data-dtgtat="1" style="flex:1;margin:0;min-height:44px">' +
    (soChon === du.length ? 'Bỏ chọn tất cả' : 'Chọn tất cả') + '</button><button class="btn" data-dtgduyetnhieu="1" style="flex:2;margin:0;min-height:44px"' +
    (soChon ? '' : ' disabled') + '>' + (soChon ? 'Duyệt ' + soChon + ' đơn' : 'Chọn đơn để duyệt') + '</button></div>');
  veMuc('Cần xem · ' + xem.length + ' đơn', xem);
  veMuc((du.length || xem.length ? 'Đơn khác · ' : '') + khac.length + ' đơn' +
    (kq.con_nua ? ' trên tổng ' + kq.tong_dong : '') + ' · bấm để xem từng món', khac);

  if (!conMan()) return;
  var than = frame(DTG_TEN, html, {
    footer: '<button class="btn gh" data-dtgbc="1" style="width:100%;margin:0">' +
      '📊 Báo cáo hàng tặng</button>',
  });
  dsCongCuNoi(than, cc, function (ho, k) {
    if (ho === 'chang') dtgChang = k;
    else if (ho === 'diem') dtgDiem = k;
    else if (ho === 'loai') dtgLoai = k;
    else if (ho === 'ky') { dtgKy = k; if (k !== 'tuy_chon') { dtgTu = ''; dtgDen = ''; } }
    else if (ho === 'tu') dtgTu = k;
    else if (ho === 'den') dtgDen = k;
    else if (ho === 'tim') dtgTim = k;
    go(scrDuyetTang, true);
  });
  /* Nghe trên `root` chứ không trên thân màn, xem bài học ở đầu 29-don-huy.js
     và ca kiểm `thu_chan_man.py`. */
  root.addEventListener('click', dtgBam);
}

/* Phần mở rộng của một đơn: từng món, và hai nút quyết. */
function dtgThan(r, kq) {
  var ct = dtgChiTiet[r.name];
  var s = '<div style="margin-top:9px;padding:9px 10px;background:#f9fafb;' +
    'border:1px solid #eef0f3;border-radius:9px">';
  /* `flex-shrink:0` cho o nhan va `min-width:0` cho o gia tri la hai nua
     cua cung mot viec: khong co chung thi trinh duyet co the bop o gia tri
     xuong con vai ky tu roi be chu xuong dong tung chu mot. */
  var d = function (nhan, gt, dam) {
    if (!gt && gt !== 0) return '';
    return '<div style="display:flex;gap:8px;font-size:12px;margin-top:3px;' +
      'align-items:baseline">' +
      '<span style="color:#98a2b3;flex:0 0 auto;min-width:112px">' + nhan + '</span>' +
      '<span style="color:' + (dam ? '#0f766e;font-weight:700' : '#344054') +
      ';flex:1;min-width:0;word-break:break-word">' + h(String(gt)) +
      '</span></div>';
  };
  if (!ct) {
    s += '<div style="font-size:12.5px;color:#98a2b3">Đang đọc từng món...</div>';
    return s + '</div>';
  }
  s += '<div style="font-size:12.5px;font-weight:700;color:#475467;margin-bottom:5px">' +
    'Đang tặng những món này</div>';
  (ct.mon || []).forEach(function (x) {
    s += '<div style="display:flex;justify-content:space-between;gap:10px;' +
      'font-size:12.5px;padding:3px 0;border-bottom:1px solid #eef0f3">' +
      '<span style="color:#344054">' + h(x.item_name || x.item_code) +
      ' <span style="color:#98a2b3">x' + (x.qty || 0) + '</span></span>' +
      '<b style="white-space:nowrap">' + money(x.amount) + '</b></div>';
  });
  /* Anh chung minh, ve thanh hinh thu nho. Duyet mot don den bu ma khong
     thay cai banh hong thi chi la bam mot cai nut. */
  if ((ct.anh || []).length) {
    s += '<div style="margin-top:9px;display:flex;gap:8px;flex-wrap:wrap">' +
      (ct.anh || []).map(function (a) {
        return '<a href="' + h(a.url) + '" target="_blank" rel="noopener" ' +
          'title="' + h(a.ten || '') + '" style="display:block">' +
          '<img src="' + h(a.url) + '" alt="' + h(a.ten || 'ảnh') + '" loading="lazy" ' +
          'style="width:82px;height:82px;object-fit:cover;border-radius:9px;' +
          'border:1px solid #e4e7ec;background:#f8fafc;display:block"></a>';
      }).join('') + '</div>';
  } else if (ct.can_anh) {
    s += '<div style="margin-top:9px;padding:7px 9px;background:#fef2f2;' +
      'border:1px solid #fecaca;border-radius:8px;font-size:12px;color:#b3261e">' +
      'Đơn <b>Đền bù sự cố</b> chưa có ảnh chứng minh nên chưa duyệt được. ' +
      'Nhờ người lập đính ảnh vào đơn rồi bấm lưu lại.</div>';
  }
  /* v1183: từng mục máy đã kiểm, để người duyệt thấy vì sao đơn đủ hay chưa đủ. */
  if (ct.chung_cu && (ct.chung_cu.muc || []).length) {
    s += '<div style="margin-top:10px;font-size:13px;line-height:1.55"><b style="color:#475467">Máy đã kiểm</b>' +
      ct.chung_cu.muc.map(function (m) {
        return '<div style="display:flex;gap:7px;margin-top:3px;color:' + (m.dat === 1 ? '#05603a' : '#9a3412') + '"><span style="flex:none">' +
          (m.dat === 1 ? '✓' : m.dat === 0 ? '!' : '?') + '</span><span style="min-width:0">' + h(m.ten) + ': ' + h(m.cau) + '</span></div>';
      }).join('') + '</div>';
  }
  s += d('Mã đơn', r.name);
  /* So hoa don dien tu da xuat cho chinh don nay. Anh Viet 02/09/2026:
     duyet xong van phai doi chieu voi to hoa don that, de o day thi khong
     phai mo them man khac de tra. Chua xuat thi noi thang la chua xuat,
     dung de o trong cho nguoi ta doan. */
  s += d('Số hoá đơn đã xuất',
    ct.custom_hddt_so
      ? (ct.custom_hddt_so + (ct.custom_hddt_trang_thai ? ' · ' + ct.custom_hddt_trang_thai : ''))
      : 'Chưa xuất hoá đơn điện tử',
    !!ct.custom_hddt_so);
  s += d('Loại tặng', ct.nhan_loai);
  s += d('Lý do tặng', ct.vgb_tang_ly_do);
  s += d('Người lập', ct.owner_ten || ct.owner);
  /* v838: bậc quản lý duyệt tại quầy. */
  if (r.vgb_tang_ql_tt) {
    s += d('Quản lý tại quầy', r.vgb_tang_ql_tt + (r.vgb_tang_ql_ten ? ': ' + r.vgb_tang_ql_ten : '') +
      (r.vgb_tang_ql_luc && r.vgb_tang_ql_tt !== 'Chờ quản lý' ? ' · ' + r.vgb_tang_ql_luc : ''),
      r.vgb_tang_ql_tt === 'Quản lý đã duyệt');
    if (r.vgb_tang_ql_nguoi_xin_ten) s += d('Người xin duyệt', r.vgb_tang_ql_nguoi_xin_ten);
  }
  s += d('Người duyệt', ct.vgb_tang_nguoi_duyet_ten || r.vgb_tang_nguoi_duyet);
  s += d('Duyệt lúc', r.vgb_tang_luc_duyet);
  s += d('Ý kiến người duyệt', r.vgb_tang_y_kien);
  s += d('Bút toán gạt công nợ', r.vgb_but_toan_tang);
  /* Con số này là thứ giám đốc cần nhất trước khi bấm: một đơn 200 nghìn
     nhìn vô hại, nhưng là đơn thứ mười hai của cùng một người trong tháng
     thì câu chuyện khác hẳn. Cố ý KHÔNG chặn cứng theo hạn mức: đặt hạn
     mức bao nhiêu là quyết định của anh Việt, máy không đặt hộ. */
  if (ct.thang_nay) {
    s += '<div style="margin-top:8px;padding:6px 8px;background:#fffbeb;' +
      'border:1px solid #fcd34d;border-radius:8px;font-size:12px;color:#92400e">' +
      'Người lập này đã lập <b>' + (ct.thang_nay.so || 0) + ' đơn tặng</b> trong tháng, ' +
      'tổng <b>' + money(ct.thang_nay.tien || 0) + ' đ</b>.</div>';
  }
  if (['System Manager', 'Sales User', 'Sales Manager', 'Accounts User', 'Accounts Manager', 'Giám đốc', 'VGB - Quản lý cửa hàng', 'AP Giám đốc'].some(hasRole)) s += '<div style="margin-top:10px"><button class="btn gh" data-dtgbill="' + h(r.name) +
    '" style="width:100%;margin:0;min-height:44px">🧾 Xem lại bill</button></div>';
  /* v607: noi TRUOC con thieu gi, khong de giam doc bam Duyet roi moi bat
     "Khong duyet duoc" (ca #95631). Don thieu thi nut Duyet mo, thay vao
     do la nut nhac nguoi lap bo sung. */
  var thieu = (ct.cau_thieu || []);
  if (!r.da_ghi_so && thieu.length) {
    s += '<div style="margin-top:10px;padding:8px 10px;background:#fef2f2;border:1px solid #fecaca;' +
      'border-radius:8px;font-size:12.5px;color:#b3261e;line-height:1.55"><b>Chưa duyệt được, còn thiếu:</b>' +
      thieu.map(function (c) { return '<div>- ' + h(c) + '</div>'; }).join('') + '</div>';
  }
  /* v838: giám đốc mở đơn còn chờ quản lý thì vẫn bấm Duyệt đơn như cũ: duyệt đơn tính luôn bước quản lý
     (máy chủ _ghi_duyet). Ca staging #296 giám đốc duyệt một đơn tặng mới lập phải ghi sổ được. */
  if (r.chang === 'cho_quan_ly' && kq.duyet_duoc && !r.da_ghi_so) {
    s += '<div style="margin-top:10px;font-size:12.5px;color:#9a3412">Đơn còn chờ ' + h(r.vgb_tang_ql_ten || 'quản lý') +
      ' duyệt tại quầy. Giám đốc duyệt đơn thì tính luôn bước quản lý.</div>';
  }
  if (r.chang === 'cho_quan_ly' && !kq.duyet_duoc) {
    /* v838: bậc quản lý. Người được xin thấy hai nút; người khác chỉ thấy đang chờ ai. */
    if (r.ql_duoc && !thieu.length) {
      s += '<div style="display:flex;gap:9px;margin-top:10px">' +
        '<button class="btn gh" data-dtgqltc="' + h(r.name) + '" style="flex:1;margin:0">✖️ Từ chối</button>' +
        '<button class="btn" data-dtgqlok="' + h(r.name) + '" style="flex:2;margin:0">✅ Duyệt cho giao</button></div>';
    } else if (!r.ql_duoc) {
      s += '<div style="margin-top:10px;padding:8px 10px;background:#fff7ed;border:1px solid #fdba74;' +
        'border-radius:8px;font-size:13px;color:#9a3412">Đang chờ ' + h(r.vgb_tang_ql_ten || 'quản lý') +
        ' duyệt tại quầy. Chỉ người đó hoặc giám đốc bấm duyệt được.</div>';
    }
  } else if (kq.duyet_duoc && !r.da_ghi_so && (r.vgb_tang_duyet || 'Chờ duyệt') !== 'Đã duyệt') {
    s += '<div style="display:flex;gap:9px;margin-top:10px">' +
      '<button class="btn gh" data-dtgtc="' + h(r.name) + '" style="flex:1;margin:0">✖️ Từ chối</button>' +
      (thieu.length
        ? '<button class="btn" data-dtgnhac="' + h(r.name) + '" style="flex:2;margin:0">🔔 Nhắc người lập bổ sung</button>'
        : '<button class="btn" data-dtgok="' + h(r.name) + '" style="flex:2;margin:0">✅ Duyệt đơn</button>') +
      '</div>';
  } else if (kq.duyet_duoc && !r.da_ghi_so && r.vgb_tang_duyet === 'Đã duyệt') {
    s += '<div style="margin-top:10px"><button class="btn gh" data-dtgtc="' + h(r.name) +
      '" style="width:100%;margin:0">✖️ Rút lại, từ chối đơn này</button></div>';
  }
  return s + '</div>';
}

async function dtgDuyetNhieu() {
  var ds = Object.keys(dtgChon);
  if (!ds.length || dtgDangDuyet) return;
  dtgDangDuyet = true;
  var xong = 0, ghi = 0, loi = [], conMan = vgbManNay();
  try {
    if (!await xacNhan('Duyệt ' + ds.length + ' đơn tặng đủ chứng cứ, tổng ' + money(dtgTienChon) + ' đ? Mỗi đơn được ghi sổ và gửi phát hành hoá đơn nguyên giá theo cấu hình.')) return;
    busy(true);
    for (var i = 0; i < ds.length; i++) {
      try {
        var kq = await api('vagabond.hang_tang.duyet', { name: ds[i], y_kien: '', chi_khi_du: 1 });
        if (kq.trang_thai === 'Đã duyệt') xong++;
        if (kq.ghi_so) ghi++;
        if (kq.loi) loi.push(ds[i] + ': ' + kq.loi);
      } catch (e) { loi.push(ds[i] + ': ' + errMsg(e)); }
      delete dtgChiTiet[ds[i]];
    }
  } finally { busy(false); dtgDangDuyet = false; }
  dtgChon = {};
  if (loi.length) await baoTin('Đã duyệt ' + xong + ' trên ' + ds.length + ' đơn, ghi sổ ' + ghi + ' đơn.\n\n' + loi.slice(0, 5).join('\n') + (loi.length > 5 ? '\nVà ' + (loi.length - 5) + ' đơn nữa chưa xong, vẫn còn trong danh sách.' : ''), 'Kết quả duyệt');
  else toast('Đã duyệt và ghi sổ ' + ghi + ' đơn.', 4000);
  if (conMan()) return go(scrDuyetTang, true);
}

async function dtgBam(ev) {
  var t;
  if (ev.target.closest('[data-dtgbc]')) return go(scrTangBaoCao);

  /* v1183: chọn và duyệt nhiều đơn đủ chứng cứ. Máy chủ xét lại từng đơn, đơn nào vừa đổi thì bỏ lại. */
  t = ev.target.closest('[data-dtgck]');
  if (t) {
    var maCk = t.getAttribute('data-dtgck');
    if (dtgChon[maCk]) delete dtgChon[maCk]; else dtgChon[maCk] = 1;
    return go(scrDuyetTang, true);
  }
  t = ev.target.closest('[data-dtgtat]');
  if (t) {
    var ck = Array.prototype.slice.call(root.querySelectorAll('[data-dtgck]')).map(function (o) { return o.getAttribute('data-dtgck'); });
    var het = ck.every(function (m) { return dtgChon[m]; });
    dtgChon = {};
    if (!het) ck.forEach(function (m) { dtgChon[m] = 1; });
    return go(scrDuyetTang, true);
  }
  if (ev.target.closest('[data-dtgduyetnhieu]')) return dtgDuyetNhieu();

  /* Sales Manager 28/09/2026: đơn tặng xong rồi vẫn phải mở lại được đúng
     tờ bill để tra, không phải đi tìm ở màn khác. */
  t = ev.target.closest('[data-dtgbill]');
  if (t) { var maB = t.getAttribute('data-dtgbill'); return go(function () { return scrPosBill(maB); }); }

  t = ev.target.closest('[data-dtgok]');
  if (t) {
    var ma = t.getAttribute('data-dtgok');
    var y = await hoiChu('Duyệt đơn hàng tặng',
      'Duyệt sẽ đổi đơn nháp sang hôm nay, ghi sổ và gửi phát hành theo cấu hình. Nếu kẹt, máy giữ quyết định duyệt và báo rõ lý do. Ghi thêm ý kiến nếu cần.',
      '', { nhieu_dong: 1, goi_y: 'Ví dụ: đồng ý tặng, trừ vào ngân sách marketing tháng 8' });
    if (y === null) return;
    try {
      var kq = await api('vagabond.hang_tang.duyet', { name: ma, y_kien: y || '' });
      if (kq.loi) await baoTin(kq.loi, 'Kết quả duyệt hàng tặng');
      else if (kq.thong_bao) await baoTin(kq.thong_bao, 'Đã ghi sổ, chờ phát hành');
      else toast(kq.xuat_hddt ? 'Đã duyệt, ghi sổ và gửi phát hành HĐĐT.' : 'Đã duyệt.');
    } catch (e) { return baoTin(errMsg(e), 'Không duyệt được'); }
    delete dtgChiTiet[ma];
    return go(scrDuyetTang, true);
  }

  /* v838: quản lý duyệt hoặc từ chối hàng tặng tại quầy. */
  t = ev.target.closest('[data-dtgqlok]');
  if (t) {
    var maQ = t.getAttribute('data-dtgqlok'), conQ = vgbManNay();
    try {
      await api('vagabond.hang_tang.ql_duyet', { name: maQ });
      toast('Đã duyệt cho giao. Màn quầy tự chuyển xanh.', 4000);
    } catch (e) { if (!conQ()) return; return baoTin(errMsg(e), 'Không duyệt được'); }
    delete dtgChiTiet[maQ];
    /* Codex #813: đã rời màn trong lúc chờ thì không kéo người dùng về Duyệt hàng tặng. */
    if (!conQ()) return;
    return go(scrDuyetTang, true);
  }
  t = ev.target.closest('[data-dtgqltc]');
  if (t) {
    var maQt = t.getAttribute('data-dtgqltc');
    var lyQ = await hoiChu('Từ chối hàng tặng tại quầy',
      'Ghi rõ vì sao từ chối, để quầy biết đường sửa hoặc thu tiền khách.',
      '', { nhieu_dong: 1, bat_buoc: 1, goi_y: 'Ví dụ: tặng sai đối tượng, quá nhiều món' });
    if (lyQ === null) return;
    var conT = vgbManNay();
    try {
      await api('vagabond.hang_tang.ql_tu_choi', { name: maQt, ly_do: lyQ });
    } catch (e) { if (!conT()) return; return baoTin(errMsg(e), 'Không từ chối được'); }
    delete dtgChiTiet[maQt];
    if (!conT()) return;
    return go(scrDuyetTang, true);
  }

  t = ev.target.closest('[data-dtgnhac]');
  if (t) {
    var maN = t.getAttribute('data-dtgnhac');
    try {
      var kqN = await api('vagabond.hang_tang.nhac_nguoi_lap', { name: maN });
      toast('Đã nhắc ' + (kqN.ten || kqN.nguoi) + ' khai nốt đơn tặng.', 4000);
    } catch (e) { return baoTin(errMsg(e), 'Chưa nhắc được'); }
    return;
  }

  t = ev.target.closest('[data-dtgtc]');
  if (t) {
    var maTc = t.getAttribute('data-dtgtc');
    var ly = await hoiChu('Từ chối đơn hàng tặng',
      'Ghi rõ vì sao từ chối, để người lập biết đường sửa.',
      '', { nhieu_dong: 1, bat_buoc: 1, goi_y: 'Ví dụ: đơn quá lớn, chưa ai đồng ý, tặng sai đối tượng' });
    if (ly === null) return;
    try {
      await api('vagabond.hang_tang.tu_choi', { name: maTc, ly_do: ly });
    } catch (e) { return baoTin(errMsg(e), 'Không từ chối được'); }
    delete dtgChiTiet[maTc];
    return go(scrDuyetTang, true);
  }

  t = ev.target.closest('[data-dtgm]');
  if (t) {
    var maM = t.getAttribute('data-dtgm');
    if (dtgMo[maM]) { delete dtgMo[maM]; return go(scrDuyetTang, true); }
    dtgMo[maM] = 1;
    if (!dtgChiTiet[maM]) {
      var cuaCt = dtgCua, dauCt = dtgDauDoc, nguoiCt = S.user, ctMoi;
      try {
        if (cuaCt === 'SOTANG') ctMoi = await api('vagabond.hang_tang.chi_tiet_so_tang', { name: maM });
        else if (cuaCt === 'DUYETTANG') ctMoi = await api('vagabond.hang_tang.chi_tiet_duyet_tang', { name: maM });
        else ctMoi = await api('vagabond.hang_tang.chi_tiet', { name: maM });
        if (cuaCt !== dtgCua || dauCt !== dtgDauDoc || nguoiCt !== S.user) return;
        dtgChiTiet[maM] = ctMoi;
      } catch (e) { if (qvLoi(e, DTG_TEN)) return; return baoTin(errMsg(e), 'Không đọc được chi tiết đơn'); }
    }
    return go(scrDuyetTang, true);
  }
}


/* ---------------- Báo cáo hàng tặng

   Anh Việt duyệt 31/08/2026: *"Báo cáo hàng tặng theo tháng, theo điểm bán,
   theo loại tặng, để cuối năm biết tiệm đã cho đi bao nhiêu cho việc gì."*

   CHỈ CỘNG ĐƠN ĐÃ GHI SỔ. Đơn còn chờ duyệt chưa phải chi phí của tiệm, gộp
   vào là báo cáo phồng lên bằng những thứ có thể bị từ chối. Số đang chờ để
   riêng một dòng, không lẫn vào. */
var tbcTu = '';
var tbcDen = '';

function tbcBang(tieu_de, cac, tong) {
  if (!(cac || []).length) return '';
  var s = '<div class="sec">' + h(tieu_de) + '</div><div class="card">';
  cac.forEach(function (o) {
    var pt = tong > 0 ? Math.round(o.tien * 100 / tong) : 0;
    s += '<div style="padding:9px 12px;border-bottom:1px solid #f2f4f7">' +
      '<div style="display:flex;justify-content:space-between;gap:10px;font-size:13.5px">' +
      '<span style="color:#344054">' + h(o.ten || o.k) +
      ' <span style="color:#98a2b3">· ' + o.so + ' đơn</span></span>' +
      '<b style="white-space:nowrap">' + money(o.tien) + ' đ</b></div>' +
      /* Thanh ty le ve bang chieu rong, khong ve bang mau: mot thanh dai
         ngan noi ro hon mot con so phan tram nam le loi. */
      '<div style="margin-top:5px;height:6px;background:#f2f4f7;border-radius:99px">' +
      '<div style="width:' + pt + '%;height:6px;background:#7c3aed;border-radius:99px"></div>' +
      '</div></div>';
  });
  return s + '</div>';
}

async function scrTangBaoCao() {
  if (dtgCua === 'SOTANG' ? qvChan('SOTANG') : dtgCua === 'DUYETTANG' ? qvChan('DUYETTANG') : false) return;
  frame('Báo cáo hàng tặng', '<div class="emp"><div class="e1">⏳</div><div>Đang cộng sổ...</div></div>');
  var kq;
  try {
    if (dtgCua === 'SOTANG') kq = await api('vagabond.hang_tang.bao_cao_so_tang', { tu_ngay: tbcTu, den_ngay: tbcDen });
    else if (dtgCua === 'DUYETTANG') kq = await api('vagabond.hang_tang.bao_cao_duyet_tang', { tu_ngay: tbcTu, den_ngay: tbcDen });
    else kq = await api('vagabond.hang_tang.bao_cao', { tu_ngay: tbcTu, den_ngay: tbcDen });
  } catch (e) {
    frame('Báo cáo hàng tặng', '<div class="emp"><div class="e1">⚠️</div><div>' +
      h(errMsg(e)) + '</div></div>');
    return;
  }
  tbcTu = kq.tu_ngay || ''; tbcDen = kq.den_ngay || '';

  var html = '<div class="card" style="padding:12px 13px">' +
    '<div style="font-size:12px;color:#8a8f9c">TIỆM ĐÃ TẶNG (đã ghi sổ)</div>' +
    '<b style="font-size:24px;color:#5b21b6">' + money(kq.tien || 0) + ' đ</b>' +
    '<div style="font-size:12.5px;color:#475467;margin-top:2px">' +
    (kq.so || 0) + ' đơn, từ ' + h(kq.tu_ngay || '') + ' đến ' + h(kq.den_ngay || '') + '</div>' +
    (kq.cho_so ? '<div style="margin-top:8px;padding:7px 9px;background:#fffbeb;' +
      'border:1px solid #fde68a;border-radius:8px;font-size:12.5px;color:#92400e">' +
      'Còn <b>' + kq.cho_so + ' đơn</b> chưa ghi sổ, tổng ' + money(kq.cho_tien || 0) +
      ' đ. Chưa cộng vào con số trên, vì đơn chưa duyệt thì chưa phải chi phí.</div>' : '') +
    '<div style="display:flex;gap:8px;margin-top:10px">' +
    '<input class="tin" type="date" id="tbcTu" value="' + h(tbcTu) + '" style="margin:0;flex:1">' +
    '<input class="tin" type="date" id="tbcDen" value="' + h(tbcDen) + '" style="margin:0;flex:1">' +
    '</div></div>';

  html += tbcBang('Theo loại tặng', kq.loai, kq.tien);
  html += tbcBang('Theo điểm bán', kq.diem, kq.tien);
  html += tbcBang('Theo tháng', (kq.thang || []).map(function (o) {
    return { k: o.k, ten: o.k, so: o.so, tien: o.tien };
  }), kq.tien);
  if (!(kq.so || 0)) {
    html += '<div class="card"><div class="emp" style="padding:24px">' +
      '<div class="e1">🎁</div><div>Chưa có đơn hàng tặng nào đã ghi sổ trong kỳ này.</div>' +
      '</div></div>';
  }

  frame('Báo cáo hàng tặng', html);
  ['tbcTu', 'tbcDen'].forEach(function (id) {
    var o = document.getElementById(id);
    if (!o) return;
    o.onchange = function () {
      tbcTu = document.getElementById('tbcTu').value || '';
      tbcDen = document.getElementById('tbcDen').value || '';
      go(scrTangBaoCao, true);
    };
  });
}
