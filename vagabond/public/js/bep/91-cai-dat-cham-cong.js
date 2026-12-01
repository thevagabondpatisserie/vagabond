/* ==================== v703 Cài đặt chấm công (bản vẽ Cài đặt nhân sự 2 tới 6) ====================

Anh Việt chốt 28/11/2026: mọi phần nhân sự tự cài được, chỉ Kế toán và giám đốc. Bảy nhóm:
Điểm làm, Ca làm việc, Loại nghỉ, Chấm công, Tính công, Yêu cầu và duyệt, Bộ phận (người phụ
trách), Bảng công. Mặc định lấy giá trị iPOS của tiệm. Địa chỉ mạng chỉ hiện "Đã khai". Số 0
và ô để trống là hai giá trị khác nhau, ghi rõ dưới từng ô. Mỗi nhóm lưu riêng, có số phiên
bản (người khác vừa lưu thì báo mở lại). Máy chủ kiểm lại mọi ô (cham_cong.kiem_cai_dat). */

var cdcKq = null, cdcS = { nhom: '', sua: null, i: -1 }, cdcNguoi = null;
var CDC_NHOM = [
  { k: 'diem', t: 'Điểm làm', p: 'Địa chỉ mạng công ty, vị trí, bán kính, phụ trách quầy', i: '📍' },
  { k: 'ca', t: 'Ca làm việc', p: 'Giờ ca, nghỉ giữa ca, được phép đi muộn, về sớm, hệ số công', i: '🕘' },
  { k: 'loai_nghi', t: 'Loại nghỉ', p: 'Phép năm, nghỉ không lương: số ngày mỗi năm, tối đa mỗi tháng', i: '🌙' },
  { k: 'cham', t: 'Chấm công', p: 'Cách kiểm, chụp ảnh, thiết bị, giờ cho phép chấm', i: '🕘' },
  { k: 'tinh', t: 'Tính công', p: 'Tính theo giờ ca hay giờ chấm, giờ quản lý sửa, ca nối tiếp, ca phát sinh', i: '🧮' },
  { k: 'yc', t: 'Yêu cầu và duyệt', p: 'Cho gửi, tối đa mỗi tháng, gửi trước, số cấp duyệt', i: '✅' },
  { k: 'bp', t: 'Bộ phận', p: 'Người phụ trách duyệt yêu cầu của bộ phận', i: '👥' },
  { k: 'bang', t: 'Bảng công', p: 'Hạn quản lý sửa giờ sau tuần, sau khi khoá kỳ', i: '📋' }
];
var CDC_THEO_CA = [['muon_trong', 'Đi muộn trong mức cho phép'], ['som_trong', 'Về sớm trong mức cho phép'], ['muon_qua', 'Đi muộn quá mức'], ['som_qua', 'Về sớm quá mức']];

/* THUẦN: mã mới không trùng cho điểm, ca, loại nghỉ (chữ thường, không dấu). */
function cdcMa(ten, ds) {
  var g = vgbChuan(ten || 'muc').replace(/[^a-z0-9]+/g, '-').replace(/^-+|-+$/g, '').slice(0, 30) || 'muc', m = g, i = 2;
  var co = {}; (ds || []).forEach(function (x) { co[x.ma] = 1; });
  while (co[m]) m = g + '-' + (i++);
  return m;
}

async function scrCdCc() {
  if (!coQuyenCaiDatNs()) { frame('Cài đặt chấm công', '<div class="emp"><div class="e1">🔒</div><div>Cài đặt chấm công chỉ mở cho Kế toán và giám đốc.</div></div>'); return; }
  frame('Cài đặt chấm công', ccCho('Đang đọc cài đặt...'));
  try { cdcKq = await api('vagabond.cham_cong.cai_dat_xem', {}); }
  catch (e) { frame('Cài đặt chấm công', ccLoi(errMsg(e))); return; }
  cdcS = { nhom: '', sua: null, i: -1 };
  cdcVe();
}

function cdcTinh(k) {
  var tt = (cdcKq || {}).tinh_trang || {};
  if (tt[k]) return tt[k];
  return ['Theo mặc định iPOS', 'x'];
}

function cdcVe() {
  var s = cdcS;
  if (s.nhom && s.i >= -1 && s.sua && s.sua._mot) return cdcVeMot();
  if (s.nhom) return cdcVeNhom();
  var html = '<div style="font-size:13px;color:var(--ui-text-2,#475467);margin:0 16px 8px;line-height:1.5">Mặc định lấy đúng giá trị iPOS HRM của tiệm. Đổi cài đặt ảnh hưởng tới công từ ca chấm sau khi lưu.</div>' +
    '<div class="card" style="padding:0 16px">' + CDC_NHOM.map(function (n, i) {
      var t = cdcTinh(n.k);
      return '<div role="button" tabindex="0" data-phim="1" data-cdcnhom="' + n.k + '" style="display:flex;flex-direction:row;align-items:center;gap:12px;min-height:64px;padding:10px 0;cursor:pointer;' + (i ? 'border-top:1px solid #f2f4f7;' : '') + '">' +
        '<span aria-hidden="true" style="font-size:22px;width:32px;text-align:center">' + n.i + '</span><div style="flex:1;min-width:0"><div style="font-size:15px;font-weight:700">' + n.t + '</div>' +
        '<div style="font-size:13px;color:var(--ui-text-2,#475467)">' + n.p + '</div></div>' + ccChip(t[0], t[1]) + '</div>';
    }).join('') + '</div><div style="height:20px"></div>';
  var k = frame('Cài đặt chấm công', html);
  k.onclick = cdcBam;
  var vf = k.parentNode && k.parentNode.querySelector('.vf');
  if (vf) vf.onclick = cdcBam;
}

/* ---- ô dùng chung ---- */
function cdcO(k, nhan, gt, phu, kieu) {
  return '<div style="padding:10px 0;border-top:1px solid #f2f4f7"><div style="font-size:14px;font-weight:700;color:var(--ui-ink,#101828);margin-bottom:4px">' + nhan + '</div>' +
    '<input class="nt" data-cdco="' + k + '" ' + (kieu === 'time' ? 'type="time"' : (kieu === 'so' ? 'inputmode="numeric"' : '')) + ' value="' + h(gt == null ? '' : gt) + '" style="height:46px">' +
    (phu ? '<div style="font-size:13px;color:var(--ui-text-2,#475467);margin-top:4px">' + phu + '</div>' : '') + '</div>';
}
function cdcBat(k, nhan, bat, phu) { return ccCongTac('data-cdcb="' + k + '"', bat, nhan, phu); }
function cdcThe(noi) { return '<div class="card" style="padding:2px 16px 12px">' + noi + '</div>'; }
function cdcDoc(k) {
  var st = cdcS.sua;
  Array.prototype.forEach.call(k.querySelectorAll('[data-cdco]'), function (o) { cdcGan(st, o.getAttribute('data-cdco'), o.value); });
  Array.prototype.forEach.call(k.querySelectorAll('[data-cdcb]'), function (o) { cdcGan(st, o.getAttribute('data-cdcb'), o.getAttribute('aria-checked') === 'true' ? 1 : 0); });
}
/* Gán theo đường a.b.c */
function cdcGan(o, duong, v) {
  var p = String(duong).split('.'), x = o;
  for (var i = 0; i < p.length - 1; i++) { if (x[p[i]] == null) x[p[i]] = {}; x = x[p[i]]; }
  x[p[p.length - 1]] = v;
}

/* ---- một nhóm ---- */
function cdcVeNhom() {
  var s = cdcS, cd = cdcKq.cd, n = CDC_NHOM.filter(function (x) { return x.k === s.nhom; })[0];
  if (!s.sua) s.sua = JSON.parse(JSON.stringify(cd));
  var st = s.sua, html = '', footer = '<button type="button" class="btn" data-cdcluu="1" style="min-height:48px">Lưu</button>';
  var ds = function (k, ten, phu) {
    var a = st[k] || [];
    return '<div class="card" style="padding:0 16px">' + (a.length ? a.map(function (x, i) {
      return '<div role="button" tabindex="0" data-phim="1" data-cdcmot="' + i + '" style="display:flex;flex-direction:row;align-items:center;gap:10px;min-height:60px;padding:10px 0;cursor:pointer;' + (i ? 'border-top:1px solid #f2f4f7;' : '') + '">' +
        '<div style="flex:1;min-width:0"><div style="font-size:15px;font-weight:700">' + h(x.ten) + '</div><div style="font-size:13px;color:var(--ui-text-2,#475467)">' + h(phu(x)) + '</div></div>' +
        ccChip(+x.hoat_dong ? 'Đang dùng' : 'Tắt', +x.hoat_dong ? 'g' : 'x') + '</div>';
    }).join('') : '<div style="font-size:14px;color:var(--ui-text-2,#475467);padding:14px 0">Chưa có ' + ten + ' nào.</div>') + '</div>' +
      '<button type="button" class="btn gh" data-cdcthem="1" style="margin:0 12px 12px;width:calc(100% - 24px);min-height:48px">+ Thêm ' + ten + '</button>';
  };
  if (s.nhom === 'diem') {
    html = ds('diem', 'điểm làm', function (x) { return [x.co_ip || (x.ip && x.ip.length) ? 'Mạng: đã khai' : 'Mạng: chưa khai', x.vi_do != null ? 'Vị trí: đã khai' : 'Vị trí: chưa khai', 'bán kính ' + x.ban_kinh + ' m'].join(' · '); });
  } else if (s.nhom === 'ca') {
    html = ds('ca', 'ca', function (x) { return [x.vao + ' - ' + x.ra, x.nghi_giua ? 'nghỉ giữa ' + x.nghi_giua + ' phút' : '', 'cần ' + x.so_nguoi + ' người', 'hệ số ' + x.he_so].filter(Boolean).join(' · '); });
  } else if (s.nhom === 'loai_nghi') {
    html = ds('loai_nghi', 'loại nghỉ', function (x) { return [+x.co_luong ? 'Có lương' : 'Không lương', x.ngay_nam == null ? 'không giới hạn ngày' : x.ngay_nam + ' ngày/năm', x.toi_da_thang == null ? '' : 'tối đa ' + x.toi_da_thang + '/tháng'].filter(Boolean).join(' · '); });
  } else if (s.nhom === 'cham') {
    var kiem = Object.keys(cdcKq.ten_kiem || {}).map(function (k) { return ccNutChip('data-cdckiem="' + k + '"', cdcKq.ten_kiem[k], null, st.kiem === k, '#0f2b46'); }).join('');
    html = cdcThe('<div style="font-size:13px;font-weight:700;color:var(--ui-text-2,#667085);margin:12px 0 6px">CÁCH KIỂM KHI CHẤM CÔNG</div>' + ccHang(kiem) +
      '<div style="font-size:13px;color:var(--ui-text-2,#475467);margin:6px 0">Wifi công ty + Định vị: đúng một trong hai là chấm được.</div>' +
      cdcBat('cham_diem_khac', 'Chấm ở điểm khác cùng công ty', st.cham_diem_khac, 'Bật: chấm bằng mạng của mọi điểm. Tắt: chỉ điểm được xếp lịch.') +
      cdcBat('ngoai_vi_tri_cho_duyet', 'Chấm ngoài vị trí thì chờ duyệt', st.ngoai_vi_tri_cho_duyet, 'Tắt: không cho chấm khi ở ngoài. Bật: vẫn ghi, quản lý xác nhận.') +
      cdcBat('chup_anh', 'Chụp ảnh khuôn mặt', st.chup_anh, 'Người không đồng ý chụp ảnh: quản lý xác nhận từng lượt.') +
      cdcBat('chi_thiet_bi', 'Chỉ chấm trên thiết bị đã đăng ký', st.chi_thiet_bi, 'Máy đầu tiên tự đăng ký; đổi máy phải gửi quản lý duyệt.') +
      cdcO('giu_anh_thang', 'Giữ ảnh chấm công (tháng)', st.giu_anh_thang, 'Từ 1 tới 36. Quá hạn thì tự xoá ảnh.', 'so') +
      cdcO('vao_som_phut', 'Chấm vào sớm nhất trước giờ ca (phút)', st.vao_som_phut, 'Sớm hơn thì thành Ca phát sinh.', 'so') +
      cdcO('ra_muon_phut', 'Chấm ra muộn nhất sau giờ ca (phút)', st.ra_muon_phut, 'Quá giờ này chưa chấm ra là Quên chấm ra.', 'so'));
  } else if (s.nhom === 'tinh') {
    var tc = st.theo_ca || {};
    html = cdcThe('<div style="font-size:13px;font-weight:700;color:var(--ui-text-2,#667085);margin:12px 0 2px">TÍNH CÔNG THEO GIỜ CA THAY VÌ GIỜ CHẤM</div>' +
      '<div style="font-size:13px;color:var(--ui-text-2,#475467);margin-bottom:4px">Bật: không trừ phút đi muộn hoặc về sớm khỏi giờ công.</div>' +
      CDC_THEO_CA.map(function (x) {
        return cdcBat('theo_ca.' + x[0] + '_tt', x[1] + ' · Toàn thời gian', tc[x[0] + '_tt'], '') + cdcBat('theo_ca.' + x[0] + '_bt', x[1] + ' · Bán thời gian', tc[x[0] + '_bt'], '');
      }).join('')) +
      cdcThe(cdcBat('dung_gio_sua', 'Dùng giờ quản lý sửa để tính công', st.dung_gio_sua, 'Giống iPOS đang đặt.') +
        cdcBat('noi_tiep', 'Hai ca nối tiếp tự vào ca sau', st.noi_tiep, 'Chấm ra một lần cuối ca sau là đủ.') +
        cdcBat('tu_duyet_phat_sinh', 'Tự duyệt ca phát sinh', st.tu_duyet_phat_sinh, 'Tắt: ca phát sinh chờ quản lý duyệt ở ô Duyệt.'));
  } else if (s.nhom === 'yc') {
    var ten = cdcKq.ten_yc || {};
    html = Object.keys(st.yeu_cau || {}).map(function (l) {
      var y = st.yeu_cau[l];
      return cdcThe('<div style="font-size:15px;font-weight:700;margin-top:12px">' + h(ten[l] || l) + '</div>' +
        cdcBat('yeu_cau.' + l + '.bat', 'Cho gửi', y.bat, '') +
        cdcO('yeu_cau.' + l + '.toi_da', 'Tối đa mỗi tháng (lần)', y.toi_da, 'Để trống: không giới hạn. 0: không cho gửi.', 'so') +
        cdcO('yeu_cau.' + l + '.truoc_gio', 'Gửi trước giờ vào ca ít nhất (giờ)', y.truoc_gio, '0 là gửi lúc nào cũng được trước khi ca kết thúc.', 'so') +
        '<div style="padding:10px 0;border-top:1px solid #f2f4f7"><div style="font-size:14px;font-weight:700;margin-bottom:6px">Số cấp duyệt</div>' +
        ccHang([1, 2].map(function (c) { return ccNutChip('data-cdccap="' + l + ':' + c + '"', c === 1 ? '1 cấp: người phụ trách' : '2 cấp: thêm Kế toán', null, +y.cap === c, '#0f2b46'); }).join('')) + '</div>');
    }).join('');
  } else if (s.nhom === 'bp') {
    var bp = cdcKq.ds_bo_phan || [];
    html = '<div style="font-size:13px;color:var(--ui-text-2,#475467);margin:0 16px 8px">Người phụ trách duyệt yêu cầu và xếp lịch cho bộ phận. Kế toán, giám đốc luôn duyệt được mọi bộ phận.</div>' +
      '<div class="card" style="padding:0 16px">' + bp.map(function (b, i) {
        var v = (st.bo_phan || {})[b.ma] || {}, pt = v.phu_trach || [];
        return '<div role="button" tabindex="0" data-phim="1" data-cdcbp="' + h(b.ma) + '" style="display:flex;flex-direction:row;align-items:center;gap:10px;min-height:60px;padding:10px 0;cursor:pointer;' + (i ? 'border-top:1px solid #f2f4f7;' : '') + '">' +
          '<div style="flex:1;min-width:0"><div style="font-size:15px;font-weight:700">' + h(b.ten) + '</div><div style="font-size:13px;color:var(--ui-text-2,#475467)">' +
          h(pt.length ? 'Phụ trách: ' + pt.map(cdcTenNguoi).join(', ') : 'Phụ trách: chưa chọn') + '</div></div>' + ccChip(pt.length ? 'Đủ' : 'Thiếu', pt.length ? 'g' : 'r') + '</div>';
      }).join('') + '</div>';
  } else if (s.nhom === 'bang') {
    html = cdcThe(cdcO('sua_sau_tuan_ngay', 'Quản lý sửa công sau khi hết tuần (ngày)', st.sua_sau_tuan_ngay, '0: chỉ sửa trong tuần.', 'so') +
      cdcO('sua_sau_khoa_ngay', 'Sửa sau khi khoá kỳ (ngày)', st.sua_sau_khoa_ngay, '0: khoá kỳ là không sửa nữa.', 'so'));
  }
  var k = frame(n.t, html + '<div style="height:20px"></div>', { footer: footer });
  k.onclick = cdcBam;
  var vf = k.parentNode && k.parentNode.querySelector('.vf');
  if (vf) vf.onclick = cdcBam;
}

function cdcTenNguoi(u) {
  var x = (cdcNguoi || []).filter(function (n) { return n.ma === u; })[0];
  return x ? x.ten : u;
}

/* ---- một điểm, ca hoặc loại nghỉ ---- */
function cdcVeMot() {
  var s = cdcS, x = s.sua._mot, html = '';
  var bpTen = {}; (cdcKq.ds_bo_phan || []).forEach(function (b) { bpTen[b.ma] = b.ten; });
  if (s.nhom === 'diem') {
    html = cdcThe(cdcO('ten', 'Tên điểm làm', x.ten, '') + cdcO('dia_chi', 'Địa chỉ', x.dia_chi, '') +
      '<div style="padding:10px 0;border-top:1px solid #f2f4f7;display:flex;flex-direction:row;align-items:center;gap:10px"><div style="flex:1"><div style="font-size:14px;font-weight:700">Địa chỉ mạng công ty</div>' +
      '<div style="font-size:13px;color:var(--ui-text-2,#475467)">Bấm khi đang dùng Wifi của điểm này để lấy tự động.</div></div>' + ccChip(x.co_ip || x._lay_ip ? 'Đã khai' : 'Chưa khai', x.co_ip || x._lay_ip ? 'g' : 'r') + '</div>' +
      '<button type="button" class="btn gh" data-cdcip="1" style="min-height:48px">Lấy địa chỉ mạng ở đây</button>' +
      '<div style="padding:10px 0;margin-top:8px;border-top:1px solid #f2f4f7;display:flex;flex-direction:row;align-items:center;gap:10px"><div style="flex:1"><div style="font-size:14px;font-weight:700">Vị trí</div>' +
      '<div style="font-size:13px;color:var(--ui-text-2,#475467)">Bấm khi đang ở điểm này để lấy tự động.</div></div>' + ccChip(x.vi_do != null ? 'Đã khai' : 'Chưa khai', x.vi_do != null ? 'g' : 'r') + '</div>' +
      '<button type="button" class="btn gh" data-cdcvt="1" style="min-height:48px">Lấy vị trí ở đây</button>' +
      cdcO('ban_kinh', 'Bán kính cho phép chấm (m)', x.ban_kinh, 'Từ 20 tới 2000 m.', 'so') +
      '<div style="padding:10px 0;border-top:1px solid #f2f4f7"><div style="font-size:14px;font-weight:700;margin-bottom:6px">Phụ trách quầy</div>' +
      '<button type="button" class="btn gh" data-cdcpt="1" style="min-height:48px">' + h(x.phu_trach ? cdcTenNguoi(x.phu_trach) : '+ Chọn người') + '</button>' +
      '<div style="font-size:13px;color:var(--ui-text-2,#475467);margin-top:4px">Người duyệt mặc định cho nhân viên của điểm. Không cộng thêm tiền.</div></div>' +
      cdcBat('hoat_dong', 'Đang hoạt động', x.hoat_dong, ''));
  } else if (s.nhom === 'ca') {
    var diem = (s.sua.diem || []).map(function (d) { return ccNutChip('data-cdccadiem="' + h(d.ma) + '"', d.ten, null, (x.diem || []).indexOf(d.ma) >= 0, '#0f2b46'); }).join('');
    html = cdcThe(cdcO('ten', 'Tên ca', x.ten, 'Ví dụ: Full Sáng') +
      '<div style="display:flex;flex-direction:row;gap:8px"><div style="flex:1">' + cdcO('vao', 'Giờ vào', x.vao, '', 'time') + '</div><div style="flex:1">' + cdcO('ra', 'Giờ ra', x.ra, '', 'time') + '</div></div>' +
      cdcO('nghi_giua', 'Nghỉ giữa ca (phút)', x.nghi_giua, '0 nếu không có.', 'so') +
      cdcO('cho_muon', 'Được phép đi muộn (phút)', x.cho_muon, '', 'so') + cdcO('cho_som', 'Được phép về sớm (phút)', x.cho_som, '', 'so') +
      cdcBat('can_ra', 'Cần chấm ra', x.can_ra, 'Tắt: không chấm ra vẫn tính đủ tới giờ ra ca.') +
      cdcO('he_so', 'Hệ số công', x.he_so, '1 là một công. 0,5 là nửa công.', 'so') +
      cdcO('so_nguoi', 'Số người cần mỗi ca', x.so_nguoi, 'Xếp lịch báo đỏ khi thiếu. 0 là không báo.', 'so') +
      '<div style="padding:10px 0;border-top:1px solid #f2f4f7"><div style="font-size:14px;font-weight:700;margin-bottom:6px">Áp dụng cho điểm làm</div>' + (diem ? ccHang(diem) : '<div style="font-size:13px;color:var(--ui-text-2,#475467)">Chưa khai điểm làm.</div>') +
      '<div style="font-size:13px;color:var(--ui-text-2,#475467);margin-top:4px">Không chọn điểm nào: mọi điểm.</div></div>' +
      '<div style="padding:10px 0;border-top:1px solid #f2f4f7"><div style="font-size:14px;font-weight:700;margin-bottom:6px">Áp dụng cho bộ phận</div>' +
      '<button type="button" class="btn gh" data-cdccabp="1" style="min-height:48px;text-align:left;padding:0 14px">' + h((x.bo_phan || []).length ? x.bo_phan.map(function (b) { return bpTen[b] || b; }).join(', ') : 'Mọi bộ phận') + '</button></div>' +
      cdcBat('hoat_dong', 'Đang dùng', x.hoat_dong, ''));
  } else {
    html = cdcThe(cdcO('ten', 'Tên loại nghỉ', x.ten, 'Ví dụ: Nghỉ phép năm') + cdcBat('co_luong', 'Có lương', x.co_luong, '') +
      cdcO('ngay_nam', 'Số ngày mỗi năm', x.ngay_nam, 'Để trống: không giới hạn.', 'so') +
      cdcO('toi_da_thang', 'Tối đa mỗi tháng (ngày)', x.toi_da_thang, 'Để trống: không giới hạn.', 'so') +
      '<div style="padding:10px 0;border-top:1px solid #f2f4f7"><div style="font-size:14px;font-weight:700;margin-bottom:6px">Áp dụng cho</div>' +
      ccHang([['tat_ca', 'Tất cả'], ['toan_tg', 'Toàn thời gian'], ['ban_tg', 'Bán thời gian']].map(function (a) { return ccNutChip('data-cdcap="' + a[0] + '"', a[1], null, (x.ap_dung || 'tat_ca') === a[0], '#0f2b46'); }).join('')) + '</div>' +
      cdcBat('hoat_dong', 'Đang dùng', x.hoat_dong, ''));
  }
  var k = frame(x.ten || 'Thêm mới', html + '<div style="height:20px"></div>', {
    footer: '<div style="display:flex;flex-direction:row;gap:8px"><button type="button" class="btn gh" data-cdcthoi="1" style="flex:1;min-height:48px">Thôi</button>' +
      '<button type="button" class="btn" data-cdcxong="1" style="flex:2;min-height:48px">Xong mục này</button></div>'
  });
  k.onclick = cdcBam;
  var vf = k.parentNode && k.parentNode.querySelector('.vf');
  if (vf) vf.onclick = cdcBam;
}

function cdcDocMot(k) {
  var x = cdcS.sua._mot;
  Array.prototype.forEach.call(k.querySelectorAll('[data-cdco]'), function (o) { x[o.getAttribute('data-cdco')] = o.value; });
  Array.prototype.forEach.call(k.querySelectorAll('[data-cdcb]'), function (o) { x[o.getAttribute('data-cdcb')] = o.getAttribute('aria-checked') === 'true' ? 1 : 0; });
}

async function cdcLuu(gui, layIp) {
  try {
    cdcKq = await api('vagabond.cham_cong.cai_dat_luu', { du_lieu: JSON.stringify(gui), ban: cdcKq.ban, lay_ip_cho: layIp || '' });
    toast('Đã lưu.', 2500);
    return true;
  } catch (er) { toast(errMsg(er), 6000); return false; }
}

function cdcGoiNhom(st, nhom) {
  if (nhom === 'diem') return { diem: st.diem.map(function (d) { var c = Object.assign({}, d); delete c.co_ip; delete c._lay_ip; return c; }) };
  if (nhom === 'ca' || nhom === 'loai_nghi') { var o = {}; o[nhom] = st[nhom]; return o; }
  if (nhom === 'cham') return { kiem: st.kiem, cham_diem_khac: st.cham_diem_khac, ngoai_vi_tri_cho_duyet: st.ngoai_vi_tri_cho_duyet, chup_anh: st.chup_anh, chi_thiet_bi: st.chi_thiet_bi, giu_anh_thang: st.giu_anh_thang, vao_som_phut: st.vao_som_phut, ra_muon_phut: st.ra_muon_phut };
  if (nhom === 'tinh') return { theo_ca: st.theo_ca, dung_gio_sua: st.dung_gio_sua, noi_tiep: st.noi_tiep, tu_duyet_phat_sinh: st.tu_duyet_phat_sinh };
  if (nhom === 'yc') return { yeu_cau: st.yeu_cau };
  if (nhom === 'bp') return { bo_phan: st.bo_phan };
  return { sua_sau_tuan_ngay: st.sua_sau_tuan_ngay, sua_sau_khoa_ngay: st.sua_sau_khoa_ngay };
}

async function cdcBam(e) {
  var t, s = cdcS, k = document.querySelector('#vgbBody') || document;
  var sw = e.target.closest('[data-cdcb]');
  if (sw) {
    var bat = sw.getAttribute('aria-checked') !== 'true';
    sw.setAttribute('aria-checked', bat ? 'true' : 'false');
    var vt0 = sw.lastElementChild || sw.children[sw.children.length - 1];
    if (vt0) { vt0.style.background = bat ? '#0d9488' : '#d0d5dd'; var nub = vt0.firstElementChild || vt0.children[0]; if (nub) { nub.style.left = bat ? '' : '3px'; nub.style.right = bat ? '3px' : ''; } }
    return;
  }
  if ((t = e.target.closest('[data-cdcnhom]'))) {
    s.nhom = t.getAttribute('data-cdcnhom'); s.sua = null; s.i = -1;
    if (s.nhom === 'bp' && !cdcNguoi) { try { cdcNguoi = await api('vagabond.cham_cong.ds_nguoi', {}); } catch (er) { cdcNguoi = []; } }
    cdcVe(); return;
  }
  if (s.sua && s.sua._mot) {
    cdcDocMot(k);
    var x = s.sua._mot;
    if ((t = e.target.closest('[data-cdcap]'))) { x.ap_dung = t.getAttribute('data-cdcap'); cdcVeMot(); return; }
    if ((t = e.target.closest('[data-cdccadiem]'))) {
      var d = t.getAttribute('data-cdccadiem'); x.diem = x.diem || [];
      var vt = x.diem.indexOf(d); if (vt >= 0) x.diem.splice(vt, 1); else x.diem.push(d);
      cdcVeMot(); return;
    }
    if (e.target.closest('[data-cdccabp]')) {
      var bp = await hoiChonNhieu('Bộ phận dùng ca này', 'Không chọn gì thì bấm Thôi: ca dùng cho mọi bộ phận.', (cdcKq.ds_bo_phan || []).map(function (b) { return { k: b.ma, nhan: b.ten }; }), x.bo_phan || [], 'Chọn');
      x.bo_phan = bp || []; cdcVeMot(); return;
    }
    if (e.target.closest('[data-cdcpt]')) {
      if (!cdcNguoi) { try { cdcNguoi = await api('vagabond.cham_cong.ds_nguoi', {}); } catch (er) { cdcNguoi = []; } }
      sheet('Phụ trách quầy', [{ value: '', label: 'Không chọn ai', phu: 'Yêu cầu do người phụ trách bộ phận, Kế toán, giám đốc duyệt' }].concat(cdcNguoi.map(function (n) { return { value: n.ma, label: n.ten, phu: n.ma }; })),
        x.phu_trach || '', function (it) { x.phu_trach = it.value; cdcVeMot(); }, true);
      return;
    }
    if (e.target.closest('[data-cdcvt]')) {
      toast('Đang lấy vị trí...', 2500);
      var p = await ccViTri();
      if (!p) { toast('Chưa lấy được vị trí. Bật định vị cho trình duyệt rồi bấm lại.', 5000); return; }
      x.vi_do = Math.round(p.vi_do * 1e6) / 1e6; x.kinh_do = Math.round(p.kinh_do * 1e6) / 1e6; cdcVeMot(); return;
    }
    if (e.target.closest('[data-cdcip]')) {
      if (!x.ma) x.ma = cdcMa(x.ten, s.sua.diem);
      if (!String(x.ten || '').trim()) { toast('Ghi tên điểm làm trước.', 3000); return; }
      var ds0 = s.sua.diem.slice(); if (s.i < 0) ds0.push(x); else ds0[s.i] = x;
      var gui = cdcGoiNhom(Object.assign({}, s.sua, { diem: ds0 }), 'diem');
      if (await cdcLuu(gui, x.ma)) { s.sua = null; s.i = -1; cdcVe(); toast('Đã lưu địa chỉ mạng của máy này cho ' + x.ten + '.', 4000); }
      return;
    }
    if (e.target.closest('[data-cdcthoi]')) { delete s.sua._mot; cdcVeNhom(); return; }
    if (e.target.closest('[data-cdcxong]')) {
      if (!String(x.ten || '').trim()) { toast('Ghi tên.', 3000); return; }
      ['ban_kinh', 'nghi_giua', 'cho_muon', 'cho_som', 'so_nguoi', 'ngay_nam', 'toi_da_thang'].forEach(function (o) { if (x[o] === '') x[o] = null; });
      if (x.he_so != null) x.he_so = String(x.he_so).replace(',', '.');
      var ds = s.sua[s.nhom];
      if (!x.ma) x.ma = cdcMa(x.ten, ds);
      if (s.i < 0) ds.push(x); else ds[s.i] = x;
      delete s.sua._mot;
      var o2 = {}; o2[s.nhom] = ds;
      if (await cdcLuu(cdcGoiNhom(s.sua, s.nhom))) { s.sua = null; }
      s.i = -1; cdcVeNhom(); return;
    }
    return;
  }
  if (s.nhom && s.sua) cdcDoc(k);
  if ((t = e.target.closest('[data-cdcmot]'))) { s.i = +t.getAttribute('data-cdcmot'); s.sua._mot = JSON.parse(JSON.stringify(s.sua[s.nhom][s.i])); cdcVeMot(); return; }
  if (e.target.closest('[data-cdcthem]')) {
    s.i = -1;
    s.sua._mot = s.nhom === 'diem' ? { ten: '', dia_chi: '', ban_kinh: 100, hoat_dong: 1 } :
      (s.nhom === 'ca' ? { ten: '', vao: '06:00', ra: '14:30', nghi_giua: 0, cho_muon: 0, cho_som: 0, can_ra: 1, he_so: 1, so_nguoi: 1, diem: [], bo_phan: [], hoat_dong: 1 } :
        { ten: '', co_luong: 1, ngay_nam: null, toi_da_thang: null, ap_dung: 'tat_ca', hoat_dong: 1 });
    cdcVeMot(); return;
  }
  if ((t = e.target.closest('[data-cdckiem]'))) { s.sua.kiem = t.getAttribute('data-cdckiem'); cdcVeNhom(); return; }
  if ((t = e.target.closest('[data-cdccap]'))) { var a = t.getAttribute('data-cdccap').split(':'); s.sua.yeu_cau[a[0]].cap = +a[1]; cdcVeNhom(); return; }
  if ((t = e.target.closest('[data-cdcbp]'))) {
    var ma = t.getAttribute('data-cdcbp'), v = (s.sua.bo_phan || {})[ma] || { phu_trach: [], toi_da: 1 };
    var chon = await hoiChonNhieu('Người phụ trách', 'Duyệt yêu cầu và xếp lịch cho bộ phận này. Muốn bỏ hết thì chọn rồi bấm Bỏ ở màn trước.',
      (cdcNguoi || []).map(function (n) { return { k: n.ma, nhan: n.ten, mo_ta: n.ma }; }), v.phu_trach, 'Chọn');
    if (chon == null) {
      if (v.phu_trach.length && await hoiCo('Bỏ hết người phụ trách?', 'Yêu cầu của bộ phận này khi đó do Kế toán, giám đốc duyệt.', 'Bỏ hết', true)) chon = [];
      else return;
    }
    s.sua.bo_phan = s.sua.bo_phan || {};
    s.sua.bo_phan[ma] = { phu_trach: chon, toi_da: Math.max(1, chon.length, +v.toi_da || 1) };
    cdcVeNhom(); return;
  }
  if (e.target.closest('[data-cdcluu]')) {
    if (await cdcLuu(cdcGoiNhom(s.sua, s.nhom))) { s.sua = null; s.nhom = ''; cdcVe(); }
  }
}
