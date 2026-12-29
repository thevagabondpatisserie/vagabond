/* v664 (anh Việt 16/11/2026, chị Dễ báo chuông O2O chỉ kêu một tiếng ngắn, dễ lỡ):
   năm mẫu chuông dài, êm, hợp không gian quán. Tổng hợp bằng WebAudio, không cần
   tệp âm thanh. Mỗi máy quầy chọn một mẫu (lưu trên máy), mặc định Hộp nhạc (anh Việt chọn 16/11).

   gmbNotChuong(ma) là phép THUẦN: trả danh sách nốt {t: giây bắt đầu, f: tần số Hz,
   d: giây ngân, v: độ to 0..1, k: kiểu âm sắc}. gmbPhatChuong dựng âm từ danh sách
   đó; ca kiểm và tệp nghe thử dùng đúng hai hàm này nên nghe thử là nghe thật. */
var GMB_KHOA_MAU = 'vgb_gmb_mau_chuong';
var GMB_MAU_CHUONG = [
  { ma: 'pha_le', ten: 'Chuông pha lê', mo_ta: 'Bốn nốt đi lên rồi ngân cả hợp âm, trong và êm. Khoảng 5 giây.' },
  { ma: 'le_tan', ten: 'Chuông quầy lễ tân', mo_ta: 'Ba tiếng chuông đồng gõ cách nhau, ngân dài như sảnh khách sạn. Khoảng 4 giây.' },
  { ma: 'thap', ten: 'Chuông tháp', mo_ta: 'Giai điệu chuông tháp đồng hồ cổ tám nốt, trầm và rõ, át được tiếng ồn. Khoảng 7 giây.' },
  { ma: 'chuong_gio', ten: 'Chuông gió', mo_ta: 'Chuỗi chuông gió lấp lánh rơi xuống, nhẹ, hợp quán yên tĩnh. Khoảng 5 giây.' },
  { ma: 'hop_nhac', ten: 'Hộp nhạc', mo_ta: 'Một câu nhạc ngắn như hộp nhạc lên dây cót, vui mà sang. Khoảng 5 giây.' }
];
var GMB_MAU_MAC_DINH = 'hop_nhac';

/* Âm sắc: tỉ lệ bồi âm và độ to tương đối của từng bồi âm, hệ số tắt dần. */
var GMB_AM_SAC = {
  pha_le: { boi: [[1, 1], [2, 0.32], [3, 0.12], [4.2, 0.05]] },
  dong: { boi: [[1, 1], [2.76, 0.42], [5.4, 0.2], [8.93, 0.08]] },
  ong: { boi: [[1, 1], [2, 0.5], [3, 0.28], [4.18, 0.14], [5.43, 0.06]] },
  gio: { boi: [[1, 1], [2.32, 0.25], [4.25, 0.12]] },
  hop: { boi: [[1, 1], [3, 0.18], [5.2, 0.07]] }
};

function gmbMauChuong() {
  var ma = '';
  try { ma = localStorage.getItem(GMB_KHOA_MAU) || ''; } catch (e) { }
  return GMB_MAU_CHUONG.some(function (m) { return m.ma === ma; }) ? ma : GMB_MAU_MAC_DINH;
}
function gmbDatMauChuong(ma) {
  try { localStorage.setItem(GMB_KHOA_MAU, ma); } catch (e) { }
}

/* THUẦN. Mã lạ thì ra Chuông pha lê (nhánh cuối); mẫu mặc định của máy là GMB_MAU_MAC_DINH. */
function gmbNotChuong(ma) {
  var N = function (t, f, d, v, k) { return { t: t, f: f, d: d, v: v, k: k }; };
  var C5 = 523.25, D5 = 587.33, E5 = 659.25, F5 = 698.46, G5 = 783.99, A5 = 880, B5 = 987.77;
  var C6 = 1046.5, D6 = 1174.66, E6 = 1318.51, G6 = 1567.98, A6 = 1760, C7 = 2093, D7 = 2349.32;
  var G4 = 392, B4 = 493.88;
  if (ma === 'le_tan') {
    return [0, 1.1, 2.2].map(function (t, i) { return N(t, A5, 2.4, i === 2 ? 0.8 : 0.7, 'dong'); })
      .concat([N(2.2, E6, 2.4, 0.3, 'dong')]);
  }
  if (ma === 'thap') {
    /* Giai điệu chuông tháp cổ (khúc một phần tư giờ), phổ biến từ thế kỷ 18. */
    var cau = [E5, C5, D5, G4, G4, D5, E5, C5];
    return cau.map(function (f, i) { return N(i * 0.55 + (i >= 4 ? 0.3 : 0), f, i === 7 ? 2.8 : 2.0, i === 7 ? 0.85 : 0.7, 'ong'); });
  }
  if (ma === 'chuong_gio') {
    var gio = [D7, A6, C7, G6, E6, A6, D6, G6, C6, E6, D6];
    var luc = [0, 0.16, 0.38, 0.52, 0.78, 0.95, 1.22, 1.4, 1.72, 1.95, 2.3];
    return gio.map(function (f, i) { return N(luc[i], f, 2.6, 0.5 + 0.06 * (i % 3), 'gio'); });
  }
  if (ma === 'hop_nhac') {
    var nhac = [[C6, 0], [E6, 0.28], [G6, 0.56], [E6, 0.84], [F5 * 2, 1.12], [D6, 1.4], [B5, 1.68], [C6, 2.1]];
    return nhac.map(function (x, i) { return N(x[1], x[0], i === 7 ? 2.6 : 1.5, i === 7 ? 0.6 : 0.5, 'hop'); })
      .concat([N(2.1, G5, 2.6, 0.3, 'hop'), N(2.1, E5, 2.6, 0.25, 'hop')]);
  }
  /* pha_le (mặc định): bốn nốt đi lên, nốt cuối đi cùng hợp âm ngân dài. */
  return [N(0, C6, 3.2, 0.55, 'pha_le'), N(0.24, E6, 3.0, 0.5, 'pha_le'), N(0.48, G6, 2.9, 0.48, 'pha_le'),
    N(0.72, C7, 3.6, 0.5, 'pha_le'), N(0.72, G5, 3.6, 0.3, 'pha_le'), N(0.72, E5, 3.6, 0.25, 'pha_le')];
}

/* THUẦN: độ dài cả mẫu (giây), để ca kiểm chốt "dài hơn một tiếng ngắn". */
function gmbDoDaiChuong(ma) {
  return gmbNotChuong(ma).reduce(function (m, n) { return Math.max(m, n.t + n.d); }, 0);
}

/* Dựng âm vào ac (AudioContext hay OfflineAudioContext). Trả thời điểm kết thúc. */
function gmbPhatChuong(ac, ma, batDau) {
  var t0 = (batDau == null ? ac.currentTime + 0.02 : batDau);
  var tong = ac.createGain(); tong.gain.value = 0.32; tong.connect(ac.destination);
  var het = t0;
  gmbNotChuong(ma).forEach(function (n) {
    var sac = (GMB_AM_SAC[n.k] || GMB_AM_SAC.pha_le).boi;
    sac.forEach(function (b, i) {
      var o = ac.createOscillator(), g = ac.createGain();
      o.type = 'sine'; o.frequency.value = n.f * b[0];
      o.connect(g); g.connect(tong);
      var bd = t0 + n.t, ngan = n.d / (1 + i * 0.9), dinh = n.v * b[1];
      g.gain.setValueAtTime(0.0001, bd);
      g.gain.linearRampToValueAtTime(dinh, bd + 0.006);
      g.gain.exponentialRampToValueAtTime(0.0001, bd + ngan);
      o.start(bd); o.stop(bd + ngan + 0.05);
      het = Math.max(het, bd + ngan + 0.05);
    });
  });
  return het;
}

/* Khối "Tiếng chuông" cuối bảng Gọi món tại bàn: năm chip (cao 44 điểm), dòng giải
   thích của mẫu đang chọn, nút Nghe thử. Lưu trên máy này (mỗi máy quầy một mẫu). */
function gmbKhoiChonChuong() {
  var dang = gmbMauChuong();
  var m = GMB_MAU_CHUONG.filter(function (x) { return x.ma === dang; })[0] || GMB_MAU_CHUONG[0];
  var md = function (x) { return x.ma === GMB_MAU_MAC_DINH ? ' (mặc định)' : ''; };
  return '<div style="margin-top:14px;padding-top:12px;border-top:1px solid #eee">' +
    '<div style="font-weight:700;font-size:14px;margin-bottom:8px">🔔 Tiếng chuông của máy này</div>' +
    '<div style="display:flex;flex-wrap:wrap;gap:8px">' + GMB_MAU_CHUONG.map(function (x) {
      var on = x.ma === dang;
      return '<button data-gmbmau="' + h(x.ma) + '" aria-pressed="' + on + '" style="min-height:44px;padding:0 14px;border-radius:999px;' +
        'font-size:13.5px;cursor:pointer;border:1.5px solid ' + (on ? '#0B7C93;background:#E4F9FD;color:#0B7C93;font-weight:700' : '#d4d4d8;background:#fff;color:#27272a') + '">' +
        h(x.ten + md(x)) + '</button>';
    }).join('') + '</div>' +
    '<div style="font-size:13px;color:#52525b;margin:8px 0">' + h(m.mo_ta) + ' Còn đơn chờ chưa xử lý thì cứ 1 phút kêu lại.</div>' +
    '<button data-gmbnghe="1" style="min-height:44px;padding:0 16px;border-radius:10px;border:1px solid #d4d4d8;background:#fff;font-size:13.5px;cursor:pointer">▶ Nghe thử</button>' +
    '</div>';
}

/* v837: bảng chọn chuông mở chồng trên bảng Gọi món tại bàn; chọn xong thì dòng
   "Chuông máy này" của bảng dưới đổi tên theo. */
function gmbDoiTenChuong() {
  var el = document.getElementById('gmbTenChuong');
  if (!el) return;
  var dang = gmbMauChuong();
  var m = GMB_MAU_CHUONG.filter(function (x) { return x.ma === dang; })[0] || GMB_MAU_CHUONG[0];
  el.textContent = m.ten;
}

/* Nút "Chọn chuông" (dải báo đơn, màn Đơn giao của quầy): bảng riêng chỉ có khối
   chọn tiếng chuông, mở được cả khi không có đơn chờ. */
/* v1201: cho === 'tin' là mở từ Madeleine, bảng chỉ có khối tin nhắn khách; xong() vẽ lại nút ở nơi gọi. */
function gmbMoChonChuong(cho, xong) {
  var cu = document.getElementById('gmbChonChuong');
  if (cu) cu.remove();
  var ov = document.createElement('div'); ov.className = 'sh'; ov.id = 'gmbChonChuong';
  function ve() {
    /* Codex #575: .shb chung có overflow:hidden; điện thoại nằm ngang thì phần
       âm báo tiền và nút Nghe thử bị cắt. Bảng này tự cuộn dọc. */
    var dauBang = '<div class="shb" style="padding:16px 14px calc(env(safe-area-inset-bottom,0px) + 16px);overflow-y:auto;-webkit-overflow-scrolling:touch">' +
      '<div class="shh" style="padding:0 0 4px"><b>' + (cho === 'tin' ? 'Chuông tin khách' : 'Chọn chuông và âm báo') + '</b><div class="x" data-gmbdong="1">&times;</div></div>';
    if (cho === 'tin') { ov.innerHTML = dauBang + tinKhoiChonBao() + '</div>'; return; }
    ov.innerHTML = dauBang +
      '<div style="font-size:13px;color:#52525b">Chuông đơn kêu khi có đơn gọi món tại bàn, bàn cần trợ giúp, đơn giao chờ xác nhận. Âm báo tiền kêu khi khách chuyển khoản đủ tiền.</div>' +
      gmbKhoiChonChuong() + tienKhoiChonBao() + '</div>';
  }
  ve();
  document.body.appendChild(ov);
  ov.onclick = function (e) {
    if (e.target === ov || e.target.closest('[data-gmbdong]')) return ov.remove();
    var cm = e.target.closest('[data-gmbmau]');
    if (cm) { gmbDatMauChuong(cm.getAttribute('data-gmbmau')); ve(); gmbDoiTenChuong(); return gmbKeu(); }
    if (e.target.closest('[data-gmbnghe]')) return gmbKeu();
    var tm = e.target.closest('[data-tienmau]');
    if (tm) { tienDatMauBao(tm.getAttribute('data-tienmau')); ve(); return tienBao(95000); }
    if (e.target.closest('[data-tiennghe]')) return tienBao(95000);
    var tk = e.target.closest('[data-tinmau]');
    if (tk) { tinDatMauBao(tk.getAttribute('data-tinmau')); ve(); if (xong) xong(); return tinKeu(); }
    if (e.target.closest('[data-tinnghe]')) return tinKeu();
  };
  return ov;
}

/* ---------- v664 (anh Việt 16/11/2026): âm báo TIỀN CHUYỂN KHOẢN VỀ ----------
   "giọng người đọc đã nhận chuyển khoản bằng tiếng Anh cho sang". Anh nghe năm
   mẫu và chọn mẫu 2: hai nốt chuông rồi giọng nữ Anh-Anh đọc "Payment received.
   Thank you." Âm báo là TỆP THU SẴN, không dùng giọng đọc của máy, nên máy quầy
   nào nghe cũng giống hệt bản anh đã duyệt. Báo đúng MỘT lần cho một bill khi
   SePay nhận đủ tiền.
   Anh Việt: "giọng đọc cố định, không dựa vào máy, không mất thời gian tải".
   Tệp nằm NGAY TRONG app (TIEN_AM_B64, chép nguyên byte của
   public/am_thanh/tien-ve-payment-received.mp3, ca kiểm chốt trùng sha1), không
   tải qua mạng. Mở app là giải mã sẵn trong nền (không cần chạm), tiền về là
   phát ngay; thu ngân không phải chờ hay bấm gì. */
var TIEN_KHOA_MAU = 'vgb_tien_mau_bao';
var TIEN_AM_B64 = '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VVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVf/7cMStg8/w8IUjPY1IAAA0gAAABFVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVTEFNRTMuMTAwVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVX/+3LEbQPAAAGkAAAAIAAANIAAAARVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVUxBTUUzLjEwMFVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVf/7cMRtg8AAAaQAAAAgAAA0gAAABFVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVTEFNRTMuMTAwVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVX/+3LEbQPAAAGkAAAAIAAANIAAAARVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVUxBTUUzLjEwMFVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVf/7cMRtg8AAAaQAAAAgAAA0gAAABFVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVTEFNRTMuMTAwVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVX/+3LEbQPAAAGkAAAAIAAANIAAAARVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVUxBTUUzLjEwMFVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVf/7cMRtg8AAAaQAAAAgAAA0gAAABFVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVTEFNRTMuMTAwVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVX/+3LEbQPAAAGkAAAAIAAANIAAAARVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVUxBTUUzLjEwMFVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVf/7cMRtg8AAAaQAAAAgAAA0gAAABFVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVTEFNRTMuMTAwVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVX/+3LEbQPAAAGkAAAAIAAANIAAAARVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVUxBTUUzLjEwMFVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVf/7cMRtg8AAAaQAAAAgAAA0gAAABFVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVTEFNRTMuMTAwVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVX/+3LEbQPAAAGkAAAAIAAANIAAAARVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVUxBTUUzLjEwMFVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVf/7cMRtg8AAAaQAAAAgAAA0gAAABFVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVMQU1FMy4xMDBVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVX/+3DEbYPAAAGkAAAAIAAANIAAAARVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVUxBTUUzLjEwMFVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVV//tyxG0DwAABpAAAACAAADSAAAAEVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVMQU1FMy4xMDBVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVX/+3DEbYPAAAGkAAAAIAAANIAAAARVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVUxBTUUzLjEwMFVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVV//tyxG0DwAABpAAAACAAADSAAAAEVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVMQU1FMy4xMDBVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVX/+3DEbYPAAAGkAAAAIAAANIAAAARVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVUxBTUUzLjEwMFVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVV//tyxG0DwAABpAAAACAAADSAAAAEVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVMQU1FMy4xMDBVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVX/+3DEbYPAAAGkAAAAIAAANIAAAARVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVUxBTUUzLjEwMFVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVV//tyxG0DwAABpAAAACAAADSAAAAEVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVMQU1FMy4xMDBVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVX/+3DEbYPAAAGkAAAAIAAANIAAAARVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVV';
var TIEN_MAU_BAO = [
  { ma: 'giong', ten: 'Payment received', mo_ta: 'Chuông rồi giọng nữ Anh-Anh đọc "Payment received. Thank you."' },
  { ma: 'chi_chuong', ten: 'Chỉ chuông', mo_ta: 'Hai nốt chuông vàng sáng, không đọc.' }
];
var TIEN_MAU_MAC_DINH = 'giong';
var TIEN_DA_BAO = {};
var TIEN_BUF = null, TIEN_NAP = null;

function tienMauBao() {
  var ma = '';
  try { ma = localStorage.getItem(TIEN_KHOA_MAU) || ''; } catch (e) { }
  return TIEN_MAU_BAO.some(function (m) { return m.ma === ma; }) ? ma : TIEN_MAU_MAC_DINH;
}
function tienDatMauBao(ma) {
  try { localStorage.setItem(TIEN_KHOA_MAU, ma); } catch (e) { }
}

/* THUẦN: hai nốt chuông vàng sáng báo tiền về (khác hẳn chuông đơn O2O). Cũng là
   hai nốt mở đầu của tệp thu sẵn. */
function tienNotChuong() {
  return [{ t: 0, f: 1318.51, d: 1.4, v: 0.55, k: 'pha_le' }, { t: 0.16, f: 1975.53, d: 1.8, v: 0.5, k: 'pha_le' },
    { t: 0.16, f: 987.77, d: 1.8, v: 0.25, k: 'pha_le' }];
}

function tienAc() {
  var C = window.AudioContext || window.webkitAudioContext;
  if (!C) return null;
  if (!GMB_AC || GMB_AC.state === 'closed') GMB_AC = new C();
  if (GMB_AC.state === 'suspended' && GMB_AC.resume) GMB_AC.resume();
  return GMB_AC;
}

/* Giải mã tệp trong app một lần cho cả phiên. Hỏng thì lần sau giải mã lại.
   ac là AudioContext hay OfflineAudioContext: bản giải mã dùng được cho mọi ngữ cảnh. */
function tienByte() {
  var s = atob(TIEN_AM_B64), u = new Uint8Array(s.length);
  for (var i = 0; i < s.length; i++) u[i] = s.charCodeAt(i);
  return u.buffer;
}
function tienGiaiMa(ac) {
  if (TIEN_BUF) return Promise.resolve(TIEN_BUF);
  if (TIEN_NAP) return TIEN_NAP;
  TIEN_NAP = new Promise(function (ok, hong) {
    /* Safari cũ chỉ có decodeAudioData kiểu gọi lại. */
    var p = ac.decodeAudioData(tienByte(), ok, hong);
    if (p && p.then) p.then(ok, hong);
  }).then(function (buf) { TIEN_BUF = buf; return buf; }, function (e) { TIEN_NAP = null; throw e; });
  return TIEN_NAP;
}

function tienKeuChuong(ac, not) {
  var t0 = ac.currentTime + 0.02, tong = ac.createGain();
  tong.gain.value = 0.32; tong.connect(ac.destination);
  (not || tienNotChuong()).forEach(function (n) {
    (GMB_AM_SAC[n.k] || GMB_AM_SAC.pha_le).boi.forEach(function (b, i) {
      var o = ac.createOscillator(), g = ac.createGain(), bd = t0 + n.t, ngan = n.d / (1 + i * 0.9);
      o.type = 'sine'; o.frequency.value = n.f * b[0]; o.connect(g); g.connect(tong);
      g.gain.setValueAtTime(0.0001, bd); g.gain.linearRampToValueAtTime(n.v * b[1], bd + 0.006);
      g.gain.exponentialRampToValueAtTime(0.0001, bd + ngan); o.start(bd); o.stop(bd + ngan + 0.05);
    });
  });
}
function tienPhatTep(ac, buf) {
  var src = ac.createBufferSource(), g = ac.createGain();
  src.buffer = buf; g.gain.value = 0.9;
  src.connect(g); g.connect(ac.destination); src.start(ac.currentTime + 0.02);
}

/* Báo tiền về. khoa: nội dung chuyển khoản của bill, cùng bill chỉ báo một lần.
   Trả true khi đã báo. (soTien giữ cho nơi gọi cũ, tệp thu sẵn không đọc số.) */
function tienDaBao(khoa) {
  if (TIEN_DA_BAO[khoa]) return true;
  try { return sessionStorage.getItem('vgb_tien_bao:' + khoa) === '1'; } catch (e) { return false; }
}
function tienBao(soTien, khoa, ma) {
  /* Cùng bill chỉ báo một lần, kể cả khi màn tính tiền và bảng QR cùng thấy
     tiền về, hay quầy tải lại trang trong lúc còn mở bill. */
  if (khoa) {
    if (tienDaBao(khoa)) return false;
    TIEN_DA_BAO[khoa] = 1;
    try { sessionStorage.setItem('vgb_tien_bao:' + khoa, '1'); } catch (e) { }
  }
  ma = ma || tienMauBao();
  var ac = null;
  try { ac = tienAc(); } catch (e) { }
  if (!ac) return true;
  if (ma !== 'giong') { try { tienKeuChuong(ac); } catch (e) { } return true; }
  if (TIEN_BUF) { try { tienPhatTep(ac, TIEN_BUF); } catch (e) { } return true; }
  tienGiaiMa(ac).then(function (buf) { tienPhatTep(ac, buf); }, function () { try { tienKeuChuong(ac); } catch (e) { } });
  return true;
}

/* Khối "Âm báo tiền chuyển khoản về" trong bảng Chọn chuông. */
function tienKhoiChonBao() {
  var dang = tienMauBao();
  var m = TIEN_MAU_BAO.filter(function (x) { return x.ma === dang; })[0] || TIEN_MAU_BAO[0];
  return '<div style="margin-top:14px;padding-top:12px;border-top:1px solid #eee">' +
    '<div style="font-weight:700;font-size:14px;margin-bottom:8px">💸 Âm báo tiền chuyển khoản về</div>' +
    '<div style="display:flex;flex-wrap:wrap;gap:8px">' + TIEN_MAU_BAO.map(function (x) {
      var on = x.ma === dang;
      return '<button data-tienmau="' + h(x.ma) + '" aria-pressed="' + on + '" style="min-height:44px;padding:0 14px;border-radius:999px;' +
        'font-size:13.5px;cursor:pointer;border:1.5px solid ' + (on ? '#15803d;background:#dcfce7;color:#166534;font-weight:700' : '#d4d4d8;background:#fff;color:#27272a') + '">' +
        h(x.ten + (x.ma === TIEN_MAU_MAC_DINH ? ' (mặc định)' : '')) + '</button>';
    }).join('') + '</div>' +
    '<div style="font-size:13px;color:#52525b;margin:8px 0">' + h(m.mo_ta) + ' Báo một lần cho mỗi bill khi SePay nhận đủ tiền.</div>' +
    '<button data-tiennghe="1" style="min-height:44px;padding:0 16px;border-radius:10px;border:1px solid #d4d4d8;background:#fff;font-size:13.5px;cursor:pointer">▶ Nghe thử</button>' +
    '</div>';
}

/* ---------- v1201 (anh Việt 29/12/2026: "làm thêm cả tiếng chuông báo cho tin nhắn đến của khách hàng") ----------
   Ngắn dưới 2 giây vì mỗi ngày vài trăm tin, và khác hẳn chuông đơn (dài 5 giây) lẫn âm tiền về (cao, trong).
   Mỗi máy nhớ một kiểu, có Tắt tiếng. Nhịp nghe tin ở 97-hop-thu.js (htkNhipChay). */
var TIN_KHOA_MAU = 'vgb_tin_mau_bao', TIN_KHOA_LUC = 'vgb_tin_luc_keu', TIN_KHOA_MOC = 'vgb_tin_moc_nghe', TIN_GIAN = 10000;
var TIN_MAU_BAO = [
  { ma: 'hai_not', ten: 'Hai nốt', mo_ta: 'Hai nốt ấm đi lên, nghe là biết có tin.' },
  { ma: 'giot_nuoc', ten: 'Giọt nước', mo_ta: 'Một tiếng nhỏ và trong, hợp chỗ yên tĩnh.' },
  { ma: 'ba_go', ten: 'Ba tiếng gõ', mo_ta: 'Ba tiếng trầm, rõ, hợp chỗ ồn.' },
  { ma: 'tat', ten: 'Tắt tiếng', mo_ta: 'Máy này không kêu khi khách nhắn. Thông báo trên điện thoại vẫn như cũ.' }
];
function tinMauBao() {
  var ma = '';
  try { ma = localStorage.getItem(TIN_KHOA_MAU) || ''; } catch (e) { }
  return TIN_MAU_BAO.some(function (m) { return m.ma === ma; }) ? ma : 'hai_not';
}
function tinDatMauBao(ma) { try { localStorage.setItem(TIN_KHOA_MAU, ma); } catch (e) { } }
function tinBat() { return tinMauBao() !== 'tat'; }
/* THUẦN: các nốt của một kiểu, Tắt tiếng thì không có nốt nào. */
function tinNotChuong(ma) {
  if (ma === 'tat') return [];
  if (ma === 'giot_nuoc') return [{ t: 0, f: 1174.66, d: 0.25, v: 0.6, k: 'gio' }, { t: 0.09, f: 1760, d: 0.8, v: 0.6, k: 'gio' }];
  if (ma === 'ba_go') return [0, 0.17, 0.34].map(function (t, i) { return { t: t, f: i === 2 ? 659.25 : 440, d: i === 2 ? 1 : 0.4, v: 0.95, k: 'ong' }; });
  return [{ t: 0, f: 587.33, d: 0.7, v: 0.8, k: 'hop' }, { t: 0.16, f: 880, d: 1.3, v: 0.8, k: 'hop' }];
}
/* Máy chưa được chạm lần nào thì loa còn khoá: bỏ tiếng này, không để dồn lại kêu một loạt ở cú chạm sau.
   duoc(): hỏi lần cuối ngay trước khi phát, chỉ gọi khi loa đã mở. */
function tinKeu(duoc) {
  var not = tinNotChuong(tinMauBao()), ac = null;
  if (!not.length) return;
  try { ac = tienAc(); } catch (e) { }
  if (!ac) return;
  var phat = function () { try { if (ac.state === 'running' && (!duoc || duoc())) tienKeuChuong(ac, not); } catch (e) { } };
  if (ac.state === 'running') phat(); else setTimeout(phat, 250);
}
/* THUẦN: so mã tin khách mới nhất máy chủ vừa trả với mã đã nghe (cu, ghi đè tại chỗ). Lượt đầu chỉ ghi nhớ. Mã trống là
   chưa có tin hoặc máy chủ vừa xoá bộ nhớ đệm: giữ mã cũ, không coi là tin mới. k: tin chung, kr: Zalo riêng của chính mình. */
function tinCoMoi(cu, r) {
  var moi = false;
  ['k', 'kr'].forEach(function (o) {
    var v = String((r || {})[o] || '');
    if (cu[o] === undefined) { cu[o] = v; return; }
    if (v && v !== cu[o]) { cu[o] = v; moi = true; }
  });
  return moi;
}
/* THUẦN: mốc mili giây của tin mới nhất trong lượt nghe, lấy từ đầu mã máy chủ phát (hop_thu_khach.ma_tin_khach). */
function tinMoc(cu) { return Math.max(parseInt(cu.k, 10) || 0, parseInt(cu.kr, 10) || 0); }
/* Khách gửi liền mấy câu thì kêu một lần trong TIN_GIAN. Mốc nằm ở localStorage nên mở hai tab cũng chỉ một tab kêu.
   Tab nào phát được tiếng mới ghi mốc: tab loa còn khoá mà ghi trước thì tab kia im theo, mất hẳn tiếng (Codex #1213).
   moc: mốc tin mới nhất đã báo, cũng nhớ chung và chỉ tăng: tab hỏi thưa, hay lời đáp cũ tới muộn, không kêu lại tin đã báo. */
function tinBao(moc) {
  if (!tinBat()) return;
  tinKeu(function () {
    var luc = 0, nay = Date.now(), cu = 0;
    try { cu = +localStorage.getItem(TIN_KHOA_MOC) || 0; } catch (e) { }
    if (moc && moc <= cu) return false;
    try { if (moc) localStorage.setItem(TIN_KHOA_MOC, String(moc)); } catch (e) { }
    try { luc = +localStorage.getItem(TIN_KHOA_LUC) || 0; } catch (e) { }
    if (nay >= luc && nay - luc < TIN_GIAN) return false;
    try { localStorage.setItem(TIN_KHOA_LUC, String(nay)); } catch (e) { }
    return true;
  });
}
function tinKhoiChonBao() {
  var dang = tinMauBao();
  var m = TIN_MAU_BAO.filter(function (x) { return x.ma === dang; })[0];
  return '<div style="font-size:14px;color:#52525b;line-height:1.5">Khách nhắn tới là máy này kêu, kể cả khi bạn đang ở màn khác của app. Vào app thì chạm vào màn một lần cho chuông bắt đầu nghe.</div>' +
    '<div style="display:flex;flex-wrap:wrap;gap:8px;margin-top:12px">' + TIN_MAU_BAO.map(function (x) {
      var on = x.ma === dang;
      return '<button data-tinmau="' + h(x.ma) + '" aria-pressed="' + on + '" style="min-height:44px;padding:0 14px;border-radius:999px;' +
        'font-size:14px;cursor:pointer;border:1.5px solid ' + (on ? '#0B7C93;background:#E4F9FD;color:#086579;font-weight:700' : '#d4d4d8;background:#fff;color:#27272a') + '">' +
        h(x.ten) + '</button>';
    }).join('') + '</div>' +
    '<div style="font-size:14px;color:#52525b;margin:10px 0">' + h(m.mo_ta) + '</div>' +
    (dang === 'tat' ? '' : '<button data-tinnghe="1" style="min-height:44px;padding:0 16px;border-radius:10px;border:1px solid #d4d4d8;background:#fff;font-size:14px;cursor:pointer">▶ Nghe thử</button>');
}

/* Mở app là giải mã sẵn tệp âm báo trong nền bằng OfflineAudioContext (không cần
   chạm, không phát ra tiếng). iPad và iPhone chỉ cho PHÁT âm thanh sau lần chạm
   đầu tiên, nên lần chạm đầu vào app thì mở loa (AudioContext); máy không có
   OfflineAudioContext thì giải mã luôn lúc đó. */
(function () {
  try {
    var O = window.OfflineAudioContext || window.webkitOfflineAudioContext;
    if (O) tienGiaiMa(new O(1, 1, 44100)).catch(function () { });
  } catch (e) { }
  try {
    if (!document.addEventListener) return;
    var mo = function () {
      document.removeEventListener('click', mo, true);
      try { var ac = tienAc(); if (ac) tienGiaiMa(ac).catch(function () { }); } catch (e) { }
    };
    document.addEventListener('click', mo, true);
  } catch (e) { }
})();
