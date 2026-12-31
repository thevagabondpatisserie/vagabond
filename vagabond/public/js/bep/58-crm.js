/* ---------------- Phân hệ Khách hàng (CRM) đợt 1, v614

   Anh Việt 26/10/2026: "giờ mình tới cái phần CRM vì rất quan trọng, chuẩn bị
   đến mùa giáng sinh, tết". Bản định hướng qua Codex rà năm điểm (PR #503),
   anh duyệt 8 màn mẫu ngày 27/10/2026. Tệp này dựng các màn:
     - Danh sách gọi của tôi (CRMGOI): Sales gọi, chép tin Zalo, ghi kết quả.
     - Nhóm khách (CRMNHOM): 6 nhóm máy chia mỗi đêm, bộ lọc đã lưu.
     - Sổ đồng ý nhận tin (CRMDY): ai đồng ý, ai từ chối, kênh nào, ở đâu.
     - Chiến dịch (CRMCD) và Hiệu quả chiến dịch (CRMHQ).
     - Khối CRM trong hồ sơ khách (18-doi-chieu-may-in.js gọi crmGanHoSo).
     - Tấm hỏi đồng ý ở quầy (13-khuyen-mai.js gọi crmTheHoi, crmSheetDongY).

   Luật nghiệp vụ chặn thật ở máy chủ (vagabond/crm.py). Màn hình chỉ HIỆN số,
   không tự tính số (QT-19). Danh sách quyền dưới đây chỉ để ẩn ô và phải trùng
   tuyệt đối danh sách máy chủ (ca kiểm thu_crm_614 chốt). */
var CRM_XEM = ['Sales User', 'Sales Manager', 'System Manager', 'VGB - Quản lý cửa hàng', 'Marketing'];
var CRM_LAP = ['Sales Manager', 'System Manager'];
function coQuyenCrm() { return CRM_XEM.some(function (v) { return hasRole(v); }); }
/* v1095 (anh Việt 27/12/2026): ô Marketing chỉ hiện với Marketing, quản lý cửa hàng, giám đốc.
   Không có Sales Manager: gói Sales nào cũng có vai đó. */
var MKT_XEM = ['Marketing', 'System Manager', 'VGB - Quản lý cửa hàng', 'Giám đốc', 'AP Giám đốc'];
function coQuyenMkt() { return MKT_XEM.some(function (v) { return hasRole(v); }); }
function crmCoLap() { return CRM_LAP.some(function (v) { return hasRole(v); }); }

/* Sáu nhóm, đúng chữ lưu ở máy chủ (crm.NHOM). */
var CRM_NHOM = ['Trung thành', 'Mới', 'Sắp rời đi', 'Đã ngủ', 'Chỉ mua dịp lễ', 'Chưa mua'];
var CRM_KENH = ['Zalo', 'Gọi điện', 'Email'];
var CRM_IC_KENH = { 'Zalo': '💬', 'Gọi điện': '📞', 'Email': '✉️', 'Zalo OA': '💠' };
/* v617: nơi ghi đồng ý, đúng chữ máy chủ (crm.NOI_GHI), kèm biểu tượng cho chip. */
var CRM_NOI_GHI = [['Quầy', '🏪'], ['Web', '🌐'], ['Zalo OA', '💠'], ['Sales gọi', '📞'], ['Hồ sơ khách', '👤'], ['Desk', '🖥']];
/* Năm bước của chiến dịch, đúng crm.BUOC_CD (ca kiểm chốt). */
var CRM_BUOC_CD = ['Soạn nháp', 'Duyệt nội dung', 'Chốt danh sách', 'Đang liên hệ', 'Kết thúc'];
var CRM_TT_GOI = ['Chưa gọi', 'Hẹn gọi lại', 'Đã xong'];

function crmNgay(s) {
  var p = String(s || '').slice(0, 10).split('-');
  return p.length === 3 && p[0] ? p[2] + '/' + p[1] + '/' + p[0] : '';
}
function crmGioNgay(s) {
  var m = String(s || '').match(/(\d{4})-(\d{2})-(\d{2})[ T](\d{2}):(\d{2})/);
  return m ? m[4] + ':' + m[5] + ' ' + m[3] + '/' + m[2] : '';
}
/* Nhãn màu cho trạng thái đồng ý: xanh đồng ý, đỏ từ chối, xám chưa hỏi. */
function crmTagDy(kenh, tt) {
  var mau = tt === 'Đồng ý' ? 'background:#d1fadf;color:#05603a' : tt === 'Từ chối' ? 'background:#fee4e2;color:#b42318' : 'background:#f2f4f7;color:#475467';
  var chu = tt === 'Đồng ý' ? kenh + ' ✓' : tt === 'Từ chối' ? kenh + ': từ chối' : kenh + ': chưa hỏi';
  return '<span data-crmdytag="' + h(kenh) + '" style="display:inline-block;font-size:12px;font-weight:600;border-radius:999px;padding:4px 10px;margin:0 6px 6px 0;' + mau + '">' + h(chu) + '</span>';
}
function crmTag(chu, kieu) {
  var st = { lam: 'background:#E4F9FD;color:#0B7C93', vang: 'background:#fef0c7;color:#93370d', xam: 'background:#f2f4f7;color:#475467', xanh: 'background:#d1fadf;color:#05603a', do: 'background:#fee4e2;color:#b42318' }[kieu || 'xam'];
  return '<span style="display:inline-block;font-size:12px;font-weight:600;border-radius:999px;padding:4px 10px;margin:0 6px 6px 0;' + st + '">' + h(chu) + '</span>';
}
function crmTrong(ic, chu) {
  return '<div class="card"><div class="emp" style="padding:24px"><div class="e1">' + ic + '</div><div>' + chu + '</div></div></div>';
}
function crmChan(chu) {
  return '<div style="font-size:12px;color:#667085;background:#fffaeb;border:1px dashed #fec84b;border-radius:10px;padding:8px 10px;margin:4px 0 12px;line-height:1.45">' + chu + '</div>';
}
function crmMoSheet(html) {
  var ov = document.createElement('div'); ov.className = 'sh';
  ov.innerHTML = '<div class="shb" style="padding:16px 16px calc(env(safe-area-inset-bottom,0px) + 18px)">' +
    '<div style="width:40px;height:4px;background:#d0d5dd;border-radius:2px;margin:0 auto 10px"></div>' + html + '</div>';
  document.body.appendChild(ov);
  ov.addEventListener('click', function (e) { if (e.target === ov) ov.remove(); });
  return ov;
}
/* Công tắc bật tắt (skill thiết kế: bật tắt dùng công tắc, không hộp tích). */
/* v617 (anh Việt 28/10: chữ lệch tỷ lệ với ô): mọi nút mở hộp chọn trong phân
   hệ dùng chung một khuôn: rộng hết dòng, chữ trái 15px đậm vừa, cao 48, mũi
   tên phải. Trước đây mỗi nút một cỡ chữ, một độ cao. */
function crmNutChon(attr, ic, chu, dis, phu) {
  return '<button type="button" class="btn gh" ' + attr + (dis ? ' disabled' : '') + ' style="margin:0;padding:10px 14px;min-height:48px;' +
    'display:flex;align-items:center;gap:10px;text-align:left;font-size:15px;font-weight:600;line-height:1.3">' +
    '<span style="flex:0 0 auto;font-size:18px">' + ic + '</span><span style="flex:1;min-width:0">' + chu +
    (phu ? '<span style="display:block;font-size:12.5px;font-weight:500;color:#667085;margin-top:2px">' + phu + '</span>' : '') + '</span>' +
    (dis ? '' : '<span style="flex:0 0 auto;color:#98a2b3;font-size:20px">&#8250;</span>') + '</button>';
}
function crmCongTac(attr, bat) {
  /* v708 (anh Việt 02/12, ảnh Tin Zalo tự động): nút là vùng bấm 52x44 trong suốt, rãnh công tắc là thẻ con.
     Bản cũ tô màu thẳng lên nút 50x30; giao diện mới kéo mọi nút cao 44 nên rãnh thành khối 50x44 méo. */
  return '<button type="button" role="switch" ' + attr + ' aria-checked="' + (bat ? 'true' : 'false') + '" style="flex:none;width:52px;height:44px;' +
    'border:0;background:none;padding:0;cursor:pointer">' +
    '<span style="display:block;position:relative;width:50px;height:30px;border-radius:15px;margin:auto;background:' + (bat ? '#12a150' : '#d0d5dd') + '">' +
    '<span style="position:absolute;top:3px;' + (bat ? 'right:3px' : 'left:3px') + ';width:24px;height:24px;border-radius:50%;background:#fff"></span></span></button>';
}
function crmDatCongTac(nut, bat) {
  nut.setAttribute('aria-checked', bat ? 'true' : 'false');
  /* v708 (Codex #643 P2): nút là vùng bấm trong suốt; màu nằm ở rãnh (thẻ con), núm là thẻ con của rãnh. */
  var ranh = nut.children[0];
  ranh.style.background = bat ? '#12a150' : '#d0d5dd';
  var c = ranh.children[0];
  c.style.left = bat ? '' : '3px';
  c.style.right = bat ? '3px' : '';
}

/* ================================================================ đồng ý */

/* Tấm hỏi khách nhận tin. noiGhi: 'Quầy' hoặc 'Hồ sơ khách'. Xong thì gọi
   xong(kq) với kết quả máy chủ, khách bỏ qua thì không gọi gì: khách vẫn là
   "chưa hỏi", lần sau quầy được hỏi lại. */
function crmSheetDongY(khach, tenKhach, dangCo, noiGhi, xong) {
  dangCo = dangCo || {};
  var bat = {};
  CRM_KENH.forEach(function (k) { bat[k] = dangCo[k] === 'Đồng ý'; });
  var cau = dangCo.cau_hoi || '';
  var html = '<div style="font-size:18px;font-weight:700;margin-bottom:4px">Hỏi khách nhận tin ưu đãi</div>' +
    '<div style="font-size:13px;color:#8a8f9c;line-height:1.45;margin-bottom:12px">Bật kênh khách đồng ý. Kênh để tắt là khách chưa đồng ý: máy không gọi, không nhắn quảng cáo qua kênh đó.</div>' +
    (cau ? '<div style="background:#f3fcfe;border:1px solid #c6f1f9;border-radius:14px;padding:12px 14px;margin-bottom:10px">' +
      '<div style="font-size:12px;color:#0B7C93;font-weight:600;margin-bottom:4px">CÂU ĐỌC CHO KHÁCH</div>' +
      '<div data-crmcau="1" style="font-size:15px;line-height:1.45">"' + h(cau) + '"</div></div>' : '') +
    '<div style="font-size:12px;color:#0B7C93;font-weight:600;margin:6px 0 2px">' + h(tenKhach || khach) + '</div>';
  CRM_KENH.forEach(function (k) {
    html += '<div style="display:flex;align-items:center;justify-content:space-between;padding:12px 0;border-bottom:1px solid #f0f2f6;font-size:15.5px;min-height:44px">' +
      CRM_IC_KENH[k] + ' ' + (k === 'Gọi điện' ? 'Cho phép gọi điện' : 'Nhận tin qua ' + k) +
      (dangCo[k] === 'Từ chối' ? ' <span style="font-size:12px;color:#b42318;margin-left:6px">đang từ chối</span>' : '') +
      '<span style="flex:1"></span>' + crmCongTac('data-crmsw="' + h(k) + '"', bat[k]) + '</div>';
  });
  /* v617: mời quan tâm Zalo OA. Khách quét mã, quan tâm OA rồi chia sẻ số là
     máy tự ghi đồng ý Zalo (nơi ghi Zalo OA), không cần bật tay ở đây. */
  if (dangCo.oa_link) {
    html += '<div data-crmoamoi="1" style="display:flex;gap:12px;align-items:center;background:#f3fcfe;border:1px solid #c6f1f9;border-radius:14px;padding:10px 12px;margin-top:12px">' +
      '<img data-crmoaqr="1" alt="Mã QR quan tâm Zalo OA" style="width:96px;height:96px;flex:0 0 96px;background:#fff;border-radius:8px">' +
      '<div style="font-size:13px;line-height:1.45;color:#344054"><b>💠 Mời quan tâm Zalo OA</b><br>Khách quét mã, bấm Quan tâm rồi chia sẻ số điện thoại: máy tự ghi đồng ý nhận tin Zalo và nối đúng hồ sơ.</div></div>';
  }
  html += '<div style="display:flex;gap:10px;margin-top:14px">' +
    '<button class="btn gh" data-crmtuchoi="1" style="margin:0;flex:1">Khách từ chối hết</button>' +
    '<button class="btn" data-crmluu="1" style="margin:0;flex:1">Lưu</button></div>' +
    '<div style="font-size:12.5px;color:#8a8f9c;text-align:center;margin-top:12px">Bấm ra ngoài để bỏ qua: khách vẫn là "chưa hỏi"</div>';
  var ov = crmMoSheet(html);
  var qr = ov.querySelector('[data-crmoaqr]');
  if (qr && typeof inQrAnh === 'function') inQrAnh(dangCo.oa_link).then(function (src) { if (src) qr.setAttribute('src', src); });
  ov.querySelectorAll('[data-crmsw]').forEach(function (n) {
    n.onclick = function () { var k = n.getAttribute('data-crmsw'); bat[k] = !bat[k]; crmDatCongTac(n, bat[k]); };
  });
  async function gui(dat) {
    busy(true);
    try {
      var kq = await api('vagabond.crm.ghi_dong_y', { khach: khach, dat: JSON.stringify(dat), noi_ghi: noiGhi || 'Quầy' });
      busy(false);
      ov.remove();
      toast(kq && kq.doi ? 'Đã ghi ' + kq.doi + ' kênh vào sổ đồng ý' : 'Không có gì đổi');
      if (xong) xong(kq);
    } catch (e) { busy(false); toast(errMsg(e), 5000); }
  }
  ov.querySelector('[data-crmluu]').onclick = function () {
    var dat = {};
    CRM_KENH.forEach(function (k) {
      if (bat[k]) dat[k] = 'Đồng ý';
      /* Tắt một kênh đang đồng ý là khách rút lại: ghi Từ chối. Tắt kênh
         chưa hỏi thì để nguyên chưa hỏi, không tự nhận thay khách. */
      else if (dangCo[k] === 'Đồng ý') dat[k] = 'Từ chối';
    });
    gui(dat);
  };
  ov.querySelector('[data-crmtuchoi]').onclick = function () {
    gui({ 'Zalo': 'Từ chối', 'Gọi điện': 'Từ chối', 'Email': 'Từ chối' });
  };
  return ov;
}

/* Dải nhắc trong khối thẻ thành viên ở màn Tính tiền. Chỉ hiện khi khách chưa
   được hỏi cả gọi điện lẫn Zalo. Không chặn thu tiền: thu ngân hỏi lúc rảnh. */
function crmTheHoi(dy) {
  if (!dy || !dy.co || !dy.can_hoi) return '';
  return '<div data-crmhoi="1" style="display:flex;align-items:center;gap:10px;margin-top:10px;background:#fffaeb;border:1.5px solid #fde68a;border-radius:10px;padding:9px 11px">' +
    '<div style="flex:1;font-size:13px;color:#92400e;line-height:1.4"><b>Chưa hỏi khách nhận tin ưu đãi</b><br>Hỏi một lần, máy nhớ cho lần sau.</div>' +
    '<button type="button" data-crmhoimo="1" style="border:0;background:#0b7c93;color:#fff;border-radius:9px;padding:0 14px;min-height:44px;font-size:13.5px;font-weight:700">Hỏi khách</button></div>';
}

/* ================================================================ hồ sơ */

/* Gắn khối CRM vào hồ sơ khách (màn Chi tiết khách hàng). Gọi sau frame. */
async function crmGanHoSo(khach, tenKhach, cua) {
  var o = document.getElementById('crmHs');
  if (!o || (!cua && !coQuyenCrm())) return;
  o.innerHTML = '<div class="card" style="padding:12px 14px;color:#98a2b3">Đang đọc phần chăm sóc khách...</div>';
  var d;
  try { d = await api(cua ? cua.ham : 'vagabond.crm.ho_so_crm', cua ? cua.tham : { khach: khach }); }
  catch (e) { if (qvLoi(e, 'Marketing')) return;
    o.innerHTML = '<div class="card" style="padding:12px 14px;color:#b42318">' + h(errMsg(e)) + '</div>';

    return;
  }
  o.innerHTML = crmVeHoSo(d);
  o.onclick = async function (e) {
    if (e.target.closest('[data-crmlhthem]')) {
      /* Nhật ký liên hệ cũ hơn: lấy tiếp 20 dòng, nối vào cuối. */
      busy(true);
      try {
        var t = await api(cua ? cua.ham : 'vagabond.crm.ho_so_crm', Object.assign({}, cua ? cua.tham : {khach:khach}, {lh_bat_dau:(d.lien_he || []).length}));
        busy(false);
        d.lien_he = (d.lien_he || []).concat(t.lien_he || []); d.lh_con_nua = t.lh_con_nua;
        o.innerHTML = crmVeHoSo(d);
      } catch (er) { busy(false); toast(errMsg(er), 5000); }
      return;
    }
    if (e.target.closest('[data-crmhsdy]')) {
      var dy = Object.assign({ cau_hoi: '', oa_link: d.oa_link || '' }, d.dong_y);
      return crmSheetDongY(khach, tenKhach, dy, 'Hồ sơ khách', function () { crmGanHoSo(khach, tenKhach, cua); });
    }
    if (e.target.closest('[data-crmhslh]')) return crmSheetLienHe(khach, function () { crmGanHoSo(khach, tenKhach, cua); });
    if (e.target.closest('[data-crmhskqc]')) return crmDatKqc(khach, !d.khong_quang_cao, function () { crmGanHoSo(khach, tenKhach, cua); });
  };
}

function crmVeHoSo(d) {
  var NHOM_MAU = { 'Trung thành': 'xanh', 'Mới': 'lam', 'Sắp rời đi': 'vang', 'Đã ngủ': 'xam', 'Chỉ mua dịp lễ': 'lam', 'Chưa mua': 'xam' };
  var html = '<div class="sec">Chăm sóc khách</div><div class="card" style="padding:12px 14px">' +
    '<div>' + crmTag(d.nhom, NHOM_MAU[d.nhom]) + (d.dip || []).map(function (x) { return crmTag('Hay mua dịp ' + x, 'xam'); }).join('') + '</div>' +
    '<div style="font-size:12.5px;color:#8a8f9c;margin:0 0 8px">' + h(d.giai_thich_nhom || '') +
    (d.nhip_ngay ? ' · nhịp mua khoảng ' + d.nhip_ngay + ' ngày' : '') + '</div>' +
    '<div>' + CRM_KENH.map(function (k) { return crmTagDy(k, d.dong_y[k]); }).join('') +
    (+d.oa ? crmTag('💠 Đang quan tâm Zalo OA', 'lam') : '') +
    (d.khong_quang_cao ? crmTag('Danh sách không quảng cáo', 'do') : '') + '</div>' +
    '<div style="display:flex;gap:8px;margin-top:6px">' +
    (qvGhi(coQuyenCrm()) ? '<button class="btn gh" data-crmhsdy="1" style="margin:0;flex:1;padding:12px">✅ Đồng ý nhận tin</button>' : '') +
    (qvGhi(coQuyenCrm()) ? '<button class="btn gh" data-crmhslh="1" style="margin:0;flex:1;padding:12px">+ Ghi liên hệ</button>' : '') + '</div>' +
    (d.duoc_dat_kqc ? '<button class="btn gh" data-crmhskqc="1" style="margin:8px 0 0;padding:10px;font-size:13.5px">' +
      (d.khong_quang_cao ? 'Bỏ khỏi Danh sách không quảng cáo' : 'Số này nằm trong Danh sách không quảng cáo') + '</button>' : '') +
    '</div>';
  /* Codex PR #505 vòng 3 (AGENTS: chỗ nào có tên món thì có ảnh món): mỗi món
     một dòng có ảnh, chưa có ảnh thì ô 🍰 của anhMon. */
  html += '<div class="sec">Món hay mua <span style="text-transform:none;font-weight:500">· từ 08/2026</span></div><div class="card">' +
    ((d.mon || []).length ? d.mon.map(function (m) {
      return '<div class="li" data-crmhsmon="' + h(m.item_code) + '" style="padding:10px 14px;cursor:default">' + anhMon(m.anh) +
        '<div class="lt"><div class="l1" style="font-size:14.5px">' + h(m.ten || m.item_code) + '</div>' +
        '<div class="l2">' + money(m.so_don) + ' đơn</div></div></div>';
    }).join('')
      : '<div style="color:#98a2b3;font-size:13px;padding:12px 14px">Chưa có hoá đơn nào trên ERP. Fabi không để lại từng món.</div>') +
    '<div style="font-size:12.5px;color:#8a8f9c;padding:10px 14px">Đơn chưa ghi sổ: ' + d.khac.chua_ghi_so + ' · Đơn huỷ: ' + d.khac.huy + ' · Hàng trả: ' + d.khac.tra + '</div></div>';
  html += '<div class="sec">Nhật ký liên hệ</div><div class="card">' +
    ((d.lien_he || []).length ? d.lien_he.map(function (r) {
      return '<div data-crmlh="' + h(r.name) + '" style="padding:12px 14px;border-bottom:1px solid #f0f2f6">' +
        '<div style="font-size:14.5px;font-weight:600">' + (CRM_IC_KENH[r.kenh] || '•') + ' ' + h(r.ket_qua || r.kenh) + '</div>' +
        (r.ghi_chu ? '<div style="font-size:13px;color:#475467;margin-top:2px">' + h(r.ghi_chu) + '</div>' : '') +
        '<div style="font-size:12px;color:#8a8f9c;margin-top:2px">' + h(r.ten_nguoi || '') + ' · ' + crmGioNgay(r.luc) +
        (r.ten_chien_dich ? ' · ' + h(r.ten_chien_dich) : '') + '</div></div>';
    }).join('') : '<div style="padding:14px;color:#98a2b3;font-size:13px">Chưa ai ghi liên hệ với khách này.</div>') +
    (+d.lh_con_nua ? '<div style="padding:8px 14px 14px"><button class="btn gh" data-crmlhthem="1" style="margin:0;padding:11px">Xem thêm liên hệ cũ hơn</button></div>' : '') + '</div>';
  return html;
}

function crmSheetLienHe(khach, xong) {
  var kenh = 'Gọi điện';
  var ov = crmMoSheet('<div style="font-size:18px;font-weight:700;margin-bottom:10px">Ghi liên hệ</div>' +
    kmHangChip(['Gọi điện', 'Zalo', 'Gặp tại quầy', 'Email'].map(function (k) {
      return posChipNut('data-crmlhk="' + h(k) + '"', (CRM_IC_KENH[k] || '🏪') + ' ' + h(k), k === kenh);
    }).join('')) +
    '<input class="tin" id="crmLhKq" placeholder="Kết quả, ví dụ: quan tâm, hẹn tuần sau" style="font-size:15px;font-weight:500;text-align:left;margin-top:12px;padding:0 12px">' +
    '<textarea class="nt" id="crmLhGhi" rows="3" maxlength="1000" placeholder="Ghi chú thêm (không bắt buộc)" style="margin-top:9px"></textarea>' +
    '<button class="btn" data-crmlhluu="1" style="margin-top:12px">Lưu</button>');
  ov.querySelectorAll('[data-crmlhk]').forEach(function (c) {
    c.onclick = function () {
      kenh = c.getAttribute('data-crmlhk');
      ov.querySelectorAll('[data-crmlhk]').forEach(function (x) {
        var on = x === c;
        x.style.background = on ? '#0d9488' : '#fff'; x.style.color = on ? '#fff' : '#374151'; x.style.borderColor = on ? '#0d9488' : '#d7dce5';
      });
    };
  });
  ov.querySelector('[data-crmlhluu]').onclick = async function () {
    var kq = ov.querySelector('#crmLhKq').value.trim(), ghi = ov.querySelector('#crmLhGhi').value.trim();
    if (!kq && !ghi) { toast('Ghi kết quả hoặc vài chữ ghi chú.', 3000); return; }
    busy(true);
    try {
      await api('vagabond.crm.ghi_lien_he', { khach: khach, kenh: kenh, ket_qua: kq, ghi_chu: ghi });
      busy(false); ov.remove(); toast('Đã ghi liên hệ'); if (xong) xong();
    } catch (e) { busy(false); toast(errMsg(e), 5000); }
  };
}

async function crmDatKqc(khach, bat, xong) {
  busy(true);
  try {
    await api('vagabond.crm.dat_khong_quang_cao', { khach: khach, bat: bat ? 1 : 0 });
    busy(false); toast(bat ? 'Đã đánh dấu: không gọi, không nhắn quảng cáo cho số này' : 'Đã bỏ đánh dấu'); if (xong) xong();
  } catch (e) { busy(false); toast(errMsg(e), 5000); }
}

/* Codex PR #505 vòng 3: màn Chi tiết khách hàng đọc hồ sơ bán hàng, chỉ mở
   cho Sales và kế toán (trùng ban_hang.QUYEN_BAN_VA_KE_TOAN). Marketing và
   quản lý cửa hàng chỉ có quyền CRM thì mở màn Chăm sóc khách, đọc ho_so_crm
   (cổng CRM_XEM), không mở rộng cổng bán hàng. */
var CRM_HO_SO_DAY_DU = ['System Manager', 'Sales User', 'Sales Manager', 'Accounts User', 'Accounts Manager'];
function crmMoHoSo(khach, ten, cua) {
  if (qvHieuLuc() && cua) return go(function () { return scrCrmHoSo(khach, ten, cua); });
  if (!khach) return;
  if (typeof scrKhachChiTiet === 'function' && CRM_HO_SO_DAY_DU.some(function (v) { return hasRole(v); })) {
    khMa = khach; return go(scrKhachChiTiet);
  }
  return go(function () { return scrCrmHoSo(khach, ten); });
}
async function scrCrmHoSo(khach, ten, cua) {
  frame('Chăm sóc khách', '<div class="card" style="padding:12px 14px"><div style="font-size:16px;font-weight:700">' + h(ten || khach) + '</div>' +
    '<div style="font-size:12.5px;color:#8a8f9c">Phần chăm sóc khách. Hoá đơn, công nợ của khách chỉ Sales và kế toán xem.</div></div><div id="crmHs"></div>');
  return crmGanHoSo(khach, ten, cua);
}

/* ================================================================ danh sách gọi */

var crmGoiTt = 'Chưa gọi';
var crmGoiDs = [];

var crmGoiKq = [];

var crmGoiTim = '';
var crmGoiCd = '';

/* Lọc danh sách gọi trên máy: chiến dịch, trạng thái, chữ tìm (tên hoặc số).
   THUẦN, để ca kiểm gọi thẳng. Trả các dòng còn lại theo đúng thứ tự máy chủ. */
function crmGoiLoc(ds, tt, cd, tim) {
  var so = String(tim || '').replace(/[^0-9]/g, '');
  var chiSo = so.length >= 3 && so.length === String(tim || '').replace(/[\s.+-]/g, '').length;
  return (ds || []).filter(function (r) {
    if (!locKhop(cd, r.chien_dich)) return false;
    if (tim) {
      if (chiSo) return String(r.sdt || '').replace(/[^0-9]/g, '').indexOf(so) >= 0;
      return vgbKhop([r.ten_khach, r.khach], tim);
    }
    return locKhop(tt, r.trang_thai);
  });
}

/* daCo === true: vẽ lại từ dữ liệu đang có (đổi chip, tìm, vừa ghi kết quả),
   không hỏi lại máy chủ. Mở từ ô hay F5 thì đọc lại. */
async function scrCrmGoi(daCo) {
  if (qvChan('CRMGOI', 'Khách hàng và Marketing')) return;
  var tieuDe = 'Danh sách gọi của tôi';
  if (!qvCo('CRMGOI', coQuyenCrm())) return frame(tieuDe, crmTrong('🔒', 'Phân hệ Khách hàng chỉ mở cho Sales, quản lý cửa hàng và Marketing.'));
  if (daCo !== true) {
    frame(tieuDe, '<div class="emp"><div class="e1">⏳</div><div>Đang đọc danh sách gọi...</div></div>');
    var d;
    try { d = await api('vagabond.crm.ds_goi_cua_toi', {}); }
    catch (e) { if (qvLoi(e, 'Marketing')) return; return frame(tieuDe, crmTrong('⚠️', h(errMsg(e)))); }
    crmGoiDs = d.dong || [];
    crmGoiKq = d.ket_qua || [];
  }
  var ketQua = crmGoiKq, ds = crmGoiDs;
  if (!ds.length) {
    return frame(tieuDe, crmTrong('📞', 'Chưa có khách nào được chia cho bạn. Khi quản lý chốt một chiến dịch, khách của bạn hiện ở đây.'));
  }
  var cd = {}, dsCd = [];
  ds.forEach(function (r) {
    var c = cd[r.chien_dich];
    if (!c) { c = cd[r.chien_dich] = { ten: r.ten_chien_dich, tong: 0, xong: 0, kich_ban: r.kich_ban, tt: {} }; dsCd.push(r.chien_dich); }
    c.tong++; if (r.trang_thai !== 'Chưa gọi') c.xong++;
    c.tt[r.trang_thai] = (c.tt[r.trang_thai] || 0) + 1;
  });
  var html = '';
  dsCd.forEach(function (k) {
    var c = cd[k];
    if (!locKhop(crmGoiCd, k)) return;
    html += '<div class="card" data-crmcd="' + h(k) + '" style="padding:12px 14px"><div style="display:flex;justify-content:space-between;gap:8px;font-size:14.5px">' +
      '<span>' + h(c.ten) + '</span><b>Đã gọi ' + c.xong + ' / ' + c.tong + '</b></div>' +
      '<div style="height:8px;background:#f0f2f6;border-radius:4px;overflow:hidden;margin-top:6px"><i style="display:block;height:100%;background:#50DBF2;width:' +
      Math.round(c.xong * 100 / c.tong) + '%"></i></div>' +
      /* v617: thanh bước 1-2-3 có đếm (anh Việt: chỗ có tiến độ thì hiện bước). */
      veBuoc(crmBuocGoi(c.tt), crmBuocGoiDang(c.tt), 'Tiến độ gọi ' + c.ten) +
      (c.kich_ban ? '<button class="btn gh" data-crmkb="' + h(k) + '" style="margin:10px 0 0;padding:10px;font-size:14px">📜 Xem kịch bản gọi</button>' : '') + '</div>';
  });
  /* Thanh công cụ chung (AGENTS 2b.3, 2b.5): chip trạng thái có đếm, chip
     chiến dịch khi có hơn một chiến dịch, ô tìm tên hoặc số điện thoại. */
  var dem = {}, demCd = {};
  ds.filter(function (r) { return locKhop(crmGoiCd, r.chien_dich); }).forEach(function (r) {
    dem[r.trang_thai] = (dem[r.trang_thai] || 0) + 1; dem.tat_ca = (dem.tat_ca || 0) + 1;
  });
  ds.forEach(function (r) { demCd[r.chien_dich] = (demCd[r.chien_dich] || 0) + 1; demCd.tat_ca = (demCd.tat_ca || 0) + 1; });
  var cc = {
    ma: 'crmGoi',
    chang: { nhieu: 1, ds: CRM_TT_GOI.map(function (t) { return { k: t, ten: t }; }), dem: dem, chon: crmGoiTt, tatCa: 'Tất cả' },
    ho: dsCd.length > 1 ? [{ k: 'cd', nhieu: 1, tatCa: 'Mọi chiến dịch', chon: crmGoiCd, dem: demCd,
      ds: dsCd.map(function (k) { return { k: k, ten: cd[k].ten }; }) }] : [],
    tim: { gt: crmGoiTim, goiY: '🔎 Tìm tên khách, số điện thoại' }
  };
  html += dsCongCu(cc);
  var loc = crmGoiLoc(ds, crmGoiTt, crmGoiCd, crmGoiTim);
  if (crmGoiTim) html += '<div data-crmgoiloc="1" style="font-size:13px;color:#101828;background:#fffaeb;border-radius:8px;padding:8px 10px;margin:0 0 10px">Đang tìm "' + h(crmGoiTim) + '": <b>' + loc.length + ' khách</b></div>';
  if (!loc.length) html += crmTrong('✅', crmGoiTim ? 'Không có khách nào khớp chữ tìm.' : crmGoiTt === 'Chưa gọi' ? 'Bạn đã gọi hết khách được chia. Xem lại nhóm Hẹn gọi lại.' : 'Không có khách nào ở nhóm này.');
  else html += '<div class="card">' + loc.map(function (r) { return crmGoiDong(r); }).join('') + '</div>';
  html += crmChan('"Không muốn nhận tin nữa" ghi ngay vào Sổ đồng ý: khách bị loại khỏi mọi chiến dịch sau.');
  var b = frame(tieuDe, html);
  dsCongCuNoi(b, cc, function (ho, v) {
    if (ho === 'chang') crmGoiTt = v;
    else if (ho === 'cd') crmGoiCd = v;
    else if (ho === 'tim') crmGoiTim = v;
    scrCrmGoi(true);
  });
  b.onclick = function (e) {
    var kb = e.target.closest('[data-crmkb]');
    if (kb) return crmSheetKichBan(cd[kb.getAttribute('data-crmkb')]);
    var ch = e.target.closest('[data-crmchep]');
    if (ch) return crmChep(crmGoiDs[+ch.getAttribute('data-crmchep')]);
    var kq = e.target.closest('[data-crmkq]');
    if (kq) return crmSheetKetQua(crmGoiDs[+kq.getAttribute('data-crmkq')], ketQua, function () { scrCrmGoi(true); });
    var ten = e.target.closest('[data-crmmohs]');
    if (ten) { var rr = crmGoiDs.filter(function (x) { return x.khach === ten.getAttribute('data-crmmohs'); })[0] || {};
      return crmMoHoSo(ten.getAttribute('data-crmmohs'), rr.ten_khach, {ham:'vagabond.crm.ho_so_goi',tham:{dong:rr.name}}); }
  };
}

/* Ba bước của danh sách gọi, có đếm từng bước. THUẦN. */
function crmBuocGoi(tt) {
  tt = tt || {};
  return CRM_TT_GOI.map(function (k) { return { ten: k, n: tt[k] || 0 }; });
}
/* Đang ở bước nào: còn khách Chưa gọi là bước 1, hết rồi mà còn Hẹn gọi lại là
   bước 2, không còn ai thì xong hết (3 bước tô xanh). THUẦN. */
function crmBuocGoiDang(tt) {
  tt = tt || {};
  if (tt['Chưa gọi']) return 0;
  if (tt['Hẹn gọi lại']) return 1;
  return CRM_TT_GOI.length;
}

function crmGoiDong(r) {
  var i = crmGoiDs.indexOf(r);
  var kenh = String(r.kenh_duoc || '');
  var tel = String(r.sdt || '').replace(/[^0-9+]/g, '');
  var coGoi = kenh.indexOf('Gọi điện') >= 0 && tel;
  var coZalo = kenh.indexOf('Zalo') >= 0 && r.tin_zalo;
  var nut = 'flex:1;text-align:center;border-radius:10px;padding:10px 4px;font-size:14px;font-weight:600;min-height:44px;display:flex;align-items:center;justify-content:center;text-decoration:none;border:0;';
  return '<div data-crmdong="' + h(r.name) + '" style="padding:13px 14px;border-bottom:1px solid #f0f2f6">' +
    '<div data-crmmohs="' + h(r.khach) + '" style="font-size:15.5px;font-weight:600;cursor:pointer">' + h(r.ten_khach || r.khach) +
    (r.hang ? ' <span style="font-size:12px;font-weight:600;color:#0B7C93;background:#E4F9FD;border-radius:999px;padding:3px 9px;margin-left:4px">' + h(r.hang) + '</span>' : '') + '</div>' +
    '<div style="font-size:13px;color:#8a8f9c;margin:2px 0 8px;line-height:1.35">' +
    (r.mua_cuoi ? 'Mua lần cuối ' + crmNgay(r.mua_cuoi) : 'Chưa có ngày mua') + (r.nhom ? ' · ' + h(r.nhom) : '') +
    ' · đồng ý: ' + h(kenh || 'không kênh nào') +
    (r.ket_qua ? '<br>Lần trước: <b style="color:#475467">' + h(r.ket_qua) + '</b>' + (r.lan_cuoi ? ' lúc ' + crmGioNgay(r.lan_cuoi) : '') : '') + '</div>' +
    /* Codex PR #505: kênh theo đồng ý HIỆN TẠI (máy chủ tính). Khách rút đồng ý
       hay vào Danh sách không quảng cáo sau lúc chốt thì không còn nút liên hệ. */
    (+r.ngung ? '<div data-crmngung="1" style="font-size:12.5px;color:#b42318;background:#fef3f2;border-radius:8px;padding:7px 9px;margin:0 0 8px;line-height:1.4">' +
      'Khách đã rút đồng ý hoặc xin không nhận quảng cáo. Không gọi, không nhắn; vẫn ghi kết quả được.</div>' : '') +
    '<div style="display:flex;gap:8px">' +
    (coGoi ? '<a href="tel:' + h(tel) + '" data-crmgoi="' + i + '" style="' + nut + 'background:#12a150;color:#fff">📞 Gọi</a>' : '') +
    (coZalo ? '<button type="button" data-crmchep="' + i + '" style="' + nut + 'background:#E4F9FD;color:#0B7C93">💬 Chép tin</button>' : '') +
    (qvGhi(coQuyenCrm()) ? '<button type="button" data-crmkq="' + i + '" style="' + nut + 'background:#f2f4f7;color:#475467">✍ Kết quả</button>' : '') + '</div></div>';
}

/* Codex PR #505 vòng 2: Sales ghi "Không muốn nhận tin nữa" thì máy chủ rút
   đồng ý cả hai kênh, nhưng danh sách trên máy vẫn giữ kênh cũ: sang chip Đã
   xong là nút Gọi, Chép tin hiện lại, và dòng của cùng khách ở chiến dịch khác
   vẫn gọi được. Khoá liên hệ MỌI dòng của khách đó ngay trên máy. THUẦN. */
function crmGoiNgungKhach(ds, khach) {
  (ds || []).forEach(function (x) {
    if (x && khach && x.khach === khach) { x.kenh_duoc = ''; x.tin_zalo = ''; x.ngung = 1; }
  });
}

function crmChep(r) {
  if (!r || !r.tin_zalo) return;
  var xong = function () { toast('Đã chép tin cho ' + (r.ten_khach || r.khach) + '. Mở Zalo dán vào.', 3200); };
  try {
    if (navigator && navigator.clipboard && navigator.clipboard.writeText) {
      navigator.clipboard.writeText(r.tin_zalo).then(xong, function () { baoTin(h(r.tin_zalo), 'Chép tin này gửi khách'); });
      return;
    }
  } catch (e) { }
  baoTin(h(r.tin_zalo), 'Chép tin này gửi khách');
}

function crmSheetKichBan(c) {
  crmMoSheet('<div style="font-size:18px;font-weight:700;margin-bottom:10px">Kịch bản gọi · ' + h(c.ten) + '</div>' +
    '<div style="font-size:15px;line-height:1.55;white-space:pre-line">' + h(c.kich_ban) + '</div>');
}

function crmSheetKetQua(r, ketQua, xong) {
  var chon = '';
  var ov = crmMoSheet('<div style="font-size:18px;font-weight:700;margin-bottom:4px">Kết quả gọi · ' + h(r.ten_khach || r.khach) + '</div>' +
    '<div style="font-size:13px;color:#8a8f9c;margin-bottom:10px">Không nghe máy hay hẹn gọi lại thì khách chuyển sang nhóm Hẹn gọi lại.</div>' +
    kmHangChip((ketQua || []).map(function (k) { return posChipNut('data-crmkqc="' + h(k) + '"', h(k), false, k === 'Không muốn nhận tin nữa'); }).join('')) +
    '<textarea class="nt" id="crmKqGhi" rows="3" maxlength="1000" placeholder="Ghi chú, ví dụ: đặt 2 hộp quà ngày 20/12" style="margin-top:12px"></textarea>' +
    '<button class="btn" data-crmkqluu="1" style="margin-top:12px">Lưu kết quả</button>');
  ov.querySelectorAll('[data-crmkqc]').forEach(function (c) {
    c.onclick = function () {
      chon = c.getAttribute('data-crmkqc');
      ov.querySelectorAll('[data-crmkqc]').forEach(function (x) {
        var on = x === c;
        x.style.background = on ? '#0d9488' : '#fff'; x.style.color = on ? '#fff' : '#374151'; x.style.borderColor = on ? '#0d9488' : '#d7dce5';
      });
    };
  });
  ov.querySelector('[data-crmkqluu]').onclick = async function () {
    if (!chon) { toast('Chọn một kết quả trước.', 3000); return; }
    busy(true);
    try {
      var kq = await api('vagabond.crm.ghi_ket_qua', { name: r.name, ket_qua: chon, ghi_chu: ov.querySelector('#crmKqGhi').value.trim() });
      busy(false); ov.remove();
      r.trang_thai = kq.trang_thai; r.ket_qua = chon;
      if (chon === 'Không muốn nhận tin nữa') { crmGoiNgungKhach(crmGoiDs, r.khach); crmGoiNgungKhach([r], r.khach); }
      toast(chon === 'Không muốn nhận tin nữa' ? 'Đã ghi. Khách sẽ không được gọi hay nhắn quảng cáo nữa.' : 'Đã lưu kết quả');
      if (xong) xong();
    } catch (e) { busy(false); toast(errMsg(e), 5000); }
  };
}

/* ================================================================ nhóm khách */

var crmNhomChon = 'Sắp rời đi';
var crmNhomD = null;
/* Codex PR #505 vòng 5: ô tìm ở đầu danh sách bộ lọc đã lưu. Máy chủ trả đủ
   mọi bộ lọc chưa ẩn nên lọc trên máy, theo tên và mô tả, bỏ dấu. */
var crmBlTim = '';
function crmLocBoLoc(ds, tim) {
  return (ds || []).filter(function (b) { return !tim || vgbKhop([b.ten, b.mo_ta], tim); });
}

async function scrCrmNhom() {
  if (qvChan('CRMNHOM', 'Khách hàng và Marketing')) return;
  var tieuDe = 'Nhóm khách';
  if (!qvCo('CRMNHOM', coQuyenCrm())) return frame(tieuDe, crmTrong('🔒', 'Phân hệ Khách hàng chỉ mở cho Sales, quản lý cửa hàng và Marketing.'));
  frame(tieuDe, '<div class="emp"><div class="e1">⏳</div><div>Đang đếm nhóm khách...</div></div>');
  try { crmNhomD = await api('vagabond.crm.nhom_khach', {}); }
  catch (e) { if (qvLoi(e, 'Marketing')) return; return frame(tieuDe, crmTrong('⚠️', h(errMsg(e)))); }
  crmNhomVe(tieuDe);
}

function crmNhomVe(tieuDe) {
  var d = crmNhomD;
  var tong = d.nhom.reduce(function (t, n) { return t + n.so; }, 0);
  var html = '<div style="font-size:13px;color:#8a8f9c;margin:0 2px 10px;line-height:1.45">Máy chia lại mỗi đêm theo ba câu hỏi: mua gần đây không, mua thường xuyên không, chi bao nhiêu.' +
    (d.tinh_luc ? ' Lần tính gần nhất ' + crmGioNgay(d.tinh_luc) + '.' : ' Chưa tính lần nào: máy sẽ tính trong đêm nay.') + '</div>';
  if (!tong) {
    html += crmTrong('🧩', 'Chưa có số nhóm. Máy tính lần đầu ngay sau khi cập nhật, vài phút sau mở lại màn này.');
  } else {
    html += '<div style="display:flex;gap:8px;flex-wrap:wrap;padding:2px 0 10px">' + d.nhom.map(function (n) {
      return posChipNut('data-crmnh="' + h(n.nhom) + '"', h(n.nhom) + ' <b>' + money(n.so) + '</b>', crmNhomChon === n.nhom);
    }).join('') + '</div>';
    var n = d.nhom.filter(function (x) { return x.nhom === crmNhomChon; })[0] || d.nhom[0];
    var pt = n.so ? Math.round(n.it_nhat_mot * 100 / n.so) : 0;
    html += '<div class="card" data-crmnhthe="1" style="padding:14px">' +
      '<div style="font-weight:700;font-size:16px">' + h(n.nhom) + ' · ' + money(n.so) + ' khách</div>' +
      '<div style="font-size:13px;color:#8a8f9c;margin:2px 0 10px">' + h(n.giai_thich) + '</div>' +
      crmKv('Đã đồng ý Zalo', money(n.zalo)) + crmKv('Đã đồng ý gọi điện', money(n.goi)) +
      crmKv('Đã từ chối', money(n.tu_choi)) + crmKv('Chưa hỏi, hoặc chưa đồng ý kênh nào', money(n.so - n.it_nhat_mot)) +
      '<div style="height:8px;background:#f0f2f6;border-radius:4px;overflow:hidden;margin-top:8px"><i style="display:block;height:100%;background:#50DBF2;width:' + pt + '%"></i></div>' +
      '<div style="font-size:13px;color:#8a8f9c;margin-top:4px">' + pt + '% nhóm này đã đồng ý ít nhất một kênh. Chỉ những khách này được gọi hay nhắn trong chiến dịch.</div>' +
      '<button class="btn gh" data-crmxemkh="1" style="margin:10px 0 0;padding:11px">👀 Xem khách trong nhóm</button></div>';
  }
  var ccBl = { ma: 'crmBl', tim: { gt: crmBlTim, goiY: '🔎 Tìm tên bộ lọc' } };
  var dsBl = crmLocBoLoc(d.bo_loc, crmBlTim);
  html += '<div class="sec">Bộ lọc đã lưu</div>' + (d.bo_loc.length ? dsCongCu(ccBl) : '') + '<div class="card">' +
    (dsBl.length ? dsBl.map(function (b) {
      return '<div class="hub" data-crmbl="' + h(b.name) + '"><div class="hi">🎯</div><div class="ht"><div class="h1">' + h(b.ten) + '</div>' +
        '<div class="h2">' + h(b.mo_ta) + ' · ' + money(b.so) + ' khách</div></div><span class="fc" style="color:#c3c8d4;font-size:22px">&#8250;</span></div>';
    }).join('') : '<div style="padding:14px;color:#98a2b3;font-size:13px">' + (crmBlTim ? 'Không có bộ lọc nào khớp chữ tìm.' : 'Chưa có bộ lọc nào. Lưu một bộ lọc để dùng lại khi lập chiến dịch.') + '</div>') +
    '<div style="padding:8px 14px 14px">' + (qvGhi(coQuyenCrm()) ? '<button class="btn gh" data-crmblmoi="1" style="margin:0;padding:12px">+ Lưu bộ lọc mới</button>' : '') + '</div></div>';
  if (d.duoc_lap && tong && qvCo('CRMCD', true)) html += '<button class="btn" data-crmlapnhom="1" style="margin:0">📣 Lập chiến dịch từ nhóm ' + h(crmNhomChon) + '</button>';
  var b = frame(tieuDe, html);
  dsCongCuNoi(b, ccBl, function (ho, v) { if (ho === 'tim') { crmBlTim = v; crmNhomVe(tieuDe); } });
  b.onclick = function (e) {
    var c = e.target.closest('[data-crmnh]');
    if (c) { crmNhomChon = c.getAttribute('data-crmnh'); return crmNhomVe(tieuDe); }
    if (e.target.closest('[data-crmxemkh]')) return crmSheetXemLoc({ nhom: [crmNhomChon] }, 'Nhóm ' + crmNhomChon);
    var bl = e.target.closest('[data-crmbl]');
    if (bl) {
      var x = d.bo_loc.filter(function (y) { return y.name === bl.getAttribute('data-crmbl'); })[0];
      return crmSheetXemLoc(x.loc, x.ten, x);
    }
    if (e.target.closest('[data-crmblmoi]')) return crmSheetBoLoc(null, function () { scrCrmNhom(); });
    if (e.target.closest('[data-crmlapnhom]')) { crmCdMoi = { loc: { nhom: [crmNhomChon] } }; return go(function () { return scrCrmCd(''); }); }
  };
}

function crmKv(nhan, gt) {
  return '<div style="display:flex;justify-content:space-between;gap:10px;padding:9px 0;border-bottom:1px solid #f0f2f6;font-size:14.5px"><span>' + h(nhan) + '</span><b>' + h(gt) + '</b></div>';
}

/* Xem mẫu khách khớp một bộ lọc, kèm nút lập chiến dịch và ẩn bộ lọc. */
async function crmSheetXemLoc(loc, ten, boLoc, tim) {
  /* Codex PR #505 vòng 5: ô tìm (tên, mã, số điện thoại) hỏi máy chủ trong số
     khách khớp bộ lọc, không chỉ trong 30 khách đang hiện. */
  tim = tim || '';
  busy(true);
  var d;
  try { d = await api('vagabond.crm.ds_khach_loc', { loc: JSON.stringify(loc), so_dong: 30, tim: tim }); }
  catch (e) { busy(false); return toast(errMsg(e), 5000); }
  busy(false);
  var ccX = { ma: 'crmX', tim: { gt: tim, goiY: '🔎 Tìm tên khách, số điện thoại' } };
  var ov = crmMoSheet('<div style="font-size:18px;font-weight:700">' + h(ten) + '</div>' +
    '<div style="font-size:13px;color:#8a8f9c;margin:2px 0 10px">' + h(d.mo_ta) + ' · <b>' + money(d.so) + ' khách</b>' +
    (tim ? ', khớp chữ tìm ' + money(d.dong.length) + (d.dong.length >= 30 ? '+' : '') + ' khách' : (d.so > d.dong.length ? ', hiện ' + d.dong.length + ' khách mua gần nhất' : '')) + '</div>' +
    (d.so ? dsCongCu(ccX) : '') +
    (d.dong.length ? d.dong.map(function (r) {
      return '<div data-crmxkh="' + h(r.khach) + '" data-crmxten="' + h(r.ten || '') + '" style="padding:10px 0;border-bottom:1px solid #f0f2f6;cursor:pointer;min-height:44px">' +
        '<div style="font-size:14.5px;font-weight:600">' + h(r.ten || r.khach) + (r.hang ? ' · <span style="color:#0B7C93">' + h(r.hang) + '</span>' : '') + '</div>' +
        '<div style="font-size:12.5px;color:#8a8f9c">' + h(r.nhom || '') + (r.lan_cuoi ? ' · mua lần cuối ' + crmNgay(r.lan_cuoi) : '') +
        ' · Zalo ' + (r.dy_zalo === 'Đồng ý' ? '✓' : '✗') + ' · gọi ' + (r.dy_goi === 'Đồng ý' ? '✓' : '✗') + '</div></div>';
    }).join('') : '<div style="color:#98a2b3;padding:10px 0">' + (tim ? 'Không có khách nào khớp chữ tìm.' : 'Không có khách nào khớp.') + '</div>') +
    (crmCoLap() && d.so && qvCo('CRMCD', true) ? '<button class="btn" data-crmxlap="1" style="margin-top:12px">📣 Lập chiến dịch từ ' + (boLoc ? 'bộ lọc' : 'nhóm') + ' này</button>' : '') +
    (boLoc && (!qvHieuLuc() || coQuyenCrm()) ? '<button class="btn gh" data-crmxan="1" style="margin-top:9px">Ẩn bộ lọc này</button>' : ''));
  dsCongCuNoi(ov, ccX, function (ho, v) { if (ho === 'tim') { ov.remove(); crmSheetXemLoc(loc, ten, boLoc, v); } });
  ov.onclick = async function (e) {
    if (e.target === ov) return ov.remove();
    var kh = e.target.closest('[data-crmxkh]');
    if (kh) { ov.remove(); return crmMoHoSo(kh.getAttribute('data-crmxkh'), kh.getAttribute('data-crmxten') || '', {ham:'vagabond.crm.ho_so_nhom',tham:{khach:kh.getAttribute('data-crmxkh'),loc:JSON.stringify(loc)}}); }
    if (e.target.closest('[data-crmxlap]')) {
      ov.remove();
      crmCdMoi = { loc: loc, bo_loc: boLoc ? boLoc.name : '', ten_loc: ten };
      return go(function () { return scrCrmCd(''); });
    }
    if (e.target.closest('[data-crmxan]')) {
      busy(true);
      try { await api('vagabond.crm.an_bo_loc', { name: boLoc.name }); busy(false); ov.remove(); toast('Đã ẩn bộ lọc'); scrCrmNhom(); }
      catch (er) { busy(false); toast(errMsg(er), 5000); }
    }
  };
}

/* Tấm dựng bộ lọc: nhóm, khoảng ngày mua cuối, số ngày chưa mua, món đã mua,
   kênh đã đồng ý. Món chọn từ danh mục (QT-31), không gõ tay mã. */
function crmSheetBoLoc(cu, xong) {
  var loc = JSON.parse(JSON.stringify((cu && cu.loc) || {}));
  loc.nhom = loc.nhom || []; loc.dong_y = loc.dong_y || [];
  var tenMon = (cu && cu.ten_mon) || loc.mon || '';
  var anhMonLoc = (cu && cu.anh_mon) || '';
  var ov = crmMoSheet('');
  var box = ov.querySelector('.shb');
  function ve() {
    box.innerHTML = '<div style="font-size:18px;font-weight:700;margin-bottom:10px">Bộ lọc khách mới</div>' +
      '<div style="font-size:12px;color:#0B7C93;font-weight:600;margin-bottom:6px">TÊN BỘ LỌC</div>' +
      '<input class="tin" id="crmBlTen" value="' + h((cu && cu.ten) || '') + '" placeholder="Ví dụ: Khách mùa lễ năm ngoái" style="font-size:15px;font-weight:500;text-align:left;padding:0 12px">' +
      '<div style="font-size:12px;color:#0B7C93;font-weight:600;margin:12px 0 6px">NHÓM (không chọn là mọi nhóm)</div>' +
      kmHangChip(CRM_NHOM.map(function (n) { return posChipNut('data-crmbln="' + h(n) + '"', h(n), loc.nhom.indexOf(n) >= 0); }).join('')) +
      '<div style="font-size:12px;color:#0B7C93;font-weight:600;margin:12px 0 6px">MUA LẦN CUỐI TỪ NGÀY, TỚI NGÀY</div>' +
      '<div style="display:flex;gap:8px"><input class="tin" type="date" id="crmBlTu" value="' + h(loc.lan_cuoi_tu || '') + '" style="font-size:15px;font-weight:500">' +
      '<input class="tin" type="date" id="crmBlDen" value="' + h(loc.lan_cuoi_den || '') + '" style="font-size:15px;font-weight:500"></div>' +
      '<div style="font-size:12px;color:#0B7C93;font-weight:600;margin:12px 0 6px">ĐÃ ÍT NHẤT BAO NHIÊU NGÀY CHƯA MUA</div>' +
      '<input class="tin" type="text" data-oso="1" inputmode="numeric" id="crmBlNgay" value="' + h(loc.chua_mua_ngay || '') + '" placeholder="Để trống là không xét" style="font-size:15px;font-weight:500">' +
      '<div style="font-size:12px;color:#0B7C93;font-weight:600;margin:12px 0 6px">ĐÃ MUA MÓN (hoá đơn từ 08/2026)</div>' +
      /* Codex PR #505 vòng 5: món đã chọn hiện kèm ảnh món (ô 🍰 khi chưa có ảnh). */
      (loc.mon ? '<button class="btn gh" data-crmblmon="1" style="margin:0;padding:10px 12px;text-align:left;display:flex;align-items:center;gap:10px">' +
        anhMon(anhMonLoc) + '<span style="flex:1">' + h(tenMon) + ' · bấm để đổi</span></button>'
        : '<button class="btn gh" data-crmblmon="1" style="margin:0;padding:12px;text-align:left">🍰 Chọn món từ danh mục</button>') +
      (loc.mon ? '<button class="btn gh" data-crmblbomon="1" style="margin:6px 0 0;padding:9px;font-size:13px">Bỏ điều kiện món</button>' : '') +
      '<div style="font-size:12px;color:#0B7C93;font-weight:600;margin:12px 0 6px">CHỈ KHÁCH ĐÃ ĐỒNG Ý (không chọn là không xét)</div>' +
      kmHangChip(['Gọi điện', 'Zalo'].map(function (k) { return posChipNut('data-crmbldy="' + h(k) + '"', CRM_IC_KENH[k] + ' ' + h(k), loc.dong_y.indexOf(k) >= 0); }).join('')) +
      /* v931 (anh Việt 21/12/2026): khách mua hộp Tết cũ chỉ có trên Fabi, Fabi không để lại món
         nên lọc theo danh sách số điện thoại xuất từ Fabi. */
      '<div style="font-size:12px;color:#0B7C93;font-weight:600;margin:12px 0 6px">CHỈ KHÁCH TRONG DANH SÁCH SỐ ĐIỆN THOẠI (để trống là không xét)</div>' +
      '<textarea class="nt" id="crmBlSdt" rows="4" placeholder="Dán số điện thoại, mỗi dòng một số hoặc cách nhau bằng dấu phẩy. Nhận cả dạng 84...">' + h((loc.sdt || []).join('\n')) + '</textarea>' +
      '<div style="font-size:12px;color:#8a8f9c;margin-top:4px">Ví dụ danh sách khách mua hộp Tết xuất từ Fabi. Hệ thống bỏ số trùng và số đọc không ra; bấm Đếm thử để xem số khách khớp.</div>' +
      '<div id="crmBlDem" style="font-size:13.5px;color:#475467;margin-top:12px"></div>' +
      '<div style="display:flex;gap:10px;margin-top:12px"><button class="btn gh" data-crmbldem="1" style="margin:0;flex:1">Đếm thử</button>' +
      '<button class="btn" data-crmblluu="1" style="margin:0;flex:1">Lưu bộ lọc</button></div>';
  }
  function docO() {
    loc.lan_cuoi_tu = box.querySelector('#crmBlTu').value || '';
    loc.lan_cuoi_den = box.querySelector('#crmBlDen').value || '';
    loc.chua_mua_ngay = parseInt(box.querySelector('#crmBlNgay').value, 10) || '';
    loc.sdt = box.querySelector('#crmBlSdt').value.split(/[\n,;]+/).map(function (x) { return x.trim(); }).filter(Boolean);
    if (cu) cu.ten = box.querySelector('#crmBlTen').value; else cu = { ten: box.querySelector('#crmBlTen').value };
  }
  ve();
  box.onclick = async function (e) {
    var n = e.target.closest('[data-crmbln]');
    if (n) { docO(); var v = n.getAttribute('data-crmbln'), i = loc.nhom.indexOf(v); if (i >= 0) loc.nhom.splice(i, 1); else loc.nhom.push(v); return ve(); }
    var dy = e.target.closest('[data-crmbldy]');
    if (dy) { docO(); var k = dy.getAttribute('data-crmbldy'), j = loc.dong_y.indexOf(k); if (j >= 0) loc.dong_y.splice(j, 1); else loc.dong_y.push(k); return ve(); }
    if (e.target.closest('[data-crmblmon]')) {
      docO();
      var ds = await vgbChonMon({ tieu_de: 'Khách đã mua món nào?', nhieu: false });
      if (ds && ds.length) { loc.mon = ds[0].ma; tenMon = ds[0].ten; anhMonLoc = ds[0].hinh || ''; }
      return ve();
    }
    if (e.target.closest('[data-crmblbomon]')) { docO(); loc.mon = ''; tenMon = ''; anhMonLoc = ''; return ve(); }
    if (e.target.closest('[data-crmbldem]')) {
      docO();
      try {
        var d = await api('vagabond.crm.ds_khach_loc', { loc: JSON.stringify(loc), so_dong: 1 });
        box.querySelector('#crmBlDem').innerHTML = h(d.mo_ta) + ': <b>' + money(d.so) + ' khách</b>';
      } catch (er) { toast(errMsg(er), 5000); }
      return;
    }
    if (e.target.closest('[data-crmblluu]')) {
      docO();
      busy(true);
      try {
        await api('vagabond.crm.luu_bo_loc', { ten: (cu && cu.ten) || '', loc: JSON.stringify(loc) });
        busy(false); ov.remove(); toast('Đã lưu bộ lọc'); if (xong) xong();
      } catch (er) { busy(false); toast(errMsg(er), 5000); }
    }
  };
}

/* ================================================================ sổ đồng ý */

var crmDyLoc = '';
/* Codex PR #505 vòng 2: sổ chỉ trả 100 dòng mới nhất, không tìm được bằng
   chứng của một khách cũ. Ô tìm hỏi máy chủ (tên, mã, một phần số điện thoại),
   nút Xem thêm lấy tiếp các dòng cũ hơn. */
var crmDyTim = '', crmDyDong = [], crmDyCon = 0, crmDyNoi = '', crmDyKenh = '';

async function scrCrmDongY(them) {
  if (qvChan('CRMDY', 'Khách hàng và Marketing')) return;
  var tieuDe = 'Sổ đồng ý nhận tin';
  if (!qvCo('CRMDY', coQuyenCrm())) return frame(tieuDe, crmTrong('🔒', 'Phân hệ Khách hàng chỉ mở cho Sales, quản lý cửa hàng và Marketing.'));
  var bat = them === true ? crmDyDong.length : 0;
  if (bat) busy(true);
  else frame(tieuDe, '<div class="emp"><div class="e1">⏳</div><div>Đang đọc sổ đồng ý...</div></div>');
  var d;
  try { d = await api('vagabond.crm.so_dong_y', { trang_thai: crmDyLoc, tim: crmDyTim, bat_dau: bat, noi_ghi: crmDyNoi, kenh: crmDyKenh }); }
  catch (e) { if (qvLoi(e, 'Marketing')) return;
    if (bat) { busy(false); return toast(errMsg(e), 5000); }
    return frame(tieuDe, crmTrong('⚠️', h(errMsg(e))));
  }
  if (bat) busy(false);
  crmDyDong = bat ? crmDyDong.concat(d.dong || []) : (d.dong || []);
  crmDyCon = +d.con_nua ? 1 : 0;
  d.dong = crmDyDong;
  var html = '<div style="font-size:13px;color:#8a8f9c;margin:0 2px 10px;line-height:1.45">Mỗi lần khách đồng ý hay từ chối đều có một dòng ở đây: kênh nào, ghi ở đâu, ai ghi, lúc nào. Đây là bằng chứng khi cần.</div>' +
    '<div class="card" style="padding:4px 14px 10px">';
  ['Zalo', 'Gọi điện', 'Email'].forEach(function (k) {
    var t = d.tong[k] || {};
    html += '<div data-crmdytong="' + h(k) + '" style="display:flex;justify-content:space-between;gap:10px;padding:10px 0;border-bottom:1px solid #f0f2f6;font-size:14.5px">' +
      '<span>' + CRM_IC_KENH[k] + ' ' + h(k) + '</span><span><b style="color:#05603a">' + money(t['Đồng ý'] || 0) + ' đồng ý</b> · ' +
      '<b style="color:#b42318">' + money(t['Từ chối'] || 0) + ' từ chối</b> · ' + money(t['Chưa hỏi'] || 0) + ' chưa hỏi</span></div>';
  });
  html += '<div style="display:flex;justify-content:space-between;padding:10px 0;font-size:14.5px"><span>🚫 Danh sách không quảng cáo</span><b>' + money(d.khong_quang_cao) + ' số</b></div></div>';
  /* v617: chip lọc theo kênh và theo nơi ghi (quầy, web, Zalo OA...), có đếm. */
  var cc = {
    ma: 'crmDy',
    chang: { ds: [{ k: 'Đồng ý', ten: 'Đồng ý' }, { k: 'Từ chối', ten: 'Từ chối' }], dem: null, chon: crmDyLoc, tatCa: 'Tất cả' },
    ho: [
      { k: 'kenh', nhieu: 1, tatCa: 'Mọi kênh', chon: crmDyKenh, dem: null, mau: '#0B7C93',
        ds: CRM_KENH.map(function (k) { return { k: k, ten: CRM_IC_KENH[k] + ' ' + k }; }) },
      { k: 'noi', nhieu: 1, tatCa: 'Mọi nơi ghi', chon: crmDyNoi, dem: d.theo_noi || null,
        ds: CRM_NOI_GHI.map(function (x) { return { k: x[0], ten: x[1] + ' ' + x[0] }; }) }
    ],
    tim: { gt: crmDyTim, goiY: '🔎 Tìm tên khách, mã khách, số điện thoại' }
  };
  html += dsCongCu(cc);
  if (crmDyTim) html += '<div data-crmdyloc="1" style="font-size:13px;color:#101828;background:#fffaeb;border-radius:8px;padding:8px 10px;margin:0 0 10px">Đang tìm "' +
    h(crmDyTim) + '": <b>' + money(crmDyDong.length) + (crmDyCon ? '+' : '') + ' dòng</b></div>';
  html += (d.dong || []).length ? '<div class="card">' + d.dong.map(function (r) {
    return '<div data-crmdykh="' + h(r.khach) + '" style="padding:12px 14px;border-bottom:1px solid #f0f2f6;cursor:pointer">' +
      '<div style="display:flex;justify-content:space-between;gap:8px"><b style="font-size:14.5px">' + h(r.ten_khach) + '</b>' +
      crmTagDy(r.kenh, r.trang_thai) + '</div>' +
      '<div style="font-size:12.5px;color:#8a8f9c">' + crmNoiGhiChip(r.noi_ghi) + h(r.nguoi === 'Guest' ? 'khách tự bấm' : (r.ten_nguoi || '')) + ' · ' + crmGioNgay(r.luc) + '</div></div>';
  }).join('') + '</div>' : crmTrong(crmDyTim ? '🔎' : '✅', crmDyTim ? 'Không có dòng nào khớp chữ tìm. Thử tên khác hoặc vài số cuối của điện thoại.'
    : 'Chưa có dòng nào. Khi thu ngân hỏi khách ở quầy, dòng đầu tiên hiện ở đây.');
  if (crmDyCon) html += '<button class="btn gh" data-crmdythem="1" style="margin:0">Xem thêm dòng cũ hơn</button>';
  var b = frame(tieuDe, html);
  dsCongCuNoi(b, cc, function (ho, v) {
    if (ho === 'chang') crmDyLoc = v; else if (ho === 'tim') crmDyTim = v;
    else if (ho === 'noi') crmDyNoi = v; else if (ho === 'kenh') crmDyKenh = v;
    scrCrmDongY();
  });
  b.onclick = function (e) {
    if (e.target.closest('[data-crmdythem]')) return scrCrmDongY(true);
    var kh = e.target.closest('[data-crmdykh]');
    if (kh) { var dd = crmDyDong.filter(function (x) { return x.khach === kh.getAttribute('data-crmdykh'); })[0] || {};
      return crmMoHoSo(kh.getAttribute('data-crmdykh'), dd.ten_khach, {ham:'vagabond.crm.ho_so_dong_y',tham:{dong:dd.name}}); }
  };
}

/* Chip nơi ghi trên dòng sổ đồng ý. THUẦN. */
function crmNoiGhiChip(noi) {
  var x = CRM_NOI_GHI.filter(function (y) { return y[0] === noi; })[0];
  if (!noi) return '';
  return '<span data-crmnoighi="' + h(noi) + '" style="display:inline-block;font-size:12px;font-weight:600;border-radius:999px;padding:2px 8px;margin-right:6px;background:#f2f4f7;color:#344054">' +
    (x ? x[1] + ' ' : '') + h(noi) + '</span>';
}

/* ================================================================ chiến dịch */

var crmCdMoi = null;   /* dữ liệu mở sẵn khi lập chiến dịch từ màn Nhóm khách */

function crmTagTt(tt) {
  return crmTag(tt, tt === 'Đang chạy' ? 'xanh' : tt === 'Nháp' ? 'vang' : 'xam');
}

var crmCdTt = '', crmCdTim = '';
/* Codex PR #505 vòng 3: máy chủ lọc theo trạng thái và chữ tìm, trả từng
   trang; nút Xem thêm lấy tiếp chiến dịch cũ hơn. Không lọc trên số dòng đã
   tải, vì chiến dịch cũ nằm ngoài trang đầu. */
var crmCdDsDong = [], crmCdDsCon = 0;
async function crmDsCd(them, loc) {
  var bat = them === true ? crmCdDsDong.length : 0;
  var d = await api(qvHieuLuc() && loc.da_chot ? 'vagabond.crm.ds_chien_dich_hieu_qua' : 'vagabond.crm.ds_chien_dich', Object.assign({ bat_dau: bat }, loc));
  crmCdDsDong = bat ? crmCdDsDong.concat(d.ds || []) : (d.ds || []);
  crmCdDsCon = +d.con_nua ? 1 : 0;
  return d;
}

async function scrCrmCdDs(them) {
  if (qvChan('CRMCD', 'Khách hàng và Marketing')) return;
  var tieuDe = 'Chiến dịch';
  if (!qvCo('CRMCD', coQuyenCrm())) return frame(tieuDe, crmTrong('🔒', 'Phân hệ Khách hàng chỉ mở cho Sales, quản lý cửa hàng và Marketing.'));
  if (them === true) busy(true);
  else frame(tieuDe, '<div class="emp"><div class="e1">⏳</div><div>Đang đọc chiến dịch...</div></div>');
  var d;
  try { d = await crmDsCd(them, { trang_thai: crmCdTt, tim: crmCdTim }); }
  catch (e) { if (qvLoi(e, 'Marketing')) return; if (them === true) { busy(false); return toast(errMsg(e), 5000); } return frame(tieuDe, crmTrong('⚠️', h(errMsg(e)))); }
  if (them === true) busy(false);
  var dem = d.dem || {};
  var cc = {
    ma: 'crmCd',
    chang: { nhieu: 1, ds: ['Nháp', 'Đang chạy', 'Đã kết thúc'].map(function (t) { return { k: t, ten: t }; }), dem: dem, chon: crmCdTt, tatCa: 'Tất cả' },
    tim: { gt: crmCdTim, goiY: '🔎 Tìm tên hoặc mã chiến dịch' }
  };
  var ds = crmCdDsDong, coGi = +dem.tat_ca || crmCdTim || crmCdTt;
  var html = (coGi ? dsCongCu(cc) : '') + (ds.length ? '<div class="card">' + ds.map(function (c) {
    var td = c.tien_do || {}, tong = (td['Chưa gọi'] || 0) + (td['Hẹn gọi lại'] || 0) + (td['Đã xong'] || 0);
    var b0 = Math.min(+c.buoc || 0, CRM_BUOC_CD.length);
    return '<div class="hub" data-crmcdmo="' + h(c.name) + '"><div class="hi">📣</div><div class="ht"><div class="h1">' + h(c.ten) + '</div>' +
      '<div class="h2">' + crmTagTt(c.trang_thai) + (c.kenh || []).map(function (k) { return crmTag((CRM_IC_KENH[k] || '') + ' ' + k, 'lam'); }).join('') + '</div>' +
      '<div class="h2" data-crmcdbuoc="' + b0 + '">' + (b0 >= CRM_BUOC_CD.length ? 'Đã xong cả 5 bước' : 'Bước ' + (b0 + 1) + '/5: ' + h(CRM_BUOC_CD[b0])) +
      (c.ngay_chot ? ' · chốt ' + crmNgay(c.ngay_chot) : '') +
      (tong ? ' · đã gọi ' + (tong - (td['Chưa gọi'] || 0)) + ' / ' + tong : '') + '</div></div>' +
      '<span class="fc" style="color:#c3c8d4;font-size:22px">&#8250;</span></div>';
  }).join('') + '</div>' : crmTrong('📣', coGi ? 'Không có chiến dịch nào khớp.' : 'Chưa có chiến dịch nào.' + (d.duoc_lap ? ' Bấm nút dưới để lập chiến dịch đầu tiên.' : '')));
  if (crmCdDsCon) html += '<button class="btn gh" data-crmcdthem="1" style="margin:0 0 10px">Xem thêm chiến dịch cũ hơn</button>';
  if (d.duoc_lap) html += '<button class="btn" data-crmcdnew="1" style="margin:0;min-height:50px;font-size:16px">+ Chiến dịch mới</button>';
  var b = frame(tieuDe, html);
  dsCongCuNoi(b, cc, function (ho, v) {
    if (ho === 'chang') crmCdTt = v; else if (ho === 'tim') crmCdTim = v;
    scrCrmCdDs();
  });
  b.onclick = function (e) {
    if (e.target.closest('[data-crmcdthem]')) return scrCrmCdDs(true);
    var m = e.target.closest('[data-crmcdmo]');
    if (m) { var ten = m.getAttribute('data-crmcdmo'); return go(function () { return scrCrmCd(ten); }); }
    if (e.target.closest('[data-crmcdnew]')) { crmCdMoi = null; return go(function () { return scrCrmCd(''); }); }
  };
}

var crmCd = null;
/* Codex PR #505 (AGENTS.md: màn lập phiếu phải có bản nháp tự lưu, v533).
   48-ban-soan-do.js khai loại 'chien_dich' và bọc scrCrmCd. Phần 58 đứng sau
   48 nên không dùng móc sdGhep: 48 gọi dat() TRƯỚC khi mở màn, gán bản nháp
   vào crmCdKhoiPhuc, rồi scrCrmCd ghép vào ngay sau khi dựng trạng thái. */
var crmCdKhoiPhuc = null;
var CRM_CD_NHAP = ['name', 'ten', 'loc', 'bo_loc', 'mo_ta_loc', 'kenh_goi', 'kenh_zalo', 'kenh_oa', 'goi_chua_hoi', 'tieu_de_oa', 'mon', 'sales', 'ctkm',
  'ma_uu_dai', 'ma_rieng', 'han', 'kich_ban', 'noi_dung_zalo', 'ty_le_doi_chung', 'modified'];
function crmCdNhap() {
  var c = crmCd;
  if (!c || c.trang_thai !== 'Nháp' || !+c.duoc_lap) return null;
  crmCdDocO();
  var o = {};
  CRM_CD_NHAP.forEach(function (k) { o[k] = c[k]; });
  return JSON.parse(JSON.stringify(o));
}
function crmCdGhepNhap() {
  var v = crmCdKhoiPhuc; crmCdKhoiPhuc = null;
  if (!v || !crmCd || crmCd.trang_thai !== 'Nháp' || (v.name || '') !== (crmCd.name || '')) return;
  /* v617: bản soạn dở mở từ bản cũ hơn bản đang lưu (người khác vừa sửa) thì
     KHÔNG ghép: ghép là lặng lẽ đè phần người kia sửa khi bấm Lưu. */
  if (v.name && v.modified && crmCd.modified && String(v.modified) !== String(crmCd.modified)) {
    toast('Chiến dịch đã được người khác sửa sau lần bạn soạn dở. Màn đang hiện bản mới nhất, phần soạn dở không ghép vào.', 6000);
    return;
  }
  CRM_CD_NHAP.forEach(function (k) { if (k !== 'modified' && v[k] !== undefined) crmCd[k] = v[k]; });
  /* Khung số "Ai sẽ được liên hệ" tính theo bản trên máy chủ, có thể đã cũ so
     với bản nháp: ẩn đi tới khi Lưu nháp đếm lại. */
  if (v.name) { crmCd.dong_chay = null; crmCd.ly_do_chua_chot = 'Lưu nháp để máy đếm lại khách theo bản đang soạn.'; }
}

/* Codex PR #505 vòng 2: Duyệt và Chốt chỉ gửi mã chiến dịch, máy chủ làm trên
   bản ĐÃ LƯU. Sửa kịch bản, nhóm, kênh hay Sales mà chưa Lưu nháp rồi bấm Chốt
   thì chốt nhầm bản cũ và mất phần vừa sửa. Giữ dấu của bản máy chủ trả về,
   khác dấu thì bắt Lưu nháp trước. */
var crmCdGoc = '';
var CRM_CD_CHUA_LUU = 'Có thay đổi chưa lưu. Bấm Lưu nháp để máy đếm lại khách và kiểm duyệt, rồi mới duyệt hay chốt.';
function crmCdDau(c) {
  c = c || {};
  var s = function (x) { return String(x == null ? '' : x); };
  var xep = function (o) {
    if (!o || typeof o !== 'object') return o == null ? '' : o;
    if (Array.isArray(o)) return o.map(xep);
    var r = {}; Object.keys(o).sort().forEach(function (k) { r[k] = xep(o[k]); }); return r;
  };
  return JSON.stringify([s(c.ten), xep(c.loc || {}), s(c.bo_loc), +c.kenh_goi ? 1 : 0, +c.kenh_zalo ? 1 : 0, +c.kenh_oa ? 1 : 0, +c.goi_chua_hoi ? 1 : 0, s(c.tieu_de_oa),
    (c.mon || []).map(function (x) { return s(x && x.item); }), (c.sales || []).map(function (x) { return s(x && x.nguoi); }),
    s(c.ctkm), s(c.han), s(c.kich_ban), s(c.noi_dung_zalo), +c.ty_le_doi_chung || 0]);
}
function crmCdChuaLuu() { return !!(crmCd && crmCd.name) && crmCdDau(crmCd) !== crmCdGoc; }
/* Codex PR #505 vòng 4: Lưu nháp xong thì 48 thôi theo dõi (sdDaLuu) mà màn
   vẫn sửa tiếp được, tải lại trang là mất phần sửa sau. Lưu xong mở lại màn
   qua bản bọc của 48 với mã chiến dịch vừa có, để bản nháp tự lưu theo dõi
   lại đúng chiến dịch đó; dùng luôn bản máy chủ vừa trả, không hỏi lại. */
var crmCdSan = null;

async function scrCrmCd(name) {
  if (qvChan('CRMCD', 'Khách hàng và Marketing')) return;
  var tieuDe = name ? 'Chiến dịch' : 'Chiến dịch mới';
  crmCdGoc = '';
  if (name && crmCdSan && crmCdSan.name === name) {
    crmCd = crmCdSan; crmCdSan = null;
    crmCdGoc = crmCdDau(crmCd);
  } else if (name) {
    crmCdSan = null;
    frame(tieuDe, '<div class="emp"><div class="e1">⏳</div><div>Đang đọc chiến dịch...</div></div>');
    try { crmCd = await api('vagabond.crm.doc_chien_dich', { name: name }); }
    catch (e) { if (qvLoi(e, 'Marketing')) return; return frame(tieuDe, crmTrong('⚠️', h(errMsg(e)))); }
    crmCdGoc = crmCdDau(crmCd);
  } else {
    var m = crmCdMoi || {};
    crmCd = {
      name: '', ten: '', trang_thai: 'Nháp', loc: m.loc || {}, bo_loc: m.bo_loc || '', mo_ta_loc: m.ten_loc || '',
      kenh_goi: 1, kenh_zalo: 0, kenh_oa: 0, goi_chua_hoi: 0, tieu_de_oa: '', ty_le_doi_chung: 10, mon: [], sales: [], kich_ban: '', noi_dung_zalo: '',
      ctkm: '', ma_uu_dai: '', han: '', kich_ban_duyet: 0, duoc_lap: crmCoLap() ? 1 : 0, duoc_duyet: hasRole('System Manager') ? 1 : 0,
      dong_chay: null, ly_do_chua_chot: ''
    };
    crmCdMoi = null;
  }
  crmCdGhepNhap();
  crmCdVe();
}

function crmCdNhan(t) { return '<div style="font-size:12px;color:#0B7C93;font-weight:600;margin:12px 0 6px">' + t + '</div>'; }

function crmCdVe() {
  var c = crmCd, nhap = c.trang_thai === 'Nháp', sua = nhap && c.duoc_lap;
  var dis = sua ? '' : ' disabled';
  /* v617: thanh 5 bước của chiến dịch (máy chủ tính bước, crm.buoc_chien_dich). */
  var html = '<div class="card" data-crmcdbuocthe="1" style="padding:12px 8px 10px">' + veBuoc(CRM_BUOC_CD.map(function (t) { return { ten: t }; }),
    c.buoc == null ? 0 : +c.buoc, 'Các bước của chiến dịch') + '</div>';
  if (!nhap) html += '<div class="card" style="padding:12px 14px">' + crmTagTt(c.trang_thai) +
    '<div style="font-size:13px;color:#475467">Chốt ' + crmGioNgay(c.ngay_chot) + '. Danh sách đã khoá, không đổi theo nhóm chạy đêm.</div></div>';
  if (!nhap && +c.kenh_oa) html += crmCdOaThe(c);
  html += '<div class="card" style="padding:4px 14px 14px">' +
    crmCdNhan('TÊN CHIẾN DỊCH') +
    '<input class="tin" id="crmCdTen" value="' + h(c.ten) + '"' + dis + ' placeholder="Ví dụ: Giáng sinh 2026 gọi khách mùa lễ cũ" style="font-size:15px;font-weight:500;text-align:left;padding:0 12px">' +
    crmCdNhan('NHÓM KHÁCH') +
    crmNutChon('data-crmcdloc="1"', '🎯', h(c.mo_ta_loc || 'Chọn nhóm hoặc bộ lọc đã lưu'), !sua) +
    crmCdNhan('KÊNH') +
    kmHangChip(CRM_CD_KENH.filter(function (x) { return sua || +c['kenh_' + x[0]]; }).map(function (x) {
      return posChipNut(sua ? 'data-crmcdk="' + x[0] + '"' : 'data-x', x[1], !!+c['kenh_' + x[0]]);
    }).join('')) +
    '<div data-crmcdkenhgiai="1" style="font-size:12.5px;color:#667085;line-height:1.45;margin-top:2px">' + CRM_CD_KENH.map(function (x) {
      return '<div>' + x[1] + ': ' + x[2] + '</div>'; }).join('') + '</div>' +
    /* v931 (anh Việt 21/12/2026): gọi cả khách chưa được hỏi đồng ý, mặc định tắt, chỉ khi có kênh Gọi điện. */
    (+c.kenh_goi ? '<div style="display:flex;align-items:center;gap:10px;margin-top:10px">' +
      '<div style="flex:1;min-width:0"><div style="font-size:14px;font-weight:600">Gọi cả khách chưa được hỏi đồng ý</div>' +
      '<div style="font-size:12.5px;color:#667085;line-height:1.45">Bật: Sales gọi cả khách chưa từng được hỏi, hỏi luôn khách có đồng ý nhận tin không. Khách đã từ chối và khách trong Danh sách không quảng cáo vẫn bị loại. Tắt: chỉ gọi khách đã đồng ý. Bật hay tắt đều phải duyệt lại.</div></div>' +
      (sua ? crmCongTac('data-crmcdchuahoi="1"', +c.goi_chua_hoi) : '<span style="font-size:13px;font-weight:600">' + (+c.goi_chua_hoi ? 'Đang bật' : 'Đang tắt') + '</span>') + '</div>' : '') +
    (+c.kenh_oa ? crmCdNhan('TIÊU ĐỀ TIN ZALO OA') +
      '<input class="tin" id="crmCdOaTd" maxlength="100" value="' + h(c.tieu_de_oa || '') + '"' + dis + ' placeholder="Ưu đãi từ The Vagabond Pâtisserie" style="font-size:15px;font-weight:500;text-align:left;padding:0 12px">' : '') +
    crmCdNhan('MÓN GIỚI THIỆU') +
    /* Codex PR #505 vòng 4: mỗi món giới thiệu một dòng có ảnh món (ô 🍰 khi chưa có ảnh). */
    '<div>' + (c.mon || []).map(function (x, i) {
      return '<div class="li" data-crmcdmonr="' + h(x.item) + '" style="padding:8px 0;cursor:default">' + anhMon(x.anh) +
        '<div class="lt"><div class="l1" style="font-size:14.5px">' + h(x.ten || x.item) + '</div></div>' +
        (sua ? '<button type="button" data-crmcdbomon="' + i + '" aria-label="Bỏ món này" style="border:0;background:#f2f4f7;color:#475467;border-radius:10px;min-width:44px;min-height:44px;font-size:16px">✕</button>' : '') + '</div>';
    }).join('') + (sua ? '<button class="btn gh" data-crmcdmon="1" style="margin:4px 0 0;padding:10px;font-size:14px">+ Thêm món</button>' : '') + '</div>' +
    crmCdNhan('MÃ ƯU ĐÃI') +
    crmNutChon('data-crmcdkm="1"', '🎫', c.ctkm ? h(c.ctkm) : 'Chọn chương trình khuyến mãi có mã', !sua,
      c.ctkm ? (c.ma_uu_dai ? 'Cả chiến dịch chung mã ' + h(c.ma_uu_dai) : 'Mỗi khách một mã riêng, dùng một lần, máy phát lúc chốt') : '') +
    '<div style="font-size:12px;color:#8a8f9c;margin-top:4px">Mã để đếm đơn chiến dịch mang về. Chương trình "Mã dùng một lần": mỗi khách được liên hệ nhận một mã riêng; "Mã cố định": cả chiến dịch dùng chung một mã. Tin Zalo ghi {ma} ở chỗ muốn hiện mã.</div>' +
    crmCdNhan('HẠN CHIẾN DỊCH') +
    '<input class="tin" type="date" id="crmCdHan" value="' + h(c.han || '') + '"' + dis + ' style="font-size:15px;font-weight:500">' +
    crmCdNhan('SALES NHẬN DANH SÁCH' + (+c.kenh_goi || +c.kenh_zalo ? '' : ' <span style="color:#667085;font-weight:500">· chỉ Zalo OA thì không cần</span>')) +
    '<div>' + (c.sales || []).map(function (s, i) {
      return crmTag('👤 ' + (s.ten || s.nguoi), 'xam').replace('</span>', sua ? ' <b data-crmcdbosl="' + i + '" style="cursor:pointer">✕</b></span>' : '</span>');
    }).join('') + (sua ? '<button class="btn gh" data-crmcdsl="1" style="margin:4px 0 0;padding:10px;font-size:14px">+ Thêm Sales</button>' : '') + '</div>' +
    crmCdNhan('KỊCH BẢN GỌI ' + (+c.kich_ban_duyet ? '<span style="color:#05603a">· đã duyệt</span>' : '<span style="color:#93370d">· chưa duyệt</span>')) +
    '<textarea class="nt" id="crmCdKb" rows="4"' + dis + ' placeholder="Ví dụ: chào khách, giới thiệu món mới mùa lễ, nhắc mã ưu đãi và hạn dùng">' + h(c.kich_ban || '') + '</textarea>' +
    (sua ? '<div style="font-size:12px;color:#8a8f9c;margin-top:4px">Sửa kịch bản hay tin Zalo sau khi duyệt thì phải duyệt lại.</div>' : '') +
    crmCdNhan('TIN ZALO ({ten} là tên khách, {ma} là mã ưu đãi)' + (+c.kenh_oa ? ' · máy gửi qua OA' : '')) +
    '<textarea class="nt" id="crmCdZalo" rows="3"' + dis + ' placeholder="Ví dụ: Chào {ten}, The Vagabond có món mới mùa Giáng sinh...">' + h(c.noi_dung_zalo || '') + '</textarea>' +
    '</div>';
  var dc = c.dong_chay;
  if (dc) {
    html += '<div class="sec">Ai sẽ được liên hệ</div><div class="card" data-crmdc="1">' +
      crmDcDong('Trong nhóm', money(dc.trong_nhom), '') +
      crmDcDong('Loại: chưa đồng ý kênh đã chọn', '− ' + money(dc.chua_dong_y), 'loai') +
      crmDcDong('Loại: trong Danh sách không quảng cáo', '− ' + money(dc.khong_quang_cao), 'loai') +
      crmDcDong('Đối chứng ' + (c.ty_le_doi_chung || 0) + '%: giữ lại, không liên hệ', money(dc.doi_chung), 'dc') +
      crmDcDong(+c.kenh_goi || +c.kenh_zalo ? 'Chia cho ' + (dc.so_sales || 0) + ' Sales' : 'Máy gửi tin Zalo OA', money(dc.nhan), 'ok') + '</div>' +
      crmChan('Máy chọn đối chứng ngẫu nhiên và khoá cố định lúc chốt. Danh sách đã chốt không đổi theo nhóm chạy đêm.');
  }
  if (sua) {
    var chuaLuu = crmCdChuaLuu(), lyDo = c.ly_do_chua_chot || (chuaLuu ? CRM_CD_CHUA_LUU : '');
    html += '<button class="btn gh" data-crmcdluu="1" style="margin:0 0 10px">💾 Lưu nháp' + (c.name ? '' : ' và đếm khách') + '</button>';
    if (c.name && c.duoc_duyet && !+c.kich_ban_duyet) html += '<button class="btn gh" data-crmcdduyet="1"' + (chuaLuu ? ' disabled' : '') + ' style="margin:0 0 10px">✔ Duyệt kịch bản gọi và tin Zalo</button>';
    if (c.name && +c.kenh_oa) html += '<button class="btn gh" data-crmoathu="1"' + (chuaLuu ? ' disabled' : '') + ' style="margin:0 0 10px">💠 Gửi thử tin OA vào UID thử</button>';
    if (c.name) {
      if (lyDo) html += '<div data-crmlydo="1" style="font-size:13px;color:#93370d;margin:0 2px 8px">' + h(lyDo) + '</div>';
      html += '<button class="btn" data-crmcdchot="1"' + (lyDo ? ' disabled' : '') + ' style="margin:0">Chốt danh sách và chia việc</button>';
    }
  } else if (!nhap) {
    if (qvCo('CRMHQ', true)) html += '<button class="btn" data-crmcdhq="1" style="margin:0 0 10px">📊 Xem hiệu quả</button>';
    if (c.duoc_lap && c.trang_thai === 'Đang chạy') html += '<button class="btn gh" data-crmcdkt="1" style="margin:0">Kết thúc chiến dịch</button>';
  }
  var b = frame(c.name ? c.ten || 'Chiến dịch' : 'Chiến dịch mới', html);
  b.onclick = crmCdBam;
}

function crmDcDong(nhan, so, kieu) {
  var nen = kieu === 'ok' ? 'background:#f3fcfe;' : kieu === 'dc' ? 'background:#fffaeb;' : '';
  var mau = kieu === 'loai' ? '#b42318' : kieu === 'ok' ? '#0B7C93' : kieu === 'dc' ? '#93370d' : '#16181d';
  return '<div data-crmdcd="' + h(kieu || 'tong') + '" style="display:flex;align-items:center;justify-content:space-between;gap:8px;padding:10px 14px;border-bottom:1px solid #f0f2f6;font-size:14.5px;' + nen + '">' +
    '<span style="color:#475467">' + h(nhan) + '</span><b style="font-size:16px;color:' + mau + '">' + h(so) + '</b></div>';
}

function crmCdDocO() {
  /* Ô không có trên màn (đã rời màn, bản nháp tự lưu gọi tới) thì giữ giá trị
     cũ, không ghi chuỗi rỗng đè lên. */
  var c = crmCd, v = function (id, cu) { var n = document.getElementById(id); return n ? n.value : cu; };
  c.ten = v('crmCdTen', c.ten); c.han = v('crmCdHan', c.han); c.kich_ban = v('crmCdKb', c.kich_ban);
  c.noi_dung_zalo = v('crmCdZalo', c.noi_dung_zalo); c.tieu_de_oa = v('crmCdOaTd', c.tieu_de_oa);
}

/* Ba kênh của chiến dịch: mã lưu, chip, một dòng giải thích (skill thiết kế). */
var CRM_CD_KENH = [
  ['goi', '📞 Gọi điện', 'Sales gọi theo kịch bản, khách đã đồng ý cho gọi.'],
  ['zalo', '💬 Zalo cá nhân', 'Sales chép tin soạn sẵn, tự nhắn từ Zalo của mình.'],
  ['oa', '💠 Zalo OA', 'Máy gửi tin Truyền thông qua OA cho khách đang quan tâm OA và đã đồng ý nhận tin Zalo.']
];

/* Thẻ gửi Zalo OA của chiến dịch đã chốt: đếm từng trạng thái, nút gửi. */
function crmCdOaThe(c) {
  var dm = c.oa_dem || {}, dang = c.oa_trang_thai === 'Đang gửi';
  var chua = dm['Chưa gửi'] || 0, loi = dm['Lỗi'] || 0;
  var buoc = [{ ten: 'Chưa gửi', n: chua }, { ten: 'Đã gửi', n: dm['Đã gửi'] || 0 }, { ten: 'Lỗi', n: loi, loi: !!loi }, { ten: 'Bỏ qua', n: dm['Bỏ qua'] || 0 }];
  var html = '<div class="sec">Gửi tin Zalo OA</div><div class="card" data-crmoathe="1" style="padding:12px 8px 12px">' +
    veBuoc(buoc, dang ? 0 : chua ? 0 : 4, 'Tiến độ gửi Zalo OA') +
    '<div style="font-size:13px;color:#475467;margin:8px 6px 0;line-height:1.45">' +
    (dang ? '<b style="color:#0B7C93">Máy đang gửi...</b> Mở lại màn sau ít phút để xem số mới.' : h(c.oa_ket_qua || 'Chưa gửi lần nào.')) + '</div>';
  if (c.duoc_lap && c.trang_thai === 'Đang chạy' && !dang && (chua || loi)) {
    html += +c.oa_bat ? '<button class="btn" data-crmoagui="1" style="margin:10px 6px 0;width:calc(100% - 12px)">💠 Gửi tin Zalo OA cho ' + money(chua + loi) + ' khách</button>'
      : crmChan('Kênh Zalo OA đang tắt trong Cài đặt. Gửi thử thành công rồi nhờ giám đốc bật.');
  }
  return html + '</div>';
}

async function crmCdBam(e) {
  var c = crmCd;
  if (e.target.closest('[disabled]')) return;
  var k = e.target.closest('[data-crmcdk]');
  if (k) { crmCdDocO(); var kk = 'kenh_' + k.getAttribute('data-crmcdk'); c[kk] = +c[kk] ? 0 : 1; return crmCdVe(); }
  if (e.target.closest('[data-crmcdchuahoi]')) { crmCdDocO(); c.goi_chua_hoi = +c.goi_chua_hoi ? 0 : 1; return crmCdVe(); }
  if (e.target.closest('[data-crmoathu]')) {
    crmCdDocO();
    if (crmCdChuaLuu()) { crmCdVe(); return toast(CRM_CD_CHUA_LUU, 5000); }
    busy(true);
    try {
      var tk = await api('vagabond.zalo_oa.gui_thu_oa', { name: c.name }); busy(false);
      return +tk.ok ? toast('Đã gửi thử. Mở Zalo của UID thử để xem tin.', 4000) : baoTin(h(tk.loi || 'Zalo từ chối tin'), 'Gửi thử chưa được');
    } catch (er) { busy(false); return toast(errMsg(er), 5000); }
  }
  if (e.target.closest('[data-crmoagui]')) {
    if (!(await confirmSheet('Gửi tin Zalo OA?', 'Máy gửi tin đã duyệt cho từng khách đang quan tâm OA và còn đồng ý nhận tin Zalo. Khách đã rút đồng ý được bỏ qua.'))) return;
    busy(true);
    try { await api('vagabond.zalo_oa.gui_chien_dich_oa', { name: c.name }); busy(false); toast('Đã xếp việc gửi. Máy gửi dần, mở lại màn để xem số.', 4500); return scrCrmCd(c.name); }
    catch (er) { busy(false); return toast(errMsg(er), 5000); }
  }
  var bm = e.target.closest('[data-crmcdbomon]');
  if (bm) { crmCdDocO(); c.mon.splice(+bm.getAttribute('data-crmcdbomon'), 1); return crmCdVe(); }
  var bs = e.target.closest('[data-crmcdbosl]');
  if (bs) { crmCdDocO(); c.sales.splice(+bs.getAttribute('data-crmcdbosl'), 1); return crmCdVe(); }
  if (e.target.closest('[data-crmcdmon]')) {
    crmCdDocO();
    var ds = await vgbChonMon({ tieu_de: 'Món giới thiệu trong chiến dịch', nhieu: true });
    (ds || []).forEach(function (m) {
      if (!c.mon.some(function (x) { return x.item === m.ma; })) c.mon.push({ item: m.ma, ten: m.ten, anh: m.hinh || '' });
    });
    return crmCdVe();
  }
  if (e.target.closest('[data-crmcdsl]')) {
    crmCdDocO();
    var sl;
    try { sl = await api('vagabond.crm.ds_sales', {}); } catch (er) { return toast(errMsg(er), 5000); }
    var chon = await hoiChonNhieu('Sales nhận danh sách gọi', 'Khách được chia đều, lần lượt từng người.',
      (sl.ds || []).map(function (u) { return { k: u.name, nhan: u.ten, mo_ta: u.name }; }),
      c.sales.map(function (s) { return s.nguoi; }), 'Chọn');
    if (chon) {
      c.sales = chon.map(function (u) {
        var x = (sl.ds || []).filter(function (y) { return y.name === u; })[0];
        return { nguoi: u, ten: x ? x.ten : u };
      });
    }
    return crmCdVe();
  }
  if (e.target.closest('[data-crmcdkm]')) {
    crmCdDocO();
    var km;
    try { km = await api('vagabond.crm.ds_ctkm_ma', {}); } catch (er) { return toast(errMsg(er), 5000); }
    if (!(km.ds || []).length) return baoTin('Chưa có chương trình khuyến mãi nào đang bật có mã. Tạo ở phân hệ Đơn hàng và Sales, Chương trình khuyến mãi (chọn "Mã dùng một lần" hoặc "Mã cố định"), rồi quay lại chọn.', 'Chưa có mã để chọn');
    var ma = await hoiChon('Mã ưu đãi của chiến dịch', 'Mã dùng một lần: mỗi khách một mã riêng. Mã cố định: cả chiến dịch chung một mã.',
      km.ds.map(function (x) { return { k: x.name, icon: +x.rieng ? '🎟' : '🎫', nhan: x.ten || x.name,
        mo_ta: (+x.rieng ? 'Mỗi khách một mã riêng, dùng một lần' : 'Chung mã ' + x.ma) + (x.den_ngay ? ' · tới ' + crmNgay(x.den_ngay) : '') }; }), c.ctkm);
    if (ma) { var xm = km.ds.filter(function (x) { return x.name === ma; })[0] || {}; c.ctkm = ma; c.ma_uu_dai = xm.ma || ''; c.ma_rieng = +xm.rieng ? 1 : 0; }
    return crmCdVe();
  }
  if (e.target.closest('[data-crmcdloc]')) {
    crmCdDocO();
    var nk;
    try { nk = await api(qvHieuLuc() ? 'vagabond.crm.bo_loc_cho_chien_dich' : 'vagabond.crm.nhom_khach', {}); } catch (er) { return toast(errMsg(er), 5000); }
    var lua = nk.bo_loc.map(function (b) { return { k: 'BL:' + b.name, icon: '🎯', nhan: b.ten, mo_ta: b.mo_ta + (qvHieuLuc() ? '' : ' · ' + money(b.so) + ' khách') }; })
      .concat(nk.nhom.map(function (n) { return { k: 'NH:' + n.nhom, icon: '🧩', nhan: 'Nhóm ' + n.nhom, mo_ta: qvHieuLuc() ? (n.giai_thich || '') : n.giai_thich + ' · ' + money(n.so) + ' khách' }; }));
    var x = await hoiChon('Chọn nhóm khách', 'Bộ lọc đã lưu ở trên, nhóm máy chia ở dưới.', lua, '');
    if (x && x.indexOf('BL:') === 0) {
      var b = nk.bo_loc.filter(function (y) { return 'BL:' + y.name === x; })[0];
      c.loc = b.loc; c.bo_loc = b.name; c.mo_ta_loc = b.ten;
    } else if (x) {
      c.loc = { nhom: [x.slice(3)] }; c.bo_loc = ''; c.mo_ta_loc = 'Nhóm ' + x.slice(3);
    }
    return crmCdVe();
  }
  if (e.target.closest('[data-crmcdluu]')) { crmCdDocO(); return crmCdLuu(); }
  /* Chữ gõ trong ô không vẽ lại màn, nên nút còn sáng: kiểm lại lúc bấm. */
  if (e.target.closest('[data-crmcdduyet], [data-crmcdchot]')) {
    crmCdDocO();
    if (crmCdChuaLuu()) { crmCdVe(); return toast(CRM_CD_CHUA_LUU, 5000); }
  }
  if (e.target.closest('[data-crmcdduyet]')) return crmCdGoi('vagabond.crm.duyet_kich_ban', 'Đã duyệt kịch bản gọi');
  if (e.target.closest('[data-crmcdchot]')) {
    var dc = c.dong_chay || {};
    var ok = await confirmSheet('Chốt danh sách?', 'Máy giữ ' + money(dc.doi_chung || 0) + ' khách làm đối chứng và ' +
      (+c.kenh_goi || +c.kenh_zalo ? 'chia ' + money(dc.nhan || 0) + ' khách cho ' + (dc.so_sales || 0) + ' Sales' : 'giữ ' + money(dc.nhan || 0) + ' khách để máy gửi Zalo OA') +
      (c.ctkm && !c.ma_uu_dai ? ', phát mỗi khách một mã riêng' : '') + '. Sau khi chốt, danh sách không đổi nữa.');
    if (ok) return crmCdGoi('vagabond.crm.chot_chien_dich', 'Đã chốt danh sách, Sales đã thấy khách của mình');
    return;
  }
  if (e.target.closest('[data-crmcdhq]')) { var n = c.name; return go(function () { return scrCrmHieuQua(n); }); }
  if (e.target.closest('[data-crmcdkt]')) {
    if (await confirmSheet('Kết thúc chiến dịch?', 'Danh sách gọi không còn hiện cho Sales. Số liệu hiệu quả vẫn giữ.')) {
      busy(true);
      try { await api('vagabond.crm.ket_thuc_chien_dich', { name: c.name }); busy(false); toast('Đã kết thúc'); scrCrmCd(c.name); }
      catch (er) { busy(false); toast(errMsg(er), 5000); }
    }
  }
}

async function crmCdLuu() {
  var c = crmCd;
  busy(true);
  try {
    var d = await api('vagabond.crm.luu_chien_dich', { dat: JSON.stringify({
      name: c.name || '', modified: c.modified || '', ten: c.ten, loc: c.loc, bo_loc: c.bo_loc || '', kenh_goi: +c.kenh_goi ? 1 : 0, kenh_zalo: +c.kenh_zalo ? 1 : 0,
      kenh_oa: +c.kenh_oa ? 1 : 0, goi_chua_hoi: +c.kenh_goi && +c.goi_chua_hoi ? 1 : 0, tieu_de_oa: c.tieu_de_oa || '',
      ctkm: c.ctkm || '', han: c.han || '', kich_ban: c.kich_ban, noi_dung_zalo: c.noi_dung_zalo, ty_le_doi_chung: c.ty_le_doi_chung,
      mon: c.mon, sales: c.sales.map(function (s) { return s.nguoi; })
    }) });
    busy(false);
    d.mo_ta_loc = c.bo_loc ? (c.mo_ta_loc || d.mo_ta_loc) : d.mo_ta_loc;
    crmCd = d; crmCdGoc = crmCdDau(d);
    toast('Đã lưu nháp');
    if (d.name && d.trang_thai === 'Nháp' && +d.duoc_lap) {
      /* Thay nấc đang đứng (không đẩy thêm nấc): lùi ra vẫn về danh sách. */
      var ma = d.name; crmCdSan = d;
      return go(function () { return scrCrmCd(ma); }, true);
    }
    crmCdVe();
  } catch (e) { busy(false); toast(errMsg(e), 5000); }
}

async function crmCdGoi(method, xong) {
  busy(true);
  try {
    crmCd = await api(method, { name: crmCd.name }); crmCdGoc = crmCdDau(crmCd);
    busy(false); toast(xong, 3600); crmCdVe();
  } catch (e) { busy(false); toast(errMsg(e), 5000); }
}

/* ================================================================ hiệu quả */

var crmHqTt = '', crmHqTim = '';
async function scrCrmHqDs(them) {
  if (qvChan('CRMHQ', 'Khách hàng và Marketing')) return;
  /* Ô Hiệu quả chiến dịch mở danh sách chiến dịch đã chốt. Codex PR #505
     vòng 3: có ô tìm và chip trạng thái (AGENTS: ô tìm nhanh ở đầu mọi danh
     sách), máy chủ lọc "đã chốt" nên nháp mới không đẩy chiến dịch cũ ra. */
  var tieuDe = 'Hiệu quả chiến dịch';
  if (!qvCo('CRMHQ', coQuyenCrm())) return frame(tieuDe, crmTrong('🔒', 'Phân hệ Khách hàng chỉ mở cho Sales, quản lý cửa hàng và Marketing.'));
  if (them === true) busy(true);
  else frame(tieuDe, '<div class="emp"><div class="e1">⏳</div><div>Đang đọc chiến dịch...</div></div>');
  var d;
  try { d = await crmDsCd(them, { trang_thai: crmHqTt, tim: crmHqTim, da_chot: 1 }); }
  catch (e) { if (qvLoi(e, 'Marketing')) return; if (them === true) { busy(false); return toast(errMsg(e), 5000); } return frame(tieuDe, crmTrong('⚠️', h(errMsg(e)))); }
  if (them === true) busy(false);
  var dem = d.dem || {}, ds = crmCdDsDong;
  var cc = {
    ma: 'crmHq',
    chang: { ds: ['Đang chạy', 'Đã kết thúc'].map(function (t) { return { k: t, ten: t }; }), dem: dem, chon: crmHqTt, tatCa: 'Tất cả' },
    tim: { gt: crmHqTim, goiY: '🔎 Tìm tên hoặc mã chiến dịch' }
  };
  var coGi = +dem.tat_ca || crmHqTim || crmHqTt;
  var html = (coGi ? dsCongCu(cc) : '') + (ds.length ? '<div class="card">' + ds.map(function (c) {
    return '<div class="hub" data-crmhqmo="' + h(c.name) + '"><div class="hi">📊</div><div class="ht"><div class="h1">' + h(c.ten) + '</div>' +
      '<div class="h2">' + crmTagTt(c.trang_thai) + 'chốt ' + crmNgay(c.ngay_chot) + ' · ' + money(c.so_nhan) + ' khách được liên hệ, ' +
      money(c.so_doi_chung) + ' đối chứng</div></div><span class="fc" style="color:#c3c8d4;font-size:22px">&#8250;</span></div>';
  }).join('') + '</div>' : crmTrong('📊', coGi ? 'Không có chiến dịch nào khớp.' : 'Chưa có chiến dịch nào đã chốt danh sách.'));
  if (crmCdDsCon) html += '<button class="btn gh" data-crmhqthem="1" style="margin:0">Xem thêm chiến dịch cũ hơn</button>';
  var b = frame(tieuDe, html);
  dsCongCuNoi(b, cc, function (ho, v) {
    if (ho === 'chang') crmHqTt = v; else if (ho === 'tim') crmHqTim = v;
    scrCrmHqDs();
  });
  b.onclick = function (e) {
    if (e.target.closest('[data-crmhqthem]')) return scrCrmHqDs(true);
    var m = e.target.closest('[data-crmhqmo]');
    if (m) { var n = m.getAttribute('data-crmhqmo'); return go(function () { return scrCrmHieuQua(n); }); }
  };
}

async function scrCrmHieuQua(name) {
  if (qvChan('CRMHQ', 'Khách hàng và Marketing')) return;
  var tieuDe = 'Hiệu quả chiến dịch';
  frame(tieuDe, '<div class="emp"><div class="e1">⏳</div><div>Đang đếm đơn của hai nhóm...</div></div>');
  var d;
  try { d = await api('vagabond.crm.hieu_qua_chien_dich', { name: name }); }
  catch (e) { if (qvLoi(e, 'Marketing')) return; return frame(tieuDe, crmTrong('⚠️', h(errMsg(e)))); }
  var a = d.nhan, b = d.doi_chung;
  var o = function (t, g) {
    return '<div style="flex:1;background:#fff;border-radius:16px;padding:14px;box-shadow:0 1px 3px rgba(20,25,40,.07)">' +
      '<div style="font-size:13px;color:#8a8f9c">' + t + '</div><div style="font-size:22px;font-weight:700;margin:4px 0">' + money(g.so_khach) + '</div>' +
      '<div style="font-size:13px;color:#8a8f9c">khách</div>' + crmKv('Có mua', String(g.ty_le_mua).replace('.', ',') + '%') +
      crmKv('Bình quân / khách', money(g.binh_quan) + ' đ') + '</div>';
  };
  var html = '<div class="card" style="padding:12px 14px"><div style="font-weight:700;font-size:16px">' + h(d.ten) + '</div>' +
    '<div data-crmhqmoc="1" style="font-size:13px;color:#8a8f9c">Đo từ ' + crmGioNgay(d.tu) + ' (lúc chốt) tới ' + crmGioNgay(d.den) + ', cùng mốc cho cả hai nhóm' +
    (d.dang_do ? ' · <b style="color:#93370d">đang đo, số còn tăng</b>' : '') + '</div></div>' +
    '<div data-crmhqhai="1" style="display:flex;gap:10px">' + o('Nhóm được liên hệ', a) + o('Nhóm đối chứng', b) + '</div>';
  html += '<div class="card" style="margin-top:12px;padding:12px 14px">';
  if (d.co_doi_chung) {
    html += '<div style="font-size:12px;color:#0B7C93;font-weight:600">CHIẾN DỊCH MANG VỀ THÊM</div>' +
      '<div data-crmhqthem="1" style="font-size:24px;font-weight:700;color:' + (d.mang_ve_them >= 0 ? '#05603a' : '#b42318') + '">≈ ' + money(d.mang_ve_them) + ' đ</div>' +
      '<div style="font-size:13px;color:#8a8f9c">(' + money(a.binh_quan) + ' − ' + money(b.binh_quan) + ') × ' + money(a.so_khach) + ' khách. So bình quân mỗi khách, không trừ thẳng hai tổng.</div>';
  } else {
    html += '<div style="font-size:13.5px;color:#475467">Chiến dịch này không giữ nhóm đối chứng (dưới 10 khách đủ điều kiện), nên chỉ có số đơn, chưa tách được phần chiến dịch mang về thêm.</div>';
  }
  html += crmKv('Đơn dùng mã ' + (d.ma_uu_dai || d.ctkm || ''), d.ctkm ? money(d.don_dung_ma) + ' đơn' : 'chưa gắn mã') +
    (+d.ma_rieng ? crmKv('Mã riêng đã dùng', money(d.ma_rieng_dung) + ' / ' + money(d.ma_rieng) + ' mã') : '') +
    crmKv('Khách xin ngừng nhận tin', money(d.khach_tu_choi)) + '</div>';
  if ((d.theo_sales || []).length) {
    html += '<div class="sec">Theo từng Sales</div><div class="card" style="padding:4px 14px 10px">' + d.theo_sales.map(function (s) {
      return crmKv((s.ten || s.sales || '') + ' · ' + money(s.so_khach) + ' khách, đã gọi xong ' + money(s.da_xong), money(s.so_don) + ' đơn');
    }).join('') + '</div>';
  }
  frame(tieuDe, html);
}

/* ================================================================ tin Zalo tự động (v621)

   Anh Việt 29/10/2026: ERP thành trung tâm duy nhất gửi tin cho khách, thay
   phần Kịch bản CSKH của CRM Fabi. Luật Zalo từ 01/03/2026: mọi tin qua máy
   phải theo MẪU Zalo đã duyệt, câu chữ cố định trong mẫu, máy chỉ điền tên
   khách, mã hoá đơn, điểm, mã voucher. Vì vậy màn này KHÔNG có ô soạn tin tự
   do: mỗi kịch bản gắn một mã mẫu, màn hiện mẫu đã duyệt chưa.
   Máy chủ: vagabond/zalo_kich_ban.py. Màn chỉ hiện số máy chủ trả (QT-19). */
var CRM_ZL_IC = { sau_mua: '🧾', sinh_nhat: '🎂', quay_lai: '👋', quay_lai_2: '👋', den_bu_nhe: '🤝', den_bu_vua: '🤝', den_bu_nang: '🤝',
  nhac_dip: '📅', don_thu_hai: '🔁', gioi_thieu: '💌', nhac_han: '⏳', nhac_sinh_nhat: '🔔', them_ngay_sinh: '📝', dat_som_tet: '🎁' };
var crmZlDl = null;

function crmZlTrangThai(k) {
  if (k.sinh_nhat && k.sinh_nhat.nac === 'mo_phong') return crmTag('Mô phỏng, chưa gửi ai', 'lam');
  if (!+k.bat) return crmTag('Đang tắt', 'xam');
  if (+k.san_sang) return crmTag('Đang chạy', 'xanh');
  return crmTag(k.ly_do || 'Chưa chạy được', 'vang');
}
function crmZlSo(o, tt) { return +((o || {})[tt] || 0); }

/* Một dòng hạn mức Zalo. Máy chủ trả số Zalo báo, màn không tự tính. */
function crmZlHanMuc(q) {
  if (!q || !+q.ok) return crmChan('Chưa đọc được hạn mức gửi tin của Zalo' + (q && q.loi ? ': ' + h(q.loi) : '') + '. Tin vẫn gửi bình thường nếu Zalo cho phép.');
  var html = '<div class="card" data-crmzlhm="1" style="padding:6px 14px">' +
    '<div style="display:flex;justify-content:space-between;gap:10px;padding:9px 0;border-bottom:1px solid #f0f2f6;font-size:14.5px">' +
    '<span>Tin chăm sóc còn gửi được hôm nay</span><b>' + money(q.con_ngay) + ' / ' + money(q.ngay) + '</b></div>' +
    '<div style="display:flex;justify-content:space-between;gap:10px;padding:9px 0;font-size:14.5px">' +
    '<span>Tin khuyến mãi còn trong tháng</span><b>' + money(q.con_km_thang) + ' / ' + money(q.km_thang) + '</b></div></div>';
  if (!+q.km_thang) html += crmChan('Zalo chưa cấp hạn mức tin khuyến mãi cho OA. Hạn mức mỗi tháng bằng 1/6 số tin chăm sóc đã gửi hai tháng trước, ' +
    'nên cần bật kịch bản Cảm ơn khi khách nhận đơn trước. Các tin có ưu đãi sẽ để chờ, máy chưa phát voucher khi chưa có hạn mức.');
  return html;
}

/* v661 (anh Việt 15/11/2026: làm lại phần Tin Zalo, thêm chip, hiện mức giảm).
   Mỗi thẻ chia khối rõ: tên và công tắc, trạng thái, ưu đãi đang áp, số gửi
   hôm nay, rồi nút. Chữ từ 13, vùng bấm từ 44. */
function crmZlNhom(k) {
  if (!+k.bat) return 'tat';
  return +k.san_sang ? 'chay' : 'can';
}
function crmZlOSo(nhan, so, mau) {
  return '<div style="flex:1;min-width:0;background:#f8fafc;border-radius:10px;padding:8px 6px;text-align:center">' +
    '<b style="display:block;font-size:18px;font-weight:800;color:' + (so ? mau : '#98a2b3') + '">' + money(so) + '</b>' +
    '<div style="font-size:13px;color:#667085">' + nhan + '</div></div>';
}
/* Khối ưu đãi của một kịch bản: mức giảm đọc từ chương trình khuyến mãi (máy
   chủ trả sẵn), kèm nút mở đúng chương trình để sửa. */
function crmZlUuDai(k, sua) {
  if (!+k.km) return '';
  var khung = function (trong, vang) {
    return '<div data-crmzlud="' + h(k.ma) + '" style="border:1px solid ' + (vang ? '#fec84b' : '#a6f4c5') + ';background:' + (vang ? '#fffaeb' : '#f6fef9') +
      ';border-radius:12px;padding:10px 12px;margin:8px 0">' + trong + '</div>';
  };
  if (!+k.can_ctkm) return khung('<div style="font-size:13.5px;color:#344054;line-height:1.45">🎁 Tin này nhắc đúng mã khách đang giữ. Mức giảm theo chương trình của mã đó, hạn dùng theo mã.</div>');
  if (!k.ctkm || !k.ten_ctkm) return khung('<div style="font-size:14px;font-weight:700;color:#93370d">🎁 Chưa chọn chương trình phát voucher</div>' +
    '<div style="font-size:13px;color:#667085;margin-top:2px;line-height:1.45">Chưa có chương trình thì tin này chưa gửi được.</div>' +
    (sua ? '<button class="btn gh" data-crmzlcd="' + h(k.ma) + '" style="margin:8px 0 0;min-height:44px">Chọn chương trình</button>' : ''), true);
  return khung('<div style="font-size:13px;color:#667085">Ưu đãi trong tin</div>' +
    '<div style="font-size:16px;font-weight:800;color:#05603a;margin:2px 0;line-height:1.35">🎁 ' + h(k.muc_giam || 'Theo chương trình') + '</div>' +
    '<div style="font-size:13px;color:#344054;line-height:1.45">Chương trình: ' + h(k.ten_ctkm) + (k.han_ngay ? ' · voucher dùng trong ' + money(k.han_ngay) + ' ngày' : '') + '</div>' +
    (sua ? '<button class="btn gh" data-crmzlgiam="' + h(k.ctkm) + '" style="margin:8px 0 0;min-height:44px">✏️ Sửa mức giảm</button>' +
      '<div style="font-size:13px;color:#667085;margin-top:4px;line-height:1.4">Mở chương trình ở màn Khuyến mãi. Đổi mức giảm là đổi cho cả voucher đã gửi khách mà khách chưa dùng.</div>' : ''));
}
/* v1220 Nhắc sinh nhật: mốc đang áp, số mô phỏng, so với nhóm không nhắc, và nút Mô phỏng. Số do máy chủ đếm. */
function crmZlSinhNhat(k, sua) {
  var s = k.sinh_nhat; if (!s) return '';
  var chu = 'Nhắc trước sinh nhật (ngày): <b>' + h(s.moc) + '</b>';
  if (s.nac === 'mo_phong') chu += '<br>Mô phỏng 30 ngày: sẽ nhắc <b>' + money(s.mp_nhac) + '</b> tin, bỏ qua ' + money(s.mp_bo) + '. Xem từng khách và lý do ở nút Tin đã gửi.';
  if (s.nac !== 'tat' && s.n_nhan + s.n_dc) chu += '<br>Đặt bánh cho dịp sinh nhật: khách được nhắc <b>' + String(s.tl_nhan).replace('.', ',') + '%</b> (' + money(s.n_nhan) + ' khách), nhóm không nhắc ' + String(s.tl_dc).replace('.', ',') + '% (' + money(s.n_dc) + ' khách). ' +
    (+s.du ? 'Lãi tăng thêm ước tính <b>' + money(s.lai_them) + 'đ</b>, chưa trừ phí tin.' : 'Mỗi nhóm cần đủ 30 khách mới kết luận.');
  return '<div data-crmzlsn="1" style="font-size:13.5px;color:#344054;line-height:1.55;background:#f8fafc;border-radius:12px;padding:10px 12px;margin:8px 0">' + chu +
    (sua && !+k.bat ? '<button class="btn gh" data-crmzlmp="' + (s.nac === 'mo_phong' ? 0 : 1) + '" style="margin:8px 0 0;min-height:44px">' + (s.nac === 'mo_phong' ? 'Dừng mô phỏng' : '🧪 Mô phỏng, chưa gửi ai') + '</button>' : '') + '</div>';
}
function crmZlThe(k, sua) {
  var d = k.dem || {}, hn = d.hom_nay || {}, bm = d.ba_muoi || {};
  var mau = 'Mẫu Zalo ' + h(k.ma_mau || 'chưa gắn') + ': <b>' + h(k.mau_trang_thai) + '</b>' + (k.mau_gia ? ' · ' + money(+k.mau_gia) + 'đ một tin' : '');
  var nut = 'margin:0;flex:1 1 45%;min-height:44px;font-size:14px';
  return '<div class="card" data-crmzlthe="' + h(k.ma) + '" style="padding:14px;border-left:4px solid ' + ({ chay: '#12b76a', can: '#f79009', tat: '#d0d5dd' }[crmZlNhom(k)]) + '">' +
    '<div style="display:flex;align-items:center;gap:10px">' +
    '<span style="font-size:24px">' + (CRM_ZL_IC[k.ma] || '💬') + '</span>' +
    '<b style="flex:1;font-size:16px;line-height:1.35">' + h(k.ten) + '</b>' +
    (sua ? crmCongTac('data-crmzlbat="' + h(k.ma) + '"', +k.bat) : '') + '</div>' +
    '<div style="margin-top:8px">' + crmZlTrangThai(k) + (+k.km ? crmTag('Tin khuyến mãi, chỉ khách đã đồng ý', 'lam') : crmTag('Tin chăm sóc', 'lam')) + '</div>' +
    '<div style="font-size:13.5px;color:#475467;margin:2px 0 4px;line-height:1.5">' + h(k.giai_thich) + '</div>' +
    crmZlUuDai(k, sua) + crmZlSinhNhat(k, sua) +
    '<div data-crmzldem="' + h(k.ma) + '" style="display:flex;gap:8px;margin:8px 0 6px">' +
    crmZlOSo('Gửi hôm nay', crmZlSo(hn, 'Đã gửi'), '#05603a') + crmZlOSo('Đang chờ', crmZlSo(hn, 'Chờ gửi'), '#93370d') + crmZlOSo('Lỗi', crmZlSo(hn, 'Lỗi'), '#b42318') + '</div>' +
    '<div style="font-size:13px;color:#667085;line-height:1.5">30 ngày: gửi ' + money(crmZlSo(bm, 'Đã gửi')) + ' tin · phí khoảng ' + money(d.phi || 0) + 'đ</div>' +
    '<div style="font-size:13px;color:#667085;line-height:1.5">' + mau + '</div>' +
    (k.mau_trang_thai === 'Bị từ chối' && k.mau_ly_do ? '<div style="font-size:13px;color:#b42318;margin:2px 0 4px">Zalo ghi: ' + h(k.mau_ly_do) + '</div>' : '') +
    (k.ket_qua_luot ? '<div style="font-size:13px;color:#667085;line-height:1.5">Lượt gần nhất: ' + h(k.ket_qua_luot) + '</div>' : '') +
    '<div style="display:flex;gap:8px;flex-wrap:wrap;margin-top:10px">' +
    (sua ? '<button class="btn gh" data-crmzlcd="' + h(k.ma) + '" style="' + nut + '">⚙️ Cài đặt</button>' : '') +
    (sua ? '<button class="btn gh" data-crmzlthu="' + h(k.ma) + '" style="' + nut + '">📨 Gửi thử</button>' : '') +
    (qvGhi(crmCoLap()) ? '<button class="btn gh" data-crmzlkiem="' + h(k.ma) + '" style="' + nut + '">🔄 Kiểm lại mẫu</button>' : '') +
    '<button class="btn gh" data-crmzltin="' + h(k.ma) + '" style="' + nut + '">📋 Tin đã gửi</button></div></div>';
}

var crmZlLoc = '';
var CRM_ZL_LOC = [{ k: 'chay', ten: 'Đang chạy' }, { k: 'can', ten: 'Cần xử lý' }, { k: 'tat', ten: 'Đang tắt' }, { k: 'km', ten: 'Có ưu đãi' }];
function crmZlKhop(k, loc) { return locQua(loc, function (m) { return m === 'km' ? !!+k.km : crmZlNhom(k) === m; }); }

async function scrCrmZalo(dl) {
  if (qvChan('CRMZL', 'Khách hàng và Marketing')) return;
  var tieuDe = 'Tin Zalo tự động';
  if (!qvCo('CRMZL', coQuyenCrm())) return frame(tieuDe, crmTrong('🔒', 'Phân hệ Khách hàng chỉ mở cho Sales, quản lý cửa hàng và Marketing.'));
  if (!dl) {
    frame(tieuDe, '<div class="emp"><div class="e1">⏳</div><div>Đang đọc kịch bản và hạn mức Zalo...</div></div>');
    try { dl = await api('vagabond.zalo_kich_ban.ds_kich_ban', {}); }
    catch (e) { if (qvLoi(e, 'Marketing')) return; return frame(tieuDe, crmTrong('⚠️', h(errMsg(e)))); }
  }
  crmZlDl = dl;
  var sua = +dl.sua, tat = dl.ds || [];
  var dem = { tat_ca: tat.length };
  CRM_ZL_LOC.forEach(function (c) { dem[c.k] = tat.filter(function (k) { return crmZlKhop(k, c.k); }).length; });
  /* Chip đang chọn mà không còn kịch bản nào khớp (vừa bật, vừa tắt) thì về Tất cả. */
  if (crmZlLoc && !locTri(crmZlLoc).ds.some(function (k) { return dem[k]; })) crmZlLoc = '';
  var cc = { ma: 'crmZl', chang: { nhieu: 1, ds: CRM_ZL_LOC, dem: dem, chon: crmZlLoc, tatCa: 'Tất cả' } };
  var hien = tat.filter(function (k) { return crmZlKhop(k, crmZlLoc); });
  var html = '<div style="font-size:13px;color:#667085;margin:0 2px 10px;line-height:1.5">Hệ thống tự gửi tin Zalo cho khách theo mẫu đã được Zalo duyệt. ' +
    'Câu chữ nằm trong mẫu, hệ thống chỉ điền tên khách, mã hoá đơn, điểm, mã voucher. Mỗi tin tốn phí theo giá Zalo ghi trên từng kịch bản.</div>' +
    crmZlHanMuc(dl.han_muc) + dsCongCu(cc) +
    '<div style="font-size:13px;color:#667085;margin:8px 2px">Đang xem ' + hien.length + ' trên ' + tat.length + ' kịch bản.</div>' +
    hien.map(function (k) { return crmZlThe(k, sua); }).join('');
  if (!sua) html += crmChan('Chỉ Sales Manager và quản trị hệ thống được bật tắt, cài đặt và gửi thử.');
  var b = frame(tieuDe, html);
  dsCongCuNoi(b, cc, function (ho, v) { if (ho === 'chang') { crmZlLoc = v; scrCrmZalo(crmZlDl); } });
  b.onclick = async function (e) {
    var t;
    if ((t = e.target.closest('[data-crmzlbat]'))) return crmZlBat(t.getAttribute('data-crmzlbat'));
    if ((t = e.target.closest('[data-crmzlgiam]'))) return kmSheetCtkm(t.getAttribute('data-crmzlgiam'));
    if ((t = e.target.closest('[data-crmzlcd]'))) return crmZlSheetCaiDat(crmZlTim(t.getAttribute('data-crmzlcd')));
    if ((t = e.target.closest('[data-crmzlthu]'))) return crmZlSheetThu(crmZlTim(t.getAttribute('data-crmzlthu')));
    if ((t = e.target.closest('[data-crmzltin]'))) { var ma = t.getAttribute('data-crmzltin'); crmZlTinTt = ''; crmZlTinTim = ''; crmZlTinKy = ''; crmZlTinTu = ''; crmZlTinDen = ''; return go(function () { return scrCrmZaloTin(ma); }); }
    if ((t = e.target.closest('[data-crmzlmp]'))) {
      busy(true);
      try { var m = await api('vagabond.zalo_kich_ban.luu_kich_ban', { ma: 'nhac_sinh_nhat', dat: JSON.stringify({ mo_phong: t.getAttribute('data-crmzlmp') }) }); busy(false); toast(+t.getAttribute('data-crmzlmp') ? 'Đang mô phỏng, chưa gửi ai. Danh sách có sau vài phút, trong giờ gửi.' : 'Đã dừng mô phỏng.', 4000); return scrCrmZalo(m); }
      catch (er) { busy(false); return toast(errMsg(er), 5000); }
    }
    if ((t = e.target.closest('[data-crmzlkiem]'))) {
      busy(true);
      try { var d = await api('vagabond.zalo_kich_ban.kiem_mau_zalo', { ma: t.getAttribute('data-crmzlkiem') }); busy(false); toast('Đã hỏi lại Zalo.', 2200); return scrCrmZalo(d); }
      catch (er) { busy(false); return toast(errMsg(er), 5000); }
    }
  };
}
function crmZlTim(ma) { return ((crmZlDl || {}).ds || []).filter(function (k) { return k.ma === ma; })[0] || {}; }

async function crmZlBat(ma) {
  var k = crmZlTim(ma), bat = !+k.bat;
  if (bat) {
    /* v645: chữ hỏi theo loại kịch bản (mã có sẵn thì không phát mã mới). */
    /* v726: câu do máy chủ soạn theo đúng kịch bản (cau_bat_kich_ban); thiếu thì dùng câu cũ. */
    var cau = k.cau_bat ? k.cau_bat : k.kieu === 'co_san' ? 'Máy sẽ gửi mã cho khách đã đồng ý nhận tin Zalo, tối đa ' + money(k.tran_ngay) + ' tin mỗi ngày.'
      : +k.km ? 'Máy sẽ phát voucher và gửi tin cho khách đã đồng ý nhận tin Zalo, tối đa ' + money(k.tran_ngay) + ' tin mỗi ngày.'
      : 'Máy sẽ gửi tin cho mỗi đơn khách nhận từ bây giờ, tối đa ' + money(k.tran_ngay) + ' tin mỗi ngày.';
    if (!await hoiCo('Bật kịch bản', k.ten + '\n\n' + cau + (+k.san_sang || +k.mau_duyet ? '' : '\n\nMẫu tin chưa được Zalo duyệt: máy chờ tới khi duyệt mới gửi.'), 'Bật')) return;
  }
  busy(true);
  try { var d = await api('vagabond.zalo_kich_ban.luu_kich_ban', { ma: ma, dat: JSON.stringify({ bat: bat ? 1 : 0 }) }); busy(false); return scrCrmZalo(d); }
  catch (e) { busy(false); return toast(errMsg(e), 5000); }
}

function crmZlMuc(ten) {
  return '<div data-crmzlmuc="1" style="font-size:15px;font-weight:800;color:#101828;margin:18px 0 0;padding-top:12px;border-top:1px solid #eaecf0">' + ten + '</div>';
}
function crmZlO(id, nhan, giai, gt, kieu, them) {
  return '<div style="font-size:13px;color:#0B7C93;font-weight:700;margin:12px 0 4px">' + nhan + '</div>' +
    '<input class="tin" id="' + id + '" ' + (kieu === 'so' ? 'type="text" data-oso="1" inputmode="numeric"' : 'type="text"') + (them || '') + ' value="' + h(gt == null ? '' : gt) +
    '" style="font-size:15px;font-weight:500;text-align:left;padding:0 12px">' +
    '<div style="font-size:13px;color:#667085;margin-top:3px;line-height:1.4">' + giai + '</div>';
}

/* Nhãn chip chương trình tối đa 16 ký tự nhìn thấy (AGENTS.md 2b.18), cắt ở
   ranh giới từ và thêm dấu ba chấm; tên đầy đủ nằm trong title của chip
   (Codex PR #517 vòng 12: "Quà chào mừng thành viên" tràn chip). */
function crmZlChipGon(ten) {
  ten = String(ten || '').replace(/\s+/g, ' ').trim();
  if (ten.length <= 16) return ten;
  var cat = ten.slice(0, 15);
  var cach = cat.lastIndexOf(' ');
  if (cach >= 8) cat = cat.slice(0, cach);
  return cat.replace(/[\s,.;:-]+$/, '') + '\u2026';
}

function crmZlSheetCaiDat(k) {
  var ov = crmMoSheet('');
  var box = ov.querySelector('.shb');
  var ctkm = k.ctkm || '';
  function ve() {
    var html = '<div style="font-size:18px;font-weight:700;margin-bottom:4px">' + h(k.ten) + '</div>' +
      '<div style="font-size:13px;color:#667085;line-height:1.45">' + h(k.giai_thich || '') + '</div>' +
      crmZlMuc('Mẫu tin và lúc gửi') +
      crmZlO('crmZlMau', 'MÃ MẪU ZALO', 'Mã mẫu tin đã đăng ký với Zalo. Đổi mã thì máy hỏi lại Zalo mẫu mới đã duyệt chưa.', k.ma_mau, 'chu', ' data-khong-ngan="mã mẫu tin" inputmode="numeric"');
    /* v645: chữ ô số ngày do máy chủ trả theo từng kịch bản, màn không đoán theo mã. */
    if (k.sinh_nhat) html += crmZlO('crmZlMoc', 'CÁC MỐC NHẮC (SỐ NGÀY TRƯỚC SINH NHẬT)', 'Cách nhau bằng dấu phẩy, ví dụ 14, 7, 3, 0. Số 0 là đúng ngày sinh nhật. Khách đã đặt bánh thì các mốc sau tự dừng.', k.sinh_nhat.moc, 'chu', ' data-khong-ngan="danh sách số ngày" inputmode="text"');
    else if (k.nhan_ngay) html += crmZlO('crmZlNgay', h(k.nhan_ngay), h(k.goi_y_ngay || ''), k.so_ngay, 'so');
    if (k.nhan_nhac) html += crmZlO('crmZlNhac', h(k.nhan_nhac), 'Một khách nhận tối đa một tin này trong bấy nhiêu ngày.', k.nhac_lai_ngay, 'so');
    if (+k.do_hieu_qua) html += crmZlO('crmZlDc', 'NHÓM ĐỐI CHỨNG (%)', 'Phần trăm khách giữ lại không gửi, để báo cáo thứ Hai so được tin này có làm khách quay lại không. Để 0 là gửi tất cả, tối đa 50.', k.doi_chung, 'so');
    if (k.kieu === 'co_san' && String(k.ma).indexOf('den_bu') !== 0) html += '<div style="font-size:13px;color:#667085;margin:12px 0 0;line-height:1.45">Tin này nhắc đúng mã khách đang giữ, ưu đãi và hạn lấy từ chính mã đó, không phát mã mới.</div>';
    if (+k.km && !(k.kieu === 'co_san' && String(k.ma).indexOf('den_bu') !== 0)) {
      var ds = (crmZlDl && crmZlDl.ctkm) || [];
      var chon = ds.filter(function (c) { return c.name === ctkm; })[0];
      /* AGENTS.md 2b.2: hơn 8 lựa chọn thì thẻ chọn mở tấm có ô tìm, không đổ chip (Codex PR #517). */
      html += crmZlMuc('Ưu đãi trong tin') +
        '<div style="font-size:13px;color:#0B7C93;font-weight:700;margin:12px 0 4px">CHƯƠNG TRÌNH PHÁT VOUCHER</div>' +
        (!ds.length ? '<div style="font-size:13px;color:#b42318">Chưa có chương trình nào đang bật và để cách phát mã là Mã dùng một lần. Tạo ở màn Khuyến mãi trước.</div>'
          : ds.length > 8 ? '<div data-crmzlkmchon="1" style="display:flex;align-items:center;gap:10px;border:1px solid #d0d5dd;border-radius:12px;padding:10px 12px;min-height:48px;cursor:pointer;background:#fff">' +
              '<span style="font-size:20px">&#127873;</span><span style="flex:1;min-width:0"><b style="font-size:15px">' + h(chon ? (chon.ten || chon.name) : 'Chọn chương trình') + '</b>' +
              '<div style="font-size:12.5px;color:#667085;margin-top:2px">' + h(chon ? (chon.phu || '') : 'Chạm để tìm trong ' + ds.length + ' chương trình') + '</div></span><span style="color:#98a2b3;font-size:20px">&#8250;</span></div>'
          : kmHangChip(ds.map(function (c) { return posChipNut('data-crmzlkm="' + h(c.name) + '" title="' + h(c.ten || c.name) + '"', h(crmZlChipGon(c.ten || c.name)), c.name === ctkm); }).join(''))) +
        (ctkm && !chon ? '<div style="font-size:13px;color:#b42318;margin-top:4px">Chương trình đã chọn trước đây đã hết hạn hoặc đã tắt, chọn lại chương trình khác.</div>' : '') +
        (chon && chon.doi_tuong ? '<div data-crmzldt="1" style="font-size:13px;color:#b54708;margin-top:4px">' + h(chon.doi_tuong) + ', không phát mã cho họ.</div>' : '') +
        (chon ? '<div data-crmzlmg="1" style="border:1px solid #a6f4c5;background:#f6fef9;border-radius:12px;padding:10px 12px;margin-top:8px">' +
          '<div style="font-size:13px;color:#667085">Mức giảm đang áp</div>' +
          '<div style="font-size:16px;font-weight:800;color:#05603a;margin:2px 0;line-height:1.35">' + h(chon.muc_giam || 'Theo chương trình') + '</div>' +
          '<button class="btn gh" data-crmzlgiam="' + h(chon.name) + '" style="margin:6px 0 0;min-height:44px">✏️ Sửa mức giảm</button>' +
          '<div style="font-size:13px;color:#667085;margin-top:4px;line-height:1.4">Mở chương trình ở màn Khuyến mãi. Các ô chưa lưu trên tấm này sẽ bỏ. Đổi mức giảm là đổi cho cả voucher đã gửi khách mà khách chưa dùng.</div></div>' : '') +
        '<div style="font-size:13px;color:#667085;margin-top:6px;line-height:1.4">Mỗi khách nhận một mã riêng dùng một lần của chương trình này, dùng được ở quầy và trên web.</div>' +
        crmZlO('crmZlHan', 'VOUCHER DÙNG ĐƯỢC (NGÀY)', String(k.ma).indexOf('den_bu') === 0 ? 'Tính từ ngày quản lý cấp mã.' : 'Tính từ ngày gửi tin.', k.han_ngay, 'so') +
        crmZlO('crmZlTenUd', 'TÊN ƯU ĐÃI TRÊN TIN (TỐI ĐA 30 CHỮ)', 'Để trống thì hệ thống tự viết từ chương trình, ví dụ Giảm 10%. Chữ này chỉ là tên hiện trên tin, không đổi mức giảm.', k.ten_uu_dai, 'chu', ' maxlength="30"') +
        crmZlO('crmZlDk', 'ĐIỀU KIỆN TRÊN TIN (TỐI ĐA 30 CHỮ)', 'Để trống thì máy tự viết, ví dụ Hoá đơn từ 300.000đ.', k.dieu_kien, 'chu', ' maxlength="30"');
    }
    html += crmZlMuc('Giới hạn gửi') + crmZlO('crmZlTran', 'TRẦN SỐ TIN MỖI NGÀY', 'Gửi đủ số này thì dừng tới hôm sau. Để 0 là không gửi tin nào.', k.tran_ngay, 'so') +
      '<div style="display:flex;gap:8px"><div style="flex:1">' + crmZlO('crmZlTu', 'GỬI TỪ (GIỜ)', 'Sớm nhất 6 giờ.', k.gio_tu, 'so') + '</div>' +
      '<div style="flex:1">' + crmZlO('crmZlDen', 'ĐẾN TRƯỚC (GIỜ)', 'Muộn nhất 20 giờ, không gửi khi khách đi ngủ.', k.gio_den, 'so') + '</div></div>' +
      '<button class="btn" data-crmzlluu="1" style="margin-top:14px">Lưu cài đặt</button>';
    box.innerHTML = html;
  }
  ve();
  box.onclick = async function (e) {
    var c = e.target.closest('[data-crmzlkm]');
    if (c) { var giu = docO(); ctkm = c.getAttribute('data-crmzlkm'); ve(); datO(giu); return; }
    if (e.target.closest('[data-crmzlkmchon]')) {
      var giu2 = docO();
      var ds2 = ((crmZlDl && crmZlDl.ctkm) || []).map(function (x) { return { value: x.name, label: x.ten || x.name, phu: x.phu || '', icon: '&#127873;' }; });
      sheet('Chọn chương trình phát voucher', ds2, ctkm, function (it) { ctkm = it.value; ve(); datO(giu2); }, true);
      return;
    }
    var g = e.target.closest('[data-crmzlgiam]');
    if (g) { ov.remove(); return kmSheetCtkm(g.getAttribute('data-crmzlgiam')); }
    if (!e.target.closest('[data-crmzlluu]')) return;
    var dat = docO();
    busy(true);
    try { var d = await api('vagabond.zalo_kich_ban.luu_kich_ban', { ma: k.ma, dat: JSON.stringify(dat) }); busy(false); ov.remove(); toast('Đã lưu.', 2000); return scrCrmZalo(d); }
    catch (er) { busy(false); return toast(errMsg(er), 5000); }
  };
  function gtO(id) { var o = box.querySelector('#' + id); return o ? o.value : undefined; }
  function docO() {
    var dat = { ma_mau: gtO('crmZlMau'), tran_ngay: gtO('crmZlTran'), gio_tu: gtO('crmZlTu'), gio_den: gtO('crmZlDen') };
    if (gtO('crmZlMoc') !== undefined) dat.cac_moc = gtO('crmZlMoc');
    if (gtO('crmZlNgay') !== undefined) dat.so_ngay = gtO('crmZlNgay');
    if (gtO('crmZlNhac') !== undefined) dat.nhac_lai_ngay = gtO('crmZlNhac');
    if (gtO('crmZlDc') !== undefined) dat.doi_chung = gtO('crmZlDc');
    if (gtO('crmZlHan') !== undefined) { dat.ctkm = ctkm; dat.han_ngay = gtO('crmZlHan'); dat.ten_uu_dai = gtO('crmZlTenUd'); dat.dieu_kien = gtO('crmZlDk'); }
    return dat;
  }
  function datO(dat) {
    var map = { ma_mau: 'crmZlMau', tran_ngay: 'crmZlTran', gio_tu: 'crmZlTu', gio_den: 'crmZlDen', so_ngay: 'crmZlNgay', cac_moc: 'crmZlMoc', nhac_lai_ngay: 'crmZlNhac',
      han_ngay: 'crmZlHan', ten_uu_dai: 'crmZlTenUd', dieu_kien: 'crmZlDk', doi_chung: 'crmZlDc' };
    Object.keys(map).forEach(function (f) { var o = box.querySelector('#' + map[f]); if (o && dat[f] !== undefined) o.value = dat[f]; });
  }
}

function crmZlSheetThu(k) {
  var ov = crmMoSheet('<div style="font-size:18px;font-weight:700;margin-bottom:4px">Gửi thử: ' + h(k.ten) + '</div>' +
    '<div style="font-size:13px;color:#667085;line-height:1.45">Gửi MỘT tin với dữ liệu mẫu vào số bạn nhập. Mã voucher trong tin thử là mã giả, không dùng được. ' +
    'Tin thử tốn phí như tin thật.' + (+k.mau_duyet ? '' : ' <b style="color:#b42318">Mẫu chưa được Zalo duyệt nên chưa gửi thử được.</b>') + '</div>' +
    crmZlO('crmZlSdt', 'SỐ ĐIỆN THOẠI NHẬN TIN THỬ', 'Số di động 10 số có dùng Zalo.', '', 'chu', ' inputmode="tel"') +
    '<button class="btn" data-crmzlgui="1" style="margin-top:14px"' + (+k.mau_duyet ? '' : ' disabled') + '>Gửi tin thử</button>');
  ov.querySelector('[data-crmzlgui]').onclick = async function () {
    busy(true);
    try {
      var r = await api('vagabond.zalo_kich_ban.gui_thu', { ma: k.ma, sdt: ov.querySelector('#crmZlSdt').value });
      busy(false);
      if (+r.ok) { ov.remove(); return toast('Đã gửi tin thử tới ' + r.sdt + '. Mở Zalo để xem.', 3500); }
      return baoTin('Zalo chưa gửi được: ' + (r.loi || ''), 'Gửi thử chưa được');
    } catch (e) { busy(false); return toast(errMsg(e), 5000); }
  };
}

var crmZlTinDong = [], crmZlTinCon = 0, crmZlTinTt = '', crmZlTinTim = '', crmZlTinKy = '', crmZlTinTu = '', crmZlTinDen = '', crmZlTinDem = null;
async function scrCrmZaloTin(ma, them) {
  var k = crmZlTim(ma);
  var tieuDe = 'Tin đã gửi: ' + (k.ten || '');
  var bat = them === true ? crmZlTinDong.length : 0;
  if (bat) busy(true); else frame(tieuDe, '<div class="emp"><div class="e1">⏳</div><div>Đang đọc sổ tin...</div></div>');
  var d;
  try { d = await api('vagabond.zalo_kich_ban.ds_tin', { ma: ma, trang_thai: crmZlTinTt, bat_dau: bat, tim: crmZlTinTim, ky: crmZlTinKy, tu: crmZlTinTu, den: crmZlTinDen }); }
  catch (e) { if (qvLoi(e, 'Marketing')) return; if (bat) { busy(false); return toast(errMsg(e), 5000); } return frame(tieuDe, crmTrong('⚠️', h(errMsg(e)))); }
  if (bat) busy(false);
  crmZlTinDong = bat ? crmZlTinDong.concat(d.ds || []) : (d.ds || []);
  crmZlTinCon = +d.con_nua ? 1 : 0;
  if (!bat) crmZlTinDem = d.dem || null;
  var cc = { ma: 'crmZlTin', chang: { nhieu: 1, ds: ['Đã gửi', 'Chờ gửi', 'Lỗi', 'Bỏ qua', 'Mô phỏng'].map(function (t) { return { k: t, ten: t }; }), dem: crmZlTinDem, chon: crmZlTinTt, tatCa: 'Tất cả' },
    /* Codex PR #517 vòng 6: chip khoảng ngày dùng chung, lọc ở máy chủ; số đếm trạng thái theo phạm vi lọc (AGENTS.md mục 3). */
    ky: { chon: crmZlTinKy, tu: crmZlTinTu, den: crmZlTinDen },
    /* Codex PR #517 vòng 2: tìm ở máy chủ, ra cả dòng chưa tải (AGENTS.md 2b.5). */
    tim: { goiY: 'Tìm tên khách, số điện thoại, hoá đơn, voucher', gt: crmZlTinTim, quet: true } };
  var mauTt = { 'Đã gửi': 'xanh', 'Chờ gửi': 'vang', 'Lỗi': 'do', 'Bỏ qua': 'xam', 'Mô phỏng': 'lam' };
  var html = dsCongCu(cc) + (crmZlTinDong.length ? '<div class="card">' + crmZlTinDong.map(function (r) {
    return '<div data-crmzltinkh="' + h(r.khach) + '" style="padding:12px 14px;border-bottom:1px solid #f0f2f6;cursor:pointer">' +
      '<div style="display:flex;justify-content:space-between;gap:8px"><b style="font-size:14.5px">' + h(r.ten_khach) + '</b>' + crmTag(r.trang_thai, mauTt[r.trang_thai]) + '</div>' +
      '<div style="font-size:12.5px;color:#8a8f9c">' + h([r.sdt, r.hoa_don, r.voucher ? 'voucher ' + r.voucher : ''].filter(Boolean).join(' · ')) + ' · ' + crmGioNgay(r.luc) + '</div>' +
      (r.loi ? '<div style="font-size:12.5px;color:' + (r.trang_thai === 'Lỗi' ? '#b42318' : '#667085') + ';margin-top:2px">' + h(r.loi) + '</div>' : '') + '</div>';
  }).join('') + '</div>' : crmTrong('📭', crmZlTinTim ? 'Không thấy tin nào khớp "' + h(crmZlTinTim) + '".' : 'Chưa có tin nào' + (crmZlTinTt ? ' ở trạng thái này.' : '. Bật kịch bản rồi tin đầu tiên hiện ở đây.')));
  if (crmZlTinCon) html += '<button class="btn gh" data-crmzltinthem="1" style="margin:0">Xem thêm tin cũ hơn</button>';
  var b = frame(tieuDe, html);
  dsCongCuNoi(b, cc, function (ho, v) {
    if (ho === 'chang') { crmZlTinTt = v; scrCrmZaloTin(ma); }
    if (ho === 'tim') { crmZlTinTim = v; scrCrmZaloTin(ma); }
    if (ho === 'ky') { crmZlTinKy = v; scrCrmZaloTin(ma); }
    if (ho === 'tu') { crmZlTinTu = v; scrCrmZaloTin(ma); }
    if (ho === 'den') { crmZlTinDen = v; scrCrmZaloTin(ma); }
  });
  b.onclick = function (e) {
    if (e.target.closest('[data-crmzltinthem]')) return scrCrmZaloTin(ma, true);
    var kh = e.target.closest('[data-crmzltinkh]');
    if (kh) { var r = crmZlTinDong.filter(function (x) { return x.khach === kh.getAttribute('data-crmzltinkh'); })[0] || {}; return crmMoHoSo(r.khach, r.ten_khach, {ham:'vagabond.crm.ho_so_tin',tham:{dong:r.name}}); }
  };
}

/* ==================== v818 Hôm nay: cơ hội bán hàng máy tự tìm (#760 M01, M02) ====================
   Anh Việt chọn 14/12/2026: phần nền + M01 (chỉ dữ liệu sẵn có) + màn Hôm nay, chỉ mô phỏng.
   Máy chủ (co_hoi.py) quét 15 phút: chat khách im sau khi đã tới Lên đơn, Thanh toán; form khách
   mở rồi hết hạn; đơn web bị từ chối. Khách mua ở bất kỳ kênh nào thì cơ hội tự đóng. Màn này
   chỉ đọc số máy chủ gửi xuống, không tự tính; Cần xử lý hiện trước, phần máy đã tự đóng bấm
   chip mới xem. Máy KHÔNG gửi gì cho khách: cột "Máy sẽ làm gì" ghi rõ "Mô phỏng, chưa gửi". */
var HN = { tt: 'Mở', nguon: '', khoang: '7_ngay', tim: '' }, hnKq = null;
var HN_TT = [['Mở', 'Cần xử lý'], ['Đã tự đóng', 'Tự đóng'], ['Đã xử lý', 'Đã xử lý'], ['Bỏ qua', 'Bỏ qua']];
var HN_KHOANG = [['hom_nay', 'Hôm nay'], ['7_ngay', '7 ngày'], ['30_ngay', '30 ngày']];
var HN_KQ = [{ k: 'Đã chốt đơn', nhan: 'Đã chốt đơn', mo_ta: 'Khách đặt lại sau khi Sales liên hệ.' },
  { k: 'Khách chưa mua', nhan: 'Khách chưa mua', mo_ta: 'Đã liên hệ, khách hẹn sau hoặc không mua nữa.' },
  { k: 'Không liên hệ được', nhan: 'Không liên hệ được', mo_ta: 'Gọi, nhắn không ai trả lời.' }];
var HN_BQ = [{ k: 'Không phải khách mua', nhan: 'Không phải khách mua', mo_ta: 'Đối tác, người hỏi giá giúp, tin rác.' },
  { k: 'Đã xử lý ở kênh khác', nhan: 'Đã xử lý ở kênh khác', mo_ta: 'Khách đã chốt qua kênh máy chưa thấy.' },
  { k: 'Khách đang khiếu nại', nhan: 'Khách đang khiếu nại', mo_ta: 'Không nhắc mua, chuyển quản lý xử lý khiếu nại.' },
  { k: 'Trùng việc khác', nhan: 'Trùng việc khác', mo_ta: 'Một khách có hai cơ hội cùng lúc.' }];
/* THUẦN: chữ giá trị ước tính; không có số thì nói rõ, không hiện 0. */
function hnGiaTri(r) { return r.gia_tri_uoc_tinh == null ? 'Chưa ước tính được' : 'Ước tính ' + money(r.gia_tri_uoc_tinh) + 'đ'; }
/* THUẦN: giờ phút ngày tháng từ 'YYYY-MM-DD HH:MM:SS'. */
function hnLuc(s) { var m = String(s || '').match(/^(\d{4})-(\d{2})-(\d{2})[ T](\d{2}):(\d{2})/); return m ? m[4] + ':' + m[5] + ' ' + m[3] + '/' + m[2] : ''; }
/* THUẦN: tên kênh viết hoa như trên app (mã kênh lưu chữ thường). */
var HN_KENH = { zalo: 'Zalo', zalo_cn: 'Zalo cá nhân', zalo_rieng: 'Zalo riêng', facebook: 'Facebook', instagram: 'Instagram', facebook_so: 'Facebook Sonneto', instagram_so: 'Instagram Sonneto', whatsapp: 'WhatsApp' };
function hnNguon(r) { return r.nguon + (r.kenh ? ' ' + (HN_KENH[r.kenh] || r.kenh) : ''); }
/* THUẦN: đếm theo chữ từ máy chủ [{t, so}]. */
function hnSo(ds, t) { var x = (ds || []).filter(function (y) { return y.t === t; })[0]; return x ? x.so : 0; }
async function scrHomNay() {
  if (qvChan('HOMNAY', 'Khách hàng và Marketing')) return;
  frame('Hôm nay', ccCho('Đang đọc cơ hội bán hàng...'));
  try { hnKq = await api('vagabond.co_hoi.hom_nay', { tt: HN.tt, nguon: HN.nguon, khoang: HN.khoang, tim: HN.tim }); }
  catch (e) { if (qvLoi(e, 'Marketing')) return; var k0 = frame('Hôm nay', ccLoi(errMsg(e), 'data-hnthu="1"')); k0.onclick = function (ev) { if (ev.target.closest('[data-hnthu]')) go(scrHomNay, true); }; return; }
  hnVe();
}
function hnDsHtml() {
  var kq = hnKq || {}, ds = kq.dong || [];
  if (!ds.length) {
    var tat = (kq.quy_tac || []).every(function (q) { return q.che_do === 'Tắt'; });
    return '<div class="emp"><div class="e1">' + (HN.tt === 'Mở' ? '✅' : '🔎') + '</div><div class="e2">' +
      (HN.tt === 'Mở' ? 'Không có cơ hội nào cần xử lý.' : 'Không có cơ hội nào khớp bộ lọc.') + '</div><div class="e3">' +
      (tat ? 'Mọi quy tắc đang Tắt nên máy chưa tìm. Giám đốc bật Mô phỏng ở phần Quy tắc bên dưới.' : 'Máy quét 15 phút một lần. Bấm chip khác hoặc chọn 30 ngày để xem thêm.') + '</div></div>';
  }
  return '<div class="card" style="padding:4px 16px">' + ds.map(function (r, i) {
    return '<div role="button" tabindex="0" data-phim="1" data-hnmo="' + h(r.name) + '" style="display:flex;flex-direction:row;align-items:center;gap:10px;min-height:64px;padding:10px 0;cursor:pointer;' + (i ? 'border-top:1px solid #f2f4f7;' : '') + '">' +
      '<div style="flex:1;min-width:0"><div style="font-size:15px;font-weight:700;color:var(--ui-ink,#101828)">' + h(r.ten_khach || 'Khách chưa rõ tên') + '</div>' +
      '<div style="font-size:13px;color:var(--ui-text-2,#475467)">' + h(hnNguon(r) + ' · Lý do: ' + r.ly_do_chu + ' · Tin cậy: ' + (r.muc_tin_cay || '')) + '</div>' +
      '<div style="font-size:13px;color:var(--ui-text-2,#475467)">' + h(hnGiaTri(r) + ' · ' + hnLuc(r.su_kien_luc)) + '</div>' +
      (r.trang_thai === 'Mở' ? '<div style="font-size:13px;color:' + (/^Bỏ qua/.test(r.hanh_dong || '') ? '#93370d' : '#175cd3') + '">' + h(r.hanh_dong || '') + '</div>'
        : '<div style="font-size:13px;color:' + (r.mau === 'g' ? '#067647' : '#475467') + ';font-weight:700">' + h(r.ket_qua || '') + '</div>') + '</div>' +
      ccChip(r.chu_tt, r.mau) + '<span aria-hidden="true" style="color:#475467;flex:none">›</span></div>';
  }).join('') + (kq.con_nua ? '<div style="font-size:13px;color:#475467;padding:10px 0;border-top:1px solid #f2f4f7">' + h('Còn ' + kq.con_nua + ' cơ hội nữa. Gõ tên khách để tìm.') + '</div>' : '') + '</div>';
}
function hnQuyTacHtml(kq) {
  var doi = !!kq.duoc_doi;
  return '<div style="font-size:15px;font-weight:700;color:var(--ui-ink,#101828);margin:18px 4px 8px">Quy tắc</div><div class="card" style="padding:12px 16px;display:flex;flex-direction:column;gap:6px">' +
    '<div style="font-size:13px;color:var(--ui-text-2,#475467);line-height:1.5">' + h('Mô phỏng: máy tìm và ghi sẽ làm gì, KHÔNG gửi gì cho khách. Tự chạy chưa mở. Khách im ' + kq.gio_im + ' giờ mới tính, mỗi khách tối đa ' + kq.tran + ' lần liên hệ trong 7 ngày.') + (doi ? '' : h(' Chỉ giám đốc đổi được chế độ.')) + '</div>' +
    (kq.quy_tac || []).map(function (q) {
      return '<div style="border-top:1px solid #f2f4f7;padding:8px 0;display:flex;flex-direction:column;gap:6px">' +
        '<div style="font-size:14px;font-weight:700;color:var(--ui-ink,#101828)">' + h(q.ten) + '</div>' +
        '<div style="font-size:13px;color:var(--ui-text-2,#475467)">' + h(q.mo_ta) + '</div>' +
        (doi ? ccHang(['Tắt', 'Mô phỏng'].map(function (c) { return ccNutChip('data-hncd="' + h(q.ma) + '|' + h(c) + '"', c, null, q.che_do === c, c === 'Tắt' ? '#475467' : '#175cd3'); }).join(''))
          : ccChip(q.che_do, q.che_do === 'Tắt' ? 'x' : 'b')) + '</div>';
    }).join('') +
    (doi ? ccCongTac('data-hndk="1"', kq.dung_khan, 'Dừng khẩn', 'Bật thì máy ngừng tìm cơ hội ngay, mọi quy tắc giữ nguyên chế độ.') : '') + '</div>';
}
function hnVe() {
  var kq = hnKq || {}, tk = kq.tong_ket || {}, lq = kq.lan_quet || {};
  var c1 = HN_TT.map(function (x) { return ccNutChip('data-hntt="' + h(x[0]) + '"', x[1], hnSo(kq.dem_tt, x[0]), HN.tt === x[0], x[0] === 'Mở' ? '#b42318' : '#0d9488'); }).join('') +
    ccNutChip('data-hntt=""', 'Tất cả', tk.tong || 0, !HN.tt);
  var c2 = ccNutChip('data-hnng=""', 'Mọi nguồn', null, !HN.nguon, '#4338ca') + (kq.dem_nguon || []).map(function (x) {
    return ccNutChip('data-hnng="' + h(x.t) + '"', x.t, x.so, HN.nguon === x.t, '#4338ca');
  }).join('');
  var c3 = HN_KHOANG.map(function (x) { return ccNutChip('data-hnkg="' + x[0] + '"', x[1], null, HN.khoang === x[0], '#075985'); }).join('');
  var bao = '';
  if (+kq.dung_khan) bao += '<div style="font-size:14px;font-weight:700;color:#b42318;line-height:1.5">Đang dừng khẩn: máy không tìm cơ hội mới, không tự đóng cơ hội cũ.</div>';
  else if (kq.quet_tre) bao += '<div style="font-size:14px;font-weight:700;color:#93370d;line-height:1.5">' + h(lq.luc ? 'Lượt quét cuối lúc ' + hnLuc(lq.luc) + ', quá 45 phút. Báo quản trị kiểm lịch chạy của máy chủ.' : 'Máy chưa quét lần nào. Báo quản trị kiểm lịch chạy của máy chủ.') + '</div>';
  var dau = '<div class="card" style="padding:12px;display:flex;flex-direction:column;gap:9px">' + bao +
    '<div style="font-size:14px;color:var(--ui-ink,#101828);line-height:1.5">' + h('Khách đã muốn mua mà chưa xong. ' + (tk.tong ? tk.tong + ' cơ hội trong khoảng đã chọn: máy tự đóng ' + tk.tu_dong + ', nhân viên xử lý ' + tk.nhan_vien + ', khách đã mua ' + tk.da_mua + '.' : 'Chưa có cơ hội nào trong khoảng đã chọn.')) + '</div>' +
    ((tk.tong || 0) > 4 || HN.tim ? '<input class="nt" id="hnTim" type="search" placeholder="Tìm tên khách, số điện thoại" value="' + h(HN.tim) + '" style="height:46px;text-align:left;font-size:15px;font-weight:400;padding:0 14px">' : '') +
    locGon([
      { ten: 'Trạng thái', tap: HN.tt, html: ccHang(c1) },
      { ten: 'Nguồn', tap: HN.nguon, html: ccHang(c2) },
      { ten: 'Khoảng ngày', ngay: 1, html: ccHang(c3) }]) + '</div>';
  var k = frame('Hôm nay', dau + '<div id="hnDs">' + hnDsHtml() + '</div>' + hnQuyTacHtml(kq) + '<div style="height:20px"></div>');
  var o = k.querySelector('#hnTim'), hen = null;
  if (o) o.onkeydown = function (ev) { if (ev.key === 'Enter') { HN.tim = o.value.trim(); scrHomNay(); } };
  if (o) o.oninput = function () { clearTimeout(hen); HN.tim = o.value.trim(); hen = setTimeout(scrHomNay, 600); };
  ccGanBam(k, function (e) {
    var t;
    if ((t = e.target.closest('[data-hntt]'))) { HN.tt = t.getAttribute('data-hntt'); return scrHomNay(); }
    if ((t = e.target.closest('[data-hnng]'))) { HN.nguon = t.getAttribute('data-hnng'); return scrHomNay(); }
    if ((t = e.target.closest('[data-hnkg]'))) { HN.khoang = t.getAttribute('data-hnkg'); return scrHomNay(); }
    if ((t = e.target.closest('[data-hncd]'))) { var p = t.getAttribute('data-hncd').split('|'); return hnDoiCheDo(p[0], p[1]); }
    if (e.target.closest('[data-hndk]')) return hnDungKhan(!+kq.dung_khan);
    if ((t = e.target.closest('[data-hnmo]'))) {
      var ma = t.getAttribute('data-hnmo'), r = (kq.dong || []).filter(function (x) { return x.name === ma; })[0];
      if (r) hnChiTiet(r);
    }
  });
}
async function hnDoiCheDo(qt, cd) {
  try { await api('vagabond.co_hoi.dat_che_do', { quy_tac: qt, che_do: cd }); toast(cd === 'Tắt' ? 'Đã tắt quy tắc.' : 'Đã bật mô phỏng. Máy quét ở lượt 15 phút tới, chỉ xét chuyện từ lúc bật.', 4000); }
  catch (e) { toast(errMsg(e), 5000); }
  scrHomNay();
}
async function hnDungKhan(bat) {
  var v = await hoiChon(bat ? 'Bật dừng khẩn?' : 'Tắt dừng khẩn?', bat ? 'Máy ngừng tìm cơ hội ngay ở lượt quét tới. Cơ hội đang mở giữ nguyên.' : 'Máy quét lại theo chế độ từng quy tắc.',
    [{ k: 'co', nhan: bat ? 'Bật dừng khẩn' : 'Tắt dừng khẩn' }]);
  if (v !== 'co') return;
  try { await api('vagabond.co_hoi.dung_khan', { bat: bat ? 1 : 0 }); } catch (e) { toast(errMsg(e), 5000); }
  scrHomNay();
}
function hnChiTiet(r) {
  var kq = hnKq || {}, mo = r.trang_thai === 'Mở';
  var dong = function (nhan, gt) { return gt ? '<div style="display:flex;gap:10px;padding:8px 0;border-top:1px solid #f2f4f7;font-size:14px"><div style="flex:0 0 112px;color:#475467">' + h(nhan) + '</div><div style="flex:1;min-width:0;color:#101828">' + h(gt) + '</div></div>' : ''; };
  var than = '<div style="margin-bottom:6px">' + ccChip(r.chu_tt, r.mau) + '</div>' +
    dong('Nguồn', hnNguon(r)) + dong('Lúc xảy ra', hnLuc(r.su_kien_luc)) + dong('Lý do', r.ly_do_chu) +
    dong('Tin cậy', r.muc_tin_cay) + dong('Giá trị', hnGiaTri(r) + (r.nguon_gia_tri ? ' (' + r.nguon_gia_tri + ')' : '')) +
    dong(mo ? 'Máy sẽ làm gì' : 'Kết quả', mo ? r.hanh_dong : r.ket_qua) + dong('Chế độ', r.che_do) +
    (r.dong_luc ? dong('Đóng lúc', hnLuc(r.dong_luc)) : '');
  var nut = (r.hoi_thoai ? '<button type="button" class="btn gh" data-hnht="1" style="flex:1;margin:0;min-height:44px">Mở chat</button>' : '') +
    (mo && kq.duoc_lam ? '<button type="button" class="btn gh" data-hnbq="1" style="flex:1;margin:0;min-height:44px">Bỏ qua</button>' +
      '<button type="button" class="btn" data-hnxl="1" style="flex:1;margin:0;min-height:44px">Đã xử lý</button>' : '');
  var s = hopKhung(r.ten_khach || 'Cơ hội', than, nut);
  s.box.onclick = async function (e) {
    if (e.target.closest('.x')) return s.dong();
    if (e.target.closest('[data-hnht]')) { s.dong(); return go(function () { return scrHoiThoai(r.hoi_thoai); }); }
    var xl = e.target.closest('[data-hnxl]'), bq = e.target.closest('[data-hnbq]');
    if (!xl && !bq) return;
    var v = xl ? await hoiChon('Kết quả xử lý', 'Chọn đúng điều đã xảy ra để đo hiệu quả.', HN_KQ) : await hoiChon('Vì sao bỏ qua?', 'Chọn một lý do.', HN_BQ);
    if (!v) return;
    try {
      var tl = await api(xl ? 'vagabond.co_hoi.xu_ly' : 'vagabond.co_hoi.bo_qua', xl ? { ten: r.name, ket_qua: v } : { ten: r.name, ly_do: v });
      if (tl && !+tl.ok) toast(tl.bao || 'Cơ hội đã đóng trước đó.', 4000);
    } catch (e2) { toast(errMsg(e2), 5000); return; }
    s.dong(); scrHomNay();
  };
  s.ov.onclick = function (e) { if (e.target === s.ov) s.dong(); };
}

/* ===== v822 Hôm nay của giám đốc (anh Việt chọn phương án B "Việc của anh trước", 15/12/2026).
   Máy chủ: vagabond.hom_nay_gd.tong_hop (chỉ đọc), vagabond.chi_phi_ai.luu_tran (đặt trần chi AI).
   Đợt 1: Anh cần quyết, Bộ phận, Chi phí AI. Đợt 2 (#793): Sức khoẻ hệ thống. Gợi ý việc và lời họp để sau. ===== */
var hngdKq = null;
var HNGD_ICON = { sales: 'store', bep: 'croissant', marketing: 'megaphone', ke_toan: 'receipt', nhan_su: 'users' };
function hngdUsd(v) { return (+v || 0).toFixed(2).replace('.', ','); }
function hngdTieuDe(t, phu) {
  return '<div style="margin:18px 4px 8px"><div style="font-size:16px;font-weight:700;color:var(--ui-ink,#101828)">' + h(t) + '</div>' +
    (phu ? '<div style="font-size:13px;color:var(--ui-text-2,#475467);margin-top:2px">' + h(phu) + '</div>' : '') + '</div>';
}
function hngdIcon(ten, co) { return typeof uiBSvg === 'function' ? uiBSvg(ten, co) : ''; }
function hngdBaSo(d) {
  function o(attr, so, chu, mau) {
    return '<div role="button" tabindex="0" data-phim="1" ' + attr + ' style="flex:1;min-width:0;min-height:72px;border-radius:16px;padding:10px;background:' + CC_MAU[mau][0] +
      ';display:flex;flex-direction:column;justify-content:center;cursor:pointer"><div style="font-size:24px;font-weight:700;white-space:nowrap;color:' + CC_MAU[mau][1] + '">' + h(String(so)) + '</div>' +
      '<div style="font-size:13px;font-weight:700;color:' + CC_MAU[mau][1] + '">' + h(chu) + '</div></div>';
  }
  var xong = String(d.viec_xong || '').replace(/ việc xong$/, '') || '0/0';
  return '<div style="display:flex;flex-direction:row;gap:8px">' +
    o('data-hngdcuon="ca"', d.cho_anh || 0, 'Chờ anh', d.cho_anh ? 'y' : 'g') +
    o('data-hngdcuon="bp"', d.dang_vuong || 0, 'Bộ phận vướng', d.dang_vuong ? 'r' : 'g') +
    o('data-hngdgo="NSCV"', xong, 'Việc ca xong', 'g') + '</div>';
}
/* v1306 (anh Việt 31/12/2026): mỗi việc kèm câu Nên làm. Câu do máy chủ soạn (de_xuat), màn không tự nghĩ câu. */
function hngdNen(cau) {
  return cau ? '<div class="hngdnen" style="font-size:14px;line-height:1.45;color:#344054;margin-top:4px;display:-webkit-box;-webkit-line-clamp:3;-webkit-box-orient:vertical;overflow:hidden"><b style="color:#0f766e">Nên làm: </b>' + h(cau).replace(/(\d) đ(?![a-zà-ỹ])/g, '$1\u00a0đ') + '</div>' : '';
}
function hngdChoAnh(c) {
  if (c.loi) return '<div class="card" style="padding:14px 16px;font-size:14px;color:#b42318">Chưa đọc được Việc cần làm. Kéo xuống để tải lại, hoặc mở màn Việc cần làm.</div>';
  var ds = c.ds || [], hien = c.hien || 5;
  /* Việc của người khác chỉ còn một dòng chữ nhỏ, không đếm vào số của anh. */
  var khac = c.khac ? '<button type="button" data-hngdgo="VCL" style="display:block;width:100%;min-height:44px;padding:4px;border:0;background:none;text-align:left;font:inherit;font-size:13px;line-height:1.4;color:#475467;cursor:pointer">' +
    h(c.khac + ' việc khác đang chờ ' + (c.khac_ai || []).join(', ') + ', anh không cần bấm ›') + '</button>' : '';
  if (!ds.length) return '<div class="card" style="padding:14px 16px;font-size:14px;color:#067647;font-weight:700">Không có việc nào đang chờ anh quyết.</div>' + khac;
  var dong = function (x, i) {
    var phu = [x.kieu === 'ra' || x.muc ? '' : x.nhom, x.ngay && !x.muc ? dmy(x.ngay) : '', x.tien ? money(x.tien) + '\u00a0đ' : ''].filter(Boolean).join(' · ');
    return '<div role="button" tabindex="0" data-phim="1" data-hngdvcl="' + i + '" style="min-height:60px;padding:12px 0;cursor:pointer;' + (i ? 'border-top:1px solid #f2f4f7' : '') + '">' +
      '<div style="display:flex;flex-direction:row;align-items:flex-start;gap:10px"><div style="flex:1;min-width:0"><div style="font-size:15px;font-weight:700;color:var(--ui-ink,#101828);overflow-wrap:anywhere">' + h(x.phu || x.nhom || 'Việc chờ duyệt') + '</div>' +
      (phu ? '<div style="font-size:13px;color:var(--ui-text-2,#475467)">' + h(phu) + '</div>' : '') + '</div>' +
      (x.nhan_tt ? '<span style="flex:none;display:inline-flex;align-items:center;min-height:26px;padding:2px 10px;border-radius:999px;font-size:13px;font-weight:700;white-space:nowrap;color:#fff;background:' + h(x.mau || '#475467') + '">' + h(x.nhan_tt) + '</span>' : '') +
      '<span aria-hidden="true" style="color:#475467;flex:none;line-height:26px">›</span></div>' + hngdNen(x.de_xuat) +
      (x.kieu === 'ra' ? '<button type="button" class="btn" style="min-height:44px;margin-top:10px!important">' + h('Xem và duyệt ' + x.so + ' hồ sơ') + '</button>' : '') + '</div>';
  };
  var html = ds.map(dong), con = ds.length - hien;
  return '<div class="card" style="padding:0 16px">' + html.slice(0, hien).join('') +
    (con > 0 ? '<details style="border-top:1px solid #f2f4f7"><summary style="min-height:44px;display:flex;align-items:center;font-size:14px;font-weight:600;color:#344054;cursor:pointer">' + h('Xem ' + con + ' việc còn lại') + '</summary>' + html.slice(hien).join('') + '</details>' : '') + '</div>' + khac;
}
function hngdBoPhan(ds) {
  if (!ds || !ds.length) return '<div class="card" style="padding:14px 16px;font-size:14px;color:#475467">Chưa đọc được số của bộ phận nào.</div>';
  var dong = function (d) {
    return '<div role="button" tabindex="0" data-phim="1" data-hngdgo="' + h(d.mo) + '" style="min-height:48px;box-sizing:border-box;padding:10px 0;border-top:1px solid #f2f4f7;cursor:pointer">' +
      '<div style="display:flex;flex-direction:row;align-items:center;gap:10px"><div style="flex:1;min-width:0;font-size:14px;color:#344054">' + h(d.ten) + '</div>' + ccChip(d.chu, d.mau) + '<span aria-hidden="true" style="color:#475467;flex:none">›</span></div>' + hngdNen(d.de_xuat) + '</div>';
  };
  return '<div style="display:flex;flex-direction:column;gap:10px">' + ds.map(function (b) {
    /* Dòng đang ổn không cần ai làm gì: thu lại một dòng, chạm mới mở. */
    var on = (b.dong || []).filter(function (d) { return d.mau === 'g'; }), can = (b.dong || []).filter(function (d) { return d.mau !== 'g'; });
    return '<div class="card" style="padding:12px 16px 4px">' +
      '<div style="display:flex;flex-direction:row;align-items:center;gap:10px;min-height:40px"><span style="flex:none;width:36px;height:36px;border-radius:12px;background:#ecfdf3;color:#0d9488;display:flex;align-items:center;justify-content:center">' + hngdIcon(HNGD_ICON[b.ma] || 'circle', 20) + '</span>' +
      '<div style="flex:1;min-width:0;font-size:16px;font-weight:700;color:var(--ui-ink,#101828)">' + h(b.ten) + '</div>' + ccChip(b.chip, b.mau) + '</div>' + can.map(dong).join('') +
      (on.length ? '<details style="border-top:1px solid #f2f4f7"><summary style="min-height:44px;display:flex;align-items:center;font-size:14px;font-weight:600;color:#067647;cursor:pointer">' + h(on.length + ' mục đang ổn') + '</summary>' + on.map(dong).join('') + '</details>' : '') + '</div>';
  }).join('') + '</div>';
}
function hngdAi(a) {
  if (!a) return '<div class="card" style="padding:14px 16px;font-size:14px;color:#475467">Chưa đọc được chi phí AI.</div>';
  var p = a.phan_tram, rong = p == null ? 0 : Math.min(100, p);
  var tren = '<div style="display:flex;flex-direction:row;align-items:center;gap:8px;flex-wrap:wrap"><div style="font-size:24px;font-weight:700;white-space:nowrap;color:var(--ui-ink,#101828)">' + h(hngdUsd(a.tong) + ' USD') + '</div>' +
    '<div style="flex:1;min-width:120px;font-size:13px;color:var(--ui-text-2,#475467)">' + h(a.tran == null ? 'chưa đặt trần mỗi ngày' : 'trên trần ' + hngdUsd(a.tran) + ' USD một ngày') + '</div>' + ccChip(a.chip, a.mau) + '</div>' +
    (a.tran == null ? '' : '<div style="height:8px;border-radius:99px;background:#eaecf0;overflow:hidden"><div style="height:100%;width:' + rong + '%;background:' + CC_MAU[a.mau === 'g' ? 'b' : a.mau][1] + '"></div></div>');
  var viec = (a.viec || []).length ? (a.viec || []).map(function (v) {
    return '<div style="display:flex;flex-direction:row;align-items:center;gap:8px;min-height:44px;border-top:1px solid #f2f4f7;padding-top:6px"><div style="flex:1;min-width:0;font-size:14px;color:#344054">' + h(v.ten) +
      '<div style="font-size:13px;color:#667085">' + h(v.luot + ' lượt' + (v.chua_gia ? ', ' + v.chua_gia + ' lượt chưa có giá' : '')) + '</div></div><div style="font-size:14px;font-weight:700;white-space:nowrap">' + h(hngdUsd(v.usd) + ' USD') + '</div></div>';
  }).join('') : '<div style="font-size:14px;color:#475467;border-top:1px solid #f2f4f7;padding-top:8px">Hôm nay máy chưa gọi AI lần nào.</div>';
  var dat = a.duoc_dat ? '<div style="border-top:1px solid #f2f4f7;margin-top:4px">' +
    ccCongTac('data-hngdtran="1"', a.bat, 'Trần chi mỗi ngày', 'Chạm trần thì mọi việc AI tạm dừng tới ngày mai. Việc tự chạy (trả lời khách, Gợi ý cho Sales) dừng sớm ở 80% để chừa phần cho việc người bấm.') +
    '<div style="display:flex;flex-direction:row;align-items:center;gap:8px;padding:6px 0 10px"><label for="hngdUsd" style="flex:1;min-width:0;font-size:14px;color:#344054">Số USD mỗi ngày</label>' +
    '<input id="hngdUsd" type="text" data-oso="1" inputmode="decimal" min="0" step="0.5" value="' + h(a.tran_o == null ? '' : String(a.tran_o)) + '" placeholder="Ví dụ 5" style="width:110px;min-height:44px;font-size:16px;padding:0 10px;border:1px solid #d0d5dd;border-radius:12px">' +
    '<button type="button" class="btn" data-hngdluu="1" style="min-height:44px">Lưu</button></div>' +
    '<div style="font-size:13px;color:#93370d;background:#fffaeb;border-radius:12px;padding:8px 10px;margin-bottom:12px">Hai việc gọi cùng lúc có thể vượt trần một chút. Đặt 0 là dừng mọi việc AI trừ Trợ lý trả lời khách.</div></div>'
    : '<div style="font-size:13px;color:#475467;padding:8px 0 12px;border-top:1px solid #f2f4f7">Chỉ Giám đốc hoặc AP Giám đốc đặt được trần chi.</div>';
  return '<div class="card" style="padding:14px 16px 0;display:flex;flex-direction:column;gap:8px">' + tren + viec +
    (a.chua_gia ? '<div style="font-size:13px;color:#93370d">' + h(a.chua_gia + ' lượt dùng mô hình chưa có trong bảng giá nên chưa tính tiền.') + '</div>' : '') + dat + '</div>';
}
/* #793 Sức khoẻ hệ thống (đợt 2 của Hôm nay của giám đốc). Máy chủ: vagabond.suc_khoe (máy kiểm nền
   15 phút ghi sự cố; cho_man đọc; da_xem bỏ nhãn Mới). Gọn khi không có sự cố, không bao giờ tô xanh
   khi còn nguồn chưa kiểm được. Không có tên khách, nội dung thư, log thô. */
var HNGD_SK_DAU = 3;
function hngdSucKhoe(s) {
  if (!s) return '<div class="card" style="padding:14px 16px;font-size:14px;color:#475467">Chưa đọc được Sức khoẻ hệ thống. Kéo xuống để tải lại.</div>';
  var ck = (s.chua_kiem || []).length;
  var dau = '<div style="display:flex;flex-direction:row;align-items:center;gap:8px;min-height:44px;flex-wrap:wrap">' +
    '<div style="flex:1;min-width:160px;font-size:14px;color:#344054">' + h(s.lan_quet ? 'Máy kiểm lúc ' + s.lan_quet + (s.quet_cach ? ' (' + s.quet_cach + ' trước)' : '') : 'Máy kiểm nền chưa chạy lượt nào') + '</div>' +
    ccChip(s.chip, s.tong) + '</div>';
  if (s.may_kiem !== 'on') {
    dau += '<div style="font-size:14px;color:' + (s.may_kiem === 'cu' ? '#b42318' : '#93370d') + ';padding-bottom:8px">' +
      h(s.may_kiem === 'cu' ? 'Máy kiểm nền đã ngừng: hơn 45 phút không cập nhật. Các dòng dưới có thể đã cũ. Báo kỹ thuật kiểm bộ hẹn giờ.' : 'Máy kiểm nền chưa chạy lần nào kể từ khi cập nhật. Chờ khoảng 15 phút.') + '</div>';
  }
  var ds = s.su_co || [];
  /* #793 (Codex #798): nhiều tác vụ cùng trễ thì danh sách dài; khối chỉ đọc không được đẩy nút
     Đã xem và khối Bộ phận ra xa (AGENTS.md bep mục 17). Hiện HNGD_SK_DAU dòng nặng nhất, phần
     còn lại thu vào một dòng đếm, bấm mới mở. Nút Đã xem đặt TRÊN danh sách. */
  var dong = function (x) {
    var phu = [x.chu_muc, x.bo_phan, x.so != null && x.so !== '' ? x.so + ' trường hợp' : '', x.ton ? 'tồn ' + x.ton : '', x.thanh_cong ? 'ổn gần nhất ' + x.thanh_cong : '', x.tai_phat ? 'tái phát ' + x.tai_phat + ' lần' : ''].filter(Boolean).join(' · ');
    return '<div ' + (x.mo ? 'role="button" tabindex="0" data-phim="1" data-hngdgo="' + h(x.mo) + '" ' : '') + 'style="display:flex;flex-direction:row;align-items:center;gap:10px;min-height:60px;padding:10px 0;border-top:1px solid #f2f4f7;' + (x.mo ? 'cursor:pointer' : '') + '">' +
      '<div style="flex:1;min-width:0"><div style="display:flex;flex-direction:row;align-items:center;gap:6px;flex-wrap:wrap"><span style="font-size:15px;font-weight:700;color:var(--ui-ink,#101828)">' + h(x.ten) + '</span>' +
      ccChip(x.chu_tt, x.tt === 'ky_thuat' || x.tt === 'theo_doi' ? 'x' : x.muc >= 3 ? 'r' : 'y') + (x.moi ? ccChip('Mới', 'b') : '') + '</div>' +
      (x.anh_huong ? '<div style="font-size:14px;color:#344054;margin-top:4px">' + h(x.anh_huong) + '</div>' : '') +
      '<div style="font-size:13px;color:var(--ui-text-2,#475467);margin-top:2px">' + h(phu) + '</div>' +
      (x.hanh_dong ? '<div style="font-size:13px;color:#344054;margin-top:4px">' + h('Cần làm: ' + x.hanh_dong) + '</div>' : '') +
      (x.pham_vi ? '<div style="font-size:13px;color:#667085;margin-top:2px;overflow-wrap:anywhere">' + h('Mã cho kỹ thuật: ' + x.pham_vi) + '</div>' : '') + '</div>' +
      (x.mo ? '<span aria-hidden="true" style="color:#475467;flex:none">›</span>' : '') + '</div>';
  };
  var con = ds.length - HNGD_SK_DAU;
  /* v1229 (anh Việt 30/12/2026): lỗi không cần người của tiệm làm gì thì gom một dòng thu gọn, không đứng lẫn với việc phải làm. */
  var kt = s.ky_thuat || [];
  var than = ds.length ? ds.slice(0, HNGD_SK_DAU).map(dong).join('') +
    (con > 0 ? '<details style="border-top:1px solid #f2f4f7"><summary style="min-height:44px;display:flex;align-items:center;font-size:14px;font-weight:600;color:#344054;cursor:pointer">' + h('và ' + con + ' sự cố nữa') + '</summary>' + ds.slice(HNGD_SK_DAU).map(dong).join('') + '</details>' : '')
    : '<div style="font-size:14px;color:#344054;border-top:1px solid #f2f4f7;padding:10px 0">' + h((kt.length ? 'Không có sự cố nào cần người làm' : 'Không có sự cố đang mở') + (s.da_dong_24h ? '. ' + s.da_dong_24h + ' sự cố đã tự hết trong 24 giờ qua' : '') + '.') + '</div>';
  var xem = s.so_moi ? '<button type="button" class="btn gh" data-hngdxem="1" style="min-height:44px;margin:2px 0 10px">' + h('Đã xem ' + s.so_moi + ' sự cố mới') + '</button>' : '';
  var kyThuat = kt.length ? '<details style="border-top:1px solid #f2f4f7"><summary style="min-height:44px;display:flex;align-items:center;font-size:14px;color:#344054;cursor:pointer">' + h(kt.length + ' lỗi kỹ thuật máy đang theo dõi, không cần ai làm gì') + '</summary>' + kt.map(dong).join('') + '</details>' : '';
  var chua = ck ? '<details style="border-top:1px solid #f2f4f7;padding:6px 0 10px"><summary style="min-height:44px;display:flex;align-items:center;font-size:14px;color:#344054;cursor:pointer">' + h(ck + ' mục máy chưa tự kiểm (không phải lỗi)') + '</summary>' +
    (s.chua_kiem || []).map(function (c) {
      return '<div style="display:flex;flex-direction:row;align-items:center;gap:8px;min-height:44px;font-size:14px;color:#344054"><div style="flex:1;min-width:0">' + h(c.ten) + '</div>' + ccChip(c.chu_tt, 'x') + '</div>';
    }).join('') + '<div style="font-size:13px;color:#475467">Mục này chưa có phép kiểm tự động hoặc máy không đọc được, nên máy không dám ghi là bình thường.</div></details>' : '';
  return '<div class="card" style="padding:6px 16px 0">' + dau + xem + than + kyThuat + chua + '</div>';
}
async function hngdDaXem() {
  /* Codex #813: rời màn Hôm nay trong lúc chờ thì không vẽ đè màn mới. */
  var con = vgbManNay(), kq = hngdKq, sk;
  try { sk = await api('vagabond.suc_khoe.da_xem', {}); }
  catch (e) { if (con()) toast(errMsg(e), 5000); return; }
  if (!con() || hngdKq !== kq) return;
  kq.suc_khoe = sk; toast('Đã xem các sự cố mới');
  hngdVe();
}
function hngdNgay() {
  var t = ['Chủ nhật', 'Thứ Hai', 'Thứ Ba', 'Thứ Tư', 'Thứ Năm', 'Thứ Sáu', 'Thứ Bảy'], d = new Date();
  return t[d.getDay()] + ' ' + ('0' + d.getDate()).slice(-2) + '/' + ('0' + (d.getMonth() + 1)).slice(-2);
}
/* v1046 Bốn số lãi (anh Việt chọn cả bốn số 25/12/2026). Máy chủ: vagabond.bon_so_lai.cho_man, tính
   sẵn mỗi sáng, lọc theo quyền từng màn. Không phải màn mới: bấm một số là mở màn chi tiết đã có. */
function hngdBonSo(b) {
  if (!b) return '';
  var dau = hngdTieuDe('Bốn số lãi', '28 ngày qua, máy tính lại mỗi sáng. Bấm một số để xem chi tiết');
  if (b.dang_tinh) return dau + '<div class="card" style="padding:14px 16px;font-size:14px;color:#475467">Máy đang tính lần đầu sau khi cập nhật. Mở lại màn này sau vài phút.</div>';
  return dau + '<div class="card" style="padding:4px 16px">' + (b.ds || []).map(function (x, i) {
    return '<div role="button" tabindex="0" data-phim="1" data-hngdgo="' + h(x.mo) + '" data-hngdso="' + h(x.ma) + '" style="padding:12px 0;cursor:pointer;' + (i ? 'border-top:1px solid #f2f4f7' : '') + '">' +
      '<div style="display:flex;flex-direction:row;align-items:center;gap:8px"><div style="flex:1;min-width:0;font-size:15px;font-weight:700;color:var(--ui-ink,#101828)">' + h(x.ten) + '</div>' + ccChip(x.chip, x.mau) + '<span aria-hidden="true" style="color:#475467;flex:none">›</span></div>' +
      (x.so ? '<div style="display:flex;flex-direction:row;align-items:baseline;gap:8px;margin-top:2px"><span style="flex:none;font-size:24px;font-weight:700;white-space:nowrap;color:var(--ui-ink,#101828)">' + h(x.so) + '</span><span style="font-size:13px;color:#344054">' + h(x.canh) + '</span></div>' : '') +
      (x.thanh || []).map(function (t) {
        return '<div style="display:flex;flex-direction:row;align-items:center;gap:8px;min-height:28px;font-size:14px;color:#344054"><span style="flex:none;width:92px">' + h(t[0]) + '</span><span style="flex:1;height:8px;border-radius:99px;background:#eaecf0;overflow:hidden"><span style="display:block;height:100%;width:' + (+t[1] || 0) + '%;background:#175cd3"></span></span><b style="flex:none;width:52px;text-align:right">' + h(t[2]) + '</b></div>';
      }).join('') +
      '<div style="font-size:13px;color:var(--ui-text-2,#475467);margin-top:4px">' + h(x.ghi) + '</div></div>';
  }).join('') + '</div>' + '<div style="font-size:13px;color:var(--ui-text-2,#475467);margin:6px 4px 0">' + h('Máy tính lúc ' + String(b.luc || '').slice(11, 16) + ' ngày ' + dmy(String(b.luc || '').slice(0, 10))) + '</div>';
}
/* v1229 Trưởng phòng Sales ảo (anh Việt 30/12/2026): một khối của màn này, không phải màn mới. Ô số, việc cần anh quyết,
   thanh bánh mùa, bảng cột việc Sales, và một công tắc. Máy chủ: vagabond.dieu_hanh_sales. */
var hngdSl = null;
function hslChe(d) {
  return '<div style="display:flex;flex-direction:row;gap:8px;padding:12px 0 10px">' + (d.chon || []).map(function (x) {
    var on = d.che_do === x.k;
    return '<button type="button" data-hslche="' + h(x.k) + '" aria-pressed="' + on + '" style="flex:1;min-width:0;min-height:44px;border-radius:12px;font:inherit;font-size:14px;font-weight:700;cursor:pointer;border:1.5px solid ' + (on ? '#0d9488' : '#d0d5dd') + ';background:' + (on ? '#0d9488' : '#fff') + ';color:' + (on ? '#fff' : '#344054') + '">' + h(x.ten) + '</button>';
  }).join('') + '</div><div style="font-size:13px;line-height:1.45;color:#475467;padding-bottom:12px">' + h(d.che_do === 'giao' ? 'Máy giao việc cho Sales đang trong ca, nhắc một lần, vẫn chưa xong thì chuyển quản lý Sales.' : d.che_do === 'tat' ? 'Đang tắt: không giao việc, không báo cáo tối.' : 'Máy chỉ hiện việc định giao, chưa giao và chưa nhắn ai. Báo cáo tối gửi lúc 21 giờ.') + '</div>';
}
/* Mỗi loại số một cách bày (anh Việt 30/12/2026, chê bản toàn chữ): ô số lớn, thanh ngang so từng món mùa, bảng cột cho việc.
   Khối rộng từ 640 thì bốn cột đứng cạnh nhau; hẹp hơn thì bốn thẻ cột bấm để đổi, không phải kéo ngang. */
var HSL_CSS = '<style>.hsl{container-type:inline-size}.hsl .o4{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:8px}.hsl .cot4{display:block}.hsl .cot4>div{display:none}.hsl .cot4>div.on{display:block}' +
  '.hsl .dcot{display:none}.hsl .tcot{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:4px;padding:4px;border-radius:14px;background:#eaecf0;margin-bottom:10px}' +
  '.hsl .mon{display:grid;grid-template-columns:44px minmax(0,1fr) 62px;column-gap:12px;align-items:center}.hsl .mon .imm{width:44px;height:44px;margin:0}' +
  '.hsl .the{display:block;box-sizing:border-box;width:100%;min-height:64px;margin:0 0 8px;padding:10px 12px;border:1px solid #e4e7ec;border-radius:12px;background:#fff;text-align:left;cursor:pointer;box-shadow:0 1px 2px rgba(16,24,40,.06)}' +
  '@container (min-width:640px){.hsl .mon2{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));column-gap:36px}.hsl .o4{grid-template-columns:repeat(4,minmax(0,1fr))}.hsl .tcot{display:none}.hsl .cot4{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:10px;align-items:start}.hsl .cot4>div,.hsl .cot4>div.on{display:block;background:#f2f4f7;border-radius:14px;padding:10px 8px 2px}.hsl .dcot{display:flex}}</style>';
var hslCot = '', HSL_TRAN = 5;
function hslNut(mo) { return 'role="button" tabindex="0" data-phim="1" data-hslmo="' + h(mo) + '"'; }
function hslTieu(t, phu) { return '<div style="display:flex;flex-direction:row;align-items:baseline;gap:8px;margin:18px 4px 8px"><b style="font-size:15px;color:var(--ui-ink,#101828)">' + h(t) + '</b><span style="font-size:13px;color:#475467">' + h(phu || '') + '</span></div>'; }
function hslO(x) {
  var m = CC_MAU[x.mau] || CC_MAU.x;
  return '<div ' + hslNut(x.mo) + ' style="min-width:0;min-height:92px;box-sizing:border-box;border-radius:16px;padding:12px 14px;background:#fff;border:1px solid #e4e7ec' + ';cursor:pointer">' +
    '<div style="display:flex;flex-direction:row;align-items:center;gap:7px;font-size:13px;font-weight:600;color:#475467"><span aria-hidden="true" style="flex:none;width:9px;height:9px;border-radius:99px;background:' + m[1] + '"></span>' + h(x.ten) + '</div><div style="font-size:28px;line-height:1.2;font-weight:700;color:var(--ui-ink,#101828)">' + h(x.so === '?' ? '?' : money(x.so)) + '</div>' +
    '<div style="font-size:13px;font-weight:600;color:' + m[1] + '">' + h(x.phu) + '</div></div>';
}
function hslDoan(p, nen) { return p > 0 ? '<span style="display:block;height:100%;width:' + p + '%;background:' + nen + '"></span>' : ''; }
var HSL_XAM = 'repeating-linear-gradient(45deg,#d0d5dd 0 5px,#eaecf0 5px 10px)';
function hslMon(x, chung) {
  return '<div class="mon" ' + hslNut('/kiem-banh-theo-mua') + ' style="padding:12px 0;cursor:pointer;border-top:1px solid #f2f4f7">' + anhMon(x.hinh) +
    '<div style="min-width:0"><div style="font-size:15px;font-weight:600;line-height:1.35;color:var(--ui-ink,#101828);overflow-wrap:anywhere">' + h(x.ten) + '</div>' +
    '<div role="img" aria-label="' + h('Đã bán ' + x.ban + ', còn ' + (x.chua_so ? 'chưa rõ' : x.con) + (x.thua ? ', có thể thừa ' + x.thua : '')) + '" style="display:flex;flex-direction:row;gap:2px;height:12px;margin:7px 0 6px;border-radius:99px;overflow:hidden;background:#eaecf0">' +
    hslDoan(x.p_ban, '#0d9488') + hslDoan(x.p_con, x.ngo ? HSL_XAM : '#99d6d0') + hslDoan(x.p_thua, '#e5484d') + '</div>' +
    '<div style="display:flex;flex-direction:row;align-items:center;gap:8px;flex-wrap:wrap">' + ccChip(x.chip, x.mau) + '<span style="font-size:13px;color:#475467">' + h('Đã bán ' + money(x.ban) + (chung ? '' : ' · còn ' + x.ngay_con + ' ngày')) + '</span></div></div>' +
    '<div style="text-align:right"><div style="font-size:22px;line-height:1.15;font-weight:700;color:' + (x.con < 0 ? '#b42318' : 'var(--ui-ink,#101828)') + '">' + h(x.chua_so ? '?' : money(x.con)) + '</div><div style="font-size:13px;color:#475467">' + 'còn' + '</div></div></div>';
}
function hslThanh(ds) {
  if (!ds.length) return '';
  var chu = [['#0d9488', 'Đã bán'], ['#99d6d0', 'Còn, bán kịp'], ['#e5484d', 'Có thể thừa'], [HSL_XAM, 'Số chưa chắc']].map(function (c) {
    return '<span style="display:inline-flex;align-items:center;gap:6px;font-size:13px;color:#475467"><i aria-hidden="true" style="width:12px;height:12px;border-radius:4px;background:' + c[0] + '"></i>' + c[1] + '</span>';
  }).join('');
  var chung = ds.every(function (x) { return x.ngay_con === ds[0].ngay_con; }), ve = function (l) { return '<div class="mon2">' + l.map(function (x) { return hslMon(x, chung); }).join('') + '</div>'; };
  return hslTieu('Bánh mùa', (chung ? 'Còn ' + ds[0].ngay_con + ' ngày bán. ' : '') + 'Món cần xử đứng đầu') + '<div class="card" style="padding:12px 16px 2px;margin:0"><div style="display:flex;flex-direction:row;flex-wrap:wrap;gap:6px 14px;padding-bottom:12px">' + chu + '</div>' + ve(ds.slice(0, HSL_TRAN + 1)) +
    (ds.length > HSL_TRAN + 1 ? '<details style="border-top:1px solid #f2f4f7"><summary style="min-height:44px;display:flex;align-items:center;font-size:14px;font-weight:600;color:#344054;cursor:pointer">' + h('Xem ' + (ds.length - HSL_TRAN - 1) + ' món còn lại') + '</summary>' + ve(ds.slice(HSL_TRAN + 1)) + '</details>' : '') + '</div>';
}
function hslThe(x) {
  return '<div class="the" ' + (x.ma ? 'role="button" tabindex="0" data-phim="1" data-hslviec="' + h(x.ma) + '"' : hslNut('/viec-hom-nay')) + '><div style="font-size:14px;font-weight:600;line-height:1.4;color:var(--ui-ink,#101828);overflow-wrap:anywhere">' + h(x.tieu_de) + '</div>' +
    '<div style="display:flex;flex-direction:row;align-items:center;gap:8px;margin-top:8px"><span aria-hidden="true" style="flex:none;width:26px;height:26px;border-radius:99px;display:flex;align-items:center;justify-content:center;font-size:13px;font-weight:700;background:' + CC_MAU[x.mau][0] + ';color:' + CC_MAU[x.mau][1] + '">' + h((x.nguoi || '?').trim().split(' ').pop().charAt(0).toUpperCase()) + '</span>' +
    '<div style="flex:1;min-width:0;font-size:13px;line-height:1.35;color:#475467"><b style="color:#344054">' + h(x.nguoi || 'Chưa có người nhận') + '</b><br>' + h(x.phu) + '</div></div></div>';
}
function hslBang(d) {
  var dau = hslTieu('Việc của Sales', d.che_do === 'giao' ? 'Máy tự giao cho người trong ca' : 'Máy mới xếp sẵn, chưa tự giao');
  if (!d.cot) return dau + '<div class="card" style="padding:14px 16px;margin:0;font-size:14px;color:#475467">Chưa đọc được việc của Sales.</div>';
  if (!d.cot.some(function (c) { return c.the.length; })) return dau + '<div class="card" style="padding:14px 16px;margin:0;font-size:14px;font-weight:600;color:#067647">Không có việc nào cần giao.</div>';
  var nay = d.cot.filter(function (c) { return c.k === hslCot; })[0] || d.cot.filter(function (c) { return c.the.length; })[0];
  return dau + '<div class="tcot">' + d.cot.map(function (c) {
    var on = c === nay;
    return '<button type="button" data-hslcot="' + c.k + '" aria-pressed="' + on + '" style="min-width:0;min-height:52px;border:0;border-radius:11px;padding:4px 2px;font:inherit;font-size:13px;line-height:1.25;cursor:pointer;background:' + (on ? '#fff' : 'transparent') + ';color:' + (on ? '#0f766e' : '#475467') + ';font-weight:' + (on ? 700 : 500) + '"><b style="display:block;font-size:16px">' + c.the.length + '</b>' + h(c.k === 'xong' ? 'Xong' : c.ten) + '</button>';
  }).join('') + '</div><div class="cot4">' + d.cot.map(function (c) {
    return '<div class="' + (c === nay ? 'on' : '') + '"><div class="dcot" style="flex-direction:row;align-items:center;justify-content:space-between;gap:6px;padding:0 4px 8px;font-size:13px;font-weight:700;color:#344054"><span>' + h(c.ten) + '</span><span>' + c.the.length + '</span></div>' +
      (c.the.length ? c.the.slice(0, HSL_TRAN).map(hslThe).join('') + (c.the.length > HSL_TRAN ? '<details><summary style="min-height:44px;display:flex;align-items:center;justify-content:center;font-size:14px;font-weight:600;color:#0f766e;cursor:pointer">' + h('Xem ' + (c.the.length - HSL_TRAN) + ' việc còn lại') + '</summary>' + c.the.slice(HSL_TRAN).map(hslThe).join('') + '</details>' : '')
        : '<div style="padding:12px 4px 14px;font-size:13px;color:#475467">Chưa có việc</div>') + '</div>';
  }).join('') + '</div>';
}
function hslKhoi() {
  var d = hngdSl, dau = hngdTieuDe('Phòng Sales', d && d.luc ? 'Số đọc lúc ' + d.luc + '. Bấm vào ô nào thì mở đúng màn đó' : 'Bánh mùa, đơn hôm nay, khách chờ, việc của Sales');
  if (!d) return dau + '<div class="card" style="padding:14px 16px;font-size:14px;color:#475467">Đang đọc số của Sales...</div>';
  if (d.loi) return dau + '<div class="card" style="padding:14px 16px;font-size:14px;color:#b42318">' + h(d.loi) + '</div>';
  var tat = d.che_do === 'tat', quyet = (d.quyet || []).map(function (x) {
    return '<div ' + (x.mo ? hslNut(x.mo) : '') + ' style="display:flex;flex-direction:row;align-items:center;gap:10px;min-height:52px;padding:10px 14px;margin-top:10px;border-radius:14px;border:1px solid #fedf89;background:#fffaeb;color:#93370d;font-size:14px;line-height:1.45;' + (x.mo ? 'cursor:pointer' : '') + '"><div style="flex:1;min-width:0"><b>Cần anh quyết: </b>' + h(x.chu) + '</div>' + (x.mo ? '<span aria-hidden="true">›</span>' : '') + '</div>';
  }).join('');
  return dau + HSL_CSS + '<div class="hsl">' + (tat ? '' : '<div class="o4">' + (d.o || []).map(hslO).join('') + '</div>' + quyet + hslThanh(d.thanh || []) + hslBang(d)) +
    '<div class="card" style="padding:0 16px;margin:12px 0 0">' + hslChe(d) + '</div></div>';
}
function hslVe() { var o = document.getElementById('hngdSales'); if (o) o.innerHTML = hslKhoi(); }
async function hslTai() {
  var con = vgbManNay();
  try { hngdSl = await api('vagabond.dieu_hanh_sales.bao_cao', {}); } catch (e) { hngdSl = { loi: errMsg(e) }; }
  if (con()) hslVe();
}
async function hslDoi(k) {
  var con = vgbManNay();
  if (!hngdSl || hngdSl.che_do === k) return;
  if (k === 'giao' && !(await confirmSheet('Bật Tự giao?', 'Máy sẽ giao việc và gửi thông báo cho Sales đang trong ca, mỗi người tối đa 3 việc một ngày. Tắt lại lúc nào cũng được.', 'Bật Tự giao'))) return;
  busy(1);
  try { hngdSl = await api('vagabond.dieu_hanh_sales.dat_che_do', { che_do: k }); busy(0); toast('Đã đổi chế độ'); } catch (e) { busy(0); return toast(errMsg(e), 5000); }
  if (con()) hslVe();
}
/* ===== Điểm sáng trong tuần, khối của màn Hôm nay của giám đốc (anh Việt duyệt bản vẽ 30/12/2026, xoay ba bìa mỗi tuần).
   Bút vẽ là CC_CUA.hinh ở 87-cham-cong.js, cùng nét cánh cửa Vào ca, Ra ca; gọi lúc vẽ nên thứ tự ghép tệp không ảnh hưởng.
   Máy chủ: vagabond.diem_sang_tuan.cho_man. Chiều cao nhà, toa tàu, diện tích hành tinh đúng tỉ lệ doanh thu từng ngày. ===== */
var DST_BUT = (function () {
  var M = '#1F3FA8', V = '#FFD23F', DO = '#FF6B5E', C = '#FF8A5C', R = '#52D8F0', L = '#5CCB7A', K = '#FFF3C4', D = '#2B4FC7', G = '#C98A5B', HG = '#FF9EB5', T = '#fff';
  function H(p, s, o) { return CC_CUA.hinh(p, s, o); }
  function ng(s) { var v = Math.sin(s * 91.7 + 13.1) * 10000; return (v - Math.floor(v) - .5) * 2; }
  function o4(x, y, w, h) { return [[x, y], [x + w, y], [x + w, y + h], [x, y + h]]; }
  function el(cx, cy, rx, ry, n) { var r = []; n = n || 12; for (var i = 0; i < n; i++) r.push([cx + Math.cos(i / n * 6.2832) * rx, cy + Math.sin(i / n * 6.2832) * (ry || rx)]); return r; }
  function sao(cx, cy, r0) { var r = []; for (var i = 0; i < 10; i++) { var g = -1.5708 + i * .62832, k = i % 2 ? r0 * .45 : r0; r.push([cx + Math.cos(g) * k, cy + Math.sin(g) * k]); } return r; }
  function kh(p, s, w, m, tron) { return H(p, s, { ho: 1, w: w || 1.8, muc: m || M, tron: tron, bien: .5 }); }
  function chu(x, y, t, co, mau, dam, neo) { return '<text x="' + x + '" y="' + y + '" font-size="' + co + '" fill="' + (mau || M) + '" font-weight="' + (dam || 700) + '" text-anchor="' + (neo || 'middle') + '" stroke="none">' + h(t) + '</text>'; }
  function svg(w, hh, than, nhan) { return '<svg viewBox="0 0 ' + w + ' ' + hh + '" width="100%" fill="none" stroke-linecap="round" stroke-linejoin="round" role="img" aria-label="' + h(nhan || '') + '" style="display:block;font-family:inherit">' + than + '</svg>'; }
  function meo(x, y, s, k) { k = k || 1; function p(a) { return a.map(function (b) { return [x + b[0] * k, y + b[1] * k]; }); }
    return kh(p([[13, -6], [26, -10], [28, -26], [21, -32]]), s, 3, M, 1) + H(p([[-14, 0], [-15, -14], [-11, -32], [0, -38], [10, -32], [16, -14], [16, 0], [1, -1]]), s + 1, { to: C, w: 2.2, tron: 1, bien: .5 }) +
      H(p([[-17, -43], [-16, -60], [-8, -53], [2, -54], [10, -61], [12, -44], [9, -36], [3, -31], [-8, -31], [-14, -35]]), s + 2, { to: C, w: 2.2, bien: .5 }) +
      '<g fill="' + M + '"><circle cx="' + (x - 7 * k) + '" cy="' + (y - 43.5 * k) + '" r="' + 1.9 * k + '"/><circle cx="' + (x + 3.5 * k) + '" cy="' + (y - 44 * k) + '" r="' + 1.9 * k + '"/></g>' + kh(p([[-4, -39], [-1.5, -37.5], [1, -39]]), s + 3, 1.5); }
  function thong(x, y, k, s) { var o = ''; for (var j = 0; j < 3; j++) { var t = y - 4 * k - 11 * j * k, r = (13 - j * 3) * k; o += H([[x - r, t], [x, t - 19 * k], [x + r, t]], s + j, { to: L, w: 2, bien: .5 }); } return kh([[x, y], [x, y - 5 * k]], s + 5, 2.4) + o; }

  /* Bốn dáng nhà, chiều cao thân đúng tỉ lệ doanh thu */
  function nha(x, day, w, hh, i, dinh) {
    var y = day - hh, s = 100 + i * 17, mau = [C, R, HG, L, K, DO, V][i % 7], mai = [DO, D, D, DO, C, D, L][i % 7], o = '', mh = dinh ? 30 : Math.min(20, hh * .42), t = y + mh, a, b;
    if (dinh) {
      o += H([[x, day], [x, t], [x - 3, t], [x - 3, t - 10], [x + 7, t - 10], [x + 7, t - 4], [x + 15, t - 4], [x + 15, t - 10], [x + w - 15, t - 10], [x + w - 15, t - 4], [x + w - 7, t - 4], [x + w - 7, t - 10], [x + w + 3, t - 10], [x + w + 3, t], [x + w, t], [x + w, day]], s, { to: T, w: 2.6, bien: .5 });
      o += kh([[x + w / 2, t - 10], [x + w / 2, y - 6]], s + 1, 2.4) + H([[x + w / 2, y - 6], [x + w / 2 + 22, y + 1], [x + w / 2, y + 8]], s + 2, { to: DO, w: 2, bien: .5 });
    } else if (i % 3 === 1 || i % 3 === 0) {
      o += H(o4(x, t, w, day - t), s, { to: mau, w: 2.4 }) + H([[x - 4, t + 1], [x + w / 2, y], [x + w + 4, t + 1]], s + 1, { to: mai, w: 2.4 });
    } else {
      o += H(o4(x, t, w, day - t), s, { to: mau, w: 2.4 }) + H([[x - 3, t], [x + 3, y], [x + w - 3, y], [x + w + 3, t]], s + 1, { to: mai, w: 2.4 });
    }
    var cua = Math.min(24, (day - t) * .72);
    var hang = Math.floor((day - t - cua - 10) / 23);
    for (a = 0; a < hang; a++) for (b = 0; b < 2; b++) { var vx = x + 7 + b * (w - 25), vy = t + 8 + a * 23; o += H(o4(vx, vy, 11, 13), s + 5 + a * 2 + b, { to: (a + b + i) % 4 === 3 ? '#D6F6FC' : V, w: 1.7, bien: .4 }); }
    o += H([[x + w / 2 - 7, day], [x + w / 2 - 7, day - cua + 5], [x + w / 2, day - cua], [x + w / 2 + 7, day - cua + 5], [x + w / 2 + 7, day]], s + 40, { to: dinh ? V : T, w: 1.9, bien: .4 });
    return o;
  }
  function pho(ds, dinh) {
    var W = 358, day = 318, max = Math.max.apply(0, ds.map(function (d) { return d.t; })), o = '', i;
    [[30, 34], [92, 16], [118, 88], [150, 60], [205, 22], [236, 92], [262, 52], [318, 122], [342, 46], [286, 150], [226, 160], [190, 118], [338, 190], [262, 206], [24, 130], [306, 228]].forEach(function (a, k) { o += '<circle cx="' + a[0] + '" cy="' + a[1] + '" r="' + (2 + (k % 3) * .6) + '" fill="#fff"/>'; });
    o += H(el(306, 52, 25), 3, { to: K, tron: 1, w: 2.4 }) + kh([[297, 47], [301, 50]], 4, 1.8) + kh([[309, 46], [313, 49]], 5, 1.8) + kh([[299, 60], [305, 64], [312, 59]], 6, 1.8, M, 1);
    o += H([[-6, day - 4], [40, day - 8], [110, day - 3], [190, day - 8], [270, day - 3], [364, day - 7], [364, 372], [-6, 372]], 8, { to: T, w: 2.4, tron: 0 });
    ds.forEach(function (d, k) { var w = 37, x = 11 + k * 48.6, hh = Math.max(26, 196 * d.t / max), dn = k === dinh; o += nha(x, day, w, hh, k, dn); o += chu(x + w / 2, day - hh - (dn ? 13 : 7), Math.round(d.t), dn ? 19 : 15, '#14286e', 700) + chu(x + w / 2, day + 19, d.thu, 14, M, 700) + chu(x + w / 2, day + 36, nghep(d.ngay), 13.5, '#475467', 500); });
    return svg(W, 362, o, nhanSo(ds, 'nhà càng cao'));
  }
  /* THUẦN: chỗ đứng của bảy hành tinh. Hai hàng, ba ngày đầu đi sang phải, bốn ngày sau vòng lại; bán kính chung co vừa
     bề ngang nên tuần nào bảy ngày bán đều nhau hành tinh cũng không đè lên nhau. */
  function cho(ds, dinh) {
    var W = 358, t = ds.map(function (d) { return Math.sqrt(Math.max(0, d.t) / (ds[dinh].t || 1)); }), hang = [[0, 1, 2], [6, 5, 4, 3]], R = 57;
    function nua(i, r) { return Math.max(33, i === dinh ? r + 25 : r + 3); }
    function bk(i) { return Math.max(17, R * t[i]); }
    while (R > 20 && hang.some(function (g) { return g.reduce(function (a, i) { return a + 2 * nua(i, bk(i)); }, 0) > W; })) R -= 1;
    var ra = [], y = 34;
    hang.forEach(function (g) {
      var cao = Math.max.apply(0, g.map(bk)), du = (W - g.reduce(function (a, i) { return a + 2 * nua(i, bk(i)); }, 0)) / g.length, x = 0;
      g.forEach(function (i) { var n = nua(i, bk(i)); ra[i] = { x: x + n + du / 2, y: y + cao, r: bk(i) }; x += 2 * n + du; });
      y += 2 * cao + 34;
    });
    return { p: ra, cao: y + 2 };
  }
  function vutru(ds, dinh) {
    var c = cho(ds, dinh), P = c.p, o = '', mau = [C, V, R, L, HG, K, DO], i;
    for (i = 0; i < 40; i++) {
      var x = 179 + ng(i + 2) * 172, y = c.cao / 2 + ng(i + 41) * (c.cao / 2 - 8);
      if (P.some(function (p) { return Math.abs(x - p.x) < Math.max(40, p.r + 8) && y > p.y - p.r - 8 && y < p.y + p.r + 28; })) continue;
      o += i % 4 ? '<circle cx="' + x.toFixed(1) + '" cy="' + y.toFixed(1) + '" r="1.7" fill="#fff"/>' : H(sao(x, y, 5), i, { to: V, khongVien: 1, bien: .4 });
    }
    ds.forEach(function (d, k) {
      var p = P[k], r = p.r, dn = k === dinh;
      function vanh(a, b) { var q = []; for (var g = a; g <= b + .01; g += (b - a) / 12) { var u = Math.cos(g) * (r + 23), v = Math.sin(g) * 17; q.push([p.x + u * .966 + v * .259, p.y - u * .259 + v * .966]); } return kh(q, 70, 4.5, T, 1); }
      if (dn) o += vanh(Math.PI, 2 * Math.PI);
      o += H(el(p.x, p.y, r, r, 14), 50 + k, { to: mau[k], tron: 1, muc: T, w: 2.6 });
      if (!dn && r > 30) o += kh([[p.x - r * .7, p.y + r * .5], [p.x, p.y + r * .66], [p.x + r * .66, p.y + r * .5]], 80 + k, 1.8, T, 1);
      if (dn) o += vanh(0, Math.PI);
      o += chu(p.x, p.y + (dn ? -4 : 6), Math.round(d.t), dn && r > 45 ? 27 : r > 30 ? 19 : 15, '#14286e') + chu(p.x, p.y + r + 19, d.thu + ' ' + nghep(d.ngay), 13.5, T, 600);
    });
    o += '<g transform="translate(318 12) rotate(-118) scale(.8)">' + H([[-9, 14], [-9, -6], [0, -22], [9, -6], [9, 14]], 90, { to: T, w: 2.2, muc: T }) + H(el(0, -3, 4.5), 91, { to: R, tron: 1, w: 1.8 }) + H([[-5, 16], [0, 30], [5, 16]], 92, { to: DO, muc: V, w: 1.8 }) + H([[-9, 4], [-17, 16], [-9, 14]], 93, { to: DO, muc: T, w: 1.8 }) + H([[9, 4], [17, 16], [9, 14]], 94, { to: DO, muc: T, w: 1.8 }) + '</g>';
    return svg(358, Math.round(c.cao), o, nhanSo(ds, 'hành tinh càng to'));
  }
  /* 06/02 thành 6/2 cho vừa dưới từng toa tàu. */
  function nghep(s) { return String(s).split('/').map(Number).join('/'); }
  function nhanSo(ds, y) { return 'Doanh thu bảy ngày, đơn vị triệu, ' + y + ' là ngày bán càng nhiều: ' + ds.map(function (d) { return d.thu + ' ' + d.ngay + ' ' + Math.round(d.t); }).join(', '); }
  function tau(ds, dinh) {
    var W = 358, day = 262, mx = dinh < 4 ? 276 : 62, max = Math.max.apply(0, ds.map(function (d) { return d.t; })), o = '', mau = [DO, C, R, L, HG, K, R];
    o += H(el(mx, 62, 30, 30, 14), 1, { to: K, tron: 1, w: 2.4 }); for (var g = 0; g < 9; g++) { var a = g / 9 * 6.28; o += kh([[mx + Math.cos(a) * 38, 62 + Math.sin(a) * 38], [mx + Math.cos(a) * 48, 62 + Math.sin(a) * 48]], 2 + g, 2.4); }
    o += H([[-6, 214], [50, 158], [110, 196], [180, 140], [250, 200], [310, 162], [364, 196], [364, 266], [-6, 266]], 14, { to: L, tron: 1, w: 2.2 });
    o += H([[-6, day + 9], [364, day + 8], [364, 320], [-6, 320]], 15, { to: T, w: 2.4 });
    for (g = 0; g < 13; g++) o += kh([[8 + g * 29, day + 10], [4 + g * 29, day + 18]], 16 + g, 2);
    ds.forEach(function (d, k) { var w = 38, x = 4 + k * 43.6, hh = Math.max(28, 178 * d.t / max), dn = k === dinh;
      o += kh([[x + w, day - 10], [x + w + 6, day - 10]], 30 + k, 3);
      o += H(o4(x, day - hh, w, hh - 6), 40 + k, { to: mau[k], w: 2.5 });
      if (hh > 60) o += H(o4(x + 7, day - hh + 28, w - 14, 17), 50 + k, { to: '#D6F6FC', w: 1.9, bien: .5 });
      if (hh > 96) for (var j = 0; j < Math.floor((hh - 62) / 26); j++) o += kh([[x + 7, day - hh + 62 + j * 26], [x + w - 7, day - hh + 62 + j * 26]], 60 + k * 5 + j, 1.8);
      if (dn) o += H(sao(x + w / 2, day - hh - 15, 12), 71, { to: DO, w: 2, bien: .5 });
      o += H(el(x + 10, day, 6.5, 6.5, 9), 80 + k, { to: V, tron: 1, w: 2.2, bien: .5 }) + H(el(x + w - 10, day, 6.5, 6.5, 9), 90 + k, { to: V, tron: 1, w: 2.2, bien: .5 });
      o += chu(x + w / 2, day - hh + (hh > 40 ? 19 : 17), Math.round(d.t), dn ? 16.5 : 15, '#14286e') + chu(x + w / 2, day + 34, d.thu, 14) + chu(x + w / 2, day + 50, nghep(d.ngay), 13.5, '#475467', 500); });
    o += H(o4(309, day - 46, 18, 40), 130, { to: D, w: 2.4 }) + H(o4(313, day - 40, 10, 11), 131, { to: V, w: 1.7, bien: .3 }) + kh([[305, day - 47], [331, day - 48]], 132, 3.4) + H([[327, day - 29], [349, day - 28], [353, day - 18], [350, day - 6], [327, day - 6]], 133, { to: R, w: 2.4 }) + H([[338, day - 29], [336, day - 43], [347, day - 43], [345, day - 29]], 134, { to: DO, w: 2 });
    [[340, 56, 6], [331, 71, 8], [318, 88, 11]].forEach(function (a, k) { o += H(el(a[0], day - a[1], a[2] + 2, a[2], 9), 135 + k, { to: T, tron: 1, w: 2 }); });
    o += H(el(317, day, 7, 7, 9), 140, { to: V, tron: 1, w: 2.2, bien: .5 }) + H(el(341, day, 7, 7, 9), 141, { to: V, tron: 1, w: 2.2, bien: .5 });
    return svg(W, 320, o, nhanSo(ds, 'toa càng cao'));
  }
  /* bánh theo loại */
  function dia(cx, y, s) { return H(el(cx, y, 45, 7, 12), s, { to: T, tron: 1, w: 2.2 }) + H([[cx - 9, y + 7], [cx - 6, y + 20], [cx - 17, y + 26], [cx + 17, y + 26], [cx + 6, y + 20], [cx + 9, y + 7]], s + 1, { to: T, w: 2.2 }); }
  function khucCay(cx, y, s) { return H([[cx - 34, y - 30], [cx + 26, y - 31], [cx + 35, y - 17], [cx + 27, y - 3], [cx - 33, y - 2], [cx - 39, y - 16]], s, { to: L, w: 2.3 }) + H(el(cx + 27, y - 17, 10, 14, 10), s + 1, { to: K, tron: 1, w: 2 }) + kh([[cx + 27, y - 24], [cx + 32, y - 17], [cx + 27, y - 11], [cx + 23, y - 17], [cx + 27, y - 19]], s + 2, 1.7, M, 1) +
    kh([[cx - 28, y - 20], [cx - 12, y - 21]], s + 3) + kh([[cx - 20, y - 11], [cx + 6, y - 11]], s + 4) + H(el(cx - 14, y - 36, 5, 5, 8), s + 5, { to: DO, tron: 1, w: 1.8 }) + H(el(cx - 4, y - 37, 5, 5, 8), s + 6, { to: DO, tron: 1, w: 1.8 }) + thong(cx + 11, y - 30, .85, s + 8); }
  function lat(cx, y, s, m1, m2, tren) { var o = H([[cx - 36, y - 26], [cx + 34, y - 36], [cx + 34, y - 4], [cx - 36, y - 2]], s, { to: m1, w: 2.3 }) + H([[cx - 36, y - 26], [cx + 12, y - 52], [cx + 34, y - 36]], s + 1, { to: m2, w: 2.3 }) + kh([[cx - 34, y - 18], [cx + 33, y - 25]], s + 2, 3, T) + kh([[cx - 34, y - 10], [cx + 33, y - 14]], s + 3, 3, T);
    return o + (tren === 'sao' ? H(sao(cx + 8, y - 54, 11), s + 4, { to: V, w: 1.9, bien: .4 }) : H(el(cx + 8, y - 51, 8, 8, 9), s + 4, { to: DO, tron: 1, w: 2 }) + kh([[cx + 9, y - 59], [cx + 15, y - 68]], s + 5, 1.9)); }
  function banh(ds) {
    var o = '', X = [60, 179, 298], dy = [82, 108, 122];
    o += H([[8, 178], [350, 176], [350, 188], [8, 189]], 1, { to: G, w: 2.4 });
    ds.forEach(function (d, k) { var y = dy[k] - 0; var bh = 176 - (y + 26); if (bh > 3) o += H(o4(X[k] - 36, y + 26, 72, bh), 5 + k, { to: [R, HG, V][k], w: 2.3 }) + (bh > 20 ? chu(X[k], y + 26 + bh / 2 + 8, String(k + 1), 22, '#14286e') : ''); o += dia(X[k], y, 10 + k * 4) + (d.hinh === 'khuc' ? khucCay(X[k], y - 4, 30) : lat(X[k], y - 4, 40 + k * 9, k === 1 ? HG : K, k === 1 ? DO : R, k === 1 ? '' : 'sao')); });
    [[118, 40], [240, 34], [122, 92], [236, 86]].forEach(function (a, k) { o += H(sao(a[0], a[1], 6), 90 + k, { to: V, w: 1.5, bien: .4 }); });
    return svg(358, 194, o, 'Bánh tăng mạnh nhất: ' + ds.map(function (d) { return d.ten; }).join(', '));
  }
  function nguoi(k0) { var o = '', da = [C, R, V, L, HG]; for (var i = 0; i < 10; i++) { var x = 20 + i * 35.3, y = 66 - (i % 3) * 3, q = i < k0, m = q ? da[i % 5] : T; o += H([[x - 12, 84], [x - 11, y - 18 + 10], [x, y - 14], [x + 11, y - 8], [x + 12, 84]], 10 + i, { to: m, w: 2, tron: 0 }) + H(el(x, y - 25, 9.5, 10, 10), 30 + i, { to: q ? K : T, tron: 1, w: 2 }) + '<g fill="' + M + '"><circle cx="' + (x - 3.3) + '" cy="' + (y - 26) + '" r="1.3"/><circle cx="' + (x + 3.3) + '" cy="' + (y - 26) + '" r="1.3"/></g>' + kh([[x - 3, y - 21], [x, y - 19.6], [x + 3, y - 21]], 50 + i, 1.3) + (q ? H([[x, y - 0], [x - 5, y - 5], [x - 2.5, y - 8], [x, y - 5.5], [x + 2.5, y - 8], [x + 5, y - 5]], 70 + i, { to: DO, w: 1.3, bien: .2 }) : ''); } return svg(358, 88, o + kh([[4, 85], [354, 84]], 99, 2.6), 'Khách quen trong mười khách'); }
  function xe() {
    var o = H([[-6, 96], [40, 70], [96, 88], [160, 58], [230, 90], [300, 66], [364, 88], [364, 142], [-6, 142]], 1, { to: L, tron: 1, w: 2.2 }) + H([[-6, 134], [364, 132], [364, 160], [-6, 160]], 2, { to: T, w: 2.4 });
    o += H([[18, 40], [26, 26], [42, 28], [52, 18], [68, 26], [76, 38], [60, 44], [30, 44]], 3, { to: T, tron: 1, w: 2 }) + H([[262, 28], [272, 14], [290, 18], [302, 10], [318, 20], [322, 32], [300, 36], [274, 36]], 4, { to: T, tron: 1, w: 2 });
    o += thong(322, 134, 1.1, 5) + thong(34, 134, .9, 12) + H(o4(278, 104, 26, 28), 16, { to: K, w: 2.1 }) + H([[273, 105], [291, 90], [309, 105]], 17, { to: DO, w: 2.1 }) + H(o4(287, 116, 9, 16), 18, { to: V, w: 1.6, bien: .3 });
    /* thùng bánh chồng */
    [[118, 78, 38, 26, DO], [121, 55, 32, 23, V], [125, 35, 25, 20, HG]].forEach(function (b, k) { o += H(o4(b[0], b[1], b[2], b[3]), 20 + k, { to: b[4], w: 2.2 }) + kh([[b[0] + b[2] / 2, b[1] + 1], [b[0] + b[2] / 2, b[1] + b[3] - 1]], 25 + k, 2, T); }); o += kh([[137, 35], [129, 26], [136, 27], [138, 34], [143, 25], [148, 28], [139, 35]], 29, 2, M, 1);
    o += H([[112, 118], [116, 106], [160, 105], [168, 118], [186, 118], [196, 84], [204, 84], [212, 118], [208, 126], [116, 126]], 30, { to: R, w: 2.5 }) + kh([[199, 86], [196, 76], [207, 73]], 31, 3) + H(el(206, 93, 5, 5, 8), 32, { to: V, tron: 1, w: 1.9 });
    o += H([[162, 104], [160, 76], [170, 66], [181, 74], [184, 104]], 33, { to: C, w: 2.3 }) + kh([[176, 78], [188, 84], [198, 77]], 34, 3) + kh([[178, 104], [186, 116]], 35, 3.4) + H(el(172, 53, 12, 12, 11), 36, { to: K, tron: 1, w: 2.2 }) + H([[159, 52], [160, 40], [172, 35], [184, 41], [185, 50]], 37, { to: D, w: 2.2 }) + '<circle cx="178" cy="54" r="1.7" fill="' + M + '"/>' + kh([[174, 59], [177, 60], [180, 58]], 38, 1.5);
    o += H(el(128, 130, 12, 12, 11), 40, { to: T, tron: 1, w: 2.8 }) + H(el(204, 130, 12, 12, 11), 41, { to: T, tron: 1, w: 2.8 }) + H(el(128, 130, 3, 3, 6), 42, { to: M, tron: 1, w: 1.4 }) + H(el(204, 130, 3, 3, 6), 43, { to: M, tron: 1, w: 1.4 });
    [[66, 92, 100], [58, 104, 104], [72, 80, 116]].forEach(function (a, k) { o += kh([[a[0], a[2]], [a[1], a[2]]], 45 + k, 2.4, T); });
    return svg(358, 154, o, 'Xe giao bánh');
  }
  function thu() { return svg(150, 96, H([[22, 34], [112, 24], [120, 74], [30, 84]], 1, { to: T, w: 2.4 }) + kh([[22, 34], [72, 58], [112, 24]], 2, 2.2) + H([[70, 47], [64, 40], [67, 35], [71, 38], [75, 34], [79, 39]], 3, { to: DO, w: 1.7, bien: .2 }) + kh([[4, 50], [15, 49]], 4, 2.2) + kh([[2, 64], [18, 63]], 5, 2.2) + H(sao(134, 20, 9), 6, { to: V, w: 1.8, bien: .4 }), 'Lá thư'); }
  function cup() { return svg(150, 96, H([[46, 14], [104, 13], [100, 42], [88, 56], [62, 56], [50, 42]], 1, { to: V, w: 2.4 }) + kh([[47, 20], [31, 20], [34, 38], [52, 42]], 2, 2.4, M, 1) + kh([[103, 20], [119, 19], [116, 37], [98, 42]], 3, 2.4, M, 1) + H([[70, 56], [80, 56], [82, 72], [68, 72]], 4, { to: V, w: 2.2 }) + H(o4(56, 72, 38, 13), 5, { to: C, w: 2.2 }) + H(sao(75, 33, 11), 6, { to: T, w: 1.8, bien: .4 }), 'Cúp'); }
  function dem() { return svg(358, 120, H(el(300, 36, 20), 1, { to: K, tron: 1, muc: T, w: 2.2 }) + [[40, 24, 7], [96, 50, 5], [150, 18, 6], [226, 40, 5], [252, 14, 4]].map(function (a, k) { return H(sao(a[0], a[1], a[2]), 5 + k, { to: V, khongVien: 1, bien: .4 }); }).join('') + H([[-6, 96], [60, 84], [140, 96], [220, 84], [300, 95], [364, 86], [364, 126], [-6, 126]], 12, { to: T, tron: 1, muc: T }) + H(o4(98, 62, 40, 32), 13, { to: C, w: 2.3 }) + H([[91, 63], [118, 42], [145, 63]], 14, { to: DO, w: 2.3 }) + H(o4(112, 74, 12, 20), 15, { to: V, w: 1.9, bien: .4 }) + thong(66, 92, 1, 20) + meo(178, 95, 30, .72), 'Đêm yên'); }

  var CSS = '<style>.bct{border-radius:26px;overflow:hidden;background:#FFFDF6;border:2.5px solid #1F3FA8;color:#121619;margin:4px auto 18px;max-width:520px}.bct *{box-sizing:border-box}@font-face{font-family:"Vagabond Sans";font-weight:400;src:url("/assets/vagabond/mau_in/VagabondSans-Regular.otf") format("opentype");font-display:swap}.bct .te{font-family:"Vagabond Sans",var(--ui-font,sans-serif);font-weight:400;line-height:1.05;letter-spacing:.01em;-webkit-text-stroke:.7px currentColor}.bct .ph{padding:22px 18px 4px}.bct .td{font-size:36px;color:#1F3FA8;margin:0 0 6px}.bct .ba{display:grid;grid-template-columns:repeat(3,1fr);gap:8px;text-align:center;padding:8px 0 4px}.bct .so{font-size:30px;font-weight:700;color:#1F3FA8;line-height:1.1}.bct .nho{font-size:13.5px;line-height:1.4;color:#475467}.bct .ten{overflow-wrap:anywhere;font-size:14.5px;font-weight:700;line-height:1.3}.bct .song{height:14px;margin:16px 18px 0;background:none}.bct p{margin:6px 0;font-size:15.5px;line-height:1.5}</style>';
  function song(s) { var p = []; for (var i = 0; i <= 18; i++) p.push([4 + i * 18, 7 + (i % 2 ? 4 : -4)]); return '<div class="song">' + svg(332, 14, kh(p, s, 2, '#1F3FA8', 1)) + '</div>'; }
  var KIEU = { pho: ['#52D8F0', '#14286e', pho, 'Nhà càng cao, bán càng nhiều. Đơn vị: triệu'], vutru: ['#2B4FC7', '#fff', vutru, 'Hành tinh càng to, bán càng nhiều. Đơn vị: triệu'], tau: ['#FFD23F', '#14286e', tau, 'Toa càng cao, bán càng nhiều. Đơn vị: triệu'] };
  function bia(d, k) { var q = KIEU[k]; return '<div style="background:' + q[0] + ';color:' + q[1] + '"><div style="padding:20px 18px 0"><div style="font-size:14px;font-weight:600">' + h(d.khoang) + '</div><div class="te" style="font-size:46px;margin:6px 0 12px">Điểm sáng trong tuần</div><div style="display:flex;flex-direction:row;align-items:baseline;gap:8px;flex-wrap:wrap"><span style="font-size:42px;font-weight:700;line-height:1">' + h(d.dt) + '</span><span style="font-size:19px;font-weight:700">triệu</span></div><div style="font-size:15px;font-weight:600;margin-top:6px">' + h(d.so_voi || 'Tuần trước chưa có số để so') + '</div></div>' + q[2](d.ngay, d.dinh) + '<div style="padding:' + (k === 'vutru' ? '4px' : '9px') + ' 18px 13px;font-size:13.5px;font-weight:500;background:' + (k === 'vutru' ? q[0] : '#fff') + ';color:' + (k === 'vutru' ? '#fff' : '#475467') + '">' + h(q[3]) + '</div></div>'; }
  function nut(t, mo) { return '<div style="padding:12px 18px 18px;background:#FFFDF6"><button type="button" data-dstmo="' + (mo ? 1 : 0) + '" aria-expanded="' + !mo + '" style="width:100%;min-height:50px;border:0;border-radius:16px;background:#1F3FA8;color:#fff;font:700 16px/1.2 var(--ui-font,sans-serif);margin:0;cursor:pointer">' + h(t) + '</button></div>'; }
  function the(mau, hinh, so, ten, nho) { return '<div style="background:' + mau + ';border-radius:20px;padding:12px 12px 14px"><div style="max-width:170px">' + hinh + '</div><div class="so">' + h(so) + '</div><div class="ten">' + h(ten) + '</div>' + (nho ? '<div class="nho">' + h(nho) + '</div>' : '') + '</div>'; }
  /* Phần nào tuần đó không có gì thì bỏ hẳn, không vẽ khung rỗng. */
  function than(d) {
    var ph = [], so = money, v = d.viec || [], cau = CC_CAU_RA[d.tuan % CC_CAU_RA.length];
    function mot(t, c) { return '<div class="ph"><div class="te td">' + h(t) + '</div>' + c + '</div>'; }
    if ((d.banh || []).length) ph.push(mot('Bánh tăng mạnh nhất', '<div class="nho">Xếp theo tiền bán tăng thêm so với tuần trước</div>' + banh(d.banh) + '<div class="ba">' + d.banh.map(function (b) { return '<div style="min-width:0"><div class="so">' + h(so(b.sl)) + '</div><div class="ten">' + h(b.ten) + '</div><div class="nho">' + h('tuần trước ' + so(b.cu)) + '</div></div>'; }).join('') + '</div>'));
    var kh1 = d.khen ? '<div style="display:flex;flex-direction:row;align-items:flex-end;gap:4px;margin:6px 0 2px"><div style="flex:none;width:92px">' + svg(92, 92, meo(42, 86, 60, 1.35), 'Con mèo') + '</div><div style="flex:1;min-width:0;border:2.4px solid #1F3FA8;border-radius:22px 20px 24px 5px;background:#fff;padding:13px 15px;margin-bottom:22px"><div style="font-size:' + (d.khen.length > 60 ? 16 : 21) + 'px;font-weight:700;line-height:1.35;overflow-wrap:anywhere">“' + h(d.khen) + '”</div><div class="nho" style="margin-top:3px">Khách viết trên Google</div></div></div>' : '';
    if (d.sao) kh1 += '<div aria-hidden="true" style="display:flex;flex-direction:row;margin:2px -2px 2px">' + Array.apply(0, Array(Math.min(10, d.sao))).map(function (_, i) { return '<div style="flex:1;min-width:0;max-width:42px">' + ccSaoTay(i).replace('width="42" height="42"', 'width="100%"') + '</div>'; }).join('') + '</div><p><b>' + h(so(d.sao) + ' đánh giá 5 sao') + '</b>' + h(', tuần trước ' + so(d.sao_cu) + '.' + (d.gg_het ? (d.gg > 1 ? ' Cả ' + so(d.gg) + ' đánh giá đều đã được trả lời.' : ' Đã trả lời khách.') : '')) + '</p>';
    if (d.khach) kh1 += '<div style="height:12px"></div>' + nguoi(d.quen10) + '<p style="margin-top:10px"><b>' + h(so(d.khach) + ' khách mua') + '</b>' + h(', tuần trước ' + so(d.khach_cu) + '.' + (d.quen10 ? ' Cứ 10 khách thì khoảng ' + d.quen10 + ' người là khách quen.' : '')) + '</p>';
    if (kh1) ph.push(mot('Khách khen, khách quay lại', kh1));
    if (d.giao) ph.push('<div class="ph"><div class="te td">Bánh tới tay khách</div></div><div style="background:#52D8F0;margin-top:6px;border-top:2.4px solid #1F3FA8;border-bottom:2.4px solid #1F3FA8">' + xe() + '</div><div style="padding:12px 18px 0"><div style="display:flex;flex-direction:row;align-items:baseline;gap:8px"><span class="so" style="font-size:40px">' + h(so(d.giao)) + '</span><b style="font-size:17px">đơn đã giao xong</b></div><p>' + h('Tuần trước ' + so(d.giao_cu) + '. Riêng ngày ' + d.giao_ngay + ' giao xong ' + so(d.giao_dinh) + ' đơn.') + '</p></div>');
    var o = [];
    if (d.tin) o.push(the('#FFE3EA', thu(), so(d.tin), 'tin Sales trả lời khách', d.tin_cu ? 'Tuần trước ' + so(d.tin_cu) : 'Trả lời ngay trong Madeleine'));
    if (v.length) o.push(the('#DDF7E4', cup(), v[0].xong + '/' + v[0].tong, 'việc trong ca của ' + v[0].bo_phan, v[1] ? v[1].bo_phan + ' làm xong ' + v[1].xong + '/' + v[1].tong : ''));
    if (o.length) ph.push(mot('Đội mình làm được', '<div style="display:grid;grid-template-columns:repeat(' + o.length + ',minmax(0,1fr));gap:10px;margin-top:6px">' + o.join('') + '</div>'));
    return ph.map(function (x, i) { return (i ? song(i * 2 + 1) : '') + x; }).join('') +
      '<div style="background:#2B4FC7;color:#fff;margin-top:22px"><div style="padding:22px 18px 0"><div class="te" style="font-size:36px">Nhìn lại</div>' + (d.nhin || []).map(function (c) { return '<p style="color:#fff">' + h(c) + '</p>'; }).join('') + '<div style="font-size:18px;font-weight:600;line-height:1.45;margin-top:14px">“' + h(cau.c) + '”</div><div style="font-size:13.5px;margin-top:3px">' + h(cau.tg) + '</div></div>' + dem() + '</div>';
  }
  return { cho: cho, ve: function (d, het) { return CSS + '<div class="bct" data-bct="' + h(d.kieu) + '">' + bia(d, KIEU[d.kieu] ? d.kieu : 'pho') + (het ? than(d) + nut('Thu gọn', 0) : nut('Xem cả tuần', 1)) + '</div>'; } };
})();
/* Khối trên màn Hôm nay của giám đốc, không phải màn mới (anh Việt 30/12/2026). Thứ Sáu đứng đầu màn; ngày khác nhường
   chỗ cho Anh cần quyết, đứng ngay dưới. */
var dstMo = 0;
function dstThuSau(luc) { var m = /^(\d+)-(\d+)-(\d+)/.exec(String(luc || '')); return !!m && new Date(+m[1], m[2] - 1, +m[3], 12).getDay() === 5; }
function dstKhoi(d) {
  if (!d) return '';
  if (d.dang_tinh) return hngdTieuDe('Điểm sáng trong tuần') + '<div class="card" style="padding:14px 16px;font-size:14px;color:#475467">Máy đang tính lần đầu sau khi cập nhật. Mở lại màn này sau vài phút.</div>';
  return '<div id="hngdDst" style="margin-top:12px">' + DST_BUT.ve(d, dstMo) + '</div>';
}
function dstBam(t) {
  var b = t.closest('[data-dstmo]'), o = document.getElementById('hngdDst');
  if (!b || !o) return false;
  dstMo = +b.dataset.dstmo;
  o.innerHTML = DST_BUT.ve((hngdKq || {}).diem_sang, dstMo);
  if (!dstMo) o.scrollIntoView({ block: 'start' });
  return true;
}
function hngdVe() {
  var kq = hngdKq || {}, d = kq.dau || {}, c = kq.cho_anh || {};
  var ds = dstKhoi(kq.diem_sang), sau = dstThuSau(kq.luc);
  var html = '<div class="hngd" style="padding-bottom:24px"><style>.hngd .btn{width:auto!important;margin:0!important;padding-left:16px!important;padding-right:16px!important;flex:none!important}</style>' +
    '<div style="font-size:13px;color:var(--ui-text-2,#475467);margin:0 4px 10px">' + h(hngdNgay() + ' · số đọc lúc ' + String(kq.luc || '').slice(11, 16)) + '</div>' +
    (sau ? ds : '') + hngdBaSo(d) +
    '<div id="hngdCa">' + hngdTieuDe('Anh cần quyết (' + (c.tong || 0) + ')', 'Chỉ việc tới lượt anh bấm, kèm đề xuất nên làm gì') + hngdChoAnh(c) + '</div>' + (sau ? '' : ds) +
    '<div id="hngdSales">' + hslKhoi() + '</div>' +
    '<div id="hngdZalo">' + hzlKhoi() + '</div>' +
    '<div id="hngdThu">' + hthKhoi() + '</div>' +
    hngdBonSo(kq.bon_so) +
    hngdTieuDe('Sức khoẻ hệ thống', 'Máy tự kiểm mỗi 15 phút. Hết lỗi thì tự đóng') + hngdSucKhoe(kq.suc_khoe) +
    '<div id="hngdBp">' + hngdTieuDe('Bộ phận', 'Số lấy từ đúng màn của bộ phận. Bấm một dòng để mở màn đó') + hngdBoPhan(kq.bo_phan) + '</div>' +
    hngdTieuDe('Chi phí AI hôm nay', 'Mỗi lần máy gọi AI đều ghi tốn bao nhiêu, cho việc gì') + hngdAi(kq.chi_phi_ai) + '</div>';
  var k = frame('Hôm nay của giám đốc', html);
  k.onclick = hngdBam;
  k.onkeydown = function (e) { if (e.key === 'Enter' && e.target.id === 'hthQ') { e.preventDefault(); return hthTim(); } if ((e.key === 'Enter' || e.key === ' ') && e.target.closest('[data-phim]')) { e.preventDefault(); hngdBam(e); } };
}
async function hngdLuuTran(bat) {
  var o = document.getElementById('hngdUsd'), a = (hngdKq || {}).chi_phi_ai || {};
  var so = o ? String(o.value || '').trim() : '';
  if (bat == null) bat = a.bat;
  try {
    hngdKq.chi_phi_ai = await api('vagabond.chi_phi_ai.luu_tran', { bat: bat ? 1 : 0, usd: so });
    toast(bat ? 'Đã lưu trần ' + hngdUsd(hngdKq.chi_phi_ai.tran) + ' USD mỗi ngày' : 'Đã tắt trần chi AI');
  } catch (e) { toast(errMsg(e), 5000); }
  hngdVe();
}
function hngdBam(e) {
  var t = e.target;
  var z = t.closest('[data-hzlmo]');
  if (z) return hzlMo(+z.dataset.hzlmo);
  if (t.closest('[data-hzlcai]')) return hzlCai();
  if (t.closest('[data-hzltai]')) return hzlTai();
  var zh = t.closest('[data-hzhmo]');
  if (zh) return hzhMo(zh.dataset.hzhmo);
  if (t.closest('[data-hzhca]')) return hzhDuyetCa();
  if (t.closest('[data-hzlhet]')) { hzlHet = 1; return hzlVe(); }
  if (t.closest('[data-hzlhet2]')) { hzlHet2 = 1; return hzlVe(); }
  if (dstBam(t)) return;
  if (hthBam(t)) return;
  var sl = t.closest('[data-hslche]');
  if (sl) return hslDoi(sl.dataset.hslche);
  sl = t.closest('[data-hslcot]');
  if (sl) { hslCot = sl.dataset.hslcot; return hslVe(); }
  sl = t.closest('[data-hslviec]');
  if (sl) { var mv = sl.dataset.hslviec; return go(function () { return scrViecGoiY(mv); }); }
  sl = t.closest('[data-hslmo]');
  if (sl) { location.href = sl.dataset.hslmo; return; }
  var v = t.closest('[data-hngdvcl]');
  if (v) { var vx = ((hngdKq || {}).cho_anh || {}).ds[+v.dataset.hngdvcl]; return vx && vx.kieu === 'ra' ? go(scrRaHoSo) : vclMo(vx); }
  var g = t.closest('[data-hngdgo]');
  if (g) return vgbGo(g.dataset.hngdgo);
  var cu = t.closest('[data-hngdcuon]');
  if (cu) { var bp = document.getElementById(cu.dataset.hngdcuon === 'ca' ? 'hngdCa' : 'hngdBp'); if (bp) bp.scrollIntoView({ behavior: 'smooth' }); return; }
  if (t.closest('[data-hngdtran]')) return hngdLuuTran(!(+((hngdKq || {}).chi_phi_ai || {}).bat));
  if (t.closest('[data-hngdluu]')) return hngdLuuTran(1);
  if (t.closest('[data-hngdxem]')) return hngdDaXem();
  if (t.closest('[data-hngdthu]')) return go(scrHomNayGd, true);
}
async function scrHomNayGd() {
  frame('Hôm nay của giám đốc', ccCho('Đang gom việc của anh...'));
  try { hngdKq = await api('vagabond.hom_nay_gd.tong_hop', {}); }
  catch (e) { var k0 = frame('Hôm nay của giám đốc', ccLoi(errMsg(e), 'data-hngdthu="1"')); k0.onclick = hngdBam; return; }
  hngdZl = null; hzlHet = 0; hzlHet2 = 0; hzhKhung = null; hthDl = null; hthHet = 0; hngdSl = null; dstMo = 0;
  hngdVe();
  hslTai();
  hzlTai();
  hthTai();
}

/* ===== v1213 Thư của giám đốc (anh Việt 29/12/2026 "em cho anh chỗ nhập mật khẩu, em đọc luôn"). Khối của màn Hôm nay,
   cạnh Tin Zalo, chỉ chủ hộp thư thấy. Máy chủ: vagabond.thu_gd (chỉ đọc, không gửi, không xoá, không lưu thư). ===== */
var hthDl = null, hthHet = 0, HTH_DAU = 4;
var HTH_CHIP = { xu_ly: ['Cần xử lý', 'r'], chua_ro: ['Chưa tóm tắt', 'y'], nen_doc: ['Nên đọc', 'b'] };
async function hthTai() {
  var con = vgbManNay();
  try { hthDl = await api('vagabond.thu_gd.cho_man', {}); } catch (e) { hthDl = { hong: errMsg(e) }; }
  if (con()) hthVe();
}
function hthVe() { var o = document.getElementById('hngdThu'); if (o) vgbVeGiuO(o, hthKhoi()); }
function hthDong(x, attr, i) {
  return '<div role="button" tabindex="0" data-phim="1" ' + attr + '="' + i + '" style="display:flex;flex-direction:row;align-items:center;gap:10px;min-height:60px;padding:10px 0;cursor:pointer;' + (i ? 'border-top:1px solid #f2f4f7' : '') + '">' +
    '<div style="flex:1;min-width:0"><div style="display:flex;flex-direction:row;align-items:center;gap:8px"><div style="flex:1;min-width:0;font-size:15px;font-weight:700;color:var(--ui-ink,#101828);overflow-wrap:anywhere">' + h(x.ten) + '</div>' + (HTH_CHIP[x.muc] ? ccChip(HTH_CHIP[x.muc][0], HTH_CHIP[x.muc][1]) : '') + '</div>' +
    '<div style="font-size:14px;color:#344054;overflow-wrap:anywhere">' + h(x.tom_tat || x.tieu_de) + '</div>' +
    '<div style="font-size:13px;color:var(--ui-text-2,#475467);overflow-wrap:anywhere">' + h([hzlLuc(x.luc), x.muc_thu || (x.spam ? 'Spam' : ''), x.tom_tat ? x.tieu_de : ''].filter(Boolean).join(' · ')) + '</div></div>' +
    '<span aria-hidden="true" style="color:#475467;flex:none">›</span></div>';
}
function hthKhoi() {
  var z = hthDl;
  if (!z) return '';
  var the = function (t, mau) { return '<div style="font-size:14px;color:' + (mau || '#344054') + ';padding:10px 0">' + h(t) + '</div>'; };
  var nut = function (attr, t) { return '<button type="button" class="btn gh" ' + attr + '="1" style="min-height:44px;margin:4px 0 12px!important">' + h(t) + '</button>'; };
  var ds = z.ds || [], can = ds.filter(function (x) { return x.muc === 'xu_ly'; }).length;
  var dau = hngdTieuDe(can ? 'Thư cần xử lý (' + can + ')' : 'Thư của giám đốc', 'Chỉ chủ hộp thư thấy phần này. Hệ thống chỉ đọc, không gửi, không xoá'), mo = dau + '<div class="card" style="padding:4px 16px">';
  if (z.hong) return mo + the(z.hong, '#b42318') + nut('data-hthtai', 'Tải lại') + '</div>';
  if (z.khai || !+z.bat) return mo + the('Nối hộp thư để hệ thống đọc thư mới mỗi sáng, tóm tắt thư cần xử lý và tìm thư cũ ngay tại đây.') + nut('data-hthcai', 'Nối hộp thư') + '</div>';
  var con = ds.length - HTH_DAU;
  var than = !z.luc ? (z.loi ? '' : the('Đang đọc và tóm tắt lần đầu, khoảng một phút.')) : ds.length ? ds.slice(0, hthHet ? ds.length : HTH_DAU).map(function (x, i) { return hthDong(x, 'data-hthmo', i); }).join('') +
    (con > 0 && !hthHet ? nut('data-hthhet', 'Xem ' + con + ' thư nữa') : '') : the('Không có thư mới nào cần đọc.');
  var phu = z.luc ? 'Thư từ ' + hzlLuc(z.tu) + ' tới ' + hzlLuc(z.luc) + (+z.de_biet ? '. Đã bỏ qua ' + z.de_biet + ' thư quảng cáo, thông báo tự động' : '') + (+z.bo ? '. Còn ' + z.bo + ' thư cũ hơn chưa tóm tắt' : '') : '';
  return mo + (z.loi ? the(z.loi, '#b42318') : '') + '<div style="display:flex;flex-direction:row;align-items:center;gap:8px;padding:8px 0"><input id="hthQ" type="text" data-tim-enter="1" enterkeyhint="search" maxlength="80" aria-label="Tìm trong hộp thư" placeholder="Tìm cả hộp thư, Spam" style="flex:1;min-width:0;min-height:44px;font-size:16px;padding:0 12px;border:1px solid #d0d5dd;border-radius:12px;box-sizing:border-box">' +
    '<button type="button" class="btn" data-hthtim="1" style="min-height:44px">Tìm</button></div>' + than +
    '<div style="border-top:1px solid #f2f4f7;padding-top:8px"><div style="font-size:13px;color:var(--ui-text-2,#475467);padding-bottom:6px;overflow-wrap:anywhere">' + h(phu) + '</div><div style="display:flex;flex-direction:row;gap:8px">' + nut('data-hthlai', 'Đọc lại ngay') + nut('data-hthcai', 'Cài đặt') + '</div></div></div>';
}
async function hthGoi(ham, dl) {
  busy(true);
  try { return await api('vagabond.thu_gd.' + ham, dl); }
  catch (e) { toast(errMsg(e), 6000); return null; }
  finally { busy(false); }
}
/* Lượt tóm tắt chạy nền: hỏi lại vài lần cho tới khi có bản mới, rời màn thì thôi. */
function hthCho(cu, lan) {
  var con = vgbManNay();
  setTimeout(async function () {
    if (!con()) return;
    var d;
    try { d = await api('vagabond.thu_gd.cho_man', {}); } catch (e) { d = null; }
    if (!con()) return;
    if (d) { hthDl = d; hthVe(); }
    if (lan > 1 && !(d && (d.luc !== cu || d.loi || !+d.bat))) hthCho(cu, lan - 1);
  }, 20000);
}
async function hthTim() {
  var o = document.getElementById('hthQ'), q = o ? String(o.value || '').trim() : '';
  if (q.length < 2) return toast('Gõ ít nhất hai chữ cái để tìm');
  var con = vgbManNay(), r = await hthGoi('tim', { q: q });
  if (!r || !con()) return;
  var ghi = r.ds.length ? (r.tong > r.ds.length ? r.ds.length + ' thư mới nhất trong ' + r.tong + ' thư có chữ này' : r.tong + ' thư có chữ này') : 'Không có thư nào có chữ này, đã tìm cả Spam và Thùng rác';
  if (!+r.het) ghi = (r.ds.length ? ghi : 'Chưa thấy thư nào có chữ này') + '. Hộp thư lớn nên chưa tìm hết, gõ chữ khác cụ thể hơn';
  hzlHop('Tìm: ' + r.q, '<div style="font-size:14px;color:#475467">' + h(ghi + '.') + '</div><div>' + r.ds.map(function (x, i) { return hthDong(x, 'data-hthkq', i); }).join('') + '</div>', '', function (e) {
    var d = e.target.closest('[data-hthkq]');
    if (d) return hthMo(r.ds[+d.dataset.hthkq]);
  });
}
async function hthMo(x) {
  if (!x) return;
  var con = vgbManNay(), t = await hthGoi('xem', { tm: x.tm, uid: x.uid });
  if (!t || !con()) return;
  var phu = 'font-size:13px;color:#475467;overflow-wrap:anywhere';
  hzlHop(t.tieu_de, '<div><div style="font-size:15px;font-weight:700;color:#101828;overflow-wrap:anywhere">' + h(t.ten) + '</div><div style="' + phu + '">' + h(t.dia_chi) + '</div><div style="' + phu + '">' + h([hzlLuc(t.luc), t.muc_thu].filter(Boolean).join(' · ')) + '</div></div>' +
    (+t.spam ? '<div style="font-size:13px;color:#93370d;background:#fffaeb;border-radius:12px;padding:8px 10px">Thư nằm ở mục Spam. Xem kỹ địa chỉ gửi trước khi làm theo.</div>' : '') +
    '<div style="font-size:15px;line-height:1.5;color:#101828;white-space:pre-line;overflow-wrap:anywhere;border-top:1px solid #f2f4f7;padding-top:12px">' + h(t.chu || 'Thư không có chữ, chỉ có ảnh hoặc tệp.') + '</div>' +
    ((t.tep || []).length ? '<div style="border-top:1px solid #f2f4f7;padding-top:10px;' + phu + '">' + h('Tệp đính kèm, mở ở ứng dụng thư: ' + t.tep.join(', ')) + '</div>' : ''), '', function () { });
}
function hthCai() {
  var z = hthDl || {}, o = 'width:100%;box-sizing:border-box;min-height:44px;font-size:16px;padding:0 12px;border:1px solid #d0d5dd;border-radius:12px', nhan = 'display:block;font-size:14px;font-weight:700;color:#344054;margin-bottom:6px';
  var than = '<div><label for="hthDia" style="' + nhan + '">Địa chỉ hộp thư</label><input id="hthDia" type="email" inputmode="email" autocomplete="off" autocapitalize="off" spellcheck="false" placeholder="ten@tenmien.com" value="' + h(z.dia_chi || '') + '" style="' + o + '"></div>' +
    '<div><label for="hthMk" style="' + nhan + '">Mật khẩu hộp thư</label><input id="hthMk" type="password" autocomplete="new-password" placeholder="' + (+z.bat ? 'Đã lưu, chỉ nhập khi đổi mật khẩu' : 'Nhập mật khẩu') + '" style="' + o + '"><div style="font-size:13px;color:#475467;margin-top:4px">Lưu xong không ai xem lại được.</div></div>' +
    '<div style="font-size:13px;color:#93370d;background:#fffaeb;border-radius:12px;padding:8px 10px">Khi bật, phần đầu của thư mới gửi cho AI để tóm tắt. Hệ thống không lưu thư, chỉ lưu bản tóm tắt gần nhất.</div>';
  var ban = 0;
  hzlHop('Nối hộp thư', than, (+z.bat ? '<button type="button" class="btn gh" data-hthtat="1">Tắt</button>' : '') + '<button type="button" class="btn" data-hthluu="1">Lưu và bật</button>', async function (e, s) {
    var tat = e.target.closest('[data-hthtat]');
    if (ban || (!tat && !e.target.closest('[data-hthluu]'))) return;
    ban = 1;
    try {
      if (tat && !(await confirmSheet('Tắt đọc thư?', 'Hệ thống xoá mật khẩu và bản tóm tắt. Thư trong hộp thư giữ nguyên.', 'Tắt'))) return;
      var m = await hthGoi(tat ? 'tat' : 'luu', tat ? {} : { dia_chi: document.getElementById('hthDia').value, mat_khau: document.getElementById('hthMk').value });
      if (!m) return;
      hthDl = m; hthVe(); s.dong();
      toast(tat ? 'Đã tắt, đã xoá mật khẩu' : 'Đã nối hộp thư. Bản tóm tắt có sau khoảng một phút', 5000);
      if (!tat) hthCho(m.luc, 6);
    } finally { ban = 0; }
  });
}
function hthBam(t) {
  var x = t.closest('[data-hthmo]');
  if (x) { hthMo(((hthDl || {}).ds || [])[+x.dataset.hthmo]); return true; }
  if (t.closest('[data-hthtim]')) { hthTim(); return true; }
  if (t.closest('[data-hthcai]')) { hthCai(); return true; }
  if (t.closest('[data-hthtai]')) { hthTai(); return true; }
  if (t.closest('[data-hthhet]')) { hthHet = 1; hthVe(); return true; }
  if (t.closest('[data-hthlai]')) { hthLai(); return true; }
  return false;
}
async function hthLai() {
  var cu = (hthDl || {}).luc, r = await hthGoi('doc_lai', {});
  if (r) { toast('Đang đọc lại, có sau khoảng một phút', 4000); hthCho(cu, 6); }
}

/* ===== v1192 Tin Zalo chờ giám đốc (anh Việt 29/12/2026). Khối của màn Hôm nay, chỉ chủ số Zalo thấy.
   Máy chủ: vagabond.zalo_gd (đọc qua Pancake mỗi phút, soạn sẵn; chat nhân viên đã chọn thì máy tự trả lời, còn lại bấm Gửi mới gửi; không vào Madeleine). ===== */
var hngdZl = null, hzlHet = 0, hzlHet2 = 0, HZL_DAU = 3;
var HZL_CHIP = { 'Đang gửi': ['Đang gửi', 'b'], 'Chưa rõ': ['Chưa rõ đã gửi', 'r'] };
function hzlChip(x) { var c = HZL_CHIP[x.tt] || (+x.tu ? ['Sắp tự gửi', 'g'] : null) || (x.muc === 'quyet' ? ['Cần quyết', 'r'] : ['Chờ trả lời', 'y']); return ccChip(c[0], c[1]); }
function hzlLuc(s) { s = String(s || ''); return s.slice(11, 16) + (s.slice(0, 10) === today() ? '' : ' ngày ' + dmy(s.slice(0, 10)).slice(0, 5)); }
async function hzlTai() {
  var con = vgbManNay();
  try { hngdZl = await api('vagabond.zalo_gd.cho_man', {}); } catch (e) { hngdZl = { loi: errMsg(e) }; }
  if (con()) { hzlVe(); hzhDo(con); }
}
function hzlVe() { var o = document.getElementById('hngdZalo'); if (o) o.innerHTML = hzlKhoi(); }
function hzlDong(x, i) {
  return '<div role="button" tabindex="0" data-phim="1" data-hzlmo="' + i + '" style="display:flex;flex-direction:row;align-items:center;gap:10px;min-height:60px;padding:10px 0;cursor:pointer;' + (i ? 'border-top:1px solid #f2f4f7' : '') + '">' +
    '<div style="flex:1;min-width:0"><div style="display:flex;flex-direction:row;align-items:center;gap:8px"><div style="flex:1;min-width:0;font-size:15px;font-weight:700;color:var(--ui-ink,#101828);overflow-wrap:anywhere">' + h(x.ten) + '</div>' + hzlChip(x) + '</div>' +
    '<div style="font-size:14px;color:#344054;overflow-wrap:anywhere">' + h(x.tom_tat || (x.tin.length ? x.tin[x.tin.length - 1].chu.slice(0, 90) : '')) + '</div>' +
    '<div style="font-size:13px;color:var(--ui-text-2,#475467)">' + h([x.nhom ? 'Nhóm' : '', hzlLuc(x.luc), x.tt !== 'Chờ duyệt' ? '' : x.soan ? 'Đã soạn câu trả lời' : 'Chưa soạn được'].filter(Boolean).join(' · ')) + '</div></div>' +
    '<span aria-hidden="true" style="color:#475467;flex:none">›</span></div>';
}
function hzlKhoi() {
  var z = hngdZl;
  if (!z) return '';
  var the = function (t, mau) { return '<div style="font-size:14px;color:' + (mau || '#344054') + ';padding:10px 0">' + h(t) + '</div>'; };
  var nut = function (t) { return '<button type="button" class="btn gh" data-hzlcai="1" style="min-height:44px;margin:4px 0 12px!important">' + h(t) + '</button>'; };
  var ds = z.ds || [], dau = hngdTieuDe(ds.length ? 'Tin Zalo chờ trả lời (' + ds.length + ')' : 'Tin Zalo chờ trả lời', +z.nv ? 'Chỉ chủ số Zalo thấy. Máy tự trả lời ' + z.nv + ' chat nhân viên, còn lại bấm Gửi' : 'Chỉ chủ số Zalo thấy. Bấm Gửi thì tin mới đi');
  if (z.loi) return dau + '<div class="card" style="padding:4px 16px">' + the(z.loi, '#b42318') + '<button type="button" class="btn gh" data-hzltai="1" style="min-height:44px;margin:4px 0 12px!important">Tải lại</button></div>';
  if (z.khai) return dau + '<div class="card" style="padding:4px 16px">' + the('Nối Zalo của giám đốc qua Pancake để hệ thống đọc tin, soạn sẵn câu trả lời.') + nut('Nối Zalo') + '</div>';
  var hong = z.bat && z.tt && z.tt.luc && !+z.tt.ok ? the(z.tt.chu, '#b42318') : '';
  var con = ds.length - HZL_DAU;
  var than = ds.length ? ds.slice(0, hzlHet ? ds.length : HZL_DAU).map(hzlDong).join('') + (con > 0 && !hzlHet ? '<button type="button" class="btn gh" data-hzlhet="1" style="min-height:44px;margin:4px 0 12px!important">' + h('Xem ' + con + ' cuộc nữa') + '</button>' : '')
    : the(z.bat ? 'Không có tin nào đang chờ.' : 'Đang tắt, hệ thống không đọc tin Zalo.');
  return dau + '<div class="card" style="padding:4px 16px">' + hong + than + '<div style="border-top:1px solid #f2f4f7;display:flex;flex-direction:row;align-items:center;gap:8px;padding-top:8px"><div style="flex:1;min-width:0;font-size:13px;color:var(--ui-text-2,#475467);padding-bottom:8px">' +
    h(z.bat ? (z.tt && z.tt.luc ? 'Đọc lần cuối ' + hzlLuc(z.tt.luc) : 'Chờ lượt đọc đầu tiên, khoảng một phút') : '') + '</div>' + nut('Cài đặt') + '</div></div>' + hzhKhoi(z) + hzlDaGui(z);
}
/* Tin máy tự gửi, mới nhất trước: để chủ biết câu nào không phải mình gõ. */
function hzlDaGui(z) {
  var ds = z.da_gui || [], xem = hzlHet2 ? ds : ds.slice(0, 2), con = ds.length - xem.length;
  if (!ds.length) return '';
  return hngdTieuDe('Máy đã tự gửi', 'Trả lời nhân viên và tin báo việc, mới nhất ở trên') + '<div class="card" style="padding:4px 16px">' + xem.map(function (x, i) {
    return '<div style="padding:10px 0;' + (i ? 'border-top:1px solid #f2f4f7' : '') + '"><div style="display:flex;flex-direction:row;gap:8px;font-size:14px"><div style="flex:1;min-width:0;font-weight:700;color:#101828;overflow-wrap:anywhere">' + h(x.ten) + '</div><div style="flex:none;font-size:13px;color:#475467">' + h(hzlLuc(x.luc)) + '</div></div>' +
      '<div style="font-size:14px;color:#344054;white-space:pre-line;overflow-wrap:anywhere">' + h(x.chu) + '</div></div>';
  }).join('') + (con > 0 ? '<button type="button" class="btn gh" data-hzlhet2="1" style="min-height:44px;margin:4px 0 12px!important">' + h('Xem ' + con + ' tin nữa') + '</button>' : '') + '</div>';
}
function hzlHop(tua, than, chan, bam) {
  var s = hopKhung(tua, '<style>.hzl .btn{width:auto!important;margin:0!important;min-height:44px;flex:1}</style><div class="hzl" style="display:flex;flex-direction:column;gap:12px">' + than + '</div>' + (chan ? '<div class="hzl" style="display:flex;flex-direction:row;gap:8px;margin-top:14px">' + chan + '</div>' : ''), '');
  s.box.onclick = function (e) { if (e.target.closest('.x')) return s.dong(); return bam(e, s); };
  s.ov.onclick = function (e) { if (e.target === s.ov) s.dong(); };
  return s;
}
/* Một lời gọi có đổi dữ liệu: khoá nút cho tới khi máy chủ trả lời, xong thì vẽ lại khối. */
async function hzlGoi(s, ham, dl) {
  var goc = ham.indexOf('.') < 0 ? 'vagabond.zalo_gd.' : 'vagabond.';
  if (s.ban) return null;
  s.ban = 1; s.box.querySelectorAll('button').forEach(function (b) { b.disabled = true; });
  try { return await api(goc + ham, dl); }
  catch (e) { toast(errMsg(e), 6000); return null; }
  finally { s.ban = 0; s.box.querySelectorAll('button').forEach(function (b) { b.disabled = false; }); }
}
function hzlMo(i) {
  var x = ((hngdZl || {}).ds || [])[i];
  if (!x) return;
  var bao = x.loi || (+x.tu ? 'Máy sẽ tự gửi câu dưới đây, trong khoảng 7 giờ tới 22 giờ. Muốn sửa thì sửa rồi bấm Gửi.' : x.tt === 'Chưa rõ' ? 'Chưa rõ tin đã tới chưa. Mở Zalo kiểm lại. Trả lời trên Zalo xong thì cuộc này tự hết.' : x.tt === 'Đang gửi' ? 'Tin đang gửi. Tải lại màn sau một phút.' : '');
  var than = '<div style="display:flex;flex-direction:column;gap:8px">' + x.tin.map(function (t) {
    return '<div style="align-self:' + (t.ra ? 'flex-end' : 'flex-start') + ';max-width:88%;border-radius:14px;padding:8px 12px;background:' + (t.ra ? '#ecfdf3' : '#f2f4f7') + '">' +
      (t.ra || !x.nhom ? '' : '<div style="font-size:13px;font-weight:700;color:#475467">' + h(t.ai) + '</div>') +
      '<div style="font-size:15px;color:#101828;white-space:pre-line;overflow-wrap:anywhere">' + h(t.chu) + '</div></div>';
  }).join('') + '</div>' + (bao ? '<div style="font-size:14px;color:#b42318">' + h(bao) + '</div>' : '');
  var duoc = x.tt === 'Chờ duyệt';
  if (duoc) than += '<div><label for="hzlSoan" style="display:block;font-size:14px;font-weight:700;color:#344054;margin-bottom:6px">Câu trả lời, sửa được trước khi gửi</label>' +
    '<textarea id="hzlSoan" rows="4" maxlength="2000" placeholder="Hệ thống chưa soạn được, gõ câu trả lời" style="width:100%;box-sizing:border-box;font-size:16px;line-height:1.45;padding:10px 12px;border:1px solid #d0d5dd;border-radius:12px">' + h(x.soan) + '</textarea></div>';
  than += '<button type="button" data-hzltat="1" style="align-self:flex-start;min-height:44px;border:0;background:none;padding:0;font-size:14px;color:#475467;text-decoration:underline;cursor:pointer">Không đọc cuộc này nữa</button>';
  var s = hzlHop(x.ten, than, '<button type="button" class="btn gh" data-hzlbo="1">Không trả lời</button>' + (duoc ? '<button type="button" class="btn" data-hzlgui="1">Gửi</button>' : ''), async function (e, s) {
    if (e.target.closest('[data-hzlgui]')) {
      var r = await hzlGoi(s, 'gui', { ma: x.ma, dau: x.dau, chu: (document.getElementById('hzlSoan') || {}).value || '' });
      if (!r) return;
      hngdZl = r.man; hzlVe(); s.dong();
      return toast(+r.ok ? 'Đã gửi' : r.bao, +r.ok ? 2500 : 7000);
    }
    var tat = e.target.closest('[data-hzltat]');
    if (!tat && !e.target.closest('[data-hzlbo]')) return;
    if (tat && !(await confirmSheet('Không đọc cuộc này nữa?', 'Hệ thống xoá nội dung đã đọc và không đọc cuộc chat này nữa. Mở lại ở Cài đặt của phần Tin Zalo.', 'Không đọc nữa'))) return;
    var m = await hzlGoi(s, 'bo_qua', { ma: x.ma, dau: x.dau, khong_doc: tat ? 1 : 0 });
    if (m) { hngdZl = m; hzlVe(); s.dong(); }
  });
  var o = document.getElementById('hzlSoan');
  if (o) o.oninput = function () { x.soan = o.value; };
}
function hzlCai() {
  var z = hngdZl || {}, o = 'width:100%;box-sizing:border-box;min-height:44px;font-size:16px;padding:0 12px;border:1px solid #d0d5dd;border-radius:12px', nhan = 'display:block;font-size:14px;font-weight:700;color:#344054;margin-bottom:6px', phu = 'font-size:13px;color:#475467;margin-top:4px';
  var than = '<div><label for="hzlTrang" style="' + nhan + '">Mã trang</label><input id="hzlTrang" type="text" autocomplete="off" autocapitalize="off" spellcheck="false" placeholder="pzl_ và dãy số" value="' + h(z.trang || '') + '" style="' + o + '"><div style="' + phu + '">Chép từ địa chỉ trang Zalo trên Pancake</div></div>' +
    '<div><label for="hzlMa" style="' + nhan + '">Mã truy cập trang</label><input id="hzlMa" type="password" autocomplete="new-password" placeholder="' + (+z.co_ma ? 'Đã lưu, để trống là giữ nguyên' : 'Dán mã vào đây') + '" style="' + o + '"><div style="' + phu + '">Pancake, Cài đặt trang, Công cụ, ô Public API access token. Lưu xong không ai xem lại được.</div></div>' +
    '<div style="font-size:13px;color:#93370d;background:#fffaeb;border-radius:12px;padding:8px 10px">Khi bật, nội dung tin mới gửi cho AI để soạn câu trả lời. Cuộc riêng tư thì mở cuộc đó, bấm Không đọc cuộc này nữa.</div>' +
    (+z.bat ? '<div><div style="' + nhan + '">Chat nhân viên, máy tự trả lời</div><div style="' + phu + ';margin:0 0 8px">Tiền, lương, nhân sự, xin duyệt thì máy không tự gửi, vẫn chờ giám đốc. Không chọn chat nào là tắt tự gửi.</div><div id="hzlNv"><button type="button" class="btn gh" data-hznmo="1" style="width:100%!important">' + h(+z.nv ? 'Đang chọn ' + z.nv + ' chat, bấm để đổi' : 'Chọn chat nhân viên') + '</button></div></div>' +
      '<div><div style="' + nhan + '">Nhóm bếp gửi giấy</div><div style="' + phu + ';margin:0 0 8px">Hệ thống chỉ lấy ảnh trong nhóm đã chọn, đọc số để sẵn ở Kiểm bánh. Sales và Bếp thấy ảnh giấy bếp, không thấy tin nhắn.</div><div id="hzlGy"><button type="button" class="btn gh" data-hzgmo="1" style="width:100%!important">' + h(+z.giay ? 'Đang chọn ' + z.giay + ' nhóm, bấm để đổi' : 'Chọn nhóm bếp') + '</button></div></div>' : '') +
    ((z.bo || []).length ? '<div><div style="' + nhan + '">Cuộc không đọc (' + z.bo.length + ')</div>' + z.bo.map(function (b) {
      return '<div style="display:flex;flex-direction:row;align-items:center;gap:8px;min-height:52px;border-top:1px solid #f2f4f7"><div style="flex:1;min-width:0;font-size:14px;overflow-wrap:anywhere">' + h(b.ten) + '</div><button type="button" class="btn gh" data-hzllai="' + h(b.ma) + '" style="width:auto!important;flex:none!important;padding:0 14px!important">Đọc lại</button></div>';
    }).join('') + '</div>' : '');
  var chan = z.bat ? '<button type="button" class="btn gh" data-hzlluu="0">Tắt</button><button type="button" class="btn" data-hzlluu="1">Lưu</button>'
    : '<button type="button" class="btn" data-hzlluu="1">Lưu và bật</button>';
  hzlHop('Nối Zalo qua Pancake', than, chan, async function (e, s) {
    if (e.target.closest('[data-hznmo],[data-hznhet],[data-hznbo]')) return hznBam(e.target, s);
    if (e.target.closest('[data-hzgmo],[data-hzgluu]')) return hzgBam(e.target, s);
    var lai = e.target.closest('[data-hzllai]'), l = e.target.closest('[data-hzlluu]'), m;
    if (lai) {
      m = await hzlGoi(s, 'doc_lai', { ma: lai.dataset.hzllai });
      if (m) { hngdZl = m; hzlVe(); s.dong(); toast('Từ tin mới tiếp theo hệ thống đọc lại cuộc này', 4000); }
      return;
    }
    if (!l) return;
    var bat = +l.dataset.hzlluu;
    m = await hzlGoi(s, 'luu', bat ? { trang: document.getElementById('hzlTrang').value, ma: document.getElementById('hzlMa').value, bat: 1 } : { bat: 0 });
    if (!m) return;
    hngdZl = m; hzlVe();
    if (bat && hznHang().length) {
      m = await hzlGoi(s, 'zalo_gd_hen.luu_nhan_vien', { ks: JSON.stringify(hznChon()) });
      if (!m) return;
      hngdZl = m; hzlVe(); s.dong();
      return toast(+m.nv ? 'Máy tự trả lời ' + m.nv + ' chat nhân viên' : 'Đã tắt tự gửi', 4000);
    }
    if (!bat) { s.dong(); return toast('Đã tắt, hệ thống không đọc tin Zalo nữa'); }
    var t = await hzlGoi(s, 'thu', {});
    if (t) { s.dong(); toast('Đã nối. Một ngày qua có ' + t.so + (+t.du ? ' cuộc chat trở lên' : ' cuộc chat'), 5000); }
  });
}
/* v1222 Phần Chat nhân viên trong tấm Cài đặt ở trên: chọn khung chat máy được tự gửi. Chưa chọn lần nào thì tích sẵn chat có tên bắt đầu
   bằng VGB, chủ xem lại rồi bấm Lưu. Lọc bằng cách ẩn dòng, không vẽ lại ô đang gõ. */
function hznHang() { return [].slice.call(document.querySelectorAll('[data-hznk]')); }
function hznChon() { return hznHang().filter(function (c) { return c.checked; }).map(function (c) { return c.dataset.hznk; }); }
function hznDem() {
  var n = hznChon().length, b = document.getElementById('hznDem');
  if (b) b.textContent = n ? 'Đang chọn ' + n + ' chat' : 'Chưa chọn chat nào, máy không tự gửi';
}
async function hznBam(t, s) {
  var o = document.getElementById('hzlNv');
  if (t.closest('[data-hznmo]')) {
    var r = await hzlGoi(s, 'zalo_gd_hen.khung', { moi: 1 });
    if (!r) return;
    if (!r.ds.length) return toast('Pancake chưa trả khung chat nào. Thử lại sau ít phút.', 5000);
    var lan = !r.ds.some(function (x) { return +x.nv; });
    r.ds.forEach(function (x) { x.chon = lan ? /^vgb(?![a-z0-9])/i.test(x.ten) : !!+x.nv; });
    r.ds.sort(function (a, b) { return (b.chon ? 1 : 0) - (a.chon ? 1 : 0); });
    o.innerHTML = '<input id="hznTim" type="text" autocomplete="off" placeholder="Tìm tên chat" style="width:100%;box-sizing:border-box;min-height:44px;font-size:16px;padding:0 12px;border:1px solid #d0d5dd;border-radius:12px">' +
      '<div style="display:flex;flex-direction:row;gap:8px;margin:8px 0"><button type="button" class="btn gh" data-hznhet="1">Chọn tất cả</button><button type="button" class="btn gh" data-hznbo="1">Bỏ chọn tất cả</button></div>' +
      (+r.du ? '' : '<div style="font-size:13px;color:#93370d">Danh sách có thể thiếu vì Pancake trả chậm.</div>') +
      '<div style="max-height:320px;overflow:auto;border:1px solid #e4e7ec;border-radius:12px;padding:0 12px">' + r.ds.map(function (x, i) {
        return '<label data-hznd="' + h(hzhGon(x.ten)) + '" style="display:flex;flex-direction:row;align-items:center;gap:10px;min-height:48px;cursor:pointer;' + (i ? 'border-top:1px solid #f2f4f7' : '') + '"><input type="checkbox" data-hznk="' + h(x.k) + '"' + (x.chon ? ' checked' : '') + ' style="width:20px;height:20px;flex:none;margin:0">' +
          '<span style="flex:1;min-width:0;font-size:15px;color:#101828;overflow-wrap:anywhere">' + h(x.ten) + (+x.nhom ? '<span style="font-size:13px;color:#475467"> (nhóm)</span>' : '') + '</span></label>';
      }).join('') + '</div><div id="hznDem" role="status" style="font-size:14px;font-weight:700;color:#344054;margin-top:8px"></div>';
    o.onchange = hznDem;
    document.getElementById('hznTim').oninput = function () {
      var q = hzhGon(this.value);
      document.querySelectorAll('[data-hznd]').forEach(function (d) { d.style.display = d.dataset.hznd.indexOf(q) >= 0 ? 'flex' : 'none'; });
    };
    return hznDem();
  }
  if (t.closest('[data-hznhet],[data-hznbo]')) {
    var bat = !!t.closest('[data-hznhet]'), q = hzhGon((document.getElementById('hznTim') || {}).value);
    hznHang().forEach(function (c) { if (c.closest('[data-hznd]').dataset.hznd.indexOf(q) >= 0) c.checked = bat; });
    return hznDem();
  }
}

/* v1251 (anh Việt chọn 30/12/2026 "Lấy thẳng từ hai nhóm Zalo bếp"): nhóm bếp gửi ảnh giấy, phần con của tấm Cài đặt ở trên. Có nút lưu
   riêng để không dính vào Chat nhân viên. Máy chủ: vagabond.giay_bep_zalo. */
async function hzgBam(t, s) {
  var o = document.getElementById('hzlGy'), m;
  if (t.closest('[data-hzgluu]')) {
    var ks = [].slice.call(o.querySelectorAll('[data-hzgk]')).filter(function (c) { return c.checked; }).map(function (c) { return c.dataset.hzgk; });
    m = await hzlGoi(s, 'giay_bep_zalo.luu_nhom', { ks: JSON.stringify(ks) });
    if (!m) return;
    hngdZl = m; hzlVe(); s.dong();
    return toast(+m.giay ? 'Đã chọn ' + m.giay + ' nhóm bếp. Số có ở Kiểm bánh sau khoảng 15 phút' : 'Thôi lấy ảnh giấy bếp', 5000);
  }
  var r = await hzlGoi(s, 'giay_bep_zalo.khung', {});
  if (!r) return;
  if (!r.ds.length) return toast('Pancake chưa trả nhóm chat nào. Thử lại sau ít phút.', 5000);
  r.ds.sort(function (a, b) { return (+b.chon || 0) - (+a.chon || 0); });
  o.innerHTML = (+r.du ? '' : '<div style="font-size:13px;color:#93370d">Danh sách có thể thiếu vì Pancake trả chậm.</div>') +
    '<div style="max-height:320px;overflow:auto;border:1px solid #e4e7ec;border-radius:12px;padding:0 12px">' + r.ds.map(function (x, i) {
      return '<label style="display:flex;flex-direction:row;align-items:center;gap:10px;min-height:48px;cursor:pointer;' + (i ? 'border-top:1px solid #f2f4f7' : '') + '"><input type="checkbox" data-hzgk="' + h(x.k) + '"' + (+x.chon ? ' checked' : '') + ' style="width:20px;height:20px;flex:none;margin:0">' +
        '<span style="flex:1;min-width:0;font-size:15px;color:#101828;overflow-wrap:anywhere">' + h(x.ten) + '</span></label>';
    }).join('') + '</div><button type="button" class="btn gh" data-hzgluu="1" style="width:100%!important;margin:8px 0 0!important">Lưu nhóm bếp</button>';
}

/* ===== v1222 Tin soạn sẵn (anh Việt 30/12/2026: "Đã nối là để không phải mở máy mà"). Tấm con của khối Tin Zalo ở trên.
   Gửi cho chat nhân viên thì máy tự gửi; còn lại chủ duyệt đúng chữ, đúng người, đúng giờ đang thấy, máy chủ gửi. Máy chủ: vagabond.zalo_gd_hen. ===== */
var HZH_CHIP = { 'Chờ duyệt': 'y', 'Đã duyệt': 'g', 'Đang gửi': 'b', 'Chưa rõ': 'r' };
var hzhKhung = null;
function hzhDs() { return (hngdZl || {}).hen || []; }
function hzhSan() { return hzhDs().filter(function (x) { return x.tt === 'Chờ duyệt' && x.k && !x.loi; }); }
function hzhGon(s) { return String(s || '').replace(/\s+/g, ' ').trim().toLowerCase(); }
function hzhKhoi(z) {
  var ds = z.hen || [], san = hzhSan().length;
  if (!ds.length) return '';
  return hngdTieuDe('Tin soạn sẵn (' + ds.length + ')', 'Tin chờ duyệt thì bấm Duyệt mới gửi. Không cần mở máy tính') + '<div class="card" style="padding:4px 16px">' +
    (z.bat ? '' : '<div style="font-size:14px;color:#b42318;padding:10px 0">Phần Tin Zalo đang tắt nên không tin nào được gửi.</div>') +
    ds.map(function (x, i) {
      return '<div role="button" tabindex="0" data-phim="1" data-hzhmo="' + h(x.ma) + '" style="display:flex;flex-direction:row;align-items:center;gap:10px;min-height:60px;padding:10px 0;cursor:pointer;' + (i ? 'border-top:1px solid #f2f4f7' : '') + '">' +
        '<div style="flex:1;min-width:0"><div style="display:flex;flex-direction:row;align-items:center;gap:8px"><div style="flex:1;min-width:0;font-size:15px;font-weight:700;color:var(--ui-ink,#101828);overflow-wrap:anywhere">' + h(x.ten || x.nguoi) + '</div>' + ccChip(+x.tu && x.tt === 'Đã duyệt' ? 'Sắp tự gửi' : x.tt, HZH_CHIP[x.tt] || 'y') + '</div>' +
        '<div style="font-size:14px;color:#344054;overflow-wrap:anywhere">' + h(x.chu.length > 90 ? x.chu.slice(0, 90) + '...' : x.chu) + '</div>' +
        '<div style="font-size:13px;color:' + (x.loi || !x.k ? '#b42318' : 'var(--ui-text-2,#475467)') + '">' + h(x.loi || (x.k ? 'Gửi lúc ' + hzlLuc(x.hen) : 'Chưa chọn người nhận')) + '</div></div>' +
        '<span aria-hidden="true" style="color:#475467;flex:none">›</span></div>';
    }).join('') + (san > 1 && z.bat ? '<button type="button" class="btn" data-hzhca="1" style="min-height:44px;margin:4px 0 12px!important">' + h('Duyệt cả ' + san + ' tin') + '</button>' : '') + '</div>';
}
/* Tự chọn người nhận khi tên trùng ĐÚNG một khung chat. Trùng hai khung thì để chủ chọn. */
async function hzhDo(con) {
  if (!hzhDs().some(function (x) { return x.tt === 'Chờ duyệt' && !x.k; })) return;
  try { hzhKhung = await api('vagabond.zalo_gd_hen.khung', {}); } catch (e) { return; }
  if (!con()) return;
  hzhDs().forEach(function (x) {
    if (x.k || x.tt !== 'Chờ duyệt') return;
    var t = hzhKhung.ds.filter(function (y) { return hzhGon(y.ten) === hzhGon(x.nguoi); });
    if (t.length === 1 && +hzhKhung.du) { x.k = t[0].k; x.ten = t[0].ten; }
  });
  hzlVe();
}
function hzhGui(x) { return { ma: x.ma, k: x.k, chu: x.chu, hen: x.hen }; }
async function hzhDuyetCa() {
  var ds = hzhSan();
  if (!ds.length || hzhDuyetCa.ban) return;
  hzhDuyetCa.ban = 1;
  try {
    if (!(await confirmSheet('Duyệt ' + ds.length + ' tin?', ds.map(function (x) { return x.ten + ': ' + hzlLuc(x.hen); }).join('\n') + '\n\nTới giờ máy chủ tự gửi. Trước giờ đó vẫn rút lại được.', 'Duyệt cả ' + ds.length + ' tin'))) return;
    hngdZl = await api('vagabond.zalo_gd_hen.duyet', { tin: JSON.stringify(ds.map(hzhGui)) }); hzlVe(); toast('Đã duyệt ' + ds.length + ' tin');
  } catch (e) { toast(errMsg(e), 7000); }
  finally { hzhDuyetCa.ban = 0; }
}
async function hzhChonNguoi(x) {
  if (!hzhKhung || !hzhKhung.ds.length) {
    toast('Đang đọc danh sách chat từ Pancake...', 3000);
    try { hzhKhung = await api('vagabond.zalo_gd_hen.khung', { moi: 1 }); } catch (e) { toast(errMsg(e), 7000); return false; }
  }
  if (!hzhKhung.ds.length) { toast('Pancake chưa trả khung chat nào. Thử lại sau ít phút.', 5000); return false; }
  var k = await hoiChon('Gửi cho ai?', +hzhKhung.du ? '' : 'Danh sách có thể thiếu vì Pancake trả chậm.', hzhKhung.ds.map(function (y) { return { k: y.k, nhan: y.ten, mo_ta: y.nhom ? 'Nhóm chat' : 'Chat riêng' }; }), x.k);
  var y = k && hzhKhung.ds.filter(function (z) { return z.k === k; })[0];
  if (!y) return false;
  x.k = y.k; x.ten = y.ten;
  return true;
}
function hzhMo(ma) {
  var x = hzhDs().filter(function (y) { return y.ma === ma; })[0];
  if (!x) return;
  /* Tin đã duyệt thì máy chủ đang giữ bản cũ: sửa trên bản sao, đóng mà không Lưu là bỏ (Codex #1243). */
  if (x.tt === 'Đã duyệt') x = Object.assign({}, x);
  var sua = x.tt === 'Chờ duyệt' || x.tt === 'Đã duyệt', nhan = 'display:block;font-size:14px;font-weight:700;color:#344054;margin-bottom:6px', o = 'width:100%;box-sizing:border-box;font-size:16px;border:1px solid #d0d5dd;border-radius:12px;';
  var than = (x.loi ? '<div style="font-size:14px;color:#b42318">' + h(x.loi) + '</div>' : '') + (x.tt === 'Đang gửi' ? '<div style="font-size:14px;color:#344054">Tin đang gửi. Tải lại màn sau một phút.</div>' : '') +
    '<div><div style="' + nhan + '">Người nhận</div>' + (sua ? '<button type="button" class="btn gh" id="hzhAi" data-hzhai="1" style="width:100%!important;text-align:left">' + h(x.ten || 'Chọn khung chat của ' + x.nguoi) + '</button>' : '<div style="font-size:15px">' + h(x.ten || x.nguoi) + '</div>') + '</div>' +
    (sua ? '<div><label for="hzhHen" style="' + nhan + '">Gửi lúc</label><input id="hzhHen" type="datetime-local" value="' + h(x.hen.replace(' ', 'T')) + '" style="' + o + 'min-height:44px;padding:0 12px"></div>' +
      '<div><label for="hzhChu" style="' + nhan + '">Tin gửi, sửa được</label><textarea id="hzhChu" rows="10" style="' + o + 'line-height:1.45;padding:10px 12px">' + h(x.chu) + '</textarea><div style="font-size:13px;color:#475467;margin-top:4px">Cách nhau một dòng trống là thành một tin riêng</div></div>'
      : '<div style="font-size:15px;color:#101828;white-space:pre-line;overflow-wrap:anywhere;background:#f2f4f7;border-radius:14px;padding:8px 12px">' + h(x.chu) + '</div>');
  var chan = x.tt === 'Đang gửi' ? '' : '<button type="button" class="btn gh" data-hzhbo="1">' + (sua ? 'Không gửi' : 'Đã kiểm, bỏ tin này') + '</button>' + (sua ? '<button type="button" class="btn" data-hzhduyet="1">' + (x.tt === 'Đã duyệt' ? 'Lưu' : 'Duyệt') + '</button>' : '');
  var s = hzlHop(+x.tu ? 'Tin sắp tự gửi' : x.tt === 'Đã duyệt' ? 'Tin đã duyệt' : 'Tin soạn sẵn', than, chan, async function (e, s) {
    if (e.target.closest('[data-hzhai]')) {
      if (await hzhChonNguoi(x)) { document.getElementById('hzhAi').textContent = x.ten; hzlVe(); }
      return;
    }
    var bo = e.target.closest('[data-hzhbo]');
    if (!bo && !e.target.closest('[data-hzhduyet]')) return;
    if (!bo && !x.k) return toast('Chọn người nhận trước khi duyệt', 4000);
    var m = await hzlGoi(s, bo ? 'zalo_gd_hen.bo' : 'zalo_gd_hen.duyet', bo ? { ma: x.ma } : { tin: JSON.stringify([hzhGui(x)]) });
    if (m) { hngdZl = m; hzlVe(); s.dong(); toast(bo ? 'Đã bỏ tin này' : 'Đã duyệt, tới giờ máy chủ tự gửi'); }
  });
  var c = document.getElementById('hzhChu'), g = document.getElementById('hzhHen');
  if (c) c.oninput = function () { x.chu = c.value; hzlVe(); };
  if (g) g.oninput = g.onchange = function () { x.hen = String(g.value || '').replace('T', ' '); hzlVe(); };
}

/* ==================== v964 Mẫu tin Zalo ====================
   Anh Việt 22/12/2026: xem mẫu duyệt chưa, gửi thử, tạo mẫu ngay trong app, khỏi đăng
   nhập trang ZBS của Zalo. Máy chủ: vagabond/mau_zalo.py (luật độ dài, loại ô, chống gửi
   trùng đều ở đó). Zalo không cho đọc câu chữ của mẫu tạo ngoài app, nên mẫu đó chỉ xem
   trạng thái và gửi thử; mẫu soạn ở đây thì bị từ chối sửa lại được. */
var MZ_P = 'vagabond.mau_zalo.';
var MZ_MAU = { ENABLE: 'xanh', PENDING_REVIEW: 'vang', REJECT: 'do', DANG_GUI: 'do' };
var mzLoc = { tt: '', dung: '', ky: '', tu: '', den: '', tim: '' };
var mzDl = null, MZ = null, mzDm = null, mzKhoiPhuc = null, mzLoiCho = null;

function mzTag(chu, kieu) { return crmTag(chu, kieu).replace('font-size:12px', 'font-size:13px'); }
function mzGhi(chu, mau) { return '<div style="font-size:13px;color:' + (mau || '#475467') + ';line-height:1.5;margin-top:4px">' + chu + '</div>'; }
function mzNhan(chu, dem) {
  return '<div style="display:flex;justify-content:space-between;gap:8px;font-size:13px;color:#0B7C93;font-weight:700;margin:16px 0 6px"><span>' + chu + '</span>' + (dem || '') + '</div>';
}
function mzNgay(s) { var p = String(s || '').split('-'); return p.length === 3 ? p[2] + '/' + p[1] + '/' + p[0] : ''; }
function mzTai(t, chu) { frame(t, '<div class="emp"><div class="e1">⏳</div><div>' + chu + '</div></div>'); }
function mzLoi(t, e, lai) {
  var b = frame(t, crmTrong('⚠️', h(errMsg(e)) + '<button class="btn gh" data-mzlai="1" style="margin:14px 0 0;min-height:44px">Thử lại</button>'));
  b.onclick = function (ev) { if (ev.target.closest('[data-mzlai]')) lai(); };
}

async function scrMauZalo() { return mzDs(1); }
async function mzDs(moi) {
  if (qvChan('MAUZL', 'Khách hàng và Marketing')) return;
  var t = 'Mẫu tin Zalo', con = vgbManNay(mzDs);
  if (!qvCo('MAUZL', coQuyenCrm())) return frame(t, crmTrong('🔒', 'Phân hệ Khách hàng chỉ mở cho Sales, quản lý cửa hàng và Marketing.'));
  if (moi) mzTai(t, 'Đang hỏi Zalo trạng thái các mẫu...'); else busy(true);
  var d;
  try { d = await api(MZ_P + 'ds', Object.assign({ moi: moi ? 1 : 0 }, mzLoc)); }
  catch (e) { if (con() && qvLoi(e, 'Marketing')) return; if (!moi) busy(false); if (!con()) return; return moi ? mzLoi(t, e, function () { mzDs(1); }) : toast(errMsg(e), 5000); }
  if (!moi) busy(false);
  if (!con()) return;
  mzDl = d;
  var chang = d.trang_thai.filter(function (x) { return (d.dem_tt || {})[x.k] || locTri(mzLoc.tt).ds.indexOf(x.k) >= 0; });
  var cc = { ma: 'mz', chang: { nhieu: 1, ds: chang, dem: d.dem_tt, chon: mzLoc.tt, tatCa: 'Tất cả' },
    ho: [{ k: 'dung', ds: [{ k: 'dang', ten: 'Đang dùng' }, { k: 'chua', ten: 'Chưa dùng' }], dem: d.dem_dung, chon: mzLoc.dung, tatCa: 'Mọi mẫu' }],
    ky: { chon: mzLoc.ky, tu: mzLoc.tu, den: mzLoc.den }, tim: { goiY: 'Tìm tên mẫu, mã mẫu', gt: mzLoc.tim } };
  var coLoc = Object.keys(mzLoc).some(function (k) { return mzLoc[k]; });
  var html = (+d.du ? '' : '<div class="card" style="padding:12px 14px;border-left:4px solid #f04438"><b style="font-size:15px">Danh sách có thể thiếu</b>' + mzGhi(h(d.loi), '#b42318') +
      '<button class="btn gh" data-mzlai="1" style="margin:8px 0 0;min-height:44px">Hỏi lại Zalo</button></div>') +
    (+d.sua ? '<button class="btn" data-mzmoi="1" style="margin:0 0 12px">+ Soạn mẫu mới</button>' : '') + dsCongCu(cc) +
    '<div style="font-size:13px;color:#475467;margin:8px 2px">Đang xem ' + d.ds.length + ' trên ' + d.tong + ' mẫu. Trạng thái lấy từ Zalo lúc mở màn.</div>' +
    (d.ds.length ? '<div class="card">' + d.ds.map(function (r, i) {
      return '<div data-mzdong="' + i + '" role="button" tabindex="0" data-phim="1" style="padding:12px 14px;min-height:44px;border-bottom:1px solid #f0f2f6;cursor:pointer">' +
        '<div style="font-size:15px;font-weight:700;line-height:1.4;margin-bottom:6px">' + h(r.ten) + '</div>' +
        '<div>' + mzTag(r.trang_thai, MZ_MAU[r.tt]) + (r.dung.length ? mzTag('Đang dùng', 'lam') : '') + '</div>' +
        mzGhi([r.ma ? 'Mã ' + h(r.ma) : 'Chưa có mã', mzNgay(r.ngay)].filter(Boolean).join(' · ')) +
        (r.dung.length ? mzGhi('Dùng cho: ' + h(r.dung[0]) + (r.dung.length > 1 ? ' và ' + (r.dung.length - 1) + ' chỗ nữa' : '')) : '') + '</div>';
    }).join('') + '</div>' : crmTrong('📭', coLoc ? 'Không có mẫu nào khớp bộ lọc.<button class="btn gh" data-mzbo="1" style="margin:14px 0 0;min-height:44px">Bỏ lọc</button>' : 'Chưa có mẫu tin nào.' + (+d.sua ? ' Bấm Soạn mẫu mới để bắt đầu.' : ''))) +
    (+d.sua ? '' : crmChan('Chỉ Sales Manager và quản trị hệ thống được gửi thử và soạn mẫu.').replace('font-size:12px', 'font-size:13px'));
  var b = frame(t, html);
  dsCongCuNoi(b, cc, function (ho, v) { mzLoc[ho === 'chang' ? 'tt' : ho] = v; mzDs(0); });
  b.onclick = function (e) {
    if (e.target.closest('[data-mzlai]')) return mzDs(1);
    if (e.target.closest('[data-mzbo]')) { Object.keys(mzLoc).forEach(function (k) { mzLoc[k] = ''; }); return mzDs(0); }
    if (e.target.closest('[data-mzmoi]')) return go(function () { return scrMauZaloSoan(''); });
    var r = e.target.closest('[data-mzdong]');
    if (!r) return;
    r = mzDl.ds[+r.getAttribute('data-mzdong')];
    if (r.ma) return go(function () { return scrMauZaloXem(r.ma); });
    if (!qvHieuLuc() && !+mzDl.sua) return toast('Bản này chưa gửi Zalo. Chỉ Sales Manager và quản trị hệ thống mở được.', 4000);
    return go(function () { return scrMauZaloSoan(r.ban); });
  };
}

/* ---- một mẫu trên Zalo ---- */
async function scrMauZaloXem(ma) {
  if (qvChan('MAUZL', 'Khách hàng và Marketing')) return;
  var t = 'Chi tiết mẫu Zalo', con = vgbManNay(scrMauZaloXem), d;
  mzTai(t, 'Đang hỏi Zalo...');
  try { d = await api(MZ_P + 'xem', { ma: ma }); }
  catch (e) { if (con() && qvLoi(e, 'Marketing')) return; return con() ? mzLoi(t, e, function () { scrMauZaloXem(ma); }) : null; }
  if (!con()) return;
  var hang = function (a, b) { return '<div style="display:flex;justify-content:space-between;gap:12px;padding:10px 0;border-bottom:1px solid #f0f2f6;font-size:14px"><span style="color:#667085;flex:none">' + a + '</span><b style="text-align:right;min-width:0;overflow-wrap:anywhere">' + b + '</b></div>'; };
  var duyet = d.tt === 'ENABLE', tuChoi = d.tt === 'REJECT';
  var html = '<div class="card" style="padding:14px"><div style="font-size:17px;font-weight:700;line-height:1.4;margin-bottom:8px">' + h(d.ten) + '</div>' + mzTag(d.trang_thai, MZ_MAU[d.tt]) +
    (d.ly_do ? mzGhi('Zalo ghi: ' + h(d.ly_do), tuChoi ? '#b42318' : '') : '') +
    (d.tt === 'PENDING_REVIEW' ? mzGhi('Zalo đang xem mẫu, chưa gửi được. Mở lại màn này để xem kết quả.') : '') +
    '<div style="margin-top:8px">' + hang('Mã mẫu', h(d.ma)) + (d.loai ? hang('Loại tin', h(d.loai)) : '') + (d.gia ? hang('Giá một tin', money(+d.gia) + 'đ') : '') +
    hang('Đang dùng cho', d.dung.length ? d.dung.map(h).join('<br>') : 'Chưa dùng ở đâu') + '</div>' +
    (d.tham_so.length ? mzNhan('Ô HỆ THỐNG TỰ ĐIỀN') + d.tham_so.map(function (p) { return hang(h(p.nhan || p.name), h(p.vd || 'chưa có ví dụ')); }).join('') : '') + '</div>';
  if (+d.sua && duyet) html += '<button class="btn" data-mzthu="1" style="margin:0 0 10px">📨 Gửi thử</button>';
  if (+d.sua && tuChoi && d.ban) html += '<button class="btn" data-mzsua="1" style="margin:0 0 10px">✏️ Sửa và gửi lại</button>';
  if (tuChoi && !d.ban) html += '<div class="card" style="padding:12px 14px">' + mzGhi('Mẫu này tạo trên trang Zalo nên hệ thống không đọc được câu chữ để sửa. Soạn mẫu mới ở màn Mẫu tin Zalo.') + '</div>';
  if (d.xem_truoc) html += '<button class="btn gh" data-mzxt="1" style="margin:0 0 10px">👁 Xem tin như khách thấy</button>';
  html += '<div style="display:flex;gap:8px"><button class="btn gh" data-mzchep="1" style="margin:0;flex:1;min-height:44px">📋 Chép mã</button><button class="btn gh" data-mzlai="1" style="margin:0;flex:1;min-height:44px">🔄 Hỏi lại Zalo</button></div>';
  if (+d.sua && d.ban) html += '<button class="btn gh" data-mzsao="1" style="margin:10px 0 0">Soạn mẫu mới từ mẫu này</button>';
  if (duyet && !d.dung.length) html += mzGhi('Muốn dùng mẫu này: mở Tin Zalo tự động, bấm Cài đặt ở tin cần dùng, điền mã mẫu ' + h(d.ma) + '.');
  var b = frame(t, html);
  b.onclick = function (e) {
    var co = function (k) { return e.target.closest('[data-mz' + k + ']'); };
    if (co('thu')) return mzSheetThu(d);
    if (co('sua')) return go(function () { return scrMauZaloSoan(d.ban); });
    if (co('sao')) return go(function () { return scrMauZaloSoan('', d.ban); });
    if (co('xt')) return window.open(d.xem_truoc, '_blank', 'noopener');
    if (co('lai')) return scrMauZaloXem(ma);
    if (co('chep')) { try { navigator.clipboard.writeText(d.ma).then(function () { toast('Đã chép mã ' + d.ma + '.', 2500); }, function () { baoTin(d.ma, 'Mã mẫu'); }); } catch (x) { baoTin(d.ma, 'Mã mẫu'); } }
  };
}

function mzSheetThu(d) {
  var ov = crmMoSheet('<div style="font-size:18px;font-weight:700;margin-bottom:4px">Gửi thử một tin</div>' +
    mzGhi('Tin tới Zalo thật của số bên dưới, tính phí ' + (d.gia ? money(+d.gia) + 'đ' : 'như tin thật') + '. Số liệu là ví dụ, sửa được.') +
    crmZlO('mzSdt', 'SỐ ĐIỆN THOẠI NHẬN', 'Số di động có dùng Zalo.', d.sdt || '', 'chu', ' inputmode="tel"') +
    d.tham_so.map(function (p, i) { return crmZlO('mzTs' + i, h(p.nhan || p.name), p.maxLength ? 'Tối đa ' + p.maxLength + ' ký tự.' : '', p.vd, 'chu', p.maxLength ? ' maxlength="' + (+p.maxLength) + '"' : ''); }).join('') +
    '<button class="btn" data-mzgui="1" style="margin-top:14px">Gửi 1 tin thử</button>');
  var nut = ov.querySelector('[data-mzgui]');
  nut.onclick = async function () {
    if (nut.disabled) return;
    var dl = {};
    d.tham_so.forEach(function (p, i) { dl[p.name] = ov.querySelector('#mzTs' + i).value; });
    nut.disabled = true; busy(true);
    try {
      var r = await api(MZ_P + 'gui_thu', { ma: d.ma, sdt: ov.querySelector('#mzSdt').value, du_lieu: JSON.stringify(dl) });
      busy(false); nut.disabled = false;
      if (+r.ok) { ov.remove(); return toast('Đã gửi tin thử tới ' + r.sdt + '. Mở Zalo để xem.', 3500); }
      return baoTin(r.loi || 'Zalo không nói lý do.', 'Zalo chưa gửi được');
    } catch (e) { busy(false); nut.disabled = false; return toast(errMsg(e), 5000); }
  };
}

/* ---- soạn mẫu ---- */
function mzTrong() {
  return { ten_mau: '', loai_tin: '2', tieu_de: '', doan: [''], bang: [], doan_cuoi: '', nut: [{ loai: '1', chu: 'Đặt bánh', den: 'https://thevagabondpatisserie.com' }], ghi_chu: '', anh: '', o: [] };
}
/* Bản trống hay mới mở thì chưa có gì để giữ. */
function mzNhap() { return MZ && MZ.sua && MZ.doi ? { name: MZ.name, modified: MZ.modified, mau: MZ.mau } : null; }

async function scrMauZaloSoan(name, saoTu) {
  if (qvHieuLuc() && !crmCoLap()) {
    if (qvChan('MAUZL', 'Mẫu tin Zalo')) return;
    try {
      var doc = await api('vagabond.mau_zalo.doc_ban', {name:name});
      MZ = { name: doc.ban.name, mau: doc.ban.mau, sua: false, doi: 0 };
      return frame('Mẫu tin Zalo', '<div class="card"><p>Chỉ xem</p><h3>' + h(MZ.mau.ten_mau) + '</h3>' + mzXemTruoc() + '</div>');
    } catch(e) { if (qvLoi(e, 'Marketing')) return; return frame('Mẫu tin Zalo', crmTrong('⚠️', h(errMsg(e)))); }
  }

  var t = 'Soạn mẫu tin Zalo', con = vgbManNay(scrMauZaloSoan), kp = mzKhoiPhuc, r;
  mzKhoiPhuc = null;
  if (kp && kp.name && !name) name = kp.name;
  mzTai(t, 'Đang mở...');
  try { r = await api(MZ_P + 'mo_ban', { name: name || saoTu || '' }); }
  catch (e) { if (con() && qvLoi(e, 'Marketing')) return; return con() ? mzLoi(t, e, function () { scrMauZaloSoan(name, saoTu); }) : null; }
  if (!con()) return;
  mzDm = r.danh_muc;
  var ban = name ? r.ban : null, mau = r.ban ? r.ban.mau : mzTrong();
  if (saoTu && !name) { mau.ten_mau = ''; mau.ghi_chu = ''; }
  MZ = { name: ban ? ban.name : '', modified: ban ? ban.modified : '', tt: ban ? ban.trang_thai : 'Nháp', ma_mau: ban ? ban.ma_mau : '', ket_qua: ban ? ban.ket_qua : '',
    mau: mau, loi: [], doi: saoTu ? 1 : 0, sua: !ban || ban.trang_thai !== 'Đang gửi' };
  if (kp && MZ.sua) {
    if (kp.name && String(kp.modified) !== String(MZ.modified)) toast('Mẫu đã được người khác sửa sau lần bạn soạn dở. Màn đang hiện bản mới nhất.', 6000);
    else { MZ.mau = kp.mau; MZ.doi = 1; }
  }
  if (mzLoiCho && mzLoiCho.name === MZ.name) MZ.loi = mzLoiCho.loi;
  mzLoiCho = null;
  if (!MZ.mau.doan.length && MZ.sua) MZ.mau.doan = [''];
  mzVe();
}

/* Tên các ô <...> đang có trong câu chữ, đúng thứ tự khách đọc (cùng luật mau_zalo.o_cua_mau). */
function mzTenO(m) {
  var ra = [];
  [m.tieu_de].concat(m.doan, m.bang.map(function (b) { return b.gia_tri; }), [m.doan_cuoi], m.nut.map(function (n) { return n.den; })).forEach(function (c) {
    (String(c || '').match(/<([^<>]*)>/g) || []).forEach(function (x) { x = x.slice(1, -1); if (ra.indexOf(x) < 0) ra.push(x); });
  });
  return ra;
}
function mzTimK(ds, k) { return ds.filter(function (x) { return x.k === String(k); })[0]; }
/* Đủ một dòng cho mỗi ô trong câu; ô hệ thống biết thì điền sẵn loại và ví dụ. */
function mzDongBoO() {
  var m = MZ.mau;
  mzTenO(m).forEach(function (ten) {
    if (m.o.some(function (o) { return o.ten === ten; })) return;
    var s = mzDm.o_san.filter(function (x) { return x.ten === ten; })[0];
    m.o.push({ ten: ten, kieu: s ? s.kieu : '', vd: s ? s.vd : '' });
  });
}
function mzOHtml() {
  var ten = mzTenO(MZ.mau), dis = MZ.sua ? '' : ' disabled';
  if (!ten.length) return mzGhi('Chưa có ô nào. Bấm Chèn ô tự điền dưới câu chữ để hệ thống thay tên khách, mã đơn, số tiền cho từng khách.');
  return ten.map(function (t) {
    var o = MZ.mau.o.filter(function (x) { return x.ten === t; })[0] || {}, k = mzTimK(mzDm.kieu, o.kieu);
    var biet = mzDm.o_san.filter(function (x) { return x.ten === t; })[0];
    return '<div style="border:1px solid #eaecf0;border-radius:12px;padding:10px 12px;margin-top:8px"><b style="font-size:14px">' + (biet ? h(biet.nhan) + ' ' : '') + '&lt;' + h(t) + '&gt;</b>' +
      (biet ? '' : mzGhi('Hệ thống chưa biết ô này, tin tự động sẽ không có số liệu để điền. Mẫu chỉ gửi thử được.', '#b54708')) +
      '<div style="margin-top:8px">' + crmNutChon('data-mzkieu="' + h(t) + '"', '🏷️', h(k ? k.ten : 'Chọn loại dữ liệu'), !MZ.sua, k ? 'Tối đa ' + k.dai + ' ký tự' : '') + '</div>' +
      '<div style="font-size:13px;color:#475467;margin:8px 0 4px">Ví dụ gửi Zalo xem</div><input class="tin" data-mzvd="' + h(t) + '"' + dis + ' value="' + h(o.vd || '') + '" style="font-size:15px;font-weight:500;text-align:left;padding:0 12px;height:44px"></div>';
  }).join('');
}
/* Tin như khách thấy, ô tự điền thay bằng ví dụ. */
function mzXemTruoc() {
  var m = MZ.mau;
  var chu = function (s) {
    return h(s || '').replace(/&lt;([^<>&]*)&gt;/g, function (x, t) { var o = m.o.filter(function (y) { return y.ten === t; })[0]; return '<b>' + (o && o.vd ? h(o.vd) : x) + '</b>'; });
  };
  var doan = function (s) { return s ? '<div style="font-size:14px;line-height:1.55;margin-top:10px;white-space:pre-line;overflow-wrap:anywhere">' + chu(s) + '</div>' : ''; };
  var bang = m.bang.filter(function (b) { return b.nhan || b.gia_tri; });
  return '<div style="background:#fff;border:1px solid #d0d5dd;border-radius:14px;padding:16px;color:#101828">' +
    (m.anh ? '<img src="' + h(m.anh) + '" alt="Hình đầu tin" style="width:100%;aspect-ratio:16/9;object-fit:cover;border-radius:10px;display:block;margin-bottom:12px">' :
      '<img src="/assets/vagabond/images/logo-zns-sang.png" alt="The Vagabond" style="height:40px;width:auto;display:block;margin-bottom:12px">') +
    '<div style="font-size:16px;font-weight:700;line-height:1.4;overflow-wrap:anywhere">' + (chu(m.tieu_de) || '<span style="color:#98a2b3">Tiêu đề tin</span>') + '</div>' + m.doan.map(doan).join('') +
    (bang.length ? '<div style="margin-top:10px">' + bang.map(function (b) { return '<div style="display:flex;gap:12px;font-size:14px;padding:4px 0"><span style="color:#667085;flex:0 0 38%">' + h(b.nhan) + '</span><span style="flex:1;min-width:0;overflow-wrap:anywhere">' + chu(b.gia_tri) + '</span></div>'; }).join('') + '</div>' : '') + doan(m.doan_cuoi) +
    m.nut.filter(function (n) { return n.chu; }).map(function (n, i) { return '<div style="margin-top:10px;border-radius:999px;text-align:center;padding:11px;font-size:14px;font-weight:700;' + (i ? 'background:#eef2f6;color:#101828' : 'background:#0068ff;color:#fff') + '">' + h(n.chu) + '</div>'; }).join('') + '</div>';
}

function mzDem(f, max) { var n = String(mzLay(f) || '').trim().length; return '<span data-mzdem="' + f + '" data-max="' + max + '" style="font-weight:600;color:' + (n > max ? '#b42318' : '#667085') + '">' + n + '/' + max + '</span>'; }
function mzLay(f) { return f.split('.').reduce(function (o, k) { return o == null ? o : o[k]; }, MZ.mau); }
function mzDat(f, v) { var p = f.split('.'), c = p.pop(); p.reduce(function (o, k) { return o[k]; }, MZ.mau)[c] = v; MZ.doi = 1; }

function mzVe() {
  mzDongBoO();
  var m = MZ.mau, sua = MZ.sua, dis = sua ? '' : ' disabled';
  var o1 = function (f, goi, kieu) { return '<input class="tin" data-mzf="' + f + '"' + dis + ' value="' + h(mzLay(f)) + '" placeholder="' + h(goi) + '"' + (kieu || '') + ' style="font-size:15px;font-weight:500;text-align:left;padding:0 12px;height:44px">'; };
  var o2 = function (f, goi) { return '<textarea class="nt" rows="4" data-mzf="' + f + '"' + dis + ' placeholder="' + h(goi) + '" style="font-size:15px;line-height:1.5">' + h(mzLay(f)) + '</textarea>'; };
  var chen = function (f) { return sua ? '<button type="button" class="btn gh" data-mzchen="' + f + '" style="margin:6px 0 0;min-height:44px;padding:8px 12px;font-size:14px">+ Chèn ô tự điền</button>' : ''; };
  var bo = function (attr, ten) { return sua ? '<button type="button" ' + attr + ' aria-label="' + ten + '" style="border:0;background:#f2f4f7;color:#475467;border-radius:10px;flex:none;width:44px;height:44px;font-size:16px">✕</button>' : ''; };
  var them = function (attr, chu) { return sua ? '<button type="button" class="btn gh" ' + attr + ' style="margin:10px 0 0;min-height:44px;font-size:14px">' + chu + '</button>' : ''; };
  var html = '';
  if (!sua) html += '<div class="card" style="padding:14px;border-left:4px solid #f79009"><b style="font-size:15px">Chưa rõ Zalo đã nhận mẫu này chưa</b>' + mzGhi('Lượt gửi trước bị ngắt giữa chừng, mẫu tạm khoá để không gửi trùng. Đợi 2 phút rồi hỏi lại.') + '<button class="btn" data-mzhoi="1" style="margin:10px 0 0">Hỏi lại Zalo</button></div>';
  else if (MZ.ket_qua) html += '<div class="card" style="padding:12px 14px;border-left:4px solid #f79009">' + mzGhi('Lần gửi gần nhất: ' + h(MZ.ket_qua), '#93370d') + '</div>';
  if (MZ.loi.length) html += '<div class="card" data-mzloi="1" style="padding:12px 14px;border-left:4px solid #f04438"><b style="font-size:15px">Còn ' + MZ.loi.length + ' chỗ cần sửa trước khi gửi</b>' + MZ.loi.map(function (x) { return mzGhi('• ' + h(x), '#b42318'); }).join('') + '</div>';
  html += '<div class="card" style="padding:2px 14px 16px">' +
    mzNhan('TÊN MẪU', mzDem('ten_mau', 60)) + o1('ten_mau', 'Ví dụ: Báo đơn bánh đã sẵn sàng') + mzGhi('Tên để tiệm và Zalo nhận ra mẫu, khách không thấy.') +
    mzNhan('LOẠI TIN') + kmHangChip(mzDm.loai_tin.map(function (x) { return posChipNut((sua ? 'data-mzloai="' + x.k + '"' : 'disabled'), h(x.ten), m.loai_tin === x.k); }).join('')) + mzGhi(h((mzTimK(mzDm.loai_tin, m.loai_tin) || {}).phu || 'Chọn một loại.')) + '</div>';
  html += '<div class="card" style="padding:2px 14px 16px">' + mzNhan('HÌNH ĐẦU TIN (KHÔNG BẮT BUỘC)') +
    (m.anh ? '<img src="' + h(m.anh) + '" alt="Hình đầu tin" style="width:100%;aspect-ratio:16/9;object-fit:cover;border-radius:12px;display:block">' : '') +
    mzGhi(m.anh ? 'Hình đứng thay logo ở đầu tin, cắt giữa theo khung ngang 16:9 như trên.' : 'Để trống thì đầu tin là logo. Tin ưu đãi dịp lễ, Tết thì Zalo đòi có hình.') +
    (sua ? '<div style="display:flex;gap:8px;margin-top:8px"><button type="button" class="btn gh" data-mzanh="1" style="margin:0;flex:1;min-height:44px;font-size:14px">' + (m.anh ? 'Đổi hình' : '+ Chọn hình') + '</button>' +
      (m.anh ? '<button type="button" class="btn gh" data-mzboanh="1" style="margin:0;flex:1;min-height:44px;font-size:14px">Bỏ hình, dùng logo</button>' : '') + '</div>' : '') +
    mzNhan('TIÊU ĐỀ', mzDem('tieu_de', 65)) + o1('tieu_de', 'Ví dụ: Bánh của bạn đã sẵn sàng') + chen('tieu_de') +
    m.doan.map(function (x, i) {
      return mzNhan('ĐOẠN ' + (i + 1), mzDem('doan.' + i, 400)) + '<div style="display:flex;gap:8px;align-items:flex-start"><div style="flex:1;min-width:0">' + o2('doan.' + i, 'Ví dụ: Chào <ten_khach>, đơn <ma_don> đã sẵn sàng tại The Vagabond.') + '</div>' + (m.doan.length > 1 ? bo('data-mzbodoan="' + i + '"', 'Bỏ đoạn này') : '') + '</div>' + chen('doan.' + i);
    }).join('') + (m.doan.length < 3 ? them('data-mzthemdoan="1"', '+ Thêm đoạn') : '') +
    mzNhan('BẢNG THÔNG TIN (KHÔNG BẮT BUỘC)') + (m.bang.length ? '' : mzGhi('Bảng hai cột như Mã đơn, Tổng tiền. Có thì từ 2 tới 8 dòng.')) +
    m.bang.map(function (b, i) {
      return '<div style="border:1px solid #eaecf0;border-radius:12px;padding:10px;margin-top:8px"><div style="display:flex;gap:8px"><div style="flex:1;min-width:0">' + o1('bang.' + i + '.nhan', 'Tên dòng, ví dụ Mã đơn', ' maxlength="36"') + '</div>' + bo('data-mzbobang="' + i + '"', 'Bỏ dòng này') + '</div>' +
        '<div style="margin-top:8px">' + o1('bang.' + i + '.gia_tri', 'Nội dung, ví dụ <ma_don>') + '</div>' + chen('bang.' + i + '.gia_tri') + '</div>';
    }).join('') + (m.bang.length < 8 ? them('data-mzthembang="1"', m.bang.length ? '+ Thêm dòng' : '+ Thêm bảng thông tin') : '') +
    mzNhan('ĐOẠN CUỐI, DƯỚI BẢNG (KHÔNG BẮT BUỘC)', mzDem('doan_cuoi', 400)) + o2('doan_cuoi', 'Ví dụ: Cảm ơn bạn đã chọn The Vagabond.') + chen('doan_cuoi') + '</div>';
  html += '<div class="card" style="padding:2px 14px 16px">' + m.nut.map(function (n, i) {
    return mzNhan('NÚT ' + (i + 1)) + kmHangChip(mzDm.nut.map(function (x) { return posChipNut(sua ? 'data-mznut="' + i + '|' + x.k + '"' : 'disabled', h(x.ten), n.loai === x.k); }).join('')) + mzGhi(h((mzTimK(mzDm.nut, n.loai) || {}).phu || '')) +
      '<div style="display:flex;gap:8px;margin-top:8px"><div style="flex:1;min-width:0">' + o1('nut.' + i + '.chu', 'Chữ trên nút, từ 5 tới 30 ký tự', ' maxlength="30"') + '</div>' + (m.nut.length > 1 ? bo('data-mzbonut="' + i + '"', 'Bỏ nút này') : '') + '</div>' +
      '<div style="margin-top:8px">' + o1('nut.' + i + '.den', n.loai === '2' ? 'Số điện thoại của tiệm' : 'https://thevagabondpatisserie.com/...', n.loai === '2' ? ' inputmode="tel"' : ' inputmode="url"') + '</div>';
  }).join('') + (m.nut.length < 2 ? them('data-mzthemnut="1"', '+ Thêm nút thứ hai') : '') + '</div>';
  html += '<div class="card" style="padding:2px 14px 16px">' + mzNhan('Ô TỰ ĐIỀN') + '<div id="mzO">' + mzOHtml() + '</div>' +
    mzNhan('GHI CHÚ CHO ZALO', mzDem('ghi_chu', 400)) + o2('ghi_chu', 'Ví dụ: Tin gửi sau khi khách đặt bánh trên web của tiệm.') + mzGhi('Nói rõ tin gửi khi nào. Bắt buộc có link ảnh demo khi nút mở trang riêng của từng khách, có link chương trình khi là tin khuyến mãi.') + '</div>' +
    '<div class="sec">Khách sẽ thấy</div><div id="mzXt" style="margin-bottom:14px">' + mzXemTruoc() + '</div>' +
    (sua && MZ.name && MZ.tt === 'Nháp' && !MZ.ma_mau ? '<button class="btn gh" data-mzxoa="1" style="margin:0 0 14px;color:#b3261e;border-color:#fecaca">Xoá bản nháp</button>' : '');
  var b = frame('Soạn mẫu tin Zalo', html, sua ? { footer: '<div style="display:flex;gap:8px"><button class="btn gh" id="mzLuu" style="flex:1;margin:0">Lưu nháp</button><button class="btn" id="mzGui" style="flex:1.4;margin:0">Gửi Zalo duyệt</button></div>' } : {});
  mzNoi(b);
}

function mzNoi(b) {
  var nut = function (id, f) { var x = document.getElementById(id); if (x) x.onclick = f; };
  nut('mzLuu', function () { return mzLuu(0); });
  nut('mzGui', function () { return mzLuu(1); });
  b.oninput = function (e) {
    var f = e.target.getAttribute && e.target.getAttribute('data-mzf'), vd = e.target.getAttribute && e.target.getAttribute('data-mzvd');
    if (f) {
      mzDat(f, e.target.value);
      var d = b.querySelector('[data-mzdem="' + f + '"]');
      if (d) { var n = e.target.value.trim().length, max = +d.getAttribute('data-max'); d.textContent = n + '/' + max; d.style.color = n > max ? '#b42318' : '#667085'; }
      var truoc = MZ.oHien; MZ.oHien = mzTenO(MZ.mau).join('|');
      if (truoc !== MZ.oHien) { mzDongBoO(); b.querySelector('#mzO').innerHTML = mzOHtml(); }
    } else if (vd != null) { MZ.mau.o.forEach(function (o) { if (o.ten === vd) o.vd = e.target.value; }); MZ.doi = 1; } else return;
    b.querySelector('#mzXt').innerHTML = mzXemTruoc();
  };
  MZ.oHien = mzTenO(MZ.mau).join('|');
  var ban = MZ, con = vgbManNay();
  b.onclick = function (e) {
    var g = function (k) { var x = e.target.closest('[data-mz' + k + ']'); return x ? x.getAttribute('data-mz' + k) : null; }, v, m = MZ.mau;
    /* Hộp chọn đóng sau khi đã rời màn thì không vẽ đè màn mới. */
    var xong = function () { if (!con() || MZ !== ban) return; MZ.doi = 1; mzVe(); };
    if (g('hoi')) return mzHoi();
    if (!MZ.sua) return;
    if ((v = g('loai'))) { m.loai_tin = v; return xong(); }
    if (g('anh')) return kmChonAnhWeb(function (u) { m.anh = u; xong(); }, { bao: 'Đã chọn hình.' });
    if (g('boanh')) { m.anh = ''; return xong(); }
    if (g('themdoan')) { m.doan.push(''); return xong(); }
    if ((v = g('bodoan'))) { m.doan.splice(+v, 1); return xong(); }
    if (g('thembang')) { m.bang.push({ nhan: '', gia_tri: '' }); if (m.bang.length === 1) m.bang.push({ nhan: '', gia_tri: '' }); return xong(); }
    if ((v = g('bobang'))) { m.bang.splice(+v, 1); return xong(); }
    if (g('themnut')) { m.nut.push({ loai: '2', chu: '', den: '' }); return xong(); }
    if ((v = g('bonut'))) { m.nut.splice(+v, 1); return xong(); }
    if ((v = g('nut'))) { v = v.split('|'); if (m.nut[+v[0]].loai !== v[1]) { if ((v[1] === '2') !== (m.nut[+v[0]].loai === '2')) m.nut[+v[0]].den = ''; m.nut[+v[0]].loai = v[1]; } return xong(); }
    if ((v = g('kieu'))) return sheet('Loại dữ liệu của <' + v + '>', mzDm.kieu.map(function (x) { return { value: x.k, label: x.ten, phu: 'Tối đa ' + x.dai + ' ký tự, ví dụ ' + x.vd }; }), (m.o.filter(function (o) { return o.ten === v; })[0] || {}).kieu, function (it) {
      m.o.forEach(function (o) { if (o.ten === v) { o.kieu = it.value; if (!o.vd) o.vd = mzTimK(mzDm.kieu, it.value).vd; } }); xong();
    }, 'tim');
    if ((v = g('chen'))) return mzChen(b, v, xong);
    if (g('xoa')) return mzXoa();
  };
}
/* Chèn <ô> đúng chỗ con trỏ đang đứng, không thì cuối câu. */
function mzChen(b, f, xong) {
  var el = b.querySelector('[data-mzf="' + f + '"]'), s = String(mzLay(f) || ''), o = el && el.selectionStart != null ? el.selectionStart : s.length, ban = MZ, con = vgbManNay();
  sheet('Chèn ô tự điền', mzDm.o_san.map(function (x) { return { value: x.ten, label: x.nhan, phu: 'Ví dụ ' + x.vd }; }), '', function (it) {
    if (!con() || MZ !== ban) return;
    mzDat(f, s.slice(0, o) + '<' + it.value + '>' + s.slice(o)); xong();
  }, 'tim');
}

/* Lưu xong thì mở lại đúng bản vừa lưu từ máy chủ, thay nấc hiện tại: nấc cũ mở bản trống nên
   quay về từ màn khác sẽ mất bản vừa lưu, và nháp tự lưu của màn cần đăng ký lại theo mã mới. */
function mzMoLai(name, loi) { mzLoiCho = { name: name, loi: loi || [] }; return go(function () { return scrMauZaloSoan(name); }, true); }
/* Rời màn trong lúc chờ (vgbManNay): việc trên máy chủ vẫn xong và vẫn báo bằng dòng chữ nhỏ, nhưng
   không mở hộp hỏi, không đổi màn người dùng đang đứng, không gửi Zalo thứ họ chưa xác nhận. */
async function mzLuu(gui) {
  if (MZ.dang) return;
  var ban = MZ, con = vgbManNay(), r, k; ban.dang = 1;
  var bao = function (m, t) { return con() ? baoTin(m, t) : toast(t + '. ' + m, 6000); };
  try {
    busy(true);
    try { r = await api('vagabond.mau_zalo.luu_ban', { name: ban.name, modified: ban.modified, mau: JSON.stringify(ban.mau) }); }
    catch (e) { busy(false); return bao(errMsg(e), 'Chưa lưu được'); }
    busy(false);
    ban.name = r.name; ban.modified = r.modified; ban.doi = 0;
    if (!con()) return toast(gui ? 'Đã lưu nháp, chưa gửi Zalo duyệt.' : 'Đã lưu nháp.', 4000);
    if (!gui) { toast('Đã lưu nháp.', 2500); return mzMoLai(r.name); }
    if (r.loi.length) { toast('Còn ' + r.loi.length + ' chỗ cần sửa, xem ở đầu màn.', 4000); return mzMoLai(r.name, r.loi); }
    var dong = await hoiCo('Gửi Zalo duyệt', ban.mau.ten_mau + '\n\nGửi xong không sửa được câu chữ cho tới khi Zalo trả lời. Zalo duyệt xong mới gửi được cho khách.', 'Gửi mẫu này');
    if (!con()) return toast('Đã lưu nháp, chưa gửi Zalo duyệt.', 4000);
    if (!dong) return mzMoLai(r.name);
    busy(true);
    try { k = await api(MZ_P + 'gui_duyet', { name: r.name, modified: r.modified }); }
    catch (e) { busy(false); bao(errMsg(e), 'Mẫu chưa gửi được'); return con() ? mzMoLai(r.name) : null; }
    busy(false);
    if (+k.ok) toast('Zalo đã nhận mẫu, mã ' + k.ma_mau + '. Đang chờ duyệt.', 4000);
    else bao(k.loi_gui, 'Mẫu chưa gửi xong');
    if (!con()) return;
    if (+k.ok) return go(function () { return scrMauZaloXem(k.ma_mau); }, true);
    return mzMoLai(r.name);
  } finally { ban.dang = 0; }
}
async function mzHoi() {
  var ban = MZ, con = vgbManNay(), r; busy(true);
  try { r = await api(MZ_P + 'hoi_lai', { name: ban.name }); }
  catch (e) { busy(false); return con() ? baoTin(errMsg(e), 'Chưa hỏi được Zalo') : toast(errMsg(e), 5000); }
  busy(false);
  toast(r.ket_qua, 4000);
  if (!con()) return;
  return r.trang_thai === 'Đã gửi Zalo' ? go(function () { return scrMauZaloXem(r.ma_mau); }, true) : mzMoLai(r.name);
}
async function mzXoa() {
  var ban = MZ, con = vgbManNay();
  if (!await hoiCo('Xoá bản nháp', (ban.mau.ten_mau || 'Mẫu chưa đặt tên') + '\n\nXoá rồi không lấy lại được.', 'Xoá bản nháp', true) || !con()) return;
  busy(true);
  try { await api(MZ_P + 'xoa_ban', { name: ban.name, modified: ban.modified }); }
  catch (e) { busy(false); return con() ? baoTin(errMsg(e), 'Chưa xoá được') : toast(errMsg(e), 5000); }
  busy(false); toast('Đã xoá bản nháp.', 2500);
  if (con()) { MZ = null; return back(); }
}

/* ===== v1127 Đánh giá Google (danh_gia_google.py).
   Anh Việt 27/12/2026: đưa đánh giá Google về ERP và trả lời tại đây, phần chính ở phân hệ Khách hàng, bên Chat
   chỉ có nút mở sang. Máy đọc 15 phút một lần, AI soạn sẵn; người bấm Gửi từng câu, trừ khi giám đốc bật tự trả lời (28/12/2026). Số đếm, điểm
   trung bình, trạng thái đều do máy chủ trả (điểm trung bình là số của Google). ===== */
var DGG_P = 'vagabond.danh_gia_google.';
var DGG = { tt: 'Chưa trả lời', sao: '', ch: '', khoang: '90_ngay', tim: '' }, dggKq = null, dggLuot = 0;
var DGG_TT = [['Chưa trả lời', 'Chưa trả lời'], ['Google từ chối', 'Google từ chối'], ['Chờ Google duyệt', 'Chờ duyệt'], ['Đã trả lời', 'Đã trả lời'], ['Đã gỡ trên Google', 'Đã gỡ']];
var DGG_KHOANG = [['30_ngay', '30 ngày'], ['90_ngay', '90 ngày'], ['tat_ca', 'Mọi lúc']];
/* Chuông app mở thẳng /danh-gia-google?mo=<mã>, một lần lúc nạp trang. */
var DGG_MO = null;
try { DGG_MO = vgbMoTuDiaChi(location.search, location.pathname, '/danh-gia-google'); } catch (eDggMo) { DGG_MO = null; }

/* THUẦN: một ngôi sao vẽ bằng SVG: giao diện mới đổi ký tự ★ và ☆ thành cùng một hình viền, không phân biệt được. */
function dggMotSao(day) {
  return '<svg aria-hidden="true" width="17" height="17" viewBox="0 0 24 24" style="flex:none;display:block" fill="' + (day ? '#b54708' : 'none') + '" stroke="' + (day ? '#b54708' : '#98a2b3') + '" stroke-width="1.8" stroke-linejoin="round"><path d="M12 2.8l2.85 5.9 6.45.9-4.7 4.5 1.15 6.4L12 17.4l-5.75 3.1 1.15-6.4-4.7-4.5 6.45-.9z"/></svg>';
}
/* THUẦN: năm ngôi sao kèm chữ cho máy đọc màn. */
function dggSao(n) {
  n = Math.max(0, Math.min(5, +n || 0));
  return '<span role="img" aria-label="' + n + ' trên 5 sao" style="display:inline-flex;gap:2px;flex:none">' + [1, 2, 3, 4, 5].map(function (i) { return dggMotSao(i <= n); }).join('') + '</span>';
}
/* THUẦN: ngày viết của khách. Năm nay thì giờ phút ngày tháng, năm khác thì ngày tháng năm. */
function dggLuc(s) {
  var m = String(s || '').match(/^(\d{4})-(\d{2})-(\d{2})[ T](\d{2}):(\d{2})/);
  return !m ? '' : m[1] === String(new Date().getFullYear()) ? m[4] + ':' + m[5] + ' ' + m[3] + '/' + m[2] : m[3] + '/' + m[2] + '/' + m[1];
}
function dggTen(r) { return r.ten_khach || (r.trang_thai === 'Đã gỡ trên Google' ? 'Đánh giá đã gỡ' : 'Khách ẩn danh'); }
function dggChuTt(tt) { var x = DGG_TT.filter(function (y) { return y[0] === tt; })[0]; return x ? x[1] : tt; }
/* THUẦN: câu xem trước một dòng trong danh sách. */
function dggTomTat(r) {
  if (r.noi_dung) return r.noi_dung;
  return r.trang_thai === 'Đã gỡ trên Google' ? 'Nội dung đã xoá theo quy định của Google.' : 'Khách chỉ chấm sao, không viết gì.';
}
/* THUẦN: nhắc trước khi gửi nếu câu có số điện thoại hay đường link. Chỉ nhắc, không chặn. */
function dggNhac(chu) {
  var ra = [];
  if (/(?:\+?84|0)(?:[ .-]?\d){8,10}/.test(chu)) ra.push('số điện thoại');
  if (/https?:\/\/|www\./i.test(chu)) ra.push('đường link');
  return ra.length ? 'Câu này có ' + ra.join(' và ') + ', Google có thể từ chối.' : '';
}

/* Màn mới: đã so với scrHomNay, anh Việt chọn 27/12/2026 */
async function scrDanhGiaGoogle() {
  if (DGG_MO) { var mo = DGG_MO; DGG_MO = null; go(function () { return scrDggMo(mo); }); return; }
  var conMan = vgbManNay(scrDanhGiaGoogle), luot = ++dggLuot, k0 = frame('Đánh giá Google', ccCho('Đang đọc đánh giá...'));
  bdBaoKetNoiGg();
  try {
    var kq = await api(DGG_P + 'danh_sach', { tt: DGG.tt, sao: DGG.sao, cua_hang: DGG.ch, khoang: DGG.khoang, tim: DGG.tim });
    if (!conMan() || luot !== dggLuot) return; /* đã bấm lọc khác hay sang màn khác */
    dggKq = kq;
  } catch (e) {
    if (!conMan() || luot !== dggLuot) return;
    k0 = frame('Đánh giá Google', ccLoi(errMsg(e), 'data-dggthu="1"'));
    k0.onclick = function (ev) { if (ev.target.closest('[data-dggthu]')) scrDanhGiaGoogle(); };
    return;
  }
  dggVe();
}
/* THUẦN: ảnh khách chụp ngay trên dòng, tối đa bốn ảnh; bấm dòng để xem đủ và phóng to. */
function dggAnhNho(ds) {
  ds = ds || [];
  if (!ds.length) return '';
  return '<div role="img" aria-label="Khách gửi ' + ds.length + ' ảnh" style="display:flex;align-items:center;gap:6px;margin-top:2px">' + ds.slice(0, 4).map(function (u) {
    return '<img src="' + h(u) + '" alt="" loading="lazy" referrerpolicy="no-referrer" onerror="this.remove()" style="width:56px;height:56px;object-fit:cover;border-radius:10px;flex:none">';
  }).join('') + (ds.length > 4 ? '<span style="font-size:13px;font-weight:700;color:var(--ui-text-2,#475467)">+' + (ds.length - 4) + '</span>' : '') + '</div>';
}
function dggDongHtml(r, i) {
  return '<div role="button" tabindex="0" data-phim="1" data-dggmo="' + h(r.name) + '" style="display:flex;flex-direction:column;gap:5px;min-height:64px;padding:12px 0;cursor:pointer;' + (i ? 'border-top:1px solid #f2f4f7;' : '') + '">' +
    '<div style="display:flex;align-items:center;gap:8px"><span style="flex:1;min-width:0;font-size:15px;font-weight:700;color:var(--ui-ink,#101828);overflow-wrap:anywhere">' + h(dggTen(r)) + '</span>' + ccChip(dggChuTt(r.trang_thai), r.mau) + '</div>' +
    '<div style="display:flex;align-items:center;gap:8px;flex-wrap:wrap;font-size:13px;color:var(--ui-text-2,#475467)">' + dggSao(r.sao) + '<span>' + h(r.ten_dia_diem + ' · ' + dggLuc(r.sua_luc)) + '</span></div>' +
    '<div style="font-size:14px;line-height:1.5;color:' + (r.noi_dung ? 'var(--ui-ink,#101828)' : '#475467') + ';display:-webkit-box;-webkit-line-clamp:3;-webkit-box-orient:vertical;overflow:hidden;overflow-wrap:anywhere">' + h(dggTomTat(r)) + '</div>' + dggAnhNho(r.anh) +
    (r.khach_sua ? '<div style="font-size:13px;font-weight:700;color:#93370d">Khách sửa đánh giá sau khi đã trả lời</div>' : '') +
    (r.nhap && r.trang_thai === 'Chưa trả lời' ? '<div style="font-size:13px;color:#175cd3">' + h(/^(AI|Câu mẫu)(,|$)/.test(r.nhap_boi || '') ? 'Đã soạn sẵn câu trả lời, chờ bạn đọc và gửi' : 'Đang soạn dở: ' + (r.nhap_boi || '')) + '</div>' : '') + '</div>';
}
function dggDsHtml() {
  var kq = dggKq || {}, ds = kq.dong || [];
  if (!ds.length) {
    var het = DGG.tt === 'Chưa trả lời' && !DGG.sao && !DGG.ch && !DGG.tim;
    return '<div class="emp"><div class="e1">' + (kq.da_doc && het ? '✅' : '🔎') + '</div><div class="e2">' +
      (!kq.da_doc ? 'Chưa có đánh giá nào được đọc về.' : het ? 'Đã trả lời hết đánh giá.' : 'Không có đánh giá nào khớp bộ lọc.') + '</div><div class="e3">' +
      (!kq.noi ? 'Nối Google xong thì đánh giá tự hiện ở đây.' : !kq.da_doc ? 'Lần đọc đầu mất vài phút. Bấm Đọc lại từ Google rồi quay lại sau.' : 'Bấm chip khác hoặc chọn Mọi lúc để xem thêm.') + '</div></div>';
  }
  return '<div class="card" style="padding:2px 16px">' + ds.map(dggDongHtml).join('') + '</div>' +
    (kq.con_nua ? '<button type="button" class="btn gh" data-dggthem="1" style="margin:4px 0 12px;min-height:44px">' + h('Xem thêm, còn ' + kq.con_nua + ' đánh giá') + '</button>' : '');
}
/* Khung báo trên cùng: chưa nối Google, hay lượt đọc cuối bị lỗi. */
function dggBaoHtml(kq) {
  var nut = kq.quan_tri ? '<button type="button" class="btn" data-dggnoi="1" style="margin:10px 0 0;min-height:44px">' + (kq.noi ? 'Kết nối Google lại' : 'Kết nối Google') + '</button>' : '';
  if (!kq.noi) return '<div class="card" style="padding:14px 16px"><div style="font-size:15px;font-weight:700;color:#93370d">Chưa nối Google</div><div style="font-size:14px;line-height:1.5;color:var(--ui-text-2,#475467);margin-top:4px">' +
    (kq.quan_tri ? 'Bấm nút dưới, đăng nhập tài khoản Google quản lý hồ sơ của tiệm rồi bấm Cho phép. Chỉ làm một lần.' : 'Quản trị hệ thống mở màn này và bấm Kết nối Google thì đánh giá mới hiện.') + '</div>' + nut + '</div>';
  if (kq.loi) return '<div class="card" style="padding:14px 16px"><div style="font-size:15px;font-weight:700;color:#b42318">Lượt đọc cuối chưa trọn</div><div style="font-size:14px;line-height:1.5;color:var(--ui-text-2,#475467);margin-top:4px">' + h(kq.loi) + '</div>' + (/Kết nối Google lại/.test(kq.loi) ? nut : '') + '</div>';
  return '';
}
function dggHoSoHtml(kq) {
  return (kq.ho_so || []).filter(function (x) { return x.tong != null; }).map(function (x) {
    return '<div style="display:flex;align-items:center;gap:8px;font-size:14px"><span style="flex:1;min-width:0;color:var(--ui-text-2,#475467)">' + h(x.ten) + '</span><b style="font-size:16px;color:var(--ui-ink,#101828)">' + (x.tb == null ? '-' : h(String(Math.round(x.tb * 10) / 10).replace('.', ','))) + '</b>' + dggMotSao(1) + '<span style="color:var(--ui-text-2,#475467)">' + money(x.tong) + ' đánh giá</span></div>';
  }).join('');
}
var DGG_MUC = [['tat', 'Tắt'], ['khen', '4, 5 sao'], ['moi', 'Mọi số sao']];
/* Khung Tự trả lời: ai cũng thấy đang ở mức nào, giám đốc và quản trị đổi được. */
function dggTuGuiHtml(kq) {
  var t = kq.tu_gui || {}, muc = t.muc || 'tat';
  if (!kq.noi) return '';
  var chu = muc === 'tat' ? 'AI soạn sẵn, người đọc rồi bấm gửi.' : muc === 'khen' ? 'Đánh giá mới 4, 5 sao: AI trả lời thẳng trên Google. Từ 1 tới 3 sao: AI soạn sẵn, người đọc rồi gửi.' : 'Mọi đánh giá mới: AI trả lời thẳng trên Google, không ai đọc trước.';
  return '<div class="card" style="padding:14px 16px"><div style="display:flex;align-items:center;gap:8px"><b style="flex:1;min-width:0;font-size:15px;color:var(--ui-ink,#101828)">Tự trả lời đánh giá mới</b>' + ccChip(muc === 'tat' ? 'Đang tắt' : 'Đang bật', muc === 'tat' ? 'x' : 'g') + '</div>' +
    '<div style="font-size:14px;line-height:1.5;color:var(--ui-text-2,#475467);margin-top:4px">' + chu + (muc !== 'tat' && t.boi ? ' ' + h('Người bật: ' + t.boi + ', ' + dggLuc(t.luc) + '.') : '') + '</div>' +
    (t.doi ? '<div style="margin-top:10px">' + ccHang(DGG_MUC.map(function (x) { return ccNutChip('data-dggmuc="' + x[0] + '"', x[1], null, muc === x[0], '#0d9488'); }).join('')) + '</div>' : '') + '</div>';
}
async function dggDatMuc(k, muc) {
  if (muc === ((dggKq.tu_gui || {}).muc || 'tat')) return;
  if (muc !== 'tat' && !(await hoiCo('Bật tự trả lời?', (muc === 'khen' ? 'Đánh giá mới 4, 5 sao' : 'Mọi đánh giá mới, kể cả khách chê,') + ' sẽ được AI trả lời công khai trên Google, không ai đọc lại trước. Đánh giá viết trước lúc bật thì không tự trả lời. Tắt lại lúc nào cũng được.', 'Bật tự trả lời'))) return;
  try {
    var r = await api(DGG_P + 'dat_tu_gui', { muc: muc });
    toast(muc === 'tat' ? 'Đã tắt tự trả lời.' : 'Đã bật tự trả lời.', 3000);
    dggKq.tu_gui = Object.assign({}, dggKq.tu_gui, r);
    if (k.isConnected) k.querySelector('#dggMuc').innerHTML = dggTuGuiHtml(dggKq);
  } catch (e) { toast(errMsg(e), 5000); }
}
/* Hàng chip lọc kèm số đếm, tách riêng để lúc gõ tìm thay được mà không đụng ô đang gõ. */
function dggLocHtml() {
  var kq = dggKq || {}, so = function (ds, t) { var x = (ds || []).filter(function (y) { return y.t === t; })[0]; return x ? x.so : 0; };
  var tongTt = (kq.dem_tt || []).reduce(function (t, x) { return t + (x.t === 'Đã gỡ trên Google' ? 0 : x.so); }, 0);
  var c1 = DGG_TT.filter(function (x) { return x[0] === 'Chưa trả lời' || x[0] === 'Đã trả lời' || so(kq.dem_tt, x[0]) || locTri(DGG.tt).ds.indexOf(x[0]) >= 0; }).map(function (x) {
    return ccNutChip('data-dggtt="' + h(x[0]) + '"', x[1], so(kq.dem_tt, x[0]), DGG.tt === x[0], x[0] === 'Chưa trả lời' ? '#b42318' : '#0d9488');
  }).join('') + ccNutChip('data-dggtt=""', 'Tất cả', tongTt, !DGG.tt);
  var c2 = ccNutChip('data-dggsao=""', 'Mọi số sao', null, !DGG.sao, '#4338ca') + (kq.dem_sao || []).map(function (x) {
    return ccNutChip('data-dggsao="' + x.t + '"', x.t + ' sao', x.so, +DGG.sao === x.t, '#4338ca');
  }).join('');
  var c3 = ccNutChip('data-dggch=""', 'Mọi cửa hàng', null, !DGG.ch, '#075985') + (kq.dem_cua_hang || []).map(function (x) {
    return ccNutChip('data-dggch="' + h(x.t) + '"', h(x.t), x.so, DGG.ch === x.t, '#075985');
  }).join('');
  var c4 = DGG_KHOANG.map(function (x) { return ccNutChip('data-dggkg="' + x[0] + '"', x[1], null, DGG.khoang === x[0], '#075985'); }).join('');
  return locGon([{ ten: 'Trạng thái', tap: DGG.tt, html: ccHang(c1) }, { ten: 'Số sao', tap: String(DGG.sao || ''), html: ccHang(c2) }, { ten: 'Cửa hàng', tap: DGG.ch, html: ccHang(c3) }, { ten: 'Khoảng ngày', ngay: 1, html: ccHang(c4) }]);
}
function dggVe() {
  var kq = dggKq || {}, hs = dggHoSoHtml(kq);
  var k = frame('Đánh giá Google', dggBaoHtml(kq) + '<div id="dggMuc">' + dggTuGuiHtml(kq) + '</div><div class="card" style="padding:12px;display:flex;flex-direction:column;gap:9px">' + hs +
    '<input class="nt" id="dggTim" type="search" aria-label="Tìm đánh giá" placeholder="Tìm tên khách, nội dung" value="' + h(DGG.tim) + '" style="height:46px;text-align:left;font-size:15px;font-weight:400;padding:0 14px">' +
    '<div id="dggLoc">' + dggLocHtml() + '</div></div>' +
    '<div id="dggDs">' + dggDsHtml() + '</div>' +
    (kq.noi ? '<div style="font-size:13px;color:var(--ui-text-2,#475467);text-align:center;margin:6px 0">' + h(kq.luc ? 'Đọc từ Google lúc ' + dggLuc(kq.luc) + ', 15 phút một lần' : 'Hệ thống đọc từ Google 15 phút một lần') + '</div>' +
      '<button type="button" class="btn gh" data-dgglai="1" style="min-height:44px;margin:0 0 20px">Đọc lại từ Google</button>' : ''));
  var o = k.querySelector('#dggTim'), hen = null;
  if (o) o.oninput = function () { clearTimeout(hen); hen = setTimeout(function () { DGG.tim = o.value.trim(); dggTimLai(k); }, 500); };
  ccGanBam(k, async function (e) {
    var t;
    if ((t = e.target.closest('[data-dggtt]'))) { DGG.tt = t.getAttribute('data-dggtt'); return scrDanhGiaGoogle(); }
    if ((t = e.target.closest('[data-dggsao]'))) { DGG.sao = t.getAttribute('data-dggsao'); return scrDanhGiaGoogle(); }
    if ((t = e.target.closest('[data-dggch]'))) { DGG.ch = t.getAttribute('data-dggch'); return scrDanhGiaGoogle(); }
    if ((t = e.target.closest('[data-dggkg]'))) { DGG.khoang = t.getAttribute('data-dggkg'); return scrDanhGiaGoogle(); }
    if ((t = e.target.closest('[data-dggmuc]'))) return dggDatMuc(k, t.getAttribute('data-dggmuc'));
    if ((t = e.target.closest('[data-dggnoi]'))) return dggNoi(t);
    if ((t = e.target.closest('[data-dgglai]'))) {
      t.disabled = true; t.textContent = 'Đang đọc...';
      try { toast((await api(DGG_P + 'doc_lai', {})).bao, 4000); } catch (e2) { toast(errMsg(e2), 5000); }
      if (k.isConnected) scrDanhGiaGoogle();
      return;
    }
    if ((t = e.target.closest('[data-dggthem]'))) return dggThem(k, t);
    if ((t = e.target.closest('[data-dggmo]'))) {
      var ma = t.getAttribute('data-dggmo'), r = (dggKq.dong || []).filter(function (x) { return x.name === ma; })[0];
      go(function () { return scrDggMo(ma, r); });
    }
  });
}
/* Gõ tìm: thay danh sách và số đếm trên chip, không vẽ lại ô đang gõ (gõ telex không giật). */
async function dggTimLai(k) {
  var luot = ++dggLuot;
  try {
    var kq = await api(DGG_P + 'danh_sach', { tt: DGG.tt, sao: DGG.sao, cua_hang: DGG.ch, khoang: DGG.khoang, tim: DGG.tim });
    if (luot !== dggLuot || !k.isConnected) return;
    dggKq = kq; k.querySelector('#dggDs').innerHTML = dggDsHtml();
    var loc = k.querySelector('#dggLoc'), mo = loc.querySelector('[data-lcgn][aria-expanded="true"]'), i = mo && mo.getAttribute('data-lcgn');
    loc.innerHTML = dggLocHtml();
    if (mo) locGonMo(loc, i); /* ô lọc đang sổ thì vẫn sổ */
  } catch (e) { if (luot === dggLuot) toast(errMsg(e), 4000); }
}
async function dggThem(k, nut) {
  var luot = dggLuot;
  nut.disabled = true;
  try {
    var them = await api(DGG_P + 'danh_sach', { tt: DGG.tt, sao: DGG.sao, cua_hang: DGG.ch, khoang: DGG.khoang, tim: DGG.tim, bat_dau: dggKq.dong.length });
    if (luot !== dggLuot || !k.isConnected) return;
    var co = {}; dggKq.dong.forEach(function (x) { co[x.name] = 1; });
    dggKq.dong = dggKq.dong.concat(them.dong.filter(function (x) { return !co[x.name]; })); dggKq.con_nua = them.con_nua;
    k.querySelector('#dggDs').innerHTML = dggDsHtml();
  } catch (e) { nut.disabled = false; toast(errMsg(e), 4000); }
}
async function dggNoi(nut) {
  nut.disabled = true;
  try { location.href = (await api('vagabond.mxh.gg_bat_dau', { ve: 'danh_gia' })).url; }
  catch (e) { nut.disabled = false; toast(errMsg(e), 5000); }
}

/* Phần trên của màn con: khách viết gì, câu đang có trên Google. Vẽ lại được mà không đụng ô đang gõ. */
function dggThanHtml(r) {
  var nhan = function (t) { return '<div style="font-size:13px;font-weight:700;color:var(--ui-text-2,#475467);margin:14px 0 4px">' + h(t) + '</div>'; };
  var chu = function (t) { return '<div style="font-size:15px;line-height:1.6;color:var(--ui-ink,#101828);white-space:pre-wrap;overflow-wrap:anywhere">' + h(t) + '</div>'; };
  return '<div class="card" style="padding:16px"><div style="display:flex;align-items:center;gap:8px"><b style="flex:1;min-width:0;font-size:17px;color:var(--ui-ink,#101828);overflow-wrap:anywhere">' + h(dggTen(r)) + '</b>' + ccChip(dggChuTt(r.trang_thai), r.mau) + '</div>' +
    '<div style="display:flex;align-items:center;gap:8px;flex-wrap:wrap;font-size:13px;color:var(--ui-text-2,#475467);margin:6px 0 10px">' + dggSao(r.sao) + '<span>' + h(r.ten_dia_diem + ' · ' + dggLuc(r.sua_luc) + ' · trên Google') + '</span></div>' +
    chu(dggTomTat(r)) + (r.ban_dich ? nhan('Google dịch') + chu(r.ban_dich) : '') +
    ((r.anh || []).length ? '<div style="display:flex;gap:8px;overflow-x:auto;margin-top:10px">' + r.anh.map(function (u, i) {
      return '<img src="' + h(u) + '" data-dgganh="' + h(u) + '" role="button" tabindex="0" data-phim="1" alt="Ảnh khách gửi ' + (i + 1) + '" loading="lazy" referrerpolicy="no-referrer" onerror="this.remove()" style="width:88px;height:88px;object-fit:cover;border-radius:12px;flex:none;cursor:pointer">';
    }).join('') + '</div>' : '') +
    (r.khach_sua ? '<div style="font-size:14px;font-weight:700;color:#93370d;margin-top:10px">Khách sửa đánh giá sau khi đã trả lời. Đọc lại rồi sửa câu trả lời nếu cần.</div>' : '') +
    (r.link ? '<a href="' + h(r.link) + '" target="_blank" rel="noopener" style="display:inline-flex;align-items:center;min-height:44px;font-size:14px;font-weight:700;color:#175cd3">Mở trên Google</a>' : '') + '</div>' +
    (r.tra_loi ? '<div class="card" style="padding:14px 16px"><div style="font-size:13px;font-weight:700;color:var(--ui-text-2,#475467);margin-bottom:4px">' + h('Câu đang có trên Google' + (r.tra_loi_luc ? ', ' + dggLuc(r.tra_loi_luc) : '') + (r.may_gui ? ', hệ thống tự gửi' : r.nguoi_gui ? ', gửi từ app: ' + r.nguoi_gui : '')) + '</div>' + chu(r.tra_loi) +
      (r.ly_do_tu_choi ? '<div style="font-size:14px;line-height:1.5;color:#b42318;margin-top:8px">' + h('Google từ chối: ' + r.ly_do_tu_choi + ' Sửa câu rồi gửi lại.') + '</div>' : '') +
      (r.trang_thai === 'Chờ Google duyệt' ? '<div style="font-size:14px;color:#93370d;margin-top:8px">Google đang duyệt, duyệt xong khách mới thấy.</div>' : '') + '</div>' : '');
}
/* Màn con của scrDanhGiaGoogle: đọc và trả lời một đánh giá */
async function scrDggMo(ma, r) {
  var k = frame('Trả lời đánh giá', r ? '' : ccCho('Đang mở đánh giá...')), daGo = false, hen = null, daLuu = '';
  var sau = 0; /* lời đọc lúc mở màn về muộn: 1 là đã nhận câu AI mới hơn, 2 là đã nhận cả đánh giá mới hơn */
  var ban = ''; /* 'soan' hay 'gui': một lúc chỉ một việc, để câu gửi đi đúng là câu người bấm đã xác nhận */
  var o = function () { return k.querySelector('#dggChu'); };
  var luu = async function () {
    clearTimeout(hen);
    var el = o(); if (!el || !daGo || el.value === daLuu) return;
    var v = el.value;
    try { await api(DGG_P + 'luu_nhap', { ten: ma, chu: v }); daLuu = v; } catch (e) { /* còn chữ trên màn, lần gõ sau lưu lại */ }
  };
  var ve = function () {
    var go2 = r.trang_thai === 'Đã gỡ trên Google';
    var chu = r.nhap || (r.trang_thai === 'Chưa trả lời' ? '' : r.tra_loi) || '';
    daLuu = chu;
    k.innerHTML = '<div id="dggThan">' + dggThanHtml(r) + '</div>' + (go2 ? '' :
      '<div class="card" style="padding:16px"><label for="dggChu" style="display:block;font-size:15px;font-weight:700;color:var(--ui-ink,#101828);margin-bottom:4px">' + (r.tra_loi ? 'Sửa câu trả lời' : 'Câu trả lời') + '</label>' +
      '<div id="dggGhi" style="font-size:13px;line-height:1.5;color:var(--ui-text-2,#475467);margin-bottom:8px">' + h(dggGhi(r)) + '</div>' +
      '<textarea class="nt" id="dggChu" rows="7" placeholder="Gõ câu trả lời, hoặc bấm Soạn lại để AI viết" style="width:100%;box-sizing:border-box;min-height:170px;height:auto;text-align:left;font-size:16px;font-weight:400;line-height:1.55;padding:12px 14px">' + h(chu) + '</textarea>' +
      '<div style="display:flex;gap:8px;margin-top:12px"><button type="button" class="btn gh" data-dggsoan="1" style="flex:1;margin:0;min-height:48px">' + (chu ? 'Soạn lại' : 'AI soạn') + '</button>' +
      '<button type="button" class="btn" data-dgggui="1" style="flex:2;margin:0;min-height:48px">Gửi lên Google</button></div></div>');
    var el = o();
    if (el) {
      el.oninput = function () { daGo = true; clearTimeout(hen); hen = setTimeout(luu, 1200); };
      el.onblur = luu;
    }
  };
  /* Bản mới từ Google về: thay phần trên; ô đang gõ chỉ thay khi người dùng chưa gõ gì. */
  var nhan = function (moi) {
    var el = o(), giu = el && (ban || daGo || document.activeElement === el);
    r = moi;
    if (giu && r.trang_thai !== 'Đã gỡ trên Google') { k.querySelector('#dggThan').innerHTML = dggThanHtml(r); return; }
    ve();
  };
  if (r) ve();
  k.onclick = async function (e) {
    var t;
    if (e.target.closest('[data-dggthu]')) return scrDggMo(ma, r);
    if ((t = e.target.closest('[data-dgganh]'))) return rndXemAnh(t.getAttribute('data-dgganh'));
    if ((t = e.target.closest('[data-dggsoan]'))) {
      if (ban) return;
      ban = 'soan';
      if (daGo && o().value.trim() && !(await hoiCo('Soạn lại?', 'Câu bạn đang gõ sẽ được thay bằng câu mới.', 'Soạn lại'))) { ban = ''; return; }
      t.disabled = true; t.textContent = 'Đang soạn...';
      await luu(); /* chữ của chính mình lưu xong rồi mới soạn, máy chủ khỏi tưởng người khác vừa sửa */
      if (!k.isConnected || !o()) return;
      var truoc = o().value;
      try {
        var s = await api(DGG_P + 'soan', { ten: ma });
        ban = '';
        if (!k.isConnected || !o()) return; /* sang màn khác, hay khách vừa gỡ đánh giá */
        if (o().value !== truoc) { /* gõ thêm trong lúc chờ: giữ chữ người gõ, lưu lại câu đó */
          t.disabled = false; t.textContent = 'Soạn lại'; daLuu = null; luu();
          toast('Đã giữ câu bạn đang gõ. Muốn câu AI thì bấm Soạn lại.', 4000); return;
        }
        if (s.giu) { sau = 2; r = s.dong; daGo = false; ve(); toast(s.bao, 6000); return; }
        sau = Math.max(sau, 1); r.nhap = s.nhap; r.nhap_boi = s.nhap_boi; o().value = daLuu = s.nhap; daGo = false;
        k.querySelector('#dggGhi').textContent = dggGhi(r);
      } catch (e2) { toast(errMsg(e2), 5000); }
      ban = ''; t.disabled = false; t.textContent = 'Soạn lại';
      return;
    }
    if ((t = e.target.closest('[data-dgggui]'))) {
      if (ban) { if (ban === 'soan') toast('AI đang soạn. Đợi soạn xong, đọc lại rồi gửi.', 4000); return; }
      var chu = o().value.trim();
      if (!chu) { toast('Chưa có câu trả lời. Gõ hoặc bấm AI soạn rồi gửi.', 4000); return; }
      /* Khoá ô và nhớ câu trên Google đang thấy TRƯỚC khi hỏi: bản mới về lúc hộp hỏi còn mở không đổi được gì. */
      var nh = dggNhac(chu), thay = r.tra_loi || '', thoi = function () { ban = ''; if (o()) o().readOnly = false; };
      ban = 'gui'; o().readOnly = true;
      if (!(await hoiCo('Gửi lên Google?', 'Mọi người xem hồ sơ của tiệm trên Google đều đọc được câu này.' + (r.tra_loi ? ' Câu đang có trên Google sẽ được thay.' : '') + (nh ? '\n\n' + nh : ''), 'Gửi lên Google'))) return thoi();
      clearTimeout(hen); t.disabled = true; t.textContent = 'Đang gửi...';
      try {
        var kq = await api(DGG_P + 'gui', { ten: ma, chu: chu, thay: thay });
        toast(kq.bao, kq.ok ? 3000 : 6000);
        if (!k.isConnected) return;
        if (kq.ok) { daGo = false; return back(); }
        sau = 2; daGo = true; nhan(kq.dong); /* giữ câu của mình trong ô, chỉ hiện câu đang có trên Google */
      } catch (e3) { toast(errMsg(e3), 6000); }
      t.disabled = false; t.textContent = 'Gửi lên Google'; thoi();
    }
  };
  try {
    var x = await api(DGG_P + 'xem', { ten: ma });
    if (!k.isConnected) return;
    if (x.trang_thai !== 'Đã gỡ trên Google') {
      if (sau === 2) return;
      if (sau) { x.nhap = r.nhap; x.nhap_boi = r.nhap_boi; }
      if (x.bao) toast(x.bao, 4000);
    }
    nhan(x);
  } catch (e) {
    if (!k.isConnected) return;
    if (r) toast(errMsg(e), 4000); else k.innerHTML = ccLoi(errMsg(e), 'data-dggthu="1"');
  }
}
/* THUẦN: câu nhỏ trên ô trả lời, nói câu đang có là của ai. */
function dggGhi(r) {
  if (r.nhap && /^AI(,|$)/.test(r.nhap_boi || '')) return 'AI soạn sẵn. Đọc lại, sửa cho đúng chuyện của khách rồi gửi.';
  if (r.nhap && /^Câu mẫu(,|$)/.test(r.nhap_boi || '')) return 'Câu mẫu cho khách chỉ chấm sao. Sửa nếu cần rồi gửi.';
  if (r.nhap) return 'Câu đang soạn dở' + (r.nhap_boi ? ' của ' + r.nhap_boi : '') + ', chưa gửi.';
  return 'Câu này hiện công khai trên Google, chỉ gửi khi bạn bấm nút.';
}
