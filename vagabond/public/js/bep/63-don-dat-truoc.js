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
  var ds = tatCa.filter(function (r) { return ddtTim ? ddtKhop(r, ddtTim) : locKhop(ddtTt, r.trang_thai); });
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
  var theoDiem = goc.filter(function (r) { return locKhop(ddtDiem, r.diem_nhan); });
  var loc = theoNgay.filter(function (r) { return locKhop(ddtDiem, r.diem_nhan); });
  var kqLoc = Object.assign({}, kq, { rows: loc, dem: dsDemTheo(loc, function (r) { return r.trang_thai; }), tong_goc: goc.length });
  var cacDiem = [];
  goc.forEach(function (r) { if (r.diem_nhan && cacDiem.indexOf(r.diem_nhan) < 0) cacDiem.push(r.diem_nhan); });
  var cc = {
    ma: 'ddt',
    ho: [{ k: 'tt', nhieu: 1, chon: ddtTt, mau: '#0d9488', tatCa: 'Tất cả', dem: kqLoc.dem,
      ds: (kq.trang_thai || []).map(function (t) { return { k: t.k, ten: t.ten, ic: (DDT_MAU[t.k] || {}).ic }; }) },
      { k: 'diem', nhieu: 1, chon: ddtDiem, tatCa: 'Mọi điểm nhận', dem: dsDemTheo(theoNgay, function (r) { return r.diem_nhan; }),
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

/* ---------- Màn Đơn hàng (v745 Quản lý đơn hàng đặt trước, v1097 gộp Vận đơn) ----------

   v745 (anh Việt 08/12/2026): đơn lên cho ngày nào thì nằm trong danh sách đơn của
   điểm bán cho ngày đó, kể cả ngày tương lai và mọi nguồn.
   v1097 (anh Việt 27/12/2026, chọn phương án A): "quản lý 2 tab riêng... nhìn qua nhìn
   lại dễ bị quáng gà". Vận đơn nhập vào đây: mỗi đơn một dòng, thuộc đúng một nhóm việc
   (máy chủ chốt ở so_don_thuan.nhom_viec), nút trên dòng là việc kế tiếp của đơn đó, bấm
   đơn thì giao hàng, món, tiền nằm một chỗ. Nhân viên giao hàng vẫn dùng màn Vận đơn, chỉ
   thấy đơn của mình. Sửa nội dung đơn vẫn qua đúng một đường của từng nguồn. */
var SDD_QUYEN = ['Sales User', 'Sales Manager', 'System Manager', 'VGB - Quản lý cửa hàng',
  'Accounts User', 'Accounts Manager', 'Giám đốc'];
function coQuyenSdd() { return SDD_QUYEN.some(function (v) { return hasRole(v); }); }

/* tt: nhóm việc đang lọc. mo: khoá đơn đang mở. ov: khung chi tiết đang mở. chon: đang chọn nhiều đơn {de, ngay, ds}. */
var sdd = { diem: null, nguon: '', tt: '', yc: '', nguoi: '', gio: '', dau: '', nhan: '', sales: '', khach: '', co: '', len: '', sap: '', daMo: {}, dangGhi: {}, ngay: 'hom_nay', tim: '', tu: '', den: '', kq: null, mo: '', ov: null, chon: null };
/* Màu của từng nhóm việc. Màu luôn đi kèm chữ. */
var SDD_MAU = {
  xu: { ic: '⚠️', nen: '#fee2e2', chu: '#991b1b', mau: '#b42318' },
  tra: { ic: '⏳', nen: '#fef3c7', chu: '#92400e', mau: '#b45309' },
  gan: { ic: '🙋', nen: '#ffedd5', chu: '#9a3412', mau: '#c2410c' },
  lay: { ic: '🏬', nen: '#ede9fe', chu: '#5b21b6', mau: '#6d28d9' },
  dang: { ic: '🛵', nen: '#e0f2fe', chu: '#075985', mau: '#0369a1' },
  xong: { ic: '✅', nen: '#dcfce7', chu: '#166534', mau: '#15803d' },
  huy: { ic: '✕', nen: '#e5e7eb', chu: '#374151', mau: '#667085' }
};
/* Nguồn không có vận đơn: xử lý ở màn riêng của nguồn đó. */
var SDD_MAN_RIENG = { quay: 1, dat_truoc: 1, si: 1, event: 1 };
/* THUẦN: đơn này làm việc ở màn riêng của nguồn. Đơn sỉ đã chốt ngày, đủ điều kiện tiền thì phân công
   ngay ở màn Đơn hàng như đơn lẻ (anh Việt 27/12/2026). Đơn event cũng vậy (30/12/2026). */
function sddRieng(r) { return !!SDD_MAN_RIENG[r.nguon] && !((r.nguon === 'si' || r.nguon === 'event') && (r.vdo || r.phan_cong)); }
/* THUẦN: đơn khách mà chưa biết điểm nào làm. Đơn sỉ (bếp giao thẳng quán) không tính. */
function sddThieuDiem(r) { return !r.diem && r.nguon !== 'si' && r.nguon !== 'event'; }
/* THUẦN: dòng có thuộc ô số k không, và đếm từng ô. Đơn chưa trả tiền mà chưa ai nhận giao nằm ở cả Chờ trả tiền
   lẫn Cần phân công (máy chủ chốt ở so_don_thuan.cac_o), nên tổng các ô có thể lớn hơn số đơn. */
function sddTrongO(r, k) { return (r.o || [r.nhom]).indexOf(k) >= 0; }
function sddDemO(rows) {
  var dem = { tat_ca: (rows || []).length };
  (rows || []).forEach(function (r) { (r.o || [r.nhom]).forEach(function (k) { dem[k] = (dem[k] || 0) + 1; }); });
  return dem;
}
/* THUẦN: đơn sỉ, đơn event sắp đi giao mà chưa có địa chỉ. */
function sddThieuDiaChi(r) { return (r.nguon === 'si' || r.nguon === 'event') && !sddRieng(r) && !r.dia_chi && r.nhom !== 'xong' && r.nhom !== 'huy'; }
/* THUẦN: chữ trạng thái của dòng. Đơn cần xử lý nói rõ chuyện gì, nguồn có màn riêng giữ chữ của màn đó. */
function sddNhanTt(r, kq) {
  if (r.nhan_tt && (r.nhom === 'xu' || sddRieng(r))) return r.nhan_tt;
  return (((kq || sdd.kq || {}).nhom || []).filter(function (x) { return x.k === r.nhom; })[0] || { ten: r.nhan_tt || '' }).ten;
}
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
  return locKhop(diem, [r.diem, sddThieuDiem(r) ? SDD_CHUA_RO : '']);
}
/* THUẦN: đơn lên lúc giờ nào thuộc buổi nào (giờ bắt đầu): để lọc cả buổi sáng, buổi chiều như trên Pancake. */
function sddBuoi(gio) {
  var m = /^\s*(\d{1,2})/.exec(String(gio || ''));
  return !m || +m[1] > 23 ? '' : +m[1] < 12 ? 'buoi:sang' : 'buoi:chieu';
}
var SDD_BUOI = [{ k: 'buoi:sang', ten: 'Buổi sáng', ic: '🌤️' }, { k: 'buoi:chieu', ten: 'Buổi chiều, tối', ic: '🌙' }];
var SDD_NHAN = [{ k: 'giao', ten: 'Giao tận nơi', ic: '🛵' }, { k: 'lay', ten: 'Khách tự lấy', ic: '🛍️' }];
var SDD_KHACH = [{ k: 'moi', ten: 'Khách mới' }, { k: 'cu', ten: 'Khách cũ' }, { k: SDD_CHUA_RO, ten: 'Chưa rõ số ĐT' }];
var SDD_LEN = [{ k: 'hom_nay', ten: 'Hôm nay' }, { k: 'hom_qua', ten: 'Hôm qua' }, { k: '7_ngay', ten: '7 ngày qua' }, { k: SDD_CHUA_RO, ten: 'Chưa rõ ngày' }];
function sddKhachKhoa(r) { return r.khach_cu === 1 ? 'cu' : r.khach_cu === 0 ? 'moi' : SDD_CHUA_RO; }
/* THUẦN: ngày lên đơn của dòng có thuộc bộ lọc k không. k: một mốc của SDD_LEN hoặc 'từ~đến'. */
function sddTrongLen(r, k, homNay) {
  if (!k) return true;
  var d = String(r.tao || '').slice(0, 10);
  if (k === SDD_CHUA_RO) return !d;
  if (!d) return false;
  if (k.indexOf('~') > 0) return d >= k.split('~')[0] && d <= k.split('~')[1];
  if (k === 'hom_nay') return d === String(homNay);
  if (k === 'hom_qua') return d === addDays(homNay, -1);
  return d >= addDays(homNay, -6) && d <= String(homNay);
}
/* Khoảng ngày nhận hỏi máy chủ. Xem đơn lên từ trước 7 ngày thì đọc lùi tới ngày đó (đơn nhận sau ngày lên). */
function sddKhoangDoc() {
  if (sdd.tu) return { tu: sdd.tu, den: sdd.den };
  return { tu: sdd.len.indexOf('~') > 0 ? sdd.len.split('~')[0] : '', den: '' };
}
/* Đang lọc gì không (kể cả chữ tìm). */
function sddCoLoc() { return !!(sdd.tim || sdd.ngay || sdd.tu || SDD_LOC.some(function (k) { return sdd[k]; })); }
var SDD_LOC = ['diem', 'tt', 'nguoi', 'gio', 'nguon', 'dau', 'yc', 'nhan', 'sales', 'khach', 'co', 'len'];
/* Bỏ mọi bộ lọc và chữ tìm, trừ các bộ ghi trong giu. */
function sddBoLoc(giu) { SDD_LOC.concat(['ngay', 'tu', 'den', 'tim']).forEach(function (k) { if ((giu || []).indexOf(k) < 0) sdd[k] = ''; }); sdd.lenCu = 0; }
/* Hỏi khoảng từ ngày tới ngày. xong(tu, den). */
function sddHoiKhoang(ten, tu, den, xong, som) {
  var ov = sddSheet('<div style="font-size:17px;font-weight:800;margin-bottom:12px">' + h(ten) + '</div><div style="display:grid;grid-template-columns:1fr 1fr;gap:10px">' +
    '<label style="font-size:14px;color:#475467;min-width:0">Từ ngày<input class="nt" type="date" data-skt value="' + h(tu) + '"' + (som ? ' min="' + som + '"' : '') + ' style="height:48px;padding:0 10px;margin-top:5px;width:100%;box-sizing:border-box"></label>' +
    '<label style="font-size:14px;color:#475467;min-width:0">Đến ngày<input class="nt" type="date" data-skd value="' + h(den) + '" style="height:48px;padding:0 10px;margin-top:5px;width:100%;box-sizing:border-box"></label></div>' +
    '<button type="button" class="btn" data-sko style="margin-top:14px">Xem khoảng này</button>');
  ov.querySelector('[data-sko]').onclick = function () {
    var a = ov.querySelector('[data-skt]').value, b = ov.querySelector('[data-skd]').value || a;
    if (!a) return toast('Chọn từ ngày nào trước.');
    if (b < a) { var c = a; a = b; b = c; }
    if (som && a < som) return toast('Chỉ xem được đơn lên từ ' + som.split('-').reverse().join('/') + ' tới nay.', 5000);
    if (b > addDays(a, 92)) return toast('Chọn khoảng không quá 92 ngày.');
    ov.remove(); xong(a, b);
  };
}
/* THUẦN: mã chỉ còn chữ và số, viết hoa (cùng phép với so_don_thuan.ma_tran). */
function sddMaTran(x) { return String(x || '').toUpperCase().replace(/[^A-Z0-9]/g, ''); }
/* THUẦN: đủ dài và có số thì coi là một mã đơn (cùng phép với so_don_thuan.giong_ma). */
function sddLaMa(tran) { return tran.length >= 5 && /[0-9]/.test(tran) && !/^(0|84)[0-9]{8,}$/.test(tran); }
/* THUẦN: các mã của một đơn: mã hiện trên thẻ; het thì thêm số chứng từ và mã xe, chỉ nằm trong chi tiết. */
function sddMangMa(r, ma) { var k = sddMaTran(ma); return sddCacMa(r, 1).some(function (m) { return m.indexOf(k) >= 0; }); }
function sddCacMa(r, het) {
  var v = r.vdo || {}, ds = [r.ma].concat((r.ma_nguon || []).map(function (x) { return x.ma; }));
  if (het) ds = ds.concat([r.pancake_id, r.so, r.nguon === 'dat_truoc' || r.nguon === 'si' || r.nguon === 'event' ? r.mo : '', v.name, v.ma_don, v.booking_id], r.ycsx_phieu || []);
  return ds.map(sddMaTran).filter(Boolean);
}
/* THUẦN: nhiều mã dán một lượt, cách nhau bằng dấu cách, dấu phẩy hay xuống dòng. Trống khi chữ gõ không phải nhiều mã:
   một mã có dấu cách, tên khách, số điện thoại viết rời (cùng phép với so_don_thuan.tach_ma). */
function sddNhieuMa(q) {
  var ds = String(q || '').trim().split(/[\s,;]+/).filter(Boolean), da = {};
  if (ds.length < 2 || /^\+?(0|84)[0-9]{8,10}$/.test(ds.join('')) || !ds.every(function (x) { return sddLaMa(sddMaTran(x)); })) return [];
  return ds.filter(function (x) { var k = sddMaTran(x); if (da[k]) return false; return (da[k] = 1); }).slice(0, 20);
}
function sddKhop(r, q) {
  var t = String(q || '').trim();
  if (!t) return true;
  var nhieu = sddNhieuMa(t);
  if (nhieu.length) return nhieu.some(function (x) { return sddMangMa(r, x); });
  var tran = sddMaTran(t), so = t.replace(/[^0-9]/g, '');
  /* Khách đọc mã nào cũng ra: mã web, tại quầy, sỉ, đơn đặt trước ERP, vận đơn, mã xe. Có gạch hay không đều được. */
  if (sddLaMa(tran) && sddCacMa(r, 1).some(function (m) { return m.indexOf(tran) >= 0; })) return true;
  if (so.length >= 3 && so.length === t.replace(/[\s.+-]/g, '').length) {
    return String(r.sdt || '').replace(/[^0-9]/g, '').indexOf(so) >= 0 || sddCacMa(r).some(function (m) { return m.indexOf(so) >= 0; });
  }
  return vgbKhop([r.ma, r.khach, r.dia_chi].concat((r.ma_nguon || []).map(function (x) { return x.ma; }), (r.mon || []).map(function (m) { return m.ten; })), t);
}
/* THUẦN: số cái của các món; món tính theo đơn vị khác (kg, hộp) không cộng chung với cái được. */
function sddDemCai(ds) { return ds.reduce(function (t, m) { return t + (m.dvt ? 0 : m.sl); }, 0); }
/* THUẦN: tổng số theo món của các dòng (bỏ đơn huỷ): bánh trước, đồ kèm (dĩa, nĩa, nến) sau, mỗi phần nhiều trước. */
function sddTongMon(rows) {
  var dem = {}, ra = [];
  (rows || []).forEach(function (r) {
    if (r.nhom === 'huy') return;
    (r.mon || []).forEach(function (m) {
      var k = m.ma || m.ten;
      if (!k) return;
      if (m.dvt) k += '|' + m.dvt;
      if (!dem[k]) { dem[k] = { ma: m.ma, ten: m.ten, dvt: m.dvt || '', sl: 0, anh: m.anh || '', kem: m.kem ? 1 : 0 }; ra.push(dem[k]); }
      dem[k].sl += Number(m.sl) || 0;
    });
  });
  return ra.sort(function (a, b) { return a.kem - b.kem || b.sl - a.sl || String(a.ten).localeCompare(String(b.ten)); });
}
function sddChipTt(r, kq) {
  var m = SDD_MAU[r.nhom] || SDD_MAU.gan;
  return '<span style="flex:none;background:' + m.nen + ';color:' + m.chu + ';border-radius:999px;padding:3px 10px;font-size:13px;font-weight:700;white-space:nowrap">' +
    h(dsNhanGon(sddNhanTt(r, kq))) + '</span>';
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
/* THUẦN: đơn chưa có khối gc (đọc từ bộ nhớ đệm bản cũ) thì dựng khối đơn giản từ hai ô chữ, không bỏ trống. */
function sddGc(r) {
  return r.gc || { banh: r.loi_chuc ? [{ chuc: r.loi_chuc, o: 0 }] : [], con: r.ghi_chu && r.ghi_chu !== r.loi_chuc ? r.ghi_chu : '' };
}
function sddChipMon(chu, dam) {
  return '<span style="flex:none;max-width:100%;box-sizing:border-box;border-radius:8px;padding:2px 8px;font-size:13px;font-weight:700;line-height:1.45;' + (String(chu).length < 19 ? 'white-space:nowrap;' : 'overflow-wrap:anywhere;') + (dam ? 'background:#0b2a33;color:#fff;border:1px solid #0b2a33' : 'background:#fff;color:#1d2939;border:1px solid #c7cdd6') + '">' + h(chu) + '</span>';
}
/* Đơn sỉ liệt kê đủ món, không gộp thành "và N bánh nữa" (anh Việt 30/12/2026 17:17).
   Món trên thẻ (anh Việt 30/12/2026: tên bánh "cũng cho thành chip hay làm sao nhìn cho dễ"): mỗi bánh một hàng có ảnh, tên đậm,
   cỡ, số lượng, màu là chip; lời chúc và thiệp nằm ngay dưới đúng bánh. Từ hai chiếc trở lên thì chip số lượng tô đậm. */
function sddMonThe(r) {
  var gc = sddGc(r), mon = (r.mon || []).map(function (m, i) { return { m: m, i: i }; }).filter(function (x) { return !x.m.an; });
  var banh = mon.filter(function (x) { return !x.m.kem; }), kem = mon.filter(function (x) { return x.m.kem; }), hien = sddChipNguon(r) ? banh : banh.slice(0, 3), ds = gc.banh || [];
  var cua = function (i) { return ds.filter(function (b) { return b.o === i; }); }, thay = hien.map(function (x) { return x.i; });
  /* Đơn 20 chiếc, 20 lời chúc: thẻ chỉ hiện hai phần đầu của mỗi bánh, còn lại đếm số, để nút việc không bị đẩy đi xa. */
  var gon = function (ds, ten) {
    return ds.slice(0, 2).map(function (b) { return vdGcBanh(b, 2, ten); }).join('') + (ds.length > 2 ? '<div data-sddgcthem style="font-size:13.5px;color:#475467;margin-top:5px">và ghi chú của ' + ds.slice(2).reduce(function (n, b) { return n + (b.sl || 1); }, 0) + ' chiếc nữa, bấm để xem đủ</div>' : '');
  };
  return vdGcDau(gc) + (mon.length ? '' : '<div style="display:flex;flex-direction:row;align-items:center;gap:9px;margin-top:6px">' + anhMon(r.anh) + '<span style="font-size:14px;color:#1d2939">Chưa có món</span></div>') +
    hien.map(function (x, k) {
      var m = x.m, sl = Number(m.sl) || 0;
      return '<div data-sddbanh style="display:flex;flex-direction:row;align-items:center;gap:9px;margin-top:6px">' + anhMon(m.anh || (k ? '' : r.anh)) +
        '<div style="flex:1;min-width:0;display:flex;flex-direction:row;flex-wrap:wrap;align-items:center;gap:4px 6px"><b style="font-size:15.5px;line-height:1.35;color:#0b2a33;overflow-wrap:anywhere">' + h(m.ten_ngan || m.ten) + '</b>' +
        (m.co ? sddChipMon(m.co) : '') + sddChipMon(vdSl(sl, m.dvt), sl > 1) + (m.mau ? sddChipMon('Màu ' + m.mau) : '') + '</div></div>' + gon(cua(x.i));
    }).join('') + (banh.length > hien.length ? '<div style="font-size:13.5px;color:#475467;margin-top:5px">và ' + (banh.length - hien.length) + ' bánh nữa, bấm để xem đủ</div>' : '') +
    /* Ghi chú không khớp bánh nào đang có thì phải ghi tên. Bánh bị ẩn vì đơn dài thì ghi chú của nó ở bảng xem đơn. */
    gon(ds.filter(function (b) { return b.o === null || b.o === undefined || (!banh.length && thay.indexOf(b.o) < 0); }), 1) +
    (kem.length ? vdGcKem('Đồ kèm', kem.map(function (x) { return { ten: x.m.ten_ngan || x.m.ten, sl: x.m.sl }; }), 1) : '') +
    vdGcCuoi(gc.con && gc.con === (r.vdo || {}).ly_do_loi ? Object.assign({}, gc, { con: '' }) : gc, 2);
}
function sddTenDiem(kq, ma) {
  var d = (kq.cac_diem || []).filter(function (x) { return x.ma === ma; })[0];
  return d ? d.ten : '';
}
/* THUẦN: một kiểu giờ cho cả màn: "08:30" thành 8h30, "07h" thành 7h, "15:00 - 17:00" thành 15h - 17h. */
function sddGioGon(g) {
  return String(g || '').replace(/\b0?(\d{1,2})(?::(\d{2})(?::\d{2})?|h(\d{2})?)(?![\d:])/g, function (x, gio, p1, p2) {
    var p = p1 || p2 || ''; return Number(gio) + 'h' + (p && p !== '00' ? p : '');
  });
}
/* Cụm không được ngắt giữa chừng khi xuống dòng: khung giờ, mã đơn, mã phiếu. */
function sddLien(x) { return '<span style="white-space:nowrap">' + h(x) + '</span>'; }
/* Mã đơn trong ô nổi bật, đứng đầu thẻ và đầu bảng xem đơn (anh Việt 27/12/2026 12:08). Mọi chỗ hiện mã ở màn này gọi hàm này. */
function sddMa(ma) {
  return ma ? '<b data-sddma style="display:inline-block;max-width:100%;box-sizing:border-box;padding:2px 9px;border-radius:8px;border:1.5px solid #0b2a33;background:#e8f9fc;color:#0b2a33;font-size:15px;line-height:1.35;letter-spacing:.2px;white-space:nowrap">' + h(ma) + '</b>' : '';
}
/* Hàng chip mã riêng của nơi khách đặt (mã web, số Pancake, phiếu tặng), ngay dưới mã chính: khách chỉ biết mã này
   (anh Việt 28/12/2026 09:31). Máy chủ dựng ở so_don_thuan.ma_nguon. */
function sddChipMa(ds, truoc) {
  if (!(ds || []).length && !truoc) return '';
  return '<div style="display:flex;flex-direction:row;flex-wrap:wrap;align-items:center;gap:4px 8px;margin-top:5px">' + (truoc || '') + (ds || []).map(function (x) {
    return '<span data-sddmanguon style="display:inline-block;max-width:100%;box-sizing:border-box;padding:2px 9px;border-radius:8px;border:1px solid #c7cdd6;background:#fff;color:#1d2939;font-size:13px;line-height:1.45;white-space:nowrap">' +
      h(x.nhan) + ' <b>' + h(x.ma) + '</b></span>';
  }).join('') + '</div>';
}
/* Hàng đầu: ô mã đơn, nguồn đơn (và người bán) bên cạnh. */
function sddHangMa(ma, them, moi) {
  return '<div style="display:flex;flex-direction:row;flex-wrap:wrap;align-items:center;gap:3px 8px;min-width:0">' + sddMa(ma) + (moi || '') +
    (them ? '<span style="font-size:13px;color:#667085">' + them + '</span>' : '') + '</div>';
}
/* Nhãn Chưa xem (anh Việt giao 29/12/2026): đơn vừa đặt phải thấy ngay. */
function sddMoi(r) { return !!r.moi && !(sdd.daMo || {})[r.khoa]; }
function sddChipMoi(r) {
  return sddMoi(r) ? '<span data-sddmoi title="Chưa nhân viên bán hàng nào mở đơn này" style="flex:none;background:#1d4ed8;color:#fff;border-radius:8px;padding:3px 9px;font-size:13px;font-weight:800;line-height:1.35;white-space:nowrap">Chưa xem</span>' : '';
}
/* THUẦN: "Đặt 10h25", "Đặt hôm qua 21h10", "Đặt 27/12 9h05". Đơn Pancake cũ chỉ biết lúc vào hệ thống thì ghi đúng như vậy. */
function sddLucDat(r, homNay) {
  var d = String(r.dat || ''), ng = d.slice(0, 10), p = ng.split('-');
  if (p.length !== 3) return '';
  var gio = d.length >= 16 ? sddGioGon(d.slice(11, 16)) : '';
  return (r.dat_vao ? 'Vào hệ thống ' : 'Đặt ') + [ng === String(homNay) ? '' : ng === addDays(homNay, -1) ? 'hôm qua' : p[2] + '/' + p[1], gio].filter(Boolean).join(' ');
}
/* Dòng nguồn đơn, Sales, lúc đặt, ai mở đầu tiên: đầu bảng xem đơn. */
/* Nguồn đơn. Đơn sỉ là chip tím để nhận ra ngay giữa các đơn lẻ (anh Việt 30/12/2026 17:38: "Chữ sỉ em cho thành 1 cái chip nhìn cho dễ"). */
/* THUẦN: nguồn đứng thành chip màu, thẻ liệt kê đủ món: đơn sỉ, đơn event. */
function sddChipNguon(r) {
  return r.nguon === 'si' ? { dau: 'data-sddchipsi', ten: 'Đơn sỉ', nen: '#ede9fe', chu: '#5b21b6' } : r.nguon === 'event' ? { dau: 'data-sddchipev', ten: 'Event', nen: '#fce7f3', chu: '#9d174d' } : null;
}
/* THUẦN: tiền còn phải thu của đơn event, người giao không thu. */
function sddTienEvent(r) {
  if (r.nguon !== 'event' || r.nhom === 'huy') return '';
  return !r.tien ? 'Chưa ghi giá gói' : !(r.con > 0) ? 'Đủ tiền' : r.tra_sau ? 'Trả sau ' + money(r.con) + 'đ' : 'Còn thu ' + money(r.con) + 'đ';
}
function sddChuThieuDc(r) { return r.nguon === 'event' ? 'Đơn chưa có nơi giao' : 'Quán chưa có địa chỉ giao'; }
function sddNguonNhan(r, nguon) {
  var c = sddChipNguon(r);
  return c ? '<b ' + c.dau + ' style="display:inline-block;padding:2px 10px;border-radius:999px;background:' + c.nen + ';color:' + c.chu + ';font-size:13px;line-height:1.45;white-space:nowrap">' + c.ten + '</b>' : h(nguon || '');
}
function sddNguonCt(r, nguon, homNay) {
  var x = r.mo_dau, dat = sddLucDat(r, homNay);
  return (sddChipNguon(r) ? sddNguonNhan(r) + ' ' : '') + [sddChipNguon(r) ? h(r.loai_event && r.loai_event !== 'Event' ? r.loai_event : '') : h(nguon), r.sales ? 'Sales: ' + h(r.sales) : '', dat ? sddLien(dat) : '',
    x ? 'Mở đầu tiên: ' + h(x.ten) + ' ' + sddLien((String(x.luc).slice(0, 10) === String(homNay) ? '' : x.luc.slice(8, 10) + '/' + x.luc.slice(5, 7) + ' ') + sddGioGon(x.luc.slice(11, 16))) : ''].filter(Boolean).join(' · ');
}
/* Nhân viên bán hàng mở đơn hay bấm việc trên đơn thì tắt nhãn Chưa xem cho mọi người. Máy chủ quyết ai được tính (giám đốc, kế toán xem thì
   nhãn giữ nguyên). Ghi hỏng thì nhãn còn đó, lần sau mở lại ghi. */
async function sddGhiMo(r) {
  if (!sddMoi(r) || !(r.xem || []).length || sdd.dangGhi[r.khoa]) return;
  /* Đang ghi khác với đã mở: màn vẽ lại lúc đang chờ thì nhãn vẫn còn, ghi hỏng không phải trả lại gì (Codex, PR 1195). */
  sdd.dangGhi[r.khoa] = 1;
  try { if (((await api('vagabond.so_don.da_mo', { xem: r.xem[0] })) || {}).ghi) sdd.daMo[r.khoa] = 1; } catch (e) { }
  delete sdd.dangGhi[r.khoa];
  if (sddMoi(r)) return;
  Array.prototype.forEach.call(document.querySelectorAll('[data-sddthe]'), function (o) {
    var c = o.getAttribute('data-sddthe') === r.khoa && o.querySelector('[data-sddmoi]');
    if (c && c.parentNode) c.parentNode.removeChild(c);
  });
  var so = document.querySelector('[data-sddsap="moi"]');
  if (so && sdd.kq) so.innerHTML = sddChuSapMoi(sddDemMoi(sdd.kq));
}
/* THUẦN: số đơn mới của điểm đang chọn, mọi ngày nhận từ hôm nay. */
function sddDemMoi(kq) {
  return (kq.rows || []).filter(function (r) { return sddMoi(r) && String(r.ngay) >= String(kq.hom_nay) && sddDungDiem(r, sdd.diem); }).length;
}
function sddSoSap(ten, n, chu, nen) {
  return n ? (chu ? ' ' : '') + '<b ' + ten + ' style="display:inline-block;white-space:nowrap;background:' + nen + ';color:#fff;border-radius:999px;padding:1px ' + (chu ? 9 : 6) + 'px;font-size:13px;margin-left:4px">' + n + chu + '</b>' : '';
}
function sddChuSapMoi(n) { return sddLien('Khách mới đặt') + sddSoSap('data-sddsomoi', n, ' chưa xem', '#1d4ed8'); }
/* Phát sinh trong ngày (anh Việt 29/12/2026): đơn đặt ngày nào giao đúng ngày đó, kiểu đơn gấp. Máy chủ chốt ở so_don_thuan.trong_ngay.
   Số trên tab là đơn hôm nay còn phải làm của điểm đang chọn. */
function sddDemGap(kq) {
  return sddConLam((kq.rows || []).filter(function (r) { return r.trong_ngay && String(r.ngay) === String(kq.hom_nay) && sddDungDiem(r, sdd.diem); })).length;
}
function sddChuSapGap(n) { return 'Phát sinh <span style="white-space:nowrap">trong ngày' + sddSoSap('data-sddsogap', n, '', '#b42318') + '</span>'; }
/* Đang xem tab Phát sinh trong ngày không. Đang chọn đơn để gộp chuyến, để in thì tab ẩn nên không lọc ngầm. */
function sddXemGap() { return sdd.sap === 'gap' && !sdd.chon; }
/* Ba tab, nằm sát trên danh sách. Khách mới đặt xem mọi ngày nhận: ba phần tư đơn vừa đặt là giao ngày khác. */
function sddHangSap(kq) {
  return '<div class="sdd-sap" role="group" aria-label="Cách xem đơn">' + [['ngay', 'Theo ngày giao'], ['gap', sddChuSapGap(sddDemGap(kq))], ['moi', sddChuSapMoi(sddDemMoi(kq))]].map(function (x) {
    var on = sdd.sap === x[0];
    return '<button type="button" data-sddsap="' + x[0] + '" aria-pressed="' + on + '"' + (on ? ' class="on"' : '') + '>' + x[1] + '</button>';
  }).join('') + '</div>';
}
function sddSapNho() { try { return localStorage.getItem('vgb_sdd_sap') === 'moi' ? 'moi' : 'ngay'; } catch (e) { return 'ngay'; } }
/* Ngày nhận mở sẵn của cách sắp xếp đang chọn. */
function sddNgayMac() { return sdd.sap === 'moi' ? '' : 'hom_nay'; }
function sddDatSap(k) {
  if (sdd.sap === k) return;
  var mac = sddNgayMac();
  sdd.sap = k;
  /* Tab lọc bớt đơn thì không nhớ: mở lại màn phải thấy đủ đơn. */
  if (k !== 'gap') try { localStorage.setItem('vgb_sdd_sap', k); } catch (e) { }
  /* Đang ở ngày mở sẵn thì đổi theo; người dùng tự chọn ngày khác thì giữ. */
  if (!sdd.tu && !sdd.len && sdd.ngay === mac) sdd.ngay = sddNgayMac();
}
/* Tối đa n dòng rồi ba chấm, không cắt đứt giữa chữ. */
function sddGonDong(n, x) { return '<span style="display:-webkit-box;-webkit-line-clamp:' + n + ';-webkit-box-orient:vertical;overflow:hidden">' + x + '</span>'; }
/* THUẦN: giờ bắt đầu to, giờ kết thúc nhỏ ở cột giờ ("13h - 15h" thành 13h / 15h). */
function sddGioCot(g) {
  var p = sddGioGon(g).split(/\s*-\s*/);
  if (!g) return '<b style="font-size:13px">Chưa có&nbsp;giờ</b>';
  return '<b style="font-size:17px">' + h(p[0]) + '</b>' + (p.length > 1 && p[1] ? '<span>' + h(p[1]) + '</span>' : '');
}
/* THUẦN: ai đang giữ đơn để giao: nhân viên của tiệm, hoặc hãng xe. */
function sddNguoiGiao(r) {
  var v = r.vdo || {};
  if (v.shipper) return { k: v.shipper, ten: r.nguoi_giao || v.shipper };
  return VD_HANG_XE.indexOf(v.kenh) >= 0 ? { k: 'kenh:' + v.kenh, ten: v.kenh } : { k: '', ten: '' };
}
/* THUẦN (trừ vai đang đăng nhập): việc kế tiếp của đơn, là nút duy nhất trên dòng. null là không có việc. */
function sddViec(r) {
  var v = r.vdo;
  if (r.nhom === 'xong' || r.nhom === 'huy') return null;
  if (sddRieng(r)) return { k: 'goc', chu: r.cho_xep ? 'Chốt ngày giao' : r.cho_phi ? 'Điền phí giao' : 'Mở đơn' };
  if (r.cho_hoa_don) return { k: 'goc', chu: 'Xuất hoá đơn', chinh: 1 };
  if (r.nhom === 'xu') return isSales() ? { k: 'gan', chu: 'Giao lại', chinh: 1 } : null;
  /* Đơn vừa chưa trả vừa chưa phân công: việc chính là phân công, gửi lại mã QR là nút phụ (sddViecPhu). */
  if (r.nhom === 'tra' && !(isSales() && sddTrongO(r, 'gan'))) return sddViecTra(r);
  if (r.nhom === 'lay') return { k: 'lay', chu: 'Khách đã lấy', chinh: 1 };
  /* Xe hãng đã chở đi mà chưa ghi cuốc nào: nhắc ghi, không thì sao kê về không khớp được (01/01/2027). */
  if (r.nhom === 'dang' && isSales() && v && VD_HANG_XE.indexOf(v.kenh) >= 0 && !v.booking_id && !v.cuoc_ngoai && !(sddTrongO(r, 'tra') && sddViecTra(r))) return { k: 'xe', chu: 'Ghi cuốc xe', chinh: 1 };
  if (r.nhom === 'dang') return (sddTrongO(r, 'tra') && sddViecTra(r)) || (vdCoTheoDoi(v) ? { k: 'td', chu: 'Link theo dõi' } : null);
  /* Khách hẹn tự lấy mà chưa gắn điểm: quầy vẫn trao bánh được, không phải chờ Sales. */
  if (!isSales()) return r.tu_lay && v ? { k: 'lay', chu: 'Khách đã lấy', chinh: 1 } : null;
  /* Đã chọn hãng xe mà chưa đặt được chuyến: việc còn lại là gọi xe. */
  return v && VD_GOI_XE[v.kenh] && !v.booking_id ? { k: 'xe', chu: v.kenh === 'Ahamove' ? 'Gọi xe' : 'Ghi cuốc xe', chinh: 1 } : { k: 'gan', chu: 'Phân công giao hàng', chinh: 1 };
}
/* THUẦN: việc đòi tiền của đơn chưa trả. */
function sddViecTra(r) { return r.don_erp ? { k: 'qr', chu: 'Gửi lại mã QR' } : r.man === 'HTK' && r.mo ? { k: 'goc', chu: 'Mở chat' } : null; }
function sddViecPhu(r) {
  var x = r.nhom === 'tra' && isSales() && sddTrongO(r, 'gan') ? sddViecTra(r) : null;
  return x && x.k === 'qr' ? { k: 'qr', chu: 'Mã QR' } : x;
}
/* Hai nút trên một đơn đi thành một khối: đứng cạnh nhau, máy hẹp quá thì mỗi nút trọn một hàng, không so le. */
function sddHaiNut(phu, vi) {
  var st = ';flex:1 1 auto;padding:0 12px';
  return '<div data-sddhainut style="display:flex;flex-direction:row;flex-wrap:wrap;gap:8px;min-width:0">' + sddNut(phu.k, phu.chu, 0, st) + sddNut(vi.k, vi.chu, vi.chinh, st) + '</div>';
}
function sddNut(viec, chu, chinh, them) {
  return '<button type="button" data-sddviec="' + viec + '" style="flex:none;display:inline-flex;align-items:center;justify-content:center;min-height:44px;margin:0;padding:0 15px;border-radius:999px;font:inherit;font-size:14.5px;font-weight:700;white-space:nowrap;cursor:pointer;' +
    (chinh ? 'background:#0b2a33;color:#fff;border:1.5px solid #0b2a33' : 'background:#fff;color:#0b2a33;border:1.5px solid #cfd6de') + (them || '') + '">' + chu + '</button>';
}
/* THUẦN: "Còn 40 phút", "Quá giờ 1 giờ 5 phút". */
function sddConPhut(n) {
  var a = Math.abs(n), g = Math.floor(a / 60), p = a % 60, chu = (g ? g + ' giờ' : '') + (g && p ? ' ' : '') + (p || !g ? p + ' phút' : '');
  return n > 0 ? 'Còn ' + chu : n === 0 ? 'Tới giờ' : 'Quá giờ ' + chu;
}
/* Dấu chống nhầm dưới tên khách (anh Việt chọn 27/12/2026): tới giờ chưa có người, đơn vừa đổi, trùng khách, hộp đã kiểm. */
function sddDauNham(r, trongDon) {
  var v = r.vdo || {}, d = [], dong = function (mau, chu) { return '<div style="color:' + mau + ';font-size:13.5px;font-weight:700;line-height:1.45;margin-top:2px;overflow-wrap:anywhere">' + chu + '</div>'; };
  if (r.con_phut !== undefined && r.con_phut !== null) d.push(dong('#b42318', '⏰ ' + sddConPhut(Number(r.con_phut)) + (r.tu_lay ? ', chưa gắn điểm khách lấy' : ', chưa có người giao')));
  if (r.quen === 'khong_gio') d.push(dong('#b42318', '⚠️ Đơn không ghi giờ, chưa có người giao'));
  if (r.quen === 'hom_qua') d.push(dong('#b42318', '⚠️ Đơn hôm qua, chưa có ai nhận giao'));
  if (v.lech_diem && r.nhom !== 'xong' && r.nhom !== 'huy') d.push(dong('#b42318', '⚠️ Đơn ghi lấy tại ' + h(v.lech_diem.don) + ', đang phân công ở ' + h(v.lech_diem.gan) + '. Hỏi lại khách'));
  if (sddThieuDiaChi(r)) d.push(dong('#b42318', '📍 ' + sddChuThieuDc(r)));
  if (v.tien) d.push(dong('#93370d', '💰 Người giao nhờ kiểm lại tiền'));
  if (v.doi && !trongDon) d.push(dong('#93370d', '🔁 Đổi sau khi ' + h(v.doi.viec) + ': ' + v.doi.ds.map(function (x) { return h(x.nhan.toLowerCase()); }).join(', ')));
  if (Number(r.tra_lai) > 0) d.push(dong('#b42318', '💸 Trả lại khách ' + money(r.tra_lai) + ' đ'));
  if (r.con_phut_tra !== undefined && r.con_phut_tra !== null) d.push(dong('#b42318', '💳 ' + (r.con_phut === undefined || r.con_phut === null ? sddConPhut(Number(r.con_phut_tra)) + ', khách' : 'Khách') + ' chưa trả tiền'));
  else if (r.nhom !== 'tra' && sddTrongO(r, 'tra')) d.push(dong('#93370d', '⏳ Khách chưa trả tiền'));
  if (r.cung_so) d.push(dong('#1d4ed8', '👥 ' + r.cung_so + ' đơn cùng số ...' + h(r.sdt4)));
  if (r.trung_ten) d.push(dong('#1d4ed8', '👥 Trùng tên khách, ' + (r.sdt4 ? 'số ...' + h(r.sdt4) : 'đơn này chưa có số')));
  if (r.nhom !== 'xong' && r.nhom !== 'huy') {
    if (v.hop === 1) d.push(dong('#15803d', '✅ Đã kiểm hộp'));
    if (v.hop === 2) d.push(dong('#93370d', '📦 Bánh đổi sau khi kiểm hộp, kiểm lại'));
  }
  return d.join('');
}
/* v1162: gợi ý người giao, hãng xe (máy chủ tính ở goi_y_giao). Dòng chỉ nêu tên, lý do nằm trong bảng Phân công. */
function sddGoiY(r) {
  if (!(r.gy || []).length || !sddTrongO(r, 'gan') || !isSales()) return '';
  return '<div data-sddgoiy style="font-size:13.5px;color:#0b5c6e;line-height:1.45;margin-top:6px;overflow-wrap:anywhere">💡 Gợi ý: ' + r.gy.map(function (g) { return '<b>' + h(g.ten) + '</b>'; }).join(' hoặc ') + '</div>';
}
/* v821 thẻ đơn kiểu A (anh Việt chọn 15/12/2026), v1097 thêm nút việc kế tiếp: cột giờ tô màu nhóm
   việc, bên phải khách, ảnh món, món, lời chúc, nơi giao, tiền thu hoặc người giao, nguồn và mã đơn. */
function sddThe(r, kq) {
  var m = SDD_MAU[r.nhom] || SDD_MAU.gan, v = r.vdo || {}, chon = sdd.chon, vi = chon ? null : sddViec(r), phu = chon ? null : sddViecPhu(r), ai = sddNguoiGiao(r);
  var daChon = chon ? !!chon.ds[sddKhoaChon(r)] : sdd.mo === r.khoa;
  var noi = r.tu_lay || r.nhom === 'lay' ? (sddTrongO(r, 'gan') ? '🏬 Khách hẹn tự lấy' : '🏬 Tự lấy') + (sddTenDiem(kq, v.diem_pickup || r.diem) ? ' tại ' + h(sddTenDiem(kq, v.diem_pickup || r.diem)) : '')
    : '📍 ' + (r.dia_chi ? h(r.dia_chi) : 'Giao tận nơi');
  var dau = [v.goi_truoc ? '📞 Gọi trước' : '', v.chup_truoc ? '📷 Gửi ảnh trước' : '', v.tre_khung_gio ? '⚠️ Dễ trễ giờ' : '',
    v.bao_quan === 'Đông' ? '🧊 Hàng đông' : v.bao_quan === 'Mát' ? '❄️ Hàng mát' : '', v.tt_chung_tu === 'Đã huỷ' ? '⛔ Phiếu gốc đã huỷ' : '',
    v.chuyen ? '🧺 ' + v.chuyen : ''].filter(Boolean).map(function (x) { return sddChipMon(x); }).join('');
  return '<div class="card' + vdNhay(v.xn) + '" data-sddthe="' + h(r.khoa) + '" role="button" tabindex="0" data-phim="1"' + (daChon ? ' aria-current="true"' : '') + ' style="padding:0;cursor:pointer;min-height:44px;display:flex;flex-direction:row;overflow:hidden' +
    (daChon ? ';outline:2.5px solid #0b7c93;outline-offset:-1px' : '') + '">' +
    '<div style="flex:none;width:68px;background:' + m.nen + ';color:' + m.chu + ';display:flex;flex-direction:column;align-items:center;justify-content:center;gap:1px;font-size:13px;padding:10px 2px;text-align:center;line-height:1.15">' +
    (sddXepMoi() ? '<b data-sddngaynhan style="font-size:13px;margin-bottom:3px;white-space:nowrap">' + h(sddNgayNgan(r.ngay, kq.hom_nay)) + '</b>' : '') + sddGioCot(r.gio) + '<span aria-hidden="true" style="margin-top:4px">' + (chon ? (daChon ? '☑️' : '⬜') : m.ic) + '</span></div>' +
    '<div style="flex:1;min-width:0;padding:10px 12px">' +
    '<div style="display:flex;justify-content:space-between;align-items:flex-start;gap:6px">' +
    sddHangMa(r.ma, '', sddChipMoi(r)) + sddChipTt(r, kq) + '</div>' + sddChipMa(r.ma_nguon, (sddChipNguon(r) ? sddNguonNhan(r) : '') + '<span style="font-size:13px;color:#667085">' + sddLien([sddChipNguon(r) ? (r.loai_event && r.loai_event !== 'Event' ? r.loai_event : '') : r.nhan_nguon, sddLucDat(r, kq.hom_nay)].filter(Boolean).join(' · ')) + '</span>') +
    '<div style="font-size:15.5px;font-weight:800;color:#0b2a33;margin-top:5px;overflow-wrap:anywhere">' + h(r.khach || 'Khách') + '</div>' + (r.ten_event ? '<div data-sddtenev style="font-size:14px;color:#475467;overflow-wrap:anywhere">' + h(r.ten_event) + '</div>' : '') + sddDauNham(r) +
    /* Ảnh món (2b.4, Codex #783): có tên món thì có ảnh, thiếu ảnh giữ ô 🍰. */
    vdChipXn(v.xn, 1) +
    sddMonThe(r) + sddChipCo(r) +
    '<div style="font-size:13.5px;color:#475467;margin-top:6px;line-height:1.5;overflow-wrap:anywhere">' + sddGonDong(4, noi) +
    (v.ly_do_loi && (r.nhom === 'xu' || r.nhom === 'gan') ? '<div style="color:#b42318;font-weight:700">' + h(v.ly_do_loi) + '</div>' : '') +
    '</div>' +
    sddGoiY(r) +
    /* Tiền thu và nút không vừa một hàng (390 px) thì nút xuống dòng, không đè lên số tiền. */
    '<div style="display:flex;flex-direction:row;flex-wrap:wrap;align-items:center;justify-content:flex-end;gap:8px;margin-top:6px">' +
    '<div style="flex:1 1 0;min-width:min-content;font-size:13px;color:#667085;line-height:1.5;display:flex;flex-direction:row;flex-wrap:wrap;align-items:center;gap:5px 8px">' + dau +
    (Number(r.thu) > 0 ? '<b style="color:#1d2939;font-size:14px;white-space:nowrap">💵 Thu ' + money(r.thu) + 'đ</b>' : '') +
    (r.cong_no && r.nhom !== 'huy' ? '<b data-sddcongno style="color:#1d2939;font-size:14px;white-space:nowrap">📒 Công nợ</b>' : '') +
    (sddTienEvent(r) ? '<b data-sddtienev style="color:' + (r.con > 0 && !r.tra_sau ? '#93370d' : '#1d2939') + ';font-size:14px;white-space:nowrap">💰 ' + sddTienEvent(r) + '</b>' : '') +
    (r.cho_phi ? '<b data-sddchophi style="color:#b42318;font-size:14px;white-space:nowrap">Chưa có phí giao</b>' : '') +
    (ai.ten ? '<b style="color:#1d2939;font-size:14px">🛵 ' + h(ai.ten) + '</b>' : '') +
    (sddThieuDiem(r) ? '<b style="color:#b45309;white-space:nowrap">Chưa rõ điểm</b>' : '') + sddYcChip(r) + '</div>' +
    (phu ? sddHaiNut(phu, vi) : vi ? sddNut(vi.k, vi.chu, vi.chinh) : '') + '</div>' +
    '</div></div>';
}
/* #793 (Bán hàng trực tiếp): đơn CÒN PHẢI LÀM là mọi đơn chưa giao xong và chưa huỷ (kể cả đơn
   tạm dừng vì lỗi: vẫn giữ bánh). Đã giao và đã huỷ chỉ nằm trong tổng của kỳ, không vào số cần
   làm, không vào lượng cần chuẩn bị, không vào tiền cần thu. */
function sddConLam(rows) { return (rows || []).filter(function (r) { return r.nhom !== 'xong' && r.nhom !== 'huy'; }); }
/* THUẦN: phạm vi đang xem bằng chữ (ngày, điểm, nguồn), để số tổng và câu rỗng nói rõ đang đếm trong đâu. */
function sddPhamVi(kq) {
  var ten = function (ds) { return function (k) { return ((ds || []).filter(function (x) { return x.k === k; })[0] || { ten: k }).ten; }; };
  var ngay = sdd.tu ? 'ngày ' + locGonKhoang(sdd.tu, sdd.den || sdd.tu) : !sdd.ngay && sdd.len ? 'mọi ngày nhận'
    : ((sddKhoangNgay().filter(function (x) { return x.k === sdd.ngay; })[0] || { ten: 'mọi ngày tới' }).ten);
  var p = [(sddXemGap() ? 'phát sinh trong ngày, nhận ' : '') + String(ngay).charAt(0).toLowerCase() + String(ngay).slice(1)];
  p.push(sdd.diem ? locChu(sdd.diem, function (k) { return k === SDD_CHUA_RO ? 'chưa rõ điểm' : sddTenDiem(kq, k) || k; }) : 'mọi điểm');
  if (sdd.nguon) p.push(locChu(sdd.nguon, ten(kq.nguon)));
  if (sdd.nguoi) p.push(locChu(sdd.nguoi, function (k) {
    return k === SDD_CHUA_GIAO ? 'chưa có người giao' : ((kq.rows || []).map(sddNguoiGiao).filter(function (x) { return x.k === k; })[0] || { ten: 'người giao đang chọn' }).ten;
  }));
  if (sdd.gio) p.push(locChu(sdd.gio, ten(SDD_BUOI)));
  if (sdd.nhan) p.push(locChu(sdd.nhan, ten(SDD_NHAN)));
  if (sdd.dau) p.push(locChu(sdd.dau, ten(SDD_DAU)));
  if (sdd.co) p.push(sdd.co === 'roi' ? 'đã in cờ' : 'chưa in cờ');
  if (sdd.sales) p.push('đơn của ' + locChu(sdd.sales, function (k) { return k === SDD_CHUA_GIAO ? 'chưa rõ nhân viên' : k; }));
  if (sdd.khach) p.push(locChu(sdd.khach, ten(SDD_KHACH)));
  if (sdd.len) p.push('lên đơn ' + (sdd.len.indexOf('~') > 0 ? locGonKhoang(sdd.len.split('~')[0], sdd.len.split('~')[1]) : ten(SDD_LEN)(sdd.len)));
  return p.join(', ');
}
/* Thẻ đầu màn (2b.6): sáu ô số theo nhóm việc của phần đang lọc, bấm ô nào thì danh sách chỉ còn
   nhóm đó, bấm lại là bỏ. Đơn đã huỷ xem ở bộ lọc Trạng thái. Dưới là tiền còn thu và số bánh cần làm. */
/* v1198: một nút in cờ cho mọi đơn đang xem có lời chúc, một nút gõ hoặc dán tay cho cờ không theo đơn. */
function sddNutCo(rows, demCo) {
  var x = sddCoChon(rows), n = x.n, k = ';border-color:#0b7c93;color:#0b5c6e;min-height:46px;flex:1 1 ';
  /* Hai chip Chưa in cờ, Đã in cờ (anh Việt 29/12/2026): bấm để lọc, bấm lại là bỏ. Số đếm trên phần đã qua các bộ lọc khác. */
  var chip = demCo && (demCo.chua || demCo.roi || sdd.co) ? '<div role="group" aria-label="Cờ bánh" style="display:flex;flex-direction:row;gap:8px;margin-top:10px">' + SDD_CO.map(function (c) {
    var on = sdd.co === c.k;
    return coNut('data-sddco="' + c.k + '" aria-pressed="' + on + '"', c.ic + ' ' + c.ten + ' <b>' + (demCo[c.k] || 0) + '</b>', ';flex:1 1 0;padding:0 6px' + (on ? CO_DANG : ''));
  }).join('') + '</div>' : '';
  return chip + '<div style="display:flex;flex-direction:row;flex-wrap:wrap;gap:8px;margin-top:10px">' + (n ? coNut('data-sddinco="1"', '🖨️ ' + (x.lai ? 'In lại cờ · ' : 'In cờ · ') + n + ' đơn', k + '140px') : '') + coNut('data-conhanh="1"', '+ Tạo cờ nhanh', k + '140px') + '</div>';
}
/* v1342: cả trăm đơn thì ô nhấp nháy có khi nằm khuất dưới. Một dòng đầu màn, bấm là chỉ còn các đơn khách xin đổi, bấm lại là hết lọc. */
function sddDongDoi(n) {
  var dang = sdd.dau === 'xndoi';
  if (!n && !dang) return '';
  return '<button type="button" data-sdddoi="1" aria-pressed="' + dang + '" class="sdd-tre" style="display:flex;align-items:center;gap:9px;width:auto;min-height:46px;' +
    'padding:6px 16px 6px 8px;border-radius:999px;border:0;background:#fee4e2;color:#912018;font:inherit;text-align:left;cursor:pointer">' +
    '<span style="flex:none;min-width:32px;height:32px;padding:0 6px;box-sizing:border-box;border-radius:16px;background:#b42318;color:#fff;display:flex;align-items:center;justify-content:center;font-size:15.5px;font-weight:800">' + n + '</span>' +
    '<b style="flex:1;min-width:0;font-size:15px;font-weight:700">khách xin đổi giờ, địa chỉ</b><span style="flex:none;font-size:14px;font-weight:700">' + (dang ? 'Xem hết' : 'Xem ›') + '</span></button>';
}
function sddTomTat(rows, kq, soQuen, demCo, soDoi) {
  var con = sddConLam(rows), dem = sddDemO(rows), haiO = con.filter(function (r) { return (r.o || []).length > 1; });
  var o = (kq.nhom || []).filter(function (t) { return t.k !== 'huy'; }).map(function (t) {
    var m = SDD_MAU[t.k], n = dem[t.k] || 0, chon = sdd.tt === t.k;
    /* Không dùng lớp btn: giao diện mới cho .btn chiếm trọn hàng, lưới thành một cột. */
    return '<button type="button" data-sddso="' + h(t.k) + '" aria-pressed="' + chon + '" style="margin:0;min-height:62px;padding:8px 3px;text-align:center;display:block;width:100%;min-width:0;' +
      'border-radius:13px;cursor:pointer;font:inherit;background:' + (chon ? m.nen : '#fff') + ';border:' + (chon ? '2px solid ' + m.mau : '1.5px solid #d7dce5') + '">' +
      '<b style="display:block;font-size:20px;font-weight:800;line-height:1.2;color:' + (n ? m.mau : '#667085') + '">' + n + '</b>' +
      '<span style="display:block;font-size:13px;color:#344054;white-space:nowrap">' + h(t.ten) + '</span></button>';
  }).join('');
  var thu = sddTongThu(con), dem2 = { b: 0, k: 0 };
  sddTongMon(con).forEach(function (m) { dem2[m.kem ? 'k' : 'b'] += sddDemCai([m]); });
  /* Nút ghi số bánh thật; dĩa, nĩa, nến đếm riêng trong bảng mở ra. */
  var chuan = dem2.b ? vdSoLuong(dem2.b) + ' bánh' : dem2.k ? vdSoLuong(dem2.k) + ' đồ kèm' : '';
  /* Một dòng đỏ nhạt, số đơn trong vòng đỏ (anh Việt chọn kiểu B 30/12/2026). Nghĩa đầy đủ ở nhãn đọc và sổ tay. */
  return (soQuen ? '<button type="button" data-sddquen="1" class="sdd-tre" aria-label="' + soQuen + ' đơn có thể quên giao, sát giờ hẹn mà chưa ai nhận giao. Xem" style="display:flex;align-items:center;gap:9px;width:auto;min-height:46px;' +
      'padding:6px 16px 6px 8px;border-radius:999px;border:0;background:#fee4e2;color:#912018;font:inherit;text-align:left;cursor:pointer">' +
      '<span style="flex:none;min-width:32px;height:32px;padding:0 6px;box-sizing:border-box;border-radius:16px;background:#b42318;color:#fff;display:flex;align-items:center;justify-content:center;font-size:15.5px;font-weight:800">' + soQuen + '</span>' +
      '<b style="flex:1;min-width:0;font-size:15px;font-weight:700">đơn có thể quên giao</b><span style="flex:none;font-size:14px;font-weight:700">Xem ›</span></button>' : '') + sddDongDoi(soDoi) +
    '<div class="card" style="padding:12px 13px"><div class="sdd-so">' + o + '</div>' +
    '<div class="sdd-tong"><div data-sddphamvi><b data-sddcon>' + con.length + ' đơn còn phải làm</b> trong ' + rows.length + ' đơn ' + h(sddPhamVi(kq)) +
    (haiO.length ? '<span data-sddhaio>. ' + haiO.length + ' đơn chưa trả tiền được đếm ở hai ô.</span>' : '') + '</div>' +
    '<div class="sdd-tien"><span>Còn thu <b style="color:#1d2939">' + money(thu) + 'đ</b></span>' +
    (chuan ? '<button type="button" data-sddmon="1" style="margin:0;min-height:44px;padding:0 2px;border:0;background:none;font:inherit;color:#475467;cursor:pointer">Cần chuẩn bị <b style="color:#0b7c93">' + chuan + ' ›</b></button>' : '') +
    '</div></div>' + sddNutCo(rows, demCo) +
    /* v1227: khách gọi hỏi còn bánh gì thì tra ngay ở đây, không phải rời màn sang Kiểm bánh. */
    '<div style="display:flex;margin-top:8px">' + coNut('data-sddbanh="1"', '🎂 Bánh có sẵn hôm nay', ';flex:1;border-color:#0b7c93;color:#0b5c6e;min-height:46px') + '</div></div>';
}
function sddVeDs(rows, kq) {
  var ds = rows.filter(function (r) { return sddKhop(r, sdd.tim); }), nhieu = sddNhieuMa(sdd.tim);
  if (nhieu.length) return sddVeNhieuMa(nhieu, ds, kq);
  /* Khách gọi hỏi đơn ngày khác thì vẫn phải ra: tìm thêm trong mọi đơn đã đọc, ghi rõ là ngoài phần đang lọc.
     Đang chọn nhiều đơn thì không, để khỏi gộp nhầm ngày. */
  var ngoai = sdd.tim && !sdd.chon ? (kq.rows || []).filter(function (r) { return rows.indexOf(r) < 0 && sddKhop(r, sdd.tim); }) : [];
  if (ngoai.length) return (ds.length ? sddVeNgay(ds, kq) : '') +
    '<div data-sddngoai style="font-size:14px;color:#1d2939;margin:16px 16px 4px;line-height:1.5"><b>' + ngoai.length + ' đơn khớp ở ngày hoặc bộ lọc khác</b>' +
    (ds.length ? '' : '. Trong ' + h(sddPhamVi(kq)) + ' không có đơn nào khớp') + (ngoai.length > 20 ? '. Đang hiện 20 đơn đầu, gõ thêm để ra đúng đơn' : '') + '</div>' +
    sddVeNgay(ngoai.slice(0, 20), kq);
  if (!ds.length) {
    var coLoc = sddCoLoc();
    /* Đã tìm ra đơn ở ngày khác thì thôi câu "không có đơn nào khớp". */
    if (!sdd.chon && sdd.xa && sdd.xa.q === sdd.tim && (sdd.xa.ds || []).length) return sddVeXa(sdd.tim);
    if (sddXemGap() && !sdd.tim) return '<div class="card"><div class="emp" style="padding:24px"><div class="e1">📒</div><div>Phần đang xem chưa có đơn nào vừa đặt vừa nhận trong cùng một ngày.</div></div></div>';
    return (sdd.chon || !sddLaMa(sddMaTran(sdd.tim)) ? '' : sddVeXa(sdd.tim)) + '<div class="card"><div class="emp" style="padding:24px"><div class="e1">📒</div><div>' +
      (coLoc ? 'Không có đơn nào khớp bộ lọc trong ' + h(sddPhamVi(kq)) + (sdd.tt ? ', trạng thái ' + h(locChu(sdd.tt, function (k) { return ((kq.nhom || []).filter(function (t) { return t.k === k; })[0] || { ten: k }).ten; })) : '') +
        (sdd.tim ? ', tìm "' + h(sdd.tim) + '"' : '') + '. Bấm Mọi ngày tới, Mọi điểm, Mọi nguồn hoặc Tất cả để xem hết.' :
        'Chưa có đơn nào trong khoảng ngày này. Đơn lên từ Madeleine, trang đặt bánh, bánh thiết kế riêng và đơn sỉ đều hiện ở đây theo ngày nhận.') +
      '</div></div></div>';
  }
  return (sdd.chon ? sddHangChon(ds) : '') + sddVeNgay(ds, kq);
}
/* Dán nhiều mã: ra đủ các đơn đó, không xét bộ lọc nào; mã chưa thấy thì hỏi máy chủ ở mọi ngày. Đang chọn nhiều đơn để gộp, để in
   thì chỉ lấy trong phần đang xem, để khỏi gộp nhầm ngày. */
function sddVeNhieuMa(ma, ds, kq) {
  var co = sdd.chon ? ds : (kq.rows || []).filter(function (r) { return sddKhop(r, sdd.tim); });
  var thieu = ma.filter(function (x) { return !co.some(function (r) { return sddMangMa(r, x); }); });
  /* Máy chủ trả lời rồi thì nói luôn kết quả cả ở ngày khác, để biết đủ hay còn thiếu mã nào. */
  var q = thieu.join(' '), xa = !sdd.chon && thieu.length && sdd.xa && sdd.xa.q === q && sdd.xa.ds ? sdd.xa : null;
  var mat = sdd.chon ? thieu : xa ? (xa.ds.length ? xa.thieu || [] : thieu) : [];
  return '<div data-sddnhieuma style="font-size:14px;color:#1d2939;margin:14px 16px 8px;line-height:1.5"><b>Tìm ' + ma.length + ' mã: thấy ' + (co.length + (xa ? xa.ds.length : 0)) + ' đơn' + (sdd.chon ? ' trong phần đang xem' : '') + '</b>' +
    (mat.length ? '<div style="color:#b42318;font-weight:700">Không thấy: ' + mat.map(sddLien).join(', ') + '</div>' : '') + '</div>' +
    (sdd.chon ? sddHangChon(co) : '') + sddVeNgay(co, kq) + (thieu.length && !sdd.chon && !(xa && !xa.ds.length) ? sddVeXa(q) : '');
}
/* Mã khách đọc không có trong khoảng ngày đang xem (thường là đơn đã giao lâu): máy chủ tìm ở mọi ngày, mọi nguồn.
   sdd.xa: {q, dang | loi | ds, thieu} của lần tìm gần nhất. q: một mã, hoặc các mã còn thiếu cách nhau bằng dấu cách. */
function sddVeXa(q) {
  sdd.xaQ = q;
  var x = sdd.xa && sdd.xa.q === q ? sdd.xa : { dang: 1 };
  var khung = function (t) { return '<div class="card" data-sddxa style="padding:14px;font-size:14.5px;line-height:1.5;color:#1d2939">' + t + '</div>'; };
  if (x.dang) return khung('🔎 Đang tìm mã ' + h(q) + ' ở mọi ngày...');
  if (x.loi) return khung('<span style="color:#b42318">Chưa tìm được ở ngày khác: ' + h(x.loi) + '</span><div style="margin-top:10px">' + sddNutXa('lai', 'Tìm lại') + '</div>');
  if (!x.ds.length) return khung('Không có đơn nào mang mã ' + h(q) + ' ở mọi ngày, mọi nguồn. Kiểm lại mã với khách, hoặc tìm bằng số điện thoại.');
  return khung('<b>' + x.ds.length + ' đơn ' + (sddNhieuMa(sdd.tim).length ? 'ở ngày khác' : 'mang mã này, ngoài danh sách đang xem') + '</b>' + x.ds.map(function (d, i) {
    return '<div style="border-top:1px solid #eaecf0;margin-top:10px;padding-top:10px">' + sddHangMa(d.ma, h(d.nguon)) +
      (d.khach ? '<div style="font-weight:700;margin-top:4px;overflow-wrap:anywhere">' + h(d.khach) + '</div>' : '') +
      (d.ghi_chu ? '<div style="color:#475467;overflow-wrap:anywhere">' + h(d.ghi_chu) + '</div>' : '') +
      (d.man || d.ngay ? '<div style="margin-top:8px">' + sddNutXa(i, d.man ? 'Mở đơn' : 'Xem đơn ngày ' + String(d.ngay).split('-').reverse().join('/')) + '</div>' : '') + '</div>';
  }).join(''));
}
function sddNutXa(k, chu) { return '<button type="button" class="btn gh" data-sddxak="' + k + '" style="margin:0;width:100%;min-height:48px">' + chu + '</button>'; }
/* Gọi máy chủ khi khối trên đang chờ. Gõ tiếp thì bỏ lượt cũ, câu trả lời muộn không đè lên mã mới. */
function sddTimXa(ve) {
  var q = sdd.xaQ, tim = sdd.tim;
  clearTimeout(sdd.henXa);
  if (!document.querySelector('[data-sddxa]') || (sdd.xa && sdd.xa.q === q)) return;
  sdd.henXa = setTimeout(async function () {
    var x = sdd.xa = { q: q, dang: 1 }, xong = { q: q };
    try { var kqXa = await api('vagabond.tim_ma_don.tim', { ma: q }); xong.ds = kqXa.ds || []; xong.thieu = kqXa.thieu || []; } catch (e) { xong.loi = errMsg(e); }
    if (sdd.xa !== x) return;
    sdd.xa = xong;
    if (sdd.tim === tim && document.querySelector('[data-sddxa]')) ve();
  }, 450);
}
function sddBamXa(k, ve) {
  if (k === 'lai') { sdd.xa = null; return ve(); }
  var d = sdd.xa.ds[Number(k)];
  if (d.man) return sddMo(d);
  /* Mở đúng ngày của đơn, giữ mã trong ô tìm, bỏ mọi bộ lọc khác, cả điểm bán, để đơn chắc chắn hiện.
     Điểm đã nhớ cho lần mở sau giữ nguyên. */
  sddBoLoc(['tim']);
  if (sdd.sap === 'gap') sdd.sap = 'ngay';
  sdd.tu = sdd.den = d.ngay;
  go(scrSoDonDatTruoc, true);
}
/* Đang xếp theo lúc đặt không. Đang chọn đơn để gộp chuyến, để in thì luôn theo ngày giao. */
function sddXepMoi() { return sdd.sap === 'moi' && !sdd.chon; }
/* THUẦN: ngày nhận ngắn cho cột giờ: "Hôm nay", "Mai", "31/12". */
function sddNgayNgan(ngay, homNay) {
  var p = String(ngay || '').split('-');
  return p.length !== 3 ? 'Chưa rõ' : ngay === String(homNay) ? 'Hôm nay' : ngay === addDays(homNay, 1) ? 'Ngày mai' : p[2] + '/' + p[1];
}
/* Các đơn theo lúc đặt, mới nhất trước, gom theo ngày đặt. */
function sddVeDat(ds, kq) {
  var cu = null, html = '', xep = ds.slice().sort(function (a, b) { var x = String(a.dat || ''), y = String(b.dat || ''); return x === y ? String(b.ma).localeCompare(String(a.ma)) : x < y ? 1 : -1; });
  var ngayCua = function (r) { return String(r.dat || '').slice(0, 10); };
  xep.forEach(function (r) {
    var d = ngayCua(r);
    if (d !== cu) {
      cu = d;
      html += '<div data-sddngaydat style="font-size:13px;font-weight:700;color:#475467;margin:16px 16px 8px;letter-spacing:.3px">' +
        h((!d ? 'Chưa rõ lúc đặt' : 'Đặt ' + (d === String(kq.hom_nay) ? 'hôm nay · ' : d === addDays(kq.hom_nay, -1) ? 'hôm qua · ' : '') + SDD_THU[new Date(d + 'T00:00:00Z').getUTCDay()] + ' ' + d.slice(8, 10) + '/' + d.slice(5, 7)).toUpperCase()) +
        ' · ' + xep.filter(function (x) { return ngayCua(x) === d && x.nhom !== 'huy'; }).length + ' đơn</div>';
    }
    html += sddThe(r, kq);
  });
  return html;
}
/* Các đơn theo từng ngày nhận. */
function sddVeNgay(ds, kq) {
  if (sddXepMoi()) return sddVeDat(ds, kq);
  /* Xem một ngày thì tiền còn thu đã có ở thẻ đầu màn, không ghi lặp. */
  var html = '', cu = '', nhieuNgay = ds.some(function (x) { return x.ngay !== ds[0].ngay; });
  ds.forEach(function (r) {
    if (r.ngay !== cu) {
      cu = r.ngay;
      var trongNgay = ds.filter(function (x) { return x.ngay === cu; });
      var n = trongNgay.filter(function (x) { return x.nhom !== 'huy'; }).length, thu = sddTongThu(trongNgay);
      html += '<div style="font-size:13px;font-weight:700;color:#475467;margin:16px 16px 8px;letter-spacing:.3px">' +
        h(sddNhanNgay(r.ngay, kq.hom_nay)) + ' · ' + n + ' đơn' + (thu && nhieuNgay ? ' · 💵 ' + money(thu) + 'đ' : '') + '</div>';
    }
    html += sddThe(r, kq);
  });
  return html;
}
function sddKhoangNgay() {
  return [{ k: 'hom_nay', ten: 'Hôm nay' }, { k: 'ngay_mai', ten: 'Ngày mai' }, { k: '7_ngay', ten: '7 ngày tới' },
    { k: 'quen', ten: 'Có thể quên giao', ic: '⚠️' }, { k: 'tre_giao', ten: 'Đơn cũ chưa xong', ic: '🗂️' }];
}
/* THUẦN: dòng thuộc chip ngày k. Hai chip đọc cờ của máy chủ, một nguồn: "Có thể quên giao"
   (chong_nham.quen_giao) là sắp hết khung giờ mà chưa ai nhận giao; "Đơn cũ chưa xong" (so_don_thuan.tre_giao)
   là đã qua ngày nhận mà chưa bấm xong. */
function sddTrongNgay(r, k, homNay) {
  if (k === 'quen') return !!r.quen;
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
/* Dấu hiệu cắt ngang mọi nhóm việc (trước là hàng chip của màn Vận đơn). */
var SDD_DAU = [
  { k: 'thu', ten: 'Có thu tiền', ic: '💵', dung: function (r) { return Number(r.thu) > 0; } },
  { k: 'cod', ten: 'COD chưa đối soát', ic: '💵', dung: function (r) { var v = r.vdo || {}; return r.nhom === 'xong' && Number(v.tien_thu_ho) > 0 && !v.da_doi_soat; } },
  { k: 'gio', ten: 'Chưa có giờ', ic: '🕒', dung: function (r) { return !r.gio; } },
  { k: 'goi', ten: 'Gọi trước', ic: '📞', dung: function (r) { return !!(r.vdo || {}).goi_truoc; } },
  { k: 'xndoi', ten: 'Khách xin đổi', ic: '🔁', dung: function (r) { return ((r.vdo || {}).xn || {}).k === 'xin_doi'; } },
  { k: 'xngoi', ten: 'Cần gọi khách', ic: '📞', dung: function (r) { return vdCanGoi((r.vdo || {}).xn); } },
  { k: 'sdt', ten: 'Thiếu số ĐT', ic: '📞', dung: function (r) { var x = (r.vdo || {}).xn || {}; return !!(x.thieu_sdt || x.thieu_dat); } },
  { k: 'anh', ten: 'Gửi ảnh trước', ic: '📷', dung: function (r) { return !!(r.vdo || {}).chup_truoc; } },
  { k: 'tre', ten: 'Dễ trễ giờ', ic: '⚠️', dung: function (r) { return !!(r.vdo || {}).tre_khung_gio; } },
  { k: 'lanh', ten: 'Hàng lạnh', ic: '❄️', dung: function (r) { var b = (r.vdo || {}).bao_quan; return b === 'Mát' || b === 'Đông'; } },
  { k: 'moi', ten: 'Chưa xem', ic: '🆕', dung: function (r) { return sddMoi(r); } },
  { k: 'gap', ten: 'Sắp tới giờ', ic: '⏰', dung: function (r) { return r.con_phut !== undefined && r.con_phut !== null; } },
  { k: 'doi', ten: 'Vừa thay đổi', ic: '🔁', dung: function (r) { return !!(r.vdo || {}).doi; } },
  { k: 'trung', ten: 'Trùng khách', ic: '👥', dung: function (r) { return !!(r.cung_so || r.trung_ten); } },
  { k: 'goc', ten: 'Phiếu gốc huỷ', ic: '⛔', dung: function (r) { return (r.vdo || {}).tt_chung_tu === 'Đã huỷ'; } }
];
/* Cờ bánh: máy chủ chốt r.co_in ở co_banh.gan (chua, doi, roi). Lời chúc đổi sau khi in thì lại tính là chưa in. */
var SDD_CO = [{ k: 'chua', ten: 'Chưa in cờ', ic: '⏳' }, { k: 'roi', ten: 'Đã in cờ', ic: '✅' }];
function sddCoKhoa(r) { return r.co_in === 'roi' ? 'roi' : r.co_in ? 'chua' : ''; }
function sddChipCo(r) {
  var m = { chua: ['#92400e', '#fef3c7', '⏳ Chưa in cờ'], doi: ['#991b1b', '#fee2e2', '⏳ Đổi lời chúc, in lại cờ'], roi: ['#166534', '#dcfce7', '✅ Đã in cờ'] }[r.co_in];
  return m ? '<div style="margin-top:4px"><span data-sddcotrang="' + r.co_in + '" style="display:inline-block;background:' + m[1] + ';color:' + m[0] + ';border-radius:999px;padding:2px 10px;font-size:13px;font-weight:700">' + m[2] + '</span></div>' : '';
}
var SDD_CHUA_GIAO = '_chua_co';
/* THUẦN: các giá trị đang có trong danh sách thành lựa chọn của một bộ lọc, giữ cả giá trị đang chọn. */
function sddLuaChon(rows, lay, dangChon) {
  var co = {};
  rows.forEach(function (r) { var x = lay(r); if (x && x.k) co[x.k] = x.ten; });
  locTri(dangChon).ds.forEach(function (k) { if (!co[k] && k !== SDD_CHUA_GIAO && k.indexOf('buoi:')) co[k] = k.replace(/^kenh:/, '').split('@')[0]; });
  return Object.keys(co).map(function (k) { return { k: k, ten: dsNhanGon(co[k]) }; }).sort(function (a, b) { return String(a.ten).localeCompare(String(b.ten), 'vi', { numeric: true }); });
}
/* Máy tính: hai cột, danh sách bên trái, đơn đang xem bên phải. Cùng mốc với .sdd-hai ở 00-nen.js. */
function sddRong() { return window.innerWidth > 1000; }
/* Đổi cách nhìn (lọc, chọn đơn) thì vẽ lại bằng số vừa đọc, không chờ mạng. Quá một phút thì đọc lại. */
function sddVeLai() { sdd.suong = 1; go(scrSoDonDatTruoc, true); }
/* Vừa đổi dữ liệu: đọc lại, nhưng chỉ khi còn đứng ở màn này. */
function sddTaiLai() { if (S.stack[S.stack.length - 1] === scrSoDonDatTruoc) go(scrSoDonDatTruoc, true); }
/* v1097 màn tự làm mới: đọc lại đơn ở phía sau mỗi phút, có gì đổi mới vẽ lại và giữ chỗ cuộn. Đang mở bảng,
   đang chọn nhiều đơn, đang gõ hay sửa dở thì để yên, lượt sau làm. */
function sddRanh() {
  var o = document.activeElement;
  return !document.hidden && !!sdd.kq && S.stack[S.stack.length - 1] === scrSoDonDatTruoc && !document.querySelector('.sh') && !sdd.chon &&
    !(o && /^(INPUT|TEXTAREA|SELECT)$/.test(o.tagName || '')) && !vgbConDo(VGB_KHUNG_OPT || {});
}
/* v1340 giờ máy: một lượt đọc bảng này tốn gần một giây máy chủ. Màn mở để đó, không ai chạm quá 5 phút thì ba phút
   mới đọc một lần; có người chạm lại thì lượt dò kế tiếp (15 giây) thấy số cũ quá một phút là đọc ngay. */
function sddNhip() { return Date.now() - QD_CHAM > 300000 ? 180000 : 60000; }
async function sddTaiNen() {
  if (sdd.dangNen || Date.now() - Math.max(sdd.luc || 0, sdd.nenLuc || 0) < sddNhip() || !sddRanh()) return;
  sdd.dangNen = 1; sdd.nenLuc = Date.now();
  var con = vgbManNay(), kh = sddKhoangDoc(), khoa = JSON.stringify(kh), cu = sdd.kq, kq;
  try { kq = await api('vagabond.so_don.danh_sach', kh); }
  catch (e) { return; } /* mất mạng một nhịp: giữ số đang có, phút sau đọc lại */
  finally { sdd.dangNen = 0; }
  if (!kq || !con() || !sddRanh() || sdd.kq !== cu || JSON.stringify(sddKhoangDoc()) !== khoa) return;
  sdd.kq = kq; sdd.luc = Date.now();
  if (JSON.stringify(kq.rows) === JSON.stringify(cu.rows)) return;
  /* Đơn đang xem ở khung phải vừa đổi thì mở lại bằng số mới; không đổi thì giữ nguyên khung. */
  var tim = function (k) { return JSON.stringify((k.rows || []).filter(function (r) { return r.khoa === sdd.mo; })[0] || null); };
  if (sdd.mo && sdd.ov && tim(kq) !== tim(cu)) sdd.ov = null;
  sddVeLai();
}
function sddNgayXem(homNay) { return sdd.tu || (sdd.ngay === 'ngay_mai' ? addDays(homNay, 1) : homNay); }

/* Nút Giao nhiều đơn: các việc làm cho cả ngày, trước nằm ở chân màn Vận đơn. */
function sddNhieuDon(kq) {
  var ngay = sddNgayXem(kq.hom_nay), nhan = String(ngay).split('-').reverse().slice(0, 2).join('/'), tien = isSales() || vdLaKeToan();
  var ds = [];
  if (isSales()) ds.push({ value: 'gop', label: 'Gộp chuyến', icon: '🧺', phu: 'Chọn nhiều đơn, giao cho một người' }, { value: 'tuyen', label: 'Xếp tuyến ngày ' + nhan, icon: '🧭', phu: 'Hệ thống xếp thứ tự chạy, bạn duyệt' });
  ds.push({ value: 'in', label: 'In phiếu giao hàng', icon: '🖨️', phu: 'Chọn nhiều đơn rồi in một lần' },
    { value: 'mon', label: 'In danh sách món', icon: '📋', phu: 'Cộng món của cả ngày hoặc các đơn đã chọn, có cột Thực tế, Lệch' });
  if (tien) ds.push({ value: 'cod', label: 'Đối soát COD ngày ' + nhan, icon: '💵', phu: 'Tiền thu hộ nhân viên giao hàng nộp về' },
    { value: 'dong_bo', label: 'Cập nhật đơn ngày ' + nhan, icon: '🔄', phu: 'Kéo đơn mới và thay đổi của đơn' });
  if (isSales()) ds.push({ value: 'tay', label: 'Tạo vận đơn tay', icon: '✍️', phu: 'Giao món không có đơn trên hệ thống' });
  sheet('Giao nhiều đơn', ds, '', async function (o) {
    if (o.value === 'gop' || o.value === 'in') { sdd.chon = { de: o.value, ngay: '', ds: {} }; sdd.tt = o.value === 'gop' ? 'gan' : ''; return sddVeLai(); }
    if (o.value === 'mon') {
      /* Tính cả đơn đã giao nên bỏ lọc trạng thái. Đang xem nhiều ngày thì về hôm nay: kiểm bánh là việc của một ngày. */
      sdd.chon = { de: 'mon', ngay: '', ds: {} }; sdd.tt = '';
      if (!sdd.tu && sdd.ngay !== 'hom_nay' && sdd.ngay !== 'ngay_mai') sdd.ngay = 'hom_nay';
      return sddVeLai();
    }
    if (o.value === 'tay') return vdMoTaoTay(ngay);
    vdNgay = ngay;
    if (o.value === 'tuyen') return go(scrVdTuyen);
    if (o.value === 'cod') return go(scrVdCod);
    await vdDongBoNgay(ngay);
    sddTaiLai();
  });
}
/* Khoá của một đơn khi đang chọn: in danh sách món nhận cả đơn chưa có vận đơn nên theo khoá dòng, việc giao thì theo vận đơn. */
function sddKhoaChon(r) { return sdd.chon.de === 'mon' ? r.khoa : (r.vdo || {}).name; }
/* Các đơn đang thấy mà việc này nhận: có vận đơn; gộp chuyến thì chưa giao và cùng một ngày (ngày đã chọn, chưa có thì ngày đầu). */
function sddChonDuoc(ds) {
  if (sdd.chon.de === 'mon') return ds.filter(function (r) { return r.nhom !== 'huy'; });
  var c = sdd.chon, co = ds.filter(function (r) {
    /* Chọn tất cả để gộp chuyến thì bỏ đơn khách hẹn tự lấy, muốn chở ra điểm thì bấm tay từng đơn. */
    /* Vận đơn chưa đổi theo đơn event (vd_lech) thì không in, không gộp: còn địa chỉ, món cũ. Bấm tay từng đơn cũng bị chặn. */
    return r.vdo && r.vdo.name && !r.vd_lech && r.nhom !== 'huy' && r.nhom !== 'xong' && !(c.de !== 'in' && r.tu_lay) && (c.de === 'in' || r.vdo.trang_thai === 'Chờ giao' || r.vdo.trang_thai === 'Đang giao');
  });
  if (c.de === 'in' || !co.length) return co;
  var ngay = c.ngay || co[0].ngay;
  return co.filter(function (r) { return r.ngay === ngay; });
}
/* Chọn tất cả, Bỏ chọn tất cả: đang tìm thì chỉ áp cho đơn tìm thấy; bỏ chọn thì bỏ hết. */
function sddHangChon(ds) {
  var co = sddChonDuoc(ds), da = Object.keys(sdd.chon.ds).length, con = co.filter(function (r) { return !sdd.chon.ds[sddKhoaChon(r)]; }).length;
  if (!con && !da) return '';
  return '<div class="card" data-sddhangchon style="padding:10px 12px;display:flex;flex-direction:row;flex-wrap:wrap;gap:8px">' +
    (con ? '<button type="button" data-sddtatca="1" style="' + SDD_NUT_CHON + '">Chọn tất cả ' + co.length + ' đơn</button>' : '') +
    (da ? '<button type="button" data-sddtatca="0" style="' + SDD_NUT_CHON + '">Bỏ chọn tất cả</button>' : '') + '</div>';
}
var SDD_NUT_CHON = 'flex:1;min-width:0;min-height:44px;margin:0;padding:0 10px;border-radius:999px;border:1.5px solid #cfd6de;background:#fff;color:#0b2a33;font:inherit;font-size:14.5px;font-weight:700;cursor:pointer';
function sddBamTatCa(ds, chon) {
  var c = sdd.chon;
  c.tay = 1;
  if (!chon) { c.ds = {}; c.ngay = ''; return; }
  sddChonDuoc(ds).forEach(function (r) { c.ds[sddKhoaChon(r)] = 1; if (c.de === 'gop') c.ngay = r.ngay; });
}
/* Bấm một dòng lúc đang chọn nhiều đơn. Gộp chuyến chỉ nhận đơn chưa giao, cùng một ngày. */
function sddBamChon(r) {
  var c = sdd.chon, v = r.vdo;
  if (c.de === 'mon') {
    c.tay = 1;
    if (c.ds[r.khoa]) delete c.ds[r.khoa];
    else if (r.nhom === 'huy') toast('Đơn đã huỷ không tính vào danh sách món.');
    else c.ds[r.khoa] = 1;
    return;
  }
  if (!v || !v.name) return toast('Đơn này chưa vào danh sách giao hàng. Bấm Giao nhiều đơn, chọn Cập nhật đơn trước.', 5000);
  if (r.vd_lech) return toast('Vận đơn của đơn này chưa đổi theo đơn event. Bấm Phân công giao hàng ở đơn đó, máy cập nhật rồi chọn lại.', 6000);
  if (c.ds[v.name]) { delete c.ds[v.name]; if (!Object.keys(c.ds).length) c.ngay = ''; return; }
  if (c.de === 'gop') {
    if (v.trang_thai !== 'Chờ giao' && v.trang_thai !== 'Đang giao') return toast('Đơn ' + String(v.trang_thai || '').toLowerCase() + ' không gộp chuyến được.');
    if (c.ngay && c.ngay !== r.ngay) return toast('Một chuyến chỉ gồm đơn cùng ngày giao.');
    c.ngay = r.ngay;
  }
  c.ds[v.name] = 1;
}
function sddNutChon() { return (sdd.chon.de === 'gop' ? '🧺 Gộp ' : sdd.chon.de === 'mon' ? '📋 In món của ' : '🖨️ In ') + Object.keys(sdd.chon.ds).length + ' đơn'; }
async function sddXongChon() {
  var c = sdd.chon, ten = Object.keys(c.ds), xong = function () { sdd.chon = null; if (c.de === 'gop') sdd.tt = ''; };
  if (!ten.length) return toast(c.de !== 'gop' ? 'Chưa chọn đơn nào để in.' : 'Chưa chọn đơn nào, bấm vào các đơn cần gộp trước.');
  if (c.de !== 'mon' && (sdd.kq.rows || []).some(function (r) { return r.vd_lech && r.vdo && c.ds[r.vdo.name]; }))
    return toast('Có đơn event mà vận đơn chưa đổi theo. Bỏ chọn đơn đó, bấm Phân công giao hàng để máy cập nhật rồi chọn lại.', 6000);
  if (c.de === 'in') { await vdInPhieu(ten); xong(); return sddVeLai(); }
  if (c.de === 'mon') {
    if (sddInMon((sdd.kq.rows || []).filter(function (r) { return c.ds[r.khoa]; }), sdd.kq)) { xong(); sddVeLai(); }
    return;
  }
  var ds = (sdd.kq.rows || []).filter(function (r) { return r.vdo && c.ds[r.vdo.name]; }), thay = {};
  if (!await vdHoiChuaTra(ds.map(sddChuaTra).filter(Boolean))) return;
  ds.forEach(function (r) { thay[r.vdo.name] = vdThay(r.vdo); });
  return vdGopChuyen(ten, c.ngay, function () { xong(); sddTaiLai(); }, thay);
}

/* THUẦN: tách cỡ bánh ra cột riêng: "Bánh Ổ A, size 12cm" thành ["Bánh Ổ A", "12cm"]. Tên không ghi cỡ thì để trống. */
function sddTachSize(ten) {
  var t = String(ten || '').trim(), m = /^(.*?)[,\s]*\bsize\b\s*(\d+(?:[.,]\d+)?)\s*cm\b\s*(.*)$/i.exec(t);
  if (!m || !m[1]) return [t, ''];
  return [(m[1] + ' ' + m[3]).trim(), m[2] + 'cm'];
}
/* THUẦN: nội dung tờ A4 "Món theo đơn". Tổng của mọi đơn đã chọn, kể cả đơn đã giao; bánh và đồ kèm hai bảng riêng. Đây là món khách
   đặt, không phải bánh trong tủ (bánh trong tủ in ở Kiểm bánh). Đọc thiếu nguồn đơn nào thì ghi ngay đầu tờ. */
function sddToMon(rows, kq, luc) {
  var mon = sddTongMon(rows), ngay = {}, thieu = (kq.an || []).map(function (x) { return ((kq.nguon || []).filter(function (n) { return n.k === x.nguon; })[0] || { ten: x.nguon }).ten; });
  rows.forEach(function (r) { if (r.ngay) ngay[r.ngay] = 1; });
  var cacNgay = Object.keys(ngay).sort(), vn = function (d) { return String(d).split('-').reverse().join('/'); };
  var diem = {};
  rows.forEach(function (r) { diem[r.diem ? sddTenDiem(kq, r.diem) || r.diem : 'Chưa rõ điểm'] = 1; });
  var bang = function (ds, ten) {
    if (!ds.length) return '';
    return '<h2>' + ten + ' <span>' + ds.length + ' món, ' + vdSoLuong(sddDemCai(ds)) + ' cái</span></h2>' +
      '<table><thead><tr><th class="ma">Mã</th><th>Tên món</th><th class="co">Size</th><th class="so">Theo đơn</th><th class="tr">Thực tế</th><th class="tr">Lệch</th></tr></thead><tbody>' +
      ds.map(function (m) {
        var t = sddTachSize(m.ten);
        return '<tr><td class="ma">' + h(m.ma || '') + '</td><td>' + h(t[0]) + '</td><td class="co">' + h(t[1]) + '</td><td class="so"><b>' + vdSoLuong(m.sl) + (m.dvt ? ' ' + h(m.dvt) : '') + '</b></td><td></td><td></td></tr>';
      }).join('') + '</tbody></table>';
  };
  return '<img class="logo" src="/assets/vagabond/mau_in/logo-giay.png" alt=""><h1>Món theo đơn</h1>' +
    '<p class="dau">Ngày nhận: <b>' + (cacNgay.length > 1 ? vn(cacNgay[0]) + ' tới ' + vn(cacNgay[cacNgay.length - 1]) : vn(cacNgay[0] || '')) + '</b><br>' +
    'Điểm bán: <b>' + Object.keys(diem).sort().map(h).join(', ') + '</b><br>Số đơn: <b>' + rows.length + '</b>, tính cả đơn đã giao, không tính đơn huỷ<br>In lúc ' + h(luc) + '</p>' +
    (thieu.length ? '<p class="thieu">Tờ này CHƯA ĐỦ: hệ thống chưa đọc được đơn ' + h(thieu.join(', ')) + '. Tải lại màn Đơn hàng Madeleine rồi in lại.</p>' : '') +
    bang(mon.filter(function (m) { return !m.kem; }), 'Bánh') + bang(mon.filter(function (m) { return m.kem; }), 'Đồ kèm') +
    '<p class="ky"><span>Người kiểm</span><span>Ký tên</span></p>';
}
var SDD_IN_CSS = '@font-face{font-family:"Vagabond Giay Web";src:url(/assets/vagabond/mau_in/VagabondGiay-Regular.woff2)}@font-face{font-family:"Vagabond Giay Web";font-weight:700;src:url(/assets/vagabond/mau_in/VagabondGiay-Bold.woff2)}@font-face{font-family:"Vagabond Giay Dam Web";src:url(/assets/vagabond/mau_in/VagabondGiayDam-Regular.woff2)}' +
  '@page{size:A4;margin:12mm}*{box-sizing:border-box}body{font-family:"Vagabond Giay Web",Arial,Helvetica,sans-serif;color:#101214;margin:0;font-size:11pt}h1{font-family:"Vagabond Giay Dam Web",Arial,sans-serif;font-weight:400;font-size:30pt;line-height:1.1;letter-spacing:-.035em;text-transform:lowercase;border-top:2.4mm solid #101214;padding-top:2mm;margin:0 0 6px}.logo{float:right;width:34mm;margin-top:5mm}' +
  'h2{font-size:13pt;margin:16px 0 6px}h2 span{font-weight:400;font-size:10pt}.dau{line-height:1.5;margin:0}.thieu{border:2px solid #000;padding:6px 8px;font-weight:700}' +
  'table{width:100%;border-collapse:collapse}thead{display:table-header-group}tr{break-inside:avoid}th,td{border:1px solid #000;padding:6px 7px;text-align:left;vertical-align:middle}th{font-size:10pt}' +
  '.ma{width:25mm;font-size:9.5pt}.co{width:16mm;text-align:center}.so{width:18mm;text-align:center}.tr{width:24mm;text-align:center}.ky{display:flex;justify-content:space-between;margin:20px 20mm 24mm;font-size:10pt}';
/* In tờ A4 qua cửa sổ in của trình duyệt (máy A4 không phải máy bill). Trả false khi bị chặn cửa sổ, để giữ nguyên phần đã chọn. */
function inToA4(tieuDe, than, css) {
  var w = window.open('', '_blank');
  if (!w) { baoTin('Trình duyệt chặn cửa sổ in. Cho phép mở cửa sổ mới rồi bấm In lại.'); return false; }
  w.document.open();
  w.document.write('<!DOCTYPE html><html lang="vi"><head><meta charset="UTF-8"><title>' + h(tieuDe) + '</title><style>' + css + '</style></head><body>' + than +
    '<script>window.onload=function(){setTimeout(function(){window.print();},300);};<\/script></body></html>');
  w.document.close();
  return true;
}
function sddInMon(rows, kq) {
  if (!sddTongMon(rows).length) { toast('Các đơn đã chọn chưa ghi món nào.'); return false; }
  var g = new Date(), hai = function (n) { return ('0' + n).slice(-2); };
  return inToA4('Món theo đơn', sddToMon(rows, kq, hai(g.getHours()) + ':' + hai(g.getMinutes()) + ' ngày ' + hai(g.getDate()) + '/' + hai(g.getMonth() + 1) + '/' + g.getFullYear()), SDD_IN_CSS);
}

/* v1184: thông báo đơn đủ tiền mở thẳng một đơn (?mo=<mã>&ngay=<ngày nhận>), một lần. Mã nằm trong ô tìm nên đơn đã
   dời ngày thì màn tự tìm ở mọi ngày. Điểm bán đã nhớ cho lần mở sau giữ nguyên. */
var SDD_MO = null;
/* THUẦN: {ma, ngay} từ địa chỉ. Đọc cả hai ngay lúc nạp trang: app về trang chủ trước khi mở màn nên địa chỉ khi đó đã mất. */
function sddMoTu(tim, duong) {
  var ma = vgbMoTuDiaChi(tim, duong, '/quan-ly-don-hang-dat-truoc');
  if (!ma) return null;
  var ngay = new URLSearchParams(String(tim || '')).get('ngay') || '';
  return { ma: ma, ngay: /^\d{4}-\d{2}-\d{2}$/.test(ngay) ? ngay : '' };
}
try { SDD_MO = sddMoTu(location.search, location.pathname); } catch (eSddMo) { SDD_MO = null; }
function sddNhanMo() {
  var mo = SDD_MO;
  SDD_MO = null;
  if (!mo) return '';
  sddBoLoc();
  sdd.tim = mo.ma;
  if (mo.ngay) sdd.tu = sdd.den = mo.ngay;
  return sddMaTran(mo.ma);
}
async function scrSoDonDatTruoc() {
  var tieuDe = 'Đơn hàng Madeleine';
  if (!coQuyenSdd()) {
    frame(tieuDe, '<div class="emp"><div class="e1">🔒</div><div>Màn này mở cho Sales, quản lý cửa hàng, kế toán và giám đốc. Báo quản trị hệ thống nếu cần mở.</div></div>');
    return;
  }
  vdTuLamMoi(); vdBatViTri();
  var canMo = sddNhanMo();
  var kh = sddKhoangDoc(), suong = sdd.suong && sdd.kq && sdd.khoang === JSON.stringify(kh) && Date.now() - (sdd.luc || 0) < 60000, kq = sdd.kq, ovCu = sdd.ov;
  sdd.suong = 0;
  var conMan = vgbManNay(scrSoDonDatTruoc);
  if (!suong) {
    frame(tieuDe, '<div class="emp"><div class="e1">⏳</div><div>Đang đọc đơn của mọi nguồn...</div></div>');
    conMan = vgbManNay(scrSoDonDatTruoc);
    try { kq = await api('vagabond.so_don.danh_sach', kh); }
    catch (e) {
      if (!conMan()) return;
      frame(tieuDe, '<div class="emp"><div class="e1">⚠️</div><div>' + h(errMsg(e)) + '</div>' +
        '<button class="btn" id="sddLai" style="margin-top:12px;min-height:44px">Thử lại</button></div>');
      var nl = document.getElementById('sddLai'); if (nl) nl.onclick = function () { go(scrSoDonDatTruoc, true); };
      return;
    }
    if (!conMan()) return;
    sdd.kq = kq; sdd.luc = Date.now(); sdd.khoang = JSON.stringify(kh);
  }
  if (!sdd.sap) { sdd.sap = sddSapNho(); if (!sdd.tu && !sdd.len && sdd.ngay === 'hom_nay') sdd.ngay = sddNgayMac(); }
  if (sdd.diem === null) {
    var nho = sddDiemNho();
    sdd.diem = nho !== null ? nho : (kq.diem_cua_toi || '');
  }
  var rCanMo = canMo && (kq.rows || []).filter(function (r) { return sddCacMa(r, 1).indexOf(canMo) >= 0; })[0];
  if (rCanMo && sddRong()) sdd.mo = rCanMo.khoa; /* máy tính: khung bên phải tự mở đơn này */
  var goc = kq.rows || [], homNay = kq.hom_nay, ngayLe = !!sdd.tu, chonDe = sdd.chon;
  /* Mở màn là thấy đơn hôm nay. "Mọi ngày tới" chỉ hiện từ hôm nay trở đi; đơn cũ chưa xong thì ở
     chip riêng. Lọc ngay từ đầu để mọi số trên chip khớp danh sách (2b.3). */
  var theoNgay = goc.filter(function (r) {
    if (sddXemGap() && !r.trong_ngay) return false;
    if (ngayLe) return true;
    return sdd.ngay ? sddTrongNgay(r, sdd.ngay, homNay) : !!sdd.len || String(r.ngay) >= String(homNay);
  });
  var theoDiem = theoNgay.filter(function (r) { return sddDungDiem(r, sdd.diem); });
  /* Các bộ lọc nối tiếp nhau: mỗi hàng chip đếm trên phần đã qua các bộ lọc đứng trước nó. */
  var khoaGiao = function (r) { return sddNguoiGiao(r).k || SDD_CHUA_GIAO; }, khoaSales = function (r) { return r.sales || SDD_CHUA_GIAO; };
  var gioCua = function (r) { return [r.gio, sddBuoi(r.gio)]; }, nhanCua = function (r) { return r.tu_lay ? 'lay' : 'giao'; };
  var theoNhan = theoDiem.filter(function (r) { return locKhop(sdd.nhan, nhanCua(r)); });
  var theoSales = theoNhan.filter(function (r) { return locKhop(sdd.sales, khoaSales(r)); });
  var theoKhach = theoSales.filter(function (r) { return locKhop(sdd.khach, sddKhachKhoa(r)); });
  var theoLen = theoKhach.filter(function (r) { return sddTrongLen(r, sdd.len, homNay); });
  var theoNguon = theoLen.filter(function (r) { return locKhop(sdd.nguon, r.nguon); });
  var theoNguoi = theoNguon.filter(function (r) { return locKhop(sdd.nguoi, khoaGiao(r)); });
  var theoGio = theoNguoi.filter(function (r) { return locKhop(sdd.gio, gioCua(r)); });
  var theoDau = theoGio.filter(function (r) { return locKhop(sdd.dau, SDD_DAU.filter(function (x) { return x.dung(r); }).map(function (x) { return x.k; })); });
  var demCo = dsDemTheo(theoDau, sddCoKhoa), locTt = theoDau.filter(function (r) { return !sdd.co || sddCoKhoa(r) === sdd.co; });
  /* v964: hàng chip Yêu cầu sản xuất chỉ có khi công tắc Mọi đơn thành đơn đặt trước ERP bật. */
  if (!kq.don_ve_erp) sdd.yc = '';
  var theoTt = locTt.filter(function (r) { return locKhop(sdd.tt, r.o || [r.nhom]); });
  var loc = theoTt.filter(function (r) { return locKhop(sdd.yc, sddYcKhoa(r)); });
  /* In danh sách món: vào là chọn sẵn đúng các đơn đang thấy, đổi bộ lọc hay ô tìm thì chọn lại theo. Người dùng đã tự bấm chọn thì giữ đúng ý họ. */
  var chonSan = function () {
    if (!chonDe || sdd.chon !== chonDe || chonDe.de !== 'mon' || chonDe.tay) return;
    chonDe.ds = {};
    sddChonDuoc(loc.filter(function (r) { return sddKhop(r, sdd.tim); })).forEach(function (r) { chonDe.ds[r.khoa] = 1; });
  };
  chonSan();
  var demLen = { tat_ca: theoKhach.length };
  SDD_LEN.forEach(function (x) { demLen[x.k] = theoKhach.filter(function (r) { return sddTrongLen(r, x.k, homNay); }).length; });
  var demGio = dsDemTheo(theoNguoi, function (r) { return r.gio; });
  theoNguoi.forEach(function (r) { var b = sddBuoi(r.gio); if (b) demGio[b] = (demGio[b] || 0) + 1; });
  var demDiem = dsDemTheo(theoNgay, function (r) { return r.diem || (sddThieuDiem(r) ? SDD_CHUA_RO : ''); });
  var dsDiem = (kq.cac_diem || []).map(function (d) { return { k: d.ma, ten: dsNhanGon(d.ten), ic: '📍' }; });
  dsDiem.push({ k: SDD_CHUA_RO, ten: 'Chưa rõ điểm', ic: '❓' });
  var dsNgay = sddKhoangNgay();
  /* Màu chip ngày không dùng màu vàng: giao diện mới tô mọi nút màu vàng thành chip "chờ",
     chip đang chọn trông như chưa chọn. Số của "Mọi ngày tới" chỉ đếm từ hôm nay, khớp danh sách. */
  var goDiem = goc.filter(function (r) { return sddDungDiem(r, sdd.diem); });
  var goXem = sddXemGap() ? goDiem.filter(function (r) { return r.trong_ngay; }) : goDiem;
  var demNgay = sddDemNgay(goXem, homNay);
  if (ngayLe || sdd.len) demNgay.tat_ca = goXem.length;
  var demDau = { tat_ca: theoGio.length };
  SDD_DAU.forEach(function (x) { demDau[x.k] = theoGio.filter(x.dung).length; });
  /* v819: "Chọn một ngày" là chip cuối hàng ngày (trước là nút to chiếm cả hàng). */
  var chipNgay = posChipNut('id="sddChonNgay" data-khong-luu="1" data-sddngay="1"', '📅 ' + (ngayLe && sdd.tu === sdd.den ? 'Ngày ' + h(locGonKhoang(sdd.tu, sdd.den)) : 'Chọn ngày'),
    ngayLe && sdd.tu === sdd.den, false, '#0d9488') + posChipNut('data-khong-luu="1" data-sddkhoang="nhan"', ngayLe && sdd.tu !== sdd.den ? h(locGonKhoang(sdd.tu, sdd.den)) : 'Từ ngày đến ngày', ngayLe && sdd.tu !== sdd.den, false, '#0d9488');
  var lenRieng = sdd.len.indexOf('~') > 0;
  var chipLen = posChipNut('data-khong-luu="1" data-sddkhoang="len"', lenRieng ? 'Lên đơn ' + h(locGonKhoang(sdd.len.split('~')[0], sdd.len.split('~')[1])) : 'Từ ngày đến ngày', lenRieng, false, '#0d9488');
  var cc = {
    ma: 'sdd',
    ho: [
      { k: 'ngay', chon: ngayLe ? 'mot_ngay' : sdd.ngay, tatCa: ngayLe ? 'Mọi ngày' : 'Mọi ngày tới', mau: '#0d9488',
        dem: demNgay, ds: dsNgay, them: chipNgay },
      { k: 'diem', nhieu: 1, chon: sdd.diem, tatCa: 'Mọi điểm', dem: demDiem, ds: dsDiem, mau: '#0B7C93' },
      { k: 'tt', nhieu: 1, chon: sdd.tt, tatCa: 'Tất cả', dem: sddDemO(locTt), hienDu: false,
        ds: (kq.nhom || []).map(function (x) { return { k: x.k, ten: x.ten, ic: (SDD_MAU[x.k] || {}).ic }; }) },
      { k: 'nguoi', nhieu: 1, chon: sdd.nguoi, tatCa: 'Mọi người giao', dem: dsDemTheo(theoNguon, khoaGiao),
        ds: sddLuaChon(theoNguon, function (r) { return sddNguoiGiao(r); }, sdd.nguoi).concat([{ k: SDD_CHUA_GIAO, ten: 'Chưa có người' }]) },
      { k: 'gio', nhieu: 1, chon: sdd.gio, tatCa: 'Mọi khung giờ', dem: demGio,
        ds: SDD_BUOI.concat(sddLuaChon(theoNguoi, function (r) { return { k: r.gio, ten: r.gio }; }, sdd.gio)) },
      { k: 'nhan', chon: sdd.nhan, tatCa: 'Mọi cách nhận', dem: dsDemTheo(theoDiem, nhanCua), ds: SDD_NHAN },
      { k: 'nguon', nhieu: 1, chon: sdd.nguon, tatCa: 'Mọi nguồn', dem: dsDemTheo(theoLen, function (r) { return r.nguon; }),
        ds: (kq.nguon || []).map(function (x) { return { k: x.k, ten: x.ten }; }) },
      { k: 'dau', nhieu: 1, chon: sdd.dau, tatCa: 'Mọi dấu hiệu', dem: demDau, ds: SDD_DAU.map(function (x) { return { k: x.k, ten: x.ten, ic: x.ic }; }) },
      { k: 'co', chon: sdd.co, ten: 'Cờ bánh', tatCa: 'Mọi đơn', dem: demCo, ds: SDD_CO },
      { k: 'sales', nhieu: 1, chon: sdd.sales, ten: 'Nhân viên lên đơn', tatCa: 'Mọi nhân viên', dem: dsDemTheo(theoNhan, khoaSales),
        ds: sddLuaChon(theoNhan, function (r) { return { k: r.sales, ten: r.sales }; }, sdd.sales).concat([{ k: SDD_CHUA_GIAO, ten: 'Chưa rõ' }]) },
      { k: 'khach', nhieu: 1, chon: sdd.khach, ten: 'Khách cũ, mới', tatCa: 'Mọi khách', dem: dsDemTheo(theoSales, sddKhachKhoa), ds: SDD_KHACH },
      { k: 'len', chon: sdd.len, ten: 'Ngày lên đơn', tatCa: 'Mọi lúc lên đơn', dem: demLen, mau: '#0d9488', them: chipLen,
        ds: SDD_LEN.map(function (x) { return { k: x.k, ten: sdd.len === x.k && x.k !== SDD_CHUA_RO ? 'Lên đơn ' + x.ten.toLowerCase() : x.ten }; }) }
    ].concat(kq.don_ve_erp ? [{ k: 'yc', nhieu: 1, chon: sdd.yc, tatCa: 'Mọi YCSX', dem: dsDemTheo(theoTt, sddYcKhoa),
      ds: SDD_YC.map(function (x) { return { k: x.k, ten: x.ten, ic: x.ic }; }) }] : []),
    tim: { gt: sdd.tim, goiY: '🔎 Tìm khách, món, một hay nhiều mã' }, bo: 'sddbo',
  };
  var nutNgay = '<input type="date" id="sddNgayO" aria-label="Chọn một ngày nhận" style="position:absolute;opacity:0;width:1px;height:1px;pointer-events:none" value="' + h(sdd.tu || homNay) + '">';
  var an = (kq.an || []).length ? '<div style="font-size:13px;color:#b45309;margin:4px 16px">Chưa đọc được: ' +
    kq.an.map(function (x) { return h((kq.nguon || []).filter(function (n) { return n.k === x.nguon; }).map(function (n) { return n.ten; })[0] || x.nguon) + ' (' + h(x.ly_do) + ')'; }).join(', ') + '</div>' : '';
  var html = dsCongCu(cc) + nutNgay + an +
    (chonDe ? '<div class="sec" style="color:#0369a1">' + (chonDe.de === 'mon' ? 'In danh sách món: đã chọn sẵn mọi đơn đang xem, bấm vào đơn để bỏ ra'
      : (chonDe.de === 'in' ? 'Chọn đơn để in' : 'Chọn đơn để gộp chuyến') + ': bấm vào từng đơn') + '</div>'
      : sddTomTat(locTt, kq, ngayLe || sdd.ngay === 'quen' ? 0 : goDiem.filter(function (r) { return r.quen && locKhop(sdd.nguon, r.nguon); }).length, demCo, demDau.xndoi)) +
    (chonDe ? '' : sddHangSap(kq)) + '<div class="' + (chonDe ? '' : 'sdd-hai') + '"><div id="sddDs">' + sddVeDs(loc, kq) + '</div>' + (chonDe ? '' : '<div id="sddCt" aria-live="polite"></div>') + '</div>' +
    /* Chỉ giải thích khi đang xem đúng nhóm chưa rõ điểm. */
    (sdd.diem !== SDD_CHUA_RO ? '' : '<div style="font-size:13px;color:#344054;margin:10px 16px 18px;line-height:1.5">Đơn web giao tận nơi tính cho ' +
    (kq.diem_giao_web ? h(sddTenDiem(kq, kq.diem_giao_web) || kq.diem_giao_web) : 'điểm chưa chọn (vào chip Chưa rõ điểm)') +
    '. Đơn lên tay hiện điểm khi Sales gán điểm pickup hoặc ghi cửa hàng trong ghi chú.</div>');
  if (!conMan()) return;
  /* v965, v975: sổ đơn ERP bật thì Sales lên đơn ngay ở đây, bằng đúng thẻ Tạo đơn của Chat tư vấn khách. */
  var chan = chonDe ? '<button class="btn gh" id="sddThoi" style="flex:1;margin:0">Thôi</button><button class="btn" id="sddChot" style="flex:2;margin:0">' + sddNutChon() + '</button>'
    : '<button class="btn gh" id="sddNhieu" style="flex:1;margin:0">Giao nhiều đơn</button>' + (kq.len_don ? '<button class="btn" id="sddLenDon" style="flex:1;margin:0">+ Tạo đơn</button>' : '');
  var opt = { footer: '<div style="display:flex;flex-direction:row;gap:9px">' + chan + '</div>',
    dangDo: function () { return !!(sdd.ov && sdd.ov.isConnected && sdd.ov._do && sdd.ov._do()); } };
  if (kq.sua_cai_dat) { opt.action = '⚙️'; opt.onAction = sddCaiDat; }
  var than = frame(tieuDe, html, opt);
  dsCongCuNoi(than, cc, function (ho, k) {
    var docLai = 0;
    if (ho === 'diem') { sdd.diem = k || ''; sddNhoDiem(sdd.diem); }
    else if (ho === 'ngay') { sdd.ngay = k || ''; if (sdd.tu) { sdd.tu = ''; sdd.den = ''; docLai = 1; } }
    else if (ho === 'tim') sdd.tim = k;
    else if (ho === 'len') sddDatLen(k);
    else sdd[ho] = k || '';
    if (docLai) go(scrSoDonDatTruoc, true); else sddVeLai();
  });
  var oNgay = document.getElementById('sddNgayO');
  if (oNgay) oNgay.onchange = function () { if (oNgay.value) { sdd.tu = sdd.den = oNgay.value; sdd.ngay = ''; go(scrSoDonDatTruoc, true); } };
  var chan1 = function (id, lam) { var b = document.getElementById(id); if (b) b.onclick = lam; };
  chan1('sddNhieu', function () { sddNhieuDon(kq); });
  chan1('sddLenDon', function () { go(function () { return scrTaoDonNgoai(''); }); });
  chan1('sddThoi', function () { if (chonDe.de === 'gop') sdd.tt = ''; sdd.chon = null; sddVeLai(); });
  chan1('sddChot', sddXongChon);
  /* Khung đơn đang xem trên máy tính. Đổi bộ lọc, hoặc còn ô sửa dở, thì giữ nguyên khung cũ;
     vừa đọc lại đơn thì mở lại đúng đơn đó bằng số mới. */
  var cho = document.getElementById('sddCt');
  if (cho && sddRong() && sdd.mo) {
    if (ovCu && ovCu._khoa === sdd.mo && (suong || (ovCu._do && ovCu._do()))) { cho.appendChild(ovCu); sdd.ov = ovCu; }
    else { sdd.ov = null; var rMo = goc.filter(function (x) { return x.khoa === sdd.mo; })[0]; if (rMo) sddXem(rMo, kq); else sdd.mo = ''; }
  }
  /* Máy tính chưa mở đơn nào: khung phải hiện bánh cần chuẩn bị của phần đang xem, không để trống nửa màn. */
  if (cho && sddRong() && !cho.firstChild && sddConLam(locTt).length) {
    cho.innerHTML = '<div data-sddcho><div style="font-size:14px;color:#475467;line-height:1.5;margin-bottom:12px">Bấm một đơn bên trái để xem giao hàng, món và tiền ở đây.</div>' + sddBangMon(locTt) + '</div>';
  }
  var veDs = function () {
    var d = document.getElementById('sddDs'), n = document.getElementById('sddChot');
    chonSan();
    if (d) d.innerHTML = sddVeDs(loc, kq);
    if (n && sdd.chon) n.textContent = sddNutChon();
    sddTimXa(veDs);
  };
  sddTimXa(veDs);
  than.addEventListener('click', async function (e) {
    if (e.target.closest('#sddCt')) return;
    var kn = e.target.closest('[data-sddkhoang]');
    if (kn) {
      if (kn.getAttribute('data-sddkhoang') === 'nhan') return sddHoiKhoang('Ngày nhận từ ngày đến ngày', sdd.tu || homNay, sdd.den || homNay, function (a, b) { sdd.tu = a; sdd.den = b; sdd.ngay = ''; go(scrSoDonDatTruoc, true); });
      var cu = lenRieng ? sdd.len.split('~') : [addDays(homNay, -6), homNay];
      return sddHoiKhoang('Ngày lên đơn từ ngày đến ngày', cu[0], cu[1], function (a, b) { sddDatLen(a + '~' + b); go(scrSoDonDatTruoc, true); }, addDays(homNay, -30));
    }
    if (e.target.closest('[data-sddngay]')) { if (oNgay) { try { oNgay.showPicker(); } catch (er) { oNgay.focus(); oNgay.click(); } } return; }
    /* v1163: nút X đầu hàng chip. Tắt mọi bộ lọc và ô tìm trong một lần vẽ; đang xem một ngày lẻ thì đọc lại đơn. */
    if (e.target.closest('[data-sddbo]')) {
      var ngayRieng = sdd.tu;
      sddBoLoc();
      sddNhoDiem('');
      return ngayRieng ? go(scrSoDonDatTruoc, true) : sddVeLai();
    }
    var tc = e.target.closest('[data-sddtatca]');
    if (tc && sdd.chon) {
      sddBamTatCa(loc.filter(function (x) { return sddKhop(x, sdd.tim); }), tc.getAttribute('data-sddtatca') === '1'); veDs();
      return;
    }
    var t = e.target.closest('[data-sddthe]'), viec = e.target.closest('[data-sddviec]');
    if (t) {
      var r = (sdd.chon ? loc : goc).filter(function (x) { return x.khoa === t.getAttribute('data-sddthe'); })[0];
      if (!r) return;
      if (sdd.chon) { sddBamChon(r); veDs(); return; }
      if (viec) return sddLam(r, viec.getAttribute('data-sddviec'));
      if (!sddRong()) return sddXem(r, kq);
      if (sdd.mo === r.khoa && sdd.ov && sdd.ov.isConnected) return;
      /* Đơn đang xem còn ô chưa lưu thì hỏi trước khi mở đơn khác. */
      if (opt.dangDo() && !await confirmSheet('Bỏ thay đổi chưa lưu?', 'Các ô vừa sửa trên đơn đang xem chưa được lưu.', 'Bỏ thay đổi', true)) return;
      sdd.mo = r.khoa; veDs();
      return sddXem(r, kq);
    }
    t = e.target.closest('[data-sddxak]');
    if (t) return sddBamXa(t.getAttribute('data-sddxak'), veDs);
    t = e.target.closest('[data-sddsap]');
    if (t) { sddDatSap(t.getAttribute('data-sddsap')); return sddVeLai(); }
    t = e.target.closest('[data-sddso]');
    if (t) { var k = t.getAttribute('data-sddso'); sdd.tt = sdd.tt === k ? '' : k; return sddVeLai(); }
    /* Dòng báo đếm mọi đơn có thể quên giao của điểm, nguồn đang chọn, nên bấm vào thì bỏ các bộ lọc khác cho đủ số. */
    if (e.target.closest('[data-sddquen]')) { sddBoLoc(['diem', 'nguon']); if (sdd.sap === 'gap') sdd.sap = 'ngay'; sdd.ngay = 'quen'; return sddVeLai(); }
    if (e.target.closest('[data-sdddoi]')) {
      /* Số trên dòng đếm trước cờ, trạng thái, YCSX và ô tìm, nên bật Xem thì bỏ bốn lọc đó: báo bao nhiêu đơn là ra đủ bấy nhiêu. */
      if (sdd.dau === 'xndoi') sdd.dau = ''; else { sdd.dau = 'xndoi'; sdd.co = sdd.tt = sdd.yc = sdd.tim = ''; }
      return sddVeLai();
    }
    if (e.target.closest('[data-sddbanh]')) return htkBanhCoSan();
    t = e.target.closest('[data-sddco]');
    if (t) { var kc = t.getAttribute('data-sddco'); sdd.co = sdd.co === kc ? '' : kc; return sddVeLai(); }
    if (e.target.closest('[data-sddinco]')) return sddInCo(sddCoChon(locTt).ds);
    if (e.target.closest('[data-conhanh]')) return coTaoNhanh(false);
    if (e.target.closest('[data-sddmon]')) sddXemMon(locTt); /* cùng tập đơn với con số trên nút */
  });
  var o = document.getElementById('sddDsTim');
  if (o) {
    o.addEventListener('input', function () { sdd.tim = o.value.trim(); veDs(); });
    /* Dán cột mã từ Excel, Zalo: ô một dòng nuốt mất dấu xuống dòng, các mã dính liền nhau. Đổi thành dấu cách trước. */
    o.addEventListener('paste', function (e) {
      var chu = e.clipboardData ? e.clipboardData.getData('text') : '';
      if (!/[\r\n\t]/.test(chu.trim())) return;
      e.preventDefault();
      o.setRangeText(chu.trim().replace(/\s+/g, ' '), o.selectionStart, o.selectionEnd, 'end');
      sdd.tim = o.value.trim(); veDs();
    });
  }
  if (rCanMo && !sddRong()) return sddXem(rCanMo, kq);
}

/* Đổi bộ lọc Ngày lên đơn. Màn mở sẵn ở đơn NHẬN hôm nay, mà đơn vừa lên thường nhận ngày khác: lọc theo ngày lên thì
   mở ra mọi ngày nhận, bỏ lọc thì trả lại Hôm nay. Bộ lọc đã lưu có ghi rõ ngày nhận thì giữ đúng ngày đó. */
function sddDatLen(k) {
  if (locDangAp('ngay')) { sdd.len = k || ''; sdd.lenCu = 0; return; }
  if (k && !sdd.len && sdd.ngay === 'hom_nay') { sdd.ngay = ''; sdd.lenCu = 1; }
  if (!k && sdd.lenCu) { if (!sdd.ngay && !sdd.tu) sdd.ngay = sddNgayMac(); }
  if (!k) sdd.lenCu = 0;
  sdd.len = k || '';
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
function sddXemMon(rows) { sddSheet(sddBangMon(rows)); }
function sddBangMon(rows) {
  var mon = sddTongMon(sddConLam(rows)), nKem = mon.filter(function (m) { return m.kem; }).length;
  return '<div style="font-size:17px;font-weight:800;margin-bottom:6px">Cần chuẩn bị · ' + (mon.length - nKem) + ' món</div>' +
    mon.map(function (m, i) {
      return (nKem && i === mon.length - nKem ? '<div data-sddkem style="font-size:14px;font-weight:800;color:#475467;margin-top:14px;padding-bottom:4px">Đồ kèm theo đơn · ' + nKem + ' món</div>' : '') + sddMonDong(m.ten, m.anh, '<b style="font-size:15px">' + vdSl(m.sl, m.dvt) + '</b>');
    }).join('');
}
/* THUẦN: tên màn gốc theo khoá điều hướng. */
var SDD_TEN_MAN = { HTK: 'Madeleine', VD: 'Chi tiết vận đơn', DGQ: 'Đơn giao của quầy', DDT: 'Đơn bánh thiết kế riêng', EVT: 'đơn event' };
function sddMo(r) {
  if (r.man === 'HTK') return go(function () { return scrHoiThoai(r.mo); });
  if (r.man === 'DGQ') return go(function () { return scrDonGiaoQuay(r.diem); });
  if (r.man === 'DDT') { ddtMo = r.mo; return go(scrDonDatTruocCt); }
  if (r.man === 'BSI') return sddMoSi(r);
  if (r.man === 'EVT') return go(function () { return scrEvXem(r.mo); });
  /* v1097: mở đúng vận đơn của đơn này, không mở danh sách cả ngày. */
  return sddCoVd(r, function (v) { go(function () { return scrVdView(v.name); }); });
}
/* v828 (anh Việt 15/12/2026): chi tiết đơn vẽ lại thành khối, chip, ô điền (kiểu A). Chỉ đơn chat lên
   thẳng ERP (r.sua) sửa được ngay trên màn, qua đúng đường Sửa đơn của Chat tư vấn (máy chủ kiểm khoá,
   giữ giá, so phiên bản). Đơn từ thời Pancake không có trong sổ đơn thì chỉ xem; nguồn khác sửa ở màn gốc. */
var SDD_KHOA_SUA = {
  pancake: 'Đơn cũ không còn trong sổ đơn: chỉ xem lại được.',
  chat: 'Đơn cũ không còn trong sổ đơn: chỉ xem lại được.',
  web: 'Đơn khách đặt trên web: sửa ở Chi tiết vận đơn.',
  quay: 'Đơn web tại quầy: sửa ở màn Đơn giao của quầy.',
  dat_truoc: 'Bánh thiết kế riêng: sửa ở màn Đơn bánh thiết kế riêng.',
  event: 'Đổi món, ngày giao, giá, thu tiền và việc các bộ phận: bấm Mở đơn event.'
};
/* THUẦN: câu vì sao đơn không sửa trên màn này, rỗng là sửa được. */
function sddLyDoKhoa(r) {
  if (r && r.sua) return '';
  return SDD_KHOA_SUA[(r || {}).nguon] || 'Đơn này sửa ở màn gốc.';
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
    sddHangMa(r.ma, sddNguonCt(r, r.nhan_nguon || '', (sdd.kq || {}).hom_nay)) + '</div>' + sddChipTt(r) + '</div>' + sddChipMa(r.ma_nguon) +
    '<div style="font-size:18px;font-weight:800;margin-top:6px;overflow-wrap:anywhere">' + h(r.khach || 'Khách') + '</div>' + (r.ten_event ? '<div style="font-size:14.5px;color:#475467;overflow-wrap:anywhere">' + h(r.ten_event) + '</div>' : '');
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
/* Điện thoại: bảng xem đơn kéo từ dưới lên. Máy tính: cùng nội dung đó nằm ở khung bên phải danh sách. */
function sddMoSheetCt(html) {
  var cho = sddRong() && document.getElementById('sddCt'), ov;
  if (cho) {
    ov = document.createElement('div');
    ov.innerHTML = html;
    ov._khoa = sdd.mo;
    /* Đóng (lưu xong, sang màn khác) thì thôi nhớ khung này, lần vẽ sau đọc lại đơn cho đúng bản mới. */
    ov.remove = function () { if (sdd.ov === ov) sdd.ov = null; if (ov.parentNode) ov.parentNode.removeChild(ov); };
    cho.innerHTML = ''; cho.appendChild(ov); cho.scrollTop = 0;
    return (sdd.ov = ov);
  }
  ov = sddSheet(html);
  var b = ov.querySelector('.shb'); if (b) { b.style.maxHeight = '92vh'; b.style.background = '#f8fafc'; }
  return ov;
}
/* Tìm vận đơn của đơn rồi mới làm tiếp. Đơn vừa lên chưa vào giao hàng thì đồng bộ ngày của đơn, đọc lại đúng dòng đó. */
async function sddCoVd(r, lam) {
  /* vd_lech: lần trước vận đơn chưa đổi theo đơn event, phải đồng bộ xong mới giao, in. */
  if (r.vdo && r.vdo.name && !r.vd_lech) return lam(r.vdo);
  var con = vgbManNay(), v = null, kqLap = null;
  busy(true);
  try {
    if (r.nguon === 'si') kqLap = await api('vagabond.si_van_don.lap', { name: r.mo });
    else if (r.nguon === 'event') kqLap = await api('vagabond.event_van_don.lap', { name: r.mo });
    else await api('vagabond.van_don.dong_bo_pancake', { ngay: r.ngay });
    var kq = await api('vagabond.so_don.danh_sach', { tu: r.ngay, den: r.ngay });
    v = ((kq.rows || []).filter(function (x) { return x.khoa === r.khoa; })[0] || {}).vdo;
  } catch (e) { busy(false); if (con()) toast(errMsg(e), 7000); return; }
  busy(false);
  if (!con()) return;
  if (!v) return toast('Đơn này chưa vào danh sách giao hàng. Kiểm ngày nhận, địa chỉ của đơn rồi bấm lại sau ít phút.', 7000);
  r.vdo = v; r.vd_lech = 0;
  /* Mở lại vận đơn từng gọi xe: chuyến cũ bên hãng còn đó, người bấm phải biết trước khi gọi xe mới. */
  if (kqLap && kqLap.nhac && !await confirmSheet('Còn chuyến xe cũ', kqLap.nhac, 'Đã rõ, làm tiếp')) return;
  if (!con()) return;
  return lam(v);
}
/* Đơn chờ khách trả tiền mà cũng không thu hộ: chữ để nhắc trước khi giao, rỗng là không cần nhắc. */
function sddChuaTra(r) { return r.tt === 'cho_tt' && !(Number(r.thu) > 0) ? (r.khach || 'Khách') + ' · ' + r.ma : ''; }
/* Thông tin để đối chiếu hộp bánh, một nguồn cho lúc trao khách và lúc kiểm hộp. */
function sddDoiChieu(r) { return { name: (r.vdo || {}).name, khach: r.khach, ma: r.ma, sdt: r.sdt, loi_chuc: r.loi_chuc, gc: r.gc, mon: r.mon }; }
/* Việc giao hàng chung cho nút trên dòng, bảng xem đơn và khung bên phải: cùng một hàm, cùng một luật. */
function sddLam(r, k) {
  sddGhiMo(r);
  if (k === 'goc') return sddMo(r);
  if (k === 'qr') return ddeMoQr(r.don_erp);
  if (k === 'gan') return sddCoVd(r, function (v) { return vdChonShipper(v.name, Object.assign({}, v, { khach: r.khach, gio_giao: r.gio, ma_don: r.don_erp || r.ma, hen_lay: r.tu_lay ? 1 : 0, diem_hen: v.lech_diem ? v.lech_diem.ma : r.diem, chua_tra: sddChuaTra(r), goi_y: r.gy }), sddTaiLai); });
  if (k === 'hop') return sddCoVd(r, function () { vdKiemHop(sddDoiChieu(r), sddTaiLai); });
  if (k === 'td') return vdChepLinkTheoDoi(r.vdo.name);
  if (k === 'duong') return vdMoDuong(vdDich(r.vdo && (r.vdo.dia_chi || r.vdo.lat) ? r.vdo : r));
  if (k === 'henlai') return vdHenLai(r.vdo.name, r.vdo.ly_do_loi, sddTaiLai);
  if (k === 'in') return sddCoVd(r, function (v) { return vdInPhieu([v.name]); });
  if (k === 'ct') return sddCoVd(r, function (v) { go(function () { return scrVdView(v.name); }); });
  if (k === 'xe') return sddCoVd(r, async function (v) {
    if (sddChuaTra(r) && !await vdHoiChuaTra([sddChuaTra(r)])) return;
    if (VD_HANG_XE.indexOf(v.kenh) >= 0) return vdMoXe(v.name, v.kenh);
    vdChonXe(v.name);
  });
  if (k === 'lay') return sddCoVd(r, async function (v) {
    /* Còn tiền phải thu thì mở chi tiết: khối thu tiền tại quầy nằm trên nút Khách đã lấy. */
    if (Number(r.thu) > 0) return go(function () { return scrVdView(v.name); });
    if (!await vdHoiTrao(sddDoiChieu(r))) return;
    busy(true);
    try { await api('vagabond.van_don.giao_xong', { name: v.name }); toast('Đã ghi: khách đã lấy bánh.', 3000); }
    catch (e) { toast(errMsg(e), 7000); }
    finally { busy(false); }
    sddTaiLai();
  });
}
/* Khối GIAO HÀNG đầu bảng xem đơn. Đơn có màn riêng của nguồn (quầy, thiết kế riêng, sỉ) thì không có khối này. */
function sddKhoiGiao(r) {
  var v = r.vdo, ai = sddNguoiGiao(r), con = r.nhom !== 'xong' && r.nhom !== 'huy';
  if (sddRieng(r) || (!v && !con)) return '';
  var b = v ? buocVanDon(v) : { buoc: [{ ten: 'Tạo vận đơn' }, { ten: 'Phân công' }, { ten: 'Đang giao' }, { ten: 'Đã giao' }], hienTai: 0 };
  v = v || {};
  var nut = [], henLai = v.trang_thai === 'Không giao được' && r.don_erp && isSales();
  if (henLai) nut.push(sddNut('henlai', '📅 Hẹn giao lại', 1));
  if (con && isSales() && !r.cho_hoa_don) nut.push(sddNut('gan', '🛵 ' + (r.nhom === 'lay' ? 'Đổi điểm, đổi sang giao' : ai.ten ? 'Đổi người giao' : 'Phân công giao hàng'), henLai ? 0 : 1));
  if (con && isSales() && !v.booking_id && !r.cho_hoa_don) nut.push(sddNut('xe', v.kenh !== 'Ahamove' && VD_HANG_XE.indexOf(v.kenh) >= 0 ? '🚕 Ghi cuốc xe' : '🚕 Xe hãng'));
  if (v.dia_chi || v.lat || r.dia_chi) nut.push(sddNut('duong', '🗺️ Chỉ đường'));
  if (v.name) nut.push(sddNut('in', '🖨️ In phiếu'));
  if (r.nhom === 'dang' && vdCoTheoDoi(v)) nut.push(sddNut('td', '🔗 Link theo dõi'));
  if (con && v.name && !v.roi_bep_luc && !r.cho_hoa_don) nut.push(sddNut('hop', '📦 ' + (v.hop === 1 ? 'Kiểm lại hộp' : 'Kiểm hộp')));
  if (r.nhom === 'lay' || (sddTrongO(r, 'gan') && r.tu_lay && v.name)) nut.push(sddNut('lay', '✓ Khách đã lấy'));
  if (v.name) nut.push(sddNut('ct', con ? 'Đã giao, ảnh, ký nhận' : 'Ảnh giao, ký nhận'));
  return sddDauNham(r, 1) + sddKhoi('GIAO HÀNG', vdKhoiXn(v.xn, isSales()) + vdKhoiDoi(v.doi, isSales()) + '<div style="margin-bottom:8px">' + veBuoc(b.buoc, b.hienTai, 'Tiến độ giao hàng') + '</div>' +
    sddDongXem('Người giao', ai.ten ? '<b>' + h(ai.ten) + '</b>' + (v.chuyen ? ' · 🧺 ' + h(v.chuyen) : '') : r.nhom === 'lay' ? 'Khách tự lấy' : con ? '<b style="color:#c2410c">Chưa có</b>' : '') +
    (isSales() ? vdDongTaiXe(v, sddDongXem) : '') +
    sddDongXem('Lý do', v.ly_do_loi ? '<b style="color:#b42318">' + h(v.ly_do_loi) + '</b>' : '') +
    (v.name ? '' : '<div style="font-size:13.5px;color:#475467;line-height:1.5;padding:6px 0">Đơn chưa vào danh sách giao hàng. Chọn người giao là hệ thống tự đưa vào.</div>') +
    (nut.length ? '<div class="sdd-nut">' + nut.join('') + '</div>' : ''));
}
/* hoi(sang): hỏi trước khi rời form còn ô chưa lưu. Bấm việc giao hàng thì đóng bảng kéo lên, khung máy tính giữ nguyên. */
function sddNutCo1(r) {
  if (SDD_MAN_RIENG[r.nguon] || r.nhom === 'huy') return '';
  var da = !!r.co_in_luc, luc = String(r.co_in_luc || '');
  /* Cờ làm tay, hay in hỏng: đổi dấu ngay trên đơn. */
  return sddChipCo(r) + (da ? '<div data-sddcoai style="font-size:13.5px;color:#475467;margin-top:6px">In lúc ' + h(sddGioGon(luc.slice(11, 16)) + ' ' + luc.slice(8, 10) + '/' + luc.slice(5, 7) + (r.co_in_ten ? ', ' + r.co_in_ten : '')) + '</div>' : '') +
    coNut('data-sddco1', da ? '🖨️ In lại cờ đơn này' : '🖨️ In cờ cho đơn này', ';width:100%;margin-top:10px;min-height:46px') +
    (r.co_in ? coNut('data-sddcodau="' + (r.co_in === 'roi' ? 0 : 1) + '"', r.co_in === 'roi' ? 'Đánh dấu chưa in cờ' : 'Đánh dấu đã có cờ', ';width:100%;margin-top:8px') : '');
}
/* da: 1 là đã có cờ, 0 là chưa in. */
function sddGhiCo(r, da, xong) {
  var dau = r.vdo && r.vdo.name ? r.co_dau || '' : '';
  sddCoVd(r, async function (v) {
    var con = vgbManNay();
    busy(true);
    try { await api('vagabond.co_banh.da_in', { don: JSON.stringify([{ vd: v.name, dau: dau }]), bo: da ? 0 : 1 }); } catch (e) { busy(false); return toast(errMsg(e), 6000); }
    busy(false);
    toast(da ? 'Đã đánh dấu đơn này có cờ.' : 'Đã đánh dấu đơn này chưa in cờ.');
    if (con()) xong();
  });
}
function sddGanGiao(ov, r, hoi) {
  var nutCo = ov.querySelector('[data-sddco1]');
  if (nutCo) nutCo.onclick = function () { sddCoVd(r, function () { if (!sddRong()) ov.remove(); sddInCo([r]); }); };
  ov.addEventListener('click', function (e) {
    var cd = e.target.closest('[data-sddcodau]');
    if (cd) return sddGhiCo(r, cd.getAttribute('data-sddcodau') === '1', function () { if (hoi) return hoi(sddTaiLai); if (ov !== sdd.ov) ov.remove(); sddTaiLai(); });
    var bao = e.target.closest('[data-dabao]');
    if (bao) return vdDaBao(r.vdo.name, bao.getAttribute('data-dabao'), function () { if (hoi) return hoi(sddTaiLai); if (ov !== sdd.ov) ov.remove(); sddTaiLai(); });
    var xnx = e.target.closest('[data-xnxong]');
    if (xnx) return vdXnXong(r.vdo.name, xnx.getAttribute('data-xnxong'), function () { if (hoi) return hoi(sddTaiLai); if (ov !== sdd.ov) ov.remove(); sddTaiLai(); });
    var t = e.target.closest('[data-sddviec]');
    if (!t) return;
    var k = t.getAttribute('data-sddviec');
    if (k === 'duong' || k === 'td' || k === 'in') return sddLam(r, k);
    if (hoi) return hoi(function () { sddLam(r, k); });
    if (ov !== sdd.ov) ov.remove();
    sddLam(r, k);
  });
}
/* Xem gọn (đơn không sửa trên màn này, hay máy chủ báo khoá): cùng bố cục khối, kèm lý do. */
function sddXemChi(r, kq, lyDo) {
  var mon = (r.mon || []).map(function (m) { return sddMonDong(m.ten, m.anh, '<b style="font-size:15px">' + vdSl(m.sl, m.dvt) + '</b>'); }).join('') ||
    '<div style="font-size:14px;color:#667085">Chưa có món.</div>';
  var ov = sddMoSheetCt(sddDauCt(r) + sddKhoiGiao(r) +
    sddKhoi('NHẬN BÁNH', sddDongXem('Ngày nhận', h(sddNgayThuong(r.ngay, kq.hom_nay)) + (r.gio ? ' · <b>' + sddLien(sddGioGon(r.gio)) + '</b>' : '')) +
      sddDongXem('Điểm làm bánh', sddChipNguon(r) && !r.diem ? '' : r.diem ? h(sddTenDiem(kq, r.diem)) : '<b style="color:#b42318">Chưa rõ điểm</b>') +
      sddDongXem('Cách nhận', r.tu_lay ? 'Khách tự lấy' : 'Giao tận nơi') +
      sddDongXem('Địa chỉ', r.tu_lay ? '' : sddThieuDiaChi(r) ? '<b style="color:#b42318">' + sddChuThieuDc(r) + '</b>' : h(r.dia_chi || '')) +
      sddDongXem('Điện thoại', h(r.sdt || ''))) +
      sddKhoi('LỜI CHÚC VÀ GHI CHÚ', (vdGcDu(sddGc(r)) || '<div style="font-size:14px;color:#667085">Không có lời chúc.</div>') + sddNutCo1(r)) +
    sddKhoi('MÓN', vdChipXn((r.vdo || {}).xn) + mon) +
    sddKhoiErp(r) +
    sddKhoi('THANH TOÁN', (r.tien ? sddDongXem(r.nguon === 'event' ? 'Giá gói' : 'Tổng đơn', money(r.tien) + ' đ') : '') +
      (r.nguon === 'event' ? sddDongXem('Khách đã trả', r.da_thu > 0 ? money(r.da_thu) + ' đ' : '') + sddDongXem('Còn phải thu', r.tien ? '<b>' + money(r.con || 0) + ' đ</b>' + (r.tra_sau && r.con > 0 ? ' · trả sau hoá đơn' : '') : '') : '') +
      sddDongXem('Cần thu khi giao', Number(r.thu) > 0 ? '<b>' + money(r.thu) + ' đ</b>' : h(r.nhan_thu || 'Không thu'))) +
    '<div style="font-size:13.5px;color:#475467;margin:12px 2px 0;line-height:1.5">🔒 ' + h(lyDo) + '</div>' +
    sddChanCt(r, ''));
  var b = ov.querySelector('#sddMoGoc');
  if (b) b.onclick = function () { ov.remove(); sddMo(r); };
  sddGanGiao(ov, r);
  sddGanErp(ov);
}
/* Còn đứng ở màn này và, trên máy tính, chưa bấm sang đơn khác: đơn trả lời muộn không đè đơn đang xem. */
function sddConXem(r) {
  var con = vgbManNay();
  return function () { return con() && !(sddRong() && sdd.mo && sdd.mo !== r.khoa); };
}
async function sddXem(r, kq) {
  sddGhiMo(r);
  /* v965, v975: đơn trong sổ đơn ERP (mọi nguồn) có đủ nút sửa, tiền, huỷ ngay trên bảng xem đơn. */
  if (r.don_erp) return ddeXem(r, kq);
  if (r.man === 'BSI') return sddXemSi(r, kq);
  var lyDo = sddLyDoKhoa(r);
  if (lyDo) return sddXemChi(r, kq, lyDo);
  var d, con = sddConXem(r);
  busy(true);
  try { d = await api('vagabond.sua_don.mo_sua_don', { ma: r.sua }); }
  catch (e) { busy(false); if (!con()) return; return sddXemChi(r, kq, errMsg(e)); }
  busy(false);
  /* Codex #813: rời màn trong lúc chờ thì không bật form sửa đè màn mới. */
  if (!con()) return;
  sddFormSua(r, kq, d);
}
/* Đơn sỉ (anh Việt 30/12/2026: "làm gọn lại cho nó đồng bộ với lại màn đơn hàng"): xem và làm hết việc ngay ở màn Đơn hàng.
   Thân đơn dùng chung với màn Đơn sỉ web (bsiThanCt), khối GIAO HÀNG là của đơn lẻ. */
async function sddXemSi(r, kq) {
  var con = sddConXem(r), d;
  busy(true);
  try { d = await api('vagabond.banh_si.xem_don', { name: r.mo }); }
  catch (e) { busy(false); if (con()) sddXemChi(r, kq, 'Chưa mở được đơn: ' + errMsg(e)); return; }
  busy(false);
  if (!con()) return;
  var chinh = bsiNutChinh(d);
  var ov = sddMoSheetCt(sddDauCt(r) + bsiThanCt(d, sddKhoiGiao(r)) +
    (chinh ? '<div style="height:12px"></div><div style="position:sticky;bottom:-18px;background:#f8fafc;padding:10px 0;border-top:1px solid #eaecf0">' + chinh + '</div>' : ''));
  d.lai = function () { ov.remove(); sddTaiLai(); };
  sddGanGiao(ov, r);
  bsiNoiCt(ov, d);
}
/* Bấm nút việc trên thẻ đơn sỉ: mở đơn tại chỗ. Máy tính thì đơn nằm ở khung bên phải. */
function sddMoSi(r) {
  /* Kết quả tìm mã có thể nằm ngoài khoảng ngày đang đọc: danh sách không có dòng để chọn thì mở thẳng cả đơn. */
  if (!((sdd.kq || {}).rows || []).some(function (x) { return x.khoa === r.khoa; })) { bsiMo = r.mo; return go(scrDonSiWebCt); }
  if (!sddRong()) return sddXem(r, sdd.kq);
  sdd.mo = r.khoa; sdd.ov = null;
  sddVeLai();
}
/* Ô Đơn sỉ web mở thẳng màn Đơn hàng, lọc sẵn nguồn sỉ, mọi ngày tới. Bếp, kho không có màn Đơn hàng thì vẫn vào scrDonSiWeb. */
function sddMoDonSi() {
  if (!coQuyenSdd()) return go(scrDonSiWeb);
  sddBoLoc();
  sdd.nguon = 'si'; sdd.diem = ''; sdd.sap = 'ngay'; sdd.chon = null;
  return go(scrSoDonDatTruoc);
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
      sddONhap('ghi_chu', 'Ghi chú cho The Vagabond', gt('ghi_chu'), 1) +
      '<button type="button" data-sddvat="1" style="display:flex;flex-direction:row;width:100%;justify-content:space-between;align-items:center;gap:10px;margin:12px 0 0;min-height:52px;background:none;border:0;padding:0;text-align:left;font:inherit;color:inherit;cursor:pointer">' +
      '<span><b style="font-size:14.5px">Xuất hoá đơn VAT</b><span style="display:block;font-size:13px;color:#475467">' + (vat ? 'Có, điền thông tin công ty bên dưới' : 'Không xuất') + '</span></span>' +
      '<span style="flex:none;width:52px;height:30px;border-radius:999px;position:relative;background:' + (vat ? '#0b2a33' : '#d0d5dd') + '"><span style="position:absolute;top:3px;' + (vat ? 'right:3px' : 'left:3px') + ';width:24px;height:24px;border-radius:50%;background:#fff"></span></span></button>' +
      (vat ? sddONhap('mst', 'Mã số thuế', gt('mst')) + '<div style="font-size:13px;color:#475467;margin-top:4px">' + XHD_NHAC_MST + '</div>' + sddONhap('ten_cty', 'Tên công ty', gt('ten_cty')) +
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
  var html = sddDauCt(r) + sddKhoiGiao(r) +
    sddKhoi('KHÁCH HÀNG', '<div style="display:flex;flex-direction:row;gap:10px"><div style="flex:1;min-width:0">' + sddONhap('ten', 'Tên người đặt', gt('ten')) +
      '</div><div style="flex:1;min-width:0">' + sddONhap('sdt', 'Số điện thoại', gt('sdt')) + '</div></div>') +
    sddKhoi('NHẬN BÁNH', '<div id="sddKNhan">' + veNhan() + '</div>') +
    sddKhoi('LỜI CHÚC VÀ HOÁ ĐƠN', '<div id="sddKHd">' + veHd() + '</div>') +
    sddKhoi('MÓN', vdChipXn((r.vdo || {}).xn) + '<div id="sddKMon">' + veMon() + '</div>') +
    sddKhoiErp(r) +
    sddKhoi('THANH TOÁN', sddDongXem('Tổng đơn', money(sua.tong_cu || r.tien || 0) + ' đ') + sddDongXem('Cần thu khi giao', thu) +
      '<div style="font-size:13px;color:#475467;margin-top:6px">Giảm giá giữ như lúc lên đơn. Đổi cách trả thì mở đơn, mục Thanh toán. Đổi món thì máy tính lại tổng và tiền còn thiếu khi bấm Lưu thay đổi.</div>') +
    sddChanCt(r, '<button class="btn" id="sddLuu" style="margin:0;flex:1.3 1 0;width:auto;min-width:0;min-height:48px">💾 Lưu thay đổi</button>');
  var ov = sddMoSheetCt(html);
  sddGanErp(ov);
  /* Giao hàng nằm chung bảng với form: bấm Chọn người giao khi form còn ô chưa lưu thì hỏi trước. */
  sddGanGiao(ov, r, function (sang) { return sddRoiForm(ov, p, f, sang); });
  ov._do = function () { return sddCoDoi(p, f); };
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
      var mo = await confirmSheet('Gửi QR phần còn thiếu', 'Tổng đơn tăng, khách còn thiếu tiền. Mở Madeleine để gửi QR cho khách?', 'Mở chat');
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

/* ===== v965, v975: bảng xem đơn của sổ đơn ERP (mọi nguồn) ở Quản lý đơn hàng đặt trước =====
   Lên đơn, sửa đơn dùng thẻ Tạo đơn của Chat tư vấn khách (scrTaoDonNgoai, 97), không có màn riêng.
   dde: đơn đang mở {ma, don, r, kq, ov, ghi (được sửa), dang (đang gửi)}. */
var dde = null;
function ddeOSo(k, nhan, gt) {
  return sddONhap(k, nhan, gt ? money(gt) : '').replace('<input ', '<input data-oso="tien" inputmode="numeric" placeholder="0" ');
}
function ddeChipTt(tt, ten) {
  var m = tt === 0 ? ['#fffaeb', '#93370d'] : tt === 1 ? ['#eff8ff', '#175cd3'] : tt >= 6 ? ['#f2f4f7', '#475467'] : tt === 3 ? ['#ecfdf3', '#067647'] : ['#fef3f2', '#b42318'];
  if (tt === 2) m = ['#fffaeb', '#93370d'];
  return '<span style="flex:none;background:' + m[0] + ';color:' + m[1] + ';border-radius:999px;padding:6px 12px;font-size:13px;font-weight:700">' + h(ten) + '</span>';
}
async function ddeXem(r, kq) {
  var con = sddConXem(r), x;
  busy(true);
  try { x = await api('vagabond.don_erp.mo', { ma: r.don_erp }); }
  catch (e) { busy(false); if (con()) sddXemChi(r, kq, 'Chưa mở được đơn: ' + errMsg(e)); return; }
  busy(false);
  if (con()) ddeVe({ ma: x.don.ma, don: x.don, gc: x.gc, r: r, kq: kq, ghi: x.duoc_ghi });
}
function ddeVe(d) {
  if (d.ov) d.ov.remove();
  dde = d;
  var don = d.don, p = don.p, r = d.r, t = don.tien, ch = String(p.cua_hang || '');
  var khoa = don.khoa || (d.ghi ? '' : 'Chỉ Sales và quản lý cửa hàng sửa đơn được.');
  function dong(a, b) { return sddDongXem(a, b); }
  function nut(id, chu, them) { return '<button type="button" class="btn gh" id="' + id + '" style="margin:0;min-height:48px' + (them || '') + '">' + chu + '</button>'; }
  var mon = p.mon.map(function (m) {
    return sddMonDong(m.ten || m.ma, m.anh, '<span style="flex:none;text-align:right"><b style="font-size:15px">' + vdSl(m.sl) + '</b><span style="display:block;font-size:13px;color:#475467">' +
      (m.qua ? 'Quà tặng' : money(m.gia * m.sl - (Number(m.giam) || 0)) + ' đ') + '</span></span>');
  }).join('');
  var con = t.con > 0, tra = con || t.da_tra > 0, nhan = p.nhan_rieng ? h(p.ten_nhan) + (p.sdt_nhan ? ' · ' + h(p.sdt_nhan) : '') : '';
  var html = '<div style="display:flex;justify-content:space-between;align-items:flex-start;gap:8px"><div style="min-width:0">' + sddHangMa(don.ma, sddNguonCt(r, don.nguon || r.nhan_nguon || '', d.kq.hom_nay)) + '</div>' + ddeChipTt(don.tt, don.tt_ten) + '</div>' + sddChipMa(r.ma_nguon) +
    '<div style="font-size:18px;font-weight:800;margin-top:6px;overflow-wrap:anywhere">' + h(p.ten || 'Khách') + '</div>' + (don.tt >= 6 ? '' : sddKhoiGiao(r)) +
    (khoa ? '<div style="font-size:14px;color:#475467;background:#eef0f3;border-radius:12px;padding:11px 13px;margin-top:10px">🔒 ' + h(khoa) + (don.huy_ly_do ? ' Lý do huỷ: ' + h(don.huy_ly_do) + '.' : '') + '</div>' : '') +
    sddKhoiErp(don.erp || {}) +
    sddKhoi('NHẬN BÁNH', dong('Ngày nhận', p.ngay ? h(sddNgayThuong(p.ngay, d.kq.hom_nay)) + (p.khung_gio ? ' · <b>' + h(p.khung_gio) + '</b>' : '') : '') +
      dong('Điểm làm bánh', ch ? h(sddTenDiem(d.kq, ch) || ch) : '<b style="color:#b42318">Chưa rõ điểm</b>') + dong('Cách nhận', p.tu_lay ? 'Khách tự lấy' : 'Giao tận nơi') +
      dong('Địa chỉ', p.tu_lay ? '' : h(p.dia_chi)) + dong('Người đặt', h(p.sdt)) + dong('Người nhận', nhan)) +
    sddKhoi('MÓN', vdChipXn((r.vdo || {}).xn) + mon) +
    (p.loi_chuc || p.ghi_chu || p.hd ? sddKhoi('LỜI CHÚC VÀ HOÁ ĐƠN', (d.gc ? vdGcDu(d.gc) : dong('Lời chúc', h(p.loi_chuc))) +
      dong('Ghi chú', h(p.ghi_chu).replace(/\n/g, '<br>')) + dong('Hoá đơn VAT', p.hd ? h([p.mst || 'Không có mã số thuế', p.ten_cty].filter(Boolean).join(' · ')) : '') + (don.tt >= 6 ? '' : sddNutCo1(r))) : '') +
    sddKhoi('THANH TOÁN', (t.giam ? dong('Giảm giá', '-' + money(t.giam) + ' đ') : '') + (t.diem ? dong('Điểm thành viên', '-' + money(t.diem) + ' đ') : '') + (t.phi ? dong('Phí giao', money(t.phi) + ' đ') : '') + dong('Tổng đơn', '<b>' + money(t.tong) + ' đ</b>') + ddeDongCach(don, d.ghi) +
      dong('Đã trả', money(t.da_tra) + ' đ') + ddeLanTra(don, d.ghi) + dong(t.da_tra > t.tong ? 'Khách trả dư' : 'Còn thu', '<b>' + money(t.da_tra > t.tong ? t.da_tra - t.tong : t.con) + ' đ</b>')) +
    (don.tra_lai ? '<div style="background:#fef3f2;border:1px solid #fecdca;border-radius:12px;padding:12px 14px;margin-top:12px;font-size:14px;line-height:1.5"><b style="color:#b42318">💸 Trả lại khách ' + money(don.tra_lai.so) + ' đ</b><div style="color:#475467">' +
      (don.tra_lai.co_phieu ? 'Đã có phiếu hoàn tiền, Kế toán xử lý ở màn Hoàn tiền.' : don.tra_lai.hoa_don ? 'Gửi Kế toán chuyển lại phần khách trả dư.' : 'Lập phiếu được sau khi hoá đơn của đơn ghi sổ. Dấu này còn trên đơn tới khi có phiếu.') + '</div>' +
      (don.tra_lai.hoa_don && !don.tra_lai.co_phieu ? '<button type="button" class="btn" id="ddeDu" style="margin:10px 0 0;width:100%;min-height:48px">Chuyển lại tiền dư</button>' : '') + '</div>' : '') +
    /* Đã ghi đủ vẫn mở lại được: ghi nhầm mà không sửa được thì nhân viên giao hàng không thu phần còn thiếu. */
    /* v1162: đơn đang giao khoá sửa nhưng vẫn gửi mã QR, ghi đã trả được (anh Việt 28/12/2026). */
    (khoa ? ((d.ghi || don.duoc_soat) && don.khoa_tra === '' && tra ? '<div style="display:grid;grid-template-columns:1fr 1fr;gap:10px;margin-top:14px">' + (con && d.ghi ? nut('ddeQr', 'Mã QR, link') : '') + nut('ddeTra', 'Ghi đã trả', con && d.ghi ? '' : ';grid-column:1/-1') + '</div>' : '') : '<div style="display:grid;grid-template-columns:1fr 1fr;gap:10px;margin-top:14px">' + (don.tt === 0 ? nut('ddeChot', 'Khách đã chốt đơn', ';grid-column:1/-1') : '') +
      (con ? nut('ddeQr', 'Mã QR, link') : '') + (tra ? nut('ddeTra', 'Ghi đã trả', con ? '' : ';grid-column:1/-1') : '') +
      nut('ddeHuy', 'Huỷ đơn', ';color:#b42318;grid-column:1/-1') + '</div>') + vdLanGan(don.lan_gan) +
    '<div style="height:12px"></div><div style="position:sticky;bottom:-18px;background:#f8fafc;padding:10px 0;display:flex;flex-direction:row;gap:10px;border-top:1px solid #eaecf0">' +
    '<button type="button" class="btn gh" id="ddeGoc" style="margin:0;flex:1 1 0;width:auto;min-width:0;min-height:48px">' + (r.man === 'HTK' && r.mo ? 'Mở chat' : 'Chi tiết vận đơn') + '</button>' +
    (khoa ? '' : '<button type="button" class="btn" id="ddeSua" style="margin:0;flex:1.3 1 0;width:auto;min-width:0;min-height:48px">Sửa đơn</button>') + '</div>';
  var ov = d.ov = sddMoSheetCt(html);
  sddGanGiao(ov, r);
  sddGanErp(ov);
  ov.addEventListener('click', function (e) {
    var b = e.target.closest('button'); if (!b || d.dang) return;
    if (b.id === 'ddeGoc') { ov.remove(); return sddMo(r.man === 'HTK' && r.mo ? r : Object.assign({}, r, { man: 'VD' })); }
    if (b.id === 'ddeSua') { ov.remove(); return go(function () { return scrTaoDonNgoai(d.ma); }); }
    if (b.id === 'ddeChot') return ddeGui('vagabond.don_erp.doi_trang_thai', { ma: d.ma, tt: 1 });
    if (b.id === 'ddeQr') return ddeMoQr(d.ma);
    if (b.id === 'ddeDu') return hoanMoFormDu({ name: don.tra_lai.hoa_don, custom_hddt_so: don.tra_lai.hddt });
    if (b.id === 'ddeTra') return ddeGhiTra();
    if (b.id === 'ddeCach') return ddeDoiCach();
    if (b.id === 'ddeHuy') return ddeHoiHuy();
    var gdGo = b.getAttribute('data-dde-go');
    if (gdGo) return ddeGoNoi((don.noi || []).filter(function (x) { return x.gd === gdGo; })[0]);
  });
}
/* v1310: lên nhầm cách trả thì đổi ngay ở đây, không phải huỷ đơn lên lại. Khách trả rồi, đang ở cổng thẻ, đã giao thì máy nói vì sao. */
function ddeDongCach(don, ghi) {
  var c = don.cach;
  if (!c) return '';
  return sddDongXem('Cách trả', '<span style="display:flex;align-items:center;gap:10px"><span style="flex:1 1 0;min-width:0">' + h(c.ten) +
    (ghi && c.khoa && don.khoa_tra === '' ? '<span style="display:block;font-size:13px;color:#667085;line-height:1.45">' + h(c.khoa) + '</span>' : '') + '</span>' +
    (ghi && !c.khoa ? '<button type="button" class="btn gh" id="ddeCach" style="margin:0;flex:none;width:auto;min-height:44px;padding:0 14px">Đổi</button>' : '') + '</span>');
}
async function ddeDoiCach() {
  var d = dde, c = d.don.cach;
  var k = await hoiChon('Đổi cách trả', 'Đơn ' + h(d.ma) + ' còn thu ' + money(d.don.tien.con) + ' đ. Tổng tiền và link của đơn giữ nguyên.',
    c.ds.map(function (x) { return { k: x.k, nhan: x.ten, mo_ta: x.mo_ta }; }), c.ma);
  if (!k || k === c.ma || dde !== d) return;
  return ddeGui('vagabond.don_erp.doi_cach', { ma: d.ma, cach: k });
}
/* Lịch sử thanh toán: từng khoản kèm ngày giờ (Loan Anh 01/01/2027). Từ hai khoản thì thu về một dòng đếm số, bấm mới mở
   (nguyên tắc 17). Khoản máy tự nối vẫn có dòng riêng bên dưới vì có nút Gỡ; chỉ có khoản đó thì không lặp lại. */
function ddeLanTra(don, ghi) {
  var noi = don.noi || [], ds = don.lan_tra || [], co = {}, nen = 'data-dde-lan style="background:#f8fafc;border-radius:12px;padding:2px 12px;margin:6px 0"';
  noi.forEach(function (x) { co[x.gd] = 1; });
  if (ds.every(function (x) { return co[x.gd]; })) ds = [];
  var ngay = function (x) { var l = String(x.luc || ''); return l.length >= 16 ? l.slice(8, 10) + '/' + l.slice(5, 7) + '/' + l.slice(0, 4) + ' ' + l.slice(11, 16) : ''; };
  var dong = ds.map(function (x) {
    return '<div style="display:flex;justify-content:space-between;gap:10px;padding:6px 0;font-size:14px;line-height:1.4"><span style="min-width:0"><b>' + (ngay(x) || 'Chưa rõ ngày') + '</b><span style="display:block;font-size:13px;color:#475467">' + h(x.cach) +
      (x.tay ? ', Sales ghi' : x.quay ? ', chưa gộp vào Đã trả' : '') + '</span></span><b style="flex:none">' + money(x.tien) + ' đ</b></div>';
  }).join('');
  return (ds.length > 1 ? '<details ' + nen + '><summary style="min-height:44px;display:flex;align-items:center;justify-content:space-between;gap:10px;font-size:14px;cursor:pointer"><span>Lịch sử thanh toán</span><b style="flex:none">' + ds.length + ' khoản ▾</b></summary>' + dong + '</details>' :
    dong ? '<div ' + nen + '>' + dong + '</div>' : '') + noi.map(function (x) { return ddeDongNoi(x, ghi); }).join('');
}
/* v1128: khoản chuyển khoản không ghi mã đơn, máy nối theo số tiền và giờ. Nối nhầm thì gỡ được. */
function ddeDongNoi(x, ghi) {
  return '<div data-dde-noi style="display:flex;align-items:center;gap:10px;background:#eff8ff;border-radius:12px;padding:10px 12px;margin:6px 0"><span style="flex:1 1 0;min-width:0;font-size:14px;line-height:1.45;color:#175cd3">' +
    '<b>Máy đã nhận ' + money(x.tien) + ' đ</b> lúc ' + h(x.luc) + '. Khách không ghi mã đơn, số tiền khớp đúng đơn này.</span>' +
    (ghi ? '<button type="button" class="btn gh" data-dde-go="' + h(x.gd) + '" style="margin:0;flex:none;width:auto;min-height:44px;padding:0 14px">Gỡ</button>' : '') + '</div>';
}
async function ddeGoNoi(x) {
  var ma = dde.ma;
  if (!await confirmSheet('Gỡ khoản này khỏi đơn?', 'Chỉ gỡ khi ' + money(x.tien) + ' đ là tiền của khách khác. Đơn ' + ma + ' sẽ trở lại còn thu, máy không tự nối lại khoản này.', 'Gỡ')) return;
  return ddeGui('vagabond.noi_tien_don.go', { ma: ma, gd: x.gd });
}
/* Ghi xong thì danh sách phía sau và bảng xem đơn cùng theo bản mới. */
async function ddeGui(ham, dl) {
  var d = dde, con = vgbManNay();
  if (d.dang) return;
  d.dang = 1; busy(true);
  try {
    var don = await api(ham, dl);
    toast(don.loi_nhan || 'Đã lưu.', 5000);
    if (!con() || dde !== d || !d.ov.isConnected) return;
    d.ov.remove(); d.ov = null; d.dang = 0;
    await go(scrSoDonDatTruoc, true);
    /* Máy tính: danh sách vẽ lại xong thì tự mở lại đơn này ở khung bên phải (sdd.mo). */
    if (dde === d && !sddRong()) ddeVe(Object.assign({}, d, { don: don }));
  } catch (e) { toast(errMsg(e), 8000); }
  finally { d.dang = 0; busy(false); }
}
/* v1149 (anh Việt 28/12/2026): MỘT bảng Huỷ đơn cho Quản lý đơn hàng đặt trước và Chat tư vấn khách.
   Máy đọc tin khách để chọn sẵn lý do, kể việc máy sẽ làm, soạn sẵn tin báo khách. Sales đọc rồi mới bấm.
   Mở rộng từ sheet hỏi lý do cũ của ddeVe, không phải màn mới. o: {ma, ht (khung chat đang mở), xong (gọi sau khi huỷ)}. */
var hdyN = null;
function ddeHoiHuy() {
  var d = dde, con = vgbManNay();
  return hdyMo({ ma: d.ma, xong: function () {
    if (!con() || dde !== d) return;
    if (d.ov) { d.ov.remove(); d.ov = null; }
    return go(scrSoDonDatTruoc, true);
  } });
}
async function hdyMo(o) {
  var con = vgbManNay(), x;
  busy(true);
  try { x = await api('vagabond.huy_don.xem', { ma: o.ma, ht: o.ht || '' }); }
  catch (e) { busy(false); return toast(errMsg(e), 7000); }
  busy(false);
  if (!con()) return;
  var ld = (x.ly_do_ds || []).filter(function (y) { return y.k === x.ly_do; })[0];
  hdyN = { o: o, x: x, ly_do: ld ? ld.ten : '', k: ld ? ld.k : '', khac: '', gui: x.tin && !x.tin.chan ? 1 : 0, chu: x.tin ? x.tin.chu : '', dang: 0 };
  hdyN.ov = sddSheet('<div data-hdthan></div>');
  hdyN.ov.addEventListener('click', hdyBam);
  hdyVe();
}
/* Giữ chữ đang gõ trước khi vẽ lại. */
function hdyDoc() {
  var n = hdyN; if (!n || !n.ov) return;
  var a = n.ov.querySelector('[data-sddo="ldkhac"]'), b = n.ov.querySelector('[data-sddo="tinhuy"]');
  if (a) n.khac = a.value;
  if (b) n.chu = b.value;
}
function hdyVe() {
  var n = hdyN, x = n.x, tua = '<div style="font-size:18px;font-weight:700;line-height:1.35">Huỷ đơn ' + h(x.ma || n.o.ma) + '</div>' +
    (x.ten ? '<div style="font-size:14px;color:#475467;margin-top:2px">' + h(x.ten) + '</div>' : '');
  function nut(id, chu, st) { return '<button type="button" class="btn' + (st ? '' : ' gh') + '" data-hd="' + id + '" style="margin:10px 0 0;width:100%;min-height:48px' + (st || '') + '">' + chu + '</button>'; }
  var than = n.ov.querySelector('[data-hdthan]');
  if (x.khoa) {
    than.innerHTML = tua + '<div style="font-size:15px;line-height:1.55;background:#fffaeb;color:#93370d;border-radius:12px;padding:12px 14px;margin-top:12px">' + h(x.khoa) + '</div>' + nut('dong', 'Đóng');
    return;
  }
  var tick = '<svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="#067647" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round" style="flex:none;margin-top:2px"><path d="M5 12l5 5L20 7"/></svg>';
  than.innerHTML = tua +
    (x.trung.length ? '<div style="font-size:14px;line-height:1.5;background:#fffaeb;color:#93370d;border-radius:12px;padding:10px 13px;margin-top:10px">Cùng số điện thoại, cùng ngày nhận còn đơn ' + h(x.trung.join(', ')) + '. Kiểm đúng đơn cần huỷ.</div>' : '') +
    (x.tong_tra > 0 ? '<div style="font-size:14px;line-height:1.5;background:#fef3f2;color:#b42318;border-radius:12px;padding:10px 13px;margin-top:10px"><b>Khách đã trả ' + money(x.tong_tra) + ' đ.</b> ' +
      (x.da_nhan > 0 ? 'Huỷ xong máy mở hồ sơ hoàn tiền đã điền sẵn.' : 'Trả bằng ' + h(x.khac) + ', Kế toán hoàn theo đúng cách đó.') + '</div>'
      : '<div style="font-size:14px;color:#475467;margin-top:10px">Khách chưa trả tiền, không phải hoàn.</div>') +
    '<div style="font-size:14px;font-weight:700;margin:16px 0 8px">Lý do huỷ</div>' +
    (x.can_cu ? '<div style="font-size:13px;color:#475467;line-height:1.5;margin:-2px 0 8px">Máy chọn theo tin khách: "' + h(x.can_cu) + '"</div>' : '') +
    '<div style="display:flex;flex-direction:row;flex-wrap:wrap;gap:8px">' + x.ly_do_ds.map(function (y) { return sddChipChon('data-hdld', y.k, h(y.ten), n.k === y.k); }).join('') + '</div>' +
    (n.k === 'Khac' ? sddONhap('ldkhac', 'Ghi rõ lý do', n.khac) : '') +
    (x.viec.length ? '<div style="font-size:14px;font-weight:700;margin:16px 0 4px">Máy tự làm khi bấm Huỷ đơn</div>' + x.viec.map(function (v) {
      return '<div style="display:flex;gap:9px;font-size:14px;line-height:1.5;color:#344054;padding:4px 0">' + tick + '<span style="flex:1;min-width:0">' + h(v) + '</span></div>'; }).join('') : '') +
    (x.tin ? '<div style="font-size:14px;font-weight:700;margin:16px 0 8px">Báo khách</div>' + (x.tin.chan ? '<div style="font-size:14px;line-height:1.5;color:#93370d;background:#fffaeb;border-radius:12px;padding:10px 13px">' + h(x.tin.chan) + '</div>'
      : '<div style="display:flex;flex-direction:row;gap:8px">' + sddChipChon('data-hdgui', '1', 'Nhắn khách luôn', n.gui === 1) + sddChipChon('data-hdgui', '0', 'Không nhắn', n.gui === 0) + '</div>' +
        (n.gui ? sddONhap('tinhuy', 'Khách sẽ nhận tin này, sửa được', n.chu, 1).replace('rows="2"', 'rows="7"') : '')) : '') +
    '<div style="font-size:13px;color:#667085;margin-top:14px">Đơn huỷ rồi không mở lại được.</div>' +
    nut('ok', n.gui ? 'Huỷ đơn và nhắn khách' : 'Huỷ đơn', ';margin-top:8px;background:#b42318') + nut('dong', 'Giữ đơn');
}
async function hdyBam(e) {
  var n = hdyN, b = e.target.closest('button');
  if (!n || !b || n.dang) return;
  hdyDoc();
  var ld = b.getAttribute('data-hdld'), gui = b.getAttribute('data-hdgui'), v = b.getAttribute('data-hd');
  if (ld) { n.k = ld; n.ly_do = (n.x.ly_do_ds.filter(function (y) { return y.k === ld; })[0] || {}).ten || ''; return hdyVe(); }
  if (gui !== null) { n.gui = +gui; return hdyVe(); }
  if (v === 'dong') return n.ov.remove();
  if (v !== 'ok') return;
  if (!n.k) return toast('Chọn lý do huỷ.');
  var lyDo = n.k === 'Khac' ? n.khac.trim() : n.ly_do;
  if (lyDo.length < 5) return toast('Ghi rõ lý do huỷ, ít nhất 5 ký tự.');
  n.dang = 1; busy(true);
  var r;
  try {
    /* Tin không sửa thì để máy chủ soạn lại theo số tiền lúc bấm. */
    r = await api('vagabond.huy_don.huy', { ma: n.x.ma, ly_do: lyDo, gui_tin: n.gui, chu: n.chu.trim() === String(n.x.tin ? n.x.tin.chu : '').trim() ? '' : n.chu, ht: n.o.ht || '' });
  } catch (er) { busy(false); n.dang = 0; return toast(errMsg(er), 8000); }
  busy(false);
  n.ov.remove();
  toast(r.tin && !r.tin.ok ? r.loi_nhan + ' Tin chưa tới khách: ' + r.tin.loi : r.loi_nhan + (r.tin ? ' Đã nhắn khách.' : ''), r.tin && !r.tin.ok ? 9000 : 5000);
  if (n.o.xong) await n.o.xong(r);
  if (r.hoan) return dhMo(r.ma, n.o.xong || function () { });
}
function ddeGhiTra() {
  var don = dde.don, cach = don.cho_soat ? 'chuyen_khoan' : 'tien_mat', chi = dde.ghi ? don.tra : don.tra.filter(function (x) { return x.k === 'chuyen_khoan'; });
  function so(k) { return Number((don.tra.filter(function (x) { return x.k === k; })[0] || {}).so) || 0; }
  /* Hết số còn thu thì mở ra để sửa số đã ghi: vào thẳng cách đang có tiền. */
  if (!(don.tien.con > 0)) don.tra.some(function (x) { if (so(x.k)) cach = x.k; return so(x.k); });
  function ve() {
    var nh = cach === 'chuyen_khoan' ? Number(don.tu_ngan_hang) || 0 : 0;
    return sddHangChip(chi.map(function (x) { return sddChipChon('data-ddecach', x.k, h(x.ten), x.k === cach); }).join('')) + ddeOSo('so', 'Tổng khách đã trả bằng cách này', so(cach) || don.tien.con) +
      (nh ? '<div style="font-size:13px;color:#93370d;margin-top:6px">Sao kê đã báo về ' + money(nh) + ' đ, đã tính trong số trên. ' + (don.cho_soat ? 'Khách trả thêm ngoài tiền cọc thì nhập tổng cả hai khoản. Vẫn là tiền cọc thì giữ nguyên số rồi bấm Ghi đã trả.' : 'Chỉ ghi thêm khi khách chuyển mà không ghi mã đơn.') + '</div>' : '') +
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
/* ma: mã đơn. Dùng chung cho bảng xem đơn và thẻ Tạo đơn mở ngoài chat (không có hội thoại để gửi QR vào). */
async function ddeMoQr(ma) {
  var con = vgbManNay(), x;
  busy(true);
  try { x = await api('vagabond.don_erp.lay_qr', { ma: ma }); } catch (e) { busy(false); return toast(errMsg(e), 7000); }
  busy(false);
  if (!con()) return;
  /* Trên link khách tự chọn chuyển khoản hay thẻ. x.the: chưa lập được mã QR, link chỉ còn trả thẻ. */
  var ov = sddSheet('<div style="text-align:center"><div style="font-size:17px;font-weight:800">' + (x.the ? 'Link trả thẻ đơn ' : 'Mã QR đơn ') + h(ma) + '</div>' + (x.the ? '' : '<img alt="Mã QR chuyển khoản" src="' + h(x.anh) + '" style="width:230px;height:230px;margin:10px auto;display:block">') + '<div style="font-size:20px;font-weight:800">' + money(x.so_tien) +
    ' đ</div><div style="font-size:14px;color:#475467;margin-top:4px">' + (x.the ? 'Khách mở link, bấm Thanh toán bằng thẻ. Trả xong đơn tự ghi đã trả.' : 'Nội dung: <b>' + h(x.noi_dung) + '</b>' + (x.co_the ? '<br>Mở link, khách trả được cả bằng thẻ.' : '')) + '</div></div><button class="btn" id="ddeCp" style="margin:14px 0 0;width:100%;min-height:48px">Chép link gửi khách</button>' + (x.the ? '' : '<button class="btn gh" id="ddeZl" style="margin:10px 0 0;width:100%;min-height:48px">Gửi khách qua Zalo</button>'));
  ov.querySelector('#ddeCp').onclick = async function () { try { await navigator.clipboard.writeText(x.link); toast('Đã chép link, dán vào chat với khách.'); } catch (e) { toast(x.link, 12000); } };
  if (!x.the) ov.querySelector('#ddeZl').onclick = async function () {
    var b = this; b.disabled = true;
    try { var k = await api('vagabond.don_erp.lay_qr', { ma: ma, gui_zalo: 1 }); toast(k.da_gui ? 'Đã gửi mã QR qua Zalo cho khách.' : 'Chưa gửi được: ' + k.loi_gui + ' Chép link gửi khách thay.', 7000); if (k.da_gui) ov.remove(); }
    catch (e) { toast(errMsg(e), 7000); } finally { b.disabled = false; }
  };
}

/* ---------- In cờ bánh (v1198, anh Việt 29/12/2026) ----------
   Sales không vẽ cờ trên Figma nữa: máy đọc lời chúc của các đơn đang xem, chọn màu theo loại bánh
   (vagabond/co_banh.py), vẽ dải ruy băng và xếp kín trang A4 để cắt. Sửa chữ ở đây không ghi vào đơn. */
var CO_PHONG = '"VGB Co","Apple Color Emoji","Segoe UI Emoji","Noto Color Emoji",sans-serif', CO_TEP = '/assets/vagabond/mau_in/VagabondSans-Regular.otf';
/* Bề ngang lá cờ (mm) chọn được trên màn, trùng CO_CO trong vagabond/co_banh_thuan.py. Giữ tối đa 8 cỡ để bày nút bấm một chạm, quá 8 phải mở sheet có ô tìm (2b.2). */
var CO_CO = [100, 120, 150, 160, 180, 190, 200, 220];
var CO_LOI = ['happy birthday', 'happy anniversary', 'happy wedding', 'happy new year', 'happy mother\'s day', 'merry christmas', 'chúc mừng sinh nhật', 'mừng sinh nhật', 'chúc mừng năm mới', 'chúc mừng', 'happy', 'to'];
var CO_GHEP = ['sinh nhật', 'bố mẹ', 'ba mẹ', 'ông bà', 'gia đình', 'cả nhà', 'kỷ niệm', 'ngày cưới', 'năm mới', 'hạnh phúc', 'vui vẻ', 'sức khoẻ', 'sức khỏe', 'giáng sinh', 'an lành', 'tình yêu', 'thành công', 'may mắn', 'xinh đẹp', 'chúc mừng', 'merry christmas', 'happy birthday'];
var CO_NET = 0.02;  /* nét chữ dày thêm so với phông gốc, tính theo cỡ chữ (anh Việt 30/12/2026: phông hơi mảnh) */
var CO_MOI_LAN = 60, CO_DANG = ';background:#0b2a33;color:#fff;border-color:#0b2a33', cob = null, coBang = [];
/* THUẦN: cỡ cờ theo cỡ bánh (anh Việt 30/12/2026): bánh 16, 18, 20 cm cờ 19 cm, bánh 12 cm cờ 12 cm. Bánh chưa rõ cỡ thì 19 cm. */
function coTheoBanh(co) { var n = parseFloat(co); return n && n < 15 ? 120 : 190; }

/* THUẦN: số đo một lá cờ bề ngang w (mm), đo từ mẫu anh Việt gửi 30/12/2026: một dải cong liền, mép dưới là mép trên dời thẳng xuống b,
   hai đầu khoét đuôi én sâu m. ro: bán kính cung, tâm cung mép trên ở (0,0); nhip: hai lá cùng cỡ lồng dọc vào nhau, chừa chỗ cho chữ nhỏ dưới cờ. */
function coKhuon(w) {
  var ro = 0.963 * w, b = 0.133 * w;
  return { w: w, ro: ro, b: b, m: 0.1 * w, cao: ro - Math.sqrt(ro * ro - w * w / 4) + b, nhip: b + 4.5 };
}
/* THUẦN: chữ sẽ in: tim màu đổi thành tim cùng màu chữ, viết hoa hết khi chọn. */
function coChu(c, chuDen) {
  var s = String(c.chu || '').replace(/[\u2764\u2665\u2661\u{1F493}-\u{1F49F}\u{1F9E1}\u{1F90D}\u{1F5A4}]\uFE0F?/gu, chuDen ? '\u{1F5A4}' : '\u{1F90D}');
  return (c.thuong ? s : s.toLocaleUpperCase('vi')).split('\n').map(function (d) { return d.trim().replace(/\s+/g, ' '); }).filter(Boolean);
}
/* THUẦN: chia một câu thành k dòng sao cho dòng dài nhất ngắn nhất. Không bẻ đôi câu chúc quen (Happy | Birthday), thích xuống dòng ngay sau nó. */
function coChia(cau, k, doRong) {
  var tu = cau.split(' '), n = tu.length, rong = tu.map(doRong), cach = doRong('a a') - doRong('aa'), thuong = ' ' + cau.toLowerCase() + ' ', het = 0;
  if (k > n) return null;
  CO_LOI.some(function (x) { if (thuong.indexOf(' ' + x + ' ') !== 0) return false; het = x.split(' ').length; return true; });
  var dai = function (i, j) { var t = cach * (j - i - 1); for (var m = i; m < j; m++) t += rong[m]; return t; };
  /* Giá của việc xuống dòng trước từ thứ j. */
  var phat = function (j) {
    if (!j || j >= n) return 1;
    if (CO_GHEP.indexOf((tu[j - 1] + ' ' + tu[j]).toLowerCase().replace(/[^\p{L} ]/gu, '')) >= 0) return 1.5;  /* không cắt đôi từ ghép */
    if (/[,.!;:-]$/.test(tu[j - 1])) return 0.85;
    return !het ? 1 : j < het ? 1.35 : j === het ? 1 : 1.3;
  };
  var bo = {}, tim = function (i, con) {
    var kh = i + '_' + con; if (bo[kh]) return bo[kh];
    if (con === 1) return (bo[kh] = { g: dai(i, n), d: [[i, n]] });
    var tot = null;
    for (var j = i + 1; j <= n - con + 1; j++) { var sau = tim(j, con - 1), g = Math.max(dai(i, j), sau.g) * phat(j); if (!tot || g < tot.g) tot = { g: g, d: [[i, j]].concat(sau.d) }; }
    return (bo[kh] = tot);
  };
  return tim(0, k).d.map(function (x) { return tu.slice(x[0], x[1]).join(' '); });
}
/* THUẦN: các dòng và cỡ chữ (mm) lớn nhất vừa thân cờ. doRong(chữ) là bề ngang khi cỡ chữ bằng 1. */
function coVua(dong, kh, doRong) {
  var gop = dong.length > 1 ? [dong] : [1, 2, 3, 4, 5].map(function (k) { return dong.length ? coChia(dong[0], k, doRong) : null; }).filter(Boolean), tot = null;
  gop.forEach(function (ds) {
    var n = ds.length, c = Math.min(kh.b * 0.66, kh.b * 0.84 / (n * 0.95));
    /* Chữ chỉ nằm trong khoảng giữa lá cờ, hai đầu chừa giấy để cắt rồi bẻ. */
    ds.forEach(function (d) { c = Math.min(c, 0.58 * kh.w / (doRong(d) || 0.01)); });
    if (!tot || c > tot.c) tot = { c: c, ds: ds };
  });
  return tot || { c: 0, ds: [] };
}
var coCanh = null;
function coDoRong(chu) {
  try {
    if (!coCanh) coCanh = document.createElement('canvas').getContext('2d');
    coCanh.font = '100px ' + CO_PHONG;
    return coCanh.measureText(chu).width / 100;
  } catch (e) { return String(chu).length * 0.36; }
}
/* Một lá cờ (thẻ g, đơn vị mm, tâm cung mép trên ở gốc): một đường viền liền, một màu, không bóng, không dấu gấp. Cắt theo viền rồi bẻ tay
   (anh Việt 30/12/2026). Hình xem trên màn và tờ in là một. ma: khoá riêng cho đường chữ. phu: chữ nhỏ ngoài lá cờ để biết của đơn nào. */
function coVe(c, w, mau, ma, phu) {
  var k = coKhuon(w), f = function (n) { return Math.round(n * 100) / 100; };
  /* Điểm ở bề ngang x, thấp hơn mép trên y; cung chạy ngang tới x ở độ sâu đó. */
  var P = function (x, y) { return f(x) + ' ' + f(y - Math.sqrt(k.ro * k.ro - x * x)); };
  var cung = function (x, y, xuoi) { return 'A' + f(k.ro) + ' ' + f(k.ro) + ' 0 0 ' + xuoi + ' ' + P(x, y); };
  var duong = function (id, y) { return '<path id="' + id + '" fill="none" d="M' + P(-0.38 * w, y) + cung(0.38 * w, y, 1) + '"/>'; };
  var v = coVua(coChu(c, mau.chu !== '#ffffff'), k, coDoRong), n = v.ds.length, d = w / 2, m = d - k.m;
  var chu = v.ds.map(function (dg, i) {
    var id = 'co' + ma + '_' + i;
    return duong(id, k.b / 2 - ((n - 1) / 2 - i) * 0.95 * v.c + 0.33 * v.c) + '<text font-size="' + f(v.c) + '" fill="' + mau.chu + '" stroke="' + mau.chu + '" stroke-width="' + f(v.c * CO_NET) + '" stroke-linejoin="round" text-anchor="middle"><textPath href="#' + id + '" startOffset="50%">' + h(dg) + '</textPath></text>';
  }).join('');
  var chan = phu ? duong('co' + ma + '_p', k.b + 3) + '<text style="font-family:Barlow,sans-serif" font-size="2.5" fill="#555" text-anchor="middle"><textPath href="#co' + ma + '_p" startOffset="50%">' + h(phu) + '</textPath></text>' : '';
  return { g: '<path data-cola="1" fill="' + mau.nen + '" d="M' + P(-d, 0) + cung(d, 0, 1) + 'L' + P(m, k.b / 2) + 'L' + P(d, k.b) + cung(-d, k.b, 0) + 'L' + P(-m, k.b / 2) + 'Z"/>' + chu + chan, k: k, c: v.c };
}
/* THUẦN: xếp các lá cờ (rs: bề ngang từng lá, mm) lên A4 đứng hoặc nằm, hướng nào ít trang hơn thì lấy. Lá to xếp trước;
   hai hàng cùng một cỡ lồng sát vào nhau, khác cỡ thì chừa đủ chiều cao. Trả { xoay, R, C, trang: [[{ i, x, y }]] }. */
function coXep(rs) {
  var LE = 6, KHE = 3, ds = rs.map(function (r, i) { return { i: i, r: r, d: r }; }).sort(function (a, b) { return b.r - a.r || a.i - b.i; });
  var thu = function (R, C) {
    if (ds.length && ds[0].d > R - 2 * LE) return null;
    var hang = [], cur = null;
    ds.forEach(function (o) {
      if (!cur || cur.dai + KHE + o.d > R - 2 * LE) hang.push(cur = { la: [], dai: -KHE });
      cur.la.push(o); cur.dai += KHE + o.d;
    });
    var trang = [], y = 0, tr = null;
    hang.forEach(function (g) {
      var k = coKhuon(g.la[0].r), deu = g.la[0].r === g.la[g.la.length - 1].r;
      if (tr) y += tr.deu && deu && tr.r === g.la[0].r ? k.nhip : coKhuon(tr.r).cao + 2.5;
      if (!tr || y + k.cao > C - LE) { trang.push([]); y = LE; }
      var x = (R - g.dai) / 2;
      /* Hàng thiếu lá vẫn thẳng cột với hàng trên cùng cỡ. */
      if (deu) x = (R - (Math.floor((R - 2 * LE + KHE) / (g.la[0].d + KHE)) * (g.la[0].d + KHE) - KHE)) / 2;
      g.la.forEach(function (o) { trang[trang.length - 1].push({ i: o.i, x: x + o.d / 2, y: y + coKhuon(o.r).ro }); x += o.d + KHE; });
      tr = { r: g.la[0].r, deu: deu };
    });
    return { R: R, C: C, trang: trang };
  };
  var dung = thu(210, 297), nam = thu(297, 210), x = !dung || nam.trang.length < dung.trang.length ? nam : dung;
  x.xoay = x === nam;
  return x;
}
/* Bề ngang của một lá cờ khi chưa chọn cỡ riêng: cỡ chung của lượt in này, không thì theo cỡ bánh. Cỡ chung không nhớ sang lượt sau. */
function coRChung(c) { return (cob || {}).r || coTheoBanh(c.co); }
function coR(c) { return +c.r || coRChung(c); }
function coCm(r) { return Math.round(r / 10) + ' cm'; }
/* THUẦN: các lá cờ sẽ in, mỗi lá một phần tử, theo thứ tự đơn. */
function coLa() {
  var ra = [];
  ((cob || {}).don || []).forEach(function (d) {
    d.co.forEach(function (c) { if (String(c.chu || '').trim()) for (var i = 0; i < c.so; i++) ra.push({ c: c, d: d }); });
  });
  return ra;
}
function coMau(k) { return coBang.filter(function (x) { return x.k === k; })[0] || coBang[0]; }
function coTrang(la) {
  var x = coXep(la.map(function (o) { return coR(o.c); }));
  return x.trang.map(function (tr) {
    return '<svg class="t" viewBox="0 0 210 297">' + (x.xoay ? '<g transform="translate(210 0) rotate(90)">' : '<g>') + tr.map(function (p) {
      var o = la[p.i];
      return '<g transform="translate(' + p.x.toFixed(2) + ' ' + p.y.toFixed(2) + ')">' + coVe(o.c, coR(o.c), coMau(o.c.mau), p.i, [o.d.nhanh ? '' : o.d.ma, o.d.gio, [o.c.ten, o.c.co].filter(Boolean).join(' ')].filter(Boolean).join(' · ')).g + '</g>';
    }).join('') + '</g></svg>';
  }).join('');
}
function coIn() {
  var la = coLa();
  if (!la.length) return toast('Chưa có lá cờ nào để in. Gõ chữ cho bánh cần cắm cờ trước.');
  var g = location.origin + '/assets/vagabond/mau_in/';
  var doc = '<!DOCTYPE html><html lang="vi"><head><meta charset="UTF-8"><title>Cờ bánh - The Vagabond Pâtisserie</title><style>' +
    '@font-face{font-family:"VGB Co";src:url(' + location.origin + CO_TEP + ')}@font-face{font-family:Barlow;src:url(' + g + 'Barlow-Medium.ttf)}' +
    '@page{size:A4 portrait;margin:0}*{-webkit-print-color-adjust:exact;print-color-adjust:exact}html,body{margin:0;padding:0;background:#fff}' +
    'svg.t{display:block;width:210mm;height:296.8mm;break-after:page;page-break-after:always;overflow:hidden;font-family:' + CO_PHONG.replace(/"/g, '\'') + '}svg.t:last-of-type{break-after:auto;page-break-after:auto}' +
    '</style></head><body>' + coTrang(la) +
    '<script>(function(){var x=0,i=function(){if(x)return;x=1;window.print();};window.onload=function(){setTimeout(i,4000);try{Promise.all([document.fonts.load(\'10px "VGB Co"\',"Aế"),document.fonts.load("10px Barlow","Aế")]).then(function(){setTimeout(i,300);},i);}catch(e){setTimeout(i,600);}};})();<\/script></body></html>';
  var w = window.open('', '_blank');
  if (!w) { baoTin('Trình duyệt chặn cửa sổ in. Cho phép mở cửa sổ mới rồi bấm In lại.'); return; }
  w.document.open(); w.document.write(doc); w.document.close();
  return coGhiDaIn(la);
}
/* Mở trang in là ghi các đơn vừa in, để mọi người thấy đơn nào còn thiếu cờ. Cờ tạo nhanh không thuộc đơn nào. */
async function coGhiDaIn(la) {
  var co = {}, don = [], thieu = 0;
  la.forEach(function (x) { x.c.daIn = (x.c.daIn || 0) + 1; });
  la.forEach(function (x) {
    if (!x.d.vd || co[x.d.vd]) return;
    co[x.d.vd] = 1;
    /* Còn lá chưa in thì đơn vẫn là chưa in; cộng cả các lần in trước trên màn này. Đơn đã in đủ từ trước, in lại một lá hỏng thì thôi. */
    if (x.d.co.every(function (c) { return (c.daIn || 0) >= (c.can || 0); })) return don.push({ vd: x.d.vd, dau: x.d.dau || '' });
    if ((cob.dong.filter(function (r) { return r.vdo.name === x.d.vd; })[0] || {}).co_in !== 'roi') thieu++;
  });
  var bao = thieu ? thieu + ' đơn chưa in đủ cờ nên vẫn để Chưa in cờ.' : '';
  if (!don.length) { if (bao) toast(bao + ' Không cần lá còn lại thì mở đơn, bấm Đánh dấu đã có cờ.', 7000); return; }
  try { await api('vagabond.co_banh.da_in', { don: JSON.stringify(don) }); } catch (e) { return toast('Trang in đã mở nhưng chưa ghi được là đã in cờ: ' + errMsg(e), 8000); }
  toast('Đã ghi ' + don.length + ' đơn đã in cờ. ' + (bao || 'In hỏng thì bấm in lại.'), 6000);
}
async function coNapPhong() {
  if (!window.FontFace || !document.fonts || document.fonts._vgbCo) return;
  try { var f = await new FontFace('VGB Co', 'url(' + CO_TEP + ')').load(); document.fonts.add(f); document.fonts._vgbCo = 1; } catch (e) { }
}
/* THUẦN: đơn còn phải làm có ghi lời chúc. Đơn chưa vào danh sách giao hàng thì máy chủ chưa có chữ để lấy, báo riêng. */
function sddCoDs(rows) { return sddConLam(rows).filter(function (r) { return (r.loi_chuc || r.co_in) && !sddChipNguon(r) && !SDD_MAN_RIENG[r.nguon]; }); }
/* THUẦN: đơn nào vào nút In cờ. Còn đơn chưa in thì chỉ in phần đó, kèm đơn máy không thấy lời chúc để người in nhìn lại; in hết rồi thì là In lại. */
function sddCoChon(rows) {
  var ds = sddCoDs(rows), chua = ds.filter(function (r) { return sddCoKhoa(r) === 'chua'; }), roi = ds.filter(function (r) { return r.co_in === 'roi'; });
  if (chua.length) return { ds: ds.filter(function (r) { return r.co_in !== 'roi'; }), n: chua.length };
  return roi.length ? { ds: roi, n: roi.length, lai: 1 } : { ds: ds, n: ds.length };
}
function sddInCo(rows) {
  /* "9h" phải đứng trước "15h": so bằng số, đơn không ghi giờ xuống cuối ngày. */
  var gio = function (r) { var m = /(\d{1,2})\s*[h:g]\s*(\d{2})?/i.exec(r.gio || ''); return m ? m[1] * 60 + (+m[2] || 0) : 1440; };
  var ds = rows.slice().sort(function (a, b) { return a.ngay === b.ngay ? gio(a) - gio(b) : (a.ngay < b.ngay ? -1 : 1); });
  var co = ds.filter(function (r) { return r.vdo && r.vdo.name; }), thieu = ds.filter(function (r) { return !(r.vdo && r.vdo.name); });
  if (!co.length) return toast('Các đơn này chưa vào danh sách giao hàng. Bấm Giao nhiều đơn, chọn Cập nhật đơn trước.', 6000);
  cob = { ten: co.map(function (r) { return r.vdo.name; }), dong: co, thieu: thieu.map(function (r) { return r.ma; }), don: null };
  go(scrInCo);
}
function coNut(attr, chu, them) { return '<button type="button" ' + attr + ' style="margin:0;min-height:44px;min-width:44px;padding:0 12px;border-radius:12px;border:1.5px solid #cfd6de;background:#fff;color:#0b2a33;font:inherit;font-size:14.5px;font-weight:700;cursor:pointer' + (them || '') + '">' + chu + '</button>'; }
function coHinh(c, ma) {
  var o = coVe(c, 130, coMau(c.mau), 'x' + ma), k = o.k;
  return { nho: o.c * coR(c) / 130 < 3.6, html: '<svg viewBox="' + [-66, -k.ro - 1, 132, k.cao + 2].map(function (x) { return x.toFixed(1); }).join(' ') + '" role="img" data-hinh-in data-giu-emoji aria-label="Hình lá cờ" style="display:block;width:' + Math.round(60 + 40 * (coR(c) - 100) / 120) + '%;max-width:' + Math.round(1.7 * coR(c)) + 'px;margin:4px auto 0;font-family:' + h(CO_PHONG) + ';opacity:' + (c.so ? 1 : 0.35) + '">' + o.g + '</svg>' };
}
function coHinhKem(c, ma) {
  if (!String(c.chu || '').trim()) return '<div style="font-size:14px;color:#475467;padding:8px 0">Chưa có lời chúc cho bánh này.</div>';
  var x = coHinh(c, ma);
  return x.html + (x.nho ? '<div style="font-size:13.5px;color:#b45309;margin-top:4px">Chữ dài, in ra sẽ nhỏ. Rút gọn hoặc chọn cờ to hơn.</div>' : '');
}
/* Hàng chấm màu và hàng kiểu chữ: màn In cờ và hộp Tạo cờ nhanh cùng dùng. */
function coHangMau(attr, dang) {
  return '<div style="display:grid;grid-template-columns:repeat(7,1fr);max-width:360px">' + coBang.map(function (x) {
    var on = x.k === dang;
    return '<button type="button" ' + attr + ' data-k="' + x.k + '" aria-label="' + h(x.ten) + '" aria-pressed="' + on + '" style="margin:0;padding:0;height:44px;min-width:0;border:0;background:none;cursor:pointer;display:flex;align-items:center;justify-content:center">' +
      '<span style="width:32px;height:32px;border-radius:50%;background:' + x.nen + ';color:' + x.chu + ';font-size:16px;font-weight:800;line-height:32px;text-align:center;box-shadow:0 0 0 2px #fff,0 0 0 ' + (on ? '4px #0b2a33' : '3px #e4e7ec') + '">' + (on ? '✓' : '') + '</span></button>';
  }).join('') + '</div>';
}
function coHangCo(attr, r) {
  return '<div data-cohangco style="display:grid;grid-template-columns:repeat(4,1fr);gap:6px">' + CO_CO.map(function (x) { var on = x === r; return coNut(attr + ' data-k="' + x + '" aria-pressed="' + on + '"', coCm(x), ';padding:0 2px;font-size:14px' + (on ? CO_DANG : '')); }).join('') + '</div>';
}
/* Chọn trùng cỡ chung, hay cỡ theo bánh, thì lá cờ lại đi theo cỡ đó. */
function coDatCo(c, k) { c.r = +k === coRChung(c) ? 0 : +k; }
/* Cỡ chung ở đầu màn In cờ: để máy chọn theo cỡ bánh, hoặc mở ra chọn một cỡ cho cả lượt in. */
function coCoChung() {
  var r = cob.r || 0, mo = cob.moCo || r;
  return '<div style="font-size:14px;color:#344054;margin-bottom:8px">Bề ngang lá cờ: bánh 16, 18, 20 cm cờ 19 cm, bánh 12 cm cờ 12 cm</div>' +
    '<div style="display:flex;flex-direction:row;gap:8px">' + coNut('data-coco="0" aria-pressed="' + !r + '"', 'Theo cỡ bánh', ';flex:1' + (r ? '' : CO_DANG)) +
    coNut('data-comoco="1" aria-expanded="' + !!mo + '"', 'Chọn cỡ khác', ';flex:1') + '</div>' + (mo ? '<div style="margin-top:8px">' + coHangCo('data-coco="1"', r) + '</div>' : '');
}
function coHangHoa(attr, thuong) {
  return '<div style="display:flex;flex-direction:row;gap:8px;margin-top:8px">' + [0, 1].map(function (x) { return coNut(attr + ' data-k="' + x + '" aria-pressed="' + (!!thuong === !!x) + '"', x ? 'Giữ nguyên chữ' : 'VIẾT HOA HẾT', ';flex:1' + (!!thuong === !!x ? CO_DANG : '')); }).join('') + '</div>';
}
var CO_TU = { khach: 'khách xin màu này', banh: 'theo màu bánh khách chọn', nho: 'màu đã nhớ cho bánh này', quy_luat: 'theo loại bánh', chua: 'bánh chưa có màu riêng' };
function coThe(c, i, j) {
  var ma = i + '_' + j, co = !!String(c.chu || '').trim(), m = coMau(c.mau);
  var so = co ? '<div style="flex:none;display:flex;flex-direction:row;align-items:center;gap:4px">' + coNut('data-cobot="' + ma + '" aria-label="Bớt một cờ"', '−', ';padding:0;font-size:20px') +
    '<b data-coso="' + ma + '" style="min-width:26px;text-align:center;font-size:16px">' + c.so + '</b>' + coNut('data-cothem="' + ma + '" aria-label="Thêm một cờ"', '+', ';padding:0;font-size:20px') + '</div>' : '';
  var sua = !c.mo ? '' : '<div style="font-size:13px;color:#475467;margin:10px 0 4px">Chữ trên cờ, bấm xuống dòng để tách dòng</div>' +
    '<textarea data-cochu="' + ma + '" id="coChu' + ma + '" rows="2" maxlength="300" style="width:100%;box-sizing:border-box;min-height:64px;padding:10px 12px;border:1.5px solid #cfd6de;border-radius:12px;font:inherit;font-size:16px;resize:vertical">' + h(c.chu) + '</textarea>' +
    '<div style="font-size:13px;color:#475467;margin:10px 0 2px">Màu cờ: <b style="color:#1d2939">' + h(m.ten) + '</b>, ' + (c.doi ? 'vừa chọn' : CO_TU[c.tu]) + '</div>' +
    coHangMau('data-comau="' + ma + '"', c.mau) +
    (c.doi && c.khoa && c.khoa !== 'banh' ? coNut('data-conho="' + ma + '"', 'Từ nay bánh ' + h(c.ten) + ' luôn dùng cờ ' + h(m.ten.toLowerCase()), ';width:100%;margin-top:8px;min-height:48px;padding:6px 12px') : '') +
    '<div style="font-size:13px;color:#475467;margin:10px 0 6px">Bề ngang lá cờ này</div>' + coHangCo('data-cocola="' + ma + '"', coR(c)) +
    coHangHoa('data-cohoa="' + ma + '"', c.thuong) +
    coNut('data-como="' + ma + '"', 'Xong', ';width:100%;margin-top:8px');
  return '<div data-cothe="' + ma + '" style="border-top:1px solid #eaecf0;padding:10px 0"><div style="display:flex;flex-direction:row;align-items:center;gap:10px">' + anhMon(c.anh) +
    '<div style="flex:1;min-width:0;font-size:14.5px;font-weight:700;overflow-wrap:anywhere">' + h([c.ten, c.co].filter(Boolean).join(' ') || 'Cờ gõ tay') + (!co ? '' : c.so ? '<div data-cocm style="font-size:13px;font-weight:400;color:#475467">Cờ ' + coCm(coR(c)) + (c.r ? ', cỡ riêng' : '') + '</div>' : '<div style="font-size:13px;font-weight:400;color:#b45309">Không in</div>') + '</div>' + so + '</div>' +
    '<div data-cohinh="' + ma + '">' + coHinhKem(c, ma) + '</div>' + sua +
    (c.mo ? '' : coNut('data-como="' + ma + '"', co ? 'Sửa chữ, màu, cỡ' : '+ Thêm cờ cho bánh này', ';width:100%;margin-top:6px')) + '</div>';
}
function coChan() { var n = coLa().length; return n ? 'In ' + n + ' cờ · ' + coXep(coLa().map(function (o) { return coR(o.c); })).trang.length + ' trang A4' : 'Chưa có cờ để in'; }
function coDauDon(d) {
  if (d.nhanh) return '<div style="font-size:15px;font-weight:700;margin-bottom:8px">Cờ tạo nhanh</div>';
  var r = cob.dong.filter(function (x) { return x.vdo.name === d.vd; })[0] || {};
  /* Dòng web "1. Tên bánh | lời chúc: ..." đã tách thành từng lá cờ ở dưới, chỉ hiện phần còn lại. */
  var ghi = String(d.ghi || '').split('\n').filter(function (x) { return !/^\s*\d+\.\s+[^|]+(\||\d\s*gr\s*$)/.test(x) && !/^(BÁNH TẶNG|MIỄN PHÍ GIAO|Thẻ Pancake)/.test(x); }).join('\n').trim(), dai = ghi.length > 80 || ghi.split('\n').length > 2;
  return (r.co_in === 'roi' || r.co_in === 'doi' ? '<div style="margin-bottom:6px">' + sddChipCo(r) + '</div>' : '') + sddHangMa(d.ma, h([sddNgayThuong(d.ngay, (sdd.kq || {}).hom_nay), d.gio].filter(Boolean).join(' · '))) + '<div style="font-size:15px;font-weight:700;margin-top:4px;overflow-wrap:anywhere">' + h(d.khach) +
    (r.tt === 'cho_tt' ? ' <span style="font-size:13px;color:#92400e;background:#fef3c7;border-radius:999px;padding:2px 9px;white-space:nowrap">Chờ trả tiền</span>' : '') + '</div>' +
    (ghi ? '<div data-giu-emoji data-coghi style="font-size:13.5px;color:#475467;line-height:1.45;margin:4px 0 8px;overflow-wrap:anywhere;white-space:pre-line' + (dai && !d.moGhi ? ';display:-webkit-box;-webkit-box-orient:vertical;-webkit-line-clamp:2;overflow:hidden' : '') + '">Ghi trên đơn: ' + h(ghi) + '</div>' + (dai && !d.moGhi ? coNut('data-comoghi="' + h(d.vd) + '"', 'Xem đủ ghi chú', ';margin-bottom:8px') : '') : '<div style="height:8px"></div>');
}
/* Đơn chưa vào danh sách giao hàng: một dòng đếm số, bấm mới mở mã đơn và cách làm (2b.17). */
function coThieu() {
  var n = cob.thieu.length;
  return '<div data-cothieu style="font-size:14px;color:#93370d;margin-top:8px;line-height:1.5">' + (cob.moThieu ? n + ' đơn chưa lên cờ: ' + h(cob.thieu.join(', ')) + '. Ở màn Đơn hàng Madeleine bấm Giao nhiều đơn, chọn Cập nhật đơn, rồi mở lại.' :
    coNut('data-coxemthieu="1"', n + ' đơn chưa lên cờ, bấm để xem ›', ';width:100%;border-color:#fdba74;background:#fff7ed;color:#93370d')) + '</div>';
}
/* Câu hay dùng, bấm là điền sẵn vào đầu lời chúc. */
var CO_CAU = ['Happy Birthday', 'Chúc mừng sinh nhật', 'Happy Anniversary', 'Merry Christmas', 'Happy New Year', 'Chúc mừng năm mới'];
/* Đưa các lá cờ vừa tạo vào màn In cờ. them: đang ở màn đó thì nối vào các cờ đang xem. */
function coVaoMan(ds, them) {
  if (!them || !cob || !cob.don) cob = { ten: [], dong: [], thieu: [], don: [] };
  cob.don.unshift({ nhanh: 1, vd: '', ma: '', khach: '', ngay: '', gio: '', ghi: '', co: ds });
  go(scrInCo, !!them);
}
/* Màn con của scrSoDonDatTruoc: tạo cờ không cần đơn. Chọn bánh, màu, số cờ bằng nút, thấy lá cờ ngay khi gõ (anh Việt 30/12/2026).
   Mọi thứ vẽ tại máy, không gọi AI. Dán nhiều dòng nằm ở thẻ thứ hai. */
async function coTaoNhanh(them) {
  if (!them) cob = null;  /* lượt in cũ xong rồi, không mang cỡ chung của nó sang */
  var ov = sddSheet('<div style="font-size:17px;font-weight:800">Tạo cờ nhanh</div><div data-cnthan><div style="padding:24px 0;text-align:center;color:#475467">Đang mở bảng màu...</div></div>');
  var than = ov.querySelector('[data-cnthan]'), con = vgbManNay(), kq, xong = [], tab = 'nut', dan = '', c;
  var moi = function (cu) { return { ten: cu ? cu.ten : '', co: '', khoa: cu ? cu.khoa : '', anh: cu ? cu.anh : '', chu: '', so: 1, mau: cu ? cu.mau : 'do', tu: cu ? cu.tu : 'chua', mau_banh: '', xin: '', doi: cu ? cu.doi : 0, thuong: 0 }; };
  var co = function () { return !!String(c.chu || '').trim(); }, q = function (s) { return ov.querySelector(s); };
  c = moi();
  ov._giu = function () { return !!(xong.length || co() || dan.trim()); };
  try { kq = await api('vagabond.co_banh.chon_banh'); } catch (e) {
    than.innerHTML = '<div style="padding:16px 0;font-size:14.5px">' + h(errMsg(e)) + '</div>' + coNut('data-cnlai="1"', 'Thử lại', ';width:100%');
    q('[data-cnlai]').onclick = function () { ov.remove(); coTaoNhanh(them); };
    return;
  }
  if (!con()) return ov.remove();
  coBang = kq.mau;
  var nhan = function (x, phu) { return '<div style="font-size:14px;font-weight:700;margin:14px 0 6px">' + x + (phu ? ' <span style="font-weight:400;color:#475467">' + phu + '</span>' : '') + '</div>'; };
  var o = 'width:100%;box-sizing:border-box;padding:10px 12px;border:1.5px solid #cfd6de;border-radius:12px;font:inherit;font-size:16px';
  /* THUẦN: bánh hiện trên lưới. Chưa tìm thì sáu bánh hay đặt nhất, bánh đang chọn luôn có mặt. */
  var loc = function () {
    var tu = vgbChuan((q('#cnTim') || {}).value || ''), ds = kq.banh.filter(function (b) { return !tu || vgbChuan(b.ten).indexOf(tu) >= 0; }), r = ds.slice(0, tu ? 12 : 6);
    if (!tu && c.khoa && !r.some(function (b) { return b.khoa === c.khoa; })) r = ds.filter(function (b) { return b.khoa === c.khoa; }).concat(r.slice(0, 5));
    return r;
  };
  var luoi = function () {
    var ds = loc();
    return ds.length ? ds.map(function (b) {
      var on = b.khoa === c.khoa, m = coMau(b.mau);
      return '<button type="button" data-cnbanh="' + h(b.khoa) + '" aria-pressed="' + on + '" style="margin:0;min-width:0;min-height:56px;padding:6px 8px;border-radius:12px;border:1.5px solid ' + (on ? '#0b2a33' : '#cfd6de') + ';background:' + (on ? '#e6f7fb' : '#fff') + ';color:#0b2a33;font:inherit;font-size:13.5px;font-weight:700;line-height:1.25;text-align:left;cursor:pointer;display:flex;flex-direction:row;align-items:center;gap:8px">' +
        (b.anh ? anhNhoThe(b.anh) : anhMon('')) + '<span style="flex:1;min-width:0;overflow-wrap:anywhere">' + h(b.ten) + '</span><span aria-hidden="true" style="flex:none;width:14px;height:14px;border-radius:50%;background:' + m.nen + '"></span></button>';
    }).join('') : '<div style="grid-column:1/-1;font-size:14px;color:#475467;padding:6px 0">Không có bánh nào tên như vậy.</div>';
  };
  var hinh = function () { return co() ? coHinhKem(c, 'cn') : coHinh(Object.assign({}, c, { chu: 'Lời chúc của khách', so: 0 }), 'cn').html; };
  var cuoi = function () {
    var n = xong.reduce(function (t, x) { return t + x.so; }, 0) + (co() ? c.so : 0);
    return coNut('data-cnthem="1"' + (co() ? '' : ' disabled'), '+ Thêm cờ khác', ';flex:1;min-height:48px;padding:0 6px' + (co() ? '' : ';opacity:.45')) +
      '<button type="button" class="btn" data-cnxong="1"' + (n ? '' : ' disabled') + ' style="flex:1.3;margin:0;min-height:48px">' + (n ? 'Xem và in ' + n + ' cờ' : 'Xem và in') + '</button>';
  };
  var daCo = function () {
    return xong.map(function (x, i) {
      return '<div style="display:flex;flex-direction:row;align-items:center;gap:8px;font-size:14px;border-bottom:1px solid #eaecf0"><span style="flex:none;width:14px;height:14px;border-radius:50%;background:' + coMau(x.mau).nen + '"></span>' +
        '<span data-giu-emoji style="flex:1;min-width:0;overflow-wrap:anywhere">' + h(x.chu) + (x.so > 1 ? ' <b>x' + x.so + '</b>' : '') + '</span>' + coNut('data-cnbo="' + i + '" aria-label="Bỏ cờ ' + h(x.chu) + '"', 'Bỏ', ';border:0;background:none;color:#b42318') + '</div>';
    }).join('');
  };
  var doan = {
    mau: function () { return nhan('Màu cờ', h(coMau(c.mau).ten.toLowerCase()) + ', ' + (c.doi ? 'vừa chọn' : c.khoa ? CO_TU[c.tu] : 'bấm để đổi')) + coHangMau('data-cnmau="1"', c.mau); },
    co: function () { return nhan('Bề ngang lá cờ', 'bánh 12 cm chọn cờ 12 cm') + coHangCo('data-cnco="1"', coR(c)); },
    kieu: function () { return coHangHoa('data-cnhoa="1"', c.thuong); },
    so: function () { return '<div style="flex:1;font-size:14px;font-weight:700">Số cờ giống nhau</div>' + coNut('data-cnso="-1" aria-label="Bớt một cờ"', '−', ';padding:0;font-size:20px') + '<b style="min-width:34px;text-align:center;font-size:17px">' + c.so + '</b>' + coNut('data-cnso="1" aria-label="Thêm một cờ"', '+', ';padding:0;font-size:20px'); },
    hinh: hinh, luoi: luoi, cuoi: cuoi, daco: daCo
  };
  /* Vẽ lại đúng các đoạn đổi, ô đang gõ không bị thay. */
  var ve = function (ds) { ds.split(' ').forEach(function (k) { var e = q('[data-cn="' + k + '"]'); if (e) e.innerHTML = doan[k](); }); };
  var cho = function (k, them) { return '<div data-cn="' + k + '"' + (them ? ' style="' + them + '"' : '') + '>' + doan[k]() + '</div>'; };
  var veHet = function () {
    than.innerHTML = '<div style="display:flex;flex-direction:row;gap:8px;margin-top:10px">' + [['nut', 'Tạo từng cờ'], ['dan', 'Dán nhiều lời chúc']].map(function (x) { return coNut('data-cntab="' + x[0] + '" aria-pressed="' + (tab === x[0]) + '"', x[1], ';flex:1;padding:0 6px' + (tab === x[0] ? CO_DANG : '')); }).join('') + '</div>' +
      (tab === 'dan' ? '<div style="font-size:14px;color:#475467;margin:10px 0;line-height:1.5">Mỗi dòng một cờ. Tên bánh đứng trước dấu hai chấm thì cờ tự ra màu của bánh.</div>' +
        '<textarea id="coNhanhChu" rows="6" maxlength="10000" placeholder="Very Cherry: Happy Birthday Anna&#10;Bánh bắp: Chúc mừng sinh nhật bé Bắp" style="' + o + ';min-height:150px;resize:vertical">' + h(dan) + '</textarea><button class="btn" id="coNhanhOk" style="margin:12px 0 0;width:100%;min-height:48px">Tạo cờ</button>' :
      '<div style="position:sticky;top:-16px;z-index:2;background:#fff;padding:10px 0 4px">' + cho('hinh') + '</div>' + cho('daco') +
      nhan('Lời chúc', 'xuống dòng để tách dòng') + '<textarea id="cnChu" rows="2" maxlength="300" placeholder="Happy Birthday Anna" style="' + o + ';min-height:64px;resize:vertical">' + h(c.chu) + '</textarea>' +
      '<div style="display:flex;flex-direction:row;flex-wrap:wrap;gap:6px;margin-top:8px">' + CO_CAU.map(function (x, i) { return coNut('data-cncau="' + i + '"', x, ';font-size:13.5px;padding:0 10px;font-weight:600'); }).join('') + '</div>' +
      cho('mau') + cho('co') + nhan('Bánh', 'cờ tự ra màu của bánh, bỏ trống cũng được') + (kq.banh.length > 6 ? '<input id="cnTim" type="search" autocomplete="off" placeholder="Tìm trong ' + kq.banh.length + ' bánh" style="' + o + ';min-height:44px;margin:0 0 8px">' : '') +
      cho('luoi', 'display:grid;grid-template-columns:repeat(auto-fill,minmax(150px,1fr));gap:8px') + cho('kieu') +
      cho('so', 'display:flex;flex-direction:row;align-items:center;gap:4px;margin-top:12px') +
      cho('cuoi', 'position:sticky;bottom:calc(-18px - env(safe-area-inset-bottom,0px));z-index:2;background:#fff;display:flex;flex-direction:row;gap:8px;padding:12px 0 calc(env(safe-area-inset-bottom,0px) + 14px)'));
  };
  veHet();
  /* Phông chữ và ảnh nhỏ về sau thì vẽ lại đúng chỗ đó, không bắt chờ. */
  coNapPhong().then(function () { ve('hinh'); }, function () { });
  anhNhoTai().then(function () { ve('luoi'); });
  than.addEventListener('input', function (e) {
    if (e.target.id === 'cnChu') { c.chu = e.target.value; ve('hinh cuoi'); }
    if (e.target.id === 'cnTim') ve('luoi');
    if (e.target.id === 'coNhanhChu') dan = e.target.value;
  });
  than.addEventListener('click', async function (e) {
    var b = e.target.closest('button'); if (!b || b.disabled) return;
    var v = function (t) { return b.getAttribute(t); }, x;
    if ((x = v('data-cntab'))) { tab = x; return veHet(); }
    if ((x = v('data-cnbanh'))) {
      x = c.khoa === x ? null : kq.banh.filter(function (y) { return y.khoa === x; })[0];
      Object.assign(c, x ? { ten: x.ten, khoa: x.khoa, anh: x.anh, mau: x.mau, tu: x.tu, doi: 0 } : { ten: '', khoa: '', anh: '', tu: 'chua' });
      return ve('luoi mau hinh');
    }
    if (v('data-cnmau')) { c.doi = 1; c.mau = v('data-k'); return ve('mau hinh'); }
    if (v('data-cnco')) { coDatCo(c, v('data-k')); return ve('co hinh'); }
    if (v('data-cnhoa')) { c.thuong = v('data-k') === '1' ? 1 : 0; return ve('kieu hinh'); }
    if ((x = v('data-cnso'))) { c.so = Math.max(1, Math.min(50, c.so + +x)); return ve('so cuoi'); }
    if ((x = v('data-cncau'))) {
      /* Bấm câu khác thì thay câu mẫu cũ, giữ tên người vừa gõ. */
      var ten = c.chu, cu = CO_CAU.filter(function (y) { return ten.toLowerCase().indexOf(y.toLowerCase()) === 0; }).sort(function (m, n) { return n.length - m.length; })[0];
      if (cu) ten = ten.slice(cu.length);
      c.chu = CO_CAU[x] + ' ' + ten.trim(); q('#cnChu').value = c.chu; ve('hinh cuoi'); q('#cnChu').focus(); return;
    }
    if ((x = v('data-cnbo'))) { xong.splice(+x, 1); return ve('daco cuoi'); }
    if ((v('data-cnthem') || (v('data-cnxong') && !xong.length)) && !co()) return toast('Gõ lời chúc trước.');
    if (v('data-cnthem')) { xong.push(c); c = moi(c); q('#cnChu').value = ''; ve('daco hinh co kieu so cuoi'); q('#cnChu').focus(); return; }
    if (v('data-cnxong')) { ov.remove(); return coVaoMan(xong.concat(co() ? [c] : []), them); }
    if (b.id === 'coNhanhOk') {
      var od = q('#coNhanhChu'), ra;
      if (!od.value.trim()) return toast('Gõ hoặc dán lời chúc trước.');
      b.disabled = true;
      try { ra = await api('vagabond.co_banh.tao_nhanh', { chu: od.value }); } catch (er) { b.disabled = false; return toast(errMsg(er), 6000); }
      if (!con()) return;
      if (!ra.co.length) { b.disabled = false; return toast('Chưa thấy lời chúc nào trong phần vừa dán.', 5000); }
      ov.remove();
      if (ra.bo) toast('Đã bỏ ' + ra.bo + ' dòng không phải lời chúc. Xem lại nếu thiếu cờ.', 5000);
      coVaoMan(xong.concat(co() ? [c] : [], ra.co), them);
    }
  });
}
/* Màn con của scrSoDonDatTruoc: xem trước, sửa chữ, đổi màu cờ của các đơn vừa chọn rồi in A4. */
async function scrInCo() {
  var ten = 'In cờ bánh', con = vgbManNay(scrInCo);
  if (!cob) return go(scrSoDonDatTruoc, true);
  if (!cob.don) {
    frame(ten, '<div class="emp"><div class="e1">⏳</div><div>Đang đọc lời chúc trên đơn...</div></div>');
    con = vgbManNay(scrInCo);
    var kq, giu = cob, nap = coNapPhong();
    /* Máy chủ đọc mỗi lần tối đa 60 đơn: nhiều hơn thì đọc nối tiếp. */
    try {
      for (var i = 0; i < giu.ten.length; i += CO_MOI_LAN) {
        var phan = await api('vagabond.co_banh.lay', { names: JSON.stringify(giu.ten.slice(i, i + CO_MOI_LAN)) });
        kq = { mau: phan.mau, don: (kq ? kq.don : []).concat(phan.don || []) };
      }
      await nap;
    }
    catch (e) {
      if (!con()) return;
      frame(ten, '<div class="emp"><div class="e1">⚠️</div><div>' + h(errMsg(e)) + '</div><button class="btn" id="coLai" style="margin-top:12px;min-height:48px">Thử lại</button></div>');
      document.getElementById('coLai').onclick = function () { go(scrInCo, true); };
      return;
    }
    if (!con() || cob !== giu) return;
    coBang = kq.mau;
    /* Số lá đơn cần có, để biết đã in đủ chưa. */
    (kq.don || []).forEach(function (d) { d.co.forEach(function (c) { c.can = String(c.chu || '').trim() ? c.so || 1 : 0; }); });
    /* Đơn không thấy lời chúc (chỉ ghi giờ, thông tin hoá đơn) xuống cuối. */
    var coChuDon = function (d) { return d.co.some(function (c) { return c.chu; }); };
    cob.don = (kq.don || []).filter(coChuDon).concat((kq.don || []).filter(function (d) { return !coChuDon(d); }));
  }
  var don = cob.don.filter(function (d) { return d.co.length; }), khong = cob.don.length - don.length;
  var html = '<div class="card" style="padding:12px 13px">' + coCoChung() +
    '<div style="display:flex;flex-direction:row;gap:8px;margin-top:10px">' + coNut('data-cotatca="1"', 'Chọn tất cả', ';flex:1') + coNut('data-cotatca="0"', 'Bỏ chọn tất cả', ';flex:1') + '</div>' + coNut('data-conhanh="1"', '+ Tạo cờ nhanh', ';width:100%;margin-top:8px') +
    (cob.thieu.length ? coThieu() : '') +
    (khong ? '<div style="font-size:13.5px;color:#475467;margin-top:8px">' + khong + ' đơn không có bánh cần cắm cờ.</div>' : '') + '</div>' +
    (don.length ? '<div style="display:grid;grid-template-columns:repeat(auto-fill,minmax(min(330px,100%),1fr));align-items:start">' + cob.don.map(function (d, i) {
      return d.co.length ? '<div class="card" style="padding:12px 13px;min-width:0">' + coDauDon(d) + d.co.map(function (c, j) { return coThe(c, i, j); }).join('') + '</div>' : '';
    }).join('') + '</div>' : '<div class="emp"><div class="e1">🍰</div><div>Các đơn này không có bánh cần cắm cờ.</div></div>');
  var than = frame(ten, html, { footer: '<button class="btn" id="coIn" style="margin:0;width:100%">' + coChan() + '</button>', dangDo: function () { return true; } });
  document.getElementById('coIn').onclick = coIn;
  var lay = function (ma) { var x = String(ma).split('_'); return cob.don[x[0]].co[x[1]]; };
  var veChan = function () { var b = document.getElementById('coIn'); if (b) b.textContent = coChan(); };
  var ve = function (ma) { var e = than.querySelector('[data-cothe="' + ma + '"]'), x = ma.split('_'); if (e) e.outerHTML = coThe(lay(ma), x[0], x[1]); veChan(); };
  than.addEventListener('input', function (e) {
    var ma = e.target.getAttribute && e.target.getAttribute('data-cochu'); if (!ma) return;
    var c = lay(ma), truoc = !!String(c.chu || '').trim(); c.chu = e.target.value;
    if (!truoc && c.chu.trim() && !c.so) c.so = 1;
    /* Chỉ vẽ lại hình, không đụng ô đang gõ. */
    than.querySelector('[data-cohinh="' + ma + '"]').innerHTML = coHinhKem(c, ma); veChan();
  });
  than.addEventListener('click', async function (e) {
    var b = e.target.closest('button'); if (!b) return;
    var v = function (t) { return b.getAttribute(t); }, ma, c;
    if (v('data-conhanh')) return coTaoNhanh(true);
    if (v('data-coxemthieu')) { cob.moThieu = 1; than.querySelector('[data-cothieu]').outerHTML = coThieu(); return; }
    if ((ma = v('data-comoghi'))) { cob.don.forEach(function (d) { if (d.vd === ma) d.moGhi = 1; }); b.parentNode.querySelector('[data-coghi]').style.display = 'block'; b.remove(); return; }
    if (v('data-coco')) { cob.r = +v('data-k') || 0; cob.moCo = 0; return go(scrInCo, true); }
    if (v('data-comoco')) { cob.moCo = 1; return go(scrInCo, true); }
    if ((ma = v('data-cotatca'))) { cob.don.forEach(function (d) { d.co.forEach(function (x) { x.so = ma === '1' && String(x.chu || '').trim() ? x.so || 1 : 0; }); }); return go(scrInCo, true); }
    if ((ma = v('data-cobot'))) { c = lay(ma); c.so = Math.max(0, c.so - 1); return ve(ma); }
    if ((ma = v('data-cothem'))) { c = lay(ma); c.so = Math.min(50, c.so + 1); return ve(ma); }
    if ((ma = v('data-cocola'))) { c = lay(ma); coDatCo(c, v('data-k')); return ve(ma); }
    if ((ma = v('data-cohoa'))) { c = lay(ma); c.thuong = v('data-k') === '1' ? 1 : 0; return ve(ma); }
    if ((ma = v('data-comau'))) { c = lay(ma); c.doi = c.doi || c.mau !== v('data-k'); c.mau = v('data-k'); return ve(ma); }
    if ((ma = v('data-como'))) { c = lay(ma); c.mo = !c.mo; ve(ma); var o = c.mo && document.getElementById('coChu' + ma); if (o) o.focus(); return; }
    if ((ma = v('data-conho'))) {
      c = lay(ma); b.disabled = true;
      try { await api('vagabond.co_banh.nho_mau', { banh: c.ten, mau: c.mau }); } catch (er) { b.disabled = false; return toast(errMsg(er), 6000); }
      cob.don.forEach(function (d) { d.co.forEach(function (x) { if (x.khoa === c.khoa && x.tu !== 'banh' && x.tu !== 'khach' && (x === c || !x.doi)) { x.mau = c.mau; x.tu = 'nho'; x.doi = 0; } }); });
      toast('Đã nhớ màu cờ của bánh ' + c.ten + '.');
      if (con()) go(scrInCo, true);
    }
  });
}
