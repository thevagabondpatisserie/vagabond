/* Trang /xhd: khach quet QR cuoi bill giay, tu dien thong tin xuat hoa don.
   ERP map thang vao don ban hang; 23h30 he thong tu tao hoa don cho ky ben
   m-invoice, 23h tu ky, hoa don dien tu gui ve email khach trong dem. */
(function () {
  /* v1121: gõ 0 hay 000 là đơn vị không có mã số thuế, như ô trống (cùng luật hoa_don_vat.doc_mst). */
  function soMst(v) { var so = String(v || '').replace(/[^0-9]/g, ''); return /^0*$/.test(so) ? '' : so; }
  var qs = new URLSearchParams(location.search);
  var D = qs.get('d') || '', T = qs.get('t') || '', E = qs.get('e') || '';
  var goc = document.getElementById('vxThan');
  function h(t) { return String(t == null ? '' : t).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;'); }
  function goi(m, args) {
    var u = '/api/method/vagabond.ban_hang.' + m + '?' + new URLSearchParams(args).toString();
    return fetch(u, { headers: { Accept: 'application/json' } }).then(function (r) { return r.json(); }).then(function (j) {
      if (j.exc_type || j.exception) {
        var loi = 'Hệ thống gặp lỗi. Quý khách vui lòng thử lại.';
        try { loi = JSON.parse(j._server_messages)[0]; loi = JSON.parse(loi).message || loi; } catch (e) { }
        throw new Error(String(loi).replace(/<[^>]+>/g, ''));
      }
      return j.message;
    });
  }
  function tien(n) { return (Math.round(n || 0)).toLocaleString('vi-VN'); }
  if (!D || !T) { goc.innerHTML = '<div class="loi">Đường dẫn không hợp lệ. Quý khách vui lòng quét lại mã QR trên bill.</div>'; return; }
  goi('xhd_khach_xem', { d: D, t: T, e: E }).then(function (b) {
    if (b.da_xuat) {
      goc.innerHTML = '<div class="ok"><div class="e">✅</div><b>Bill này đã gửi hoặc đang chờ đối chiếu hoá đơn điện tử.</b><div class="phu" style="margin-top:6px">Nếu cần điều chỉnh thông tin, Quý khách vui lòng liên hệ The Vagabond.</div></div>';
      return;
    }
    var ngay = String(b.posting_date || '').split('-').reverse().join('/');
    goc.innerHTML =
      '<h1>Thông tin xuất hoá đơn</h1>' +
      '<div class="phu">Quý khách vui lòng điền thông tin trong thời hạn của link.<br>Hoá đơn điện tử sẽ gửi về email trong ngày.</div>' +
      '<div class="card"><div class="dong"><span>Bill</span><b>' + h(D) + '</b></div>' +
      '<div class="dong"><span>Ngày</span><b>' + h(ngay) + '</b></div>' +
      '<div class="dong"><span>Tổng tiền</span><b class="to">' + tien(b.grand_total) + ' đ</b></div></div>' +
      '<div class="card">' +
      '<label>Mã số thuế (10, 12 hoặc 13 số, nếu có)</label><input id="xMst" inputmode="numeric" value="' + h(b.vgb_xhd_mst) + '" placeholder="Nhập xong máy tự tra tên công ty">' +
      '<div class="bao" id="xBao"></div>' +
      '<div class="bao">Đơn vị không có mã số thuế (cơ quan nhà nước, trường học, hội, tổ chức nước ngoài) vui lòng để trống ô này, điền tên và địa chỉ.</div>' +
      '<label>Tên công ty hoặc cơ quan trên hoá đơn</label><input id="xTen" value="' + h(b.vgb_xhd_ten) + '">' +
      '<label>Địa chỉ trên hoá đơn</label><textarea id="xDc" rows="2">' + h(b.vgb_xhd_dia_chi) + '</textarea>' +
      '<label>Email nhận hoá đơn <span style="color:#ff8a95">*</span></label><input id="xEmail" type="email" value="' + h(b.vgb_xhd_email) + '" placeholder="Bắt buộc - hoá đơn điện tử gửi về đây">' +
      '<button id="xLuu">Lưu thông tin xuất hoá đơn</button></div>';
    var oM = document.getElementById('xMst'), oT = document.getElementById('xTen'),
      oD = document.getElementById('xDc'), oE = document.getElementById('xEmail'),
      oB = document.getElementById('xBao'), oL = document.getElementById('xLuu');
    oM.onblur = function () {
      var so = soMst(oM.value);
      if (so.length !== 10 && so.length !== 12 && so.length !== 13) { oB.textContent = so ? 'Mã số thuế phải 10, 12 hoặc 13 số.' : ''; return; }
      oB.textContent = 'Đang tra mã số thuế...';
      goi('xhd_khach_tra_mst', { mst: so }).then(function (kq) {
        if (kq && kq.ok) {
          if (!oT.value.trim()) oT.value = kq.ten || '';
          if (!oD.value.trim()) oD.value = kq.dia_chi || '';
          /* Cong thong tin thue co luc tra ve ten chi co loai hinh phap ly.
             Da xay ra that 22/08/2026. May chu chan lai luc luu, nhung bao
             ngay o day thi khach sua duoc lien. */
          if (kq.nghi_thieu) {
            oB.innerHTML = '<b style="color:#ffb020">Tên công ty tra về bị thiếu.</b> '
              + 'Cổng thuế chỉ trả về "' + h(kq.ten || '') + '". Quý khách vui lòng xem giấy phép kinh doanh '
              + 'rồi điền đủ tên vào ô bên dưới.';
            oT.focus();
          } else oB.textContent = 'Tra được: ' + (kq.ten || '');
        } else oB.textContent = 'Không tra được mã này. Quý khách vui lòng tự điền tên và địa chỉ.';
      }).catch(function () { oB.textContent = 'Không tra được mã này. Quý khách vui lòng tự điền tên và địa chỉ.'; });
    };
    oL.onclick = function () {
      var so = soMst(oM.value);
      if (so && so.length !== 10 && so.length !== 12 && so.length !== 13) return alert('Mã số thuế phải có 10, 12 hoặc 13 số. Đơn vị không có mã số thuế vui lòng để trống ô này.');
      if (!oT.value.trim()) return alert('Quý khách vui lòng điền tên đơn vị trên hoá đơn.');
      if (!so && !oD.value.trim()) return alert('Đơn vị không có mã số thuế vui lòng điền địa chỉ trên hoá đơn.');
      var mail = (oE.value || '').trim();
      if (!mail || mail.indexOf('@') < 0 || mail.indexOf('.') < 0) return alert('Quý khách vui lòng nhập email để nhận hoá đơn điện tử.');
      oL.disabled = true; oL.textContent = 'Đang lưu...';
      goi('xhd_khach_luu', { d: D, t: T, e: E, mst: so, ten: oT.value.trim(), dia_chi: oD.value.trim(), email: oE.value.trim() })
        .then(function () {
          goc.innerHTML = '<div class="ok"><div class="e">🧾</div><b>Đã nhận thông tin xuất hoá đơn!</b>' +
            '<div class="phu" style="margin-top:8px">Hoá đơn điện tử của <b>' + h(oT.value.trim()) + '</b><br>sẽ gửi về <b>' + h(oE.value.trim() || 'email Quý khách cung cấp') + '</b> trong ngày.<br><br>The Vagabond Pâtisserie trân trọng cảm ơn Quý khách.</div></div>';
        })
        .catch(function (e) { oL.disabled = false; oL.textContent = 'Lưu thông tin xuất hoá đơn'; alert(e.message || 'Chưa lưu được. Quý khách vui lòng thử lại.'); });
    };
  }).catch(function (e) {
    goc.innerHTML = '<div class="loi">' + h(e.message || 'Không mở được bill này.') + '</div>';
  });
})();
