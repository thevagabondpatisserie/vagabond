/* ==================== v703 Chuyển hồ sơ nhân viên từ iPOS HRM ====================

Tài liệu nhân sự mục 8.2, anh Việt chốt 30/11/2026: Phòng Nhân sự hoặc giám đốc xuất
Danh sách nhân viên trên iPOS HRM (nút Xuất Excel), tải lên đây, xem chạy thử rồi bấm
Chuyển thật. Tệp chỉ giữ trong bộ nhớ của màn, không lưu lên site. Chọn người và bộ phận
không có ô gõ chữ nên không dùng bản nháp; rời màn thì chọn lại tệp. */

var CHS_KQ = [
  { k: '', t: 'Tất cả' }, { k: 'se_tao', t: 'Sẽ tạo' }, { k: 'da_co', t: 'Đã có' }, { k: 'bo_qua', t: 'Bỏ qua' }
];
var CHS_NAM = [{ k: '', t: 'Mọi lúc' }, { k: '1', t: 'Dưới 1 năm' }, { k: '3', t: '1 tới 3 năm' }, { k: '9', t: 'Trên 3 năm' }];
var chsS = null;

/* THUẦN: số năm làm (làm tròn xuống) từ ngày vào tới hôm nay. */
function chsNam(ngay, homNay) {
  var c = nvCach(ngay, homNay);
  return c == null ? null : Math.floor(-c / 365.25);
}
/* THUẦN: lọc dòng chạy thử theo chip. bo: bỏ qua một hàng để đếm số trên chip hàng đó. */
function chsLoc(dong, loc, homNay, bo) {
  loc = loc || {};
  return (dong || []).filter(function (r) {
    if (bo !== 'kq' && loc.kq && r.kq !== loc.kq) return false;
    if (bo !== 'bp' && loc.bp && r.bo_phan_ipos !== loc.bp) return false;
    if (bo !== 'nam' && loc.nam) {
      var n = chsNam(r.ngay_vao, homNay);
      if (n == null) return false;
      if (loc.nam === '1' && n >= 1) return false;
      if (loc.nam === '3' && (n < 1 || n >= 3)) return false;
      if (loc.nam === '9' && n < 3) return false;
    }
    if (loc.tim && !vgbKhop([r.ho_ten, r.email, r.ma_ipos, r.bo_phan_ipos], loc.tim)) return false;
    return true;
  });
}
/* THUẦN: mã iPOS sẽ gửi đi khi bấm Chuyển thật: dòng Sẽ tạo còn được tích. */
function chsChon(dong, bo) {
  return (dong || []).filter(function (r) { return r.kq === 'se_tao' && !(bo || {})[r.ma_ipos]; }).map(function (r) { return r.ma_ipos; });
}
/* THUẦN: bộ phận iPOS còn thiếu bộ phận trên app, chỉ tính bộ phận có người đang được chọn. */
function chsThieuBp(kq, bo) {
  var can = {};
  (kq.dong || []).forEach(function (r) { if (r.kq === 'se_tao' && !(bo || {})[r.ma_ipos] && r.bo_phan_ipos) can[r.bo_phan_ipos] = 1; });
  return (kq.bo_phan || []).filter(function (b) { return can[b.ipos] && !b.chon; }).map(function (b) { return b.ipos; });
}

function chsKhoi() { return { tep: '', tenTep: '', kq: null, bo: {}, banDo: {}, loc: { kq: 'se_tao', bp: '', nam: '', tim: '' }, xong: null, dang: 0 }; }

async function scrChuyenHs() {
  if (!chsS) chsS = chsKhoi();
  chsVe();
}

async function chsChayThu() {
  chsS.dang = 1; chsVe();
  try {
    var kq = await api('vagabond.chuyen_ho_so.chay_thu', { tep: chsS.tep, ban_do_bp: JSON.stringify(chsS.banDo) });
    chsS.kq = kq; chsS.dang = 0; chsS.loi = '';
    (kq.bo_phan || []).forEach(function (b) { if (b.chon && !(b.ipos in chsS.banDo)) chsS.banDo[b.ipos] = b.chon; });
  } catch (e) { chsS.dang = 0; chsS.kq = null; chsS.loi = errMsg(e); }
  chsVe();
}

function chsVe() {
  var s = chsS, kq = s.kq, hn = (nvKq || {}).hom_nay || new Date().toISOString().slice(0, 10);
  var buoc = function (so, tieu, noi) {
    return '<div style="display:flex;flex-direction:row;gap:12px;align-items:flex-start;padding:8px 0">' +
      '<span style="flex:none;width:28px;height:28px;border-radius:50%;background:#0f766e;color:#fff;font-weight:700;display:flex;align-items:center;justify-content:center;font-size:14px">' + so + '</span>' +
      '<div style="flex:1;min-width:0"><div style="font-size:15px;font-weight:700;color:var(--ui-ink,#101828)">' + tieu + '</div>' +
      '<div style="font-size:13px;color:var(--ui-text-2,#475467);margin-top:2px;line-height:1.5">' + noi + '</div></div></div>';
  };
  var dau = '<div class="card" style="padding:12px 16px">' +
    buoc(1, 'Xuất danh sách trên iPOS HRM', 'Vào Nhân viên, Danh sách nhân viên, bấm Xuất Excel.') +
    buoc(2, 'Chọn tệp vừa xuất', 'Hệ thống chạy thử, chưa ghi gì. Tệp không lưu lên app.') +
    buoc(3, 'Xem lại rồi Chuyển thật', 'Mỗi người có hồ sơ Nhân viên và hồ sơ nhân sự điền sẵn. Không chuyển lương. Không sửa gì bên iPOS.') +
    '<input type="file" id="chs_tep" accept=".xlsx,application/vnd.openxmlformats-officedocument.spreadsheetml.sheet" style="display:none">' +
    '<button type="button" class="btn" data-chstep="1" style="margin:8px 0 4px;min-height:48px">' + (s.tenTep ? 'Chọn tệp khác' : 'Chọn tệp Excel') + '</button>' +
    (s.tenTep ? '<div style="font-size:13px;color:var(--ui-text-2,#475467);text-align:center">Tệp: ' + h(s.tenTep) + '</div>' : '') +
    '<button type="button" class="btn gh" data-chstvi="1" style="margin:8px 0 0;min-height:48px">Nhập ngày chính thức từ iPOS</button>' +
    '<button type="button" class="btn gh" data-chsdi="1" style="margin:8px 0 0;min-height:48px">Duyệt hồ sơ chuyển từ iPOS</button>' +
    '<button type="button" class="btn gh" data-chspdi="1" style="margin:8px 0 0;min-height:48px">Nhập số ngày phép</button></div>';
  var than = '', footer = '';
  if (s.xong) {
    var chuaTk = s.xong.tao.filter(function (t) { return !+t.co_tai_khoan; }).length;
    than = '<div class="card" style="padding:16px"><div style="font-size:17px;font-weight:700;color:#067647">Đã chuyển ' + money(s.xong.so) + ' người</div>' +
      '<div style="font-size:14px;color:var(--ui-text-2,#475467);margin-top:6px;line-height:1.55">Người có tài khoản app nhận việc "Kiểm tra và bổ sung hồ sơ nhân sự" trong Việc cần làm.' +
      (chuaTk ? ' ' + money(chuaTk) + ' người chưa có tài khoản app: mở ô Nhân viên, chạm tên, chọn Mời tạo tài khoản.' : '') + '</div>' +
      '<button type="button" class="btn" data-chsnv="1" style="margin-top:12px;min-height:48px">Mở ô Nhân viên</button></div>';
  } else if (s.dang) {
    than = '<div class="emp"><div class="e1">⏳</div><div>Đang đọc tệp và chạy thử...</div></div>';
  } else if (s.loi) {
    than = '<div class="emp"><div class="e1">⚠️</div><div>' + h(s.loi) + '</div></div>';
  } else if (!kq) {
    than = '<div class="emp"><div class="e1">📄</div><div>Chưa chọn tệp. Chọn tệp Excel ở bước 2 để xem danh sách sẽ chuyển.</div></div>';
  } else {
    than = chsBang(kq, hn);
    var n = chsChon(kq.dong, s.bo).length, thieu = chsThieuBp(kq, s.bo);
    footer = '<div style="display:flex;flex-direction:column;gap:6px">' +
      (thieu.length ? '<div style="font-size:13px;color:#b42318;text-align:center">Còn ' + thieu.length + ' bộ phận chưa chọn bộ phận trên app</div>' : '') +
      '<button type="button" class="btn" data-chsthat="1" style="min-height:48px"' + (!n || thieu.length ? ' disabled' : '') + '>Chuyển thật ' + money(n) + ' người</button></div>';
  }
  var k = frame('Chuyển hồ sơ từ iPOS HRM', dau + than + '<div style="height:20px"></div>', footer ? { footer: footer } : {});
  var inp = k.querySelector('#chs_tep');
  if (inp) inp.onchange = function () {
    var f = inp.files && inp.files[0];
    if (!f) return;
    if (f.size > 5 * 1024 * 1024) { toast('Tệp lớn hơn 5 MB, không giống danh sách nhân viên.', 4000); return; }
    var fr = new FileReader();
    fr.onload = function () { chsS = chsKhoi(); chsS.tep = String(fr.result || ''); chsS.tenTep = f.name; chsChayThu(); };
    fr.onerror = function () { toast('Không đọc được tệp. Chọn lại.', 3500); };
    fr.readAsDataURL(f);
  };
  var o = k.querySelector('#chs_tim');
  if (o) o.oninput = function () {
    chsS.loc.tim = o.value; var vt = o.selectionStart; chsVe();
    var o2 = document.querySelector('#chs_tim'); if (o2) { o2.focus(); try { o2.setSelectionRange(vt, vt); } catch (e) { } }
  };
  k.onclick = chsBam;
  var vf = k.parentNode && k.parentNode.querySelector('.vf');
  if (vf) vf.onclick = chsBam;
}

function chsBang(kq, hn) {
  var s = chsS, loc = s.loc, dong = kq.dong || [];
  var chip = function (attr, chu, so, dang, mau) { return posChipNut(attr, chu + ' ' + money(so || 0), dang, false, mau || '#0d9488').replace('style="', 'style="min-height:44px;'); };
  var hang = function (noi) { return '<div class="cuon-ngang" style="display:flex;flex-direction:row;flex-wrap:nowrap;gap:7px;overflow-x:auto;padding:2px 0">' + noi + '</div>'; };
  var nhanHang = function (c) { return '<div style="font-size:13px;font-weight:700;color:var(--ui-text-2,#667085);margin:0 0 -3px">' + c + '</div>'; };
  var dK = chsLoc(dong, loc, hn, 'kq'), dB = chsLoc(dong, loc, hn, 'bp'), dN = chsLoc(dong, loc, hn, 'nam');
  var hK = CHS_KQ.map(function (x) {
    return chip('data-chskq="' + x.k + '"', x.t, x.k ? dK.filter(function (r) { return r.kq === x.k; }).length : dK.length, (loc.kq || '') === x.k,
      x.k === 'bo_qua' ? '#b42318' : (x.k === 'da_co' ? '#475467' : '#0d9488'));
  }).join('');
  var bpDs = {};
  dong.forEach(function (r) { if (r.bo_phan_ipos) bpDs[r.bo_phan_ipos] = 1; });
  var hB = [chip('data-chsbp=""', 'Mọi bộ phận', dB.length, !loc.bp, '#4338ca')].concat(Object.keys(bpDs).sort().map(function (b) {
    return chip('data-chsbp="' + h(b) + '"', h(b), dB.filter(function (r) { return r.bo_phan_ipos === b; }).length, loc.bp === b, '#4338ca');
  })).join('');
  var hN = CHS_NAM.map(function (x) { return chip('data-chsnam="' + x.k + '"', x.t, chsLoc(dN, { nam: x.k }, hn).length, (loc.nam || '') === x.k, '#075985'); }).join('');
  var dem = kq.dem || {};
  var tom = '<div class="card" style="padding:12px 16px;font-size:14px;color:var(--ui-text-2,#475467);line-height:1.55">Tệp có <b>' + money(dem.tong) + '</b> dòng: ' +
    money(dem.se_tao) + ' sẽ tạo, ' + money(dem.da_co) + ' đã có trên app (không ghi đè), ' + money(dem.bo_qua) + ' bỏ qua.' +
    (+dem.dang_tv ? '<br>' + money(dem.dang_tv) + ' người còn thử việc hoặc chưa rõ trên iPOS: hệ thống không đổi thành Chính thức, ' +
      'Phòng Nhân sự theo dõi tới hết kỳ trên iPOS rồi ghi nhận ở ô Nhân viên.' : '') + '</div>';
  var tenBp = {};
  (kq.ds_bo_phan || []).forEach(function (b) { tenBp[b.ma] = b.ten; });
  var bpTh = (kq.bo_phan || []).length ? '<div class="card" style="padding:12px 16px"><div style="font-size:15px;font-weight:700;color:var(--ui-ink,#101828)">Bộ phận trên app</div>' +
    '<div style="font-size:13px;color:var(--ui-text-2,#475467);margin:2px 0 6px">Chọn bộ phận trên app cho từng bộ phận iPOS. Hệ thống đã đoán sẵn chỗ khớp tên.</div>' +
    (kq.bo_phan || []).map(function (b, i) {
      var ma = s.banDo[b.ipos] || '';
      return '<div style="display:flex;flex-direction:row;align-items:center;gap:10px;min-height:52px;' + (i ? 'border-top:1px solid #f2f4f7;' : '') + '">' +
        '<div style="flex:1;min-width:0"><div style="font-size:14px;font-weight:700;color:var(--ui-ink,#101828)">' + h(b.ipos) + '</div>' +
        '<div style="font-size:13px;color:var(--ui-text-2,#475467)">' + money(b.so) + ' người</div></div>' +
        '<button type="button" class="btn gh" data-chsbpchon="' + i + '" style="margin:0;width:auto;max-width:58%;min-height:44px;padding:0 12px;' +
        (ma ? '' : 'border:2px solid #b42318;color:#b42318;') + 'white-space:nowrap;overflow:hidden;text-overflow:ellipsis">' + h(ma ? (tenBp[ma] || ma) : 'Chọn bộ phận') + '</button></div>';
    }).join('') + '</div>' : '';
  var tim = '<div style="margin:0 12px 8px"><input class="nt" id="chs_tim" type="search" style="height:46px" placeholder="Tìm theo tên, email, mã" value="' + h(loc.tim || '') + '" aria-label="Tìm người trong tệp"></div>';
  var loc3 = '<div class="card" style="padding:12px;display:flex;flex-direction:column;gap:9px">' +
    locGon([
      { ten: 'Kết quả', html: hang(hK) },
      { ten: 'Bộ phận iPOS', html: hang(hB) },
      { ten: 'Thâm niên', html: hang(hN) }]) + '</div>';
  var ds = chsLoc(dong, loc, hn);
  var mauKq = { se_tao: 'g', da_co: 'x', bo_qua: 'r' }, chuKq = { se_tao: 'Sẽ tạo', da_co: 'Đã có', bo_qua: 'Bỏ qua' };
  var dongHtml = !ds.length ? '<div class="emp"><div class="e1">🔎</div><div>Không có dòng nào khớp bộ lọc.</div></div>' :
    '<div class="card" style="padding:0 12px">' + ds.map(function (r, i) {
      var bo = !!s.bo[r.ma_ipos], co = r.kq === 'se_tao';
      var phu = r.kq === 'bo_qua' ? r.ly_do : (r.kq === 'da_co' ? (r.khac && r.khac.length ? 'Khác trên app: ' + r.khac.join(', ') + '. Không ghi đè.' : 'Trùng khớp hồ sơ trên app.') :
        (r.thieu && r.thieu.length ? 'Chưa có: ' + r.thieu.join(', ') + '. Nhân viên tự bổ sung sau.' : ''));
      return '<div style="display:flex;flex-direction:row;align-items:center;gap:12px;min-height:64px;padding:10px 0;' + (i ? 'border-top:1px solid #f2f4f7;' : '') + '">' +
        '<span aria-hidden="true" style="flex:none;width:44px;height:44px;border-radius:50%;display:flex;align-items:center;justify-content:center;background:#ccfbf1;color:#115e59;font-weight:700;font-size:15px">' + h(tdChuCai(r.ho_ten || '?')) + '</span>' +
        '<div style="flex:1;min-width:0"><div style="font-size:15px;font-weight:700;color:var(--ui-ink,#101828);overflow-wrap:anywhere">' + h(r.ho_ten || '(không tên)') + '</div>' +
        '<div style="font-size:13px;color:var(--ui-text-2,#475467);margin-top:2px;overflow-wrap:anywhere">' + h([r.ma_ipos, r.bo_phan_ipos, r.chi_nhanh, r.ngay_vao ? 'vào ' + obDmy(r.ngay_vao) : ''].filter(Boolean).join(' · ')) + '</div>' +
        (phu ? '<div style="font-size:13px;margin-top:2px;color:' + (r.kq === 'bo_qua' ? '#b42318' : 'var(--ui-text-2,#475467)') + '">' + h(phu) + '</div>' : '') +
        '<div style="margin-top:6px;display:flex;flex-direction:row;flex-wrap:wrap;gap:6px">' + dgChip(co && bo ? 'Không chuyển' : chuKq[r.kq], co && bo ? 'x' : mauKq[r.kq]) +
        (co && r.thu_viec && r.thu_viec !== 'Chính thức' ? dgChip(r.thu_viec === 'Đang thử việc' ? 'Thử việc iPOS' : 'Chưa rõ thử việc', 'y') : '') + '</div></div>' +
        (co ? '<label style="flex:none;display:flex;align-items:center;justify-content:center;width:44px;height:44px;cursor:pointer" aria-label="Chuyển ' + h(r.ho_ten) + '">' +
          '<input type="checkbox" data-chsbo="' + h(r.ma_ipos) + '"' + (bo ? '' : ' checked') + ' style="width:24px;height:24px;accent-color:#0d9488"></label>' : '') + '</div>';
    }).join('') + '</div>';
  return tom + bpTh + tim + loc3 + dongHtml;
}

async function chsBam(e) {
  var t, s = chsS;
  if (e.target.closest('[data-chstep]')) { var i = document.querySelector('#chs_tep'); if (i) i.click(); return; }
  if (e.target.closest('[data-chsnv]')) { chsS = null; go(scrNv, true); return; }
  if (e.target.closest('[data-chstvi]')) { go(scrTvIpos); return; }
  if (e.target.closest('[data-chspdi]')) { go(scrPhepIpos); return; }
  if (e.target.closest('[data-chsdi]')) { await chsDuyetIpos(); return; }
  if ((t = e.target.closest('[data-chskq]'))) { s.loc.kq = t.getAttribute('data-chskq'); chsVe(); return; }
  if ((t = e.target.closest('[data-chsbp]'))) { s.loc.bp = t.getAttribute('data-chsbp'); chsVe(); return; }
  if ((t = e.target.closest('[data-chsnam]'))) { s.loc.nam = t.getAttribute('data-chsnam'); chsVe(); return; }
  if ((t = e.target.closest('[data-chsbo]'))) {
    var ma = t.getAttribute('data-chsbo');
    if (t.checked) delete s.bo[ma]; else s.bo[ma] = 1;
    chsVe(); return;
  }
  if ((t = e.target.closest('[data-chsbpchon]'))) {
    var b = (s.kq.bo_phan || [])[+t.getAttribute('data-chsbpchon')];
    if (!b) return;
    var muc = (s.kq.ds_bo_phan || []).map(function (x) { return { value: x.ma, label: x.ten || x.ma, phu: x.ten && x.ten !== x.ma ? x.ma : '' }; });
    sheet('Bộ phận trên app cho ' + b.ipos, muc, s.banDo[b.ipos] || '', function (it) {
      s.banDo[b.ipos] = it.value; b.chon = it.value; chsVe();
    }, true);
    return;
  }
  if (e.target.closest('[data-chsthat]')) {
    var chon = chsChon(s.kq.dong, s.bo);
    if (!chon.length || chsThieuBp(s.kq, s.bo).length) return;
    if (!await hoiCo('Chuyển thật ' + chon.length + ' người?',
      'Hệ thống tạo ' + chon.length + ' hồ sơ Nhân viên và hồ sơ nhân sự điền sẵn từ iPOS HRM. Không tạo tài khoản, không gửi email, không chuyển lương. ' +
      'Không sửa gì bên iPOS. Chạy lại tệp này sau đó sẽ không tạo trùng.', 'Chuyển ' + chon.length + ' người')) return;
    s.dang = 1; chsVe();
    try {
      s.xong = await api('vagabond.chuyen_ho_so.chuyen_that', { tep: s.tep, chon: JSON.stringify(chon), ban_do_bp: JSON.stringify(s.banDo) });
      s.dang = 0; s.tep = ''; nvKq = null;
    } catch (er) { s.dang = 0; toast(errMsg(er), 5000); }
    chsVe();
  }
}

/* v793 Duyệt hồ sơ chuyển từ iPOS (anh Việt 12/12/2026: "tự duyệt hết, lấy theo thông tin
   bên iPOS HRM"). Chạy thử đếm, hỏi lại, rồi duyệt. Lời đồng ý dùng dữ liệu vẫn chờ chính
   nhân viên; giấy tờ còn thiếu báo lại theo từng mục. */
var CHS_DI = 0;
async function chsDuyetIpos() {
  if (CHS_DI) return;
  CHS_DI = 1;
  try {
    var kh = await api('vagabond.chuyen_ho_so.chay_thu_duyet', {});
    var dem = kh.dem || {}, n = +dem.se_duyet || 0, ten = kh.ten_kq || {};
    var khac = Object.keys(dem).filter(function (k) { return k !== 'se_duyet'; })
      .map(function (k) { return (ten[k] || k) + ': ' + dem[k]; });
    if (!n) { await baoTin('Không còn hồ sơ chuyển từ iPOS nào chờ duyệt thay.' + (khac.length ? '\n' + khac.join('\n') : ''), 'Duyệt hồ sơ chuyển từ iPOS'); return; }
    if (!await hoiCo('Duyệt ' + n + ' hồ sơ?',
      'Duyệt theo thông tin đã chuyển từ iPOS HRM, không chờ nhân viên tự gửi. Hồ sơ khoá sau khi duyệt. ' +
      'Lời đồng ý dùng dữ liệu vẫn để nhân viên tự xác nhận.' + (khac.length ? '\n\nKhông duyệt:\n' + khac.join('\n') : ''),
      'Duyệt ' + n + ' hồ sơ')) return;
    var kq = await api('vagabond.chuyen_ho_so.duyet_ipos', {});
    nvKq = null;
    var thieu = (kq.thieu || []).slice(0, 8).map(function (t) { return t.muc + ': ' + t.so + ' người'; });
    await baoTin('Đã duyệt ' + (+kq.da_duyet || 0) + ' hồ sơ.' + (thieu.length ? '\n\nGiấy tờ còn thiếu (chưa có trên iPOS):\n' + thieu.join('\n') : ''),
      'Duyệt hồ sơ chuyển từ iPOS');
  } catch (er) { toast(errMsg(er), 5000); }
  finally { CHS_DI = 0; }
}

/* ==================== v793 Nhập ngày chính thức, kỳ thử việc từ iPOS HRM ====================
Anh Việt 12/12/2026: iPOS có ngày chính thức của từng người, app đang để mọi người thử việc.
Bảng kỳ thử việc (cột Mã, Nhân viên, Email, Trạng thái thử việc, Bắt đầu thử việc, Kết thúc
thử việc) tải lên đây: người Đạt có ngày chính thức (ngày sau kết thúc thử việc) trên hồ sơ
Nhân viên, người Đang thử việc có ngày hết thử việc. Không ghi đè ngày đã có trên app. Tệp
chỉ giữ trong bộ nhớ của màn. */

var TVI_KQ = [
  { k: '', t: 'Tất cả' }, { k: 'chinh_thuc', t: 'Ghi chính thức', m: 'g' }, { k: 'thu_viec', t: 'Ghi hết thử việc', m: 'b' },
  { k: 'giu', t: 'Giữ nguyên', m: 'x' }, { k: 'khong_thay', t: 'Không thấy', m: 'y' }, { k: 'loi', t: 'Cần sửa', m: 'r' }
];
/* Codex #741 (luật 2b.3): ba hàng chip. Hàng nguồn là trạng thái thử việc ghi trên iPOS; hàng
   ngày là năm kết thúc thử việc so với hôm nay của máy chủ. */
var TVI_TT = [{ k: '', t: 'Mọi trạng thái' }, { k: 'dat', t: 'Đạt' }, { k: 'dang', t: 'Đang thử việc' }, { k: 'khong', t: 'Chưa có dữ liệu' }, { k: 'khac', t: 'Chữ khác' }];
var TVI_NAM = [{ k: '', t: 'Mọi lúc' }, { k: 'sau', t: 'Chưa hết kỳ' }, { k: 'nay', t: 'Năm nay' }, { k: 'truoc', t: 'Năm trước' }, { k: 'cu', t: 'Cũ hơn' }, { k: 'trong', t: 'Chưa có ngày' }];
var tviS = null;
function tviKhoi() { return { tep: '', tenTep: '', kq: null, loc: { kq: '', tt: '', nam: '', tim: '' }, xong: null, dang: 0, loi: '' }; }
/* THUẦN: nhóm năm kết thúc thử việc của một dòng so với hôm nay (yyyy-mm-dd). */
function tviNam(kt, homNay) {
  if (!kt) return 'trong';
  if (homNay && kt > homNay) return 'sau';
  var n = +String(kt).slice(0, 4), nay = +String(homNay || '').slice(0, 4);
  if (!nay || n === nay) return 'nay';
  return n === nay - 1 ? 'truoc' : 'cu';
}
/* THUẦN: lọc dòng theo ba hàng chip và ô tìm. bo: bỏ qua một hàng để đếm số trên chip hàng đó. */
function tviLoc(dong, loc, bo, homNay) {
  loc = loc || {};
  return (dong || []).filter(function (r) {
    if (bo !== 'kq' && loc.kq && r.kq !== loc.kq) return false;
    if (bo !== 'tt' && loc.tt && (r.tt || 'khac') !== loc.tt) return false;
    if (bo !== 'nam' && loc.nam && tviNam(r.kt, homNay) !== loc.nam) return false;
    if (loc.tim && !vgbKhop([r.ho_ten, r.email], loc.tim)) return false;
    return true;
  });
}
/* THUẦN: số người sẽ được ghi khi bấm Ghi thật. */
function tviSoGhi(kq) {
  var d = (kq && kq.dem) || {};
  return (+d.chinh_thuc || 0) + (+d.thu_viec || 0);
}
async function scrTvIpos() {
  if (!tviS) tviS = tviKhoi();
  tviVe();
}
async function tviChayThu() {
  tviS.dang = 1; tviVe();
  try { tviS.kq = await api('vagabond.chuyen_ho_so.chay_thu_tv', { tep: tviS.tep }); tviS.loi = ''; }
  catch (e) { tviS.kq = null; tviS.loi = errMsg(e); }
  tviS.dang = 0; tviVe();
}
function tviVe() {
  var s = tviS, kq = s.kq;
  var dau = '<div class="card" style="padding:12px 16px;font-size:14px;color:var(--ui-text-2,#475467);line-height:1.55">' +
    '<div style="font-size:15px;font-weight:700;color:var(--ui-ink,#101828)">Bảng kỳ thử việc từ iPOS HRM</div>' +
    'Tệp Excel có các cột Mã, Nhân viên, Email, Trạng thái thử việc, Bắt đầu thử việc, Kết thúc thử việc. ' +
    'Người Đạt thử việc được ghi ngày chính thức là ngày sau ngày kết thúc thử việc. Người đang thử việc được ghi ngày hết thử việc. ' +
    'Ngày đã có trên app giữ nguyên, không ghi đè.' +
    '<input type="file" id="tvi_tep" accept=".xlsx,application/vnd.openxmlformats-officedocument.spreadsheetml.sheet" style="display:none">' +
    '<button type="button" class="btn" data-tvitep="1" style="margin:10px 0 4px;min-height:48px">' + (s.tenTep ? 'Chọn tệp khác' : 'Chọn tệp Excel') + '</button>' +
    (s.tenTep ? '<div style="font-size:13px;text-align:center">Tệp: ' + h(s.tenTep) + '</div>' : '') + '</div>';
  var than = '', footer = '';
  if (s.xong) {
    than = '<div class="card" style="padding:16px"><div style="font-size:17px;font-weight:700;color:#067647">Đã ghi ' + money(s.xong.da_ghi || 0) + ' người</div>' +
      '<div style="font-size:14px;color:var(--ui-text-2,#475467);margin-top:6px;line-height:1.55">Ô Nhân viên giờ hiện Chính thức từ ngày, hoặc Thử việc iPOS kèm ngày hết thử việc. ' +
      'Hết kỳ mà chưa ghi nhận thì người đó hiện Quá hạn ghi nhận.</div>' +
      '<button type="button" class="btn" data-tvinv="1" style="margin-top:12px;min-height:48px">Mở ô Nhân viên</button></div>';
  } else if (s.dang) {
    than = '<div class="emp"><div>Đang đọc tệp và chạy thử...</div></div>';
  } else if (s.loi) {
    than = '<div class="emp"><div style="color:#b42318">' + h(s.loi) + '</div></div>';
  } else if (!kq) {
    than = '<div class="emp"><div>Chưa chọn tệp. Chọn tệp Excel để xem trước, hệ thống chưa ghi gì.</div></div>';
  } else {
    than = tviBang(kq);
    var n = tviSoGhi(kq);
    footer = '<button type="button" class="btn" data-tvithat="1" style="min-height:48px"' + (n ? '' : ' disabled') + '>' +
      (n ? 'Ghi thật ' + money(n) + ' người' : 'Không có gì cần ghi') + '</button>';
  }
  var k = frame('Ngày chính thức từ iPOS', dau + than + '<div style="height:20px"></div>', footer ? { footer: footer } : {});
  var inp = k.querySelector('#tvi_tep');
  if (inp) inp.onchange = function () {
    var f = inp.files && inp.files[0];
    if (!f) return;
    if (f.size > 5 * 1024 * 1024) { toast('Tệp lớn hơn 5 MB, không giống bảng kỳ thử việc.', 4000); return; }
    var fr = new FileReader();
    fr.onload = function () { tviS = tviKhoi(); tviS.tep = String(fr.result || ''); tviS.tenTep = f.name; tviChayThu(); };
    fr.onerror = function () { toast('Không đọc được tệp. Chọn lại.', 3500); };
    fr.readAsDataURL(f);
  };
  var o = k.querySelector('#tvi_tim');
  if (o) o.oninput = function () {
    tviS.loc.tim = o.value; var vt = o.selectionStart; tviVe();
    var o2 = document.querySelector('#tvi_tim'); if (o2) { o2.focus(); try { o2.setSelectionRange(vt, vt); } catch (e) { } }
  };
  k.onclick = tviBam;
  var vf = k.parentNode && k.parentNode.querySelector('.vf');
  if (vf) { var nut = vf.querySelector('[data-tvithat]'); if (nut) nut.onclick = tviBam; }
}
function tviBang(kq) {
  var s = tviS, loc = s.loc, dong = kq.dong || [], hn = kq.hom_nay || '';
  var chip = function (attr, chu, so, dang, mau) { return posChipNut(attr, chu + ' ' + money(so), dang, false, mau).replace('style="', 'style="min-height:44px;'); };
  var dK = tviLoc(dong, loc, 'kq', hn), dT = tviLoc(dong, loc, 'tt', hn), dN = tviLoc(dong, loc, 'nam', hn);
  var chips = TVI_KQ.map(function (x) {
    var so = x.k ? dK.filter(function (r) { return r.kq === x.k; }).length : dK.length;
    return chip('data-tvikq="' + x.k + '"', x.t, so, (loc.kq || '') === x.k, x.m === 'r' ? '#b42318' : '#0d9488');
  }).join('');
  var chipTt = TVI_TT.map(function (x) {
    var so = x.k ? dT.filter(function (r) { return (r.tt || 'khac') === x.k; }).length : dT.length;
    return so || !x.k || loc.tt === x.k ? chip('data-tvitt="' + x.k + '"', x.t, so, (loc.tt || '') === x.k, '#4338ca') : '';
  }).join('');
  var chipNam = TVI_NAM.map(function (x) {
    var so = x.k ? dN.filter(function (r) { return tviNam(r.kt, hn) === x.k; }).length : dN.length;
    return chip('data-tvinam="' + x.k + '"', x.t, so, (loc.nam || '') === x.k, '#075985');
  }).join('');
  var tom = '<div class="card" style="padding:12px 16px;font-size:14px;color:var(--ui-text-2,#475467);line-height:1.55">Tệp có <b>' + money(dong.length) + '</b> người: ' +
    TVI_KQ.slice(1).map(function (x) { return money((kq.dem || {})[x.k] || 0) + ' ' + x.t.toLowerCase(); }).join(', ') + '.</div>';
  var tim = '<div style="margin:0 12px 8px"><input class="nt" id="tvi_tim" type="search" style="height:46px" placeholder="Tìm theo tên, email" value="' + h(loc.tim || '') + '" aria-label="Tìm người trong tệp"></div>';
  var mot = function (ten, noi) {
    return '<div style="font-size:13px;font-weight:700;color:var(--ui-text-2,#667085);margin:0 0 -3px">' + ten + '</div>' +
      '<div class="cuon-ngang" style="display:flex;flex-direction:row;flex-wrap:nowrap;gap:7px;overflow-x:auto;padding:2px 0">' + noi + '</div>';
  };
  var hang = '<div class="card" style="padding:12px;display:flex;flex-direction:column;gap:9px">' +
    locGon([
      { ten: 'Kết quả', html: kmHangChip(chips) },
      { ten: 'Trạng thái trên iPOS', html: kmHangChip(chipTt) },
      { ten: 'Kết thúc thử việc', html: kmHangChip(chipNam) }]) + '</div>';
  var ten = {}, mau = {};
  TVI_KQ.forEach(function (x) { ten[x.k] = x.t; mau[x.k] = x.m; });
  var ds = tviLoc(dong, loc, '', hn);
  var dongHtml = !ds.length ? '<div class="emp"><div>Không có dòng nào khớp bộ lọc.</div></div>' :
    '<div class="card" style="padding:0 12px">' + ds.map(function (r, i) {
      var ky = r.bd || r.kt ? 'Thử việc ' + (r.bd ? obDmy(r.bd) : '?') + ' - ' + (r.kt ? obDmy(r.kt) : '?') : '';
      var moi = r.kq === 'chinh_thuc' ? 'Chính thức từ ' + obDmy(r.ngay) : (r.kq === 'thu_viec' ? 'Hết thử việc ' + obDmy(r.ngay) : '');
      return '<div style="display:flex;flex-direction:row;align-items:center;gap:12px;min-height:64px;padding:10px 0;' + (i ? 'border-top:1px solid #f2f4f7;' : '') + '">' +
        '<span aria-hidden="true" style="flex:none;width:44px;height:44px;border-radius:50%;display:flex;align-items:center;justify-content:center;background:#ccfbf1;color:#115e59;font-weight:700;font-size:15px">' + h(tdChuCai(r.ho_ten || '?')) + '</span>' +
        '<div style="flex:1;min-width:0"><div style="font-size:15px;font-weight:700;color:var(--ui-ink,#101828);overflow-wrap:anywhere">' + h(r.ho_ten || '(không tên)') + '</div>' +
        '<div style="font-size:13px;color:var(--ui-text-2,#475467);margin-top:2px;overflow-wrap:anywhere">' + h([r.email, ky].filter(Boolean).join(' · ')) + '</div>' +
        (moi ? '<div style="font-size:13px;margin-top:2px;color:#067647;font-weight:600">' + h(moi) + '</div>' : '') +
        (r.ly_do ? '<div style="font-size:13px;margin-top:2px;color:' + (r.kq === 'loi' ? '#b42318' : 'var(--ui-text-2,#475467)') + '">' + h(r.ly_do) + '</div>' : '') +
        '<div style="margin-top:6px">' + dgChip(ten[r.kq] || r.kq, mau[r.kq] || 'x') + '</div></div></div>';
    }).join('') + '</div>';
  return tom + tim + hang + dongHtml;
}
async function tviBam(e) {
  var t, s = tviS;
  if (e.target.closest('[data-tvitep]')) { var i = document.querySelector('#tvi_tep'); if (i) i.click(); return; }
  if (e.target.closest('[data-tvinv]')) { tviS = null; nvKq = null; go(scrNv, true); return; }
  if ((t = e.target.closest('[data-tvikq]'))) { s.loc.kq = t.getAttribute('data-tvikq'); tviVe(); return; }
  if ((t = e.target.closest('[data-tvitt]'))) { s.loc.tt = t.getAttribute('data-tvitt'); tviVe(); return; }
  if ((t = e.target.closest('[data-tvinam]'))) { s.loc.nam = t.getAttribute('data-tvinam'); tviVe(); return; }
  if (e.target.closest('[data-tvithat]')) {
    var n = tviSoGhi(s.kq);
    if (!n || s.dang) return;
    if (!await hoiCo('Ghi ngày cho ' + n + ' người?',
      'Người Đạt thử việc được ghi ngày chính thức trên hồ sơ Nhân viên, người đang thử việc được ghi ngày hết thử việc. ' +
      'Ngày đã có trên app giữ nguyên. Không sửa gì bên iPOS.', 'Ghi ' + n + ' người')) return;
    s.dang = 1; tviVe();
    try { s.xong = await api('vagabond.chuyen_ho_so.nhap_tv', { tep: s.tep }); s.tep = ''; nvKq = null; }
    catch (er) { toast(errMsg(er), 5000); }
    s.dang = 0; tviVe();
  }
}

/* ==================== v794 Phép đã dùng trên iPOS HRM ====================
Anh Việt 11/12/2026: số phép năm đã dùng trên iPOS chưa chuyển sang app. Kế toán tải bảng
(Email, Nhân viên, Số ngày phép đã dùng) cho một loại nghỉ của một năm; app cộng vào phép đã
dùng, màn Xin nghỉ và màn duyệt thấy số còn lại đúng. Tải lại bảng thì thay số cũ của đúng
loại và năm đó. Tệp chỉ giữ trong bộ nhớ của màn. Ba hàng chip: kết quả, loại nghỉ, năm. */

var PDI_KQ = [
  { k: '', t: 'Tất cả' }, { k: 'se_ghi', t: 'Sẽ ghi', m: 'g' }, { k: 'giu', t: 'Giữ nguyên', m: 'x' },
  { k: 'khong_thay', t: 'Không thấy', m: 'y' }, { k: 'loi', t: 'Cần sửa', m: 'r' }
];
var pdiS = null;
function pdiKhoi() { return { tep: '', tenTep: '', kq: null, loai: [], ln: '', nam: 0, namNay: 0, thang: '', thangNay: '', loc: { kq: '', tim: '' }, xong: null, dang: 0, loi: '' }; }
/* THUẦN: lọc dòng theo chip kết quả và ô tìm. */
function pdiLoc(dong, loc, bo) {
  loc = loc || {};
  return (dong || []).filter(function (r) {
    if (bo !== 'kq' && loc.kq && r.kq !== loc.kq) return false;
    if (loc.tim && !vgbKhop([r.ho_ten, r.email], loc.tim)) return false;
    return true;
  });
}
/* THUẦN: chữ số ngày, nửa ngày ghi dấu phẩy. */
function pdiSo(x) {
  if (x == null || x === '') return '';
  var n = Math.round(+x * 100) / 100;
  return String(n).replace('.', ',');
}
/* v944: loại nghỉ cộng dần theo tháng thì bảng là số CÒN LẠI tới hết một tháng đã qua. */
function pdiDan() { return ((pdiS.loai || []).filter(function (l) { return l.ma === pdiS.ln; })[0] || {}).cach_cong === 'thang'; }
/* THUẦN: tháng lùi n so với "2026-12". */
function pdiThangTruoc(t, n) {
  var a = String(t || '').split('-'), i = +a[0] * 12 + (+a[1] - 1) - n;
  if (!i) return '';
  return Math.floor(i / 12) + '-' + ('0' + (i % 12 + 1)).slice(-2);
}
function pdiThangChu(t) { var a = String(t || '').split('-'); return a.length === 2 ? 'Tháng ' + (+a[1]) + '/' + a[0] : ''; }
async function scrPhepIpos() {
  if (!pdiS) pdiS = pdiKhoi();
  if (!pdiS.loai.length) {
    frame(pdiDan() ? 'Số phép còn lại' : 'Phép đã dùng từ iPOS', '<div class="emp"><div>Đang tải loại nghỉ...</div></div>');
    try {
      var r = await api('vagabond.chuyen_ho_so.loai_phep', {});
      pdiS.loai = r.loai || []; pdiS.namNay = +r.nam || new Date().getFullYear(); pdiS.nam = pdiS.nam || pdiS.namNay;
      pdiS.thangNay = r.thang || ''; pdiS.thang = pdiS.thang || pdiThangTruoc(pdiS.thangNay, 1);
      if (!pdiS.ln && pdiS.loai.length) pdiS.ln = pdiS.loai[0].ma;
    } catch (e) { pdiS.loi = errMsg(e); }
  }
  pdiVe();
}
async function pdiChayThu() {
  if (!pdiS.tep) { pdiVe(); return; }
  pdiS.dang = 1; pdiVe();
  try { pdiS.kq = await api('vagabond.chuyen_ho_so.chay_thu_phep', { tep: pdiS.tep, loai_nghi: pdiS.ln, nam: pdiS.nam, thang: pdiS.thang }); pdiS.loi = ''; }
  catch (e) { pdiS.kq = null; pdiS.loi = errMsg(e); }
  pdiS.dang = 0; pdiVe();
}
function pdiVe() {
  var s = pdiS, kq = s.kq, dan = pdiDan();
  var chip = function (attr, chu, so, dang, mau) { return posChipNut(attr, chu + (so == null ? '' : ' ' + money(so)), dang, false, mau).replace('style="', 'style="min-height:44px;'); };
  var mot = function (ten, noi) {
    return '<div style="font-size:13px;font-weight:700;color:var(--ui-text-2,#667085);margin:0 0 -3px">' + ten + '</div>' +
      '<div class="cuon-ngang" style="display:flex;flex-direction:row;flex-wrap:nowrap;gap:7px;overflow-x:auto;padding:2px 0">' + noi + '</div>';
  };
  var dong = (kq && kq.dong) || [], dK = pdiLoc(dong, s.loc, 'kq');
  var hKq = PDI_KQ.map(function (x) {
    var so = x.k ? dK.filter(function (r) { return r.kq === x.k; }).length : dK.length;
    return chip('data-pdikq="' + x.k + '"', x.t, so, (s.loc.kq || '') === x.k, x.m === 'r' ? '#b42318' : '#0d9488');
  }).join('');
  var hLn = s.loai.map(function (l) { return chip('data-pdiln="' + h(l.ma) + '"', l.ten, null, s.ln === l.ma, '#4338ca'); }).join('');
  var hNam = dan ? [1, 2, 3].map(function (i) { var t = pdiThangTruoc(s.thangNay, i); return chip('data-pdithang="' + t + '"', pdiThangChu(t), null, s.thang === t, '#075985'); }).join('') :
    [s.namNay - 1, s.namNay, s.namNay + 1].map(function (n) { return chip('data-pdinam="' + n + '"', 'Năm ' + n, null, +s.nam === n, '#075985'); }).join('');
  var dau = '<div class="card" style="padding:12px 16px;font-size:14px;color:var(--ui-text-2,#475467);line-height:1.55">' +
    '<div style="font-size:15px;font-weight:700;color:var(--ui-ink,#101828)">' + (dan ? 'Bảng số phép còn lại' : 'Bảng phép đã dùng trên iPOS HRM') + '</div>' +
    (dan ? 'Tệp Excel có cột Email, Nhân viên và Số ngày phép còn lại tới hết tháng chọn bên dưới (nửa ngày ghi 0,5). ' +
    'Từ tháng sau hệ thống tự cộng phép mỗi tháng và trừ ngày nghỉ đã duyệt; tải lại bảng thì thay số cũ.' : 'Tệp Excel có cột Email, Nhân viên và Số ngày phép đã dùng (nửa ngày ghi 0,5). Số này cộng vào phép đã dùng của loại nghỉ và năm chọn bên dưới; ' +
    'tải lại bảng thì thay số cũ, không cộng dồn.') +
    '<input type="file" id="pdi_tep" accept=".xlsx,application/vnd.openxmlformats-officedocument.spreadsheetml.sheet" style="display:none">' +
    '<button type="button" class="btn" data-pditep="1" style="margin:10px 0 4px;min-height:48px">' + (s.tenTep ? 'Chọn tệp khác' : 'Chọn tệp Excel') + '</button>' +
    (s.tenTep ? '<div style="font-size:13px;text-align:center">Tệp: ' + h(s.tenTep) + '</div>' : '') + '</div>' +
    '<div class="card" style="padding:12px;display:flex;flex-direction:column;gap:9px">' + locGon([
      { ten: 'Kết quả', html: kmHangChip(hKq) }]) +
    /* Loại nghỉ và Năm là chỗ ghi số phép vào, không phải bộ lọc: luôn hiện đủ. */
    mot('Loại nghỉ', hLn || '<span style="font-size:13px;color:#b42318">Chưa có loại nghỉ giới hạn ngày mỗi năm (Cài đặt chấm công, Loại nghỉ).</span>') +
    mot(dan ? 'Còn lại tới hết' : 'Năm', hNam) + '</div>';
  var than = '', footer = '';
  if (s.xong) {
    than = '<div class="card" style="padding:16px"><div style="font-size:17px;font-weight:700;color:#067647">Đã ghi ' + money(s.xong.da_ghi || 0) + ' người</div>' +
      '<div style="font-size:14px;color:var(--ui-text-2,#475467);margin-top:6px;line-height:1.55">' + (s.xong.den ? 'Màn Xin nghỉ và màn duyệt giờ tính ' + h(s.xong.ten_loai || '') + ' từ số còn lại vừa nhập.' :
      'Màn Xin nghỉ và màn duyệt giờ trừ số ngày đã dùng trên iPOS vào phép ' + h(s.xong.ten_loai || '') + ' năm ' + h(s.xong.nam || '') + '.') + '</div></div>';
  } else if (s.dang) {
    than = '<div class="emp"><div>Đang đọc tệp và chạy thử...</div></div>';
  } else if (s.loi) {
    than = '<div class="emp"><div style="color:#b42318">' + h(s.loi) + '</div></div>';
  } else if (!kq) {
    than = '<div class="emp"><div>Chưa chọn tệp. Chọn tệp Excel để xem trước, hệ thống chưa ghi gì.</div></div>';
  } else {
    var ten = {}, mau = {};
    PDI_KQ.forEach(function (x) { ten[x.k] = x.t; mau[x.k] = x.m; });
    var ds = pdiLoc(dong, s.loc, '');
    than = '<div style="margin:0 12px 8px"><input class="nt" id="pdi_tim" type="search" style="height:46px" placeholder="Tìm theo tên, email" value="' + h(s.loc.tim || '') + '" aria-label="Tìm người trong tệp"></div>' +
      (!ds.length ? '<div class="emp"><div>Không có dòng nào khớp bộ lọc.</div></div>' :
      '<div class="card" style="padding:0 12px">' + ds.map(function (r, i) {
        var so = r.so == null ? '' : pdiSo(r.so) + (dan ? ' ngày còn lại' : ' ngày đã dùng') + (r.cu != null && r.cu !== r.so && r.kq === 'se_ghi' ? ' (trên app đang ghi ' + pdiSo(r.cu) + ')' : '');
        return '<div style="display:flex;flex-direction:row;align-items:center;gap:12px;min-height:64px;padding:10px 0;' + (i ? 'border-top:1px solid #f2f4f7;' : '') + '">' +
          '<span aria-hidden="true" style="flex:none;width:44px;height:44px;border-radius:50%;display:flex;align-items:center;justify-content:center;background:#ccfbf1;color:#115e59;font-weight:700;font-size:15px">' + h(tdChuCai(r.ho_ten || '?')) + '</span>' +
          '<div style="flex:1;min-width:0"><div style="font-size:15px;font-weight:700;color:var(--ui-ink,#101828);overflow-wrap:anywhere">' + h(r.ho_ten || '(không tên)') + '</div>' +
          '<div style="font-size:13px;color:var(--ui-text-2,#475467);margin-top:2px;overflow-wrap:anywhere">' + h([r.email, so].filter(Boolean).join(' · ')) + '</div>' +
          (r.ly_do ? '<div style="font-size:13px;margin-top:2px;color:' + (r.kq === 'loi' ? '#b42318' : 'var(--ui-text-2,#475467)') + '">' + h(r.ly_do) + '</div>' : '') +
          '<div style="margin-top:6px">' + dgChip(ten[r.kq] || r.kq, mau[r.kq] || 'x') + '</div></div></div>';
      }).join('') + '</div>');
    var n = (kq.dem || {}).se_ghi || 0;
    footer = '<button type="button" class="btn" data-pdithat="1" style="min-height:48px"' + (n ? '' : ' disabled') + '>' + (n ? 'Ghi thật ' + money(n) + ' người' : 'Không có gì cần ghi') + '</button>';
  }
  var k = frame(pdiDan() ? 'Số phép còn lại' : 'Phép đã dùng từ iPOS', dau + than + '<div style="height:20px"></div>', footer ? { footer: footer } : {});
  var inp = k.querySelector('#pdi_tep');
  if (inp) inp.onchange = function () {
    var f = inp.files && inp.files[0];
    if (!f) return;
    if (f.size > 5 * 1024 * 1024) { toast('Tệp lớn hơn 5 MB, không giống bảng phép.', 4000); return; }
    var fr = new FileReader();
    fr.onload = function () { pdiS.tep = String(fr.result || ''); pdiS.tenTep = f.name; pdiS.xong = null; pdiS.kq = null; pdiChayThu(); };
    fr.onerror = function () { toast('Không đọc được tệp. Chọn lại.', 3500); };
    fr.readAsDataURL(f);
  };
  var o = k.querySelector('#pdi_tim');
  if (o) o.oninput = function () {
    pdiS.loc.tim = o.value; var vt = o.selectionStart; pdiVe();
    var o2 = document.querySelector('#pdi_tim'); if (o2) { o2.focus(); try { o2.setSelectionRange(vt, vt); } catch (e) { } }
  };
  k.onclick = pdiBam;
  var vf = k.parentNode && k.parentNode.querySelector('.vf');
  if (vf) { var nut = vf.querySelector('[data-pdithat]'); if (nut) nut.onclick = pdiBam; }
}
async function pdiBam(e) {
  var t, s = pdiS;
  if (e.target.closest('[data-pditep]')) { var i = document.querySelector('#pdi_tep'); if (i) i.click(); return; }
  if ((t = e.target.closest('[data-pdikq]'))) { s.loc.kq = t.getAttribute('data-pdikq'); pdiVe(); return; }
  if ((t = e.target.closest('[data-pdiln]'))) { s.ln = t.getAttribute('data-pdiln'); s.xong = null; s.kq = null; pdiChayThu(); return; }
  if ((t = e.target.closest('[data-pdithang]'))) { s.thang = t.getAttribute('data-pdithang'); s.xong = null; s.kq = null; pdiChayThu(); return; }
  if ((t = e.target.closest('[data-pdinam]'))) { s.nam = +t.getAttribute('data-pdinam'); s.xong = null; s.kq = null; pdiChayThu(); return; }
  if (e.target.closest('[data-pdithat]')) {
    var n = ((s.kq && s.kq.dem) || {}).se_ghi || 0;
    if (!n || s.dang) return;
    if (!await hoiCo(pdiDan() ? 'Ghi số phép còn lại cho ' + n + ' người?' : 'Ghi phép đã dùng cho ' + n + ' người?', pdiDan() ?
      'Số còn lại của ' + (s.kq.ten_loai || '') + ' tới hết ' + pdiThangChu(s.thang).toLowerCase() + ' của từng người. Từ tháng sau hệ thống tự cộng phép mỗi tháng.' : 'Số ngày cộng vào phép ' + (s.kq.ten_loai || '') + ' năm ' + s.nam +
      ' đã dùng của từng người; số cũ của loại và năm này được thay. Không sửa gì bên iPOS.', 'Ghi ' + n + ' người')) return;
    s.dang = 1; pdiVe();
    try { s.xong = await api('vagabond.chuyen_ho_so.nhap_phep', { tep: s.tep, loai_nghi: s.ln, nam: s.nam, thang: s.thang }); s.tep = ''; s.tenTep = ''; s.kq = null; }
    catch (er) { toast(errMsg(er), 5000); }
    s.dang = 0; pdiVe();
  }
}

/* ==================== v828 Ghi chính thức hàng loạt người thử việc từ iPOS ====================
Anh Việt 16/12/2026 (chọn phương án A): người iPOS ghi đang thử việc hoặc chưa có dữ liệu thử
việc mà đã đi làm lâu thì máy tính ngày chính thức, Kế toán hoặc giám đốc xem trước rồi bấm
một lần. Ngày: hết thử việc trên iPOS cộng 1 ngày, không có thì vào làm cộng 60 ngày. Ngày
chưa tới thì chưa ghi. Ba hàng chip: kết quả, trạng thái trên iPOS, cách tính ngày. */
var TCT_KQ = [{ k: '', t: 'Tất cả' }, { k: 'se_ghi', t: 'Sẽ ghi', m: 'g' }, { k: 'chua_toi', t: 'Chưa tới ngày', m: 'y' }, { k: 'loi', t: 'Cần sửa', m: 'r' }];
var TCT_TT = [{ k: '', t: 'Mọi trạng thái' }, { k: 'Đang thử việc', t: 'Đang thử việc' }, { k: 'Chưa rõ', t: 'Chưa có dữ liệu' }];
var TCT_CACH = [{ k: '', t: 'Mọi cách tính' }, { k: 'ipos', t: 'Theo iPOS' }, { k: 'vao_lam', t: 'Vào làm + 60 ngày' }];
var tctS = null;
function tctKhoi() { return { kq: null, loc: { kq: '', tt: '', cach: '', tim: '' }, xong: null, dang: 0, loi: '' }; }
/* THUẦN: lọc dòng theo ba hàng chip và ô tìm. bo: bỏ qua một hàng để đếm số trên chip hàng đó. */
function tctLoc(dong, loc, bo) {
  loc = loc || {};
  return (dong || []).filter(function (r) {
    if (bo !== 'kq' && loc.kq && r.kq !== loc.kq) return false;
    if (bo !== 'tt' && loc.tt && r.tv_ipos !== loc.tt) return false;
    if (bo !== 'cach' && loc.cach && r.cach !== loc.cach) return false;
    if (loc.tim && !vgbKhop([r.ho_ten, r.bo_phan], loc.tim)) return false;
    return true;
  });
}
async function scrTvCt() {
  tctS = tctKhoi();
  tctVe();
  await tctChayThu();
}
async function tctChayThu() {
  /* Codex #813: rời màn trong lúc chờ thì lời đáp cũ không vẽ đè màn mới. */
  var s = tctS, con = vgbManNay(), kq = null, loi = '';
  s.dang = 1; tctVe();
  try { kq = await api('vagabond.thu_viec.chay_thu_ct', {}); }
  catch (e) { loi = errMsg(e); }
  if (!con() || tctS !== s) return;
  s.kq = kq; s.loi = loi; s.dang = 0; tctVe();
}
function tctVe() {
  var s = tctS, kq = s.kq;
  var dau = '<div class="card" style="padding:12px 16px;font-size:14px;color:var(--ui-text-2,#475467);line-height:1.55">' +
    '<div style="font-size:15px;font-weight:700;color:var(--ui-ink,#101828)">Người thử việc chuyển từ iPOS</div>' +
    'iPOS ghi các bạn này đang thử việc hoặc chưa có dữ liệu thử việc. Máy tính ngày chính thức: ngày hết thử việc trên iPOS cộng 1 ngày, ' +
    'không có thì ngày vào làm cộng 60 ngày. Ngày chưa tới thì chưa ghi. Xem danh sách rồi bấm Ghi ở dưới.</div>';
  var than = '', footer = '';
  if (s.xong) {
    than = '<div class="card" style="padding:16px"><div style="font-size:17px;font-weight:700;color:#067647">Đã ghi chính thức ' + money(s.xong.da_ghi || 0) + ' người</div>' +
      '<div style="font-size:14px;color:var(--ui-text-2,#475467);margin-top:6px;line-height:1.55">Ô Nhân viên giờ hiện Chính thức từ ngày đã ghi. ' +
      'Cần đổi ngày của một người thì sửa ngày chính thức trên hồ sơ Nhân viên.</div>' +
      '<button type="button" class="btn" data-tctnv="1" style="margin-top:12px;min-height:48px">Mở ô Nhân viên</button></div>';
  } else if (s.dang) {
    than = '<div class="emp"><div>Đang tính ngày chính thức...</div></div>';
  } else if (s.loi) {
    than = '<div class="emp"><div style="color:#b42318">' + h(s.loi) + '</div></div>';
  } else if (!kq || !(kq.dong || []).length) {
    than = '<div class="emp"><div>Không còn ai thử việc theo iPOS chờ ghi chính thức.</div></div>';
  } else {
    than = tctBang(kq);
    var n = +((kq.dem || {}).se_ghi) || 0;
    footer = '<button type="button" class="btn" data-tctghi="1" style="min-height:48px"' + (n ? '' : ' disabled') + '>' +
      (n ? 'Ghi chính thức ' + money(n) + ' người' : 'Chưa có ai tới ngày') + '</button>';
  }
  var k = frame('Ghi chính thức hàng loạt', dau + than + '<div style="height:20px"></div>', footer ? { footer: footer } : {});
  var o = k.querySelector('#tct_tim');
  if (o) o.oninput = function () {
    tctS.loc.tim = o.value; var vt = o.selectionStart; tctVe();
    var o2 = document.querySelector('#tct_tim'); if (o2) { o2.focus(); try { o2.setSelectionRange(vt, vt); } catch (e) { } }
  };
  k.onclick = tctBam;
  var vf = k.parentNode && k.parentNode.querySelector('.vf');
  if (vf) { var nut = vf.querySelector('[data-tctghi]'); if (nut) nut.onclick = tctBam; }
}
function tctBang(kq) {
  var loc = tctS.loc, dong = kq.dong || [];
  var chip = function (attr, chu, so, dang, mau) { return posChipNut(attr, chu + ' ' + money(so), dang, false, mau).replace('style="', 'style="min-height:44px;'); };
  var dK = tctLoc(dong, loc, 'kq'), dT = tctLoc(dong, loc, 'tt'), dC = tctLoc(dong, loc, 'cach');
  var hK = TCT_KQ.map(function (x) {
    return chip('data-tctkq="' + x.k + '"', x.t, x.k ? dK.filter(function (r) { return r.kq === x.k; }).length : dK.length, (loc.kq || '') === x.k, x.m === 'r' ? '#b42318' : '#0d9488');
  }).join('');
  var hT = TCT_TT.map(function (x) {
    return chip('data-tcttt="' + h(x.k) + '"', x.t, x.k ? dT.filter(function (r) { return r.tv_ipos === x.k; }).length : dT.length, (loc.tt || '') === x.k, '#4338ca');
  }).join('');
  var hC = TCT_CACH.map(function (x) {
    return chip('data-tctcach="' + x.k + '"', x.t, x.k ? dC.filter(function (r) { return r.cach === x.k; }).length : dC.length, (loc.cach || '') === x.k, '#075985');
  }).join('');
  var mot = function (ten, noi) {
    return '<div style="font-size:13px;font-weight:700;color:var(--ui-text-2,#667085);margin:0 0 -3px">' + ten + '</div>' +
      '<div class="cuon-ngang" style="display:flex;flex-direction:row;flex-wrap:nowrap;gap:7px;overflow-x:auto;padding:2px 0">' + noi + '</div>';
  };
  var dem = kq.dem || {};
  var tom = '<div class="card" style="padding:12px 16px;font-size:14px;color:var(--ui-text-2,#475467);line-height:1.55"><b>' + money(dong.length) + '</b> người: ' +
    TCT_KQ.slice(1).map(function (x) { return money(dem[x.k] || 0) + ' ' + x.t.toLowerCase(); }).join(', ') + '.</div>';
  var tim = '<div style="margin:0 12px 8px"><input class="nt" id="tct_tim" type="search" style="height:46px" placeholder="Tìm theo tên, bộ phận" value="' + h(loc.tim || '') + '" aria-label="Tìm người"></div>';
  var hang = '<div class="card" style="padding:12px;display:flex;flex-direction:column;gap:9px">' +
    locGon([
      { ten: 'Kết quả', html: kmHangChip(hK) },
      { ten: 'Trạng thái trên iPOS', html: kmHangChip(hT) },
      { ten: 'Cách tính ngày', ngay: 1, html: kmHangChip(hC) }]) + '</div>';
  var ten = {}, mau = {};
  TCT_KQ.forEach(function (x) { ten[x.k] = x.t; mau[x.k] = x.m; });
  var tenCach = kq.ten_cach || {};
  var ds = tctLoc(dong, loc, '');
  var dongHtml = !ds.length ? '<div class="emp"><div>Không có ai khớp bộ lọc.</div></div>' :
    '<div class="card" style="padding:0 12px">' + ds.map(function (r, i) {
      var moi = r.ngay && r.kq === 'se_ghi' ? 'Chính thức từ ' + obDmy(r.ngay) + (tenCach[r.cach] ? ' · ' + tenCach[r.cach] : '') : '';
      return '<div style="display:flex;flex-direction:row;align-items:center;gap:12px;min-height:64px;padding:10px 0;' + (i ? 'border-top:1px solid #f2f4f7;' : '') + '">' +
        '<span aria-hidden="true" style="flex:none;width:44px;height:44px;border-radius:50%;display:flex;align-items:center;justify-content:center;background:#ccfbf1;color:#115e59;font-weight:700;font-size:15px">' + h(tdChuCai(r.ho_ten || '?')) + '</span>' +
        '<div style="flex:1;min-width:0"><div style="font-size:15px;font-weight:700;color:var(--ui-ink,#101828);overflow-wrap:anywhere">' + h(r.ho_ten || '(không tên)') + '</div>' +
        '<div style="font-size:13px;color:var(--ui-text-2,#475467);margin-top:2px;overflow-wrap:anywhere">' + h([r.bo_phan, r.vao ? 'vào ' + obDmy(r.vao) : ''].filter(Boolean).join(' · ')) + '</div>' +
        (moi ? '<div style="font-size:13px;margin-top:2px;color:' + (r.kq === 'se_ghi' ? '#067647' : 'var(--ui-text-2,#475467)') + ';font-weight:600">' + h(moi) + '</div>' : '') +
        (r.ly_do ? '<div style="font-size:13px;margin-top:2px;color:' + (r.kq === 'loi' ? '#b42318' : 'var(--ui-text-2,#475467)') + '">' + h(r.ly_do) + '</div>' : '') +
        '<div style="margin-top:6px">' + dgChip(ten[r.kq] || r.kq, mau[r.kq] || 'x') + '</div></div></div>';
    }).join('') + '</div>';
  return tom + tim + hang + dongHtml;
}
async function tctBam(e) {
  var t, s = tctS;
  if (e.target.closest('[data-tctnv]')) { tctS = null; nvKq = null; nvLocS.nhom = 'chinh_thuc'; go(scrNv, true); return; }
  if ((t = e.target.closest('[data-tctkq]'))) { s.loc.kq = t.getAttribute('data-tctkq'); tctVe(); return; }
  if ((t = e.target.closest('[data-tcttt]'))) { s.loc.tt = t.getAttribute('data-tcttt'); tctVe(); return; }
  if ((t = e.target.closest('[data-tctcach]'))) { s.loc.cach = t.getAttribute('data-tctcach'); tctVe(); return; }
  if (e.target.closest('[data-tctghi]')) {
    var n = +(((s.kq || {}).dem || {}).se_ghi) || 0;
    if (!n || s.dang) return;
    if (!await hoiCo('Ghi chính thức ' + n + ' người?',
      'Ghi ngày chính thức như danh sách trên vào hồ sơ Nhân viên. Người chưa tới ngày hoặc cần sửa giữ nguyên. Không gửi email, không sửa gì bên iPOS.',
      'Ghi ' + n + ' người')) return;
    var con = vgbManNay();
    s.dang = 1; tctVe();
    try { s.xong = await api('vagabond.thu_viec.ghi_ct', {}); nvKq = null; }
    catch (er) { toast(errMsg(er), 5000); }
    s.dang = 0;
    if (!con() || tctS !== s) return;
    tctVe();
  }
}
