/* ---------------- Đơn Pancake đã huỷ, tiền khách còn ở công ty

   Anh Việt giao 21/08/2026 kèm ảnh ba đơn: 92252 (705.000 đ), 92245
   (920.000 đ), 92156 (750.000 đ). Cả ba đều "Đã huỷ" trên Pancake và khách
   đã chuyển tiền.

   VÌ SAO KHÔNG NẰM CHUNG DANH SÁCH ĐƠN
   ------------------------------------
   Những đơn này KHÔNG BAO GIỜ sang ERPNext thành hoá đơn, kể cả hoá đơn
   nháp. Hai tầng lọc của luồng đồng bộ chặn chúng lại: chỉ trạng thái 3 và
   16 mới thành hoá đơn, và khung quét là ngày giao chứ không phải ngày đặt.
   Lý do đầy đủ ở đầu vagabond/don_huy.py.

   Nên màn này đọc từ BẢNG ĐỆM riêng, không đọc Sales Invoice. Chip trạng
   thái cũng là trạng thái hoàn tiền chứ không phải trạng thái hoá đơn.

   Tiền tố dh = đơn huỷ. Đã kiểm và chạm tên trước khi đặt (QT-28). */

var dhLoc = '';        // chip đang chọn, rỗng là tất cả
var dhTim = '';        // ô tìm
var dhKq = null;       // kết quả lần tải gần nhất

function dhMau(tt) {
  if (tt === 'Cho hoan') return ['#fef2f2', '#fecaca', '#b3261e'];
  if (tt === 'Dang hoan') return ['#fffbeb', '#fcd34d', '#92400e'];
  if (tt === 'Da hoan') return ['#ecfdf3', '#a6f4c5', '#05603a'];
  if (tt === 'Bo qua') return ['#f8fafc', '#e2e8f0', '#64748b'];
  return ['#f0f9ff', '#bae6fd', '#0369a1'];
}

/* Chip lọc có ĐẾM SỐ ngay trên chip. Số đếm tính trên toàn bảng chứ không
   phải trên trang đang xem, để "Chờ hoàn 3" nói đúng số việc còn tồn. */
function dhChips(dem, nhan) {
  var thu_tu = ['Cho hoan', 'Dang hoan', 'Da hoan', 'Khong phai hoan', 'Bo qua'];
  var s = posChipNut('data-dhl=""', 'Tất cả · ' + (dem.tat_ca || 0), dhLoc === '');
  thu_tu.forEach(function (k) {
    var n = dem[k] || 0;
    if (!n && k !== 'Cho hoan') return;   // chip rỗng thì ẩn, trừ chip chính
    s += posChipNut('data-dhl="' + k + '"', (nhan[k] || k) + ' · ' + n, dhLoc === k);
  });
  return '<div style="margin:9px 0">' + locGon([{ ten: 'Trạng thái', tap: dhLoc, html: '<div style="display:flex;gap:7px;flex-wrap:wrap">' + s + '</div>' }]) + '</div>';
}

async function scrDonHuy() {
  frame('Đơn đã huỷ chờ hoàn', '<div class="emp"><div class="e1">⏳</div><div>Đang đọc danh sách...</div></div>');
  var kq;
  try { kq = await api('vagabond.don_huy.ds', { trang_thai: dhLoc, tim: dhTim }); }
  catch (e) {
    frame('Đơn đã huỷ chờ hoàn', '<div class="emp"><div class="e1">⚠️</div><div>' +
      h(errMsg(e)) + '</div></div>');
    return;
  }
  dhKq = kq;
  var dong = kq.dong || [], dem = kq.dem || {}, nhan = kq.nhan || {};

  var html = '<div class="card" style="padding:12px 13px">' +
    '<div style="font-size:13px;color:#344054;line-height:1.6">' +
    'Đơn đặt trước <b>đã huỷ</b> mà tiền khách vẫn nằm ở công ty. Những đơn này ' +
    'không có hoá đơn nên không tìm được ở màn Doanh thu.' +
    '</div>' +
    '<div style="margin-top:9px;display:flex;align-items:baseline;gap:8px">' +
    '<span style="font-size:12px;color:#8a8f9c">ĐANG GIỮ HỘ KHÁCH</span>' +
    '<b style="font-size:19px;color:#b3261e">' + money(kq.tien_cho_hoan || 0) + ' đ</b></div>' +
    '<div style="font-size:11.5px;color:#98a2b3;margin-top:4px">Danh sách giữ ' +
    (kq.ngay_giu || 30) + ' ngày. Đơn quá hạn mà không phải hoàn thì tự dọn, ' +
    'đơn đã lập phiếu thì giữ lại.</div></div>';

  html += dhChips(dem, nhan);
  html += '<div class="card" style="padding:9px 11px"><input id="dhTim" type="search" ' +
    'placeholder="Tìm theo mã đơn, tên khách, số điện thoại" value="' + h(dhTim) + '" ' +
    'style="width:100%;height:38px;border:1.5px solid #e4e7ec;border-radius:9px;' +
    'padding:0 10px;font-size:14px"></div>';

  html += '<div class="sec">' + dong.length + ' đơn · bấm vào đơn để hoàn tiền</div><div class="card">';
  if (!dong.length) {
    html += '<div class="emp" style="padding:24px"><div class="e1">✅</div>' +
      '<div>Không có đơn nào trong nhóm này. Đơn vừa huỷ ở đâu đó mà chưa thấy thì bấm Đồng bộ.</div></div>';
  }
  dong.forEach(function (r) {
    var m = dhMau(r.trang_thai);
    html += '<div class="hub" data-dh="' + h(r.ma_don) + '">' +
      '<div class="hi">' + (r.trang_thai === 'Da hoan' ? '✅' : '↩️') + '</div>' +
      '<div class="ht"><div class="h1">#' + h(r.ma_hien_thi || r.ma_don) + ' · ' +
      h(r.ten_khach || 'Khách lẻ') + '</div>' +
      '<div class="h2">' + h(r.sdt || '') + (r.huy_luc ? ' · huỷ ' + h(String(r.huy_luc).slice(0, 16)) : '') + '</div>' +
      '<div class="h2" style="margin-top:4px">' +
      '<span style="background:' + m[0] + ';border:1px solid ' + m[1] + ';color:' + m[2] +
      ';border-radius:20px;padding:1px 9px;font-size:11.5px">' + h(r.nhan_trang_thai) + '</span>' +
      (r.ho_so_hoan ? ' <span style="font-size:11.5px;color:#98a2b3">' + h(r.ho_so_hoan) + '</span>' : '') +
      '</div>' + (+r.tra_khac ? '<div class="h2" style="margin-top:4px;color:#93370d;white-space:normal">Trả cách khác: ' + h(r.tra_khac_chu) + (+r.tra_khac_xong >= +r.tra_khac ? ' (đã hoàn)' : '') + '</div>' : '') + '</div>' +
      '<div style="text-align:right;white-space:nowrap">' +
      '<b style="font-size:13.5px">' + money((+r.da_nhan || 0) + (+r.tra_khac || 0)) + '</b>' +
      '<div style="font-size:11px;color:#98a2b3">đơn ' + money(r.tong_don) + '</div>' + (+r.con_giu && +r.con_giu < (+r.da_nhan || 0) + (+r.tra_khac || 0) ? '<div style="font-size:13px;color:#b3261e">còn ' + money(r.con_giu) + '</div>' : '') + '</div></div>';
  });
  html += '</div>';

  var foot = '<div style="display:flex;gap:9px">' +
    '<button class="btn gh" data-dhb="dongbo" style="flex:1">🔄 Đồng bộ</button>' +
    '<button class="btn gh" data-dhb="excel" style="flex:1">📄 Xuất Excel</button></div>';

  frame('Đơn đã huỷ chờ hoàn', html, { footer: foot });
  var o = document.getElementById('dhTim');
  if (o) {
    o.onchange = function () { dhTim = o.value.trim(); go(scrDonHuy, true); };
    o.onkeydown = function (e) { if (e.key === 'Enter') { dhTim = o.value.trim(); go(scrDonHuy, true); } };
  }
  /* NGHE TREN `root`, KHONG PHAI TREN THAN MAN. Bai hoc 31/08/2026.
     `frame` tra ve o THAN (`#vgbBody`), con chan man `.vf` la ANH EM cua no
     chu khong nam trong. Ban cu dat lang nghe uy quyen tren than, nen hai
     nut o chan - Dong bo Pancake va Xuat Excel - chua bao gio bam duoc lan
     nao ke tu ngay dung man. Khong bao loi, khong hien gi, bam nhu bam vao
     tuong.
     Hau qua that: lan dong bo cuoi cung la 21/08/2026, muoi ngay khong ai
     keo don huy ve, don 92583 cua chi Minh Ngoc huy 26/08 khong bao gio ve
     he de lam hoan tien. Anh Viet phai tu phat hien.
     Man nao co chan man va dung uy quyen theo `data-` thi phai nghe tren
     `root`. Co ca kiem `thu_chan_man.py` chot lai chuyen nay. */
  root.addEventListener('click', dhBam);
}

async function dhBam(ev) {
  var el;
  if ((el = ev.target.closest('[data-dhl]'))) {
    dhLoc = el.getAttribute('data-dhl');
    return go(scrDonHuy, true);
  }
  if ((el = ev.target.closest('[data-dhb]'))) {
    var v = el.getAttribute('data-dhb');
    if (v === 'dongbo') return dhDongBo();
    if (v === 'excel') return dhExcel();
  }
  if ((el = ev.target.closest('[data-dh]'))) return dhMo(el.getAttribute('data-dh'));
}

async function dhDongBo() {
  busy(1);
  var kq;
  try { kq = await api('vagabond.don_huy.dong_bo', {}); }
  catch (e) { busy(0); return toast(errMsg(e), 6000); }
  busy(0);
  toast('Quét ' + kq.quet + ' đơn huỷ · thêm mới ' + kq.moi + ' · cập nhật ' +
    kq.cap_nhat + (kq.don_dep ? ' · dọn ' + kq.don_dep + ' đơn quá hạn' : ''), 6000);
  return go(scrDonHuy, true);
}

async function dhExcel() {
  busy(1);
  var kq;
  try { kq = await api('vagabond.don_huy.xuat_excel', { trang_thai: dhLoc, tim: dhTim }); }
  catch (e) { busy(0); return toast(errMsg(e), 6000); }
  busy(0);
  if (!kq.tong_dong) return toast('Không có dòng nào để xuất.', 4000);
  /* Dựng CSV ngay trên máy chứ không nhờ máy chủ sinh tệp: danh sách này
     nhiều nhất vài trăm dòng, và làm vậy thì kế toán bấm là có ngay, không
     phải chờ một vòng tải tệp. Có BOM để Excel đọc đúng tiếng Việt. */
  var esc = function (v) {
    var s = (v === null || v === undefined) ? '' : String(v);
    return '"' + s.replace(/"/g, '""') + '"';
  };
  var csv = kq.cot.map(esc).join(',') + '\n' +
    kq.hang.map(function (h2) { return h2.map(esc).join(','); }).join('\n');
  var blob = new Blob(['﻿' + csv], { type: 'text/csv;charset=utf-8;' });
  var a = document.createElement('a');
  a.href = URL.createObjectURL(blob);
  a.download = kq.ten_tep;
  document.body.appendChild(a);
  a.click();
  setTimeout(function () { URL.revokeObjectURL(a.href); a.remove(); }, 1000);
  toast('Đã xuất ' + kq.tong_dong + ' dòng.', 4000);
}

/* ---------------- Form hoàn tiền cho một đơn đã huỷ

   Form riêng chứ không dùng lại `hoanVeForm` của màn Chi tiết đơn: form kia
   neo vào một Sales Invoice từ đầu tới cuối, mà đơn ở đây thì không có hoá
   đơn nào. Nhét thêm một nhánh vào form đó là làm nó gánh hai việc khác
   nhau, và tệp 11 đang có phiên khác đụng tới. */

var dhF = null;   // trạng thái form đang mở
var dhOv = null;  // thẻ phủ

function dhDong() { if (dhOv) { dhOv.remove(); dhOv = null; } dhF = null; }

/* v1149: xong là hàm gọi sau khi lập hồ sơ, để mở từ Chat tư vấn khách thì ở lại khung chat. */
var dhXong = null;
/* Phần khách trả bằng thẻ, tiền mặt không lập phiếu chuyển trả: Kế toán hoàn đúng cách đó rồi ghi xong. Phần chuyển khoản
   của cùng đơn theo hồ sơ riêng, ghi xong phần này không đụng tới nó. Trả true khi đã ghi. */
async function dhGhiKhac(ma, hien, chu) {
  if (!(await confirmSheet('Đơn ' + (hien || ma) + ' đã huỷ', 'Khách trả bằng ' + chu + '. Kế toán hoàn theo đúng cách khách đã trả, hoàn xong rồi thì bấm Đã hoàn xong.', 'Đã hoàn xong'))) return false;
  busy(1);
  var kq;
  try { kq = await api('vagabond.don_huy.xong_tra_khac', { ma_don: ma }); }
  catch (e) { busy(0); toast(errMsg(e), 6000); return false; }
  busy(0);
  toast('Đã ghi hoàn xong ' + chu + '.' + (+kq.con_giu ? ' Còn ' + money(kq.con_giu) + ' đ khách chuyển khoản chưa hoàn.' : ''), 5000);
  return true;
}
async function dhTraKhac(t, xong) {
  if (!(await dhGhiKhac(t.ma_don, t.ma_hien_thi, t.tra_khac_chu))) return;
  return typeof xong === 'function' ? xong() : go(scrDonHuy, true);
}
async function dhMo(ma, xong) {
  busy(1);
  var t;
  try { t = await api('vagabond.don_huy.xem_hoan', { ma_don: ma }); }
  catch (e) { busy(0); return toast(errMsg(e), 6000); }
  busy(0);
  if (!t.duoc && +t.khac_con && t.trang_thai !== 'Bo qua') return dhTraKhac(t, xong);
  if (!t.duoc) return toast(t.vi_sao || 'Đơn này chưa hoàn được.', 7000);
  dhXong = typeof xong === 'function' ? xong : null;
  var dien = t.dien || {};

  dhF = {
    ma: t.ma_don, hien: t.ma_hien_thi, ten: t.ten_khach, sdt: t.sdt,
    tong: t.tong_don, da_nhan: t.da_nhan, muc: t.muc_hoan, tien: t.muc_hoan,
    ly_do: dien.ly_do || '', dien_giai: dien.dien_giai || '', ten_tk: dien.ten_tk || t.ten_khach || '', so_tk: dien.so_tk || '',
    ngan_hang: dien.ngan_hang || '', doc_chat: dien.so_tk ? String(dien.luc || '') : '', tra_khac_chu: +t.khac_con ? t.tra_khac_chu : '', otp: '', noi_dung_ck: t.noi_dung_ck,
    /* Bảng lý do và câu gợi ý đều lấy từ máy chủ, màn không tự chế. Xem
       ghi chú ở LY_DO_HUY trong don_huy.py. Có bản dự phòng ở đây phòng
       khi máy chủ cũ hơn bản app, nhưng bản dự phòng cũng phải có dấu. */
    ly_do_chon: (t.ly_do_chon && t.ly_do_chon.length) ? t.ly_do_chon : [
      { k: 'Khach doi y', ten: 'Khách đổi ý' },
      { k: 'Khach dat nham ngay', ten: 'Khách đặt nhầm ngày' },
      { k: 'Bep khong kip lam', ten: 'Bếp không kịp làm' },
      { k: 'Het nguyen lieu', ten: 'Hết nguyên liệu' },
      { k: 'Trung don', ten: 'Trùng đơn' },
      { k: 'Khac', ten: 'Khác' }
    ],
    goi_y_bc: t.goi_y_bang_chung ||
      'Chụp hình khung chat với khách, khung chat bếp không làm kịp,...',
    bang_chung: []   // [{ma, ten, url}]
  };
  /* v533: mo lai ban nhap tu luu (48-ban-soan-do.js) thi ghep phan da go vao. */
  if (typeof sdGhep === 'function') dhF = sdGhep('don_huy_hoan', dhF);
  /* v1149: đơn lên từ chat thì máy chép sẵn khung chat làm bằng chứng. Chép không được thì người lập tự chọn ảnh như cũ. */
  var f0 = dhF;
  if (dien.co_chat && !dhF.bang_chung.length) {
    busy(1);
    try { var bc = await api('vagabond.huy_don.bang_chung_chat', { ma: ma }); if (bc && bc.ma) f0.bang_chung.push(bc); } catch (e) { }
    busy(0);
    if (dhF !== f0) return;
  }
  dhOv = document.createElement('div');
  dhOv.className = 'sh';
  dhOv.innerHTML = '<div class="shb" style="padding:16px 15px calc(env(safe-area-inset-bottom,0px) + 14px);max-height:90vh;overflow:auto"></div>';
  document.body.appendChild(dhOv);
  dhOv.addEventListener('click', dhFBam);
  dhVeForm();
}

function dhVeForm() {
  var f = dhF; if (!f || !dhOv) return;
  var s = '<div style="font-size:17.5px;font-weight:700">Hoàn tiền đơn đã huỷ</div>' +
    '<div style="font-size:13px;color:#344054;margin-top:2px">#' + h(f.hien || f.ma) +
    ' · ' + h(f.ten || 'Khách lẻ') + '</div>' +
    '<div style="font-size:13px;color:#667085;margin-bottom:12px">Khách đã chuyển ' +
    money(f.da_nhan) + ' đ · giá trị đơn ' + money(f.tong) + ' đ</div>';
  if (f.tra_khac_chu) s += '<div style="font-size:13px;color:#93370d;background:#fffaeb;border-radius:9px;padding:9px 11px;margin-bottom:10px;line-height:1.6">Khách còn trả thêm: ' +
    h(f.tra_khac_chu) + '. Phần này Kế toán hoàn riêng theo đúng cách khách đã trả.' +
    '<button class="btn gh" data-dhkx style="margin-top:9px;min-height:44px">Đã hoàn xong phần này</button></div>';

  /* Ba câu này là thứ chị Dung đọc trước khi duyệt, và cũng là thứ giữ cho
     không ai nghĩ tới việc ghi sổ một đơn chưa từng có để "có cái mà đính". */
  s += '<div style="font-size:13px;color:#065f46;background:#ecfdf5;border:1px solid #a7f3d0;' +
    'border-radius:9px;padding:9px 11px;margin-bottom:10px;line-height:1.6">' +
    'Đơn này <b>chưa bao giờ có hoá đơn</b> trong hệ, nên không có doanh thu để khử. ' +
    'Máy <b>không lập hoá đơn trả hàng</b> và <b>không đụng hoá đơn điện tử</b>. ' +
    'Khoản này là tiền khách chuyển trước, công ty giữ hộ và nay trả lại.</div>';
  s += '<div style="font-size:13px;color:#1e40af;background:#eff6ff;border:1px solid #bfdbfe;' +
    'border-radius:9px;padding:9px 11px;margin-bottom:10px;line-height:1.6">' +
    'Máy sinh sẵn <b>hai phiếu ở dạng nháp</b>: phiếu thu cho khoản khách đã chuyển ' +
    'và phiếu chi cho khoản trả lại. Kế toán đính giấy báo Có và uỷ nhiệm chi tải từ ' +
    'e-banking rồi mới ghi sổ.</div>';
  s += '<div style="font-size:13px;color:#7c2d12;background:#fff7ed;border:1px solid #fed7aa;' +
    'border-radius:9px;padding:9px 11px;margin-bottom:12px;line-height:1.6">' +
    'Chuyển lại <b>đúng số tài khoản khách đã chuyển đến</b>. Khách nhắn xin đổi tài ' +
    'khoản thì gọi điện xác minh trước, đây là kịch bản lừa đảo phổ biến.</div>';

  s += rndLbl('Số tiền trả lại khách') +
    '<input class="nt" id="dhTien" data-oso="tien" inputmode="numeric" value="' + h(money(f.tien)) + '">' +
    '<div style="font-size:13px;color:#667085;margin:5px 0 12px">Tối đa ' +
    money(f.muc) + ' đ, đúng bằng số khách chuyển khoản còn phải hoàn. Sửa xuống được nếu có ' +
    'thoả thuận trừ tiền nguyên liệu, nhưng phần giữ lại là doanh thu và phải ' +
    'xuất hoá đơn riêng.</div>';

  s += rndLbl('Lý do huỷ') + '<div style="display:flex;flex-wrap:wrap;gap:6px;margin-bottom:12px">';
  f.ly_do_chon.forEach(function (r) {
    var on = f.ly_do === r.k;
    s += '<button data-dhly="' + h(r.k) + '" style="border:1.5px solid ' +
      (on ? '#0f766e' : '#e5e7eb') + ';background:' + (on ? '#ccfbf1' : '#fff') +
      ';color:' + (on ? '#0f766e' : '#374151') + ';border-radius:20px;padding:6px 12px;' +
      'font-size:13px;min-height:44px;font-weight:' + (on ? '700' : '500') + '">' + h(r.ten) + '</button>';
  });
  s += '</div>';

  /* Tải lên bằng chứng. BẮT BUỘC, và đặt ngay dưới lý do huỷ vì hai thứ này
     là một cặp: nói lý do thì phải chìa ra cái chứng minh lý do đó. */
  s += rndLbl('Tải lên bằng chứng') +
    '<div style="border:1.5px dashed ' + (f.bang_chung.length ? '#0f766e' : '#fca5a5') +
    ';background:' + (f.bang_chung.length ? '#f0fdfa' : '#fff5f5') +
    ';border-radius:10px;padding:10px 11px">';
  if (f.bang_chung.length) {
    /* Man nay von da co dau nhan de go, nay doi sang o dung chung `oTep`
       de moi man dinh kem trong app trong giong nhau: cung kich thuoc, cung
       vi tri nut X, cung mau. Truoc do moi man mot kieu. */
    s += '<div style="display:flex;flex-wrap:wrap;gap:14px 10px;margin:6px 0 11px">';
    f.bang_chung.forEach(function (t, i) {
      s += oTep({
        url: t.url, ten: t.ten, anh: dhLaAnh(t.ten) ? 1 : 0, co: 74, nhan: 1,
        go: 'data-dhgo="' + i + '"'
      });
    });
    s += '</div>';
  }
  s += '<button class="btn gh" data-dhbc style="height:40px">📎 ' +
    (f.bang_chung.length ? 'Thêm ảnh nữa' : 'Chọn ảnh bằng chứng') + '</button>' +
    '<div style="font-size:13px;color:' + (f.bang_chung.length ? '#0f766e' : '#b3261e') +
    ';margin-top:7px;line-height:1.5">' + h(f.goi_y_bc) + '</div></div>' +
    '<div style="height:12px"></div>';

  /* Ô NGÂN HÀNG LÀ Ô CHỌN, KHÔNG PHẢI Ô GÕ. Xem QT-31 trong AGENTS.md.
     Trước đây đây là <input> gõ tay: quản lý gõ "VietinBank" thì máy chủ ném
     "Không tìm thấy Ngan hang: VietinBank" và phiếu kẹt lại không gửi duyệt
     được (22/08/2026).

     Dùng lại nhChon() của tệp 11 chứ không dựng danh sách riêng: 581 ngân
     hàng chỉ có MỘT nguồn, và nhChon đã lo phần tải một lần rồi giữ lại. */
  s += rndLbl('Tài khoản nhận tiền của khách') +
    (f.doc_chat ? '<div style="font-size:13px;color:#065f46;background:#ecfdf5;border-radius:9px;padding:9px 11px;margin-bottom:8px;line-height:1.5">Máy đọc từ tin khách lúc ' +
      h(f.doc_chat.slice(11, 16) + ' ngày ' + f.doc_chat.slice(8, 10) + '/' + f.doc_chat.slice(5, 7)) + '. Đọc lại một lượt trước khi gửi.</div>' : '') +
    '<button class="nt" data-dhnh style="text-align:left;display:flex;' +
    'align-items:center;justify-content:space-between;gap:8px;cursor:pointer">' +
    '<span style="flex:1;min-width:0;overflow:hidden;text-overflow:ellipsis;' +
    'white-space:nowrap;color:' + (f.ngan_hang ? '#101828' : '#9ca3af') + '">' +
    h(f.ngan_hang || 'Chọn ngân hàng, gõ vài chữ để tìm') + '</span>' +
    '<span style="color:#9ca3af;flex:none">▾</span></button>' +
    '<div style="height:8px"></div>' +
    '<input class="nt" id="dhSTK" data-khong-ngan="số tài khoản" inputmode="numeric" placeholder="Số tài khoản" value="' + h(f.so_tk) + '">' +
    '<div style="height:8px"></div>' +
    '<input class="nt" id="dhTenTK" placeholder="Tên chủ tài khoản" value="' + h(f.ten_tk) + '">' +
    '<div style="height:12px"></div>';

  s += rndLbl('Ghi chú thêm') +
    '<input class="nt" id="dhGhi" placeholder="Không bắt buộc" value="' + h(f.dien_giai) + '">' +
    '<div style="height:12px"></div>';

  s += rndLbl('Mã OTP của quản lý') +
    '<input class="nt" id="dhOtp" data-khong-ngan="mã xác nhận" inputmode="numeric" placeholder="Quản lý tự bấm thì để trống" value="' + h(f.otp) + '">' +
    '<div style="font-size:13px;color:#667085;margin:5px 0 12px">Nội dung chuyển khoản sẽ là <b>' +
    h(f.noi_dung_ck) + '</b></div>';

  /* Nút mờ khi chưa đủ điều kiện, kèm câu nói RÕ còn thiếu gì. Làm mờ mà
     không nói thiếu gì thì người ta bấm mãi không hiểu vì sao không được.
     Máy chủ vẫn chặn lại lần nữa: làm mờ nút chỉ là phép lịch sự với người
     dùng, không phải hàng rào. */
  var thieu = dhConThieu(f);
  s += '<button class="btn" data-dhok' + (thieu ? ' disabled' : '') +
    ' style="margin-top:4px' + (thieu ? ';opacity:.45' : '') + '">Gửi kế toán duyệt</button>';
  if (thieu) {
    s += '<div style="font-size:13px;color:#b3261e;text-align:center;margin-top:6px">' +
      h('Còn thiếu: ' + thieu) + '</div>';
  }
  s += '<button class="btn gh" data-dhhuy style="margin-top:9px">Đóng</button>';
  dhOv.querySelector('.shb').innerHTML = s;
}

function dhLaAnh(ten) {
  return /\.(png|jpe?g|gif|webp|heic|heif|bmp)$/i.test(String(ten || ''));
}

/* Còn thiếu gì thì trả về câu liệt kê, đủ rồi thì trả về chuỗi rỗng.
   Một hàm cho cả hai chỗ dùng - vẽ nút và lúc bấm gửi - để hai chỗ không
   bao giờ nói khác nhau. */
function dhConThieu(f) {
  var t = [];
  if (!f.tien) t.push('số tiền');
  if (!f.ly_do) t.push('lý do huỷ');
  if (!f.bang_chung.length) t.push('ảnh bằng chứng');
  if (!f.ngan_hang) t.push('ngân hàng');
  if (!f.so_tk) t.push('số tài khoản');
  if (!f.ten_tk) t.push('tên chủ tài khoản');
  return t.join(', ');
}

async function dhThemBangChung() {
  dhDocO();
  var tep;
  /* Dùng lại huChonTep/huUpTep của tệp 19 chứ không dựng đường tải riêng:
     hai đường tải là hai chỗ phải nhớ đặt is_private, và quên một chỗ là
     ảnh khung chat của khách nằm công khai. */
  try { tep = await huChonTep(); } catch (e) { tep = null; }
  if (!tep) return;
  if (tep.size > 12 * 1024 * 1024) {
    return toast('Ảnh nặng quá 12 MB nên máy không nhận. Vui lòng chụp lại nhỏ hơn.', 6000);
  }
  busy(1);
  var kq;
  try { kq = await huUpTep(tep); }
  catch (e) { busy(0); return toast('Tải ảnh lên không được: ' + ((e && e.message) || ''), 7000); }
  busy(0);
  if (!dhF) return;   // người ta đóng form trong lúc chờ mạng
  dhF.bang_chung.push({ ma: kq.ma, ten: kq.ten, url: kq.url });
  dhVeForm();
}

function dhDocO() {
  var f = dhF; if (!f || !dhOv) return;
  var lay = function (id) { var e = dhOv.querySelector('#' + id); return e ? e.value : ''; };
  f.tien = Number(String(lay('dhTien')).replace(/[^0-9]/g, '')) || 0;
  /* f.ngan_hang KHÔNG đọc ở đây: nó không còn là ô gõ nữa mà do nhChon()
     đặt vào, và đọc một ô không tồn tại sẽ xoá trắng lựa chọn vừa chọn. */
  f.so_tk = lay('dhSTK').replace(/[^0-9]/g, '');
  f.ten_tk = lay('dhTenTK').trim();
  f.dien_giai = lay('dhGhi').trim();
  f.otp = lay('dhOtp').replace(/[^0-9]/g, '');
}

async function dhFBam(ev) {
  var el;
  if (ev.target === dhOv) return dhDong();
  if (ev.target.closest('[data-dhhuy]')) return dhDong();
  if ((el = ev.target.closest('[data-dhly]'))) {
    dhDocO(); dhF.ly_do = el.getAttribute('data-dhly'); return dhVeForm();
  }
  if (ev.target.closest('[data-dhnh]')) {
    dhDocO();
    return nhChon(dhF.ngan_hang, function (ten) {
      dhF.ngan_hang = ten || '';
      dhVeForm();
    });
  }
  if (ev.target.closest('[data-dhbc]')) return dhThemBangChung();
  if ((el = ev.target.closest('[data-dhgo]'))) {
    dhDocO();
    dhF.bang_chung.splice(Number(el.getAttribute('data-dhgo')), 1);
    return dhVeForm();
  }
  if (ev.target.closest('[data-dhkx]')) {
    dhDocO();
    var f1 = dhF;
    if (await dhGhiKhac(f1.ma, f1.hien, f1.tra_khac_chu)) { f1.tra_khac_chu = ''; if (dhF === f1) dhVeForm(); }
    return;
  }
  if (ev.target.closest('[data-dhok]')) return dhGui();
}

async function dhGui() {
  dhDocO();
  var f = dhF;
  if (!f.tien) return toast('Điền số tiền trả lại khách.', 4000);
  if (f.tien > f.muc) return toast('Không hoàn quá số khách đã chuyển (' + money(f.muc) + ' đ).', 5000);
  var thieu = dhConThieu(f);
  if (thieu) return toast('Còn thiếu: ' + thieu, 5000);
  busy(1);
  var kq;
  try {
    kq = await api('vagabond.don_huy.tao_hoan', {
      ma_don: f.ma, so_tien: f.tien, ly_do: f.ly_do, dien_giai: f.dien_giai,
      ten_tk: f.ten_tk, so_tk: f.so_tk, ngan_hang: f.ngan_hang,
      sdt_khach: f.sdt, otp: f.otp,
      bang_chung: f.bang_chung.map(function (t) { return t.ma; })
    });
  } catch (e) { busy(0); return toast(errMsg(e), 7000); }
  busy(0);
  var xong = dhXong;
  dhDong();
  toast('Đã lập hồ sơ ' + kq.ho_so + ' · phiếu thu ' + (kq.phieu_thu || '?') +
    ' · phiếu chi ' + (kq.phieu_chi || '?') + '. Hai phiếu đang ở dạng nháp.', 8000);
  return xong ? xong() : go(scrDonHuy, true);
}
