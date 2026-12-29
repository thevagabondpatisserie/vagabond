/* ==================== v741 Ô Mời nhân viên (anh Việt 08/12/2026, PR 678) ====================

Như iPOS HRM (Tác vụ, Nhân viên, Mời nhân viên): Kế toán, giám đốc hoặc Phòng Nhân sự mời
từng người bằng email có link riêng (anh chọn cách A, không có link chung). Người được mời đặt
mật khẩu, hoàn thiện hồ sơ nhân sự, được duyệt là chấm công được. Máy chủ: moi_nhan_vien.py.

Ba hàng chip: trạng thái có đếm, bộ phận, ngày mời. Chip trạng thái trên từng dòng. Chạm một
dòng: Gửi lại lời mời, Chép lời mời để dán Zalo, Huỷ lời mời. Form mời không lưu nháp trên máy (có email, số
điện thoại người mới, máy quầy dùng chung): năm ô gửi một lần, chữ đã gõ giữ trong bộ nhớ khi vẽ lại.
v917 (anh Việt 19/12/2026): mời nhân viên chỉ bằng SỐ ĐIỆN THOẠI (họ tên tuỳ chọn). Máy tạo tài khoản đăng
nhập bằng mã Zalo, gửi tin Zalo có link; chưa gửi được thì mở ngay màn chép lời mời dán Zalo. Người mới
tự điền bộ phận, nơi làm, ngày bắt đầu, loại nhân viên trong hồ sơ (83-ho-so-nhan-su.js). Mời Phòng
Nhân sự vẫn bằng email. */

var MNV_TT = [
  { k: '', t: 'Tất cả' }, { k: 'cho_mk', t: 'Chưa vào app', m: 'y' }, { k: 'cho_hs', t: 'Chờ hồ sơ', m: 'y' },
  { k: 'cho_duyet', t: 'Chờ duyệt', m: 'r' }, { k: 'vao_lam', t: 'Đã vào làm', m: 'g' }, { k: 'tat', t: 'Tài khoản tắt', m: 'x' }
];
var MNV_NGAY = [{ k: '', t: 'Mọi lúc' }, { k: '7', t: '7 ngày' }, { k: '30', t: '30 ngày' }, { k: '90', t: '90 ngày' }];
/* v750 (anh Việt 08/12/2026, giống iPOS HRM): chức vụ và loại nhân viên trên lời mời. Chức vụ quản lý
   tự cấp quyền (anh chọn 3A, máy chủ moi_nhan_vien.them_quyen); chỉ Kế toán, giám đốc chọn được. */
var MNV_CHUC_VU = [
  { k: 'nhan_vien', t: 'Nhân viên', p: 'Chấm công, xem lịch, gửi đơn của mình.' },
  { k: 'ql_bo_phan', t: 'Quản lý bộ phận', p: 'Duyệt đơn, xếp lịch người trong bộ phận mình.' },
  { k: 'ql_diem', t: 'Quản lý điểm bán', p: 'Duyệt đơn, xếp lịch người làm ở điểm bán mình.' },
  { k: 'ql_nhan_su', t: 'Quản lý nhân sự', p: 'Xem mọi nhân viên, bảng chấm công, báo cáo nhân sự.' }
];
var MNV_LOAI_NV = [
  { k: 'Toàn thời gian', t: 'Toàn thời gian', p: 'Lương theo tháng.' },
  { k: 'Bán thời gian', t: 'Bán thời gian', p: 'Lương theo giờ.' }
];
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
    if (loc.tim && !vgbKhop([r.ho_ten, r.email, r.sdt, r.ten_bo_phan], loc.tim)) return false;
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
/* v917: chip tin Zalo mời của lời mời bằng số. */
function mnvChipZalo(r) {
  if (!+r.theo_so || r.tt === 'vao_lam' || r.tt === 'tat') return '';
  return r.zalo_tt === 'da' ? dgChip('Đã gửi Zalo', 'g') : dgChip('Chưa gửi Zalo', 'y');
}
function mnvChipTt(k) {
  var x = MNV_TT.filter(function (y) { return y.k === k; })[0];
  return x ? dgChip(x.t, x.m) : '';
}

async function scrMoiNv() {
  if (qvChan('NSMOI', 'Mời nhân viên')) return;
  var tieuDe = 'Mời nhân viên';
  if (!qvCo('NSMOI', coQuyenMoiNv())) {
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
  if (kq.chi_doc) {
    frame('Mời nhân viên', '<div class="card" style="padding:12px 14px">Đang ẩn liên hệ và nội dung lời mời. Chỉ người có quyền mời nhân viên xem được.</div>' + '<div class="sec">' + rows.length + ' lời mời</div>' +
      (rows.length ? rows.map(function (r) { return '<div class="card" style="padding:12px 14px"><b>' + h(r.ho_ten || '') + '</b><div>' + h(r.ten_bo_phan || '') + '</div><div>' + h(r.tt || '') + ' · ' + h(dmy(r.ngay_moi || '')) + '</div></div>'; }).join('') : '<div class="emp">Chưa có lời mời trong công ty.</div>'));
    return;
  }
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
  var tim = '<div style="margin:0 12px 8px"><input class="nt" id="mnv_tim" type="search" style="height:46px" placeholder="Tìm theo tên, số điện thoại, bộ phận" value="' + h(loc.tim || '') + '" aria-label="Tìm lời mời"></div>';
  var loc3 = '<div class="card" style="padding:12px;display:flex;flex-direction:column;gap:9px">' +
    locGon([
      { ten: 'Trạng thái', html: hang(hangTt) },
      { ten: 'Bộ phận', html: hang(hangBp) },
      { ten: 'Ngày mời', ngay: 1, html: hang(hangNgay) }]) + '</div>';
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
        '<div style="flex:1;min-width:0"><div style="font-size:15px;font-weight:700;color:var(--ui-ink,#101828);overflow-wrap:anywhere">' + h(r.ho_ten || 'Người mới, chưa ghi tên') + '</div>' +
        '<div style="font-size:13px;color:var(--ui-text-2,#475467);margin-top:2px;overflow-wrap:anywhere">' + h([r.ten_bo_phan, +r.theo_so ? r.sdt : r.email].filter(Boolean).join(' · ')) + '</div>' +
        '<div style="font-size:13px;color:var(--ui-text-2,#475467);margin-top:2px">' + h(['mời ' + obDmy(r.ngay_moi), r.nguon].filter(Boolean).join(' · ')) + '</div>' +
        '<div style="margin-top:6px;display:flex;flex-direction:row;flex-wrap:wrap;gap:6px">' + mnvChipTt(r.tt) +
          (r.email_tt === 'loi' ? dgChip('Email gửi chưa được', 'r') : '') + mnvChipZalo(r) + '</div></div>' +
        '<span style="color:var(--ui-text-3,#98a2b3);font-size:20px">›</span></div>';
    }).join('') + '</div>';
  }
  var cho = kq.cho_moi || [];
  var choHtml = cho.length ? '<div class="sec">Onboard đã duyệt, chờ mời <i>' + cho.length + ' người</i></div><div class="card" style="padding:0 12px">' + cho.map(function (r, i) {
    return '<div style="display:flex;flex-direction:row;align-items:center;gap:12px;min-height:64px;padding:12px 0;' + (i ? 'border-top:1px solid #f2f4f7;' : '') + '">' +
      '<span aria-hidden="true" style="flex:none;width:44px;height:44px;border-radius:50%;display:flex;align-items:center;justify-content:center;background:#e0e7ff;color:#3730a3;font-weight:700;font-size:15px">' + h(tdChuCai(r.ho_ten)) + '</span>' +
      '<div style="flex:1;min-width:0"><div style="font-size:15px;font-weight:700;color:var(--ui-ink,#101828);overflow-wrap:anywhere">' + h(r.ho_ten) + '</div>' +
      '<div style="font-size:13px;color:var(--ui-text-2,#475467);margin-top:2px;overflow-wrap:anywhere">' + h([r.ten_bo_phan, r.noi_lam, r.ngay_bat_dau ? 'bắt đầu ' + obDmy(r.ngay_bat_dau) : ''].filter(Boolean).join(' · ')) + '</div>' +
      '<div style="margin-top:6px">' + dgChip(r.nhan_tt || 'Kế toán đã duyệt', 'g') + '</div></div>' +
      '<button type="button" class="btn" data-mnvob="' + i + '" style="flex:none;width:auto;margin:0;min-height:44px;padding:0 18px">Mời</button></div>';
  }).join('') + '</div><div class="sec">Đã mời</div>' : '';
  var html = '<div style="font-size:13px;color:var(--ui-text-2,#475467);margin:0 16px 8px;line-height:1.5">Mời bằng số điện thoại: máy gửi tin Zalo có link vào app. ' +
    'Người được mời đăng nhập bằng mã Zalo, tự điền hồ sơ, được duyệt là chấm công được.</div>' + nut + choHtml + tim + loc3 + dong + '<div style="height:20px"></div>';
  var k = frame('Mời nhân viên', html);
  var o = k.querySelector('#mnv_tim');
  if (o) {
    o.oninput = function () {
      mnvLocS.tim = o.value;
      mnvVe();
    };
  }
  k.onclick = function (e) {
    var t;
    if ((t = e.target.closest('[data-mnvob]'))) { mnvForm = mnvTuOnboard(cho[+t.getAttribute('data-mnvob')]); go(function () { return scrMoiNvForm(); }); return; }
    if (e.target.closest('[data-mnvmoi]')) { mnvChonCach(cho); return; }
    if ((t = e.target.closest('[data-mnvtt]'))) { mnvLocS.tt = t.getAttribute('data-mnvtt'); mnvVe(); return; }
    if ((t = e.target.closest('[data-mnvbp]'))) { mnvLocS.bp = t.getAttribute('data-mnvbp'); mnvVe(); return; }
    if ((t = e.target.closest('[data-mnvngay]'))) { mnvLocS.ngay = t.getAttribute('data-mnvngay'); mnvVe(); return; }
    if (e.target.closest('[data-mnvbo]')) { mnvLocS = { tt: '', bp: '', ngay: '', tim: '' }; mnvVe(); return; }
    if ((t = e.target.closest('[data-mnvdong]'))) mnvMo(ds[+t.getAttribute('data-mnvdong')]);
  };
}

/* Ba cách mời: từ đề xuất onboard đã duyệt (điền sẵn), thủ công cho nhân viên cũ, Phòng Nhân sự. */
function mnvChonCach(cho) {
  var ds = [{ value: 'ob', icon: '📋', label: 'Từ đề xuất onboard đã duyệt', phu: cho.length ? cho.length + ' người chờ mời, thông tin điền sẵn' : 'Chưa có đề xuất nào đã duyệt mà chưa mời' },
    { value: 'tay', icon: '📱', label: 'Mời bằng số điện thoại', phu: 'Chỉ nhập số, người được mời tự điền hồ sơ' }];
  if (+(mnvKq || {}).moi_pns) ds.push({ value: 'pns', icon: '🏢', label: 'Tài khoản Phòng Nhân sự', phu: 'Đơn vị dịch vụ nhân sự bên ngoài' });
  sheet('Mời nhân viên', ds, '', function (it) {
    if (it.value === 'ob') {
      if (!cho.length) { toast('Chưa có đề xuất onboard nào đã duyệt mà chưa mời.', 4000); return; }
      sheet('Chọn đề xuất onboard đã duyệt', cho.map(function (r, i) { return { value: String(i), label: r.ho_ten, phu: [r.ten_bo_phan, r.noi_lam].filter(Boolean).join(' · ') }; }), '', function (x) {
        mnvForm = mnvTuOnboard(cho[+x.value]); go(function () { return scrMoiNvForm(); });
      }, true);
      return;
    }
    mnvForm = mnvFormMoi(it.value);
    go(function () { return scrMoiNvForm(); });
  });
}
function mnvFormMoi(nguon) {
  return { nguon: nguon, loai: nguon === 'pns' ? 'pns' : 'nhan_vien', ho_ten: '', email: '', sdt: '', bo_phan: '', ten_bo_phan: '', diem: '', ngay_bat_dau: '',
    chuc_vu: 'nhan_vien', loai_nv: '', ob: null };
}
/* THUẦN: form mời điền sẵn từ một đề xuất onboard đã duyệt. */
function mnvTuOnboard(r) {
  var f = mnvFormMoi('ob');
  if (!r) return f;
  f.ob = r; f.ho_ten = r.ho_ten || ''; f.email = r.email || ''; f.sdt = r.sdt || ''; f.bo_phan = r.bo_phan || ''; f.ten_bo_phan = r.ten_bo_phan || '';
  f.ngay_bat_dau = r.ngay_bat_dau || ''; f.loai_nv = r.loai_nv || '';
  return f;
}

/* Việc trên một lời mời: chỉ hiện việc làm được ở trạng thái đó. */
function mnvMo(r) {
  if (!r) return;
  var viec = [];
  if (r.tt !== 'vao_lam' && r.tt !== 'tat') {
    if (+r.theo_so) {
      viec.push({ value: 'lai', label: 'Gửi lại tin Zalo mời', phu: 'Tin Zalo có link vào app tới ' + r.sdt, icon: '📱' });
      viec.push({ value: 'zalo', label: 'Chép lời mời để dán Zalo', phu: 'Link app và cách đăng nhập bằng mã Zalo', icon: '💬' });
    } else {
      viec.push({ value: 'lai', label: 'Gửi lại lời mời', phu: r.tt === 'cho_mk' ? 'Email mới có link đặt mật khẩu mới' : 'Gửi lại email mời tới ' + r.email, icon: '✉️' });
      viec.push({ value: 'zalo', label: 'Chép lời mời để dán Zalo', phu: r.tt === 'cho_mk' ? 'Kèm link đặt mật khẩu mới; link trong email cũ hết dùng được' : 'Lời mời dạng chữ', icon: '💬' });
    }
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
  var ten = r.ho_ten || r.sdt;
  if (!await hoiCo('Gửi lại lời mời cho ' + ten + '?', +r.theo_so ? 'Tin Zalo mời gửi lại tới ' + r.sdt + '.' : 'Email mời gửi lại tới ' + r.email + '.', 'Gửi lại')) return;
  busy(true);
  try {
    var kq = await api('vagabond.moi_nhan_vien.gui_lai', { k: r.k }); busy(false);
    var chuaGui = !!(kq && kq.cau && !+kq.da_gui);
    toast((kq && kq.cau) || 'Đã gửi lại lời mời.', chuaGui ? 5500 : 3500);
    if (chuaGui) { go(function () { return scrMoiNvZalo(r); }); return; }
    mnvKq = null; go(scrMoiNv, true);
  }
  catch (e) { busy(false); toast(errMsg(e), 5000); }
}

async function mnvHuy(r) {
  if (!await hoiCo('Huỷ lời mời ' + (r.ho_ten || r.sdt) + '?', 'Xoá lời mời và tắt tài khoản vừa tạo cho ' + (+r.theo_so ? r.sdt : r.email) + '. Người đó chưa vào app nên không mất gì đã điền.', 'Huỷ lời mời', true)) return;
  busy(true);
  try { await api('vagabond.moi_nhan_vien.huy', { k: r.k }); busy(false); toast('Đã huỷ lời mời.', 3500); mnvKq = null; go(scrMoiNv, true); }
  catch (e) { busy(false); toast(errMsg(e), 5000); }
}

/* Màn chữ để dán Zalo. Chép bằng nút ngay trên màn (iPhone chỉ cho chép trong lúc bấm, không
   chép được sau khi chờ máy chủ trả lời). */
async function scrMoiNvZalo(r, chuSan) {
  var td = 'Lời mời để dán Zalo';
  var kq;
  if (chuSan) kq = { chu: chuSan };
  else {
    frame(td, '<div class="emp"><div class="e1">⏳</div><div>Đang soạn lời mời...</div></div>');
    try { kq = await api('vagabond.moi_nhan_vien.chep_zalo', { k: r.k }); }
    catch (e) { frame(td, '<div class="emp"><div class="e1">⚠️</div><div>' + h(errMsg(e)) + '</div></div>'); return; }
  }
  var k = frame(td, '<div class="card" style="padding:12px 16px"><div style="font-size:13px;color:var(--ui-text-2,#475467);margin-bottom:8px;line-height:1.5">' +
    (+r.theo_so ? 'Gửi riêng cho ' + h(r.ho_ten || r.sdt) + ' qua Zalo số ' + h(r.sdt) + '. Người này đăng nhập bằng mã Zalo gửi về đúng số đó.</div>' :
      'Gửi riêng cho ' + h(r.ho_ten) + ', không dán vào nhóm: link đặt mật khẩu chỉ dành cho người này.</div>') +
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

/* THUẦN (v917): số di động 10 số bắt đầu bằng 0 (cùng cách đọc với máy chủ moi_nhan_vien.so_10), sai là rỗng. */
function mnvSo10(v) {
  var so = String(v || '').replace(/[^0-9]/g, '');
  if (so.length === 11 && so.indexOf('84') === 0) so = so.slice(2);
  else if (so.length === 10 && so.charAt(0) === '0') so = so.slice(1);
  return so.length === 9 ? '0' + so : '';
}
/* Sau khi mời: chưa gửi được tin Zalo thì mở ngay màn chép lời mời để dán Zalo. */
function mnvSauMoi(kq, r) {
  toast((kq && kq.loi_nhan) || 'Đã gửi lời mời.', 5500);
  mnvForm = null; mnvKq = null;
  if (kq && kq.chu && r) { go(function () { return scrMoiNvZalo(r, kq.chu); }); return; }
  go(scrMoiNv, true);
}

/* Form mời: năm ô. Mã danh mục (bộ phận, điểm làm) chọn từ danh sách, máy chủ kiểm lại. */
var mnvForm = null;
function scrMoiNvForm() {
  var kq = mnvKq || {};
  if (!mnvForm) mnvForm = mnvFormMoi('tay');
  var s = mnvForm, laPns = s.loai === 'pns', tuOb = s.nguon === 'ob' && s.ob;
  var nhan = function (t, phu) {
    return '<div style="font-size:14px;font-weight:700;color:var(--ui-ink,#101828);margin:14px 0 6px">' + t + '</div>' +
      (phu ? '<div style="font-size:13px;color:var(--ui-text-2,#475467);margin:-2px 0 6px;line-height:1.45">' + phu + '</div>' : '');
  };
  var o = function (id, gt, them) { return '<input class="nt" id="' + id + '" style="height:46px" value="' + h(gt || '') + '"' + (them || '') + '>'; };
  var chips = function (attr, ds, dang, mau) {
    return kmHangChip(ds.map(function (x) {
      return posChipNut(attr + '="' + h(x.k) + '"', h(x.t), dang === x.k, false, mau).replace('style="', 'style="min-height:44px;');
    }).join(''));
  };
  var phuCua = function (ds, k) { var x = ds.filter(function (y) { return y.k === k; })[0]; return x ? x.p : ''; };
  var chipDiem = chips('data-mnvdiem', [{ k: '', t: 'Chưa chọn' }].concat((kq.diem || []).map(function (x) { return { k: x.k, t: x.ten }; })), s.diem, '#4338ca');
  /* Chức vụ quản lý cấp quyền duyệt, xếp lịch: chỉ Kế toán, giám đốc (moi_pns) thấy; máy chủ chặn lần nữa. */
  var dsCv = +kq.moi_pns ? MNV_CHUC_VU : MNV_CHUC_VU.slice(0, 1);
  var chucVu = nhan('Cấp quản lý', phuCua(MNV_CHUC_VU, s.chuc_vu) + (+kq.moi_pns ? (s.chuc_vu !== 'nhan_vien' ? ' Tự cấp quyền trong Quyền nhân sự khi gửi lời mời.' : '') : ' Cấp quản lý do Kế toán hoặc giám đốc chọn.')) +
    chips('data-mnvcv', dsCv, s.chuc_vu, '#0d9488');
  var than;
  if (tuOb) {
    var r = s.ob, dong = function (t, v) {
      return '<div style="display:flex;flex-direction:row;gap:12px;padding:10px 0;border-top:1px solid #f2f4f7;font-size:14px">' +
        '<div style="flex:none;width:42%;color:var(--ui-text-2,#475467)">' + t + '</div><div style="flex:1;min-width:0;font-weight:600;color:var(--ui-ink,#101828);overflow-wrap:anywhere">' + (v ? h(v) : '<span style="color:#98a2b3;font-weight:400">Chưa có</span>') + '</div></div>';
    };
    var loaiNv = MNV_LOAI_NV.filter(function (x) { return x.k === r.loai_nv; })[0];
    than = '<div class="card" style="padding:12px 16px">' +
      '<div style="display:flex;flex-direction:row;align-items:center;gap:8px;margin-bottom:6px"><span style="font-size:18px">📋</span><div style="flex:1;font-size:14px;font-weight:700">Lấy từ đề xuất onboard</div>' + dgChip(r.nhan_tt || 'Kế toán đã duyệt', 'g') + '</div>' +
      '<div style="font-size:13px;color:var(--ui-text-2,#475467);margin-bottom:6px;line-height:1.45">' + h([r.nguoi_duyet ? 'Duyệt bởi ' + r.nguoi_duyet : '', r.ngay_duyet ? obDmy(r.ngay_duyet) : ''].filter(Boolean).join(', ')) +
        '. Cần sửa thì sửa ở đề xuất onboard.</div>' +
      dong('Họ và tên', r.ho_ten) + dong('Email', r.email) + dong('Số điện thoại', r.sdt) + dong('Ngày gia nhập công ty', obDmy(r.ngay_bat_dau)) + dong('Chi nhánh', r.noi_lam) +
      dong('Bộ phận', r.ten_bo_phan) + dong('Loại nhân viên', loaiNv ? loaiNv.t + ' (' + loaiNv.p.replace('.', '').toLowerCase() + ')' : r.hinh_thuc) +
      dong('Phân loại', r.phan_loai) + dong('Mức lương chính thức', r.luong ? money(r.luong) + (r.cach_tinh_luong === 'Theo giờ' ? ' đ/giờ' : ' đ/tháng') : '') +
      dong('Thử việc', r.thang_thu_viec ? r.thang_thu_viec + ' tháng, ' + r.ty_le_thu_viec + '% lương' : 'Không thử việc') + '</div>' +
      (r.email || mnvSo10(r.sdt) ? '' : '<div class="card" style="padding:12px 16px;border:1.5px solid #fecaca;background:#fef2f2;font-size:14px;line-height:1.45;color:#991b1b">' +
        'Đề xuất chưa có số điện thoại đúng của người mới nên chưa mời được. Mở đề xuất onboard ở Tuyển dụng, sửa số rồi duyệt lại.</div>') +
      (!r.email && mnvSo10(r.sdt) ? '<div style="font-size:13px;color:var(--ui-text-2,#475467);margin:0 16px 8px;line-height:1.5">Đề xuất không có email: máy gửi tin Zalo mời tới số ' +
        h(mnvSo10(r.sdt)) + ', người mới đăng nhập bằng mã Zalo.</div>' : '') +
      '<div class="card" style="padding:4px 16px 16px">' + chucVu + '</div>';
  } else if (!laPns) {
    /* v917 (anh Việt 19/12/2026): mời chỉ bằng số điện thoại. Bộ phận, nơi làm, ngày bắt đầu, loại
       nhân viên người mới tự điền trong hồ sơ; gói quyền theo bộ phận xếp khi duyệt hồ sơ. */
    than = '<div class="card" style="padding:4px 16px 16px">' +
      nhan('Số điện thoại', 'Máy gửi tin Zalo có link vào app tới số này. Người được mời đăng nhập bằng mã Zalo gửi về số đó.') +
      o('mnv_sdt', s.sdt, ' type="tel" inputmode="tel" maxlength="20" autocomplete="off" placeholder="Ví dụ 0901 234 567"') +
      nhan('Họ và tên', 'Không bắt buộc. Để nhận ra trong danh sách; người mới tự ghi lại đúng như giấy tờ.') +
      o('mnv_ho_ten', s.ho_ten, ' maxlength="140" autocomplete="off"') + '</div>' +
      '<div class="card" style="padding:12px 16px;font-size:13px;color:var(--ui-text-2,#475467);line-height:1.55">' +
      '<div style="font-size:14px;font-weight:700;color:var(--ui-ink,#101828);margin-bottom:4px">Người được mời tự điền</div>' +
      'Họ tên, bộ phận, nơi làm, ngày bắt đầu, loại nhân viên, căn cước, tài khoản nhận lương. Máy soát căn cước, tên chủ tài khoản; ' +
      'người duyệt hồ sơ xem lại rồi bấm Duyệt, lúc đó tài khoản mới được mở đúng phân hệ của bộ phận.</div>';
  } else {
    than = '<div class="card" style="padding:4px 16px 16px">' +
      (laPns ? '<div style="font-size:14px;font-weight:700;margin:14px 0 2px">Tài khoản Phòng Nhân sự</div>' :
        '<div style="font-size:13px;color:var(--ui-text-2,#475467);margin:14px 0 0;line-height:1.45">Mời thủ công cho nhân viên cũ. Người mới tuyển thì mời từ đề xuất onboard đã duyệt để không nhập lại.</div>') +
      nhan('Họ và tên', 'Ghi như trên giấy tờ.') + o('mnv_ho_ten', s.ho_ten, ' maxlength="140" autocomplete="off"') +
      nhan('Email', 'Là tên đăng nhập. Thư mời có link đặt mật khẩu gửi tới đây.') + o('mnv_email', s.email, ' type="email" inputmode="email" maxlength="140" autocomplete="off"') +
      nhan('Số điện thoại', 'Bỏ trống được.') + o('mnv_sdt', s.sdt, ' inputmode="tel" maxlength="20"') +
      (laPns ? '' :
        nhan('Ngày gia nhập công ty', 'Ngày bắt đầu làm ở tiệm.') + o('mnv_ngay', s.ngay_bat_dau, ' type="date"') +
        ((kq.diem || []).length ? nhan('Chi nhánh', 'Nơi người này làm, theo Cài đặt chấm công.') + chipDiem : '') +
        nhan('Bộ phận', 'Chọn trong danh mục bộ phận.') + '<button type="button" data-mnvbpchon="1" style="margin:0;min-height:46px;width:100%;text-align:left;padding:8px 12px;border-radius:10px;border:1.5px solid #d0d5dd;background:#fff;cursor:pointer;font-size:15px">' +
          (s.ten_bo_phan ? h(s.ten_bo_phan) : '<span style="color:var(--ui-text-3,#98a2b3)">Chọn bộ phận</span>') + ' <span style="float:right;color:var(--ui-text-3,#98a2b3)">›</span></button>' +
        chucVu +
        nhan('Loại nhân viên', phuCua(MNV_LOAI_NV, s.loai_nv) || 'Toàn thời gian lương tháng, bán thời gian lương giờ.') + chips('data-mnvlnv', MNV_LOAI_NV, s.loai_nv, '#075985')) +
      '</div>' + (laPns ? '' : '<div style="font-size:13px;color:var(--ui-text-2,#475467);margin:0 16px 16px;line-height:1.5">Không nhập lương ở đây. Lương người mới ghi ở Đề xuất onboard; lương nhân viên cũ Phòng Nhân sự giữ.</div>');
  }
  var k = frame('Mời nhân viên', than, { footer: '<button type="button" class="btn" data-mnvgui="1" style="margin:0;min-height:48px">Gửi lời mời</button>' });
  var doc = function () {
    var g = function (id) { var x = document.querySelector('#' + id); return x ? x.value : ''; };
    if (tuOb) return;
    s.ho_ten = g('mnv_ho_ten'); s.sdt = g('mnv_sdt');
    if (laPns) s.email = g('mnv_email');
    if (!laPns) s.ngay_bat_dau = g('mnv_ngay');
  };
  var bam = async function (e) {
    var t;
    if ((t = e.target.closest('[data-mnvcv]'))) { doc(); s.chuc_vu = t.getAttribute('data-mnvcv'); scrMoiNvForm(); return; }
    if ((t = e.target.closest('[data-mnvlnv]'))) { doc(); s.loai_nv = t.getAttribute('data-mnvlnv'); scrMoiNvForm(); return; }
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
      if (tuOb && !s.ob.email && !mnvSo10(s.ob.sdt)) { toast('Đề xuất onboard chưa có số điện thoại đúng của người mới. Sửa số ở đề xuất rồi duyệt lại.', 5000); return; }
      if (!tuOb && !laPns) {
        if (!mnvSo10(s.sdt)) { toast('Số điện thoại chưa đúng. Nhập số di động 10 số.', 3500); return; }
        if (!await hoiCo('Mời số ' + mnvSo10(s.sdt) + '?', 'Máy tạo tài khoản đăng nhập bằng số này và gửi tin Zalo có link vào app. Người được mời tự điền hồ sơ.', 'Gửi lời mời')) return;
        busy(true);
        try {
          var kqs = await api('vagabond.moi_nhan_vien.moi', { du_lieu: JSON.stringify({ loai: 'nhan_vien', sdt: s.sdt, ho_ten: s.ho_ten }) });
          busy(false); mnvSauMoi(kqs, { k: kqs.k, ho_ten: String(s.ho_ten || '').trim(), sdt: mnvSo10(s.sdt), theo_so: 1 });
        } catch (er1) { busy(false); toast(errMsg(er1), 5500); }
        return;
      }
      var thieu = !String(s.ho_ten).trim() ? 'Chưa nhập họ tên.' : ((laPns || (tuOb && s.email)) && !/^[^@\s]+@[^@\s]+\.[a-z]{2,}$/i.test(String(s.email).trim()) ? 'Email chưa đúng.' :
        (!laPns && !s.bo_phan ? 'Chưa chọn bộ phận.' : (!laPns && !tuOb && !s.loai_nv ? 'Chưa chọn loại nhân viên.' :
        (!laPns && !tuOb && s.chuc_vu === 'ql_diem' && !s.diem ? 'Quản lý điểm bán cần chọn chi nhánh.' : ''))));
      if (thieu) { toast(thieu, 3500); return; }
      if (!await hoiCo('Gửi lời mời cho ' + s.ho_ten + '?', 'Máy tạo tài khoản app (email đã có tài khoản thì dùng tài khoản đó) và gửi email mời tới ' + s.email + '.', 'Gửi lời mời')) return;
      busy(true);
      try {
        /* Mời từ đề xuất: chỉ gửi mã đề xuất và chức vụ, máy chủ đọc mọi ô từ đề xuất đã duyệt. */
        var gui = tuOb ? { loai: 'nhan_vien', onboard: s.ob.ma, chuc_vu: s.chuc_vu } : { loai: s.loai, ho_ten: s.ho_ten, email: s.email, sdt: s.sdt,
          bo_phan: laPns ? '' : s.bo_phan, diem: laPns ? '' : s.diem, ngay_bat_dau: laPns ? '' : s.ngay_bat_dau,
          chuc_vu: laPns ? '' : s.chuc_vu, loai_nv: laPns ? '' : s.loai_nv };
        var kq2 = await api('vagabond.moi_nhan_vien.moi', { du_lieu: JSON.stringify(gui) });
        busy(false);
        mnvSauMoi(kq2, tuOb ? { k: kq2.k, ho_ten: s.ob.ho_ten, sdt: mnvSo10(s.ob.sdt), theo_so: s.ob.email ? 0 : 1 } : null);
      } catch (er) { busy(false); toast(errMsg(er), 5000); }
    }
  };
  mnvGan(k, bam);
}
