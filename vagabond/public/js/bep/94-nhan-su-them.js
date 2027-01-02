/* ========== NHÂN SỰ BỔ SUNG (anh Việt chốt 03/12/2026, docs/nhan-su mục 10) ==========
   Ba việc: Cài đặt nhân sự gom một ô (10.2), Báo cáo nhân sự tổng quan (10.5), nút Xuất Excel dùng chung (10.3);
   hai nút mẫu lịch của Xếp lịch (10.4, vẽ ở 89-xep-lich.js). Dùng lại chip, hàng cuộn, thẻ của 87-cham-cong.js. */

/* ---------- 10.2 Cài đặt nhân sự: một ô, chia nhóm, có ô tìm ---------- */

/* Mỗi dòng: t tên ô, p dòng giải thích, tu từ khoá để tìm (không dấu cũng khớp), mo hàm mở đúng màn sửa. */
var NSG_NHOM = [
  { k: 'chung', i: '🏢', t: 'Chung', muc: [
    { t: 'Email Phòng Nhân sự', p: 'Nơi nhận phiếu onboard và bảng công', tu: 'email adecco gui', mo: function () { go(scrNsCaiDat); } },
    { t: 'Mặc định onboard', p: 'Thời gian thử việc, mức thử việc mặc định', tu: 'thu viec 2 thang onboard', mo: function () { go(scrNsCaiDat); } }] },
  { k: 'ho_so', i: '🗂️', t: 'Hồ sơ', muc: [
    { t: 'Mục hồ sơ bắt buộc và ẩn', p: 'Căn cước, tài khoản nhận lương, học vấn, giấy khám sức khoẻ', tu: 'bat buoc an cccd bang cap bo sung trong 30 ngay', mo: function () { go(scrNsCaiDat); } },
    { t: 'Nén ảnh và hạn giữ giấy tờ', p: 'Giữ 30 ngày sau khi nghỉ việc rồi xoá', tu: 'nen anh xoa giay to nghi viec', mo: function () { go(scrNsCaiDat); } }] },
  { k: 'thu_viec', i: '📝', t: 'Thử việc', muc: [
    { t: 'Tiêu chí đánh giá thử việc', p: 'Trưởng bộ phận chấm theo các tiêu chí này', tu: 'tieu chi danh gia', mo: function () { go(scrNsCaiDat); } },
    { t: 'Nhắc đánh giá', p: 'Nhắc trước ngày hết thử việc', tu: 'nhac het thu viec', mo: function () { go(scrNsCaiDat); } }] },
  { k: 'diem', i: '📍', t: 'Điểm làm', muc: [
    { t: 'Điểm làm và Wifi công ty', p: 'Tên Wifi, địa chỉ mạng, toạ độ, bán kính', tu: 'wifi mang toa do ban kinh vi tri', mo: function () { nsgMoCdc('diem'); } }] },
  { k: 'ca', i: '🕘', t: 'Ca và lịch', muc: [
    { t: 'Ca làm việc', p: 'Giờ vào, giờ ra, số người cần, bộ phận', tu: 'ca full sang toi gio', mo: function () { nsgMoCdc('ca'); } },
    { t: 'Mẫu lịch', p: 'Các mẫu đã lưu để xếp ca nhanh', tu: 'mau lich tuan thuong tuan le xep ca', moi: 1, can: 'xep', mo: function () { go(scrXepLich); } }] },
  { k: 'cham', i: '✅', t: 'Chấm công', muc: [
    { t: 'Cách kiểm khi chấm', p: 'Wifi công ty, vị trí, thiết bị đúng, chụp ảnh', tu: 'khuon mat thiet bi anh', mo: function () { nsgMoCdc('cham'); } },
    { t: 'Tính công', p: 'Theo giờ ca hay giờ chấm, ca nối tiếp, ca phát sinh', tu: 'tinh cong gio quan ly sua', mo: function () { nsgMoCdc('tinh'); } },
    { t: 'Nhắc quên chấm công', p: 'Nhắc qua Zalo khi tới giờ ca mà chưa chấm', tu: 'nhac quen cham zalo', moi: 1, mo: function () { nsgMoCdc('cham'); } },
    { t: 'Bảng công', p: 'Hạn quản lý sửa giờ, sau khi khoá kỳ', tu: 'bang cong khoa ky sua gio', mo: function () { nsgMoCdc('bang'); } }] },
  { k: 'yc', i: '📨', t: 'Yêu cầu và nghỉ', muc: [
    { t: 'Yêu cầu và duyệt', p: 'Xin đi muộn, Xin về sớm tối đa mỗi tháng, số cấp duyệt', tu: 'di muon ve som han muc 3 lan duyet', mo: function () { nsgMoCdc('yc'); } },
    { t: 'Loại nghỉ', p: 'Phép năm, nghỉ không lương: số ngày mỗi năm, mỗi tháng', tu: 'phep nam nghi khong luong ngay', mo: function () { nsgMoCdc('loai_nghi'); } }] },
  { k: 'bp', i: '👥', t: 'Bộ phận', muc: [
    { t: 'Bộ phận và người phụ trách', p: 'Ai thuộc bộ phận nào, ai duyệt yêu cầu, nhân viên tự lo lịch', tu: 'bo phan phu trach quay bep tu nhan ca nhuong ca tu lo lich gio toi da tuan', mo: function () { nsgMoCdc('bp'); } }] },
  { k: 'quyen', i: '🔐', t: 'Quyền', muc: [
    { t: 'Quyền theo bộ phận', p: 'Soạn và xem trước thay đổi quyền của từng người', tu: 'quyen bo phan de xuat', de_xuat: 1, mo: function () { go(scrQbDeXuat); } },
    { t: 'Quyền nhân sự', p: 'Ai được dùng Cấp quản lý duyệt đơn, Xếp lịch, Bảng chấm công, Nhân viên', tu: 'phan quyen gan quyen duyet don', mo: function () { go(scrQuyenNs); } }] },
  /* v752 (anh Việt 08/12/2026): Công việc như iPOS HRM, xong việc của ca mới Ra ca. */
  { k: 'viec', i: '📋', t: 'Công việc', muc: [
    { t: 'Giao việc tự động', p: 'Việc lặp lại theo ca, bộ phận, cấp quản lý, nhân viên; khung giờ, vi phạm', tu: 'giao viec tu dong checklist cong viec', moi: 1, mo: function () { go(scrCvCai); } },
    { t: 'Mẫu công việc', p: 'Lưu bộ việc hay dùng: mở cửa, đóng cửa, vệ sinh tuần', tu: 'mau cong viec', moi: 1, mo: function () { go(scrCvCai); } },
    { t: 'Điểm hoàn thành việc', p: 'Thang 10, mức đạt mỗi tháng, giữ video bằng chứng', tu: 'diem danh gia thang muc dat video', moi: 1, mo: function () { go(scrCvCai); } },
    { t: 'Xong việc mới được Ra ca', p: 'Mỗi việc chọn Khoá Ra ca, Chỉ nhắc hay Tắt', tu: 'ra ca checkout bat buoc', moi: 1, mo: function () { go(scrCvCai); } }] },
  { k: 'pp', i: '📄', t: 'Phiếu phạt', muc: [
    { t: 'Danh sách lỗi và gợi ý lập phiếu', p: 'Thêm, sửa, tắt lỗi; đi muộn từ bao nhiêu phút thì gợi ý', tu: 'phieu phat loi di muon ve som phut goi y ky luat', moi: 1, mo: function () { go(scrPpCai); } }] },
  { k: 'dt', i: '🎓', t: 'Pâtisserie University', muc: [
    { t: 'Câu hỏi và đáp án', p: 'Thêm, sửa, duyệt câu hỏi cho các bạn học mỗi ca', tu: 'dao tao pastry university cau hoi dap an hoc', moi: 1, mo: function () { go(scrPuKho); } }] },
  { k: 'hh', i: '💰', t: 'Hoa hồng và thưởng', muc: [
    { t: 'Bảng chỉ tiêu KPI', p: 'Trọng số từng vai, sàn, mốc và ô thử tính', tu: 'kpi chi tieu trong so thu tinh', mo: function () { go(scrKPICau); } }] }
];
var nsgS = { tim: '', kq: null, nhom: null };
function nsgMoCdc(nhom) {
  go(async function () { await scrCdCc(); if (cdcKq) { await cdcMoNhom(nhom); scrCdcNhom(); } });
}
/* THUẦN: bỏ dấu, chữ thường, để ô tìm khớp cả khi gõ không dấu. */
function nsgBoDau(s) {
  return String(s || '').toLowerCase().normalize('NFD').replace(/[̀-ͯ]/g, '').replace(/đ/g, 'd');
}
/* THUẦN: lọc nhóm và dòng theo chữ tìm; khớp tên nhóm thì giữ cả nhóm. Trả [{nhom, muc:[...]}]. */
function nsgLoc(nhom, tim) {
  var q = nsgBoDau(tim).trim();
  return (nhom || []).map(function (n) {
    if (!q || nsgBoDau(n.t).indexOf(q) >= 0 || (n.k === 'quyen' && nsgBoDau('Quyền theo bộ phận Soạn đề xuất Xem người sẽ đổi quyền').indexOf(q) >= 0)) return { nhom: n, muc: n.muc.slice() };
    return { nhom: n, muc: n.muc.filter(function (m) { return nsgBoDau(m.t + ' ' + m.p + ' ' + m.tu).indexOf(q) >= 0; }) };
  }).filter(function (x) { return x.muc.length; });
}
async function scrNsCdGom() {
  var td = 'Cài đặt nhân sự';
  if (!coMoCaiDatNs()) { frame(td, '<div class="emp"><div class="e1">🔒</div><div>Cài đặt nhân sự chỉ mở cho Kế toán, giám đốc và người có vai Cài đặt nhân sự.</div></div>'); return; }
  frame(td, ccCho('Đang đọc cài đặt...'));
  try { nsgS.kq = await api('vagabond.bao_cao_ns.cai_dat_tong_quan', {}); }
  catch (e) { var k0 = frame(td, ccLoi(errMsg(e), 'data-nsgthu="1"')); k0.onclick = function (ev) { if (ev.target.closest('[data-nsgthu]')) go(scrNsCdGom, true); }; return; }
  nsgVe();
}
/* THUẦN: đếm nhóm theo mã màu máy chủ trả (bao_cao_ns.tinh_trang_gom): g đã khai, r (hoặc y) còn thiếu,
   x hay không có là chưa khai (Codex #649: trước đây đếm thiếu bằng y nên luôn ra 0). */
function nsgDem(nhom, tinh) {
  var d = { da: 0, thieu: 0, chua: 0 };
  (nhom || []).forEach(function (n) {
    var m = ((tinh || {})[n.k] || [])[1];
    if (m === 'g') d.da++; else if (m === 'r' || m === 'y') d.thieu++; else d.chua++;
  });
  return d;
}
/* THUẦN (v800): nhóm và dòng hiện trên màn. Dòng mở màn có cửa quyền riêng thì chỉ hiện khi có quyền đó
   (Codex #750): nhóm Hoa hồng và thưởng mở Bảng chỉ tiêu KPI (kpi._kiem_quyen); dòng can 'xep' (Mẫu lịch) mở
   Xếp lịch (cham_cong._kiem_quan_ly xep_lich). co: { hh, xep }. Nhóm không còn dòng nào thì bỏ. */
function nsgNhomDuoc(nhom, co) {
  co = co || {};
  return (nhom || []).filter(function (n) { return n.k !== 'hh' || co.hh; }).map(function (n) {
    var muc = n.muc.filter(function (m) { return !m.can || co[m.can]; });
    return muc.length === n.muc.length ? n : Object.assign({}, n, { muc: muc });
  }).filter(function (n) { return n.muc.length; });
}
/* Quyền Xếp lịch như ô Xếp lịch trên trang chủ (máy chủ tính ở cham_cong.tom_tat_trang_chu). */
function nsgCoXep() {
  var cc = (typeof S !== 'undefined' && S && S.chamCong) || {};
  return !!(coQuyenCaiDatNs() || (cc.xep == null ? +cc.ql : +cc.xep));
}
function nsgVe() {
  var nhomDuoc = nsgS.nhom = nsgNhomDuoc(NSG_NHOM, { hh: coQuyenCaiDatNs() || coQuyenHRM(), xep: nsgCoXep() });
  var tinh = (nsgS.kq || {}).tinh || {}, ds = nsgLoc(nhomDuoc, nsgS.tim);
  var dem = nsgDem(nhomDuoc, tinh);
  var dau = '<div class="card" style="padding:12px;display:flex;flex-direction:column;gap:9px">' +
    '<input class="nt" id="nsgTim" type="search" placeholder="Tìm cài đặt: wifi, phép năm, hoa hồng..." value="' + h(nsgS.tim) + '" style="height:46px;text-align:left;font-size:15px;font-weight:400;padding:0 14px">' +
    ccNhanHang('Tình trạng') + ccHang(ccChip('Đã khai ' + dem.da, 'g') + ccChip('Còn thiếu ' + dem.thieu, 'r') + ccChip('Chưa khai ' + dem.chua, 'x')) +
    ccNhanHang('Nhảy tới nhóm') + ccHang(nhomDuoc.map(function (n) { return ccNutChip('data-nsgtoi="' + n.k + '"', n.i + ' ' + n.t, null, false, '#0f2b46'); }).join('')) + '</div>';
  var than = ds.length ? ds.map(function (x) {
    var n = x.nhom, t = tinh[n.k] || ['Chưa khai', 'x'];
    return '<div class="card" id="nsgN_' + n.k + '" style="padding:4px 16px 6px"><div style="display:flex;flex-direction:row;align-items:center;gap:10px;min-height:52px">' +
      '<span aria-hidden="true" style="font-size:22px;width:30px;text-align:center">' + n.i + '</span><div style="flex:1;min-width:0;font-size:16px;font-weight:700">' + h(n.t) + '</div>' + ccChip(t[0], t[1]) + '</div>' +
      x.muc.map(function (m) {
        return '<div role="button" tabindex="0" data-phim="1" data-nsgmo="' + n.k + ':' + n.muc.indexOf(m) + '" style="display:flex;flex-direction:row;align-items:center;gap:10px;min-height:60px;padding:8px 0;border-top:1px solid #f2f4f7;cursor:pointer">' +
          '<div style="flex:1;min-width:0"><div style="font-size:15px;font-weight:700">' + h(m.t) + (m.de_xuat ? ' ' + ccChip('Đề xuất', 'y') : '') + (m.moi ? ' ' + ccChip('Mới', 'b') : '') + '</div>' +
          '<div style="font-size:13px;color:var(--ui-text-2,#475467);line-height:1.4">' + h(m.p) + '</div></div><span aria-hidden="true" style="font-size:18px;color:#475467">›</span></div>';
      }).join('') + '</div>';
  }).join('') : '<div class="emp"><div class="e1">🔎</div><div class="e2">Không thấy cài đặt nào khớp "' + h(nsgS.tim) + '"</div><div class="e3">Thử gõ ngắn hơn, ví dụ "phép" hoặc "wifi".</div></div>';
  var k = frame('Cài đặt nhân sự', dau + than + '<div style="font-size:13px;color:var(--ui-text-2,#475467);margin:6px 16px 20px;line-height:1.5">Giám đốc, Kế toán và người có vai Cài đặt nhân sự sửa được. Mỗi lần sửa ghi lại người sửa, giờ sửa, giá trị cũ và mới.</div>');
  var o = k.querySelector('#nsgTim');
  if (o) o.oninput = function () { nsgS.tim = o.value; nsgVe(); };
  k.onclick = function (e) {
    var t;
    if ((t = e.target.closest('[data-nsgtoi]'))) { var d = document.getElementById('nsgN_' + t.getAttribute('data-nsgtoi')); if (d) d.scrollIntoView({ block: 'start', behavior: 'smooth' }); return; }
    if ((t = e.target.closest('[data-nsgmo]'))) { var p = t.getAttribute('data-nsgmo').split(':'); var n = (nsgS.nhom || NSG_NHOM).filter(function (x) { return x.k === p[0]; })[0]; if (n && n.muc[+p[1]]) n.muc[+p[1]].mo(); }
  };
}

/* ---------- 10.5 Báo cáo nhân sự tổng quan ---------- */
var bcnsS = { thang: '', diem: '', bo_phan: '', loc: '' }, bcnsKq = null;
function bcnsO(so, nhan, mau) {
  return '<div style="flex:1 1 30%;min-width:96px;border-radius:14px;padding:10px 12px;background:' + (mau || '#f8fafc') + '"><div style="font-size:22px;font-weight:700;line-height:1.15">' + h(so) + '</div>' +
    '<div style="font-size:13px;color:var(--ui-text-2,#475467);line-height:1.3">' + h(nhan) + '</div></div>';
}
/* THUẦN: bộ phận cần xem là bộ phận có chip đỏ hoặc vàng. */
var BCNS_TV_DAU = 2;
/* THUẦN: phần đầu của một danh sách chỉ đọc; mo thì trả đủ. */
function bcnsDau(ds, mo) { return mo ? (ds || []).slice() : (ds || []).slice(0, BCNS_TV_DAU); }
function bcnsLoc(ds, loc) {
  if (!loc) return (ds || []).slice();
  return (ds || []).filter(function (b) { return loc === 'can' ? b.mau === 'r' || b.mau === 'y' : b.mau === 'g'; });
}
async function scrNsBaoCao() {
  var td = 'Báo cáo nhân sự';
  frame(td, ccCho('Đang tổng hợp...'));
  try { bcnsKq = await api('vagabond.bao_cao_ns.bao_cao_tong_quan', { thang: bcnsS.thang, diem: bcnsS.diem }); }
  catch (e) { var k0 = frame(td, ccLoi(errMsg(e), 'data-bcthu="1"')); k0.onclick = function (ev) { if (ev.target.closest('[data-bcthu]')) go(scrNsBaoCao, true); }; return; }
  bcnsS.thang = bcnsKq.thang;
  bcnsVe();
}
function bcnsVe() {
  var kq = bcnsKq || {}, s = bcnsS, t = kq.tong || {}, bp = kq.bo_phan || [];
  var can = bcnsLoc(bp, 'can').length;
  var loc = '<div class="card" style="padding:12px;display:flex;flex-direction:column;gap:9px">' +
    locGon([
      { ten: 'Tình trạng bộ phận', html: ccHang(ccNutChip('data-bcloc=""', 'Tất cả', bp.length, !s.loc, '#0f2b46') + ccNutChip('data-bcloc="can"', 'Cần xem', can, s.loc === 'can', '#b42318') + ccNutChip('data-bcloc="on"', 'Ổn', bp.length - can, s.loc === 'on', '#15803d')) },
      { ten: 'Điểm làm', tap: s.diem || '', html: ccHang(ccNutChip('data-bcdiem=""', 'Mọi điểm', null, !s.diem, '#0d9488') + (kq.ds_diem || []).map(function (d) { return ccNutChip('data-bcdiem="' + h(d.ma) + '"', d.ten, null, s.diem === d.ma, '#0d9488'); }).join('')) },
      { ten: 'Tháng', ngay: 1, html: ccHang((kq.ds_thang || []).map(function (m) { return ccNutChip('data-bcthang="' + h(m.k) + '"', m.ten, null, s.thang === m.k, '#4338ca'); }).join('')) }]) + '</div>';
  var tong = '<div class="card" style="padding:12px 12px 14px"><div style="font-size:13px;font-weight:700;color:var(--ui-text-2,#667085);margin:0 4px 8px">TOÀN TIỆM, ' + h(String(kq.ten_thang || '').toUpperCase()) + '</div>' +
    '<div style="display:flex;flex-direction:row;flex-wrap:wrap;gap:8px">' + bcnsO(t.quan_so, 'Đang làm') + bcnsO('+' + (t.moi || 0), 'Người mới', '#ecfdf3') + bcnsO(t.nghi || 0, 'Nghỉ việc', t.nghi ? '#fef3f2' : '') +
    bcnsO(money(t.gio_cong || 0), 'Giờ công') + bcnsO(t.di_muon || 0, 'Lần đi muộn', t.di_muon > 10 ? '#fffaeb' : '') + bcnsO(t.phep || 0, 'Ngày phép đã dùng') + '</div></div>';
  /* Khối chỉ đọc không lấn chỗ (luật màn 17, Codex #649): hai người gần hạn nhất, còn lại bấm mới mở. */
  var tv = (kq.thu_viec || []), tvHien = bcnsDau(tv, s.moTv);
  var theTv = tv.length ? '<div class="card" style="padding:4px 16px 8px"><div style="display:flex;flex-direction:row;align-items:center;gap:8px;margin:10px 0 2px"><div style="flex:1;min-width:0;font-size:15px;font-weight:700">Thử việc sắp hết hạn</div>' + ccChip(tv.length + ' người', 'y') + '</div>' + tvHien.map(function (r) {
    return '<div style="display:flex;flex-direction:row;align-items:center;gap:10px;min-height:52px;border-top:1px solid #f2f4f7"><div style="flex:1;min-width:0"><div style="font-size:15px;font-weight:700">' + h(r.ho_ten) + '</div>' +
      '<div style="font-size:13px;color:var(--ui-text-2,#475467)">' + h(r.ten_bo_phan) + ' · hết ngày ' + h(r.ngay) + '</div></div>' + ccChip(r.chu, r.mau) + '</div>';
  }).join('') + (tv.length > BCNS_TV_DAU ? '<button type="button" data-bctv="1" style="width:100%;min-height:44px;border:0;border-top:1px solid #f2f4f7;background:none;color:#175cd3;font-size:14px;font-weight:700;cursor:pointer">' +
    (s.moTv ? 'Thu gọn' : 'và ' + (tv.length - BCNS_TV_DAU) + ' người nữa') + '</button>' : '') + '</div>' : '';
  var ds = bcnsLoc(bp, s.loc);
  var theBp = '<div class="card" style="padding:4px 16px 8px"><div style="font-size:15px;font-weight:700;margin:10px 0 2px">Theo bộ phận</div>' + (ds.length ? ds.map(function (b) {
    return '<div style="padding:10px 0;border-top:1px solid #f2f4f7"><div style="display:flex;flex-direction:row;align-items:center;gap:8px"><div style="flex:1;min-width:0;font-size:15px;font-weight:700">' + h(b.ten) + '</div>' + ccChip(b.chu, b.mau) + '</div>' +
      '<div style="font-size:13px;color:var(--ui-text-2,#475467);margin-top:2px;line-height:1.5">' + b.quan_so + ' người · ' + money(b.gio_cong) + ' giờ công · đi muộn ' + b.di_muon + ' lần · phép ' + b.phep + ' ngày</div></div>';
  }).join('') : '<div style="padding:16px 0;font-size:14px;color:var(--ui-text-2,#475467)">Không có bộ phận nào ở tình trạng này. Bấm chip Tất cả để xem đủ.</div>') + '</div>';
  var k = frame('Báo cáo nhân sự', loc + tong + theTv + theBp + '<div style="font-size:13px;color:var(--ui-text-2,#475467);margin:6px 16px 20px;line-height:1.5">Số liệu tính tới ' + h(kq.tinh_toi || '') + '. Tệp Excel theo đúng bộ lọc đang chọn, không có lương, ảnh và số giấy tờ.</div>', {
    footer: '<button type="button" class="btn" data-bcxuat="1" style="min-height:48px">Xuất Excel</button>' });
  var bam = function (e) {
    var t;
    if ((t = e.target.closest('[data-bcloc]'))) { s.loc = t.getAttribute('data-bcloc'); bcnsVe(); return; }
    if (e.target.closest('[data-bctv]')) { s.moTv = s.moTv ? 0 : 1; bcnsVe(); return; }
    if ((t = e.target.closest('[data-bcdiem]'))) { s.diem = t.getAttribute('data-bcdiem'); go(scrNsBaoCao, true); return; }
    if ((t = e.target.closest('[data-bcthang]'))) { s.thang = t.getAttribute('data-bcthang'); go(scrNsBaoCao, true); return; }
    if (e.target.closest('[data-bcxuat]')) { nsXuat('bao_cao', { thang: s.thang, diem: s.diem, loc: s.loc }); }
  };
  /* Nút Xuất Excel nằm ở chân màn (khối .vf ngoài thân màn) nên phải nghe cả ở đó. */
  k.onclick = bam;
  var vf = k.parentNode && k.parentNode.querySelector('.vf');
  if (vf) vf.onclick = bam;
}

/* ---------- 10.3 Xuất Excel dùng chung cho các màn Nhân sự ---------- */
/* Máy chủ dựng tệp theo đúng quyền và phạm vi của người bấm (bao_cao_ns.xuat_excel); app chỉ tải về. */
var nsXuatDang = 0;
async function nsXuat(loai, thamSo) {
  if (nsXuatDang) return;
  nsXuatDang = 1;
  toast('Đang tạo tệp Excel...', 2500);
  try {
    var f = await api('vagabond.bao_cao_ns.xuat_excel', { loai: loai, tham_so: JSON.stringify(thamSo || {}) });
    if (!f || !f.tep) { toast('Máy chủ chưa trả tệp Excel. Thử lại sau ít phút.', 5000); return; }
    bcTaiVe(f.ten, f.tep);
    toast('Đã tải ' + f.ten + (f.so_dong ? ' (' + f.so_dong + ' dòng).' : '. Tệp chưa có dòng nào.'), 4000);
  } catch (e) { toast(errMsg(e) || 'Chưa xuất được Excel.', 5000); }
  finally { nsXuatDang = 0; }
}
/* Nút Xuất Excel dạng viền, đặt trong thân màn (màn đã có nút chính ở chân). */
function nsNutXuat(attr, chu) {
  return '<div style="margin:0 12px 8px"><button type="button" ' + attr + ' style="width:100%;min-height:44px;padding:0 14px;border-radius:999px;border:1px solid #98a2b3;background:#fff;color:#175cd3;font-size:14px;font-weight:700;cursor:pointer">⬇ ' + h(chu || 'Xuất Excel') + '</button></div>';
}

/* ==================== v752 Công việc (giao việc tự động, chấm điểm, điểm tháng) ====================
   Anh Việt 08/12/2026: phần Công việc như iPOS HRM, nhân viên xong việc của ca mới Ra ca. Duyệt ảnh
   duyet-1 tới 5, chốt 1A (Không làm được kèm lý do vẫn Ra ca, quản lý xét sau) và 2A (vi phạm ghi số
   lần, số tiền để trừ vào thưởng hay KPI, không trừ lương). Góp ý thêm: hiện tên người bấm Đã xong,
   chấm thang 10, tổng hợp điểm tháng và đưa người dưới mức vào đánh giá, cho đính kèm video.
   Máy chủ: cong_viec.py. Thẻ việc trên màn Chấm công ở 87-cham-cong.js. */
var CV_NGAY = [['hom_nay', 'Hôm nay'], ['hom_qua', 'Hôm qua'], ['7_ngay', '7 ngày'], ['thang', 'Tháng này']];
/* #763 (anh Việt 14/12/2026): bộ lọc giữ trong phiên (quay lại từ chi tiết vẫn đúng bộ lọc); ngay 'chon' là
   một ngày cũ chọn bằng lịch (ngay_chon). Lọc phạm vi, trạng thái, tìm, cắt trang đều ở máy chủ. */
var cvS = { ngay: 'hom_nay', ngay_chon: '', diem: '', tt: '', tim: '' }, cvKq = null, cvThemDang = 0, cvTimHen = 0, cvTimLuot = 0, cvDoi = 0;
/* cvDoi: lượt đọc danh sách. Mỗi lần đổi bộ lọc hay tìm lại thì tăng; câu trả lời của lượt cũ về muộn bị bỏ, không nối hay ghi đè. */
/* THUẦN: lọc dòng việc theo chữ tìm (tên việc, người, ca, lý do), bỏ dấu. Máy chủ cũng lọc đúng các ô này
   (cong_viec.khop_tim) trước khi cắt trang; ở app lọc ngay các dòng đã có để gõ thấy liền. */
function cvLocTim(dong, tim) {
  var q = nsgBoDau(tim).trim();
  if (!q) return (dong || []).slice();
  var tu = q.split(/\s+/);
  return (dong || []).filter(function (r) {
    var c = nsgBoDau([r.ten, r.ai, r.nguoi_xong, r.ly_do, r.ten_diem, r.cau_hinh, r.ten_ca].join(' '));
    return tu.every(function (t) { return c.indexOf(t) >= 0; });
  });
}
/* THUẦN: dòng phụ xanh của việc đã xong: ai bấm Đã xong, lúc nào (giờ thật máy chủ ghi), điểm, bằng chứng.
   Thiếu người hay giờ thì máy chủ trả "chưa có thông tin", app không tự điền. */
function cvDongXong(r) {
  if (r.k !== 'xong' && r.k !== 'xong_muon') return '';
  var x = r.xong || { nguoi: r.nguoi_xong || 'chưa có thông tin', luc: '' };
  var ai = +x.thieu ? 'Đã xong · người bấm: ' + x.nguoi + ' · giờ: ' + (x.luc || 'chưa có thông tin') : x.nguoi + ' bấm Đã xong' + (x.luc ? ' lúc ' + x.luc : '');
  return '✓ ' + ai + (r.diem_so == null ? '' : ' · ' + r.diem_so + ' điểm' + (+r.cham_lai ? ' (đã chấm lại)' : '')) +
    (r.loai_tep === 'video' ? ' · ▶ video' : (r.loai_tep === 'anh' ? ' · 📷 ảnh' : ''));
}
/* THUẦN: tham số gọi danh sách từ bộ lọc đang chọn. */
function cvThamSo(trang) {
  return { ngay: cvS.ngay, ngay_chon: cvS.ngay === 'chon' ? cvS.ngay_chon : '', diem: cvS.diem, tt: cvS.tt, tim: cvS.tim, trang: trang || 0 };
}
/* Lối từ màn Chấm công: Đã hoàn thành của 7 ngày, giữ điểm và chữ tìm đang chọn. */
function cvMoDaXong() { cvS.tt = 'da_xong'; if (cvS.ngay === 'hom_nay') cvS.ngay = '7_ngay'; go(scrCv); }
async function scrCv() {
  var doi = ++cvDoi; clearTimeout(cvTimHen); cvThemDang = 0;
  frame('Công việc', ccCho('Đang đọc việc...'));
  try { var kq0 = await api('vagabond.cong_viec.danh_sach', cvThamSo(0)); if (doi !== cvDoi) return; cvKq = kq0; }
  catch (e) { if (doi !== cvDoi) return; var k0 = frame('Công việc', ccLoi(errMsg(e), 'data-cvthu="1"')); k0.onclick = function (ev) { if (ev.target.closest('[data-cvthu]')) go(scrCv, true); }; return; }
  cvVe();
}
function cvDsHtml() {
  var kq = cvKq || {}, ds = cvLocTim(kq.dong || [], cvS.tim), nhieuNgay = kq.tu !== kq.den, daXong = cvS.tt === 'da_xong';
  if (!ds.length) {
    return '<div class="emp"><div class="e1">📋</div><div class="e2">' + (cvS.tim ? 'Không thấy việc nào khớp "' + h(cvS.tim) + '"' : (daXong ? 'Chưa có việc nào hoàn thành trong ngày đã chọn' : 'Chưa có việc nào trong bộ lọc này')) + '</div>' +
      '<div class="e3">' + (daXong ? 'Chọn ngày khác ở hàng Ngày, hoặc bấm Tất cả để xem việc chưa làm.' : 'Việc tự hiện khi có cấu hình Giao việc tự động (Kế toán, giám đốc tạo ở Cài đặt nhân sự, nhóm Công việc) và lịch ca đã gửi.') + '</div></div>';
  }
  var them = +kq.con > 0 ? '<button type="button" class="btn gh" data-cvthem="1" style="margin:10px 0 6px;min-height:48px">' + (cvThemDang ? 'Đang tải...' : 'Tải thêm (còn ' + money(kq.con) + ' việc)') + '</button>' : '';
  return '<div class="card" style="padding:4px 16px">' + ds.map(function (r, i) {
    var xong = cvDongXong(r);
    /* Đã hoàn thành: luôn ghi ngày ca và tên ca (xem lại sau Ra ca, sang ngày); dòng khác như cũ. */
    /* Việc riêng ghi người được giao (có thể khác người bấm); việc chung là của cả ca. */
    var phu = daXong ? 'Ca ' + (r.ten_ca || '') + ' ngày ' + ccDm(r.ngay) + ' · ' + (r.ten_diem || r.diem) + (r.giao ? ' · Giao ' + r.giao : ' · Cả ca')
      : (nhieuNgay ? ccDm(r.ngay) + ' · ' : '') + r.ai + ' · ' + r.han + (cvS.diem && !locLaNhieu(cvS.diem) ? '' : ' · ' + (r.ten_diem || r.diem));
    return '<div role="button" tabindex="0" data-phim="1" data-cvct="' + h(r.ma) + '" style="display:flex;flex-direction:row;align-items:center;gap:10px;min-height:64px;padding:8px 0;cursor:pointer;' + (i ? 'border-top:1px solid #f2f4f7;' : '') + '">' +
      '<div style="flex:1;min-width:0"><div style="font-size:15px;font-weight:700;color:var(--ui-ink,#101828)">' + h(r.ten) + '</div>' +
      '<div style="font-size:13px;color:var(--ui-text-2,#475467)">' + h(phu) + '</div>' +
      (xong ? '<div style="font-size:13px;color:' + (r.xong && +r.xong.thieu ? '#b54708' : '#067647') + ';font-weight:700">' + h(xong) + '</div>' : '') +
      (r.ly_do ? '<div style="font-size:13px;color:#b42318">' + h('Lý do: ' + r.ly_do) + '</div>' : '') + '</div>' + ccChip(r.chu, r.mau) + '</div>';
  }).join('') + them + '</div>';
}
/* Tải thêm: nối trang sau vào cuối; lỗi thì giữ các dòng đã có, nút vẫn còn để bấm lại. */
async function cvTaiThem() {
  if (cvThemDang || !cvKq) return;
  var doi = cvDoi, goc = cvKq, khoa = JSON.stringify(cvThamSo(0));
  cvThemDang = 1; cvVeDs();
  try {
    var kq = await api('vagabond.cong_viec.danh_sach', cvThamSo((+cvKq.trang || 0) + 1));
    /* Bộ lọc đã đổi trong lúc chờ: trang này thuộc bộ lọc cũ, bỏ. */
    if (doi !== cvDoi || goc !== cvKq || khoa !== JSON.stringify(cvThamSo(0))) return;
    var co = {};
    (cvKq.dong || []).forEach(function (r) { co[r.ma] = 1; });
    cvKq.dong = (cvKq.dong || []).concat((kq.dong || []).filter(function (r) { return !co[r.ma]; }));
    cvKq.con = kq.con; cvKq.trang = kq.trang; cvKq.dem = kq.dem;
  } catch (e) { if (doi === cvDoi) toast('Chưa tải thêm được: ' + errMsg(e) + '. Bấm Tải thêm để thử lại.', 5000); }
  finally { if (doi === cvDoi) { cvThemDang = 0; cvVeDs(); } }
}
function cvVeDs() { var d = document.getElementById('cvDs'); if (d) d.innerHTML = cvDsHtml(); }
/* Tìm: lọc ngay các dòng đã có, rồi hỏi máy chủ (tìm cả các trang chưa tải); lượt cũ trả muộn bị bỏ. */
function cvTimMayChu() {
  clearTimeout(cvTimHen);
  cvTimHen = setTimeout(async function () {
    var luot = ++cvTimLuot, doi = ++cvDoi; cvThemDang = 0;
    try { var kq = await api('vagabond.cong_viec.danh_sach', cvThamSo(0)); if (luot === cvTimLuot && doi === cvDoi) { cvKq = kq; cvVeDs(); } }
    catch (e) { if (luot === cvTimLuot && doi === cvDoi) toast(errMsg(e), 4000); }
  }, 450);
}
function cvVe() {
  var kq = cvKq || {}, dem = kq.dem || {};
  var c1 = (kq.nhom || []).map(function (n) { return ccNutChip('data-cvtt="' + n.k + '"', n.t, dem[n.k] || 0, cvS.tt === n.k, (n.k === 'khong' || n.k === 'qua_han') ? '#b42318' : '#0d9488'); }).join('');
  var c2 = ccNutChip('data-cvdiem=""', 'Mọi điểm', null, !cvS.diem, '#4338ca') + (kq.diem || []).map(function (d) { return ccNutChip('data-cvdiem="' + h(d.ma) + '"', d.ten, null, cvS.diem === d.ma, '#4338ca'); }).join('');
  var c3 = CV_NGAY.map(function (x) { return ccNutChip('data-cvngay="' + x[0] + '"', x[1], null, cvS.ngay === x[0], '#075985'); }).join('') +
    (cvS.ngay === 'chon' && cvS.ngay_chon ? ccNutChip('data-cvngay="chon"', 'Ngày ' + ccDm(cvS.ngay_chon), null, true, '#075985') : '');
  /* Xem ngày cũ: ô lịch của máy (không gõ tay), không chọn quá hôm nay. */
  var lich = '<label style="display:flex;flex-direction:row;align-items:center;gap:10px;min-height:44px;font-size:14px;color:var(--ui-text-2,#475467)">' +
    '<span style="flex:none">Ngày khác</span><input class="nt" id="cvNgayChon" type="date" max="' + h(kq.hom_nay || '') + '" value="' + h(cvS.ngay === 'chon' ? cvS.ngay_chon : '') + '" style="flex:1;min-width:0;height:44px;text-align:left;font-size:15px;font-weight:400;padding:0 12px"></label>';
  var dau = '<div class="card" style="padding:12px;display:flex;flex-direction:column;gap:9px">' +
    '<input class="nt" id="cvTim" type="search" placeholder="Tìm việc, người làm, lý do" value="' + h(cvS.tim) + '" style="height:46px;text-align:left;font-size:15px;font-weight:400;padding:0 14px">' +
    locGon([
      { ten: 'Trạng thái', tap: cvS.tt || '', html: ccHang(c1) },
      { ten: 'Điểm làm', tap: cvS.diem || '', html: ccHang(c2) },
      { ten: 'Ngày ca', ngay: 1, html: ccHang(c3) }]) + lich + '</div>';
  /* Điểm tháng, cấu hình: chỉ cho quản lý (máy chủ chặn ở diem_thang, luu_cau_hinh). */
  if (kq.ql == null || +kq.ql) {
    dau += '<div role="button" tabindex="0" data-phim="1" data-cvdiemthang="1" class="card" style="padding:12px 16px;display:flex;flex-direction:row;align-items:center;gap:12px;min-height:56px;cursor:pointer">' +
      '<div aria-hidden="true" style="font-size:22px;flex:none">📊</div><div style="flex:1;min-width:0"><div style="font-size:15px;font-weight:700">Điểm hoàn thành việc</div>' +
      '<div style="font-size:13px;color:var(--ui-text-2,#475467)">Điểm tháng từng người, ai dưới mức, xuất Excel</div></div><div aria-hidden="true" style="font-size:20px;color:#475467;flex:none">›</div></div>';
  } else {
    dau += '<div class="card" style="padding:10px 16px;font-size:13px;color:var(--ui-text-2,#475467);line-height:1.5">Đây là việc của các ca bạn làm. Quản lý xem cả điểm làm và chấm điểm.</div>';
  }
  var chan = +kq.sua_cau_hinh ? '<div style="display:flex;flex-direction:row;gap:8px"><button type="button" class="btn gh" data-cvgiao="1" style="flex:1;min-height:48px">Giao việc tự động</button>' +
    '<button type="button" class="btn" data-cvmoi="1" style="flex:1;min-height:48px">+ Giao việc</button></div>' : '';
  var k = frame('Công việc', dau + '<div id="cvDs">' + cvDsHtml() + '</div><div style="height:20px"></div>', chan ? { footer: chan } : {});
  var o = k.querySelector('#cvTim');
  if (o) o.oninput = function () { cvS.tim = o.value; cvVeDs(); cvTimMayChu(); };
  var nc = k.querySelector('#cvNgayChon');
  if (nc) nc.onchange = function () {
    if (!nc.value) return;
    if (kq.hom_nay && nc.value > kq.hom_nay) { toast('Chọn ngày từ hôm nay trở về trước.', 3500); return; }
    cvS.ngay = 'chon'; cvS.ngay_chon = nc.value; go(scrCv, true);
  };
  ccGanBam(k, function (e) {
    var t;
    if (e.target.closest('[data-cvthem]')) { cvTaiThem(); return; }
    if ((t = e.target.closest('[data-cvtt]'))) { cvS.tt = t.getAttribute('data-cvtt'); go(scrCv, true); return; }
    if ((t = e.target.closest('[data-cvdiem]'))) { cvS.diem = t.getAttribute('data-cvdiem'); go(scrCv, true); return; }
    if ((t = e.target.closest('[data-cvngay]'))) { cvS.ngay = t.getAttribute('data-cvngay'); go(scrCv, true); return; }
    if ((t = e.target.closest('[data-cvct]'))) { var ma = t.getAttribute('data-cvct'); go(function () { return scrCvCt(ma); }); return; }
    if (e.target.closest('[data-cvdiemthang]')) { go(scrCvDiem); return; }
    if (e.target.closest('[data-cvgiao]')) { go(scrCvCai); return; }
    if (e.target.closest('[data-cvmoi]')) { cvQ = null; go(function () { return scrCvQt('', 'mot_lan'); }); }
  });
}

/* ---------- chi tiết một việc: người làm, ảnh hoặc video, chấm điểm, xét lý do ---------- */
var cvCt = null;
async function scrCvCt(ma) {
  frame('Chi tiết việc', ccCho('Đang đọc việc...'));
  try { var kq = await api('vagabond.cong_viec.chi_tiet', { ma: ma }); cvCt = { kq: kq, diem: kq.diem_qly != null && kq.diem_qly !== '' ? +kq.diem_qly : kq.diem_tu, xet: '', nx: kq.nhan_xet || '', tep: null }; }
  catch (e) { var k0 = frame('Chi tiết việc', ccLoi(errMsg(e), 'data-cvthu="1"')); k0.onclick = function (ev) { if (ev.target.closest('[data-cvthu]')) go(function () { return scrCvCt(ma); }, true); }; return; }
  cvCtVe();
}
/* THUẦN: tên người trong ca, rút gọn (luật màn 17): ba người đầu rồi "và N người nữa". */
function cvTomTen(ds) {
  ds = ds || [];
  return ds.slice(0, 3).join(', ') + (ds.length > 3 ? ' và ' + (ds.length - 3) + ' người nữa' : '');
}
function cvCtVe() {
  var c = cvCt, x = c.kq;
  /* #763: ba người tách riêng: được giao, bấm Đã xong (hay báo Không làm được) kèm giờ thật, chấm lại gần nhất. */
  var nguoi = x.xong ? '<div style="display:flex;flex-direction:row;align-items:center;gap:10px;margin-top:12px;padding:10px 12px;border-radius:14px;background:' + (x.k === 'khong' || x.k === 'khong_nhan' || x.k === 'chap_nhan' ? '#fef3f2' : '#ecfdf3') + '">' +
    '<span aria-hidden="true" style="flex:none;width:40px;height:40px;border-radius:50%;background:' + (+x.xong.thieu ? '#98a2b3' : '#067647') + ';color:#fff;display:flex;align-items:center;justify-content:center;font-weight:700">' + h(+x.xong.thieu ? '?' : String(x.xong.nguoi).trim().split(/\s+/).pop().charAt(0)) + '</span>' +
    '<div style="min-width:0"><div style="font-size:13px;color:var(--ui-text-2,#475467)">' + (x.ly_do ? 'Người báo Không làm được' : 'Người bấm Đã xong') + '</div><div style="font-size:15px;font-weight:700">' + h(x.xong.nguoi) + '</div>' +
    '<div style="font-size:13px;color:var(--ui-text-2,#475467)">' + h('Lúc ' + x.xong.luc) + '</div></div></div>' : '';
  var giao = '<div style="font-size:13px;color:var(--ui-text-2,#475467);margin-top:10px">' + h('Người được giao: ' + (x.giao || 'chưa có thông tin')) + '</div>';
  var chamLai = x.cham ? '<div style="font-size:13px;color:var(--ui-text-2,#475467);margin-top:6px">' + h((x.cham.xet ? 'Người xét lý do: ' : 'Người chấm lại: ') + x.cham.nguoi + ' lúc ' + x.cham.luc +
    (x.cham.diem != null ? ' · ' + x.cham.diem + ' điểm' : (x.cham.xet ? ' · ' + x.cham.xet : ''))) + '</div>' : '';
  var tv = (x.thanh_vien || []).length ? '<div style="font-size:13px;color:var(--ui-text-2,#475467);margin-top:8px">Trong ca: ' + h(cvTomTen(x.thanh_vien)) + '</div>' : '';
  var tep = +x.tep ? '<div id="cvTep" style="margin-top:10px">' + (c.tep ? (c.tep.loai.indexOf('video') === 0 ? '<video controls playsinline src="' + c.tep.tep + '" style="width:100%;max-height:360px;border-radius:14px;background:#000"></video>'
    : '<img alt="Ảnh bằng chứng" src="' + c.tep.tep + '" style="width:100%;border-radius:14px">') :
    '<button type="button" class="btn gh" data-cvxemtep="1" style="margin:0;min-height:48px">' + (x.loai_tep === 'video' ? '▶ Xem video bằng chứng' : '📷 Xem ảnh bằng chứng') + '</button>') + '</div>' : '';
  var the1 = '<div class="card" style="padding:14px 16px"><div style="display:flex;flex-direction:row;align-items:center;gap:8px"><div style="flex:1;min-width:0;font-size:18px;font-weight:700">' + h(x.ten) + '</div>' + ccChip(x.chu, x.mau) + '</div>' +
    '<div style="font-size:13px;color:var(--ui-text-2,#475467);margin-top:2px">' + h(ccDm(x.ngay) + ' · ' + (x.ten_ca || 'Ca') + ' · ' + x.diem + ' · Hạn ' + x.han) + '</div>' +
    (x.cau_hinh ? '<div style="font-size:13px;color:var(--ui-text-2,#475467)">' + h('Từ cấu hình ' + x.cau_hinh) + '</div>' : '') + giao + nguoi + chamLai + tv + tep + '</div>';
  var ly = '';
  if (x.ly_do) {
    ly = '<div class="card" style="padding:12px 16px 14px"><div style="font-size:15px;font-weight:700">Lý do không làm được</div><div style="font-size:14px;color:#b42318;margin:4px 0 8px;line-height:1.5">' + h(x.ly_do) + '</div>' +
      (+x.xet_duoc ? '<div style="font-size:13px;color:var(--ui-text-2,#475467);margin-bottom:8px">Không chấp nhận thì tính 0 điểm và vi phạm (nếu cấu hình bật). Chấp nhận thì việc này không tính điểm.</div>' +
        ccHang(ccNutChip('data-cvxet="Chấp nhận"', 'Chấp nhận', null, (c.xet || x.xet) === 'Chấp nhận', '#15803d') + ccNutChip('data-cvxet="Không chấp nhận"', 'Không chấp nhận', null, (c.xet || x.xet) === 'Không chấp nhận', '#b42318'))
        : (x.xet ? ccChip(x.xet, x.xet === 'Chấp nhận' ? 'g' : 'r') : '')) + '</div>';
  }
  var cham = +x.cham_duoc ? '<div class="card" style="padding:12px 16px 16px"><div style="font-size:15px;font-weight:700">Chấm điểm việc này</div>' +
    '<div style="font-size:13px;color:var(--ui-text-2,#475467);margin:2px 0 8px">Máy tự cho 10 nếu xong đúng hạn, 5 nếu xong muộn. Quản lý chấm lại khi xem ảnh, video.</div>' +
    ccHang((x.diem_chon || []).map(function (d) { return ccNutChip('data-cvdiemc="' + d.d + '"', d.d + ' · ' + d.t, null, c.diem === d.d, '#0d9488'); }).join('')) + '</div>' : '';
  var nx = (+x.cham_duoc || +x.xet_duoc) ? '<div class="card" style="padding:12px 16px 14px"><div style="font-size:15px;font-weight:700;margin-bottom:6px">Nhận xét</div>' +
    '<input class="nt" id="cvNx" placeholder="Không bắt buộc, ví dụ: còn dầu ở góc trái" value="' + h(c.nx) + '" style="height:46px;text-align:left;font-size:15px;font-weight:400;padding:0 14px"></div>'
    : (x.nhan_xet ? '<div class="card" style="padding:12px 16px;font-size:14px">' + h('Nhận xét: ' + x.nhan_xet) + '</div>' : '');
  var sot = (x.con_sot || []).length ? '<div class="card" style="padding:12px 16px"><div style="font-size:15px;font-weight:700">Còn sót lúc Ra ca</div><div style="font-size:14px;color:var(--ui-text-2,#475467);margin-top:4px;line-height:1.6;overflow-wrap:anywhere">' + h(x.con_sot.slice(0, 10).join(', ') + (x.con_sot.length > 10 ? ' và ' + (x.con_sot.length - 10) + ' phiếu nữa' : '')) + '</div></div>' : '';
  var vp = +x.vi_pham ? '<div class="card" style="padding:12px 16px;font-size:14px;color:#b42318;line-height:1.5">Vi phạm 1 lần' + (+x.tien ? ' · ' + money(x.tien) + ' đ' : '') + '. Trừ vào thưởng hoặc KPI, không trừ lương.</div>' : '';
  var k = frame('Chi tiết việc', the1 + sot + ly + cham + nx + vp + '<div style="height:20px"></div>',
    (+x.cham_duoc || +x.xet_duoc) ? { footer: '<button type="button" class="btn" data-cvluu="1" style="min-height:48px">' + (+x.xet_duoc ? 'Lưu xét lý do' : 'Lưu điểm') + '</button>' } : {});
  var o = k.querySelector('#cvNx');
  if (o) o.oninput = function () { c.nx = o.value; };
  ccGanBam(k, cvCtBam);
}
var cvCtDang = 0;
async function cvCtBam(e) {
  var c = cvCt, x = c.kq, t;
  if ((t = e.target.closest('[data-cvdiemc]'))) { c.diem = +t.getAttribute('data-cvdiemc'); cvCtVe(); return; }
  if ((t = e.target.closest('[data-cvxet]'))) { c.xet = t.getAttribute('data-cvxet'); cvCtVe(); return; }
  if (e.target.closest('[data-cvxemtep]')) {
    toast('Đang tải...', 2000);
    try { c.tep = await api('vagabond.cong_viec.xem_tep', { ma: x.ma }); cvCtVe(); } catch (er) { toast(errMsg(er), 5000); }
    return;
  }
  if (!e.target.closest('[data-cvluu]') || cvCtDang) return;
  var ts = { ma: x.ma, nhan_xet: c.nx };
  if (+x.xet_duoc) { if (!c.xet) { toast('Chọn Chấp nhận hoặc Không chấp nhận.', 3500); return; } ts.xet = c.xet; }
  else { if (c.diem == null) { toast('Chọn một mức điểm.', 3500); return; } ts.diem = c.diem; }
  cvCtDang = 1;
  try { c.kq = await api('vagabond.cong_viec.cham_diem', ts); c.xet = ''; toast(ts.xet ? 'Đã lưu: ' + ts.xet + '.' : 'Đã lưu ' + ts.diem + ' điểm.', 3000); cvCtVe(); }
  catch (er) { toast(errMsg(er), 5000); }
  finally { cvCtDang = 0; }
}

/* ---------- Điểm hoàn thành việc theo tháng ---------- */
var cvD = { thang: '', bo_phan: '', kq: '' }, cvDKq = null;
async function scrCvDiem() {
  var td = 'Điểm hoàn thành việc';
  frame(td, ccCho('Đang tổng hợp điểm...'));
  try { cvDKq = await api('vagabond.cong_viec.diem_hoan_thanh', { thang: cvD.thang, bo_phan: cvD.bo_phan, ket_qua: cvD.kq }); }
  catch (e) { var k0 = frame(td, ccLoi(errMsg(e), 'data-cvthu="1"')); k0.onclick = function (ev) { if (ev.target.closest('[data-cvthu]')) go(scrCvDiem, true); }; return; }
  cvD.thang = cvDKq.thang;
  cvDiemVe();
}
function cvDiemVe() {
  var kq = cvDKq || {}, dem = kq.dem || {}, muc = kq.muc_dat;
  var c1 = ccNutChip('data-cvdkq=""', 'Tất cả', dem[''] || 0, !cvD.kq, '#0d9488') + ccNutChip('data-cvdkq="duoi"', 'Dưới mức', dem.duoi || 0, cvD.kq === 'duoi', '#b42318') + ccNutChip('data-cvdkq="dat"', 'Đạt', dem.dat || 0, cvD.kq === 'dat', '#15803d');
  var c2 = ccNutChip('data-cvdbp=""', 'Mọi bộ phận', null, !cvD.bo_phan, '#4338ca') + (kq.ds_bo_phan || []).map(function (b) { return ccNutChip('data-cvdbp="' + h(b.ma) + '"', b.ten, null, cvD.bo_phan === b.ma, '#4338ca'); }).join('');
  var c3 = (kq.ds_thang || []).map(function (m) { return ccNutChip('data-cvdthang="' + h(m.k) + '"', m.t, null, cvD.thang === m.k, '#075985'); }).join('');
  var dau = '<div class="card" style="padding:12px;display:flex;flex-direction:column;gap:9px">' + locGon([
      { ten: 'Kết quả', html: ccHang(c1) },
      { ten: 'Bộ phận', tap: cvD.bo_phan || '', html: ccHang(c2) },
      { ten: 'Tháng', ngay: 1, html: ccHang(c3) }]) +
    '<div style="font-size:13px;color:var(--ui-text-2,#475467);line-height:1.45">Điểm trung bình các việc trong tháng, thang 10. Mức yêu cầu ' + h(muc) + ' đặt trong Cài đặt nhân sự, nhóm Công việc. Vi phạm trừ vào thưởng hoặc KPI, không trừ lương.</div></div>';
  var ng = kq.nguoi || [];
  var ds = ng.length ? '<div class="card" style="padding:4px 16px">' + ng.map(function (r, i) {
    var dat = +r.dat, tb = r.tb == null ? '-' : String(r.tb).replace('.', ',');
    return '<div style="display:flex;flex-direction:row;align-items:center;gap:10px;min-height:64px;padding:8px 0;' + (i ? 'border-top:1px solid #f2f4f7;' : '') + '">' +
      '<div style="flex:none;width:52px;height:44px;border-radius:12px;background:' + (dat ? '#ecfdf3' : '#fef3f2') + ';color:' + (dat ? '#067647' : '#b42318') + ';display:flex;align-items:center;justify-content:center;font-size:18px;font-weight:700">' + h(tb) + '</div>' +
      '<div style="flex:1;min-width:0"><div style="font-size:15px;font-weight:700">' + h(r.ho_ten) + '</div><div style="font-size:13px;color:var(--ui-text-2,#475467)">' +
      h((r.ten_bo_phan || 'Chưa có bộ phận') + ' · ' + r.so + ' việc · ' + r.muon_khong + ' lần muộn, không xong' + (+r.tien ? ' · vi phạm ' + money(r.tien) + ' đ' : '')) + '</div></div>' +
      ccChip(dat ? 'Đạt' : 'Dưới mức ' + muc, dat ? 'g' : 'r') + '</div>';
  }).join('') + '</div>' : '<div class="emp"><div class="e1">📊</div><div class="e2">Chưa có điểm trong bộ lọc này</div><div class="e3">Điểm có khi việc được đánh dấu xong, quá hạn hay quản lý xét lý do.</div></div>';
  var duoi = dem.duoi || 0;
  var k = frame('Điểm hoàn thành việc', dau + ds + '<div style="height:20px"></div>', {
    footer: '<div style="display:flex;flex-direction:row;gap:8px"><button type="button" class="btn gh" data-cvdxuat="1" style="flex:1;min-height:48px">Xuất Excel</button>' +
      (duoi ? '<button type="button" class="btn" data-cvddg="1" style="flex:1;min-height:48px">Đưa ' + duoi + ' người vào đánh giá</button>' : '') + '</div>' });
  ccGanBam(k, cvDiemBam);
}
var cvDDang = 0;
async function cvDiemBam(e) {
  var t;
  if ((t = e.target.closest('[data-cvdkq]'))) { cvD.kq = t.getAttribute('data-cvdkq'); go(scrCvDiem, true); return; }
  if ((t = e.target.closest('[data-cvdbp]'))) { cvD.bo_phan = t.getAttribute('data-cvdbp'); go(scrCvDiem, true); return; }
  if ((t = e.target.closest('[data-cvdthang]'))) { cvD.thang = t.getAttribute('data-cvdthang'); go(scrCvDiem, true); return; }
  if (cvDDang) return;
  if (e.target.closest('[data-cvdxuat]')) {
    cvDDang = 1; toast('Đang tạo tệp Excel...', 2500);
    try { var f = await api('vagabond.cong_viec.xuat_diem', { thang: cvD.thang, bo_phan: cvD.bo_phan }); bcTaiVe(f.ten, f.tep); toast('Đã tải ' + f.ten + '.', 3500); }
    catch (er) { toast(errMsg(er) || 'Chưa xuất được Excel.', 5000); }
    finally { cvDDang = 0; }
    return;
  }
  if (e.target.closest('[data-cvddg]')) {
    var so = ((cvDKq || {}).dem || {}).duoi || 0;
    if (!(await hoiCo('Đưa vào đánh giá', 'Gửi nhóm Nhân sự trên Zalo danh sách ' + so + ' người dưới mức ' + cvDKq.muc_dat + ' điểm tháng ' + String(cvD.thang).slice(5) + ', để xem xét theo quy định công ty. Vi phạm chỉ trừ vào thưởng hoặc KPI, không trừ lương.', 'Gửi nhóm Nhân sự'))) return;
    cvDDang = 1;
    try { var r = await api('vagabond.cong_viec.dua_vao_danh_gia', { thang: cvD.thang, bo_phan: cvD.bo_phan }); toast(+r.da_gui ? 'Đã gửi danh sách ' + r.so + ' người cho nhóm Nhân sự.' : 'Danh sách này đã gửi trước đó, hoặc chưa có nhóm Zalo nhận tin Nhân sự.', 5000); }
    catch (er) { toast(errMsg(er), 5000); }
    finally { cvDDang = 0; }
  }
}

/* ---------- Giao việc tự động: công tắc chung, các cấu hình, mẫu công việc ---------- */
var cvC = { tt: '', dt: '', tim: '' }, cvCKq = null, cvCDang = 0;
var CV_DT_TEN = { ca: 'Ca làm việc', bo_phan: 'Bộ phận', chuc_vu: 'Cấp quản lý', nhan_vien: 'Nhân viên' };
var CV_LAP_TEN = { ngay: 'Mỗi ngày có ca', thu: 'Chọn thứ', mot_lan: 'Một lần' };
var CV_THU = ['T2', 'T3', 'T4', 'T5', 'T6', 'T7', 'CN'];
async function scrCvCai() {
  var td = 'Giao việc tự động';
  frame(td, ccCho('Đang đọc cài đặt công việc...'));
  try { cvCKq = await api('vagabond.cong_viec.cai_dat_xem', {}); }
  catch (e) { var k0 = frame(td, ccLoi(errMsg(e), 'data-cvthu="1"')); k0.onclick = function (ev) { if (ev.target.closest('[data-cvthu]')) go(scrCvCai, true); }; return; }
  cvCaiVe();
}
/* THUẦN: tên các mục đã chọn để giao (rút gọn ba tên đầu). */
function cvTenGt(q, chon) {
  var ds = (chon || {})[q.doi_tuong] || [], ten = {};
  ds.forEach(function (x) { ten[x.ma] = x.ten; });
  return cvTomTen((q.gia_tri || []).map(function (m) { return ten[m] || m; }));
}
/* THUẦN: một dòng tóm tắt cấu hình. */
function cvTomQt(q, chon) {
  var lap = q.lap === 'thu' ? (q.thu || []).map(function (i) { return CV_THU[i]; }).join(', ') : (q.lap === 'mot_lan' ? 'Một lần ' + ccDm(q.ngay) : CV_LAP_TEN.ngay);
  return (q.viec || []).length + ' việc · ' + CV_DT_TEN[q.doi_tuong] + ': ' + cvTenGt(q, chon) + ' · ' + lap + (q.tu ? ' · ' + q.tu + ' - ' + q.den : ' · trong giờ ca');
}
/* v1351 THUẦN: nấc của một việc tự thêm: 2 Khoá Ra ca, 1 Chỉ nhắc, 0 Tắt. Cùng luật cong_viec.che_do. */
function cvCheDo(q) { return !+q.hoat_dong ? 0 : (+q.chan_ra ? 2 : 1); }
/* v1351 THUẦN: ba nút dùng chung cho MỌI việc (anh Việt 01/01/2027: "Có nút đó vào trong tất cả các việc để chủ động thêm bớt"). */
function cvBaNac(attr, cd, bo) {
  return ccHang([[2, 'Khoá Ra ca', '#b42318'], [1, 'Chỉ nhắc', '#0d9488'], [0, 'Tắt', '#475467']].filter(function (x) { return x[0] !== bo; }).map(function (x) {
    return ccNutChip(attr(x[0]) + ' aria-pressed="' + (cd === x[0]) + '"', x[1], null, cd === x[0], x[2]);
  }).join(''));
}
/* THUẦN: lọc cấu hình theo chip và chữ tìm. */
function cvLocQt(ds, s) {
  var q = nsgBoDau(s.tim).trim();
  return (ds || []).filter(function (x) {
    if (!locKhop(s.tt, ['tat', 'nhac', 'khoa'][cvCheDo(x)])) return false;
    if (!locKhop(s.dt, x.doi_tuong)) return false;
    if (q && nsgBoDau(x.ten + ' ' + (x.viec || []).map(function (v) { return v.ten; }).join(' ')).indexOf(q) < 0) return false;
    return true;
  });
}
function cvCaiDs() {
  var kq = cvCKq || {}, cv = kq.cv || {}, ds = cvLocQt(cv.quy_tac || [], cvC);
  if (!(cv.quy_tac || []).length) return '<div class="emp"><div class="e1">📋</div><div class="e2">Chưa có việc tự thêm nào</div><div class="e3">Bấm + Thêm việc mới, ví dụ "Đóng cửa ca tối" giao cho ca Full Tối, mỗi ngày.</div></div>';
  if (!ds.length) return '<div class="emp"><div class="e1">🔎</div><div class="e2">Không có việc nào khớp bộ lọc</div><div class="e3">Bấm chip Tất cả để xem đủ.</div></div>';
  return '<div class="card" style="padding:4px 16px">' + ds.map(function (q, i) {
    return '<div style="padding:8px 0 10px;' + (i ? 'border-top:1px solid #f2f4f7;' : '') + '"><div role="button" tabindex="0" data-phim="1" data-cvqt="' + h(q.ma) + '" style="display:flex;flex-direction:row;align-items:center;gap:10px;min-height:52px;cursor:pointer">' +
      '<div style="flex:1;min-width:0"><div style="font-size:15px;font-weight:700">' + h(q.ten) + '</div><div style="font-size:13px;color:var(--ui-text-2,#475467);line-height:1.4">' + h(cvTomQt(q, kq.chon)) + '</div></div>' +
      '<span style="color:#175cd3;font-size:14px;font-weight:700">Sửa ›</span></div><div style="height:4px"></div>' + cvBaNac(function (k) { return 'data-cvqcd="' + h(q.ma) + ':' + k + '"'; }, cvCheDo(q)) + '</div>';
  }).join('') + '</div>';
}
/* v1163: các việc trên hệ thống, mỗi việc một công tắc riêng (anh Việt 28/12/2026: "nhớ cho công tắc để tắt"). v1351: việc nào
   cũng đủ ba nút; phiếu Đếm hôm nay nằm cùng danh sách, chỉ có Khoá và Tắt vì không có phần tính điểm khi còn sót. */
function cvTheHt(kq) {
  var ht = ((kq || {}).cv || {}).he_thong || {}, ds = (kq || {}).viec_ht || [];
  if (!ds.length) return '';
  var the = function (ten, phu, nut) {
    return '<div style="border-top:1px solid #f2f4f7;padding:10px 0"><div style="font-size:15px;font-weight:700">' + h(ten) + '</div>' +
      '<div style="font-size:13px;color:var(--ui-text-2,#475467);line-height:1.4;margin:2px 0 6px">' + h(phu) + '</div>' + nut + '</div>';
  };
  return '<div class="card" style="padding:4px 16px 12px"><div style="font-size:13px;font-weight:700;color:var(--ui-text-2,#667085);margin:10px 0 2px">VIỆC TRÊN HỆ THỐNG TRƯỚC KHI RA CA</div>' +
    '<div style="font-size:13px;color:var(--ui-text-2,#475467);line-height:1.5;margin-bottom:6px">Máy tự biết xong khi phiếu được xử lý. Khoá Ra ca: chưa xong thì chưa Ra ca được, kẹt thật thì chọn Không làm được và ghi lý do. Chỉ nhắc: vẫn Ra ca, việc còn sót tính 0 điểm và báo quản lý. Tắt: thôi nhắc, thôi giữ, có tác dụng ngay.</div>' +
    the('Đếm 10 món hôm nay', 'Bếp, bộ phận Kho phải chốt phiếu Đếm hôm nay. Một người đếm là cả bộ phận xong. Việc này không có Chỉ nhắc và Không làm được.',
      cvBaNac(function (k) { return 'data-cvdem="' + (k ? 1 : 0) + '"'; }, +(((kq || {}).cv || {}).cai_dat || {}).chan_dem ? 2 : 0, 1)) +
    ds.map(function (v) {
      return the(v.ten, v.phu, cvBaNac(function (k) { return 'data-cvht="' + v.ma + ':' + k + '"'; }, +((ht[v.ma] || {}).che_do) || 0));
    }).join('') + '</div>';
}
function cvCaiVe() {
  var kq = cvCKq || {}, cv = kq.cv || {}, cd = cv.cai_dat || {}, qt = cv.quy_tac || [];
  var dem = function (n) { return qt.filter(function (x) { return cvCheDo(x) === n; }).length; };
  var chung = '<div class="card" style="padding:0 16px 6px">' +
    ccCongTac('data-cvcong="bao_khong"', cd.bao_khong, 'Báo quản lý khi có việc Không làm được', 'Qua Zalo nhóm Nhân sự, kèm lý do') +
    '<div role="button" tabindex="0" data-phim="1" data-cvso="muc_dat" style="display:flex;flex-direction:row;align-items:center;gap:12px;min-height:56px;border-top:1px solid #f2f4f7;cursor:pointer"><div style="flex:1"><div style="font-size:14px;font-weight:700">Mức điểm đạt mỗi tháng</div><div style="font-size:13px;color:var(--ui-text-2,#475467)">Dưới mức này thì vào danh sách Dưới mức trên màn Điểm hoàn thành việc</div></div>' + ccChip(cd.muc_dat + ' điểm', 'b') + '</div>' +
    '<div role="button" tabindex="0" data-phim="1" data-cvso="giu_video_ngay" style="display:flex;flex-direction:row;align-items:center;gap:12px;min-height:56px;border-top:1px solid #f2f4f7;cursor:pointer"><div style="flex:1"><div style="font-size:14px;font-weight:700">Giữ video bằng chứng</div><div style="font-size:13px;color:var(--ui-text-2,#475467)">Quá hạn thì tự xoá video; ảnh giữ theo hạn ảnh chấm công</div></div>' + ccChip(cd.giu_video_ngay + ' ngày', 'b') + '</div></div>';
  var loc = '<div class="card" style="padding:12px;display:flex;flex-direction:column;gap:9px"><div style="font-size:13px;font-weight:700;color:var(--ui-text-2,#667085)">VIỆC TỰ THÊM</div>' +
    '<input class="nt" id="cvCTim" type="search" placeholder="Tìm tên việc" value="' + h(cvC.tim) + '" style="height:46px;text-align:left;font-size:15px;font-weight:400;padding:0 14px">' +
    locGon([
      { ten: 'Trạng thái', tap: cvC.tt || '', html: ccHang(ccNutChip('data-cvctt=""', 'Tất cả', qt.length, !cvC.tt, '#0d9488') + ccNutChip('data-cvctt="khoa"', 'Khoá Ra ca', dem(2), cvC.tt === 'khoa', '#b42318') + ccNutChip('data-cvctt="nhac"', 'Chỉ nhắc', dem(1), cvC.tt === 'nhac', '#0d9488') + ccNutChip('data-cvctt="tat"', 'Tắt', dem(0), cvC.tt === 'tat', '#475467')) },
      { ten: 'Giao theo', tap: cvC.dt || '', html: ccHang(ccNutChip('data-cvcdt=""', 'Tất cả', null, !cvC.dt, '#4338ca') + Object.keys(CV_DT_TEN).map(function (k) { return ccNutChip('data-cvcdt="' + k + '"', CV_DT_TEN[k], null, cvC.dt === k, '#4338ca'); }).join('')) }]) + '</div>';
  var mau = cv.mau || [];
  var theMau = '<div class="card" style="padding:4px 16px 8px"><div style="font-size:13px;font-weight:700;color:var(--ui-text-2,#667085);margin:10px 0 2px">MẪU CÔNG VIỆC</div>' + (mau.length ? mau.map(function (m, i) {
    return '<div role="button" tabindex="0" data-phim="1" data-cvmau="' + i + '" style="display:flex;flex-direction:row;align-items:center;gap:10px;min-height:56px;padding:6px 0;cursor:pointer;' + (i ? 'border-top:1px solid #f2f4f7;' : '') + '">' +
      '<div style="flex:1;min-width:0"><div style="font-size:15px;font-weight:700">' + h(m.ten) + '</div><div style="font-size:13px;color:var(--ui-text-2,#475467)">' + h((m.viec || []).length + ' việc: ' + cvTomTen((m.viec || []).map(function (v) { return v.ten; }))) + '</div></div>' + ccChip('Mẫu', 'x') + '</div>';
  }).join('') : '<div style="font-size:14px;color:var(--ui-text-2,#475467);padding:8px 0 12px">Chưa có mẫu. Trong một cấu hình, bấm Mẫu công việc, chọn Lưu danh sách việc thành mẫu.</div>') + '</div>';
  var k = frame('Giao việc tự động', loc + '<div id="cvCDs">' + cvCaiDs() + '</div>' + cvTheHt(kq) + chung + theMau + '<div style="height:20px"></div>', {
    footer: '<button type="button" class="btn" data-cvqmoi="1" style="min-height:48px">+ Thêm việc mới</button>' });
  var o = k.querySelector('#cvCTim');
  if (o) o.oninput = function () { cvC.tim = o.value; var d = document.getElementById('cvCDs'); if (d) d.innerHTML = cvCaiDs(); };
  ccGanBam(k, cvCaiBam);
}
/* Lưu một phần khối Công việc (cai_dat, quy_tac hoặc mau). Trả true khi lưu được. */
async function cvLuuKhoi(phan) {
  if (cvCDang) return false;
  cvCDang = 1;
  try {
    var x = await api('vagabond.cong_viec.cai_dat_luu', { du_lieu: JSON.stringify(phan), ban: (cvCKq || {}).ban });
    cvCKq = x;
    toast('Đã lưu.' + (+x.thoi_giao ? ' Thôi giao ' + x.thoi_giao + ' việc chưa làm từ hôm nay.' : ''), 3500);
    return true;
  } catch (e) { toast(errMsg(e), 6000); return false; }
  finally { cvCDang = 0; }
}
async function cvCaiBam(e) {
  var t, cv = (cvCKq || {}).cv || {};
  if ((t = e.target.closest('[data-cvctt]'))) { cvC.tt = t.getAttribute('data-cvctt'); cvCaiVe(); return; }
  if ((t = e.target.closest('[data-cvcdt]'))) { cvC.dt = t.getAttribute('data-cvcdt'); cvCaiVe(); return; }
  if ((t = e.target.closest('[data-cvqcd]'))) {
    var pq = t.getAttribute('data-cvqcd').split(':'), gq = {}; gq[pq[0]] = +pq[1];
    if (await cvLuuKhoi({ che_do: gq })) cvCaiVe();
    return;
  }
  if ((t = e.target.closest('[data-cvdem]'))) {
    if (await cvLuuKhoi({ cai_dat: { chan_dem: +t.getAttribute('data-cvdem') } })) cvCaiVe();
    return;
  }
  if ((t = e.target.closest('[data-cvqt]'))) { var ma = t.getAttribute('data-cvqt'); cvQ = null; go(function () { return scrCvQt(ma); }); return; }
  if (e.target.closest('[data-cvqmoi]')) { cvQ = null; go(function () { return scrCvQt(''); }); return; }
  if ((t = e.target.closest('[data-cvcong]'))) {
    var kk = t.getAttribute('data-cvcong'), p = {}; p[kk] = +cv.cai_dat[kk] ? 0 : 1;
    if (await cvLuuKhoi({ cai_dat: p })) cvCaiVe();
    return;
  }
  if ((t = e.target.closest('[data-cvht]'))) {
    var ph = t.getAttribute('data-cvht').split(':'), g = {}; g[ph[0]] = +ph[1];
    if (await cvLuuKhoi({ he_thong: g })) cvCaiVe();
    return;
  }
  if ((t = e.target.closest('[data-cvso]'))) {
    var ks = t.getAttribute('data-cvso');
    var n = await hoiSo(ks === 'muc_dat' ? 'Mức điểm đạt mỗi tháng' : 'Giữ video bằng chứng', ks === 'muc_dat' ? 'Thang 10, từ 0 tới 10.' : 'Số ngày, từ 1 tới 365.', cv.cai_dat[ks]);
    if (n === null) return;
    var p2 = {}; p2[ks] = n;
    if (await cvLuuKhoi({ cai_dat: p2 })) cvCaiVe();
    return;
  }
  if ((t = e.target.closest('[data-cvmau]'))) {
    var i = +t.getAttribute('data-cvmau'), m = (cv.mau || [])[i];
    if (!m) return;
    var c = await hoiChon(m.ten, cvTomTen((m.viec || []).map(function (v) { return v.ten; })), [
      { k: 'ten', nhan: 'Đổi tên mẫu', mo_ta: 'Giữ nguyên danh sách việc' },
      { k: 'xoa', nhan: 'Xoá mẫu', mo_ta: 'Cấu hình đã dùng mẫu này không đổi' }]);
    var ds = (cv.mau || []).slice();
    if (c === 'ten') {
      var ten = await hoiChu('Đổi tên mẫu', '', m.ten, { bat_buoc: 1 });
      if (!ten) return;
      ds[i] = Object.assign({}, m, { ten: ten });
    } else if (c === 'xoa') {
      if (!(await hoiCo('Xoá mẫu', 'Xoá mẫu ' + m.ten + '?', 'Xoá', true))) return;
      ds.splice(i, 1);
    } else return;
    if (await cvLuuKhoi({ mau: ds })) cvCaiVe();
  }
}

/* ---------- một cấu hình giao việc (một màn cuộn, như ảnh duyệt 4) ---------- */
var cvQ = null;
/* THUẦN: cấu hình mới mặc định. lap: 'mot_lan' khi bấm + Giao việc (việc một lần, hôm nay). */
function cvQMoi(lap, homNay) {
  return { ma: '', ten: '', viec: [], doi_tuong: 'ca', gia_tri: [], cach: 'chung', diem: [], lap: lap || 'ngay', thu: [], ngay: lap === 'mot_lan' ? homNay : '',
    tu: '', den: '', chan_ra: 0, cho_muon: 1, phat_muon: 0, tien_muon: 0, phat_khong: 0, tien_khong: 0, chi_khi_vao: 0, nhac_phut: 0, hoat_dong: 1 };
}
async function scrCvQt(ma, lap) {
  if (!cvCKq) {
    frame('Giao việc tự động', ccCho('Đang đọc cài đặt công việc...'));
    try { cvCKq = await api('vagabond.cong_viec.cai_dat_xem', {}); }
    catch (e) { var k0 = frame('Giao việc tự động', ccLoi(errMsg(e), 'data-cvthu="1"')); k0.onclick = function (ev) { if (ev.target.closest('[data-cvthu]')) go(function () { return scrCvQt(ma, lap); }, true); }; return; }
  }
  if (!cvQ) {
    var cu = ((cvCKq.cv || {}).quy_tac || []).filter(function (x) { return x.ma === ma; })[0];
    cvQ = cu ? JSON.parse(JSON.stringify(cu)) : cvQMoi(lap, cvCKq.hom_nay);
  }
  cvQVe();
}
function cvO(nhan, phu, noi) {
  return '<div style="margin-top:14px"><div style="font-size:15px;font-weight:700;color:var(--ui-ink,#101828)">' + nhan + '</div>' +
    (phu ? '<div style="font-size:13px;color:var(--ui-text-2,#475467);margin:2px 0 6px">' + phu + '</div>' : '<div style="height:6px"></div>') + noi + '</div>';
}
function cvONut(attr, chu, mo) {
  return '<div role="button" tabindex="0" data-phim="1" ' + attr + ' style="flex:1;display:flex;flex-direction:row;align-items:center;min-height:48px;padding:0 14px;border:1px solid #d0d5dd;border-radius:14px;background:#fff;font-size:15px;cursor:pointer;color:' + (mo ? '#667085' : '#101828') + '"><span style="flex:1;min-width:0">' + h(chu) + '</span><span aria-hidden="true" style="color:#475467">›</span></div>';
}
function cvQVe() {
  var q = cvQ, kq = cvCKq || {}, chon = kq.chon || {}, moi = !q.ma;
  var viec = (q.viec || []).map(function (v, i) {
    return '<div style="display:flex;flex-direction:row;align-items:center;gap:8px;min-height:52px;' + (i ? 'border-top:1px solid #f2f4f7;' : '') + '">' +
      '<div role="button" tabindex="0" data-phim="1" data-cvvten="' + i + '" style="flex:1;min-width:0;font-size:15px;min-height:44px;display:flex;align-items:center;cursor:pointer">' + h(v.ten) + '</div>' +
      '<button type="button" data-cvvbc="' + i + '" style="min-height:44px;border:0;background:none;padding:0 2px;cursor:pointer">' + ccChip(v.bang_chung === 'anh' ? '📷 Ảnh' : (v.bang_chung === 'video' ? '▶ Video' : '+ Bằng chứng'), v.bang_chung ? 'b' : 'x') + '</button>' +
      '<button type="button" data-cvvxoa="' + i + '" aria-label="Bỏ việc ' + h(v.ten) + '" style="width:44px;min-height:44px;border:0;background:none;color:#98a2b3;font-size:18px;cursor:pointer">✕</button></div>';
  }).join('') + '<button type="button" data-cvvthem="1" style="display:flex;align-items:center;justify-content:center;width:100%;min-height:48px;border:1.5px dashed #84caff;border-radius:12px;background:#fff;color:#175cd3;font-size:15px;font-weight:700;margin-top:6px;cursor:pointer">+ Thêm việc</button>';
  var gt = cvTenGt(q, chon);
  var the1 = '<div class="card" style="padding:4px 16px 16px">' +
    cvO('Tên', 'Ví dụ: Đóng cửa ca tối', '<input class="nt" id="cvQTen" value="' + h(q.ten) + '" placeholder="Tên cấu hình" style="height:48px;text-align:left;font-size:15px;font-weight:400;padding:0 14px">') +
    cvO('Danh sách việc', 'Bấm tên để sửa. Chọn Ảnh hoặc Video với việc cần bằng chứng.', viec) +
    cvO('Chưa xong thì sao', 'Khoá Ra ca: chưa xong thì chưa Ra ca được, kẹt thật thì chọn Không làm được và ghi lý do. Chỉ nhắc: vẫn Ra ca. Tắt: thôi giao từ hôm nay, việc đã làm giữ làm lịch sử.',
      cvBaNac(function (k) { return 'data-cvqnac="' + k + '"'; }, cvCheDo(q))) + '</div>';
  var the2 = '<div class="card" style="padding:4px 16px 16px">' +
    cvO('Giao cho', 'Ai có lịch ca khớp thì nhận việc, không cần chọn từng người.', ccHang(Object.keys(CV_DT_TEN).map(function (k) { return ccNutChip('data-cvqdt="' + k + '"', CV_DT_TEN[k], null, q.doi_tuong === k, '#0d9488'); }).join(''))) +
    '<div style="height:8px"></div><div style="display:flex">' + cvONut('data-cvqgt="1"', gt || 'Chọn ' + CV_DT_TEN[q.doi_tuong].toLowerCase(), !gt) + '</div>' +
    (q.doi_tuong !== 'nhan_vien' ? cvO('Ai làm', '', ccHang(ccNutChip('data-cvqcach="chung"', 'Một người làm là xong', null, q.cach !== 'rieng', '#0d9488') + ccNutChip('data-cvqcach="rieng"', 'Mỗi người tự làm', null, q.cach === 'rieng', '#0d9488'))) : '') +
    cvO('Điểm làm', 'Không chọn là mọi điểm.', ccHang(ccNutChip('data-cvqdiem=""', 'Mọi điểm', null, !(q.diem || []).length, '#4338ca') + (chon.diem || []).map(function (d) { return ccNutChip('data-cvqdiem="' + h(d.ma) + '"', d.ten, null, (q.diem || []).indexOf(d.ma) >= 0, '#4338ca'); }).join(''))) +
    cvO('Lặp lại', '', ccHang(Object.keys(CV_LAP_TEN).map(function (k) { return ccNutChip('data-cvqlap="' + k + '"', CV_LAP_TEN[k], null, q.lap === k, '#075985'); }).join(''))) +
    (q.lap === 'thu' ? '<div style="height:8px"></div>' + ccHang(CV_THU.map(function (t, i) { return ccNutChip('data-cvqthu="' + i + '"', t, null, (q.thu || []).indexOf(i) >= 0, '#075985'); }).join('')) : '') +
    (q.lap === 'mot_lan' ? '<div style="height:8px"></div><div style="display:flex">' + cvONut('data-cvqngay="1"', q.ngay ? 'Ngày ' + ccDm(q.ngay) : 'Chọn ngày', !q.ngay) + '</div>' : '') +
    cvO('Khung giờ phải xong', 'Bỏ trống là trong giờ ca.', '<div style="display:flex;flex-direction:row;gap:8px">' + cvONut('data-cvqgio="tu"', q.tu ? 'Từ ' + q.tu : 'Từ', !q.tu) + cvONut('data-cvqgio="den"', q.den ? 'Đến ' + q.den : 'Đến', !q.den) + '</div>' +
      (q.tu ? '<button type="button" data-cvqbogio="1" style="min-height:44px;border:0;background:none;color:#175cd3;font-size:14px;font-weight:700;padding:0;cursor:pointer">Bỏ khung giờ, dùng giờ ca</button>' : '')) + '</div>';
  var tien = function (k) { return '<div role="button" tabindex="0" data-phim="1" data-cvqtien="' + k + '" style="display:flex;flex-direction:row;align-items:center;min-height:44px;padding:0 14px;border:1px solid #d0d5dd;border-radius:12px;background:#fff;font-size:15px;width:170px;margin:0 0 8px;cursor:pointer"><span style="flex:1">' + money(q[k] || 0) + '</span><span style="color:#667085">đ</span></div>'; };
  var the3 = '<div class="card" style="padding:0 16px 6px">' +
    ccCongTac('data-cvqct="cho_muon"', q.cho_muon, 'Được xong muộn', 'Quá giờ vẫn đánh dấu được, ghi là Xong muộn') +
    ccCongTac('data-cvqct="phat_muon"', q.phat_muon, 'Tính vi phạm khi xong muộn', 'Trừ vào thưởng hoặc KPI, không trừ lương') + (+q.phat_muon ? tien('tien_muon') : '') +
    ccCongTac('data-cvqct="phat_khong"', q.phat_khong, 'Tính vi phạm khi không xong', 'Gồm cả Không làm được mà quản lý không chấp nhận lý do') + (+q.phat_khong ? tien('tien_khong') : '') +
    ccCongTac('data-cvqct="chi_khi_vao"', q.chi_khi_vao, 'Chỉ giao khi đã Vào ca', 'Tắt: giao cho mọi người có lịch ca này') + '</div>';
  var the4 = '<div class="card" style="padding:4px 16px 16px">' +
    cvO('Nhắc trước hạn', 'Tin Zalo cho nhóm Nhân sự, kèm tên người chưa làm.', ccHang([[0, 'Không nhắc'], [15, '15 phút'], [30, '30 phút']].map(function (x) { return ccNutChip('data-cvqnhac="' + x[0] + '"', x[1], null, +q.nhac_phut === x[0], '#0d9488'); }).join(''))) +
    (moi ? '' : '<button type="button" class="btn gh" data-cvqxoa="1" style="margin:14px 0 0;min-height:48px;color:#b42318">Xoá cấu hình này</button>') + '</div>';
  var k = frame(moi ? 'Giao việc mới' : 'Sửa giao việc', the1 + the2 + the3 + the4 + '<div style="height:20px"></div>', {
    footer: '<div style="display:flex;flex-direction:row;gap:8px"><button type="button" class="btn gh" data-cvqmau="1" style="flex:1;min-height:48px">Mẫu công việc</button><button type="button" class="btn" data-cvqluu="1" style="flex:1;min-height:48px">Lưu</button></div>' });
  var o = k.querySelector('#cvQTen');
  if (o) o.oninput = function () { q.ten = o.value; };
  ccGanBam(k, cvQBam);
}
/* THUẦN: bật tắt một mã trong mảng (chip chọn nhiều). */
function cvDao(ds, m) {
  ds = (ds || []).slice();
  var i = ds.indexOf(m);
  if (i >= 0) ds.splice(i, 1); else ds.push(m);
  return ds;
}
/* THUẦN: tách chữ dán vào thành từng việc (mỗi dòng một việc, bỏ dòng trống, bỏ gạch đầu dòng). */
function cvTachViec(chu) {
  return String(chu || '').split(/\n+/).map(function (x) { return x.replace(/^\s*[-*•+\d.)]+\s*/, '').trim(); }).filter(function (x) { return x; });
}
var CV_RE_GIO = /^([01]?\d|2[0-3]):([0-5]\d)$/;
async function cvQBam(e) {
  var q = cvQ, kq = cvCKq || {}, chon = kq.chon || {}, t;
  if ((t = e.target.closest('[data-cvvten]'))) {
    var i = +t.getAttribute('data-cvvten');
    var ten = await hoiChu('Sửa tên việc', '', q.viec[i].ten, { bat_buoc: 1 });
    if (ten) { q.viec[i].ten = ten; cvQVe(); }
    return;
  }
  if ((t = e.target.closest('[data-cvvbc]'))) {
    var j = +t.getAttribute('data-cvvbc');
    var bc = await hoiChon('Bằng chứng khi xong', q.viec[j].ten, [
      { k: '-', nhan: 'Không cần', mo_ta: 'Bấm Đã xong là được' },
      { k: 'anh', nhan: '📷 Ảnh', mo_ta: 'Phải chụp một ảnh khi xong' },
      { k: 'video', nhan: '▶ Video', mo_ta: 'Quay tối đa 30 giây; không quay được thì chụp ảnh' }], q.viec[j].bang_chung || '-');
    if (bc !== null) { q.viec[j].bang_chung = bc === '-' ? '' : bc; cvQVe(); }
    return;
  }
  if ((t = e.target.closest('[data-cvvxoa]'))) { q.viec.splice(+t.getAttribute('data-cvvxoa'), 1); cvQVe(); return; }
  if (e.target.closest('[data-cvvthem]')) {
    var chu = await hoiChu('Thêm việc', 'Mỗi dòng một việc. Dán cả danh sách cũng được.', '', { nhieu_dong: 1, bat_buoc: 1, nut: 'Thêm' });
    if (!chu) return;
    cvTachViec(chu).forEach(function (x) { q.viec.push({ ma: '', ten: x.slice(0, 100), bang_chung: '' }); });
    cvQVe(); return;
  }
  if ((t = e.target.closest('[data-cvqdt]'))) { var dt = t.getAttribute('data-cvqdt'); if (dt !== q.doi_tuong) { q.doi_tuong = dt; q.gia_tri = []; if (dt === 'nhan_vien') q.cach = 'rieng'; } cvQVe(); return; }
  if (e.target.closest('[data-cvqgt]')) {
    var ds = (chon[q.doi_tuong] || []).map(function (x) { return { k: x.ma, nhan: x.ten, mo_ta: x.phu || '' }; });
    if (!ds.length) { toast('Chưa có ' + CV_DT_TEN[q.doi_tuong].toLowerCase() + ' nào để chọn.', 4000); return; }
    var gt = await hoiChonNhieu('Giao cho ' + CV_DT_TEN[q.doi_tuong].toLowerCase(), 'Chọn một hay nhiều.', ds, q.gia_tri, 'Chọn');
    if (gt) { q.gia_tri = gt; cvQVe(); }
    return;
  }
  if ((t = e.target.closest('[data-cvqcach]'))) { q.cach = t.getAttribute('data-cvqcach'); cvQVe(); return; }
  if ((t = e.target.closest('[data-cvqdiem]'))) { var d = t.getAttribute('data-cvqdiem'); q.diem = d ? cvDao(q.diem, d) : []; cvQVe(); return; }
  if ((t = e.target.closest('[data-cvqlap]'))) { q.lap = t.getAttribute('data-cvqlap'); if (q.lap === 'mot_lan' && !q.ngay) q.ngay = kq.hom_nay; cvQVe(); return; }
  if ((t = e.target.closest('[data-cvqthu]'))) { q.thu = cvDao(q.thu, +t.getAttribute('data-cvqthu')).sort(); cvQVe(); return; }
  if (e.target.closest('[data-cvqngay]')) { var ng = await hoiNgay(q.ngay || kq.hom_nay, 'Ngày giao việc'); if (ng) { q.ngay = ng; cvQVe(); } return; }
  if ((t = e.target.closest('[data-cvqgio]'))) {
    var kg = t.getAttribute('data-cvqgio');
    var g = await hoiChu(kg === 'tu' ? 'Phải xong từ' : 'Phải xong trước', 'Giờ dạng 21:45.', q[kg] || '', { kieu: 'text', goi_y: '21:45', bat_buoc: 1, kiem: function (x) { return CV_RE_GIO.test(x) ? '' : 'Viết giờ dạng 21:45.'; } });
    if (g) { var m = g.match(CV_RE_GIO); q[kg] = ('0' + m[1]).slice(-2) + ':' + m[2]; cvQVe(); }
    return;
  }
  if (e.target.closest('[data-cvqbogio]')) { q.tu = ''; q.den = ''; cvQVe(); return; }
  if ((t = e.target.closest('[data-cvqnac]'))) { var nac = +t.getAttribute('data-cvqnac'); q.hoat_dong = nac ? 1 : 0; if (nac) q.chan_ra = nac === 2 ? 1 : 0; cvQVe(); return; }
  if ((t = e.target.closest('[data-cvqct]'))) { var kc = t.getAttribute('data-cvqct'); q[kc] = +q[kc] ? 0 : 1; cvQVe(); return; }
  if ((t = e.target.closest('[data-cvqtien]'))) { var kt = t.getAttribute('data-cvqtien'); var n = await hoiSo('Tiền vi phạm', 'Trừ vào thưởng hoặc KPI, không trừ lương. Tối đa 10.000.000 đ.', q[kt]); if (n !== null) { q[kt] = n; cvQVe(); } return; }
  if ((t = e.target.closest('[data-cvqnhac]'))) { q.nhac_phut = +t.getAttribute('data-cvqnhac'); cvQVe(); return; }
  if (e.target.closest('[data-cvqmau]')) { await cvQMau(); return; }
  if (e.target.closest('[data-cvqxoa]')) {
    if (!(await hoiCo('Xoá cấu hình', 'Xoá ' + (q.ten || 'cấu hình này') + '? Việc chưa làm từ hôm nay thôi giao; việc đã làm giữ làm lịch sử.', 'Xoá', true))) return;
    var con = ((kq.cv || {}).quy_tac || []).filter(function (x) { return x.ma !== q.ma; });
    if (await cvLuuKhoi({ quy_tac: con })) { cvQ = null; back(); }
    return;
  }
  if (e.target.closest('[data-cvqluu]')) {
    if (!String(q.ten || '').trim()) { toast('Đặt tên cho cấu hình.', 3500); return; }
    if (!(q.viec || []).length) { toast('Thêm ít nhất một việc.', 3500); return; }
    if (!(q.gia_tri || []).length) { toast('Chọn ' + CV_DT_TEN[q.doi_tuong].toLowerCase() + ' để giao.', 3500); return; }
    var ds2 = ((kq.cv || {}).quy_tac || []).slice(), vt = -1;
    ds2.forEach(function (x, i2) { if (q.ma && x.ma === q.ma) vt = i2; });
    if (vt >= 0) ds2[vt] = q; else ds2.push(q);
    if (await cvLuuKhoi({ quy_tac: ds2 })) { cvQ = null; back(); }
  }
}
/* Mẫu công việc trong form: dùng một mẫu (thêm các việc của mẫu) hoặc lưu danh sách việc thành mẫu. */
async function cvQMau() {
  var q = cvQ, mau = (((cvCKq || {}).cv || {}).mau || []);
  var lc = mau.map(function (m, i) { return { k: 'd' + i, nhan: 'Dùng mẫu ' + m.ten, mo_ta: (m.viec || []).length + ' việc: ' + cvTomTen((m.viec || []).map(function (v) { return v.ten; })) }; });
  if ((q.viec || []).length) lc.push({ k: 'luu', nhan: 'Lưu danh sách việc thành mẫu', mo_ta: (q.viec || []).length + ' việc đang có trong cấu hình này' });
  if (!lc.length) { toast('Chưa có mẫu nào. Thêm việc rồi bấm lại để lưu thành mẫu.', 4500); return; }
  var c = await hoiChon('Mẫu công việc', 'Mẫu là bộ việc hay dùng: mở cửa, đóng cửa, vệ sinh tuần.', lc);
  if (!c) return;
  if (c === 'luu') {
    var ten = await hoiChu('Tên mẫu', 'Ví dụ: Đóng cửa ca tối', q.ten || '', { bat_buoc: 1 });
    if (!ten) return;
    var ds = mau.slice();
    ds.push({ ma: '', ten: ten, viec: (q.viec || []).map(function (v) { return { ma: '', ten: v.ten, bang_chung: v.bang_chung || '' }; }) });
    if (await cvLuuKhoi({ mau: ds })) cvQVe();
    return;
  }
  var m = mau[+c.slice(1)];
  if (!m) return;
  var co = {};
  (q.viec || []).forEach(function (v) { co[nsgBoDau(v.ten)] = 1; });
  (m.viec || []).forEach(function (v) { if (!co[nsgBoDau(v.ten)]) q.viec.push({ ma: '', ten: v.ten, bang_chung: v.bang_chung || '' }); });
  if (!q.ten) q.ten = m.ten;
  cvQVe();
}

/* ==================== v794 Biến động nhân sự ====================
Anh Việt chốt 11/12/2026: Phòng Nhân sự bên ngoài không thao tác trên app nữa. Quản lý đề xuất
báo nghỉ việc, đổi lương, phụ cấp, cấp quản lý, loại nhân viên, bộ phận, địa điểm; Kế toán hoặc
giám đốc duyệt; máy áp vào đúng ngày hiệu lực và đưa vào tệp tính lương. Máy chủ: bien_dong_ns.py.
Danh sách: ba hàng chip (trạng thái có đếm, loại phiếu, khoảng ngày theo ngày hiệu lực), ô tìm,
chip trạng thái trên từng dòng. Màn đề xuất có bản nháp tự lưu (48-ban-soan-do.js). */

var BNS_TT = [{ k: '', t: 'Tất cả' }, { k: 'Chờ duyệt', t: 'Chờ duyệt' }, { k: 'Đã duyệt', t: 'Đã duyệt' }, { k: 'Đã áp dụng', t: 'Đã áp dụng' },
  { k: 'Từ chối', t: 'Từ chối' }, { k: 'Đã huỷ', t: 'Đã huỷ' }];
var BNS_LOAI = [{ k: '', t: 'Mọi loại' }, { k: 'Nghỉ việc', t: 'Nghỉ việc' }, { k: 'Thay đổi', t: 'Thay đổi' }, { k: 'Phiếu phạt', t: 'Phiếu phạt' }, { k: 'Phiếu thưởng', t: 'Phiếu thưởng' }];
var BNS_KY = [{ k: '', t: 'Mọi lúc' }, { k: 'thang', t: 'Tháng này' }, { k: 'truoc', t: 'Tháng trước' }, { k: 'sap', t: 'Sắp tới' }];
var bdS = { tt: 'Chờ duyệt', loai: '', ky: '', tim: '' };
var bdKq = null, bdTay = null, bdKhoiPhuc = null;

/* THUẦN: nhóm khoảng ngày của ngày hiệu lực so với hôm nay (yyyy-mm-dd). */
function bdKy(ngay, homNay) {
  if (!ngay) return '';
  if (homNay && ngay > homNay) return 'sap';
  var t = String(homNay || '').slice(0, 7), y = +t.slice(0, 4), m = +t.slice(5, 7);
  if (String(ngay).slice(0, 7) === t) return 'thang';
  m -= 1; if (m < 1) { m = 12; y -= 1; }
  return String(ngay).slice(0, 7) === y + '-' + (m < 10 ? '0' : '') + m ? 'truoc' : 'cu';
}
/* THUẦN: lọc theo ba hàng chip và ô tìm. bo: bỏ qua một hàng để đếm số trên chip hàng đó. */
function bdLoc(dong, loc, homNay, bo) {
  loc = loc || {};
  return (dong || []).filter(function (r) {
    if (bo !== 'tt' && !locKhop(loc.tt, r.tt)) return false;
    if (bo !== 'loai' && !locKhop(loc.loai, r.loai)) return false;
    if (bo !== 'ky' && loc.ky && bdKy(r.ngay, homNay) !== loc.ky) return false;
    if (loc.tim && !vgbKhop([r.ho_ten, r.ten_bo_phan, r.noi_dung, r.ly_do], loc.tim)) return false;
    return true;
  });
}
/* THUẦN: dữ liệu gửi lên khi đề xuất (chỉ ô của đúng loại phiếu, ô trống không gửi). */
function bdGoi(st) {
  var o = { ngay_hieu_luc: st.ngay_hieu_luc || '', ly_do: st.ly_do || '' };
  if (st.loai === 'Nghỉ việc') { if (st.ngay_bao) o.ngay_bao = st.ngay_bao; return o; }
  ['cach_luong', 'luong', 'ten_phu_cap', 'phu_cap', 'chuc_vu', 'loai_nv', 'bo_phan', 'chi_nhanh'].forEach(function (k) {
    if (st[k] != null && String(st[k]).trim() !== '') o[k] = st[k];
  });
  return o;
}

async function scrBienDong() {
  frame('Biến động nhân sự', ccCho('Đang tải phiếu...'));
  try { bdKq = await api('vagabond.bien_dong_ns.ds', {}); }
  catch (e) { var k0 = frame('Biến động nhân sự', ccLoi(errMsg(e), 'data-bdthu="1"')); k0.onclick = function (ev) { if (ev.target.closest('[data-bdthu]')) go(scrBienDong, true); }; return; }
  bdVe(); ppGoiY();
}
function bdVe() {
  var kq = bdKq || {}, s = bdS, dong = kq.dong || [], hn = kq.hom_nay || '';
  var dT = bdLoc(dong, s, hn, 'tt'), dL = bdLoc(dong, s, hn, 'loai'), dK = bdLoc(dong, s, hn, 'ky');
  var hT = BNS_TT.map(function (x) { return ccNutChip('data-bdtt="' + h(x.k) + '"', x.t, x.k ? dT.filter(function (r) { return r.tt === x.k; }).length : dT.length, s.tt === x.k, x.k === 'Từ chối' ? '#b42318' : '#0d9488'); }).join('');
  /* v1418 (anh Việt 02/01/2027): phiếu thưởng nằm ở đây, máy chủ chỉ trả cho kế toán trưởng và giám đốc. */
  var hL = BNS_LOAI.filter(function (x) { return x.k !== 'Phiếu thưởng' || +kq.thuong; }).map(function (x) { return ccNutChip('data-bdloai="' + h(x.k) + '"', x.t, x.k ? dL.filter(function (r) { return r.loai === x.k; }).length : dL.length, s.loai === x.k, '#4338ca'); }).join('');
  var hK = BNS_KY.map(function (x) { return ccNutChip('data-bdky="' + x.k + '"', x.t, x.k ? dK.filter(function (r) { return bdKy(r.ngay, hn) === x.k; }).length : dK.length, s.ky === x.k, '#075985'); }).join('');
  var html = '<div class="card" style="padding:12px;display:flex;flex-direction:column;gap:9px">' + locGon([
      { ten: 'Trạng thái', tap: s.tt || '', html: ccHang(hT) },
      { ten: 'Loại phiếu', tap: s.loai || '', html: ccHang(hL) },
      { ten: 'Ngày', ngay: 1, html: ccHang(hK) }]) + '</div>' +
    '<div id="bd_goiy">' + ppGoiYHtml(ppGy, ppGyCau) + '</div>' +
    '<div style="margin:0 12px 8px"><input class="nt" id="bd_tim" type="search" style="height:46px" placeholder="Tìm theo tên, bộ phận, nội dung" value="' + h(s.tim || '') + '" aria-label="Tìm phiếu"></div>';
  var ds = bdLoc(dong, s, hn, '');
  html += !dong.length ? '<div class="emp"><div class="e1">🗂️</div><div>Chưa có phiếu nào. Bấm Đề xuất mới, hoặc chạm một người ở ô Nhân viên.</div></div>' :
    (!ds.length ? '<div class="emp"><div class="e1">🔎</div><div>Không có phiếu khớp bộ lọc.</div></div>' :
      '<div class="card" style="padding:0 16px">' + ds.map(function (r, i) {
        var phu = [r.ten_bo_phan, (r.loai === 'Nghỉ việc' ? 'làm cuối ' : r.loai === 'Phiếu phạt' || r.loai === 'Phiếu thưởng' ? 'ngày ' : 'từ ') + obDmy(r.ngay), r.tien ? money(r.tien) + ' đ' : '', r.loai === 'Nghỉ việc' ? r.ly_do : r.noi_dung].filter(Boolean).join(' · ');
        return '<div role="button" tabindex="0" data-phim="1" data-bdmo="' + h(r.ma) + '" style="display:flex;flex-direction:row;align-items:center;gap:10px;min-height:64px;padding:10px 0;cursor:pointer;' + (i ? 'border-top:1px solid #f2f4f7;' : '') + '">' +
          '<div style="flex:1;min-width:0"><div style="font-size:15px;font-weight:700">' + h(r.ho_ten) + ' · ' + h(r.loai) + '</div>' +
          '<div style="font-size:13px;color:var(--ui-text-2,#475467);overflow-wrap:anywhere">' + h(phu) + '</div>' +
          (r.y_kien ? '<div style="font-size:13px;color:#b54708;margin-top:2px;overflow-wrap:anywhere">Nhân viên: ' + h(r.y_kien) + '</div>' : '') +
          (r.ap_ghi ? '<div style="font-size:13px;color:' + (r.tt === 'Đã duyệt' ? '#b42318' : '#067647') + ';margin-top:2px">' + h(r.ap_ghi) + '</div>' : '') +
          ((r.tai_san || []).length ? '<div data-bdts="1" style="font-size:13px;color:#b54708;margin-top:2px;overflow-wrap:anywhere">' + h(bdTaiSanCau(r.tai_san)) + '</div>' : '') + '</div>' + ccChip(r.nhan_tt || r.tt, r.mau) + '</div>';
      }).join('') + '</div>');
  var k = frame('Biến động nhân sự', html + '<div style="height:20px"></div>', kq.ghi === 0 ? {} : { footer: '<button type="button" class="btn" data-bdmoi="1" style="min-height:48px">+ Đề xuất mới</button>' });
  var o = k.querySelector('#bd_tim');
  if (o) o.oninput = function () { bdS.tim = o.value; bdVe(); };
  ccGanBam(k, bdBam);
}
async function bdBam(e) {
  var t;
  if ((t = e.target.closest('[data-bdtt]'))) { bdS.tt = t.getAttribute('data-bdtt'); bdVe(); return; }
  if ((t = e.target.closest('[data-bdloai]'))) { bdS.loai = t.getAttribute('data-bdloai'); bdVe(); return; }
  if ((t = e.target.closest('[data-bdky]'))) { bdS.ky = t.getAttribute('data-bdky'); bdVe(); return; }
  if ((t = e.target.closest('[data-bdmo]'))) { var r = ((bdKq || {}).dong || []).filter(function (x) { return x.ma === t.getAttribute('data-bdmo'); })[0]; if (r && r.loai === 'Phiếu thưởng') return go(function () { return ttnbCt(r.ma, false, true); }); if (r) (r.loai === 'Phiếu phạt' ? ppMo : bdMo)(r); return; }
  if (e.target.closest('[data-ppgoiy]')) { ppChonGoiY(); return; }
  if (e.target.closest('[data-bdmoi]')) {
    var ng;
    try { ng = (await api('vagabond.bien_dong_ns.nguoi_chon', {})).nguoi || []; } catch (er) { toast(errMsg(er), 5000); return; }
    if (!ng.length) { toast('Chưa có người đang làm nào trong phạm vi bạn quản lý.', 4000); return; }
    sheet('Đề xuất cho ai', ng.map(function (n) { return { value: n.ma, label: n.ho_ten, phu: [n.bo_phan, n.chuc_vu, n.chi_nhanh].filter(Boolean).join(' · ') }; }), '', function (it) {
      var nv = ng.filter(function (n) { return n.ma === it.value; })[0];
      sheet('Loại phiếu', (+(bdKq || {}).thuong ? [{ value: 'thuong', label: 'Phiếu thưởng', phu: 'Giám đốc duyệt, tiền cộng vào kỳ lương', icon: '🎁' }] : []).concat([
        { value: 'phat', label: 'Phiếu phạt', phu: 'Ghi lỗi để đánh giá, không trừ tiền, không trừ phép', icon: '⚠️' }, { value: 'Nghỉ việc', label: 'Báo nghỉ việc', phu: 'Ngày làm cuối, lý do, ngày nhân viên báo', icon: '📝' },
        { value: 'Thay đổi', label: 'Đổi lương, cấp quản lý', phu: 'Lương, phụ cấp, cấp quản lý, loại nhân viên, bộ phận, địa điểm', icon: '🔁' }]), '', function (l) {
        if (l.value === 'phat') return go(function () { return scrPpTao({ ho_so: it.value, ho_ten: it.label }); });
        if (l.value === 'thuong') return ppThuong(nv);
        bdMoPhieu(it.value, it.label, l.value);
      });
    }, true);
  }
}
/* v889: câu tài sản còn giữ trên dòng phiếu nghỉ việc. THUẦN. Không giữ lương, giấy tờ để ép trả. */
function bdTaiSanCau(ds) {
  var ten = (ds || []).map(function (x) { return x.ten_may; });
  if (!ten.length) return '';
  return 'Còn giữ ' + ten.length + ' tài sản: ' + ten.slice(0, 3).join(', ') + (ten.length > 3 ? ' và ' + (ten.length - 3) + ' món khác' : '') + '. Kho thu về trước ngày làm cuối.';
}
function bdMo(r) {
  var viec = [];
  if (+r.duyet_duoc) {
    viec.push({ value: 'duyet', label: 'Duyệt', phu: r.den_han ? 'Đã tới ngày hiệu lực: áp ngay khi duyệt' : 'Máy áp vào ngày ' + obDmy(r.ngay), icon: '✅' });
    viec.push({ value: 'tu_choi', label: 'Từ chối', phu: 'Ghi lý do, người đề xuất thấy trên phiếu', icon: '⛔' });
  }
  if (+r.huy_duoc) viec.push({ value: 'huy', label: 'Huỷ phiếu', phu: 'Phiếu chưa áp dụng thì huỷ được', icon: '🗑️' });
  var chiTiet = [r.loai === 'Nghỉ việc' ? 'Ngày làm cuối ' + obDmy(r.ngay) : 'Hiệu lực từ ' + obDmy(r.ngay),
    r.noi_dung, r.ly_do ? 'Lý do: ' + r.ly_do : '', r.bao_truoc ? r.bao_truoc[0] : '', 'Đề xuất: ' + r.nguoi_de_xuat + ' lúc ' + r.luc,
    r.nguoi_duyet ? 'Duyệt: ' + r.nguoi_duyet : '', r.ly_do_tu_choi ? 'Từ chối: ' + r.ly_do_tu_choi : '', r.ap_ghi].filter(Boolean);
  viec.unshift({ value: '', label: r.ho_ten + ' · ' + r.tt, phu: chiTiet.join(' · '), icon: '📄' });
  /* v889: tài sản còn giữ hoặc chờ nhận: bấm mở chi tiết máy để Kho bấm Thu về Kho. */
  (r.tai_san || []).forEach(function (x) {
    viec.push({ value: 'ts:' + x.may, label: x.ten_may, phu: (x.tt === 'Chờ nhận' ? 'Chưa bấm nhận' : 'Đang giữ') + ': Kho thu về trước ngày làm cuối', icon: '📷' });
  });
  sheet(r.loai + ' · ' + r.ho_ten, viec, '', async function (it) {
    if (!it.value) return;
    if (it.value.indexOf('ts:') === 0) return tbiMo(it.value.slice(3));
    var ly = '';
    if (it.value === 'tu_choi') { ly = await hoiChu('Từ chối phiếu', 'Lý do từ chối', '', {}); if (ly == null) return; if (!String(ly).trim()) { toast('Ghi lý do từ chối.', 3000); return; } }
    else if (!await hoiCo(it.value === 'duyet' ? 'Duyệt phiếu ' + r.loai.toLowerCase() + ' của ' + r.ho_ten + '?' : 'Huỷ phiếu này?',
      it.value === 'duyet' ? (r.loai === 'Nghỉ việc' ? 'Hết ngày làm cuối, hồ sơ Nhân viên thành Đã nghỉ, tài khoản app tắt và ca sau ngày đó bị bỏ. Huỷ phiếu trước ngày đó thì lịch giữ nguyên.' : 'Thay đổi ghi vào hồ sơ từ ngày hiệu lực và vào tệp tính lương.') : 'Phiếu chuyển Đã huỷ, không áp dụng.',
      it.value === 'duyet' ? 'Duyệt' : 'Huỷ phiếu', it.value === 'huy')) return;
    try {
      var kq = await api('vagabond.bien_dong_ns.xu_ly', { ma: r.ma, viec: it.value, ly_do: ly, ban_luu: r.ban_luu });
      toast('Đã ' + (it.value === 'duyet' ? 'duyệt' : (it.value === 'tu_choi' ? 'từ chối' : 'huỷ')) + '.' + (kq.ghi ? ' ' + kq.ghi : ''), 4500);
      go(scrBienDong, true);
    } catch (er) { toast(errMsg(er), 5000); }
  });
}

function bdMoPhieu(hoSo, hoTen, loai) { go(function () { return scrBdTao(hoSo, hoTen, loai); }); }
async function scrBdTao(hoSo, hoTen, loai) {
  var nhap = bdKhoiPhuc; bdKhoiPhuc = null;
  if (nhap && nhap.ho_so === hoSo && nhap.loai === loai) bdTay = nhap;
  else if (!bdTay || bdTay.ho_so !== hoSo || bdTay.loai !== loai) bdTay = { ho_so: hoSo, ho_ten: hoTen, loai: loai, ngay_hieu_luc: '', ngay_bao: '', ly_do: '' };
  frame(loai === 'Nghỉ việc' ? 'Báo nghỉ việc' : 'Đổi lương, cấp quản lý', ccCho('Đang đọc thông tin hiện tại...'));
  try { bdTay._cu = await api('vagabond.bien_dong_ns.cu_cua', { ho_so: hoSo }); }
  catch (e) { var k0 = frame('Biến động nhân sự', ccLoi(errMsg(e), 'data-bdtl="1"')); k0.onclick = function (ev) { if (ev.target.closest('[data-bdtl]')) go(function () { return scrBdTao(hoSo, hoTen, loai); }, true); }; return; }
  bdTaoVe();
}
function bdTaoVe() {
  var st = bdTay, x = st._cu || {}, cu = x.cu || {}, chon = x.chon || {};
  var nghi = st.loai === 'Nghỉ việc';
  var nhan = function (t, phu) { return '<div style="font-size:14px;font-weight:700;color:var(--ui-ink,#101828);margin-top:12px">' + t + '</div>' + (phu ? '<div style="font-size:13px;color:var(--ui-text-2,#475467);margin:2px 0 4px">' + phu + '</div>' : ''); };
  var o = function (k, kieu, gt, them) { return '<input class="nt" data-bdo="' + k + '" ' + (kieu || '') + ' value="' + h(gt == null ? '' : gt) + '" style="height:46px;margin-top:4px"' + (them || '') + '>'; };
  var the = function (k, ten, gt, phu) {
    return '<div role="button" tabindex="0" data-phim="1" data-bdchon="' + k + '" style="display:flex;flex-direction:row;align-items:center;gap:10px;min-height:52px;margin-top:4px;padding:8px 12px;border:1px solid #e4e7ec;border-radius:12px;cursor:pointer;background:#fff">' +
      '<div style="flex:1;min-width:0"><div style="font-size:15px;font-weight:700">' + h(gt || 'Giữ như cũ') + '</div><div style="font-size:13px;color:var(--ui-text-2,#475467)">' + h(phu) + '</div></div><span aria-hidden="true">›</span></div>';
  };
  var chipHang = function (k, ds, gt) { return ccHang(ds.map(function (v) { return ccNutChip('data-bdchip="' + k + '" data-gt="' + h(v) + '"', v, null, gt === v, '#0d9488'); }).join('')); };
  var mo = x.dang_mo ? '<div class="card" style="padding:12px 16px;font-size:13px;color:#b54708">Người này đang có phiếu ' + h(x.dang_mo.loai) + ' ' + h(x.dang_mo.trang_thai) + '. Duyệt hoặc huỷ phiếu đó trước khi đề xuất phiếu mới.</div>' : '';
  var html = mo + '<div class="card" style="padding:4px 16px 16px"><div style="font-size:16px;font-weight:700;margin-top:10px">' + h(st.ho_ten) + '</div>' +
    '<div style="font-size:13px;color:var(--ui-text-2,#475467)">' + h([cu.chuc_vu, cu.loai_nv, cu.chi_nhanh].filter(Boolean).join(' · ')) + '</div>';
  if (nghi) {
    html += nhan('Ngày làm việc cuối', 'Hết ngày này hồ sơ Nhân viên thành Đã nghỉ, tài khoản app tắt từ hôm sau. Ca sau ngày này bị bỏ.') + o('ngay_hieu_luc', 'type="date"', st.ngay_hieu_luc) +
      nhan('Ngày nhân viên báo nghỉ', 'Để tính số ngày báo trước (Điều 35 Bộ luật Lao động). Không trừ lương.') + o('ngay_bao', 'type="date"', st.ngay_bao) +
      nhan('Lý do nghỉ') + '<textarea class="nt" data-bdo="ly_do" rows="3" style="margin-top:4px;min-height:88px">' + h(st.ly_do || '') + '</textarea>';
  } else {
    var luong = cu.luong ? (cu.cach_luong === 'Theo giờ' ? money(cu.luong) + ' đ/giờ' : money(cu.luong) + ' đ/tháng') : 'chưa có trên app';
    html += nhan('Ngày bắt đầu áp dụng') + o('ngay_hieu_luc', 'type="date"', st.ngay_hieu_luc) +
      nhan('Cách tính lương', 'Hiện tại: ' + (cu.cach_luong || 'chưa có')) + chipHang('cach_luong', ['Theo tháng', 'Theo giờ'], st.cach_luong || '') +
      nhan('Lương mới (đồng)', 'Hiện tại: ' + luong + '. Để trống nếu giữ nguyên.') + o('luong', 'data-oso="tien" inputmode="numeric"', st.luong) +
      nhan('Tên phụ cấp', 'Hiện tại: ' + (cu.ten_phu_cap || 'không có')) + o('ten_phu_cap', '', st.ten_phu_cap) +
      nhan('Phụ cấp (đồng/tháng)', 'Hiện tại: ' + (cu.phu_cap ? money(cu.phu_cap) + ' đ' : 'không có')) + o('phu_cap', 'data-oso="tien" inputmode="numeric"', st.phu_cap) +
      nhan('Cấp quản lý', 'Chọn cấp quản lý khác Nhân viên thì tự cấp thêm quyền như màn Mời nhân viên') + chipHang('chuc_vu', Object.keys(chon.chuc_vu || {}), st.chuc_vu || '') +
      nhan('Loại nhân viên') + chipHang('loai_nv', Object.keys(chon.loai_nv || {}), st.loai_nv || '') +
      nhan('Bộ phận') + the('bo_phan', 'Bộ phận', st.bo_phan ? (chon.bo_phan || {})[st.bo_phan] || st.bo_phan : '', 'Hiện tại: ' + ((chon.bo_phan || {})[cu.bo_phan] || cu.bo_phan || 'chưa có')) +
      nhan('Địa điểm làm việc') + the('chi_nhanh', 'Địa điểm', st.chi_nhanh, 'Hiện tại: ' + (cu.chi_nhanh || 'chưa có')) +
      nhan('Lý do thay đổi') + '<textarea class="nt" data-bdo="ly_do" rows="3" style="margin-top:4px;min-height:88px">' + h(st.ly_do || '') + '</textarea>';
  }
  html += '</div>';
  var k = frame(nghi ? 'Báo nghỉ việc' : 'Đổi lương, cấp quản lý', html + '<div style="height:20px"></div>',
    { footer: '<button type="button" class="btn" data-bdgui="1" style="min-height:48px"' + (x.dang_mo ? ' disabled' : '') + '>Gửi Kế toán duyệt</button>' });
  Array.prototype.forEach.call(k.querySelectorAll('[data-bdo]'), function (i) { i.oninput = i.onchange = function () { bdTay[i.getAttribute('data-bdo')] = i.value; }; });
  ccGanBam(k, bdTaoBam);
}
async function bdTaoBam(e) {
  var t, st = bdTay, chon = ((st._cu || {}).chon) || {};
  if ((t = e.target.closest('[data-bdchip]'))) { var kk = t.getAttribute('data-bdchip'), v = t.getAttribute('data-gt'); st[kk] = st[kk] === v ? '' : v; bdTaoVe(); return; }
  if ((t = e.target.closest('[data-bdchon]'))) {
    var o = t.getAttribute('data-bdchon'), ds = chon[o] || {};
    var muc = [{ value: '', label: 'Giữ như cũ', phu: 'Không đổi ô này' }].concat(Object.keys(ds).map(function (m) { return { value: m, label: ds[m], phu: ds[m] !== m ? m : '' }; }));
    sheet(o === 'bo_phan' ? 'Bộ phận mới' : 'Địa điểm mới', muc, st[o] || '', function (it) { st[o] = it.value; bdTaoVe(); }, muc.length > 7);
    return;
  }
  if (e.target.closest('[data-bdgui]')) {
    if (!st.ngay_hieu_luc) { toast(st.loai === 'Nghỉ việc' ? 'Chọn ngày làm việc cuối.' : 'Chọn ngày bắt đầu áp dụng.', 3000); return; }
    try {
      await api('vagabond.bien_dong_ns.tao', { ho_so: st.ho_so, loai: st.loai, du_lieu: JSON.stringify(bdGoi(st)) });
      bdTay = null; toast('Đã gửi Kế toán duyệt.', 3500); bdS.tt = 'Chờ duyệt'; go(scrBienDong, true);
    } catch (er) { toast(errMsg(er), 5000); }
  }
}

/* ==================== v1273 Phiếu phạt, lối Phiếu thưởng ====================
Anh Việt chọn 30/12/2026: phiếu phạt "Chỉ ghi lỗi, không tính tiền". Lưu lỗi để đánh giá, xét thưởng Tết.
Phiếu thưởng dùng đúng form Thưởng nhân viên (dncVeThuong), không có form thứ hai. Máy chủ: phieu_phat_ns.py. */
var ppTay = null, ppKhoiPhuc = null, ppDm = null, ppGy = [], ppGyCau = '';

/* Thẻ gợi ý từ chấm công. Đọc sau khi danh sách đã hiện, chỉ thay đúng khung của thẻ để không mất chữ đang gõ. */
async function ppGoiY() {
  if ((bdKq || {}).ghi === 0) { ppGy = []; return; }
  try { var g = await api('vagabond.phieu_phat_ns.goi_y', {}); ppGy = g.dong || []; ppGyCau = g.cau || ''; } catch (e) { ppGy = []; }
  var o = document.getElementById('bd_goiy');
  if (o) o.innerHTML = ppGoiYHtml(ppGy, ppGyCau);
}
function ppGoiYHtml(ds, cau) {
  if (!ds || !ds.length) return '';
  return '<div class="card" role="button" tabindex="0" data-phim="1" data-ppgoiy="1" style="padding:12px 16px;display:flex;flex-direction:row;align-items:center;gap:12px;min-height:56px;cursor:pointer">' +
    '<div style="flex:1;min-width:0"><div style="font-size:15px;font-weight:700">' + ds.length + ' lỗi giờ giấc chưa lập phiếu</div>' +
    '<div style="font-size:13px;color:var(--ui-text-2,#475467);line-height:1.5">' + h(cau || '') + '</div></div><span aria-hidden="true" style="color:var(--ui-text-3,#98a2b3);font-size:20px">›</span></div>';
}
function ppChonGoiY() {
  sheet('Lỗi giờ giấc chưa lập phiếu', ppGy.map(function (x, i) {
    return { value: String(i), label: x.ho_ten + ' · ' + x.loi, phu: [obDmy(x.ngay), x.ten_bo_phan, x.mo_ta].filter(Boolean).join(' · ') };
  }), '', function (it) { var x = ppGy[+it.value]; if (x) go(function () { return scrPpTao(x); }); }, true);
}
/* Phiếu thưởng: mở form Thưởng nhân viên (dncVeThuong), chọn sẵn người và ngày hôm nay. */
async function ppThuong(nv) {
  if (!nv) return;
  var ngay = (bdKq || {}).hom_nay || today(), da = [];
  busy(true);
  try { ((await api('vagabond.ttnb_thuong.nguoi_lam', { ngay: ngay })).ds || []).forEach(function (x) { if (x.nv === nv.nhan_vien) da = x.da_thuong || []; }); }
  catch (e) { busy(false); toast(errMsg(e), 5000); return; }
  busy(false);
  dncForm = dncMoi();
  dncForm.loai_nghiep_vu = DNC_THUONG;
  dncForm.ngay_su_kien = ngay;
  dncForm.nguoi = [{ nv: nv.nhan_vien, ten: nv.ho_ten, bo_phan: nv.bo_phan, da_thuong: da, so_tien: '' }];
  go(scrDeNghiChi);
}

/* ---- v1329 (anh Việt 31/12/2026: "phải có nút để cài đặt chứ mỗi lần mà đổi phiếu hay thêm phiếu phải deploy à") ---- */
var ppCai = null;
/* Màn con của scrNsCdGom: sửa danh sách lỗi và mức gợi ý của phiếu phạt. */
async function scrPpCai() {
  var td = 'Cài đặt phiếu phạt', conMan = vgbManNay(scrPpCai), kq;
  frame(td, ccCho('Đang đọc cài đặt...'));
  try { kq = await api('vagabond.phieu_phat_ns.cai_dat_xem', {}); if (!conMan()) return; }
  catch (e) { if (!conMan()) return; var k0 = frame(td, ccLoi(errMsg(e), 'data-pctl="1"')); k0.onclick = function (ev) { if (ev.target.closest('[data-pctl]')) go(scrPpCai, true); }; return; }
  ppCai = { cd: kq.cd, ban: kq.ban, mo: -1 };
  ppCaiVe();
}
function ppCaiO(ma, nhan, gt, them) {
  return '<label for="' + ma + '" style="display:block;font-size:14px;font-weight:700;color:var(--ui-ink,#101828);margin:10px 0 4px">' + nhan + '</label><input class="nt" id="' + ma + '" ' + them + ' value="' + h(gt == null ? '' : gt) + '" style="height:46px">';
}
function ppCaiDong(x, i, mo) {
  return '<div style="border-top:1px solid #f2f4f7"><div role="button" tabindex="0" data-phim="1" data-pcmo="' + i + '" aria-expanded="' + mo + '" style="display:flex;flex-direction:row;align-items:center;gap:10px;min-height:56px;padding:8px 0;cursor:pointer">' +
    '<div style="flex:1;min-width:0"><div style="font-size:15px;font-weight:700">' + h(x.ten || 'Lỗi mới') + '</div>' + (x.mo ? '<div style="font-size:13px;color:var(--ui-text-2,#475467);line-height:1.4">' + h(x.mo) + '</div>' : '') + '</div>' +
    ccChip(+x.dung ? 'Đang dùng' : 'Tạm tắt', +x.dung ? 'g' : 'x') + '<span aria-hidden="true" style="font-size:18px;color:#475467' + (mo ? ';transform:rotate(90deg)' : '') + '">›</span></div>' +
    (mo ? '<div style="padding:0 0 12px">' + (+x.he_thong ? '<div style="font-size:13px;color:var(--ui-text-2,#475467);line-height:1.5">' + (x.ten === 'Lỗi khác' ? 'Lỗi này luôn có, để ghi việc chưa nằm trong danh sách.' : 'Hệ thống dùng tên này để gợi ý từ chấm công nên không đổi tên, không xoá. Không cần thì tắt.') + '</div>'
        : ppCaiO('pc_ten', 'Tên lỗi', x.ten, 'data-pco="ten" maxlength="60" placeholder="Ví dụ: Dùng điện thoại trong ca"')) +
      ppCaiO('pc_mo', 'Giải thích ngắn', x.mo, 'data-pco="mo" maxlength="140" placeholder="Quản lý đọc dòng này khi chọn lỗi"') +
      (x.ten === 'Lỗi khác' && +x.he_thong ? '' : '<div style="height:10px"></div>' + ccCongTac('data-pcdung="' + i + '"', x.dung, 'Đang dùng', 'Tắt thì lỗi không hiện khi lập phiếu. Phiếu đã lập giữ nguyên.')) +
      (+x.he_thong ? '' : '<button type="button" class="btn gh" data-pcxoa="' + i + '" style="margin:6px 0 0;width:auto;min-height:44px;padding:0 14px">Xoá lỗi này</button>') + '</div>' : '') + '</div>';
}
function ppCaiVe() {
  var s = ppCai, c = s.cd;
  var html = '<div class="card" style="padding:12px 16px 14px"><div style="font-size:16px;font-weight:700">Danh sách lỗi</div>' +
    '<div style="font-size:13px;color:var(--ui-text-2,#475467);line-height:1.5;margin:2px 0 8px">Chạm một lỗi để sửa. Lưu xong là quản lý chọn được ngay.</div>' +
    c.loi.map(function (x, i) { return ppCaiDong(x, i, s.mo === i); }).join('') +
    '<button type="button" class="btn gh" data-pcthem="1" style="margin:10px 0 0;width:100%;min-height:48px">+ Thêm lỗi</button></div>' +
    '<div class="card" style="padding:12px 16px 14px"><div style="font-size:16px;font-weight:700">Gợi ý từ chấm công</div>' +
    '<div style="font-size:13px;color:var(--ui-text-2,#475467);line-height:1.5;margin-top:2px">Đã trừ phút cho phép của ca và đơn đã duyệt. Ghi 0 thì trễ phút nào cũng gợi ý.</div>' +
    ppCaiO('pc_muon', 'Gợi ý khi đi muộn trên (phút)', c.muon_tu, 'data-pcs="muon_tu" data-oso="tien" inputmode="numeric"') +
    ppCaiO('pc_som', 'Gợi ý khi về sớm trên (phút)', c.som_tu, 'data-pcs="som_tu" data-oso="tien" inputmode="numeric"') + '<div style="height:12px"></div>' +
    ccCongTac('data-pcnghi="1"', c.goi_y_nghi, 'Gợi ý người có lịch mà không chấm công', 'Có thể do lịch ca chưa sửa. Quản lý xem lại lịch trước khi lập phiếu.') + '</div>' +
    '<div style="font-size:13px;color:var(--ui-text-2,#475467);margin:0 16px 12px;line-height:1.5">Phiếu phạt chỉ ghi lỗi, không trừ tiền, không trừ phép. Mỗi lần lưu ghi lại người sửa, giá trị cũ và mới.</div>';
  var k = frame('Cài đặt phiếu phạt', html + '<div style="height:20px"></div>', { footer: '<button type="button" class="btn" data-pcluu="1" style="min-height:48px">Lưu cài đặt</button>' });
  Array.prototype.forEach.call(k.querySelectorAll('[data-pco]'), function (o) { o.oninput = function () { c.loi[s.mo][o.getAttribute('data-pco')] = o.value; }; });
  Array.prototype.forEach.call(k.querySelectorAll('[data-pcs]'), function (o) { o.oninput = function () { c[o.getAttribute('data-pcs')] = o.value; }; });
  ccGanBam(k, ppCaiBam);
}
async function ppCaiBam(e) {
  var s = ppCai, c = s.cd, t, i;
  if ((t = e.target.closest('[data-pcmo]'))) { i = +t.getAttribute('data-pcmo'); s.mo = s.mo === i ? -1 : i; ppCaiVe(); return; }
  if ((t = e.target.closest('[data-pcdung]'))) { i = +t.getAttribute('data-pcdung'); c.loi[i].dung = +c.loi[i].dung ? 0 : 1; ppCaiVe(); return; }
  if (e.target.closest('[data-pcnghi]')) { c.goi_y_nghi = +c.goi_y_nghi ? 0 : 1; ppCaiVe(); return; }
  if ((t = e.target.closest('[data-pcxoa]'))) { c.loi.splice(+t.getAttribute('data-pcxoa'), 1); s.mo = -1; ppCaiVe(); toast('Đã bỏ khỏi danh sách. Bấm Lưu cài đặt để áp dụng.', 3500); return; }
  if (e.target.closest('[data-pcthem]')) { i = c.loi.length - 1; c.loi.splice(i, 0, { ten: '', mo: '', dung: 1, he_thong: 0 }); s.mo = i; ppCaiVe(); return; }
  if (e.target.closest('[data-pcluu]')) {
    var con = vgbManNay(); busy(true);
    try {
      var kq = await api('vagabond.phieu_phat_ns.cai_dat_luu', { du_lieu: JSON.stringify(c), ban: s.ban });
      busy(false); if (!con() || ppCai !== s) return;
      ppCai = { cd: kq.cd, ban: kq.ban, mo: -1 }; ppCaiVe(); toast('Đã lưu. Áp dụng ngay.', 3000);
    } catch (er) { busy(false); toast(errMsg(er), 5000); }
  }
}

/* Màn con của scrBienDong: lập một phiếu phạt cho người vừa chọn. x: {ho_so, ho_ten} hoặc một dòng gợi ý. */
async function scrPpTao(x) {
  var nhap = ppKhoiPhuc, conMan = vgbManNay(scrPpTao), dm; ppKhoiPhuc = null;
  frame('Phiếu phạt', ccCho('Đang mở phiếu...'));
  try { dm = await api('vagabond.phieu_phat_ns.chon', {}); if (!conMan()) return; ppDm = dm; }
  catch (e) { if (!conMan()) return; var k0 = frame('Phiếu phạt', ccLoi(errMsg(e), 'data-pptl="1"')); k0.onclick = function (ev) { if (ev.target.closest('[data-pptl]')) go(function () { return scrPpTao(x); }, true); }; return; }
  /* ppKhoiPhuc chỉ có khi người dùng vừa chọn mở tiếp bản nháp: lấy trọn, kể cả phiếu bắt đầu từ gợi ý. */
  if (nhap && nhap.ho_so === x.ho_so) ppTay = nhap;
  else ppTay = { ho_so: x.ho_so, ho_ten: x.ho_ten, ngay: x.ngay || ppDm.hom_nay, loi: x.loi || '', mo_ta: x.mo_ta || '', lich: x.lich || '' };
  ppTaoVe();
}
function ppTaoVe() {
  var st = ppTay, nhan = function (t, ma) { return '<label for="' + ma + '" style="display:block;font-size:14px;font-weight:700;color:var(--ui-ink,#101828);margin-top:14px">' + t + '</label>'; };
  var mo = ((ppDm || {}).loi || []).filter(function (l) { return l.k === st.loi; })[0];
  var html = '<div class="card" style="padding:4px 16px 16px"><div style="font-size:16px;font-weight:700;margin-top:10px">' + h(st.ho_ten) + '</div>' +
    '<div style="font-size:13px;color:var(--ui-text-2,#475467);line-height:1.5">Phiếu chỉ ghi lỗi để đánh giá và xét thưởng Tết. Không trừ tiền, không trừ phép.</div>' +
    nhan('Lỗi', 'pp_loi') + '<div id="pp_loi" role="button" tabindex="0" data-phim="1" data-pploi="1" style="display:flex;flex-direction:row;align-items:center;gap:10px;min-height:52px;margin-top:4px;padding:8px 12px;border:1px solid #e4e7ec;border-radius:12px;cursor:pointer;background:#fff">' +
      '<div style="flex:1;min-width:0"><div style="font-size:15px;font-weight:700">' + h(st.loi || 'Chọn lỗi') + '</div>' + (mo ? '<div style="font-size:13px;color:var(--ui-text-2,#475467)">' + h(mo.mo) + '</div>' : '') + '</div><span aria-hidden="true">›</span></div>' +
    nhan('Ngày xảy ra', 'pp_ngay') + '<input class="nt" id="pp_ngay" data-ppo="ngay" type="date" max="' + h((ppDm || {}).hom_nay || '') + '" value="' + h(st.ngay) + '" style="height:46px;margin-top:4px">' +
    nhan('Sự việc', 'pp_mo_ta') + '<textarea class="nt" id="pp_mo_ta" data-ppo="mo_ta" rows="4" maxlength="500" placeholder="Việc gì, lúc nào, ở đâu. Nhân viên sẽ đọc câu này." style="margin-top:4px;min-height:104px">' + h(st.mo_ta) + '</textarea></div>' +
    '<div style="font-size:13px;color:var(--ui-text-2,#475467);margin:0 16px 12px;line-height:1.5">Quên Ra ca đã có luật riêng, không lập phiếu ở đây.</div>';
  var kt = +(bdKq || {}).ke_toan;
  var k = frame('Phiếu phạt', html + '<div style="height:20px"></div>', { footer: '<button type="button" class="btn" data-ppgui="1" style="min-height:48px">' + (kt ? 'Lưu phiếu, báo nhân viên' : 'Gửi Kế toán duyệt') + '</button>' });
  Array.prototype.forEach.call(k.querySelectorAll('[data-ppo]'), function (i) { i.oninput = i.onchange = function () { ppTay[i.getAttribute('data-ppo')] = i.value; }; });
  ccGanBam(k, ppTaoBam);
}
async function ppTaoBam(e) {
  var st = ppTay;
  if (e.target.closest('[data-pploi]')) {
    sheet('Lỗi', ((ppDm || {}).loi || []).map(function (l) { return { value: l.k, label: l.k, phu: l.mo }; }), st.loi, function (it) { st.loi = it.value; ppTaoVe(); }, true);
    return;
  }
  if (e.target.closest('[data-ppgui]')) {
    if (!st.loi) { toast('Chọn lỗi.', 3000); return; }
    if (!String(st.mo_ta || '').trim()) { toast('Ghi ngắn sự việc để nhân viên hiểu.', 3500); return; }
    busy(true);
    try {
      var kq = await api('vagabond.phieu_phat_ns.tao', { ho_so: st.ho_so, du_lieu: JSON.stringify({ ngay: st.ngay, loi: st.loi, mo_ta: st.mo_ta, lich: st.lich }) });
      busy(false); ppTay = null;
      toast(kq.tt === 'Đã duyệt' ? 'Đã lưu phiếu và báo nhân viên.' : 'Đã gửi Kế toán duyệt.', 3500);
      bdS = { tt: kq.tt, loai: 'Phiếu phạt', ky: '', tim: '' }; go(scrBienDong, true);
    } catch (er) { busy(false); toast(errMsg(er), 5000); }
  }
}
/* THUẦN: dòng chi tiết của một phiếu phạt trong sheet. */
function ppChiTiet(r) {
  return ['Ngày ' + obDmy(r.ngay), r.ly_do, 'Lập: ' + r.nguoi_de_xuat + ' ngày ' + obDmy(String(r.luc || '').slice(0, 10)), r.nguoi_duyet ? 'Duyệt: ' + r.nguoi_duyet : '',
    r.ly_do_tu_choi ? r.tt + ': ' + r.ly_do_tu_choi : '', r.tt === 'Đã duyệt' ? (r.luc_xem ? 'Nhân viên đã xem' : 'Nhân viên chưa xem') : '',
    r.y_kien ? 'Ý kiến nhân viên: ' + r.y_kien : '', r.nam ? 'Năm ' + r.nam + ': ' + r.so_nam + ' phiếu đã duyệt' : ''].filter(Boolean).join(' · ');
}
function ppMo(r) {
  var viec = [{ value: '', label: r.noi_dung + ' · ' + r.tt, phu: ppChiTiet(r), icon: '📄' }];
  var ghi = +(bdKq || {}).ghi !== 0;
  if (ghi && +r.duyet_duoc) {
    viec.push({ value: 'duyet', label: 'Duyệt', phu: 'Nhân viên nhận thông báo và xem được phiếu', icon: '✅' });
    viec.push({ value: 'tu_choi', label: 'Từ chối', phu: 'Ghi lý do, nhân viên không thấy phiếu', icon: '⛔' });
  }
  if (ghi && +r.huy_duoc && !+r.duyet_duoc) viec.push({ value: 'huy', label: 'Huỷ phiếu', phu: r.tt === 'Đã duyệt' ? 'Phiếu lập sai: ghi lý do, nhân viên được báo' : 'Phiếu chưa duyệt, nhân viên chưa thấy', icon: '🗑️' });
  sheet('Phiếu phạt · ' + r.ho_ten, viec, '', async function (it) {
    if (!it.value) return;
    var ly = '';
    if (it.value === 'tu_choi' || (it.value === 'huy' && r.tt === 'Đã duyệt')) {
      ly = await hoiChu(it.value === 'huy' ? 'Huỷ phiếu phạt' : 'Từ chối phiếu', it.value === 'huy' ? 'Lý do huỷ, nhân viên sẽ đọc được' : 'Lý do từ chối', '', {});
      if (ly == null) return;
      if (!String(ly).trim()) { toast('Ghi lý do.', 3000); return; }
    } else if (!await hoiCo(it.value === 'duyet' ? 'Duyệt phiếu phạt của ' + r.ho_ten + '?' : 'Huỷ phiếu này?',
      it.value === 'duyet' ? 'Nhân viên nhận thông báo và gửi ý kiến được. Không trừ tiền, không trừ phép.' : 'Phiếu chuyển Đã huỷ, nhân viên không thấy.',
      it.value === 'duyet' ? 'Duyệt' : 'Huỷ phiếu', it.value === 'huy')) return;
    try {
      await api('vagabond.phieu_phat_ns.xu_ly', { ma: r.ma, viec: it.value, ly_do: ly, ban_luu: r.ban_luu });
      toast('Đã ' + (it.value === 'duyet' ? 'duyệt, đã báo nhân viên' : (it.value === 'tu_choi' ? 'từ chối' : 'huỷ')) + '.', 3500);
      go(scrBienDong, true);
    } catch (er) { toast(errMsg(er), 5000); }
  });
}

/* ==================== v896 Pâtisserie University (anh Việt chốt 17/12/2026) ====================
 * Chương trình học CHUNG cho mọi nhân viên: ba bộ Dễ, Vừa, Khó ứng với ba bậc Học việc, Vững nghề, Kèm người mới.
 * Mỗi ca 3 câu, trả lời xong hiện ngay đáp án và lời giải. Chuỗi ngày không phạt, không xếp hạng.
 * CHƯA có bài thi lên bậc, CHƯA có thưởng; kho câu hỏi anh Việt duyệt rồi nhập sau (Desk, Data Import), kho trống thì màn báo đang soạn.
 * Máy chủ: vagabond/dao_tao.py. Tranh nét sáp xanh cobalt và nâu ở images/pu/ (chữ số, tiêu đề ngắn cũng là tranh, kèm alt).
 * Logo Vagabond nhỏ ở góc trên mọi màn để ảnh chụp màn hình vẫn nhận ra là của tiệm. Màn Gõ mõ không có cú. */
var PU_XANH = '#0A35F5', PU_NAU = '#6B3A1C', PU_GIAY = '#FAF7F0';
var PU_BO = { de: 'Dễ', vua: 'Vừa', kho: 'Khó' };
var PU_BAC = { de: 'Học việc', vua: 'Vững nghề', kho: 'Kèm người mới' };
function puAnh(t) { return '/assets/vagabond/images/pu/' + t + '.webp?v=' + APPVER; }
/* Logo chữ nền trong suốt. sang: đặt trên nền đậm thì giữ trắng, trên giấy thì đổi sang đen. */
function puLogo(rong, sang) {
  return '<img src="/assets/vagabond/web_order/logo-trang.png" alt="The Vagabond Pâtisserie" style="width:' + rong + 'px;height:auto;display:block;flex:none;opacity:' + (sang ? '.92' : '.72;filter:brightness(0)') + '">';
}
function puHinh(t, kieu, chu) { return '<img src="' + puAnh(t) + '" alt="' + (chu || '') + '" style="display:block;' + kieu + '">'; }
/* Nền và khung của cả màn. Thẻ style nằm trong thân màn nên rời màn là mất theo, không dính sang màn khác. */
var PU_NEN = { giay: ['#FAF7F0', '', PU_NAU], nau: ['#6B2E0F', 'nen-nau', '#FAF7F0'], xanh: ['#0A35F5', 'nen-xanh', '#FAF7F0'] };
function puMan(nen, than) {
  var n = PU_NEN[nen], dam = nen !== 'giay';
  return "<style>@font-face{font-family:'Pu Qualy';src:url('/assets/vagabond/mau_in/Qualy.otf');font-display:swap}" +
    '#vgb{background:' + n[0] + (n[1] ? ' url("' + puAnh(n[1]) + '") center/cover' : '') + '!important}' +
    '#vgb .vh,#vgb .vf{background:transparent!important;box-shadow:none!important;border:0!important}' +
    '#vgb .vh b{color:' + n[2] + '!important}html:not(.ui-b) #vgb .vh .ic{color:' + n[2] + '!important}' +
    '#vgb #vgbBody{padding:0!important}#vgb .vf .btn{padding:12px 20px!important;text-align:center;justify-content:center;background:' + (dam ? PU_GIAY : PU_XANH) + '!important;color:' + (nen === 'xanh' ? PU_XANH : dam ? PU_NAU : '#fff') + '!important}' +
    '#vgb .vf .btn::after,#vgb .vf .btn::before{display:none!important}' +
    ".pu{box-sizing:border-box;min-height:100%;max-width:430px;margin:0 auto;padding:4px 22px 16px;display:flex;flex-direction:column;color:" + n[2] + ';font-size:15px;line-height:1.45}' +
    ".pu-cau{font-family:'Pu Qualy','Be Vietnam Pro',sans-serif;font-weight:400;color:" + PU_XANH + ';-webkit-text-stroke:.5px currentColor;line-height:1.28;overflow-wrap:anywhere}</style>' +
    '<div class="pu" data-punen="' + nen + '">' + than + '</div>';
}
function puHang(trai, sang) { return '<div style="display:flex;align-items:center;justify-content:space-between;gap:12px;min-height:40px"><span style="min-width:0">' + trai + '</span>' + puLogo(76, sang) + '</div>'; }
/* Chuỗi ca viết bằng số vẽ tay, 0 đến 9 mỗi số một tranh. Bốn số trở lên thì thu nhỏ cho vừa máy 360. */
function puSo(n) {
  var s = String(Math.max(0, Math.floor(+n || 0))), cao = s.length < 3 ? 128 : s.length < 4 ? 92 : 64;
  return '<span role="img" data-puso="' + s + '" aria-label="' + s + ' ca liên tục" style="display:flex;align-items:flex-end;gap:' + (cao > 100 ? 4 : 2) + 'px">' +
    s.split('').map(function (c) { return '<img src="' + puAnh('so-' + c) + '" alt="" style="height:' + cao + 'px;width:auto;display:block">'; }).join('') + '</span>';
}
/* Thẻ mời ở màn Chấm công, ngay dưới Góc tĩnh. */
function puThe() {
  return '<button type="button" data-pumo="1" style="display:flex;align-items:center;gap:14px;width:100%;min-height:96px;margin-top:12px;padding:12px 16px;border:1.5px solid #e4e7ec;border-radius:16px;background:' + PU_GIAY + ';font:inherit;color:inherit;text-align:left;cursor:pointer;position:relative">' +
    '<img src="' + puAnh('cu-chi') + '" alt="" style="width:76px;height:72px;object-fit:contain;flex:none">' +
    '<span style="flex:1;min-width:0"><span style="display:block;font-size:16px;font-weight:800;color:' + PU_XANH + '">Pâtisserie University</span>' +
    '<span style="display:block;font-size:13px;color:' + PU_NAU + ';margin-top:2px">Mỗi ca 3 câu, học dần từ Dễ tới Khó</span></span>' +
    puLogo(54) + '</button>';
}
/* Bánh ba tầng: mỗi tầng một bộ, chữ tầng là tranh. dang: hình cú đứng trên vai bánh. */
function puThap(dang) {
  function o(t, trai, tren, cao, xoay) { return '<img src="' + puAnh(t) + '" alt="' + PU_BO[t] + '" style="position:absolute;left:' + trai + '%;top:' + tren + '%;height:' + cao + '%;transform:translate(-50%,-50%) rotate(' + xoay + 'deg)">'; }
  return '<div style="position:relative;width:100%;max-width:346px;margin:8px auto 0;aspect-ratio:346/392">' +
    puHinh('thap-banh', 'position:absolute;left:0;top:0;height:100%', 'Bánh ba tầng Dễ, Vừa, Khó') +
    o('kho', 25.5, 12, 9, -3) + o('vua', 35, 40, 12, -3) + o('de', 54, 72, 23, -2) +
    puHinh(dang, 'position:absolute;right:-3%;top:' + (dang === 'cu-cho' ? 21 : 23) + '%;width:' + (dang === 'cu-cho' ? 36 : 43) + '%') + '</div>';
}
async function scrPU() {
  var conMan = vgbManNay(scrPU);
  frame('Pâtisserie University', ccCho('Đang mở lớp...'));
  var r;
  var mon = [];
  try { r = await Promise.all([api('vagabond.dao_tao.tong_quan', {}), api('vagabond.mon_moi.can_hoc', {}).catch(function () { return null; })]); mon = (r[1] && r[1].mon) || []; r = r[0]; } catch (e) {
    if (conMan()) ccGanBam(frame('Pâtisserie University', ccLoi(errMsg(e), 'data-pulai')), function (ev) { if (ev.target.closest('[data-pulai]')) scrPU(); });
    return;
  }
  if (!conMan()) return;
  r = r || {};
  var bo = r.bo || {}, hn = r.hom_nay || {}, cur = r.bo_hien_tai || 'de', xong = hn.tong && hn.da >= hn.tong;
  var co = !!r.co_cau_hoi, so = +r.chuoi || 0, cb = bo[cur] || {};
  var dau = co ? '<div style="display:flex;align-items:flex-end;gap:14px">' + puSo(so) +
    '<span style="padding-bottom:8px"><b style="display:block;font-size:17px">ca liên tục</b>' + (so ? 'Mỗi ca 3 câu' : 'Học một lượt để bắt đầu chuỗi') + '</span></div>' :
    puHinh('sap-mo', 'width:100%;max-width:290px;height:auto;margin:6px 0 10px', 'Sắp mở lớp!') +
    '<div style="font-size:16px">Bộ câu hỏi đang được soạn và duyệt. Khi có câu, mỗi ca bạn sẽ có 3 câu ở đây.</div>';
  var tt = co ? '<div style="margin-top:12px;text-align:center">Đang học bộ <b style="color:' + PU_XANH + '">' + PU_BO[cur] + '</b>, bậc ' + PU_BAC[cur] + (cb.tong ? '<br>Đúng ' + cb.dung + '/' + cb.tong + ' câu' : '') + '</div>' : '';
  var bac = '<div style="margin-top:' + (co ? 2 : 12) + 'px;text-align:center;font-size:14px">Ba bậc: Học việc, Vững nghề, Kèm người mới.<br>Lên bậc sẽ có sau khi mở phần thi.</div>';
  var k = frame('Pâtisserie University', puMan('giay', puHang('Một chương trình cho cả tiệm') + puDsMon(mon) + dau + puThap(co ? 'cu-chi' : 'cu-cho') + tt + bac), {
    footer: co ? '<button type="button" class="btn" data-puchoi="1" style="margin:0;min-height:52px">' + (xong ? 'Xem lại lượt hôm nay' : 'Chơi lượt hôm nay · ' + (hn.tong || 3) + ' câu') + '</button>' : ''
  });
  ccGanBam(k, function (e) { var t = e.target.closest('[data-pumon]'); if (t) return puMoMon(t.getAttribute('data-pumon')); if (e.target.closest('[data-puchoi]')) go(scrPuChoi); });
}
/* THUẦN: bài Món mới ở đầu Pâtisserie University. Chưa thuộc đứng trước, không có món mới thì không hiện. */
function puDsMon(ds) {
  if (!ds.length) return '';
  var con = ds.filter(function (m) { return !+m.xong; }).length;
  return '<div style="margin:4px 0 16px"><div style="display:flex;align-items:baseline;gap:8px;margin-bottom:8px"><b style="flex:1;font-size:18px;color:' + PU_XANH + '">Món mới</b><span style="font-size:14px">' + (con ? 'Còn ' + con + ' món chưa thuộc' : 'Bạn đã thuộc hết') + '</span></div>' + ds.map(function (m) {
    return '<button type="button" data-pumon="' + h(m.tin) + '" style="display:flex;align-items:center;gap:12px;width:100%;min-height:72px;margin:0 0 8px;padding:8px 12px;border:1.5px solid ' + (+m.xong ? '#d9d2c4' : PU_XANH) + ';border-radius:16px;background:#fff;color:#121619;font:inherit;text-align:left;cursor:pointer">' +
      (m.anh ? '<img src="' + h(m.anh) + '" alt="" style="width:56px;height:56px;border-radius:12px;object-fit:cover;flex:none">' : puHinh('cu-chi', 'width:56px;height:56px;object-fit:contain;flex:none')) +
      '<span style="flex:1;min-width:0"><span style="display:block;font-size:16px;font-weight:700;line-height:1.35">' + h(m.ten.replace(/^Món mới: /, '')) + '</span><span style="display:block;font-size:14px;color:#4b5563">' + (+m.xong ? 'Đã thuộc món' : h(m.chip) === 'Mai trả lời lại' ? 'Mai trả lời lại' : 'Mở bán ' + dmy(m.han) + ' · 3 câu hỏi') + '</span></span></button>';
  }).join('') + '</div>';
}
var puM = { tin: '', ten: '', cau: [], tl: {}, i: 0, kq: null, dang: 0 };
function puMoMon(tin) { puM = { tin: tin, ten: '', cau: [], tl: {}, i: 0, kq: null, dang: 0 }; go(scrPuMon); }
/* Màn con của scrPU: ba câu hỏi của một món mới. Cùng khung với lượt ba câu mỗi ca, chấm một lần sau câu cuối. */
async function scrPuMon() {
  var conMan = vgbManNay(scrPuMon), m = puM, r;
  if (m.cau.length) return puVeMon();
  frame('Pâtisserie University', ccCho('Đang lấy câu hỏi...'));
  try { r = await api('vagabond.mon_moi.hoi', { ma: m.tin }); } catch (e) {
    if (conMan()) ccGanBam(frame('Pâtisserie University', ccLoi(errMsg(e), 'data-pulai3')), function (ev) { if (ev.target.closest('[data-pulai3]')) scrPuMon(); });
    return;
  }
  if (!conMan()) return;
  m.cau = r.cau || []; m.ten = r.ten || '';
  puVeMon();
}
function puVeMon() {
  var m = puM, c = m.cau[m.i], v = c && m.tl[c.cau], than, nut;
  if (m.kq) {
    var dung = +m.kq.dung;
    than = puHang(h(m.ten), dung) + puHinh(dung ? 'dung-roi' : 'chua-dung', 'width:100%;max-width:250px;height:auto;margin:10px 0 8px', dung ? 'Đúng rồi!' : 'Chưa đúng rồi') +
      '<div style="font-size:17px;font-weight:700">' + (dung ? 'Bạn đã thuộc món này.' : 'Đọc lại đáp án, ngày mai trả lời lại.') + '</div>' + m.cau.map(function (q) {
        var k = m.kq.cau[q.cau];
        return k ? '<div style="margin-top:12px;padding:12px 16px;border-radius:18px;background:' + PU_GIAY + ';color:' + PU_NAU + ';border:1.5px solid ' + PU_NAU + '"><div style="font-size:14px">' + (+k.dung ? '&#10003; Đúng' : '&#10007; Chưa đúng') + ' · ' + h(q.hoi) + '</div><div style="font-size:16px;font-weight:700;margin-top:3px">' + h(k.dap) + '</div></div>' : '';
      }).join('');
    nut = '<button type="button" class="btn" data-pumve="1" style="margin:0;min-height:52px">Về Pâtisserie University</button>';
  } else if (!c) {
    than = puHang('Món mới') + '<div style="font-size:16px;margin-top:12px">Thẻ món chưa đủ hình, thành phần hay giá nên chưa có câu hỏi. Người đề xuất bổ sung xong thì quay lại.</div>';
    nut = '<button type="button" class="btn" data-pumve="1" style="margin:0;min-height:52px">Về Pâtisserie University</button>';
  } else {
    var du = c.cau === 'tp' ? (v || []).length === +c.nhieu : v !== undefined;
    than = puHang('Món mới · Câu ' + (m.i + 1) + '/' + m.cau.length) + (c.anh ? '<img src="' + h(c.anh) + '" alt="" style="display:block;width:100%;max-height:220px;object-fit:cover;border-radius:18px;margin:6px 0 0">' : '') +
      '<div class="pu-cau" style="font-size:' + (c.hoi.length > 60 ? 21 : 25) + 'px;margin:10px 0 14px">' + h(c.hoi) + '</div><div style="display:flex;flex-direction:column;gap:10px">' + c.chon.map(function (o, j) {
        var on = c.cau === 'tp' ? (v || []).indexOf(o.ma) >= 0 : v === o.ma;
        return '<button type="button" data-pumchon="' + j + '" aria-pressed="' + on + '" style="width:100%;min-height:56px;padding:10px 20px;border-radius:30px;border:2.5px solid ' + PU_NAU + ';background:' + (on ? PU_NAU : 'transparent') + ';color:' + (on ? PU_GIAY : PU_NAU) + ';font:inherit;font-size:16px;font-weight:600;text-align:left;cursor:pointer">' + h(o.ten) + (o.phu ? '<span style="display:block;font-size:14px;font-weight:500">' + h(o.phu) + '</span>' : '') + '</button>';
      }).join('') + '</div>';
    nut = '<div style="display:flex;flex-direction:row;gap:8px">' + (m.i ? '<button type="button" class="btn" data-pumlui="1" style="margin:0;min-height:52px;flex:1">Câu trước</button>' : '') + '<button type="button" class="btn" data-pumtoi="1"' + (du ? '' : ' disabled') + ' style="margin:0;min-height:52px;flex:1' + (du ? '' : ';opacity:.45') + '">' + (m.i < m.cau.length - 1 ? 'Câu tiếp theo' : 'Gửi trả lời') + '</button></div>';
  }
  ccGanBam(frame('Pâtisserie University', puMan(m.kq && +m.kq.dung ? 'nau' : 'giay', than), { footer: nut }), async function (e) {
    var n;
    if (e.target.closest('[data-pumve]')) return go(scrPU);
    if (m.kq || m.dang || !c) return;
    if ((n = e.target.closest('[data-pumchon]'))) {
      var ma = c.chon[+n.getAttribute('data-pumchon')].ma, co = m.tl[c.cau] || [];
      if (c.cau !== 'tp') m.tl[c.cau] = ma;
      else if (co.indexOf(ma) >= 0) m.tl.tp = co.filter(function (a) { return a !== ma; });
      else if (co.length < +c.nhieu) m.tl.tp = co.concat([ma]);
      else return toast('Chỉ chọn ' + c.nhieu + ' thành phần. Bỏ bớt một ô rồi chọn lại.', 3000);
      return puVeMon();
    }
    if (e.target.closest('[data-pumlui]')) { m.i--; return puVeMon(); }
    if (!(n = e.target.closest('[data-pumtoi]')) || n.disabled) return;
    if (m.i < m.cau.length - 1) { m.i++; return puVeMon(); }
    var gui = Object.assign({}, m.tl), g = m.cau.filter(function (a) { return a.cau === 'gia'; })[0], conMan = vgbManNay(scrPuMon);
    if (g) gui.gia = { k: g.k, gia: m.tl.gia };
    m.dang = 1; busy(1);
    try { m.kq = await api('vagabond.mon_moi.tra_loi', { ma: m.tin, tra_loi: JSON.stringify(gui) }); } catch (er) { toast(errMsg(er), 4000); }
    m.dang = 0; busy(0);
    if (m.kq && m === puM && conMan()) puVeMon();
  });
}
/* luot: số lần mở màn chơi. Lời đáp của lần mở cũ về muộn thì bỏ, không vẽ đè và không cộng vào lượt mới. */
var puS = { cau: [], i: 0, dung: 0, luot: 0 };
async function scrPuChoi() {
  var conMan = vgbManNay(scrPuChoi);
  puS.luot++;
  frame('Pâtisserie University', ccCho('Đang lấy câu hỏi...'));
  var r;
  try { r = await api('vagabond.dao_tao.luot_hom_nay', {}); } catch (e) {
    if (conMan()) ccGanBam(frame('Pâtisserie University', ccLoi(errMsg(e), 'data-pulai2')), function (ev) { if (ev.target.closest('[data-pulai2]')) scrPuChoi(); });
    return;
  }
  if (!conMan()) return;
  puS.cau = (r && r.cau) || [];
  /* Tải trước tranh của màn đáp án để bấm là thấy ngay. */
  if (typeof Image !== 'undefined') ['nen-nau', 'dung-roi', 'cu-mung', 'chua-dung', 'cu-nghi'].forEach(function (t) { new Image().src = puAnh(t); });
  var dau = puS.cau.findIndex(function (c) { return !c.da_tra_loi; });
  /* Đã trả lời hết thì là xem lại: đi từ câu đầu, tới cuối mới hiện Xong lượt. */
  puS.i = dau < 0 ? 0 : dau;
  puS.dung = puS.cau.filter(function (c) { return c.da_tra_loi && c.dung; }).length;
  puVeCau();
}
function puVeXong() {
  var tong = puS.cau.length;
  /* Mỗi câu đúng một chiếc croissant. Chưa đúng câu nào thì có cú ngồi nghĩ cùng. */
  var banh = '', cho = [['4%', '30%', -24, 62], ['44%', '4%', 38, 54], ['36%', '52%', 8, 60]];
  for (var j = 0; j < Math.min(puS.dung, 3); j++) banh += '<img src="' + puAnh('croissant-' + (j + 1)) + '" alt="" data-pubanh="1" style="position:absolute;left:' + cho[j][0] + ';top:' + cho[j][1] + ';width:' + cho[j][3] + '%;transform:rotate(' + cho[j][2] + 'deg)">';
  var k = frame('Pâtisserie University', puMan('xanh', puHang('Lượt hôm nay', 1) + puHinh('xong-luot', 'width:100%;max-width:300px;height:auto;margin:14px 0 12px', 'Xong lượt!') +
    '<div style="font-size:18px">' + (tong ? 'Đúng ' + puS.dung + '/' + tong + ' câu. Hẹn bạn ca sau.' : 'Hôm nay chưa có câu nào cho bạn.') + '</div>' +
    '<div style="position:relative;width:100%;max-width:340px;aspect-ratio:1;margin:auto">' + (banh || puHinh(tong ? 'cu-nghi' : 'cu-cho', 'width:74%;margin:8% auto 0')) + '</div>'), {
    footer: '<button type="button" class="btn" data-puve="1" style="margin:0;min-height:52px">Về Pâtisserie University</button>'
  });
  ccGanBam(k, function (e) { if (e.target.closest('[data-puve]')) { go(scrPU); } });
}
function puVeCau() {
  if (puS.i >= puS.cau.length) { puVeXong(); return; }
  var c = puS.cau[puS.i], tra = !!c.da_tra_loi;
  function chuCua(k) { var o = c.lua_chon.filter(function (z) { return z.k === k; })[0]; return o ? o.chu : ''; }
  var dem = h(c.chu_de_ten) + ' · Bộ ' + h(PU_BO[c.do_kho] || '') + ' · ' + (puS.i + 1) + '/' + puS.cau.length, than;
  if (!tra) {
    var dai = String(c.cau_hoi || '').length;
    than = puHang(dem) + '<div class="pu-cau" style="font-size:' + (dai > 110 ? 21 : dai > 60 ? 25 : 30) + 'px;margin:8px 0 18px">' + h(c.cau_hoi) + '</div>' +
      '<div style="display:flex;flex-direction:column;gap:10px">' + c.lua_chon.map(function (o) {
        return '<button type="button" data-puchon="' + h(o.k) + '" style="width:100%;min-height:56px;padding:12px 20px;border-radius:30px;border:2.5px solid ' + PU_NAU + ';background:transparent;color:' + PU_NAU + ';font:inherit;font-size:16px;font-weight:600;text-align:left;cursor:pointer">' + h(o.chu) + '</button>';
      }).join('') + '</div>' +
      /* Cú ló lên từ chân màn, hết chỗ thì thôi. */
      '<div aria-hidden="true" data-pucu="1" style="flex:1 1 150px;min-height:0;margin:18px -22px -16px;overflow:hidden;display:flex;flex-direction:column">' + puHinh('cu-lon', 'flex:none;width:340px;height:auto;margin:auto auto -14px') + '</div>';
  } else {
    var dapAn = '<div style="display:flex;align-items:center;gap:12px;min-height:56px;padding:10px 20px;border-radius:30px;background:' + (c.dung ? PU_GIAY : PU_NAU) + ';color:' + (c.dung ? PU_NAU : PU_GIAY) + ';font-size:16px;font-weight:600"><span style="flex:1;min-width:0">' + h(chuCua(c.dap_an)) + '</span><span aria-label="Đáp án đúng">&#10003;</span></div>';
    than = puHang(dem, c.dung) + puHinh(c.dung ? 'dung-roi' : 'chua-dung', 'width:100%;max-width:290px;height:auto;margin:10px 0 8px', c.dung ? 'Đúng rồi!' : 'Chưa đúng rồi') +
      puHinh(c.dung ? 'cu-mung' : 'cu-nghi', 'flex:0 1 auto;width:' + (c.dung ? 'min(270px,31vh)' : 'min(210px,24vh)') + ';max-width:80%;height:auto;margin:auto') +
      '<div style="font-size:15px;margin:10px 0 8px">' + h(c.cau_hoi) + '</div>' +
      (c.dung ? '' : '<div style="margin:0 0 8px">Bạn chọn: ' + h(chuCua(c.chon)) + '</div>') + dapAn +
      (c.giai_thich ? '<div style="font-size:16px;margin-top:12px">' + h(c.giai_thich) + '</div>' : '');
  }
  var k = frame('Pâtisserie University', puMan(tra && c.dung ? 'nau' : 'giay', than), {
    footer: tra ? '<button type="button" class="btn" data-punext="1" style="margin:0;min-height:52px">' + (puS.i + 1 >= puS.cau.length ? 'Xong lượt' : 'Câu tiếp theo') + '</button>' : ''
  });
  ccGanBam(k, async function (e) {
    var t;
    if (e.target.closest('[data-punext]')) { puS.i++; puVeCau(); return; }
    if ((t = e.target.closest('[data-puchon]'))) {
      if (t.disabled || c.dang || c.da_tra_loi) return;
      c.dang = 1;
      var rr, luot = puS.luot, conMan = vgbManNay(scrPuChoi);
      try { rr = await api('vagabond.dao_tao.tra_loi', { cau_hoi: c.ma, chon: t.getAttribute('data-puchon') }); } catch (er) { c.dang = 0; if (conMan() && luot === puS.luot) toast(errMsg(er), 4000); return; }
      c.dang = 0;
      if (luot !== puS.luot) return;
      c.da_tra_loi = 1; c.chon = rr.chon; c.dung = rr.dung; c.dap_an = rr.dap_an; c.giai_thich = rr.giai_thich;
      if (rr.dung) puS.dung++;
      if (conMan()) puVeCau();
    }
  });
}


/* ==================== v898 Pâtisserie University: quản lý nhập câu hỏi ngay trên app ====================
   Cài đặt nhân sự, nhóm Pâtisserie University. Quản lý lưu câu thì vào Chờ duyệt; Giám đốc, Kế toán bấm cho dùng.
   Máy chủ: dao_tao_soan.py (danh_sach, luu, doi_trang_thai, nhap_nhieu). */
var PS_TT = { cho_duyet: ['Chờ duyệt', 'y'], dung: ['Đang dùng', 'g'], bo: ['Đã bỏ', 'x'] };
var PS_KHO = { de: 'Dễ', vua: 'Vừa', kho: 'Khó' };
var PS_DE = { thuong_hieu: 'Thương hiệu', cong_thuc: 'Công thức', bao_quan: 'Bảo quản', chao_khach: 'Chào khách', nghi_le: 'Nghi lễ', tieng_anh: 'Tiếng Anh Pastry', chung: 'Kiến thức chung' };
var psS = { tt: '', kho: '', de: '', tim: '', kq: null }, psC = null, psDang = 0;
/* Quyền cho dùng câu: Kế toán, giám đốc. Cùng bộ vai với cham_cong.VAI_DUYET (máy chủ kiểm lại). */
function psCoDuyet() { return !!coQuyenCaiDatNs(); }
/* THUẦN: lọc danh sách câu theo chip và chữ tìm. */
function psLoc(ds, s) {
  var q = nsgBoDau(s.tim).trim();
  return (ds || []).filter(function (c) {
    if (!locKhop(s.tt, c.trang_thai) || !locKhop(s.kho, c.do_kho) || !locKhop(s.de, c.chu_de)) return false;
    return !q || nsgBoDau(c.cau_hoi).indexOf(q) >= 0;
  });
}
/* THUẦN: kiểm một câu trước khi gửi máy chủ, cùng luật với dao_tao.kiem_cau (ca kiểm so hai bên trên cùng
   bộ câu). Trả câu báo lỗi hoặc ''. */
function psKiem(c) {
  var s = function (k) { return String(c[k] == null ? '' : c[k]).split(/\s+/).filter(Boolean).join(' '); };
  var cau = s('cau_hoi');
  if (!cau) return 'Chưa nhập câu hỏi.';
  if (cau.length > 300) return 'Câu hỏi dài quá 300 chữ cái, viết ngắn lại.';
  var chon = {}; ['a', 'b', 'c', 'd'].forEach(function (k) { chon[k] = s('lua_chon_' + k); });
  var co = ['a', 'b', 'c', 'd'].filter(function (k) { return chon[k]; });
  if (co.length < 2) return 'Cần ít nhất hai lựa chọn.';
  var thuong = co.map(function (k) { return chon[k].toLowerCase(); });
  if (thuong.some(function (x, i) { return thuong.indexOf(x) !== i; })) return 'Có hai lựa chọn giống nhau.';
  if (co.some(function (k) { return chon[k].length > 140; })) return 'Có lựa chọn dài quá 140 chữ cái.';
  if (!chon.a || !chon.b) return 'Điền lựa chọn A và B trước, rồi mới tới C và D.';
  if (chon.d && !chon.c) return 'Điền lựa chọn C trước khi điền D.';
  var da = String(c.dap_an || '').trim().toLowerCase();
  if (!chon[da]) return 'Chạm vòng tròn để chọn đáp án đúng.';
  if (!PS_DE[c.chu_de]) return 'Chọn chủ đề.';
  if (!PS_KHO[c.do_kho]) return 'Chọn độ khó.';
  if (s('giai_thich').length > 400) return 'Lời giải dài quá 400 chữ cái.';
  return '';
}
/* THUẦN: đọc nhiều câu dán một lần. Các câu cách nhau một dòng trống; dòng đầu là câu hỏi; A. B. C. D. là lựa chọn,
   dấu * trước chữ cái là đáp án đúng; "Giải thích:", "Chủ đề:", "Độ khó:" là dòng riêng. Trả { cau: [...], loi: [...] }. */
function psDocDan(text) {
  var kho = { 'dễ': 'de', 'de': 'de', 'vừa': 'vua', 'vua': 'vua', 'khó': 'kho', 'kho': 'kho' }, de = {};
  Object.keys(PS_DE).forEach(function (k) { de[nsgBoDau(PS_DE[k])] = k; });
  var kq = { cau: [], loi: [] };
  String(text || '').split(/\n\s*\n/).forEach(function (khoi, i) {
    var dong = khoi.split('\n').map(function (x) { return x.trim(); }).filter(Boolean);
    if (!dong.length) return;
    var c = { cau_hoi: '', dap_an: '', giai_thich: '', chu_de: '', do_kho: '' }, m;
    dong.forEach(function (d) {
      if ((m = d.match(/^(\*?)\s*([A-Da-d])[.)]\s*(.+)$/))) { var k = m[2].toLowerCase(); c['lua_chon_' + k] = m[3].trim(); if (m[1]) c.dap_an = k; }
      else if ((m = d.match(/^giải thích\s*:\s*(.+)$/i))) c.giai_thich = m[1].trim();
      else if ((m = d.match(/^chủ đề\s*:\s*(.+)$/i))) c.chu_de = de[nsgBoDau(m[1]).trim()] || '';
      else if ((m = d.match(/^độ khó\s*:\s*(.+)$/i))) c.do_kho = kho[m[1].trim().toLowerCase()] || '';
      else if (!c.cau_hoi) c.cau_hoi = d;
    });
    var e = psKiem(c);
    if (e) kq.loi.push('Câu ' + (i + 1) + ': ' + e); else kq.cau.push(c);
  });
  return kq;
}
async function scrPuKho() {
  var td = 'Câu hỏi Pâtisserie University';
  if (!coMoCaiDatNs()) { frame(td, '<div class="emp"><div class="e1">🔒</div><div>Chỉ Kế toán, giám đốc và người có vai Cài đặt nhân sự nhập được câu hỏi.</div></div>'); return; }
  frame(td, ccCho('Đang đọc câu hỏi...'));
  var conMan = vgbManNay(scrPuKho), kq;
  try { kq = await api('vagabond.dao_tao_soan.danh_sach', {}); }
  catch (e) { if (!conMan()) return; var k0 = frame(td, ccLoi(errMsg(e), 'data-psthu="1"')); k0.onclick = function (ev) { if (ev.target.closest('[data-psthu]')) go(scrPuKho, true); }; return; }
  if (!conMan()) return;
  psS.kq = kq;
  psVeDs();
}
function psDsHtml() {
  var ds = (psS.kq || {}).cau || [], hien = psLoc(ds, psS);
  if (!ds.length) return '<div class="emp"><div class="e1">🎓</div><div class="e2">Chưa có câu hỏi nào</div><div class="e3">Bấm + Thêm câu hỏi, hoặc Dán nhiều câu để đưa cả loạt lên một lần.</div></div>';
  if (!hien.length) return '<div class="emp"><div class="e1">🔎</div><div class="e2">Không có câu nào khớp bộ lọc</div><div class="e3">Bấm chip Tất cả để xem đủ.</div></div>';
  return '<div class="card" style="padding:4px 16px">' + hien.map(function (c, i) {
    var t = PS_TT[c.trang_thai] || PS_TT.bo;
    return '<div role="button" tabindex="0" data-phim="1" data-psmo="' + h(c.ma) + '" style="display:flex;flex-direction:row;align-items:center;gap:10px;min-height:68px;padding:9px 0;cursor:pointer;' + (i ? 'border-top:1px solid #f2f4f7;' : '') + '">' +
      '<div style="flex:1;min-width:0"><div style="font-size:15px;font-weight:700;line-height:1.35;display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden">' + h(c.cau_hoi) + '</div>' +
      '<div style="font-size:13px;color:var(--ui-text-2,#475467);margin-top:2px">' + h((PS_DE[c.chu_de] || '') + ' · ' + (PS_KHO[c.do_kho] || '')) + '</div></div>' + ccChip(t[0], t[1]) + '</div>';
  }).join('') + '</div>';
}
function psVeDs() {
  var kq = psS.kq || {}, dem = kq.dem || {}, ds = kq.cau || [];
  var dauTrang = '<div class="card" style="padding:12px;display:flex;flex-direction:column;gap:9px">' +
    '<input class="nt" id="psTim" type="search" placeholder="Tìm câu hỏi" value="' + h(psS.tim) + '" style="height:46px;text-align:left;font-size:15px;font-weight:400;padding:0 14px">' +
    locGon([
      { ten: 'Trạng thái', tap: psS.tt || '', html: ccHang(ccNutChip('data-pstt=""', 'Tất cả', ds.length, !psS.tt, '#0d9488') + ccNutChip('data-pstt="cho_duyet"', 'Chờ duyệt', dem.cho_duyet || 0, psS.tt === 'cho_duyet', '#b54708') +
      ccNutChip('data-pstt="dung"', 'Đang dùng', dem.dung || 0, psS.tt === 'dung', '#15803d') + ccNutChip('data-pstt="bo"', 'Đã bỏ', dem.bo || 0, psS.tt === 'bo', '#475467')) },
      { ten: 'Độ khó', tap: psS.kho || '', html: ccHang(ccNutChip('data-pskho=""', 'Tất cả', null, !psS.kho, '#4338ca') + Object.keys(PS_KHO).map(function (k) { return ccNutChip('data-pskho="' + k + '"', PS_KHO[k], null, psS.kho === k, '#4338ca'); }).join('')) },
      { ten: 'Chủ đề', tap: psS.de || '', html: ccHang(ccNutChip('data-psde=""', 'Tất cả', null, !psS.de, '#0f2b46') + Object.keys(PS_DE).map(function (k) { return ccNutChip('data-psde="' + k + '"', PS_DE[k], null, psS.de === k, '#0f2b46'); }).join('')) }]) + '</div>';
  var dan = '<div role="button" tabindex="0" data-phim="1" data-psdan="1" class="card" style="display:flex;flex-direction:row;align-items:center;gap:10px;min-height:60px;padding:8px 16px;cursor:pointer"><div aria-hidden="true" style="flex:none;font-size:22px;line-height:1">📋</div>' +
    '<div style="flex:1"><div style="font-size:15px;font-weight:700">Dán nhiều câu cùng lúc</div><div style="font-size:13px;color:var(--ui-text-2,#475467)">Soạn sẵn ở Ghi chú hay Zalo rồi dán vào đây</div></div><span aria-hidden="true" style="font-size:18px;color:#475467">›</span></div>';
  var k = frame('Câu hỏi Pâtisserie University', dauTrang + dan + '<div id="psDs">' + psDsHtml() + '</div><div style="height:20px"></div>', {
    footer: '<button type="button" class="btn" data-psmoi="1" style="min-height:48px">+ Thêm câu hỏi</button>' });
  var o = k.querySelector('#psTim');
  if (o) o.oninput = function () { psS.tim = o.value; var d = document.getElementById('psDs'); if (d) d.innerHTML = psDsHtml(); };
  ccGanBam(k, function (e) {
    var t;
    if ((t = e.target.closest('[data-pstt]'))) { psS.tt = t.getAttribute('data-pstt'); psVeDs(); return; }
    if ((t = e.target.closest('[data-pskho]'))) { psS.kho = t.getAttribute('data-pskho'); psVeDs(); return; }
    if ((t = e.target.closest('[data-psde]'))) { psS.de = t.getAttribute('data-psde'); psVeDs(); return; }
    if (e.target.closest('[data-psdan]')) { go(scrPuDan); return; }
    if (e.target.closest('[data-psmoi]')) { psC = { ma: '', cau_hoi: '', dap_an: '', giai_thich: '', chu_de: '', do_kho: '', trang_thai: 'cho_duyet', lua_chon_a: '', lua_chon_b: '', lua_chon_c: '', lua_chon_d: '' }; go(scrPuCau); return; }
    if ((t = e.target.closest('[data-psmo]'))) {
      var c = ((psS.kq || {}).cau || []).filter(function (x) { return x.ma === t.getAttribute('data-psmo'); })[0];
      if (c) { psC = Object.assign({}, c); go(scrPuCau); }
    }
  });
}
function scrPuCau() {
  var c = psC || {}, moi = !c.ma, duyet = psCoDuyet();
  var nhan = function (t) { return '<div style="font-size:13px;font-weight:700;color:var(--ui-text-2,#667085);margin:14px 0 4px">' + t + '</div>'; };
  var lc = ['a', 'b', 'c', 'd'].map(function (k) {
    var dung = c.dap_an === k;
    return '<div style="display:flex;flex-direction:row;align-items:center;gap:8px;margin-top:8px">' +
      '<button type="button" aria-label="Chọn ' + k.toUpperCase() + ' là đáp án đúng" aria-pressed="' + (dung ? 'true' : 'false') + '" data-psdap="' + k + '" style="flex:none;width:48px;height:48px;border-radius:50%;border:2px solid ' + (dung ? '#067647' : '#d0d5dd') + ';background:' + (dung ? '#ecfdf3' : '#fff') + ';font-size:16px;font-weight:700;color:' + (dung ? '#067647' : '#475467') + '">' + (dung ? '✓' : k.toUpperCase()) + '</button>' +
      '<input class="nt" data-pslc="' + k + '" value="' + h(c['lua_chon_' + k] || '') + '" placeholder="' + (k === 'c' || k === 'd' ? 'Lựa chọn ' + k.toUpperCase() + ' (không bắt buộc)' : 'Lựa chọn ' + k.toUpperCase()) + '" style="flex:1;min-width:0;height:48px;text-align:left;font-size:15px;font-weight:400;padding:0 12px"></div>';
  }).join('');
  var than = '<div class="card" style="padding:4px 16px 16px">' +
    nhan('Câu hỏi') + '<textarea class="nt" id="psCauHoi" rows="3" placeholder="Ví dụ: Bánh kem lạnh đã bày ở quầy đủ 4 giờ, cất ở đâu?" style="min-height:88px;text-align:left">' + h(c.cau_hoi || '') + '</textarea>' +
    nhan('Lựa chọn (chạm vòng tròn bên trái để chọn đáp án đúng)') + lc +
    nhan('Chủ đề') + '<div style="display:flex;flex-direction:row;flex-wrap:wrap;gap:7px">' + Object.keys(PS_DE).map(function (k) { return ccNutChip('data-psfde="' + k + '"', PS_DE[k], null, c.chu_de === k, '#0f2b46'); }).join('') + '</div>' +
    nhan('Độ khó') + '<div style="display:flex;flex-direction:row;flex-wrap:wrap;gap:7px">' + Object.keys(PS_KHO).map(function (k) { return ccNutChip('data-psfkho="' + k + '"', PS_KHO[k] + (k === 'de' ? ' · Học việc' : k === 'vua' ? ' · Vững nghề' : ' · Kèm người mới'), null, c.do_kho === k, '#4338ca'); }).join('') + '</div>' +
    nhan('Giải thích (hiện sau khi trả lời)') + '<textarea class="nt" id="psGt" rows="3" placeholder="Một hai câu cho bạn nhớ vì sao đáp án đó đúng" style="min-height:88px;text-align:left">' + h(c.giai_thich || '') + '</textarea></div>' +
    (moi ? '' : '<div class="card" style="padding:10px 16px;display:flex;flex-direction:row;align-items:center;gap:10px;min-height:56px"><div style="flex:1;font-size:14px">Trạng thái hiện tại</div>' + ccChip((PS_TT[c.trang_thai] || PS_TT.bo)[0], (PS_TT[c.trang_thai] || PS_TT.bo)[1]) + '</div>') +
    '<div style="font-size:13px;color:var(--ui-text-2,#475467);margin:6px 16px 20px;line-height:1.5">' + (duyet ? 'Bạn có quyền duyệt: bấm Lưu và cho dùng thì câu hiện cho các bạn ngay hôm sau.' : 'Câu lưu xong vào Chờ duyệt, giám đốc hoặc kế toán duyệt rồi mới hiện cho các bạn.') + '</div>';
  var foot = '<div style="display:flex;flex-direction:row;gap:8px">' +
    (!moi && c.trang_thai !== 'bo' ? '<button type="button" class="btn gh" data-psbo="1" style="min-height:48px;flex:0 0 auto;width:auto;padding:0 16px;margin:0;color:#b42318;border-color:#fda29b">Bỏ câu</button>' : '') +
    '<button type="button" class="btn" data-psluu="' + (duyet ? 'dung' : 'cho_duyet') + '" style="min-height:48px;flex:1;margin:0">' + (duyet ? 'Lưu và cho dùng' : 'Lưu, gửi duyệt') + '</button></div>';
  var k = frame(moi ? 'Thêm câu hỏi' : 'Sửa câu hỏi', than, { footer: foot });
  var doc = function () {
    var q = k.querySelector('#psCauHoi'), g = k.querySelector('#psGt'); if (q) c.cau_hoi = q.value; if (g) c.giai_thich = g.value;
    k.querySelectorAll('[data-pslc]').forEach(function (i) { c['lua_chon_' + i.getAttribute('data-pslc')] = i.value; });
  };
  ccGanBam(k, async function (e) {
    var t;
    if ((t = e.target.closest('[data-psdap]'))) { doc(); c.dap_an = t.getAttribute('data-psdap'); scrPuCau(); return; }
    if ((t = e.target.closest('[data-psfde]'))) { doc(); c.chu_de = t.getAttribute('data-psfde'); scrPuCau(); return; }
    if ((t = e.target.closest('[data-psfkho]'))) { doc(); c.do_kho = t.getAttribute('data-psfkho'); scrPuCau(); return; }
    var luu = e.target.closest('[data-psluu]'), bo = e.target.closest('[data-psbo]');
    if (!luu && !bo) return;
    doc();
    if (psDang) return;
    if (luu) { var er = psKiem(c); if (er) { toast(er, 4500); return; } }
    /* Codex #861: bỏ câu đang dùng làm câu rời khỏi đề, người đang trả lời câu đó bị từ chối: hỏi trước. */
    if (bo) {
      psDang = 1;
      var dongY = await confirmSheet('Bỏ câu hỏi này?', 'Câu không còn ra đề cho các bạn. Câu vẫn giữ ở chip Đã bỏ để xem lại.', 'Bỏ câu', true);
      psDang = 0;
      if (!dongY) return;
    }
    psDang = 1;
    try {
      if (bo) await api('vagabond.dao_tao_soan.doi_trang_thai', { ma: c.ma, trang_thai: 'bo' });
      else await api('vagabond.dao_tao_soan.luu', { du_lieu: JSON.stringify(Object.assign({}, c, { trang_thai: luu.getAttribute('data-psluu') })) });
      toast(bo ? 'Đã bỏ câu hỏi.' : 'Đã lưu câu hỏi.', 3000);
      psDang = 0; back(); scrPuKho();
    } catch (er2) { psDang = 0; toast(errMsg(er2), 6000); }
  });
}
var psDanChu = '';
function scrPuDan() {
  var kq = psDocDan(psDanChu), duyet = psCoDuyet();
  var mau = 'Bánh kem lạnh bày quầy đủ 4 giờ thì cất ở đâu?\nA. Tủ mát sau, 2 đến 6 độ\nB. Tủ trưng bày\n*C. Kệ thường\nGiải thích: Quá 4 giờ phải về tủ mát sau.\nChủ đề: Bảo quản\nĐộ khó: Dễ';
  var than = '<div class="card" style="padding:12px 16px 16px">' +
    '<div style="font-size:14px;line-height:1.5">Mỗi câu một khối, cách nhau <b>một dòng trống</b>. Đặt dấu <b>*</b> trước đáp án đúng.</div>' +
    '<pre style="margin:10px 0;padding:12px;border-radius:12px;background:#f8fafc;font-size:13px;line-height:1.5;white-space:pre-wrap;font-family:inherit">' + h(mau.replace('*C.', '*C.')) + '</pre>' +
    '<textarea class="nt" id="psDanO" rows="9" placeholder="Dán các câu hỏi vào đây" style="min-height:200px;text-align:left;font-size:14px">' + h(psDanChu) + '</textarea>' +
    '<div id="psDanKq" style="margin-top:10px">' + psDanKqHtml(kq) + '</div></div>';
  var k = frame('Dán nhiều câu hỏi', than, { footer: '<button type="button" class="btn" data-psdanluu="1" style="min-height:48px">' + (duyet ? 'Thêm vào và cho dùng' : 'Thêm vào, gửi duyệt') + '</button>' });
  var o = k.querySelector('#psDanO');
  if (o) o.oninput = function () { psDanChu = o.value; var d = document.getElementById('psDanKq'); if (d) d.innerHTML = psDanKqHtml(psDocDan(psDanChu)); };
  ccGanBam(k, async function (e) {
    if (!e.target.closest('[data-psdanluu]') || psDang) return;
    var r = psDocDan(psDanChu);
    if (!r.cau.length) { toast('Chưa có câu nào đọc được.', 4000); return; }
    /* Codex #861: còn câu lỗi thì không thêm câu nào và giữ nguyên chữ đã dán để sửa. */
    if (r.loi.length) { toast('Còn ' + r.loi.length + ' câu lỗi, sửa xong rồi bấm lại. Chưa thêm câu nào.', 5000); return; }
    psDang = 1;
    try {
      var x = await api('vagabond.dao_tao_soan.nhap_nhieu', { cau: JSON.stringify(r.cau), trang_thai: duyet ? 'dung' : 'cho_duyet' });
      toast('Đã thêm ' + x.so + ' câu.', 3500); psDang = 0; psDanChu = ''; back(); scrPuKho();
    } catch (er) { psDang = 0; toast(errMsg(er), 6000); }
  });
}
function psDanKqHtml(r) {
  if (!r.cau.length && !r.loi.length) return '<div style="font-size:13px;color:var(--ui-text-2,#475467)">Chưa có chữ nào.</div>';
  return ccHang(ccChip('Đọc được ' + r.cau.length + ' câu', 'g') + (r.loi.length ? ccChip(r.loi.length + ' câu lỗi', 'r') : '')) +
    r.loi.map(function (x) { return '<div style="font-size:13px;color:#b42318;margin-top:6px;line-height:1.4">' + h(x) + '</div>'; }).join('');
}

/* v1130 B1: các khối con của Cài đặt nhân sự, Bộ phận và Nhân viên.
   Màn mới: không. Đề xuất sửa riêng; áp dụng qua sheet xem lại, không cấp vai. */
var QB = { cau: null, danh: null, loc: 'doi', tim: '', soDong: 20, mo: {}, nv: null, bp: null };
var QB_NUT = 'min-height:44px;font-size:14px;white-space:normal;overflow-wrap:anywhere;';
function qbNut(attr, chu, phu, khoa) {
  return '<button type="button" class="btn ' + (phu ? 'gh' : '') + '" ' + attr + (khoa ? ' disabled' : '') + ' style="' + QB_NUT + 'margin:6px 0">' + h(chu) + '</button>';
}
function qbKhung(id) { return '<div class="card" id="' + id + '" style="padding:12px 16px;font-size:14px;min-width:0;overflow-wrap:anywhere"></div>'; }
function qbLoi(k, e, thu) {
  if (!k) return;
  vgbVeGiuO(k, '<div role="alert" style="font-size:14px">' + h(errMsg(e)) + '</div>' + qbNut('data-qbthu', 'Thử lại', true));
  k.onclick = function (ev) { ev.stopPropagation(); if (ev.target.closest('[data-qbthu]')) thu(); };
}
async function qbCauHinh() { return await api('vagabond.quyen_bo_phan.xem', {}); }
function qbNhomO(ds) {
  var c = QB.cau, co = {};
  (ds || []).forEach(function (ma) { co[ma] = true; });
  return c.phan_he.map(function (ph) {
    var o = c.o.filter(function (x) { return co[x.ma] && x.phan_he === ph.ma; });
    return o.length ? '<div style="padding:8px 0;font-size:14px"><strong>' + h(ph.ten) + '</strong><ul style="padding-left:20px;margin:6px 0">' + o.map(function (x) { return '<li style="padding:4px 0">' + h(x.ten) + '</li>'; }).join('') + '</ul></div>' : '';
  }).join('') || '<div style="font-size:13px;padding:8px 0">Không có.</div>';
}
function qbLoc(ds, loc, tim) {
  return (ds || []).filter(function (r) {
    return (!tim || vgbKhop([r.ten, r.bo_phan], tim)) && (loc === 'tat' || (loc === 'doi' && (r.them.length || r.bot.length)) || (loc === 'them' && r.them.length) || (loc === 'bot' && r.bot.length) || (loc === 'chua' && r.chua_bo_phan));
  });
}
/* Màn con của scrNsCdGom: soạn và xem trước quyền theo bộ phận. */
async function scrQbDeXuat() {
  if (!coMoCaiDatNs()) return;
  QB.loc = 'doi'; QB.tim = ''; QB.soDong = 20; QB.mo = {};
  frame('Quyền theo bộ phận', qbKhung('qhTrang') + qbKhung('qbCaiDat'));
  qhTai();
  await qbCdTai(false);
}
async function qbSoanLai() {
  var k = document.getElementById('qbCaiDat');
  var hop = hopKhung('Soạn lại đề xuất', '<p style="font-size:14px">Chọn cách soạn lại. Bộ phận kiêm nhiệm giữ nguyên.</p>' +
    '<label style="display:flex;align-items:center;min-height:44px;font-size:14px"><input type="radio" id="qbSoanGiu" name="qbSoanLai" value="giu" checked>Giữ phần đã sửa tay</label>' +
    '<label style="display:flex;align-items:center;min-height:44px;font-size:14px"><input type="radio" id="qbSoanMoi" name="qbSoanLai" value="moi">Làm lại từ đầu</label>',
    qbNut('data-qbxacnhan', 'Soạn lại') + qbNut('data-qbhuy', 'Thôi', true));
  hop.box.onclick = async function (e) {
    if (e.target.closest('.x,[data-qbhuy]')) { hop.dong(); return; }
    if (e.target.closest('[data-qbxacnhan]')) {
      var reset = hop.box.querySelector('#qbSoanMoi').checked;
      hop.dong(); if (document.getElementById('qbCaiDat') === k) await qbCdTai(true, reset);
    }
  };
  hop.ov.onclick = function (e) { if (e.target === hop.ov) hop.dong(); };
}
async function qbCdTai(soan, reset) {
  var k = document.getElementById('qbCaiDat'); if (!k) return;
  var banDaXem = k.__qbBan;
  vgbVeGiuO(k, ccCho(soan ? 'Đang soạn đề xuất...' : 'Đang đọc đề xuất...'));
  try {
    var c = await qbCauHinh();
    if (soan) {
      var r = await api('vagabond.quyen_bo_phan.soan_de_xuat', { ban: banDaXem, tu_dau: reset ? 1 : 0 });
      QB.bao = (r.thong_bao ? r.thong_bao + ' ' : '') + (r.can_giam_doc ? 'Có phần quyền cần Giám đốc hoặc Chủ công ty xem. ' : '') +
        (r.bo_qua_chinh_minh ? 'Ngoại lệ của người đang soạn giữ nguyên; nhờ người có quyền khác xem.' : '');
      c = await qbCauHinh();
    }
    var danh = await api('vagabond.quyen_bo_phan.xem_truoc', {});
    if (danh.phien_ban !== c.phien_ban) throw new Error('Đề xuất vừa được sửa. Thử lại để xem cùng một phiên bản.');
    if (document.getElementById('qbCaiDat') !== k) return;
    QB.cau = c; QB.danh = danh;
    qbCdVe();
    qhTai();
  } catch (e) { if (document.getElementById('qbCaiDat') === k) qbLoi(k, e, function () { qbCdTai(false); }); }
}
function qbCdVe() {
  var k = document.getElementById('qbCaiDat'); if (!k) return;
  var c = QB.cau, ds = (QB.danh || {}).nguoi || [], khop = qbLoc(ds, QB.loc, QB.tim), loc = khop.slice(0, QB.soDong);
  k.__qbBan = QB.danh.phien_ban;
  var chips = [['doi', 'Có thay đổi'], ['tat', 'Tất cả'], ['chua', 'Chưa xếp bộ phận'], ['bot', 'Bị bớt'], ['them', 'Được thêm']].map(function (x) {
    return '<button type="button" data-qbloc="' + x[0] + '" aria-pressed="' + (QB.loc === x[0]) + '" style="' + QB_NUT +
      'flex:none;border-radius:24px;padding:8px 12px;border:1px solid #cbd5e1;background:' + (QB.loc === x[0] ? '#ccfbf1' : 'white') + '">' + h(x[1]) + ' ' + qbLoc(ds, x[0], '').length + '</button>';
  }).join('');
  var dong = loc.map(function (r, i) {
    var nhan = r.bao_ve ? 'Giữ nguyên' : r.them.length || r.bot.length ? (r.them.length ? 'Thêm ' + r.them.length : '') + (r.them.length && r.bot.length ? ', bớt ' + r.bot.length : r.bot.length ? 'Bớt ' + r.bot.length : '') : 'Không đổi';
    return '<div style="border-top:1px solid #eaecf0"><button type="button" data-qbdong="' + i + '" aria-expanded="' + !!QB.mo[r.user] + '" style="' + QB_NUT + 'width:100%;border:0;background:none;text-align:left;padding:10px 0;display:flex;align-items:center;gap:8px">' +
      '<span style="flex:1;min-width:0"><strong style="display:block">' + h(r.ten) + '</strong><span style="font-size:13px">' + h(r.bo_phan || 'Chưa xếp bộ phận') + '</span></span>' + ccChip(nhan, r.bot.length ? 'y' : r.them.length ? 'g' : 'x') + '</button>' +
      (QB.mo[r.user] ? '<div style="padding-bottom:12px">' + (r.bao_ve ? '<p style="font-size:13px">Người này giữ nguyên quyền hiện nay, không đổi theo bảng</p>' : '') + (r.cho_xem ? '<p style="font-size:13px">' + r.cho_xem + ' ngoại lệ do máy soạn, chờ xem.</p>' : '') +
        '<strong>Được thêm</strong>' + qbNhomO(r.them) + '<strong>Bị bớt</strong>' + qbNhomO(r.bot) + '</div>' : '') + '</div>';
  }).join('');
  vgbVeGiuO(k, '<div style="margin:8px 0">' + ccChip('Bảng đề xuất', 'y') + '</div>' +
    '<p>Bảng này là đề xuất. Sửa bảng không đổi bản đang áp dụng.</p>' + (c.da_soan ? qbNut('data-qbsoanlai', 'Soạn lại', true) : qbNut('data-qbsoan', 'Soạn đề xuất')) +
    (QB.bao ? '<p role="status" style="font-size:13px">' + h(QB.bao) + '</p>' : '') +
    '<div style="display:flex;flex-wrap:wrap;gap:8px;padding:4px 2px">' + chips + '</div>' +
    '<input class="nt" id="qbTimNguoi" type="search" placeholder="Tìm người hoặc bộ phận" value="' + h(QB.tim) + '" style="min-height:44px;font-size:15px;width:100%;box-sizing:border-box;margin:8px 0">' +
    (dong || '<div class="emp" style="font-size:14px">' + (!c.da_soan ? 'Chưa có đề xuất. Bấm Soạn đề xuất để bắt đầu.' : !ds.length ? 'Chưa có tài khoản nhân viên đang dùng.' : 'Không có người khớp bộ lọc.') + '</div>') +
    (khop.length > loc.length ? '<p style="font-size:13px">Đang hiện ' + loc.length + ' trên ' + khop.length + ' người.</p>' + qbNut('data-qbthemdong', 'Xem thêm ' + Math.min(20, khop.length - loc.length) + ' người', true) : ''));
  var tim = k.querySelector('#qbTimNguoi'); if (tim) tim.oninput = function () { QB.tim = tim.value; QB.soDong = 20; qbCdVe(); };
  k.onclick = async function (e) {
    e.stopPropagation(); var a;
    if ((a = e.target.closest('[data-qbloc]'))) { QB.loc = a.getAttribute('data-qbloc'); QB.soDong = 20; qbCdVe(); }
    else if (e.target.closest('[data-qbthemdong]')) { QB.soDong += 20; qbCdVe(); }
    else if ((a = e.target.closest('[data-qbdong]'))) { var r = loc[+a.getAttribute('data-qbdong')]; QB.mo[r.user] = !QB.mo[r.user]; qbCdVe(); }
    else if (e.target.closest('[data-qbxem]')) await qbCdTai(false);
    else if (e.target.closest('[data-qbsoan]')) await qbCdTai(true);
    else if (e.target.closest('[data-qbsoanlai]')) await qbSoanLai();
  };
}
function qbGiaiThich() {
  return '<p style="font-size:13px">Brief thiết kế, Kế hoạch marketing, Tài chính và Tìm khách sỉ giữ điều kiện theo người, không chọn ở bảng này. Các ô ai cũng vào luôn được giữ.</p>';
}
/* Khối con ngay trong chi tiết Bộ phận và người phụ trách. */
function qbBpChuaLuu() {
  if (QB.bp && (QB.bp.sua || QB.bp.dang)) { toast('Phần phân hệ được vào chưa lưu. Bấm Lưu đề xuất cho cấp này trước khi tiếp tục.', 5000); return true; }
  return false;
}
async function qbBpGan(ma, docLai) {
  var k = document.getElementById('qbBoPhan'); if (!k || !ma) return;
  if (!docLai && QB.bp && QB.bp.ma === ma) { QB.cau = QB.bp.cau; qbBpVe(); return; }
  vgbVeGiuO(k, ccCho('Đang đọc phân hệ được vào...'));
  try {
    var c = await qbCauHinh();
    if (document.getElementById('qbBoPhan') !== k) return;
    QB.cau = c;
    QB.bp = { cau: c, sua: false, ma: ma, cap: 'nhan_vien', dong: c.dong.slice(), ban: c.phien_ban, mo: {}, dang: false };
    qbBpVe();
  } catch (e) { if (document.getElementById('qbBoPhan') === k) qbLoi(k, e, function () { qbBpGan(ma); }); }
}
function qbBpVe() {
  var k = document.getElementById('qbBoPhan'), s = QB.bp, c = QB.cau; if (!k || !s) return;
  var chon = s.dong.filter(function (r) { return r.bo_phan === s.ma && r.cap === s.cap; }).map(function (r) { return r.ma_o; });
  var caps = c.cap.map(function (r) { return '<button type="button" data-qbcap="' + r.ma + '" aria-pressed="' + (s.cap === r.ma) + '" style="' + QB_NUT + 'padding:8px;border-radius:12px;border:1px solid #cbd5e1;background:' + (s.cap === r.ma ? '#ccfbf1' : 'white') + '">' + h(r.ten) + '</button>'; }).join('');
  var groups = c.phan_he.map(function (ph) {
    var oo = c.o.filter(function (o) { return o.phan_he === ph.ma && !o.chung && !o.theo_nguoi; });
    if (!oo.length) return '';
    var duoc = oo.filter(function (o) { return !o.bao_ve || c.giam_doc; });
    var all = duoc.length && duoc.every(function (o) { return chon.indexOf(o.ma) >= 0; });
    return '<div style="border-top:1px solid #eaecf0"><div style="display:flex;align-items:center;gap:8px;min-height:52px;position:relative;clear:both">' +
      '<label style="display:flex;align-items:center;justify-content:center;width:44px;flex:0 0 44px;height:52px;margin:0;padding:0;position:static"><input type="checkbox" data-qbph="' + ph.ma + '" aria-label="Chọn ' + h(ph.ten) + '" ' + (all ? 'checked ' : '') + (!c.da_soan || s.dang || !duoc.length ? 'disabled ' : '') + 'style="position:static;flex:none;width:24px;height:24px;margin:0"></label>' +
      '<button type="button" data-qbmo="' + ph.ma + '" style="' + QB_NUT + 'flex:1;text-align:left;border:0;background:none">' + h(ph.ten) + ' (' + oo.filter(function (o) { return chon.indexOf(o.ma) >= 0; }).length + '/' + oo.length + ') ›</button></div>' +
      (s.mo[ph.ma] ? oo.map(function (o) { return '<label style="display:flex;align-items:center;gap:12px;min-height:52px;font-size:14px;margin:0 0 4px 44px;padding:4px 8px;box-sizing:border-box;position:relative;clear:both"><input type="checkbox" data-qbo="' + o.ma + '" ' + (chon.indexOf(o.ma) >= 0 ? 'checked ' : '') + (!c.da_soan || s.dang || (o.bao_ve && !c.giam_doc) ? 'disabled ' : '') + 'style="position:static;flex:none;width:22px;height:22px;margin:0"><span>' + h(o.ten) + ((o.cung_o || []).length ? '<small style="display:block;font-size:13px">Cũng hiện ở ' + h(o.cung_o.join(', ')) + '</small>' : '') + (!o.thu_duoc ? '<small style="display:block;font-size:13px">Chưa thu được</small>' : '') + (o.bao_ve ? '<small style="display:block;font-size:13px">Chỉ Giám đốc hoặc Chủ công ty sửa</small>' : '') + '</span></label>'; }).join('') : '') + '</div>';
  }).join('');
  vgbVeGiuO(k, '<strong style="font-size:16px">Phân hệ được vào</strong><p>Bảng đề xuất. Quyền chỉ đổi khi Giám đốc áp dụng.</p>' +
    (!c.da_soan ? '<p>Soạn đề xuất trong Cài đặt nhân sự, nhóm Quyền trước khi sửa.</p>' : '') + '<div style="display:flex;gap:6px;flex-wrap:wrap">' + caps + '</div>' +
    '<p style="font-size:13px">Đây là bản xem trước, chưa ai bị đổi quyền.</p>' + groups + qbGiaiThich() +
    '<div id="qbBpLoi" role="alert"></div>' + qbNut('data-qbbpluu', s.dang ? 'Đang lưu...' : 'Lưu đề xuất cho cấp này', true, !c.da_soan || s.dang));
  k.onchange = function (e) {
    var a = e.target, ph = a.getAttribute('data-qbph'), ma = a.getAttribute('data-qbo');
    var ds = ph ? c.o.filter(function (o) { return o.phan_he === ph && !o.chung && !o.theo_nguoi && (!o.bao_ve || c.giam_doc); }).map(function (o) { return o.ma; }) : [ma];
    if ((!ph && !ma) || s.dang) return;
    s.sua = true;
    s.dong = s.dong.filter(function (r) { return !(r.bo_phan === s.ma && r.cap === s.cap && ds.indexOf(r.ma_o) >= 0); });
    if (a.checked) ds.forEach(function (ma) { s.dong.push({ bo_phan: s.ma, cap: s.cap, ma_o: ma }); });
    qbBpVe();
  };
  k.onclick = async function (e) {
    e.stopPropagation(); var a;
    if ((a = e.target.closest('[data-qbcap]'))) { if (a.getAttribute('data-qbcap') !== s.cap && qbBpChuaLuu()) return; s.cap = a.getAttribute('data-qbcap'); qbBpVe(); }
    else if ((a = e.target.closest('[data-qbmo]'))) { var ph = a.getAttribute('data-qbmo'); s.mo[ph] = !s.mo[ph]; qbBpVe(); }
    else if (e.target.closest('[data-qbbpluu]') && !s.dang) {
      s.dang = true; qbBpVe();
      try {
        var r = await api('vagabond.quyen_bo_phan.luu_bo_phan', { bo_phan: s.ma, cap: s.cap, cac_o: JSON.stringify(chon), ban: s.ban });
        if (QB.bp !== s) return;
        s.sua = false; s.ban = r.phien_ban; toast('Đã lưu đề xuất. Quyền hiện tại giữ nguyên.');
      } catch (err) { if (QB.bp !== s) return; s.dang = false; qbBpVe(); qbLoi(document.getElementById('qbBpLoi'), err, function () { qbBpGan(s.ma, true); }); return; }
      s.dang = false; qbBpVe();
    }
  };
}
/* Chi tiết người mở ngay trong Nhân viên, không thêm tuyến hoặc màn mới. */
async function qbNvMo(r) {
  if (QB.hop) QB.hop.dong();
  QB.nv = { r: r }; QB.hop = hopKhung(r.ho_ten || 'Quyền của nhân viên', qbKhung('qbNhanVien'), '');
  var hop = QB.hop;
  hop.box.onclick = function (e) { if (e.target.closest('.x')) { hop.dong(); QB.nv = null; } };
  hop.ov.onclick = function (e) { if (e.target === hop.ov) { hop.dong(); QB.nv = null; } };
  var k = document.getElementById('qbNhanVien'); if (!k) return;
  vgbVeGiuO(k, ccCho('Đang đọc phân công quyền...'));
  try {
    var c = await qbCauHinh();
    var p = await api('vagabond.quyen_bo_phan.xem_nguoi', { ho_so: r.ho_so || '', nhan_vien: r.nhan_vien || '' });
    if (document.getElementById('qbNhanVien') !== k) return;
    if (p.phien_ban !== c.phien_ban) throw new Error('Đề xuất vừa được sửa. Thử lại để xem cùng một phiên bản.');
    QB.cau = c;
    QB.nv = { r: r, p: p, dang: false }; qbNvVe();
    k.scrollIntoView({ block: 'start', behavior: 'smooth' });
  } catch (e) { if (document.getElementById('qbNhanVien') === k) qbLoi(k, e, function () { qbNvMo(r); }); }
}
function qbNvVe() {
  var k = document.getElementById('qbNhanVien'), s = QB.nv; if (!k || !s || !s.p) return;
  var p = s.p, c = QB.cau, khoa = p.tu_sua || !p.sua_duoc || !p.da_soan || s.dang;
  var tenCap = function (ma) { return (c.cap.filter(function (x) { return x.ma === ma; })[0] || {}).ten || 'Nhân viên'; };
  var kn = p.kiem_nhiem.map(function (r, i) { return '<div style="border-top:1px solid #eaecf0;padding:8px 0"><strong>' + h(r.bo_phan) + '</strong>' +
    qbNut('data-qbnvcap="' + i + '"', tenCap(r.cap), true, khoa) + qbNut('data-qbnvbo="' + i + '"', 'Bỏ bộ phận kiêm nhiệm', true, khoa) + '</div>'; }).join('');
  var nl = p.ngoai_le.map(function (r, i) { var o = c.o.filter(function (x) { return x.ma === r.ma_o; })[0];
    var bo = '<button type="button" data-qbnlbo="' + i + '"' + (khoa || (o.bao_ve && !c.giam_doc) ? ' disabled' : '') + ' style="min-height:44px;font-size:13px;float:right;border:0;background:none;padding:8px">Bỏ ngoại lệ</button>';
    return '<div style="border-top:1px solid #eaecf0;padding:10px 0;font-size:14px;display:flow-root">' + bo + '<strong>' + h(r.cach + ': ' + (o || {}).ten) + '</strong>' +
      '<p style="margin:6px 0">' + h(r.ly_do) + '</p><div style="font-size:13px">' + h(r.ten_nguoi_cap || 'Người phụ trách') + ' · ' + h(hsDmy(r.luc_cap) || 'Chưa lưu') +
      (r.may_soan ? ' · Máy soạn, chờ xem' : '') + '</div>' + '' + '</div>'; }).join('');
  vgbVeGiuO(k,
    '<p>Bảng đề xuất. Quyền chỉ đổi khi Giám đốc áp dụng.</p><p>Bộ phận chính: ' + h(p.bo_phan || 'Chưa xếp bộ phận') + ' · ' + h(tenCap(p.cap)) + '</p>' +
    (p.bao_ve ? '<p>Người này giữ nguyên quyền hiện nay, không đổi theo bảng</p>' : p.tu_sua ? '<p>Không tự sửa phân công quyền hoặc ngoại lệ của mình.</p>' : !p.sua_duoc ? '<p>Chỉ Giám đốc hoặc Chủ công ty sửa phần quyền này.</p>' : !p.da_soan ? '<p>Soạn đề xuất ở Cài đặt nhân sự trước khi sửa.</p>' : '') +
    '<h3 style="font-size:14px;margin:20px 0 12px">Bộ phận kiêm nhiệm</h3>' + (kn || '<p>Chưa có bộ phận kiêm nhiệm.</p>') + qbNut('data-qbnvthem', 'Chọn bộ phận kiêm nhiệm', true, khoa) +
    '<h3 style="font-size:14px;margin:20px 0 12px">Ngoại lệ theo người</h3>' + (nl || '<p>Chưa có ngoại lệ.</p>') + qbNut('data-qbnlthem', 'Thêm ngoại lệ', true, khoa) + qbGiaiThich() +
    qbNut('data-qbnvluu', s.dang ? 'Đang lưu...' : 'Lưu đề xuất của người này', false, khoa) + '<div id="qbNvLoi" role="alert"></div>');
  k.onclick = async function (e) {
    e.stopPropagation(); var a;
    if (khoa) return;
    if (e.target.closest('[data-qbnvthem]')) {
      sheet('Bộ phận kiêm nhiệm', c.bo_phan.filter(function (x) { return x.ma !== p.bo_phan && !p.kiem_nhiem.some(function (r) { return r.bo_phan === x.ma; }); }).map(function (x) { return { value: x.ma, label: x.ten }; }), '', function (x) { p.kiem_nhiem.push({ bo_phan: x.value, cap: 'nhan_vien' }); qbNvVe(); }, 'tim');
    } else if ((a = e.target.closest('[data-qbnvbo]'))) { p.kiem_nhiem.splice(+a.getAttribute('data-qbnvbo'), 1); qbNvVe(); }
    else if ((a = e.target.closest('[data-qbnvcap]'))) {
      var i = +a.getAttribute('data-qbnvcap'); sheet('Cấp quản lý tại bộ phận này', c.cap.map(function (x) { return { value: x.ma, label: x.ten }; }), p.kiem_nhiem[i].cap, function (x) { p.kiem_nhiem[i].cap = x.value; qbNvVe(); });
    } else if ((a = e.target.closest('[data-qbnlbo]'))) { p.ngoai_le.splice(+a.getAttribute('data-qbnlbo'), 1); qbNvVe(); }
    else if (e.target.closest('[data-qbnlthem]')) qbNlThem();
    else if (e.target.closest('[data-qbnvluu]')) {
      s.dang = true; qbNvVe();
      try {
        var r = await api('vagabond.quyen_bo_phan.luu_nguoi', { user: p.user, kiem_nhiem: JSON.stringify(p.kiem_nhiem), ngoai_le: JSON.stringify(p.ngoai_le), ban: p.phien_ban });
        if (document.getElementById('qbNhanVien') !== k || QB.nv !== s) return;
        p.phien_ban = r.phien_ban; toast('Đã lưu đề xuất. Quyền hiện tại giữ nguyên.'); await qbNvMo(s.r);
      } catch (err) { if (document.getElementById('qbNhanVien') !== k || QB.nv !== s) return; s.dang = false; qbNvVe(); qbLoi(k.querySelector('#qbNvLoi'), err, function () { qbNvMo(s.r); }); }
    }
  };
}
function qbNlThem() {
  var p = QB.nv.p, c = QB.cau;
  sheet('Chọn ô đặt ngoại lệ', c.o.filter(function (x) { return !x.chung && !x.theo_nguoi && (!x.bao_ve || c.giam_doc) && !p.ngoai_le.some(function (r) { return r.ma_o === x.ma; }); }).map(function (x) { return { value: x.ma, label: x.ten }; }), '', function (o) {
    sheet('Thêm hoặc bớt trong đề xuất', [{ value: 'Thêm', label: 'Thêm ô' }, { value: 'Bớt', label: 'Bớt ô' }], '', function (it) {
      var k = document.getElementById('qbNhanVien');
      var form = document.createElement('div'); form.id = 'qbLyDo';
      form.innerHTML = '<label style="font-size:14px">Lý do ngoại lệ<textarea id="qbLyDoText" class="nt" maxlength="500" style="min-height:88px;font-size:15px;width:100%;box-sizing:border-box"></textarea></label>' + qbNut('data-qbnhanlydo', 'Ghi vào đề xuất') + qbNut('data-qbthoi', 'Thôi', true);
      k.appendChild(form);
      form.onclick = function (e) {
        e.stopPropagation();
        if (e.target.closest('[data-qbthoi]')) { form.remove(); return; }
        if (e.target.closest('[data-qbnhanlydo]')) {
          var ly = form.querySelector('#qbLyDoText').value.trim(); if (!ly) { toast('Ghi lý do ngoại lệ.'); return; }
          p.ngoai_le.push({ ma_o: o.value, cach: it.value, ly_do: ly }); qbNvVe();
        }
      };
    });
  }, 'tim');
}

/* Màn con của scrQbDeXuat: xem lại, áp dụng và lịch sử quyền. */
var QH = { trang: null, hop: null, lan: 0 };
async function qhTai() {
  var k = document.getElementById('qhTrang'); if (!k) return;
  var lan = ++QH.lan;
  k.innerHTML = ccCho('Đang đọc trạng thái...');
  try {
    var s = await api('vagabond.quyen_hieu_luc.trang_thai', {});
    if (document.getElementById('qhTrang') !== k || lan !== QH.lan) return;
    QH.trang = s;
    var ngay = s.luc ? s.luc.slice(8,10) + '/' + s.luc.slice(5,7) : '';
    var chu = s.su_co ? 'Bản đang chạy bị lỗi, bấm để tắt' : s.ban ? (s.de_xuat_da_doi ? 'Đang áp dụng, bảng đã sửa thêm: xem và áp dụng lại' : 'Đang áp dụng từ ' + ngay + ', ' + s.so_muc + ' mục') : s.da_tung_bat ? 'Đã tắt' : 'Chưa áp dụng cho ai';
    vgbVeGiuO(k, '<strong>' + h(chu) + '</strong>' + (s.chua_co_trong_ban ? '<p>' + s.chua_co_trong_ban + ' người mới đang dùng quyền theo gói cũ</p>' : '') +
      '<div style="display:flex;gap:8px;margin-top:8px">' + (s.duoc_ap_dung ? qbNut('data-qhap', s.su_co ? 'Tắt áp dụng' : 'Áp dụng', !!(s.ban && !s.su_co && !s.de_xuat_da_doi && !s.chua_co_trong_ban)) : '') + qbNut('data-qhls', 'Lịch sử', true) + '</div>');
    k.onclick = function(e) { if(e.target.closest('[data-qhap]')) qhMo(s.su_co ? 'Tắt' : 'Áp dụng'); else if(e.target.closest('[data-qhls]')) qhLichSu(); };
  } catch(e) { if(document.getElementById('qhTrang') === k && lan === QH.lan) qbLoi(k,e,qhTai); }
}
function qhKhoa() { return 'qh-' + Date.now().toString(36) + '-' + Array.from(crypto.getRandomValues(new Uint32Array(4))).map(function(x){return x.toString(36);}).join(''); }
function qhHop(ten, html) {
  if(QH.hop) QH.hop.dong();
  var hop=hopKhung(ten,html,'');QH.hop=hop;
  hop.box.addEventListener('click',function(e){if(e.target.closest('.x')){hop.dong();if(QH.hop===hop)QH.hop=null;}});
  hop.ov.onclick=function(e){if(e.target===hop.ov){hop.dong();if(QH.hop===hop)QH.hop=null;}};
  return hop;
}
async function qhMo(loai, lan, bao, lyDo) {
  var host = document.getElementById('qhTrang'); if (!host) return;
  var hop = qhHop(loai === 'Áp dụng' ? 'Xem lại trước khi áp dụng' : loai === 'Tắt' ? 'Tắt áp dụng' : 'Quay lại bản trước', '<div id="qhXem">' + ccCho('Đang xem lại...') + '</div>');
  function con() { return QH.hop === hop && document.getElementById('qhTrang') === host && document.getElementById('qhXem'); }
  try {
    var p = await api('vagabond.quyen_hieu_luc.xem_truoc', {loai:loai,lan:lan || '',ly_do:lyDo || ''});
    if (!con()) return;
    var key = qhKhoa(), loc = 'tat', tim = '', so = 20, dang = false, lyNhap = lyDo || '';
    var ds = p.nguoi || [], them = ds.filter(function(r){return r.them.length;}), bot = ds.filter(function(r){return r.bot.length;}), doi = ds.filter(function(r){return r.them.length || r.bot.length;});
    function muc(a) { return (a || []).map(function(m){return h((p.ten_muc || {})[m] || 'Mục không còn dùng');}).join(', '); }
    function ve() {
      if(!con()) return;
      var k = document.getElementById('qhXem');
      var rows = doi.filter(function(r){return (loc === 'tat' || r[loc].length) && (!tim || vgbKhop([r.ten],tim));});
      var rest = ds.filter(function(r){return (r.chua_them || []).length || (r.chua_bot || []).length;});
      var nut = loai === 'Áp dụng' ? (doi.length ? 'Áp dụng cho ' + doi.length + ' người' : 'Áp dụng, không ai đổi quyền') : loai === 'Tắt' ? 'Tắt áp dụng' : 'Quay lại bản này';
      vgbVeGiuO(k, '<p>' + them.length + ' người được thêm, ' + bot.length + ' bị bớt, ' + (ds.length-doi.length) + ' không đổi.</p>' +
        '<p>Chỉ đổi quyền vào '+p.so_muc+' mục này. Quyền lập, duyệt, chi giữ nguyên.</p>' +
        (loai==='Tắt'?'<p>Quyền trở về như theo gói đang có. Máy vẫn không tự cấp lại quyền đã gỡ.</p>':'') +
        (bao ? '<p role="status">' + h(bao) + '</p>' : '') +
        '<div style="display:flex;gap:8px;flex-wrap:wrap">' + [['tat','Tất cả',doi.length],['them','Thêm',them.length],['bot','Bớt',bot.length]].map(function(a){return '<button class="btn gh" data-qhloc="'+a[0]+'" aria-pressed="'+(loc===a[0])+'" style="'+QB_NUT+'width:auto;background:'+(loc===a[0]?'#ccfbf1':'white')+'">'+a[1]+' '+a[2]+'</button>';}).join('') + '</div>' +
        (doi.length > 8 ? '<input id="qhTim" class="nt" type="search" placeholder="Tìm người" style="min-height:44px;font-size:14px;margin-top:8px" value="'+h(tim)+'">' : '') +
        (rows.slice(0,so).map(function(r){return '<div style="padding:12px 0;border-bottom:1px solid #eee;min-height:44px"><strong>'+h(r.ten)+'</strong>'+(r.them.length?'<p>'+ccChip('Thêm','g')+' '+muc(r.them)+'</p>':'')+(r.bot.length?'<p>'+ccChip('Bớt','r')+' '+muc(r.bot)+'</p>':'')+'</div>';}).join('') || '<p>Không có người thay đổi trong bộ lọc này.</p>') +
        (rows.length>so?qbNut('data-qhthem','Xem thêm 20 người',true):'') +
        (!rest.length ? '' : '<details><summary style="min-height:44px;padding:12px 0">Chưa áp dụng trong đợt này ('+rest.length+' người)</summary>'+rest.map(function(r){return '<p><strong>'+h(r.ten)+'</strong><br>Thêm: '+(muc(r.chua_them)||'Không có')+'<br>Bớt: '+(muc(r.chua_bot)||'Không có')+'</p>';}).join('')+'</details>') +
        (loai==='Tắt'?'<label>Lý do (không bắt buộc)<textarea id="qhLyDo" class="nt" style="font-size:14px;min-height:66px">'+h(lyNhap)+'</textarea></label>':'') +
        '<p>Người dùng khác nhận quyền khi mở lại app.</p><div id="qhLoi" role="alert"></div><div style="position:sticky;bottom:-24px;background:#fff;padding:8px 0 24px;margin-bottom:-24px">'+qbNut('data-qhghi',dang?'Đang gửi...':nut,false,dang)+'</div>');
      var reasonInput=k.querySelector('#qhLyDo'); if(reasonInput) reasonInput.oninput=function(){lyNhap=reasonInput.value;};
      var inp=k.querySelector('#qhTim'); if(inp) inp.oninput=function(){tim=inp.value;so=20;ve();};
      k.onclick=async function(e) {
        var a=e.target.closest('[data-qhloc]'); if(a){loc=a.getAttribute('data-qhloc');so=20;ve();return;}
        if(e.target.closest('[data-qhthem]')){so+=20;ve();return;}
        if(!e.target.closest('[data-qhghi]') || dang) return;
        var reason=k.querySelector('#qhLyDo'), val=reason?reason.value.trim():'';
        dang=true;ve();
        if(!await xacNhan('Xác nhận '+nut.toLowerCase()+'?',loai,nut)){dang=false;ve();return;}
        if(!con()) return;
        try {
          var args={phien_ban:p.phien_ban,the_he:p.the_he,ma_xem:p.ma_xem,khoa_bam:key};
          if(loai!=='Áp dụng') args.ly_do=val;
          if(loai==='Quay lại') args.lan=lan;
          await api('vagabond.quyen_hieu_luc.'+(loai==='Áp dụng'?'ap_dung':loai==='Tắt'?'tat':'quay_lai'),args);
          if(!con()) return;
          hop.dong();QH.hop=null;toast('Đã '+loai.toLowerCase()+'. Người dùng khác nhận quyền khi mở lại app.');qhTai();
        } catch(err) {
          if(!con()) return;
          dang=false;
          if(/Xem lại trước khi áp dụng/.test(errMsg(err))){qhMo(loai,lan,'Bảng vừa có thay đổi, xem lại rồi bấm áp dụng',val);return;}
          ve();document.getElementById('qhLoi').textContent=errMsg(err);
        }
      };
    }
    ve();
  } catch(e) { if(con()) qbLoi(document.getElementById('qhXem'),e,function(){qhMo(loai,lan,bao,lyDo);}); }
}
async function qhLichSu() {
  var host=document.getElementById('qhTrang'), hop=qhHop('Lịch sử quyền','<div id="qhSu">'+ccCho('Đang đọc lịch sử...')+'</div>');
  try {
    var ds=await api('vagabond.quyen_hieu_luc.lich_su',{});
    if(QH.hop!==hop || document.getElementById('qhTrang')!==host || !document.getElementById('qhSu'))return;
    var k=document.getElementById('qhSu');
    vgbVeGiuO(k,(ds.map(function(r,i){return '<div style="padding:12px 0;min-height:44px;border-bottom:1px solid #eee"><strong>'+h(r.loai)+'</strong><p>'+h(r.ten_nguoi)+' · '+h(String(r.luc||'').slice(8,10)+'/'+String(r.luc||'').slice(5,7)+' '+String(r.luc||'').slice(11,16))+'</p>'+(r.loai==='Áp dụng' && QH.trang.duoc_ap_dung && r.name!==QH.trang.ban?qbNut('data-qhquay="'+i+'"','Quay lại bản này',true):'')+'</div>';}).join('')||'<p>Chưa có lần áp dụng nào.</p>')+(QH.trang.duoc_ap_dung?qbNut('data-qhtat','Tắt áp dụng',true):''));
    k.onclick=function(e){var a=e.target.closest('[data-qhquay]');if(a)qhMo('Quay lại',ds[+a.getAttribute('data-qhquay')].name);else if(e.target.closest('[data-qhtat]'))qhMo('Tắt');};
  }catch(e){if(QH.hop===hop && document.getElementById('qhTrang')===host && document.getElementById('qhSu'))qbLoi(document.getElementById('qhSu'),e,qhLichSu);}
}
