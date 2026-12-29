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
var dtgKq = null;      // v1185: lượt đọc gần nhất; mở đơn, tích đơn chỉ vẽ lại từ đây, không hỏi máy chủ
var dtgDoc = {};       // đơn đang đọc chi tiết, để chạm thêm không đọc hai lần
var dtgMoSan = '';     // mở từ Việc cần làm: đơn này bày sẵn chi tiết

/* v1185: lời đề xuất của hệ thống trên từng đơn, tối đa hai dòng (AGENTS điều 17): một câu kết luận, một câu lý do đầu.
   Đủ mọi mục nằm ở phần Hệ thống đã kiểm khi mở đơn. Hệ thống chỉ đề xuất, người duyệt vẫn là Giám đốc. */
function dtgDeXuat(cc) {
  if (!cc) return '';
  var ds = cc.can_xem || [], du = !!cc.du;
  return '<div style="display:flex;gap:8px;align-items:flex-start;margin-top:10px;padding:9px 12px;border-radius:14px;font-size:13px;line-height:1.45;' +
    (du ? 'background:rgba(95,214,155,.18);color:#116B4A' : 'background:rgba(253,183,56,.2);color:#7A3A06') + '"><span style="flex:none">' + (du ? '✅' : '⚠️') +
    '</span><span style="min-width:0"><b>' + (du ? 'Đề xuất duyệt' : 'Đề xuất xem lại') + '</b><br>' +
    (du ? 'Đủ chứng cứ, không có điểm lạ' : h(ds[0] || 'Chưa đủ chứng cứ') + (ds.length > 1 ? '. Và ' + (ds.length - 1) + ' lý do nữa' : '')) + '</span></div>';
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
      ';border-radius:20px;padding:3px 10px;font-size:13px;white-space:nowrap;' +
      'display:inline-block;line-height:1.5">' + h(o[0]) + '</span>';
  });
  return s + '</div>';
}

var DTG_TEN = 'Duyệt hàng tặng';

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
  dtgKq = kq;
  /* Mở từ Việc cần làm: bày sẵn đúng đơn đó, khỏi phải chạm thêm một lần mới thấy món. */
  var san = dtgMoSan; dtgMoSan = '';
  if (san && (kq.dong || []).some(function (r) { return r.name === san; })) dtgMo[san] = 1;
  dtgVe();
  /* Đơn đang mở mà chưa có chi tiết (vừa duyệt xong, vừa tải lại) thì đọc, không để đứng mãi ở câu Đang đọc. */
  (kq.dong || []).forEach(function (r) { if (dtgMo[r.name]) dtgDocCt(r.name); });
}

/* Ô số ở đầu màn: bấm là lọc đúng chặng đó, bấm lại là bỏ lọc (AGENTS điều 6). */
function dtgO(k, nhan, so, tien, mau) {
  var on = dtgChang === k;
  return '<button type="button" data-dtgthe="' + k + '" aria-pressed="' + on + '" style="flex:1 1 0;min-width:0;text-align:left;font-family:inherit;cursor:pointer;' +
    'padding:10px 12px;min-height:64px;border-radius:18px;color:var(--ui-ink,#101828);background:' + (on ? 'rgba(79,219,242,.22)' : 'rgba(255,255,255,.7)') +
    ';border:1px solid ' + (on ? 'var(--ui-robin-text,#0A7186)' : 'rgba(18,22,25,.1)') + '">' +
    '<span style="display:block;font-size:13px;line-height:1.3;color:' + mau + '">' + nhan + '</span>' +
    '<b style="display:block;font-size:20px;line-height:1.35">' + so + ' đơn</b>' +
    '<span style="display:block;font-size:13px;color:var(--ui-text-3,#667085)">' + money(tien || 0) + ' đ</span></button>';
}

/* Vẽ lại từ lượt đọc gần nhất. */
function dtgVe() {
  var kq = dtgKq;
  if (!kq) return;
  var dong = kq.dong || [], dc = kq.dem_chang || {};
  var html = '<div style="display:flex;gap:8px;margin-bottom:12px">' +
    dtgO('cho_duyet', 'Chờ giám đốc', dc.cho_duyet || 0, kq.tien_cho, '#9C4A08') +
    dtgO('cho_quan_ly', 'Chờ quản lý', dc.cho_quan_ly || 0, kq.tien_cho_ql, '#9C4A08') +
    dtgO('cho_ghi_so', 'Chờ ghi sổ', dc.cho_ghi_so || 0, kq.tien_duyet, '#116B4A') + '</div>' +
    (kq.thieu_tai_khoan ? '<div class="card" style="padding:12px 16px;font-size:13px;line-height:1.5;color:#b3261e">' +
      '⚠️ <b>Chưa khai Tài khoản chi phí biếu tặng trong Cài đặt.</b> Đơn duyệt rồi vẫn chưa ghi sổ được. Nhờ giám đốc và kế toán trưởng chọn tài khoản trước.</div>' : '') +
    (kq.duyet_duoc ? '' : '<div style="font-size:13px;line-height:1.5;color:var(--ui-text-3,#475467);margin:0 4px 12px">' +
      'Giám đốc duyệt lần cuối khi ghi sổ. Đơn quầy xin bạn duyệt nằm ở <b>Chờ quản lý</b>.</div>');

  /* Ba họ chip ba màu, cùng bảng màu với màn Danh sách phiếu hoàn tiền:
     ba hàng xếp chồng mà cùng một màu thì không biết mình đang lọc theo
     cái gì. Anh Việt nhắc 31/08/2026. */
  var cc = dtgCongCu(kq);
  html += dsCongCu(cc);

  /* v1183: giám đốc thấy hai mục riêng. Đủ chứng cứ thì chọn rồi duyệt cùng lúc; Cần xem thì mở từng đơn. */
  var du = [], xem = [], thieu = [], khac = [];
  dong.forEach(function (r) {
    (r.chang === 'chua_khai' ? thieu : !kq.duyet_duoc || !r.chung_cu ? khac : r.chung_cu.du ? du : xem).push(r);
  });
  var conChon = {};
  du.forEach(function (r) { if (dtgChon[r.name]) conChon[r.name] = 1; });
  dtgChon = conChon;
  if (!dong.length) {
    html += '<div class="card"><div class="emp" style="padding:24px"><div class="e1">🎁</div>' +
      '<div>Không có đơn hàng tặng nào trong nhóm này.</div></div></div>';
  }
  var tenDiem = {};
  (kq.diem || []).forEach(function (o) { tenDiem[o.k] = o.ten; });
  var veDon = function (r) {
    var tt = r.chang === 'chua_khai' ? 'Chưa khai xong' : r.chang === 'cho_quan_ly' ? 'Chờ quản lý' : (r.vgb_tang_duyet || 'Chờ duyệt');
    var m = dtgMauTt(tt);
    var mo = !!dtgMo[r.name];
    var laDu = du.indexOf(r) >= 0;
    var tich = laDu && !!dtgChon[r.name];
    html += '<div class="card" style="' + (tich ? 'border-color:var(--ui-robin-text,#0A7186);box-shadow:0 0 0 1px var(--ui-robin-text,#0A7186)' : '') + '">' +
      '<div class="hub" data-dtgm="' + h(r.name) + '" style="align-items:flex-start;border-bottom:0;cursor:pointer' + (laDu ? ';padding-left:4px' : '') + '">' +
      (laDu ? '<button type="button" data-dtgck="' + h(r.name) + '" role="checkbox" aria-checked="' + tich +
        '" aria-label="Chọn đơn ' + h(r.custom_pancake_display_id || r.name) + '" style="flex:0 0 44px;width:44px;height:44px;margin:-8px 0 0;border:0;background:transparent;' +
        'padding:0;font-size:22px;color:var(--ui-robin-text,#0A7186);cursor:pointer;display:flex;align-items:center;justify-content:center">' + (tich ? '☑' : '☐') + '</button>' : '') +
      '<div class="ht" style="min-width:0"><div class="h1">' + h(r.customer_name || 'Khách lẻ') + '</div>' +
      '<div class="h2" style="color:var(--ui-text-2,#344054)">' + h(r.vgb_tang_ly_do || 'Chưa ghi lý do') + '</div>' +
      '<div class="h2" style="margin-top:2px">' + h(r.custom_pancake_display_id ? '#' + r.custom_pancake_display_id : r.name) + ' · ' + h(tenDiem[r.diem_ban] || 'Chưa rõ điểm bán') + '</div></div>' +
      '<div style="text-align:right;white-space:nowrap">' +
      '<b style="font-size:15px">' + money(r.grand_total) + ' đ</b>' +
      '<div style="font-size:13px;color:var(--ui-text-3,#667085)">' + h(r.creation || '') + '</div></div></div>' +
      /* Khoi chi tiet nam NGOAI hang bam, chiem ca chieu ngang man hinh.
         Truoc 02/09/2026 no nam trong cot chu cua hang, tuc la bi ep giua
         cai bieu tuong ben trai va cot tien ben phai; tren dien thoai cot
         do con chung ba muoi ky tu nen chu xuong dong tung chu mot. Anh
         Viet gui anh chup: "no dang bi ep dong".
         Nam ngoai con duoc mot cai loi thu hai: bam vao trong phan chi
         tiet khong con lam dong sap hang lai. */
      '<div style="padding:0 16px 14px;margin-top:-6px">' +
      dtgNhan([
        [tt, m[0], m[1], m[2]],
        r.nhan_loai ? [r.nhan_loai, 'transparent', 'rgba(18,22,25,.14)', '#4B5359'] : null,
        r.da_ghi_so ? ['Đã ghi sổ', '#ecfdf3', '#a6f4c5', '#05603a'] : null,
        r.cho_lau ? ['Chờ ' + r.cho_ngay + ' ngày', '#fef2f2', '#fecaca', '#b3261e'] : null,
      ]) +
      (kq.duyet_duoc && r.chung_cu ? dtgDeXuat(r.chung_cu) : '') +
      (mo ? dtgThan(r, kq) : '') +
      /* v1185 (anh Việt 29/12/2026: "sao cứ phải nhấn 2 lần thì nó mới ra cái chỗ để duyệt"): nút quyết nằm ngay trên
         thẻ, không phải mở đơn mới thấy. Mở đơn thì nút xuống cuối phần chi tiết (dtgThan), không vẽ hai lần. */
      (mo ? '' : dtgNut(r, kq, r.con_thieu || [])) +
      '<button type="button" data-dtgm="' + h(r.name) + '" aria-expanded="' + mo + '" style="display:flex;align-items:center;justify-content:center;gap:6px;width:100%;min-height:44px;margin:4px 0 -8px;border:0;' +
      'background:transparent;font-family:inherit;font-size:15px;font-weight:600;color:var(--ui-robin-text,#0A7186);cursor:pointer">' + (mo ? 'Thu gọn' : 'Xem từng món') + '</button>' +
      '</div></div>';
  };
  var veMuc = function (tieuDe, ds, nut) {
    if (!ds.length) return;
    html += '<div style="display:flex;align-items:center;justify-content:space-between;gap:8px;min-height:44px"><div class="sec">' + tieuDe + '</div>' + (nut || '') + '</div>';
    ds.forEach(veDon);
  };
  var soChon = Object.keys(dtgChon).length;
  dtgTienChon = du.reduce(function (t, r) { return t + (dtgChon[r.name] ? Number(r.grand_total) || 0 : 0); }, 0);
  veMuc('Đủ chứng cứ · ' + du.length + ' đơn', du,
    '<button type="button" data-dtgtat="1" style="flex:none;min-height:44px;padding:0 4px;border:0;background:transparent;font-family:inherit;font-size:15px;font-weight:600;' +
    'color:var(--ui-robin-text,#0A7186);cursor:pointer">' + (soChon === du.length ? 'Bỏ chọn tất cả' : 'Chọn tất cả') + '</button>');
  veMuc('Cần xem · ' + xem.length + ' đơn', xem);
  veMuc('Chưa khai xong · ' + thieu.length + ' đơn', thieu);
  veMuc((du.length || xem.length || thieu.length ? 'Đơn khác · ' : '') + khac.length + ' đơn', khac);
  if (kq.con_nua) html += '<div style="font-size:13px;color:var(--ui-text-3,#667085);text-align:center;margin:4px 0 12px">Đang hiện ' + dong.length + ' trên tổng ' + kq.tong_dong + ' đơn. Lọc hoặc tìm để thu hẹp.</div>';

  var than = frame(DTG_TEN, html, {
    /* Chưa chọn đơn nào thì đáy màn chỉ có Báo cáo; chọn rồi thì nút duyệt lên thay, kèm tổng tiền. */
    footer: soChon ? '<button class="btn" data-dtgduyetnhieu="1" style="width:100%;margin:0">Duyệt ' + soChon + ' đơn · ' + money(dtgTienChon) + ' đ</button>' :
      '<button class="btn gh" data-dtgbc="1" style="width:100%;margin:0">📊 Báo cáo hàng tặng</button>',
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
  var s = '<div style="margin-top:10px;padding-top:10px;border-top:1px solid rgba(18,22,25,.08)">';
  /* `flex-shrink:0` cho o nhan va `min-width:0` cho o gia tri la hai nua
     cua cung mot viec: khong co chung thi trinh duyet co the bop o gia tri
     xuong con vai ky tu roi be chu xuong dong tung chu mot. */
  var d = function (nhan, gt, dam) {
    if (!gt && gt !== 0) return '';
    return '<div style="display:flex;gap:8px;font-size:13px;margin-top:3px;' +
      'align-items:baseline">' +
      '<span style="color:var(--ui-text-3,#667085);flex:0 0 auto;min-width:112px">' + nhan + '</span>' +
      '<span style="color:' + (dam ? '#0f766e;font-weight:700' : '#344054') +
      ';flex:1;min-width:0;word-break:break-word">' + h(String(gt)) +
      '</span></div>';
  };
  if (!ct) {
    s += '<div style="font-size:13px;color:var(--ui-text-3,#667085)">Đang đọc từng món...</div>';
    return s + '</div>';
  }
  s += '<div style="font-size:13px;font-weight:700;color:#475467;margin-bottom:5px">' +
    'Món tặng</div>';
  (ct.mon || []).forEach(function (x) {
    s += '<div style="display:flex;align-items:center;gap:10px;font-size:15px;padding:6px 0;border-bottom:1px solid rgba(18,22,25,.06)">' + anhMon(anhNho(x.anh)) +
      '<span style="flex:1;min-width:0;color:var(--ui-ink,#344054)">' + h(x.item_name || x.item_code) +
      ' <span style="color:var(--ui-text-3,#667085)">x' + (x.qty || 0) + '</span></span>' +
      '<b style="white-space:nowrap">' + money(x.amount) + ' đ</b></div>';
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
      'border:1px solid #fecaca;border-radius:8px;font-size:13px;color:#b3261e">' +
      'Đơn <b>Đền bù sự cố</b> chưa có ảnh chứng minh nên chưa duyệt được. ' +
      'Nhờ người lập đính ảnh vào đơn rồi bấm lưu lại.</div>';
  }
  /* v1183: từng mục máy đã kiểm, để người duyệt thấy vì sao đơn đủ hay chưa đủ. */
  if (ct.chung_cu && (ct.chung_cu.muc || []).length) {
    s += '<div style="margin-top:10px;font-size:13px;line-height:1.55"><b style="color:#475467">Hệ thống đã kiểm</b>' +
      ct.chung_cu.muc.map(function (m) {
        return '<div style="display:flex;gap:7px;margin-top:3px;color:' + (m.dat === 1 ? '#05603a' : '#9a3412') + '"><span style="flex:0 0 20px;text-align:center">' +
          (m.dat === 1 ? '✓' : m.dat === 0 ? '!' : '?') + '</span><span style="min-width:0">' + h(m.ten) + ': ' + h(m.cau) + '</span></div>';
      }).join('') + '</div>';
  }
  s += '<div style="height:8px"></div>' + d('Mã đơn', r.name);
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
      'border:1px solid #fcd34d;border-radius:8px;font-size:13px;color:#92400e">' +
      'Người lập này đã lập <b>' + (ct.thang_nay.so || 0) + ' đơn tặng</b> trong tháng, ' +
      'tổng <b>' + money(ct.thang_nay.tien || 0) + ' đ</b>.</div>';
  }
  if (['System Manager', 'Sales User', 'Sales Manager', 'Accounts User', 'Accounts Manager', 'Giám đốc', 'VGB - Quản lý cửa hàng', 'AP Giám đốc'].some(hasRole)) s += '<div style="margin-top:10px"><button class="btn gh" data-dtgbill="' + h(r.name) +
    '" style="width:100%;margin:0;min-height:44px">Xem lại bill</button></div>';
  /* v607: noi TRUOC con thieu gi, khong de giam doc bam Duyet roi moi bat
     "Khong duyet duoc" (ca #95631). Don thieu thi nut Duyet mo, thay vao
     do la nut nhac nguoi lap bo sung. */
  var thieu = (ct.cau_thieu || []);
  if (!r.da_ghi_so && thieu.length) {
    s += '<div style="margin-top:10px;padding:8px 10px;background:#fef2f2;border:1px solid #fecaca;' +
      'border-radius:8px;font-size:13px;color:#b3261e;line-height:1.55"><b>Chưa duyệt được, còn thiếu:</b>' +
      thieu.map(function (c) { return '<div>- ' + h(c) + '</div>'; }).join('') + '</div>';
  }
  return s + dtgNut(r, kq, thieu) + '</div>';
}

/* Hàng nút quyết của một đơn, dùng cho cả thẻ thu gọn lẫn phần mở. thieu: các mục còn thiếu, có thì không hiện Duyệt. */
function dtgNut(r, kq, thieu) {
  var s = '', nut = function (thuoc, chu, phu) {
    return '<button class="btn' + (phu ? ' gh' : '') + '" ' + thuoc + '="' + h(r.name) + '"' +
      (thuoc === 'data-dtgok' ? ' data-dtgtom="' + h((r.customer_name || 'Khách lẻ') + ', ' + money(r.grand_total) + ' đ.' +
        (r.chung_cu && !r.chung_cu.du ? ' Cần xem: ' + (r.chung_cu.can_xem || []).slice(0, 3).join('; ') + '.' : '')) + '"' : '') +
      ' style="flex:' + (phu ? 1 : 2) + ' 1 0;min-width:0;margin:0;min-height:44px;padding:8px 12px;font-size:15px">' + chu + '</button>';
  };
  var hang = function (x) { return '<div style="display:flex;gap:8px;margin-top:12px">' + x + '</div>'; };
  if (r.da_ghi_so) return '';
  /* v838: giám đốc mở đơn còn chờ quản lý thì vẫn bấm Duyệt đơn như cũ: duyệt đơn tính luôn bước quản lý
     (máy chủ _ghi_duyet). Ca staging #296 giám đốc duyệt một đơn tặng mới lập phải ghi sổ được. */
  if (r.chang === 'cho_quan_ly' && kq.duyet_duoc) {
    s += '<div style="margin-top:10px;font-size:13px;line-height:1.45;color:#9C4A08">Đơn còn chờ ' + h(r.vgb_tang_ql_ten || 'quản lý') +
      ' duyệt tại quầy. Giám đốc duyệt đơn thì tính luôn bước quản lý.</div>';
  }
  if (r.chang === 'chua_khai' && kq.duyet_duoc && !thieu.length) {
    s += '<div style="margin-top:10px;font-size:13px;line-height:1.45;color:#9C4A08">Người lập chưa chọn quản lý để xin duyệt. ' +
      'Giám đốc duyệt đơn thì tính luôn bước quản lý.</div>';
  }
  if (r.chang === 'cho_quan_ly' && !kq.duyet_duoc) {
    /* v838: bậc quản lý. Người được xin thấy hai nút; người khác chỉ thấy đang chờ ai. */
    if (r.ql_duoc && !thieu.length) s += hang(nut('data-dtgqltc', 'Từ chối', 1) + nut('data-dtgqlok', 'Duyệt cho giao'));
    else if (!r.ql_duoc) {
      s += '<div style="margin-top:10px;font-size:13px;line-height:1.45;color:#9C4A08">Đang chờ ' + h(r.vgb_tang_ql_ten || 'quản lý') +
        ' duyệt tại quầy. Chỉ người đó hoặc giám đốc bấm duyệt được.</div>';
    }
  } else if (kq.duyet_duoc && (r.vgb_tang_duyet || 'Chờ duyệt') !== 'Đã duyệt') {
    s += hang(nut('data-dtgtc', 'Từ chối', 1) + (thieu.length ? nut('data-dtgnhac', 'Nhắc người lập') : nut('data-dtgok', 'Duyệt đơn')));
  } else if (kq.duyet_duoc && r.vgb_tang_duyet === 'Đã duyệt') {
    s += hang(nut('data-dtgtc', 'Rút lại, từ chối đơn này', 1));
  }
  return s;
}

/* Còn đứng ở màn này không. Hỏi theo thẻ đang hiện, không theo số lần vẽ: lọc hay tải lại cùng màn thì chi tiết về vẫn vẽ. */
function dtgDangDung() { return !!root.querySelector('[data-dtgthe]'); }

/* Đơn này đang có lượt đọc của ĐÚNG cửa, người và lần đọc hiện tại không. */
function dtgDangDoc(ma) {
  var d = dtgDoc[ma];
  return !!d && d.cua === dtgCua && d.dau === dtgDauDoc && d.nguoi === S.user;
}

/* Bỏ chi tiết đã đọc và cả lượt đang đọc dở của một đơn vừa đổi, để lần vẽ sau đọc số mới. */
function dtgQuen(ma) { delete dtgChiTiet[ma]; delete dtgDoc[ma]; }

/* Đọc chi tiết một đơn rồi vẽ lại. Thẻ đã mở ngay lúc chạm; chạm thêm trong lúc chờ không đọc lần hai. */
async function dtgDocCt(ma) {
  if (dtgChiTiet[ma] || dtgDangDoc(ma)) return;
  /* Lượt đọc mang theo cửa, người và lần đọc của nó. Đổi cửa giữa chừng thì lượt cũ không giữ chỗ của lượt mới,
     và khi về muộn thì không ghi, không xoá dấu, không vẽ gì lên cửa mới. */
  var luot = dtgDoc[ma] = { cua: dtgCua, dau: dtgDauDoc, nguoi: S.user }, loi = null, ct = null;
  try {
    ct = await api('vagabond.hang_tang.' + (luot.cua === 'SOTANG' ? 'chi_tiet_so_tang' : luot.cua === 'DUYETTANG' ? 'chi_tiet_duyet_tang' : 'chi_tiet'), { name: ma });
  } catch (e) { loi = e; }
  if (dtgDoc[ma] !== luot) return;
  var dung = dtgDangDoc(ma);
  delete dtgDoc[ma];
  if (!dung) return;
  if (!loi) dtgChiTiet[ma] = ct;
  if (!dtgDangDung()) return;
  if (loi) {
    delete dtgMo[ma];
    if (qvLoi(loi, DTG_TEN)) return;
    dtgVe();
    return baoTin(errMsg(loi), 'Không đọc được chi tiết đơn');
  }
  dtgVe();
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
      dtgQuen(ds[i]);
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
    return dtgVe();
  }
  t = ev.target.closest('[data-dtgthe]');
  if (t) {
    var ch = t.getAttribute('data-dtgthe');
    dtgChang = dtgChang === ch ? '' : ch;
    return go(scrDuyetTang, true);
  }
  t = ev.target.closest('[data-dtgtat]');
  if (t) {
    var ck = Array.prototype.slice.call(root.querySelectorAll('[data-dtgck]')).map(function (o) { return o.getAttribute('data-dtgck'); });
    var het = ck.every(function (m) { return dtgChon[m]; });
    dtgChon = {};
    if (!het) ck.forEach(function (m) { dtgChon[m] = 1; });
    return dtgVe();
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
      (t.getAttribute('data-dtgtom') || '') + ' Duyệt sẽ đổi đơn nháp sang hôm nay, ghi sổ và gửi phát hành theo cấu hình. Nếu kẹt, hệ thống giữ quyết định duyệt và báo rõ lý do. Ghi thêm ý kiến nếu cần.',
      '', { nhieu_dong: 1, goi_y: 'Ví dụ: đồng ý tặng, trừ vào ngân sách marketing tháng 8' });
    if (y === null) return;
    try {
      var kq = await api('vagabond.hang_tang.duyet', { name: ma, y_kien: y || '' });
      if (kq.loi) await baoTin(kq.loi, 'Kết quả duyệt hàng tặng');
      else if (kq.thong_bao) await baoTin(kq.thong_bao, 'Đã ghi sổ, chờ phát hành');
      else toast(kq.xuat_hddt ? 'Đã duyệt, ghi sổ và gửi phát hành HĐĐT.' : 'Đã duyệt.');
    } catch (e) { return baoTin(errMsg(e), 'Không duyệt được'); }
    dtgQuen(ma);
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
    dtgQuen(maQ);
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
    dtgQuen(maQt);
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
    dtgQuen(maTc);
    return go(scrDuyetTang, true);
  }

  t = ev.target.closest('[data-dtgm]');
  if (t) {
    var maM = t.getAttribute('data-dtgm');
    /* v1185: mở hay thu ngay lúc chạm. Trước đây phải chờ hai lượt đọc mới thấy gì, nên người dùng chạm lần hai và
       lần hai lại đóng đơn (anh Việt 29/12/2026). Đang đọc dở mà chạm nữa thì giữ mở. */
    if (dtgMo[maM] && dtgDangDoc(maM)) return;
    if (dtgMo[maM]) { delete dtgMo[maM]; return dtgVe(); }
    dtgMo[maM] = 1;
    dtgVe();
    return dtgDocCt(maM);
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
