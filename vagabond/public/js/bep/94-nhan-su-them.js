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
    { t: 'Mục hồ sơ bắt buộc và ẩn', p: 'Căn cước, tài khoản nhận lương, học vấn, giấy khám sức khoẻ', tu: 'bat buoc an cccd bang cap', mo: function () { go(scrNsCaiDat); } },
    { t: 'Nén ảnh và hạn giữ giấy tờ', p: 'Giữ 30 ngày sau khi nghỉ việc rồi xoá', tu: 'nen anh xoa giay to nghi viec', mo: function () { go(scrNsCaiDat); } }] },
  { k: 'thu_viec', i: '📝', t: 'Thử việc', muc: [
    { t: 'Tiêu chí đánh giá thử việc', p: 'Trưởng bộ phận chấm theo các tiêu chí này', tu: 'tieu chi danh gia', mo: function () { go(scrNsCaiDat); } },
    { t: 'Nhắc đánh giá', p: 'Nhắc trước ngày hết thử việc', tu: 'nhac het thu viec', mo: function () { go(scrNsCaiDat); } }] },
  { k: 'diem', i: '📍', t: 'Điểm làm', muc: [
    { t: 'Điểm làm và Wifi công ty', p: 'Tên Wifi, địa chỉ mạng, toạ độ, bán kính', tu: 'wifi mang toa do ban kinh vi tri', mo: function () { nsgMoCdc('diem'); } }] },
  { k: 'ca', i: '🕘', t: 'Ca và lịch', muc: [
    { t: 'Ca làm việc', p: 'Giờ vào, giờ ra, số người cần, bộ phận', tu: 'ca full sang toi gio', mo: function () { nsgMoCdc('ca'); } },
    { t: 'Mẫu lịch', p: 'Các mẫu đã lưu để xếp ca nhanh', tu: 'mau lich tuan thuong tuan le xep ca', moi: 1, mo: function () { go(scrXepLich); } }] },
  { k: 'cham', i: '✅', t: 'Chấm công', muc: [
    { t: 'Cách kiểm khi chấm', p: 'Wifi công ty, vị trí, thiết bị đúng, chụp ảnh', tu: 'khuon mat thiet bi anh', mo: function () { nsgMoCdc('cham'); } },
    { t: 'Tính công', p: 'Theo giờ ca hay giờ chấm, ca nối tiếp, ca phát sinh', tu: 'tinh cong gio quan ly sua', mo: function () { nsgMoCdc('tinh'); } },
    { t: 'Nhắc quên chấm công', p: 'Nhắc qua Zalo khi tới giờ ca mà chưa chấm', tu: 'nhac quen cham zalo', moi: 1, mo: function () { nsgMoCdc('cham'); } },
    { t: 'Bảng công', p: 'Hạn quản lý sửa giờ, sau khi khoá kỳ', tu: 'bang cong khoa ky sua gio', mo: function () { nsgMoCdc('bang'); } }] },
  { k: 'yc', i: '📨', t: 'Yêu cầu và nghỉ', muc: [
    { t: 'Yêu cầu và duyệt', p: 'Xin đi muộn, Xin về sớm tối đa mỗi tháng, số cấp duyệt', tu: 'di muon ve som han muc 3 lan duyet', mo: function () { nsgMoCdc('yc'); } },
    { t: 'Loại nghỉ', p: 'Phép năm, nghỉ không lương: số ngày mỗi năm, mỗi tháng', tu: 'phep nam nghi khong luong ngay', mo: function () { nsgMoCdc('loai_nghi'); } }] },
  { k: 'bp', i: '👥', t: 'Bộ phận', muc: [
    { t: 'Bộ phận và người phụ trách', p: 'Ai thuộc bộ phận nào, ai duyệt yêu cầu', tu: 'bo phan phu trach quay bep', mo: function () { nsgMoCdc('bp'); } }] },
  { k: 'quyen', i: '🔐', t: 'Quyền', muc: [
    { t: 'Quyền nhân sự', p: 'Ai được dùng Cấp quản lý duyệt đơn, Xếp lịch, Bảng chấm công, Nhân viên', tu: 'phan quyen gan quyen duyet don', mo: function () { go(scrQuyenNs); } }] },
  { k: 'hh', i: '💰', t: 'Hoa hồng và thưởng', muc: [
    { t: 'Bảng chỉ tiêu KPI', p: 'Trọng số từng vai, sàn, mốc và ô thử tính', tu: 'kpi chi tieu trong so thu tinh', mo: function () { go(scrKPICau); } }] }
];
var nsgS = { tim: '', kq: null };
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
    if (!q || nsgBoDau(n.t).indexOf(q) >= 0) return { nhom: n, muc: n.muc.slice() };
    return { nhom: n, muc: n.muc.filter(function (m) { return nsgBoDau(m.t + ' ' + m.p + ' ' + m.tu).indexOf(q) >= 0; }) };
  }).filter(function (x) { return x.muc.length; });
}
async function scrNsCdGom() {
  var td = 'Cài đặt nhân sự';
  if (!coQuyenCaiDatNs()) { frame(td, '<div class="emp"><div class="e1">🔒</div><div>Cài đặt nhân sự chỉ mở cho Kế toán và giám đốc.</div></div>'); return; }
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
function nsgVe() {
  var tinh = (nsgS.kq || {}).tinh || {}, ds = nsgLoc(NSG_NHOM, nsgS.tim);
  var dem = nsgDem(NSG_NHOM, tinh);
  var dau = '<div class="card" style="padding:12px;display:flex;flex-direction:column;gap:9px">' +
    '<input class="nt" id="nsgTim" type="search" placeholder="Tìm cài đặt: wifi, phép năm, hoa hồng..." value="' + h(nsgS.tim) + '" style="height:46px;text-align:left;font-size:15px;font-weight:400;padding:0 14px">' +
    ccNhanHang('Tình trạng') + ccHang(ccChip('Đã khai ' + dem.da, 'g') + ccChip('Còn thiếu ' + dem.thieu, 'r') + ccChip('Chưa khai ' + dem.chua, 'x')) +
    ccNhanHang('Nhảy tới nhóm') + ccHang(NSG_NHOM.map(function (n) { return ccNutChip('data-nsgtoi="' + n.k + '"', n.i + ' ' + n.t, null, false, '#0f2b46'); }).join('')) + '</div>';
  var than = ds.length ? ds.map(function (x) {
    var n = x.nhom, t = tinh[n.k] || ['Chưa khai', 'x'];
    return '<div class="card" id="nsgN_' + n.k + '" style="padding:4px 16px 6px"><div style="display:flex;flex-direction:row;align-items:center;gap:10px;min-height:52px">' +
      '<span aria-hidden="true" style="font-size:22px;width:30px;text-align:center">' + n.i + '</span><div style="flex:1;min-width:0;font-size:16px;font-weight:700">' + h(n.t) + '</div>' + ccChip(t[0], t[1]) + '</div>' +
      x.muc.map(function (m) {
        return '<div role="button" tabindex="0" data-phim="1" data-nsgmo="' + n.k + ':' + n.muc.indexOf(m) + '" style="display:flex;flex-direction:row;align-items:center;gap:10px;min-height:60px;padding:8px 0;border-top:1px solid #f2f4f7;cursor:pointer">' +
          '<div style="flex:1;min-width:0"><div style="font-size:15px;font-weight:700">' + h(m.t) + (m.moi ? ' ' + ccChip('Mới', 'b') : '') + '</div>' +
          '<div style="font-size:13px;color:var(--ui-text-2,#475467);line-height:1.4">' + h(m.p) + '</div></div><span aria-hidden="true" style="font-size:18px;color:#475467">›</span></div>';
      }).join('') + '</div>';
  }).join('') : '<div class="emp"><div class="e1">🔎</div><div class="e2">Không thấy cài đặt nào khớp "' + h(nsgS.tim) + '"</div><div class="e3">Thử gõ ngắn hơn, ví dụ "phép" hoặc "wifi".</div></div>';
  var k = frame('Cài đặt nhân sự', dau + than + '<div style="font-size:13px;color:var(--ui-text-2,#475467);margin:6px 16px 20px;line-height:1.5">Chỉ giám đốc và Kế toán sửa được. Mỗi lần sửa ghi lại người sửa, giờ sửa, giá trị cũ và mới.</div>');
  var o = k.querySelector('#nsgTim');
  if (o) o.oninput = function () { nsgS.tim = o.value; nsgVe(); var o2 = document.getElementById('nsgTim'); if (o2) { o2.focus(); o2.setSelectionRange(o2.value.length, o2.value.length); } };
  k.onclick = function (e) {
    var t;
    if ((t = e.target.closest('[data-nsgtoi]'))) { var d = document.getElementById('nsgN_' + t.getAttribute('data-nsgtoi')); if (d) d.scrollIntoView({ block: 'start', behavior: 'smooth' }); return; }
    if ((t = e.target.closest('[data-nsgmo]'))) { var p = t.getAttribute('data-nsgmo').split(':'); var n = NSG_NHOM.filter(function (x) { return x.k === p[0]; })[0]; if (n && n.muc[+p[1]]) n.muc[+p[1]].mo(); }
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
    ccNhanHang('Tình trạng bộ phận') + ccHang(ccNutChip('data-bcloc=""', 'Tất cả', bp.length, !s.loc, '#0f2b46') + ccNutChip('data-bcloc="can"', 'Cần xem', can, s.loc === 'can', '#b42318') + ccNutChip('data-bcloc="on"', 'Ổn', bp.length - can, s.loc === 'on', '#15803d')) +
    ccNhanHang('Điểm làm') + ccHang(ccNutChip('data-bcdiem=""', 'Mọi điểm', null, !s.diem, '#0d9488') + (kq.ds_diem || []).map(function (d) { return ccNutChip('data-bcdiem="' + h(d.ma) + '"', d.ten, null, s.diem === d.ma, '#0d9488'); }).join('')) +
    ccNhanHang('Tháng') + ccHang((kq.ds_thang || []).map(function (m) { return ccNutChip('data-bcthang="' + h(m.k) + '"', m.ten, null, s.thang === m.k, '#4338ca'); }).join('')) + '</div>';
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
