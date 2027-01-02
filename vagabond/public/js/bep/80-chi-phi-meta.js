/* v674 Chi phí quảng cáo Meta (anh Việt và chị Dung chốt 18/11/2026).
   Hai màn:
   1. Chi phí quảng cáo Meta (Marketing): số Meta ĐÃ TIÊU theo ngày cạnh doanh thu web.
      Số tham khảo, không phải số trừ thẻ; không gắn nhãn ROAS.
   2. Đối soát chi phí Meta (Kế toán): mỗi tháng ba con số tách riêng (Đã tiêu trên Meta,
      Đã trừ trên thẻ, Đã ghi sổ), giao dịch thẻ đã loại trùng, quyết định tay của kế toán,
      và MỘT bút toán nháp Nợ 6417 / Có 3411 (phí thẻ Shinhan vào 6427, phí thẻ Visa MB vào 331 ngân hàng) chờ ghi sổ.
   Máy chủ chốt mọi con số (QT-19). */
var QCM_P = 'vagabond.quang_cao_meta.';
var DSM_P = 'vagabond.chi_phi_meta.';
var QCM = { khoang: '30', tk: '', tt: '', luot: 0, tab: 'ngay', n: '14', loai: '', soGy: null };
var DSM = { tt: '', bt: '', so: '6', luot: 0 };
var QCM_QUYEN = ['System Manager', 'Marketing', 'Giám đốc', 'AP Giám đốc', 'Accounts Manager', 'Accounts User', 'AP Kiểm soát (FIN)', 'Vagabond Bao cao'];
function coQuyenQcMeta() { return QCM_QUYEN.some(function (v) { return hasRole(v); }); }
var QCM_TT = { 'Đã chốt': ['#ecfdf3', '#067647'], 'Meta còn điều chỉnh': ['#fffaeb', '#b54708'], 'Chưa đọc': ['#fef3f2', '#b42318'], 'Không chi': ['#f2f4f7', '#475467'] };
var QCM_TT_NHAN = { 'Đã chốt': 'Đã chốt', 'Meta còn điều chỉnh': 'Còn điều chỉnh', 'Chưa đọc': 'Chưa đọc', 'Không chi': 'Không chi' };
var DSM_TT = { 'Khớp': ['#ecfdf3', '#067647'], 'Lệch': ['#fffaeb', '#b54708'], 'Chưa có sao kê': ['#f2f4f7', '#475467'], 'Chưa đủ chứng từ': ['#fef3f2', '#b42318'] };
var DSM_TT_NHAN = { 'Khớp': 'Khớp', 'Lệch': 'Lệch', 'Chưa có sao kê': 'Chưa có sao kê', 'Chưa đủ chứng từ': 'Thiếu chứng từ' };
var DSM_GD = { 'Vào bút toán': ['#e6f8fb', '#05323C'], 'Đã ghi sổ': ['#ecfdf3', '#067647'], 'Đã có chứng từ khác': ['#f2f4f7', '#475467'],
  'Chờ kế toán chọn': ['#fef3f2', '#b42318'], 'Kế toán bỏ': ['#f2f4f7', '#475467'], 'Không thuộc Meta': ['#f2f4f7', '#475467'] };
var DSM_BT = { 'Chưa lập': ['#f2f4f7', '#475467'], 'Nháp chờ ghi sổ': ['#fffaeb', '#b54708'], 'Nháp đã sửa tay': ['#fef3f2', '#b42318'], 'Đã ghi sổ': ['#ecfdf3', '#067647'], 'Đã bỏ nháp': ['#f2f4f7', '#475467'] };

function qcmChipMau(bang, tt, nhan) {
  var m = bang[tt] || ['#f2f4f7', '#475467'];
  return '<span style="flex:0 0 auto;display:inline-flex;align-items:center;min-height:28px;padding:0 10px;border-radius:14px;background:' + m[0] + ';color:' + m[1] +
    ';font-size:13px;font-weight:700;white-space:nowrap">' + h(nhan || tt) + '</span>';
}
function qcmTien(bangTien) {
  var k = Object.keys(bangTien || {}).filter(function (t) { return bangTien[t]; });
  if (!k.length) return '0 đ';
  return k.map(function (t) { return t === 'VND' || !t ? money(bangTien[t]) + ' đ' : Number(bangTien[t]).toLocaleString('vi-VN', { minimumFractionDigits: 2, maximumFractionDigits: 2 }) + ' ' + h(t); }).join(' + ');
}
function qcmIso(d) { return d.getFullYear() + '-' + String(d.getMonth() + 1).padStart(2, '0') + '-' + String(d.getDate()).padStart(2, '0'); }
function qcmKhoang(k) {
  var hn = new Date(); var hq = new Date(hn.getTime() - 86400000);
  if (k === '7') return [qcmIso(new Date(hq.getTime() - 6 * 86400000)), qcmIso(hq)];
  if (k === 'thang') return [qcmIso(new Date(hn.getFullYear(), hn.getMonth(), 1)), qcmIso(hq)];
  if (k === 'thang_truoc') return [qcmIso(new Date(hn.getFullYear(), hn.getMonth() - 1, 1)), qcmIso(new Date(hn.getFullYear(), hn.getMonth(), 0))];
  return [qcmIso(new Date(hq.getTime() - 29 * 86400000)), qcmIso(hq)];
}

async function scrQcMeta() {
  if (qvChan('QCMETA', 'Marketing')) return;
  if (QCM.tab === 'the') return qmtScr();
  if (QCM.tab !== 'ngay') return qcmScrMoi();
  var tieuDe = 'Quảng cáo Meta';
  frame(tieuDe, qcmTabs() + '<div class="emp"><div class="e1">⏳</div><div>Đang đọc chi phí quảng cáo...</div></div>').onclick = qcmBamTab;
  var luot = QCM.luot = QCM.luot + 1, d;
  var kh = qcmKhoang(QCM.khoang);
  try { d = await api(QCM_P + 'tong_quan', { tu: kh[0], den: kh[1], tai_khoan: QCM.tk, trang_thai: QCM.tt }); }
  catch (e) { if (qvLoi(e, 'Quảng cáo Meta')) return;
    if (luot !== QCM.luot) return;
    var bl = frame(tieuDe, qcmTabs() + '<div class="emp"><div class="e1">⚠️</div><div>' + h(errMsg(e) || 'Không đọc được.') + '</div><button class="btn gh" id="qcmLai" style="margin-top:12px;min-height:48px">Thử lại</button></div>');
    bl.onclick = qcmBamTab;
    return;
  }
  if (luot !== QCM.luot) return;
  var ch = d.cau_hinh || {}, canh = [];
  if (!ch.bat) canh.push(['#f2f4f7', '#475467', 'Đọc chi phí Meta đang tắt. Quản trị hệ thống bật ở Cài đặt, mục Chi phí quảng cáo Meta.']);
  (ch.loi || []).forEach(function (x) { canh.push(['#fef3f2', '#b42318', x]); });
  (d.tai_khoan || []).forEach(function (t) { if (t.loi) canh.push(['#fef3f2', '#b42318', t.ten + ': ' + t.loi]); });
  if (ch.bat && !d.co_nhom_nhan) canh.push(['#fffaeb', '#b54708', 'Chưa có nhóm Zalo nhận tin "Đọc chi phí quảng cáo Meta bị dừng": lỗi chỉ hiện ở màn này.']);
  var dem = d.dem || {};
  var html = qcmTabs() + '<div class="card" style="padding:12px 14px"><div style="display:flex;gap:8px;text-align:center">' +
    '<div style="flex:1;min-width:0"><div style="font-size:13px;color:#667085">Meta đã tiêu</div><div style="font-size:16px;font-weight:800;word-break:break-word">' + qcmTien(d.tong_chi) + '</div></div>' +
    '<div style="flex:1;min-width:0"><div style="font-size:13px;color:#667085">Doanh thu web</div><div style="font-size:16px;font-weight:800">' + money(d.tong_doanh_thu_web) + ' đ</div></div></div>' +
    '<div style="font-size:13px;color:#667085;text-align:center;margin-top:6px">' + ngayNgan(d.tu) + ' tới ' + ngayNgan(d.den) + '. Số Meta báo đã tiêu là số tham khảo, chưa phải số trừ thẻ.</div></div>' +
    (canh.length ? canh.slice(0, 2).map(function (c) { return '<div style="background:' + c[0] + ';color:' + c[1] + ';border-radius:12px;padding:9px 12px;font-size:13.5px;margin:0 0 8px">' + h(c[2]) + '</div>'; }).join('') +
      (canh.length > 2 ? '<div style="font-size:13px;color:#667085;margin:-4px 2px 8px">và ' + (canh.length - 2) + ' nhắc nữa</div>' : '') : '') +
    '<div style="padding-bottom:9px">' + locGon([{ ten: 'Trạng thái', tap: QCM.tt, html: cp2HangChip([['', 'Tất cả'], ['Đã chốt', 'Đã chốt'], ['Meta còn điều chỉnh', 'Còn điều chỉnh'], ['Chưa đọc', 'Chưa đọc'], ['Không chi', 'Không chi']].map(function (x) {
      return cp2Chip('data-qcmtt', x[0], x[1], QCM.tt === x[0], dem[x[0]] || 0);
    }).join('')) },
    { ten: 'Tài khoản', html: cp2HangChip([['', 'Mọi tài khoản']].concat((d.tai_khoan || []).map(function (t) { return [t.ma, (t.ten || t.ma).slice(0, 14)]; })).map(function (x) {
      return cp2Chip('data-qcmtk', x[0], x[1], QCM.tk === x[0]);
    }).join('')) },
    { ten: 'Khoảng ngày', ngay: 1, html: cp2HangChip([['7', '7 ngày'], ['30', '30 ngày'], ['thang', 'Tháng này'], ['thang_truoc', 'Tháng trước']].map(function (x) {
      return cp2Chip('data-qcmkh', x[0], x[1], QCM.khoang === x[0]);
    }).join('')) }]) + '</div>' +
    ((d.rows || []).length ? '<div class="card" style="padding:4px 12px">' + d.rows.map(function (r) {
      var tl = (r.chi && r.chi.VND && r.doanh_thu_web) ? ' · Chi trên doanh thu web ' + Math.round(r.chi.VND * 100 / r.doanh_thu_web) + '%' : '';
      return '<button type="button" data-qcmngay="' + h(r.ngay) + '" style="display:flex;gap:10px;align-items:center;width:100%;min-height:60px;border:0;border-bottom:1px solid #f2f4f7;background:none;font:inherit;text-align:left;padding:8px 0">' +
        '<span style="flex:0 0 54px;font-size:15px;font-weight:800">' + h(r.ngay.slice(8, 10) + '/' + r.ngay.slice(5, 7)) + '</span>' +
        '<span style="flex:1;min-width:0"><span style="display:block;font-size:14.5px;font-weight:700">Meta ' + qcmTien(r.chi) + '</span>' +
        '<span style="display:block;font-size:13px;color:#667085">Web ' + money(r.doanh_thu_web) + ' đ' + tl + '</span></span>' +
        qcmChipMau(QCM_TT, r.trang_thai, QCM_TT_NHAN[r.trang_thai]) + '</button>';
    }).join('') + '</div>'
      : (QCM.tt ? '<div class="emp"><div class="e1">🔎</div><div>Không có ngày nào khớp bộ lọc.</div><button class="btn gh" id="qcmBo" style="margin-top:12px;min-height:48px">Bỏ lọc</button></div>'
        : '<div class="emp"><div class="e1">📭</div><div>Chưa có số chi quảng cáo. Giám đốc dán mã truy cập Meta và bật đọc ở Cài đặt, mục Chi phí quảng cáo Meta; sáng hôm sau số sẽ hiện.</div></div>'));
  var b = frame(tieuDe, html, { footer: d.duoc_doc_lai && ch.bat ? '<button class="btn gh" id="qcmDoc" style="margin:0;min-height:48px">Đọc lại từ Meta</button>' : '' });
  var bo = document.getElementById('qcmBo'); if (bo) bo.onclick = function () { QCM.tt = ''; scrQcMeta(); };
  var dl = document.getElementById('qcmDoc');
  if (dl) dl.onclick = async function () { dl.disabled = true; try { var r = await api(QCM_P + 'doc_lai_ngay', {}); toast(r.loi_nhan); } catch (e) { toast(errMsg(e)); } dl.disabled = false; };
  b.onclick = function (e) {
    var n;
    if ((n = e.target.closest('[data-qcmtab]'))) { QCM.tab = n.getAttribute('data-qcmtab'); return scrQcMeta(); }
    if ((n = e.target.closest('[data-qcmtt]'))) { QCM.tt = n.getAttribute('data-qcmtt'); return scrQcMeta(); }
    if ((n = e.target.closest('[data-qcmtk]'))) { QCM.tk = n.getAttribute('data-qcmtk'); return scrQcMeta(); }
    if ((n = e.target.closest('[data-qcmkh]'))) { QCM.khoang = n.getAttribute('data-qcmkh'); return scrQcMeta(); }
    if ((n = e.target.closest('[data-qcmngay]'))) return qcmNgay(n.getAttribute('data-qcmngay'));
  };
}

/* v762 Màn Quảng cáo Meta (anh Việt duyệt 09/12/2026, ảnh duyệt 1 tới 4, chọn B "Có nút Áp dụng").
   Bốn thẻ: Ngày (số đã tiêu theo ngày, như v674), Chiến dịch, Khung giờ, Gợi ý. Ba thẻ sau đọc Meta
   lúc mở màn qua vagabond.quang_cao_meta_gio.tong_hop (máy chủ giữ đệm 1 giờ, chốt mọi con số và
   xếp loại). Nút Áp dụng đổi ngân sách ngày thật trên Meta: máy chủ chặn 20%, 24 giờ, đọc lại. */
var QCG_P = 'vagabond.quang_cao_meta_gio.';
var QCG_LOAI = { tot: ['#ecfdf3', '#067647', 'Ra khách tốt'], theo: ['#fffaeb', '#b54708', 'Theo dõi'], ton: ['#fef3f2', '#b42318', 'Tốn tiền'], xam: ['#f2f4f7', '#475467', 'Nhận biết'] };
var QCG_TT = { 'Áp dụng': ['#ecfdf3', '#067647', 'Đã áp dụng'], 'Đã chỉnh': ['#ecfdf3', '#067647', 'Đã chỉnh'], 'Bỏ qua': ['#f2f4f7', '#475467', 'Đã bỏ qua'] };
/* Nhật ký Áp dụng chưa xong: Lỗi (ngân sách chưa đổi, cho bấm lại), Chưa khớp (có thể đã đổi, chờ 24 giờ). */
var QCG_KQ = { 'Lỗi': ['#fef3f2', '#b42318', 'Áp dụng lỗi', 'Meta chưa nhận ngân sách mới, ngân sách vẫn như cũ.'],
  'Chưa khớp': ['#fffaeb', '#b54708', 'Chưa xác minh', 'Đã gửi nhưng chưa đọc lại được số mới. Mở Ads Manager kiểm ngân sách; 24 giờ sau mới đổi tiếp được.'] };
function qcgChip(m) { return qcmChipMau({ x: m }, 'x', m[2]); }
function qcgTr(v) { return (Math.round((+v || 0) / 100000) / 10).toLocaleString('vi-VN') + ' tr'; }
function qcgK(v) { return Math.round((+v || 0) / 1000).toLocaleString('vi-VN') + 'k'; }
function qcmTabs() {
  var gy = QCM.soGy == null ? 'Gợi ý' : 'Gợi ý ' + QCM.soGy;
  /* v890: thêm thẻ Trừ thẻ (từng lần Meta trừ tiền thẻ, Marketing lập hồ sơ, kế toán duyệt). */
  return '<div style="display:grid;grid-template-columns:.85fr 1.3fr 1.2fr 1fr 1fr;gap:3px;padding:4px;border-radius:999px;background:rgba(18,22,25,.06);margin:0 0 10px">' +
    [['ngay', 'Ngày'], ['cd', 'Chiến dịch'], ['gio', 'Khung giờ'], ['gy', gy], ['the', 'Trừ thẻ']].map(function (x) {
      var on = QCM.tab === x[0];
      return '<button type="button" data-qcmtab="' + x[0] + '" aria-pressed="' + (on ? 'true' : 'false') + '" style="min-height:44px;border:0;border-radius:999px;font:inherit;font-size:13px;font-weight:' + (on ? 800 : 600) +
        ';background:' + (on ? '#fff' : 'transparent') + ';color:' + (on ? '#121619' : '#475467') + (on ? ';box-shadow:0 1px 4px rgba(18,22,25,.12)' : '') + ';padding:0 4px;white-space:nowrap">' + h(x[1]) + '</button>';
    }).join('') + '</div>';
}
/* Bấm thẻ khi màn còn đang tải hoặc báo lỗi: chuyển thẻ ngay, lượt tải cũ trả về muộn tự bỏ (QCM.luot). */
function qcmBamTab(ev) {
  var n = ev.target.closest('[data-qcmtab]');
  if (n) { QCM.tab = n.getAttribute('data-qcmtab'); return scrQcMeta(); }
  if (ev.target.closest('#qcmLai') || ev.target.closest('#qcgLai')) return scrQcMeta();
}
function qcgKhoang() {
  if (QCM.n !== 'thang') return { so_ngay: QCM.n };
  var hn = new Date(), hq = new Date(hn.getTime() - 86400000), dau = new Date(hn.getFullYear(), hn.getMonth(), 1);
  if (dau > hq) dau = new Date(hq.getFullYear(), hq.getMonth(), 1);
  return { tu: qcmIso(dau), den: qcmIso(hq) };
}
async function qcmScrMoi() {
  var tieuDe = 'Quảng cáo Meta';
  /* Tải lại do phản hồi muộn trong lúc đang gõ đề xuất tháng: không vẽ khung chờ đè lên ô. */
  var dangGo = function () { return vgbODangGo(document.getElementById('vgbBody')); };
  if (!dangGo()) frame(tieuDe, qcmTabs() + '<div class="emp"><div class="e1">⏳</div><div>Đang đọc số từ Meta...</div></div>').onclick = qcmBamTab;
  var luot = QCM.luot = QCM.luot + 1, d, b;
  try { d = await api(QCG_P + 'tong_hop', Object.assign({ tai_khoan: QCM.tk }, qcgKhoang())); }
  catch (e) { if (qvLoi(e, 'Quảng cáo Meta')) return;
    if (luot !== QCM.luot) return;
    if (dangGo()) return toast(errMsg(e) || 'Không đọc được số từ Meta.');
    b = frame(tieuDe, qcmTabs() + '<div class="emp"><div class="e1">⚠️</div><div>' + h(errMsg(e) || 'Không đọc được số từ Meta.') + '</div><button class="btn gh" id="qcgLai" style="margin-top:12px;min-height:48px">Thử lại</button></div>');
    b.onclick = qcmBamTab;
    return;
  }
  if (luot !== QCM.luot) return;
  QCM.soGy = (d.goi_y || []).length;
  var t = d.tong || {}, kq = d.chi_so === 'don' ? 'đơn' : 'tin';
  var html = '<div class="card" style="padding:10px 14px;display:flex;flex-direction:row;gap:10px;align-items:center;background:#ecfdf3"><div style="font-size:20px">🔗</div>' +
    '<div style="flex:1;font-size:13.5px;color:#067647;line-height:1.4"><b>Đã nối Meta bằng mã hệ thống</b>, không phải đăng nhập lại.' + (d.luc ? ' Số đọc lúc ' + h(d.luc.slice(11, 16)) + ' ' + ngayNgan(d.luc.slice(0, 10)) + '.' : '') + '</div></div>' +
    (d.loi || []).map(function (x) { return '<div style="background:#fef3f2;color:#b42318;border-radius:12px;padding:9px 12px;font-size:13.5px;margin:0 0 8px">' + h(x) + '</div>'; }).join('') +
    '<div class="card" style="padding:12px 14px"><div style="display:flex;gap:6px;text-align:center">' +
    [['Đã tiêu', qcgTr(t.tien)], ['Tin nhắn mới', (t.tin || 0).toLocaleString('vi-VN')], ['Đơn thật', (t.don || 0).toLocaleString('vi-VN')], ['Doanh thu', qcgTr(t.doanh_thu)]].map(function (x) {
      return '<div style="flex:1;min-width:0"><div style="font-size:13px;color:#667085;line-height:1.25">' + x[0] + '</div><div style="font-size:16px;font-weight:800">' + x[1] + '</div></div>';
    }).join('') + '</div><div style="font-size:13px;color:#667085;text-align:center;margin-top:6px">' + ngayNgan(d.tu) + ' tới ' + ngayNgan(d.den) +
    ' · Đơn thật là lượt mua Meta khớp được: đơn web, và đơn chat, đơn quầy khi đã bật Gửi đơn thật về Meta.</div></div>' +
    qcmTabs() +
    '<div style="padding-bottom:9px">' + locGon([{ ten: 'Tài khoản', html: cp2HangChip([['', 'Mọi tài khoản']].concat((d.tai_khoan || []).map(function (x) { return [x.ma, (x.ten || x.ma).slice(0, 14)]; })).map(function (x) {
      return cp2Chip('data-qcmtk', x[0], x[1], QCM.tk === x[0]);
    }).join('')) },
    { ten: 'Khoảng ngày', ngay: 1, html: cp2HangChip([['7', '7 ngày'], ['14', '14 ngày'], ['30', '30 ngày'], ['thang', 'Tháng này']].map(function (x) { return cp2Chip('data-qcgn', x[0], x[1], QCM.n === x[0]); }).join('')) }]) + '</div>';
  if (QCM.tab === 'cd') html += qcgTheCd(d, kq);
  else if (QCM.tab === 'gio') html += qcgTheGio(d);
  else html += qcgTheGy(d);
  b = frame(tieuDe, html);
  if (document.getElementById('qcgThang')) qcgThangTai();
  b.onclick = async function (ev) {
    var n;
    if ((n = ev.target.closest('[data-qcgdx]'))) return qcgThangBam(n);
    if ((n = ev.target.closest('[data-qcmtab]'))) { QCM.tab = n.getAttribute('data-qcmtab'); return scrQcMeta(); }
    if ((n = ev.target.closest('[data-qcmtk]'))) { QCM.tk = n.getAttribute('data-qcmtk'); return scrQcMeta(); }
    if ((n = ev.target.closest('[data-qcgn]'))) { QCM.n = n.getAttribute('data-qcgn'); return scrQcMeta(); }
    if ((n = ev.target.closest('[data-qcgloai]'))) { QCM.loai = n.getAttribute('data-qcgloai'); return scrQcMeta(); }
    if ((n = ev.target.closest('[data-qcgbo]'))) { QCM.loai = ''; return scrQcMeta(); }
    if ((n = ev.target.closest('[data-qcgdd]'))) return qcgDanhDau(n, d);
    if ((n = ev.target.closest('[data-qcgap]'))) return qcgApDung(n, d);
  };
}
function qcgTheCd(d, kq) {
  var ds = d.chien_dich || [], dem = { '': ds.length };
  ds.forEach(function (c) { dem[c.loai] = (dem[c.loai] || 0) + 1; });
  var hien = ds.filter(function (c) { return locKhop(QCM.loai, c.loai); });
  var chip = '<div style="padding-bottom:9px">' + locGon([{ ten: 'Đánh giá', tap: QCM.loai, html: cp2HangChip([['', 'Tất cả'], ['tot', 'Ra khách tốt'], ['theo', 'Theo dõi'], ['ton', 'Tốn tiền'], ['xam', 'Nhận biết']].map(function (x) {
    return cp2Chip('data-qcgloai', x[0], x[1], QCM.loai === x[0], dem[x[0]] || 0);
  }).join('')) }]) + '</div>';
  if (!ds.length) return chip + '<div class="emp"><div class="e1">📭</div><div>Khoảng ngày này không có chiến dịch nào tiêu tiền.</div></div>';
  if (!hien.length) return chip + '<div class="emp"><div class="e1">🔎</div><div>Không có chiến dịch nào khớp bộ lọc.</div><button class="btn gh" data-qcgbo="1" style="margin-top:12px;min-height:48px">Bỏ lọc</button></div>';
  return chip + '<div class="card" style="padding:4px 12px">' + hien.map(function (c) {
    var gia = c[d.chi_so] ? c.tien / c[d.chi_so] : 0;
    return '<div style="border-bottom:1px solid #f2f4f7;padding:10px 0;min-height:64px">' +
      '<div style="display:flex;gap:8px;align-items:center"><span style="flex:1;min-width:0;font-size:14.5px;font-weight:700;word-break:break-word">' + h(c.ten) + '</span>' + qcgChip(QCG_LOAI[c.loai] || QCG_LOAI.theo) + '</div>' +
      '<div style="font-size:13px;color:#667085;margin-top:2px">Tiêu ' + qcgTr(c.tien) + ' · ' + c.tin + ' tin · ' + c.bam.toLocaleString('vi-VN') + ' lượt bấm' + (c.dang_chay ? '' : ' · đã dừng') + '</div>' +
      '<div style="font-size:13.5px;margin-top:2px"><b>' + c.don + ' đơn, ' + qcgTr(c.doanh_thu) + '</b>' + (c[d.chi_so] ? ' · ' + qcgK(gia) + ' mỗi ' + kq : ' · chưa ra ' + kq) + '</div>' +
      '<div style="font-size:13px;color:#667085;margin-top:2px">' + (c.ngan_sach_ngay ? 'Ngân sách ngày ' + qcgK(c.ngan_sach_ngay) : 'Ngân sách đặt ở nhóm quảng cáo') + '</div></div>';
  }).join('') + '</div>';
}
function qcgTheGio(d) {
  /* Meta không trả lượt mua web (Pixel) khi chia theo giờ: khung giờ so theo giá mỗi tin nhắn,
     chỉ tính tiền của chiến dịch có ra tin. Giờ chỉ có chiến dịch khác thì xám, không coi là tốn. */
  var g = d.gio || [];
  function cong(k) { return g.reduce(function (a, x) { return a + (x[k] || 0); }, 0); }
  var tongTin = cong('tin'), tongTien = cong('tien'), tienTin = cong('tien_tin');
  if (!tongTien) return '<div class="emp"><div class="e1">📭</div><div>Khoảng ngày này Meta chưa tiêu đồng nào.</div></div>';
  var tb = tongTin ? tienTin / tongTin : 0, max = Math.max.apply(null, g.map(function (x) { return x.tien; })) || 1;
  function mau(x) {
    if (!x.tien || !x.tien_tin || !tongTin) return '#d0d5dd';
    if (!x.tin) return '#f04438';
    var c = x.tien_tin / x.tin; return c <= 0.8 * tb ? '#12b76a' : c >= 1.5 * tb ? '#f04438' : '#fdb022';
  }
  var cot = '<div class="card" style="padding:12px 14px"><div style="font-size:14.5px;font-weight:800;margin-bottom:2px">Tiền tiêu theo từng giờ</div>' +
    '<div style="font-size:13px;color:#667085;margin-bottom:8px">Cột càng cao càng tiêu nhiều. Màu theo giá mỗi tin nhắn so với mức chung ' + qcgK(tb) + '. Meta không trả số đơn web theo giờ nên khung giờ so theo tin nhắn.</div>' +
    '<div style="display:flex;align-items:flex-end;gap:2px;height:90px">' + g.map(function (x) {
      return '<span title="' + x.gio + 'h" style="flex:1;height:' + Math.max(4, Math.round(x.tien * 86 / max)) + 'px;background:' + mau(x) + ';border-radius:3px 3px 0 0"></span>';
    }).join('') + '</div>' +
    '<div style="display:flex;justify-content:space-between;font-size:13px;color:#667085;margin-top:4px"><span>0h</span><span>6h</span><span>12h</span><span>18h</span><span>23h</span></div>' +
    '<div style="display:flex;gap:12px;font-size:13px;margin-top:8px;flex-wrap:wrap">' + [['#12b76a', 'Rẻ hơn mức chung'], ['#fdb022', 'Gần mức chung'], ['#f04438', 'Đắt hoặc chưa ra tin'], ['#d0d5dd', 'Không có chiến dịch tin nhắn']].map(function (x) {
      return '<span><i style="display:inline-block;width:10px;height:10px;border-radius:2px;background:' + x[0] + '"></i> ' + x[1] + '</span>';
    }).join('') + '</div></div>';
  var dong = (d.khung || []).map(function (k) {
    return '<div style="display:flex;gap:10px;align-items:center;min-height:64px;border-bottom:1px solid #f2f4f7;padding:8px 0">' +
      '<span style="flex:0 0 76px;font-size:15px;font-weight:800">' + k.dau + 'h-' + k.cuoi + 'h</span>' +
      '<span style="flex:1;min-width:0"><span style="display:block;font-size:14.5px;font-weight:700">' + qcgTr(k.tien) + ' · ' + k.phan_tram + '% tiền</span>' +
      '<span style="display:block;font-size:13px;color:#667085">' + (k.tien_tin ? k.tin + ' tin' + (k.tin ? ', ' + qcgK(k.tien_tin / k.tin) + '/tin' : '') : 'Không có chiến dịch tin nhắn') + '</span></span>' +
      qcgChip(QCG_LOAI[k.loai] || QCG_LOAI.theo) + '</div>';
  }).join('');
  return cot + '<div class="card" style="padding:4px 12px">' + dong + '</div>' +
    '<div style="font-size:13px;color:#667085;margin:2px 4px 10px">Giờ theo múi giờ tài khoản quảng cáo, là giờ khách xem hoặc bấm quảng cáo, không phải giờ Sales lên đơn.</div>';
}
/* Đề xuất tháng (anh Việt chọn 02/01/2027): danh sách việc nhập tay cho cả tháng, nằm trên gợi ý máy.
   Khối tự tải và tự vẽ lại, không phải đọc lại số Meta khi bấm Đã chỉnh. QCD.chu giữ chữ đang gõ. */
var QCD = { thang: '', d: null, sua: 0, chu: '', luot: 0 };
function qcgTenThang(t) { return 'Tháng ' + (+t.slice(5)) + '/' + t.slice(0, 4); }
function qcgThangHtml(q) {
  var d = q.d, ds = d.viec || [], xong = ds.filter(function (v) { return v.trang_thai; }).length;
  var html = '<div style="display:flex;gap:8px;align-items:center;min-height:44px;margin:0 4px"><b style="flex:1;min-width:0;font-size:16px">Đề xuất tháng</b>' +
    (ds.length ? '<span style="font-size:13px;color:#667085">Đã xử lý ' + xong + '/' + ds.length + ' việc</span>' : '') + '</div>';
  if (q.sua) return html + '<div class="card" style="padding:12px 14px"><label for="qcgDxChu" style="font-size:14px;font-weight:700">' + h(qcgTenThang(d.thang)) + '</label>' +
    '<div style="font-size:13.5px;color:#667085;margin:4px 0 8px;line-height:1.45">Mỗi dòng một việc: việc cần làm, dấu |, rồi lý do. Đổi tên việc thì việc đó tính lại từ đầu.</div>' +
    '<textarea class="nt" id="qcgDxChu" rows="9" placeholder="Giảm ngân sách Bánh mẫu từ 200k còn 100k | Giá mỗi đơn cao gấp đôi mức chung" style="width:100%;box-sizing:border-box;font-size:15px;line-height:1.45">' + h(q.chu) + '</textarea>' +
    '<div style="display:flex;gap:8px;margin-top:10px"><button type="button" class="btn" data-qcgdx="luu" style="margin:0;flex:1;min-height:44px">Lưu</button>' +
    '<button type="button" class="btn gh" data-qcgdx="huy" style="margin:0;flex:1;min-height:44px">Huỷ</button></div></div>';
  html += '<div style="padding-bottom:9px">' + cp2HangChip((d.cac_thang || []).map(function (t) { return cp2Chip('data-qcgdx="thang" data-thang', t, qcgTenThang(t), t === d.thang); }).join('')) + '</div>';
  html += ds.length ? ds.map(function (v, i) {
    var tt = v.trang_thai, nut = '';
    if (tt) nut = '<div style="display:flex;gap:8px;align-items:center;margin-top:8px;min-height:44px">' + qcgChip(QCG_TT[tt.loai] || QCG_TT['Bỏ qua']) +
      '<span style="flex:1;font-size:13px;color:#667085">' + h(tt.luc.slice(11, 16) + ' ' + ngayNgan(tt.luc.slice(0, 10))) + '</span>' +
      (d.duoc_sua ? qcgThangNut(i, tt.loai === 'Đã chỉnh' ? 'Bỏ qua' : 'Đã chỉnh', 'Đổi thành ', 1) : '') + '</div>';
    else if (d.duoc_sua) nut = '<div style="display:flex;gap:8px;margin-top:10px">' + qcgThangNut(i, 'Đã chỉnh', '', 0) + qcgThangNut(i, 'Bỏ qua', '', 1) + '</div>';
    return '<div class="card" style="padding:12px 14px"><b style="font-size:15px;word-break:break-word">' + h(v.tieu_de) + '</b>' +
      (v.ly_do ? '<div style="font-size:13.5px;color:#475467;margin-top:6px;line-height:1.45;word-break:break-word">' + h(v.ly_do) + '</div>' : '') + nut + '</div>';
  }).join('') : '<div class="card" style="padding:14px;font-size:14px;color:#667085;text-align:center">' + h(qcgTenThang(d.thang)) + ' chưa có đề xuất.' + (d.duoc_sua ? '' : ' Giám đốc hoặc Marketing nhập tại đây.') + '</div>';
  if (d.duoc_sua) html += '<button type="button" class="btn gh" data-qcgdx="sua" style="margin:0 0 10px;width:100%;min-height:44px">' + (ds.length ? 'Sửa danh sách việc' : 'Nhập danh sách việc') + '</button>';
  return html;
}
function qcgThangNut(i, loai, truoc, phu) {
  return '<button type="button" class="btn' + (phu ? ' gh' : '') + '" data-qcgdx="dd" data-i="' + i + '" data-loai="' + loai + '" style="margin:0;' + (truoc ? 'width:auto;padding:0 12px;font-size:14px' : 'flex:1') + ';min-height:44px">' + truoc + loai + '</button>';
}
function qcgThangVe() {
  var o = document.getElementById('qcgThang'); if (!o || !QCD.d) return;
  vgbVeGiuO(o, qcgThangHtml(QCD)); /* phản hồi Đã chỉnh về muộn: ô đang gõ phải còn nguyên (Codex #1479) */
  var t = document.getElementById('qcgDxChu'); if (t) t.oninput = function () { QCD.chu = t.value; };
}
async function qcgThangTai() {
  /* Đang gõ dở mà đổi thẻ rồi quay lại: vẽ lại đúng chữ đang gõ, không tải đè. */
  if (QCD.sua && QCD.d) return qcgThangVe();
  var luot = QCD.luot = QCD.luot + 1, o = document.getElementById('qcgThang');
  try {
    var d = await api(QCG_P + 'de_xuat_thang', { thang: QCD.thang });
    if (luot !== QCD.luot) return;
    QCD.d = d; qcgThangVe();
  } catch (e) {
    if (luot !== QCD.luot || !o) return;
    o.innerHTML = '<div class="card" style="padding:14px;font-size:14px;text-align:center">Chưa đọc được đề xuất tháng. ' + h(errMsg(e)) + '<button type="button" class="btn gh" data-qcgdx="lai" style="margin:10px 0 0;min-height:44px">Thử lại</button></div>';
  }
}
async function qcgThangBam(n) {
  var viec = n.getAttribute('data-qcgdx'), d = QCD.d;
  if (viec === 'lai') return qcgThangTai();
  if (viec === 'thang') { QCD.thang = n.getAttribute('data-thang'); return qcgThangTai(); }
  if (viec === 'sua') { QCD.luot++; QCD.sua = 1; QCD.chu = d.noi_dung; return qcgThangVe(); }
  if (viec === 'huy') {
    if (QCD.chu !== d.noi_dung && !await xacNhan('Phần đang gõ chưa lưu sẽ mất.', 'Bỏ phần đang gõ?', 'Bỏ phần đang gõ')) return;
    QCD.sua = 0; return qcgThangTai();
  }
  if (viec === 'luu') {
    if (!QCD.chu.trim() && (d.viec || []).length && !await xacNhan('Xoá cả ' + d.viec.length + ' việc của ' + qcgTenThang(d.thang).toLowerCase() + '?', 'Danh sách đang trống', 'Xoá ' + d.viec.length + ' việc')) return;
    /* Khoá cả khối lúc lưu: gõ thêm hay bấm Huỷ giữa chừng sẽ mất chữ mà không ai biết. */
    var khoi = [].slice.call(document.querySelectorAll('#qcgThang button, #qcgThang textarea'));
    khoi.forEach(function (x) { x.disabled = true; });
    try { QCD.d = await api(QCG_P + 'luu_de_xuat_thang', { thang: d.thang, noi_dung: QCD.chu, luc_cu: d.luc }); QCD.sua = 0; toast('Đã lưu đề xuất ' + qcgTenThang(d.thang).toLowerCase() + '.'); return qcgThangVe(); }
    catch (e) { khoi.forEach(function (x) { x.disabled = false; }); return toast(errMsg(e)); }
  }
  var v = (d.viec || [])[+n.getAttribute('data-i')]; if (!v) return;
  n.disabled = true;
  try { await api(QCG_P + 'danh_dau', { ma_goi_y: v.ma, loai: n.getAttribute('data-loai'), tieu_de: v.tieu_de }); toast('Đã ghi lại.'); return qcgThangTai(); }
  catch (e2) { n.disabled = false; toast(errMsg(e2)); }
}
function qcgTheGy(d) {
  var ds = d.goi_y || [];
  /* Đang sửa danh sách thì bản vẽ cả màn có sẵn ô nhập, để frame() nhận ra và giữ ô đang gõ. */
  var dau = '<div id="qcgThang">' + (QCD.sua && QCD.d ? qcgThangHtml(QCD) : '<div class="card" style="padding:14px;font-size:14px;color:#667085;text-align:center">Đang đọc đề xuất tháng...</div>') + '</div>' +
    '<div style="display:flex;align-items:center;min-height:44px;margin:0 4px"><b style="font-size:16px">Gợi ý từ số liệu</b></div><div style="font-size:13.5px;color:#667085;margin:0 4px 8px">Máy đọc số của khoảng ngày đang chọn, đưa tối đa 3 gợi ý. Sáng thứ Hai gợi ý 14 ngày được gửi vào nhóm Zalo Marketing.' +
    (d.co_ma_sua ? ' Nút Áp dụng đổi ngân sách ngày trên Meta, mỗi lần tối đa 20%, mỗi chiến dịch một lần trong 24 giờ.' : ' Chưa có mã sửa ngân sách nên chưa có nút Áp dụng: Marketing chỉnh trong Ads Manager rồi bấm Đã chỉnh.') + '</div>';
  if (!ds.length) return dau + '<div class="emp"><div class="e1">✅</div><div>Chưa có gợi ý: các chiến dịch và khung giờ đang gần mức chung.</div></div>';
  return dau + ds.map(function (g, i) {
    var tt = g.trang_thai, nut = '', kq = tt && tt.loai === 'Áp dụng' ? QCG_KQ[tt.ket_qua] : null;
    if (tt) nut = '<div style="display:flex;gap:8px;align-items:center;margin-top:10px;flex-wrap:wrap">' + qcgChip(kq || QCG_TT[tt.loai] || QCG_TT['Bỏ qua']) +
      '<span style="font-size:13px;color:#667085">' + h(tt.luc.slice(11, 16) + ' ' + ngayNgan(tt.luc.slice(0, 10))) + '</span></div>' +
      (kq ? '<div style="font-size:13px;color:' + kq[1] + ';margin-top:4px">' + h(kq[3]) + '</div>' : '');
    /* Áp dụng lỗi: ngân sách chưa đổi, vẫn cho bấm lại hoặc bỏ qua. */
    var choBam = !tt || (kq && tt.ket_qua === 'Lỗi');
    if (choBam && g.hanh_dong && d.duoc_ap) nut += '<div style="display:flex;gap:8px;margin-top:10px"><button type="button" class="btn" data-qcgap="' + i + '" style="margin:0;flex:1;min-height:44px">Áp dụng</button>' +
      '<button type="button" class="btn gh" data-qcgdd="' + i + '" data-loai="Bỏ qua" style="margin:0;flex:1;min-height:44px">Bỏ qua</button></div>';
    else if (choBam && d.duoc_danh_dau) nut += '<div style="display:flex;gap:8px;margin-top:10px"><button type="button" class="btn" data-qcgdd="' + i + '" data-loai="Đã chỉnh" style="margin:0;flex:1;min-height:44px">Đã chỉnh</button>' +
      '<button type="button" class="btn gh" data-qcgdd="' + i + '" data-loai="Bỏ qua" style="margin:0;flex:1;min-height:44px">Bỏ qua</button></div>';
    return '<div class="card" style="padding:12px 14px"><div style="display:flex;gap:8px;align-items:center"><b style="flex:1;min-width:0;font-size:15px;word-break:break-word">' + h(g.tieu_de) + '</b>' + qcgChip(QCG_LOAI[g.loai] || QCG_LOAI.theo) + '</div>' +
      '<div style="font-size:13.5px;color:#475467;margin-top:6px;line-height:1.45">' + h(g.ly_do) + '</div>' + nut + '</div>';
  }).join('');
}
async function qcgDanhDau(n, d) {
  var g = (d.goi_y || [])[+n.getAttribute('data-qcgdd')]; if (!g) return;
  n.disabled = true;
  try { await api(QCG_P + 'danh_dau', { ma_goi_y: g.ma, loai: n.getAttribute('data-loai'), tieu_de: g.tieu_de }); toast('Đã ghi lại.'); return scrQcMeta(); }
  catch (e) { n.disabled = false; toast(errMsg(e)); }
}
async function qcgApDung(n, d) {
  var g = (d.goi_y || [])[+n.getAttribute('data-qcgap')], a = g && g.hanh_dong; if (!a) return;
  if (!await xacNhan('Đổi ngân sách ngày của chiến dịch ' + a.ten + ' từ ' + qcgK(a.cu) + ' thành ' + qcgK(a.moi) + '?\n\nMeta đổi ngay và chiến dịch học lại vài ngày. Mỗi chiến dịch chỉ đổi một lần trong 24 giờ. Hệ thống ghi lại người bấm.', 'Áp dụng ngân sách', 'Áp dụng')) return;
  n.disabled = true;
  try {
    var r = await api(QCG_P + 'ap_dung', { tai_khoan: a.tai_khoan || QCM.tk, chien_dich: a.chien_dich, cu: a.cu, moi: a.moi, ma_goi_y: g.ma });
    toast(r.loi_nhan); return scrQcMeta();
  } catch (e) { n.disabled = false; toast(errMsg(e)); }
}

async function qcmNgay(ngay) {
  var ds;
  try { ds = await api(QCM_P + 'chi_tiet_ngay', { ngay: ngay, tai_khoan: QCM.tk }); } catch (e) { return toast(errMsg(e)); }
  crmMoSheet('<div style="font-size:17px;font-weight:800">Ngày ' + ngayNgan(ngay) + '</div><div style="font-size:13.5px;color:#667085;margin-bottom:6px">' + ds.length + ' chiến dịch có chi</div>' +
    (ds.length ? ds.map(function (x) {
      var t = {}; t[x.tien_te || ''] = x.so_tien;
      return '<div style="display:flex;gap:8px;align-items:center;min-height:52px;border-top:1px solid #f2f4f7"><span style="flex:1;min-width:0;font-size:14.5px;font-weight:600">' + h(x.ten_chien_dich || x.chien_dich) +
        '<span style="display:block;font-size:13px;color:#667085;font-weight:500">' + h(x.ten_tai_khoan || x.tai_khoan) + '</span></span><b style="font-size:14.5px">' + qcmTien(t) + '</b></div>';
    }).join('') : '<div class="emp"><div class="e1">📭</div><div>Ngày này không có chiến dịch nào chi tiền.</div></div>'));
}

/* ------------------------------------------------------------ Đối soát (Kế toán) */

async function scrDsMeta() {
  var tieuDe = 'Đối soát chi phí Meta';
  frame(tieuDe, '<div class="emp"><div class="e1">⏳</div><div>Đang đối chiếu sao kê thẻ...</div></div>');
  var luot = DSM.luot = DSM.luot + 1, d;
  try { d = await api(DSM_P + 'ds_thang', { so_thang: DSM.so }); }
  catch (e) {
    if (luot !== DSM.luot) return;
    frame(tieuDe, '<div class="emp"><div class="e1">⚠️</div><div>' + h(errMsg(e) || 'Không đọc được.') + '</div><button class="btn gh" id="dsmLai" style="margin-top:12px;min-height:48px">Thử lại</button></div>');
    var l = document.getElementById('dsmLai'); if (l) l.onclick = function () { scrDsMeta(); };
    return;
  }
  if (luot !== DSM.luot) return;
  var rows = d.rows || [], demBt = { '': rows.length };
  rows.forEach(function (r) { demBt[r.but_toan] = (demBt[r.but_toan] || 0) + 1; });
  var hien = rows.filter(function (r) { return locKhop(DSM.tt, r.trang_thai) && locKhop(DSM.bt, r.but_toan); });
  var dem = d.dem || {};
  var html = (d.cho_duyet_sao_ke ? '<div style="background:#fffaeb;color:#b54708;border-radius:12px;padding:9px 12px;font-size:13.5px;margin-bottom:8px">' + d.cho_duyet_sao_ke +
      ' sao kê thẻ tải tay đang chờ giám đốc duyệt nên chưa tính vào đây.</div>' : '') +
    '<div style="padding-bottom:9px">' + locGon([{ ten: 'Trạng thái', tap: DSM.tt, html: cp2HangChip([['', 'Tất cả'], ['Khớp', 'Khớp'], ['Lệch', 'Lệch'], ['Chưa đủ chứng từ', 'Thiếu chứng từ'], ['Chưa có sao kê', 'Chưa có sao kê']].map(function (x) {
      return cp2Chip('data-dsmtt', x[0], x[1], DSM.tt === x[0], dem[x[0]] || 0);
    }).join('')) },
    { ten: 'Bút toán', tap: DSM.bt, html: cp2HangChip([['', 'Mọi bút toán'], ['Chưa lập', 'Chưa lập'], ['Nháp chờ ghi sổ', 'Nháp chờ ghi'], ['Đã ghi sổ', 'Đã ghi sổ']].map(function (x) {
      return cp2Chip('data-dsmbt', x[0], x[1], DSM.bt === x[0], demBt[x[0]] || 0);
    }).join('')) },
    { ten: 'Khoảng tháng', ngay: 1, html: cp2HangChip([['6', '6 tháng'], ['12', '12 tháng']].map(function (x) { return cp2Chip('data-dsmso', x[0], x[1], DSM.so === x[0]); }).join('')) }]) + '</div>' +
    (hien.length ? hien.map(function (r) {
      return '<button type="button" data-dsmky="' + h(r.ky) + '" class="card" style="display:block;width:100%;box-sizing:border-box;border:0;font:inherit;text-align:left;padding:12px 14px;min-height:64px">' +
        '<span style="display:flex;align-items:center;gap:8px"><b style="flex:1;font-size:16px">Tháng ' + h(r.ky.slice(5, 7) + '/' + r.ky.slice(0, 4)) + '</b>' + qcmChipMau(DSM_TT, r.trang_thai, DSM_TT_NHAN[r.trang_thai]) + '</span>' +
        '<span style="display:flex;gap:6px;margin-top:8px;text-align:center">' +
        [['Meta đã tiêu', qcmTien(r.da_tieu)], ['Đã trừ thẻ', money(r.da_tru) + ' đ'], ['Đã ghi sổ', money(r.da_ghi_so) + ' đ']].map(function (x) {
          return '<span style="flex:1;min-width:0;background:#f8fafc;border-radius:10px;padding:6px 2px"><span style="display:block;font-size:13px;color:#667085">' + x[0] + '</span><b style="font-size:14px;word-break:break-word">' + x[1] + '</b></span>';
        }).join('') + '</span>' +
        '<span style="display:block;font-size:13px;color:#667085;margin-top:6px">' + r.so_giao_dich + ' giao dịch · bút toán: ' + h(r.but_toan) + (r.so_cho ? ' · ' + r.so_cho + ' dòng chờ chọn' : '') +
        (r.thieu && r.thieu.length ? ' · thiếu sao kê' : (r.cho_ky_sau && r.cho_ky_sau.length ? ' · chờ sao kê kỳ sau' : '')) + '</span></button>';
    }).join('') : '<div class="emp"><div class="e1">🔎</div><div>Không có tháng nào khớp bộ lọc.</div><button class="btn gh" id="dsmBo" style="margin-top:12px;min-height:48px">Bỏ lọc</button></div>');
  var b = frame(tieuDe, html);
  var bo = document.getElementById('dsmBo'); if (bo) bo.onclick = function () { DSM.tt = ''; DSM.bt = ''; scrDsMeta(); };
  b.onclick = function (e) {
    var n;
    if ((n = e.target.closest('[data-dsmtt]'))) { DSM.tt = n.getAttribute('data-dsmtt'); return scrDsMeta(); }
    if ((n = e.target.closest('[data-dsmbt]'))) { DSM.bt = n.getAttribute('data-dsmbt'); return scrDsMeta(); }
    if ((n = e.target.closest('[data-dsmso]'))) { DSM.so = n.getAttribute('data-dsmso'); return scrDsMeta(); }
    if ((n = e.target.closest('[data-dsmky]'))) { var ky = n.getAttribute('data-dsmky'); return go(function () { return scrDsMetaThang(ky); }); }
  };
}

/* Đường tay cho giao dịch đã có trạng thái (Codex #590): bỏ vì đã ghi ở chứng từ khác, hoặc đưa lại. */
function dsmNutTay(g, duocLap) {
  var n = g.nut_tay;
  if (!n) return '';
  var lyDo = n.ly_do_bo ? '<div style="font-size:13px;color:#667085;margin-top:4px">Lý do bỏ: ' + h(n.ly_do_bo) + '</div>' : '';
  if (!duocLap) return lyDo;
  return lyDo + '<div style="margin-top:6px"><button type="button" class="btn gh" data-dsmq="' + h(n.khoa_quyet) + '" data-gt="' + h(n.gia_tri) + '"' +
    (n.ly_do ? ' data-lydo="1"' : '') + ' style="margin:0;min-height:44px;width:100%">' + h(n.nhan) + '</button></div>';
}
/* v947: một câu về sao kê thẻ Shinhan. Đỏ: thiếu ngày của chính tháng, phần thẻ Shinhan chưa lập được.
   Vàng: tháng đã đủ. Phần giải thích giao dịch ghi trễ nằm dưới nút, chạm mới mở (điều 17, Codex #928). */
function dsmBaoSaoKe(d) {
  var t = d.thieu || [], s = d.cho_ky_sau || [], coMb = !d.chan_lap && !!((d.but_toan || {}).dong || []).length;
  function khoi(nen, chu, cau) { return '<div style="background:' + nen + ';color:' + chu + ';border-radius:12px;padding:9px 12px;font-size:13.5px;margin-bottom:8px">' + cau + '</div>'; }
  if (t.length) return khoi('#fef3f2', '#b42318', 'Thiếu sao kê thẻ Shinhan ' + ngayNgan(t[0][0]) + (t[0][0] === t[0][1] ? '' : ' tới ' + ngayNgan(t[0][1])) +
    (t.length > 1 ? ' và ' + (t.length - 1) + ' khoảng nữa' : '') + (coMb ? '. Phần thẻ MB lập được trước.' : '.'));
  if (s.length) return khoi('#fffaeb', '#b54708', 'Sao kê thẻ Shinhan đã đủ tháng này.');
  return '';
}
function dsmGiaiThichKySau(d) {
  if ((d.thieu || []).length || !(d.cho_ky_sau || []).length) return '';
  return '<details style="margin-top:8px;font-size:13px;color:#667085"><summary style="min-height:44px;line-height:44px;cursor:pointer">Giao dịch ngân hàng ghi sang tháng sau</summary>' +
    '<div>Giao dịch cuối tháng mà ngân hàng ghi sang tháng sau nằm ở sao kê kỳ sau. Khi sao kê đó về và có giao dịch của tháng này, bấm Lập bút toán nháp để lập bút toán bổ sung cho đúng phần đó.</div></details>';
}
async function scrDsMetaThang(ky) {
  var tieuDe = 'Chi phí Meta tháng ' + ky.slice(5, 7) + '/' + ky.slice(0, 4);
  frame(tieuDe, '<div class="emp"><div class="e1">⏳</div></div>');
  var d;
  try { d = await api(DSM_P + 'chi_tiet_thang', { ky: ky }); }
  catch (e) { return frame(tieuDe, '<div class="emp"><div class="e1">⚠️</div><div>' + h(errMsg(e)) + '</div></div>'); }
  var bt = d.but_toan || {}, gd = d.giao_dich || [];
  var nut = '';
  if (d.duoc_lap && bt.trang_thai !== 'Nháp đã sửa tay' && !d.chan_lap && (bt.dong || []).length)
    nut += cp2NutChinh('dsmLap', bt.trang_thai === 'Nháp chờ ghi sổ' ? 'Cập nhật bản nháp' : 'Lập bút toán nháp', 'Hệ thống không tự ghi sổ. Kế toán kiểm rồi bấm Ghi sổ.');
  /* v947: nút theo đúng điều kiện lập của máy chủ (chan_lap), không theo chip tháng: tháng còn thiếu sao kê
     Shinhan vẫn lập được phần thẻ MB. Chưa lập được thì nói lý do thay vì ẩn nút không lời. */
  if (d.duoc_lap && d.chan_lap && !bt.nhap_cu && (bt.dong || []).length) nut += '<div style="font-size:13.5px;color:#b42318;margin-bottom:6px">' + h(d.chan_lap) + '</div>';
  if (bt.trang_thai === 'Nháp đã sửa tay') nut += '<div style="font-size:13.5px;color:#b42318;margin-bottom:6px">Bút toán nháp ' + h(bt.journal_entry) + ' đã được sửa tay nên hệ thống không ghi đè.</div>';
  if (bt.nhap_cu) nut += '<div style="font-size:13.5px;color:#b42318;margin-bottom:6px">Bản nháp ' + h(bt.journal_entry) + ' đã cũ so với số hiện tại: ' + h(bt.nhap_cu) + '. ' +
    (bt.trang_thai === 'Nháp đã sửa tay' ? 'Bỏ bản nháp rồi lập lại.' : 'Bấm Cập nhật bản nháp rồi mới ghi sổ.') + '</div>';
  if (d.duoc_ghi && !bt.nhap_cu && (bt.trang_thai === 'Nháp chờ ghi sổ' || bt.trang_thai === 'Nháp đã sửa tay')) nut += cp2NutPhu('dsmGhi', 'Ghi sổ bút toán ' + bt.journal_entry);
  if (d.duoc_lap && (bt.trang_thai === 'Nháp chờ ghi sổ' || bt.trang_thai === 'Nháp đã sửa tay')) nut += cp2NutPhu('dsmBoNhap', 'Bỏ bản nháp', 1);
  var html =
    '<div class="card" style="padding:12px 14px"><div style="display:flex;align-items:center;gap:8px"><b style="flex:1">Ba con số của tháng</b>' + qcmChipMau(DSM_TT, d.trang_thai, DSM_TT_NHAN[d.trang_thai]) + '</div>' +
    '<div style="display:flex;gap:6px;margin-top:8px;text-align:center">' + [['Meta đã tiêu', qcmTien(d.da_tieu)], ['Đã trừ thẻ', money(d.da_tru) + ' đ'], ['Đã ghi sổ', money(d.da_ghi_so) + ' đ']].map(function (x) {
      return '<div style="flex:1;min-width:0;background:#f8fafc;border-radius:10px;padding:6px 2px"><div style="font-size:13px;color:#667085">' + x[0] + '</div><b style="font-size:14.5px;word-break:break-word">' + x[1] + '</b></div>';
    }).join('') + '</div><div style="font-size:13px;color:#667085;margin-top:6px">Lệch giữa Meta đã tiêu và Đã trừ thẻ có thể do ngưỡng thanh toán, ngày trừ, hoàn tiền, tỷ giá; không tự là sai.</div></div>' +
    dsmBaoSaoKe(d) +
    (d.chung_tu_khac && d.chung_tu_khac.length ? '<div class="card" style="padding:10px 12px"><b style="font-size:14.5px">Chứng từ Meta có sẵn bằng đường khác</b>' +
      '<div style="font-size:13px;color:#667085">Hệ thống không sửa các chứng từ này. Xem từng tờ: giao dịch nào dưới đây đã được tờ đó ghi thì bấm Đã ghi ở chứng từ khác ở giao dịch đó; xong thì bấm Đã đối chiếu ở tờ này.</div>' +
      d.chung_tu_khac.map(function (c) {
        return '<div style="border-top:1px solid #f2f4f7;padding:8px 0;font-size:14px"><div style="display:flex;gap:8px;align-items:baseline"><b style="flex:1;min-width:0;word-break:break-all">' + h(c.name) + '</b><b>' + money(c.tien) + ' đ</b></div>' +
          '<div style="color:#667085;font-size:13px">' + ngayNgan(c.ngay) + ' · ' + h((c.mo || '').slice(0, 80)) + '</div>' +
          '<div style="margin-top:6px">' + (c.da_xem ? qcmChipMau(DSM_GD, 'Đã ghi sổ', 'Đã đối chiếu') : (d.duoc_lap ? '<button type="button" class="btn gh" data-dsmct="' + h(c.doctype + ':' + c.name) + '" style="margin:0;min-height:44px;width:100%">Đã đối chiếu</button>' : '')) + '</div></div>';
      }).join('') + '</div>' : '') +
    '<div style="font-size:15px;font-weight:800;margin:12px 2px 6px">Giao dịch thẻ của tháng (' + gd.length + ')</div>' +
    (gd.length ? '<div class="card" style="padding:4px 12px">' + gd.map(function (g) {
      var q = g.can_quyet;
      var nutQ = '';
      if (q && g.trang_thai === 'Chờ kế toán chọn' && d.duoc_lap) {
        if (q.loai === 'chon') nutQ = '<button type="button" class="btn gh" data-dsmq="' + h(q.khoa_quyet) + '" data-gt="vao" style="margin:0;min-height:44px;flex:1">Là phí Meta</button><button type="button" class="btn gh" data-dsmq="' + h(q.khoa_quyet) + '" data-gt="bo" data-lydo="1" style="margin:0;min-height:44px;flex:1">Không phải</button>';
        if (q.loai === 'trung') nutQ = '<button type="button" class="btn gh" data-dsmq="' + h(q.khoa_quyet) + '" data-gt="mot" data-lydo="1" style="margin:0;min-height:44px;flex:1">Một giao dịch</button><button type="button" class="btn gh" data-dsmq="' + h(q.khoa_quyet) + '" data-gt="hai" data-lydo="1" style="margin:0;min-height:44px;flex:1">Hai giao dịch</button>';
        if (q.loai === 'dem') { nutQ = ''; for (var i = q.it; i <= q.nhieu; i++) nutQ += '<button type="button" class="btn gh" data-dsmq="' + h(q.khoa_quyet) + '" data-gt="' + i + '" data-lydo="1" style="margin:0;min-height:44px;flex:1">' + i + ' giao dịch</button>'; }
      }
      return '<div style="border-bottom:1px solid #f2f4f7;padding:8px 0"><div style="display:flex;gap:8px;align-items:center;min-height:44px"><span style="flex:1;min-width:0">' +
        '<span style="display:block;font-size:14.5px;font-weight:700">' + h(g.dv) + '</span><span style="display:block;font-size:13px;color:#667085">Thẻ ' + h(g.the4) + ' · giao dịch ' + ngayNgan(g.ngay_gd) +
        ' · ngân hàng ghi ' + ngayNgan(g.ngay_bt) + (g.so_bang_chung > 1 ? ' · có ở ' + g.so_bang_chung + ' bản sao kê' : '') + '</span></span><b style="font-size:14.5px">' + money(g.tien) + ' đ</b></div>' +
        '<div style="display:flex;gap:6px;align-items:center;flex-wrap:wrap">' + qcmChipMau(DSM_GD, g.trang_thai) + (g.purchase_invoice ? '<span style="font-size:13px;color:#667085">' + h(g.purchase_invoice) + '</span>' : '') + '</div>' +
        (q && g.trang_thai === 'Chờ kế toán chọn' ? '<div style="font-size:13px;color:#b42318;margin-top:4px">' + h(q.mo) + '</div><div style="display:flex;gap:6px;margin-top:6px">' + nutQ + '</div>' : '') +
        dsmNutTay(g, d.duoc_lap) + '</div>';
    }).join('') + '</div>' : '<div class="emp"><div class="e1">📭</div><div>Tháng này chưa có giao dịch Meta nào trên sao kê thẻ.</div></div>') +
    '<div class="card" style="padding:10px 12px;margin-top:10px"><div style="display:flex;align-items:center;gap:8px"><b style="flex:1;font-size:14.5px">Bút toán của tháng</b>' + qcmChipMau(DSM_BT, bt.trang_thai) + '</div>' +
    ((bt.dong || []).length ? bt.dong.map(function (x) {
      return '<div style="display:flex;gap:8px;min-height:36px;align-items:center;border-top:1px solid #f2f4f7;font-size:14px"><span style="flex:1;min-width:0">' + (x.debit ? 'Nợ ' : 'Có ') + h(cp2BoDuoi(x.account)) + '</span><b>' + money(x.debit || x.credit) + ' đ</b></div>';
    }).join('') : '<div style="font-size:13.5px;color:#667085;margin-top:6px">Không còn giao dịch nào chờ vào bút toán.</div>') +
    (bt.journal_entry ? '<div style="font-size:13px;color:#667085;margin-top:6px">Bút toán đang nối: ' + h(bt.journal_entry) + '</div>' : '') +
    '<div style="font-size:13px;color:#667085;margin-top:6px">Muốn tự hạch toán: lập ở màn Bút toán (Hạch toán tay), ghi rõ FACEBK hoặc Meta ở diễn giải; hệ thống thấy chứng từ đó và dừng lại cho kế toán xem, không ghi trùng.</div>' +
    (nut ? '<div style="margin-top:12px">' + nut + '</div>' : '') + dsmGiaiThichKySau(d) + '</div>';
  var b = frame(tieuDe, html);
  b.onclick = async function (e) {
    var n = e.target.closest('[data-dsmq]'), ct = e.target.closest('[data-dsmct]'), id = (e.target.closest('button') || {}).id;
    try {
      if (n) {
        var ly = '';
        if (n.getAttribute('data-lydo')) {
          ly = await hoiChu('Ghi lý do', n.getAttribute('data-gt') === 'bo' ? 'Ghi chứng từ đã ghi giao dịch này hoặc vì sao bỏ (ví dụ: đã ghi ở hoá đơn mua, bút toán tay số ...).' : 'Ghi căn cứ để người sau còn đối chiếu (ví dụ: đối chiếu ảnh sao kê ngân hàng).', '', { nhieu_dong: 1, bat_buoc: 1, nut: 'Xác nhận' });
          if (!ly || !String(ly).trim()) return;
        }
        n.disabled = true;
        await api(DSM_P + 'quyet', { ky: ky, khoa_quyet: n.getAttribute('data-dsmq'), gia_tri: n.getAttribute('data-gt'), ly_do: String(ly || '').trim() });
        toast('Đã ghi quyết định.'); return scrDsMetaThang(ky);
      }
      if (ct) {
        var ly2 = await hoiChu('Xác nhận không trùng', 'Chứng từ ' + ct.getAttribute('data-dsmct').split(':')[1] + ' không ghi các giao dịch thẻ của bảng này?', '', { nhieu_dong: 1, bat_buoc: 1, nut: 'Xác nhận' });
        if (!ly2 || !String(ly2).trim()) return;
        await api(DSM_P + 'quyet', { ky: ky, khoa_quyet: 'ct:' + ct.getAttribute('data-dsmct'), gia_tri: 'da_xem', ly_do: String(ly2).trim() });
        toast('Đã ghi xác nhận.'); return scrDsMetaThang(ky);
      }
      if (id === 'dsmLap') { var r = await api(DSM_P + 'lap', { ky: ky }); toast((r.cap_nhat ? 'Đã cập nhật ' : 'Đã lập nháp ') + r.journal_entry); return scrDsMetaThang(ky); }
      if (id === 'dsmGhi') {
        if (!await xacNhan('Ghi sổ bút toán chi phí Meta tháng ' + ky.slice(5, 7) + '/' + ky.slice(0, 4) + '?\n\nSổ cái ghi Nợ 6417 (phí thẻ Visa MB ghi Nợ 331 ngân hàng, phí thẻ Shinhan ghi Nợ 6427), Có 3411 phần thẻ Shinhan, Có tài khoản MB phần thẻ Visa MB.', 'Ghi sổ', 'Ghi sổ')) return;
        await api(DSM_P + 'ghi_so', { ky: ky }); toast('Đã ghi sổ.'); return scrDsMetaThang(ky);
      }
      if (id === 'dsmBoNhap') {
        if (!await xacNhan('Bỏ bút toán nháp tháng này?\n\nBản nháp vẫn nằm trong hệ thống ở trạng thái đã bỏ.', 'Bỏ bản nháp', 'Bỏ')) return;
        await api(DSM_P + 'bo_nhap', { ky: ky }); toast('Đã bỏ bản nháp.'); return scrDsMetaThang(ky);
      }
    } catch (er) { if (n) n.disabled = false; toast(errMsg(er)); }
  };
}

/* v829 #760 M06a, v834 gộp ShopeeFood: Lãi và quảng cáo Food App (grab_lai.py), số theo ngày máy tự tính từ báo cáo của sàn
   đã đọc qua hộp thư đối soát, ghép hoá đơn bán và giá vốn thực tế ERP; đánh giá đợt
   quảng cáo gần nhất so với ngày cùng thứ. Chỉ xem, không nút nào ghi gì. */
var GL_QUYEN = ['Giám đốc', 'AP Giám đốc', 'Marketing', 'System Manager', 'Accounts Manager'];
function coQuyenGrabLai() { return GL_QUYEN.some(function (v) { return hasRole(v); }); }
var GL = { kenh: '', merchant: '', khoang: 30, tt: '' };
var GL_TEN = 'Lãi và quảng cáo Food App';
var GL_TT = [['Đủ dữ liệu', 'Đủ dữ liệu', 'g'], ['Chưa đủ dữ liệu', 'Chưa đủ', 'y'], ['Thiếu báo cáo', 'Thiếu báo cáo', 'r']];
var GL_KHOANG = [[7, '7 ngày'], [30, '30 ngày'], [45, '45 ngày']];
var glKq = null;
function glTien(n) { return n === null || n === undefined ? 'Chưa tính được' : money(n) + ' đ'; }
function glNgay(s) { var p = String(s || '').split('-'); return p.length === 3 ? p[2] + '/' + p[1] : s; }
/* Luật 17: lý do chỉ để đọc tối đa hai dòng; dài hơn thu về một dòng đếm số, bấm mới mở, mở ra cũng chỉ in vài mục đầu rồi "và N nữa". */
var GL_LY_DO_NGAN = 84, GL_LY_DO_XEM = 8;
function glLyDoHtml(ds, nhan) {
  ds = (ds || []).map(function (x) { return String(x === null || x === undefined ? '' : x).trim(); }).filter(Boolean);
  if (!ds.length) return '';
  if (ds.length === 1 && ds[0].length <= GL_LY_DO_NGAN) return '<div style="font-size:13px;color:#93370d;line-height:1.45">' + h(ds[0]) + '</div>';
  var xem = ds.slice(0, GL_LY_DO_XEM), con = ds.length - xem.length;
  return '<details data-glly="' + ds.length + '" style="font-size:13px;color:#93370d;line-height:1.45">' +
    '<summary style="min-height:44px;display:flex;align-items:center;cursor:pointer;font-weight:600">' + h(ds.length === 1 ? 'Xem lý do' : ds.length + ' ' + nhan + ', bấm để xem') + '</summary>' +
    '<ul style="margin:0 0 6px;padding-left:18px">' + xem.map(function (x) { return '<li>' + h(x) + '</li>'; }).join('') + '</ul>' +
    (con > 0 ? '<div>' + h('và ' + con + ' lý do nữa.') + '</div>' : '') + '</details>';
}
async function scrGrabLai() {
  if (qvChan('GRABLAI', 'Marketing')) return;
  /* #793 (nhánh gộp v846): người dùng rời màn hoặc đổi lọc khi đang đọc thì lời đáp cũ
     không vẽ đè màn mới; lần gọi mới nhất thắng (vgbManNay, 01-khung-app.js). */
  var conMan = vgbManNay(scrGrabLai);
  frame(GL_TEN, ccCho('Đang đọc số Food App...'));
  var kq;
  try { kq = await api('vagabond.grab_lai.lai_grab', { merchant: GL.merchant, khoang: GL.khoang, kenh: GL.kenh }); }
  catch (e) { if (!conMan()) return; if (qvLoi(e, 'Marketing')) return; var k0 = frame(GL_TEN, ccLoi(errMsg(e), 'data-glthu="1"')); k0.onclick = function (ev) { if (ev.target.closest('[data-glthu]')) go(scrGrabLai, true); }; return; }
  if (!conMan()) return;
  glKq = kq;
  GL.merchant = glKq.merchant || '';
  GL.kenh = glKq.kenh || '';
  if (glKq.co_qc) await glQcTai(); else glQc = null;
  if (!conMan()) return;
  glVe();
}
/* v830 #760 M06b: phương án quảng cáo GrabFood dạng nháp (grab_qc.py). Chỉ lập bản
   nháp có số bản và liệt kê lý do còn chặn tạo; không gọi Grab, không chạy quảng cáo. */
var glQc = null;
var GLQ = { mo: false, ngay: 3, dang: false, loi: '' }, GLQ_XEM = 8;
async function glQcTai() {
  /* Codex #813: chọn cửa hàng khác hay rời màn trong lúc chờ thì lời đáp cũ
     không ghi đè glQc. Trả true khi đã nhận, false khi lời đáp đã cũ. */
  var m = GL.merchant, con = vgbManNay(glQcTai), kq;
  if (!m) { glQc = null; return true; }
  try { kq = await api('vagabond.grab_qc.ds_nhap', { merchant: m }); }
  catch (e) { if (qvLoi(e, 'Marketing')) return; kq = { loi: errMsg(e) || 'Không đọc được phương án.' }; }
  if (!con() || GL.merchant !== m) return false;
  glQc = kq;
  return true;
}
function glQcDong(nhan, gt, dam) {
  return '<div style="display:flex;flex-direction:row;justify-content:space-between;gap:10px;min-height:28px;align-items:center;font-size:14px">' +
    '<span style="color:var(--ui-text-2,#475467)">' + h(nhan) + '</span><span style="font-weight:' + (dam ? 800 : 600) + ';color:var(--ui-ink,#101828);text-align:right">' + h(gt) + '</span></div>';
}
function glQcBanHtml(b) {
  var nd = b.noi_dung || {}, chan = b.chan || [];
  var s = '<div class="card" style="padding:12px 16px;display:flex;flex-direction:column;gap:6px">' +
    '<div style="display:flex;flex-direction:row;align-items:center;gap:8px;flex-wrap:wrap"><div style="flex:1;min-width:150px;font-size:15px;font-weight:700;color:var(--ui-ink,#101828)">' +
    h('Bản ' + b.phien_ban + ' · ' + glNgay(b.tu_ngay) + ' - ' + glNgay(b.den_ngay)) + '</div>' +
    ccChip(b.trang_thai === 'Nháp' ? 'Nháp' : 'Đã thay', b.trang_thai === 'Nháp' ? 'b' : 'x') +
    (chan.length ? ccChip('Còn chặn tạo: ' + chan.length, 'r') : ccChip('Đủ điều kiện', 'g')) + '</div>' +
    glQcDong('Ngân sách', money(b.ngan_sach_ngay) + ' đ x ' + b.so_ngay + ' ngày = ' + money(b.tong_ngan_sach) + ' đ', true) +
    glQcDong('Trần chi thật', money(b.tran_that) + ' đ') +
    glQcDong('Ngưỡng kiểm ngân sách', b.nguong_kiem === null || b.nguong_kiem === undefined ? 'Chưa đặt' : money(b.nguong_kiem) + ' đ') +
    glQcDong('Ngưỡng số dư tối thiểu', b.nguong_so_du === null || b.nguong_so_du === undefined ? 'Chưa đặt' : money(b.nguong_so_du) + ' đ') +
    glQcDong('Lãi mỗi đơn (28 ngày)', glTien(b.lai_moi_don)) +
    glQcDong('Hoà vốn khi tăng thêm', b.hoa_von_don ? b.hoa_von_don + ' đơn' : 'Chưa tính được', true);
  (nd.kich_ban || []).forEach(function (k) {
    s += '<div style="display:flex;flex-direction:column;gap:2px;padding:4px 0"><span style="font-size:14px;font-weight:700;color:var(--ui-ink,#101828)">' + h('Nếu tăng ' + k.tang_don + ' đơn') + '</span>' +
      '<span style="font-size:13px;color:var(--ui-text-2,#475467)">' + h('Grab tài trợ: ' + (k.lai_tai_tro === null || k.lai_tai_tro === undefined ? 'chưa biết' : money(k.lai_tai_tro) + ' đ') + ' · Tự trả: ' + money(k.lai_tu_tra) + ' đ') + '</span></div>';
  });
  var dc = nd.doi_chung || {};
  s += '<div style="font-size:13px;color:var(--ui-text-2,#475467);line-height:1.5">' + h('So với ngày cùng thứ: ' + (dc.truoc || []).map(glNgay).join(', ') + ' (trước) và ' + (dc.sau || []).map(glNgay).join(', ') + ' (sau).') + '</div>';
  s += '<div style="font-size:14px;font-weight:700;color:var(--ui-ink,#101828);margin-top:6px">Món đề xuất</div>';
  s += (nd.mon || []).length ? (nd.mon || []).map(function (m) {
    return '<div class="li" style="padding:8px 0;cursor:default;min-height:52px">' + anhMon(m.anh) + '<div style="flex:1;min-width:0"><div style="font-size:14px;font-weight:700;color:var(--ui-ink,#101828)">' + h(m.ten || m.item) + '</div>' +
      '<div style="font-size:13px;color:var(--ui-text-2,#475467);line-height:1.45">' + h(m.ly_do || '') + '</div></div>' + ccChip('Chọn', 'g') + '</div>';
  }).join('') : '<div style="font-size:13px;color:var(--ui-text-2,#475467)">Chưa có món nào đủ điều kiện (bán qua GrabFood, đủ giá vốn, có lãi, đủ tồn).</div>';
  var loai = nd.mon_loai || [];
  loai.slice(0, 5).forEach(function (m) {
    s += '<div class="li" style="padding:8px 0;cursor:default;min-height:52px">' + anhMon(m.anh) + '<div style="flex:1;min-width:0"><div style="font-size:14px;font-weight:600;color:var(--ui-ink,#101828)">' + h(m.ten || m.item) + '</div>' +
      '<div style="font-size:13px;color:#93370d;line-height:1.45">' + h(m.ly_do || '') + '</div></div>' + ccChip('Không chọn', 'x') + '</div>';
  });
  var tk = nd.tu_khoa || [];
  if (loai.length > 5) s += '<div style="font-size:13px;color:var(--ui-text-2,#475467)">' + h('và ' + (loai.length - 5) + ' món nữa không chọn.') + '</div>';
  s += '<div style="font-size:14px;font-weight:700;color:var(--ui-ink,#101828);margin-top:6px">Từ khoá (không tên tiệm)</div>' +
    '<div style="font-size:14px;color:var(--ui-ink,#101828);line-height:1.5">' + h(tk.length ? tk.slice(0, GLQ_XEM).join(', ') + (tk.length > GLQ_XEM ? ' và ' + (tk.length - GLQ_XEM) + ' từ nữa' : '') : 'Chưa có') + '</div>';
  s += glLyDoHtml(chan.length === 1 ? ['Còn chặn tạo quảng cáo: ' + chan[0]] : chan, 'lý do còn chặn tạo quảng cáo');
  return s + '<div style="font-size:13px;color:var(--ui-text-2,#475467);line-height:1.5">' + h('Lập lúc ' + String(b.tao_luc || '').slice(11, 16) + ' ngày ' + glNgay(String(b.tao_luc || '').slice(0, 10)) + '. Bản nháp không tự chạy lại, muốn đổi thì lập bản mới.') + '</div></div>';
}
function glQcFormHtml() {
  var mai = new Date(Date.now() + 86400000), mac = mai.getFullYear() + '-' + String(mai.getMonth() + 1).padStart(2, '0') + '-' + String(mai.getDate()).padStart(2, '0');
  var o = function (id, nhan, giai, kieu, gt) {
    return '<label style="display:flex;flex-direction:column;gap:4px"><span style="font-size:14px;font-weight:700;color:var(--ui-ink,#101828)">' + h(nhan) + '</span>' +
      '<input class="tin" id="' + id + '" ' + (kieu === 'so' ? 'type="text" data-oso="1" inputmode="numeric" min="0"' : 'type="date"') + ' value="' + h(gt || '') + '" style="font-size:15px;font-weight:500;min-height:44px">' +
      '<span style="font-size:13px;color:var(--ui-text-2,#475467);line-height:1.45">' + h(giai) + '</span></label>';
  };
  return '<div class="card" style="padding:12px 16px;display:flex;flex-direction:column;gap:12px">' +
    o('glqTu', 'Ngày bắt đầu', 'Phải sau hôm nay. Ngày kết thúc cố định theo số ngày chạy.', 'ngay', mac) +
    ccNhanHang('Số ngày chạy') + ccHang([3, 5, 7].map(function (n) { return ccNutChip('data-glqn="' + n + '"', n + ' ngày', null, GLQ.ngay === n, '#075985'); }).join('')) +
    o('glqNs', 'Ngân sách mỗi ngày (đ, trước thuế)', 'Chỉ để tính trên nháp. Trần chi thật đang là 0 đ.', 'so', '') +
    o('glqKiem', 'Ngưỡng kiểm ngân sách (đ)', 'Tổng ngân sách vượt ngưỡng này cần giám đốc duyệt riêng. Để trống là chưa đặt, máy chặn tạo.', 'so', '') +
    o('glqSoDu', 'Ngưỡng số dư tối thiểu (đ)', 'Số dư tài khoản quảng cáo Grab dưới ngưỡng này thì chặn tạo. Để trống là chưa đặt.', 'so', '') +
    (GLQ.loi ? '<div style="font-size:13px;color:#b42318;line-height:1.5">' + h(GLQ.loi) + '</div>' : '') +
    '<div style="display:flex;flex-direction:row;gap:8px"><button class="btn gh" data-glqhuy="1" style="flex:1;margin:0;min-height:48px">Huỷ</button>' +
    '<button class="btn" data-glqlap="1" style="flex:2;margin:0;min-height:48px"' + (GLQ.dang ? ' disabled' : '') + '>' + (GLQ.dang ? 'Đang lập...' : 'Lập bản nháp') + '</button></div></div>';
}
function glQcHtml() {
  var q = glQc;
  if (!GL.merchant) return '';
  var s = '<div style="font-size:15px;font-weight:700;color:var(--ui-ink,#101828);margin:18px 4px 8px">Phương án quảng cáo (nháp)</div>';
  if (!q) return s + ccCho('Đang đọc phương án...');
  if (q.loi) return s + ccLoi(q.loi, 'data-glqthu="1"');
  if (GLQ.mo && qvGhi(q.duoc_lap)) s += glQcFormHtml();
  else if (q.duoc_lap) s += '<button class="btn" data-glqmo="1" style="margin:8px 0;min-height:48px;width:100%">Lập phương án mới</button>';
  /* Luật 17: lời giải thích chỉ để đọc thu về một dòng, đặt dưới nút. */
  if (q.khong_api) s += '<details data-glqapi="1" class="card" style="padding:0 16px;margin:8px 0;font-size:13px;color:#93370d;line-height:1.5">' +
    '<summary style="min-height:44px;display:flex;align-items:center;cursor:pointer;font-weight:600">Máy chỉ lập nháp, chưa tự tạo được trên Grab</summary>' +
    '<div style="padding-bottom:10px">' + h(q.khong_api) + '</div></details>';
  var ban = q.ban || [];
  if (!ban.length) return s + '<div class="emp"><div class="e1">🔎</div><div class="e2">Chưa có phương án nào.</div><div class="e3">' +
    h(q.duoc_lap ? 'Bấm Lập phương án mới: máy chọn món đang có hàng, có lãi từ 28 ngày bán GrabFood và tính hoà vốn.' : 'Giám đốc hoặc Marketing lập phương án ở màn này.') + '</div></div>';
  s += glQcBanHtml(ban[0]);
  var cu = ban.slice(1);
  if (cu.length) s += '<div style="font-size:13px;color:var(--ui-text-2,#475467);margin:8px 4px">' + h('Các bản trước: ' + cu.slice(0, 3).map(function (b) { return 'bản ' + b.phien_ban + ' (' + glNgay(b.tu_ngay) + ', ' + money(b.tong_ngan_sach) + ' đ)'; }).join('; ') + (cu.length > 3 ? ' và các bản cũ hơn' : '') + '.') + '</div>';
  return s;
}
var glqGiu = {};
function glQcGiu(k) { k = k || document; ['glqTu', 'glqNs', 'glqKiem', 'glqSoDu'].forEach(function (id) { var e = k.querySelector('#' + id); if (e) glqGiu[id] = e.value; }); }
function glQcTra() { Object.keys(glqGiu).forEach(function (id) { var e = document.getElementById(id); if (e) e.value = glqGiu[id]; }); }
async function glQcLap() {
  glQcGiu();
  var v = function (id) { return glqGiu[id] || ''; };
  var tham = { merchant: GL.merchant, tu_ngay: v('glqTu'), so_ngay: GLQ.ngay, ngan_sach_ngay: v('glqNs'), nguong_kiem: v('glqKiem'), nguong_so_du: v('glqSoDu') };
  if (!(+tham.ngan_sach_ngay > 0)) { GLQ.loi = 'Nhập ngân sách mỗi ngày lớn hơn 0 đ.'; return glVe(); }
  /* Codex #813: GLQ, glqGiu dùng chung giữa các lần mở màn. Lời đáp cũ (đã rời màn
     hay đổi cửa hàng) chỉ nhả nút Lập, không đóng biểu mẫu, không xoá số đang nhập. */
  var con = vgbManNay(), m = GL.merchant, luot = GLQ.luot = (GLQ.luot || 0) + 1, ok = false, loi = '';
  GLQ.dang = true; GLQ.loi = ''; glVe();
  try { await api('vagabond.grab_qc.lap_nhap', tham); ok = true; }
  catch (e) { loi = errMsg(e) || 'Không lập được phương án.'; }
  if (GLQ.luot === luot) GLQ.dang = false;
  if (!con() || GL.merchant !== m || GLQ.luot !== luot) return;
  if (ok) { GLQ.mo = false; glqGiu = {}; } else GLQ.loi = loi;
  if (!(await glQcTai())) return;
  glVe();
}
function glDanhGiaHtml(dg) {
  if (!dg) return '<div class="card" style="padding:12px 16px;font-size:14px;line-height:1.5;color:var(--ui-text-2,#475467)">Chưa có đợt quảng cáo nào trong khoảng đã chọn. Khi báo cáo GrabFood có phí quảng cáo, máy tự so với ngày cùng thứ không quảng cáo.</div>';
  var tc = dg.tin_cay || '', mau = tc === 'Cao' ? 'g' : (tc === 'Vừa' ? 'b' : 'y');
  var dong = function (nhan, gt, dam) {
    return '<div style="display:flex;flex-direction:row;justify-content:space-between;gap:10px;min-height:28px;align-items:center;font-size:14px">' +
      '<span style="color:var(--ui-text-2,#475467)">' + h(nhan) + '</span><span style="font-weight:' + (dam ? 800 : 600) + ';color:var(--ui-ink,#101828);text-align:right">' + h(gt) + '</span></div>';
  };
  var a = dg.ngay_chay || [], ky = a.length ? glNgay(a[0]) + (a.length > 1 ? ' - ' + glNgay(a[a.length - 1]) : '') : '';
  var s = '<div class="card" style="padding:12px 16px;display:flex;flex-direction:column;gap:6px">' +
    '<div style="display:flex;flex-direction:row;align-items:center;gap:8px"><div style="flex:1;font-size:15px;font-weight:700;color:var(--ui-ink,#101828)">' + h('Đợt quảng cáo ' + ky) + '</div>' + ccChip('Tin cậy: ' + tc, mau) + '</div>';
  if (dg.tang_don === undefined) {
    s += (glLyDoHtml(dg.ly_do, 'lý do chưa đánh giá được') || '<div style="font-size:13px;color:#93370d">Chưa đủ dữ liệu để đánh giá.</div>') + '</div>';
    return s;
  }
  s += dong('Đơn kỳ chạy / mức đối chứng', dg.so_don_chay + ' / ' + dg.so_don_nen) +
    dong('Đơn tăng thêm ước tính', String(dg.tang_don), true) +
    (dg.don_quy_nguon !== null && dg.don_quy_nguon !== undefined ? dong('Đơn Grab ghi do quảng cáo', String(dg.don_quy_nguon)) : '') +
    dong('Lãi tăng thêm trước quảng cáo', glTien(dg.lai_tang_truoc_qc)) +
    dong('Lãi sau tiền tiệm chịu', glTien(dg.lai_sau_tiem_chiu), true) +
    dong('Lãi nếu tự trả toàn bộ', glTien(dg.lai_neu_tu_tra), true) +
    dong('Quảng cáo tiệm chịu (trước thuế)', glTien(dg.qc_tiem_chiu)) +
    dong('Chi phí mỗi đơn tăng thêm', glTien(dg.chi_phi_moi_don_tang)) +
    dong('Hoà vốn khi tăng thêm', dg.hoa_von_don === null || dg.hoa_von_don === undefined ? 'Chưa tính được' : dg.hoa_von_don + ' đơn') +
    glLyDoHtml(dg.ly_do, 'lưu ý về số đánh giá') +
    '<div style="font-size:13px;color:var(--ui-text-2,#475467);line-height:1.5">Đối chứng là ngày cùng thứ tuần trước và tuần sau, đủ dữ liệu, không quảng cáo, không phải ngày lễ. Số tiền trước thuế.</div></div>';
  return s;
}
function glDsHtml(kq) {
  var ds = (kq.dong || []).filter(function (r) { return !GL.tt || r.trang_thai === GL.tt; });
  if (!ds.length) return '<div class="emp"><div class="e1">🔎</div><div class="e2">' + h((kq.dong || []).length ? 'Không có ngày nào khớp bộ lọc.' : 'Chưa có số của sàn này.') + '</div><div class="e3">' +
    h('Máy tính mỗi giờ từ báo cáo của sàn gửi về hộp thư đối soát. Báo cáo cần nối đơn với hoá đơn bán ở màn Đối soát nhà cung cấp.') + '</div></div>';
  return '<div class="card" style="padding:4px 16px">' + ds.map(function (r, i) {
    var du = r.trang_thai !== 'Thiếu báo cáo';
    return '<div style="display:flex;flex-direction:row;align-items:flex-start;gap:10px;min-height:60px;padding:10px 0;' + (i ? 'border-top:1px solid #f2f4f7;' : '') + '">' +
      '<div style="flex:1;min-width:0"><div style="font-size:15px;font-weight:700;color:var(--ui-ink,#101828)">' + h(glNgay(r.ngay) + (+r.ngay_loai ? ' · ngày lễ' : '')) + '</div>' +
      (du ? '<div style="font-size:13px;color:var(--ui-text-2,#475467)">' + h(r.so_don + ' đơn · thực nhận ' + money(r.thuc_nhan_don) + ' đ · giá vốn ' + money(r.gia_von) + ' đ') + '</div>' +
        '<div style="font-size:13px;color:var(--ui-ink,#101828);font-weight:700">' + h('Lãi trước quảng cáo ' + money(r.lai_truoc_qc) + ' đ' + (+r.qc_cp ? ' · quảng cáo ' + money(r.qc_cp) + ' đ' : '')) + '</div>' +
        (r.so_don ? '<div style="font-size:13px;color:var(--ui-text-2,#475467)">' + h('Độ phủ đối soát ' + r.do_phu + '% (' + r.so_don_du + '/' + r.so_don + ' đơn đủ giá vốn)') + '</div>' : '') : '') +
      (r.ly_do ? glLyDoHtml(String(r.ly_do).split('\n'), 'lý do') : '') + '</div>' +
      ccChip(r.trang_thai === 'Chưa đủ dữ liệu' ? 'Chưa đủ' : (r.trang_thai === 'Thiếu báo cáo' ? 'Thiếu' : (r.trang_thai === 'Đủ dữ liệu' ? 'Đủ' : r.trang_thai)), r.chu_tt) + '</div>';
  }).join('') + '</div>';
}
/* v834: khung gọn cho màn Food App. Thanh chọn chia đều (sàn, khoảng ngày), ô số 2x2,
   lọc trạng thái là lưới 4 ô có đếm nằm ngay trên danh sách ngày. */
var GL_MAU = { g: '#067647', y: '#b54708', r: '#b42318', x: '#344054' };
function glThanh(ds, attr) {
  return '<div role="tablist" style="display:grid;grid-template-columns:repeat(' + ds.length + ',minmax(0,1fr));gap:4px;padding:4px;background:#f2f4f7;border-radius:12px">' +
    ds.map(function (x) {
      return '<button type="button" role="tab" aria-selected="' + (x.dang ? 'true' : 'false') + '" ' + attr + '="' + h(x.ma) + '" style="min-height:44px;min-width:0;padding:0 6px;border:0;border-radius:9px;cursor:pointer;font-size:14px;' +
        (x.dang ? 'background:#fff;color:var(--ui-ink,#101828);font-weight:700;box-shadow:0 1px 3px rgba(16,24,40,.12)' : 'background:transparent;color:#475467;font-weight:600') +
        ';white-space:nowrap;overflow:hidden;text-overflow:ellipsis">' + h(x.chu) + '</button>';
    }).join('') + '</div>';
}
function glO(nhan, gt, mau) {
  return '<div style="min-width:0;padding:10px 12px;border-radius:12px;background:#f9fafb;border:1px solid #eaecf0">' +
    '<div style="font-size:13px;color:var(--ui-text-2,#475467);white-space:nowrap;overflow:hidden;text-overflow:ellipsis">' + h(nhan) + '</div>' +
    '<div style="font-size:17px;font-weight:800;color:' + (mau || 'var(--ui-ink,#101828)') + ';white-space:nowrap;overflow:hidden;text-overflow:ellipsis">' + h(gt) + '</div></div>';
}
function glLocTt(kq) {
  var dem = function (t) { return ((kq.dem_tt || []).filter(function (d) { return d.t === t; })[0] || {}).so || 0; };
  var ds = [['', 'Tất cả', (kq.dong || []).length, 'x']].concat(GL_TT.map(function (x) { return [x[0], x[0] === 'Thiếu báo cáo' ? 'Thiếu' : (x[0] === 'Đủ dữ liệu' ? 'Đủ' : x[1]), dem(x[0]), x[2]]; }));
  return '<div role="group" aria-label="Lọc theo trạng thái" style="display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:6px;margin:0 0 8px">' +
    ds.map(function (x) {
      var dang = (GL.tt || '') === x[0], m = GL_MAU[x[3]];
      return '<button type="button" data-gltt="' + h(x[0]) + '" aria-pressed="' + (dang ? 'true' : 'false') + '" style="min-height:52px;min-width:0;padding:6px 4px;border-radius:12px;cursor:pointer;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:1px;' +
        (dang ? 'background:' + m + '14;border:2px solid ' + m : 'background:#fff;border:1px solid #d0d5dd') + '">' +
        '<span style="font-size:17px;font-weight:800;color:' + m + '">' + money(x[2]) + '</span>' +
        '<span style="font-size:13px;font-weight:600;color:' + (dang ? m : '#475467') + ';white-space:nowrap;display:flex;align-items:center;gap:4px">' +
        (x[0] ? '<span aria-hidden="true" style="width:7px;height:7px;border-radius:50%;background:' + m + '"></span>' : '') + h(x[1]) + '</span></button>';
    }).join('') + '</div>';
}
function glVe() {
  if (GLQ.mo) glQcGiu();
  var kq = glKq || {}, tg = kq.tong || {};
  var sanDs = (kq.kenh_ds || []).filter(function (x) { return x.so > 0 || x.ma === kq.kenh; });
  var san = sanDs.length > 1 ? glThanh(sanDs.map(function (x) { return { ma: x.ma, chu: x.ma, dang: x.ma === kq.kenh }; }), 'data-glsan') : '';
  var ch = (kq.cua_hang || []).map(function (c) { return ccNutChip('data-glch="' + h(c.ma) + '"', c.ten, null, GL.merchant === c.ma, '#4338ca'); }).join('');
  /* cửa hàng ít (thường 2-3) nên xuống dòng cho thấy đủ, không bắt cuộn ngang */
  var kg = glThanh(GL_KHOANG.map(function (x) { return { ma: x[0], chu: x[1], dang: GL.khoang === x[0] }; }), 'data-glkg');
  var o = '<div style="display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:8px">' +
    glO('Đơn', money(tg.so_don || 0)) + glO('Thực nhận', money(tg.thuc_nhan_don || 0) + ' đ') +
    glO('Lãi trước quảng cáo', money(tg.lai_truoc_qc || 0) + ' đ', (tg.lai_truoc_qc || 0) < 0 ? '#b42318' : '#067647') +
    (kq.co_qc ? glO('Quảng cáo', money(tg.qc_cp || 0) + ' đ') : glO('Giá vốn', money(tg.gia_von || 0) + ' đ')) + '</div>';
  var dau = '<div class="card" style="padding:12px;display:flex;flex-direction:column;gap:10px">' + san +
    (ch ? '<div style="display:flex;flex-direction:row;flex-wrap:wrap;gap:7px">' + ch + '</div>' : '') + kg + o +
    '<div style="font-size:13px;color:var(--ui-text-2,#475467);line-height:1.45">' + h('Từ báo cáo ' + (kq.kenh || 'của sàn') + ' gửi về hộp thư đối soát, ghép hoá đơn bán và giá vốn thực tế.' +
      (kq.lan_tinh ? ' Tính lần cuối ' + String(kq.lan_tinh).slice(11, 16) + ' ngày ' + glNgay(String(kq.lan_tinh).slice(0, 10)) + '.' : '')) + '</div></div>';
  var tieuDe = function (t) { return '<div style="font-size:15px;font-weight:700;color:var(--ui-ink,#101828);margin:18px 4px 8px">' + h(t) + '</div>'; };
  var qc = kq.co_qc ? tieuDe('Hiệu quả quảng cáo') + glDanhGiaHtml(kq.danh_gia) + glQcHtml()
    : '<div style="font-size:13px;color:var(--ui-text-2,#475467);line-height:1.45;margin:12px 4px 0">' + h('Báo cáo ' + (kq.kenh || 'của sàn này') + ' không có phí quảng cáo nên chưa đánh giá được hiệu quả quảng cáo.') + '</div>';
  var k = frame(GL_TEN, dau + qc + tieuDe('Theo ngày') + glLocTt(kq) + glDsHtml(kq) + '<div style="height:20px"></div>');
  ccGanBam(k, function (e) {
    var t;
    if ((t = e.target.closest('[data-gltt]'))) { GL.tt = t.getAttribute('data-gltt'); return glVe(); }
    if ((t = e.target.closest('[data-glsan]'))) { var sn = t.getAttribute('data-glsan'); if (sn === GL.kenh) return; GL.kenh = sn; GL.merchant = ''; GL.tt = ''; GLQ.mo = false; return scrGrabLai(); }
    if ((t = e.target.closest('[data-glch]'))) { GL.merchant = t.getAttribute('data-glch'); return scrGrabLai(); }
    if ((t = e.target.closest('[data-glkg]'))) { GL.khoang = +t.getAttribute('data-glkg'); return scrGrabLai(); }
    if ((t = e.target.closest('[data-glqmo]'))) { GLQ.mo = true; GLQ.loi = ''; glqGiu = {}; return glVe(); }
    if ((t = e.target.closest('[data-glqhuy]'))) { GLQ.mo = false; GLQ.loi = ''; return glVe(); }
    if ((t = e.target.closest('[data-glqn]'))) { GLQ.ngay = +t.getAttribute('data-glqn'); return glVe(); }
    if ((t = e.target.closest('[data-glqlap]'))) { if (!GLQ.dang) glQcLap(); return; }
    if ((t = e.target.closest('[data-glqthu]'))) { return glQcTai().then(function (ok) { if (ok) glVe(); }); }
  });
  if (GLQ.mo) glQcTra();
}

/* v890 Thẻ Trừ thẻ: từng lần Meta trừ tiền thẻ công ty (anh Việt và chị Dung 16/12/2026).
   Máy đọc nhật ký tài khoản quảng cáo mỗi giờ và thư biên lai Meta ở hộp hoadon@. Marketing bấm
   Lập hồ sơ (đính biên lai nếu thư chưa có), kế toán Duyệt hoặc Trả lại. Hồ sơ không ghi sổ:
   chi phí vào sổ bằng bút toán tháng ở Đối soát chi phí Meta. Máy chủ chốt mọi số (meta_tru_the.py). */
var QMT_P = 'vagabond.meta_tru_the.';
var QMT = { tt: '', khoang: 'thang', luot: 0 };
var QMT_TT = { 'Chưa lập': ['#fef3f2', '#b42318'], 'Chờ duyệt': ['#fffaeb', '#b54708'], 'Đã duyệt': ['#ecfdf3', '#067647'], 'Trả lại': ['#fef3f2', '#b42318'] };
function qmtKhoang(k) {
  var hn = new Date();
  if (k === 'thang_truoc') return [qcmIso(new Date(hn.getFullYear(), hn.getMonth() - 1, 1)), qcmIso(new Date(hn.getFullYear(), hn.getMonth(), 0))];
  if (k === '3thang') return [qcmIso(new Date(hn.getFullYear(), hn.getMonth() - 2, 1)), qcmIso(hn)];
  return [qcmIso(new Date(hn.getFullYear(), hn.getMonth(), 1)), qcmIso(hn)];
}
function qmtTien(r) { return (r.tien_te && r.tien_te !== 'VND') ? Number(r.so_tien || 0).toLocaleString('vi-VN', { minimumFractionDigits: 2 }) + ' ' + h(r.tien_te) : money(r.so_tien) + ' đ'; }
/* v925: một dòng chữ kết quả máy soát dưới mỗi lần trừ tiền (xanh đủ, cam còn thiếu). */
function qmtSoatChu(r) {
  if (r.trang_thai === 'Đã duyệt' || !r.soat) return '';
  return r.soat.length ? '<span style="display:block;font-size:13px;color:#b54708;line-height:1.4">Máy soát: ' + h(r.soat.join(', ')) + '</span>'
    : '<span style="display:block;font-size:13px;color:#067647;line-height:1.4">Máy soát đủ, chờ kế toán duyệt</span>';
}
function qmtGio(s) { return s ? s.slice(8, 10) + '/' + s.slice(5, 7) : ''; }
async function qmtScr() {
  /* Codex #850: dùng chung lượt QCM.luot với các thẻ khác: bấm Ngày, Chiến dịch khi Trừ thẻ còn
     đang tải thì trả lời cũ về muộn tự bỏ, không vẽ đè thẻ vừa chọn. */
  var tieuDe = 'Quảng cáo Meta', con = vgbManNay(qmtScr), luot = QCM.luot = QCM.luot + 1;
  var conMan = function () { return con() && luot === QCM.luot && QCM.tab === 'the'; };
  frame(tieuDe, qcmTabs() + '<div class="emp"><div class="e1">⏳</div><div>Đang đọc các lần Meta trừ tiền...</div></div>').onclick = qcmBamTab;
  var kh = qmtKhoang(QMT.khoang), d, b;
  try { d = await api(QMT_P + (qvHieuLuc() ? 'danh_sach_qc' : 'danh_sach'), { tu: kh[0], den: kh[1], trang_thai: QMT.tt }); }
  catch (e) {
    if (!conMan()) return;
    if (qvLoi(e, tieuDe)) return;
    b = frame(tieuDe, qcmTabs() + '<div class="emp"><div class="e1">⚠️</div><div>' + h(errMsg(e) || 'Không đọc được.') + '</div><button class="btn gh" id="qcmLai" style="margin-top:12px;min-height:48px">Thử lại</button></div>');
    b.onclick = qcmBamTab;
    return;
  }
  if (!conMan()) return;
  var dem = d.dem || {}, rows = d.rows || [];
  var chuaLap = rows.filter(function (r) { return r.trang_thai === 'Chưa lập'; });
  /* v925 (anh Việt 21/12/2026): máy tự soát từng hồ sơ (biên lai, sao kê thẻ, số tiền); kế toán duyệt
     một lần các hồ sơ máy soát đủ, Marketing chỉ còn việc đính biên lai còn thiếu. */
  var soatDu = rows.filter(function (r) { return (r.trang_thai === 'Chưa lập' || r.trang_thai === 'Chờ duyệt') && !(r.soat || []).length; });
  var chuaDuyet = (dem['Chưa lập'] || 0) + (dem['Chờ duyệt'] || 0);
  var html = qcmTabs() + '<div class="card" style="padding:12px 14px"><div style="display:flex;gap:8px;text-align:center">' +
    '<div style="flex:1;min-width:0"><div style="font-size:13px;color:#667085">Meta trừ thẻ</div><div style="font-size:16px;font-weight:800">' + money(d.tong) + ' đ</div></div>' +
    '<div style="flex:1;min-width:0"><div style="font-size:13px;color:#667085">Chưa duyệt</div><div style="font-size:16px;font-weight:800;color:' + (chuaDuyet ? '#b42318' : '#067647') + '">' + chuaDuyet + ' lần</div></div></div>' +
    '<div style="font-size:13px;color:#667085;text-align:center;margin-top:6px">' + ngayNgan(d.tu) + ' tới ' + ngayNgan(d.den) + '. Máy đọc từng lần Meta trừ tiền mỗi giờ và thư biên lai ở hộp hoadon@, rồi tự soát biên lai, sao kê thẻ, số tiền. Hồ sơ không ghi sổ: chi phí vào sổ ở Đối soát chi phí Meta.</div></div>' +
    (d.doc_luc ? '' : '<div style="background:#f2f4f7;color:#475467;border-radius:12px;padding:9px 12px;font-size:13.5px;margin:0 0 8px">Đọc chi phí Meta đang tắt nên máy chỉ nhận lần trừ tiền từ thư biên lai. Quản trị bật ở Cài đặt, mục Chi phí quảng cáo Meta.</div>') +
    '<div style="padding-bottom:9px">' + locGon([{ ten: 'Trạng thái', tap: QMT.tt, html: cp2HangChip([['', 'Tất cả'], ['Chưa lập', 'Chưa lập'], ['Chờ duyệt', 'Chờ duyệt'], ['Trả lại', 'Trả lại'], ['Đã duyệt', 'Đã duyệt']].map(function (x) {
      return cp2Chip('data-qmttt', x[0], x[1], QMT.tt === x[0], dem[x[0]] || 0);
    }).join('')) },
    { ten: 'Khoảng ngày', ngay: 1, html: cp2HangChip([['thang', 'Tháng này'], ['thang_truoc', 'Tháng trước'], ['3thang', '3 tháng']].map(function (x) {
      return cp2Chip('data-qmtkh', x[0], x[1], QMT.khoang === x[0]);
    }).join('')) }]) + '</div>';
  if (rows.length) {
    html += '<div class="card" style="padding:4px 12px">' + rows.map(function (r) {
      /* v925: Marketing chỉ còn việc khi thiếu biên lai hay bị trả lại. */
      var lap = d.duoc_lap && !d.duoc_duyet && (r.trang_thai === 'Trả lại' || (r.trang_thai === 'Chưa lập' && !r.co_bien_lai));
      return '<div style="display:flex;gap:10px;align-items:center;min-height:64px;border-bottom:1px solid #f2f4f7;padding:8px 0">' +
        '<button type="button" data-qmtmo="' + h(r.name) + '" style="flex:1;min-width:0;display:flex;gap:10px;align-items:center;border:0;background:none;font:inherit;text-align:left;padding:0;min-height:48px">' +
        '<span style="flex:0 0 48px;font-size:15px;font-weight:800;line-height:1.2">' + h(qmtGio(r.luc_tru)) + '<br><span style="font-size:13px;font-weight:600;color:#667085">' + h((r.luc_tru || '').slice(11, 16)) + '</span></span>' +
        '<span style="flex:1;min-width:0"><span style="display:block;font-size:14.5px;font-weight:700">' + qmtTien(r) + '</span>' +
        '<span style="display:block;font-size:13px;color:#667085;line-height:1.4">' + (r.the ? 'Thẻ ' + h(r.the) + ' · ' : '') + (r.co_bien_lai ? 'Có biên lai' : 'Chưa có biên lai') + '<br>' + h(r.the_khop) + '</span>' + qmtSoatChu(r) + '</span></button>' +
        '<span style="display:flex;flex-direction:column;align-items:flex-end;gap:6px">' + qcmChipMau(QMT_TT, r.trang_thai) +
        (lap ? '<button type="button" data-qmtmo="' + h(r.name) + '" style="min-height:44px;border:0;border-radius:999px;background:#121619;color:#fff;font:inherit;font-size:13px;font-weight:700;padding:0 14px">' + (r.trang_thai === 'Trả lại' ? 'Sửa hồ sơ' : 'Đính biên lai') + '</button>' : '') +
        '</span></div>';
    }).join('') + '</div>';
  } else if (QMT.tt) {
    html += '<div class="emp"><div class="e1">🔎</div><div>Không có lần trừ tiền nào ở trạng thái này.</div><button class="btn gh" data-qmttt="" style="margin-top:12px;min-height:48px">Xem tất cả</button></div>';
  } else {
    html += '<div class="emp"><div class="e1">📭</div><div>Khoảng ngày này chưa thấy lần Meta trừ tiền nào. Máy đọc mỗi giờ; thư biên lai Meta cần gửi về hộp hoadon@ (Business Suite, Cài đặt thông báo).</div></div>';
  }
  var nut = '';
  if (d.duoc_duyet && soatDu.length) nut += '<button class="btn" id="qmtDuyetCa" style="margin:0;min-height:48px;flex:2">Duyệt ' + soatDu.length + ' hồ sơ máy soát đủ</button>';
  if (d.duoc_lap && !d.duoc_duyet && chuaLap.length > 1) nut = '<button class="btn gh" id="qmtCa" style="margin:0;min-height:48px;flex:1">Lập hồ sơ cho cả ' + chuaLap.length + ' lần</button>';
  nut += '<button class="btn gh" id="qmtDoc" style="margin:0;min-height:48px;flex:1">Đọc lại từ Meta</button>';
  b = frame(tieuDe, html, { footer: '<div style="display:flex;gap:8px">' + nut + '</div>' });
  var ca = document.getElementById('qmtCa');
  if (ca) ca.onclick = async function () {
    if (!await xacNhan('Gửi kế toán duyệt hồ sơ của ' + chuaLap.length + ' lần Meta trừ tiền?\n\nLần nào chưa có biên lai thì kế toán sẽ thấy ghi Chưa có biên lai.', 'Lập hồ sơ', 'Gửi duyệt')) return;
    ca.disabled = true;
    try { var k = await api(QMT_P + 'lap_ca_loat', { ten_ds: JSON.stringify(chuaLap.map(function (r) { return r.name; })) }); toast('Đã gửi ' + k.so + ' hồ sơ cho kế toán.'); if (conMan()) return qmtScr(); }
    catch (e) { ca.disabled = false; toast(errMsg(e)); }
  };
  var dc = document.getElementById('qmtDuyetCa');
  if (dc) dc.onclick = async function () {
    if (!await xacNhan('Duyệt ' + soatDu.length + ' hồ sơ máy đã soát đủ biên lai, sao kê thẻ và số tiền?', 'Duyệt hồ sơ Meta', 'Duyệt')) return;
    dc.disabled = true;
    try { var k = await api(QMT_P + 'duyet_may_soat_du', { ten_ds: JSON.stringify(soatDu.map(function (r) { return r.name; })) });
      toast('Đã duyệt ' + k.so + ' hồ sơ' + (k.bo ? ', bỏ qua ' + k.bo + ' hồ sơ vừa đổi' : '') + '.'); if (conMan()) return qmtScr(); }
    catch (e) { dc.disabled = false; toast(errMsg(e)); }
  };
  var dl = document.getElementById('qmtDoc');
  if (dl) dl.onclick = async function () { dl.disabled = true; try { var k = await api(QMT_P + 'doc_lai', {}); toast(k.loi_nhan); if (conMan()) return qmtScr(); return; } catch (e) { toast(errMsg(e)); } dl.disabled = false; };
  b.onclick = function (ev) {
    var n;
    if ((n = ev.target.closest('[data-qcmtab]'))) { QCM.tab = n.getAttribute('data-qcmtab'); return scrQcMeta(); }
    if ((n = ev.target.closest('[data-qmttt]'))) { QMT.tt = n.getAttribute('data-qmttt'); return qmtScr(); }
    if ((n = ev.target.closest('[data-qmtkh]'))) { QMT.khoang = n.getAttribute('data-qmtkh'); return qmtScr(); }
    if ((n = ev.target.closest('[data-qmtmo]'))) return go(function () { return qmtHoSo(n.getAttribute('data-qmtmo'), true); });
  };
}
async function qmtUpTep(f) {
  function ban() {
    var fd = new FormData();
    fd.append('file', f, f.name);
    fd.append('is_private', '1');
    fd.append('folder', 'Home');
    return fetch('/api/method/upload_file', { method: 'POST', credentials: 'same-origin', cache: 'no-store', headers: { 'X-Frappe-CSRF-Token': csrfTok() }, body: fd });
  }
  var r = await ban();
  if (r.status === 400 || r.status === 403) { if (await refreshCsrf()) r = await ban(); }
  var j = {};
  try { j = await r.json(); } catch (e) { }
  if (!r.ok || !j.message || !j.message.name) throw new Error('Máy chủ không nhận tệp (mã ' + r.status + ').');
  return j.message.name;
}
/* Codex #850: ghi chú Marketing đang gõ, giữ qua lần vẽ lại sau khi đính biên lai
   (ghi chú chưa gửi lên máy chủ). Bản nháp tự lưu khi rời màn nằm ở 48-ban-soan-do.js. */
var QMT_GC_GIU = null;
async function qmtHoSo(ten, tuQc) {
  var tieuDe = 'Hồ sơ trừ tiền Meta', conMan = vgbManNay(qmtHoSo), d, b;
  frame(tieuDe, '<div class="emp"><div class="e1">⏳</div><div>Đang mở hồ sơ...</div></div>');
  try { d = await api(QMT_P + (qvHieuLuc() && tuQc ? 'xem_qc' : 'xem'), { ten: ten }); }
  catch (e) {
    if (!conMan()) return;
    if (qvLoi(e, tieuDe)) return;
    b = frame(tieuDe, '<div class="emp"><div class="e1">⚠️</div><div>' + h(errMsg(e) || 'Không mở được hồ sơ.') + '</div><button class="btn gh" id="qmtLai" style="margin-top:12px;min-height:48px">Thử lại</button></div>');
    document.getElementById('qmtLai').onclick = function () { qmtHoSo(ten, tuQc); };
    return;
  }
  if (!conMan()) return;
  function dong(k, v) { return '<div style="display:flex;gap:10px;padding:9px 0;border-bottom:1px solid #f2f4f7;font-size:14px"><span style="flex:0 0 118px;color:#667085">' + k + '</span><span style="flex:1;min-width:0;font-weight:600;word-break:break-word">' + v + '</span></div>'; }
  /* Codex #903: người có cả hai vai (kế toán kiêm lập, quản trị) thì màn là màn duyệt: có Duyệt, Trả lại;
     không thay bằng Gửi duyệt. Cùng luật với nút trên dòng danh sách (duoc_lap && !duoc_duyet). */
  var sua = d.duoc_lap && !d.duoc_duyet;
  var gcGiu = (QMT_GC_GIU && QMT_GC_GIU.ten === ten) ? QMT_GC_GIU.v : null;
  QMT_GC_GIU = null;
  var html = '<div style="display:flex;justify-content:space-between;align-items:center;margin:0 2px 8px"><b style="font-size:15px">' + h(d.name) + '</b>' + qcmChipMau(QMT_TT, d.trang_thai) + '</div>' +
    (d.trang_thai === 'Trả lại' && d.ly_do_tra ? '<div style="background:#fef3f2;color:#b42318;border-radius:12px;padding:9px 12px;font-size:13.5px;margin:0 0 8px">Kế toán trả lại: ' + h(d.ly_do_tra) + '</div>' : '') +
    (d.canh_bao ? '<div style="background:#fffaeb;color:#b54708;border-radius:12px;padding:9px 12px;font-size:13.5px;margin:0 0 8px">' + h(d.canh_bao) + '</div>' : '') +
    '<div class="card" style="padding:6px 14px">' +
    dong('Meta trừ lúc', h((d.luc_tru || '').slice(11, 16) + ' ' + ngayNgan((d.luc_tru || '').slice(0, 10)))) +
    dong('Số tiền', qmtTien(d)) +
    dong('Thẻ', d.the ? 'Thẻ ' + h(d.the) : 'Chưa rõ') +
    dong('ID giao dịch', h(d.ma_gd)) +
    (d.tham_chieu ? dong('Số tham chiếu', h(d.tham_chieu)) : '') +
    dong('Sao kê thẻ', h(d.the_khop) + (d.tien_the ? ', ' + money(d.tien_the) + ' đ' : '')) +
    dong('Máy soát', (d.soat || []).length ? '<span style="color:#b54708">' + h(d.soat.join(', ')) + '</span>' : '<span style="color:#067647">Đủ biên lai, khớp sao kê thẻ, số tiền khớp</span>') +
    dong('Ghi sổ', 'Vào bút toán tháng ở Đối soát chi phí Meta') +
    dong('Máy đọc từ', h(d.nguon || 'Chưa rõ')) +
    (d.nguoi_lap ? dong('Người lập', h(d.nguoi_lap) + (d.luc_lap ? ' · ' + h(d.luc_lap.slice(11, 16) + ' ' + ngayNgan(d.luc_lap.slice(0, 10))) : '')) : '') +
    (d.nguoi_duyet ? dong('Kế toán', h(d.nguoi_duyet) + (d.luc_duyet ? ' · ' + h(d.luc_duyet.slice(11, 16) + ' ' + ngayNgan(d.luc_duyet.slice(0, 10))) : '')) : '') +
    '</div>' +
    '<div class="sec">Biên lai của Meta</div><div class="card" style="padding:10px 12px">' +
    '<div style="display:flex;gap:8px;flex-wrap:wrap">' +
    (d.bien_lai ? '<button type="button" id="qmtXemBl" style="display:flex;align-items:center;min-height:44px;border:1.5px solid #a7f3d0;background:#ecfdf5;border-radius:12px;padding:0 12px;font:inherit;font-size:13.5px;color:#067647;font-weight:700">📄 Xem biên lai</button>'
      : '<span style="display:flex;align-items:center;min-height:44px;font-size:13.5px;color:#b42318;font-weight:700">Chưa có biên lai</span>') +
    '<a href="' + h(d.link_meta) + '" target="_blank" rel="noopener" style="display:flex;align-items:center;min-height:44px;border:1.5px solid #e5e7eb;background:#fff;border-radius:12px;padding:0 12px;font-size:13.5px;color:#121619;font-weight:700;text-decoration:none">Mở trên Meta</a>' +
    (sua || d.duoc_duyet ? '<button type="button" id="qmtTep" style="min-height:44px;border:1.5px solid #e5e7eb;background:#fff;border-radius:12px;padding:0 12px;font:inherit;font-size:13.5px;font-weight:700">' + (d.bien_lai ? 'Đổi biên lai' : 'Đính biên lai') + '</button>' : '') +
    '</div><div style="font-size:13px;color:#475467;margin-top:6px;line-height:1.45">Thư biên lai Meta về hộp hoadon@ thì máy tự đính. Chưa có thư thì bấm Mở trên Meta, tải PDF ở dòng giao dịch rồi bấm Đính biên lai.</div></div>' +
    '<div class="sec">Ghi chú</div>' +
    (sua ? '<textarea id="qmtGc" rows="2" placeholder="Ví dụ: chiến dịch Noel, Bûche" style="width:100%;box-sizing:border-box;min-height:56px;border:1px solid #d0d5dd;border-radius:12px;padding:10px 12px;font:inherit;font-size:14px">' + h(gcGiu != null ? gcGiu : d.ghi_chu) + '</textarea>'
      : '<div class="card" style="padding:11px 12px;font-size:14px;color:#374151">' + (d.ghi_chu ? h(d.ghi_chu) : 'Không có ghi chú') + '</div>');
  var nut = '';
  if (sua) nut = '<button class="btn" id="qmtGui" style="width:100%;min-height:50px;margin:0">' + (d.trang_thai === 'Trả lại' ? 'Gửi duyệt lại' : 'Gửi duyệt') + '</button>';
  else if (d.duoc_duyet) nut = '<div style="display:flex;gap:8px"><button class="btn gh" id="qmtTra" style="flex:1;min-height:50px;margin:0">Trả lại</button><button class="btn" id="qmtDuyet" style="flex:2;min-height:50px;margin:0">Duyệt</button></div>';
  b = frame(tieuDe, html, nut ? { footer: nut } : undefined);
  var xemBl = document.getElementById('qmtXemBl');
  if (xemBl) xemBl.onclick = function () { qmtXemBienLai(ten, xemBl, /\.pdf$/i.test(String(d.bien_lai || '')), tuQc); };
  var tep = document.getElementById('qmtTep');
  if (tep) tep.onclick = function () {
    var inp = document.createElement('input');
    inp.type = 'file'; inp.accept = 'application/pdf,image/*'; inp.style.display = 'none';
    inp.onchange = async function () {
      var f = inp.files && inp.files[0]; inp.remove(); if (!f) return;
      tep.disabled = true;
      try {
        var ma = await qmtUpTep(f); await api(QMT_P + 'gan_bien_lai', { ten: ten, tep: ma }); toast('Đã đính biên lai.');
        /* Codex #850: đã rời màn thì ô #qmtGc là của màn khác, không đọc (nháp của hồ sơ này
           đã được tự lưu lúc rời màn). */
        if (!conMan()) return;
        var gcO = document.getElementById('qmtGc');
        if (gcO) QMT_GC_GIU = { ten: ten, v: gcO.value };
        return qmtHoSo(ten, tuQc);
      }
      catch (e) { tep.disabled = false; toast(errMsg(e)); }
    };
    document.body.appendChild(inp); inp.click();
  };
  var gui = document.getElementById('qmtGui');
  if (gui) gui.onclick = async function () {
    gui.disabled = true;
    var gc = document.getElementById('qmtGc');
    try { await api('vagabond.meta_tru_the.lap_ho_so', { ten: ten, ghi_chu: gc ? gc.value : '' }); toast('Đã gửi kế toán duyệt.'); if (conMan()) return qmtHoSo(ten, tuQc); }
    catch (e) { gui.disabled = false; toast(errMsg(e)); }
  };
  var du = document.getElementById('qmtDuyet');
  if (du) du.onclick = async function () {
    if ((d.soat || []).length && !await xacNhan('Máy soát hồ sơ này còn: ' + d.soat.join(', ') + '. Vẫn duyệt?', 'Duyệt hồ sơ', 'Duyệt')) return;
    if (!(d.soat || []).length && !d.bien_lai && !await xacNhan('Hồ sơ này chưa có biên lai. Vẫn duyệt?', 'Duyệt hồ sơ', 'Duyệt')) return;
    du.disabled = true;
    try { await api(QMT_P + 'duyet', { ten: ten }); toast('Đã duyệt.'); if (conMan()) return qmtHoSo(ten, tuQc); }
    catch (e) { du.disabled = false; toast(errMsg(e)); }
  };
  var tr = document.getElementById('qmtTra');
  if (tr) tr.onclick = async function () {
    var ly = await hoiNhap('Lý do trả lại (Marketing sẽ thấy)', '', 'Trả lại hồ sơ');
    if (ly == null) return;
    if (!String(ly).trim()) return toast('Ghi lý do trả lại.');
    tr.disabled = true;
    try { await api(QMT_P + 'tra_lai', { ten: ten, ly_do: ly }); toast('Đã trả lại cho Marketing.'); if (conMan()) return qmtHoSo(ten, tuQc); }
    catch (e) { tr.disabled = false; toast(errMsg(e)); }
  };
}

/* Xem biên lai qua máy chủ (anh Việt 21/12/2026: link thẳng /private/files ra trang
   Forbidden vì app trên màn hình chính iPhone mở link ở khung không có phiên đăng nhập,
   và vai Giám đốc không có quyền đọc doctype). Máy kiểm quyền theo hồ sơ rồi trả ruột tệp:
   PDF mở thẻ mới, thư biên lai HTML hiện trong khung khoá chặt (không chạy script). */
async function qmtXemBienLai(ten, nut, laPdf, tuQc) {
  /* Codex #888: Safari iPhone chỉ cho mở cửa sổ ngay trong lúc chạm (xem 27-in-ngam.js).
     Biên lai PDF thì giữ cửa sổ NGAY khi bấm, tải xong mới gán địa chỉ. Trình duyệt vẫn
     chặn thì hiện sheet có nút Mở PDF (lần chạm mới). */
  var cua = null;
  if (laPdf) { try { cua = window.open('', '_blank'); } catch (e0) { cua = null; } }
  var dongCua = function () { try { if (cua && !cua.closed) cua.close(); } catch (e1) { /* bỏ qua */ } };
  if (nut) nut.disabled = true;
  var r;
  try { r = await api(QMT_P + (qvHieuLuc() && tuQc ? 'tai_bien_lai_qc' : 'tai_bien_lai'), { ten: ten }); }
  catch (e) { if (nut) nut.disabled = false; dongCua(); return toast(errMsg(e), 6000); }
  if (nut) nut.disabled = false;
  if (!r || !r.b64) { dongCua(); return toast('Máy không đọc được tệp biên lai này.', 5000); }
  var nhi = atob(r.b64), mang = new Uint8Array(nhi.length);
  for (var i = 0; i < nhi.length; i++) mang[i] = nhi.charCodeAt(i);
  var ov = document.createElement('div'); ov.className = 'sh';
  if (r.mime === 'application/pdf') {
    var url = URL.createObjectURL(new Blob([mang], { type: r.mime }));
    setTimeout(function () { URL.revokeObjectURL(url); }, 600000);
    if (cua && !cua.closed) { cua.location.href = url; return; }
    ov.innerHTML = '<div class="shb" style="padding:12px 12px calc(env(safe-area-inset-bottom,0px) + 12px)">' +
      '<b style="display:block;font-size:15px;margin-bottom:8px">Biên lai của Meta đã tải xong</b>' +
      '<a id="qmtMoPdf" href="' + url + '" target="_blank" rel="noopener" class="btn" style="display:flex;align-items:center;justify-content:center;min-height:48px;margin:0 0 8px;text-decoration:none">Mở PDF</a>' +
      '<button type="button" class="btn gh" data-n style="margin:0;width:100%;min-height:44px">Đóng</button></div>';
    document.body.appendChild(ov);
    ov.onclick = function (e) { if (e.target === ov || e.target.hasAttribute('data-n')) ov.remove(); };
    return;
  }
  dongCua();
  var dau = '<div style="display:flex;flex-direction:row;justify-content:space-between;align-items:center;gap:8px;margin-bottom:8px">' +
    '<b style="font-size:15px;overflow-wrap:anywhere">Biên lai của Meta</b>' +
    '<button type="button" class="btn gh" data-n style="margin:0;width:auto;min-height:44px;padding:0 16px">Đóng</button></div>';
  var anhUrl = '';
  var than;
  if (r.mime === 'text/html') {
    than = '<iframe sandbox="" referrerpolicy="no-referrer" title="Biên lai của Meta" style="width:100%;height:75vh;border:1px solid #e5e7eb;border-radius:12px;background:#fff"></iframe>';
  } else if (/^image\//.test(r.mime || '')) {
    anhUrl = URL.createObjectURL(new Blob([mang], { type: r.mime }));
    than = '<img src="' + anhUrl + '" alt="Biên lai của Meta" style="width:100%;max-height:75vh;object-fit:contain;border-radius:12px;background:#f2f4f7">';
  } else {
    return toast('Tệp biên lai không phải PDF hay ảnh. Bấm Đổi biên lai để đính lại PDF.', 6000);
  }
  ov.innerHTML = '<div class="shb" style="padding:12px 12px calc(env(safe-area-inset-bottom,0px) + 12px)">' + dau + than + '</div>';
  document.body.appendChild(ov);
  var khung = ov.querySelector('iframe');
  if (khung) khung.srcdoc = new TextDecoder('utf-8').decode(mang);
  ov.onclick = function (e) {
    if (e.target === ov || e.target.hasAttribute('data-n')) { ov.remove(); if (anhUrl) URL.revokeObjectURL(anhUrl); }
  };
}

/* ==========================================================================
   v958 GIẢM GIÁ FOOD APP (giam_gia_app.py, anh Việt 22/12/2026): món nên giảm trên GrabFood,
   ShopeeFood, giảm bao nhiêu thì còn lãi. Đợt nào cũng chờ giám đốc duyệt; duyệt xong Marketing
   tự cài trên app của sàn rồi bấm Đã cài. Máy chủ tính mọi số lãi, màn không tự tính.
   Hàm vẽ brf*, kmk* nằm ở 75-bai-dang.js.
   ========================================================================== */
var GGA_P = 'vagabond.giam_gia_app.', GGA_TEN = 'Giảm giá Food App';
var GGA = { tab: 'dx', kenh: '', merchant: '', nhom: '', tim: '', hien: 30, kq: null, tt: '', dkenh: '', khoang: '', dtim: '', trang: 1, f: null };
var GGA_NHOM = { giam: ['Nên giảm', 'g'], combo: ['Ghép combo', 'w'], giu: ['Giữ giá', 'n'], khong: ['Không giảm', 'r'], chua: ['Chưa đủ số', 'n'] };
var GGA_MAU = { 'Chờ giám đốc duyệt': 'w', 'Trả lại': 'r', 'Chờ cài trên sàn': 'w', 'Đã cài': 'g', 'Đã kết thúc': 'n', 'Quá hạn chưa cài': 'r', 'Đã huỷ': 'n' };

/* Địa chỉ /giam-gia-food-app?mo=<mã> từ tin Zalo: mở thẳng đúng đợt. THUẦN. */
function ggaMoTuDiaChi(tim, duong) {
  if (String(duong || '').replace(/\/+$/, '') !== '/giam-gia-food-app') return '';
  var mo = '';
  try { mo = String(new URLSearchParams(String(tim || '')).get('mo') || '').trim(); } catch (e) { return ''; }
  return /^[A-Za-z0-9-]{3,40}$/.test(mo) ? mo : '';
}
var GGA_MO = '', ggaKhoiPhuc = null;
try { GGA_MO = ggaMoTuDiaChi(location.search, location.pathname); } catch (eGgaMo) { GGA_MO = ''; }

/* Bỏ dấu để tìm. THUẦN. */
function ggaBoDau(s) { return String(s || "").toLowerCase().normalize("NFD").replace(/[\u0300-\u036f]/g, "").replace(/đ/g, "d"); }
function ggaTt(chu, mau) { return '<span class="st brf-tt ' + (mau || 'n') + '">' + h(chu) + '</span>'; }
function ggaSo(n) { return money(Math.round((+n || 0) * 10) / 10); }
/* Lãi tính từ phần đã đủ giá vốn: còn thiếu thì nói rõ bao nhiêu phần. THUẦN. */
function ggaDuVon(r) { return r.ban_du < r.ban ? 'Lãi tính từ ' + ggaSo(r.ban_du) + '/' + ggaSo(r.ban) + ' phần đã đủ giá vốn.' : ''; }
function ggaThem(t) { return t ? 'Thêm ' + t + '%' : 'Không cần'; }
function ggaKhoang(d) { return brfNgay(d.tu_ngay) + ' đến ' + brfNgay(d.den_ngay); }
function ggaTab(cho) {
  return '<div style="margin-bottom:12px">' + glThanh([{ ma: 'dx', chu: 'Đề xuất', dang: GGA.tab === 'dx' }, { ma: 'dot', chu: 'Các đợt giảm' + (cho ? ' (' + cho + ')' : ''), dang: GGA.tab === 'dot' }], 'data-ggatab') + '</div>';
}
function ggaBamTab(e) {
  var t = e.target.closest('[data-ggatab]');
  if (!t) return false;
  if (t.getAttribute('data-ggatab') !== GGA.tab) { GGA.tab = t.getAttribute('data-ggatab'); scrGga(); }
  return true;
}

/* ---------------- đề xuất theo món ---------------- */
async function scrGga() {
  if (qvChan('GIAMGIA', 'Marketing')) return;
  if (GGA_MO) {
    var mo = GGA_MO; GGA_MO = '';
    return go(function () { return scrGgaXem(mo); });
  }
  if (GGA.tab === 'dot') return ggaDot();
  var con = vgbManNay(scrGga), kq;
  kmkCss();
  brfTai(GGA_TEN, 'Đang tính lãi từng món...');
  try { kq = await api(GGA_P + 'de_xuat', { merchant: GGA.merchant, kenh: GGA.kenh }); }
  catch (e) { if (con() && qvLoi(e, 'Marketing')) return; if (con()) brfLoi(GGA_TEN, e, function () { scrGga(); }); return; }
  if (!con() || GGA.tab !== 'dx') return;
  GGA.kq = kq; GGA.merchant = kq.merchant; GGA.kenh = kq.kenh;
  ggaVe();
}
function ggaLocMon(ds, nhom, tim) {
  var q = ggaBoDau(tim || '').trim();
  return (ds || []).filter(function (r) { return locKhop(nhom, r.nhom) && (!q || ggaBoDau(r.ten + ' ' + r.item).indexOf(q) >= 0); });
}
function ggaMon(r, lap) {
  var n = GGA_NHOM[r.nhom] || GGA_NHOM.chua, b = (r.bang || []).filter(function (x) { return x.muc === r.muc; })[0];
  return '<div class="card" style="padding:14px"><div style="display:flex;flex-direction:row;gap:12px;align-items:flex-start">' + anhMon(r.anh) + '<div style="flex:1;min-width:0"><div class="brf-t">' + h(r.ten) + '</div>' +
    '<div style="margin-top:6px">' + ggaTt(r.muc ? n[0] + ' ' + r.muc + '%' : n[0], n[1]) + '</div>' +
    '<div class="brf-p">' + h([r.gia ? 'Giá ' + money(r.gia) + ' đ' : '', 'bán ' + ggaSo(r.ban) + ' phần', r.co_kho ? (r.ton === null ? 'chưa rõ tồn' : 'tồn ' + ggaSo(r.ton)) : ''].filter(Boolean).join(' · ')) + '</div></div></div>' +
    '<div style="font-size:14px;line-height:1.5;margin-top:8px">' + h(r.ly_do) + '</div>' +
    (r.du && ggaDuVon(r) ? '<div class="brf-g">' + h(ggaDuVon(r)) + '</div>' : '') +
    (b ? '<div class="kmk-2"><div>Lãi mỗi phần còn<b>' + money(b.lai) + ' đ</b></div><div>Bán thêm để không giảm lãi<b>' + h(ggaThem(b.them)) + '</b></div></div>' : '') +
    (r.dot ? '<button class="btn gh" data-ggaxem="' + h(r.dot.ma) + '" style="margin:12px 0 0;min-height:48px">Xem đợt giảm ' + r.dot.muc + '%: ' + h(r.dot.tt.toLowerCase()) + '</button>'
      : lap && (r.bang || []).length && r.nhom !== 'khong' ? '<button class="btn gh" data-ggalap="' + h(r.item) + '" style="margin:12px 0 0;min-height:48px">' + (r.muc ? 'Lập đợt giảm' : 'Tự chọn mức giảm') + '</button>' : '') + '</div>';
}
function ggaVe() {
  var kq = GGA.kq, dem = { tat_ca: 0 };
  ggaLocMon(kq.mon, '', GGA.tim).forEach(function (r) { dem.tat_ca++; dem[r.nhom] = (dem[r.nhom] || 0) + 1; });
  var ds = ggaLocMon(kq.mon, GGA.nhom, GGA.tim), cc = { ma: 'gga',
    ho: [{ k: 'nhom', nhieu: 1, ds: Object.keys(GGA_NHOM).map(function (k) { return { k: k, ten: GGA_NHOM[k][0] }; }), dem: dem, chon: GGA.nhom, tatCa: 'Mọi món', mau: '#0d9488' }], tim: { gt: GGA.tim, goiY: 'Tìm tên món' } };
  var dau = '<div class="card" style="padding:12px;display:flex;flex-direction:column;gap:10px">' +
    (kq.kenh_ds.length > 1 ? glThanh(kq.kenh_ds.map(function (k) { return { ma: k, chu: k, dang: k === kq.kenh }; }), 'data-ggakenh') : '') +
    (kq.cua_hang.length ? locGon([{ ten: 'Cửa hàng', phai: 1, html: kmHangChip(kq.cua_hang.map(function (c) { return ccNutChip('data-ggach="' + h(c.ma) + '"', h(c.ten), null, c.ma === kq.merchant, '#4338ca'); }).join('')) }]) : '') +
    '<div class="brf-g" style="margin:0">' + h(kq.so_ngay ? 'Số thật của ' + kq.so_ngay + ' ngày có báo cáo, tới ' + brfNgay(kq.den) + '. Đủ hoá đơn và giá vốn: ' + money(kq.so_don_du) + '/' + money(kq.so_don) + ' đơn. Lãi đã trừ phí sàn, thuế, giá vốn, chưa trừ quảng cáo. Mức giảm giữ lãi từ ' + kq.san + '% giá bán, không quá ' + kq.tran + '%.'
      : 'Chưa có báo cáo bán hàng của sàn trong 28 ngày qua. Báo cáo sàn gửi về hộp thư đối soát thì món tự hiện ở đây.') + '</div></div>';
  var html = ggaTab(kq.cho_duyet + kq.cho_cai) + dau + (kq.mon.length ? dsCongCu(cc) : '') + (ds.length ? ds.slice(0, GGA.hien).map(function (r) { return ggaMon(r, kq.lap); }).join('')
    : '<div class="emp"><div class="e1">🏷️</div><div class="e2">' + (kq.mon.length ? 'Không có món khớp. Bấm Mọi món hoặc xoá ô tìm.' : 'Chưa có món nào bán qua sàn này đã nối được hoá đơn.') + '</div></div>') +
    (ds.length > GGA.hien ? '<button class="btn gh" id="ggaThem" style="min-height:48px">Xem thêm ' + Math.min(30, ds.length - GGA.hien) + ' món</button>' : '');
  var b = frame(GGA_TEN, html);
  b.onclick = function (e) {
    var t;
    if (ggaBamTab(e)) return;
    if ((t = e.target.closest('[data-ggakenh]'))) { GGA.kenh = t.getAttribute('data-ggakenh'); GGA.merchant = ''; GGA.nhom = ''; GGA.hien = 30; return scrGga(); }
    if ((t = e.target.closest('[data-ggach]'))) { GGA.merchant = t.getAttribute('data-ggach'); GGA.nhom = ''; GGA.hien = 30; return scrGga(); }
    if ((t = e.target.closest('[data-ggaxem]'))) { var ma = t.getAttribute('data-ggaxem'); return go(function () { return scrGgaXem(ma); }); }
    if ((t = e.target.closest('[data-ggalap]'))) { var it = t.getAttribute('data-ggalap'), r = kq.mon.filter(function (x) { return x.item === it; })[0]; if (r) ggaMoLap(r, kq); }
  };
  brfNut(b, 'ggaThem', function () { GGA.hien += 30; ggaVe(); });
  dsCongCuNoi(b, cc, function (k, v) { if (k === 'nhom' || k === 'tim') { GGA[k] = v || ''; GGA.hien = 30; ggaVe(); } });
}

/* ---------------- lập, sửa đợt ---------------- */
function ggaMoLap(r, kq) {
  GGA.f = { ma: '', ban_luu: 0, khoa: Date.now().toString(36) + Math.random().toString(36).slice(2, 10), merchant: kq.merchant, kenh: kq.kenh, item: r.item, ten: r.ten, noi: kq.kenh + ' ' + (kq.cua_hang.filter(function (c) { return c.ma === kq.merchant; })[0] || {}).ten,
    mon: r, muc: r.muc || r.bang[0].muc, tu_ngay: brfCong(today(), 1), so_ngay: 5, ghi_chu: '' };
  ggaVaoLap();
}
function ggaMoSua(d) {
  var m = d.nay, co = m && (m.bang || []).length;
  if (!co) return baoTin('Món này hiện không còn mức giảm nào giữ đủ lãi nên không gửi lại được. Huỷ đợt này rồi chọn món khác.');
  GGA.f = { ma: d.name, ban_luu: d.ban_luu, khoa: '', merchant: d.merchant, kenh: d.kenh, item: d.item, ten: d.ten_mon, noi: d.kenh + ' ' + d.ten_cua_hang, mon: m, muc: m.bang.some(function (x) { return x.muc === d.muc; }) ? d.muc : m.bang[m.bang.length - 1].muc,
    tu_ngay: d.tu_ngay < today() ? today() : d.tu_ngay, so_ngay: [3, 5, 7].indexOf(d.so_ngay) >= 0 ? d.so_ngay : 5, ghi_chu: d.ghi_chu || '' };
  ggaVaoLap();
}
/* Khoá bản nháp: đợt đang sửa thì theo đợt, đợt mới thì theo cửa hàng và món. THUẦN. */
function ggaKhoaNhap(f) { return f.ma || f.merchant + '~' + f.item; }
function ggaVaoLap() { var k = ggaKhoaNhap(GGA.f); go(function () { return scrGgaLap(k); }); }
/* Bản nháp chỉ giữ lựa chọn và ghi chú. Lãi, tồn, mức được chọn luôn đọc lại từ máy chủ. THUẦN. */
function ggaNhap(f) { var r = {}; Object.keys(f).forEach(function (k) { if (k !== 'mon') r[k] = f[k]; }); return r; }
async function ggaDocMon(f, k) {
  var con = vgbManNay(scrGgaLap), m = null, d, tieu = f.ma ? 'Sửa đợt giảm giá' : 'Lập đợt giảm giá';
  brfTai(tieu, 'Đang đọc lại lãi và tồn...');
  try {
    if (f.ma) { d = await api(GGA_P + 'chi_tiet', { ma: f.ma }); m = d.nay; }
    else { d = await api(GGA_P + 'de_xuat', { merchant: f.merchant, kenh: f.kenh }); m = d.merchant === f.merchant ? d.mon.filter(function (r) { return r.item === f.item; })[0] : null; }
  } catch (e) { if (con() && qvLoi(e, 'Marketing')) return; if (con()) brfLoi(tieu, e, function () { scrGgaLap(k); }); return; }
  if (!con() || GGA.f !== f) return;
  if (!m || !(m.bang || []).length) {
    GGA.f = null;
    baoTin('Món này hiện không còn mức giảm nào giữ đủ lãi nên không lập tiếp được. Chọn món khác.');
    return go(function () { return scrGga(); }, true);
  }
  f.mon = m;
  if (!m.bang.some(function (x) { return x.muc === f.muc; })) { f.muc = m.bang[m.bang.length - 1].muc; toast('Giá vốn đã đổi, mức giảm cao nhất giờ là ' + f.muc + '%.', 4000); }
  if (f.tu_ngay < today()) f.tu_ngay = today();
  ggaVeLap(k);
}
/* Bảng so bây giờ với sau khi giảm. THUẦN. */
function ggaBang(m, x) {
  var hang = function (a, b, c, dau) { return '<div style="display:grid;grid-template-columns:1.25fr 1fr 1fr;gap:8px;padding:11px 0;' + (dau ? '' : 'border-top:1px solid #eaecf0;') + 'font-size:14px;align-items:center"><span style="color:#5a6070">' + a + '</span><span style="text-align:right">' + b + '</span><b style="text-align:right">' + c + '</b></div>'; };
  return hang('', 'Bây giờ', 'Sau khi giảm', 1) + hang('Giá khách trả', money(m.tra) + ' đ', money(x.gia) + ' đ') + hang('Lãi mỗi phần', money(m.lai_nay) + ' đ', money(x.lai) + ' đ') + hang('Bán mỗi tuần để lãi bằng nhau', ggaSo(m.tuan) + ' phần', money(x.tuan) + ' phần');
}
function scrGgaLap(k) {
  if (ggaKhoiPhuc) { GGA.f = ggaKhoiPhuc; ggaKhoiPhuc = null; }
  var f = GGA.f;
  if (!f || ggaKhoaNhap(f) !== k) return go(function () { return scrGga(); }, true);
  kmkCss();
  return f.mon ? ggaVeLap(k) : ggaDocMon(f, k);
}
function ggaVeLap(k) {
  var f = GGA.f, con = vgbManNay(scrGgaLap), tieu = f.ma ? 'Sửa đợt giảm giá' : 'Lập đợt giảm giá';
  var m = f.mon, x = m.bang.filter(function (b) { return b.muc === f.muc; })[0];
  var html = '<div class="card" style="padding:14px;display:flex;flex-direction:row;gap:12px;align-items:center">' + anhMon(m.anh) + '<div style="flex:1;min-width:0"><div class="brf-t">' + h(m.ten) + '</div><div class="brf-p">' + h([f.noi, m.co_kho && m.ton !== null ? 'tồn ' + ggaSo(m.ton) + ' phần' : ''].filter(Boolean).join(' · ')) + '</div></div></div>' +
    '<div class="card" style="padding:14px"><div class="brf-n">Giảm bao nhiêu</div><div class="brf-c">' + m.bang.map(function (b) { return posChipNut('data-ggam="' + b.muc + '"', b.muc + '%', f.muc === b.muc, false, '#0d9488'); }).join('') + '</div>' +
    '<div class="brf-g">' + (m.muc ? 'Hệ thống đề xuất ' + m.muc + '%. ' : '') + 'Mức làm lãi xuống quá thấp không hiện ra để chọn.</div><div style="margin-top:6px">' + ggaBang(m, x) + '</div></div>' +
    '<div class="card" style="padding:14px"><div class="brf-n">Ngày bắt đầu</div>' + brfOChon('ggaTu', kmkNgayNam(f.tu_ngay), 'Chọn ngày') +
    '<div class="brf-n">Số ngày chạy</div><div class="brf-c">' + [3, 5, 7].map(function (n) { return posChipNut('data-ggan="' + n + '"', n + ' ngày', f.so_ngay === n, false, '#0d9488'); }).join('') + '</div>' +
    '<div class="brf-g">Chạy ' + h(ggaKhoang({ tu_ngay: f.tu_ngay, den_ngay: brfCong(f.tu_ngay, f.so_ngay - 1) })) + '.</div>' +
    '<label class="brf-n" for="ggaGc" style="display:block">Ghi chú cho giám đốc <span>(nếu có)</span></label><textarea class="nt" id="ggaGc" rows="2" style="margin:0" placeholder="Ví dụ: đặt kèm đơn từ 150.000 đ">' + h(f.ghi_chu) + '</textarea></div>';
  var b = frame(tieu, html, { footer: '<button class="btn" id="ggaGui" style="margin:0">Gửi giám đốc duyệt</button>' });
  b.oninput = function () { var o = document.getElementById('ggaGc'); if (o) f.ghi_chu = o.value; };
  b.onclick = function (e) {
    var t;
    if ((t = e.target.closest('[data-ggam]'))) { f.muc = +t.getAttribute('data-ggam'); return scrGgaLap(k); }
    if ((t = e.target.closest('[data-ggan]'))) { f.so_ngay = +t.getAttribute('data-ggan'); return scrGgaLap(k); }
  };
  brfNut(b, 'ggaTu', function () { hoiNgay(f.tu_ngay, 'Ngày bắt đầu giảm').then(function (v) { if (!v || GGA.f !== f) return; if (v < today()) return toast('Chọn từ hôm nay trở đi.'); f.tu_ngay = v; if (con()) scrGgaLap(k); }); });
  brfNut(b, 'ggaGui', ggaGui);
}
async function ggaGui() {
  var f = GGA.f, d, con = vgbManNay();
  if (!f || GGA.dang) return;
  GGA.dang = 1; busy(true);
  try { d = await api('vagabond.giam_gia_app.gui', { ma: f.ma, ban_luu: f.ban_luu, khoa_tao: f.khoa, du_lieu: JSON.stringify({ merchant: f.merchant, item: f.item, muc: f.muc, so_ngay: f.so_ngay, tu_ngay: f.tu_ngay, ghi_chu: f.ghi_chu }) }); }
  catch (e) { busy(false); GGA.dang = 0; return baoTin(errMsg(e)); }
  busy(false); GGA.dang = 0;
  if (d.xung_dot && d.quyen.sua) {
    /* Chữ và mức đang chọn còn nguyên; bấm Gửi lần nữa là thay bản vừa đổi. */
    if (GGA.f === f) f.ban_luu = d.ban_luu;
    return baoTin('Đợt này vừa được đổi ở máy khác thành giảm ' + d.muc + '%, ' + ggaKhoang(d) + ', nên chưa gửi. Muốn thay bằng bản đang sửa thì bấm Gửi lần nữa.');
  }
  if (GGA.f === f) GGA.f = null;
  if (d.xung_dot) baoTin('Đợt này vừa được đổi ở máy khác, giờ là ' + d.trang_thai + ', nên không sửa được nữa.');
  else toast('Đã gửi giám đốc duyệt.');
  if (!con()) return;
  if (f.ma) return back();
  go(function () { return scrGgaXem(d.name); }, true);
}

/* ---------------- các đợt ---------------- */
function ggaDongDot(r) {
  return '<div class="brf-d" role="button" tabindex="0" data-phim="1" data-ggaxem="' + h(r.name) + '">' + anhMon(r.anh) + '<div style="flex:1;min-width:0"><div class="brf-t">' + h(r.ten_mon) + ', giảm ' + r.muc + '%</div>' +
    '<div style="margin-top:6px">' + ggaTt(r.trang_thai, GGA_MAU[r.trang_thai]) + '</div><div class="brf-p">' + h(ggaKhoang(r) + ' · ' + r.kenh + ' ' + r.ten_cua_hang) + '</div>' +
    '<div class="brf-p" style="margin-top:0">Lãi mỗi phần còn ' + money(r.lai || 0) + ' đ, bán thêm ' + (r.them || 0) + '% thì tổng lãi không giảm</div></div></div>';
}
async function ggaDot() {
  var con = vgbManNay(scrGga), kq;
  kmkCss();
  brfTai(GGA_TEN, 'Đang đọc các đợt giảm...');
  try { kq = await api(GGA_P + 'danh_sach', { trang_thai: GGA.tt, kenh: GGA.dkenh, khoang: GGA.khoang, tim: GGA.dtim, trang: GGA.trang }); }
  catch (e) { if (con() && qvLoi(e, 'Marketing')) return; if (con()) brfLoi(GGA_TEN, e, function () { scrGga(); }); return; }
  if (!con() || GGA.tab !== 'dot') return;
  var cc = { ma: 'ggad', ho: [
    { k: 'tt', nhieu: 1, ds: Object.keys(GGA_MAU).map(function (x) { return { k: x, ten: x }; }), dem: kq.dem_tt, chon: GGA.tt, tatCa: 'Mọi trạng thái', mau: '#0d9488' },
    { k: 'dkenh', ds: ['GrabFood', 'ShopeeFood'].map(function (x) { return { k: x, ten: x }; }), dem: kq.dem_kenh, chon: GGA.dkenh, tatCa: 'Mọi sàn' },
    { k: 'khoang', ds: [{ k: 'd30', ten: '30 ngày qua' }, { k: 'd90', ten: '90 ngày qua' }], chon: GGA.khoang, tatCa: 'Mọi ngày', mau: '#b45309' }], tim: { gt: GGA.dtim, goiY: 'Tìm tên món, cửa hàng' } };
  var loc = GGA.tt || GGA.dkenh || GGA.khoang || GGA.dtim;
  var html = ggaTab(0) + dsCongCu(cc) + (kq.ds.length ? '<div class="card" style="padding:2px 14px">' + kq.ds.map(ggaDongDot).join('') + '</div>'
    : '<div class="emp"><div class="e1">🏷️</div><div class="e2">' + (loc ? 'Không có đợt khớp bộ lọc. Bấm Mọi trạng thái, Mọi sàn, Mọi ngày hoặc xoá ô tìm.' : 'Chưa có đợt giảm nào. Bấm Đề xuất để xem món nên giảm rồi lập đợt đầu tiên.') + '</div></div>') +
    (kq.trang > 1 || kq.con_nua ? '<div class="brf-f" style="margin-top:10px"><button class="btn gh" id="ggaTruoc"' + (kq.trang > 1 ? '' : ' disabled') + '>Trang trước</button><button class="btn gh" id="ggaSau"' + (kq.con_nua ? '' : ' disabled') + '>Trang sau</button></div>' : '');
  var b = frame(GGA_TEN, html);
  b.onclick = function (e) {
    if (ggaBamTab(e)) return;
    var t = e.target.closest('[data-ggaxem]');
    if (t) { var ma = t.getAttribute('data-ggaxem'); go(function () { return scrGgaXem(ma); }); }
  };
  brfNut(b, 'ggaTruoc', function () { GGA.trang = Math.max(1, kq.trang - 1); scrGga(); });
  brfNut(b, 'ggaSau', function () { GGA.trang = kq.trang + 1; scrGga(); });
  dsCongCuNoi(b, cc, function (k, v) {
    k = k === 'tim' ? 'dtim' : k;
    if (k === 'tt' || k === 'dkenh' || k === 'khoang' || k === 'dtim') GGA[k] = v || '';
    GGA.trang = 1; scrGga();
  });
}

/* ---------------- một đợt ---------------- */
async function scrGgaXem(ma) {
  var con = vgbManNay(scrGgaXem), d;
  kmkCss();
  brfTai(GGA_TEN, 'Đang mở...');
  try { d = await api(GGA_P + 'chi_tiet', { ma: ma }); }
  catch (e) { if (con() && qvLoi(e, 'Marketing')) return; if (con()) brfLoi(GGA_TEN, e, function () { scrGgaXem(ma); }); return; }
  if (con()) ggaXemVe(d);
}
/* Số đã đổi từ lúc gửi: giá vốn tăng, món hết hàng. Rỗng là không có gì đáng báo. THUẦN. */
function ggaLech(d) {
  if (d.trang_thai !== 'Chờ giám đốc duyệt' && d.trang_thai !== 'Trả lại') return '';
  var n = d.nay, x = n && (n.bang || []).filter(function (b) { return b.muc === d.muc; })[0];
  if (!n || !n.du) return 'Hiện không đọc lại được giá vốn của món này, số bên dưới là số lúc gửi.';
  if (!x) return 'Tính lại hôm nay: giảm ' + d.muc + '% không còn giữ đủ mức lãi tối thiểu. Nên trả lại để chọn mức thấp hơn.';
  if (n.co_kho && n.ton !== null && n.ton <= 0) return 'Món này hiện hết hàng ở kho bán.';
  if (x.lai < d.so.lai * 0.95) return 'Tính lại hôm nay: lãi mỗi phần sau khi giảm còn ' + money(x.lai) + ' đ, thấp hơn lúc gửi.';
  return '';
}
function ggaKetQua(d) {
  var k = d.ket_qua;
  if (!k) return d.trang_thai === 'Đã cài' || d.trang_thai === 'Đã kết thúc' ? '<div class="card" style="padding:14px"><div class="brf-n">Kết quả</div><div style="font-size:14px;line-height:1.5">Chưa có báo cáo của sàn cho ngày chạy đợt này. Báo cáo về thì số bán tự hiện.</div></div>' : '';
  return '<div class="card" style="padding:14px"><div class="brf-n">Kết quả' + (k.so_ngay < k.tong_ngay ? ' <span>(mới có ' + k.so_ngay + '/' + k.tong_ngay + ' ngày báo cáo)</span>' : '') + '</div>' +
    '<div class="kmk-2"><div>Bán được<b>' + ggaSo(k.ban) + ' phần</b></div><div>Bình thường bán<b>' + ggaSo(k.thuong) + ' phần</b></div></div>' +
    '<div class="brf-t" style="margin-top:12px;color:' + (k.hon === null ? '#4b5563' : k.hon >= 0 ? '#0b6b36' : '#a82626') + '">' + (k.hon === null ? 'Mới đủ giá vốn ' + ggaSo(k.ban_du) + '/' + ggaSo(k.ban) + ' phần nên chưa so được lãi.' : (k.hon >= 0 ? 'Lãi hơn ' : 'Lãi kém ') + money(Math.abs(k.hon)) + ' đ so với không giảm') + '</div></div>';
}
function ggaXemVe(d) {
  var q = d.quyen, s = d.so || {}, lech = ggaLech(d), qua = d.trang_thai === 'Chờ giám đốc duyệt' && d.tu_ngay < today();
  var html = '<div class="card" style="padding:14px"><div style="display:flex;flex-direction:row;gap:12px;align-items:flex-start">' + anhMon(d.anh) + '<div style="flex:1;min-width:0"><div class="brf-t" style="font-size:17px">' + h(d.ten_mon) + ', giảm ' + d.muc + '%</div>' +
    '<div style="margin-top:6px">' + ggaTt(d.trang_thai, GGA_MAU[d.trang_thai]) + '</div></div></div>' +
    '<div class="brf-p" style="margin-top:10px">' + h(d.kenh + ' ' + d.ten_cua_hang) + '<br>' + h(ggaKhoang(d) + ', ' + d.so_ngay + ' ngày') + '<br>' + h(d.ten_lap + ' lập' + (d.ten_duyet ? ', ' + d.ten_duyet + ' duyệt' : '')) + '</div>' +
    (d.ghi_chu ? '<div style="font-size:14px;line-height:1.5;margin-top:8px;white-space:pre-line;overflow-wrap:anywhere">' + h(d.ghi_chu) + '</div>' : '') +
    (d.trang_thai === 'Trả lại' ? '<div style="font-size:14px;line-height:1.5;margin-top:8px;color:#a82626;overflow-wrap:anywhere">Lý do trả lại: ' + h(d.ly_do_tra) + '</div>' : '') +
    (d.ly_do_huy ? '<div style="font-size:14px;line-height:1.5;margin-top:8px;overflow-wrap:anywhere">' + (d.trang_thai === 'Đã huỷ' ? 'Lý do huỷ: ' : 'Lý do dừng sớm: ') + h(d.ly_do_huy) + '</div>' : '') + '</div>' +
    (lech ? '<div class="card" style="padding:12px 14px;background:#fffaeb;border:1.5px solid #fedf89"><div style="font-size:14px;color:#7a2e0e;line-height:1.5">' + h(lech) + '</div></div>' : '') +
    (qua ? '<div class="card" style="padding:12px 14px;background:#fffaeb;border:1.5px solid #fedf89"><div style="font-size:14px;color:#7a2e0e;line-height:1.5">Ngày bắt đầu đã qua. Duyệt bây giờ thì đợt chạy ' + h(ggaKhoang({ tu_ngay: today(), den_ngay: brfCong(today(), d.so_ngay - 1) })) + '.</div></div>' : '') +
    (q.cai ? '<div class="card" style="padding:14px;border:1.5px solid #0d9488"><div class="brf-n">Việc của Marketing</div><div style="font-size:15px;line-height:1.6">1. Mở app ' + h(d.kenh === 'GrabFood' ? 'GrabMerchant' : 'ShopeeFood Partner') + ', tạo khuyến mãi giảm ' + d.muc + '% cho món này.<br>2. Đặt đúng ngày ' + h(ggaKhoang(d)) + ' để sàn tự tắt.<br>3. Quay lại đây bấm Đã cài.</div></div>' : '') +
    ggaKetQua(d) +
    '<div class="card" style="padding:14px"><div class="brf-n">Số lúc gửi duyệt</div>' + ggaBang({ tra: s.gia_nay, lai_nay: s.lai_nay, tuan: Math.round((s.ban_ngay || 0) * 70) / 10 }, s) +
    '<div class="brf-g">Bán ' + ggaSo(s.ban) + ' phần trong ' + (s.so_ngay_doc || 0) + ' ngày có báo cáo. ' + (ggaDuVon(s) ? ggaDuVon(s) + ' ' : '') + (s.them ? 'Phải bán thêm ' + s.them + '% thì tổng lãi mới bằng bây giờ.' : '') + '</div></div>' +
    '<div class="card" style="padding:14px"><div class="brf-n">Nhật ký (' + d.nhat_ky.length + ')</div>' + kmkGon(d.nhat_ky.map(function (x) { return '<div class="brf-r"><div class="nd">' + h(x.chu) + '<div class="brf-g" style="margin-top:2px">' + h(brfNgay(x.luc) + ' ' + String(x.luc || '').slice(11, 16) + ' · ' + x.nguoi) + '</div></div></div>'; }), 'dòng') + '</div>' +
    (q.sua && !q.duyet || q.huy || q.dung ? '<div class="brf-f">' + (q.sua && d.trang_thai !== 'Trả lại' ? '<button class="btn gh" id="ggaSua">Sửa</button>' : '') + (q.huy ? '<button class="btn gh" id="ggaHuy">Huỷ đợt</button>' : '') + (q.dung ? '<button class="btn gh" id="ggaDung">Dừng sớm</button>' : '') + '</div>' : '');
  var chan = q.duyet ? '<div class="brf-f"><button class="btn gh" id="ggaTra">Trả lại</button><button class="btn" id="ggaDuyet">Duyệt giảm ' + d.muc + '%</button></div>'
    : q.cai ? '<button class="btn" id="ggaCai" style="margin:0">Đã cài trên ' + h(d.kenh) + '</button>' : q.sua && d.trang_thai === 'Trả lại' ? '<button class="btn" id="ggaSua" style="margin:0">Sửa và gửi lại</button>' : '';
  var b = frame(GGA_TEN, html, chan ? { footer: chan } : null);
  brfNut(b, 'ggaSua', function () { ggaMoSua(d); });
  brfNut(b, 'ggaDuyet', function () { ggaLam(d, 'duyet', {}, 'Đã duyệt, Marketing sẽ cài trên ' + d.kenh + '.'); });
  brfNut(b, 'ggaTra', function () { ggaHoi(d, 'tra_lai', 'Trả lại đợt giảm giá', 'Cần sửa gì', 'Đã trả lại.'); });
  brfNut(b, 'ggaHuy', function () { ggaHoi(d, 'huy', 'Huỷ đợt giảm giá', 'Vì sao huỷ', 'Đã huỷ đợt.'); });
  brfNut(b, 'ggaDung', function () { ggaHoi(d, 'dung_som', 'Dừng sớm đợt giảm giá', 'Vì sao dừng (nhớ tắt khuyến mãi trên ' + d.kenh + ')', 'Đã ghi dừng sớm. Nhớ tắt khuyến mãi trên ' + d.kenh + '.'); });
  brfNut(b, 'ggaCai', async function () {
    if (await xacNhan('Trên ' + d.kenh + ' đã có khuyến mãi giảm ' + d.muc + '% cho ' + d.ten_mon + ', ' + ggaKhoang(d) + '?', 'Đã cài trên sàn', 'Đã cài đúng')) ggaLam(d, 'da_cai', {}, 'Đã ghi. Hết đợt, số bán tự hiện ở đây.');
  });
}
async function ggaHoi(d, ham, tieu, nhan, xong) {
  var con = vgbManNay(), ly = await hoiChu(tieu, nhan, '', { nhieu_dong: 1 });
  if (ly === null || ly === undefined || !con()) return;
  if (String(ly).trim().length < 3) return toast('Ghi ngắn lý do.');
  ggaLam(d, ham, { ly_do: ly }, xong);
}
async function ggaLam(d, ham, them, xong) {
  if (GGA.dang) return;
  var con = vgbManNay(), r;
  GGA.dang = 1; busy(true);
  try { r = await api(GGA_P + ham, Object.assign({ ma: d.name, ban_luu: d.ban_luu }, them)); }
  catch (e) { busy(false); GGA.dang = 0; return baoTin(errMsg(e)); }
  busy(false); GGA.dang = 0;
  if (r.xung_dot) baoTin('Đợt này vừa được đổi ở máy khác nên chưa ghi. Xem lại số mới rồi bấm lại.');
  else toast(xong, 3000);
  if (con()) ggaXemVe(r);
}
