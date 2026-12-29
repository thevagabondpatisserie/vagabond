/* ==================== v702 Ô Nhân viên (nhân sự đợt 1c) ====================

Danh sách người có hồ sơ nhân sự hoặc hồ sơ Nhân viên, cho Kế toán, giám đốc và Phòng
Nhân sự (máy chủ chặn ở thu_viec.nhan_vien). Không có lương, giấy tờ, số tài khoản. Ba hàng
chip: trạng thái làm việc có đếm, bộ phận, ngày vào làm. Chạm một người mở bảng việc: hồ sơ
nhân sự, đánh giá thử việc, phiếu onboard. Chỉ xem và mở, không có ô nhập nên không có
bản nháp. */

var NV_NHOM = [
  { k: 'dang', t: 'Đang làm' }, { k: 'thu_viec', t: 'Thử việc' }, { k: 'chinh_thuc', t: 'Chính thức' },
  { k: 'nghi', t: 'Đã nghỉ' }, { k: 'tat_ca', t: 'Tất cả' }
];
var NV_NGAY = [{ k: '', t: 'Mọi lúc' }, { k: '30', t: '30 ngày' }, { k: '90', t: '90 ngày' }, { k: 'nam', t: 'Năm nay' }];
/* v793 (anh Việt 12/12/2026, như iPOS HRM): lọc thêm theo địa điểm làm việc, chức vụ, loại
   nhân viên. Giá trị '' là tất cả; '-' là người chưa ghi ô đó. */
var NV_THEM = [{ k: 'dd', o: 'chi_nhanh', t: 'Địa điểm làm việc', tat: 'Mọi địa điểm' }, { k: 'cv', o: 'chuc_danh', t: 'Chức danh', tat: 'Mọi chức danh' },
  /* v997: Chức danh là việc trong bộ phận (Designer, Barista), khai ở màn Bộ phận; Cấp quản lý là ô đi kèm quyền. */
  { k: 'cql', o: 'chuc_vu', t: 'Cấp quản lý', tat: 'Mọi cấp' },
  { k: 'lnv', o: 'loai_nv', t: 'Loại nhân viên', tat: 'Mọi loại' }];
var nvLocS = { nhom: 'dang', bp: '', ngay: '', tim: '', the: '', dd: '', cv: '', cql: '', lnv: '' };
function nvLocMoi() { return { nhom: 'dang', bp: '', ngay: '', tim: '', the: '', dd: '', cv: '', cql: '', lnv: '' }; }
/* THUẦN: giá trị lọc của một người ở ô o ('-' khi trống). */
function nvGt(r, o) { return String((r || {})[o] || '').trim() || '-'; }
var nvKq = null;

/* THUẦN: ngày YYYY-MM-DD cách hôm nay bao nhiêu ngày (âm là đã qua). */
function nvCach(ngay, homNay) {
  var a = String(ngay || '').match(/^(\d{4})-(\d{2})-(\d{2})/), b = String(homNay || '').match(/^(\d{4})-(\d{2})-(\d{2})/);
  if (!a || !b) return null;
  return Math.round((Date.UTC(+a[1], +a[2] - 1, +a[3]) - Date.UTC(+b[1], +b[2] - 1, +b[3])) / 86400000);
}
/* THUẦN: người này có thuộc ô tóm tắt không. sap: thử việc hết trong 7 ngày tới, chưa gửi
   Phòng Nhân sự; qua: quá hạn đánh giá. */
function nvThe(r, the, homNay) {
  if (the === 'qua') return r.chu === 'Quá hạn đánh giá' || r.chu === 'Quá hạn ghi nhận';
  if (the === 'sap') {
    var c = nvCach(r.het_thu_viec, homNay);
    return r.nhom === 'thu_viec' && c != null && c >= 0 && c <= 7 && ['Đã gửi Phòng Nhân sự', 'Hoàn tất'].indexOf(r.dg_tt || '') < 0;
  }
  return true;
}
/* THUẦN: lọc danh sách. Ô tìm lọc thêm cùng các chip đang chọn. Bỏ qua một khoá (bo) để đếm
   số trên chip của chính hàng đó. */
function nvLoc(rows, loc, homNay, bo) {
  loc = loc || {};
  return (rows || []).filter(function (r) {
    if (loc.tim && !vgbKhop([r.ho_ten, r.ten_bo_phan, r.chi_nhanh, r.chuc_danh, r.chuc_vu], loc.tim)) return false;
    for (var i = 0; i < NV_THEM.length; i++) {
      var x = NV_THEM[i];
      if (bo !== x.k && loc[x.k] && nvGt(r, x.o) !== loc[x.k]) return false;
    }
    if (bo !== 'the' && loc.the && !nvThe(r, loc.the, homNay)) return false;
    if (bo !== 'nhom') {
      var n = loc.nhom || 'dang';
      if (n === 'dang' && r.nhom === 'nghi') return false;
      if (n !== 'dang' && n !== 'tat_ca' && r.nhom !== n) return false;
    }
    if (bo !== 'bp' && loc.bp && r.bo_phan !== loc.bp) return false;
    if (bo !== 'ngay' && loc.ngay) {
      var c = nvCach(r.ngay_vao, homNay);
      if (c == null) return false;
      if (loc.ngay === 'nam') { if (String(r.ngay_vao).slice(0, 4) !== String(homNay).slice(0, 4)) return false; }
      else if (-c > +loc.ngay || c > 0) return false;
    }
    return true;
  });
}
/* THUẦN: số trên chip từng hàng (đếm trên danh sách đã qua các hàng khác). */
function nvDem(rows, loc, homNay) {
  var dsN = nvLoc(rows, loc, homNay, 'nhom'), dsB = nvLoc(rows, loc, homNay, 'bp'), dsD = nvLoc(rows, loc, homNay, 'ngay');
  var nhom = {}, bp = {}, ngay = {}, them = {};
  NV_THEM.forEach(function (x) {
    var ds = nvLoc(rows, loc, homNay, x.k), m = { '': ds.length };
    ds.forEach(function (r) { var g = nvGt(r, x.o); m[g] = (m[g] || 0) + 1; });
    them[x.k] = m;
  });
  NV_NHOM.forEach(function (x) { nhom[x.k] = nvLoc(dsN, { nhom: x.k }, homNay).length; });
  dsB.forEach(function (r) { if (r.bo_phan) bp[r.bo_phan] = (bp[r.bo_phan] || 0) + 1; });
  bp[''] = dsB.length;
  NV_NGAY.forEach(function (x) { ngay[x.k] = nvLoc(dsD, { nhom: 'tat_ca', ngay: x.k }, homNay).length; });
  var goc = nvLoc(rows, Object.assign({}, loc, { the: '' }), homNay);
  return { nhom: nhom, bp: bp, ngay: ngay, them: them,
    sap: goc.filter(function (r) { return nvThe(r, 'sap', homNay); }).length,
    qua: goc.filter(function (r) { return nvThe(r, 'qua', homNay); }).length };
}

async function scrNv() {
  if (qvChan('NSNV', 'Nhân viên')) return;
  if (typeof QB !== 'undefined') QB.nv = null;
  var tieuDe = 'Nhân viên';
  if (!qvCo('NSNV', coQuyenXemNv())) {
    frame(tieuDe, '<div class="emp"><div class="e1">🔒</div><div>Danh sách nhân viên chỉ mở cho Kế toán, giám đốc, Phòng Nhân sự và người được gán ở Quyền nhân sự.</div></div>');
    return;
  }
  frame(tieuDe, '<div class="emp"><div class="e1">⏳</div><div>Đang đọc danh sách nhân viên...</div></div>');
  try { nvKq = await api('vagabond.thu_viec.nhan_vien', {}); }
  catch (e) {
    var k0 = frame(tieuDe, '<div class="emp"><div class="e1">⚠️</div><div>' + h(errMsg(e)) + '</div>' +
      '<button type="button" class="btn gh" data-nvthu="1" style="margin:16px auto 0;width:auto;padding:0 16px;min-height:44px">Thử lại</button></div>');
    k0.onclick = function (ev) { if (ev.target.closest('[data-nvthu]')) go(scrNv, true); };
    return;
  }
  nvVe();
}

function nvVe() {
  var kq = nvKq || { dong: [] }, rows = kq.dong || [], hn = kq.hom_nay, loc = nvLocS;
  if (kq.chi_doc) {
    frame('Nhân viên', '<div class="card" style="padding:12px 14px">Đang ẩn liên hệ, hồ sơ và thu nhập. Chỉ người có quyền nhân sự xem được.</div>' +
      '<div class="sec">' + rows.length + ' nhân viên</div>' + (rows.length ? rows.map(function (r) { return '<div class="card" style="padding:12px 14px"><b>' + h(r.ho_ten || '') + '</b><div>' + h(r.ten_bo_phan || '') + ' · ' + h(r.chuc_danh || '') + '</div><div>' + h(r.chu || '') + ' · ' + h(dmy(r.ngay_vao || '')) + '</div></div>'; }).join('') : '<div class="emp">Chưa có nhân viên trong công ty.</div>'));
    return;
  }
  var dem = nvDem(rows, loc, hn);
  var ds = nvLoc(rows, loc, hn);
  var chip = function (attr, chu, so, dang, mau) { return posChipNut(attr, chu + ' ' + money(so || 0), dang, false, mau || '#0d9488').replace('style="', 'style="min-height:44px;'); };
  /* Hàng chip cuộn ngang (luật màn danh sách 2b mục 3), chừa lề hai bên. */
  var hang = function (noiDung) { return '<div class="cuon-ngang" style="display:flex;flex-direction:row;flex-wrap:nowrap;gap:7px;overflow-x:auto;padding:2px 0">' + noiDung + '</div>'; };
  var nhanHang = function (c) { return '<div style="font-size:13px;font-weight:700;color:var(--ui-text-2,#667085);margin:0 0 -3px">' + c + '</div>'; };
  var bpTen = {};
  rows.forEach(function (r) { if (r.bo_phan) bpTen[r.bo_phan] = r.ten_bo_phan || r.bo_phan; });
  var hangNhom = NV_NHOM.map(function (x) { return chip('data-nvnhom="' + x.k + '"', x.t, dem.nhom[x.k], (loc.nhom || 'dang') === x.k, x.k === 'nghi' || x.k === 'tat_ca' ? '#475467' : '#0d9488'); }).join('');
  var hangBp = [chip('data-nvbp=""', 'Mọi bộ phận', dem.bp[''], !loc.bp, '#4338ca')].concat(Object.keys(bpTen).sort(function (a, b) { return String(bpTen[a]).localeCompare(String(bpTen[b]), 'vi'); }).map(function (b) {
    return chip('data-nvbp="' + h(b) + '"', h(bpTen[b]), dem.bp[b] || 0, loc.bp === b, '#4338ca');
  })).join('');
  /* v793: hàng Địa điểm làm việc, Chức vụ, Loại nhân viên: giá trị lấy từ chính danh sách, chỉ hiện
     hàng có từ hai giá trị trở lên (hoặc đang lọc). */
  var hangThem = NV_THEM.map(function (x) {
    var gt = {};
    rows.forEach(function (r) { gt[nvGt(r, x.o)] = 1; });
    var ds = Object.keys(gt).sort(function (a, b) { return a === '-' ? 1 : (b === '-' ? -1 : a.localeCompare(b, 'vi')); });
    if (ds.length < 2 && !loc[x.k]) return null;
    var m = dem.them[x.k] || {};
    return { ten: x.t, html: hang([chip('data-nvthem="' + x.k + '" data-gt=""', x.tat, m[''], !loc[x.k], '#7c3aed')].concat(ds.map(function (g) {
      return chip('data-nvthem="' + x.k + '" data-gt="' + h(g) + '"', h(g === '-' ? 'Chưa ghi' : g), m[g] || 0, loc[x.k] === g, '#7c3aed');
    })).join('')) };
  });
  var hangNgay = NV_NGAY.map(function (x) { return chip('data-nvngay="' + x.k + '"', x.t, dem.ngay[x.k], (loc.ngay || '') === x.k, '#075985'); }).join('');
  var oThe = function (k, ten, so, mau) {
    return '<button type="button" class="btn gh" data-nvthe="' + k + '" aria-label="' + ten + ' ' + so + '" style="margin:0;min-height:48px;flex:1 1 0;min-width:0;width:auto;padding:8px 12px;' +
      'display:flex;flex-direction:row;align-items:center;justify-content:space-between;gap:8px;border-radius:12px;' + (loc.the === k ? 'border:2px solid ' + mau + ';' : '') + '">' +
      '<span style="font-size:13px;color:var(--ui-text-2,#475467);text-align:left;white-space:nowrap;overflow:hidden;text-overflow:ellipsis">' + ten + '</span>' +
      '<span style="font-size:20px;font-weight:700;color:' + (so ? mau : 'var(--ui-text-3,#98a2b3)') + '">' + so + '</span></button>';
  };
  var tom = '<div class="card" style="padding:12px"><div style="display:flex;flex-direction:row;gap:8px">' +
    oThe('sap', 'Sắp hết thử việc', dem.sap, '#92400e') + oThe('qua', 'Quá hạn đánh giá', dem.qua, '#b42318') + '</div></div>';
  var tim = '<div style="margin:0 12px 8px"><input class="nt" id="nv_tim" type="search" style="height:46px" placeholder="Tìm theo tên, bộ phận, chức danh" value="' + h(loc.tim || '') + '" aria-label="Tìm nhân viên"></div>';
  var loc3 = '<div class="card" data-nvchip="1" style="padding:12px;display:flex;flex-direction:column;gap:9px">' +
    locGon([{ ten: 'Trạng thái', html: hang(hangNhom) }, { ten: 'Bộ phận', html: hang(hangBp) }].concat(hangThem, [{ ten: 'Ngày vào làm', ngay: 1, html: hang(hangNgay) }])) + '</div>';
  var dong;
  if (!rows.length) {
    dong = '<div class="emp"><div class="e1">👥</div><div style="line-height:1.55">Chưa có nhân viên nào trên app.<br>Người mới hiện ở đây sau khi Phòng Nhân sự duyệt onboard. ' +
      (+kq.chuyen_ho_so ? 'Nhân viên đang làm: bấm Chuyển hồ sơ từ iPOS HRM ở trên.' : 'Nhân viên đang làm sẽ có sau khi Phòng Nhân sự chuyển hồ sơ từ iPOS HRM.') + '</div></div>';
  } else if (!ds.length) {
    dong = '<div class="emp"><div class="e1">🔎</div><div>Không có ai khớp bộ lọc.</div>' +
      '<button type="button" class="btn gh" data-nvbo="1" style="margin:16px auto 0;width:auto;padding:0 16px;min-height:44px">Bỏ lọc</button></div>';
  } else {
    dong = '<div class="card" style="padding:0 12px">' + ds.map(function (r, i) {
      var hsN = r.ho_so && !+r.ho_so_duyet && r.ho_so_nhan && r.ho_so_nhan.length ? r.ho_so_nhan : null;
      return '<div role="button" tabindex="0" data-phim="1" data-nvdong="' + i + '" style="display:flex;flex-direction:row;align-items:center;gap:12px;min-height:64px;padding:12px 0;' +
        (i ? 'border-top:1px solid #f2f4f7;' : '') + 'cursor:pointer">' +
        (r.anh ? '<img alt="" src="' + h(r.anh) + '" loading="lazy" style="flex:none;width:44px;height:44px;border-radius:50%;object-fit:cover;background:#f2f4f7">'
          : '<span aria-hidden="true" style="flex:none;width:44px;height:44px;border-radius:50%;display:flex;align-items:center;justify-content:center;background:#ccfbf1;color:#115e59;font-weight:700;font-size:15px">' + h(tdChuCai(r.ho_ten)) + '</span>') +
        '<div style="flex:1;min-width:0"><div style="font-size:15px;font-weight:700;color:var(--ui-ink,#101828);overflow-wrap:anywhere">' + h(r.ho_ten) + '</div>' +
        '<div style="font-size:13px;color:var(--ui-text-2,#475467);margin-top:2px">' + h([r.ten_bo_phan, r.chuc_danh, r.chi_nhanh, r.ngay_vao ? 'vào ' + obDmy(r.ngay_vao) : ''].filter(Boolean).join(' · ')) + '</div>' +
        (r.phu ? '<div style="font-size:13px;margin-top:2px;color:' + (r.mau === 'r' ? '#b42318' : 'var(--ui-text-2,#475467)') + '">' + h(r.phu) + '</div>' : '') +
        '<div style="margin-top:6px;display:flex;flex-direction:row;flex-wrap:wrap;gap:6px">' + dgChip(r.chu, r.mau) + (hsN ? dgChip('Hồ sơ ' + String(hsN[0]).toLowerCase(), hsN[1] === 'r' ? 'r' : 'y') : '') +
          (r.ho_so && +r.chua_tk ? dgChip('Chưa có tài khoản', 'y') : '') + '</div></div>' +
        '<span style="color:var(--ui-text-3,#98a2b3);font-size:20px">›</span></div>';
    }).join('') + '</div>';
  }
  /* v703: nút chuyển hồ sơ nhân viên đang làm từ iPOS HRM (Phòng Nhân sự và giám đốc). */
  var chuyen = +kq.chuyen_ho_so ? '<div style="margin:0 12px 8px"><button type="button" class="btn gh" data-nvchuyen="1" style="margin:0;min-height:48px">' +
    '📥 Chuyển hồ sơ từ iPOS HRM</button>' +
    /* v793: ngày chính thức, kỳ thử việc từ iPOS (cùng quyền với chuyển hồ sơ). */
    '<button type="button" class="btn gh" data-nvtvi="1" style="margin:8px 0 0;min-height:48px">Nhập ngày chính thức từ iPOS</button>' +
    /* v828: ghi chính thức hàng loạt người thử việc từ iPOS. */
    '<button type="button" class="btn gh" data-nvtct="1" style="margin:8px 0 0;min-height:48px">Ghi chính thức hàng loạt</button></div>' : '';
  var html = '<div style="font-size:13px;color:var(--ui-text-2,#475467);margin:0 16px 8px">' + money(ds.length) + ' người khớp bộ lọc. Không hiện lương, giấy tờ.</div>' +
    chuyen + tim + tom + loc3 + nsNutXuat('data-nvxuat="1"', 'Xuất Excel') + dong + '<div style="height:20px"></div>';
  var k = frame('Nhân viên', html);
  var o = k.querySelector('#nv_tim');
  if (o) {
    o.oninput = function () {
      nvLocS.tim = o.value;
      nvVe();
    };
  }
  k.onclick = function (e) {
    var t;
    /* Tệp gồm đúng các dòng đang hiện (cùng hàm lọc nvLoc với danh sách); máy chủ vẫn tự lọc phạm vi. */
    if (e.target.closest('[data-nvxuat]')) { nsXuat('nhan_vien', { chi: nvLoc((nvKq || {}).dong || [], nvLocS, (nvKq || {}).hom_nay).map(function (r) { return r.k; }) }); return; }
    if ((t = e.target.closest('[data-nvnhom]'))) { nvLocS.nhom = t.getAttribute('data-nvnhom'); nvVe(); return; }
    if ((t = e.target.closest('[data-nvbp]'))) { nvLocS.bp = t.getAttribute('data-nvbp'); nvVe(); return; }
    if ((t = e.target.closest('[data-nvngay]'))) { nvLocS.ngay = t.getAttribute('data-nvngay'); nvVe(); return; }
    if ((t = e.target.closest('[data-nvthem]'))) { nvLocS[t.getAttribute('data-nvthem')] = t.getAttribute('data-gt'); nvVe(); return; }
    if ((t = e.target.closest('[data-nvthe]'))) {
      var th = t.getAttribute('data-nvthe');
      nvLocS.the = nvLocS.the === th ? '' : th;
      if (nvLocS.the) nvLocS.nhom = 'dang';
      nvVe(); return;
    }
    if (e.target.closest('[data-nvchuyen]')) { go(scrChuyenHs); return; }
    if (e.target.closest('[data-nvtvi]')) { go(scrTvIpos); return; }
    if (e.target.closest('[data-nvtct]')) { go(scrTvCt); return; }
    if (e.target.closest('[data-nvbo]')) { nvLocS = nvLocMoi(); nvVe(); return; }
    if ((t = e.target.closest('[data-nvdong]'))) nvMo(ds[+t.getAttribute('data-nvdong')]);
  };
}

/* Bảng việc của một người: chỉ hiện việc người xem làm được. */
function nvMo(r) {
  if (!r) return;
  var viec = [];
  if (r.ho_so && +r.xem_ho_so) viec.push({ value: 'hs', label: 'Mở hồ sơ nhân sự', phu: 'Thông tin, căn cước, tài khoản nhận lương, giấy tờ · ' + ((r.ho_so_nhan || [])[0] || ''), icon: '🪪' });
  if (r.onboard && r.het_thu_viec && (r.danh_gia || +(nvKq || {}).quyen_danh_gia)) {
    viec.push({ value: 'dg', label: r.danh_gia ? 'Mở đánh giá thử việc' : 'Đánh giá thử việc sớm', phu: r.danh_gia ? r.chu : 'Hệ thống tự tạo phiếu trước khi hết thử việc; mở sớm nếu cần', icon: '⭐' });
  }
  if (r.onboard) viec.push({ value: 'ob', label: 'Mở phiếu onboard', phu: 'Ngày bắt đầu, lương, thời gian thử việc', icon: '🧑‍💼' });
  /* v703 Codex #637: người còn thử việc theo iPOS: Phòng Nhân sự ghi nhận khi iPOS hết kỳ. */
  if (r.tv_ipos && +(nvKq || {}).ghi_nhan_tv) {
    viec.push({ value: 'tvct', label: 'Ghi nhận đã chính thức', phu: 'Theo iPOS hết kỳ thử việc. Không gửi email, không tạo phiếu đánh giá', icon: '✅' });
    viec.push({ value: 'tvnghi', label: 'Ghi nhận đã nghỉ việc', phu: 'Thử việc không đạt hoặc đã nghỉ trên iPOS', icon: '⛔' });
  }
  if (r.ho_so && +r.chua_tk && +(nvKq || {}).chuyen_ho_so) viec.push({ value: 'tk', label: 'Mời tạo tài khoản app', phu: 'Tạo tài khoản theo email trên hồ sơ và gửi email mời hoàn thiện hồ sơ', icon: '✉️' });
  /* v794: người đang làm có hồ sơ: đề xuất phiếu biến động (Kế toán, giám đốc duyệt; máy chủ kiểm phạm vi). */
  if (r.ho_so && r.nhan_vien && r.nhom !== 'nghi') {
    viec.push({ value: 'bdnghi', label: 'Báo nghỉ việc', phu: 'Ngày làm cuối, lý do, ngày nhân viên báo; Kế toán duyệt', icon: '📝' });
    viec.push({ value: 'bddoi', label: 'Đổi lương, cấp quản lý', phu: 'Lương, phụ cấp, cấp quản lý, loại nhân viên, bộ phận, địa điểm; Kế toán duyệt', icon: '🔁' });
  }
  if (typeof coMoCaiDatNs === 'function' && coMoCaiDatNs() && (r.ho_so || r.nhan_vien)) viec.push({ value: 'quyenbp', label: 'Bộ phận kiêm nhiệm và ngoại lệ', phu: 'Soạn đề xuất quyền của người này, chưa áp dụng', icon: '🔐' });
  if (!viec.length) {
    /* v706: người được gán nút Nhân viên chỉ xem danh sách; có hồ sơ mà không có việc thì nói đúng lý do. */
    toast(r.ho_so ? 'Bạn được xem danh sách. Mở hồ sơ, phiếu onboard, đánh giá thử việc do Phòng Nhân sự làm.'
      : 'Người này chưa có hồ sơ nhân sự trên app. Phòng Nhân sự chuyển hồ sơ từ iPOS HRM ở ô Nhân viên.', 4500);
    return;
  }
  sheet(r.ho_ten, viec, '', function (it) {
    if (it.value === 'quyenbp') qbNvMo(r);
    else if (it.value === 'hs') go(function () { return scrHsns(r.ho_so, true); });
    else if (it.value === 'dg') go(function () { return r.danh_gia ? scrDgtv(r.danh_gia, null, true) : scrDgtv('', r.onboard, true); });
    else if (it.value === 'ob') go(function () { return scrObPhieu('', r.onboard, true); });
    else if (it.value === 'tk') nvMoiTk(r);
    else if (it.value === 'bdnghi' || it.value === 'bddoi') { bdMoPhieu(r.ho_so, r.ho_ten, it.value === 'bdnghi' ? 'Nghỉ việc' : 'Thay đổi'); }
    else if (it.value === 'tvct' || it.value === 'tvnghi') nvGhiTv(r, it.value === 'tvct' ? 'chinh_thuc' : 'nghi');
  });
}

async function nvGhiTv(r, kq) {
  var ngay = await hoiNgay((nvKq || {}).hom_nay || '', kq === 'chinh_thuc' ? 'Ngày chính thức theo iPOS' : 'Ngày nghỉ việc theo iPOS');
  if (!ngay) return;
  if (!await hoiCo(kq === 'chinh_thuc' ? 'Ghi nhận ' + r.ho_ten + ' chính thức?' : 'Ghi nhận ' + r.ho_ten + ' đã nghỉ việc?',
    (kq === 'chinh_thuc' ? 'Hồ sơ Nhân viên ghi ngày chính thức ' : 'Hồ sơ Nhân viên chuyển sang Đã nghỉ từ ') + obDmy(ngay) + '. Không gửi email.',
    kq === 'chinh_thuc' ? 'Ghi nhận chính thức' : 'Ghi nhận đã nghỉ', kq !== 'chinh_thuc')) return;
  try {
    await api('vagabond.thu_viec.ghi_nhan_tv', { ho_so: r.ho_so, ket_qua: kq, ngay: ngay });
    toast('Đã ghi nhận.', 3000);
    nvKq = null; go(scrNv, true);
  } catch (e) { toast(errMsg(e), 5000); }
}

async function nvMoiTk(r) {
  if (!await hoiCo('Mời ' + r.ho_ten + ' tạo tài khoản app?', 'Hệ thống tạo tài khoản theo email trên hồ sơ (email đã có tài khoản thì dùng tài khoản đó) ' +
    'và gửi email mời đặt mật khẩu, hoàn thiện hồ sơ nhân sự.', 'Gửi email mời')) return;
  try {
    await api('vagabond.chuyen_ho_so.moi_tai_khoan', { ma: r.ho_so });
    toast('Đã gửi email mời ' + r.ho_ten + '.', 3500);
    nvKq = null; go(scrNv, true);
  } catch (e) { toast(errMsg(e), 5000); }
}
