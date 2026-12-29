/* ==================== v702 Đánh giá thử việc (nhân sự đợt 1c) ====================

Anh Việt chốt 30/11/2026: trưởng bộ phận (người đề xuất onboard) chấm, Kế toán hoặc giám
đốc duyệt, duyệt xong xem trước email rồi bấm Gửi Phòng Nhân sự. Phòng Nhân sự bấm Đã ký
hợp đồng (chưa có tài khoản Phòng Nhân sự thì Kế toán hoặc giám đốc ghi nhận thay).

Kết quả chỉ Đạt hoặc Không đạt: Bộ luật Lao động 2019 cho thử việc một lần, không gia hạn.
Mọi luật bước và quyền nằm ở máy chủ (vagabond/thu_viec.py, kiem_viec); màn này vẽ theo
`quyen` máy chủ trả về. Codex #636: ô đang chấm, đang gõ tự lưu nháp trên máy như mọi màn
lập phiếu (48-ban-soan-do.js, sdKhai 'thu_viec'); màn ghép lại từ dgKhoiPhuc lúc dựng. */

var DG_BUOC = [
  { t: 'Chấm', tt: ['Chờ duyệt', 'Đã duyệt', 'Đã gửi Phòng Nhân sự', 'Hoàn tất'] },
  { t: 'Duyệt', tt: ['Đã duyệt', 'Đã gửi Phòng Nhân sự', 'Hoàn tất'] },
  { t: 'Gửi', tt: ['Đã gửi Phòng Nhân sự', 'Hoàn tất'] },
  { t: 'Hợp đồng', tt: ['Hoàn tất'] }
];
var DG_KQ = [
  { v: 'Đạt', p: 'Đề nghị Phòng Nhân sự ký hợp đồng lao động chính thức.' },
  { v: 'Không đạt', p: 'Kết thúc thử việc. Luật chỉ cho thử việc một lần, không gia hạn.' }
];
var dgTay = null;     /* phiếu đang sửa trên màn (ô đã gõ, điểm đã chọn) */
var dgSuaLai = false; /* người chấm bấm Sửa ở phiếu đã gửi duyệt */
var dgKhoiPhuc = null; /* bản nháp trên máy (48-ban-soan-do.js) chờ ghép vào màn lúc dựng */

/* Màu chip (máy chủ trả 'r', 'y', 'b', 'g', 'x'): x xám cho kết thúc thử việc. */
function dgChip(chu, mau) {
  if (mau === 'x') {
    return '<span data-obchip="x" style="display:inline-block;background:#f2f4f7;color:var(--ui-text-2,#475467);border-radius:var(--ui-r-999,999px);' +
      'padding:4px 12px;font-size:13px;font-weight:700;white-space:nowrap">' + h(chu) + '</span>';
  }
  return obChip(chu, mau);
}
/* THUẦN: điểm trung bình các tiêu chí đã chấm, một chữ số thập phân, làm tròn nửa lên bằng số
   nguyên (Codex #636: Math.round và round của Python lệch ở 3,25). Cùng luật thu_viec.diem_tb. */
function dgTb(diem) {
  var ds = (diem || []).filter(function (x) { return x && +x.diem; }).map(function (x) { return +x.diem; });
  if (!ds.length) return null;
  var tong = ds.reduce(function (a, b) { return a + b; }, 0), n = ds.length;
  return Math.floor((tong * 20 + n) / (2 * n)) / 10;
}
/* THUẦN: câu còn thiếu trước khi gửi duyệt (máy chủ kiểm lại ở thu_viec.chuan_phieu). */
function dgThieu(s) {
  var thieu = (s.diem || []).filter(function (x) { return !+x.diem; }).map(function (x) { return x.ten.toLowerCase(); });
  if (thieu.length) return 'Còn chưa chấm: ' + thieu.join(', ') + '.';
  if (!s.ket_qua) return 'Chọn kết quả thử việc: Đạt hoặc Không đạt.';
  var thap = (s.diem || []).some(function (x) { return +x.diem <= 2; });
  if ((s.ket_qua === 'Không đạt' || thap) && String(s.nhan_xet || '').trim().length < 10) return 'Ghi nhận xét (ít nhất 10 ký tự) khi Không đạt hoặc có tiêu chí dưới 3 điểm.';
  if (s.ket_qua === 'Đạt' && !s.ngay_chinh_thuc) return 'Chọn ngày bắt đầu hợp đồng chính thức.';
  if (s.ket_qua === 'Đạt' && !+s.luong_chinh_thuc) return 'Ghi lương chính thức.';
  if (s.ket_qua === 'Không đạt' && !s.ngay_lam_cuoi) return 'Chọn ngày làm việc cuối.';
  return '';
}
function dgDocO(k) {
  var s = dgTay; if (!s) return s;
  var g = function (id) { var el = k.querySelector('#' + id); return el ? el.value : null; };
  var v = g('dg_nhan_xet'); if (v != null) s.nhan_xet = v;
  v = g('dg_ngay_ct'); if (v != null) s.ngay_chinh_thuc = v;
  v = g('dg_ngay_cuoi'); if (v != null) s.ngay_lam_cuoi = v;
  v = g('dg_luong'); if (v != null) s.luong_chinh_thuc = obSoTien(v);
  v = g('dg_ten_pc'); if (v != null) s.ten_phu_cap = v.trim();
  v = g('dg_pc'); if (v != null) s.phu_cap = obSoTien(v);
  return s;
}

/* Codex #636 vòng 2: lưu xong (Lưu nháp, Gửi duyệt, Duyệt...) mở lại màn qua bản bọc của 48 với
   kết quả máy chủ vừa trả, để bản nháp tự lưu theo dõi lại phần sửa tiếp (như crmCdSan, 58). */
var dgSan = null;

async function scrDgtv(ma, onboard, tuNhanVien) {
  if (tuNhanVien && qvChan('NSNV', 'Nhân viên')) return;
  var tieuDe = 'Đánh giá thử việc';
  var kq;
  if (ma && dgSan && dgSan.ma === ma) { kq = dgSan; dgSan = null; dgTay = null; dgSuaLai = false; dgVe(kq); return; }
  dgSan = null;
  frame(tieuDe, '<div class="emp"><div class="e1">⏳</div><div>Đang mở phiếu đánh giá thử việc...</div></div>');
  try { kq = ma ? await api(tuNhanVien ? 'vagabond.thu_viec.xem_nsnv' : 'vagabond.thu_viec.xem', { ma: ma }) : await api('vagabond.thu_viec.mo', { onboard: onboard }); }
  catch (e) {
    var k0 = frame(tieuDe, '<div class="emp"><div class="e1">⚠️</div><div>' + h(errMsg(e)) + '</div>' +
      '<button type="button" class="btn gh" data-dgthu="1" style="margin:16px auto 0;width:auto;padding:0 16px;min-height:44px">Thử lại</button></div>');
    k0.onclick = function (ev) { if (ev.target.closest('[data-dgthu]')) go(function () { return scrDgtv(ma, onboard, tuNhanVien); }, true); };
    return;
  }
  dgTay = null; dgSuaLai = false;
  dgVe(kq);
}

function dgVe(kq) {
  var q = kq.quyen || {}, tt = kq.trang_thai || 'Chờ đánh giá';
  /* Bản nháp đang sửa lại phiếu đã gửi duyệt thì mở lại đúng chế độ sửa. */
  var nhap = dgKhoiPhuc && dgKhoiPhuc.ma === kq.ma ? dgKhoiPhuc : null;
  dgKhoiPhuc = null;
  if (nhap && +nhap._sua_lai && q.gui_duyet) dgSuaLai = true;
  var moSua = (tt === 'Chờ đánh giá' || tt === 'Trả lại') ? !!q.luu : (dgSuaLai && !!q.gui_duyet);
  if (!moSua) dgTay = null;
  else {
    if (!dgTay || dgTay.ma !== kq.ma) dgTay = Object.assign({ ma: kq.ma }, JSON.parse(JSON.stringify(kq.phieu || {})));
    if (nhap) dgTay = Object.assign(dgTay, JSON.parse(JSON.stringify(nhap)));
    dgTay._sua_lai = dgSuaLai ? 1 : 0;
  }
  var s = dgTay || kq.phieu || {};
  var nhan = kq.nhan || [tt, 'y'];
  var buoc = DG_BUOC.map(function (b, i) {
    var xong = b.tt.indexOf(tt) >= 0;
    return '<div style="flex:1 1 0;min-width:0;text-align:center"><div style="width:28px;height:28px;border-radius:50%;margin:0 auto 4px;display:flex;align-items:center;justify-content:center;' +
      'font-size:13px;font-weight:700;' + (xong ? 'background:#0d9488;color:#fff' : 'background:#f2f4f7;color:var(--ui-text-3,#98a2b3)') + '">' + (xong ? '✓' : (i + 1)) + '</div>' +
      '<div style="font-size:13px;color:' + (xong ? '#0f766e' : '#667085') + ';font-weight:700">' + b.t + '</div></div>';
  }).join('');
  var han = kq.han || ['', ''];
  var dau = '<div class="card" style="padding:16px">' +
    '<div style="font-size:20px;font-weight:700;color:var(--ui-ink,#101828);overflow-wrap:anywhere">' + h(s.ho_ten || '') + '</div>' +
    '<div style="font-size:13px;color:var(--ui-text-2,#475467);margin-top:4px;line-height:1.5">' +
    h([s.ten_bo_phan, s.truong_bo_phan ? 'trưởng bộ phận ' + s.truong_bo_phan : ''].filter(Boolean).join(' · ')) + '</div>' +
    '<div style="font-size:13px;color:var(--ui-text-2,#475467);margin-top:4px">Thử việc ' + h(obDmy(s.ngay_bat_dau)) + ' tới ' + h(obDmy(s.het_thu_viec)) +
    (kq.nguoi_danh_gia ? ' · người chấm ' + h(kq.nguoi_danh_gia) : '') + '</div>' +
    ((tt === 'Chờ đánh giá' || tt === 'Trả lại') && han[1] && han[0] !== 'cho_lam' ?
      '<div data-dghan="1" style="font-size:13px;font-weight:700;margin-top:4px;color:' + (han[0] === 'qua_han' ? '#b42318' : '#92400e') + '">' + h(han[1]) + '</div>' : '') +
    '<div style="margin-top:8px;display:flex;flex-direction:row;flex-wrap:wrap;gap:6px">' + dgChip(nhan[0], nhan[1]) +
    (kq.email_tt === 'loi' ? dgChip('Gửi chưa được', 'r') : '') + '</div>' +
    '<div style="display:flex;flex-direction:row;gap:4px;margin-top:12px">' + buoc + '</div></div>';
  if (tt === 'Trả lại' && kq.ly_do_tra_lai) {
    dau += '<div class="card" style="padding:12px 16px;background:#fef3f2;border:1px solid #fecdca"><div style="font-size:13px;color:#b42318;font-weight:700">' +
      h(kq.tra_lai_boi || 'Người duyệt') + ' trả lại</div><div style="font-size:15px;color:var(--ui-ink,#101828);margin-top:4px;white-space:pre-line">' + h(kq.ly_do_tra_lai) + '</div></div>';
  }
  var muc = function (t) { return '<div style="font-size:13px;font-weight:700;letter-spacing:.08em;color:var(--ui-text-3,#667085);margin-top:12px">' + t + '</div>'; };
  var nhanO = function (t, phu) { return '<div style="font-size:13px;font-weight:700;color:var(--ui-text-2,#344054);margin:12px 0 4px">' + t + '</div>' + (phu ? '<div style="font-size:13px;color:var(--ui-text-2,#475467);margin:-4px 0 4px">' + phu + '</div>' : ''); };
  var xem = function (t, v) {
    return '<div style="display:flex;flex-direction:row;justify-content:space-between;gap:10px;padding:8px 0;border-top:1px solid #f2f4f7;font-size:15px">' +
      '<span style="color:var(--ui-text-2,#475467)">' + t + '</span><b style="text-align:right;overflow-wrap:anywhere">' + h(v || 'Chưa có') + '</b></div>';
  };
  var thang = kq.thang_diem || {};
  var tb = dgTb(s.diem);
  /* Tiêu chí: năm chip 1 tới 5, chữ của điểm đang chọn ngay dưới. */
  var tc = (s.diem || []).map(function (x, i) {
    var chon = +x.diem || 0;
    /* Chỉ xem: một dòng gọn cho mỗi tiêu chí, khỏi năm nút không bấm được chiếm chỗ. */
    if (!moSua) {
      return '<div data-dgxem="' + i + '" style="display:flex;flex-direction:row;justify-content:space-between;gap:10px;align-items:center;min-height:44px;padding:8px 0;border-top:1px solid #f2f4f7">' +
        '<div style="font-size:15px;color:var(--ui-ink,#101828);min-width:0">' + h(x.ten) + '</div>' +
        '<div style="font-size:15px;font-weight:700;white-space:nowrap;color:' + (chon ? (chon <= 2 ? '#b42318' : '#0f766e') : 'var(--ui-text-3,#98a2b3)') + '">' +
        (chon ? chon + ' · ' + h(thang[chon] || '') : 'Chưa chấm') + '</div></div>';
    }
    var chip = [1, 2, 3, 4, 5].map(function (n) {
      var on = chon === n;
      return '<button type="button" ' + (moSua ? 'data-dgdiem="' + i + ':' + n + '" ' : 'disabled ') + 'aria-label="' + h(x.ten) + ' ' + n + ' điểm, ' + h(thang[n] || '') + '"' + (on ? ' aria-pressed="true"' : '') +
        ' style="flex:1 1 0;min-width:0;min-height:44px;margin:0;border-radius:12px;font-size:17px;font-weight:700;cursor:' + (moSua ? 'pointer' : 'default') + ';' +
        (on ? 'background:#0d9488;border:1.5px solid #0d9488;color:#fff' : 'background:#fff;border:1.5px solid #d0d5dd;color:var(--ui-text-2,#344054)') + '">' + n + '</button>';
    }).join('');
    return '<div style="padding:12px 0;border-top:1px solid #f2f4f7"><div style="display:flex;flex-direction:row;justify-content:space-between;gap:8px;align-items:baseline">' +
      '<div style="font-size:15px;font-weight:700;color:var(--ui-ink,#101828);min-width:0">' + h(x.ten) + '</div>' +
      '<div data-dgchu="' + i + '" style="font-size:13px;font-weight:700;white-space:nowrap;color:' + (chon ? (chon <= 2 ? '#b42318' : '#0f766e') : 'var(--ui-text-3,#98a2b3)') + '">' +
      (chon ? chon + ' · ' + h(thang[chon] || '') : 'Chưa chấm') + '</div></div>' +
      '<div style="display:flex;flex-direction:row;gap:6px;margin-top:8px">' + chip + '</div></div>';
  }).join('');
  var the = '<div class="card" style="padding:4px 16px 12px">' + muc('TIÊU CHÍ') +
    '<div style="font-size:13px;color:var(--ui-text-2,#475467);margin-top:4px;line-height:1.5">1 Chưa đạt · 2 Cần cố gắng · 3 Đạt · 4 Tốt · 5 Rất tốt</div>' + tc +
    '<div data-dgtb="1" style="display:flex;flex-direction:row;justify-content:space-between;padding:12px 0 0;border-top:1px solid #eaecf0;font-size:15px">' +
    '<span style="color:var(--ui-text-2,#475467)">Điểm trung bình</span><b>' + (tb == null ? 'Chưa chấm' : String(tb).replace('.', ',') + ' / 5') + '</b></div></div>';
  var nx;
  if (moSua) {
    nx = '<div class="card" style="padding:4px 16px 16px">' + muc('NHẬN XÉT') +
      nhanO('Nhận xét của trưởng bộ phận', 'Bắt buộc khi Không đạt hoặc có tiêu chí dưới 3 điểm.') +
      '<textarea class="nt" id="dg_nhan_xet" rows="3" maxlength="2000" placeholder="Điểm mạnh, việc cần cải thiện">' + h(s.nhan_xet || '') + '</textarea></div>';
  } else {
    nx = s.nhan_xet ? '<div class="card" style="padding:4px 16px 12px">' + muc('NHẬN XÉT') +
      '<div style="font-size:15px;color:var(--ui-ink,#101828);margin-top:8px;white-space:pre-line;overflow-wrap:anywhere">' + h(s.nhan_xet) + '</div></div>' : '';
  }
  var kqHtml;
  if (moSua) {
    var chipKq = DG_KQ.map(function (x) {
      var on = s.ket_qua === x.v, mau = x.v === 'Đạt' ? '#0d9488' : '#b42318';
      return '<button type="button" data-dgkq="' + h(x.v) + '"' + (on ? ' aria-pressed="true"' : '') + ' style="flex:1 1 0;min-width:0;min-height:64px;margin:0;border-radius:14px;padding:10px 12px;text-align:left;cursor:pointer;' +
        (on ? 'background:' + mau + ';border:1.5px solid ' + mau + ';color:#fff' : 'background:#fff;border:1.5px solid #d0d5dd;color:var(--ui-ink,#101828)') + '">' +
        '<div style="font-size:17px;font-weight:700">' + (x.v === 'Đạt' ? '✓ ' : '✕ ') + h(x.v) + '</div>' +
        '<div style="font-size:13px;margin-top:4px;line-height:1.4;' + (on ? 'color:#fff' : 'color:var(--ui-text-2,#475467)') + '">' + h(x.p) + '</div></button>';
    }).join('');
    var o = function (id, gt, them) { return '<input class="nt" id="' + id + '" style="height:46px" value="' + h(gt == null ? '' : gt) + '"' + (them || '') + '>'; };
    var nhanh = '';
    if (s.ket_qua === 'Đạt') {
      var chipTh = (kq.thoi_han_chon || []).map(function (t) {
        return posChipNut('data-dgth="' + h(t) + '"', h(t), (s.thoi_han_hd || kq.thoi_han_chon[0]) === t, false, '#0d9488').replace('style="', 'style="min-height:44px;');
      }).join('');
      nhanh = nhanO('Ngày bắt đầu hợp đồng chính thức', 'Mặc định ngày ngay sau ngày hết thử việc.') + o('dg_ngay_ct', s.ngay_chinh_thuc, ' type="date"') +
        nhanO('Lương chính thức', 'Đồng một tháng. Điền sẵn từ phiếu onboard, sửa nếu đổi.') + o('dg_luong', obTienO(s.luong_chinh_thuc), ' data-oso="tien" inputmode="numeric" placeholder="Ví dụ 7.000.000"') +
        '<div style="display:grid;grid-template-columns:1fr 1fr;gap:10px"><div>' + nhanO('Tên phụ cấp') + o('dg_ten_pc', s.ten_phu_cap, ' maxlength="140" placeholder="Xe máy cá nhân"') + '</div>' +
        '<div>' + nhanO('Phụ cấp') + o('dg_pc', obTienO(s.phu_cap), ' data-oso="tien" inputmode="numeric" placeholder="0"') + '</div></div>' +
        nhanO('Thời hạn hợp đồng đề nghị', 'Phòng Nhân sự làm hợp đồng theo mục này. Chưa rõ thì để Theo Phòng Nhân sự.') + kmHangChip(chipTh);
    } else if (s.ket_qua === 'Không đạt') {
      nhanh = nhanO('Ngày làm việc cuối', 'Mặc định ngày hết thử việc.') + o('dg_ngay_cuoi', s.ngay_lam_cuoi || s.het_thu_viec, ' type="date"');
    }
    kqHtml = '<div class="card" style="padding:4px 16px 16px">' + muc('KẾT QUẢ') +
      '<div style="display:flex;flex-direction:row;gap:8px;margin-top:8px">' + chipKq + '</div>' + nhanh + '</div>';
  } else {
    kqHtml = s.ket_qua ? '<div class="card" style="padding:4px 16px 12px">' + muc('KẾT QUẢ') + '<div style="height:4px"></div>' +
      xem('Kết quả thử việc', s.ket_qua) +
      (s.ket_qua === 'Đạt' ? xem('Hợp đồng chính thức từ', obDmy(s.ngay_chinh_thuc)) + xem('Lương chính thức', s.luong_chinh_thuc ? money(s.luong_chinh_thuc) + ' đ' : '') +
        (+s.phu_cap ? xem('Phụ cấp ' + (s.ten_phu_cap || '').toLowerCase(), money(s.phu_cap) + ' đ') : '') + xem('Thời hạn hợp đồng', s.thoi_han_hd) :
        xem('Ngày làm việc cuối', obDmy(s.ngay_lam_cuoi))) + '</div>' : '';
  }
  var mail = '';
  if (['Đã duyệt', 'Đã gửi Phòng Nhân sự', 'Hoàn tất'].indexOf(tt) >= 0 && kq.xem_truoc && kq.xem_truoc.tieu_de) {
    mail = '<div class="card" style="padding:12px 16px"><div style="font-size:13px;font-weight:700;letter-spacing:.08em;color:var(--ui-text-3,#667085)">EMAIL GỬI PHÒNG NHÂN SỰ</div>' +
      '<div style="font-size:13px;color:var(--ui-text-2,#475467);margin:6px 0">Tới: ' + h((kq.email_pns || []).join(', ') || 'chưa có email, điền ở Cài đặt nhân sự') + '</div>' +
      '<div data-dgmail="1" style="font-size:13px;line-height:1.55;background:#f9fafb;border:1px solid #eaecf0;border-radius:10px;padding:10px;white-space:pre-line;overflow-wrap:anywhere">' +
      '<b>' + h(kq.xem_truoc.tieu_de) + '</b>\n' + h(kq.xem_truoc.than || '') + '</div>' +
      '<div style="font-size:13px;color:var(--ui-text-2,#475467);margin-top:6px">Email không gửi điểm từng tiêu chí và nhận xét.</div></div>';
  }
  var nk = kq.nhat_ky || [];
  var nkHtml = nk.length ? '<div class="card" style="padding:8px 16px"><div style="font-size:13px;font-weight:700;letter-spacing:.08em;color:var(--ui-text-3,#667085);margin:4px 0">NHẬT KÝ</div>' +
    nk.slice(0, 3).concat(nk.length > 3 ? [{ viec: 'và ' + (nk.length - 3) + ' dòng trước', nguoi: '', luc: '', ghi_chu: '' }] : []).map(function (x) {
      return '<div style="font-size:13px;color:var(--ui-text-2,#344054);padding:8px 0;border-top:1px solid #f2f4f7;overflow-wrap:anywhere">' +
        h([x.luc ? obDmy(x.luc) + ' ' + String(x.luc).slice(11, 16) : '', x.nguoi, x.viec].filter(Boolean).join(' · ')) +
        (x.ghi_chu ? '<div style="color:var(--ui-text-3,#667085)">' + h(x.ghi_chu) + '</div>' : '') + '</div>';
    }).join('') + '</div>' : '';
  /* Nút: một nút chính dính đáy, nút phụ viền; chỉ hiện đúng nút máy chủ cho phép. */
  var nut = [];
  var nutPhu = function (attr, chu) { return '<button type="button" class="btn gh" ' + attr + ' style="margin:0;flex:1 1 0;min-height:48px">' + chu + '</button>'; };
  var nutChinh = function (attr, chu) { return '<button type="button" class="btn" ' + attr + ' style="margin:0;flex:1 1 0;min-height:48px">' + chu + '</button>'; };
  var ghiChu = '';
  if (moSua) {
    if (q.luu && (tt === 'Chờ đánh giá' || tt === 'Trả lại')) nut.push(nutPhu('data-dgluu="1"', 'Lưu nháp'));
    if (q.gui_duyet) nut.push(nutChinh('data-dggui="1"', tt === 'Chờ đánh giá' || tt === 'Trả lại' ? 'Gửi duyệt' : 'Gửi duyệt lại'));
  } else if (tt === 'Chờ duyệt' && (q.duyet || q.tra_lai)) {
    nut.push(nutPhu('data-dgtralai="duyet"', 'Trả lại'));
    nut.push(nutChinh('data-dgduyet="1"', 'Duyệt'));
  } else if (tt === 'Đã duyệt' && q.gui) {
    nut.push(nutPhu('data-dgchep="1"', 'Chép để dán Zalo'));
    nut.push(nutChinh('data-dgpns="gui"', 'Gửi Phòng Nhân sự'));
    if (!+kq.co_email_pns) ghiChu = 'Chưa có email Phòng Nhân sự. Kế toán hoặc giám đốc điền ở Nhân sự, Cài đặt nhân sự rồi mới gửi được.';
  } else if (tt === 'Đã gửi Phòng Nhân sự' && (q.pns_xong || q.pns_tra_lai)) {
    nut.push(nutPhu('data-dgtralai="pns"', +kq.ghi_nhan_thay ? 'Ghi nhận trả lại' : 'Trả lại'));
    nut.push(nutChinh('data-dgxong="1"', s.ket_qua === 'Đạt' ? (+kq.ghi_nhan_thay ? 'Ghi nhận đã ký hợp đồng' : 'Đã ký hợp đồng') :
      (+kq.ghi_nhan_thay ? 'Ghi nhận đã kết thúc' : 'Đã kết thúc thử việc')));
    if (+kq.ghi_nhan_thay) ghiChu = 'Chưa có tài khoản Phòng Nhân sự: khi Phòng Nhân sự báo đã ký hợp đồng (hoặc trả lại), bấm ghi nhận đúng câu trả lời của họ.';
  } else if (tt === 'Đã gửi Phòng Nhân sự') {
    ghiChu = 'Đang chờ Phòng Nhân sự làm hợp đồng.';
  } else if (tt === 'Hoàn tất') {
    ghiChu = s.ket_qua === 'Đạt' ? 'Đã ký hợp đồng chính thức. Hồ sơ Nhân viên ghi ngày chính thức.' : 'Đã kết thúc thử việc. Hồ sơ Nhân viên ghi nghỉ việc từ ngày làm việc cuối.';
  }
  /* Người chấm sửa phiếu đã gửi duyệt hoặc đã duyệt: phải gửi duyệt lại. */
  var suaLai = !moSua && q.gui_duyet && (tt === 'Chờ duyệt' || tt === 'Đã duyệt');
  var html = dau + the + nx + kqHtml + mail +
    (ghiChu ? '<div style="font-size:13px;color:var(--ui-text-2,#475467);margin:4px 16px 12px;line-height:1.5">' + h(ghiChu) + '</div>' : '') + nkHtml +
    (suaLai ? '<div style="margin:8px 16px"><button type="button" class="btn gh" data-dgsualai="1" style="margin:0;min-height:48px">Sửa đánh giá</button></div>' : '') +
    '<div style="height:20px"></div>';
  var k = frame('Đánh giá thử việc', html, nut.length ? { footer: '<div style="display:flex;flex-direction:row;gap:8px">' + nut.join('') + '</div>' } : {});
  var veLai = function () { dgVe(kq); };
  var sau = function (moi, xong) {
    busy(false);
    if (moi && +moi.xung_dot) toast('Phiếu vừa được người khác cập nhật. Đã mở bản mới nhất.', 4500);
    else if (moi && +moi.da_xu_ly) toast('Phiếu đã được người khác xử lý trước.', 4500);
    else toast(xong, 3500);
    dgTay = null; dgSuaLai = false;
    if (moi && moi.ma) { dgSan = moi; return go(function () { return scrDgtv(moi.ma); }, true); }
    dgVe(moi);
  };
  var goi = async function (method, args, xong) {
    busy(true);
    try { sau(await api(method, Object.assign({ ma: kq.ma, ban_luu: kq.ban_luu }, args)), xong); }
    catch (e) { busy(false); toast(errMsg(e), 5500); }
  };
  k.oninput = function (e) {
    if (!dgTay || !e.target.id || e.target.id.indexOf('dg_') !== 0) return;
    dgDocO(k);
  };
  var bam = async function (e) {
    var t;
    if ((t = e.target.closest('[data-dgdiem]'))) {
      dgDocO(k);
      var p = t.getAttribute('data-dgdiem').split(':');
      dgTay.diem[+p[0]].diem = +p[1];
      veLai(); return;
    }
    if ((t = e.target.closest('[data-dgkq]'))) {
      dgDocO(k);
      dgTay.ket_qua = t.getAttribute('data-dgkq');
      if (dgTay.ket_qua === 'Không đạt' && !dgTay.ngay_lam_cuoi) dgTay.ngay_lam_cuoi = dgTay.het_thu_viec;
      veLai(); return;
    }
    if ((t = e.target.closest('[data-dgth]'))) { dgDocO(k); dgTay.thoi_han_hd = t.getAttribute('data-dgth'); veLai(); return; }
    if (e.target.closest('[data-dgsualai]')) { dgSuaLai = true; dgTay = null; veLai(); return; }
    if ((t = e.target.closest('[data-dgluu],[data-dggui]'))) {
      dgDocO(k);
      var gui = t.hasAttribute('data-dggui');
      if (gui) {
        var thieu = dgThieu(dgTay);
        if (thieu) { toast(thieu, 5000); return; }
        if (tt !== 'Chờ đánh giá' && tt !== 'Trả lại' &&
          !(await confirmSheet('Gửi duyệt lại?', 'Phiếu về Chờ duyệt. Kế toán hoặc giám đốc duyệt lại rồi mới gửi Phòng Nhân sự.', 'Gửi duyệt lại'))) return;
      }
      return goi('vagabond.thu_viec.luu', { du_lieu: JSON.stringify(dgTay), gui: gui ? 1 : 0 },
        gui ? 'Đã gửi duyệt. Kế toán hoặc giám đốc duyệt trong Việc cần làm.' : 'Đã lưu nháp đánh giá.');
    }
    if (e.target.closest('[data-dgduyet]')) return goi('vagabond.thu_viec.duyet', {}, 'Đã duyệt. Bấm Gửi Phòng Nhân sự để gửi email.');
    if ((t = e.target.closest('[data-dgtralai]'))) {
      var ld = await promptSheet('Lý do trả lại', 'Ví dụ: chưa ghi nhận xét, sai ngày bắt đầu hợp đồng');
      if (ld == null) return;
      return goi(t.getAttribute('data-dgtralai') === 'pns' ? 'vagabond.thu_viec.pns_tra_lai' : 'vagabond.thu_viec.tra_lai', { ly_do: ld }, 'Đã trả lại phiếu cho trưởng bộ phận.');
    }
    if (e.target.closest('[data-dgpns]')) {
      if (!(await confirmSheet('Gửi Phòng Nhân sự?', 'Email kết quả thử việc đi tới ' + ((kq.email_pns || []).join(', ') || 'Phòng Nhân sự') + '.', 'Gửi Phòng Nhân sự'))) return;
      return goi('vagabond.thu_viec.gui', {}, 'Đã gửi Phòng Nhân sự.');
    }
    if (e.target.closest('[data-dgxong]')) {
      var dat = s.ket_qua === 'Đạt';
      if (!(await confirmSheet(dat ? 'Xác nhận đã ký hợp đồng?' : 'Xác nhận đã kết thúc thử việc?',
        dat ? 'Hồ sơ Nhân viên ghi ngày chính thức ' + obDmy(s.ngay_chinh_thuc) + '.' : 'Hồ sơ Nhân viên ghi nghỉ việc từ ' + obDmy(s.ngay_lam_cuoi) + '. Ảnh giấy tờ xoá sau số ngày giữ trong Cài đặt nhân sự.',
        dat ? 'Đã ký hợp đồng' : 'Đã kết thúc thử việc'))) return;
      return goi('vagabond.thu_viec.pns_xong', {}, dat ? 'Đã ghi ký hợp đồng chính thức.' : 'Đã ghi kết thúc thử việc.');
    }
    if (e.target.closest('[data-dgchep]')) {
      var xt = kq.xem_truoc || {};
      try { await navigator.clipboard.writeText((xt.tieu_de || '') + '\n' + (xt.than || '')); toast('Đã chép nội dung, dán vào Zalo được.', 3000); }
      catch (e3) { toast('Máy không cho chép tự động. Bấm giữ vào khung email để chép.', 4500); }
    }
  };
  obGanBam(k, bam);
}
