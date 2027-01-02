/* ---------- Doi chieu hoa don mua (Uyen 12/08/2026) ----------

   Uyen noi phieu xong bam Luu ma trang thai khong doi, vi con thieu nut
   Gui nam o cho khac tren man Desk. Man nay gop hai buoc thanh mot nut. */
var dcmNgay = 60, dcmNhom = '', dcmTim = '', dcmPhieu = [], dcmSs = null, dcmMoHet = false;
/* v1053: link tin Zalo báo lệch phiếu giao mở thẳng hoá đơn (/doi-chieu-mua?mo=<mã>). */
var DCM_MO = null;
try { DCM_MO = vgbMoTuDiaChi(location.search, location.pathname, '/doi-chieu-mua'); } catch (eDcmMo) { DCM_MO = null; }

/* v1053: THUẦN. Câu trên đầu danh sách phiếu: máy đã ghép bộ phiếu nào và chắc tới đâu. */
function dcmCauMayChon(kq) {
  if (kq.may_noi && (kq.phieu_da_noi || []).length) return 'Máy đã tự nối vì khớp đủ số lượng và tiền từng món. Kế toán kiểm rồi ghi sổ.';
  if ((kq.phieu_da_noi || []).length) return '';
  var n = (kq.may_chon || []).length, dot = n > 1 ? 'ghép ' + n + ' đợt giao' : 'chọn 1 phiếu';
  if (!n) return '';
  if (kq.may_chon_kieu === 'khop') return 'Máy đã ' + dot + ' vừa đúng số lượng trên hoá đơn.';
  if (kq.may_chon_kieu === 'du') return 'Máy đã ' + dot + ' đủ hàng cho hoá đơn, phiếu còn dư. Xem lại từng món bên dưới.';
  return 'Máy đã ' + dot + ' nhưng vẫn chưa đủ số trên hoá đơn. Xem món thiếu bên dưới.';
}

// Tiền gốc khớp không có nghĩa lượng chưa được hóa đơn khác sử dụng.
function dcmCanCuConLai(s) {
  if (s.khop || !(s.hd_da_dung || []).length) return '';
  return '<div class="card" style="padding:14px;font-size:13px;line-height:1.6;background:#fffbeb">' +
    '<b>Phiếu nhập đã được dùng cho hoá đơn khác</b><br>' +
    'Tiền hàng gốc các phiếu đã chọn: ' + money(s.tien_pnk_goc) + ' đ. ' +
    'Tiền hàng còn lại trên các phiếu: ' + money(s.tien_pnk) + ' đ.<br>' +
    'Số tiền này có thể gồm món không thuộc hoá đơn hoặc khác đơn vị; cần đối chiếu từng món bên dưới.<br>' +
    'Nhờ kế toán kiểm tra đầu nối của ' + h(s.hd_da_dung.join(', ')) + '. ' +
    'Nếu đầu nối đó đúng, chọn phiếu nhập còn hàng của lần giao tương ứng. ' +
    'Nếu nối nhầm, kế toán cần xử lý chứng từ đó trước. Không nhập thêm kho hoặc tăng số lượng để vượt cảnh báo.' +
    '</div>';
}

async function scrDoiChieuMua() {
  if (qvChan('DCM')) return;
  if (DCM_MO) {
    var moDcm = DCM_MO; DCM_MO = null; dcmPhieu = []; dcmSs = null;
    return go(function () { return scrDcmXem(moDcm); });
  }
  frame('Đối chiếu hoá đơn mua', '<div class="emp"><div class="e1">⏳</div><div>Đang đọc hoá đơn...</div></div>');
  var kq;
  try { kq = await api('vagabond.doi_chieu_mua.danh_sach', { so_ngay: dcmNgay, nhom: dcmNhom, tu_khoa: dcmTim }); }
  catch (e) {
    frame('Đối chiếu hoá đơn mua', '<div class="emp"><div class="e1">🔒</div><div>' + h((e && e.message) || 'Không mở được') + '</div></div>');
    return;
  }
  var ds = kq.hd || [];

  var html = '<div class="card" style="padding:13px 14px">' +
    '<div style="font-size:12px;color:#98a2b3">ĐỐI CHIẾU HOÁ ĐƠN MUA · ' + ngayNgan(kq.tu) + ' - ' + ngayNgan(kq.den) + '</div>' +
    '<div style="font-size:13.5px;color:#374151;line-height:1.6;margin-top:4px">' +
    'Chọn một hoá đơn nhà cung cấp còn nháp, máy tìm phiếu nhập kho khớp và chỉ ra chỗ lệch. ' +
    'Một nút <b>Khớp và ghi sổ</b> làm cả hai việc: nối phiếu rồi ghi sổ.</div>' +
    mkNhacCat(kq.bi_cat, 'hoá đơn') + '</div>';

  html += locGonThe([{ ten: 'Trạng thái', tap: dcmNhom, html: kmHangChip(
    (kq.nhom || []).map(function (n) {
      var so = (kq.dem || {})[n.k] || 0;
      if (!so && n.k) return '';
      return posChipNut('data-dcmnhom="' + h(n.k) + '"', n.ic + ' ' + n.ten + ' ' + so, dcmNhom === n.k);
    }).join('')) },
    { ten: 'Khoảng ngày', ngay: 1, html: mkChipNgay([[30, '30 ngày'], [60, '60 ngày'], [90, '3 tháng'], [365, '1 năm']], dcmNgay, 'data-dcmngay') }]);
  html += mkOTim('dcmTim', dcmTim, 'Tìm theo mã phiếu, tên nhà cung cấp, số hoá đơn NCC...');

  if (!ds.length) {
    html += '<div class="card"><div class="emp" style="padding:26px"><div class="e1">🫙</div><div>Không có hoá đơn nào ở nhóm này.</div></div></div>';
  } else {
    html += '<div class="lst">' + ds.map(function (d) {
      return '<div class="shi" data-dcm="' + h(d.name) + '" style="display:flex;gap:10px;align-items:flex-start;padding:12px 14px;border-bottom:1px solid #f2f4f7;cursor:pointer">' +
        '<div style="flex:1;min-width:0"><b style="font-size:14px">' + h(d.supplier_name || d.supplier) + '</b>' +
        '<div style="font-size:12px;color:#98a2b3">' + h(d.name) + ' · ' + ngayNgan(d.posting_date) +
        (d.bill_no ? ' · HĐ NCC ' + h(d.bill_no) : '') + '</div>' +
        '<div style="margin-top:4px">' + dcmChip(d) + '</div></div>' +
        '<div style="text-align:right;white-space:nowrap"><b>' + money(d.grand_total) + '</b></div></div>';
    }).join('') + '</div>';
  }

  var b = frame('Đối chiếu hoá đơn mua', html);
  b.onclick = function (e) {
    var t = e.target.closest('[data-dcmngay]');
    if (t) { dcmNgay = parseInt(t.getAttribute('data-dcmngay'), 10); return go(scrDoiChieuMua, true); }
    t = e.target.closest('[data-dcmnhom]');
    if (t) { dcmNhom = t.getAttribute('data-dcmnhom'); return go(scrDoiChieuMua, true); }
    t = e.target.closest('[data-dcm]');
    if (t) { var nm = t.getAttribute('data-dcm'); dcmPhieu = []; dcmSs = null; dcmMoHet = false; return go(function () { return scrDcmXem(nm); }); }
  };
  var o = document.getElementById('dcmTim');
  if (o) o.onchange = function () { dcmTim = o.value; go(scrDoiChieuMua, true); };
}

/* v1182: thẻ nói tờ này đã bị thay, hay thay cho tờ nào, kèm nút mở tờ kia. */
function dcmTheThay(tt, d) {
  if (!tt || !(tt.bi_thay || tt.thay_cho)) return '';
  var kia = tt.to || null, chu;
  if (tt.bi_thay) {
    chu = +d.docstatus === 1
      ? 'Tờ này đã ghi sổ. Kế toán xem lại để không ghi chi phí và công nợ hai lần.'
      : cint0(d.vgb_huy) ? 'Bản nháp này đã huỷ, không cần đối chiếu nữa.'
        : 'Không đối chiếu, không ghi sổ tờ này. Làm trên hoá đơn mới.';
  } else {
    chu = kia && kia.docstatus === 1
      ? 'Tờ cũ đã ghi sổ. Kế toán xử lý tờ cũ trước rồi mới ghi sổ tờ này.'
      : 'Tờ cũ không còn hiệu lực. Đối chiếu và ghi sổ trên tờ này.';
  }
  return '<div class="card" style="padding:13px 14px;background:#f5f3ff;border:1.5px solid #c4b5fd">' +
    '<b style="font-size:14px;color:#5b21b6">🔁 ' + (tt.bi_thay ? 'Hoá đơn này hết hiệu lực: ' + h(tt.bi_thay) : 'Hoá đơn này thay cho hoá đơn ' + h(tt.thay_cho)) + '</b>' +
    '<div style="font-size:13px;color:#4c1d95;line-height:1.65;margin-top:5px">' + chu + '</div>' +
    (kia ? '<button class="btn gh" data-dcmthay="' + h(kia.name) + '" style="margin:9px 0 0;width:100%">' + (tt.bi_thay ? 'Mở hoá đơn mới ' : 'Mở hoá đơn cũ ') + h(kia.name) + '</button>' : '') +
    '</div>';
}

function dcmGanMoThay() {
  Array.prototype.forEach.call(document.querySelectorAll('[data-dcmthay]'), function (n) {
    n.onclick = function (e) {
      e.stopPropagation();
      var ten = n.getAttribute('data-dcmthay'); dcmPhieu = []; dcmSs = null;
      go(function () { return scrDcmXem(ten); });
    };
  });
}

function dcmChip(d) {
  var the = function (bg, fg, chu, tieu) {
    return '<span' + (tieu ? ' title="' + h(tieu) + '"' : '') + ' style="display:inline-block;background:' + bg + ';color:' + fg + ';font-size:12px;font-weight:700;border-radius:999px;padding:3px 10px;margin:2px 5px 0 0;white-space:nowrap">' + chu + '</span>';
  };
  /* v526 vong 4: nhan gon "🧾 Hồ sơ · 0123", cau day du trong title (AGENTS.md muc 18). */
  if (d.ho_so_chi) return the('#dbeafe', '#1e40af', '🧾 Hồ sơ · ' + h(String(d.ho_so_chi).slice(-4)),
    'Chứng từ (hoá đơn đến sau) của hồ sơ ' + d.ho_so_chi + ', không ghi sổ');
  /* v1182: nhà cung cấp đã xuất tờ khác thay cho tờ này (hd_thay_the.py). */
  var thay = d.vgb_to_thay_the ? the('#ede9fe', '#5b21b6', '🔁 Hết hiệu lực', d.vgb_to_thay_the) : '';
  if (d.nhom === 'xong') return the('#dcfce7', '#166534', '✅ Đã ghi sổ') + thay;
  if (d.nhom === 'huy') return the('#fee2e2', '#991b1b', '🚫 Đã huỷ') + thay;
  if (d.noi_cu) return the('#fee2e2', '#991b1b', '⚠️ Phiếu nhập đã bị hoá đơn khác lấy, nối lại');
  /* v666: tờ hoá đơn điều chỉnh không nối phiếu nhập, chờ ghi sổ sau tờ gốc. */
  if (d.dieu_chinh && d.nhom === 'cho_ghi_so') return the('#ede9fe', '#5b21b6', '🧾 Hoá đơn điều chỉnh, chờ ghi sổ');
  if (d.nhom === 'cho_ghi_so') return the('#dbeafe', '#1e40af', '📒 Đã nối phiếu, chờ ghi sổ');
  if (d.nhom === 'khong_thay') return the('#f3f4f6', '#4b5563', '❓ Không thấy phiếu nhập nào');
  if (d.nhom === 'lech') {
    return the('#fee2e2', '#991b1b', '⚠️ Lệch ' + money(Math.abs(d.lech || 0)) + ' đ') +
      the('#f3f4f6', '#4b5563', d.so_phieu_goi_y + ' phiếu gợi ý');
  }
  return the('#fef3c7', '#92400e', '🔍 Chờ đối chiếu') + the('#f3f4f6', '#4b5563', (d.so_phieu_goi_y || 0) + ' phiếu gợi ý');
}

async function scrDcmXem(name) {
  if (qvChan('DCM')) return;
  frame('Đối chiếu ' + name, '<div class="emp"><div class="e1">⏳</div></div>');
  var kq;
  try { kq = await api('vagabond.doi_chieu_mua.xem', { name: name }); }
  catch (e) { frame('Đối chiếu', '<div class="emp"><div class="e1">⚠️</div><div>' + h((e && e.message) || 'Không đọc được') + '</div></div>'); return; }
  var d = kq.hd || {};
  var gy = kq.goi_y || [];

  /* Lan dau mo: tick san. Hoa don da noi phieu tu truoc thi tick DUNG may
     phieu do, chua noi gi thi tick phieu may chấm điểm cao nhất. Người
     dùng vẫn bỏ tick hoặc chọn thêm phiếu khác được. */
  if (!dcmPhieu.length) {
    if ((kq.phieu_da_noi || []).length) dcmPhieu = kq.phieu_da_noi.slice();
    else if ((kq.may_chon || []).length) dcmPhieu = kq.may_chon.slice();
    /* Hoá đơn chưa gắn mã hàng thì máy không ghép được: vẫn so với phiếu gần nhất để hiện nút Gắn mã. */
    else if (gy.length) dcmPhieu = [gy[0].name];
  }

  async function veSoSanh() {
    var o = document.getElementById('dcmSs');
    if (!o) return;
    if (!dcmPhieu.length) { o.innerHTML = '<div class="card" style="padding:14px;font-size:13px;color:#6b7280">Chọn ít nhất một phiếu nhập để đối chiếu.</div>'; return; }
    o.innerHTML = '<div class="card" style="padding:14px;font-size:13px;color:#6b7280">Đang đối chiếu...</div>';
    try { dcmSs = await api('vagabond.doi_chieu_mua.so_sanh', { name: name, phieu: JSON.stringify(dcmPhieu) }); }
    catch (e) { o.innerHTML = '<div class="card" style="padding:14px;font-size:13px;color:#b3261e">' + h((e && e.message) || 'Không đối chiếu được') + '</div>'; return; }
    var s = dcmSs;
    var html = '<div class="card" style="padding:13px 14px;background:' + (s.khop ? '#f0fdf4' : '#fffbeb') + ';border:1.5px solid ' + (s.khop ? '#86efac' : '#fcd34d') + '">' +
      '<div style="display:flex;justify-content:space-between"><span style="font-size:13px;color:#374151">Tiền hàng trên hoá đơn</span><b>' + money(s.tien_hd) + ' đ</b></div>' +
      /* v666: tờ gốc có hoá đơn điều chỉnh thì so với phiếu nhập bằng tiền SAU điều chỉnh. */
      (s.tien_dieu_chinh ? '<div style="display:flex;justify-content:space-between;margin-top:4px"><span style="font-size:13px;color:#374151">Hoá đơn điều chỉnh ' +
        dcmDsDc(s.cac_to_dieu_chinh) +
        '</span><b>' + money(s.tien_dieu_chinh) + ' đ</b></div>' +
        '<div style="display:flex;justify-content:space-between;margin-top:4px"><span style="font-size:13px;color:#374151;font-weight:700">Tiền hàng sau điều chỉnh</span><b>' + money(s.tien_hd_sau) + ' đ</b></div>' : '') +
      '<div style="display:flex;justify-content:space-between;margin-top:4px"><span style="font-size:13px;color:#374151">Tiền hàng phiếu nhập còn lại' + ((s.hd_da_dung || []).length ? ' (sau ' + h(s.hd_da_dung.join(', ')) + ')' : '') + '</span><b>' + money(s.tien_pnk) + ' đ</b></div>' +
      '<div style="display:flex;justify-content:space-between;margin-top:6px;padding-top:6px;border-top:1px solid rgba(0,0,0,.08)">' +
      '<b style="font-size:13.5px;color:' + (s.khop ? '#15803d' : '#92400e') + '">' + (s.khop ? '✅ Khớp' : '⚠️ Lệch') + '</b>' +
      '<b style="color:' + (s.khop ? '#15803d' : '#92400e') + '">' + (s.lech_tien ? money(s.lech_tien) + ' đ' : '0 đ') + '</b></div>' +
      (s.khop ? '' : '<div style="font-size:12px;color:#92400e;margin-top:6px;line-height:1.5">Lệch dưới ' + money(s.nguong_lech) + ' đ thì máy vẫn coi là khớp, vì đó thường là làm tròn thuế.</div>') +
      '</div>';

    html += dcmCanCuConLai(s);
    html += '<div class="sec">Từng món</div><div class="card">';
    /* Tu v315 moi con so deu kem DON VI, va lech don vi duoc noi rieng ra.
       Truoc do man nay in "Hoa don 4 x 280.000" canh "Phieu nhap 4 x 161.000"
       roi ket luan chi lech gia, trong khi mot ben la 4 gram con ben kia la
       4 tui tuc 4.000 gram. Cai sai nguy hiem nhat lai la cai khong ai thay. */
    (s.dong || []).forEach(function (r) {
      var lechDvt = !!r.lech_dvt;
      /* Cung so luong ma khac cai ten don vi thi KHONG phai loi: luc noi may
         tu doi ten dong hoa don theo phieu nhap. Van noi cho nguoi ta biet,
         vi nhin hai cot thay "Goi" canh "Kg" la de tuong minh go nham. */
      var khacTen = !!r.khac_ten_dvt;
      var noiCu = !!r.noi_cu;
      var lech = lechDvt || noiCu || Math.abs(r.lech_sl) > 0.0001 || Math.abs(r.lech_gia) > 0.005 || !r.co_phieu;
      /* v666 (Gourmet Partner 33387): dòng đã bị đổi sang đơn vị khác với đơn vị
         nhà cung cấp ghi (20 Thùng thay vì 20 KG, thành 200 kg) thì cần đường đưa
         về đúng đơn vị trên hoá đơn điện tử, giữ nguyên số lượng và tiền; rồi
         mới quy đổi theo phiếu nhập. Hiện khi dòng lệch đơn vị hay lệch số lượng. */
      var nutVeDvtNcc = (kq.lam_duoc && !(r.goi_y_tach || []).length && r.dvt_ncc && r.item_code && !r.da_noi && r.co_phieu &&
        (lechDvt || Math.abs(r.lech_sl) > 0.0001) &&
        String(r.dvt_ncc).toLowerCase() !== String(r.dvt_hd || '').toLowerCase() &&
        String(r.dvt_ncc).toLowerCase() !== String(r.dvt_pnk || '').toLowerCase())
        ? '<button class="btn gh" data-dcmdvt="' + h(String(r.idx)) + '" data-dvt="' + h(r.dvt_ncc) +
          '" style="margin:7px 0 2px;padding:10px 14px;min-height:44px;font-size:13px">Đưa về đơn vị trên hoá đơn điện tử (' + h(r.dvt_ncc) + ')</button>'
        : '';
      /* Phieu nhap hien LUONG CON LAI cho to nay, kem so da nhan va ten hoa
         don da lay, chu khong hien nguyen so da nhan. HĐ 3019 ngay 10/09/2026:
         man in "Phieu nhap 6 Hop" trong khi 3 hop da bi to khac ghi so, ke
         toan bam ghi so moi biet. */
      var ctPnk = '';
      if (r.co_phieu) {
        ctPnk = 'Phiếu nhập còn ' + num(r.sl_pnk) + ' ' + h(r.dvt_pnk || '') + ' × ' + money(r.gia_pnk);
        if (Math.abs((r.sl_pnk_nhan || 0) - (r.sl_pnk || 0)) > 0.0001) {
          ctPnk += '<div style="font-size:11px;color:#92400e">đã nhận ' + num(r.sl_pnk_nhan) +
            ((r.da_dung_hd || []).length ? ', hoá đơn ' + h((r.da_dung_hd || []).join(', ')) + ' đã lấy phần kia' : '') + '</div>';
        }
      } else {
        ctPnk = '<b style="color:#b3261e">không có trong phiếu</b>';
      }
      html += '<div style="padding:10px 14px;border-bottom:1px solid #f2f4f7;background:' + (lech ? '#fef2f2' : '#fff') + '">' +
        '<div style="font-size:13.5px;font-weight:600">' + h(r.item_name || r.item_code) + '</div>' +
        '<div style="display:flex;justify-content:space-between;gap:10px;font-size:12px;color:#6b7280;margin-top:3px">' +
        '<span>Hoá đơn ' + num(r.sl_hd) + ' ' + h(r.dvt_hd || '') + ' × ' + money(r.gia_hd) + '</span>' +
        '<span style="text-align:right">' + ctPnk + '</span></div>' +
        /* v1053: ba số cạnh nhau, biết ngay bên nào đúng với phiếu giao. */
        (r.sl_giao != null ? '<div style="font-size:13px;color:#0B7C93;margin-top:3px">Phiếu giao hàng ghi <b>' + num(r.sl_giao) + ' ' + h(r.dvt_pnk || '') + '</b></div>' : '');

      /* CHUA GAN MA HANG. Khoi nay tung nam TRONG nhanh "lech don vi", nen
         dong khong co ma ma khong lech don vi thi khong hien nut nao: Uyen
         doc chu "khong co trong phieu" roi khong biet lam gi tiep (LARAFARM
         PNK-2026-00027, 10/09/2026). Nay hien doc lap, cu khong co ma la co
         nut. Day la ca chiem gan het so dong dang hong (9.985 tren 11.351
         dong, ngay 31/08/2026). */
      if (!r.item_code) {
        html += '<div style="font-size:12px;color:#b3261e;margin-top:3px;line-height:1.55">' +
          '<b>Dòng này chưa gắn mã hàng.</b> Máy chưa biết "' + h(r.item_name || '') +
          '" là món nào bên mình nên không đối chiếu với kho được.</div>';
      }
      /* Goi y tu chinh phieu nhap dang chon: mon khong ai nhac toi ma cung
         so luong, cung don gia voi dong nay thi gan nhu chac la mot mon goi
         hai ten. Mot nut, gan xong la khop. */
      if (!r.co_phieu && kq.lam_duoc && !r.da_noi && (r.goi_y_phieu || []).length) {
        html += '<div style="font-size:12px;color:#166534;margin-top:4px;line-height:1.55">Trên phiếu nhập có món cùng số lượng, cùng đơn giá:</div>' +
          (r.goi_y_phieu || []).map(function (g) {
            return '<button class="btn gh" data-dcmgoiy="' + h(String(r.idx)) + '" data-ma="' + h(g.item_code) +
              '" data-doi="' + (r.item_code ? 1 : 0) + '" style="margin:6px 6px 2px 0;padding:7px 12px;font-size:12.5px">' +
              (r.item_code ? 'Đổi sang ' : 'Chọn ') + h(g.item_name || g.item_code) + '</button>';
          }).join('');
      }
      /* v1012: nhà cung cấp gộp nhiều mã vào một dòng (nến số 0, 1, 2 ghi chung
         200 cái). Máy chủ chỉ gợi ý khi cộng lại đúng số và chỉ có một cách ghép. */
      var gt = r.goi_y_tach || [];
      if (kq.lam_duoc && gt.length) {
        /* Nút trước, danh sách mã thu gọn phía sau (2b điều 17): phiếu có thể nhiều dòng. */
        html += '<button class="btn" data-dcmtach="' + h(String(r.idx)) + '" style="margin:8px 0 4px;padding:10px 14px;min-height:44px;font-size:14px;width:100%">Tách thành ' + gt.length + ' dòng và nối phiếu</button>' +
          '<details style="font-size:13px;color:#166534"><summary style="display:flex;align-items:center;min-height:44px;cursor:pointer"><b>Hoá đơn gộp chung ' + gt.length + ' mã của phiếu nhập, xem từng mã</b></summary>' +
          gt.map(function (x) { return '<div style="display:flex;justify-content:space-between;gap:10px;color:#374151;margin:3px 0"><span>' + h(x.item_name || x.item_code) + '</span><b style="white-space:nowrap">' + num(x.sl) + ' ' + h(x.dvt) + '</b></div>'; }).join('') + '</details>';
      }
      /* Dong con dau "may doan" van la dong CHO CHOT du o ma da co chu
         (nguoi go thang tren luoi Desk): he so luc do con la 1 (Codex #358). */
      if ((!r.item_code || r.vgb_mon_may_doan) && kq.lam_duoc && !r.da_noi) {
        html += '<button class="btn gh" data-dcmgan="' + h(String(r.idx)) +
          /* Mon ke toan da go thang tren luoi phai di kem, khong thi hop chon
             de loi doan cu len dau va mot cai bam la de mat (Codex #358). */
          '" data-mahien="' + h(String(r.item_code || '')) +
          '" style="margin:7px 0 2px;padding:7px 12px;font-size:12.5px">Gắn mã hàng cho dòng này</button>';
      }
      if (noiCu) {
        html += '<div style="font-size:12px;color:#b3261e;margin-top:4px;line-height:1.55"><b>Dấu nối cũ không còn dùng được.</b> ' +
          'Dòng này nối vào ' + h(r.da_noi || '') + ' từ trước, nhưng hoá đơn ' + h((r.da_dung_hd || []).join(', ')) +
          ' đã ghi sổ lấy mất lượng đó. Bấm nối lại để máy gỡ dấu cũ và chia theo lượng còn thật.</div>';
      }

      if (lechDvt) {
        html += '<div style="font-size:12px;color:#b3261e;margin-top:3px;line-height:1.55"><b>Hai bên khác đơn vị.</b> Quy về ' + h(r.dvt_kho || '') +
          ' thì hoá đơn là ' + num(r.ton_hd) + ' còn phiếu nhập là ' + num(r.ton_pnk) + '.' +
          (r.dvt_ncc ? ' Nhà cung cấp ghi đơn vị "' + h(r.dvt_ncc) + '" trên hoá đơn điện tử, hệ chưa biết đó là đơn vị nào của mình.' : '') +
          '</div>' +
          /* v666 (Gourmet Partner 33387): quy về kho hai bên BẰNG NHAU (20 KG và
             2 Thùng cùng 20.000 g) thì chỉ khác cách đếm. Nút đổi tên đơn vị giữ
             nguyên số 20 sẽ thành 20 Thùng = 200 kg; ở đây phải QUY ĐỔI: 2 Thùng,
             đơn giá tính lại, thành tiền giữ nguyên. Không bằng nhau mới hiện nút cũ. */
          (kq.lam_duoc && r.dvt_pnk && !r.da_noi && r.hs_pnk && Math.abs((r.ton_hd || 0) - (r.ton_pnk || 0)) < 0.0001
            ? '<button class="btn" data-dcmdvt="' + h(String(r.idx)) + '" data-dvt="' + h(r.dvt_pnk) + '" data-quydoi="1"' +
              ' data-slmoi="' + h(String(r.ton_hd / r.hs_pnk)) + '" data-giamoi="' + h(String(r.tien_hd / (r.ton_hd / r.hs_pnk))) +
              '" style="margin:7px 0 2px;padding:10px 14px;min-height:44px;font-size:13px">Quy về ' + num(r.ton_hd / r.hs_pnk) + ' ' + h(r.dvt_pnk) +
              ' × ' + money(r.tien_hd / (r.ton_hd / r.hs_pnk)) + ' (thành tiền giữ nguyên)</button>'
            : (kq.lam_duoc && r.dvt_pnk && !r.da_noi
              ? '<button class="btn gh" data-dcmdvt="' + h(String(r.idx)) + '" data-dvt="' + h(r.dvt_pnk) +
                '" style="margin:7px 0 2px;padding:7px 12px;font-size:12.5px">Đổi đơn vị dòng này thành ' + h(r.dvt_pnk) + '</button>'
              : '')) +
          nutVeDvtNcc +
          /* KHAI HAN DON VI CUA NHA CUNG CAP VAO MON. Nut tren chi chua
             DONG NAY; thang sau nha cung cap gui to khac la lech y nguyen.
             Nut duoi day chua CAI GOC: khai mot lan cho mon, tu do ve sau
             may doc dung don vi do. Anh Viet 31/08/2026: "anh chang hieu
             anh phai lam gi de no khong lech". Day la cai phai lam. */
          (kq.lam_duoc && r.dvt_ncc && r.item_code && !r.da_noi
            ? '<button class="btn gh" data-dcmkhai="' + h(r.item_code) + '" data-dvt="' + h(r.dvt_ncc) +
              '" data-slhd="' + h(String(r.sl_hd)) + '" data-slpnk="' + h(String(r.co_phieu ? r.sl_pnk : 0)) +
              '" data-hspnk="' + h(String(r.hs_pnk || 0)) + '" data-kho="' + h(r.dvt_kho || '') +
              '" style="margin:7px 0 2px 8px;padding:7px 12px;font-size:12.5px">Khai đơn vị "' + h(r.dvt_ncc) + '" cho món này</button>'
            : '');
      } else {
        html += (khacTen ? '<div style="font-size:12px;color:#166534;margin-top:3px;line-height:1.55">Hoá đơn ghi <b>' + h(r.dvt_hd || '') + '</b>, phiếu nhập ghi <b>' + h(r.dvt_pnk || '') + '</b>, hai bên cùng ' + num(r.ton_hd) + ' ' + h(r.dvt_kho || '') + ' nên không sao. Lúc nối máy tự đổi tên đơn vị dòng hoá đơn cho khớp phiếu nhập.</div>' : '') +
          (r.co_phieu && !(kq.lam_duoc && gt.length) && Math.abs(r.lech_sl) > 0.0001 ? '<div style="font-size:12px;color:#b3261e;margin-top:2px">Lệch số lượng ' + num(r.lech_sl) + ' ' + h(r.dvt_kho || '') + ' (tính gộp các dòng cùng món trên hoá đơn so với phần phiếu còn lại)</div>' : '') +
          (r.co_phieu && Math.abs(r.lech_gia) > 0.005 ? '<div style="font-size:12px;color:#b3261e;margin-top:2px">Lệch đơn giá ' + money(r.lech_gia) + ' đ mỗi ' + h(r.dvt_kho || '') + '</div>' : '') +
          nutVeDvtNcc;
      }
      html += '</div>';
    });
    html += '</div>';

    /* Lech gia ma nguoi dang dung khong co quyen vuot: noi truoc o day chu
       dung de ho bam Ghi so roi moi an mot cau chan. Anh Viet 26/08/2026. */
    var lechGia = (s.dong || []).filter(function (r) { return r.co_phieu && !r.lech_dvt && Math.abs(r.lech_gia) > 0.005; }).length;
    if (lechGia && !s.vuot_lech_gia_duoc) {
      html += '<div class="card" style="padding:12px 14px;background:#fffbeb;border:1.5px solid #fcd34d">' +
        '<b style="font-size:13.5px;color:#92400e">Giá trên hoá đơn khác giá phiếu nhập</b>' +
        '<div style="font-size:12.5px;color:#7c2d12;line-height:1.65;margin-top:3px">' +
        'Hay gặp khi đặt hàng lúc còn khuyến mãi mà nhà cung cấp xuất hoá đơn sau khi hết chương trình. ' +
        'Hàng đã về kho nên tờ này vẫn ghi sổ được, nhưng phải là kế toán ghi. ' +
        'Nhờ kế toán mở màn này ghi sổ giúp, hoặc đề nghị nhà cung cấp phát hành lại hoá đơn theo giá đã đặt.' +
        '</div></div>';
    }

    if (s.so_noi_cu) {
      html += '<div class="card" style="padding:12px 14px;background:#fef2f2;border:1.5px solid #fecaca">' +
        '<b style="font-size:13.5px;color:#b3261e">Phiếu nhập đã bị hoá đơn khác lấy mất lượng</b>' +
        '<div style="font-size:12.5px;color:#7f1d1d;line-height:1.65;margin-top:3px">' +
        'Tờ này nối phiếu từ trước, sau đó hoá đơn ' + h((s.hd_da_dung || []).join(', ')) +
        ' đã ghi sổ và lấy mất một phần lượng của phiếu. Ghi sổ bây giờ là bị chặn. ' +
        'Bấm <b>Nối phiếu</b> lại để máy gỡ dấu nối cũ và chia theo lượng còn thật; ' +
        'nếu phiếu còn thiếu thì chọn thêm phiếu nhập khác của nhà cung cấp này.' +
        '</div>' +
        (kq.lam_duoc ? '<button class="btn gh" id="dcmBoNoi" style="margin:9px 0 0;width:100%">Bỏ nối, chọn lại phiếu từ đầu</button>' : '') +
        '</div>';
    }

    if (s.so_lech_dvt) {
      html += '<div class="card" style="padding:12px 14px;background:#fef2f2;border:1.5px solid #fecaca">' +
        '<b style="font-size:13.5px;color:#b3261e">Chưa nối được vì lệch đơn vị</b>' +
        '<div style="font-size:12.5px;color:#7f1d1d;line-height:1.65;margin-top:3px">' +
        'Hoá đơn điện tử của nhà cung cấp ghi đơn vị mà hệ chưa biết, nên máy hạ về đơn vị kho. ' +
        'Tiền vẫn đúng nhưng số lượng sai, nối vào là hỏng giá vốn và tồn kho. ' +
        'Khai đơn vị đó vào bảng quy đổi của món rồi tải lại hoá đơn, hoặc sửa đơn vị dòng hoá đơn cho đúng.' +
        '</div></div>';
    }

    if ((s.thua || []).length) {
      html += '<div class="sec">Có trong phiếu nhập mà hoá đơn không nhắc tới</div>' +
        '<div class="card" style="padding:12px 14px;font-size:13px;color:#92400e;line-height:1.7">' +
        'Hàng đã về kho mà tờ hoá đơn này không tính tiền. Có thể nhà cung cấp xuất hoá đơn làm nhiều lần, cũng có thể chọn nhầm phiếu.<br>' +
        (s.thua || []).map(function (x) { return '· ' + h(x.item_name || x.item_code) + ' · còn ' + num(x.sl_pnk) + ' ' + h(x.dvt_pnk || '') + ' · ' + money(x.tien_pnk) + ' đ'; }).join('<br>') +
        '</div>';
    }
    o.innerHTML = html;
  }

  var html = '<div class="card" style="padding:13px 14px">' +
    '<div style="font-size:12px;color:#98a2b3">HOÁ ĐƠN NHÀ CUNG CẤP</div>' +
    '<b style="font-size:17px">' + h(d.supplier_name || d.supplier) + '</b>' +
    '<div style="font-size:12.5px;color:#6b7280;margin-top:3px">' + h(d.name) + ' · ' + ngayNgan(d.posting_date) +
    (d.bill_no ? ' · số ' + h(d.bill_no) : '') + '</div>' +
    '<div style="display:flex;justify-content:space-between;margin-top:8px"><span style="font-size:13px;color:#374151">Tổng hoá đơn</span><b style="font-size:16px">' + money(d.grand_total) + ' đ</b></div>' +
    '<div style="margin-top:6px">' + dcmChip({ nhom: kq.nhom, noi_cu: kq.noi_cu, so_phieu_goi_y: gy.length, ho_so_chi: kq.ho_so_chi, vgb_to_thay_the: d.vgb_to_thay_the }) + '</div>' + vinKhoi(kq.viec_in) + '</div>' + dcmTheThay(kq.thay_the, d);

  /* To sinh tu hoa don dien tu ma tong tien lech ban goc: noi ngay o day,
     truoc khi nguoi ta ngoi doi chieu tung mon. Anh Viet 26/08/2026. */
  if (kq.hddt && kq.hddt.viec !== 'khop') {
    html += '<div class="card" style="padding:13px 14px;background:#fef2f2;border:1.5px solid #fecaca">' +
      '<b style="font-size:13.5px;color:#b3261e">Lệch so với hoá đơn điện tử của nhà cung cấp</b>' +
      '<div style="display:flex;justify-content:space-between;margin-top:6px;font-size:13px;color:#374151">' +
      '<span>Tổng trên hoá đơn điện tử ' + h(kq.hddt.so) + '</span><b>' + money(kq.hddt.tong) + ' đ</b></div>' +
      '<div style="display:flex;justify-content:space-between;margin-top:3px;font-size:13px;color:#374151">' +
      '<span>Tổng trên phiếu này</span><b>' + money(d.grand_total) + ' đ</b></div>' +
      '<div style="display:flex;justify-content:space-between;margin-top:6px;padding-top:6px;border-top:1px solid rgba(0,0,0,.08)">' +
      '<b style="color:#b3261e">Phiếu đang ' + (kq.hddt.viec === 'thieu' ? 'thiếu' : 'thừa') + '</b>' +
      '<b style="color:#b3261e">' + money(kq.hddt.lech) + ' đ</b></div>' +
      '<div style="font-size:12.5px;color:#7f1d1d;line-height:1.65;margin-top:7px">' +
      'Số trên hoá đơn điện tử là số nhà cung cấp đã gửi cơ quan thuế, còn lệch thì không ghi sổ được. ' +
      'Nguyên nhân hay gặp: có người bấm nút <b>Nối phiếu nhập kho</b> bên màn quản trị, nút đó chép đè ' +
      'giá của phiếu nhập lên hoá đơn. Màn này thì không đụng tới giá.</div>' +
      (kq.hddt.dung_lai_duoc && kq.lam_duoc
        ? '<button class="btn" id="dcmDungLai" style="margin:9px 0 0;width:100%">Dựng lại theo hoá đơn điện tử</button>'
        : '') +
      '</div>';
  }

  /* v666 (anh Việt 17/11/2026, Gourmet Partner 33387 và 39339): hoá đơn điều
     chỉnh của nhà cung cấp chỉ sửa TIỀN của tờ gốc. Hàng đã vào kho bằng phiếu
     nhập của tờ gốc nên tờ này không nối phiếu nhập, không đổi đơn vị. */
  var dc = kq.dieu_chinh || {};
  if (dc.la_dieu_chinh && d.docstatus === 0 && !cint0(d.vgb_huy)) {
    var g = dc.goc || null;
    html += '<div class="card" style="padding:13px 14px;background:#f5f3ff;border:1.5px solid #c4b5fd">' +
      '<b style="font-size:14px;color:#5b21b6">🧾 Hoá đơn điều chỉnh cho hoá đơn số ' + h(dc.so_goc || '') + '</b>' +
      (g ? '<div style="display:flex;justify-content:space-between;margin-top:8px;font-size:13px;color:#374151"><span>Tờ gốc ' + h(g.name) +
          (g.docstatus === 1 ? ' · đã ghi sổ' : ' · còn nháp') + '</span><b>' + money(g.total) + ' đ</b></div>' +
        '<div style="display:flex;justify-content:space-between;margin-top:3px;font-size:13px;color:#374151"><span>Tờ điều chỉnh này</span><b>' + money(dc.tien) + ' đ</b></div>' +
        '<div style="display:flex;justify-content:space-between;margin-top:6px;padding-top:6px;border-top:1px solid rgba(0,0,0,.08);font-size:13.5px"><b>Tiền hàng sau điều chỉnh</b><b>' + money(dc.tien_sau) + ' đ</b></div>' : '') +
      '<div style="font-size:13px;color:#4c1d95;line-height:1.65;margin-top:7px">' +
      'Hàng đã vào kho bằng phiếu nhập của tờ gốc. Tờ này chỉ sửa tiền nên <b>không nối phiếu nhập, không đổi đơn vị</b>. ' +
      'Thu mua đối chiếu tờ gốc với phiếu nhập: máy so bằng tiền sau điều chỉnh. Ghi sổ tờ gốc xong thì kế toán ghi sổ tờ này, công nợ tờ gốc giảm theo.</div>' +
      (dc.loi ? '<div style="font-size:13px;color:#b3261e;line-height:1.6;margin-top:6px">' + h(dc.loi) + '</div>' : '') +
      (g ? '<button class="btn gh" data-dcmgoc="' + h(g.name) + '" style="margin:9px 0 0;width:100%">Mở tờ gốc ' + h(g.name) + '</button>' : '') +
      '</div>';
    var footDc = '';
    if (kq.ghi_so_duoc && !dc.loi) {
      footDc = '<button class="btn" id="dcmGhiDc" style="margin:0;width:100%">✅ Ghi sổ điều chỉnh vào tờ gốc</button>';
    } else if (!kq.ghi_so_duoc) {
      footDc = '<div style="font-size:13px;color:#667085;margin:0 0 10px;line-height:1.6">Kế toán ghi sổ tờ này sau khi tờ gốc đã ghi sổ.</div>';
    }
    var bDc = frame('Đối chiếu ' + name, html, footDc ? { footer: footDc } : {});
    bDc.onclick = function (e) {
      var t = e.target.closest('[data-dcmgoc]');
      if (t) { var ten = t.getAttribute('data-dcmgoc'); dcmPhieu = []; dcmSs = null; return go(function () { return scrDcmXem(ten); }); }
    };
    var nDc = document.getElementById('dcmGhiDc');
    if (nDc) nDc.onclick = async function () {
      /* Codex #578: tờ điều chỉnh có dòng dịch vụ, phí không qua kho thì phải
         chọn tài khoản như mọi đường ghi sổ của màn này (AGENTS.md 2b.12).
         Màn Hạch toán ghi sổ qua ghi_so_thang, cửa đó tự chuyển tờ điều chỉnh
         sang ghi sổ điều chỉnh và mang theo tài khoản đã chọn. */
      var ht = null;
      busy(true);
      try { ht = await api('vagabond.hach_toan_thang.xem', { name: name }); } catch (e1) { ht = null; }
      busy(false);
      if (ht && (ht.dong || []).some(function (x) { return x.sua_duoc; })) {
        toast('Tờ điều chỉnh có dòng chi phí: chọn tài khoản cho từng dòng rồi ghi sổ.', 5000);
        dcmHt = null;
        return go(function () { return scrDcmHachToan(name); });
      }
      var ok = await confirmSheet('Ghi sổ hoá đơn điều chỉnh',
        'Ghi sổ ' + name + ' (' + money(dc.tien) + ' đ) vào tờ gốc ' + (g ? g.name : '') + '.\nCông nợ tờ gốc giảm theo, tồn kho không đổi.',
        'Ghi sổ', false);
      if (!ok) return;
      busy(true);
      try {
        var r = await api('vagabond.doi_chieu_mua.ghi_so_dieu_chinh', { name: name });
        busy(false);
        toast((r && r.loi_nhan) || ('Đã ghi sổ ' + name), 5000);
        dcmPhieu = []; dcmSs = null;
        go(scrDoiChieuMua, true);
      } catch (e2) { busy(false); baoTin((e2 && e2.message) || 'Không ghi sổ được'); }
    };
    dcmGanDungLai(name);
    return;
  }
  /* Tờ gốc có hoá đơn điều chỉnh: nói ngay từ đầu. */
  if ((dc.cac_to || []).length && d.docstatus === 0) {
    /* AGENTS.md 2b.17 (Codex #578): khối chỉ đọc tối đa hai dòng, danh sách
       tờ điều chỉnh là đếm số, vài tờ đầu, phần còn lại bấm mới mở. */
    html += '<div class="card" style="padding:12px 14px;background:#f5f3ff;border:1.5px solid #c4b5fd;font-size:13px;color:#4c1d95;line-height:1.65">' +
      '🧾 ' + dc.cac_to.length + ' hoá đơn điều chỉnh: ' + dcmDsDc(dc.cac_to) +
      '. Máy so phiếu nhập bằng tiền sau điều chỉnh <b>' + money(dc.tien_sau) + ' đ</b>.</div>';
  }

  if (d.docstatus === 1) {
    html += '<div class="card" style="padding:14px;background:#f0fdf4;border:1.5px solid #86efac;font-size:13.5px;color:#15803d;line-height:1.6">' +
      '✅ Hoá đơn này đã ghi sổ xong. Công nợ còn ' + money(d.outstanding_amount) + ' đ.</div>';
    frame('Đối chiếu ' + name, html);
    dcmGanDungLai(name);
    return;
  }

  if (cint0(d.update_stock)) {
    html += '<div class="card" style="padding:14px;background:#fef2f2;border:1.5px solid #fecaca;font-size:13.5px;color:#991b1b;line-height:1.6">' +
      'Hoá đơn này đang bật <b>Cập nhật tồn kho</b>. Nối thêm vào phiếu nhập nữa là hàng vào kho hai lần, nên hệ thống chưa nối được. Nhờ anh chị tắt ô đó bên Desk rồi quay lại.</div>';
    frame('Đối chiếu ' + name, html);
    dcmGanDungLai(name);
    return;
  }

  html += '<div class="sec">Phiếu nhập kho của nhà cung cấp này</div>';
  if (!gy.length) {
    html += '<div class="card" style="padding:14px;font-size:13.5px;color:#6b7280;line-height:1.7">' +
      'Không thấy phiếu nhập kho nào còn chưa được hoá đơn nào lấy, mà lại trùng món với hoá đơn này.<br>' +
      'Thường là do hàng chưa được nhập kho, hoặc phiếu nhập còn đang nháp chưa ghi sổ.</div>';
  } else {
    var cauMay = dcmCauMayChon(kq);
    if (cauMay) html += '<div style="font-size:13px;color:' + (kq.may_noi || kq.may_chon_kieu === 'khop' ? '#166534' : '#92400e') + ';line-height:1.55;margin:0 4px 8px">' + cauMay + '</div>';
    /* Phiếu máy chọn và phiếu đang tích luôn hiện; phiếu khác quá nhiều thì gấp lại. */
    var hienPn = function (p, i) { return dcmMoHet || i < 6 || dcmPhieu.indexOf(p.name) >= 0; };
    var anPn = gy.filter(function (p, i) { return !hienPn(p, i); }).length;
    html += '<div class="card">' + gy.filter(hienPn).map(function (p) {
      var on = dcmPhieu.indexOf(p.name) >= 0;
      return '<div data-dcmp="' + h(p.name) + '" style="display:flex;align-items:center;gap:10px;padding:11px 14px;border-bottom:1px solid #f2f4f7;cursor:pointer;background:' + (on ? '#f0fdfa' : '#fff') + '">' +
        '<span style="font-size:18px">' + (on ? '✅' : '⬜') + '</span>' +
        '<div style="flex:1;min-width:0"><b style="font-size:13.5px">' + h(p.name) + '</b>' +
        '<div style="font-size:13px;color:#667085">' + ngayNgan(p.ngay) + ' · ' + p.so_mon + ' món, trùng ' + p.so_mon_trung +
        (p.da_hoa_don ? ' · đã hoá đơn ' + num(Math.round(p.da_hoa_don)) + '%' : '') + '</div></div>' +
        '<span style="text-align:right;white-space:nowrap;font-size:13px">Tiền gốc<br><b>' + money(p.tien) + ' đ</b></span></div>';
    }).join('') + (anPn ? '<button type="button" class="btn gh" id="dcmHetPn" style="margin:8px 14px 12px;min-height:44px;font-size:13px">Xem thêm ' + anPn + ' phiếu cùng món</button>' : '') + '</div>';
  }

  /* v1053: hàng giao dư chưa duyệt thì phiếu nhập còn thiếu đúng phần đó. */
  html += (kq.may_chon_kieu === 'khop' ? [] : kq.giao_du_cho || []).map(function (p) {
    return '<div class="card" style="padding:12px 14px;background:#fffbeb;border:1.5px solid #fcd34d;font-size:13px;line-height:1.55;color:#7c4a03">' +
      '<b>Nhà cung cấp này còn phần giao dư chờ duyệt</b> (giao ngày ' + ngayNgan(p.transaction_date) + '). Nhập kho phần dư rồi hoá đơn mới đủ phiếu để nối.' +
      '<button type="button" class="btn gh" data-dcmdu="' + h(p.name) + '" style="margin:8px 0 0;min-height:44px;font-size:13px">Xem phần giao dư</button></div>';
  }).join('');
  html += '<div id="dcmSs"></div>';

  var foot = '';

  /* KHONG CON DOI PHAI CO PHIEU GOI Y MOI VE NUT.

     Chi Dung bao 31/08/2026 "bong bi mat nut ghi so". Khong bong nhien: cau
     `if (kq.lam_duoc && gy.length)` chi ve khoi nut khi tim ra it nhat mot
     phieu nhap goi y. To nao khong co phieu nao thi ca cum nut bien mat, ke
     ca nut ghi so - trong khi chinh man hinh bao "nho ke toan ghi so thang
     to nay". Bao mot duong, khong co nut de lam duong do.

     Ngay do nhom "Khong thay phieu nhap nao" co 618 to, phan lon la xang
     dau, Grab, phi dich vu - nhung thu KHONG BAO GIO co phieu nhap. */
  if (kq.lam_duoc && !gy.length) {
    foot = kq.ghi_so_duoc
      ? '<button class="btn" id="dcmThang" style="margin:0;width:100%">✅ Ghi sổ thẳng, không nối phiếu</button>' +
        '<div style="font-size:11.5px;color:#98a2b3;margin:6px 0 10px;line-height:1.6">' +
        'Tờ này không tìm được phiếu nhập nào. Hàng không qua kho (xăng dầu, ' +
        'dịch vụ, phí ship) thì ghi sổ thẳng là đúng. Còn dòng hàng qua kho ' +
        'chưa nối phiếu thì hệ vẫn chặn.</div>'
      : '<div style="font-size:11.5px;color:#98a2b3;margin:0 0 10px;line-height:1.6">' +
        'Tờ này không tìm được phiếu nhập nào. Nếu là hàng không qua kho ' +
        '(xăng dầu, dịch vụ, phí ship) thì nhờ kế toán ghi sổ thẳng.</div>';
  } else if (kq.lam_duoc && gy.length) {
    foot = '<div style="display:flex;gap:8px">' +
      /* Ghi so la viec cua ke toan. Thu mua chi thay nut noi phieu, kem
         mot cau noi ro to hoa don di dau tiep - khong thi Uyen tuong minh
         lam thieu buoc. Chi Dung 28/08/2026 bao may tu ghi so luon khi
         Uyen noi phieu, anh Viet chot tach hai buoc. */
      (kq.ghi_so_duoc
        ? '<button class="btn gh" id="dcmNoi" style="margin:0;flex:0 0 38%">🔗 Chỉ nối phiếu</button>' +
          '<button class="btn" id="dcmXong" style="margin:0;flex:1">✅ Khớp và ghi sổ</button>'
        : '<button class="btn" id="dcmNoi" style="margin:0;flex:1">🔗 Nối phiếu, chuyển kế toán ghi sổ</button>') +
      '</div>' +
      (kq.ghi_so_duoc ? '' :
        '<div style="font-size:11.5px;color:#98a2b3;margin:-4px 0 10px;line-height:1.6">' +
        'Nối xong, tờ hoá đơn nằm ở dạng nháp trong nhóm <b>Chờ ghi sổ</b> để kế toán ghi vào sổ cái.</div>');
  }
  /* v526: to da noi lam hoa don den sau cua ho so chi tu TK cong ty thi chi
     la chung tu, khong noi phieu, khong ghi so (may chu cung chan). */
  if (kq.ho_so_chi) {
    foot = '';
    html = '<div class="card" style="padding:12px 14px;background:#eff6ff;border:1.5px solid #bfdbfe;font-size:13px;color:#1e3a8a;line-height:1.6">' +
      '🧾 Tờ này đã nối làm <b>hoá đơn đến sau</b> của hồ sơ <b>' + h(kq.ho_so_chi) + '</b>. ' +
      'Khoản chi đã ghi chi phí qua hồ sơ đó, nên tờ này chỉ là chứng từ, không ghi sổ nữa.</div>' + html;
  }
  var b = frame('Đối chiếu ' + name, html, foot ? { footer: foot } : {});
  b.onclick = function (e) {
    if (e.target.closest('#dcmHetPn')) { dcmMoHet = true; return go(function () { return scrDcmXem(name); }, true); }
    var gd = e.target.closest('[data-dcmdu]');
    if (gd) { var maDu = gd.getAttribute('data-dcmdu'); return go(function () { poXem = maDu; return scrDonMuaXem(); }); }
    /* Nut doi don vi: sua o `uom` cua dong hoa don con nhap, GIU NGUYEN so
       luong va don gia nen thanh tien khong doi mot dong. Chi so luong quy
       ve don vi kho la duoc nan lai. Anh Viet 26/08/2026. */
    var u = e.target.closest('[data-dcmdvt]');
    if (u) return dcmDoiDonVi(name, u.getAttribute('data-dcmdvt'), u.getAttribute('data-dvt'),
      u.getAttribute('data-quydoi') === '1' ? { sl: u.getAttribute('data-slmoi'), gia: u.getAttribute('data-giamoi') } : null);
    var g = e.target.closest('[data-dcmgan]');
    if (g) return dcmGanMaHang(name, g.getAttribute('data-dcmgan'), g.getAttribute('data-mahien'));
    var gy = e.target.closest('[data-dcmgoiy]');
    if (gy) return dcmGanXong(name, gy.getAttribute('data-dcmgoiy'), gy.getAttribute('data-ma'), gy.getAttribute('data-doi') === '1');
    var tc = e.target.closest('[data-dcmtach]');
    if (tc) return tachDong(tc.getAttribute('data-dcmtach'));
    var k = e.target.closest('[data-dcmkhai]');
    if (k) return dcmKhaiDonVi(name, k.getAttribute('data-dcmkhai'), k.getAttribute('data-dvt'),
      k.getAttribute('data-slhd'), k.getAttribute('data-slpnk'), k.getAttribute('data-hspnk'),
      k.getAttribute('data-kho'));
    var t = e.target.closest('[data-dcmp]');
    if (!t) return;
    var ma = t.getAttribute('data-dcmp');
    var i = dcmPhieu.indexOf(ma);
    if (i >= 0) dcmPhieu.splice(i, 1); else dcmPhieu.push(ma);
    go(function () { return scrDcmXem(name); }, true);
  };
  dcmGanDungLai(name);
  veSoSanh();
  /* Nut Bo noi ve trong veSoSanh, sau khi co ket qua so sanh, nen gan qua
     uy quyen tren khung chu khong tim phan tu luc nay. */
  b.addEventListener('click', async function (e) {
    if (!e.target.closest('#dcmBoNoi')) return;
    var ok = await confirmSheet('Bỏ nối phiếu nhập',
      'Gỡ dấu nối phiếu nhập trên mọi dòng của tờ ' + name + '.\n\nSố lượng, đơn giá và tiền giữ nguyên. Sau đó chọn lại phiếu còn lượng rồi bấm nối.',
      'Bỏ nối', true);
    if (!ok) return;
    busy(true);
    try {
      var r = await api('vagabond.doi_chieu_mua.bo_noi', { name: name });
      busy(false);
      toast((r && r.loi_nhan) || 'Đã bỏ nối.', 4500);
      dcmPhieu = []; dcmSs = null;
      go(function () { return scrDcmXem(name); }, true);
    } catch (e2) { busy(false); baoTin((e2 && e2.message) || 'Không bỏ nối được'); }
  });

  async function tachDong(idx) {
    var r = ((dcmSs && dcmSs.dong) || []).filter(function (x) { return String(x.idx) === String(idx); })[0];
    var gt = (r && r.goi_y_tach) || [];
    if (!gt.length) return;
    var ok = await confirmSheet('Tách dòng theo phiếu nhập',
      (r.item_name || r.item_code || '') + ': ' + num(r.sl_hd) + ' trên hoá đơn thành\n' +
      gt.slice(0, 6).map(function (x) { return '· ' + (x.item_name || x.item_code) + ': ' + num(x.sl) + ' ' + x.dvt; }).join('\n') +
      (gt.length > 6 ? '\nvà ' + (gt.length - 6) + ' mã nữa' : '') +
      '\n\nĐơn giá theo hoá đơn, tổng tiền giữ nguyên. Các dòng khác khớp phiếu cũng được nối luôn.',
      'Tách và nối phiếu');
    if (ok) return chay(0, [{ idx: r.idx, pr: gt.map(function (x) { return x.pr; }) }]);
  }
  async function chay(ghiSo, tach) {
    if (!dcmPhieu.length) return toast('Chọn phiếu nhập trước đã.');
    if (ghiSo && dcmSs && !dcmSs.khop) {
      var ok = await confirmSheet('Hoá đơn và phiếu nhập đang lệch',
        'Chênh ' + money(dcmSs.lech_tien) + ' đ.\nGhi sổ bây giờ là ghi công nợ và giá vốn theo con số của hoá đơn.\n\nChắc chắn thì bấm tiếp.',
        'Vẫn ghi sổ', true);
      if (!ok) return;
    }
    busy(true);
    var r;
    /* v526 (Codex #368 vong 6): "Khop va ghi so" chi NOI o day, roi mo man
       HACH TOAN nhu nut Ghi so thang. Ghi so thang tu noi_phieu la bo qua
       buoc chon tai khoan, dong phi ship lai roi 632. */
    try { r = await api('vagabond.doi_chieu_mua.noi_phieu', { name: name, phieu: JSON.stringify(dcmPhieu), ghi_so: 0, tach: JSON.stringify(tach || []) }); }
    catch (e) { busy(false); baoTin((e && e.message) || 'Không nối được'); return; }
    busy(false);
    if (ghiSo && !(r.con_lai || []).length) {
      toast((r.loi_nhan || ('Đã nối phiếu ' + name + '.')) + ' Chọn tài khoản cho dòng chi phí rồi ghi sổ.', 5000);
      dcmHt = null;
      return go(function () { return scrDcmHachToan(name); });
    }
    /* Tu v362 phep noi khong con la duoc-het-hoac-khong-gi. No noi duoc dong
       nao thi noi dong do va tra ve mot cau ke ro: da noi may dong, may dong
       khong qua kho nen khong can phieu, con may dong hang chua co phieu.
       Nen hien dung cau do thay vi mot cau chung chung. */
    var cau = r.loi_nhan || '';
    if ((r.da_go_noi_cu || []).length && !r.da_ghi_so && !(r.con_lai || []).length) {
      baoTin(cau + '\n\n' + r.da_go_noi_cu.join('\n'));
    }
    if (r.da_ghi_so) {
      toast('Đã nối phiếu và ghi sổ ' + name + (cau ? '. ' + cau : ''), 5000);
    } else if ((r.con_lai || []).length) {
      /* Con dong hang chua noi: phai noi ro chu khong toast roi troi qua. */
      baoTin(cau + '\n\nMấy dòng còn lại:\n\n' + (r.con_lai || []).join('\n'));
    } else {
      toast((cau || 'Đã nối phiếu ' + name + '.') +
        (kq.ghi_so_duoc ? ' Bấm "Khớp và ghi sổ" khi muốn ghi sổ.'
                        : ' Tờ này đang chờ kế toán ghi sổ.'), 5000);
    }
    if (r.da_ghi_so) { dcmPhieu = []; dcmSs = null; return go(scrDoiChieuMua, true); }
    go(function () { return scrDcmXem(name); }, true);
  }
  var n1 = document.getElementById('dcmNoi');
  if (n1) n1.onclick = function () { chay(0); };
  var n3 = document.getElementById('dcmThang');
  /* v526 (chi Dung 24/09/2026): khong ghi so ngay nua. Mo man HACH TOAN,
     moi dong chi phi chon tai khoan roi moi ghi. Hoa don xang HDM-26-09-00335
     ghi thang roi vao 632 vi man cu khong cho xem dong nao di dau. */
  if (n3) n3.onclick = function () { dcmHt = null; go(function () { return scrDcmHachToan(name); }); };
  var n2 = document.getElementById('dcmXong');
  if (n2) n2.onclick = function () { chay(1); };
}

/* v666 (Codex #578, AGENTS.md 2b.17): danh sách tờ điều chỉnh không rõ độ dài
   không bao giờ nối thẳng. Hai tờ đầu, phần còn lại thu vào "và N tờ nữa",
   bấm mới mở. */
function dcmDsDc(cac) {
  cac = cac || [];
  function ten(t) { return h(t.name) + (t.bill_no ? ' (số ' + h(t.bill_no) + ')' : ''); }
  var dau = cac.slice(0, 2).map(ten).join(', ');
  if (cac.length <= 2) return dau;
  return dau + ' <details style="display:inline"><summary style="display:inline-flex;align-items:center;min-height:44px;cursor:pointer;font-weight:700">và ' +
    (cac.length - 2) + ' tờ nữa</summary>' + cac.slice(2).map(ten).join(', ') + '</details>';
}

function cint0(v) { var n = parseInt(v, 10); return isNaN(n) ? 0 : n; }


/* ---------- Hach toan truoc khi ghi so thang (v526, chi Dung 24/09/2026)

   Chi Dung ghi thu hoa don xang, dong xang roi vao 632 gia von hang ban,
   vao Desk sua sang 6417 thi bi chan quyen. Anh Viet chon: chon tai khoan
   TUNG DONG truoc khi ghi so.

   May goi y san cho moi dong chi phi (khai tren Mon, tai khoan dang co,
   lan truoc cua dung nha cung cap, cuoi cung moi la mac dinh 632). Dong
   hang kho da noi phieu thi chi hien, khong doi: tai khoan di theo kho.
   Lua chon giu trong `dcmHt` de chon xong dong nay, ve lai man, khong mat
   lua chon cua dong kia. */
var dcmHt = null;

function dcmLa632(tk) { return String(tk || '').split(' - ')[0].trim().indexOf('632') === 0; }

async function scrDcmHachToan(name) {
  frame('Hạch toán ' + name, '<div class="emp"><div class="e1">⏳</div></div>');
  var kq;
  try { kq = await api('vagabond.hach_toan_thang.xem', { name: name }); }
  catch (e) { frame('Hạch toán', '<div class="emp"><div class="e1">⚠️</div><div>' + h((e && e.message) || 'Không đọc được') + '</div></div>'); return; }
  var dong = kq.dong || [];
  if (!dcmHt || dcmHt.name !== name) {
    dcmHt = { name: name, chon: {} };
    dong.forEach(function (d) { if (d.sua_duoc) dcmHt.chon[d.ten] = d.goi_y || d.tk || ''; });
  }
  var thieu = 0, co632 = 0;
  var html = '<div class="card" style="padding:12px 14px">' +
    '<div style="font-size:11.5px;color:#6b7280;font-weight:700">HẠCH TOÁN TRƯỚC KHI GHI SỔ</div>' +
    '<div style="font-size:15px;font-weight:800;margin-top:3px">' + h(kq.ncc || '') + '</div>' +
    '<div style="display:flex;justify-content:space-between;margin-top:4px"><span style="font-size:13px;color:#374151">' + h(name) + '</span>' +
    '<b>' + money(kq.tong) + ' đ</b></div>' +
    '<div style="font-size:12px;color:#6b7280;margin-top:6px;line-height:1.55">Chạm vào ô tài khoản của từng dòng để đổi. ' +
    'Máy gợi ý theo lần trước của nhà cung cấp này, sửa một lần thì lần sau tự ra đúng.</div></div>';
  html += '<div class="card" style="padding:0">';
  dong.forEach(function (d) {
    var tk = d.sua_duoc ? (dcmHt.chon[d.ten] || '') : d.tk;
    var sai = d.sua_duoc && dcmLa632(tk);
    if (d.sua_duoc && !tk) thieu++;
    if (sai) co632++;
    html += '<div style="padding:11px 14px;border-bottom:1px solid #f2f4f7">' +
      '<div style="display:flex;align-items:center;gap:10px">' + anhMon(d.anh) +
      '<span style="flex:1;min-width:0;font-size:13.5px;font-weight:600">' + d.idx + '. ' + h(d.ten_hang || '(không tên)') + '</span>' +
      '<b style="white-space:nowrap">' + money(d.tien) + ' đ</b></div>';
    if (d.sua_duoc) {
      html += '<div data-dcmtk="' + h(d.ten) + '" style="margin-top:7px;cursor:pointer;border:1.5px solid ' +
        (tk && !sai ? '#99f6e4' : '#fca5a5') + ';background:' + (tk && !sai ? '#f0fdfa' : '#fef2f2') +
        ';border-radius:8px;padding:8px 10px;font-size:13px;font-weight:700;color:' + (tk && !sai ? '#0f766e' : '#b91c1c') + '">' +
        'Nợ ' + h(tk || '⚠️ chọn tài khoản') + '</div>';
      if (sai) {
        html += '<div style="font-size:12px;color:#b91c1c;margin-top:4px;line-height:1.5">632 là giá vốn hàng bán. ' +
          'Xăng dầu, dịch vụ, phí ship thường vào nhóm 641 hoặc 642.</div>';
      } else if (tk && tk === d.goi_y && d.nhan_nguon) {
        html += '<div style="font-size:11.5px;color:#6b7280;margin-top:4px">Gợi ý theo ' + h(d.nhan_nguon) + '</div>';
      }
    } else {
      html += '<div style="font-size:12px;color:#6b7280;margin-top:5px">Hàng qua kho · tài khoản đi theo kho: ' + h(d.tk || '') + '</div>';
    }
    html += '</div>';
  });
  html += '</div>';
  var foot = kq.ghi_so_duoc
    ? '<button class="btn" id="dcmHtGhi" style="margin:0;width:100%">✅ Ghi sổ với hạch toán trên</button>' +
      '<div style="font-size:11.5px;color:#98a2b3;margin:6px 0 10px;line-height:1.6">' +
      (thieu ? 'Còn ' + thieu + ' dòng chưa chọn tài khoản.' :
        co632 ? 'Còn ' + co632 + ' dòng đang để 632. Kiểm lại trước khi ghi sổ.' :
        'Ghi sổ xong thì tờ này không sửa ở đây được nữa.') + '</div>'
    : '<div style="font-size:11.5px;color:#98a2b3;margin:0 0 10px;line-height:1.6">Chỉ kế toán ghi sổ được. Nhờ kế toán mở tờ này.</div>';
  frame('Hạch toán ' + name, html, { footer: foot });

  Array.prototype.forEach.call(document.querySelectorAll('[data-dcmtk]'), function (el) {
    el.onclick = async function () {
      var ten = el.getAttribute('data-dcmtk');
      var d = dong.filter(function (x) { return x.ten === ten; })[0] || {};
      var c = await huChonTaiKhoan('Tài khoản Nợ dòng ' + (d.idx || ''), dcmHt.chon[ten] || '');
      if (c === null) return;
      dcmHt.chon[ten] = c;
      go(function () { return scrDcmHachToan(name); }, true);
    };
  });
  var nut = document.getElementById('dcmHtGhi');
  if (nut) nut.onclick = async function () {
    if (thieu) return baoTin('Còn ' + thieu + ' dòng chưa chọn tài khoản. Chạm vào ô đỏ để chọn.');
    if (co632 && !(await confirmSheet('Còn dòng để 632',
      co632 + ' dòng đang hạch toán vào 632 giá vốn hàng bán. Chắc chắn đúng thì bấm Ghi sổ.', 'Ghi sổ', false))) return;
    busy(true);
    try {
      var r = await api('vagabond.doi_chieu_mua.ghi_so_thang', { name: name, tk: JSON.stringify(dcmHt.chon) });
      busy(false);
      toast((r && r.loi_nhan) || ('Đã ghi sổ ' + name), 5000);
      dcmHt = null; dcmPhieu = []; dcmSs = null;
      go(scrDoiChieuMua, true);
    } catch (e) { busy(false); baoTin((e && e.message) || 'Không ghi sổ được'); }
  };
}


/* ---------- Cai dat - May in (anh Viet 12/08/2026) ----------

   Man nay lam HAI viec, va phai noi ro cai thu ba no KHONG lam duoc:

   1. So thiet bi: ba may in iPOS o 9 Tran Cao Van, moi may mot so seri.
      De con biet may nao hong thi goi bao hanh cai nao.
   2. Kho giay theo loai phieu: app doc so nay khi in that, thay vi go
      cung 80mm trong ma nguon nhu truoc.
   3. KHONG chon duoc may in cho tung phieu. Trinh duyet khong cho ma
      nguon chi dinh may in - do la rao can bao mat cua trinh duyet chu
      khong phai thieu sot cua minh. Muon phieu chay dung may thi dat may
      in mac dinh tren tung may tinh o quay. Man hinh phai noi that cho
      nguoi dung, khong duoc de ho tuong da cau hinh xong. */
var miData = null, miDs = [], miMo = null, miMoi = 0, miSuaDuoc = 0;

async function scrMayIn() {
  frame('Máy in', '<div class="emp"><div class="e1">⏳</div><div>Đang đọc cấu hình...</div></div>');
  try { miData = await api('vagabond.may_in.danh_sach', {}); }
  catch (e) {
    frame('Máy in', '<div class="emp"><div class="e1">🔒</div><div>' + h((e && e.message) || 'Không mở được') + '</div></div>');
    return;
  }
  /* Vua doc lai tu may chu nen khong con gi chua luu. */
  S.chuaLuu = '';
  miDs = miData.may || []; miSuaDuoc = miData.sua_duoc ? 1 : 0;
  miVe();
  miVeQz();
}

/* Do QZ Tray roi thay ruot khoi tinh trang. Tach ra khoi miVe vi miVe
   duoc goi lai moi lan sua mot o, con do QZ thi cham va khong can lam
   lai theo tung nhip go. */
async function miVeQz() {
  var o = document.getElementById('qzKhoi');
  if (!o) return;
  var t;
  try { t = await inNgamTinhTrang(); }
  catch (e) { t = { co: 0, loi: (e && e.message) || 'không dò được' }; }
  if (!document.getElementById('qzKhoi')) return;
  if (t.co) {
    /* Bay ca BON loai phieu. Truoc day chi hien hoa don va tem, nen "phieu
       mon" va "chot ca" di dau thi khong ai biet, va khong ai sua duoc. */
    var dong = (miData.vai_tro || []).map(function (v) {
      var x = (t.theo_vai || {})[v.k] || {};
      return '<div style="display:flex;gap:8px;align-items:baseline;margin-top:3px">' +
        '<span style="flex:0 0 auto">' + (v.ic || '🖨') + '</span>' +
        '<span style="flex:1">' + h(v.ten) + '</span>' +
        (x.may
          ? '<b style="flex:1;text-align:right">' + h(x.may) + '</b>'
          : '<span style="flex:1;text-align:right;color:#b45309">chưa khớp máy nào</span>') +
        '</div>';
    }).join('');
    o.setAttribute('style', 'padding:12px 14px;background:#ecfdf3;border:1.5px solid #6ce9a6');
    o.innerHTML = '<b style="font-size:14px;color:#05603a">✅ Máy này đang in ngầm qua QZ Tray</b>' +
      '<div style="font-size:12.5px;color:#05603a;margin-top:4px;line-height:1.6">' +
      'Bấm In là giấy ra ngay, không hiện hộp thoại in của trình duyệt.</div>' +
      '<div style="font-size:12.5px;color:#05603a;margin-top:8px">' + dong + '</div>' +
      '<div style="font-size:11.5px;color:#3b7c60;margin-top:8px;line-height:1.55">' +
      'Máy in QZ thấy được: ' + h((t.may || []).join(', ') || 'không có') + '<br>' +
      'Dòng nào nói chưa khớp thì mở máy in đó ở danh sách dưới và chạm chọn tên.</div>';
    return;
  }
  o.setAttribute('style', 'padding:12px 14px;background:#fffbeb;border:1.5px solid #fcd34d');
  o.innerHTML = '<b style="font-size:14px;color:#92400e">Máy này đang in qua hộp thoại trình duyệt</b>' +
    '<div style="font-size:12.5px;color:#7c4a03;margin-top:4px;line-height:1.6">' +
    'Lý do: ' + h(t.loi || 'không rõ') + '.<br>' +
    'In vẫn chạy bình thường, chỉ là thu ngân phải bấm thêm một nhịp và phải đặt sẵn ' +
    'máy in mặc định trên máy tính.</div>' +
    '<div style="font-size:12.5px;color:#7c4a03;margin-top:8px;line-height:1.6">' +
    miGoY(t) + '</div>' +
    '<button class="btn gh" id="miDoQz" style="margin-top:10px">🔎 Kiểm tra QZ trên máy này</button>' +
    '<div id="miDoKq" style="font-size:12px;color:#7c4a03;margin-top:8px;line-height:1.6"></div>';
  var nut = document.getElementById('miDoQz');
  if (nut) nut.onclick = function () { miDoQzChay(); };
}

/* ---------- Chi dung viec phai lam, theo dung LOI dang gap ----------

Anh Viet 22/08/2026: da dan chung thu roi ma hop vang van bao y het, vi
dong huong dan cu chi biet noi mot cau "cai QZ Tray va dan chung thu".

Hai loi nay khac han nhau va cach chua cung khac han:

  - "Chua dan chung thu": may chu chua co chung thu. Viec o Vagabond
    Settings, lam mot lan cho ca tiem.
  - "Unable to establish connection with QZ": trinh duyet KHONG mo noi
    duong toi QZ Tray tren chinh may thu ngan. Chung thu khong lien quan gi
    o day - chung thu chi de QZ khoi hoi "Untrusted website" SAU KHI da noi
    duoc. Dan chung thu ma QZ khong chay thi van y nguyen loi nay.

Viec dua nguoi ta di sai duong o day dat lam: moi may quay la mot lan De
phai chay toi tan noi. */
function miGoY(t) {
  var loi = String((t && t.loi) || '');
  var noi_duoc = /connection|connect|websocket|refus|timeout|unable/i.test(loi);
  if (!noi_duoc && /chứng thư|chung thu/i.test(loi)) {
    return '<b>Việc cần làm:</b> dán chứng thư QZ Tray vào Vagabond Settings. ' +
      'Làm một lần cho cả tiệm, xem hướng dẫn ở project doc v256.';
  }
  if (!noi_duoc) return 'Xem hướng dẫn ở project doc v256.';
  return '<b>Đây KHÔNG phải lỗi chứng thư.</b> Chứng thư chỉ để QZ khỏi hỏi ' +
    '"Untrusted website" sau khi đã nối được. Lỗi này là trình duyệt không mở ' +
    'nổi đường tới QZ Tray trên chính máy tính này. Làm theo thứ tự:<br>' +
    '<b>1.</b> Nhìn khay đồng hồ góc phải màn hình, có biểu tượng QZ Tray không. ' +
    'Không có thì mở QZ Tray lên. Máy vừa khởi động lại thì hay quên bật.<br>' +
    '<b>2.</b> Mở tab mới, gõ <b>https://localhost:8181</b>. Báo "không kết nối được" ' +
    'tức là QZ chưa chạy, quay lại bước 1. Báo cảnh báo bảo mật thì bấm Nâng cao, ' +
    'Tiếp tục truy cập, rồi quay lại đây bấm kiểm tra.<br>' +
    '<b>3.</b> Vẫn hỏng thì bấm nút kiểm tra bên dưới rồi chụp màn gửi bộ phận kỹ thuật.';
}

/* ---------- Do thang tung cua, chi dich danh cua nao hong ----------

Thu vien QZ thu lan luot localhost roi localhost.qz.io. Hong ca hai thi no
chi tra ve dung mot cau "Unable to establish connection with QZ", khong noi
hong o dau. Ham nay thu RIENG tung cua va bao ket qua tung cai, vi hai ket
qua khac nhau chi ra hai benh khac han:

  - Ca hai deu khong noi duoc  -> QZ Tray khong chay, hoac bi tuong lua chan.
  - localhost.qz.io noi duoc, localhost thi khong -> QZ co chay, chi la
    trinh duyet chua chiu chung thu localhost. Vao https://localhost:8181
    bam chap nhan mot lan la xong.

Dung WebSocket tho chu khong qua thu vien QZ, vi thu vien nuot mat ket qua
tung cua. */
function miDoMotCua(url) {
  return new Promise(function (xong) {
    var s, kip = 0;
    var het = setTimeout(function () {
      if (kip) return;
      kip = 1;
      try { s.close(); } catch (e) { }
      xong(0);
    }, 3500);
    try { s = new WebSocket(url); } catch (e) { clearTimeout(het); return xong(0); }
    s.onopen = function () {
      if (kip) return;
      kip = 1; clearTimeout(het);
      try { s.close(); } catch (e) { }
      xong(1);
    };
    s.onerror = function () {
      if (kip) return;
      kip = 1; clearTimeout(het);
      xong(0);
    };
  });
}

async function miDoQzChay() {
  var o = document.getElementById('miDoKq');
  if (o) o.innerHTML = 'Đang thử...';
  var a = await miDoMotCua('wss://localhost:8181');
  var b = await miDoMotCua('wss://localhost.qz.io:8181');
  var ket;
  if (a || b) {
    if (a && b) {
      ket = '<b>QZ Tray đang chạy và nối được cả hai cửa.</b> Lỗi nằm ở bước sau, ' +
        'nhiều khả năng là chứng thư hoặc chữ ký. Chụp màn này gửi bộ phận kỹ thuật.';
    } else if (b) {
      ket = '<b>QZ Tray đang chạy.</b> Trình duyệt chưa chịu chứng thư của cửa ' +
        'localhost. Mở tab mới vào <b>https://localhost:8181</b>, bấm Nâng cao rồi ' +
        'Tiếp tục truy cập, xong quay lại đây tải lại trang.';
    } else {
      ket = '<b>QZ Tray đang chạy.</b> Cửa localhost.qz.io không vào được, thường ' +
        'là mạng tiệm chặn. Không sao, cửa localhost đủ dùng. Tải lại trang thử in.';
    }
  } else {
    ket = '<b>Không cửa nào trả lời, nên QZ Tray đang KHÔNG chạy trên máy này.</b> ' +
      'Mở QZ Tray lên (tìm trong Start menu), chờ biểu tượng hiện ở khay đồng hồ ' +
      'góc phải, rồi tải lại trang này. Nếu máy chưa cài thì cài QZ Tray trước, ' +
      'hướng dẫn ở project doc v256.';
  }
  if (o) {
    o.innerHTML = 'wss://localhost:8181 &rarr; ' + (a ? 'nối được' : 'không nối được') + '<br>' +
      'wss://localhost.qz.io:8181 &rarr; ' + (b ? 'nối được' : 'không nối được') + '<br><br>' + ket;
  }
}

/* Doc bon o so tren man ve mot cuc. Ve lai man thi giu nguyen so dang go,
   khong bat go lai tu dau. */
function miCtDoc() {
  var g = function (id) { var o = document.getElementById(id); return o ? Number(o.value) || 0 : 0; };
  var cu = (miData && miData.can_tem) || {};
  var o = document.getElementById('ctNgang');
  if (!o) return { ngang: Number(cu.ngang) || 0, doc: Number(cu.doc) || 0,
                   rong: Number(cu.rong) || 0, cao: Number(cu.cao) || 0, xoay: Number(cu.xoay) || 0 };
  return { ngang: g('ctNgang'), doc: g('ctDoc'), rong: g('ctRong'), cao: g('ctCao'),
           xoay: Number(cu.xoay) || 0 };
}

/* Ve lai man ma KHONG goi lai may chu: giu nguyen so dang go do. */
function scrMayIn0() { miVe(); }

function miTenVaiTro(k) {
  var ds = (miData && miData.vai_tro) || [];
  for (var i = 0; i < ds.length; i++) if (ds[i].k === k) return ds[i].ten;
  return k;
}
function miIconVaiTro(k) {
  var ds = (miData && miData.vai_tro) || [];
  for (var i = 0; i < ds.length; i++) if (ds[i].k === k) return ds[i].ic || '🖨';
  return '🖨';
}
function miTenKho(k) {
  var ds = (miData && miData.kho_giay) || [];
  for (var i = 0; i < ds.length; i++) if (ds[i].k === k) return ds[i].ten;
  return k;
}
function miTenDiem(ma) {
  var ds = (miData && miData.diem) || [];
  for (var i = 0; i < ds.length; i++) if (ds[i].ma === ma) return ds[i].ten;
  return ma || 'chưa gán điểm';
}

function miVe() {
  var html = '<div class="card" style="padding:13px 14px">' +
    '<div style="font-size:12px;color:#98a2b3">MÁY IN</div>' +
    '<div style="font-size:14px;color:#374151;line-height:1.6;margin-top:4px">' +
    'Khai từng máy in đang có ở các điểm bán, kèm số sê-ri để sau này còn biết máy nào hỏng thì gọi bảo hành cái nào. ' +
    'Khổ giấy khai ở đây được app dùng thật khi in.</div></div>';

  /* Khoi in ngam. Do THAT tren chinh may nay chu khong doc cau hinh: khai
     dung het ma QZ Tray tren may quay bi tat thi van khong in ngam duoc,
     va nguoi dung can biet dieu do o day chu khong phai luc dang tinh
     tien cho khach. scrMayIn thay ruot khoi nay sau khi do xong. */
  html += '<div class="card" id="qzKhoi" style="padding:12px 14px;background:#f8fafc;border:1.5px solid #e4e7ec">' +
    '<b style="font-size:14px;color:#344054">⏳ Đang dò QZ Tray trên máy này...</b></div>';

  html += '<div class="sec">Khổ giấy từng loại phiếu</div><div class="card">' +
    ((miData.vai_tro || []).map(function (v) {
      var may = miDs.filter(function (m) { return m.bat && (m.vai_tro || []).indexOf(v.k) >= 0; });
      return '<div style="display:flex;align-items:center;gap:11px;padding:11px 14px;border-bottom:1px solid #f2f4f7">' +
        '<div style="width:32px;flex:none;text-align:center;font-size:19px">' + (v.ic || '🖨') + '</div>' +
        '<div style="flex:1;min-width:0"><b style="font-size:14px">' + h(v.ten) + '</b>' +
        '<div style="font-size:11.5px;color:#98a2b3;margin-top:2px">' +
        (may.length ? h(may.map(function (m) { return m.ten + ' · ' + miTenKho(m.kho); }).join(' | '))
                    : '<span style="color:#b45309">chưa có máy nào nhận, in ra khổ mặc định</span>') +
        '</div></div></div>';
    }).join('')) + '</div>';

  /* Can tem: hai o so va mot nut in thu.

     De bao 19/08/2026 tem in ra bi lech khoi giay. Kho khai trong ma nguon
     la 40 x 30mm va dung dung; cai lech den tu hai lop nam giua CSS va
     giay that, la le mac dinh cua trinh duyet va phep co gian cua driver
     may in. Hai lop do khac nhau tren tung may, nen sua cung so trong ma
     nguon roi deploy la mot vong lap khong loi ra. Cho chinh tai cho, va
     cho mot ban in co vien de nhin ra lech bao nhieu. */
  var ct = (miData && miData.can_tem) || { ngang: 0, doc: 0, rong: 0, cao: 0, xoay: 0 };
  html += '<div class="sec">Căn tem</div><div class="card" style="padding:12px 14px">' +
    '<div style="font-size:12.5px;color:#374151;line-height:1.65;margin-bottom:10px">' +
    'Bấm <b>In thử căn tem</b>, máy in ra hai tem có viền bao quanh. Viền trùng mép giấy là vừa. ' +
    'Lệch sang phải thì gõ số âm vào ô dịch ngang, lệch xuống thì gõ số âm vào ô dịch dọc, ' +
    'tính bằng mi li mét. Chỉnh một lần dùng mãi.</div>' +
    '<div style="display:flex;gap:8px;margin-bottom:8px">' +
    '<div style="flex:1"><div style="font-size:11.5px;color:#6b7280;margin-bottom:3px">Dịch ngang (mm)</div>' +
    '<input class="tin" id="ctNgang" data-khong-ngan="mm, có số âm" type="number" step="0.5" value="' + (Number(ct.ngang) || 0) + '"></div>' +
    '<div style="flex:1"><div style="font-size:11.5px;color:#6b7280;margin-bottom:3px">Dịch dọc (mm)</div>' +
    '<input class="tin" id="ctDoc" data-khong-ngan="mm, có số âm" type="number" step="0.5" value="' + (Number(ct.doc) || 0) + '"></div></div>' +
    '<div style="display:flex;gap:8px;margin-bottom:8px">' +
    '<div style="flex:1"><div style="font-size:11.5px;color:#6b7280;margin-bottom:3px">Rộng tem (mm), 0 là theo khổ đã chọn</div>' +
    '<input class="tin" id="ctRong" type="text" data-oso="1" step="0.5" value="' + (Number(ct.rong) || 0) + '"></div>' +
    '<div style="flex:1"><div style="font-size:11.5px;color:#6b7280;margin-bottom:3px">Cao tem (mm)</div>' +
    '<input class="tin" id="ctCao" type="text" data-oso="1" step="0.5" value="' + (Number(ct.cao) || 0) + '"></div></div>' +
    kmHangChip(posChipNut('data-ctxoay="0"', 'Chữ nằm ngang', Number(ct.xoay) !== 90) +
               posChipNut('data-ctxoay="90"', 'Xoay 90 độ', Number(ct.xoay) === 90)) +
    '<button class="btn gh" id="ctThu" style="margin:10px 0 0;width:100%">🏷 In thử căn tem</button>' +
    (miSuaDuoc ? '<button class="btn" id="ctLuu" style="margin:8px 0 0;width:100%">💾 Lưu căn tem</button>' : '') +
    '</div>';

  /* Danh sách NHÓM THEO ĐIỂM BÁN (anh Việt 24/08/2026): mỗi điểm bán có bộ
     máy in riêng của nó, nên nhìn vào phải thấy ngay điểm nào đủ máy, điểm
     nào còn thiếu loại phiếu gì. Trước đây là một danh sách phẳng, tên điểm
     nằm lẫn trong dòng chữ nhỏ. */
  html += '<div class="sec">Máy in theo điểm bán</div>';
  if (!miDs.length) {
    html += '<div class="card" style="padding:14px;font-size:13.5px;color:#6b7280">Chưa khai máy in nào.</div>';
  } else {
    var nhom = [];
    (miData.diem || []).forEach(function (x) { nhom.push({ ma: x.ma, ten: x.ten, may: [] }); });
    nhom.push({ ma: '', ten: 'Chưa gán điểm bán', chung: 1, may: [] });
    miDs.forEach(function (d, i) {
      var t = null;
      for (var j = 0; j < nhom.length; j++) if (nhom[j].ma === (d.diem || '')) { t = nhom[j]; break; }
      if (!t) { t = { ma: d.diem || '', ten: miTenDiem(d.diem), may: [] }; nhom.push(t); }
      t.may.push({ d: d, i: i });
    });
    nhom.forEach(function (g) {
      if (!g.may.length && !g.chung) {
        html += '<div class="card" style="padding:12px 14px;margin-bottom:10px">' +
          '<b style="font-size:14.5px">' + h(g.ten) + '</b>' +
          '<div style="font-size:12px;color:#b45309;margin-top:4px">Chưa có máy in nào cho điểm này. ' +
          'Máy chưa gán điểm bán vẫn dùng được cho mọi điểm.</div></div>';
        return;
      }
      if (!g.may.length) return;
      var thieu = [];
      ((miData && miData.vai_tro) || []).forEach(function (v) {
        var co = g.may.some(function (x) { return x.d.bat && (x.d.vai_tro || []).indexOf(v.k) >= 0 && (x.d.qz || '').trim(); });
        if (!co) thieu.push(miTenVaiTro(v.k));
      });
      html += '<div style="display:flex;align-items:baseline;justify-content:space-between;padding:2px 4px 6px">' +
        '<b style="font-size:14px;color:#0b7c93">' + h(g.ten) + '</b>' +
        '<span style="font-size:11.5px;color:' + (thieu.length ? '#b45309' : '#0f766e') + '">' +
        (thieu.length ? 'chưa có máy cho: ' + h(thieu.join(', ')) : 'đủ cả bốn loại phiếu') + '</span></div>';
      html += '<div class="card" style="margin-bottom:12px">' + g.may.map(function (x) {
        var d = x.d;
        var vt = (d.vai_tro || []).map(function (k) { return miIconVaiTro(k) + ' ' + miTenVaiTro(k); }).join(' · ');
        return '<div data-mimo="' + x.i + '" style="display:flex;align-items:center;gap:11px;padding:12px 14px;border-bottom:1px solid #f2f4f7;cursor:pointer">' +
          '<div style="width:34px;height:34px;flex:none;border-radius:10px;background:#eef2ff;display:flex;align-items:center;justify-content:center;font-size:17px">🖨</div>' +
          '<div style="flex:1;min-width:0"><b style="font-size:14.5px">' + h(d.ten) + '</b>' +
          '<div style="font-size:11.5px;color:#6b7280;margin-top:2px">' + h((d.hang ? d.hang + ' ' : '') + (d.model || '')) + ' · ' + h(miTenKho(d.kho)) +
          ((d.qz || '').trim() ? '' : ' · <span style="color:#b45309">chưa gán tên máy QZ</span>') + '</div>' +
          '<div style="font-size:11.5px;color:#98a2b3;margin-top:2px">' + (vt ? h(vt) : '<span style="color:#b45309">chưa chọn loại phiếu</span>') + '</div></div>' +
          '<span style="font-size:12px;font-weight:700;color:' + (d.bat ? '#0f766e' : '#a0a6b4') + '">' + (d.bat ? 'ĐANG DÙNG' : 'ĐÃ TẮT') + '</span>' +
          '<span style="color:#c8ccd4">›</span></div>';
      }).join('') + '</div>';
    });
  }

  var b = frame('Máy in', html, miSuaDuoc ? {
    footer: '<div style="display:flex;gap:8px">' +
      '<button class="btn gh" id="miThem" style="margin:0;flex:0 0 44%">➕ Thêm máy in</button>' +
      '<button class="btn" id="miLuu" style="margin:0;flex:1">💾 Lưu</button></div>'
  } : null);

  b.onclick = function (e) {
    var x = e.target.closest('[data-ctxoay]');
    if (x) {
      miData.can_tem = miCtDoc();
      miData.can_tem.xoay = +x.getAttribute('data-ctxoay');
      return go(scrMayIn0, true);
    }
    var t = e.target.closest('[data-mimo]');
    if (t) { miMo = +t.getAttribute('data-mimo'); miMoi = 0; go(scrMayInSua); }
  };
  /* Noi thang ngay o man danh sach, dung de nguoi dung mo tung may ra roi
     moi phat hien khong luu duoc. */
  if (!miSuaDuoc) {
    var nB = document.createElement('div');
    nB.style.cssText = 'font-size:12px;color:#92400e;background:#fffbeb;border:1px solid #fde68a;' +
      'border-radius:9px;padding:10px 12px;margin:10px 12px;line-height:1.6';
    nB.innerHTML = 'Tài khoản của anh chị <b>chỉ xem</b> được cấu hình máy in. ' +
      'Nhờ quản lý, kế toán hoặc quản trị hệ thống gán giúp một lần, gán xong thì cả tiệm dùng chung.';
    b.insertBefore(nB, b.firstChild);
  }
  var nThu = document.getElementById('ctThu');
  /* In thu bang DUNG thong so dang go tren man, chua luu cung in thu duoc.
     Bat luu truoc moi duoc thu la bat nguoi dung luu mot con so ho chua
     biet co dung khong. */
  if (nThu) nThu.onclick = function () {
    var c = miCtDoc();
    CFGBH = CFGBH || {};
    CFGBH.kho_in = CFGBH.kho_in || {};
    var t = CFGBH.kho_in.tem || { rong: 40, cao: 30 };
    CFGBH.kho_in.tem = {
      k: t.k || 'tem_40x30',
      rong: c.rong > 0 ? c.rong : (t.rong || 40),
      cao: c.cao > 0 ? c.cao : (t.cao || 30),
      ngang: c.ngang, doc: c.doc, xoay: c.xoay,
      css: '', cuon: 0
    };
    CFGBH.kho_in.tem.css = CFGBH.kho_in.tem.rong + 'mm ' + CFGBH.kho_in.tem.cao + 'mm';
    posInTemThu();
  };
  var nCtLuu = document.getElementById('ctLuu');
  if (nCtLuu) nCtLuu.onclick = async function () {
    var c = miCtDoc();
    busy(true);
    try {
      miData = await api('vagabond.may_in.luu_can_tem', c);
      miDs = miData.may || [];
      busy(false);
      toast('Đã lưu căn tem. Tải lại app ở quầy để máy in nhận số mới.', 4500);
      go(scrMayIn0, true);
    } catch (e2) { busy(false); baoTin((e2 && e2.message) || 'Không lưu được căn tem'); }
  };
  var nt = document.getElementById('miThem');
  if (nt) nt.onclick = function () {
    miDs.push({ ma: 'MI' + (miDs.length + 1), ten: '', hang: 'iPOS.VN', model: '', loai: '', so_seri: '',
      giao_tiep: '', nguon_dien: '', xuat_xu: '', diem: '', vai_tro: [], kho: '80mm', ghi_chu: '', bat: 1 });
    miMo = miDs.length - 1; miMoi = 1;
    go(scrMayInSua);
  };
  var nl = document.getElementById('miLuu');
  if (nl) nl.onclick = function () { miLuu(); };
}

/* ---------- Gan ten may in that cho tung may trong so ----------

   De khong dung ban Desk (anh Viet 22/08/2026), viec gan ten may in phai
   lam duoc ngay tren may quay. Hai ham nay lo phan kho nhat: nguoi dung
   khong phai go dung tung ky tu cai ten dai loong ngoong ma Windows dat cho
   may in, chi cham vao ten QZ doc duoc la xong. */

/* Vai manh ten NGAN hon de goi y. Ten day du chua so cong USB hoac duoi
   "(Copy 1)", doi day cam la lech; manh ngan thi song sot. */
function miQzGoiY(ten) {
  var day = String(ten || '').trim();
  var t = day.replace(/\s*\(.*?\)\s*$/, '').trim();
  var ra = [];
  if (t && t !== day) ra.push(t);
  var tu = t.split(/\s+/).filter(Boolean);
  if (tu.length > 1) ra.push(tu.slice(0, 2).join(' '));
  if (tu.length && tu[0].length >= 3) ra.push(tu[0]);
  return ra.filter(function (x, i) { return x && ra.indexOf(x) === i && x !== day; });
}

/* May in nao tren may tinh NAY dang khop voi manh dang go. */
function miQzKhop(manh) {
  var m = String(manh || '').toLowerCase().trim();
  if (!m) return [];
  var ds = (typeof IN_QZ !== 'undefined' && IN_QZ.may) ? IN_QZ.may : [];
  return ds.filter(function (t) { return String(t).toLowerCase().indexOf(m) >= 0; });
}

function scrMayInSua() {
  var d = (miDs || [])[miMo];
  if (!d) return go(scrMayIn, true);
  var o = function (nhan, id, gt, mo) {
    return '<div style="padding:11px 14px;border-bottom:1px solid #f2f4f7">' +
      '<div style="font-size:12px;color:#6b7280;margin-bottom:4px">' + nhan + '</div>' +
      '<input class="tin" id="' + id + '" value="' + h(gt == null ? '' : gt) + '" style="width:100%;margin:0">' +
      (mo ? '<div style="font-size:11.5px;color:#98a2b3;margin-top:4px;line-height:1.5">' + mo + '</div>' : '') + '</div>';
  };

  var html = '<div class="card">' +
    o('Tên gọi trong nhà', 'miTen', d.ten, 'Gọi sao cho nhân viên nhận ra, ví dụ Máy in hoá đơn quầy.') +
    o('Mã máy', 'miMa', d.ma, 'Chữ in hoa không dấu và số. Mã này đi vào nhật ký nên đặt xong đừng đổi.') +
    '</div>';

  html += '<div class="sec">Điểm bán</div><div class="card" style="padding:11px 12px">' +
    kmHangChip((miData.diem || []).map(function (x) {
      return posChipNut('data-midiem="' + h(x.ma) + '"', h(x.ten), d.diem === x.ma);
    }).join('')) + '</div>';

  html += '<div class="sec">Máy này in loại phiếu nào</div><div class="card" style="padding:11px 12px">' +
    kmHangChip((miData.vai_tro || []).map(function (v) {
      return posChipNut('data-mivt="' + h(v.k) + '"', (v.ic || '🖨') + ' ' + h(v.ten), (d.vai_tro || []).indexOf(v.k) >= 0);
    }).join('')) +
    '<div style="font-size:11.5px;color:#98a2b3;margin-top:8px;line-height:1.6">' +
    'Chọn được nhiều loại. Đây là ghi nhớ cho người dùng và là chỗ app lấy khổ giấy, ' +
    'không phải lệnh điều khiển máy in.</div></div>';

  html += '<div class="sec">Khổ giấy</div><div class="card" style="padding:11px 12px">' +
    kmHangChip((miData.kho_giay || []).map(function (k) {
      return posChipNut('data-mikho="' + h(k.k) + '"', h(k.ten), d.kho === k.k);
    }).join('')) +
    '<div style="font-size:11.5px;color:#98a2b3;margin-top:8px;line-height:1.6">' +
    'Số này app dùng thật khi in. Đổi ở đây là bản in đổi theo, không phải sửa phần mềm.</div></div>';

  /* Khoi gan ten may in that. Dat NGAY SAU kho giay vi hai thu nay di voi
     nhau: kho giay quyet dinh ban in trong the nao, ten may quyet dinh no
     ra cai may nao. */
  var qzCo = (typeof IN_QZ !== 'undefined' && IN_QZ.co) ? 1 : 0;
  var qzDs = (typeof IN_QZ !== 'undefined' && IN_QZ.may) ? IN_QZ.may : [];
  var khop = miQzKhop(d.qz);
  html += '<div class="sec">Tên máy in trên máy tính ở quầy</div>' +
    '<div class="card" style="padding:11px 12px">' +
    '<input class="tin" id="miQz" value="' + h(d.qz || '') + '" placeholder="Ví dụ XP-350 hoặc TM-T82" style="width:100%;margin:0">' +
    '<div style="font-size:11.5px;color:#98a2b3;margin-top:6px;line-height:1.6">' +
    'Chỉ cần một <b>mảnh ngắn</b> của tên, không cần gõ đủ. Tên máy in trên Windows đổi ' +
    'theo cổng USB, mảnh ngắn thì sống sót qua mỗi lần cắm lại.</div>';

  if (!qzCo) {
    html += '<div style="margin-top:9px;padding:9px 11px;border-radius:9px;background:#fffbeb;' +
      'border:1px solid #fcd34d;font-size:12.5px;color:#7c4a03;line-height:1.6">' +
      'Máy tính này chưa nối được QZ Tray nên chưa dò được tên máy in. ' +
      'Gõ tay cũng được, nhưng ra đúng quầy rồi chạm chọn thì chắc hơn.</div>';
  } else if (!qzDs.length) {
    html += '<div style="margin-top:9px;font-size:12.5px;color:#b45309">QZ Tray không thấy máy in nào trên máy tính này.</div>';
  } else {
    html += '<div style="font-size:11.5px;color:#6b7280;margin:10px 0 6px">CHẠM MỘT TÊN QZ ĐANG THẤY</div>' +
      kmHangChip(qzDs.map(function (t) {
        return posChipNut('data-miqz="' + h(t) + '"', h(t), String(d.qz || '') === t);
      }).join(''));
    var gy = [];
    qzDs.forEach(function (t) { gy = gy.concat(miQzGoiY(t)); });
    gy = gy.filter(function (x, i) { return gy.indexOf(x) === i; });
    if (gy.length) {
      html += '<div style="font-size:11.5px;color:#6b7280;margin:10px 0 6px">HOẶC LẤY MẢNH NGẮN HƠN</div>' +
        kmHangChip(gy.map(function (t) {
          return posChipNut('data-miqz="' + h(t) + '"', h(t), String(d.qz || '') === t);
        }).join(''));
    }
  }

  if (d.qz) {
    html += '<div style="margin-top:10px;padding:9px 11px;border-radius:9px;font-size:12.5px;line-height:1.6;' +
      (khop.length === 1
        ? 'background:#ecfdf3;border:1px solid #6ce9a6;color:#05603a">✅ Trên máy tính này đang khớp đúng một máy: <b>' + h(khop[0]) + '</b>'
        : khop.length > 1
          ? 'background:#fffbeb;border:1px solid #fcd34d;color:#7c4a03">⚠️ Mảnh này khớp ' + khop.length + ' máy: <b>' + h(khop.join(', ')) + '</b>. Máy sẽ lấy cái đầu tiên. Gõ dài thêm cho khỏi nhầm.'
        : 'background:#fef2f2;border:1px solid #fecaca;color:#b3261e">Chưa khớp máy in nào trên máy tính này. Nếu đang ngồi ở quầy khác thì bình thường, còn ngồi ngay quầy đó thì kiểm lại tên.') +
      '</div>';
  }
  html += '</div>';

  html += '<div class="sec">Thông số thiết bị</div><div class="card">' +
    o('Hãng', 'miHang', d.hang, '') +
    o('Model', 'miModel', d.model, '') +
    o('Loại máy', 'miLoai', d.loai, 'Ví dụ Thermal Receipt Printer hay Thermal Barcode Printer.') +
    o('Số sê-ri', 'miSeri', d.so_seri, 'Đọc trên tem dán dưới đáy máy. Cần khi gọi bảo hành.') +
    o('Giao tiếp', 'miGiaoTiep', d.giao_tiep, 'Ví dụ USB, Serial, Ethernet.') +
    o('Nguồn điện', 'miNguon', d.nguon_dien, '') +
    o('Xuất xứ', 'miXuatXu', d.xuat_xu, '') +
    o('Ghi chú', 'miGhiChu', d.ghi_chu, '') +
    '</div>';

  html += '<div class="card" style="padding:11px 12px">' +
    kmHangChip(posChipNut('data-mibat="1"', d.bat ? '● Đang dùng' : '○ Đã tắt', !!d.bat)) +
    '<div style="font-size:11.5px;color:#98a2b3;margin-top:7px;line-height:1.6">' +
    'Tắt thì máy này không còn nhận loại phiếu nào nữa, nhưng thông số vẫn giữ lại để tra sau.</div></div>';

  var b = frame(d.ten || 'Máy in mới', html, miSuaDuoc ? {
    footer: '<div style="display:flex;gap:8px">' +
      '<button class="btn gh" id="miBo" style="margin:0;flex:0 0 34%;color:#b3261e;border-color:#fecaca">Bỏ máy này</button>' +
      '<button class="btn" id="miLuu2" style="margin:0;flex:1">💾 Lưu</button></div>'
  } : null);

  b.onclick = function (e) {
    /* KHOA HAN phan cham chon khi khong du vai (v294, anh Viet 24/08/2026).

       Bay giao dien cua ban cu: doan gan su kien nay nam TRUOC dong
       `if (!miSuaDuoc) return;` o duoi, nen nguoi khong du vai van cham chon
       duoc moi chip, man van doi mau y nhu da cau hinh xong, ma chan man
       khong co bat ky nut Luu nao. Cham xong roi roi man la mat sach,
       khong mot loi canh bao.

       Ban De o quay dinh dung ca nay ngay 24/08: bao "khong co nut gi de
       luu setting ca". Nay cham vao la duoc noi thang ai gan giup duoc. */
    if (!miSuaDuoc) {
      return baoTin('Tài khoản của anh chị chỉ xem được cấu hình máy in, ' +
        'chưa sửa được. Nhờ quản lý, kế toán hoặc quản trị hệ thống mở màn này gán ' +
        'giúp một lần, gán xong thì cả tiệm dùng chung.', 'Chưa sửa được');
    }
    /* Cham mot chip la co thay doi chi nam trong bo nho, chua xuong may
       chu. Dat cau hoi de nut lui phai hoi truoc khi bo di. */
    S.chuaLuu = 'Cấu hình máy in đang sửa dở, chưa bấm Lưu. Rời màn này là mất.';
    var t = e.target.closest('[data-midiem]');
    if (t) { miDoc(); d.diem = t.getAttribute('data-midiem'); return go(scrMayInSua, true); }
    t = e.target.closest('[data-mivt]');
    if (t) {
      miDoc();
      var k = t.getAttribute('data-mivt');
      d.vai_tro = d.vai_tro || [];
      var i = d.vai_tro.indexOf(k);
      if (i >= 0) d.vai_tro.splice(i, 1); else d.vai_tro.push(k);
      /* Chon in tem thi tu nhay sang kho tem, va nguoc lai: khoi de nguoi
         dung luu xong moi an loi tu may chu. */
      var laTem = d.vai_tro.indexOf('tem') >= 0;
      var kho = (miData.kho_giay || []).filter(function (x) { return x.k === d.kho; })[0] || {};
      if (laTem && kho.cuon) d.kho = 'tem_40x30';
      if (!laTem && d.vai_tro.length && !kho.cuon) d.kho = '80mm';
      return go(scrMayInSua, true);
    }
    t = e.target.closest('[data-mikho]');
    if (t) { miDoc(); d.kho = t.getAttribute('data-mikho'); return go(scrMayInSua, true); }
    t = e.target.closest('[data-miqz]');
    if (t) { miDoc(); d.qz = t.getAttribute('data-miqz'); return go(scrMayInSua, true); }
    if (e.target.closest('[data-mibat]')) { miDoc(); d.bat = d.bat ? 0 : 1; return go(scrMayInSua, true); }
  };
  /* Chua do QZ lan nao (vao thang man nay chu khong qua man danh sach) thi
     do roi ve lai, de danh sach ten may in hien ra cho ma cham. */
  if (typeof inNgamDo === 'function' && typeof IN_QZ !== 'undefined' && !IN_QZ.do_roi) {
    inNgamDo().then(function () {
      if (miMo === (miDs || []).indexOf(d)) go(scrMayInSua, true);
    }).catch(function () { });
  }

  if (!miSuaDuoc) return;
  document.getElementById('miLuu2').onclick = function () { miDoc(); miLuu(); };
  document.getElementById('miBo').onclick = async function () {
    var ok = await confirmSheet('Bỏ máy in ' + (d.ten || 'mới') + '?',
      'Thông số máy này sẽ mất khỏi danh sách. Muốn giữ lại để tra sau thì tắt nó đi thay vì bỏ.', 'Bỏ máy này', true);
    if (!ok) return;
    /* Đánh dấu XOÁ thay vì cắt khỏi mảng: máy chủ nay trộn theo mã máy nên
       một máy chỉ biến mất khi có cờ này, còn máy không gửi lên thì được giữ
       nguyên. Nhờ vậy hai người cùng sửa hai máy khác nhau không xoá của
       nhau (anh Việt 24/08/2026). */
    miDs[miMo].xoa = 1;
    miLuu(1);
  };
}

function miDoc() {
  var d = (miDs || [])[miMo];
  if (!d) return;
  var v = function (id) { var e = document.getElementById(id); return e ? String(e.value).trim() : null; };
  var g;
  if ((g = v('miTen')) !== null) d.ten = g;
  if ((g = v('miMa')) !== null) d.ma = g.toUpperCase();
  if ((g = v('miHang')) !== null) d.hang = g;
  if ((g = v('miModel')) !== null) d.model = g;
  if ((g = v('miLoai')) !== null) d.loai = g;
  if ((g = v('miSeri')) !== null) d.so_seri = g;
  if ((g = v('miGiaoTiep')) !== null) d.giao_tiep = g;
  if ((g = v('miNguon')) !== null) d.nguon_dien = g;
  if ((g = v('miXuatXu')) !== null) d.xuat_xu = g;
  if ((g = v('miGhiChu')) !== null) d.ghi_chu = g;
  if ((g = v('miQz')) !== null) d.qz = g;
}

async function miLuu(veDanhSach) {
  busy(true);
  try {
    miData = await api('vagabond.may_in.luu', { may: JSON.stringify(miDs) });
    miDs = miData.may || []; miSuaDuoc = miData.sua_duoc ? 1 : 0;
    S.chuaLuu = '';
    /* Doi kho giay xong thi cau hinh ban hang cu van con trong bo nho, ban
       in tiep theo se ra kho cu. Xoa di de lan in sau doc lai. */
    CFGBH = null;
    busy(false);
    toast('Đã lưu máy in');
    miMoi = 0;
    go(scrMayIn, veDanhSach ? true : true);
  } catch (e) {
    busy(false);
    baoTin((e && e.message) || 'Không lưu được');
  }
}


/* ---------- Ho so mot khach hang (anh Viet 12/08/2026) ----------

   Truoc day bam vao mot khach chi hien mot bang gan hang, khong co thong
   tin gi de cham soc ho. Nay la mot man day du: lien he sua duoc ngay tai
   cho, lich su mua ca ben he nay lan ben Fabi, tinh trang the thanh vien
   va con bao nhieu tien nua thi len hang.

   Cac o mang tu Fabi sang de CHI DOC: sua chung khong lam khach duoc cham
   soc tot hon, ma lai mat dau vet so lieu cu. */
var khMa = '', khHs = null, khSua = null, khDsHang = [];

async function scrKhachChiTiet() {
  if (!khMa) return go(scrKhachHang, true);
  frame('Khách hàng', '<div class="emp"><div class="e1">⏳</div><div>Đang đọc hồ sơ khách...</div></div>');
  try {
    khHs = await api('vagabond.khach_hang.ho_so', { khach: khMa });
    khDsHang = (await api('vagabond.khach_hang.ds_hang', {})).hang || [];
  } catch (e) {
    frame('Khách hàng', '<div class="emp"><div class="e1">⚠️</div><div>' + h((e && e.message) || 'Không đọc được') + '</div></div>');
    return;
  }
  khSua = null;
  khCtVe();
}

function khO(nhan, gt, phu) {
  return '<div style="display:flex;justify-content:space-between;gap:12px;padding:9px 0;border-bottom:1px solid #f4f5f8">' +
    '<span style="color:#6b7280;font-size:13px;flex:0 0 42%">' + nhan + '</span>' +
    '<span style="flex:1;min-width:0;text-align:right;font-size:13.5px' + (gt ? ';font-weight:600' : ';color:#c3c8d4') + '">' +
    (gt ? h(gt) : 'chưa có') + (phu ? '<div style="font-size:11.5px;color:#98a2b3;font-weight:400;margin-top:2px">' + h(phu) + '</div>' : '') +
    '</span></div>';
}

function khNgay(s) { return s ? posNgayVn(String(s).slice(0, 10)) : ''; }

function khCtVe() {
  var d = khHs.khach || {}, lh = khHs.lien_he || {}, the = khHs.the || {};
  var hg = khHs.hang || {}, mn = khHs.mua_next || {}, mf = khHs.mua_fabi || {};

  /* The thanh vien in NGUYEN TAM, khong cat. Ban cu dat max-height 132px
     kem object-fit cover nen anh 1012x638 bi xen mat dai duoi - dung cho
     co ten hang tren the (anh Viet 13/08/2026). Nay de the o giua mot
     khung co dem, giu dung ti le 1.586:1, ten hang doc o dong chu ben
     duoi the. */
  var html = '<div class="card" style="padding:0;overflow:hidden">' +
    (hg.anh
      ? '<div style="padding:14px 14px 0;background:#fafbfc"><img src="' + h(hg.anh) + '" alt="' + h(hg.ten_hang || '') +
        '" style="width:100%;max-width:330px;aspect-ratio:1.586;object-fit:contain;display:block;margin:0 auto;border-radius:9px"></div>'
      : '') +
    '<div style="padding:13px 14px">' +
    '<div style="font-size:18px;font-weight:800">' + h(d.customer_name || khMa) + '</div>' +
    '<div style="font-size:12.5px;color:#6b7280;margin-top:3px">' +
    '<span style="font-family:ui-monospace,monospace">' + h(khMa) + '</span>' +
    (lh.sdt ? ' · ' + h(lh.sdt) : '') + ' · ' + h(d.customer_group || 'chưa gắn nhóm') + '</div>' +
    (hg.name
      ? '<div style="font-size:12.5px;color:#0f766e;font-weight:700;margin-top:5px">' + h(hg.ten_hang || hg.name) +
        (hg.giam_gia ? ' · giảm ' + money(hg.giam_gia) + '%' : '') +
        (hg.tich_diem ? ' · tích ' + money(hg.tich_diem) + '%' : '') + '</div>'
      : khHs.ly_si ? '' : '<div style="font-size:12.5px;color:#b45309;font-weight:700;margin-top:5px">Chưa xếp hạng</div>') +
    '</div></div>';

  if (khHs.la_gop) {
    html += '<div class="card" style="padding:12px 14px;background:#fffbeb;border:1.5px solid #fcd34d;font-size:13px;color:#92400e;line-height:1.6">' +
      'Đây là giỏ dùng chung cho khách vãng lai, không phải một người thật. Không gắn hạng và không tích điểm cho bản ghi này.</div>';
  }
  /* v1287: khách sỉ đứng ngoài điểm, hạng, quà của khách lẻ. */
  if (khHs.ly_si) html += '<div class="card" style="padding:12px 14px;background:#f8fafc;border:1px solid #e2e8f0;font-size:13.5px;color:#344054;line-height:1.6">' + h(khHs.ly_si) + '</div>';

  /* v614 CRM: nhóm khách, đồng ý nhận tin, món hay mua, nhật ký liên hệ.
     Đọc riêng sau khi vẽ (crmGanHoSo trong 58-crm.js) để màn hồ sơ không phải
     chờ thêm một lượt hỏi máy chủ. Giỏ dùng chung thì không có phần này. */
  if (!khHs.la_gop) html += '<div id="crmHs"></div>';

  /* --- The thanh vien --- */
  html += '<div class="sec">Thẻ thành viên</div><div class="card" style="padding:4px 14px 10px">' +
    khO('Điểm hiện có', money(the.diem || 0) + ' điểm') + (khHs.ly_si ? '' :
    khO('Chi tiêu trong kỳ xét', money(the.tien_ky || 0) + ' đ', (the.so_thang || 12) + ' tháng gần nhất, đã cộng phần tiêu bên Fabi') +
    khO('Hạng đủ điều kiện', the.hang_du_dieu_kien || '', the.hang_du_dieu_kien && hg.name && the.hang_du_dieu_kien !== hg.name ? 'khác hạng đang gắn' : '') +
    (the.hang_tiep
      ? khO('Còn thiếu để lên ' + the.hang_tiep, money(the.con_thieu) + ' đ')
      : khO('Hạng tiếp theo', '', 'đang ở hạng cao nhất theo chi tiêu')) +
    khO('Hạng tính từ ngày', khNgay(d.vgb_hang_tu))) +
    '</div>';

  /* --- Gan hang --- */
  if (!khHs.la_gop && !khHs.ly_si) {
    html += '<div class="card" style="padding:11px 12px">' +
      '<div style="font-size:12.5px;color:#6b7280;font-weight:700;margin-bottom:8px">GẮN HẠNG</div>' +
      kmHangChip(khDsHang.map(function (x) {
        return posChipNut('data-khsh="' + h(x.name) + '"',
          hangChipAnh(x, 16) + h(x.ten_hang) + (x.giam_gia ? ' −' + money(x.giam_gia) + '%' : ''), (d.vgb_hang || '') === x.name);
      }).join('') + ((d.vgb_hang || '') ? posChipNut('data-khsh=""', '✕ Bỏ hạng', false, 1) : '')) + '</div>';
  }

  /* --- Lien he: sua duoc ngay tai cho --- */
  html += '<div class="sec">Liên hệ</div><div class="card" style="padding:4px 14px 10px">' +
    khO('Số điện thoại', lh.sdt) +
    khO('Email', lh.email) +
    khO('Sinh nhật', khNgay(d.vgb_sinh_nhat)) +
    khO('Giới tính', d.gender === 'Male' ? 'Nam' : (d.gender === 'Female' ? 'Nữ' : '')) +
    khO('Địa chỉ', d.vgb_dia_chi_cu) +
    khO('Zalo user id', d.vgb_zalo_id) +
    khO('Nhãn', d.vgb_tags) +
    '<div style="padding-top:10px"><button class="btn gh" id="khSuaTt" style="margin:0;width:100%">✏️ Sửa thông tin liên hệ</button></div>' +
    '</div>';

  /* --- Mua hang ben he nay --- */
  html += '<div class="sec">Mua hàng trên hệ này</div><div class="card" style="padding:4px 14px 10px">' +
    khO('Số hoá đơn', money(mn.so_don || 0) + ' hoá đơn') +
    khO('Tổng đã chi', money(mn.tien || 0) + ' đ') +
    khO('Trung bình mỗi hoá đơn', mn.so_don ? money(Math.round(mn.trung_binh)) + ' đ' : '') +
    khO('Mua lần đầu', khNgay(mn.lan_dau)) +
    khO('Mua lần cuối', khNgay(mn.lan_cuoi)) +
    '</div>';

  /* --- Mua hang ben Fabi --- */
  if (mf.tien || mf.so_don || mf.lan_cuoi) {
    html += '<div class="sec">Lịch sử bên Fabi</div><div class="card" style="padding:4px 14px 10px">' +
      khO('Số hoá đơn', money(mf.so_don || 0) + ' hoá đơn') +
      khO('Tổng đã chi', money(mf.tien || 0) + ' đ', 'số này được cộng vào khi xét hạng') +
      khO('Trung bình mỗi hoá đơn', mf.so_don ? money(Math.round(mf.trung_binh)) + ' đ' : '') +
      khO('Mua lần đầu', khNgay(mf.lan_dau)) +
      khO('Mua lần cuối', khNgay(mf.lan_cuoi)) +
      khO('Cửa hàng hay mua', mf.cua_hang) +
      khO('Đăng ký thành viên', khNgay(d.vgb_ngay_dang_ky), d.vgb_kenh_dang_ky ? 'qua ' + d.vgb_kenh_dang_ky : '') +
      '</div>';
  }

  /* --- Hoa don gan day --- */
  var don = khHs.don_gan_day || [];
  html += '<div class="sec">Hoá đơn gần đây</div><div class="card" style="padding:6px 14px">';
  if (!don.length) {
    html += '<div style="padding:16px 0;color:#a0a6b4;text-align:center">Chưa có hoá đơn nào trên hệ này.</div>';
  } else {
    html += don.map(function (o) {
      return '<div style="display:flex;align-items:center;gap:10px;padding:9px 0;border-bottom:1px solid #f4f5f8">' +
        '<div style="flex:1;min-width:0"><div style="font-size:13.5px;font-weight:600">' + h(o.name) + '</div>' +
        '<div style="font-size:11.5px;color:#98a2b3">' + posNgayVn(String(o.posting_date).slice(0, 10)) +
        (o.custom_nguon ? ' · ' + h(o.custom_nguon) : '') + (o.vgb_quay ? ' · ' + h(o.vgb_quay) : '') + '</div></div>' +
        '<b style="white-space:nowrap">' + money(o.grand_total) + ' đ</b></div>';
    }).join('');
  }
  html += '</div>';

  /* --- So diem --- */
  html += '<div class="card" style="padding:11px 12px">' +
    '<button class="btn gh" id="khSoDiem" style="margin:0;width:100%">🧾 Xem sổ điểm</button></div>';

  var b = frame(d.customer_name || 'Khách hàng', html, null);
  b.onclick = async function (e) {
    var t = e.target.closest('[data-khsh]');
    if (!t) return;
    var hgm = t.getAttribute('data-khsh');
    busy(true);
    try {
      await api('vagabond.khach_hang.dat_hang', { khach: khMa, hang: hgm });
      khHs = await api('vagabond.khach_hang.ho_so', { khach: khMa });
      busy(false);
      toast(hgm ? 'Đã xếp vào hạng ' + hgm : 'Đã bỏ hạng');
      khCtVe();
    } catch (er) { busy(false); toast((er && er.message) || 'Không đặt được hạng', 4000); }
  };
  var ns = document.getElementById('khSuaTt');
  if (ns) ns.onclick = function () { khSheetSua(); };
  var nd = document.getElementById('khSoDiem');
  if (nd) nd.onclick = function () { khSheetSoDiem(); };
  if (!khHs.la_gop && typeof crmGanHoSo === 'function') crmGanHoSo(khMa, d.customer_name || khMa);
}

/* Sua thong tin lien he. So dien thoai va email di vao LIEN HE chu khong
   ghi thang vao Customer - truong mobile_no cua Customer la chi doc, ghi
   thang vao do thi lan sau ai bam Luu la so bien mat. */
function khSheetSua() {
  var d = khHs.khach || {}, lh = khHs.lien_he || {};
  var f = {
    ten: d.customer_name || '', sdt: lh.sdt || '', email: lh.email || '',
    sinh_nhat: String(d.vgb_sinh_nhat || '').slice(0, 10),
    gioi_tinh: d.gender || '', dia_chi: d.vgb_dia_chi_cu || '',
    zalo: d.vgb_zalo_id || '', tags: d.vgb_tags || ''
  };
  var ov = document.createElement('div'); ov.className = 'sh';
  var box = document.createElement('div'); box.className = 'shb';
  var o = function (nhan, id, gt, kieu, mo) {
    return '<div style="padding:10px 0;border-bottom:1px solid #f2f4f7">' +
      '<div style="font-size:12px;color:#6b7280;margin-bottom:4px">' + nhan + '</div>' +
      '<input class="tin" id="' + id + '" type="' + (kieu || 'text') + '" value="' + h(gt) + '" style="width:100%;margin:0">' +
      (mo ? '<div style="font-size:11.5px;color:#98a2b3;margin-top:4px;line-height:1.5">' + mo + '</div>' : '') + '</div>';
  };
  box.innerHTML = '<div class="shh"><b>Sửa thông tin khách</b><div class="x">&times;</div></div>' +
    '<div style="padding:4px 14px calc(env(safe-area-inset-bottom,0px) + 14px)">' +
    o('Tên khách', 'khfTen', f.ten) +
    o('Số điện thoại', 'khfSdt', f.sdt, 'tel', 'Gõ kiểu nào cũng được, máy tự đưa về dạng 0 ở đầu.') +
    o('Email', 'khfEmail', f.email, 'email') +
    o('Sinh nhật', 'khfSn', f.sinh_nhat, 'date', 'Để trống nếu chưa biết. Đừng điền bừa, máy dùng ngày này để chúc mừng.') +
    '<div style="padding:10px 0;border-bottom:1px solid #f2f4f7">' +
    '<div style="font-size:12px;color:#6b7280;margin-bottom:6px">Giới tính</div>' +
    kmHangChip(
      posChipNut('data-khgt="Male"', 'Nam', f.gioi_tinh === 'Male') +
      posChipNut('data-khgt="Female"', 'Nữ', f.gioi_tinh === 'Female') +
      posChipNut('data-khgt=""', 'Chưa rõ', !f.gioi_tinh)) + '</div>' +
    o('Địa chỉ', 'khfDc', f.dia_chi) +
    o('Zalo user id', 'khfZalo', f.zalo) +
    o('Nhãn', 'khfTags', f.tags, 'text', 'Mỗi nhãn cách nhau bằng dấu phẩy.') +
    '<button class="btn" id="khfLuu" style="width:100%;margin-top:14px">💾 Lưu</button></div>';
  ov.appendChild(box); document.body.appendChild(ov);
  function dong() { ov.remove(); }
  ov.onclick = function (e) { if (e.target === ov) dong(); };
  box.querySelector('.x').onclick = dong;
  box.addEventListener('click', function (e) {
    var t = e.target.closest('[data-khgt]');
    if (!t) return;
    f.gioi_tinh = t.getAttribute('data-khgt');
    box.querySelectorAll('[data-khgt]').forEach(function (n) {
      var on = n.getAttribute('data-khgt') === f.gioi_tinh;
      n.style.background = on ? '#0d9488' : '#fff';
      n.style.color = on ? '#fff' : '#374151';
      n.style.borderColor = on ? '#0d9488' : '#d7dce5';
      n.style.fontWeight = on ? '800' : '600';
    });
  });
  document.getElementById('khfLuu').onclick = async function () {
    var v = function (id) { var n = document.getElementById(id); return n ? String(n.value).trim() : ''; };
    busy(true);
    try {
      khHs = await api('vagabond.khach_hang.luu_ho_so', {
        khach: khMa,
        dat: JSON.stringify({
          ten: v('khfTen'), sdt: v('khfSdt'), email: v('khfEmail'),
          sinh_nhat: v('khfSn'), gioi_tinh: f.gioi_tinh, dia_chi: v('khfDc'),
          zalo: v('khfZalo'), tags: v('khfTags')
        })
      });
      busy(false); dong(); toast('Đã lưu'); khCtVe();
    } catch (er) { busy(false); baoTin((er && er.message) || 'Không lưu được'); }
  };
}

async function khSheetSoDiem() {
  busy(true);
  var k;
  try { k = await api('vagabond.khach_hang.so_diem', { khach: khMa, so_dong: 50 }); }
  catch (e) { busy(false); return toast((e && e.message) || 'Không đọc được sổ điểm'); }
  busy(false);
  var ov = document.createElement('div'); ov.className = 'sh';
  var box = document.createElement('div'); box.className = 'shb';
  var but = k.but || [];
  box.innerHTML = '<div class="shh"><b>Sổ điểm</b><div class="x">&times;</div></div>' +
    '<div style="padding:4px 14px calc(env(safe-area-inset-bottom,0px) + 14px)">' +
    '<div style="font-size:12.5px;color:#6b7280;margin-bottom:10px">Số dư <b>' + money(k.so_du || 0) + ' điểm</b>. 1 điểm bằng 1 đồng.</div>' +
    (but.length
      ? but.map(function (x) {
          return '<div style="display:flex;align-items:center;gap:10px;padding:9px 0;border-bottom:1px solid #f4f5f8">' +
            '<div style="flex:1;min-width:0"><div style="font-size:13.5px">' + h(x.loai || '') + '</div>' +
            '<div style="font-size:11.5px;color:#98a2b3">' + h(String(x.ngay || '').slice(0, 16)) +
            (x.hoa_don ? ' · ' + h(x.hoa_don) : '') + (x.ghi_chu ? '<br>' + h(x.ghi_chu) : '') + '</div></div>' +
            '<b style="white-space:nowrap;color:' + ((x.diem || 0) < 0 ? '#b3261e' : '#0f766e') + '">' +
            ((x.diem || 0) > 0 ? '+' : '') + money(x.diem || 0) + '</b></div>';
        }).join('')
      : '<div style="padding:20px 0;color:#a0a6b4;text-align:center">Chưa có bút nào.</div>') +
    '</div>';
  ov.appendChild(box); document.body.appendChild(ov);
  function dong() { ov.remove(); }
  ov.onclick = function (e) { if (e.target === ov) dong(); };
  box.querySelector('.x').onclick = dong;
}


/* ---------- Don con treo: hoa don sales chua ghi so duoc, va vi sao ----------
   Anh Viet 13/08/2026 hoi vi sao ba don o nguon sales khong tu ghi so va tu
   xuat hoa don. Chuoi cuoi ngay VAN chan dung - don chua chon phuong thuc,
   don chuyen khoan chua ve tien thi khong duoc ghi so. Cai sai la chan xong
   roi im lang: loi chi vao Error Log, khong ai mo, nen 149 don tu 01-04/08
   nam nhap nua thang (114 trieu) khong ai hay.

   Man nay bay het ra: tung don, ly do, so tien SePay da nhan, va nut xu. */
var dtNgay = 14, dtLoc = '';
/* v1183: link tin 23:55 mở đúng tập tin đã đếm (?mo=ca-hom-nay: cả hôm nay), hoặc đúng một đơn (?mo=<mã đơn>). */
var dtHomNay = 0, DT_MO = null;
try { DT_MO = vgbMoTuDiaChi(location.search, location.pathname, '/don-con-treo'); } catch (eDtMo) { DT_MO = null; }
var DT_MAU = {
  chua_thay_tien: ['#fff7ed', '#fed7aa', '#9a3412', '❓'],
  don_0_dong: ['#fff7ed', '#fed7aa', '#9a3412', '🏷'],
  pt_sai_nguon: ['#fef2f2', '#fecaca', '#991b1b', '⚠'],
  chua_ve_tien: ['#fefce8', '#fde68a', '#854d0e', '⏳'],
  san_sang: ['#f0fdf4', '#bbf7d0', '#166534', '✅'],
  tang_chua_khai: ['#fef2f2', '#fecaca', '#991b1b', '✏️'],
  tang_cho_duyet: ['#faf5ff', '#e9d5ff', '#6b21a8', '🎁'],
  tang_tu_choi: ['#fef2f2', '#fecaca', '#991b1b', '✖️']
};

/* Bill quầy mở màn bill của quầy, đơn Sales mở màn chi tiết đơn. */
function dtMoDon(ten, quay) { return go(function () { return quay ? scrPosBill(ten) : scrDsView(ten, false); }); }

/* v1401, anh Việt 02/01/2027 "soát mấy lần rồi mà vẫn sót": phần Sót hoá đơn nằm ngay trong màn Đơn còn treo, soát từ
   đơn và từ tiền chứ không từ tờ hoá đơn. dtPhan: '' chưa ghi sổ, 'sot' còn phải xử, 'soat' đã soát. */
var dtPhan = '', dsS = { ly: '', nguon: '', ngay: 0 };
var DS_MAU = {
  giao_chua_hd: ['#fef2f2', '#fecaca', '#991b1b', '🧾'],
  thu_chua_giao: ['#fef2f2', '#fecaca', '#991b1b', '💰'],
  qua_ngay: ['#fefce8', '#fde68a', '#854d0e', '📅'],
  hop_dong: ['#fefce8', '#fde68a', '#854d0e', '📄'],
  nhap: ['#fef2f2', '#fecaca', '#991b1b', '📝'],
  chua_hddt: ['#fef2f2', '#fecaca', '#991b1b', '⚡'],
  tien_mat_bill: ['#fefce8', '#fde68a', '#854d0e', '🏦'],
  thieu_sau: ['#fefce8', '#fde68a', '#854d0e', '✏️']
};
function dtChipPhan() {
  return kmHangChip(posChipNut('data-dtphan=""', 'Chưa ghi sổ', !dtPhan) + posChipNut('data-dtphan="sot"', 'Sót hoá đơn', dtPhan === 'sot') +
    posChipNut('data-dtphan="soat"', 'Đã soát', dtPhan === 'soat'));
}
function dtGanPhan() {
  Array.prototype.forEach.call(document.querySelectorAll('[data-dtphan]'), function (el) {
    el.onclick = function () { dtPhan = el.getAttribute('data-dtphan'); dsS = { ly: '', nguon: '', ngay: 0 }; go(scrDonTreo, true); };
  });
}
/* Số ngày đơn đã nằm lại, tính theo ngày lịch. */
function dsTuoi(ngay, nay) { return Math.max(0, Math.round((new Date(nay + 'T00:00:00') - new Date(String(ngay) + 'T00:00:00')) / 864e5)); }
function dsMoDong(r) {
  if (r.nhom === 'don') { SDD_MO = { ma: r.mo, ngay: '' }; return go(scrSoDonDatTruoc); }
  if (r.nhom === 'hd' || r.nhom === 'thieu') return dtMoDon(r.mo, String(r.nguon || '').indexOf('Quầy') === 0);
  /* v1415: đơn sỉ web, bánh thiết kế riêng mở thẳng chi tiết đơn đó; đơn chat cũ tìm theo mã ở Đơn hàng. */
  if (r.nhom === 'dat' && r.kieu === 'si') { bsiMo = r.mo; return go(scrDonSiWebCt); }
  if (r.nhom === 'dat' && r.kieu === 'tkr') { ddtMo = r.mo; return go(scrDonDatTruocCt); }
  if (r.nhom === 'dat') { SDD_MO = { ma: r.ma, ngay: '' }; return go(scrSoDonDatTruoc); }
  if (r.nhom === 'hop_dong') return go(function () { return scrHdView(r.mo); });
  return baoTin('Khoản ' + money(r.tien) + ' đ ngày ' + dtNgayVn(r.ngay) + ', ' + (r.nhom === 'tien' ? 'nội dung ghi mã ' + (r.hien || '') : 'đơn ' + r.ma) + '.\n\n' + (r.viec || ''));
}
async function dsVeSot(conMan) {
  var d, nay = today();
  try { d = await api('vagabond.soat_tu_don.danh_sach', {}); }
  catch (e) {
    if (!conMan()) return;
    frame('Đơn còn treo', locGonThe([{ ten: 'Xem', chon: 1, html: dtChipPhan() }]) + '<div class="emp"><div class="e1">⚠️</div><div>' + h((e && e.message) || 'Không tải được') + '</div></div>');
    return dtGanPhan();
  }
  if (!conMan()) return;
  var soat = dtPhan === 'soat', LD = d.ly_do || {}, rows = (soat ? d.da_soat : d.rows) || [];
  rows.forEach(function (r) { r.grand_total = r.tien; r.viec = (d.viec || {})[r.loai] || ''; });
  var LY = [{ k: '', nhan: 'Tất cả', loc: function () { return true; } }].concat(Object.keys(LD).map(function (k) {
    return { k: k, nhan: ((DS_MAU[k] || [])[3] || '') + ' ' + h(LD[k]), loc: function (r) { return r.loai === k; } };
  }));
  var ten = rows.map(function (r) { return r.nguon; }).filter(function (x, i, a) { return x && a.indexOf(x) === i; }).sort();
  var NG = [{ k: '', nhan: 'Mọi nguồn', loc: function () { return true; } }].concat(ten.map(function (k) { return { k: k, nhan: h(k), loc: function (r) { return r.nguon === k; } }; }));
  if (!rows.some(locTim(LY, dsS.ly).loc)) dsS.ly = '';
  if (locTim(NG, dsS.nguon) === NG[0]) dsS.nguon = '';  /* locTim hiểu cả chọn nhiều a|b và loại trừ !a */
  var ly = locTim(LY, dsS.ly), ng = locTim(NG, dsS.nguon);
  var loc = rows.filter(function (r) { return ly.loc(r) && ng.loc(r) && (!dsS.ngay || dsTuoi(r.ngay, nay) <= dsS.ngay); });
  var html = '<div class="card" style="padding:12px 14px;font-size:13px;line-height:1.6;color:#374151">' +
    (soat ? 'Đơn Kế toán đã xem và ghi lý do không cần xử nữa. Bấm Gỡ dấu nếu đánh nhầm; số tiền hoặc tình trạng đổi thì đơn tự về lại Sót hoá đơn.'
      : 'Máy soát từ <b>đơn đặt</b> và từ <b>tiền đã về</b>, kể từ 01/08/2026: đơn nào qua ngày mà chưa có hoá đơn thì nằm ở đây, đơn nằm lâu nhất lên đầu. Đơn đã giao và bill quầy thì máy tự xuất hoá đơn lúc 21:35 mỗi tối, còn lại chờ người xác nhận.') + '</div>';
  html += locGonThe([{ ten: 'Xem', chon: 1, html: dtChipPhan() }, { ten: 'Lý do', tap: dsS.ly, html: locHang(LY, dsS.ly, 'data-dsly', rows) },
    { ten: 'Nguồn', tap: dsS.nguon, html: locHang(NG, dsS.nguon, 'data-dsng', rows) },
    { ten: 'Khoảng ngày', ngay: 1, html: kmHangChip([[0, 'Từ 01/08/2026'], [14, '14 ngày'], [30, '30 ngày'], [90, '90 ngày']].map(function (x) { return posChipNut('data-dsngay="' + x[0] + '"', x[1], dsS.ngay === x[0]); }).join('')) }]);
  html += locKhoiTong(loc, dsS.ly ? LD[dsS.ly] : '').replace(' hoá đơn</span>', ' đơn</span>');
  html += '<div class="sec">Danh sách đơn · bấm để mở</div><div class="card">';
  if (!rows.length) html += '<div class="emp" style="padding:24px"><div class="e1">' + (soat ? '📭' : '🎉') + '</div><div>' + (soat ? 'Chưa có đơn nào được đánh dấu đã soát.' : 'Không còn đơn nào sót hoá đơn.') + '</div></div>';
  else if (!loc.length) html += '<div class="emp" style="padding:24px"><div class="e1">✅</div><div>Không có đơn nào khớp bộ lọc đang chọn.</div></div>';
  loc.forEach(function (r) {
    var m = DS_MAU[r.loai] || ['#f3f4f6', '#e5e7eb', '#374151', ''], i = rows.indexOf(r), tuoi = dsTuoi(r.ngay, nay);
    html += '<div style="border-bottom:1px solid #f2f4f7"><div class="hub" data-dsmo="' + i + '" style="border-bottom:0"><div class="hub-i" style="background:' + m[0] + '">' + m[3] + '</div>' +
      '<div class="hub-t"><div class="t1">#' + h(r.hien || r.ma) + (r.ten ? ' · ' + h(r.ten) : '') + '</div>' +
      '<div class="t2">' + dtNgayVn(r.ngay) + ' · ' + (tuoi ? 'đã ' + tuoi + ' ngày' : 'hôm nay') + ' · ' + h(r.nguon) + '</div>' +
      '<div style="margin-top:4px"><span style="display:inline-block;background:' + m[0] + ';border:1px solid ' + m[1] + ';color:' + m[2] + ';border-radius:999px;padding:2px 9px;font-size:13px;font-weight:700">' + h(LD[r.loai] || r.loai) + '</span></div>' +
      '<div style="font-size:13px;color:#4b5563;margin-top:4px;line-height:1.5">' + (soat ? 'Đã soát: ' + h(r.ly_do_soat) + (r.nguoi_soat ? ' (' + h(r.nguoi_soat) + ')' : '')
        : (r.thieu ? 'Còn ' + h(r.thieu) + '. ' : '') + (r.may ? 'Máy tự xuất hoá đơn lúc 21:35 tối nay' : h((!r.goi_y && r.may_cho) || r.viec)) + (r.goi_y ? '. Có bill cùng số tiền, cùng số điện thoại: <b>' + h(r.goi_y) + '</b>' : '')) + '</div></div>' +
      '<b style="white-space:nowrap">' + money(r.tien) + ' đ</b></div>' +
      (+d.duoc_soat ? '<div style="padding:0 14px 10px;text-align:right"><button class="btn gh" data-dsdau="' + i + '" style="min-height:44px;font-size:13px;padding:8px 14px;width:auto">' + (soat ? 'Gỡ dấu đã soát' : 'Đánh dấu đã soát') + '</button></div>' : '') + '</div>';
  });
  frame('Đơn còn treo', html + '</div>');
  dtGanPhan();
  var gan = function (o, f) { Array.prototype.forEach.call(document.querySelectorAll('[' + o + ']'), function (el) { el.onclick = function () { f(el.getAttribute(o)); }; }); };
  gan('data-dsly', function (v) { dsS.ly = v; go(scrDonTreo, true); });
  gan('data-dsng', function (v) { dsS.nguon = v; go(scrDonTreo, true); });
  gan('data-dsngay', function (v) { dsS.ngay = +v; go(scrDonTreo, true); });
  gan('data-dsmo', function (v) { dsMoDong(rows[+v]); });
  gan('data-dsdau', function (v) { dsDanhDau(rows[+v], soat); });
}
async function dsDanhDau(r, bo) {
  var ly = '';
  if (bo) { if (!await xacNhan('Đưa đơn #' + (r.hien || r.ma) + ' về lại danh sách Sót hoá đơn?')) return; }
  else {
    ly = await hoiNhap('Vì sao đơn #' + (r.hien || r.ma) + ' không cần xử nữa? Ví dụ: đã xuất hoá đơn số mấy, bill nào.', r.goi_y ? 'Đã có ở bill ' + r.goi_y : '', 'Đánh dấu đã soát');
    if (ly === null || ly === undefined || ly === false) return;
    if (String(ly).trim().length < 5) return toast('Cần ghi rõ lý do, ít nhất 5 chữ.');
  }
  busy(true);
  try { await api('vagabond.soat_tu_don.danh_dau', { khoa: r.khoa, ly_do: String(ly).trim(), bo: bo ? 1 : 0 }); }
  catch (e) { busy(false); return baoTin((e && e.message) || 'Không lưu được'); }
  busy(false);
  toast(bo ? 'Đã gỡ dấu' : 'Đã đánh dấu đã soát');
  go(scrDonTreo, true);
}

async function scrDonTreo() {
  var moDt = DT_MO; DT_MO = null;
  if (moDt) dtPhan = moDt === 'don-sot' ? 'sot' : '';
  if (moDt) dtHomNay = 1;
  frame('Đơn còn treo', '<div class="emp"><div class="e1">⏳</div><div>Đang soát đơn chưa ghi sổ...</div></div>');
  var conMan = vgbManNay(scrDonTreo);
  if (dtPhan) return dsVeSot(conMan);
  var d;
  try { d = await api('vagabond.ban_hang.don_treo', { so_ngay: dtNgay, ca_hom_nay: dtHomNay }); }
  catch (e) { if (!conMan()) return; frame('Đơn còn treo', '<div class="emp"><div class="e1">⚠️</div><div>' + h((e && e.message) || 'Không tải được') + '</div></div>'); return; }
  if (!conMan()) return;
  var rows = d.rows || [];
  var LD = d.ly_do || {};
  var dtDon = moDt && moDt !== 'ca-hom-nay' ? rows.filter(function (r) { return r.name === moDt; })[0] : null;
  if (dtDon) dtMoDon(dtDon.name, dtDon.vgb_quay);
  else if (moDt && moDt !== 'ca-hom-nay') toast('Đơn ' + moDt + ' đã ghi sổ hoặc không còn treo.');
  if (dtDon) return;

  var html = '<div class="card" style="padding:12px 14px;font-size:13px;line-height:1.6;color:#374151">' +
    (dtHomNay ? 'Đơn Sales và bill quầy <b>chưa ghi sổ được</b>, tính cả hôm nay, kèm lý do. '
      : 'Đơn Sales và bill quầy trước hôm nay <b>chưa ghi sổ được</b> nằm ở đây kèm lý do. Muốn xem cả hôm nay, mở bộ lọc Khoảng ngày. ') +
    'Đúng 23:55 máy báo một tin; đơn tặng nhắc riêng người đang giữ việc.</div>';

  /* Bootstrap cua Frappe dat .card{display:flex;flex-direction:column} nen chip
     nhet thang vao .card se xep DOC va gian het be ngang. Luon boc mot lop
     div rieng - xem kmHangChip. */
  var hNgay = kmHangChip(
    [7, 14, 30, 90].map(function (n) {
      return posChipNut('data-dtng="' + n + '"', n + ' ngày', dtNgay === n);
    }).join('') + posChipNut('data-dthn="1"', 'Cả hôm nay', !!dtHomNay));

  var DTL = [{ k: '', nhan: 'Tất cả', loc: function () { return true; } }];
  var dtCoSan = ['san_sang', 'chua_ve_tien', 'chua_thay_tien', 'pt_sai_nguon'];
  dtCoSan.concat(Object.keys(d.dem || {}).filter(function (k) { return dtCoSan.indexOf(k) < 0; }).sort()).forEach(function (k) {
    if (!LD[k]) return;
    var m = DT_MAU[k] || ['', '', '', ''];
    DTL.push({ k: k, nhan: m[3] + ' ' + h(LD[k]), loc: function (r) { return r.ly_do === k; } });
  });
  if (!locTim(DTL, dtLoc) || locTim(DTL, dtLoc).k !== dtLoc) dtLoc = '';
  var f = locTim(DTL, dtLoc);
  html += locGonThe([{ ten: 'Xem', chon: 1, html: dtChipPhan() }, { ten: 'Lý do', tap: dtLoc, html: locHang(DTL, dtLoc, 'data-dtloc', rows) }, { ten: 'Khoảng ngày', ngay: 1, html: hNgay }]);

  var loc = rows.filter(f.loc);
  html += locKhoiTong(loc, dtLoc ? f.nhan : '');

  /* Nut xu ca loat chi hien khi CO don da du dieu kien cua ngay cu. Don
     hom nay khong dua vao: chuoi cuoi ngay toi 23h se lo, khong can keo
     ngay cua chinh no. */
  var sanSangCu = rows.filter(function (r) { return r.ly_do === 'san_sang' && !r.hom_nay; });
  if (sanSangCu.length && dsDuocGhiSo()) {
    var tienCu = sanSangCu.reduce(function (a, r) { return a + Number(r.grand_total || 0); }, 0);
    html += '<div class="sec">Xử cả loạt</div><div class="card" style="padding:12px 14px;font-size:13px;line-height:1.6;color:#374151">' +
      '<b>' + sanSangCu.length + ' đơn của ngày cũ đã đủ điều kiện</b>, tổng ' + money(tienCu) + ' đ.<br>' +
      'Kế toán có thể chọn đổi ngày lập sang hôm nay rồi ghi sổ. Doanh thu sẽ tính vào ngày mới. ' +
      'Ngày bán thật vẫn giữ trong ô ghi chú của từng đơn.' +
      '<div style="margin-top:10px"><button class="btn gh" data-dt="keo" style="width:100%">📥 Kéo ' + sanSangCu.length + ' đơn sang hôm nay và ghi sổ</button></div></div>';
  }

  /* Huy ghi so hang loat: nut nay chi hien khi ngay dang xem CO to da ghi
     so bi keo tu ngay cu sang. Khong bay ra thuong truc - huy hang loat la
     viec hiem, de san mot nut do giua man chi to bam nham. */
  html += '<div class="sec">Công cụ kế toán</div><div class="card" style="padding:12px 14px;font-size:13px;line-height:1.6;color:#374151">' +
    'Hoá đơn đã ghi sổ nhầm thì huỷ ghi sổ ở đây. Máy đảo ngược bút toán, rút lại điểm đã tích, xoá số hoá đơn điện tử bên mình và ẩn tờ đó khỏi danh sách bill của Sales.' +
    '<br><b style="color:#991b1b">Tờ đã ký hoặc cơ quan thuế đã nhận thì máy chặn</b>, những tờ đó phải làm hoá đơn thay thế.' +
    '<div style="margin-top:10px"><button class="btn gh" data-dt="huyloat" style="width:100%">🗑 Huỷ ghi sổ hàng loạt</button></div></div>';

  html += '<div class="sec">Danh sách đơn · bấm để mở đơn</div><div class="card">';
  if (!rows.length) html += '<div class="emp" style="padding:24px"><div class="e1">🎉</div><div>Không còn đơn nào treo trong ' + dtNgay + ' ngày qua.</div></div>';
  else if (!loc.length) html += '<div class="emp" style="padding:24px"><div class="e1">✅</div><div>Không có đơn nào thuộc nhóm <b>' + f.nhan + '</b>.</div></div>';
  loc.forEach(function (r) {
    var m = DT_MAU[r.ly_do] || ['#f3f4f6', '#e5e7eb', '#374151', ''];
    var kh = (r.remarks || '').split(' - ');
    html += '<div class="hub" data-dtsi="' + h(r.name) + '" data-dtq="' + (r.vgb_quay ? 1 : '') + '">' +
      '<div class="hub-i" style="background:' + m[0] + '">' + m[3] + '</div>' +
      '<div class="hub-t"><div class="t1">' +
      (r.custom_nguon && r.custom_nguon !== 'Pancake' ? h(r.custom_nguon) + ' ' : '') +
      '#' + h(r.custom_pancake_display_id || r.name) + (kh[1] ? ' · ' + h(kh[1]) : '') + '</div>' +
      '<div class="t2">' + dtNgayVn(r.posting_date) + ' · ' + h(r.name) +
      (r.vgb_pt_thanh_toan ? ' · ' + h(r.vgb_pt_thanh_toan) : '') + '</div>' +
      '<div style="margin-top:4px"><span style="display:inline-block;background:' + m[0] +
      ';border:1px solid ' + m[1] + ';color:' + m[2] + ';border-radius:999px;padding:2px 9px;font-size:11.5px;font-weight:700">' +
      h((LD[r.ly_do] || r.ly_do)) + '</span>' +
      (r.ly_do === 'chua_ve_tien' ? '<span style="margin-left:7px;font-size:11.5px;color:#854d0e">ngân hàng mới nhận ' + money(r.sepay_nhan) + ' đ</span>' : '') +
      '</div></div>' +
      '<b style="white-space:nowrap">' + money(r.grand_total) + ' đ</b></div>';
  });
  html += '</div>';

  if (!conMan()) return;
  frame('Đơn còn treo', html);
  dtGanPhan();
  Array.prototype.forEach.call(document.querySelectorAll('[data-dtng]'), function (el) {
    el.onclick = function () { dtNgay = +el.getAttribute('data-dtng'); go(scrDonTreo, true); };
  });
  Array.prototype.forEach.call(document.querySelectorAll('[data-dthn]'), function (el) {
    el.onclick = function () { dtHomNay = dtHomNay ? 0 : 1; go(scrDonTreo, true); };
  });
  Array.prototype.forEach.call(document.querySelectorAll('[data-dtloc]'), function (el) {
    el.onclick = function () { dtLoc = el.getAttribute('data-dtloc'); go(scrDonTreo, true); };
  });
  Array.prototype.forEach.call(document.querySelectorAll('[data-dtsi]'), function (el) {
    el.onclick = function () { dtMoDon(el.getAttribute('data-dtsi'), el.getAttribute('data-dtq')); };
  });
  var nk = document.querySelector('[data-dt="keo"]');
  if (nk) nk.onclick = async function () { await dtKeo(); };
  var nh = document.querySelector('[data-dt="huyloat"]');
  if (nh) nh.onclick = async function () { await dtHuyLoat(); };
}

function dtNgayVn(s) {
  var p = String(s || '').split('-');
  return p.length === 3 ? p[2] + '/' + p[1] : String(s || '');
}

/* Huy ghi so hang loat. Ba lop chan truoc khi chay that: xem truoc bat
   buoc, bat go ly do, va hoi lai kem con so. */
async function dtHuyLoat() {
  var ngay = await hoiNhap('Huỷ ghi sổ các hoá đơn ĐÃ GHI SỔ của ngày nào? (YYYY-MM-DD)', today());
  if (!ngay) return;
  var truoc = await hoiNhap(
    'Chỉ lấy tờ được LẬP TRƯỚC ngày nào? Để trống thì lấy hết tờ của ngày trên.\n\n' +
    'Ví dụ gõ 2026-08-05 thì chỉ dính những tờ bị kéo từ ngày cũ sang, không dính tờ sinh trong ngày.',
    '');
  var ts = { ngay: ngay };
  if (truoc && truoc.trim()) ts.tao_truoc = truoc.trim();
  busy(true);
  var xem;
  try { xem = await api('vagabond.chung_tu.xem_truoc_huy_ghi_so', ts); }
  catch (e) { busy(false); return baoTin((e && e.message) || 'Không xem trước được'); }
  busy(false);
  if (!xem || !xem.so_don) return toast('Không có hoá đơn đã ghi sổ nào khớp tiêu chí đó.');
  var mo = (xem.vi_du || []).slice(0, 10).map(function (x) {
    return '#' + (x.ma || x.don) + ' · ' + money(x.tien) + ' đ' + (x.hddt ? ' · HĐĐT ' + x.hddt + ' (' + x.hddt_tt + ')' : '');
  }).join('\n');
  if (!await xacNhan(
    'Sẽ huỷ ghi sổ ' + xem.so_don + ' hoá đơn, tổng ' + money(xem.tong_tien) + ' đ.\n' +
    xem.co_hddt + ' tờ có số hoá đơn điện tử' + (xem.da_ky ? ', trong đó ' + xem.da_ky + ' tờ ĐÃ KÝ hoặc CQT đã nhận nên máy sẽ BỎ QUA' : '') + '.\n\n' +
    mo + (xem.so_don > 10 ? '\n... và ' + (xem.so_don - 10) + ' tờ nữa' : '') +
    '\n\nViệc này KHÔNG LUI LẠI ĐƯỢC. Tiếp tục?')) return;
  var ly = await hoiNhap('Lý do huỷ? (bắt buộc, sau này còn biết vì sao)', '');
  if (!ly || !ly.trim()) return toast('Chưa ghi lý do nên hệ thống chưa huỷ.');
  ts.ly_do = ly.trim();
  busy(true);
  var kq;
  try { kq = await api('vagabond.chung_tu.huy_ghi_so_hang_loat', ts); }
  catch (e) { busy(false); return baoTin((e && e.message) || 'Huỷ lỗi'); }
  busy(false);
  baoTin('Xong: huỷ ' + kq.huy + ' tờ, tổng ' + money(kq.tong_tien) + ' đ.' +
    (kq.bo_qua_da_ky ? '\nBỏ qua ' + kq.bo_qua_da_ky + ' tờ đã ký hoặc CQT đã nhận.' : '') +
    ((kq.loi || []).length ? '\n\n' + kq.loi.slice(0, 8).join('\n') : ''));
  go(scrDonTreo, true);
}

/* Keo don cu sang hom nay roi ghi so. Xem truoc TRUOC, hoi lai, roi moi
   chay that - day la doanh thu vao so, khong lui lai duoc. */
async function dtKeo() {
  var xem;
  busy(true);
  try { xem = await api('vagabond.ban_hang.keo_va_ghi_so', { so_ngay: dtNgay, chay_thu: 1 }); }
  catch (e) { busy(false); return baoTin((e && e.message) || 'Không xem trước được'); }
  busy(false);
  if (!xem || !xem.chon) return toast('Không có đơn nào đủ điều kiện để kéo.');
  var mo = (xem.vi_du || []).slice(0, 8).map(function (x) {
    return '#' + x.ma + ' ngày ' + dtNgayVn(x.ngay_cu) + ' · ' + money(x.tien) + ' đ';
  }).join('\n');
  if (!await xacNhan('Kéo ' + xem.chon + ' đơn sang hôm nay rồi ghi sổ và xuất hoá đơn?\n' +
    'Tổng ' + money(xem.tien) + ' đ.\n\n' + mo + (xem.chon > 8 ? '\n... và ' + (xem.chon - 8) + ' đơn nữa' : '') +
    '\n\nDoanh thu sẽ vào sổ ngày hôm nay. Việc này không lui lại được.')) return;
  busy(true);
  var kq;
  try { kq = await api('vagabond.ban_hang.keo_va_ghi_so', { so_ngay: dtNgay, chay_thu: 0 }); }
  catch (e) { busy(false); return baoTin((e && e.message) || 'Chạy lỗi'); }
  busy(false);
  /* v602: ghi sổ đi lượt chạy nền, mỗi đơn một lượt (như chuỗi 23h), nên
     máy trả số đơn ĐÃ XẾP chứ chưa phải số đã ghi sổ. Nói đúng như vậy. */
  baoTin('Đã kéo ' + kq.keo + ' đơn sang hôm nay và xếp ghi sổ ' + (kq.da_xep || 0) + ' đơn. ' +
    'Máy ghi sổ và xuất hoá đơn từng đơn trong vài phút; mở lại màn này để xem đơn nào còn lại.' +
    ((kq.loi || []).length ? '\n\nCòn lại:\n' + kq.loi.slice(0, 10).join('\n') : ''));
  go(scrDonTreo, true);
}



/* Doi don vi mot dong hoa don mua con nhap.
   Chi doi don vi, khong dong den so luong hay don gia, nen tien tren to
   hoa don khong xe dich. Cai duoc nan lai la so luong quy ve don vi kho. */
async function dcmDoiDonVi(name, idx, dvt, quyDoi) {
  if (!dvt) return;
  var ok = quyDoi
    ? await confirmSheet('Quy dòng ' + idx + ' về ' + dvt,
      'Dòng thành ' + num(parseFloat(quyDoi.sl)) + ' ' + dvt + ' × ' + money(parseFloat(quyDoi.gia)) + ' đ.\n\n' +
      'Lượng quy về kho và thành tiền giữ nguyên, chỉ đổi cách đếm cho khớp phiếu nhập.',
      'Quy đổi', false)
    : await confirmSheet('Đổi đơn vị dòng ' + idx + ' thành ' + dvt,
      'Số lượng và đơn giá giữ nguyên nên thành tiền của hoá đơn không đổi.\n\n' +
      'Cái được sửa là số lượng quy về đơn vị kho, để khớp với phiếu nhập.',
      'Đổi đơn vị', false);
  if (!ok) return;
  busy(true);
  try {
    var kq = await api('vagabond.doi_chieu_mua.sua_don_vi', { name: name, dong: JSON.stringify([String(idx)]), dvt: dvt, quy_doi: quyDoi ? 1 : 0 });
    busy(false);
    /* May tra ve la CHUA GIU DUOC thi phai noi that, dung toast "da doi".
       To dang lech tong voi hoa don dien tu thi nhip luu dung lai ca bang
       dong hang va don vi vua doi bi tra ve nhu cu (04/09/2026). */
    if (kq && kq.khong_giu_duoc) baoTin(kq.loi_nhan || 'Chưa giữ được đơn vị vừa đổi.');
    else toast('Đã đổi đơn vị dòng ' + idx + ' thành ' + dvt + '.', 3200);
    go(function () { return scrDcmXem(name); }, true);
  } catch (e) { busy(false); baoTin((e && e.message) || 'Không đổi được đơn vị'); }
}

/* Khai han don vi cua nha cung cap vao bang quy doi cua mon.

   Doi don vi mot dong hoa don la va cai ngon. Khai don vi cho mon la chua
   cai goc: lan sau nha cung cap van ghi "BAG" thi he doc ra ngay, khong ha
   ngam ve don vi kho he so 1 nua.

   HE SO PHAI DO NGUOI GO. May co de xuat mot con so khi hoa don va phieu
   nhap cung so luong - luc do cai thung cua ho va cai tui cua minh la mot -
   nhung van bat nguoi nhin va xac nhan. Doan sai he so o day la sai so
   luong ton kho gap hang nghin lan, dung cai loi ngay 27/08 da mac. */
async function dcmKhaiDonVi(name, itemCode, dvt, slHd, slPnk, hsPnk, dvtKho) {
  if (!itemCode || !dvt) return;

  /* De xuat he so: hai ben cung so luong thi don vi cua ho bang don vi cua
     minh, nen he so chinh la he so cua dong phieu nhap. Khac so luong thi
     de trong, khong doan. */
  var a = parseFloat(slHd || 0), b = parseFloat(slPnk || 0), hs = parseFloat(hsPnk || 0);
  var deXuat = (a > 0 && b > 0 && Math.abs(a - b) < 0.0001 && hs > 0) ? String(hs) : '';

  var nhan = 'Nhà cung cấp ghi "' + dvt + '", hệ chưa biết đó là bao nhiêu ' +
    (dvtKho || 'đơn vị kho') + '. Gõ vào: 1 ' + dvt + ' bằng bao nhiêu ' + (dvtKho || 'đơn vị kho') + '?' +
    (deXuat ? ' Máy đề xuất ' + deXuat + ' vì hoá đơn và phiếu nhập cùng ghi ' + a + ', vẫn nên nhìn lại.' : '');
  var d = await qtySheet('Khai đơn vị "' + dvt + '" cho món này', nhan,
    deXuat ? parseFloat(deXuat) : 0, dvtKho || '');
  if (!(parseFloat(d) > 0)) return;

  busy(true);
  try {
    var kq = await api('vagabond.doi_chieu_mua.khai_don_vi',
      { item_code: itemCode, dvt: dvt, he_so: parseFloat(d) });
    busy(false);
    baoTin((kq && kq.loi_nhan) || 'Đã khai đơn vị.');
    go(function () { return scrDcmXem(name); }, true);
  } catch (e) { busy(false); baoTin((e && e.message) || 'Không khai được đơn vị'); }
}

/* Gan mot Mon vao dong hoa don chua co ma hang.

   Ten hang cua nha cung cap va ten Mon cua minh gan nhu khong bao gio giong
   nhau: "CHERRY CALADA S10_5K/T" ben ho la "Trai cherry tuoi, Thung 5 kg"
   ben minh. May so chuoi kieu gi cung khong ra, nen phai co nguoi chon.

   Nhung khong bat nguoi go tim trong ba nghin Mon. May xep san nhung Mon
   nam tren phieu nhap chua thanh toan cua chinh nha cung cap do - hang da
   ve kho roi thi gan nhu chac chan la lo hang cua to hoa don nay.

   Bam mot lan la NHO LUON: lan sau nha cung cap gui dung ten hang do, may
   tu nhan. Do moi la cho chua goc, chu sua tay tung dong thi 9.985 dong lam
   den bao gio moi het. */
async function dcmGanMaHang(name, idx, maHien) {
  busy(true);
  var gy;
  try { gy = await api('vagabond.doi_chieu_mua.goi_y_mon', { name: name, dong: idx }); }
  catch (e) { busy(false); return baoTin((e && e.message) || 'Không lấy được gợi ý'); }
  busy(false);

  /* `sheet` doi dung ba khoa: label, value, phu. Va no tra ve CA MUC chu
     khong tra ve rieng value. */
  maHien = String(maHien || '').trim();
  var ds = (gy.goi_y || []).filter(function (x) { return x.item_code !== maHien; })
    .map(function (x) {
      return { value: x.item_code, label: x.item_name, phu: x.vi_sao, tim: x.item_code };
    });
  /* Codex #358 vong 22: dong da mang Mon ke toan tu go thi Mon DO dung dau,
     loi doan cu chi la goi y ben duoi. Bam quen tay vao muc dau tien la giu
     nguyen lua chon cua nguoi, khong quay ve Mon may doan sai. */
  if (maHien) {
    ds.unshift({ value: maHien, label: 'Giữ Món đang có: ' + maHien, tim: maHien,
      phu: 'Món này đang nằm trên dòng, chọn để chốt lại. Gợi ý của máy ở bên dưới.' });
  }
  ds.push({ value: '__TIM__', label: 'Tìm món khác...', phu: 'Gõ tên hoặc mã để tìm trong toàn bộ danh mục' });

  sheet('Hàng "' + (gy.ten_ncc || '') + '" là món nào?', ds, null, function (muc) {
    if (!muc || !muc.value) return;
    if (muc.value === '__TIM__') {
      /* mfgPickItem tra ve thang chuoi ma hang. */
      return mfgPickItem('Tìm món cho "' + (gy.ten_ncc || '') + '"', null, function (ma) {
        dcmGanXong(name, idx, ma);
      });
    }
    dcmGanXong(name, idx, muc.value);
  }, true);
}

/* Cùng cửa sửa với Desk, chọn quy cách rõ thay vì lấy hệ số1 làm dự phòng. */
async function dcmDoiMaTheoNguon(name, idx, itemCode) {
  var du = await api('vagabond.sua_ma_hoa_don.lua_chon', {name:name});
  if (!du.co_nguon) return false;
  var dong = (du.dong || []).find(function(d){return String(d.idx) === String(idx);});
  if (!dong) throw new Error('Dòng đã thay đổi. Tải lại hóa đơn rồi chọn lại.');
  var donVi = await api('vagabond.doi_chieu_mua.don_vi_cua_mon', {item_code:itemCode});
  var ds = (donVi.dvt || []).map(function(d){return {label:d.ten, value:d.ten, phu:'1 '+d.ten+' = '+kl(d.he_so)+' '+donVi.kho};});
  if (donVi.kho && !ds.some(function(d){return d.value === donVi.kho;})) ds.unshift({label:donVi.kho, value:donVi.kho});
  busy(false);
  sheet('Chọn dòng hóa đơn gốc', (du.nguon || []).map(function(d){
    return {value:String(d.vi_tri), label:d.ten, dau:d.dau, phu:kl(d.sl)+' '+(d.dvt || '')+' x '+money(d.gia)+' đ'};
  }), null, function(goc) {
    if (!goc) return;
    sheet('Chọn đúng quy cách của mã mới', ds, null, async function(dvt) {
      if (!dvt) return;
      try {
        if (!await confirmSheet('Sửa mã theo hóa đơn gốc', 'Giữ số lượng và đơn giá của dòng nguồn vừa chọn. Ghi nhớ mã '+itemCode+' và đơn vị '+dvt.value+' cho lần đồng bộ sau.', 'Sửa dòng và ghi nhớ', false)) return;
        busy(true);
        await api('vagabond.sua_ma_hoa_don.sua', {name:name, dong:dong.name, vi_tri:goc.value, dau_nguon:goc.dau, item_code:itemCode, uom:dvt.value, modified:du.modified});
        busy(false);
        toast('Đã sửa mã và giữ giá theo hóa đơn gốc.');
        go(function(){scrDcmXem(name);}, true);
      } catch(e) {busy(false); baoTin((e && e.message) || 'Không sửa được mã theo nguồn');}
    }, true);
  }, true);
  return true;
}

/* Chon mot don vi CO SAN trong danh muc Don vi tinh. Tra ve ten don vi hoac
   null neu nguoi bo. Danh muc do may chu gui kem, man hinh khong tu bia ra
   don vi moi (Codex #358 vong 20). */
function dcmChonDonVi(ds, loiNhan) {
  return new Promise(function (res) {
    if (!ds.length) { baoTin('Danh mục Đơn vị tính chưa có đơn vị nào. Nhờ kế toán thêm đơn vị rồi quay lại.'); res(null); return; }
    var ov = document.createElement('div'); ov.className = 'sh';
    var box = document.createElement('div'); box.className = 'shb';
    box.innerHTML = '<div class="shh"><b>Chọn đơn vị nhà cung cấp ghi</b><div class="x">&times;</div></div>' +
      '<div style="padding:10px 14px 6px;font-size:12.5px;color:#6b7280">' + h(loiNhan) + '</div>' +
      '<div style="padding:0 14px 8px"><input class="nt" id="dcmdvq" placeholder="Gõ để tìm" style="height:46px;padding:0 12px;width:100%"></div>' +
      '<div id="dcmdvds" style="max-height:46vh;overflow:auto;padding:0 14px 14px"></div>';
    ov.appendChild(box); document.body.appendChild(ov);
    var o = box.querySelector('#dcmdvq'), khung = box.querySelector('#dcmdvds');
    function ve() {
      var q = (o.value || '').trim().toLowerCase();
      var loc = ds.filter(function (x) { return vgbKhop(String(x), q); }).slice(0, 60); /* v583: tim theo tung tu, bo dau, bo dau cau (vgbKhop). */
      khung.innerHTML = loc.length
        ? loc.map(function (x) { return '<button class="btn gh" data-dv="' + h(x) + '" style="margin-top:8px;width:100%">' + h(x) + '</button>'; }).join('')
        : '<div style="font-size:13px;color:#8a8f9c;padding:8px 0">Không có đơn vị nào khớp. Nhờ kế toán thêm vào danh mục Đơn vị tính.</div>';
    }
    o.oninput = ve; ve();
    ov.onclick = function (e) {
      var t = e.target;
      if (t === ov || (t.className === 'x')) { ov.remove(); res(null); return; }
      var dv = t.getAttribute && t.getAttribute('data-dv');
      if (dv) { ov.remove(); res(dv); }
    };
    setTimeout(function () { try { o.focus(); } catch (e) { } }, 150);
  });
}

async function dcmGanXong(name, idx, itemCode, doi, heSo, dvtKhai) {
  if (!itemCode) return;
  busy(true);
  try {
    /* F5 (rà soát #333): chỉ dòng ĐÃ có mã mà đổi sang mã khác (`doi`) mới đi
       cửa sửa theo nguồn, vì cửa đó ghi đè lượng và giá theo bản gốc. Gắn mã
       lần đầu vẫn đi gan_ma_hang như cũ, không đụng lượng và giá. */
    if (doi && await dcmDoiMaTheoNguon(name, idx, itemCode)) return;
    /* `doi` = dong da co ma nhung sai, doi sang ma tren phieu nhap. May chu
       tu choi neu dong da noi phieu, va ghi ro trong to la ai doi ma nao. */
    var ts = { name: name, dong: idx, item_code: itemCode, nho: 1, doi: doi ? 1 : 0 };
    if (heSo) { ts.he_so = heSo; ts.he_so_cho = itemCode; }
    if (dvtKhai) ts.dvt_khai = dvtKhai;
    var kq = await api('vagabond.doi_chieu_mua.gan_ma_hang', ts);
    busy(false);
    /* #358 (anh Viet 22/09/2026): mon chua khai don vi nha cung cap ghi thi
       may chu KHONG gan tam he so 1 nua ma hoi. Nguoi go he so, may ghi
       luon vao bang quy doi cua Mon roi gan; lan sau may tu hieu. */
    /* #358 vong 8 (Codex): hoa don goc khong ghi don vi ma Mon la hang ton
       kho thi khong gan thang duoc. Mo ngay cua "sua theo hoa don goc" o
       day, khong bat nguoi dung di tim nut khac ben Desk. */
    if (kq && kq.can_nguon) {
      if (!await confirmSheet('Cần chọn quy cách theo hoá đơn gốc', kq.loi_nhan, 'Chọn dòng gốc')) return;
      busy(true);
      if (await dcmDoiMaTheoNguon(name, idx, itemCode)) return;
      busy(false);
      return baoTin('Tờ này không còn liên kết hoá đơn gốc. Khai quy cách trong Món rồi dựng lại tờ.');
    }
    /* #358 vong 19 (Codex): to TRA HANG khong di duoc cua "sua theo hoa don
       goc" (lua_chon tra co_nguon sai), nen may chu hoi thang o day: nguoi go
       don vi nha cung cap ghi tren to giay va he so. Khong to nao con ket. */
    if (kq && kq.can_dvt) {
      /* Codex #358 vong 20: CHON trong danh muc Don vi tinh, khong go tu do.
         Go nham mot chu la danh muc dung chung ca he mang mot don vi rac. */
      var dv = await dcmChonDonVi(kq.dvt_ds || [], kq.loi_nhan || '');
      dv = String(dv || '').trim();
      if (!dv) return;
      var hsd = await qtySheet('1 ' + dv + ' bằng bao nhiêu ' + (kq.dvt_kho || '') + '?',
        kq.loi_nhan || '', 0, kq.dvt_kho || '');
      if (!(parseFloat(hsd) > 0)) return;
      return dcmGanXong(name, idx, itemCode, doi, parseFloat(hsd), dv);
    }
    if (kq && kq.can_he_so) {
      var hs = await qtySheet('Khai đơn vị "' + kq.dvt_ncc + '" cho món ' + itemCode,
        'Nhà cung cấp ghi "' + kq.dvt_ncc + '". 1 ' + kq.dvt_ncc + ' bằng bao nhiêu ' + kq.dvt_kho +
        '? Số này được ghi vào món, lần sau hoá đơn ghi "' + kq.dvt_ncc + '" là máy tự hiểu.',
        Number(kq.de_xuat) || 0, kq.dvt_kho || '');
      if (!(parseFloat(hs) > 0)) return;
      return dcmGanXong(name, idx, itemCode, doi, parseFloat(hs));
    }
    baoTin((kq && kq.loi_nhan) || 'Đã gắn mã hàng.');
    go(function () { return scrDcmXem(name); }, true);
  } catch (e) { busy(false); baoTin((e && e.message) || 'Không gắn được mã hàng'); }
}

/* Dung lai dong hang cua mot hoa don NHAP theo ban hoa don dien tu goc.
   Chi dung lai bang dong hang; nha cung cap, ngay, so hoa don, dong thue
   deu giu nguyen vi chung von lay tu hoa don dien tu ma ra. */
function dcmGanDungLai(name) {
  dcmGanMoThay();
  var n = document.getElementById('dcmDungLai');
  if (!n) return;
  n.onclick = async function () {
    var ok = await confirmSheet('Dựng lại theo hoá đơn điện tử',
      'Toàn bộ dòng hàng của phiếu này sẽ được dựng lại đúng như bản hoá đơn ' +
      'nhà cung cấp đã gửi cơ quan thuế.\n\nSố lượng và đơn giá sửa tay sẽ về lại số gốc. ' +
      'Mã hàng đã gắn trên từng dòng thì vẫn giữ.',
      'Dựng lại', true);
    if (!ok) return;
    busy(true);
    try {
      var kq = await api('vagabond.dung_lai_hddt.dung_lai', { name: name });
      busy(false);
      toast((kq && kq.loi_nhan) || 'Đã dựng lại.', 4500);
      go(function () { return scrDcmXem(name); }, true);
    } catch (e) { busy(false); baoTin((e && e.message) || 'Không dựng lại được'); }
  };
}
