/* ==================== v703 Cài đặt chấm công (bản vẽ Cài đặt nhân sự 2 tới 6) ====================

Anh Việt chốt 28/11/2026: mọi phần nhân sự tự cài được, chỉ Kế toán và giám đốc. Bảy nhóm:
Điểm làm, Ca làm việc, Loại nghỉ, Chấm công, Tính công, Yêu cầu và duyệt, Bộ phận (người phụ
trách), Bảng công. Mặc định lấy giá trị iPOS của tiệm. Địa chỉ mạng chỉ hiện "Đã khai". Số 0
và ô để trống là hai giá trị khác nhau, ghi rõ dưới từng ô. Mỗi nhóm lưu riêng, có số phiên
bản (người khác vừa lưu thì báo mở lại). Máy chủ kiểm lại mọi ô (cham_cong.kiem_cai_dat). */

var cdcKq = null, cdcS = { nhom: '', sua: null, i: -1 }, cdcNguoi = null, cdcBp = null;
/* v706 (anh Việt 01/12/2026): bấm Back ở Ca làm việc bay về hẳn trang Nhân sự. Nhóm và từng mục
   nay là một nấc riêng trong chồng màn (go), nên Back lùi đúng một màn: mục, nhóm, tổng quan. */
function scrCdcNhom() { if (!cdcKq) return scrCdCc(); if (cdcS.sua) delete cdcS.sua._mot; cdcVeNhom(); }
function scrCdcMot() { if (!cdcKq || !cdcS.sua || !cdcS.sua._mot) return scrCdcNhom(); cdcVeMot(); }
var CDC_NHOM = [
  { k: 'diem', t: 'Điểm làm', p: 'Địa chỉ mạng công ty, vị trí, bán kính, phụ trách quầy', i: '📍' },
  { k: 'ca', t: 'Ca làm việc', p: 'Giờ ca, nghỉ giữa ca, được phép đi muộn, về sớm, hệ số công', i: '🕘' },
  { k: 'loai_nghi', t: 'Loại nghỉ', p: 'Phép năm, nghỉ không lương: số ngày mỗi năm, tối đa mỗi tháng', i: '🌙' },
  { k: 'cham', t: 'Chấm công', p: 'Cách kiểm, chụp ảnh, thiết bị, giờ cho phép chấm', i: '🕘' },
  { k: 'tinh', t: 'Tính công', p: 'Tính theo giờ ca hay giờ chấm, giờ quản lý sửa, ca nối tiếp, ca phát sinh', i: '🧮' },
  { k: 'yc', t: 'Yêu cầu và duyệt', p: 'Cho gửi, tối đa mỗi tháng, gửi trước, số cấp duyệt', i: '✅' },
  { k: 'bp', t: 'Bộ phận', p: 'Người phụ trách duyệt yêu cầu của bộ phận', i: '👥' },
  { k: 'bang', t: 'Bảng công', p: 'Hạn sửa giờ, ngày máy tự khoá kỳ và gửi tệp tính lương', i: '📋' }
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
  if (!coMoCaiDatNs()) { frame('Cài đặt chấm công', '<div class="emp"><div class="e1">🔒</div><div>Cài đặt chấm công chỉ mở cho Kế toán, giám đốc và người có vai Cài đặt nhân sự.</div></div>'); return; }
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
    '<input class="nt" data-cdco="' + k + '" ' + (kieu === 'time' ? 'type="time"' : (kieu === 'so' ? 'data-oso="1" inputmode="decimal"' : (kieu === 'thang' ? 'type="month"' : ''))) + ' value="' + h(gt == null ? '' : gt) + '" style="height:46px">' +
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

/* THUẦN: ngày lễ của một năm: có sẵn (kể cả ngày đã bỏ) và ngày tự thêm, theo thứ tự ngày. */
function cdcLeNam(san, them, bo, nam) {
  var goc = ((san || []).filter(function (x) { return +x.nam === +nam; })[0] || {}).ds || [], co = {};
  goc.forEach(function (x) { co[x.ngay] = 1; });
  return goc.map(function (x) { return { ngay: x.ngay, ten: x.ten, san: 1, bo: (bo || []).indexOf(x.ngay) >= 0 }; })
    .concat((them || []).filter(function (d) { return d.slice(0, 4) === String(nam) && !co[d]; }).map(function (d) { return { ngay: d, ten: 'Tiệm tự thêm', san: 0, bo: false }; }))
    .sort(function (a, b) { return a.ngay < b.ngay ? -1 : 1; });
}
var cdcNamLe = 0;
function cdcLe(st) {
  var san = cdcKq.le_san || [], nams = san.map(function (x) { return +x.nam; });
  (st.ngay_le || []).forEach(function (d) { var n = +d.slice(0, 4); if (nams.indexOf(n) < 0) nams.push(n); });
  nams.sort();
  if (nams.indexOf(cdcNamLe) < 0) cdcNamLe = san.length ? +san[0].nam : (nams[0] || 0);
  var du = san.filter(function (x) { return +x.nam === cdcNamLe; })[0];
  return '<div style="padding:10px 0;border-top:1px solid #f2f4f7"><div style="font-size:14px;font-weight:700">Ngày lễ, hệ số 3</div><div style="font-size:13px;color:var(--ui-text-2,#475467);margin:2px 0 8px">Điền sẵn theo thông báo của Nhà nước. Tiệm nghỉ Tết khác ngày thì bỏ ngày có sẵn rồi thêm ngày mới.</div>' +
    ccHang(nams.map(function (n) {
      return ccNutChip('data-cdcnamle="' + n + '"', n + ' · ' + cdcLeNam(san, st.ngay_le, st.bo_le, n).filter(function (x) { return !x.bo; }).length + ' ngày', null, n === cdcNamLe, '#0f2b46');
    }).join('')) +
    (du && !+du.du ? '<div style="font-size:13px;color:#93370d;margin:8px 0 0">Năm ' + cdcNamLe + ' chưa có Tết Nguyên đán, Giỗ Tổ và ngày thứ hai của Quốc khánh. Thêm khi có thông báo.</div>' : '') +
    cdcLeNam(san, st.ngay_le, st.bo_le, cdcNamLe).map(function (x) {
      var d = new Date(x.ngay + 'T00:00:00');
      return '<div style="display:flex;flex-direction:row;align-items:center;gap:10px;min-height:48px;border-bottom:1px solid #f2f4f7"><div style="flex:1;min-width:0' + (x.bo ? ';opacity:.6' : '') + '"><div style="font-size:14px;font-weight:700' + (x.bo ? ';text-decoration:line-through' : '') + '">' +
        ['CN', 'T2', 'T3', 'T4', 'T5', 'T6', 'T7'][d.getDay()] + ' ' + x.ngay.slice(8, 10) + '/' + x.ngay.slice(5, 7) + '</div><div style="font-size:13px;color:var(--ui-text-2,#475467)">' + h(x.ten) + (x.bo ? ', đã bỏ' : '') + '</div></div>' +
        '<button type="button" class="btn gh" data-cdcle="' + x.ngay + '" aria-label="' + (x.bo ? 'Dùng lại' : 'Bỏ') + ' ngày lễ ' + x.ngay.slice(8, 10) + '/' + x.ngay.slice(5, 7) + '" style="margin:0;width:auto;min-height:44px;padding:0 14px">' + (x.bo ? 'Dùng lại' : 'Bỏ') + '</button></div>';
    }).join('') + '<button type="button" class="btn gh" data-cdclethem="1" style="margin:10px 0 0;width:auto;min-height:44px;padding:0 14px">+ Thêm ngày lễ</button></div>';
}
/* Bỏ, dùng lại hay thêm một ngày lễ: ngày có sẵn ghi ở bo_le, ngày khác ghi ở ngay_le. */
function cdcDoiLe(st, ngay, them) {
  var san = (cdcKq.le_san || []).some(function (x) { return x.ds.some(function (y) { return y.ngay === ngay; }); });
  var k = san ? 'bo_le' : 'ngay_le', co = (st[k] || []).indexOf(ngay) >= 0, bo = san ? (them || co) : !them;
  /* Ngày tự thêm từ trước mà nay đã có sẵn thì gỡ luôn khỏi ngày tự thêm (Codex 943). */
  ['bo_le', 'ngay_le'].forEach(function (n) { st[n] = (st[n] || []).filter(function (d) { return d !== ngay; }); });
  if (!bo) st[k] = st[k].concat([ngay]).sort();
  cdcNamLe = +ngay.slice(0, 4);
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
    html = cdcGoiYHtml((cdcKq || {}).goi_y_diem) + ds('diem', 'điểm làm', function (x) { return [(x.ip || []).length ? 'Mạng: ' + (x.ten_wifi || x.ip.length + ' địa chỉ') : 'Mạng: chưa khai', x.vi_do != null ? 'Vị trí: ' + cdcToaDo(x) : 'Vị trí: chưa khai', 'bán kính ' + x.ban_kinh + ' m'].join(' · '); });
  } else if (s.nhom === 'ca') {
    html = ds('ca', 'ca', function (x) { return [x.vao + ' - ' + x.ra, x.nghi_giua ? 'nghỉ giữa ' + x.nghi_giua + ' phút' : '', 'cần ' + x.so_nguoi + ' người', 'hệ số ' + x.he_so].filter(Boolean).join(' · '); });
  } else if (s.nhom === 'loai_nghi') {
    html = ds('loai_nghi', 'loại nghỉ', function (x) { return [+x.co_luong ? 'Có lương' : 'Không lương', x.ngay_nam == null ? 'không giới hạn ngày' : x.ngay_nam + ' ngày/năm' + (x.cach_cong === 'thang' ? ', cộng dần mỗi tháng' : ''), x.toi_da_thang == null ? '' : 'tối đa ' + x.toi_da_thang + '/tháng'].filter(Boolean).join(' · '); });
  } else if (s.nhom === 'cham') {
    var kiem = Object.keys(cdcKq.ten_kiem || {}).map(function (k) { return ccNutChip('data-cdckiem="' + k + '"', cdcKq.ten_kiem[k], null, st.kiem === k, '#0f2b46'); }).join('');
    html = cdcThe('<div style="font-size:13px;font-weight:700;color:var(--ui-text-2,#667085);margin:12px 0 6px">CÁCH KIỂM KHI CHẤM CÔNG</div>' + ccHang(kiem) +
      '<div style="font-size:13px;color:var(--ui-text-2,#475467);margin:6px 0">' + h(cdcCauKiem(st)) + '</div>' +
      cdcBat('cham_diem_khac', 'Chấm ở điểm khác cùng công ty', st.cham_diem_khac, 'Bật: chấm bằng mạng của mọi điểm. Tắt: chỉ điểm được xếp lịch.') +
      cdcBat('ngoai_vi_tri_cho_duyet', 'Chấm ngoài vị trí thì chờ duyệt', st.ngoai_vi_tri_cho_duyet, 'Tắt: không cho chấm khi ở ngoài. Bật: vẫn ghi, quản lý xác nhận.') +
      cdcBat('chup_anh', 'Chụp ảnh khuôn mặt', st.chup_anh, 'Ai chưa đồng ý chụp ảnh thì chưa Vào ca, Ra ca được.') +
      cdcBat('chi_thiet_bi', 'Chỉ chấm trên thiết bị đã đăng ký', st.chi_thiet_bi, 'Máy đầu tiên tự đăng ký; đổi máy phải gửi quản lý duyệt.') +
      cdcO('giu_anh_thang', 'Giữ ảnh chấm công (tháng)', st.giu_anh_thang, 'Từ 1 tới 36. Quá hạn thì tự xoá ảnh.', 'so') +
      cdcO('vao_som_phut', 'Chấm vào sớm nhất trước giờ ca (phút)', st.vao_som_phut, 'Sớm hơn thì thành Ca phát sinh.', 'so') +
      cdcO('ra_muon_phut', 'Chấm ra muộn nhất sau giờ ca (phút)', st.ra_muon_phut, 'Quá giờ này chưa chấm ra là Quên chấm ra.', 'so') +
      '<div style="font-size:13px;font-weight:700;color:var(--ui-text-2,#667085);margin:16px 0 2px">NHẮC QUÊN CHẤM CÔNG</div>' +
      cdcBat('nhac_quen_cham', 'Nhắc quên chấm công qua Zalo', st.nhac_quen_cham, 'Bật: tới giờ ca chưa chấm vào, hoặc hết ca chưa chấm ra, thì nhắc vào nhóm Zalo đã tích tin Nhắc quên chấm công. Mỗi ca nhắc một lần cho mỗi đầu. Ai đã bật thông báo trên điện thoại thì lúc hết ca được nhắc riêng, nhóm không nêu tên nữa.') +
      cdcO('nhac_sau_phut', 'Chờ bao lâu rồi nhắc (phút)', st.nhac_sau_phut, 'Từ 5 tới 120. Tính từ giờ vào ca, và từ giờ hết ca.', 'so') +
      cdcBat('hoi_quen_ra', 'Quên Ra ca thì trừ phép hoặc không lương', st.hoi_quen_ra, 'Bật: ca quên Ra ca không có công, màn Chấm công hỏi người đó chọn trừ ngày phép hay nghỉ không lương, và không nhận đơn bổ sung giờ ra. Tắt: gửi bổ sung công để quản lý duyệt như trước.') +
      '<div style="font-size:13px;font-weight:700;color:var(--ui-text-2,#667085);margin:16px 0 2px">HỆ THỐNG TỰ DUYỆT ĐƠN</div>' +
      cdcBat('may_duyet_don', 'Tự duyệt tăng ca, đi muộn, về sớm', st.may_duyet_don, 'Bật: đơn đủ điều kiện thì duyệt ngay, tăng ca chỉ tính phần cả ngày làm thật quá 8 giờ, chưa đủ 8 giờ thì trả lại. Vượt các mức dưới đây thì về người phụ trách. Tắt: mọi đơn chờ người duyệt.') +
      cdcO('may_tc_ngay_gio', 'Tăng ca tự duyệt tối đa một ngày (giờ)', st.may_tc_ngay_gio, 'Từ 0 tới 4. Ghi 0 thì mọi đơn tăng ca đủ 8 giờ đều về người phụ trách.', 'so') +
      cdcO('may_ngay_gio', 'Làm tối đa một ngày để tự duyệt (giờ)', st.may_ngay_gio, 'Từ 8 tới 12, tính cả tăng ca.', 'so') +
      cdcO('may_tc_thang_gio', 'Tăng ca tự duyệt tối đa một tháng (giờ)', st.may_tc_thang_gio, 'Từ 0 tới 20. Trên 20 giờ do Kế toán duyệt.', 'so') +
      cdcO('may_muon_phut', 'Đi muộn, về sớm tự duyệt tối đa (phút)', st.may_muon_phut, 'Từ 0 tới 60. Đơn phải gửi trước giờ vào ca.', 'so') +
      cdcO('may_muon_lan', 'Đi muộn, về sớm tự duyệt mỗi tháng (lần)', st.may_muon_lan, 'Từ 0 tới 10, cộng chung hai loại.', 'so') +
      '<div style="font-size:13px;font-weight:700;color:var(--ui-text-2,#667085);margin:16px 0 2px">THÔNG BÁO TRÊN ĐIỆN THOẠI</div>' +
      cdcBat('khoa_app_thong_bao', 'Chưa bật thông báo thì khoá app', st.khoa_app_thong_bao, 'Bật: điện thoại của nhân viên chưa bật thông báo thì chỉ Vào ca, Ra ca được. Máy tính và máy không nhận được thông báo thì không khoá. Tắt: chỉ nhắc.'));
  } else if (s.nhom === 'tinh') {
    var tc = st.theo_ca || {};
    html = cdcThe('<div style="font-size:13px;font-weight:700;color:var(--ui-text-2,#667085);margin:12px 0 2px">TÍNH CÔNG THEO GIỜ CA THAY VÌ GIỜ CHẤM</div>' +
      '<div style="font-size:13px;color:var(--ui-text-2,#475467);margin-bottom:4px">Bật: không trừ phút đi muộn hoặc về sớm khỏi giờ công.</div>' +
      CDC_THEO_CA.map(function (x) {
        return cdcBat('theo_ca.' + x[0] + '_tt', x[1] + ' · Toàn thời gian', tc[x[0] + '_tt'], '') + cdcBat('theo_ca.' + x[0] + '_bt', x[1] + ' · Bán thời gian', tc[x[0] + '_bt'], '');
      }).join('')) +
      cdcThe(cdcBat('dung_gio_sua', 'Dùng giờ quản lý sửa để tính công', st.dung_gio_sua, 'Giống iPOS đang đặt.') +
        cdcBat('noi_tiep', 'Hai ca nối tiếp tự vào ca sau', st.noi_tiep, 'Chấm ra một lần cuối ca sau là đủ.') +
        cdcO('gio_chuan_phat_sinh', 'Số giờ một công Ca phát sinh', st.gio_chuan_phat_sinh, 'Từ 1 tới 12. Chấm khi chưa có lịch là Ca phát sinh, ghi nhận ngay. Cộng giờ cả tháng: chuẩn tháng là (số ngày của tháng trừ 4) nhân số giờ này, 8 giờ thì tháng 30 ngày 208 tiếng, 31 ngày 216. Thiếu trừ công theo tỉ lệ, dư không cộng.', 'so'));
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
    }).join('') + cdcThe('<div style="font-size:15px;font-weight:700;margin-top:12px">Khi hết phép</div>' +
      cdcBat('chan_het_phep', 'Hết phép năm thì không cho nộp đơn nghỉ', st.chan_het_phep, 'Bật: xin quá số ngày còn trong năm thì không gửi được. Tắt: vẫn gửi, người duyệt thấy số còn rồi quyết.') +
      cdcBat('chan_vuot_thang', 'Vượt mức tối đa mỗi tháng thì không cho nộp', st.chan_vuot_thang, 'Áp cho loại nghỉ có khai Tối đa mỗi tháng. Tắt: vẫn gửi, người duyệt quyết.')) +
      cdcThe('<div style="font-size:15px;font-weight:700;margin-top:12px">Đăng ký ca</div>' +
      cdcBat('dang_ky_ca', 'Cho nhân viên tự đăng ký ca', st.dang_ky_ca, 'Nhân viên chọn ca muốn làm ở Lịch làm việc; người phụ trách nhận vào lịch ở Xếp lịch.') +
      cdcO('dang_ky_truoc_ngay', 'Đăng ký trước ngày làm ít nhất (ngày)', st.dang_ky_truoc_ngay, '0: đăng ký được cả ca hôm nay.', 'so')) +
      cdcThe('<div style="font-size:15px;font-weight:700;margin-top:12px">Tăng ca</div>' +
      cdcBat('tang_ca', 'Cho nhân viên gửi tăng ca', st.tang_ca, 'Ra ca trễ từ 30 phút thì app hỏi có làm thêm không. Tới 20 giờ một tháng người phụ trách duyệt, trên 20 tới 40 giờ Kế toán duyệt, quá 40 giờ không gửi được.') +
      cdcLe(st) + '</div>');
  } else if (s.nhom === 'bp') {
    var bp = (cdcBp && cdcBp.bo_phan) || (cdcKq.ds_bo_phan || []).map(function (b) { return Object.assign({ dung: 1, so_nguoi: 0 }, b); });
    footer = '';
    html = '<div style="font-size:13px;color:var(--ui-text-2,#475467);margin:0 16px 8px;line-height:1.5">Chạm một bộ phận để đổi tên, chọn người phụ trách và người thuộc bộ phận. Kế toán, giám đốc luôn duyệt được mọi bộ phận.</div>' +
      '<div class="card" style="padding:0 16px">' + (bp.length ? bp.map(function (b, i) {
        var v = (st.bo_phan || {})[b.ma] || {}, pt = v.phu_trach || [];
        return '<div role="button" tabindex="0" data-phim="1" data-cdcbp="' + h(b.ma) + '" style="display:flex;flex-direction:row;align-items:center;gap:10px;min-height:60px;padding:10px 0;cursor:pointer;' + (i ? 'border-top:1px solid #f2f4f7;' : '') + '">' +
          '<div style="flex:1;min-width:0"><div style="font-size:15px;font-weight:700">' + h(b.ten) + '</div><div style="font-size:13px;color:var(--ui-text-2,#475467)">' +
          h(b.so_nguoi + ' người · ' + ((b.chuc_danh || []).length ? b.chuc_danh.length + ' chức danh · ' : '') + (pt.length ? 'Phụ trách: ' + pt.map(cdcTenNguoi).join(', ') : 'Phụ trách: chưa chọn')) + '</div></div>' +
          (+b.dung ? ccChip(pt.length ? 'Đủ' : 'Thiếu phụ trách', pt.length ? 'g' : 'r') : ccChip('Ngừng dùng', 'x')) + '</div>';
      }).join('') : '<div style="font-size:14px;color:var(--ui-text-2,#475467);padding:14px 0">Chưa có bộ phận nào.</div>') + '</div>' +
      '<button type="button" class="btn gh" data-cdcbpthem="1" style="margin:0 12px 12px;width:calc(100% - 24px);min-height:48px">+ Thêm bộ phận</button>';
  } else if (s.nhom === 'bang') {
    html = cdcThe(cdcO('sua_sau_tuan_ngay', 'Quản lý sửa công sau khi hết tuần (ngày)', st.sua_sau_tuan_ngay, '0: chỉ sửa trong tuần.', 'so') +
      cdcO('sua_sau_khoa_ngay', 'Sửa sau khi khoá kỳ (ngày)', st.sua_sau_khoa_ngay, '0: khoá kỳ là không sửa nữa.', 'so') +
      /* v794 (anh Việt chốt 11/12/2026): máy tự khoá kỳ tháng trước, rồi gửi tệp tính lương cho Phòng Nhân sự. */
      cdcO('ngay_khoa_ky', 'Máy tự khoá kỳ công tháng trước vào ngày', st.ngay_khoa_ky, 'Từ 1 tới 28. 0: tắt, Kế toán khoá tay. Còn dòng Cần sửa thì chưa khoá, báo nhóm Zalo nhân sự.', 'so') +
      cdcO('gui_luong_tu', 'Tự gửi tệp tính lương từ tháng', st.gui_luong_tu, 'Tháng trước mốc này (chạy thử song song iPOS) khoá được nhưng không gửi Phòng Nhân sự.', 'thang'));
  }
  var k = frame(n.t, html + '<div style="height:20px"></div>', footer ? { footer: footer } : undefined);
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
    var ips = x.ip || [], co = x.vi_do != null && x.vi_do !== '';
    html = cdcThe(cdcO('ten', 'Tên điểm làm', x.ten, '') + cdcO('dia_chi', 'Địa chỉ', x.dia_chi, '') +
      '<div style="padding:10px 0;border-top:1px solid #f2f4f7;display:flex;flex-direction:row;align-items:center;gap:10px"><div style="flex:1"><div style="font-size:14px;font-weight:700">Wifi công ty</div>' +
      '<div style="font-size:13px;color:var(--ui-text-2,#475467)">Bấm khi đang dùng Wifi của điểm này: hệ thống ghi địa chỉ mạng của Wifi đó.</div></div>' + ccChip(ips.length ? 'Đã khai ' + ips.length : 'Chưa khai', ips.length ? 'g' : 'r') + '</div>' +
      cdcO('ten_wifi', 'Tên Wifi', x.ten_wifi, 'Trình duyệt trên điện thoại không đọc được tên Wifi, ghi tên để dễ nhận. Ví dụ: Vagabond D1.') +
      (ips.length ? '<div style="display:flex;flex-direction:column;gap:6px;margin:6px 0 8px">' + ips.map(function (ip, i) {
        return '<div style="display:flex;flex-direction:row;align-items:center;gap:8px;min-height:44px;padding:0 4px 0 12px;border-radius:12px;background:#f2f4f7">' +
          '<span style="flex:1;font-size:14px;font-weight:700;font-variant-numeric:tabular-nums">' + h(ip) + '</span>' +
          (ip === (cdcKq || {}).ip_hien_tai ? ccChip('Máy này đang dùng', 'g') : '') +
          '<button type="button" data-cdcipbo="' + i + '" aria-label="Bỏ địa chỉ ' + h(ip) + '" style="min-width:44px;min-height:44px;border:0;background:none;font-size:18px;cursor:pointer">×</button></div>';
      }).join('') + '</div>' : '') +
      '<button type="button" class="btn gh" data-cdcip="1" style="min-height:48px">' + ((cdcKq || {}).ip_hien_tai ? 'Lấy mạng đang dùng: ' + h(cdcKq.ip_hien_tai) : 'Lấy địa chỉ mạng ở đây') + '</button>' +
      '<div style="padding:10px 0;margin-top:8px;border-top:1px solid #f2f4f7;display:flex;flex-direction:row;align-items:center;gap:10px"><div style="flex:1"><div style="font-size:14px;font-weight:700">Vị trí</div>' +
      '<div style="font-size:13px;color:var(--ui-text-2,#475467)">Bấm khi đang ở điểm này, hoặc dán tọa độ chép từ Google Maps.</div></div>' + ccChip(co ? 'Đã khai' : 'Chưa khai', co ? 'g' : 'r') + '</div>' +
      cdcO('toa_do', 'Tọa độ', co ? cdcToaDo(x) : '', 'Ví dụ: 10.776889, 106.700806. Trên Google Maps: giữ tay lên điểm, chép số hiện ra.') +
      (co ? '<iframe title="Bản đồ vị trí điểm làm" loading="lazy" src="https://maps.google.com/maps?q=' + encodeURIComponent(cdcToaDo(x)) + '&z=17&output=embed" style="width:100%;height:180px;border:0;border-radius:12px;margin:4px 0 8px"></iframe>' +
        '<a class="btn gh" href="https://www.google.com/maps/search/?api=1&query=' + encodeURIComponent(cdcToaDo(x)) + '" target="_blank" rel="noopener" style="display:flex;align-items:center;justify-content:center;min-height:48px;text-decoration:none;margin-bottom:8px">Mở trên Google Maps</a>' : '') +
      '<button type="button" class="btn gh" data-cdcvt="1" style="min-height:48px">Lấy vị trí ở đây</button>' +
      cdcO('ban_kinh', 'Bán kính cho phép chấm (m)', x.ban_kinh, 'Từ 20 tới 2000 m.', 'so') +
      [10, 15, 19].map(function (g) { return cdcO('can_' + g, 'Số người cần lúc ' + g + 'h', x['can_' + g], g === 10 ? 'Tính cả điểm, mọi bộ phận. Xếp lịch cả tuần báo đỏ khi thiếu. Để trống: chỉ đếm, không báo.' : '', 'so'); }).join('') +
      '<div style="padding:10px 0;border-top:1px solid #f2f4f7"><div style="font-size:14px;font-weight:700;margin-bottom:6px">Phụ trách quầy</div>' +
      '<button type="button" class="btn gh" data-cdcpt="1" style="min-height:48px">' + h(x.phu_trach ? cdcTenNguoi(x.phu_trach) : '+ Chọn người') + '</button>' +
      '<div style="font-size:13px;color:var(--ui-text-2,#475467);margin-top:4px">Người duyệt mặc định cho nhân viên của điểm. Không cộng thêm tiền.</div></div>' +
      cdcBat('hoat_dong', 'Đang hoạt động', x.hoat_dong, ''));
  } else if (s.nhom === 'ca') {
    var diem = (s.sua.diem || []).map(function (d) { return ccNutChip('data-cdccadiem="' + h(d.ma) + '"', d.ten, null, (x.diem || []).indexOf(d.ma) >= 0, '#0f2b46'); }).join('');
    html = cdcThe(cdcO('ten', 'Tên ca', x.ten, 'Ví dụ: Full Sáng') +
      '<div style="display:flex;flex-direction:row;gap:8px"><div style="flex:1">' + cdcO('vao', 'Giờ vào', x.vao, '', 'time') + '</div><div style="flex:1">' + cdcO('ra', 'Giờ ra', x.ra, '', 'time') + '</div></div>' +
      '<div data-cdcgioca="1" style="font-size:13px;line-height:1.5;margin:-2px 0 10px">' + cdcGioCaHtml(x.vao, x.ra) + '</div>' +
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
      '<div style="padding:10px 0;border-top:1px solid #f2f4f7"><div style="font-size:14px;font-weight:700;margin-bottom:6px">Cách cộng ngày phép</div>' +
      ccHang([['nam', 'Đủ cả năm'], ['thang', 'Cộng mỗi tháng']].map(function (a) { return ccNutChip('data-cdccong="' + a[0] + '"', a[1], null, (x.cach_cong || 'nam') === a[0], '#0f2b46'); }).join('')) +
      '<div style="font-size:13px;color:var(--ui-text-2,#475467);margin-top:4px;line-height:1.45">Cộng mỗi tháng: 12 ngày mỗi năm thì mỗi tháng làm được 1 ngày, dư thì cộng dồn. Đang thử việc chưa dùng được. Số còn lại ban đầu nhập ở Nhân sự, Số phép còn lại.</div></div>' +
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
  /* v720: giờ ca đọc lại thành câu ngay khi sửa (xem cdcGioCa). */
  var oG = k.querySelector('[data-cdcgioca]');
  if (oG) Array.prototype.forEach.call(k.querySelectorAll('[data-cdco="vao"], [data-cdco="ra"]'), function (o) {
    o.oninput = o.onchange = function () {
      var v = k.querySelector('[data-cdco="vao"]'), r = k.querySelector('[data-cdco="ra"]');
      oG.innerHTML = cdcGioCaHtml(v && v.value, r && r.value);
    };
  });
}

/* THUẦN. v720 (Codex #658, mục cấu hình 3): ô giờ lưu giờ 24 tiếng, nhưng iPhone để kiểu 12 tiếng hiện SA, CH;
   chọn "12:30 SA" là 00:30 nửa đêm, dễ nhầm với 12:30 trưa. Đọc lại giờ ca thành câu, và nhắc khi giờ rơi vào
   0 giờ hay ca kéo qua nửa đêm. Không đổi giờ đã lưu. Trả {chu, nhac}. */
function cdcGioCa(vao, ra) {
  var p = function (t) { var m = /^(\d{1,2}):(\d{2})$/.exec(String(t || '')); return m ? +m[1] * 60 + +m[2] : null; };
  var a = p(vao), b = p(ra);
  if (a == null || b == null || a === b) return { chu: '', nhac: '' };
  var dai = (b - a + 1440) % 1440, qua = b < a;
  var chu = 'Ca từ ' + vao + ' tới ' + ra + (qua ? ' hôm sau' : '') + ', dài ' + Math.floor(dai / 60) + ' giờ' + (dai % 60 ? ' ' + (dai % 60) + ' phút' : '') + '.';
  var nua = function (t) { return /^00:/.test(t); }, trua = function (t) { return '12' + String(t).slice(2); };
  var nhac = '';
  if (nua(vao) || nua(ra)) nhac = 'Giờ ' + (nua(vao) ? vao : ra) + ' là nửa đêm. Định ghi ' + trua(nua(vao) ? vao : ra) + ' trưa thì chọn 12 giờ CH (chiều), không phải SA.';
  else if (qua) nhac = 'Giờ ra trước giờ vào nên ca kéo qua nửa đêm. Không phải ca đêm thì kiểm lại SA, CH ở hai ô giờ.';
  return { chu: chu, nhac: nhac };
}
function cdcGioCaHtml(vao, ra) {
  var g = cdcGioCa(vao, ra);
  return (g.chu ? '<div style="color:var(--ui-text-2,#475467)">' + h(g.chu) + '</div>' : '') + (g.nhac ? '<div style="color:#b54708;font-weight:600">' + h(g.nhac) + '</div>' : '');
}

/* THUẦN (v876, Test chấm công 16/12/2026): thẻ gợi ý sửa điểm làm máy đọc ra từ lượt chấm 7 ngày
   (cham_cong.soat_diem): nhà mạng đổi địa chỉ mạng, hoặc ghim vị trí đặt lệch. Không hiện địa chỉ
   mạng hay toạ độ thô: người cài chỉ cần biết điểm nào, vì sao, và một nút sửa. */
function cdcGoiYHtml(ds) {
  if (!ds || !ds.length) return '';
  return '<div class="card" style="padding:4px 16px 12px;border:1px solid #fedf89">' +
    '<div style="font-size:13px;font-weight:700;color:#93370d;margin:10px 0 2px">MÁY THẤY CẦN SỬA</div>' +
    ds.map(function (g, i) {
      var mang = g.loai === 'mang_moi';
      var td = mang ? g.ten + ': mạng Wifi có vẻ đã đổi' : g.ten + ': ghim vị trí lệch khoảng ' + g.cach_m + ' m';
      var phu = mang ? g.so_luot + ' lượt của ' + g.so_nguoi + ' người đứng đúng vị trí mà mạng không có trong danh sách. Thêm thì giữ cả mạng cũ. Chỉ thêm khi Wifi tiệm vừa đổi hay khởi động lại: thêm nhầm mạng 4G là chấm được từ nơi khác.'
        : g.so_luot + ' lượt của ' + g.so_nguoi + ' người vào đúng Wifi của điểm mà định vị tụ ở một chỗ khác ghim.';
      return '<div style="padding:10px 0;' + (i ? 'border-top:1px solid #f2f4f7;' : '') + '">' +
        '<div style="display:flex;flex-direction:row;align-items:center;gap:8px"><div style="flex:1;min-width:0;font-size:15px;font-weight:700">' + h(td) + '</div>' + ccChip(mang ? 'Mạng đổi' : 'Ghim lệch', 'y') + '</div>' +
        '<div style="font-size:13px;color:var(--ui-text-2,#475467);margin:4px 0 8px;line-height:1.5">' + h(phu) + '</div>' +
        '<button type="button" class="btn" data-cdcgy="' + i + '" style="min-height:48px">' + (mang ? 'Thêm mạng này' : 'Dời ghim về chỗ này') + '</button></div>';
    }).join('') + '</div>';
}

/* THUẦN: v978 cách kiểm đang chọn nghĩa là gì. */
function cdcCauKiem(st) {
  var ngoai = +st.ngoai_vi_tri_cho_duyet ? 'chờ quản lý duyệt' : 'không chấm được';
  if (st.kiem === 'wifi') return 'Bắt buộc Wifi công ty: dùng 4G hay mạng khác thì ' + ngoai + ', dù đứng ở tiệm. Định vị vẫn ghi làm bằng chứng.';
  if (st.kiem === 'dinh_vi') return 'Chỉ xét định vị: đứng ngoài điểm làm thì ' + ngoai + '.';
  return 'Đúng một trong hai là chấm được: người dùng 4G mà đứng ở tiệm vẫn chấm được. Sai cả hai thì ' + ngoai + '.';
}

/* THUẦN: tọa độ gọn để hiện và để mở bản đồ. */
function cdcToaDo(x) { return (+x.vi_do).toFixed(6) + ', ' + (+x.kinh_do).toFixed(6); }
/* THUẦN: tọa độ người dán ("10.77, 106.70" hoặc "10.77 106.70"). Sai thì null. */
function cdcDocToaDo(chu) {
  var m = String(chu || '').trim().match(/^(-?\d{1,2}(?:\.\d+)?)\s*[,; ]\s*(-?\d{1,3}(?:\.\d+)?)$/);
  if (!m) return null;
  var a = +m[1], b = +m[2];
  if (!(a >= -90 && a <= 90 && b >= -180 && b <= 180)) return null;
  return { vi_do: Math.round(a * 1e6) / 1e6, kinh_do: Math.round(b * 1e6) / 1e6 };
}
function cdcDocMot(k) {
  var x = cdcS.sua._mot;
  Array.prototype.forEach.call(k.querySelectorAll('[data-cdco]'), function (o) {
    var ten = o.getAttribute('data-cdco');
    if (ten === 'toa_do') {
      var v = String(o.value || '').trim(), t = cdcDocToaDo(v);
      if (t) { x.vi_do = t.vi_do; x.kinh_do = t.kinh_do; x._toa_sai = 0; }
      else if (!v) { x.vi_do = null; x.kinh_do = null; x._toa_sai = 0; }
      else x._toa_sai = 1;
      return;
    }
    x[ten] = o.value;
  });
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
  if (nhom === 'diem') return { diem: st.diem.map(function (d) { var c = Object.assign({}, d); delete c.co_ip; delete c._lay_ip; delete c._toa_sai; return c; }) };
  if (nhom === 'ca' || nhom === 'loai_nghi') { var o = {}; o[nhom] = st[nhom]; return o; }
  if (nhom === 'cham') return { kiem: st.kiem, cham_diem_khac: st.cham_diem_khac, ngoai_vi_tri_cho_duyet: st.ngoai_vi_tri_cho_duyet, chup_anh: st.chup_anh, chi_thiet_bi: st.chi_thiet_bi, giu_anh_thang: st.giu_anh_thang, vao_som_phut: st.vao_som_phut, ra_muon_phut: st.ra_muon_phut, nhac_quen_cham: st.nhac_quen_cham, nhac_sau_phut: st.nhac_sau_phut, khoa_app_thong_bao: st.khoa_app_thong_bao, hoi_quen_ra: st.hoi_quen_ra, may_duyet_don: st.may_duyet_don, may_tc_ngay_gio: st.may_tc_ngay_gio, may_ngay_gio: st.may_ngay_gio, may_tc_thang_gio: st.may_tc_thang_gio, may_muon_phut: st.may_muon_phut, may_muon_lan: st.may_muon_lan };
  if (nhom === 'tinh') return { theo_ca: st.theo_ca, dung_gio_sua: st.dung_gio_sua, noi_tiep: st.noi_tiep, gio_chuan_phat_sinh: st.gio_chuan_phat_sinh };
  if (nhom === 'yc') return { yeu_cau: st.yeu_cau, dang_ky_ca: st.dang_ky_ca, dang_ky_truoc_ngay: st.dang_ky_truoc_ngay, chan_het_phep: st.chan_het_phep, chan_vuot_thang: st.chan_vuot_thang, tang_ca: st.tang_ca, ngay_le: st.ngay_le || [], bo_le: st.bo_le || [] };
  if (nhom === 'bp') return { bo_phan: st.bo_phan };
  return { sua_sau_tuan_ngay: st.sua_sau_tuan_ngay, sua_sau_khoa_ngay: st.sua_sau_khoa_ngay, ngay_khoa_ky: st.ngay_khoa_ky, gui_luong_tu: st.gui_luong_tu };
}

/* MỘT bước chuẩn bị cho mọi lối vào một nhóm (màn Cài đặt chấm công và ô Cài đặt nhân sự gom, v712 Codex #649):
   đặt nhóm, bỏ dòng đang sửa, và nạp dữ liệu riêng của nhóm Bộ phận (danh sách bộ phận, người chọn được). */
async function cdcMoNhom(nhom) {
  var s = cdcS;
  s.nhom = nhom; s.sua = null; s.i = -1;
  if (nhom === 'bp') {
    if (!cdcNguoi) { try { cdcNguoi = await api('vagabond.cham_cong.ds_nguoi', {}); } catch (er) { cdcNguoi = []; } }
    try { cdcBp = await api('vagabond.bo_phan_ns.ds', {}); } catch (er) { cdcBp = null; toast(errMsg(er), 5000); }
  }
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
  if ((t = e.target.closest('[data-cdcgy]'))) {
    var gy = ((cdcKq || {}).goi_y_diem || [])[+t.getAttribute('data-cdcgy')];
    if (!gy || t.disabled) return;
    t.disabled = true;
    try {
      cdcKq = await api('vagabond.cham_cong.ap_goi_y_diem', { ma: gy.ma, loai: gy.loai, ip: gy.ip || '', ban: cdcKq.ban });
      toast(gy.loai === 'mang_moi' ? 'Đã thêm mạng mới cho ' + gy.ten + '.' : 'Đã dời ghim ' + gy.ten + '.', 3000);
      s.sua = null;
      cdcVeNhom();
    } catch (er) { t.disabled = false; toast(errMsg(er), 6000); }
    return;
  }
  if ((t = e.target.closest('[data-cdcnhom]'))) {
    await cdcMoNhom(t.getAttribute('data-cdcnhom'));
    go(scrCdcNhom); return;
  }
  if ((t = e.target.closest('[data-cdcle]'))) { cdcDoc(k); cdcDoiLe(s.sua, t.getAttribute('data-cdcle')); cdcVeNhom(); return; }
  if ((t = e.target.closest('[data-cdcnamle]'))) { cdcDoc(k); cdcNamLe = +t.getAttribute('data-cdcnamle'); cdcVeNhom(); return; }
  if (e.target.closest('[data-cdclethem]')) {
    cdcDoc(k);
    var sua0 = s.sua, le = await hoiNgay('', 'Ngày lễ');
    if (le && s.sua === sua0) { cdcDoiLe(sua0, le, true); cdcVeNhom(); }
    return;
  }
  if (s.sua && s.sua._mot) {
    cdcDocMot(k);
    var x = s.sua._mot;
    if ((t = e.target.closest('[data-cdcap]'))) { x.ap_dung = t.getAttribute('data-cdcap'); cdcVeMot(); return; }
    if ((t = e.target.closest('[data-cdccong]'))) { x.cach_cong = t.getAttribute('data-cdccong'); cdcVeMot(); return; }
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
      if (!p) { toast('Chưa lấy được vị trí. Bật định vị cho trình duyệt rồi bấm lại, hoặc dán tọa độ từ Google Maps.', 5000); return; }
      x.vi_do = Math.round(p.vi_do * 1e6) / 1e6; x.kinh_do = Math.round(p.kinh_do * 1e6) / 1e6; x._toa_sai = 0;
      cdcVeMot(); toast('Đã lấy vị trí ' + cdcToaDo(x) + '. Bấm Xong mục này để lưu.', 4000); return;
    }
    if ((t = e.target.closest('[data-cdcipbo]'))) {
      var ipb = (x.ip || [])[+t.getAttribute('data-cdcipbo')];
      if (ipb && await hoiCo('Bỏ địa chỉ mạng ' + ipb + '?', 'Máy dùng Wifi này sẽ không còn khớp với ' + (x.ten || 'điểm này') + ' khi chấm công. Bấm Xong mục này để lưu.', 'Bỏ địa chỉ', true)) {
        x.ip = (x.ip || []).filter(function (v) { return v !== ipb; }); cdcVeMot();
      }
      return;
    }
    if (e.target.closest('[data-cdcip]')) {
      if (!String(x.ten || '').trim()) { toast('Ghi tên điểm làm trước.', 3000); return; }
      if (x._toa_sai) { toast('Tọa độ chưa đúng dạng. Ví dụ: 10.776889, 106.700806.', 4000); return; }
      if (!x.ma) x.ma = cdcMa(x.ten, s.sua.diem);
      var ds0 = s.sua.diem.slice(); if (s.i < 0) ds0.push(x); else ds0[s.i] = x;
      var gui = cdcGoiNhom(Object.assign({}, s.sua, { diem: ds0 }), 'diem');
      if (await cdcLuu(gui, x.ma)) {
        /* v706: ở lại màn điểm làm và hiện địa chỉ vừa lấy (trước đây về hẳn tổng quan, không thấy gì). */
        s.sua = JSON.parse(JSON.stringify(cdcKq.cd));
        s.i = s.sua.diem.map(function (z) { return z.ma; }).indexOf(x.ma);
        s.sua._mot = JSON.parse(JSON.stringify(s.sua.diem[s.i] || x));
        cdcVeMot();
        toast('Đã lưu mạng ' + (cdcKq.ip_hien_tai || '') + ' cho ' + x.ten + '.', 4000);
      }
      return;
    }
    if (e.target.closest('[data-cdcthoi]')) { back(); return; }
    if (e.target.closest('[data-cdcxong]')) {
      if (!String(x.ten || '').trim()) { toast('Ghi tên.', 3000); return; }
      if (x._toa_sai) { toast('Tọa độ chưa đúng dạng. Ví dụ: 10.776889, 106.700806.', 4000); return; }
      ['ban_kinh', 'nghi_giua', 'cho_muon', 'cho_som', 'so_nguoi', 'ngay_nam', 'toi_da_thang', 'can_10', 'can_15', 'can_19'].forEach(function (o) { if (x[o] === '') x[o] = null; });
      if (x.he_so != null) x.he_so = String(x.he_so).replace(',', '.');
      var ds = s.sua[s.nhom].slice();
      if (!x.ma) x.ma = cdcMa(x.ten, ds);
      if (s.i < 0) ds.push(x); else ds[s.i] = x;
      var gui2 = cdcGoiNhom(Object.assign({}, s.sua, (function () { var o2 = {}; o2[s.nhom] = ds; return o2; })()), s.nhom);
      if (await cdcLuu(gui2)) { s.sua = null; s.i = -1; back(); }
      return;
    }
    return;
  }
  if (s.nhom && s.sua) cdcDoc(k);
  if ((t = e.target.closest('[data-cdcmot]'))) { s.i = +t.getAttribute('data-cdcmot'); s.sua._mot = JSON.parse(JSON.stringify(s.sua[s.nhom][s.i])); go(scrCdcMot); return; }
  if (e.target.closest('[data-cdcthem]')) {
    s.i = -1;
    s.sua._mot = s.nhom === 'diem' ? { ten: '', dia_chi: '', ten_wifi: '', ip: [], ban_kinh: 100, hoat_dong: 1 } :
      (s.nhom === 'ca' ? { ten: '', vao: '06:00', ra: '14:30', nghi_giua: 0, cho_muon: 0, cho_som: 0, can_ra: 1, he_so: 1, so_nguoi: 1, diem: [], bo_phan: [], hoat_dong: 1 } :
        { ten: '', co_luong: 1, ngay_nam: null, toi_da_thang: null, ap_dung: 'tat_ca', hoat_dong: 1 });
    go(scrCdcMot); return;
  }
  if ((t = e.target.closest('[data-cdckiem]'))) { s.sua.kiem = t.getAttribute('data-cdckiem'); cdcVeNhom(); return; }
  if ((t = e.target.closest('[data-cdccap]'))) { var a = t.getAttribute('data-cdccap').split(':'); s.sua.yeu_cau[a[0]].cap = +a[1]; cdcVeNhom(); return; }
  if ((t = e.target.closest('[data-cdcbp]'))) { var ma = t.getAttribute('data-cdcbp'); go(function () { return scrCdcBp(ma); }); return; }
  if (e.target.closest('[data-cdcbpthem]')) { go(function () { return scrCdcBp(''); }); return; }
  if (e.target.closest('[data-cdcluu]')) {
    if (await cdcLuu(cdcGoiNhom(s.sua, s.nhom))) { s.sua = null; back(); }
  }
}

/* ---- một bộ phận: tên, người phụ trách, người thuộc bộ phận (v706), chức danh (v997) ----
   Người thuộc bộ phận đổi ở cả hồ sơ nhân viên và tài khoản app (bo_phan_ns.luu).
   Chức danh (chuc_danh_ns): cv là danh mục của bộ phận [{cu, ten}] (cu trống là vừa thêm), cvNg là chức danh
   từng người, cvGoc là chức danh lúc mở màn. Chức danh không cấp quyền; ô có quyền là Cấp quản lý. */
var cdcBpS = null;
function scrCdcBp(ma) {
  if (!cdcKq || !cdcBp) return scrCdcNhom();
  if (!cdcBpS || cdcBpS.ma !== ma) {
    QB.bp = null;
    var b = (cdcBp.bo_phan || []).filter(function (x) { return x.ma === ma; })[0] || { ma: '', ten: '', dung: 1 };
    var v = ((cdcKq.cd || {}).bo_phan || {})[ma] || {};
    cdcBpS = { ma: ma, ten: b.ten, dung: +b.dung ? 1 : 0, phu_trach: (v.phu_trach || []).slice(), toi_da: +v.toi_da || 1, cham_4g: +v.cham_4g ? 1 : 0, tu_lo: +v.tu_lo ? 1 : 0, gio_tuan: v.gio_tuan == null ? 48 : v.gio_tuan,
      tu_chay: +v.tu_chay ? 1 : 0, gui_thu: v.gui_thu == null ? 5 : +v.gui_thu, gui_gio: v.gui_gio || '09:00',
      can_ca: v.can_ca == null ? '' : v.can_ca, toi_da_ca: v.toi_da_ca == null ? '' : v.toi_da_ca, ca_can: (v.ca_can || []).slice(),
      nguoi: (cdcBp.nguoi || []).filter(function (n) { return ma && n.bo_phan === ma; }).map(function (n) { return n.k; }) };
    cdcBpNapCv(cdcBpS, b.chuc_danh);
  }
  cdcBpVe();
}
function cdcBpTen(k) { var n = ((cdcBp || {}).nguoi || []).filter(function (x) { return x.k === k; })[0]; return n || { k: k, ten: k, ten_bo_phan: '' }; }
/* Nạp danh mục chức danh và chức danh từng người theo số máy chủ vừa trả (lúc mở màn và sau khi lưu). */
function cdcBpNapCv(b, dsCv) {
  b.cvDau = (dsCv || []).slice();
  b.cv = b.cvDau.map(function (t) { return { cu: t, ten: t }; });
  b.cvNg = {}; b.cvGoc = {};
  b.nguoi.forEach(function (k) { cdcBpNhanCv(b, k); });
}
/* Đọc chức danh đang có của một người vào bản đang sửa: đúng chức danh máy chủ sẽ giữ khi không ai chọn gì. */
function cdcBpNhanCv(b, k) {
  var t = cdcBpTen(k).chuc_danh || '';
  b.cvGoc[k] = t;
  b.cvNg[k] = cdcBpCvTheo(b, k);
}
/* THUẦN: chức danh một người sẽ có nếu chỉ lưu danh mục mà không gửi gì cho người đó: đổi tên thì theo tên mới, bỏ thì
   trống; người vốn thuộc bộ phận mà chức danh chưa khai thì giữ nguyên (Codex #935); người từ bộ phận khác sang chỉ giữ
   khi danh mục có đúng tên đó. */
function cdcBpCvTheo(b, k) {
  var g = b.cvGoc[k] || '', cua = (b.cvDau || []).indexOf(g) >= 0;
  var c = b.cv.filter(function (x) { return cua ? x.cu === g : x.ten === g; })[0];
  if (!g || c) return c && g ? c.ten : '';
  return !cua && b.ma && cdcBpTen(k).bo_phan === b.ma ? g : '';
}
/* THUẦN: phần chức danh gửi máy chủ: danh mục và chức danh của những người vừa đổi (đang thuộc bộ phận). Gửi cả khi chọn
   lại đúng tên lúc mở màn mà tên đó vừa đổi sang tên khác (Codex #935). */
function cdcBpGoiCv(b) {
  var ng = {};
  b.nguoi.forEach(function (k) {
    var t = b.cvNg[k] || '';
    if (k.indexOf('E:') === 0 && (t !== (b.cvGoc[k] || '') || t !== cdcBpCvTheo(b, k))) ng[k] = t;
  });
  return { goc: b.cvDau || [], ds: b.cv.map(function (c) { return { cu: c.cu, ten: c.ten }; }), nguoi: ng };
}
/* THUẦN: lỗi của tên chức danh vừa gõ, i là vị trí đang đổi tên (-1 là thêm mới). */
function cdcBpLoiCv(b, ten, i) {
  if (!ten) return 'Ghi tên chức danh.';
  if (ten.length > 60) return 'Tên chức danh tối đa 60 ký tự.';
  var gon = function (x) { return String(x).normalize('NFD').replace(/[\u0300-\u036f]/g, '').replace(/đ/g, 'd').replace(/Đ/g, 'D').toLowerCase(); };
  return b.cv.some(function (c, j) { return j !== i && gon(c.ten) === gon(ten); }) ? 'Bộ phận đã có chức danh tên ' + ten + '.' : '';
}
function cdcBpVe() {
  var b = cdcBpS;
  var dsNguoi = b.nguoi.map(function (kk, i) {
    var n = cdcBpTen(kk);
    return '<div style="display:flex;flex-direction:row;align-items:center;gap:10px;min-height:56px;padding:6px 0;' + (i ? 'border-top:1px solid #f2f4f7;' : '') + '">' +
      '<div style="flex:1;min-width:0"><div style="font-size:15px;font-weight:700">' + h(n.ten) + '</div><div style="font-size:13px;color:var(--ui-text-2,#475467)">' +
      (n.loai === 'tk' ? 'Tài khoản app, chưa có hồ sơ nhân viên nên chưa chọn được chức danh' : (b.cv.length ? '' : h(b.cvNg[kk] || 'Nhân viên'))) + '</div>' +
      (n.loai !== 'tk' && b.cv.length ? '<button type="button" data-cdcbpcvn="' + i + '" aria-label="Chức danh của ' + h(n.ten) + '" style="margin:2px 0 0;min-height:44px;max-width:100%;padding:0 12px;border-radius:10px;' +
        (b.cvNg[kk] ? 'border:1.5px solid #99d5cf;background:#f0fdfa;color:#115e59;font-weight:700' : 'border:1.5px solid #fcd34d;background:#fffbeb;color:#92400e') +
        ';font-size:14px;text-align:left;cursor:pointer;overflow-wrap:anywhere">' + h(b.cvNg[kk] || 'Chưa chọn chức danh') + ' ›</button>' : '') + '</div>' +
      '<button type="button" data-cdcbpbo="' + i + '" aria-label="Bỏ ' + h(n.ten) + ' khỏi bộ phận" style="min-width:44px;min-height:44px;border:0;background:none;font-size:18px;cursor:pointer">×</button></div>';
  }).join('');
  var dsCv = b.cv.map(function (c, i) {
    var so = b.nguoi.filter(function (k) { return b.cvNg[k] === c.ten; }).length;
    return '<div style="display:flex;flex-direction:row;align-items:center;gap:8px;min-height:56px;' + (i ? 'border-top:1px solid #f2f4f7;' : '') + '">' +
      '<button type="button" data-cdcbpcvs="' + i + '" aria-label="Đổi tên chức danh ' + h(c.ten) + '" style="flex:1;min-width:0;min-height:48px;border:0;background:none;padding:0;text-align:left;cursor:pointer">' +
        '<span style="display:block;font-size:15px;font-weight:700;color:var(--ui-ink,#101828);overflow-wrap:anywhere">' + h(c.ten) + '</span>' +
        '<span style="display:block;font-size:13px;color:var(--ui-text-2,#475467)">Chạm để đổi tên</span></button>' +
      ccChip(so ? so + ' người' : 'Chưa có ai', so ? 'g' : 'x') +
      '<button type="button" data-cdcbpcvb="' + i + '" aria-label="Bỏ chức danh ' + h(c.ten) + '" style="min-width:44px;min-height:44px;border:0;background:none;font-size:18px;cursor:pointer">×</button></div>';
  }).join('');
  var theCv = '<div class="card" style="padding:4px 16px 12px"><div style="font-size:13px;font-weight:700;color:var(--ui-text-2,#667085);margin:10px 0 2px">CHỨC DANH TRONG BỘ PHẬN</div>' +
    (dsCv || '<div style="font-size:14px;color:var(--ui-text-2,#475467);padding:10px 0;line-height:1.5">Chưa có chức danh nào. Ví dụ bộ phận Marketing có Designer, Digital Marketer.</div>') +
    '<button type="button" class="btn gh" data-cdcbpcvt="1" style="margin:8px 0 0;min-height:48px">+ Thêm chức danh</button>' +
    '<div style="font-size:13px;color:var(--ui-text-2,#475467);margin-top:8px;line-height:1.5">Chức danh là việc của từng người, không kèm quyền nào. Quyền xếp lịch, duyệt đơn nằm ở Cấp quản lý.</div></div>';
  var html = cdcThe(cdcO('ten', 'Tên bộ phận', b.ten, b.ma ? 'Đổi tên thì mọi chỗ đang dùng bộ phận này đổi theo.' : 'Ví dụ: Pha chế.') +
      '<div style="padding:10px 0;border-top:1px solid #f2f4f7"><div style="font-size:14px;font-weight:700;margin-bottom:6px">Người phụ trách</div>' +
      '<button type="button" class="btn gh" data-cdcbppt="1" style="min-height:48px;text-align:left;padding:0 14px">' + h(b.phu_trach.length ? b.phu_trach.map(cdcTenNguoi).join(', ') : '+ Chọn người phụ trách') + '</button>' +
      '<div style="font-size:13px;color:var(--ui-text-2,#475467);margin-top:4px">Duyệt yêu cầu, xếp lịch và xem bảng chấm công của bộ phận.</div></div>' +
      (b.ma ? cdcBat('dung', 'Đang dùng', b.dung, 'Tắt khi bộ phận không còn ai. Bộ phận ngừng dùng không hiện ở các ô chọn.') : '')) + theCv +
    cdcThe(cdcBat('cham_4g', 'Chấm công bằng 4G', b.cham_4g, 'Dành cho nhân viên giao hàng. Bật: Ra ca bằng 4G ở đâu cũng được, Vào ca bằng 4G phải đang ở điểm làm; điện thoại phải gửi được định vị. Tắt: chỉ dùng Wifi tiệm.')) +
    cdcThe(cdcBat('tu_lo', 'Nhân viên tự lo lịch', b.tu_lo, 'Bật: ca còn thiếu người thì nhân viên bấm Nhận ca là vào lịch, bận thì Nhường ca cho đồng nghiệp hôm đó không có ca. Không ai phải duyệt. Tắt: đăng ký rồi chờ người phụ trách nhận.') +
      (b.tu_lo ? cdcO('gio_tuan', 'Giờ chuẩn mỗi người một tuần', b.gio_tuan, 'Từ 1 tới 48. Lịch tự chạy không xếp quá số này. Nhân viên vẫn tự nhận thêm ca được.', 'so') +
        cdcBat('tu_chay', 'Lịch tự chạy mỗi tuần', b.tu_chay, 'Người toàn thời gian lặp lại lịch tuần trước, người chưa có ca được nhắc, tới giờ thì lịch tự gửi. Còn thiếu người mới báo người phụ trách.') + (b.tu_chay ? tlhGioGui(b) : '') : '')) +
    cdcBpSoNguoi(b) +
    '<div class="card" style="padding:4px 16px 8px"><div style="display:flex;flex-direction:row;align-items:center;margin:10px 0 2px"><div style="flex:1;font-size:13px;font-weight:700;color:var(--ui-text-2,#667085)">NGƯỜI THUỘC BỘ PHẬN</div>' +
      ccChip(b.nguoi.length + ' người', b.nguoi.length ? 'g' : 'x') + '</div>' +
      (dsNguoi || '<div style="font-size:14px;color:var(--ui-text-2,#475467);padding:10px 0">Chưa có ai.</div>') + '</div>' +
    '<button type="button" class="btn gh" data-cdcbpthemng="1" style="margin:0 12px 12px;width:calc(100% - 24px);min-height:48px">+ Thêm người vào bộ phận</button>' +
    '<div style="font-size:13px;color:var(--ui-text-2,#475467);margin:0 16px;line-height:1.5">Thêm một người vào đây là chuyển người đó khỏi bộ phận cũ, đổi cả ở hồ sơ nhân viên và tài khoản app (phiếu sản xuất người đó thấy theo bộ phận mới).</div>';
  html += b.ma ? qbKhung('qbBoPhan') : '';
  var k = frame(b.ma ? b.ten || 'Bộ phận' : 'Thêm bộ phận', html + '<div style="height:20px"></div>', {
    footer: '<div style="display:flex;flex-direction:row;gap:8px"><button type="button" class="btn gh" data-cdcbpthoi="1" style="flex:1;min-height:48px">Thôi</button>' +
      '<button type="button" class="btn" data-cdcbpluu="1" style="flex:2;min-height:48px">Lưu bộ phận</button></div>'
  });
  if (b.ma) qbBpGan(b.ma);
  k.onclick = cdcBpBam;
  var vf = k.parentNode && k.parentNode.querySelector('.vf');
  if (vf) vf.onclick = cdcBpBam;
}
/* v976: số người mỗi ca riêng của bộ phận. Ca khai chung cho cả cửa hàng (cần 5 người) thì một bộ phận 3 người
   lúc nào cũng bị báo thiếu; để trống thì vẫn dùng số khai ở ca như trước. */
/* Ca chọn được, kèm ca đã chọn mà nay ngừng dùng hoặc đã xoá: phải thấy thì mới bỏ chọn được (Codex #960). */
function cdcBpDsCa(b) {
  var het = (cdcKq.cd || {}).ca || [], ds = het.filter(function (c) { return +c.hoat_dong && (!(c.bo_phan || []).length || c.bo_phan.indexOf(b.ma) >= 0); });
  return ds.concat(b.ca_can.filter(function (m) { return !ds.some(function (c) { return c.ma === m; }); }).map(function (m) {
    var c = het.filter(function (x) { return x.ma === m; })[0];
    return c ? { ma: m, ten: c.ten, phu: 'Không còn dùng cho bộ phận này' } : { ma: m, ten: 'Ca đã xoá', phu: 'Bỏ chọn ca này' };
  }));
}
function cdcBpSoNguoi(b) {
  /* Anh Việt 22/12/2026: tên ca nối liền trong một nút nhìn dính chùm. Mỗi ca một dòng, bỏ từng ca được. */
  var ds = cdcBpDsCa(b).filter(function (c) { return b.ca_can.indexOf(c.ma) >= 0; });
  var dong = ds.slice(0, 5).map(function (c, i) {
    return '<div style="display:flex;flex-direction:row;align-items:center;gap:10px;min-height:56px;padding:6px 0;' + (i ? 'border-top:1px solid #f2f4f7;' : '') + '"><div style="flex:1;min-width:0"><div style="font-size:15px;font-weight:700">' + h(cdcCaGon(c.ten)) + '</div>' +
      '<div style="font-size:13px;color:var(--ui-text-2,#475467)">' + h(c.phu || c.vao + ' - ' + c.ra) + '</div></div>' +
      '<button type="button" data-cdcbpcabo="' + h(c.ma) + '" aria-label="Bỏ ' + h(c.ten) + '" style="min-width:44px;min-height:44px;border:0;background:none;font-size:18px;cursor:pointer">×</button></div>';
  }).join('') || '<div style="font-size:14px;color:var(--ui-text-2,#475467);padding:8px 0">Mọi ca của bộ phận.</div>';
  if (ds.length > 5) dong += '<div style="font-size:13px;color:var(--ui-text-2,#475467);padding:8px 0">và ' + (ds.length - 5) + ' ca nữa, bấm Chọn ca để xem.</div>';
  return cdcThe('<div style="font-size:15px;font-weight:700;margin-top:12px">Số người mỗi ca của bộ phận</div>' +
    '<div style="font-size:13px;color:var(--ui-text-2,#475467);margin:4px 0 8px;line-height:1.5">Để trống thì dùng số người cần đã khai ở ca, là số chung cho mọi bộ phận.</div>' +
    cdcO('can_ca', 'Cần ít nhất', b.can_ca, 'Dưới số này thì báo thiếu. 0 là không báo.', 'so') +
    cdcO('toi_da_ca', 'Tối đa', b.toi_da_ca, 'Đủ số này thì không ai tự nhận thêm được. Để trống là bằng số cần.', 'so') +
    '<div style="padding:10px 0;border-top:1px solid #f2f4f7"><div style="display:flex;flex-direction:row;align-items:center"><div style="flex:1;font-size:14px;font-weight:700">Ca cần người</div>' + ccChip(ds.length ? ds.length + ' ca' : 'Mọi ca', ds.length ? 'g' : 'x') + '</div>' +
    '<div style="font-size:13px;color:var(--ui-text-2,#475467);margin:4px 0">Ca không chọn thì không báo thiếu, không tự lặp, nhân viên không tự nhận.</div>' + dong +
    '<button type="button" class="btn gh" data-cdcbpca="1" style="min-height:48px;margin-top:6px">+ Chọn ca</button></div>');
}
/* THUẦN: tên ca bỏ phần giờ trong ngoặc ở cuối, vì giờ đã có dòng riêng. */
function cdcCaGon(ten) { return String(ten || '').replace(/\s*\([^)]*\d[^)]*\)\s*$/, '') || String(ten || ''); }
/* THUẦN: lỗi của ba ô số người, rỗng là lưu được. */
function cdcBpLoiSo(b) {
  function sai(x) { return x !== '' && !(/^\d+$/.test(x) && +x <= 50); }
  var can = String(b.can_ca), nhieu = String(b.toi_da_ca);
  if (sai(can) || sai(nhieu)) return 'Số người mỗi ca từ 0 tới 50.';
  if (can === '' && (nhieu !== '' || b.ca_can.length)) return 'Ghi số Cần ít nhất, hoặc xoá số Tối đa và bỏ chọn ca.';
  return nhieu !== '' && +nhieu < +can ? 'Số tối đa không được ít hơn số cần.' : '';
}
var cdcBpDang = 0;
async function cdcBpBam(e) {
  var b = cdcBpS, t, k = document.querySelector('#vgbBody') || document;
  var o = k.querySelector('[data-cdco="ten"]'); if (o) b.ten = o.value;
  var og = k.querySelector('[data-cdco="gio_tuan"]'); if (og) b.gio_tuan = og.value;
  ['can_ca', 'toi_da_ca'].forEach(function (x) { var os = k.querySelector('[data-cdco="' + x + '"]'); if (os) b[x] = String(os.value).trim(); });
  var oh = k.querySelector('[data-cdco="gui_gio"]'); if (oh) b.gui_gio = oh.value;
  var ot = e.target.closest('[data-tlthu]'); if (ot) { b.gui_thu = +ot.getAttribute('data-tlthu'); cdcBpVe(); return; }
  var sw = e.target.closest('[data-cdcb]');
  if (sw) { b[sw.getAttribute('data-cdcb')] = sw.getAttribute('aria-checked') === 'true' ? 0 : 1; cdcBpVe(); return; }
  if ((t = e.target.closest('[data-cdcbpbo]'))) { b.nguoi.splice(+t.getAttribute('data-cdcbpbo'), 1); cdcBpVe(); return; }
  if (e.target.closest('[data-cdcbpcvt]') || (t = e.target.closest('[data-cdcbpcvs]'))) {
    var vt = t ? +t.getAttribute('data-cdcbpcvs') : -1, cuTen = t ? b.cv[vt].ten : '';
    var moi = await hoiChu(t ? 'Đổi tên chức danh' : 'Thêm chức danh', t ? 'Người đang giữ chức danh này đổi theo tên mới.' : 'Ví dụ: Designer, Barista, Thu ngân.', cuTen);
    if (moi == null) return;
    moi = String(moi).replace(/\s+/g, ' ').trim();
    var loi = cdcBpLoiCv(b, moi, vt);
    if (loi) { toast(loi, 4000); return; }
    if (vt < 0) b.cv.push({ cu: '', ten: moi });
    else {
      b.cv[vt].ten = moi;
      Object.keys(b.cvNg).forEach(function (x) { if (b.cvNg[x] === cuTen) b.cvNg[x] = moi; });
    }
    cdcBpVe(); return;
  }
  if ((t = e.target.closest('[data-cdcbpcvb]'))) {
    var iBo = +t.getAttribute('data-cdcbpcvb'), tBo = b.cv[iBo].ten;
    var giu = b.nguoi.filter(function (x) { return b.cvNg[x] === tBo; }).length;
    if (giu && !await hoiCo('Bỏ chức danh ' + tBo + '?', giu + ' người đang giữ chức danh này sẽ về Chưa chọn chức danh khi bấm Lưu bộ phận.', 'Bỏ chức danh')) return;
    b.cv.splice(iBo, 1);
    Object.keys(b.cvNg).forEach(function (x) { if (b.cvNg[x] === tBo) b.cvNg[x] = ''; });
    cdcBpVe(); return;
  }
  if ((t = e.target.closest('[data-cdcbpcvn]'))) {
    var kNg = b.nguoi[+t.getAttribute('data-cdcbpcvn')];
    var luaCv = b.cv.map(function (c) { return { value: c.ten, label: c.ten }; }).concat([{ value: '', label: 'Chưa chọn chức danh' }]);
    sheet('Chức danh của ' + cdcBpTen(kNg).ten, luaCv, b.cvNg[kNg] || '', function (it) { b.cvNg[kNg] = it.value; cdcBpVe(); }, luaCv.length > 8 ? 'tim' : false);
    return;
  }
  if ((t = e.target.closest('[data-cdcbpcabo]'))) { var maBo = t.getAttribute('data-cdcbpcabo'); b.ca_can = b.ca_can.filter(function (m) { return m !== maBo; }); cdcBpVe(); return; }
  if (e.target.closest('[data-cdcbpca]')) {
    var chonCa = await hoiChonNhieu('Ca cần người', 'Không chọn ca nào là mọi ca. Ca không chọn thì vẫn xếp tay được, nhưng không báo thiếu, không tự lặp và nhân viên không tự nhận.',
      cdcBpDsCa(b).map(function (c) { return { k: c.ma, nhan: cdcCaGon(c.ten), mo_ta: c.phu || c.vao + ' - ' + c.ra }; }), b.ca_can, 'Chọn', 'Dùng cho mọi ca');
    if (chonCa != null) { b.ca_can = chonCa; cdcBpVe(); }
    return;
  }
  if (e.target.closest('[data-cdcbppt]')) {
    var chon = await hoiChonNhieu('Người phụ trách', 'Chọn một hoặc vài người. Bấm Thôi để giữ như cũ.', (cdcNguoi || []).map(function (n) { return { k: n.ma, nhan: n.ten, mo_ta: n.ma }; }), b.phu_trach, 'Chọn');
    if (chon != null) { b.phu_trach = chon; cdcBpVe(); }
    return;
  }
  if (e.target.closest('[data-cdcbpthemng]')) {
    var co = {}; b.nguoi.forEach(function (x) { co[x] = 1; });
    var muc = ((cdcBp || {}).nguoi || []).filter(function (n) { return !co[n.k]; }).map(function (n) {
      return { k: n.k, nhan: n.ten, mo_ta: (n.ten_bo_phan ? 'Đang ở ' + n.ten_bo_phan : 'Chưa có bộ phận') + (n.loai === 'tk' ? ' · tài khoản app' : '') };
    });
    if (!muc.length) { toast('Không còn ai để thêm.', 3000); return; }
    var them = await hoiChonNhieu('Thêm người vào ' + (b.ten || 'bộ phận'), 'Người đang ở bộ phận khác sẽ chuyển sang bộ phận này khi bấm Lưu bộ phận.', muc, [], 'Thêm');
    if (them && them.length) { b.nguoi = b.nguoi.concat(them); them.forEach(function (x) { cdcBpNhanCv(b, x); }); cdcBpVe(); }
    return;
  }
  if (e.target.closest('[data-cdcbpthoi]')) { cdcBpS = null; back(); return; }
  if (!e.target.closest('[data-cdcbpluu]') || cdcBpDang) return;
  if (qbBpChuaLuu()) return;
  if (!String(b.ten || '').trim()) { toast('Ghi tên bộ phận.', 3000); return; }
  if (b.tu_lo && !(+b.gio_tuan >= 1 && +b.gio_tuan <= 48)) { toast('Giờ chuẩn mỗi tuần từ 1 tới 48.', 3500); return; }
  if (b.tu_lo && b.tu_chay && !(b.gui_gio >= '07:00' && b.gui_gio <= '21:00')) { toast('Giờ gửi lịch từ 07:00 tới 21:00.', 3500); return; }
  if (b.tu_lo && b.tu_chay && !b.phu_trach.length) { toast('Chọn người phụ trách trước, để có người nhận tin khi thiếu người.', 4000); return; }
  var loiSo = cdcBpLoiSo(b); if (loiSo) { toast(loiSo, 4000); return; }
  cdcBpDang = 1;
  try {
    var r = await api('vagabond.bo_phan_ns.luu', { ma: b.ma, ten: b.ten, nguoi: JSON.stringify(b.nguoi), dung: b.dung, chuc_danh: JSON.stringify(cdcBpGoiCv(b)) });
    cdcBp = r;
    /* v997: bộ phận đã lưu xong. Ghi nhận mã và danh mục vừa trả NGAY, trước mọi lời gọi sau có thể lỗi mạng,
       để bấm Lưu lại vẫn đúng bộ phận, đúng danh mục (Codex #935). */
    var maCu = b.ma;
    b.ma = r.ma;
    cdcBpNapCv(b, ((r.bo_phan || []).filter(function (x) { return x.ma === r.ma; })[0] || {}).chuc_danh);
    /* Codex #640: đổi tên thì máy chủ đã chuyển mã trong Cài đặt chấm công và tăng số phiên bản;
       đọc lại trước khi lưu người phụ trách để không bị báo "người khác vừa lưu" và không ghi lại mã cũ. */
    cdcKq = await api('vagabond.cham_cong.cai_dat_xem', {});
    var bpCd = JSON.parse(JSON.stringify((cdcKq.cd || {}).bo_phan || {}));
    if (maCu && r.ma !== maCu) delete bpCd[maCu];
    bpCd[r.ma] = { phu_trach: b.phu_trach, toi_da: Math.max(1, b.phu_trach.length, b.toi_da), cham_4g: b.cham_4g, tu_lo: b.tu_lo, gio_tuan: b.gio_tuan, tu_chay: b.tu_chay, gui_thu: b.gui_thu, gui_gio: b.gui_gio,
      can_ca: b.can_ca === '' ? null : +b.can_ca, toi_da_ca: b.can_ca === '' || b.toi_da_ca === '' ? null : +b.toi_da_ca, ca_can: b.ca_can };
    if (await cdcLuu({ bo_phan: bpCd })) {
      try { cdcKq = await api('vagabond.cham_cong.cai_dat_xem', {}); } catch (er) { }
      toast('Đã lưu ' + b.ten + (r.them || r.bo ? ': thêm ' + r.them + ', bỏ ' + r.bo + ' người.' : '.') + (+r.doi_chuc_danh ? ' Đổi chức danh ' + r.doi_chuc_danh + ' người.' : ''), 4000);
      cdcBpS = null; cdcS.sua = null; back();
    }
  } catch (er) { toast(errMsg(er), 6000); }
  finally { cdcBpDang = 0; }
}
