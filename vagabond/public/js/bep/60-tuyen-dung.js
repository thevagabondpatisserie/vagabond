/* ---------------- Tuyển dụng (v622)

   Anh Việt 30/10/2026, duyệt bản đề xuất phân hệ Tuyển dụng (project doc
   de-xuat-phan-he-tuyen-dung-30-10-2026): làm ngay trong app; mọi quản lý bộ
   phận xem hồ sơ và chốt nhận người; ứng viên bắt buộc tích đồng ý lưu hồ sơ;
   buổi làm thử có trả công; bật tắt vị trí trên app là mục Tuyển dụng trên web
   đổi theo.

   Hai thẻ: Hồ sơ ứng viên (bảng trạng thái, gọi, Zalo, cập nhật, chấm phiếu,
   ghi công làm thử) và Vị trí (bật tắt Đang tuyển, sửa, mã QR cho cửa hàng).
   Con số đầu màn đo đúng điều quan trọng nhất của lao động theo ca: hồ sơ quá
   24 giờ chưa ai gọi.

   Quyền: chặn thật ở máy chủ (tuyen_dung.QUYEN_TUYEN_DUNG); danh sách dưới
   đây chỉ để ẩn ô, phải trùng tuyệt đối danh sách máy chủ (ca kiểm chốt). */
var QUYEN_TUYENDUNG = ['System Manager', 'Giám đốc', 'AP Giám đốc', 'VGB - Quản lý cửa hàng', 'Manufacturing Manager',
  'Stock Manager', 'Purchase Manager', 'Thu mua', 'Accounts Manager', 'VGB - Tuyển dụng'];
function coQuyenTuyenDung() {
  return QUYEN_TUYENDUNG.some(function (v) { return hasRole(v); });
}

var tdTab = 'hs';
var tdTt = '';
var tdVt = '';
var tdTim = '';
var tdLoc = '';
var tdKq = null;
var tdXepAi = false;
/* v631 (anh Việt 02/11/2026, duyệt mẫu "Tuyển dụng: lọc, loại ứng viên, trang
   chi tiết"). tdTt rỗng là chip mặc định "Đang xử lý" (bỏ Đã loại và Đã nhận
   việc); "tat_ca" là mọi hồ sơ; còn lại là đúng một trạng thái. tdThem là các
   chip Lọc thêm (AI từ 65 điểm, quá 24 giờ chưa gọi, nguồn). tdCt là mã hồ sơ
   đang mở ở trang chi tiết (rỗng khi đang ở danh sách); tdCtTab là thẻ đang
   mở trong trang đó. */
var tdThem = { ai65: 0, qua24: 0, nguon: '', onb: 0 };
var tdCt = '';
var tdCtTab = 'ai';
var TD_TAT_CA = 'tat_ca';
var TD_XONG = ['Dừng', 'Đã nhận việc'];
/* Hồ sơ mở thẳng từ tin Zalo: /tuyen-dung?mo=<mã hồ sơ>. Chỉ nhận khi đúng
   đường của màn này, mã chỉ gồm chữ, số, gạch nối (cùng cách 03 hvkTuDiaChi). */
function tdMoTuDiaChi(tim, duong) {
  if (String(duong || '').replace(/\/+$/, '') !== '/tuyen-dung') return '';
  var mo = '';
  try { mo = new URLSearchParams(String(tim || '')).get('mo') || ''; } catch (e) { return ''; }
  mo = String(mo).trim();
  return /^[A-Za-z0-9-]{3,40}$/.test(mo) ? mo : '';
}
var TD_MO = '';
try { TD_MO = tdMoTuDiaChi(location.search, location.pathname); } catch (eTdMo) { TD_MO = ''; }
/* Trạng thái một lượt ứng tuyển, giá trị là đúng chữ lưu trên hồ sơ. */
var TD_TT = [
  { k: 'Mới nhận', ic: '🆕', nen: '#fee4e2', chu: '#b42318', p: 'Hồ sơ vừa về, chưa ai liên hệ' },
  { k: 'Đã liên hệ', ic: '📞', nen: '#fef3c7', chu: '#92400e', p: 'Đã gọi hoặc nhắn, chờ chốt lịch' },
  { k: 'Hẹn phỏng vấn', ic: '📅', nen: '#e0f2fe', chu: '#075985', p: 'Đã có ngày giờ phỏng vấn' },
  { k: 'Làm thử', ic: '🧑‍🍳', nen: '#ede9fe', chu: '#5b21b6', p: 'Đang làm thử ca tại bếp hoặc quầy, có trả công' },
  { k: 'Đề nghị nhận việc', ic: '🤝', nen: '#ccfbf1', chu: '#115e59', p: 'Đã đề nghị, chờ ứng viên trả lời' },
  { k: 'Đã nhận việc', ic: '✅', nen: '#dcfce7', chu: '#166534', p: 'Đã nhận, chuyển sang nhận việc và thử việc' },
  /* Giá trị lưu vẫn là "Dừng" (hồ sơ cũ, báo cáo không đổi); app hiện "Đã loại". */
  { k: 'Dừng', ten: 'Đã loại', ic: '✕', nen: '#fee4e2', chu: '#b42318', p: 'Không tiếp tục, có lý do; hồ sơ giữ lại, mở lại được' },
];
var TD_CAN_HEN = ['Hẹn phỏng vấn', 'Làm thử'];

function tdTtCua(k) {
  for (var i = 0; i < TD_TT.length; i++) if (TD_TT[i].k === k) return TD_TT[i];
  return TD_TT[0];
}
function tdTen(k) { var t = tdTtCua(k); return t.k === k ? (t.ten || t.k) : k; }
function tdLuc(s) {
  var m = String(s || '').match(/(\d{4})-(\d{2})-(\d{2})[ T](\d{2}):(\d{2})/);
  return m ? new Date(+m[1], +m[2] - 1, +m[3], +m[4], +m[5]) : null;
}
/* "14:00 31/10". */
function tdGioNgay(s) {
  var m = String(s || '').match(/(\d{4})-(\d{2})-(\d{2})[ T](\d{2}):(\d{2})/);
  return m ? m[4] + ':' + m[5] + ' ' + m[3] + '/' + m[2] : '';
}
/* "nộp 3 giờ trước", "nộp 2 ngày trước". PHÉP THUẦN. */
function tdCachDay(s, bayGio) {
  var d = tdLuc(s), b = tdLuc(bayGio) || new Date();
  if (!d) return '';
  var gio = Math.max(0, Math.floor((b - d) / 3600000));
  if (gio < 1) return 'vừa nộp';
  if (gio < 48) return 'nộp ' + gio + ' giờ trước';
  return 'nộp ' + Math.floor(gio / 24) + ' ngày trước';
}
/* Lọc danh sách theo ô tìm, thẻ số đầu màn, chip trạng thái, chip vị trí. PHÉP THUẦN. */
function tdLocHs(rows, loc, homNay) {
  loc = loc || {};
  /* Ngày hôm nay của máy chủ đi CÙNG bộ lọc (loc.hom_nay), để mọi chỗ đếm chép
     lại bộ lọc (chip Lọc thêm, số theo vị trí) đều so được lịch hẹn. Trước đây
     chỉ danh sách chính truyền ngày, nên khi chọn Hẹn hôm nay các số đếm về 0
     và chip nguồn biến mất (Codex PR #532). */
  homNay = homNay || loc.hom_nay || '';
  return (rows || []).filter(function (r) {
    /* Ô tìm LỌC THÊM cùng các chip đang chọn, không thay chúng (Codex #518). */
    if (loc.tim) {
      var so = String(loc.tim).replace(/[^0-9]/g, '');
      var khop = (so.length >= 3 && so.length === String(loc.tim).replace(/[\s.+-]/g, '').length) ?
        String(r.sdt || '').indexOf(so) >= 0 : vgbKhop([r.ho_ten, r.sdt, r.ten_vi_tri, r.khu_vuc], loc.tim);
      if (!khop) return false;
    }
    if (loc.the === 'moi' && (r.trang_thai !== 'Mới nhận' || r.lien_he_luc)) return false;
    if (loc.the === 'qua_han' && !+r.qua_han) return false;
    if (loc.the === 'hen' && !(homNay && TD_CAN_HEN.indexOf(r.trang_thai) >= 0 && String(r.lich_hen || '').slice(0, 10) === homNay)) return false;
    if (loc.the === 'cong' && !(+r.tien_cong_thu > 0 && !+r.da_tra_cong)) return false;
    /* v631: không chọn chip trạng thái là "Đang xử lý": ẩn hồ sơ Đã loại và Đã
       nhận việc. Đang bấm một số đầu màn (Chưa gọi, Hẹn hôm nay, Công chưa trả)
       thì số đó quyết, không ẩn thêm: công làm thử còn nợ của hồ sơ đã loại vẫn
       phải thấy (Codex #518 vòng 4). */
    if (!loc.tt && !loc.the && TD_XONG.indexOf(r.trang_thai) >= 0) return false;
    if (loc.tt && loc.tt !== TD_TAT_CA && r.trang_thai !== loc.tt) return false;
    if (loc.vt && r.vi_tri !== loc.vt) return false;
    if (loc.ai65 && tdDiemXep(r) < 65) return false;
    if (loc.qua24 && !+r.qua_han) return false;
    if (loc.nguon && r.nguon !== loc.nguon) return false;
    /* v699: ứng viên đã tới bước nhận việc mà chưa có phiếu onboard. */
    if (loc.onb && !(r.onboard && r.onboard.chu === 'Chưa đề xuất')) return false;
    return true;
  });
}
/* Tên ngắn của nguồn trên chip Lọc thêm; nguồn lạ giữ nguyên chữ. */
var TD_NGUON_NGAN = { 'Web Vagabond': '🌐 Web', 'QR tại cửa hàng': '🔳 QR quầy', 'TopCV': 'TopCV', 'Trang việc làm khác': 'Trang việc làm',
  'Facebook, Zalo': 'Facebook, Zalo', 'Người quen giới thiệu': 'Người quen', 'Đến trực tiếp': 'Đến trực tiếp' };
/* Số trên chip trạng thái: đủ 7 bước kể cả bước đang 0 (anh Việt 02/11/2026),
   cộng Đang xử lý và Tất cả. Đếm trên danh sách đã qua ô tìm, vị trí và Lọc
   thêm, để số khớp đúng số thẻ hiện ra khi bấm chip. PHÉP THUẦN. */
function tdDemTt(rows, loc) {
  var goc = Object.assign({}, loc || {}, { tt: TD_TAT_CA, the: '' });
  var ds = tdLocHs(rows, goc), dem = { '': 0 };
  dem[TD_TAT_CA] = ds.length;
  TD_TT.forEach(function (t) { dem[t.k] = 0; });
  ds.forEach(function (r) {
    dem[r.trang_thai] = (dem[r.trang_thai] || 0) + 1;
    if (TD_XONG.indexOf(r.trang_thai) < 0) dem['']++;
  });
  return dem;
}
/* Hàng chip Trạng thái và Lọc thêm (mẫu 1). */
function tdChipLoc(rows, loc) {
  var dem = tdDemTt(rows, loc);
  var chip = function (attr, chu, so, dang, mau) {
    return posChipNut(attr, chu + ' <b>' + money(so || 0) + '</b>', dang, false, mau);
  };
  var tt = [chip('data-tdtt=""', 'Đang xử lý', dem[''], !tdTt && !tdLoc, '#0d9488')].concat(TD_TT.map(function (t) {
    return chip('data-tdtt="' + h(t.k) + '"', t.ic + ' ' + h(t.ten || t.k), dem[t.k], tdTt === t.k, t.k === 'Dừng' ? '#b42318' : '#0d9488');
  })).concat([chip('data-tdtt="' + TD_TAT_CA + '"', 'Tất cả', dem[TD_TAT_CA], tdTt === TD_TAT_CA, '#475467')]);
  /* Lọc thêm đếm trên các hồ sơ đang khớp chip trạng thái, bỏ chính chip đó. */
  var dang = function (bo) { var l = Object.assign({}, loc); l[bo] = bo === 'nguon' ? '' : 0; return tdLocHs(rows, l); };
  var dsAi = dang('ai65'), dsQh = dang('qua24'), dsNg = dang('nguon'), dsOb = dang('onb');
  var demNg = {};
  dsNg.forEach(function (r) { if (r.nguon) demNg[r.nguon] = (demNg[r.nguon] || 0) + 1; });
  var them = [];
  if (rows.some(function (r) { return r.ai_trang_thai === 'Đã đọc'; })) {
    them.push(chip('data-tdthem="ai65"', '✦ AI từ 65 điểm', dsAi.filter(function (r) { return tdDiemXep(r) >= 65; }).length, !!tdThem.ai65, '#6d28d9'));
  }
  them.push(chip('data-tdthem="qua24"', '⏰ Quá 24 giờ chưa gọi', dsQh.filter(function (r) { return +r.qua_han; }).length, !!tdThem.qua24, '#b42318'));
  /* v699: ứng viên đề nghị hoặc đã nhận việc mà chưa đề xuất onboard. */
  var soOb = dsOb.filter(function (r) { return r.onboard && r.onboard.chu === 'Chưa đề xuất'; }).length;
  if (soOb || tdThem.onb) them.push(chip('data-tdthem="onb"', '🧑‍💼 Chưa onboard', soOb, !!tdThem.onb, '#b42318'));
  ((tdKq && tdKq.nguon) || []).forEach(function (n) {
    if (!demNg[n] && tdThem.nguon !== n) return;
    them.push(chip('data-tdnguon="' + h(n) + '"', h(TD_NGUON_NGAN[n] || n), demNg[n], tdThem.nguon === n, '#4338ca'));
  });
  return '<div class="card" data-tdchiploc="1" style="padding:10px 12px;display:flex;flex-direction:column;gap:9px">' +
    locGon([{ ten: 'Trạng thái', html: kmHangChip(tt.join('')) }, { ten: 'Lọc thêm', nhieu: 1, html: kmHangChip(them.join('')) }], { bo: 'tdbo', boHien: tdDangLoc() }) + '</div>';
}
function tdDangLoc() {
  return !!(tdTim || tdLoc || tdTt || tdVt || tdThem.ai65 || tdThem.qua24 || tdThem.onb || tdThem.nguon);
}

function tdTomTatHtml(t) {
  var o = function (k, ic, ten, so, dong, mau) {
    return '<button class="btn gh" data-tdthe="' + k + '" style="margin:0;min-height:44px;width:100%;padding:8px 10px;text-align:left;display:block;' +
      'border-radius:11px;' + (tdLoc === k ? 'border:2px solid ' + mau + ';' : '') + '">' +
      '<div style="font-size:12.5px;color:#475467">' + ic + ' ' + ten + '</div>' +
      '<div style="font-size:18px;font-weight:800;color:' + (so ? mau : '#98a2b3') + '">' + so + '</div>' +
      '<div style="font-size:12px;color:' + (dong && k === 'moi' ? '#b42318' : '#475467') + '">' + (dong || '&nbsp;') + '</div></button>';
  };
  return '<div class="card" data-tdtom="1" style="padding:12px 13px;display:grid;grid-template-columns:1fr 1fr 1fr;gap:7px">' +
    o('moi', '🆕', 'Chưa gọi', t.moi || 0, t.qua_han ? t.qua_han + ' quá 24 giờ' : '', '#b42318') +
    o('hen', '📅', 'Hẹn hôm nay', t.hen_hom_nay || 0, '', '#075985') +
    o('cong', '💵', 'Công chưa trả', t.cong_chua_tra || 0, '', '#92400e') + '</div>';
}

function tdNut(attr, chu, kieu) {
  var st = {
    goi: 'border:1.5px solid #0d9488;color:#0d9488;background:#fff;',
    chinh: 'border:1.5px solid #52d8f0;background:#52d8f0;color:#0b2a33;',
    phu: 'border:1.5px solid #d0d5dd;color:#344054;background:#fff;',
    zalo: 'border:1.5px solid #0068ff;color:#0068ff;background:#fff;',
  }[kieu || 'phu'];
  return '<button type="button" ' + attr + ' style="' + st + 'flex:1 1 0;width:auto;min-width:0;min-height:44px;border-radius:11px;' +
    'font-size:14px;font-weight:700;cursor:pointer;margin:0;padding:0 6px;white-space:nowrap">' + chu + '</button>';
}
function tdChipTt(k) {
  var t = tdTtCua(k);
  return '<span style="background:' + t.nen + ';color:' + t.chu + ';border-radius:999px;padding:2px 9px;font-size:12px;font-weight:700;white-space:nowrap">' +
    t.ic + ' ' + h(t.ten || t.k) + '</span>';
}
/* Thanh tiến độ 1-2-3-4 (anh Việt 30/10/2026: tuyển dụng là một quá trình).
   Bốn bước và trạng thái thuộc bước nào lấy từ máy chủ (tuyen_dung.BUOC qua
   tdKq.buoc), vị trí của hồ sơ cũng do máy chủ tính (r.buoc), app chỉ vẽ.
   Bước đã qua: tròn xanh có dấu ✓. Bước đang ở: viền xanh, số đậm. Bước chưa
   tới: xám. Dừng: bước dừng là tròn đỏ dấu ✕, các bước trước xám. */
function tdThanhBuoc(r) {
  var ds = (tdKq && tdKq.buoc) || [], b = r.buoc || {};
  if (!ds.length || !b.so) return '';
  var o = [];
  ds.forEach(function (x, k) {
    var so = x.so, qua = b.xong || so < b.so, dang = !b.xong && so === b.so;
    var vien, nen, chu, ky, mauTen = '#98a2b3', dam = 600;
    if (b.dung && dang) { vien = '#d92d20'; nen = '#d92d20'; chu = '#fff'; ky = '✕'; mauTen = '#b42318'; dam = 800; }
    else if (b.dung && qua) { vien = '#98a2b3'; nen = '#98a2b3'; chu = '#fff'; ky = '✓'; mauTen = '#667085'; }
    else if (qua) { vien = '#0d9488'; nen = '#0d9488'; chu = '#fff'; ky = '✓'; mauTen = '#0f766e'; }
    else if (dang) { vien = '#0d9488'; nen = '#fff'; chu = '#0d9488'; ky = String(so); mauTen = '#0f766e'; dam = 800; }
    else { vien = '#d0d5dd'; nen = '#fff'; chu = '#98a2b3'; ky = String(so); }
    if (k) {
      var noi = (b.xong || so <= b.so) ? (b.dung ? '#98a2b3' : '#0d9488') : '#e4e7ec';
      o.push('<div style="flex:1 1 0;min-width:8px;height:2px;background:' + noi + ';margin-top:11px"></div>');
    }
    o.push('<div data-tdbuoc="' + so + '" data-tdbuoctt="' + (b.dung && dang ? 'dung' : qua ? 'qua' : dang ? 'dang' : 'chua') + '" ' +
      'style="flex:0 0 auto;display:flex;flex-direction:column;align-items:center;width:62px">' +
      '<div style="width:24px;height:24px;border-radius:999px;border:2px solid ' + vien + ';background:' + nen + ';color:' + chu +
      ';font-size:12.5px;font-weight:800;line-height:20px;text-align:center;box-sizing:border-box">' + ky + '</div>' +
      '<div style="font-size:11.5px;color:' + mauTen + ';font-weight:' + dam + ';margin-top:3px;text-align:center;white-space:nowrap">' + h(x.ten) + '</div></div>');
  });
  var cuoi = ds[ds.length - 1] || {}, cua = ds[(b.so || 1) - 1] || {};
  var nhan = b.xong ? 'Đã xong cả ' + ds.length + ' bước: ' + cuoi.ten : b.dung ? 'Loại ở bước ' + b.so + ': ' + cua.ten :
    'Bước ' + b.so + ' trên ' + ds.length + ': ' + cua.ten;
  return '<div data-tdthanh="1" role="img" aria-label="' + h(nhan) + '" style="display:flex;flex-direction:row;align-items:flex-start;' +
    'margin:9px -4px 2px">' + o.join('') + '</div>';
}
/* v631: thẻ danh sách gọn (mẫu 1): đầu thẻ, dòng AI, giờ hẹn, việc còn nợ, ba
   nút Gọi, Nhắn, Loại. Chạm vào thẻ (ngoài nút) mở trang chi tiết, nơi có
   Cập nhật, Chấm, CV, câu trả lời và nhật ký. */
function tdNutGoi(r, i) {
  var tel = String(r.sdt || '').replace(/[^0-9]/g, '');
  if (!tel) return '';
  return '<a href="tel:' + h(tel) + '" data-tdgoi="' + i + '" style="flex:1 1 0;min-width:0;min-height:44px;border-radius:11px;border:1.5px solid #0d9488;' +
    'color:#0d9488;background:#fff;font-size:14px;font-weight:700;display:flex;flex-direction:row;align-items:center;justify-content:center;text-decoration:none">📞 Gọi</a>';
}
function tdNutLoai(r, i) {
  if (r.trang_thai === 'Đã nhận việc') return '';
  if (r.trang_thai === 'Dừng') return tdNut('data-tdcn="' + i + '"', '↺ Mở lại');
  return '<button type="button" data-tdloai="' + i + '" style="flex:1 1 0;width:auto;min-width:0;min-height:44px;border-radius:11px;border:1.5px solid #fda29b;' +
    'color:#b42318;background:#fff;font-size:14px;font-weight:700;cursor:pointer;margin:0;padding:0 6px;white-space:nowrap">✕ Loại</button>';
}
function tdTheHs(r, i, bayGio) {
  var phu = [h(r.ten_vi_tri || r.vi_tri), h(r.nguon || '')];
  var cach = tdCachDay(r.creation, bayGio);
  phu.push(+r.qua_han ? '<b style="color:#b42318">' + h(cach) + ', chưa ai gọi</b>' : h(cach));
  if (+r.lan_nop > 1) phu.push('<b style="color:#92400e">nộp ' + r.lan_nop + ' lần</b>');
  var dong2 = [];
  if (r.ca_ranh) dong2.push('Ca: ' + h(r.ca_ranh));
  if (r.khu_vuc) dong2.push('Ở ' + h(r.khu_vuc));
  var hen = (TD_CAN_HEN.indexOf(r.trang_thai) >= 0 && r.lich_hen) ?
    '<div style="font-size:13.5px;color:#075985;font-weight:700;margin-top:4px">📅 ' + h(r.trang_thai === 'Làm thử' ? 'Làm thử' : 'Phỏng vấn') + ' lúc ' + h(tdGioNgay(r.lich_hen)) + '</div>' : '';
  var no = [];
  if (+r.tien_cong_thu > 0 && !+r.da_tra_cong) no.push('💵 Công làm thử ' + money(r.tien_cong_thu) + ' CHƯA trả');
  if (r.trang_thai === 'Dừng' && r.ly_do_dung) no.push('Lý do loại: ' + r.ly_do_dung);
  var dongNo = no.length ? '<div style="font-size:13px;color:#92400e;margin-top:5px;line-height:1.5">' + no.map(h).join('<br>') + '</div>' : '';
  var nut = [tdNutGoi(r, i)];
  if (String(r.sdt || '').replace(/[^0-9]/g, '')) nut.push(tdNut('data-tdnhan="' + i + '"', '💬 Nhắn', 'zalo'));
  nut.push(tdNutLoai(r, i));
  nut = nut.filter(Boolean);
  /* v702 (anh Việt 30/11/2026): nút onboard ngay trên thẻ danh sách, cùng điều kiện với trang
     chi tiết; khỏi phải mở chi tiết mới thấy. */
  var nutOb = (r.onboard || r.trang_thai === 'Đề nghị nhận việc' || r.trang_thai === 'Đã nhận việc') ?
    '<button type="button" class="btn" data-tdobl="' + i + '" style="margin:10px 0 0;min-height:46px">🧑‍💼 ' +
    (r.onboard && r.onboard.ma ? 'Mở phiếu onboard' : 'Đề xuất onboard') + '</button>' : '';
  return '<div class="card" data-tdhs="' + h(r.name) + '" data-tdct="' + i + '" style="padding:12px 13px;cursor:pointer">' +
    '<div style="display:flex;flex-direction:row;align-items:center;gap:10px">' + tdAnhDaiDien(r) +
    '<div style="flex:1;min-width:0"><div style="display:flex;flex-direction:row;justify-content:space-between;align-items:baseline;gap:8px">' +
    '<span style="font-size:16.5px;font-weight:800;color:#101828;min-width:0;overflow-wrap:anywhere">' + h(r.ho_ten) + '</span>' + tdChipTt(r.trang_thai) + '</div>' +
    '<div style="font-size:13px;color:#475467;margin-top:3px;line-height:1.5">' + phu.filter(Boolean).join(' · ') + '</div>' + obNhanUv(r) + '</div>' + tdVongAi(r) + '</div>' +
    (dong2.length ? '<div style="font-size:13px;color:#475467;margin-top:2px">' + dong2.join(' · ') + '</div>' : '') + tdDongAi(r) + hen + dongNo +
    (nut.length ? '<div style="display:flex;flex-direction:row;gap:7px;margin-top:10px">' + nut.join('') + '</div>' : '') + nutOb +
    '<button type="button" data-tdctmo="' + i + '" style="display:block;width:100%;min-height:44px;margin:4px 0 -6px;border:0;background:none;' +
    'text-align:right;font-size:13px;color:#667085;cursor:pointer;padding:0">Chạm vào thẻ để xem chi tiết ›</button></div>';
}
/* ---------- v625: AI đọc hồ sơ (anh Việt 31/10/2026, mẫu 4) ----------
   Avatar là ảnh chân dung AI cắt từ CV (không có thì chữ cái đầu tên). Vòng điểm
   0-100 là TRUNG BÌNH các tiêu chí AI chấm; nhãn đọc ở tuyen_dung_ai.NHAN_DIEM.
   AI chỉ gợi ý: không dùng giới tính, tuổi; quyết định nhận người là của quản lý. */
var TD_LK = 'display:inline-flex;align-items:center;min-height:36px;margin-right:14px;font-size:13.5px;color:#0d9488;text-decoration:none;';
var TD_TL_DA_HIEN = ['ho_ten', 'sdt', 'email', 'vi_tri', 'cv', 'luong', 'nguoi_gioi_thieu', 'nhan_them'];
function tdMauDiem(d) { d = +d || 0; return d >= 80 ? '#059669' : d >= 65 ? '#0d9488' : d >= 50 ? '#d97706' : '#b42318'; }
function tdChuCai(ten) {
  var p = String(ten || '').trim().split(/\s+/).filter(Boolean);
  return ((p.length > 1 ? p[p.length - 2].charAt(0) : '') + (p.length ? p[p.length - 1].charAt(0) : '?')).toUpperCase();
}
function tdAnhDaiDien(r) {
  var khung = 'flex:none;width:46px;height:46px;border-radius:50%;overflow:hidden;';
  if (+r.co_anh) return '<img data-tdanh="1" alt="" loading="lazy" src="/api/method/vagabond.tuyen_dung.anh_ung_vien?name=' + encodeURIComponent(r.name) +
    '&v=' + encodeURIComponent(r.ai_luc || '') + '" style="' + khung + 'object-fit:cover;background:#f2f4f7">';
  return '<span aria-hidden="true" style="' + khung + 'display:flex;flex-direction:row;align-items:center;justify-content:center;background:#ccfbf1;color:#115e59;font-weight:800;font-size:15px">' + h(tdChuCai(r.ho_ten)) + '</span>';
}
function tdVongAi(r) {
  if (r.ai_trang_thai !== 'Đã đọc' || r.ai_diem == null || r.ai_diem === '') return '';
  var d = Math.max(0, Math.min(100, +r.ai_diem || 0)), m = tdMauDiem(d);
  return '<span data-tdvongai="1" role="img" aria-label="AI chấm ' + d + ' trên 100, ' + h(r.ai_nhan || '') + '" style="flex:none;width:46px;height:46px;border-radius:50%;' +
    'background:conic-gradient(' + m + ' ' + (d * 3.6) + 'deg,#eaecf0 0);display:flex;flex-direction:row;align-items:center;justify-content:center">' +
    '<span style="width:36px;height:36px;border-radius:50%;background:#fff;display:flex;flex-direction:row;align-items:center;justify-content:center;font-size:14px;font-weight:800;color:' + m + '">' + d + '</span></span>';
}
function tdDongAi(r) {
  var st = 'font-size:13px;line-height:1.5;margin-top:6px;padding:6px 9px;border-radius:8px;';
  if (r.ai_trang_thai === 'Đã đọc') {
    return '<div data-tddongai="1" style="' + st + 'background:#f5f3ff;color:#3b0764"><b style="color:' + tdMauDiem(r.ai_diem) + '">✦ ' + h(r.ai_nhan || '') + '</b>' +
      (r.ai_tom_tat ? ' · ' + h(r.ai_tom_tat) : '') + '</div>';
  }
  if (r.ai_trang_thai === 'Đang đọc') return '<div data-tddongai="1" style="' + st + 'background:#f5f3ff;color:#5b21b6">✦ AI đang đọc hồ sơ, khoảng 1 phút. Tải lại màn để xem.</div>';
  if (r.ai_trang_thai === 'Chưa đọc được') return '<div data-tddongai="1" style="' + st + 'background:#fffaeb;color:#92400e">✦ AI chưa đọc được hồ sơ. Mở Hồ sơ AI để xem lý do và chấm lại.</div>';
  return '';
}
/* v631: thẻ Tóm tắt AI (phan 'ai': điểm, tiêu chí, điểm mạnh, câu nên hỏi,
   Chấm lại) và phần thông tin AI rút từ CV ở thẻ CV (phan 'cv'). x là kết quả
   tuyen_dung.ho_so_ai. Trước v631 đây là bảng Hồ sơ AI mở từ thẻ danh sách. */
function tdTtcAiHtml(kq) {
  var muc = function (ten, noi) { return noi ? '<div style="font-size:12px;font-weight:800;letter-spacing:.08em;color:#667085;margin:14px 0 5px">' + ten + '</div>' + noi : ''; };
  var ds = function (a) { return (a || []).length ? '<ul style="margin:0;padding-left:18px;font-size:13.5px;color:#101828;line-height:1.55">' + a.map(function (v) { return '<li>' + h(v) + '</li>'; }).join('') + '</ul>' : ''; };
  var html = muc('KINH NGHIỆM RÚT TỪ CV', ds((kq.kinh_nghiem || []).map(function (k) { return [k.viec, k.noi, k.thoi_gian].filter(Boolean).join(' · '); })));
  html += muc('HỌC VẤN', kq.hoc_van ? '<div style="font-size:13.5px;color:#101828">' + h(kq.hoc_van) + '</div>' : '');
  html += muc('KỸ NĂNG', (kq.ky_nang || []).length ? kmHangChip(kq.ky_nang.map(function (v) { return '<span style="padding:5px 10px;border-radius:999px;background:#f2f4f7;font-size:13px">' + h(v) + '</span>'; }).join('')) : '');
  html += muc('NGOẠI NGỮ', kq.ngoai_ngu ? '<div style="font-size:13.5px;color:#101828">' + h(kq.ngoai_ngu) + '</div>' : '');
  return html;
}
function tdAiHtml(x, r) {
  var kq = x.kq, html = '';
  if (!kq) {
    html = '<div style="padding:10px 0">' + (x.trang_thai === 'Đang đọc' ? 'AI đang đọc hồ sơ, khoảng 1 phút. Mở lại trang này sau ít phút.' :
      !x.trang_thai ? 'AI chưa đọc hồ sơ này. Bấm Chấm lại để AI đọc.' :
      'AI chưa đọc được hồ sơ này.' + (x.loi ? ' Lý do: ' + h(x.loi) : '')) + '</div>';
  } else {
    // Codex #523: lượt chấm mới đang chạy hay lỗi thì nói rõ, kết quả bên dưới là của lần trước.
    if (x.trang_thai === 'Đang đọc') html += '<div data-tdailuot="1" style="padding:9px 11px;border-radius:10px;background:#eff8ff;color:#175cd3;font-size:13px;margin-bottom:10px">AI đang đọc lại hồ sơ, khoảng 1 phút. Bên dưới là kết quả lần trước.</div>';
    else if (x.trang_thai && x.trang_thai !== 'Đã đọc') html += '<div data-tdailuot="1" style="padding:9px 11px;border-radius:10px;background:#fffaeb;color:#92400e;font-size:13px;margin-bottom:10px">Lần chấm lại chưa xong.' + (x.loi ? ' Lý do: ' + h(x.loi) + '.' : '') + ' Bên dưới là kết quả lần trước.</div>';
    var m = tdMauDiem(kq.diem);
    html += '<div style="display:flex;flex-direction:row;align-items:center;gap:12px;margin:4px 0 12px">' + tdVongAi({ ai_trang_thai: 'Đã đọc', ai_diem: kq.diem, ai_nhan: kq.nhan }) +
      '<div><div style="font-size:16px;font-weight:800;color:' + m + '">' + h(kq.nhan || '') + '</div><div style="font-size:12.5px;color:#475467">Điểm trung bình ' + (kq.tieu_chi || []).length + ' tiêu chí, AI chấm lúc ' + h(tdGioNgay(x.luc)) + '</div></div></div>';
    if (kq.tom_tat) html += '<div style="font-size:14px;color:#101828;line-height:1.5;margin-bottom:10px">' + h(kq.tom_tat) + '</div>';
    html += (kq.tieu_chi || []).map(function (t) {
      var mm = tdMauDiem(t.diem);
      return '<div data-tdtc="1" style="margin:8px 0"><div style="display:flex;flex-direction:row;justify-content:space-between;font-size:13.5px;color:#344054"><span>' + h(t.ten) + '</span><b style="color:' + mm + '">' + (+t.diem || 0) + '</b></div>' +
        '<div style="height:7px;border-radius:4px;background:#eaecf0;margin-top:4px"><div style="height:7px;border-radius:4px;width:' + Math.max(0, Math.min(100, +t.diem || 0)) + '%;background:' + mm + '"></div></div>' +
        (t.ly_do ? '<div style="font-size:12.5px;color:#475467;margin-top:3px">' + h(t.ly_do) + '</div>' : '') + '</div>';
    }).join('');
    var muc = function (ten, noi) { return noi ? '<div style="font-size:12px;font-weight:800;letter-spacing:.08em;color:#667085;margin:14px 0 5px">' + ten + '</div>' + noi : ''; };
    var ds = function (a) { return (a || []).length ? '<ul style="margin:0;padding-left:18px;font-size:13.5px;color:#101828;line-height:1.55">' + a.map(function (v) { return '<li>' + h(v) + '</li>'; }).join('') + '</ul>' : ''; };
    html += muc('ĐIỂM MẠNH', ds(kq.diem_manh));
    html += muc('NÊN HỎI KHI PHỎNG VẤN', ds(kq.can_hoi));
    if (!+kq.co_cv) html += '<div style="font-size:12.5px;color:#92400e;margin-top:10px">Hồ sơ chưa có CV, AI chỉ đọc câu trả lời trong form.</div>';
  }
  html += '<div style="font-size:12px;color:#98a2b3;margin-top:14px;line-height:1.5">AI chỉ gợi ý để đọc nhanh. AI không dùng giới tính, tuổi, ngoại hình. Quyết định nhận người do quản lý đưa ra sau phỏng vấn.</div>' +
    '<button type="button" class="btn gh" data-tdchamlai="1" style="margin:12px 0 0">↻ Chấm lại</button>';
  return html;
}
/* Tải CV cho hồ sơ thêm tay (TopCV, người quen gửi qua Zalo). Tải xong AI đọc lại. */
function tdTaiCv(r) {
  var inp = document.createElement('input'); inp.type = 'file'; inp.accept = 'application/pdf,image/jpeg,image/png';
  inp.onchange = async function () {
    var f = inp.files && inp.files[0]; inp.remove();
    if (!f) return;
    if (f.size > 8 * 1024 * 1024) { toast('Tệp CV lớn hơn 8 MB. Chọn tệp nhỏ hơn hoặc chụp ảnh CV.', 4000); return; }
    var fd = new FormData(); fd.append('tep', f, f.name || 'cv'); fd.append('name', r.name);
    busy(true);
    try {
      var rs = await fetch('/api/method/vagabond.tuyen_dung.tai_cv_app', { method: 'POST', credentials: 'same-origin', headers: { 'X-Frappe-CSRF-Token': csrfTok() }, body: fd });
      var txt = await rs.text();
      if (!rs.ok) throw srvErr(rs.status, txt);
      busy(false);
      toast('Đã tải CV cho ' + r.ho_ten + '. AI đang đọc, khoảng 1 phút.', 3600);
      tdVeLai();
    } catch (e) { busy(false); toast(errMsg(e), 5000); }
  };
  inp.style.display = 'none'; document.body.appendChild(inp); inp.click();
}
function tdDiemXep(r) { return r.ai_trang_thai === 'Đã đọc' && r.ai_diem !== '' && r.ai_diem != null ? +r.ai_diem : -1; }

/* Công tắc: vệt màu 46x28 nhưng vùng bấm 52x44 (AGENTS 2b.13, Codex #518 vòng 3). */
function tdCongTac(attr, bat) {
  return '<button type="button" role="switch" ' + attr + ' aria-checked="' + (bat ? 'true' : 'false') + '" style="flex:0 0 52px;width:52px;' +
    'min-height:44px;height:44px;border:0;padding:0 3px;margin:0;background:transparent;cursor:pointer;display:flex;flex-direction:row;' +
    'align-items:center;justify-content:center"><span style="position:relative;display:block;width:46px;height:28px;border-radius:14px;' +
    'background:' + (bat ? '#0d9488' : '#d0d5dd') + '"><span style="position:absolute;top:3px;' + (bat ? 'right:3px' : 'left:3px') +
    ';width:22px;height:22px;border-radius:50%;background:#fff"></span></span></button>';
}
function tdTheVt(v, i) {
  var phu = [v.ten_bo_phan, v.noi_lam, v.hinh_thuc, 'cần ' + (v.so_can || 1) + ' người'].filter(Boolean).map(h).join(' · ');
  var mau = +v.khach_thay ? '#166534' : '#475467';
  return '<div class="card" data-tdvt="' + h(v.name) + '" style="padding:12px 13px">' +
    '<div style="display:flex;flex-direction:row;justify-content:space-between;align-items:center;gap:10px">' +
    '<div style="min-width:0;flex:1 1 auto"><div style="font-size:16px;font-weight:800;overflow-wrap:anywhere">' + h(v.tieu_de) + '</div>' +
    '<div style="font-size:13px;color:#475467;margin-top:2px">' + phu + '</div></div>' +
    tdCongTac('data-tdbat="' + i + '" aria-label="Đang tuyển trên web"', +v.dang_tuyen) + '</div>' +
    '<div style="font-size:13px;color:' + mau + ';margin-top:6px">' + (+v.khach_thay ? '🌐 ' : '⏸ ') + h(v.trang_thai_web || '') +
    (v.ket_thuc ? ' · hạn ' + h(v.ket_thuc.split('-').reverse().join('/')) : '') + '</div>' +
    '<div style="display:flex;flex-direction:row;gap:7px;margin-top:10px">' +
    tdNut('data-tdhsvt="' + i + '"', '👥 ' + (v.so_ho_so || 0) + ' hồ sơ', 'goi') + tdNut('data-tdsua="' + i + '"', '✎ Sửa') + '</div></div>';
}

function tdMoSheet(html) {
  var ov = document.createElement('div'); ov.className = 'sh';
  ov.innerHTML = '<div class="shb" style="padding:16px 16px calc(env(safe-area-inset-bottom,0px) + 18px)">' +
    '<div style="width:40px;height:4px;background:#d0d5dd;border-radius:2px;margin:0 auto 8px"></div>' + html + '</div>';
  /* Bảng nằm ngoài #vgb nên không ăn luật box-sizing của app: ô nhập rộng
     100% cộng lề trong là tràn mép phải (thấy khi chụp ảnh duyệt 31/10). */
  ov.querySelectorAll('input,textarea,select').forEach(function (x) { x.style.boxSizing = 'border-box'; x.style.maxWidth = '100%'; });
  document.body.appendChild(ov);
  ov.addEventListener('click', function (e) { if (e.target === ov) ov.remove(); });
  return ov;
}
/* Lưu xong thì vẽ lại đúng màn đang đứng: trang chi tiết nếu đang mở, không
   thì danh sách. Trước v631 mọi bảng đều đưa về danh sách. */
function tdVeLai() {
  if (tdCt) { var ma = tdCt; return go(function scrTdChiTietLai() { return scrTdChiTiet(ma); }, true); }
  return go(scrTuyenDung, true);
}
async function tdGoi(method, args, xong) {
  busy(true);
  try {
    await api(method, args);
    busy(false);
    toast(xong, 3200);
    tdVeLai();
    return true;
  } catch (e) {
    busy(false);
    toast(errMsg(e), 5000);
    return false;
  }
}

/* Bảng Cập nhật: chọn trạng thái tiếp theo (chip có dòng giải thích), giờ hẹn
   khi hẹn phỏng vấn hay làm thử, ghi chú. v631: loại ứng viên đi qua nút Loại
   riêng (bắt lý do), nên bảng này không còn lựa chọn Dừng. Hồ sơ Đã loại mở
   bảng này là Mở lại, chọn sẵn bước trước khi loại. */
function tdSheetCapNhat(r) {
  var moLai = r.trang_thai === 'Dừng';
  var chon = moLai ? (r.dung_tu && r.dung_tu !== 'Mới nhận' && r.dung_tu !== 'Dừng' ? r.dung_tu : 'Đã liên hệ') :
    r.trang_thai === 'Mới nhận' ? 'Đã liên hệ' : r.trang_thai;
  var ov = tdMoSheet('<div style="font-size:18px;font-weight:700;margin:4px 0 4px">' + (moLai ? 'Mở lại hồ sơ' : 'Cập nhật hồ sơ') + '</div>' +
    (moLai ? '<div style="font-size:13px;color:#475467;margin-bottom:4px">Hồ sơ đang Đã loại' + (r.ly_do_dung ? ' (' + h(r.ly_do_dung) + ')' : '') + '. Chọn bước để tiếp tục.</div>' : '') +
    '<div style="font-size:13.5px;color:#475467;margin-bottom:4px"><b style="color:#101828">' + h(r.ho_ten) + '</b> · ' + h(r.ten_vi_tri || '') + '</div>' +
    tdThanhBuoc(r) + '<div style="height:8px"></div>' +
    '<div data-tdcntt="1" style="display:flex;flex-direction:column;gap:6px"></div>' +
    '<div data-tdhen="1" style="margin-top:12px"><div style="font-size:13.5px;font-weight:700;color:#344054;margin-bottom:6px">Ngày giờ hẹn</div>' +
    '<input class="nt" id="tdLichHen" type="datetime-local" style="height:46px" value="' + h(String(r.lich_hen || '').slice(0, 16).replace(' ', 'T')) + '"></div>' +
    '<div style="font-size:13.5px;font-weight:700;color:#344054;margin:12px 0 6px">Ghi chú (không bắt buộc)</div>' +
    '<textarea class="nt" id="tdGhiChu" rows="2" maxlength="500" placeholder="Ví dụ: hẹn mang CMND, muốn làm ca tối"></textarea>' +
    '<button class="btn" data-tdok="1" style="margin:12px 0 0">Lưu cập nhật</button>' +
    '<button class="btn gh" data-tddong="1" style="margin-top:9px">Để sau</button>');
  function ve() {
    function nutTt(t) {
      var dang = t.k === chon;
      return '<button type="button" data-tdchon="' + h(t.k) + '" aria-pressed="' + (dang ? 'true' : 'false') + '" style="margin:0;min-height:44px;width:100%;text-align:left;' +
        'padding:8px 12px;border-radius:11px;cursor:pointer;border:' + (dang ? '2px solid #0d9488;background:#f0fdfa' : '1.5px solid #e4e7ec;background:#fff') + '">' +
        '<div style="font-size:14.5px;font-weight:700;color:#101828">' + t.ic + ' ' + h(t.ten || t.k) + '</div>' +
        '<div style="font-size:12.5px;color:#475467">' + h(t.p) + '</div></button>';
    }
    function dauMuc(chu) {
      return '<div style="font-size:12.5px;font-weight:800;color:#0f766e;margin:6px 0 0;text-transform:uppercase;letter-spacing:.3px">' + chu + '</div>';
    }
    /* Xếp lựa chọn theo bốn bước của thanh tiến độ (máy chủ chia). Mới nhận
       không chọn được: đã mở Cập nhật là đã liên hệ. Dừng đi qua nút Loại. */
    var daXep = {}, khoi = [];
    ((tdKq && tdKq.buoc) || []).forEach(function (b) {
      var tt = b.tt.filter(function (k) { return k !== 'Mới nhận'; });
      tt.forEach(function (k) { daXep[k] = 1; });
      if (tt.length) khoi.push(dauMuc('Bước ' + b.so + ' · ' + h(b.ten)) + tt.map(function (k) { return nutTt(tdTtCua(k)); }).join(''));
    });
    var con = TD_TT.filter(function (t) { return t.k !== 'Mới nhận' && t.k !== 'Dừng' && !daXep[t.k]; });
    if (con.length) khoi.push(dauMuc('Trạng thái') + con.map(nutTt).join(''));
    ov.querySelector('[data-tdcntt]').innerHTML = khoi.join('');
    ov.querySelector('[data-tdhen]').style.display = TD_CAN_HEN.indexOf(chon) >= 0 ? 'block' : 'none';
  }
  ve();
  ov.addEventListener('click', function (e) {
    var t = e.target.closest('[data-tdchon]');
    if (t) { chon = t.getAttribute('data-tdchon'); ve(); return; }
    if (e.target.closest('[data-tddong]')) { ov.remove(); }
  });
  var ok = ov.querySelector('[data-tdok]');
  ok.onclick = async function () {
    var hen = ov.querySelector('#tdLichHen').value;
    if (TD_CAN_HEN.indexOf(chon) >= 0 && !hen) { toast('Chọn ngày giờ hẹn để ứng viên biết lúc nào tới.', 3500); return; }
    ok.disabled = true;
    var xong = await tdGoi('vagabond.tuyen_dung.cap_nhat', { name: r.name, trang_thai: chon, lich_hen: hen,
      ghi_chu: ov.querySelector('#tdGhiChu').value.trim() }, (moLai ? 'Đã mở lại hồ sơ ' : 'Đã cập nhật hồ sơ ') + r.ho_ten);
    if (xong) ov.remove(); else ok.disabled = false;
  };
}

/* v631: bảng Loại ứng viên (mẫu 2). Lý do bắt buộc chọn một (máy chủ giữ danh
   sách, tdKq.ly_do_dung); "Khác" thì bắt ghi thêm. Công tắc Nhắn cảm ơn qua
   Zalo bật sẵn khi có số: bấm Loại là chép tin mẫu "Cảm ơn, chưa phù hợp" và mở
   Zalo NGAY TRONG LƯỢT BẤM (trình duyệt chặn cửa sổ mở sau khi chờ máy chủ),
   rồi mới gửi lệnh loại; máy chủ ghi nhật ký lần nhắn đó. Tin không nêu lý do. */
function tdSheetLoai(r) {
  var ds = (tdKq && tdKq.ly_do_dung) || [], khac = (tdKq && tdKq.ly_do_khac) || 'Khác';
  var tel = String(r.sdt || '').replace(/[^0-9]/g, '');
  var chon = '', camOn = !!tel;
  var ov = tdMoSheet('<div style="font-size:18px;font-weight:800;margin:4px 0 4px">Loại ứng viên ' + h(r.ho_ten) + '?</div>' +
    '<div style="font-size:13.5px;color:#475467;line-height:1.5;margin-bottom:10px">Hồ sơ chuyển sang Đã loại, không xoá. Mở lại được trong trang chi tiết.</div>' +
    '<div style="font-size:13.5px;font-weight:700;color:#344054;margin-bottom:6px">Lý do (bắt buộc chọn một)</div>' +
    '<div data-tdlyds="1"></div>' +
    '<input class="nt" id="tdLoaiGhi" maxlength="120" style="height:46px;margin-top:10px">' +
    (tel ? '<div style="display:flex;flex-direction:row;align-items:center;gap:10px;margin-top:12px"><div style="flex:1;min-width:0">' +
      '<div style="font-size:14.5px;font-weight:700;color:#101828">Nhắn cảm ơn qua Zalo</div>' +
      '<div style="font-size:12.5px;color:#475467">Mở Zalo với tin soạn sẵn, lịch sự, không nêu lý do</div></div>' +
      '<span data-tdcamonvo="1"></span></div>' : '<div style="font-size:12.5px;color:#475467;margin-top:10px">Hồ sơ không có số điện thoại nên không nhắn cảm ơn được.</div>') +
    '<button class="btn" data-tdloaiok="1" style="margin:14px 0 0;background:#d92d20;border-color:#d92d20;color:#fff">✕ Loại ứng viên</button>' +
    '<button class="btn gh" data-tddong="1" style="margin-top:9px">Huỷ</button>');
  var o = ov.querySelector('#tdLoaiGhi');
  function ve() {
    ov.querySelector('[data-tdlyds]').innerHTML = kmHangChip(ds.map(function (l, k) {
      return posChipNut('data-tdlyloai="' + k + '"', h(l), chon === l, false, '#b42318');
    }).join(''));
    o.setAttribute('placeholder', chon === khac ? 'Ghi lý do (bắt buộc khi chọn Khác)' : 'Ghi thêm (không bắt buộc)');
    var vo = ov.querySelector('[data-tdcamonvo]');
    if (vo) vo.innerHTML = tdCongTac('data-tdcamon="1" aria-label="Nhắn cảm ơn qua Zalo"', camOn);
  }
  ve();
  ov.addEventListener('click', function (e) {
    var t = e.target.closest('[data-tdlyloai]');
    if (t) { chon = ds[+t.getAttribute('data-tdlyloai')]; ve(); return; }
    if (e.target.closest('[data-tdcamon]')) { camOn = !camOn; ve(); return; }
    if (e.target.closest('[data-tddong]')) { ov.remove(); return; }
    if (!e.target.closest('[data-tdloaiok]')) return;
    var ghi = String(o.value || '').trim();
    if (!chon) { toast('Chọn một lý do loại.', 3200); return; }
    if (chon === khac && ghi.length < 3) { toast('Lý do Khác: ghi thêm vài chữ để sau này còn biết vì sao.', 3600); return; }
    var guiCamOn = camOn && !!tel;
    if (guiCamOn) {
      var mau = ((tdKq && tdKq.mau_tin) || []).filter(function (m) { return m.k === 'cam_on'; })[0] || {};
      var chu = tdDienMau(mau.noi_dung, r, tdVtCua(r), (tdKq && tdKq.hotline) || '');
      try { if (window.navigator && navigator.clipboard) navigator.clipboard.writeText(chu); } catch (x) { /* máy không cho chép: vẫn mở Zalo */ }
      window.open('https://zalo.me/' + tel, '_blank');
    }
    ov.remove();
    tdGoi('vagabond.tuyen_dung.loai', { name: r.name, ly_do: chon, ghi_them: ghi, cam_on: guiCamOn ? 1 : 0 },
      'Đã loại ' + r.ho_ten + (guiCamOn ? '. Tin cảm ơn đã chép, dán vào ô chat Zalo rồi gửi.' : '.'));
  });
  return ov;
}

/* Phiếu chấm: mỗi tiêu chí của vị trí chấm 1 đến 4, kết luận, nhận xét. */
function tdSheetCham(r) {
  var vt = (tdKq.vi_tri || []).filter(function (v) { return v.name === r.vi_tri; })[0] || {};
  var tc = vt.ds_tieu_chi || tdKq.tieu_chi_mac_dinh || [];
  var diem = {}, vong = r.trang_thai === 'Làm thử' ? 'Làm thử' : 'Phỏng vấn', kl = '';
  var hang = tc.map(function (t, k) {
    return '<div style="margin-top:10px"><div style="font-size:13.5px;font-weight:700;color:#344054;margin-bottom:5px">' + h(t) + '</div>' +
      kmHangChip([1, 2, 3, 4].map(function (n) { return posChipNut('data-tdd="' + k + '|' + n + '"', String(n), false, false, '#0d9488'); }).join('')) + '</div>';
  }).join('');
  var ov = tdMoSheet('<div style="font-size:18px;font-weight:700;margin:4px 0 4px">Phiếu chấm</div>' +
    '<div style="font-size:13.5px;color:#475467">' + h(r.ho_ten) + ' · ' + h(r.ten_vi_tri || '') + '. 1 là chưa đạt, 4 là rất tốt.</div>' +
    '<div style="margin-top:10px">' + kmHangChip(['Phỏng vấn', 'Làm thử'].map(function (v) { return posChipNut('data-tdvong="' + v + '"', v, v === vong, false, '#4338ca'); }).join('')) + '</div>' +
    hang +
    '<div style="font-size:13.5px;font-weight:700;color:#344054;margin:12px 0 5px">Kết luận</div>' +
    kmHangChip(['Nên nhận', 'Cân nhắc', 'Không nên nhận'].map(function (v) { return posChipNut('data-tdkl="' + v + '"', v, false, false, '#0d9488'); }).join('')) +
    '<textarea class="nt" id="tdNhanXet" rows="2" maxlength="1000" style="margin-top:10px" placeholder="Nhận xét ngắn, dựa trên việc ứng viên đã làm hoặc đã nói"></textarea>' +
    '<button class="btn" data-tdok="1" style="margin:12px 0 0">Nộp phiếu chấm</button>' +
    '<button class="btn gh" data-tddong="1" style="margin-top:9px">Để sau</button>');
  function toMot(x, on) {
    x.style.background = on ? (x.getAttribute('data-tdvong') ? '#4338ca' : '#0d9488') : '#fff';
    x.style.color = on ? '#fff' : '#374151';
    x.setAttribute('aria-pressed', on ? 'true' : 'false');
  }
  function to(sel, dk) { ov.querySelectorAll(sel).forEach(function (x) { toMot(x, dk(x)); }); }
  ov.addEventListener('click', function (e) {
    var t = e.target.closest('[data-tdd]');
    if (t) {
      var p = t.getAttribute('data-tdd').split('|'); diem[tc[+p[0]]] = +p[1];
      /* Chỉ tô lại hàng của tiêu chí vừa chấm, hàng khác giữ nguyên. */
      ov.querySelectorAll('[data-tdd]').forEach(function (x) {
        if (x.getAttribute('data-tdd').split('|')[0] === p[0]) toMot(x, x === t);
      });
      return;
    }
    t = e.target.closest('[data-tdvong]');
    if (t) { vong = t.getAttribute('data-tdvong'); to('[data-tdvong]', function (x) { return x === t; }); return; }
    t = e.target.closest('[data-tdkl]');
    if (t) { kl = t.getAttribute('data-tdkl'); to('[data-tdkl]', function (x) { return x === t; }); return; }
    if (e.target.closest('[data-tddong]')) ov.remove();
  });
  var ok = ov.querySelector('[data-tdok]');
  ok.onclick = async function () {
    var thieu = tc.filter(function (t) { return !diem[t]; });
    if (thieu.length) { toast('Chấm đủ tiêu chí, còn thiếu: ' + thieu[0], 3500); return; }
    if (!kl) { toast('Chọn kết luận: Nên nhận, Cân nhắc hay Không nên nhận.', 3500); return; }
    ok.disabled = true;
    var xong = await tdGoi('vagabond.tuyen_dung.cham', { name: r.name, vong: vong, diem: JSON.stringify(diem), ket_luan: kl,
      nhan_xet: ov.querySelector('#tdNhanXet').value.trim() }, 'Đã nộp phiếu chấm');
    if (xong) ov.remove(); else ok.disabled = false;
  };
}

/* Công làm thử (anh Việt 30/10/2026: làm thử có trả công). Giờ và tiền gợi ý
   theo vị trí; ghi là đã trả khi đưa tiền thật. */
function tdSheetCong(r) {
  var vt = (tdKq.vi_tri || []).filter(function (v) { return v.name === r.vi_tri; })[0] || {};
  var gio = +r.gio_lam_thu || +vt.gio_lam_thu || 4, tien = +r.tien_cong_thu || +vt.cong_lam_thu || '';
  var ov = tdMoSheet('<div style="font-size:18px;font-weight:700;margin:4px 0 4px">Công làm thử</div>' +
    '<div style="font-size:13.5px;color:#475467;margin-bottom:10px">' + h(r.ho_ten) + ' · ' + h(r.ten_vi_tri || '') + '</div>' +
    '<div style="display:grid;grid-template-columns:1fr 1fr;gap:10px">' +
    '<label style="font-size:13.5px;font-weight:700;color:#344054">Số giờ<input class="nt" id="tdGio" data-oso="1" inputmode="decimal" style="height:46px;margin-top:5px" value="' + h(gio) + '"></label>' +
    '<label style="font-size:13.5px;font-weight:700;color:#344054">Tiền công (đ)<input class="nt" id="tdTien" data-oso="tien" inputmode="numeric" style="height:46px;margin-top:5px" value="' + h(tien) + '"></label></div>' +
    '<div style="font-size:12.5px;color:#475467;margin-top:8px">Tiền gợi ý lấy từ vị trí. Trả tại quầy hoặc chuyển khoản rồi bấm Đã trả để không sót.</div>' +
    '<button class="btn" data-tdtra="1" style="margin:12px 0 0">Đã trả công</button>' +
    (+r.tien_cong_thu > 0 ? '' : '<button class="btn gh" data-tdghi="1" style="margin-top:9px">Ghi công, trả sau</button>') +
    '<button class="btn gh" data-tddong="1" style="margin-top:9px">Để sau</button>');
  async function luu(daTra, nut) {
    nut.disabled = true;
    var xong = await tdGoi('vagabond.tuyen_dung.ghi_cong_thu', { name: r.name, gio: ov.querySelector('#tdGio').value,
      tien: ov.querySelector('#tdTien').value, da_tra: daTra ? 1 : 0 }, daTra ? 'Đã ghi trả công làm thử' : 'Đã ghi công làm thử');
    if (xong) ov.remove(); else nut.disabled = false;
  }
  ov.addEventListener('click', function (e) {
    var t = e.target.closest('[data-tdtra]'); if (t) { luu(true, t); return; }
    t = e.target.closest('[data-tdghi]'); if (t) { luu(false, t); return; }
    if (e.target.closest('[data-tddong]')) ov.remove();
  });
}

/* ---------- Liên hệ ứng viên như chăm sóc khách hàng (anh Việt 30/10/2026) ----------
   Gọi, nhắn Zalo, nhắn SMS từ chính điện thoại quản lý với tin soạn sẵn; mỗi
   lần liên hệ ghi vào nhật ký hồ sơ (tuyen_dung.ghi_lien_he). Mẫu tin và kết
   quả cuộc gọi lấy từ máy chủ (tuyen_dung.MAU_TIN, KET_QUA_GOI), ở đây chỉ điền
   chỗ trống. PHÉP THUẦN. */
function tdDienMau(noiDung, r, vt, hotline) {
  var gio = tdGioNgay(r.lich_hen);
  var cong = +r.tien_cong_thu || +(vt && vt.cong_lam_thu) || 0;
  var gt = {
    ten: r.ho_ten || 'bạn', vi_tri: r.ten_vi_tri || (vt && vt.tieu_de) || '',
    gio: gio ? gio.replace(' ', ' ngày ') : '(điền giờ hẹn)',
    noi_lam: (vt && vt.noi_lam) || '(điền nơi làm)',
    cong: cong ? money(cong) + 'đ' : 'theo số giờ làm', hotline: hotline || ''
  };
  return String(noiDung || '').replace(/\{(\w+)\}/g, function (m, k) { return gt[k] != null ? gt[k] : m; });
}
function tdVtCua(r) {
  return ((tdKq && tdKq.vi_tri) || []).filter(function (v) { return v.name === r.vi_tri; })[0] || {};
}
async function tdGhiLienHe(r, kenh, ketQua, mau, xong) {
  try {
    await api('vagabond.tuyen_dung.ghi_lien_he', { name: r.name, kenh: kenh, ket_qua: ketQua || '', mau: mau || '' });
    toast(xong, 3200);
    tdVeLai();
  } catch (e) { toast(errMsg(e), 5000); }
}
/* Sau khi bấm Gọi: máy mở trình gọi, quay lại app là thấy bảng ghi kết quả. */
function tdSheetGoi(r) {
  var ds = (tdKq && tdKq.ket_qua_goi) || [];
  var ov = tdMoSheet('<div style="font-size:18px;font-weight:700;margin:4px 0 4px">Kết quả cuộc gọi</div>' +
    '<div style="font-size:13.5px;color:#475467;margin-bottom:10px"><b style="color:#101828">' + h(r.ho_ten) + '</b> · ' + h(r.sdt || '') + '</div>' +
    '<div style="display:flex;flex-direction:column;gap:6px">' + ds.map(function (k, j) {
      return '<button type="button" data-tdkq="' + j + '" style="margin:0;min-height:44px;width:100%;text-align:left;padding:8px 12px;border-radius:11px;' +
        'cursor:pointer;border:1.5px solid #e4e7ec;background:#fff"><div style="font-size:14.5px;font-weight:700;color:#101828">' + h(k.k) + '</div>' +
        '<div style="font-size:12.5px;color:#475467">' + h(k.p) + '</div></button>';
    }).join('') + '</div>' +
    '<button class="btn gh" data-tddong="1" style="margin-top:10px">Chưa gọi, để sau</button>');
  ov.addEventListener('click', function (e) {
    var t = e.target.closest('[data-tdkq]');
    if (t) { var k = ds[+t.getAttribute('data-tdkq')].k; ov.remove(); tdGhiLienHe(r, 'Gọi', k, '', 'Đã ghi cuộc gọi: ' + k); return; }
    if (e.target.closest('[data-tddong]')) ov.remove();
  });
  return ov;
}
/* Nhắn tin: chọn mẫu (gợi ý sẵn theo trạng thái), sửa chữ nếu cần, rồi chép
   và mở Zalo, hoặc mở SMS có sẵn chữ. Máy ghi nhật ký đã nhắn bằng kênh nào. */
function tdSheetNhan(r) {
  var ds = (tdKq && tdKq.mau_tin) || [], vt = tdVtCua(r), hl = (tdKq && tdKq.hotline) || '';
  var chon = ((tdKq && tdKq.mau_theo_trang_thai) || {})[r.trang_thai] || (ds[0] && ds[0].k) || '';
  var tel = String(r.sdt || '').replace(/[^0-9]/g, '');
  var mau = function (k) { return ds.filter(function (m) { return m.k === k; })[0] || {}; };
  var ov = tdMoSheet('<div style="font-size:18px;font-weight:700;margin:4px 0 4px">Nhắn tin cho ứng viên</div>' +
    '<div style="font-size:13.5px;color:#475467;margin-bottom:10px"><b style="color:#101828">' + h(r.ho_ten) + '</b> · ' + h(tel) + '</div>' +
    '<div data-tdmauds="1" style="display:flex;flex-direction:column;gap:6px"></div>' +
    '<div style="font-size:13.5px;font-weight:700;color:#344054;margin:12px 0 5px">Nội dung (sửa được trước khi gửi)</div>' +
    '<textarea class="nt" id="tdNoiDungTin" rows="7" maxlength="1000"></textarea>' +
    '<button class="btn" data-tdzl="1" style="margin:12px 0 0">💬 Chép tin và mở Zalo</button>' +
    '<button class="btn gh" data-tdsms="1" style="margin-top:9px">✉️ Mở SMS có sẵn tin này</button>' +
    '<div style="font-size:12.5px;color:#475467;margin-top:8px;line-height:1.5">Tin gửi từ Zalo hoặc SMS trên điện thoại của bạn, không tốn phí của tiệm. Mở Zalo xong, dán tin vào ô chat rồi gửi.</div>' +
    '<button class="btn gh" data-tddong="1" style="margin-top:9px">Để sau</button>');
  var o = ov.querySelector('#tdNoiDungTin');
  function ve() {
    ov.querySelector('[data-tdmauds]').innerHTML = ds.map(function (m) {
      var dang = m.k === chon;
      return '<button type="button" data-tdmau="' + h(m.k) + '" aria-pressed="' + (dang ? 'true' : 'false') + '" style="margin:0;min-height:44px;width:100%;text-align:left;' +
        'padding:8px 12px;border-radius:11px;cursor:pointer;border:' + (dang ? '2px solid #0068ff;background:#eff6ff' : '1.5px solid #e4e7ec;background:#fff') + '">' +
        '<div style="font-size:14.5px;font-weight:700;color:#101828">' + h(m.ten) + '</div><div style="font-size:12.5px;color:#475467">' + h(m.p) + '</div></button>';
    }).join('');
    o.value = tdDienMau(mau(chon).noi_dung, r, vt, hl);
  }
  ve();
  ov.addEventListener('click', function (e) {
    var t = e.target.closest('[data-tdmau]');
    if (t) { chon = t.getAttribute('data-tdmau'); ve(); return; }
    var chu = String(o.value || '').trim();
    if (e.target.closest('[data-tdzl]')) {
      /* Mở Zalo ngay trong lượt bấm (trình duyệt chặn cửa sổ mở sau khi chờ). */
      try { if (window.navigator && navigator.clipboard) navigator.clipboard.writeText(chu); } catch (x) { /* máy không cho chép: vẫn mở Zalo */ }
      window.open('https://zalo.me/' + tel, '_blank');
      ov.remove();
      tdGhiLienHe(r, 'Zalo', '', chon, 'Đã chép tin, dán vào ô chat Zalo rồi gửi');
      return;
    }
    if (e.target.closest('[data-tdsms]')) {
      window.location.href = 'sms:' + tel + '?&body=' + encodeURIComponent(chu);
      ov.remove();
      tdGhiLienHe(r, 'SMS', '', chon, 'Đã mở SMS, bấm gửi trong máy');
      return;
    }
    if (e.target.closest('[data-tddong]')) ov.remove();
  });
  return ov;
}

/* Mã QR dán ở cửa hàng: mở form ứng tuyển, máy ghi nguồn "QR tại cửa hàng". */
async function tdSheetQr() {
  var link = (tdKq && tdKq.link_ung_tuyen) || '';
  var anh = '';
  var duong = link + (link.indexOf('?') >= 0 ? '&' : '?') + 'nguon=qr';
  try { anh = await inQrAnh(duong); } catch (e) { anh = ''; }
  tdMoSheet('<div style="font-size:18px;font-weight:700;margin:4px 0 6px">Mã QR ứng tuyển</div>' +
    '<div style="font-size:13.5px;color:#475467;line-height:1.55">In mã này dán ở quầy, cửa kính hoặc túi bánh. Ứng viên quét là mở form, hồ sơ ghi nguồn "QR tại cửa hàng".</div>' +
    (anh ? '<div style="text-align:center;margin:12px 0"><img src="' + h(anh) + '" alt="Mã QR ứng tuyển" style="width:220px;height:220px"></div>'
      : '<div style="margin:12px 0;color:#b42318;font-size:13.5px">Chưa vẽ được mã QR, dùng đường dẫn bên dưới.</div>') +
    (anh ? '<a href="' + h(anh) + '" download="ma-qr-ung-tuyen-vagabond.png" data-tdqrluu="1" style="display:flex;flex-direction:row;align-items:center;justify-content:center;min-height:46px;border-radius:12px;' +
      'border:1.5px solid #0d9488;color:#0d9488;font-weight:700;text-decoration:none;margin-bottom:10px">⬇️ Lưu ảnh mã QR để in</a>' : '') +
    '<div style="font-size:13px;word-break:break-all;background:#f8fafc;border-radius:9px;padding:8px 10px">' + h(duong) + '</div>');
}

/* Nút trên thẻ danh sách và trang chi tiết dùng chung một chỗ bắt (mỗi nút
   mang số thứ tự hồ sơ trong rows). Trả true khi đã xử lý. */
function tdBamHs(e, rows) {
  var t = e.target.closest('[data-tdloai]'); if (t) { tdSheetLoai(rows[+t.getAttribute('data-tdloai')]); return true; }
  t = e.target.closest('[data-tdcn]'); if (t) { tdSheetCapNhat(rows[+t.getAttribute('data-tdcn')]); return true; }
  t = e.target.closest('[data-tdcham]'); if (t) { tdSheetCham(rows[+t.getAttribute('data-tdcham')]); return true; }
  t = e.target.closest('[data-tdcong]'); if (t) { tdSheetCong(rows[+t.getAttribute('data-tdcong')]); return true; }
  t = e.target.closest('[data-tdnhan]'); if (t) { tdSheetNhan(rows[+t.getAttribute('data-tdnhan')]); return true; }
  t = e.target.closest('[data-tdtaicv]'); if (t) { tdTaiCv(rows[+t.getAttribute('data-tdtaicv')]); return true; }
  t = e.target.closest('[data-tdobl]');
  if (t) { var rob = rows[+t.getAttribute('data-tdobl')]; go(function () { return scrObPhieu(rob.name); }); return true; }
  t = e.target.closest('[data-tdgoi]');
  if (t) {
    /* Không chặn đường tel: để máy mở trình gọi; bảng kết quả chờ sẵn khi quay lại app. */
    var rg = rows[+t.getAttribute('data-tdgoi')];
    setTimeout(function () { tdSheetGoi(rg); }, 700);
    return true;
  }
  return false;
}

async function scrTuyenDung() {
  if (qvChan('TD', 'Tuyển dụng')) return;
  var tieuDe = 'Tuyển dụng';
  tdCt = '';
  if (!qvCo('TD', coQuyenTuyenDung())) {
    frame(tieuDe, '<div class="emp"><div class="e1">🔒</div><div>Phân hệ Tuyển dụng chỉ mở cho quản lý các bộ phận và giám đốc.</div></div>');
    return;
  }
  frame(tieuDe, '<div class="emp"><div class="e1">⏳</div><div>Đang đọc hồ sơ ứng tuyển...</div></div>');
  var kq;
  try { kq = await api('vagabond.tuyen_dung.tong_quan', {}); }
  catch (e) {
    frame(tieuDe, '<div class="emp"><div class="e1">⚠️</div><div>' + h(errMsg(e)) + ' Tải lại màn để thử lại.</div></div>');
    return;
  }
  tdKq = kq;
  if (kq.chi_doc) {
    var docBody = frame(tieuDe, tdChiDocHtml(kq.rows || []));
    docBody.addEventListener('click', function (e) { var el = e.target.closest('[data-td-doc]'); if (el) go(function () { return scrTdChiTiet(el.getAttribute('data-td-doc')); }); });
    return;
  }
  /* Mở từ tin Zalo (/tuyen-dung?mo=...): vào thẳng trang chi tiết, một lần. */
  if (TD_MO) {
    var moNgay = TD_MO; TD_MO = '';
    return go(function () { return scrTdChiTiet(moNgay); });
  }
  var rows = kq.rows || [], vts = kq.vi_tri || [];
  var html = '<div class="card" style="padding:10px 12px">' + kmHangChip(
    posChipNut('data-tdtab="hs"', '👥 Hồ sơ ứng viên ' + rows.length, tdTab === 'hs', false, '#0d9488') +
    posChipNut('data-tdtab="vt"', '📌 Vị trí ' + vts.filter(function (v) { return +v.dang_tuyen; }).length + '/' + vts.length, tdTab === 'vt', false, '#0d9488')) + '</div>';
  var than;
  if (tdTab === 'vt') {
    html += '<div style="display:flex;flex-direction:row;gap:7px;margin:0 14px 8px">' +
      tdNut('data-tdthemvt="1"', '+ Thêm vị trí', 'chinh') + tdNut('data-tdqr="1"', '🔳 Mã QR cửa hàng') + '</div>';
    html += vts.length ? vts.map(tdTheVt).join('') :
      '<div class="card"><div class="emp" style="padding:24px"><div class="e1">📌</div><div>Chưa có vị trí nào. Bấm Thêm vị trí, bật Đang tuyển là web hiện ngay.</div></div></div>';
    html += '<div style="font-size:12px;color:#98a2b3;margin:10px 16px 18px;line-height:1.5">Mục Tuyển dụng trên web lấy thẳng từ đây. Bật Đang tuyển là khách thấy vị trí và nộp hồ sơ được; tắt hoặc qua hạn là web ẩn ngay.</div>';
    than = frame(tieuDe, html);
  } else {
    var bayGio = kq.bay_gio || '';
    var loc = { tim: tdTim, the: tdLoc, tt: tdTt, vt: tdVt, ai65: tdThem.ai65, qua24: tdThem.qua24, nguon: tdThem.nguon, hom_nay: kq.hom_nay || '' };
    var demVt = {};
    tdLocHs(rows, Object.assign({}, loc, { vt: '' })).forEach(function (r) { demVt[r.vi_tri] = (demVt[r.vi_tri] || 0) + 1; });
    var cc = {
      ma: 'td',
      ho: [
        { k: 'vt', chon: tdVt, tatCa: 'Mọi vị trí', mau: '#4338ca', dem: Object.assign({ tat_ca: tdLocHs(rows, Object.assign({}, loc, { vt: '' })).length }, demVt),
          ds: vts.map(function (v) { return { k: v.name, ten: v.tieu_de }; }) },
      ],
      tim: { gt: tdTim, goiY: '🔎 Tìm tên, số điện thoại' }, bo: 'khong',
    };
    html += tdTomTatHtml(kq.tom_tat || {});
    html += tdChipLoc(rows, loc);
    html += dsCongCu(cc);
    html += '<div style="display:flex;flex-direction:row;gap:7px;margin:0 14px 8px">' + tdNut('data-tdthemhs="1"', '+ Thêm hồ sơ (TopCV, người quen...)', 'goi') + '</div>';
    var ds = tdLocHs(rows, loc);
    var coAi = rows.some(function (r) { return r.ai_trang_thai === 'Đã đọc'; });
    if (coAi) {
      html += '<div style="margin:0 14px 8px">' + kmHangChip(posChipNut('data-tdxepai="1"', '✦ Xếp theo điểm AI', tdXepAi, false, '#6d28d9')) +
        '<div style="font-size:12px;color:#667085;margin-top:4px">' + (tdXepAi ? 'Hồ sơ điểm cao lên trước; hồ sơ AI chưa đọc xếp cuối.' : 'Đang xếp hồ sơ mới nộp lên trước.') + '</div></div>';
    }
    if (tdXepAi) ds = ds.slice().sort(function (a, b) { return tdDiemXep(b) - tdDiemXep(a); });
    var dangLoc = tdDangLoc();
    if (dangLoc) {
      html += '<div data-tdloc="1" style="display:flex;flex-direction:row;justify-content:space-between;align-items:center;gap:8px;flex-wrap:wrap;margin:0 14px 6px;' +
        'padding:8px 10px;border-radius:8px;background:#fffaeb;font-size:13px;color:#101828"><span>Đang lọc: ' + ds.length + ' hồ sơ. Hồ sơ khác đang ẩn.</span></div>';
    }
    if (!ds.length) {
      /* Đang ở Đang xử lý mà hồ sơ cần tìm đã loại hay đã nhận việc: chỉ đường sang Tất cả. */
      var oTatCa = (tdTt !== TD_TAT_CA) ? tdLocHs(rows, Object.assign({}, loc, { tt: TD_TAT_CA, the: '' })).length : 0;
      html += '<div class="card"><div class="emp" style="padding:24px"><div class="e1">🧑‍💼</div><div>' +
        (oTatCa ? 'Không có hồ sơ nào ở mục đang chọn. Có ' + oTatCa + ' hồ sơ khớp ở các mục khác.' :
          rows.length ? 'Không có hồ sơ nào khớp bộ lọc. Bấm Bỏ lọc để xem hết.' :
          vts.some(function (v) { return +v.khach_thay; }) ? 'Chưa có hồ sơ nào. Hồ sơ nộp trên web hiện ở đây ngay.' :
            'Chưa có hồ sơ nào. Mở thẻ Vị trí, thêm vị trí và bật Đang tuyển để web nhận hồ sơ.') + '</div>' +
        (oTatCa ? '<button type="button" class="btn gh" data-tdtt="' + TD_TAT_CA + '" style="margin:12px auto 0;width:auto;padding:0 18px">Xem ở Tất cả (' + oTatCa + ')</button>' : '') +
        '</div></div>';
    } else {
      html += ds.map(function (r) { return tdTheHs(r, rows.indexOf(r), bayGio); }).join('');
    }
    html += '<div style="font-size:12px;color:#98a2b3;margin:10px 16px 18px;line-height:1.5">Hồ sơ không được nhận tự xoá thông tin cá nhân khi hết ' +
      (+kq.thang_luu || 12) + ' tháng lưu mà ứng viên đã đồng ý.</div>';
    than = frame(tieuDe, html);
    dsCongCuNoi(than, cc, function (ho, k) {
      if (ho === 'vt') tdVt = k;
      else if (ho === 'tim') tdTim = k;
      go(scrTuyenDung, true);
    });
  }
  than.addEventListener('click', function (e) {
    var t = e.target.closest('[data-tdtab]');
    if (t) { tdTab = t.getAttribute('data-tdtab'); go(scrTuyenDung, true); return; }
    t = e.target.closest('[data-tdthe]');
    if (t) { var k = t.getAttribute('data-tdthe'); tdLoc = tdLoc === k ? '' : k; tdTt = ''; tdTim = ''; go(scrTuyenDung, true); return; }
    t = e.target.closest('[data-tdtt]');
    if (t) { tdTt = t.getAttribute('data-tdtt'); tdLoc = ''; go(scrTuyenDung, true); return; }
    t = e.target.closest('[data-tdthem]');
    if (t) { var kt = t.getAttribute('data-tdthem'); tdThem[kt] = tdThem[kt] ? 0 : 1; go(scrTuyenDung, true); return; }
    t = e.target.closest('[data-tdnguon]');
    if (t) { var ng = t.getAttribute('data-tdnguon'); tdThem.nguon = tdThem.nguon === ng ? '' : ng; go(scrTuyenDung, true); return; }
    if (e.target.closest('[data-tdxepai]')) { tdXepAi = !tdXepAi; go(scrTuyenDung, true); return; }
    if (e.target.closest('[data-tdbo]')) { tdLoc = ''; tdTt = ''; tdVt = ''; tdTim = ''; tdThem = { ai65: 0, qua24: 0, nguon: '' }; go(scrTuyenDung, true); return; }
    if (tdBamHs(e, rows)) return;
    t = e.target.closest('[data-tdct]');
    /* Chạm vào thẻ (ngoài nút, ngoài đường dẫn) là mở trang chi tiết. */
    if (t && (e.target.closest('[data-tdctmo]') || !e.target.closest('a,button'))) {
      var rc = rows[+t.getAttribute('data-tdct')];
      tdCtTab = 'ai';
      go(function () { return scrTdChiTiet(rc.name); });
      return;
    }
    if (e.target.closest('[data-tdthemhs]')) { go(scrTdThemHs); return; }
    if (e.target.closest('[data-tdthemvt]')) { go(function () { return scrTdViTri(''); }); return; }
    if (e.target.closest('[data-tdqr]')) { tdSheetQr(); return; }
    t = e.target.closest('[data-tdsua]'); if (t) { var vs = vts[+t.getAttribute('data-tdsua')]; go(function () { return scrTdViTri(vs.name); }); return; }
    t = e.target.closest('[data-tdhsvt]');
    if (t) { tdVt = vts[+t.getAttribute('data-tdhsvt')].name; tdTt = TD_TAT_CA; tdLoc = ''; tdTim = ''; tdTab = 'hs'; go(scrTuyenDung, true); return; }
    t = e.target.closest('[data-tdbat]');
    if (t) {
      var v = vts[+t.getAttribute('data-tdbat')], bat = !+v.dang_tuyen;
      confirmSheet(bat ? 'Bật Đang tuyển?' : 'Tắt Đang tuyển?', v.tieu_de + '\n' + (bat ? 'Web hiện vị trí này và nhận hồ sơ ngay.' : 'Web ẩn vị trí này ngay, không nhận hồ sơ mới.'),
        bat ? 'Bật, hiện trên web' : 'Tắt, ẩn khỏi web', !bat).then(function (dong) {
        if (dong) tdGoi('vagabond.tuyen_dung.bat_tat_vi_tri', { name: v.name, bat: bat ? 1 : 0 }, bat ? 'Đã bật, web đang hiện ' + v.tieu_de : 'Đã tắt, web đã ẩn ' + v.tieu_de);
      });
    }
  });
}

/* ---------- v631: trang chi tiết hồ sơ ứng viên (mẫu 3 và 4) ----------
   Mở khi chạm vào thẻ ở danh sách, hoặc thẳng từ tin Zalo (?mo=<mã>). Đầu
   trang: ảnh, tên, vị trí, nguồn, giờ nộp, trạng thái, thanh 4 bước và các
   nút Gọi, Nhắn, Cập nhật, Loại (hồ sơ Đã loại thì Mở lại). Bốn thẻ: Tóm tắt
   AI, Câu trả lời (mọi câu ứng viên điền trên web), CV, Nhật ký. Mỗi lần mở
   đọc lại tong_quan để số liệu và nhật ký luôn mới. */
var TD_CT_TAB = [['ai', '✦ Tóm tắt AI'], ['tl', 'Câu trả lời'], ['cv', 'CV'], ['nk', 'Nhật ký']];
/* Ô có sẵn trên hồ sơ, hiện ở thẻ Câu trả lời khi form web không có câu cùng
   mã (hồ sơ thêm tay, hồ sơ cũ). [mã câu form, nhãn, cách lấy giá trị]. */
var TD_CT_O = [
  ['sdt', 'Số điện thoại', function (r) { return r.sdt; }],
  ['email', 'Email', function (r) { return r.email; }],
  ['ca_ranh', 'Ca rảnh', function (r) { return r.ca_ranh; }],
  ['khu_vuc', 'Khu vực ở', function (r) { return r.khu_vuc; }],
  ['kinh_nghiem', 'Kinh nghiệm', function (r) { return r.kinh_nghiem; }],
  ['luong', 'Lương mong muốn', function (r) { return +r.luong_mong_muon > 0 ? money(r.luong_mong_muon) + ' đ/tháng' : ''; }],
  ['nguoi_gioi_thieu', 'Người giới thiệu', function (r) { return r.nguoi_gioi_thieu; }],
  ['nhan_them', 'Ứng viên nhắn', function (r) { return r.gioi_thieu; }],
];
/* Dòng của thẻ Câu trả lời. PHÉP THUẦN: câu form theo đúng thứ tự (trừ tệp CV,
   đã ở thẻ CV), câu bỏ trống ghi "Không trả lời"; rồi các ô có sẵn mà form
   không hỏi. */
function tdCauTraLoi(r) {
  var ra = [], daCo = {};
  (r.tra_loi || []).forEach(function (t) {
    daCo[t.ma] = 1;
    if (t.ma === 'cv') return;
    var v = String(t.tra_loi == null ? '' : t.tra_loi).trim();
    ra.push({ hoi: t.cau_hoi || t.ma, tra: v, trong: !v });
  });
  TD_CT_O.forEach(function (o) {
    if (daCo[o[0]]) return;
    var v = String(o[2](r) || '').trim();
    if (v) ra.push({ hoi: o[1], tra: v, trong: false });
  });
  return ra;
}
/* Nhật ký mới nhất lên đầu. Máy chủ ghi trạng thái theo giá trị lưu ("Dừng"),
   màn đọc ra đúng chữ người dùng thấy ("Đã loại"), cả dòng cũ. PHÉP THUẦN. */
function tdNhatKy(r) {
  return String(r.nhat_ky || '').split('\n').map(function (x) { return x.trim().replace(/(-> |^|: )Dừng\b/g, '$1Đã loại'); }).filter(Boolean).reverse();
}
async function scrTdChiTiet(name) {
  if (qvChan('TD', 'Hồ sơ ứng viên')) return;
  var tieuDe = 'Hồ sơ ứng viên';
  tdCt = name;
  if (!qvCo('TD', coQuyenTuyenDung())) {
    frame(tieuDe, '<div class="emp"><div class="e1">🔒</div><div>Hồ sơ ứng viên chỉ mở cho quản lý các bộ phận và giám đốc.</div></div>');
    return;
  }
  frame(tieuDe, '<div class="emp"><div class="e1">⏳</div><div>Đang mở hồ sơ...</div></div>');
  var kq;
  try { kq = await api('vagabond.tuyen_dung.tong_quan', {}); }
  catch (e) {
    frame(tieuDe, '<div class="emp"><div class="e1">⚠️</div><div>' + h(errMsg(e)) + ' Tải lại màn để thử lại.</div></div>');
    return;
  }
  if (tdCt !== name) return;
  tdKq = kq;
  var rows = kq.rows || [], i = -1;
  rows.forEach(function (x, k) { if (x.name === name) i = k; });
  if (i < 0) {
    frame(tieuDe, '<div class="emp"><div class="e1">🔎</div><div>Không thấy hồ sơ này trong danh sách. Hồ sơ đã loại hoặc đã nhận việc hơn 120 ngày không còn hiện; hồ sơ hết hạn lưu đã xoá thông tin.</div>' +
      '<button type="button" class="btn gh" data-tdvedanhsach="1" style="margin:14px auto 0;width:auto;padding:0 18px">Về danh sách hồ sơ</button></div>')
      .addEventListener('click', function (e) { if (e.target.closest('[data-tdvedanhsach]')) go(scrTuyenDung, true); });
    return;
  }
  if (kq.chi_doc) { frame(tieuDe, tdChiDocHtml([rows[i]], true)); return; }
  var r = rows[i], tel = String(r.sdt || '').replace(/[^0-9]/g, '');
  var phu = [h(r.ten_vi_tri || r.vi_tri), h(r.nguon || ''), h(tdGioNgay(r.creation))].filter(Boolean).join(' · ');
  var canh = [];
  if (+r.qua_han) canh.push('<b style="color:#b42318">' + h(tdCachDay(r.creation, kq.bay_gio)) + ', chưa ai gọi</b>');
  if (+r.lan_nop > 1) canh.push('<b style="color:#92400e">nộp ' + r.lan_nop + ' lần</b>');
  var hen = (TD_CAN_HEN.indexOf(r.trang_thai) >= 0 && r.lich_hen) ?
    '<div style="font-size:13.5px;color:#075985;font-weight:700;margin-top:8px">📅 ' + h(r.trang_thai === 'Làm thử' ? 'Làm thử' : 'Phỏng vấn') + ' lúc ' + h(tdGioNgay(r.lich_hen)) + '</div>' : '';
  var nut = [tdNutGoi(r, i)];
  if (tel) nut.push(tdNut('data-tdnhan="' + i + '"', '💬 Nhắn', 'zalo'));
  if (r.trang_thai !== 'Đã nhận việc' && r.trang_thai !== 'Dừng') nut.push(tdNut('data-tdcn="' + i + '"', 'Cập nhật', 'chinh'));
  nut.push(tdNutLoai(r, i));
  nut = nut.filter(Boolean);
  var nut2 = [];
  if (['Hẹn phỏng vấn', 'Làm thử', 'Đề nghị nhận việc', 'Đã liên hệ'].indexOf(r.trang_thai) >= 0) nut2.push(tdNut('data-tdcham="' + i + '"', '📝 Chấm phiếu'));
  if (r.trang_thai === 'Làm thử' || (+r.tien_cong_thu > 0 && !+r.da_tra_cong)) {
    nut2.push(tdNut('data-tdcong="' + i + '"', '💵 ' + (+r.tien_cong_thu > 0 ? 'Ghi đã trả công' : 'Ghi công làm thử')));
  }
  var html = '<div class="card" data-tdctdau="' + h(r.name) + '" style="padding:13px 13px 12px">' +
    '<div style="display:flex;flex-direction:row;align-items:center;gap:12px">' + tdAnhDaiDien(r) +
    '<div style="flex:1;min-width:0"><div style="font-size:18px;font-weight:800;color:#101828;overflow-wrap:anywhere">' + h(r.ho_ten) + '</div>' +
    '<div style="font-size:13px;color:#475467;margin-top:2px;line-height:1.5">' + phu + '</div>' +
    '<div style="margin-top:4px">' + tdChipTt(r.trang_thai) + (r.onboard ? ' ' + obChip(r.onboard.chu, r.onboard.mau) : '') + '</div></div></div>' +
    /* v699 (anh Việt 28/11/2026): nút onboard ngay dưới tên ứng viên. */
    (r.onboard || r.trang_thai === 'Đề nghị nhận việc' || r.trang_thai === 'Đã nhận việc' ?
      '<button type="button" class="btn" data-tdob="1" style="margin:10px 0 0;min-height:46px">' + (r.onboard && r.onboard.ma ? 'Mở phiếu onboard' : 'Đề xuất onboard') + '</button>' : '') +
    (canh.length ? '<div style="font-size:13px;margin-top:6px">' + canh.join(' · ') + '</div>' : '') +
    tdThanhBuoc(r) + hen +
    (r.trang_thai === 'Dừng' && r.ly_do_dung ? '<div style="font-size:13px;color:#b42318;margin-top:6px">Lý do loại: ' + h(r.ly_do_dung) + '</div>' : '') +
    (nut.length ? '<div style="display:flex;flex-direction:row;gap:7px;margin-top:10px">' + nut.join('') + '</div>' : '') +
    (nut2.length ? '<div style="display:flex;flex-direction:row;gap:7px;margin-top:7px">' + nut2.join('') + '</div>' : '') + '</div>';
  html += '<div class="card" style="padding:4px 6px"><div role="tablist" style="display:flex;flex-direction:row;gap:2px">' + TD_CT_TAB.map(function (t) {
    var dang = tdCtTab === t[0];
    return '<button type="button" role="tab" data-tdcttab="' + t[0] + '" aria-selected="' + (dang ? 'true' : 'false') + '" style="flex:1 1 0;min-width:0;min-height:44px;margin:0;padding:0 4px;' +
      'border:0;border-bottom:3px solid ' + (dang ? '#0d9488' : 'transparent') + ';background:none;cursor:pointer;font-size:13.5px;font-weight:' + (dang ? '800' : '600') +
      ';color:' + (dang ? '#0f766e' : '#475467') + ';white-space:nowrap">' + t[1] + '</button>';
  }).join('') + '</div></div>';
  var than = '';
  if (tdCtTab === 'tl') {
    var nop = (TD_NGUON_NGAN[r.nguon] && ['Web Vagabond', 'QR tại cửa hàng'].indexOf(r.nguon) >= 0) ?
      'Nộp trên web lúc ' + tdGioNgay(r.creation) + ', đã đồng ý lưu hồ sơ ' + (+kq.thang_luu || 12) + ' tháng.' :
      'Hồ sơ thêm tay lúc ' + tdGioNgay(r.creation) + ', nguồn ' + (r.nguon || 'khác') + '.';
    var tl = tdCauTraLoi(r);
    than = '<div style="font-size:13px;color:#475467;line-height:1.5;padding-bottom:6px">' + h(nop) + '</div>' + (tl.length ? tl.map(function (x) {
      return '<div data-tdtl="1" style="padding:9px 0;border-top:1px solid #f2f4f7"><div style="font-size:12.5px;color:#667085">' + h(x.hoi) + '</div>' +
        '<div style="font-size:14.5px;color:' + (x.trong ? '#98a2b3' : '#101828') + ';font-weight:' + (x.trong ? '400' : '600') + ';white-space:pre-line;overflow-wrap:anywhere">' +
        h(x.trong ? 'Không trả lời' : x.tra) + '</div></div>';
    }).join('') : '<div style="padding:10px 0;color:#667085">Hồ sơ này chưa có câu trả lời nào.</div>') +
      '<div style="font-size:12px;color:#98a2b3;margin-top:8px;line-height:1.5">Các câu như giới tính, ngày sinh vẫn hiện ở đây để quản lý đọc, nhưng AI không dùng khi chấm.</div>';
  } else if (tdCtTab === 'cv') {
    var lk = [];
    if (+r.co_cv) lk.push('<a href="/api/method/vagabond.tuyen_dung.xem_cv?name=' + encodeURIComponent(r.name) + '" target="_blank" rel="noopener" data-tdmocv="' + i + '" class="btn gh" style="margin:0;flex:1;display:flex;flex-direction:row;align-items:center;justify-content:center;text-decoration:none">📄 Mở CV</a>');
    if (r.lien_ket_cv) lk.push('<a href="' + h(r.lien_ket_cv) + '" target="_blank" rel="noopener" class="btn gh" style="margin:0;flex:1;display:flex;flex-direction:row;align-items:center;justify-content:center;text-decoration:none">🔗 CV trang ngoài</a>');
    lk.push('<button type="button" class="btn gh" data-tdtaicv="' + i + '" style="margin:0;flex:1">⇪ ' + (+r.co_cv ? 'Tải CV khác' : 'Tải CV lên') + '</button>');
    than = (+r.co_anh ? '<div style="text-align:center;margin:4px 0 10px"><img data-tdctanh="1" alt="Ảnh chân dung trong CV" src="/api/method/vagabond.tuyen_dung.anh_ung_vien?name=' + encodeURIComponent(r.name) +
      '&v=' + encodeURIComponent(r.ai_luc || '') + '" style="width:120px;height:120px;border-radius:16px;object-fit:cover;background:#f2f4f7"></div>' : '') +
      '<div style="display:flex;flex-direction:row;gap:8px;flex-wrap:wrap">' + lk.join('') + '</div>' +
      (+r.co_cv || r.lien_ket_cv ? '' : '<div style="font-size:13px;color:#92400e;margin-top:10px">Hồ sơ chưa có CV. Bấm Tải CV lên khi ứng viên gửi qua Zalo hay email, AI sẽ đọc lại.</div>') +
      '<div data-tdctai="cv" style="font-size:14px;color:#475467;margin-top:6px"></div>';
  } else if (tdCtTab === 'nk') {
    var nk = [];
    (r.cham || []).forEach(function (c) {
      nk.push('📝 Phiếu ' + c.vong + ' · ' + c.nguoi + ': ' + c.ket_luan + ', điểm ' + c.diem_tb + (c.nhan_xet ? '. ' + c.nhan_xet : ''));
    });
    if (+r.tien_cong_thu > 0) nk.push('💵 Công làm thử ' + money(r.tien_cong_thu) + (+r.da_tra_cong ? ', đã trả' + (r.tra_cong_boi ? ' (' + r.tra_cong_boi + ')' : '') : ', CHƯA trả'));
    if (r.trang_thai === 'Dừng' && r.ly_do_dung) nk.push('✕ Lý do loại: ' + r.ly_do_dung);
    var dong = tdNhatKy(r);
    than = (nk.length ? '<div style="font-size:13.5px;color:#101828;line-height:1.55;padding-bottom:8px">' + nk.map(h).join('<br>') + '</div>' : '') +
      (dong.length ? dong.map(function (x) { return '<div data-tdnk="1" style="font-size:13.5px;color:#344054;padding:8px 0;border-top:1px solid #f2f4f7;overflow-wrap:anywhere">' + h(x) + '</div>'; }).join('') :
        '<div style="padding:10px 0;color:#667085">Chưa có lần gọi, nhắn hay cập nhật nào.</div>');
  } else {
    than = '<div data-tdctai="ai" style="font-size:14px;color:#475467">Đang đọc tóm tắt AI...</div>';
  }
  html += '<div class="card" data-tdctthan="' + h(tdCtTab) + '" style="padding:12px 14px">' + than + '</div><div style="height:16px"></div>';
  var khung = frame(tieuDe, html);
  var oAi = khung.querySelectorAll('[data-tdctai]')[0];
  if (oAi) {
    api('vagabond.tuyen_dung.ho_so_ai', { name: r.name }).then(function (x) {
      if (tdCt !== name) return;
      if (oAi.getAttribute('data-tdctai') === 'cv') oAi.innerHTML = x && x.kq ? tdTtcAiHtml(x.kq) : '';
      else oAi.innerHTML = tdAiHtml(x || {}, r);
    }, function (e) { oAi.textContent = errMsg(e); });
  }
  khung.addEventListener('click', function (e) {
    var t = e.target.closest('[data-tdcttab]');
    if (t) { tdCtTab = t.getAttribute('data-tdcttab'); tdVeLai(); return; }
    if (e.target.closest('[data-tdob]')) { go(function () { return scrObPhieu(r.name); }); return; }
    if (e.target.closest('[data-tdchamlai]')) { tdGoi('vagabond.tuyen_dung.cham_lai', { name: r.name }, 'Đã nhờ AI đọc lại hồ sơ ' + r.ho_ten + ', khoảng 1 phút.'); return; }
    if (tdBamHs(e, rows)) return;
  });
}

/* ---------- Thêm hoặc sửa vị trí (màn lập phiếu, có bản nháp tự lưu ở 48) ---------- */
var tdVtTay = null;
var tdVtKhoiPhuc = null;
function tdVtMoi(v) {
  v = v || {};
  return {
    name: v.name || '', tieu_de: v.tieu_de || '', bo_phan: v.bo_phan || '', ten_bo_phan: v.ten_bo_phan || '', noi_lam: v.noi_lam || '',
    hinh_thuc: v.hinh_thuc || 'Toàn thời gian', so_can: v.so_can || 1, dang_tuyen: v.name ? +v.dang_tuyen : 1,
    ket_thuc: v.ket_thuc || '', noi_dung: v.noi_dung || '', yeu_cau: v.yeu_cau || '', muc_luong: v.muc_luong || '',
    tieu_chi: v.tieu_chi || '', gio_lam_thu: v.gio_lam_thu != null ? v.gio_lam_thu : 4, cong_lam_thu: v.cong_lam_thu || '',
    tuyen_gap: v.name ? +v.tuyen_gap || 0 : 0, anh_web: v.anh_web || ''
  };
}
/* v630: THUẦN. Danh sách thẻ ảnh của màn sửa vị trí: tự chọn, ảnh đã tải lên
   riêng cho vị trí (nếu có, để thấy đang chọn ảnh nào), rồi các ảnh có sẵn. */
function tdAnhRieng(anh, chon) {
  anh = String(anh || '');
  return !!anh && !(chon || []).some(function (a) { return a.url === anh; });
}
function tdDsAnhWeb(anh, chon) {
  var ds = [{ url: '', ten: 'Tự chọn theo bộ phận', mo: 'Bếp ra ảnh bếp, sales ra ảnh quầy' }];
  if (tdAnhRieng(anh, chon)) ds.push({ url: String(anh), ten: 'Ảnh đã tải lên', mo: 'Ảnh riêng của vị trí này' });
  return ds.concat(chon || []);
}
async function scrTdViTri(name) {
  var tieuDe = name ? 'Sửa vị trí' : 'Thêm vị trí';
  if (!tdKq) { try { tdKq = await api('vagabond.tuyen_dung.tong_quan', {}); } catch (e) { frame(tieuDe, '<div class="emp"><div class="e1">⚠️</div><div>' + h(errMsg(e)) + '</div></div>'); return; } }
  var goc = (tdKq.vi_tri || []).filter(function (v) { return v.name === name; })[0];
  var s = tdVtMoi(goc);
  if (tdVtKhoiPhuc && (tdVtKhoiPhuc.name || '') === (name || '')) s = Object.assign(s, tdVtKhoiPhuc);
  tdVtKhoiPhuc = null;
  tdVtTay = s;
  var o = function (nhan, id, gt, them, goiY) {
    return '<div style="font-size:13.5px;font-weight:700;color:#344054;margin:12px 0 5px">' + nhan + '</div>' +
      (them === 'nhieu' ? '<textarea class="nt" id="' + id + '" rows="3">' + h(gt) + '</textarea>' :
        '<input class="nt" id="' + id + '" style="height:46px" value="' + h(gt) + '"' + (them || '') + '>') +
      (goiY ? '<div style="font-size:12.5px;color:#475467;margin-top:4px">' + goiY + '</div>' : '');
  };
  var chipHt = (tdKq.hinh_thuc || []).map(function (x) { return posChipNut('data-tdht="' + h(x) + '"', h(x), s.hinh_thuc === x, false, '#0d9488'); }).join('');
  var chipNl = (tdKq.noi_lam || []).map(function (x) { return posChipNut('data-tdnl="' + h(x) + '"', h(x), s.noi_lam === x, false, '#4338ca'); }).join('');
  var html = '<div class="card" style="padding:12px 13px">' +
    '<div style="display:flex;flex-direction:row;align-items:center;gap:10px;justify-content:space-between">' +
    '<div><div style="font-size:15px;font-weight:700">Đang tuyển trên web</div><div style="font-size:12.5px;color:#475467">Bật là web hiện vị trí và nhận hồ sơ ngay sau khi lưu.</div></div>' +
    tdCongTac('data-tdvtbat="1" aria-label="Đang tuyển trên web"', +s.dang_tuyen) + '</div>' +
    o('Tên vị trí', 'tdTen', s.tieu_de, ' maxlength="140" placeholder="Ví dụ: Thu ngân ca tối, Phụ bếp Pastry"') +
    '<div style="font-size:13.5px;font-weight:700;color:#344054;margin:12px 0 5px">Bộ phận</div>' +
    '<button type="button" data-tdbp="1" style="margin:0;min-height:46px;width:100%;text-align:left;padding:8px 12px;border-radius:10px;border:1.5px solid #d0d5dd;background:#fff;cursor:pointer;font-size:15px">' +
    (s.ten_bo_phan ? h(s.ten_bo_phan) : '<span style="color:#98a2b3">Chọn bộ phận</span>') + ' <span style="float:right;color:#98a2b3">›</span></button>' +
    '<div style="font-size:13.5px;font-weight:700;color:#344054;margin:12px 0 5px">Nơi làm</div>' + kmHangChip(chipNl) +
    '<input class="nt" id="tdNoiLam" style="height:46px;margin-top:8px" maxlength="140" value="' + h(s.noi_lam) + '" placeholder="Hoặc gõ nơi làm khác">' +
    '<div style="font-size:13.5px;font-weight:700;color:#344054;margin:12px 0 5px">Hình thức</div>' + kmHangChip(chipHt) +
    '<div style="display:grid;grid-template-columns:1fr 1fr;gap:10px">' +
    '<div>' + o('Số người cần', 'tdSoCan', s.so_can, ' data-oso="tien" inputmode="numeric"') + '</div>' +
    '<div>' + o('Hạn nhận hồ sơ', 'tdKetThuc', s.ket_thuc, ' type="date"') + '</div></div>' +
    '<div style="font-size:12.5px;color:#475467;margin-top:4px">Qua hạn web tự ẩn. Để trống là nhận tới khi đủ người.</div></div>' +
    '<div class="card" style="padding:12px 13px"><div style="font-size:15px;font-weight:800">Nội dung trên web</div>' +
    o('Mô tả công việc', 'tdNoiDung', s.noi_dung, 'nhieu', 'Một hai câu nói việc chính.') +
    o('Yêu cầu và quyền lợi', 'tdYeuCau', s.yeu_cau, 'nhieu', 'Mỗi dòng một ý, web hiện thành danh sách.') +
    o('Mức lương (không bắt buộc)', 'tdLuong', s.muc_luong, ' maxlength="140" placeholder="Ví dụ: 25.000 đ/giờ, thưởng doanh số"') +
    '<div style="display:flex;flex-direction:row;align-items:center;gap:10px;justify-content:space-between;margin-top:14px">' +
    '<div><div style="font-size:15px;font-weight:700">Tuyển gấp</div><div style="font-size:12.5px;color:#475467">Thẻ vị trí trên web có nhãn cam Tuyển gấp.</div></div>' +
    tdCongTac('data-tdgap="1" aria-label="Tuyển gấp"', +s.tuyen_gap) + '</div>' +
    '<div style="font-size:13.5px;font-weight:700;color:#344054;margin:14px 0 5px">Ảnh trên web</div>' +
    '<div style="display:grid;grid-template-columns:repeat(auto-fill,minmax(150px,1fr));gap:8px">' +
    tdDsAnhWeb(s.anh_web, tdKq.anh_web_chon).map(function (a) {
      var on = (s.anh_web || '') === a.url;
      return '<button type="button" data-tdanhweb="' + h(a.url) + '" aria-pressed="' + on + '" style="margin:0;padding:0;text-align:left;border-radius:12px;overflow:hidden;cursor:pointer;background:#fff;' +
        'border:' + (on ? '2.5px solid #0d9488' : '1.5px solid #d0d5dd') + '">' +
        (a.url ? '<img src="' + h(a.url) + '" alt="" loading="lazy" style="display:block;width:100%;height:70px;object-fit:cover">' :
          '<span style="display:flex;height:70px;align-items:center;justify-content:center;background:#f2f4f7;font-size:22px">✨</span>') +
        '<span style="display:block;padding:6px 8px;font-size:14px;font-weight:700;color:#101828">' + h(a.ten) + '</span>' +
        '<span style="display:block;padding:0 8px 7px;font-size:13px;color:#475467;line-height:1.35">' + h(a.mo) + '</span></button>';
    }).join('') +
    /* v630 (Minh Vũ 02/11/2026): tải ảnh riêng cho vị trí, không chỉ chọn ảnh có sẵn. */
    '<button type="button" data-tdtaianhweb="1" style="margin:0;padding:0;text-align:left;border-radius:12px;overflow:hidden;cursor:pointer;background:#fff;border:1.5px dashed #0d9488">' +
    '<span style="display:flex;height:70px;align-items:center;justify-content:center;background:#f0fdfa;font-size:22px;color:#0d9488">⬆</span>' +
    '<span style="display:block;padding:6px 8px;font-size:14px;font-weight:700;color:#0f766e">' + (tdAnhRieng(s.anh_web, tdKq.anh_web_chon) ? 'Tải ảnh khác' : 'Tải ảnh lên') + '</span>' +
    '<span style="display:block;padding:0 8px 7px;font-size:13px;color:#475467;line-height:1.35">PNG, JPG hoặc WebP dưới 10 MB. Ảnh ngang hiện đẹp nhất.</span></button>' +
    '</div></div>' +
    '<div class="card" style="padding:12px 13px"><div style="font-size:15px;font-weight:800">Phỏng vấn và làm thử</div>' +
    o('Tiêu chí chấm', 'tdTieuChi', s.tieu_chi, 'nhieu', 'Mỗi dòng một tiêu chí, tối đa 8. Để trống thì dùng: ' + h((tdKq.tieu_chi_mac_dinh || []).join(', ')) + '.') +
    '<div style="display:grid;grid-template-columns:1fr 1fr;gap:10px">' +
    '<div>' + o('Số giờ làm thử', 'tdGioThu', s.gio_lam_thu, ' data-oso="1" inputmode="decimal"') + '</div>' +
    '<div>' + o('Công làm thử (đ)', 'tdCongThu', s.cong_lam_thu, ' data-oso="tien" inputmode="numeric" placeholder="Ví dụ 100000"') + '</div></div>' +
    '<div style="font-size:12.5px;color:#475467;margin-top:4px">Buổi làm thử có trả công. Số này gợi ý sẵn khi ghi công cho ứng viên.</div></div>';
  var than = frame(tieuDe, html, { footer: '<button class="btn" id="tdLuuVt" style="margin:0">' + (name ? 'Lưu vị trí' : 'Tạo vị trí') + '</button>' });
  var ban = { tdTen: 'tieu_de', tdNoiLam: 'noi_lam', tdSoCan: 'so_can', tdKetThuc: 'ket_thuc', tdNoiDung: 'noi_dung', tdYeuCau: 'yeu_cau',
    tdLuong: 'muc_luong', tdTieuChi: 'tieu_chi', tdGioThu: 'gio_lam_thu', tdCongThu: 'cong_lam_thu' };
  Object.keys(ban).forEach(function (id) {
    var el = document.getElementById(id);
    if (el) el.addEventListener('input', function () { s[ban[id]] = el.value; });
  });
  than.addEventListener('click', function (e) {
    var t = e.target.closest('[data-tdht]');
    if (t) { s.hinh_thuc = t.getAttribute('data-tdht'); go(function () { tdVtKhoiPhuc = s; return scrTdViTri(name); }, true); return; }
    t = e.target.closest('[data-tdnl]');
    if (t) { s.noi_lam = t.getAttribute('data-tdnl'); var nl = document.getElementById('tdNoiLam'); if (nl) nl.value = s.noi_lam; go(function () { tdVtKhoiPhuc = s; return scrTdViTri(name); }, true); return; }
    if (e.target.closest('[data-tdgap]')) { s.tuyen_gap = +s.tuyen_gap ? 0 : 1; go(function () { tdVtKhoiPhuc = s; return scrTdViTri(name); }, true); return; }
    if (e.target.closest('[data-tdtaianhweb]')) {
      kmChonAnhWeb(function (u) { s.anh_web = u; go(function () { tdVtKhoiPhuc = s; return scrTdViTri(name); }, true); },
        { duong: '/api/method/vagabond.tuyen_dung.tai_anh_web', bao: 'Đã tải ảnh, bấm ' + (name ? 'Lưu vị trí' : 'Tạo vị trí') + ' để web hiện ảnh này' });
      return;
    }
    t = e.target.closest('[data-tdanhweb]');
    if (t) { s.anh_web = t.getAttribute('data-tdanhweb'); go(function () { tdVtKhoiPhuc = s; return scrTdViTri(name); }, true); return; }
    if (e.target.closest('[data-tdvtbat]')) { s.dang_tuyen = +s.dang_tuyen ? 0 : 1; go(function () { tdVtKhoiPhuc = s; return scrTdViTri(name); }, true); return; }
    if (e.target.closest('[data-tdbp]')) {
      sheet('Bộ phận', (tdKq.bo_phan || []).map(function (b) { return { label: b.ten, value: b.k }; }), s.bo_phan, function (it) {
        s.bo_phan = it.value; s.ten_bo_phan = it.label; go(function () { tdVtKhoiPhuc = s; return scrTdViTri(name); }, true);
      }, true);
    }
  });
  var nut = document.getElementById('tdLuuVt');
  if (nut) nut.onclick = async function () {
    if (String(s.tieu_de || '').trim().length < 3) { toast('Điền tên vị trí.', 3000); return; }
    nut.disabled = true; busy(true);
    try {
      await api('vagabond.tuyen_dung.luu_vi_tri', { du_lieu: JSON.stringify(s), name: name || '' });
      busy(false);
      toast(+s.dang_tuyen ? 'Đã lưu, web đang hiện vị trí này' : 'Đã lưu, vị trí đang tắt trên web', 3200);
      tdTab = 'vt';
      back();
    } catch (e) { busy(false); nut.disabled = false; toast(errMsg(e), 5000); }
  };
}

/* ---------- Thêm hồ sơ tay: TopCV, trang việc làm khác, người quen, đến trực tiếp ---------- */
var tdHsTay = null;
var tdHsKhoiPhuc = null;
async function scrTdThemHs() {
  var tieuDe = 'Thêm hồ sơ';
  if (!tdKq) { try { tdKq = await api('vagabond.tuyen_dung.tong_quan', {}); } catch (e) { frame(tieuDe, '<div class="emp"><div class="e1">⚠️</div><div>' + h(errMsg(e)) + '</div></div>'); return; } }
  var vts = tdKq.vi_tri || [];
  var s = { vi_tri: tdVt || (vts[0] && vts[0].name) || '', ho_ten: '', sdt: '', email: '', khu_vuc: '', ca_ranh: [], kinh_nghiem: '',
    gioi_thieu: '', lien_ket_cv: '', nguoi_gioi_thieu: '', nguon: 'TopCV', dong_y: 0 };
  if (tdHsKhoiPhuc) s = Object.assign(s, tdHsKhoiPhuc);
  tdHsKhoiPhuc = null;
  tdHsTay = s;
  if (!vts.length) {
    frame(tieuDe, '<div class="emp"><div class="e1">📌</div><div>Chưa có vị trí nào. Thêm vị trí trước rồi mới thêm hồ sơ.</div></div>');
    return;
  }
  var o = function (nhan, id, gt, them) {
    return '<div style="font-size:13.5px;font-weight:700;color:#344054;margin:12px 0 5px">' + nhan + '</div>' +
      (them === 'nhieu' ? '<textarea class="nt" id="' + id + '" rows="2">' + h(gt) + '</textarea>' :
        '<input class="nt" id="' + id + '" style="height:46px" value="' + h(gt) + '"' + (them || '') + '>');
  };
  var html = '<div class="card" style="padding:12px 13px">' +
    '<div style="font-size:13.5px;font-weight:700;color:#344054;margin:2px 0 5px">Vị trí</div>' +
    /* Quá 8 vị trí thì mở bảng có ô tìm (AGENTS 2b.2, Codex #518), không xếp chip dài. */
    (vts.length > 8 ?
      '<button type="button" data-tdhsvtchon="1" style="margin:0;min-height:46px;width:100%;text-align:left;padding:8px 12px;border-radius:10px;border:1.5px solid #d0d5dd;background:#fff;cursor:pointer;font-size:15px">' +
        h(((vts.filter(function (v) { return v.name === s.vi_tri; })[0]) || {}).tieu_de || 'Chọn vị trí') + ' <span style="float:right;color:#98a2b3">›</span></button>' :
      kmHangChip(vts.map(function (v) { return posChipNut('data-tdhsvt2="' + h(v.name) + '"', h(v.tieu_de), s.vi_tri === v.name, false, '#4338ca'); }).join(''))) +
    '<div style="font-size:13.5px;font-weight:700;color:#344054;margin:12px 0 5px">Nguồn</div>' +
    kmHangChip((tdKq.nguon || []).map(function (x) { return posChipNut('data-tdng="' + h(x) + '"', h(x), s.nguon === x, false, '#0d9488'); }).join('')) +
    o('Họ tên', 'tdHsTen', s.ho_ten, ' maxlength="120" autocomplete="off"') +
    o('Số điện thoại', 'tdHsSdt', s.sdt, ' type="tel" inputmode="tel"') +
    '<div style="font-size:13.5px;font-weight:700;color:#344054;margin:12px 0 5px">Ca có thể làm</div>' +
    kmHangChip((tdKq.ca_ranh || []).map(function (x) { return posChipNut('data-tdca="' + h(x) + '"', h(x), s.ca_ranh.indexOf(x) >= 0, false, '#0d9488'); }).join('')) +
    o('Đang ở khu vực', 'tdHsKv', s.khu_vuc, ' maxlength="120"') +
    o('Kinh nghiệm', 'tdHsKn', s.kinh_nghiem, 'nhieu') +
    o('Đường dẫn CV (TopCV, Drive...)', 'tdHsCv', s.lien_ket_cv, ' maxlength="500" placeholder="https://"') +
    o('Người giới thiệu (nếu có)', 'tdHsGt', s.nguoi_gioi_thieu, ' maxlength="120"') +
    '<div style="display:flex;flex-direction:row;align-items:flex-start;gap:10px;margin-top:14px">' +
    tdCongTac('data-tddy="1" aria-label="Ứng viên đã đồng ý lưu hồ sơ"', +s.dong_y) +
    '<div style="font-size:13px;color:#344054;line-height:1.5">Ứng viên đã đồng ý: <i>' + h(tdKq.cau_dong_y || '') + '</i></div></div></div>';
  var than = frame(tieuDe, html, { footer: '<button class="btn" id="tdLuuHs" style="margin:0">Lưu hồ sơ</button>' });
  var ban = { tdHsTen: 'ho_ten', tdHsSdt: 'sdt', tdHsKv: 'khu_vuc', tdHsKn: 'kinh_nghiem', tdHsCv: 'lien_ket_cv', tdHsGt: 'nguoi_gioi_thieu' };
  Object.keys(ban).forEach(function (id) {
    var el = document.getElementById(id);
    if (el) el.addEventListener('input', function () { s[ban[id]] = el.value; });
  });
  var veLai = function () { go(function () { tdHsKhoiPhuc = s; return scrTdThemHs(); }, true); };
  than.addEventListener('click', function (e) {
    var t = e.target.closest('[data-tdhsvt2]'); if (t) { s.vi_tri = t.getAttribute('data-tdhsvt2'); veLai(); return; }
    if (e.target.closest('[data-tdhsvtchon]')) {
      sheet('Vị trí', vts.map(function (v) { return { label: v.tieu_de + (+v.dang_tuyen ? '' : ' (đang tắt)'), value: v.name }; }), s.vi_tri,
        function (it) { s.vi_tri = it.value; veLai(); }, true);
      return;
    }
    t = e.target.closest('[data-tdng]'); if (t) { s.nguon = t.getAttribute('data-tdng'); veLai(); return; }
    t = e.target.closest('[data-tdca]');
    if (t) { var c = t.getAttribute('data-tdca'); s.ca_ranh = s.ca_ranh.indexOf(c) >= 0 ? s.ca_ranh.filter(function (x) { return x !== c; }) : s.ca_ranh.concat([c]); veLai(); return; }
    if (e.target.closest('[data-tddy]')) { s.dong_y = +s.dong_y ? 0 : 1; veLai(); }
  });
  var nut = document.getElementById('tdLuuHs');
  if (nut) nut.onclick = async function () {
    if (!+s.dong_y) { toast('Hỏi ứng viên đã đồng ý lưu hồ sơ chưa, rồi bật ô xác nhận.', 4000); return; }
    nut.disabled = true; busy(true);
    try {
      await api('vagabond.tuyen_dung.them_ho_so', { du_lieu: JSON.stringify(s) });
      busy(false);
      toast('Đã thêm hồ sơ ' + s.ho_ten, 3000);
      tdTab = 'hs';
      back();
    } catch (e) { busy(false); nut.disabled = false; toast(errMsg(e), 5000); }
  };
}

function tdChiDocHtml(rows, chiTiet) {
  return '<div class="card" style="padding:12px 14px">Đang ẩn liên hệ, CV, đánh giá và tiền công. Chỉ người có quyền Tuyển dụng xem được.</div>' +
    '<div class="sec">' + rows.length + ' hồ sơ</div>' + (rows.length ? rows.map(function (r) {
      return '<div class="card" style="padding:12px 14px"><b>' + h(r.ho_ten || '') + '</b><div>' + h(r.ten_vi_tri || '') + '</div><div>' + h(r.trang_thai || '') + ' · ' + h(dmy(String(r.creation || '').slice(0, 10))) + '</div>' +
        (chiTiet ? '' : '<button class="btn gh" style="min-height:44px" data-td-doc="' + h(r.name) + '">Xem</button>') + '</div>';
    }).join('') : '<div class="emp">Chưa có hồ sơ trong công ty.</div>');
}
