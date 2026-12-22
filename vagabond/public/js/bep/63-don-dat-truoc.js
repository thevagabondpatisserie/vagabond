/* ---------------- Đơn đặt trước: bánh thiết kế riêng (v630)

   Anh Việt duyệt 02/11/2026 (bản 2 đề xuất Thiết kế riêng, sau góp ý Codex
   vòng 1): khách đặt và cọc 50% trên web, đơn đi luồng đặt bánh của app
   (dat_banh.py), không qua Pancake. Codex chỉ ra dat_banh chỉ là phần nền,
   chưa có màn nào để cửa hàng thu phần còn lại, giao bánh, xuất hoá đơn từ
   phiếu đặt và cấn tiền ứng trước. Màn này là phần đó.

   Mọi con số (tổng, đã thu, còn phải thu, trạng thái) do máy chủ tính
   (thiet_ke_rieng.tom_tat), màn chỉ hiện. Quyền chặn thật ở máy chủ
   (thiet_ke_rieng.QUYEN_TKR); danh sách dưới đây chỉ để ẩn ô và phải trùng
   tuyệt đối danh sách máy chủ (ca thu_thiet_ke_rieng_630 chốt). */
var QUYEN_TKR = ['Sales User', 'Sales Manager', 'System Manager', 'VGB - Quản lý cửa hàng',
  'Accounts User', 'Accounts Manager', 'Giám đốc'];
function coQuyenDdt() {
  return QUYEN_TKR.some(function (v) { return hasRole(v); });
}

var ddtTt = '';
var ddtTim = '';
/* Codex #531 vòng 3 (AGENTS 2b.3): hàng nhóm là điểm nhận, hàng ngày theo ngày
   nhận bánh. Mặc định "Mọi" để không giấu đơn nào khi mới mở màn. */
var ddtDiem = '';
var ddtNgay = '';
var ddtMo = '';
/* Màu chip trạng thái theo bảng chung: vàng chờ, xanh dương đang, xanh xong, xám huỷ. */
var DDT_MAU = {
  cho_coc: { ic: '⏳', nen: '#fef3c7', chu: '#92400e', mau: '#b45309' },
  da_coc: { ic: '💳', nen: '#e0f2fe', chu: '#075985', mau: '#0369a1' },
  du_tien: { ic: '✅', nen: '#dcfce7', chu: '#166534', mau: '#15803d' },
  da_giao: { ic: '🎂', nen: '#e5e7eb', chu: '#374151', mau: '#101828' },
  da_huy: { ic: '✕', nen: '#fee2e2', chu: '#991b1b', mau: '#98a2b3' },
};
var DDT_THU = ['Chủ Nhật', 'Thứ Hai', 'Thứ Ba', 'Thứ Tư', 'Thứ Năm', 'Thứ Sáu', 'Thứ Bảy'];

function ddtDdMm(s) {
  var p = String(s || '').slice(0, 10).split('-');
  return p.length === 3 ? p[2] + '/' + p[1] : String(s || '');
}
function ddtNhanNgay(ngay, homNay) {
  var p = String(ngay || '').split('-'), q = String(homNay || '').split('-');
  var d = new Date(+p[0], (+p[1] || 1) - 1, +p[2] || 1), n = new Date(+q[0], (+q[1] || 1) - 1, +q[2] || 1);
  var lech = Math.round((d - n) / 86400000);
  var dau = lech === 0 ? 'Hôm nay · ' : lech === 1 ? 'Ngày mai · ' : lech < 0 ? 'Đã qua · ' : '';
  return (dau + DDT_THU[d.getDay()] + ' ' + ddtDdMm(ngay)).toUpperCase();
}
function ddtChip(r) {
  var m = DDT_MAU[r.trang_thai] || DDT_MAU.cho_coc;
  return '<span style="background:' + m.nen + ';color:' + m.chu + ';border-radius:999px;padding:2px 9px;font-size:12px;font-weight:700;white-space:nowrap">' +
    m.ic + ' ' + h(r.nhan) + '</span>';
}
function ddtKhop(r, q) {
  var t = String(q || '').trim();
  if (!t) return true;
  var so = t.replace(/[^0-9]/g, '');
  if (so.length >= 3 && so.length === t.replace(/[\s.+-]/g, '').length) return String(r.sdt || '').replace(/[^0-9]/g, '').indexOf(so) >= 0;
  return vgbKhop([r.ma, r.khach, r.tac_pham, r.sdt], t);
}
function ddtThe(r) {
  var nhap = (r.phieu || []).filter(function (p) { return p.docstatus === 0; }).length;
  return '<div class="card" data-ddtthe="' + h(r.name) + '" role="button" tabindex="0" data-phim="1" style="padding:12px 13px;cursor:pointer;min-height:44px">' +
    '<div style="display:flex;justify-content:space-between;align-items:baseline;gap:8px">' +
    '<span style="font-size:15.5px;font-weight:800;color:#0b2a33">' + h(r.ma) + (r.gio ? ' · ' + h(r.gio) : '') + '</span>' + ddtChip(r) + '</div>' +
    /* Codex #531 vòng 7 (AGENTS 2b.4): ảnh tác phẩm từ danh mục, chưa có thì ô 🍰. */
    '<div style="display:flex;align-items:center;gap:10px;margin-top:4px">' + anhMon(r.anh) + '<div style="flex:1;min-width:0">' +
    '<div style="font-weight:700;font-size:15px">' + h(r.tac_pham) + (r.kich_co ? ' · size ' + h(r.kich_co) : '') + '</div>' +
    '<div style="font-size:13px;color:#475467;margin-top:2px">' + h(r.khach) + ' · ' + h(r.sdt) + (r.diem_nhan ? ' · ' + h(r.diem_nhan) : '') + '</div></div></div>' +
    '<div style="display:flex;justify-content:space-between;font-size:13.5px;margin-top:6px"><span>Tổng ' + money(r.tong) + 'đ</span>' +
    '<b style="color:' + (r.con_lai > 0 ? '#b45309' : '#15803d') + '">' + (r.con_lai > 0 ? 'Còn ' + money(r.con_lai) + 'đ' : 'Đã thu đủ') + '</b></div>' +
    (nhap ? '<div style="font-size:12.5px;color:#0369a1;margin-top:4px">' + nhap + ' phiếu chuyển khoản chờ kế toán ghi sổ</div>' : '') +
    '</div>';
}
function ddtTomTat(kq) {
  var dem = kq.dem || {}, rows = kq.rows || [];
  var con = rows.filter(function (r) { return r.trang_thai !== 'da_huy' && r.trang_thai !== 'da_giao'; });
  var tong = con.reduce(function (a, r) { return a + (r.con_lai || 0); }, 0);
  var o = (kq.trang_thai || []).filter(function (t) { return t.k !== 'da_huy'; }).map(function (t) {
    var m = DDT_MAU[t.k] || DDT_MAU.cho_coc, chon = ddtTt === t.k;
    return '<button class="btn gh" data-ddtso="' + h(t.k) + '" style="margin:0;min-height:44px;padding:8px 10px;text-align:left;display:block;width:100%;border-radius:11px;' +
      (chon ? 'border:2px solid ' + m.mau + ';' : '') + '"><div style="font-size:12.5px;color:#475467">' + m.ic + ' ' + h(t.ten) + '</div>' +
      '<div style="font-size:17px;font-weight:800;color:' + ((dem[t.k] || 0) ? m.mau : '#98a2b3') + '">' + (dem[t.k] || 0) + ' đơn</div></button>';
  }).join('');
  return '<div class="card" data-ddttom="1" style="padding:12px 13px">' +
    '<div style="font-size:11.5px;color:#98a2b3;letter-spacing:.4px">ĐƠN THIẾT KẾ RIÊNG ĐANG MỞ</div>' +
    '<div style="font-size:21px;font-weight:800;margin:2px 0 8px">' + con.length + ' đơn · còn phải thu ' + money(tong) + 'đ</div>' +
    '<div style="display:grid;grid-template-columns:1fr 1fr;gap:7px">' + o + '</div></div>';
}
function ddtVeDs(kq) {
  var tatCa = kq.rows || [];
  var ds = tatCa.filter(function (r) { return ddtTim ? ddtKhop(r, ddtTim) : (!ddtTt || r.trang_thai === ddtTt); });
  var html = '';
  if (ddtTim || ddtTt || ddtDiem || ddtNgay) {
    html += '<div data-ddtloc="1" style="display:flex;justify-content:space-between;gap:8px;margin:0 14px 4px;padding:8px 10px;border-radius:8px;background:#fffaeb;font-size:13px">' +
      '<span>Đang lọc' + (ddtTim ? ' "' + h(ddtTim) + '"' : '') + '</span><b>' + ds.length + ' đơn · còn ' +
      money(ds.reduce(function (a, r) { return a + (r.con_lai || 0); }, 0)) + 'đ</b></div>';
  }
  if (!ds.length) {
    return html + '<div class="card"><div class="emp" style="padding:24px"><div class="e1">🎂</div><div>' +
      (tatCa.length || kq.tong_goc ? 'Không có đơn nào khớp bộ lọc. Bấm Tất cả, Mọi điểm nhận hoặc Mọi ngày để xem hết.' :
        'Chưa có đơn bánh thiết kế riêng. Khách đặt ở tab Thiết kế riêng trên web, đơn hiện ở đây.') + '</div></div></div>';
  }
  var ngayCu = '';
  ds.forEach(function (r) {
    if (r.ngay !== ngayCu) {
      ngayCu = r.ngay;
      html += '<div style="font-size:12.5px;font-weight:700;color:#475467;margin:14px 16px 2px;letter-spacing:.3px">' + h(ddtNhanNgay(r.ngay, kq.hom_nay)) + '</div>';
    }
    html += ddtThe(r);
  });
  return html;
}

async function scrDonDatTruoc() {
  var tieuDe = 'Đơn bánh thiết kế riêng';
  if (!coQuyenDdt()) {
    frame(tieuDe, '<div class="emp"><div class="e1">🔒</div><div>Màn này mở cho Sales, quản lý cửa hàng, kế toán và giám đốc.</div></div>');
    return;
  }
  frame(tieuDe, '<div class="emp"><div class="e1">⏳</div><div>Đang đọc đơn thiết kế riêng...</div></div>');
  var conMan = vgbManNay(scrDonDatTruoc);
  var kq;
  try { kq = await api('vagabond.thiet_ke_rieng.ds_don', {}); }
  catch (e) { if (!conMan()) return; frame(tieuDe, '<div class="emp"><div class="e1">⚠️</div><div>' + h(errMsg(e)) + ' Kiểm tra mạng rồi mở lại màn.</div></div>'); return; }
  if (!conMan()) return;
  /* Lọc điểm nhận và ngày nhận áp cả thẻ tóm tắt lẫn danh sách; mỗi hàng chip
     đếm theo các hàng còn lại để số trên chip khớp số thẻ hiện ra. */
  var goc = kq.rows || [], homNay = kq.hom_nay;
  var theoNgay = goc.filter(function (r) { return dsTrongKhoangToi(r.ngay, ddtNgay, homNay); });
  var theoDiem = goc.filter(function (r) { return !ddtDiem || r.diem_nhan === ddtDiem; });
  var loc = theoNgay.filter(function (r) { return !ddtDiem || r.diem_nhan === ddtDiem; });
  var kqLoc = Object.assign({}, kq, { rows: loc, dem: dsDemTheo(loc, function (r) { return r.trang_thai; }), tong_goc: goc.length });
  var cacDiem = [];
  goc.forEach(function (r) { if (r.diem_nhan && cacDiem.indexOf(r.diem_nhan) < 0) cacDiem.push(r.diem_nhan); });
  var cc = {
    ma: 'ddt',
    ho: [{ k: 'tt', chon: ddtTt, mau: '#0d9488', tatCa: 'Tất cả', dem: kqLoc.dem,
      ds: (kq.trang_thai || []).map(function (t) { return { k: t.k, ten: t.ten, ic: (DDT_MAU[t.k] || {}).ic }; }) },
      { k: 'diem', chon: ddtDiem, tatCa: 'Mọi điểm nhận', dem: dsDemTheo(theoNgay, function (r) { return r.diem_nhan; }),
        ds: cacDiem.sort().map(function (d) { return { k: d, ten: dsNhanGon(d), ic: '📍' }; }) },
      { k: 'ngay', chon: ddtNgay, mau: '#b45309', tatCa: 'Mọi ngày', dem: dsDemKhoangToi(theoDiem, homNay), ds: dsKhoangToi() }],
    tim: { gt: ddtTim, goiY: '🔎 Tìm mã đơn, tên khách, số điện thoại' },
  };
  var html = dsCongCu(cc) + ddtTomTat(kqLoc) + '<div id="ddtDs">' + ddtVeDs(kqLoc) + '</div>' +
    '<div style="font-size:12px;color:#98a2b3;margin:10px 16px 18px;line-height:1.5">Khách đặt và cọc 50% trên web. Tiền cọc về thì máy lập phiếu thu chờ kế toán ghi sổ. Ngày nhận: thu phần còn lại, rồi giao bánh và xuất hoá đơn ở đây.</div>';
  if (!conMan()) return;
  var than = frame(tieuDe, html);
  dsCongCuNoi(than, cc, function (ho, k) {
    if (ho === 'tt') { ddtTt = k || ''; ddtTim = ''; }
    else if (ho === 'diem') ddtDiem = k || '';
    else if (ho === 'ngay') ddtNgay = k || '';
    else if (ho === 'tim') ddtTim = k;
    go(scrDonDatTruoc, true);
  });
  than.addEventListener('click', function (e) {
    var t = e.target.closest('[data-ddtso]');
    if (t) { var k = t.getAttribute('data-ddtso'); ddtTt = ddtTt === k ? '' : k; ddtTim = ''; go(scrDonDatTruoc, true); return; }
    t = e.target.closest('[data-ddtthe]');
    if (t) { ddtMo = t.getAttribute('data-ddtthe'); go(scrDonDatTruocCt); }
  });
  var o = document.getElementById('ddtDsTim');
  if (o) o.addEventListener('input', function () { ddtTim = o.value.trim(); var d = document.getElementById('ddtDs'); if (d) d.innerHTML = ddtVeDs(kqLoc); });
}

/* Quầy nhớ theo máy, lần chọn gần nhất (AGENTS 2b.9). */
function ddtQuayNho() { try { return localStorage.getItem('vgb_ddt_quay') || ''; } catch (e) { return ''; } }
function ddtNhoQuay(q) { try { localStorage.setItem('vgb_ddt_quay', q); } catch (e) { } }
function ddtChonQuay(ds, chon) {
  return kmHangChip((ds || []).map(function (q) { return posChipNut('data-ddtquay="' + h(q.ma) + '"', h(q.ten), q.ma === chon, false, '#0d9488'); }).join(''));
}
function ddtMoSheet(html) {
  var ov = document.createElement('div'); ov.className = 'sh';
  ov.innerHTML = '<div class="shb" style="padding:16px 16px calc(env(safe-area-inset-bottom,0px) + 18px)">' +
    '<div style="width:40px;height:4px;background:#d0d5dd;border-radius:2px;margin:0 auto 8px"></div>' + html + '</div>';
  document.body.appendChild(ov);
  ov.addEventListener('click', function (e) { if (e.target === ov) ov.remove(); });
  return ov;
}
async function ddtGoi(method, args, xong) {
  busy(true);
  try {
    var kq = await api(method, args);
    busy(false);
    toast(xong, 3600);
    go(scrDonDatTruocCt, true);
    return kq || true;
  } catch (e) {
    busy(false);
    toast(errMsg(e), 6000);
    return false;
  }
}
function ddtDocAnh(tep) {
  return new Promise(function (xong) {
    if (!tep) { xong(null); return; }
    var fr = new FileReader();
    fr.onload = function () { xong({ ten: tep.name, noi_dung: String(fr.result || '') }); };
    fr.onerror = function () { xong(null); };
    fr.readAsDataURL(tep);
  });
}

function ddtSheetThu(r, dsQuay) {
  var cach = 'tien_mat', quay = ddtQuayNho();
  if (!(dsQuay || []).some(function (q) { return q.ma === quay; })) quay = (dsQuay[0] || {}).ma || '';
  var ov = ddtMoSheet('<div style="font-size:18px;font-weight:700;margin:2px 0 6px">Thu phần còn lại</div>' +
    '<div style="font-size:14px;color:#475467">' + h(r.ma) + ' · ' + h(r.khach) + '</div>' +
    '<div style="font-size:24px;font-weight:800;color:#b45309;margin:6px 0 10px" data-ddtcon="1">' + money(r.con_lai) + 'đ</div>' +
    '<div style="font-size:13.5px;font-weight:700;color:#344054;margin:4px 0 6px">Khách trả bằng</div>' +
    '<div id="ddtCach"></div><div id="ddtThan" style="margin-top:12px"></div>');
  function veCach() {
    /* v637 (anh Việt 03/11/2026): thêm Thẻ OnePay, bỏ cà máy POS cho đơn đặt trước. */
    var cacCach = [['tien_mat', '💵 Tiền mặt'], ['qr', '🏦 Chuyển khoản qua QR']];
    if (r.onepay) cacCach.push(['the', '💳 Thẻ OnePay']);
    ov.querySelector('#ddtCach').innerHTML = kmHangChip(cacCach.map(function (c) {
      return posChipNut('data-ddtcach="' + c[0] + '"', c[1], cach === c[0], false, '#0d9488');
    }).join(''));
    var than = ov.querySelector('#ddtThan');
    if (cach === 'tien_mat') {
      than.innerHTML = '<div style="font-size:13.5px;font-weight:700;color:#344054;margin-bottom:6px">Quầy nhận tiền</div>' + ddtChonQuay(dsQuay, quay) +
        '<div style="font-size:12.5px;color:#475467;margin:8px 0 12px;line-height:1.5">Tiền mặt vào két quầy này, Chốt ca của quầy đếm khoản này.</div>' +
        '<button class="btn" data-ddtthutm="1" style="margin:0"' + (quay ? '' : ' disabled') + '>Đã thu tiền mặt ' + money(r.con_lai) + 'đ</button>';
    } else if (cach === 'the') {
      than.innerHTML = '<div data-ddtonepay="1" style="text-align:center;color:#475467;font-size:13.5px">Đang lấy mã thanh toán thẻ...</div>';
      ddtMoThe(r, ov);
    } else {
      var q = r.qr || {};
      than.innerHTML = (q.anh ? '<div style="text-align:center"><img alt="Mã QR chuyển khoản" src="' + h(q.anh) + '" style="width:220px;height:220px;background:#fff"></div>' :
        '<div style="color:#b3261e;font-size:13.5px">Không vẽ được mã QR. Đọc số tài khoản bên dưới cho khách chuyển tay.</div>') +
        '<div style="font-size:13.5px;line-height:1.7;margin:8px 0">' + h(q.ngan_hang || '') + ' · ' + h(q.stk || '') + '<br>Nội dung: <b>' + h(q.noi_dung || r.ma) + '</b></div>' +
        '<button class="btn" data-ddtkiem="1" style="margin:0">Khách đã chuyển, kiểm tiền về</button>' +
        '<div style="font-size:12.5px;color:#475467;margin-top:8px;line-height:1.5">Tiền về thì máy lập phiếu thu chờ kế toán đính giấy báo Có và ghi sổ. Ghi sổ xong mới giao bánh được.</div>';
    }
  }
  veCach();
  ov.addEventListener('click', async function (e) {
    var t = e.target.closest('[data-ddtcach]');
    if (t) { cach = t.getAttribute('data-ddtcach'); veCach(); return; }
    t = e.target.closest('[data-ddtquay]');
    if (t) { quay = t.getAttribute('data-ddtquay'); ddtNhoQuay(quay); veCach(); return; }
    t = e.target.closest('[data-ddtthutm]');
    if (t) {
      t.disabled = true;
      var ok = await ddtGoi('vagabond.thiet_ke_rieng.thu_tien_mat', { name: r.name, quay: quay }, 'Đã thu tiền mặt ' + money(r.con_lai) + 'đ của ' + r.ma);
      if (ok) ov.remove(); else t.disabled = false;
      return;
    }
    t = e.target.closest('[data-ddtkiem]');
    if (t) {
      t.disabled = true;
      busy(true);
      try {
        var kq = await api('vagabond.thiet_ke_rieng.kiem_tien_ve', { name: r.name });
        busy(false);
        if (kq && kq.lap) { toast('Đã thấy tiền về, máy lập phiếu thu chờ kế toán ghi sổ.', 4200); ov.remove(); go(scrDonDatTruocCt, true); }
        else { toast('Chưa thấy tiền về. Chờ một hai phút rồi bấm lại.', 4200); t.disabled = false; }
      } catch (er) { busy(false); toast(errMsg(er), 6000); t.disabled = false; }
    }
  });
}

/* v637: mã QR trang trả thẻ OnePay của đơn. Khách quét bằng điện thoại, nhập thẻ
   trên trang OnePay; màn hỏi lại số còn phải thu mỗi 4 giây, tiền về thì tự báo
   và đóng. Tiền thẻ ghi cho Sales (quầy không két), két quầy không cộng. */
var DDT_HOI_THE = 4000;
/* Giao dịch thẻ đã ghi nhận chưa có trong `daCo` (đối tượng mã -> 1). `daCo` null thì
   trả đối tượng các mã hiện có, làm mốc lúc mở. THUẦN. */
function ddtTheDaGhi(ds, daCo) {
  if (!daCo) { var m = {}; (ds || []).forEach(function (g) { if (g && g.ma) m[g.ma] = 1; }); return m; }
  return (ds || []).filter(function (g) { return g && g.ma && !daCo[g.ma]; });
}
function ddtConMo(ov, lan) { return !!ov.parentNode && ov._theLan === lan && cachDangLaThe(ov); }
function cachDangLaThe(ov) { return !!ov.querySelector('[data-ddtonepay]'); }
async function ddtMoThe(r, ov) {
  /* Mỗi lần mở cách Thẻ là một lượt; đổi cách, mở lại hay đóng sheet thì lượt cũ tự dừng hỏi. */
  var lan = (ov._theLan || 0) + 1;
  ov._theLan = lan;
  var o = ov.querySelector('[data-ddtonepay]');
  var kq;
  try { kq = await api('vagabond.onepay_dat.ma_the', { name: r.name }); }
  catch (e) { if (o && ddtConMo(ov, lan)) o.innerHTML = '<div style="color:#b3261e">' + h(errMsg(e)) + '</div>'; return; }
  if (!o || !ddtConMo(ov, lan)) return;
  /* Codex #538 vòng 2: số còn phải thu lấy từ máy chủ lúc mở, không từ màn đã nạp
     trước đó; đơn đã đủ thì không hiện QR. */
  var dau = Number(kq.con_lai) || 0;
  if (dau < 1) {
    o.innerHTML = '<div style="color:#067647;font-weight:700">Đơn ' + h(r.ma) + ' đã thu đủ, khách không cần trả thẻ.</div>';
    return;
  }
  o.innerHTML = '<img alt="Mã QR trả thẻ OnePay" data-ddttheqr="1" src="' + h(kq.anh) + '" style="width:220px;height:220px;background:#fff">' +
    '<div style="font-size:13.5px;line-height:1.6;margin:8px 0;color:#344054">Mời khách quét mã bằng camera điện thoại, bấm <b>Thanh toán bằng thẻ</b> rồi nhập thẻ trên trang OnePay.</div>' +
    '<div data-ddtthecho="1" style="font-size:13px;color:#b45309;font-weight:700">Đang chờ khách trả ' + money(dau) + 'đ...</div>' +
    '<div style="font-size:12.5px;color:#475467;margin-top:8px;line-height:1.5;text-align:left">Trả xong máy tự ghi phiếu thu cho Sales, két quầy không cộng khoản này. Thu ngân không cần cà máy POS.</div>';
  /* Chỉ báo "đã trả thẻ" khi máy chủ có giao dịch thẻ MỚI đã ghi nhận (so với lúc mở),
     không suy từ số còn phải thu: số đó còn giảm vì chuyển khoản, tiền mặt (Codex #538 vòng 2). */
  var daCo = ddtTheDaGhi(kq.the, null);
  async function hoi() {
    if (!ddtConMo(ov, lan)) return;
    var t;
    try { t = await api('vagabond.onepay_dat.con_lai', { name: r.name }); } catch (e) { t = null; }
    if (!ddtConMo(ov, lan)) return;
    var moi = t ? ddtTheDaGhi(t.the, daCo) : [];
    if (moi.length) {
      var so = moi.reduce(function (a, g) { return a + (Number(g.so_tien) || 0); }, 0);
      toast('Khách đã trả thẻ ' + money(so) + 'đ cho ' + r.ma, 4200);
      ov.remove();
      go(scrDonDatTruocCt, true);
      return;
    }
    if (t && (Number(t.con_lai) || 0) < 1) {
      toast('Đơn ' + r.ma + ' đã thu đủ qua cách khác, khách không cần trả thẻ.', 4200);
      ov.remove();
      go(scrDonDatTruocCt, true);
      return;
    }
    setTimeout(hoi, DDT_HOI_THE);
  }
  setTimeout(hoi, DDT_HOI_THE);
}

function ddtSheetGiao(r, dsQuay) {
  var quay = ddtQuayNho();
  if (!(dsQuay || []).some(function (q) { return q.ma === quay; })) quay = (dsQuay[0] || {}).ma || '';
  var ov = ddtMoSheet('<div style="font-size:18px;font-weight:700;margin:2px 0 6px">Giao bánh và xuất hoá đơn</div>' +
    '<div style="font-size:14px;color:#475467;line-height:1.6">' + h(r.ma) + ' · ' + h(r.tac_pham) + ' size ' + h(r.kich_co) + '<br>' + h(r.khach) + ' · tổng ' + money(r.tong) + 'đ, đã thu đủ</div>' +
    '<div style="font-size:13.5px;font-weight:700;color:#344054;margin:12px 0 6px">Quầy giao bánh</div><div id="ddtGq"></div>' +
    '<div style="font-size:12.5px;color:#475467;margin:10px 0 12px;line-height:1.5">Hoá đơn ngày hôm nay, phương thức Trả trước, cấn đúng các phiếu thu của đơn. Két quầy không cộng thêm khoản nào.</div>' +
    '<button class="btn" data-ddtgiaook="1" style="margin:0">Giao bánh và xuất hoá đơn</button>' +
    '<button class="btn gh" data-ddtdong="1" style="margin-top:9px">Để sau</button>');
  function ve() { ov.querySelector('#ddtGq').innerHTML = ddtChonQuay(dsQuay, quay); }
  ve();
  ov.addEventListener('click', async function (e) {
    var t = e.target.closest('[data-ddtquay]');
    if (t) { quay = t.getAttribute('data-ddtquay'); ddtNhoQuay(quay); ve(); return; }
    if (e.target.closest('[data-ddtdong]')) { ov.remove(); return; }
    t = e.target.closest('[data-ddtgiaook]');
    if (t) {
      if (!quay) { toast('Chọn quầy giao bánh.', 3000); return; }
      t.disabled = true;
      var ok = await ddtGoi('vagabond.thiet_ke_rieng.giao_banh', { name: r.name, quay: quay }, 'Đã giao bánh ' + r.ma + ' và xuất hoá đơn');
      if (ok) ov.remove(); else t.disabled = false;
    }
  });
}

function ddtSheetHuy(r) {
  var ov = ddtMoSheet('<div style="font-size:18px;font-weight:700;margin:2px 0 6px">Huỷ đơn ' + h(r.ma) + '</div>' +
    '<div style="font-size:13.5px;color:#475467;line-height:1.5">Chỉ huỷ được đơn chưa nhận đồng cọc nào. Đơn đã có tiền phải lập phiếu hoàn tiền.</div>' +
    '<div style="font-size:13.5px;font-weight:700;color:#344054;margin:12px 0 6px">Lý do (bắt buộc)</div>' +
    '<textarea class="nt" id="ddtLyDo" rows="2" maxlength="300" placeholder="Ví dụ: khách đổi ý, không chuyển cọc"></textarea>' +
    '<button class="btn" data-ddthuyok="1" style="margin:12px 0 0;background:#fff;border:2px solid #d92d20;color:#d92d20">Huỷ đơn</button>' +
    '<button class="btn gh" data-ddtdong="1" style="margin-top:9px">Không huỷ</button>');
  ov.addEventListener('click', async function (e) {
    if (e.target.closest('[data-ddtdong]')) { ov.remove(); return; }
    var t = e.target.closest('[data-ddthuyok]');
    if (!t) return;
    var lyDo = ov.querySelector('#ddtLyDo').value.replace(/\s+/g, ' ').trim();
    if (lyDo.length < 5) { toast('Ghi lý do huỷ.', 3000); return; }
    t.disabled = true;
    var ok = await ddtGoi('vagabond.thiet_ke_rieng.huy', { name: r.name, ly_do: lyDo }, 'Đã huỷ đơn ' + r.ma);
    if (ok) ov.remove(); else t.disabled = false;
  });
}

/* Nút chính của màn chi tiết, một nút to dính đáy theo trạng thái (2b.8). */
function ddtNutChinh(r) {
  if (r.trang_thai === 'da_giao' || r.trang_thai === 'da_huy') return '';
  var nhap = (r.phieu || []).some(function (p) { return p.docstatus === 0; });
  if (r.con_lai > 0) return '<button class="btn" id="ddtChinh" data-ddtthu="1" style="margin:0">Thu phần còn lại ' + money(r.con_lai) + 'đ</button>';
  if (nhap) return '<button class="btn" id="ddtChinh" disabled data-ddtcho="1" style="margin:0">Chờ kế toán ghi sổ phiếu chuyển khoản</button>';
  return '<button class="btn" id="ddtChinh" data-ddtgiao="1" style="margin:0">Giao bánh và xuất hoá đơn</button>';
}

async function scrDonDatTruocCt() {
  var tieuDe = 'Chi tiết đơn đặt trước';
  if (!coQuyenDdt() || !ddtMo) { go(scrDonDatTruoc, true); return; }
  frame(tieuDe, '<div class="emp"><div class="e1">⏳</div><div>Đang đọc đơn...</div></div>');
  var r;
  try { r = await api('vagabond.thiet_ke_rieng.xem', { name: ddtMo }); }
  catch (e) { frame(tieuDe, '<div class="emp"><div class="e1">⚠️</div><div>' + h(errMsg(e)) + ' Bấm quay lại rồi mở lại đơn.</div></div>'); return; }
  var dsQuay = r.quay || [], keToan = !!r.la_ke_toan;
  var html = '<div class="card" data-ddtct="' + h(r.name) + '" style="padding:12px 13px">' +
    '<div style="display:flex;justify-content:space-between;align-items:baseline;gap:8px"><b style="font-size:18px">' + h(r.ma) + '</b>' + ddtChip(r) + '</div>' +
    '<div style="display:flex;align-items:center;gap:10px;margin-top:6px">' + anhMon(r.anh) +
    '<div style="font-size:15px;font-weight:700;flex:1;min-width:0">' + h(r.tac_pham) + (r.kich_co ? ' · size ' + h(r.kich_co) : '') + '</div></div>' +
    '<div style="font-size:13.5px;color:#475467;margin-top:2px">' + h(ddtNhanNgay(r.ngay, today())) + (r.gio ? ' lúc ' + h(r.gio) : '') + ' · ' + h(r.diem_nhan || '') + '</div>' +
    '<div style="font-size:13.5px;margin-top:2px">' + h(r.khach) + ' · <a href="tel:' + h(String(r.sdt || '').replace(/[^0-9+]/g, '')) + '">' + h(r.sdt) + '</a></div>' +
    '<div style="display:grid;grid-template-columns:1fr 1fr 1fr;gap:6px;margin-top:10px;font-size:12.5px;color:#475467">' +
    '<div>Tổng (gồm VAT)<br><b style="font-size:15px;color:#101828">' + money(r.tong) + 'đ</b></div>' +
    '<div>Cọc 50%<br><b style="font-size:15px;color:#101828">' + money(r.coc) + 'đ</b></div>' +
    '<div>Còn phải thu<br><b data-ddtconlai="1" style="font-size:15px;color:' + (r.con_lai > 0 ? '#b45309' : '#15803d') + '">' + money(r.con_lai) + 'đ</b></div></div></div>';
  html += '<div class="card" style="padding:12px 13px"><div style="font-size:13.5px;font-weight:700;margin-bottom:4px">Phiếu thu của đơn</div>' +
    ((r.phieu || []).length ? (r.phieu || []).map(function (p, i) {
      var cho = p.docstatus === 0;
      return '<div data-ddtpe="' + h(p.name) + '" style="display:flex;justify-content:space-between;align-items:center;gap:8px;padding:8px 0;border-top:1px solid #eef0f3;font-size:13.5px">' +
        '<span>' + h(p.pt || '') + ' · ' + h(ddtDdMm(p.ngay)) + '<br><span style="color:' + (cho ? '#0369a1' : '#15803d') + ';font-size:12.5px">' +
        (cho ? 'Chờ kế toán đính giấy báo Có và ghi sổ' : 'Đã ghi sổ') + ' · ' + h(p.name) + '</span></span>' +
        '<span style="text-align:right"><b>' + money(p.so_tien) + 'đ</b>' + (cho && keToan ? '<br><label class="btn gh" style="margin:4px 0 0;min-height:40px;padding:6px 10px;font-size:12.5px;display:inline-block">Đính và ghi sổ<input type="file" accept="image/*,application/pdf" data-ddtghiso="' + i + '" style="display:none"></label>' : '') + '</span></div>';
    }).join('') : '<div style="font-size:13px;color:#475467">Chưa có đồng nào. Khách chuyển cọc theo mã ' + h(r.ma) + ', máy tự nhận.</div>') + '</div>';
  /* Bảng kê dài (ghi chú khách gõ tới 500 ký tự) thu về đếm dòng, bấm mới mở (2b.17). */
  var bk = (r.bang_ke || []).filter(Boolean);
  html += '<details class="card" style="padding:12px 13px"><summary style="min-height:44px;display:flex;align-items:center;font-size:13.5px;font-weight:700;cursor:pointer">📝 Bảng kê ' + bk.length + ' dòng (in kèm hoá đơn)</summary>' +
    '<div style="font-size:13.5px;line-height:1.6;white-space:pre-line;color:#344054">' + bk.map(function (x) { return h(x); }).join('\n') + '</div></details>';
  if (r.hoa_don) html += '<div class="card" style="padding:12px 13px;font-size:13.5px">Hoá đơn ngày giao: <b>' + h(r.hoa_don) + '</b></div>';
  if (r.trang_thai === 'cho_coc') html += '<button class="btn gh" data-ddthuy="1" style="margin:4px 14px 18px;width:calc(100% - 28px);border:1.5px solid #f04438;color:#d92d20">Huỷ đơn chưa cọc</button>';
  var than = frame(tieuDe, html, { footer: ddtNutChinh(r) });
  var chinh = document.getElementById('ddtChinh');
  if (chinh) chinh.onclick = function () {
    if (chinh.hasAttribute('data-ddtthu')) ddtSheetThu(r, dsQuay);
    else if (chinh.hasAttribute('data-ddtgiao')) ddtSheetGiao(r, dsQuay);
  };
  than.addEventListener('click', function (e) {
    if (e.target.closest('[data-ddthuy]')) ddtSheetHuy(r);
  });
  than.querySelectorAll('[data-ddtghiso]').forEach(function (inp) {
    inp.addEventListener('change', async function () {
      var p = r.phieu[+inp.getAttribute('data-ddtghiso')];
      var anh = await ddtDocAnh(inp.files && inp.files[0]);
      if (!anh) { toast('Chưa đọc được tệp. Chọn lại ảnh hoặc PDF giấy báo Có.', 4000); return; }
      await ddtGoi('vagabond.thiet_ke_rieng.ghi_so_phieu', { name: r.name, phieu: p.name, anh: JSON.stringify([anh]) }, 'Đã ghi sổ phiếu ' + p.name);
    });
  });
}

/* ---------- v745 Quản lý đơn hàng đặt trước (Sổ đơn của điểm bán) ----------

   Anh Việt 08/12/2026: đơn lên cho ngày nào thì nằm trong danh sách đơn của
   điểm bán cho ngày đó, kể cả ngày tương lai và mọi nguồn (chat, web, Pancake,
   bánh thiết kế riêng, sỉ, web tại quầy). Ô nằm ngay dưới Chat tư vấn khách.

   Màn CHỈ ĐỂ XEM: máy chủ (so_don.danh_sach) gộp nguồn và suy điểm bán; màn
   lọc bằng ba hàng chip và mở đúng màn gốc để xử lý. Không có nút sửa đơn ở
   đây để không sinh nơi sửa thứ hai. */
var SDD_QUYEN = ['Sales User', 'Sales Manager', 'System Manager', 'VGB - Quản lý cửa hàng',
  'Accounts User', 'Accounts Manager', 'Giám đốc'];
function coQuyenSdd() { return SDD_QUYEN.some(function (v) { return hasRole(v); }); }

var sdd = { diem: null, nguon: '', tt: '', yc: '', ngay: '', tim: '', tu: '', den: '', kq: null };
/* Màu chip trạng thái theo bảng chung 2b.3: vàng chờ, xanh dương đang, đỏ cần xử,
   xanh lá xong, xám huỷ. Màu luôn đi kèm chữ. */
var SDD_MAU = {
  cho_tt: { ic: '⏳', nen: '#fef3c7', chu: '#92400e', mau: '#b45309' },
  cho_giao: { ic: '📦', nen: '#e0f2fe', chu: '#075985', mau: '#0369a1' },
  can_xu: { ic: '⚠️', nen: '#fee2e2', chu: '#991b1b', mau: '#b42318' },
  da_giao: { ic: '✅', nen: '#dcfce7', chu: '#166534', mau: '#15803d' },
  da_huy: { ic: '✕', nen: '#e5e7eb', chu: '#374151', mau: '#667085' },
};
var SDD_THU = ['Chủ Nhật', 'Thứ Hai', 'Thứ Ba', 'Thứ Tư', 'Thứ Năm', 'Thứ Sáu', 'Thứ Bảy'];
var SDD_CHUA_RO = '_chua_ro';

/* Nhớ điểm đang xem theo máy (2b.9). */
function sddDiemNho() { try { return localStorage.getItem('vgb_sdd_diem'); } catch (e) { return null; } }
function sddNhoDiem(v) { try { localStorage.setItem('vgb_sdd_diem', v || ''); } catch (e) { } }

/* THUẦN: nhãn đầu nhóm ngày, ví dụ "HÔM NAY · THỨ BA 08/12". */
function sddNhanNgay(ngay, homNay) {
  var p = String(ngay || '').split('-'), q = String(homNay || '').split('-');
  if (p.length !== 3) return 'CHƯA CÓ NGÀY';
  var d = Date.UTC(+p[0], +p[1] - 1, +p[2]), n = Date.UTC(+q[0], (+q[1] || 1) - 1, +q[2] || 1);
  var lech = Math.round((d - n) / 86400000);
  var dau = lech === 0 ? 'Hôm nay · ' : lech === 1 ? 'Ngày mai · ' : lech < 0 ? 'Đã qua · ' : '';
  return (dau + SDD_THU[new Date(d).getUTCDay()] + ' ' + p[2] + '/' + p[1]).toUpperCase();
}
/* THUẦN: dòng có thuộc chip điểm đang chọn không. '' là mọi điểm. */
function sddDungDiem(r, diem) {
  if (!diem) return true;
  if (diem === SDD_CHUA_RO) return !r.diem;
  return r.diem === diem;
}
function sddKhop(r, q) {
  var t = String(q || '').trim();
  if (!t) return true;
  var so = t.replace(/[^0-9]/g, '');
  if (so.length >= 3 && so.length === t.replace(/[\s.+-]/g, '').length) {
    return String(r.sdt || '').replace(/[^0-9]/g, '').indexOf(so) >= 0 || String(r.ma || '').indexOf(so) >= 0;
  }
  return vgbKhop([r.ma, r.khach, r.dia_chi].concat((r.mon || []).map(function (m) { return m.ten; })), t);
}
/* THUẦN: tổng số bánh theo món của các dòng (bỏ đơn huỷ), nhiều trước. */
function sddTongMon(rows) {
  var dem = {}, ra = [];
  (rows || []).forEach(function (r) {
    if (r.tt === 'da_huy') return;
    (r.mon || []).forEach(function (m) {
      var k = m.ma || m.ten;
      if (!k) return;
      if (!dem[k]) { dem[k] = { ma: m.ma, ten: m.ten, sl: 0, anh: '' }; ra.push(dem[k]); }
      dem[k].sl += Number(m.sl) || 0;
    });
  });
  return ra.sort(function (a, b) { return b.sl - a.sl || String(a.ten).localeCompare(String(b.ten)); });
}
function sddChipTt(r) {
  var m = SDD_MAU[r.tt] || SDD_MAU.cho_giao;
  return '<span style="background:' + m.nen + ';color:' + m.chu + ';border-radius:999px;padding:3px 9px;font-size:13px;font-weight:700;white-space:nowrap">' +
    m.ic + ' ' + h(dsNhanGon(r.nhan_tt || '')) + '</span>';
}
/* v964 (anh Việt 22/12/2026): đơn đã thành đơn đặt trước ERP và đã lên yêu cầu sản xuất chưa. */
var SDD_YC = [
  { k: 'loi', ten: 'Chưa vào ERP', ic: '⚠️', nen: '#fee2e2', chu: '#991b1b' },
  { k: 'doi', ten: 'Đổi sau YCSX', ic: '🔁', nen: '#fee2e2', chu: '#991b1b' },
  { k: 'chua', ten: 'Chưa lên YCSX', ic: '⏳', nen: '#fef3c7', chu: '#92400e' },
  { k: 'mot_phan', ten: 'Lên một phần', ic: '⏳', nen: '#fef3c7', chu: '#92400e' },
  { k: 'du', ten: 'Đã lên YCSX', ic: '✅', nen: '#dcfce7', chu: '#166534' }
];
/* THUẦN: khoá tình trạng của một dòng. Đơn đã giao không còn việc với bếp; đơn huỷ chỉ hiện khi
   từng lên YCSX (bếp cần biết để bớt). */
function sddYcKhoa(r) {
  if (r.erp_loi) return 'loi';
  if (r.tt === 'da_giao') return '';
  if (r.tt === 'da_huy') return r.ycsx === 'doi' ? 'doi' : '';
  return r.ycsx || '';
}
function sddYcTen(r, x) { return x.k === 'doi' && r.tt === 'da_huy' ? 'Huỷ sau YCSX' : x.ten; }
function sddYcChip(r) {
  var k = sddYcKhoa(r), x = SDD_YC.filter(function (y) { return y.k === k; })[0];
  return x ? '<span data-sddyc="' + k + '" style="background:' + x.nen + ';color:' + x.chu + ';border-radius:999px;padding:3px 9px;font-size:13px;font-weight:700;white-space:nowrap">' +
    x.ic + ' ' + sddYcTen(r, x) + '</span>' : '';
}
/* Khối ĐƠN ĐẶT TRƯỚC ERP ở chi tiết đơn. */
function sddKhoiErp(r) {
  var yc = sddYcKhoa(r);
  if (!r.so && !r.erp_loi) return '';
  return sddKhoi('ĐƠN ĐẶT TRƯỚC ERP',
    (r.so ? sddDongXem('Số đơn ERP', '<b>' + h(r.so) + '</b>') : '') +
    (r.erp_loi ? sddDongXem('Chưa vào ERP', '<span style="color:#b42318">' + h(r.erp_loi) + '</span>') : '') +
    (yc && yc !== 'loi' ? sddDongXem('Yêu cầu sản xuất', sddYcChip(r) + ((r.ycsx_phieu || []).length ? '<div style="margin-top:4px">' + r.ycsx_phieu.map(h).join(', ') + '</div>' : '')) : '') +
    (yc === 'doi' ? '<div style="font-size:13.5px;color:#475467;padding:8px 0;line-height:1.5">Đơn đổi món, số lượng, ngày nhận hoặc huỷ sau khi đã gửi bếp. Báo bếp rồi bấm nút dưới.</div>' +
      '<button type="button" class="btn gh" data-sddbao="' + h(r.so) + '" style="margin:0;width:100%;min-height:48px">Đã báo bếp</button>' : ''));
}
/* xong: việc làm sau khi ghi. Bảng xem đơn thì đóng rồi về danh sách, màn Đơn đặt bánh thì đọc lại khối này. */
function sddGanErp(ov, xong) {
  var b = ov.querySelector('[data-sddbao]');
  if (b) b.onclick = async function () {
    b.disabled = true;
    try { await api('vagabond.don_ve_erp.da_bao_bep', { so: b.getAttribute('data-sddbao') }); toast('Đã ghi: bếp đã được báo.'); if (xong) return await xong(); ov.remove(); go(scrSoDonDatTruoc, true); }
    catch (e) { b.disabled = false; toast(errMsg(e), 5000); }
  };
}
function sddMonChu(r) {
  var ds = r.mon || [];
  if (!ds.length) return 'Chưa có món';
  var ra = ds.slice(0, 3).map(function (m) { return h(m.ten) + ' x' + (Number(m.sl) || 0); }).join(', ');
  return ra + (ds.length > 3 ? ' và ' + (ds.length - 3) + ' món nữa' : '');
}
function sddTenDiem(kq, ma) {
  var d = (kq.cac_diem || []).filter(function (x) { return x.ma === ma; })[0];
  return d ? d.ten : '';
}
/* THUẦN: giờ bắt đầu to, giờ kết thúc nhỏ ở cột giờ ("13h - 15h" thành 13h / 15h). */
function sddGioCot(g) {
  var p = String(g || '').split(/\s*-\s*/);
  if (!g) return '<b style="font-size:14px">Chưa có giờ</b>';
  return '<b style="font-size:17px">' + h(p[0]) + '</b>' + (p.length > 1 && p[1] ? '<span>' + h(p[1]) + '</span>' : '');
}
/* v821 thẻ đơn kiểu A (anh Việt chọn 15/12/2026): cột giờ bên trái tô màu trạng thái
   (màu kèm biểu tượng, chữ trạng thái ở góc phải), bên phải khách, ảnh món, món, lời chúc,
   nơi giao hoặc tự lấy, tiền thu, nguồn và mã đơn. */
function sddThe(r, kq) {
  var m = SDD_MAU[r.tt] || SDD_MAU.cho_giao;
  var noi = r.tu_lay ? '🏬 Tự lấy' + (r.diem ? ' tại ' + h(sddTenDiem(kq, r.diem)) : '')
    : '🛵 ' + (r.dia_chi ? h(String(r.dia_chi).slice(0, 60)) : 'Giao tận nơi');
  return '<div class="card" data-sddthe="' + h(r.khoa) + '" role="button" tabindex="0" data-phim="1" style="padding:0;cursor:pointer;min-height:44px;display:flex;flex-direction:row;overflow:hidden">' +
    '<div style="flex:none;width:68px;background:' + m.nen + ';color:' + m.chu + ';display:flex;flex-direction:column;align-items:center;justify-content:center;gap:1px;font-size:13px;padding:10px 4px;text-align:center;line-height:1.15">' +
    sddGioCot(r.gio) + '<span aria-hidden="true" style="margin-top:4px">' + m.ic + '</span></div>' +
    '<div style="flex:1;min-width:0;padding:10px 12px">' +
    '<div style="display:flex;justify-content:space-between;align-items:flex-start;gap:6px">' +
    '<span style="font-size:15.5px;font-weight:800;color:#0b2a33;min-width:0;overflow-wrap:anywhere">' + h(r.khach || 'Khách') + '</span>' +
    '<span style="font-size:13px;font-weight:700;color:' + m.chu + ';white-space:nowrap">' + h(dsNhanGon(r.nhan_tt || '')) + '</span></div>' +
    /* Ảnh món (2b.4, Codex #783): có tên món thì có ảnh, thiếu ảnh giữ ô 🍰. */
    '<div style="display:flex;flex-direction:row;align-items:center;gap:9px;margin-top:5px">' + anhMon(r.anh) +
    '<div style="flex:1;min-width:0"><div style="font-size:14px;color:#1d2939">' + sddMonChu(r) + '</div>' +
    (r.loi_chuc ? '<div style="font-size:13.5px;margin-top:3px;color:#6d28d9;overflow-wrap:anywhere">✍️ ' + h(r.loi_chuc) + '</div>' : '') +
    '</div></div>' +
    '<div style="font-size:13px;color:#475467;margin-top:5px;display:flex;flex-wrap:wrap;gap:4px 10px">' +
    '<span style="overflow-wrap:anywhere">' + noi + '</span>' +
    (Number(r.thu) > 0 ? '<b style="color:#344054">💵 Thu ' + money(r.thu) + 'đ</b>' : '') +
    (!r.diem ? '<b style="color:#b45309">Chưa rõ điểm</b>' : '') + sddYcChip(r) +
    '<span style="color:#667085">' + h(r.nhan_nguon) + ' · ' + h(r.ma) + '</span></div>' +
    '</div></div>';
}
/* #793 (Bán hàng trực tiếp): đơn CÒN PHẢI LÀM là chờ thanh toán, chờ giao, cần xử
   lý (kể cả đơn tạm dừng vì lỗi: vẫn giữ bánh). Đã giao và đã huỷ chỉ nằm trong
   tổng của kỳ, không vào số cần làm, không vào lượng cần chuẩn bị, không vào tiền
   cần thu. Trước đây 24 đơn gồm 16 đã giao vẫn ghi "24 đơn cần làm". */
var SDD_CON_LAM = { cho_tt: 1, cho_giao: 1, can_xu: 1 };
function sddConLam(rows) { return (rows || []).filter(function (r) { return !!SDD_CON_LAM[r.tt]; }); }
/* THUẦN: phạm vi đang xem bằng chữ (ngày, điểm, nguồn), để số tổng và câu rỗng nói rõ đang đếm trong đâu. */
function sddPhamVi(kq) {
  var ngay = sdd.tu ? 'ngày ' + String(sdd.tu).slice(8, 10) + '/' + String(sdd.tu).slice(5, 7)
    : ((sddKhoangNgay().filter(function (x) { return x.k === sdd.ngay; })[0] || { ten: 'mọi ngày tới' }).ten);
  var p = [String(ngay).charAt(0).toLowerCase() + String(ngay).slice(1)];
  if (sdd.diem === SDD_CHUA_RO) p.push('chưa rõ điểm');
  else if (sdd.diem) p.push(sddTenDiem(kq, sdd.diem) || sdd.diem);
  else p.push('mọi điểm');
  if (sdd.nguon) p.push(((kq.nguon || []).filter(function (n) { return n.k === sdd.nguon; })[0] || { ten: sdd.nguon }).ten);
  return p.join(', ');
}
function sddChuanBi(rows) {
  var mon = sddTongMon(sddConLam(rows));
  if (!mon.length) return '';
  var dau = mon.slice(0, 4).map(function (m) {
    return '<div style="display:flex;justify-content:space-between;gap:8px;font-size:14px;padding:3px 0"><span>' + h(m.ten) + '</span><b>' + m.sl + '</b></div>';
  }).join('');
  return '<div class="card" style="padding:12px 13px">' +
    '<div style="font-size:12.5px;color:#475467;letter-spacing:.3px;font-weight:700">CẦN CHUẨN BỊ (ĐƠN CHƯA GIAO)</div>' + dau +
    (mon.length > 4 ? '<button class="btn gh" data-sddmon="1" style="margin:6px 0 0;min-height:44px;width:100%">Xem đủ ' + mon.length + ' món</button>' : '') +
    '</div>';
}
/* Thẻ tóm tắt đầu màn (2b.6): số đơn theo trạng thái của phần đang lọc điểm,
   nguồn, ngày; bấm số là lọc trạng thái đó. */
function sddTomTat(rows, kq, soTre) {
  var con = sddConLam(rows);
  var giao = rows.filter(function (r) { return r.tt === 'da_giao'; }).length, huy = rows.filter(function (r) { return r.tt === 'da_huy'; }).length;
  var o = (kq.tt || []).filter(function (t) { return t.k !== 'da_huy'; }).map(function (t) {
    var m = SDD_MAU[t.k], n = rows.filter(function (r) { return r.tt === t.k; }).length, chon = sdd.tt === t.k;
    /* Không dùng lớp btn: giao diện mới cho .btn chiếm trọn hàng, lưới hai cột thành một cột. */
    return '<button type="button" data-sddso="' + h(t.k) + '" style="margin:0;min-height:44px;padding:8px 10px;text-align:left;display:block;width:100%;min-width:0;' +
      'border-radius:11px;background:#fff;cursor:pointer;font:inherit;border:' + (chon ? '2px solid ' + m.mau : '1.5px solid #d7dce5') + '"><div style="font-size:13px;color:#475467">' + m.ic + ' ' + h(t.ten) + '</div>' +
      '<div style="font-size:17px;font-weight:800;color:' + (n ? m.mau : '#667085') + '">' + n + ' đơn</div></button>';
  }).join('');
  var thu = sddTongThu(con);
  return (soTre ? '<button type="button" data-sddtre="1" style="display:block;width:calc(100% - 28px);margin:6px 14px;min-height:48px;padding:10px 13px;' +
      'border-radius:12px;border:1.5px solid #fda29b;background:#fef3f2;color:#b42318;font:inherit;font-size:14.5px;font-weight:700;text-align:left;cursor:pointer">' +
      '⚠️ ' + soTre + ' đơn trễ giao: đã qua ngày nhận mà chưa giao xong. Bấm để xem.</button>' : '') +
    '<div class="card" style="padding:12px 13px">' +
    '<div data-sddcon style="font-size:21px;font-weight:800;margin:0">' + con.length + ' đơn còn phải làm' +
    (sdd.diem && sdd.diem !== SDD_CHUA_RO ? ' · ' + h(sddTenDiem(kq, sdd.diem)) : '') + '</div>' +
    '<div data-sddphamvi style="font-size:13px;color:#475467;margin:2px 0 8px;line-height:1.5">Tổng ' + h(sddPhamVi(kq)) + ': ' + rows.length + ' đơn' +
    (giao ? ' · ' + giao + ' đã giao' : '') + (huy ? ' · ' + huy + ' đã huỷ' : '') + '</div>' +
    '<div style="display:grid;grid-template-columns:1fr 1fr;gap:7px">' + o + '</div>' +
    (thu ? '<div style="font-size:14px;color:#344054;margin-top:8px">💵 Cần thu khi giao: <b>' + money(thu) + 'đ</b></div>' : '') + '</div>';
}
function sddVeDs(rows, kq) {
  var ds = rows.filter(function (r) { return sddKhop(r, sdd.tim); });
  if (!ds.length) {
    var coLoc = sdd.tim || sdd.tt || sdd.nguon || sdd.ngay || sdd.diem || sdd.yc;
    return '<div class="card"><div class="emp" style="padding:24px"><div class="e1">📒</div><div>' +
      (coLoc ? 'Không có đơn nào khớp bộ lọc trong ' + h(sddPhamVi(kq)) + (sdd.tt ? ', trạng thái ' + h(((kq.tt || []).filter(function (t) { return t.k === sdd.tt; })[0] || { ten: sdd.tt }).ten) : '') +
        (sdd.tim ? ', tìm "' + h(sdd.tim) + '"' : '') + '. Bấm Mọi điểm, Mọi nguồn, Tất cả hoặc Mọi ngày để xem hết.' :
        'Chưa có đơn nào trong khoảng ngày này. Đơn lên từ Chat tư vấn khách, trang đặt bánh, Pancake, bánh thiết kế riêng và đơn sỉ đều hiện ở đây theo ngày nhận.') +
      '</div></div></div>';
  }
  var html = '', cu = '';
  ds.forEach(function (r) {
    if (r.ngay !== cu) {
      cu = r.ngay;
      var trongNgay = ds.filter(function (x) { return x.ngay === cu; });
      var n = trongNgay.filter(function (x) { return x.tt !== 'da_huy'; }).length, thu = sddTongThu(trongNgay);
      html += '<div style="font-size:13px;font-weight:700;color:#475467;margin:14px 16px 2px;letter-spacing:.3px">' +
        h(sddNhanNgay(r.ngay, kq.hom_nay)) + ' · ' + n + ' đơn' + (thu ? ' · 💵 ' + money(thu) + 'đ' : '') + '</div>';
    }
    html += sddThe(r, kq);
  });
  return html;
}
function sddKhoangNgay() {
  return [{ k: 'hom_nay', ten: 'Hôm nay' }, { k: 'ngay_mai', ten: 'Ngày mai' }, { k: '7_ngay', ten: '7 ngày tới' },
    { k: 'tre_giao', ten: 'Trễ giao', ic: '⚠️' }];
}
/* THUẦN: dòng thuộc chip ngày k. "Trễ giao" (như thẻ của Pancake) đọc cờ tre của máy chủ
   (so_don_thuan.tre_giao, một nguồn): đã qua ngày nhận mà chưa giao xong. */
function sddTrongNgay(r, k, homNay) {
  if (k === 'tre_giao') return !!r.tre;
  return dsTrongKhoangToi(r.ngay, k, homNay);
}
function sddDemNgay(rows, homNay) {
  var dem = { tat_ca: rows.filter(function (r) { return String(r.ngay) >= String(homNay); }).length };
  sddKhoangNgay().forEach(function (x) { dem[x.k] = rows.filter(function (r) { return sddTrongNgay(r, x.k, homNay); }).length; });
  return dem;
}
/* THUẦN: tổng tiền cần thu khi giao (một nguồn: r.thu do máy chủ chốt ở chot_thu). */
function sddTongThu(rows) {
  return rows.reduce(function (s, r) { return s + (Number(r.thu) > 0 ? Number(r.thu) : 0); }, 0);
}

async function scrSoDonDatTruoc() {
  var tieuDe = 'Quản lý đơn hàng đặt trước';
  if (!coQuyenSdd()) {
    frame(tieuDe, '<div class="emp"><div class="e1">🔒</div><div>Màn này mở cho Sales, quản lý cửa hàng, kế toán và giám đốc. Báo quản trị hệ thống nếu cần mở.</div></div>');
    return;
  }
  frame(tieuDe, '<div class="emp"><div class="e1">⏳</div><div>Đang đọc đơn của mọi nguồn...</div></div>');
  var conMan = vgbManNay(scrSoDonDatTruoc);
  var kq;
  try { kq = await api('vagabond.so_don.danh_sach', { tu: sdd.tu, den: sdd.den }); }
  catch (e) {
    if (!conMan()) return;
    frame(tieuDe, '<div class="emp"><div class="e1">⚠️</div><div>' + h(errMsg(e)) + '</div>' +
      '<button class="btn" id="sddLai" style="margin-top:12px;min-height:44px">Thử lại</button></div>');
    var nl = document.getElementById('sddLai'); if (nl) nl.onclick = function () { go(scrSoDonDatTruoc, true); };
    return;
  }
  if (!conMan()) return;
  sdd.kq = kq;
  if (sdd.diem === null) {
    var nho = sddDiemNho();
    sdd.diem = nho !== null ? nho : (kq.diem_cua_toi || '');
  }
  var goc = kq.rows || [], homNay = kq.hom_nay, ngayLe = sdd.tu && sdd.tu === sdd.den;
  /* Mặc định "Mọi ngày tới" chỉ hiện từ hôm nay trở đi; đơn trễ hiện ở dòng báo đỏ và chip Trễ giao.
     Lọc ngay từ đầu để mọi số trên chip điểm, nguồn, trạng thái khớp danh sách (2b.3). */
  var theoNgay = goc.filter(function (r) {
    if (ngayLe) return true;
    return sdd.ngay ? sddTrongNgay(r, sdd.ngay, homNay) : String(r.ngay) >= String(homNay);
  });
  var theoDiem = theoNgay.filter(function (r) { return sddDungDiem(r, sdd.diem); });
  var theoNguon = theoDiem.filter(function (r) { return !sdd.nguon || r.nguon === sdd.nguon; });
  var locTt = theoNguon;
  /* v964: hàng chip Yêu cầu sản xuất chỉ có khi công tắc Mọi đơn thành đơn đặt trước ERP bật. */
  if (!kq.don_ve_erp) sdd.yc = '';
  var theoTt = theoNguon.filter(function (r) { return !sdd.tt || r.tt === sdd.tt; });
  var loc = theoTt.filter(function (r) { return !sdd.yc || sddYcKhoa(r) === sdd.yc; });
  var demDiem = dsDemTheo(theoNgay, function (r) { return r.diem || SDD_CHUA_RO; });
  var dsDiem = (kq.cac_diem || []).map(function (d) { return { k: d.ma, ten: dsNhanGon(d.ten), ic: '📍' }; });
  dsDiem.push({ k: SDD_CHUA_RO, ten: 'Chưa rõ điểm', ic: '❓' });
  var dsNgay = sddKhoangNgay();
  /* Màu chip ngày không dùng màu vàng: giao diện mới tô mọi nút màu vàng thành chip "chờ",
     chip đang chọn trông như chưa chọn. Số của "Mọi ngày tới" chỉ đếm từ hôm nay, khớp danh sách. */
  var goDiem = goc.filter(function (r) { return sddDungDiem(r, sdd.diem); });
  var demNgay = sddDemNgay(goDiem, homNay);
  if (ngayLe) demNgay.tat_ca = goDiem.length;
  /* v819: "Chọn một ngày" là chip cuối hàng ngày (trước là nút to chiếm cả hàng). */
  var chipNgay = posChipNut('id="sddChonNgay" data-sddngay="1"', '📅 ' + (ngayLe ? 'Ngày ' + h(String(sdd.tu).slice(8, 10) + '/' + String(sdd.tu).slice(5, 7)) : 'Chọn ngày'),
    !!ngayLe, false, '#0d9488');
  var cc = {
    ma: 'sdd', cuon: 1,
    ho: [
      { k: 'diem', chon: sdd.diem, tatCa: 'Mọi điểm', dem: demDiem, ds: dsDiem, mau: '#0B7C93' },
      { k: 'ngay', chon: ngayLe ? 'mot_ngay' : sdd.ngay, tatCa: ngayLe ? 'Mọi ngày' : 'Mọi ngày tới', mau: '#0d9488',
        dem: demNgay, ds: dsNgay, them: chipNgay },
      { k: 'nguon', chon: sdd.nguon, tatCa: 'Mọi nguồn', dem: dsDemTheo(theoDiem, function (r) { return r.nguon; }),
        ds: (kq.nguon || []).map(function (x) { return { k: x.k, ten: x.ten }; }) },
      { k: 'tt', chon: sdd.tt, tatCa: 'Tất cả', dem: dsDemTheo(theoNguon, function (r) { return r.tt; }), hienDu: false,
        ds: (kq.tt || []).map(function (x) { return { k: x.k, ten: x.ten, ic: (SDD_MAU[x.k] || {}).ic }; }) }
    ].concat(kq.don_ve_erp ? [{ k: 'yc', chon: sdd.yc, tatCa: 'Mọi YCSX', dem: dsDemTheo(theoTt, sddYcKhoa),
      ds: SDD_YC.map(function (x) { return { k: x.k, ten: x.ten, ic: x.ic }; }) }] : []),
    tim: { gt: sdd.tim, goiY: '🔎 Tìm khách, mã đơn, món' },
  };
  var nutNgay = '<input type="date" id="sddNgayO" aria-label="Chọn một ngày nhận" style="position:absolute;opacity:0;width:1px;height:1px;pointer-events:none" value="' + h(sdd.tu || homNay) + '">';
  var an = (kq.an || []).length ? '<div style="font-size:13px;color:#b45309;margin:4px 16px">Chưa đọc được: ' +
    kq.an.map(function (x) { return h((kq.nguon || []).filter(function (n) { return n.k === x.nguon; }).map(function (n) { return n.ten; })[0] || x.nguon) + ' (' + h(x.ly_do) + ')'; }).join(', ') + '</div>' : '';
  /* v965: sổ đơn ERP bật thì Sales lên đơn ngay ở đây, thay Pancake POS. */
  var lenDon = kq.len_don ? '<div style="padding:8px 14px 2px"><button class="btn" id="sddLenDon" style="margin:0;width:100%;min-height:48px">+ Lên đơn</button></div>' : '';
  var html = lenDon + dsCongCu(cc) + nutNgay + an + sddTomTat(locTt, kq, ngayLe || sdd.ngay === 'tre_giao' ? 0 : goDiem.filter(function (r) { return r.tre && (!sdd.nguon || r.nguon === sdd.nguon); }).length) + sddChuanBi(loc) + '<div id="sddDs">' + sddVeDs(loc, kq) + '</div>' +
    '<div style="font-size:13px;color:#344054;margin:10px 16px 18px;line-height:1.5">Đơn web giao tận nơi tính cho ' +
    (kq.diem_giao_web ? h(sddTenDiem(kq, kq.diem_giao_web) || kq.diem_giao_web) : 'điểm chưa chọn (vào chip Chưa rõ điểm)') +
    '. Đơn Pancake lên tay hiện điểm khi Sales gán điểm pickup hoặc ghi cửa hàng trong ghi chú. Bấm một đơn để xem và mở màn xử lý.</div>';
  if (!conMan()) return;
  var than = frame(tieuDe, html, kq.sua_cai_dat ? { action: '⚙️', onAction: sddCaiDat } : {});
  dsCongCuNoi(than, cc, function (ho, k) {
    if (ho === 'diem') { sdd.diem = k || ''; sddNhoDiem(sdd.diem); }
    else if (ho === 'ngay') { sdd.ngay = k || ''; if (sdd.tu) { sdd.tu = ''; sdd.den = ''; } }
    else if (ho === 'nguon') sdd.nguon = k || '';
    else if (ho === 'tt') sdd.tt = k || '';
    else if (ho === 'yc') sdd.yc = k || '';
    else if (ho === 'tim') sdd.tim = k;
    go(scrSoDonDatTruoc, true);
  });
  var oNgay = document.getElementById('sddNgayO');
  if (oNgay) oNgay.onchange = function () { if (oNgay.value) { sdd.tu = sdd.den = oNgay.value; sdd.ngay = ''; go(scrSoDonDatTruoc, true); } };
  than.addEventListener('click', function (e) {
    if (e.target.closest('#sddLenDon')) { ddeMa = ''; return go(scrDonErp); }
    if (e.target.closest('[data-sddngay]')) { if (oNgay) { try { oNgay.showPicker(); } catch (er) { oNgay.focus(); oNgay.click(); } } return; }
    var t = e.target.closest('[data-sddthe]');
    if (t) { var r = loc.filter(function (x) { return x.khoa === t.getAttribute('data-sddthe'); })[0]; if (r) sddXem(r, kq); return; }
    t = e.target.closest('[data-sddso]');
    if (t) { var k = t.getAttribute('data-sddso'); sdd.tt = sdd.tt === k ? '' : k; go(scrSoDonDatTruoc, true); return; }
    if (e.target.closest('[data-sddtre]')) { sdd.ngay = 'tre_giao'; sdd.tu = sdd.den = ''; go(scrSoDonDatTruoc, true); return; }
    if (e.target.closest('[data-sddmon]')) sddXemMon(loc);
  });
  var o = document.getElementById('sddDsTim');
  if (o) o.addEventListener('input', function () { sdd.tim = o.value.trim(); var d = document.getElementById('sddDs'); if (d) d.innerHTML = sddVeDs(loc, kq); });
}

function sddSheet(html) {
  var ov = document.createElement('div'); ov.className = 'sh';
  ov.innerHTML = '<div class="shb" style="padding:16px 16px calc(env(safe-area-inset-bottom,0px) + 18px);max-height:86vh;overflow:auto">' +
    '<div style="width:40px;height:4px;background:#d0d5dd;border-radius:2px;margin:0 auto 8px"></div>' + html + '</div>';
  document.body.appendChild(ov);
  /* v828: sheet có ô đang sửa đặt ov._giu để chạm ra ngoài không lặng lẽ bỏ thay đổi. */
  ov.addEventListener('click', function (e) { if (e.target === ov && !(ov._giu && ov._giu())) ov.remove(); });
  return ov;
}
function sddXemMon(rows) {
  var mon = sddTongMon(sddConLam(rows));
  sddSheet('<div style="font-size:17px;font-weight:800;margin-bottom:6px">Cần chuẩn bị · ' + mon.length + ' món</div>' +
    mon.map(function (m) {
      return '<div style="display:flex;justify-content:space-between;gap:8px;font-size:14.5px;padding:9px 0;border-top:1px solid #f2f4f7;min-height:44px;align-items:center"><span>' +
        h(m.ten) + '</span><b>' + m.sl + '</b></div>';
    }).join(''));
}
/* THUẦN: tên màn gốc theo khoá điều hướng. */
var SDD_TEN_MAN = { HTK: 'Chat tư vấn khách', VD: 'Vận đơn', DGQ: 'Đơn giao của quầy', DDT: 'Đơn bánh thiết kế riêng', BSI: 'Đơn sỉ web' };
function sddMo(r) {
  if (r.man === 'HTK') return go(function () { return scrHoiThoai(r.mo); });
  if (r.man === 'DGQ') return go(function () { return scrDonGiaoQuay(r.diem); });
  if (r.man === 'DDT') { ddtMo = r.mo; return go(scrDonDatTruocCt); }
  if (r.man === 'BSI') { bsiMo = r.mo; return go(scrDonSiWebCt); }
  /* Vận đơn theo ngày: mở đúng ngày nhận của đơn. */
  vdNgay = r.ngay; return go(scrVanDon);
}
/* v828 (anh Việt 15/12/2026): chi tiết đơn vẽ lại thành khối, chip, ô điền (kiểu A). Chỉ đơn chat lên
   thẳng ERP (r.sua) sửa được ngay trên màn, qua đúng đường Sửa đơn của Chat tư vấn (máy chủ kiểm khoá,
   giữ giá, so phiên bản). Đơn Pancake sửa trên Pancake POS; nguồn khác sửa ở màn gốc. */
var SDD_KHOA_SUA = {
  pancake: 'Đơn Pancake: sửa trên Pancake POS.',
  chat: 'Đơn chat lên Pancake: sửa trên Pancake POS.',
  web: 'Đơn khách đặt trên web: sửa ở màn Vận đơn.',
  quay: 'Đơn web tại quầy: sửa ở màn Đơn giao của quầy.',
  dat_truoc: 'Bánh thiết kế riêng: sửa ở màn Đơn bánh thiết kế riêng.',
  si: 'Đơn sỉ: sửa ở màn Đơn sỉ web.'
};
/* THUẦN: câu vì sao đơn không sửa trên màn này, rỗng là sửa được. */
function sddLyDoKhoa(r) {
  if (r && r.sua) return '';
  return SDD_KHOA_SUA[(r || {}).nguon] || 'Đơn này sửa ở màn gốc.';
}
/* THUẦN: tách phần thông tin hoá đơn lẫn trong lời chúc (đơn cũ ghi chung một ô) để hiện riêng.
   Chỉ để XEM; không ghi lại vào đơn. */
function sddTachHd(chu) {
  var s = String(chu || '').trim();
  if (!s) return { loi_chuc: '', hd: '' };
  var m = s.search(/(c[oô]ng ty|\bcty\b|\bMST\b|m[aã] s[oố] thu[eế]|xu[aấ]t h[oó]a đ[oơ]n|xu[aấ]t ho[aá] đ[oơ]n|\bVAT\b|[\w.+-]+@[\w-]+\.[\w.]+|\b\d{10,13}\b)/i);
  if (m < 0) return { loi_chuc: s, hd: '' };
  return { loi_chuc: s.slice(0, m).replace(/[\s,;:.\-|/]+$/, '').trim(), hd: s.slice(m).trim() };
}
/* THUẦN: bản dữ liệu gửi máy chủ = dữ liệu đơn lúc mở (p) + các ô Sales vừa đổi trên form (f).
   Món số lượng 0 thì bỏ khỏi đơn. Ô không có trong f giữ nguyên như p. */
function sddBanSua(p, f) {
  var q = JSON.parse(JSON.stringify(p || {}));
  f = f || {};
  ['ten', 'sdt', 'cua_hang', 'ngay', 'khung_gio', 'loi_chuc', 'ghi_chu', 'mst', 'ten_cty', 'email_hd', 'dia_chi_cty'].forEach(function (k) {
    if (f[k] !== undefined && f[k] !== null) q[k] = String(f[k]);
  });
  if (f.vat !== undefined) q.vat = f.vat ? 1 : 0;
  if (f.sl) {
    q.mon = (q.mon || []).map(function (m) {
      var sl = f.sl[m.ma] === undefined ? Number(m.sl) || 0 : Number(f.sl[m.ma]) || 0;
      return Object.assign({}, m, { sl: sl });
    }).filter(function (m) { return m.sl > 0; });
  }
  return q;
}
/* THUẦN: nhãn ngày viết thường, hoa chữ đầu (sddNhanNgay viết hoa cho tiêu đề nhóm). */
function sddNgayThuong(ngay, homNay) {
  var s = String(sddNhanNgay(ngay, homNay) || '').toLowerCase();
  return s.charAt(0).toUpperCase() + s.slice(1);
}
function sddKhoi(tieu, x) {
  return '<div style="font-size:12.5px;font-weight:800;letter-spacing:.4px;color:#475467;margin:16px 2px 6px">' + tieu + '</div>' +
    '<div style="background:#fff;border:1px solid #eaecf0;border-radius:16px;padding:12px 14px">' + String(x).replace('border-top:1px solid #f2f4f7', 'border-top:0') + '</div>';
}
function sddONhap(k, nhan, gt, nhieu) {
  var st = 'display:block;width:100%;box-sizing:border-box;margin-top:4px;min-height:48px;border:1.5px solid #d0d5dd;border-radius:12px;padding:12px 13px;font-size:15px;color:#101828;background:#fff;font-family:inherit';
  return '<label style="display:block;margin-top:10px"><span style="font-size:13px;color:#475467">' + nhan + '</span>' +
    (nhieu ? '<textarea data-sddo="' + k + '" rows="2" style="' + st + ';min-height:64px;resize:vertical">' + h(gt || '') + '</textarea>'
      : '<input data-sddo="' + k + '" value="' + h(gt || '') + '" style="' + st + '">') + '</label>';
}
function sddChipChon(attr, gt, chu, chon, mau) {
  var c = mau || '#0b2a33';
  return '<button type="button" ' + attr + '="' + h(gt) + '" style="flex:none;display:inline-flex;align-items:center;min-height:44px;padding:0 14px;border-radius:999px;font-size:14.5px;font-weight:700;white-space:nowrap;margin:0;cursor:pointer;' +
    (chon ? 'background:' + c + ';color:#fff;border:1.5px solid ' + c : 'background:#fff;color:#1d2939;border:1.5px solid #d0d5dd') + '">' + chu + '</button>';
}
function sddHangChip(x) {
  return '<div class="ds-cuon" style="display:flex;flex-direction:row;flex-wrap:nowrap;gap:8px;overflow-x:auto;padding:2px 0;-webkit-overflow-scrolling:touch">' + x + '</div>';
}
function sddNhanNho(t, mau) { return '<div style="font-size:13px;color:' + (mau || '#475467') + ';margin:12px 0 6px">' + t + '</div>'; }
function sddDongXem(nhan, gt) {
  return gt ? '<div style="display:flex;gap:10px;padding:9px 0;border-top:1px solid #f2f4f7;min-height:44px;align-items:center;font-size:14.5px">' +
    '<span style="color:#667085;flex:none;width:104px">' + nhan + '</span><span style="flex:1;min-width:0;color:#101828;overflow-wrap:anywhere">' + gt + '</span></div>' : '';
}
function sddDauCt(r) {
  return '<div style="display:flex;justify-content:space-between;align-items:flex-start;gap:8px"><div style="min-width:0">' +
    '<div style="font-size:18px;font-weight:800">' + h(r.khach || 'Khách') + '</div>' +
    '<div style="font-size:13.5px;color:#475467;margin-top:2px">' + h(r.nhan_nguon || '') + ' · ' + h(r.ma || '') + (r.sales ? ' · Sales: ' + h(r.sales) : '') + '</div></div>' +
    sddChipTt(r) + '</div>';
}
function sddMonDong(ten, anh, phai) {
  return '<div style="display:flex;align-items:center;gap:10px;padding:8px 0;border-top:1px solid #f2f4f7;min-height:44px">' + anhMon(anh || '') +
    '<div style="flex:1;min-width:0;font-size:14.5px;font-weight:600">' + h(ten) + '</div>' + phai + '</div>';
}
function sddChanCt(r, chinh) {
  return '<div style="height:12px"></div><div style="position:sticky;bottom:-18px;background:#f8fafc;padding:10px 0;display:flex;flex-direction:row;gap:10px;border-top:1px solid #eaecf0">' +
    '<button class="btn gh" id="sddMoGoc" style="margin:0;flex:1 1 0;width:auto;min-width:0;min-height:48px">Mở ' +
    h(chinh ? (r.man === 'HTK' ? 'chat' : SDD_TEN_MAN[r.man] || 'màn gốc') : SDD_TEN_MAN[r.man] || 'màn gốc') + '</button>' + (chinh || '') + '</div>';
}
function sddMoSheetCt(html) {
  var ov = sddSheet(html);
  var b = ov.querySelector('.shb'); if (b) { b.style.maxHeight = '92vh'; b.style.background = '#f8fafc'; }
  return ov;
}
/* Xem gọn (đơn không sửa trên màn này, hay máy chủ báo khoá): cùng bố cục khối, kèm lý do. */
function sddXemChi(r, kq, lyDo) {
  var t = sddTachHd(r.loi_chuc);
  var mon = (r.mon || []).map(function (m) { return sddMonDong(m.ten, m.anh, '<b style="font-size:15px">x' + (Number(m.sl) || 0) + '</b>'); }).join('') ||
    '<div style="font-size:14px;color:#667085">Chưa có món.</div>';
  var ov = sddMoSheetCt(sddDauCt(r) +
    sddKhoi('NHẬN BÁNH', sddDongXem('Ngày nhận', h(sddNgayThuong(r.ngay, kq.hom_nay)) + (r.gio ? ' · <b>' + h(r.gio) + '</b>' : '')) +
      sddDongXem('Điểm làm bánh', r.diem ? h(sddTenDiem(kq, r.diem)) : '<b style="color:#b42318">Chưa rõ điểm</b>') +
      sddDongXem('Cách nhận', r.tu_lay ? 'Khách tự lấy' : 'Giao tận nơi') +
      sddDongXem('Địa chỉ', r.tu_lay ? '' : h(r.dia_chi || '')) +
      sddDongXem('Điện thoại', h(r.sdt || ''))) +
    sddKhoi('LỜI CHÚC VÀ HOÁ ĐƠN', sddDongXem('Lời chúc', t.loi_chuc ? '<span style="color:#6d28d9;font-weight:700">' + h(t.loi_chuc) + '</span>' : 'Không có') +
      sddDongXem('Hoá đơn', h(t.hd)) +
      (r.ghi_chu && r.ghi_chu !== r.loi_chuc ? sddDongXem('Ghi chú', h(r.ghi_chu)) : '')) +
    sddKhoi('MÓN', mon) +
    sddKhoiErp(r) +
    sddKhoi('THANH TOÁN', (r.tien ? sddDongXem('Tiền hàng', money(r.tien) + ' đ') : '') +
      sddDongXem('Cần thu khi giao', Number(r.thu) > 0 ? '<b>' + money(r.thu) + ' đ</b>' : h(r.nhan_thu || 'Không thu'))) +
    '<div style="font-size:13.5px;color:#475467;margin:12px 2px 0;line-height:1.5">🔒 ' + h(lyDo) + '</div>' +
    sddChanCt(r, ''));
  var b = ov.querySelector('#sddMoGoc');
  if (b) b.onclick = function () { ov.remove(); sddMo(r); };
  sddGanErp(ov);
}
async function sddXem(r, kq) {
  /* v965: đơn trong sổ đơn ERP (mọi nguồn) mở thẳng màn Đơn đặt bánh. */
  if (r.don_erp) { ddeMa = r.don_erp; return go(scrDonErp); }
  var lyDo = sddLyDoKhoa(r);
  if (lyDo) return sddXemChi(r, kq, lyDo);
  var d, con = vgbManNay();
  busy(true);
  try { d = await api('vagabond.sua_don.mo_sua_don', { ma: r.sua }); }
  catch (e) { busy(false); if (!con()) return; return sddXemChi(r, kq, errMsg(e)); }
  busy(false);
  /* Codex #813: rời màn trong lúc chờ thì không bật form sửa đè màn mới. */
  if (!con()) return;
  sddFormSua(r, kq, d);
}
/* Form sửa đơn chat ERP. f: các ô Sales đã đổi; mỗi lần đổi chip chỉ vẽ lại đúng khối đó. */
function sddFormSua(r, kq, d) {
  var p = d.p || {}, f = { sl: {} }, sua = d.sua || {};
  var homNay = kq.hom_nay || '';
  var mai = homNay ? addDays(homNay, 1) : '';
  function gt(k) { return f[k] !== undefined ? f[k] : (p[k] === undefined || p[k] === null ? '' : p[k]); }
  function veNhan() {
    var ch = String(gt('cua_hang') || '').toUpperCase(), ngay = String(gt('ngay') || '').slice(0, 10), kg = gt('khung_gio');
    var diem = (d.cua_hang || []).map(function (c) { return sddChipChon('data-sddch', c.ma, '📍 ' + h(c.ten), String(c.ma).toUpperCase() === ch, '#0B7C93'); }).join('');
    var khac = ngay && ngay !== homNay && ngay !== mai;
    return '<div style="font-size:14.5px;min-height:44px;display:flex;align-items:center">' + (p.tai_quay ? '🏬 Khách tự lấy' : '🛵 Giao tận nơi: ' + h(p.dia_chi || '')) + '</div>' +
      sddNhanNho('Điểm làm bánh') + sddHangChip(diem) +
      (ch ? '' : '<div style="font-size:13px;color:#b42318;margin-top:4px;font-weight:700">Chưa chọn điểm: chạm một điểm</div>') +
      sddNhanNho('Ngày nhận') + sddHangChip(
        (homNay ? sddChipChon('data-sddng', homNay, 'Hôm nay', ngay === homNay, '#0d9488') : '') +
        (mai ? sddChipChon('data-sddng', mai, 'Ngày mai · ' + h(mai.slice(8, 10) + '/' + mai.slice(5, 7)), ngay === mai, '#0d9488') : '') +
        sddChipChon('data-sddng', '*', '📅 ' + (khac ? h(sddNgayThuong(ngay, homNay)) : 'Ngày khác'), khac, '#0d9488')) +
      '<input type="date" id="sddNgayF" value="' + h(ngay || homNay) + '" style="position:absolute;opacity:0;width:1px;height:1px;pointer-events:none">' +
      sddNhanNho('Khung giờ') + sddHangChip((d.khung_gio || []).map(function (g) { return sddChipChon('data-sddkg', g, h(g), g === kg, '#0d9488'); }).join('')) +
      '<div style="font-size:13px;color:#475467;margin-top:10px">Đổi địa chỉ, cách nhận hay phí giao: bấm nút Thêm món, đổi địa chỉ ở cuối.</div>';
  }
  function veHd() {
    var vat = !!Number(gt('vat'));
    return sddONhap('loi_chuc', 'Lời chúc viết lên bánh', gt('loi_chuc'), 1) +
      sddONhap('ghi_chu', 'Ghi chú cho tiệm', gt('ghi_chu'), 1) +
      '<button type="button" data-sddvat="1" style="display:flex;flex-direction:row;width:100%;justify-content:space-between;align-items:center;gap:10px;margin:12px 0 0;min-height:52px;background:none;border:0;padding:0;text-align:left;font:inherit;color:inherit;cursor:pointer">' +
      '<span><b style="font-size:14.5px">Xuất hoá đơn VAT</b><span style="display:block;font-size:13px;color:#475467">' + (vat ? 'Có, điền thông tin công ty bên dưới' : 'Không xuất') + '</span></span>' +
      '<span style="flex:none;width:52px;height:30px;border-radius:999px;position:relative;background:' + (vat ? '#0b2a33' : '#d0d5dd') + '"><span style="position:absolute;top:3px;' + (vat ? 'right:3px' : 'left:3px') + ';width:24px;height:24px;border-radius:50%;background:#fff"></span></span></button>' +
      (vat ? sddONhap('mst', 'Mã số thuế', gt('mst')) + sddONhap('ten_cty', 'Tên công ty', gt('ten_cty')) +
        sddONhap('dia_chi_cty', 'Địa chỉ công ty', gt('dia_chi_cty')) + sddONhap('email_hd', 'Email nhận hoá đơn', gt('email_hd')) : '');
  }
  function veMon() {
    var nut = 'width:44px;height:44px;display:inline-flex;align-items:center;justify-content:center;font-size:20px;font-weight:800;background:#fff;border:0;margin:0;cursor:pointer;color:#0b2a33';
    return (p.mon || []).map(function (m) {
      var sl = f.sl[m.ma] === undefined ? Number(m.sl) || 0 : f.sl[m.ma];
      return sddMonDong(m.ten || m.ma, m.anh,
        '<span style="flex:none;display:inline-flex;flex-direction:row;align-items:center;border:1.5px solid #d0d5dd;border-radius:12px;overflow:hidden">' +
        '<button type="button" data-sddsl="' + h(m.ma) + '" data-sddd="-1" style="' + nut + '" aria-label="Bớt">−</button>' +
        '<b style="min-width:30px;text-align:center;font-size:15px">' + sl + '</b>' +
        '<button type="button" data-sddsl="' + h(m.ma) + '" data-sddd="1" style="' + nut + '" aria-label="Thêm">+</button></span>') +
        (sl === 0 ? '<div style="font-size:13px;color:#b42318;margin:-2px 0 4px 54px">Sẽ bỏ khỏi đơn</div>' : '');
    }).join('') +
      '<button type="button" class="btn gh" id="sddDoiMon" style="margin:12px 0 0;width:100%;min-height:48px">Thêm món, đổi địa chỉ</button>';
  }
  var thu = Number(r.thu) > 0 ? '<b>' + money(r.thu) + ' đ</b>' : h(r.nhan_thu || 'Không thu');
  var html = sddDauCt(r) +
    sddKhoi('KHÁCH HÀNG', '<div style="display:flex;flex-direction:row;gap:10px"><div style="flex:1;min-width:0">' + sddONhap('ten', 'Tên người đặt', gt('ten')) +
      '</div><div style="flex:1;min-width:0">' + sddONhap('sdt', 'Số điện thoại', gt('sdt')) + '</div></div>') +
    sddKhoi('NHẬN BÁNH', '<div id="sddKNhan">' + veNhan() + '</div>') +
    sddKhoi('LỜI CHÚC VÀ HOÁ ĐƠN', '<div id="sddKHd">' + veHd() + '</div>') +
    sddKhoi('MÓN', '<div id="sddKMon">' + veMon() + '</div>') +
    sddKhoiErp(r) +
    sddKhoi('THANH TOÁN', sddDongXem('Tổng đơn', money(sua.tong_cu || r.tien || 0) + ' đ') + sddDongXem('Cần thu khi giao', thu) +
      '<div style="font-size:13px;color:#475467;margin-top:6px">Cách trả và giảm giá giữ như lúc lên đơn. Đổi món thì máy tính lại tổng và tiền còn thiếu khi bấm Lưu thay đổi.</div>') +
    sddChanCt(r, '<button class="btn" id="sddLuu" style="margin:0;flex:1.3 1 0;width:auto;min-width:0;min-height:48px">💾 Lưu thay đổi</button>');
  var ov = sddMoSheetCt(html);
  sddGanErp(ov);
  /* Codex #791 (cùng loại): chạm nền ngoài sheet khi còn thay đổi chưa lưu cũng hỏi trước. */
  ov._giu = function () { if (!sddCoDoi(p, f)) return false; sddRoiForm(ov, p, f, function () {}); return true; };
  function veLai(id, fn) { var el = ov.querySelector('#' + id); if (el) el.innerHTML = fn(); }
  ov.addEventListener('input', function (e) {
    var k = e.target.getAttribute && e.target.getAttribute('data-sddo');
    if (k) f[k] = e.target.value;
  });
  var oNgay = function () { return ov.querySelector('#sddNgayF'); };
  ov.addEventListener('change', function (e) {
    if (e.target.id === 'sddNgayF' && e.target.value) { f.ngay = e.target.value; veLai('sddKNhan', veNhan); }
  });
  ov.addEventListener('click', function (e) {
    var t = e.target.closest('[data-sddch]');
    if (t) { f.cua_hang = t.getAttribute('data-sddch'); veLai('sddKNhan', veNhan); return; }
    t = e.target.closest('[data-sddng]');
    if (t) {
      var v = t.getAttribute('data-sddng');
      if (v === '*') { var o = oNgay(); if (o) { try { o.showPicker(); } catch (er) { o.focus(); o.click(); } } return; }
      f.ngay = v; veLai('sddKNhan', veNhan); return;
    }
    t = e.target.closest('[data-sddkg]');
    if (t) { f.khung_gio = t.getAttribute('data-sddkg'); veLai('sddKNhan', veNhan); return; }
    if (e.target.closest('[data-sddvat]')) { f.vat = Number(gt('vat')) ? 0 : 1; veLai('sddKHd', veHd); return; }
    t = e.target.closest('[data-sddsl]');
    if (t) {
      var ma = t.getAttribute('data-sddsl'), m = (p.mon || []).filter(function (x) { return x.ma === ma; })[0];
      var cu = f.sl[ma] === undefined ? Number((m || {}).sl) || 0 : f.sl[ma];
      f.sl[ma] = Math.max(0, Math.min(999, cu + Number(t.getAttribute('data-sddd'))));
      veLai('sddKMon', veMon); return;
    }
    /* Codex #791: rời form khi còn thay đổi chưa lưu thì hỏi trước, không lặng lẽ bỏ. */
    if (e.target.closest('#sddDoiMon')) return sddRoiForm(ov, p, f, function () { sddMoSuaChat(r); });
    if (e.target.closest('#sddMoGoc')) return sddRoiForm(ov, p, f, function () { sddMo(r); });
    t = e.target.closest('#sddLuu');
    if (t) return sddLuuSua(t, ov, r, sua, sddBanSua(p, f));
  });
}
/* THUẦN: form có thay đổi chưa lưu không (so bản gửi máy chủ với dữ liệu lúc mở). */
function sddCoDoi(p, f) { return JSON.stringify(sddBanSua(p, f)) !== JSON.stringify(sddBanSua(p, { sl: {} })); }
async function sddRoiForm(ov, p, f, sang) {
  if (sddCoDoi(p, f)) {
    var bo = await confirmSheet('Bỏ thay đổi chưa lưu?', 'Các ô vừa sửa trên đơn này chưa được lưu. Muốn giữ thì bấm Huỷ rồi bấm Lưu thay đổi trước.', 'Bỏ thay đổi', true);
    if (!bo) return;
  }
  ov.remove();
  sang();
}
/* Đổi món mới, địa chỉ, phí giao: mở thẳng thẻ Tạo đơn (tab 1 của khách trong Chat tư vấn) ở chế độ
   Sửa đơn của đúng đơn; htkTaoDon đọc HTK_SUA rồi gọi mo_sua_don (Codex #791). */
function sddMoSuaChat(r) {
  htkMoSua(r.mo, { name: r.sua }, function () { go(function () { return scrKhachHt(r.mo, 1); }); });
}
/* Lưu: máy chủ xem trước các thay đổi và tiền, Sales xác nhận rồi mới ghi (cùng đường Cập nhật đơn). */
async function sddLuuSua(b, ov, r, sua, q) {
  b.disabled = true;
  try {
    var x = await api('vagabond.sua_don.xem_sua', { ma: sua.ma, du_lieu: JSON.stringify(q) });
    if (!ov.isConnected) return;
    if ((x.loi || []).length) { toast(x.loi.join(' '), 7000); return; }
    if (!(x.thay_doi || []).length) { toast('Đơn chưa có gì thay đổi.'); return; }
    var ok = await confirmSheet('Lưu thay đổi đơn ' + (sua.ma_don || r.ma), htkTomSua(x), 'Lưu thay đổi');
    if (!ok || !ov.isConnected) return;
    busy(true);
    var conL = vgbManNay();
    var kq = await api('vagabond.sua_don.cap_nhat_don', { ma: sua.ma, du_lieu: JSON.stringify(q), phien_ban: sua.phien_ban });
    busy(false);
    ov.remove();
    toast(kq.loi_nhan || 'Đã lưu thay đổi.', 7000);
    if (!conL()) return;
    if (kq.gui_qr && r.mo) {
      var mo = await confirmSheet('Gửi QR phần còn thiếu', 'Tổng đơn tăng, khách còn thiếu tiền. Mở Chat tư vấn khách để gửi QR cho khách?', 'Mở chat');
      if (mo) return go(function () { return scrHoiThoai(r.mo); });
    }
    go(scrSoDonDatTruoc, true);
  } catch (e) {
    busy(false);
    toast(errMsg(e), 7000);
  } finally { b.disabled = false; }
}
/* Cài đặt điểm làm đơn web giao tận nơi. v819: dùng hộp chọn chuẩn hoiChon (dòng có lề,
   dòng giải thích, ô đang chọn tô đậm); bản cũ dùng nút .btn tròn hai đầu nên chữ hai dòng
   lấn sát viền bo (ảnh anh Việt 15/12/2026). */
async function sddCaiDat() {
  var kq = sdd.kq || {};
  var lc = [{ ma: '', ten: 'Chưa chọn' }].concat(kq.cac_diem || []).map(function (d) {
    return { k: d.ma, nhan: d.ten, icon: d.ma ? '📍' : '❓',
      mo_ta: d.ma ? 'Đơn web giao tận nơi hiện trong danh sách của ' + d.ten + '.' : 'Đơn web giao tận nơi vào chip Chưa rõ điểm, Sales tự xem.' };
  });
  var ma = await hoiChon('Điểm làm đơn web giao tận nơi',
    'Đơn khách đặt giao trên trang đặt bánh sẽ nằm trong danh sách của điểm này. Đơn tự lấy luôn theo điểm khách chọn.', lc, kq.diem_giao_web || '');
  if (ma === null || ma === undefined || ma === (kq.diem_giao_web || '')) return;
  busy(true);
  try {
    await api('vagabond.so_don.luu_diem_giao_web', { ma: ma });
    busy(false); toast('Đã lưu điểm làm đơn web giao tận nơi.', 3000); go(scrSoDonDatTruoc, true);
  } catch (er) { busy(false); toast(errMsg(er), 6000); }
}

/* ===== v965: màn Đơn đặt bánh (lên đơn, sửa, xác nhận, huỷ, ghi đã trả, gửi mã QR) của sổ đơn ERP =====
   ddeMa: mã đơn đang mở, rỗng là đơn mới. Bản đang sửa giữ ở dde.p nên lưu hỏng không mất chữ đã gõ.
   Bản nháp tự lưu trên máy: khai ở 48-ban-soan-do.js (don_dat_banh), đọc bằng ddeNhap, đặt lại qua ddeKhoiPhuc.
   ddeSan: kết quả máy chủ vừa trả sau khi ghi, vẽ luôn khỏi đọc lại. */
var ddeMa = '', dde = null, ddeKhoiPhuc = null, ddeSan = null;
function ddeKhoa() { return 'LD' + Date.now().toString(36) + Math.random().toString(36).slice(2, 12) + Math.random().toString(36).slice(2, 8); }
/* THUẦN: tiền tạm tính trên màn. Đơn đã lưu mà món chưa đổi thì trừ giảm giá từng dòng. */
function ddeTien(p) {
  var hang = 0, giamMon = 0;
  (p.mon || []).forEach(function (m) {
    var sl = Number(m.sl) || 0;
    hang += m.qua ? 0 : (Number(m.gia) || 0) * sl;
    giamMon += m.qua ? 0 : (Number(m.giam) || 0) / (Number(m.sl0) || sl || 1) * sl;
  });
  var phi = p.tu_lay ? 0 : Number(p.phi_giao) || 0;
  return { hang: hang, giam: Math.round(giamMon) + (Number(p.giam) || 0), phi: phi, tong: Math.max(0, Math.round(hang - giamMon - (Number(p.giam) || 0) + phi)) };
}
function ddeRong(homNay) {
  return { ten: '', sdt: '', nhan_rieng: 0, ten_nhan: '', sdt_nhan: '', tu_lay: 0, cua_hang: '', dia_chi: '', ngay: homNay, khung_gio: '', mon: [],
    phi_giao: 0, giam: 0, loi_chuc: '', ghi_chu: '', the: [], hd: 0, mst: '', ten_cty: '', dia_chi_cty: '', email_hd: '' };
}
function ddeNap(kq) {
  var don = kq.don || null, p = don ? JSON.parse(JSON.stringify(don.p)) : ddeRong(kq.hom_nay);
  p.mon.forEach(function (m) { m.sl0 = m.sl; });
  dde = { ma: don ? don.ma : '', kq: kq, don: don, p: p, goc: JSON.stringify(p), khoa: ddeKhoa(), pb: don ? don.phien_ban : '' };
}
function ddeLyDoKhoa(kq, don) {
  return (don && don.khoa) || (!kq.duoc_ghi ? 'Chỉ Sales và quản lý cửa hàng sửa đơn được.' : !don && !kq.bat ? 'Sổ đơn ERP chưa bật. Lên đơn trên Pancake như cũ.' : '');
}
/* Phần cần giữ của bản đang gõ. pb: đơn đứng ở bản nào lúc bắt đầu sửa, máy chủ dựa vào đó để không ghi đè
   người khác. khoa: khoá lần lên đơn, mở lại bấm nữa vẫn ra một đơn. */
function ddeNhap() {
  if (!dde || dde.ma !== (ddeMa || '') || ddeLyDoKhoa(dde.kq, dde.don)) return null;
  return { ma: dde.ma, p: dde.p, pb: dde.pb, khoa: ddeDoi() ? dde.khoa : '' };
}
/* Hết bản nháp của đơn đang mở (đã ghi xong hay bỏ), mở lại màn từ đầu. */
function ddeMoLai(kq) {
  if (SD.dk && SD.loai === 'don_dat_banh') sdDaLuu(SD.dk);
  dde = null; ddeSan = kq || null;
  return go(scrDonErp, true);
}
function ddeDoi() { return !!dde && JSON.stringify(dde.p) !== dde.goc; }
function ddeBat(k, nhan, moTa, bat) {
  return '<button type="button" data-ddebat="' + k + '" role="switch" aria-checked="' + (bat ? 'true' : 'false') + '" style="display:flex;flex-direction:row;width:100%;justify-content:space-between;align-items:center;gap:10px;margin:12px 0 0;min-height:48px;background:none;border:0;padding:0;text-align:left;font:inherit;color:inherit;cursor:pointer">' +
    '<span><b style="font-size:14.5px">' + nhan + '</b><span style="display:block;font-size:13px;color:#475467">' + moTa + '</span></span>' +
    '<span style="flex:none;width:52px;height:30px;border-radius:999px;position:relative;background:' + (bat ? '#0b2a33' : '#d0d5dd') + '"><span style="position:absolute;top:3px;' + (bat ? 'right:3px' : 'left:3px') + ';width:24px;height:24px;border-radius:50%;background:#fff"></span></span></button>';
}
function ddeOSo(k, nhan, gt) {
  return sddONhap(k, nhan, gt ? money(gt) : '').replace('<input ', '<input inputmode="numeric" placeholder="0" ');
}
function ddeVeKhach(p) {
  return '<div style="display:flex;flex-direction:row;gap:10px"><div style="flex:1;min-width:0">' + sddONhap('ten', 'Tên người đặt', p.ten) + '</div><div style="flex:1;min-width:0">' +
    sddONhap('sdt', 'Số điện thoại', p.sdt).replace('<input ', '<input inputmode="tel" ') + '</div></div>' +
    ddeBat('nhan_rieng', 'Người nhận khác', p.nhan_rieng ? 'Điền người nhận bánh bên dưới' : 'Người đặt cũng là người nhận', p.nhan_rieng) +
    (p.nhan_rieng ? '<div style="display:flex;flex-direction:row;gap:10px"><div style="flex:1;min-width:0">' + sddONhap('ten_nhan', 'Tên người nhận', p.ten_nhan) + '</div><div style="flex:1;min-width:0">' +
      sddONhap('sdt_nhan', 'Điện thoại nhận', p.sdt_nhan).replace('<input ', '<input inputmode="tel" ') + '</div></div>' : '');
}
function ddeVeNhan(p, kq) {
  var homNay = kq.hom_nay, mai = addDays(homNay, 1), khac = p.ngay && p.ngay !== homNay && p.ngay !== mai;
  return sddHangChip(sddChipChon('data-ddenhan', '0', '🛵 Giao tận nơi', !p.tu_lay) + sddChipChon('data-ddenhan', '1', '🏬 Khách tự lấy', !!p.tu_lay)) +
    sddNhanNho(p.tu_lay ? 'Khách lấy tại' : 'Cửa hàng làm bánh') +
    sddHangChip((kq.cua_hang || []).map(function (c) { return sddChipChon('data-ddech', c.ma, '📍 ' + h(c.ten), c.ma === p.cua_hang, '#0B7C93'); }).join('')) +
    (p.tu_lay ? '' : sddONhap('dia_chi', 'Địa chỉ giao', p.dia_chi, 1)) +
    sddNhanNho('Ngày nhận') + sddHangChip(sddChipChon('data-ddeng', homNay, 'Hôm nay', p.ngay === homNay, '#0d9488') +
      sddChipChon('data-ddeng', mai, 'Mai ' + h(mai.slice(8, 10) + '/' + mai.slice(5, 7)), p.ngay === mai, '#0d9488') +
      sddChipChon('data-ddeng', '*', '📅 ' + (khac ? h(sddNgayThuong(p.ngay, homNay)) : 'Ngày khác'), khac, '#0d9488')) +
    '<input type="date" id="ddeNgay" aria-label="Chọn ngày nhận" value="' + h(p.ngay || homNay) + '" style="position:absolute;opacity:0;width:1px;height:1px;pointer-events:none">' +
    sddNhanNho('Khung giờ') + sddHangChip(((kq.khung_gio || []).indexOf(p.khung_gio) < 0 && p.khung_gio ? [p.khung_gio] : []).concat(kq.khung_gio || []).map(function (g) {
      return sddChipChon('data-ddekg', g, h(g), g === p.khung_gio, '#0d9488'); }).join(''));
}
function ddeVeMon(p, khoa) {
  var nut = 'width:44px;height:44px;display:inline-flex;align-items:center;justify-content:center;font-size:20px;font-weight:800;background:#fff;border:0;margin:0;cursor:pointer;color:#0b2a33';
  var ds = (p.mon || []).map(function (m, i) {
    var gia = m.qua ? 'Quà tặng' : money(m.gia) + ' đ' + (Number(m.giam) > 0 ? ' · đã giảm ' + money(m.giam) + ' đ' : '');
    return '<div style="display:flex;align-items:center;gap:10px;padding:8px 0;border-top:1px solid #f2f4f7;min-height:52px">' + anhMon(m.anh || '') +
      '<div style="flex:1;min-width:0"><div style="font-size:14.5px;font-weight:600">' + h(m.ten || m.ma) + '</div><div style="font-size:13px;color:' + (m.sl ? '#475467' : '#b42318') + '">' + (m.sl ? gia : 'Sẽ bỏ khỏi đơn') + '</div></div>' +
      (khoa ? '<b style="font-size:15px">x' + m.sl + '</b>' : '<span style="flex:none;display:inline-flex;flex-direction:row;align-items:center;border:1.5px solid #d0d5dd;border-radius:12px;overflow:hidden">' +
        '<button type="button" data-ddesl="' + i + '" data-dded="-1" style="' + nut + '" aria-label="Bớt">−</button><b style="min-width:30px;text-align:center;font-size:15px">' + m.sl + '</b>' +
        '<button type="button" data-ddesl="' + i + '" data-dded="1" style="' + nut + '" aria-label="Thêm">+</button></span>') + '</div>';
  }).join('') || '<div style="font-size:14px;color:#667085;padding:6px 0">Chưa có món. Bấm Thêm món để chọn.</div>';
  return ds + (khoa ? '' : '<button type="button" class="btn gh" id="ddeThem" style="margin:12px 0 0;width:100%;min-height:48px">+ Thêm món</button>');
}
function ddeVeYc(p, kq) {
  return sddONhap('loi_chuc', 'Lời chúc viết lên bánh, thiệp', p.loi_chuc, 1) + sddONhap('ghi_chu', 'Ghi chú cho tiệm', p.ghi_chu, 1) + sddNhanNho('Yêu cầu kèm theo') +
    '<div style="display:flex;flex-direction:row;flex-wrap:wrap;gap:8px">' + (kq.the || []).map(function (x) { return sddChipChon('data-ddethe', x.k, h(x.ten), (p.the || []).indexOf(x.k) >= 0); }).join('') + '</div>' +
    ddeBat('hd', 'Xuất hoá đơn VAT', p.hd ? 'Điền thông tin công ty bên dưới' : 'Khách lẻ, không lấy hoá đơn công ty', p.hd) +
    (p.hd ? sddONhap('mst', 'Mã số thuế', p.mst).replace('<input ', '<input inputmode="numeric" ') + sddONhap('ten_cty', 'Tên công ty', p.ten_cty) + sddONhap('dia_chi_cty', 'Địa chỉ công ty', p.dia_chi_cty) +
      sddONhap('email_hd', 'Email nhận hoá đơn', p.email_hd) : '');
}
function ddeVeTien(p, don) {
  var t = ddeTien(p), daTra = don ? Number(don.tien.da_tra) || 0 : 0, con = Math.max(0, t.tong - daTra);
  function dong(a, b, dam) { return '<div style="display:flex;justify-content:space-between;gap:8px;padding:7px 0;font-size:' + (dam ? 16 : 14.5) + 'px"><span style="color:#475467">' + a + '</span><b>' + b + '</b></div>'; }
  return dong('Tiền hàng', money(t.hang) + ' đ') + (t.giam ? dong('Giảm giá', '-' + money(t.giam) + ' đ') : '') + (p.tu_lay ? '' : dong('Phí giao', money(t.phi) + ' đ')) +
    dong('Tổng đơn', money(t.tong) + ' đ', 1) + (don ? dong('Đã trả', money(daTra) + ' đ') + dong(daTra > t.tong ? 'Khách trả dư' : 'Còn thu', money(daTra > t.tong ? daTra - t.tong : con) + ' đ', 1) : '');
}
function ddeChipTt(tt, ten) {
  var m = tt === 0 ? ['#fffaeb', '#93370d'] : tt === 1 ? ['#eff8ff', '#175cd3'] : tt >= 6 ? ['#f2f4f7', '#475467'] : tt === 3 ? ['#ecfdf3', '#067647'] : ['#fef3f2', '#b42318'];
  if (tt === 2) m = ['#fffaeb', '#93370d'];
  return '<span style="flex:none;background:' + m[0] + ';color:' + m[1] + ';border-radius:999px;padding:6px 12px;font-size:13px;font-weight:700">' + h(ten) + '</span>';
}
async function scrDonErp() {
  var tieu = ddeMa ? 'Đơn ' + ddeMa : 'Lên đơn', con = vgbManNay();
  var ma = ddeMa || '', kq = ddeSan; ddeSan = null;
  if (kq && (kq.don ? kq.don.ma : '') !== ma) kq = null;
  if (!kq) frame(tieu, '<div class="ld">Đang mở đơn…</div>');
  try { kq = kq || await api('vagabond.don_erp.mo', ma ? { ma: ma } : {}); }
  catch (e) {
    if (con()) { var t0 = frame(tieu, '<div class="card" style="padding:14px"><b>Chưa mở được đơn</b><div style="font-size:14px;margin:6px 0 10px">' + h(errMsg(e)) + '</div><button class="btn" id="ddeLai" style="min-height:48px">Thử lại</button></div>');
      t0.querySelector('#ddeLai').onclick = function () { go(scrDonErp, true); }; }
    return;
  }
  if (!con()) return;
  /* Đang gõ dở mà màn vẽ lại (nút tải lại): giữ bản đang gõ. Vào màn từ đầu thì để phần tự lưu hỏi. */
  var nhap = ddeKhoiPhuc || (SD.dk && SD.loai === 'don_dat_banh' && ddeDoi() ? ddeNhap() : null);
  ddeKhoiPhuc = null; ddeNap(kq);
  if (nhap && (nhap.ma || '') === ma && nhap.p) {
    if (ddeLyDoKhoa(kq, dde.don)) toast('Đơn không sửa được nữa nên không điền lại bản đang gõ dở.', 6000);
    else { dde.p = nhap.p; dde.khoa = nhap.khoa || dde.khoa; dde.giu = nhap.pb === dde.pb ? 1 : 2; dde.pb = nhap.pb; }
  }
  ddeVe();
}
function ddeVe() {
  var p = dde.p, kq = dde.kq, don = dde.don, khoa = ddeLyDoKhoa(kq, don);
  var dau = don ? '<div style="display:flex;justify-content:space-between;align-items:center;gap:8px;margin:2px 2px 0"><div style="min-width:0"><div style="font-size:17px;font-weight:800">' + h(don.ma) + '</div><div style="font-size:13px;color:#475467">' + h(don.nguon) + ' · lên lúc ' +
    h(don.len_luc.slice(11, 16) + ' ' + don.len_luc.slice(8, 10) + '/' + don.len_luc.slice(5, 7)) + '</div></div>' + ddeChipTt(don.tt, don.tt_ten) + '</div>' +
    (don.huy_ly_do ? '<div style="font-size:14px;color:#b42318;margin:8px 2px 0">Lý do huỷ: ' + h(don.huy_ly_do) + '</div>' : '') : '';
  var bao = khoa ? '<div style="font-size:14px;color:#475467;background:#f2f4f7;border-radius:12px;padding:11px 13px;margin-top:10px">🔒 ' + h(khoa) + '</div>' : '';
  if (dde.giu && !khoa) bao += '<div style="font-size:14px;color:#93370d;background:#fffaeb;border-radius:12px;padding:11px 13px;margin-top:10px">' + (dde.giu === 2 ? 'Đơn đã được sửa ở máy khác sau bản gõ dở này nên không lưu đè được. Bỏ bản sửa dở để xem bản mới rồi sửa lại.' : 'Đang giữ các ô sửa dở lần trước, chưa lưu.') + '<button type="button" class="btn gh" id="ddeBo" style="margin:8px 0 0;width:100%;min-height:44px">Bỏ bản sửa dở</button></div>';
  var html = '<div id="ddeW" style="padding:10px 14px 24px">' + dau + bao + (don && don.erp ? sddKhoiErp(don.erp) : '') + '<fieldset id="ddeFs"' + (khoa ? ' disabled' : '') + ' style="border:0;margin:0;padding:0;min-width:0">' +
    sddKhoi('KHÁCH HÀNG', '<div id="ddeKhach">' + ddeVeKhach(p) + '</div>') + sddKhoi('NHẬN BÁNH', '<div id="ddeNhan">' + ddeVeNhan(p, kq) + '</div>') +
    sddKhoi('MÓN', '<div id="ddeMon">' + ddeVeMon(p, khoa) + '</div>') + sddKhoi('YÊU CẦU VÀ HOÁ ĐƠN', '<div id="ddeYc">' + ddeVeYc(p, kq) + '</div>') +
    sddKhoi('TIỀN', '<div id="ddePhi">' + (p.tu_lay ? '' : ddeOSo('phi_giao', 'Phí giao (đồng)', p.phi_giao)) + ddeOSo('giam', 'Giảm giá cả đơn (đồng)', p.giam) + '</div><div id="ddeTien" style="margin-top:8px">' + ddeVeTien(p, don) + '</div>') + '</fieldset>' +
    (khoa ? '' : don ? '<button class="btn" id="ddeLuu" style="margin:16px 0 0;width:100%;min-height:50px">Lưu thay đổi</button>'
      : '<button class="btn" id="ddeXn" style="margin:16px 0 0;width:100%;min-height:50px">Lên đơn, khách đã chốt</button><button class="btn gh" id="ddeLuu" style="margin:10px 0 0;width:100%;min-height:48px">Lưu tạm, chờ khách chốt</button>') +
    (don && !khoa ? '<div style="display:grid;grid-template-columns:1fr 1fr;gap:10px;margin-top:10px">' + (don.tt === 0 ? '<button class="btn gh" id="ddeChot" style="margin:0;min-height:48px;grid-column:1/-1">Khách đã chốt đơn</button>' : '') +
      (don.tien.con > 0 ? '<button class="btn gh" id="ddeQr" style="margin:0;min-height:48px">Mã QR, link</button>' : '') +
      /* Đã ghi đủ vẫn mở lại được: ghi nhầm mà không sửa được thì nhân viên giao hàng không thu phần còn thiếu. */
      (don.tien.con > 0 || don.tien.da_tra > 0 ? '<button class="btn gh" id="ddeTra" style="margin:0;min-height:48px' + (don.tien.con > 0 ? '' : ';grid-column:1/-1') + '">Ghi đã trả</button>' : '') +
      '<button class="btn gh" id="ddeHuy" style="margin:0;min-height:48px;color:#b42318;grid-column:1/-1">Huỷ đơn</button></div>' : '') + '</div>';
  var than = frame(don ? 'Đơn đặt bánh' : 'Lên đơn', html), w = than.querySelector('#ddeW');
  function lai(id, x) { var el = w.querySelector('#' + id); if (el) el.innerHTML = x; if (id === 'ddeNhan') cuon(); }
  /* Hàng chip cuộn ngang: vẽ lại xong đưa chip đang chọn vào tầm nhìn. */
  function cuon() {
    w.querySelectorAll('#ddeNhan button').forEach(function (b) {
      var v = b.getAttribute('data-ddekg'), n = b.getAttribute('data-ddech');
      if ((v && v === p.khung_gio) || (n && n === p.cua_hang)) b.parentNode.scrollLeft = Math.max(0, b.offsetLeft - b.parentNode.offsetLeft - 60);
    });
  }
  cuon();
  /* Chỉ thay khối này, giữ nguyên các ô đang sửa dở. */
  sddGanErp(w, async function () {
    var d = dde, moi = await api('vagabond.don_erp.mo', { ma: d.ma });
    if (d.don && moi.don) d.don.erp = moi.don.erp;
    if (dde === d && document.body.contains(w)) ddeVe();
  });
  function tien() { lai('ddeTien', ddeVeTien(p, don)); }
  w.addEventListener('input', function (e) {
    var k = e.target.getAttribute && e.target.getAttribute('data-sddo');
    if (!k) return;
    if (k === 'phi_giao' || k === 'giam') { p[k] = Number(String(e.target.value).replace(/\D/g, '')) || 0; e.target.value = p[k] ? money(p[k]) : ''; tien(); } else p[k] = e.target.value;
  });
  w.addEventListener('change', function (e) { if (e.target.id === 'ddeNgay' && e.target.value) { p.ngay = e.target.value; lai('ddeNhan', ddeVeNhan(p, kq)); } });
  w.addEventListener('click', function (e) {
    var t = e.target.closest('button'), v;
    if (!t || !w.contains(t)) return;
    if ((v = t.getAttribute('data-ddenhan')) !== null) { p.tu_lay = Number(v); lai('ddeNhan', ddeVeNhan(p, kq)); lai('ddePhi', (p.tu_lay ? '' : ddeOSo('phi_giao', 'Phí giao (đồng)', p.phi_giao)) + ddeOSo('giam', 'Giảm giá cả đơn (đồng)', p.giam)); return tien(); }
    if ((v = t.getAttribute('data-ddech')) !== null) { p.cua_hang = p.cua_hang === v && !p.tu_lay ? '' : v; return lai('ddeNhan', ddeVeNhan(p, kq)); }
    if ((v = t.getAttribute('data-ddeng')) !== null) {
      if (v === '*') { var o = w.querySelector('#ddeNgay'); try { o.showPicker(); } catch (er) { o.focus(); o.click(); } return; }
      p.ngay = v; return lai('ddeNhan', ddeVeNhan(p, kq));
    }
    if ((v = t.getAttribute('data-ddekg')) !== null) { p.khung_gio = v; return lai('ddeNhan', ddeVeNhan(p, kq)); }
    if ((v = t.getAttribute('data-ddethe')) !== null) { v = Number(v); var co = p.the.indexOf(v); if (co >= 0) p.the.splice(co, 1); else p.the.push(v); return lai('ddeYc', ddeVeYc(p, kq)); }
    if ((v = t.getAttribute('data-ddebat'))) { p[v] = p[v] ? 0 : 1; return v === 'hd' ? lai('ddeYc', ddeVeYc(p, kq)) : lai('ddeKhach', ddeVeKhach(p)); }
    if ((v = t.getAttribute('data-ddesl')) !== null) {
      var m = p.mon[Number(v)]; m.sl = Math.max(0, Math.min(9999, m.sl + Number(t.getAttribute('data-dded'))));
      if (!m.sl && !m.dong) p.mon.splice(Number(v), 1);
      lai('ddeMon', ddeVeMon(p)); return tien();
    }
    if (t.id === 'ddeBo') return ddeMoLai();
    if (t.id === 'ddeThem') return ddeThemMon(function (x) {
      var co2 = p.mon.filter(function (y) { return y.ma === x.ma && !y.qua; })[0];
      if (co2) co2.sl++; else p.mon.push({ ma: x.ma, ten: x.ten, gia: x.gia, anh: x.anh, sl: 1, giam: 0 });
      lai('ddeMon', ddeVeMon(p)); tien();
    });
    if (t.id === 'ddeLuu') return ddeGui('vagabond.don_erp.luu', { ma: dde.ma, du_lieu: JSON.stringify(p), phien_ban: dde.pb, khoa_gui: dde.khoa });
    if (t.id === 'ddeXn') return ddeGui('vagabond.don_erp.luu', { ma: '', du_lieu: JSON.stringify(p), khoa_gui: dde.khoa, xac_nhan: 1 });
    if (t.id === 'ddeChot') return ddeRoi('Lưu thay đổi trước rồi bấm Khách đã chốt đơn.') || ddeGui('vagabond.don_erp.doi_trang_thai', { ma: dde.ma, tt: 1 });
    if (t.id === 'ddeQr') return ddeRoi('Lưu thay đổi trước rồi lấy mã QR, để số tiền đúng.') || ddeMoQr();
    if (t.id === 'ddeTra') return ddeRoi('Lưu thay đổi trước rồi ghi tiền khách trả.') || ddeGhiTra();
    if (t.id === 'ddeHuy') return ddeHoiHuy();
  });
}
/* Còn thay đổi chưa lưu thì nhắc và dừng bước kia lại. */
function ddeRoi(cau) { if (!ddeDoi()) return false; toast(cau, 5000); return true; }
async function ddeGui(ham, dl) {
  var con = vgbManNay(), d = dde;
  if (d.dang) return;
  d.dang = 1; busy(true);
  try {
    var kq = await api(ham, dl);
    var moi = Object.assign({}, d.kq, { don: kq });
    toast(kq.loi_nhan || 'Đã lưu.', 5000);
    if (dde === d && con()) { ddeMa = kq.ma; ddeMoLai(moi); } else if (dde === d) dde = null;
    return kq;
  } catch (e) { toast(errMsg(e), 8000); }
  finally { d.dang = 0; busy(false); }
}
function ddeThemMon(chon) {
  var ov = sddSheet('<div style="font-size:17px;font-weight:800;margin-bottom:8px">Thêm món</div><input id="ddeTim" placeholder="Gõ tên bánh" style="width:100%;box-sizing:border-box;min-height:48px;border:1.5px solid #d0d5dd;border-radius:12px;padding:0 13px 0 44px;font-size:16px"><div id="ddeKq" style="min-height:180px;margin-top:8px"></div>');
  var o = ov.querySelector('#ddeTim'), ra = ov.querySelector('#ddeKq'), ds = [], luot = 0, hen;
  async function tim() {
    var l = ++luot, kq;
    ra.innerHTML = '<div style="padding:14px 2px;font-size:14px;color:#667085">Đang tìm…</div>';
    try { kq = await api('vagabond.don_erp.tim_mon', { tim: o.value.trim() }); } catch (e) { if (l === luot) ra.innerHTML = '<div style="padding:14px 2px;font-size:14px;color:#b42318">' + h(errMsg(e)) + '</div>'; return; }
    if (l !== luot) return;
    ds = kq || [];
    ra.innerHTML = ds.map(function (m, i) {
      return '<button type="button" data-ddechon="' + i + '" style="display:flex;flex-direction:row;align-items:center;gap:10px;width:100%;text-align:left;background:none;border:0;border-top:1px solid #f2f4f7;margin:0;padding:8px 0;min-height:56px;font:inherit;color:inherit;cursor:pointer">' + anhMon(m.anh || '') +
        '<span style="flex:1;min-width:0"><b style="display:block;font-size:14.5px">' + h(m.ten) + '</b><span style="font-size:13px;color:#475467">' + money(m.gia) + ' đ</span></span><b style="font-size:20px;color:#0B7C93">+</b></button>';
    }).join('') || '<div style="padding:14px 2px;font-size:14px;color:#667085">Không có món nào khớp. Thử gõ ngắn hơn.</div>';
  }
  o.addEventListener('input', function () { clearTimeout(hen); hen = setTimeout(tim, 300); });
  ra.addEventListener('click', function (e) { var t = e.target.closest('[data-ddechon]'); if (t) { chon(ds[Number(t.getAttribute('data-ddechon'))]); ov.remove(); } });
  tim();
}
function ddeHoiHuy() {
  var lyDo = ['Khách đổi ý', 'Khách đặt trùng', 'Hết bánh, không làm kịp', 'Không liên hệ được khách'];
  var ov = sddSheet('<div style="font-size:17px;font-weight:800">Huỷ đơn ' + h(dde.ma) + '?</div><div style="font-size:14px;color:#475467;margin:6px 0 10px;line-height:1.5">Đơn huỷ rồi không mở lại được. ' +
    (dde.don.tien.da_tra > 0 ? '<b style="color:#b42318">Khách đã trả ' + money(dde.don.tien.da_tra) + ' đ, huỷ xong làm hoàn tiền ở màn Đơn huỷ.</b>' : 'Khách chưa trả tiền.') + '</div><div style="display:flex;flex-direction:row;flex-wrap:wrap;gap:8px">' +
    lyDo.map(function (x) { return sddChipChon('data-ddeld', x, h(x), false); }).join('') + '</div>' + sddONhap('ld', 'Lý do huỷ', '') +
    '<button class="btn" id="ddeHuyOk" style="margin:14px 0 0;width:100%;min-height:48px;background:#b42318">Huỷ đơn</button><button class="btn gh" id="ddeHuyKo" style="margin:10px 0 0;width:100%;min-height:48px">Giữ đơn</button>');
  ov.addEventListener('click', function (e) {
    var t = e.target.closest('[data-ddeld]'), o = ov.querySelector('[data-sddo="ld"]');
    if (t) { o.value = t.getAttribute('data-ddeld'); return; }
    if (e.target.id === 'ddeHuyKo') return ov.remove();
    if (e.target.id === 'ddeHuyOk') {
      if (o.value.trim().length < 5) return toast('Ghi lý do huỷ, ít nhất 5 ký tự.');
      ov.remove(); ddeGui('vagabond.don_erp.doi_trang_thai', { ma: dde.ma, tt: 6, ly_do: o.value.trim() });
    }
  });
}
function ddeGhiTra() {
  var don = dde.don, cach = 'tien_mat';
  function so(k) { return Number((don.tra.filter(function (x) { return x.k === k; })[0] || {}).so) || 0; }
  /* Hết số còn thu thì mở ra để sửa số đã ghi: vào thẳng cách đang có tiền. */
  if (!(don.tien.con > 0)) don.tra.some(function (x) { if (so(x.k)) cach = x.k; return so(x.k); });
  function ve() {
    var nh = cach === 'chuyen_khoan' ? Number(don.tu_ngan_hang) || 0 : 0;
    return sddHangChip(don.tra.map(function (x) { return sddChipChon('data-ddecach', x.k, h(x.ten), x.k === cach); }).join('')) + ddeOSo('so', 'Tổng khách đã trả bằng cách này', so(cach) || don.tien.con) +
      (nh ? '<div style="font-size:13px;color:#93370d;margin-top:6px">Sao kê đã báo về ' + money(nh) + ' đ, đã tính trong số trên. Chỉ ghi thêm khi khách chuyển mà không ghi mã đơn.</div>' : '') +
      (so(cach) ? '<div style="font-size:13px;color:#475467;margin-top:6px">Đang ghi ' + money(so(cach)) + ' đ. Số mới thay số cũ.</div>' : '');
  }
  var ov = sddSheet('<div style="font-size:17px;font-weight:800">Ghi khách đã trả</div><div style="font-size:14px;color:#475467;margin:6px 0 10px;line-height:1.5">Còn thu ' + money(don.tien.con) + ' đ. Khách chuyển khoản đúng nội dung có mã đơn thì hệ thống tự ghi, không cần ghi ở đây.</div><div id="ddeTraO">' + ve() +
    '</div><button class="btn" id="ddeTraOk" style="margin:14px 0 0;width:100%;min-height:48px">Ghi đã trả</button>');
  ov.addEventListener('input', function (e) { var n = Number(String(e.target.value).replace(/\D/g, '')) || 0; e.target.value = n ? money(n) : ''; });
  ov.addEventListener('click', function (e) {
    var t = e.target.closest('[data-ddecach]');
    if (t) { cach = t.getAttribute('data-ddecach'); ov.querySelector('#ddeTraO').innerHTML = ve(); return; }
    if (e.target.id === 'ddeTraOk') { var n = Number(ov.querySelector('[data-sddo="so"]').value.replace(/\D/g, '')) || 0; ov.remove(); ddeGui('vagabond.don_erp.ghi_da_tra', { ma: dde.ma, cach: cach, so: n }); }
  });
}
async function ddeMoQr() {
  var con = vgbManNay(), ma = dde.ma, x;
  busy(true);
  try { x = await api('vagabond.don_erp.lay_qr', { ma: ma }); } catch (e) { busy(false); return toast(errMsg(e), 7000); }
  busy(false);
  if (!con()) return;
  var ov = sddSheet('<div style="text-align:center"><div style="font-size:17px;font-weight:800">Mã QR đơn ' + h(ma) + '</div><img alt="Mã QR chuyển khoản" src="' + h(x.anh) + '" style="width:230px;height:230px;margin:10px auto;display:block"><div style="font-size:20px;font-weight:800">' + money(x.so_tien) +
    ' đ</div><div style="font-size:14px;color:#475467;margin-top:4px">Nội dung: <b>' + h(x.noi_dung) + '</b></div></div><button class="btn" id="ddeCp" style="margin:14px 0 0;width:100%;min-height:48px">Chép link gửi khách</button><button class="btn gh" id="ddeZl" style="margin:10px 0 0;width:100%;min-height:48px">Gửi khách qua Zalo</button>');
  ov.querySelector('#ddeCp').onclick = async function () { try { await navigator.clipboard.writeText(x.link); toast('Đã chép link, dán vào chat với khách.'); } catch (e) { toast(x.link, 12000); } };
  ov.querySelector('#ddeZl').onclick = async function () {
    var b = this; b.disabled = true;
    try { var k = await api('vagabond.don_erp.lay_qr', { ma: ma, gui_zalo: 1 }); toast(k.da_gui ? 'Đã gửi mã QR qua Zalo cho khách.' : 'Chưa gửi được: ' + k.loi_gui + ' Chép link gửi khách thay.', 7000); if (k.da_gui) ov.remove(); }
    catch (e) { toast(errMsg(e), 7000); } finally { b.disabled = false; }
  };
}
