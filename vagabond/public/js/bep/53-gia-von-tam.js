/* ===================================================================
   GIÁ VỐN TẠM TÍNH (Issue #482, anh Việt 16/10/2026)

   Cho kế toán giá thành (Khải) xem giá vốn nguyên liệu của từng bánh bán
   ra, cộng dồn qua từng lớp bán thành phẩm theo giá kho hôm nay, so với giá
   bán, và giá bán đề xuất theo HỆ SỐ mục tiêu của nhóm (giá bán gấp mấy lần
   giá vốn, anh Việt 16/10 tối: tiệm đọc theo "lãi số lần", phần trăm giá vốn
   chỉ hiện kèm). Bấm Chốt thì máy chủ lưu vào bảng giá riêng "Giá vốn tạm
   tính".

   Tab "Món thử (R&D)": phiếu tính giá thử cho món chưa bán. Nhập nguyên liệu
   tạm (mã có sẵn hoặc NVL mới kèm giá tay), máy chủ tính bằng đúng phép cộng
   dồn của món đang bán. Không tạo mã hàng, không tạo công thức.

   Màn chỉ ĐỌC, trừ các việc ghi đều qua máy chủ: lưu hệ số mục tiêu, chốt
   bảng giá, lưu và xoá phiếu thử. Không đụng công thức, tồn kho hay sổ sách.
   Mọi con số (giá vốn, trạng thái, giá đề xuất, quyền) do máy chủ tính; màn
   chỉ lọc và bày ra (vagabond/gia_von_tam.py).
   =================================================================== */

var GVT = { kq: null, nhom: '', tt: '', tim: '', moCct: false, tab: 'ban', thu: null, p: null, pk: null, hen: null,
  /* Codex #486: số lượt để bỏ kết quả về trễ (tính thử, tải danh sách). */
  lan: 0, lanDs: 0, thuQ: '', henQ: null,
  /* Codex #486 v7: ba hàng chip của danh sách phiếu thử (trạng thái, nhóm, khoảng ngày lập). */
  thuTt: '', thuNhom: '', thuKh: '',
  /* Codex #486 v3: câu lỗi của lần tính thử gần nhất (mẻ ra sai, máy chủ từ chối). */
  loiTinh: null };

var GVT_TT = {
  vuot_gia_ban: { nhan: 'Vượt giá bán', mau: '#b3261e', nen: '#fef2f2' },
  thieu_gia: { nhan: 'Thiếu giá NVL', mau: '#b45309', nen: '#fffbeb' },
  vong: { nhan: 'Công thức vòng', mau: '#b3261e', nen: '#fef2f2' },
  duoi_muc_tieu: { nhan: 'Dưới mục tiêu', mau: '#b45309', nen: '#fffbeb' }
};
/* Codex #483 vong 3: co ca 'vong' de loc rieng duoc mon cong thuc vong. Chip
   chi hien khi co mon o trang thai do (xem gvtVe). */
var GVT_CHIP_TT = ['vuot_gia_ban', 'vong', 'thieu_gia', 'duoi_muc_tieu'];
var GVT_TIEU_DE = 'Giá vốn tạm tính';
var GVT_TIEU_DE_THU = 'Phiếu tính giá thử';
/* Phiếu thử có nguyên liệu mà công thức trỏ vòng: giá tay không thay được
   (Codex #486 v10, v11), chỉ đường sửa công thức. MỘT câu cho thẻ và màn phiếu. */
var GVT_CAU_VONG = 'Công thức của một bán thành phẩm trong phiếu trỏ vòng vào chính nó nên chưa tính được. Sửa công thức đó trên Desk; giá tay không thay được.';

function gvtPhanTram(x) { return x == null ? '' : String(x).replace('.', ',') + '%'; }
function gvtHeSo(x) { return x == null ? '' : 'x' + String(x).replace('.', ','); }

function gvtNgay(s) {
  var m = /^(\d{4})-(\d{2})-(\d{2})/.exec(String(s || ''));
  return m ? m[3] + '/' + m[2] : String(s || '');
}

/* Danh sách đang lọc. Thứ tự đã do máy chủ xếp (cần xử lên trước). */
function gvtLoc() {
  var kq = GVT.kq || {};
  return (kq.dong || []).filter(function (d) {
    if (!locKhop(GVT.nhom, d.nhom) || !locKhop(GVT.tt, d.trang_thai)) return false;
    return vgbKhop([d.ten, d.ma], GVT.tim);
  });
}

/* Chip trạng thái có chữ trên MỌI thẻ (Codex #483 vòng 2, AGENTS 2b điều 3):
   xanh đạt, vàng cần xem, đỏ cần xử, xám chưa đủ dữ liệu. */
var GVT_CHIP = {
  dat: ['Đạt mục tiêu', '#047857', '#ecfdf5'],
  duoi_muc_tieu: ['Dưới mục tiêu', '#b45309', '#fffbeb'],
  vuot_gia_ban: ['Vượt giá bán', '#b3261e', '#fef2f2'],
  thieu_gia: ['Thiếu giá NVL', '#b45309', '#fffbeb'],
  vong: ['Công thức vòng', '#b3261e', '#fef2f2'],
  chua_gia_ban: ['Chưa có giá bán', '#6b7280', '#f3f4f6'],
  chua_dat_muc_tieu: ['Chưa đặt mục tiêu', '#6b7280', '#f3f4f6'],
  chua_nguyen_lieu: ['Chưa có nguyên liệu', '#6b7280', '#f3f4f6']
};
function gvtChipTrangThai(d) {
  var c = GVT_CHIP[d.trang_thai] || [d.trang_thai, '#6b7280', '#f3f4f6'];
  return '<span class="gvt-c" data-gvttt="' + h(d.trang_thai) + '" style="color:' + c[1] + ';background:' + c[2] + '">' + h(c[0]) + '</span>';
}

/* Giao diện thẻ kiểu chip (anh Việt 17/10/2026: "nhìn kiểu chip ấy, hiện tại
   không đẹp như các phân hệ khác"). Một bộ lớp `gvt-*` dùng chung cho thẻ
   món đang bán, thẻ phiếu thử và ô kết quả, nạp MỘT lần. Trên điện thoại
   390px: tên và chip đứng cạnh ảnh, ba ô số trải hết bề ngang thẻ để số
   tiền bảy chữ số không bị cắt. */
function gvtCss() {
  if (typeof document === 'undefined' || !document.head || !document.createElement) return;
  if (document.getElementById && document.getElementById('gvtCss')) return;
  var st = document.createElement('style');
  st.id = 'gvtCss';
  st.textContent =
    '.gvt-the{padding:14px;border-bottom:1px solid #f0f2f6;background:#fff;cursor:pointer;-webkit-tap-highlight-color:transparent}' +
    '.gvt-the:last-child{border-bottom:0}' +
    '.gvt-the:active{background:#f8fafc}' +
    '.gvt-dau{display:flex;gap:12px;align-items:flex-start}' +
    '.gvt-dau .imm{flex:none}' +
    '.gvt-th{flex:1;min-width:0}' +
    '.gvt-ten{overflow-wrap:anywhere;font-size:15.5px;font-weight:700;color:#101828;line-height:1.3;overflow:hidden;' +
    'display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical}' +
    '.gvt-chips{display:flex;flex-wrap:wrap;gap:6px;margin-top:7px}' +
    '.gvt-c{display:inline-flex;align-items:center;font-size:13px;font-weight:700;border-radius:999px;' +
    'padding:3px 10px;white-space:nowrap;line-height:1.4;color:#475467;background:#f2f4f7}' +
    '.gvt-c b{font-weight:800;margin-right:3px}' +
    '.gvt-so{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:6px;margin-top:10px}' +
    '.gvt-o{background:#f8fafc;border-radius:10px;padding:7px 8px;min-width:0}' +
    '.gvt-o .l{font-size:13px;color:#667085;font-weight:600;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}' +
    '.gvt-o .v{font-size:15px;font-weight:800;color:#101828;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;margin-top:1px}' +
    '.gvt-o .v.nhat{font-size:13px;font-weight:600;color:#98a2b3;white-space:normal;line-height:1.3}' +
    '.gvt-o.dx{background:#ecfdf5}.gvt-o.dx .v{color:#047857}' +
    '.gvt-o.do{background:#fef2f2}.gvt-o.do .v{color:#b3261e}' +
    '.gvt-ghi{overflow-wrap:anywhere;font-size:13px;line-height:1.5;margin-top:8px}' +
    '.gvt-nhom{display:flex;align-items:center;gap:8px;margin:14px 2px 8px}' +
    '.gvt-nhom .n{font-size:13px;font-weight:700;color:#8a8f9c;text-transform:uppercase;letter-spacing:.4px;flex:1;min-width:0}';
  document.head.appendChild(st);
}

/* Giá vốn đã đủ để tin chưa. Thiếu giá, vòng hay chưa có nguyên liệu thì máy
   chủ vẫn có thể trả he_so tính trên giá vốn THIẾU (Codex #486 v6): MỘT chỗ
   quyết cho thẻ món bán, thẻ phiếu thử và khối kết quả trong phiếu. */
function gvtTinhDuoc(d) {
  return d.trang_thai !== 'thieu_gia' && d.trang_thai !== 'vong' && d.trang_thai !== 'chua_nguyen_lieu';
}

/* Chip hệ số: "Hệ số x6,1 · vốn 16,5%". Màu theo trạng thái: xanh đạt, vàng
   dưới mục tiêu, đỏ vượt giá bán, xanh dương khi chưa có mục tiêu. Giá vốn
   chưa đủ thì không có chip, hệ số trên giá vốn thiếu là con số sai. */
function gvtChipHeSo(d) {
  if (d.he_so == null || !gvtTinhDuoc(d)) return '';
  var mau = { dat: ['#047857', '#ecfdf5'], duoi_muc_tieu: ['#b45309', '#fffbeb'], vuot_gia_ban: ['#b3261e', '#fef2f2'] }[d.trang_thai] ||
    ['#0b7c93', '#ecfeff'];
  return '<span class="gvt-c" data-gvths style="color:' + mau[0] + ';background:' + mau[1] + '"><b>' + gvtHeSo(d.he_so) + '</b>' +
    (d.ty_le != null ? '· vốn ' + gvtPhanTram(d.ty_le) : '') + '</span>';
}

/* Một ô số trong dải ba ô. `nhat`: chưa có số, chữ xám. */
function gvtO(nhan, giaTri, lop, nhat) {
  return '<div class="gvt-o' + (lop ? ' ' + lop : '') + '"><div class="l">' + h(nhan) + '</div>' +
    '<div class="v' + (nhat ? ' nhat' : '') + '">' + h(giaTri) + '</div></div>';
}

function gvtThe(d) {
  var tinhDuoc = gvtTinhDuoc(d);
  var oDx;
  if (!tinhDuoc) oDx = gvtO('Đề xuất', 'Chưa tính', '', 1);
  else if (d.gia_de_xuat) oDx = gvtO('Đề xuất ' + gvtHeSo(d.he_so_muc_tieu), money(d.gia_de_xuat) + 'đ', 'dx');
  else if (!d.gia_ban) oDx = gvtO('Đề xuất', 'Chưa có giá bán', '', 1);
  else oDx = gvtO('Đề xuất', 'Chưa đặt hệ số', '', 1);
  var co = '';
  if (d.trang_thai === 'thieu_gia') {
    var ten = (d.thieu_ten || []).slice(0, 2);
    var con = (d.thieu_so || 0) - ten.length;
    co = 'Thiếu giá ' + d.thieu_so + ' nguyên liệu: ' + ten.join(', ') + (con > 0 ? ' và ' + con + ' nữa' : '');
  } else if (d.trang_thai === 'vuot_gia_ban') {
    co = 'Giá vốn vượt giá bán. Xem lại đơn vị trong công thức.';
  } else if (d.trang_thai === 'vong') {
    co = 'Công thức trỏ vòng vào chính nó, chưa tính được.';
  }
  var tt = GVT_TT[d.trang_thai];
  var chot = d.lan_truoc ? '<span class="gvt-c" data-gvtchot>Chốt ' + gvtNgay(d.lan_truoc.ngay) + ': ' + money(d.lan_truoc.gia) + 'đ (' +
    (d.lan_truoc.chenh_pct > 0 ? '+' : '') + gvtPhanTram(d.lan_truoc.chenh_pct) + ')</span>' : '';
  return '<div class="gvt-the" data-gvtm="' + h(d.ma) + '">' +
    '<div class="gvt-dau">' + anhMon(d.anh) + '<div class="gvt-th">' +
      '<div class="gvt-ten">' + h(d.ten) + '</div>' +
      '<div class="gvt-chips">' + gvtChipTrangThai(d) + gvtChipHeSo(d) + chot + '</div>' +
    '</div></div>' +
    '<div class="gvt-so">' +
      gvtO('Giá vốn', money(d.gia_von) + 'đ', d.trang_thai === 'vuot_gia_ban' ? 'do' : '') +
      (d.gia_ban ? gvtO('Giá bán', money(d.gia_ban) + 'đ') : gvtO('Giá bán', 'Chưa có', '', 1)) +
      oDx +
    '</div>' +
    (co ? '<div class="gvt-ghi" data-gvtco style="color:' + (tt ? tt.mau : '#b45309') + '">' + h(co) + '</div>' : '') +
  '</div>';
}

/* Đầu mỗi nhóm: tên nhóm và chip hệ số mục tiêu của nhóm. */
function gvtDauNhom(ten, heSo) {
  return '<div class="gvt-nhom"><div class="n">' + h(ten) + '</div>' +
    (heSo ? '<span class="gvt-c" style="color:#0f766e;background:#ccfbf1">Mục tiêu <b style="margin:0 0 0 3px">' + gvtHeSo(heSo) + '</b></span>'
      : '<span class="gvt-c">Chưa đặt mục tiêu</span>') + '</div>';
}

function gvtVeDs() {
  var kq = GVT.kq || {};
  var ds = gvtLoc();
  var html = '';
  if (!ds.length) {
    html = '<div class="card"><div class="emp" style="padding:24px"><div class="e1">🍰</div>' +
      '<div>Không có bánh nào khớp. Bỏ bớt bộ lọc hoặc đổi từ khoá.</div>' +
      '<button class="btn gh" data-gvtbo style="margin-top:12px">Bỏ lọc</button></div></div>';
  } else {
    (kq.nhom || []).forEach(function (n) {
      var cua = ds.filter(function (d) { return d.nhom === n.ten; });
      if (!cua.length) return;
      html += gvtDauNhom(n.ten, n.he_so_muc_tieu) + '<div class="card">' + cua.map(gvtThe).join('') + '</div>';
    });
  }
  /* Codex #483 vong 3: mon co nhieu cong thuc dang chay ma chua chon ban mac
     dinh thi may chu KHONG doan, man noi ro ten va cach sua. */
  var nct = kq.nhieu_cong_thuc || {};
  if (nct.so) {
    html += '<div class="card" data-gvtnct style="padding:12px 14px">' +
      '<div style="font-size:13.5px;color:#b45309">' + nct.so + ' món có nhiều công thức nhưng chưa chọn công thức mặc định nên chưa tính. ' +
      'Mở công thức đúng trên Desk, tích Mặc định rồi tính lại.</div>' +
      '<div style="font-size:13px;color:#6b7280;margin-top:8px;line-height:1.6">' +
      (nct.ten || []).map(h).join(', ') + (nct.so > (nct.ten || []).length ? ' và ' + (nct.so - nct.ten.length) + ' nữa' : '') +
      '</div></div>';
  }
  var cct = kq.chua_cong_thuc || {};
  if (cct.so) {
    html += '<div class="card" data-gvtcct style="padding:12px 14px;cursor:pointer">' +
      '<div style="font-size:13.5px;color:#4b5563">' + cct.so + ' món chưa có công thức nên chưa tính được. ' +
      (GVT.moCct ? 'Bấm để thu gọn.' : 'Bấm để xem.') + ' Món mới đang thử thì dùng tab Món thử (R&D).</div>' +
      (GVT.moCct ? '<div data-gvtcctds style="font-size:13px;color:#6b7280;margin-top:8px;line-height:1.6">' +
        (cct.ten || []).map(h).join(', ') + (cct.so > (cct.ten || []).length ? ' và ' + (cct.so - cct.ten.length) + ' nữa' : '') +
        '</div>' : '') + '</div>';
  }
  return html;
}

/* Hai tab: Món đang bán, Món thử (R&D). */
function gvtTab() {
  return '<div style="display:flex;gap:7px;margin-bottom:10px">' +
    posChipNut('data-gvttab="ban"', 'Món đang bán', GVT.tab === 'ban') +
    posChipNut('data-gvttab="thu"', 'Món thử (R&D)', GVT.tab === 'thu') + '</div>';
}

function gvtVe() {
  gvtCss();
  if (GVT.tab === 'thu') return gvtVeThu();
  var kq = GVT.kq || {};
  var dong = kq.dong || [];
  var html = gvtTab() + '<div class="card" style="padding:12px 14px"><div style="font-size:13.5px;color:#4b5563;line-height:1.55">' +
    'Tiền nguyên liệu theo công thức đang dùng, tính dồn qua bán thành phẩm, theo giá kho hôm nay. ' +
    'x5 nghĩa là giá bán gấp 5 lần giá vốn; "vốn 20%" là giá vốn trên giá bán. ' +
    'Chưa gồm bao bì, công, hao hụt. Chỉ để định giá, không đổi sổ sách.</div>' +
    '<div style="font-size:13px;color:#9ca3af;margin-top:6px">Tính lúc ' + h(kq.cap_nhat_luc || '') + '</div>' +
    '<input class="tin" type="search" id="gvtQ" placeholder="Tìm tên hoặc mã bánh" value="' + h(GVT.tim) + '" style="margin:10px 0 0;text-align:left;font-size:15px;font-weight:400;padding:0 14px"></div>';

  var chipNhom = posChipNut('data-gvtn=""', 'Tất cả ' + dong.length, !GVT.nhom);
  (kq.nhom || []).forEach(function (n) {
    if (!n.so_mon) return;
    chipNhom += posChipNut('data-gvtn="' + h(n.ten) + '" title="' + h(n.ten) + '"', h(n.nhan) + ' <span>' + n.so_mon + '</span>', GVT.nhom === n.ten);
  });
  var chipTt = '';
  GVT_CHIP_TT.forEach(function (t) {
    var so = dong.filter(function (d) { return d.trang_thai === t; }).length;
    if (!so && locTri(GVT.tt).ds.indexOf(t) < 0) return;
    chipTt += posChipNut('data-gvtt="' + t + '"', GVT_TT[t].nhan + ' <span>' + so + '</span>', GVT.tt === t, false, GVT_TT[t].mau);
  });
  html += locGonThe([{ ten: 'Trạng thái', chon: 1, tap: GVT.tt || '', html: chipTt ? kmHangChip(chipTt) : '' }, { ten: 'Nhóm', tap: GVT.nhom || '', html: kmHangChip(chipNhom) }]);
  if (kq.sua_duoc) html += '<button class="btn gh" data-gvthso style="margin:0 0 10px">Hệ số mục tiêu</button>';
  html += '<div id="gvtDs">' + gvtVeDs() + '</div>';

  var b = frame(GVT_TIEU_DE, html, kq.sua_duoc ? { footer: '<button class="btn" id="gvtChot">Chốt vào bảng Giá vốn tạm tính</button>' } : {});
  var q = document.getElementById('gvtQ');
  if (q) q.oninput = function () {
    GVT.tim = q.value;
    var ds = document.getElementById('gvtDs');
    if (ds) ds.innerHTML = gvtVeDs();
  };
  b.onclick = function (e) {
    var t = e.target;
    var el;
    if ((el = t.closest('[data-gvttab]'))) return gvtDoiTab(el.getAttribute('data-gvttab'));
    if ((el = t.closest('[data-gvtn]'))) { GVT.nhom = el.getAttribute('data-gvtn') || ''; return gvtVe(); }
    if ((el = t.closest('[data-gvtt]'))) { var k = el.getAttribute('data-gvtt'); GVT.tt = GVT.tt === k ? '' : k; return gvtVe(); }
    if (t.closest('[data-gvtbo]')) { GVT.nhom = ''; GVT.tt = ''; GVT.tim = ''; return gvtVe(); }
    if (t.closest('[data-gvtcct]')) { GVT.moCct = !GVT.moCct; return gvtVe(); }
    if (t.closest('[data-gvthso]')) return gvtSuaHeSo();
    if ((el = t.closest('[data-gvtm]'))) return gvtChiTiet(el.getAttribute('data-gvtm'), null, []);
  };
  var c = document.getElementById('gvtChot');
  if (c) c.onclick = gvtChot;
  return b;
}

function gvtLoi(e) {
  var m = (e && e.message) || '';
  var cau = /quyền/i.test(m) ? m : 'Không tải được giá vốn. Kiểm mạng rồi bấm Thử lại.';
  var b = frame(GVT_TIEU_DE, '<div class="emp"><div class="e1">⚠️</div><div>' + h(cau) + '</div>' +
    '<button class="btn" data-gvtlai style="margin-top:12px">Thử lại</button></div>');
  b.onclick = function (ev) { if (ev.target.closest('[data-gvtlai]')) scrGiaVonTam(); };
}

async function scrGiaVonTam() {
  if (GVT.rd) { GVT.rd = null; gvtXoaLoc(); }
  if (GVT.tab === 'thu') return gvtTaiThu();
  frame(GVT_TIEU_DE, '<div class="emp"><div class="e1">⏳</div><div>Đang tính giá vốn...</div></div>');
  try { GVT.kq = await api('vagabond.gia_von_tam.tinh', {}); }
  catch (e) { GVT.kq = null; return gvtLoi(e); }
  gvtVe();
}

/* Đổi tab chỉ tải phần chưa có, không tính lại tab kia. */
function gvtDoiTab(t) {
  GVT.tab = t === 'thu' ? 'thu' : 'ban';
  if (GVT.tab === 'thu') return GVT.thu ? gvtVeThu() : gvtTaiThu();
  return GVT.kq ? gvtVe() : scrGiaVonTam();
}

/* Sheet hệ số mục tiêu: mỗi nhóm một ô "x". Ô không lớn hơn 1 hoặc quá 20 bị
   chặn tại chỗ, không gửi lên máy chủ (máy chủ vẫn kiểm lại, chuan_he_so).
   Gõ tới đâu hiện phần trăm giá vốn tương ứng tới đó. */
function gvtQuyDoi(v) {
  var p = parseFloat(String(v || '').trim().replace(',', '.'));
  if (isNaN(p) || p <= 1 || p > 20) return '';
  return 'tức giá vốn ' + gvtPhanTram(Math.round(1000 / p) / 10) + ' giá bán';
}
function gvtSuaHeSo() {
  var kq = GVT.kq || {};
  /* Codex #486 v11: đủ mọi nhóm bán (kể cả nhóm chỉ có món thử, chưa có món
     bán tính được), để lưu không làm mất mục tiêu của nhóm bị ẩn. Máy chủ
     cũng chỉ ghi đè nhóm có gửi (gop_he_so). */
  var thongKe = {};
  (kq.nhom || []).forEach(function (n) { thongKe[n.ten] = n; });
  var nhom = (kq.nhom_ban || (kq.nhom || []).filter(function (n) { return n.so_mon; })).map(function (n) {
    var t = thongKe[n.ten] || {};
    return { ten: n.ten, so_mon: t.so_mon || 0, trung_vi: t.trung_vi == null ? null : t.trung_vi,
      he_so_muc_tieu: (kq.he_so || {})[n.ten] != null ? kq.he_so[n.ten] : (t.he_so_muc_tieu == null ? null : t.he_so_muc_tieu) };
  });
  var ov = document.createElement('div'); ov.className = 'sh';
  ov.innerHTML = '<div class="shb" style="padding:18px 16px calc(env(safe-area-inset-bottom,0px) + 16px)">' +
    '<div style="font-size:17.5px;font-weight:700;margin-bottom:6px">Hệ số giá bán mục tiêu</div>' +
    '<div style="font-size:13.5px;color:#5a6070;line-height:1.5;margin-bottom:12px">Giá bán đề xuất = giá vốn nhân hệ số này, làm tròn lên nghìn. ' +
    'Ví dụ x5 là giá bán gấp 5 lần giá vốn. Để trống thì không đề xuất giá cho nhóm đó.</div>' +
    '<div data-gvthsds style="flex:1;min-height:0;overflow-y:auto;margin:0 -4px 8px;padding:0 4px">' +
    nhom.map(function (n) {
      return '<div style="margin-bottom:12px"><div style="display:flex;align-items:center;gap:10px">' +
        '<div style="flex:1;font-size:14.5px;font-weight:600">' + h(n.ten) + '</div><span style="font-weight:700">x</span>' +
        '<input class="nt" data-gvthsn="' + h(n.ten) + '" data-oso="1" inputmode="decimal" value="' + (n.he_so_muc_tieu == null ? '' : h(String(n.he_so_muc_tieu).replace('.', ','))) +
        '" style="width:84px;height:44px;text-align:right;padding:0 10px"></div>' +
        '<div style="font-size:13px;color:#9ca3af">' + (n.trung_vi != null ? 'Hiện trung vị ' + gvtHeSo(n.trung_vi) :
          n.so_mon ? 'Chưa đủ số để tính trung vị' : 'Chưa có món đang bán tính được') +
        ' <span data-gvtqd="' + h(n.ten) + '">' + h(gvtQuyDoi(n.he_so_muc_tieu)) + '</span></div>' +
        '<div data-gvtsai="' + h(n.ten) + '" style="font-size:13px;color:#b3261e"></div></div>';
    }).join('') + '</div>' +
    '<button class="btn" data-gvtluu>Lưu hệ số</button><button class="btn gh" data-gvthuy style="margin-top:9px">Huỷ</button></div>';
  document.body.appendChild(ov);
  ov.oninput = function (e) {
    var o = e.target.closest && e.target.closest('[data-gvthsn]');
    if (!o) return;
    var qd = ov.querySelector('[data-gvtqd="' + o.getAttribute('data-gvthsn') + '"]');
    if (qd) qd.innerHTML = h(gvtQuyDoi(o.value));
  };
  ov.onclick = async function (e) {
    if (e.target === ov || e.target.closest('[data-gvthuy]')) { ov.remove(); return; }
    if (!e.target.closest('[data-gvtluu]')) return;
    var hs = {}, sai = 0;
    nhom.forEach(function (n) {
      var o = ov.querySelector('[data-gvthsn="' + n.ten + '"]');
      var bao = ov.querySelector('[data-gvtsai="' + n.ten + '"]');
      var v = String((o && o.value) || '').trim().replace(',', '.');
      if (bao) bao.innerHTML = '';
      if (!v) { hs[n.ten] = ''; return; }
      var p = parseFloat(v);
      if (isNaN(p) || p <= 1 || p > 20) { sai++; if (bao) bao.innerHTML = 'Nhập số lớn hơn 1, tối đa 20.'; return; }
      hs[n.ten] = p;
    });
    if (sai) return;
    busy(true);
    try { await api('vagabond.gia_von_tam.luu_he_so', { he_so: JSON.stringify(hs) }); busy(false); }
    catch (er) { busy(false); return baoTin((er && er.message) || 'Lưu hệ số lỗi'); }
    ov.remove();
    toast('Đã lưu hệ số mục tiêu', 3000);
    GVT.thu = null;
    scrGiaVonTam();
  };
}

/* Sheet chi tiết: một tầng mỗi lần, chỉ gọi máy chủ khi bấm. Dòng bán thành
   phẩm có mũi tên mở xuống tầng con, tối đa 6 tầng. */
async function gvtChiTiet(ma, bom, duong) {
  var ct;
  busy(true);
  try { ct = await api('vagabond.gia_von_tam.chi_tiet', bom ? { ma: ma, bom: bom } : { ma: ma }); busy(false); }
  catch (e) { busy(false); return baoTin((e && e.message) || 'Không mở được chi tiết'); }
  var dong = ct.dong || [];
  var hien = dong.slice(0, 30);
  var ov = document.createElement('div'); ov.className = 'sh';
  ov.innerHTML = '<div class="shb"><div class="shh"><b>' + h(ct.ten) + '</b><div class="x" data-gvtdong>&times;</div></div>' +
    '<div style="padding:4px 14px 8px;font-size:13px;color:#6b7280">Một mẻ ra ' + (ct.so_ra || 1) + ' · giá vốn ' + money(ct.gia) + 'đ mỗi đơn vị' +
    (duong.length ? ' · <span data-gvtlui style="color:#0d9488;font-weight:700;cursor:pointer">‹ Quay lại</span>' : '') + '</div>' +
    '<div class="shl">' + hien.map(function (d) {
      var xuong = d.bom_con && duong.length < 5;
      return '<div class="shi"' + (xuong ? ' data-gvtcon="' + h(d.ma) + '" data-gvtbom="' + h(d.bom_con) + '"' : '') + ' style="align-items:flex-start">' +
        '<span style="flex:1;min-width:0">' + h(d.ten) +
        '<div style="color:#6b7280;font-size:12.5px;margin-top:2px">' + kl(d.sl, d.dvt) + ' · ' + money(d.don_gia) + 'đ/' + h(d.dvt) + ' (' + h(d.nguon) + ')' +
        (d.thieu ? ' · <span style="color:#b45309">thiếu giá</span>' : '') + '</div></span>' +
        '<span style="font-weight:700;white-space:nowrap">' + money(d.thanh_tien) + 'đ' + (xuong ? ' ›' : '') + '</span></div>';
    }).join('') +
    (dong.length > hien.length ? '<div style="padding:10px 14px;font-size:13px;color:#6b7280">và ' + (dong.length - hien.length) + ' nữa</div>' : '') +
    '</div></div>';
  document.body.appendChild(ov);
  ov.onclick = function (e) {
    if (e.target === ov || e.target.closest('[data-gvtdong]')) { ov.remove(); return; }
    if (e.target.closest('[data-gvtlui]')) { ov.remove(); var tr = duong[duong.length - 1]; return gvtChiTiet(tr.ma, tr.bom, duong.slice(0, -1)); }
    var con = e.target.closest('[data-gvtcon]');
    if (con) { ov.remove(); gvtChiTiet(con.getAttribute('data-gvtcon'), con.getAttribute('data-gvtbom'), duong.concat([{ ma: ma, bom: bom }])); }
  };
}

async function gvtChot() {
  var dong = (GVT.kq || {}).dong || [];
  var bo = { thieu_gia: 1, vong: 1 };
  var n = dong.filter(function (d) { return !bo[d.trang_thai] && d.gia_von > 0; }).length;
  var m = dong.length - n;
  var ngay = gvtNgay((GVT.kq || {}).ngay) + '/' + String((GVT.kq || {}).ngay || '').slice(0, 4);
  if (!await confirmSheet('Chốt giá vốn tạm',
    'Lưu giá vốn tạm của ' + n + ' món vào bảng giá Giá vốn tạm tính, ngày ' + ngay + '. ' +
    (m ? m + ' món chưa tính đủ giá (thiếu giá nguyên liệu) sẽ bỏ qua. ' : '') + 'Không đổi công thức, tồn kho hay sổ sách.', 'Chốt')) return;
  var kq;
  busy(true);
  try { kq = await api('vagabond.gia_von_tam.chot', {}); busy(false); }
  catch (e) { busy(false); return baoTin((e && e.message) || 'Chốt lỗi'); }
  var boQua = 0;
  Object.keys(kq.bo_qua || {}).forEach(function (k) { boQua += kq.bo_qua[k]; });
  toast('Đã lưu ' + kq.da_luu + ' món.' + (boQua ? ' Bỏ qua ' + boQua + ' món.' : ''), 5000);
  scrGiaVonTam();
}

/* =================================================================
   MÓN THỬ (R&D): danh sách phiếu và màn nhập
   ================================================================= */

/* Tham số gọi danh sách phiếu thử: MỘT chỗ ghép ô tìm và ba hàng chip, cho
   lần tải đầu, gõ tìm, bấm chip và mở lại bản nháp (Codex #486 v7). */
function gvtThamSoDs() {
  return { tu_khoa: GVT.thuQ, bat_dau: 0, trang_thai: GVT.thuTt, nhom: GVT.thuNhom, khoang: GVT.thuKh };
}

/* Ô Món đang thử của R&D (cuối tệp này) dùng chung danh sách này, nhưng đọc về các lần thử chứ không về giá. */
function gvtGoiDs(ts) { return GVT.rd ? GVT.rd.goi(ts) : api('vagabond.gia_von_tam.ds_thu', ts); }
function gvtXoaLoc() { GVT.lanDs++; GVT.thu = null; GVT.thuQ = ''; GVT.thuTt = ''; GVT.thuNhom = ''; GVT.thuKh = ''; }

async function gvtTaiThu() {
  frame(GVT.rd ? GVT.rd.tieu_de : GVT_TIEU_DE, (GVT.rd ? '' : gvtTab()) + '<div class="emp"><div class="e1">⏳</div><div>' + (GVT.rd ? 'Đang mở các món thử...' : 'Đang tính các phiếu thử...') + '</div></div>');
  var lan = ++GVT.lanDs, con = vgbManNay();
  var kq;
  try { kq = await gvtGoiDs(gvtThamSoDs()); }
  catch (e) { if (lan === GVT.lanDs && con()) { GVT.thu = null; gvtLoi(e); } return; }
  if (lan !== GVT.lanDs || !con()) return;
  GVT.thu = kq;
  gvtVeThu();
}

/* Tải danh sách phiếu thử theo ô tìm (trang đầu) hoặc nối trang sau (Xem
   thêm). Máy chủ chia trang và tìm; kết quả của lượt cũ về sau bị bỏ, để
   gõ nhanh hai chữ không hiện nhầm danh sách của chữ trước (Codex #486). */
async function gvtTaiDs(noiTiep) {
  var t = GVT.thu || {};
  var lan = ++GVT.lanDs;
  var kq;
  try {
    /* Xem thêm đi đúng bộ lọc máy chủ đã dùng cho trang đang hiện. */
    kq = await gvtGoiDs(noiTiep ? { tu_khoa: t.tu_khoa || '', bat_dau: t.bat_dau_tiep || 0,
      trang_thai: t.trang_thai || '', nhom: t.nhom || '', khoang: t.khoang || '' } : gvtThamSoDs());
  } catch (e) { if (lan === GVT.lanDs) baoTin((e && e.message) || 'Không tải được danh sách phiếu thử'); return; }
  if (lan !== GVT.lanDs) return;
  if (noiTiep) kq.ds = (t.ds || []).concat(kq.ds || []);
  GVT.thu = kq;
  var vung = document.getElementById('gvtThuDs');
  if (vung) vung.innerHTML = gvtDsThu();
}

function gvtTenNhom(ten) {
  var n = ((GVT.thu || {}).nhom_ban || []).filter(function (x) { return x.ten === ten; })[0];
  return n ? n.nhan : ten;
}

/* Dòng giá đề xuất của một phiếu: nói rõ thiếu gì khi chưa đề xuất được. */
function gvtCauDeXuat(p) {
  if (p.gia_de_xuat) return 'Đề xuất ' + money(p.gia_de_xuat) + 'đ (mục tiêu ' + gvtHeSo(p.he_so_muc_tieu) + ')';
  if (p.trang_thai === 'chua_nguyen_lieu') return 'Thêm nguyên liệu để tính';
  if (p.trang_thai === 'thieu_gia' || p.trang_thai === 'vong') return '';
  if (!p.nhom) return 'Chọn nhóm bán để có giá đề xuất';
  return 'Nhóm ' + gvtTenNhom(p.nhom) + ' chưa đặt hệ số mục tiêu';
}

function gvtThePhieu(p) {
  var dvt = p.dvt_ra || 'Cái';
  var tinhDuoc = gvtTinhDuoc(p);
  var oDx;
  if (p.gia_de_xuat) oDx = gvtO('Đề xuất ' + gvtHeSo(p.he_so_muc_tieu), money(p.gia_de_xuat) + 'đ', 'dx');
  else oDx = gvtO('Đề xuất', !tinhDuoc ? 'Chưa tính' : (p.nhom ? 'Chưa đặt hệ số' : 'Chọn nhóm'), '', 1);
  /* Phiếu thử chưa có ảnh: ô 🍰 giữ hàng như thẻ món bán (AGENTS.md, Codex #486 v6). */
  return '<div class="gvt-the" data-gvtp="' + h(p.name) + '">' +
    '<div class="gvt-dau">' + anhMon('') + '<div class="gvt-th">' +
      '<div class="gvt-ten">' + h(p.ten_mon) + '</div>' +
      '<div class="gvt-chips">' + gvtChipTrangThai(p) + gvtChipHeSo(p) +
        (p.nhom ? '<span class="gvt-c">' + h(gvtTenNhom(p.nhom)) + '</span>' : '') +
        '<span class="gvt-c">Mẻ ra ' + String(p.so_ra).replace('.', ',') + ' ' + h(dvt) + '</span></div>' +
    '</div></div>' +
    '<div class="gvt-so">' +
      gvtO('Giá vốn/' + dvt, money(p.gia_von) + 'đ', p.trang_thai === 'vuot_gia_ban' ? 'do' : '') +
      (p.gia_ban_du_kien ? gvtO('Giá dự kiến', money(p.gia_ban_du_kien) + 'đ') : gvtO('Giá dự kiến', 'Chưa có', '', 1)) +
      oDx +
    '</div>' +
    (p.trang_thai === 'vong' ? '<div class="gvt-ghi" data-gvtvong style="color:#b3261e">' + GVT_CAU_VONG + '</div>' :
      p.thieu_so ? '<div class="gvt-ghi" style="color:#b45309">Thiếu giá ' + p.thieu_so + ' nguyên liệu. Mở phiếu để nhập giá tay.</div>' :
      (!p.gia_de_xuat && tinhDuoc && gvtCauDeXuat(p) ? '<div class="gvt-ghi" style="color:#667085">' + h(gvtCauDeXuat(p)) + '</div>' : '')) +
    gvtDauVet(p) +
  '</div>';
}

/* Ba hàng chip trên danh sách phiếu thử (AGENTS.md 2b điều 3, Codex #486 v7):
   trạng thái có đếm, nhóm bán có đếm, khoảng ngày lập. Số do máy chủ đếm
   trên cả tập đã tính, chip đang chọn tô đậm, mỗi hàng cuộn ngang. */
var GVT_TT_THU = ['vuot_gia_ban', 'vong', 'thieu_gia', 'duoi_muc_tieu', 'chua_dat_muc_tieu', 'chua_gia_ban', 'chua_nguyen_lieu', 'dat'];
var GVT_CHUA_NHOM = '__chua_nhom';
var GVT_KHOANG = [['', 'Mọi ngày lập'], ['hom_nay', 'Lập hôm nay'], ['7_ngay', 'Lập 7 ngày qua'], ['30_ngay', 'Lập 30 ngày qua']];
function gvtChipThu(t) {
  var dt = t.dem_tt || {}, dn = t.dem_nhom || {};
  var cong = function (o) { return Object.keys(o).reduce(function (s, k) { return s + (o[k] || 0); }, 0); };
  var r1 = posChipNut('data-gvtft=""', 'Tất cả ' + cong(dt), !GVT.thuTt);
  var bang = GVT.rd ? GVT.rd.nhan : GVT_CHIP;
  (GVT.rd ? Object.keys(bang) : GVT_TT_THU).forEach(function (k) {
    var so = dt[k] || 0;
    if (!so && locTri(GVT.thuTt).ds.indexOf(k) < 0) return;
    r1 += posChipNut('data-gvtft="' + k + '"', bang[k][0] + ' ' + so, GVT.thuTt === k, false, bang[k][1]);
  });
  var r2 = posChipNut('data-gvtfn=""', 'Mọi nhóm ' + cong(dn), !GVT.thuNhom);
  (t.nhom_ban || []).forEach(function (n) {
    var so = dn[n.ten] || 0;
    if (!so && locTri(GVT.thuNhom).ds.indexOf(n.ten) < 0) return;
    r2 += posChipNut('data-gvtfn="' + h(n.ten) + '" title="' + h(n.ten) + '"', h(n.nhan) + ' ' + so, GVT.thuNhom === n.ten);
  });
  var chua = dn[GVT_CHUA_NHOM] || 0;
  if (chua || locTri(GVT.thuNhom).ds.indexOf(GVT_CHUA_NHOM) >= 0) r2 += posChipNut('data-gvtfn="' + GVT_CHUA_NHOM + '"', 'Chưa chọn nhóm <span>' + chua + '</span>', GVT.thuNhom === GVT_CHUA_NHOM);
  var r3 = GVT_KHOANG.map(function (k) { return posChipNut('data-gvtfk="' + k[0] + '"', k[1], GVT.thuKh === k[0]); }).join('');
  return '<div class="card" data-gvtloc style="padding:10px 12px">' + locGon([{ ten: 'Trạng thái', tap: GVT.thuTt || '', html: kmHangChip(r1) }, { ten: 'Nhóm', tap: GVT.thuNhom || '', html: kmHangChip(r2) }, { ten: 'Khoảng ngày', ngay: 1, html: kmHangChip(r3) }]) + '</div>';
}

/* Dấu vết của phiếu đã lưu (AGENTS.md 2b điều 11, Codex #486 v9): ai lập lúc
   nào, ai sửa gần nhất lúc nào, chip "Đã sửa N lần". Số do máy chủ đếm. */
function gvtLuc(s) {
  var m = /^(\d{4})-(\d{2})-(\d{2})[ T](\d{2}):(\d{2})/.exec(String(s || ''));
  return m ? m[3] + '/' + m[2] + ' ' + m[4] + ':' + m[5] : '';
}
function gvtDauVet(p, kieu) {
  if (!p || !p.name) return '';
  var s = 'Lập: ' + h(p.ten_nguoi || p.nguoi || '') + ' ' + gvtLuc(p.lap_luc);
  if (p.so_lan_sua) s += ' · Sửa gần nhất: ' + h(p.ten_nguoi_sua || p.nguoi_sua || '') + ' ' + gvtLuc(p.cap_nhat);
  return '<div class="gvt-ghi" data-gvtvet style="color:#6b7280;' + (kieu || '') + '">' + s +
    (p.so_lan_sua ? ' <span class="gvt-c" data-gvtsua style="color:#92400e;background:#fef3c7">Đã sửa ' + p.so_lan_sua + ' lần</span>' : '') + '</div>';
}

/* Danh sách phiếu (phần dưới ô tìm): ba hàng chip, thẻ, câu rỗng, nút Xem thêm. */
function gvtDsThu() {
  var t = GVT.thu || {};
  var ds = t.ds || [];
  var dangLoc = !!(t.trang_thai || t.nhom || t.khoang);
  var chip = (t.tong || dangLoc) ? gvtChipThu(t) : '';
  /* Quá TOI_DA_THU phiếu khớp tên: máy chủ chỉ đếm, lọc trong phần mới sửa nhất.
     Câu này hiện cả khi lọc ra rỗng, để không bảo sai là không có (Codex #486 v8). */
  var vuot = t.vuot ? '<div data-gvtvuot style="font-size:13px;color:#b45309;margin:0 2px 8px">Chỉ đếm và lọc trong ' + (t.tong || 0) +
    ' phiếu sửa gần nhất. Phiếu cũ hơn có thể khớp: gõ tên món vào ô tìm để thu hẹp.</div>' : '';
  if (!ds.length) {
    var cau = GVT.rd ? GVT.rd.cau_rong(t, dangLoc) : dangLoc ? 'Không có phiếu nào khớp bộ lọc' + (t.tu_khoa ? ' và tên "' + h(t.tu_khoa) + '"' : '') + '.' :
      t.tu_khoa ? 'Không thấy phiếu nào có tên chứa "' + h(t.tu_khoa) + '".' :
      'Chưa có phiếu tính giá thử nào.' + (t.sua_duoc ? ' Bấm Phiếu tính giá thử mới để bắt đầu.' : '');
    return chip + vuot + '<div class="card"><div class="emp" style="padding:24px"><div class="e1">🧪</div><div>' + cau + '</div>' +
      (dangLoc ? '<button class="btn gh" data-gvtthubo style="margin-top:12px">Bỏ lọc</button>' : '') + '</div></div>';
  }
  return chip + vuot + '<div class="card">' + ds.map(GVT.rd ? GVT.rd.the : gvtThePhieu).join('') + '</div>' +
    (t.con_nua ? '<button class="btn gh" data-gvtthemds style="margin:0 0 10px">Xem thêm phiếu cũ hơn</button>' : '');
}

function gvtVeThu() {
  if (GVT.rd) return GVT.rd.ve();
  gvtCss();
  var t = GVT.thu || {};
  var html = gvtTab() + '<div class="card" style="padding:12px 14px"><div style="font-size:13.5px;color:#4b5563;line-height:1.55">' +
    'Món đang thử chưa bán: nhập nguyên liệu tạm để có giá vốn và giá bán đề xuất theo hệ số mục tiêu của nhóm. ' +
    'Tính bằng giá kho hôm nay, bán thành phẩm lấy theo công thức đang có. Không tạo mã hàng, không tạo công thức, không đổi sổ sách.</div>' +
    '<input class="tin" id="gvtThuQ" placeholder="Tìm tên món thử" value="' + h(GVT.thuQ) + '" style="margin:10px 0 0"></div>' +
    '<div id="gvtThuDs">' + gvtDsThu() + '</div>';
  var b = frame(GVT_TIEU_DE, html, t.sua_duoc ? { footer: '<button class="btn" id="gvtThuMoi">Phiếu tính giá thử mới</button>' } : {});
  b.onclick = function (e) {
    var el;
    if ((el = e.target.closest('[data-gvttab]'))) return gvtDoiTab(el.getAttribute('data-gvttab'));
    if (e.target.closest('[data-gvtthemds]')) return gvtTaiDs(true);
    /* Bấm chip là lọc ở máy chủ từ trang đầu; bấm lại chip trạng thái đang chọn là bỏ. */
    if ((el = e.target.closest('[data-gvtft]'))) { var k = el.getAttribute('data-gvtft'); GVT.thuTt = k && GVT.thuTt !== k ? k : ''; return gvtTaiDs(false); }
    if ((el = e.target.closest('[data-gvtfn]'))) { GVT.thuNhom = el.getAttribute('data-gvtfn') || ''; return gvtTaiDs(false); }
    if ((el = e.target.closest('[data-gvtfk]'))) { GVT.thuKh = el.getAttribute('data-gvtfk') || ''; return gvtTaiDs(false); }
    if (e.target.closest('[data-gvtthubo]')) { GVT.thuTt = ''; GVT.thuNhom = ''; GVT.thuKh = ''; return gvtTaiDs(false); }
    if ((el = e.target.closest('[data-gvtp]'))) {
      var p = ((GVT.thu || {}).ds || []).filter(function (x) { return x.name === el.getAttribute('data-gvtp'); })[0];
      if (p) gvtMoPhieu(p);
    }
  };
  var q = document.getElementById('gvtThuQ');
  if (q) q.oninput = function () {
    GVT.thuQ = q.value;
    if (GVT.henQ) clearTimeout(GVT.henQ);
    GVT.henQ = setTimeout(function () { GVT.henQ = null; gvtTaiDs(false); }, 300);
  };
  var mo = document.getElementById('gvtThuMoi');
  if (mo) mo.onclick = function () {
    gvtMoPhieu({ name: null, ten_mon: '', nhom: '', so_ra: 1, dvt_ra: 'Cái', gia_ban_du_kien: 0, ghi_chu: '', dong: [] });
  };
  return b;
}

/* Mở màn nhập. Bản sao sâu, sửa không đụng danh sách cho tới khi Lưu. */
function gvtMoPhieu(p) {
  GVT.p = JSON.parse(JSON.stringify({
    name: p.name || null, ten_mon: p.ten_mon || '', nhom: p.nhom || '', so_ra: p.so_ra || 1, dvt_ra: p.dvt_ra || 'Cái',
    gia_ban_du_kien: p.gia_ban_du_kien || '', ghi_chu: p.ghi_chu || '',
    /* Bản của phiếu lúc mở (máy chủ trả), gửi kèm khi lưu để không đè bản người
       khác vừa sửa; bản nháp mang theo nên bản nháp cũ cũng bị chặn (v12). */
    phien_ban: p.phien_ban || '',
    /* Dấu vết giữ riêng trong phiếu đang sửa: kết quả tính thử thay GVT.pk mà
       không có ai lập, ai sửa (Codex #486 v10), và bản nháp lưu GVT.p nên mở
       lại từ bản nháp vẫn còn dấu vết (v11). Không gửi lên máy chủ. */
    vet: p.name ? { name: p.name, nguoi: p.nguoi, ten_nguoi: p.ten_nguoi, lap_luc: p.lap_luc, nguoi_sua: p.nguoi_sua,
      ten_nguoi_sua: p.ten_nguoi_sua, cap_nhat: p.cap_nhat, so_lan_sua: p.so_lan_sua } : null,
    dong: (p.dong || []).map(function (d) {
      return { item_code: d.item_code || null, ten: d.ten || '', dvt: d.dvt || '', so_luong: d.so_luong, don_gia_tay: d.don_gia_tay || '' };
    })
  }));
  GVT.pk = p.name ? JSON.parse(JSON.stringify(p)) : null;
  GVT.pkDong = p.name ? GVT.pk.dong : null;   /* phiếu đã lưu: mọi dòng đều hợp lệ, kết quả khớp từng dòng */
  GVT.lan++; GVT.loiTinh = null;
  vgbBoChuaLuu();
  go(gvtManPhieu);
}

/* Payload gửi máy chủ để TÍNH THỬ: chỉ dòng đã có số lượng > 0. `chiSo` giữ
   vị trí từng dòng gửi đi để ghép kết quả về đúng dòng trên màn. */
function gvtSoVn(v) { var p = parseFloat(String(v == null ? '' : v).trim().replace(',', '.')); return isNaN(p) ? null : p; }
function gvtGoiTinh() {
  var p = GVT.p, chiSo = [], dong = [];
  p.dong.forEach(function (d, i) {
    var sl = gvtSoVn(d.so_luong);
    if (sl == null || sl <= 0) return;
    chiSo.push(i);
    dong.push({ item_code: d.item_code, ten: d.ten, dvt: d.dvt, so_luong: sl, don_gia_tay: gvtSoVn(d.don_gia_tay) || 0 });
  });
  return { chiSo: chiSo, phieu: { ten_mon: p.ten_mon || 'Món thử', nhom: p.nhom, so_ra: gvtSoVn(p.so_ra),
    dvt_ra: p.dvt_ra, gia_ban_du_kien: gvtSoVn(p.gia_ban_du_kien) || 0, dong: dong } };
}

function gvtDanhDau() {
  S.chuaLuu = 'Phiếu tính giá thử đang sửa dở, chưa bấm Lưu phiếu. Rời màn này là mất.';
  S.chuaLuuNac = S.stack.length - 1;
}

async function gvtTinhLai() {
  var g = gvtGoiTinh();
  /* Codex #486: gõ tiếp khi lượt trước còn chạy thì lượt trước về sau phải
     bị bỏ, không đè số mới. Rời phiếu (lưu, bỏ, mở phiếu khác) cũng tăng lượt. */
  var lan = ++GVT.lan, p = GVT.p;
  /* Codex #486 v3: mẻ ra 0 hoặc trống thì không tự thay 1 rồi gửi, mà nói
     ngay cần sửa gì và bỏ số của lần trước. */
  var soRa = g.phieu.so_ra;
  if (soRa == null || soRa <= 0) return gvtBaoLoiTinh('Một mẻ phải ra hơn 0. Sửa ô Một mẻ ra để tính.');
  var kq;
  try { kq = await api('vagabond.gia_von_tam.tinh_thu', { phieu: JSON.stringify(g.phieu) }); }
  catch (e) {
    if (lan !== GVT.lan || p !== GVT.p) return;
    return gvtBaoLoiTinh((e && e.message) || 'Không tính được. Kiểm mạng rồi sửa lại một ô để tính lại.');
  }
  if (lan !== GVT.lan || p !== GVT.p) return;
  GVT.loiTinh = null;
  var dongKq = [];
  g.chiSo.forEach(function (i, j) { dongKq[i] = (kq.dong || [])[j]; });
  GVT.pk = kq;
  GVT.pkDong = dongKq;
  gvtVeKetQua();
}
function gvtBaoLoiTinh(cau) {
  GVT.pk = null; GVT.pkDong = []; GVT.loiTinh = cau;
  gvtVeKetQua();
}
function gvtHenTinh() {
  if (GVT.hen) clearTimeout(GVT.hen);
  GVT.hen = setTimeout(function () { GVT.hen = null; gvtTinhLai(); }, 400);
}

/* Khối kết quả trên đầu màn nhập. */
function gvtKhoiKetQua() {
  var k = GVT.pk;
  var p = GVT.p;
  if (GVT.loiTinh) return '<div style="font-size:14px;color:#b3261e;font-weight:700">' + h(GVT.loiTinh) + '</div>';
  if (!k) return '<div style="font-size:13.5px;color:#6b7280">Thêm nguyên liệu và số lượng để máy tính giá vốn.</div>';
  var de = gvtCauDeXuat(Object.assign({}, k, { nhom: p.nhom }));
  /* Cùng bộ chip với thẻ danh sách (17/10/2026). */
  return '<div style="font-size:17px;font-weight:800;color:#101828">Giá vốn ' + money(k.gia_von) + 'đ/' + h(p.dvt_ra || 'Cái') + '</div>' +
    '<div class="t2" style="margin-top:2px">Cả mẻ ' + money(k.tong_me) + 'đ, ra ' + String(p.so_ra || 1).replace('.', ',') + ' ' + h(p.dvt_ra || 'Cái') + '</div>' +
    '<div class="gvt-chips">' + gvtChipTrangThai(k) + gvtChipHeSo(k) +
      (de ? '<span class="gvt-c" style="color:' + (k.gia_de_xuat ? '#047857;background:#ecfdf5' : '#475467;background:#f2f4f7') + '">' + h(de) + '</span>' : '') +
    '</div>' +
    (k.he_so != null ? '<div class="t2" style="margin-top:6px">Giá bán dự kiến ' + money(gvtSoVn(p.gia_ban_du_kien)) + 'đ</div>' : '') +
    (k.trang_thai === 'vong' ? '<div class="gvt-ghi" data-gvtvong style="color:#b3261e">' + GVT_CAU_VONG + '</div>' :
      k.thieu_so ? '<div class="gvt-ghi" style="color:#b45309">Thiếu giá ' + k.thieu_so + ' nguyên liệu: nhập giá tay ở dòng đó.</div>' : '');
}
/* Dòng cần ô giá tay: NVL chưa có mã, mã máy chủ báo thiếu giá (kể cả nhiều
   công thức) hoặc máy chủ đang dùng giá tay của dòng đó. Mã đã có giá danh
   mục thì máy chủ bỏ qua giá tay (Codex #486 v9), nên không hiện ô giá tay.
   Chưa có kết quả thì theo giá tay đã gõ. MỘT chỗ quyết cho cả lúc vẽ dòng
   và lúc nhận kết quả (Codex #486 v4). */
function gvtCanGiaTay(d, r) {
  if (!d.item_code) return true;
  /* Công thức vòng: máy chủ không nhận giá tay (Codex #486 v10), ô giá tay
     chỉ làm người dùng gõ mãi không hết lỗi (v11). Phải sửa công thức. */
  if (r && r.vong) return false;
  return r ? !!(r.thieu || r.tay) : gvtSoVn(d.don_gia_tay) > 0;
}
function gvtVeKetQua() {
  var el = document.getElementById('gvtpKq');
  if (el) el.innerHTML = gvtKhoiKetQua();
  /* Kết quả mới làm một dòng cần ô giá tay mà dòng đó chưa có: vẽ lại danh
     sách dòng (ô đang gõ giữ chữ vì chữ nằm trong GVT.p). */
  var ds = document.getElementById('gvtpDs');
  var lech = (GVT.p.dong || []).some(function (d, i) {
    return gvtCanGiaTay(d, (GVT.pkDong || [])[i]) && !document.querySelector('[data-gvtpgia="' + i + '"]');
  });
  if (ds && lech) { ds.innerHTML = GVT.p.dong.map(gvtDongNhap).join(''); return; }
  (GVT.p.dong || []).forEach(function (d, i) {
    var o = document.querySelector('[data-gvtpgiadong="' + i + '"]');
    if (o) o.innerHTML = gvtGiaDong(d, (GVT.pkDong || [])[i]);
  });
}

/* Dòng giá của một nguyên liệu: nguồn giá và thành tiền theo kết quả máy chủ. */
function gvtGiaDong(d, r) {
  if (!r) return '<span style="color:#9ca3af">Nhập số lượng để tính</span>';
  return money(r.don_gia) + 'đ/' + h(r.dvt || d.dvt || '') + ' (' + h(r.nguon) + ')' +
    (r.vong ? ' · <span style="color:#b3261e">công thức vòng, sửa trên Desk</span>' : r.thieu ? ' · <span style="color:#b45309">thiếu giá</span>' : '') +
    ' · <b>' + money(r.thanh_tien) + 'đ</b>';
}

/* Codex PR #486 (treo tới v643): vai chỉ xem vẫn bấm × xoá dòng và gõ được số
   lượng, giá tay trên phiếu thử. MỘT chỗ quyết quyền cho cả vẽ lẫn mọi trình
   nghe: gvtSuaPhieu. */
function gvtSuaPhieu() { return ((GVT.thu || {}).sua_duoc) !== false; }
function gvtDongNhap(d, i) {
  var r = (GVT.pkDong || [])[i], sua = gvtSuaPhieu(), ro = sua ? '' : ' readonly';
  var canGiaTay = gvtCanGiaTay(d, r);
  return '<div class="hub" data-gvtpd="' + i + '" style="align-items:flex-start;cursor:default">' +
    '<div class="hub-t" style="flex:1;min-width:0">' +
      '<div style="display:flex;gap:8px;align-items:center"><div class="t1" style="flex:1;min-width:0">' + h(d.ten || d.item_code) +
        (d.item_code ? '' : ' <span style="font-size:12px;color:#6b7280;font-weight:600">· chưa có mã</span>') + '</div>' +
        (sua ? '<button class="ic" data-gvtpxoa="' + i + '" aria-label="Bỏ dòng" style="min-width:44px;min-height:44px;color:#b3261e">&times;</button>' : '') + '</div>' +
      '<div style="display:flex;gap:8px;align-items:center;margin-top:6px">' +
        '<input class="nt" data-gvtpsl="' + i + '"' + ro + ' data-oso="1" inputmode="decimal" placeholder="Số lượng" value="' + h(d.so_luong == null ? '' : String(d.so_luong).replace('.', ',')) +
        '" style="width:110px;height:44px;text-align:right;padding:0 10px"><span style="font-size:14px">' + h(d.dvt || '') + '</span>' +
        (canGiaTay ? '<input class="nt" data-gvtpgia="' + i + '"' + ro + ' data-oso="1" inputmode="numeric" placeholder="Giá tay/' + h(d.dvt || 'đv') + '" value="' +
          h(gvtSoVn(d.don_gia_tay) > 0 ? String(d.don_gia_tay) : '') + '" style="flex:1;min-width:0;height:44px;text-align:right;padding:0 10px">' : '') +
      '</div>' +
      '<div class="t2" data-gvtpgiadong="' + i + '" style="margin-top:4px">' + gvtGiaDong(d, r) + '</div>' +
    '</div></div>';
}

function gvtManPhieu() {
  gvtCss();
  var p = GVT.p;
  /* Mở lại từ bản nháp trên trang chủ: chưa có danh sách nên chưa có nhóm
     bán và quyền. Tải trang đầu rồi vẽ lại nếu vẫn đang ở màn này. */
  if (!GVT.thu) {
    GVT.thu = { nhom_ban: [], sua_duoc: true, ds: [] };
    var man = S.stack[S.stack.length - 1];
    api('vagabond.gia_von_tam.ds_thu', gvtThamSoDs()).then(function (kq) {
      GVT.thu = kq;
      if (S.stack[S.stack.length - 1] === man && GVT.p === p) gvtManPhieu();
    }, function () { });
  }
  var sua = gvtSuaPhieu(), ro = sua ? '' : ' readonly';
  var html = '<div class="card" style="padding:12px 14px" id="gvtpKq">' + gvtKhoiKetQua() + '</div>' +
    '<div class="card" style="padding:12px 14px">' +
      (p.vet ? gvtDauVet(p.vet, 'margin:0 0 8px') : '') +
      '<div class="t2" style="margin-bottom:4px">Tên món thử</div>' +
      '<input class="tin" id="gvtpTen"' + ro + ' placeholder="Ví dụ: Tart chanh dây size 16" value="' + h(p.ten_mon) + '" style="margin:0 0 10px">' +
      '<div class="t2" style="margin-bottom:6px">Nhóm bán dự kiến (để lấy hệ số mục tiêu)</div>' +
      gvtTheNhom(p.nhom, sua) +
      '<div style="display:flex;gap:8px;align-items:flex-end;margin-bottom:10px">' +
        '<div style="flex:1"><div class="t2" style="margin-bottom:4px">Một mẻ ra</div><input class="nt" id="gvtpRa"' + ro + ' data-oso="1" inputmode="decimal" value="' +
          h(String(p.so_ra).replace('.', ',')) + '" style="width:100%;height:44px;text-align:right;padding:0 10px"></div>' +
        '<div style="flex:1"><div class="t2" style="margin-bottom:4px">Đơn vị</div><input class="nt" id="gvtpDvt"' + ro + ' value="' + h(p.dvt_ra) +
          '" style="width:100%;height:44px;padding:0 10px"></div></div>' +
      '<div class="t2" style="margin-bottom:4px">Giá bán dự kiến (không bắt buộc)</div>' +
      '<input class="nt" id="gvtpGb"' + ro + ' data-oso="1" inputmode="numeric" placeholder="Để trống nếu chưa có" value="' + h(gvtSoVn(p.gia_ban_du_kien) > 0 ? String(p.gia_ban_du_kien) : '') +
        '" style="width:100%;height:44px;text-align:right;padding:0 10px;margin-bottom:10px">' +
      '<div class="t2" style="margin-bottom:4px">Ghi chú</div>' +
      '<textarea class="tin" id="gvtpGc"' + ro + ' rows="2" style="margin:0">' + h(p.ghi_chu) + '</textarea>' +
    '</div>' +
    '<div class="sec">Nguyên liệu, số lượng theo đơn vị kho</div>' +
    '<div class="card" id="gvtpDs">' + (p.dong.length ? p.dong.map(gvtDongNhap).join('') :
      '<div class="emp" style="padding:18px"><div>Chưa có nguyên liệu.</div></div>') + '</div>' +
    (sua ? '<button class="btn gh" data-gvtpthem style="margin:0 0 10px">Thêm nguyên liệu</button>' : '') +
    (p.name && tcCo('MTHU') ? '<button class="btn gh" data-gvtplan style="margin:0 0 10px">Xem các lần thử</button>' : '') +
    (sua && p.name ? '<button class="btn gh" data-gvtpbo style="margin:0 0 10px;color:#b3261e">Bỏ phiếu</button>' : '');
  var b = frame(GVT_TIEU_DE_THU, html, sua ? { footer: '<button class="btn" id="gvtpLuu">Lưu phiếu</button>' } : {});
  var gan = function (id, k) {
    var o = document.getElementById(id);
    if (o) o.oninput = function () { if (!gvtSuaPhieu()) return; p[k] = o.value; gvtDanhDau(); if (k !== 'ten_mon' && k !== 'ghi_chu') gvtHenTinh(); };
  };
  gan('gvtpTen', 'ten_mon'); gan('gvtpRa', 'so_ra'); gan('gvtpDvt', 'dvt_ra'); gan('gvtpGb', 'gia_ban_du_kien'); gan('gvtpGc', 'ghi_chu');
  b.oninput = function (e) {
    var o = e.target, i;
    if (!gvtSuaPhieu()) return;
    if (o.getAttribute && (i = o.getAttribute('data-gvtpsl')) != null) { p.dong[+i].so_luong = o.value; gvtDanhDau(); gvtHenTinh(); }
    else if (o.getAttribute && (i = o.getAttribute('data-gvtpgia')) != null) { p.dong[+i].don_gia_tay = o.value; gvtDanhDau(); gvtHenTinh(); }
  };
  b.onclick = function (e) {
    var el;
    if (e.target.closest('[data-gvtplan]')) { MTH_MO = p.name; return vgbGo('MTHU'); }
    if (!gvtSuaPhieu()) return;
    if (e.target.closest('[data-gvtpnhom]')) return gvtChonNhom();
    if ((el = e.target.closest('[data-gvtpxoa]'))) {
      p.dong.splice(+el.getAttribute('data-gvtpxoa'), 1); gvtDanhDau(); gvtManPhieu(); return gvtTinhLai();
    }
    if (e.target.closest('[data-gvtpthem]')) return gvtThemNl();
    if (e.target.closest('[data-gvtpbo]')) return gvtBoPhieu();
  };
  var l = document.getElementById('gvtpLuu');
  if (l) l.onclick = gvtLuuPhieu;
  if (!GVT.pkDong && p.dong.length) gvtTinhLai();
  return b;
}

/* Nhóm bán của phiếu thử: chín nhóm, hơn 8 lựa chọn nên KHÔNG dùng hàng chip
   mà dùng thẻ giá trị đang chọn (tên đậm, dòng phụ xám, mũi tên), chạm vào
   mở sheet có ô tìm (AGENTS.md 2b điều 2, Codex #486 v7). */
function gvtHeSoNhom(ten) { return (((GVT.thu || {}).he_so) || {})[ten]; }
function gvtTheNhom(ten, sua) {
  var hs = ten ? gvtHeSoNhom(ten) : null;
  var phu = !ten ? 'Chưa chọn. Chọn để có giá bán đề xuất.' : (hs ? 'Hệ số mục tiêu ' + gvtHeSo(hs) : 'Nhóm này chưa đặt hệ số mục tiêu');
  return '<div data-gvtpnhom style="display:flex;align-items:center;gap:10px;min-height:52px;padding:8px 12px;border:1.5px solid #d7dce5;' +
    'border-radius:12px;margin-bottom:10px;' + (sua ? 'cursor:pointer' : '') + '">' +
    '<div style="flex:1;min-width:0"><div style="font-size:15px;font-weight:700;color:' + (ten ? '#101828' : '#6b7280') + '">' +
      h(ten || 'Chọn nhóm bán') + '</div><div style="font-size:13px;color:#6b7280;margin-top:2px">' + h(phu) + '</div></div>' +
    (sua ? '<div style="font-size:20px;color:#9ca3af">›</div>' : '') + '</div>';
}
function gvtChonNhom() {
  var nhom = (GVT.thu || {}).nhom_ban || [];
  var dang = GVT.p.nhom || '';
  var ov = document.createElement('div'); ov.className = 'sh';
  ov.innerHTML = '<div class="shb"><div class="shh"><b>Nhóm bán dự kiến</b><div class="x" data-gvtpndong>&times;</div></div>' +
    '<div style="padding:4px 14px 8px"><input class="tin" data-gvtpntim placeholder="Gõ tên nhóm" style="margin:0"></div>' +
    '<div class="shl" data-gvtpnkq></div></div>';
  document.body.appendChild(ov);
  var vung = ov.querySelector('[data-gvtpnkq]');
  var ve = function (q) {
    var hop = nhom.filter(function (n) { return vgbKhop([n.ten, n.nhan], q); });
    vung.innerHTML = (q ? '' : '<div class="shi' + (!dang ? ' on' : '') + '" data-gvtpnchon=""><span style="flex:1;min-width:0">Chưa chọn nhóm' +
        '<div style="color:#6b7280;font-size:13px">Không có giá bán đề xuất</div></span></div>') +
      (hop.length ? hop.map(function (n) {
        var hs = gvtHeSoNhom(n.ten);
        return '<div class="shi' + (dang === n.ten ? ' on' : '') + '" data-gvtpnchon="' + h(n.ten) + '"><span style="flex:1;min-width:0">' + h(n.ten) +
          '<div style="color:#6b7280;font-size:13px">' + (hs ? 'Hệ số mục tiêu ' + gvtHeSo(hs) : 'Chưa đặt hệ số mục tiêu') + '</div></span>' +
          (dang === n.ten ? '<span>&#10003;</span>' : '') + '</div>';
      }).join('') : '<div style="padding:10px 14px;font-size:13px;color:#6b7280">Không có nhóm nào khớp.</div>');
  };
  ve('');
  var o = ov.querySelector('[data-gvtpntim]');
  o.oninput = function () { ve(o.value); };
  ov.onclick = function (e) {
    if (e.target === ov || e.target.closest('[data-gvtpndong]')) { ov.remove(); return; }
    var el = e.target.closest('[data-gvtpnchon]');
    if (!el) return;
    ov.remove();
    var n = el.getAttribute('data-gvtpnchon') || '';
    if (n === (GVT.p.nhom || '')) return;
    GVT.p.nhom = n; gvtDanhDau(); gvtManPhieu(); return gvtTinhLai();
  };
}

/* Sheet thêm nguyên liệu: gõ tìm mã có sẵn, hoặc ghi NVL chưa có mã. */
function gvtThemNl() {
  var ov = document.createElement('div'); ov.className = 'sh';
  var kq = [];
  ov.innerHTML = '<div class="shb"><div class="shh"><b>Thêm nguyên liệu</b><div class="x" data-gvtndong>&times;</div></div>' +
    '<div style="padding:4px 14px 8px"><input class="tin" data-gvtntim placeholder="Gõ tên hoặc mã nguyên liệu, bán thành phẩm" style="margin:0"></div>' +
    '<div class="shl" data-gvtnkq><div style="padding:10px 14px;font-size:13px;color:#6b7280">Gõ ít nhất 2 chữ để tìm.</div></div>' +
    '<div style="padding:10px 14px 14px;border-top:1px solid #eef0f4">' +
      '<div style="font-size:14px;font-weight:700;margin-bottom:6px">Nguyên liệu chưa có mã</div>' +
      '<div style="display:flex;gap:8px"><input class="nt" data-gvtnmoiten placeholder="Tên nguyên liệu" style="flex:2;min-width:0;height:44px;padding:0 10px">' +
      '<input class="nt" data-gvtnmoidvt placeholder="Đơn vị, ví dụ Gram" style="flex:1;min-width:0;height:44px;padding:0 10px"></div>' +
      '<div data-gvtnsai style="font-size:12.5px;color:#b3261e;margin-top:4px"></div>' +
      '<button class="btn gh" data-gvtnmoi style="margin-top:8px">Thêm nguyên liệu chưa có mã</button></div></div>';
  document.body.appendChild(ov);
  var hen = null;
  var o = ov.querySelector('[data-gvtntim]');
  var them = function (r) {
    GVT.p.dong.push(r); ov.remove(); gvtDanhDau(); gvtManPhieu();
    var sl = document.querySelector('[data-gvtpsl="' + (GVT.p.dong.length - 1) + '"]');
    if (sl && sl.focus) sl.focus();
  };
  o.oninput = function () {
    if (hen) clearTimeout(hen);
    var tu = o.value.trim();
    var vung = ov.querySelector('[data-gvtnkq]');
    if (tu.length < 2) { vung.innerHTML = '<div style="padding:10px 14px;font-size:13px;color:#6b7280">Gõ ít nhất 2 chữ để tìm.</div>'; return; }
    hen = setTimeout(async function () {
      /* Mất mạng hay máy chủ lỗi KHÔNG phải là không có nguyên liệu: báo lỗi
         kèm nút thử lại, không mời ghi dòng chưa có mã (Codex #486 v13). */
      kq = [];
      try { kq = await api('vagabond.gia_von_tam.tim_nl', { tu_khoa: tu }); }
      catch (e) {
        if (o.value.trim() !== tu) return;
        vung.innerHTML = '<div data-gvtnloi style="padding:10px 14px;font-size:13px;color:#b3261e">Chưa tìm được do mất mạng hoặc máy chủ lỗi. ' +
          'Nguyên liệu có thể vẫn có trong danh mục, đừng ghi thành dòng chưa có mã.' +
          '<button class="btn gh" data-gvtnlai style="margin-top:8px;width:100%">Tìm lại</button></div>';
        return;
      }
      if (o.value.trim() !== tu) return;
      vung.innerHTML = kq.length ? kq.map(function (x, i) {
        return '<div class="shi" data-gvtnchon="' + i + '"><span style="flex:1;min-width:0">' + h(x.ten) +
          '<div style="color:#6b7280;font-size:12.5px">' + h(x.ma) + ' · ' + h(x.dvt) + ' · ' + h(x.nhom) + '</div></span></div>';
      }).join('') : '<div style="padding:10px 14px;font-size:13px;color:#6b7280">Không thấy. Ghi vào ô Nguyên liệu chưa có mã bên dưới.</div>';
    }, 300);
  };
  ov.onclick = function (e) {
    if (e.target === ov || e.target.closest('[data-gvtndong]')) { ov.remove(); return; }
    if (e.target.closest('[data-gvtnlai]')) { ov.querySelector('[data-gvtnkq]').innerHTML = '<div style="padding:10px 14px;font-size:13px;color:#6b7280">Đang tìm...</div>'; o.oninput(); return; }
    var el = e.target.closest('[data-gvtnchon]');
    if (el) {
      var x = kq[+el.getAttribute('data-gvtnchon')];
      return them({ item_code: x.ma, ten: x.ten, dvt: x.dvt, so_luong: '', don_gia_tay: '' });
    }
    if (e.target.closest('[data-gvtnmoi]')) {
      var ten = ov.querySelector('[data-gvtnmoiten]').value.trim();
      var dvt = ov.querySelector('[data-gvtnmoidvt]').value.trim();
      if (!ten || !dvt) { ov.querySelector('[data-gvtnsai]').innerHTML = 'Ghi cả tên và đơn vị.'; return; }
      them({ item_code: null, ten: ten, dvt: dvt, so_luong: '', don_gia_tay: '' });
    }
  };
  if (o.focus) o.focus();
}

async function gvtLuuPhieu() {
  var p = GVT.p;
  /* Cùng luật với ô kết quả: mẻ ra trống hoặc 0 thì không gửi (máy chủ tự
     hiểu trống là 1, sẽ lưu sai điều người dùng thấy trên màn). */
  var soRa = gvtSoVn(p.so_ra);
  if (soRa == null || soRa <= 0) return baoTin('Một mẻ phải ra hơn 0. Sửa ô Một mẻ ra rồi bấm Lưu.');
  var gui = {
    name: p.name, phien_ban: p.phien_ban || '', ten_mon: p.ten_mon, nhom: p.nhom, so_ra: gvtSoVn(p.so_ra), dvt_ra: p.dvt_ra,
    gia_ban_du_kien: gvtSoVn(p.gia_ban_du_kien) || 0, ghi_chu: p.ghi_chu,
    dong: p.dong.map(function (d) {
      return { item_code: d.item_code, ten: d.ten, dvt: d.dvt, so_luong: gvtSoVn(d.so_luong), don_gia_tay: gvtSoVn(d.don_gia_tay) || 0 };
    })
  };
  var kq;
  busy(true);
  try { kq = await api('vagabond.gia_von_tam.luu_thu', { phieu: JSON.stringify(gui) }); busy(false); }
  catch (e) { busy(false); return baoTin((e && e.message) || 'Lưu phiếu lỗi'); }
  vgbBoChuaLuu();
  toast('Đã lưu phiếu ' + kq.name, 3000);
  GVT.thu = null; GVT.p = null; GVT.pk = null; GVT.pkDong = null; GVT.lan++;
  GVT.tab = 'thu';
  back();
}

/* Bỏ phiếu là bỏ MỀM (QT-20, Codex #486): phiếu ẩn khỏi danh sách, vẫn giữ
   trên hệ thống cùng người bỏ và lúc bỏ. */
async function gvtBoPhieu() {
  var p = GVT.p;
  if (!await confirmSheet('Bỏ phiếu', 'Bỏ phiếu tính giá thử "' + p.ten_mon + '"? Phiếu ẩn khỏi danh sách nhưng vẫn giữ trên hệ thống để tra lại. ' +
    'Không ảnh hưởng mã hàng, công thức hay sổ sách.', 'Bỏ phiếu', true)) return;
  busy(true);
  /* Gửi bản đang mở: bản nháp cũ hay tab để lâu không được bỏ âm thầm một
     bản người khác vừa sửa (Codex #486 v13). */
  try { await api('vagabond.gia_von_tam.bo_thu', { name: p.name, phien_ban: p.phien_ban || '' }); busy(false); }
  catch (e) { busy(false); return baoTin((e && e.message) || 'Bỏ phiếu lỗi'); }
  vgbBoChuaLuu();
  toast('Đã bỏ phiếu. Vẫn tra lại được trên Desk.', 3000);
  GVT.thu = null; GVT.p = null; GVT.pk = null; GVT.pkDong = null; GVT.lan++;
  GVT.tab = 'thu';
  back();
}

/* ===================================================================
   MÓN ĐANG THỬ, phân hệ R&D (v1343)

   Anh Việt 01/01/2027: "bếp không cần phải đụng quá nhiều vào máy, chỉ cần ghi giấy rồi chụp thôi". Bếp gửi ảnh vào nhóm Zalo
   như đang gửi; máy chủ đọc thành từng lần thử và soạn phiếu xuất kho nháp (vagabond/thu_mon.py). Các màn ở đây để XEM lại
   các lần thử, in tờ cho lần sau, và để kho xác nhận dòng chưa chắc.

   Danh sách dùng chung khung với tab Món thử (R&D) của Giá vốn tạm tính (53-gia-von-tam.js, cờ GVT.rd): cùng một bảng
   phiếu, bên kia nói về giá, bên này nói về lần thử. Người không được xem giá thì máy chủ không trả số tiền nào.
   =================================================================== */

var MTH_TIEU_DE = 'Món đang thử';
var MTH_MO = null;
var MTH_KL = {
  dang_thu: ['Đang thử', '#b45309', '#fffbeb'],
  chua_thu: ['Chưa có lần thử', '#6b7280', '#f3f4f6'],
  dat: ['Đạt', '#047857', '#ecfdf5'],
  bo: ['Bỏ món', '#6b7280', '#f3f4f6']
};
var MTH_CHOT = { 'Đạt': MTH_KL.dat, 'Sửa tiếp': ['Sửa tiếp', '#b45309', '#fffbeb'], 'Bỏ món': MTH_KL.bo };

function mthChip(b) { return b ? '<span class="gvt-c" style="color:' + b[1] + ';background:' + b[2] + '">' + h(b[0]) + '</span>' : ''; }
function mthNgay(s) { var m = /^(\d{4})-(\d{2})-(\d{2})/.exec(s || ''); return m ? m[3] + '/' + m[2] + '/' + m[1] : ''; }
function mthTien(x) { return x.tien == null ? '' : money(x.tien) + 'đ' + (x.thieu ? ', thiếu giá ' + x.thieu + ' dòng' : ''); }
function mthNem(x) { return (x.nem || []).map(function (n) { return n.ten + ': ' + n.chon; }).join(' · '); }
function mthSl(x) { return num(x.sl) + ' ' + (x.dvt_kho === 'Gram' || !x.dvt_kho ? 'g' : x.dvt_kho); }
/* Sheet chọn tờ: các tờ cộng một mục Mới, quá 8 thì có ô tìm. */
function mthTim(cac) { return cac.length + 1 > 8 ? 'tim' : ''; }
function mthAnh(ten, i) { return '/api/method/vagabond.thu_mon.anh?ma=' + encodeURIComponent(ten) + '&i=' + i; }
function mthLoi(td, e, lai) {
  var b = frame(td, '<div class="emp"><div class="e1">⚠️</div><div class="e2">' + h(errMsg(e) || 'Chưa mở được. Kiểm mạng rồi thử lại.') +
    '</div><button class="btn gh" id="mthLai" style="margin-top:12px">Thử lại</button></div>');
  var n = document.getElementById('mthLai'); if (n) n.onclick = lai;
  return b;
}

/* Phần riêng của Món đang thử, lắp vào khung danh sách chung (gvtVeThu). */
function mthKhung() {
  return { goi: function (ts) { return api('vagabond.thu_mon.ds_mon', ts); }, tieu_de: MTH_TIEU_DE, nhan: MTH_KL, the: mthThe, ve: mthVeDs, cau_rong: mthCauRong };
}

/* Màn mới: đã so với scrGiaVonTam (tab Món thử), anh Việt chọn 01/01/2027 cùng nút R&D. Dùng chung danh sách của tab đó. */
function scrMonThu() {
  /* Mở thẳng các lần thử của một món, từ nút Xem các lần thử ở Giá vốn tạm tính. */
  if (MTH_MO) { var mo = MTH_MO; MTH_MO = null; return go(function () { return scrMonThuLan(mo); }); }
  if (!GVT.rd) {
    GVT.rd = mthKhung();
    gvtXoaLoc();
  }
  GVT.tab = 'thu';
  return gvtTaiThu();
}

function mthCauRong(t, dangLoc) {
  return dangLoc ? 'Không có món nào khớp bộ lọc.' : t.tu_khoa ? 'Không thấy món thử nào tên "' + h(t.tu_khoa) + '".' :
    'Chưa có món thử nào. Bếp ghi tờ thử rồi chụp gửi nhóm Zalo, khoảng 15 phút sau món hiện ở đây.';
}

function mthThe(p) {
  var g = p.gan;
  return '<div class="gvt-the" data-gvtp="' + h(p.name) + '"><div class="gvt-dau">' + anhMon('') + '<div class="gvt-th">' +
    '<div class="gvt-ten">' + h(p.ten_mon) + '</div><div class="gvt-chips">' + mthChip(MTH_KL[p.trang_thai]) +
    (p.so_lan ? '<span class="gvt-c">Đã thử ' + p.so_lan + ' lần</span>' : '') +
    (p.so_me_lon ? '<span class="gvt-c">Mẻ lớn ' + p.so_me_lon + '</span>' : '') +
    (g && g.cho_xac ? '<span class="gvt-c" style="color:#b45309;background:#fffbeb">' + g.cho_xac + ' dòng chờ xác nhận</span>' : '') + '</div>' +
    (g ? '<div class="gvt-ghi" style="color:#475467">Lần ' + g.lan + ' ngày ' + mthNgay(g.ngay) + (g.tien != null ? ' · ' + mthTien(g) : '') +
      (mthNem(g) ? '<br>' + h(mthNem(g)) : '') + '</div>' : '') + '</div></div></div>';
}

function mthVeDs() {
  gvtCss();
  var t = GVT.thu || {};
  var b = frame(MTH_TIEU_DE, (t.cho ? '<button class="btn gh" id="mthCho" style="margin:0 0 10px;color:#b45309">' + t.cho + ' tờ chờ xem lại</button>' : '') +
    '<div class="card" style="padding:12px 14px"><div style="font-size:13.5px;color:#4b5563;line-height:1.55">Bếp ghi tờ thử món rồi chụp gửi nhóm Zalo như mọi khi. ' +
    'Hệ thống lưu thành từng lần thử và soạn sẵn phiếu xuất kho.</div>' +
    '<input class="tin" id="gvtThuQ" placeholder="Tìm tên món thử" value="' + h(GVT.thuQ) + '" style="margin:10px 0 0;text-align:left;font-size:16px;font-weight:500;padding:0 14px"></div>' +
    '<div id="gvtThuDs">' + gvtDsThu() + '</div>', { footer: '<button class="btn" id="mthTrong">In tờ thử món trống</button>' });
  b.onclick = function (e) {
    var el;
    if (e.target.closest('[data-gvtthemds]')) return gvtTaiDs(true);
    if ((el = e.target.closest('[data-gvtft]'))) { var k = el.getAttribute('data-gvtft'); GVT.thuTt = k && GVT.thuTt !== k ? k : ''; return gvtTaiDs(false); }
    if ((el = e.target.closest('[data-gvtfn]'))) { GVT.thuNhom = el.getAttribute('data-gvtfn') || ''; return gvtTaiDs(false); }
    if ((el = e.target.closest('[data-gvtfk]'))) { GVT.thuKh = el.getAttribute('data-gvtfk') || ''; return gvtTaiDs(false); }
    if (e.target.closest('[data-gvtthubo]')) { GVT.thuTt = ''; GVT.thuNhom = ''; GVT.thuKh = ''; return gvtTaiDs(false); }
    if ((el = e.target.closest('[data-gvtp]'))) { var ten = el.getAttribute('data-gvtp'); return go(function () { return scrMonThuLan(ten); }); }
  };
  var q = document.getElementById('gvtThuQ');
  if (q) q.oninput = function () {
    GVT.thuQ = q.value;
    if (GVT.henQ) clearTimeout(GVT.henQ);
    GVT.henQ = setTimeout(function () { GVT.henQ = null; gvtTaiDs(false); }, 300);
  };
  var c = document.getElementById('mthCho'); if (c) c.onclick = function () { return go(scrMonThuCho); };
  var tr = document.getElementById('mthTrong'); if (tr) tr.onclick = function () { return mthIn('vagabond.giay_bep.tep_in', { loai: 'thu_mon' }); };
  return b;
}

/* Cửa sổ in phải mở ngay trong cú chạm, gọi máy chủ xong mới mở thì trình duyệt chặn (như igIn). */
/* Đang gửi thì lần bấm sau bỏ qua: bấm liền năm lần chỉ ra một tờ, một lần ghi. */
var MTH_BAN = 0;
async function mthIn(ham, tham) {
  if (MTH_BAN) return null;
  var w = window.open('', '_blank');
  if (!w) { toast('Trình duyệt đang chặn cửa sổ in. Cho phép cửa sổ bật lên rồi bấm lại.'); return null; }
  try { w.document.write('<p style="font:16px sans-serif;padding:24px">Đang chuẩn bị giấy in...</p>'); } catch (e) { }
  MTH_BAN = 1;
  try {
    var kq = await api(ham, tham);
    w.document.open(); w.document.write(kq.html); w.document.close();
    return kq;
  } catch (e) {
    try { w.close(); } catch (e2) { }
    toast(errMsg(e));
    return null;
  } finally { MTH_BAN = 0; }
}

/* Màn con của scrMonThu: các lần thử của một món, mới trước. */
async function scrMonThuLan(mon) {
  gvtCss();
  var con = vgbManNay(scrMonThuLan);
  frame(MTH_TIEU_DE, '<div class="emp"><div class="e1">⏳</div><div>Đang mở các lần thử...</div></div>');
  var d;
  try { d = await api('vagabond.thu_mon.cac_lan', { mon: mon }); }
  catch (e) { return con() ? mthLoi(MTH_TIEU_DE, e, function () { return scrMonThuLan(mon); }) : null; }
  if (!con()) return null;
  var gan = d.ds[0];
  var lanSau = Math.max.apply(null, [0].concat(d.ds.map(function (x) { return x.lan; }), d.to_cho.map(function (x) { return x.lan; }))) + 1;
  var dat = d.ket_luan === 'dat', me = d.me_lon || [], tatCho = d.me_cho || [];
  /* Phiếu in theo công thức cũ không được in lại như phiếu của công thức đang chốt. */
  var meCho = tatCho.filter(function (x) { return !x.cu; });
  var html = '<div class="card" style="padding:14px"><div class="gvt-dau">' + anhMon('') + '<div class="gvt-th"><div class="gvt-ten">' + h(d.ten_mon) + '</div>' +
    '<div class="gvt-chips">' + mthChip(MTH_KL[d.ket_luan]) + '</div></div></div>' +
    '<div class="gvt-so" style="grid-template-columns:repeat(' + (d.xem_gia ? 2 : 1) + ',minmax(0,1fr))">' + gvtO('Đã thử', d.ds.length + ' lần') +
    (d.xem_gia ? gvtO(gan ? 'Tiền hàng lần ' + gan.lan : 'Tiền hàng thử', gan ? money(gan.tien) + 'đ' : 'Chưa có', '', gan ? 0 : 1) : '') + '</div></div>' +
    (dat || me.length || tatCho.length ? '<div class="sec">Mẻ lớn ở bếp, đã cân ' + d.me_da + ' trên ' + d.me_du + ' mẻ</div><div class="card">' +
      (me.length ? me.map(function (x) {
        return '<div class="gvt-the" data-mthlan="' + h(x.ten) + '"><div style="display:flex;align-items:center;gap:8px;flex-wrap:wrap">' +
          '<b style="font-size:15.5px;color:#101828">Mẻ lớn ' + x.lan + ' · ' + mthNgay(x.ngay) + '</b>' + mthChip(MTH_CHOT[x.chot]) + (x.cu ? '<span class="gvt-c">Công thức cũ</span>' : '') +
          (x.cho_xac ? '<span class="gvt-c" style="color:#b45309;background:#fffbeb">' + x.cho_xac + ' dòng chờ xác nhận</span>' : '') + '</div>' +
          '<div class="gvt-ghi" style="color:#344054;margin-top:6px">' + h('Nhân ' + num(x.nhan) + ' lần từ mẻ thử' + (x.ra_duoc ? ', ra được ' + x.ra_duoc : '')) +
          (x.cach_lam ? '<br>' + h('Đã chỉnh: ' + x.cach_lam) : '') + (x.nhan_xet ? '<br>' + h('Nhận xét: ' + x.nhan_xet) : '') + '</div></div>';
      }).join('') : '<div style="padding:14px;font-size:14px;line-height:1.5;color:#475467">' + (meCho.length || !dat ? 'Đã in phiếu, chưa thấy giấy bếp gửi về.' :
        'Công thức đã chốt Đạt. In phiếu mẻ lớn giao bếp: số cần cân đã nhân sẵn, bếp ghi số cân thật rồi chụp gửi nhóm Zalo.') + '</div>') +
      (d.me_trong ? '<div style="padding:0 14px 14px;font-size:14px;line-height:1.5;color:#b45309">' + d.me_trong + ' nguyên liệu chưa rõ số. Xác nhận ở lần thử gần nhất rồi hãy in, không thì phiếu ghi Hỏi R&amp;D ở dòng đó.</div>' : '') + '</div>' : '') +
    '<div class="sec">Các lần thử, đọc từ giấy</div><div class="card">' +
    (d.ds.length ? d.ds.map(function (x) {
      return '<div class="gvt-the" data-mthlan="' + h(x.ten) + '"><div style="display:flex;align-items:center;gap:8px;flex-wrap:wrap">' +
        '<b style="font-size:15.5px;color:#101828">Lần ' + x.lan + ' · ' + mthNgay(x.ngay) + '</b>' + mthChip(MTH_CHOT[x.chot]) +
        (x.cho_xac ? '<span class="gvt-c" style="color:#b45309;background:#fffbeb">' + x.cho_xac + ' dòng chờ xác nhận</span>' : '') + '</div>' +
        '<div class="gvt-ghi" style="color:#344054;margin-top:6px">' + h(x.doi.length ? 'Đổi: ' + x.doi.join(', ') : x.so_dong + ' nguyên liệu') +
        (x.cach_lam ? '<br>' + h('Cách làm: ' + x.cach_lam) : '') + (mthNem(x) ? '<br>' + h(mthNem(x)) : '') + (x.nhan_xet ? '<br>' + h('Nhận xét: ' + x.nhan_xet) : '') +
        (x.tien != null ? '<br>' + h('Tiền hàng ' + mthTien(x)) : '') + '</div></div>';
    }).join('') : '<div class="emp" style="padding:20px"><div class="e2">Chưa có lần thử nào đọc từ giấy. In tờ thử, ghi số cân ở cột Cân thật, chụp gửi nhóm Zalo.</div></div>') + '</div>' +
    (dat ? '<button class="btn gh" id="mthInTo" style="margin:0 0 10px">In tờ thử lần ' + lanSau + '</button>' : '') +
    (d.xem_gia ? '<button class="btn gh" id="mthGia" style="margin:0 0 10px">Giá vốn và giá bán đề xuất</button>' : '');
  /* Chốt Đạt rồi thì việc kế tiếp là giao bếp, nên nút đó đứng dưới cùng. */
  var b = frame(MTH_TIEU_DE, html, { footer: dat ? '<button class="btn" id="mthInMe">In phiếu mẻ lớn</button>' : '<button class="btn" id="mthInTo">In tờ thử lần ' + lanSau + '</button>' });
  b.onclick = function (e) {
    var el = e.target.closest('[data-mthlan]');
    if (el) { var ten = el.getAttribute('data-mthlan'); return go(function () { return scrMonThuTo(ten); }); }
  };
  var xong = function (kq) { if (kq && con()) scrMonThuLan(mon); };
  document.getElementById('mthInTo').onclick = function () {
    if (!d.to_cho.length) return mthIn('vagabond.thu_mon.in_to', { mon: mon }).then(xong);
    /* Đã in mà giấy chưa gửi về: in lại đúng tờ đó thì số lần không nhảy. */
    sheet('In tờ thử', d.to_cho.map(function (x) {
      return { value: x.ten, label: 'In lại tờ lần ' + x.lan, phu: 'Đã in ngày ' + mthNgay(x.ngay) + ', chưa thấy giấy gửi về', icon: '🔁' };
    }).concat([{ value: '', label: 'In tờ mới, lần ' + lanSau, phu: 'Làm thêm một lần thử khác', icon: '📄' }]), null, function (it) {
      mthIn('vagabond.thu_mon.in_to', it.value ? { mon: mon, in_lai: it.value } : { mon: mon }).then(xong);
    }, mthTim(d.to_cho));
  };
  var nm = document.getElementById('mthInMe');
  if (nm) nm.onclick = function () {
    var chonNhan = function () {
      sheet('Nhân mấy lần từ mẻ thử', d.nhan_san.map(function (x) {
        return { value: x.nhan, label: 'Nhân ' + x.nhan + ' lần', phu: x.ra ? 'Ra khoảng ' + x.ra : 'Tờ thử chưa ghi ra được bao nhiêu', icon: '⚖️' };
      }), null, function (it) { mthIn('vagabond.thu_mon.in_me_lon', { mon: mon, nhan: it.value }).then(xong); });
    };
    if (!meCho.length) return chonNhan();
    sheet('In phiếu mẻ lớn', meCho.map(function (x) {
      return { value: x.ten, label: 'In lại phiếu mẻ lớn ' + x.lan, phu: 'Nhân ' + num(x.nhan) + ' lần, in ngày ' + mthNgay(x.ngay) + ', chưa thấy giấy gửi về', icon: '🔁' };
    }).concat([{ value: '', label: 'In phiếu mới', phu: 'Làm thêm một mẻ lớn khác', icon: '📄' }]), null, function (it) {
      if (!it.value) return chonNhan();
      mthIn('vagabond.thu_mon.in_me_lon', { mon: mon, in_lai: it.value }).then(xong);
    }, mthTim(meCho));
  };
  var g = document.getElementById('mthGia');
  if (g) g.onclick = async function () {
    busy(true);
    try {
      var r = await api('vagabond.gia_von_tam.ds_thu', { tu_khoa: mon });
      var p = (r.ds || []).filter(function (x) { return x.name === mon; })[0];
      busy(false);
      if (p) gvtMoPhieu(p); else toast('Phiếu giá của món này đã bỏ.');
    } catch (e) { busy(false); baoTin(errMsg(e)); }
  };
  return b;
}

function mthDong(x, sua) {
  var tt = x.khong_xuat ? ['Không lấy từ kho', '#6b7280', '#f3f4f6'] : x.phieu === 'so' ? ['Đã trừ kho', '#047857', '#ecfdf5'] :
    !x.du ? ['Chờ xác nhận', '#b45309', '#fffbeb'] : x.phieu === 'nhap' ? ['Trên phiếu nháp', '#0b7c93', '#e6f7fa'] :
      x.phieu === 'bo' ? ['Phiếu đã bỏ', '#6b7280', '#f3f4f6'] : ['Đọc rõ', '#047857', '#ecfdf5'];
  return '<div class="gvt-the"' + (sua && !x.khoa ? ' data-mthd="' + x.i + '"' : '') + '><div class="gvt-dau">' + anhMon(x.anh) + '<div class="gvt-th">' +
    '<div style="display:flex;gap:8px;align-items:baseline"><div class="gvt-ten" style="flex:1;min-width:0">' + h(x.ten_ma || x.ten) + '</div>' +
    '<b style="font-size:15.5px;white-space:nowrap">' + (x.sl ? h(mthSl(x)) : '?') + '</b></div>' +
    '<div class="gvt-chips">' + mthChip(tt) + '</div><div class="gvt-ghi" style="color:#667085;margin-top:5px">Giấy ghi: ' + h(x.ten + ' ' + x.viet + (x.dvt && x.viet.indexOf(x.dvt) < 0 ? ' ' + x.dvt : '')) +
    (x.nhac ? '<br><span style="color:#b45309">' + h(x.nhac) + '</span>' : '') + '</div></div></div></div>';
}

/* Màn con của scrMonThu: một lần thử, số đọc được cạnh ảnh giấy, phiếu xuất kho của nó. */
async function scrMonThuTo(ten, san) {
  gvtCss();
  var td = 'Lần thử', con = vgbManNay(scrMonThuTo);
  var d = san;
  if (!d) {
    frame(td, '<div class="emp"><div class="e1">⏳</div><div>Đang mở lần thử...</div></div>');
    try { d = await api('vagabond.thu_mon.mot_lan', { ten: ten }); }
    catch (e) { return con() ? mthLoi(td, e, function () { return scrMonThuTo(ten); }) : null; }
    if (!con()) return null;
  }
  var cho = d.trang_thai === 'Chờ xem lại';
  var sua = d.sua_duoc && d.trang_thai === 'Đã đọc';
  var coPhieu = d.phieu.filter(function (p) { return p.tt !== 'bo'; });
  var daBo = d.phieu.length && !coPhieu.length;
  var anh = '';
  for (var i = 1; i <= d.so_anh; i++) anh += '<img data-mthanh="' + i + '" src="' + h(mthAnh(d.ten, i)) + '" alt="Ảnh giấy ' + i + '" loading="lazy" style="width:96px;height:128px;object-fit:cover;border:1px solid #d7dce5;border-radius:12px;cursor:zoom-in">';
  var hang = function (t, v) { return v ? '<div style="padding:6px 0;font-size:14px;line-height:1.5"><span style="color:#667085">' + h(t) + ': </span>' + h(v) + '</div>' : ''; };
  var html = '<div class="card" style="padding:14px"><div class="gvt-ten">' + h(d.ten_mon || d.ten_giay || 'Chưa rõ tên món') + '</div>' +
    '<div class="gvt-chips"><span class="gvt-c">' + (d.lan ? (d.me_lon ? 'Mẻ lớn ' : 'Lần ') + d.lan + ' · ' : '') + mthNgay(d.ngay) + '</span>' + mthChip(MTH_CHOT[d.chot]) +
      (cho ? mthChip(['Chờ xem lại', '#b45309', '#fffbeb']) : '') + '</div>' +
    (cho ? '<div class="gvt-ghi" style="color:#b45309">' + h(d.vi_sao) + '</div>' : '') +
    (anh ? '<div style="display:flex;gap:8px;flex-wrap:wrap;margin-top:12px">' + anh + '</div><div class="gvt-ghi" style="color:#667085;margin-top:6px">Chạm ảnh để phóng to.</div>' : '') + '</div>' +
    (d.lech.length ? '<div class="card" style="padding:12px 14px;font-size:13.5px;line-height:1.5;color:#b45309"><b>Giấy gửi lại có chỗ khác</b><br>' + d.lech.map(h).join('<br>') + '</div>' : '') +
    (cho ? '' : '<div class="sec">Phiếu xuất kho</div><div class="card" style="padding:12px 14px">' +
      (coPhieu.length ? coPhieu.map(function (p) {
        return '<div data-mthp="' + h(p.ten) + '" role="button" tabindex="0" data-phim="1" style="display:flex;align-items:center;gap:8px;min-height:44px;cursor:pointer"><b style="flex:1;min-width:0;font-size:14.5px">' + h(p.ten) + '</b>' +
          mthChip(p.tt === 'so' ? ['Đã ghi sổ', '#047857', '#ecfdf5'] : ['Chờ ghi sổ', '#b45309', '#fffbeb']) + '<span aria-hidden="true">›</span></div>';
      }).join('') : '<div style="font-size:14px;line-height:1.5;color:#475467">' + h(d.loi_phieu || (d.me_lon && !d.phieu.length ? 'Bánh mẻ lớn đem bán thì trừ kho khi ghi sản xuất, không cần phiếu này. Mẻ chỉ để thử thì chọn kho, hệ thống soạn phiếu xuất.' : !d.kho ? 'Giấy chưa đánh dấu Lấy ở, chọn kho thì hệ thống soạn phiếu.' :
        daBo ? 'Phiếu trước đã bị bỏ.' : 'Chưa có dòng nào đủ chắc để soạn phiếu.')) + '</div>') +
      '<div style="font-size:14px;margin-top:6px"><span style="color:#667085">Kho: </span>' + h(d.kho || 'Chưa chọn') + '</div>' +
      (sua && !coPhieu.length ? '<button class="btn gh" id="mthKho" style="margin-top:10px">' + (d.kho ? 'Đổi kho' : 'Chọn kho') + '</button>' : '') +
      (sua && d.kho && (daBo || d.loi_phieu) ? '<button class="btn gh" id="mthSoan" style="margin-top:8px">Soạn lại phiếu</button>' : '') + '</div>') +
    '<div class="sec">Nguyên liệu đã cân' + (d.tien != null ? ' · ' + mthTien(d) : '') + '</div><div class="card">' +
      (d.dong.length ? d.dong.map(function (x) { return mthDong(x, sua); }).join('') : '<div class="emp" style="padding:18px"><div class="e2">Giấy không có số cân nào.</div></div>') + '</div>' +
    (d.cach_lam || d.ra_duoc || d.bo_di || d.nem.length || d.nhan_xet || d.nguoi ? '<div class="sec">' + (d.me_lon ? 'Chỗ phải chỉnh và kết quả' : 'Cách làm và nếm thử') + '</div><div class="card" style="padding:8px 14px">' +
      hang(d.me_lon ? 'Bếp làm' : 'Người thử', d.nguoi) + hang(d.me_lon ? 'Đã chỉnh' : 'Cách làm', d.cach_lam) + hang('Ra được', d.ra_duoc) + hang('Bỏ đi', d.bo_di) +
      d.nem.map(function (n) { return hang(n.ten, n.chon); }).join('') + hang('Nhận xét', d.nhan_xet) + '</div>' : '') +
    (d.sua_duoc && !coPhieu.some(function (p) { return p.tt === 'so'; }) ? '<button class="btn gh" id="mthBo" style="margin:0 0 10px;color:#b3261e">Bỏ tờ này</button>' : '');
  var b = frame(td, html, cho && d.sua_duoc ? { footer: '<button class="btn" id="mthXep">Chọn món cho tờ này</button>' } : {});
  var lam = async function (ham, tham, cau) {
    if (MTH_BAN) return null;
    MTH_BAN = 1; busy(true);
    try { var r = await api('vagabond.thu_mon.' + ham, Object.assign({ ten: d.ten }, tham)); busy(false); if (cau) toast(cau); return con() ? r : null; }
    catch (e) { busy(false); baoTin(errMsg(e) || 'Chưa lưu được. Thử lại.'); return null; }
    finally { MTH_BAN = 0; }
  };
  b.onclick = function (e) {
    var el;
    if ((el = e.target.closest('[data-mthanh]'))) return rndXemAnh(mthAnh(d.ten, el.getAttribute('data-mthanh')));
    if ((el = e.target.closest('[data-mthp]'))) { var p = el.getAttribute('data-mthp'); return go(function () { return scrXkNbView(p); }); }
    if ((el = e.target.closest('[data-mthd]'))) return mthSuaDong(d, d.dong[+el.getAttribute('data-mthd')], function (r) { if (con()) scrMonThuTo(d.ten, r); });
  };
  var nut = function (id, f) { var n = document.getElementById(id); if (n) n.onclick = f; };
  nut('mthKho', async function () {
    var ds;
    try { ds = await api('vagabond.thu_mon.ds_kho'); } catch (e) { return baoTin(errMsg(e)); }
    sheet('Lấy hàng ở kho nào', ds.map(function (k) { return { value: k.ma, label: k.ten, icon: '🏬' }; }), d.kho, async function (it) {
      var r = await lam('chon_kho', { kho: it.value }); if (r) scrMonThuTo(d.ten, r);
    }, 'tim');
  });
  nut('mthSoan', async function () { var r = await lam('soan_lai', {}); if (r) scrMonThuTo(d.ten, r); });
  nut('mthBo', async function () {
    if (!await confirmSheet('Bỏ tờ này', 'Ảnh và số vẫn giữ để tra lại. Phiếu xuất còn nháp của tờ này cũng bỏ theo.', 'Bỏ tờ', true)) return;
    if (await lam('bo_to', {}, 'Đã bỏ tờ')) back();
  });
  nut('mthXep', function () { return mthXepTo(d, con); });
  return b;
}

/* Xác nhận một dòng: mã và số theo đơn vị kho, hoặc dòng này không lấy từ kho. */
function mthSuaDong(d, x, xong) {
  var chon = x.ma ? { ma: x.ma, ten: x.ten_ma, dvt: x.dvt_kho } : null, kq = [], hen = null, lan = 0;
  var ov = document.createElement('div'); ov.className = 'sh';
  ov.innerHTML = '<div class="shb"><div class="shh"><b>Giấy ghi: ' + h(x.ten + ' ' + x.viet + ' ' + (x.viet.indexOf(x.dvt) < 0 ? x.dvt : '')) + '</b><div class="x" role="button" tabindex="0" data-phim="1" aria-label="Đóng" data-mthx>&times;</div></div>' +
    '<div style="padding:4px 14px 14px"><div class="t2" style="margin:6px 0 4px">Nguyên liệu</div><div data-mthchon></div>' +
    '<input class="tin" data-mthtim placeholder="Tìm nguyên liệu, bán thành phẩm" aria-label="Tìm nguyên liệu" style="margin:8px 0 0;text-align:left;font-size:16px;font-weight:500;padding:0 14px"><div data-mthkq style="max-height:30vh;overflow:auto"></div>' +
    '<div class="t2" style="margin:12px 0 4px">Số lượng đã lấy, <span data-mthdv></span></div>' +
    '<input class="nt" data-mthsl data-oso="1" inputmode="decimal" aria-label="Số lượng" value="' + h(x.sl ? String(x.sl).replace('.', ',') : '') + '" style="width:100%;height:48px;text-align:right;font-size:17px;padding:0 12px">' +
    '<button class="btn" data-mthok style="margin-top:14px">Xác nhận dòng này</button>' +
    '<button class="btn gh" data-mthkhong style="margin-top:8px">Dòng này không lấy từ kho</button></div></div>';
  document.body.appendChild(ov);
  var q = function (s) { return ov.querySelector(s); };
  var dongMa = function (u, i) {
    return '<div class="shi" data-mthu="' + i + '" style="min-height:48px"><span style="flex:1;min-width:0">' + h(u.ten) + '<div style="color:#6b7280;font-size:13px">' + h(u.ma + ' · ' + u.dvt) + '</div></span></div>';
  };
  var ve = function () {
    q('[data-mthchon]').innerHTML = chon ? '<div style="font-size:15px;font-weight:700">' + h(chon.ten) + '</div><div style="color:#6b7280;font-size:13px">' + h(chon.ma) + '</div>' :
      '<div style="font-size:14px;color:#b45309">Chưa rõ là nguyên liệu nào, chọn bên dưới</div>';
    q('[data-mthdv]').textContent = 'tính bằng ' + ((chon && chon.dvt) || 'Gram');
  };
  var veKq = function (ds) { kq = ds; q('[data-mthkq]').innerHTML = ds.map(dongMa).join(''); };
  ve(); if (!chon) veKq(x.chon || []);
  q('[data-mthtim]').oninput = function () {
    var tu = this.value.trim(), nay = ++lan;
    clearTimeout(hen);
    if (tu.length < 2) return veKq(chon ? [] : x.chon || []);
    hen = setTimeout(async function () {
      var r;
      try { r = await api('vagabond.thu_mon.tim_ma', { tu_khoa: tu }); } catch (e) { r = null; }
      if (nay !== lan) return;
      if (r && r.length) return veKq(r);
      kq = []; q('[data-mthkq]').innerHTML = '<div style="padding:10px 0;font-size:13px;color:#6b7280">' + (r ? 'Không thấy nguyên liệu nào.' : 'Chưa tìm được, kiểm mạng rồi gõ lại.') + '</div>';
    }, 300);
  };
  /* Lùi màn khi hộp còn mở thì hộp đóng theo. */
  var dong = function () { removeEventListener('popstate', dong); ov.remove(); };
  addEventListener('popstate', dong);
  var gui = async function (tham) {
    if (MTH_BAN) return;
    MTH_BAN = 1; busy(true);
    try {
      var r = await api('vagabond.thu_mon.xac_dong', Object.assign({ ten: d.ten, i: x.i, viet: x.viet }, tham));
      busy(false); dong(); toast('Đã xác nhận'); xong(r);
    } catch (e) { busy(false); baoTin(errMsg(e) || 'Chưa lưu được. Thử lại.'); }
    finally { MTH_BAN = 0; }
  };
  ov.onclick = function (e) {
    var el;
    if (e.target === ov || e.target.closest('[data-mthx]')) return dong();
    if ((el = e.target.closest('[data-mthu]'))) { chon = kq[+el.getAttribute('data-mthu')]; q('[data-mthtim]').value = ''; veKq([]); return ve(); }
    if (e.target.closest('[data-mthkhong]')) return gui({ khong_xuat: 1 });
    if (e.target.closest('[data-mthok]')) {
      var sl = gvtSoVn(q('[data-mthsl]').value);
      if (!chon) return toast('Chọn nguyên liệu trước.');
      if (!(sl > 0)) return toast('Ghi số lượng đã lấy.');
      return gui({ ma: chon.ma, sl: sl });
    }
  };
}

/* Tờ chờ xem lại: chọn món, rồi nói đây là lần mới hay bản chụp lại của lần đã có. */
async function mthXepTo(d, con) {
  var ds;
  busy(true);
  try { ds = (await api('vagabond.thu_mon.cho_xem')).mon; busy(false); } catch (e) { busy(false); return baoTin(errMsg(e)); }
  var gui = async function (tham) {
    if (MTH_BAN) return;
    MTH_BAN = 1; busy(true);
    try { var r = await api('vagabond.thu_mon.xep_to', Object.assign({ ten: d.ten }, tham)); busy(false); toast('Đã xếp vào món'); if (con()) go(function () { return scrMonThuTo(r.ten); }, true); }
    catch (e) { busy(false); baoTin(errMsg(e) || 'Chưa lưu được. Thử lại.'); }
    finally { MTH_BAN = 0; }
  };
  var items = ds.map(function (m) { return { value: m.name, label: m.ten_mon, icon: '🧪' }; });
  items.sort(function (a, b) { return (b.value === d.mon) - (a.value === d.mon); });
  /* Phiếu mẻ lớn bị che mã: số đã nhân lên, nên chỉ xếp được vào một phiếu mẻ lớn đã in. */
  sheet('Giấy này là món nào', (d.me_lon ? [] : [{ value: '', label: 'Món thử mới' + (d.ten_giay ? ': ' + d.ten_giay : ''), phu: 'Chưa có trong danh sách', icon: '➕' }]).concat(items), d.mon, async function (it) {
    if (!it.value) {
      var ten = d.ten_giay || await promptSheet('Tên món thử', 'Ví dụ: Tart chanh dây size 16');
      return ten ? gui({ ten_moi: ten }) : null;
    }
    var c;
    busy(true);
    try { c = await api('vagabond.thu_mon.cac_lan', { mon: it.value }); busy(false); } catch (e) { busy(false); return baoTin(errMsg(e)); }
    var cac = c.ds.concat(c.to_cho, c.me_lon || [], c.me_cho || []).sort(function (a, b) { return (a.me_lon || 0) - (b.me_lon || 0) || b.lan - a.lan; });
    if (d.me_lon) cac = cac.filter(function (x) { return x.me_lon; });
    if (!cac.length) return d.me_lon ? baoTin('Món này chưa in phiếu mẻ lớn nào. Chọn món khác, hoặc bỏ tờ này.') : gui({ mon: it.value });
    sheet(d.me_lon ? 'Giấy này là phiếu mẻ lớn nào' : 'Giấy này là lần nào', (d.me_lon ? [] : [{ value: '', label: 'Một lần thử mới', phu: 'Chưa có trong các lần bên dưới', icon: '➕' }]).concat(cac.map(function (x) {
      return { value: x.ten, label: (x.me_lon ? 'Mẻ lớn ' : 'Lần ') + x.lan + ' · ' + mthNgay(x.ngay), phu: (x.cu ? 'Công thức cũ. ' : '') + 'Chụp lại, hoặc ghi thêm vào tờ này', icon: '🔁' };
    })), null, function (l) { return gui(l.value ? { lan_cu: l.value } : { mon: it.value }); }, mthTim(cac));
  }, 'tim');
}

/* Màn con của scrMonThu: tờ máy chưa xếp được vào món nào và ảnh chưa đọc được. */
async function scrMonThuCho() {
  gvtCss();
  var td = 'Tờ chờ xem lại', con = vgbManNay(scrMonThuCho), d;
  frame(td, '<div class="emp"><div class="e1">⏳</div><div>Đang mở...</div></div>');
  try { d = await api('vagabond.thu_mon.cho_xem'); } catch (e) { return con() ? mthLoi(td, e, scrMonThuCho) : null; }
  if (!con()) return null;
  var b = frame(td, (d.to.length + d.anh.length ? '' : '<div class="emp"><div class="e1">✅</div><div class="e2">Không còn tờ nào chờ xem lại.</div></div>') +
    (d.to.length ? '<div class="sec">Chưa rõ món hay lần thử</div><div class="card">' + d.to.map(function (x) {
      return '<div class="gvt-the" data-mthlan="' + h(x.ten) + '"><div class="gvt-dau"><img src="' + h(mthAnh(x.ten, 1)) + '" alt="" loading="lazy" style="width:56px;height:74px;object-fit:cover;border-radius:10px;border:1px solid #d7dce5">' +
        '<div class="gvt-th"><div class="gvt-ten">' + h(x.ten_giay || 'Giấy không ghi tên món') + '</div><div class="gvt-chips">' + mthChip(['Chờ xem lại', '#b45309', '#fffbeb']) +
        '<span class="gvt-c">' + mthNgay(x.ngay) + '</span></div><div class="gvt-ghi" style="color:#475467">' + h(x.vi_sao) + '</div></div></div></div>';
    }).join('') + '</div>' : '') +
    (d.anh.length ? '<div class="sec">Ảnh chưa đọc được</div><div class="card">' + d.anh.map(function (x) {
      return '<div class="gvt-the" style="cursor:default"><div class="gvt-dau"><img data-mthanh="' + h(x.ten) + '" src="' + h(mthAnh(x.ten, 1)) + '" alt="Ảnh giấy" loading="lazy" style="width:56px;height:74px;object-fit:cover;border-radius:10px;border:1px solid #d7dce5;cursor:zoom-in">' +
        '<div class="gvt-th"><div class="gvt-ten">' + x.so_anh + ' ảnh gửi lúc ' + h(x.luc.slice(11) + ' ngày ' + mthNgay(x.luc)) + '</div><div class="gvt-ghi" style="color:#475467">' + h(x.loi) + '</div></div></div>' +
        (d.sua_duoc ? '<div style="display:flex;gap:8px;margin-top:10px"><button class="btn gh" data-mthdoc="' + h(x.ten) + '" style="flex:1;margin:0">Đọc lại</button>' +
          '<button class="btn gh" data-mthbo="' + h(x.ten) + '" style="flex:1;margin:0;color:#b3261e">Bỏ ảnh này</button></div>' : '') + '</div>';
    }).join('') + '</div>' : ''));
  var lam = async function (ham, ten, cau) {
    if (MTH_BAN) return;
    MTH_BAN = 1; busy(true);
    try { await api('vagabond.thu_mon.' + ham, { ten: ten }); busy(false); toast(cau); if (con()) scrMonThuCho(); }
    catch (e) { busy(false); baoTin(errMsg(e) || 'Chưa lưu được. Thử lại.'); }
    finally { MTH_BAN = 0; }
  };
  b.onclick = function (e) {
    var el;
    if ((el = e.target.closest('[data-mthanh]'))) return rndXemAnh(mthAnh(el.getAttribute('data-mthanh'), 1));
    if ((el = e.target.closest('[data-mthdoc]'))) return lam('doc_lai', el.getAttribute('data-mthdoc'), 'Hệ thống đọc lại trong khoảng 10 phút');
    if ((el = e.target.closest('[data-mthbo]'))) return lam('bo_to', el.getAttribute('data-mthbo'), 'Đã bỏ');
    if ((el = e.target.closest('[data-mthlan]'))) { var ten = el.getAttribute('data-mthlan'); return go(function () { return scrMonThuTo(ten); }); }
  };
  return b;
}
