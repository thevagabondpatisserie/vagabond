/* ==================== v706 Đăng ký ca (anh Việt chốt 01/12/2026) ====================

Nhân viên tự chọn ca muốn làm trong tuần (mặc định tuần sau), bấm Gửi đăng ký. Người phụ trách
thấy ở Xếp lịch (dòng "Đăng ký"), bấm Nhận để đưa vào lịch rồi Gửi lịch cả tuần như cũ. Đăng ký
chưa phải lịch: chưa nhận thì không chấm công theo ca đó. Máy chủ kiểm hạn đăng ký, trùng giờ,
ngày đã được duyệt nghỉ (cham_cong.kiem_dang_ky). */

var dkS = { tuan: '', chon: null, ban: null }, dkKq = null;

/* THUẦN: khoá một lựa chọn trong tuần. */
function dkKhoa(ngay, k) { return ngay + '#' + k; }

/* THUẦN (Codex #640): chỉ gửi lựa chọn còn sửa được. Ngày qua hạn hay đã duyệt nghỉ đang khoá trên màn,
   không bỏ chọn được; máy chủ tự giữ đăng ký qua hạn, nên gửi kèm sẽ bị từ chối cả lượt. */
function dkGuiDuoc(chon, kq) {
  var khoa = {};
  ((kq || {}).ngay || []).forEach(function (d) { if (+d.khoa || +d.nghi || +d.ban) khoa[d.ngay] = 1; });
  return Object.keys(chon || {}).map(function (kk) { var i = kk.indexOf('#'); return { ngay: kk.slice(0, i), k: kk.slice(i + 1) }; })
    .filter(function (x) { return !khoa[x.ngay]; });
}

async function scrDkCa() {
  frame('Đăng ký ca', ccCho('Đang đọc ca của tuần...'));
  try { dkKq = await api('vagabond.cham_cong.dang_ky_xem', { tuan: dkS.tuan || '' }); }
  catch (e) { var k0 = frame('Đăng ký ca', ccLoi(errMsg(e), 'data-dkthu="1"')); k0.onclick = function (ev) { if (ev.target.closest('[data-dkthu]')) go(scrDkCa, true); }; return; }
  if (dkKq.tuan) dkS.tuan = dkKq.tuan;
  dkS.chon = {};
  /* v1363: đăng ký đã có ca khác cùng giờ trong lịch thì hết chờ: không tính là đang chọn, máy chủ tự giữ. */
  (dkKq.da_dk || []).forEach(function (x) { if (!+x.het_cho) dkS.chon[dkKhoa(x.ngay, x.k)] = 1; });
  dkS.ban = {};
  (dkKq.ngay || []).forEach(function (d) { if (+d.ban) dkS.ban[d.ngay] = 1; });
  dkVe();
}

/* v1234 (anh Việt chọn 30/12/2026): báo ngày không làm được trong tuần, để hệ thống soạn lịch tránh ngày đó.
   Cả tuần làm được cũng bấm báo một lần: người bán thời gian chưa báo thì không được tự xếp. THUẦN. */
function dkTheBan(kq, ban) {
  if (!+kq.mo_ban && !+kq.da_bao) return '';
  var so = (kq.ngay || []).filter(function (d) { return (ban || {})[d.ngay]; }).length;
  var doi = (kq.ngay || []).some(function (d) { return !!+d.ban !== !!(ban || {})[d.ngay]; }), xong = +kq.da_bao && !doi;
  return '<div class="card" data-dkthe="ban" style="padding:12px"><div style="display:flex;flex-direction:row;align-items:center;gap:8px"><div style="flex:1;font-size:15px;font-weight:700">Ngày bạn không làm được</div>' +
    (doi ? ccChip('Chưa gửi', 'y') : +kq.da_bao ? ccChip('Đã báo', 'g') : ccChip('Chưa báo', 'y')) + '</div>' +
    '<div style="font-size:13px;color:#475467;line-height:1.5;margin:4px 0 8px">' + (+kq.mo_ban ? 'Chạm ngày bận rồi bấm báo, trễ nhất hết ' + h(kq.han_ban || '') + '. Lịch tuần được soạn tránh các ngày này.' : 'Đã hết hạn báo. Bận thêm ngày khác thì nhắn người phụ trách bộ phận.') + '</div>' +
    '<div style="display:grid;grid-template-columns:repeat(7,minmax(0,1fr));gap:3px">' + (kq.ngay || []).map(function (d, i) {
      var on = !!(ban || {})[d.ngay], co = (kq.lich || []).some(function (x) { return x.ngay === d.ngay && x.trang_thai !== 'Nháp'; }), tat = !+kq.mo_ban || +d.nghi || (co && !on);
      return '<button type="button" data-dkban="' + d.ngay + '" role="switch" aria-checked="' + (on ? 'true' : 'false') + '" aria-label="Không làm được ' + h(d.ten) + '"' + (tat ? ' disabled' : '') + ' style="min-width:0;min-height:56px;padding:0;border-radius:12px;cursor:' + (tat ? 'default' : 'pointer') + ';border:1px solid ' + (on ? '#b42318' : '#d0d5dd') +
        ';background:' + (on ? '#fef3f2' : tat ? '#f2f4f7' : '#fff') + ';color:' + (on ? '#b42318' : tat ? '#667085' : '#101828') + ';display:flex;flex-direction:column;align-items:center;justify-content:center;gap:1px"><span style="font-size:13px">' + ['T2', 'T3', 'T4', 'T5', 'T6', 'T7', 'CN'][i] + '</span><b style="font-size:' + (on ? '13px">Bận' : '16px">' + d.ngay.slice(8)) + '</b></button>';
    }).join('') + '</div>' +
    (xong || !+kq.mo_ban ? '' : '<button type="button" class="btn" data-dkbaoban="1" style="min-height:48px;margin:10px 0 0">' + (so ? 'Báo bận ' + so + ' ngày' : 'Tôi làm được cả tuần') + '</button>') + '</div>';
}

function dkVe() {
  var kq = dkKq || {}, s = dkS;
  if (!+kq.co_ho_so) { frame('Đăng ký ca', '<div class="emp"><div class="e1">🪪</div><div style="line-height:1.55">Tài khoản này chưa nối với hồ sơ nhân viên nên chưa đăng ký ca được. Báo Phòng Nhân sự.</div></div>'); return; }
  if (!+kq.bat) { frame('Đăng ký ca', '<div class="emp"><div class="e1">🔕</div><div style="line-height:1.55">Đăng ký ca đang tắt. Người phụ trách bộ phận xếp lịch cho bạn; xem ở Lịch làm việc.</div></div>'); return; }
  if (+kq.tu_lo) { tlhVe(); return; }
  var lc = kq.lua_chon || [];
  var tuan = '<div class="card" style="padding:6px 8px;display:flex;flex-direction:row;align-items:center"><button type="button" data-dktuan="-7" aria-label="Tuần trước" style="min-width:44px;min-height:44px;border:0;background:none;font-size:20px;cursor:pointer">‹</button>' +
    '<div style="flex:1;text-align:center;font-size:15px;font-weight:700">Tuần ' + ccDm(s.tuan) + ' - ' + ccDm(ccCong(s.tuan, 6)) + '</div>' +
    '<button type="button" data-dktuan="7" aria-label="Tuần sau" style="min-width:44px;min-height:44px;border:0;background:none;font-size:20px;cursor:pointer">›</button></div>';
  var so = Object.keys(s.chon).length;
  var dau = '<div style="font-size:13px;color:var(--ui-text-2,#475467);margin:0 16px 8px;line-height:1.5">Chọn ca muốn làm rồi bấm Gửi đăng ký. Người phụ trách ' +
    h(kq.ten_bo_phan || 'bộ phận') + ' nhận vào lịch; lịch đã gửi mới hiện ở Lịch làm việc.' + (+kq.truoc_ngay ? ' Đăng ký trước ngày làm ít nhất ' + kq.truoc_ngay + ' ngày.' : '') + ' Ngày nào làm được nhiều ca thì chọn hết, kể cả ca trùng giờ; lịch chỉ xếp một trong các ca trùng giờ.</div>';
  var hetCho = {};
  (kq.da_dk || []).forEach(function (x) { if (+x.het_cho) hetCho[dkKhoa(x.ngay, x.k)] = 1; });
  if (!lc.length) {
    var k1 = frame('Đăng ký ca', tuan + '<div class="emp"><div class="e1">🗓️</div><div style="line-height:1.55">Chưa có ca nào cho bộ phận của bạn. Kế toán khai ca ở Cài đặt chấm công.</div></div>');
    ccGanBam(k1, dkBam); return;
  }
  var ngay = (kq.ngay || []).map(function (d) {
    var lich = (kq.lich || []).filter(function (x) { return x.ngay === d.ngay; });
    var chip = +d.nghi ? ccChip('Đã duyệt nghỉ', 'x') : +d.ban ? ccChip('Bạn báo bận', 'x') : (+d.khoa ? ccChip('Qua hạn', 'x') : (lich.length ? ccChip('Đã có lịch', 'g') : ''));
    var dong = +d.ban ? '' : lc.map(function (o) {
      var kk = dkKhoa(d.ngay, o.k), on = !!s.chon[kk], tat = +d.khoa || +d.nghi || hetCho[kk];
      return '<button type="button" data-dkchon="' + h(kk) + '" role="switch" aria-checked="' + (on ? 'true' : 'false') + '"' + (tat ? ' disabled' : '') +
        ' style="display:flex;flex-direction:row;align-items:center;gap:10px;width:100%;min-height:52px;padding:6px 10px;margin-top:6px;border-radius:12px;text-align:left;cursor:' + (tat ? 'default' : 'pointer') + ';' +
        'border:1px solid ' + (on ? '#0d9488' : '#e4e7ec') + ';background:' + (on ? '#f0fdfa' : '#fff') + ';opacity:' + (tat && !on ? '.55' : '1') + '">' +
        '<span aria-hidden="true" style="width:22px;height:22px;border-radius:6px;flex:none;display:flex;align-items:center;justify-content:center;font-size:14px;font-weight:700;color:#fff;background:' + (on ? '#0d9488' : '#fff') + ';border:2px solid ' + (on ? '#0d9488' : '#98a2b3') + '">' + (on ? '✓' : '') + '</span>' +
        '<span style="flex:1;min-width:0"><span style="display:block;font-size:15px;font-weight:700;color:var(--ui-ink,#101828)">' + h(o.ten + (o.ten_diem ? ' · ' + o.ten_diem : '')) + '</span>' +
        '<span style="display:block;font-size:13px;color:var(--ui-text-2,#475467)">' + h(o.gio + (hetCho[kk] ? '. Đã xếp ca khác cùng giờ' : '')) + '</span></span></button>';
    }).join('');
    return '<div class="card" style="padding:12px 16px"><div style="display:flex;flex-direction:row;align-items:center;gap:8px"><div style="flex:1;font-size:15px;font-weight:700">' + h(d.ten) + '</div>' + chip + '</div>' +
      (lich.length ? '<div style="font-size:13px;color:var(--ui-text-2,#475467);margin-top:4px">' + h('Lịch: ' + lich.map(function (x) { return x.ten_ca + ' ' + x.gio + (x.trang_thai === 'Nháp' ? ' (chưa gửi)' : ''); }).join(', ')) + '</div>' : '') +
      dong + '</div>';
  }).join('');
  var k = frame('Đăng ký ca', tuan + dkTheBan(kq, s.ban) + dau + ngay + '<div style="height:20px"></div>', {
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
  if ((t = e.target.closest('[data-dkban]'))) {
    if (t.disabled || t.getAttribute('disabled') != null) return;
    var nb = t.getAttribute('data-dkban');
    if (dkS.ban[nb]) delete dkS.ban[nb]; else dkS.ban[nb] = 1;
    dkVe(); return;
  }
  if (e.target.closest('[data-dkbaoban]')) { await dkBaoBan(); return; }
  if (await tlhBam(e, scrDkCa)) return;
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

async function dkBaoBan() {
  if (dkDang) return;
  dkDang = 1;
  var man = S.stack && S.stack[S.stack.length - 1], kq = dkKq;
  try {
    var r = await api('vagabond.de_xuat_lich.bao_ban', { tuan: dkS.tuan, ngay: JSON.stringify(Object.keys(dkS.ban)) });
    toast((r.ngay || []).length ? 'Đã báo bận ' + r.ngay.length + ' ngày.' : 'Đã báo làm được cả tuần.', 3500);
    if ((S.stack && S.stack[S.stack.length - 1]) !== man || dkKq !== kq) return;
    if (+kq.tu_lo) { go(scrDkCa, true); return; }
    /* Vẽ tại chỗ, không đọc lại: ca đang chọn mà chưa gửi còn nguyên, chỉ bỏ ca của ngày vừa báo bận. */
    kq.da_bao = 1; dkS.ban = {};
    (kq.ngay || []).forEach(function (d) { d.ban = (r.ngay || []).indexOf(d.ngay) >= 0 ? 1 : 0; if (d.ban) dkS.ban[d.ngay] = 1; });
    Object.keys(dkS.chon).forEach(function (kk) { if (dkS.ban[kk.split('#')[0]]) delete dkS.chon[kk]; });
    dkVe();
  } catch (er) { toast(errMsg(er), 6000); }
  finally { dkDang = 0; }
}

/* ==================== v953 Nhân viên tự lo lịch ====================
Anh Việt chọn 22/12/2026: ca còn thiếu người thì bấm Nhận ca là vào lịch luôn; ca của mình thì Nhường ca, đồng
nghiệp hôm đó không có ca bấm nhận là ca chuyển sang người đó. Bật theo từng bộ phận ở Cài đặt chấm công; bộ
phận chưa bật vẫn dùng Gửi đăng ký như trên. Máy chủ kiểm chỗ, giờ tuần, trùng ca (tu_lo_lich.py). */

/* THUẦN: trạng thái một ca trên màn tự nhận: chữ chip, màu, nút. */
function tlhTrangThai(x) {
  x = x || {};
  if (x.cua_toi) return +x.cua_toi.nhuong ? { chu: 'Đang nhường', mau: 'y', nut: 'thoi' } : { chu: 'Ca của bạn', mau: 'g', nut: 'nhuong' };
  if (!+x.mo) return { chu: 'Quản lý xếp', mau: 'x', nut: '' };
  if (!+x.thieu && !+x.con) return { chu: 'Đủ người', mau: 'x', nut: '' };
  if (!+x.thieu) return { chu: 'Còn nhận ' + x.con + ' người', mau: 'x', nut: x.ly_do ? '' : 'nhan', phu: x.ly_do || '' };
  return { chu: 'Thiếu ' + x.thieu + ' người', mau: x.ly_do ? 'x' : 'r', nut: x.ly_do ? '' : 'nhan', phu: x.ly_do || '' };
}
function tlhVe() {
  var kq = dkKq, s = dkS, lc = kq.lua_chon || [];
  var tuan = '<div class="card" style="padding:6px 8px;display:flex;flex-direction:row;align-items:center"><button type="button" data-dktuan="-7" aria-label="Tuần trước" style="min-width:44px;min-height:44px;border:0;background:none;font-size:20px;cursor:pointer">‹</button>' +
    '<div style="flex:1;text-align:center"><div style="font-size:15px;font-weight:700">Tuần ' + ccDm(s.tuan) + ' - ' + ccDm(ccCong(s.tuan, 6)) + '</div><div style="font-size:13px;color:#475467">Bạn đã có ' + h(kq.gio_tuan) + ' giờ, giờ chuẩn là ' + h(kq.gio_toi_da) + '. Nhận thêm vẫn được.</div></div>' +
    '<button type="button" data-dktuan="7" aria-label="Tuần sau" style="min-width:44px;min-height:44px;border:0;background:none;font-size:20px;cursor:pointer">›</button></div>';
  var than = !lc.length ? '<div class="emp"><div class="e1">🗓️</div><div style="line-height:1.55">Chưa có ca nào cho bộ phận của bạn. Kế toán khai ca ở Cài đặt chấm công.</div></div>' : (kq.ngay || []).map(function (d) {
    var co = (kq.lich || []).filter(function (x) { return x.ngay === d.ngay; });
    /* Ngày đã có ca, nghỉ hoặc qua hạn: chỉ hiện ca của mình, đỡ một loạt dòng không bấm được. */
    var dong = lc.map(function (o) { return { o: o, k: dkKhoa(d.ngay, o.k), x: (kq.cho || {})[dkKhoa(d.ngay, o.k)] || {} }; });
    /* v976: ca bộ phận không tự nhận (bộ phận có danh sách ca riêng) thì không hiện. */
    var hien = +d.khoa || +d.nghi || +d.ban || co.length ? dong.filter(function (y) { return y.x.cua_toi; }) : dong.filter(function (y) { return y.x.cua_toi || !+y.x.ngoai; });
    return '<div class="card" style="padding:12px 16px"><div style="display:flex;flex-direction:row;align-items:center;gap:8px"><div style="flex:1;font-size:15px;font-weight:700">' + h(d.ten) + '</div>' +
      (+d.nghi ? ccChip('Đã duyệt nghỉ', 'x') : +d.ban ? ccChip('Bạn báo bận', 'x') : co.length ? ccChip('Bạn có ca', 'g') : +d.khoa ? ccChip('Qua hạn', 'x') : '') + '</div>' +
      (co.length && !hien.length ? '<div style="font-size:13px;color:#475467;margin-top:4px">' + h(co.map(function (x) { return x.ten_ca + ' ' + x.gio + (x.trang_thai === 'Nháp' ? ' (chưa gửi)' : ''); }).join(', ')) + '</div>' : '') +
      hien.map(function (y) {
        var t = tlhTrangThai(y.x), o = y.o, mt = y.x.cua_toi || {};
        var nut = t.nut === 'nhan' ? tlhNut('data-tlnhan="' + h(y.k) + '" aria-label="Nhận ca ' + h(o.ten + ' ' + d.ten) + '"', 'Nhận ca', 1) :
          t.nut === 'nhuong' && !+d.khoa ? tlhNut('data-tlnhuong="' + h(mt.ma) + '"', 'Nhường ca') : t.nut === 'thoi' ? tlhNut('data-tlthoi="' + h(mt.ma) + '"', 'Thôi nhường') : '';
        return '<div style="display:flex;flex-direction:row;align-items:center;gap:10px;border-top:1px solid #f2f4f7;margin-top:8px;padding-top:8px"><div style="flex:1;min-width:0"><div style="font-size:15px;font-weight:700">' + h(o.ten + (o.ten_diem ? ' · ' + o.ten_diem : '')) + '</div>' +
          '<div style="font-size:13px;color:#475467;margin-bottom:4px">' + h(o.gio) + '</div>' + ccChip(t.chu, t.mau) + (t.phu ? '<div style="font-size:13px;color:#475467;margin-top:3px">' + h(t.phu) + '</div>' : '') + '</div>' + nut + '</div>';
      }).join('') + '</div>';
  }).join('');
  var k = frame('Đăng ký ca', tuan + dkTheBan(kq, s.ban) + '<div style="font-size:13px;color:#475467;margin:0 16px 8px;line-height:1.5">Bấm Nhận ca là vào lịch luôn, không chờ duyệt. Mỗi ngày một ca.' + (+kq.truoc_ngay ? ' Nhận trước ngày làm ít nhất ' + kq.truoc_ngay + ' ngày.' : '') + '</div>' + than + '<div style="height:20px"></div>');
  k.onclick = dkBam;
}

/* THUẦN: thẻ đầu màn Lịch làm việc: ca đồng nghiệp đang nhường nhận được. Hiện hai ca gần nhất, còn lại bấm mới
   mở, để ca của mình không bị đẩy xuống. */
function tlhTheLich(kq) {
  var the = ((kq || {}).ca_moi || []).map(function (r) {
    return '<div class="card" style="padding:12px 16px;background:#fffaeb"><div style="font-size:13px;font-weight:700;color:#b54708">ĐỒNG NGHIỆP ĐANG NHƯỜNG CA</div><div style="font-size:15px;font-weight:700;margin-top:4px">' + h(r.ten_ngay + ' · ' + r.ten_ca) + '</div>' +
      '<div style="font-size:13px;color:#475467;line-height:1.45;margin:2px 0 10px">' + h(r.gio + '. ' + r.ho_ten + ' nhường ca. Nhận vào là ' + r.gio_sau + ' giờ tuần đó.') + '</div>' + tlhNut('data-tllay="' + h(r.ma) + '"', 'Nhận ca này', 1) + '</div>';
  });
  return the.slice(0, 2).join('') + (the.length > 2 ? '<details><summary class="card" style="' + TLH_GON + '">Còn ' + (the.length - 2) + ' ca đang nhường · Xem thêm</summary>' + the.slice(2).join('') + '</details>' : '');
}
/* THUẦN: ca mình đã nhường xong, chỉ để đọc: một dòng đếm số, bấm mới mở, đặt dưới danh sách ca (Codex #938, mục 17). */
function tlhDaNhuong(kq) {
  var ds = (kq || {}).da_nhuong || [];
  return !ds.length ? '' : '<details class="card" data-tlxong="1" style="padding:0"><summary style="' + TLH_GON + '">Bạn đã nhường xong ' + ds.length + ' ca · Xem</summary>' + ds.map(function (r) {
    return '<div style="padding:10px 16px;border-top:1px solid #f2f4f7;display:flex;flex-direction:row;align-items:center;gap:10px"><div style="flex:1;min-width:0"><div style="font-size:15px;font-weight:700">' + h(r.ten_ngay + ' · ' + r.ten_ca) + '</div><div style="font-size:13px;color:#475467">' + h(r.ho_ten + ' đã nhận ca này của bạn.') + '</div></div>' + ccChip('Đã nhường', 'g') + '</div>';
  }).join('') + '</details>';
}
var tlhDang = 0;
async function tlhNhuong(ma, veLai) {
  if (!await hoiCo('Nhường ca này?', 'Đồng nghiệp hôm đó không có ca sẽ được báo. Chưa có người nhận thì ca vẫn là của bạn, bạn vẫn đi làm.', 'Nhường ca')) return;
  await tlhGoi('nhuong_ca', { ma: ma }, function (r) { return +r.moi ? 'Đã báo ' + r.moi + ' đồng nghiệp nhận được ca này.' : 'Hôm đó chưa có ai nhận được. Đã báo người phụ trách; ca vẫn là của bạn.'; }, veLai);
}
/* Lỗi (vừa có người khác nhận, vừa đủ người) thì báo rồi đọc lại màn, để không bấm tiếp vào ca đã hết. */
async function tlhGoi(ham, ts, chu, veLai) {
  if (tlhDang) return;
  tlhDang = 1;
  /* Đang ghi mà sang màn khác thì không kéo người dùng về (Codex #933). */
  var man = S.stack && S.stack[S.stack.length - 1];
  try { var r = await api('vagabond.tu_lo_lich.' + ham, ts); toast(chu(r || {}), 4500); }
  catch (er) { toast(errMsg(er), 6000); }
  finally { tlhDang = 0; }
  if ((S.stack && S.stack[S.stack.length - 1]) === man) go(veLai, true);
}
/* Nhận cú bấm của mọi nút tự lo lịch (màn Đăng ký ca và Lịch làm việc); trả true là đã xử lý. */
async function tlhBam(e, veLai) {
  var t;
  if ((t = e.target.closest('[data-tlnhan]'))) {
    var kk = t.getAttribute('data-tlnhan'), i = kk.indexOf('#');
    await tlhGoi('nhan_ca', { ngay_ca: kk.slice(0, i), k: kk.slice(i + 1) }, function () { return 'Đã nhận ca, xem ở Lịch làm việc.'; }, veLai); return true;
  }
  if ((t = e.target.closest('[data-tlnhuong]'))) { await tlhNhuong(t.getAttribute('data-tlnhuong'), veLai); return true; }
  if ((t = e.target.closest('[data-tlthoi]'))) { await tlhGoi('thoi_nhuong', { ma: t.getAttribute('data-tlthoi') }, function () { return 'Đã giữ lại ca của bạn.'; }, veLai); return true; }
  if ((t = e.target.closest('[data-tllay]'))) {
    var ma = t.getAttribute('data-tllay');
    if (await hoiCo('Nhận ca này?', 'Ca vào lịch của bạn luôn. Không làm được nữa thì bấm Nhường ca.', 'Nhận ca')) await tlhGoi('nhan_nhuong', { ma: ma }, function () { return 'Đã nhận ca, ca vào lịch của bạn.'; }, veLai);
    return true;
  }
  return false;
}
