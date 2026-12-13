/* ==================== v706 Đăng ký ca (anh Việt chốt 01/12/2026) ====================

Nhân viên tự chọn ca muốn làm trong tuần (mặc định tuần sau), bấm Gửi đăng ký. Người phụ trách
thấy ở Xếp lịch (dòng "Đăng ký"), bấm Nhận để đưa vào lịch rồi Gửi lịch cả tuần như cũ. Đăng ký
chưa phải lịch: chưa nhận thì không chấm công theo ca đó. Máy chủ kiểm hạn đăng ký, trùng giờ,
ngày đã được duyệt nghỉ (cham_cong.kiem_dang_ky). */

var dkS = { tuan: '', chon: null }, dkKq = null;

/* THUẦN: khoá một lựa chọn trong tuần. */
function dkKhoa(ngay, k) { return ngay + '#' + k; }

/* THUẦN (Codex #640): chỉ gửi lựa chọn còn sửa được. Ngày qua hạn hay đã duyệt nghỉ đang khoá trên màn,
   không bỏ chọn được; máy chủ tự giữ đăng ký qua hạn, nên gửi kèm sẽ bị từ chối cả lượt. */
function dkGuiDuoc(chon, kq) {
  var khoa = {};
  ((kq || {}).ngay || []).forEach(function (d) { if (+d.khoa || +d.nghi) khoa[d.ngay] = 1; });
  return Object.keys(chon || {}).map(function (kk) { var i = kk.indexOf('#'); return { ngay: kk.slice(0, i), k: kk.slice(i + 1) }; })
    .filter(function (x) { return !khoa[x.ngay]; });
}

async function scrDkCa() {
  frame('Đăng ký ca', ccCho('Đang đọc ca của tuần...'));
  try { dkKq = await api('vagabond.cham_cong.dang_ky_xem', { tuan: dkS.tuan || '' }); }
  catch (e) { var k0 = frame('Đăng ký ca', ccLoi(errMsg(e), 'data-dkthu="1"')); k0.onclick = function (ev) { if (ev.target.closest('[data-dkthu]')) go(scrDkCa, true); }; return; }
  if (dkKq.tuan) dkS.tuan = dkKq.tuan;
  dkS.chon = {};
  (dkKq.da_dk || []).forEach(function (x) { dkS.chon[dkKhoa(x.ngay, x.k)] = 1; });
  dkVe();
}

function dkVe() {
  var kq = dkKq || {}, s = dkS;
  if (!+kq.co_ho_so) { frame('Đăng ký ca', '<div class="emp"><div class="e1">🪪</div><div style="line-height:1.55">Tài khoản này chưa nối với hồ sơ nhân viên nên chưa đăng ký ca được. Báo Phòng Nhân sự.</div></div>'); return; }
  if (!+kq.bat) { frame('Đăng ký ca', '<div class="emp"><div class="e1">🔕</div><div style="line-height:1.55">Đăng ký ca đang tắt. Người phụ trách bộ phận xếp lịch cho bạn; xem ở Lịch làm việc.</div></div>'); return; }
  var lc = kq.lua_chon || [];
  var tuan = '<div class="card" style="padding:6px 8px;display:flex;flex-direction:row;align-items:center"><button type="button" data-dktuan="-7" aria-label="Tuần trước" style="min-width:44px;min-height:44px;border:0;background:none;font-size:20px;cursor:pointer">‹</button>' +
    '<div style="flex:1;text-align:center;font-size:15px;font-weight:700">Tuần ' + ccDm(s.tuan) + ' - ' + ccDm(ccCong(s.tuan, 6)) + '</div>' +
    '<button type="button" data-dktuan="7" aria-label="Tuần sau" style="min-width:44px;min-height:44px;border:0;background:none;font-size:20px;cursor:pointer">›</button></div>';
  var so = Object.keys(s.chon).length;
  var dau = '<div style="font-size:13px;color:var(--ui-text-2,#475467);margin:0 16px 8px;line-height:1.5">Chọn ca muốn làm rồi bấm Gửi đăng ký. Người phụ trách ' +
    h(kq.ten_bo_phan || 'bộ phận') + ' nhận vào lịch; lịch đã gửi mới hiện ở Lịch làm việc.' + (+kq.truoc_ngay ? ' Đăng ký trước ngày làm ít nhất ' + kq.truoc_ngay + ' ngày.' : '') + '</div>';
  if (!lc.length) {
    var k1 = frame('Đăng ký ca', tuan + '<div class="emp"><div class="e1">🗓️</div><div style="line-height:1.55">Chưa có ca nào cho bộ phận của bạn. Kế toán khai ca ở Cài đặt chấm công.</div></div>');
    ccGanBam(k1, dkBam); return;
  }
  var ngay = (kq.ngay || []).map(function (d) {
    var lich = (kq.lich || []).filter(function (x) { return x.ngay === d.ngay; });
    var chip = +d.nghi ? ccChip('Đã duyệt nghỉ', 'x') : (+d.khoa ? ccChip('Qua hạn', 'x') : (lich.length ? ccChip('Đã có lịch', 'g') : ''));
    var dong = lc.map(function (o) {
      var kk = dkKhoa(d.ngay, o.k), on = !!s.chon[kk], tat = +d.khoa || +d.nghi;
      return '<button type="button" data-dkchon="' + h(kk) + '" role="switch" aria-checked="' + (on ? 'true' : 'false') + '"' + (tat ? ' disabled' : '') +
        ' style="display:flex;flex-direction:row;align-items:center;gap:10px;width:100%;min-height:52px;padding:6px 10px;margin-top:6px;border-radius:12px;text-align:left;cursor:' + (tat ? 'default' : 'pointer') + ';' +
        'border:1px solid ' + (on ? '#0d9488' : '#e4e7ec') + ';background:' + (on ? '#f0fdfa' : '#fff') + ';opacity:' + (tat && !on ? '.55' : '1') + '">' +
        '<span aria-hidden="true" style="width:22px;height:22px;border-radius:6px;flex:none;display:flex;align-items:center;justify-content:center;font-size:14px;font-weight:700;color:#fff;background:' + (on ? '#0d9488' : '#fff') + ';border:2px solid ' + (on ? '#0d9488' : '#98a2b3') + '">' + (on ? '✓' : '') + '</span>' +
        '<span style="flex:1;min-width:0"><span style="display:block;font-size:15px;font-weight:700;color:var(--ui-ink,#101828)">' + h(o.ten + (o.ten_diem ? ' · ' + o.ten_diem : '')) + '</span>' +
        '<span style="display:block;font-size:13px;color:var(--ui-text-2,#475467)">' + h(o.gio) + '</span>' +
        /* v801 #749 NS01: tên ca ghi giờ khác giờ cài đặt thì nhân viên thấy trước khi đăng ký. */
        (ccGioCa({ ten: o.ten, vao: o.vao, ra: o.ra }).lech_ngan ? '<span style="display:block;font-size:13px;font-weight:700;color:#b42318">' + h(ccGioCa({ ten: o.ten, vao: o.vao, ra: o.ra }).lech_ngan) + '</span>' : '') +
        '</span></button>';
    }).join('');
    return '<div class="card" style="padding:12px 16px"><div style="display:flex;flex-direction:row;align-items:center;gap:8px"><div style="flex:1;font-size:15px;font-weight:700">' + h(d.ten) + '</div>' + chip + '</div>' +
      (lich.length ? '<div style="font-size:13px;color:var(--ui-text-2,#475467);margin-top:4px">' + h('Lịch: ' + lich.map(function (x) { return x.ten_ca + ' ' + x.gio + (x.trang_thai === 'Nháp' ? ' (chưa gửi)' : ''); }).join(', ')) + '</div>' : '') +
      dong + '</div>';
  }).join('');
  var k = frame('Đăng ký ca', tuan + dau + ngay + '<div style="height:20px"></div>', {
    footer: '<button type="button" class="btn" data-dkgui="1" style="min-height:48px">' + (so ? 'Gửi đăng ký ' + so + ' ca' : 'Gửi đăng ký (bỏ hết ca đã chọn)') + '</button>'
  });
  k.onclick = dkBam;
  var vf = k.parentNode && k.parentNode.querySelector('.vf');
  if (vf) vf.onclick = dkBam;
}

var dkDang = 0;
async function dkBam(e) {
  var t;
  if ((t = e.target.closest('[data-dktuan]'))) { dkS.tuan = ccCong(dkS.tuan, +t.getAttribute('data-dktuan')); go(scrDkCa, true); return; }
  if ((t = e.target.closest('[data-dkchon]'))) {
    if (t.disabled || t.getAttribute('disabled') != null) return;
    var kk = t.getAttribute('data-dkchon');
    if (dkS.chon[kk]) delete dkS.chon[kk]; else dkS.chon[kk] = 1;
    dkVe(); return;
  }
  if (!e.target.closest('[data-dkgui]') || dkDang) return;
  var chon = dkGuiDuoc(dkS.chon, dkKq);
  if (!chon.length && !(dkKq.da_dk || []).length) { toast('Chọn ít nhất một ca.', 3000); return; }
  dkDang = 1;
  try {
    var r = await api('vagabond.cham_cong.dang_ky_gui', { tuan: dkS.tuan, chon: JSON.stringify(chon) });
    toast(r.so ? 'Đã gửi đăng ký ' + r.so + ' ca. Chờ người phụ trách nhận vào lịch.' : 'Đã bỏ đăng ký của tuần này.', 4000);
    go(scrDkCa, true);
  } catch (er) { toast(errMsg(er), 6000); }
  finally { dkDang = 0; }
}
