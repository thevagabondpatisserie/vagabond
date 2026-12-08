/* ==================== v741 Ô Mời nhân viên (anh Việt 08/12/2026, PR 678) ====================

Như iPOS HRM (Tác vụ, Nhân viên, Mời nhân viên): Kế toán, giám đốc hoặc Phòng Nhân sự mời
từng người bằng email có link riêng (anh chọn cách A, không có link chung). Người được mời đặt
mật khẩu, hoàn thiện hồ sơ nhân sự, được duyệt là chấm công được. Máy chủ: moi_nhan_vien.py.

Ba hàng chip: trạng thái có đếm, bộ phận, ngày mời. Chip trạng thái trên từng dòng. Chạm một
dòng: Gửi lại lời mời, Chép lời mời để dán Zalo, Huỷ lời mời. Form mời không lưu nháp trên máy (có email, số
điện thoại người mới, máy quầy dùng chung): năm ô gửi một lần, chữ đã gõ giữ trong bộ nhớ khi vẽ lại. */

var MNV_TT = [
  { k: '', t: 'Tất cả' }, { k: 'cho_mk', t: 'Chờ đặt mật khẩu', m: 'y' }, { k: 'cho_hs', t: 'Chờ hồ sơ', m: 'y' },
  { k: 'cho_duyet', t: 'Chờ duyệt', m: 'r' }, { k: 'vao_lam', t: 'Đã vào làm', m: 'g' }, { k: 'tat', t: 'Tài khoản tắt', m: 'x' }
];
var MNV_NGAY = [{ k: '', t: 'Mọi lúc' }, { k: '7', t: '7 ngày' }, { k: '30', t: '30 ngày' }, { k: '90', t: '90 ngày' }];
var mnvLocS = { tt: '', bp: '', ngay: '', tim: '' };
var mnvKq = null;

/* Nghe bấm trên thân màn và thanh đáy .vf (nút Gửi lời mời, Chép lời mời nằm ở thanh đáy). */
function mnvGan(than, bam) {
  than.onclick = bam;
  var vf = than.parentNode && than.parentNode.querySelector('.vf');
  if (vf) vf.onclick = bam;
}

function coQuyenMoiNv() { return !!(coQuyenCaiDatNs() || hasRole('VGB - Phòng Nhân sự')); }

/* THUẦN: lọc danh sách lời mời. bo: bỏ qua một hàng khi đếm số trên chip của chính hàng đó. */
function mnvLoc(rows, loc, homNay, bo) {
  loc = loc || {};
  return (rows || []).filter(function (r) {
    if (loc.tim && !vgbKhop([r.ho_ten, r.email, r.ten_bo_phan], loc.tim)) return false;
    if (bo !== 'tt' && loc.tt && r.tt !== loc.tt) return false;
    if (bo !== 'bp' && loc.bp && (r.loai === 'pns' ? 'pns' : r.bo_phan) !== loc.bp) return false;
    if (bo !== 'ngay' && loc.ngay) {
      var c = nvCach(r.ngay_moi, homNay);
      if (c == null || -c > +loc.ngay || c > 0) return false;
    }
    return true;
  });
}
/* THUẦN: số trên chip từng hàng. */
function mnvDem(rows, loc, homNay) {
  var dsT = mnvLoc(rows, loc, homNay, 'tt'), dsB = mnvLoc(rows, loc, homNay, 'bp'), dsD = mnvLoc(rows, loc, homNay, 'ngay');
  var tt = {}, bp = {}, ngay = {};
  MNV_TT.forEach(function (x) { tt[x.k] = x.k ? dsT.filter(function (r) { return r.tt === x.k; }).length : dsT.length; });
  dsB.forEach(function (r) { var b = r.loai === 'pns' ? 'pns' : r.bo_phan; if (b) bp[b] = (bp[b] || 0) + 1; });
  bp[''] = dsB.length;
  MNV_NGAY.forEach(function (x) { ngay[x.k] = mnvLoc(dsD, { ngay: x.k }, homNay).length; });
  return { tt: tt, bp: bp, ngay: ngay };
}
function mnvChipTt(k) {
  var x = MNV_TT.filter(function (y) { return y.k === k; })[0];
  return x ? dgChip(x.t, x.m) : '';
}

async function scrMoiNv() {
  var tieuDe = 'Mời nhân viên';
  if (!coQuyenMoiNv()) {
    frame(tieuDe, '<div class="emp"><div class="e1">🔒</div><div>Mời nhân viên chỉ mở cho Kế toán, giám đốc và Phòng Nhân sự.</div></div>');
    return;
  }
  frame(tieuDe, '<div class="emp"><div class="e1">⏳</div><div>Đang đọc danh sách lời mời...</div></div>');
  try { mnvKq = await api('vagabond.moi_nhan_vien.danh_sach', {}); }
  catch (e) {
    var k0 = frame(tieuDe, '<div class="emp"><div class="e1">⚠️</div><div>' + h(errMsg(e)) + '</div>' +
      '<button type="button" class="btn gh" data-mnvthu="1" style="margin:16px auto 0;width:auto;padding:0 16px;min-height:44px">Thử lại</button></div>');
    k0.onclick = function (ev) { if (ev.target.closest('[data-mnvthu]')) go(scrMoiNv, true); };
    return;
  }
  mnvVe();
}

function mnvVe() {
  var kq = mnvKq || { dong: [] }, rows = kq.dong || [], hn = kq.hom_nay, loc = mnvLocS;
  var dem = mnvDem(rows, loc, hn), ds = mnvLoc(rows, loc, hn);
  var chip = function (attr, chu, so, dang, mau) { return posChipNut(attr, chu + ' ' + money(so || 0), dang, false, mau || '#0d9488').replace('style="', 'style="min-height:44px;'); };
  var hang = function (nd) { return '<div class="cuon-ngang" style="display:flex;flex-direction:row;flex-wrap:nowrap;gap:7px;overflow-x:auto;padding:2px 0">' + nd + '</div>'; };
  var nhanHang = function (c) { return '<div style="font-size:13px;font-weight:700;color:var(--ui-text-2,#667085);margin:0 0 -3px">' + c + '</div>'; };
  var bpTen = {};
  rows.forEach(function (r) { var b = r.loai === 'pns' ? 'pns' : r.bo_phan; if (b) bpTen[b] = r.ten_bo_phan || b; });
  var hangTt = MNV_TT.map(function (x) {
    return chip('data-mnvtt="' + x.k + '"', x.t, dem.tt[x.k], (loc.tt || '') === x.k, x.m === 'r' ? '#b42318' : (x.m === 'x' ? '#475467' : '#0d9488'));
  }).join('');
  var hangBp = [chip('data-mnvbp=""', 'Mọi bộ phận', dem.bp[''], !loc.bp, '#4338ca')].concat(Object.keys(bpTen).sort(function (a, b) {
    return String(bpTen[a]).localeCompare(String(bpTen[b]), 'vi');
  }).map(function (b) { return chip('data-mnvbp="' + h(b) + '"', h(bpTen[b]), dem.bp[b] || 0, loc.bp === b, '#4338ca'); })).join('');
  var hangNgay = MNV_NGAY.map(function (x) { return chip('data-mnvngay="' + x.k + '"', x.t, dem.ngay[x.k], (loc.ngay || '') === x.k, '#075985'); }).join('');
  var nut = '<div style="margin:0 12px 8px"><button type="button" class="btn" data-mnvmoi="1" style="margin:0;min-height:48px">✉️ Mời nhân viên</button></div>';
  var tim = '<div style="margin:0 12px 8px"><input class="nt" id="mnv_tim" type="search" style="height:46px" placeholder="Tìm theo tên, email, bộ phận" value="' + h(loc.tim || '') + '" aria-label="Tìm lời mời"></div>';
  var loc3 = '<div class="card" style="padding:12px;display:flex;flex-direction:column;gap:9px">' +
    nhanHang('Trạng thái') + hang(hangTt) + nhanHang('Bộ phận') + hang(hangBp) + nhanHang('Ngày mời') + hang(hangNgay) + '</div>';
  var dong;
  if (!rows.length) {
    dong = '<div class="emp"><div class="e1">✉️</div><div style="line-height:1.55">Chưa có lời mời nào.<br>Bấm Mời nhân viên ở trên. Người mới qua onboard ' +
      'cũng hiện ở đây sau khi Phòng Nhân sự duyệt onboard.</div></div>';
  } else if (!ds.length) {
    dong = '<div class="emp"><div class="e1">🔎</div><div>Không có lời mời nào khớp bộ lọc.</div>' +
      '<button type="button" class="btn gh" data-mnvbo="1" style="margin:16px auto 0;width:auto;padding:0 16px;min-height:44px">Bỏ lọc</button></div>';
  } else {
    dong = '<div class="card" style="padding:0 12px">' + ds.map(function (r, i) {
      return '<div role="button" tabindex="0" data-phim="1" data-mnvdong="' + i + '" style="display:flex;flex-direction:row;align-items:center;gap:12px;min-height:64px;padding:12px 0;' +
        (i ? 'border-top:1px solid #f2f4f7;' : '') + 'cursor:pointer">' +
        '<span aria-hidden="true" style="flex:none;width:44px;height:44px;border-radius:50%;display:flex;align-items:center;justify-content:center;background:#ccfbf1;color:#115e59;font-weight:700;font-size:15px">' + h(tdChuCai(r.ho_ten)) + '</span>' +
        '<div style="flex:1;min-width:0"><div style="font-size:15px;font-weight:700;color:var(--ui-ink,#101828);overflow-wrap:anywhere">' + h(r.ho_ten) + '</div>' +
        '<div style="font-size:13px;color:var(--ui-text-2,#475467);margin-top:2px;overflow-wrap:anywhere">' + h([r.ten_bo_phan, r.email].filter(Boolean).join(' · ')) + '</div>' +
        '<div style="font-size:13px;color:var(--ui-text-2,#475467);margin-top:2px">' + h(['mời ' + obDmy(r.ngay_moi), r.nguon].filter(Boolean).join(' · ')) + '</div>' +
        '<div style="margin-top:6px;display:flex;flex-direction:row;flex-wrap:wrap;gap:6px">' + mnvChipTt(r.tt) +
          (r.email_tt === 'loi' ? dgChip('Email gửi chưa được', 'r') : '') + '</div></div>' +
        '<span style="color:var(--ui-text-3,#98a2b3);font-size:20px">›</span></div>';
    }).join('') + '</div>';
  }
  var html = '<div style="font-size:13px;color:var(--ui-text-2,#475467);margin:0 16px 8px;line-height:1.5">Mời từng người bằng email có link riêng. ' +
    'Người được mời đặt mật khẩu, hoàn thiện hồ sơ nhân sự, được duyệt là chấm công được.</div>' + nut + tim + loc3 + dong + '<div style="height:20px"></div>';
  var k = frame('Mời nhân viên', html);
  var o = k.querySelector('#mnv_tim');
  if (o) {
    o.oninput = function () {
      mnvLocS.tim = o.value; var vt = o.selectionStart;
      mnvVe();
      var o2 = document.querySelector('#mnv_tim'); if (o2) { o2.focus(); try { o2.setSelectionRange(vt, vt); } catch (e) { } }
    };
  }
  k.onclick = function (e) {
    var t;
    if (e.target.closest('[data-mnvmoi]')) { go(function () { return scrMoiNvForm(); }); return; }
    if ((t = e.target.closest('[data-mnvtt]'))) { mnvLocS.tt = t.getAttribute('data-mnvtt'); mnvVe(); return; }
    if ((t = e.target.closest('[data-mnvbp]'))) { mnvLocS.bp = t.getAttribute('data-mnvbp'); mnvVe(); return; }
    if ((t = e.target.closest('[data-mnvngay]'))) { mnvLocS.ngay = t.getAttribute('data-mnvngay'); mnvVe(); return; }
    if (e.target.closest('[data-mnvbo]')) { mnvLocS = { tt: '', bp: '', ngay: '', tim: '' }; mnvVe(); return; }
    if ((t = e.target.closest('[data-mnvdong]'))) mnvMo(ds[+t.getAttribute('data-mnvdong')]);
  };
}

/* Việc trên một lời mời: chỉ hiện việc làm được ở trạng thái đó. */
function mnvMo(r) {
  if (!r) return;
  var viec = [];
  if (r.tt !== 'vao_lam' && r.tt !== 'tat') {
    viec.push({ value: 'lai', label: 'Gửi lại lời mời', phu: r.tt === 'cho_mk' ? 'Email mới có link đặt mật khẩu mới' : 'Gửi lại email mời tới ' + r.email, icon: '✉️' });
    viec.push({ value: 'zalo', label: 'Chép lời mời để dán Zalo', phu: r.tt === 'cho_mk' ? 'Kèm link đặt mật khẩu mới; link trong email cũ hết dùng được' : 'Lời mời dạng chữ', icon: '💬' });
  }
  if (r.tt === 'cho_mk' && (r.loai === 'pns' || r.nguon === 'Mời trực tiếp')) {
    viec.push({ value: 'huy', label: 'Huỷ lời mời', phu: 'Mời nhầm: xoá lời mời, tắt tài khoản vừa tạo', icon: '⛔' });
  }
  if (!viec.length) {
    toast(r.tt === 'vao_lam' ? r.ho_ten + ' đã vào làm. Xem ở ô Nhân viên.' : 'Tài khoản đang tắt. Bật lại ở Quản lý người dùng.', 4000);
    return;
  }
  sheet(r.ho_ten, viec, '', function (it) {
    if (it.value === 'lai') mnvGuiLai(r);
    else if (it.value === 'zalo') go(function () { return scrMoiNvZalo(r); });
    else if (it.value === 'huy') mnvHuy(r);
  });
}

async function mnvGuiLai(r) {
  if (!await hoiCo('Gửi lại lời mời cho ' + r.ho_ten + '?', 'Email mời gửi lại tới ' + r.email + '.', 'Gửi lại')) return;
  busy(true);
  try { await api('vagabond.moi_nhan_vien.gui_lai', { k: r.k }); busy(false); toast('Đã gửi lại lời mời.', 3500); mnvKq = null; go(scrMoiNv, true); }
  catch (e) { busy(false); toast(errMsg(e), 5000); }
}

async function mnvHuy(r) {
  if (!await hoiCo('Huỷ lời mời ' + r.ho_ten + '?', 'Xoá lời mời và tắt tài khoản vừa tạo cho ' + r.email + '. Người đó chưa vào app nên không mất gì đã điền.', 'Huỷ lời mời', true)) return;
  busy(true);
  try { await api('vagabond.moi_nhan_vien.huy', { k: r.k }); busy(false); toast('Đã huỷ lời mời.', 3500); mnvKq = null; go(scrMoiNv, true); }
  catch (e) { busy(false); toast(errMsg(e), 5000); }
}

/* Màn chữ để dán Zalo. Chép bằng nút ngay trên màn (iPhone chỉ cho chép trong lúc bấm, không
   chép được sau khi chờ máy chủ trả lời). */
async function scrMoiNvZalo(r) {
  var td = 'Lời mời để dán Zalo';
  frame(td, '<div class="emp"><div class="e1">⏳</div><div>Đang soạn lời mời...</div></div>');
  var kq;
  try { kq = await api('vagabond.moi_nhan_vien.chep_zalo', { k: r.k }); }
  catch (e) { frame(td, '<div class="emp"><div class="e1">⚠️</div><div>' + h(errMsg(e)) + '</div></div>'); return; }
  var k = frame(td, '<div class="card" style="padding:12px 16px"><div style="font-size:13px;color:var(--ui-text-2,#475467);margin-bottom:8px;line-height:1.5">' +
    'Gửi riêng cho ' + h(r.ho_ten) + ', không dán vào nhóm: link đặt mật khẩu chỉ dành cho người này.</div>' +
    '<textarea class="nt" id="mnv_zalo" readonly style="width:100%;min-height:180px;font-size:15px;line-height:1.5;padding:10px">' + h(kq.chu || '') + '</textarea></div>',
    { footer: '<button type="button" class="btn" data-mnvchep="1" style="margin:0;min-height:48px">Chép lời mời</button>' });
  var bam = function (e) {
    if (!e.target.closest('[data-mnvchep]')) return;
    var o = document.querySelector('#mnv_zalo');
    try {
      navigator.clipboard.writeText(kq.chu || '').then(function () { toast('Đã chép, dán vào Zalo được.', 3000); },
        function () { if (o) { o.focus(); o.select(); } toast('Máy không cho chép tự động. Chữ đã được chọn, bấm giữ để chép.', 4500); });
    } catch (er) { if (o) { o.focus(); o.select(); } toast('Máy không cho chép tự động. Bấm giữ vào khung chữ để chép.', 4500); }
  };
  mnvGan(k, bam);
}

/* Form mời: năm ô. Mã danh mục (bộ phận, điểm làm) chọn từ danh sách, máy chủ kiểm lại. */
var mnvForm = null;
function scrMoiNvForm() {
  var kq = mnvKq || {};
  if (!mnvForm) mnvForm = { loai: 'nhan_vien', ho_ten: '', email: '', sdt: '', bo_phan: '', ten_bo_phan: '', diem: '', ngay_bat_dau: '' };
  var s = mnvForm, laPns = s.loai === 'pns';
  var nhan = function (t, phu) {
    return '<div style="font-size:14px;font-weight:700;color:var(--ui-ink,#101828);margin:14px 0 6px">' + t + '</div>' +
      (phu ? '<div style="font-size:13px;color:var(--ui-text-2,#475467);margin:-2px 0 6px;line-height:1.45">' + phu + '</div>' : '');
  };
  var o = function (id, gt, them) { return '<input class="nt" id="' + id + '" style="height:46px" value="' + h(gt || '') + '"' + (them || '') + '>'; };
  var chipLoai = kmHangChip([['nhan_vien', 'Nhân viên', 1], ['pns', 'Phòng Nhân sự', +kq.moi_pns]].filter(function (x) { return x[2]; }).map(function (x) {
    return posChipNut('data-mnvloai="' + x[0] + '"', x[1], s.loai === x[0], false, '#0d9488').replace('style="', 'style="min-height:44px;');
  }).join(''));
  var chipDiem = kmHangChip([{ k: '', ten: 'Chưa chọn' }].concat(kq.diem || []).map(function (x) {
    return posChipNut('data-mnvdiem="' + h(x.k) + '"', h(x.ten), s.diem === x.k, false, '#4338ca').replace('style="', 'style="min-height:44px;');
  }).join(''));
  var than = '<div class="card" style="padding:4px 16px 16px">' +
    nhan('Loại tài khoản', laPns ? 'Phòng Nhân sự là đơn vị dịch vụ nhân sự bên ngoài: tài khoản chỉ duyệt onboard, duyệt hồ sơ, đánh giá thử việc.'
      : 'Nhân viên của tiệm: chấm công, xem lịch, gửi đơn và hoàn thiện hồ sơ nhân sự.') + chipLoai +
    nhan('Họ và tên', 'Ghi như trên giấy tờ.') + o('mnv_ho_ten', s.ho_ten, ' maxlength="140" autocomplete="off"') +
    nhan('Email', 'Là tên đăng nhập. Thư mời có link đặt mật khẩu gửi tới đây.') + o('mnv_email', s.email, ' type="email" inputmode="email" maxlength="140" autocomplete="off"') +
    nhan('Số điện thoại', 'Bỏ trống được.') + o('mnv_sdt', s.sdt, ' inputmode="tel" maxlength="20"') +
    (laPns ? '' :
      nhan('Bộ phận', 'Chọn trong danh mục bộ phận.') + '<button type="button" data-mnvbpchon="1" style="margin:0;min-height:46px;width:100%;text-align:left;padding:8px 12px;border-radius:10px;border:1.5px solid #d0d5dd;background:#fff;cursor:pointer;font-size:15px">' +
        (s.ten_bo_phan ? h(s.ten_bo_phan) : '<span style="color:var(--ui-text-3,#98a2b3)">Chọn bộ phận</span>') + ' <span style="float:right;color:var(--ui-text-3,#98a2b3)">›</span></button>' +
      ((kq.diem || []).length ? nhan('Điểm làm', 'Nơi người này đến làm, theo Cài đặt chấm công.') + chipDiem : '') +
      nhan('Ngày bắt đầu', 'Bỏ trống được. Có ngày thì Việc cần làm nhắc người đó gửi hồ sơ trước ngày này.') + o('mnv_ngay', s.ngay_bat_dau, ' type="date"')) +
    '</div><div style="font-size:13px;color:var(--ui-text-2,#475467);margin:0 16px 16px;line-height:1.5">Không có ô lương. Người cần ghi lương, thử việc đi đường Đề xuất onboard ở Tuyển dụng.</div>';
  var k = frame('Mời nhân viên', than, { footer: '<button type="button" class="btn" data-mnvgui="1" style="margin:0;min-height:48px">Gửi lời mời</button>' });
  var doc = function () {
    var g = function (id) { var x = document.querySelector('#' + id); return x ? x.value : ''; };
    s.ho_ten = g('mnv_ho_ten'); s.email = g('mnv_email'); s.sdt = g('mnv_sdt');
    if (!laPns) s.ngay_bat_dau = g('mnv_ngay');
  };
  var bam = async function (e) {
    var t;
    if ((t = e.target.closest('[data-mnvloai]'))) { doc(); s.loai = t.getAttribute('data-mnvloai'); scrMoiNvForm(); return; }
    if ((t = e.target.closest('[data-mnvdiem]'))) { doc(); s.diem = t.getAttribute('data-mnvdiem'); scrMoiNvForm(); return; }
    if (e.target.closest('[data-mnvbpchon]')) {
      doc();
      var bp = (kq.bo_phan || []).map(function (x) { return { value: x.k, label: x.ten }; });
      if (!bp.length) { toast('Chưa có bộ phận nào. Thêm bộ phận ở Cài đặt nhân sự.', 4000); return; }
      sheet('Chọn bộ phận', bp, s.bo_phan, function (it) { s.bo_phan = it.value; s.ten_bo_phan = it.label; scrMoiNvForm(); }, true);
      return;
    }
    if (e.target.closest('[data-mnvgui]')) {
      doc();
      var thieu = !String(s.ho_ten).trim() ? 'Chưa nhập họ tên.' : (!/^[^@\s]+@[^@\s]+\.[a-z]{2,}$/i.test(String(s.email).trim()) ? 'Email chưa đúng.' :
        (!laPns && !s.bo_phan ? 'Chưa chọn bộ phận.' : ''));
      if (thieu) { toast(thieu, 3500); return; }
      if (!await hoiCo('Gửi lời mời cho ' + s.ho_ten + '?', 'Máy tạo tài khoản app (email đã có tài khoản thì dùng tài khoản đó) và gửi email mời tới ' + s.email + '.', 'Gửi lời mời')) return;
      busy(true);
      try {
        var kq2 = await api('vagabond.moi_nhan_vien.moi', { du_lieu: JSON.stringify({ loai: s.loai, ho_ten: s.ho_ten, email: s.email, sdt: s.sdt,
          bo_phan: laPns ? '' : s.bo_phan, diem: laPns ? '' : s.diem, ngay_bat_dau: laPns ? '' : s.ngay_bat_dau }) });
        busy(false);
        toast(kq2.loi_nhan || 'Đã gửi lời mời.', 5000);
        mnvForm = null; mnvKq = null; go(scrMoiNv, true);
      } catch (er) { busy(false); toast(errMsg(er), 5000); }
    }
  };
  mnvGan(k, bam);
}
