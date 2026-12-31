/* ---------- v662 Đơn giao của quầy (WEBORDER, anh Việt chốt 15/11/2026) ----------
   Khách đặt qua tab Tại quầy trên trang chủ, chọn giao tận nơi hoặc tự lấy và
   TRẢ TRƯỚC. Tiền về thì đơn hiện ở dải chờ trên mọi màn (66-goi-mon-tai-ban.js,
   "N đơn giao đã trả tiền chờ xác nhận") và ở màn này. Thu ngân:
     1. Xác nhận, chọn hẹn 10, 15, 20 phút: máy lập phiếu tạm tính ở quầy (món,
        phí giao, phần giảm) để chốt bằng đúng cách khách đã trả.
     2. Hoặc Từ chối kèm lý do: đơn đã trả thì máy báo kế toán hoàn tiền.
     3. Đóng gói xong: Xem giá rồi Gọi xe GreenSM (đơn giao tận nơi).
     4. Khách nhận rồi: Đã giao xong.
   Đơn giao của quầy KHÔNG nằm trong màn Vận đơn của Sales (anh Việt: tách riêng
   theo điểm bán). Máy chủ: vagabond/don_quay.py. */

var DQ = null, DQ_DIEM = '', DQ_LOI = '';
/* Codex #573 (AGENTS.md 2b.3, 2b.5, 2b.6): ba hàng chip (trạng thái có đếm số,
   cách nhận, khoảng ngày), ô tìm nhanh, thẻ tóm tắt bấm số là lọc, thanh
   "Tổng theo bộ lọc". Lọc và tìm chạy trên máy, không gọi lại máy chủ. */
var DQ_TT = '', DQ_CACH = '', DQ_TIM = '', DQ_NGAY = 1;
var DQ_MAU = { 'Chờ quầy xác nhận': ['#fff7ed', '#9a3412', 'Chờ xác nhận'], 'Đã xác nhận': ['#E4F9FD', '#0B7C93', 'Đang làm'],
  'Đã gọi xe': ['#eef2ff', '#3730a3', 'Đã gọi xe'], 'Đã giao': ['#e9f8ef', '#0b7a3b', 'Đã giao'], 'Từ chối': ['#fdecec', '#9b1c1c', 'Từ chối'] };
var DQ_NHOM = [['', 'Tất cả'], ['Chờ quầy xác nhận', 'Chờ xác nhận'], ['Đã xác nhận', 'Đang làm'], ['Đã gọi xe', 'Đã gọi xe'],
  ['Đã giao', 'Đã giao'], ['Từ chối', 'Từ chối']];
var DQ_CACH_DS = [['', 'Mọi cách nhận'], ['giao', 'Giao tận nơi'], ['lay', 'Tự lấy tại quầy']];
var DQ_NGAY_DS = [[1, '24 giờ qua'], [7, '7 ngày qua']];

/* THUẦN: tiền dạng 120.000 đ. */
function dqTien(n) { return (n === null || n === undefined) ? 'chưa rõ' : money(Number(n) || 0) + ' đ'; }
/* THUẦN: các nút việc được làm ở trạng thái này (trùng don_quay.CHUYEN của máy chủ). */
function dqViec(x) {
  if (x.tt === 'Chờ quầy xác nhận') return ['xac_nhan', 'tu_choi'];
  if (x.tt === 'Đã xác nhận') return x.tu_lay ? ['xong'] : ['goi_xe', 'xong'];
  /* v727: tài xế huỷ mà máy chưa thấy (tài xế gọi báo) thì quầy tự bấm. */
  if (x.tt === 'Đã gọi xe') return ['tx_huy', 'xong'];
  return [];
}
/* THUẦN: chữ thường bỏ dấu để tìm (gõ "lan" ra "Lân", "le loi" ra "Lê Lợi"). */
function dqBoDau(s) {
  return String(s || '').toLowerCase().normalize('NFD').replace(/[̀-ͯ]/g, '').replace(/đ/g, 'd');
}
/* THUẦN: đơn khớp bộ lọc trạng thái, cách nhận và chữ tìm (mã đơn, tên, số, địa chỉ, món). */
function dqLoc(ds, tt, cach, tim) {
  var q = dqBoDau(tim).trim(), so = String(tim || '').replace(/\D/g, '');
  var chiSo = /^[\d\s+.-]+$/.test(String(tim || '').trim());
  return (ds || []).filter(function (x) {
    if (!locKhop(tt, x.tt)) return false;
    if (cach === 'giao' && x.tu_lay) return false;
    if (cach === 'lay' && !x.tu_lay) return false;
    if (!q) return true;
    if (chiSo && so.length >= 3 && String(x.sdt || '').replace(/\D/g, '').indexOf(so) >= 0) return true;
    var chu = dqBoDau([x.ma, x.ten, x.dia_chi, (x.mon || []).map(function (d) { return d.ten; }).join(' ')].join(' '));
    return q.split(/\s+/).every(function (t) { return chu.indexOf(t) >= 0; });
  });
}
/* THUẦN: số đơn theo trạng thái ('' là tổng) và tổng tiền đã thu. */
function dqDem(ds) {
  var d = { '': 0 };
  (ds || []).forEach(function (x) { d[''] += 1; d[x.tt] = (d[x.tt] || 0) + 1; });
  return d;
}
function dqTong(ds) {
  return (ds || []).reduce(function (a, x) { a.so += 1; a.tien += x.tt === 'Từ chối' ? 0 : (Number(x.da_thu) || 0); return a; }, { so: 0, tien: 0 });
}
/* Chip chung của app (posChipNut) nhưng cao đủ 44 điểm cho ngón tay. */
function dqChip(attr, chu, chon) {
  return posChipNut(attr, chu, chon, false, '#0B7C93').replace('line-height:1.2"', 'line-height:1.2;min-height:44px"');
}

async function scrDonGiaoQuay(diem) {
  if (diem) DQ_DIEM = diem;
  if (!DQ_DIEM && typeof posQuay !== 'undefined' && posQuay) DQ_DIEM = posQuay.ma || '';
  var conMan = vgbManNay(scrDonGiaoQuay);
  busy(true);
  var kq = null, loi = '';
  try { kq = await api('vagabond.don_quay.danh_sach', { diem: DQ_DIEM, ngay: DQ_NGAY }); }
  catch (e) { loi = (e && e.message) || ''; }
  busy(false);
  /* Lượt mở cũ về muộn (đã đổi ngày, đổi điểm hay sang màn khác): không ghi
     đè danh sách đang hiện, không vẽ (vgbManNay, phần 01). */
  if (!conMan()) return;
  DQ_LOI = loi;
  if (!loi) DQ = kq;
  if (DQ && DQ.diem) DQ_DIEM = DQ.diem;
  dqVe();
}

function dqThe(x) {
  /* v727 (Felix 07/12/2026): tài xế GreenSM huỷ chuyến: chip đỏ, nút Tìm tài xế mới. */
  var m = x.tx_huy ? ['#fdecec', '#9b1c1c', 'Tài xế đã huỷ'] : (DQ_MAU[x.tt] || ['#f6f8fc', '#4a5061', x.tt]);
  var mon = (x.mon || []).map(function (d) {
    return '<div style="display:flex;align-items:center;gap:8px;font-size:14px;line-height:1.45;margin:3px 0">' + anhMon(d.anh) +
      '<b style="flex:none;min-width:26px">' + d.sl + '×</b><span style="min-width:0">' + h(d.ten) +
      (d.tc ? ' <small style="color:#6b7280">· ' + h(d.tc) + '</small>' : '') + ((d.tp || []).length ? ' <small style="color:#6b7280">+ ' + h(d.tp.join(', ')) + '</small>' : '') + '</span></div>';
  }).join('');
  var nut = dqViec(x).map(function (v) {
    if (v === 'xac_nhan') return '<button class="btn" data-dqxn="' + h(x.ma) + '" style="flex:1;min-height:48px">Xác nhận</button>';
    if (v === 'tu_choi') return '<button class="btn gh" data-dqtc="' + h(x.ma) + '" style="flex:1;min-height:48px">Từ chối</button>';
    if (v === 'goi_xe') return '<button class="btn" data-dqxe="' + h(x.ma) + '" style="flex:1;min-height:48px">' + (x.tx_huy ? 'Tìm tài xế mới' : 'Gọi xe GreenSM') + '</button>';
    if (v === 'tx_huy') return '<button class="btn gh" data-dqtxhuy="' + h(x.ma) + '" data-dqgsm="' + h(x.gsm || '') + '" style="flex:1;min-height:48px">Tài xế báo huỷ</button>';
    return '<button class="btn gh" data-dqxong="' + h(x.ma) + '" style="flex:1;min-height:48px">Đã giao xong</button>';
  }).join('');
  return '<div class="card" data-dq="' + h(x.ma) + '" style="padding:12px 13px;margin-bottom:10px' + (x.tx_huy ? ';border:1.5px solid #fca5a5' : '') + '">' +
    '<div style="display:flex;align-items:center;gap:8px;margin-bottom:6px"><b style="flex:1;font-size:15.5px;min-width:0;overflow-wrap:anywhere">' + h(x.ten) + ' · ' + h(x.ma) + '</b>' +
    '<span style="flex:none;background:' + m[0] + ';color:' + m[1] + ';font-weight:700;font-size:13px;border-radius:999px;padding:4px 10px">' + h(m[2]) + '</span></div>' +
    '<div style="font-size:13.5px;color:#4a5061;line-height:1.5;margin-bottom:6px">' + (x.tu_lay ? 'Khách tự lấy tại quầy' : 'Giao tới: ' + h(x.dia_chi)) +
    ' · <a href="tel:' + h(x.sdt) + '" style="color:#0B7C93">' + h(x.sdt) + '</a> · đặt lúc ' + h(String(x.luc).slice(11, 16)) +
    (x.hen ? ' · hẹn ' + x.hen + ' phút' : '') + '</div>' +
    (x.tx_huy ? '<div data-dqtxbao="1" style="font-size:13.5px;color:#9b1c1c;background:#fdecec;border-radius:8px;padding:7px 10px;margin-bottom:6px;line-height:1.45">' +
      'Tài xế GreenSM đã huỷ chuyến. Bấm Tìm tài xế mới để gọi xe khác.</div>' : '') + mon +
    (x.ghi_chu ? '<div style="font-size:13px;color:#93370d;background:#fef0c7;border-radius:8px;padding:6px 9px;margin-top:6px">' + h(x.ghi_chu) + '</div>' : '') +
    /* v727 (Felix 07/12/2026): khách xin hoá đơn công ty trên web; phiếu tạm tính đã mang sẵn. */
    (x.xhd ? '<div data-dqxhd="1" style="display:flex;align-items:center;gap:8px;flex-wrap:wrap;font-size:13.5px;line-height:1.45;margin-top:6px">' +
      '<span style="flex:none;background:#E4F9FD;color:#0B7C93;font-weight:700;font-size:13px;border-radius:999px;padding:4px 10px">Xuất HĐ công ty</span>' +
      '<span style="min-width:0;overflow-wrap:anywhere">' + h(x.xhd.ten) + (x.xhd.mst ? ' · MST ' + h(x.xhd.mst) : ' · không có mã số thuế') + '</span></div>' : '') +
    '<div style="font-size:13.5px;margin-top:8px;line-height:1.5">Đã trả ' + dqTien(x.da_thu) + ' qua ' + h(x.cach_thu || 'chuyển khoản') +
    (x.tu_lay ? '' : ' · phí giao ' + (x.mien_phi ? 'miễn phí' : dqTien(x.phi))) + (x.giam ? ' · giảm ' + dqTien(x.giam) : '') + '</div>' +
    (x.gsm_link ? '<div style="margin-top:6px"><a href="' + h(x.gsm_link) + '" target="_blank" rel="noopener" style="color:#0B7C93;font-weight:700;font-size:14px;display:inline-flex;align-items:center;min-height:44px">Theo dõi tài xế ↗</a></div>' : '') +
    (x.bill ? '<button data-dqbill="' + h(x.bill) + '" style="border:0;background:none;color:#0B7C93;font-weight:700;font-size:14px;min-height:44px;padding:0;cursor:pointer">Mở phiếu tạm tính ' + h(x.bill) + '</button>' : '') +
    (x.tt === 'Từ chối' ? '<div style="font-size:13px;color:#9b1c1c;margin-top:4px">Lý do: ' + h(x.ly_do) + (x.can_hoan ? ' · đã báo kế toán hoàn tiền' : '') + '</div>' : '') +
    (nut ? '<div style="display:flex;gap:8px;margin-top:10px">' + nut + '</div>' : '') + '</div>';
}

/* Phần danh sách (vẽ lại riêng khi gõ tìm để ô tìm không mất con trỏ). */
function dqDanhSach() {
  var ds = (DQ && DQ.ds) || [];
  var loc = dqLoc(ds, DQ_TT, DQ_CACH, DQ_TIM);
  var dangLoc = !!(DQ_TT || DQ_CACH || String(DQ_TIM || '').trim());
  var tg = dqTong(loc);
  var thanh = dangLoc ? '<div style="background:#E4F9FD;border-radius:10px;padding:9px 12px;margin:0 0 10px;font-size:13.5px;color:#0B5566">' +
    'Tổng theo bộ lọc: <b>' + tg.so + '</b> đơn · đã thu <b>' + dqTien(tg.tien) + '</b></div>' : '';
  if (!ds.length) return '<div class="emp"><div class="e1">✅</div><div>Chưa có đơn giao nào trong ' +
    (DQ_NGAY === 7 ? '7 ngày qua' : '24 giờ qua') + '. Đơn khách đã trả tiền sẽ hiện ở đây.</div></div>';
  if (!loc.length) return thanh + '<div class="emp"><div class="e1">🔎</div><div>Không có đơn khớp bộ lọc. Bấm chip Tất cả hoặc xoá chữ trong ô tìm.</div></div>';
  var dang = loc.filter(function (x) { return ['Đã giao', 'Từ chối'].indexOf(x.tt) < 0; });
  var xong = loc.filter(function (x) { return ['Đã giao', 'Từ chối'].indexOf(x.tt) >= 0; });
  return thanh + dang.map(dqThe).join('') +
    (xong.length ? '<div class="sec">Đã giao hoặc từ chối</div>' + xong.map(dqThe).join('') : '');
}

function dqVe() {
  var ds = (DQ && DQ.ds) || [];
  var dem = dqDem(ds), tg = dqTong(ds);
  var html;
  if (DQ_LOI && !DQ) {
    html = '<div class="card" style="padding:14px;font-size:14px;line-height:1.55;color:#9b1c1c">Chưa tải được đơn giao: ' + h(DQ_LOI) +
      '. Kiểm mạng rồi bấm Tải lại; vẫn không được thì báo quản lý.</div>';
  } else {
    html = '<div class="card" style="padding:12px 14px;font-size:13.5px;color:#4a5061;line-height:1.5">' +
      'Khách đặt qua tab Tại quầy trên trang chủ và đã trả online. Xác nhận thì máy lập phiếu tạm tính để chốt bằng đúng cách khách đã trả; đóng gói xong bấm Gọi xe GreenSM. ' +
      'Sales thấy các đơn này ở màn Đơn hàng, quầy xử lý ở đây.</div>' +
      /* Thẻ tóm tắt: tổng số đơn, tiền đã thu; bấm số từng trạng thái là lọc. */
      '<div class="card" style="padding:12px 14px"><div style="font-size:13px;color:#4a5061">' + (DQ_NGAY === 7 ? '7 ngày qua' : '24 giờ qua') + '</div>' +
      '<div style="font-size:20px;font-weight:800;margin:2px 0 8px">' + tg.so + ' đơn · ' + dqTien(tg.tien) + '</div>' +
      '<div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(96px,1fr));gap:6px">' + DQ_NHOM.slice(1).map(function (n) {
        var mu = DQ_MAU[n[0]];
        return '<button data-dqtt="' + h(n[0]) + '" style="min-height:52px;border:1.5px solid ' + (DQ_TT === n[0] ? mu[1] : '#e5e7eb') + ';background:' + mu[0] +
          ';border-radius:10px;padding:6px 8px;text-align:left;cursor:pointer"><b style="display:block;font-size:17px;color:' + mu[1] + '">' + (dem[n[0]] || 0) +
          '</b><span style="font-size:13px;color:#374151">' + h(n[1]) + '</span></button>';
      }).join('') + '</div></div>' +
      locGonThe([{ ten: 'Trạng thái', tap: DQ_TT, html: kmHangChip(DQ_NHOM.map(function (n) { return dqChip('data-dqtt="' + h(n[0]) + '"', h(n[1]) + ' <b>' + (dem[n[0]] || 0) + '</b>', DQ_TT === n[0]); }).join('')) },
        { ten: 'Cách nhận', html: kmHangChip(DQ_CACH_DS.map(function (n) { return dqChip('data-dqcach="' + n[0] + '"', h(n[1]), DQ_CACH === n[0]); }).join('')) },
        { ten: 'Khoảng ngày', ngay: 1, html: kmHangChip(DQ_NGAY_DS.map(function (n) { return dqChip('data-dqngay="' + n[0] + '"', h(n[1]), DQ_NGAY === n[0]); }).join('')) },
        { ten: 'Điểm bán', phai: 1, html: ((DQ && DQ.cac_diem) || []).length > 1 ? kmHangChip(DQ.cac_diem.map(function (d) { return dqChip('data-dqdiem="' + h(d.ma) + '"', h(d.ten), d.ma === DQ_DIEM); }).join('')) : '' }]) +
      '<div class="card" style="padding:10px 12px;margin-top:10px"><input class="tin" id="dqTim" style="min-height:44px;font-size:15px" placeholder="Tìm mã đơn, tên khách, số điện thoại, địa chỉ, món" value="' + h(DQ_TIM) + '"></div>' +
      '<div id="dqDs">' + dqDanhSach() + '</div>';
  }
  /* v664: nút Chọn chuông cạnh Tải lại, mở bảng chọn tiếng chuông của máy này (77-chuong-mau.js). */
  var b = frame('Đơn giao của quầy · ' + h((DQ && DQ.ten_diem) || DQ_DIEM), (typeof vgbCapMan === 'function' ? vgbCapMan('DGQ') : '') + html, { footer: '<div style="display:flex;gap:8px">' +
    '<button class="btn gh" id="dqTai" style="flex:1">Tải lại</button><button class="btn gh" id="dqChuong" style="flex:1">🎵 Chọn chuông</button></div>' });
  b.addEventListener('click', dqBam);
  b.addEventListener('input', function (e) {
    if (!e.target || e.target.id !== 'dqTim') return;
    DQ_TIM = e.target.value;
    var o = document.getElementById('dqDs'); if (o) o.innerHTML = dqDanhSach();
  });
  var t = document.getElementById('dqTai');
  if (t) t.onclick = function () { scrDonGiaoQuay(); };
  var ch = document.getElementById('dqChuong');
  if (ch) ch.onclick = function () { if (typeof gmbMoChonChuong === 'function') gmbMoChonChuong(); };
}

function dqMoHop(tieuDe, chon, nhan, laDo, xong) {
  var duoc = '', hop = document.createElement('div'); hop.className = 'sh';
  function ve() {
    hop.innerHTML = '<div class="shb" style="padding:18px 16px calc(env(safe-area-inset-bottom,0px) + 16px)">' +
      '<div style="font-size:17.5px;font-weight:700;margin-bottom:10px">' + h(tieuDe) + '</div>' +
      '<div style="display:flex;flex-wrap:wrap;gap:8px;margin-bottom:14px">' + chon.map(function (c) {
        return posChipNut('data-dqchon="' + h(c[0]) + '"', h(c[1]), duoc === String(c[0]), false, laDo ? '#b91c1c' : '#0B7C93');
      }).join('') + '</div>' +
      '<button class="btn' + (laDo ? ' dg' : '') + '" data-dqok="1"' + (duoc ? '' : ' disabled style="opacity:.5"') + '>' + h(nhan) + '</button>' +
      '<button class="btn gh" data-dqhuy="1" style="margin-top:9px">Quay lại</button></div>';
  }
  ve();
  document.body.appendChild(hop);
  hop.onclick = async function (e) {
    if (e.target === hop || e.target.closest('[data-dqhuy]')) return hop.remove();
    var c = e.target.closest('[data-dqchon]');
    if (c) { duoc = c.getAttribute('data-dqchon'); return ve(); }
    if (!e.target.closest('[data-dqok]') || !duoc) return;
    hop.remove();
    await xong(duoc);
  };
}

async function dqGoi(ham, than, cau) {
  busy(true);
  try { var kq = await api('vagabond.don_quay.' + ham, than); busy(false); if (cau) toast(cau); return kq; }
  catch (e) { busy(false); toast(e.message || 'Chưa làm được, tải lại danh sách rồi thử lại.'); return null; }
  finally { scrDonGiaoQuay(); }
}

async function dqBam(e) {
  var x;
  if ((x = e.target.closest('[data-dqdiem]'))) return scrDonGiaoQuay(x.getAttribute('data-dqdiem'));
  if ((x = e.target.closest('[data-dqtt]'))) { var tt = x.getAttribute('data-dqtt'); DQ_TT = DQ_TT === tt ? '' : tt; return dqVe(); }
  if ((x = e.target.closest('[data-dqcach]'))) { DQ_CACH = x.getAttribute('data-dqcach'); return dqVe(); }
  if ((x = e.target.closest('[data-dqngay]'))) { DQ_NGAY = Number(x.getAttribute('data-dqngay')) === 7 ? 7 : 1; return scrDonGiaoQuay(); }
  if ((x = e.target.closest('[data-dqxn]'))) {
    var ma = x.getAttribute('data-dqxn');
    return dqMoHop('Xác nhận đơn ' + ma + ', hẹn xong sau', ((DQ && DQ.hen) || [10, 15, 20]).map(function (p) { return [p, p + ' phút']; }), 'Xác nhận đơn', false,
      function (p) { return dqGoi('xac_nhan', { ma: ma, hen: p }, 'Đã xác nhận, phiếu tạm tính đã lập.'); });
  }
  if ((x = e.target.closest('[data-dqtc]'))) {
    var ma2 = x.getAttribute('data-dqtc');
    return dqMoHop('Từ chối đơn ' + ma2, ((DQ && DQ.ly_do) || ['Hết món', 'Khác']).map(function (l) { return [l, l]; }), 'Từ chối đơn', true,
      function (l) { return dqGoi('tu_choi', { ma: ma2, ly_do: l }, 'Đã từ chối. Đơn đã trả thì kế toán nhận tin hoàn tiền.'); });
  }
  if ((x = e.target.closest('[data-dqxong]'))) {
    var ma3 = x.getAttribute('data-dqxong');
    if (!(await confirmSheet('Đã giao xong', 'Khách đã nhận đơn ' + ma3 + '.', 'Đã giao xong'))) return;
    return dqGoi('xong', { ma: ma3 }, 'Đã ghi đã giao.');
  }
  if ((x = e.target.closest('[data-dqtxhuy]'))) {
    var ma5 = x.getAttribute('data-dqtxhuy'), gsm5 = x.getAttribute('data-dqgsm') || '';
    if (!(await confirmSheet('Tài xế báo huỷ', 'Đơn ' + ma5 + ' về Đang làm để Tìm tài xế mới. Kiểm trên app GreenSM chuyến cũ đã huỷ hẳn, tránh hai xe cùng tới.', 'Tài xế đã huỷ', true))) return;
    return dqGoi('tai_xe_huy', { ma: ma5, gsm: gsm5 }, 'Đã ghi tài xế huỷ. Bấm Tìm tài xế mới trên thẻ đơn.');
  }
  if ((x = e.target.closest('[data-dqxe]'))) {
    var ma4 = x.getAttribute('data-dqxe');
    busy(true);
    var g;
    try { g = await api('vagabond.don_quay.gsm_bao_gia', { ma: ma4 }); } catch (er) { busy(false); return toast(er.message || 'GreenSM chưa báo được giá.'); }
    busy(false);
    if (!(await confirmSheet('Gọi xe GreenSM', 'Cước tiệm trả: ' + dqTien(g.tong) + (g.km ? ' · ' + g.km + ' km' : '') + '. Gọi xe cho đơn ' + ma4 + '?', 'Gọi xe'))) return;
    return dqGoi('goi_xe', { ma: ma4, ma_gia: g.ma_gia }, 'Đã gọi xe. Link theo dõi tài xế hiện trên thẻ đơn.');
  }
  if ((x = e.target.closest('[data-dqbill]'))) { var bill = x.getAttribute('data-dqbill'); return go(function () { return scrPosBill(bill); }); }
}

/* ---------- v801 Thu tiền đơn web (quầy thu hộ cho Sales, anh Việt chọn 13/12/2026) ----------
   Khách tới quầy, đặt bánh trên web (ưu đãi đơn đầu) rồi trả tiền mặt hoặc quẹt thẻ ở
   quầy. Đơn vẫn của Sales, hoá đơn vẫn ở Sales Online; quầy chỉ cầm tiền hộ. Bấm Thu
   thì máy ghi khoản thu hộ lên đơn web: két quầy cộng đúng số đó ở màn Chốt ca, ca
   Sales dời phần đó ra ngoài két, hoá đơn Sales mang đúng cách quầy đã thu.
   v1010 (anh Việt 24/12/2026): cả đơn Sales lên tay trên Pancake (Zalo, Instagram, Facebook).
   Máy chủ: vagabond/thu_ho_quay.py, thu_ho_pancake.py. */
var TDW = null, TDW_DIEM = '', TDW_LOI = '', TDW_TT = '', TDW_CACH = '', TDW_TIM = '', TDW_KHOANG = 'dat1', TDW_MA = '';
var TDW_MAU = { chua_thu: ['#fef0c7', '#93370d'], thieu: ['#fdecec', '#9b1c1c'], sales_ghi: ['#fff7ed', '#9a3412'], quay_da_thu: ['#e9f8ef', '#0b7a3b'],
  da_tra_online: ['#e9f8ef', '#0b7a3b'], da_huy: ['#f2f4f7', '#4a5061'] };
var TDW_NHOM = [['', 'Tất cả'], ['chua_thu', 'Chưa thu'], ['thieu', 'Còn thiếu'], ['sales_ghi', 'Sales ghi trả'], ['quay_da_thu', 'Quầy đã thu'],
  ['da_tra_online', 'Đã trả online'], ['da_huy', 'Đã huỷ']];
var TDW_CACH_DS = [['', 'Mọi cách nhận'], ['lay', 'Tự lấy'], ['giao', 'Giao tận nơi']];
var TDW_KHOANG_DS = [['dat1', 'Đặt 24 giờ qua'], ['nhan0', 'Nhận hôm nay'], ['nhan7', 'Nhận 7 ngày tới']];

/* THUẦN: 2026-12-16 07:00 thành 16/12 07:00. */
function tdwNgay(s) { s = String(s || ''); return s.length >= 16 ? s.slice(8, 10) + '/' + s.slice(5, 7) + ' ' + s.slice(11, 16) : s; }
/* THUẦN: chữ tìm là mã đơn web hay số đơn Pancake (tìm cả ngoài khoảng ngày). */
function tdwLaMa(t) { t = String(t || '').trim().toUpperCase(); return /^DW-?\d{4}-?\d{5}$/.test(t) || /^\d{5,7}$/.test(t) || /^VGB\d{4}E\d+$/.test(t); }
/* THUẦN: lọc theo trạng thái, cách nhận, chữ tìm (mã, số Pancake, tên, số, món). */
function tdwLoc(ds, tt, cach, tim) {
  var q = dqBoDau(tim).trim(), so = String(tim || '').replace(/\D/g, '');
  return (ds || []).filter(function (x) {
    if (!locKhop(tt, x.tt)) return false;
    if (cach === 'lay' && !x.tu_lay) return false;
    if (cach === 'giao' && x.tu_lay) return false;
    if (!q) return true;
    if (so.length >= 3 && (String(x.sdt || '').replace(/\D/g, '').indexOf(so) >= 0 || String(x.pc || '').indexOf(so) >= 0)) return true;
    var chu = dqBoDau([x.ma, x.pc, x.ten, x.nguoi_nhan, (x.mon || []).map(function (d) { return d.ten; }).join(' ')].join(' '));
    return q.split(/\s+/).every(function (t) { return chu.indexOf(t) >= 0; });
  });
}
/* THUẦN: đếm theo trạng thái ('' là tổng), tổng còn phải thu và tổng quầy đã thu. */
function tdwDem(ds) {
  var d = { '': 0, con: 0, quay: 0 };
  (ds || []).forEach(function (x) {
    d[''] += 1; d[x.tt] = (d[x.tt] || 0) + 1;
    if (x.tt !== 'sales_ghi') d.con += Number(x.con) || 0;
    if (x.tt === 'quay_da_thu') d.quay += Number(x.so) || 0;
  });
  return d;
}
/* THUẦN: đơn quầy còn việc phải làm. */
function tdwCanThu(x) { return x.tt === 'chua_thu' || x.tt === 'thieu' || x.tt === 'sales_ghi'; }
function tdwChip(attr, chu, chon) { return dqChip(attr, chu, chon); }

async function scrThuDonWeb(diem) {
  if (diem) TDW_DIEM = diem;
  if (!TDW_DIEM && typeof posQuay !== 'undefined' && posQuay) TDW_DIEM = posQuay.ma || '';
  var conMan = vgbManNay(scrThuDonWeb);
  busy(true);
  var kq = null, loi = '';
  try { kq = await api('vagabond.thu_ho_quay.danh_sach', { diem: TDW_DIEM, khoang: TDW_KHOANG, tim: TDW_MA }); }
  catch (e) { loi = (e && e.message) || ''; }
  busy(false);
  /* Lượt mở cũ về muộn (đổi khoảng ngày, đổi điểm, sang màn khác): không ghi đè (sổ mẫu lỗi loại 8). */
  if (!conMan()) return;
  TDW_LOI = loi;
  if (!loi) TDW = kq;
  if (TDW && TDW.diem) TDW_DIEM = TDW.diem;
  tdwVe();
}

/* THUẦN: phần tiền và nút của một đơn, chung cho thẻ Thu tại quầy và chi tiết vận đơn khách tự lấy. */
function tdwTien(x) {
  var tien;
  if (x.tt === 'quay_da_thu') {
    tien = '<div style="font-size:14px;margin-top:8px;line-height:1.5">Quầy ' + h(x.quay) + ' đã thu <b>' + dqTien(x.so) + '</b> · ' + h(x.pt) +
      (x.ma_the ? ' · mã ' + h(x.ma_the) : '') + ' · ' + h(tdwNgay(x.thu_luc)) + '</div>' +
      '<button class="btn gh" data-tdwgo="' + h(x.ma) + '" style="margin-top:8px;min-height:44px;color:#b3261e">Gỡ khoản thu bấm nhầm</button>';
  } else if (x.tt === 'sales_ghi') {
    tien = '<div style="font-size:14px;margin-top:8px;line-height:1.5">Sales đã ghi khách trả ' + dqTien(x.con) + ' tiền mặt hoặc cà thẻ. Chỉ bấm khi chính quầy đã nhận khoản này.</div>' +
      '<button class="btn gh" data-tdwthu="' + h(x.ma) + '" style="margin-top:8px;min-height:48px">Quầy đã nhận ' + dqTien(x.con) + '</button>';
  } else if (x.tt === 'chua_thu' || x.tt === 'thieu') {
    tien = '<div style="font-size:14px;margin-top:8px;line-height:1.5">' + (x.sales ? 'Đơn Sales lên' + (x.cach_chon ? ' từ ' + h(x.cach_chon) : '') : 'Khách chọn trên web: ' + h(x.cach_chon)) +
      (x.da_online ? (x.sales ? ' · đã trả trước ' : ' · đã trả online ') + dqTien(x.da_online) : '') + (x.phi_sau ? ' · phí giao trả khi nhận' : '') + '</div>' +
      '<button class="btn" data-tdwthu="' + h(x.ma) + '" style="margin-top:8px;min-height:48px">Thu ' + dqTien(x.con) + ' tại quầy</button>';
  } else if (x.khong_thu) {
    tien = '<div style="font-size:14px;margin-top:8px;line-height:1.5">' + h(x.khong_thu) + '</div>';
  } else if (x.tt === 'da_tra_online') {
    tien = '<div style="font-size:14px;margin-top:8px;line-height:1.5">Khách đã trả ' + (x.sales ? '' : 'online ') + dqTien(x.da_online) + '. Không thu thêm.</div>';
  } else {
    tien = '<div style="font-size:14px;margin-top:8px;color:#4a5061">Đơn đã huỷ, không thu tiền.</div>';
  }
  if (x.con_them > 0) {
    tien += '<div style="font-size:14px;color:#9b1c1c;background:#fdecec;border-radius:10px;padding:9px 11px;margin-top:8px;line-height:1.5">Khách còn trả thêm <b>' + dqTien(x.con_them) +
      '</b>. Màn này không thu phần đó: báo Sales ghi trên hoá đơn.</div>';
  }
  return tien;
}
/* THUẦN: chip trạng thái. Đơn tăng tiền sau khi đã thu thì không được để chip xanh. */
function tdwChipTt(x) {
  var thieu = x.con_them > 0 && !tdwCanThu(x), m = TDW_MAU[thieu ? 'thieu' : x.tt] || ['#f6f8fc', '#4a5061'];
  return '<span style="flex:none;background:' + m[0] + ';color:' + m[1] + ';font-weight:700;font-size:13px;border-radius:999px;padding:4px 10px">' + h(thieu ? 'Còn thiếu' : x.tt_chu) + '</span>';
}

/* THUẦN: khách còn phải trả bao nhiêu, gồm phần đơn tăng thêm sau khi đã thu. */
function tdwConNo(x) { return (tdwCanThu(x) ? Number(x.con) || 0 : 0) + (Number(x.con_them) || 0); }
/* THUẦN: nút Khách đã lấy trên thẻ đơn (v1298, Felix xin, anh Việt chọn 31/12/2026: đưa nút sẵn có của màn Đơn hàng vào đây).
   Máy chủ quyết đơn nào có nút (x.lay). Còn tiền chưa thu hay chưa tới ngày nhận thì nút viền, việc chính là việc khác. */
function tdwLay(x) {
  var l = x.lay;
  if (!l || x.tt === 'da_huy') return '';
  if (l.da) return '<div data-tdwdalay style="font-size:14px;font-weight:700;color:#15803d;margin-top:8px;line-height:1.5">✅ Khách đã lấy bánh' + (l.luc ? ' · ' + h(tdwNgay(l.luc)) : '') + '</div>';
  return '<button class="btn' + (tdwConNo(x) > 0 || !l.toi ? ' gh' : '') + '" data-tdwlay="' + h(x.ma) + '" style="margin-top:8px;min-height:48px">✓ Khách đã lấy</button>';
}
/* Cùng đường với nút Khách đã lấy ở màn Đơn hàng: đối chiếu khách, bánh rồi van_don.giao_xong, nên Sales thấy ngay.
   Đọc lại đúng đơn trước: Sales có thể vừa bấm, khách có thể vừa trả tiền hoặc đặt thêm. */
async function tdwKhachLay(don) {
  var con = vgbManNay(), ma = don.pc || don.ma, x = null;
  busy(true);
  try { x = tdwVdDon(await api('vagabond.thu_ho_quay.danh_sach', { diem: TDW_DIEM, khoang: TDW_KHOANG, tim: ma }), ma); }
  catch (e) { if (con()) toast('Chưa đọc lại được đơn nên chưa ghi. Kiểm mạng rồi bấm lại.', 6000); return; }
  finally { busy(false); }
  if (!con()) return;
  /* Không thấy lại đơn thì không ghi theo thẻ cũ: Sales có thể vừa đổi sang giao tận nơi. */
  if (!x) { toast('Chưa tìm lại được đơn ' + ma + ' nên chưa ghi. Bấm lại sau khi tải xong, vẫn không được thì hỏi Sales.', 7000); return scrThuDonWeb(); }
  if (!x.lay || x.lay.da || x.tt === 'da_huy') {
    toast(x.tt === 'da_huy' ? 'Đơn đã huỷ, không trao bánh.' : x.lay ? 'Đơn này đã ghi khách lấy bánh rồi.' : 'Đơn đã đổi, không còn là đơn khách tự lấy. Hỏi Sales trước khi trao.', 6000);
    return scrThuDonWeb();
  }
  if (tdwConNo(x) > 0 && !await confirmSheet('Khách còn phải trả ' + dqTien(tdwConNo(x)), 'Đơn ' + ma + ' chưa thu đủ tiền. Nên thu trước rồi mới trao bánh.', 'Vẫn trao bánh')) return;
  if (!await vdHoiTrao({ name: x.lay.vd, khach: x.ten, ma: ma, sdt: x.sdt, mon: x.mon })) return;
  busy(true);
  try {
    var kq = await api('vagabond.van_don.giao_xong', { name: x.lay.vd, khach_lay: 1 }), nua = (x.lay.con || 1) - 1;
    toast(kq && kq.toi_quay ? 'Mới ghi bánh đã về quầy, chưa ghi khách lấy. Nhờ người bán hàng bấm Khách đã lấy.'
      : nua ? 'Đã ghi. Đơn này còn ' + nua + ' vận đơn chưa trao, bấm Khách đã lấy tiếp.' : 'Đã ghi: khách đã lấy bánh.', kq && kq.toi_quay || nua ? 7000 : 3000);
  }
  catch (e) { toast(errMsg(e), 7000); }
  finally { busy(false); }
  if (con()) scrThuDonWeb();
}

function tdwThe(x) {
  var mon = (x.mon || []).map(function (d) {
    return '<div style="display:flex;align-items:center;gap:8px;font-size:14px;line-height:1.45;margin:3px 0">' + anhMon(d.anh) +
      '<b style="flex:none;min-width:26px">' + d.sl + '×</b><span style="min-width:0;overflow-wrap:anywhere">' + h(d.ten) + '</span></div>';
  }).join('');
  var tien = tdwTien(x);
  return '<div class="card" data-tdw="' + h(x.ma) + '" style="padding:12px 13px;margin-bottom:10px">' +
    '<div style="display:flex;align-items:center;gap:8px;margin-bottom:6px"><b style="flex:1;font-size:15.5px;min-width:0;overflow-wrap:anywhere">' +
    h(x.ten) + ' · ' + h(x.pc ? (/^VGB/.test(x.pc) ? '' : 'Pancake ') + x.pc : x.ma) + '</b>' +
    tdwChipTt(x) + '</div>' +
    '<div style="font-size:13.5px;color:#4a5061;line-height:1.5;margin-bottom:6px">Nhận ' + h(tdwNgay(x.nhan)) + ' · ' +
    (x.tu_lay ? 'Tự lấy tại ' + h(x.noi || 'cửa hàng') : 'Giao tới ' + h(x.noi)) +
    ' · ' + h(x.sdt) + (x.sales ? '' : ' · ' + h(x.ma)) + '</div>' + mon +
    '<div style="font-size:14px;margin-top:6px">Tổng đơn <b>' + dqTien(x.tong) + '</b>' + (x.giam ? ' · đã giảm ' + dqTien(x.giam) : '') + '</div>' +
    tien + tdwLay(x) + '</div>';
}

function tdwDanhSach() {
  var ds = (TDW && TDW.ds) || [];
  var loc = tdwLoc(ds, TDW_TT, TDW_CACH, TDW_TIM);
  var dangLoc = !!(TDW_TT || TDW_CACH || String(TDW_TIM || '').trim());
  var dl = tdwDem(loc);
  var thanh = dangLoc ? '<div style="background:#E4F9FD;border-radius:10px;padding:9px 12px;margin:0 0 10px;font-size:13.5px;color:#0B5566">' +
    'Tổng theo bộ lọc: <b>' + dl[''] + '</b> đơn · còn phải thu <b>' + dqTien(dl.con) + '</b> · quầy đã thu <b>' + dqTien(dl.quay) + '</b></div>' : '';
  var timMa = tdwLaMa(TDW_TIM) && !TDW_MA ? '<button class="btn gh" data-tdwtimma="1" style="min-height:44px;margin-bottom:10px">Tìm đơn ' + h(String(TDW_TIM).trim()) + ' ngoài khoảng ngày</button>' : '';
  if (!ds.length) return timMa + '<div class="emp"><div class="e1">🧾</div><div>Chưa có đơn đặt bánh nào trong khoảng ngày này. ' +
    'Đơn khách đặt trên web và đơn Sales lên trên Pancake sẽ hiện ở đây; chọn khoảng ngày khác hoặc gõ mã đơn để tìm.</div></div>';
  if (!loc.length) return thanh + timMa + '<div class="emp"><div class="e1">🔎</div><div>Không có đơn khớp bộ lọc. Bấm chip Tất cả hoặc xoá chữ trong ô tìm.</div></div>';
  var can = loc.filter(function (x) { return tdwCanThu(x); });
  var khac = loc.filter(function (x) { return !tdwCanThu(x); });
  return thanh + can.map(tdwThe).join('') + (khac.length ? '<div class="sec">Đã thu hoặc đã huỷ</div>' + khac.map(tdwThe).join('') : '');
}

function tdwVe() {
  var ds = (TDW && TDW.ds) || [];
  var dem = tdwDem(ds);
  var html;
  if (TDW_LOI && !TDW) {
    html = '<div class="card" style="padding:14px;font-size:14px;line-height:1.55;color:#9b1c1c">Chưa tải được đơn: ' + h(TDW_LOI) +
      '. Kiểm mạng rồi bấm Tải lại; vẫn không được thì báo quản lý.</div>';
  } else {
    html = '<div class="card" style="padding:12px 14px;font-size:13.5px;color:#4a5061;line-height:1.5">' +
      'Khách đặt bánh trên web hoặc đặt với Sales (Zalo, Instagram, Facebook) mà trả tại quầy: bấm Thu ở đúng đơn. Tiền vào ca của quầy, đơn và hoá đơn vẫn của Sales. Trao bánh xong bấm Khách đã lấy, Sales thấy ngay.</div>' +
      (TDW && TDW.pc_loi ? '<div class="card" data-tdwpcloi="1" style="padding:10px 14px;font-size:14px;color:#93370d;background:#fef0c7">' + h(TDW.pc_loi) + '</div>' : '') +
      (TDW && !TDW.ca_mo ? '<div class="card" style="padding:10px 14px;font-size:14px;color:#93370d;background:#fef0c7">Quầy chưa mở ca. Mở ca ở màn Tính tiền rồi mới thu.</div>' : '') +
      '<div class="card" style="padding:12px 14px"><div style="font-size:13px;color:#4a5061">' +
      h((TDW_KHOANG_DS.filter(function (k) { return k[0] === TDW_KHOANG; })[0] || ['', ''])[1]) + '</div>' +
      '<div style="font-size:20px;font-weight:800;margin:2px 0 8px">Còn phải thu ' + dqTien(dem.con) + '</div>' +
      '<div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(96px,1fr));gap:6px">' + TDW_NHOM.slice(1).map(function (n) {
        var mu = TDW_MAU[n[0]];
        return '<button data-tdwtt="' + h(n[0]) + '" style="min-height:52px;border:1.5px solid ' + (TDW_TT === n[0] ? mu[1] : '#e5e7eb') + ';background:' + mu[0] +
          ';border-radius:10px;padding:6px 8px;text-align:left;cursor:pointer"><b style="display:block;font-size:17px;color:' + mu[1] + '">' + (dem[n[0]] || 0) +
          '</b><span style="font-size:13px;color:#374151">' + h(n[1]) + '</span></button>';
      }).join('') + '</div></div>' +
      locGonThe([{ ten: 'Trạng thái', tap: TDW_TT, html: kmHangChip(TDW_NHOM.map(function (n) { return tdwChip('data-tdwtt="' + h(n[0]) + '"', h(n[1]) + ' <b>' + (dem[n[0]] || 0) + '</b>', TDW_TT === n[0]); }).join('')) },
        { ten: 'Cách nhận', html: kmHangChip(TDW_CACH_DS.map(function (n) { return tdwChip('data-tdwcach="' + n[0] + '"', h(n[1]), TDW_CACH === n[0]); }).join('')) },
        { ten: 'Khoảng ngày', ngay: 1, html: kmHangChip(TDW_KHOANG_DS.map(function (n) { return tdwChip('data-tdwkhoang="' + n[0] + '"', h(n[1]), !TDW_MA && TDW_KHOANG === n[0]); }).join('')) },
        { ten: 'Điểm bán', phai: 1, html: ((TDW && TDW.cac_diem) || []).length > 1 ? kmHangChip(TDW.cac_diem.map(function (d) { return tdwChip('data-tdwdiem="' + h(d.ma) + '"', h(d.ten), d.ma === TDW_DIEM); }).join('')) : '' }], { nut: TDW_MA ? tdwChip('data-tdwbomama="1"', 'Bỏ tìm mã ' + h(TDW_MA), true) : '' }) +
      '<div class="card" style="padding:10px 12px;margin-top:10px"><input class="tin" id="tdwTim" style="min-height:44px;font-size:15px" placeholder="Tìm mã DW, số Pancake, tên, món" value="' + h(TDW_TIM) + '"></div>' +
      '<div id="tdwDs">' + tdwDanhSach() + '</div>';
  }
  var b = frame('Thu tại quầy · ' + h(TDW_DIEM), (typeof vgbCapMan === 'function' ? vgbCapMan('TDW') : '') + html, { footer: '<button class="btn gh" id="tdwTai">Tải lại</button>' });
  b.addEventListener('click', tdwBam);
  b.addEventListener('input', function (e) {
    if (!e.target || e.target.id !== 'tdwTim') return;
    TDW_TIM = e.target.value;
    var o = document.getElementById('tdwDs'); if (o) o.innerHTML = tdwDanhSach();
  });
  var t = document.getElementById('tdwTai');
  if (t) t.onclick = function () { scrThuDonWeb(); };
}

/* Sheet thu: chọn cách thu (chip, dưới 8 lựa chọn), mã chuẩn chi khi quẹt thẻ, xác nhận số tiền. */
function tdwMoThu(x, kq, xong) {
  var quay = kq.diem;
  var pts = kq.pt || [], chon = pts.length === 1 ? pts[0].ten : '', ma = '';
  var hop = document.createElement('div'); hop.className = 'sh';
  function ve() {
    var p = pts.filter(function (d) { return d.ten === chon; })[0];
    hop.innerHTML = '<div class="shb" style="padding:18px 16px calc(env(safe-area-inset-bottom,0px) + 16px)">' +
      '<div style="font-size:17.5px;font-weight:700;margin-bottom:4px">Thu tiền đơn ' + h(x.pc ? (/^VGB/.test(x.pc) ? '' : 'Pancake ') + x.pc : x.ma) + '</div>' +
      '<div style="font-size:14px;color:#4a5061;margin-bottom:8px">' + h(x.ten) + ' · nhận ' + h(tdwNgay(x.nhan)) + ' · vào ca quầy ' + h(tdwTenDiem(kq)) + '</div>' +
      '<div style="font-size:26px;font-weight:800;margin:4px 0 12px">' + dqTien(x.con) + '</div>' +
      '<div style="font-size:14px;font-weight:700;margin-bottom:6px">Khách trả bằng</div>' +
      '<div style="display:flex;flex-wrap:wrap;gap:8px;margin-bottom:12px">' + pts.map(function (d) {
        return tdwChip('data-tdwpt="' + h(d.ten) + '"', h(d.ten === 'Tiền mặt' ? 'Tiền mặt' : 'Quẹt ' + d.ten.replace(/^Thẻ - /, '')), chon === d.ten);
      }).join('') + '</div>' +
      (p && p.can_ma ? '<div style="font-size:14px;margin-bottom:6px">' + h(p.nhan || 'Mã chuẩn chi trên bill quẹt thẻ') + '</div>' +
        '<input class="tin" id="tdwMaThe" style="min-height:44px;font-size:16px;text-transform:uppercase" placeholder="' + h(p.vd ? 'Ví dụ ' + p.vd : 'Gõ mã in trên bill') + '" value="' + h(ma) + '">' +
        '<div style="height:10px"></div>' : '') +
      (chon ? '<button class="btn" data-tdwok="1">Đã nhận ' + dqTien(x.con) + '</button>'
        : '<div style="font-size:14px;color:#57534e;text-align:center;padding:12px 0">Chọn cách khách trả ở trên</div>') +
      '<button class="btn gh" data-tdwhuy="1" style="margin-top:9px">Quay lại</button></div>';
    var o = hop.querySelector('#tdwMaThe');
    if (o) o.oninput = function () { ma = o.value; };
  }
  ve();
  document.body.appendChild(hop);
  hop.onclick = async function (e) {
    if (e.target === hop || e.target.closest('[data-tdwhuy]')) return hop.remove();
    var c = e.target.closest('[data-tdwpt]');
    if (c) { chon = c.getAttribute('data-tdwpt'); return ve(); }
    if (!e.target.closest('[data-tdwok]') || !chon) return;
    var nut = e.target.closest('[data-tdwok]');
    nut.disabled = true;
    busy(true);
    try {
      await api('vagabond.thu_ho_quay.thu', { ma: x.ma, quay: quay, pt: chon, so: x.con, ma_the: ma });
      busy(false); hop.remove();
      toast('Đã ghi quầy thu ' + dqTien(x.con) + ' cho đơn ' + (x.pc || x.ma) + '. Sales đã nhận tin.');
      xong();
    } catch (er) {
      busy(false); nut.disabled = false;
      toast((er && er.message) || 'Chưa ghi được, tải lại danh sách rồi thử lại.');
    }
  };
}

async function tdwBam(e) {
  var x;
  if ((x = e.target.closest('[data-tdwdiem]'))) return scrThuDonWeb(x.getAttribute('data-tdwdiem'));
  if ((x = e.target.closest('[data-tdwtt]'))) { var tt = x.getAttribute('data-tdwtt'); TDW_TT = TDW_TT === tt ? '' : tt; return tdwVe(); }
  if ((x = e.target.closest('[data-tdwcach]'))) { TDW_CACH = x.getAttribute('data-tdwcach'); return tdwVe(); }
  if ((x = e.target.closest('[data-tdwkhoang]'))) { TDW_KHOANG = x.getAttribute('data-tdwkhoang'); TDW_MA = ''; return scrThuDonWeb(); }
  if (e.target.closest('[data-tdwtimma]')) { TDW_MA = String(TDW_TIM).trim(); TDW_TIM = ''; return scrThuDonWeb(); }
  if (e.target.closest('[data-tdwbomama]')) { TDW_MA = ''; return scrThuDonWeb(); }
  if ((x = e.target.closest('[data-tdwthu]'))) {
    var ma = x.getAttribute('data-tdwthu');
    var don = ((TDW && TDW.ds) || []).filter(function (d) { return d.ma === ma; })[0];
    if (don) tdwMoThu(don, TDW, scrThuDonWeb);
    return;
  }
  if ((x = e.target.closest('[data-tdwlay]'))) {
    var maLay = x.getAttribute('data-tdwlay');
    var donLay = ((TDW && TDW.ds) || []).filter(function (d) { return d.ma === maLay; })[0];
    if (donLay) return tdwKhachLay(donLay);
    return;
  }
  if ((x = e.target.closest('[data-tdwgo]'))) return tdwGoThu(x.getAttribute('data-tdwgo'), scrThuDonWeb);
}

/* Gỡ khoản thu bấm nhầm, hỏi lý do trước. */
async function tdwGoThu(ma, xong) {
  var ly = await new Promise(function (res) {
    var ov = document.createElement('div'); ov.className = 'sh';
    ov.innerHTML = '<div class="shb" style="padding:18px 16px calc(env(safe-area-inset-bottom,0px) + 16px)">' +
      '<div style="font-size:17.5px;font-weight:700;margin-bottom:8px">Gỡ khoản quầy thu hộ</div>' +
      '<div style="font-size:14px;color:#4a5061;line-height:1.5;margin-bottom:10px">Chỉ quản lý cửa hàng, quản lý Sales, kế toán gỡ được, khi ca của quầy còn mở.</div>' +
      '<input class="tin" id="tdwLyDo" style="min-height:44px;font-size:15px" placeholder="Lý do, ví dụ: bấm nhầm đơn">' +
      '<button class="btn dg" data-y style="margin-top:12px">Gỡ khoản thu</button><button class="btn gh" data-n style="margin-top:9px">Quay lại</button></div>';
    document.body.appendChild(ov);
    ov.onclick = function (ev) {
      if (ev.target === ov || ev.target.hasAttribute('data-n')) { ov.remove(); res(null); }
      if (ev.target.hasAttribute('data-y')) { var v = (ov.querySelector('#tdwLyDo') || {}).value || ''; ov.remove(); res(v); }
    };
  });
  if (ly === null) return;
  busy(true);
  try { await api('vagabond.thu_ho_quay.huy', { ma: ma, ly_do: ly }); busy(false); toast('Đã gỡ khoản thu hộ của đơn ' + ma.replace(/^PC-/, '') + '.'); }
  catch (er) { busy(false); toast((er && er.message) || 'Chưa gỡ được.'); }
  xong();
}

/* THUẦN: tên điểm bán đang thu. */
function tdwTenDiem(kq) {
  var d = ((kq && kq.cac_diem) || []).filter(function (x) { return x.ma === kq.diem; })[0];
  return d ? d.ten : ((kq && kq.diem) || '');
}

/* ---------- v1024 Thu tiền ngay trong chi tiết vận đơn khách tự lấy ----------
   Quầy trao bánh làm việc ở màn Vận đơn nên không thấy thẻ Thu tại quầy (anh Việt 24/12/2026).
   Khối này dùng lại đúng dữ liệu, nút và ô thu của thẻ đó; máy chủ vẫn là nơi chặn thu trùng. */

/* THUẦN: vận đơn nào có khối tiền. Đơn giao tận nơi do nhân viên giao hàng thu, không đi đường này. */
function tdwVdCo(d) {
  return !!d && !d.la_dieu_chuyen && d.trang_thai !== 'Huỷ' && (!!d.diem_pickup || d.kenh === 'Khách tự lấy') && tdwLaMa(d.ma_don);
}
/* THUẦN: đúng đơn này trong kết quả tìm. Không khớp mã thì coi như không thấy, không lấy đơn đầu danh sách. */
function tdwVdDon(kq, ma) {
  ma = String(ma || '').trim().toUpperCase();
  return ((kq && kq.ds) || []).filter(function (x) { return String(x.pc || '').toUpperCase() === ma || String(x.ma || '').toUpperCase() === ma; })[0] || null;
}
/* THUẦN: thân khối. `diem` là quầy phải nhận tiền. Máy chủ trả quầy khác (nơi lấy không có quầy, hay chưa
   biết quầy nào) thì không cho thu ngay ở đây, để tiền không vào nhầm ca: mở thẻ Thu tại quầy mà chọn quầy. */
function tdwVdThan(kq, x, diem) {
  var dau = '<div style="display:flex;align-items:center;gap:8px"><b style="flex:1;font-size:15.5px">Tiền của đơn</b>';
  if (!x) {
    return dau + '</div><div style="font-size:14px;color:#4a5061;line-height:1.5;margin-top:6px">' + h((kq && kq.pc_loi) || 'Chưa xem được khách đã trả tiền chưa.') +
      '</div><button class="btn gh" data-tdwlai="1" style="margin-top:8px;min-height:44px">Xem lại</button>';
  }
  var khac = tdwCanThu(x) && kq.diem !== diem;
  var than = khac ? '<div style="font-size:14px;margin-top:8px;line-height:1.5">Khách còn trả <b>' + dqTien(x.con) + '</b>. Chọn quầy đang nhận tiền rồi thu.</div>' +
    '<button class="btn gh" data-tdwmo="1" style="margin-top:8px;min-height:48px">Chọn quầy để thu</button>' : tdwTien(x);
  return dau + tdwChipTt(x) + '</div>' +
    '<div style="font-size:14px;margin-top:6px">Tổng đơn <b>' + dqTien(x.tong) + '</b></div>' + than +
    (tdwCanThu(x) && !khac && !kq.ca_mo ? '<div style="font-size:14px;color:#93370d;background:#fef0c7;border-radius:10px;padding:9px 11px;margin-top:8px">Quầy ' + h(tdwTenDiem(kq)) + ' chưa mở ca. Mở ca ở màn Tính tiền rồi mới thu.</div>' : '');
}
async function tdwVdNap(o, d) {
  if (!o) return;
  var luot = o.tdwLuot = (o.tdwLuot || 0) + 1;
  var diem = String(d.diem_pickup || (typeof posQuay !== 'undefined' && posQuay && posQuay.ma) || '').toUpperCase();
  var ve = function (t) { o.innerHTML = t; };
  o.onclick = null;
  ve('<div style="font-size:14px;color:#4a5061">Đang xem tiền của đơn...</div>');
  var kq = null, loi = '';
  try { kq = await api('vagabond.thu_ho_quay.danh_sach', { diem: diem, khoang: 'nhan0', tim: String(d.ma_don).trim() }); }
  catch (e) { loi = (e && e.message) || 'Chưa xem được khách đã trả tiền chưa.'; }
  if (!o.isConnected || luot !== o.tdwLuot) return;
  var x = tdwVdDon(kq, d.ma_don);
  ve(tdwVdThan(loi ? { pc_loi: loi } : kq, x, diem));
  /* Dòng Thu hộ (COD) ở trên là số lúc đồng bộ. Chỉ bỏ dòng đó khi khối này đã đọc được số còn nợ ngay lúc này. */
  var cu = x && x.con_them != null && document.querySelector('[data-vdcod]');
  if (cu) cu.style.display = 'none';
  var lai = function () { tdwVdNap(o, d); };
  o.onclick = function (e) {
    if (e.target.closest('[data-tdwlai]')) return lai();
    if (e.target.closest('[data-tdwmo]')) {
      TDW_MA = String(d.ma_don).trim(); TDW_TIM = ''; TDW_TT = ''; TDW_CACH = '';
      return go(function () { return scrThuDonWeb(); });
    }
    if (x && e.target.closest('[data-tdwthu]')) return tdwMoThu(x, kq, lai);
    var g = e.target.closest('[data-tdwgo]');
    if (g) return tdwGoThu(g.getAttribute('data-tdwgo'), lai);
  };
}
