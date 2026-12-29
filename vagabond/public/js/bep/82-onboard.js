/* ==================== v699 Onboard nhân viên mới (nhân sự đợt 1a, #632) ====

Anh Việt 28/11/2026 (PR #628, tài liệu nhân sự mục 8): quản lý bấm Đề xuất
onboard ngay dưới tên ứng viên; Kế toán hoặc giám đốc duyệt trong Việc cần làm;
duyệt xong mới có nút Gửi Phòng Nhân sự; Phòng Nhân sự duyệt hoặc trả lại (chưa
có tài khoản Phòng Nhân sự thì Kế toán hoặc giám đốc ghi nhận thay).

Mọi luật bước và quyền nằm ở máy chủ (vagabond/onboard.py, kiem_viec). Màn này
chỉ vẽ theo `quyen` máy chủ trả về. Bản nháp tự lưu khai ở 48-ban-soan-do.js
(sdKhai 'onboard'), màn tự ghép lại từ obKhoiPhuc lúc dựng. */

var OB_BUOC = [
  { k: 'de_xuat', t: 'Đề xuất', tt: ['Chờ duyệt', 'Đã duyệt', 'Đã gửi Phòng Nhân sự', 'Phòng Nhân sự đã duyệt'] },
  { k: 'duyet', t: 'Duyệt', tt: ['Đã duyệt', 'Đã gửi Phòng Nhân sự', 'Phòng Nhân sự đã duyệt'] },
  { k: 'gui', t: 'Gửi', tt: ['Đã gửi Phòng Nhân sự', 'Phòng Nhân sự đã duyệt'] },
  { k: 'pns', t: 'Nhân sự duyệt', tt: ['Phòng Nhân sự đã duyệt'] }
];
/* Màu nhãn onboard (máy chủ trả 'r', 'y', 'b', 'g'): đỏ cần làm, vàng chờ, xanh
   dương đã duyệt chờ gửi, xanh lá xong. Màu luôn đi cùng chữ. */
var OB_MAU = { r: ['#fee4e2', 'var(--ui-loi,#b42318)'], y: ['#fef3c7', 'var(--ui-cho,#92400e)'], b: ['#e0f2fe', 'var(--ui-robin-text,#075985)'], g: ['#dcfce7', 'var(--ui-xong,#166534)'] };
var OB_TT_MAU = {
  'Nháp': 'y', 'Chờ duyệt': 'y', 'Trả lại': 'r', 'Đã duyệt': 'b', 'Đã gửi Phòng Nhân sự': 'g', 'Phòng Nhân sự đã duyệt': 'g'
};
var obTay = null;
var obKhoiPhuc = null;
var obDang = { uv: '', kq: null };

function obChip(chu, mau) {
  var m = OB_MAU[mau] || OB_MAU.y;
  return '<span data-obchip="' + h(mau) + '" style="display:inline-block;background:' + m[0] + ';color:' + m[1] +
    ';border-radius:var(--ui-r-999,999px);padding:4px 12px;font-size:13px;font-weight:700;white-space:nowrap">' + h(chu) + '</span>';
}
/* Nhãn onboard trên thẻ ứng viên ở danh sách và trang chi tiết (r.onboard do
   tuyen_dung.tong_quan gắn, onboard.nhan_theo_ung_vien tính). */
function obNhanUv(r) {
  var o = r && r.onboard;
  return o ? '<div style="margin-top:5px">' + obChip(o.chu, o.mau) + '</div>' : '';
}
/* THUẦN: số nguyên từ ô tiền gõ tay ("7.000.000", "7 000 000 đ"). Trống là null. */
function obSoTien(s) {
  var d = String(s == null ? '' : s).replace(/[^0-9]/g, '');
  return d ? +d : null;
}
function obTienO(v) { return (v == null || v === '') ? '' : money(+v); }
/* THUẦN: ngày cuối thử việc, cùng luật onboard.het_thu_viec (ca kiểm chốt hai bên
   ra cùng kết quả): thêm N tháng cùng ngày rồi lùi một ngày; ngày đó không có
   trong tháng đích thì lấy ngày cuối tháng đích; 0 tháng là không thử việc. */
function obHetThuViec(ngay, thang) {
  var m = String(ngay || '').match(/^(\d{4})-(\d{2})-(\d{2})/);
  thang = +thang || 0;
  if (!m || thang <= 0) return '';
  var y = +m[1], mo = +m[2] - 1 + thang, d = +m[3];
  y += Math.floor(mo / 12); mo = mo % 12;
  var cuoi = new Date(y, mo + 1, 0).getDate();
  var kq = d > cuoi ? new Date(y, mo, cuoi) : new Date(y, mo, d - 1);
  var p = function (n) { return (n < 10 ? '0' : '') + n; };
  return kq.getFullYear() + '-' + p(kq.getMonth() + 1) + '-' + p(kq.getDate());
}
/* v824 THUẦN, cùng luật onboard.ty_le_tv, thang_hd, bat_dau_hd, het_hd (ca kiểm chốt hai bên
   trên cùng bảng): không thử việc là 100% lương; hợp đồng bắt đầu ngày bắt đầu tính lương, có
   thử việc thì ngày sau ngày hết thử việc; ngày cuối cộng tháng như ngày hết thử việc. */
var OB_KHONG_XD = 'Không xác định thời hạn';
function obTyLeTv(thang, tl) { return (+thang || 0) > 0 ? tl : 100; }
function obThangHd(v) { var m = String(v || '').trim().match(/^(\d+) tháng$/); return m ? +m[1] : null; }
function obBatDauHd(ngay, thangTv) {
  var m = String(ngay || '').match(/^(\d{4})-(\d{2})-(\d{2})/);
  if (!m) return '';
  var het = obHetThuViec(ngay, thangTv);
  if (!het) return m[0];
  var x = het.split('-'), d = new Date(+x[0], +x[1] - 1, +x[2] + 1);
  var p = function (n) { return (n < 10 ? '0' : '') + n; };
  return d.getFullYear() + '-' + p(d.getMonth() + 1) + '-' + p(d.getDate());
}
function obHetHd(ngay, thangTv, thoiHan) { return obHetThuViec(obBatDauHd(ngay, thangTv), obThangHd(thoiHan)); }
/* Câu thời hạn hợp đồng trên màn (cùng ý onboard.dong_hd). */
function obCauHd(s) {
  var th = String((s && s.thoi_han_hd) || '').trim();
  if (!th) return '';
  var bd = obBatDauHd(s.ngay_bat_dau, s.thang_thu_viec), het = obHetHd(s.ngay_bat_dau, s.thang_thu_viec, th);
  var ten = (obThucTap(s) ? 'thoả thuận thực tập' : 'hợp đồng') + (+s.thang_thu_viec ? ' sau thử việc' : '');
  if (th === OB_KHONG_XD) return th + (bd ? ', ' + ten + ' từ ' + obDmy(bd) : '');
  return th + (bd && het ? ', ' + ten + ' từ ' + obDmy(bd) + ' tới ' + obDmy(het) : '');
}
/* v888 (#793): cùng luật onboard.la_thuc_tap, dong_bhxh, dong_gio_lam. Thực tập sinh ký thoả
   thuận thực tập, không đóng BHXH; ký hợp đồng lao động thì đóng từ tháng đầu của hợp đồng. */
function obThucTap(s) { return obNangPl(s).phan_loai === 'Thực tập'; }
function obCauBhxh(s) {
  if (obThucTap(s)) return 'Không đóng, thực tập sinh ký thoả thuận thực tập';
  var bd = obBatDauHd(s && s.ngay_bat_dau, s && s.thang_thu_viec);
  var m = String(bd || '').match(/^(\d{4})-(\d{2})/);
  return m ? 'Đóng từ tháng ' + m[2] + '/' + m[1] + ', tháng đầu của hợp đồng lao động' : '';
}
function obCauGio(s) {
  var g = s && s.gio_chuan_tuan, n = String((s && s.ngay_nghi) || '').trim(), ra = [];
  if (g != null && g !== '' && +g > 0) ra.push(String(+g).replace('.', ',') + ' giờ một tuần');
  if (n) ra.push(n === 'Nghỉ xoay ca' ? 'nghỉ một ngày theo ca xoay' : n.replace('CN', 'chủ nhật').toLowerCase());
  return ra.join(', ');
}
function obCauHdO(s) {
  return obCauHd(s) ? obCauHd(s) + '.' : (s && s.thoi_han_hd ? 'Chọn ngày bắt đầu để thấy ngày hợp đồng.' : 'Chưa chọn thời hạn hợp đồng.');
}
function obCauTv(s, het) {
  return het ? 'Hết thử việc ' + obDmy(het) + '.' : (+s.thang_thu_viec ? 'Chọn ngày bắt đầu để thấy ngày hết thử việc.' : 'Không thử việc: hưởng 100% lương từ ngày bắt đầu.');
}
/* THUẦN: các ô vào email đang khác bản máy chủ (Codex #633: Kế toán vừa có quyền
   tuyển dụng vừa có quyền duyệt sửa lương rồi bấm Duyệt thì hệ thống duyệt số cũ). */
var OB_O_KHOA = ['ho_ten', 'sdt', 'email', 'bo_phan', 'truong_bo_phan', 'noi_lam', 'hinh_thuc', 'phan_loai', 'ngay_bat_dau',
  'cach_tinh_luong', 'luong_chinh_thuc', 'luong_gio', 'ten_phu_cap', 'phu_cap', 'ty_le_thu_viec', 'thang_thu_viec', 'thoi_han_hd',
  'chuc_danh', 'gio_chuan_tuan', 'ngay_nghi'];
/* v728: cùng luật onboard.cach_tinh và nang_phan_loai (phiếu cũ không có cách tính lương là
   Theo tháng; Thực tập ghi ở ô hình thức cũ là phân loại nhân viên). */
function obCachTinh(v) { return v === 'Theo giờ' ? 'Theo giờ' : 'Theo tháng'; }
function obNangPl(p) {
  var ht = String((p && p.hinh_thuc) || '').trim(), pl = String((p && p.phan_loai) || '').trim();
  return ht === 'Thực tập' ? { hinh_thuc: '', phan_loai: pl || 'Thực tập' } : { hinh_thuc: ht, phan_loai: pl };
}
function obDoi(tay, goc) {
  if (!tay || !goc) return [];
  tay = Object.assign({}, tay, obNangPl(tay)); goc = Object.assign({}, goc, obNangPl(goc));
  /* v824: không thử việc thì tỷ lệ luôn 100 (cùng onboard.doi_khoa): ô 85% còn trong bản nháp không tính là sửa. */
  tay.ty_le_thu_viec = obTyLeTv(tay.thang_thu_viec, tay.ty_le_thu_viec); goc.ty_le_thu_viec = obTyLeTv(goc.thang_thu_viec, goc.ty_le_thu_viec);
  var c = function (k, v) {
    if (k === 'cach_tinh_luong') return obCachTinh(v);
    if (['luong_chinh_thuc', 'luong_gio', 'phu_cap', 'ty_le_thu_viec', 'thang_thu_viec', 'gio_chuan_tuan'].indexOf(k) >= 0) return (v == null || v === '') ? '' : String(+v);
    return String(v == null ? '' : v).trim().slice(0, k === 'ngay_bat_dau' ? 10 : 500);
  };
  return OB_O_KHOA.filter(function (k) { return c(k, tay[k]) !== c(k, goc[k]); });
}
function obDmy(s) {
  var m = String(s || '').match(/^(\d{4})-(\d{2})-(\d{2})/);
  return m ? m[3] + '/' + m[2] + '/' + m[1] : '';
}
/* Đọc ô đang gõ trên màn vào obTay (bản nháp và nút bấm dùng chung). */
function obDocO(k) {
  var s = obTay; if (!s) return s;
  var g = function (id) { var el = k.querySelector('#' + id); return el ? el.value : null; };
  ['ho_ten', 'sdt', 'email', 'chuc_danh', 'truong_bo_phan', 'ten_phu_cap', 'ngay_bat_dau'].forEach(function (f) {
    var v = g('ob_' + f); if (v != null) s[f] = v.trim();
  });
  var l = g('ob_luong'); if (l != null) s.luong_chinh_thuc = obSoTien(l);
  var lg = g('ob_luong_gio'); if (lg != null) s.luong_gio = obSoTien(lg);
  var pc = g('ob_phu_cap'); if (pc != null) s.phu_cap = obSoTien(pc);
  var tl = g('ob_ty_le'); if (tl != null) s.ty_le_thu_viec = tl.trim() === '' ? null : +tl.replace(',', '.');
  var gc = g('ob_gio_chuan'); if (gc != null) s.gio_chuan_tuan = gc.trim() === '' ? null : +gc.replace(',', '.');
  return s;
}

async function scrObPhieu(ungVien, ma, tuNhanVien) {
  if (tuNhanVien && qvChan('NSNV', 'Nhân viên')) return;
  var tieuDe = 'Phiếu onboard';
  frame(tieuDe, '<div class="emp"><div class="e1">⏳</div><div>Đang mở phiếu onboard...</div></div>');
  var kq;
  try { kq = await api(tuNhanVien ? 'vagabond.onboard.xem_nsnv' : 'vagabond.onboard.xem', ma ? { ma: ma } : { ung_vien: ungVien }); }
  catch (e) {
    frame(tieuDe, '<div class="emp"><div class="e1">⚠️</div><div>' + h(errMsg(e)) + '</div>' +
      '<button type="button" class="btn gh" data-obthu="1" style="margin:16px auto 0;width:auto;padding:0 16px">Thử lại</button></div>')
      .addEventListener('click', function (ev) { if (ev.target.closest('[data-obthu]')) go(function () { return scrObPhieu(ungVien, ma, tuNhanVien); }, true); });
    return;
  }
  obVe(kq);
}

function obVe(kq) {
  obDang = { uv: kq.ung_vien, kq: kq };
  var q = kq.quyen || {}, tt = kq.trang_thai || '';
  var suaDuoc = !!(q.luu || q.de_xuat) && tt !== 'Đã gửi Phòng Nhân sự';
  var s = Object.assign({}, kq.phieu || {});
  if (suaDuoc && obKhoiPhuc && obKhoiPhuc.ung_vien === kq.ung_vien) s = Object.assign(s, obKhoiPhuc);
  obKhoiPhuc = null;
  s.ung_vien = kq.ung_vien;
  obTay = suaDuoc ? s : null;
  var tieuDe = 'Phiếu onboard';
  var buoc = OB_BUOC.map(function (b, i) {
    var xong = b.tt.indexOf(tt) >= 0;
    return '<div style="flex:1 1 0;min-width:0;text-align:center"><div style="width:26px;height:26px;border-radius:50%;margin:0 auto 3px;display:flex;align-items:center;justify-content:center;' +
      'font-size:13px;font-weight:700;' + (xong ? 'background:#0d9488;color:#fff' : 'background:#f2f4f7;color:var(--ui-text-3,#98a2b3)') + '">' + (xong ? '✓' : (i + 1)) + '</div>' +
      '<div style="font-size:13px;color:' + (xong ? '#0f766e' : '#667085') + ';font-weight:700">' + b.t + '</div></div>';
  }).join('');
  var dau = '<div class="card" style="padding:16px">' +
    '<div style="font-size:20px;font-weight:700;color:var(--ui-ink,#101828);overflow-wrap:anywhere">' + h(s.ho_ten || '') + '</div>' +
    '<div style="font-size:13px;color:var(--ui-text-2,#475467);margin-top:4px">' + h([s.ten_bo_phan, obNangPl(s).hinh_thuc, obNangPl(s).phan_loai, s.noi_lam].filter(Boolean).join(' · ')) + '</div>' +
    '<div style="margin-top:8px">' + (tt ? obChip(tt === 'Trả lại' ? 'Bị trả lại' : tt, OB_TT_MAU[tt] || 'y') : obChip('Chưa đề xuất', 'r')) +
    (kq.email_tt === 'loi' ? ' ' + obChip('Gửi chưa được', 'r') : '') + '</div>' +
    '<div style="display:flex;flex-direction:row;gap:4px;margin-top:12px">' + buoc + '</div></div>';
  if (tt === 'Trả lại' && kq.ly_do_tra_lai) {
    dau += '<div class="card" style="padding:12px 16px;background:#fef3f2;border:1px solid #fecdca"><div style="font-size:13px;color:#b42318;font-weight:700">' +
      h(kq.tra_lai_boi || 'Người duyệt') + ' trả lại</div><div style="font-size:15px;color:var(--ui-ink,#101828);margin-top:4px;white-space:pre-line">' + h(kq.ly_do_tra_lai) + '</div></div>';
  }
  var nhan = function (t, phu) { return '<div style="font-size:13px;font-weight:700;color:var(--ui-text-2,#344054);margin:12px 0 4px">' + t + '</div>' + (phu ? '<div style="font-size:13px;color:var(--ui-text-2,#475467);margin:-4px 0 4px">' + phu + '</div>' : ''); };
  var o = function (id, gt, them) {
    return '<input class="nt" id="' + id + '" style="height:46px" value="' + h(gt == null ? '' : gt) + '"' + (them || '') + (suaDuoc ? '' : ' disabled') + '>';
  };
  var xem = function (t, v) {
    return '<div style="display:flex;flex-direction:row;justify-content:space-between;gap:10px;padding:8px 0;border-top:1px solid #f2f4f7;font-size:15px">' +
      '<span style="color:var(--ui-text-2,#475467)">' + t + '</span><b style="text-align:right;overflow-wrap:anywhere">' + h(v || 'Chưa có') + '</b></div>';
  };
  /* v997: chức danh khai theo bộ phận (màn Bộ phận). Bộ phận đã khai thì chọn, chưa khai thì gõ như cũ. */
  var obDsCv = function (bp) { return (bp && (kq.chuc_danh_bo_phan || {})[bp]) || []; };
  var obOCv = function () {
    var dsCv = obDsCv(s.bo_phan);
    if (!dsCv.length) return o('ob_chuc_danh', s.chuc_danh, ' maxlength="140"');
    var co = dsCv.indexOf(s.chuc_danh) >= 0;
    return '<button type="button" data-obcv="1" style="margin:0;min-height:46px;width:100%;text-align:left;padding:8px 12px;border-radius:10px;border:1.5px solid #d0d5dd;background:#fff;cursor:pointer;font-size:15px">' +
      (co ? h(s.chuc_danh) : '<span style="color:var(--ui-text-2,#475467)">Chọn chức danh</span>') + ' <span style="float:right;color:var(--ui-text-3,#98a2b3)">›</span></button>' +
      (!co && s.chuc_danh ? '<div style="font-size:13px;color:#b42318;margin-top:4px">Đang ghi ' + h(s.chuc_danh) + ', chưa có trong bộ phận này. Chọn lại chức danh trước khi đề xuất.</div>' : '');
  };
  var het = obHetThuViec(s.ngay_bat_dau, s.thang_thu_viec);
  var than = '';
  if (suaDuoc) {
    var chipTh = [0, 1, 2, 3, 4, 5, 6].map(function (n) {
      return posChipNut('data-obthang="' + n + '"', n ? n + ' tháng' : 'Không', +s.thang_thu_viec === n, false, '#0d9488').replace('style="', 'style="min-height:44px;');
    }).join('');
    var lc = kq.lua_chon || {};
    var chipLc = function (attr, ds, chon, mau) {
      return kmHangChip((ds || []).map(function (x) {
        return posChipNut(attr + '="' + h(x) + '"', h(x), chon === x, false, mau).replace('style="', 'style="min-height:44px;');
      }).join(''));
    };
    var theoGio = obCachTinh(s.cach_tinh_luong) === 'Theo giờ';
    than = '<div class="card" style="padding:4px 16px 16px"><div style="font-size:13px;font-weight:700;letter-spacing:.08em;color:var(--ui-text-3,#667085);margin-top:12px">ĐIỀN SẴN TỪ HỒ SƠ VÀ VỊ TRÍ TUYỂN</div>' +
      nhan('Họ và tên') + o('ob_ho_ten', s.ho_ten, ' maxlength="140"') +
      nhan('Số điện thoại', 'Người mới đăng nhập bằng mã Zalo gửi về số này. Không có email thì duyệt xong máy tự mời qua Zalo.') + o('ob_sdt', s.sdt, ' inputmode="tel" maxlength="20"') +
      nhan('Email', 'Không bắt buộc. Bỏ trống thì máy tự mời bằng số điện thoại; có email thì mời ở màn Mời nhân viên.') + o('ob_email', s.email, ' type="email" maxlength="140"') +
      nhan('Bộ phận') + '<button type="button" data-obbp="1" style="margin:0;min-height:46px;width:100%;text-align:left;padding:8px 12px;border-radius:10px;border:1.5px solid #d0d5dd;background:#fff;cursor:pointer;font-size:15px">' +
      (s.ten_bo_phan ? h(s.ten_bo_phan) : '<span style="color:var(--ui-text-3,#98a2b3)">Chọn bộ phận</span>') + ' <span style="float:right;color:var(--ui-text-3,#98a2b3)">›</span></button>' +
      nhan('Chức danh', obDsCv(s.bo_phan).length ? 'Chọn trong các chức danh của bộ phận. Ghi trên hợp đồng và email onboard.' : 'Ghi trên hợp đồng và email onboard, ví dụ Baker, Nhân viên bán hàng.') + obOCv() +
      nhan('Trưởng bộ phận', 'Người phụ trách trực tiếp, ghi như đang ghi trong tin onboard.') + o('ob_truong_bo_phan', s.truong_bo_phan, ' maxlength="140"') +
      nhan('Nơi làm', 'Điểm bán hoặc xưởng người mới đến làm.') + chipLc('data-obnl', lc.noi_lam, s.noi_lam, '#4338ca') +
      nhan('Hình thức làm việc', 'Điền sẵn từ vị trí tuyển, sửa nếu người mới làm khác.') + chipLc('data-obht', lc.hinh_thuc, s.hinh_thuc, '#0d9488') +
      nhan('Phân loại nhân viên', 'Nhân viên chính thức hay nhân viên thực tập.') + chipLc('data-obpl', lc.phan_loai, s.phan_loai, '#0d9488') + '</div>' +
      '<div class="card" style="padding:4px 16px 16px"><div style="font-size:13px;font-weight:700;letter-spacing:.08em;color:var(--ui-text-3,#667085);margin-top:12px">NGÀY VÀ LƯƠNG</div>' +
      nhan('Ngày bắt đầu tính lương') + o('ob_ngay_bat_dau', s.ngay_bat_dau, ' type="date"') +
      nhan('Cách tính lương', 'Theo tháng là lương cố định một tháng; theo giờ là lương giờ nhân số giờ công.') + chipLc('data-obctl', lc.cach_tinh_luong, obCachTinh(s.cach_tinh_luong), '#0d9488') +
      (theoGio ? nhan('Lương giờ', 'Đồng một giờ công.') + o('ob_luong_gio', obTienO(s.luong_gio), ' data-oso="tien" inputmode="numeric" placeholder="Ví dụ 30.000"')
        : nhan('Lương chính thức', 'Đồng một tháng.') + o('ob_luong', obTienO(s.luong_chinh_thuc), ' data-oso="tien" inputmode="numeric" placeholder="Ví dụ 7.000.000"')) +
      '<div style="display:grid;grid-template-columns:1fr 1fr;gap:10px"><div>' + nhan('Tên phụ cấp') + o('ob_ten_phu_cap', s.ten_phu_cap, ' maxlength="140" placeholder="Xe máy cá nhân"') + '</div>' +
      '<div>' + nhan('Phụ cấp') + o('ob_phu_cap', obTienO(s.phu_cap), ' data-oso="tien" inputmode="numeric" placeholder="0"') + '</div></div>' +
      nhan('Thời gian thử việc', 'Chọn Không nếu người mới làm chính thức ngay, hưởng đủ lương.') + kmHangChip(chipTh) +
      (+s.thang_thu_viec ? nhan('Lương thử việc', 'Phần trăm lương ' + (theoGio ? 'giờ' : 'chính thức') + ', từ 85 tới 100. Mặc định đặt trong Cài đặt nhân sự.') + o('ob_ty_le', s.ty_le_thu_viec, ' data-oso="1" inputmode="decimal"') : '') +
      '<div data-obhet="1" style="font-size:13px;color:var(--ui-text-2,#475467);margin-top:8px">' + obCauTv(s, het) + '</div>' +
      (obThucTap(s) ? nhan('Thời hạn thực tập', 'Thực tập sinh ký thoả thuận thực tập theo thời hạn này, không ký hợp đồng lao động.')
        : nhan('Thời hạn hợp đồng', 'Hợp đồng lao động soạn theo thời hạn này. Có thử việc thì hợp đồng tính từ ngày sau khi hết thử việc.')) +
      kmHangChip((lc.thoi_han_hd || []).map(function (x) {
        return posChipNut('data-obhd="' + h(x) + '"', x === OB_KHONG_XD ? 'Không thời hạn' : h(x), s.thoi_han_hd === x, false, '#0d9488').replace('style="', 'style="min-height:44px;');
      }).join('')) +
      '<div data-obhdngay="1" style="font-size:13px;color:var(--ui-text-2,#475467);margin-top:8px">' + h(obCauHdO(s)) + '</div></div>' +
      '<div class="card" style="padding:4px 16px 16px"><div style="font-size:13px;font-weight:700;letter-spacing:.08em;color:var(--ui-text-3,#667085);margin-top:12px">GIỜ LÀM VÀ BẢO HIỂM</div>' +
      nhan('Giờ chuẩn một tuần', 'Điền sẵn theo phiếu đã duyệt gần nhất của cùng bộ phận, sửa nếu khác. Tối đa 48 giờ.') + o('ob_gio_chuan', s.gio_chuan_tuan == null ? '' : String(s.gio_chuan_tuan).replace('.', ','), ' data-oso="1" inputmode="decimal" placeholder="Ví dụ 48"') +
      nhan('Ngày nghỉ trong tuần', 'Bộ phận văn phòng thường nghỉ thứ 7 và chủ nhật; bếp, quầy nghỉ theo ca.') + chipLc('data-obnn', lc.ngay_nghi, s.ngay_nghi, '#0d9488') +
      nhan('Bảo hiểm xã hội') + '<div data-obbhxh="1" style="font-size:15px;color:var(--ui-ink,#101828)">' + h(obCauBhxh(s) || 'Chọn ngày bắt đầu để thấy tháng bắt đầu đóng.') + '</div></div>';
  } else {
    than = '<div class="card" style="padding:8px 16px 12px">' +
      xem('Họ và tên', s.ho_ten) + xem('Số điện thoại', s.sdt) + xem('Email', s.email) + xem('Bộ phận', s.ten_bo_phan) +
      xem('Chức danh', s.chuc_danh) + xem('Trưởng bộ phận', s.truong_bo_phan) + xem('Nơi làm', s.noi_lam) + xem('Hình thức làm việc', obNangPl(s).hinh_thuc) +
      xem('Phân loại nhân viên', obNangPl(s).phan_loai) + xem('Bắt đầu tính lương', obDmy(s.ngay_bat_dau)) +
      xem('Cách tính lương', obCachTinh(s.cach_tinh_luong)) +
      (obCachTinh(s.cach_tinh_luong) === 'Theo giờ' ? xem('Lương giờ', s.luong_gio ? money(s.luong_gio) + ' đ/giờ' : '')
        : xem('Lương chính thức', s.luong_chinh_thuc ? money(s.luong_chinh_thuc) + ' đ' : '')) +
      (+s.phu_cap ? xem('Phụ cấp ' + (s.ten_phu_cap || '').toLowerCase(), money(s.phu_cap) + ' đ') : '') +
      xem('Thử việc', +s.thang_thu_viec ? s.thang_thu_viec + ' tháng, tới ' + obDmy(s.het_thu_viec || het) + ', hưởng ' + String(s.ty_le_thu_viec == null ? '' : s.ty_le_thu_viec).replace('.', ',') + '%' : 'Không thử việc, hưởng 100%') +
      xem(obThucTap(s) ? 'Thời hạn thực tập' : 'Thời hạn hợp đồng', obCauHd(s)) +
      xem('Giờ làm', obCauGio(s)) + xem('Bảo hiểm xã hội', obCauBhxh(s)) + '</div>';
  }
  /* Xem trước email: từ lúc đã duyệt (nút gửi) và sau khi gửi (đối chiếu). */
  var mail = '';
  if (tt === 'Đã duyệt' || tt === 'Đã gửi Phòng Nhân sự' || tt === 'Phòng Nhân sự đã duyệt') {
    var xt = kq.xem_truoc || {};
    mail = '<div class="card" style="padding:12px 16px"><div style="font-size:13px;font-weight:700;letter-spacing:.08em;color:var(--ui-text-3,#667085)">EMAIL GỬI PHÒNG NHÂN SỰ</div>' +
      '<div style="font-size:13px;color:var(--ui-text-2,#475467);margin:6px 0">Tới: ' + h((kq.email_pns || []).join(', ') || 'chưa có email, điền ở Cài đặt nhân sự') + '</div>' +
      '<div data-obmail="1" style="font-size:13px;line-height:1.55;background:#f9fafb;border:1px solid #eaecf0;border-radius:10px;padding:10px;white-space:pre-line;overflow-wrap:anywhere">' +
      '<b>' + h(xt.tieu_de || '') + '</b>\n' + h(xt.than || '') + '</div></div>';
  }
  var nk = (kq.nhat_ky || []).slice().reverse();
  var nkHtml = nk.length ? '<div class="card" style="padding:8px 16px"><div style="font-size:13px;font-weight:700;letter-spacing:.08em;color:var(--ui-text-3,#667085);margin:4px 0">NHẬT KÝ</div>' +
    nk.slice(0, 3).concat(nk.length > 3 ? [{ viec: 'và ' + (nk.length - 3) + ' dòng trước', nguoi: '', luc: '', ghi_chu: '' }] : []).map(function (x) {
      return '<div style="font-size:13px;color:var(--ui-text-2,#344054);padding:8px 0;border-top:1px solid #f2f4f7;overflow-wrap:anywhere">' +
        h([x.luc ? obDmy(x.luc) + ' ' + String(x.luc).slice(11, 16) : '', x.nguoi, x.viec].filter(Boolean).join(' · ')) +
        (x.ghi_chu ? '<div style="color:var(--ui-text-3,#667085)">' + h(x.ghi_chu) + '</div>' : '') + '</div>';
    }).join('') + '</div>' : '';
  /* Nút: một nút chính dính đáy, nút phụ viền. Chỉ hiện đúng nút máy chủ cho phép. */
  var nut = [];
  var nutPhu = function (attr, chu) { return '<button type="button" class="btn gh" ' + attr + ' style="margin:0;flex:1 1 0;min-height:48px">' + chu + '</button>'; };
  var nutChinh = function (attr, chu) { return '<button type="button" class="btn" ' + attr + ' style="margin:0;flex:1 1 0;min-height:48px">' + chu + '</button>'; };
  if (suaDuoc && (tt === '' || tt === 'Nháp' || tt === 'Trả lại')) {
    if (q.luu) nut.push(nutPhu('data-obluu="1"', 'Lưu nháp'));
    if (q.de_xuat) nut.push(nutChinh('data-obdexuat="1"', 'Đề xuất onboard'));
  } else if (tt === 'Chờ duyệt' && (q.duyet || q.tra_lai)) {
    nut.push(nutPhu('data-obtralai="duyet"', 'Trả lại'));
    nut.push(nutChinh('data-obduyet="1"', 'Duyệt'));
  } else if (tt === 'Đã duyệt' && q.gui) {
    nut.push(nutPhu('data-obchep="1"', 'Chép để dán Zalo'));
    nut.push(nutChinh('data-obgui="1"', +kq.gui_lan ? 'Gửi bản cập nhật' : 'Gửi Phòng Nhân sự'));
  } else if (tt === 'Đã gửi Phòng Nhân sự' && (q.pns_duyet || q.pns_tra_lai)) {
    nut.push(nutPhu('data-obtralai="pns"', +kq.ghi_nhan_thay ? 'Ghi nhận trả lại' : 'Trả lại'));
    nut.push(nutChinh('data-obpns="1"', +kq.ghi_nhan_thay ? 'Ghi nhận Nhân sự đã duyệt' : 'Duyệt onboard'));
  }
  /* Sửa phiếu đã duyệt hoặc đã được Phòng Nhân sự duyệt: phải đề xuất lại. */
  var deXuatLai = suaDuoc && q.de_xuat && ['Chờ duyệt', 'Đã duyệt', 'Phòng Nhân sự đã duyệt'].indexOf(tt) >= 0;
  var ghiChu = '';
  if (tt === 'Đã gửi Phòng Nhân sự' && +kq.ghi_nhan_thay && (q.pns_duyet || q.pns_tra_lai)) {
    ghiChu = 'Chưa có tài khoản Phòng Nhân sự: khi Phòng Nhân sự trả lời email, bấm ghi nhận đúng câu trả lời của họ.';
  } else if (tt === 'Đã gửi Phòng Nhân sự') {
    ghiChu = 'Đang chờ Phòng Nhân sự duyệt. Phòng Nhân sự trả lại thì phiếu về quản lý để sửa.';
  } else if (tt === 'Đã duyệt' && !+kq.co_email_pns) {
    ghiChu = 'Chưa có email Phòng Nhân sự. Kế toán hoặc giám đốc điền ở Nhân sự, Cài đặt nhân sự rồi mới gửi được.';
  } else if (tt === 'Phòng Nhân sự đã duyệt' && !kq.ho_so) {
    ghiChu = 'Phòng Nhân sự đã duyệt.';
  }
  /* v701: hồ sơ nhân sự người mới tự hoàn thiện. Quản lý chỉ thấy trạng thái, không thấy giấy tờ. */
  var hsTom = '';
  if (kq.ho_so) {
    var hn = kq.ho_so.nhan || ['Chưa gửi', 'y'];
    hsTom = '<div class="card" data-obhoso="1" style="padding:12px 16px"><div style="font-size:13px;font-weight:700;letter-spacing:.08em;color:var(--ui-text-3,#667085)">HỒ SƠ NHÂN SỰ CỦA NGƯỜI MỚI</div>' +
      '<div style="display:flex;flex-direction:row;flex-wrap:wrap;gap:6px;margin-top:8px">' + obChip(hn[0], hn[1] === 'g' ? 'g' : (hn[1] === 'r' ? 'r' : 'y')) +
      obChip(kq.ho_so.xong + ' / ' + kq.ho_so.tong + ' phần', kq.ho_so.xong >= kq.ho_so.tong ? 'g' : 'y') +
      (kq.ho_so.email_tt === 'loi' ? obChip('Email mời chưa gửi được', 'r') : '') + '</div>' +
      '<div style="font-size:13px;color:var(--ui-text-2,#475467);margin-top:8px;line-height:1.5">Hệ thống đã tạo tài khoản app và gửi email mời người mới điền hồ sơ. Giấy tờ chỉ người mới, Kế toán, giám đốc và Phòng Nhân sự xem được.</div>' +
      (kq.ho_so.email_tt === 'loi' && +kq.gui_lai_moi ? '<button type="button" class="btn gh" data-obmoi="' + h(kq.ho_so.ma) + '" style="margin:8px 0 0;min-height:44px">Gửi lại email mời</button>' : '') + '</div>';
  }
  var html = dau + hsTom + than + mail + (ghiChu ? '<div style="font-size:13px;color:var(--ui-text-2,#475467);margin:4px 16px 12px;line-height:1.5">' + h(ghiChu) + '</div>' : '') + nkHtml +
    (deXuatLai ? '<div style="margin:8px 16px"><button type="button" class="btn gh" data-obdexuat="lai" style="margin:0;min-height:48px">Đề xuất lại sau khi sửa</button></div>' : '') +
    '<div style="height:20px"></div>';
  /* v701: nút ở thanh đáy chung của khung (frame footer, .vf) như mọi màn theo giao diện mới. */
  var k = frame(tieuDe, html, nut.length ? { footer: '<div style="display:flex;flex-direction:row;gap:8px">' + nut.join('') + '</div>' } : {});
  var veLai = function () { go(function () { obKhoiPhuc = obTay; return scrObPhieu(kq.ung_vien); }, true); };
  var sau = function (moi, xong) {
    busy(false);
    if (moi && +moi.xung_dot) toast('Phiếu vừa được người khác cập nhật. Đã mở bản mới nhất.', 4500);
    else if (moi && +moi.da_xu_ly) toast('Phiếu đã được người khác xử lý trước.', 4500);
    else toast(moi && moi.moi_nhan_vien ? xong + ' ' + moi.moi_nhan_vien : xong, moi && moi.moi_nhan_vien ? 6000 : 3500);
    obKhoiPhuc = null;
    obVe(moi);
  };
  var goi = async function (method, args, xong) {
    busy(true);
    try { sau(await api(method, Object.assign({ ban_luu: kq.ban_luu }, args)), xong); }
    catch (e) { busy(false); toast(errMsg(e), 5500); }
  };
  k.addEventListener('input', function (e) {
    if (!obTay || !e.target.id || e.target.id.indexOf('ob_') !== 0) return;
    obDocO(k);
    if (e.target.id === 'ob_ngay_bat_dau') {
      var o2 = k.querySelector('[data-obhet]'), hh = obHetThuViec(obTay.ngay_bat_dau, obTay.thang_thu_viec);
      if (o2) o2.textContent = obCauTv(obTay, hh);
      var o3 = k.querySelector('[data-obhdngay]');
      if (o3) o3.textContent = obCauHdO(obTay);
      var o4 = k.querySelector('[data-obbhxh]');
      if (o4) o4.textContent = obCauBhxh(obTay) || 'Chọn ngày bắt đầu để thấy tháng bắt đầu đóng.';
    }
  });
  /* Còn ô đã sửa chưa đề xuất lại thì không cho Duyệt, Gửi, Ghi nhận, Chép: các nút này
     dùng bản máy chủ, bấm là duyệt số cũ và mất số vừa gõ. */
  var chanKhiSua = function () {
    if (!obTay) return false;
    obDocO(k);
    var doi = obDoi(obTay, kq.phieu);
    if (!doi.length) return false;
    toast('Bạn vừa sửa phiếu mà chưa lưu. Bấm Đề xuất lại sau khi sửa để duyệt lại, hoặc tải lại màn để bỏ phần vừa sửa.', 6000);
    return true;
  };
  var obBam = async function (e) {
    var t;
    if (e.target.closest('[data-obduyet],[data-obgui],[data-obpns],[data-obchep]') && chanKhiSua()) return;
    if ((t = e.target.closest('[data-obthang]'))) { obDocO(k); obTay.thang_thu_viec = +t.getAttribute('data-obthang'); veLai(); return; }
    var chipO = { 'data-obnl': 'noi_lam', 'data-obht': 'hinh_thuc', 'data-obpl': 'phan_loai', 'data-obctl': 'cach_tinh_luong', 'data-obhd': 'thoi_han_hd', 'data-obnn': 'ngay_nghi' };
    for (var a in chipO) {
      if ((t = e.target.closest('[' + a + ']'))) { obDocO(k); obTay[chipO[a]] = t.getAttribute(a); veLai(); return; }
    }
    if (e.target.closest('[data-obcv]')) {
      obDocO(k);
      var dsCv = obDsCv(obTay.bo_phan);
      sheet('Chọn chức danh', dsCv.map(function (x) { return { value: x, label: x }; }), obTay.chuc_danh, function (it) { obTay.chuc_danh = it.value; veLai(); }, dsCv.length > 8 ? 'tim' : false);
      return;
    }
    if (e.target.closest('[data-obbp]')) {
      obDocO(k);
      var bp = ((tdKq && tdKq.bo_phan) || []).map(function (x) { return { value: x.k, label: x.ten }; });
      if (!bp.length) { try { tdKq = await api('vagabond.tuyen_dung.bo_phan_onboard', {}); bp = (tdKq.bo_phan || []).map(function (x) { return { value: x.k, label: x.ten }; }); } catch (e2) { toast(errMsg(e2), 4000); return; } }
      sheet('Chọn bộ phận', bp, obTay.bo_phan, function (it) {
        var doiBp = obTay.bo_phan !== it.value;
        obTay.bo_phan = it.value; obTay.ten_bo_phan = it.label;
        /* v888: giờ chuẩn theo bộ phận (anh Việt chốt 17/12): đổi bộ phận thì điền giờ, ngày nghỉ của bộ phận
           đó; bộ phận chưa có phiếu nào ghi giờ thì để trống, không mang lịch của bộ phận trước (Codex #852).
           Chọn lại đúng bộ phận đang chọn thì giữ giờ đã sửa. */
        if (doiBp) {
          var lich = (kq.lich_bo_phan || {})[it.value];
          obTay.gio_chuan_tuan = lich ? lich.gio_chuan_tuan : null;
          obTay.ngay_nghi = lich ? lich.ngay_nghi : '';
          /* v997: bộ phận mới có khai chức danh mà không có chức danh đang ghi thì để trống cho chọn lại. */
          if (obDsCv(it.value).length && obDsCv(it.value).indexOf(obTay.chuc_danh) < 0) obTay.chuc_danh = '';
        }
        veLai();
      }, true);
      return;
    }
    if ((t = e.target.closest('[data-obluu],[data-obdexuat]'))) {
      obDocO(k);
      var dx = t.hasAttribute('data-obdexuat');
      if (dx && ['Đã duyệt', 'Phòng Nhân sự đã duyệt'].indexOf(tt) >= 0 &&
        !(await confirmSheet('Đề xuất lại onboard?', 'Phiếu về Chờ duyệt. Kế toán hoặc giám đốc duyệt lại rồi mới gửi bản cập nhật cho Phòng Nhân sự.', 'Đề xuất lại'))) return;
      return goi('vagabond.onboard.luu', { ung_vien: kq.ung_vien, du_lieu: JSON.stringify(obTay), de_xuat: dx ? 1 : 0 },
        dx ? 'Đã gửi đề xuất onboard. Kế toán hoặc giám đốc duyệt trong Việc cần làm.' : 'Đã lưu nháp phiếu onboard.');
    }
    if (e.target.closest('[data-obduyet]')) return goi('vagabond.onboard.duyet', { ma: kq.ma }, 'Đã duyệt.');
    if ((t = e.target.closest('[data-obtralai]'))) {
      var ld = await promptSheet('Lý do trả lại', 'Ví dụ: lương chưa đúng bậc, sai ngày bắt đầu');
      if (ld == null) return;
      return goi(t.getAttribute('data-obtralai') === 'pns' ? 'vagabond.onboard.pns_tra_lai' : 'vagabond.onboard.tra_lai',
        { ma: kq.ma, ly_do: ld }, 'Đã trả lại phiếu cho quản lý.');
    }
    if (e.target.closest('[data-obgui]')) {
      if (!(await confirmSheet(+kq.gui_lan ? 'Gửi bản cập nhật?' : 'Gửi Phòng Nhân sự?', 'Email đi tới ' + ((kq.email_pns || []).join(', ') || 'Phòng Nhân sự') + '.', +kq.gui_lan ? 'Gửi bản cập nhật' : 'Gửi Phòng Nhân sự'))) return;
      return goi('vagabond.onboard.gui', { ma: kq.ma }, 'Đã gửi Phòng Nhân sự.');
    }
    if (e.target.closest('[data-obpns]')) {
      if (!(await confirmSheet(+kq.ghi_nhan_thay ? 'Ghi nhận Phòng Nhân sự đã duyệt?' : 'Duyệt onboard?',
        'Ứng viên chuyển sang Đã nhận việc. Hệ thống tạo tài khoản app và gửi email mời người mới hoàn thiện hồ sơ nhân sự.', +kq.ghi_nhan_thay ? 'Ghi nhận đã duyệt' : 'Duyệt onboard'))) return;
      return goi('vagabond.onboard.pns_duyet', { ma: kq.ma }, 'Đã ghi Phòng Nhân sự duyệt onboard. Đã mời người mới hoàn thiện hồ sơ.');
    }
    if ((t = e.target.closest('[data-obmoi]'))) {
      busy(true);
      try { await api('vagabond.ho_so_nhan_su.gui_lai_thu_moi', { ma: t.getAttribute('data-obmoi') }); busy(false); toast('Đã gửi lại email mời.', 3500); }
      catch (e4) { busy(false); toast(errMsg(e4), 5000); }
      return;
    }
    if (e.target.closest('[data-obchep]')) {
      var xt2 = kq.xem_truoc || {};
      try { await navigator.clipboard.writeText((xt2.tieu_de || '') + '\n' + (xt2.than || '')); toast('Đã chép nội dung onboard, dán vào Zalo được.', 3000); }
      catch (e3) { toast('Máy không cho chép tự động. Bấm giữ vào khung email để chép.', 4500); }
    }
  };
  obGanBam(k, obBam);
}

/* v701: gắn một hàm bấm cho thân màn và thanh đáy của khung (thanh đáy .vf nằm ngoài thân
   màn, xem thu_chan_man.py). Gán bằng onclick trên phần tử vừa vẽ nên vẽ lại không chồng bộ nghe. */
function obGanBam(than, bam) {
  than.onclick = bam;
  var vf = than.parentNode && than.parentNode.querySelector('.vf');
  if (vf) vf.onclick = bam;
}

/* ---------- Cài đặt nhân sự (ô thứ 7 của mục Nhân sự, chỉ Kế toán và giám đốc) ---------- */
var OB_VAI_CAI_DAT = ['Accounts Manager', 'AP Kiểm soát (FIN)', 'Giám đốc', 'AP Giám đốc', 'System Manager'];
function coQuyenCaiDatNs() { return OB_VAI_CAI_DAT.some(function (v) { return hasRole(v); }); }
/* v799 (anh Việt 13/12/2026): ai mở được các màn Cài đặt nhân sự: Kế toán, giám đốc, hoặc vai riêng
   VGB - Cài đặt nhân sự (gán cho quản lý không phải Kế toán). Khớp cham_cong.la_cai_dat_ns ở máy chủ.
   coQuyenCaiDatNs giữ nguyên cho Báo cáo nhân sự, Mời nhân viên, ô Nhân viên. */
var VAI_CAI_DAT_NS = 'VGB - Cài đặt nhân sự';
function coMoCaiDatNs() { return !!(coQuyenCaiDatNs() || hasRole(VAI_CAI_DAT_NS)); }
/* Ai mở được ô Nhân viên: Kế toán, giám đốc, Phòng Nhân sự, và người được gán nút Nhân viên ở Quyền nhân sự
   (v706, Codex #640: máy chủ tính ql_nv ở cham_cong.tom_tat_trang_chu). Một nguồn cho ô trên trang chủ và màn
   Nhân viên; máy chủ vẫn chặn thật ở thu_viec.nhan_vien. */
function coQuyenXemNv() {
  var cc = (typeof S !== 'undefined' && S && S.chamCong) || {};
  return !!(coQuyenCaiDatNs() || hasRole('VGB - Phòng Nhân sự') || +cc.ql_nv);
}

function nsCdTenTk(kq, u) {
  var x = (kq.tai_khoan_chon || []).filter(function (y) { return y.k === u; })[0];
  return x ? x.ten : (kq.ten_tai_khoan || u);
}

async function scrNsCaiDat() {
  var tieuDe = 'Cài đặt nhân sự';
  if (!coMoCaiDatNs()) { frame(tieuDe, '<div class="emp"><div class="e1">🔒</div><div>Cài đặt nhân sự chỉ mở cho Kế toán, giám đốc và người có vai Cài đặt nhân sự.</div></div>'); return; }
  frame(tieuDe, '<div class="emp"><div class="e1">⏳</div><div>Đang đọc cài đặt...</div></div>');
  var kq;
  try { kq = await api('vagabond.onboard.cai_dat_xem', {}); }
  catch (e) { frame(tieuDe, '<div class="emp"><div class="e1">⚠️</div><div>' + h(errMsg(e)) + ' Tải lại màn để thử lại.</div></div>'); return; }
  nsCdHs = null; nsCdTv = null;
  nsCdVe(kq);
}

/* v702: nhóm Thử việc (thu_viec.cai_dat_cho_man). Giữ ô đang sửa qua các lần vẽ lại màn
   cho tới khi bấm Lưu cài đặt, như nhóm Hồ sơ. */
var nsCdTv = null;
function nsCdTvHtml(kq) {
  var tv = kq.thu_viec || {}, md = tv.mac_dinh || {}, st = nsCdTv;
  return '<div class="card" style="padding:4px 16px 16px"><div style="font-size:15px;font-weight:700;margin-top:12px">Thử việc</div>' +
    '<div style="font-size:13px;color:var(--ui-text-2,#475467);margin-top:4px;line-height:1.5">Trước ngày hết thử việc, hệ thống tạo phiếu đánh giá trong Việc cần làm của trưởng bộ phận đã đề xuất onboard. Kế toán hoặc giám đốc duyệt, rồi gửi Phòng Nhân sự ký hợp đồng.</div>' +
    '<div style="font-size:13px;font-weight:700;color:var(--ui-text-2,#344054);margin:12px 0 4px">Nhắc đánh giá trước khi hết thử việc (ngày)</div>' +
    '<input class="nt" data-nscdtv="nhac_danh_gia_tv" style="height:46px" data-oso="tien" inputmode="numeric" value="' + h(st.nhac_danh_gia_tv) + '" placeholder="Để trống: ' + h(md.nhac_danh_gia_tv) + '">' +
    '<div style="font-size:13px;color:var(--ui-text-2,#475467);margin-top:4px">Từ 0 tới 30 ngày. 0 là tạo phiếu đúng ngày hết thử việc.</div>' +
    '<div style="font-size:13px;font-weight:700;color:var(--ui-text-2,#344054);margin:12px 0 4px">Tiêu chí đánh giá</div>' +
    '<div style="font-size:13px;color:var(--ui-text-2,#475467);margin:-4px 0 4px">Mỗi dòng một tiêu chí, tối đa 8. Mỗi tiêu chí chấm 1 tới 5 điểm. Để trống dùng 5 tiêu chí mặc định. Phiếu đã chấm giữ tiêu chí lúc chấm.</div>' +
    '<textarea class="nt" data-nscdtv="tieu_chi_tv" rows="5" placeholder="' + h(md.tieu_chi_tv) + '">' + h(st.tieu_chi_tv) + '</textarea></div>';
}

/* v701: nhóm Hồ sơ nhân sự của Cài đặt nhân sự. Giữ ô đang sửa qua các lần vẽ lại màn
   (chọn tài khoản, chọn chế độ một mục) cho tới khi bấm Lưu cài đặt. */
var nsCdHs = null;
var NS_CD_CHE_DO = [
  { v: 'bb', t: 'Bắt buộc', p: 'Người mới phải điền mục này mới gửi duyệt được.' },
  { v: 'han', t: 'Bổ sung trong 30 ngày', p: 'Thiếu vẫn gửi duyệt và đi làm được. Máy nhắc ở màn Chấm công tới khi nhân viên bổ sung đủ.' },
  { v: 'khong', t: 'Không bắt buộc', p: 'Mục vẫn hiện, người mới điền hay để trống đều được.' },
  { v: 'an', t: 'Ẩn', p: 'Mục không hiện trên hồ sơ. Bật lại khi Phòng Nhân sự cần cho thủ tục.' }
];
function nsCdHsKhoi(kq) {
  var hs = kq.ho_so || {}, t = hs.tho || {}, muc = {};
  (hs.muc || []).forEach(function (m) { muc[m.k] = m.dung; });
  var o = {};
  Object.keys(hs.mac_dinh || {}).forEach(function (k) { o[k] = t[k] == null ? '' : String(t[k]); });
  return { o: o, muc: muc };
}
function nsCdHsHtml(kq) {
  var hs = kq.ho_so || {}, st = nsCdHs, md = hs.mac_dinh || {}, ten = hs.ten || {};
  var nhom = '', truoc = '';
  (hs.muc || []).forEach(function (m) {
    if (m.ten_phan !== truoc) { nhom += '<div style="font-size:13px;font-weight:700;letter-spacing:.06em;color:var(--ui-text-3,#667085);margin:14px 0 2px">' + h(m.ten_phan.toUpperCase()) + '</div>'; truoc = m.ten_phan; }
    var v = st.muc[m.k] || m.mac_dinh;
    var chu = v === 'han' ? 'Trong 30 ngày' : (NS_CD_CHE_DO.filter(function (x) { return x.v === v; })[0] || {}).t || v;
    nhom += '<div ' + (+m.khoa ? '' : 'role="button" tabindex="0" data-phim="1" data-nscdmuc="' + h(m.k) + '" ') +
      'style="display:flex;flex-direction:row;align-items:center;justify-content:space-between;gap:10px;min-height:48px;border-top:1px solid #f2f4f7;cursor:' + (+m.khoa ? 'default' : 'pointer') + '">' +
      '<div style="font-size:15px;min-width:0">' + h(m.ten) + (+m.khoa ? '<div style="font-size:13px;color:var(--ui-text-2,#475467)">Hồ sơ Nhân viên cần ngày sinh nên luôn bắt buộc.</div>' : '') + '</div>' +
      '<span style="display:inline-block;border-radius:var(--ui-r-999,999px);padding:3px 10px;font-size:13px;font-weight:700;white-space:nowrap;' +
      (v === 'bb' ? 'background:#dcfce7;color:#166534' : v === 'han' ? 'background:#fef3c7;color:#92400e' : (v === 'an' ? 'background:#f2f4f7;color:var(--ui-text-2,#475467)' : 'background:#e0f2fe;color:#075985')) + '">' + h(+m.khoa ? 'Luôn bắt buộc' : chu) + '</span></div>';
  });
  var so = Object.keys(md).map(function (k) {
    return '<div style="font-size:13px;font-weight:700;color:var(--ui-text-2,#344054);margin:12px 0 4px">' + h(ten[k] || k) + '</div>' +
      '<input class="nt" data-nscdhs="' + h(k) + '" style="height:46px" data-oso="tien" inputmode="numeric" value="' + h(st.o[k]) + '" placeholder="Để trống: ' + h(md[k]) + '">';
  }).join('');
  return '<div class="card" style="padding:4px 16px 16px"><div style="font-size:15px;font-weight:700;margin-top:12px">Hồ sơ nhân sự</div>' +
    '<div style="font-size:13px;color:var(--ui-text-2,#475467);margin-top:4px;line-height:1.5">Người mới tự điền sau khi Phòng Nhân sự duyệt onboard. Bấm một mục để chọn Bắt buộc, Bổ sung trong 30 ngày, Không bắt buộc hoặc Ẩn. Hạn 30 ngày tính từ ngày vào làm; người đã vào làm từ trước thì tính từ ngày lưu mức này.</div>' +
    nhom + so + '<div style="font-size:13px;color:var(--ui-text-2,#475467);margin-top:8px">Ô để trống dùng số mặc định. Nhắc 0 ngày là không nhắc; giữ giấy tờ 0 ngày là xoá ngay khi hồ sơ Nhân viên ghi nghỉ việc.</div></div>';
}

function nsCdVe(kq) {
  var t = kq.tho || {}, md = kq.mac_dinh || {};
  if (!nsCdHs) nsCdHs = nsCdHsKhoi(kq);
  if (!nsCdTv) { var tvt = (kq.thu_viec || {}).tho || {}; nsCdTv = { nhac_danh_gia_tv: tvt.nhac_danh_gia_tv == null ? '' : String(tvt.nhac_danh_gia_tv), tieu_chi_tv: tvt.tieu_chi_tv || '' }; }
  var s = {
    email_phong_nhan_su: (kq.email_phong_nhan_su || []).join('\n'),
    dong_gui_ke_toan: t.dong_gui_ke_toan == null ? +md.dong_gui_ke_toan : +t.dong_gui_ke_toan,
    tai_khoan_phong_nhan_su: kq.tai_khoan_phong_nhan_su || '',
    pns_thao_tac: +t.pns_thao_tac ? 1 : 0,
    ty_le_thu_viec: t.ty_le_thu_viec == null ? '' : t.ty_le_thu_viec,
    thang_thu_viec: t.thang_thu_viec == null ? '' : t.thang_thu_viec,
    tieu_de_email: t.tieu_de_email || '', loi_mo_dau: t.loi_mo_dau || ''
  };
  var nhan = function (tt, phu) { return '<div style="font-size:13px;font-weight:700;color:var(--ui-text-2,#344054);margin:12px 0 4px">' + tt + '</div>' + (phu ? '<div style="font-size:13px;color:var(--ui-text-2,#475467);margin:-4px 0 4px">' + phu + '</div>' : ''); };
  var html = '<div class="card" style="padding:4px 16px 16px"><div style="font-size:15px;font-weight:700;margin-top:12px">Onboard</div>' +
    nhan('Email Phòng Nhân sự', 'Nơi nhận email onboard. Nhiều địa chỉ thì mỗi dòng một địa chỉ.') +
    '<textarea class="nt" id="nscd_email" rows="2">' + h(s.email_phong_nhan_su) + '</textarea>' +
    '<div style="display:flex;flex-direction:row;align-items:center;justify-content:space-between;gap:10px;margin-top:12px;min-height:44px">' +
    '<div><div style="font-size:15px;font-weight:700">Đồng gửi email Kế toán</div><div style="font-size:13px;color:var(--ui-text-2,#475467)">Kế toán nhận một bản mỗi lần gửi onboard.</div></div>' +
    tdCongTac('data-nscddong="1" aria-label="Đồng gửi email Kế toán"', s.dong_gui_ke_toan) + '</div>' +
    nhan('Tài khoản Phòng Nhân sự', 'Tài khoản mang chức vụ VGB - Phòng Nhân sự. Để trống thì Kế toán hoặc giám đốc ghi nhận thay khi Phòng Nhân sự trả lời email.') +
    '<button type="button" data-nscdtk="1" style="margin:0;min-height:46px;width:100%;text-align:left;padding:8px 12px;border-radius:10px;border:1.5px solid #d0d5dd;background:#fff;cursor:pointer;font-size:15px">' +
    (s.tai_khoan_phong_nhan_su ? h(nsCdTenTk(kq, s.tai_khoan_phong_nhan_su)) : '<span style="color:var(--ui-text-3,#98a2b3)">Chưa dùng tài khoản, ghi nhận thay</span>') +
    ' <span style="float:right;color:var(--ui-text-3,#98a2b3)">›</span></button>' +
    ((kq.tai_khoan_chon || []).length ? '' : '<div style="font-size:13px;color:#92400e;margin-top:4px">Chưa có tài khoản nào mang chức vụ VGB - Phòng Nhân sự. Quản trị hệ thống tạo tài khoản và gán chức vụ trong Quản lý người dùng.</div>') +
    /* v787 (kế hoạch #731 phần 5): giữ tài khoản Phòng Nhân sự để xem, công tắc quyết ai làm bước duyệt. */
    '<div style="display:flex;flex-direction:row;align-items:center;justify-content:space-between;gap:10px;margin-top:12px;min-height:44px">' +
    '<div><div style="font-size:15px;font-weight:700">Phòng Nhân sự duyệt trên app</div><div style="font-size:13px;color:var(--ui-text-2,#475467)">Tắt: tài khoản Phòng Nhân sự chỉ xem và xuất bảng công; Kế toán hoặc giám đốc duyệt hồ sơ, ghi nhận onboard và thử việc. Bật: Phòng Nhân sự làm các bước này, mời, xếp lịch, sửa giờ, duyệt yêu cầu.</div></div>' +
    tdCongTac('data-nscdpns="1" aria-label="Phòng Nhân sự duyệt trên app"', s.pns_thao_tac) + '</div>' +
    '<div style="display:grid;grid-template-columns:1fr 1fr;gap:10px"><div>' +
    nhan('Lương thử việc (%)') + '<input class="nt" id="nscd_tl" style="height:46px" data-oso="1" inputmode="decimal" value="' + h(s.ty_le_thu_viec) + '" placeholder="Để trống: ' + h(md.ty_le_thu_viec) + '">' + '</div><div>' +
    nhan('Thử việc (tháng)') + '<input class="nt" id="nscd_th" style="height:46px" data-oso="tien" inputmode="numeric" value="' + h(s.thang_thu_viec) + '" placeholder="Để trống: ' + h(md.thang_thu_viec) + '">' + '</div></div>' +
    '<div style="font-size:13px;color:var(--ui-text-2,#475467);margin-top:4px">Ô để trống dùng số mặc định. Thử việc 0 tháng là không thử việc.</div>' +
    nhan('Tiêu đề email', 'Để trống dùng mẫu sẵn. Chữ {ho_ten} và {ngay_bat_dau} tự thay bằng thông tin người mới.') +
    '<input class="nt" id="nscd_td" style="height:46px" maxlength="500" value="' + h(s.tieu_de_email) + '" placeholder="' + h(md.tieu_de_email) + '">' +
    nhan('Lời mở đầu email', 'Để trống dùng mẫu sẵn.') +
    '<textarea class="nt" id="nscd_md" rows="2" maxlength="500" placeholder="' + h(md.loi_mo_dau) + '">' + h(s.loi_mo_dau) + '</textarea></div>' +
    nsCdHsHtml(kq) + nsCdTvHtml(kq) +
    '<div style="font-size:13px;color:var(--ui-text-2,#475467);margin:4px 16px 12px;line-height:1.5">Các nhóm khác của Cài đặt nhân sự (chấm công, lịch, yêu cầu) có ở các đợt sau.</div>' +
    '<div style="height:20px"></div>';
  var k = frame('Cài đặt nhân sự', html, { footer: '<button type="button" class="btn" data-nscdluu="1" style="margin:0;min-height:48px">Lưu cài đặt</button>' });
  var nhoO = function () {
    var g0 = function (id) { return (k.querySelector('#' + id) || {}).value; };
    s.email_phong_nhan_su = g0('nscd_email') || ''; s.ty_le_thu_viec = g0('nscd_tl') || ''; s.thang_thu_viec = g0('nscd_th') || '';
    s.tieu_de_email = g0('nscd_td') || ''; s.loi_mo_dau = g0('nscd_md') || '';
    k.querySelectorAll('[data-nscdhs]').forEach(function (x) { nsCdHs.o[x.getAttribute('data-nscdhs')] = x.value; });
    k.querySelectorAll('[data-nscdtv]').forEach(function (x) { nsCdTv[x.getAttribute('data-nscdtv')] = x.value; });
  };
  var veLaiCd = function () {
    nsCdVe(Object.assign({}, kq, { tai_khoan_phong_nhan_su: s.tai_khoan_phong_nhan_su, email_phong_nhan_su: String(s.email_phong_nhan_su).split(/\n+/).filter(Boolean),
      tho: Object.assign({}, t, { pns_thao_tac: s.pns_thao_tac, dong_gui_ke_toan: s.dong_gui_ke_toan, ty_le_thu_viec: s.ty_le_thu_viec === '' ? null : s.ty_le_thu_viec,
        thang_thu_viec: s.thang_thu_viec === '' ? null : s.thang_thu_viec, tieu_de_email: s.tieu_de_email, loi_mo_dau: s.loi_mo_dau }) }));
  };
  var cdBam = async function (e) {
    var tm;
    if ((tm = e.target.closest('[data-nscdmuc]'))) {
      nhoO();
      var mk = tm.getAttribute('data-nscdmuc');
      var mm = ((kq.ho_so || {}).muc || []).filter(function (x) { return x.k === mk; })[0] || {};
      sheet(mm.ten || 'Mục hồ sơ', NS_CD_CHE_DO.map(function (x) { return { value: x.v, label: x.t + (x.v === mm.mac_dinh ? ' (mặc định)' : ''), phu: x.p }; }),
        nsCdHs.muc[mk] || mm.mac_dinh, function (it) { nsCdHs.muc[mk] = it.value; veLaiCd(); });
      return;
    }
    if (e.target.closest('[data-nscdtk]')) {
      nhoO();
      var ds = [{ value: '', label: 'Chưa dùng tài khoản, ghi nhận thay' }].concat((kq.tai_khoan_chon || []).map(function (x) { return { value: x.k, label: x.ten }; }));
      sheet('Tài khoản Phòng Nhân sự', ds, s.tai_khoan_phong_nhan_su, function (it) {
        s.tai_khoan_phong_nhan_su = it.value;
        nsCdVe(Object.assign({}, kq, { tai_khoan_phong_nhan_su: it.value, email_phong_nhan_su: String(s.email_phong_nhan_su).split(/\n+/).filter(Boolean),
          tho: Object.assign({}, t, { pns_thao_tac: s.pns_thao_tac, dong_gui_ke_toan: s.dong_gui_ke_toan, ty_le_thu_viec: s.ty_le_thu_viec === '' ? null : s.ty_le_thu_viec,
            thang_thu_viec: s.thang_thu_viec === '' ? null : s.thang_thu_viec, tieu_de_email: s.tieu_de_email, loi_mo_dau: s.loi_mo_dau }) }));
      }, ds.length > 8);
      return;
    }
    if (e.target.closest('[data-nscdpns]')) { s.pns_thao_tac = s.pns_thao_tac ? 0 : 1; var cp = e.target.closest('[data-nscdpns]'); cp.outerHTML = tdCongTac('data-nscdpns="1" aria-label="Phòng Nhân sự duyệt trên app"', s.pns_thao_tac); return; }
    if (e.target.closest('[data-nscddong]')) { s.dong_gui_ke_toan = s.dong_gui_ke_toan ? 0 : 1; var c = e.target.closest('[data-nscddong]'); c.outerHTML = tdCongTac('data-nscddong="1" aria-label="Đồng gửi email Kế toán"', s.dong_gui_ke_toan); return; }
    if (!e.target.closest('[data-nscdluu]')) return;
    var g = function (id) { return (k.querySelector('#' + id) || {}).value || ''; };
    var du = {
      email_phong_nhan_su: g('nscd_email'), dong_gui_ke_toan: s.dong_gui_ke_toan, tai_khoan_phong_nhan_su: s.tai_khoan_phong_nhan_su, pns_thao_tac: s.pns_thao_tac,
      ty_le_thu_viec: g('nscd_tl').trim() === '' ? null : g('nscd_tl').trim().replace(',', '.'),
      thang_thu_viec: g('nscd_th').trim() === '' ? null : g('nscd_th').trim(),
      tieu_de_email: g('nscd_td'), loi_mo_dau: g('nscd_md')
    };
    /* v701: nhóm Hồ sơ nhân sự lưu cùng lượt. Ô trống gửi null (dùng mặc định), 0 là 0. */
    nhoO();
    Object.keys(nsCdHs.o).forEach(function (kk) { var v = String(nsCdHs.o[kk] == null ? '' : nsCdHs.o[kk]).trim(); du[kk] = v === '' ? null : v; });
    du.muc_ho_so = JSON.stringify(nsCdHs.muc);
    /* v702: nhóm Thử việc. Ô trống gửi null (dùng mặc định), 0 ngày là 0. */
    du.nhac_danh_gia_tv = String(nsCdTv.nhac_danh_gia_tv == null ? '' : nsCdTv.nhac_danh_gia_tv).trim() === '' ? null : String(nsCdTv.nhac_danh_gia_tv).trim();
    du.tieu_chi_tv = nsCdTv.tieu_chi_tv || '';
    busy(true);
    try { var moi = await api('vagabond.onboard.cai_dat_luu', { du_lieu: JSON.stringify(du) }); busy(false); toast('Đã lưu cài đặt nhân sự.', 3000); nsCdHs = null; nsCdTv = null; nsCdVe(moi); }
    catch (e2) { busy(false); toast(errMsg(e2), 5500); }
  };
  obGanBam(k, cdBam);
}
