/* ================= TAI SAN CO DINH VA CONG CU DUNG CU =================
   Anh Viet 14/08/2026: "chi Dung ke toan cung mong muon co the thao tac
   hach toan, dinh khoan, phan bo tai san (anh khong ranh nghiep vu nay)".

   Do that truoc khi lam: bang tai khoan da co san 2111, 2141, 242, 153 va
   ba tai khoan chi phi khau hao 6274 / 6414 / 6424. Nhung KHONG mot tai
   san nao duoc khai. Nen viec thieu khong phai bang tai khoan ma la du
   lieu - va cai kho khong phai "bam o dau" ma la "khai lam sao cho dung".

   Vi vay man nay hoi dung nam thu ke toan biet: ten, nhom, ngay dua vao
   su dung, nguyen gia, so nam. Con Item, Location, Asset Category - ba
   khai niem cua ERPNext - may tu dung o duoi, chi Dung khong thay. */
var tsChip = null, tsTim = '', tsNhom = null;

async function scrTaiSan() {
  if (qvChan('TS', 'Tài sản')) return;
  frame('Tài sản', '<div class="emp"><div class="e1">⏳</div><div>Đang đọc sổ tài sản...</div></div>');
  var kq;
  var ts = {};
  if (tsChip) ts.chip = tsChip;
  if (tsTim) ts.tu_khoa = tsTim;
  if (tsNhom) ts.nhom = tsNhom;
  try { kq = await api('vagabond.tai_san.danh_sach', ts); }
  catch (e) { if (qvLoi(e, 'Tài sản')) return; frame('Tài sản', '<div class="emp"><div class="e1">⚠️</div><div>' + h((e && e.message) || 'Không tải được') + '</div></div>'); return; }
  var rows = kq.rows || [], dem = kq.dem || {};

  var html = '';
  if (kq.chua_cai_dat) {
    html += '<div class="card" style="padding:14px;background:#fffbeb;border:1.5px solid #fde68a">' +
      '<div style="font-size:14px;font-weight:800;color:#92400e">Chưa lập nhóm tài sản</div>' +
      '<div style="font-size:13px;line-height:1.65;color:#92400e;margin-top:6px">' +
      'Trước khi khai tài sản đầu tiên, cần lập sáu nhóm tài sản để máy biết ghi sổ vào tài khoản nào. ' +
      'Bấm nút dưới, máy lập một lần rồi thôi.</div>' +
      (kq.sua_duoc ? '<button class="btn" id="tsCaiDat" style="margin-top:12px">🧱 Lập sáu nhóm tài sản</button>' : '') +
      '</div>';
  }

  var ccdc = (kq.nhom || []).filter(function (n) { return n.k === 'ccdc'; })[0];
  if (!kq.chua_cai_dat && ccdc && !ccdc.co_roi && kq.sua_duoc) {
    html += '<div class="card" style="padding:14px;background:#fffbeb;border:1.5px solid #fde68a">' +
      '<div style="font-size:14px;font-weight:800;color:#92400e">Nhóm công cụ dụng cụ chưa lập được</div>' +
      '<div style="font-size:13px;line-height:1.65;color:#92400e;margin-top:6px">' +
      'Năm nhóm tài sản cố định đã sẵn sàng. Riêng nhóm công cụ dụng cụ ghi vào tài khoản 242, ' +
      'mà ERPNext đòi tài khoản này phải được đánh dấu là tài khoản giữ giá trị. ' +
      'Đây là sửa bảng hệ thống tài khoản nên máy không tự làm.</div>' +
      '<button class="btn" id="tsMoKhoa" style="margin-top:12px">🔓 Xem và mở khoá</button></div>';
  }
  html += '<div class="card" style="padding:12px 14px"><input class="tin" id="tsQ" placeholder="Tìm theo tên tài sản hoặc mã" value="' + h(tsTim) + '" style="margin:0"></div>';

  var CHIP = [
    ['', '📚 Tất cả', kq.tat_ca],
    ['dang_dung', '✅ Đang dùng', dem.dang_dung],
    ['nhap', '📝 Còn nháp', dem.nhap],
    ['het_khau_hao', '🏁 Hết khấu hao', dem.het_khau_hao],
    ['da_thanh_ly', '🚫 Đã thanh lý', dem.da_thanh_ly]
  ];
  html += locGonThe([{ ten: 'Trạng thái', tap: tsChip || '', html: kmHangChip(CHIP.map(function (x) {
    return posChipNut('data-tsc="' + x[0] + '"', x[1] + ' · ' + (x[2] || 0), (tsChip || '') === x[0]);
  }).join('')) },
    { ten: 'Nhóm tài sản', tap: tsNhom || '', html: kmHangChip(
    [['', '🏷 Mọi nhóm']].concat((kq.nhom || []).map(function (n) { return [n.ten, n.icon + ' ' + n.ten]; })).map(function (x) {
      return posChipNut('data-tsn="' + h(x[0]) + '"', h(x[1]), (tsNhom || '') === x[0]);
    }).join('')) }]);

  html += '<div class="card" style="padding:12px 14px;background:#f0fdfa;border:1.5px solid #99f6e4">' +
    '<div style="font-size:11.5px;color:#0f766e;font-weight:800">THEO BỘ LỌC</div>' +
    '<div style="display:flex;justify-content:space-between;align-items:baseline;margin-top:5px">' +
    '<span style="font-size:13.5px;color:#374151">' + rows.length + ' tài sản · nguyên giá ' + money(kq.tong_nguyen_gia) + ' đ</span>' +
    '<b style="font-size:19px;color:#0f766e">còn lại ' + money(kq.tong_con_lai) + ' đ</b></div></div>';

  if (kq.sua_duoc) {
    html += '<div style="display:flex;gap:8px;margin-bottom:10px">' +
      '<button class="btn" id="tsKhai" style="flex:2;margin:0">➕ Khai tài sản</button>' +
      '<button class="btn gh" id="tsKh" style="flex:1;margin:0">🧮 Khấu hao</button></div>';
  }

  html += '<div class="sec">Danh sách · bấm để xem lịch khấu hao</div><div class="card">';
  if (!rows.length) html += '<div class="emp" style="padding:24px"><div class="e1">🏗️</div><div>Chưa có tài sản nào khớp bộ lọc.</div></div>';
  rows.forEach(function (r) {
    var pct = r.gross_purchase_amount ? Math.round(r.da_khau_hao * 100 / r.gross_purchase_amount) : 0;
    html += '<div class="hub" data-ts="' + h(r.name) + '">' +
      '<div class="hub-i" style="background:#f5f7fa">' + r.icon + '</div>' +
      '<div class="hub-t"><div class="t1">' + h(r.asset_name) + '</div>' +
      '<div class="t2">' + h(r.asset_category || '') + (r.bo_phan ? ' · ' + h(r.bo_phan) : '') + (r.docstatus === 0 ? ' · <span style="color:#b45309">còn nháp</span>' : '') + '</div>' +
      '<div class="t2">Nguyên giá ' + money(r.gross_purchase_amount) + ' đ · đã ' + (r.la_ccdc ? 'phân bổ ' : 'khấu hao ') + pct + '%</div>' +
      '</div><b style="white-space:nowrap;color:#0f766e">' + money(r.con_lai) + ' đ</b></div>';
  });
  html += '</div>';

  var b = frame('Tài sản', html, {});
  var q = document.getElementById('tsQ');
  if (q) q.onchange = function () { tsTim = q.value.trim(); go(scrTaiSan, true); };
  Array.prototype.forEach.call(document.querySelectorAll('[data-tsc]'), function (el) {
    el.onclick = function () { tsChip = el.getAttribute('data-tsc') || null; go(scrTaiSan, true); };
  });
  Array.prototype.forEach.call(document.querySelectorAll('[data-tsn]'), function (el) {
    el.onclick = function () { tsNhom = el.getAttribute('data-tsn') || null; go(scrTaiSan, true); };
  });
  b.addEventListener('click', function (e) {
    var r = e.target.closest('[data-ts]'); if (!r) return;
    go(function () { return scrTaiSanXem(r.getAttribute('data-ts')); });
  });
  var mk = document.getElementById('tsMoKhoa');
  if (mk) mk.onclick = async function () {
    var t;
    try { t = await api('vagabond.tai_san.mo_khoa_ccdc', { that_su: 0 }); } catch (er) { return baoTin((er && er.message) || 'Không đọc được'); }
    if (!await hoiCo('Mở khoá nhóm công cụ dụng cụ',
      'Nhóm công cụ dụng cụ ghi giá trị vào tài khoản ' + t.tk + '. ERPNext đòi tài khoản này phải được đánh dấu là tài khoản giữ giá trị thì mới cho phân bổ dần.\n\n' +
      'Loại hiện tại: ' + t.loai_hien_tai + '\nSẽ đổi thành: Fixed Asset\nSố bút toán đang nằm ở tài khoản này: ' + t.so_but_toan + '\n\n' +
      'Đây là sửa bảng hệ thống tài khoản. Chỉ đổi một trường loại tài khoản, không đổi số hiệu, không đổi tên, không đụng số dư. Kế toán trưởng nên xem trước khi bấm.',
      'Mở khoá')) return;
    busy(true);
    try { var kq = await api('vagabond.tai_san.mo_khoa_ccdc', { that_su: 1 }); busy(false); toast(kq.loi_nhan, 5000); }
    catch (er) { busy(false); return baoTin((er && er.message) || 'Mở khoá lỗi'); }
    go(scrTaiSan, true);
  };
  var cd = document.getElementById('tsCaiDat');
  if (cd) cd.onclick = async function () {
    var thu;
    try { thu = await api('vagabond.tai_san.cai_dat', { that_su: 0 }); } catch (er) { return baoTin((er && er.message) || 'Không đọc được'); }
    var mo = (thu.rows || []).map(function (x) { return x.ten + ': ' + x.ket_qua; }).join('\n');
    if (!await hoiCo('Lập nhóm tài sản', mo + '\n\nLập luôn?', 'Lập')) return;
    busy(true);
    try { var kq2 = await api('vagabond.tai_san.cai_dat', { that_su: 1 }); busy(false); toast('Xong ' + (kq2.rows || []).length + ' nhóm', 4000); }
    catch (er) { busy(false); return baoTin((er && er.message) || 'Lập nhóm lỗi'); }
    go(scrTaiSan, true);
  };
  var kh = document.getElementById('tsKh');
  if (kh) kh.onclick = function () { go(scrKhauHao); };
  var kt = document.getElementById('tsKhai');
  if (kt) kt.onclick = function () { tsKhai(kq.nhom || []); };
}


async function scrTaiSanXem(ma) {
  frame('Tài sản', '<div class="emp"><div class="e1">⏳</div><div>Đang mở...</div></div>');
  var d;
  try { d = await api('vagabond.tai_san.chi_tiet', { ma: ma }); }
  catch (e) { frame('Tài sản', '<div class="emp"><div class="e1">⚠️</div><div>' + h((e && e.message) || 'Không mở được') + '</div></div>'); return; }

  function o(nhan, giaTri) {
    if (!giaTri && giaTri !== 0) return '';
    return '<div style="display:flex;justify-content:space-between;gap:12px;padding:9px 0;border-bottom:1px solid #f1f3f6">' +
      '<span style="font-size:13px;color:#6b7280">' + h(nhan) + '</span>' +
      '<b style="font-size:13.5px;text-align:right">' + h(String(giaTri)) + '</b></div>';
  }

  var html = '<div class="card" style="padding:14px">' +
    '<div style="font-size:19px;font-weight:800">' + d.icon + ' ' + h(d.ten) + '</div>' +
    '<div style="font-size:13px;color:#6b7280;margin-top:2px">' + h(d.ma) + ' · ' + h(d.nhom || '') + '</div>' +
    '<div style="margin-top:10px"><span class="vxtag ' + (d.nhap ? 'c' : 'd') + '">' + h(d.trang_thai) + '</span>' +
    (d.bo_phan ? ' <span class="vxtag c2">' + h(d.bo_phan) + '</span>' : '') + '</div></div>';

  html += '<div class="card" style="padding:4px 14px 10px">' +
    o('Nguyên giá', money(d.nguyen_gia) + ' đ') +
    o(d.la_ccdc ? 'Đã phân bổ' : 'Đã khấu hao', money(d.da_khau_hao) + ' đ') +
    o('Giá trị còn lại', money(d.con_lai) + ' đ') +
    o('Ngày đưa vào sử dụng', d.ngay_dung ? hsNgayVn(String(d.ngay_dung).slice(0, 10)) : '') +
    o('Nơi để', d.noi_de) + o('Người giữ', d.nguoi_giu) +
    o('Số kỳ', d.so_ky_da_chay + ' / ' + d.so_ky + ' kỳ đã ghi sổ') +
    '</div>';

  var lich = (d.lich || []);
  var chuaGhi = lich.filter(function (x) { return !x.da_ghi; });
  html += '<div class="sec">Lịch ' + (d.la_ccdc ? 'phân bổ' : 'khấu hao') + ' · ' + lich.length + ' kỳ</div><div class="card">';
  if (!lich.length) html += '<div class="emp" style="padding:20px"><div class="e1">🧮</div><div>Chưa có lịch. Tài sản còn nháp thì ghi sổ trước.</div></div>';
  var batDau = Math.max(0, d.so_ky_da_chay - 2);
  lich.slice(batDau, batDau + 24).forEach(function (x) {
    html += '<div class="hub" style="cursor:default">' +
      '<div class="hub-i" style="background:' + (x.da_ghi ? '#f0fdf4' : '#f9fafb') + '">' + (x.da_ghi ? '✅' : '⏳') + '</div>' +
      '<div class="hub-t"><div class="t1" style="font-size:14.5px">' + hsNgayVn(String(x.ngay).slice(0, 10)) + '</div>' +
      '<div class="t2">Luỹ kế ' + money(x.luy_ke) + ' đ' + (x.but_toan ? ' · ' + h(x.but_toan) : '') + '</div></div>' +
      '<b style="white-space:nowrap">' + money(x.so_tien) + ' đ</b></div>';
  });
  if (lich.length > batDau + 24) html += '<div style="padding:10px 14px;font-size:12.5px;color:#6b7280">Còn ' + (lich.length - batDau - 24) + ' kỳ nữa phía sau.</div>';
  html += '</div>';

  if (chuaGhi.length) {
    html += '<div style="font-size:12.5px;color:#6b7280;padding:10px 4px;line-height:1.6">' +
      chuaGhi.length + ' kỳ chưa ghi sổ. Vào Tài sản, bấm Khấu hao để chạy chung cho mọi tài sản.</div>';
  }

  if (d.nhap && d.sua_duoc) html += '<button class="btn" id="tsGhi">📗 Ghi sổ tài sản này</button>';

  frame('Tài sản', html, { back: function () { go(scrTaiSan); } });
  var g = document.getElementById('tsGhi');
  if (g) g.onclick = async function () {
    if (!await hoiCo('Ghi sổ tài sản', 'Ghi sổ ' + d.ten + '? Máy sẽ dựng lịch khấu hao và từ đó khoá nguyên giá.', 'Ghi sổ')) return;
    busy(true);
    try { var kq = await api('vagabond.tai_san.ghi_so', { ma: d.ma }); busy(false); toast(kq.loi_nhan, 4000); }
    catch (er) { busy(false); return baoTin((er && er.message) || 'Ghi sổ lỗi'); }
    go(function () { return scrTaiSanXem(d.ma); }, true);
  };
}


/* Khai tai san: hoi dung nam thu, khong hoi Item hay Location. */
async function tsKhai(dsNhom) {
  if (!dsNhom || !dsNhom.length) return baoTin('Chưa lập nhóm tài sản.');
  var chuaCo = dsNhom.filter(function (n) { return !n.co_roi; });
  if (chuaCo.length === dsNhom.length) return baoTin('Chưa lập nhóm tài sản. Bấm nút Lập sáu nhóm tài sản trước.');

  var nhom = await hoiChon('Khai tài sản', 'Tài sản này thuộc nhóm nào? Nhóm quyết định số năm khấu hao và tài khoản chi phí.',
    dsNhom.filter(function (n) { return n.co_roi; }).map(function (n) {
      return { k: n.k, nhan: n.ten + ' · ' + n.nam + ' năm', mo_ta: n.mo_ta, icon: n.icon };
    }), null);
  if (!nhom) return;
  var n = dsNhom.filter(function (x) { return x.k === nhom; })[0] || {};

  var ten = await hoiChu('Khai tài sản', 'Tên tài sản, ghi như trên hoá đơn mua để sau này còn đối chiếu.', '', { bat_buoc: 1, goi_y: 'Lò nướng Unox XB695' });
  if (!ten) return;
  var gia = await hoiSo('Khai tài sản', 'Nguyên giá (chưa gồm thuế GTGT được khấu trừ).', '');
  if (!gia) return;
  var ngay = await hoiNgay(today());
  if (!ngay) return;
  var nam = await hoiSo('Khai tài sản', 'Số năm sử dụng. Nhóm ' + h(n.ten || '') + ' mặc định ' + (n.nam || '') + ' năm, sửa được.', String(n.nam || 5));
  if (!nam) return;
  var da = await hoiSo('Khai tài sản', 'Nếu tài sản mua từ trước và đã trích khấu hao rồi thì điền số đã trích. Chưa trích lần nào thì để 0.', '0');
  if (da === null) return;
  var noi = await hoiChu('Khai tài sản', 'Để ở đâu? Bỏ trống thì máy ghi The Vagabond Pâtisserie.', '', { goi_y: 'Bếp 307' });
  if (noi === null) return;

  if (!await hoiCo('Khai tài sản',
    ten + '\n' + (n.ten || '') + '\nNguyên giá ' + money(gia) + ' đ\nSử dụng từ ' + hsNgayVn(ngay) + '\nKhấu hao ' + nam + ' năm (' + (nam * 12) + ' tháng)' +
    (da ? '\nĐã trích trước ' + money(da) + ' đ' : '') +
    '\n\nMáy sẽ ghi sổ luôn và dựng lịch khấu hao ' + (nam * 12) + ' kỳ.', 'Khai và ghi sổ')) return;

  busy(true);
  try {
    var kq = await api('vagabond.tai_san.khai', {
      ten: ten, nhom: nhom, nguyen_gia: gia, ngay_dung: ngay,
      so_nam: nam, da_khau_hao: da || 0, noi_de: noi || '', ghi_so: 1
    });
    busy(false); toast(kq.loi_nhan, 5000);
    go(function () { return scrTaiSanXem(kq.ma); }, true);
  } catch (er) { busy(false); baoTin((er && er.message) || 'Khai tài sản lỗi'); }
}


async function scrKhauHao() {
  frame('Khấu hao', '<div class="emp"><div class="e1">⏳</div><div>Đang soát kỳ tới hạn...</div></div>');
  var d;
  try { d = await api('vagabond.tai_san.xem_truoc_khau_hao', {}); }
  catch (e) { frame('Khấu hao', '<div class="emp"><div class="e1">⚠️</div><div>' + h((e && e.message) || 'Không tải được') + '</div></div>'); return; }

  var html = '<div class="card" style="padding:14px;background:' + (d.so_ky ? '#fffbeb;border:1.5px solid #fde68a' : '#f0fdf4;border:1.5px solid #bbf7d0') + '">' +
    '<div style="font-size:11.5px;font-weight:800;color:' + (d.so_ky ? '#92400e' : '#166534') + '">TỚI HẠN TÍNH ĐẾN HÔM NAY</div>' +
    '<div style="display:flex;justify-content:space-between;align-items:baseline;margin-top:6px">' +
    '<span style="font-size:14px;color:#374151">' + d.so_ky + ' kỳ chưa ghi sổ</span>' +
    '<b style="font-size:20px;color:' + (d.so_ky ? '#92400e' : '#166534') + '">' + money(d.tong) + ' đ</b></div></div>';

  if ((d.theo_bo_phan || []).length) {
    html += '<div class="sec">Chia theo bộ phận</div><div class="card" style="padding:4px 14px 10px">' +
      (d.theo_bo_phan || []).map(function (x) {
        return '<div style="display:flex;justify-content:space-between;padding:9px 0;border-bottom:1px solid #f1f3f6">' +
          '<span style="font-size:13.5px;color:#374151">' + h(x.bo_phan) + '</span>' +
          '<b style="font-size:13.5px">' + money(x.so_tien) + ' đ</b></div>';
      }).join('') + '</div>';
  }

  if ((d.rows || []).length) {
    html += '<div class="sec">Từng kỳ</div><div class="card">';
    (d.rows || []).slice(0, 60).forEach(function (r) {
      html += '<div class="hub" style="cursor:default"><div class="hub-i" style="background:#f9fafb">⏳</div>' +
        '<div class="hub-t"><div class="t1" style="font-size:14.5px">' + h(r.ten) + '</div>' +
        '<div class="t2">' + hsNgayVn(String(r.ngay).slice(0, 10)) + ' · ' + h(r.nhom || '') + '</div></div>' +
        '<b style="white-space:nowrap">' + money(r.so_tien) + ' đ</b></div>';
    });
    if (d.con_nua) html += '<div style="padding:10px 14px;font-size:12.5px;color:#6b7280">Còn ' + d.con_nua + ' kỳ nữa.</div>';
    html += '</div>';
  } else {
    html += '<div class="card"><div class="emp" style="padding:24px"><div class="e1">✅</div><div>Không có kỳ nào tới hạn. Khấu hao đã ghi sổ đủ.</div></div></div>';
  }

  if (d.so_ky && d.sua_duoc) html += '<button class="btn" id="khChay">🧮 Ghi sổ khấu hao ' + d.so_ky + ' kỳ</button>';
  html += '<div style="font-size:12px;color:#98a2b3;padding:12px 4px;line-height:1.6">' +
    'Ghi sổ khấu hao sinh bút toán Nợ tài khoản chi phí của bộ phận, Có 214 hao mòn (hoặc Có 242 với công cụ dụng cụ). ' +
    'Bút toán đã ghi thì phải huỷ trong sổ chứ không xoá được.</div>';

  frame('Khấu hao', html, { back: function () { go(scrTaiSan); } });
  var c = document.getElementById('khChay');
  if (c) c.onclick = async function () {
    if (!await hoiCo('Ghi sổ khấu hao', 'Ghi sổ ' + d.so_ky + ' kỳ, tổng ' + money(d.tong) + ' đ?\n\nBút toán vào sổ rồi thì chỉ huỷ được chứ không sửa.', 'Ghi sổ')) return;
    busy(true);
    try { var kq = await api('vagabond.tai_san.chay_khau_hao', {}); busy(false); toast(kq.loi_nhan, 6000); }
    catch (er) { busy(false); return baoTin((er && er.message) || 'Chạy khấu hao lỗi'); }
    go(scrKhauHao, true);
  };
}


/* ================= HACH TOAN TAY VA DINH KHOAN MAU =================
   Do that: cong ty co 2.888 but toan so cai ma chi DUNG HAI but toan go
   tay. Nghia la moi thu trong so deu do may sinh tu hoa don va phieu kho;
   nhung viec ke toan phai tu go - trich luong, trich bao hiem, phan bo
   242, ket chuyen thue - chua tung duoc ghi lan nao.

   Man nay khong bat chi Dung nho so hieu tai khoan doi ung. Chon dinh
   khoan mau theo viec that, may bay san cap No va Co, chi dien so tien. */
var btChip = null, btTim = '', btDong = [], btMau = null, btNgay = null, btDienGiai = '';
/* v718: hàng chip Sao kê ('' tất cả, 'chua', 'du') và hàng chip khoảng ngày của màn danh sách. */
var btSaoKe = '', btSoNgay = 60;
/* v718: bút toán đang lập TỪ một dòng sao kê (màn Sao kê chưa có chứng từ): {name, tk, tien, ngay}.
   Lưu và ghi sổ xong thì gắn luôn dòng đó. Lập theo mẫu từ màn Bút toán thì là null. */
var btTuSaoKe = null;

/* THUẦN: chip gắn sao kê của một bút toán trên danh sách và trên từng phía. Màu luôn kèm chữ. */
function btNhanSaoKe(tt) {
  return { chua: ['c', 'Chưa gắn sao kê'], mot_phan: ['c', 'Gắn một phần'], du: ['d', 'Đã gắn sao kê'], khong_dong_bo: ['c2', 'Không cần gắn'] }[tt] || null;
}

async function scrButToan() {
  if (qvChan('BT')) return;
  frame('Bút toán', '<div class="emp"><div class="e1">⏳</div><div>Đang đọc...</div></div>');
  var kq;
  var ts = { so_ngay: btSoNgay };
  if (btChip) ts.chip = btChip;
  if (btSaoKe) ts.sao_ke = btSaoKe;
  if (btTim) ts.tu_khoa = btTim;
  try { kq = await api('vagabond.but_toan.danh_sach', ts); }
  catch (e) { frame('Bút toán', '<div class="emp"><div class="e1">⚠️</div><div>' + h((e && e.message) || 'Không tải được') + '</div></div>'); return; }
  var rows = kq.rows || [], dem = kq.dem || {};

  var html = '<div class="card" style="padding:12px 14px"><input class="tin" type="search" id="btQ" placeholder="Tìm theo diễn giải hoặc mã bút toán" value="' + h(btTim) + '" style="margin:0;text-align:left;font-size:15px;font-weight:400;padding:0 14px"></div>';

  var CHIP = [
    ['', '📚 Tất cả', kq.tat_ca],
    ['nhap', '📝 Còn nháp', dem.nhap],
    ['da_ghi', '📗 Đã ghi sổ', dem.da_ghi],
    ['da_huy', '🚫 Đã huỷ', dem.da_huy]
  ];
  var hTt = kmHangChip(CHIP.map(function (x) {
    return posChipNut('data-btc="' + x[0] + '"', x[1] + ' · ' + (x[2] || 0), (btChip || '') === x[0]);
  }).join(''));

  /* v718: thêm bộ lọc theo việc gắn sao kê ngân hàng và khoảng ngày (mục 2b.3). */
  var CHIP_SK = [['', 'Mọi bút toán', null], ['chua', 'Chưa gắn sao kê', dem.chua_gan], ['du', 'Đã gắn sao kê', dem.da_gan]];
  html += locGonThe([{ ten: 'Trạng thái', tap: btChip || '', html: hTt }, { ten: 'Sao kê', html: kmHangChip(CHIP_SK.map(function (x) {
    return posChipNut('data-btsk="' + x[0] + '"', x[1] + (x[2] == null ? '' : ' · ' + (x[2] || 0)), btSaoKe === x[0]);
  }).join('')) },
    { ten: 'Khoảng ngày', ngay: 1, html: kmHangChip([30, 60, 90, 180].map(function (n) {
      return posChipNut('data-btng="' + n + '"', n + ' ngày', btSoNgay === n);
    }).join('')) }]);

  if (kq.lap_duoc) html += '<button class="btn" id="btMoi">✍️ Lập bút toán</button>';

  var dangLoc = !!(btChip || btSaoKe || btTim);
  html += '<div class="sec">' + btSoNgay + ' ngày gần nhất' + (dangLoc ? ' · ' + (kq.so_dong || rows.length) + ' bút toán theo bộ lọc' : '') + '</div><div class="card">';
  if (!rows.length) html += '<div class="emp" style="padding:24px"><div class="e1">📒</div><div>' +
    (dangLoc ? 'Không có bút toán nào khớp bộ lọc. Bấm chip Tất cả, Mọi bút toán hoặc xoá chữ trong ô tìm.'
      : 'Chưa có bút toán nào trong ' + btSoNgay + ' ngày.' + (kq.lap_duoc ? ' Bấm Lập bút toán để tạo.' : '')) + '</div></div>';
  rows.forEach(function (r) {
    var mau = r.docstatus === 0 ? 'c' : (r.docstatus === 2 ? 'x' : 'd');
    var chu = r.docstatus === 0 ? 'Nháp' : (r.docstatus === 2 ? 'Đã huỷ' : 'Đã ghi sổ');
    html += '<div class="hub" data-bt="' + h(r.name) + '">' +
      '<div class="hub-i" style="background:#f5f7fa">📒</div>' +
      '<div class="hub-t" style="flex:1;min-width:0"><div class="t1">' + h(r.user_remark || r.title || r.name) + '</div>' +
      '<div class="t2">' + h(r.name) + ' · ' + hsNgayVn(String(r.posting_date).slice(0, 10)) + '</div>' +
      '<div class="t2"><span class="vxtag ' + mau + '">' + chu + '</span>' +
      (btNhanSaoKe(r.sao_ke) ? ' <span class="vxtag ' + btNhanSaoKe(r.sao_ke)[0] + '" data-btsktag="' + h(r.sao_ke) + '">' + btNhanSaoKe(r.sao_ke)[1] + '</span>' : '') + '</div></div>' +
      '<b style="white-space:nowrap;margin-left:auto;padding-left:10px">' + money(r.total_debit) + ' đ</b></div>';
  });
  if (kq.con_nua) html += '<div style="padding:10px 14px;font-size:12.5px;color:#6b7280">Còn ' + kq.con_nua + ' tờ nữa, gõ vào ô tìm để lọc bớt.</div>';
  html += '</div>';

  var b = frame('Bút toán', html, {});
  var q = document.getElementById('btQ');
  if (q) q.onchange = function () { btTim = q.value.trim(); go(scrButToan, true); };
  Array.prototype.forEach.call(document.querySelectorAll('[data-btc]'), function (el) {
    el.onclick = function () { btChip = el.getAttribute('data-btc') || null; go(scrButToan, true); };
  });
  Array.prototype.forEach.call(document.querySelectorAll('[data-btsk]'), function (el) {
    el.onclick = function () { btSaoKe = el.getAttribute('data-btsk') || ''; go(scrButToan, true); };
  });
  Array.prototype.forEach.call(document.querySelectorAll('[data-btng]'), function (el) {
    el.onclick = function () { btSoNgay = +el.getAttribute('data-btng') || 60; go(scrButToan, true); };
  });
  b.addEventListener('click', function (e) {
    var r = e.target.closest('[data-bt]'); if (!r) return;
    go(function () { return scrButToanXem(r.getAttribute('data-bt'), 'BT'); });
  });
  var m = document.getElementById('btMoi');
  if (m) m.onclick = function () { btChonMau(); };
}


async function btChonMau() {
  var d;
  try { d = await api('vagabond.but_toan.danh_sach_mau'); }
  catch (e) { return baoTin((e && e.message) || 'Không đọc được định khoản mẫu'); }
  var lc = (d.mau || []).map(function (m) {
    return { k: m.k, nhan: m.ten + (m.thieu_tk.length ? ' (thiếu ' + m.thieu_tk.length + ' TK)' : ''), mo_ta: m.mo_ta, icon: m.icon };
  });
  lc.push({ k: '@tu_do', nhan: 'Tự gõ từng dòng', mo_ta: 'Không theo mẫu nào, tự chọn tài khoản Nợ và Có.', icon: '✏️' });
  var chon = await hoiChon('Lập bút toán', 'Chọn việc muốn hạch toán. Hệ thống bày sẵn cặp tài khoản, bạn chỉ điền số tiền.', lc, null);
  if (!chon) return;
  btTuSaoKe = null;
  var m = (d.mau || []).filter(function (x) { return x.k === chon; })[0];
  /* v718: mẫu Chuyển tiền giữa hai tài khoản ngân hàng. Hai tài khoản chọn từ danh sách tài khoản
     ngân hàng công ty (máy chủ lọc), không gõ số hiệu. */
  if (m && +m.chon_ngan_hang) {
    var nh = d.tk_ngan_hang || [];
    if (nh.length < 2) return baoTin('Cần ít nhất hai tài khoản ngân hàng công ty đã khai tài khoản kế toán. Kế toán khai ở Tài khoản ngân hàng.');
    var lcNh = function (bo) { return nh.filter(function (x) { return x.tk !== bo; }).map(function (x) { return { k: x.tk, nhan: x.ten, mo_ta: x.mo_ta, icon: '🏦' }; }); };
    var den = await hoiChon('Tiền vào tài khoản nào', 'Tài khoản nhận tiền, ghi bên Nợ.', lcNh(''), null);
    if (!den) return;
    var tu = await hoiChon('Tiền ra từ tài khoản nào', 'Tài khoản chuyển tiền đi, ghi bên Có.', lcNh(den), null);
    if (!tu) return;
    var ten = function (tk) { return (nh.filter(function (x) { return x.tk === tk; })[0] || {}).ten || tk; };
    btMau = chon; btNgay = today(); btDienGiai = m.ten;
    btDong = [
      { tk: den, ten: ten(den), ben: 'no', nhan: 'Tiền vào ' + ten(den), so: 0, tu_tinh: 0, can_ben: 0, ben_ten: '' },
      { tk: tu, ten: ten(tu), ben: 'co', nhan: 'Tiền ra ' + ten(tu), so: 0, tu_tinh: 1, can_ben: 0, ben_ten: '' }
    ];
    return go(scrBtLap);
  }
  btMau = chon === '@tu_do' ? null : chon;
  btNgay = today();
  btDienGiai = m ? m.ten : '';
  btDong = m ? m.dong.filter(function (x) { return x.tk_day_du; }).map(function (x) {
    return { tk: x.tk_day_du, ten: x.tk + ' - ' + x.ten_tk, ben: x.ben, nhan: x.nhan, so: 0, tu_tinh: x.tu_tinh, can_ben: x.can_ben, loai_ben: x.loai_ben || '', ben_ten: '' };
  }) : [];
  go(scrBtLap);
}


function btTinhTuDong() {
  var no = 0, co = 0;
  btDong.forEach(function (x) { if (!x.tu_tinh) { if (x.ben === 'no') no += (+x.so || 0); else co += (+x.so || 0); } });
  btDong.forEach(function (x) {
    if (!x.tu_tinh) return;
    x.so = x.ben === 'co' ? Math.max(0, no - co) : Math.max(0, co - no);
  });
  var tn = 0, tc = 0;
  btDong.forEach(function (x) { if (x.ben === 'no') tn += (+x.so || 0); else tc += (+x.so || 0); });
  return { no: tn, co: tc, lech: tn - tc };
}


function scrBtLap() {
  var t = btTinhTuDong();
  var html = (btTuSaoKe ? '<div class="card" data-bttusk="1" style="padding:12px 14px;font-size:13px;color:#065f46;background:#f0fdf4;border:1px solid #bbf7d0">' +
    'Lập cho dòng sao kê ' + h(hsNgayVn(String(btTuSaoKe.ngay || '').slice(0, 10))) + ' · ' + money(btTuSaoKe.tien) + ' đ. Bấm Lưu và ghi sổ luôn thì hệ thống gắn dòng sao kê này vào bút toán.</div>' : '') +
    '<div class="card" style="padding:12px 14px">' +
    '<div class="vxl" style="margin-top:0">Diễn giải</div>' +
    '<input class="tin" id="btDg" style="margin:0" value="' + h(btDienGiai) + '" placeholder="Ví dụ: Trích lương tháng 08/2026">' +
    '<div class="vxl">Ngày hạch toán</div>' +
    '<button class="btn gh" id="btNg" style="margin:0;text-align:left">' + hsNgayVn(btNgay) + '</button></div>';

  html += '<div class="sec">Định khoản · điền số tiền cho dòng cần dùng</div><div class="card" style="padding:6px 12px 12px">';
  if (!btDong.length) html += '<div style="font-size:13px;color:#98a2b3;padding:14px 2px">Chưa có dòng nào. Bấm Thêm dòng bên dưới.</div>';
  btDong.forEach(function (x, i) {
    html += '<div style="padding:10px 0;border-bottom:1px solid #f1f3f6">' +
      '<div style="display:flex;align-items:center;gap:8px">' +
      '<span class="vxtag ' + (x.ben === 'no' ? 'c' : 'd') + '" style="flex:0 0 auto">' + (x.ben === 'no' ? 'Nợ' : 'Có') + '</span>' +
      '<div style="flex:1;min-width:0"><div style="font-size:14px;font-weight:600;color:#101828;overflow-wrap:anywhere">' + h(x.nhan || x.ten) + '</div>' +
      '<div style="font-size:13px;color:#475467;overflow-wrap:anywhere">' + h(x.ten) + '</div></div>' +
      '<button class="vxx" data-btxoa="' + i + '">&times;</button></div>' +
      '<input class="tin" data-btso="' + i + '" type="tel" data-oso="tien" inputmode="numeric" style="margin:8px 0 0;text-align:right' + (x.tu_tinh ? ';background:#f3f4f6' : '') + '" ' +
      (x.tu_tinh ? 'readonly ' : '') + 'value="' + (x.so ? money(x.so) : '') + '" placeholder="0">' +
      (x.tu_tinh ? '<div style="font-size:13px;color:#475467;margin-top:4px">Dòng này hệ thống tự tính cho cân</div>' : '') +
      (x.can_ben ? '<button class="btn gh" data-btben="' + i + '" style="margin:6px 0 0;min-height:44px;text-align:left;font-size:13px">' +
        (x.ben_ten ? '👤 ' + h(x.ben_hien || x.ben_ten) + ' · ' + h(x.ben_ten) + ' (bấm để đổi)' : '🔍 ' + btNhanBen(x)) + '</button>' : '') +
      '</div>';
  });
  html += '<button class="btn gh" id="btThem" style="margin-top:12px">➕ Thêm dòng</button></div>';

  var canBang = Math.abs(t.lech) < 1 && t.no > 0;
  html += '<div class="card" style="padding:12px 14px;background:' + (canBang ? '#f0fdfa;border:1.5px solid #99f6e4' : '#fef2f2;border:1.5px solid #fecaca') + '">' +
    '<div style="display:flex;justify-content:space-between;font-size:13.5px;color:#374151"><span>Tổng bên Nợ</span><b>' + money(t.no) + ' đ</b></div>' +
    '<div style="display:flex;justify-content:space-between;font-size:13.5px;color:#374151;margin-top:4px"><span>Tổng bên Có</span><b>' + money(t.co) + ' đ</b></div>' +
    '<div style="display:flex;justify-content:space-between;font-size:14px;margin-top:8px;font-weight:700;color:' + (canBang ? '#0f766e' : '#b3261e') + '">' +
    '<span>' + (canBang ? 'Đã cân' : 'Chênh lệch') + '</span><span>' + money(Math.abs(t.lech)) + ' đ</span></div></div>';

  html += '<button class="btn" id="btLuu"' + (canBang ? '' : ' disabled') + '>📝 Lưu nháp</button>' +
    '<button class="btn gh" id="btLuuGhi"' + (canBang ? '' : ' disabled') + '>📗 Lưu và ghi sổ luôn</button>';

  frame('Lập bút toán', html, { back: function () { go(scrButToan); } });

  var dg = document.getElementById('btDg');
  if (dg) dg.onchange = function () { btDienGiai = dg.value; };
  document.getElementById('btNg').onclick = async function () {
    var v = await hoiNgay(btNgay); if (v) { btNgay = v; go(scrBtLap, true); }
  };
  Array.prototype.forEach.call(document.querySelectorAll('[data-btso]'), function (el) {
    el.onchange = function () {
      var i = +el.getAttribute('data-btso');
      btDong[i].so = Number(String(el.value).replace(/[^0-9]/g, '')) || 0;
      go(scrBtLap, true);
    };
  });
  Array.prototype.forEach.call(document.querySelectorAll('[data-btben]'), function (el) {
    el.onclick = function () { btChonBen(btDong[+el.getAttribute('data-btben')]); };
  });
  Array.prototype.forEach.call(document.querySelectorAll('[data-btxoa]'), function (el) {
    el.onclick = function () { btDong.splice(+el.getAttribute('data-btxoa'), 1); go(scrBtLap, true); };
  });
  document.getElementById('btThem').onclick = function () { btThemDong(); };

  document.getElementById('btLuu').onclick = function () { btGui(0); };
  document.getElementById('btLuuGhi').onclick = function () { btGui(1); };
}


async function btThemDong() {
  var tu = await hoiChu('Thêm dòng', 'Gõ số hiệu hoặc tên tài khoản để tìm.', '', { goi_y: '642 hoặc lương' });
  if (tu === null) return;
  var d;
  try { d = await api('vagabond.but_toan.tim_tai_khoan', { tu_khoa: tu || '' }); }
  catch (e) { return baoTin((e && e.message) || 'Tìm lỗi'); }
  if (!(d.rows || []).length) return baoTin('Không thấy tài khoản nào khớp "' + tu + '".');
  var tk = await hoiChon('Chọn tài khoản', 'Chỉ hiện tài khoản chi tiết, không hiện tài khoản nhóm.',
    (d.rows || []).slice(0, 30).map(function (x) { return { k: x.ma, nhan: x.ten, mo_ta: x.kieu || x.loai, icon: '🏷' }; }), null);
  if (!tk) return;
  var r = (d.rows || []).filter(function (x) { return x.ma === tk; })[0] || {};
  var ben = await hoiChon('Ghi bên nào', 'Dòng này ghi bên Nợ hay bên Có?',
    [{ k: 'no', nhan: 'Bên Nợ', mo_ta: 'Tăng tài sản, tăng chi phí, giảm nợ phải trả.', icon: '🔺' },
     { k: 'co', nhan: 'Bên Có', mo_ta: 'Tăng nợ phải trả, tăng doanh thu, giảm tài sản.', icon: '🔻' }], null);
  if (!ben) return;
  btDong.push({ tk: tk, ten: r.ten || tk, ben: ben, nhan: r.ten || tk, so: 0, tu_tinh: 0, can_ben: r.can_ben, loai_ben: r.loai_ben || '', ben_ten: '' });
  go(scrBtLap, true);
}


/* v729 (chị Dung 07/12/2026): dòng tài khoản công nợ (131, 331) chọn khách hàng hay nhà cung cấp bằng ô tìm,
   không gõ tay mã. Loại bên do máy chủ trả theo loại tài khoản (but_toan.loai_ben). Bản nháp cũ chưa có loại
   thì hỏi một lần. */
function btNhanBen(x) {
  return x.loai_ben === 'Customer' ? 'Chọn khách hàng' : (x.loai_ben === 'Supplier' ? 'Chọn nhà cung cấp' : 'Chọn khách hàng hoặc nhà cung cấp');
}
async function btChonBen(x) {
  if (!x) return;
  var loai = x.loai_ben;
  if (!loai) {
    loai = await hoiChon('Dòng này của ai', 'Tài khoản công nợ phải ghi rõ đối tượng.',
      [{ k: 'Customer', nhan: 'Khách hàng', mo_ta: 'Phải thu khách hàng (131).', icon: '👤' },
       { k: 'Supplier', nhan: 'Nhà cung cấp', mo_ta: 'Phải trả người bán (331).', icon: '🏭' }], null);
    if (!loai) return;
  }
  if (loai === 'Customer') {
    return sheetTimKhach('Chọn khách hàng cho dòng ' + (x.nhan || x.ten), function (k) {
      x.loai_ben = 'Customer'; x.ben_ten = k.name; x.ben_hien = k.customer_name || k.name;
      go(scrBtLap, true);
    });
  }
  var d;
  busy(true);
  try { d = await api('vagabond.but_toan.tim_ncc', {}); }
  catch (e) { busy(false); return baoTin((e && e.message) || 'Chưa tải được danh mục nhà cung cấp. Thoát ra rồi mở lại.'); }
  busy(false);
  var ds = (d && d.ds) || [];
  if (!ds.length) return baoTin('Danh mục chưa có nhà cung cấp nào đang dùng. Thêm ở màn Nhà cung cấp rồi chọn lại.');
  var ma = await hoiChon('Chọn nhà cung cấp cho dòng ' + (x.nhan || x.ten), 'Gõ vài chữ tên hoặc mã số thuế để tìm nhanh.',
    ds.map(function (n) { return { k: n.ncc, nhan: n.ten, mo_ta: n.mst ? 'MST ' + n.mst : '' }; }), null);
  if (!ma) return;
  var n = ds.filter(function (q) { return q.ncc === ma; })[0] || {};
  x.loai_ben = 'Supplier'; x.ben_ten = ma; x.ben_hien = n.ten || ma;
  go(scrBtLap, true);
}

async function btGui(ghi) {
  var t = btTinhTuDong();
  if (Math.abs(t.lech) >= 1 || !t.no) return baoTin('Bút toán chưa cân, chưa lưu được.');
  var dung = btDong.filter(function (x) { return (+x.so || 0) > 0; });
  var thieu = dung.filter(function (x) { return +x.can_ben && !x.ben_ten; })[0];
  if (thieu) return baoTin('Dòng ' + (thieu.nhan || thieu.ten) + ' là tài khoản công nợ: bấm ' + btNhanBen(thieu) + ' ngay dưới số tiền rồi lưu lại.');
  var mo = dung.map(function (x) {
    return (x.ben === 'no' ? 'Nợ ' : 'Có ') + x.ten + ': ' + money(x.so) + ' đ';
  }).join('\n');
  if (!await hoiCo(ghi ? 'Lưu và ghi sổ' : 'Lưu nháp',
    (btDienGiai || 'Bút toán tay') + '\nNgày ' + hsNgayVn(btNgay) + '\n\n' + mo + '\n\nTổng ' + money(t.no) + ' đ' +
    (ghi ? '\n\nGhi sổ rồi thì chỉ huỷ được chứ không sửa.' : ''), ghi ? 'Ghi sổ' : 'Lưu nháp')) return;
  busy(true);
  try {
    var kq = await api('vagabond.but_toan.tao', {
      dong: JSON.stringify(dung.map(function (x) {
        return { tk: x.tk, no: x.ben === 'no' ? x.so : 0, co: x.ben === 'co' ? x.so : 0, ben: x.ben_ten || '' };
      })),
      ngay: btNgay, dien_giai: btDienGiai, mau: btMau || '', ghi_so: ghi ? 1 : 0
    });
    busy(false); toast(kq.loi_nhan, 5000);
    var sk = btTuSaoKe;
    btDong = []; btMau = null; btTuSaoKe = null;
    /* v718: bút toán lập từ một dòng sao kê và đã ghi sổ thì gắn luôn dòng đó. Gắn hỏng (ví dụ đã sửa
       số tiền khác dòng sao kê) không mất bút toán: báo rõ, màn bút toán vẫn có nút Gắn sao kê. */
    if (ghi && sk) {
      busy(true);
      try {
        var g = await api('vagabond.but_toan_sao_ke.gan', { ma: kq.ma, tk: sk.tk, dong: JSON.stringify([{ name: sk.name, phan_bo: sk.tien }]) });
        busy(false); toast(g.loi_nhan, 5000);
        skcDaGan[sk.name] = kq.ma;
      } catch (e2) { busy(false); await baoTin('Đã ghi sổ bút toán ' + kq.ma + ' nhưng chưa gắn được dòng sao kê: ' + ((e2 && e2.message) || 'lỗi chưa rõ') + ' Mở bút toán và bấm Gắn sao kê.'); }
    }
    go(function () { return scrButToanXem(kq.ma); }, true);
  } catch (er) { busy(false); baoTin((er && er.message) || 'Lưu bút toán lỗi'); }
}


async function btDoiTk(ma, maDong) {
  var tu = await hoiChu('Đổi tài khoản', 'Gõ số hiệu hoặc tên tài khoản muốn dùng.', '', { goi_y: '11211 hoặc MB Bank' });
  if (tu === null) return;
  var d;
  try { d = await api('vagabond.but_toan.tim_tai_khoan', { tu_khoa: tu || '' }); }
  catch (e) { return baoTin((e && e.message) || 'Tìm lỗi'); }
  var rows = (d.rows || []).filter(function (x) { return !x.can_ben; });
  if (!rows.length) return baoTin('Không thấy tài khoản nào khớp "' + tu + '".');
  var tk = await hoiChon('Chọn tài khoản', 'Chỉ hiện tài khoản chi tiết, không hiện tài khoản nhóm và tài khoản công nợ.',
    rows.slice(0, 30).map(function (x) { return { k: x.ma, nhan: x.ten, mo_ta: x.kieu || x.loai, icon: '🏷' }; }), null);
  if (!tk) return;
  busy(true);
  try { var kq = await api('vagabond.but_toan.doi_tai_khoan', { ma: ma, ma_dong: maDong, tk: tk }); busy(false); toast(kq.loi_nhan, 4000); }
  catch (er) { busy(false); return baoTin((er && er.message) || 'Đổi tài khoản lỗi'); }
  go(function () { return scrButToanXem(ma); }, true);
}


/* v718 (anh Việt 04/12/2026): khối "Sao kê ngân hàng" của một bút toán đã ghi sổ.
   Mỗi tài khoản ngân hàng công ty trong bút toán là một phía: chip trạng thái, các dòng sao kê
   đã gắn (có Bỏ gắn), dòng gợi ý duy nhất (Gắn dòng này) và nút Gắn sao kê mở màn chọn chung.
   Chỉ ghi phần đối chiếu, không đổi bút toán. */
function btSaoKeHtml(d) {
  var sk = d.sao_ke;
  if (!sk) return '';
  if (+sk.loi) return '<div class="sec">Sao kê ngân hàng</div><div class="card" style="padding:12px 14px;font-size:14px;color:#475467">Chưa đọc được trạng thái gắn sao kê. Tải lại màn để thử lại; vẫn lỗi thì báo quản trị hệ thống.</div>';
  if (!(sk.phia || []).length) return '';
  var html = '<div class="sec">Sao kê ngân hàng</div>';
  sk.phia.forEach(function (p, i) {
    var nh = btNhanSaoKe(p.trang_thai) || ['c2', ''];
    html += '<div class="card" data-btphia="' + h(p.tk) + '" style="padding:12px 14px">' +
      '<div style="display:flex;align-items:flex-start;gap:8px">' +
      '<div style="flex:1;min-width:0"><div style="font-size:15px;font-weight:700;overflow-wrap:anywhere">' + h(p.nhan) + '</div>' +
      '<div style="font-size:13px;color:#475467;margin-top:2px">' + (p.chieu === 'vao' ? 'Tiền vào ' : p.chieu === 'ra' ? 'Tiền ra ' : 'Tiền vào và ra ') + money(p.tien) + ' đ' +
      (p.trang_thai === 'mot_phan' ? ' · còn ' + money(p.con) + ' đ chưa gắn' : '') + '</div></div>' +
      '<div class="vxtag ' + nh[0] + '" data-btsktt="' + h(p.trang_thai) + '" style="flex:none">' + nh[1] + '</div></div>';
    if (p.trang_thai === 'khong_dong_bo') html += '<div style="font-size:13px;color:#475467;margin-top:8px">' +
      (+p.dong_bo ? 'Bút toán trước mốc nhắc sao kê nên không cần gắn.' : 'Tài khoản này chưa đồng bộ sao kê nên không cần gắn.') + '</div>';
    if (p.chieu === 'hon_hop' && p.trang_thai !== 'khong_dong_bo' && p.trang_thai !== 'du') html += '<div data-bthonhop="1" style="font-size:13px;color:#475467;margin-top:8px">Bút toán ghi cả Nợ và Có trên tài khoản này. Gắn sao kê ở Đối chiếu ngân hàng trên Desk.</div>';
    (p.gan || []).forEach(function (g) {
      html += '<div style="display:flex;align-items:center;gap:8px;margin-top:10px;padding-top:10px;border-top:1px solid #eaecf0">' +
        '<div style="flex:1;min-width:0"><div style="font-size:14px;font-weight:600">' + h(hsNgayVn(String(g.ngay || '').slice(0, 10))) + ' · ' + money(g.tien) + ' đ</div>' +
        '<div style="font-size:13px;color:#475467;overflow-wrap:anywhere">' + h(g.mo_ta || '(không có nội dung)') + '</div></div>' +
        (+g.bo_duoc ? '<button class="btn gh" data-btbo="' + h(g.name) + '" data-btbotien="' + Number(g.tien || 0) + '" style="flex:none;width:auto;margin:0;min-height:44px;padding:0 14px">Bỏ gắn</button>' : '') + '</div>';
    });
    if (p.goi_y) html += '<div data-btgoiy="' + i + '" style="margin-top:10px;padding:10px 12px;border-radius:12px;background:#f0fdf4;border:1px solid #bbf7d0">' +
      '<div style="font-size:13px;font-weight:700;color:#065f46">Có một dòng sao kê khớp số tiền và ngày</div>' +
      '<div style="font-size:14px;font-weight:600;margin-top:4px">' + h(hsNgayVn(String(p.goi_y.ngay || '').slice(0, 10))) + ' · ' + money(p.goi_y.tien) + ' đ</div>' +
      '<div style="font-size:13px;color:#475467;overflow-wrap:anywhere">' + h(p.goi_y.mo_ta || '(không có nội dung)') + '</div>' +
      '<button class="btn" data-btgandong="' + i + '" style="margin:10px 0 0;min-height:44px">Gắn dòng này</button></div>';
    if (+p.gan_duoc) html += '<button class="btn' + (p.goi_y ? ' gh' : '') + '" data-btgan="' + i + '" style="margin:10px 0 0;min-height:44px">' + (p.goi_y ? 'Chọn dòng sao kê khác' : 'Gắn sao kê') + '</button>';
    html += '</div>';
  });
  if (sk.ghi_chu) html += '<div class="card" style="padding:12px 14px;font-size:13px;color:#475467">' + h(sk.ghi_chu) + '</div>';
  return html;
}

function btSaoKeGan(k, d) {
  var phia = ((d.sao_ke || {}).phia) || [];
  function mo() { return go(function () { return scrButToanXem(d.ma, d.cua_doc); }, true); }
  async function gan(p, dong, tong) {
    if (!await hoiCo('Gắn sao kê', 'Gắn ' + money(tong) + ' đ sao kê ' + p.nhan + ' vào bút toán ' + d.ma + '?\n\nChỉ ghi phần đối chiếu ngân hàng, không đổi bút toán. Gắn nhầm thì bấm Bỏ gắn.', 'Gắn ' + money(tong) + ' đ')) return false;
    busy(true);
    try {
      var kq = await api('vagabond.but_toan_sao_ke.gan', { ma: d.ma, tk: p.tk, dong: dong });
      busy(false); toast(kq.loi_nhan, 5000);
      return true;
    } catch (er) { busy(false); await baoTin((er && er.message) || 'Chưa gắn được sao kê. Tải lại bút toán rồi thử lại.'); return false; }
  }
  Array.prototype.forEach.call(k.querySelectorAll('[data-btgandong]'), function (el) {
    el.onclick = async function () {
      var p = phia[+el.getAttribute('data-btgandong')];
      if (!p || !p.goi_y) return;
      if (await gan(p, JSON.stringify([{ name: p.goi_y.name, phan_bo: p.con }]), p.con)) mo();
    };
  });
  Array.prototype.forEach.call(k.querySelectorAll('[data-btgan]'), function (el) {
    el.onclick = function () {
      var p = phia[+el.getAttribute('data-btgan')];
      if (!p) return;
      go(function () {
        return scrKhopSepay({ loai: 'but_toan', ma: d.ma + ' · ' + p.nhan, api_doc: 'vagabond.but_toan_sao_ke.ung_vien',
          tham_so_doc: { ma: d.ma, tk: p.tk },
          chon: async function (dong, tong) { if (await gan(p, dong, tong)) back(); } },
          { tai_khoan: (p.bank_account || []).length === 1 ? p.bank_account[0] : '' });
      });
    };
  });
  Array.prototype.forEach.call(k.querySelectorAll('[data-btbo]'), function (el) {
    el.onclick = async function () {
      var ten = el.getAttribute('data-btbo');
      if (!await confirmSheet('Bỏ gắn sao kê', 'Bỏ gắn dòng sao kê ' + money(Number(el.getAttribute('data-btbotien') || 0)) + ' đ khỏi bút toán ' + d.ma + '? Bút toán giữ nguyên. Dòng sao kê trở lại danh sách chưa có chứng từ và tin 08:00 sẽ nhắc lại.', 'Bỏ gắn', true)) return;
      busy(true);
      /* Codex #654: bỏ gắn xong thì dấu "đã gắn trong phiên" của dòng này phải mất, không thì màn Sao kê
         chưa có chứng từ vẫn báo Đã gắn và giấu hai nút. */
      try { var kq = await api('vagabond.but_toan_sao_ke.bo_gan', { ma: d.ma, giao_dich: ten }); busy(false); delete skcDaGan[ten]; toast(kq.loi_nhan, 5000); }
      catch (er) { busy(false); return baoTin((er && er.message) || 'Chưa bỏ gắn được. Tải lại bút toán rồi thử lại.'); }
      mo();
    };
  });
}


async function scrButToanXem(ma, cuaDoc) {
  if (cuaDoc === 'BT' && qvChan('BT')) return;
  frame('Bút toán', '<div class="emp"><div class="e1">⏳</div><div>Đang mở...</div></div>');
  var d;
  try { d = await api(cuaDoc === 'BT' ? 'vagabond.but_toan.xem_bt' : 'vagabond.but_toan.xem', { ma: ma }); }
  catch (e) { frame('Bút toán', '<div class="emp"><div class="e1">⚠️</div><div>' + h((e && e.message) || 'Không mở được') + '</div></div>'); return; }

  d.cua_doc = cuaDoc;
  var html = '<div class="card" style="padding:14px">' +
    '<div style="font-size:18px;font-weight:700">' + h(d.dien_giai) + '</div>' +
    '<div style="font-size:13px;color:#6b7280;margin-top:2px">' + h(d.ma) + ' · ' + hsNgayVn(String(d.ngay).slice(0, 10)) + '</div>' +
    '<div style="margin-top:10px"><span class="vxtag ' + (d.nhap ? 'c' : (d.trang_thai === 'Đã huỷ' ? 'x' : 'd')) + '">' + h(d.trang_thai) + '</span></div></div>';

  html += '<div class="sec">Định khoản</div><div class="card" style="padding:6px 12px 12px">';
  (d.dong || []).forEach(function (x) {
    var no = x.no > 0;
    html += '<div style="display:flex;align-items:center;gap:9px;padding:10px 0;border-bottom:1px solid #f1f3f6">' +
      '<span class="vxtag ' + (no ? 'c' : 'd') + '" style="flex:0 0 auto">' + (no ? 'Nợ' : 'Có') + '</span>' +
      '<div style="flex:1;min-width:0"><div style="font-size:14px;font-weight:600;overflow-wrap:anywhere">' + h(x.ten_tk || x.tk) + '</div>' +
      (x.ben ? '<div style="font-size:11.5px;color:#98a2b3">' + h(x.ben) + '</div>' : '') +
      (x.doi_duoc ? '<button class="btn gh" data-btdoi="' + h(x.ma_dong) + '" style="margin:6px 0 0;padding:6px 10px;width:auto;font-size:12.5px">✏️ Đổi tài khoản</button>' : '') + '</div>' +
      '<b style="white-space:nowrap">' + money(no ? x.no : x.co) + ' đ</b></div>';
  });
  html += '<div style="display:flex;justify-content:space-between;padding:12px 0 2px">' +
    '<span style="font-weight:700">Tổng</span><span style="font-weight:700">' + money(d.tong) + ' đ</span></div></div>';

  html += btSaoKeHtml(d);

  /* v552: khoản trả trước khi lên ERP duyệt ở MỘT chỗ (Công nợ phải trả);
     màn này chỉ tra cứu, máy chủ trả ghi_duoc = 0 cho loại này. */
  if (d.duyet_o_cong_no && d.nhap) html += '<div class="card" style="padding:12px 14px;font-size:13px;color:#5a6070">Khoản trả trước khi lên ERP: duyệt và chọn tài khoản Có ở <b>Công nợ phải trả</b>.</div>';
  if (d.nhap && d.ghi_duoc) html += '<button class="btn" id="btGhi">📗 Ghi sổ</button>';
  if (!d.nhap && d.trang_thai === 'Đã ghi sổ' && d.ghi_duoc) html += '<button class="btn dg" id="btHuy">🚫 Huỷ bút toán</button>';

  var kBt = frame('Bút toán', html, { back: function () { go(scrButToan); } });
  btSaoKeGan(kBt, d);
  /* v552 (chị Dung 02/10/2026): đổi tài khoản một dòng của bút toán tay
     còn nháp. Dòng công nợ gắn NCC hay hoá đơn, và khoản trả trước khi lên
     ERP, không có nút này (máy chủ cũng chặn). */
  Array.prototype.forEach.call(document.querySelectorAll('[data-btdoi]'), function (el) {
    el.onclick = function () { btDoiTk(d.ma, el.getAttribute('data-btdoi')); };
  });
  var g = document.getElementById('btGhi');
  if (g) g.onclick = async function () {
    if (!await hoiCo('Ghi sổ', 'Ghi sổ bút toán ' + d.ma + '? Ghi rồi thì chỉ huỷ được chứ không sửa.', 'Ghi sổ')) return;
    busy(true);
    try { var kq = await api('vagabond.but_toan.ghi_so', { ma: d.ma }); busy(false); toast(kq.loi_nhan, 4000); }
    catch (er) { busy(false); return baoTin((er && er.message) || 'Ghi sổ lỗi'); }
    go(function () { return scrButToanXem(d.ma, d.cua_doc); }, true);
  };
  var hu = document.getElementById('btHuy');
  if (hu) hu.onclick = async function () {
    var ly = await hoiChu('Huỷ bút toán', 'Vì sao huỷ? Ghi lại để sau này còn truy.', '', { bat_buoc: 1, nhieu_dong: 1 });
    if (!ly) return;
    busy(true);
    try { var kq = await api('vagabond.but_toan.huy', { ma: d.ma, ly_do: ly }); busy(false); toast(kq.loi_nhan, 5000); }
    catch (er) { busy(false); return baoTin((er && er.message) || 'Huỷ lỗi'); }
    go(function () { return scrButToanXem(d.ma, d.cua_doc); }, true);
  };
}


/* ================= SAO KÊ CHƯA CÓ CHỨNG TỪ (v718, anh Việt 04/12/2026) =================
   Bày đúng các khoản tin 08:00 "Tiền vào / tiền ra tài khoản công ty chưa có chứng từ" đang nhắc
   (cùng nguồn sao_ke_cho), cộng khoản mới dưới 24 giờ. Từ một dòng: Lập bút toán (mở màn lập bút
   toán sẵn có, điền trước) hoặc Gắn bút toán có sẵn. Nhóm có luồng riêng (đối tác, đơn Pancake,
   Meta, nhà cung cấp) chỉ chỉ đường, không mời lập bút toán. Ghi sổ vẫn do Kế toán bấm. */
var skcLoc = { chieu: '', nhom: '', so_ngay: 0, tim: '' }, skcKq = null;
/* Dòng sao kê vừa gắn trong phiên này: {tên dòng: mã bút toán}. Màn chi tiết của dòng đó (còn nằm
   dưới ngăn xếp) vẽ lại là thấy "Đã gắn", không mời lập bút toán lần hai. Danh sách thì đọc lại máy chủ. */
var skcDaGan = {};
/* v728: dòng vừa ghi là tiền khách trả trước trong phiên này: {tên dòng: mã phiếu nạp}. */
var skcDaNap = {};
/* v1230: khoản máy vừa làm xong mà kết quả không phải một bút toán (lô chi, hồ sơ, phiếu thu nháp): {tên dòng: câu}. */
var skcDaXong = {};

async function scrSaoKeCho() {
  if (qvChan('SKCHO')) return;
  var luot = scrSaoKeCho.luot = (scrSaoKeCho.luot || 0) + 1, td = 'Sao kê chưa có chứng từ';
  frame(td, '<div class="emp"><div class="e1">⏳</div><div>Đang đọc sao kê...</div></div>');
  var kq;
  try { kq = await api('vagabond.sao_ke_cho.danh_sach', { chieu: skcLoc.chieu, nhom: skcLoc.nhom, so_ngay: skcLoc.so_ngay, tu_khoa: skcLoc.tim }); }
  catch (e) {
    if (luot !== scrSaoKeCho.luot) return;
    frame(td, '<div class="emp"><div class="e1">⚠️</div><div>' + h((e && e.message) || 'Chưa đọc được sao kê.') + ' Kéo xuống để tải lại.</div></div>');
    return;
  }
  if (luot !== scrSaoKeCho.luot) return;
  skcKq = kq;
  var rows = kq.rows || [], dc = kq.dem_chieu || {}, tong = kq.tong || {}, ms = kq.may_soan || {};
  /* Codex #654: máy chủ vừa trả dòng này là còn tiền chưa có chứng từ (bỏ gắn ở chỗ khác, hoặc mới gắn
     một phần), nên dấu trong phiên nhường cho máy chủ. */
  rows.forEach(function (r) { delete skcDaGan[r.name]; delete skcDaNap[r.name]; delete skcDaXong[r.name]; });
  var dangLoc = !!(skcLoc.chieu || skcLoc.nhom || skcLoc.so_ngay || skcLoc.tim);

  var html = '<div class="card" style="padding:12px 14px"><input class="tin" type="search" id="skcQ" aria-label="Tìm sao kê" placeholder="Tìm nội dung hoặc số tiền" value="' + h(skcLoc.tim) + '" style="margin:0;text-align:left;font-size:15px;font-weight:400;padding:0 14px;min-height:44px"></div>';
  html += '<div class="card" style="padding:12px 14px"><div style="display:flex;gap:10px">' +
    '<div style="flex:1;min-width:0"><div style="font-size:13px;color:#475467">Tiền vào chưa có chứng từ</div><div style="font-size:17px;font-weight:700">' + money(tong.vao) + ' đ</div></div>' +
    '<div style="flex:1;min-width:0"><div style="font-size:13px;color:#475467">Tiền ra chưa có chứng từ</div><div style="font-size:17px;font-weight:700">' + money(tong.ra) + ' đ</div></div></div>' +
    '<div style="font-size:13px;color:#475467;margin-top:6px">' + (dangLoc ? 'Tổng theo bộ lọc: ' : '') + (kq.so_dong || 0) + ' khoản, từ ' + h(hsNgayVn(kq.moc)) + '. Tin 08:00 nhắc các khoản đã quá 24 giờ.</div>' +
    /* v728: duyệt cả loạt các khoản máy soạn sẵn bút toán trong ĐÚNG bộ lọc đang xem (chỉ người ghi sổ được). */
    (+kq.duyet_duoc && ms.so ? '<button class="btn" id="skcLoat" style="margin:10px 0 0;width:100%;min-height:44px">Duyệt ' + ms.so + ' khoản máy soạn sẵn · ' + money(ms.tien) + ' đ</button>' : '') +
    '</div>';

  html += locGonThe([{ ten: 'Chiều tiền', html:
    kmHangChip([['', 'Tất cả'], ['vao', 'Tiền vào'], ['ra', 'Tiền ra']].map(function (x) {
      return posChipNut('data-skcchieu="' + x[0] + '"', x[1] + ' · ' + (dc[x[0]] || 0), skcLoc.chieu === x[0]);
    }).join('')) },
    { ten: 'Nhóm', tap: skcLoc.nhom, html: kmHangChip([posChipNut('data-skcnhom=""', 'Mọi nhóm', !skcLoc.nhom)].concat((kq.dem_nhom || []).map(function (x) {
      return posChipNut('data-skcnhom="' + h(x.ma) + '" title="' + h(x.ten) + '"', skcNhanNhom(x.ma, x.ten) + ' · ' + x.so, skcLoc.nhom === x.ma);
    })).join('')) },
    { ten: 'Khoảng ngày', ngay: 1, html: kmHangChip([[0, 'Từ ' + hsNgayVn(kq.moc).slice(0, 5)], [7, '7 ngày'], [30, '30 ngày']].map(function (x) {
      return posChipNut('data-skcngay="' + x[0] + '"', x[1], +skcLoc.so_ngay === x[0]);
    }).join('')) }]);

  html += '<div class="card">';
  if (!rows.length) html += '<div class="emp" style="padding:24px"><div class="e1">' + (dangLoc ? '🔎' : '✅') + '</div><div>' +
    (dangLoc ? 'Không có khoản nào khớp bộ lọc. Bấm Tất cả, Mọi nhóm hoặc xoá chữ trong ô tìm.'
      : 'Mọi khoản tiền vào, tiền ra tài khoản công ty từ ' + h(hsNgayVn(kq.moc)) + ' đều đã có chứng từ.') + '</div></div>';
  rows.forEach(function (r, i) {
    html += '<div class="hub" role="button" tabindex="0" data-phim="1" data-skc="' + i + '" style="align-items:flex-start;min-height:44px">' +
      '<div class="hub-i" aria-hidden="true" style="background:#f5f7fa">' + (r.chieu === 'vao' ? '⬇️' : '⬆️') + '</div>' +
      '<div class="hub-t" style="flex:1;min-width:0"><div class="t1" style="white-space:normal;overflow-wrap:anywhere">' + h(r.mo_ta || '(không có nội dung)') + '</div>' +
      '<div class="t2">' + h(hsNgayVn(r.ngay)) + ' · ' + h(r.nhan_ngan_hang) + '</div>' +
      /* v839: tiền vào tài khoản ảo nào, đơn web nào (thay cho chữ VAGABOND1 ngân hàng ghi). */
      (r.nguon_tien ? '<div class="t2" style="overflow-wrap:anywhere">🏷️ ' + h(r.nguon_tien) + '</div>' : '') +
      '<div class="t2"><span class="vxtag c">Chưa có chứng từ</span> <span class="vxtag c2">' + h(skcNhanNhom(r.nhom, r.ten_nhom)) + '</span>' +
      (+r.may_soan ? ' <span class="vxtag d">Máy soạn sẵn</span>' : '') + '</div></div>' +
      '<b style="white-space:nowrap;margin-left:auto;padding-left:10px">' + (r.chieu === 'vao' ? '+' : '-') + money(r.tien) + ' đ</b></div>';
  });
  if (kq.con_nua) html += '<div style="padding:10px 14px;font-size:13px;color:#475467">Còn ' + kq.con_nua + ' khoản nữa. Chọn chip nhóm hoặc gõ ô tìm để lọc bớt.</div>';
  html += '</div>';

  var k = frame(td, html, {});
  var q = document.getElementById('skcQ');
  if (q) q.onchange = function () { skcLoc.tim = q.value.trim(); go(scrSaoKeCho, true); };
  [['data-skcchieu', 'chieu'], ['data-skcnhom', 'nhom'], ['data-skcngay', 'so_ngay']].forEach(function (c) {
    Array.prototype.forEach.call(k.querySelectorAll('[' + c[0] + ']'), function (el) {
      el.onclick = function () {
        var v = el.getAttribute(c[0]) || '';
        skcLoc[c[1]] = c[1] === 'so_ngay' ? +v : v;
        if (c[1] === 'chieu') skcLoc.nhom = '';
        go(scrSaoKeCho, true);
      };
    });
  });
  k.addEventListener('click', function (e) {
    var el = e.target.closest('[data-skc]'); if (!el) return;
    var r = rows[+el.getAttribute('data-skc')];
    if (r) go(function () { return scrSaoKeChoXem(r); });
  });
  var lo = document.getElementById('skcLoat');
  if (lo) lo.onclick = function () {
    var ds = rows.filter(function (r) { return +r.may_soan; });
    go(function () { return scrSaoKeChoLoat(ds, kq.con_nua ? ms.so : ds.length); });
  };
}

/* THUẦN: nhãn gọn của nhóm việc cho chip (tối đa khoảng 16 ký tự); tên đầy đủ ở title và màn chi tiết. */
function skcNhanNhom(ma, ten) {
  return { noi_bo: 'Chuyển nội bộ', doi_tac: 'Đối tác', pancake: 'Đơn đặt', meta_the: 'Meta thẻ Visa', the: 'Thẻ Visa', tra_no_the: 'Trả nợ thẻ', lo_chi: 'Lô chi MB', thue: 'Thuế, phí', ncc: 'Nhà cung cấp', khac: 'Chưa rõ' }[ma] || String(ten || '').slice(0, 16);
}

/* THUẦN: chữ nút duyệt theo việc máy làm. Phiếu thu chỉ là bản nháp nên không ghi "ghi sổ". */
function skcNutDuyet(r) { return r.cach === 'gan' ? 'Gắn vào bút toán đó' : r.cach === 'thu' ? 'Lập phiếu thu nháp' : (r.cach === 'lo' || r.cach === 'ho_so') ? 'Ghi nhận đã thanh toán' : 'Duyệt và ghi sổ'; }

function skcGhiDau(ten, kq) { if (kq.nhan) skcDaXong[ten] = kq.nhan; else skcDaGan[ten] = kq.ma; }

function scrSaoKeChoXem(r) {
  if (qvChan('SKCHO')) return;
  var lap = +((skcKq || {}).lap_duoc) && +r.but_toan_duoc;
  var daGan = skcDaGan[r.name];
  if (skcDaNap[r.name] || skcDaXong[r.name]) {
    frame('Sao kê chưa có chứng từ', '<div class="card" style="padding:14px">' +
      '<div style="font-size:13px;color:#475467">' + (r.chieu === 'vao' ? 'Tiền vào ' : 'Tiền ra khỏi ') + h(r.nhan_ngan_hang) + ' · ' + h(hsNgayVn(r.ngay)) + '</div>' +
      '<div style="font-size:22px;font-weight:700;margin-top:2px">' + money(r.tien) + ' đ</div>' +
      '<div style="font-size:14px;overflow-wrap:anywhere;margin-top:8px">' + h(r.mo_ta || '(không có nội dung)') + '</div>' +
      (skcDaXong[r.name] ? '<div style="font-size:14px;font-weight:600;color:#065f46;margin-top:10px;overflow-wrap:anywhere">' + h(skcDaXong[r.name]) + '</div></div>'
        : '<div style="margin-top:10px"><span class="vxtag d">Đã ghi sổ phiếu nạp trả trước ' + h(skcDaNap[r.name]) + '</span></div></div>'), {});
    return;
  }
  if (daGan) {
    frame('Sao kê chưa có chứng từ', '<div class="card" style="padding:14px">' +
      '<div style="font-size:13px;color:#475467">' + (r.chieu === 'vao' ? 'Tiền vào ' : 'Tiền ra khỏi ') + h(r.nhan_ngan_hang) + ' · ' + h(hsNgayVn(r.ngay)) + '</div>' +
      '<div style="font-size:22px;font-weight:700;margin-top:2px">' + money(r.tien) + ' đ</div>' +
      '<div style="font-size:14px;overflow-wrap:anywhere;margin-top:8px">' + h(r.mo_ta || '(không có nội dung)') + '</div>' +
      '<div style="margin-top:10px"><span class="vxtag d">Đã gắn vào bút toán ' + h(daGan) + '</span></div></div>' +
      '<button class="btn gh" id="skcXemBt" style="min-height:44px">Xem bút toán ' + h(daGan) + '</button>', {});
    document.getElementById('skcXemBt').onclick = function () { go(function () { return scrButToanXem(daGan); }); };
    return;
  }
  var duyet = +((skcKq || {}).duyet_duoc);
  var html = '<div class="card" style="padding:14px">' +
    '<div style="font-size:13px;color:#475467">' + (r.chieu === 'vao' ? 'Tiền vào ' : 'Tiền ra khỏi ') + h(r.nhan_ngan_hang) + ' · ' + h(hsNgayVn(r.ngay)) + '</div>' +
    '<div style="font-size:22px;font-weight:700;margin-top:2px">' + money(r.tien) + ' đ</div>' +
    '<div style="font-size:14px;overflow-wrap:anywhere;margin-top:8px">' + h(r.mo_ta || '(không có nội dung)') + '</div>' +
    '<div style="margin-top:10px"><span class="vxtag c">Chưa có chứng từ</span>' + (+r.may_soan ? ' <span class="vxtag d">Máy soạn sẵn</span>' : '') + '</div></div>';
  /* v728: tiền đối tác về. Máy soạn sẵn hai dòng bút toán; kế toán kiểm rồi bấm Duyệt và ghi sổ. */
  if (+r.may_soan && !(r.soan || []).length) {
    /* v1230: lô chi, hồ sơ APP, phiếu thu: máy làm qua đúng cửa sẵn có, không có hai dòng Nợ, Có để bày. */
    html += '<div class="sec">Máy làm giúp</div><div class="card" style="padding:12px 14px;font-size:14px;overflow-wrap:anywhere">' + h(r.may_viec || '') + '</div>';
  } else if (+r.may_soan) {
    html += '<div class="sec">Bút toán máy soạn</div><div class="card" style="padding:4px 14px">' + (r.soan || []).map(function (x) {
      return '<div style="display:flex;gap:10px;align-items:flex-start;padding:10px 0;border-bottom:1px solid #f0f2f5">' +
        '<span class="vxtag ' + (+x.no ? 'd">Nợ' : 'c2">Có') + '</span>' +
        '<div style="flex:1;min-width:0;font-size:14px;overflow-wrap:anywhere">' + h(x.nhan || x.tk) + '<div style="font-size:13px;color:#475467">' + h(x.tk) + '</div></div>' +
        '<b style="white-space:nowrap">' + money(+x.no || +x.co) + ' đ</b></div>';
    }).join('') + (['the', 'lai', 'phi_nh', 'hd_mua'].indexOf(r.cach) >= 0
      ? '<div style="font-size:13px;color:#475467;padding:10px 0">' + h(r.may_viec || '') + '</div></div>'
      : r.nhom === 'tra_no_the'
      ? '<div style="font-size:13px;color:#475467;padding:10px 0">Ngân hàng tự trừ đúng số Đến hạn thanh toán của ' + h(r.nhan_ky_the || 'kỳ sao kê thẻ') + '. Không lập hồ sơ thanh toán cho khoản này.</div></div>'
      : '<div style="font-size:13px;color:#475467;padding:10px 0">Phí đối tác giữ lại (nếu có) cấn sau ở Công nợ phải trả, Phí đối tác đã giữ lại.</div></div>');
  } else if (r.doi_tac) {
    html += '<div class="card" style="padding:12px 14px;font-size:13px;color:#b54708">Hình thức thanh toán của đối tác này chưa khai tài khoản chờ tiền về nên máy chưa soạn bút toán. Quản trị hệ thống khai ở Desk, Mode of Payment, bảng Accounts.</div>';
  }
  /* Lô chi, hồ sơ, phiếu thu: khối Máy làm giúp đã nói đủ việc, không lặp lại lần hai. */
  if (!(+r.may_soan) || (r.soan || []).length) html += '<div class="sec">Việc cần làm</div><div class="card" style="padding:12px 14px">' +
    '<div style="font-size:15px;font-weight:700">' + h(r.ten_nhom) + '</div>' +
    '<div style="font-size:14px;color:#475467;margin-top:4px">' + h(r.viec) + '</div>' +
    (lap ? '' : '<div style="font-size:13px;color:#475467;margin-top:8px">' + (+r.but_toan_duoc ? 'Tài khoản của bạn chưa có quyền lập bút toán. Nhờ Kế toán xử lý khoản này.' : 'Nhóm này không lập bút toán ở đây: làm theo dòng trên, chứng từ lập xong thì khoản tự rời danh sách.') + '</div>') + '</div>';
  if (duyet && +r.may_soan) html += '<button class="btn" id="skcDuyet" style="min-height:44px">' + skcNutDuyet(r) + '</button>';
  else if (+r.may_soan) html += '<div class="card" style="padding:12px 14px;font-size:13px;color:#475467">Chỉ Kế toán có quyền ghi sổ duyệt được khoản này.</div>';
  /* v728: khoản Chưa rõ nguồn là tiền khách trả trước (cọc): ghi luôn phiếu nạp trả trước từ dòng này. */
  /* Khách trả hoá đơn còn nợ: máy tìm sẵn theo số hoá đơn, tên, mã số thuế; kế toán tick rồi lập phiếu thu nháp. */
  if (duyet && r.chieu === 'vao' && r.nhom === 'khac' && !r.da_co_phieu) html += '<button class="btn' + (!(+r.may_soan) && +r.so_goi_y ? '' : ' gh') + '" id="skcTraHd" style="min-height:44px">' + (+r.may_soan ? 'Chọn hoá đơn khác' : 'Khách trả hoá đơn còn nợ') + '</button>';
  if (duyet && r.chieu === 'vao' && r.nhom === 'khac') html += '<button class="btn gh" id="skcTraTruoc" style="min-height:44px">Ghi là tiền khách trả trước</button>';
  if (lap) html += '<button class="btn' + (+r.may_soan || (duyet && r.chieu === 'vao' && r.nhom === 'khac') ? ' gh' : '') + '" id="skcLap" style="min-height:44px">Lập bút toán cho khoản này</button>' +
    '<button class="btn gh" id="skcGan" style="min-height:44px">Gắn bút toán có sẵn</button>';
  frame('Sao kê chưa có chứng từ', html, {});
  var l = document.getElementById('skcLap'), g = document.getElementById('skcGan');
  if (l) l.onclick = function () { skcLapButToan(r); };
  if (g) g.onclick = function () { go(function () { return scrSaoKeChoGan(r); }); };
  var du = document.getElementById('skcDuyet');
  if (du) du.onclick = async function () {
    if (!await hoiCo(skcNutDuyet(r), (r.soan || []).length ? 'Ghi sổ bút toán máy soạn ' + money(r.tien) + ' đ và gắn dòng sao kê này?\n\nGhi rồi thì chỉ huỷ được chứ không sửa.'
      : (r.may_viec || '') + '\n\nSố tiền trên sao kê: ' + money(r.tien) + ' đ.', skcNutDuyet(r))) return;
    busy(true);
    try { var kq = await api('vagabond.sao_ke_duyet.duyet_doi_tac', { giao_dich: r.name }); busy(false); toast(kq.loi_nhan, 5000); skcGhiDau(r.name, kq); }
    catch (er) { busy(false); return baoTin((er && er.message) || 'Chưa ghi sổ được. Tải lại rồi thử lại.'); }
    back();
  };
  var hd = document.getElementById('skcTraHd');
  if (hd) hd.onclick = function () { skcHd = { r: r, chon: {}, tim: '', phan: '' }; go(scrSaoKeChoHoaDon); };
  var tt = document.getElementById('skcTraTruoc');
  if (tt) tt.onclick = function () { skcTt = { r: r, khach: null, anh: [], phieu: '' }; go(scrSaoKeChoTraTruoc); };
}

/* v728: duyệt cả loạt các khoản máy soạn sẵn. Xem lại danh sách rồi bấm một lần; máy chủ ghi từng khoản
   trong điểm lưu riêng, khoản lỗi giữ nguyên và báo lý do. Mỗi lượt gửi tối đa 50 khoản. */
async function scrSaoKeChoLoat(ds, tongSo) {
  var td = 'Duyệt khoản máy soạn sẵn', tien = ds.reduce(function (a, r) { return a + (+r.tien || 0); }, 0);
  var html = '<div class="card" style="padding:12px 14px"><div style="font-size:13px;color:#475467">Máy soạn theo đúng số tiền sao kê. Mỗi dòng ghi rõ máy sẽ làm gì; khoản chưa làm được thì giữ nguyên và báo lý do.</div>' +
    '<div style="font-size:17px;font-weight:700;margin-top:6px">' + ds.length + ' khoản · ' + money(tien) + ' đ</div>' +
    (tongSo > ds.length ? '<div style="font-size:13px;color:#b54708;margin-top:4px">Màn đang bày ' + ds.length + ' trên ' + tongSo + ' khoản. Duyệt xong, quay lại để duyệt tiếp.</div>' : '') + '</div><div class="card">';
  ds.forEach(function (r) {
    html += '<div class="hub" style="align-items:flex-start;min-height:44px"><div class="hub-i" aria-hidden="true" style="background:#f5f7fa">' + (r.chieu === 'ra' ? '⬆️' : '⬇️') + '</div>' +
      '<div class="hub-t" style="flex:1;min-width:0"><div class="t1" style="white-space:normal;overflow-wrap:anywhere">' + h(r.mo_ta || '') + '</div>' +
      '<div class="t2">' + h(hsNgayVn(r.ngay)) + ' · ' + h(r.nhan_ngan_hang) + '</div>' +
      '<div class="t2" style="overflow-wrap:anywhere">' + (!(r.soan || []).length ? h(r.may_viec || '') : r.chieu === 'ra' ? 'Nợ ' + h(((r.soan || [])[0] || {}).nhan || '') : 'Có ' + h(((r.soan || [])[1] || {}).nhan || '')) + '</div>' +
      '<div class="t2" data-skcl="1" id="skcL_' + h(r.name) + '"><span class="vxtag c">Chờ duyệt</span></div></div>' +
      '<b style="white-space:nowrap;margin-left:auto;padding-left:10px">' + money(r.tien) + ' đ</b></div>';
  });
  html += '</div><button class="btn" id="skcLoatOk" style="min-height:44px">Duyệt ' + ds.length + ' khoản</button>';
  frame(td, html, {});
  document.getElementById('skcLoatOk').onclick = async function () {
    if (!await hoiCo('Duyệt khoản máy soạn sẵn', 'Máy làm ' + ds.length + ' khoản trên danh sách, tổng ' + money(tien) + ' đ theo sao kê, và gắn từng dòng sao kê?\n\nKhoản đã ghi sổ thì chỉ huỷ được chứ không sửa.', 'Duyệt ' + ds.length + ' khoản')) return;
    busy(true);
    var ok = 0, loi = 0, ten = ds.map(function (r) { return r.name; });
    try {
      for (var i = 0; i < ten.length; i += 50) {
        var kq = await api('vagabond.sao_ke_duyet.duyet_loat', { ds: JSON.stringify(ten.slice(i, i + 50)) });
        (kq.rows || []).forEach(function (x) {
          var o = document.getElementById('skcL_' + x.name);
          if (+x.ok) { ok++; skcGhiDau(x.name, x); if (o) o.innerHTML = x.nhan ? '<span style="font-size:13px;font-weight:600;color:#065f46;overflow-wrap:anywhere">' + h(x.nhan) + '</span>' : '<span class="vxtag d">Đã ghi sổ ' + h(x.ma || '') + '</span>'; }
          else { loi++; if (o) o.innerHTML = '<span class="vxtag x">Chưa ghi</span> <span style="font-size:13px;color:#912018">' + h(x.loi || '') + '</span>'; }
        });
      }
      busy(false);
    } catch (er) { busy(false); return baoTin((er && er.message) || 'Chưa duyệt được. Tải lại rồi thử lại.'); }
    toast('Đã làm xong ' + ok + ' khoản' + (loi ? ', ' + loi + ' khoản chưa ghi, xem lý do trên từng dòng' : '') + '.', 6000);
    var b = document.getElementById('skcLoatOk');
    if (b) { b.textContent = 'Quay lại danh sách'; b.onclick = function () { back(); }; }
  };
}

/* Màn con của scrSaoKeChoXem: chọn hoá đơn mà khoản tiền vào này trả. Máy bày sẵn các tờ có số hoá đơn, tên hay
   mã số thuế trong nội dung, hoặc đúng số tiền; gõ tìm thì ra mọi tờ còn nợ. Chỉ lập phiếu thu NHÁP. */
var skcHd = null;

/* THUẦN: câu và quyền bấm theo tổng đã chọn. Cùng luật với khop_cong_no.phan_thu: tờ vừa có công nợ vừa có phần
   khách trả ngay chưa có phiếu thu thì bày hai phần cho kế toán chọn (hoi = 1), đúng bằng một phần thì chọn sẵn. */
function skcTongHd(tien, chon, chonPhan) {
  var ten = Object.keys(chon), ngay = 0, con = 0;
  ten.forEach(function (k) { con += +chon[k].con || 0; ngay += +chon[k].tra_ngay || 0; });
  var no = con - ngay, so = 'Đã chọn ' + ten.length + ' hoá đơn', bang = function (a) { return Math.abs(a - tien) < 1; };
  if (!ten.length) return { duoc: 0, cau: 'Chưa chọn hoá đơn nào.' };
  if (tien > con + 1) return { duoc: 0, cau: so + ', còn nợ ' + money(con) + ' đ. Khách chuyển dư ' + money(tien - con) + ' đ: chọn thêm hoá đơn khách trả cùng lần này.' };
  var phan = '', hoi = 0;
  if (ngay < 1) phan = 'no';
  else if (no < 1 || bang(con)) phan = 'ca_to';
  else {
    if (tien > Math.max(no, ngay) + 1) return { duoc: 0, cau: so + ': công nợ ' + money(no) + ' đ, phần trả ngay chưa có phiếu thu ' + money(ngay) + ' đ. Khách chuyển lớn hơn từng phần mà chưa đủ cả hai: kiểm lại với khách.' };
    hoi = 1;
    if ((chonPhan === 'no' && tien <= no + 1) || (chonPhan === 'ngay' && tien <= ngay + 1)) phan = chonPhan;
    else if (bang(no) !== bang(ngay)) phan = bang(no) ? 'no' : 'ngay';
    if (!phan) return { duoc: 0, hoi: 1, no: no, ngay: ngay, phan: '', cau: so + '. Khách đang trả phần nào?' };
  }
  var tong = phan === 'no' ? no : phan === 'ngay' ? ngay : con, ra = { duoc: 1 };
  if (hoi) { ra.hoi = 1; ra.no = no; ra.ngay = ngay; ra.phan = phan; }
  if (phan === 'ngay') so += ', phần trả ngay';
  ra.cau = tien > tong - 1 ? so + ', đủ ' + money(tien) + ' đ.' : so + ', còn nợ ' + money(tong) + ' đ. Khách trả một phần, sau khoản này còn ' + money(tong - tien) + ' đ.';
  return ra;
}

/* Màn con của scrSaoKeChoXem: chọn hoá đơn mà khoản tiền vào này trả. */
async function scrSaoKeChoHoaDon() {
  var t = skcHd; if (!t || !t.r) return back();
  var r = t.r, td = 'Khách trả hoá đơn còn nợ';
  var dau = '<div class="card" style="padding:12px 14px"><b>' + h(hsNgayVn(r.ngay)) + ' · ' + money(r.tien) + ' đ</b>' +
    '<div style="font-size:13px;color:#475467;margin-top:4px;overflow-wrap:anywhere">' + h(r.mo_ta || '') + '</div></div>';
  frame(td, dau + '<input class="tin" id="skcHdTim" type="search" placeholder="Tên công ty, mã số thuế, số hoá đơn" aria-label="Tìm hoá đơn còn nợ" style="min-height:44px;font-size:16px">' +
    '<div id="skcHdDs"></div>', { footer: '<div id="skcHdTong" role="status" style="font-size:14px;padding:0 4px 8px"></div><div id="skcHdPhan"></div><button class="btn" id="skcHdOk" style="min-height:44px">Lập phiếu thu nháp</button>' });
  var o = document.getElementById('skcHdTim'), ds = document.getElementById('skcHdDs'), ok = document.getElementById('skcHdOk');
  var luot = 0, hen = null, rows = [];
  o.value = t.tim;

  function veTong() {
    var x = skcTongHd(+r.tien || 0, t.chon, t.phan);
    document.getElementById('skcHdTong').textContent = x.cau;
    document.getElementById('skcHdPhan').innerHTML = x.hoi ? '<div style="font-size:13px;color:#475467;padding:0 4px 6px">Khách đang trả phần</div><div style="padding-bottom:10px">' +
      kmHangChip([['no', 'Công nợ', x.no], ['ngay', 'Trả ngay', x.ngay]].filter(function (o) { return (+r.tien || 0) <= o[2] + 1; }).map(function (o) {
        return posChipNut('data-skcphan="' + o[0] + '"', o[1] + ' ' + money(o[2]) + ' đ', x.phan === o[0]);
      }).join('')) + '</div>' : '';
    ok.disabled = !x.duoc;
  }
  function ve(kq) {
    var daChon = Object.keys(t.chon).map(function (k) { return t.chon[k]; });
    rows = daChon.concat((kq.rows || []).filter(function (x) { return !t.chon[x.name]; }));
    if (!rows.length) {
      ds.innerHTML = '<div class="emp"><div class="e1">🔍</div><div>' + (t.tim ? 'Không có hoá đơn còn nợ nào khớp chữ đang tìm.' : 'Nội dung không có dấu hiệu của hoá đơn nào. Gõ tên công ty hoặc số hoá đơn để tìm.') + '</div></div>';
      return;
    }
    ds.innerHTML = '<div class="sec">' + (t.tim ? 'Kết quả tìm' : 'Máy tìm thấy') + '</div><div class="card">' + rows.map(function (x, i) {
      var on = !!t.chon[x.name], d = x.dau || [];
      return '<div class="hub" role="checkbox" aria-checked="' + on + '" tabindex="0" data-phim="1" data-skchd="' + i + '" style="min-height:44px;align-items:flex-start;' + (on ? 'background:#f0fdfa' : '') + '">' +
        '<div class="hub-i" aria-hidden="true" style="background:#f5f7fa">' + (on ? '✅' : '⬜') + '</div>' +
        '<div class="hub-t" style="flex:1;min-width:0"><div class="t1" style="white-space:normal;overflow-wrap:anywhere">' + h(x.ten_xhd || x.ten_khach || x.name) + '</div>' +
        '<div class="t2" style="white-space:normal">' + (x.so ? 'Hoá đơn số ' + h(x.so) : 'Chưa có số hoá đơn') + ' · ' + h(hsNgayVn(x.ngay)) + (x.ten_xhd && x.ten_khach && x.ten_khach !== x.ten_xhd ? ' · người đặt ' + h(x.ten_khach) : '') + '</div>' +
        '<div class="t2" style="white-space:normal"><b style="color:#101828">Còn nợ ' + money(+x.no || +x.con) + ' đ</b> ' + (+x.no && +x.tra_ngay ? 'và phần trả ngay ' + money(+x.tra_ngay) + ' đ chưa có phiếu thu ' : '') + (d.indexOf('so') >= 0 ? '<span class="vxtag d">Đúng số hoá đơn</span> ' : '') + (d.indexOf('mst') >= 0 ? '<span class="vxtag d">Đúng mã số thuế</span> ' : '') +
        (d.indexOf('ten') >= 0 ? '<span class="vxtag d">Đúng tên</span> ' : '') + (+x.dung_tien ? '<span class="vxtag d">Đúng số tiền</span>' : '') + '</div></div></div>';
    }).join('') + '</div>' + (+kq.con_nua ? '<div style="font-size:13px;color:#475467;padding:0 4px 10px">Còn ' + kq.con_nua + ' hoá đơn nữa, gõ thêm chữ để thu hẹp.</div>' : '');
  }
  async function tai() {
    var l = ++luot;
    if (!t.kq) ds.innerHTML = '<div class="emp"><div class="e1">⏳</div><div>Đang tìm hoá đơn còn nợ...</div></div>';
    try {
      var kq = await api('vagabond.sao_ke_duyet.hoa_don_cho', { giao_dich: r.name, tim: t.tim });
      if (l !== luot || skcHd !== t) return;
      if (!t.kq) (kq.rows || []).forEach(function (x) { if (+x.chon) t.chon[x.name] = x; });
      t.kq = kq; ve(kq); veTong();
    } catch (e) {
      if (l !== luot || skcHd !== t) return;
      ds.innerHTML = '<div class="card" style="padding:12px 14px;font-size:14px;color:#b3261e">' + h((e && e.message) || 'Chưa đọc được hoá đơn còn nợ.') + '</div>';
    }
  }
  o.oninput = function () { t.tim = o.value; clearTimeout(hen); hen = setTimeout(tai, 300); };
  ds.addEventListener('click', function (e) {
    var el = e.target.closest('[data-skchd]'); if (!el) return;
    var x = rows[+el.getAttribute('data-skchd')]; if (!x) return;
    t.phan = '';
    if (t.chon[x.name]) delete t.chon[x.name]; else t.chon[x.name] = x;
    var giu = rows; ve({ rows: giu, con_nua: (t.kq || {}).con_nua }); veTong();
  });
  document.getElementById('skcHdPhan').addEventListener('click', function (e) {
    var el = e.target.closest('[data-skcphan]'); if (!el) return;
    t.phan = el.getAttribute('data-skcphan'); veTong();
  });
  ok.onclick = async function () {
    var ten = Object.keys(t.chon);
    if (!await hoiCo('Lập phiếu thu nháp', skcTongHd(+r.tien || 0, t.chon, t.phan).cau + '\n\nMáy lập phiếu thu nháp trỏ đúng hoá đơn này, chưa vào sổ. Đính ảnh chuyển khoản khách gửi rồi ghi sổ ở Công nợ phải thu, thẻ Tiền đã về.', 'Lập phiếu thu nháp')) return;
    busy(true);
    try { var kq = await api('vagabond.sao_ke_duyet.lap_thu_hoa_don', { giao_dich: r.name, ds: JSON.stringify(ten), phan: t.phan }); busy(false); toast(kq.loi_nhan, 6000); skcGhiDau(r.name, kq); }
    catch (er) { busy(false); return baoTin((er && er.message) || 'Chưa lập được phiếu thu. Tải lại rồi thử lại.'); }
    skcHd = null;
    back();
  };
  veTong();
  await tai();
}

/* v728: ghi một khoản Chưa rõ nguồn là tiền khách trả trước (cọc). Chọn khách, đính ảnh chuyển khoản
   khách gửi, chọn phiếu thanh toán hợp đồng nếu có, bấm Duyệt và ghi sổ: máy lập phiếu nạp trả trước,
   ghi sổ, gắn sao kê. Ngày giao bánh, hoá đơn trừ vào số dư trả trước như cũ. */
var skcTt = null;

async function scrSaoKeChoTraTruoc() {
  var t = skcTt; if (!t || !t.r) return back();
  var r = t.r, td = 'Tiền khách trả trước';
  if (!t.goi_y) {
    frame(td, '<div class="emp"><div class="e1">⏳</div><div>Đang tìm phiếu thanh toán hợp đồng...</div></div>');
    try { t.goi_y = (await api('vagabond.sao_ke_duyet.goi_y_tra_truoc', { giao_dich: r.name })).rows || []; }
    catch (e) { t.goi_y = []; t.loi_gy = (e && e.message) || 'Chưa đọc được phiếu thanh toán hợp đồng.'; }
    if (skcTt !== t) return;
  }
  var html = '<div class="card" style="padding:12px 14px"><b>' + h(hsNgayVn(r.ngay)) + ' · ' + money(r.tien) + ' đ</b>' +
    '<div style="font-size:13px;color:#475467;margin-top:4px;overflow-wrap:anywhere">' + h(r.mo_ta || '') + '</div></div>';
  html += '<div class="sec">Phiếu thanh toán hợp đồng</div><div class="card">';
  if (t.loi_gy) html += '<div style="padding:12px 14px;font-size:13px;color:#b3261e">' + h(t.loi_gy) + ' Vẫn chọn khách bên dưới được; muốn thử lại thì quay lại rồi bấm lần nữa.</div>';
  else if (!t.goi_y.length) html += '<div style="padding:12px 14px;font-size:13px;color:#475467">Không có phiếu thanh toán hợp đồng nào chờ thu đúng số tiền hoặc mang mã hợp đồng trong nội dung. Chọn khách bên dưới.</div>';
  t.goi_y.forEach(function (p, i) {
    var on = t.phieu === p.name;
    html += '<div class="hub" role="button" tabindex="0" data-phim="1" data-skctp="' + i + '" style="min-height:44px;' + (on ? 'background:#f0fdfa' : '') + '">' +
      '<div class="hub-i" aria-hidden="true" style="background:#f5f7fa">' + (on ? '✅' : '📄') + '</div>' +
      '<div class="hub-t" style="flex:1;min-width:0"><div class="t1" style="white-space:normal">' + h(p.ten_khach) + '</div>' +
      '<div class="t2">' + h(p.so_hop_dong) + ' · còn ' + money(p.con) + ' đ</div>' +
      '<div class="t2">' + (+p.co_ma ? '<span class="vxtag d">Mã hợp đồng</span> ' : '') + (+p.dung_tien ? '<span class="vxtag d">Đúng số tiền</span>' : '<span class="vxtag c">Khác số tiền</span>') + '</div></div></div>';
  });
  html += '</div>';
  html += '<div class="sec">Khách trả trước <span style="color:#b3261e">*</span></div><button class="btn gh" id="skcTtKh" style="min-height:44px;text-align:left">' +
    (t.khach ? '👤 ' + h(t.khach.ten || t.khach.ma) + ' · ' + h(t.khach.ma) + ' (bấm để đổi)' : '🔍 Chọn khách trả trước') + '</button>';
  html += '<div class="sec">Ảnh chuyển khoản khách gửi <span style="color:#b3261e">*</span></div>' +
    '<label class="tin" style="margin:0 0 10px;display:flex;align-items:center;gap:9px;cursor:pointer;min-height:44px">' +
    '<input type="file" accept="image/*" id="skcTtAnh" multiple style="display:none"><span style="font-size:19px">📷</span>' +
    '<span style="font-size:13px;color:#475467">' + (t.anh.length ? 'Đã đính ' + t.anh.length + ' ảnh (bấm để chọn lại)' : 'Đính ảnh') + '</span></label>';
  html += '<div style="font-size:13px;color:#475467;line-height:1.5;padding:8px 10px;background:#f8fafc;border-radius:9px;margin-bottom:10px">' +
    'Máy lập phiếu nạp số dư trả trước cho khách, ghi sổ và gắn dòng sao kê. Không xuất hoá đơn lúc này; ngày giao bánh, hoá đơn trừ vào số dư trả trước.</div>';
  html += '<button class="btn" id="skcTtOk" style="min-height:44px">Duyệt và ghi sổ</button>';
  var k = frame(td, html, {});
  k.addEventListener('click', function (e) {
    var el = e.target.closest('[data-skctp]'); if (!el) return;
    var p = t.goi_y[+el.getAttribute('data-skctp')]; if (!p) return;
    if (t.phieu === p.name) t.phieu = '';
    else { t.phieu = p.name; if (p.khach) t.khach = { ma: p.khach, ten: p.ten_khach }; }
    go(scrSaoKeChoTraTruoc, true);
  });
  document.getElementById('skcTtKh').onclick = function () {
    sheetTimKhach('Chọn khách trả trước', function (x) {
      t.khach = { ma: x.name, ten: x.customer_name || x.name };
      var p = t.goi_y.filter(function (q) { return q.name === t.phieu; })[0];
      if (p && p.khach !== t.khach.ma) t.phieu = '';
      go(scrSaoKeChoTraTruoc, true);
    });
  };
  var oa = document.getElementById('skcTtAnh');
  oa.onchange = function () {
    var cac = Array.prototype.slice.call(oa.files || []);
    if (!cac.length) return;
    t.anh = [];
    var con = cac.length;
    cac.forEach(function (f) {
      var fr = new FileReader();
      fr.onload = function () { t.anh.push({ ten: f.name, noi_dung: String(fr.result || '') }); if (!--con) go(scrSaoKeChoTraTruoc, true); };
      fr.onerror = function () { if (!--con) go(scrSaoKeChoTraTruoc, true); };
      fr.readAsDataURL(f);
    });
  };
  document.getElementById('skcTtOk').onclick = async function () {
    if (!t.khach) return toast('Chọn khách trả trước.');
    if (!t.anh.length) return toast('Đính ảnh chuyển khoản khách gửi.');
    if (!await hoiCo('Duyệt và ghi sổ', 'Ghi khách ' + (t.khach.ten || t.khach.ma) + ' trả trước ' + money(r.tien) + ' đ' +
      (t.phieu ? ', phiếu thanh toán hợp đồng ' + t.phieu : '') + '?\n\nMáy lập phiếu nạp trả trước, ghi sổ và gắn dòng sao kê này.', 'Duyệt và ghi sổ')) return;
    busy(true);
    try {
      var kq = await api('vagabond.sao_ke_duyet.ghi_tra_truoc', { giao_dich: r.name, khach: t.khach.ma, anh: JSON.stringify(t.anh), phieu_hd: t.phieu || '' });
      busy(false); toast(kq.loi_nhan, 6000); skcDaNap[r.name] = kq.ma;
    } catch (er) { busy(false); return baoTin((er && er.message) || 'Chưa ghi sổ được. Tải lại rồi thử lại.'); }
    skcTt = null;
    back();
  };
}

async function skcLapButToan(r) {
  var vao = r.chieu === 'vao';
  var dong = [{ tk: r.tk, ten: r.nhan_ngan_hang, ben: vao ? 'no' : 'co', nhan: (vao ? 'Tiền vào ' : 'Tiền ra ') + r.nhan_ngan_hang, so: r.tien, tu_tinh: 0, can_ben: 0, ben_ten: '' }];
  if (r.nhom === 'noi_bo') {
    /* Chuyển giữa hai tài khoản công ty: chọn luôn tài khoản bên kia, hệ thống tự điền số cho cân. */
    var d;
    try { d = await api('vagabond.but_toan.danh_sach_mau'); }
    catch (e) { return baoTin((e && e.message) || 'Không đọc được danh sách tài khoản ngân hàng.'); }
    var nh = (d.tk_ngan_hang || []).filter(function (x) { return x.tk !== r.tk; });
    if (nh.length) {
      var kia = await hoiChon(vao ? 'Tiền chuyển từ tài khoản nào' : 'Tiền chuyển tới tài khoản nào', 'Tài khoản công ty ở đầu bên kia của lần chuyển này.',
        nh.map(function (x) { return { k: x.tk, nhan: x.ten, mo_ta: x.mo_ta, icon: '🏦' }; }), null);
      if (!kia) return;
      var t = nh.filter(function (x) { return x.tk === kia; })[0] || {};
      dong.push({ tk: kia, ten: t.ten || kia, ben: vao ? 'co' : 'no', nhan: (vao ? 'Tiền ra ' : 'Tiền vào ') + (t.ten || kia), so: 0, tu_tinh: 1, can_ben: 0, ben_ten: '' });
    }
  }
  btMau = r.nhom === 'noi_bo' ? 'chuyen_ngan_hang' : null;
  btNgay = r.ngay;
  btDienGiai = String(r.mo_ta || r.ten_nhom || '').slice(0, 140);
  btDong = dong;
  btTuSaoKe = { name: r.name, tk: r.tk, tien: r.tien, ngay: r.ngay };
  go(scrBtLap);
}

async function scrSaoKeChoGan(r) {
  if (qvChan('SKCHO')) return;
  var td = 'Gắn bút toán có sẵn';
  frame(td, '<div class="emp"><div class="e1">⏳</div><div>Đang tìm bút toán...</div></div>');
  var kq;
  try { kq = await api('vagabond.sao_ke_cho.but_toan_cho', { giao_dich: r.name }); }
  catch (e) { frame(td, '<div class="emp"><div class="e1">⚠️</div><div>' + h((e && e.message) || 'Chưa đọc được bút toán.') + '</div></div>'); return; }
  var rows = kq.rows || [];
  var html = '<div class="card" style="padding:12px 14px"><b>' + h(hsNgayVn(r.ngay)) + ' · ' + money(kq.con) + ' đ</b>' +
    '<div style="font-size:13px;color:#475467;margin-top:4px;overflow-wrap:anywhere">' + h(r.mo_ta || '(không có nội dung)') + '</div>' +
    '<div style="font-size:13px;color:#475467;margin-top:6px">Bút toán đã ghi sổ, cùng tài khoản ' + h(r.nhan_ngan_hang) + ', còn phần chưa gắn sao kê.</div></div><div class="card">';
  if (!rows.length) html += '<div class="emp" style="padding:24px"><div class="e1">📒</div><div>Chưa có bút toán nào đã ghi sổ cho tài khoản này còn chờ gắn sao kê. Quay lại và bấm Lập bút toán cho khoản này.</div></div>';
  rows.forEach(function (x, i) {
    html += '<div class="hub" role="button" tabindex="0" data-phim="1" data-skcbt="' + i + '" style="min-height:44px">' +
      '<div class="hub-i" aria-hidden="true" style="background:#f5f7fa">📒</div>' +
      '<div class="hub-t" style="flex:1;min-width:0"><div class="t1" style="white-space:normal;overflow-wrap:anywhere">' + h(x.dien_giai) + '</div>' +
      '<div class="t2">' + h(x.ma) + ' · ' + h(hsNgayVn(x.ngay)) + '</div>' +
      '<div class="t2"><span class="vxtag ' + (+x.dung_tien ? 'd">Đúng số tiền' : 'c">Khác số tiền') + '</span></div></div>' +
      '<b style="white-space:nowrap;margin-left:auto;padding-left:10px">' + money(x.con) + ' đ</b></div>';
  });
  if (kq.con_nua) html += '<div style="padding:10px 14px;font-size:13px;color:#475467">Còn ' + kq.con_nua + ' bút toán nữa, mở màn Bút toán và lọc Chưa gắn sao kê để xem đủ.</div>';
  html += '</div>';
  var k = frame(td, html, {});
  k.addEventListener('click', async function (e) {
    var el = e.target.closest('[data-skcbt]'); if (!el) return;
    var x = rows[+el.getAttribute('data-skcbt')]; if (!x) return;
    /* Khác số tiền: một bút toán ứng với nhiều dòng sao kê (hoặc ngược lại). Mở bút toán để chọn đủ dòng. */
    if (!+x.dung_tien) return go(function () { return scrButToanXem(x.ma); });
    if (!await hoiCo('Gắn sao kê', 'Gắn dòng sao kê ' + money(kq.con) + ' đ vào bút toán ' + x.ma + '?\n\nChỉ ghi phần đối chiếu ngân hàng, không đổi bút toán. Gắn nhầm thì mở bút toán, bấm Bỏ gắn.', 'Gắn ' + money(kq.con) + ' đ')) return;
    busy(true);
    try {
      var g = await api('vagabond.but_toan_sao_ke.gan', { ma: x.ma, tk: kq.tk, dong: JSON.stringify([{ name: r.name, phan_bo: kq.con }]) });
      busy(false); toast(g.loi_nhan, 5000);
    } catch (er) { busy(false); return baoTin((er && er.message) || 'Chưa gắn được. Tải lại rồi thử lại.'); }
    skcDaGan[r.name] = x.ma;
    back();
  });
}


/* ================= TIM GIAO DICH NGAN HANG DE KHOP TAY =================
   Anh Viet 14/08/2026: "tao chuc nang tim kiem giao dich de khop thu cong
   duoc khong em? Sao em khong de xuat phuong an nua vay?"

   Boi canh: hai ho so APPMEREJM va APPHHKAPC mang ma giao dich tu dot dong
   bo SePay cu, bang Bank Transaction hien tai khong con ban ghi do. Truoc
   day gap vay la chiu, khong co duong nao noi lai. Man nay bay moi giao
   dich ra cho ke toan tu tim theo so tien, theo ngay, theo noi dung.

   Chi GAN MA, khong sinh but toan. Viec ghi so van di duong cu. */
var tgdTim = '', tgdSoTien = 0, tgdNgay = 120, tgdChuaGom = 0, tgdHoSo = '';

async function scrTimGiaoDich(maHoSo, soTien) {
  if (maHoSo !== undefined) { tgdHoSo = maHoSo || ''; tgdSoTien = Math.round(soTien || 0); tgdTim = ''; tgdNgay = 120; tgdChuaGom = 0; }
  if (tgdHoSo) {
    var maApp = tgdHoSo;
    return scrKhopSepay({loai:'app', ma:maApp, chon:async function (gd,tien) {
      if (!await confirmSheet('Khớp tay giao dịch', 'Gán ' + (gd.charAt(0) === '[' ? JSON.parse(gd).length + ' dòng sao kê' : 'giao dịch ' + gd) + ' (' + money(tien) + ' đ) vào ' + maApp + '? Hồ sơ chờ thanh toán chỉ lưu lựa chọn; hồ sơ đã trả đối chiếu với bút toán hiện có.', 'Gán')) return;
      busy(true);
      try {
        var kq = await api('vagabond.doi_chieu_app.gan', {name:maApp, ma_giao_dich:gd});
        busy(false); tgdHoSo = '';
        await hsSauGan(maApp, kq);
        go(function () { return scrHoSoTTView(maApp); }, true);
      } catch (e) { busy(false); baoTin((e && e.message) || 'Chưa gán được giao dịch.'); }
    }}, {so_ngay:120});
  }
  frame('Tìm giao dịch', '<div class="emp"><div class="e1">⏳</div><div>Đang đọc sao kê...</div></div>');
  var d;
  try {
    d = await api(tgdHoSo ? 'vagabond.doi_chieu_app.danh_sach' : 'vagabond.ho_so_tt.tim_giao_dich', {
      ...(tgdHoSo ? { name: tgdHoSo } : {}), tu_khoa: tgdTim, so_ngay: tgdNgay, so_tien: tgdSoTien || '', chi_chua_gom: tgdChuaGom ? 1 : 0
    });
  } catch (e) { frame('Tìm giao dịch', '<div class="emp"><div class="e1">⚠️</div><div>' + h((e && e.message) || 'Không đọc được') + '</div></div>'); return; }
  var rows = d.rows || [];
  if (tgdHoSo) tgdSoTien = Number(d.so_tien_chuyen) || 0;

  var html = '';
  if (tgdHoSo) {
    html += '<div class="card" style="padding:12px 14px;background:#f0fdfa;border:1.5px solid #99f6e4">' +
      '<div style="font-size:12px;color:#0f766e;font-weight:800">ĐANG KHỚP CHO HỒ SƠ</div>' +
      '<div style="font-size:15px;font-weight:700;margin-top:3px">' + h(tgdHoSo) + '</div>' +
      '<div style="font-size:12.5px;color:#0f766e;margin-top:2px">Bấm vào một giao dịch bên dưới để gán mã vào hồ sơ này.</div></div>';
  }

  html += '<div class="card" style="padding:12px 14px">' +
    '<input class="tin" id="tgdQ" placeholder="Tìm theo nội dung chuyển khoản hoặc mã giao dịch" value="' + h(tgdTim) + '" style="margin:0">' +
    (tgdHoSo ? '<div class="vxl">Khoản phải chuyển của hồ sơ</div><b>' + money(tgdSoTien) + ' đ</b>' :
      '<div class="vxl">Lọc đúng số tiền (để 0 là bỏ lọc)</div>' +
      '<input class="tin" id="tgdT" data-oloc="1" type="tel" data-oso="tien" inputmode="numeric" style="margin:0;text-align:right" value="' + (tgdSoTien ? money(tgdSoTien) : '') + '" placeholder="0">') + '</div>';

  html += locGonThe([{ ten: 'Khoảng ngày', ngay: 1, html: kmHangChip(
    [[30, '30 ngày'], [120, '4 tháng'], [365, '1 năm'], [1200, 'Tất cả']].map(function (x) {
      return posChipNut('data-tgdn="' + x[0] + '"', x[1], tgdNgay === x[0]);
    }).join('')) }], { nut: posChipNut('data-tgdg="1"', '🚫 Ẩn giao dịch đã gom', !!tgdChuaGom), boHien: !tgdHoSo && !!tgdSoTien });

  html += '<div class="sec">' + d.tong + ' giao dịch khớp bộ lọc</div><div class="card">';
  if (!rows.length) html += '<div class="emp" style="padding:24px"><div class="e1">🏦</div><div>Không có giao dịch nào khớp. ' + (tgdHoSo ? 'Nới bộ lọc ngày; nếu chuyển tách lần hoặc có phí, kế toán dùng Đối chiếu ngân hàng.' : 'Nới bộ lọc ngày hoặc bỏ lọc số tiền.') + '</div></div>';
  rows.forEach(function (r) {
    html += '<div class="hub" data-tgd="' + h(r.ten_ban_ghi || r.ma) + '" data-tgdt="' + Math.round(r.tien) + '">' +
      '<div class="hub-i" style="background:' + (r.thu > 0 ? '#f0fdf4' : '#fef2f2') + '">' + (r.thu > 0 ? '⬇️' : '⬆️') + '</div>' +
      '<div class="hub-t"><div class="t1" style="font-size:14px">' + h(r.noi_dung || '(không có nội dung)') + '</div>' +
      '<div class="t2">' + hsNgayVn(String(r.ngay).slice(0, 10)) + ' · ' + h(r.ma) + '</div><div class="t2">' + h(r.tai_khoan || '') + (r.tham_chieu ? ' · ' + h(r.tham_chieu) : '') + '</div>' +
      (r.da_gom ? '<div class="t2"><span class="vxtag c">' + h(r.ly_do || 'đã nằm trong một hồ sơ') + '</span></div>' : '') +
      '</div><b style="white-space:nowrap;color:' + (r.thu > 0 ? '#15803d' : '#b3261e') + '">' + money(r.tien) + ' đ</b></div>';
  });
  if (d.con_nua) html += '<div style="padding:10px 14px;font-size:12.5px;color:#6b7280">Còn ' + d.con_nua + ' giao dịch nữa, lọc bớt để thấy hết.</div>';
  html += '</div>';

  var b = frame('Tìm giao dịch', html, {});
  var q = document.getElementById('tgdQ');
  if (q) q.onchange = function () { tgdTim = q.value.trim(); go(function () { return scrTimGiaoDich(); }, true); };
  var t = document.getElementById('tgdT');
  if (t) t.onchange = function () { tgdSoTien = Number(String(t.value).replace(/[^0-9]/g, '')) || 0; go(function () { return scrTimGiaoDich(); }, true); };
  Array.prototype.forEach.call(document.querySelectorAll('[data-tgdn]'), function (el) {
    el.onclick = function () { tgdNgay = +el.getAttribute('data-tgdn'); go(function () { return scrTimGiaoDich(); }, true); };
  });
  Array.prototype.forEach.call(document.querySelectorAll('[data-tgdg]'), function (el) {
    el.onclick = function () { tgdChuaGom = tgdChuaGom ? 0 : 1; go(function () { return scrTimGiaoDich(); }, true); };
  });
  b.addEventListener('click', async function (e) {
    var r = e.target.closest('[data-tgd]'); if (!r) return;
    if (!tgdHoSo) return baoTin('Vào hồ sơ cần khớp rồi bấm nút Khớp tay giao dịch, màn này sẽ biết gán vào đâu.');
    var ma = r.getAttribute('data-tgd');
    var dong = rows.find(function (x) { return (x.ten_ban_ghi || x.ma) === ma; });
    if (dong && dong.ly_do) return baoTin(dong.ly_do);
    var tien = +r.getAttribute('data-tgdt') || 0;
    if (!await hoiCo('Khớp tay giao dịch',
      'Gán giao dịch ' + ma + ' (' + money(tien) + ' đ) vào hồ sơ ' + tgdHoSo + '?\n\n' +
      'Hồ sơ chờ thanh toán: lưu giao dịch đã chọn, sau đó đính UNC và ghi nhận. Hồ sơ đã thanh toán: đối chiếu với bộ bút toán hiện có.', 'Gán')) return;
    busy(true);
    try { var kq = await api('vagabond.doi_chieu_app.gan', { name: tgdHoSo, ma_giao_dich: ma }); busy(false); }
    catch (er) { busy(false); return baoTin((er && er.message) || 'Gán lỗi'); }
    var hs = tgdHoSo; tgdHoSo = '';
    await hsSauGan(hs, kq);
    go(function () { return scrHoSoTTView(hs); }, true);
  });
}


/* ================= CANH BAO PHUONG THUC THANH TOAN =================
   Anh Viet 14/08/2026: "em co bien phap gi canh bao voi cac hoa don chon
   sai phuong thuc thanh toan chua?"

   Truoc day loi nay chi lo ra luc doi soat COD cuoi ngay - tuc la sau khi
   shipper da di roi. Don Oshima 1.480.000 hom 13/08 dung kieu do: hoa don
   chua chon phuong thuc nen may mac dinh coi la thu tien mat, van don mang
   COD, shipper di doi tien cua khach da hen chuyen khoan.

   Man nay soat truoc, ba loai loi xep theo muc nguy hiem. */
var cbNgay = 7, cbLoai = null;

async function scrCanhBaoTT() {
  frame('Cảnh báo thanh toán', '<div class="emp"><div class="e1">⏳</div><div>Đang soát hoá đơn...</div></div>');
  var conMan = vgbManNay(scrCanhBaoTT);
  var d;
  try { d = await api('vagabond.van_don.canh_bao_thanh_toan', { so_ngay: cbNgay }); }
  catch (e) { if (!conMan()) return; frame('Cảnh báo thanh toán', '<div class="emp"><div class="e1">⚠️</div><div>' + h((e && e.message) || 'Không tải được') + '</div></div>'); return; }
  if (!conMan()) return;
  var rows = d.rows || [], dem = d.dem || {};

  var MAU = {
    chua_chon: ['#fef2f2', '#fecaca', '#b91c1c', '❗', 'Chưa chọn phương thức'],
    lech_cod: ['#fffbeb', '#fde68a', '#92400e', '⚠️', 'Vận đơn treo COD nhầm'],
    no_khong_khach: ['#f5f3ff', '#ddd6fe', '#5b21b6', '👤', 'Công nợ không có khách']
  };

  var html = '<div class="card" style="padding:14px;background:' + (rows.length ? '#fef2f2;border:1.5px solid #fecaca' : '#f0fdf4;border:1.5px solid #bbf7d0') + '">' +
    '<div style="font-size:11.5px;font-weight:800;color:' + (rows.length ? '#b91c1c' : '#166534') + '">SOÁT ' + d.so_hoa_don_soat + ' HOÁ ĐƠN ' + cbNgay + ' NGÀY GẦN NHẤT</div>' +
    '<div style="display:flex;justify-content:space-between;align-items:baseline;margin-top:6px">' +
    '<span style="font-size:14px;color:#374151">' + (rows.length ? 'Cần xem lại' : 'Không có hoá đơn nào sai') + '</span>' +
    '<b style="font-size:22px;color:' + (rows.length ? '#b91c1c' : '#166534') + '">' + d.tong + '</b></div></div>';

  html += locGonThe([{ ten: 'Khoảng ngày', ngay: 1, html: kmHangChip(
    [[7, '7 ngày'], [30, '30 ngày'], [90, '3 tháng']].map(function (x) {
      return posChipNut('data-cbn="' + x[0] + '"', x[1], cbNgay === x[0]);
    }).join('')) },
    { ten: 'Loại lỗi', tap: cbLoai || '', html: kmHangChip(
    [['', '📚 Tất cả', d.tong]].concat(Object.keys(MAU).map(function (k) {
      return [k, MAU[k][3] + ' ' + MAU[k][4], dem[k] || 0];
    })).map(function (x) {
      return posChipNut('data-cbl="' + x[0] + '"', x[1] + ' · ' + (x[2] || 0), (cbLoai || '') === x[0]);
    }).join('')) }]);

  var loc = rows.filter(function (r) { return locKhop(cbLoai, r.loi); });
  html += '<div class="sec">Bấm để mở hoá đơn</div><div class="card">';
  if (!loc.length) html += '<div class="emp" style="padding:24px"><div class="e1">✅</div><div>Không có hoá đơn nào khớp bộ lọc. Sales đang chọn phương thức đúng.</div></div>';
  loc.forEach(function (r) {
    var m = MAU[r.loi] || ['#f9fafb', '#eee', '#374151', '•', ''];
    html += '<div class="hub" data-cbhd="' + h(r.hoa_don) + '">' +
      '<div class="hub-i" style="background:' + m[0] + '">' + m[3] + '</div>' +
      '<div class="hub-t"><div class="t1">' + h(r.khach || '(chưa có khách)') + '</div>' +
      '<div class="t2">' + h(r.hoa_don) + ' · ' + hsNgayVn(String(r.ngay).slice(0, 10)) + (r.nguon ? ' · ' + h(r.nguon) : '') + '</div>' +
      '<div class="t2" style="color:' + m[2] + '">' + h(r.nhac) + '</div></div>' +
      '<b style="white-space:nowrap">' + money(r.tong) + ' đ</b></div>';
  });
  html += '</div>';

  html += '<div style="font-size:12px;color:#98a2b3;padding:12px 4px;line-height:1.6">' +
    'Sửa phương thức trên hoá đơn xong thì vào Đối soát COD bấm lại, số COD sẽ tự tính lại theo phương thức mới.' +
    (d.bo_qua_nhap_lieu ? '<br><br>Đã bỏ qua ' + d.bo_qua_nhap_lieu + ' tờ nhập từ đợt chuyển dữ liệu Fabi. Những tờ đó không có phương thức vì bên Fabi không có trường này, không phải Sales chọn thiếu.' : '') +
    '</div>';

  if (!conMan()) return;
  var b = frame('Cảnh báo thanh toán', html, {});
  Array.prototype.forEach.call(document.querySelectorAll('[data-cbn]'), function (el) {
    el.onclick = function () { cbNgay = +el.getAttribute('data-cbn'); go(scrCanhBaoTT, true); };
  });
  Array.prototype.forEach.call(document.querySelectorAll('[data-cbl]'), function (el) {
    el.onclick = function () { cbLoai = el.getAttribute('data-cbl') || null; go(scrCanhBaoTT, true); };
  });
  b.addEventListener('click', function (e) {
    var r = e.target.closest('[data-cbhd]'); if (!r) return;
    go(function () { return scrDsView(r.getAttribute('data-cbhd'), true); });
  });
}


/* ---------- Khop tay giao dich cho phieu de nghi thanh toan ----------
   Anh Viet 14/08/2026: "lo dau may doi chieu khong duoc". May doi chieu
   theo NOI DUNG chuyen khoan, ma ke toan ben khach si hay go noi dung
   theo he thong cua ho chu khong theo ma minh dat. Day la duong lui. */
/* Ma lan khop tay dang cho may chu xac nhan, theo tung phieu.
   Codex #437 vong 11: loi gui di ma mat phan hoi thi man van con, bam Khop
   lan nua phai GUI LAI DUNG MA cu de may chu nhan ra la mot lan. Chi xoa
   khi may chu tra loi thanh cong. */
var CN_LAN_CHO = {};

async function cnKhopTay(d) {
  /* Codex #437 vong 10: mot lan mo hop khop tay mot ma lan. Gui lai (mat
     phan hoi, bam lai) cung ma thi may chu khong ghi hai lan. */
  /* Codex #437 vong 12: GIU CHO ma lan ngay dong dau, truoc moi await. Hai lan
     cham cung luc (ca hai dang cho doc sao ke) vi the dung chung mot ma, may
     chu da khoa phieu se coi lan sau la da_lam_roi. Chi xoa khi thanh cong. */
  var maLan = CN_LAN_CHO[d.name] ||
    (CN_LAN_CHO[d.name] = Date.now().toString(36) + Math.random().toString(36).slice(2, 8));
  var con = d.con_thieu || d.tong_tien;
  /* v577 (ca Loan Anh 05/10/2026, DNTT-26-10-00004): KHONG loc dung so tien
     nua. Kiet Tac chuyen 9.550.000 d cho phieu 8.450.000 d nen giao dich that
     khong hien, nguoi bam buoc phai chon "Khong thay giao dich". Nay dua MOI
     giao dich con tien chua noi, khoan dung so xep dau.
     Codex #444 F2: may chu tra toi da 300 dong moi nhat; TIM thi gui chu len
     may chu de tim tren TOAN BO, khong loc tren danh sach da cat. */
  var tuKhoa = '', rows, ds, chon;
  for (;;) {
    var ts = { so_ngay: 120, so_tien: Math.round(con), chua_noi: 1 };
    if (tuKhoa) ts.tu_khoa = tuKhoa;
    try { ds = await api('vagabond.cong_no.tim_giao_dich_thu', ts); }
    catch (e) { return baoTin((e && e.message) || 'Không đọc được sao kê'); }
    rows = ds.rows || [];
    var lc = [{ k: '@tim', nhan: tuKhoa ? 'Tìm lại (đang tìm "' + tuKhoa + '")' : 'Tìm trong mọi giao dịch chưa nối',
      mo_ta: 'Gõ tên khách, nội dung chuyển khoản, mã giao dịch hoặc số tiền; máy tìm trên toàn bộ 4 tháng.', icon: '🔎' }];
    lc.unshift({k:'@bo', nhan:'Chọn nhiều giao dịch hoặc thu một phần',
      mo_ta:'Dùng một phần sao kê cho phiếu này; phần còn lại dùng cho phiếu khác.', icon:'🏦'});
    rows.forEach(function (r) {
      var tien = r.con != null ? r.con : r.tien;
      lc.push({
        k: r.ma,
        nhan: money(tien) + ' đ · ' + hsNgayVn(String(r.ngay).slice(0, 10)) + (r.dung_so ? ' · đúng số tiền' : ''),
        mo_ta: (r.noi_dung || '(không có nội dung)').slice(0, 140),
        icon: r.dung_so ? '✅' : '⬇️'
      });
    });
    lc.push({ k: '@go_tay', nhan: 'Không thấy giao dịch nào khớp',
      mo_ta: d.ke_toan ? 'Kế toán: tự gõ số tiền đã nhận, đính uỷ nhiệm chi khách gửi, máy ghi sổ phiếu thu ngay.'
        : 'Chỉ kế toán làm được. Bấm để xem cần làm gì.', icon: '✏️' });

    chon = await hoiChon('Khớp tay phiếu ' + d.ma_phieu,
      (tuKhoa ? 'Kết quả tìm "' + h(tuKhoa) + '": ' + (ds.tong || rows.length) + ' giao dịch. '
        : 'Giao dịch tiền về chưa nối trong 4 tháng, khoản đúng ' + money(con) + ' đ xếp đầu. ') +
      (ds.con_nua ? 'Đang hiện ' + rows.length + ' khoản mới nhất, còn ' + ds.con_nua + ' khoản: bấm Tìm để tìm hết. '
        : 'Khách chuyển gộp nhiều phiếu thì số tiền khác: gõ tên khách hoặc số tiền để tìm.'),
      lc, null);
    if (!chon) return;
    if (chon !== '@tim') break;
    var q = await hoiChu('Tìm giao dịch', 'Tên khách, nội dung chuyển khoản, mã giao dịch hoặc số tiền.', tuKhoa, { goi_y: 'Kiet Tac' });
    if (q === null) return;
    tuKhoa = String(q || '').trim();
  }

  if (chon === '@bo') return cnKhopBo(d, maLan);

  var soTien = con, maGd = '', unc = null, lonHon = 0;
  if (chon === '@go_tay') {
    /* v577: loi nay ghi so phieu thu NGAY, ma phieu thu ngan hang phai co UNC
       va chi ke toan ghi so. Nguoi khac bam vao thi chi duong, khong goi may chu. */
    if (!d.ke_toan) {
      return baoTin('Khớp tay không gắn giao dịch ngân hàng là ghi sổ phiếu thu ngay, nên chỉ kế toán làm được và phải đính uỷ nhiệm chi khách gửi.\n\n' +
        'Mở lại Khớp tay, gõ tên khách hoặc số tiền vào ô tìm: khách hay chuyển gộp nhiều phiếu nên số tiền có thể khác số phiếu. ' +
        'Giao dịch lớn hơn phiếu vì khách trả gộp cho hoá đơn khác thì huỷ phiếu này, gom lại đủ hoá đơn rồi khớp. Vẫn không thấy thì báo kế toán.', 'Khớp tay');
    }
    soTien = await hoiSo('Khớp tay', 'Số tiền thực nhận cho phiếu này.', String(Math.round(con)));
    if (!soTien) return;
    unc = await cnHoiUnc(d, soTien);
    if (!unc) return;
  } else {
    maGd = chon;
    var g = rows.filter(function (x) { return x.ma === chon; })[0] || {};
    var tienGd = Math.round(g.con != null ? g.con : (g.tien || con));
    /* Gui so khong vuot phieu; giao dich lon hon thi may chu noi ro phai lam gi. */
    soTien = Math.min(tienGd, Math.round(con));
    lonHon = tienGd > con + 1 ? tienGd : 0;
  }
  var gc = await hoiChu('Khớp tay', 'Ghi chú vì sao phải khớp tay (để sau này còn truy).', '', { nhieu_dong: 1, goi_y: 'Khách chuyển từ tài khoản công ty, nội dung không mang mã phiếu' });
  if (gc === null) return;

  if (!await hoiCo('Xác nhận khớp tay',
    'Phiếu ' + d.ma_phieu + '\nGhi nhận đã thu ' + money(soTien) + ' đ' +
    (maGd ? '\nGắn với giao dịch ' + maGd : '\nKhông gắn giao dịch nào, kèm ' + unc.length + ' tệp uỷ nhiệm chi') +
    (lonHon ? '\nGiao dịch ' + money(lonHon) + ' đ lớn hơn số phiếu còn phải thu, máy sẽ kiểm phần dư.' : '') +
    /* Codex #444 vong 5: gan giao dich thi chi lap phieu thu NHAP; thu bao
       cho toi khi ke toan ghi so, dung noi la da gui. */
    (maGd
      ? '\n\nMáy lập phiếu thu nháp, chuyển hoá đơn sang tab Tiền đã về. Sổ cái vẫn ghi khách nợ và thư báo nhận tiền CHƯA gửi cho tới khi kế toán đính UNC và ghi sổ.'
      : '\n\nPhiếu thu ghi sổ ngay theo số này. Nếu đủ, máy gửi thư báo nhận tiền cho khách.'), 'Khớp')) return;
  busy(true);
  try {
    var ts = { name: d.name, so_tien: soTien, ma_giao_dich: maGd, ghi_chu: gc || '', ma_lan: maLan };
    if (unc) ts.unc = JSON.stringify(unc);
    var kq = await api('vagabond.cong_no.khop_tay', ts);
    delete CN_LAN_CHO[d.name];
    busy(false);
    /* v571: co lap phieu thu hay co loi thi bao bang hop, khong toast troi
       mat: day la cau noi khach con o Dang no hay khong. */
    if (kq.pe || (kq.loi && kq.loi.length)) await baoTin(kq.loi_nhan);
    else toast(kq.loi_nhan, 5500);
  } catch (e) { busy(false); return baoTin((e && e.message) || 'Khớp tay lỗi'); }
  go(function () { return scrCnPhieu(d.name); }, true);
}

/* v577: hop dinh uy nhiem chi cho lan ke toan khop tay KHONG gan giao dich.
   Dung chung bo tai tep cua man Cong no (43-tep-dinh-kem.js). Tra list duong
   dan tep da tai len, hoac null neu thoi. */
function cnHoiUnc(d, soTien) {
  return new Promise(function (xong) {
    var id = 'cnkunc';
    var o = { nhan: '📎 Chọn ảnh chuyển khoản khách gửi', goi_y: 'Ảnh chụp màn hình chuyển khoản hoặc tệp PDF uỷ nhiệm chi khách gửi.', style: 'margin-top:0' };
    tdkNap(id, []);
    var than = '<div style="font-size:13.5px;color:#374151;line-height:1.6;margin-bottom:10px">' +
      'Phiếu <b>' + h(d.ma_phieu) + '</b> · ' + money(soTien) + ' đ<br>' +
      '<span style="color:#667085">Không gắn giao dịch ngân hàng nên máy ghi sổ phiếu thu ngay. Phiếu thu tiền về ngân hàng phải có uỷ nhiệm chi khách gửi.</span></div>' +
      tdkKhoi(id, o);
    var k = hopKhung('Uỷ nhiệm chi khách gửi', than,
      '<button class="btn gh" data-cnkx style="flex:1;margin:0;min-height:44px">Thôi</button>' +
      '<button class="btn" data-cnkok style="flex:2;margin:0;min-height:44px">Tiếp</button>');
    tdkNoi(k.box, id, o);
    var tra = function (v) { k.dong(); xong(v); };
    k.box.onclick = function (e) {
      if (e.target.closest('.x') || e.target.closest('[data-cnkx]')) return tra(null);
      if (!e.target.closest('[data-cnkok]')) return;
      var ds = (tdkDs(id) || []).filter(Boolean);
      if (!ds.length) return baoTin('Chọn ảnh chuyển khoản khách gửi trước rồi bấm Tiếp.');
      tra(ds);
    };
    k.ov.onclick = function (e) { if (e.target === k.ov) tra(null); };
  });
}


/* ================= BANG GIA MUA NGUYEN VAT LIEU =================
   Anh Viet 14/08/2026 hoi nen dat cho khai gia o dau, em tra loi khong nen
   de trong Danh muc san pham. Goc cua su co lap xuong khong phai sai gia
   ma la SAI DON VI: mon do don vi kho la Gram, nguoi nhap nghi theo Tui,
   go 135.185 vao o don gia moi gram, thanh 365 trieu tien lap xuong.

   Nen man nay bat khai ba thu: don vi mua, quy doi ra don vi kho, va gia
   moi don vi mua. May tu chia. Uyen khong bao gio go so per gram nua. */
var bgTim = '', bgChip = null, bgNhom = null;

async function scrBangGia() {
  frame('Bảng giá mua', '<div class="emp"><div class="e1">⏳</div><div>Đang đọc bảng giá...</div></div>');
  var kq;
  var ts = {};
  if (bgTim) ts.tu_khoa = bgTim;
  if (bgChip) ts.chip = bgChip;
  if (bgNhom) ts.nhom = bgNhom;
  try { kq = await api('vagabond.bang_gia.danh_sach', ts); }
  catch (e) { frame('Bảng giá mua', '<div class="emp"><div class="e1">⚠️</div><div>' + h((e && e.message) || 'Không tải được') + '</div></div>'); return; }
  var rows = kq.rows || [], dem = kq.dem || {};

  var html = '<div class="card" style="padding:12px 14px"><input class="tin" id="bgQ" placeholder="Tìm theo tên mặt hàng" value="' + h(bgTim) + '" style="margin:0"></div>';

  var CHIP = [
    ['', '📚 Tất cả', kq.tat_ca],
    ['chua_gia', '⭕ Chưa có giá', dem.chua_gia],
    ['co_gia', '✅ Đã có giá', dem.co_gia],
    ['lech_dvt', '⚠️ Thiếu quy đổi', dem.lech_dvt]
  ];
  html += locGonThe([{ ten: 'Trạng thái', tap: bgChip || '', html: kmHangChip(CHIP.map(function (x) {
    return posChipNut('data-bgc="' + x[0] + '"', x[1] + ' · ' + (x[2] || 0), (bgChip || '') === x[0]);
  }).join('')) }]);

  if (kq.sua_duoc) {
    html += '<div style="display:flex;gap:8px;margin-bottom:10px">' +
      '<button class="btn gh" id="bgMau" style="flex:1;margin:0">📊 Tải mẫu Excel</button>' +
      '<button class="btn" id="bgNhap" style="flex:1;margin:0">📥 Nhập từ Excel</button></div>';
  }

  if (dem.lech_dvt) {
    html += '<div class="card" style="padding:12px 14px;background:#fffbeb;border:1.5px solid #fde68a">' +
      '<div style="font-size:13px;line-height:1.65;color:#92400e">' + dem.lech_dvt +
      ' mặt hàng khai giá theo đơn vị mua khác đơn vị kho mà chưa điền quy đổi. ' +
      'Những món này máy chưa tính được giá mỗi đơn vị kho, nên giá vốn vẫn chưa đúng.</div></div>';
  }

  html += '<div class="sec">Bấm vào một dòng để khai giá</div><div class="card">';
  if (!rows.length) html += '<div class="emp" style="padding:24px"><div class="e1">💰</div><div>Không có mặt hàng nào khớp bộ lọc.</div></div>';
  rows.forEach(function (r) {
    html += '<div class="hub" data-bg="' + h(r.ma) + '">' +
      '<div class="hub-i" style="background:' + (r.canh_bao ? '#fffbeb' : (r.gia_mua ? '#f0fdf4' : '#f9fafb')) + '">' +
      (r.canh_bao ? '⚠️' : (r.gia_mua ? '✅' : '⭕')) + '</div>' +
      '<div class="hub-t"><div class="t1">' + h(r.ten) + '</div>' +
      '<div class="t2">' + h(r.ma) + ' · kho tính bằng ' + h(r.dvt_kho) + '</div>' +
      (r.gia_mua
        ? '<div class="t2">' + money(r.gia_mua) + ' đ mỗi ' + h(r.dvt_mua) +
          (r.gia_kho && r.dvt_mua !== r.dvt_kho ? ' · ' + money(Math.round(r.gia_kho)) + ' đ mỗi ' + h(r.dvt_kho) : '') + '</div>'
        : '<div class="t2" style="color:#98a2b3">Chưa khai giá</div>') +
      /* #825 v884: giá chưa có trong bảng giá mua mà đơn mua đọc, máy đang lấy giá đơn mua gần nhất. */
      (r.gia_mua && r.nguon === 'Giá mua lần cuối' ? '<div class="t2" style="color:#92400e">Chưa có trong bảng giá, đang lấy giá mua lần cuối. Bấm để khai.</div>' : '') +
      (r.canh_bao ? '<div class="t2" style="color:#b45309">' + h(r.canh_bao) + '</div>' : '') +
      '</div></div>';
  });
  if (kq.con_nua) html += '<div style="padding:10px 14px;font-size:12.5px;color:#6b7280">Còn ' + kq.con_nua + ' mặt hàng nữa, gõ vào ô tìm để lọc bớt.</div>';
  html += '</div>';

  var b = frame('Bảng giá mua', html, {});
  var q = document.getElementById('bgQ');
  if (q) q.onchange = function () { bgTim = q.value.trim(); go(scrBangGia, true); };
  Array.prototype.forEach.call(document.querySelectorAll('[data-bgc]'), function (el) {
    el.onclick = function () { bgChip = el.getAttribute('data-bgc') || null; go(scrBangGia, true); };
  });
  b.addEventListener('click', function (e) {
    var r = e.target.closest('[data-bg]'); if (!r) return;
    var ma = r.getAttribute('data-bg');
    var d = rows.filter(function (x) { return x.ma === ma; })[0];
    if (d && kq.sua_duoc) bgKhaiGia(d);
  });
  var nm = document.getElementById('bgMau');
  if (nm) nm.onclick = async function () {
    busy(true);
    try { var fl = await api('vagabond.bang_gia.mau_excel', {}); busy(false); bcTaiVe(fl.ten_file, fl.b64, fl.kieu); toast('Đã tải ' + fl.ten_file, 4000); }
    catch (e) { busy(false); baoTin((e && e.message) || 'Tải mẫu lỗi'); }
  };
  var nn = document.getElementById('bgNhap');
  if (nn) nn.onclick = function () { bgNhapExcel(); };
}


async function bgKhaiGia(d) {
  var dvt = await hoiChu('Khai giá ' + d.ten,
    'Đơn vị MUA - thứ ghi trên hoá đơn nhà cung cấp. Kho đang tính bằng <b>' + h(d.dvt_kho) + '</b>.',
    d.dvt_mua || d.dvt_kho, { bat_buoc: 1, goi_y: 'Túi' });
  if (!dvt) return;

  var hs = 1;
  if (dvt !== d.dvt_kho) {
    hs = await hoiSo('Khai giá ' + d.ten,
      'Một <b>' + h(dvt) + '</b> bằng bao nhiêu <b>' + h(d.dvt_kho) + '</b>? Ví dụ một túi 400gr thì điền 400.',
      d.he_so ? String(d.he_so) : '');
    if (!hs) return;
  }

  var gia = await hoiSo('Khai giá ' + d.ten,
    'Giá mỗi <b>' + h(dvt) + '</b>, chưa gồm thuế GTGT.',
    d.gia_mua ? String(Math.round(d.gia_mua)) : '');
  if (!gia) return;

  var moiKho = Math.round(gia / (hs || 1));
  if (!await hoiCo('Xác nhận giá',
    d.ten + '\n\n' + money(gia) + ' đ mỗi ' + dvt +
    (dvt !== d.dvt_kho ? '\n1 ' + dvt + ' = ' + hs + ' ' + d.dvt_kho + '\n\nTức ' + money(moiKho) + ' đ mỗi ' + d.dvt_kho : '') +
    '\n\nGiá này sẽ tự điền vào đơn đặt hàng và dùng để tính giá vốn.', 'Lưu giá')) return;

  busy(true);
  try { var kq = await api('vagabond.bang_gia.dat_gia', { ma_mon: d.ma, gia: gia, dvt_mua: dvt, he_so: hs }); busy(false); toast(kq.loi_nhan, 5000); }
  catch (e) { busy(false); return baoTin((e && e.message) || 'Lưu giá lỗi'); }
  go(scrBangGia, true);
}


async function bgNhapExcel() {
  var inp = document.createElement('input');
  inp.type = 'file';
  inp.accept = '.xlsx';
  inp.onchange = async function () {
    var f = inp.files && inp.files[0];
    if (!f) return;
    var b64 = await new Promise(function (ok) {
      var fr = new FileReader();
      fr.onload = function () { ok(String(fr.result).split(',')[1] || ''); };
      fr.readAsDataURL(f);
    });
    busy(true);
    var thu;
    try { thu = await api('vagabond.bang_gia.nhap_excel', { b64: b64, that_su: 0 }); busy(false); }
    catch (e) { busy(false); return baoTin((e && e.message) || 'Đọc tệp lỗi'); }

    var mo = 'Tệp có ' + thu.so_ok + ' dòng khai được' +
      (thu.bo_qua ? ', ' + thu.bo_qua + ' dòng bỏ trống giá nên bỏ qua' : '') +
      (thu.so_loi ? ', ' + thu.so_loi + ' dòng lỗi' : '') + '.';
    if ((thu.mau || []).length) {
      mo += '\n\nVài dòng đầu:\n' + thu.mau.slice(0, 5).map(function (x) {
        return x.ma + ' · ' + money(x.gia) + ' đ mỗi ' + x.dvt_mua +
          (x.dvt_mua !== x.dvt_kho ? ' = ' + money(Math.round(x.gia_kho)) + ' đ mỗi ' + x.dvt_kho : '');
      }).join('\n');
    }
    if (thu.so_loi) mo += '\n\nDòng lỗi:\n' + (thu.loi || []).slice(0, 6).join('\n');
    if (!thu.so_ok) return baoTin(mo + '\n\nKhông có dòng nào khai được.');
    if (!await hoiCo('Nhập bảng giá', mo + '\n\nNhập ' + thu.so_ok + ' dòng này vào hệ?', 'Nhập')) return;

    busy(true);
    try { var kq = await api('vagabond.bang_gia.nhap_excel', { b64: b64, that_su: 1 }); busy(false); toast(kq.loi_nhan, 6000);
      if (kq.so_loi) baoTin((kq.loi || []).join('\n'), 'Dòng không nhập được'); }
    catch (e) { busy(false); return baoTin((e && e.message) || 'Nhập lỗi'); }
    go(scrBangGia, true);
  };
  inp.click();
}



/* ================= NOP QUY TIEN MAT =================
   Nua sau cua luong dong tien: cua hang truong gom cac ca DA CHOT, dem
   tien theo menh gia, ky tay tren man; ke toan hoac giam doc dem lai va
   ky nhan. Ky nhan xong phieu khoa cung. Luat o vagabond/nop_quy.py.

   Nut "Ky nhan tien" chi hien voi vai ke toan/giam doc (may chu bao qua
   o duoc_ky_nhan), va may chu con chan lai lan nua luc goi that. */
var nqLoc = '', nqNgay = 30, nqTim = '';
var nqXem = null;
var NQ_MENH_GIA = [500000, 200000, 100000, 50000, 20000, 10000, 5000, 2000, 1000];
/* Ma phieu dang mo tren man Sua cua giam doc. Bien rieng chu khong dung
   chung `nqXem`: mo man Sua roi bam Thoi thi phai quay ve dung phieu do. */
var nqSuaMa = '';
var NQ_MAU_TT = {
  'Nháp': ['#f2f4f7', '#6b7280'],
  'Chờ ký nhận': ['#fef3c7', '#92400e'],
  'Đã nộp quỹ': ['#dcfce7', '#166534'],
  'Đã huỷ': ['#f2f4f7', '#98a2b3']
};

function nqChipTt(tt) {
  var m = NQ_MAU_TT[tt] || ['#f2f4f7', '#374151'];
  return '<span style="background:' + m[0] + ';color:' + m[1] + ';border-radius:999px;padding:1px 9px;font-size:11.5px;font-weight:700;white-space:nowrap">' + h(tt) + '</span>';
}

function nqTuNgay() {
  if (!nqNgay) return null;
  var d = new Date(); d.setDate(d.getDate() - nqNgay);
  return d.toISOString().slice(0, 10);
}

/* ---- Ky tay tren man hinh: canvas nho, tra ve anh data URL ---- */
function nqKyTay(tuaDe) {
  return new Promise(function (xong) {
    var than = '<div style="font-size:12.5px;color:#6b7280;margin-bottom:8px">Ký bằng ngón tay hoặc chuột vào khung dưới.</div>' +
      '<canvas id="nqCv" width="560" height="200" style="width:100%;height:150px;border:1.5px dashed #98a2b3;border-radius:10px;background:#fff;touch-action:none"></canvas>';
    var k = hopKhung(tuaDe || 'Ký tên', than,
      '<button class="btn gh" data-nqx style="flex:1;margin:0">Thôi</button>' +
      '<button class="btn gh" data-nqxoa style="flex:1;margin:0">Ký lại</button>' +
      '<button class="btn" data-nqok style="flex:2;margin:0">Xong, lưu chữ ký</button>');
    var cv = document.getElementById('nqCv'), cx = cv.getContext('2d');
    /* v1329: khung vẽ đúng tỉ lệ khung nhìn (trước đây 560 x 200 cố định nên chữ ký bị kéo dẹt), nét cong mềm. */
    var kr = cv.getBoundingClientRect();
    if (kr.width > 0) { cv.width = Math.round(kr.width * 2.5); cv.height = Math.round(kr.height * 2.5); }
    cx.lineWidth = Math.max(3, cv.height / 58); cx.lineCap = cx.lineJoin = 'round'; cx.strokeStyle = '#101828';
    var truoc = null, giua = null;
    var dang = false, coNet = false;
    function toa(e) {
      var r = cv.getBoundingClientRect();
      return [(e.clientX - r.left) * cv.width / r.width, (e.clientY - r.top) * cv.height / r.height];
    }
    cv.onpointerdown = function (e) { dang = true; coNet = true; truoc = giua = toa(e); cx.beginPath(); cx.moveTo(truoc[0], truoc[1]); cx.lineTo(truoc[0] + 0.1, truoc[1]); cx.stroke(); cv.setPointerCapture(e.pointerId); };
    cv.onpointermove = function (e) {
      if (!dang) return;
      var t = toa(e), g = [(truoc[0] + t[0]) / 2, (truoc[1] + t[1]) / 2];
      cx.beginPath(); cx.moveTo(giua[0], giua[1]); cx.quadraticCurveTo(truoc[0], truoc[1], g[0], g[1]); cx.stroke();
      truoc = t; giua = g;
    };
    cv.onpointerup = cv.onpointercancel = function () { dang = false; };
    k.box.onclick = function (e) {
      if (e.target.closest('.x') || e.target.closest('[data-nqx]')) { k.dong(); return xong(null); }
      if (e.target.closest('[data-nqxoa]')) { cx.clearRect(0, 0, cv.width, cv.height); coNet = false; return; }
      if (e.target.closest('[data-nqok]')) {
        if (!coNet) return toast('Chưa có nét ký nào.', 3000);
        var anh = cv.toDataURL('image/png');
        k.dong(); return xong(anh);
      }
    };
  });
}

/* ---- Danh sach phieu nop quy ---- */
async function scrNopQuy() {
  BNT_TOI = 0;
  if (qvChan('NQ')) return;
  var suaNq = ['System Manager', 'Sales User', 'Sales Manager', 'Accounts User', 'Accounts Manager'].some(hasRole);
  frame('Nộp quỹ tiền mặt', '<div class="emp"><div class="e1">⏳</div><div>Đang đọc phiếu nộp quỹ...</div></div>');
  var kq;
  try {
    kq = await api('vagabond.nop_quy.danh_sach', {
      trang_thai: nqLoc, tu_ngay: nqTuNgay(), den_ngay: nqNgay ? today() : null, tim: nqTim
    });
  } catch (e) {
    frame('Nộp quỹ tiền mặt', '<div class="emp"><div class="e1">🔒</div><div>' + h((e && e.message) || 'Không mở được') + '</div></div>');
    return;
  }
  var ds = kq.ds || [], dem = kq.dem || {};
  var html = locGonThe([{ ten: 'Trạng thái', tap: nqLoc, html: '<div style="display:flex;flex-wrap:wrap;gap:8px">' +
    [['', 'Tất cả'], ['Nháp', 'Nháp'], ['Chờ ký nhận', 'Chờ ký nhận'], ['Đã nộp quỹ', 'Đã nộp quỹ'], ['Đã huỷ', 'Đã huỷ']].map(function (c) {
      var on = nqLoc === c[0];
      var so = dem[c[0]] !== undefined ? dem[c[0]] : 0;
      return '<button class="chip' + (on ? ' on' : '') + '" data-nqloc="' + h(c[0]) + '" style="font-family:inherit">' + h(c[1]) + ' · ' + so + '</button>';
    }).join('') + '</div>' },
    { ten: 'Khoảng ngày', ngay: 1, html: mkChipNgay([[7, '7 ngày'], [30, '30 ngày'], [90, '3 tháng'], [0, 'Tất cả']], nqNgay, 'data-nqngay') }]);
  html += '<div style="display:flex;gap:9px;margin:2px 0 6px">' +
    (suaNq ? '<button class="btn" id="nqTao" style="flex:2;margin:0">＋ Lập phiếu nộp quỹ</button>' : '') +
    '<button class="btn gh" id="nqXls" style="flex:1;margin:0">⬇ Tải Excel</button></div>';
  if (!ds.length) {
    html += '<div class="card"><div class="emp" style="padding:26px"><div class="e1">🫙</div><div>Không có phiếu nào ở nhóm này.</div></div></div>';
  } else {
    html += '<div class="lst">' + ds.map(function (d) {
      return '<div class="shi" data-nq="' + h(d.name) + '" style="display:flex;gap:10px;align-items:flex-start;padding:12px 14px;border-bottom:1px solid #f2f4f7;cursor:pointer">' +
        '<div style="flex:1;min-width:0">' +
        '<b style="font-size:14.5px">' + h(d.name) + '</b> ' + nqChipTt(d.trang_thai) +
        '<div style="font-size:12px;color:#98a2b3;margin-top:3px">' + h(d.ngay) + ' · ' + d.so_ca + ' ca · giao: ' + h(d.nguoi_giao) +
        (d.nguoi_nhan ? ' · nhận: ' + h(d.nguoi_nhan) : '') + '</div>' +
        (Math.abs(d.lech) >= 1 ? '<div style="font-size:12px;color:#b3261e;font-weight:700;margin-top:2px">Lệch ' + (d.lech > 0 ? '+' : '') + money(d.lech) + ' đ</div>' : '') +
        '</div>' +
        '<b style="white-space:nowrap">' + money(d.tong_thuc_nhan) + ' đ</b></div>';
    }).join('') + '</div>';
  }
  var b = frame('Nộp quỹ tiền mặt', html);
  b.onclick = function (e) {
    var t = e.target.closest('[data-nqngay]');
    if (t) { nqNgay = parseInt(t.getAttribute('data-nqngay'), 10); return go(scrNopQuy, true); }
    t = e.target.closest('[data-nqloc]');
    if (t) { nqLoc = t.getAttribute('data-nqloc'); return go(scrNopQuy, true); }
    t = e.target.closest('[data-nq]');
    if (t) { nqXem = t.getAttribute('data-nq'); return go(scrNopQuyXem, true); }
  };
  if (document.getElementById('nqTao')) document.getElementById('nqTao').onclick = function () { go(scrNopQuyTao); };
  /* Xuat DUNG bo loc dang xem - tep khac man hinh la co ngay hai ben cai
     nhau ve mot con so. */
  document.getElementById('nqXls').onclick = async function () {
    busy(true);
    try {
      var fl = await api('vagabond.nop_quy.xuat_excel', {
        trang_thai: nqLoc, tu_ngay: nqTuNgay(), den_ngay: nqNgay ? today() : null, tim: nqTim, so_dong: 500
      });
      busy(false);
      bcTaiVe(fl.ten_file, fl.b64);
      toast('Đã tải ' + fl.ten_file + ' · ' + fl.so_dong + ' phiếu', 4000);
    } catch (e) { busy(false); toast((e && e.message) || 'Không xuất được Excel', 5000); }
  };
}

/* ---- Lap phieu: chon ca, bang ke menh gia, ky ben giao ---- */
async function scrNopQuyTao() {
  frame('Lập phiếu nộp quỹ', '<div class="emp"><div class="e1">⏳</div></div>');
  var kq;
  try { kq = await api('vagabond.nop_quy.ca_cho_nop', {}); }
  catch (e) { frame('Lập phiếu nộp quỹ', '<div class="emp"><div class="e1">⚠️</div><div>' + h((e && e.message) || '') + '</div></div>'); return; }
  var dsCa = kq.ds || [];
  var html = '';
  if (!dsCa.length) {
    html += '<div class="card"><div class="emp" style="padding:26px"><div class="e1">🫙</div>' +
      '<div>Chưa có ca nào Đã chốt đang chờ nộp.<br>Chốt ca ở màn Tính tiền của từng quầy trước.</div></div></div>';
    var b0 = frame('Lập phiếu nộp quỹ', html);
    return;
  }
  html += '<div class="sec">Chọn ca bàn giao</div><div class="card" style="padding:6px 14px">' +
    dsCa.map(function (c, i) {
      return '<label style="display:flex;gap:10px;align-items:center;padding:9px 0' + (i ? ';border-top:1px solid #f2f4f7' : '') + ';cursor:pointer">' +
        '<input type="checkbox" class="nqCa" data-ca="' + h(c.name) + '" data-tien="' + c.tien_mat_dem + '" checked>' +
        '<div style="flex:1;min-width:0"><b style="font-size:13.5px">' + h(c.name) + '</b>' +
        '<div style="font-size:12px;color:#98a2b3">' + h(c.quay) + ' · ' + h(c.ngay) +
        (Math.abs(c.tong_lech) >= 1 ? ' · <span style="color:#b3261e">ca lệch ' + money(c.tong_lech) + '</span>' : '') + '</div></div>' +
        '<b style="white-space:nowrap">' + money(c.tien_mat_dem) + ' đ</b></label>';
    }).join('') + '</div>';
  html += '<div class="card" style="padding:12px 14px;display:flex;flex-direction:row;align-items:center;gap:10px">' +
    '<div style="flex:1;font-size:13.5px;font-weight:600">Tiền lẻ để lại quầy cho ca sau</div>' +
    '<input class="tin" id="nqGiuLai" data-oso="tien" inputmode="numeric" placeholder="0" style="width:140px;text-align:right;margin:0"></div>';
  html += '<div class="sec">Bảng kê mệnh giá thực nộp</div><div class="card" style="padding:6px 14px">' +
    NQ_MENH_GIA.map(function (mg, i) {
      return '<div style="display:flex;align-items:center;gap:10px;padding:6px 0' + (i ? ';border-top:1px solid #f2f4f7' : '') + '">' +
        '<div style="width:90px;text-align:right;font-weight:700">' + money(mg) + '</div>' +
        '<div style="color:#98a2b3;font-size:12px">đ ×</div>' +
        '<input class="tin nqTo" data-mg="' + mg + '" data-oso="tien" inputmode="numeric" placeholder="0" style="width:90px;text-align:right;margin:0">' +
        '<div style="flex:1;text-align:right;font-size:13px" id="nqTt' + mg + '">0 đ</div></div>';
    }).join('') +
    '<div style="display:flex;justify-content:space-between;padding:10px 0;border-top:2px solid #101828;font-size:15px">' +
    '<b>Tổng thực nộp</b><b id="nqTong">0 đ</b></div>' +
    '<div style="display:flex;justify-content:space-between;padding:2px 0;color:#5a6070;font-size:13px">' +
    '<span>Kỳ vọng (tiền các ca trừ tiền để lại)</span><span id="nqKyVong">0 đ</span></div>' +
    '<div style="display:flex;justify-content:space-between;padding:2px 0 8px;font-size:13px;font-weight:700">' +
    '<span>Lệch</span><span id="nqLech">0 đ</span></div></div>';
  html += '<button class="btn" id="nqLap" style="width:100%">Ký bên giao và lập phiếu</button>';
  var b = frame('Lập phiếu nộp quỹ', html);

  function tinh() {
    var tienCa = 0;
    b.querySelectorAll('.nqCa').forEach(function (o) { if (o.checked) tienCa += Number(o.getAttribute('data-tien')) || 0; });
    var giu = Number((document.getElementById('nqGiuLai').value || '').replace(/[^0-9]/g, '')) || 0;
    var tong = 0;
    b.querySelectorAll('.nqTo').forEach(function (o) {
      var mg = Number(o.getAttribute('data-mg')), so = Number(o.value.replace(/[^0-9]/g, '')) || 0;
      var tt = mg * so; tong += tt;
      var oTt = document.getElementById('nqTt' + mg);
      if (oTt) oTt.textContent = money(tt) + ' đ';
    });
    var kyVong = Math.max(0, tienCa - giu), lech = tong - kyVong;
    document.getElementById('nqTong').textContent = money(tong) + ' đ';
    document.getElementById('nqKyVong').textContent = money(kyVong) + ' đ';
    var oL = document.getElementById('nqLech');
    oL.textContent = (lech > 0 ? '+' : '') + money(lech) + ' đ';
    oL.style.color = Math.abs(lech) >= 1 ? '#b3261e' : '#0f766e';
  }
  b.querySelectorAll('.nqTo, .nqCa').forEach(function (o) { o.oninput = o.onchange = tinh; });
  document.getElementById('nqGiuLai').oninput = function () {
    this.value = this.value.replace(/[^0-9]/g, ''); tinh();
  };
  tinh();

  document.getElementById('nqLap').onclick = async function () {
    var chon = [];
    b.querySelectorAll('.nqCa').forEach(function (o) { if (o.checked) chon.push(o.getAttribute('data-ca')); });
    if (!chon.length) return toast('Chưa chọn ca nào.', 3500);
    var bangKe = {};
    b.querySelectorAll('.nqTo').forEach(function (o) {
      var so = Number(o.value.replace(/[^0-9]/g, '')) || 0;
      if (so > 0) bangKe[o.getAttribute('data-mg')] = so;
    });
    if (!Object.keys(bangKe).length) return toast('Bảng kê mệnh giá đang trống.', 3500);
    var giu = Number((document.getElementById('nqGiuLai').value || '').replace(/[^0-9]/g, '')) || 0;
    var thamSo = { ds_ca: JSON.stringify(chon), bang_ke: JSON.stringify(bangKe), tien_le_giu_lai: giu };
    busy(true);
    var k;
    try { k = await api('vagabond.nop_quy.tao', thamSo); }
    catch (e) { busy(false); return baoTin((e && e.message) || 'Không lập được phiếu', 'Lập phiếu'); }
    busy(false);
    if (k.can_ly_do) {
      var lyDo = await hoiChu('Lệch bàn giao', (k.nhac || '') + '\nGõ lý do:', '', { nhieu_dong: 1 });
      if (lyDo === null || !String(lyDo).trim()) return toast('Chưa lập: lệch thì phải có lý do.', 5000);
      thamSo.ly_do_lech = lyDo;
      busy(true);
      try { k = await api('vagabond.nop_quy.tao', thamSo); }
      catch (e2) { busy(false); return baoTin((e2 && e2.message) || 'Không lập được phiếu', 'Lập phiếu'); }
      busy(false);
    }
    /* Phieu da lap (Nhap). Ky ben giao ngay tai cho cho tron mot buoc. */
    var anh = await nqKyTay('Bên giao ký tên · ' + k.ma);
    if (anh) {
      busy(true);
      try { await api('vagabond.nop_quy.ky_giao', { ma: k.ma, chu_ky: anh }); busy(false); toast('Đã lập và ký ' + k.ma, 4000); }
      catch (e3) { busy(false); baoTin((e3 && e3.message) || 'Phiếu đã lập nhưng chưa ký được', 'Ký bên giao'); }
    } else {
      toast('Đã lập ' + k.ma + ' (Nháp, chưa ký bên giao)', 4500);
    }
    nqXem = k.ma;
    go(scrNopQuyXem, true);
  };
}

/* ---- Chi tiet phieu: bang ke, hai chu ky, Ky nhan tien, Tai PDF ---- */
async function scrNopQuyXem() {
  if (BNT_TOI ? qvChan('BNTM') : qvChan('NQ')) return;
  var suaBnt = ['System Manager', 'Sales User', 'Sales Manager', 'Accounts User', 'Accounts Manager'].some(hasRole);
  frame('Phiếu nộp quỹ', '<div class="emp"><div class="e1">⏳</div></div>');
  var d;
  try { d = BNT_TOI ? await api('vagabond.nop_quy.chi_tiet_bntm', { ma: nqXem }) : await api('vagabond.nop_quy.chi_tiet', { ma: nqXem }); }
  catch (e) { frame('Phiếu nộp quỹ', '<div class="emp"><div class="e1">⚠️</div><div>' + h((e && e.message) || '') + '</div></div>'); return; }
  /* Ky doanh thu cua phieu: phieu theo NGAY thi ghi khoang ngay, phieu
     theo CA thi giu nguyen bang ca nhu cu. Bay bang ca RONG tren mot phieu
     theo ngay la nguoi doc tuong phieu hong. */
  var ky = d.tu_ngay ? (d.tu_ngay === d.den_ngay ? 'ngày ' + d.tu_ngay
    : d.tu_ngay + ' → ' + d.den_ngay + ' · ' + d.so_ngay + ' ngày') : '';
  var html = '<div class="card" style="padding:13px 14px">' +
    '<b style="font-size:15.5px">' + h(d.ma) + '</b> ' + nqChipTt(d.trang_thai) +
    '<div style="font-size:12.5px;color:#6b7280;margin-top:4px">Lập ngày ' + h(d.ngay) +
    ' · Bên giao: <b>' + h(d.ten_nguoi_giao) + '</b>' +
    (d.ten_nguoi_nhan ? ' · Bên nhận: <b>' + h(d.ten_nguoi_nhan) + '</b>' : '') + '</div>' +
    (d.ten_diem_ban ? '<div style="font-size:12.5px;color:#6b7280;margin-top:2px">' +
      h(d.ten_diem_ban) + (ky ? ' · doanh thu ' + h(ky) : '') + '</div>' : '') +
    (d.noi_dung ? '<div style="font-size:12.5px;color:#6b7280;margin-top:2px">' + h(d.noi_dung) +
      (d.noi_giao_nhan ? ' · tại ' + h(d.noi_giao_nhan) : '') + '</div>' : '') +
    '</div>';
  if ((d.ca || []).length) {
    html += '<div class="sec">Các ca bàn giao</div><div class="card" style="padding:6px 14px">' +
      d.ca.map(function (c, i) {
        return '<div style="display:flex;justify-content:space-between;gap:10px;padding:8px 0' + (i ? ';border-top:1px solid #f2f4f7' : '') + '">' +
          '<div>' + h(c.ca) + ' <span style="color:#98a2b3;font-size:12px">' + h(c.quay) + ' · ' + h(c.ngay) + '</span></div>' +
          '<b>' + money(c.tien_mat_dem) + ' đ</b></div>';
      }).join('') + '</div>';
  }
  html += '<div class="sec">Bảng kê mệnh giá</div><div class="card" style="padding:6px 14px">' +
    (d.menh_gia || []).map(function (m, i) {
      return '<div style="display:flex;justify-content:space-between;padding:6px 0' + (i ? ';border-top:1px solid #f2f4f7' : '') + ';font-size:13.5px">' +
        '<span>' + money(m.menh_gia) + ' đ × ' + m.so_to + ' tờ</span><b>' + money(m.thanh_tien) + ' đ</b></div>';
    }).join('') +
    '<div style="display:flex;justify-content:space-between;padding:9px 0;border-top:2px solid #101828;font-size:15px"><b>Thực nhận</b><b>' + money(d.tong_thuc_nhan) + ' đ</b></div>' +
    '<div style="display:flex;justify-content:space-between;padding:2px 0;font-size:13px;color:#5a6070"><span>Kỳ vọng</span><span>' + money(d.tien_ky_vong) + ' đ</span></div>' +
    '<div style="display:flex;justify-content:space-between;padding:2px 0 8px;font-size:13px;font-weight:700;color:' + (Math.abs(d.lech) >= 1 ? '#b3261e' : '#0f766e') + '">' +
    '<span>Lệch</span><span>' + (d.lech > 0 ? '+' : '') + money(d.lech) + ' đ</span></div>' +
    (d.ly_do_lech ? '<div style="font-size:12.5px;color:#8a5b00;background:#fff6e5;border-radius:8px;padding:8px 10px;margin-bottom:8px">Lý do lệch: ' + h(d.ly_do_lech) + '</div>' : '') +
    '</div>';
  if (d.anh_minh_chung) {
    html += '<div class="sec">Ảnh minh chứng giao nhận tiền</div><div class="card" style="padding:12px 14px">' +
      '<img class="vfanh" alt="Ảnh minh chứng" src="' + h(d.anh_minh_chung) + '"></div>';
  }
  html += '<div class="sec">Chữ ký</div><div class="card" style="padding:12px 14px"><div style="display:flex;gap:12px">' +
    ['giao', 'nhan'].map(function (ben) {
      var anh = ben === 'giao' ? d.chu_ky_ben_giao : d.chu_ky_ben_nhan;
      var ten = ben === 'giao' ? d.ten_nguoi_giao : (d.ten_nguoi_nhan || '(chưa ký)');
      return '<div style="flex:1;text-align:center"><div style="font-size:11.5px;color:#98a2b3;font-weight:700">' + (ben === 'giao' ? 'BÊN GIAO' : 'BÊN NHẬN') + '</div>' +
        (anh ? '<img src="' + anh + '" style="height:64px;max-width:100%;object-fit:contain">' : '<div style="height:64px;display:flex;align-items:center;justify-content:center;color:#c3c8d4">✍️</div>') +
        '<div style="font-size:12.5px;font-weight:600">' + h(ten) + '</div></div>';
    }).join('') + '</div></div>';
  /* Phieu da huy: noi thang ai huy, luc nao, vi sao. Phieu van con nam do
     va van doc duoc - huy chu khong xoa - nen phai co cho de doc cai ly do,
     khong thi nguoi mo ra chi thay mot phieu cu ma khong hieu chuyen gi. */
  if (d.trang_thai === 'Đã huỷ') {
    html = '<div class="card" style="padding:12px 14px;background:#f9fafb;border:1px solid #e4e7ec">' +
      '<b style="font-size:13.5px;color:#475467">Phiếu này đã huỷ</b>' +
      '<div style="font-size:12.5px;color:#667085;margin-top:4px">' +
      h(d.ten_nguoi_huy || d.huy_boi || '') + (d.huy_luc ? ' · ' + h(String(d.huy_luc).slice(0, 16)) : '') + '</div>' +
      (d.ly_do_huy ? '<div style="font-size:13px;color:#344054;margin-top:6px">Lý do: ' + h(d.ly_do_huy) + '</div>' : '') +
      '<div style="font-size:12px;color:#98a2b3;margin-top:6px">Phiếu vẫn giữ nguyên trong hệ để tra cứu, ' +
      'nhưng không còn giữ chỗ khoảng ngày của điểm bán nữa.</div></div>' + html;
  }
  var nut = '';
  if (suaBnt && d.trang_thai === 'Nháp') {
    nut += '<button class="btn" id="nqKyGiao" style="width:100%">Ký bên giao</button>';
  }
  /* Nut Ky nhan tien: chi ve ra khi may chu bao nguoi nay du vai. May chu
     con chan lai lan nua trong nop_quy.ky_nhan - an nut chi la lich su. */
  if (d.trang_thai === 'Chờ ký nhận' && d.duoc_ky_nhan) {
    nut += '<button class="btn" id="nqKyNhan" style="width:100%">🖊 Ký nhận tiền (kế toán / giám đốc)</button>';
  }
  /* Nut Sua va Huy cua cap giam doc. May chu quyet co ve hay khong
     (`duoc_sua_huy`), va chan lai lan nua trong `nop_quy.sua` / `nop_quy.huy`
     - an nut chi la lich su. */
  if (d.duoc_sua_huy && d.trang_thai !== 'Đã huỷ') {
    nut += '<div style="display:flex;gap:9px;margin:9px 0 0">' +
      '<button class="btn gh" id="nqSua" style="flex:1;margin:0">✏️ Sửa phiếu</button>' +
      '<button class="btn gh" id="nqHuy" style="flex:1;margin:0;color:#b3261e">🚫 Huỷ phiếu</button></div>' +
      '<div style="font-size:11.5px;color:#98a2b3;margin:5px 2px 0">Hai nút này dành cho cấp giám đốc. ' +
      'Huỷ là huỷ mềm, phiếu vẫn nằm nguyên trong hệ, chỉ thôi giữ chỗ khoảng ngày.</div>';
  }
  nut += '<button class="btn gh" id="nqPdf" style="width:100%">📄 Tải biên bản PDF</button>';
  html += nut;
  var b = frame('Biên nhận nộp tiền mặt', html);
  var oGiao = document.getElementById('nqKyGiao');
  if (oGiao) oGiao.onclick = async function () {
    var anh = await nqKyTay('Bên giao ký tên · ' + d.ma);
    if (!anh) return;
    busy(true);
    try { await api('vagabond.nop_quy.ky_giao', { ma: d.ma, chu_ky: anh }); busy(false); toast('Đã ký bên giao', 3000); go(scrNopQuyXem, true); }
    catch (e) { busy(false); baoTin((e && e.message) || 'Không ký được', 'Ký bên giao'); }
  };
  var oNhan = document.getElementById('nqKyNhan');
  if (oNhan) oNhan.onclick = async function () {
    var dongY = await hoiCo('Ký nhận tiền', 'Đã đếm lại và nhận đủ ' + money(d.tong_thuc_nhan) + ' đ tiền mặt của phiếu ' + d.ma + '?\nKý nhận xong phiếu khoá cứng, không sửa được nữa.', 'Đã đếm đủ, ký');
    if (!dongY) return;
    var anh = await nqKyTay('Bên nhận ký tên · ' + d.ma);
    if (!anh) return;
    busy(true);
    try { await api('vagabond.nop_quy.ky_nhan', { ma: d.ma, chu_ky: anh }); busy(false); toast('Đã ký nhận, phiếu vào quỹ ✓', 4000); go(scrNopQuyXem, true); }
    catch (e) { busy(false); baoTin((e && e.message) || 'Không ký được', 'Ký nhận tiền'); }
  };
  var oSua = document.getElementById('nqSua');
  if (oSua) oSua.onclick = function () { nqSuaMa = d.ma; go(scrNopQuySua); };
  var oHuy = document.getElementById('nqHuy');
  if (oHuy) oHuy.onclick = async function () {
    var dongY = await hoiCo('Huỷ phiếu ' + d.ma,
      'Phiếu sẽ chuyển sang Đã huỷ và thôi giữ chỗ khoảng ngày của điểm bán, ' +
      'nên lập lại phiếu đúng cho chính ngày đó được ngay.\n\n' +
      'Phiếu KHÔNG bị xoá: vẫn tra cứu được, vẫn mang tên người huỷ và lý do.',
      'Tiếp, ghi lý do', true);
    if (!dongY) return;
    var ld = await hoiChu('Lý do huỷ phiếu ' + d.ma,
      'Ghi rõ vì sao bỏ phiếu này. Đây là dấu vết duy nhất còn lại để sau này hiểu chuyện.',
      '', { nhieu_dong: true, bat_buoc: true, goi_y: 'Ví dụ: phiếu lập thử, trùng ngày với biên nhận thật' });
    if (!ld) return;
    busy(true);
    try {
      var k = await api('vagabond.nop_quy.huy', { ma: d.ma, ly_do: ld });
      busy(false);
      toast('Đã huỷ ' + d.ma + (k.so_ca_nha ? ', nhả ' + k.so_ca_nha + ' ca' : ''), 4000);
      go(scrNopQuyXem, true);
    } catch (e) { busy(false); baoTin((e && e.message) || 'Không huỷ được', 'Huỷ phiếu'); }
  };
  document.getElementById('nqPdf').onclick = async function () {
    busy(true);
    try {
      var fl = BNT_TOI ? await api('vagabond.nop_quy.xuat_pdf_bntm', { ma: d.ma }) : await api('vagabond.nop_quy.xuat_pdf', { ma: d.ma });
      busy(false);
      bcTaiVe(fl.ten_file, fl.b64, fl.kieu || 'application/pdf');
      toast('Đã tải ' + fl.ten_file, 3500);
    } catch (e) { busy(false); baoTin((e && e.message) || 'Không xuất được PDF', 'Tải PDF'); }
  };
}


/* ---- Man SUA phieu nop quy, danh cho cap giam doc ----------------------

   Anh Viet 04/09/2026: "luon co nut sua/huy (chu khong xoa) danh cho cap
   giam doc cho moi loai phieu".

   Sua la DAP CHU KY, khong phai chinh len. To bien ban co hai chu ky la de
   hai ben xac nhan CUNG MOT con so; sua con so ma giu nguyen chu ky cu thi
   chu ky do dang xac nhan mot thu khong con ton tai. Luat that nam o may
   chu trong `nop_quy.sua`, man nay chi noi truoc cho nguoi ta biet. */
async function scrNopQuySua() {
  frame('Sửa phiếu nộp quỹ', '<div class="emp"><div class="e1">⏳</div></div>');
  var d;
  try { d = await api('vagabond.nop_quy.xem_de_sua', { ma: nqSuaMa }); }
  catch (e) { frame('Sửa phiếu nộp quỹ', '<div class="emp"><div class="e1">⚠️</div><div>' + h((e && e.message) || '') + '</div></div>'); return; }
  if (!d.duoc_sua_huy) {
    frame('Sửa phiếu nộp quỹ', '<div class="emp"><div class="e1">🔒</div><div>Chỉ cấp giám đốc mới sửa được phiếu.</div></div>');
    return;
  }
  var theoNgay = d.nguon_ky_vong === 'Doanh thu tiền mặt theo ngày';
  var soTo = {};
  (d.menh_gia || []).forEach(function (m) { soTo[m.menh_gia] = m.so_to; });

  var canh = d.trang_thai === 'Đã nộp quỹ'
    ? 'Phiếu đang ở <b>Đã nộp quỹ</b>. Sửa xong phiếu rơi về <b>Chờ ký nhận</b>, chữ ký bên nhận bị xoá và bên nhận phải ký lại.'
    : (d.trang_thai === 'Chờ ký nhận'
      ? 'Phiếu đang ở <b>Chờ ký nhận</b>. Nếu sửa vào <b>số tiền</b> hoặc <b>khoảng ngày</b> thì phiếu rơi về <b>Nháp</b> và bên giao phải ký lại.'
      : 'Phiếu đang ở <b>Nháp</b>, chưa ai ký nên sửa thoải mái.');

  var html = '<div class="card" style="padding:12px 14px">' +
    '<b style="font-size:15px">' + h(d.ma) + '</b> ' + nqChipTt(d.trang_thai) +
    '<div style="font-size:12.5px;color:#6b7280;margin-top:4px">' + h(d.ten_diem_ban || '') + '</div></div>';
  html += '<div class="card" style="padding:11px 13px;background:#fffaeb;border:1px solid #fedf89;font-size:12.5px;color:#93370d;line-height:1.6">' + canh + '</div>';

  if (theoNgay) {
    html += '<div class="vf"><div class="vfh"><span class="ic">📅</span><b>Khoảng ngày doanh thu</b></div>' +
      /* Hai lua chon thi bay ra thanh hai chip, khong xo danh sach. AGENTS.md
         muc 2b, va ca kiem thu_nguyen_tac_man_hinh.py giu cho no khong troi. */
      '<div class="vxl">Phạm vi</div>' +
      '<div style="display:flex;gap:8px;margin-bottom:4px">' +
      ['Một ngày', 'Khoảng ngày'].map(function (x) {
        return '<button class="chip' + (d.pham_vi === x ? ' on' : '') + '" data-nqspv="' + h(x) +
          '" style="font-family:inherit">' + h(x) + '</button>';
      }).join('') + '</div>' +
      '<div class="vxl">Từ ngày</div><input class="vfi" type="date" id="nqsTu" value="' + h(d.tu_ngay) + '">' +
      '<div id="nqsKhoiDen"' + (d.pham_vi === 'Khoảng ngày' ? '' : ' style="display:none"') + '>' +
      '<div class="vxl">Đến ngày</div><input class="vfi" type="date" id="nqsDen" value="' + h(d.den_ngay) + '"></div>' +
      '<div class="vfm">Đổi ngày thì máy đọc lại doanh thu tiền mặt của khoảng ngày mới làm kỳ vọng, ' +
      'và chặn nếu đụng phiếu khác của cùng điểm bán.</div></div>';
  } else {
    html += '<div class="card" style="padding:11px 13px;font-size:12.5px;color:#667085">' +
      'Phiếu này lấy kỳ vọng từ các ca đã chốt nên khoảng ngày do chính các ca quyết định, không sửa tay được. ' +
      'Muốn đổi ngày thì huỷ phiếu rồi gom lại ca khác.</div>';
  }

  html += '<div class="vf"><div class="vfh"><span class="ic">🧾</span><b>Bảng kê mệnh giá</b></div>' +
    NQ_MENH_GIA.map(function (mg, i) {
      return '<div style="display:flex;align-items:center;gap:10px;padding:6px 0' + (i ? ';border-top:1px solid #f2f4f7' : '') + '">' +
        '<div style="width:88px;text-align:right;font-weight:700">' + money(mg) + '</div>' +
        '<div style="color:#98a2b3;font-size:12px">đ ×</div>' +
        '<input class="tin nqsTo" data-mg="' + mg + '" data-oso="tien" inputmode="numeric" placeholder="0" value="' +
        (soTo[mg] ? soTo[mg] : '') + '" style="width:82px;text-align:right;margin:0">' +
        '<div style="flex:1;text-align:right;font-size:13px" id="nqsTt' + mg + '">' +
        money((soTo[mg] || 0) * mg) + ' đ</div></div>';
    }).join('') +
    '<div style="display:flex;justify-content:space-between;padding:10px 0;border-top:2px solid #101828;font-size:15px">' +
    '<b>Tổng thực nhận</b><b id="nqsTong">' + money(d.tong_thuc_nhan) + ' đ</b></div></div>';

  html += '<div class="vf"><div class="vfh"><span class="ic">📝</span><b>Nội dung và ghi chú</b></div>' +
    '<div class="vxl">Nội dung nộp tiền</div><input class="vfi" id="nqsNd" value="' + h(d.noi_dung || '') + '">' +
    '<div class="vxl">Nơi giao nhận</div><input class="vfi" id="nqsNoi" value="' + h(d.noi_giao_nhan || '') + '">' +
    '<div class="vxl">Lý do lệch</div><input class="vfi" id="nqsLdl" value="' + h(d.ly_do_lech || '') + '" placeholder="Bắt buộc khi lệch từ ngưỡng trở lên">' +
    '<div class="vxl">Ghi chú</div><input class="vfi" id="nqsGc" value="' + h(d.ghi_chu || '') + '"></div>';

  html += '<div class="vf"><div class="vfh"><span class="ic">✍️</span><b>Lý do sửa</b>' +
    '<span style="margin-left:7px;background:#fef2f2;border:1px solid #fecaca;color:#b3261e;' +
    'border-radius:20px;padding:1px 8px;font-size:11px;font-weight:700">bắt buộc</span></div>' +
    '<textarea class="tin" id="nqsLd" rows="3" style="margin:0" ' +
    'placeholder="Ví dụ: đếm lại thiếu một tờ 500.000, sửa bảng kê"></textarea>' +
    '<div class="vfm">Câu này đi vào nhật ký của phiếu. Sau này mở ra đọc, nó là thứ duy nhất còn lại ' +
    'để hiểu vì sao con số đổi.</div></div>';

  html += '<div style="display:flex;gap:9px">' +
    '<button class="btn gh" id="nqsThoi" style="flex:1;margin:0">Thôi</button>' +
    '<button class="btn" id="nqsLuu" style="flex:2;margin:0">Lưu sửa</button></div>';

  var b = frame('Sửa phiếu ' + d.ma, html);

  /* Chip pham vi: giu lua chon trong mot bien chu khong doc nguoc tu DOM,
     de doan gui di khong phu thuoc vao nut nao dang sang. */
  var nqsPv = d.pham_vi || 'Một ngày';
  b.querySelectorAll('[data-nqspv]').forEach(function (o) {
    o.onclick = function () {
      nqsPv = o.getAttribute('data-nqspv');
      b.querySelectorAll('[data-nqspv]').forEach(function (x) {
        x.classList.toggle('on', x.getAttribute('data-nqspv') === nqsPv);
      });
      var kh = document.getElementById('nqsKhoiDen');
      if (kh) kh.style.display = nqsPv === 'Khoảng ngày' ? '' : 'none';
    };
  });

  function tinhTong() {
    var tong = 0;
    b.querySelectorAll('.nqsTo').forEach(function (o) {
      var mg = Number(o.getAttribute('data-mg'));
      var so = Math.max(0, parseInt(String(o.value).replace(/[^0-9]/g, ''), 10) || 0);
      tong += mg * so;
      var oT = document.getElementById('nqsTt' + mg);
      if (oT) oT.textContent = money(mg * so) + ' đ';
    });
    document.getElementById('nqsTong').textContent = money(tong) + ' đ';
    return tong;
  }
  b.querySelectorAll('.nqsTo').forEach(function (o) { o.oninput = tinhTong; });

  document.getElementById('nqsThoi').onclick = function () { nqXem = d.ma; go(scrNopQuyXem, true); };
  document.getElementById('nqsLuu').onclick = async function () {
    var ld = String(document.getElementById('nqsLd').value || '').trim();
    if (ld.length < 8) { baoTin('Phải ghi lý do sửa, ít nhất 8 ký tự.', 'Thiếu lý do'); return; }
    var bang = {};
    b.querySelectorAll('.nqsTo').forEach(function (o) {
      var so = Math.max(0, parseInt(String(o.value).replace(/[^0-9]/g, ''), 10) || 0);
      if (so > 0) bang[o.getAttribute('data-mg')] = so;
    });
    if (!Object.keys(bang).length) { baoTin('Bảng kê mệnh giá đang trống. Phiếu nộp tiền phải có tờ nào đó.', 'Bảng kê trống'); return; }
    var ts = {
      ma: d.ma, ly_do: ld, bang_ke: JSON.stringify(bang),
      noi_dung: document.getElementById('nqsNd').value,
      noi_giao_nhan: document.getElementById('nqsNoi').value,
      ly_do_lech: document.getElementById('nqsLdl').value,
      ghi_chu: document.getElementById('nqsGc').value
    };
    if (theoNgay) {
      ts.pham_vi = nqsPv;
      ts.tu_ngay = document.getElementById('nqsTu').value;
      ts.den_ngay = nqsPv === 'Một ngày' ? document.getElementById('nqsTu').value
        : document.getElementById('nqsDen').value;
    }
    busy(true);
    try {
      var k = await api('vagabond.nop_quy.sua', ts);
      busy(false);
      toast('Đã sửa ' + k.ma + (k.trang_thai !== k.tt_cu ? ', phiếu về ' + k.trang_thai : ''), 4500);
      nqXem = d.ma;
      go(scrNopQuyXem, true);
    } catch (e) { busy(false); baoTin((e && e.message) || 'Không sửa được', 'Sửa phiếu'); }
  };
}


/* Một kỳ thu giữ nguyên payload khi mất phản hồi; không đổi lựa chọn rồi
   gửi lại cùng mã lần. Máy chủ vẫn đọc lại số dư và khóa toàn bộ sao kê. */
var CN_BO_CHO = {};
async function cnKhopBo(d, maLan) {
  var dangCho = CN_BO_CHO[d.name], con = Number(d.con_thieu != null ? d.con_thieu : d.tong_tien);
  var ky = dangCho ? dangCho.tien : await hoiSo('Khoản thu lần này',
    'Nhập khoản cần gán lần này, tối đa ' + money(con) + ' đ. Có thể thu nhiều lần.', String(con));
  if (ky === null || ky === undefined) return;
  ky = Number(ky);
  if (!Number.isFinite(ky) || ky <= 0 || ky > con) return baoTin('Nhập số tiền lớn hơn 0 và không vượt khoản còn phải thu.');
  async function gui(dong, tien) {
    var p = CN_BO_CHO[d.name];
    if (!p) {
      var gc = await hoiChu('Khớp bộ sao kê', 'Ghi chú cho lần thu này.', '', {nhieu_dong:1});
      if (gc === null) return;
      if (!await hoiCo('Xác nhận khớp bộ', 'Lập phiếu thu nháp ' + money(tien) +
          ' đ. Kế toán đính UNC và ghi sổ từng phiếu ở Tiền đã về. Chưa ghi sổ thì chưa giảm công nợ trên sổ cái.', 'Lập phiếu thu')) return;
      p = CN_BO_CHO[d.name] = {dong:dong,tien:tien,gc:gc,ma_lan:maLan};
    }
    try {
      var kq = await api('vagabond.cong_no.khop_tay', {name:d.name,dong:p.dong,
        so_tien:p.tien,ghi_chu:p.gc,ma_lan:p.ma_lan});
      delete CN_BO_CHO[d.name]; delete CN_LAN_CHO[d.name];
      await baoTin(kq.loi_nhan || 'Đã lập phiếu thu nháp.');
      go(function () { return scrCnPhieu(d.name); }, true);
    } catch(e) {
      /* #477 (Codex): máy chủ đã trả lời từ chối (4xx) là kết quả chắc chắn,
         giữ payload cũ thì bấm lại mãi vẫn hỏng. Chỉ giữ khi không rõ kết quả
         (mất mạng, hết giờ, máy chủ bận 5xx). */
      var chac = e && e.status >= 400 && e.status < 500;
      if (chac) {
        delete CN_BO_CHO[d.name];
        return baoTin(((e && e.message) || 'Máy chủ từ chối lần thu này.') +
          '\nMáy chưa lập phiếu thu nào. Bấm Khớp tay để chọn lại sao kê.');
      }
      await baoTin(((e && e.message) || 'Chưa nhận được kết quả.') +
        '\nBấm lại để kiểm đúng lần thu đang gửi, không tạo thêm phiếu.');
    }
  }
  if (dangCho) return gui(dangCho.dong,dangCho.tien);
  return scrKhopSepay({loai:'cong_no',ma:d.name,tien_ky:ky,chon:gui});
}
