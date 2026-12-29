/* ---------- 34. CRM: Tang qua khach VIP ----------

Anh Viet dat bai 25/08/2026: thay bang tinh cua chi Loan Anh, nam sheet,
347 dong, bon mua qua.

Ba diem cua man nay khac han mot man danh sach thong thuong, va ca ba deu
doc ra tu du lieu that chu khong tu de bai:

1. HAI NHAN TRANG THAI TREN MOI DONG DEU BAM DUOC NGAY TAI CHO. Nguoi truc
   dien thoai goi xong sau muoi cuoc thi bam sau muoi lan. Bat mo va dong
   sau muoi cai form la ly do nguoi ta quay lai dung Excel.

2. KHUNG XANH DUOI O SO DIEN THOAI. Go toi dau boc toi do. Nguoi nhap THAY
   NGAY may doc ra so gi va ai nghe may, chu khong phai luu xong roi moi
   biet may hieu sai. Xem vagabond/sdt_boc.py.

3. HAI O SO DIEN THOAI CHU KHONG MOT. O tren la so cua CHINH khach, dung de
   dinh danh va la so duy nhat duoc gui tin Zalo. O duoi la so nguoi nhan
   thuc te cho shipper goi, duoc phep la so tro ly hay quan gia.

Moi con so tien va so luong deu do may chu chot lai (QT-19). Man nay chi ve.
*/

var tq = {
  dot: '', ten_dot: '', loc: 'tat_ca', nhom: '', tim: '', cua: '', ngay: '',
  dm: null, form: null, boc: null
};

function tqCss() {
  if (document.getElementById('tqCss')) return;
  var st = document.createElement('style');
  st.id = 'tqCss';
  st.textContent =
    '.tqd{background:#fff;border-radius:14px;padding:14px;margin:0 12px 10px;' +
    'box-shadow:0 1px 3px rgba(16,24,40,.08);cursor:pointer}' +
    '.tqd:active{transform:scale(.99)}' +
    '.tqd .t1{font-size:16.5px;font-weight:700;color:#101828}' +
    '.tqd .t2{font-size:12.5px;color:#98a2b3;margin-top:3px}' +
    '.tqd .t3{display:flex;gap:14px;margin-top:10px}' +
    '.tqd .t3 div{font-size:12px;color:#667085}' +
    '.tqd .t3 b{display:block;font-size:17px;color:#101828}' +
    '.tqr{background:#fff;border-radius:12px;padding:11px 12px;margin:0 12px 8px;' +
    'box-shadow:0 1px 2px rgba(16,24,40,.06)}' +
    '.tqr{cursor:pointer}' +
    '.tqr.loi{border:1px solid #fda29b}' +
    '.tqr .r0{display:flex;gap:10px;align-items:flex-start}' +
    '.tqr .r0 .th{flex:1;min-width:0}' +
    '.tqr .mui{color:#c3c8d4;font-size:20px;line-height:40px;flex:0 0 auto}' +
    '.tqds .chip{min-height:44px;display:inline-flex;align-items:center}' +
    '.tqmon .vxx{min-width:44px;min-height:44px}' +
    '.tqr .rw{font-size:13px}' +
    '.tqr .rg{font-size:13px;color:#667085;margin-top:8px;line-height:1.45;' +
    'display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden}' +
    '.tqtk{margin:6px 12px 2px;font-size:13px;color:#475467;line-height:1.5}' +
    '.tqtk b{color:#101828}' +
    '.tqkg{display:flex;gap:8px;flex-wrap:wrap;margin-top:2px}' +
    '.tqkg .vt{min-height:44px;display:inline-flex;align-items:center}' +
    '.tqth{font-size:13px;color:#b54708;line-height:1.55;margin:0;padding-left:18px}' +
    '.tqr .r1{display:flex;align-items:flex-start;gap:4px 8px;flex-wrap:wrap}' +
    '.tqr .r1 b{flex:1 1 60%;min-width:0;font-size:15.5px;color:#101828;font-weight:600}' +
    '.tqr .r2{font-size:12.5px;color:#667085;margin-top:3px}' +
    '.tqr .r3{font-size:12px;color:#98a2b3;margin-top:2px}' +
    '.tqr .r4{display:flex;gap:7px;margin-top:9px;flex-wrap:wrap}' +
    '.tqr .rw{color:#b42318;background:#fef3f2;border-radius:8px;' +
    'padding:6px 8px;margin-top:8px;line-height:1.45}' +
    '.tqn{font-size:11.5px;font-weight:600;border-radius:999px;padding:2px 9px;' +
    'background:#eceff2;color:#5c6670;white-space:nowrap}' +
    '.tqb{font-size:12.5px;font-weight:700;border:1px solid transparent;' +
    'border-radius:999px;padding:6px 12px;cursor:pointer;-webkit-tap-highlight-color:transparent;' +
    'min-height:44px;display:inline-flex;align-items:center;font-size:13px}' +
    '.tqb:active{transform:scale(.96)}' +
    '.tqb.cho{background:#fef0c7;color:#b54708}' +
    '.tqb.xong{background:#d1fadf;color:#027a48}' +
    '.tqb.di{background:#e0eaff;color:#3538cd}' +
    '.tqok{background:#ecfdf3;border:1px solid #abefc6;color:#067647;font-size:12.5px;' +
    'border-radius:10px;padding:9px 11px;margin-top:7px;line-height:1.5}' +
    '.tqwarn{background:#fffaeb;border:1px solid #fedf89;color:#b54708;font-size:12.5px;' +
    'border-radius:10px;padding:9px 11px;margin-top:7px;line-height:1.5}' +
    '.tqlc{background:#f7f8fa;border:1px solid #e4e7ec;border-radius:10px;padding:11px;' +
    'font-size:13.5px;color:#344054;white-space:pre-wrap;line-height:1.6;margin-top:6px}' +
    '.tqmon{display:flex;align-items:center;gap:8px;background:#fff;border-radius:10px;' +
    'padding:9px 10px;margin-bottom:7px;box-shadow:0 1px 2px rgba(16,24,40,.06)}' +
    '.tqmon .m1{flex:1;min-width:0;font-size:14.5px;color:#101828;overflow:hidden;' +
    'text-overflow:ellipsis;white-space:nowrap}' +
    /* v714: ba nut tren tung the va man Len don tang (anh Viet 04/12/2026). */
    '.tqnut{display:flex;gap:8px;margin-top:9px}' +
    '.tqnut .btn{flex:1;margin:0;min-height:44px;padding:8px 10px;font-size:13.5px}' +
    '.tqng{font-size:13px;font-weight:600;border-radius:999px;padding:4px 10px;min-height:28px;' +
    'display:inline-flex;align-items:center;white-space:nowrap}' +
    '.tqng.xam{background:#eceff2;color:#5c6670}' +
    '.tqng.vang{background:#fef0c7;color:#b54708}' +
    '.tqng.xanh{background:#d1fadf;color:#027a48}' +
    '.tqng.lam{background:#e0eaff;color:#3538cd}' +
    '.tqdon .vxl.muc{margin-top:20px;font-weight:700;color:#101828;font-size:14px}';
  document.head.appendChild(st);
}

/* ---------- Man 1: danh sach dot ---------- */

/* v708 (Codex #631 UI113): hàng chip trạng thái đợt có đếm số (cả số 0) và chip màu trên từng thẻ đợt.
   Chữ và số đếm lấy từ máy chủ (tang_qua.chip_tt_dot, ten_tt_ngan), ở đây chỉ chọn màu và lọc. */
var TQ_MAU_TT_DOT = { 'Dang chay': '#15803d', 'Nhap': '#b45309', 'Da dong': '#64748b' };
var tqLocTtDot = '';
/* THUẦN: lọc đợt theo trạng thái; khoá '' giữ nguyên danh sách. Đợt thiếu trạng thái tính là Nháp như máy chủ. */
function tqLocDot(ds, k) {
  return (ds || []).filter(function (x) { return locKhop(k, x.trang_thai_dot || 'Nhap'); });
}
function tqChipTtDot(d) {
  var k = d.trang_thai_dot || 'Nhap';
  if (!d.ten_tt_ngan) return '';
  return '<span style="display:inline-block;background:' + (TQ_MAU_TT_DOT[k] || '#64748b') + ';color:#fff;border-radius:6px;padding:1px 8px;' +
    'font-size:13px;line-height:20px;margin-left:6px;vertical-align:1px">' + h(d.ten_tt_ngan) + '</span>';
}

async function scrTqDot() {
  if (qvChan('TQV')) return;
  tqCss();
  frame('Tặng quà khách VIP', '<div class="emp"><div class="e1">⏳</div></div>');
  var kq;
  try { kq = await api('vagabond.tang_qua.ds_dot'); }
  catch (e) {
    return frame('Tặng quà khách VIP',
      '<div class="emp"><div class="e1">⚠️</div><div class="e2">' + h(errMsg(e)) + '</div></div>');
  }
  var dsGoc = kq.ds || [];
  var ds = tqLocDot(dsGoc, tqLocTtDot);
  var chipTt = dsGoc.length ? '<div style="padding:10px 12px 4px">' + locGon([{ ten: 'Trạng thái', tap: tqLocTtDot, html: '<div class="chips">' +
    (kq.chip_tt || []).map(function (t) {
      return posChipNut('data-tqtt="' + h(t.k) + '"', h(t.ten) + ' <b>' + (t.so || 0) + '</b>', tqLocTtDot === t.k, false, TQ_MAU_TT_DOT[t.k]);
    }).join('') + '</div>' }]) + '</div>' : '';
  var than = ds.length ? ds.map(function (d) {
    return '<div class="tqd" data-dot="' + h(d.name) + '" data-ten="' + h(d.ten_dot) + '">' +
      '<div class="t1">' + h(d.ten_dot) + tqChipTtDot(d) + '</div>' +
      '<div class="t2">' + h(d.ten_dip || d.dip || '') + (d.nam ? ' ' + d.nam : '') + '</div>' +
      '<div class="t3">' +
      '<div><b>' + (d.tong || 0) + '</b>khách</div>' +
      '<div><b>' + (d.da_lh || 0) + '</b>đã liên hệ</div>' +
      /* v914: đợt Món mới không tặng gì, cột ba đếm khách đã đồng ý đặt. */
      (d.dip === 'Mon moi' ? '<div><b>' + (d.da_xn || 0) + '</b>đồng ý</div>'
        : '<div><b>' + (d.da_tang || 0) + '</b>đã tặng</div>') +
      '</div>' +
      '<div class="t2" style="margin-top:8px">' + tqCauNganSach(d, d.ngan_sach) + '</div>' +
      /* Nut nhan ban nam TRONG the nhung tach data rieng. Bam vao the la mo
         dot, bam dung nut la nhan ban - nen o tren phai soi data-nb TRUOC
         data-dot, khong thi bam nut cung chi mo dot. */
      (kq.chi_doc ? '' : '<div style="display:flex;gap:8px;margin-top:8px">' +
      '<button class="btn gh" data-sd="' + h(d.name) + '" ' +
      'style="flex:1;margin:0;padding:7px 10px;font-size:13px">✏️ Sửa đợt</button>' +
      '<button class="btn gh" data-nb="' + h(d.name) + '" data-nbten="' + h(d.ten_dot) + '" ' +
      'style="flex:1;margin:0;padding:7px 10px;font-size:13px">🗓️ Nhân bản</button>' +
      '</div>') + '</div>';
  }).join('') : dsGoc.length ? '<div class="emp"><div class="e1">🔎</div>' +
    '<div class="e2">Không có đợt nào ở trạng thái này</div>' +
    '<div class="e3">Bấm chip Tất cả để xem mọi đợt</div></div>' : '<div class="emp"><div class="e1">🎁</div>' +
    '<div class="e2">Chưa có đợt tặng quà nào</div>' +
    '<div class="e3">Bấm nút cộng ở góc dưới bên phải để mở đợt đầu tiên, ví dụ Trung thu 2026</div></div>';

  var b = frame('Tặng quà khách VIP', chipTt + than, {
    fab: !kq.chi_doc,
    onFab: function () { tqd.form = null; go(scrTqLapDot); }
  });
  b.onclick = function (e) {
    var tt = e.target.closest('[data-tqtt]');
    if (tt) { tqLocTtDot = tt.getAttribute('data-tqtt') || ''; return scrTqDot(); }
    var nb = e.target.closest('[data-nb]');
    if (nb) return tqNhanBan(nb.dataset.nb, nb.dataset.nbten);
    var sd = e.target.closest('[data-sd]');
    if (sd) return tqSuaDot(sd.dataset.sd);
    var t = e.target.closest('[data-dot]');
    if (!t) return;
    tq.dot = t.dataset.dot;
    tq.ten_dot = t.dataset.ten;
    tq.loc = 'tat_ca'; tq.nhom = ''; tq.tim = '';
    go(scrTqDs);
  };
}

/* ---------- Man 2: danh sach khach trong mot dot ---------- */

var TQ_CHIP = [
  ['tat_ca', 'Tất cả'], ['chua_lien_he', 'Chưa liên hệ'],
  ['cho_len_don', 'Chờ lên đơn'], ['da_len_don', 'Đã lên đơn'],
  ['chua_tang', 'Chưa tặng'], ['da_tang', 'Đã nhận'],
  ['sdt_loi', 'Số cần xem lại'], ['da_huy', 'Đã huỷ']
];
/* Hang chip thu ba: ngay giao (v709, #644). */
var TQ_NGAY = [['', 'Mọi ngày giao'], ['hom_nay', 'Giao hôm nay'], ['7_ngay', '7 ngày tới'], ['chua_co', 'Chưa có ngày']];

/* Mot cau ngan sach dung chung cho the dot va dau danh sach. So do may chu dem (QT-19). */
function tqCauNganSach(t, nganSach) {
  t = t || {};
  var cau = '<b>' + (t.so_banh || 0) + '</b> bánh, giá bán <b>' + money(t.gia_tri || 0) + ' đ</b>';
  if (Number(nganSach) > 0) cau += ' trên ngân sách ' + money(nganSach) + ' đ' +
    ((t.gia_tri || 0) > Number(nganSach) ? ' <b style="color:#b42318">(vượt)</b>' : '');
  cau += ' · đã lên đơn <b>' + (t.da_len_don || 0) + '</b>';
  if (t.thieu_gia) cau += ' · ' + t.thieu_gia + ' món chưa có giá bán';
  return cau;
}

async function scrTqDs() {
  if (qvChan('TQV')) return;
  tqCss();
  if (!tq.dot) return go(scrTqDot);
  frame(tq.ten_dot || 'Danh sách tặng quà', '<div class="emp"><div class="e1">⏳</div></div>');
  var kq;
  /* Don da huy ben ban hang thi phieu tro ve cho len don. Loi o buoc nay
     khong chan danh sach: danh sach van phai mo duoc. */
  if ((S.roles || []).some(function (r) { return ['Sales User', 'Sales Manager', 'System Manager', 'Marketing'].indexOf(r) >= 0; })) try { await api('vagabond.tang_qua_don.cap_nhat_tu_don', { dot: tq.dot }); } catch (e0) { }
  try {
    kq = await api('vagabond.tang_qua.danh_sach',
      { dot: tq.dot, loc: tq.loc, nhom: tq.nhom, tim: tq.tim, cua: tq.cua, ngay: tq.ngay });
  } catch (e) {
    return frame(tq.ten_dot || 'Danh sách tặng quà',
      '<div class="emp"><div class="e1">⚠️</div><div class="e2">' + h(errMsg(e)) + '</div></div>');
  }
  tqVeDs(kq);
}

/* v914 (anh Việt chọn A, 19/12/2026): đợt dịp Món mới dùng lại danh sách VIP để Sales nhắn món mới qua Zalo
   cá nhân của tiệm. Không có quà nên bỏ hai chip tặng và chip Chờ lên đơn; nút chính là Nhắn Zalo. */
function tqLaMonMoi(dot) { return !!dot && dot.dip === 'Mon moi'; }
var TQ_CHIP_BO_MON_MOI = { chua_tang: 1, da_tang: 1 };

function tqVeDs(kq) {
  var dem = kq.dem || {};
  tq.monMoi = tqLaMonMoi(kq.dot);
  var chip = '<div class="chips">' + TQ_CHIP.map(function (c) {
    var so = dem[c[0]] || 0;
    if (c[0] === 'da_huy' && !so) return '';
    if (tq.monMoi && TQ_CHIP_BO_MON_MOI[c[0]]) return '';
    return '<span class="chip' + (kq.loc === c[0] ? ' on' : '') + '" data-loc="' + c[0] + '">' +
      h(c[1]) + ' <b>' + so + '</b></span>';
  }).join('') + '</div>';

  /* Hang hai: nhom khach va nguoi phu trach. Chip Cua toi loc phieu minh
     giu quan he hoac duoc giao lam. */
  var chipNhom = '<div class="chips">' +
    '<span class="chip' + (kq.nhom || kq.cua ? '' : ' on') + '" data-nhom="">Mọi nhóm</span>' +
    '<span class="chip' + (kq.cua === 'toi' ? ' on' : '') + '" data-cua="toi">Của tôi <b>' + (dem.cua_toi || 0) + '</b></span>' +
    (kq.chip_nhom || []).map(function (n) {
      return '<span class="chip' + (kq.nhom === n.k ? ' on' : '') + '" data-nhom="' + h(n.k) + '">' +
        h(n.k) + ' <b>' + n.so + '</b></span>';
    }).join('') + '</div>';

  var dn = kq.dem_ngay || {};
  var chipNgay = '<div class="chips">' + TQ_NGAY.map(function (c) {
    return '<span class="chip' + ((kq.ngay || '') === c[0] ? ' on' : '') + '" data-ngay="' + c[0] + '">' +
      h(c[1]) + (c[0] ? ' <b>' + (dn[c[0]] || 0) + '</b>' : '') + '</span>';
  }).join('') + '</div>';

  var tomTat = '<div class="tqtk">' + (tq.monMoi
    ? '<b>' + (dem.tat_ca || 0) + '</b> khách · còn <b>' + (dem.chua_lien_he || 0) + '</b> khách chưa nhắn · đã lên đơn <b>' +
      ((kq.tong || {}).da_len_don || 0) + '</b>'
    : tqCauNganSach(kq.tong, (kq.dot || {}).ngan_sach)) + '</div>';

  var otim = '<div style="padding:8px 12px 4px">' +
    '<input class="vxi" id="tqTim" placeholder="Tìm theo tên khách, đơn vị hoặc số điện thoại" value="' +
    h(kq.tim || '') + '"></div>';

  var ds = kq.ds || [];
  var than = ds.length ? ds.map(tqDong).join('')
    : '<div class="emp"><div class="e1">🔍</div><div class="e2">Không có dòng nào khớp</div>' +
      '<div class="e3">Thử bỏ bớt bộ lọc, hoặc bấm chip Tất cả</div></div>';

  var b = frame(tq.ten_dot || 'Danh sách tặng quà',
    '<div class="tqds" style="padding:10px 12px 0">' + locGon([{ ten: 'Trạng thái', tap: tq.loc === 'tat_ca' ? '' : tq.loc || '', html: chip }, { ten: 'Nhóm khách', tap: tq.nhom || '', html: chipNhom }, { ten: 'Ngày giao', ngay: 1, html: chipNgay }]) + '</div>' + tomTat + otim + '<div style="padding-top:4px">' + than + '</div>',
    {
      fab: !kq.chi_doc, onFab: function () { tq.form = null; go(scrTqSua); },
      /* Nut cong o goc phai mo tung phieu mot, nut nay them ca chuc nguoi
         mot luc. Hai viec khac han nhau nen hai nut khac nhau. */
      /* MOT nut hanh dong, mo mot bang chon hai duong them khach. Hai
         nut tren thanh tieu de thi khong con cho cho nut Ve. */
      action: kq.chi_doc ? '' : '👥',
      onAction: tqThemKhachKieuGi
    });

  var o = document.getElementById('tqTim');
  if (o) {
    var hen = null;
    o.oninput = function () {
      clearTimeout(hen);
      var v = o.value;
      /* Doi 400ms roi moi hoi may chu: go mot ten dai la muoi lan goi. */
      tq.tim = v;
      hen = setTimeout(scrTqDs, 400);
    };
  }

  b.onclick = function (e) {
    var c = e.target.closest('[data-loc]');
    if (c) { tq.loc = c.dataset.loc; return scrTqDs(); }
    var n = e.target.closest('[data-nhom]');
    if (n) { tq.nhom = n.dataset.nhom; if (!tq.nhom) tq.cua = ''; return scrTqDs(); }
    var cu = e.target.closest('[data-cua]');
    if (cu) { tq.cua = tq.cua === 'toi' ? '' : 'toi'; return scrTqDs(); }
    var ng = e.target.closest('[data-ngay]');
    if (ng) { tq.ngay = ng.dataset.ngay; return scrTqDs(); }
    var nut = e.target.closest('[data-truc]');
    if (nut) return tqBamTrangThai(nut);
    /* v714: ba nut nam TRONG the mang data-ma, nen soi truoc data-ma. */
    var zl = e.target.closest('[data-tqzl]');
    if (zl) return tqNhanZalo(zl.dataset.tqzl);
    var bl = e.target.closest('[data-tqlen]');
    if (bl) { tq.form = { ma: bl.dataset.tqlen }; return go(scrTqLenDon); }
    var bs = e.target.closest('[data-tqsc]');
    if (bs) return tqSaoChep(bs.dataset.tqsc);
    var bh = e.target.closest('[data-tqhuy]');
    if (bh) return tqHuyTang(bh.dataset.tqhuy, bh.dataset.ten, bh.dataset.don);
    var d = e.target.closest('[data-ma]');
    if (d) { tq.form = { ma: d.dataset.ma }; return go(scrTqSua); }
  };
}

/* Buoc ke cua truc lien he khi bam ngay tren dong: ba nac xoay vong. */
var TQ_LH_KE = { 'Chua lien he': 'Da lien he', 'Da lien he': 'Khach xac nhan', 'Khach xac nhan': 'Chua lien he' };

function tqDong(x) {
  if (x.chi_doc) return '<div class="tqr" data-ma="' + h(x.name) + '"><b>' + h(x.ten_khach) + '</b><div>' + h(x.tom_mon || '') + '</div><div>' + h(x.sdt_khach) + '</div><div>' + h(x.ten_tt_tang || '') + '</div></div>';
  var daLh = x.tt_lien_he !== 'Chua lien he';
  var xn = x.tt_lien_he === 'Khach xac nhan';
  var tang = x.tt_tang === 'Da tang';
  var dangXl = x.tt_tang === 'Dang xu ly';
  /* v709: hien TEN nguoi, khong hien email (QT chu ERP, anh Viet 02/12/2026). */
  var phu = [x.don_vi, x.ten_khach_cua || x.khach_cua, x.bo_phan_lam].filter(Boolean).join(' · ');
  /* So hien ra la so NGUOI NHAN neu co, vi do la so shipper goi. Kem ten
     nguoi nghe may de nguoi truc biet minh sap goi cho ai. */
  var so = x.sdt_nhan || x.sdt_khach || '';
  var nghe = x.nguoi_nghe_may ? ' (' + x.nguoi_nghe_may + ')' : '';
  var giao = x.ngay_giao ? 'Giao ' + dmy(x.ngay_giao).slice(0, 5) + (x.khung_gio ? ', ' + x.khung_gio : '') +
    (x.nhan_tai_quay ? ' · nhận tại quầy' : '') : '';
  /* Vien do chi khi KHONG co so nao de goi. Phieu moi co so nguoi nhan thay
     la chuyen thuong, chi ghi chu xam hai dong (nguyen tac 17). */
  var khongSo = !x.co_so_goi;

  /* Bam CA THE la mo phieu (truoc v709 chi bam dung dong ten moi mo). Hai
     chip trang thai mang data-truc nen ham bam soi chung truoc. */
  return '<div class="tqr' + (khongSo ? ' loi' : '') + '" data-ma="' + h(x.name) + '" role="button" tabindex="0" data-phim="1" ' +
    'aria-label="Mở phiếu ' + h(x.ten_khach || '') + '">' +
    '<div class="r0">' + anhMon(x.anh_mon) +
    '<div class="th"><div class="r1"><b>' + h(x.ten_khach || '(chưa có tên)') + '</b>' +
    (x.phan_loai ? '<span class="tqn">' + h(x.phan_loai) + '</span>' : '') + '</div>' +
    (x.tom_mon ? '<div class="r2">' + h(x.tom_mon) + '</div>' : '') +
    (phu ? '<div class="r3">' + h(phu) + '</div>' : '') +
    (so ? '<div class="r3">' + h(so + nghe) + '</div>' : '') +
    (giao ? '<div class="r2">' + h(giao) + '</div>' : '') +
    '</div><span class="mui">&#8250;</span></div>' +
    '<div class="r4">' +
    '<span class="tqb ' + (xn ? 'xong' : daLh ? 'di' : 'cho') + '" data-truc="lien_he" role="button" tabindex="0" data-phim="1" ' +
    'data-ma="' + h(x.name) + '" data-moi="' + h(TQ_LH_KE[x.tt_lien_he] || 'Da lien he') + '">' +
    h(x.ten_tt_lien_he || '') + '</span>' +
    (tq.monMoi ? '' : '<span class="tqb ' + (tang ? 'xong' : dangXl ? 'di' : 'cho') + '" data-truc="tang" role="button" tabindex="0" data-phim="1" ' +
    'data-ma="' + h(x.name) + '" data-moi="' + h(tang ? 'Chua tang' : dangXl ? 'Da tang' : 'Dang xu ly') + '">' +
    h(x.ten_tt_tang || '') + '</span>') +
    (tq.monMoi && !x.don_pancake && !+x.huy ? '' : tqChipDon(x)) +
    /* v714: dong chu xam bi cat nua (anh Viet khoanh do 04/12/2026) doi thanh chip ngan. Cau day du van
       nam trong phieu. */
    (!khongSo && x.chua_sdt_rieng ? '<span class="tqng xam" style="align-self:center">Chưa có SĐT riêng</span>'
      : (!khongSo && x.canh_bao_sdt ? '<span class="tqng vang" style="align-self:center">Số cần xem lại</span>' : '')) +
    '</div>' +
    (khongSo ? '<div class="rw">Chưa có số điện thoại nào để gọi khi giao. Mở phiếu, điền số người nhận.</div>' : '') +
    tqNutDong(x) +
    '</div>';
}

/* v714: chip don tang tren tung dong. Da nhan tu doi khi van don Da giao (may chu, moi gio va khi mo man). */
function tqChipDon(x) {
  if (+x.huy) return '<span class="tqng xam" style="align-self:center">Đã huỷ</span>';
  if (x.don_pancake && x.tt_tang === 'Da tang') return '<span class="tqng xanh" style="align-self:center">Đã nhận</span>';
  if (x.don_pancake) return '<span class="tqng lam" style="align-self:center">Đã lên đơn ' + h(x.don_pancake) + '</span>';
  if (x.don_trang_thai === 'Dang gui') return '<span class="tqng vang" style="align-self:center">Đang gửi đơn</span>';
  if (x.tt_tang === 'Da tang') return '';
  return '<span class="tqng vang" style="align-self:center">Chờ lên đơn</span>';
}

/* v714: ba nut anh Viet dat (04/12/2026). Len don Pancake chi hien khi phieu chua co don; Huy tang an khi
   khach da nhan. Sao chep don tang luon co, ke ca phieu da huy (chep lai cho khach khac). */
function tqNutDong(x) {
  var ma = h(x.name);
  if (tq.monMoi) return tqNutMonMoi(x);
  var conTang = !+x.huy && x.tt_tang !== 'Da tang';
  var len = conTang && !x.don_pancake && x.don_trang_thai !== 'Dang gui'
    ? '<div class="tqnut"><button class="btn" data-tqlen="' + ma + '">🚚 Lên đơn Pancake</button></div>' : '';
  return len + '<div class="tqnut">' +
    '<button class="btn gh" data-tqsc="' + ma + '">📋 Sao chép đơn tặng</button>' +
    (conTang ? '<button class="btn gh" data-tqhuy="' + ma + '" data-ten="' + h(x.ten_khach || '') + '"' +
      (x.don_pancake ? ' data-don="' + h(x.don_pancake) + '"' : '') + '>✖ Huỷ tặng</button>' : '') +
    '</div>';
}

/* v914: nút trên dòng của đợt Món mới. Chỉ có Nhắn Zalo. Khách đồng ý mua là đơn BÁN, khách trả tiền: không có
   nút Lên đơn tặng ở đây (Codex #875 P1: luồng đơn tặng gắn Hàng tặng, gạt công nợ sang chi phí biếu tặng). Dòng
   khách đã xác nhận nhắc Sales lên đơn bán ở Chat tư vấn khách. */
function tqNutMonMoi(x) {
  var ma = h(x.name);
  if (+x.huy) return '';
  var nhan = x.tt_lien_he === 'Chua lien he' ? '💬 Nhắn Zalo' : '💬 Nhắn lại Zalo';
  var nhac = x.tt_lien_he === 'Khach xac nhan' && !x.don_pancake
    ? '<div data-tqban style="font-size:13px;color:#374151;margin-top:6px">Khách muốn mua: lên đơn bán ở Madeleine, thẻ Tạo đơn.</div>' : '';
  return '<div class="tqnut"><button class="btn" data-tqzl="' + ma + '">' + nhan + '</button></div>' + nhac;
}

/* v914: hộp Nhắn Zalo. Zalo cá nhân không cho phần mềm gửi tin, nên máy chỉ soạn sẵn câu chào và ảnh món,
   người cầm điện thoại tiệm gửi cho đúng khách. Điện thoại: mở bảng chia sẻ (ảnh + câu) rồi chọn Zalo, chọn
   khách. Máy tính: chép câu, tải ảnh, mở khung chat Zalo theo số của chính khách. Máy không biết tin tới nơi
   chưa, nên Sales bấm Đã nhắn xong mới đổi chip Đã liên hệ. Tải ảnh TRƯỚC, nút bấm mới gọi chia sẻ (Safari
   đòi gọi ngay trong cú bấm), cùng cách Chia sẻ UNC. */
async function tqNhanZalo(ma) {
  var k = hopKhung('Nhắn Zalo cho khách', '<div data-zlth style="font-size:14px;color:#374151">Đang soạn tin...</div>', '');
  k.box.style.maxWidth = '100%';
  var q = function (sel) { return k.box.querySelector(sel); };
  q('.x').onclick = function () { k.dong(); };
  k.ov.onclick = function (e) { if (e.target === k.ov) k.dong(); };
  var d;
  try { d = await api('vagabond.tang_qua.tin_zalo', { ma: ma }); }
  catch (e) { q('[data-zlth]').innerHTML = '<div style="color:#b42318;min-height:44px">' + h(errMsg(e) || 'Chưa soạn được tin.') + '</div>'; return; }
  var anh = d.anh || [];
  var khongSo = !d.sdt;
  q('[data-zlth]').innerHTML =
    '<div style="font-size:15px;font-weight:700">' + h(d.ten_khach || '') + '</div>' +
    '<div style="font-size:13px;color:#6b7280;margin-top:2px">' + (khongSo
      ? '<span data-zlcb style="color:#b42318">' + h(d.canh_bao || 'Phiếu chưa có số Zalo của chính khách. Vẫn chép được câu, rồi tìm khách trong Zalo.') + '</span>'
      : 'Số Zalo của khách: ' + h(d.sdt)) + '</div>' +
    '<div style="font-size:13px;color:#6b7280;margin:10px 0 4px">Câu chào (sửa được trước khi gửi)</div>' +
    '<textarea data-zlchu class="vxi" rows="6" style="width:100%;box-sizing:border-box;font-size:15px;line-height:1.5;min-height:132px">' + h(d.chu || '') + '</textarea>' +
    (anh.length ? '<div style="display:flex;gap:8px;flex-wrap:wrap;margin-top:10px">' + anh.map(function (a) {
      return '<div style="width:64px;text-align:center">' + anhMon(a.url) + '</div>';
    }).join('') + '</div>' : '<div style="font-size:13px;color:#6b7280;margin-top:8px">Món chưa có ảnh trong danh mục, tin chỉ có chữ.</div>') +
    '<div data-zltt style="font-size:13px;color:#374151;margin-top:10px;min-height:20px"></div>' +
    '<div style="display:flex;gap:8px;margin-top:12px">' +
    '<button class="btn gh" data-zlchep style="flex:1;margin:0;min-height:44px">📋 Chép câu</button>' +
    '<button class="btn" data-zlgui style="flex:1.5;margin:0;min-height:44px" disabled>💬 Gửi qua Zalo</button></div>' +
    '<button class="btn gh" data-zlxong style="width:100%;margin:10px 0 0;min-height:44px">✓ Đã nhắn xong</button>';
  var tt = q('[data-zltt]'), gui = q('[data-zlgui]');
  var chu = function () { return (q('[data-zlchu]') || {}).value || ''; };
  q('[data-zlchep]').onclick = async function () {
    tt.textContent = (await bdChepChu(chu())) ? 'Đã chép câu chào. Dán vào khung chat Zalo của khách.' : 'Máy không cho chép tự động; giữ ngón tay trên câu để chép.';
  };
  q('[data-zlxong]').onclick = async function () {
    k.dong();
    /* Máy chủ khoá phiếu và chỉ đổi phiếu còn Chưa liên hệ: hộp mở lâu mà người khác đã bấm Khách đã xác
       nhận thì không bị lùi về Đã liên hệ. */
    busy(1);
    var r;
    try { r = await api('vagabond.tang_qua.da_nhan_zalo', { ma: ma }); }
    catch (e) { busy(0); return toast(errMsg(e), 4600); }
    busy(0);
    if (r && r.da_doi) toast('Đã ghi: đã nhắn khách');
    scrTqDs();
  };
  /* Tải ảnh thành tệp để đưa vào bảng chia sẻ. Ảnh nào lỗi thì bỏ ảnh đó, tin vẫn gửi được bằng chữ. */
  var tep = [];
  for (var i = 0; i < anh.length; i++) {
    try {
      var r = await fetch(anh[i].url, { credentials: 'same-origin' });
      if (!r.ok) continue;
      var b = await r.blob();
      tep.push(new File([b], 'vagabond-mon-' + (i + 1) + '.jpg', { type: b.type || 'image/jpeg' }));
    } catch (e2) { }
  }
  var chiaSe = !!(navigator.share && (tep.length ? navigator.canShare && navigator.canShare({ files: tep }) : true));
  gui.disabled = false;
  if (!chiaSe && khongSo) { gui.style.display = 'none'; tt.textContent = 'Chép câu, rồi tìm khách trong Zalo của tiệm.'; return; }
  gui.onclick = async function () {
    var daChep = await bdChepChu(chu());
    if (chiaSe) {
      try {
        await navigator.share(tep.length ? { files: tep, text: chu() } : { text: chu() });
        tt.textContent = 'Gửi xong trong Zalo thì bấm Đã nhắn xong.' + (daChep ? ' Câu đã được chép sẵn nếu Zalo không tự điền.' : '');
        return;
      } catch (e3) { if (e3 && e3.name === 'AbortError') return; }
    }
    tep.forEach(function (f) {
      var a = document.createElement('a'); a.href = URL.createObjectURL(f); a.download = f.name;
      document.body.appendChild(a); a.click(); setTimeout(function () { URL.revokeObjectURL(a.href); a.remove(); }, 1500);
    });
    if (d.link) { try { window.open(d.link, '_blank', 'noopener'); } catch (e4) { } }
    tt.textContent = (daChep ? 'Đã chép câu' : 'Chưa chép được câu') + (tep.length ? ', đã lưu ' + tep.length + ' ảnh' : '') +
      (d.link ? '. Zalo đã mở đúng khách: dán câu, gửi ảnh.' : '. Mở Zalo của tiệm, tìm khách, dán câu.') + ' Xong thì bấm Đã nhắn xong.';
  };
}

async function tqBamTrangThai(nut) {
  /* Bam thang tren dong, khong mo form. Day la cho tiet kiem thoi gian
     lon nhat cua ca man: sau muoi cuoc goi la sau muoi lan bam. */
  busy(1);
  try {
    await api('vagabond.tang_qua.doi_trang_thai',
      { ma: nut.dataset.ma, truc: nut.dataset.truc, gia_tri: nut.dataset.moi });
  } catch (e) { busy(0); return toast(errMsg(e), 4600); }
  busy(0);
  scrTqDs();
}

/* ---------- Man 3: form mot phieu ---------- */

async function tqNapDanhMuc() {
  if (tq.dm) return tq.dm;
  tq.dm = await api('vagabond.tang_qua.danh_muc');
  return tq.dm;
}

async function scrTqSua() {
  if (qvChan('TQV')) return;
  tqCss();
  frame('Phiếu tặng quà', '<div class="emp"><div class="e1">⏳</div></div>');
  var dm;
  try { dm = await tqNapDanhMuc(); }
  catch (e) { return frame('Phiếu tặng quà',
    '<div class="emp"><div class="e1">⚠️</div><div class="e2">' + h(errMsg(e)) + '</div></div>'); }

  var p = tq.form || {};
  if (p.ma && !p.da_nap) {
    try { p = await api('vagabond.tang_qua.chi_tiet', { ma: p.ma }); p.da_nap = 1; tq.form = p; }
    catch (e) { return frame('Phiếu tặng quà',
      '<div class="emp"><div class="e1">⚠️</div><div class="e2">' + h(errMsg(e)) + '</div></div>'); }
  }
  if (p.chi_doc) return frame('Phiếu tặng quà', '<div class="card" style="padding:12px 14px"><b>' + h(p.ten_khach) + '</b><p>' + h(p.sdt_khach) + '</p>' + (p.mon || []).map(function (m) { return '<div>' + h(m.ten_mon || m.mon) + ' × ' + h(m.so_luong) + '</div>'; }).join('') + '</div>');
  if (!p.mon) p.mon = [];
  if (!p.bo_phan_lam) p.bo_phan_lam = 'Sales';
  if (!p.tt_tang) p.tt_tang = 'Chua tang';
  if (!p.tt_lien_he) p.tt_lien_he = 'Chua lien he';
  tq.form = p;
  tq.dmHien = dm;
  tq.cheDo = '';
  tqVe(dm, p);
}

/* v714: MOT ham ve lai cho moi o chon dung chung. Dang o man Len don tang thi ve man do, khong thi ve form
   day du. */
function tqVe(dm, p) {
  return (tq.cheDo === 'len_don' ? tqVeLenDon : tqVeForm)(dm, p);
}

function tqTenPhuong(dm, ma) {
  var x = (dm.phuong || []).filter(function (r) { return r.ma === ma; })[0];
  return x ? x.ten : '';
}

function tqO(nhan, id, gt, chu) {
  return '<div class="vxl">' + h(nhan) + '</div>' +
    '<input class="vxi" id="' + id + '" value="' + h(gt || '') + '"' +
    (chu ? ' placeholder="' + h(chu) + '"' : '') + '>';
}

function tqChon(nhan, id, gt, chu) {
  /* O CHON, khong o go (QT-31). Bam mo bang chon, khong go tu do. */
  /* v693 (test live #614 UI102): ô chọn tự vẽ vào được bằng Tab, Enter hoặc Space mở (bộ phím
     chung bấm hộ data-phim), trình đọc màn hình đọc "nhãn: giá trị". */
  return '<div class="vxl">' + h(nhan) + '</div>' +
    '<div class="vxi" id="' + id + '" data-chon="' + id + '" role="button" tabindex="0" data-phim="1" aria-haspopup="dialog" ' +
    'aria-label="' + h(nhan + ': ' + (gt || 'chưa chọn')) + '" ' +
    'style="display:flex;align-items:center;gap:8px;cursor:pointer">' +
    '<span style="flex:1;min-width:0;overflow:hidden;text-overflow:ellipsis;white-space:nowrap' +
    (gt ? '' : ';color:#98a2b3') + '">' + h(gt || chu || 'Chạm để chọn') + '</span>' +
    '<span style="color:#c3c8d4">&#8250;</span></div>';
}

function tqVeForm(dm, p) {
  var moi = !p.name;

  var khoiSdt =
    '<div class="vxl">SĐT khách VIP</div>' +
    '<input class="vxi" id="tqSdtKhach" value="' + h(p.sdt_khach_tho || '') + '" ' +
    'placeholder="Số riêng của chính khách">' +
    '<div id="tqBocKhach"></div>' +
    '<div class="vxl">SĐT người nhận thực tế</div>' +
    '<input class="vxi" id="tqSdtNhan" value="' + h(p.sdt_nhan_tho || '') + '" ' +
    'placeholder="Trợ lý, quản gia, bảo vệ... shipper gọi số này">' +
    '<div id="tqBocNhan"></div>';

  var mon = (p.mon || []).map(function (m, i) {
    return '<div class="tqmon">' + anhMon(m.anh) + '<span class="m1">' + h(m.ten_mon || m.mon || '') + '</span>' +
      '<input class="vxq" data-sl="' + i + '" type="text" data-oso="1" min="1" value="' + (m.so_luong || 1) + '">' +
      '<button class="vxx" data-xoamon="' + i + '">&times;</button></div>';
  }).join('');

  var lc = p.loi_chuc_in || p.loi_chuc || '';

  var than = '<div class="vxf">' +
    '<div class="vxl" style="margin-top:2px">1. KHÁCH</div>' +
    tqChon('Khách trong hệ (bỏ qua được)', 'tqKhach', p.khach, 'Chưa liên kết khách nào') +
    tqO('Tên khách', 'tqTen', p.ten_khach, 'Tên in lên thiệp') +
    tqChon('Phân loại', 'tqNhom', p.phan_loai) +
    /* v691 (rà độc lập UI88): nhãn tiếng Việt theo nghĩa, ô vẫn ghi trường title_rieng. */
    tqO('Chức danh riêng', 'tqTitle', p.title_rieng, 'Đạo diễn, Nhà Thiết Kế, Doanh nhân...') +
    tqO('Đơn vị', 'tqDonVi', p.don_vi, 'ELLE Tạp Chí, Manki Coffee...') +

    /* v709 (anh Viet 02/12/2026): doi "AI LO" thanh "NGUOI PHU TRACH"; hai o
       nguoi hien ho ten, khong hien email. */
    '<div class="vxl" style="margin-top:18px">2. NGƯỜI PHỤ TRÁCH</div>' +
    tqChon('Khách của ai', 'tqKhachCua', p.ten_khach_cua || p.khach_cua, 'Người giữ quan hệ') +
    tqChon('Bộ phận làm', 'tqBoPhan', p.bo_phan_lam) +
    tqChon('Người làm', 'tqNguoiLam', p.ten_nguoi_lam || p.nguoi_lam, 'Để trống thì giao cả nhóm') +

    '<div class="vxl" style="margin-top:18px">3. LIÊN HỆ VÀ GIAO</div>' + khoiSdt +
    '<div class="vxl">Cách nhận</div>' +
    '<div class="tqkg">' +
    '<span class="vt' + (p.nhan_tai_quay ? '' : ' on') + '" data-tq="0" role="button" tabindex="0" data-phim="1">Giao tận nơi</span>' +
    '<span class="vt' + (p.nhan_tai_quay ? ' on' : '') + '" data-tq="1" role="button" tabindex="0" data-phim="1">Nhận tại quầy</span></div>' +
    (p.nhan_tai_quay ? '' : tqO('Địa chỉ', 'tqDiaChi', p.dia_chi) +
      tqChon('Phường giao', 'tqPhuong', tqTenPhuong(dm, p.phuong), 'Chọn phường mới như trang đặt bánh')) +
    tqChon('Ngày giao', 'tqNgayGiao', p.ngay_giao ? dmy(p.ngay_giao) : '', 'Chốt với khách rồi chọn ngày') +
    '<div class="vxl">Khung giờ</div>' +
    '<div class="tqkg">' + ((dm.khung_gio || []).map(function (k) {
      return '<span class="vt' + (p.khung_gio === k ? ' on' : '') + '" data-kg="' + h(k) + '" role="button" tabindex="0" data-phim="1">' + h(k) + '</span>';
    }).join('')) + '</div>' +
    (p.gio_giao ? '<div class="vxl" style="margin-top:6px">Ghi chú giờ giao của mùa trước: ' + h(p.gio_giao) + '</div>' : '') +
    tqO('Ghi chú vận chuyển', 'tqGcVc', p.ghi_chu_van_chuyen,
      'Đã chuyển D1 cho khách ghé lấy, nhờ anh Jin cầm theo...') +

    '<div class="vxl" style="margin-top:18px">4. QUÀ</div>' +
    '<div id="tqDsMon">' + (mon || '<div class="vxl" style="margin:0 0 6px">Chưa chọn món nào</div>') + '</div>' +
    '<button class="vxb o" id="tqThemMon" style="margin-top:0">+ Thêm món</button>' +

    '<div class="vxl" style="margin-top:18px">5. LỜI CHÚC</div>' +
    tqChon('Mẫu lời chúc', 'tqMau', p.mau_loi_chuc, 'Lấy mẫu mặc định của đợt') +
    /* v691 (Codex #614): lời chúc in ra thiệp, xem trước phải giữ nguyên emoji ở giao diện mới. */
    '<div class="tqlc" id="tqXemLc" data-giu-emoji>' + (lc ? h(lc) : 'Chọn mẫu rồi lời chúc sẽ hiện ở đây') + '</div>' +
    '<div class="vxl" style="margin-top:12px">' +
    '<label><input type="checkbox" id="tqSuaTay"' + (p.sua_tay ? ' checked' : '') + '> ' +
    'Sửa tay lời chúc này</label></div>' +
    '<textarea class="vxi" id="tqLcTay" rows="5"' + (p.sua_tay ? '' : ' style="display:none"') + '>' +
    h(p.loi_chuc_sua_tay || '') + '</textarea>' +

    '<div class="vxl" style="margin-top:18px">6. TRẠNG THÁI</div>' +
    /* v709: o trang thai hien chu co dau lay tu MOT bang chu o may chu. */
    tqChon('Trạng thái liên hệ', 'tqTtLh', (dm.ten_tt_lien_he || {})[p.tt_lien_he] || p.tt_lien_he) +
    tqChon('Trạng thái tặng', 'tqTtTang', (dm.ten_tt_tang || {})[p.tt_tang] || p.tt_tang) +
    tqO('Ghi chú', 'tqGhiChu', p.ghi_chu) +

    tqKhoiDon(p, moi) +

    /* Khoi hoa don CHI hien khi phieu da luu va da gan khach trong he.
       Chua luu thi chua co ma phieu de may soi, con chua gan khach thi
       khong biet xuat hoa don cho ai - hai truong hop deu khong nen bay ra
       mot cai nut bam vao la bao loi. */
    (moi || !p.khach ? '' :
      '<div class="vxl" style="margin-top:18px">8. HOÁ ĐƠN HÀNG BIẾU TẶNG</div>' +
      (p.don_pancake || p.don_trang_thai
        ? '<div class="tqwarn">Phiếu đã lên đơn tặng nên hoá đơn của món quà về theo đơn đó. Không lập thêm hoá đơn tay.</div>'
        : p.hoa_don
        ? '<div class="tqok">Đã xuất hoá đơn ' + h(p.hoa_don) + '.</div>'
        : '<div class="tqwarn">Hoá đơn quà ghi ĐỦ giá bán và thuế theo luật hàng ' +
          'biếu tặng. Khách trả 0 đồng, phần công nợ được gạt sang chi phí biếu tặng. ' +
          'Tờ lập ra ở dạng nháp.</div>' +
          '<button class="vxb o" id="tqHoaDon" style="margin-top:8px">🧾 Xuất hoá đơn quà tặng</button>')) +
    '</div>';

  var nut = '<button class="btn" id="tqLuu">Lưu</button>' +
    (moi ? '<button class="btn gh" id="tqLuuTiep" style="margin-top:9px">Lưu và thêm khách tiếp theo</button>' : '');

  var b = frame(moi ? 'Thêm khách nhận quà' : 'Phiếu tặng quà', than, { footer: nut });
  tqGanSuKien(b, dm, p);
  var bld = document.getElementById('tqLenDon');
  if (bld) bld.onclick = function () { tqLenDon(dm, p); };
  var bhd = document.getElementById('tqHoaDon');
  if (bhd) bhd.onclick = async function () {
    var ma = await tqXuatHoaDon(p.name, p.ten_khach);
    if (ma) { p.hoa_don = ma; tqVe(dm, p); }
  };
  tqBocLai();
}

/* Khoi 7: don tang tren Pancake (v709, #644). Ba trang thai:
   da len don; con thieu (liet ke het de sua mot luot); du dieu kien (nut). */
function tqKhoiDon(p, moi) {
  var dau = '<div class="vxl" style="margin-top:18px">7. ĐƠN TẶNG</div>';
  if (tq.monMoi && !p.don_pancake) {
    return '<div class="vxl" style="margin-top:18px">7. ĐƠN</div>' +
      '<div class="tqwarn" data-tqban>Đợt Món mới: khách mua, không phải quà tặng. Lên đơn bán ở Madeleine, thẻ Tạo đơn.</div>';
  }
  if (moi) return dau + '<div class="tqwarn">Lưu phiếu trước, rồi mở lại để lên đơn tặng.</div>';
  if (p.don_pancake) {
    return dau + '<div class="tqok">Đã lên đơn ' + h(p.don_pancake) + ' trên Pancake' +
      (p.don_luc ? ' lúc ' + h(String(p.don_luc).slice(11, 16)) + ' ngày ' + h(dmy(p.don_luc).slice(0, 5)) : '') +
      (p.ten_don_boi ? ', người lên đơn: ' + h(p.ten_don_boi) : '') +
      '. Bảng kiểm bánh đếm đơn này như đơn bán. Đơn về app thì hệ thống tự gắn Hàng tặng và gửi giám đốc duyệt.</div>';
  }
  if (p.don_trang_thai === 'Dang gui') {
    return dau + '<div class="tqwarn">Lần gửi trước chưa rõ kết quả. Bấm nút dưới: hệ thống tìm đơn trên Pancake trước, không tạo đơn thứ hai.</div>' +
      '<button class="vxb" id="tqLenDon" style="margin-top:8px">Kiểm lại và lên đơn tặng</button>';
  }
  var thieu = p.thieu_len_don || [];
  if (thieu.length) {
    return dau + '<div class="tqwarn">Chưa lên đơn được, còn ' + thieu.length + ' việc:' +
      '<ul class="tqth">' + thieu.slice(0, 4).map(function (x) { return '<li>' + h(x) + '</li>'; }).join('') +
      (thieu.length > 4 ? '<li>và ' + (thieu.length - 4) + ' việc nữa</li>' : '') + '</ul>' +
      'Sửa xong bấm Lưu, mở lại phiếu là nút Lên đơn tặng hiện ra.</div>';
  }
  return dau + '<div class="tqok">Đủ điều kiện. Lên đơn thì bánh được giữ ở bảng kiểm bánh theo ngày giao, chung với hàng bán.</div>' +
    '<button class="vxb" id="tqLenDon" style="margin-top:8px">Lên đơn tặng</button>';
}

async function tqLenDon(dm, p) {
  /* v710 (Codex #645 P1): lần gửi trước chưa rõ kết quả thì KHÔNG lưu phiếu trước khi kiểm. Pancake có thể đã
     nhận đơn với dữ liệu của lần gửi đó; máy chủ tìm lại đơn, tìm không thấy thì gửi lại đúng bản đã lưu. */
  if (p.don_trang_thai === 'Dang gui') {
    var okKiem = await hoiCo('Kiểm lại đơn tặng',
      'Hệ thống tìm đơn của phiếu này trên Pancake trước. Tìm không thấy mới gửi lại, theo đúng thông tin đã lưu lần trước.\n\n' +
      'Thay đổi chưa lưu trên màn này không được lưu trong lượt này.', 'Kiểm lại và lên đơn tặng');
    if (!okKiem) return;
    return tqGuiLenDon(p);
  }
  var ok = await hoiCo('Lên đơn tặng',
    'Tạo đơn trên Pancake cho ' + (p.ten_khach || '') + '?\n\n' +
    'Giao ' + (p.ngay_giao ? dmy(p.ngay_giao) : '') + ', ' + (p.khung_gio || '') +
    (p.nhan_tai_quay ? ', nhận tại quầy' : '') + '.\n\n' +
    'Phiếu được lưu lại trước khi lên đơn. Một phiếu chỉ lên một đơn.', 'Lên đơn tặng');
  if (!ok) return;
  /* Luu truoc: nguoi truc co the vua sua dia chi ma chua bam Luu. May chu
     soi lai dieu kien tren ban da luu. */
  if (!(await tqLuu(p, 0, 1))) return;
  return tqGuiLenDon(p);
}

async function tqGuiLenDon(p) {
  var tuManDon = tq.cheDo === 'len_don';
  busy(1);
  var kq;
  try { kq = await api('vagabond.tang_qua_don.len_don', { ma: p.name }); }
  catch (e) {
    busy(0); toast(errMsg(e), 8000);
    tq.form = { ma: p.name };
    return tuManDon ? scrTqLenDon() : scrTqSua();
  }
  busy(0);
  toast(kq.loi_nhan || 'Đã lên đơn tặng', 8000);
  /* v714: lên đơn từ màn Lên đơn tặng thì quay về danh sách, thấy ngay chip Đã lên đơn. */
  if (tuManDon) { tq.cheDo = ''; return reset(scrTqDs); }
  tq.form = { ma: p.name };
  scrTqSua();
}

/* ---------- Man Len don tang (v714, anh Viet 04/12/2026) ----------
   "nhung thong tin dien o trong cho viec len don tang em lam lai het nhin cho no giong thong tin ben website
   luc checkout". Thu tu muc theo trang dat banh: qua, loi chuc, cach nhan va gio, dia chi, nguoi nhan, ghi
   chu. Cung cac o va cung duong luu voi form day du (tqLuu), chi khac cach xep va nut cuoi. */

async function scrTqLenDon() {
  tqCss();
  frame('Lên đơn tặng', '<div class="emp"><div class="e1">⏳</div></div>');
  var dm;
  try { dm = await tqNapDanhMuc(); }
  catch (e) { return frame('Lên đơn tặng',
    '<div class="emp"><div class="e1">⚠️</div><div class="e2">' + h(errMsg(e)) + '</div></div>'); }
  var p = tq.form || {};
  if (p.ma && !p.da_nap) {
    try { p = await api('vagabond.tang_qua.chi_tiet', { ma: p.ma }); p.da_nap = 1; }
    catch (e) { return frame('Lên đơn tặng',
      '<div class="emp"><div class="e1">⚠️</div><div class="e2">' + h(errMsg(e)) + '</div></div>'); }
  }
  if (!p.mon) p.mon = [];
  if (!p.bo_phan_lam) p.bo_phan_lam = 'Sales';
  if (!p.tt_tang) p.tt_tang = 'Chua tang';
  if (!p.tt_lien_he) p.tt_lien_he = 'Chua lien he';
  tq.form = p;
  tq.dmHien = dm;
  tq.cheDo = 'len_don';
  tqVeLenDon(dm, p);
}

function tqMuc(so, ten) {
  return '<div class="vxl muc">' + so + '. ' + ten + '</div>';
}

function tqVeLenDon(dm, p) {
  var mon = (p.mon || []).map(function (m, i) {
    return '<div class="tqmon">' + anhMon(m.anh) + '<span class="m1">' + h(m.ten_mon || m.mon || '') + '</span>' +
      '<input class="vxq" data-sl="' + i + '" type="text" data-oso="1" min="1" value="' + (m.so_luong || 1) + '">' +
      '<button class="vxx" data-xoamon="' + i + '" aria-label="Bỏ món">&times;</button></div>';
  }).join('');
  var lc = p.loi_chuc_in || p.loi_chuc || '';
  var daDon = !!p.don_pancake;

  var than = '<div class="vxf tqdon">' +
    (p.sao_tu ? '<div class="tqok" style="margin-top:0">Chép từ phiếu ' + h(p.sao_tu) +
      ': quà, ngày giờ và lời chúc giữ nguyên. Chọn người nhận, địa chỉ rồi lên đơn.</div>' : '') +
    (daDon ? '<div class="tqok" style="margin-top:0">Phiếu đã lên đơn ' + h(p.don_pancake) +
      ' trên Pancake. Cần đổi thì sửa thẳng trên đơn ở Pancake.</div>' : '') +

    tqMuc(1, 'QUÀ TẶNG') +
    '<div id="tqDsMon">' + (mon || '<div class="vxl" style="margin:0 0 6px">Chưa chọn món nào</div>') + '</div>' +
    '<button class="vxb o" id="tqThemMon" style="margin-top:0">+ Thêm món</button>' +

    tqMuc(2, 'LỜI CHÚC TRÊN THIỆP') +
    tqChon('Mẫu lời chúc', 'tqMau', p.mau_loi_chuc, 'Lấy mẫu mặc định của đợt') +
    '<div class="tqlc" id="tqXemLc" data-giu-emoji>' + (lc ? h(lc) : 'Chọn mẫu rồi lời chúc sẽ hiện ở đây') + '</div>' +
    '<div class="vxl" style="margin-top:12px">' +
    '<label><input type="checkbox" id="tqSuaTay"' + (p.sua_tay ? ' checked' : '') + '> ' +
    'Sửa tay lời chúc này</label></div>' +
    '<textarea class="vxi" id="tqLcTay" rows="5"' + (p.sua_tay ? '' : ' style="display:none"') + '>' +
    h(p.loi_chuc_sua_tay || '') + '</textarea>' +

    tqMuc(3, 'CÁCH NHẬN VÀ THỜI GIAN') +
    '<div class="tqkg">' +
    '<span class="vt' + (p.nhan_tai_quay ? '' : ' on') + '" data-tq="0" role="button" tabindex="0" data-phim="1">🚚 Giao tận nơi</span>' +
    '<span class="vt' + (p.nhan_tai_quay ? ' on' : '') + '" data-tq="1" role="button" tabindex="0" data-phim="1">🏪 Nhận tại quầy</span></div>' +
    tqChon('Ngày giao', 'tqNgayGiao', p.ngay_giao ? dmy(p.ngay_giao) : '', 'Chọn ngày giao quà') +
    '<div class="vxl">Khung giờ</div>' +
    '<div class="tqkg">' + ((dm.khung_gio || []).map(function (k) {
      return '<span class="vt' + (p.khung_gio === k ? ' on' : '') + '" data-kg="' + h(k) + '" role="button" tabindex="0" data-phim="1">' + h(k) + '</span>';
    }).join('')) + '</div>' +

    (p.nhan_tai_quay ? '' :
      tqMuc(4, 'ĐỊA CHỈ GIAO') +
      tqChon('Phường giao', 'tqPhuong', tqTenPhuong(dm, p.phuong), 'Chọn phường mới như trang đặt bánh') +
      tqO('Số nhà, tên đường', 'tqDiaChi', p.dia_chi, 'Ví dụ: 12 Lê Lợi, toà nhà, tầng')) +

    tqMuc(p.nhan_tai_quay ? 4 : 5, 'NGƯỜI NHẬN') +
    tqChon('Khách trong hệ (bỏ qua được)', 'tqKhach', p.khach, 'Chưa liên kết khách nào') +
    tqO('Tên khách', 'tqTen', p.ten_khach, 'Tên in lên thiệp') +
    tqChon('Phân loại', 'tqNhom', p.phan_loai, 'Chọn nhóm khách để ráp lời chúc') +
    '<div class="vxl">SĐT khách VIP</div>' +
    '<input class="vxi" id="tqSdtKhach" value="' + h(p.sdt_khach_tho || '') + '" placeholder="Số riêng của chính khách">' +
    '<div id="tqBocKhach"></div>' +
    '<div class="vxl">SĐT người nhận thực tế</div>' +
    '<input class="vxi" id="tqSdtNhan" value="' + h(p.sdt_nhan_tho || '') + '" ' +
    'placeholder="Trợ lý, quản gia, bảo vệ... shipper gọi số này">' +
    '<div id="tqBocNhan"></div>' +

    tqMuc(p.nhan_tai_quay ? 5 : 6, 'GHI CHÚ GIAO HÀNG') +
    tqO('Ghi chú cho shipper', 'tqGcVc', p.ghi_chu_van_chuyen, 'Gọi trước 15 phút, gửi lễ tân...') +
    '</div>';

  var nut = daDon ? '<button class="btn gh" id="tqVeDs">Về danh sách</button>'
    : '<button class="btn" id="tqLenDonNgay">🚚 Lên đơn Pancake</button>' +
      '<button class="btn gh" id="tqLuuNhap" style="margin-top:9px">Lưu, lên đơn sau</button>';

  var b = frame('Lên đơn tặng', than, { footer: nut });
  tqGanSuKien(b, dm, p);
  /* Nut cuoi man nam o thanh day (.vf), ngoai than man b: gan thang theo id, nhu nut Len don tang cua form. */
  function gan(id, fn) { var o = document.getElementById(id); if (o) o.onclick = fn; }
  gan('tqLenDonNgay', function () { tqLenDonMan(p); });
  gan('tqLuuNhap', function () { tqLuuNhapMan(p); });
  gan('tqVeDs', function () { tq.cheDo = ''; reset(scrTqDs); });
  tqBocLai();
  if (p.mau_loi_chuc && !lc) tqXemLoiChuc();
}

/* Soat nhanh o may truoc khi goi may chu, noi het cho thieu trong mot cau. May chu soat lai sau khoa. */
function tqThieuLenDon(p) {
  var t = [];
  if (!(p.mon || []).length) t.push('món quà');
  if (!p.ngay_giao) t.push('ngày giao');
  if (!p.khung_gio) t.push('khung giờ');
  if (!p.nhan_tai_quay && (p.dia_chi || '').trim().length < 8) t.push('địa chỉ giao');
  if (!(p.ten_khach || '').trim()) t.push('tên khách');
  if (!(p.sdt_nhan_tho || p.sdt_khach_tho || '').trim()) t.push('số điện thoại');
  return t;
}

async function tqLenDonMan(p) {
  var t = tqThieuLenDon(p);
  if (t.length) return toast('Chưa lên đơn được, còn thiếu: ' + t.join(', ') + '.', 5600);
  var ok = await hoiCo('Lên đơn Pancake',
    'Tạo đơn tặng trên Pancake cho ' + (p.ten_khach || '') + '?\n\n' +
    'Giao ' + dmy(p.ngay_giao) + ', ' + (p.khung_gio || '') + (p.nhan_tai_quay ? ', nhận tại quầy' : '') + '.\n\n' +
    'Phiếu được lưu trước rồi mới lên đơn. Một phiếu chỉ lên một đơn.', 'Lên đơn Pancake');
  if (!ok) return;
  if (!(await tqLuu(p, 0, 1))) return;
  return tqGuiLenDon(p);
}

async function tqLuuNhapMan(p) {
  if (!(await tqLuu(p, 0, 1))) return;
  toast('Đã lưu phiếu. Lên đơn sau bằng nút Lên đơn Pancake trên danh sách.', 4200);
  tq.cheDo = '';
  reset(scrTqDs);
}

/* v714: "thuong se tang giong nhau, ngay va noi dung thiep cung giong nen sao chep de len don cho nhanh".
   Chep qua, ngay gio, cach nhan, loi chuc, nguoi phu trach. KHONG chep nguoi nhan, so dien thoai, dia chi,
   don va trang thai: moi phieu la mot nguoi khac. */
async function tqSaoChep(ma) {
  busy(1);
  var g;
  try { g = await api('vagabond.tang_qua.chi_tiet', { ma: ma }); }
  catch (e) { busy(0); return toast(errMsg(e), 5200); }
  busy(0);
  tq.form = {
    dot: g.dot || tq.dot, phan_loai: g.phan_loai || '', bo_phan_lam: g.bo_phan_lam || 'Sales',
    khach_cua: g.khach_cua || '', ten_khach_cua: g.ten_khach_cua || '',
    nguoi_lam: g.nguoi_lam || '', ten_nguoi_lam: g.ten_nguoi_lam || '',
    mon: (g.mon || []).map(function (m) {
      return { mon: m.mon, ten_mon: m.ten_mon, anh: m.anh, so_luong: m.so_luong || 1, ghi_chu_mon: m.ghi_chu_mon || '' };
    }),
    ngay_giao: g.ngay_giao || '', khung_gio: g.khung_gio || '', nhan_tai_quay: +g.nhan_tai_quay ? 1 : 0,
    mau_loi_chuc: g.mau_loi_chuc || '', sua_tay: +g.sua_tay ? 1 : 0, loi_chuc_sua_tay: g.loi_chuc_sua_tay || '',
    ghi_chu_van_chuyen: g.ghi_chu_van_chuyen || '',
    tt_tang: 'Chua tang', tt_lien_he: 'Chua lien he', sao_tu: g.name, da_nap: 1
  };
  go(scrTqLenDon);
}

async function tqHuyTang(ma, ten, don) {
  var ly = await hoiChu('Huỷ tặng',
    'Huỷ phiếu tặng quà cho <b>' + h(ten || ma) + '</b>.' +
    (don ? ' Đơn <b>' + h(don) + '</b> trên Pancake cũng được huỷ theo.' : '') +
    ' Ghi lý do huỷ:', '', { nut: 'Huỷ tặng', goi_y: 'Khách đi nước ngoài, khách từ chối quà...' });
  if (ly == null) return;
  busy(1);
  var kq;
  try { kq = await api('vagabond.tang_qua_don.huy_tang', { ma: ma, ly_do: ly }); }
  catch (e) { busy(0); return toast(errMsg(e), 8000); }
  busy(0);
  toast(kq.loi_nhan || 'Đã huỷ tặng', 6000);
  scrTqDs();
}

/* Khung xanh duoi o so dien thoai. Go toi dau boc toi do.

   Day la diem mau chot cua ca man: nguoi nhap THAY NGAY may doc ra so gi
   va ai nghe may, chu khong phai luu xong roi moi biet may hieu sai. */
function tqKhungBoc(r, la_khach) {
  if (!r || (!r.sdt && !r.canh_bao)) return '';
  var d = [];
  if (r.sdt) {
    d.push('Đã đọc ra <b>' + h(r.sdt) + '</b>' +
      (r.loai === 'co_dinh' ? ', số bàn' : ', di động') + '.');
  }
  if (r.nguoi_nghe) d.push('Người nghe máy: <b>' + h(r.nguoi_nghe) + '</b>.');
  if (la_khach && r.sdt && !r.chinh_chu) {
    d.push('Đây <b>không phải</b> số chính chủ, tin nhắn tự động đã khoá.');
  }
  if (r.canh_bao) d.push(h(r.canh_bao));
  var xau = r.canh_bao || (la_khach && r.sdt && !r.chinh_chu);
  return '<div class="' + (xau ? 'tqwarn' : 'tqok') + '">' + d.join('<br>') + '</div>';
}

var tqHenBoc = null;
function tqBocLai() {
  clearTimeout(tqHenBoc);
  tqHenBoc = setTimeout(async function () {
    var a = document.getElementById('tqSdtKhach');
    var b = document.getElementById('tqSdtNhan');
    var oa = document.getElementById('tqBocKhach');
    var ob = document.getElementById('tqBocNhan');
    if (!a || !oa) return;
    try {
      var ra = await api('vagabond.tang_qua.thu_boc_sdt', { tho: a.value });
      oa.innerHTML = tqKhungBoc(ra, 1);
    } catch (e) { oa.innerHTML = ''; }
    if (!b || !ob) return;
    try {
      var rb = await api('vagabond.tang_qua.thu_boc_sdt', { tho: b.value });
      ob.innerHTML = tqKhungBoc(rb, 0);
    } catch (e) { ob.innerHTML = ''; }
  }, 350);
}

var tqHenLc = null;
function tqXemLoiChuc() {
  clearTimeout(tqHenLc);
  tqHenLc = setTimeout(async function () {
    var o = document.getElementById('tqXemLc');
    if (!o) return;
    var p = tq.form || {};
    if (!p.mau_loi_chuc) {
      o.textContent = 'Chọn mẫu rồi lời chúc sẽ hiện ở đây';
      return;
    }
    try {
      var r = await api('vagabond.tang_qua.xem_truoc_loi_chuc', {
        mau: p.mau_loi_chuc, phan_loai: p.phan_loai, title_rieng: p.title_rieng,
        ten_khach: p.ten_khach, don_vi: p.don_vi
      });
      o.textContent = r.loi_chuc || '(mẫu này chưa ráp ra câu nào)';
    } catch (e) { o.textContent = errMsg(e); }
  }, 300);
}

function tqGanSuKien(b, dm, p) {
  function goO(id, truong) {
    var o = document.getElementById(id);
    if (o) o.oninput = function () {
      p[truong] = o.value;
      if (truong === 'ten_khach' || truong === 'don_vi' || truong === 'title_rieng') tqXemLoiChuc();
    };
  }
  goO('tqTen', 'ten_khach'); goO('tqTitle', 'title_rieng');
  goO('tqDonVi', 'don_vi'); goO('tqDiaChi', 'dia_chi');
  goO('tqGcVc', 'ghi_chu_van_chuyen');
  goO('tqGhiChu', 'ghi_chu'); goO('tqLcTay', 'loi_chuc_sua_tay');

  ['tqSdtKhach', 'tqSdtNhan'].forEach(function (id) {
    var o = document.getElementById(id);
    if (!o) return;
    o.oninput = function () {
      p[id === 'tqSdtKhach' ? 'sdt_khach_tho' : 'sdt_nhan_tho'] = o.value;
      tqBocLai();
    };
  });

  var st = document.getElementById('tqSuaTay');
  if (st) st.onchange = function () {
    p.sua_tay = st.checked ? 1 : 0;
    var t = document.getElementById('tqLcTay');
    if (t) t.style.display = st.checked ? '' : 'none';
  };

  b.onclick = function (e) {
    var c = e.target.closest('[data-chon]');
    if (c) return tqMoChon(c.dataset.chon, dm, p);
    var kg = e.target.closest('[data-kg]');
    if (kg) { p.khung_gio = p.khung_gio === kg.dataset.kg ? '' : kg.dataset.kg; return tqVe(dm, p); }
    var tqc = e.target.closest('[data-tq]');
    if (tqc) { p.nhan_tai_quay = tqc.dataset.tq === '1' ? 1 : 0; return tqVe(dm, p); }
    var x = e.target.closest('[data-xoamon]');
    if (x) { p.mon.splice(parseInt(x.dataset.xoamon, 10), 1); return tqVe(dm, p); }
    if (e.target.closest('#tqThemMon')) return tqChonMonQua(dm, p);
  };
  /* v750 (Felix 08/12/2026 "em khong bam luu duoc"): nut Luu nam o thanh
     day (.vf) cua frame, NGOAI than man b, nen b.onclick khong bao gio thay
     cu bam. Gan thang vao nut. */
  var nLuu = document.getElementById('tqLuu');
  if (nLuu) nLuu.onclick = function () { tqLuu(p, 0); };
  var nLuuTiep = document.getElementById('tqLuuTiep');
  if (nLuuTiep) nLuuTiep.onclick = function () { tqLuu(p, 1); };
  b.addEventListener('input', function (e) {
    var s = e.target.closest('[data-sl]');
    if (s) p.mon[parseInt(s.dataset.sl, 10)].so_luong = parseInt(s.value, 10) || 1;
  });
}

/* Moi o chon deu tro thang vao danh muc that (QT-31). Khong o go tu do. */
async function tqMoChon(id, dm, p) {
  if (id === 'tqNhom') {
    return sheet('Phân loại khách', (dm.nhom || []).map(function (x) {
      return { value: x.name, label: x.name, phu: 'xưng hô: ' + (x.xung_ho || ''), icon: '⭐' };
    }), p.phan_loai, function (x) { p.phan_loai = x.value; tqVe(dm, p); tqXemLoiChuc(); }, true);
  }
  if (id === 'tqMau') {
    /* v709: dong dau la Them mau loi chuc, de khong phai nho nguoi mo Desk;
       dong phu ghi dip co dau. */
    return sheet('Mẫu lời chúc', [{ value: '__moi', label: 'Thêm mẫu lời chúc', phu: 'Soạn một mẫu mới cho dịp này', icon: '➕' }].concat(
      (dm.mau || []).map(function (x) {
        return { value: x.name, label: x.ten_mau || x.name, phu: (dm.ten_dip || {})[x.dip] || x.dip || '', icon: '💌' };
      })), p.mau_loi_chuc, function (x) {
      if (x.value === '__moi') return tqThemMau(dm, p);
      p.mau_loi_chuc = x.value; tqVe(dm, p); tqXemLoiChuc();
    }, true);
  }
  if (id === 'tqNgayGiao') {
    var ngay = await hoiNgay(p.ngay_giao || today(), 'Ngày giao');
    if (ngay) { p.ngay_giao = ngay; tqVe(dm, p); }
    return;
  }
  if (id === 'tqBoPhan') {
    return sheet('Bộ phận làm', (dm.bo_phan || []).map(function (x) {
      return { value: x, label: x, icon: x === 'Marketing' ? '📣' : '🧾' };
    }), p.bo_phan_lam, function (x) { p.bo_phan_lam = x.value; tqVe(dm, p); });
  }
  if (id === 'tqTtTang') {
    var tt = dm.ten_tt_tang || {};
    return sheet('Trạng thái tặng', [
      { value: 'Chua tang', label: tt['Chua tang'] || 'Chưa tặng', icon: '⏳' },
      { value: 'Dang xu ly', label: tt['Dang xu ly'] || 'Đang xử lý', icon: '🚚',
        phu: 'Đã lên đơn, đang giao, hoặc đã chuyển chi nhánh chờ khách ghé lấy' },
      { value: 'Da tang', label: tt['Da tang'] || 'Đã tặng', icon: '✅' }
    ], p.tt_tang, function (x) { p.tt_tang = x.value; tqVe(dm, p); });
  }
  if (id === 'tqTtLh') {
    var tl = dm.ten_tt_lien_he || {};
    return sheet('Trạng thái liên hệ', [
      { value: 'Chua lien he', label: tl['Chua lien he'] || 'Chưa liên hệ', icon: '⏳' },
      { value: 'Da lien he', label: tl['Da lien he'] || 'Đã liên hệ', icon: '📞',
        phu: 'Đã gọi hoặc nhắn, khách chưa chốt ngày giờ' },
      { value: 'Khach xac nhan', label: tl['Khach xac nhan'] || 'Khách đã xác nhận', icon: '✅',
        phu: 'Khách đã chốt ngày giờ nhận quà, lên đơn được' }
    ], p.tt_lien_he, function (x) { p.tt_lien_he = x.value; tqVe(dm, p); });
  }
  if (id === 'tqPhuong') {
    return sheet('Phường giao', [{ value: '', label: 'Chưa chọn phường', phu: 'Địa chỉ đã ghi phường thì bỏ qua', icon: '➖' }].concat(
      (dm.phuong || []).map(function (x) {
        return { value: x.ma, label: x.ten, phu: x.quan_cu ? 'Trước đây ' + x.quan_cu : (x.khu || ''), icon: '📍' };
      })), p.phuong || '', function (x) { p.phuong = x.value; tqVe(dm, p); }, true);
  }
  if (id === 'tqKhach') return tqChonKhach(dm, p);
  if (id === 'tqKhachCua' || id === 'tqNguoiLam') return tqChonNguoi(id, dm, p);
}

async function tqChonKhach(dm, p) {
  busy(1);
  var ds;
  try {
    ds = await getList('Customer', {
      fields: ['name', 'customer_name', 'mobile_no', 'account_manager'],
      filters: { disabled: 0 }, limit_page_length: 300, order_by: 'modified desc'
    });
  } catch (e) { busy(0); return toast('Không tải được danh sách khách'); }
  busy(0);
  var muc = [{ value: '', label: 'Không liên kết khách nào', icon: '➖' }].concat(
    ds.map(function (x) {
      return { value: x.name, label: x.customer_name || x.name,
        phu: (x.mobile_no || '') + ' · ' + x.name, icon: '👤', tim: x.name };
    }));
  sheet('Khách trong hệ', muc, p.khach, function (x) {
    p.khach = x.value;
    /* Keo san nguoi giu quan he va so cua khach ve, khoi go lai. May chu
       van boc lai luc luu, o day chi de do tay cho nguoi nhap. */
    var k = ds.filter(function (c) { return c.name === x.value; })[0];
    if (k) {
      if (!p.ten_khach) p.ten_khach = k.customer_name || '';
      if (!p.khach_cua && k.account_manager) p.khach_cua = k.account_manager;
      if (!p.sdt_khach_tho && k.mobile_no) p.sdt_khach_tho = k.mobile_no;
    }
    tqVe(dm, p);
    tqBocLai();
    tqXemLoiChuc();
  }, true);
}

async function tqChonNguoi(id, dm, p) {
  busy(1);
  var ds;
  try {
    ds = await getList('User', {
      fields: ['name', 'full_name'], filters: { enabled: 1, user_type: 'System User' },
      limit_page_length: 300, order_by: 'full_name'
    });
  } catch (e) { busy(0); return toast('Không tải được danh sách người dùng'); }
  busy(0);
  var truong = id === 'tqKhachCua' ? 'khach_cua' : 'nguoi_lam';
  var muc = [{ value: '', label: 'Để trống', icon: '➖' }].concat(
    ds.map(function (x) {
      return { value: x.name, label: x.full_name || x.name, phu: x.name, icon: '🧑' };
    }));
  sheet(id === 'tqKhachCua' ? 'Khách của ai' : 'Người làm', muc, p[truong],
    function (x) { p[truong] = x.value; p['ten_' + truong] = x.value ? x.label : ''; tqVe(dm, p); }, true);
}

/* Them mot mau loi chuc ngay tu o chon mau (v709, anh Viet 02/12/2026). Ba
   buoc hoi ngan: ten, dip, noi dung. May chu chan bien la nhu khi soan tren Desk. */
async function tqThemMau(dm, p) {
  var ten = await hoiChu('Thêm mẫu lời chúc', 'Tên mẫu, để phân biệt khi chọn.', '',
    { bat_buoc: 1, goi_y: 'Giáng sinh - khách thân', nut: 'Tiếp',
      kiem: function (v) { return v.length < 3 ? 'Tên mẫu cần ít nhất 3 ký tự.' : ''; } });
  if (!ten) return;
  var dip = await hoiChon('Mẫu dùng cho dịp nào', '', (dm.dip || []).map(function (k) {
    return { k: k, nhan: (dm.ten_dip || {})[k] || k };
  }), null);
  if (!dip) return;
  var bien = (dm.bien_mau || []).map(function (b) { return '{' + b + '}'; }).join(', ');
  var nd = await hoiChu('Nội dung lời chúc',
    'Chỗ cần thay theo từng khách thì gõ biến: ' + h(bien) + '. Ví dụ: Mến gửi {xung_ho} {ten_khach}.', '',
    { bat_buoc: 1, nhieu_dong: 1, nut: 'Lưu mẫu' });
  if (!nd) return;
  busy(1);
  var kq;
  try { kq = await api('vagabond.tang_qua.luu_mau', { ten_mau: ten, dip: dip, noi_dung: nd }); }
  catch (e) { busy(0); return toast(errMsg(e), 7000); }
  busy(0);
  tq.dm = null;
  try { dm = await tqNapDanhMuc(); } catch (e2) { }
  p.mau_loi_chuc = kq.ma;
  toast('Đã thêm mẫu ' + (kq.ten_mau || ''), 4000);
  tqVe(dm, p);
  tqXemLoiChuc();
}

async function tqChonMonQua(dm, p) {
  busy(1);
  var ds;
  try {
    ds = await getList('Item', {
      fields: ['name', 'item_name', 'image', 'stock_uom'],
      filters: { is_sales_item: 1, disabled: 0 },
      limit_page_length: 0, order_by: 'item_name'
    });
  } catch (e) { busy(0); return toast('Không tải được danh mục món'); }
  busy(0);
  sheet('Chọn món quà', ds.map(function (x) {
    return { value: x.name, label: x.item_name || x.name, phu: x.name,
      img: x.image || '', icon: '🎁', tim: x.name };
  }), '', function (x) {
    p.mon.push({ mon: x.value, ten_mon: x.label, so_luong: 1 });
    tqVe(dm, p);
  }, true);
}

async function tqLuu(p, themTiep, oLai) {
  if (!(p.ten_khach || '').trim()) return toast('Chưa có tên khách. Nhờ anh chị điền ô Tên khách.', 4200);
  if (!p.phan_loai) return toast('Chưa chọn phân loại khách. Nhờ anh chị chạm ô Phân loại.', 4200);
  if (!(p.mon || []).length) return toast('Chưa chọn món quà nào. Nhờ anh chị bấm Thêm món.', 4200);

  var goi = {
    dot: p.dot || tq.dot,
    khach: p.khach || '', ten_khach: p.ten_khach, phan_loai: p.phan_loai,
    title_rieng: p.title_rieng || '', don_vi: p.don_vi || '',
    khach_cua: p.khach_cua || '', bo_phan_lam: p.bo_phan_lam || 'Sales',
    nguoi_lam: p.nguoi_lam || '',
    sdt_khach_tho: p.sdt_khach_tho || '', sdt_nhan_tho: p.sdt_nhan_tho || '',
    dia_chi: p.dia_chi || '', phuong: p.phuong || '', gio_giao: p.gio_giao || '',
    ngay_giao: p.ngay_giao || null, khung_gio: p.khung_gio || '',
    nhan_tai_quay: p.nhan_tai_quay ? 1 : 0,
    ghi_chu_van_chuyen: p.ghi_chu_van_chuyen || '',
    mau_loi_chuc: p.mau_loi_chuc || '', sua_tay: p.sua_tay ? 1 : 0,
    loi_chuc_sua_tay: p.loi_chuc_sua_tay || '',
    tt_tang: p.tt_tang, tt_lien_he: p.tt_lien_he, ghi_chu: p.ghi_chu || '',
    mon: (p.mon || []).map(function (m) {
      return { mon: m.mon, so_luong: m.so_luong || 1, ghi_chu_mon: m.ghi_chu_mon || '' };
    })
  };
  busy(1);
  try {
    /* May chu giu duong luu (QT-19), khong dung frappe.client.insert
       chung: boc lai so dien thoai, rap lai loi chuc va chan quyen deu
       phai chay o may chu, con man nay chi gui thu nguoi ta go. */
    var kqLuu = await api('vagabond.tang_qua.luu', { ma: p.name || '', du_lieu: JSON.stringify(goi) });
    /* v714: phieu moi (sao chep) luu xong moi co ma de len don. */
    if (kqLuu && kqLuu.ma) p.name = kqLuu.ma;
  } catch (e) { busy(0); return toast(errMsg(e), 5200); }
  busy(0);
  /* oLai: luu roi O LAI man (nut Len don tang goi), tra true khi luu duoc. */
  if (oLai) return true;
  toast('Đã lưu');
  if (themTiep) {
    /* Giu lai dot, phan loai, bo phan va mau: mot dot qua thuong nhap lien
       vai chuc khach cung nhom, chon lai tung o moi dong la vo ich. */
    tq.form = {
      phan_loai: p.phan_loai, bo_phan_lam: p.bo_phan_lam,
      khach_cua: p.khach_cua, mau_loi_chuc: p.mau_loi_chuc, mon: []
    };
    return scrTqSua();
  }
  back();
}

/* =====================================================================
   Nhan ban dot, them khach hang loat, va xuat hoa don qua tang
   (anh Viet dat bai 26/08/2026)

   Ba man nay khong dung chung nut voi ba man tren, co chu y:

   - Nhan ban dot va Them khach hang loat la viec cua QUAN LY, lam mot lan
     dau mua. Trong khi ba man tren la viec cua nguoi truc, lam ca ngay.
     Tron nut vao nhau la nguoi truc bam nham mot cai la sinh ra ca mot dot
     moi.

   - Nut Xuat hoa don qua nam trong man chi tiet phieu chu khong nam ngoai
     danh sach: no cham so cai va co the ban sang hoa don dien tu, nen phai
     mo dung mot phieu ra doc roi moi bam duoc.
   ===================================================================== */

var tqb = { dot: '', chon: {}, tim: '', hang: '', mon: [] };

/* ---------- Nhan ban mot dot sang mua sau ---------- */

async function tqNhanBan(maDot, tenDot) {
  var nam = await hoiChu('Nhân bản đợt tặng quà',
    'Năm của đợt mới', String((new Date()).getFullYear() + 1));
  if (nam === null) return;
  nam = String(nam || '').trim();
  if (!/^\d{4}$/.test(nam)) return toast('Năm phải là bốn chữ số, ví dụ 2027.', 4200);

  var chepQua = await hoiCo('Món quà',
    'Chép luôn cả món quà của từng khách sang đợt mới?\n\n' +
    'Thường thì KHÔNG: quà Trung thu khác quà Tết, chép sang lại phải xoá từng dòng.',
    'Có, chép cả món');

  busy(1);
  var kq;
  try {
    kq = await api('vagabond.tang_qua.nhan_ban_dot',
      { ma_dot: maDot, nam_moi: nam, chep_qua: chepQua ? 1 : 0 });
  } catch (e) { busy(0); return toast(errMsg(e), 6000); }
  busy(0);
  toast(kq.loi_nhan || 'Đã nhân bản', 6000);
  tq.dot = kq.ma; tq.ten_dot = tenDot || kq.ma;
  tq.loc = 'tat_ca'; tq.nhom = ''; tq.tim = '';
  go(scrTqDs);
}

/* ---------- Man: tick hang loat khach co hang thanh vien ---------- */

async function scrTqThemLoat() {
  tqCss();
  if (!tq.dot) return go(scrTqDot);
  tqb.dot = tq.dot;
  frame('Thêm khách vào đợt', '<div class="emp"><div class="e1">⏳</div></div>');
  var kq;
  try {
    kq = await api('vagabond.tang_qua.khach_co_hang',
      { dot: tqb.dot, tim: tqb.tim, tu_khoa: tqb.tim, hang: tqb.hang });
  } catch (e) {
    return frame('Thêm khách vào đợt',
      '<div class="emp"><div class="e1">⚠️</div><div class="e2">' + h(errMsg(e)) + '</div></div>');
  }
  tqVeThemLoat(kq);
}

function tqVeThemLoat(kq) {
  var ds = kq.ds || [];
  var soChon = Object.keys(tqb.chon).length;

  var chipHang = '<div style="padding:10px 12px 4px">' + locGon([{ ten: 'Hạng khách', tap: tqb.hang || '', html: '<div class="chips">' +
    '<span class="chip' + (tqb.hang ? '' : ' on') + '" data-hg="">Mọi hạng</span>' +
    (kq.hang || []).map(function (x) {
      return '<span class="chip' + (tqb.hang === x ? ' on' : '') + '" data-hg="' + h(x) + '">' +
        h(x) + '</span>';
    }).join('') + '</div>' }]) + '</div>';

  var otim = '<div style="padding:8px 12px 4px">' +
    '<input class="vxi" id="tqbTim" placeholder="Tìm theo tên hoặc mã khách" value="' +
    h(tqb.tim || '') + '"></div>';

  var than = ds.length ? ds.map(function (x) {
    var da = !!x.da_co;
    var tick = !!tqb.chon[x.ma];
    return '<div class="tqmon" style="' + (da ? 'opacity:.55' : '') + '" ' +
      (da ? '' : 'data-tick="' + h(x.ma) + '" data-ten="' + h(x.ten) + '"') + '>' +
      '<span style="width:22px;text-align:center">' +
      (da ? '✓' : (tick ? '☑️' : '⬜')) + '</span>' +
      '<span class="m1">' + h(x.ten) +
      '<div style="font-size:12px;color:#667085">' + h(x.hang || '') +
      (x.nhom ? ' · ' + h(x.nhom) : '') + (da ? ' · đã có trong đợt' : '') + '</div></span>' +
      '</div>';
  }).join('') : '<div class="emp"><div class="e1">🔍</div>' +
    '<div class="e2">Không có khách nào khớp</div>' +
    '<div class="e3">Chỉ hiện khách ĐÃ được xếp hạng thành viên. Khách chưa có hạng thì xếp hạng ở màn Danh mục khách hàng trước.</div></div>';

  var chanTrang =
    '<button class="btn gh" id="tqbMon" style="margin-bottom:6px">🎁 Món quà chung: ' +
    (tqb.mon.length ? h(tqb.mon.map(function (m) { return m.ten_mon + ' x' + m.so_luong; }).join(', '))
      : 'chưa chọn') + '</button>' +
    '<button class="btn" id="tqbThem"' + (soChon ? '' : ' disabled') + '>' +
    'Thêm ' + soChon + ' khách vào đợt</button>';

  var b = frame('Thêm khách vào đợt', chipHang + otim +
    '<div style="padding:4px 12px 12px">' + than + '</div>',
    { footer: chanTrang });

  var o = document.getElementById('tqbTim');
  if (o) {
    var hen = null;
    o.oninput = function () {
      clearTimeout(hen);
      var v = o.value;
      tqb.tim = v;
      hen = setTimeout(scrTqThemLoat, 400);
    };
  }

  var bm = document.getElementById('tqbMon');
  if (bm) bm.onclick = tqbChonMon;
  var bt = document.getElementById('tqbThem');
  if (bt) bt.onclick = tqbGui;

  b.onclick = function (e) {
    var hg = e.target.closest('[data-hg]');
    if (hg) { tqb.hang = hg.dataset.hg; return scrTqThemLoat(); }
    var t = e.target.closest('[data-tick]');
    if (!t) return;
    var ma = t.dataset.tick;
    if (tqb.chon[ma]) delete tqb.chon[ma];
    else tqb.chon[ma] = t.dataset.ten || ma;
    tqVeThemLoat(kq);
  };
}

async function tqbChonMon() {
  busy(1);
  var ds;
  try {
    ds = await getList('Item', {
      fields: ['name', 'item_name', 'image'],
      filters: { disabled: 0, is_sales_item: 1 },
      limit_page_length: 400, order_by: 'item_name'
    });
  } catch (e) { busy(0); return toast('Không tải được danh mục món'); }
  busy(0);
  sheet('Món quà chung cho mọi khách được tick', ds.map(function (x) {
    return { value: x.name, label: x.item_name || x.name, phu: x.name,
      img: x.image || '', icon: '🎁', tim: x.name };
  }), '', async function (x) {
    var sl = await hoiSo('Số lượng', x.label, '1');
    if (sl === null) return;
    tqb.mon.push({ mon: x.value, ten_mon: x.label, so_luong: Math.max(1, parseInt(sl, 10) || 1) });
    scrTqThemLoat();
  }, true);
}

async function tqbGui() {
  var ma = Object.keys(tqb.chon);
  if (!ma.length) return toast('Chưa tick khách nào.');
  var ok = await hoiCo('Xác nhận',
    'Thêm ' + ma.length + ' khách vào đợt ' + (tq.ten_dot || tqb.dot) + '?' +
    (tqb.mon.length ? '' : '\n\nChưa chọn món quà chung, các phiếu sẽ để trống món.'),
    'Thêm vào đợt');
  if (!ok) return;
  busy(1);
  var kq;
  try {
    kq = await api('vagabond.tang_qua.them_hang_loat', {
      dot: tqb.dot, khach: JSON.stringify(ma),
      mon: JSON.stringify(tqb.mon.map(function (m) {
        return { mon: m.mon, so_luong: m.so_luong };
      }))
    });
  } catch (e) { busy(0); return toast(errMsg(e), 6000); }
  busy(0);
  toast(kq.loi_nhan || 'Đã thêm', 6000);
  tqb.chon = {};
  back();
}

/* ---------- Xuat hoa don hang bieu tang tu mot phieu ---------- */

async function tqXuatHoaDon(maPhieu, tenKhach) {
  busy(1);
  var soi;
  try { soi = await api('vagabond.qua_tang_hoa_don.kiem_phieu', { ma_phieu: maPhieu }); }
  catch (e) { busy(0); return toast(errMsg(e), 6000); }
  busy(0);

  if (!soi.duoc) {
    return toast('Chưa xuất được: ' + (soi.loi || []).join(' '), 7000);
  }

  var tomMon = (soi.mon || []).map(function (m) {
    return m.ma + ' x' + m.so_luong;
  }).join(', ');

  /* Hai buoc, khong gop. Buoc mot lap ban nhap, buoc hai moi ghi so. Ghi so
     la luc cham so cai va co the ban sang hoa don dien tu, ma hoa don dien
     tu da gui co quan thue thi rat kho go lai (anh Viet dan 13/08/2026). */
  var ok = await hoiCo('Hoá đơn quà tặng',
    'Lập hoá đơn hàng biếu tặng cho ' + (tenKhach || maPhieu) + '?\n\n' +
    'Món: ' + (tomMon || '(chưa có món)') + '\n\n' +
    'Hoá đơn ghi ĐỦ giá bán và thuế theo luật hàng biếu tặng. Khách trả 0 đồng, ' +
    'phần công nợ được gạt sang chi phí biếu tặng bằng một bút toán riêng.\n\n' +
    'Tờ này lập ra ở dạng NHÁP, soát xong mới bấm Ghi sổ.',
    'Lập hoá đơn nháp');
  if (!ok) return;

  busy(1);
  var kq;
  try { kq = await api('vagabond.qua_tang_hoa_don.xuat_hoa_don', { ma_phieu: maPhieu }); }
  catch (e) { busy(0); return toast(errMsg(e), 7000); }
  busy(0);
  toast(kq.loi_nhan || 'Đã lập hoá đơn', 7000);
  return kq.ma;
}

/* =====================================================================
   Tu lap dot va dan danh sach NGAY TREN APP (anh Viet 26/08/2026)

   Truoc ban nay man Dot tang qua rong thi chi co mot cau "Mo Desk tao mot
   dot". Desk la man quan tri, Sales va Marketing khong vao, ma cung khong
   nen vao. Nen mua qua nao cung phai nho nguoi khac mo ho mot ban ghi roi
   moi lam duoc viec cua minh.
   ===================================================================== */

var tqd = { form: null, dm: null, dan: '', mon: [] };

/* ---------- Man: lap hoac sua mot dot ---------- */

async function scrTqLapDot() {
  tqCss();
  var p = tqd.form || {};
  frame(p.name ? 'Sửa đợt tặng quà' : 'Đợt tặng quà mới',
    '<div class="emp"><div class="e1">⏳</div></div>');
  if (!tqd.dm) {
    try { tqd.dm = await api('vagabond.tang_qua.danh_muc_dot'); }
    catch (e) {
      return frame('Đợt tặng quà mới',
        '<div class="emp"><div class="e1">⚠️</div><div class="e2">' + h(errMsg(e)) + '</div></div>');
    }
  }
  if (!p.nam) p.nam = tqd.dm.nam;
  if (p.trang_thai_dot !== 'Da dong') p.trang_thai_dot = 'Dang chay';
  tqd.form = p;
  tqVeLapDot(p);
}

function tqVeLapDot(p) {
  var dm = tqd.dm || {};
  var tenDip = function (k) {
    var x = (dm.dip || []).filter(function (d) { return d.k === k; })[0];
    return x ? x.ten : '';
  };
  var tenTt = function (k) {
    var x = (dm.trang_thai || []).filter(function (d) { return d.k === k; })[0];
    return x ? x.ten : '';
  };

  var than = '<div class="vxf">' +
    tqChon('Dịp', 'tqdDip', tenDip(p.dip), 'Tết, Trung thu, Giáng sinh...') +
    tqO('Năm', 'tqdNam', p.nam, '2026') +
    tqO('Tên đợt', 'tqdTen', p.ten_dot, 'Để trống thì máy tự đặt theo dịp và năm') +

    '<div class="vxl" style="margin-top:18px">KHUNG THỜI GIAN</div>' +
    tqO('Từ ngày', 'tqdTu', p.tu_ngay, 'dạng 2026-09-01') +
    tqO('Đến ngày', 'tqdDen', p.den_ngay, 'dạng 2026-09-25') +
    '<div class="tqwarn">Đến ngày là mốc để hệ nhắc người phụ trách trước ba ngày. ' +
    'Để trống thì không nhắc ai cả.</div>' +

    '<div class="vxl" style="margin-top:18px">MẶC ĐỊNH CỦA ĐỢT</div>' +
    tqChon('Mẫu lời chúc', 'tqdMau', p.mau_loi_chuc_md, 'Áp cho mọi phiếu trong đợt') +
    tqChon('Trạng thái', 'tqdTt', tenTt(p.trang_thai_dot)) +
    '<div class="tqwarn">Đợt mở ra là chạy luôn: thêm phiếu rồi lên đơn được ngay. ' +
    'Tặng xong thì chọn Đã đóng để dừng lên đơn.</div>' +
    tqO('Ghi chú', 'tqdGc', p.ghi_chu) +
    '</div>';

  var nut = '<button class="btn" id="tqdLuu">Lưu đợt</button>';
  var b = frame(p.name ? 'Sửa đợt tặng quà' : 'Đợt tặng quà mới', than, { footer: nut });

  function goO(id, truong) {
    var o = document.getElementById(id);
    if (o) o.oninput = function () { p[truong] = o.value; };
  }
  goO('tqdNam', 'nam'); goO('tqdTen', 'ten_dot');
  goO('tqdTu', 'tu_ngay'); goO('tqdDen', 'den_ngay'); goO('tqdGc', 'ghi_chu');

  var cDip = document.getElementById('tqdDip');
  if (cDip) cDip.onclick = function () {
    sheet('Dịp tặng quà', (dm.dip || []).map(function (x) {
      return { value: x.k, label: x.ten, icon: '🎁' };
    }), p.dip, function (x) { p.dip = x.value; tqVeLapDot(p); });
  };
  var cMau = document.getElementById('tqdMau');
  if (cMau) cMau.onclick = function () {
    sheet('Mẫu lời chúc', (dm.mau || []).map(function (x) {
      return { value: x.name, label: x.ten_mau || x.name, phu: x.dip || '', icon: '💌' };
    }), p.mau_loi_chuc_md, function (x) { p.mau_loi_chuc_md = x.value; tqVeLapDot(p); });
  };
  var cTt = document.getElementById('tqdTt');
  if (cTt) cTt.onclick = function () {
    sheet('Trạng thái đợt', (dm.trang_thai || []).map(function (x) {
      return { value: x.k, label: x.ten, phu: x.phu || '', icon: x.k === 'Dang chay' ? '🟢' : (x.k === 'Da dong' ? '⚪' : '📝') };
    }), p.trang_thai_dot, function (x) { p.trang_thai_dot = x.value; tqVeLapDot(p); });
  };

  var bl = document.getElementById('tqdLuu');
  if (bl) bl.onclick = function () { tqdLuu(p); };
}

async function tqdLuu(p) {
  if (!p.dip) return toast('Chưa chọn dịp. Mã đợt sinh ra từ dịp và năm.', 4200);
  if (!String(p.nam || '').match(/^\d{4}$/)) return toast('Năm phải là bốn chữ số.', 4200);
  busy(1);
  var kq;
  try {
    kq = await api('vagabond.tang_qua.luu_dot', {
      ma: p.name || '',
      du_lieu: JSON.stringify({
        dip: p.dip, nam: p.nam, ten_dot: p.ten_dot || '',
        tu_ngay: p.tu_ngay || '', den_ngay: p.den_ngay || '',
        mau_loi_chuc_md: p.mau_loi_chuc_md || '',
        trang_thai_dot: p.trang_thai_dot || 'Nhap',
        ghi_chu: p.ghi_chu || ''
      })
    });
  } catch (e) { busy(0); return toast(errMsg(e), 6000); }
  busy(0);
  toast('Đã lưu đợt ' + kq.ma);
  tq.dot = kq.ma; tq.ten_dot = kq.ten_dot;
  tq.loc = 'tat_ca'; tq.nhom = ''; tq.tim = '';
  tqd.form = null;
  reset(scrTqDot);
  go(scrTqDs);
}

/* ---------- Man: dan danh sach tu bang tinh ---------- */

async function scrTqDan() {
  tqCss();
  if (!tq.dot) return go(scrTqDot);
  tqVeDan(null);
}

function tqVeDan(xem) {
  var dm = tq.dm || {};
  var cot = (xem && xem.cot) || ['Tên khách', 'Số lượng', 'Địa chỉ',
    'SĐT hoặc người nhận', 'Ghi chú giao hàng', 'Ghi chú'];

  var bang = '';
  if (xem) {
    if (!xem.so_dong) {
      bang = '<div class="tqwarn">Chưa đọc ra dòng nào. Nhớ quét cả vùng trong ' +
        'bảng tính rồi Copy, đừng gõ tay từng dòng.</div>';
    } else {
      bang = '<div class="tqok">Đọc ra <b>' + xem.so_dong + '</b> dòng, tổng <b>' +
        xem.tong_qua + '</b> phần quà.' +
        (xem.thieu_ten && xem.thieu_ten.length
          ? ' Dòng thiếu tên khách sẽ bị bỏ qua: ' + xem.thieu_ten.join(', ') + '.'
          : '') + '</div>' +
        (xem.ds || []).slice(0, 12).map(function (d) {
          return '<div class="tqmon"><span class="m1">' + h(d.ten_khach || '(thiếu tên)') +
            '<div style="font-size:12px;color:#667085">' +
            h([d.so_luong + ' phần', d.sdt_nhan_tho, d.dia_chi].filter(Boolean).join(' · ').slice(0, 90)) +
            '</div></span></div>';
        }).join('') +
        (xem.so_dong > 12 ? '<div class="vxl">... và ' + (xem.so_dong - 12) + ' dòng nữa</div>' : '');
    }
  }

  var than = '<div class="vxf">' +
    '<div class="tqwarn">Trong bảng tính, quét đúng sáu cột theo thứ tự này rồi Copy:<br>' +
    '<b>' + cot.map(h).join(' &rarr; ') + '</b><br>' +
    'Ngăn cột bằng TAB, tức là copy thẳng từ Google Sheet hay Excel là đúng rồi. ' +
    'Thiếu cột cuối cũng không sao.</div>' +
    '<textarea class="vxi" id="tqDanO" rows="8" placeholder="Dán vào đây">' +
    h(tqd.dan || '') + '</textarea>' +
    '<button class="vxb o" id="tqDanXem" style="margin-top:8px">👀 Xem thử đọc ra gì</button>' +
    '<div style="margin-top:10px">' + bang + '</div>' +
    '<div class="vxl" style="margin-top:18px">ÁP CHUNG CHO CẢ LOẠT</div>' +
    '<button class="vxb o" id="tqDanMon">🎁 Món quà: ' +
    (tqd.mon.length ? h(tqd.mon.map(function (m) { return m.ten_mon; }).join(', ')) : 'chưa chọn') +
    '</button>' +
    '<div class="tqwarn">Số lượng lấy theo cột Số lượng của từng dòng, ' +
    'món thì cả loạt dùng chung.</div>' +
    '</div>';

  var nut = '<button class="btn" id="tqDanNap"' +
    (xem && xem.so_dong ? '' : ' disabled') + '>Nạp ' +
    ((xem && xem.so_dong) || 0) + ' dòng vào đợt</button>';

  var b = frame('Dán danh sách vào đợt', than, { footer: nut });

  var o = document.getElementById('tqDanO');
  if (o) o.oninput = function () { tqd.dan = o.value; };
  var bx = document.getElementById('tqDanXem');
  if (bx) bx.onclick = tqDanXem;
  var bm = document.getElementById('tqDanMon');
  if (bm) bm.onclick = tqDanChonMon;
  var bn = document.getElementById('tqDanNap');
  if (bn) bn.onclick = function () { tqDanNap(xem); };
}

async function tqDanXem() {
  var o = document.getElementById('tqDanO');
  if (o) tqd.dan = o.value;
  if (!(tqd.dan || '').trim()) return toast('Chưa dán gì vào ô.');
  busy(1);
  var xem;
  try { xem = await api('vagabond.tang_qua.xem_truoc_dan', { van_ban: tqd.dan }); }
  catch (e) { busy(0); return toast(errMsg(e), 6000); }
  busy(0);
  tqVeDan(xem);
}

async function tqDanChonMon() {
  busy(1);
  var ds;
  try {
    ds = await getList('Item', {
      fields: ['name', 'item_name', 'image'],
      filters: { disabled: 0, is_sales_item: 1 },
      limit_page_length: 400, order_by: 'item_name'
    });
  } catch (e) { busy(0); return toast('Không tải được danh mục món'); }
  busy(0);
  sheet('Món quà chung cho cả loạt', ds.map(function (x) {
    return { value: x.name, label: x.item_name || x.name, phu: x.name,
      img: x.image || '', icon: '🎁', tim: x.name };
  }), '', function (x) {
    tqd.mon = [{ mon: x.value, ten_mon: x.label, so_luong: 1 }];
    tqDanXem();
  }, true);
}

async function tqDanNap(xem) {
  if (!xem || !xem.so_dong) return toast('Bấm Xem thử trước đã.');
  if (!tqd.mon.length) return toast('Chưa chọn món quà chung.', 4200);
  var ok = await hoiCo('Nạp danh sách',
    'Thêm ' + xem.so_dong + ' khách vào đợt ' + (tq.ten_dot || tq.dot) + '?\n\n' +
    'Món: ' + tqd.mon.map(function (m) { return m.ten_mon; }).join(', ') + '\n' +
    'Số lượng lấy theo từng dòng, tổng ' + xem.tong_qua + ' phần.',
    'Nạp vào đợt');
  if (!ok) return;
  busy(1);
  var kq;
  try {
    kq = await api('vagabond.tang_qua.nap_dan', {
      dot: tq.dot, van_ban: tqd.dan,
      mon: JSON.stringify(tqd.mon.map(function (m) { return { mon: m.mon }; }))
    });
  } catch (e) { busy(0); return toast(errMsg(e), 7000); }
  busy(0);
  toast(kq.loi_nhan || 'Đã nạp', 7000);
  tqd.dan = '';
  back();
}


/* Hai duong them khach vao mot dot. Hoi truoc roi moi mo man, vi hai duong
   nay danh cho hai tinh huong khac han: mot ben la danh sach da co san
   trong bang tinh, mot ben la chon tay tu danh muc khach da xep hang. */
function tqThemKhachKieuGi() {
  sheet('Thêm khách vào đợt', [
    { value: 'dan', label: 'Dán danh sách từ bảng tính',
      phu: 'Copy nguyên vùng từ Google Sheet hay Excel', icon: '📋' },
    { value: 'tick', label: 'Tick chọn khách đã có hạng',
      phu: 'Lọc theo hạng thành viên trong hệ', icon: '👥' }
  ], '', function (x) {
    if (x.value === 'dan') { tqd.dan = ''; tqd.mon = []; return go(scrTqDan); }
    tqb.chon = {}; tqb.tim = ''; tqb.hang = '';
    go(scrTqThemLoat);
  });
}


/* Mo mot dot da co ra sua. Doc lai tu may chu chu khong dung con so dang
   hien tren the: the chi mang vai o de ve, con form thi can du. */
async function tqSuaDot(maDot) {
  busy(1);
  var d;
  try {
    /* Doc bang get_list loc theo ten chu khong dung frappe.client.get:
       ca he dang di duong get_list, va o day chi can vai o. */
    var r = await getList('Vagabond Dot Tang Qua', {
      filters: { name: maDot },
      fields: ['name', 'dip', 'nam', 'ten_dot', 'tu_ngay', 'den_ngay',
        'mau_loi_chuc_md', 'trang_thai_dot', 'ghi_chu'],
      limit_page_length: 1
    });
    d = (r || [])[0];
    if (!d) { busy(0); return toast('Không tìm thấy đợt ' + maDot); }
  } catch (e) { busy(0); return toast(errMsg(e), 6000); }
  busy(0);
  tqd.form = {
    name: maDot, dip: d.dip, nam: d.nam, ten_dot: d.ten_dot,
    tu_ngay: d.tu_ngay || '', den_ngay: d.den_ngay || '',
    mau_loi_chuc_md: d.mau_loi_chuc_md || '',
    trang_thai_dot: d.trang_thai_dot === 'Da dong' ? 'Da dong' : 'Dang chay', ghi_chu: d.ghi_chu || ''
  };
  go(scrTqLapDot);
}
