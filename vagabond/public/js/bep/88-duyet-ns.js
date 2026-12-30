/* ==================== v703 Duyệt yêu cầu nhân sự (bản vẽ 2, màn 5) ====================

Mọi yêu cầu chờ duyệt ở một danh sách: ba hàng chip (trạng thái có đếm, loại, khoảng ngày),
thẻ đủ thông tin để quyết ngay (phép còn, số lần trong tháng, lý do, cảnh báo ca thiếu người).
Từ chối bắt ghi lý do. Quản lý chỉ thấy bộ phận, điểm mình phụ trách; Kế toán, giám đốc thấy
mọi nơi (máy chủ lọc ở yeu_cau_ns.ds_duyet). Không có ô gõ ngoài hộp lý do nên không cần nháp. */

/* Mở ra là thấy MỌI đơn còn chờ: trước đây mặc định Tuần này nên đơn tuần trước nằm lại không ai thấy (29/12/2026). */
var dyS = { tt: 'cho', nhom: '', khoang: '', pv: '' };
/* Đơn mở từ thông báo (/duyet-nhan-su?don=...): đứng đầu danh sách, có viền. */
var dyMo = '';
try { if (vgbBoBep(location.pathname).replace(/\/+$/, '') === '/duyet-nhan-su') dyMo = (String(location.search).match(/[?&]don=([A-Za-z0-9.-]{3,40})(&|$)/) || [])[1] || ''; } catch (eDyMo) { }
/* Tin gộp 09:00 các đơn hệ thống đã duyệt mở thẳng chip Đã duyệt. */
try { if (vgbBoBep(location.pathname).replace(/\/+$/, '') === '/duyet-nhan-su' && /[?&]tt=da_duyet(&|$)/.test(location.search)) dyS.tt = 'da_duyet'; } catch (eDyTt) { }
var dyKq = null;
var DY_NHOM = [['', 'Tất cả'], ['nghi', 'Nghỉ'], ['muon_som', 'Đi muộn, về sớm'], ['doi_ca', 'Đổi ca, làm thay'], ['cham_cong', 'Chấm công'], ['thiet_bi', 'Thiết bị, khuôn mặt']];

/* THUẦN: lọc thẻ duyệt theo chip. */
function dyLoc(dong, s, homNay, bo) {
  var tuan = ccDauTuan(homNay);
  return (dong || []).filter(function (r) {
    if (bo !== 'pv' && s.pv === '' && !+r.phan_minh) return false;
    if (bo !== 'tt' && !locQua(s.tt, function (k) { return k === 'cho' ? /^Chờ/.test(r.tt) : k === 'da_duyet' ? r.tt === 'Đã duyệt' : k !== 'tu_choi' || r.tt === 'Từ chối'; })) return false;
    if (bo !== 'nhom' && !locKhop(s.nhom, r.nhom)) return false;
    if (bo !== 'khoang' && s.khoang) {
      if (s.khoang === 'hom_nay' && r.ngay !== homNay) return false;
      if (s.khoang === 'tuan' && (r.ngay < tuan || r.ngay > ccCong(tuan, 6))) return false;
      if (s.khoang === 'thang' && String(r.ngay).slice(0, 7) !== String(homNay).slice(0, 7)) return false;
    }
    return true;
  });
}

async function scrNsDuyet() {
  frame('Cấp quản lý duyệt đơn', ccCho('Đang đọc yêu cầu...'));
  try { dyKq = await api('vagabond.yeu_cau_ns.ds_duyet', {}); }
  catch (e) { var k0 = frame('Cấp quản lý duyệt đơn', ccLoi(errMsg(e), 'data-dythu="1"')); k0.onclick = function (ev) { if (ev.target.closest('[data-dythu]')) go(scrNsDuyet, true); }; return; }
  if (dyMo) {
    dyS = { tt: 'cho', nhom: '', khoang: '', pv: '' };
    var mo = (dyKq.dong || []).filter(function (r) { return r.ma === dyMo; })[0];
    if (!mo || !/^Chờ/.test(mo.tt)) { toast(mo ? 'Đơn này đã xử lý xong: ' + mo.tt + '.' : 'Đơn này không còn trong danh sách của bạn.', 4000); dyMo = ''; }
    else {
      if (!+mo.phan_minh) dyS.pv = 'het';
      dyKq.dong = [mo].concat(dyKq.dong.filter(function (r) { return r !== mo; }));
    }
  }
  dyVe();
}

/* THUẦN: v978 bằng chứng của lượt chấm (đúng Wifi tiệm, vị trí, điện thoại, ảnh) để quyết ngay trên thẻ,
   và câu hệ thống tự duyệt vì sao ở đơn Đã duyệt. */
function dyBangChung(r) {
  var chip = (r.bang_chung || []).map(function (x) { return ccChip(x.chu, x.mau); }).join('');
  var cau = r.tu_duyet || r.goi_y || '';
  return (chip ? '<div data-dybc="1" style="display:flex;flex-direction:row;flex-wrap:wrap;gap:6px;margin-top:8px">' + chip + '</div>' : '') +
    (cau ? '<div style="font-size:13px;color:var(--ui-text-2,#475467);margin-top:6px;line-height:1.5">' + h(cau) + '</div>' : '');
}

/* Một thẻ đơn, dùng chung cho màn duyệt và hộp nhắc. */
function dyThe(r, trongHop) {
    var nut = +r.duyet ? '<div style="display:flex;flex-direction:row;gap:8px;margin-top:10px">' +
      '<button type="button" class="btn gh" data-dytc="' + h(r.ma) + '" style="flex:1;min-height:48px;color:#b42318">Từ chối</button>' +
      '<button type="button" class="btn" data-dyok="' + h(r.ma) + '" style="flex:1;min-height:48px">Duyệt</button></div>' :
      /* v1232: đơn hệ thống tự duyệt, người phụ trách thấy sai thì từ chối lại được. */
      +r.bo_duyet ? '<button type="button" class="btn gh" data-dytc="' + h(r.ma) + '" style="width:100%;margin-top:10px;min-height:48px;color:#b42318">Từ chối đơn này</button>' :
      /* v876: đơn của chính mình không có nút Duyệt, nói rõ để khỏi tưởng màn lỗi. */
      (+r.cua_minh ? '<div style="font-size:13px;color:var(--ui-text-2,#475467);margin-top:8px">Yêu cầu của chính bạn: người phụ trách khác hoặc Kế toán duyệt.</div>' : '');
    return '<div ' + (trongHop ? '' : 'class="card" style="padding:14px 16px' + (r.ma === dyMo ? ';box-shadow:0 0 0 2px #0d9488' : '') + '"') + '><div style="display:flex;flex-direction:row;gap:12px;align-items:flex-start">' +
      '<span aria-hidden="true" style="flex:none;width:44px;height:44px;border-radius:50%;display:flex;align-items:center;justify-content:center;background:#e0f2fe;color:#075985;font-weight:700">' + h(tdChuCai(r.ho_ten)) + '</span>' +
      '<div style="flex:1;min-width:0"><div style="font-size:15px;font-weight:700;color:var(--ui-ink,#101828)">' + h(r.ho_ten) + '</div>' +
      '<div style="font-size:13px;color:var(--ui-text-2,#475467)">' + h([r.bo_phan, r.diem].filter(Boolean).join(' · ')) + '</div></div>' + (r.han ? ccChip(r.han.chu, r.han.mau) : ccChip(r.tt, r.mau)) + '</div>' +
      '<div style="font-size:15px;font-weight:700;margin-top:10px">' + h(r.ten_loai + ' · ' + r.ten_ngay) + '</div>' +
      (r.han && r.tt !== 'Chờ duyệt' ? '<div style="font-size:13px;color:#92400e;margin-top:2px">' + h(r.tt) + '</div>' : '') +
      '<div style="font-size:13px;color:var(--ui-text-2,#475467);margin-top:2px;line-height:1.5">' + h([r.tom_tat, r.phu, r.ly_do ? 'Lý do: ' + r.ly_do : ''].filter(Boolean).join(' · ')) + '</div>' +
      dyBangChung(r) +
      (r.canh_bao ? '<div style="font-size:13px;color:#b42318;margin-top:4px">' + h(r.canh_bao) + '</div>' : '') +
      (r.ly_do_tu_choi ? '<div style="font-size:13px;color:#b42318;margin-top:4px">' + h('Từ chối: ' + r.ly_do_tu_choi) + '</div>' : '') +
      (+r.co_anh ? '<button type="button" class="btn gh" data-dyanh="' + h(r.luot_cham) + '" style="margin-top:8px;min-height:44px">Xem ảnh lượt chấm</button>' : '') + nut + '</div>';
}

function dyVe() {
  var kq = dyKq || { dong: [] }, s = dyS, hn = kq.hom_nay, dong = kq.dong || [];
  var dT = dyLoc(dong, s, hn, 'tt'), dN = dyLoc(dong, s, hn, 'nhom'), dK = dyLoc(dong, s, hn, 'khoang');
  /* Kế toán, giám đốc duyệt thay được mọi bộ phận, nhưng mở màn chỉ thấy đơn phần mình (anh Việt 30/12/2026: đơn Bếp
     Pastry "phải là của" bếp trưởng). Ai không có đơn nào ngoài phần mình thì không có bộ lọc này. */
  var dP = dyLoc(dong, s, hn, 'pv'), coKhac = dong.some(function (r) { return !+r.phan_minh; });
  var hP = coKhac ? [['', 'Phần của tôi'], ['het', 'Xem mọi bộ phận']].map(function (x) {
    return ccNutChip('data-dypv="' + x[0] + '"', x[1], x[0] ? dP.length : dP.filter(function (r) { return +r.phan_minh; }).length, s.pv === x[0], '#0f766e');
  }).join('') : '';
  var hT = [['cho', 'Chờ duyệt'], ['da_duyet', 'Đã duyệt'], ['tu_choi', 'Từ chối']].map(function (x) {
    return ccNutChip('data-dytt="' + x[0] + '"', x[1], dyLoc(dT, { tt: x[0] }, hn).length, s.tt === x[0], x[0] === 'tu_choi' ? '#b42318' : '#0d9488');
  }).join('');
  var hN = DY_NHOM.map(function (x) { return ccNutChip('data-dynhom="' + x[0] + '"', x[1], dyLoc(dN, { nhom: x[0] }, hn).length, s.nhom === x[0], '#4338ca'); }).join('');
  var hK = [['hom_nay', 'Hôm nay'], ['tuan', 'Tuần này'], ['thang', 'Tháng này'], ['', 'Mọi lúc']].map(function (x) {
    return ccNutChip('data-dykh="' + x[0] + '"', x[1], dyLoc(dK, { khoang: x[0] }, hn).length, s.khoang === x[0], '#075985');
  }).join('');
  var loc = '<div class="card" style="padding:12px;display:flex;flex-direction:column;gap:9px">' + locGon([
      { ten: 'Trạng thái', tap: s.tt, html: ccHang(hT) },
      hP ? { ten: 'Phạm vi', html: ccHang(hP) } : null,
      { ten: 'Loại yêu cầu', tap: s.nhom || '', html: ccHang(hN) },
      { ten: 'Khoảng ngày', ngay: 1, html: ccHang(hK) }]) + '</div>';
  var ds = dyLoc(dong, s, hn);
  var than = !dong.length ? '<div class="emp"><div class="e1">✅</div><div>Chưa có yêu cầu nào trong phạm vi bạn phụ trách.</div></div>' :
    (!ds.length && s.pv === '' && dP.length ? '<div class="emp"><div class="e1">✅</div><div>Không có đơn nào thuộc phần bạn duyệt. ' + dP.length + ' đơn khác do người phụ trách bộ phận đó duyệt.</div><button type="button" class="btn gh" data-dypv="het" style="margin:16px auto 0;width:auto;padding:0 16px;min-height:44px">Xem mọi bộ phận</button></div>' :
    !ds.length ? '<div class="emp"><div class="e1">🔎</div><div>Không có yêu cầu nào khớp bộ lọc.</div><button type="button" class="btn gh" data-dybo="1" style="margin:16px auto 0;width:auto;padding:0 16px;min-height:44px">Bỏ lọc</button></div>' :
      ds.map(function (r) { return dyThe(r); }).join(''));
  /* v712: ở chip Đã duyệt có nút xuất Excel các đơn đã duyệt, theo khoảng ngày đang chọn. */
  var xuat = s.tt === 'da_duyet' ? nsNutXuat('data-dyxuat="1"', 'Xuất Excel đơn đã duyệt') : '';
  var k = frame('Cấp quản lý duyệt đơn', loc + xuat + than + '<div style="height:20px"></div>');
  k.onclick = dyBam;
  var vf = k.parentNode && k.parentNode.querySelector('.vf');
  if (vf) vf.onclick = dyBam;
}

var dyDang = 0;
async function dyBam(e) {
  var t;
  if ((t = e.target.closest('[data-dytt]'))) { dyS.tt = t.getAttribute('data-dytt'); dyVe(); return; }
  if ((t = e.target.closest('[data-dypv]'))) { dyS.pv = t.getAttribute('data-dypv'); dyVe(); return; }
  if ((t = e.target.closest('[data-dynhom]'))) { dyS.nhom = t.getAttribute('data-dynhom'); dyVe(); return; }
  if ((t = e.target.closest('[data-dykh]'))) { dyS.khoang = t.getAttribute('data-dykh'); dyVe(); return; }
  /* Tệp gồm đúng các đơn đang hiện ở chip Đã duyệt (cùng hàm lọc dyLoc với danh sách). */
  if (e.target.closest('[data-dyxuat]')) {
    nsXuat('don_da_duyet', { chi: dyLoc((dyKq || {}).dong || [], dyS, (dyKq || {}).hom_nay).map(function (r) { return r.ma; }) });
    return;
  }
  if (e.target.closest('[data-dybo]')) { dyS = { tt: 'cho', nhom: '', khoang: '', pv: '' }; dyVe(); return; }
  if (await dyXemAnh(e)) return;
  if (await dyXuLy(e)) { dyMo = ''; go(scrNsDuyet, true); }
}

/* Bấm Duyệt, Từ chối trên thẻ, dùng chung cho màn duyệt và hộp nhắc. Trả 1 khi máy chủ đã ghi. */
async function dyXuLy(e) {
  var t, viec = '', ma = '', ly = '';
  if ((t = e.target.closest('[data-dyok]'))) { viec = 'duyet'; ma = t.getAttribute('data-dyok'); }
  if ((t = e.target.closest('[data-dytc]'))) {
    ma = t.getAttribute('data-dytc');
    ly = await hoiChu('Từ chối yêu cầu', 'Lý do từ chối (nhân viên xem được)', '', {});
    if (ly == null) return 0;
    if (!String(ly).trim()) { toast('Ghi lý do từ chối.', 3000); return 0; }
    viec = 'tu_choi';
  }
  if (!viec || dyDang) return 0;
  dyDang = 1;
  try {
    var r = await api('vagabond.yeu_cau_ns.xu_ly', { ma: ma, viec: viec, ly_do: ly });
    toast(+r.da_xu_ly ? 'Yêu cầu đã được người khác xử lý: ' + r.tt + '.' : (viec === 'duyet' ? (r.tt === 'Đã duyệt' ? 'Đã duyệt.' : (r.loai === 'tang_ca' ? 'Tháng này đã quá 20 giờ tăng ca, chuyển Kế toán duyệt.' : 'Đã duyệt cấp 1, chờ Kế toán hoặc giám đốc.')) : 'Đã từ chối.'), 3500);
    return 1;
  } catch (er) { toast(errMsg(er), 5000); return 0; }
  finally { dyDang = 0; }
}

async function dyXemAnh(e) {
  var t = e.target.closest('[data-dyanh]');
  if (!t) return 0;
  try {
    var a = await api('vagabond.cham_cong.xem_anh', { luot: t.getAttribute('data-dyanh') });
    var hk = hopKhung('Ảnh lượt chấm', '<img src="' + a.anh + '" alt="Ảnh lượt chấm" style="width:100%;border-radius:12px">',
      '<button class="btn gh" data-hcx style="flex:1;margin:0;min-height:48px">Đóng</button>');
    hk.box.onclick = function (ev) { if (ev.target.closest('[data-hcx]') || ev.target.closest('.x')) hk.dong(); };
    hk.ov.onclick = function (ev) { if (ev.target === hk.ov) hk.dong(); };
  } catch (er) { toast(errMsg(er), 4000); }
  return 1;
}

/* ===== Hộp nhắc duyệt đơn nhân sự (anh Việt 29/12/2026: "nhắc trưởng bộ phận duyệt những đơn này trong vòng 24 tiếng ...
   Nhắc liên tục cho đến khi nào duyệt thì thôi") =====
   Màn con của scrNsDuyet: cùng thẻ, cùng nút, cùng luật quyền. Hiện mỗi lần vào app và cách nhau 15 phút khi app đang mở,
   chung nhịp và luật không chen ngang với hộp nhắc quyền (qdBan). Đơn gấp nhất đứng trước, xử lý xong thì tới đơn kế. Chỉ
   nhắc, không khoá app. */
var DY_LAN = 0, DY_THOI = 0;
async function dyNhac() {
  if (DY_THOI || (DY_LAN && Date.now() - DY_LAN < QD_GIAN) || qdBan() || S.stack[S.stack.length - 1] === scrNsDuyet) return;
  var truoc = DY_LAN; DY_LAN = Date.now();
  var r = await api('vagabond.nhac_duyet_ns.cua_toi', {});
  if (!r || !+r.nhan) { DY_THOI = 1; return; }
  if (!(r.dong || []).length) return;
  if (qdBan()) { DY_LAN = truoc; return; }
  dyHop(r.dong);
}
function dyHop(dong) {
  var r = dong[0], tre = dong.filter(function (x) { return x.han && +x.han.tre; }).length;
  var k = hopKhung(dong.length === 1 ? 'Đơn chờ bạn duyệt' : dong.length + ' đơn chờ bạn duyệt',
    '<div style="font-size:14px;color:' + (tre ? '#b42318' : 'var(--ui-text-2,#475467)') + ';line-height:1.5;margin-bottom:12px">' +
    (tre ? tre + ' đơn đã quá 24 giờ. ' : '') + 'Duyệt hoặc từ chối trong 24 giờ để bảng công cuối tháng không phải sửa.</div><div data-dyhop="1">' + dyThe(r, 1) + '</div>',
    '<button type="button" class="btn gh" data-dysau="1" style="flex:1;margin:0;min-height:48px">Để sau</button>' +
    (dong.length > 1 ? '<button type="button" class="btn gh" data-dyca="1" style="flex:1;margin:0;min-height:48px">Xem cả ' + dong.length + ' đơn</button>' : ''));
  k.ov.onclick = function (e) { if (e.target === k.ov) k.dong(); };
  k.box.onclick = async function (e) {
    if (e.target.closest('.x') || e.target.closest('[data-dysau]')) { k.dong(); return; }
    if (e.target.closest('[data-dyca]')) { k.dong(); dyS = { tt: 'cho', nhom: '', khoang: '', pv: '' }; dyMo = ''; go(scrNsDuyet); return; }
    if (await dyXemAnh(e)) return;
    if (!(await dyXuLy(e))) return;
    k.dong();
    if (dong.length > 1) dyHop(dong.slice(1));
  };
  return k;
}

/* ===== Đơn chờ duyệt ngay đầu phân hệ Nhân sự (anh Việt 30/12/2026: "Đưa vào việc cần làm trong màn Nhân sự của mỗi quản lý") =====
   Khối trong scrNhom, không phải màn mới: chỉ các đơn CHÍNH người này phải duyệt, cùng nguồn với hộp nhắc (nhac_duyet_ns.cua_toi).
   Bấm một dòng là mở Cấp quản lý duyệt đơn với đơn đó đứng đầu. Ai không có đơn thì không thấy khối. */
var DY_KHOI_TOI_DA = 3, dyKhoiSo = -1;
function dyKhoiKhung(tre, than) {
  return '<div class="sec">Việc cần làm' + (tre ? '<i style="color:#b42318">' + tre + ' đơn quá 24 giờ</i>' : '') + '</div><div class="card">' + than + '</div>';
}
/* THUẦN: các đơn gấp nhất và nút xem hết. */
function dyKhoiHtml(dong) {
  var tre = dong.filter(function (x) { return x.han && +x.han.tre; }).length;
  return dyKhoiKhung(tre, dong.slice(0, DY_KHOI_TOI_DA).map(function (r, i) {
    return '<div role="button" tabindex="0" data-phim="1" data-dymo="' + h(r.ma) + '" style="display:flex;flex-direction:row;gap:10px;align-items:center;min-height:64px;padding:10px 16px;cursor:pointer' + (i ? ';border-top:1px solid #f2f4f7' : '') + '">' +
      '<div style="flex:1;min-width:0"><div style="font-size:16px;font-weight:700;color:var(--ui-ink,#101828)">' + h(r.ho_ten) + '</div>' +
      '<div style="font-size:14px;line-height:1.4;color:var(--ui-text-2,#475467)">' + h(r.ten_loai + ' · ' + r.ten_ngay) + '</div></div>' +
      (r.han ? ccChip(r.han.chu, r.han.mau) : '') + '<span aria-hidden="true" style="color:#475467">›</span></div>';
  }).join('') + '<div style="padding:4px 16px 14px"><button type="button" class="btn" data-dykhoi="1" style="width:100%;margin:0;min-height:48px">' +
    (dong.length > 1 ? 'Duyệt cả ' + dong.length + ' đơn' : 'Mở đơn để duyệt') + '</button></div>');
}
/* Giữ chỗ trước khi có số, để các ô bên dưới không tụt xuống đúng lúc đang bấm. */
function dyKhoiNs() {
  var so = dyKhoiSo >= 0 ? dyKhoiSo : +((S.chamCong || {}).cho_duyet) || 0;
  return '<div id="dyKhoi">' + (so ? dyKhoiKhung(0, '<div style="padding:16px;box-sizing:border-box;font-size:14px;color:var(--ui-text-2,#475467);min-height:' + (Math.min(so, DY_KHOI_TOI_DA) * 65 + 66) + 'px">Đang đọc đơn chờ bạn duyệt...</div>') : '') + '</div>';
}
async function dyKhoiTai() {
  var o = document.getElementById('dyKhoi'), r = null;
  try { r = await api('vagabond.nhac_duyet_ns.cua_toi', {}); } catch (e) { }
  /* Đã sang màn khác hoặc màn vừa vẽ lại thì bỏ, lượt đọc sau lo. */
  if (!o || !o.isConnected) return;
  if (!r) { if (o.innerHTML) o.innerHTML = dyKhoiKhung(0, '<div style="padding:6px 16px 14px"><div style="font-size:14px;color:var(--ui-text-2,#475467);padding:8px 0">Chưa đọc được đơn chờ duyệt.</div><button type="button" class="btn gh" data-dykhoi="1" style="width:100%;margin:0;min-height:48px">Mở màn duyệt đơn</button></div>'); return; }
  var dong = r.dong || [];
  dyKhoiSo = dong.length;
  o.innerHTML = dong.length ? dyKhoiHtml(dong) : '';
}
function dyKhoiBam(e) {
  var t = e.target.closest('[data-dymo]');
  if (!t && !e.target.closest('[data-dykhoi]')) return 0;
  dyS = { tt: 'cho', nhom: '', khoang: '', pv: '' };
  dyMo = t ? t.getAttribute('data-dymo') : '';
  vgbGo('NSDY');
  return 1;
}
