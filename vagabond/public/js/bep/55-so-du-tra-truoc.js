/* ---------------- Số dư trả trước của khách (v607)

   Anh Việt 20/10/2026: khách trả trước 50 triệu vào tài khoản cá nhân Giám
   đốc rồi đặt bánh trừ dần, lâu nay các đơn đó bị ghi nhầm Hàng tặng. Anh
   duyệt bốn màn trong tra-truoc-cac-man-607.jpg:
     1. Danh sách khách trả trước
     2. Nạp tiền trả trước
     3. Sổ của một khách
     4. Chọn "Số dư trả trước" ở Bill quầy và Doanh thu Sales

   Số dư tính ở máy chủ từ chính các phiếu nạp và các đơn đã cấn, không ai
   gõ tay được. Xem vagabond/tra_truoc_khach.py. */
var SDT_CD = null;
var sdtTim = '';
var sdtKhachMo = '';
var sdtNap = null; /* {khach:{ma,ten}, so_tien, nguon, quay, anh[], ghi_chu, ma_gd, ma_lan} */

/* Ma lan gui cua MOT form nap (Codex #493 vong 3). Sinh mot lan khi mo form,
   giu ca trong ban nhap tu luu (48). Lan bam Luu dau da lap ma mat phan hoi,
   bam lai gui cung ma: may chu tra dung phieu cu, so du khong nhan doi. */
function sdtMaLan() {
  try { if (window.crypto && window.crypto.randomUUID) return window.crypto.randomUUID().toLowerCase(); } catch (e) { }
  var s = Date.now().toString(36) + '-';
  for (var i = 0; i < 24; i++) s += Math.floor(Math.random() * 36).toString(36);
  return s;
}

async function sdtCaiDat() {
  if (SDT_CD) return SDT_CD;
  SDT_CD = await api('vagabond.tra_truoc_khach.cai_dat', {});
  return SDT_CD;
}

/* v615 (anh Việt 27/10/2026: "Không biết khai chỗ này ở đâu? ... mở luôn ô để khai ngay
   bên cạnh"). Chưa có tài khoản phải thu Giám đốc thu hộ: kế toán (và quản trị) chọn
   ngay tại đây; người khác được chỉ rõ ai làm, làm ở đâu. */
function sdtKhoiThieuTkGd(cd) {
  var nen = 'margin-top:6px;padding:9px 10px;background:#fef2f2;border:1px solid #fecaca;border-radius:8px;font-size:12.5px;color:#b3261e;line-height:1.5';
  if (cd && cd.sua_tk_gd) {
    return '<div style="' + nen + '">Chưa chọn <b>Tài khoản phải thu Giám đốc thu hộ</b>. Chọn ngay ở đây, chọn một lần là dùng cho mọi phiếu sau.' +
      '<button type="button" class="btn" id="sdtChonTkGd" style="margin:8px 0 0;min-height:44px">Chọn tài khoản</button></div>';
  }
  return '<div style="' + nen + '">Chưa chọn <b>Tài khoản phải thu Giám đốc thu hộ</b>, nên chưa lập được phiếu này. ' +
    'Nhờ kế toán mở màn Nạp tiền trả trước, chọn Tài khoản cá nhân Giám đốc rồi bấm Chọn tài khoản ngay dưới lời báo này.</div>';
}

async function sdtChonTkGd(sauLuu) {
  busy(true);
  var ds;
  try { ds = await api('vagabond.tra_truoc_khach.tim_tk_gd', { tu: '' }); }
  catch (e) { busy(false); return toast(errMsg(e)); }
  busy(false);
  ds = ds || [];
  var ov = document.createElement('div'); ov.className = 'sh';
  var box = document.createElement('div'); box.className = 'shb';
  box.innerHTML = '<div class="shh"><b>Tài khoản phải thu Giám đốc thu hộ</b><div class="x">&times;</div></div>' +
    '<div style="flex:0 0 auto;padding:8px 14px 0;font-size:12.5px;color:#475467;line-height:1.5">' +
    'Khách chuyển tiền vào tài khoản cá nhân Giám đốc thì công ty ghi Nợ tài khoản này (phải thu lại Giám đốc). ' +
    'Chỉ hiện tài khoản phải thu chi tiết, không theo dõi theo khách hay nhà cung cấp.</div>' +
    '<div style="flex:0 0 auto;padding:10px 14px 4px"><input class="nt" id="sdtTimTk" data-otim="1" placeholder="Gõ số hoặc tên tài khoản, ví dụ 1388" ' +
    'style="height:46px;padding:0 12px;width:100%;box-sizing:border-box"></div><div class="shl"></div>';
  var lst = box.querySelector('.shl');
  var loiTim = '', dangTim = false;
  function ve() {
    /* Codex #507 vòng 2: đang chờ kết quả của chữ vừa gõ thì không để dòng cũ nào bấm được. */
    if (dangTim) {
      lst.innerHTML = '<div class="emp" data-tkdang="1"><div class="e2">Đang tìm...</div></div>';
      return;
    }
    /* Codex #507 P1: lần tìm hỏng thì bỏ kết quả cũ và nói rõ, không để danh sách
       cũ trông như kết quả của chữ vừa gõ. */
    if (loiTim) {
      lst.innerHTML = '<div class="emp" data-tkloi="1"><div class="e2">Chưa tìm được: ' + h(loiTim) +
        '. Kiểm mạng rồi gõ lại ô tìm để thử lại.</div></div>';
      return;
    }
    lst.innerHTML = ds.length ? ds.map(function (x) {
      return '<div class="shi" data-tkgd="' + h(x.name) + '"><span>📒</span><span style="flex:1;min-width:0">' + h(x.ten) +
        '<div style="color:#a0a6b4;font-size:12px;margin-top:2px">' + h(x.so ? 'Số hiệu ' + x.so : x.name) + '</div></span></div>';
    }).join('') : '<div class="emp"><div class="e2">Không có tài khoản hợp lệ. Kế toán tạo tài khoản phải thu chi tiết (ví dụ 1388 Phải thu Giám đốc) trong Hệ thống tài khoản trước.</div></div>';
  }
  ve();
  ov.appendChild(box); document.body.appendChild(ov);
  var inp = box.querySelector('#sdtTimTk'), tre = null, luot = 0;
  inp.oninput = function () {
    /* Tăng lượt và khoá danh sách NGAY lúc gõ, không chờ hết nhịp chờ: phản hồi của
       lần gõ trước về trong lúc này cũng bị bỏ. */
    var cua = ++luot;
    ds = []; loiTim = ''; dangTim = true;
    ve();
    if (tre) clearTimeout(tre);
    tre = setTimeout(async function () {
      if (cua !== luot) return;
      try {
        var kq = (await api('vagabond.tra_truoc_khach.tim_tk_gd', { tu: inp.value })) || [];
        if (cua !== luot) return;
        ds = kq;
      } catch (e) {
        if (cua !== luot) return;
        loiTim = errMsg(e) || 'lỗi không rõ';
      }
      dangTim = false;
      ve();
    }, 260);
  };
  function dong() { ov.remove(); }
  ov.onclick = function (e) { if (e.target === ov) dong(); };
  box.querySelector('.x').onclick = dong;
  lst.onclick = async function (e) {
    var r = e.target.closest('[data-tkgd]'); if (!r) return;
    var ma = r.getAttribute('data-tkgd');
    if (!await xacNhan('Dùng tài khoản ' + ma + ' cho mọi phiếu nạp qua Giám đốc thu hộ? Đổi sau được, ở đây hoặc trong Cài đặt.',
      'Chọn tài khoản', 'Dùng tài khoản này')) return;
    busy(true);
    try { await api('vagabond.tra_truoc_khach.luu_tk_gd', { tk: ma }); }
    catch (e2) { busy(false); return toast(errMsg(e2)); }
    busy(false);
    dong();
    if (SDT_CD) SDT_CD.thieu_tk_gd = 0;
    toast('Đã lưu tài khoản ' + ma + '. Lập phiếu tiếp được rồi.');
    if (sauLuu) sauLuu();
  };
  setTimeout(function () { try { inp.focus(); } catch (e) { } }, 120);
}

/* Chip trạng thái số dư, cùng bảng màu chung: xanh ổn, vàng sắp hết, đỏ hết. */
function sdtChip(con) {
  if (con <= 0) return '<span style="background:#fef2f2;color:#b3261e;border-radius:999px;padding:2px 9px;font-size:11.5px;font-weight:700">Hết tiền</span>';
  if (con < 1000000) return '<span style="background:#fffbeb;color:#92400e;border-radius:999px;padding:2px 9px;font-size:11.5px;font-weight:700">Sắp hết</span>';
  return '';
}

/* ---- Màn 1: danh sách khách đang có tiền trả trước ----
   Dùng thanh công cụ chung (dsCongCu): một hàng chip trạng thái số dư và ô
   tìm, cùng nếp mọi màn danh sách khác. */
var sdtTt = '';
var SDT_TT = [
  { k: 'con', ten: 'Còn tiền', ic: '🟢' }, { k: 'sap_het', ten: 'Sắp hết', ic: '🟡' },
  { k: 'het', ten: 'Hết tiền', ic: '🔴' }, { k: 'cho', ten: 'Có phiếu chờ ghi sổ', ic: '⏳' },
  { k: 'hoan', ten: 'Chờ hoàn cọc', ic: '↩' },
];
function sdtTtCua(x) {
  var c = x.kha_dung_tam || 0;
  return c <= 0 ? 'het' : (c < 1000000 ? 'sap_het' : 'con');
}
async function scrSoDuTraTruoc() {
  if (qvChan("SODU")) return;
  frame('Số dư trả trước của khách', '<div class="emp"><div class="e1">⏳</div><div>Đang cộng số dư...</div></div>');
  var conMan = vgbManNay(scrSoDuTraTruoc);
  var kq;
  try { kq = await api('vagabond.tra_truoc_khach.ds', { tim: sdtTim }); }
  catch (e) {
    if (!conMan()) return;
    if (qvLoi(e, 'SODU')) return;
    frame('Số dư trả trước của khách', '<div class="emp"><div class="e1">⚠️</div><div>' + h(errMsg(e)) + '</div></div>');
    return;
  }
  if (!conMan()) return;
  var tatCa = kq.khach || [];
  var dem = { tat_ca: tatCa.length };
  tatCa.forEach(function (x) {
    var t = sdtTtCua(x); dem[t] = (dem[t] || 0) + 1;
    if (x.cho_ghi_so) dem.cho = (dem.cho || 0) + 1;
    if (x.hoan_cho) dem.hoan = (dem.hoan || 0) + 1;
  });
  var ds = tatCa.filter(function (x) {
    return locQua(sdtTt, function (k) { return k === 'hoan' ? !!x.hoan_cho : k === 'cho' ? !!x.cho_ghi_so : sdtTtCua(x) === k; });
  });
  var tong = 0, cho = 0;
  tatCa.forEach(function (x) { tong += x.kha_dung_tam || 0; cho += x.cho_ghi_so || 0; });
  var cc = {
    ma: 'sdt',
    ho: [{ k: 'tt', nhieu: 1, ds: SDT_TT, dem: dem, chon: sdtTt, tatCa: 'Mọi khách', mau: '#0d9488' }],
    tim: { gt: sdtTim, goiY: 'Tìm tên hoặc mã khách' },
  };
  var html = '<div class="card" style="padding:12px 13px">' +
    '<div style="font-size:12px;color:#8a8f9c">TIỀN KHÁCH ĐANG GỬI TIỆM</div>' +
    '<b style="font-size:24px;color:#0f766e">' + money(tong) + ' đ</b>' +
    '<div style="font-size:12.5px;color:#475467;margin-top:2px">' + tatCa.length + ' khách · trừ dần khi giao bánh' +
    (cho ? ' · ' + money(cho) + ' đ chờ kế toán ghi sổ' : '') + '</div>' +
    (!kq.chi_doc ? '<button class="btn" id="sdtNapMoi" style="margin:10px 0 0">＋ Nạp tiền trả trước</button>' : '') + '</div>';
  html += dsCongCu(cc);
  html += '<div class="card">';
  if (!ds.length) {
    html += '<div class="emp" style="padding:24px"><div class="e1">💳</div><div>' +
      (tatCa.length ? 'Không có khách nào trong nhóm này.' :
        (kq.chi_doc ? 'Chưa có khách nào nạp tiền trả trước.' : 'Chưa có khách nào nạp tiền trả trước. Bấm Nạp tiền trả trước để ghi khoản khách đưa trước.')) + '</div></div>';
  }
  ds.forEach(function (x) {
    html += '<div class="row" data-sdtk="' + h(x.khach) + '" style="cursor:pointer;display:flex;gap:10px;align-items:center;' +
      'padding:11px 13px;border-top:1px solid #f1f5f9;min-height:44px">' +
      '<div style="flex:1;min-width:0"><b>' + h(x.ten) + '</b> ' + sdtChip(x.kha_dung_tam || 0) +
      '<div style="font-size:12px;color:#7b8794;margin-top:2px">Nạp ' + money(x.da_nap + (x.cho_ghi_so || 0)) + ' · đã trừ ' +
      money(x.da_tru) + (x.giu_cho ? ' · đang giữ chỗ ' + money(x.giu_cho) : '') +
      (x.cho_ghi_so ? ' · chờ ghi sổ ' + money(x.cho_ghi_so) : '') +
      (x.hoan_cho ? ' · <b style="color:#92400e">chờ hoàn cọc ' + money(x.hoan_cho) + '</b>' : '') +
      (x.da_hoan ? ' · đã hoàn ' + money(x.da_hoan) : '') + '</div></div>' +
      '<b style="white-space:nowrap;color:#0f766e">' + money(x.kha_dung_tam || 0) + '</b></div>';
  });
  html += '</div>';
  if (!conMan()) return;
  var than = frame('Số dư trả trước của khách', html);
  dsCongCuNoi(than, cc, function (ho, k) {
    if (ho === 'tt') sdtTt = k;
    else if (ho === 'tim') sdtTim = k;
    go(scrSoDuTraTruoc, true);
  });
  if (document.getElementById('sdtNapMoi')) document.getElementById('sdtNapMoi').onclick = function () { sdtNap = null; go(scrSoDuNap); };
  document.querySelectorAll('[data-sdtk]').forEach(function (r) {
    r.onclick = function () { sdtKhachMo = r.getAttribute('data-sdtk'); go(scrSoDuKhach); };
  });
}

/* ---- Màn 3: sổ của một khách ---- */
async function scrSoDuKhach() {
  if (qvChan("SODU")) return;
  frame('Sổ trả trước', '<div class="emp"><div class="e1">⏳</div><div>Đang đọc sổ...</div></div>');
  var kq;
  try { kq = await api('vagabond.tra_truoc_khach.so_khach', { khach: sdtKhachMo }); }
  catch (e) {
    if (qvLoi(e, 'SODU')) return;
    frame('Sổ trả trước', '<div class="emp"><div class="e1">⚠️</div><div>' + h(errMsg(e)) + '</div></div>');
    return;
  }
  var ten = kq.ten || kq.khach;
  var html = '<div class="card" style="padding:12px 13px">' +
    '<div style="font-size:13px;color:#4b5563">SỐ DƯ DÙNG ĐƯỢC · ' + h(ten) + '</div>' +
    '<b style="font-size:24px;color:#0f766e">' + money(kq.kha_dung_tam || 0) + ' đ</b> ' + sdtChip(kq.kha_dung_tam || 0) +
    (kq.giu_cho ? '<div style="font-size:12.5px;color:#475467;margin-top:2px">Đang giữ chỗ ' + money(kq.giu_cho) +
      ' đ cho đơn chưa ghi sổ.</div>' : '') +
    (kq.cho_ghi_so ? '<div style="margin-top:8px;padding:7px 9px;background:#fffbeb;border:1px solid #fde68a;border-radius:8px;' +
      'font-size:13px;color:#92400e">Có ' + money(kq.cho_ghi_so) + ' đ nạp đang chờ kế toán ghi sổ. Chọn trừ được ngay, ' +
      'nhưng đơn chỉ ghi sổ được khi phiếu nạp đã ghi sổ.</div>' : '') +
    (kq.hoan_cho ? '<div style="font-size:13px;color:#92400e;margin-top:4px">Đang chờ hoàn cọc ' + money(kq.hoan_cho) +
      ' đ: phần này đơn mới không trừ vào được.</div>' : '') +
    (kq.coc_du && kq.hoan_duoc > 0 ? '<div style="margin-top:8px;padding:9px 10px;background:#fffbeb;border:1px solid #fde68a;' +
      'border-radius:10px;font-size:13.5px;color:#92400e;line-height:1.5"><b>Cọc đã thành tiền dư.</b> Hợp đồng ' +
      h(kq.coc_du.ten) + ' đã thu đủ ' + money(kq.coc_du.da_thu) + ' đ, không trừ vào cọc. Hoàn cọc cho khách, hoặc giữ cho đơn sau.</div>' : '') +
    '<div style="display:flex;gap:8px;margin-top:10px">' +
    (!kq.chi_doc ? '<button class="btn gh" id="sdtNapThem" style="flex:1;margin:0;min-height:48px">＋ Nạp thêm</button>' : '') +
    (kq.hoan_duoc > 0 ? '<button class="btn" id="sdtHoanCoc" style="flex:1.4;margin:0;min-height:48px">↩ Hoàn cọc cho khách</button>' : '') +
    '</div>' +
    (kq.chi_doc || kq.hoan_duoc > 0 || (kq.hoan || []).length ? '' : '<div style="font-size:13px;color:#4b5563;margin-top:8px;line-height:1.5">Hoàn cọc chỉ dùng cho khoản khách ' +
      'chuyển vào TK cá nhân Giám đốc đã ghi sổ. Khoản cọc chưa ghi vào app thì bấm Nạp thêm, chọn Tài khoản cá nhân Giám đốc, ' +
      'đính ảnh khách chuyển cọc.</div>') +
    '</div>';
  if ((kq.hoan || []).length) {
    html += '<div class="sec">Đang hoàn cọc</div><div class="card">';
    kq.hoan.forEach(function (x) {
      html += '<div class="row" data-hcmo="' + h(x.name) + '" style="cursor:pointer;display:flex;gap:10px;align-items:center;' +
        'padding:11px 13px;border-top:1px solid #f1f5f9;min-height:44px"><div style="flex:1;min-width:0">' +
        '<div style="font-size:14px">' + h(x.name) + ' ' + hcChip(x.trang_thai) + '</div>' +
        '<div style="font-size:13px;color:#4b5563">' + h(x.nhan_ly_do) + (x.canh_bao ? ' · <b style="color:#b3261e">Cần kế toán xem</b>' : '') +
        '</div></div><b style="white-space:nowrap;color:#b3261e">-' + money(x.so_tien) + '</b></div>';
    });
    html += '</div>';
  }
  html += '<div class="sec">Sổ chi tiết</div><div class="card">';
  if (!(kq.dong || []).length) html += '<div class="emp" style="padding:20px"><div>Chưa có dòng nào.</div></div>';
  (kq.dong || []).forEach(function (r) {
    var cong = r.loai === 'nap';
    html += '<div style="display:flex;gap:10px;align-items:center;padding:10px 13px;border-top:1px solid #f1f5f9;min-height:44px' +
      (r.loai === 'hoan' ? ';cursor:pointer" data-hcmo="' + h(r.chung_tu) + '"' : '"') + '>' +
      '<div style="flex:1;min-width:0"><div style="font-size:13.5px">' + h(posNgayVn(r.ngay)) + ' · ' +
      (cong ? 'Nạp, ' : '') + h(r.ghi_chu) + '</div>' +
      '<div style="font-size:13px;color:' + (r.cho ? '#92400e' : '#4b5563') + '">' + h(r.trang_thai) + ' · ' + h(r.chung_tu) + '</div>' +
      (cong && r.cho && kq.la_ke_toan
        ? '<button class="btn gh" data-sdtgs="' + h(r.chung_tu) + '" data-sdtdt="' + h(r.doctype) + '" ' +
          'style="margin:6px 0 0;width:auto;padding:6px 12px;min-height:36px;font-size:12.5px">✅ Ghi sổ phiếu nạp</button>' : '') +
      '</div><b style="white-space:nowrap;color:' + (cong ? '#05603a' : '#b3261e') + '">' +
      (cong ? '+' : '-') + money(r.so) + '</b></div>';
  });
  html += '</div>';
  frame('Sổ trả trước', html);
  if (document.getElementById('sdtNapThem')) document.getElementById('sdtNapThem').onclick = function () {
    sdtNap = { khach: { ma: kq.khach, ten: ten } };
    go(scrSoDuNap);
  };
  var btHc = document.getElementById('sdtHoanCoc');
  if (btHc) btHc.onclick = function () { hcForm = { khach: { ma: kq.khach, ten: ten } }; go(scrHoanCoc); };
  document.querySelectorAll('[data-hcmo]').forEach(function (r) {
    r.onclick = function () { hcMo = r.getAttribute('data-hcmo'); go(function () { return scrPhieuHoanCoc(kq.khach); }); };
  });
  document.querySelectorAll('[data-sdtgs]').forEach(function (b) {
    b.onclick = async function () {
      if (!await xacNhan('Ghi sổ phiếu nạp ' + b.getAttribute('data-sdtgs') + '? Chỉ ghi sổ khi đã thấy tiền về.')) return;
      busy(true);
      try {
        await api('vagabond.tra_truoc_khach.ghi_so_phieu_nap', {
          doctype: b.getAttribute('data-sdtdt'), name: b.getAttribute('data-sdtgs') });
        busy(false); toast('Đã ghi sổ phiếu nạp.');
      } catch (e) { busy(false); return baoTin(errMsg(e), 'Chưa ghi sổ được'); }
      go(scrSoDuKhach, true);
    };
  });
}

/* ---- Màn 2: nạp tiền trả trước ---- */
async function scrSoDuNap() {
  var cd;
  try { cd = await sdtCaiDat(); }
  catch (e) { return baoTin(errMsg(e), 'Không mở được màn nạp'); }
  if (!sdtNap) sdtNap = {};
  var n = sdtNap;
  if (!n.anh) n.anh = [];
  if (!n.ma_lan) n.ma_lan = sdtMaLan();
  if (!n.quay && typeof posQuay !== 'undefined' && posQuay && posQuay.ma) n.quay = posQuay.ma;
  var ng = (cd.nguon || []).filter(function (x) { return x.ma === n.nguon; })[0];
  var html = '<div class="card" style="padding:12px 13px;display:grid;gap:10px">' +
    '<div><div style="font-size:13px;font-weight:700;margin-bottom:6px">Khách <b style="color:#b3261e">*</b></div>' +
    '<button class="btn gh" id="sdtChonKh" style="margin:0;text-align:left">' +
    (n.khach && n.don_ev ? '👤 ' + h(n.khach.ten || n.khach.ma) + ' · khách của đơn ' + h(n.don_ev.ma)
      : n.khach ? '👤 ' + h(n.khach.ten || n.khach.ma) + ' · ' + h(n.khach.ma) + ' (bấm để đổi)' : '🔍 Chọn khách nạp tiền') + '</button></div>' +
    '<div><div style="font-size:13px;font-weight:700;margin-bottom:6px">Số tiền <b style="color:#b3261e">*</b></div>' +
    '<input class="tin" id="sdtSoTien" data-oso="tien" inputmode="numeric" style="margin:0" placeholder="Ví dụ 50.000.000" value="' +
    (n.so_tien ? money(n.so_tien) : '') + '"></div>' +
    '<div><div style="font-size:13px;font-weight:700;margin-bottom:6px">Tiền về đâu <b style="color:#b3261e">*</b></div>' +
    '<div id="sdtNguon" style="display:grid;gap:6px">' +
    (cd.nguon || []).filter(function (x) { return !(n.don_ev && x.ma === 'gd_thu_ho'); }).map(function (x) {
      var on = x.ma === n.nguon;
      return '<button type="button" data-sdtng="' + h(x.ma) + '" style="display:flex;gap:9px;align-items:center;text-align:left;' +
        'min-height:44px;padding:9px 10px;border-radius:10px;font-size:13.5px;cursor:pointer;border:1.5px solid ' +
        (on ? '#0d9488;background:#f0fdfa' : '#e4e7eb;background:#fff') + '">' +
        '<span style="width:18px;height:18px;border-radius:50%;flex:none;border:' + (on ? '6px solid #0d9488' : '2px solid #9aa5b1') + '"></span>' +
        '<span style="flex:1;min-width:0">' + h(x.nhan) + '<small style="display:block;color:#7b8794;font-size:11.5px">' +
        h(x.giai_thich) + '</small></span></button>';
    }).join('') + '</div>' +
    (n.nguon === 'gd_thu_ho' && cd.thieu_tk_gd ? sdtKhoiThieuTkGd(cd) : '') +
    '</div>' +
    (ng && ng.can_quay
      ? '<div><div style="font-size:13px;font-weight:700;margin-bottom:6px">Quầy nhận tiền <b style="color:#b3261e">*</b></div>' +
        '<div style="display:flex;flex-wrap:wrap;gap:6px">' + (cd.quay || []).map(function (q) {
          var on = q.ma === n.quay;
          return '<button type="button" data-sdtq="' + h(q.ma) + '" style="min-height:40px;padding:7px 11px;border-radius:10px;' +
            'font-size:13px;cursor:pointer;border:1.5px solid ' + (on ? '#0d9488;background:#f0fdfa;color:#0f766e;font-weight:700' :
            '#e4e7eb;background:#fff;color:#344054') + '">' + h(q.ten) + '</button>';
        }).join('') + '</div><div style="font-size:12px;color:#7b8794;margin-top:4px">Màn Chốt ca của quầy này sẽ tính khoản tiền này vào két.</div></div>'
      : '') +
    '<div><div style="font-size:13px;font-weight:700;margin-bottom:6px">Ảnh chuyển khoản hoặc bill cà thẻ' +
    (ng && ng.can_anh ? ' <b style="color:#b3261e">*</b>' : '') + '</div>' +
    '<label class="tin" style="margin:0;display:flex;align-items:center;gap:9px;cursor:pointer">' +
    '<input type="file" accept="image/*" id="sdtAnh" multiple style="display:none"><span style="font-size:19px">📷</span>' +
    '<span style="font-size:13px;color:#475467">' + (n.anh.length ? 'Đã đính ' + n.anh.length + ' ảnh' : 'Đính ảnh') + '</span></label></div>' +
    '<div><div style="font-size:13px;font-weight:700;margin-bottom:6px">Mã giao dịch (nếu có)</div>' +
    '<input class="tin" id="sdtMaGd" style="margin:0" value="' + h(n.ma_gd || '') + '" placeholder="Mã giao dịch ngân hàng hoặc bill thẻ"></div>' +
    '<div><div style="font-size:13px;font-weight:700;margin-bottom:6px">Ghi chú</div>' +
    '<input class="tin" id="sdtGhiChu" style="margin:0" value="' + h(n.ghi_chu || '') + '" placeholder="Ví dụ: trả trước đặt bánh cả năm, trừ dần"></div>' +
    '<div style="font-size:12.5px;color:#475467;line-height:1.5;padding:8px 10px;background:#f8fafc;border-radius:9px">' +
    (n.don_ev ? 'Tiền này gắn đơn event ' + h(n.don_ev.ma) + ': kế toán ghi sổ thì đơn cộng tiền, hoá đơn của đơn cấn đúng khoản này.</div>'
      : 'Không xuất hoá đơn lúc nạp. Hoá đơn điện tử xuất từng đơn khi giao bánh, như đơn bình thường.</div>') +
    '<button class="btn" id="sdtLuuNap" style="margin:0">Lưu và gửi kế toán ghi sổ</button></div>';
  frame(n.don_ev ? 'Ghi khách đã trả · ' + n.don_ev.ma : 'Nạp tiền trả trước', html);
  function hut() {
    var o = document.getElementById('sdtSoTien');
    n.so_tien = Number(String((o && o.value) || '').replace(/[^0-9]/g, '')) || 0;
    n.ma_gd = (document.getElementById('sdtMaGd') || {}).value || '';
    n.ghi_chu = (document.getElementById('sdtGhiChu') || {}).value || '';
  }
  document.getElementById('sdtChonKh').onclick = function () {
    hut();
    /* v1019: ghi tiền cho đơn event thì khách là khách của đơn, không đổi ở đây. */
    if (n.don_ev) return toast('Khách là khách của đơn ' + n.don_ev.ma + '. Đổi khách ở màn sửa đơn.', 4000);
    sheetTimKhach('Chọn khách nạp tiền', function (x) {
      n.khach = { ma: x.name, ten: x.customer_name || x.name };
      go(scrSoDuNap, true);
    });
  };
  document.querySelectorAll('[data-sdtng]').forEach(function (b) {
    b.onclick = function () { hut(); n.nguon = b.getAttribute('data-sdtng'); go(scrSoDuNap, true); };
  });
  document.querySelectorAll('[data-sdtq]').forEach(function (b) {
    b.onclick = function () { hut(); n.quay = b.getAttribute('data-sdtq'); go(scrSoDuNap, true); };
  });
  var btGd = document.getElementById('sdtChonTkGd');
  if (btGd) btGd.onclick = function () { hut(); sdtChonTkGd(function () { go(scrSoDuNap, true); }); };
  var oa = document.getElementById('sdtAnh');
  oa.onchange = function () {
    hut();
    var cac = Array.prototype.slice.call(oa.files || []);
    if (!cac.length) return;
    n.anh = [];
    var con = cac.length;
    cac.forEach(function (f) {
      var fr = new FileReader();
      fr.onload = function () { n.anh.push({ ten: f.name, noi_dung: String(fr.result || '') }); if (!--con) go(scrSoDuNap, true); };
      fr.onerror = function () { if (!--con) go(scrSoDuNap, true); };
      fr.readAsDataURL(f);
    });
  };
  document.getElementById('sdtLuuNap').onclick = async function () {
    hut();
    if (!n.khach) return toast('Chọn khách nạp tiền.');
    if (!n.so_tien) return toast('Nhập số tiền khách nạp.');
    if (!n.nguon) return toast('Chọn tiền về đâu.');
    if (ng && ng.can_quay && !n.quay) return toast('Chọn quầy nhận tiền.');
    if (ng && ng.can_anh && !n.anh.length) return toast('Đính ảnh chuyển khoản hoặc bill cà thẻ.');
    if (!await xacNhan('Ghi khách ' + (n.khach.ten || n.khach.ma) + ' nạp ' + money(n.so_tien) + ' đ, ' +
      (ng ? ng.nhan.toLowerCase() : '') + '?')) return;
    busy(true);
    try {
      var kq = await api('vagabond.tra_truoc_khach.tao_phieu_nap', {
        khach: n.khach.ma, so_tien: n.so_tien, nguon: n.nguon, quay: n.quay || '',
        anh: n.anh.length ? JSON.stringify(n.anh) : '', ghi_chu: n.ghi_chu || '', ma_giao_dich: n.ma_gd || '',
        ma_lan: n.ma_lan, don_event: n.don_ev ? n.don_ev.ten : '',
      });
      busy(false);
      toast(kq && kq.trung ? 'Phiếu nạp này đã lập ở lần bấm trước, không lập thêm.'
        : 'Đã lập phiếu nạp, chờ kế toán ghi sổ.', 4000);
      sdtKhachMo = n.khach.ma;
      var veDon = n.don_ev;
      sdtNap = null;
      if (veDon) return back();
      go(scrSoDuKhach, true);
    } catch (e) { busy(false); baoTin(errMsg(e), 'Chưa lập phiếu nạp'); }
  };
}

/* ---- Màn 5, 6: Hoàn cọc khách đã chuyển vào TK cá nhân Giám đốc (v851) ----

   Anh Việt duyệt 16/12/2026 (duyet-1.jpg, duyet-2.jpg): cọc vào TK cá nhân
   Giám đốc thì chuyển trả từ chính tài khoản đó, công ty không chi. Sales gửi
   yêu cầu ở đây, máy khoá phần tiền, báo kế toán; máy thấy tiền ra trên sao
   kê (mã phiếu trong nội dung) thì ghi sổ, chưa nối sao kê thì kế toán đính
   ảnh chuyển khoản và bấm ghi sổ. Xem vagabond/hoan_coc.py. */
var hcForm = null; /* {khach:{ma,ten}, che_do:'het'|'khac', so_tien, ly_do, dien_giai, can_cu, ngan_hang, so_tk, ten_tk, ma_lan} */
var hcMo = '';
var hcAnh = [];
var HC_NH = null;
var HC_TT = {
  'Cho chuyen': ['#fffbeb', '#fde68a', '#92400e', 'Chờ chuyển'],
  'Da chuyen': ['#eff6ff', '#bfdbfe', '#1d4ed8', 'Đã thấy tiền ra'],
  'Da ghi so': ['#ecfdf5', '#a7f3d0', '#047857', 'Đã ghi sổ'],
  'Da huy': ['#f3f4f6', '#e5e7eb', '#374151', 'Đã huỷ'],
};
function hcChip(tt) {
  var m = HC_TT[tt] || HC_TT['Da huy'];
  return '<span style="display:inline-block;background:' + m[0] + ';border:1px solid ' + m[1] + ';color:' + m[2] +
    ';border-radius:999px;padding:3px 10px;font-size:13px;font-weight:700">' + m[3] + '</span>';
}
function hcO(nhan, ruot, phu) {
  return '<div style="margin-top:10px"><div style="font-size:13px;font-weight:700;color:#374151;margin-bottom:4px">' + nhan + '</div>' +
    ruot + (phu ? '<div style="font-size:13px;color:#4b5563;margin-top:3px">' + phu + '</div>' : '') + '</div>';
}

async function scrHoanCoc() {
  var f = hcForm;
  if (!f || !f.khach) { hcForm = null; return go(scrSoDuTraTruoc, true); }
  frame('Hoàn cọc cho khách', '<div class="emp"><div class="e1">⏳</div><div>Đang tính số hoàn được...</div></div>');
  var conMan = vgbManNay(scrHoanCoc);
  var cd;
  try { cd = await api('vagabond.hoan_coc.mo_form', { khach: f.khach.ma }); }
  catch (e) {
    if (!conMan()) return;
    frame('Hoàn cọc cho khách', '<div class="emp"><div class="e1">⚠️</div><div>' + h(errMsg(e)) + '</div></div>');
    return;
  }
  if (!conMan()) return;
  if (!f.ma_lan) f.ma_lan = sdtMaLan();
  if (!f.che_do) f.che_do = 'het';
  if (f.che_do === 'het') f.so_tien = cd.toi_da;
  if (!f.ly_do && cd.hop_dong_du) {
    f.ly_do = 'tra_du';
    f.can_cu = 'Hợp đồng ' + cd.hop_dong_du.ten + ' đã thu đủ ' + money(cd.hop_dong_du.da_thu) + ' đ';
  }
  if (!f.ngan_hang && !f.so_tk && cd.tk_cu) {
    f.ngan_hang = cd.tk_cu.ngan_hang; f.so_tk = cd.tk_cu.so_tk; f.ten_tk = cd.tk_cu.ten_tk; f.tk_cu = 1;
  }
  var b = '<div class="card" style="padding:12px 13px;font-size:14px;line-height:1.5;color:#374151"><b style="font-size:16px">' +
    h(cd.ten) + '</b><br>Phần cọc vào TK cá nhân Giám đốc còn hoàn được <b>' + money(cd.toi_da) + ' đ</b>' +
    (cd.giu_cho ? '<div style="font-size:13px;color:#4b5563">Đã trừ ' + money(cd.giu_cho) + ' đ đơn đang giữ chỗ.</div>' : '') +
    (cd.hoan_cho ? '<div style="font-size:13px;color:#4b5563">Đã trừ ' + money(cd.hoan_cho) + ' đ yêu cầu hoàn đang chờ.</div>' : '') + '</div>';
  if (!(cd.toi_da > 0)) {
    b += '<div class="card"><div class="emp" style="padding:22px"><div class="e1">↩</div><div>Khách không còn phần cọc nào vào TK cá nhân ' +
      'Giám đốc để hoàn. Khoản cọc chưa ghi vào app thì quay lại sổ khách, bấm Nạp thêm, chọn Tài khoản cá nhân Giám đốc, ' +
      'đính ảnh khách chuyển cọc. Kế toán ghi sổ xong mới hoàn được.</div></div></div>';
    frame('Hoàn cọc cho khách', b);
    return;
  }
  b += '<div class="sec">1. Hoàn bao nhiêu</div><div class="card" style="padding:10px 12px">' +
    kmHangChip(posChipNut('data-hccd="het"', 'Hoàn hết số dư', f.che_do === 'het') + posChipNut('data-hccd="khac"', 'Nhập số khác', f.che_do === 'khac')) +
    hcO('Số tiền hoàn', f.che_do === 'het'
      ? '<div style="border:1.5px solid #d7dce5;border-radius:10px;padding:11px 12px;font-size:15px;background:#f8fafc;min-height:44px"><b>' + money(f.so_tien) + ' đ</b></div>'
      : '<input class="tin" id="hcSoTien" data-oso="tien" inputmode="numeric" style="margin:0" placeholder="Ví dụ 5.000.000" value="' + (f.so_tien ? money(f.so_tien) : '') + '">',
      'Không vượt ' + money(cd.toi_da) + ' đ. Máy tính lại lúc gửi.') + '</div>';
  var lyChon = (cd.ly_do || []).filter(function (x) { return x.ma === f.ly_do; })[0];
  b += '<div class="sec">2. Vì sao hoàn</div><div class="card" style="padding:10px 12px">' +
    kmHangChip((cd.ly_do || []).map(function (x) { return posChipNut('data-hcly="' + h(x.ma) + '"', h(x.nhan), x.ma === f.ly_do); }).join('')) +
    (lyChon ? '<div style="font-size:13px;color:#4b5563;margin-top:6px;line-height:1.45">' + h(lyChon.giai_thich) + '</div>' : '') +
    (f.can_cu ? '<div style="font-size:13px;color:#047857;margin-top:6px;line-height:1.45">Căn cứ máy gắn sẵn: ' + h(f.can_cu) + '</div>' : '') +
    hcO('Diễn giải' + (f.ly_do === 'khac' ? ' <b style="color:#b3261e">*</b>' : ''),
      '<input class="tin" id="hcDienGiai" style="margin:0" value="' + h(f.dien_giai || '') + '" placeholder="Ví dụ: khách xin hoàn">') + '</div>';
  b += '<div class="sec">3. Chuyển trả từ</div><div class="card" style="padding:11px 13px;font-size:14px;line-height:1.5;color:#374151">' +
    '<b>TK cá nhân Giám đốc</b>, nơi đang giữ khoản cọc. Công ty không chi đồng nào.</div>';
  b += '<div class="sec">4. Tài khoản nhận của khách</div><div class="card" style="padding:4px 12px 12px">' +
    (f.tk_cu ? '<div style="margin-top:8px;padding:8px 10px;background:#ecfdf5;border:1px solid #a7f3d0;border-radius:10px;font-size:13.5px;' +
      'color:#047857;line-height:1.45">Máy điền sẵn tài khoản nhận lần hoàn trước của khách. Đổi tài khoản thì gọi khách xác minh.</div>' : '') +
    hcO('Ngân hàng <b style="color:#b3261e">*</b>', '<button class="btn gh" id="hcNh" style="margin:0;text-align:left">' +
      (f.ngan_hang ? '🏦 ' + h(f.ngan_hang) + ' (bấm để đổi)' : '🔍 Chọn ngân hàng') + '</button>') +
    hcO('Số tài khoản <b style="color:#b3261e">*</b>', '<input class="tin" id="hcSoTk" data-khong-ngan="số tài khoản" inputmode="numeric" style="margin:0" value="' + h(f.so_tk || '') + '" placeholder="Chỉ gồm chữ số">') +
    hcO('Tên chủ tài khoản <b style="color:#b3261e">*</b>', '<input class="tin" id="hcTenTk" style="margin:0;text-transform:uppercase" value="' + h(f.ten_tk || '') + '" placeholder="Đúng tên trên app ngân hàng">') +
    '</div>';
  var foot = '<button class="btn" id="hcGui" style="margin:0;width:100%;min-height:50px">Gửi yêu cầu hoàn cọc</button>';
  frame('Hoàn cọc cho khách', b, { footer: foot });
  function hut() {
    var o = document.getElementById('hcSoTien');
    if (o) f.so_tien = Number(String(o.value || '').replace(/[^0-9]/g, '')) || 0;
    f.dien_giai = (document.getElementById('hcDienGiai') || {}).value || '';
    var tk = (document.getElementById('hcSoTk') || {}).value || '';
    var ten = (document.getElementById('hcTenTk') || {}).value || '';
    if (f.tk_cu && (tk !== (f.so_tk || '') || ten !== (f.ten_tk || ''))) f.tk_cu = 0;
    f.so_tk = tk; f.ten_tk = ten;
  }
  document.querySelectorAll('[data-hccd]').forEach(function (x) {
    x.onclick = function () { hut(); f.che_do = x.getAttribute('data-hccd'); if (f.che_do === 'khac') f.so_tien = 0; go(scrHoanCoc, true); };
  });
  document.querySelectorAll('[data-hcly]').forEach(function (x) {
    x.onclick = function () {
      hut(); f.ly_do = x.getAttribute('data-hcly');
      if (f.ly_do !== 'tra_du') f.can_cu = '';
      else if (cd.hop_dong_du) f.can_cu = 'Hợp đồng ' + cd.hop_dong_du.ten + ' đã thu đủ ' + money(cd.hop_dong_du.da_thu) + ' đ';
      go(scrHoanCoc, true);
    };
  });
  document.getElementById('hcNh').onclick = async function () {
    hut();
    if (!HC_NH) {
      busy(true);
      try { HC_NH = await api('vagabond.hoan_coc.cac_ngan_hang', {}); busy(false); }
      catch (e) { busy(false); return baoTin(errMsg(e), 'Chưa tải được danh sách ngân hàng'); }
    }
    sheet('Ngân hàng nhận của khách', (HC_NH || []).map(function (x) { return { value: x, label: x }; }), f.ngan_hang,
      function (it) { f.ngan_hang = it && it.value; f.tk_cu = 0; go(scrHoanCoc, true); }, true); /* v903: sheet() trả cả dòng {value,label}, lấy value (lỗi "[object Object]" 18/12). */
  };
  var btGui = document.getElementById('hcGui');
  btGui.onclick = async function () {
    hut();
    if (!(f.so_tien > 0)) return toast('Nhập số tiền hoàn.');
    if (f.so_tien > cd.toi_da) return toast('Chỉ hoàn được tối đa ' + money(cd.toi_da) + ' đ.', 4000);
    if (!f.ly_do) return toast('Chọn vì sao hoàn.');
    if (f.ly_do === 'khac' && !String(f.dien_giai || '').trim()) return toast('Ghi rõ vì sao hoàn ở ô Diễn giải.');
    if (!f.ngan_hang) return toast('Chọn ngân hàng nhận của khách.');
    var soTk = String(f.so_tk || '').replace(/[^0-9]/g, '');
    if (soTk.length < 6 || soTk.length > 20) return toast('Số tài khoản nhận phải là 6 tới 20 chữ số.');
    if (!String(f.ten_tk || '').trim()) return toast('Nhập tên chủ tài khoản nhận.');
    if (!await xacNhan('Gửi yêu cầu hoàn ' + money(f.so_tien) + ' đ cho ' + (f.khach.ten || f.khach.ma) +
      ', chuyển trả từ TK cá nhân Giám đốc? Phần tiền này sẽ không trừ vào đơn mới được nữa.')) return;
    busy(true);
    try {
      var kq = await api('vagabond.hoan_coc.tao', {
        khach: f.khach.ma, so_tien: f.so_tien, ly_do: f.ly_do, dien_giai: f.dien_giai || '', can_cu: f.can_cu || '',
        ngan_hang: f.ngan_hang, so_tk: soTk, ten_tk: f.ten_tk, ma_lan: f.ma_lan,
      });
      busy(false);
      toast(kq && kq.trung ? 'Yêu cầu này đã gửi ở lần bấm trước, không gửi thêm.' : 'Đã gửi yêu cầu hoàn cọc, máy đã báo kế toán.', 4000);
      hcMo = kq.name; hcForm = null;
      go(scrPhieuHoanCoc, true);
    } catch (e) { busy(false); baoTin(errMsg(e), 'Chưa gửi yêu cầu'); }
  };
}

/* v1023 (kế toán báo 24/12/2026): đã hoàn cọc mà Sao kê quỹ tạm ứng vẫn bày các lệnh
   chuyển trả. Khối này cho kế toán chọn đúng các lệnh đó trên sao kê, một hoặc nhiều dòng,
   bằng chính màn Khớp SePay đang có. */
function hcKhoiSaoKe(d) {
  var ds = d.sao_ke || [], xong = d.trang_thai === 'Da ghi so';
  if (ds.length) {
    /* Nút trước, phần chỉ để đọc sau và thu gọn (điều 17): hai lệnh đầu, nội dung một dòng,
       còn lại nằm trong khối bấm mới mở. */
    var dong = function (g) {
      return '<div style="padding:9px 0;border-top:1px solid #f1f5f9"><div style="display:flex;justify-content:space-between;gap:8px;font-size:14px">' +
        '<span>' + h(posNgayVn(g.ngay)) + '</span><b>' + money(g.tien) + ' đ</b></div>' +
        '<div style="font-size:13px;color:#4b5563;overflow:hidden;text-overflow:ellipsis;white-space:nowrap">' + h(g.mo_ta || '(không có nội dung)') + '</div></div>';
    };
    return '<div class="sec">Sao kê đã nối · ' + ds.length + ' lệnh</div><div class="card" style="padding:11px 13px">' +
      (d.la_ke_toan ? '<button class="btn gh" id="hcBoNoi" style="margin:0 0 9px">Bỏ nối sao kê</button>' : '') +
      ds.slice(0, 2).map(dong).join('') +
      (ds.length > 2 ? '<details><summary style="min-height:44px;display:flex;align-items:center;font-size:13.5px;cursor:pointer">và ' + (ds.length - 2) +
        ' lệnh nữa, bấm để xem</summary>' + ds.slice(2).map(dong).join('') + '</details>' : '') + '</div>';
  }
  if (!d.la_ke_toan || (d.trang_thai !== 'Cho chuyen' && !xong)) return '';
  return '<div class="sec">' + (xong ? 'Sao kê' : 'Kế toán ghi sổ') + '</div><div class="card" style="padding:11px 13px;background:#fffbeb;border:1px solid #fde68a">' +
    '<div style="font-size:13.5px;color:#92400e;line-height:1.5"><b>Chưa nối sao kê.</b> ' + (xong
      ? 'Lệnh chuyển trả còn hiện ở Sao kê quỹ tạm ứng.'
      : 'Chọn đủ các lệnh đã chuyển, máy ghi sổ luôn.') + '</div>' +
    '<div style="font-size:13.5px;color:#4b5563;line-height:1.5;margin-top:4px">' + (d.tk_gd
      ? 'Tiền ra từ <b>' + h(d.tk_gd.nhan) + '</b>'
      : 'Lần đầu: bấm Nối sao kê, chọn tài khoản cá nhân Giám đốc đã chuyển tiền.') + '</div>' +
    '<button class="btn" id="hcNoi" style="margin:9px 0 0">🏦 Nối sao kê</button>' +
    (d.tk_gd ? '<button class="btn gh" id="hcDoiTk" style="margin:8px 0 0">Đổi tài khoản Giám đốc</button>' : '') + '</div>';
}
/* v1045: kế toán chọn TK ngân hàng cá nhân Giám đốc ngay trên phiếu, vì Cài đặt lõi chỉ quản trị
   mở được. Có đúng một tài khoản thì hỏi xác nhận luôn, khỏi bày danh sách. */
async function hcChonTkGd(d, xong) {
  busy(true);
  var ds;
  try { ds = await api('vagabond.hoan_coc.cac_tk_gd', {}) || []; busy(false); }
  catch (e) { busy(false); return baoTin(errMsg(e), 'Chưa đọc được tài khoản'); }
  if (!ds.length) return baoTin('Chưa có tài khoản cá nhân nào nối SePay. Nhờ quản trị mở Cài đặt, SePay: nhận giao dịch ngân hàng để nối tài khoản cá nhân Giám đốc.', 'Chưa có tài khoản để chọn');
  var chon = async function (t) {
    if (!await confirmSheet('Tài khoản cá nhân Giám đốc', 'Dùng ' + t.nhan + (t.ten ? ' (' + t.ten + ')' : '') +
      ' cho mọi phiếu hoàn cọc? Từ nay tiền ra từ tài khoản này đúng số tiền và mã phiếu thì máy tự ghi sổ hoàn cọc.', 'Dùng tài khoản này')) return;
    busy(true);
    try { d.tk_gd = await api('vagabond.hoan_coc.luu_tk_gd', { tk: t.ma }); busy(false); }
    catch (e) { busy(false); return baoTin(errMsg(e), 'Chưa lưu được tài khoản'); }
    return xong();
  };
  if (ds.length === 1 && !d.tk_gd) return chon(ds[0]);
  sheet('Tài khoản cá nhân Giám đốc', ds.map(function (t) { return { value: t.ma, label: t.nhan, phu: t.ten, icon: '🏦' }; }),
    d.tk_gd && d.tk_gd.ma, function (it) { return chon(ds.filter(function (t) { return t.ma === it.value; })[0]); }, ds.length > 7 ? 'tim' : false);
}

function hcChonSaoKe(d) {
  var xong = d.trang_thai === 'Da ghi so';
  return go(function () {
    return scrKhopSepay({ ma: d.name, api_doc: 'vagabond.hoan_coc.ung_vien_sao_ke', tham_so_doc: { ten: d.name }, chon: async function (dong, tien) {
      if (!await confirmSheet('Nối sao kê', 'Nối ' + JSON.parse(dong).length + ' dòng sao kê (' + money(tien) + ' đ) vào phiếu hoàn cọc của ' +
        (d.ten_khach || d.khach) + '? ' + (xong ? 'Phiếu đã ghi sổ rồi, máy không ghi thêm bút toán.' : 'Máy ghi sổ hoàn cọc luôn và báo Sales.'),
        xong ? 'Nối sao kê' : 'Nối và ghi sổ')) return;
      busy(true);
      var kq;
      try { kq = await api('vagabond.hoan_coc.noi_sao_ke', { ten: d.name, dong: dong }); busy(false); }
      catch (e) { busy(false); return baoTin(errMsg(e), 'Chưa nối được sao kê'); }
      if (kq && kq.loi) await baoTin(kq.loi, 'Đã nối sao kê, chưa ghi sổ');
      else toast(xong ? 'Đã nối sao kê.' : 'Đã nối sao kê và ghi sổ hoàn cọc.', 4000);
      hcMo = d.name;
      back();
    } }, { so_ngay: 45 });
  });
}

async function scrPhieuHoanCoc(khachSo) {
  if (khachSo && qvChan("SODU")) return;
  frame('Phiếu hoàn cọc', '<div class="emp"><div class="e1">⏳</div><div>Đang đọc phiếu...</div></div>');
  var conMan = vgbManNay(scrPhieuHoanCoc);
  var d;
  try { d = khachSo ? await api('vagabond.tra_truoc_khach.xem_hoan_coc', { khach: khachSo, ten: hcMo }) : await api('vagabond.hoan_coc.chi_tiet', { ten: hcMo }); }
  catch (e) {
    if (!conMan()) return;
    if (khachSo && qvLoi(e, 'SODU')) return;
    frame('Phiếu hoàn cọc', '<div class="emp"><div class="e1">⚠️</div><div>' + h(errMsg(e)) + '</div></div>');
    return;
  }
  if (!conMan()) return;
  var tt = d.trang_thai, daRa = tt === 'Da chuyen' || tt === 'Da ghi so', xong = tt === 'Da ghi so';
  var b = '<div class="card" style="padding:12px 13px;font-size:14px;line-height:1.5;color:#374151">' +
    '<div style="display:flex;justify-content:space-between;gap:8px"><b style="font-size:16px">' + h(d.ten_khach || d.khach) + '</b><b>' +
    money(d.so_tien) + ' đ</b></div><div style="font-size:13px;color:#4b5563">' + h(d.name) + ' · Hoàn cọc · từ TK cá nhân Giám đốc</div>' +
    '<div style="margin-top:6px;display:flex;flex-wrap:wrap;gap:6px">' + hcChip(tt) +
    (d.can_cu ? '<span style="font-size:13px;color:#374151;background:#f3f4f6;border-radius:999px;padding:3px 10px">Căn cứ: ' + h(d.can_cu) + '</span>' : '') +
    '</div><div style="font-size:13px;color:#4b5563;margin-top:6px">Lý do: ' + h(d.nhan_ly_do) + (d.dien_giai ? ', ' + h(d.dien_giai) : '') + '</div></div>';
  if (d.chi_doc) { frame('Phiếu hoàn cọc', b); return; }
  if (d.canh_bao) b += '<div class="card" style="padding:10px 12px;background:#fef2f2;border:1px solid #fecaca;color:#b3261e;font-size:13.5px;line-height:1.5">' + h(d.canh_bao) + '</div>';
  if (tt === 'Da huy') {
    b += '<div class="card" style="padding:11px 13px;font-size:14px;color:#374151">Đã huỷ yêu cầu: ' + h(d.ly_do_huy || '') + '. Phần tiền trở lại số dư của khách.</div>';
  } else {
    var buoc = function (trang, chu, phu) {
      return '<div style="display:flex;gap:10px;padding:9px 0;border-bottom:1px solid #f1f5f9"><div style="font-size:18px;line-height:1.2">' +
        (trang === 1 ? '✅' : (trang === 2 ? '⏳' : '⚪')) + '</div><div><div style="font-size:14.5px;font-weight:700">' + chu +
        '</div><div style="font-size:13px;color:#4b5563;line-height:1.45">' + phu + '</div></div></div>';
    };
    /* Phiếu đã ghi sổ mà chưa nối: việc còn lại duy nhất, để ngay đầu màn. */
    var noiTren = xong && !(d.sao_ke || []).length;
    if (noiTren) b += hcKhoiSaoKe(d);
    b += '<div class="sec">Đang tới đâu</div><div class="card" style="padding:6px 13px 10px">' +
      buoc(1, 'Sales gửi yêu cầu', h(posNgayVn(d.ngay)) + ' · máy kiểm số dư còn đủ, khoá phần tiền này lại') +
      buoc(daRa ? 1 : 2, 'Chuyển tiền cho khách', 'Người giữ TK cá nhân Giám đốc chuyển, nội dung: <b>' + h(d.noi_dung_ck) + '</b>') +
      buoc(daRa ? 1 : 0, 'Máy thấy tiền ra', (d.sao_ke || []).length ? 'Đã nối ' + d.sao_ke.length + ' dòng sao kê, đủ ' + money(d.so_tien) + ' đ'
        : (xong ? 'Kế toán đính ảnh chuyển khoản, chưa nối sao kê' : 'Một lệnh đúng số tiền, có mã phiếu thì máy tự thấy. Chuyển nhiều lệnh hay thiếu mã thì kế toán bấm Nối sao kê.')) +
      buoc(xong ? 1 : (tt === 'Da chuyen' ? 2 : 0), 'Ghi sổ và báo Sales', xong
        ? 'Bút toán ' + h(d.phieu_ghi_so) + ' lúc ' + h(d.ngay_ghi_so) + ': Nợ 131 khách / Có phải thu Giám đốc'
        : 'Máy ghi Nợ 131 khách / Có phải thu Giám đốc, báo Sales') + '</div>';
    b += '<div class="sec">Tài khoản nhận của khách</div><div class="card" style="padding:11px 13px;font-size:14px;line-height:1.6;color:#374151">' +
      h(d.ngan_hang) + '<br><b>' + h(d.so_tk) + '</b><br>' + h(d.ten_tk) +
      '<button class="btn gh" id="hcChep" style="margin:8px 0 0">📋 Chép số tài khoản và nội dung</button></div>';
    if (tt === 'Cho chuyen') {
      b += '<div class="card" style="padding:11px 13px;display:grid;gap:8px">' +
        '<button class="btn gh" id="hcDo" style="margin:0">🔍 Dò lại sao kê</button>' +
        '<button class="btn gh" id="hcHuy" style="margin:0;color:#b3261e">Huỷ yêu cầu</button></div>';
    }
    if (!noiTren) b += hcKhoiSaoKe(d);
    if (d.la_ke_toan && (tt === 'Cho chuyen' || tt === 'Da chuyen')) {
      b += '<div class="sec">' + (tt === 'Cho chuyen' ? 'Chưa có sao kê thì đính ảnh' : 'Kế toán ghi sổ') + '</div><div class="card" style="padding:11px 13px;display:grid;gap:8px">' +
        (tt === 'Cho chuyen' ? '<div style="font-size:13px;color:#4b5563;line-height:1.5">Ảnh có số tiền, tài khoản nhận. Sao kê về thì nối sau.' + (d.so_anh ? ' Phiếu đã có ' + d.so_anh + ' ảnh.' : '') + '</div>' +
          '<label class="tin" style="margin:0;display:flex;align-items:center;gap:9px;cursor:pointer;min-height:44px">' +
          '<input type="file" accept="image/*" id="hcAnh" multiple style="display:none"><span style="font-size:19px">📷</span>' +
          '<span style="font-size:13px;color:#475467">' + (hcAnh.length ? 'Đã chọn ' + hcAnh.length + ' ảnh' : 'Đính ảnh chuyển khoản') + '</span></label>' : '') +
        '<button class="btn' + (tt === 'Cho chuyen' ? ' gh' : '') + '" id="hcGhiSo" style="margin:0">✅ Đã chuyển, ghi sổ</button></div>';
    }
  }
  frame('Phiếu hoàn cọc', b);
  var chep = document.getElementById('hcChep');
  if (chep) chep.onclick = function () {
    var t = d.ngan_hang + '\n' + d.so_tk + '\n' + d.ten_tk + '\n' + money(d.so_tien) + '\n' + d.noi_dung_ck;
    try { navigator.clipboard.writeText(t).then(function () { toast('Đã chép.'); }, function () { baoTin(t, 'Chép tay'); }); }
    catch (e) { baoTin(t, 'Chép tay'); }
  };
  var bDo = document.getElementById('hcDo');
  if (bDo) bDo.onclick = async function () {
    busy(true);
    try {
      var r = await api('vagabond.hoan_coc.do_tien_ra', { ten: d.name });
      busy(false);
      toast(r && r.trang_thai === 'Cho chuyen' ? 'Chưa thấy dòng tiền ra có mã phiếu.' : 'Đã thấy tiền ra.', 4000);
    } catch (e) { busy(false); return baoTin(errMsg(e), 'Chưa dò được'); }
    go(scrPhieuHoanCoc, true);
  };
  var bNoi = document.getElementById('hcNoi');
  if (bNoi) bNoi.onclick = function () {
    return d.tk_gd ? hcChonSaoKe(d) : hcChonTkGd(d, function () { return hcChonSaoKe(d); });
  };
  var bDoi = document.getElementById('hcDoiTk');
  if (bDoi) bDoi.onclick = function () { return hcChonTkGd(d, function () { toast('Đã đổi tài khoản.'); return go(scrPhieuHoanCoc, true); }); };
  var bBo = document.getElementById('hcBoNoi');
  if (bBo) bBo.onclick = async function () {
    if (!await confirmSheet('Bỏ nối sao kê', 'Trả các dòng này về sao kê để chọn lại? Chúng sẽ hiện lại ở Sao kê quỹ tạm ứng.' +
      (xong ? ' Bút toán hoàn cọc giữ nguyên.' : ''), 'Bỏ nối', true)) return;
    busy(true);
    try { await api('vagabond.hoan_coc.bo_noi_sao_ke', { ten: d.name }); busy(false); toast('Đã bỏ nối sao kê.'); }
    catch (e) { busy(false); return baoTin(errMsg(e), 'Chưa bỏ nối được'); }
    go(scrPhieuHoanCoc, true);
  };
  var bHuy = document.getElementById('hcHuy');
  if (bHuy) bHuy.onclick = async function () {
    var ly = await hoiChu('Huỷ yêu cầu hoàn cọc', 'Vì sao huỷ? Phần tiền sẽ trở lại số dư của khách.', '', { nut: 'Huỷ yêu cầu' });
    if (!ly || !String(ly).trim()) return;
    busy(true);
    try { await api('vagabond.hoan_coc.huy', { ten: d.name, ly_do_huy: ly }); busy(false); toast('Đã huỷ yêu cầu.'); }
    catch (e) { busy(false); return baoTin(errMsg(e), 'Chưa huỷ được'); }
    go(scrPhieuHoanCoc, true);
  };
  var oa = document.getElementById('hcAnh');
  if (oa) oa.onchange = function () {
    var cac = Array.prototype.slice.call(oa.files || []);
    if (!cac.length) return;
    hcAnh = [];
    var con = cac.length;
    cac.forEach(function (fi) {
      var fr = new FileReader();
      fr.onload = function () { hcAnh.push({ ten: fi.name, noi_dung: String(fr.result || '') }); if (!--con) go(scrPhieuHoanCoc, true); };
      fr.onerror = function () { if (!--con) go(scrPhieuHoanCoc, true); };
      fr.readAsDataURL(fi);
    });
  };
  var bGs = document.getElementById('hcGhiSo');
  if (bGs) bGs.onclick = async function () {
    if (tt === 'Cho chuyen' && !hcAnh.length && !d.so_anh) return toast('Đính ảnh chuyển khoản từ TK cá nhân Giám đốc trước.', 4000);
    if (!await xacNhan('Ghi sổ hoàn cọc ' + money(d.so_tien) + ' đ cho ' + (d.ten_khach || d.khach) +
      '? Chỉ ghi khi tiền đã đi từ TK cá nhân Giám đốc.')) return;
    busy(true);
    try {
      await api('vagabond.hoan_coc.ghi_so', { ten: d.name, anh: hcAnh.length ? JSON.stringify(hcAnh) : '' });
      busy(false); hcAnh = []; toast('Đã ghi sổ hoàn cọc, máy đã báo Sales.', 4000);
    } catch (e) { busy(false); return baoTin(errMsg(e), 'Chưa ghi sổ được'); }
    go(scrPhieuHoanCoc, true);
  };
}

/* ---- Màn 4: khối Số dư trả trước trên đơn (Bill quầy, Doanh thu Sales) ----

   Chọn chip "Số dư trả trước" thì khối này mở: khách nào, còn bao nhiêu,
   trừ đơn này bao nhiêu. Thiếu thì chọn phương thức trả phần còn lại, máy
   tự chia. Lưu qua MỘT cửa máy chủ (tra_truoc_khach.ap_dung). */
var sdtDon = {};

async function sdtKhoiDon(px, d, dsPt, sauLuu) {
  var o = document.getElementById(px + 'SoDu');
  if (!o) return;
  var st = sdtDon[px + d.name];
  if (!st) {
    var c = String(d.customer || '');
    st = { khach: (c && c.indexOf('Khách lẻ') !== 0 && c !== 'Khách bán lẻ') ? { ma: c, ten: d.customer_name || c } : null,
      ptCon: '', mtc: '' };
    sdtDon[px + d.name] = st;
  }
  var s = null;
  if (st.khach) {
    o.innerHTML = '<div class="card" style="padding:12px 13px;font-size:12.5px;color:#98a2b3">Đang đọc số dư...</div>';
    try { s = await api('vagabond.tra_truoc_khach.so_du', { khach: st.khach.ma, si: d.name }); }
    catch (e) { o.innerHTML = '<div class="card" style="padding:12px 13px;color:#b3261e">' + h(errMsg(e)) + '</div>'; return; }
  }
  var tong = Number(d.grand_total || 0);
  var co = s ? Number(s.kha_dung_tam || 0) : 0;
  var tru = Math.min(tong, co), con = tong - tru;
  var khac = (dsPt || []).filter(function (p) { return ['Số dư trả trước', 'Hàng tặng', 'Công nợ'].indexOf(p) < 0; });
  var html = '<div class="card" style="padding:12px 13px;display:grid;gap:9px;margin-top:10px">' +
    '<div style="font-size:13px;font-weight:700">💳 Trừ vào số dư trả trước</div>' +
    '<button class="btn gh" data-sdtkh style="margin:0;text-align:left">' +
    (st.khach ? '👤 ' + h(st.khach.ten) + ' (bấm để đổi khách)' : '🔍 Chọn khách đã nạp tiền') + '</button>';
  if (st.khach && s) {
    html += '<div style="padding:9px 11px;background:#f0fdfa;border:1px solid #99f6e4;border-radius:9px;font-size:13px;line-height:1.6">' +
      'Số dư ' + h(st.khach.ten) + ': <b>' + money(co) + ' đ</b>' +
      (s.cho_ghi_so ? ' <span style="color:#92400e">(có ' + money(s.cho_ghi_so) + ' đ chờ kế toán ghi sổ)</span>' : '') +
      '<br>Trừ đơn này <b>' + money(tru) + ' đ</b>, còn lại ' + money(co - tru) + ' đ.</div>';
    if (co <= 0) {
      html += '<div style="font-size:12.5px;color:#b3261e">Khách này chưa còn số dư nào. Nạp tiền ở màn Số dư trả trước của khách, ' +
        'hoặc chọn phương thức khác.</div>';
    } else if (con > 0) {
      html += '<div style="font-size:13px;font-weight:700">Phần còn lại ' + money(con) + ' đ trả bằng <b style="color:#b3261e">*</b></div>' +
        '<div style="display:flex;flex-wrap:wrap;gap:6px">' + khac.map(function (p) {
          var on = p === st.ptCon;
          return '<button type="button" data-sdtpc="' + h(p) + '" style="min-height:40px;padding:7px 11px;border-radius:10px;' +
            'font-size:13px;cursor:pointer;border:1.5px solid ' + (on ? '#0d9488;background:#f0fdfa;color:#0f766e;font-weight:700' :
            '#e4e7eb;background:#fff;color:#344054') + '">' + h(p) + '</button>';
        }).join('') + '</div>' +
        '<input class="tin" id="' + px + 'SdtMtc" style="margin:0" placeholder="Mã tham chiếu của phần còn lại (nếu có)" value="' +
        h(st.mtc || '') + '">';
    }
    if (co > 0) {
      html += '<div style="font-size:12px;color:#7b8794;line-height:1.5">Trừ số dư thật khi đơn ghi sổ. Đơn huỷ thì tiền giữ chỗ trả lại số dư.</div>' +
        '<button class="btn" data-sdtluu style="margin:0">💳 Lưu: trừ số dư cho đơn này</button>';
    }
  }
  html += '</div>';
  o.innerHTML = html;
  o.onclick = async function (ev) {
    if (ev.target.closest('[data-sdtkh]')) {
      return sheetTimKhach('Chọn khách đã nạp tiền', function (x) {
        st.khach = { ma: x.name, ten: x.customer_name || x.name };
        sdtKhoiDon(px, d, dsPt, sauLuu);
      });
    }
    var t = ev.target.closest('[data-sdtpc]');
    if (t) {
      var om = document.getElementById(px + 'SdtMtc');
      st.mtc = om ? om.value : st.mtc;
      st.ptCon = t.getAttribute('data-sdtpc');
      return sdtKhoiDon(px, d, dsPt, sauLuu);
    }
    if (ev.target.closest('[data-sdtluu]')) {
      var om2 = document.getElementById(px + 'SdtMtc');
      st.mtc = om2 ? om2.value : st.mtc;
      if (con > 0 && !st.ptCon) return toast('Chọn phương thức trả phần còn lại ' + money(con) + ' đ.', 4000);
      if (con > 0) {
        var xn = await nhamHoi({ pt: st.ptCon, ma: st.mtc || '', name: d.name, dong: JSON.stringify([{ pt: 'Số dư trả trước', so_tien: tru }, { pt: st.ptCon, so_tien: con }]) },
          function (y) { return !y.nguon && dsPt.indexOf(y.pt) >= 0; });
        if (xn.k === 'sua') return;
        if (xn.k === 'doi') {
          st.ptCon = xn.doi.pt;
          if (posLaCk(st.ptCon)) st.mtc = '';
          toast('Đã đổi sang ' + st.ptCon + '. Kiểm lại rồi lưu.', 4000);
          return sdtKhoiDon(px, d, dsPt, sauLuu);
        }
      }
      busy(true);
      try {
        await api('vagabond.tra_truoc_khach.ap_dung', {
          si_name: d.name, khach: st.khach.ma, pt_con_lai: con > 0 ? st.ptCon : '', ma_tham_chieu: st.mtc || '',
        });
        busy(false);
        delete sdtDon[px + d.name];
        toast('Đã lưu: đơn trừ ' + money(tru) + ' đ vào số dư trả trước.', 4000);
        if (sauLuu) sauLuu();
      } catch (e) { busy(false); baoTin(errMsg(e), 'Chưa áp số dư trả trước'); }
    }
  };
}
