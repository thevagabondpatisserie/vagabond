/* ---------- Cong no phai thu (anh Viet 11/08/2026) ----------

Khach si nhu Ravie va khach VIP gom nhieu hoa don tra mot lan. Man nay lam
hai viec: xem ai dang no bao nhieu va bao lau, va gom hoa don thanh mot
PHIEU DOI NO co ma QR rieng de khach chuyen mot phat.

Co y de hai tab tach han: "Khach đang nợ" la viec di doi, "Phiếu đã gửi"
la viec doi soat. Tron chung vao mot danh sach la ke toan roi ngay. */
var cnTab = 'no', cnChon = {}, cnKhachMo = '';
/* v575 (Loan Anh 05/10/2026): gom hoá đơn của NHIỀU pháp nhân vào một phiếu,
   ví dụ Công ty TNHH Oshima's 3 bill và anh Vũ Oshima 10 bill. Dấu tick vẫn
   giữ theo từng khách trong cnChon; cnChonMeta nhớ tên khách và số tiền từng
   hoá đơn lúc tick, để thanh gom chung đếm đúng cả khi ô tìm đang ẩn bớt
   khách đã tick. */
var cnChonMeta = {};
function cnNhoMeta(k) {
  if (!k) return;
  var m = cnChonMeta[k.khach] = cnChonMeta[k.khach] || { ten: k.ten, tien: {} };
  m.ten = k.ten || m.ten;
  (k.hd || []).forEach(function (d) { m.tien[d.name] = d.tien; });
}
/* Các khách đang có hoá đơn được tick, theo thứ tự tick: [{khach, ten, hd, tien}]. */
function cnDangTick() {
  var ra = [];
  Object.keys(cnChon).forEach(function (kh) {
    var c = cnChon[kh] || {}, m = cnChonMeta[kh] || { ten: kh, tien: {} };
    var hd = Object.keys(c).filter(function (x) { return c[x]; });
    if (!hd.length) return;
    ra.push({ khach: kh, ten: m.ten || kh, hd: hd,
      tien: hd.reduce(function (t, x) { return t + (m.tien[x] || 0); }, 0) });
  });
  return ra;
}
/* v534 (issue #380): tab "Tiền đã về". Tiền khách chuyển đã về tài khoản, máy
   đã lập phiếu thu nhưng phiếu còn nháp vì thiếu uỷ nhiệm chi khách gửi (anh
   Việt chốt 28/09/2026: có tệp đó mới ghi sổ). Chỉ phiếu đã khớp giao dịch
   ngân hàng thật mới vào tab này; phiếu chưa khớp vẫn tính là nợ. */
var cnNguon = 'cong_no', cnKy = '', cnTu = '', cnDen = '', cnTimNo = '', cnTimVe = '';
/* v1377 (kế toán xin, anh Việt chọn 01/01/2027): cách xem thứ hai của tab Đang
   nợ. 'nguoi' là theo người đặt cho Sales gom phiếu; 'cong_ty' là theo mã số
   thuế trên hoá đơn cho kế toán, khách lẻ một dòng. Chỉ xem, không đổi sổ. */
var cnXem = 'nguoi', cnCtyMo = null, cnCtKy = '', cnCtTu = '', cnCtDen = '';
function cnLocNo() {
  return cnXem === 'cong_ty' ? { tim: cnTimNo, xem: 'cong_ty', ky: cnCtKy, tu: cnCtTu, den: cnCtDen } : { tim: cnTimNo };
}
function cnLocVe() { return { nguon: cnNguon, ky: cnKy, tu: cnTu, den: cnDen, tim: cnTimVe }; }

async function scrCongNo() {
  if (qvChan('CN')) return;
  var suaCn = coQuyenCongNo();
  frame('Công nợ phải thu', '<div class="emp"><div class="e1">⏳</div><div>Đang cộng sổ công nợ...</div></div>');
  var conMan = vgbManNay(scrCongNo);
  var kq, kp, kv = null;
  try {
    kq = await api('vagabond.cong_no.ds_khach_no', cnTab === 'no' ? cnLocNo() : { tim: cnTimNo });
    kp = await api('vagabond.cong_no.ds_phieu', {});
    /* Codex #382 vòng 6: chip "Tiền đã về" và danh sách tab đó đọc CHUNG
       một lần gọi, cùng bộ lọc đang chọn, nên số trên chip luôn là số phiếu
       tab hiện. Ở tab khác mà tải hỏng thì chip chỉ bỏ số, màn vẫn mở. */
    if (cnTab === 've') kv = await api('vagabond.cong_no.ds_tien_da_ve', cnLocVe());
    else {
      try { kv = await api('vagabond.cong_no.ds_tien_da_ve', cnLocVe()); } catch (e2) { kv = null; }
    }
  } catch (e) {
    if (!conMan()) return;
    if (qvLoi(e, 'CN')) return;
    frame('Công nợ phải thu', '<div class="emp"><div class="e1">⚠️</div><div>' + h((e && e.message) || 'Không tải được') + '</div></div>');
    return;
  }
  if (!conMan()) return;
  var khach = (kq && kq.khach) || [], phieu = (kp && kp.phieu) || [];
  var choThu = phieu.filter(function (p) { return p.trang_thai === 'Cho thu' || p.trang_thai === 'Thu thieu'; });
  var tienChoThu = choThu.reduce(function (t, p) { return t + (p.con_thieu || 0); }, 0);

  var cg = kq.cho_ghi_so || { so_hd: 0, tien: 0 };
  var soKhach = kq.so_khach_tat_ca != null ? kq.so_khach_tat_ca : khach.length;
  var o3 = function (nhan, tien, mau, phu, vien) {
    return '<div style="flex:1;min-width:0' + (vien ? ';border-left:1px solid #eef0f4;padding-left:10px' : '') + '">' +
      '<div style="font-size:11.5px;color:#98a2b3;line-height:1.3;min-height:2.6em">' + nhan + '</div>' +
      /* v1377: số trăm triệu ở máy 390 px từng đè sang cột bên. */
      '<div style="font-size:clamp(13px,3.5vw,17px);letter-spacing:-.02em;font-weight:800;color:' + mau + ';white-space:nowrap">' + money(tien || 0) + ' đ</div>' +
      '<div style="font-size:12px;color:#98a2b3">' + phu + '</div></div>';
  };
  var html = '<div class="card" style="padding:12px 14px">' +
    '<div style="display:flex;gap:10px">' +
    o3('CÒN PHẢI ĐÒI', kq.tong, '#b45309', soKhach + ' khách', false) +
    o3('TIỀN ĐÃ VỀ, CHỜ GHI SỔ', cg.tien, '#15803d', cg.so_hd + ' hoá đơn', true) +
    o3('ĐÃ GỬI, CHỜ TIỀN', tienChoThu, '#0b7c93', choThu.length + ' phiếu', true) + '</div>' +
    /* Codex #381 F4: khoản tiền đã về vẫn là nợ trên sổ cái cho tới khi
       phiếu thu vào sổ. Nói thẳng một dòng, không để con số tự biến mất. */
    (cg.tien ? '<div style="font-size:12px;color:#667085;margin-top:8px;line-height:1.5">Sổ cái vẫn tính nợ khoản tiền đã về cho tới khi phiếu thu được ghi sổ.</div>' : '') +
    '</div>';

  html += '<div class="card" style="padding:10px 12px">' + kmHangChip(
    posChipNut('data-cntab="no"', '📒 Đang nợ ' + soKhach, cnTab === 'no') +
    posChipNut('data-cntab="ve"', '💰 Tiền đã về' + (kv ? ' ' + (kv.tong_dong || 0) : ''), cnTab === 've', false, '#15803d') +
    posChipNut('data-cntab="phieu"', '📤 Phiếu đã gửi ' + phieu.length, cnTab === 'phieu')) +
    (cnTab === 'no' ? '<div style="border-top:1px solid #eef0f4;margin-top:9px;padding-top:9px">' + kmHangChip(
      posChipNut('data-cnxemtheo="nguoi"', 'Theo người đặt', cnXem === 'nguoi', false, '#4338ca') +
      posChipNut('data-cnxemtheo="cong_ty"', 'Theo công ty', cnXem === 'cong_ty', false, '#4338ca')) + '</div>' : '') + '</div>';
  var cc = null;

  if (cnTab === 'no' && cnXem === 'cong_ty') {
    var ct = kq.cong_ty || { ds: [] };
    cc = { ma: 'cnct', ky: { chon: cnCtKy, tu: cnCtTu, den: cnCtDen },
      tim: { gt: cnTimNo, goiY: 'Tìm công ty, MST, tên, số hoá đơn' },
      xuat: { man: 'cong_no', so: ct.so_hd || 0, loc: cnLocNo } };
    html += dsCongCu(cc) + cnCongTyDs(ct);
  } else if (cnTab === 'no') {
    cc = { ma: 'cnno', tim: { gt: cnTimNo, goiY: 'Tìm tên khách hoặc số hoá đơn' },
      xuat: { man: 'cong_no', so: khach.reduce(function (t, k) { return t + (k.so_hd || 0); }, 0), loc: function () { return { tim: cnTimNo }; } } };
    html += dsCongCu(cc);
    var dt = cnDangTick();
    if (suaCn && dt.length > 1) {
      var dtSo = dt.reduce(function (t, x) { return t + x.hd.length; }, 0);
      var dtTien = dt.reduce(function (t, x) { return t + x.tien; }, 0);
      html += '<div class="card" data-cngomchungthe="1" style="padding:12px 14px;border:2px solid #4FDCF2">' +
        '<b style="font-size:15px">Đang tick ' + dtSo + ' hoá đơn của ' + dt.length + ' khách · ' + money(dtTien) + ' đ</b>' +
        dt.map(function (x) {
          return '<div style="font-size:13px;color:#475467;margin-top:4px">' + h(x.ten) + ': ' + x.hd.length + ' hoá đơn · ' + money(x.tien) + ' đ</div>';
        }).join('') +
        '<button class="btn" data-cngomchung="1" style="margin-top:10px">📤 Gom chung ' + dt.length + ' khách thành một phiếu đề nghị thanh toán</button>' +
        '<div style="display:flex;gap:7px;flex-wrap:wrap;margin-top:8px">' + posChipNut('data-cnbohet="1"', 'Bỏ chọn hết', false, 1) + '</div></div>';
    }
    /* Codex #382 vòng 9: thẻ trên đầu giữ tổng nợ thật của mọi khách; khi
       đang tìm thì phần đang hiện có dòng tổng riêng, số do máy chủ cộng. */
    if (kq.dang_loc && khach.length) {
      html += '<div data-cntongloc="1" class="sec">Khớp ô tìm: ' + khach.length + ' khách · ' + money(kq.tong_loc || 0) + ' đ</div>';
    }
    if (!khach.length) {
      html += '<div class="card"><div class="emp" style="padding:26px"><div class="e1">' + (cnTimNo ? '🔎' : '🎉') + '</div><div>' +
        (cnTimNo ? 'Không có khách nào khớp ô tìm.' : 'Không còn khoản công nợ nào chưa gom. Sạch sổ.') + '</div></div></div>';
    }
    khach.forEach(function (k) {
      var mo = cnKhachMo === k.khach;
      var chon = cnChon[k.khach] || {};
      var soChon = Object.keys(chon).filter(function (x) { return chon[x]; }).length;
      var tienChon = (k.hd || []).filter(function (d) { return chon[d.name]; }).reduce(function (t, d) { return t + d.tien; }, 0);
      /* Mau canh bao theo tuoi no: qua 30 ngay la do, 15 ngay la cam. */
      var mau = k.so_ngay >= 30 ? '#b91c1c' : (k.so_ngay >= 15 ? '#c2410c' : '#0f766e');
      html += '<div class="card" style="margin-bottom:10px;padding:0;overflow:hidden">' +
        '<div data-cnmo="' + h(k.khach) + '" style="padding:13px 14px;cursor:pointer;display:flex;align-items:center;gap:10px">' +
        '<div style="flex:1;min-width:0"><b style="font-size:15.5px">' + h(k.ten) + '</b>' +
        '<div style="font-size:12.5px;color:' + mau + ';font-weight:700;margin-top:2px">' +
        k.so_hd + ' hoá đơn · nợ lâu nhất ' + k.so_ngay + ' ngày</div>' +
        (soChon ? '<div data-cndatick="' + h(k.khach) + '" style="font-size:12.5px;color:#0d9488;font-weight:700;margin-top:2px">✓ đã tick ' + soChon + ' hoá đơn</div>' : '') +
        '</div>' +
        '<b style="font-size:16px;white-space:nowrap">' + money(k.tien) + ' đ</b>' +
        '<span style="color:#c3c8d4;font-size:20px">' + (mo ? '▾' : '▸') + '</span></div>';
      if (mo) {
        html += '<div style="border-top:1px solid #f0f2f6;padding:4px 14px 12px">';
        (k.hd || []).forEach(function (d) {
          var on = !!chon[d.name];
          html += '<div ' + (suaCn ? 'data-cnhd="' + h(k.khach) + '|' + h(d.name) + '"' : '') + ' style="display:flex;align-items:center;gap:10px;padding:9px 0;border-bottom:1px solid #f6f7f9;cursor:pointer">' +
            '<span style="width:22px;height:22px;flex:none;border-radius:6px;border:2px solid ' + (on ? '#0d9488;background:#0d9488' : '#d7dce5') + ';color:#fff;display:flex;align-items:center;justify-content:center;font-size:14px;font-weight:900">' + (on ? '✓' : '') + '</span>' +
            '<div style="flex:1;min-width:0"><div style="font-size:13.5px">' + h(d.name) + '</div>' +
            '<div style="font-size:12px;color:#98a2b3">' + posNgayVn(d.ngay) + (d.nguon ? ' · ' + h(d.nguon) : '') + (d.quay ? ' · ' + h(d.quay) : '') + '</div>' +
            /* Tra mot phan thi phai thay ngay, khong bat ai tru tay: con so
               ben phai la SO CON PHAI DOI, khong phai tong to. */
            (d.da_thu > 0 ? '<div style="font-size:12px;color:#15803d">đã thu ' + money(d.da_thu) + ' đ trên tổng ' + money(d.tong_don) + ' đ</div>' : '') +
            /* v534 vòng 8 (Codex #382): tiền đã về tài khoản mà phiếu thu còn
               chờ UNC khách gửi thì đã trừ khỏi số bên phải; nói rõ ra. */
            (d.da_ve > 0 ? '<div data-cndave="1" style="font-size:12px;color:#0b7c93">' + money(d.da_ve) + ' đ đã về tài khoản, chờ ghi sổ</div>' : '') +
            /* v541 (anh Việt 29/09/2026): tiền đã về mà nội dung chuyển khoản
               không mang mã đơn thì máy không tự lập phiếu thu, hoá đơn kẹt ở
               Đang nợ. Nút này cho người chọn đúng giao dịch ngân hàng. */
            (suaCn ? '<button class="btn gh" data-cnnhan="' + h(d.name) + '" style="width:auto;margin:6px 0 0;min-height:44px;padding:0 14px;font-size:13.5px">💰 Khách đã chuyển tiền</button>' : '') +
            '</div>' +
            '<b style="white-space:nowrap">' + money(d.tien) + ' đ</b></div>';
        });
        if (suaCn) html += '<div style="display:flex;gap:7px;flex-wrap:wrap;margin-top:10px">' +
          posChipNut('data-cnall="' + h(k.khach) + '"', 'Chọn hết', false) +
          posChipNut('data-cnnone="' + h(k.khach) + '"', 'Bỏ chọn', false, 1) + '</div>';
        if (suaCn) html += '<button class="btn" data-cngom="' + h(k.khach) + '" style="margin-top:12px"' + (soChon ? '' : ' disabled') + '>' +
          (soChon ? '📤 Gom ' + soChon + ' hoá đơn · ' + money(tienChon) + ' đ thành phiếu đề nghị thanh toán' : 'Tick hoá đơn cần thu ở trên') + '</button>';
        if (suaCn && soChon && dt.length > 1) {
          html += '<div style="font-size:12.5px;color:#667085;margin-top:6px;line-height:1.5">Nút này chỉ gom hoá đơn của khách này. Muốn gom chung với khách khác thì bấm nút Gom chung ở đầu danh sách.</div>';
        }
        html += '</div>';
      }
      html += '</div>';
    });
  } else if (cnTab === 've') {
    cc = cnCongCuVe(kv);
    html += dsCongCu(cc);
    html += cnVeDs(kv);
  } else {
    var CPL = [
      { k: '', nhan: 'Tất cả', loc: function () { return true; } },
      { k: 'Cho thu', nhan: '⏳ Chờ tiền', loc: function (p) { return p.trang_thai === 'Cho thu'; } },
      { k: 'Thu thieu', nhan: '⚠ Thu thiếu', loc: function (p) { return p.trang_thai === 'Thu thieu'; } },
      { k: 'Da thu du', nhan: '✅ Đã thu đủ', loc: function (p) { return p.trang_thai === 'Da thu du'; } },
      { k: 'het_han', nhan: '⌛ QR hết hạn', loc: function (p) { return p.het_han && p.trang_thai !== 'Da thu du'; } },
      { k: 'Huy', nhan: '🚫 Đã huỷ', loc: function (p) { return p.trang_thai === 'Huy'; } }
    ];
    var fp = locTim(CPL, cnLocPhieu); cnLocPhieu = fp.k;
    html += locGonThe([{ ten: 'Trạng thái', tap: cnLocPhieu, html: locHang(CPL, cnLocPhieu, 'data-cnlp', phieu) }]);
    var dsP = phieu.filter(fp.loc);
    if (!dsP.length) html += '<div class="card"><div class="emp" style="padding:26px"><div class="e1">📭</div><div>Chưa có phiếu nào thuộc nhóm này.</div></div></div>';
    dsP.forEach(function (p) {
      var mau = p.trang_thai === 'Da thu du' ? '#15803d' : (p.trang_thai === 'Huy' ? '#98a2b3' : (p.het_han ? '#b91c1c' : '#b45309'));
      var nhan = p.trang_thai === 'Da thu du' ? '✅ Đã thu đủ' : (p.trang_thai === 'Huy' ? '🚫 Đã huỷ' : (p.trang_thai === 'Thu thieu' ? '⚠ Thu thiếu' : '⏳ Chờ tiền'));
      html += '<div class="card" data-cnxem="' + h(p.name) + '" style="margin-bottom:10px;padding:13px 14px;cursor:pointer">' +
        '<div style="display:flex;align-items:center;gap:10px;pointer-events:none">' +
        '<div style="flex:1;min-width:0"><b style="font-size:15px">' + h(p.ten_khach || p.khach) + '</b>' +
        '<div style="font-size:12.5px;color:#98a2b3;margin-top:2px">' + h(p.ma_phieu) + ' · ' + p.so_hd + ' hoá đơn' +
        (p.so_khach > 1 ? ' của ' + p.so_khach + ' khách' : '') + ' · tạo ' + posNgayVn(p.ngay_tao) + '</div>' +
        '<div style="font-size:12.5px;color:' + mau + ';font-weight:700;margin-top:3px">' + nhan +
        (p.het_han && p.trang_thai !== 'Da thu du' ? ' · QR hết hạn ' + posNgayVn(p.han_qr) : '') +
        (p.sepay ? ' · SePay đã nhận ' + money(p.sepay) + ' đ' : '') + '</div>' +
        /* v571: phieu da thu du ma hoa don chua co phieu thu thi khach van o
           tab Dang no. Noi thang ra de nguoi ta vao khop lai. */
        (p.thieu_phieu_thu ? '<div style="font-size:12.5px;color:#b45309;font-weight:700;margin-top:3px">⚠ ' + p.thieu_phieu_thu + ' hoá đơn chưa có phiếu thu, khách vẫn ở Đang nợ</div>' : '') +
        '</div>' +
        '<div style="text-align:right"><b style="font-size:16px">' + money(p.tong_tien) + ' đ</b>' +
        (p.con_thieu && p.trang_thai !== 'Huy' ? '<div style="font-size:12px;color:#b91c1c">còn ' + money(p.con_thieu) + ' đ</div>' : '') + '</div>' +
        '<span style="color:#c3c8d4;font-size:20px">›</span></div></div>';
    });
  }

  if (!conMan()) return;
  var b = frame('Công nợ phải thu', html);
  if (cc) dsCongCuNoi(b, cc, function (ho, k) {
    if (cnTab === 'no') {
      if (ho === 'tim') cnTimNo = k;
      else if (ho === 'ky') { cnCtKy = k; if (k !== 'tuy_chon') { cnCtTu = ''; cnCtDen = ''; } }
      else if (ho === 'tu') cnCtTu = k;
      else if (ho === 'den') cnCtDen = k;
    }
    else {
      if (ho === 'nguon') cnNguon = k;
      else if (ho === 'ky') { cnKy = k; if (k !== 'tuy_chon') { cnTu = ''; cnDen = ''; } }
      else if (ho === 'tu') cnTu = k;
      else if (ho === 'den') cnDen = k;
      else if (ho === 'tim') cnTimVe = k;
    }
    go(scrCongNo, true);
  });
  b.onclick = async function (e) {
    var t = e.target.closest('[data-cnunc]');
    if (t) return cnMoUnc(t.getAttribute('data-cnunc'), kv);
    t = e.target.closest('[data-cngs]');
    if (t) return cnGhiSo(t.getAttribute('data-cngs'), null);
    t = e.target.closest('[data-cntab]');
    if (t) { cnTab = t.getAttribute('data-cntab'); return go(scrCongNo, true); }
    t = e.target.closest('[data-cnxemtheo]');
    if (t) { cnXem = t.getAttribute('data-cnxemtheo'); return go(scrCongNo, true); }
    t = e.target.closest('[data-cnctmo]');
    if (t) { var cm = t.getAttribute('data-cnctmo'); cnCtyMo = cnCtyMo === cm ? null : cm; return go(scrCongNo, true); }
    t = e.target.closest('[data-cnlp]');
    if (t) { cnLocPhieu = t.getAttribute('data-cnlp'); return go(scrCongNo, true); }
    t = e.target.closest('[data-cnmo]');
    if (t) { var m = t.getAttribute('data-cnmo'); cnKhachMo = cnKhachMo === m ? '' : m; return go(scrCongNo, true); }
    t = e.target.closest('[data-cnnhan]');
    if (t) return cnNhanTien(t.getAttribute('data-cnnhan'), kv);
    t = e.target.closest('[data-cnhd]');
    if (t) {
      var v = t.getAttribute('data-cnhd').split('|');
      cnNhoMeta(khach.filter(function (x) { return x.khach === v[0]; })[0]);
      cnChon[v[0]] = cnChon[v[0]] || {};
      cnChon[v[0]][v[1]] = !cnChon[v[0]][v[1]];
      return go(scrCongNo, true);
    }
    t = e.target.closest('[data-cnall]');
    if (t) {
      var ka = t.getAttribute('data-cnall');
      var kk = khach.filter(function (x) { return x.khach === ka; })[0] || { hd: [] };
      cnChon[ka] = {};
      cnNhoMeta(kk.khach ? kk : null);
      (kk.hd || []).forEach(function (d) { cnChon[ka][d.name] = true; });
      return go(scrCongNo, true);
    }
    t = e.target.closest('[data-cnnone]');
    if (t) { cnChon[t.getAttribute('data-cnnone')] = {}; return go(scrCongNo, true); }
    t = e.target.closest('[data-cnxem]');
    if (t) return go(function () { return scrCnPhieu(t.getAttribute('data-cnxem')); });
    t = e.target.closest('[data-cnbohet]');
    if (t) { cnChon = {}; return go(scrCongNo, true); }
    t = e.target.closest('[data-cngomchung]');
    if (t) return cnGomChung();
    t = e.target.closest('[data-cngom]');
    if (t) {
      var kg = t.getAttribute('data-cngom');
      var ds = Object.keys(cnChon[kg] || {}).filter(function (x) { return cnChon[kg][x]; });
      if (!ds.length) return;
      var kx = khach.filter(function (x) { return x.khach === kg; })[0] || {};
      var tien = (kx.hd || []).filter(function (d) { return ds.indexOf(d.name) >= 0; }).reduce(function (s2, d) { return s2 + d.tien; }, 0);
      var ok = await confirmSheet('Gom ' + ds.length + ' hoá đơn · ' + money(tien) + ' đ',
        (kx.ten || kg) + '\nMáy sinh một phiếu đề nghị thanh toán công nợ kèm mã QR MB Bank sống 7 ngày. Khách chuyển một lần, SePay tự khớp và tự xoá nợ.',
        'Tạo phiếu yêu cầu thanh toán công nợ');
      if (!ok) return;
      busy(true);
      try {
        var r = await api('vagabond.cong_no.tao_phieu', { khach: kg, hoa_don: JSON.stringify(ds) });
        busy(false);
        cnChon[kg] = {};
        toast('Đã tạo phiếu ' + r.ma_phieu);
        return go(function () { return scrCnPhieu(r.name); });
      } catch (er) { busy(false); toast((er && er.message) || 'Không tạo được phiếu', 5000); }
    }
  };
}
var cnLocPhieu = '';

/* v575: gom chung nhiều pháp nhân thành một phiếu. Hỏi trước phiếu đứng tên
   khách nào (ô Kính gửi trên phiếu, người nhận thư báo), mặc định gợi ý khách
   có nhiều tiền nhất. Tiền về thì máy vẫn lập phiếu thu cho từng hoá đơn đúng
   khách của hoá đơn đó, nên sổ công nợ từng pháp nhân không bị lẫn. */
function cnChonDungTen(dt) {
  /* Đóng hộp mà không chọn thì lời hứa không bao giờ xong, tức là không
     lập phiếu gì: đúng nghĩa huỷ, không phải nghe thêm sự kiện đóng hộp. */
  return new Promise(function (ok) {
    var ds = dt.slice().sort(function (a, b) { return b.tien - a.tien; });
    sheet('Phiếu đứng tên khách nào?', ds.map(function (x) {
      return { value: x.khach, label: x.ten, phu: x.hd.length + ' hoá đơn · ' + money(x.tien) + ' đ' };
    /* Codex #443: nhiều pháp nhân thì danh sách dài, phải có ô tìm. */
    }), ds[0].khach, function (it) { ok(it.value); }, true);
  });
}
async function cnGomChung() {
  var dt = cnDangTick();
  if (dt.length < 2) return;
  var dung = await cnChonDungTen(dt);
  if (!dung) return;
  var ds = [], tien = 0, ten = '';
  dt.forEach(function (x) { ds = ds.concat(x.hd); tien += x.tien; if (x.khach === dung) ten = x.ten; });
  var ok = await confirmSheet('Gom ' + ds.length + ' hoá đơn của ' + dt.length + ' khách · ' + money(tien) + ' đ',
    'Phiếu đứng tên: ' + ten + '\n' +
    /* Codex #443: chỉ kể 3 khách, còn lại ghi số. Danh sách dài đẩy nút
       Tạo phiếu ra khỏi màn điện thoại. */
    dt.slice(0, 3).map(function (x) { return '• ' + x.ten + ': ' + x.hd.length + ' hoá đơn · ' + money(x.tien) + ' đ'; }).join('\n') +
    (dt.length > 3 ? '\n• và ' + (dt.length - 3) + ' khách nữa' : '') +
    '\nMáy sinh một phiếu đề nghị thanh toán kèm mã QR sống 7 ngày. Tiền về thì phiếu thu lập cho từng hoá đơn, đúng khách của hoá đơn đó.',
    'Tạo phiếu gom chung');
  if (!ok) return;
  busy(true);
  try {
    var r = await api('vagabond.cong_no.tao_phieu', { khach: dung, hoa_don: JSON.stringify(ds), nhieu_khach: 1 });
    busy(false);
    cnChon = {};
    toast('Đã tạo phiếu ' + r.ma_phieu);
    return go(function () { return scrCnPhieu(r.name); });
  } catch (er) { busy(false); toast((er && er.message) || 'Không tạo được phiếu', 5000); }
}

/* v1377: danh sách theo mã số thuế. Kế toán xem cả tờ đã nằm trong phiếu đề
   nghị thanh toán, vì khách vẫn đang nợ; tờ nào đã gom thì ghi mã phiếu. */
/* v1395: tiền khách đã trả, đã ghi sổ mà chưa trừ vào hoá đơn nào. Chỉ hiện để kế toán đối chiếu. */
function cnChuaTru(v) {
  if (!v.chua_tru) return '';
  var ds = v.khoan_chua_tru || [], DAU = 3;
  function dong(k) {
    return '<div style="display:flex;gap:10px"><span style="flex:1;min-width:0">' + h(String(k.ngay || '').slice(0, 10).split('-').reverse().join('/')) + ' · ' + h(k.ma) + '</span>' +
      '<b style="white-space:nowrap">' + money(k.tien) + ' đ</b></div>';
  }
  return '<div data-cnctkhoan="1" style="padding:10px 0;border-bottom:1px solid #f0f2f6;font-size:13px;color:#b45309;line-height:1.5;overflow-wrap:anywhere">' +
    (ds.length > DAU ? '<div style="font-weight:600">' + ds.length + ' khoản chưa trừ, mới nhất trước</div>' : '') + ds.slice(0, DAU).map(dong).join('') +
    (ds.length > DAU ? '<details data-cnctthem="1"><summary style="min-height:44px;display:flex;align-items:center;cursor:pointer;font-weight:600">Xem ' + (ds.length - DAU) + ' khoản nữa</summary>' + ds.slice(DAU).map(dong).join('') + '</details>' : '') +
    '<div style="color:#667085">Khoản này có thể là tiền của các hoá đơn dưới đây, hoặc tiền cọc. Kế toán đối chiếu rồi trừ vào đúng hoá đơn.</div></div>';
}

function cnCongTyDs(ct) {
  var ds = ct.ds || [];
  if (!ds.length) {
    return '<div class="card"><div class="emp" style="padding:26px"><div class="e1">' + (ct.dang_loc ? '🔎' : '🎉') + '</div><div>' +
      (ct.dang_loc ? 'Không có hoá đơn nợ nào khớp ô tìm và khoảng ngày đang chọn.' : 'Không còn hoá đơn nào khách đang nợ.') + '</div></div></div>';
  }
  var html = '<div data-cncttong="1" class="sec">' + (ct.dang_loc ? 'Khớp bộ lọc: ' : 'Tổng cộng: ') + money(ct.tong_loc || 0) + ' đ · ' + ct.so_hd + ' hoá đơn</div>' +
    '<div style="font-size:13px;color:#667085;line-height:1.5;margin:0 4px 10px">' +
    (ct.tien_gom ? 'Gồm cả ' + money(ct.tien_gom) + ' đ đã nằm trong phiếu đã gửi, chờ tiền. ' : '') + 'Số còn nợ tính tới lúc này.' +
    (ct.chua_tru ? '<div data-cnctct="1" style="color:#b45309;font-weight:600;margin-top:4px">Có ' + money(ct.chua_tru) + ' đ khách đã trả mà chưa trừ vào hoá đơn. Số nợ bên dưới chưa bớt khoản này.</div>' : '') + '</div>';
  ds.forEach(function (v) {
    var mo = cnCtyMo === v.mst;
    html += '<div class="card" style="margin-bottom:10px;padding:0;overflow:hidden">' +
      '<div data-cnctmo="' + h(v.mst) + '" style="padding:13px 14px;cursor:pointer;display:flex;align-items:center;gap:10px">' +
      '<div style="flex:1;min-width:0"><b style="font-size:15px;line-height:1.35">' + h(v.ten) + '</b>' +
      '<div style="font-size:13px;color:#475467;margin-top:3px">' + (v.mst ? 'MST ' + h(v.mst) : 'Hoá đơn không có mã số thuế') + '</div>' +
      '<div style="font-size:13px;color:#667085;margin-top:2px;overflow-wrap:anywhere">' + v.so_hd + ' hoá đơn · ' +
      (v.nguoi.length > 2 ? v.nguoi.length + ' người đặt' : 'người đặt: ' + h(v.nguoi.join(', '))) + '</div>' +
      (v.chua_tru ? '<div style="font-size:13px;color:#b45309;font-weight:600;margin-top:2px">Đã trả ' + money(v.chua_tru) + ' đ, chưa trừ vào hoá đơn</div>' : '') + '</div>' +
      '<b style="font-size:16px;white-space:nowrap">' + money(v.tien) + ' đ</b>' +
      '<span style="color:#c3c8d4;font-size:20px">' + (mo ? '▾' : '▸') + '</span></div>';
    if (mo) {
      html += '<div style="border-top:1px solid #f0f2f6;padding:4px 14px 12px">' + cnChuaTru(v) + (v.hd || []).map(function (d) {
        return '<div data-cncthd="' + h(d.name) + '" style="padding:10px 0;border-bottom:1px solid #f6f7f9;font-size:13px;color:#667085;line-height:1.5;overflow-wrap:anywhere">' +
          '<div style="display:flex;gap:10px;font-size:14px;color:#1d2939"><b style="flex:1;min-width:0;font-weight:600">' + h(d.ten_khach) + '</b>' +
          '<b style="white-space:nowrap">' + money(d.tien) + ' đ</b></div>' +
          '<div>' + h(d.name) + ' · ' + h(String(d.ngay || '').slice(0, 10).split('-').reverse().join('/')) + '</div>' +
          '<div>' + (d.hddt_so ? 'Hoá đơn điện tử số ' + h(d.hddt_so) : 'Chưa có số hoá đơn điện tử') + '</div>' +
          (d.da_thu > 0 ? '<div style="color:#15803d">đã thu ' + money(d.da_thu) + ' đ trên tổng ' + money(d.tong_don) + ' đ</div>' : '') +
          (d.da_ve > 0 ? '<div style="color:#0b7c93">' + money(d.da_ve) + ' đ đã về tài khoản, chờ ghi sổ</div>' : '') +
          (d.phieu ? '<div style="color:#0b7c93">Trong phiếu ' + h(d.phieu) + ', chờ tiền</div>' : '') +
          (d.mst_sai ? '<div style="color:#b45309;font-weight:600">Mã số thuế trên hoá đơn sai dạng, đang tính vào khách lẻ</div>' : '') +
          '</div>';
      }).join('') + '</div>';
    }
    html += '</div>';
  });
  return html;
}

/* ---- v534: tab Tiền đã về ---- */
function cnCongCuVe(kv) {
  kv = kv || {};
  return {
    ma: 'cnve',
    ho: [{ k: 'nguon', nhieu: 1, ds: kv.cac_nguon || [], dem: kv.dem || {}, chon: cnNguon, tatCa: 'Mọi nguồn', mau: '#15803d' }],
    ky: { chon: cnKy, tu: cnTu, den: cnDen },
    tim: { gt: cnTimVe, goiY: 'Tìm khách, hoá đơn, mã giao dịch' },
    xuat: { man: 'tien_da_ve', so: kv.tong_dong || 0, loc: cnLocVe },
  };
}

function cnLinkUnc(ds) {
  function link(u, i) {
    return '<a data-cnxemunc="1" target="_blank" rel="noopener" href="' + h(u) + '" style="display:inline-flex;align-items:center;min-height:44px;padding:0 10px;font-size:13px;font-weight:600;color:#0e7490">👁 Xem UNC' + (ds.length > 1 ? ' ' + (i + 1) : '') + '</a>';
  }
  return ds.slice(0, 2).map(link).join('') + (ds.length > 2
    ? '<details data-cnuncthem="1"><summary style="min-height:44px;display:flex;align-items:center;cursor:pointer">Và ' + (ds.length - 2) + ' tệp nữa</summary>' +
      ds.slice(2).map(function (u, i) { return link(u, i + 2); }).join('') + '</details>' : '');
}

function cnVeDs(kv) {
  kv = kv || {};
  var dong = kv.dong || [];
  var html = '';
  if (!dong.length) {
    return '<div class="card"><div class="emp" style="padding:26px"><div class="e1">💰</div><div>' +
      ((cnTimVe || cnKy) ? 'Không có khoản nào khớp bộ lọc.' : 'Không có khoản nào đang chờ ghi sổ.') + '</div></div></div>';
  }
  html += '<div class="sec">' + money(kv.tong_dong || dong.length) + ' khoản · ' + money(kv.tien || 0) + ' đ</div>';
  dong.forEach(function (p) {
    var coUnc = (p.so_tep || 0) > 0;
    html += '<div class="card" style="margin-bottom:10px;padding:12px 14px">' +
      '<div style="display:flex;align-items:flex-start;gap:10px">' +
      '<div style="flex:1;min-width:0"><b style="font-size:15px">' + h(p.ten_khach || p.khach || '') + '</b>' +
      '<div style="font-size:12.5px;color:#667085;margin-top:2px">' + h(p.hd_dau || '') +
      (p.so_hd > 1 ? ' và ' + (p.so_hd - 1) + ' hoá đơn nữa' : '') +
      ' · về ' + posNgayVn(p.ngay_ve) + ' · GD …' + h(p.duoi_gd || '') + '</div>' +
      /* v580 (chị Dung 06/10/2026): kế toán phải XEM được UNC Sales đã đính
         trước khi bấm Ghi sổ; chip "Có UNC" thành từng nút mở tệp. */
      '<div style="margin-top:6px;display:flex;flex-wrap:wrap;gap:6px;align-items:center">' + (coUnc
        ? '<span style="background:#ecfdf3;border:1px solid #a6f4c5;color:#05603a;border-radius:20px;padding:2px 9px;font-size:11.5px;white-space:nowrap">Có UNC · ' + p.so_tep + ' tệp</span>' +
          /* Codex #445: tệp UNC là tệp riêng tư, chỉ người đọc được Phiếu thu
             (kế toán) mới mở được; Sales thấy nút mà bấm ra 403. Nên chỉ hiện
             nút cho kế toán, đúng người cần xem trước khi Ghi sổ. */
          (kv.ke_toan ? cnLinkUnc(p.tep_unc || []) : '')
        : '<span style="background:#fef2f2;border:1px solid #fecaca;color:#b3261e;border-radius:20px;padding:2px 9px;font-size:11.5px;white-space:nowrap">Chưa có UNC</span>') +
      '</div></div>' +
      '<b style="font-size:15.5px;white-space:nowrap">' + money(p.tien) + ' đ</b></div>' +
      '<div style="display:flex;gap:8px;margin-top:10px">' +
      (coQuyenCongNo() ? '<button class="btn gh" data-cnunc="' + h(p.pe) + '" style="flex:1;margin:0;min-height:44px">📎 Đính UNC khách gửi</button>' : '') +
      (kv.ke_toan && coUnc ? '<button class="btn" data-cngs="' + h(p.pe) + '" style="flex:1;margin:0;min-height:44px">Ghi sổ phiếu thu</button>' : '') +
      '</div></div>';
  });
  if (kv.con_nua) {
    html += '<div class="card" style="padding:10px 13px;font-size:12.5px;color:#92400e;background:#fffbeb;border:1px solid #fcd34d">' +
      'Đang hiện ' + money(dong.length) + ' khoản đầu, còn ' + money(kv.con_nua) +
      ' khoản. Thu hẹp bằng chip ngày hoặc ô tìm; Xuất Excel vẫn đủ.</div>';
  }
  /* Khối chỉ đọc đặt DƯỚI danh sách, một dòng (AGENTS mục 2b điều 17). */
  if (kv.chua_xac_minh) {
    html += '<div style="font-size:12px;color:#667085;padding:4px 4px 12px;line-height:1.5">' +
      money(kv.chua_xac_minh) + ' phiếu thu nháp khác chưa khớp được giao dịch ngân hàng, vẫn tính là nợ.</div>';
  }
  return html;
}

function cnMoUnc(pe, kv) {
  var p = ((kv || {}).dong || []).filter(function (x) { return x.pe === pe; })[0] || { pe: pe };
  var id = 'cnunc';
  var o = { nhan: '📎 Chọn ảnh chuyển khoản khách gửi', goi_y: 'Ảnh chụp màn hình chuyển khoản hoặc tệp PDF uỷ nhiệm chi khách gửi qua Zalo, email.', style: 'margin-top:0' };
  tdkNap(id, []);
  var ketoan = !!(kv || {}).ke_toan;
  var than = '<div style="font-size:13.5px;color:#374151;line-height:1.6;margin-bottom:10px">' +
    '<b>' + h(p.ten_khach || '') + '</b> · ' + money(p.tien || 0) + ' đ · về ' + posNgayVn(p.ngay_ve) + '<br>' +
    '<span style="color:#667085">Phiếu thu ' + h(pe) + ' · giao dịch ' + h(p.ma_gd || '') + '</span></div>' +
    '<div id="cnUncKhung">' + tdkKhoi(id, o) + '</div>' +
    '<div style="font-size:12px;color:#667085;margin-top:9px;line-height:1.5">' +
    (ketoan ? 'Lưu xong máy ghi sổ phiếu thu và nối giao dịch ngân hàng ngay.' : 'Lưu xong kế toán sẽ ghi sổ phiếu thu.') + '</div>';
  var k = hopKhung('Uỷ nhiệm chi khách gửi', than,
    '<button class="btn" data-cnluu style="flex:1;margin:0;min-height:44px">' + (ketoan ? 'Lưu và ghi sổ' : 'Lưu uỷ nhiệm chi') + '</button>');
  tdkNoi(k.box, id, o);
  k.box.onclick = async function (e) {
    if (e.target.closest('.x')) { k.dong(); return; }
    if (!e.target.closest('[data-cnluu]')) return;
    var unc = (tdkDs(id) || []).filter(Boolean);
    if (!unc.length) return baoTin('Chọn ảnh chuyển khoản khách gửi trước rồi bấm lưu.');
    k.dong();
    await cnGhiSo(pe, unc);
  };
}

/* v541: hoá đơn ở tab Đang nợ mà tiền đã về. Máy đưa các giao dịch ngân hàng
   chưa nối, người CHỌN (máy chỉ gợi ý mã đơn, số điện thoại, số tiền; không
   tự gán theo số tiền). Chọn xong máy lập phiếu thu nháp nối đúng giao dịch,
   hoá đơn sang tab Tiền đã về, và mở luôn hộp đính UNC khách gửi. */
async function cnNhanTien(si, kv) {
  busy(true);
  var r;
  try { r = await api('vagabond.thu_tien.ung_vien_tien_ve', { si: si }); }
  catch (e) { busy(false); return baoTin(errMsg(e) || 'Chưa đọc được giao dịch ngân hàng.'); }
  busy(false);
  var ds = (r && r.gd) || [];
  if (!ds.length) {
    return baoTin('Chưa thấy giao dịch tiền vào nào chưa nối từ ngày ' + posNgayVn(r.ngay_hd) +
      ' mà khớp số tiền hay mã đơn. Kiểm lại sao kê hoặc báo kế toán.', 'Khách đã chuyển tiền');
  }
  /* Codex #389 P2 (vòng 2): chọn là tìm. Đủ mọi khoản, trong bottom sheet có
     ô tìm theo nội dung, mã giao dịch, số tiền, ngày (AGENTS.md điều 2). */
  var items = ds.map(function (g) {
    return {
      value: g.name,
      label: money(g.tien) + ' đ · ' + posNgayVn(g.ngay) + ((g.khop || []).length ? ' · ✓ ' + g.khop.join(', ') : ''),
      phu: (g.con < g.tien ? 'còn ' + money(g.con) + ' đ chưa nối · ' : '') + (g.mo_ta || ''),
      tim: [g.mo_ta, g.ma_gd, g.tien, money(g.tien), posNgayVn(g.ngay)].join(' '),
      g: g
    };
  });
  sheet((r.khach || '') + ' · còn nợ ' + money(r.con_no) + ' đ · chọn khoản khách đã chuyển', items, null,
    async function (it) {
      var g = it.g;
      var tien = Math.min(g.con, r.con_no);
      var ok = await confirmSheet('Nhận ' + money(tien) + ' đ cho ' + si,
        'Giao dịch ' + (g.ma_gd || g.name) + ' ngày ' + posNgayVn(g.ngay) + '.\nMáy lập phiếu thu nháp nối đúng giao dịch này. Ghi sổ vẫn cần ảnh chuyển khoản khách gửi.',
        'Đúng khoản này');
      if (!ok) return;
      busy(true);
      var x;
      try { x = await api('vagabond.thu_tien.nhan_tien_ve', { si: si, gd: g.name }); }
      catch (e2) { busy(false); return baoTin(errMsg(e2) || 'Chưa lập được phiếu thu.'); }
      busy(false);
      toast('Đã lập phiếu thu ' + x.pe + '. Đính ảnh chuyển khoản khách gửi.', 3500);
      /* Vẽ lại trước: hoá đơn đã sang tab Tiền đã về dù người đóng hộp UNC. */
      go(scrCongNo, true);
      return cnMoUnc(x.pe, { dong: [{ pe: x.pe, ten_khach: x.ten_khach, tien: x.tien, ngay_ve: x.ngay_ve, ma_gd: x.ma_gd }],
        ke_toan: (kv || {}).ke_toan });
    }, true);
}

async function cnGhiSo(pe, unc) {
  busy(true);
  var r;
  try {
    r = await api('vagabond.thu_tien.ghi_so_phieu_thu', unc ? { name: pe, unc: JSON.stringify(unc) } : { name: pe });
  } catch (e) {
    busy(false);
    return baoTin(errMsg(e) || 'Chưa ghi sổ phiếu thu được.', 'Chưa ghi sổ phiếu thu');
  }
  busy(false);
  if (r && r.ok) toast(r.da_lam_roi ? 'Phiếu thu này đã vào sổ từ trước.' : 'Đã ghi sổ phiếu thu ' + pe + '.', 3500);
  else if (r && r.da_dinh) await baoTin((r.vi_sao || '') + '\nĐã lưu ' + (r.so_tep || 0) + ' tệp uỷ nhiệm chi vào phiếu.', 'Đã lưu uỷ nhiệm chi');
  if (unc) tdkNap('cnunc', []);
  return go(scrCongNo, true);
}

/* Chi tiet mot phieu doi no: ma QR de gui khach, danh sach hoa don trong
   phieu, va nut doi chieu SePay. */
function cnNhieuKhach(d) { return !!(d && d.cac_khach && d.cac_khach.length > 1); }
async function scrCnPhieu(name) {
  if (qvChan('CN')) return;
  var suaCn = coQuyenCongNo();
  frame('Phiếu đề nghị thanh toán', '<div class="emp"><div class="e1">⏳</div></div>');
  var d;
  try { d = await api('vagabond.cong_no.xem_phieu', { name: name }); }
  catch (e) { if (qvLoi(e, 'CN')) return; frame('Phiếu đề nghị thanh toán', '<div class="emp"><div class="e1">⚠️</div><div>' + h((e && e.message) || 'Không đọc được') + '</div></div>'); return; }
  /* v571: tien da nhan la moc cao hon giua SePay tu khop va so khop tay.
     Phieu "Da thu du" ma con hoa don chua co phieu thu thi CHUA xong: khach
     van o tab Dang no, phai hien lai nut Khop tay de lam lai cho dung. */
  /* Codex #437 vong 9: so da nhan lay tu may chu (cong don SePay va khop
     tay, moi giao dich mot lan), khong tu lay nguon lon hon o day. */
  var daNhan = d.da_nhan != null ? d.da_nhan : Math.max(d.sepay || 0, d.da_thu || 0);
  var thieuPT = d.thieu_phieu_thu || 0;
  var du = (d.trang_thai === 'Da thu du' || d.sepay >= d.tong_tien - 1) && !thieuPT;
  /* Codex #437 vong 7: da nhan mot phan (SePay hay khop tay) thi QR va khoi
     chuyen khoan doi PHAN CON LAI do may chu tinh, khong doi lai ca to. */
  var conPhaiChuyen = daNhan > 0 ? (d.con_thieu || 0) : d.tong_tien;
  var qr = d.qr || {};
  var url = posQrTao(qr, d.ma_phieu, conPhaiChuyen).anh;

  var html = '<div class="card" style="padding:14px">' +
    '<div style="display:flex;align-items:center;gap:10px">' +
    '<div style="flex:1"><div style="font-size:12px;color:#98a2b3">PHIẾU ĐỀ NGHỊ THANH TOÁN</div>' +
    '<b style="font-size:18px">' + h(d.ma_phieu) + '</b>' +
    '<div style="font-size:13.5px;color:#374151;margin-top:2px">' + h(d.ten_khach || d.khach) + '</div></div>' +
    '<div style="text-align:right"><b style="font-size:19px">' + money(d.tong_tien) + ' đ</b>' +
    '<div style="font-size:12px;color:#98a2b3">' + (d.dong || []).length + ' hoá đơn</div></div></div>' +
    /* v575: phiếu gom nhiều pháp nhân thì kể ra từng khách. */
    (cnNhieuKhach(d) ? '<div data-cnphieukhach="1" style="margin-top:10px;border-top:1px solid #f0f2f6;padding-top:8px">' +
      '<div style="font-size:12px;color:#98a2b3">GỒM HOÁ ĐƠN CỦA ' + d.cac_khach.length + ' KHÁCH</div>' +
      d.cac_khach.map(function (x) {
        return '<div style="display:flex;gap:8px;font-size:13.5px;margin-top:4px"><span style="flex:1;min-width:0">' + h(x.ten) +
          ' · ' + x.so_hd + ' hoá đơn</span><b style="white-space:nowrap">' + money(x.tien) + ' đ</b></div>';
      }).join('') + '</div>' : '') +
    '</div>';

  if (du) {
    html += '<div class="card" style="padding:18px;text-align:center;border:2px solid #16a34a;background:#f0fdf4">' +
      '<div style="font-size:34px">✅</div><div style="font-size:18px;font-weight:800;color:#15803d">ĐÃ NHẬN ĐỦ ' + money(daNhan) + ' đ</div>' +
      /* v577 (Codex #444 F1): tiền đã về đủ nhưng phiếu thu còn NHÁP thì sổ
         cái vẫn ghi nợ; nói đúng việc còn lại, không báo công nợ đã sạch. */
      (d.cho_ghi_so
        ? '<div data-cnchoghiso="1" style="font-size:13px;color:#15803d;margin-top:4px">Tiền đã về. ' + d.cho_ghi_so +
          ' hoá đơn đang ở tab Tiền đã về, chờ kế toán đính UNC khách gửi và ghi sổ; tới lúc đó sổ cái vẫn ghi khách nợ. Thư báo nhận tiền gửi khách khi ghi sổ xong.</div></div>'
        : '<div style="font-size:13px;color:#15803d;margin-top:4px">Công nợ của khách này đã sạch.</div></div>');
  } else {
    if (thieuPT) {
      html += '<div class="card" style="padding:13px 14px;border:1.5px solid #fcd34d;background:#fffbeb;color:#92400e;font-size:13.5px;line-height:1.55">' +
        '<b>⚠ Phiếu đã ghi nhận ' + money(daNhan) + ' đ nhưng ' + thieuPT + ' hoá đơn chưa có phiếu thu</b>, nên khách vẫn nằm ở tab Đang nợ. ' +
        'Bấm <b>Khớp tay</b> và chọn đúng giao dịch khách chuyển: máy lập một phiếu thu nháp cho cả các hoá đơn, chuyển chúng sang mục Tiền đã về.' +
        /* v577 (ca Ms.Dung DNTT-26-10-00004): khách chuyển gộp nhiều hơn phiếu
           thì giao dịch không khớp được phiếu này; huỷ rồi gom lại đủ hoá đơn. */
        (d.huy_duoc ? ' Giao dịch khách chuyển lớn hơn phiếu (trả gộp cho hoá đơn khác, kể cả pháp nhân khác) thì bấm <b>Huỷ phiếu</b> rồi gom lại đủ các hoá đơn khách đã trả.' : '') +
        '</div>';
    }
  }
  /* Codex #437 F2: tien da ve du (con_thieu 0) ma chi thieu phieu thu thi
     KHONG ve QR va khoi chuyen khoan: hien ra la moi nhan vien gui khach doi
     tien lan hai. Chi giu canh bao va nut Khop tay o chan trang. */
  if (suaCn && !du && !(thieuPT && !d.con_thieu)) {
    html += '<div class="card" style="padding:14px;text-align:center">' +
      (d.het_han
        ? '<div style="background:#fef2f2;border:1.5px solid #fecaca;color:#b91c1c;border-radius:9px;padding:9px;font-size:13px;font-weight:700;margin-bottom:10px">Mã QR đã quá hạn ' + posNgayVn(d.han_qr) + '. Huỷ phiếu này rồi gom lại phiếu mới.</div>'
        : '<div style="font-size:12.5px;color:#6b7280;margin-bottom:8px">Mã QR sống tới hết ngày <b>' + posNgayVn(d.han_qr) + '</b></div>') +
      (url ? '<img src="' + url + '" style="width:230px;height:230px;display:block;margin:0 auto;border:1px solid #eef0f4;border-radius:10px">' : posQrLoi(qr, d.ma_phieu, conPhaiChuyen)) +
      (daNhan ? '<div style="margin-top:8px;color:#b45309;font-weight:700">' + (d.sepay >= daNhan ? 'SePay đã' : 'Đã') + ' nhận ' + money(daNhan) + ' đ, còn thiếu ' + money(d.con_thieu) + ' đ</div>' : '') +
      '</div>';

    /* Khoi chu cho khach khong quet duoc QR (anh Viet 14/08/2026). Ke toan
       ben khach si chuyen tu app ngan hang cua cong ty ho, ben do khong co
       cho quet ma phai go tay bon dong nay. Bay ro, bam mot cai la chep. */
    var ckTien = conPhaiChuyen;
    var DONG_CK = [
      ['Ngân hàng', qr.bank || '', 0],
      ['Số tài khoản', qr.stk || '', 1],
      ['Tên tài khoản', qr.ten || '', 0],
      ['Số tiền', money(ckTien) + ' đ', 1],
      ['Nội dung chuyển khoản', d.ma_phieu || '', 1]
    ];
    html += '<div class="card" style="padding:12px 14px">' +
      '<div style="font-size:11.5px;font-weight:800;color:#0f766e;letter-spacing:.4px">CHUYỂN KHOẢN THỦ CÔNG</div>' +
      '<div style="font-size:12px;color:#6b7280;margin-top:3px;line-height:1.5">Dành cho khách không quét được mã QR. Bấm vào dòng để chép.</div>' +
      DONG_CK.map(function (x, i) {
        return '<div data-cnck="' + i + '" data-cnv="' + h(x[1]) + '" style="display:flex;align-items:center;gap:10px;padding:10px 0;border-bottom:1px solid #f1f3f6;cursor:pointer">' +
          '<span style="flex:0 0 42%;font-size:12.5px;color:#6b7280">' + h(x[0]) + '</span>' +
          '<b style="flex:1;min-width:0;font-size:' + (x[2] ? '15px' : '13.5px') + ';word-break:break-all">' + (x[1] ? h(x[1]) : '<span style="color:#b3261e;font-weight:400">chưa khai</span>') + '</b>' +
          (x[1] ? '<span style="font-size:15px;color:#98a2b3">📋</span>' : '') + '</div>';
      }).join('') +
      '</div>';
    /* v633: trả bằng thẻ qua OnePay. Cùng link in trên phiếu gửi khách; trang
       đó luôn hiện số còn phải trả lúc khách mở, nên gửi lại bao nhiêu lần cũng đúng. */
    if (d.link_the) {
      html += '<div class="card" style="padding:12px 14px" data-cnthe="1">' +
        '<div style="font-size:11.5px;font-weight:800;color:#0f766e;letter-spacing:.4px">TRẢ BẰNG THẺ (ONEPAY)</div>' +
        '<div style="font-size:12px;color:#6b7280;margin-top:3px;line-height:1.5">Gửi link này cho khách muốn trả bằng thẻ Visa, Mastercard, JCB hoặc thẻ ATM. ' +
        'OnePay báo thành công là phiếu tự ghi nhận tiền, không cần khớp tay.</div>' +
        '<div data-cnck="the" data-cnv="' + h(d.link_the) + '" style="display:flex;align-items:center;gap:10px;padding:10px 0;cursor:pointer">' +
        '<b style="flex:1;min-width:0;font-size:13px;word-break:break-all">' + h(d.link_the) + '</b>' +
        '<span style="font-size:15px;color:#98a2b3">📋</span></div></div>';
    }
  }

  html += '<div class="sec">Hoá đơn trong phiếu</div><div class="card" style="padding:6px 14px">';
  var tenKh = {};
  (d.cac_khach || []).forEach(function (x) { tenKh[x.khach] = x.ten; });
  (d.dong || []).forEach(function (x) {
    html += '<div style="display:flex;align-items:center;gap:10px;padding:9px 0;border-bottom:1px solid #f6f7f9">' +
      '<div style="flex:1;min-width:0"><div style="font-size:13.5px">' + h(x.hoa_don) + '</div>' +
      '<div style="font-size:12px;color:#98a2b3">' + posNgayVn(x.ngay) + (x.nguon ? ' · ' + h(x.nguon) : '') +
      (cnNhieuKhach(d) ? ' · ' + h(tenKh[x.khach] || x.khach || '') : '') + '</div></div>' +
      '<b style="white-space:nowrap">' + money(x.so_tien) + ' đ</b></div>';
  });
  html += '</div>';
  if (d.ghi_chu) html += '<div class="card" style="padding:12px 14px;font-size:13px;white-space:pre-wrap">' + h(d.ghi_chu) + '</div>';

  var foot = '<div style="display:flex;gap:8px;flex-wrap:wrap">' +
    '<button class="btn" id="cnXuat" style="flex:1;margin:0">📄 Xuất phiếu</button>' +
    '<button class="btn gh" id="cnKiem" style="flex:1;margin:0">🔄 Đối chiếu SePay</button>' +
    (du ? '<button class="btn gh" id="cnThu" style="flex:1;margin:0">✉️ Thư báo</button>'
        : '<button class="btn gh" id="cnKhop" style="flex:1;margin:0">🔎 Khớp tay</button>') +
    (d.bo_sao_ke_duoc ? '<button class="btn gh" id="cnBoBo" style="flex:1;margin:0">↩️ Bỏ đối chiếu</button>' : '') +
    (du || d.trang_thai === 'Huy' || d.huy_duoc === 0 ? '' : '<button class="btn gh" id="cnHuy" style="flex:0 0 34%;margin:0;color:#b3261e">Huỷ phiếu</button>') +
    '</div>';
  if (!suaCn) foot = '<button class="btn" id="cnXuat">📄 Xuất phiếu</button>';
  var b = frame('Phiếu ' + h(d.ma_phieu), html, { footer: foot });
  Array.prototype.forEach.call(document.querySelectorAll('[data-cnck]'), function (el) {
    el.onclick = function () {
      var v = el.getAttribute('data-cnv') || '';
      if (v) hsCopy(v);
    };
  });
  var nkhop = document.getElementById('cnKhop');
  if (nkhop) nkhop.onclick = function () { cnKhopTay(d); };
  var nbo = document.getElementById('cnBoBo');
  if (nbo) nbo.onclick = function () { return boBoSepay('cong_no', name, function () { return scrCnPhieu(name); }); };
  var nthu = document.getElementById('cnThu');
  if (nthu) nthu.onclick = async function () {
    var xt;
    try { xt = await api('vagabond.cong_no.xem_truoc_thu', { name: name }); } catch (e) { return baoTin((e && e.message) || 'Không xem trước được'); }
    if (xt.chua_sach) return baoTin('Chưa gửi thư báo được: ' + xt.chua_sach + '.');
    if (!xt.email) return baoTin('Khách này chưa có email trên hệ nên chưa gửi thư báo được. Vào Danh sách khách hàng điền email rồi quay lại.');
    if (!await hoiCo('Gửi thư báo nhận tiền', 'Gửi thư xác nhận đã nhận ' + money(d.sepay || d.tong_tien) + ' đ tới ' + xt.email + '?', 'Gửi')) return;
    busy(true);
    try { var kq = await api('vagabond.cong_no.gui_thu_da_nhan', { name: name }); busy(false); toast(kq.loi_nhan, 4500); }
    catch (e) { busy(false); baoTin((e && e.message) || 'Gửi thư lỗi'); }
  };
  document.getElementById('cnXuat').onclick = async function () {
    busy(true);
    try {
      var fl = await api('vagabond.cong_no.xuat_phieu', { name: name });
      busy(false); bcTaiVe(fl.ten_file, fl.b64, fl.kieu); toast('Đã tải ' + fl.ten_file, 4000);
    } catch (e) { busy(false); baoTin((e && e.message) || 'Xuất phiếu lỗi'); }
  };
  if (suaCn) document.getElementById('cnKiem').onclick = async function () {
    busy(true);
    /* Codex #444 vòng 2: SePay chỉ lập phiếu thu NHÁP; còn hoá đơn chờ ghi sổ
       thì không báo đã xoá nợ (cùng nguồn cho_ghi_so với thẻ trên màn). */
    try { var r = await api('vagabond.cong_no.kiem_sepay', { name: name }); busy(false);
      /* Codex #444 vòng 3: lập phiếu thu nháp hỏng thì hoá đơn KHÔNG ở tab
         Tiền đã về; chỉ đường Khớp tay trước (thieu_phieu_thu), rồi mới tới chờ ghi sổ. */
      /* Codex #444 vong 5: lap phieu thu hong thi noi dung ly do may chu tra. */
      if (r.loi_lap && r.loi_lap.length) {
        await baoTin('SePay thấy tiền nhưng chưa lập được phiếu thu: ' + r.loi_lap.join('; ') +
          '. Giao dịch lớn hơn phiếu (khách trả gộp) thì bấm Huỷ phiếu rồi gom lại đủ hoá đơn khách đã trả; còn lại bấm Khớp tay.');
        go(function () { return scrCnPhieu(name); }, true); return;
      }
      toast(r.sepay >= r.tong_tien - 1
        ? (r.thieu_phieu_thu ? 'Tiền đã về đủ nhưng ' + r.thieu_phieu_thu + ' hoá đơn chưa có phiếu thu. Bấm Khớp tay để làm lại.'
          : r.cho_ghi_so ? 'Tiền đã về đủ. ' + r.cho_ghi_so + ' hoá đơn chờ kế toán đính UNC và ghi sổ ở tab Tiền đã về.'
          : 'Tiền đã về đủ, đã xoá nợ.')
        : 'SePay mới nhận ' + money(r.sepay) + ' đ.', 4500); go(function () { return scrCnPhieu(name); }, true); }
    catch (e) { busy(false); toast((e && e.message) || 'Không đối chiếu được', 4000); }
  };
  var nh = document.getElementById('cnHuy');
  if (nh) nh.onclick = async function () {
    var ok = await confirmSheet('Huỷ phiếu ' + d.ma_phieu, 'Các hoá đơn trong phiếu sẽ quay lại danh sách chờ gom. Mã QR này sẽ không dùng nữa.' +
      (d.so_nhap_hong ? '\nMáy gỡ ' + d.so_nhap_hong + ' phiếu thu nháp hỏng của lần khớp tay trước khỏi hoá đơn (chưa vào sổ, giữ lại để tra).' : ''), 'Huỷ phiếu');
    if (!ok) return;
    busy(true);
    try { var rh = await api('vagabond.cong_no.huy_phieu', { name: name, ly_do: S.me.full_name || S.user }); busy(false);
      toast('Đã huỷ phiếu.' + (rh && rh.da_go_nhap && rh.da_go_nhap.length ? ' Đã gỡ ' + rh.da_go_nhap.length + ' phiếu thu nháp hỏng khỏi hoá đơn.' : ''), 4000); go(scrCongNo); }
    catch (e) { busy(false); toast((e && e.message) || 'Không huỷ được', 4000); }
  };
}


/* ---------- Danh sach khach hang (anh Viet 11/08/2026) ----------

Tra cuu khach: ai la khach si ai la khach le, ai dang o hang nao, da chi
bao nhieu trong nam. Chi tieu tinh tren hoa don DA GHI SO trong 12 thang -
don con o ban nhap chua phai tien that.

Hang do doctype "Vagabond Hang Khach" giu, khong nhet trong ma, nen anh
Viet chot muc chi tieu luc nao thi sua o do la xong. */
var khDang = '', khHang = '', khTim = '', khData = null;

/* v617: chip hạng có ảnh thẻ, chữ và ảnh cùng một trục. THUẦN. */
function khChipHang(hg) {
  var anh = hg && hg.anh ? '<img src="' + h(hg.anh) + '" alt="" loading="lazy">' : '';
  return '<span class="chip-anh">' + anh + h(hg.ten_hang) + (hg.giam_gia ? ' · −' + money(hg.giam_gia) + '%' : '') + '</span>';
}

/* v617: ô tổng đầu màn. Số khách, sỉ, lẻ, chi tiêu đều của ĐÚNG nhóm đang
   lọc, do máy chủ đếm và cộng trên đủ nhóm (không cộng từ 200 dòng đã tải).
   Hai cột nằm ngang (thẻ .card nay là hàng ngang, xem 00-nen.js). THUẦN. */
function khTongHtml(kq) {
  kq = kq || {};
  return '<div class="card" data-khtong="1" style="padding:12px 14px;display:flex;flex-direction:row;gap:12px">' +
    '<div style="flex:1;min-width:0"><div style="font-size:12.5px;color:#667085;font-weight:600">ĐANG XEM</div>' +
    '<div style="font-size:20px;font-weight:800">' + money(kq.tong_so || 0) + ' khách</div>' +
    '<div style="font-size:13px;color:#667085">' + money(kq.so_si || 0) + ' sỉ · ' + money(kq.so_le || 0) + ' lẻ</div></div>' +
    '<div style="flex:1;min-width:0;border-left:1px solid #eef0f4;padding-left:12px"><div style="font-size:12.5px;color:#667085;font-weight:600">CHI TIÊU 12 THÁNG</div>' +
    '<div style="font-size:20px;font-weight:800;color:#0f766e">' + money(kq.tong_tien || 0) + ' đ</div>' +
    '<div style="font-size:13px;color:#667085">gồm chi tiêu cũ trên Fabi</div></div></div>';
}

/* v617: một dòng khách. Ảnh thẻ hạng đứng riêng bên trái (đúng tỉ lệ thẻ
   1,586), tên hạng nằm trong chip ở hàng chip, chữ ít nhất 12,5px. Bản cũ
   ghi tên hạng 8px dưới thẻ, đọc không được trên điện thoại. Khách chỉ có chi
   tiêu cũ trên Fabi thì ghi rõ, không để "6.151.500 đ · 0 hoá đơn". THUẦN. */
function khDongHtml(x, hg) {
  var chip = function (nen, mau, vien, chu, them) {
    return '<span style="background:' + nen + ';color:' + mau + ';border:1.5px ' + (vien || 'solid transparent') + ';border-radius:999px;padding:2px 9px;font-size:12.5px;line-height:1.35' + (them || '') + '">' + chu + '</span>';
  };
  var trai = hg && hg.anh
    ? '<img src="' + h(hg.anh) + '" alt="' + h(hg.ten_hang) + '" loading="lazy" style="width:60px;aspect-ratio:1.586;object-fit:cover;border-radius:6px;border:1px solid #e5e7eb;flex:none;background:#f2f4f7">'
    : '<span style="width:44px;height:44px;flex:none;border-radius:12px;background:' + (x.si ? '#eef2ff' : '#f0fdfa') + ';display:flex;align-items:center;justify-content:center;font-size:20px">' + (x.si ? '🏢' : '🧍') + '</span>';
  var duoi = x.so_don ? money(x.so_don) + ' hoá đơn'
    : (x.tieu_cu ? 'chi tiêu cũ Fabi' : 'chưa mua 12 tháng');
  return '<div data-khx="' + h(x.ma) + '" style="display:flex;align-items:center;gap:10px;padding:11px 0;border-bottom:1px solid #f2f4f7;cursor:pointer">' + trai +
    '<div style="flex:1;min-width:0"><div style="font-size:15px;font-weight:600;overflow:hidden;text-overflow:ellipsis;white-space:nowrap">' + h(x.ten) + '</div>' +
    '<div style="display:flex;flex-wrap:wrap;gap:5px;margin-top:5px">' +
    (hg ? chip('#fef3c7', '#92400e', 'solid #fcd34d', h(hg.ten_hang) + (hg.giam_gia ? ' · giảm ' + money(hg.giam_gia) + '%' : ''), ';font-weight:800')
      : chip('#f6f7f9', '#667085', 'dashed #d7dce5', 'chưa xếp hạng')) +
    /* Ma khach hien ngay tren dong (anh Viet 11/08/2026): tra cuu, doi chieu
       voi phieu giay va goi dien cho nhau deu can doc ma. */
    chip('#f1f5f9', '#475569', 'solid #e2e8f0', h(x.ma), ';font-family:ui-monospace,monospace') +
    (x.mst ? chip('#eef2ff', '#3730a3', '', 'MST ' + h(x.mst)) : '') +
    (x.dt ? chip('#f0fdfa', '#0f766e', '', h(x.dt)) : '') +
    '</div></div>' +
    '<div style="text-align:right;flex:none"><b style="font-size:15px">' + money(x.tien) + ' đ</b>' +
    '<div style="font-size:12.5px;color:#667085">' + duoi + '</div></div>' +
    '<span style="color:#c3c8d4;font-size:18px">›</span></div>';
}

async function scrKhachHang() {
  frame('Danh sách khách hàng', '<div class="emp"><div class="e1">⏳</div><div>Đang đọc danh mục khách...</div></div>');
  var kq, kh;
  try {
    kq = await api('vagabond.khach_hang.ds_khach', { tu_khoa: khTim, dang: khDang, hang: khHang });
    kh = await api('vagabond.khach_hang.ds_hang', {});
  } catch (e) {
    frame('Danh sách khách hàng', '<div class="emp"><div class="e1">⚠️</div><div>' + h((e && e.message) || 'Không tải được') + '</div></div>');
    return;
  }
  khData = kq;
  var all = (kq && kq.khach) || [], hangs = (kh && kh.hang) || [];

  var DANG = [
    { k: '', nhan: 'Tất cả' },
    { k: 'si', nhan: '🏢 Khách sỉ' },
    { k: 'le', nhan: '🧍 Khách lẻ' }
  ];
  var HANG = [{ k: '', nhan: 'Mọi hạng' }];
  hangs.forEach(function (hg) {
    /* Anh the hang ngay tren chip loc: nhin mau nen la biet hang nao, khong
       phai doc ten (anh Viet 12/08/2026). v617: anh va chu cung mot truc
       (.chip-anh), anh cao vua chu, khong de chu dam to de anh nho. */
    HANG.push({ k: hg.name, nhan: khChipHang(hg) });
  });
  HANG.push({ k: '_chua', nhan: 'Chưa xếp hạng' });

  var fD = locTim(DANG, khDang); khDang = fD.k;
  var fH = locTim(HANG, khHang); khHang = fH.k;
  /* May chu da loc, xep "chi nhieu nhat len dau" va cong dong tong tren DU
     nhom dang loc (v617). Man chi hien, khong tu cong lai tu 200 dong da tai. */
  var ds = all;
  var html = khTongHtml(kq);

  html += '<div class="card" style="padding:10px 12px">' +
    '<input class="tin tim" id="khO" type="search" enterkeyhint="search" placeholder="🔎 Tìm tên, mã khách, MST, số điện thoại" value="' + h(khTim) + '"></div>';
  var chipHang = function (ds2, chon, attr, mau) {
    return '<div class="cuon-ngang" data-khhang="' + attr + '">' +
      ds2.map(function (c) { return posChipNut(attr + '="' + h(c.k) + '"', c.nhan, c.k === chon, false, mau); }).join('') + '</div>';
  };
  html += '<div class="card" style="padding:10px 12px;display:flex;flex-direction:column;gap:8px">' +
    chipHang(DANG, khDang, 'data-khd') +
    chipHang(HANG, khHang, 'data-khh', '#92400e') + '</div>';

  if (!hangs.length) {
    html += '<div class="card" style="padding:12px 14px;background:#fffbeb;border:1.5px solid #fcd34d;font-size:13px;color:#92400e">' +
      'Chưa cấu hình hạng khách nào. Vào Desk mở danh mục <b>Vagabond Hang Khach</b> để điền mức chi tiêu và phần trăm giảm cho từng hạng.</div>';
  }

  html += '<div class="sec">Khách · chi nhiều nhất lên đầu</div><div class="card" style="padding:6px 14px">';
  if (!ds.length) html += '<div class="emp" style="padding:24px"><div class="e1">🔍</div><div>Không có khách nào thuộc nhóm này.</div></div>';
  ds.slice(0, 200).forEach(function (x) {
    var hg = hangs.filter(function (y) { return y.name === x.hang; })[0];
    html += khDongHtml(x, hg);
  });
  var conLai = Math.max(0, (kq.tong_so || ds.length) - Math.min(ds.length, 200));
  if (conLai) html += '<div style="padding:10px 0;text-align:center;font-size:13px;color:#667085">Nhóm này có <b>' + money(kq.tong_so || ds.length) + ' khách</b>, đang hiện ' + Math.min(ds.length, 200) + ' khách chi nhiều nhất. Gõ tìm để ra đúng khách cần.</div>';
  html += '</div>';

  var b = frame('Danh sách khách hàng', html);
  var o = document.getElementById('khO');
  if (o) {
    var tre = null;
    o.oninput = function () {
      khTim = o.value;
      if (tre) clearTimeout(tre);
      tre = setTimeout(function () { go(scrKhachHang, true); }, 320);
    };
  }
  /* v617: chip đang chọn luôn nằm trong tầm nhìn, không bị cắt mép trái. */
  b.querySelectorAll('.cuon-ngang').forEach(function (hang) {
    var on = hang.querySelector('[data-chipchon="1"]');
    if (on && on.scrollIntoView) { try { on.scrollIntoView({ block: 'nearest', inline: 'center' }); } catch (e) { } }
  });
  b.onclick = function (e) {
    var t = e.target.closest('[data-khd]');
    if (t) { khDang = t.getAttribute('data-khd'); return go(scrKhachHang, true); }
    t = e.target.closest('[data-khh]');
    if (t) { khHang = t.getAttribute('data-khh'); return go(scrKhachHang, true); }
    t = e.target.closest('[data-khx]');
    if (t) { khMa = t.getAttribute('data-khx'); return go(scrKhachChiTiet); }
  };
}

/* Bang gan hang cho mot khach. Co hien ca hang MAY GOI Y theo chi tieu de
   quan ly doi chieu, nhung KHONG tu doi - len hang la quyet dinh cua
   nguoi, khong phai cua may. */
async function khSheetHang(ma, hangs, all) {
  var x = all.filter(function (y) { return y.ma === ma; })[0] || {};
  var gy = {};
  try { gy = await api('vagabond.khach_hang.goi_y_hang', { khach: ma }); } catch (e) { }
  var ov = document.createElement('div'); ov.className = 'sh';
  var box = document.createElement('div'); box.className = 'shb';
  var html = '<div class="shh"><b>' + h(x.ten || ma) + '</b><div class="x">&times;</div></div>' +
    '<div style="padding:4px 14px calc(env(safe-area-inset-bottom,0px) + 14px)">' +
    '<div style="font-size:12.5px;color:#6b7280;margin-bottom:10px">' +
    h(x.nhom || 'chưa gắn nhóm') + ' · đã chi <b>' + money(x.tien) + ' đ</b> qua ' + x.so_don + ' hoá đơn' +
    (x.gan_nhat ? ' · gần nhất ' + posNgayVn(x.gan_nhat) : '') + '</div>';
  if (gy && gy.hang) {
    html += '<div style="background:#ecfeff;border:1.5px solid #7fe5f6;border-radius:9px;padding:9px 11px;font-size:12.5px;color:#0b7c93;margin-bottom:10px">' +
      'Theo chi tiêu ' + money(gy.tien) + ' đ trong ' + (gy.so_thang || 12) + ' tháng, khách này <b>đủ điều kiện hạng ' + h(gy.hang) + '</b>.</div>';
  }
  html += '<div style="font-size:12.5px;color:#6b7280;font-weight:700;margin-bottom:7px">GẮN HẠNG</div>' +
    '<div style="display:flex;flex-wrap:wrap;gap:7px">' +
    hangs.map(function (hg) {
      return posChipNut('data-sethang="' + h(hg.name) + '"',
        hangChipAnh(hg, 16) + h(hg.ten_hang) + (hg.giam_gia ? ' −' + money(hg.giam_gia) + '%' : ''), x.hang === hg.name);
    }).join('') +
    (x.hang ? posChipNut('data-sethang=""', '✕ Bỏ hạng', false, 1) : '') +
    '</div>';
  var mt = hangs.filter(function (hg) { return (hg.mo_ta || '').trim(); });
  if (mt.length) {
    html += '<div style="margin-top:14px;font-size:12px;color:#98a2b3;line-height:1.6">' +
      mt.map(function (hg) { return '<b>' + h(hg.ten_hang) + ':</b> ' + h(hg.mo_ta); }).join('<br>') + '</div>';
  }
  html += '</div>';
  box.innerHTML = html;
  ov.appendChild(box); document.body.appendChild(ov);
  function dong() { ov.remove(); }
  ov.onclick = function (e) { if (e.target === ov) dong(); };
  box.querySelector('.x').onclick = dong;
  box.addEventListener('click', async function (e) {
    var t = e.target.closest('[data-sethang]'); if (!t) return;
    var hg = t.getAttribute('data-sethang');
    busy(true);
    try {
      await api('vagabond.khach_hang.dat_hang', { khach: ma, hang: hg });
      busy(false); dong();
      toast(hg ? 'Đã xếp ' + (x.ten || ma) + ' vào hạng ' + hg : 'Đã bỏ hạng của ' + (x.ten || ma));
      go(scrKhachHang, true);
    } catch (er) { busy(false); toast((er && er.message) || 'Không đặt được hạng', 4000); }
  });
}

/* ---------- Chot ca: cong so cuoi ca cua MOT quay (anh Viet 09/08/2026) ----------
   Tien mat phai co trong ket, CK doi voi SePay da ve, tam tinh con treo,
   bill chua ghi so - lech la thay ngay truoc khi giao ca. */
async function scrPosChotCa() {
  if (!posQuay) return go(scrPosChonQuay, true);
  frame('Chốt ca · ' + (posQuay.ma || ''), '<div class="emp"><div class="e1">⏳</div><div>Đang cộng sổ ca hôm nay...</div></div>');
  var k;
  try { k = await api('vagabond.ban_hang.pos_chot_ca', { quay: posQuay.ma || '', ngay: posDsNgay || today() }); }
  catch (e) { frame('Chốt ca · ' + (posQuay.ma || ''), '<div class="emp"><div class="e1">⚠️</div><div>' + h((e && e.message) || 'Không tải được') + '</div></div>'); return; }
  var dRow = function (nhan, tien, phu, mau) {
    return '<div style="display:flex;justify-content:space-between;align-items:center;padding:8px 0;border-bottom:1px solid #f0f2f6">' +
      '<span style="flex:1;min-width:0">' + nhan + (phu ? '<div style="font-size:12px;color:#98a2b3">' + phu + '</div>' : '') + '</span>' +
      '<b style="white-space:nowrap;margin-left:8px' + (mau ? ';color:' + mau : '') + '">' + money(tien) + ' đ</b></div>';
  };
  var html = '<div class="card" style="padding:12px 14px"><b>Ca ngày ' + h(k.ngay || today()) + ' · quầy ' + h(k.quay || '') + '</b>' +
    '<div style="font-size:12px;color:#98a2b3">' + (k.tong_bill || 0) + ' hoá đơn doanh thu · tổng ' + money(k.tong_tien || 0) + ' đ</div></div>';
  html += '<div class="sec">Tiền theo phương thức</div><div class="card" style="padding:6px 14px">';
  (k.pt || []).forEach(function (p) {
    var laTm = p.pt === 'Tiền mặt';
    html += dRow((laTm ? '💵 ' : '') + h(p.pt) + ' · ' + p.so + ' hoá đơn', p.tien,
      laTm ? 'PHẢI CÓ ĐỦ TRONG KÉT khi giao ca' : '', laTm ? '#b45309' : '');
  });
  if (!(k.pt || []).length) html += '<div style="padding:16px 0;color:#98a2b3;text-align:center">Chưa có hoá đơn doanh thu nào.</div>';
  html += '</div>';
  /* Tien CHUA nam trong ket luc giao ca: Grab Dine-Out Grab giu den T+1,
     Cong no khach si con thieu. Tach hin ra de thu ngan dem tien mat khong
     bi lech va quan ly biet con bao nhieu phai di doi (anh Viet 10/08/2026). */
  var cv = k.chua_ve || { so: 0, tien: 0, dong: [] };
  if (cv.so) {
    html += '<div class="sec">Tiền chưa về két</div><div class="card" style="padding:6px 14px;border:1.5px solid #fcd34d;background:#fffbeb">';
    (cv.dong || []).forEach(function (p) {
      html += dRow('⏳ ' + h(p.pt) + ' · ' + p.so + ' hoá đơn', p.tien,
        p.pt === 'Công nợ' ? 'khách sỉ gom hoá đơn, theo dõi ở Công nợ phải thu' : 'Grab giữ tiền, chuyển về tiệm ngày T+1', '#b45309');
    });
    html += dRow('<b>Cộng chưa về</b>', cv.tien, 'KHÔNG đếm số này trong két tiền mặt', '#b45309');
    html += '</div>';
  }
  html += '<div class="sec">Đối soát chuyển khoản (SePay)</div><div class="card" style="padding:6px 14px">' +
    dRow('✅ SePay đã nhận', k.ck_ve || 0, 'khớp theo mã hoá đơn VGB trong nội dung CK', '#0f766e');
  (k.ck_thieu || []).forEach(function (c) {
    html += dRow('⚠ ' + h(c.bill) + ' còn thiếu', c.thieu, c.nhieu_ma ? 'khách ghi hai mã trong một lần chuyển, đối soát tay' : 'kiểm với khách / SePay trước khi ghi sổ', '#b91c1c');
  });
  if (!(k.ck_thieu || []).length) html += '<div style="padding:8px 0;color:#15803d;font-size:13px">Không hoá đơn chuyển khoản nào thiếu tiền 👍</div>';
  html += '</div>';
  var tt = k.tam_tinh || { so: 0, tien: 0 };
  var tRow = function (nhan, gia, mau, phu) {
    return '<div style="display:flex;justify-content:space-between;align-items:center;padding:8px 0;border-bottom:1px solid #f0f2f6">' +
      '<span style="flex:1;min-width:0">' + nhan + (phu ? '<div style="font-size:12px;color:#98a2b3">' + phu + '</div>' : '') + '</span>' +
      '<b style="white-space:nowrap;margin-left:8px' + (mau ? ';color:' + mau : '') + '">' + gia + '</b></div>';
  };
  html += '<div class="sec">Sổ sách trước khi giao ca</div><div class="card" style="padding:6px 14px">' +
    tRow('📒 Đã ghi sổ', (k.da_ghi || 0) + ' hoá đơn', '') +
    tRow('📄 Chưa ghi sổ', (k.chua_ghi || 0) + ' hoá đơn', k.chua_ghi ? '#b91c1c' : '#15803d', k.chua_ghi ? 'vào Hoá đơn hôm nay ghi sổ hết rồi hãy chốt ca' : '') +
    tRow('🕐 Tạm tính còn treo', tt.so + ' hoá đơn · ' + money(tt.tien) + ' đ', tt.so ? '#c2410c' : '#15803d') + '</div>';
  frame('Chốt ca · ' + (posQuay.ma || ''), html, { footer: '<button class="btn" id="ccIn">🖨 In bảng chốt ca</button>' });
  document.getElementById('ccIn').onclick = function () { posInChotCa(k); };
}

function posInChotCa(k) {
  var w = window.open('', '_blank');
  if (!w) return toast('Trình duyệt chặn cửa sổ in. Cho phép popup rồi bấm lại.', 4000);
  var gio = new Date();
  var hs = function (n) { return (n < 10 ? '0' : '') + n; };
  var lucIn = hs(gio.getHours()) + ':' + hs(gio.getMinutes()) + ' ' + hs(gio.getDate()) + '/' + hs(gio.getMonth() + 1) + '/' + gio.getFullYear();
  var dd = function (a, b) { return '<div class="d"><span>' + a + '</span><b>' + b + '</b></div>'; };
  var tt = k.tam_tinh || { so: 0, tien: 0 };
  var thanPt = (k.pt || []).map(function (p) { return dd(h(p.pt) + ' (' + p.so + ' hoá đơn)', money(p.tien) + ' đ'); }).join('');
  var thanThieu = (k.ck_thieu || []).map(function (c) { return dd('Thiếu ' + h(c.bill) + (c.nhieu_ma ? ' (CK ghi hai mã)' : ''), money(c.thieu) + ' đ'); }).join('');
  w.document.write('<html><head><meta charset="utf-8"><title>Chốt ca ' + h(k.quay || '') + '</title><style>' +
    '@page{size:' + inKho('chot_ca').css + ';margin:0}*{margin:0;padding:0;box-sizing:border-box}' +
    'body{width:' + inKho('chot_ca').rong + 'mm;margin:0 auto;font-family:Arial,sans-serif;font-size:11.5px;color:#000;padding:4mm 0 6mm}' +
    'h1{font-size:14px;text-align:center;letter-spacing:.08em}' +
    '.ph{text-align:center;font-size:10.5px;margin-bottom:2mm;line-height:1.5}' +
    'hr{border:0;border-top:1px dashed #000;margin:2mm 0}' +
    '.d{display:flex;justify-content:space-between;padding:.6mm 0}' +
    '.s{font-weight:bold;margin-top:1.5mm}' +
    '</style></head><body>' +
    '<h1>BẢNG CHỐT CA</h1>' +
    '<div class="ph">' + h((posQuay && posQuay.ten) || k.quay || '') + '<br>Ngày ' + h(k.ngay || '') + ' · in lúc ' + lucIn + '<br>Người chốt: ' + h(S.me.full_name || String(S.user).split('@')[0]) + '</div>' +
    '<hr><div class="s">TIỀN THEO PHƯƠNG THỨC</div>' + (thanPt || dd('Chưa có hoá đơn', '')) +
    '<hr><div class="s">ĐỐI SOÁT CHUYỂN KHOẢN</div>' +
    dd('SePay đã nhận', money(k.ck_ve || 0) + ' đ') + (thanThieu || dd('Không hoá đơn nào thiếu', '&#10003;')) +
    '<hr><div class="s">SỔ SÁCH</div>' +
    dd('Đã ghi sổ', (k.da_ghi || 0) + ' hoá đơn') + dd('Chưa ghi sổ', (k.chua_ghi || 0) + ' hoá đơn') +
    dd('Tạm tính còn treo', tt.so + ' hoá đơn · ' + money(tt.tien) + ' đ') +
    '<hr>' + dd('TỔNG DOANH THU', money(k.tong_tien || 0) + ' đ') +
    '<div style="margin-top:6mm;display:flex;justify-content:space-between;font-size:10.5px;text-align:center"><span>Người giao ca<br><br><br>____________</span><span>Người nhận ca<br><br><br>____________</span></div>' +
    '<script>window.onload=function(){setTimeout(function(){window.print()},900)}<' + '/script>' +
    '</body></html>');
  w.document.close();
}

/* ---------- Hop dong Event: catering, teabreak, banh thiet ke ---------- */
var hdLoc = null;
/* CHIP LOC MAN DANH SACH HOP DONG (anh Viet chot 28/08/2026)

   Hai hang chip thay cho mot nut tha xuong. Hang tren loc theo trang
   thai, hang duoi loc theo VIEC CON TON. Truoc do sales phai mo tung to
   moi biet to nao chua co nguoi ky, to nao chua xuat hoa don, to nao
   khach con no.

   `hdViec` la bo loc viec ton, doc lap voi `hdLoc` la bo loc trang thai.
   Hai cai chay cung luc duoc: dang thuc hien VA con no. */
var hdViec = '';

/* Mot chip loc viec ton chi dem trong nhung to CON SONG. Bang nay phai
   khop voi TT_CON_SONG ben `hop_dong.py`, va may chu la noi dem that -
   ben nay chi loc lai danh sach dang bay. */
function hdViecKhop(r, viec) {
  if (!viec) return true;
  var song = ['Nhap', 'Da gui khach', 'Dang thuong thao', 'Dang thuc hien'];
  var tt = String(r.trang_thai || '');
  var la_song = song.indexOf(tt) >= 0 ||
    ['Nháp', 'Đã gửi khách', 'Đang thương thảo', 'Đang thực hiện'].indexOf(tt) >= 0;
  if (!la_song) return false;
  return locQua(viec, function (k) { return hdMotViec(r, k); });
}
function hdMotViec(r, viec) {
  if (viec === 'con_no') return Number(r.con_no || 0) > 0;
  if (viec === 'chua_hoa_don') return !(Number(r.so_hd_chot || 0) + Number(r.so_hd_nhap || 0));
  if (viec === 'sap_toi') return r.con_ngay !== null && r.con_ngay !== undefined && Number(r.con_ngay) >= 0 && Number(r.con_ngay) <= 7;
  if (viec === 'chua_nguoi_ky') return !Number(r.co_nguoi_ky || 0);
  if (viec === 'chua_ban_chot') return !Number(r.co_ban_chot || 0);
  return true;
}

function hdChip(nhan, dem, dang, ma, kieu) {
  var mau = dang
    ? 'background:#50DBF2;border-color:#50DBF2;color:#04303A'
    : (kieu === 'viec'
      ? 'background:#fffbeb;border-color:#fde68a;color:#92400e'
      : 'background:#fff;border-color:#e5e7eb;color:#4b5563');
  return '<button class="posc' + (dang ? ' posc-on' : '') + '" data-hd' + kieu + '="' + h(ma) + '" ' +
    'style="margin:0;width:auto;flex:none;white-space:nowrap;padding:5px 12px;font-size:12.5px;' +
    'border-radius:999px;font-weight:700;' + mau + '">' + h(nhan) +
    (dem === null || dem === undefined ? '' : ' <span style="opacity:.72;font-weight:500">' + dem + '</span>') +
    '</button>';
}

/* Toi da BA chip mot dong. Nhieu hon la thanh mot mang mau khong ai doc.
   Thu tu co dinh: trang thai, roi tien, roi canh bao - hai lan mo man
   luon thay cung mot thu tu. */
function hdChipDong(r) {
  var o = [];
  var x = function (t, n, m) {
    return '<span style="display:inline-block;border-radius:999px;padding:2px 9px;font-size:11.5px;' +
      'font-weight:700;margin-right:6px;border:1px solid ' + n + ';background:' + m + ';color:' + n + '">' + h(t) + '</span>';
  };
  var XANH = '#166534', XANH_N = '#f0fdf4', CAM = '#b45309', CAM_N = '#fffbeb', DO = '#b3261e', DO_N = '#fef2f2';
  var xong = ['Hoàn tất', 'Đã thanh lý', 'Hoan tat', 'Da thanh ly'].indexOf(String(r.trang_thai)) >= 0;
  o.push(x(r.nhan || r.trang_thai, xong ? XANH : CAM, xong ? XANH_N : CAM_N));
  var no = Number(r.con_no || 0), thu = Number(r.da_thu || 0);
  if (no > 0) o.push(x('Còn nợ ' + money(no), CAM, CAM_N));
  else if (thu > 0) o.push(x('Đã thu đủ', XANH, XANH_N));
  var cn = r.con_ngay;
  if (cn !== null && cn !== undefined && Number(cn) >= 0 && Number(cn) <= 7 && !xong) {
    /* Su kien con duoi ba ngay ma tien chua ve la do: luc do khong con
       thoi gian doi khach chuyen nua. */
    var gap = Number(cn) <= 3 && no > 0;
    o.push(x(Number(cn) === 0 ? 'Sự kiện hôm nay' : 'Còn ' + cn + ' ngày', gap ? DO : CAM, gap ? DO_N : CAM_N));
  } else if (!Number(r.co_nguoi_ky || 0) && !xong) {
    o.push(x('Chưa có người ký', CAM, CAM_N));
  }
  return o.slice(0, 3).join('');
}

async function scrHopDong() {
  frame('Hợp đồng Event', '<div class="emp"><div class="e1">⏳</div><div>Đang tải hợp đồng...</div></div>');
  var kq;
  try { kq = await api('vagabond.hop_dong.danh_sach', hdLoc ? { trang_thai: hdLoc } : {}); }
  catch (e) { frame('Hợp đồng Event', '<div class="emp"><div class="e1">⚠️</div><div>' + h((e && e.message) || 'Không tải được') + '</div></div>'); return; }
  var ds = (kq && kq.rows) || [];
  var dem = (kq && kq.dem) || {};

  var tt = [
    ['', 'Tất cả', dem.tat_ca],
    ['Nháp', 'Nháp', dem['Nháp']],
    ['Đã gửi khách', 'Đã gửi khách', dem['Đã gửi khách']],
    ['Đang thương thảo', 'Đang thương thảo', dem['Đang thương thảo']],
    ['Đang thực hiện', 'Đang thực hiện', dem['Đang thực hiện']],
    ['Hoàn tất', 'Hoàn tất', dem['Hoàn tất']],
    ['Đã thanh lý', 'Đã thanh lý', dem['Đã thanh lý']],
    ['Huỷ', 'Huỷ', dem['Huỷ']]
  ];
  var hTt = '', hViec = '';
  tt.forEach(function (o) {
    if (o[0] && !o[2]) return;
    hTt += hdChip(o[1], o[2] || 0, (hdLoc || '') === o[0], o[0], 'tt');
  });

  /* Chip nao dem ra 0 thi tu an. Bay mot hang chip rong la bat sales doc
     mot dong khong noi gi. */
  var viec = [
    ['con_no', '💰 Còn nợ', dem.con_no],
    ['chua_hoa_don', '🧾 Chưa xuất hoá đơn', dem.chua_hoa_don],
    ['sap_toi', '📅 Sự kiện trong 7 ngày', dem.sap_toi],
    ['chua_nguoi_ky', '✍️ Chưa có người ký', dem.chua_nguoi_ky],
    ['chua_ban_chot', '📎 Chưa có bản chốt', dem.chua_ban_chot]
  ].filter(function (o) { return Number(o[2] || 0) > 0; });
  viec.forEach(function (o) { hViec += hdChip(o[1], o[2], hdViec === o[0], o[0], 'viec'); });
  var html = locGonThe([{ ten: 'Trạng thái', tap: hdLoc || '', html: kmHangChip(hTt) }, { ten: 'Việc cần làm', chon: 1, tap: hdViec, html: hViec && kmHangChip(hViec) }]);

  var loc = ds.filter(function (r) { return hdViecKhop(r, hdViec); });
  html += '<div class="sec">' + loc.length + ' hợp đồng · bấm vào để xem chi tiết</div><div class="card">';
  if (!loc.length) {
    html += '<div class="emp" style="padding:24px"><div class="e1">📑</div><div>' +
      (hdViec || hdLoc ? 'Không có hợp đồng nào khớp bộ lọc đang chọn.' : 'Chưa có hợp đồng nào. Bấm dấu ➕ để tạo.') +
      '</div></div>';
  }
  var HDICON = {
    'Nháp': '📝', 'Đã gửi khách': '📧', 'Đang thương thảo': '✏️',
    'Đang thực hiện': '🚚', 'Hoàn tất': '✅', 'Đã thanh lý': '🧾', 'Huỷ': '⛔'
  };
  loc.forEach(function (r) {
    html += '<div class="hub" data-hd="' + h(r.name) + '"><div class="hi">' + (HDICON[r.trang_thai] || '📑') + '</div>' +
      '<div class="ht"><div class="h1">' + h(r.ten) + '</div>' +
      '<div class="h2">' + h(r.so_hop_dong || r.name) + (r.khach_hang ? ' · ' + h(r.khach_hang) : '') +
      ' · ' + money(r.gia_tri) + ' đ</div>' +
      '<div style="margin-top:4px">' + hdChipDong(r) + '</div></div></div>';
  });
  html += '</div>';
  var b = frame('Hợp đồng Event', html, { action: '➕', onAction: function () { go(scrHdTao); } });
  b.addEventListener('click', function (e) {
    var c = e.target.closest('[data-hdtt],[data-hdviec]');
    if (c) {
      if (c.hasAttribute('data-hdtt')) hdLoc = c.getAttribute('data-hdtt') || null;
      else { var pp = c.getAttribute('data-hdviec'); hdViec = hdViec === pp ? '' : pp; }
      return go(scrHopDong, true);
    }
    var r = e.target.closest('[data-hd]'); if (!r) return;
    var nm = r.getAttribute('data-hd');
    go(function () { return scrHdView(nm); });
  });
}

async function scrHdView(name) {
  frame('Chi tiết hợp đồng', '<div class="emp"><div class="e1">⏳</div></div>');
  var d;
  try { d = await api('vagabond.hop_dong.chi_tiet', { name: name }); }
  catch (e) { frame('Chi tiết hợp đồng', '<div class="emp"><div class="e1">⚠️</div><div>' + h((e && e.message) || 'Không đọc được') + '</div></div>'); return; }
  var hd = d.hop_dong;
  var vn = function (s) { var p = String(s || '').split('-'); return p.length === 3 ? p[2] + '/' + p[1] + '/' + p[0] : (s || ''); };
  var html = '<div class="card" style="padding:12px 14px;line-height:1.7">' +
    '<div style="display:flex;justify-content:space-between;gap:8px;align-items:center"><b style="flex:1">' + h(hd.ten) + '</b><button class="btn gh" id="hdTt" style="margin:0;padding:4px 10px;font-size:13px;width:auto;flex:none;white-space:nowrap">' + h(hd.trang_thai) + ' ▾</button></div>' +
    '<div style="color:#6b7280;font-size:13px">' + h(hd.name) + (hd.so_hop_dong ? ' · Số HĐ: <b>' + h(hd.so_hop_dong) + '</b>' : '') + '</div>' +
    '<div style="font-size:13px">' + h(hd.loai || '') + (hd.khach_hang ? ' · ' + h(hd.khach_hang) : '') + '</div>' +
    ((hd.ngay_ky || hd.ngay_su_kien) ? '<div style="font-size:13px">' + (hd.ngay_ky ? 'Ký ' + vn(hd.ngay_ky) : '') + (hd.ngay_su_kien ? ' · Sự kiện ' + vn(hd.ngay_su_kien) : '') + '</div>' : '') +
    (hd.mo_ta ? '<div style="font-size:13px;color:#6b7280;white-space:pre-wrap;margin-top:4px">' + h(hd.mo_ta) + '</div>' : '') +
    '</div>';
  html += '<div class="card" style="padding:12px 14px">' +
    '<div style="display:flex;justify-content:space-between"><span>Giá trị hợp đồng</span><b>' + money(hd.gia_tri) + ' đ</b></div>' +
    '<div style="display:flex;justify-content:space-between;margin-top:6px"><span>Đã xuất hoá đơn</span><b>' + money(d.da_xuat) + ' đ · ' + d.so_hd_chot + ' chốt' + (d.so_hd_nhap ? ' + ' + d.so_hd_nhap + ' nháp' : '') + '</b></div>' +
    '<div style="display:flex;justify-content:space-between;margin-top:6px"><span>Đã thu</span><b style="color:#0a8a4a">' + money(d.da_thu) + ' đ</b></div>' +
    '<div style="display:flex;justify-content:space-between;margin-top:6px"><span>Còn phải thu</span><b style="color:#b3261e">' + money(d.con_no) + ' đ</b></div></div>';
  html += hdKhoiThuongThao(hd, d);
  html += '<div class="sec">Hoá đơn thuộc hợp đồng · bấm vào để xem hoặc gỡ</div><div class="card">';
  if (!d.hoa_don.length) html += '<div class="emp" style="padding:20px"><div class="e1">🧾</div><div>Chưa gắn hoá đơn nào.</div></div>';
  d.hoa_don.forEach(function (r) {
    html += '<div class="hub" data-si="' + h(r.name) + '"><div class="hi">' + (r.docstatus === 1 ? '✅' : '📝') + '</div>' +
      '<div class="ht"><div class="h1">' + h(r.name) + '</div><div class="h2">' + vn(r.posting_date) + ' · ' + h(r.customer_name || '') + '</div></div>' +
      '<b style="white-space:nowrap;font-size:13px">' + money(r.grand_total) + '</b></div>';
  });
  html += '</div>';
  /* ---- Khoi hop dong phap ly (anh Viet 18/08/2026) ----
     Chi hien khi hop dong co goc la mot to bao gia da chot: to phap ly lay
     tung dong hang tu do ra, va bao gia cung chinh la Phu luc 01. Hop dong
     go tay khong co goc thi khong bay nut ra roi bam vao chi de nhan cau
     bao loi. */
  if (hd.bao_gia) {
    html += '<div class="sec">Hợp đồng pháp lý</div><div class="card" style="padding:12px 14px;line-height:1.7">' +
      '<div style="font-size:13px">Lập từ báo giá <b>' + h(hd.bao_gia) + '</b>, tờ này được đính kèm làm <b>Phụ lục 01</b> trong cùng tệp PDF.</div>' +
      (hd.ten_khach ? '<div style="font-size:13px;margin-top:4px">Bên A: <b>' + h(hd.ten_khach) + '</b>' + (hd.ma_so_thue ? ' · MST ' + h(hd.ma_so_thue) : '') + '</div>' : '') +
      (hd.dai_dien ? '<div style="font-size:13px">Đại diện: ' + h(hd.dai_dien) + (hd.chuc_vu ? ' - ' + h(hd.chuc_vu) : '') + '</div>' : '') +
      (hd.email ? '<div style="font-size:13px">Email nhận hợp đồng: ' + h(hd.email) + '</div>' : '<div style="font-size:12.5px;color:#b3261e">Chưa có email bên A, chưa gửi thư được.</div>') +
      (hd.dat_coc_pt ? '<div style="font-size:13px">Điều 2 chia hai đợt: đợt 1 ' + hd.dat_coc_pt + '% (' + money(hd.dat_coc_tien) + ' đ), đợt 2 phần còn lại.</div>'
                     : '<div style="font-size:13px">Điều 2: thanh toán một lần 100% trước khi giao.</div>') +
      /* Hai dong duoi day la hai cho anh Viet bat loi hom 18/08/2026: khoi
         chu ky in ra ten Sales, va phu luc dinh kem la ban may dung chu
         khong phai ban khach da ky. Bay thang len man chi tiet de nhin mot
         cai la biet to nay da du dieu kien gui khach chua. */
      '<div style="font-size:13px;margin-top:6px">Người ký: ' +
        (hd.nguoi_ky_a ? '<b>' + h(hd.nguoi_ky_a) + '</b>' + (hd.chuc_vu_ky_a ? ' (' + h(hd.chuc_vu_ky_a) + ')' : '') : '<span style="color:#b3261e">bên A còn trống</span>') +
        ' · ' +
        (hd.nguoi_ky_b ? '<b>' + h(hd.nguoi_ky_b) + '</b>' + (hd.chuc_vu_ky_b ? ' (' + h(hd.chuc_vu_ky_b) + ')' : '') : '<span style="color:#b3261e">bên B còn trống</span>') +
      '</div>' +
      (hd.phu_luc_scan
        ? '<div style="font-size:13px;color:#0a6b3a">Phụ lục 01: đã đính kèm bản khách ký, bấm để xem <a href="' + h(hd.phu_luc_scan) + '" target="_blank">tệp</a>.</div>'
        : '<div style="font-size:13px;color:#b3261e">Phụ lục 01: chưa có bản khách ký, đang ghép bản báo giá do máy dựng.</div>') +
      '<div style="display:flex;gap:8px;margin-top:10px">' +
      '<button class="btn gh" id="hdSuaKy" style="margin:0;flex:1;padding:8px 10px;font-size:13px">✍️ Người ký</button>' +
      '<button class="btn gh" id="hdScan" style="margin:0;flex:1.4;padding:8px 10px;font-size:13px">📎 ' + (hd.phu_luc_scan ? 'Đổi bản scan' : 'Đính kèm bản scan') + '</button>' +
      (hd.phu_luc_scan ? '<button class="btn gh" id="hdScanGo" style="margin:0;flex:0.7;padding:8px 10px;font-size:13px">Gỡ</button>' : '') +
      '</div>' +
      '<div style="display:flex;gap:8px;margin-top:8px">' +
      (hd.tep_hop_dong_chot
        /* Đã có bản hai bên chốt: nút Xuất PDF tự sinh TẮT hẳn, không phải
           chỉ mờ đi. Máy chủ cũng chặn đường đó, nên có mở công cụ nhà phát
           triển gọi tay cũng không ra tờ máy tự sinh. */
        ? '<button class="btn gh" id="hdXem" style="margin:0;flex:1;padding:8px 10px;font-size:13px">👁 Xem bản máy dựng</button>' +
          '<button class="btn gh" id="hdTaiChot" style="margin:0;flex:1.3;padding:8px 10px;font-size:13px">📄 Tải bản đã chốt</button>' +
          '<button class="btn" id="hdMail" style="margin:0;flex:1.2;padding:8px 10px;font-size:13px">📧 Gửi Email</button>'
        : '<button class="btn gh" id="hdXem" style="margin:0;flex:1;padding:8px 10px;font-size:13px">👁 Xem trước</button>' +
          '<button class="btn gh" id="hdPdf" style="margin:0;flex:1;padding:8px 10px;font-size:13px">📄 Xuất PDF</button>' +
          '<button class="btn" id="hdMail" style="margin:0;flex:1.2;padding:8px 10px;font-size:13px">📧 Gửi Email</button>') +
      '</div>' +
      hdKhoiBanChot(hd) +
      '<input type="file" id="hdScanTep" accept="image/*,application/pdf" style="display:none">' +
      '<input type="file" id="hdChotTep" accept="application/pdf" style="display:none">' +
      '</div>';
  }
  html += hdKhoiThuTien(hd, d);
  html += hdKhoiLichSu(d);
  var b = frame('Chi tiết hợp đồng', html, { footer: '<button class="btn" id="hdGan">🔗 Gắn hoá đơn vào hợp đồng</button>' });
  hdGanNutThuTien(hd, d);
  var nXem = document.getElementById('hdXem');
  if (nXem) nXem.onclick = async function () {
    busy(true);
    try {
      var ht = await api('vagabond.hop_dong_pdf.xem_truoc', { name: name });
      busy(false);
      var hop = hopKhung('Hợp đồng ' + (hd.so_hop_dong || name),
        '<div style="background:#fff;padding:4px;overflow-x:auto;-webkit-overflow-scrolling:touch"><div style="width:180mm">' + ht + '</div></div>',
        '<button class="btn" id="hdXemDong" style="margin:0;flex:1">Đóng</button>');
      hop.box.querySelector('.x').onclick = hop.dong;
      hop.box.querySelector('#hdXemDong').onclick = hop.dong;
    } catch (e) { busy(false); baoTin((e && e.message) || 'Không dựng được tờ hợp đồng'); }
  };
  var nPdf = document.getElementById('hdPdf');
  if (nPdf) nPdf.onclick = async function () {
    busy(true);
    try {
      var fl = await api('vagabond.hop_dong_pdf.xuat_pdf', { name: name });
      busy(false); bcTaiVe(fl.ten_file, fl.b64, fl.kieu);
      toast('Đã tải ' + fl.ten_file + ' (đã gồm Phụ lục 01)', 4500);
    } catch (e) { busy(false); baoTin((e && e.message) || 'Xuất PDF lỗi'); }
  };
  var nMail = document.getElementById('hdMail');
  if (nMail) nMail.onclick = function () { hdGuiMail(hd); };
  hdGanNutDieuChinh(hd, d, name);
  var nSuaKy = document.getElementById('hdSuaKy');
  if (nSuaKy) nSuaKy.onclick = async function () {
    if (!await hdFormNguoiKy(hd)) return;
    go(function () { return scrHdView(name); }, true);
  };
  var nScan = document.getElementById('hdScan');
  var oScan = document.getElementById('hdScanTep');
  if (nScan) nScan.onclick = function () { oScan.click(); };
  if (oScan) oScan.onchange = async function () {
    var t = oScan.files && oScan.files[0];
    if (!t) return;
    if (t.size > 12 * 1024 * 1024) {
      oScan.value = '';
      return baoTin('Tệp nặng ' + Math.round(t.size / 1048576) + ' MB, quá 12 MB nên máy không nhận. Vui lòng chụp lại ở chế độ thường hoặc nén bớt rồi chọn lại.', 'Tệp quá nặng');
    }
    busy(true);
    try { await bgTaiPhuLuc(name, t); }
    catch (e) { busy(false); return baoTin((e && e.message) || 'Không tải được bản scan lên. Anh chị thử lại, hoặc chụp lại ảnh nhẹ hơn.'); }
    busy(false); toast('Đã đính kèm bản scan làm Phụ lục 01', 3500);
    go(function () { return scrHdView(name); }, true);
  };
  var nScanGo = document.getElementById('hdScanGo');
  if (nScanGo) nScanGo.onclick = async function () {
    if (!await hoiCo('Gỡ bản scan phụ lục',
      'Gỡ ra thì PDF hợp đồng quay lại ghép bản báo giá do máy dựng, bản đó chưa có chữ ký hai bên. Tệp vẫn nằm trong kho tệp chứ không bị xoá.',
      'Gỡ ra', true)) return;
    busy(true);
    try { await api('vagabond.hop_dong.go_phu_luc_scan', { name: name }); }
    catch (e) { busy(false); return baoTin((e && e.message) || 'Không gỡ được'); }
    busy(false); go(function () { return scrHdView(name); }, true);
  };
  document.getElementById('hdTt').onclick = function () {
    /* CỐ Ý không bày "Đang thương thảo" ở đây: vào thương thảo phải qua nút
       Điều chỉnh (đường đó bắt ghi lý do và chụp lại bản gốc), ra thì phải
       qua Chốt điều chỉnh hoặc Đóng thương thảo (hai đường đó sinh phiên
       bản và trả về đúng trạng thái cũ). Máy chủ cũng chặn, đây chỉ là để
       màn hình không mời người ta đi đường vòng. */
    if (hd.trang_thai === 'Đang thương thảo') {
      return baoTin('Hợp đồng đang thương thảo nên không đổi trạng thái tay được. ' +
        'Bấm Chốt điều chỉnh để ghi lại bản mới, hoặc Đóng thương thảo nếu khách ' +
        'thôi không sửa nữa.', 'Đang thương thảo');
    }
    sheet('Đổi trạng thái', ['Nháp', 'Đã gửi khách', 'Đang thực hiện', 'Hoàn tất', 'Đã thanh lý', 'Huỷ'].map(function (t) { return { value: t, label: t, icon: '📌' }; }), hd.trang_thai, async function (o) {
      busy(true);
      try { await api('vagabond.hop_dong.doi_trang_thai', { name: name, trang_thai: o.value }); busy(false); }
      catch (e) { busy(false); baoTin((e && e.message) || 'Lỗi'); }
      go(function () { return scrHdView(name); }, true);
    });
  };
  /* Ô TÌM ĐẨY XUỐNG MÁY CHỦ, không lọc trong danh sách đã tải.

     Ngày 04/09/2026 có 18.711 hoá đơn chưa gắn hợp đồng. Bản cũ lấy 60 tờ
     mới nhất rồi để ô tìm của bảng chọn lọc trong 60 tờ đó, nên tờ cần tìm
     gần như không bao giờ nằm trong tay. Nay gõ chữ nào là máy chủ đi tìm
     chữ đó trên số hoá đơn, tên khách, tên và mã số thuế trên hoá đơn VAT. */
  document.getElementById('hdGan').onclick = function () { hdGanHoaDon(name, hd, ''); };
  b.addEventListener('click', function (e) {
    var r = e.target.closest('[data-si]'); if (!r) return;
    var nm = r.getAttribute('data-si');
    sheet('Hoá đơn ' + nm, [
      { value: 'xem', label: 'Xem chi tiết hoá đơn', icon: '👁️' },
      { value: 'go', label: 'Gỡ khỏi hợp đồng', icon: '✂️' }
    ], null, async function (o) {
      if (o.value === 'xem') return go(function () { return scrDsView(nm, false); });
      busy(true);
      try { await api('vagabond.hop_dong.gan_hoa_don', { hop_dong: name, si_name: nm, go: 1 }); busy(false); toast('Đã gỡ ' + nm); }
      catch (e) { busy(false); baoTin((e && e.message) || 'Lỗi'); }
      go(function () { return scrHdView(name); }, true);
    });
  });
}

/* Bảng chọn hoá đơn để gắn vào hợp đồng, có ô tìm chạy trên máy chủ. */
async function hdGanHoaDon(name, hd, tuKhoa) {
  busy(true);
  var cg;
  try {
    cg = await api('vagabond.hop_dong.hoa_don_chua_gan', {
      khach_hang: hd.khach_hang || '', ma_so_thue: hd.ma_so_thue || '', tu_khoa: tuKhoa || ''
    });
  } catch (e) { busy(false); return baoTin((e && e.message) || 'Lỗi'); }
  busy(false);
  var ds = (cg && cg.hoa_don) || [];
  if (!ds.length) {
    return baoTin(tuKhoa
      ? 'Không có hoá đơn nào chưa gắn khớp "' + tuKhoa + '". Thử gõ số hoá đơn, tên khách, hoặc mã số thuế trên hoá đơn VAT.'
      : 'Không có hoá đơn nào chưa gắn trong 180 ngày gần nhất.');
  }
  var muc = ds.map(function (x) {
    return {
      value: x.name,
      /* Tờ xuất VAT cho ai thì phải thấy ngay: hợp đồng mang tên công ty
         còn hoá đơn thường mang tên người đặt hàng, nhìn tên khách không
         thôi là không biết có đúng tờ hay không. */
      label: x.name + ' · ' + (x.customer_name || '') +
        (x.vgb_xhd_ten ? ' · VAT ' + x.vgb_xhd_ten : '') +
        ' · ' + money(x.grand_total) + ' đ',
      icon: x.hop_ly ? '⭐' : (x.docstatus === 1 ? '✅' : '📝')
    };
  });
  /* Bị cắt thì NÓI RA. Im lặng cắt bớt chính là cái làm Loan Anh tìm mãi
     không thấy tờ của mình. */
  if (cg.con_lai > 0) {
    muc.push({ value: '@them', label: '🔎 Còn ' + cg.con_lai + ' hoá đơn nữa - gõ chữ để tìm', icon: '🔎' });
  } else {
    muc.push({ value: '@them', label: '🔎 Tìm hoá đơn khác', icon: '🔎' });
  }
  sheet('Chọn hoá đơn để gắn' + (tuKhoa ? ' · đang tìm "' + tuKhoa + '"' : ''), muc, null, async function (o) {
    if (o.value === '@them') {
      var q = await promptSheet('Gõ số hoá đơn, tên khách hoặc mã số thuế', 'ví dụ HDB-26-09 hoặc dentsu');
      if (q === null) return;
      return hdGanHoaDon(name, hd, String(q || '').trim());
    }
    busy(true);
    try { await api('vagabond.hop_dong.gan_hoa_don', { hop_dong: name, si_name: o.value }); busy(false); toast('Đã gắn ' + o.value); }
    catch (e) { busy(false); return baoTin((e && e.message) || 'Lỗi'); }
    go(function () { return scrHdView(name); }, true);
  }, true);
}

var hdTay = null;
function hdTaoDoc() {
  if (!hdTay) return;
  var g = function (id) { var el = document.getElementById(id); return el ? el.value : ''; };
  hdTay.ten = g('hdtTen'); hdTay.so = g('hdtSo'); hdTay.giatri = g('hdtGiaTri'); hdTay.ngayky = g('hdtNgayKy'); hdTay.ngaysk = g('hdtNgaySk'); hdTay.mota = g('hdtMoTa');
}
async function scrHdTao() {
  if (!hdTay) hdTay = { ten: '', so: '', loai: 'Event - Catering', khach: '', giatri: '', ngayky: today(), ngaysk: '', mota: '' };
  var html = '<div class="card" style="padding:12px 14px;display:grid;gap:10px">' +
    '<input class="tin" id="hdtTen" placeholder="Tên hợp đồng / sự kiện (bắt buộc)" value="' + h(hdTay.ten) + '">' +
    '<input class="tin" id="hdtSo" placeholder="Số hợp đồng (vd 026-022/PYR-VAGABOND)" value="' + h(hdTay.so) + '">' +
    '<div class="hub" data-t="loai" style="padding:10px 0;border:none"><div class="ht"><div class="h2">Loại</div><div class="h1">' + h(hdTay.loai) + '</div></div><span style="color:#c3c8d4">&#8250;</span></div>' +
    '<div class="hub" data-t="khach" style="padding:10px 0;border:none"><div class="ht"><div class="h2">Khách hàng</div><div class="h1">' + h(hdTay.khach || 'Chọn khách...') + '</div></div><span style="color:#c3c8d4">&#8250;</span></div>' +
    '<input class="tin" id="hdtGiaTri" placeholder="Giá trị hợp đồng (đ)" data-oso="tien" inputmode="numeric" value="' + h(hdTay.giatri) + '">' +
    '</div>';
  html += '<div class="sec">Ngày</div><div class="card" style="padding:12px 14px;display:grid;gap:10px">' +
    '<div style="display:flex;flex-direction:row;align-items:center;gap:10px"><span style="width:90px">Ngày ký</span><input type="date" class="hin" id="hdtNgayKy" value="' + h(hdTay.ngayky) + '" style="flex:1;margin:0"></div>' +
    '<div style="display:flex;flex-direction:row;align-items:center;gap:10px"><span style="width:90px">Sự kiện</span><input type="date" class="hin" id="hdtNgaySk" value="' + h(hdTay.ngaysk) + '" style="flex:1;margin:0"></div></div>';
  html += '<div class="sec">Nội dung (đúng câu chữ hợp đồng, dùng cho hoá đơn)</div><div class="card" style="padding:12px 14px">' +
    '<textarea class="tin" id="hdtMoTa" rows="3" placeholder="Vd: Cung cấp gói tea break 120 khách theo hợp đồng số...">' + h(hdTay.mota) + '</textarea></div>';
  var b = frame('Tạo hợp đồng', html, { footer: '<button class="btn" id="hdtLuu">Lưu hợp đồng</button>' });
  b.addEventListener('click', async function (e) {
    if (e.target.closest('[data-t="loai"]')) {
      hdTaoDoc();
      return sheet('Loại hợp đồng', ['Event - Catering', 'Teabreak', 'Bánh thiết kế', 'B2B sỉ', 'Khác'].map(function (t) { return { value: t, label: t, icon: '📑' }; }), hdTay.loai, function (o) { hdTay.loai = o.value; go(scrHdTao, true); });
    }
    if (e.target.closest('[data-t="khach"]')) {
      hdTaoDoc(); busy(true);
      var kh;
      try { kh = await getList('Customer', { fields: ['name', 'customer_name'], filters: { disabled: 0 }, limit_page_length: 0, order_by: 'customer_name' }); }
      catch (er) { busy(false); return baoTin('Không tải được danh sách khách'); }
      busy(false);
      return sheet('Chọn khách hàng', kh.map(function (x) { return { value: x.name, label: x.customer_name || x.name, icon: '👤' }; }), hdTay.khach, function (o) { hdTay.khach = o.value; go(scrHdTao, true); }, true);
    }
  });
  document.getElementById('hdtLuu').onclick = async function () {
    hdTaoDoc();
    if (!hdTay.ten.trim()) return baoTin('Nhập tên hợp đồng đã nhé.');
    busy(true);
    try {
      var nm = await api('vagabond.hop_dong.tao', { ten: hdTay.ten.trim(), so_hop_dong: hdTay.so.trim(), loai: hdTay.loai, khach_hang: hdTay.khach || '', ngay_ky: hdTay.ngayky || '', ngay_su_kien: hdTay.ngaysk || '', gia_tri: parseFloat(hdTay.giatri || 0) || 0, mo_ta: hdTay.mota });
      busy(false); toast('Đã tạo hợp đồng'); hdTay = null;
      go(function () { return scrHdView(nm); }, true);
    } catch (e) { busy(false); baoTin((e && e.message) || 'Lưu lỗi'); }
  };
}



/* ---------------- Màn Hoàn tiền / Trả hàng (anh Việt 16/08/2026) ----------
   Đặt trong phân hệ Bán hàng, ngay dưới Công nợ phải thu: hai màn cùng một
   mạch nghiệp vụ tiền nong với khách.

   Màn này CHỈ ĐỌC. Phiếu hoàn tiền sinh ra từ nút Hoàn tiền trên màn Chi
   tiết đơn; đẻ thêm một cửa tạo phiếu ở đây là mở một đường vòng. */
var htDsData = null, htDsLoc = 'tat_ca', htDsTim = '', htCtData = null;

/* ---------- Form gửi yêu cầu hoàn tiền, mở từ màn Chi tiết đơn ----------

Anh Việt chốt 16/08/2026: bỏ hẳn mã PIN quản lý ở bước này.

Lý do đáng ghi lại: PIN ở quầy chặn được một người bấm nhầm, nhưng không
chặn được một khoản chi sai, vì lúc gõ PIN thì tiền vẫn chưa đi đâu cả.
Cửa duyệt thật nằm ở kế toán, là người cầm tay chuyển khoản. Nên cái bắt
buộc ở đây không phải mã PIN mà là BẰNG CHỨNG: ảnh khách phản ánh, ảnh
bánh hỏng. Không có ảnh thì nút Gửi duyệt không đi qua được.

Form này chỉ GỬI YÊU CẦU. Không sinh một chứng từ nào, không động một
đồng nào. Chứng từ đợi tới lúc SePay báo tiền đã ra thật mới sinh. */
var htF = null, htFHop = null;

function hoanMoForm(don) {
  var tong = Number(don.grand_total || 0);
  htF = {
    don: don.name, tong: tong, tien: tong, muc: 100,
    ly_do: '', dien_giai: '', ten_tk: '', so_tk: '', ngan_hang: '', sdt: '',
    ten_khach: '', nguon_khach: '',
    anh: [], goi_y: null, hddt: (don.custom_hddt_so || '')
  };
  /* v533: mo lai ban nhap tu luu (48-ban-soan-do.js) thi ghep phan da go vao. */
  if (typeof sdGhep === 'function') htF = sdGhep('hoan_tien', htF);
  hoanVeForm();
  /* Đọc gợi ý tài khoản của chính khách này ở lần hoàn trước, tên và số
     điện thoại khách trên đơn, và đọc lại tổng đơn từ máy chủ. Chạy SAU khi
     vẽ xong form để form hiện ngay; hỏng thì để nguyên form chứ không chặn
     Sales lại. */
  api('vagabond.hoan_tien.tinh_trang', { si_name: don.name }).then(function (t) {
    if (!htF || htF.don !== don.name) return;
    if (!t || !t.duoc) {
      htFDong();
      return baoTin((t && t.vi_sao) || 'Đơn này không hoàn tiền được.', 'Không gửi được yêu cầu');
    }
    if (t.so_tien) { htF.tong = Number(t.so_tien); if (htF.muc) htF.tien = Math.round(htF.tong * htF.muc / 100); }
    htF.tien_du = Number(t.tien_du || 0);
    htF.mo_du = function () { htFDong(); return hoanMoFormDu(don); };
    htDoSanKhach(t);
    hoanVeForm();
  }).catch(function () { });
}

/* Đổ sẵn tên khách, số điện thoại và tài khoản khách dùng lần trước.

   Tách ra thành hàm riêng vì luồng chuyển lại tiền dư dùng chung y hệt:
   khách vẫn là khách đó, tài khoản nhận vẫn là tài khoản đó. */
function htDoSanKhach(t) {
  if (!htF || !t) return;
  /* Tự điền tên và số điện thoại khách từ chính đơn hàng (anh Việt
     17/08/2026). Nhân viên vừa đọc số của khách xong cách đó ba phút, bắt
     gõ lại là vừa mất thời gian vừa thêm một chỗ gõ sai. */
  if (t.khach) {
    if (t.khach.ten && !htF.ten_khach) htF.ten_khach = t.khach.ten;
    if (t.khach.sdt && !htF.sdt) htF.sdt = t.khach.sdt;
    htF.nguon_khach = t.khach.nguon || '';
    /* Tên chủ tài khoản mặc định là tên khách, vì phần lớn khách nhận về
       chính tài khoản của mình. Sales sửa lại được khi khách nhờ chuyển hộ
       người khác. */
    if (htF.ten_khach && !htF.ten_tk) htF.ten_tk = htF.ten_khach;
  }
  if (t.goi_y_tk && t.goi_y_tk.so_tk && !htF.so_tk) {
    htF.goi_y = t.goi_y_tk;
    if (t.goi_y_tk.ten_tk) htF.ten_tk = t.goi_y_tk.ten_tk;
    htF.so_tk = t.goi_y_tk.so_tk || '';
    htF.ngan_hang = t.goi_y_tk.ngan_hang || '';
  }
}

/* Luồng tiền dư cũng cần tên khách và tài khoản, đọc từ chính đường của
   luồng hoàn tiền. Hỏng thì để trống chứ không chặn Sales lại. */
function htNapGoiY(don) {
  api('vagabond.hoan_tien.tinh_trang', { si_name: don.name }).then(function (t) {
    if (!htF || htF.don !== don.name || !t) return;
    htDoSanKhach(t);
    hoanVeForm();
  }).catch(function () { });
}

/* ---------- Ô chọn ngân hàng, dùng chung cả app ----------

Anh Việt 17/08/2026: gõ tay "MB" thì máy ném lỗi "Không tìm thấy Ngân hàng:
MB", vì tên đầy đủ trong danh mục là "MB - Ngân hàng TMCP Quân đội".

Nên bỏ hẳn việc gõ tay. Danh mục 581 ngân hàng lấy từ chính tệp chuyển tiền
lô của MB Biz, nằm dưới backend, và MỌI chỗ trong app cần tên ngân hàng đều
gọi hàm này - không chỗ nào tự dựng danh sách riêng.

Danh sách tải một lần rồi giữ lại: 581 dòng mà mỗi lần mở ô lại tải là bắt
nhân viên quầy ngồi chờ mạng 4G. */
var NH_DS = null;

async function nhChon(dangChon, xong) {
  if (!NH_DS) {
    busy(true);
    try {
      var kq = await api('vagabond.ngan_hang.tim', {});
      NH_DS = (kq && kq.ds) || [];
    } catch (e) {
      busy(false);
      return baoTin((e && e.message) || 'Chưa đọc được danh mục ngân hàng', 'Lỗi');
    }
    busy(false);
  }
  if (!NH_DS.length) return baoTin('Danh mục ngân hàng đang trống. Báo bộ phận kỹ thuật để nạp lại.', 'Chưa có dữ liệu');
  sheet('Chọn ngân hàng · ' + NH_DS.length + ' ngân hàng',
    NH_DS.map(function (x) {
      return { value: x.k, label: x.ten, phu: x.hinh_thuc || '', tim: x.tim || '' };
    }),
    dangChon || '',
    function (it) { xong(it.value); },
    true);
}

function htFDong() { if (htFHop) { htFHop.dong(); htFHop = null; } htF = null; }

function htLyDoTen(k) {
  return {
    'Khach doi y': 'Khách đổi ý', 'Banh hong': 'Bánh hỏng', 'Di ung': 'Dị ứng',
    'Giao sai mon': 'Giao sai món', 'Giao tre': 'Giao trễ', 'Khac': 'Khác',
    'Doi size nho hon': 'Đổi size nhỏ hơn',
    'Khach tu den lay, khong giao': 'Khách tự đến lấy, không giao',
    'Bo bot mon': 'Bỏ bớt món', 'Chuyen du tien': 'Chuyển dư tiền'
  }[k] || k;
}

/* ---------- Chuyển lại tiền khách nộp thừa (anh Việt 18/08/2026) ----------

   *"anh nhờ em thiết kế luôn 1 nút riêng kế bên nút Hoàn tiền đó là nút
   Chuyển lại cho khách thanh toán dư... ví dụ khách chuyển bao gồm cả tiền
   ship nhưng mà sau đó đổi ý muốn đến tiệm pickup, cần chuyển lại cho khách
   phần tiền ship bị dư ra"*.

   Dùng lại đúng form của hoàn tiền vì hai luồng giống nhau tới 90%: cùng
   một cửa duyệt của chị Dung, cùng ra tiền từ tài khoản MB công ty, cùng
   đối soát SePay. Chỉ khác bốn chỗ, và bốn chỗ đó đều rẽ theo cờ f.du:

     - Trần: tối đa là phần khách chuyển VƯỢT tổng đơn, không phải cả đơn.
     - Bộ lý do khác hẳn.
     - Ảnh không bắt buộc: bằng chứng nằm ngay trong sổ, là chênh lệch giữa
       số SePay đã nhận và tổng đơn, máy tự tính chứ không ai khai.
     - Gọi endpoint khác, và endpoint đó KHÔNG lập hoá đơn trả hàng. */
function hoanMoFormDu(don, donCu) {
  busy(true);
  /* v533: tra promise de ban boc tu luu nhap cho duoc toi khi form ve xong. */
  return api('vagabond.hoan_tien.xem_tien_du', { si_name: don.name, don_cu: donCu || '' }).then(function (t) {
    busy(false);
    if (!t || !t.duoc) {
      /* v667 (Loan Anh, đơn 97790): khách trả OnePay ở đơn Pancake cũ rồi
         huỷ bớt món, món còn lại sang số đơn mới. Cho Sales chọn đơn cũ;
         máy chủ kiểm đúng khách, bảng kê OnePay đã về, chưa dùng. */
      if (t && t.cho_chon_don_cu) return hoanChonDonCu(don, t);
      return baoTin((t && t.vi_sao) || 'Đơn này không có phần dư để chuyển lại.',
        'Không lập được phiếu');
    }
    htF = {
      don: don.name, du: 1, tong: Number(t.tong_don || 0), tran: Number(t.tran || 0),
      da_nhan: Number(t.da_nhan || 0), tien: Number(t.tran || 0), muc: 100,
      ly_do: '', dien_giai: '', ten_tk: '', so_tk: '', ngan_hang: '', sdt: '',
      ten_khach: '', nguon_khach: '', anh: [], goi_y: null,
      hddt: (don.custom_hddt_so || t.canh_bao_hddt || ''),
      don_cu: t.don_cu || ''
    };
    /* v533: mo lai ban nhap tu luu (48-ban-soan-do.js) thi ghep phan da go vao. */
    if (typeof sdGhep === 'function') htF = sdGhep('hoan_du', htF);
    hoanVeForm();
    htNapGoiY(don);
  }).catch(function (e) {
    busy(false); baoTin((e && e.message) || 'Không đọc được phần dư của đơn này.');
  });
}

/* v667: chọn đơn Pancake cũ khách đã trả OnePay. Gợi ý là các khoản OnePay
   trong bảng kê chưa nối hoá đơn nào, lớn hơn đơn này; hoặc gõ số đơn. */
function hoanChonDonCu(don, t) {
  var ds = (t.goi_y_don_cu || []).map(function (g) {
    return { value: g.so, icon: '💳', label: 'Đơn ' + g.so + ' · ' + money(g.tien) + ' đ',
      phu: 'OnePay ngày ' + ngayNgan(g.ngay) + ', chưa nối hoá đơn nào' };
  });
  ds.push({ value: '', icon: '⌨️', label: 'Gõ số đơn cũ',
    phu: 'Số đơn khách đã trả trước khi huỷ bớt món hoặc làm lại đơn' });
  /* v728 (Loan Anh 07/12): khách đổi size ngay trên đơn này, không có đơn cũ.
     Máy nói vì sao chưa thấy dư (bảng kê OnePay chưa về) thay vì để Sales gõ số
     của chính đơn rồi gặp câu từ chối khó hiểu. */
  if (t.chinh_don) ds.unshift({ value: '=', icon: '🧾', label: 'Khách trả ngay trên đơn này',
    phu: 'Đổi món, đổi size trên cùng đơn, không có đơn cũ' });
  sheet('Chưa thấy tiền dư. Khách trả OnePay ở đơn cũ?', ds, null, async function (it) {
    if (it.value === '=') return baoTin(t.chinh_don, 'Chưa thấy tiền dư');
    var so = it.value;
    if (!so) so = await promptSheet('Số đơn cũ khách đã trả', 'Ví dụ 97615');
    if (so) hoanMoFormDu(don, so);
  });
}

/* Huỷ đơn CHƯA GHI SỔ và trả lại tiền khách đã chuyển (anh Việt 21/08/2026).

   Khách chốt bánh, chuyển tiền, hai ba tiếng sau báo huỷ. Hoá đơn mới ở dạng
   nháp nên nút Hoàn tiền không nhận: luồng đó neo vào hoá đơn đã ghi sổ.

   Cái bẫy không nằm ở kế toán mà nằm ở đồng hồ. Chuỗi cuối ngày lúc 23:00 tự
   ghi sổ những đơn nháp đã đủ điều kiện rồi phát hành hoá đơn điện tử, mà
   "đủ điều kiện" chính là chuyển khoản đã về đủ tiền. Nên bấm nút này là máy
   đánh dấu huỷ đơn TRƯỚC, lập phiếu sau. */
function hoanMoFormHuy(don) {
  busy(true);
  /* v533: tra promise de ban boc tu luu nhap cho duoc toi khi form ve xong. */
  return api('vagabond.hoan_tien.xem_huy_nhap', { si_name: don.name }).then(function (t) {
    busy(false);
    if (!t || !t.duoc) {
      return baoTin((t && t.vi_sao) || 'Đơn này chưa lập được phiếu huỷ và hoàn tiền.',
        'Không lập được phiếu');
    }
    htF = {
      don: don.name, huy: 1, tong: Number(t.tong_don || 0), tran: Number(t.tran || 0),
      da_nhan: Number(t.da_nhan || 0), tien: Number(t.tran || 0), muc: 100,
      da_huy: Number(t.da_huy || 0),
      ly_do: '', dien_giai: '', ten_tk: '', so_tk: '', ngan_hang: '', sdt: '',
      ten_khach: '', nguon_khach: '', anh: [], goi_y: null, hddt: ''
    };
    /* v533: mo lai ban nhap tu luu (48-ban-soan-do.js) thi ghep phan da go vao. */
    if (typeof sdGhep === 'function') htF = sdGhep('hoan_huy', htF);
    hoanVeForm();
    htNapGoiY(don);
  }).catch(function (e) {
    busy(false); baoTin((e && e.message) || 'Không đọc được tình trạng của đơn này.');
  });
}

function hoanVeForm() {
  var f = htF; if (!f) return;
  if (htFHop) { htFHop.dong(); htFHop = null; }
  var du = !!f.du;
  var huy = !!f.huy;
  /* Trần của phiếu huỷ là SỐ ĐÃ NHẬN chứ không phải tổng đơn: khách đặt cọc
     một phần rồi huỷ thì chỉ trả lại đúng phần đã nhận. */
  var tranF = (du || huy) ? Number(f.tran || 0) : Number(f.tong || 0);
  var mucs = du
    ? [[100, 'Trả hết phần dư'], [0, 'Nhập số khác']]
    : (huy
      ? [[100, 'Trả hết số đã nhận'], [0, 'Nhập số khác']]
      : [[100, 'Hoàn 100%'], [50, 'Hoàn 50%'], [0, 'Nhập số khác']]);
  var than =
    (huy
      ? '<div style="font-size:12.5px;color:#6b7280;margin-bottom:10px;line-height:1.6">' +
        'Đơn <b>' + h(f.don) + '</b> · giá trị <b>' + money(f.tong) + ' đ</b><br>' +
        'Máy thấy khách đã chuyển <b style="color:#b45309">' + money(f.da_nhan) + ' đ</b>.<br>' +
        'Yêu cầu này gửi kế toán duyệt. Tiền chỉ ra sau khi kế toán chuyển khoản thật.</div>' +
        /* Hai câu này là thứ chị Dung cần đọc trước khi duyệt, và cũng là
           thứ giữ cho không ai nghĩ tới việc ghi sổ đơn để "có cái mà đính". */
        '<div style="font-size:12px;color:#065f46;background:#ecfdf5;border:1px solid #a7f3d0;border-radius:9px;padding:9px 11px;margin-bottom:12px;line-height:1.6">' +
        'Đơn này <b>chưa từng ghi sổ</b> nên không có doanh thu để khử. Máy sẽ ' +
        '<b>không lập hoá đơn trả hàng</b> và <b>không có hoá đơn điện tử nào</b> ' +
        'phải xử lý. Khoản tiền này là tiền khách chuyển trước, mình giữ hộ và nay trả lại.</div>' +
        '<div style="font-size:12px;color:#7c2d12;background:#fff7ed;border:1px solid #fed7aa;border-radius:9px;padding:9px 11px;margin-bottom:12px;line-height:1.6">' +
        (f.da_huy
          ? 'Đơn đã mang dấu huỷ từ trước, phiếu này chỉ lo phần trả tiền.'
          : 'Bấm gửi là máy <b>đánh dấu huỷ đơn ngay</b>, trước khi lập phiếu. ' +
            'Phải làm vậy vì chuỗi cuối ngày lúc 23:00 sẽ tự ghi sổ những đơn nháp ' +
            'đã nhận đủ tiền rồi xuất hoá đơn điện tử luôn.') + '</div>'
      : du
      ? '<div style="font-size:12.5px;color:#6b7280;margin-bottom:10px;line-height:1.6">' +
        'Đơn <b>' + h(f.don) + '</b><br>' +
        'Đã nhận <b>' + money(f.da_nhan) + ' đ</b>, giá trị đơn <b>' + money(f.tong) + ' đ</b>, ' +
        'khách nộp thừa <b style="color:#b45309">' + money(f.tran) + ' đ</b>.<br>' +
        'Yêu cầu này gửi kế toán duyệt. Tiền chỉ ra sau khi kế toán chuyển khoản thật.</div>' +
        /* Câu này là điểm khác biệt quan trọng nhất giữa hai luồng, và là
           thứ chị Dung cần đọc trước khi duyệt. */
        '<div style="font-size:12px;color:#065f46;background:#ecfdf5;border:1px solid #a7f3d0;border-radius:9px;padding:9px 11px;margin-bottom:12px;line-height:1.6">' +
        'Đây <b>không phải trả hàng</b>. Khách nhận đủ hàng, giá đúng. Máy sẽ ' +
        '<b>không lập hoá đơn trả hàng</b>, doanh thu của đơn giữ nguyên ' +
        money(f.tong) + ' đ và hoá đơn điện tử không phải điều chỉnh.</div>'
      : '<div style="font-size:12.5px;color:#6b7280;margin-bottom:10px;line-height:1.6">' +
        'Đơn <b>' + h(f.don) + '</b> · tổng <b>' + money(f.tong) + ' đ</b><br>' +
        'Yêu cầu này gửi kế toán duyệt. Tiền chỉ ra sau khi kế toán chuyển khoản thật.</div>') +
    /* v628 (Dễ báo TH2, chị Dung hỏi): bớt giá cho khách SAU khi đã xuất hoá
       đơn điện tử thì tờ hoá đơn vẫn mang số cũ. Nói thẳng ở đây cho người
       lập phiếu biết việc tiếp theo thuộc về kế toán trưởng. */
    (f.hddt ? '<div style="font-size:12px;color:#92400e;background:#fffbeb;border:1px solid #fde68a;border-radius:9px;padding:9px 11px;margin-bottom:12px;line-height:1.6">' +
      'Đơn này <b>đã xuất hoá đơn điện tử số ' + h(f.hddt) + '</b>. ' +
      (du ? 'Chuyển lại tiền dư không đổi tờ hoá đơn đó.' : 'Hoàn tiền xong thì tờ đó phải xử lý riêng bên m-invoice, máy không tự làm.') +
      ' Nếu đây là bớt giá cho khách sau khi đã xuất thì hoá đơn vẫn mang số cũ: kế toán trưởng lập hoá đơn điều chỉnh bên m-invoice.</div>' : '') +

    /* v1239: khách trả dư mà bấm Hoàn tiền thì doanh thu bị giảm sai (phiếu 30/12/2026). Chỉ nhắc, Sales vẫn gửi được. */
    (!du && !huy && Number(f.tien_du || 0) > 0
      ? '<div style="font-size:14px;color:#92400e;background:#fffbeb;border:1px solid #fde68a;border-radius:10px;padding:10px 12px;margin-bottom:12px;line-height:1.5">' +
        'Khách đang trả dư <b>' + money(f.tien_du) + '\u00a0đ</b>. Nếu chỉ trả lại phần dư, khách vẫn nhận bánh, thì dùng Chuyển lại tiền dư để doanh thu không bị giảm sai.' +
        '<button id="htFSangDu" class="btn gh" style="min-height:44px;margin:9px 0 0">Chuyển lại tiền dư</button></div>'
      : '') +

    rndLbl(du ? 'Số tiền chuyển lại' : huy ? 'Số tiền trả lại khách' : 'Mức hoàn tiền') +
    '<div style="display:flex;gap:7px;margin-bottom:9px">' +
    mucs.map(function (m) {
      var on = f.muc === m[0];
      return '<button data-htm="' + m[0] + '" style="flex:1;border:1.5px solid ' + (on ? '#0f766e' : '#e5e7eb') +
        ';background:' + (on ? '#ccfbf1' : '#fff') + ';color:' + (on ? '#0f766e' : '#374151') +
        ';border-radius:9px;padding:9px 6px;font-size:12.5px;font-weight:' + (on ? '800' : '600') + '">' + h(m[1]) + '</button>';
    }).join('') + '</div>' +
    '<input class="nt" id="htFTien" data-oso="tien" inputmode="numeric" placeholder="Số tiền hoàn" value="' + h(money(f.tien)) + '"' +
    (f.muc ? ' readonly style="background:#f7f8fa;color:#374151"' : '') + '>' +
    '<div id="htFTienNhac" style="font-size:11.5px;color:#9ca3af;margin:5px 0 12px">' +
    (du ? 'Tối đa ' + money(tranF) + ' đ, đúng bằng phần khách nộp thừa.'
        : huy ? 'Tối đa ' + money(tranF) + ' đ, đúng bằng số máy thấy đã nhận.'
        : 'Tối đa ' + money(tranF) + ' đ, đúng bằng tổng đơn.') + '</div>' +

    rndLbl(du ? 'Lý do dư tiền' : huy ? 'Lý do huỷ đơn' : 'Lý do hoàn') +
    '<div style="display:flex;flex-wrap:wrap;gap:6px;margin-bottom:9px">' +
    (du ? ['Doi size nho hon', 'Khach tu den lay, khong giao', 'Bo bot mon', 'Chuyen du tien', 'Khac']
        : huy ? ['Khach doi y', 'Khach dat nham ngay', 'Bep khong kip lam', 'Het nguyen lieu', 'Trung don', 'Khac']
        : ['Khach doi y', 'Banh hong', 'Di ung', 'Giao sai mon', 'Giao tre', 'Khac']).map(function (k) {
      var on = f.ly_do === k;
      return '<button data-htl="' + h(k) + '" style="border:1.5px solid ' + (on ? '#0f766e' : '#e5e7eb') +
        ';background:' + (on ? '#ccfbf1' : '#fff') + ';color:' + (on ? '#0f766e' : '#374151') +
        ';border-radius:999px;padding:6px 12px;font-size:12px;font-weight:' + (on ? '800' : '600') + '">' +
        h(htLyDoTen(k)) + '</button>';
    }).join('') + '</div>' +
    '<textarea class="nt" id="htFGhi" rows="2" placeholder="' +
    (f.ly_do === 'Khac' ? 'Bắt buộc: ghi rõ vì sao ' + (du ? 'dư' : huy ? 'huỷ' : 'hoàn') : 'Diễn giải thêm (không bắt buộc)') +
    '">' + h(f.dien_giai) + '</textarea>' +

    '<div style="height:14px"></div>' + rndLbl('Khách hàng') +
    (f.nguon_khach ? '<div style="font-size:11.5px;color:#0f766e;margin-bottom:6px">Đã điền sẵn từ ' + h(f.nguon_khach) + ', vui lòng kiểm lại.</div>' : '') +
    '<input class="nt" id="htFKhach" placeholder="Tên khách" value="' + h(f.ten_khach) + '">' +
    '<div style="height:7px"></div>' +
    '<input class="nt" id="htFSdt" inputmode="tel" placeholder="Số điện thoại khách (không bắt buộc)" value="' + h(f.sdt) + '">' +

    '<div style="height:14px"></div>' + rndLbl('Tài khoản nhận tiền của khách') +
    (f.goi_y && f.goi_y.so_tk ? '<div style="font-size:11.5px;color:#0f766e;margin-bottom:6px">Đã điền sẵn tài khoản khách dùng lần trước, vui lòng kiểm lại.</div>' : '') +
    /* Ô ngân hàng là NÚT CHỌN chứ không gõ tay: gõ "MB" thì máy không tìm
       ra "MB - Ngân hàng TMCP Quân đội", và một cái tên sai ở đây là tiền
       đi vào một ngân hàng không tồn tại. */
    '<button id="htFNh" style="width:100%;text-align:left;border:1.5px solid ' +
    (f.ngan_hang ? '#0f766e' : '#e5e7eb') + ';background:#fff;border-radius:11px;padding:13px 14px;' +
    'font-size:15px;color:' + (f.ngan_hang ? '#0f172a' : '#9ca3af') + ';font-weight:' +
    (f.ngan_hang ? '600' : '400') + ';line-height:1.4">' +
    (f.ngan_hang ? h(f.ngan_hang) : 'Chọn ngân hàng của khách') +
    '<span style="float:right;color:#9ca3af;font-weight:400">▾</span></button>' +
    '<div style="height:7px"></div>' +
    '<input class="nt" id="htFStk" data-khong-ngan="số tài khoản" inputmode="numeric" placeholder="Số tài khoản" value="' + h(f.so_tk) + '">' +
    '<div style="height:7px"></div>' +
    '<input class="nt" id="htFTen" placeholder="Tên chủ tài khoản" value="' + h(f.ten_tk) + '">' +

    '<div style="height:14px"></div>' + rndLbl(du ? 'Ảnh kèm theo · không bắt buộc' : 'Bằng chứng · bắt buộc') +
    '<div style="font-size:11.5px;color:#9ca3af;margin-bottom:7px;line-height:1.6">' +
    (du
      /* Với tiền dư thì bằng chứng nằm ngay trong sổ: chênh lệch giữa số
         SePay đã nhận và tổng đơn, máy tự tính chứ không ai khai. Bắt ảnh ở
         đây là bắt một thứ không nói thêm điều gì. */
      ? 'Chênh lệch giữa số đã nhận và tổng đơn là căn cứ đủ rồi, máy tự tính. Có ảnh tin nhắn khách xin đổi thì đính kèm cho rõ, không có cũng gửi được.'
      : huy
      /* Với phiếu huỷ thì ngược lại: việc khách xin huỷ KHÔNG nằm trong sổ
         sách chỗ nào cả. Sổ chỉ thấy một đơn nháp và một khoản tiền vào.
         Ảnh tin nhắn là căn cứ duy nhất, và cái mốc giờ trên đó là thứ sau
         này quyết được có giữ lại phí nguyên liệu hay không. */
      ? 'Ảnh tin nhắn khách xin huỷ, nhìn rõ mốc giờ. Việc khách xin huỷ không nằm trong sổ sách chỗ nào, đây là căn cứ duy nhất kế toán có để duyệt.'
      : 'Ảnh khách phản ánh, hoặc ảnh bánh hỏng. Kế toán ngồi xa quầy, đây là căn cứ duy nhất để duyệt.') + '</div>' +
    '<div class="att" id="htFAnh">' +
    f.anh.map(function (a, i) {
      return '<div class="ph" style="background-image:url(' + a.url + ');background-size:cover;background-position:center;position:relative">' +
        '<span data-htrm="' + i + '" style="position:absolute;top:2px;right:4px;background:rgba(0,0,0,.55);color:#fff;border-radius:999px;width:20px;height:20px;line-height:20px;text-align:center;font-size:13px">&times;</span></div>';
    }).join('') +
    '<div class="ph" id="htFCam"><div style="font-size:22px">📷</div>Thêm ảnh</div></div>' +
    '<input type="file" accept="image/*" id="htFFile" style="display:none">';

  htFHop = hopKhung(
    du ? 'Chuyển lại tiền khách nộp thừa'
      : huy ? 'Huỷ đơn và hoàn tiền cho khách'
      : 'Yêu cầu hoàn tiền', than,
    '<button class="btn gh" id="htFThoi" style="margin:0;flex:0 0 34%">Thôi</button>' +
    '<button class="btn" id="htFGui" style="margin:0;flex:1">Gửi duyệt</button>');
  var box = htFHop.box;
  box.querySelector('.x').onclick = htFDong;
  box.querySelector('#htFThoi').onclick = htFDong;
  var sangDu = box.querySelector('#htFSangDu');
  if (sangDu) sangDu.onclick = f.mo_du;

  box.querySelectorAll('[data-htm]').forEach(function (n) {
    n.onclick = function () {
      htFDoc(box);
      f.muc = Number(n.getAttribute('data-htm'));
      /* Voi tien du thi 100% nghia la tra het PHAN DU, khong phai ca don. */
      if (f.muc) f.tien = Math.round(tranF * f.muc / 100);
      hoanVeForm();
    };
  });
  box.querySelectorAll('[data-htl]').forEach(function (n) {
    n.onclick = function () { htFDoc(box); f.ly_do = n.getAttribute('data-htl'); hoanVeForm(); };
  });
  box.querySelectorAll('[data-htrm]').forEach(function (n) {
    n.onclick = function () { htFDoc(box); f.anh.splice(+n.getAttribute('data-htrm'), 1); hoanVeForm(); };
  });
  box.querySelector('#htFNh').onclick = function () {
    htFDoc(box);
    nhChon(f.ngan_hang, function (v) { f.ngan_hang = v; hoanVeForm(); });
  };
  var fi = box.querySelector('#htFFile');
  box.querySelector('#htFCam').onclick = function () { fi.click(); };
  fi.onchange = function () { if (fi.files[0]) { htFDoc(box); htFThemAnh(fi.files[0]); } };

  /* Ô tiền: chỉ gõ được khi đang ở mức "Nhập số khác", và chặn ngay trên
     màn nếu vượt tổng đơn. Máy chủ vẫn tính lại (QT-19), đây chỉ để Sales
     biết liền chứ không đợi tới lúc bấm Gửi mới báo. */
  var oT = box.querySelector('#htFTien');
  if (oT && !f.muc) oT.oninput = function () {
    var v = Number(String(oT.value).replace(/[^0-9]/g, '')) || 0;
    var nhac = box.querySelector('#htFTienNhac');
    var chu = du ? 'phần khách nộp thừa' : huy ? 'số máy thấy đã nhận' : 'tổng đơn';
    if (v > tranF) { nhac.textContent = 'Vượt ' + chu + ' ' + money(tranF) + ' đ. Nhập lại số nhỏ hơn.'; nhac.style.color = '#b3261e'; }
    else { nhac.textContent = 'Tối đa ' + money(tranF) + ' đ, đúng bằng ' + chu + '.'; nhac.style.color = '#9ca3af'; }
  };

  box.querySelector('#htFGui').onclick = function () { htFDoc(box); htFGui(); };
}

/* Đọc lại mọi ô TRƯỚC mỗi lần vẽ lại form. Không có bước này thì bấm đổi
   mức hoàn là mất sạch tài khoản vừa gõ - đúng loại lỗi người dùng không
   bao giờ báo lại lần hai, chỉ lặng lẽ bỏ dùng. */
function htFDoc(box) {
  var f = htF; if (!f || !box) return;
  var g = function (id) { var n = box.querySelector(id); return n ? n.value : ''; };
  if (!f.muc) f.tien = Number(String(g('#htFTien')).replace(/[^0-9]/g, '')) || 0;
  f.dien_giai = g('#htFGhi');
  /* Ngân hàng KHÔNG đọc ở đây: nó là nút chọn, giá trị đã nằm sẵn trong
     f.ngan_hang. Đọc lại từ nút là đọc phải chữ hiển thị. */
  f.so_tk = g('#htFStk'); f.ten_tk = g('#htFTen'); f.sdt = g('#htFSdt');
  f.ten_khach = g('#htFKhach');
}

function htFThemAnh(file) {
  var fr = new FileReader();
  fr.onload = function () {
    var img = new Image();
    img.onload = function () {
      /* Nén lại trước khi gửi: ảnh điện thoại 4 MB gửi qua mạng quán là
         Sales ngồi chờ, còn ảnh 1280 px thì kế toán vẫn nhìn rõ vết nứt. */
      var mx = 1280, w = img.width, ht = img.height;
      if (w > mx || ht > mx) { var s = mx / Math.max(w, ht); w = Math.round(w * s); ht = Math.round(ht * s); }
      var cv = document.createElement('canvas'); cv.width = w; cv.height = ht;
      cv.getContext('2d').drawImage(img, 0, 0, w, ht);
      var url = cv.toDataURL('image/jpeg', 0.72);
      htF.anh.push({ url: url, b64: url.split(',')[1], ten: 'bang-chung-' + (htF.anh.length + 1) + '.jpg' });
      hoanVeForm();
    };
    img.src = fr.result;
  };
  fr.readAsDataURL(file);
}

async function htFGui() {
  var f = htF; if (!f) return;
  var du = !!f.du;
  var huy = !!f.huy;
  var tranF = (du || huy) ? Number(f.tran || 0) : Number(f.tong || 0);
  if (!f.ly_do) return toast(du ? 'Vui lòng chọn lý do dư tiền.'
    : huy ? 'Vui lòng chọn lý do huỷ đơn.' : 'Vui lòng chọn lý do hoàn.', 3500);
  if (f.ly_do === 'Khac' && !(f.dien_giai || '').trim())
    return toast('Lý do "Khác" thì phải ghi rõ vì sao ' + (du ? 'dư' : huy ? 'huỷ' : 'hoàn') + '.', 4000);
  if (!f.tien || f.tien <= 0) return toast('Nhập số tiền lớn hơn 0.', 3500);
  if (f.tien > tranF)
    return toast(du
      ? 'Số tiền chuyển lại không được lớn hơn phần khách nộp thừa ' + money(tranF) + ' đ.'
      : huy
      ? 'Số tiền trả lại không được lớn hơn số máy thấy đã nhận ' + money(tranF) + ' đ.'
      : 'Số tiền hoàn không được lớn hơn tổng đơn ' + money(tranF) + ' đ.', 4500);
  if (!(f.ngan_hang || '').trim()) return toast('Bấm ô ngân hàng để chọn ngân hàng của khách.', 4000);
  if (!(f.so_tk || '').trim() || !(f.ten_tk || '').trim())
    return toast('Điền đủ số tài khoản và tên chủ tài khoản của khách.', 4500);
  /* Anh bat buoc voi TRA HANG thoi. Voi tien du thi bang chung la chenh
     lech giua so da nhan va tong don, may tu tinh. */
  if (!du && !f.anh.length) return toast('Phải đính kèm ít nhất một ảnh làm căn cứ.', 4000);

  var ok = await confirmSheet(
    du ? 'Chuyển lại ' + money(f.tien) + ' đ cho khách?'
      : huy ? 'Huỷ đơn và trả lại ' + money(f.tien) + ' đ?'
      : 'Gửi yêu cầu hoàn ' + money(f.tien) + ' đ?',
    du
      ? 'Nhóm kế toán nhận tin Zalo ngay. Máy KHÔNG lập hoá đơn trả hàng, doanh thu của đơn ' +
        'giữ nguyên ' + money(f.tong) + ' đ. Tiền chỉ ra khi kế toán chuyển khoản thật.'
      : huy
      ? 'Máy đánh dấu huỷ đơn ngay, rồi gửi phiếu cho kế toán. Đơn chưa từng ghi sổ nên ' +
        'KHÔNG có doanh thu, KHÔNG hoá đơn trả hàng, KHÔNG hoá đơn điện tử. ' +
        'Tiền chỉ ra khi kế toán chuyển khoản thật.'
      : 'Nhóm kế toán nhận tin Zalo ngay. Tiền chỉ ra khi kế toán chuyển khoản thật, và máy ' +
        'chỉ sinh chứng từ sau khi ngân hàng báo tiền đã đi.',
    'Gửi duyệt');
  if (!ok) return;

  /* Đặt cờ huỷ là thao tác đã có sẵn một chốt kiểm soát là mã OTP quản lý.
     Cửa mới dùng lại đúng chốt đó chứ không tự mở một đường vòng. */
  var otpHuy = null;
  if (huy && !f.da_huy) {
    otpHuy = await posXinPhep('Huỷ đơn ' + f.don + ' và hoàn ' + money(f.tien) + ' đ');
    if (otpHuy === null) return;
  }

  busy(true);
  try {
    var goiF = {
      si_name: f.don, ly_do: f.ly_do, dien_giai: f.dien_giai, so_tien: f.tien,
      ten_tk: f.ten_tk, so_tk: f.so_tk, ngan_hang: f.ngan_hang, sdt_khach: f.sdt,
      tep: JSON.stringify(f.anh.map(function (a) { return { ten: a.ten, noi_dung: a.b64 }; }))
    };
    if (huy) goiF.otp = otpHuy || '';
    if (du && f.don_cu) goiF.don_cu = f.don_cu;
    var kq = await api(
      du ? 'vagabond.hoan_tien.tao_tien_du'
        : huy ? 'vagabond.hoan_tien.tao_huy_nhap'
        : 'vagabond.hoan_tien.tao',
      goiF);
    busy(false);
    htFDong();
    baoTin(
      'Đã gửi yêu cầu ' + kq.ho_so + ', số tiền ' + money(kq.so_tien) + ' đ.\n\n' +
      (du ? 'Đây là phiếu TIỀN NỘP THỪA: máy không lập hoá đơn trả hàng, doanh thu của đơn giữ nguyên.\n\n' : '') +
      (huy ? 'Đã đánh dấu huỷ đơn nên chuỗi ghi sổ cuối ngày sẽ không đụng tới nó nữa.\n' +
             'Đơn chưa từng ghi sổ nên không có doanh thu, không hoá đơn trả hàng, không hoá đơn điện tử.\n\n' : '') +
      (kq.da_bao_ke_toan ? 'Đã báo nhóm kế toán qua Zalo.' : 'Chưa báo được nhóm kế toán qua Zalo, nhưng phiếu đã nằm trên màn Hoàn tiền.') +
      '\n\nNội dung chuyển khoản kế toán sẽ dùng:\n' + kq.noi_dung_ck +
      (kq.mot_phan ? '\n\nHoàn một phần nên khách giữ lại hàng, máy không lập phiếu chuyển Kho Hàng Hủy.' : '') +
      (kq.canh_bao_hddt ? '\n\nĐơn đã xuất hoá đơn điện tử số ' + kq.canh_bao_hddt + ', phải xử lý riêng bên m-invoice.' : ''),
      'Đã gửi duyệt');
    go(scrHoanTien);
  } catch (e) { busy(false); baoTin((e && e.message) || 'Gửi yêu cầu lỗi', 'Không gửi được'); }
}

/* ---------- Gửi hợp đồng qua email ----------

Đi đúng nếp gửi báo giá: máy chủ tính lại danh sách người nhận bằng ĐÚNG
phép lọc của hàm gửi (QT-19), bày ra hết, rồi mới cho bấm. Gửi nhầm một tờ
hợp đồng sang địa chỉ khác là loại lỗi không rút lại được, và ở đây còn
nặng hơn báo giá vì tờ này có mã số thuế và người đại diện hai bên. */
/* Sua bon o cua khoi chu ky tren mot hop dong da tao.

   Anh Viet 18/08/2026: *"Khoi chu ky cuoi hop dong tuyet doi khong duoc ghi
   Ms./Mr. va khong duoc lay mac dinh ten cua ban Sales"*. Man tao hop dong
   da hoi bon o nay roi, day la duong sua lai khi go nham.

   Tra ve true neu co luu, false neu bam Thoi. */
function hdFormNguoiKy(hd) {
  return new Promise(function (xong) {
    function o(id, gtri, goiY) {
      return '<input class="tin" id="' + id + '" value="' + h(gtri || '') + '" placeholder="' + h(goiY || '') +
        '" style="height:auto;font-size:15px;font-weight:500;text-align:left;padding:10px 12px;margin:0">';
    }
    var than =
      rndLbl('Người ký Bên A (khách hàng)') +
      o('hkKyA', hd.nguoi_ky_a, 'Họ và tên người đặt bút ký') +
      '<div style="height:7px"></div>' + o('hkCvA', hd.chuc_vu_ky_a, 'Chức vụ, vd Giám đốc') +
      '<div style="height:7px"></div>' + o('hkDtA', hd.dt_ky_a, 'SĐT người ký') +
      '<div style="height:7px"></div>' + o('hkEmA', hd.email_ky_a, 'Email người ký') +
      '<div style="height:12px"></div>' +
      rndLbl('Người ký Bên B (Vagabond)') +
      o('hkKyB', hd.nguoi_ky_b, 'Họ và tên người đặt bút ký') +
      '<div style="height:7px"></div>' + o('hkCvB', hd.chuc_vu_ky_b, 'Chức vụ, vd Giám đốc') +
      '<div style="height:7px"></div>' + o('hkDtB', hd.dt_ky_b, 'SĐT người ký') +
      '<div style="height:7px"></div>' + o('hkEmB', hd.email_ky_b, 'Email người ký') +
      /* Anh Viet 18/08/2026: *"hien em dang lay thong tin email va so dien
         thoai cua Loan Anh gan cho anh la sao"*. Nen sdt va email phai hoi
         rieng cho NGUOI KY, khong lay o lien he cua to bao gia. */
      '<div style="font-size:12.5px;color:#8a8f9c;line-height:1.35;margin-top:8px">Các ô này in thẳng xuống khối thông tin hai bên và khối chữ ký cuối hợp đồng. Ghi đúng họ tên, không ghi Ms./Mr., và thường là Giám đốc chứ không phải bạn làm báo giá. SĐT và email phải là của chính người ký.</div>' +
      '<div style="font-size:12.5px;color:#8a8f9c;line-height:1.35;margin-top:6px">Bên B khai một lần trong Cài đặt câu chữ khung tờ báo giá thì mọi hợp đồng sau tự điền sẵn.</div>';
    var k = hopKhung('Người ký hợp đồng', than,
      '<button class="btn gh" data-hkx style="flex:1;margin:0">Thôi</button>' +
      '<button class="btn" data-hkluu style="flex:2;margin:0">Lưu</button>');
    var tra = function (v) { k.dong(); xong(v); };
    k.ov.onclick = function (e) { if (e.target === k.ov) tra(false); };
    k.box.onclick = async function (e) {
      if (e.target.closest('.x') || e.target.closest('[data-hkx]')) return tra(false);
      if (!e.target.closest('[data-hkluu]')) return;
      var v = {
        name: hd.name,
        nguoi_ky_a: String(k.box.querySelector('#hkKyA').value || '').trim(),
        chuc_vu_ky_a: String(k.box.querySelector('#hkCvA').value || '').trim(),
        dt_ky_a: String(k.box.querySelector('#hkDtA').value || '').trim(),
        email_ky_a: String(k.box.querySelector('#hkEmA').value || '').trim(),
        nguoi_ky_b: String(k.box.querySelector('#hkKyB').value || '').trim(),
        chuc_vu_ky_b: String(k.box.querySelector('#hkCvB').value || '').trim(),
        dt_ky_b: String(k.box.querySelector('#hkDtB').value || '').trim(),
        email_ky_b: String(k.box.querySelector('#hkEmB').value || '').trim()
      };
      busy(true);
      try { await api('vagabond.hop_dong.sua_nguoi_ky', v); }
      catch (er) { busy(false); return baoTin((er && er.message) || 'Không lưu được người ký'); }
      busy(false); toast('Đã lưu người ký', 3000);
      tra(true);
    };
  });
}

async function hdGuiMail(hd) {
  var em = await hoiChu('Gửi hợp đồng qua email',
    'Tệp PDF hợp đồng <b>' + h(hd.so_hop_dong || hd.name) + '</b> sẽ được đính kèm, đã gồm báo giá ' +
    h(hd.bao_gia || '') + ' làm Phụ lục 01. <b>Nhiều email thì ngăn nhau bằng dấu phẩy.</b>',
    hd.email || '', { goi_y: 'ten@congty.com, ketoan@congty.com', bat_buoc: true });
  if (em === null) return;

  busy(true);
  var ng;
  try { ng = await api('vagabond.hop_dong_pdf.xem_nguoi_nhan', { name: hd.name, email: em }); }
  catch (e) { busy(false); return baoTin((e && e.message) || 'Không kiểm được danh sách người nhận'); }
  busy(false);
  if (ng.sai && ng.sai.length) return baoTin('Địa chỉ này chưa đúng dạng email: ' + ng.sai.join(', ') + '. Anh chị vui lòng sửa lại.');
  if (!ng.nhan.length) return baoTin('Chưa có địa chỉ nào hợp lệ để gửi.');

  var mo = 'Hợp đồng ' + (hd.so_hop_dong || hd.name) + ' · ' + money(hd.gia_tri) + ' đ\n\n' +
    'Gửi tới:\n' + ng.nhan.map(function (x) { return '  • ' + x; }).join('\n');
  if (ng.cc && ng.cc.length) mo += '\n\nCC nội bộ:\n' + ng.cc.map(function (x) { return '  • ' + x; }).join('\n');
  mo += '\n\nNgười gửi: ' + (ng.tu || 'hộp thư mặc định của hệ thống');
  if (!ng.tu_co_that && ng.tu_khai) mo += '\n(Hộp thư ' + ng.tu_khai + ' chưa được bật gửi đi)';
  if (!await hoiCo('Xác nhận gửi hợp đồng', mo, 'Gửi thư')) return;

  /* Chip cau co san thay vi bat sales go tay (anh Viet 18/08/2026): *"em
     tao ra khoang 5 chip nhung loi nhan than thu thuong hay su dung nhat de
     sales chi viec lua chon chu khong phai go"*.

     Dung lai dung hop thoai cua to bao gia, chi doi bo cau. Doc cau tu Cai
     dat nen anh sua duoc ma khong can deploy; may chu hong thi lui ve bo
     cai san trong app chu khong bay ra hop thoai rong. */
  var cauHd = [];
  try {
    var cdHd = await api('vagabond.bao_gia.cd_doc', {});
    cauHd = (cdHd && cdHd.loi_nhan_hd_mau) || [];
  } catch (e) { cauHd = []; }
  if (!cauHd.length) cauHd = [
    'Anh chị xem giúp em phần Điều 2 rồi phản hồi trước thứ Sáu ạ.',
    'Anh chị ký đóng dấu rồi gửi lại bên em một bản scan giúp em ạ.',
    'Bên em đã đính kèm báo giá đã chốt làm Phụ lục 01 của Hợp đồng ạ.',
    'Sau khi nhận cọc đợt 1 bên em sẽ lên lịch sản xuất ngay ạ.',
    'Anh chị cần điều chỉnh chỗ nào thì báo em, bên em gửi lại bản mới ạ.'
  ];
  var loi = await bgHoiLoiNhan(cauHd, hd.ngay_su_kien || hd.ngay_ky);
  if (loi === null) return;

  busy(true);
  try {
    var r = await api('vagabond.hop_dong_pdf.gui_email', { name: hd.name, email: em, loi_nhan: loi || '' });
    busy(false);
    toast('Đã gửi ' + r.ten_file + ' tới ' + (r.nhan || []).length + ' địa chỉ' +
      ((r.cc || []).length ? ' và CC ' + r.cc.length + ' nội bộ' : ''), 5000);
    go(function () { return scrHdView(hd.name); }, true);
  } catch (e) { busy(false); baoTin((e && e.message) || 'Gửi thư lỗi'); }
}


/* v940: link tin Zalo hoàn tiền mở thẳng phiếu (/hoan-tien?mo=<mã>), một lần; lùi về là danh sách. */
var HT_MO = null;
try { HT_MO = vgbMoTuDiaChi(location.search, location.pathname, '/hoan-tien'); } catch (eHtMo) { HT_MO = null; }
async function scrHoanTien() {
  if (qvChan('HT')) return;
  if (HT_MO) {
    var moHt = HT_MO; HT_MO = null;
    return go(function () { return htChiTiet(moHt, 'HT'); });
  }
  frame('Phiếu hoàn tiền (Cash-back)', '<div class="emp"><div class="e1">⏳</div><div>Đang đọc phiếu hoàn tiền...</div></div>');
  try { htDsData = await api('vagabond.hoan_tien.ds', { trang_thai: htDsLoc, tim: htDsTim }); }
  catch (e) {
    frame('Phiếu hoàn tiền (Cash-back)', '<div class="emp"><div class="e1">🔒</div><div>' + h((e && e.message) || 'Không mở được') + '</div></div>');
    return;
  }
  htDsVe();
}

function htDsTen(t) {
  return { 'Cho chi': 'Chờ chi', 'Da chi': 'Đã chi', 'Da doi soat': 'Đã đối soát',
           'Hoan thanh': 'Hoàn thành', 'Da huy': 'Đã huỷ / Từ chối' }[t] || t;
}

/* ---------- Danh sách phiếu hoàn tiền ----------

Anh Việt 18/08/2026 giao ba việc cho màn này: chuyển hẳn sang khối Kế toán,
làm mỗi dòng bấm được để xem chi tiết, và thêm chip trạng thái với thanh
tìm kiếm.

Ô tìm và chip đều gửi thẳng lên MÁY CHỦ chứ không lọc mảng đã tải về. Hai
lý do, và lý do thứ hai mới là lý do thật: một, danh sách có thể dài hàng
trăm dòng; hai, nếu lọc ở máy khách thì con số trên chip chỉ đếm được phần
đã kéo về, và kế toán sẽ tin vào một con số sai.

Ô tìm gõ xong phải bấm Enter hoặc nút kính lúp. Cố tình không tự tìm theo
từng phím: mỗi phím là một lượt gọi máy chủ, mà đây là màn kế toán ngồi
đọc chứ không phải ô tìm tức thời. */
function htDsVe() {
  var d = htDsData, ds = d.ds || [], dem = d.dem || {};
  var loc = [['tat_ca', 'Tất cả'], ['Cho chi', 'Chờ chi'], ['Da chi', 'Đã chi'],
             ['Da doi soat', 'Đã đối soát'], ['Hoan thanh', 'Hoàn thành'],
             ['Da huy', 'Đã huỷ / Từ chối']];
  var html = '<div style="display:flex;gap:7px;margin-bottom:9px">' +
    '<input id="htTim" data-tim-enter="1" value="' + h(htDsTim) + '" placeholder="Tìm tên khách, mã phiếu, mã hoá đơn" ' +
    'style="flex:1;border:1.5px solid #e5e7eb;border-radius:9px;padding:9px 12px;font-size:13px">' +
    '<button id="htTimNut" style="flex:none;border:1.5px solid #0f766e;background:#ccfbf1;color:#0f766e;' +
    'border-radius:9px;padding:0 14px;font-size:15px;font-weight:800">🔍</button>' +
    '</div>';

  html += '<div style="padding:2px 0 10px">' + locGon([{ ten: 'Trạng thái', tap: htDsLoc === 'tat_ca' ? '' : htDsLoc, html: '<div style="display:flex;gap:7px">' +
    loc.map(function (x) {
      var on = htDsLoc === x[0];
      return '<button class="posc htf' + (on ? ' posc-on' : '') + '" data-htf="' + x[0] + '" style="flex:none;border:1.5px solid ' +
        (on ? '#0f766e' : '#e5e7eb') + ';background:' + (on ? '#ccfbf1' : '#fff') + ';color:' +
        (on ? '#0f766e' : '#374151') + ';border-radius:999px;padding:6px 13px;font-size:12.5px;font-weight:' +
        (on ? '800' : '600') + ';white-space:nowrap">' + h(x[1]) +
        (dem[x[0]] !== undefined ? ' · ' + money(dem[x[0]]) : '') + '</button>';
    }).join('') + '</div>' }]) + '</div>';

  if (d.kho_huy) {
    html += '<div style="font-size:11.5px;color:#98a2b3;padding:0 2px 10px;line-height:1.6">' +
      'Hàng khách trả về <b>' + h(d.kho_huy) + '</b> chờ tiêu huỷ, không quay lại kho bán. ' +
      'Tiền chi từ <b>' + h(d.tk_chi || '(chưa khai)') + '</b>.</div>';
  }

  if (!ds.length) {
    html += '<div class="emp"><div class="e1">🧾</div><div>' +
      (htDsTim ? 'Không có phiếu nào khớp "' + h(htDsTim) + '".' : 'Chưa có phiếu hoàn tiền nào.') + '</div>' +
      '<div style="font-size:12px;color:#9ca3af;margin-top:6px">' +
      (htDsTim ? 'Anh chị xoá ô tìm hoặc đổi chip trạng thái để xem lại.'
               : 'Phiếu được lập từ nút Hoàn tiền trên màn Chi tiết đơn.') + '</div></div>';
  } else {
    html += '<div class="card">' + ds.map(function (x) {
      var mau = x.trang_thai === 'Hoan thanh' ? '#065f46'
        : (x.trang_thai === 'Da doi soat' ? '#0a8a4a'
          : (x.trang_thai === 'Da chi' ? '#b45309'
            : (x.trang_thai === 'Da huy' ? '#6b7280' : '#b3261e')));
      /* Ca dong la mot vung bam duoc (htmo), tru cac nut ben trong. Truoc
         18/08/2026 dong nay khong bam duoc o dau ca, nen ke toan khong co
         duong nao xem anh to hay so tai khoan khach. */
      return '<div class="htmo" data-ht="' + h(x.name) + '" style="padding:12px 14px;border-bottom:1px solid #f2f4f7;cursor:pointer">' +
        '<div style="display:flex;align-items:center;gap:9px">' +
        '<div style="flex:1;min-width:0"><b style="font-size:14px">' + h(x.ten_khach || '(khách lẻ)') + '</b>' +
        /* Ke toan phai nhin ra NGAY day la phieu tra hang hay phieu tien
           nop thua, vi hai loai sinh chung tu khac han nhau: mot ben khu
           doanh thu, mot ben khong dung toi doanh thu. */
        (x.loai_hoan === 'Tien nop thua'
          ? '<span style="display:inline-block;background:#ecfdf5;color:#065f46;border:1px solid #a7f3d0;border-radius:999px;padding:1px 8px;font-size:10.5px;font-weight:800;margin-left:6px">TIỀN DƯ</span>'
          : '') +
        /* Huy don Pancake: chua bao gio co hoa don, va khong dung toi doanh
           thu. Chi Dung phai nhin ra ngay de khong di tim to hoa don goc. */
        (x.loai_hoan === 'Huy don Pancake'
          ? '<span style="display:inline-block;background:#fff7ed;color:#9a3412;border:1px solid #fed7aa;border-radius:999px;padding:1px 8px;font-size:10.5px;font-weight:800;margin-left:6px">HUỶ ĐƠN</span>'
          : '') +
        '<div style="font-size:11.5px;color:#98a2b3">' + h(x.name) + ' · ' +
        h(x.hoa_don || (x.ma_don_pancake ? 'đơn ' + x.ma_don_pancake : '')) + '</div></div>' +
        '<div style="text-align:right"><b style="font-size:15px">' + money(x.so_tien) + ' đ</b>' +
        '<div style="font-size:11px;font-weight:700;color:' + mau + '">' + h(htDsTen(x.trang_thai)) + '</div></div>' +
        '<div style="flex:none;color:#c9cfda;font-size:17px">›</div></div>' +
        '<div style="font-size:11.5px;color:#6b7280;margin-top:5px">' + h(htLyDoTen(x.ly_do || '')) +
        (x.phieu_chi
          ? ' · phiếu chi ' + h(x.phieu_chi) + (x.phieu_chi_da_ghi ? ' (đã ghi sổ)' : ' <b style="color:#b3261e">(chưa ghi sổ)</b>') +
            /* Chi Dung can nhin luot ca danh sach la biet phieu nao dang
               cho minh dinh giay to, khong phai mo tung phieu ra xem. */
            (x.co_unc ? ' · <b style="color:#065f46">có UNC</b>' : ' · <b style="color:#b45309">chưa có UNC</b>')
          : (x.trang_thai === 'Da huy' ? ' · <b style="color:#6b7280">đã từ chối, không chi</b>'
            : (x.da_doi_soat ? ' · <b style="color:#b3261e">chưa có phiếu chi</b>' : ' · chứng từ sinh sau khi tiền ra'))) +
        '</div>' +
        /* Tien da ra, da khop sao ke, nhung chung tu chua sinh duoc. Truoc
           19/08/2026 chuyen nay im lang tuyet doi: phieu nam mai o "Cho
           chi" trong khi tien da di, va nhip doi soat cu 35 phut moi gio
           lai hong lai lang. Bay len dong dau cho ke toan nhin thay. */
        (x.loi_sinh_ct
          ? '<div style="font-size:11.5px;color:#b3261e;background:#fef2f2;border:1px solid #fecaca;' +
            'border-radius:8px;padding:7px 9px;margin-top:7px;line-height:1.55">⚠️ ' + h(x.loi_sinh_ct) + '</div>'
          : '') +
        /* Anh bang chung: ke toan ngoi xa quay, day la can cu duy nhat de
           quyet. Bay anh nho ra ngay tren dong chu khong bat bam vao xem -
           mot cai bam nua la mot co hoi de duyet cho xong. */
        ((x.anh || []).length
          ? '<div style="display:flex;gap:6px;margin-top:7px;flex-wrap:wrap">' +
            x.anh.map(function (a) {
              return '<div class="htanh" data-url="' + h(a.url) + '" style="width:54px;height:54px;border-radius:8px;' +
                'background-image:url(' + a.url + ');background-size:cover;background-position:center;border:1px solid #e3e6ec"></div>';
            }).join('') + '</div>'
          : '<div style="font-size:11px;color:#b3261e;margin-top:6px">Chưa có ảnh bằng chứng</div>') +
        (d.chi_doc ? '' : '<div data-htsoat="' + h(x.name) + '"></div>') +
        (d.chi_doc || x.trang_thai === 'Da huy' ? '' :
        '<div style="display:flex;gap:7px;margin-top:8px">' +
        '<button class="htmb" data-ht="' + h(x.name) + '" style="flex:2;border:1.5px solid #0f766e;background:#ccfbf1;' +
        'color:#0f766e;border-radius:8px;padding:7px 10px;font-size:12px;font-weight:800">🏦 Xuất thông tin chuyển khoản MB Biz</button>' +
        '</div>') + '</div>';
    }).join('') + '</div>';
  }

  var b = frame('Phiếu hoàn tiền (Cash-back)', html, {
    footer: '<div style="display:flex;gap:8px">' +
      (d.chi_doc ? '' : '<button class="btn gh" id="htDsSoat" style="margin:0;flex:2">🔄 Đối soát lệnh chi</button>') +
      '<button class="btn gh" id="htDsXls" style="margin:0;flex:1">📊 Xuất Excel</button></div>'
  });
  if (!d.chi_doc) htSoatDs(b, ds);
  var oTim = document.getElementById('htTim');
  var chay = function () {
    htDsTim = (oTim && oTim.value || '').trim();
    go(scrHoanTien, true);
  };
  if (oTim) oTim.onkeydown = function (e) { if (e.key === 'Enter') chay(); };
  var nTim = document.getElementById('htTimNut');
  if (nTim) nTim.onclick = chay;

  var nXls = document.getElementById('htDsXls');
  /* Xuat DUNG cai dang hien tren man: cung chip trang thai, cung o tim.
     Tep khac man hinh la mot ngay nao do hai ben cai nhau ve mot con so. */
  if (nXls) nXls.onclick = async function () {
    busy(true);
    try {
      var fl = await api('vagabond.hoan_tien.xuat_excel', {
        trang_thai: htDsLoc === 'tat_ca' ? '' : htDsLoc, tim: htDsTim, so_dong: 500
      });
      busy(false);
      bcTaiVe(fl.ten_file, fl.b64, 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet');
      toast('Đã tải ' + fl.ten_file + ' · ' + fl.so_dong + ' phiếu', 4000);
    } catch (e) { busy(false); toast((e && e.message) || 'Không xuất được Excel', 5000); }
  };

  b.querySelectorAll('.htf').forEach(function (n) {
    n.onclick = function () { htDsLoc = n.getAttribute('data-htf'); go(scrHoanTien, true); };
  });
  b.querySelectorAll('.htanh').forEach(function (n) {
    n.onclick = function (e) { e.stopPropagation(); rndXemAnh(n.getAttribute('data-url')); };
  });
  b.querySelectorAll('.htmb').forEach(function (n) {
    n.onclick = function (e) { e.stopPropagation(); htMbBiz(n.getAttribute('data-ht')); };
  });
  b.querySelectorAll('.htmo').forEach(function (n) {
    /* v706 rà đường lùi: chi tiết là nấc mới, Back về danh sách. */
    n.onclick = function () { var ma = n.getAttribute('data-ht'); go(function () { return htChiTiet(ma, 'HT'); }); };
  });
  var s = document.getElementById('htDsSoat');
  if (s) s.onclick = async function () {
    busy(true);
    try {
      var kq = await api('vagabond.hoan_tien.doi_soat', {});
      busy(false);
      /* Tách hai loại "cần xem lại" ra: số tiền lệch là kế toán chuyển
         thiếu hoặc thừa, còn trùng giao dịch là hai phiếu cùng trỏ vào một
         lần tiền ra. Gộp làm một dòng thì người đọc không biết phải làm gì
         tiếp, mà hai việc đó xử lý khác hẳn nhau. */
      var xx = kq.xem_xet || [];
      var trung = xx.filter(function (x) { return x.trung_voi; });
      var chan = xx.filter(function (x) { return !x.trung_voi && x.vi_sao; });
      var lech = xx.filter(function (x) { return !x.trung_voi && !x.vi_sao; });
      baoTin(kq.ghi_chu ? kq.ghi_chu :
        ('Đã khớp ' + money(kq.da_khop || 0) + ' phiếu trên ' + money(kq.so_phieu_quet || 0) + ' phiếu chờ.' +
         (chan.length ? '\n\nCần kiểm tra tài khoản SePay:\n' + chan.map(function (x) { return (x.phieu || x.ho_so || '') + ': ' + x.vi_sao; }).join('\n') : '') +
         (lech.length ? '\n\nCó ' + lech.length + ' phiếu nội dung khớp nhưng SỐ TIỀN LỆCH, cần xem lại.' : '') +
         (trung.length ? '\n\nCó ' + trung.length + ' phiếu trỏ vào giao dịch đã gắn cho phiếu khác ' +
          '(' + trung.map(function (x) { return x.ho_so + ' trùng ' + x.trung_voi; }).join(', ') + '). ' +
          'Một lần tiền ra chỉ khớp cho một phiếu. Nếu đây thật sự là hai lần hoàn khác nhau ' +
          'thì sao kê còn thiếu một dòng, báo quản trị hệ thống nạp bù giúp.' : '') +
         ((kq.da_go || []).length ? '\n\nĐã lập lại chứng từ cho phiếu kẹt: ' + kq.da_go.join(', ') + '.' : '')));
      go(scrHoanTien, true);
    } catch (e) { busy(false); }
  };
}


/* ---------- Chi tiết một phiếu hoàn tiền ----------

Màn này là chỗ chị Dung quyết chi hay từ chối, nên nó phải bày đủ ba thứ mà
màn danh sách không bày nổi: ảnh bằng chứng xem được to, số tài khoản khách
đọc được từng chữ số, và đơn gốc gồm những món gì.

Nút Từ chối chỉ hiện khi máy chủ nói còn từ chối được. Không tự đoán ở đây:
điều kiện thật là tiền chưa ra, và chỉ máy chủ biết chắc điều đó. */
async function htChiTiet(ma, cuaDoc) {
  if (cuaDoc === 'HT' && qvChan('HT')) return;
  frame('Phiếu hoàn tiền', '<div class="emp"><div class="e1">⏳</div><div>Đang mở phiếu...</div></div>');
  var d;
  try { d = await api(cuaDoc === 'HT' ? 'vagabond.hoan_tien.chi_tiet_ht' : 'vagabond.hoan_tien.chi_tiet', { ho_so: ma }); }
  catch (e) {
    frame('Phiếu hoàn tiền', '<div class="emp"><div class="e1">⚠️</div><div>' + h((e && e.message) || 'Không mở được phiếu') + '</div></div>');
    return;
  }
  d.cua_doc = cuaDoc;
  htCtData = d;
  htCtVe();
}

function htCtDong(nhan, gtri, dam) {
  return '<div style="display:flex;gap:10px;padding:9px 0;border-bottom:1px solid #f2f4f7">' +
    '<div style="flex:0 0 40%;font-size:12px;color:#6b7280">' + h(nhan) + '</div>' +
    '<div style="flex:1;font-size:13.5px;' + (dam ? 'font-weight:800' : 'font-weight:600') +
    ';word-break:break-all">' + h(gtri === 0 || gtri ? String(gtri) : '(chưa có)') + '</div></div>';
}

/* ---------- v1239: kết quả soát phiếu hoàn tiền ----------
   Anh Việt 30/12/2026: "Máy can thiệp luôn để soát được không? Bắt nối bằng chứng với chat trong Madeleine
   chưa?", chọn "Máy tự nối, thiếu thì nhắc". Máy chủ xếp (soat_hoan_tien), màn chỉ vẽ; không khoá nút nào.
   Tải sau khi phiếu đã hiện để phiếu mở nhanh như cũ. */
var HT_SOAT_MAU = { 'Dat': ['#047857', '✓'], 'Can xem': ['#b45309', '!'], 'Nhac': ['#4b5563', 'i'] };

/* THUẦN: đoạn chat làm căn cứ, tin đậm viền là tin khách xin hoặc tin nhắc đúng số tiền. */
function htSoatDoan(ds) {
  return ds.map(function (x) {
    return '<div style="display:flex;justify-content:' + (x.khach ? 'flex-start' : 'flex-end') + ';margin-top:8px"><div style="max-width:82%">' +
      '<div style="font-size:13px;color:#6b7280">' + (x.khach ? 'Khách' : 'The Vagabond') + ' ' + h(x.luc) + '</div>' +
      (x.tep
        ? '<button data-htsanh="' + h(x.tep) + '" style="min-height:44px;margin-top:3px;padding:0 14px;border:1.5px solid #e5e7eb;border-radius:12px;background:#fff;font-size:14px;font-weight:600;color:#0e7490">Xem ảnh trong chat</button>'
        : '<div style="margin-top:3px;padding:8px 11px;border-radius:12px;font-size:14px;line-height:1.5;white-space:pre-wrap;overflow-wrap:anywhere;background:' +
          (x.khach ? '#f3f4f6' : '#ecfdf5') + ';border:1.5px solid ' + (x.dam ? '#f59e0b' : 'transparent') + '">' + h(x.loai === 'Chữ' ? x.chu : '[' + x.loai + ']') + '</div>') +
      '</div></div>';
  }).join('');
}

/* THUẦN: thân thẻ kết quả soát. */
function htSoatThan(r) {
  var dau = '<div style="font-size:13px;color:#6b7280">Hệ thống soát trước khi chuyển tiền</div>';
  if (!r) return dau + '<div style="font-size:15px;font-weight:700;margin-top:6px">Đang soát phiếu...</div>';
  var m = LC_MAU[r.muc] || LC_MAU['Can xem'];
  return dau + '<b style="display:block;font-size:18px;margin-top:6px;color:' + m[2] + '">' + h(r.nhan) + '</b>' +
    (r.dong || []).map(function (x) {
      var k = HT_SOAT_MAU[x.muc] || HT_SOAT_MAU['Can xem'];
      return '<div data-htsd="' + h(x.ma) + '" style="display:flex;gap:9px;padding:9px 0;border-top:1px solid #f2f4f7;margin-top:' + (x.ma === 'tien' ? '8px' : '0') + '">' +
        '<span aria-hidden="true" style="flex:none;width:20px;height:20px;border-radius:50%;background:' + k[0] + ';color:#fff;font-size:13px;font-weight:800;line-height:20px;text-align:center">' + k[1] + '</span>' +
        '<div style="flex:1;min-width:0"><div style="font-size:14px;font-weight:700">' + h(x.ten) + '</div>' +
        '<div style="font-size:14px;line-height:1.5;color:' + (x.muc === 'Can xem' ? '#92400e' : '#4b5563') + '">' + raCauHien(x.cau) + '</div></div></div>';
    }).join('') +
    ((r.doan || []).length
      ? '<button data-htsmo="1" aria-expanded="false" style="display:block;width:100%;min-height:44px;padding:0;border:0;border-top:1px solid #f2f4f7;background:none;text-align:left;font-size:14px;font-weight:600;color:#0e7490">Xem đoạn chat ›</button>' +
        '<div data-htsdoan="1" style="display:none;padding-bottom:4px">' + htSoatDoan(r.doan) + '</div>'
      : '');
}

/* o là đúng thẻ của lượt vẽ này: mở phiếu khác thì thẻ cũ đã rời trang, lời đáp muộn không đè lên. */
async function htSoatTai(o, ma) {
  if (!o) return;
  o.innerHTML = htSoatThan(null);
  try {
    var r = (await api('vagabond.soat_hoan_tien.mot', { ho_so: ma })).row;
    if (!r) { o.style.display = 'none'; return; }
    o.innerHTML = htSoatThan(r);
    var mo = o.querySelector('[data-htsmo]');
    if (mo) mo.onclick = function () {
      var k = o.querySelector('[data-htsdoan]'), dong = k.style.display === 'none';
      k.style.display = dong ? '' : 'none'; mo.setAttribute('aria-expanded', String(dong));
      mo.textContent = dong ? 'Ẩn đoạn chat' : 'Xem đoạn chat ›';
    };
    o.querySelectorAll('[data-htsanh]').forEach(function (n) { n.onclick = function () { rndXemAnh(n.getAttribute('data-htsanh')); }; });
  } catch (e) {
    o.innerHTML = '<div style="font-size:14px;line-height:1.5">Chưa soát được phiếu này. ' + h((e && e.message) || '') + '</div>' +
      '<button class="btn gh" data-htslai="1" style="min-height:44px;margin:10px 0 0">Soát lại</button>';
    o.querySelector('[data-htslai]').onclick = function () { htSoatTai(o, ma); };
  }
}

/* Danh sách: soát từng lượt năm phiếu sau khi màn đã hiện. Rời màn thì dừng; hỏng thì dòng giữ nguyên, không chip. */
async function htSoatDs(b, ds) {
  var ma = ds.filter(function (x) { return x.trang_thai === 'Cho chi' && !x.da_doi_soat; }).map(function (x) { return x.name; });
  for (var i = 0; i < ma.length; i += 5) {
    var kq;
    try { kq = (await api('vagabond.soat_hoan_tien.nhieu', { ds: JSON.stringify(ma.slice(i, i + 5)) })).ds || {}; } catch (e) { return; }
    var con = false;
    b.querySelectorAll('[data-htsoat]').forEach(function (n) {
      if (!document.contains(n)) return;
      con = true;
      var r = kq[n.getAttribute('data-htsoat')];
      if (r) n.innerHTML = htSoatDong(r);
    });
    if (!con) return;
  }
}
/* THUẦN: chip và lý do trên một dòng danh sách. */
function htSoatDong(r) {
  var ly = r.cau.indexOf(': ') > 0 ? r.cau.slice(r.cau.indexOf(': ') + 2) : '';
  return '<div style="display:flex;flex-wrap:wrap;align-items:center;gap:6px;margin-top:7px">' + lcChip(r.muc === 'Dat' ? 'Nên chi' : 'Cần xem', LC_MAU[r.muc]) +
    (ly ? '<span style="font-size:13px;color:#92400e;line-height:1.45">' + h(ly.charAt(0).toUpperCase() + ly.slice(1)) + '</span>' : '') + '</div>';
}

function htCtVe() {
  var d = htCtData;
  var mau = d.trang_thai === 'Hoan thanh' ? '#065f46'
    : (d.trang_thai === 'Da doi soat' ? '#0a8a4a'
      : (d.trang_thai === 'Da chi' ? '#b45309' : (d.trang_thai === 'Da huy' ? '#6b7280' : '#b3261e')));

  var html = '<div class="card" style="padding:14px">' +
    '<div style="display:flex;align-items:flex-start;gap:10px">' +
    '<div style="flex:1;min-width:0"><b style="font-size:16px">' + h(d.ten_khach || '(khách lẻ)') + '</b>' +
    '<div style="font-size:11.5px;color:#98a2b3;margin-top:2px">' + h(d.name) + '</div></div>' +
    '<div style="text-align:right"><b style="font-size:18px">' + money(d.so_tien) + ' đ</b>' +
    '<div style="font-size:11.5px;font-weight:800;color:' + mau + '">' + h(htDsTen(d.trang_thai)) + '</div></div>' +
    '</div></div>';
  var soat = !d.chi_doc && d.trang_thai === 'Cho chi' && !d.da_doi_soat;
  if (d.trang_thai !== 'Hoan thanh' && d.trang_thai !== 'Da huy') html += pvTheLo(d.lo_chi, 1);
  if (soat) html += '<div class="card" id="htSoat" style="padding:13px 14px;margin-top:11px"></div>';

  if (d.trang_thai === 'Da huy') {
    html += '<div style="background:#f3f4f6;border:1px solid #e5e7eb;border-radius:10px;padding:11px 13px;' +
      'margin-top:11px;font-size:12.5px;line-height:1.65;color:#374151">' +
      '<b>Phiếu đã bị từ chối, không chi tiền.</b><br>Lý do: ' + h(d.ly_do_tu_choi || '(không ghi)') +
      (d.nguoi_tu_choi ? '<br>Người từ chối: ' + h(d.nguoi_tu_choi) : '') +
      (d.ngay_tu_choi ? '<br>Lúc: ' + h(String(d.ngay_tu_choi).slice(0, 16)) : '') + '</div>';
  }

  html += '<div class="sec">Lý do và diễn giải</div><div class="card" style="padding:2px 14px 8px">' +
    htCtDong('Loại phiếu',
      d.loai_hoan === 'Tien nop thua'
        ? 'Tiền nộp thừa · KHÔNG lập hoá đơn trả hàng, doanh thu giữ nguyên'
        : 'Trả hàng · lập hoá đơn trả hàng để khử doanh thu', 1) +
    htCtDong('Lý do hoàn', htLyDoTen(d.ly_do || ''), 1) +
    htCtDong('Diễn giải', d.dien_giai || '') +
    htCtDong('Người lập', d.nguoi_duyet || '') +
    htCtDong('Lập lúc', String(d.creation || '').slice(0, 16)) +
    '</div>';

  html += '<div class="sec">Tài khoản nhận tiền của khách</div><div class="card" style="padding:2px 14px 8px">' +
    /* Người chỉ xem: máy chủ đã che số tài khoản. Nói rõ là đang ẩn, đừng để đọc nhầm thành phiếu chưa có. */
    (d.chi_doc ? htCtDong('Số tài khoản', 'Đang ẩn. Chỉ Bán hàng và Kế toán xem được.') + htCtDong('Điện thoại', d.sdt || '') :
    htCtDong('Chủ tài khoản', d.ten_tk || '', 1) +
    htCtDong('Số tài khoản', d.so_tk || '', 1) +
    htCtDong('Ngân hàng', d.ngan_hang || '') +
    htCtDong('Điện thoại', d.sdt || '') +
    htCtDong('Nội dung chuyển khoản', d.noi_dung_ck || '', 1)) +
    '</div>';

  html += '<div class="sec">Ảnh bằng chứng</div>';
  if ((d.anh || []).length) {
    /* Nút X ở góc từng tấm (anh Việt 24/08/2026). Chỉ bày khi phiếu còn ở
       "Chờ chi": chi rồi thì tấm ảnh là căn cứ của một lần chi tiền thật,
       gỡ ra là rút mất căn cứ của việc đã xảy ra. Máy chủ chặn lần nữa. */
    var goDuocAnh = !d.chi_doc && (d.trang_thai || '') === 'Cho chi';
    html += '<div style="display:flex;gap:14px 11px;flex-wrap:wrap;padding:6px 2px">' +
      d.anh.map(function (a) {
        return oTep({
          url: a.url, ten: a.ten, anh: 1, co: 92,
          lop: 'htcanh', mo: 'data-url="' + h(a.url) + '"',
          go: (goDuocAnh && a.tep) ? 'data-htgoanh="' + h(a.tep) + '" data-ten="' + h(a.ten || '') + '"' : ''
        });
      }).join('') + '</div>' +
      '<div style="font-size:11px;color:#9ca3af;padding:7px 2px 0">Bấm vào ảnh để xem to.' +
      (goDuocAnh ? ' Chụp nhầm thì bấm dấu ✕ ở góc để gỡ.' : '') + '</div>';
  } else {
    html += '<div style="font-size:12.5px;color:#b3261e;background:#fef2f2;border:1px solid #fecaca;' +
      'border-radius:10px;padding:10px 12px;line-height:1.6">Phiếu này chưa có ảnh bằng chứng. ' +
      'Anh chị bảo bạn Sales chụp lại bánh hỏng hoặc màn hình khách yêu cầu rồi đính vào, ' +
      'trước khi quyết chi.</div>';
  }

  if (d.don) {
    html += '<div class="sec">Đơn gốc ' + h(d.don.name) + '</div><div class="card" style="padding:2px 14px 10px">' +
      htCtDong('Ngày đơn', d.don.ngay) +
      /* Ma don Pancake la thu DUY NHAT phep doi soat tu dong dem tim trong
         noi dung chuyen khoan. De trong thi dong "SePay da nhan" chac chan
         ra 0, va nguoi doc phai biet ngay do la vi sao. */
      htCtDong('Mã đơn', d.don.ma_pancake || '') +
      htCtDong('Tổng đơn', money(d.don.tong) + ' đ', 1) +
      /* Truoc 19/08/2026 dong nay chi hien cho phieu tien nop thua. Nhung
         truoc khi chuyen tien ra, phieu tra hang cung can dung mot cau hoi:
         tien khach da that su vao chua. Ca Ms.Giang hom 19/08 la vi khong
         co dong nay ma khong ai tra loi duoc. */
      htCtDong('SePay đã nhận', money(d.don.da_nhan_sepay) + ' đ', 1) +
      /* v667: tiền OnePay theo bảng kê (đơn Pancake cũ nếu khách trả ở đơn
         khác) và phần nộp thừa máy chủ tính, màn không tự trừ lại. */
      (Number(d.don.da_nhan_onepay || 0) > 0
        ? htCtDong('OnePay đã về (bảng kê)' + (d.don.don_tra_tien ? ' · đơn ' + d.don.don_tra_tien : ''),
            money(d.don.da_nhan_onepay) + ' đ', 1)
        : '') +
      /* v1239: quẹt thẻ theo báo cáo máy cà thẻ, tiền mặt theo số quầy ghi. */
      (Number(d.don.da_nhan_the || 0) > 0 ? htCtDong('Quẹt thẻ (máy cà thẻ)', money(d.don.da_nhan_the) + ' đ', 1) : '') +
      (Number(d.don.da_nhan_tien_mat || 0) > 0 ? htCtDong('Tiền mặt quầy ghi', money(d.don.da_nhan_tien_mat) + ' đ', 1) : '') +
      (d.loai_hoan === 'Tien nop thua'
        ? htCtDong('Khách nộp thừa', money(d.don.nop_thua != null ? d.don.nop_thua
            : Math.max(0, Number(d.don.da_nhan_sepay || 0) - Number(d.don.tong || 0))) + ' đ', 1)
        : '') +
      (Number(d.don.da_nhan_sepay || 0) <= 0 && Number(d.don.da_nhan_onepay || 0) <= 0 &&
        Number(d.don.da_nhan_the || 0) <= 0 && Number(d.don.da_nhan_tien_mat || 0) <= 0 ? htCtSepayTrong(d) : '') +
      htCtDong('Đã thu', money(d.don.da_thu) + ' đ') +
      (d.don.diem_ban ? htCtDong('Điểm bán', d.don.diem_ban) : '') +
      '<div style="padding:9px 0 0">' + (d.don.mon || []).map(function (m) {
        return '<div style="display:flex;gap:8px;font-size:12.5px;padding:3px 0;color:#374151">' +
          '<div style="flex:1;min-width:0">' + h(m.ten) + '</div>' +
          '<div style="flex:none;color:#6b7280">x' + money(m.sl) + '</div>' +
          '<div style="flex:none;font-weight:700">' + money(m.tien) + '</div></div>';
      }).join('') + '</div></div>';
  }

  html += htCtDonHuy(d);

  /* Tien da ra ma chung tu chua sinh duoc: noi ngay dau man, truoc ca khoi
     chung tu, vi day la viec phai lam chu khong phai mot dong ghi chu. */
  if (d.loi_sinh_ct) {
    html += '<div class="card" style="padding:12px 14px;background:#fef2f2;border:1.5px solid #fecaca">' +
      '<b style="font-size:13.5px;color:#b3261e">Tiền đã ra nhưng chứng từ chưa sinh được</b>' +
      '<div style="font-size:12.5px;color:#7f1d1d;line-height:1.6;margin-top:4px">' + h(d.loi_sinh_ct) + '</div></div>';
  }

  html += '<div class="sec">Đối soát lệnh chi và chứng từ</div><div class="card" style="padding:2px 14px 12px">' +
    htCtDong('Hoá đơn trả hàng', d.hoa_don_tra || '') +
    htCtDong('Phiếu chi', d.phieu_chi ? (d.phieu_chi + (d.phieu_chi_trang_thai ? ' · ' + d.phieu_chi_trang_thai : '')) : '') +
    htCtDong('Đã đối soát SePay', d.da_doi_soat ? 'Rồi' : 'Chưa') +
    htCtDong('Mã giao dịch ngân hàng', d.ma_gd || '') +
    (d.nguoi_khop_tay ? htCtDong('Người khớp thủ công', d.nguoi_khop_tay) : '') +
    htCtDong('Kho nhận hàng trả', d.kho_huy || '') +
    htCtKhopSepay(d) +
    '</div>';

  /* Doi chieu TAY khoan tien vao. Chi hien cho nguoi duoc quyen, va noi ro
     day la mot chu ky cua nguoi chu khong phai mot phep may tu chay. */
  html += '<div class="sec">Giao dịch tiền vào đã đối chiếu</div><div class="card" style="padding:2px 14px 12px">';
  if (d.gd_vao_ct) {
    html += htCtDong('Giao dịch', d.gd_vao_ct.name) +
      htCtDong('Ngày về', String(d.gd_vao_ct.date || '')) +
      htCtDong('Số tiền vào', money(d.gd_vao_ct.deposit) + ' đ', 1) +
      htCtDong('Nội dung', d.gd_vao_ct.description || '') +
      htCtDong('Người đối chiếu', d.nguoi_gan_gd_vao || '');
  } else {
    html += '<div style="font-size:12.5px;color:#6b7280;padding:10px 0 4px;line-height:1.6">' +
      'Chưa ai gắn khoản tiền vào nào cho phiếu này. Khi khách tự gõ nội dung ' +
      'chuyển khoản thì máy không tự khớp được, phải có người nhìn sao kê và chọn.</div>';
  }
  if (d.duoc_doi_chieu && d.trang_thai !== 'Da huy') {
    html += '<button class="btn gh" id="htCtGd" style="margin:8px 0 0;width:100%">🔎 ' +
      (d.gd_vao_ct ? 'Chọn lại giao dịch tiền vào' : 'Đối chiếu tay khoản tiền vào') + '</button>';
  }
  html += '</div>';

  html += htCtHddt(d);
  html += htCtUnc(d);

  var chan = '';
  if (d.sinh_lai_duoc) {
    /* Codex #363 vòng 4: hồ sơ kẹt chứng từ thì việc chính là Sinh lại, đặt
       ở thanh dưới cùng như mọi việc chính khác. Tiền đã ra rồi nên KHÔNG
       bày nút Chuyển khoản, bày ra là mời chuyển thêm lần nữa. */
    chan += '<button class="btn" id="htCtSinhLai" style="margin:0;flex:1">🔄 Sinh lại chứng từ</button>';
  } else if (!d.chi_doc && d.trang_thai !== 'Da huy') {
    chan += '<button class="btn gh" id="htCtMb" style="margin:0;flex:1">🏦 Chuyển khoản</button>';
  }
  if (d.con_tu_choi_duoc && d.duoc_tu_choi) {
    chan += '<button class="btn" id="htCtTc" style="margin:0;flex:1;background:#b3261e;border-color:#b3261e">Từ chối hoàn tiền</button>';
  }
  var b = frame('Phiếu hoàn tiền', html, chan ? { footer: chan } : undefined);
  if (soat) htSoatTai(document.getElementById('htSoat'), d.name);

  b.querySelectorAll('[data-htgoanh]').forEach(function (n) {
    n.onclick = function (e) {
      e.stopPropagation();
      htGoAnhBangChung(d, n.getAttribute('data-htgoanh'), n.getAttribute('data-ten'));
    };
  });
  b.querySelectorAll('.htcanh').forEach(function (n) {
    n.onclick = function () { rndXemAnh(n.getAttribute('data-url')); };
  });
  var nMb = document.getElementById('htCtMb');
  if (nMb) nMb.onclick = function () { htMbBiz(d.name); };
  var nTc = document.getElementById('htCtTc');
  if (nTc) nTc.onclick = function () { htFormTuChoi(d.name); };
  var nGd = document.getElementById('htCtGd');
  if (nGd) nGd.onclick = function () { htFormGdVao(d); };
  var nKs = document.getElementById('htCtKsAuto');
  if (nKs) nKs.onclick = function () { htKhopSepayTuDong(d); };
  var nBoBo = document.getElementById('htBoBo');
  if (nBoBo) nBoBo.onclick = function () { return boBoSepay('hoan_tien', d.name, function () { return htChiTiet(d.name, d.cua_doc); }); };
  var nKt2 = document.getElementById('htCtKsTay');
  if (nKt2) nKt2.onclick = function () { htFormGdRa(d); };
  var nSl = document.getElementById('htCtSinhLai');
  if (nSl) nSl.onclick = function () { htSinhLai(d); };

  var nUncN = document.getElementById('htUncNut');
  var nUncT = document.getElementById('htUncTep');
  if (nUncN && nUncT) {
    nUncN.onclick = function () { nUncT.value = ''; nUncT.click(); };
    nUncT.onchange = function () { htUncGui(d, nUncT.files && nUncT.files[0]); };
  }
  b.querySelectorAll('.htuncanh').forEach(function (n) {
    n.onclick = function () { htUncPhongTo(d.name, n.getAttribute('data-tep'), n.getAttribute('data-ten'), d.chi_doc); };
  });
  b.querySelectorAll('.htunctep').forEach(function (n) {
    n.onclick = function () { htUncTaiTep(d.name, n.getAttribute('data-tep'), n.getAttribute('data-ten'), d.chi_doc); };
  });
  b.querySelectorAll('[data-htgounc]').forEach(function (n) {
    n.onclick = function (e) {
      e.stopPropagation();
      htUncGo(d, n.getAttribute('data-htgounc'), n.getAttribute('data-ten'));
    };
  });
  htUncNapAnh(b, d.name, d.chi_doc);
  var nKt = document.getElementById('htUncXong');
  if (nKt) nKt.onclick = function () { htUncKetThuc(d); };

  var nHd = document.getElementById('htHddtMo');
  if (nHd) nHd.onclick = function () { htHddtMo(d); };
  var nHdC = document.getElementById('htHddtChep');
  if (nHdC) nHdC.onclick = function () { htHddtChep(d); };

  var nTtL = document.getElementById('htTtLuu');
  if (nTtL) nTtL.onclick = function () { htTtLuu(d); };
  var nTtG = document.getElementById('htTtGo');
  if (nTtG) nTtG.onclick = function () { htTtGo(d); };
}


/* ---------- Đơn Pancake đã huỷ ----------

Anh Việt 24/08/2026: *"bên ngoài có mã, mà bên trong thì không có mã"*.

Phiếu hoàn của đơn Pancake đã huỷ KHÔNG có hoá đơn nào - đó chính là lý do
luồng ấy tồn tại - nên khối "Đơn gốc" ở trên luôn rỗng và màn chi tiết trước
v292 không hề nói phiếu thuộc đơn nào. Danh sách thì có chip "đơn 92156" vì
chip đó đọc ở ô `ma_don_pancake`, một ô khác hẳn.

Mã đơn ở đây không phải một dòng trang trí: chính chuỗi nội dung chuyển khoản
mang mã này là thứ DUY NHẤT phép đối soát tự động đem dò trên sao kê. */
function htCtDonHuy(d) {
  var v = d.don_huy;
  if (!v) return '';
  var ma = v.ma_hien_thi || v.ma_don || '';
  return '<div class="sec">Đơn đã huỷ</div>' +
    '<div class="card" style="padding:2px 14px 10px">' +
    htCtDong('Mã đơn', ma, 1) +
    (v.ma_don && v.ma_hien_thi && v.ma_don !== v.ma_hien_thi
      ? htCtDong('Mã hệ thống', v.ma_don) : '') +
    htCtDong('Khách', v.ten_khach || '') +
    htCtDong('Điện thoại', v.sdt || '') +
    htCtDong('Tổng đơn', money(v.tong_don) + ' đ', 1) +
    htCtDong('Khách đã chuyển', money(v.da_nhan) + ' đ', 1) +
    (v.ngay_giao ? htCtDong('Ngày giao', String(v.ngay_giao).slice(0, 10)) : '') +
    (v.huy_luc ? htCtDong('Huỷ lúc', String(v.huy_luc).slice(0, 16)) : '') +
    '<div style="font-size:11.5px;color:#6b7280;padding:8px 0 0;line-height:1.55">' +
    'Đơn này chưa từng có hoá đơn trong hệ, nên nội dung chuyển khoản mang mã ' +
    'đơn thay cho mã hoá đơn. Kế toán gõ đúng chuỗi đó thì máy tự khớp được ' +
    'dòng tiền ra.</div></div>';
}

/* ---------- Khớp SePay cho lệnh chi ----------

Anh Việt 24/08/2026: *"trong màn Phiếu hoàn tiền thiếu nút Khớp Sepay và nút
Khớp Sepay thủ công (để tự chọn giao dịch tiền ra)"*.

Trước v292 nút Đối soát chỉ có ở màn DANH SÁCH và quét cả mẻ. Mở một phiếu
đang kẹt ra thì không có gì để bấm, và cũng không có dòng nào nói vì sao nó
kẹt. Nay mỗi phiếu tự quét được chính nó, và khi phép tự động không ăn thì có
đường thứ hai bằng mắt người.

Vì sao nút Đính uỷ nhiệm chi chưa hiện thì phải NÓI RA chứ không lặng lẽ ẩn:
nó phụ thuộc đúng vào bước này, và một cái nút biến mất không giải thích được
là thứ khiến người dùng đi hỏi vòng quanh. */
function htCtKhopSepay(d) {
  if (!d.duoc_doi_chieu || d.trang_thai === 'Da huy') return '';
  var boBo = d.bo_sao_ke_duoc ? '<button class="btn gh" id="htBoBo" style="width:100%;margin:8px 0 0">↩️ Bỏ đối chiếu</button>' : '';
  if (d.da_doi_soat && d.sinh_lai_duoc) {
    /* v523, HT-2026-02900: tiền đã ra mà chứng từ hỏng thì CHƯA có phiếu chi,
       nên nút Đính uỷ nhiệm chi không thể hiện. Câu "bước còn lại là đính uỷ
       nhiệm chi" ở dưới lúc đó là nói sai, người đọc đi tìm một cái nút
       không tồn tại. Thay bằng đúng việc phải làm. */
    return '<div style="margin-top:10px">' +
      '<div style="font-size:12.5px;color:#7f1d1d;line-height:1.6;margin-bottom:8px">' +
      'Tiền đã ra nhưng máy chưa lập được phiếu chi, nên chưa có chỗ đính uỷ nhiệm chi. ' +
      'Bấm nút <b>Sinh lại chứng từ</b> ở cuối màn để máy lập lại; xong là nút Đính uỷ nhiệm chi tự hiện.</div>' +
      boBo + '</div>';
  }
  if (d.da_doi_soat) {
    return '<div style="font-size:12px;color:#065f46;background:#f0fdf4;' +
      'border:1px solid #a7f3d0;border-radius:9px;padding:9px 11px;margin-top:9px;' +
      'line-height:1.6">Lệnh chi đã khớp sao kê' +
      (d.nguoi_khop_tay ? ' (do <b>' + h(d.nguoi_khop_tay) + '</b> chọn tay)' : ' tự động') +
      '. Bước còn lại là đính uỷ nhiệm chi rồi ghi sổ.</div>' + boBo;
  }
  return '<div style="margin-top:10px">' +
    '<div style="font-size:12.5px;color:#374151;line-height:1.6;margin-bottom:8px">' +
    'Phiếu chưa khớp dòng tiền ra nào. Máy dò trên sao kê theo chuỗi ' +
    '<b>' + h(d.noi_dung_ck || '(chưa có)') + '</b>. Kế toán gõ nội dung khác ' +
    'chuỗi này thì phải chọn tay.</div>' +
    '<button class="btn gh" id="htCtKsAuto" style="margin:0;width:100%">🔄 Khớp SePay</button>' +
    '<button class="btn gh" id="htCtKsTay" style="margin:8px 0 0;width:100%">🔎 Khớp SePay thủ công</button>' +
    '<div style="font-size:11.5px;color:#92400e;background:#fffbeb;border:1px solid #fde68a;' +
    'border-radius:9px;padding:9px 11px;margin-top:9px;line-height:1.6">' +
    'Nút <b>Đính uỷ nhiệm chi</b> ở cuối màn chỉ hiện sau bước này, vì phiếu chi ' +
    'chỉ ra đời khi tiền đã thật sự rời tài khoản. Khớp xong là nút tự hiện.</div>' +
    '</div>';
}

async function htSinhLai(d) {
  busy(true);
  var kq;
  try { kq = await api('vagabond.hoan_tien.sinh_lai', { ho_so: d.name }); }
  catch (e) { busy(false); return baoTin((e && e.message) || 'Chưa sinh lại được chứng từ.', 'Lỗi'); }
  busy(false);
  if (kq && kq.ok) {
    toast(kq.da_xong_truoc ? 'Phiếu này vừa được máy lập đủ chứng từ. Giờ đính uỷ nhiệm chi được rồi.'
      : 'Đã lập lại chứng từ. Giờ đính uỷ nhiệm chi được rồi.', 4500);
    return htChiTiet(d.name, d.cua_doc);
  }
  baoTin((kq && kq.loi) || 'Hệ thống vẫn chưa lập được chứng từ. Báo quản trị hệ thống.', 'Chưa sinh được');
  return htChiTiet(d.name, d.cua_doc);
}

async function htKhopSepayTuDong(d) {
  busy(true);
  var kq;
  try { kq = await api('vagabond.hoan_tien.doi_soat', { ho_so: d.name, so_ngay: 45 }); }
  catch (e) { busy(false); return baoTin((e && e.message) || 'Chưa quét được sao kê.', 'Lỗi'); }
  busy(false);
  if (kq && kq.da_khop) {
    toast('Đã khớp lệnh chi và sinh chứng từ.', 4500);
    return htChiTiet(d.name, d.cua_doc);
  }
  var xx = (kq && kq.xem_xet) || [];
  var chan = xx.filter(function (x) { return x.vi_sao && !x.trung_voi; });
  if (chan.length) return baoTin(chan.map(function (x) { return x.vi_sao; }).join('\n'), 'Cần kiểm tra tài khoản SePay');
  if (xx.length) {
    /* Co dong gan dung nhung khong danh dau duoc: noi ro con so lech, roi
       day thang sang duong chon tay. Bao "khong tim thay" o day la noi sai. */
    return baoTin('Máy tìm được dòng tiền ra khớp nội dung nhưng số tiền lệch: ' +
      'sao kê ' + money(xx[0].tien_chuyen) + ' đ, phiếu ' + money(xx[0].tien_phieu) + ' đ. ' +
      'Anh chị xem lại rồi dùng nút Khớp SePay thủ công.', 'Cần người xem');
  }
  baoTin('Chưa thấy dòng tiền ra nào mang nội dung "' + (d.noi_dung_ck || '') + '". ' +
    'Nếu tiền đã chuyển rồi thì bấm Khớp SePay thủ công để chọn đúng dòng.',
    'Chưa khớp được');
}

/* Chon TAY dong tien ra. Man nay khong tu quyet gi ca: may loc ra ung vien,
   nguoi nhin va chi, va ten nguoi chi duoc ghi lai ngay tren phieu. */
async function htFormGdRa(d) {
  return scrKhopSepay({loai:'hoan_tien', ma:d.name, lop:'htgdra', chon:function (gd,tien) { return htKhopTay(d,gd,tien); }});
}

async function htKhopTay(d, gd, tien) {
  var lech = Math.abs(Number(tien || 0) - Number(d.so_tien || 0));
  var cau = 'Gắn ' + (gd.charAt(0) === '[' ? JSON.parse(gd).length + ' dòng sao kê' : 'giao dịch ' + gd) + ' (' + money(tien) + ' đ) vào phiếu ' + d.name + '.' +
    (lech > 1 ? ' Số tiền LỆCH ' + money(lech) + ' đ so với phiếu.' : '') +
    ' Máy sẽ đánh dấu đã đối soát và sinh chứng từ.';
  var ok = await confirmSheet('Khớp lệnh chi thủ công', cau, 'Đúng, khớp phiếu này', lech > 1);
  if (!ok) return;
  busy(true);
  try {
    var kq = await api('vagabond.hoan_tien.khop_tay', { ho_so: d.name, gd: gd });
    busy(false);
    toast((kq && kq.nhac) || 'Đã khớp.', 5000);
    if (kq && kq.loi) baoTin(kq.loi, 'Chứng từ chưa sinh được');
  } catch (e) {
    busy(false);
    return baoTin((e && e.message) || 'Chưa khớp được.', 'Lỗi');
  }
  htChiTiet(d.name, d.cua_doc);
}


/* ---------- Hoá đơn điện tử của đơn gốc ----------

Anh Việt 20/08/2026: chị Dung cần xuất hoá đơn thay thế cho đơn đã hoàn tiền,
nên phải thấy ngay mã hoá đơn đã xuất và bấm một phát sang được M-Invoice.

Khối này CHỈ ĐỌC và CHỈ mở liên kết. Không phát hành, không ký, không huỷ,
không sửa tờ nào - anh Việt đã dặn sau lần phải đi xoá tay hoá đơn bên
M-Invoice ngày 13/08. */
function htCtHddt(d) {
  var v = d.hddt;
  var h_ = '<div class="sec">Hoá đơn điện tử của đơn gốc</div>' +
    '<div class="card" style="padding:12px 14px">';
  if (!v) {
    return h_ + '<div style="font-size:12.5px;color:#6b7280;line-height:1.6">' +
      'Đơn gốc chưa xuất hoá đơn điện tử, hoặc đơn này không xuất hoá đơn. ' +
      'Không có gì để lập hoá đơn thay thế.</div></div>';
  }
  h_ += htCtDong('Mã hoá đơn', v.ma || '', 1) +
    (v.trang_thai ? htCtDong('Trạng thái bên M-Invoice', v.trang_thai) : '') +
    (v.so_bao_mat ? htCtDong('Mã tra cứu', v.so_bao_mat) : '');
  h_ += '<button class="btn gh" id="htHddtMo" style="margin:9px 0 0;width:100%">' +
    '🔗 Xem hoá đơn bên M-Invoice</button>';
  if (!v.da_khai_mau) {
    h_ += '<button class="btn gh" id="htHddtChep" style="margin:8px 0 0;width:100%">' +
      '📋 Chép mã tra cứu</button>' +
      '<div style="font-size:11.5px;color:#92400e;background:#fffbeb;border:1px solid #fde68a;' +
      'border-radius:9px;padding:9px 11px;margin-top:8px;line-height:1.6">' +
      'Nút trên đang mở trang chủ M-Invoice chứ chưa nhảy thẳng tới tờ hoá đơn, ' +
      'vì hệ thống chưa biết đường dẫn sâu của họ. Kế toán mở một tờ bất kỳ bên đó, ' +
      'chép đường dẫn trên thanh địa chỉ gửi quản trị hệ thống, khai vào Cài đặt một ' +
      'lần là từ đó bấm một phát ra đúng tờ.</div>';
  }
  h_ += htCtThayThe(d, v);
  return h_ + '</div>';
}

/* ---------- Nối mã hoá đơn THAY THẾ ----------

Chị Dung 20/08/2026: *"không cần nút click vào M-Invoice vì mỗi hoá đơn bên
M-Invoice không có link riêng. Chị ấy sẽ tự tìm hoá đơn rồi tự thay thế."*
Anh Việt: *"ví dụ hoá đơn đã thay thế rồi thì em viết luồng automation để nối
mã hoá đơn đã thay thế đó vào đơn hàng trước đó và vào phiếu hoàn tiền luôn
được không?"*

Nên khối này KHÔNG thay thế hoá đơn. Việc thay thế chị Dung làm tay bên
M-Invoice, ở đây chỉ ghi lại số tờ mới rồi máy tự nối vào cả đơn hàng gốc lẫn
phiếu hoàn tiền, kèm một dòng nhật ký trên đơn. Đó là phần máy làm được mà
không đụng tới hoá đơn đã gửi cơ quan thuế. */
function htCtThayThe(d, v) {
  var tt = (v && v.thay_the) || '';
  if (tt) {
    return '<div style="margin-top:10px;border:1.5px solid #a7f3d0;background:#ecfdf5;' +
      'border-radius:10px;padding:10px 12px">' +
      '<div style="font-size:11.5px;color:#047857;font-weight:700">ĐÃ THAY THẾ BẰNG</div>' +
      '<div style="font-size:15px;font-weight:800;color:#065f46;margin-top:2px;word-break:break-all">' +
      h(tt) + '</div>' +
      (v.thay_the_luc ? '<div style="font-size:11.5px;color:#4b7a63;margin-top:2px">Ghi nhận lúc ' +
        h(String(v.thay_the_luc).slice(0, 16)) + '</div>' : '') +
      '<button class="btn gh" id="htTtGo" style="margin:8px 0 0;width:100%;font-size:14px">' +
      'Ghi nhầm, gỡ ra</button></div>';
  }
  return '<div style="margin-top:10px;border:1.5px dashed #d1d5db;border-radius:10px;padding:10px 12px">' +
    '<div style="font-size:12.5px;color:#374151;line-height:1.6">' +
    'Thay thế xong bên M-Invoice thì dán số tờ mới vào đây. Máy nối luôn vào ' +
    'đơn hàng gốc và phiếu này, không phải mở lại ba nơi.</div>' +
    '<div style="display:flex;gap:8px;margin-top:8px">' +
    '<input id="htTtKh" class="lgi" style="flex:0 0 40%;margin:0" placeholder="Ký hiệu, ví dụ C26TVP">' +
    '<input id="htTtSo" class="lgi" style="flex:1;margin:0" placeholder="Số hoá đơn mới" data-khong-ngan="số hoá đơn" inputmode="numeric">' +
    '</div>' +
    '<button class="btn" id="htTtLuu" style="margin:8px 0 0;width:100%;font-size:15px">' +
    'Nối mã hoá đơn thay thế</button>' +
    '<div style="font-size:11px;color:#9ca3af;margin-top:7px;line-height:1.55">' +
    'Ô này chỉ GHI LẠI con số. Máy không phát hành, không huỷ, không thay thế ' +
    'tờ nào bên cơ quan thuế.</div></div>';
}

async function htTtLuu(d) {
  var so = (document.getElementById('htTtSo') || {}).value || '';
  var kh = (document.getElementById('htTtKh') || {}).value || '';
  if (!String(so).trim()) {
    return baoTin('Chưa nhập số hoá đơn mới. Mở tờ thay thế bên M-Invoice rồi chép số vào ô này.', 'Thiếu số hoá đơn');
  }
  busy(true);
  try {
    var r = await api('vagabond.hoan_tien.ghi_hddt_thay_the', { ma_phieu: d.name, so: so, ky_hieu: kh });
    busy(false);
    toast((r && r.loi_nhan) || 'Đã nối mã hoá đơn thay thế.', 5000);
    htChiTiet(d.name, d.cua_doc);
  } catch (e) {
    busy(false);
    baoTin((e && e.message) || 'Chưa nối được mã.', 'Lỗi');
  }
}

async function htTtGo(d) {
  var ly_do = await hoiChu('Gỡ mã hoá đơn thay thế', 'Vì sao gỡ? Câu này nằm lại trong nhật ký của đơn hàng.', '');
  if (ly_do === null) return;
  if (!String(ly_do || '').trim()) {
    return baoTin('Phải ghi lý do thì mới gỡ được. Ô này trống lại mà không ai biết vì sao là chỗ sinh ra hiểu nhầm.', 'Thiếu lý do');
  }
  busy(true);
  try {
    var r = await api('vagabond.hoan_tien.go_hddt_thay_the', { ma_phieu: d.name, ly_do: ly_do });
    busy(false);
    toast((r && r.loi_nhan) || 'Đã gỡ.', 4000);
    htChiTiet(d.name, d.cua_doc);
  } catch (e) {
    busy(false);
    baoTin((e && e.message) || 'Chưa gỡ được.', 'Lỗi');
  }
}

function htHddtMo(d) {
  var v = d.hddt || {};
  var u = v.lien_ket || v.host;
  if (!u) {
    return baoTin('Chưa khai host M-Invoice trong Cài đặt nên hệ thống chưa biết mở đi đâu.', 'Thiếu cấu hình');
  }
  window.open(u, '_blank', 'noopener');
}

function htHddtChep(d) {
  var v = d.hddt || {};
  var t = v.so_bao_mat || v.so || '';
  if (!t) return toast('Đơn này không có mã tra cứu.', 3000);
  try {
    navigator.clipboard.writeText(t);
    toast('Đã chép mã tra cứu ' + t + '. Dán vào ô tra cứu bên M-Invoice.', 5000);
  } catch (e) {
    baoTin('Mã tra cứu: ' + t, 'Vui lòng chép tay');
  }
}


/* ---------- Uỷ nhiệm chi và kết thúc phiếu ----------

Anh Việt 19/08/2026: đính uỷ nhiệm chi -> sales lấy gửi khách -> hoàn thành
-> máy tự ghi sổ. Trước đó phiếu đi tới "Đã đối soát" rồi đứng lại vĩnh
viễn, vì bước ghi sổ nằm trên Desk chứ không nằm trên màn này.

Vì sao vẫn để HAI nhịp chứ không ghi sổ ngay lúc đính tệp: chị Dung chốt
16/08 rằng nút ghi sổ phải nằm trong tay kế toán. Và giữa hai nhịp đó chính
là khoảng Sales tải tệp về gửi khách. Gộp làm một thì mất đúng khoảng ấy. */
function htCtUnc(d) {
  var tep = d.unc || [];
  /* Cờ "đã có UNC hay chưa" đọc thẳng từ máy chủ chứ không đếm lại mảng ở
     đây. Máy chủ đếm tệp thật trên phiếu chi ngay lúc hỏi; đếm lại ở màn
     là mở đường cho hai bên nói hai con số khác nhau (QT-19). */
  var coUnc = !!d.co_unc;
  var h_ = '<div class="sec">Uỷ nhiệm chi và kết thúc phiếu</div>' +
    '<div class="card" style="padding:12px 14px">';

  if (coUnc && tep.length) {
    /* Anh UNC ve thanh HINH NHO chu khong con la mot dong ten tep
       IMG_xxx.jpg (anh Viet 20/08/2026: "Dung the img de render anh duoi
       dang Thumbnail nho, click vao thi phong to"). Ruot anh di qua duong
       tai_unc cua may chu chu khong qua /private/files: tep dinh vao
       Payment Entry ma Sales khong co quyen doc doctype do, dua duong dan
       tho la Sales bam vao chi nhan 403. */
    var anhUnc = tep.filter(function (t) { return t.la_anh && t.tep; });
    var tepKhac = tep.filter(function (t) { return !(t.la_anh && t.tep); });
    /* Nut X o goc tung o (anh Viet 24/08/2026). Chi bay ra khi phieu CHUA
       ket thuc: ghi so roi thi to UNC la chung tu cua but toan da nam
       trong so, go ra la lam thung ho so giai trinh thue. Backend chan
       lan nua, khong tin mot minh man hinh. */
    var goDuocUnc = !!d.dinh_duoc_unc;
    if (anhUnc.length) {
      h_ += '<div style="display:flex;gap:13px 10px;flex-wrap:wrap;margin:7px 0">' +
        anhUnc.map(function (t) {
          return oTep({
            cho: 1, ten: t.ten, co: 86,
            lop: 'htuncanh',
            mo: 'data-tep="' + h(t.tep) + '" data-ten="' + h(t.ten) + '"',
            go: goDuocUnc ? 'data-htgounc="' + h(t.tep) + '" data-ten="' + h(t.ten) + '"' : ''
          });
        }).join('') + '</div>' +
        '<div style="font-size:11.5px;color:#4b7a63;margin-bottom:7px">Bấm vào ảnh để ' +
        'phóng to, trong ảnh phóng to có nút tải về gửi khách.' +
        (goDuocUnc ? ' Đính nhầm thì bấm dấu ✕ ở góc để gỡ.' : '') + '</div>';
    }
    h_ += tepKhac.map(function (t) {
      return '<div style="display:flex;gap:9px;align-items:center;' +
        'border:1.5px solid #d1fae5;background:#f0fdf4;border-radius:10px;' +
        'padding:9px 11px;margin-bottom:7px">' +
        '<div class="htunctep" data-tep="' + h(t.tep || '') + '" data-ten="' + h(t.ten) + '" ' +
        'style="display:flex;gap:9px;align-items:center;cursor:pointer;flex:1;min-width:0">' +
        '<div style="flex:none;font-size:17px">📄</div>' +
        '<div style="flex:1;min-width:0">' +
        '<div style="font-size:13px;font-weight:700;color:#065f46;word-break:break-all">' +
        h(t.ten) + '</div>' +
        '<div style="font-size:11.5px;color:#4b7a63">Đính lúc ' +
        h(String(t.luc || '').slice(0, 16)) + ' · bấm để tải về gửi khách</div></div></div>' +
        (goDuocUnc
          ? '<span data-htgounc="' + h(t.tep || '') + '" data-ten="' + h(t.ten) + '" ' +
            'title="Gỡ tệp này" style="flex:none;display:inline-flex;width:28px;height:28px;' +
            'align-items:center;justify-content:center;border-radius:50%;background:#c0392b;' +
            'color:#fff;cursor:pointer;font-size:14px;font-weight:700">✕</span>'
          : '') +
        '</div>';
    }).join('');
  } else {
    h_ += '<div style="font-size:12.5px;color:#6b7280;line-height:1.6;padding-bottom:4px">' +
      'Chưa có uỷ nhiệm chi nào. Dòng sao kê SePay <b>không</b> thay được UNC khi ' +
      'giải trình với cơ quan thuế, nên phiếu chỉ khép lại được sau khi có tệp này.</div>';
  }

  if (d.dinh_duoc_unc) {
    h_ += '<button class="btn gh" id="htUncNut" style="margin:6px 0 0;width:100%">📎 ' +
      (coUnc ? 'Đính thêm uỷ nhiệm chi' : 'Đính uỷ nhiệm chi') + '</button>' +
      '<input type="file" id="htUncTep" accept="image/*,application/pdf" style="display:none">';
  }
  if (d.ket_thuc_duoc) {
    h_ += '<button class="btn" id="htUncXong" style="margin:8px 0 0;width:100%">✅ Hoàn thành và ghi sổ</button>' +
      '<div style="font-size:11.5px;color:#6b7280;margin-top:6px;line-height:1.55">' +
      'Bấm nút này là máy ghi sổ phiếu chi ' + h(d.phieu_chi || '') + ' và đóng phiếu ' +
      'hoàn tiền. Trước khi bấm, anh chị nhớ gửi tệp trên cho khách.</div>';
  } else if (d.trang_thai === 'Hoan thanh') {
    h_ += '<div style="font-size:12.5px;color:#065f46;background:#f0fdf4;border:1px solid #a7f3d0;' +
      'border-radius:9px;padding:9px 11px;margin-top:8px;line-height:1.6">Phiếu đã kết thúc' +
      (d.nguoi_hoan_thanh ? ' bởi <b>' + h(d.nguoi_hoan_thanh) + '</b>' : '') +
      (d.ngay_hoan_thanh ? ' lúc ' + h(String(d.ngay_hoan_thanh).slice(0, 16)) : '') + '.</div>';
  }
  return h_ + '</div>';
}

/* Go mot anh bang chung dinh nham. Hoi lai truoc khi go: tam nay la thu ke
   toan ngoi xa quay dung de quyet chi, go nham la bo mat can cu cua ho. */
async function htGoAnhBangChung(d, tep, ten) {
  if (!tep) return;
  var ok = await xacNhan(
    'Gỡ ảnh "' + (ten || tep) + '" khỏi phiếu ' + d.name + '?\n\n' +
    'Tệp vẫn còn trên máy chủ, chỉ bỏ khỏi phiếu này. Phiếu không còn ảnh nào thì ' +
    'kế toán sẽ không có căn cứ để quyết chi.',
    'Gỡ ảnh bằng chứng', 'Gỡ');
  if (!ok) return;
  busy(true);
  try {
    await api('vagabond.hoan_tien.go_anh_bang_chung', { ho_so: d.name, tep: tep });
    busy(false);
    toast('Đã gỡ ' + (ten || tep), 3000);
    htChiTiet(d.name, d.cua_doc);
  } catch (e) { busy(false); baoTin(errMsg(e) || 'Không gỡ được ảnh', 'Lỗi'); }
}

/* Go mot uy nhiem chi dinh nham. Hoi lai truoc khi go: to nay la bang
   chung chi tien cho khach, go nham mot to la Sales gui thieu cho khach. */
async function htUncGo(d, tep, ten) {
  if (!tep) return;
  var ok = await xacNhan(
    'Gỡ "' + (ten || tep) + '" khỏi phiếu chi ' + (d.phieu_chi || '') + '?\n\n' +
    'Tệp vẫn còn trên máy chủ, chỉ bỏ khỏi phiếu này. Gỡ xong nhớ đính lại tờ đúng, ' +
    'không thì phiếu không kết thúc được.',
    'Gỡ uỷ nhiệm chi', 'Gỡ');
  if (!ok) return;
  busy(true);
  try {
    await api('vagabond.hoan_tien.go_unc', { ho_so: d.name, tep: tep });
    busy(false);
    toast('Đã gỡ ' + (ten || tep), 3000);
    htChiTiet(d.name, d.cua_doc);
  } catch (e) { busy(false); baoTin(errMsg(e) || 'Không gỡ được tệp', 'Lỗi'); }
}

/* Nap hinh nho cua tung anh UNC sau khi man da ve. Goi mot luot, moi anh
   mot yeu cau rieng de anh nao hong khong keo do anh khac. */
async function htUncNapAnh(b, hoSo, chiDoc) {
  var o = b.querySelectorAll('.htuncanh');
  for (var i = 0; i < o.length; i++) {
    var n = o[i];
    try {
      var r = await api(chiDoc ? 'vagabond.hoan_tien.tai_tep_ht' : 'vagabond.hoan_tien.tai_unc', {
        ho_so: hoSo, tep: n.getAttribute('data-tep'), co: 'nho'
      });
      /* Chi thay o CHO ben trong, KHONG dung n.innerHTML: nut X la con
         cua chinh o nay, ghi de ca ruot la nut X bien mat. */
      var oCho = n.querySelector('.tt');
      if (oCho) {
        var anh = document.createElement('img');
        anh.src = 'data:' + r.mime + ';base64,' + r.b64;
        anh.alt = '';
        anh.style.cssText = oCho.style.cssText.replace(/font-size:[^;]*;?/, '') +
          ';object-fit:cover;display:block;border-radius:10px;border:1.5px solid #d1fae5';
        oCho.replaceWith(anh);
      }
    } catch (e) {
      var oLoi = n.querySelector('.tt');
      if (oLoi) { oLoi.textContent = '🚫'; oLoi.title = (e && e.message) || ''; }
    }
  }
}

/* Phong to mot anh UNC: keo ban day du roi mo overlay co nut tai ve. */
async function htUncPhongTo(hoSo, tep, ten, chiDoc) {
  toast('Đang tải ảnh gốc...', 2000);
  var r;
  try { r = await api(chiDoc ? 'vagabond.hoan_tien.tai_tep_ht' : 'vagabond.hoan_tien.tai_unc', { ho_so: hoSo, tep: tep, co: 'lon' }); }
  catch (e) { return toast((e && e.message) || 'Không tải được ảnh', 5000); }
  var url = 'data:' + r.mime + ';base64,' + r.b64;
  var ov = document.createElement('div');
  ov.style.cssText = 'position:fixed;inset:0;z-index:9999;background:rgba(0,0,0,.92);' +
    'display:flex;align-items:center;justify-content:center;padding:16px';
  ov.innerHTML = '<img src="' + url + '" style="max-width:100%;max-height:88%;border-radius:8px">' +
    '<div style="position:absolute;top:calc(env(safe-area-inset-top,0px) + 12px);right:18px;' +
    'color:#fff;font-size:32px;line-height:1">&times;</div>' +
    '<a download="' + h(ten || r.ten || 'uy-nhiem-chi') + '" href="' + url + '" ' +
    'style="position:absolute;bottom:calc(env(safe-area-inset-bottom,0px) + 18px);' +
    'left:50%;transform:translateX(-50%);background:#16a34a;color:#fff;text-decoration:none;' +
    'font-weight:800;font-size:14px;border-radius:12px;padding:11px 22px">⬇️ Tải về gửi khách</a>';
  ov.onclick = function (e) { if (e.target.tagName !== 'A' && e.target.tagName !== 'IMG') ov.remove(); };
  document.body.appendChild(ov);
}

/* Tai mot tep UNC khong phai anh (PDF...) ve may qua duong tai_unc. */
async function htUncTaiTep(hoSo, tep, ten, chiDoc) {
  toast('Đang tải tệp...', 2000);
  var r;
  try { r = await api(chiDoc ? 'vagabond.hoan_tien.tai_tep_ht' : 'vagabond.hoan_tien.tai_unc', { ho_so: hoSo, tep: tep, co: 'lon' }); }
  catch (e) { return toast((e && e.message) || 'Không tải được tệp', 5000); }
  var a = document.createElement('a');
  a.href = 'data:' + r.mime + ';base64,' + r.b64;
  a.download = ten || r.ten || 'uy-nhiem-chi';
  document.body.appendChild(a);
  a.click();
  a.remove();
}

function htUncGui(d, file) {
  if (!file) return;
  /* Không nén, không đổi định dạng: uỷ nhiệm chi là chứng từ gốc để giải
     trình thuế, chỉnh một pixel cũng là chỉnh chứng từ. Chỉ chặn tệp quá
     nặng ngay tại đây để người bấm biết liền, máy chủ vẫn chặn lần nữa. */
  if (file.size > 12 * 1024 * 1024) {
    return toast('Tệp nặng quá 12 MB nên máy không nhận. Vui lòng xuất lại bản PDF nhỏ hơn.', 4500);
  }
  var fr = new FileReader();
  fr.onload = async function () {
    var url = String(fr.result || '');
    toast('Đang tải uỷ nhiệm chi lên...', 2500);
    try {
      var kq = await api('vagabond.hoan_tien.dinh_unc', {
        ho_so: d.name, ten: file.name || 'uy-nhiem-chi.pdf', noi_dung: url
      });
      toast((kq && kq.ghi_chu) || 'Đã đính uỷ nhiệm chi.', 5000);
      htChiTiet(d.name, d.cua_doc);
    } catch (e) {
      toast(h((e && e.message) || 'Không đính được uỷ nhiệm chi'), 6000);
    }
  };
  fr.readAsDataURL(file);
}

async function htUncKetThuc(d) {
  var ok = await hoiCo('Hoàn thành phiếu hoàn tiền',
    'Máy sẽ ghi sổ phiếu chi ' + h(d.phieu_chi || '') + ' và đóng phiếu ' + h(d.name) +
    '. Ghi sổ rồi thì không sửa lại được, chỉ huỷ bút toán mới đổi được. ' +
    'Anh chị đã gửi uỷ nhiệm chi cho khách chưa?', 'Ghi sổ');
  if (!ok) return;
  toast('Đang ghi sổ...', 2500);
  try {
    var kq = await api('vagabond.hoan_tien.hoan_thanh', { ho_so: d.name });
    toast((kq && kq.ghi_chu) || 'Đã kết thúc phiếu.', 5500);
    htChiTiet(d.name, d.cua_doc);
  } catch (e) {
    toast(h((e && e.message) || 'Không kết thúc được phiếu'), 6500);
  }
}


/* Vi sao dong "SePay da nhan" ra 0 - noi thang thay vi de nguoi doc doan.

   Hai nguyen nhan, va cach xu ly khac han nhau. Thieu ma don Pancake thi
   phep doi soat khong co gi de tim, sua o hoa don. Co ma don ma van 0 thi
   khach da tu go noi dung chuyen khoan, phai doi chieu tay. */
function htCtSepayTrong(d) {
  var vi_sao = d.don.ma_pancake
    ? 'Đơn có mã <b>' + h(d.don.ma_pancake) + '</b> nhưng không giao dịch nào ' +
      'mang mã này trong nội dung. Thường là khách tự gõ nội dung chuyển khoản thay vì ' +
      'quét mã QR, nên máy không có gì để bám. Dùng nút đối chiếu tay ở dưới.'
    : 'Hoá đơn này chưa có mã đơn, mà đó là thứ duy nhất phép đối soát dựa vào. ' +
      'Nên con số 0 ở đây <b>không</b> có nghĩa là khách chưa chuyển tiền.';
  return '<div style="font-size:12px;color:#92400e;background:#fffbeb;border:1px solid #fde68a;' +
    'border-radius:9px;padding:9px 11px;margin:8px 0 2px;line-height:1.6">' + vi_sao + '</div>';
}


/* ---------- Đối chiếu tay khoản tiền vào ----------

Máy dò theo MÃ ĐƠN trước, rồi mới xếp phần còn lại theo số tiền. Chọn dòng
nào vẫn là việc của người, và tên người đó được ghi lại ngay cạnh giao dịch.

Anh Việt 24/08/2026: *"Khoản tiền mà khách chuyển khoản bên Pancake thì nó
luôn có mã đơn hàng của Pancake mà, em chỉ việc dò theo mã đó trong nội dung
chuyển khoản thì sẽ ra luôn khoản chính xác."* Trước v294 màn này KHÔNG truyền
mã đơn, nên máy chủ chỉ còn số tiền để bám, và bày ra một danh sách toàn dòng
giống nhau. */
async function htFormGdVao(d) {
  var soTien = Number((d.don && d.don.tong) || d.so_tien || 0);
  var ngay = (d.don && d.don.ngay) || (d.don_huy && String(d.don_huy.ngay_dat || '').slice(0, 10)) || '';
  /* Mã đơn Pancake nằm ở hai chỗ tuỳ loại phiếu: đơn thường thì ở hoá đơn
     gốc, đơn đã huỷ thì ở chính phiếu hoàn. Không có mã thì rơi về mã hoá
     đơn, còn không nữa thì để máy chủ tự nói là chưa dò được. */
  var maDo = (d.don && d.don.ma_pancake) || d.ma_don_pancake || d.hoa_don || '';
  frame('Đối chiếu tiền vào', '<div class="emp"><div class="e1">⏳</div><div>Đang lọc sao kê...</div></div>');
  var kq;
  try {
    kq = await api('vagabond.sepay.tim_gd_vao', {
      so_tien: soTien, ngay: ngay, so_ngay: 30, ma_do: maDo
    });
  } catch (e) {
    frame('Đối chiếu tiền vào', '<div class="emp"><div class="e1">⚠️</div><div>' +
      h((e && e.message) || 'Không lọc được sao kê') + '</div></div>');
    return;
  }
  var rows = (kq && kq.rows) || [];
  var than =
    '<div style="font-size:12.5px;color:#374151;background:#f8fafc;border:1px solid #e5e7eb;' +
    'border-radius:9px;padding:10px 12px;margin-bottom:11px;line-height:1.6">' +
    (kq && kq.ma_do
      ? 'Máy dò theo mã <b>' + h(kq.ma_do) + '</b> trong nội dung chuyển khoản, ' +
        'dòng nào mang mã đó được xếp lên đầu.'
      : h((kq && kq.nhac) || 'Máy chỉ xếp được theo số tiền và ngày.')) +
    ' Số tiền phiếu là <b>' + money(soTien) + ' đ</b>. ' +
    'Chọn đúng dòng khách đã chuyển. Tên anh chị được ghi lại cạnh giao dịch này.</div>';
  if (!rows.length) {
    than += '<div style="font-size:12.5px;color:#b3261e;background:#fef2f2;border:1px solid #fecaca;' +
      'border-radius:9px;padding:10px 12px;line-height:1.6">Không có giao dịch tiền vào nào ' +
      'trong sao kê đang có ở khoảng ngày này. Nếu tiền chắc chắn đã về thì sao kê ' +
      'còn thiếu, báo quản trị hệ thống nạp bù giúp.</div>';
  } else {
    than += rows.map(function (r) {
      /* Phân biệt bằng CẢ màu lẫn CHỮ, không chỉ bằng màu: có bạn không phân
         biệt được màu, và màn này còn được in ra giấy đen trắng. */
      var vien = r.khop_noi_dung ? '#a7f3d0' : (r.dung_tien ? '#bfdbfe' : '#e5e7eb');
      var nen = r.khop_noi_dung ? '#f0fdf4' : (r.dung_tien ? '#eff6ff' : '#fff');
      return '<button class="htgdv" data-gd="' + h(r.name) + '" style="display:block;width:100%;text-align:left;' +
        'border:1.5px solid ' + vien + ';background:' + nen + ';border-radius:11px;padding:10px 12px;margin-bottom:8px">' +
        '<div style="display:flex;gap:8px;align-items:baseline">' +
        '<div style="flex:1;font-weight:800;font-size:14px;color:#0a8a4a">+' + money(r.deposit) + ' đ</div>' +
        '<div style="flex:none;font-size:12px;color:#6b7280">' + h(String(r.date || '')) + '</div></div>' +
        '<div style="font-size:11.5px;color:#6b7280;margin-top:3px;word-break:break-all">' +
        h(String(r.description || '').slice(0, 140)) + '</div>' +
        '<div style="font-size:11px;color:#6b7280;margin-top:3px">' +
        (r.khop_noi_dung ? '✅ khớp mã · ' : '') +
        (r.dung_tien ? 'đúng số tiền' : 'lệch ' + money(Math.abs(r.lech)) + ' đ') +
        '</div></button>';
    }).join('');
  }
  if (d.gd_vao_ct) {
    than += '<button class="btn gh" id="htGdBo" style="margin:6px 0 0;width:100%">Bỏ gắn giao dịch hiện tại</button>';
  }
  var b = frame('Đối chiếu tiền vào', than);
  b.querySelectorAll('.htgdv').forEach(function (n) {
    n.onclick = function () { htGdGan(d.name, n.getAttribute('data-gd')); };
  });
  var nBo = document.getElementById('htGdBo');
  if (nBo) nBo.onclick = function () { htGdGan(d.name, ''); };
}


async function htGdGan(ma, gd) {
  try {
    await api('vagabond.hoan_tien.gan_gd_vao', { ho_so: ma, gd: gd });
    toast(gd ? 'Đã gắn giao dịch ' + gd : 'Đã bỏ gắn giao dịch', 3500);
  } catch (e) {
    toast((e && e.message) || 'Không gắn được giao dịch', 5000);
    return;
  }
  htChiTiet(ma);
}


/* ---------- Form từ chối hoàn tiền ----------

Lý do bắt buộc, và kiểm ở CẢ hai nơi. Ở đây kiểm để người bấm biết ngay mà
sửa; ở máy chủ kiểm vì đó mới là chỗ chặn thật (QT-19). Câu chữ này về sau
là thứ duy nhất giải thích được vì sao khách không nhận được tiền. */
function htFormTuChoi(ma) {
  var goi = [
    'Khách đổi ý, không yêu cầu hoàn nữa',
    'Ảnh bằng chứng không hợp lệ',
    'Đơn đã được xử lý bằng cách khác',
    'Sai số tiền, lập lại phiếu mới'
  ];
  var than =
    '<div style="font-size:12.5px;color:#b3261e;background:#fef2f2;border:1px solid #fecaca;' +
    'border-radius:9px;padding:10px 12px;margin-bottom:12px;line-height:1.6">' +
    'Từ chối là chặn hẳn một khoản tiền sắp ra. Phiếu chuyển sang <b>Đã huỷ</b>, ' +
    'không bị xoá, và máy sẽ không tự đối soát phiếu này nữa.</div>' +
    '<div style="display:flex;gap:6px;flex-wrap:wrap;margin-bottom:9px">' +
    goi.map(function (g, i) {
      return '<button class="httcg" data-g="' + h(g) + '" style="border:1.5px solid #e5e7eb;background:#fff;' +
        'color:#374151;border-radius:999px;padding:6px 12px;font-size:12px;font-weight:600">' + h(g) + '</button>';
    }).join('') + '</div>' +
    '<textarea id="htTcLd" rows="4" placeholder="Lý do từ chối (bắt buộc, ít nhất 5 ký tự)" ' +
    'style="width:100%;border:1.5px solid #e5e7eb;border-radius:10px;padding:11px 12px;font-size:13.5px;' +
    'font-family:inherit;box-sizing:border-box"></textarea>';

  var hop = hopKhung('Từ chối hoàn tiền', than,
    '<button class="btn gh" id="htTcHuy" style="margin:0;flex:1">Thôi</button>' +
    '<button class="btn" id="htTcOk" style="margin:0;flex:1;background:#b3261e;border-color:#b3261e">Xác nhận từ chối</button>');
  hop.box.querySelector('.x').onclick = hop.dong;
  hop.box.querySelector('#htTcHuy').onclick = hop.dong;
  var o = hop.box.querySelector('#htTcLd');
  hop.box.querySelectorAll('.httcg').forEach(function (n) {
    n.onclick = function () {
      var g = n.getAttribute('data-g');
      o.value = o.value.trim() ? (o.value.trim() + '. ' + g) : g;
      o.focus();
    };
  });
  hop.box.querySelector('#htTcOk').onclick = async function () {
    var ld = (o.value || '').trim();
    if (ld.length < 5) {
      return baoTin('Phải ghi rõ lý do từ chối, ít nhất 5 ký tự. Câu này sẽ nằm lại trong ' +
        'hồ sơ và là thứ duy nhất giải thích được vì sao khách không nhận được tiền.', 'Chưa gửi được');
    }
    busy(true);
    try {
      var kq = await api('vagabond.hoan_tien.tu_choi', { ho_so: ma, ly_do: ld });
      busy(false);
      hop.dong();
      toast(kq.ghi_chu || 'Đã từ chối phiếu', 3500);
      htDsData = null;
      go(scrHoanTien, true);
    } catch (e) { busy(false); }
  };
}


/* ---------- Xuất thông tin chuyển khoản cho MB Biz ----------

Đi đúng nếp hồ sơ thanh toán APP đang chạy: ba dạng của cùng một thông
tin, vì ba dạng phục vụ ba việc khác nhau.

  đọc bằng mắt   - kiểm trước khi bấm, tránh chuyển nhầm người
  dán vào tệp lô - mỗi cột một ô Excel, khỏi tách tay
  riêng nội dung - dán vào ô Nội dung trên MB Biz

Nội dung chuyển khoản là chỗ quan trọng nhất của cả màn này: nó chính là
sợi dây để SePay tìm đường về đúng phiếu. Gõ tay hoặc sửa một chữ là dòng
tiền ra đó thành mồ côi, và kế toán phải khớp tay. */
async function htMbBiz(ma) {
  busy(true);
  var kq;
  try { kq = await api('vagabond.hoan_tien.thong_tin_chuyen_khoan', { ho_so: ma }); }
  catch (e) { busy(false); return baoTin((e && e.message) || 'Không dựng được thông tin', 'Lỗi'); }
  busy(false);

  var o = function (nhan, gtri, dam) {
    return '<div style="display:flex;gap:10px;padding:9px 0;border-bottom:1px solid #f2f4f7">' +
      '<div style="flex:0 0 38%;font-size:12px;color:#6b7280">' + h(nhan) + '</div>' +
      '<div style="flex:1;font-size:13.5px;' + (dam ? 'font-weight:800' : 'font-weight:600') +
      ';word-break:break-all">' + h(gtri || '(chưa khai)') + '</div></div>';
  };
  var than =
    (kq.nhac ? '<div style="font-size:12.5px;color:#b3261e;background:#fef2f2;border:1px solid #fecaca;border-radius:9px;padding:9px 11px;margin-bottom:11px;line-height:1.6">' + h(kq.nhac) + '</div>' : '') +
    '<div class="card" style="padding:2px 14px 8px;margin-bottom:12px">' +
    o('Số tài khoản', kq.so_tk, 1) +
    o('Tên người thụ hưởng', kq.ten_ck, 1) +
    o('Ngân hàng', kq.ngan_hang) +
    o('Số tiền', money(kq.so_tien) + ' đ', 1) +
    o('Nội dung', kq.noi_dung_ck, 1) +
    '</div>' +
    '<div style="font-size:11.5px;color:#9ca3af;line-height:1.6;margin-bottom:4px">' +
    'Nội dung chuyển khoản phải giữ <b>nguyên si</b>: SePay dò đúng chuỗi này để tự khớp ' +
    'về phiếu ' + h(kq.ma) + '. Sửa một chữ là dòng tiền ra thành mồ côi, phải khớp tay.' +
    '</div>' +
    (kq.da_doi_soat
      ? '<div style="font-size:12px;color:#0a8a4a;font-weight:700;margin-top:8px">Phiếu này ngân hàng đã báo tiền ra, không cần chuyển lại.</div>'
      : '');

  var hop = hopKhung('Chuyển khoản MB Biz', than,
    '<button class="btn gh" id="htMbCk" style="margin:0;flex:1">Chép nội dung</button>' +
    '<button class="btn" id="htMbAll" style="margin:0;flex:1">Chép dòng cho tệp lô</button>');
  hop.box.querySelector('.x').onclick = hop.dong;
  hop.box.querySelector('#htMbCk').onclick = async function () {
    try { await navigator.clipboard.writeText(kq.noi_dung_ck); toast('Đã chép nội dung chuyển khoản', 2500); }
    catch (e) { baoTin(kq.noi_dung_ck, 'Nội dung chuyển khoản'); }
  };
  hop.box.querySelector('#htMbAll').onclick = async function () {
    /* Dòng ngăn bằng Tab do backend dựng, đúng sáu cột của tệp lô MB. Dán
       vào Excel là mỗi cột một ô. Cấu trúc cột nằm ở ngan_hang.tep_lo, KHÔNG
       dựng ở đây - anh Việt chốt 17/08/2026. */
    var chu = kq.tsv || kq.dong_tab;
    try { await navigator.clipboard.writeText(chu); toast('Đã chép, dán thẳng vào tệp lô MB Biz', 3000); }
    catch (e) { baoTin(chu, 'Dòng cho tệp lô MB Biz'); }
    if ((kq.nhac_lo || []).length) baoTin(kq.nhac_lo.join('\n'), 'Có chỗ cần xem lại');
  };
}


/* ================= Kiểm bánh theo MÙA (anh Việt 17/08/2026) =================

Vì sao tách hẳn khỏi bảng kiểm bánh theo ngày
---------------------------------------------
Bảng theo ngày trả lời "hôm nay còn bao nhiêu cái để bán", mỗi sáng đếm lại
từ đầu vì bếp làm mới mỗi ngày.

Bảng mùa trả lời một câu khác: "cả mùa này còn bao nhiêu cái". Hộp MOONLAPIS
in 100 hộp là 100, không có chuyện mai làm thêm. Khách đặt giao ngày 25/09 và
khách đặt giao ngày 02/10 đều ăn vào cùng con số 100 đó.

Nên nguồn hàng ở đây không phải tồn đầu cộng bếp làm, mà là một HẠN MỨC gõ
tay - nhà in giao thêm thì sửa lên, hộp hỏng thì sửa xuống. Kế thừa nguyên si
phần còn lại từ bảng ngày: kéo đơn Pancake, chia Đã đặt / Chờ chốt, đơn kênh
khác đếm từ hoá đơn, trạng thái huỷ và xoá không đếm. */

/* cbNgay, cbData, cbDangTai: riêng cho tab Có thể bán, xem mvVeCoTheBan. */
var MV = { ds: null, mua: null, data: null, xem: 'sp', loc: 'all', tim: '',
  cbNgay: '', cbData: null, cbDangTai: false };

async function scrMuaVuDs() {
  frame('Kiểm bánh theo mùa', '<div class="emp"><div class="e1">⏳</div><div>Đang đọc các mùa vụ...</div></div>');
  var conMan = vgbManNay(scrMuaVuDs);
  var mvKq;
  try { mvKq = await api('vagabond.mua_vu.danh_sach', {}); }
  catch (e) {
    if (!conMan()) return;
    return frame('Kiểm bánh theo mùa',
      '<div class="emp"><div class="e1">🔒</div><div>' + h((e && e.message) || 'Không mở được') + '</div></div>');
  }
  /* Lượt mở cũ về muộn không được ghi đè danh sách của lượt đang hiện. */
  if (!conMan()) return;
  MV.ds = mvKq;
  var ds = (MV.ds && MV.ds.ds) || [];
  var html = '<div style="font-size:11.5px;color:#98a2b3;padding:2px 2px 10px;line-height:1.6">' +
    'Dành cho hàng sản xuất một lô có số lượng giới hạn: bánh trung thu, bánh Tết, ' +
    'panettone. Số lượng sản xuất do mình gõ tay, phần còn lại máy đếm từ đơn đặt.</div>';

  if (!ds.length) {
    html += '<div class="emp"><div class="e1">🌕</div><div>Chưa có mùa vụ nào.</div>' +
      '<div style="font-size:12px;color:#9ca3af;margin-top:6px">Bấm nút bên dưới để lập mùa đầu tiên.</div></div>';
  } else {
    html += '<div class="card">' + ds.map(function (x) {
      var mau = x.dang_chay ? '#0a8a4a' : (x.tinh_trang === 'Da dong' ? '#98a2b3' : '#b45309');
      return '<div class="hub" data-mv="' + h(x.name) + '">' +
        '<div class="hub-i">' + (x.dang_chay ? '🌕' : '🌑') + '</div>' +
        '<div class="hub-t"><div class="t1">' + h(x.ten_mua) + '</div>' +
        '<div class="t2">' + mvNgay(x.tu_ngay) + ' đến ' + mvNgay(x.den_ngay) +
        ' · ' + money(x.so_sp) + ' sản phẩm</div></div>' +
        '<b style="font-size:11.5px;color:' + mau + ';white-space:nowrap">' +
        (x.dang_chay ? 'Đang chạy' : (x.tinh_trang === 'Da dong' ? 'Đã đóng' : 'Chưa tới')) + '</b></div>';
    }).join('') + '</div>';
  }
  /* v1013: mùa đã qua ngày bán cuối thì có thẻ tổng kết, mùa vừa xong mở sẵn. */
  var xongMua = ds.filter(function (x) { return String(x.den_ngay).slice(0, 10) < today(); })
    .sort(function (a, b) { return String(b.den_ngay).localeCompare(String(a.den_ngay)); });
  if (xongMua.length) html += '<div id="mvTk"></div>';

  if (!conMan()) return;
  var b = frame('Kiểm bánh theo mùa', (typeof vgbCapMan === 'function' ? vgbCapMan('KBM') : '') + html, { footer: '<button class="btn" id="mvMoi" style="margin:0">➕ Lập mùa vụ mới</button>' });
  b.querySelectorAll('[data-mv]').forEach(function (n) {
    n.onclick = function () { MV.mua = n.getAttribute('data-mv'); go(scrMuaVu); };
  });
  document.getElementById('mvMoi').onclick = mvLapMua;
  if (xongMua.length) mvTongKet(xongMua, xongMua[0].name, conMan);
}

/* v1013: tổng kết mùa vừa xong để họp: Kho báo vướng gì, bao bì nào về trễ, còn dư bao nhiêu.
   Thẻ tự đọc sau khi danh sách mùa đã hiện; hỏng thì có nút thử lại, không ảnh hưởng danh sách. */
function mvTongKetHtml(r, nhieu, du) {
  /* Việc cần chốt đứng trước; quá năm dòng thì bấm mới mở đủ (luật 17). */
  var ho = r.dong || [], can = ho.filter(function (x) { return !x.xong; }).length;
  var dong = ho.filter(function (x) { return !x.xong; }).concat(ho.filter(function (x) { return x.xong; }));
  function chip(t, c) { return '<span class="st ' + c + '" style="font-size:13px;padding:4px 9px">' + h(t) + '</span>'; }
  return '<div class="sec">Tổng kết ' + h(r.ten) + '</div><div class="card" style="padding:12px 14px">' +
    '<div style="display:flex;flex-wrap:wrap;gap:6px">' + (dong.length ? (can ? chip(can + ' việc cần chốt', 'w') : chip('Không còn việc cần chốt', 'g')) +
      (dong.length > can ? chip(dong.length - can + ' việc hệ thống đã nhớ', 'g') : '') : chip('Chưa ghi nhận vấn đề', 'n')) + '</div>' +
    '<div style="font-size:13px;color:#667085;line-height:1.5;margin-top:8px">Hàng nhận từ ' + h(dmy(r.tu)) + ' tới ' + h(dmy(r.den)) + '. ' +
    (r.so_bao_bi ? r.so_bao_bi + ' mã bao bì của mùa.' : 'Chưa có mã bao bì nào mang tên và năm của mùa này.') + '</div>' +
    (du ? dong : dong.slice(0, 5)).map(function (x) {
      return '<div style="padding:11px 0;border-top:1px solid #f0f2f6;margin-top:10px"><div style="font-size:14.5px;font-weight:700;line-height:1.4;word-break:break-word">' + h(x.tua) + '</div>' +
        '<div style="font-size:13px;color:#5a6070;line-height:1.5;margin:3px 0 7px;word-break:break-word">' + h(x.phu) + '</div>' + chip(x.nhan, x.xong ? 'g' : 'w') + '</div>';
    }).join('') +
    (!du && dong.length > 5 ? '<button type="button" class="btn gh" data-mvtk="them" style="margin-top:12px">Xem thêm ' + (dong.length - 5) + ' dòng</button>' : '') +
    (nhieu ? '<button type="button" class="btn gh" data-mvtk="chon" style="margin-top:12px">Xem mùa khác</button>' : '') + '</div>';
}
async function mvTongKet(ds, mua, conMan) {
  var o = document.getElementById('mvTk'), r, loi = '';
  if (!o) return;
  o.innerHTML = '<div class="card" style="padding:14px;font-size:13.5px;color:#667085">Đang đọc tổng kết mùa...</div>';
  try { r = await api('vagabond.bao_bi.tong_ket', { mua: mua }); } catch (e) { loi = errMsg(e) || 'Không đọc được tổng kết mùa.'; }
  if (!conMan() || document.getElementById('mvTk') !== o) return;
  o.innerHTML = loi ? '<div class="card" style="padding:14px;font-size:13.5px;color:#b3261e">' + h(loi) + '<button type="button" class="btn gh" data-mvtk="lai" style="margin-top:10px">Thử lại</button></div>'
    : mvTongKetHtml(r, ds.length > 1);
  o.onclick = async function (e) {
    var t = e.target.closest('[data-mvtk]');
    if (!t) return;
    if (t.getAttribute('data-mvtk') === 'them') { o.innerHTML = mvTongKetHtml(r, ds.length > 1, 1); return; }
    if (t.getAttribute('data-mvtk') === 'lai') return mvTongKet(ds, mua, conMan);
    var k = await hoiChon('Tổng kết mùa nào?', '', ds.map(function (x) { return { k: x.name, nhan: x.ten_mua, mo_ta: 'Bán ' + dmy(x.tu_ngay) + ' tới ' + dmy(x.den_ngay) }; }), mua);
    if (k && conMan()) mvTongKet(ds, k, conMan);
  };
}

function mvNgay(s) {
  if (!s) return '';
  var p = String(s).split('-');
  return p.length === 3 ? (p[2] + '/' + p[1]) : String(s);
}

async function mvLapMua() {
  var ten = await hoiNhap('Tên mùa vụ, ví dụ "Trung thu 2026"', '');
  if (ten === null) return;
  if (!(ten || '').trim()) return toast('Vui lòng đặt tên cho mùa vụ.', 3500);
  var t1 = await hoiNhap('Bán từ ngày (YYYY-MM-DD)', String(new Date().toISOString().slice(0, 10)));
  if (t1 === null) return;
  var t2 = await hoiNhap('Bán đến ngày (YYYY-MM-DD)', '');
  if (t2 === null) return;
  busy(true);
  try {
    var kq = await api('vagabond.mua_vu.tao_mua', { ten_mua: ten, tu_ngay: t1, den_ngay: t2 });
    busy(false);
    MV.mua = kq.mua;
    toast('Đã lập mùa ' + kq.mua, 3000);
    go(scrMuaVu);
  } catch (e) { busy(false); baoTin((e && e.message) || 'Lập mùa lỗi', 'Không lập được'); }
}

/* ---------- Mở màn và nhịp tự làm mới (anh Việt báo 18/08/2026) ----------

Trước 18/08 màn này ĐỢI cả lượt kéo Pancake mới vẽ ra được. Anh bấm Đồng bộ
Pancake thì màn đứng im ở khung chờ, mãi mãi. Đọc bản ghi thì thấy máy chủ
chạy xong cả ba lần anh bấm, mà màn vẫn nằm ở khung chờ: lượt kéo đi ra
Internet, một lần mạng chập giữa chừng là lời hứa treo và màn kẹt theo.

Nay tách hẳn hai việc. Mở màn thì VẼ NGAY bằng số trong cơ sở dữ liệu, nhanh
và không bao giờ treo được. Việc kéo Pancake giao cho hậu trường, xong thì
nhịp dưới đây tự nạp lại. Máy chủ cũng tự kéo mỗi phút, nên số vẫn mới kể cả
lúc không ai mở màn. */
var MV_NHIP = null;
var MV_GIAY = 30;   /* anh Việt chốt: xin đồng bộ 30 giây một lần khi đang mở màn */
var MV_DAU = '';    /* dấu của lần vẽ trước, để không vẽ lại khi số không đổi */

async function scrMuaVu() {
  frame('Kiểm bánh theo mùa', '<div class="emp"><div class="e1">⏳</div><div>Đang mở bảng...</div></div>');
  try { MV.data = await api('vagabond.mua_vu.bang', { mua: MV.mua }); }
  catch (e) {
    return frame('Kiểm bánh theo mùa',
      '<div class="emp"><div class="e1">⚠️</div><div>' + h((e && e.message) || 'Không đọc được') + '</div></div>');
  }
  MV_DAU = mvDau(MV.data);
  mvVe();
  mvXin();
  mvBatNhip();
}

function mvDau(d) {
  try { return JSON.stringify([(d || {}).dong, (d || {}).lich, (d || {}).dot, (d || {}).dinh_muc]); }
  catch (e) { return String(Math.random()); }
}

/* Còn đứng ở màn mùa vụ không. Nhịp phải tự tắt khi người ta đi chỗ khác,
   nếu không nó chạy ngầm cả buổi và tốn pin điện thoại của các bạn. */
function mvConODay() { return S.stack[S.stack.length - 1] === scrMuaVu; }

function mvTatNhip() { if (MV_NHIP) { clearInterval(MV_NHIP); MV_NHIP = null; } }

function mvBatNhip() {
  mvTatNhip();
  MV_NHIP = setInterval(function () {
    if (!mvConODay()) return mvTatNhip();
    mvXin();
    setTimeout(mvNapLai, 7000);
  }, MV_GIAY * 1000);
}

/* Xin máy chủ kéo Pancake. Trả về ngay, không đợi kéo xong. */
async function mvXin() {
  try { await api('vagabond.mua_vu.xin_dong_bo', { mua: MV.mua }); } catch (e) { }
}

async function mvNapLai() {
  if (!mvConODay()) return mvTatNhip();
  /* Đang mở hộp thoại thì để yên: vẽ lại giữa lúc người ta đang gõ số sản
     xuất là cướp mất ô nhập của họ. Ô tìm nhanh cũng vậy. */
  if (document.querySelector('.sh')) return;
  if (document.activeElement && document.activeElement.id === 'mvTim') return;
  var d;
  try { d = await api('vagabond.mua_vu.bang', { mua: MV.mua }); } catch (e) { return; }
  if (!mvConODay() || document.querySelector('.sh')) return;
  var dau = mvDau(d);
  MV.data = d;
  /* Số không đổi thì không vẽ lại. Vẽ lại mỗi 30 giây mà không có gì mới
     chỉ làm màn giật và làm mất chỗ người ta đang đọc. */
  if (dau === MV_DAU) {
    /* Số không đổi thì không vẽ lại cả màn, nhưng vẫn phải nhích giờ đồng
       bộ, để nhìn là biết hệ đang chạy chứ không phải đang chết. */
    var nMoc = document.getElementById('mvMoc');
    if (nMoc) {
      var moQua = (document.getElementById('mvQua') || {}).open;
      nMoc.innerHTML = mvChuMoc(d);
      if (moQua && document.getElementById('mvQua')) document.getElementById('mvQua').open = true;
    }
    return;
  }
  MV_DAU = dau;
  /* Số cả mùa đổi nghĩa là bảng lịch vừa đổi, mà bảng theo ngày ĐỌC từ bảng
     lịch. Không xoá thì tab Có thể bán giữ số cũ sau mỗi lượt đồng bộ, và
     người dùng nhìn thấy một con số đã chết mà không biết. */
  MV.cbData = null;
  mvVe();
}

/* Nút Kéo đơn ngay: xin kéo rồi nạp lại hai nhịp. Không đợi, không treo. */
async function mvSoatTay() {
  toast('Đang kéo đơn về, số tự cập nhật trong ít giây.', 4000);
  MV.cbData = null;   /* bắt bảng theo ngày xin lại số sau lượt kéo */
  await mvXin();
  setTimeout(mvNapLai, 7000);
  setTimeout(mvNapLai, 16000);
}

function mvVe() {
  var d = MV.data;
  if (!d || !d.co_so) return frame('Kiểm bánh theo mùa', '<div class="emp"><div class="e1">🌑</div><div>Mùa vụ này không còn.</div></div>');
  var ds = d.dong || [];

  var tongSx = 0, tongDat = 0, tongCon = 0;
  ds.forEach(function (x) {
    tongSx += x.san_xuat || 0;
    tongDat += (x.da_dat || 0) + (x.cho_chot || 0) + (x.don_khac || 0);
    tongCon += x.co_the_ban || 0;
  });

  var html =
    '<div style="display:flex;gap:7px;margin-bottom:10px">' +
    mvO('Sản xuất', tongSx, '#374151') + mvO('Đã nhận', tongDat, '#b45309') +
    mvO('Còn bán', tongCon, tongCon < 0 ? '#b3261e' : '#0a8a4a') +
    '</div>' +
    '<div id="mvMoc" style="font-size:11.5px;color:#98a2b3;padding:0 2px 10px;line-height:1.6">' +
    mvChuMoc(d) + '</div>' +
    '<div style="display:flex;gap:7px;margin-bottom:10px">' +
    /* Tab "Có thể bán" (anh Việt 22/08/2026, đổi tên từ "Sản lượng" vì tên cũ
       không đúng bản chất). Cột dựng y hệt màn Kiểm bánh hàng ngày của bánh ổ,
       xem mvVeCoTheBan để biết từng cột lấy ở đâu ra. */
    [['sp', 'Sản phẩm'], ['sl', 'Có thể bán'], ['lich', 'Lịch tháng'],
     ['dot', 'Đợt hàng'], ['dm', 'Định mức'], ['dr', 'Đổi ruột']].map(function (x) {
      var on = MV.xem === x[0];
      return '<button data-mvx="' + x[0] + '" style="flex:1;border:1.5px solid ' + (on ? '#0f766e' : '#e5e7eb') +
        ';background:' + (on ? '#ccfbf1' : '#fff') + ';color:' + (on ? '#0f766e' : '#374151') +
        ';border-radius:9px;padding:8px 4px;font-size:12px;font-weight:' + (on ? '800' : '600') + '">' +
        h(x[1]) + '</button>';
    }).join('') + '</div>' +
    /* v859: Sales nhập dự bán cả mùa cho Thu mua tính nguyên liệu (màn Kế hoạch mua hàng, tab Dự bán). */
    (MV.xem === 'sp' ? '<button class="btn gh" id="mvDuBan" style="margin:0 0 10px;min-height:44px">📈 Nhập dự bán cả mùa</button>' : '');

  html += MV.xem === 'sp' ? mvVeSanPham(ds)
    : MV.xem === 'sl' ? mvVeCoTheBan(d)
    : MV.xem === 'lich' ? mvVeLuoi(d, ds)
    : MV.xem === 'dot' ? mvVeDot(d)
    : MV.xem === 'dr' ? mvVeDoiRuot(d)
    : mvVeDinhMuc(d);

  /* Tab Có thể bán KHÔNG có nút riêng ở chân màn: bếp gõ thẳng vào ô "Bếp
     làm" của từng dòng, đúng cách màn kiểm bánh hàng ngày đang làm (anh Việt
     chốt 22/08/2026 - "bỏ nút này, bếp tự nhập theo cột sản xuất ở trên").
     Hai đường nhập cho cùng một con số là hai đường để gõ nhầm. */
  var nutChinh = MV.xem === 'sl'
    ? ''
    : MV.xem === 'dot'
    ? '<button class="btn gh" id="mvThemDot" style="margin:0;flex:0 0 46%">➕ Khai đợt hàng</button>'
    : MV.xem === 'dm'
      ? '<button class="btn gh" id="mvThemDm" style="margin:0;flex:0 0 46%">➕ Khai định mức</button>'
      : MV.xem === 'dr'
        ? '<button class="btn gh" id="mvThemDr" style="margin:0;flex:0 0 46%">➕ Khai đơn đổi ruột</button>'
        : '<button class="btn gh" id="mvThem" style="margin:0;flex:0 0 46%">➕ Thêm sản phẩm</button>';
  var b = frame('Kiểm bánh theo mùa', html, {
    footer: '<div style="display:flex;gap:8px">' + nutChinh +
      '<button class="btn" id="mvSoat" style="margin:0;flex:1">🔄 Kéo đơn ngay</button></div>'
  });

  b.querySelectorAll('[data-mvx]').forEach(function (n) {
    n.onclick = function () { MV.xem = n.getAttribute('data-mvx'); mvVe(); };
  });
  mvGanNutSx(b);
  b.querySelectorAll('[data-mvloc]').forEach(function (n) {
    n.onclick = function () { MV.loc = n.getAttribute('data-mvloc'); mvVe(); };
  });
  /* Gõ tìm chỉ vẽ lại ĐÚNG khối danh sách, không vẽ lại cả màn: vẽ lại cả
     màn thì ô nhập bị dựng mới và con trỏ nhảy ra ngoài sau mỗi ký tự. */
  var oT = document.getElementById('mvTim');
  if (oT) {
    oT.oninput = function () {
      MV.tim = oT.value || '';
      var kh = document.getElementById('mvDsSp');
      if (!kh) return;
      kh.innerHTML = mvDsSpHtml(ds);
      mvGanNutSx(kh);
    };
  }
  b.querySelectorAll('[data-mvng]').forEach(function (n) {
    n.onclick = function () { mvXemNgay(n.getAttribute('data-mvng')); };
  });
  var nT = document.getElementById('mvThem');
  if (nT) nT.onclick = mvThemSp;
  b.querySelectorAll('[data-cbngay]').forEach(function (n) {
    n.onclick = function () { mvChonNgay(n.getAttribute('data-cbngay')); };
  });
  b.querySelectorAll('[data-cbton]').forEach(function (n) {
    n.onclick = function () { mvSuaTonDau(n.getAttribute('data-cbton')); };
  });
  b.querySelectorAll('[data-cbsua]').forEach(function (n) {
    n.onclick = function () { mvSuaBepLam(n.getAttribute('data-cbsua')); };
  });
  b.querySelectorAll('[data-cbweb]').forEach(function (n) {
    n.onclick = function () {
      mvBamNutWeb(n.getAttribute('data-cbweb'), n.getAttribute('data-tat') === '1');
    };
  });
  var nD = document.getElementById('mvThemDot');
  if (nD) nD.onclick = mvKhaiDot;
  var nM = document.getElementById('mvThemDm');
  if (nM) nM.onclick = mvKhaiDinhMuc;
  var nR = document.getElementById('mvThemDr');
  if (nR) nR.onclick = mvKhaiDoiRuot;
  b.querySelectorAll('[data-mvdrxoa]').forEach(function (n) {
    n.onclick = function () { mvXoaDoiRuot(n.getAttribute('data-mvdrxoa')); };
  });
  b.querySelectorAll('[data-mvdotve]').forEach(function (n) {
    n.onclick = function () { mvDotVe(+n.getAttribute('data-mvdotve'), n.getAttribute('data-ve') === '1' ? 0 : 1); };
  });
  b.querySelectorAll('[data-mvdotxoa]').forEach(function (n) {
    n.onclick = function () { mvXoaDot(+n.getAttribute('data-mvdotxoa')); };
  });
  b.querySelectorAll('[data-mvdmxoa]').forEach(function (n) {
    n.onclick = function () { mvXoaDm(n.getAttribute('data-hop'), n.getAttribute('data-banh')); };
  });
  document.getElementById('mvSoat').onclick = mvSoatTay;
  var nutDb = document.getElementById('mvDuBan');
  if (nutDb) nutDb.onclick = function () { var m = MV.mua; go(function () { return scrKeHoachMua({ mua: m, tab: 'db' }); }); };
}

/* Dòng mốc tách riêng ra hàm vì hai nơi dùng: lần vẽ đầu, và nhịp tự làm
   mới khi số không đổi. Nhịp mà không đụng vào dòng này thì giờ đồng bộ
   đứng yên hàng chục phút, và người nhìn sẽ tưởng hệ chết. */
function mvChuMoc(d) {
  return h(d.ten_mua) + ' · ' + mvNgay(d.tu_ngay) + ' đến ' + mvNgay(d.den_ngay) +
    (d.dong_bo_luc ? ' · đồng bộ ' + h(String(d.dong_bo_luc).slice(11, 16)) : '') + mvChuQua(d.qua);
}

/* v1161: các chương trình tặng quà kèm hộp của mùa, máy đếm lượt (vagabond/qua_tang_don.py). Khai ở màn Khuyến mãi. */
function mvChuQua(ds) {
  ds = (ds || []).slice().sort(function (a, b) { return (b.con ? 1 : 0) - (a.con ? 1 : 0); });
  if (!ds.length) return '';
  var dong = ds.map(function (q) {
    return '<div style="margin-top:6px;font-size:13px;color:' + (q.con ? '#067a5f' : '#667085') + '">🎁 ' + h(q.ten) + ': ' +
      (q.so_mon ? money(q.da_mon) + '/' + money(q.so_mon) + ' món, ' : '') + money(q.da) + (q.so ? '/' + money(q.so) : '') + ' đơn' + (q.den_ngay ? ', tới hết ' + mvNgay(q.den_ngay) : '') + (q.con ? '' : '. Đã ngừng tặng') + '</div>';
  });
  if (dong.length === 1) return '<div id="mvQua">' + dong[0] + '</div>';
  /* Từ hai chương trình thì một dòng đếm, bấm mới mở: chương trình cũ dồn lại không đẩy hàng tab xuống (Codex #1160). */
  var con = ds.filter(function (q) { return q.con; }).length;
  return '<details id="mvQua" style="font-size:13px"><summary style="min-height:44px;line-height:44px;cursor:pointer;color:' + (con ? '#067a5f' : '#667085') + '">🎁 ' +
    ds.length + ' chương trình tặng quà, ' + (con ? con + ' đang chạy' : 'đã ngừng hết') + '</summary>' + dong.join('') + '</details>';
}

function mvGanNutSx(root) {
  root.querySelectorAll('[data-mvgo]').forEach(function (n) {
    n.onclick = function () { mvGoKhoiMua(n.getAttribute('data-mvgo')); };
  });
  root.querySelectorAll('[data-mvnhain]').forEach(function (n) {
    n.onclick = function () { mvSuaNhaIn(n.getAttribute('data-mvnhain')); };
  });
  root.querySelectorAll('[data-mvsx]').forEach(function (n) {
    n.onclick = function () { mvSuaSx(n.getAttribute('data-mvsx')); };
  });
}

function mvO(nhan, so, mau) {
  return '<div style="flex:1;background:#fff;border:1px solid #e5e7eb;border-radius:11px;padding:9px 10px;text-align:center">' +
    '<div style="font-size:11px;color:#9ca3af">' + h(nhan) + '</div>' +
    '<b style="font-size:17px;color:' + mau + '">' + money(so) + '</b></div>';
}

/* ---------- Chip lọc và ô tìm nhanh (anh Việt 18/08/2026) ----------

Mùa trung thu này bảng đã 19 dòng và còn dài thêm mỗi lần thêm món. Cuộn hết
bảng để tìm một mã, giữa lúc đang có khách trên điện thoại, là chậm.

Bốn chip em chọn đúng bốn câu sales hỏi bảng này, xếp theo mức gấp:
  BÁN LỐ trước nhất  - đã có đơn không giao được, phải gọi khách NGAY
  SẮP HẾT            - còn dưới 10 phần trăm, cần chốt đợt hàng mới
  CÒN BÁN            - danh sách để chào khách
  THEO HỘP           - bánh chỉ làm theo hộp, xem để bếp biết phải làm bao nhiêu

Chip nào không có mã nào thì ẩn hẳn, để hàng chip không bao giờ dài quá màn. */
var MV_NGUONG_SAP_HET = 10;   /* phần trăm, khớp NGUONG_CANH_BAO bên mua_vu.py */

/* Nguon cung gop HAI o (anh Việt chốt 21/08/2026): nhà in giao vỏ hộp, bếp
   làm ruột bánh. Hai số không trùng nhau nên cộng. */
function mvNguonCung(x) { return (x.san_xuat || 0) + (x.nha_in_giao || 0); }

/* Số CÒN BÁN ĐƯỢC THẬT. Với dòng là hộp thì máy chủ đã lấy số nhỏ hơn giữa
   vỏ hộp còn và ruột ghép được, trả về trong con_thuc_te. Màn hình KHÔNG tự
   tính lại (QT-19): hai nơi cùng giữ một luật là sẽ lệch nhau vào một ngày
   không ai đoán trước. Bản cũ chưa có ô này thì lùi về co_the_ban. */
function mvCon(x) {
  return (x.con_thuc_te === undefined || x.con_thuc_te === null)
    ? (x.co_the_ban || 0) : x.con_thuc_te;
}

function mvNhomCua(x) {
  if (x.khong_tran) return 'hop';
  var con = mvCon(x);
  if (con < 0) return 'lo';
  var sx = mvNguonCung(x);
  if (sx > 0 && (con * 100 / sx) < MV_NGUONG_SAP_HET) return 'het';
  if (sx <= 0 && con <= 0) return 'het';
  return 'con';
}

/* Bán lố lên đầu, rồi sắp hết, rồi còn bán, cuối cùng là bánh theo hộp.
   Trong cùng nhóm thì mã ít còn lại nhất lên trước. Trước 18/08 bảng xếp
   theo thứ tự dòng trong cơ sở dữ liệu, tức là không theo thứ tự nào cả. */
var MV_THU_TU = { lo: 0, het: 1, con: 2, hop: 3 };

function mvSapXep(ds) {
  return (ds || []).slice().sort(function (a, b) {
    var ta = MV_THU_TU[mvNhomCua(a)], tb = MV_THU_TU[mvNhomCua(b)];
    if (ta !== tb) return ta - tb;
    return (a.co_the_ban || 0) - (b.co_the_ban || 0);
  });
}

/* Bỏ dấu tiếng Việt trước khi so khớp. Trên điện thoại, giữa lúc đang nói
   chuyện với khách, gần như không ai gõ đủ dấu: gõ "dua" phải ra "Dứa Bưởi"
   và "Dừa Sáp". Bắt được lúc nghiệm thu v211, khi gõ "dua" thì màn trả về
   không có mã nào khớp trong khi mùa có hai món dứa dừa. */
function mvKhongDau(s) {
  s = String(s || '').toLowerCase();
  try { s = s.normalize('NFD').replace(/[\u0300-\u036f]/g, ''); } catch (e) { }
  return s.replace(/đ/g, 'd');
}

function mvKhop(x, q) {
  /* v583: tim theo tung tu, bo dau, bo dau cau (vgbKhop). */ 
  return vgbKhop([x.ten_banh, x.ma_hang, x.nhan_ngan], q);
}

function mvLocDs(ds) {
  var r = mvSapXep(ds).filter(function (x) { return mvKhop(x, MV.tim); });
  r = r.filter(function (x) { return locQua(MV.loc, function (k) { return k === 'all' || mvNhomCua(x) === k; }); });
  return r;
}

function mvVeSanPham(ds) {
  if (!ds.length) {
    return '<div class="emp"><div class="e1">📦</div><div>Chưa có sản phẩm nào trong mùa.</div>' +
      '<div style="font-size:12px;color:#9ca3af;margin-top:6px">Bấm Thêm sản phẩm để đặt số lượng sản xuất, ' +
      'hoặc bấm Kéo đơn ngay để máy tự kéo về từ đơn đặt.</div></div>';
  }
  var dem = { all: ds.length, lo: 0, het: 0, con: 0, hop: 0 };
  ds.forEach(function (x) { dem[mvNhomCua(x)]++; });
  var CHIP = [
    ['all', 'Tất cả', '#101828'],
    ['lo', 'Bán lố', '#b3261e'],
    ['het', 'Sắp hết', '#b45309'],
    ['con', 'Còn bán', '#0a8a4a'],
    ['hop', 'Theo hộp', '#7c3aed']
  ];
  return '<div style="padding:0 2px 9px">' + locGon([{ ten: 'Tình trạng', tap: MV.loc === 'all' ? '' : MV.loc, html: '<div style="display:flex;gap:6px">' +
    CHIP.map(function (c) {
      if (!dem[c[0]] && c[0] !== 'all') return '';
      var on = MV.loc === c[0];
      return '<button class="posc' + (on ? ' posc-on' : '') + '" data-mvloc="' + c[0] + '" style="flex:0 0 auto;border:1.5px solid ' +
        (on ? c[2] : '#e5e7eb') + ';background:' + (on ? c[2] : '#fff') + ';color:' +
        (on ? '#fff' : c[2]) + ';border-radius:999px;padding:6px 13px;font-size:12px;font-weight:800">' +
        h(c[1]) + ' ' + dem[c[0]] + '</button>';
    }).join('') + '</div>' }]) + '</div>' +
    '<div style="padding:0 2px 10px">' +
    '<input id="mvTim" placeholder="Tìm theo tên bánh, mã hàng hoặc nhãn" value="' + h(MV.tim) +
    '" style="width:100%;box-sizing:border-box;border:1px solid #d0d5dd;border-radius:10px;' +
    'padding:11px 12px;font-size:15px;background:#fff;color:#101828"></div>' +
    '<div id="mvDsSp">' + mvDsSpHtml(ds) + '</div>';
}

/* v1229: món này đếm lần cuối lúc nào, ai đếm. Số "còn" bên phải đi theo lần đếm đó. */
function mvDemChu(x) {
  var d = x.dem;
  if (!d) return '';
  return '<div style="font-size:13px;line-height:1.4;color:' + (d.cho_chot ? '#b45309' : '#475467') + '">' + h('Đếm ' + dmy(d.ngay).slice(0, 5) + ' lúc ' + String(d.luc).slice(11, 16) + ' được ' + money(d.so) +
    (d.nguoi ? ', ' + d.nguoi : '') + (d.cho_chot ? '. Số này chưa được tính, cần đếm lại' : '')) + '</div>';
}

function mvDsSpHtml(ds) {
  var loc = mvLocDs(ds);
  if (!loc.length) {
    return '<div class="emp"><div class="e1">🔍</div><div>Không có mã nào khớp.</div>' +
      '<div style="font-size:12px;color:#9ca3af;margin-top:6px">Bỏ bớt điều kiện lọc hoặc xoá ô tìm.</div></div>';
  }
  return '<div class="card">' + loc.map(function (x) {
    var con = mvCon(x);
    /* Bánh chỉ làm theo hộp thì không có trần riêng, nên không có chuyện
       "bán lố": trần thật của nó nằm ở dòng cái hộp. */
    var theoHop = !!x.khong_tran;
    var mau = theoHop ? '#7c3aed' : (con < 0 ? '#b3261e' : (con === 0 ? '#b45309' : '#0a8a4a'));
    /* Hết hàng và bán lố là hai chuyện khác nhau, phải nhìn ra ngay: bán lố
       nghĩa là đã có đơn không giao được, sales phải gọi khách ngay hôm nay. */
    var nhan = theoHop ? 'theo hộp'
      : (con < 0 ? 'BÁN LỐ ' + money(-con) : (con === 0 ? 'HẾT' : 'còn ' + money(con)));
    /* Hai chip anh Việt chốt 18/08/2026: bán lẻ bao nhiêu, theo hộp bao
       nhiêu. Cùng một mã bánh đi ra bằng hai đường và hai đường đó phải
       tách bạch, vì bếp làm theo tổng còn sales bán theo từng đường. */
    var banLe = (x.da_dat || 0) + (x.cho_chot || 0) + (x.don_khac || 0);
    return '<div style="padding:12px 14px;border-bottom:1px solid #f2f4f7">' +
      '<div style="display:flex;gap:10px;align-items:center">' +
      (x.hinh ? '<div style="width:44px;height:44px;flex:none;border-radius:9px;background-image:url(' + x.hinh +
        ');background-size:cover;background-position:center;border:1px solid #e3e6ec"></div>' : '') +
      '<div style="flex:1;min-width:0">' +
      '<b style="font-size:13.5px">' + h(x.ten_banh || x.ma_hang) + '</b>' +
      '<div style="font-size:11px;color:#98a2b3">' + h(x.ma_hang) +
      (x.nhan_ngan ? ' · lịch ghi <b>' + h(x.nhan_ngan) + '</b>' : '') +
      (x.nhom_web || x.loai_web ? ' · web: ' + h([x.nhom_web, x.nhan_size, x.loai_web].filter(Boolean).join(', ')) : '') +
      (x.tran_ngay ? ' · trần ' + money(x.tran_ngay) + '/ngày' : '') + '</div>' + mvDemChu(x) + '</div>' +
      '<div style="text-align:right"><b style="font-size:15px;color:' + mau + '">' + h(nhan) + '</b>' +
      '<div style="font-size:11px;color:#9ca3af">' +
      (theoHop ? 'không đặt trần' : 'trên ' + money(mvNguonCung(x))) + '</div></div></div>' +
      /* Vì sao hộp chỉ còn ngần ấy: do vỏ hay do ruột. Không nói ra thì bếp
         nhìn thấy nhà in giao 100 mà bảng báo còn 35, tưởng bảng sai. */
      (x.la_hop
        ? '<div style="font-size:11.5px;color:#475467;margin-top:6px;padding:7px 9px;' +
          'background:#f8fafc;border:1px solid #e4e7ec;border-radius:8px">' +
          'Vỏ hộp còn <b>' + money(x.co_the_ban || 0) + '</b> · ruột ghép được <b>' +
          money(x.ghep_duoc || 0) + '</b> → bán được <b>' + money(con) + '</b>' +
          ((x.co_the_ban || 0) > con
            ? ' <span style="color:#b45309">· nghẽn ở ruột, bếp cần làm thêm</span>' : '') +
          /* Ba câu, ba tình huống khác nhau. Câu "không ruột nào đặt trần"
             của bản trước 24/08/2026 nói SAI với MOONGARDEN: cả 5 ruột đều
             có bếp nhập sản lượng, chỉ là phép ghép cũ bỏ qua chúng vì cờ
             "không đặt trần". Nay ruột đã khai nguồn cung thì chặn bình
             thường, và chỉ ruột CHƯA khai gì mới bị bỏ qua. */
          (x.ruot_thieu_nguon
            ? '<div style="color:#b45309;margin-top:4px">⚠️ Còn <b>' + money(x.ruot_thieu_nguon) +
              '</b> ruột chưa ai khai nguồn cung, nên số ghép được ở trên là số ' +
              '<b>lạc quan</b>. Vào tab Sản phẩm nhập số bếp làm cho những ruột đó.</div>'
            : x.ruot_khong_rang_buoc
            ? '<div style="color:#b45309;margin-top:4px">⚠️ Chưa ruột nào của hộp này có ' +
              'nguồn cung, nên máy chỉ chặn được theo số vỏ hộp.</div>' : '') +
          '</div>' : '') +
      '<div style="display:flex;gap:6px;margin-top:8px;font-size:11.5px;flex-wrap:wrap;align-items:center">' +
      mvChip('Bán lẻ', banLe, '#0f766e') +
      /* Banh le bi hop an di. Chip nay quan trong hon ve ngoai cua no: truoc
         18/08 hai thu dem doc lap, nen ban 2000 hop van thay banh le "con
         192" trong khi lo banh do da vao het trong hop. */
      mvChip('Theo hộp', x.trong_hop, '#7c3aed') +
      (banLe || x.trong_hop
        ? '<span style="color:#aeb4bf;font-size:11px">tổng ' + money(banLe + (x.trong_hop || 0)) + '</span>'
        : '<span style="color:#aeb4bf;font-size:11px">chưa có đơn nào</span>') +
      (x.la_hop ? '<span>Hộp chỉ nhận số nhà in giao. Ruột tính từ các dòng bánh lẻ.</span>' :
      '<button data-mvsx="' + h(x.ma_hang) + '" style="margin-left:auto;border:1.5px solid #0f766e;' +
      'background:#fff;color:#0f766e;border-radius:8px;padding:5px 11px;font-size:11.5px;font-weight:800">' +
      '✏️ Bếp làm ' + money(x.san_xuat) + '</button>' ) +
      '<button data-mvnhain="' + h(x.ma_hang) + '" style="border:1.5px solid #7c3aed;' +
      'background:#fff;color:#7c3aed;border-radius:8px;padding:5px 11px;font-size:11.5px;font-weight:800">' +
      '🖨️ Nhà in ' + money(x.nha_in_giao || 0) + '</button>' +
      /* Nút gỡ. Máy TỰ đưa vào bảng mọi mã BASS bán trong khoảng ngày của
         mùa, nên hàng của mùa khác lọt vào là chuyện sẽ còn xảy ra: Bánh Bá
         Trạng là hàng Tết Đoan Ngọ, bán tại quầy đúng một cái, thế là nằm
         trong mùa Trung thu. Không có nút này thì không ai gỡ ra được. */
      '<button data-mvgo="' + h(x.ma_hang) + '" title="Gỡ khỏi mùa" ' +
      'style="border:1.5px solid #fecdca;background:#fff;color:#b3261e;border-radius:8px;' +
      'padding:5px 10px;font-size:12px;font-weight:800">✕</button></div>' +
      (banLe ? '<div style="font-size:11px;color:#98a2b3;margin-top:6px">Bán lẻ gồm: đã đặt ' +
        money(x.da_dat) + ' · chờ chốt ' + money(x.cho_chot) + ' · kênh khác ' + money(x.don_khac) +
        '</div>' : '') +
      (x.ten_khach_cho ? '<div style="font-size:11px;color:#b45309;margin-top:6px">Đang chờ chốt: ' +
        h(String(x.ten_khach_cho).slice(0, 120)) + '</div>' : '') +
      '</div>';
  }).join('') + '</div>';
}

function mvChip(nhan, so, mau) {
  if (!so) return '';
  return '<span style="background:#f5f6f8;border-radius:999px;padding:4px 9px;color:' + mau + ';font-weight:700">' +
    h(nhan) + ' ' + money(so) + '</span>';
}

/* Lịch theo ngày: anh Việt yêu cầu "tạo bảng các ngày trong tháng thể hiện
   những ngày nào có khách đã đặt bao nhiêu hộp". Chỉ hiện ngày CÓ đơn - một
   mùa dài ba tháng mà kê đủ 90 dòng thì cuộn mãi không thấy ngày cao điểm. */
function mvVeLich(d, ds) {
  var lich = d.lich || { ngay: [], o: {} };
  if (!lich.ngay.length) {
    return '<div class="emp"><div class="e1">📅</div><div>Chưa có đơn nào trong mùa.</div>' +
      '<div style="font-size:12px;color:#9ca3af;margin-top:6px">Bấm Kéo đơn ngay để kéo đơn về.</div></div>';
  }
  var ten = {};
  ds.forEach(function (x) { ten[x.ma_hang] = x.ten_banh || x.ma_hang; });

  return '<div class="card">' + lich.ngay.map(function (ng) {
    var o = lich.o[ng] || {};
    var tong = 0;
    Object.keys(o).forEach(function (m) { tong += (o[m].chot || 0) + (o[m].cho || 0); });
    var dong = Object.keys(o).sort().map(function (m) {
      var v = o[m];
      return '<div style="display:flex;gap:8px;font-size:11.5px;padding:3px 0">' +
        '<div style="flex:1;min-width:0;color:#374151">' + h(String(ten[m] || m).slice(0, 42)) + '</div>' +
        '<b style="color:#0f766e">' + money(v.chot || 0) + '</b>' +
        (v.cho ? '<span style="color:#b45309">+' + money(v.cho) + ' chờ</span>' : '') + '</div>';
    }).join('');
    return '<div style="padding:11px 14px;border-bottom:1px solid #f2f4f7">' +
      '<div style="display:flex;align-items:center;gap:8px;margin-bottom:4px">' +
      '<b style="font-size:13px">' + h(mvNgayDay(ng)) + '</b>' +
      '<b style="margin-left:auto;font-size:14px;color:#0f172a">' + money(tong) + '</b></div>' +
      dong + '</div>';
  }).join('') + '</div>';
}

function mvNgayDay(s) {
  var p = String(s).split('-');
  if (p.length !== 3) return String(s);
  var thu = ['Chủ nhật', 'Thứ hai', 'Thứ ba', 'Thứ tư', 'Thứ năm', 'Thứ sáu', 'Thứ bảy'];
  var dt = new Date(s + 'T00:00:00');
  return thu[dt.getDay()] + ' ' + p[2] + '/' + p[1];
}

async function mvLuuO(ma, truong, gia_tri) {
  busy(true);
  try {
    await api('vagabond.mua_vu.luu_o', { mua: MV.mua, ma_hang: ma, truong: truong, gia_tri: gia_tri });
    MV.data = await api('vagabond.mua_vu.bang', { mua: MV.mua });
    busy(false); mvVe();
  } catch (e) { busy(false); baoTin((e && e.message) || 'Lưu lỗi', 'Không lưu được'); }
}

/* Ba ô cùng nói về một dòng nên gom vào một bảng chọn, thay vì rải ba nút
   trên một hàng đã chật. Ô Sản xuất vẫn là ô hay dùng nhất nên đứng đầu. */
async function mvSuaSx(ma) {
  var x = null;
  (MV.data.dong || []).forEach(function (r) { if (r.ma_hang === ma) x = r; });
  if (!x) return;
  var ten = String(x.ten_banh || ma).slice(0, 40);
  sheet('Cài đặt cho "' + ten + '"', [
    { value: 'san_xuat', label: 'Bếp làm được cả mùa', phu: 'đang là ' + money(x.san_xuat || 0) + ' · nhà in giao để ở nút riêng' },
    { value: 'tran_ngay', label: 'Trần mỗi ngày', phu: x.tran_ngay ? 'đang là ' + money(x.tran_ngay) + '/ngày' : 'chưa đặt, lịch tháng không cảnh báo' },
    { value: 'nhan_ngan', label: 'Nhãn ngắn hiện trong ô lịch', phu: x.nhan_ngan ? 'đang là ' + x.nhan_ngan : 'máy tự đặt' },
    {
      value: 'khong_tran', label: x.khong_tran ? 'Bỏ đánh dấu "chỉ làm theo hộp"' : 'Đánh dấu "chỉ làm theo hộp"',
      phu: x.khong_tran ? 'nhắc bán lố trở lại cho mã này' : 'không đặt trần riêng, không nhắc bán lố, không lên chip cảnh báo'
    },
    /* v693: ba ô quyết cách bánh hiện trên tab In season của web đặt bánh. */
    { value: 'nhom_web', label: 'Nhóm trên web', phu: x.nhom_web ? 'đang là ' + x.nhom_web : 'chưa đặt, bánh đứng một thẻ riêng trên web' },
    { value: 'nhan_size', label: 'Nhãn size trên web', phu: x.nhan_size ? 'đang là ' + x.nhan_size : 'chưa đặt, ví dụ Bánh lớn 680gr' },
    { value: 'loai_web', label: 'Loại trên web', phu: x.loai_web ? 'đang là ' + x.loai_web : 'chưa chọn, web bán như hàng mùa vụ thường' }
  ], '', async function (it) {
    if (it.value === 'khong_tran') return mvLuuO(ma, 'khong_tran', x.khong_tran ? 0 : 1);
    if (it.value === 'nhom_web' || it.value === 'nhan_size') {
      var chu = await hoiNhap(it.value === 'nhom_web'
        ? 'Tên thẻ bánh trên web, ví dụ Classic Panettone. Các mã cùng tên nhóm gộp thành một thẻ. Để trống là đứng riêng.'
        : 'Chữ khách thấy khi chọn size, ví dụ Bánh lớn 680gr hoặc Bánh Mini 250gr.', String(x[it.value] || ''));
      if (chu === null) return;
      return mvLuuO(ma, it.value, String(chu).trim());
    }
    if (it.value === 'loai_web') {
      return sheet('Loại trên web của "' + ten + '"', [
        { value: 'Panettone', label: 'Panettone', phu: 'nhận theo thứ đã cài, không cờ lời chúc, không dĩa nĩa, có sốt chấm' },
        { value: 'Bûche', label: 'Bûche', phu: 'đặt trước theo số ngày đã cài, cờ lời chúc và phụ kiện như bánh sinh nhật' },
        { value: 'Khác', label: 'Khác', phu: 'hàng mùa vụ thường, không có lịch riêng' },
        { value: 'bo_chon', label: 'Bỏ chọn', phu: 'như Khác' }
      ], x.loai_web || 'bo_chon', function (l) { return mvLuuO(ma, 'loai_web', l.value === 'bo_chon' ? '' : l.value); });
    }
    if (it.value === 'nhan_ngan') {
      var n = await hoiNhap('Nhãn ngắn hiện trong ô lịch tháng (tối đa 6 chữ)', String(x.nhan_ngan || ''));
      if (n === null) return;
      return mvLuuO(ma, 'nhan_ngan', String(n).trim());
    }
    var nhan = it.value === 'san_xuat'
      ? 'Bếp làm được cả mùa bao nhiêu "' + ten + '"'
      : 'Bếp làm được tối đa bao nhiêu "' + ten + '" trong MỘT ngày (0 là không theo dõi)';
    var v = await hoiNhap(nhan, String(it.value === 'san_xuat' ? (x.san_xuat || 0) : (x.tran_ngay || 0)));
    if (v === null) return;
    var so = Number(String(v).replace(/[^0-9]/g, ''));
    if (isNaN(so)) return toast('Vui lòng nhập một con số.', 3500);
    mvLuuO(ma, it.value, so);
  });
}

/* ================= TAB SẢN LƯỢNG BẾP THEO NGÀY =================

   Bếp trưởng vào đây nhập "hôm nay làm được bao nhiêu" cho từng vị bánh lẻ.
   Tổng các dòng của một mã chạy vào ô "Bếp làm" của bảng sản phẩm.

   Vì sao không gộp vào ô Sản xuất gõ tay như cũ: gõ tay thì mỗi lần bếp làm
   thêm một mẻ, người gõ phải tự cộng vào số cũ, và cộng nhầm thì không ai
   truy ra được nhầm ở mẻ nào. Nhập theo ngày thì máy cộng, và còn lại một
   sổ để đối chiếu.

   Cùng một mã trong cùng một ngày thì máy chủ CỘNG DỒN vào dòng đã có, vì
   bếp làm hai mẻ sáng chiều là chuyện thường. */
/* ================= TAB CÓ THỂ BÁN (v274) =================

   Anh Việt 22/08/2026: "Cấu hình các cột y chang như màn kiểm bánh hàng ngày
   của bánh ổ và đồng bộ api để tính ra số hộp bánh MOONLAPIS và MOONGARDEN,
   và các vị bánh lẻ có sản xuất dư cho ngày đó để up sale cho khách."

   Cột dựng đúng theo màn /kiem-banh, không thêm không bớt:

     Tồn đầu + Bếp làm - Đã đặt - Phát sinh - Chờ chốt - Kênh khác = CÓ THỂ BÁN

   Khác đúng một chỗ, và chỗ đó nằm ở máy chủ chứ không ở đây: bên bánh ổ tồn
   đầu ngày do người gõ tay theo từng lô NSX, bên mùa vụ không ai gõ, máy CUỘN
   từ ngày đầu mùa tới ngày đang xem. Xem cuon_ton_theo_ngay trong mua_vu.py.

   Dòng HỘP có thêm hai ô "Ruột ghép được" và "BÁN ĐƯỢC THẬT", vì vỏ hộp còn
   300 mà ruột chỉ ghép nổi 40 thì bán được thật là 40. Nhìn một ô là bán lố
   mà không ai biết.

   Số của tab này KHÔNG lấy từ bảng Sản phẩm mà gọi riêng vagabond.mua_vu
   .bang_ngay, vì bảng Sản phẩm là số CẢ MÙA còn ở đây là số CỦA MỘT NGÀY. */

function mvVeCoTheBan(d) {
  var hn = (MV.cbData && MV.cbData.hom_nay) || new Date().toISOString().slice(0, 10);
  if (!MV.cbNgay) MV.cbNgay = mvKep(hn, d.tu_ngay, d.den_ngay);

  var chip = mvChipNgay(d);
  /* Chưa có số của ngày này thì xin về, và trong lúc chờ vẫn vẽ hàng chip để
     người bấm thấy màn phản ứng ngay chứ không đứng hình. */
  if (!MV.cbData || MV.cbData.ngay !== MV.cbNgay) {
    mvTaiNgay();
    return chip + '<div class="emp"><div class="e1">⏳</div><div>Đang tính số của ngày này…</div></div>';
  }

  if (MV.cbData.loi) {
    return chip + '<div class="emp"><div class="e1">⚠️</div><div>' + h(MV.cbData.loi) + '</div>' +
      '<div style="font-size:12px;color:#9ca3af;margin-top:6px">Bấm lại ngày để thử lần nữa.</div></div>';
  }

  var ds = MV.cbData.dong || [];
  if (!ds.length) {
    return chip + '<div class="emp"><div class="e1">📦</div>' +
      '<div>Ngày này chưa có sản phẩm nào.</div>' +
      '<div style="font-size:12px;color:#9ca3af;margin-top:6px">' +
      'Bấm Kéo đơn ngay để kéo đơn về.</div></div>';
  }

  var hop = 0, le = 0;
  ds.forEach(function (x) {
    if (x.la_hop) hop += Math.max(0, x.con_thuc_te || 0);
    /* Bánh chỉ làm theo hộp không phải hàng bán lẻ, cộng vào là hứa với sales
       một con số không bán được. */
    else if (!x.khong_tran) le += Math.max(0, x.co_the_ban || 0);
  });

  return chip +
    '<div style="display:flex;gap:7px;margin-bottom:10px">' +
    mvO('Hộp còn bán', hop, hop > 0 ? '#0a8a4a' : '#9ca3af') +
    mvO('Bánh lẻ dư', le, le > 0 ? '#0a8a4a' : '#9ca3af') +
    '</div>' +
    '<div style="font-size:11.5px;color:#98a2b3;padding:0 2px 9px;line-height:1.6">' +
    'Số của riêng ngày ' + h(mvNgayDay(MV.cbNgay)) + '. Ô <b>Tồn đầu ngày</b> và ' +
    'ô <b>Bếp làm</b> bấm vào gõ được, các ô còn lại máy đếm từ đơn nên không ' +
    'sửa tay. Ô tồn đầu <span style="color:#a16207;font-weight:700">viền vàng</span> ' +
    'là số có người đếm tay, những ngày sau cuộn tiếp từ số đó.</div>' +
    ds.map(mvTheCoTheBan).join('');
}

/* Hàng chip ngày: hôm nay và một tuần tới, kẹp trong khoảng mùa. Một tuần chứ
   không ba ngày như bên bánh ổ, vì bánh trung thu khách đặt trước cả tuần và
   việc sales cần nhất là nhìn ra ngày nào còn trống để đổi ngày giao sang. */
function mvChipNgay(d) {
  var hn = (MV.cbData && MV.cbData.hom_nay) || new Date().toISOString().slice(0, 10);
  var so = (MV.cbData && MV.cbData.so_ngay_chip) || 7;
  var ra = [], x = mvKep(hn, d.tu_ngay, d.den_ngay);
  for (var k = 0; k < so; k++) {
    if (x > String(d.den_ngay)) break;
    ra.push(x);
    x = mvNgaySau(x);
  }
  if (ra.indexOf(MV.cbNgay) < 0) ra.unshift(MV.cbNgay);
  return '<div style="padding:0 0 10px">' + locGon([{ ten: 'Ngày giao', ngay: 1, html: '<div style="display:flex;gap:6px">' +
    ra.map(function (ng) {
      var on = ng === MV.cbNgay;
      return '<button class="posc' + (on ? ' posc-on' : '') + '" data-cbngay="' + h(ng) + '" style="flex:0 0 auto;border:1.5px solid ' +
        (on ? '#0f766e' : '#e5e7eb') + ';background:' + (on ? '#ccfbf1' : '#fff') +
        ';color:' + (on ? '#0f766e' : '#374151') + ';border-radius:999px;padding:6px 13px;' +
        'font-size:12px;font-weight:' + (on ? '800' : '600') + ';white-space:nowrap">' +
        h(mvNgayDay(ng)) + (ng === hn ? ' ·' : '') + '</button>';
    }).join('') + '</div>' }]) + '</div>';
}

function mvKep(x, a, b) {
  x = String(x || ''); a = String(a || ''); b = String(b || '');
  if (a && x < a) return a;
  if (b && x > b) return b;
  return x;
}

/* Cộng một ngày, TỰ ghép chuỗi chứ tuyệt đối không đi qua toISOString.

   Anh Việt bắt được 22/08/2026: cả bảy chip đều ghi "Thứ bảy 22/08".

   Vì sao: new Date('2026-08-22T00:00:00') là nửa đêm GIỜ MÁY, tức 17h00 ngày
   21 giờ UTC. toISOString() trả về giờ UTC nên cắt ra được '2026-08-21', lùi
   đúng một ngày. Cộng 1 vào rồi cắt lại thành 22 - vòng tròn, ngày không bao
   giờ nhích. Máy ở Việt Nam (UTC+7) là dính chắc chắn, không phải ngẫu nhiên.

   Đây cũng chính là bẫy mà _ngay_tao bên máy chủ phải chừa, chỉ khác đầu. */
function mvNgaySau(s) {
  var p = String(s).split('-');
  var dt = new Date(+p[0], +p[1] - 1, +p[2]);
  dt.setDate(dt.getDate() + 1);
  return dt.getFullYear() + '-' +
    ('0' + (dt.getMonth() + 1)).slice(-2) + '-' + ('0' + dt.getDate()).slice(-2);
}

/* Một thẻ sản phẩm. Bố cục ô đúng thứ tự màn kiểm bánh hàng ngày để bếp và
   sales chuyển qua lại giữa hai màn mà không phải học lại chỗ nào nằm đâu. */
function mvTheCoTheBan(x) {
  var ban = x.la_hop ? (x.con_thuc_te || 0) : (x.co_the_ban || 0);
  /* Bánh mang cờ "không đặt trần" là bánh CHỈ làm theo hộp: bánh 80g trong
     MOONGARDEN và MOONLAPIS không có lô riêng nên không có hạn mức riêng, và
     số của nó âm là chuyện bình thường chứ không phải bán lố. Tô đỏ ở đây là
     báo động giả, và báo động giả thì lần sau không ai tin nữa. Máy chủ cũng
     loại đúng những dòng này khỏi phép chặn bán lố, xem con_sau_khi_them. */
  var theoHop = !x.la_hop && x.khong_tran;
  var mauBan = theoHop ? '#6b7280' : (ban < 0 ? '#b3261e' : (ban > 0 ? '#0a8a4a' : '#9ca3af'));
  var nenBan = theoHop ? '#f9fafb' : (ban < 0 ? '#fef3f2' : (ban > 0 ? '#ecfdf5' : '#f9fafb'));
  var dd = String(MV.cbNgay).slice(8, 10) + '/' + String(MV.cbNgay).slice(5, 7);

  var o = '';
  /* Ô Tồn đầu ngày gõ được từ v291 (anh Việt 23/08/2026, cho Loan Anh sửa số
     cho khớp số đếm thật). Ô này KHÁC ô Bếp làm ở một chỗ quan trọng: tồn đầu
     không phải số được lưu, nó là số máy cuộn ra. Gõ vào đây là CẮT ĐỨT phép
     cuộn tại đúng ngày này, và mọi ngày sau đó cuộn tiếp từ con số vừa gõ.
     Vì vậy phải hiện dấu cho biết ô đang là số đếm tay chứ không phải số máy
     tính: không có dấu thì ba hôm sau số vênh mà không ai truy được vì sao. */
  o += mvOTonDau(x);
  o += x.la_hop
    ? mvOCb('Nhà in giao ' + dd, x.bep_lam, '#374151')
    : mvOCb('Bếp làm ' + dd, x.bep_lam, '#0f766e', x.ma_hang);
  o += mvOCb('Đã đặt', x.da_dat, '#b45309');
  o += mvOCb('Phát sinh', x.phat_sinh, '#b45309');
  o += mvOChu('Khách phát sinh', x.ten_khach_ps);
  o += mvOCb('Chờ chốt', x.cho_chot, '#7c3aed');
  o += mvOChu('Khách chờ', x.ten_khach_cho);
  o += mvOCb('Kênh khác', x.don_khac, '#0369a1');
  o += mvOChu('Đơn kênh khác', x.ten_khach_khac);
  if (!x.la_hop && (x.trong_hop || 0)) o += mvOCb('Nằm trong hộp', x.trong_hop, '#6b7280');
  if (x.la_hop) {
    o += mvOCb('Vỏ hộp còn', x.co_the_ban, '#374151');
    /* Ba trạng thái khác nhau, ba câu khác nhau. Câu cũ gộp cả ba thành
       "chưa khai định mức ruột" và nói SAI với MOONGARDEN: hộp đó khai đủ 5
       ruột, chỉ là cả 5 đều mang cờ "không đặt trần" nên phép ghép ngược bỏ
       qua hết (anh Việt bắt được 22/08/2026). */
    /* Ô này là cái quyết định số BÁN ĐƯỢC của hộp, nên phải nói thật đang
       biết bao nhiêu. Ngày 24/08/2026 nó im lặng trả 0 rồi màn hình rơi về
       số vỏ hộp 1.557 trong khi ruột chỉ ghép được 15 - anh Việt bắt được. */
    o += x.chua_khai_dinh_muc
      ? mvOChu('Ruột ghép được', 'chưa khai định mức ruột cho hộp này')
      : x.ruot_khong_rang_buoc
      ? mvOChu('Ruột ghép được', 'chưa ruột nào có nguồn cung, ' +
        'nên chỉ số vỏ hộp chặn được')
      : x.ruot_thieu_nguon
      ? mvOCb('Ruột ghép được ⚠️', x.ghep_duoc, '#b45309')
      : mvOCb('Ruột ghép được', x.ghep_duoc, '#374151');
    if (x.ruot_thieu_nguon) {
      o += mvOChu('Lưu ý', 'còn ' + money(x.ruot_thieu_nguon) +
        ' ruột chưa khai nguồn cung, số ghép được là số lạc quan');
    }
  }

  return '<div class="card" style="padding:11px 12px;margin-bottom:9px">' +
    '<div style="display:flex;align-items:center;gap:9px;margin-bottom:9px">' +
    (x.hinh
      ? '<img src="' + h(x.hinh) + '" style="width:38px;height:38px;border-radius:9px;object-fit:cover;flex:0 0 auto">'
      : '<div style="width:38px;height:38px;border-radius:9px;background:#f2f4f7;flex:0 0 auto"></div>') +
    '<div style="flex:1;min-width:0">' +
    '<div style="font-size:13px;font-weight:800;color:#0f172a;overflow:hidden;text-overflow:ellipsis;white-space:nowrap">' +
    h(x.ten_banh || x.ma_hang) + '</div>' +
    '<div style="font-size:11px;color:#9ca3af">' + h(x.ma_hang) +
    (x.la_hop ? ' · hộp' : (theoHop ? ' · chỉ làm theo hộp' : '')) + '</div>' +
    mvNutWeb(x) + '</div>' +
    '<div style="flex:0 0 auto;text-align:right;background:' + nenBan +
    ';border-radius:9px;padding:5px 11px">' +
    '<div style="font-size:10px;color:#9ca3af;font-weight:700">' +
    (theoHop ? 'THEO HỘP' : 'BÁN ĐƯỢC') + '</div>' +
    '<b style="font-size:19px;color:' + mauBan + '">' + money(ban) + '</b></div></div>' +
    '<div style="display:flex;flex-wrap:wrap;gap:6px">' + o + '</div></div>';
}

/* Công tắc tạm ngừng bán một mã trên web đặt bánh.

   Anh Việt 27/08/2026: *"có vài trường hợp bất khả kháng, còn tồn nhưng phải
   tắt, không bán được hôm đó"*. Cùng một công tắc với màn Kiểm bánh hằng
   ngày - phép thật nằm ở vagabond/tat_ban_web.py, không có bản thứ hai.

   Nút nói rõ NGÀY BÁN LẠI chứ không chỉ nói đang tắt. Một ô có / không thì
   tắt xong tắt mãi, hôm sau bếp làm được mà web vẫn không hiện, và không ai
   nhớ ra là hôm kia có người bấm tắt. */
function mvNutWeb(x) {
  var tat = !!x.tat_web;
  return '<button class="btn gh" data-cbweb="' + h(x.ma_hang) + '" data-tat="' + (tat ? 1 : 0) + '"' +
    ' style="margin:4px 0 0;width:auto;padding:4px 10px;font-size:11px;font-weight:700;' +
    'border-radius:999px' +
    (tat ? ';background:#fef2f2;color:#b91c1c;border-color:#fca5a5' : '') + '">' +
    (tat ? '● Tắt bán web' : '○ Đang bán web') + '</button>';
}

async function mvBamNutWeb(ma, dangTat) {
  if (!dangTat) {
    var ok = await xacNhan(
      'Tạm ngừng bán ' + ma + ' trên web đến hết ngày ' + posNgayVn(MV.cbNgay) + '?\n\n' +
      'Kho vẫn giữ nguyên số tồn, chỉ web đặt bánh không hiện mã này. ' +
      'Sang ngày hôm sau tự bán lại.', 'Tạm ngừng bán trên web', 'Tạm ngừng');
    if (!ok) return;
  }
  busy(true);
  try {
    var r = await api('vagabond.tat_ban_web.dat',
      { ma_hang: ma, tat: dangTat ? 0 : 1, den_ngay: MV.cbNgay });
    busy(false);
    toast(r && r.tat
      ? 'Đã tạm ngừng bán ' + ma + ' trên web đến hết ' + posNgayVn(r.den_ngay)
      : 'Đã cho bán lại ' + ma + ' trên web');
    MV.cbData = null;
    mvVe();
  } catch (e) {
    busy(false);
    baoTin((e && e.message) || 'Không đổi được');
  }
}

/* Ô số. Truyền ma_hang vào là ô đó gõ được, và chỉ ô "Bếp làm" mới được truyền
   - mọi ô khác máy đếm từ đơn, mở cho sửa tay là mở đường cho hai con số cãi
   nhau, đúng cái mà cả phân hệ này sinh ra để chấm dứt. */
/* Ô Tồn đầu ngày. Hai bộ mặt: máy cuộn ra thì viền nét đứt xanh như ô Bếp
   làm; có người đếm tay thì viền vàng đậm kèm chữ "đếm tay" và tên người gõ.
   Phân biệt bằng MÀU và bằng CHỮ chứ không chỉ bằng màu, để người mù màu và
   người in ra giấy đen trắng vẫn đọc được. */
function mvOTonDau(x) {
  var chot = x.ton_dau_chot_tay ? 1 : 0;
  var vien = chot
    ? 'border:1.5px solid #f0b100;background:#fffbeb'
    : 'border:1.5px dashed #99f6e4;background:#f0fdfa';
  var ai = String(x.ton_dau_nguoi || '').split('@')[0];
  var duoi = chot
    ? '<div style="font-size:9.5px;color:#a16207;white-space:nowrap;overflow:hidden;' +
      'text-overflow:ellipsis">đếm tay' + (ai ? ' · ' + h(ai) : '') + '</div>'
    : '';
  return '<div data-cbton="' + h(x.ma_hang) + '" style="cursor:pointer;' + vien +
    ';border-radius:9px;padding:6px 9px;min-width:82px;flex:1 1 82px">' +
    '<div style="font-size:10px;color:#9ca3af;white-space:nowrap;overflow:hidden;text-overflow:ellipsis">' +
    'Tồn đầu ngày ✏️</div>' +
    '<b style="font-size:15px;color:' + (chot ? '#a16207' : '#374151') + '">' +
    money(x.ton_dau || 0) + '</b>' + duoi + '</div>';
}

function mvOCb(nhan, so, mau, ma) {
  var sua = ma
    ? ' data-cbsua="' + h(ma) + '" style="cursor:pointer;border:1.5px dashed #99f6e4;background:#f0fdfa'
    : ' style="border:1px solid #eef0f3;background:#fff';
  return '<div' + sua + ';border-radius:9px;padding:6px 9px;min-width:82px;flex:1 1 82px">' +
    '<div style="font-size:10px;color:#9ca3af;white-space:nowrap;overflow:hidden;text-overflow:ellipsis">' +
    h(nhan) + (ma ? ' ✏️' : '') + '</div>' +
    '<b style="font-size:15px;color:' + mau + '">' + money(so || 0) + '</b></div>';
}

function mvOChu(nhan, chu) {
  if (!String(chu || '').trim()) return '';
  return '<div style="border:1px solid #eef0f3;background:#fff;border-radius:9px;padding:6px 9px;flex:1 1 100%">' +
    '<div style="font-size:10px;color:#9ca3af">' + h(nhan) + '</div>' +
    '<div style="font-size:11.5px;color:#475467;line-height:1.5">' + h(chu) + '</div></div>';
}

/* Xin số của một ngày. Cờ mvCbDangTai chặn gọi chồng: hàm vẽ gọi hàm này, và
   không có cờ thì mỗi nhịp tự làm mới lại bắn thêm một lượt gọi nữa. */
async function mvTaiNgay() {
  if (MV.cbDangTai) return;
  MV.cbDangTai = true;
  try {
    var r = await api('vagabond.mua_vu.bang_ngay', { mua: MV.mua, ngay: MV.cbNgay });
    MV.cbData = r;
    /* Máy chủ kẹp ngày vào trong khoảng mùa, nên ngày trả về có thể khác ngày
       xin. Nhận lại theo máy chủ, không thì màn xin đi xin lại mãi một ngày
       nằm ngoài mùa. */
    if (r && r.ngay) MV.cbNgay = r.ngay;
  } catch (e) {
    /* Ghi ngay vào kết quả rỗng chứ KHÔNG để null: hàm vẽ thấy null là gọi lại
       hàm này, và hai cái gọi nhau vòng tròn không bao giờ dứt. */
    MV.cbData = { co_so: 0, ngay: MV.cbNgay, dong: [], loi: (e && e.message) || 'Không đọc được' };
  } finally {
    MV.cbDangTai = false;
  }
  if (MV.xem === 'sl') mvVe();
}

function mvChonNgay(ng) {
  MV.cbNgay = ng;
  MV.cbData = null;
  mvVe();
}

/* Người đếm tay chốt tồn đầu ngày.

   KHÁC ô Bếp làm ở chỗ nguy hiểm nhất: tồn đầu KHÔNG phải số được lưu, nó là
   số máy cuộn ra từ hôm trước. Gõ vào đây là cắt đứt phép cuộn tại đúng ngày
   này, và MỌI NGÀY SAU cuộn tiếp từ con số vừa gõ. Nên phải nói rõ điều đó
   ngay trên hộp hỏi, chứ không để người gõ tưởng mình chỉ sửa một ô.

   Ô đã chốt thì hỏi thêm một nhịp: gõ số mới hay trả về cho máy tự tính. Không
   có đường trả về thì một lần gõ nhầm là kẹt vĩnh viễn, và số 0 không dùng làm
   dấu hiệu xoá được vì 0 là con số đếm được thật (hết sạch hàng). */
async function mvSuaTonDau(ma) {
  var x = null;
  (MV.cbData && MV.cbData.dong || []).forEach(function (y) { if (y.ma_hang === ma) x = y; });
  if (!x) return;
  var ten = x.ten_banh || ma;
  var ngay = mvNgayDay(MV.cbNgay);

  if (x.ton_dau_chot_tay) {
    var ai = String(x.ton_dau_nguoi || '').split('@')[0];
    var chon = await hoiChon(
      'Ô này đang là số đếm tay',
      'Tồn đầu ngày ' + h(ngay) + ' của ' + h(ten) + ' đang là <b>' +
      money(x.ton_dau || 0) + '</b>, do ' + h(ai || 'người dùng') + ' đếm tay' +
      (x.ton_dau_luc ? ' lúc ' + h(String(x.ton_dau_luc).slice(0, 16)) : '') + '.',
      [{ k: 'sua', icon: '✏️', nhan: 'Gõ lại số khác',
         mo_ta: 'Đếm lại và thay bằng số mới' },
       { k: 'go', icon: '↩️', nhan: 'Trả về cho máy tự tính',
         mo_ta: 'Bỏ số đếm tay, cuộn lại từ hôm trước như cũ' }]);
    if (!chon) return;
    if (chon === 'go') return mvGhiTonDau(ma, 0, 1, ten, ngay);
  }

  /* Chuoi nay chen THANG vao HTML trong hoiChu, nen ten banh phai qua h()
     va xuong dong phai la <br> chu khong phai \n. */
  var v = await hoiNhap(
    'Ngày ' + h(ngay) + ' đếm được bao nhiêu cái <b>' + h(ten) + '</b>?<br>' +
    '<span style="color:#a16207">Số này thay cho số máy cuộn ra, và những ngày ' +
    'sau cuộn tiếp từ nó.</span>',
    String(x.ton_dau || 0), 'Chốt tồn đầu ngày');
  if (v === null) return;
  var so = Number(String(v).replace(/[^0-9]/g, ''));
  if (isNaN(so)) return toast('Vui lòng nhập một con số.', 3500);
  return mvGhiTonDau(ma, so, 0, ten, ngay);
}

async function mvGhiTonDau(ma, so, go, ten, ngay) {
  busy(true);
  try {
    MV.cbData = await api('vagabond.mua_vu.dat_ton_dau',
      { mua: MV.mua, ngay: MV.cbNgay, ma_hang: ma, so_luong: so, go: go });
    /* Số cả mùa bên bảng Sản phẩm cuộn theo tồn đầu nên cũng đổi, phải xin
       lại luôn, không thì hai tab nói hai con số khác nhau. */
    MV.data = await api('vagabond.mua_vu.bang', { mua: MV.mua });
    MV_DAU = mvDau(MV.data);
    mvVe();
    toast(go
      ? 'Đã trả ô tồn đầu ngày ' + ngay + ' về cho máy tự tính.'
      : 'Đã chốt tồn đầu ngày ' + ngay + ' là ' + money(so) + ' cái.', 2800);
  } catch (e) {
    baoTin((e && e.message) || 'Lưu lỗi', 'Không ghi được');
  } finally { busy(false); }
}

/* Bếp gõ số làm được trong ngày. ĐẶT LẠI chứ không cộng dồn: người gõ đang
   nhìn thấy con số cũ ngay trên ô và gõ để LẤY con số đó. Cộng dồn ở đây là
   con số tự nhân đôi trước mắt họ. Nút "Bếp nhập số" ở chân màn mới là đường
   cộng dồn, dùng khi bếp làm hai mẻ sáng chiều. */
async function mvSuaBepLam(ma) {
  var x = null;
  (MV.cbData && MV.cbData.dong || []).forEach(function (y) { if (y.ma_hang === ma) x = y; });
  if (!x) return;
  var v = await hoiNhap(
    'Ngày ' + mvNgayDay(MV.cbNgay) + ' bếp làm được bao nhiêu cái ' + (x.ten_banh || ma) + '?',
    String(x.bep_lam || 0)
  );
  if (v === null) return;
  var so = Number(String(v).replace(/[^0-9]/g, ''));
  if (isNaN(so)) return toast('Vui lòng nhập một con số.', 3500);
  busy(true);
  try {
    MV.cbData = await api('vagabond.mua_vu.dat_san_luong',
      { mua: MV.mua, ngay: MV.cbNgay, ma_hang: ma, so_luong: so });
    /* Số cả mùa bên bảng Sản phẩm cũng đổi theo, nên phải xin lại luôn, không
       thì hai tab nói hai con số khác nhau. */
    MV.data = await api('vagabond.mua_vu.bang', { mua: MV.mua });
    MV_DAU = mvDau(MV.data);
    mvVe();
    toast('Đã ghi ' + money(so) + ' cái cho ngày ' + mvNgayDay(MV.cbNgay) + '.', 2600);
  } catch (e) {
    baoTin((e && e.message) || 'Lưu lỗi', 'Không ghi được');
  } finally { busy(false); }
}

/* ================= GỠ MỘT SẢN PHẨM KHỎI MÙA =================

   Vì sao cần: đồng bộ TỰ đưa vào bảng mọi mã BASS bán trong khoảng ngày của
   mùa, dù mã đó thuộc mùa khác. Bánh Bá Trạng là hàng Tết Đoan Ngọ, bán tại
   quầy đúng một cái ngày 18/08, thế là nằm trong mùa Trung thu và còn hiện ra
   trên trang đặt bánh của khách.

   Hai mức chặn, giống hệt máy chủ, để người bấm biết mình đang gỡ cái gì:
   có đơn Pancake thì chặn cứng, chỉ có số máy tự đếm từ hoá đơn thì hỏi thêm
   một câu rồi mới cho gỡ. Gỡ xong mã vào danh sách loại trừ nên lần đồng bộ
   sau không kéo về nữa. */
async function mvGoKhoiMua(ma) {
  var x = null;
  (MV.data.dong || []).forEach(function (r) { if (r.ma_hang === ma) x = r; });
  if (!x) return;
  var ten = String(x.ten_banh || ma).slice(0, 40);
  var donThat = (x.da_dat || 0) + (x.cho_chot || 0);
  if (donThat) {
    return toast('"' + ten + '" đang có ' + money(donThat) + ' đơn đặt nên không gỡ được. ' +
      'Muốn ngừng bán thì đặt Bếp làm và Nhà in về 0.', 6000);
  }
  var khac = x.don_khac || 0;
  var phu = khac
    ? ('Món này có ' + money(khac) + ' cái đã bán qua kênh khác trong khoảng ngày của mùa. ' +
       'Đó là số máy tự đếm từ hoá đơn chứ không phải đơn đặt.')
    : 'Mã này sẽ vào danh sách loại trừ, lần đồng bộ sau máy không kéo về nữa.';
  if (!(await hoiCo('Gỡ "' + ten + '" khỏi mùa?', phu))) return;
  busy(true);
  try {
    MV.data = await api('vagabond.mua_vu.xoa_dong',
      { mua: MV.mua, ma_hang: ma, dong_y_go: khac ? 1 : 0 });
    mvVe();
    toast('Đã gỡ "' + ten + '" khỏi mùa.', 3000);
  } finally { busy(false); }
}

/* Ô "Tổng nhà in giao" tách khỏi ô "Bếp làm" từ 21/08/2026.

   Vì sao phải là hai ô chứ không phải một: trước đây một ô Sản xuất gom cả
   hai thứ, nên nhìn vào không biết hộp đang thiếu vì nhà in giao thiếu hay vì
   bếp chưa làm kịp ruột. Hai nguyên nhân đó dẫn tới hai hành động khác nhau,
   một cái gọi nhà in, một cái xếp lịch bếp.

   Mã nào đã khai đợt nhà in thì ô này do máy tính từ các đợt ĐÃ VỀ, gõ tay
   vào sẽ bị ghi đè ở lần lưu sau. */
async function mvSuaNhaIn(ma) {
  var x = null;
  (MV.data.dong || []).forEach(function (r) { if (r.ma_hang === ma) x = r; });
  if (!x) return;
  var ten = String(x.ten_banh || ma).slice(0, 40);
  var v = await hoiNhap('Nhà in đã giao tổng bao nhiêu "' + ten + '"',
    String(x.nha_in_giao || 0));
  if (v === null) return;
  var so = Number(String(v).replace(/[^0-9]/g, ''));
  if (isNaN(so)) return toast('Vui lòng nhập một con số.', 3500);
  mvLuuO(ma, 'nha_in_giao', so);
}

async function mvThemSp() {
  busy(true);
  var kq;
  try { kq = await api('vagabond.mua_vu.tim_san_pham', { mua: MV.mua }); }
  catch (e) { busy(false); return baoTin((e && e.message) || 'Không đọc được danh mục', 'Lỗi'); }
  busy(false);
  var ds = (kq && kq.ds) || [];
  if (!ds.length) return baoTin('Chưa có sản phẩm mùa vụ nào trong danh mục.', 'Chưa có dữ liệu');
  sheet('Thêm sản phẩm vào mùa',
    ds.map(function (x) {
      return { value: x.ma, label: x.ten, phu: x.ma + (x.da_co ? ' · đã có trong mùa' : ''), tim: x.ma };
    }), '', async function (it) {
      busy(true);
      try {
        MV.data = await api('vagabond.mua_vu.them_dong', { mua: MV.mua, ma_hang: it.value });
        busy(false); mvVe();
        toast('Đã thêm. Bấm nút Sản xuất để đặt số lượng.', 4000);
      } catch (e) { busy(false); baoTin((e && e.message) || 'Thêm lỗi', 'Không thêm được'); }
    }, true);
}


/* ---------- Lịch dạng lưới tháng (anh Việt chốt 18/08/2026) ----------

Vì sao đổi từ danh sách sang lưới: anh nói "Sales sẽ biết được ngày nào ít
đơn để mà dồn khách vào nhận ngày đó". Danh sách cho biết ngày nào có bao
nhiêu, nhưng không cho thấy CHỖ TRỐNG - mà chỗ trống mới là thứ sales cần
tìm khi đang nói chuyện với khách.

Nền ô đậm dần theo số lượng, nên ngày cao điểm nổi lên còn ngày trống nhạt
hẳn ra. Ngày quá khứ làm mờ: dồn khách vào một ngày đã qua thì vô nghĩa. */
function mvVeLuoi(d, ds) {
  var L = d.lich || { ngay: [], o: {}, muc: {}, tai: {}, tran: {} };
  /* v697: ngày đã bấm Ngưng nhận trên web (nút trong hộp chi tiết ngày). */
  var ngung = {};
  (L.ngung || []).forEach(function (x) { ngung[x] = 1; });
  var tong = {}, mon = {};
  /* Anh Việt 18/08/2026: "Lịch tháng thì hiện phải click vào mới ra chi tiết.
     Em cho hiện sản phẩm + số lượng của ngày đó luôn trong ô". Ô lịch trên
     điện thoại rộng chừng 48 điểm ảnh nên phải dùng nhãn ngắn, và bảng chú
     giải nằm ngay dưới lưới để không ai phải đoán. */
  var nhanCua = {}, tenCua = {};
  (ds || []).forEach(function (x) {
    nhanCua[x.ma_hang] = x.nhan_ngan || String(x.ma_hang || '').slice(-3);
    tenCua[x.ma_hang] = x.ten_banh || x.ma_hang;
  });
  L.ngay.forEach(function (ng) {
    var o = L.o[ng] || {}, t = 0, ms = [];
    Object.keys(o).forEach(function (m) {
      var s = (o[m].chot || 0) + (o[m].cho || 0);
      t += s;
      if (s > 0) ms.push([m, s]);
    });
    ms.sort(function (p, q) { return q[1] - p[1]; });
    tong[ng] = t; mon[ng] = ms;
  });
  var max = 0;
  Object.keys(tong).forEach(function (k) { if (tong[k] > max) max = tong[k]; });

  var a = d.tu_ngay, b = d.den_ngay;
  if (!a || !b) return '<div class="emp"><div class="e2">Mùa chưa khai ngày.</div></div>';
  var thang = [], cur = a.slice(0, 7);
  var stop = b.slice(0, 7), dem = 0;
  while (dem++ < 24) {
    thang.push(cur);
    if (cur === stop) break;
    var y = +cur.slice(0, 4), m = +cur.slice(5, 7) + 1;
    if (m > 12) { m = 1; y++; }
    cur = y + '-' + (m < 10 ? '0' : '') + m;
  }
  var homNay = new Date().toISOString().slice(0, 10);

  /* Ngày gần đầy phải nói thành lời chứ không chỉ tô màu: "để biết đường
     dồn khách sang ngày khác để không bị quá tải" (anh Việt 18/08/2026). */
  var tranTen = Object.keys(L.tran || {}).map(function (m) {
    return (tenCua[m] || m) + ' ' + money(L.tran[m]) + '/ngày';
  }).join(', ');
  var ngayDo = [], ngayVang = [];
  Object.keys(L.muc || {}).sort().forEach(function (ng) {
    if (L.muc[ng] === 2) ngayDo.push(ng); else if (L.muc[ng] === 1) ngayVang.push(ng);
  });
  var canhBao = '';
  if (ngayDo.length || ngayVang.length) {
    canhBao = '<div style="background:' + (ngayDo.length ? '#fef2f2' : '#fffbeb') +
      ';border:1px solid ' + (ngayDo.length ? '#fecaca' : '#fde68a') +
      ';border-radius:11px;padding:10px 12px;margin-bottom:9px;font-size:12px;line-height:1.65;color:#374151">' +
      (ngayDo.length ? '<b style="color:#b3261e">Đã đầy hoặc quá tải: ' +
        ngayDo.map(function (x) { return mvNgay(x); }).join(', ') + '</b><br>' : '') +
      (ngayVang.length ? '<b style="color:#b45309">Gần đầy: ' +
        ngayVang.map(function (x) { return mvNgay(x); }).join(', ') + '</b><br>' : '') +
      'Dồn khách sang ngày nhạt màu để bếp không quá tải.</div>';
  }

  var html = canhBao + '<div style="font-size:11.5px;color:#98a2b3;padding:0 2px 8px;line-height:1.6">' +
    'Trong ô là <b>nhãn sản phẩm và số lượng</b> của ngày đó. Bấm vào ô để xem tên khách. ' +
    'Ngày nhạt là ngày còn trống, dồn khách vào đó được. Ô có chữ <b>Ngưng</b> là ngày đã ngưng nhận trên web.' +
    (tranTen ? '<br>Trần mỗi ngày: <b>' + h(tranTen) + '</b>. Ô vàng là đã tới ' +
      Math.round((L.ty_le_vang || 0.75) * 100) + ' phần trăm trần, ô đỏ là đã chạm trần.' : '') +
    '</div>';

  thang.forEach(function (th) {
    var y = +th.slice(0, 4), mo = +th.slice(5, 7);
    var dauThang = new Date(y, mo - 1, 1);
    var soNgay = new Date(y, mo, 0).getDate();
    /* Tuần bắt đầu từ thứ hai, đúng cách người Việt đọc lịch. */
    var lech = (dauThang.getDay() + 6) % 7;
    var o = '';
    for (var i = 0; i < lech; i++) o += '<div></div>';
    for (var dd = 1; dd <= soNgay; dd++) {
      var iso = y + '-' + (mo < 10 ? '0' : '') + mo + '-' + (dd < 10 ? '0' : '') + dd;
      var t = tong[iso] || 0;
      var qua = iso < homNay;
      var muc = (L.muc || {})[iso] || 0;
      var dam = max > 0 ? Math.min(1, t / max) : 0;
      /* Ba thang màu, không trộn vào nhau: đỏ là chạm trần bếp, vàng là gần
         chạm, xanh là mật độ đơn thường. Trần bếp quan trọng hơn mật độ nên
         nó đè lên. */
      var nen = muc === 2 ? '#fde3e1' : muc === 1 ? '#fdf0d5'
        : (t > 0 ? 'rgba(15,118,110,' + (0.10 + dam * 0.62).toFixed(2) + ')' : '#fafbfc');
      var vien = muc === 2 ? '#f0a9a3' : muc === 1 ? '#efd08a' : (t > 0 ? 'transparent' : '#eef0f3');
      var chu = muc === 2 ? '#8f1d16' : muc === 1 ? '#8a5a09'
        : (t > 0 && dam > 0.62 ? '#fff' : (t > 0 ? '#0f766e' : '#c9ced8'));
      var ngoai = (iso >= (d.tu_ngay || '') && iso <= (d.den_ngay || ''));
      var ms = mon[iso] || [];
      var dongMon = ms.slice(0, 3).map(function (p) {
        return '<div style="font-size:8.5px;line-height:1.35;white-space:nowrap;overflow:hidden;' +
          'text-overflow:ellipsis;max-width:100%">' + h(nhanCua[p[0]] || p[0]) +
          ' <b>' + p[1] + '</b></div>';
      }).join('') + (ms.length > 3 ? '<div style="font-size:8px;opacity:.7">+' + (ms.length - 3) + ' món</div>' : '');
      /* v697: mọi ngày trong mùa chưa qua đều bấm được để xem chi tiết và bấm
         Ngưng nhận ngày này, kể cả ngày chưa có đơn. */
      var bam = t || (ngoai && !qua);
      var ng = !!ngung[iso];
      o += '<div ' + (bam ? 'data-mvng="' + iso + '" role="button" tabindex="0" data-phim="1" aria-label="Ngày ' + dd + '/' + mo + (ng ? ', đã ngưng nhận trên web' : '') + '"' : '') +
        ' style="min-height:58px;border-radius:8px;' +
        'padding:3px 2px;background:' + (ngoai ? nen : '#f4f5f7') + ';border:' + (ng ? '2px dashed #b3261e' : '1px solid ' + vien) +
        ';display:flex;flex-direction:column;align-items:center;justify-content:flex-start;overflow:hidden;' +
        'color:' + chu + ';' + (qua ? 'opacity:.42;' : '') + (bam ? 'cursor:pointer;' : '') + '">' +
        '<div style="font-size:10px;line-height:1.1;font-weight:' + (t ? '800' : '500') + '">' + dd +
        (t ? ' · ' + t : '') + '</div>' +
        (ng ? '<div style="font-size:9px;line-height:1.3;font-weight:800;color:#b3261e">Ngưng</div>' : '') + dongMon +
        '</div>';
    }
    html += '<div class="sec">' + mvTenThang(mo) + ' ' + y + '</div>' +
      '<div style="display:grid;grid-template-columns:repeat(7,1fr);gap:4px;margin-bottom:4px">' +
      ['H', 'B', 'T', 'N', 'S', 'B', 'C'].map(function (x) {
        return '<div style="text-align:center;font-size:10px;color:#aeb4bf;font-weight:700">' + x + '</div>';
      }).join('') + '</div>' +
      '<div style="display:grid;grid-template-columns:repeat(7,1fr);gap:4px">' + o + '</div>';
  });

  /* Chú giải chỉ liệt kê nhãn THẬT SỰ xuất hiện trong lưới. Kê đủ cả mùa
     thì dài hơn cái lưới nó chú giải. */
  var daHien = {};
  L.ngay.forEach(function (ng) {
    (mon[ng] || []).slice(0, 3).forEach(function (p) { daHien[p[0]] = 1; });
  });
  var cg = Object.keys(daHien).map(function (m) {
    return '<span style="background:#f5f6f8;border-radius:999px;padding:3px 9px;color:#475467">' +
      '<b>' + h(nhanCua[m] || m) + '</b> ' + h(tenCua[m] || m) + '</span>';
  }).join('');
  if (cg) {
    html += '<div class="sec">Nhãn trong ô</div>' +
      '<div style="display:flex;gap:5px;flex-wrap:wrap;font-size:10.5px;line-height:1.7;padding:0 2px">' +
      cg + '</div>';
  }
  return html;
}

function mvTenThang(m) {
  return ['Tháng một', 'Tháng hai', 'Tháng ba', 'Tháng tư', 'Tháng năm', 'Tháng sáu',
    'Tháng bảy', 'Tháng tám', 'Tháng chín', 'Tháng mười', 'Tháng mười một', 'Tháng mười hai'][m - 1] || ('Tháng ' + m);
}

function mvXemNgay(iso) {
  var d = MV.data, L = d.lich || { o: {} }, o = L.o[iso] || {};
  var ten = {};
  (d.dong || []).forEach(function (x) { ten[x.ma_hang] = x.ten_banh || x.ma_hang; });
  var tran = L.tran || {};
  var dong = Object.keys(o).sort().map(function (m) {
    var v = o[m];
    /* v697: mã có trần mỗi ngày thì ghi số đã nhận trên trần (mọi kênh, máy chủ đếm cùng
       phép với cửa nhận đơn web), để biết web còn nhận mấy. */
    var nhan = ((L.da_nhan || {})[iso] || {})[m] || 0;
    return '<div style="display:flex;gap:8px;padding:7px 0;border-bottom:1px solid #f2f4f7;font-size:13px">' +
      '<div style="flex:1;min-width:0">' + h(String(ten[m] || m)) + '</div>' +
      '<b style="color:#0f766e">' + money(v.chot || 0) + '</b>' +
      (v.cho ? '<span style="color:#b45309">+' + money(v.cho) + ' chờ</span>' : '') +
      (tran[m] ? '<span style="color:' + (nhan >= tran[m] ? '#b3261e' : '#6b7280') + '">' + money(nhan) + '/' + money(tran[m]) + ' trần</span>' : '') +
      '</div>';
  }).join('');
  var khach = Object.keys(o).map(function (m) { return o[m].khach || ''; }).filter(Boolean).join(', ');
  var daNgung = (L.ngung || []).indexOf(iso) >= 0;
  var homNay = new Date().toISOString().slice(0, 10);
  var duocBam = iso >= homNay && iso >= (d.tu_ngay || '') && iso <= (d.den_ngay || '9999');
  var hop = hopKhung(mvNgayDay(iso), (dong || '<div style="font-size:13px;color:#6b7280;padding:4px 0">Chưa có đơn nhận ngày này.</div>') +
    (khach ? '<div style="font-size:12px;color:#6b7280;margin-top:10px;line-height:1.6">Khách: ' +
      h(khach.slice(0, 260)) + '</div>' : '') +
    (duocBam ? '<div style="font-size:13px;line-height:1.6;color:' + (daNgung ? '#b3261e' : '#4b5563') + ';margin-top:12px">' +
      (daNgung ? 'Web đang <b>ngưng nhận</b> ngày này: khách không chọn được ngày này cho bánh của mùa. Sales vẫn nhận tay được.'
        : 'Web còn nhận ngày này' + (Object.keys(tran).length ? ' tới khi đủ trần mỗi ngày của từng bánh.' : '.') +
          ' Vượt trần đột xuất thì bấm Ngưng nhận ngày này.') + '</div>' : ''),
    duocBam ? '<button class="btn ' + (daNgung ? 'gh' : 'dg') + '" id="mvNgungNgay" style="margin:0;flex:1;min-height:44px">' +
      (daNgung ? 'Mở nhận lại ngày này' : 'Ngưng nhận ngày này') + '</button>' : '');
  hop.box.querySelector('.x').onclick = hop.dong;
  var nut = hop.box.querySelector('#mvNgungNgay');
  if (nut) nut.onclick = function () { hop.dong(); mvNgungNgay(iso, !daNgung); };
}

/* v697 (anh Việt 27/11/2026): tắt khẩn cấp cả ngày nhận trên web khi vượt trần đột
   xuất, hoặc mở lại. Máy chủ lưu vào Mùa vụ và trang khách làm mờ ngày đó. */
async function mvNgungNgay(iso, ngung) {
  var ok = await confirmSheet(ngung ? 'Ngưng nhận ngày ' + mvNgay(iso) + ' trên web?' : 'Mở nhận lại ngày ' + mvNgay(iso) + ' trên web?',
    ngung ? 'Khách đặt trên web không chọn được ngày này cho bánh của mùa. Đơn đã nhận giữ nguyên, Sales vẫn nhận tay được.'
      : 'Khách lại chọn được ngày này, theo trần mỗi ngày của từng bánh.',
    ngung ? 'Ngưng nhận' : 'Mở nhận lại', !!ngung);
  if (!ok) return;
  busy(true);
  try {
    MV.data = await api('vagabond.mua_vu.ngung_ngay', { mua: MV.mua, ngay: iso, ngung: ngung ? 1 : 0 });
    busy(false); mvVe();
  } catch (e) { busy(false); baoTin((e && e.message) || 'Lưu lỗi', 'Không lưu được'); }
}

/* ---------- Đợt hàng nhà in (anh Việt chốt 18/08/2026) ----------

Hạn mức thật là TỔNG CÁC ĐỢT ĐÃ VỀ, không phải một con số gõ tay. Đợt hẹn
ngày mai thì số hộp đó chưa có trong tay: cộng trước là bán trên một con số
chưa tồn tại, và tới ngày nhà in giao thiếu thì hộp đã vào tay khách hết. */
function mvVeDot(d) {
  var ds = d.dot || [];
  var html = '<div style="font-size:11.5px;color:#98a2b3;padding:0 2px 10px;line-height:1.6">' +
    'Hạn mức bán được tính bằng <b>tổng các đợt đã về</b>. Đợt chưa về không cộng vào, ' +
    'nên hàng chưa tới kho thì chưa bán ra được.</div>';
  if (!ds.length) {
    return html + '<div class="emp"><div class="e1">🚚</div><div>Chưa khai đợt nào.</div>' +
      '<div style="font-size:12px;color:#9ca3af;margin-top:6px">Chưa khai đợt thì máy dùng số ở ô ' +
      'Sản xuất như cũ. Khai đợt đầu tiên là máy chuyển sang tính theo đợt.</div></div>';
  }
  var gop = {};
  ds.forEach(function (x, i) { (gop[x.ma_hang] = gop[x.ma_hang] || []).push([x, i]); });
  html += Object.keys(gop).map(function (ma) {
    var cac = gop[ma], ve = 0, cho = 0;
    cac.forEach(function (p) { if (p[0].da_ve) ve += p[0].so_luong || 0; else cho += p[0].so_luong || 0; });
    return '<div class="sec">' + h(String(cac[0][0].ten_banh || ma)) + '</div><div class="card">' +
      '<div style="padding:9px 14px;background:#f8fafb;font-size:12px;color:#374151">' +
      'Đã về <b style="color:#0a8a4a">' + money(ve) + '</b>' +
      (cho ? ' · đang chờ <b style="color:#b45309">' + money(cho) + '</b>' : '') +
      ' · hạn mức bán được là <b>' + money(ve) + '</b></div>' +
      cac.map(function (p) {
        var x = p[0], i = p[1];
        return '<div style="padding:11px 14px;border-top:1px solid #f2f4f7;display:flex;align-items:center;gap:9px">' +
          '<div style="flex:1;min-width:0">' +
          '<b style="font-size:14px">' + money(x.so_luong) + ' cái</b>' +
          '<div style="font-size:11.5px;color:#98a2b3">' +
          (x.da_ve ? 'đã về' + (x.ngay_ve_that ? ' ' + mvNgay(x.ngay_ve_that) : '')
            : 'hẹn ' + (x.ngay_du_kien ? mvNgay(x.ngay_du_kien) : 'chưa rõ ngày')) +
          (x.ghi_chu ? ' · ' + h(x.ghi_chu) : '') + '</div></div>' +
          '<button data-mvdotve="' + i + '" data-ve="' + (x.da_ve ? '1' : '0') + '" ' +
          'style="border:1.5px solid ' + (x.da_ve ? '#0a8a4a' : '#d1d5db') + ';background:' +
          (x.da_ve ? '#dcfce7' : '#fff') + ';color:' + (x.da_ve ? '#0a8a4a' : '#374151') +
          ';border-radius:8px;padding:6px 11px;font-size:11.5px;font-weight:800">' +
          (x.da_ve ? '✓ Đã về' : 'Đánh dấu về') + '</button>' +
          (x.da_ve ? '' : '<span data-mvdotxoa="' + i + '" style="color:#b3261e;font-size:17px;cursor:pointer;padding:0 3px">&times;</span>') +
          '</div>';
      }).join('') + '</div>';
  }).join('');
  return html;
}

async function mvKhaiDot() {
  var ds = (MV.data.dong || []);
  if (!ds.length) return baoTin('Chưa có sản phẩm nào trong mùa. Bấm Thêm sản phẩm trước.', 'Chưa có gì để khai');
  sheet('Khai đợt cho sản phẩm nào',
    ds.map(function (x) { return { value: x.ma_hang, label: x.ten_banh || x.ma_hang, phu: x.ma_hang, tim: x.ma_hang }; }),
    '', async function (it) {
      var sl = await hoiNhap('Số lượng đợt này của "' + String(it.label).slice(0, 34) + '"', '');
      if (sl === null) return;
      var so = Number(String(sl).replace(/[^0-9]/g, ''));
      if (!so) return toast('Vui lòng nhập số lượng lớn hơn 0.', 3500);
      var ng = await hoiNhap('Ngày dự kiến hàng về (YYYY-MM-DD), để trống nếu chưa rõ', '');
      if (ng === null) return;
      var gc = await hoiNhap('Ghi chú (không bắt buộc)', '');
      if (gc === null) return;
      busy(true);
      try {
        MV.data = await api('vagabond.mua_vu.them_dot',
          { mua: MV.mua, ma_hang: it.value, so_luong: so, ngay_du_kien: ng, ghi_chu: gc });
        busy(false); MV.xem = 'dot'; mvVe();
        toast('Đã khai đợt. Bấm Đánh dấu về khi hàng tới kho thì hạn mức mới nhích lên.', 5000);
      } catch (e) { busy(false); baoTin((e && e.message) || 'Khai đợt lỗi', 'Không khai được'); }
    }, true);
}

async function mvDotVe(i, ve) {
  if (ve) {
    var ok = await confirmSheet('Đánh dấu hàng đã về?',
      'Hạn mức bán được sẽ tăng thêm đúng số của đợt này, và sales bán tiếp được ngay.', 'Hàng đã về');
    if (!ok) return;
  }
  busy(true);
  try {
    MV.data = await api('vagabond.mua_vu.danh_dau_dot_ve', { mua: MV.mua, chi_so: i, da_ve: ve });
    busy(false); mvVe();
  } catch (e) { busy(false); baoTin((e && e.message) || 'Lưu lỗi', 'Không lưu được'); }
}

async function mvXoaDot(i) {
  var ok = await confirmSheet('Bỏ đợt này?', 'Đợt chưa về nên bỏ đi không ảnh hưởng số đang bán.', 'Bỏ đợt', true);
  if (!ok) return;
  busy(true);
  try {
    MV.data = await api('vagabond.mua_vu.xoa_dot', { mua: MV.mua, chi_so: i });
    busy(false); mvVe();
  } catch (e) { busy(false); baoTin((e && e.message) || 'Xoá lỗi', 'Không xoá được'); }
}

/* ---------- Định mức hộp và bánh lẻ (anh Việt chốt 18/08/2026) ----------

Bán một hộp MOONGARDEN là lấy đi mấy cái bánh 110g bên trong. Trước 18/08
hai thứ đếm độc lập, nên bán 2000 hộp mà bảng vẫn báo bánh lẻ "còn 192"
trong khi lò bánh đó đã vào hết trong hộp. */
/* TAB DOI RUOT (anh Viet chot 28/08/2026)

   VI SAO CAN TAB NAY. Bang dinh muc chi ta duoc hop ban NGUYEN RUOT.
   Phep dem tru banh le theo dinh muc CHUAN cua ma hop, nen ban 25 hop
   Moongarden la may tru 25 lan ruot chuan bat ke ben trong that su la
   gi. Don khach xin doi banh vi the sai HAI CHIEU cung luc: tru oan so
   banh khach khong lay, va khong tru so banh bep da that su bo vao hop.
   Cang nhieu don doi ruot thi hai con so cang lech, ma khong co dau hieu
   gi tren man hinh de ai nhan ra.

   Khai mot dong o day la may cong tru lai dung phan chenh, cho dung ngay
   cua don do. */
function mvVeDoiRuot(d) {
  var ds = d.doi_ruot || [];
  var nhac = d.nhac_doi_ruot || [];
  var html = '<div style="font-size:11.5px;color:#98a2b3;padding:0 2px 10px;line-height:1.6">' +
    'Đơn nào khách xin đổi bánh bên trong hộp thì khai một dòng ở đây. Máy cộng lại số bánh ' +
    'bị trừ oan và trừ đi số bánh bếp thật sự đã bỏ vào hộp, cho đúng ngày của đơn đó.</div>';

  nhac.forEach(function (c) {
    html += '<div class="card" style="padding:10px 12px;margin-bottom:8px;font-size:12.5px;line-height:1.55;' +
      'color:#92400e;background:#fffbeb;border:1px solid #fde68a">⚠️ ' + h(c) + '</div>';
  });

  if (!ds.length) {
    return html + '<div class="emp"><div class="e1">🔁</div><div>Chưa khai đơn đổi ruột nào.</div>' +
      '<div style="font-size:12px;color:#9ca3af;margin-top:6px">Chưa khai thì mọi hộp đều bị trừ ruột ' +
      'theo định mức chuẩn, kể cả hộp khách đã đổi bánh bên trong.</div></div>';
  }

  var vn = function (x) { var p = String(x || '').split('-'); return p.length === 3 ? p[2] + '/' + p[1] : (x || ''); };
  var gop = {};
  ds.forEach(function (r) { (gop[r.ngay] = gop[r.ngay] || []).push(r); });
  html += Object.keys(gop).sort().reverse().map(function (ng) {
    return '<div class="sec">Ngày ' + h(vn(ng)) + ' · ' + gop[ng].length + ' đơn</div><div class="card">' +
      gop[ng].map(function (r) {
        var doi = [];
        if (r.ma_banh_bot) doi.push('bớt ' + (r.sl_bot || 1) + ' × ' + h(r.ten_banh_bot || r.ma_banh_bot));
        if (r.ma_banh_them) doi.push('thêm ' + (r.sl_them || 1) + ' × ' + h(r.ten_banh_them || r.ma_banh_them));
        return '<div style="padding:11px 14px;border-bottom:1px solid #f2f4f7;display:flex;align-items:center;gap:9px">' +
          '<div style="flex:1;min-width:0">' +
          '<b style="font-size:13.5px">' + money(r.so_hop) + ' hộp ' + h(r.ten_hop || r.ma_hop) + '</b>' +
          '<div style="font-size:12px;color:#4b5563;line-height:1.5">' + doi.join(' · ') + '</div>' +
          (r.ghi_chu ? '<div style="font-size:11px;color:#98a2b3">' + h(r.ghi_chu) + '</div>' : '') +
          '</div>' +
          '<span data-mvdrxoa="' + h(r.dong) + '" style="color:#b3261e;font-size:17px;cursor:pointer;padding:0 3px">&times;</span>' +
          '</div>';
      }).join('') + '</div>';
  }).join('');
  return html;
}

async function mvKhaiDoiRuot() {
  var ds = (MV.data.dong || []);
  var dm = (MV.data.dinh_muc || []);
  if (!dm.length) {
    return baoTin('Chưa khai định mức hộp nào nên chưa có ruột chuẩn để đổi. ' +
      'Anh chị vào tab Định mức khai trước.', 'Chưa có định mức');
  }
  var laHop = {};
  dm.forEach(function (m) { laHop[m.ma_hop] = 1; });
  var hopDs = ds.filter(function (x) { return laHop[x.ma_hang]; });
  var leDs = ds.filter(function (x) { return !laHop[x.ma_hang]; });
  if (!hopDs.length || !leDs.length) {
    return baoTin('Cần có cả hộp và bánh lẻ trong mùa mới khai đổi ruột được.', 'Chưa đủ sản phẩm');
  }
  var mon = function (x) { return { value: x.ma_hang, label: x.ten_banh || x.ma_hang, phu: x.ma_hang, tim: x.ma_hang }; };
  var khong = { value: '', label: '(không đổi bên này)', phu: '', tim: '' };

  sheet('Hộp nào bị đổi ruột', hopDs.map(mon), '', function (hop) {
    /* Chi bay nhung banh le CO trong dinh muc cua chinh hop do o o "bot
       ra": bot mot vi khong nam trong hop la mot cau vo nghia. */
    var trong = {};
    dm.forEach(function (m) { if (m.ma_hop === hop.value) trong[m.ma_banh] = 1; });
    var botDs = leDs.filter(function (x) { return trong[x.ma_hang]; });
    sheet('Bánh nào BỚT RA khỏi hộp', [khong].concat(botDs.map(mon)), '', function (bot) {
      sheet('Bánh nào THÊM VÀO thay thế', [khong].concat(
        leDs.filter(function (x) { return x.ma_hang !== bot.value; }).map(mon)
      ), '', async function (them) {
        if (!bot.value && !them.value) {
          return baoTin('Phải chọn ít nhất một bên: bánh bớt ra, hoặc bánh thêm vào.');
        }
        var sh = await hoiNhap('Đơn này đổi ruột bao nhiêu HỘP?', '');
        if (sh === null) return;
        var soHop = Number(String(sh).replace(/[^0-9]/g, ''));
        if (!soHop) return toast('Số hộp phải lớn hơn 0.', 3500);
        var slB = 1, slT = 1;
        if (bot.value) {
          var t1 = await hoiNhap('Mỗi hộp bớt ra mấy cái "' + String(bot.label).slice(0, 26) + '"', '1');
          if (t1 === null) return;
          slB = Number(String(t1).replace(/[^0-9]/g, '')) || 1;
        }
        if (them.value) {
          var t2 = await hoiNhap('Mỗi hộp thêm vào mấy cái "' + String(them.label).slice(0, 26) + '"', '1');
          if (t2 === null) return;
          slT = Number(String(t2).replace(/[^0-9]/g, '')) || 1;
        }
        var ng = await hoiNhap('Ngày giao của đơn này (YYYY-MM-DD)', new Date().toISOString().slice(0, 10));
        if (ng === null) return;
        busy(true);
        try {
          MV.data = await api('vagabond.mua_vu.them_doi_ruot', {
            mua: MV.mua, ngay: ng, ma_hop: hop.value, so_hop: soHop,
            ma_banh_bot: bot.value, sl_bot: slB,
            ma_banh_them: them.value, sl_them: slT
          });
          busy(false); MV.xem = 'dr'; mvVe();
          toast('Đã khai đơn đổi ruột. Phép đếm bánh lẻ đã cộng trừ lại.', 4600);
        } catch (e) { busy(false); baoTin((e && e.message) || 'Khai lỗi', 'Không khai được'); }
      }, true);
    }, true);
  }, true);
}

async function mvXoaDoiRuot(dong) {
  if (!await hoiCo('Xoá dòng đổi ruột',
    'Máy sẽ tính lại phép đếm bánh lẻ theo định mức chuẩn cho những hộp trong dòng này.', 'Xoá')) return;
  busy(true);
  try {
    MV.data = await api('vagabond.mua_vu.xoa_doi_ruot', { mua: MV.mua, dong: dong });
    busy(false); mvVe();
  } catch (e) { busy(false); baoTin((e && e.message) || 'Xoá lỗi', 'Không xoá được'); }
}

function mvVeDinhMuc(d) {
  var ds = d.dinh_muc || [];
  var html = '<div style="font-size:11.5px;color:#98a2b3;padding:0 2px 10px;line-height:1.6">' +
    'Khai một hộp gồm những bánh lẻ nào. Bán một hộp là máy trừ luôn số bánh lẻ bên trong ' +
    'khỏi hạn mức của bánh đó, nên không bán trùng một lò bánh cho hai chỗ.</div>';
  if (!ds.length) {
    return html + '<div class="emp"><div class="e1">🎁</div><div>Chưa khai định mức nào.</div>' +
      '<div style="font-size:12px;color:#9ca3af;margin-top:6px">Chưa khai thì hộp và bánh lẻ ' +
      'đếm độc lập, và một lò bánh có thể bị bán hai lần.</div></div>';
  }
  var gop = {};
  ds.forEach(function (m) { (gop[m.ma_hop] = gop[m.ma_hop] || []).push(m); });
  html += Object.keys(gop).map(function (hop) {
    var cac = gop[hop];
    var tong = 0;
    cac.forEach(function (m) { tong += m.so_luong || 0; });
    return '<div class="sec">' + h(String(cac[0].ten_hop || hop)) + ' · ' + money(tong) + ' bánh mỗi hộp</div>' +
      '<div class="card">' + cac.map(function (m) {
        return '<div style="padding:11px 14px;border-bottom:1px solid #f2f4f7;display:flex;align-items:center;gap:9px">' +
          '<div style="flex:1;min-width:0"><b style="font-size:13.5px">' + h(String(m.ten_banh || m.ma_banh)) + '</b>' +
          '<div style="font-size:11px;color:#98a2b3">' + h(m.ma_banh) + '</div></div>' +
          '<b style="font-size:15px;color:#7c3aed">' + money(m.so_luong) + '</b>' +
          '<span data-mvdmxoa="1" data-hop="' + h(m.ma_hop) + '" data-banh="' + h(m.ma_banh) + '" ' +
          'style="color:#b3261e;font-size:17px;cursor:pointer;padding:0 3px">&times;</span></div>';
      }).join('') + '</div>';
  }).join('');
  return html;
}

async function mvKhaiDinhMuc() {
  var ds = (MV.data.dong || []);
  if (ds.length < 2) return baoTin('Cần có cả hộp và bánh lẻ trong mùa mới khai được định mức.', 'Chưa đủ sản phẩm');
  var mon = function (x) { return { value: x.ma_hang, label: x.ten_banh || x.ma_hang, phu: x.ma_hang, tim: x.ma_hang }; };
  sheet('Chọn HỘP', ds.map(mon), '', function (hop) {
    sheet('Trong hộp đó có bánh lẻ nào', ds.filter(function (x) { return x.ma_hang !== hop.value; }).map(mon), '',
      async function (banh) {
        var sl = await hoiNhap('Một hộp "' + String(hop.label).slice(0, 26) + '" có mấy cái "' +
          String(banh.label).slice(0, 26) + '"', '');
        if (sl === null) return;
        var so = Number(String(sl).replace(/[^0-9]/g, ''));
        if (!so) return toast('Vui lòng nhập số lớn hơn 0.', 3500);
        busy(true);
        try {
          MV.data = await api('vagabond.mua_vu.them_dinh_muc',
            { mua: MV.mua, ma_hop: hop.value, ma_banh: banh.value, so_luong: so });
          busy(false); MV.xem = 'dm'; mvVe();
        } catch (e) { busy(false); baoTin((e && e.message) || 'Khai lỗi', 'Không khai được'); }
      }, true);
  }, true);
}

async function mvXoaDm(hop, banh) {
  busy(true);
  try {
    MV.data = await api('vagabond.mua_vu.xoa_dinh_muc', { mua: MV.mua, ma_hop: hop, ma_banh: banh });
    busy(false); mvVe();
  } catch (e) { busy(false); baoTin((e && e.message) || 'Xoá lỗi', 'Không xoá được'); }
}


/* ==================== THƯƠNG THẢO VÀ ĐIỀU CHỈNH HỢP ĐỒNG ====================

Loan Anh bên Sales đặt bài, anh Việt chuyển sang 21/08/2026: *"Khách hàng yêu
cầu chỉnh sửa điều khoản hợp đồng sau khi nhận được bản hệ thống sinh ra."*

NGUYÊN TẮC SỐ MỘT, nhắc lại ở đây vì đây là nơi người dùng chạm vào:

    Máy KHÔNG đọc tệp của khách để điền số hộ Sales.

Có đúng hai đường, và chúng không gặp nhau. Đường SỐ LIỆU là form dưới đây,
Sales gõ tay từng ô. Đường TỆP chỉ nhận một bản PDF rồi cất đi, không mở ra,
không rút một con số nào. Một con số rút sai từ PDF không dừng ở tờ hợp đồng:
nó chảy thẳng vào hoá đơn, vào sổ kế toán và vào lệnh xuất kho. */

var hdSua = null;   /* {name, gt:{}} khi đang soạn bản điều chỉnh */

/* Ô Sales sửa được lúc thương thảo. Khai đúng bằng danh sách SUA_DUOC bên
   Python; máy chủ vẫn lọc lại một lần nữa nên đây chỉ là để dựng màn. */
var HD_O_SUA = [
  { k: 'gia_tri', nhan: 'Giá trị hợp đồng', kieu: 'tien' },
  { k: 'dat_coc_pt', nhan: 'Đợt 1 (%)', kieu: 'so' },
  { k: 'dat_coc_tien', nhan: 'Tiền đợt 1', kieu: 'tien' },
  { k: 'ngay_dot1', nhan: 'Số ngày trả đợt 1 sau khi ký', kieu: 'so' },
  { k: 'ngay_dot2', nhan: 'Số ngày trả đợt 2 trước khi giao', kieu: 'so' },
  { k: 'ngay_ky', nhan: 'Ngày ký', kieu: 'ngay' },
  { k: 'ngay_su_kien', nhan: 'Ngày sự kiện / giao', kieu: 'ngay' },
  { k: 'dia_diem_giao', nhan: 'Địa điểm bàn giao', kieu: 'chu' },
  { k: 'thoi_gian_giao', nhan: 'Thời gian bàn giao', kieu: 'chu' },
  { k: 'ten', nhan: 'Tên hợp đồng', kieu: 'chu' },
  { k: 'so_hop_dong', nhan: 'Số hợp đồng', kieu: 'chu' },
  { k: 'mo_ta', nhan: 'Mô tả nội dung', kieu: 'dai' },
  { k: 'ten_khach', nhan: 'Tên công ty bên A', kieu: 'chu' },
  { k: 'ma_so_thue', nhan: 'Mã số thuế bên A', kieu: 'chu' },
  { k: 'dia_chi', nhan: 'Địa chỉ bên A', kieu: 'dai' },
  { k: 'dai_dien', nhan: 'Người đại diện bên A', kieu: 'chu' },
  { k: 'chuc_vu', nhan: 'Chức vụ đại diện', kieu: 'chu' },
  { k: 'dien_thoai', nhan: 'Điện thoại bên A', kieu: 'chu' },
  { k: 'email', nhan: 'Email nhận hợp đồng', kieu: 'chu' }
];

var HD_MO_DUOC = ['Nháp', 'Đã gửi khách', 'Đang thực hiện'];

function hdKhoiThuongThao(hd, d) {
  var dang = hd.trang_thai === 'Đang thương thảo';
  var pb = d.so_phien_ban || 0;
  if (dang) {
    return '<div class="card" style="padding:13px 15px;border:1.5px solid #f59e0b;background:#fffbeb">' +
      '<div style="font-size:13px;font-weight:800;color:#92400e">ĐANG THƯƠNG THẢO</div>' +
      (hd.ly_do_thuong_thao
        ? '<div style="font-size:12.5px;color:#78350f;margin-top:4px;line-height:1.6">Lý do: ' +
          h(hd.ly_do_thuong_thao) + '</div>' : '') +
      (hd.nguoi_mo_thuong_thao
        ? '<div style="font-size:11.5px;color:#a16207;margin-top:2px">' + h(hd.nguoi_mo_thuong_thao) +
          ' mở lúc ' + h(String(hd.ngay_mo_thuong_thao || '').slice(0, 16)) + '</div>' : '') +
      '<div style="font-size:12px;color:#78350f;margin-top:8px;line-height:1.6">' +
      'Sửa số liệu xong thì bấm Chốt điều chỉnh, máy sinh bản mới và trả hợp đồng ' +
      'về trạng thái cũ. Khách thôi không sửa nữa thì bấm Đóng thương thảo.</div>' +
      '<div style="display:flex;gap:8px;margin-top:10px">' +
      '<button class="btn gh" id="hdTtDong" style="margin:0;flex:1;padding:9px 10px;font-size:13px">Đóng thương thảo</button>' +
      '<button class="btn gh" id="hdTtSua" style="margin:0;flex:1.2;padding:9px 10px;font-size:13px">✏️ Sửa số liệu</button>' +
      '<button class="btn" id="hdTtChot" style="margin:0;flex:1.2;padding:9px 10px;font-size:13px">Chốt điều chỉnh</button>' +
      '</div></div>';
  }
  if (HD_MO_DUOC.indexOf(hd.trang_thai) < 0) return '';
  return '<div class="card" style="padding:12px 15px">' +
    '<div style="display:flex;gap:10px;align-items:center">' +
    '<div style="flex:1;min-width:0"><div style="font-size:13.5px;font-weight:700">Khách đòi sửa hợp đồng?</div>' +
    '<div style="font-size:12px;color:#8a90a0;margin-top:2px;line-height:1.55">' +
    'Mở thương thảo để sửa lại số liệu, hoặc tải lên bản hai bên đã chốt.' +
    (pb ? ' Đang ở <b>' + h('Hợp đồng v' + pb) + '</b>.' : '') + '</div></div>' +
    '<button class="btn gh" id="hdTtMo" style="margin:0;flex:none;width:auto;padding:9px 14px;font-size:13px;white-space:nowrap">✏️ Điều chỉnh</button>' +
    '</div></div>';
}

function hdKhoiBanChot(hd) {
  if (hd.tep_hop_dong_chot) {
    return '<div style="margin-top:10px;border:1.5px solid #a7f3d0;background:#ecfdf5;border-radius:10px;padding:11px 12px">' +
      '<div style="font-size:11.5px;font-weight:800;color:#047857">BẢN HỢP ĐỒNG ĐÃ CHỐT ĐANG DÙNG</div>' +
      '<div style="font-size:13.5px;font-weight:700;color:#065f46;margin-top:3px;word-break:break-all">' +
      h(hd.tep_chot_ten || 'hop-dong-da-chot.pdf') + '</div>' +
      '<div style="font-size:11.5px;color:#4b7a63;margin-top:2px">' +
      h(hd.tep_chot_nguoi || '') + ' tải lên lúc ' + h(String(hd.tep_chot_luc || '').slice(0, 16)) + '</div>' +
      (hd.tep_chot_ghi_chu ? '<div style="font-size:12px;color:#065f46;margin-top:4px;line-height:1.55">' + h(hd.tep_chot_ghi_chu) + '</div>' : '') +
      '<div style="font-size:12px;color:#065f46;margin-top:6px;line-height:1.6">' +
      'Tờ gửi khách và tờ đem đi ký là bản này. Nút Xuất PDF tự sinh đã tắt.</div>' +
      '<div style="display:flex;gap:8px;margin-top:9px">' +
      '<button class="btn gh" id="hdChotDoi" style="margin:0;flex:1;padding:8px 10px;font-size:13px">Đổi tệp khác</button>' +
      '<button class="btn gh" id="hdChotGo" style="margin:0;flex:1;padding:8px 10px;font-size:13px">Gỡ, dùng lại bản máy</button>' +
      '</div></div>';
  }
  return '<div style="margin-top:10px;border:1.5px dashed #d1d5db;border-radius:10px;padding:11px 12px">' +
    '<div style="font-size:13px;font-weight:700;color:#374151">Hai bên đã redline và chốt bản riêng?</div>' +
    '<div style="font-size:12px;color:#6b7280;margin-top:3px;line-height:1.6">' +
    'Tải bản PDF đã chốt lên đây. Từ lúc đó tờ gửi khách là bản của anh chị, ' +
    'không phải bản máy tự sinh.</div>' +
    '<button class="btn gh" id="hdChotTai" style="margin:8px 0 0;width:100%;font-size:13.5px">' +
    '📎 Upload bản Hợp đồng đã chốt</button>' +
    '<div style="font-size:11px;color:#9ca3af;margin-top:7px;line-height:1.55">' +
    'Máy chỉ cất tệp, KHÔNG đọc nội dung bên trong. Số liệu đổi thì anh chị vẫn ' +
    'phải gõ tay qua nút Điều chỉnh, để kế toán và kho không lệch nhau.</div></div>';
}

/* KHOI THU TIEN VA GHI SO (anh Viet chot 28/08/2026)

   Hai nut chi hien khi hop dong da toi buoc chot con so. Hop dong con
   nhap, dang gui khach hay dang thuong thao thi con so tren no chua chot,
   thu tien theo con so chua chot la sau nay phai hoan lai cho khach. May
   chu chan that chu khong chi an nut. */
var HD_TT_THU_DUOC = ['Đang thực hiện', 'Hoàn tất', 'Đã thanh lý',
  'Dang thuc hien', 'Hoan tat', 'Da thanh ly'];

function hdThuDuoc(hd) {
  return HD_TT_THU_DUOC.indexOf(String((hd && hd.trang_thai) || '')) >= 0;
}

/* ---------------- MAN TAO PHIEU THANH TOAN ----------------

   Ba chip muc thu. Chip dot 1 doc TY LE GHI TREN CHINH HOP DONG chu
   khong dat cung 50: co to ghi 30%, co to ghi 40%. Dat cung la thu nham
   nhung to khong phai 50 (anh Viet duyet 28/08/2026). */
var hdMuc = null, hdMucKhac = 0;

async function scrHdThuTien(name) {
  frame('Phiếu thanh toán', '<div class="emp"><div class="e1">⏳</div></div>');
  var g;
  try { g = await api('vagabond.thu_hop_dong.muc_goi_y', { hop_dong: name }); }
  catch (e) { return frame('Phiếu thanh toán', '<div class="emp"><div class="e1">⚠️</div><div>' + h((e && e.message) || 'Không đọc được') + '</div></div>'); }
  if (hdMuc === null) hdMuc = (g.muc[0] && g.muc[0].pt) || 50;

  var html = '<div class="card" style="padding:12px 14px;line-height:1.7">' +
    '<b>' + h(g.so_hop_dong) + '</b> · ' + h(g.ten) +
    '<div style="font-size:13px">Giá trị hợp đồng <b>' + money(g.gia_tri) + ' đ</b></div>' +
    (g.da_thu > 0 ? '<div style="font-size:13px;color:#0a8a4a">Đã thu qua phiếu ' + money(g.da_thu) + ' đ</div>' : '') +
    '</div>';

  html += '<div class="sec">Thu bao nhiêu</div><div class="card" style="padding:12px 14px">';
  html += '<div style="display:flex;gap:7px;flex-wrap:wrap">';
  g.muc.forEach(function (m) {
    var dang = Number(hdMuc) === Number(m.pt) && !hdMucKhac;
    html += '<button class="btn gh" data-hdmuc="' + m.pt + '" style="margin:0;width:auto;flex:none;' +
      'padding:6px 13px;font-size:13px;border-radius:999px;font-weight:700;' +
      (dang ? 'background:#50DBF2;border-color:#50DBF2;color:#04303A' : '') + '">' +
      h(m.nhan) + ' <span style="opacity:.72;font-weight:500">' + money(m.tien) + '</span></button>';
  });
  html += '<button class="btn gh" data-hdmuc="khac" style="margin:0;width:auto;flex:none;padding:6px 13px;' +
    'font-size:13px;border-radius:999px;font-weight:700;' +
    (hdMucKhac ? 'background:#50DBF2;border-color:#50DBF2;color:#04303A' : '') + '">Số khác' +
    (hdMucKhac ? ' <span style="opacity:.72;font-weight:500">' + money(hdMucKhac) + '</span>' : '') + '</button>';
  html += '</div>';
  if (g.muc[0] && g.muc[0].tu_hop_dong) {
    html += '<div style="font-size:12.5px;color:#4b5563;margin-top:10px">Điều khoản thanh toán của hợp đồng ghi đợt 1 là <b>' +
      g.muc[0].pt + '%</b>.</div>';
  } else {
    html += '<div style="font-size:12.5px;color:#92400e;background:#fffbeb;border:1px solid #fde68a;' +
      'border-radius:9px;padding:9px 11px;margin-top:10px;line-height:1.5">Hợp đồng chưa khai tỷ lệ đặt cọc, ' +
      'máy đang lấy mặc định <b>50%</b>. Nếu hợp đồng ghi tỷ lệ khác thì bấm <b>Số khác</b>.</div>';
  }
  html += '</div>';

  var tienChon = hdMucKhac || Math.round(Number(g.gia_tri || 0) * Number(hdMuc || 0) / 100);
  var ndDemo = 'THANH TOAN ' + Math.round(hdMucKhac ? (Number(g.gia_tri) ? tienChon * 100 / Number(g.gia_tri) : 0) : Number(hdMuc)) +
    'PT GIA TRI HOP DONG ' + String(g.so_hop_dong || '').replace(/[^A-Za-z0-9]/g, '').toUpperCase();
  html += '<div class="sec">Máy sẽ ghi</div><div class="card" style="padding:12px 14px;line-height:1.8">' +
    '<div style="font-size:12.5px;color:#6b7280">Nội dung chuyển khoản</div>' +
    '<div style="font-family:ui-monospace,Menlo,monospace;font-size:12.5px;word-break:break-all;' +
    'background:#E4F9FD;border:1px solid #cbd5e1;border-radius:8px;padding:8px 10px">' + h(ndDemo) + '</div>' +
    '<div style="display:flex;justify-content:space-between;margin-top:8px"><span>Số tiền</span><b>' + money(tienChon) + ' đ</b></div>' +
    '<div style="display:flex;justify-content:space-between"><span>Gửi tới</span><b>' + h(g.email || '(chưa có email)') + '</b></div>' +
    '</div>';

  var b = frame('Phiếu thanh toán', html, {
    footer: '<button class="btn" id="hdLapPhieu">💵 Lập phiếu</button>'
  });
  b.addEventListener('click', function (e) {
    var m = e.target.closest('[data-hdmuc]');
    if (!m) return;
    var v = m.getAttribute('data-hdmuc');
    if (v === 'khac') {
      hoiNhap('Thu bao nhiêu tiền? (đồng)', String(hdMucKhac || '')).then(function (t) {
        if (t === null) return;
        var so = Number(String(t).replace(/[^0-9]/g, ''));
        if (!so) return baoTin('Số tiền phải lớn hơn 0.');
        if (so > Number(g.gia_tri)) return baoTin('Số tiền thu không được lớn hơn giá trị hợp đồng.');
        hdMucKhac = so;
        go(function () { return scrHdThuTien(name); }, true);
      });
      return;
    }
    hdMuc = Number(v); hdMucKhac = 0;
    go(function () { return scrHdThuTien(name); }, true);
  });
  document.getElementById('hdLapPhieu').onclick = async function () {
    busy(true);
    var kq;
    try {
      kq = await api('vagabond.thu_hop_dong.tao_phieu', hdMucKhac
        ? { hop_dong: name, so_tien: hdMucKhac }
        : { hop_dong: name, muc_pt: hdMuc });
      busy(false);
    } catch (e) { busy(false); return baoTin(errMsg(e) || 'Không lập được phiếu'); }
    hdMuc = null; hdMucKhac = 0;
    toast('Đã lập phiếu ' + (kq.ma_phieu || ''), 3600);
    go(function () { return scrHdPhieu(kq.name || kq.ma_phieu); }, true);
  };
}

/* ---------------- MAN GHI SO VA XUAT HOA DON ----------------

   Hai kieu nhap hang hoa (anh Viet chot 28/08/2026):
     "hd"  - lay thang tung dong tu bao gia goc cua hop dong
     "tay" - go tay tung dong

   Vi sao giu nguyen tung dong bao gia chu khong gop: bao gia la thu
   khach da doc va da dong y, to hoa don phai soi lai duoc vao do. */
var hdGsKieu = 'hd', hdGsDong = null, hdGsHd = null;

async function scrHdGhiSo(name) {
  frame('Ghi sổ hợp đồng', '<div class="emp"><div class="e1">⏳</div></div>');
  var g;
  try { g = await api('vagabond.hop_dong_hoa_don.dong_tu_hop_dong', { hop_dong: name }); }
  catch (e) { return frame('Ghi sổ hợp đồng', '<div class="emp"><div class="e1">⚠️</div><div>' + h((e && e.message) || 'Không đọc được') + '</div></div>'); }
  hdGsHd = g;
  if (hdGsDong === null) hdGsDong = (g.dong || []).map(function (x) { return Object.assign({}, x); });
  if (!g.co) hdGsKieu = 'tay';

  var html = '<div class="sec">Lấy hàng hoá từ đâu</div>' +
    '<div class="card" style="padding:12px 14px">' +
    '<div style="display:flex;gap:7px">' +
    '<button class="btn gh" data-hdgs="hd" style="margin:0;width:auto;flex:1;padding:7px 12px;font-size:13px;' +
    'border-radius:999px;font-weight:700;' + (hdGsKieu === 'hd' ? 'background:#50DBF2;border-color:#50DBF2;color:#04303A' : '') +
    (g.co ? '' : ';opacity:.45') + '">📋 Từ hợp đồng</button>' +
    '<button class="btn gh" data-hdgs="tay" style="margin:0;width:auto;flex:1;padding:7px 12px;font-size:13px;' +
    'border-radius:999px;font-weight:700;' + (hdGsKieu === 'tay' ? 'background:#50DBF2;border-color:#50DBF2;color:#04303A' : '') + '">✏️ Gõ tay</button>' +
    '</div>';
  if (!g.co) {
    html += '<div style="font-size:12.5px;color:#92400e;background:#fffbeb;border:1px solid #fde68a;' +
      'border-radius:9px;padding:9px 11px;margin-top:10px;line-height:1.5">' + h(g.vi_sao || '') + '</div>';
  } else if (hdGsKieu === 'hd') {
    html += '<div style="font-size:12.5px;color:#4b5563;margin-top:10px">Lấy từ báo giá <b>' + h(g.bao_gia) +
      '</b>, ' + (g.dong || []).length + ' dòng hàng.</div>';
  }
  html += '</div>';

  var ds = hdGsKieu === 'hd' ? (g.dong || []) : (hdGsDong || []);
  html += '<div class="sec">' + ds.length + ' dòng hàng</div><div class="card">';
  if (!ds.length) {
    html += '<div class="emp" style="padding:20px"><div class="e1">📦</div><div>Chưa có dòng hàng nào. Bấm Thêm dòng ở dưới.</div></div>';
  }
  ds.forEach(function (x, i) {
    var tt = Number(x.so_luong || 0) * Number(x.don_gia || 0) * (1 - Number(x.chiet_khau || 0) / 100);
    html += '<div class="hub"><div class="hi">' + (x.co_ma ? '🧁' : '✏️') + '</div>' +
      '<div class="ht"><div class="h1">' + h(x.ten_mon || x.ma_mon || '') + '</div>' +
      '<div class="h2">' + h(x.ma_mon || '(không có mã)') + ' · ' + (x.so_luong || 0) + ' ' + h(x.dvt || '') +
      ' × ' + money(x.don_gia) + (Number(x.chiet_khau) ? ' · CK ' + x.chiet_khau + '%' : '') +
      (Number(x.thue_pt) ? ' · VAT ' + x.thue_pt + '%' : '') + '</div></div>' +
      '<b style="white-space:nowrap">' + money(tt) + '</b>' +
      (hdGsKieu === 'tay' ? '<span data-hdgsxoa="' + i + '" style="margin-left:8px;color:#b3261e;font-weight:700;cursor:pointer">×</span>' : '') +
      '</div>';
  });
  html += '</div>';

  if (hdGsKieu === 'tay') {
    html += '<button class="btn gh" id="hdGsThem" style="margin:0 0 10px;width:100%">➕ Thêm dòng</button>' +
      '<div style="font-size:11.5px;color:#98a2b3;margin:0 2px 12px;line-height:1.5">' +
      'Món không có trong danh mục thì gõ tên tự do, máy đưa vào dòng dịch vụ. Không tự đẻ mã món mới.</div>';
  }

  var tong = ds.reduce(function (a, x) {
    return a + Number(x.so_luong || 0) * Number(x.don_gia || 0) * (1 - Number(x.chiet_khau || 0) / 100);
  }, 0);
  var lech = Math.abs(tong - Number(g.gia_tri_hd || 0));
  html += '<div class="card" style="padding:12px 14px;line-height:1.8">' +
    '<div style="display:flex;justify-content:space-between"><span>Cộng tiền hàng</span><b>' + money(tong) + ' đ</b></div>' +
    '<div style="display:flex;justify-content:space-between"><span>Giá trị hợp đồng</span><b>' + money(g.gia_tri_hd) + ' đ</b></div>' +
    '</div>';
  if (lech > 1000) {
    html += '<div class="card" style="padding:11px 13px;font-size:12.5px;line-height:1.55;color:#92400e;' +
      'background:#fffbeb;border:1px solid #fde68a">⚠️ Lệch <b>' + money(lech) + ' đ</b> so với hợp đồng. ' +
      'Máy sẽ hỏi lại một lần trước khi ghi sổ.</div>';
  }

  if (!Number(g.ghi_so_duoc || 0)) {
    html += '<div class="card" style="padding:11px 13px;font-size:12.5px;line-height:1.55;color:#4b5563">' +
      'Anh chị lập được tờ hoá đơn <b>nháp</b>, kế toán sẽ ghi sổ và xuất hoá đơn điện tử.</div>';
  }

  var nhan = Number(g.ghi_so_duoc || 0) ? '🧾 Ghi sổ và xuất hoá đơn' : '📝 Lập hoá đơn nháp';
  var b = frame('Ghi sổ hợp đồng', html, { footer: '<button class="btn" id="hdGsChot">' + nhan + '</button>' });

  b.addEventListener('click', function (e) {
    var k = e.target.closest('[data-hdgs]');
    if (k) {
      var v = k.getAttribute('data-hdgs');
      if (v === 'hd' && !g.co) return baoTin(g.vi_sao || 'Hợp đồng không có báo giá gốc.');
      hdGsKieu = v;
      if (v === 'tay' && !(hdGsDong || []).length) {
        hdGsDong = (g.dong || []).map(function (x) { return Object.assign({}, x); });
      }
      return go(function () { return scrHdGhiSo(name); }, true);
    }
    var x = e.target.closest('[data-hdgsxoa]');
    if (x) {
      hdGsDong.splice(Number(x.getAttribute('data-hdgsxoa')), 1);
      return go(function () { return scrHdGhiSo(name); }, true);
    }
  });

  var nThem = document.getElementById('hdGsThem');
  if (nThem) nThem.onclick = async function () {
    var ten = await hoiNhap('Tên món hoặc mã món:', '');
    if (!ten) return;
    var sl = await hoiNhap('Số lượng:', '1');
    if (sl === null) return;
    var gia = await hoiNhap('Đơn giá (đồng):', '0');
    if (gia === null) return;
    var vat = await hoiNhap('Thuế suất VAT (%):', String(g.thue_mac_dinh || 8));
    if (vat === null) return;
    hdGsDong.push({
      ma_mon: '', ten_mon: String(ten).trim(), dvt: '',
      so_luong: Number(String(sl).replace(/[^0-9.]/g, '')) || 0,
      don_gia: Number(String(gia).replace(/[^0-9]/g, '')) || 0,
      chiet_khau: 0, thue_pt: Number(String(vat).replace(/[^0-9.]/g, '')) || 0,
      co_ma: 0
    });
    go(function () { return scrHdGhiSo(name); }, true);
  };

  document.getElementById('hdGsChot').onclick = async function () {
    var gui = hdGsKieu === 'hd' ? (g.dong || []) : (hdGsDong || []);
    if (!gui.length) return baoTin('Chưa có dòng hàng nào để lập hoá đơn.');
    var xn = 0;
    if (lech > 1000) {
      var ok = await xacNhan('Cộng tiền hàng là ' + money(tong) + ' đ, lệch ' + money(lech) +
        ' đ so với giá trị hợp đồng (' + money(g.gia_tri_hd) + ' đ).\n\n' +
        'Hợp đồng đã ký là con số đã cam kết với khách. Anh chị chắc chắn tiếp tục?');
      if (!ok) return;
      xn = 1;
    }
    busy(true);
    var kq;
    try {
      kq = await api('vagabond.hop_dong_hoa_don.ghi_so', {
        hop_dong: name,
        dong: JSON.stringify(gui),
        ghi_so_luon: Number(g.ghi_so_duoc || 0) ? 1 : 0,
        xac_nhan_lech: xn
      });
      busy(false);
    } catch (e) { busy(false); return baoTin(errMsg(e) || 'Không lập được hoá đơn'); }
    hdGsDong = null; hdGsKieu = 'hd';
    var m = 'Đã lập hoá đơn ' + kq.hoa_don + (kq.ghi_so ? ', đã ghi sổ' : ', còn nháp chờ kế toán');
    toast(m, 5200);
    if (kq.hddt) toast(kq.hddt, 5200);
    (kq.nhac || []).forEach(function (c) { toast(c, 5000); });
    go(function () { return scrHdView(name); }, true);
  };
}

/* ---------------- MAN MOT PHIEU DA LAP ---------------- */
async function scrHdPhieu(ma) {
  frame('Phiếu ' + ma, '<div class="emp"><div class="e1">⏳</div></div>');
  var d;
  try { d = await api('vagabond.thu_hop_dong.xem_phieu', { name: ma }); }
  catch (e) { return frame('Phiếu ' + ma, '<div class="emp"><div class="e1">⚠️</div><div>' + h((e && e.message) || 'Không đọc được') + '</div></div>'); }
  var vn = function (x) { var p = String(x || '').split('-'); return p.length === 3 ? p[2] + '/' + p[1] + '/' + p[0] : (x || ''); };

  var html = '<div class="card" style="padding:12px 14px;line-height:1.75">' +
    '<div style="display:flex;justify-content:space-between;gap:8px"><b>' + h(d.ma_phieu || ma) + '</b>' +
    '<span style="font-weight:700;color:' + (d.trang_thai === 'Da thu' ? '#166534' : (d.trang_thai === 'Huy' ? '#b3261e' : '#b45309')) + '">' + h(d.nhan) + '</span></div>' +
    '<div style="font-size:13px;color:#6b7280">Hợp đồng ' + h(d.so_hop_dong || '') + '</div>' +
    '<div style="font-size:13px">' + h(d.ten_khach || '') + '</div>' +
    '<div style="display:flex;justify-content:space-between;margin-top:6px"><span>Số tiền phải thu</span><b>' + money(d.so_tien) + ' đ</b></div>' +
    (Number(d.da_thu) > 0 ? '<div style="display:flex;justify-content:space-between"><span>Đã nhận</span><b style="color:#0a8a4a">' + money(d.da_thu) + ' đ</b></div>' : '') +
    '<div style="display:flex;justify-content:space-between"><span>Hạn thanh toán</span><b>' + h(vn(d.han_tt)) + '</b></div>' +
    '</div>';

  html += '<div class="sec">Nội dung chuyển khoản</div>' +
    '<div class="card" style="padding:12px 14px">' +
    '<div style="font-family:ui-monospace,Menlo,monospace;font-size:12.5px;word-break:break-all;' +
    'background:#E4F9FD;border:1px solid #cbd5e1;border-radius:8px;padding:9px 11px">' + h(d.noi_dung_ck || '') + '</div>' +
    '<button class="btn gh" id="hdChepNd" style="margin:8px 0 0;width:100%">📋 Chép nội dung</button></div>';

  if (d.email_gui_toi) {
    html += '<div class="card" style="padding:11px 13px;font-size:12.5px;color:#0e7490">✉️ Đã gửi tới <b>' +
      h(d.email_gui_toi) + '</b>' + (d.email_gui_luc ? ' lúc ' + h(String(d.email_gui_luc).slice(0, 16)) : '') + '.</div>';
  }

  var nut = '<div style="display:flex;gap:8px"><button class="btn gh" id="hdPhXem" style="margin:0;flex:1">👁 Xem trước</button>' +
    '<button class="btn gh" id="hdPhPdf" style="margin:0;flex:1">📄 Xuất PDF</button>' +
    '<button class="btn" id="hdPhMail" style="margin:0;flex:1.2">📧 Gửi khách</button></div>';
  var b = frame('Phiếu ' + (d.ma_phieu || ma), html, { footer: nut });

  document.getElementById('hdChepNd').onclick = function () {
    try {
      navigator.clipboard.writeText(d.noi_dung_ck || '');
      toast('Đã chép nội dung chuyển khoản', 2600);
    } catch (e) { baoTin('Trình duyệt không cho chép tự động. Anh chị chọn tay dòng chữ ở trên.'); }
  };
  document.getElementById('hdPhXem').onclick = async function () {
    busy(true);
    try {
      var ht = await api('vagabond.thu_hop_dong.xem_truoc', { name: ma });
      busy(false);
      var hop = hopKhung('Phiếu ' + (d.ma_phieu || ma),
        '<div id="hdPhTo" style="background:#fff;padding:4px;overflow-x:auto;-webkit-overflow-scrolling:touch"><div style="width:180mm">' + ht.html + '</div></div>',
        '<button class="btn" id="hdPhDong" style="margin:0;flex:1">Đóng</button>');
      hop.box.querySelector('.x').onclick = hop.dong;
      hop.box.querySelector('#hdPhDong').onclick = hop.dong;
    } catch (e) { busy(false); baoTin(errMsg(e) || 'Không dựng được tờ phiếu'); }
  };
  document.getElementById('hdPhPdf').onclick = async function () {
    busy(true);
    try {
      var fl = await api('vagabond.thu_hop_dong.xuat_pdf', { name: ma });
      busy(false);
      bcTaiVe(fl.ten_file, fl.b64, fl.kieu);
      toast('Đã tải ' + fl.ten_file, 4200);
    } catch (e) { busy(false); baoTin(errMsg(e) || 'Không xuất được PDF'); }
  };
  document.getElementById('hdPhMail').onclick = async function () {
    var toi = await hoiNhap('Gửi phiếu tới email nào?', d.email || '');
    if (!toi) return;
    busy(true);
    try {
      await api('vagabond.thu_hop_dong.gui_email', { name: ma, email: toi });
      busy(false);
      toast('Đã gửi phiếu tới ' + toi, 4200);
      go(function () { return scrHdPhieu(ma); }, true);
    } catch (e) { busy(false); baoTin(errMsg(e) || 'Không gửi được'); }
  };
}

function hdKhoiThuTien(hd, d) {
  var duoc = hdThuDuoc(hd);
  var o = '<div class="sec">Thu tiền và ghi sổ</div><div class="card" style="padding:12px 14px">';
  if (!duoc) {
    o += '<div style="font-size:12.5px;color:#92400e;background:#fffbeb;border:1px solid #fde68a;' +
      'border-radius:9px;padding:10px 12px;line-height:1.55">Hợp đồng đang ở <b>' + h(hd.trang_thai) +
      '</b> nên chưa thu tiền và chưa xuất hoá đơn theo nó được. Con số trên hợp đồng chưa chốt. ' +
      'Chuyển sang <b>Đang thực hiện</b> rồi quay lại đây.</div></div>';
    return o;
  }
  o += '<button class="btn" id="hdThuTien" style="margin:0;width:100%">💵 Tạo phiếu thanh toán</button>' +
    '<button class="btn gh" id="hdGhiSo" style="margin:8px 0 0;width:100%">🧾 Ghi sổ và xuất hoá đơn</button>' +
    '<div style="font-size:11.5px;color:#98a2b3;margin-top:8px;line-height:1.5">' +
    'Phiếu thanh toán sinh sẵn mã QR và nội dung chuyển khoản để gửi khách. ' +
    'Ghi sổ là việc của kế toán, Sales lập được tờ nháp.</div>';
  o += '<div id="hdPhieuDs"></div></div>';
  return o;
}

function hdGanNutThuTien(hd, d) {
  var n1 = document.getElementById('hdThuTien');
  if (n1) n1.onclick = function () { go(function () { return scrHdThuTien(hd.name); }); };
  var n2 = document.getElementById('hdGhiSo');
  if (n2) n2.onclick = function () { go(function () { return scrHdGhiSo(hd.name); }); };
  if (document.getElementById('hdPhieuDs')) hdVeDsPhieu(hd.name);
}

/* Danh sach phieu da lap cua hop dong nay. Tai rieng sau khi ve man de
   khong lam cham buoc mo hop dong: nguoi ta mo hop dong de xem hop dong,
   khong phai de doi mot bang phieu. */
async function hdVeDsPhieu(name) {
  var o = document.getElementById('hdPhieuDs');
  if (!o) return;
  var kq;
  try { kq = await api('vagabond.thu_hop_dong.ds_phieu', { hop_dong: name }); }
  catch (e) { return; }
  var rows = (kq && kq.rows) || [];
  if (!rows.length) return;
  var t = '<div style="font-size:11.5px;font-weight:700;letter-spacing:.06em;color:#98a2b3;' +
    'text-transform:uppercase;margin:12px 0 6px">' + rows.length + ' phiếu đã lập</div>';
  rows.forEach(function (r) {
    var xong = r.trang_thai === 'Da thu';
    var huy = r.trang_thai === 'Huy';
    t += '<div class="hub" data-hdphieu="' + h(r.name) + '" style="margin-bottom:6px">' +
      '<div class="hi">' + (huy ? '⛔' : (xong ? '✅' : '💵')) + '</div>' +
      '<div class="ht"><div class="h1">' + h(r.ma_phieu || r.name) + '</div>' +
      '<div class="h2">' + h(r.nhan || '') + ' · ' + money(r.so_tien) + ' đ' +
      (r.han_tt ? ' · hạn ' + h(String(r.han_tt).split('-').reverse().join('/')) : '') + '</div></div></div>';
  });
  o.innerHTML = t;
  Array.prototype.forEach.call(o.querySelectorAll('[data-hdphieu]'), function (el) {
    el.onclick = function (ev) {
      ev.stopPropagation();
      var ma = el.getAttribute('data-hdphieu');
      go(function () { return scrHdPhieu(ma); });
    };
  });
}

function hdKhoiLichSu(d) {
  var pb = d.so_phien_ban || 0;
  if (!pb) return '';
  return '<div class="sec">Lịch sử phiên bản · ' + pb + ' bản</div>' +
    '<div class="card" style="padding:12px 14px">' +
    '<div style="font-size:12.5px;color:#6b7280;line-height:1.6">' +
    'Mỗi lần chốt một lần điều chỉnh, máy ghi lại một bản kèm đúng những ô đã đổi.</div>' +
    '<button class="btn gh" id="hdLichSu" style="margin:9px 0 0;width:100%;font-size:13.5px">' +
    '🕘 Xem nhật ký thay đổi</button></div>';
}

function hdGanNutDieuChinh(hd, d, name) {
  var lai = function () { go(function () { return scrHdView(name); }, true); };

  var nMo = document.getElementById('hdTtMo');
  if (nMo) nMo.onclick = async function () {
    var ly = await hoiChu('Mở thương thảo',
      'Khách yêu cầu sửa cái gì? Câu này nằm lại trong nhật ký và là thứ ' +
      'Giám đốc đọc đầu tiên.', '', { nhieu_dong: 1, goi_y: 'Ví dụ: khách xin dời ngày giao và giảm cọc còn 30%' });
    if (ly === null) return;
    busy(true);
    try {
      var r = await api('vagabond.hop_dong_dieu_chinh.mo_thuong_thao', { name: name, ly_do: ly });
      busy(false);
      if (r && r.nhac) baoTin(h(r.nhac), 'Hợp đồng đã có hoá đơn');
      else toast('Đã mở thương thảo. Bấm Sửa số liệu để cập nhật.', 4000);
      lai();
    } catch (e) { busy(false); baoTin((e && e.message) || 'Không mở được', 'Lỗi'); }
  };

  var nSua = document.getElementById('hdTtSua');
  if (nSua) nSua.onclick = function () {
    hdSua = { name: name, gt: {} };
    HD_O_SUA.forEach(function (o) { hdSua.gt[o.k] = hd[o.k]; });
    go(scrHdSuaSoLieu);
  };

  var nChot = document.getElementById('hdTtChot');
  if (nChot) nChot.onclick = async function () {
    var gc = await hoiChu('Chốt điều chỉnh',
      'Ghi thêm gì cho bản này không? Để trống cũng được, máy vẫn giữ lý do đã ghi lúc mở.',
      '', { nhieu_dong: 1 });
    if (gc === null) return;
    busy(true);
    try {
      var r = await api('vagabond.hop_dong_dieu_chinh.chot_dieu_chinh', { name: name, ghi_chu: gc });
      busy(false);
      hdKhacBietHop(r.nhan, r.khac_biet || [], r.loi_nhan);
      lai();
    } catch (e) { busy(false); baoTin((e && e.message) || 'Không chốt được', 'Lỗi'); }
  };

  var nDong = document.getElementById('hdTtDong');
  if (nDong) nDong.onclick = async function () {
    if (!await hoiCo('Đóng thương thảo',
      'Hợp đồng quay lại trạng thái cũ và KHÔNG sinh phiên bản mới. Những ô ' +
      'anh chị đã sửa thì vẫn giữ nguyên như đang sửa, chỉ là không có bản ghi ' +
      'nào đánh dấu lần này.', 'Đóng lại')) return;
    busy(true);
    try { await api('vagabond.hop_dong_dieu_chinh.huy_thuong_thao', { name: name }); busy(false); lai(); }
    catch (e) { busy(false); baoTin((e && e.message) || 'Lỗi', 'Lỗi'); }
  };

  /* ---- Đường TỆP. Chỉ cất tệp, không đọc. ---- */
  var oChot = document.getElementById('hdChotTep');
  var moTep = function () { if (oChot) { oChot.value = ''; oChot.click(); } };
  var nTai = document.getElementById('hdChotTai');
  var nDoi = document.getElementById('hdChotDoi');
  if (nTai) nTai.onclick = function () { hdCanhBaoGhiDe(hd, moTep); };
  if (nDoi) nDoi.onclick = function () { hdCanhBaoGhiDe(hd, moTep); };
  if (oChot) oChot.onchange = function () { hdTaiBanChot(name, oChot.files && oChot.files[0]); };

  var nGo = document.getElementById('hdChotGo');
  if (nGo) nGo.onclick = async function () {
    var ly = await hoiChu('Gỡ bản đã chốt',
      'Vì sao quay lại dùng bản máy tự sinh? Câu này nằm lại trong nhật ký của hợp đồng.', '');
    if (ly === null) return;
    if (!String(ly || '').trim()) return baoTin('Phải ghi lý do thì mới gỡ được.', 'Thiếu lý do');
    busy(true);
    try {
      var r = await api('vagabond.hop_dong_dieu_chinh.go_ban_chot', { name: name, ly_do: ly });
      busy(false); toast((r && r.loi_nhan) || 'Đã gỡ.', 4500); lai();
    } catch (e) { busy(false); baoTin((e && e.message) || 'Không gỡ được', 'Lỗi'); }
  };

  var nTaiChot = document.getElementById('hdTaiChot');
  if (nTaiChot) nTaiChot.onclick = async function () {
    busy(true);
    try {
      var f = await api('vagabond.hop_dong_dieu_chinh.tai_ve_ban_chot', { name: name });
      busy(false); bcTaiVe(f.ten_file, f.b64, f.kieu);
      toast('Đã tải ' + f.ten_file, 4000);
    } catch (e) { busy(false); baoTin((e && e.message) || 'Không tải được', 'Lỗi'); }
  };

  var nLs = document.getElementById('hdLichSu');
  if (nLs) nLs.onclick = function () { hdXemLichSu(name); };
}

/* Cảnh báo trước khi tải lên. Anh Việt dặn phải nói rõ: *"Bản upload này sẽ
   ghi đè và thay thế bản hợp đồng tự sinh của hệ thống."* */
async function hdCanhBaoGhiDe(hd, tiep) {
  var ok = await hoiCo('Upload bản Hợp đồng đã chốt',
    '<b>Bản upload này sẽ ghi đè và thay thế bản hợp đồng tự sinh của hệ thống.</b>' +
    '<br><br>Từ lúc tải lên, nút Xuất PDF tự sinh tắt hẳn, và thư gửi khách sẽ đính ' +
    'đúng tệp anh chị vừa chọn.' +
    '<br><br>Máy <b>không đọc</b> nội dung tệp. Nếu bản chốt có đổi giá hay số lượng ' +
    'thì anh chị vẫn phải gõ tay qua nút Điều chỉnh, không thì kế toán và kho vẫn ' +
    'chạy theo con số cũ.',
    'Đã hiểu, chọn tệp');
  if (ok) tiep();
}

function hdTaiBanChot(name, file) {
  if (!file) return;
  if (!/\.pdf$/i.test(file.name || '')) {
    return baoTin('Chỉ nhận tệp PDF. Bản Word thì bấm Lưu thành PDF rồi chọn lại, ' +
      'vì bản gửi khách phải là bản không sửa được nữa.', 'Sai định dạng');
  }
  if (file.size > 20 * 1024 * 1024) {
    return baoTin('Tệp nặng ' + Math.round(file.size / 1048576) + ' MB, quá 20 MB. ' +
      'Vui lòng xuất lại bản PDF nhẹ hơn.', 'Tệp quá nặng');
  }
  var fr = new FileReader();
  fr.onload = async function () {
    var gc = await hoiChu('Ghi chú cho bản này',
      'Ví dụ: bản chốt sau buổi họp 21/08, khách bỏ điều 5 và thêm điều khoản bảo mật.',
      '', { nhieu_dong: 1 });
    if (gc === null) gc = '';
    busy(true);
    try {
      var r = await api('vagabond.hop_dong_dieu_chinh.tai_ban_chot', {
        name: name, ten: file.name || 'hop-dong-da-chot.pdf',
        noi_dung: String(fr.result || ''), ghi_chu: gc
      });
      busy(false);
      toast((r && r.loi_nhan) || 'Đã tải lên.', 5500);
      go(function () { return scrHdView(name); }, true);
    } catch (e) {
      busy(false); baoTin((e && e.message) || 'Không tải lên được', 'Lỗi');
    }
  };
  fr.readAsDataURL(file);
}

/* ---- Form sửa số liệu. Sales gõ TAY từng ô. ---- */
function scrHdSuaSoLieu() {
  var f = hdSua;
  if (!f) return go(scrHopDong, true);
  var o = function (c) {
    var v = f.gt[c.k];
    var id = 'hds_' + c.k;
    if (c.kieu === 'dai') {
      return '<div class="vxl">' + h(c.nhan) + '</div>' +
        '<textarea class="vxi" id="' + id + '" data-hds="' + h(c.k) + '" rows="3" style="font-family:inherit">' +
        h(v == null ? '' : v) + '</textarea>';
    }
    return '<div class="vxl">' + h(c.nhan) + '</div>' +
      '<input class="vxi' + (c.kieu === 'tien' ? ' tien' : '') + '" id="' + id + '" data-hds="' + h(c.k) + '"' +
      (c.kieu === 'ngay' ? ' type="date"' : '') +
      (c.kieu === 'so' ? ' data-oso="1" inputmode="decimal"' : (c.kieu === 'tien' ? ' inputmode="numeric"' : '')) +
      ' value="' + h(v == null ? '' : (c.kieu === 'tien' ? tienChuoi(v) : v)) + '">';
  };
  var html = '<div class="vxf">' +
    '<div style="font-size:12.5px;color:#92400e;background:#fffbeb;border:1px solid #fde68a;' +
    'border-radius:10px;padding:11px 12px;line-height:1.65">' +
    '<b>Anh chị gõ tay từng ô.</b> Máy cố ý không đọc tệp của khách để điền hộ: ' +
    'một con số rút sai từ PDF sẽ chạy thẳng vào hoá đơn, sổ kế toán và lệnh xuất kho, ' +
    'mà vẫn trông rất hợp lý.</div>' +
    '<div style="font-size:12px;color:#6b7280;margin-top:10px;line-height:1.6">' +
    'Đổi <b>dòng hàng</b> (thêm bớt món, đổi số lượng từng món) thì phải sửa ở tờ ' +
    'báo giá nguồn rồi lập lại hợp đồng, vì Phụ lục 01 lấy từng dòng từ đó ra. ' +
    'Ô dưới đây là các điều khoản của chính tờ hợp đồng.</div>' +
    HD_O_SUA.map(o).join('') +
    '</div>';
  var b = frame('Sửa số liệu hợp đồng', html, {
    footer: '<button class="btn" id="hdsLuu" style="margin:0">Lưu số liệu mới</button>'
  });
  b.querySelectorAll('[data-hds]').forEach(function (n) {
    var k = n.getAttribute('data-hds');
    var doc = function () { f.gt[k] = n.classList.contains('tien') ? soTien(n.value) : n.value; };
    n.oninput = doc; n.onchange = doc;
  });
  document.getElementById('hdsLuu').onclick = async function () {
    busy(true);
    try {
      var r = await api('vagabond.hop_dong_dieu_chinh.cap_nhat_so_lieu', {
        name: f.name, gt: JSON.stringify(f.gt)
      });
      busy(false);
      toast('Đã lưu ' + ((r && r.da_sua) || []).length + ' ô. Bấm Chốt điều chỉnh để ghi thành bản mới.', 5000);
      if (r && r.nhac) baoTin(r.nhac, 'Thuế đổi theo ngày giao');
      var nm = f.name; hdSua = null;
      go(function () { return scrHdView(nm); }, true);
    } catch (e) { busy(false); baoTin((e && e.message) || 'Không lưu được', 'Lỗi'); }
  };
}

/* ---- Nhật ký phiên bản ---- */
function hdDongKhac(k) {
  var ve = function (v) {
    if (k.kieu === 'tien') return money(v) + ' đ';
    if (v === '' || v === null || v === undefined) return '(trống)';
    return String(v);
  };
  return '<div style="border-top:1px solid #f2f4f7;padding:7px 0;font-size:12.5px;line-height:1.55">' +
    '<div style="font-weight:700;color:#374151">' + h(k.nhan) + '</div>' +
    '<div style="color:#b3261e;text-decoration:line-through">' + h(ve(k.tu)) + '</div>' +
    '<div style="color:#047857;font-weight:700">' + h(ve(k.den)) + '</div></div>';
}

function hdKhacBietHop(nhan, khac, loi) {
  var than = '<div style="font-size:13px;color:#374151;line-height:1.6">' + h(loi || '') + '</div>';
  if (khac && khac.length) {
    than += '<div style="margin-top:10px">' + khac.map(hdDongKhac).join('') + '</div>';
  }
  var k = hopKhung(nhan || 'Đã chốt', than,
    '<button class="btn" data-hbok style="flex:1;margin:0">Đã hiểu</button>');
  k.box.querySelector('.x').onclick = k.dong;
  k.box.querySelector('[data-hbok]').onclick = k.dong;
}

async function hdXemLichSu(name) {
  busy(true);
  var r;
  try { r = await api('vagabond.hop_dong_dieu_chinh.lich_su', { name: name }); }
  catch (e) { busy(false); return baoTin((e && e.message) || 'Không đọc được nhật ký', 'Lỗi'); }
  busy(false);
  var ds = (r && r.ds) || [];
  if (!ds.length) return baoTin('Hợp đồng này chưa có bản điều chỉnh nào.', 'Nhật ký trống');
  var than = ds.map(function (x) {
    return '<div style="border:1px solid #e5e7eb;border-radius:10px;padding:10px 12px;margin-bottom:9px">' +
      '<div style="display:flex;justify-content:space-between;gap:8px;align-items:baseline">' +
      '<b style="font-size:14px">' + h(x.nhan || ('Hợp đồng v' + x.phien_ban)) + '</b>' +
      '<span style="font-size:12.5px;font-weight:700">' + money(x.gia_tri) + ' đ</span></div>' +
      '<div style="font-size:11.5px;color:#8a90a0;margin-top:2px">' +
      h(x.nguoi || '') + ' · ' + h(String(x.luc || '').slice(0, 16)) +
      (x.trang_thai_luc_chot ? ' · ' + h(x.trang_thai_luc_chot) : '') + '</div>' +
      (x.ly_do ? '<div style="font-size:12.5px;color:#4b5563;margin-top:5px;line-height:1.55">' + h(x.ly_do) + '</div>' : '') +
      (x.tep_chot ? '<div style="font-size:12px;margin-top:4px">📄 Bản chốt đính kèm</div>' : '') +
      ((x.khac_biet && x.khac_biet.length)
        ? '<div style="margin-top:6px">' + x.khac_biet.map(hdDongKhac).join('') + '</div>'
        : '<div style="font-size:12px;color:#9ca3af;margin-top:5px">Bản gốc, không có gì để so.</div>') +
      '</div>';
  }).join('');
  var k = hopKhung('Nhật ký thay đổi · ' + ds.length + ' bản', than,
    '<button class="btn" data-hlok style="flex:1;margin:0">Đóng</button>');
  k.box.querySelector('.x').onclick = k.dong;
  k.box.querySelector('[data-hlok]').onclick = k.dong;
}
